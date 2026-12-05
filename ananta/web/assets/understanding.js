// "What I understood": Ananta's notes on the person's situation (the case file and the facts they stated), in plain
// words, which the person can correct or remove. A correction is saved on the Mac and read at the next message.
import { h, button, toast, confirmDialog, openSheet } from './ui.js';
import { icon } from './icons.js';
import { get, post } from './api.js';

const KIND = { person: 'person', relationship: 'relationship', event: 'event', number: 'number', date: 'date',
  constraint: 'limit', belief: 'belief', want: 'wish', dont_want: 'does not want', feeling: 'feeling', correction: 'your correction' };

/**
 * The panel. opts: {isPrivate, compact} — returns an element that loads itself.
 */
export function understandingPanel(cid, { isPrivate = false } = {}) {
  const root = h('div.understood', { 'aria-busy': 'true' });
  const live = h('p.sr-only', { 'aria-live': 'polite' });
  let view = null;
  const url = `/api/conversations/${encodeURIComponent(cid)}/understanding`;

  async function load() {
    try { view = await get(url); } catch (e) { root.replaceChildren(h('p.muted', e.message)); return; }
    draw();
  }
  async function change(body, done) {
    try {
      view = await post(url, { ...body, rev: view.rev });
      draw();
      live.textContent = done;
      toast(done);
    } catch (e) {
      if (e.status === 409) { toast(e.message); await load(); return; }
      toast('Could not save: ' + e.message);
    }
  }

  function itemRow(text, target, { meta = null } = {}) {
    const li = h('li.understood-item');
    const show = () => li.replaceChildren(
      h('div.understood-text', h('span', text), meta ? h('span.understood-meta', meta) : null),
      h('div.understood-actions',
        button('Change', edit, { cls: 'btn btn-small btn-quiet', attrs: { 'aria-label': `Change: ${text}` } }),
        button('Remove', remove, { cls: 'btn btn-small btn-quiet', attrs: { 'aria-label': `Remove: ${text}` } })));
    function edit() {
      const ta = h('textarea.text-area.understood-edit', { 'aria-label': 'Your correction', rows: 3, maxlength: 600 }, text);
      ta.value = text;
      const save = () => {
        const v = ta.value.trim();
        if (!v || v === text) { show(); return; }
        change({ action: 'edit', ...target, text: v }, 'Thank you — I will use your version from your next message.');
      };
      li.replaceChildren(ta, h('div.row.end.tight',
        button('Cancel', show, { cls: 'btn btn-small btn-quiet' }),
        button('Save', save, { cls: 'btn btn-small btn-primary' })));
      ta.focus();
    }
    function remove() {
      li.replaceChildren(h('div.understood-text', h('span', text)),
        h('div.understood-remove', h('p.small', 'Why take it out?'),
          h('div.row.tight',
            button('It isn’t right', () => change({ action: 'remove', ...target, reason: 'wrong' }, 'Removed. I will not assume it again.'), { cls: 'btn btn-small' }),
            button('I’d rather not keep it', () => change({ action: 'remove', ...target, reason: 'forget' }, 'Removed, without keeping a note of it.'), { cls: 'btn btn-small' }),
            button('Cancel', show, { cls: 'btn btn-small btn-quiet' }))));
      li.querySelector('button')?.focus();
    }
    show();
    return li;
  }

  function draw() {
    root.removeAttribute('aria-busy');
    const intro = h('p.understood-intro',
      'These are my notes on what you have shared, in my own words. If something is wrong or missing, change it — I will use your version from your next message on.');
    if (!view.available) {
      root.replaceChildren(intro, h('p.muted.understood-empty', 'Nothing yet. After your first message, my notes on what you shared will appear here.'), live);
      return;
    }
    const parts = [intro];
    if (view.stale) parts.push(h('p.small.muted.understood-stale', icon('info', { size: 14 }), h('span', 'My notes could not be updated after your last message, so they may be a little behind.')));
    for (const s of view.sections) {
      parts.push(h('section.understood-section',
        h('h3.understood-heading', s.heading),
        h('ul.understood-list', s.items.map((it) => itemRow(it.text, { field: s.field, index: it.index })))));
    }
    if (view.facts.length) {
      parts.push(h('details.understood-facts',
        h('summary', `Details you mentioned (${view.facts.length})`),
        h('p.small.muted', 'Things you said, as I noted them. Each one comes from your own words.'),
        h('ul.understood-list', view.facts.map((f) => itemRow(f.text, { fact: f.id },
          { meta: f.corrected ? 'corrected by you' : (f.turn ? `message ${f.turn}` : KIND[f.kind] || '') })))));
    }
    parts.push(h('div.understood-foot',
      h('p.small.muted', isPrivate || view.private
        ? 'This conversation is private: these notes are held only in memory and are forgotten when Ananta restarts.'
        : 'These notes are stored only on your Mac, with this conversation, and are deleted with it.'),
      h('div.row.tight',
        button('Clear these notes', async () => {
          const ok = await confirmDialog('Clear my notes on this conversation?', { confirmLabel: 'Clear', danger: true,
            detail: 'The messages stay. I will read the recent ones again when you next write.' });
          if (ok) change({ action: 'clear' }, 'Notes cleared.');
        }, { cls: 'btn btn-small btn-quiet', icon: 'trash' }),
        isPrivate ? null : h('a.btn.btn-small.btn-quiet', { href: `#/memory?c=${encodeURIComponent(cid)}` }, icon('note', { size: 16 }), h('span', 'Memory')))));
    parts.push(live);
    root.replaceChildren(...parts);
  }

  load();
  return root;
}

/** Opens the panel in a sheet. */
export function openUnderstanding(cid, { isPrivate = false } = {}) {
  return openSheet(understandingPanel(cid, { isPrivate }), { title: 'What I understood', wide: true });
}
