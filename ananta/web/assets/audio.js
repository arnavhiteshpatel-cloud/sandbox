// Audio: microphone recording (only while the person has asked to be heard) and spoken replies.
import { post, apiRaw } from './api.js';
import { state, voiceStatus, prefs } from './store.js';
import { h } from './ui.js';
import { STT_LANGUAGES } from './names.js';

// ------------------------------------------------------------------ capability checks
/** Why the microphone can or cannot be used here. */
export function micSupport() {
  if (!window.isSecureContext) return { ok: false, reason: 'insecure' };
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) return { ok: false, reason: 'unsupported' };
  if (!window.MediaRecorder) return { ok: false, reason: 'unsupported' };
  return { ok: true };
}

export const INSECURE_NOTE = 'Voice on iPhone needs the secure (https) address — see Settings › Use on iPhone.';

/** Combined availability for voice input / output, with a person-readable explanation. */
export async function voiceAvailability(force = false) {
  const vs = await voiceStatus(force);
  const mic = micSupport();
  const sttOk = !!(vs.stt && vs.stt.ok);
  const ttsOk = !!(vs.tts && vs.tts.ok);
  let inputNote = '';
  if (!mic.ok) inputNote = mic.reason === 'insecure' ? INSECURE_NOTE : 'This browser cannot record audio. Try Safari or Chrome.';
  else if (!sttOk) inputNote = 'Speech recognition isn’t set up on your Mac yet, so voice input is unavailable. You can still type.';
  return { input: mic.ok && sttOk, output: ttsOk, inputNote,
    outputNote: ttsOk ? '' : 'Spoken replies aren’t set up on your Mac yet.', raw: vs };
}

function pickMime() {
  const c = ['audio/webm;codecs=opus', 'audio/webm', 'audio/mp4;codecs=mp4a.40.2', 'audio/mp4', 'audio/aac', 'audio/ogg;codecs=opus'];
  if (!MediaRecorder.isTypeSupported) return '';
  return c.find((m) => MediaRecorder.isTypeSupported(m)) || '';
}

// ------------------------------------------------------------------ recorder
/**
 * Records one utterance. Tap-to-start, tap-to-finish by default; optional end-of-speech detection that waits for a
 * generous silence after speech has been heard. Emits level (0..1) and elapsed seconds via onTick.
 * The microphone stream is released as soon as recording stops.
 */
export class Recorder {
  constructor({ autoEnd = false, silenceSec = 2.5, maxSec = 600, onTick = null, onAutoStop = null } = {}) {
    Object.assign(this, { autoEnd, silenceSec, maxSec, onTick, onAutoStop });
    this.active = false;
  }

  async start() {
    this.stream = await navigator.mediaDevices.getUserMedia({
      audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true, channelCount: 1 },
    });
    this.mime = pickMime();
    this.rec = new MediaRecorder(this.stream, this.mime ? { mimeType: this.mime } : undefined);
    this.chunks = [];
    this.rec.ondataavailable = (e) => { if (e.data && e.data.size) this.chunks.push(e.data); };
    this.rec.start(1000);
    this.active = true;
    this.t0 = performance.now();
    this.heard = false;
    this.quietSince = null;
    this.noise = 0.008;
    try {
      const AC = window.AudioContext || window.webkitAudioContext;
      this.ctx = new AC();
      const src = this.ctx.createMediaStreamSource(this.stream);
      this.analyser = this.ctx.createAnalyser();
      this.analyser.fftSize = 1024;
      src.connect(this.analyser);
      this.buf = new Float32Array(this.analyser.fftSize);
    } catch { this.analyser = null; }
    // an interval (not rAF) so end-of-speech detection keeps working if the tab is briefly hidden
    this.timer = setInterval(() => this.tick(), 60);
  }

  tick() {
    if (!this.active) return;
    const elapsed = (performance.now() - this.t0) / 1000;
    let rms = 0;
    if (this.analyser) {
      this.analyser.getFloatTimeDomainData(this.buf);
      let s = 0;
      for (let i = 0; i < this.buf.length; i++) s += this.buf[i] * this.buf[i];
      rms = Math.sqrt(s / this.buf.length);
    }
    // learn the room's noise floor in the first half second, then track it slowly
    if (elapsed < 0.5) this.noise = Math.max(0.004, this.noise * 0.7 + rms * 0.3);
    const speaking = rms > Math.max(0.02, this.noise * 3);
    if (!speaking && elapsed > 0.5) this.noise = this.noise * 0.98 + rms * 0.02;
    const level = Math.min(1, Math.sqrt(rms) * 2.2);
    this.onTick && this.onTick({ level, elapsed, speaking });
    if (this.autoEnd) {
      if (speaking) { this.heard = true; this.quietSince = null; }
      else if (this.heard) {
        this.quietSince = this.quietSince || performance.now();
        if ((performance.now() - this.quietSince) / 1000 >= this.silenceSec) this.onAutoStop && this.onAutoStop();
      }
    }
    if (elapsed >= this.maxSec) this.onAutoStop && this.onAutoStop();
  }

  /** Stops recording and resolves with the audio Blob. */
  stop() {
    return new Promise((resolve) => {
      if (!this.rec || this.rec.state === 'inactive') { this.release(); resolve(null); return; }
      this.rec.onstop = () => {
        const type = this.rec.mimeType || this.mime || 'audio/webm';
        const blob = new Blob(this.chunks, { type });
        this.release();
        resolve(blob);
      };
      try { this.rec.requestData(); } catch { /* not all browsers */ }
      this.rec.stop();
      this.active = false;
    });
  }

  cancel() {
    this.active = false;
    try { if (this.rec && this.rec.state !== 'inactive') { this.rec.onstop = null; this.rec.stop(); } } catch { /* ignore */ }
    this.release();
  }

  release() {
    this.active = false;
    clearInterval(this.timer);
    if (this.stream) this.stream.getTracks().forEach((t) => t.stop());
    this.stream = null;
    if (this.ctx && this.ctx.state !== 'closed') this.ctx.close().catch(() => {});
    this.ctx = null;
  }
}

