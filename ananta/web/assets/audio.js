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

// ------------------------------------------------------------------ voice activity
/**
 * Energy-based voice-activity detection, one frame at a time (pure, so it can be tested without a browser).
 * Learns the room's noise floor in the first half second, then tracks it slowly while nobody is speaking.
 * `boost` raises the bar while Ananta itself is speaking, so the echo that cancellation leaves behind is not
 * taken for the person's voice.
 */
export class VoiceActivity {
  constructor({ floor = 0.02, ratio = 3 } = {}) {
    this.floor = floor; this.ratio = ratio;
    this.noise = 0.008; this.t = 0;
  }
  threshold(boost = 1) { return Math.max(this.floor * boost, this.noise * this.ratio * boost); }
  /** rms of one frame, frame length in ms → true while speech is present. */
  frame(rms, ms, boost = 1) {
    this.t += ms;
    if (this.t < 500) { this.noise = Math.max(0.004, this.noise * 0.7 + rms * 0.3); return false; }
    const speaking = rms > this.threshold(boost);
    if (!speaking) this.noise = Math.min(0.05, this.noise * 0.98 + rms * 0.02);
    return speaking;
  }
}

/**
 * End-of-speech: the turn ends after `silenceSec` of quiet, once at least `minSpeechMs` of speech was heard
 * (a cough or a door is not a turn). `idleSec` without any speech gives up (the person walked away).
 */
export class EndOfSpeech {
  constructor({ silenceSec = 2.5, minSpeechMs = 300, idleSec = 0 } = {}) {
    Object.assign(this, { silenceSec, minSpeechMs, idleSec });
    this.speechMs = 0; this.quietMs = 0; this.elapsedMs = 0;
  }
  get heard() { return this.speechMs >= this.minSpeechMs; }
  /** → 'end' when the turn is over, 'idle' when nothing was said for idleSec, else null. */
  frame(speaking, ms) {
    this.elapsedMs += ms;
    if (speaking) { this.speechMs += ms; this.quietMs = 0; return null; }
    this.quietMs += ms;
    if (this.heard && this.quietMs >= this.silenceSec * 1000) return 'end';
    if (!this.heard && this.idleSec && this.elapsedMs >= this.idleSec * 1000) return 'idle';
    return null;
  }
}

/**
 * Barge-in: the person starts talking while Ananta speaks. Speech must last `confirmMs` (within a short
 * window) to count, so a cough or a burst of echo does not cut Ananta off. `onset` fires on the first loud
 * frame so recording can start at once and the first words are not lost; `cancel` fires if it was nothing.
 */
export class BargeIn {
  constructor({ confirmMs = 350, giveUpMs = 400 } = {}) {
    Object.assign(this, { confirmMs, giveUpMs });
    this.reset();
  }
  reset() { this.active = false; this.loudMs = 0; this.quietMs = 0; }
  /** → 'onset' | 'confirm' | 'cancel' | null */
  frame(speaking, ms) {
    if (!this.active) {
      if (!speaking) return null;
      this.active = true; this.loudMs = ms; this.quietMs = 0;
      return 'onset';
    }
    if (speaking) { this.loudMs += ms; this.quietMs = 0; } else this.quietMs += ms;
    if (this.loudMs >= this.confirmMs) { this.reset(); return 'confirm'; }
    if (this.quietMs >= this.giveUpMs) { this.reset(); return 'cancel'; }
    return null;
  }
}

/**
 * One open microphone for a hands-free conversation: opened by a tap (iOS needs the gesture for the
 * AudioContext), kept open between turns so Ananta can listen again — and notice being interrupted —
 * without asking for the microphone each time. Audio is only analysed in the page (loudness); it is recorded
 * and sent only while a Recorder is running. `close()` releases it at once.
 */
