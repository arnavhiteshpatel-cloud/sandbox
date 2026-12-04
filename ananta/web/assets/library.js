// Library: browse by category, search (words / meaning), and a work's editions + table of contents.
import { h, spinner, emptyState, errorState, highlight, segmented, debounce, scriptClass } from './ui.js';
import { icon } from './icons.js';
import { get } from './api.js';
import { loadStatus } from './store.js';
import { GROUPS, groupOf, categoryName, langName, kindInfo, rightsInfo } from './names.js';

let worksCache = null;
export async function works() {
  if (!worksCache) worksCache = await get('/api/library/works');
  return worksCache;
}

/** Some corpus-only works carry an edition's title; fall back to a readable form of the id. */
export function workTitle(w, editions = null) {
  let t = (w && w.title) || '';
  const looksLikeEdition = /^(commentary|translation|word meanings)\b/i.test(t) || (editions && editions.some((e) => e.kind !== 'original' && e.title === t));
  if (looksLikeEdition || !t) {
    const orig = editions && editions.find((e) => e.kind === 'original' && e.title);
    if (orig) return orig.title.split(' — ')[0];
    return (w.work_id || '').split('-').map((s) => s.charAt(0).toUpperCase() + s.slice(1)).join(' ');
  }
  return t;
}

const fmtN = (n) => (n || 0).toLocaleString();

// ------------------------------------------------------------------ browse + search
export async function libraryView(ctx) {
  const q0 = ctx.query.get('q') || '';
  let mode = ctx.query.get('mode') === 'meaning' ? 'meaning' : 'text';
  const input = h('input.text-input.search-input', { type: 'search', value: q0, placeholder: 'Search the texts — a word, a verse, “Gita 2.47”…', 'aria-label': 'Search the library', enterkeyhint: 'search' });
  const modeCtl = segmented('search-mode', [{ value: 'text', label: 'Words' }, { value: 'meaning', label: 'Meaning' }], mode, (v) => { mode = v; if (input.value.trim()) run(); }, { label: 'Search by' });
  const form = h('form.search-bar', { role: 'search', onsubmit: (e) => { e.preventDefault(); run(); } },
    h('div.search-field', icon('search', { size: 20, cls: 'search-icon' }), input), modeCtl);
  const results = h('div.search-results', { 'aria-live': 'polite' });
  const browse = h('div.browse');
  const sub = h('p.page-sub');
  const el = h('div.page',
    h('div.page-head', h('div', h('h1.page-title', 'Library'), sub),
      h('div.row', h('a.btn.btn-quiet.btn-small', { href: '#/paths' }, icon('route', { size: 18 }), h('span', 'Study paths')),
        h('a.btn.btn-quiet.btn-small', { href: '#/catalog' }, icon('catalog', { size: 18 }), h('span', 'Catalogue')),
        h('a.btn.btn-quiet.btn-small', { href: '#/study' }, icon('book', { size: 18 }), h('span', 'Study')))),
    form, results, browse);

  loadStatus().then((s) => {
    const l = s.library;
    if (l) sub.textContent = `${fmtN(l.works)} works · ${fmtN(l.passages)} passages — all on your Mac`;
  }).catch(() => {});

  let seq = 0;
  async function run() {
    const q = input.value.trim();
    history.replaceState(null, '', q ? `#/library?q=${encodeURIComponent(q)}&mode=${mode}` : '#/library');
    if (!q) { results.replaceChildren(); browse.hidden = false; return; }
    browse.hidden = true;
    const my = ++seq;
    results.replaceChildren(spinner('Searching'));
    try {
      const [r, ws] = await Promise.all([get(`/api/library/search?q=${encodeURIComponent(q)}&mode=${mode}`), works()]);
      if (my !== seq) return;
      results.replaceChildren(renderResults(r, q, ws));
    } catch (e) {
      if (my === seq) results.replaceChildren(errorState(e, run));
    }
  }
  input.addEventListener('search', () => { if (!input.value) run(); });

  try {
    const ws = await works();
    browse.append(renderBrowse(ws));
  } catch (e) {
    browse.append(e.status === 503 ? emptyState('The library isn’t installed yet', 'Once the scripture library is built on your Mac, it will appear here.') : errorState(e));
  }
  if (q0) run();
  return { el, title: 'Library', topbar: { title: 'Library' } };
}

