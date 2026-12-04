// Small DOM and interaction helpers shared by every view. No framework: `h()` builds elements.
import { icon } from './icons.js';

/**
 * h('div.card#id', {onclick, class, style, aria-*, data-*, html}, ...children)
 * Children may be strings, nodes, arrays, or null/false (skipped).
 */
export function h(sel, attrs, ...children) {
  if (attrs && (attrs instanceof Node || typeof attrs !== 'object' || Array.isArray(attrs))) {
    children.unshift(attrs);
    attrs = null;
  }
  const m = sel.match(/^([a-z0-9-]+)?((?:[.#][\w-]+)*)$/i);
  const el = document.createElement((m && m[1]) || 'div');
  if (m && m[2]) {
    for (const part of m[2].match(/[.#][\w-]+/g)) {
      if (part[0] === '.') el.classList.add(part.slice(1));
      else el.id = part.slice(1);
    }
  }
  if (attrs) {
    for (const [k, v] of Object.entries(attrs)) {
      if (v === null || v === undefined || v === false) continue;
      if (k === 'class') el.className = [el.className, v].filter(Boolean).join(' ');
      else if (k === 'style' && typeof v === 'object') Object.assign(el.style, v);
      else if (k === 'html') el.innerHTML = v;
      else if (k === 'text') el.textContent = v;
      else if (k.startsWith('on') && typeof v === 'function') el.addEventListener(k.slice(2).toLowerCase(), v);
      else if (k === 'dataset') Object.assign(el.dataset, v);
      else if (k === 'value') el.value = v;
      else if (k in el && typeof v !== 'string' && k !== 'list') el[k] = v;
      else el.setAttribute(k, v === true ? '' : v);
    }
  }
  append(el, children);
  return el;
}

export function append(el, children) {
  for (const c of children.flat(Infinity)) {
    if (c === null || c === undefined || c === false || c === true) continue;
    el.append(c instanceof Node ? c : document.createTextNode(String(c)));
  }
  return el;
}

export const $ = (sel, root = document) => root.querySelector(sel);
export const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

/** Icon button with an accessible label (and optional visible text). */
export function iconButton(name, label, onclick, { cls = '', text = null, size = 20, attrs = {} } = {}) {
  return h('button', { type: 'button', class: ('btn-icon ' + cls).trim(), 'aria-label': label, title: label, onclick, ...attrs },
    icon(name, { size }), text ? h('span', text) : null);
}

export function button(text, onclick, { cls = 'btn', icon: ic = null, attrs = {} } = {}) {
  return h('button', { type: 'button', class: cls, onclick, ...attrs }, ic ? icon(ic, { size: 18 }) : null, h('span', text));
}

export function escapeHtml(s) {
  return String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

/** Detects the dominant Indic script of a string, for font and line-height choices. */
export function scriptClass(text, lang) {
  const s = String(text || '');
  if (/[ऀ-ॿ]/.test(s)) return 'deva';
  if (/[઀-૿]/.test(s)) return 'gujr';
  if (/[஀-௿]/.test(s)) return 'taml';
  if (lang === 'sa' || lang === 'pi') return 'sa-latn';
  return '';
}

/** A text block with the right font for its script, and a lang attribute for screen readers. */
export function scriptText(text, lang, { tag = 'div', cls = '' } = {}) {
  const sc = scriptClass(text, lang);
  const langAttr = lang ? (sc === 'sa-latn' ? `${lang}-Latn` : lang) : null;
  return h(tag, { class: ['pre', sc, cls].filter(Boolean).join(' '), lang: langAttr }, text || '');
}

// ------------------------------------------------------------------ time
export function fmtElapsed(sec) {
  sec = Math.max(0, Math.floor(sec));
  const m = Math.floor(sec / 60), s = sec % 60;
  return `${m}:${String(s).padStart(2, '0')}`;
}

export function fmtDuration(sec) {
  if (sec == null) return '';
  sec = Math.round(sec);
  if (sec < 60) return `${sec} s`;
  const m = Math.floor(sec / 60), s = sec % 60;
  return s ? `${m} min ${s} s` : `${m} min`;
}

export function fmtDate(ts) {
  if (!ts) return '';
  const d = new Date(ts * 1000), now = new Date();
  const time = d.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });
  const day = new Date(d.getFullYear(), d.getMonth(), d.getDate());
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  const diff = Math.round((today - day) / 86400000);
  if (diff === 0) return `Today, ${time}`;
  if (diff === 1) return `Yesterday, ${time}`;
  if (diff < 7) return d.toLocaleDateString([], { weekday: 'long' });
  if (d.getFullYear() === now.getFullYear()) return d.toLocaleDateString([], { day: 'numeric', month: 'short' });
  return d.toLocaleDateString([], { day: 'numeric', month: 'short', year: 'numeric' });
}

// ------------------------------------------------------------------ responsive
export const isNarrow = () => window.matchMedia('(max-width: 719px)').matches;
export const finePointer = () => window.matchMedia('(pointer: fine)').matches;

export function debounce(fn, ms = 250) {
  let t;
  return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); };
}

// ------------------------------------------------------------------ toast
export function toast(message, { action = null, timeout = 3800 } = {}) {
  const root = document.getElementById('toast-root');
  const el = h('div.toast', h('span', message),
    action ? h('button.toast-action', { type: 'button', onclick: () => { action.run(); el.remove(); } }, action.label) : null);
  root.append(el);
  requestAnimationFrame(() => el.classList.add('in'));
  setTimeout(() => { el.classList.remove('in'); setTimeout(() => el.remove(), 400); }, timeout);
}

// ------------------------------------------------------------------ overlays
const overlayStack = [];

/** Closes the top-most overlay (sheet, dialog, inline card). Returns true if something closed. */
export function closeTopOverlay() {
  const top = overlayStack.pop();
  if (top) { top(); return true; }
  return false;
}
/** Closes every open overlay (used on navigation). */
export function closeAllOverlays() {
  for (const fn of [...overlayStack].reverse()) {
    if (fn.persistent) continue;   // e.g. onboarding survives the first route render
    removeOverlay(fn);
    fn();
  }
}
export function pushOverlay(closeFn) { overlayStack.push(closeFn); }
export function removeOverlay(closeFn) {
  const i = overlayStack.indexOf(closeFn);
  if (i >= 0) overlayStack.splice(i, 1);
}

/** Bottom sheet (mobile) / centered panel (desktop). Returns {close}. */
export function openSheet(content, { title = '', label = '', onClose = null, wide = false } = {}) {
  const root = document.getElementById('sheet-root');
  const prevFocus = document.activeElement;
  const panel = h('div.sheet' + (wide ? '.wide' : ''), { role: 'dialog', 'aria-modal': 'true', 'aria-label': label || title || 'Details' },
    h('div.sheet-grip', { 'aria-hidden': 'true' }),
    h('div.sheet-head',
      title ? h('h2.sheet-title', title) : h('span'),
      iconButton('close', 'Close', () => close())),
    h('div.sheet-body', content));
  const backdrop = h('div.sheet-backdrop', { onclick: () => close() });
  const wrap = h('div.sheet-wrap', backdrop, panel);
  root.append(wrap);
  document.body.classList.add('has-sheet');
  requestAnimationFrame(() => wrap.classList.add('open'));
  let closed = false;
  function close() {
    if (closed) return;
    closed = true;
    removeOverlay(close);
    wrap.classList.remove('open');
    setTimeout(() => { wrap.remove(); if (!root.children.length) document.body.classList.remove('has-sheet'); }, 280);
    if (prevFocus && prevFocus.focus) prevFocus.focus({ preventScroll: true });
    onClose && onClose();
  }
  pushOverlay(close);
  // focus the first focusable element inside the body, else the panel
  setTimeout(() => {
    const f = panel.querySelector('.sheet-body button, .sheet-body a[href], .sheet-body input, .sheet-body textarea') || panel.querySelector('.btn-icon');
    f && f.focus({ preventScroll: true });
  }, 60);
  // simple focus trap
  panel.addEventListener('keydown', (e) => {
    if (e.key !== 'Tab') return;
    const items = $$('button, a[href], input, textarea, select, [tabindex]:not([tabindex="-1"])', panel).filter((x) => !x.disabled && x.offsetParent);
    if (!items.length) return;
    const first = items[0], last = items[items.length - 1];
    if (e.shiftKey && document.activeElement === first) { last.focus(); e.preventDefault(); }
    else if (!e.shiftKey && document.activeElement === last) { first.focus(); e.preventDefault(); }
  });
  // swipe the grip down to dismiss (touch)
  let y0 = null;
  panel.querySelector('.sheet-grip').addEventListener('touchstart', (e) => { y0 = e.touches[0].clientY; }, { passive: true });
  panel.querySelector('.sheet-grip').addEventListener('touchend', (e) => {
    if (y0 !== null && e.changedTouches[0].clientY - y0 > 60) close();
    y0 = null;
  });
  return { close, panel };
}

/** Promise-based confirmation, styled like the rest of the app. */
export function confirmDialog(message, { confirmLabel = 'Confirm', cancelLabel = 'Cancel', danger = false, detail = '' } = {}) {
  return new Promise((resolve) => {
    let done = false;
    const finish = (v) => { if (!done) { done = true; resolve(v); s.close(); } };
    const body = h('div.confirm',
      h('p.confirm-msg', message),
      detail ? h('p.small.muted', detail) : null,
      h('div.row.end',
        button(cancelLabel, () => finish(false), { cls: 'btn btn-quiet' }),
        button(confirmLabel, () => finish(true), { cls: danger ? 'btn btn-danger' : 'btn btn-primary' })));
    const s = openSheet(body, { label: message, onClose: () => { if (!done) { done = true; resolve(false); } } });
  });
}

export async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    // Fallback for non-secure contexts (iPhone over plain http)
    const ta = h('textarea', { style: { position: 'fixed', opacity: '0' } }, text);
    document.body.append(ta);
    ta.select();
    let ok = false;
    try { ok = document.execCommand('copy'); } catch { ok = false; }
    ta.remove();
    return ok;
  }
}

/** Auto-growing textarea: grows with content up to max-height set in CSS. */
export function autogrow(ta) {
  const fit = () => {
    ta.style.height = 'auto';
    ta.style.height = Math.min(ta.scrollHeight + 2, parseInt(getComputedStyle(ta).maxHeight) || 9999) + 'px';
  };
  ta.addEventListener('input', fit);
  requestAnimationFrame(fit);
  return fit;
}

/** A segmented control (radio group). */
export function segmented(name, options, value, onchange, { label = '' } = {}) {
  const group = h('div.segmented', { role: 'radiogroup', 'aria-label': label || name });
  for (const o of options) {
    const id = `seg-${name}-${o.value}`;
    const input = h('input', { type: 'radio', name, id, value: o.value, checked: o.value === value });
    input.addEventListener('change', () => onchange(o.value));
    group.append(input, h('label', { for: id }, o.icon ? icon(o.icon, { size: 16 }) : null, h('span', o.label)));
  }
  return group;
}

/** An accessible on/off switch. */
export function toggle(label, checked, onchange, { id = null, hint = '' } = {}) {
  id = id || 'tg-' + Math.random().toString(36).slice(2, 8);
  const input = h('input.switch-input', { type: 'checkbox', id, role: 'switch', checked: !!checked });
  input.addEventListener('change', () => onchange(input.checked, input));
  return h('div.switch-row',
    h('label.switch-label', { for: id }, h('span.switch-text', label), hint ? h('span.switch-hint', hint) : null),
    h('span.switch', input, h('span.switch-track', { 'aria-hidden': 'true' })));
}

export function spinner(label = 'Loading') {
  return h('div.loading', { role: 'status' }, h('span.breath', { 'aria-hidden': 'true' }), h('span.sr-only', label));
}

export function emptyState(title, text, action = null) {
  return h('div.empty', h('p.empty-title.serif', title), text ? h('p.muted', text) : null, action);
}

export function errorState(err, retry = null) {
  const msg = (err && err.message) || String(err);
  return h('div.empty.error-state', h('p.empty-title.serif', 'Something didn’t load'), h('p.muted', msg),
    retry ? button('Try again', retry, { cls: 'btn btn-quiet' }) : null);
}

/** Highlights (escaped) query terms inside text; returns HTML. */
export function highlight(text, query, maxLen = 260) {
  const s = String(text || '');
  const terms = String(query || '').toLowerCase().split(/\s+/).filter((t) => t.length > 1).map((t) => t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
  let start = 0;
  if (terms.length && s.length > maxLen) {
    const idx = s.toLowerCase().search(new RegExp(terms.join('|')));
    if (idx > 80) start = s.lastIndexOf(' ', idx - 60) + 1 || idx - 60;
  }
  let snippet = s.slice(start, start + maxLen);
  const pre = start > 0 ? '… ' : '';
  const post = start + maxLen < s.length ? ' …' : '';
  snippet = escapeHtml(snippet);
  if (terms.length) snippet = snippet.replace(new RegExp(`(${terms.join('|')})`, 'gi'), '<mark>$1</mark>');
  return pre + snippet + post;
}