/** Spoken-language picker (Settings › Voice and voice mode). '' = detect automatically. */
export function languageSelect(value, onChange, label = 'Language you speak', { short = false } = {}) {
  const sel = h('select.select', { 'aria-label': label },
    STT_LANGUAGES.map((l) => h('option', { value: l.value, selected: (value || '') === l.value }, short ? l.short : l.label)));
  sel.addEventListener('change', () => onChange(sel.value));
  return sel;
}

/** Sends audio to local speech recognition, in the language the person chose (if any).
 *  Returns {text, language, low_confidence, …}. */
export async function transcribe(blob) {
  const form = new FormData();
  const ext = /mp4|aac/.test(blob.type) ? 'm4a' : /ogg/.test(blob.type) ? 'ogg' : /wav/.test(blob.type) ? 'wav' : 'webm';
  form.append('audio', blob, `speech.${ext}`);
  const lang = prefs().sttLanguage;
  if (lang) form.append('language', lang);
  const res = await apiRaw('/api/stt', { method: 'POST', form });
  return res.json();
}

/** Normalizes the low-confidence field (list of words, list of {word|text}, or a boolean) to a list of words. */
export function lowConfidenceWords(r) {
  const lc = r && (r.low_confidence ?? r.uncertain_words);
  if (Array.isArray(lc)) return lc.map((x) => (typeof x === 'string' ? x : x && (x.word || x.text))).filter(Boolean).map((w) => w.trim());
  if (r && Array.isArray(r.words)) return r.words.filter((w) => w.probability != null && w.probability < 0.5).map((w) => (w.word || '').trim()).filter(Boolean);
  return [];
}

// ------------------------------------------------------------------ spoken replies
function silentWavUrl() {
  const n = 800, buf = new ArrayBuffer(44 + n * 2), v = new DataView(buf);
  const w = (o, s) => [...s].forEach((c, i) => v.setUint8(o + i, c.charCodeAt(0)));
  w(0, 'RIFF'); v.setUint32(4, 36 + n * 2, true); w(8, 'WAVE'); w(12, 'fmt '); v.setUint32(16, 16, true);
  v.setUint16(20, 1, true); v.setUint16(22, 1, true); v.setUint32(24, 8000, true); v.setUint32(28, 16000, true);
  v.setUint16(32, 2, true); v.setUint16(34, 16, true); w(36, 'data'); v.setUint32(40, n * 2, true);
  return URL.createObjectURL(new Blob([buf], { type: 'audio/wav' }));
}

/**
 * Plays a reply as speech: /api/tts/split → /api/tts per chunk, sequentially, prefetching the next chunk while
 * one plays. One shared <audio> element is reused so iOS allows playback after it was unlocked by a tap.
 * States: idle | preparing | playing | paused | ended | error.
 */
export class SpeechPlayer {
  constructor() {
    this.audio = new Audio();
    this.audio.preload = 'auto';
    this.state = 'idle';
    this.gen = 0;
    this.chunks = [];
    this.cache = new Map();
    this.idx = 0;
    this.listeners = new Set();
    this.owner = null;
    this.rate = 1;
    this.baseSpeed = 1;
    this.audio.addEventListener('ended', () => { if (this.state === 'playing') this.playIndex(this.idx + 1, this.gen); });
  }

