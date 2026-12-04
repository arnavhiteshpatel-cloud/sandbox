// Study: bookmarks, notes on passages, a private journal, and reading history.
import { h, spinner, emptyState, errorState, iconButton, button, toast, fmtDate, confirmDialog, autogrow, scriptText } from './ui.js';
import { icon } from './icons.js';
import { get, post, del } from './api.js';
import { state, rememberPrivate } from './store.js';
import { go } from './router.js';

const TABS = [
  { id: 'bookmarks', label: 'Bookmarks', icon: 'bookmark' },
  { id: 'notes', label: 'Notes', icon: 'note' },
  { id: 'journal', label: 'Journal', icon: 'journal' },
  { id: 'history', label: 'Reading history', icon: 'history' },
];

export async function studyView(ctx) {
  const tab = TABS.some((t) => t.id === ctx.query.get('tab')) ? ctx.query.get('tab') : 'bookmarks';
  const body = h('div.study-body', spinner());
  const tabs = h('nav.tabs', { 'aria-label': 'Study sections' }, TABS.map((t) => h('a.tab' + (t.id === tab ? '.current' : ''),
    { href: `#/study?tab=${t.id}`, 'aria-current': t.id === tab ? 'page' : null }, icon(t.icon, { size: 18 }), h('span', t.label))));
  const el = h('div.page.narrow', h('div.page-head', h('div', h('h1.page-title', 'Study'), h('p.page-sub', 'Your own space with the texts. Everything here stays on your Mac.'))), tabs, body);
  const load = { bookmarks, notes, journal, history }[tab];
  try { body.replaceChildren(await load(ctx)); } catch (e) { body.replaceChildren(errorState(e)); }
  return { el, title: 'Study', topbar: { title: 'Study' } };
}

async function bookmarks() {
  const items = await get('/api/bookmarks');
  if (!items.length) return emptyState('No bookmarks yet', 'Save a passage from a source card or the reader, and it will wait for you here.', h('a.btn.btn-quiet', { href: '#/library' }, 'Open the Library'));
  const list = h('ul.study-list');
  for (const b of items) {
    const li = h('li.study-item',
      h('a.study-link', { href: `#/passage/${encodeURIComponent(b.pid)}` },
        h('span.study-title.serif', b.label || (b.passage && b.passage.ref_label) || b.pid),
        b.passage ? scriptText(b.passage.text.length > 240 ? b.passage.text.slice(0, 240) + '…' : b.passage.text, null, { cls: 'study-snippet' }) : h('span.small.muted', 'This passage is no longer in the library.'),
        h('span.tiny.faint', fmtDate(b.created))),
      iconButton('trash', 'Remove bookmark', async () => { await del(`/api/bookmarks/${b.id}`); li.remove(); toast('Bookmark removed'); }));
    list.append(li);
  }
  return list;
}

async function notes() {
  const items = await get('/api/notes');
  if (!items.length) return emptyState('No notes yet', 'Open any passage and choose “Add a note” to write your reflections beside the text.');
  const list = h('ul.study-list');
  for (const n of items) {
    const li = h('li.study-item',
      h('a.study-link', { href: `#/passage/${encodeURIComponent(n.pid)}` },
        h('span.study-title.serif', refFromPid(n.pid)),
        h('span.study-snippet.pre', n.text),
        h('span.tiny.faint', fmtDate(n.updated))),
      iconButton('trash', 'Delete note', async () => {
        if (!(await confirmDialog('Delete this note?', { confirmLabel: 'Delete', danger: true }))) return;
        await del(`/api/notes/${n.id}`); li.remove();
      }));
    list.append(li);
  }
  return list;
}
const refFromPid = (pid) => {
  const [ed, ref] = pid.split(':');
  return `${ed.split('.')[0].split('-').map((s) => s[0].toUpperCase() + s.slice(1)).join(' ')} ${ref || ''}`;
};

async function history() {
  const items = await get('/api/history');
  const empty = () => emptyState('Nothing read yet', 'Passages you open in the Library appear here.');
  if (!items.length) return empty();
  const wrap = h('div.history');
  const list = h('ul.study-list', items.map((x) => {
    const li = h('li.study-item',
      h('a.study-link.row-link', { href: `#/passage/${encodeURIComponent(x.pid)}` },
        h('span.study-title.serif', x.ref_label || x.pid), h('span.tiny.faint', fmtDate(x.opened))),
      iconButton('close', `Forget ${x.ref_label || 'this passage'}`, async () => {
        try {
          await del(`/api/history/${encodeURIComponent(x.pid)}`);
          li.remove();
          if (!list.children.length) wrap.replaceChildren(empty());
        } catch (e) { toast(e.message); }
      }));
    return li;
  }));
  const clear = button('Clear reading history', async () => {
    if (!(await confirmDialog('Clear your reading history?', { detail: 'The list of passages you have opened will be forgotten. Bookmarks and notes are kept.', confirmLabel: 'Clear', danger: true }))) return;
    try { await del('/api/history'); wrap.replaceChildren(empty()); toast('Reading history cleared'); } catch (e) { toast(e.message); }
  }, { cls: 'btn btn-quiet btn-small', icon: 'trash' });
  wrap.append(h('div.row.between.journal-bar', h('p.small.muted', 'Passages you opened, most recent first. Only on your Mac.'), clear), list);
  return wrap;
}