export class MicSession {
  constructor() { this.stream = null; this.ctx = null; this.analyser = null; this.listeners = new Set(); this.vad = new VoiceActivity(); this.boost = 1; }
  get open() { return !!this.stream; }
  async start() {
    if (this.stream) return;
    // Create the AudioContext synchronously inside the tap, before awaiting the microphone (iOS Safari).
    const AC = window.AudioContext || window.webkitAudioContext;
    try { this.ctx = AC ? new AC() : null; } catch { this.ctx = null; }
    try {
      this.stream = await navigator.mediaDevices.getUserMedia({
        audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true, channelCount: 1 },
      });
    } catch (e) { if (this.ctx) this.ctx.close().catch(() => {}); this.ctx = null; throw e; }
    try {
      if (this.ctx && this.ctx.state === 'suspended') await this.ctx.resume();
      const src = this.ctx.createMediaStreamSource(this.stream);
      this.analyser = this.ctx.createAnalyser();
      this.analyser.fftSize = 1024;
      src.connect(this.analyser);
      this.buf = new Float32Array(this.analyser.fftSize);
    } catch { this.analyser = null; }
    // the stream can end on its own (another app takes the microphone, the device is unplugged)
    this.stream.getTracks().forEach((t) => t.addEventListener('ended', () => this.close('ended')));
    this.timer = setInterval(() => this.tick(), 50);
  }
  rms() {
    if (!this.analyser) return 0;
    this.analyser.getFloatTimeDomainData(this.buf);
    let s = 0;
    for (let i = 0; i < this.buf.length; i++) s += this.buf[i] * this.buf[i];
    return Math.sqrt(s / this.buf.length);
  }
  tick() {
    const rms = this.rms();
    const speaking = this.vad.frame(rms, 50, this.boost);
    const level = Math.min(1, Math.sqrt(rms) * 2.2);
    this.listeners.forEach((fn) => { try { fn({ rms, level, speaking, ms: 50 }); } catch (e) { console.warn(e); } });
  }
  on(fn) { this.listeners.add(fn); return () => this.listeners.delete(fn); }
  close(reason = 'closed') {
    clearInterval(this.timer);
    if (this.stream) this.stream.getTracks().forEach((t) => t.stop());
    const was = !!this.stream;
    this.stream = null;
    if (this.ctx && this.ctx.state !== 'closed') this.ctx.close().catch(() => {});
    this.ctx = null; this.analyser = null;
    if (was) this.listeners.forEach((fn) => { try { fn({ closed: reason }); } catch { /* ignore */ } });
    this.listeners.clear();
    this.vad = new VoiceActivity();
  }
}

// ------------------------------------------------------------------ recorder
/**
 * Records one utterance. Tap-to-start, tap-to-finish by default; optional end-of-speech detection that waits for a
 * generous silence after speech has been heard. Emits level (0..1) and elapsed seconds via onTick.
 * With `session` (a MicSession) it records from that open microphone and leaves it open afterwards; otherwise
 * it opens its own and releases it as soon as recording stops.
 */
export class Recorder {
  constructor({ autoEnd = false, silenceSec = 2.5, maxSec = 600, idleSec = 0, session = null, onTick = null, onAutoStop = null, onIdle = null } = {}) {
    Object.assign(this, { autoEnd, silenceSec, maxSec, idleSec, session, onTick, onAutoStop, onIdle });
    this.active = false;
  }