  on(fn) { this.listeners.add(fn); return () => this.listeners.delete(fn); }
  set(s, extra = {}) {
    this.state = s;
    this.listeners.forEach((fn) => fn({ state: s, idx: this.idx, total: this.chunks.length, owner: this.owner, ...extra }));
  }

  /** Call from a tap handler so later (asynchronous) playback is allowed on iOS. */
  unlock() {
    if (this.unlocked) return;
    this.unlocked = true;
    try {
      this.audio.src = silentWavUrl();
      const p = this.audio.play();
      if (p) p.then(() => this.audio.pause()).catch(() => { this.unlocked = false; });
    } catch { this.unlocked = false; }
  }

  async speak(text, { owner = null, speed = null, voice = null } = {}) {
    this.stop();
    const gen = ++this.gen;
    this.owner = owner;
    const s = state.settings || {};
    this.baseSpeed = Number(speed || s.tts_speed || 1);
    this.voice = voice || s.tts_voice || null;
    this.rate = 1;
    this.audio.playbackRate = 1;
    this.set('preparing');
    try {
      const r = await post('/api/tts/split', { text });
      if (gen !== this.gen) return;
      this.chunks = (r.chunks || []).map((c) => (typeof c === 'string' ? c : c.text)).filter((c) => c && c.trim());
    } catch (e) {
      if (gen === this.gen) this.set('error', { message: e.message });
      return;
    }
    if (!this.chunks.length) { this.set('ended'); return; }
    this.playIndex(0, gen);
  }

  fetchChunk(i) {
    if (!this.cache.has(i)) {
      const p = apiRaw('/api/tts', { method: 'POST', body: { text: this.chunks[i], voice: this.voice, speed: this.baseSpeed } })
        .then((r) => r.blob()).then((b) => URL.createObjectURL(b));
      p.catch(() => this.cache.delete(i));
      this.cache.set(i, p);
    }
    return this.cache.get(i);
  }

  async playIndex(i, gen) {
    if (gen !== this.gen) return;
    if (i >= this.chunks.length) { this.idx = this.chunks.length; this.set('ended'); return; }
    this.idx = i;
    let url;
    try {
      if (this.state !== 'playing') this.set('preparing');
      url = await this.fetchChunk(i);
    } catch (e) {
      if (gen === this.gen) this.set('error', { message: 'Speech synthesis failed: ' + e.message });
      return;
    }
    if (gen !== this.gen) return;
    if (i + 1 < this.chunks.length) this.fetchChunk(i + 1).catch(() => {});   // prefetch the next chunk
    this.audio.src = url;
    this.audio.playbackRate = this.rate;
    try {
      await this.audio.play();
      if (gen === this.gen) this.set('playing');
    } catch {
      // autoplay refused (no recent tap): wait for the person to press play
      if (gen === this.gen) this.set('paused', { blocked: true });
    }
  }

  pause() { if (this.state === 'playing') { this.audio.pause(); this.set('paused'); } }
  resume() {
    if (this.state !== 'paused') return;
    this.audio.play().then(() => this.set('playing')).catch(() => this.set('paused', { blocked: true }));
  }
  toggle() { this.state === 'playing' ? this.pause() : this.state === 'paused' ? this.resume() : null; }

  replay() {
    if (!this.chunks.length) return;
    const gen = ++this.gen;
    this.audio.pause();
    this.playIndex(0, gen);
  }

  /** Speed 0.8–1.3: applied immediately to the playing chunk via playbackRate (pitch preserved). */
  setSpeed(speed) {
    this.rate = Math.max(0.5, Math.min(2, speed / (this.baseSpeed || 1)));
    this.audio.playbackRate = this.rate;
    this.currentSpeed = speed;
  }
  speed() { return this.currentSpeed || this.baseSpeed; }

  stop() {
    this.gen++;
    try { this.audio.pause(); } catch { /* ignore */ }
    for (const p of this.cache.values()) p.then((u) => URL.revokeObjectURL(u)).catch(() => {});
    this.cache.clear();
    this.chunks = [];
    this.idx = 0;
    this.currentSpeed = null;
    if (this.state !== 'idle') this.set('idle');
    this.owner = null;
  }
}

let shared = null;
/** The single app-wide speech player (only one reply speaks at a time). */
export function player() { return shared || (shared = new SpeechPlayer()); }
