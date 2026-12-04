// Ananta icon set — drawn for this app on a 24×24 grid, 1.6px round strokes, no fills unless noted.
// Each entry is the inner markup of an <svg viewBox="0 0 24 24">.

const P = {
  mic: '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0"/><path d="M12 17.5V21"/><path d="M9 21h6"/>',
  send: '<path d="M12 19V6"/><path d="M6.5 11.5 12 6l5.5 5.5"/>',
  stop: '<rect x="7" y="7" width="10" height="10" rx="2"/>',
  pause: '<path d="M9 6.5v11"/><path d="M15 6.5v11"/>',
  play: '<path d="M8.5 6.2v11.6a.6.6 0 0 0 .9.5l9-5.8a.6.6 0 0 0 0-1l-9-5.8a.6.6 0 0 0-.9.5Z"/>',
  replay: '<path d="M4.5 12a7.5 7.5 0 1 0 2.2-5.3"/><path d="M4.5 4.5v3.7h3.7"/>',
  speaker: '<path d="M4.5 9.5h3l4-3.5v12l-4-3.5h-3z"/><path d="M15.5 9a4 4 0 0 1 0 6"/><path d="M18 6.5a7.5 7.5 0 0 1 0 11"/>',
  copy: '<rect x="8.5" y="8.5" width="11" height="11" rx="2.2"/><path d="M15.5 8.5V6.7a2.2 2.2 0 0 0-2.2-2.2H6.7a2.2 2.2 0 0 0-2.2 2.2v6.6a2.2 2.2 0 0 0 2.2 2.2h1.8"/>',
  check: '<path d="m5.5 12.5 4 4 9-9.5"/>',
  shield: '<path d="M12 3.5 5 6v5.5c0 4.3 3 7.6 7 9 4-1.4 7-4.7 7-9V6z"/><path d="m9 12 2.2 2.2L15.3 10"/>',
  bookmark: '<path d="M7 4.5h10a.5.5 0 0 1 .5.5v15l-5.5-3.8L6.5 20V5a.5.5 0 0 1 .5-.5Z"/>',
  bookmarkFilled: '<path fill="currentColor" d="M7 4.5h10a.5.5 0 0 1 .5.5v15l-5.5-3.8L6.5 20V5a.5.5 0 0 1 .5-.5Z"/>',
  note: '<path d="M5.5 4.5h13v9l-6 6h-7z"/><path d="M12.5 19.5v-6h6"/><path d="M8.5 8.5h7M8.5 11.5h4"/>',
  journal: '<rect x="5.5" y="3.5" width="13" height="17" rx="1.5"/><path d="M9 3.5v17M12 8h3.5M12 11h3.5"/>',
  book: '<path d="M12 6.5c-1.8-1.3-4.3-2-7.5-2v13c3.2 0 5.7.7 7.5 2 1.8-1.3 4.3-2 7.5-2v-13c-3.2 0-5.7.7-7.5 2Z"/><path d="M12 6.5v13"/>',
  books: '<rect x="4" y="4.5" width="4" height="15" rx="1"/><rect x="9.5" y="4.5" width="4" height="15" rx="1"/><path d="m15.4 6 3.8-1 3 14-3.8 1z" transform="translate(-1.6 0)"/>',
  chat: '<path d="M5 6.5A2.5 2.5 0 0 1 7.5 4h9A2.5 2.5 0 0 1 19 6.5v7a2.5 2.5 0 0 1-2.5 2.5H11l-4.2 3.6c-.3.3-.8 0-.8-.4V16h0A2 2 0 0 1 5 14z"/>',
  study: '<path d="M4 7.5 12 4l8 3.5-8 3.5z"/><path d="M7 9v5c1.4 1.4 3 2 5 2s3.6-.6 5-2V9"/><path d="M20 7.5V13"/>',
  sliders: '<path d="M5 7h8"/><path d="M17 7h2"/><circle cx="15" cy="7" r="2"/><path d="M5 17h2"/><path d="M11 17h8"/><circle cx="9" cy="17" r="2"/><path d="M5 12h3"/><path d="M12 12h7"/><circle cx="10" cy="12" r="2"/>',
  back: '<path d="M14.5 5.5 8 12l6.5 6.5"/>',
  chevronDown: '<path d="m6.5 9.5 5.5 5.5 5.5-5.5"/>',
  chevronRight: '<path d="m9.5 6 6 6-6 6"/>',
  close: '<path d="m6.5 6.5 11 11"/><path d="m17.5 6.5-11 11"/>',
  more: '<circle cx="6" cy="12" r="1.1" fill="currentColor"/><circle cx="12" cy="12" r="1.1" fill="currentColor"/><circle cx="18" cy="12" r="1.1" fill="currentColor"/>',
  trash: '<path d="M5 7h14"/><path d="M10 7V5h4v2"/><path d="M7 7l.8 11.2a1.5 1.5 0 0 0 1.5 1.3h5.4a1.5 1.5 0 0 0 1.5-1.3L17 7"/>',
  search: '<circle cx="10.5" cy="10.5" r="5.5"/><path d="m15 15 4.5 4.5"/>',
  wave: '<path d="M4 12h1.5"/><path d="M8 9v6"/><path d="M11 6v12"/><path d="M14 8.5v7"/><path d="M17 10.5v3"/><path d="M19.5 12H20"/>',
  lock: '<rect x="5.5" y="10.5" width="13" height="9" rx="2"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5"/>',
  external: '<path d="M13.5 5H19v5.5"/><path d="M19 5 11 13"/><path d="M17 14v4a1.5 1.5 0 0 1-1.5 1.5h-9A1.5 1.5 0 0 1 5 18V8.5A1.5 1.5 0 0 1 6.5 7h4"/>',
  sun: '<circle cx="12" cy="12" r="3.8"/><path d="M12 3.5v1.8M12 18.7v1.8M3.5 12h1.8M18.7 12h1.8M6 6l1.3 1.3M16.7 16.7 18 18M6 18l1.3-1.3M16.7 7.3 18 6"/>',
  moon: '<path d="M18.5 14.5A7 7 0 0 1 9.5 5.5a7 7 0 1 0 9 9Z"/>',
  plus: '<path d="M12 5.5v13"/><path d="M5.5 12h13"/>',
  edit: '<path d="M4.5 19.5h4l10-10-4-4-10 10z"/>',
  columns: '<rect x="4" y="5" width="16" height="14" rx="2"/><path d="M12 5v14"/>',
  rows: '<rect x="4" y="5" width="16" height="14" rx="2"/><path d="M4 12h16"/>',
  info: '<circle cx="12" cy="12" r="8"/><path d="M12 11v5"/><path d="M12 8h.01"/>',
  arrowRight: '<path d="M5 12h13"/><path d="m13 6.5 5.5 5.5-5.5 5.5"/>',
  flame: '<path d="M12 3.2c1.6 3 4.8 5.3 4.8 9.2a4.8 4.8 0 0 1-9.6 0c0-2.4 1.4-3.8 2.4-5.1.4 1.4 1.1 2.2 1.9 2.6-.3-2.6.1-4.6.5-6.7Z"/>',
  home: '<path d="M4.5 11 12 4.5l7.5 6.5"/><path d="M6.5 9.5V19h11V9.5"/>',
  download: '<path d="M12 4.5v11"/><path d="m7 11 5 5 5-5"/><path d="M5 19.5h14"/>',
  text: '<path d="M5 7V5h14v2"/><path d="M12 5v14"/><path d="M9.5 19h5"/>',
  phone: '<rect x="7" y="3.5" width="10" height="17" rx="2.2"/><path d="M11 17.5h2"/>',
  catalog: '<path d="M5 5.5h14"/><path d="M5 10h14"/><path d="M5 14.5h9"/><path d="M5 19h6"/>',
  history: '<path d="M4.5 12a7.5 7.5 0 1 0 2.2-5.3"/><path d="M4.5 4.5v3.7h3.7"/><path d="M12 8v4.2l2.8 1.8"/>',
  route: '<circle cx="6.5" cy="18" r="2"/><circle cx="17.5" cy="6" r="2"/><path d="M8.5 18h6.5a3 3 0 0 0 0-6H9a3 3 0 0 1 0-6h6.5"/>',
};