// ------------------------------------------------------------------ journal
async function journal(ctx) {
  const entries = await get('/api/journal');
  const wrap = h('div.journal');
  const listEl = h('ul.study-list.journal-list');
  const editorSlot = h('div.journal-editor-slot');
  const openId = ctx.query.get('entry');

  const drawList = () => {
    listEl.replaceChildren(...entries.map((j) => h('li.study-item', h('button.study-link.journal-row', { type: 'button', onclick: () => edit(j) },
      h('span.study-title.serif', j.title || firstLine(j.text) || 'Untitled'),
      h('span.study-snippet', (j.text || '').slice(0, 180) + ((j.text || '').length > 180 ? '…' : '')),
      h('span.tiny.faint', fmtDate(j.updated))))));
    if (!entries.length) listEl.replaceChildren(h('li', emptyState('Your journal is empty', 'A private place to write. Nothing is shared with Ananta unless you choose “Connect to teachings”.')));
  };

  function edit(entry = null, prefill = null) {
    const title = h('input.text-input.journal-title', { value: entry ? entry.title : (prefill && prefill.title) || '', placeholder: 'Title (optional)', 'aria-label': 'Title' });
    const text = h('textarea.text-area.journal-text', { placeholder: 'Write freely…', 'aria-label': 'Journal entry' });
    text.value = entry ? entry.text : (prefill && prefill.text) || '';
    autogrow(text);
    const status = h('span.small.muted', { 'aria-live': 'polite' }, entry ? `Last saved ${fmtDate(entry.updated)}` : 'Not saved yet');
    let current = entry ? { ...entry } : null;
    const save = async (quiet = false) => {
      if (!text.value.trim() && !title.value.trim()) return null;
      const r = await post('/api/journal', { id: current ? current.id : undefined, title: title.value.trim(), text: text.value });
      const now = Date.now() / 1000;
      if (!current) { current = { id: r.id, title: title.value.trim(), text: text.value, updated: now, created: now }; entries.unshift(current); }
      else { Object.assign(current, { title: title.value.trim(), text: text.value, updated: now }); const e = entries.find((x) => x.id === current.id); if (e) Object.assign(e, current); }
      status.textContent = 'Saved';
      if (!quiet) toast('Saved');
      drawList();
      return current;
    };
    const connect = async () => {
      const t = text.value.trim();
      if (!t) { toast('Write something first.'); return; }
      await save(true);
      const conv = await post('/api/conversations', {});
      if (conv.private) rememberPrivate(conv);
      state.pending = { cid: conv.id, text: `I wrote this in my journal and would like to reflect on it in the light of the teachings:\n\n${t}`, via: 'journal' };
      go('/c/' + encodeURIComponent(conv.id));
    };
    const editor = h('div.journal-editor',
      h('div.row.between', h('span.caps', entry ? 'Edit entry' : 'New entry'), iconButton('close', 'Close editor', () => editorSlot.replaceChildren())),
      title, text,
      h('div.row.between.journal-actions', status,
        h('div.row',
          entry ? iconButton('trash', 'Delete entry', async () => {
            if (!(await confirmDialog('Delete this journal entry?', { confirmLabel: 'Delete', danger: true }))) return;
            await del(`/api/journal/${current.id}`);
            entries.splice(entries.findIndex((x) => x.id === current.id), 1);
            editorSlot.replaceChildren(); drawList();
          }) : null,
          button('Connect to teachings', connect, { cls: 'btn btn-quiet btn-small', icon: 'chat' }),
          button('Save', () => save(), { cls: 'btn btn-primary btn-small' }))),
      h('p.tiny.faint', '“Connect to teachings” starts a new conversation with this entry — only when you press it.'));
    editorSlot.replaceChildren(editor);
    text.focus();
    if (prefill) text.setSelectionRange(text.value.length, text.value.length);
    editor.scrollIntoView({ block: 'nearest' });
  }

  drawList();
  wrap.append(h('div.row.between.journal-bar', h('p.small.muted', 'Private reflections. Kept only on your Mac.'), button('New entry', () => edit(), { cls: 'btn btn-primary btn-small', icon: 'plus' })), editorSlot, listEl);
  if (openId) { const e = entries.find((x) => x.id === openId); if (e) edit(e); }
  else if (state.journalPrefill) {
    // "Write in journal" from a study path: a new, unsaved entry that starts with the question
    const pre = state.journalPrefill;
    state.journalPrefill = null;
    edit(null, pre);
  }
  return wrap;
}
const firstLine = (t) => (t || '').split('\n')[0].slice(0, 80);