  async start() {
    this.stream = this.session ? this.session.stream : await navigator.mediaDevices.getUserMedia({
      audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true, channelCount: 1 },
    });
    if (!this.stream) throw new Error('The microphone is not open.');
    this.mime = pickMime();
    this.rec = new MediaRecorder(this.stream, this.mime ? { mimeType: this.mime } : undefined);
    this.chunks = [];
    this.rec.ondataavailable = (e) => { if (e.data && e.data.size) this.chunks.push(e.data); };
    this.rec.start(1000);
    this.active = true;
    this.t0 = performance.now();
    this.eos = new EndOfSpeech({ silenceSec: this.silenceSec, idleSec: this.idleSec });
    if (this.session) {
      this.off = this.session.on((f) => { if (!f.closed) this.frame(f.rms, f.level, f.speaking, f.ms); });
      return;
    }
    this.vad = new VoiceActivity();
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
    let rms = 0;
    if (this.analyser) {
      this.analyser.getFloatTimeDomainData(this.buf);
      let s = 0;
      for (let i = 0; i < this.buf.length; i++) s += this.buf[i] * this.buf[i];
      rms = Math.sqrt(s / this.buf.length);
    }
    this.frame(rms, Math.min(1, Math.sqrt(rms) * 2.2), this.vad.frame(rms, 60), 60);
  }

  frame(rms, level, speaking, ms) {
    if (!this.active) return;
    const elapsed = (performance.now() - this.t0) / 1000;
    this.onTick && this.onTick({ level, elapsed, speaking });
    const r = this.eos.frame(speaking, ms);
    if (this.autoEnd && r === 'end') this.onAutoStop && this.onAutoStop();
    else if (this.autoEnd && r === 'idle') this.onIdle && this.onIdle();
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
    if (this.off) { this.off(); this.off = null; }
    if (!this.session && this.stream) this.stream.getTracks().forEach((t) => t.stop());   // a session's microphone stays open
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

/** Chunks of a /api/tts/split response: the plan (text, kind, pause) or, from an older server, bare texts. */
function planOf(r) {
  if (Array.isArray(r.plan)) return r.plan.filter((c) => c && c.text && c.text.trim()).map((c) => ({ ...c }));
  return (r.chunks || []).map((c) => (typeof c === 'string' ? { text: c } : c)).filter((c) => c && c.text && c.text.trim());
}

/**
 * Plays a reply as speech: /api/tts/split plans it into sentence chunks (with pauses, and quoted scripture
 * marked), then /api/tts synthesises each chunk in turn, prefetching the next while one plays. One shared
 * <audio> element is reused so iOS allows playback after it was unlocked by a tap.
 * States: idle | preparing | playing | waiting | paused | ended | error.
 *
 * Streaming (voice mode): startStream() → streamDraft(draft) as the reply is written → streamFinal(final).
 * Plain sentences in Ananta's own words are spoken from the draft as soon as each one is complete; the first
 * sentence that quotes, cites or names scripture closes the gate, and the rest waits for the verified reply
 * (server-side rule: plan_speech's `early_ok`). The verified reply then continues where the draft left off.
 */
export class SpeechPlayer {
  constructor() {
    this.audio = new Audio();
    this.audio.preload = 'auto';
    this.state = 'idle';
    this.gen = 0;
    this.chunks = [];
    this.idx = 0;
    this.listeners = new Set();
    this.owner = null;
    this.rate = 1;
    this.baseSpeed = 1;
    this.stream = null;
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

  begin({ owner = null, speed = null, voice = null } = {}) {
    this.stop();
    const gen = ++this.gen;
    this.owner = owner;
    const s = state.settings || {};
    this.baseSpeed = Number(speed || s.tts_speed || 1);
    this.voice = voice || s.tts_voice || null;
    this.verseVoice = prefs().verseVoice || null;
    this.rate = 1;
    this.audio.playbackRate = 1;
    return gen;
  }

  async speak(text, opts = {}) {
    const gen = this.begin(opts);
    this.set('preparing');
    try {
      const r = await post('/api/tts/split', { text });
      if (gen !== this.gen) return;
      this.chunks = planOf(r);
    } catch (e) {
      if (gen === this.gen) this.set('error', { message: e.message });
      return;
    }
    if (!this.chunks.length) { this.set('ended'); return; }
    this.playIndex(0, gen);
  }

  // ---------------------------------------------------------------- streaming from a draft
  startStream(opts = {}) {
    const gen = this.begin(opts);
    this.stream = { gen, open: true, finished: false, early: [], busy: false, pending: null, lastAt: 0 };
    this.set('preparing');
    return gen;
  }
  /** No more early speech for this reply (a crisis, or the person interrupted). */
  closeGate() { if (this.stream) this.stream.open = false; }

  /** The draft so far. Throttled; at most one request in flight. */
  streamDraft(draft) {
    const st = this.stream;
    if (!st || st.gen !== this.gen || !st.open || st.finished) return;
    st.pending = draft;
    if (st.busy) return;
    const wait = Math.max(0, 300 - (Date.now() - st.lastAt));
    st.busy = true;
    setTimeout(() => this.pumpDraft(st), wait);
  }
  async pumpDraft(st) {
    const draft = st.pending;
    st.pending = null;
    st.lastAt = Date.now();
    try {
      if (draft && st.open && !st.finished && st.gen === this.gen) {
        const r = await post('/api/tts/split', { text: draft, partial: true });
        if (st.gen === this.gen && st.open && !st.finished) this.addEarly(st, r);
      }
    } catch { st.open = false; }
    st.busy = false;
    if (st.pending && st.open && !st.finished && st.gen === this.gen) this.streamDraft(st.pending);
  }
  addEarly(st, r) {
    if (!Array.isArray(r.plan)) { st.open = false; return; }           // an older server: wait for the final reply
    const plan = r.plan;
    for (let i = 0; i < st.early.length; i++) {
      if (!plan[i] || plan[i].text !== st.early[i]) { st.open = false; return; }   // the plan must only grow
    }
    let added = false;
    for (let i = st.early.length; i < plan.length; i++) {
      if (!plan[i].early_ok) { st.open = false; break; }
      st.early.push(plan[i].text);
      this.chunks.push({ ...plan[i] });
      added = true;
    }
    if (added) this.kick();
  }

  /** The verified reply: speak what was not already spoken from the draft. */
  async streamFinal(text) {
    const st = this.stream;
    if (!st || st.gen !== this.gen) return this.speak(text, { owner: this.owner });
    st.finished = true;
    st.open = false;
    let r;
    try {
      r = await post('/api/tts/split', { text, spoken: st.early });
    } catch (e) {
      if (st.gen === this.gen) this.set('error', { message: e.message });
      return;
    }
    if (st.gen !== this.gen) return;
    const plan = planOf(r);
    const at = Math.min(Number(r.resume_at) || 0, st.early.length);
    // keep what has been (or is being) played; replace any queued draft chunk the verified text changed
    const playing = this.state === 'waiting' ? this.idx - 1 : this.idx;
    const keep = Math.max(at, Math.min(this.chunks.length, playing + 1));
    this.chunks = this.chunks.slice(0, keep).concat(plan.slice(at));
    if (!this.chunks.length) { this.stream = null; this.set('ended'); return; }
    this.kick();
  }

  /** Resume playback if it was waiting for more chunks. */
  kick() {
    if (this.state === 'waiting' || (this.state === 'preparing' && !this.started)) {
      this.started = true;
      this.playIndex(this.state === 'waiting' ? this.idx : 0, this.gen);
    } else if (this.state === 'playing' && this.idx + 1 < this.chunks.length) {
      this.fetchChunk(this.idx + 1).catch(() => {});
    }
  }

  // ---------------------------------------------------------------- synthesis + playback
  fetchChunk(i) {
    const c = this.chunks[i];
    if (!c._url) {
      const body = { text: c.text, voice: (c.kind === 'verse' && this.verseVoice) || this.voice, speed: this.baseSpeed };
      if (c.kind) body.style = c.kind;
      if (c.pause_ms != null) body.pause_ms = c.pause_ms;
      c._url = apiRaw('/api/tts', { method: 'POST', body }).then((r) => r.blob()).then((b) => URL.createObjectURL(b));
      c._url.catch(() => { c._url = null; });
    }
    return c._url;
  }

  async playIndex(i, gen) {
    if (gen !== this.gen) return;
    this.started = true;
    if (i >= this.chunks.length) {
      this.idx = i;
      if (this.stream && !this.stream.finished) { this.set('waiting'); return; }   // more is coming
      this.idx = this.chunks.length;
      this.stream = null;
      this.set('ended');
      return;
    }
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
    if (this.stream) this.stream.gen = gen;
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
    for (const c of this.chunks) if (c._url) c._url.then((u) => URL.revokeObjectURL(u)).catch(() => {});
    this.chunks = [];
    this.idx = 0;
    this.started = false;
    this.stream = null;
    this.currentSpeed = null;
    if (this.state !== 'idle') this.set('idle');
    this.owner = null;
  }
}

let shared = null;
/** The single app-wide speech player (only one reply speaks at a time). */
export function player() { return shared || (shared = new SpeechPlayer()); }
