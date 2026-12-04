// Reader (an edition in sequence, with infinite scroll) and the passage view (parallel editions, context,
// bookmark, note, ask).
import { h, spinner, emptyState, errorState, toast, button, iconButton, segmented, scriptText, scriptClass, openSheet, fmtDate, isNarrow } from './ui.js';
import { icon } from './icons.js';
import { get, post, del } from './api.js';
import { state, prefs, setPref } from './store.js';
import { go } from './router.js';
import { kindInfo, langName, rightsInfo } from './names.js';
import { workTitle } from './library.js';

const PAGE = 60;
const sectionKey = (p) => (p.path && p.path.length > 1 ? p.path.slice(0, -1).join(' › ') : '');

// ------------------------------------------------------------------ reader
// Reading opened from a private conversation (…?private=1) is not added to the reading history; the flag follows
// every link inside the reader and the passage view.
const isPrivateReading = (ctx) => ctx.query.get('private') === '1';
const pq = (priv, sep = '?') => (priv ? `${sep}private=1` : '');
const privateNote = (priv) => (priv ? h('p.small.muted.row.tight', icon('lock', { size: 14 }), h('span', 'Opened from a private conversation — not added to your reading history.')) : null);

export async function readerView(ctx) {
  const eid = ctx.params[0];
  const pid = ctx.query.get('pid');
  const priv = isPrivateReading(ctx);
  // opened from a study path: mark where the reading ends, and lead back to the path
  const until = ctx.query.has('until') ? parseInt(ctx.query.get('until'), 10) : null;
  const pathId = ctx.query.get('path');
  const pathBack = pathId ? `/paths/${encodeURIComponent(pathId)}${ctx.query.get('step') ? `?step=${encodeURIComponent(ctx.query.get('step'))}` : ''}` : null;
  let start = Math.max(0, parseInt(ctx.query.get('seq') || '0', 10) || 0);
  let target = null;
  if (pid) {
    try {
      const pd = await get(`/api/library/passage/${encodeURIComponent(pid)}${pq(priv)}`);
      target = pd.passage.pid;
      start = Math.max(0, pd.passage.seq - 4);
    } catch { /* fall back to the beginning */ }
  } else if (ctx.query.get('seq')) {
    target = 'seq:' + start;
  }

  const first = await get(`/api/library/editions/${encodeURIComponent(eid)}/passages?start=${start}&limit=${PAGE}`);
  const ed = first.edition;
  let work = null, siblings = [];
  try {
    const wd = await get(`/api/library/works/${encodeURIComponent(ed.work_id)}`);
    work = wd.work; siblings = wd.editions || [];
  } catch { /* the reader works without them */ }
  const wTitle = work ? workTitle(work, siblings) : ed.title.split(' — ')[0];
  const k = kindInfo(ed.kind);
  const r = rightsInfo(ed.rights_class);
  const p = prefs();

  const list = h('div.passages', { style: { '--reader-scale': p.readerSize } });
  const hasTranslit = () => !!list.querySelector('.p-translit');
  const translitToggle = h('label.mini-toggle', h('input', { type: 'checkbox', checked: p.showTranslit }), h('span', 'Transliteration'));
  translitToggle.querySelector('input').addEventListener('change', (e) => { setPref('showTranslit', e.target.checked); list.classList.toggle('hide-translit', !e.target.checked); });
  list.classList.toggle('hide-translit', !p.showTranslit);

  const sizeCtl = h('div.size-ctl', { role: 'group', 'aria-label': 'Text size' },
    iconButton('text', 'Smaller text', () => resize(-0.08), { size: 15 }),
    iconButton('text', 'Larger text', () => resize(0.08), { size: 21 }));
  function resize(d) {
    const v = Math.max(0.84, Math.min(1.4, (prefs().readerSize || 1) + d));
    setPref('readerSize', v);
    list.style.setProperty('--reader-scale', v);
  }

  const edSelect = siblings.length > 1 ? h('select.select.ed-select', { 'aria-label': 'Edition' },
    siblings.map((s) => h('option', { value: s.edition_id, selected: s.edition_id === eid }, `${s.title}${s.lang ? ` (${langName(s.lang)})` : ''}`))) : null;
  edSelect && edSelect.addEventListener('change', () => {
    // keep the place: the same reference in the other edition, when it exists
    const top = [...list.querySelectorAll('.passage')].find((x) => x.getBoundingClientRect().bottom > 120);
    const ref = top && top.dataset.ref;
    go(`/read/${encodeURIComponent(edSelect.value)}` + (ref ? `?pid=${encodeURIComponent(edSelect.value + ':' + ref)}` : '?seq=0') + pq(priv, '&'));
  });

  let firstSeq = first.passages.length ? first.passages[0].seq : start;
  let lastSeq = first.passages.length ? first.passages[first.passages.length - 1].seq : start - 1;
  let ended = first.passages.length < PAGE;
  let lastSection = null;

  function passageEl(ps) {
    const out = [];
    for (const x of ps) {
      const sec = sectionKey(x);
      if (sec && sec !== lastSection) out.push(h('h2.reader-section.serif', { 'data-seq': x.seq }, sec));
      lastSection = sec || lastSection;
      if (x.kind === 'heading') { out.push(h('h3.reader-heading.serif', { 'data-seq': x.seq }, x.text)); continue; }
      const isTarget = target && (target === x.pid || target === 'seq:' + x.seq);
      const refShort = x.ref && x.ref.length < 14 ? x.ref : (x.path && x.path[x.path.length - 1]) || '';
      out.push(h('a.passage' + (x.kind === 'commentary' ? '.p-commentary' : '') + (['note', 'colophon'].includes(x.kind) ? '.p-note' : '') + (isTarget ? '.target' : ''),
        { href: `#/passage/${encodeURIComponent(x.pid)}${pq(priv)}`, 'data-seq': x.seq, 'data-ref': x.ref, 'aria-label': `${x.ref_label || x.ref} — open passage` },
        h('span.p-ref', refShort),
        h('span.p-body',
          scriptText(x.text, x.lang, { cls: 'p-text' }),
          x.translit ? scriptText(x.translit, 'sa', { cls: 'p-translit iast' }) : null)));
      if (until !== null && x.seq === until) {
        out.push(h('div.reading-end', { role: 'note' }, h('span.ornament', { 'aria-hidden': 'true' }, '॥'),
          h('p', 'End of this reading.'),
          pathBack ? h('a.btn.btn-small', { href: '#' + pathBack }, icon('back', { size: 18 }), h('span', 'Back to the study path')) : null));
      }
    }
    return out;
  }
  list.append(...passageEl(first.passages));

  const topMore = h('div.reader-more-top', firstSeq > 0 ? button('Show earlier passages', () => loadEarlier(), { cls: 'btn btn-quiet btn-small' }) : null);
  const sentinel = h('div.reader-sentinel', ended ? endMark() : spinner('Loading more'));
  function endMark() { return h('p.reader-end', mark3(), h('span.sr-only', 'End of the edition')); }
  function mark3() { return h('span.ornament', { 'aria-hidden': 'true' }, '॥'); }

  let loading = false;
  async function loadMore() {
    if (loading || ended) return;
    loading = true;
    try {
      const r2 = await get(`/api/library/editions/${encodeURIComponent(eid)}/passages?start=${lastSeq + 1}&limit=${PAGE}`);
      list.append(...passageEl(r2.passages));
      if (r2.passages.length) lastSeq = r2.passages[r2.passages.length - 1].seq;
      if (r2.passages.length < PAGE) { ended = true; sentinel.replaceChildren(endMark()); }
    } catch (e) {
      sentinel.replaceChildren(errorState(e, () => { sentinel.replaceChildren(spinner()); loadMore(); }));
    } finally { loading = false; }
  }
  async function loadEarlier() {
    const from = Math.max(0, firstSeq - PAGE);
    const r2 = await get(`/api/library/editions/${encodeURIComponent(eid)}/passages?start=${from}&limit=${firstSeq - from}`);
    const before = document.documentElement.scrollHeight;
    const saved = lastSection;
    lastSection = null;
    const els = passageEl(r2.passages.filter((x) => x.seq < firstSeq));
    lastSection = saved;
    // avoid repeating the section heading that already opens the list
    const firstHead = list.firstElementChild;
    if (firstHead && firstHead.matches('.reader-section') && els.length && sectionKey(r2.passages[r2.passages.length - 1]) === firstHead.textContent) firstHead.remove();
    list.prepend(...els);
    window.scrollBy(0, document.documentElement.scrollHeight - before);
    firstSeq = from;
    if (from === 0) topMore.replaceChildren();
  }
  const io = new IntersectionObserver((entries) => { if (entries.some((e) => e.isIntersecting)) loadMore(); }, { rootMargin: '900px 0px' });
  io.observe(sentinel);

  const el = h('div.page.reading.reader',
    h('header.reader-head',
      h('a.caps.reader-work', { href: `#/library/${encodeURIComponent(ed.work_id)}` }, wTitle),
      h('h1.reader-title.serif', ed.title),
      h('div.reader-meta', h('span.badge.kind-' + k.cls, k.long), h('span.badge.badge-lang', langName(ed.lang)), h('span.badge.badge-quiet', { title: r.label }, r.short),
        ed.author ? h('span.small.muted', ed.author) : null),
      h('div.reader-tools', edSelect, h('div.row', translitToggle, sizeCtl)),
      privateNote(priv)),
    topMore, list, sentinel,
    h('p.reader-attrib.small.muted', ed.attribution || ''));

  requestAnimationFrame(() => {
    translitToggle.hidden = !hasTranslit();
    const t = list.querySelector('.target');
    if (t) t.scrollIntoView({ block: 'center' });
  });
  return { el, title: `${wTitle} — reading`, topbar: { title: wTitle, back: pathBack || `/library/${encodeURIComponent(ed.work_id)}` }, destroy() { io.disconnect(); }, keepScroll: false };
}

