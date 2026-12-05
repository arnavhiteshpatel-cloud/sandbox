// App state: server settings (cached), UI preferences (settings `extra.ui`, cached in localStorage), and small
// hand-offs between views.
import { get, put } from './api.js';

const listeners = new Set();
export const state = {
  settings: null,      // GET /api/settings
  status: null,        // GET /api/status (lazy)
  voice: null,         // GET /api/voice/status (lazy, cached briefly)
  voiceAt: 0,
  pending: null,       // {text, via, depth} message to send when a conversation view opens
  prefill: null,       // text to place in the next composer
  journalPrefill: null, // {title, text} for a new journal entry (a study path's reflection question)
};

export function onSettings(fn) { listeners.add(fn); return () => listeners.delete(fn); }

export async function loadSettings() {
  state.settings = await get('/api/settings');
  adoptServerPrefs();
  listeners.forEach((fn) => fn(state.settings));
  return state.settings;
}

export async function saveSettings(values) {
  state.settings = await put('/api/settings', values);
  adoptServerPrefs();
  listeners.forEach((fn) => fn(state.settings));
  return state.settings;
}

export async function loadStatus(force = false) {
  if (!state.status || force) state.status = await get('/api/status');
  return state.status;
}

/** Voice availability; cached for 30 s. Never throws: returns {stt:{ok:false,...}, tts:{ok:false,...}} on failure. */
export async function voiceStatus(force = false) {
  if (state.voice && !force && Date.now() - state.voiceAt < 30000) return state.voice;
  try {
    state.voice = await get('/api/voice/status');
  } catch (e) {
    state.voice = { stt: { ok: false, error: e.message }, tts: { ok: false, error: e.message }, voices: [] };
  }
  state.voiceAt = Date.now();
  return state.voice;
}

// ------------------------------------------------------------------ UI preferences
// Microphone habits, reading layout, the spoken language… They are stored with the settings on the Mac
// (`extra.ui`, merged key by key on the server) so every device of the person sees the same choices.
// localStorage only caches them, so the first screen can use them before the settings have loaded — and keeps
// them working against an older server that does not store `extra` yet.
const PREF_DEFAULTS = {
  reviewTranscript: true,
  autoEnd: false,
  silenceSec: 2.5,
  showTranslit: true,
  parallelLayout: 'side',     // side | stacked
  privateDefault: false,
  sttLanguage: '',            // '' = detect automatically; else a language code (see STT_LANGUAGES)
  readerSize: 1,              // reader text scale
  textSize: 'normal',         // normal | large | larger (whole app; base.css html[data-text])
};
const CACHE_KEY = 'ananta.prefs';

function cachedPrefs() {
  try { return JSON.parse(localStorage.getItem(CACHE_KEY) || '{}') || {}; } catch { return {}; }
}
function cachePrefs(p) {
  try { localStorage.setItem(CACHE_KEY, JSON.stringify(p)); } catch { /* private browsing */ }
}
const serverPrefs = () => (state.settings && state.settings.extra && state.settings.extra.ui) || {};

// Batched writes: a slider can change a preference many times a second. Changes not yet confirmed by the server
// (waiting or in flight) are laid over its copy, so an unrelated settings response can't briefly undo them.
let pendingPrefs = {};
let inflightPrefs = {};
let flushTimer = 0;

export function prefs() {
  return { ...PREF_DEFAULTS, ...cachedPrefs(), ...serverPrefs(), ...inflightPrefs, ...pendingPrefs };
}

function flushPrefs() {
  flushTimer = 0;
  const ui = pendingPrefs;
  pendingPrefs = {};
  if (!Object.keys(ui).length) return;
  inflightPrefs = { ...inflightPrefs, ...ui };
  const done = () => { for (const k of Object.keys(ui)) if (inflightPrefs[k] === ui[k]) delete inflightPrefs[k]; };
  saveSettings({ extra: { ui } }).then(done, () => { done(); pendingPrefs = { ...ui, ...pendingPrefs }; /* retried with the next change */ });
}

export function setPref(key, value) {
  const p = { ...prefs(), [key]: value };
  cachePrefs(p);
  if (state.settings) {
    state.settings.extra = { ...(state.settings.extra || {}), ui: { ...serverPrefs(), [key]: value } };
  }
  pendingPrefs[key] = value;
  clearTimeout(flushTimer);
  flushTimer = setTimeout(flushPrefs, 400);
  return p;
}

// After settings arrive: the server's copy wins and refreshes the cache. Preferences that so far lived only in this
// browser (earlier versions kept them here) are handed to the server once, so they follow the person.
let migrated = false;
function adoptServerPrefs() {
  const server = serverPrefs();
  const local = cachedPrefs();
  if (!migrated) {
    migrated = true;
    const known = Object.keys(PREF_DEFAULTS);
    const missing = Object.fromEntries(Object.entries(local).filter(([k, v]) => known.includes(k) && !(k in server) && v !== PREF_DEFAULTS[k]));
    if (Object.keys(missing).length && state.settings && 'extra' in state.settings) {
      Object.assign(pendingPrefs, missing);
      clearTimeout(flushTimer);
      flushTimer = setTimeout(flushPrefs, 0);
    }
  }
  cachePrefs({ ...PREF_DEFAULTS, ...local, ...server });
}

// ------------------------------------------------------------------ private conversations (this tab only)
// The server keeps private conversations in memory and never lists them; we remember their ids for this tab so the
// person can return to one, clearly marked as private.
export function privateConversations() {
  try { return JSON.parse(sessionStorage.getItem('ananta.private') || '[]'); } catch { return []; }
}
export function rememberPrivate(conv) {
  const list = privateConversations().filter((c) => c.id !== conv.id);
  list.unshift({ id: conv.id, title: conv.title || 'Private conversation', created: conv.created || Date.now() / 1000 });
  sessionStorage.setItem('ananta.private', JSON.stringify(list.slice(0, 20)));
}
export function forgetPrivate(id) {
  sessionStorage.setItem('ananta.private', JSON.stringify(privateConversations().filter((c) => c.id !== id)));
}

// ------------------------------------------------------------------ text size
export function applyTextSize(size) {
  const v = ['large', 'larger'].includes(size) ? size : 'normal';
  if (v === 'normal') delete document.documentElement.dataset.text;
  else document.documentElement.dataset.text = v;
}

// ------------------------------------------------------------------ theme
export function applyTheme(theme) {
  try { localStorage.setItem('ananta.theme', theme || 'auto'); } catch { /* ignore */ }
  const dark = theme === 'dark' || ((!theme || theme === 'auto') && matchMedia('(prefers-color-scheme: dark)').matches);
  document.documentElement.dataset.theme = dark ? 'dark' : 'light';
  const meta = document.querySelector('meta[name="theme-color"]');
  if (meta) meta.content = dark ? '#17161d' : '#faf7f0';
}