function renderResults(r, q, ws) {
  const byId = Object.fromEntries(ws.map((w) => [w.work_id, w]));
  const frag = h('div.results-inner');
  const refs = (r.references || []).filter((x) => x.work_id);
  if (refs.length) {
    frag.append(h('h2.caps.results-label', 'References'));
    frag.append(h('ul.ref-hits', refs.map((x) => {
      const title = `${workTitle(byId[x.work_id] || { work_id: x.work_id })} ${x.ref}`;
      return h('li', x.exists && x.pid
        ? h('a.ref-hit', { href: `#/passage/${encodeURIComponent(x.pid)}` }, icon('book', { size: 20 }), h('span.serif', title), icon('arrowRight', { size: 18 }))
        : h('div.ref-hit.missing', icon('info', { size: 20 }), h('span', h('span.serif', title), h('span.small.muted', ' — no such passage in the library’s editions'))));
    })));
  }
  if (r.mode === 'meaning' && !r.dense) {
    frag.append(h('p.search-note', icon('info', { size: 16 }), h('span', 'Meaning search needs the meaning index, which isn’t built on your Mac yet — these results come from matching words.')));
  }
  const items = r.results || [];
  frag.append(h('h2.caps.results-label', items.length ? `${items.length} passage${items.length === 1 ? '' : 's'}` : 'Passages'));
  if (!items.length) {
    frag.append(emptyState('Nothing found', r.mode === 'text' ? 'Try different words, or switch to “Meaning” to search by idea.' : 'Try describing the idea differently.'));
    return frag;
  }
  frag.append(h('ul.hits', items.map((p) => {
    const k = p.edition_kind ? kindInfo(p.edition_kind) : null;    // both search modes send edition_kind
    const text = p.chunk_text || p.text;
    const sc = scriptClass(text, p.lang);
    return h('li', h('a.hit', { href: `#/passage/${encodeURIComponent(p.pid)}` },
      h('div.hit-head', h('span.hit-ref.serif', p.ref_label || p.ref), k ? h('span.badge.kind-' + k.cls, k.short) : null, p.lang ? h('span.badge.badge-lang', langName(p.lang)) : null),
      h('p.hit-text' + (sc ? '.' + sc : ''), { html: highlight(text, q), lang: p.lang || null }),
      h('p.hit-ed', p.edition_title || '')));
  })));
  return frag;
}

function renderBrowse(ws) {
  const groups = new Map(GROUPS.map((g) => [g.id, { ...g, works: [] }]));
  groups.set('other', { id: 'other', title: 'Other texts', blurb: '', cats: [], works: [] });
  for (const w of ws) groups.get(groupOf(w.category)).works.push(w);
  const present = [...groups.values()].filter((g) => g.works.length);
  const jump = h('nav.jump', { 'aria-label': 'Jump to a section' },
    present.map((g) => h('a.jump-link', { href: `#/library`, onclick: (e) => { e.preventDefault(); document.getElementById('g-' + g.id)?.scrollIntoView({ behavior: 'smooth', block: 'start' }); } }, g.title)));
  const sections = present.map((g) => {
    const cats = new Map();
    const order = g.cats.length ? g.cats : [...new Set(g.works.map((w) => w.category))];
    for (const c of order) cats.set(c, []);
    for (const w of g.works) { if (!cats.has(w.category)) cats.set(w.category, []); cats.get(w.category).push(w); }
    return h('section.group', { id: 'g-' + g.id, 'aria-labelledby': 'gh-' + g.id },
      h('div.group-head', h('h2.group-title.serif#gh-' + g.id, g.title), g.blurb ? h('p.group-blurb', g.blurb) : null),
      [...cats.entries()].filter(([, list]) => list.length).map(([c, list]) => h('div.category',
        cats.size > 1 || g.id === 'other' ? h('h3.caps.category-title', categoryName(c), h('span.category-count', ` · ${list.length}`)) : null,
        h('ul.work-grid', list.sort((a, b) => (b.passages || 0) - (a.passages || 0)).map(workCard)))));
  });
  return h('div', jump, sections);
}

