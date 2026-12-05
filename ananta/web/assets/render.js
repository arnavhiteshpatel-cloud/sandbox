// Rendering of guide replies: paragraphs with citation chips, source cards (inline on desktop, bottom sheet on
// mobile), the sources list, the plain-language verification report and the crisis-support card.
import { h, iconButton, button, escapeHtml, scriptText, isNarrow, openSheet, toast, pushOverlay, removeOverlay } from './ui.js';
import { icon } from './icons.js';
import { kindInfo, rightsInfo, schoolName } from './names.js';
import { post } from './api.js';
import { go } from './router.js';

const MARKER = /\[((?:N|C|D)?\d{1,2})\]/g;

// ------------------------------------------------------------------ text → HTML
function inline(s) {
  let out = escapeHtml(s);
  out = out.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
  out = out.replace(/(^|[\s(])\*(?!\s)([^*]+?)\*(?=[\s).,;:!?]|$)/g, '$1<em>$2</em>');
  out = out.replace(/(^|[\s(])_(?!\s)([^_]+?)_(?=[\s).,;:!?]|$)/g, '$1<em>$2</em>');
  out = annotate(out);
  // citation markers → chips; runs of adjacent markers sit together
  out = out.replace(/\s*((?:\[(?:N|C|D)?\d{1,2}\])+)/g, (all, run) => {
    const chips = [...run.matchAll(MARKER)].map((m) => {
      const ref = m[1];
      const note = /^[NCD]/.test(ref);
      const what = ref[0] === 'D' ? 'How traditions differ' : note ? 'Ananta note' : 'Source';
      return `<button type="button" class="cite${note ? ' cite-note' : ''}" data-ref="${ref}" aria-expanded="false" aria-label="${what} ${ref}">${ref}</button>`;
    }).join('');
    return `<sup class="cites">${chips}</sup>`;
  });
  return out;
}

