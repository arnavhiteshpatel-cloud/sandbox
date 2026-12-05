// Thin client for the local Ananta server. Everything goes to the same origin; nothing leaves the machine.
import { MOCK, mockFetch, mockStream } from './mock.js';

export class ApiError extends Error {
  constructor(status, message, data = null) {
    super(message);
    this.status = status;
    this.data = data;
  }
}

const listeners = new Set();
/** Subscribe to connection-level problems ('offline', 'unpaired'). */
export function onApiProblem(fn) { listeners.add(fn); return () => listeners.delete(fn); }
const emit = (kind, detail) => listeners.forEach((fn) => fn(kind, detail));

async function doFetch(path, { method = 'GET', body, form, signal } = {}) {
  const mocked = await mockFetch(path, { method, body });
  if (mocked) return mocked;
  const opts = { method, signal, credentials: 'same-origin', headers: {} };
  if (form) opts.body = form;
  else if (body !== undefined) {
    opts.body = JSON.stringify(body);
    opts.headers['content-type'] = 'application/json';
  }
  try {
    return await fetch(path, opts);
  } catch (e) {
    if (e.name === 'AbortError') throw e;
    emit('offline');
    throw new ApiError(0, 'Ananta’s local server isn’t answering. Is it still running on your Mac?');
  }
}

async function failure(res) {
  let msg = res.statusText || `Error ${res.status}`;
  let data = null;
  try {
    data = await res.json();
    const d = data.detail ?? data.error;
    if (d) msg = typeof d === 'string' ? d : JSON.stringify(d);
  } catch { /* not JSON */ }
  // 401 on this Mac: the browser is not signed in (open Ananta from its app); elsewhere: the device is not paired
  if (res.status === 401) emit(data && data.code === 'owner_login' ? 'signin' : 'unpaired', msg);
  return new ApiError(res.status, msg, data);
}

/** JSON request. Throws ApiError with a human-readable message on failure. */
export async function api(path, opts = {}) {
  const res = await doFetch(path, opts);
  if (!res.ok) throw await failure(res);
  const ct = res.headers.get('content-type') || '';
  return ct.includes('json') ? res.json() : res.text();
}

/** Raw response (for audio). */
export async function apiRaw(path, opts = {}) {
  const res = await doFetch(path, opts);
  if (!res.ok) throw await failure(res);
  return res;
}

export const get = (p, o) => api(p, o);
export const post = (p, body, o = {}) => api(p, { ...o, method: 'POST', body });
export const put = (p, body, o = {}) => api(p, { ...o, method: 'PUT', body });
export const patch = (p, body, o = {}) => api(p, { ...o, method: 'PATCH', body });
export const del = (p, o = {}) => api(p, { ...o, method: 'DELETE' });

/**
 * Sends a message and reads the server-sent event stream (POST, so EventSource can't be used).
 * onEvent receives each parsed event: stage, safety, sources, delta, final, error, done.
 * Always ends with a 'done' event (synthesized if the stream breaks).
 */
export async function streamMessage(cid, payload, onEvent, signal) {
  if (MOCK && cid.startsWith('m_')) {
    try { await mockStream(cid, payload, onEvent, signal); }
    catch (e) { if (e.name !== 'AbortError') onEvent({ type: 'error', message: e.message }); onEvent({ type: 'done', aborted: e.name === 'AbortError' }); }
    return;
  }
  let res;
  try {
    res = await fetch(`/api/conversations/${encodeURIComponent(cid)}/messages`, {
      method: 'POST', credentials: 'same-origin', signal,
      headers: { 'content-type': 'application/json', accept: 'text/event-stream' },
      body: JSON.stringify(payload),
    });
  } catch (e) {
    if (e.name === 'AbortError') { onEvent({ type: 'done', aborted: true }); return; }
    onEvent({ type: 'error', message: 'Ananta’s local server isn’t answering. Is it still running on your Mac?' });
    onEvent({ type: 'done' });
    return;
  }
  if (!res.ok) {
    const err = await failure(res);
    onEvent({ type: 'error', message: err.message, status: err.status });
    onEvent({ type: 'done' });
    return;
  }
  const reader = res.body.getReader();
  const dec = new TextDecoder();
  let buf = '';
  let sawDone = false;
  const flush = (block) => {
    const data = block.split(/\r?\n/).filter((l) => l.startsWith('data:')).map((l) => l.slice(5).replace(/^ /, '')).join('\n');
    if (!data) return;
    try {
      const ev = JSON.parse(data);
      if (ev.type === 'done') sawDone = true;
      onEvent(ev);
    } catch { /* ignore malformed line */ }
  };
  try {
    for (;;) {
      const { value, done } = await reader.read();
      if (done) break;
      buf += dec.decode(value, { stream: true });
      let m;
      while ((m = buf.match(/\r?\n\r?\n/))) {
        flush(buf.slice(0, m.index));
        buf = buf.slice(m.index + m[0].length);
      }
    }
    if (buf.trim()) flush(buf);
  } catch (e) {
    if (e.name === 'AbortError') { onEvent({ type: 'done', aborted: true }); return; }
    onEvent({ type: 'error', message: 'The connection was interrupted before the reply finished.' });
  }
  if (!sawDone) onEvent({ type: 'done' });
}

export { MOCK };