/** Returns a fresh <svg> element for the named icon. */
export function icon(name, { size = 20, label = null, cls = '' } = {}) {
  const ns = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(ns, 'svg');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('width', size);
  svg.setAttribute('height', size);
  svg.setAttribute('fill', 'none');
  svg.setAttribute('stroke', 'currentColor');
  svg.setAttribute('stroke-width', '1.6');
  svg.setAttribute('stroke-linecap', 'round');
  svg.setAttribute('stroke-linejoin', 'round');
  svg.setAttribute('class', ('icon ' + cls).trim());
  if (label) { svg.setAttribute('role', 'img'); svg.setAttribute('aria-label', label); }
  else svg.setAttribute('aria-hidden', 'true');
  svg.innerHTML = P[name] || P.info;
  return svg;
}

/** The Ananta mark: a small oil lamp (dīpa) whose flame is drawn as a single loop — light that does not end.
    Hand-drawn feel: slightly asymmetric curves. */
export function mark({ size = 28, cls = '' } = {}) {
  const ns = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(ns, 'svg');
  svg.setAttribute('viewBox', '0 0 64 64');
  svg.setAttribute('width', size);
  svg.setAttribute('height', size);
  svg.setAttribute('class', ('mark ' + cls).trim());
  svg.setAttribute('aria-hidden', 'true');
  svg.innerHTML = MARK_INNER;
  return svg;
}

export const MARK_INNER = `
  <path class="mark-flame" d="M32.6 7.5c2.9 7.4 10.6 12.6 10.2 22.4-.3 7.3-4.9 12.2-10.9 12.3-6.2.1-10.8-4.6-10.9-11.1-.1-5.9 3.6-9.3 6-12.5.7 3.4 2.3 5.6 4.3 6.5-1.2-6.6.1-12 1.3-17.6Z"
        fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"/>
  <path class="mark-core" d="M32.2 28.6c2.2 2.6 4 4.6 3.9 7.4-.1 2.6-1.8 4.2-4 4.2-2.3 0-3.9-1.7-3.9-4 0-2.7 2.3-4.6 4-7.6Z"
        fill="var(--accent)" opacity=".9"/>
  <path d="M11.5 46.8c6.5 1.9 13.4 2.7 20.6 2.6 7.4-.1 14.2-1 20.4-2.9" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round"/>
  <path d="M14.6 48.2c3 5.6 9.4 8.6 17.6 8.6 8.1 0 14.3-3 17.3-8.9" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round"/>`;