function workCard(w) {
  const langs = (w.langs || '').split(',').filter(Boolean);
  return h('li', h('a.work-card', { href: `#/library/${encodeURIComponent(w.work_id)}` },
    h('span.work-title.serif', workTitle(w)),
    h('span.work-meta', `${fmtN(w.passages)} passages${w.editions > 1 ? ` · ${w.editions} editions` : ''}`),
    h('span.work-langs', langs.map((l) => h('span.badge.badge-lang', langName(l))))));
}

// ------------------------------------------------------------------ a work
const KIND_GROUPS = [
  { title: 'Original texts', kinds: ['original'] },
  { title: 'Translations', kinds: ['translation'] },
  { title: 'Commentaries', kinds: ['commentary', 'commentary-translation'] },
  { title: 'Study aids', kinds: ['word-meanings', 'summary'] },
];

export async function workView(ctx) {
  const id = ctx.params[0];
  const d = await get(`/api/library/works/${encodeURIComponent(id)}`);
  const eds = d.editions || [];
  const title = workTitle(d.work, eds);
  const cat = (d.catalog && d.catalog.category) || d.work.category;
  const main = eds[0];
  const total = eds.reduce((s, e) => s + (e.n_passages || 0), 0);

  const edGroups = KIND_GROUPS.map((g) => ({ ...g, eds: eds.filter((e) => g.kinds.includes(e.kind)) })).filter((g) => g.eds.length);
  const other = eds.filter((e) => !KIND_GROUPS.some((g) => g.kinds.includes(e.kind)));
  if (other.length) edGroups.push({ title: 'Other editions', eds: other });

  const tocItems = (d.toc || []).filter((t) => t.label);
  const tocList = h('ol.toc');
  const showToc = (n) => tocList.replaceChildren(...tocItems.slice(0, n).map((t) => h('li', h('a.toc-link', { href: `#/read/${encodeURIComponent(main.edition_id)}?seq=${t.seq}` }, h('span', t.label)))));
  showToc(120);

  const el = h('div.page.narrow',
    h('header.work-head',
      cat ? h('p.caps', categoryName(cat)) : null,
      h('h1.page-title', title),
      d.catalog && d.catalog.title_native ? h('p.work-native', { class: scriptClass(d.catalog.title_native) }, d.catalog.title_native) : null,
      h('p.page-sub', `${eds.length} edition${eds.length === 1 ? '' : 's'} · ${fmtN(total)} passages`),
      // Catalogue placeholder notes ("not yet described by the bibliographic teams") are internal — skip them.
      d.catalog && d.catalog.notes && !/bibliographic team|not yet described/i.test(d.catalog.notes) ? h('p.work-notes', d.catalog.notes) : null,
      main ? h('div.row', h('a.btn.btn-primary', { href: `#/read/${encodeURIComponent(main.edition_id)}?seq=0` }, icon('book', { size: 18 }), h('span', 'Read from the beginning'))) : null),
    h('h2.section-title', 'Editions'),
    edGroups.map((g) => h('div.ed-group', h('h3.caps.ed-group-title', g.title), h('ul.ed-list', g.eds.map(editionRow)))),
    tocItems.length > 1 ? [
      h('h2.section-title', 'Contents'),
      h('p.small.muted', `Sections follow ${main.title}.`),
      tocList,
      tocItems.length > 120 ? h('button.btn.btn-quiet.btn-small', { type: 'button', onclick: (e) => { showToc(tocItems.length); e.currentTarget.remove(); } }, `Show all ${tocItems.length} sections`) : null,
    ] : null);
  return { el, title, topbar: { title, back: '/library' } };
}

function editionRow(e) {
  const k = kindInfo(e.kind);
  const r = rightsInfo(e.rights_class);
  return h('li', h('a.ed-row', { href: `#/read/${encodeURIComponent(e.edition_id)}?seq=0` },
    h('span.ed-main',
      h('span.ed-title', e.title),
      h('span.ed-meta', [e.author, `${fmtN(e.n_passages)} passages`, e.completeness === 'partial' ? 'partial' : null].filter(Boolean).join(' · '))),
    h('span.ed-badges',
      h('span.badge.kind-' + k.cls, k.short),
      h('span.badge.badge-lang', langName(e.lang)),
      h('span.badge.badge-quiet', { title: r.label }, r.short))));
}