// ------------------------------------------------------------------ passage view
export async function passageView(ctx) {
  const pid = ctx.params[0];
  const priv = isPrivateReading(ctx);
  const d = await get(`/api/library/passage/${encodeURIComponent(pid)}${pq(priv)}`);
  const p = d.passage, ed = d.edition || {}, work = d.work || {};
  const wTitle = workTitle(work, [ed]);
  const k = kindInfo(ed.kind);

  // ---- parallel editions, grouped by kind
  const aligned = d.aligned || [];
  const originals = aligned.filter((a) => a.edition.kind === 'original');
  const translations = aligned.filter((a) => ['translation'].includes(a.edition.kind));
  const commentaries = aligned.filter((a) => ['commentary', 'commentary-translation'].includes(a.edition.kind));
  const aids = aligned.filter((a) => ['word-meanings', 'summary'].includes(a.edition.kind));
  let layout = prefs().parallelLayout;
  let langFilter = '';

  const parallelCard = (a) => {
    const ak = kindInfo(a.edition.kind);
    return h('article.parallel-card.kind-' + ak.cls, { 'data-lang': a.lang || a.edition.lang },
      h('header.parallel-head',
        h('a.parallel-ed', { href: `#/passage/${encodeURIComponent(a.pid)}${pq(priv)}` }, a.edition.title),
        h('span.row.tight', h('span.badge.kind-' + ak.cls, ak.short), h('span.badge.badge-lang', langName(a.lang || a.edition.lang)))),
      scriptText(a.text, a.lang || a.edition.lang, { cls: 'parallel-text' }),
      a.translit ? scriptText(a.translit, 'sa', { cls: 'iast parallel-translit' }) : null,
      a.edition.author && !a.edition.title.includes(a.edition.author) ? h('p.parallel-author', a.edition.author) : null);
  };

  const grid = h('div.parallel-grid');
  const drawGrid = () => {
    const items = [...originals, ...translations].filter((a) => !langFilter || (a.lang || a.edition.lang) === langFilter);
    grid.replaceChildren(...items.map(parallelCard));
    grid.classList.toggle('stacked', layout === 'stacked' || isNarrow());
  };
  drawGrid();
  const langs = [...new Set([...originals, ...translations].map((a) => a.lang || a.edition.lang))];
  const layoutCtl = segmented('parallel-layout', [{ value: 'side', label: 'Side by side', icon: 'columns' }, { value: 'stacked', label: 'Stacked', icon: 'rows' }], layout,
    (v) => { layout = v; setPref('parallelLayout', v); drawGrid(); }, { label: 'Layout' });
  const langCtl = langs.length > 1 ? segmented('parallel-lang', [{ value: '', label: 'All' }, ...langs.map((l) => ({ value: l, label: langName(l) }))], '',
    (v) => { langFilter = v; drawGrid(); }, { label: 'Language' }) : null;

  const commentaryList = h('div.commentaries', commentaries.map((a) => h('details.commentary',
    h('summary', h('span.commentary-title', a.edition.title), h('span.row.tight', a.edition.author ? h('span.small.muted', a.edition.author) : null, h('span.badge.badge-lang', langName(a.lang || a.edition.lang))), icon('chevronDown', { size: 18, cls: 'disclose' })),
    scriptText(a.text, a.lang || a.edition.lang, { cls: 'commentary-text' }),
    h('a.small', { href: `#/passage/${encodeURIComponent(a.pid)}${pq(priv)}` }, 'Open this commentary passage'))));

  // ---- notes
  const notesBox = h('div.notes-box');
  async function drawNotes() {
    let notes = [];
    try { notes = await get(`/api/notes?pid=${encodeURIComponent(pid)}`); } catch { /* ignore */ }
    notesBox.replaceChildren(...notes.map((n) => h('div.note-item',
      h('p.pre', n.text),
      h('div.row.between', h('span.tiny.faint', fmtDate(n.updated)),
        h('span.row.tight', button('Edit', () => noteEditor(n), { cls: 'btn btn-small btn-quiet' }),
          iconButton('trash', 'Delete note', async () => { await del(`/api/notes/${n.id}`); drawNotes(); }))))));
  }
  function noteEditor(existing = null) {
    const ta = h('textarea.text-area', { 'aria-label': 'Your note', placeholder: 'What does this verse stir in you?' }, existing ? existing.text : '');
    if (existing) ta.value = existing.text;
    const s = openSheet(h('div.form-stack', h('p.small.muted', `On ${p.ref_label}. Notes stay on your Mac.`), ta,
      h('div.row.end', button('Save note', async () => {
        const text = ta.value.trim();
        if (!text) return;
        await post('/api/notes', { pid, text, id: existing ? existing.id : undefined });
        s.close();
        toast('Note saved');
        drawNotes();
      }, { cls: 'btn btn-primary' }))), { title: existing ? 'Edit note' : 'Add a note' });
  }
  drawNotes();

  const ask = () => {
    state.prefill = `About ${p.ref_label}: “${p.text.length > 260 ? p.text.slice(0, 260).trim() + '…' : p.text}” — `;
    go('/');
  };
  const bookmarkBtn = button('Bookmark', async () => {
    bookmarkBtn.disabled = true;
    try {
      await post('/api/bookmarks', { pid, label: p.ref_label });
      bookmarkBtn.replaceChildren(icon('bookmarkFilled', { size: 18 }), h('span', 'Bookmarked'));
      toast('Saved to Study › Bookmarks');
    } catch (e) { bookmarkBtn.disabled = false; toast(e.message); }
  }, { cls: 'btn btn-small', icon: 'bookmark' });

  const context = (d.context || []).filter((c) => c.pid !== pid);
  const before = context.filter((c) => c.seq < p.seq), after = context.filter((c) => c.seq > p.seq);
  const ctxItem = (c) => h('a.context-item', { href: `#/passage/${encodeURIComponent(c.pid)}${pq(priv)}` }, h('span.p-ref', c.ref), scriptText(c.text.length > 420 ? c.text.slice(0, 420) + '…' : c.text, c.lang, { cls: 'context-text' }));

  const el = h('div.page.passage-page',
    h('div.passage-main',
      h('a.caps.reader-work', { href: `#/library/${encodeURIComponent(p.work_id)}` }, wTitle),
      h('h1.passage-label.serif', p.ref_label || p.ref),
      h('div.reader-meta', h('span.badge.kind-' + k.cls, k.long), h('span.small.muted', ed.title)),
      privateNote(priv),
      before.length ? h('div.context.before', before.map(ctxItem)) : null,
      h('div.passage-focus',
        scriptText(p.text, p.lang, { cls: 'focus-text' }),
        p.translit ? scriptText(p.translit, 'sa', { cls: 'iast focus-translit' }) : null),
      after.length ? h('div.context.after', after.map(ctxItem)) : null,
      h('div.passage-actions',
        button('Ask Ananta about this verse', ask, { cls: 'btn btn-primary btn-small', icon: 'chat' }),
        h('a.btn.btn-small', { href: `#/read/${encodeURIComponent(p.edition_id)}?pid=${encodeURIComponent(pid)}${pq(priv, '&')}` }, icon('book', { size: 18 }), h('span', 'Read in context')),
        bookmarkBtn,
        button('Add a note', () => noteEditor(), { cls: 'btn btn-small', icon: 'note' })),
      notesBox,
      h('p.reader-attrib.small.muted', ed.attribution || '')),
    originals.length + translations.length ? h('section.parallel',
      h('div.parallel-bar', h('h2.section-title', 'Parallel editions'), h('div.row', langCtl, h('span.layout-ctl', layoutCtl))),
      grid) : null,
    commentaries.length ? h('section.parallel', h('h2.section-title', `Commentaries (${commentaries.length})`), commentaryList) : null,
    aids.length ? h('section.parallel', h('h2.section-title', 'Study aids'), h('div.parallel-grid.stacked', aids.map(parallelCard))) : null,
    !aligned.length ? h('p.small.muted.no-parallel', 'No other editions in the library share this numbering, so none are shown alongside.') : null);

  const onResize = () => grid.classList.toggle('stacked', layout === 'stacked' || isNarrow());
  window.addEventListener('resize', onResize);
  return { el, title: p.ref_label, topbar: { title: p.ref_label, back: `/read/${encodeURIComponent(p.edition_id)}?pid=${encodeURIComponent(pid)}${pq(priv, '&')}` }, destroy() { window.removeEventListener('resize', onResize); } };
}
