// Catalogue: the master bibliographic record — what exists, what is in the library, and what is not (and why).
import { h, spinner, emptyState, errorState, debounce } from './ui.js';
import { icon } from './icons.js';
import { get } from './api.js';
import { STATUS, STATUS_ORDER, categoryName, langName } from './names.js';

const LIMIT = 100;

export async function catalogView(ctx) {
  const summary = await get('/api/catalog/summary');
  let q = ctx.query.get('q') || '', status = ctx.query.get('status') || '', category = ctx.query.get('category') || '';
  let offset = 0;

  const statuses = STATUS_ORDER.filter((s) => summary.by_status && summary.by_status[s] != null)
    .concat(Object.keys(summary.by_status || {}).filter((s) => !STATUS_ORDER.includes(s)));
  const statusCards = h('ul.status-grid', statuses.map((s) => {
    const info = STATUS[s] || { label: s, desc: '' };
    const n = summary.by_status[s] || 0;
    return h('li', h('button.status-card' + (status === s ? '.current' : ''), { type: 'button', 'aria-pressed': String(status === s), onclick: () => { status = status === s ? '' : s; statusSel.value = status; refreshCards(); reload(); } },
      h('span.status-n.serif', n.toLocaleString()),
      h('span.status-label', info.label),
      h('span.status-desc', info.desc)));
  }));
  function refreshCards() {
    statusCards.querySelectorAll('.status-card').forEach((b, i) => {
      const on = statuses[i] === status;
      b.classList.toggle('current', on);
      b.setAttribute('aria-pressed', String(on));
    });
  }

  const search = h('input.text-input.search-input', { type: 'search', value: q, placeholder: 'Search titles, traditions, notes…', 'aria-label': 'Search the catalogue' });
  const statusSel = h('select.select', { 'aria-label': 'Status' }, h('option', { value: '' }, 'Any status'),
    statuses.map((s) => h('option', { value: s, selected: s === status }, (STATUS[s] || { label: s }).label)));
  const cats = Object.keys(summary.by_category || {});
  const catSel = h('select.select', { 'aria-label': 'Category' }, h('option', { value: '' }, 'Any category'),
    cats.map((c) => h('option', { value: c === 'uncategorized' ? '' : c, selected: c === category }, `${categoryName(c)} (${summary.by_category[c]})`)));
  const list = h('ul.cat-list');
  const count = h('p.small.muted', { 'aria-live': 'polite' });
  const more = h('div.cat-more');

  async function reload(append = false) {
    if (!append) { offset = 0; list.replaceChildren(spinner()); }
    const qs = new URLSearchParams({ q, status, category, limit: LIMIT, offset });
    history.replaceState(null, '', '#/catalog' + (q || status || category ? '?' + new URLSearchParams({ ...(q && { q }), ...(status && { status }), ...(category && { category }) }) : ''));
    try {
      const r = await get('/api/catalog/works?' + qs);
      if (!append) list.replaceChildren();
      list.append(...r.items.map(row));
      count.textContent = `${r.total.toLocaleString()} work${r.total === 1 ? '' : 's'}`;
      offset += r.items.length;
      more.replaceChildren(offset < r.total ? h('button.btn.btn-quiet', { type: 'button', onclick: () => reload(true) }, `Show more (${(r.total - offset).toLocaleString()} left)`) : '');
      if (!r.total) list.replaceChildren(emptyState('No works match', 'Try a different spelling, or clear the filters.'));
    } catch (e) { list.replaceChildren(errorState(e, () => reload())); }
  }
  const row = (w) => {
    const info = STATUS[w.status] || { label: w.status };
    const inLib = /^acquired|partial/.test(w.status);
    const body = [
      h('span.cat-title.serif', w.title || w.work_id),
      h('span.cat-meta', [w.category ? categoryName(w.category) : null, w.language ? langName(w.language) : null, w.tradition, w.editions ? `${w.editions} edition${w.editions > 1 ? 's' : ''}` : null].filter(Boolean).join(' · ')),
    ];
    const badge = h('span.badge.badge-status' + (w.status === 'acquired-validated' ? '.ok' : inLib ? '' : '.warn'), info.label);
    return h('li', inLib ? h('a.cat-row', { href: `#/library/${encodeURIComponent(w.library_work_id || w.work_id)}` }, h('span.cat-main', body), badge)
      : h('div.cat-row', h('span.cat-main', body), badge));
  };

  search.addEventListener('input', debounce(() => { q = search.value.trim(); reload(); }, 300));
  statusSel.addEventListener('change', () => { status = statusSel.value; refreshCards(); reload(); });
  catSel.addEventListener('change', () => { category = catSel.value; reload(); });

  const researched = summary.researched_entries || 0;
  const el = h('div.page.narrow.catalog',
    h('div.page-head', h('div', h('h1.page-title', 'Catalogue'),
      h('p.page-sub', `${(summary.works || 0).toLocaleString()} works recorded — what exists, what is in your library, and what is not yet.`))),
    researched === 0 ? h('p.search-note', icon('info', { size: 16 }), h('span', 'The researched bibliography hasn’t been added yet, so this catalogue currently lists only the works already in your library.')) : null,
    h('h2.caps.results-label', 'By status'),
    statusCards,
    h('div.cat-filters', h('div.search-field', icon('search', { size: 20, cls: 'search-icon' }), search), h('div.row.cat-selects', statusSel, catSel)),
    count, list, more);
  reload();
  return { el, title: 'Catalogue', topbar: { title: 'Catalogue', back: '/library' } };
}