// ------------------------------------------------------------------ the checker's notes, rendered gently
// The verifier (ananta/guide/verify.py) writes short notes into the reply in brackets. They are shown as quiet,
// tappable notes — not alarms — each with a plain explanation. Markers inside them ("source [2]") are kept as text,
// never turned into chips.
export const ANNOTATIONS = [
  { kind: 'unverified', re: /\((wording not found in the sources)\)/,
    explain: 'These words were written as a quotation, but they are not in the cited source, so the quotation marks and the citation were taken away. The thought may still be worth weighing — just not as the text’s own words.' },
  { kind: 'mismatch', re: /\((this does not match source \[(\d{1,2})\])\)/,
    explain: 'A small checker on your Mac compared this sentence with the source it cites and found that the source seems to say something different. Open the source and read it for yourself.' },
  { kind: 'conclusion', re: /\((source \[(\d{1,2})\] does not say this)\)/,
    explain: 'The passage is real, but it does not draw this conclusion — the reply did. Read the source itself before giving the conclusion any weight.' },
  { kind: 'commentary', re: /\(((?:[^()]{1,80}?&#39;s|[^()]{1,80}?’s|a) commentary on [^()]{1,80}?, not the [^()]{1,60}? itself)\)/,
    explain: 'These words come from a commentator explaining the text, not from the text itself.' },
  { kind: 'repointed', re: /\((these words are from [^()]{1,160}?, not [^()]{1,80}?)\)/,
    explain: 'The quotation was credited to the wrong source; the citation now points to the passage that contains the words.' },
  { kind: 'yours', re: /\((these are your words, not the scripture(?:&#39;|’)s)\)/,
    explain: 'Here the reply is quoting you back, not scripture.' },
  { kind: 'abridged', re: /\((abridged: the words left out include a negation)\)/,
    explain: 'Some words were left out of this quotation, including a “not” or “never”. Open the source to read the whole sentence.' },
  { kind: 'ref', re: /\((this reference could not be verified in the library)\)/,
    explain: 'Ananta looked for this reference in your library and could not find it, so treat it with care.' },
  { kind: 'ref', re: /\((not verified: this work is not in the library)\)/,
    explain: 'This work is not in your library, so the reference could not be checked.' },
  // replies saved before December 2026 marked unverified quotations this way
  { kind: 'unverified', re: /\((paraphrase)\)/,
    explain: 'This could not be found word for word in the sources, so it is shown as a paraphrase.' },
];

/** Escaped HTML → the same with the checker's notes wrapped as gentle, explainable annotations. */
export function annotate(html) {
  let out = html;
  for (const a of ANNOTATIONS) {
    const re = new RegExp('\\s?' + a.re.source, 'g');
    out = out.replace(re, (all, text) => {
      const shown = String(text).replace(/\[(\d{1,2})\]/g, '&#91;$1&#93;');
      return ` <span class="annot annot-${a.kind}" role="button" tabindex="0" aria-expanded="false" data-explain="${escapeHtml(a.explain)}">(${shown})</span>`;
    });
  }
  return out;
}

let explainSeq = 0;
function toggleExplain(el) {
  const open = el.getAttribute('aria-controls') && document.getElementById(el.getAttribute('aria-controls'));
  if (open) {
    open.remove();
    el.removeAttribute('aria-controls');
    el.setAttribute('aria-expanded', 'false');
    return;
  }
  // the explanation goes after the paragraph, so the sentence it explains is not split in two
  const id = 'annot-x' + (++explainSeq);
  const block = el.closest('p, li') || el;
  block.after(h('p.annot-explain#' + id, { role: 'note' }, el.dataset.explain || ''));
  el.setAttribute('aria-controls', id);
  el.setAttribute('aria-expanded', 'true');
}

/** Renders reply text (light markdown + citation markers) into a container element. */
export function renderText(text, el = h('div.reply-text')) {
  const blocks = String(text || '').replace(/\r\n/g, '\n').trim().split(/\n{2,}/);
  const html = [];
  for (const block of blocks) {
    const lines = block.split('\n').filter((l) => l.trim());
    if (!lines.length) continue;
    const bullet = /^\s*[-*•]\s+/, num = /^\s*\d+[.)]\s+/;
    if (lines.every((l) => bullet.test(l))) {
      html.push('<ul>' + lines.map((l) => `<li>${inline(l.replace(bullet, ''))}</li>`).join('') + '</ul>');
    } else if (lines.every((l) => num.test(l))) {
      html.push('<ol>' + lines.map((l) => `<li>${inline(l.replace(num, ''))}</li>`).join('') + '</ol>');
    } else if (/^#{1,4}\s/.test(lines[0])) {
      html.push(`<p class="reply-heading">${inline(lines[0].replace(/^#+\s*/, ''))}</p>`);
      if (lines.length > 1) html.push(`<p>${lines.slice(1).map(inline).join('<br>')}</p>`);
    } else {
      html.push(`<p>${lines.map(inline).join('<br>')}</p>`);
    }
  }
  el.innerHTML = html.join('');
  return el;
}

/** Plain text for copying / speaking: markers and markdown removed. */
export function plainText(text) {
  return String(text || '').replace(MARKER, '').replace(/\*\*(.+?)\*\*/g, '$1').replace(/[ \t]+([.,;:])/g, '$1').replace(/ {2,}/g, ' ').trim();
}

// ------------------------------------------------------------------ source data
/** Looks up a marker ('1', 'N1', 'C2') in a reply's citations / notes. */
export function lookup(ref, data) {
  if (/^[NCD]/.test(ref)) {
    const n = (data.notes || {})[ref];
    return n ? { ...n, _note: true, _ref: ref } : null;
  }
  const c = (data.citations || []).find((x) => String(x.n) === ref);
  return c ? { ...c, _ref: ref } : null;
}

// ------------------------------------------------------------------ source card
/** Route suffix that keeps reading opened from a private conversation out of the reading history. */
export const privateQuery = (isPrivate, sep = '?') => (isPrivate ? `${sep}private=1` : '');

// Who speaks the verse. Only the verse itself (`speakers`) is labelled as speech; a commentary card carries the
// verse's speakers as `verse_speakers`, and its words are the commentator's.
function speakerLine(item) {
  const names = (list) => list.map((sp) => sp.name + (sp.addressee ? `, addressing ${sp.addressee}` : '')).join('; ');
  if (item.speakers && item.speakers.length) return h('p.source-speaker', `Spoken by ${names(item.speakers)}`);
  if (item.verse_speakers && item.verse_speakers.length) {
    return h('p.source-speaker', `Commentary on words of ${item.verse_speakers.map((sp) => sp.name).join('; ')} — the commentator’s words, not theirs`);
  }
  return null;
}

/** Whose words these are: the text itself, a commentator's reading, or Ananta's own note. */
export function voiceOf(item) {
  if (item._note || item.kind === 'note') return { cls: 'ananta', label: 'Ananta’s own note', detail: 'not scripture' };
  const k = String(item.kind || '');
  if (k.startsWith('commentary') || k === 'summary') {
    const who = String(item.author || '').split(';')[0].trim();
    return { cls: 'commentary', label: 'A commentator’s reading', detail: who || null };
  }
  return { cls: 'scripture', label: 'Scripture', detail: k === 'original' ? 'original text' : k === 'word-meanings' ? 'word meanings' : 'in translation' };
}

/** One line on where the passage sits: who speaks to whom, and the moment (from Ananta's checked reading notes).
 *  `setting` comes from the server (ananta/server/understanding.py card_setting); nothing is made up here. */
function settingLine(item) {
  const st = item.setting;
  if (!st || !(st.who || st.moment)) return null;
  const line = h('p.source-setting', st.who ? h('span.setting-who', st.who) : null,
    st.who && st.moment ? h('span.setting-sep', { 'aria-hidden': 'true' }, ' · ') : null,
    st.moment ? h('span.setting-moment', st.moment) : null);
  if (!st.context || st.context === st.moment) return st.moment ? h('div.source-setting-wrap', line, h('p.setting-src', 'Setting from Ananta’s reading notes — not scripture')) : line;
  return h('details.source-setting-wrap', h('summary', line),
    h('p.setting-context', st.context),
    h('p.setting-src', `From Ananta’s reading notes${st.locus ? ` on ${st.locus}` : ''} — not scripture`));
}

export function sourceCard(item, { onAsk = null, onClose = null, compact = false, isPrivate = false } = {}) {
  if (item._note) return noteCard(item, { onAsk, onClose });
  const k = kindInfo(item.kind);
  const pid = (item.pids || [])[0];
  const r = rightsInfo(item.rights_class);
  // Long passages (and the original of a multi-verse range) start folded; one button opens both.
  const longText = (item.text || '').length > 700;
  const longOrig = (item.original_text || '').length > 420;
  const long = longText || longOrig;
  const text = h('blockquote.source-text' + (longText ? '.clamped' : ''), scriptText(item.text, item.lang));
  const original = item.original_text ? h('div.source-original' + (longOrig ? '.clamped' : ''),
    h('div.caps', 'Original' + (item.original_edition ? ` · ${item.original_edition}` : '')),
    scriptText(item.original_text, 'sa', { cls: 'original-text' }),
    item.original_translit ? scriptText(item.original_translit, 'sa', { cls: 'iast' }) : null) : null;
  const folded = [longText ? text : null, longOrig ? original : null].filter(Boolean);
  const v = voiceOf(item);
  const card = h('article.source-card.kind-' + k.cls + '.voice-' + v.cls, { 'aria-label': `Source ${item._ref || item.n}: ${item.label} — ${v.label}` },
    h('header.source-head',
      h('div.source-meta',
        h('span.voice-tag.voice-' + v.cls, v.label, v.detail ? h('span.voice-detail', `· ${v.detail}`) : null),
        item.mentioned_only ? h('span.badge.badge-quiet', 'Mentioned') : null,
        h('span.source-n', `[${item._ref || item.n}]`)),
      onClose ? iconButton('close', 'Close source', onClose, { cls: 'source-close' }) : null),
    h('h3.source-label.serif', item.label || item.work_title || 'Source'),
    settingLine(item),
    h('p.source-edition', [item.edition_title, item.author && !(item.edition_title || '').includes(item.author) ? item.author : null].filter(Boolean).join(' · ')),
    item.setting && item.setting.who ? null : speakerLine(item),
    text,
    longText ? moreButton(folded) : null,
    item.translit && !item.original_text ? h('div.source-translit', scriptText(item.translit, 'sa', { cls: 'iast' })) : null,
    original,
    longOrig && !longText ? moreButton(folded) : null,
    item.mentioned_only ? h('p.small.muted', 'This passage was referred to in the reply and attached so you can check it.') : null,
    h('p.source-rights', h('span.rights-tag', r.short), ' ', item.attribution || ''),
    compact ? null : h('div.source-actions',
      pid ? button('Read in context', () => go(`/read/${encodeURIComponent(item.edition_id)}?pid=${encodeURIComponent(pid)}${privateQuery(isPrivate, '&')}`), { cls: 'btn btn-small', icon: 'book' }) : null,
      pid ? button('Compare translations', () => go(`/passage/${encodeURIComponent(pid)}${privateQuery(isPrivate)}`), { cls: 'btn btn-small', icon: 'columns' }) : null,
      pid ? saveButton(pid, item.label) : null,
      onAsk ? button('Ask about this', () => onAsk(`About ${item.label}${item.text ? ` (“${item.text.slice(0, 140).trim()}${item.text.length > 140 ? '…' : ''}”)` : ''}: `), { cls: 'btn btn-small', icon: 'chat' }) : null));
  return card;
}

function moreButton(els) {
  return h('button.link-btn.more-btn', { type: 'button', 'aria-expanded': 'false', onclick: (e) => {
    const open = els[0].classList.contains('clamped');
    els.forEach((el) => el.classList.toggle('clamped', !open));
    e.currentTarget.textContent = open ? 'Show less' : 'Show the full passage';
    e.currentTarget.setAttribute('aria-expanded', String(open));
  } }, 'Show the full passage');
}

const NOTE_KIND = { narrative: 'Story note', concept: 'Concept note', doctrine: 'How traditions differ' };

function noteCard(item, { onAsk, onClose }) {
  const sub = NOTE_KIND[item.type] || 'Note';
  const positions = item.type === 'doctrine' && item.doctrine && Array.isArray(item.doctrine.positions) ? item.doctrine.positions : null;
  const body = positions ? h('div.positions', positions.map((p) => h('section.position',
    h('h4.position-school', schoolName(p.school)),
    h('p.position-text', p.position || ''),
    p.key_texts && p.key_texts.length ? h('p.position-texts', h('span.caps', 'Key texts'), h('span', p.key_texts.join(' · '))) : null,
    p.practical_consequence ? h('p.position-practice', h('span.caps', 'In practice'), h('span', p.practical_consequence)) : null)))
    : h('div.note-text.pre', item.note || '');
  const disclaimer = item.type === 'doctrine'
    ? 'Ananta’s curated summary of how schools answer this question, prepared from scholarly sources — not scripture, and not a ruling. Each tradition is presented in its own terms.'
    : 'An AI-curated summary written for Ananta — not scripture, and never quoted as such. Check the text locations it lists.';
  return h('article.source-card.kind-note', { 'aria-label': `${sub} ${item._ref}: ${item.title}` },
    h('header.source-head',
      h('div.source-meta', h('span.voice-tag.voice-ananta', 'Ananta’s own note', h('span.voice-detail', '· not scripture')), h('span.badge.badge-quiet', sub), h('span.source-n', `[${item._ref}]`)),
      onClose ? iconButton('close', 'Close note', onClose, { cls: 'source-close' }) : null),
    h('h3.source-label.serif', item.title || 'Note'),
    body,
    h('p.source-rights', icon('info', { size: 15 }), h('span', disclaimer)),
    onAsk ? h('div.source-actions', button('Ask about this', () => onAsk(item.type === 'doctrine' ? `On “${item.title}”, how would my tradition see it? ` : `About the story of ${item.title}: `), { cls: 'btn btn-small', icon: 'chat' })) : null);
}

function saveButton(pid, label) {
  const b = button('Save', async () => {
    b.disabled = true;
    try {
      await post('/api/bookmarks', { pid, label: label || '' });
      b.replaceChildren(icon('bookmarkFilled', { size: 18 }), h('span', 'Saved'));
      toast('Saved to Study › Bookmarks', { action: { label: 'Open', run: () => go('/study?tab=bookmarks') } });
    } catch (e) {
      b.disabled = false;
      toast('Could not save: ' + e.message);
    }
  }, { cls: 'btn btn-small', icon: 'bookmark' });
  return b;
}

// ------------------------------------------------------------------ chip interactions
/**
 * Makes citation chips inside `root` open their source: inline beneath the paragraph on wide screens,
 * as a bottom sheet on phones. `getData()` returns {citations, notes} (it may change while streaming).
 */
export function wireCitations(root, getData, { onAsk = null, isPrivate = false } = {}) {
  const priv = () => !!(typeof isPrivate === 'function' ? isPrivate() : isPrivate);
  let open = null;   // {ref, card, chip, closer}
  function closeInline() {
    if (!open) return;
    const { card, chip, closer } = open;
    open = null;
    removeOverlay(closer);
    chip && chip.setAttribute('aria-expanded', 'false');
    card.classList.remove('in');
    setTimeout(() => card.remove(), 220);
    chip && chip.isConnected && chip.focus({ preventScroll: true });
  }
  root.addEventListener('keydown', (e) => {
    const a = e.target.closest && e.target.closest('.annot');
    if (a && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); toggleExplain(a); }
  });
  root.addEventListener('click', (e) => {
    const annot = e.target.closest('.annot');
    if (annot && root.contains(annot)) { toggleExplain(annot); return; }
    const chip = e.target.closest('.cite, [data-open-ref]');
    if (!chip || !root.contains(chip)) return;
    e.preventDefault();
    const ref = chip.dataset.ref || chip.dataset.openRef;
    const item = lookup(ref, getData());
    if (!item) { toast('This source is not available yet.'); return; }
    if (isNarrow()) {
      const s = openSheet(sourceCard(item, { onAsk: onAsk && ((t) => { s.close(); onAsk(t); }), isPrivate: priv() }), { label: `Source ${ref}` });
      return;
    }
    const sameChip = open && open.chip === chip;
    closeInline();
    if (sameChip) return;
    // the inline card goes after the block-level element (paragraph, list, row) that holds the chip
    let anchor = chip;
    while (anchor.parentElement && !anchor.parentElement.matches('.reply-text, .sources-items, .inline-host')) anchor = anchor.parentElement;
    const closer = () => closeInline();
    const card = sourceCard(item, { onAsk, onClose: closer, isPrivate: priv() });
    card.classList.add('inline-card');
    anchor.after(card);
    chip.setAttribute('aria-expanded', 'true');
    open = { ref, card, chip, closer };
    pushOverlay(closer);
    requestAnimationFrame(() => card.classList.add('in'));
    // bring the card into view without pushing its top (and the chip's paragraph) off screen
    const r = card.getBoundingClientRect();
    const bottomLimit = window.innerHeight - 130;
    if (r.bottom > bottomLimit) window.scrollBy({ top: Math.min(r.bottom - bottomLimit, r.top - 110), behavior: 'smooth' });
  });
  return { close: closeInline };
}

/** "Sources (n)" — a collapsed list of the citations and notes a reply uses. Passages that were found but that the
 *  reply never cites sit in a second, closed list: shown first, an unused passage reads as advice the reply gives (the
 *  benchmark showed Bhīṣma on enduring abuse under a reply to someone disclosing abuse). `data.used` holds the markers
 *  the checker found in the reply; without it (a draft still streaming) every source counts as used. */
export function sourcesList(data) {
  const cits = data.citations || [];
  const notes = Object.entries(data.notes || {});
  if (!cits.length && !notes.length) return null;
  const used = Array.isArray(data.used) ? new Set(data.used.map(String)) : null;
  const isUsed = (ref) => !used || used.has(ref);
  const citRow = (c) => {
    const k = kindInfo(c.kind);
    const v = voiceOf(c);
    return h('li', h('button.source-row', { type: 'button', 'data-open-ref': String(c.n) },
      h('span.source-row-n.voice-' + v.cls, String(c.n)),
      h('span.source-row-main', h('span.source-row-label', c.label),
        c.setting && (c.setting.who || c.setting.moment) ? h('span.source-row-setting', [c.setting.who, c.setting.moment].filter(Boolean).join(' · ')) : null,
        h('span.source-row-ed', c.edition_title || '')),
      h('span.badge.kind-' + k.cls, v.cls === 'commentary' ? 'Commentary' : k.short)));
  };
  const noteRow = ([ref, n]) => h('li', h('button.source-row', { type: 'button', 'data-open-ref': ref },
    h('span.source-row-n.note', ref),
    h('span.source-row-main', h('span.source-row-label', n.title || 'Note'), h('span.source-row-ed', NOTE_KIND[n.type] || 'Note')),
    h('span.badge.kind-note', 'Ananta note')));
  const items = h('ul.sources-items');
  const rest = h('ul.sources-items');
  for (const c of cits) (isUsed(String(c.n)) ? items : rest).append(citRow(c));
  for (const e of notes) (isUsed(e[0]) ? items : rest).append(noteRow(e));
  const nUsed = items.children.length;
  const nRest = rest.children.length;
  if (nRest) {
    items.append(h('li', h('details.sources-unused',
      h('summary', `Also found, not used in this reply (${nRest})`), rest)));
  }
  const label = nUsed ? `Sources (${nUsed})` : `Passages found (${nRest}), none cited`;
  return h('details.sources-list', h('summary', icon('chevronRight', { size: 16, cls: 'disclose' }), h('span', label)), items);
}

// ------------------------------------------------------------------ verification report
export function verificationLines(v) {
  if (!v) return { headline: 'This reply was not checked (no report was stored).', lines: [] };
  const plural = (n, a, b) => (n === 1 ? a : b);
  const lines = [];
  const q = v.quotes_checked || 0;
  const u = (v.quotes_unverified || []).length;
  let headline;
  if (!q) headline = 'There were no direct quotations to check.';
  else if (!u) headline = `${q} ${plural(q, 'quotation', 'quotations')} checked against the texts — ${plural(q, 'it matches', 'all match')} the sources word for word.`;
  else headline = `${q} ${plural(q, 'quotation', 'quotations')} checked against the texts; ${u} ${plural(u, 'was', 'were')} not found in the cited source, so ${plural(u, 'it is', 'they are')} no longer shown as ${plural(u, 'a quotation', 'quotations')}.`;
  const sugg = (v.quotes_suggested || []).length;
  if (sugg) lines.push(`${sugg} quoted ${plural(sugg, 'phrase is a suggestion', 'phrases are suggestions')} of words you might say, not ${plural(sugg, 'a quotation', 'quotations')} from the texts, so ${plural(sugg, 'it was', 'they were')} not checked.`);
  const speech = (v.quotes_speech || []).length;
  if (speech) lines.push(`${speech} short quoted ${plural(speech, 'phrase is', 'phrases are')} ordinary speech, not attributed to any text, so ${plural(speech, 'it was', 'they were')} not checked.`);
  const abr = (v.quotes_abridged || []).length;
  if (abr) lines.push(`${abr} ${plural(abr, 'quotation leaves', 'quotations leave')} out words that include a negation ("not", "never"); ${plural(abr, 'it is', 'they are')} marked “abridged”. Open the source to read the whole sentence.`);
  const repointed = v.quotes_repointed || [];
  if (repointed.length) {
    lines.push(`${repointed.length} ${plural(repointed.length, 'quotation was', 'quotations were')} credited to the wrong source; the citation now points to the passage that contains the words (${repointed.map((r) => `[${(r.from || []).join(', ')}] → [${r.to}]`).join('; ')}).`);
  }
  const removedAll = v.markers_removed || [];
  const removedForQuote = removedAll.filter((m) => /quotation not in that source/.test(String(m))).length;
  const removed = removedAll.length - removedForQuote;
  if (removed) lines.push(`${removed} citation ${plural(removed, 'marker was', 'markers were')} removed because ${plural(removed, 'it', 'they')} pointed to no source.`);
  if (removedForQuote) lines.push(`${removedForQuote} citation ${plural(removedForQuote, 'marker was', 'markers were')} removed with the unverified ${plural(removedForQuote, 'quotation', 'quotations')}.`);
  const nf = (v.refs_not_found || []).length;
  if (nf) lines.push(`${nf} scripture ${plural(nf, 'reference', 'references')} could not be found in the library and ${plural(nf, 'is', 'are')} flagged in the text: ${(v.refs_not_found || []).join(', ')}.`);
  const unchecked = v.refs_unchecked || [];
  if (unchecked.length) lines.push(`${unchecked.length} ${plural(unchecked.length, 'reference names a work', 'references name works')} that ${plural(unchecked.length, 'is', 'are')} not in your library, so ${plural(unchecked.length, 'it', 'they')} could not be checked and ${plural(unchecked.length, 'is', 'are')} marked “not verified” in the text: ${unchecked.join(', ')}.`);
  const att = (v.refs_attached || []).length;
  if (att) lines.push(`${att} ${plural(att, 'reference', 'references')} mentioned in the reply ${plural(att, 'was', 'were')} attached as ${plural(att, 'a source', 'sources')} so you can read ${plural(att, 'it', 'them')}.`);
  const found = (v.refs_checked || 0) - nf - unchecked.length;
  if (found > 0 && !nf && !unchecked.length) lines.push(`${found} written ${plural(found, 'reference', 'references')} to scripture checked — found in the library.`);
  const reattr = v.quotes_reattributed || [];
  if (reattr.length) lines.push(`${reattr.length} ${plural(reattr.length, 'quotation comes', 'quotations come')} from a commentary, not from the text it comments on; the reply now says whose words they are.`);
  const pc = v.paraphrases_checked || 0;
  const contra = (v.paraphrases_contradicted || []).length;
  const unsup = (v.paraphrases_unsupported || []).length;
  const how = /^nli/.test(String(v.paraphrase_checker || '')) ? 'by a small local model' : 'by a simple word check (the model for this is not installed)';
  if (pc) lines.push(`${pc} ${plural(pc, 'sentence that says', 'sentences that say')} what a source teaches ${plural(pc, 'was', 'were')} compared with that source ${how}` +
    (contra ? `; ${contra} did not match it and ${plural(contra, 'is', 'are')} marked “does not match” in the text.` : '; none was found to contradict it.') +
    (unsup ? ` For ${unsup}, the model could neither confirm nor rule out the reading: treat ${plural(unsup, 'it', 'them')} as interpretation.` : ''));
  const concl = (v.conclusions_flagged || []).length;
  if (concl) lines.push(`${concl} ${plural(concl, 'conclusion', 'conclusions')} drawn from a source ${plural(concl, 'is', 'are')} marked “does not say this”: the cited passage does not draw that conclusion.`);
  const used = (v.used || []).length;
  if (used) lines.push(`Every citation number in the reply points to a passage you can open (${used} cited).`);
  return { headline, lines, unverified: v.quotes_unverified || [] };
}

export function verificationPanel(v, { draftChanged = false } = {}) {
  const { headline, lines, unverified = [] } = verificationLines(v);
  return h('div.verify-panel',
    h('p.verify-head', icon('shield', { size: 18 }), h('span', headline)),
    lines.length ? h('ul.verify-lines', lines.map((l) => h('li', l))) : null,
    unverified.length ? h('div.verify-unverified', h('p.caps', 'Not found in the cited source'), unverified.map((q) => h('p.serif.small', `“${q}”`))) : null,
    draftChanged ? h('p.small.muted', 'The text you saw while it was being written was adjusted by these checks.') : null,
    h('p.small.muted', 'Checks are automatic: they confirm wording and references against your library, and a small local model flags sentences that contradict the source they cite. They cannot judge interpretation. Read the sources and trust your own understanding.'));
}

// ------------------------------------------------------------------ crisis card
function telLinks(contact) {
  const frag = document.createDocumentFragment();
  const re = /(\+?\d[\d -]{1,15}\d)/g;
  let last = 0, m;
  const s = String(contact || '');
  if (/^[\w.-]+\.(com|org|net|in)$/i.test(s.trim())) {
    frag.append(h('a', { href: 'https://' + s.trim(), target: '_blank', rel: 'noopener noreferrer' }, s.trim()));
    return frag;
  }
  while ((m = re.exec(s))) {
    frag.append(s.slice(last, m.index));
    frag.append(h('a.tel', { href: 'tel:' + m[1].replace(/[^\d+]/g, '') }, m[1]));
    last = m.index + m[1].length;
  }
  frag.append(s.slice(last));
  return frag;
}

/**
 * A calm, clearly visible card with helplines (resources come from the server: the safety event, the final reply,
 * or a saved reply). `crisis` false = abuse or violence rather than thoughts of suicide or self-harm.
 */
export function crisisCard(resources, { crisis = true } = {}) {
  const regions = (resources || []).filter((r) => r && r.items && r.items.length);
  if (!regions.length) return null;
  const list = h('div.care-list');
  const show = (i) => {
    list.replaceChildren(h('ul', regions[i].items.map((it) => h('li', h('span.care-name', it.name), h('span.care-contact', telLinks(it.contact))))));
    tabs.querySelectorAll('button').forEach((b, j) => b.setAttribute('aria-pressed', String(i === j)));
  };
  const tabs = h('div.care-tabs', { role: 'group', 'aria-label': 'Region' },
    regions.map((r, i) => h('button', { type: 'button', 'aria-pressed': 'false', onclick: () => show(i) }, r.label)));
  const card = h('section.care-card', { 'aria-label': 'Support is available' },
    h('h2.care-title.serif', crisis ? 'You don’t have to carry this alone' : 'You don’t have to face this alone'),
    h('p', crisis
      ? 'If you are thinking about ending your life, might hurt yourself, or are in danger, please reach out to someone now. You can call or text — you don’t need the right words.'
      : 'If someone is hurting you, or you are not safe where you are, these helplines can listen and help you think about what to do next. If you are in danger right now, call emergency services.'),
    regions.length > 1 ? tabs : null,
    list);
  show(0);
  return card;
}

/** Quiet note shown for 'elevated' safety signals (no resources attached by the server). */
export function careNote(onShow) {
  return h('div.care-note', icon('info', { size: 16 }),
    h('span', 'If you are not safe where you are, help is available. '),
    h('button.link-btn', { type: 'button', onclick: onShow }, 'Show helplines'));
}

// ------------------------------------------------------------------ errors in plain language
/**
 * Turn a raw server/model error into a sentence a person can act on.
 * Returns { text, detail, settings } — detail is the original message (shown small), settings
 * says whether a "Settings › Model" link would help.
 */
export function explainError(message) {
  const raw = String(message || '').trim();
  let m;
  if ((m = raw.match(/model ['"“]?([^'"”]+)['"”]? not found/i))) {
    return { text: `The language model “${m[1]}” isn’t installed on your Mac, so Ananta can’t reply yet. Choose an installed model in Settings › Model.`, detail: raw, settings: true };
  }
  if (/connection refused|connect(ion)? ?error|failed to establish|unreachable|ECONNREFUSED|cannot connect/i.test(raw) && /ollama|11434|llm|model/i.test(raw)) {
    return { text: 'Ananta couldn’t reach Ollama, the program that runs the language model on your Mac. Check that it is running, then try again.', detail: raw, settings: true };
  }
  if (/timed? ?out|timeout/i.test(raw)) {
    return { text: 'The language model took too long to answer. Your Mac may be busy — try again in a moment, or choose a smaller model in Settings › Model.', detail: raw, settings: true };
  }
  if (/api[_ -]?key|401|unauthori[sz]ed|authentication/i.test(raw)) {
    return { text: 'The external model refused the API key. Check it in Settings › External model.', detail: raw, settings: true };
  }
  return { text: raw || 'Something went wrong while replying.', detail: '', settings: false };
}
