// Study paths: short guided sequences of sittings through texts in the library (knowledge/study_paths.json).
// Each sitting gives a brief orientation, the readings (opened in the reader), notes on where schools differ, and a
// few reflection questions. The only progress kept is a "read" checkmark per sitting — no streaks, points or badges —
// and in a private session not even that is saved.
import { h, spinner, emptyState, errorState, button, toast } from './ui.js';
import { icon } from './icons.js';
import { get, put } from './api.js';
import { state, prefs } from './store.js';
import { go } from './router.js';
import { langName } from './names.js';

const LEVEL = { beginner: 'Beginner', intermediate: 'Intermediate', advanced: 'Advanced' };
const isPrivate = (ctx) => ctx.query.get('private') === '1' || !!prefs().privateDefault;
const privateNote = () => h('p.small.muted.row.tight', icon('lock', { size: 14 }),
  h('span', 'Private session: sittings you mark as read are not saved, and readings are not added to your reading history.'));

// ------------------------------------------------------------------ list
export async function pathsView(ctx) {
  const priv = isPrivate(ctx);
  const body = h('div.paths-body', spinner());
  const el = h('div.page.narrow',
    h('div.page-head', h('div', h('h1.page-title', 'Study paths'),
      h('p.page-sub', 'Guided readings through the texts in your library, one sitting at a time.'))),
    priv ? privateNote() : null,
    body);
  try {
    const paths = await get('/api/study-paths');
    if (!paths.length) body.replaceChildren(emptyState('No study paths', 'This copy of Ananta has no study paths installed.'));
    else {
      body.replaceChildren(h('ul.path-list', paths.map((p) => h('li',
        h('a.path-card', { href: `#/paths/${encodeURIComponent(p.id)}${ctx.query.get('private') === '1' ? '?private=1' : ''}` },
          h('div.row.tight', h('span.badge.badge-quiet', LEVEL[p.level] || p.level || ''), h('span.small.muted', `${p.n_steps} sittings`),
            !priv && p.n_read ? h('span.small.muted', `· ${p.n_read} read`) : null),
          h('h2.path-title.serif', p.title),
          p.description ? h('p.path-summary', p.description) : null)))));
    }
  } catch (e) { body.replaceChildren(errorState(e)); }
  return { el, title: 'Study paths', topbar: { title: 'Study paths', back: '/library' } };
}

// ------------------------------------------------------------------ one path
export async function pathView(ctx) {
  const id = ctx.params[0];
  const priv = isPrivate(ctx);
  const p = await get(`/api/study-paths/${encodeURIComponent(id)}`);
  const read = new Set(p.steps.filter((s) => s.read).map((s) => s.n));
  const pq = (sep) => (priv ? `${sep}private=1` : '');

  const readingRow = (r, s) => {
    if (!r.found) {
      return h('li.path-reading.missing', h('span', `${r.work_id} ${r.ref_from}${r.ref_to && r.ref_to !== r.ref_from ? '–' + r.ref_to : ''}`),
        h('span.small.muted', ' — not in your library'));
    }
    const href = `#/read/${encodeURIComponent(r.edition_id)}?pid=${encodeURIComponent(r.pid_from)}&until=${r.seq_to}&path=${encodeURIComponent(p.id)}&step=${s.n}${pq('&')}`;
    return h('li.path-reading', h('a.path-reading-link', { href },
      icon('book', { size: 18 }),
      h('span.path-reading-main',
        h('span.path-reading-label.serif', r.label),
        h('span.small.muted', [r.edition_title, r.edition_lang && r.edition_lang !== 'en' ? langName(r.edition_lang) : null,
          `${r.n_passages} passage${r.n_passages === 1 ? '' : 's'}`].filter(Boolean).join(' · '))),
      icon('arrowRight', { size: 18 })));
  };

  const journalLink = (step, q) => h('button.link-btn.small', { type: 'button', onclick: () => {
    state.journalPrefill = { title: `${p.title} — sitting ${step.n}: ${step.title}`, text: `${q}\n\n` };
    go('/study?tab=journal');
  } }, icon('journal', { size: 15 }), h('span', 'Write in journal'));

  const stepEl = (s) => {
    const box = h('input', { type: 'checkbox', checked: read.has(s.n), 'aria-label': `Mark sitting ${s.n} as read` });
    box.addEventListener('change', async () => {
      const on = box.checked;
      if (priv) { on ? read.add(s.n) : read.delete(s.n); return; }       // private: kept on this page only
      try {
        await put(`/api/study-paths/${encodeURIComponent(p.id)}/steps/${s.n}`, { read: on });
        on ? read.add(s.n) : read.delete(s.n);
      } catch (e) { box.checked = !on; toast('Could not save: ' + e.message); }
    });
    return h('section.path-step', { id: `step-${s.n}`, 'aria-labelledby': `step-title-${s.n}` },
      h('header.path-step-head',
        h('div', h('p.caps', `Sitting ${s.n}`), h('h2.path-step-title.serif#step-title-' + s.n, s.title)),
        h('label.path-read', box, h('span', 'Read'))),
      s.orientation ? h('p.path-orientation', s.orientation) : null,
      h('ol.path-readings', (s.readings || []).map((r) => readingRow(r, s))),
      s.commentary_hint ? h('details.path-hint', h('summary', icon('chevronRight', { size: 16, cls: 'disclose' }), h('span', 'Where readings differ')),
        h('p.small', s.commentary_hint)) : null,
      (s.reflection_questions || []).length ? h('div.path-questions', h('p.caps', 'To reflect on'),
        h('ul', s.reflection_questions.map((q) => h('li', h('p.serif', q), journalLink(s, q))))) : null);
  };

  const el = h('div.page.narrow.path-page',
    h('header.path-head',
      h('div.row.tight', h('span.badge.badge-quiet', LEVEL[p.level] || p.level || ''), h('span.small.muted', `${p.n_steps} sittings`)),
      h('h1.page-title.serif', p.title),
      p.summary ? h('p.path-summary', p.summary) : null,
      p.tradition_note ? h('div.note-card', icon('info', { size: 18 }), h('p', p.tradition_note)) : null,
      priv ? privateNote() : null,
      !p.library ? h('p.small.muted', 'The scripture library is not installed yet, so the readings cannot be opened.') : null),
    ...p.steps.map(stepEl));

  const target = ctx.query.get('step');
  if (target) requestAnimationFrame(() => document.getElementById(`step-${target}`)?.scrollIntoView({ block: 'start' }));
  return { el, title: p.title, topbar: { title: 'Study path', back: '/paths' } };
}
