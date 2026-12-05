// Memory: what Ananta keeps, in plain words, and every control over it — this conversation's notes, items remembered
// across conversations (opt-in), summaries of earlier conversations, export, and forgetting.
import { h, toggle, button, iconButton, toast, confirmDialog, spinner, fmtDate } from './ui.js';
import { icon } from './icons.js';
import { get, post, patch, del } from './api.js';
import { state, saveSettings, forgetPrivate } from './store.js';
import { go } from './router.js';
import { understandingPanel, openUnderstanding } from './understanding.js';

const ON_MAC = ['127.0.0.1', 'localhost', '[::1]', '::1'].includes(location.hostname);

/** POST/PATCH a memory text; a sensitive item (crisis, or someone else's private details) needs a clear yes. */
async function withSensitiveConfirm(send) {
  try { return await send(false); } catch (e) {
    if (e.status !== 422 || !e.data || e.data.code !== 'sensitive') throw e;
    const ok = await confirmDialog('Remember this anyway?', { confirmLabel: 'Remember it',
      detail: e.message + ' It would be stored only on your Mac, and you can delete it here at any time.' });
    if (!ok) return null;
    return send(true);
  }
}

function explainer() {
  return h('section.memory-explainer', { 'aria-labelledby': 'mem-what' },
    h('h2.section-title#mem-what', 'What stays on your Mac'),
    h('ul.plain-list',
      h('li', h('strong', 'Your conversations'), ' — the messages, until you delete them.'),
      h('li', h('strong', 'What I understood'), ' in each conversation — my notes on your situation and the details you mentioned. You can read and correct them, and they are deleted with the conversation.'),
      h('li', h('strong', 'Remembered items'), ' — only if you turn on memory across conversations below. Short notes you approve; nothing is added without your say.'),
      h('li', h('strong', 'Private conversations'), ' — never written to disk, never remembered, and forgotten when Ananta restarts.')),
    h('p.small.muted', 'All of this lives in Ananta’s own folder on your Mac. Nothing is sent over the internet unless you turn on an external model in Settings, and then only what that setting describes.'));
}

function itemsBlock() {
  const list = h('ul.memory-list');
  const sums = h('ul.memory-list');
  const addInput = h('input.text-input', { placeholder: 'Something I should keep in mind…', 'aria-label': 'New thing to remember', maxlength: 1000 });
  async function draw() {
    list.replaceChildren(spinner());
    let r;
    try { r = await get('/api/memory'); } catch (e) { list.replaceChildren(h('li.muted', e.message)); return; }
    list.replaceChildren(...(r.items.length ? r.items.map(itemRow) : [h('li.memory-empty', 'Nothing is remembered yet.')]));
    const ss = r.conversation_summaries || [];
    sums.replaceChildren(...(ss.length ? ss.map(sumRow) : [h('li.memory-empty', 'No summaries of earlier conversations.')]));
  }
  function editInPlace(textEl, value, save) {
    const inp = h('textarea.text-area.memory-edit', { 'aria-label': 'Edit', rows: 3, maxlength: 1000 });
    inp.value = value;
    const wrap = h('div.form-stack', inp, h('div.row.end.tight',
      button('Cancel', () => wrap.replaceWith(textEl), { cls: 'btn btn-small btn-quiet' }),
      button('Save', async () => {
        const v = inp.value.trim();
        if (!v || v === value) { wrap.replaceWith(textEl); return; }
        try { if (await save(v)) { textEl.textContent = v; wrap.replaceWith(textEl); toast('Saved'); } } catch (e) { toast(e.message); }
      }, { cls: 'btn btn-small btn-primary' })));
    textEl.replaceWith(wrap);
    inp.focus();
  }
  function itemRow(m) {
    const text = h('span.memory-text', m.text);
    const use = h('input', { type: 'checkbox', checked: !!m.enabled, 'aria-label': `Use “${m.text}”` });
    use.addEventListener('change', () => patch(`/api/memory/${m.id}`, { enabled: use.checked }).catch((e) => toast(e.message)));
    const li = h('li.memory-item', h('label.memory-use', { title: 'Use this item' }, use), text,
      h('span.row.tight',
        iconButton('edit', 'Edit', () => editInPlace(text, m.text, (v) => withSensitiveConfirm((c) => patch(`/api/memory/${m.id}`, { text: v, confirm_sensitive: c || undefined })).then((r) => { if (r) m.text = v; return r; }))),
        iconButton('trash', 'Delete', async () => { await del(`/api/memory/${m.id}`); li.remove(); toast('Deleted'); if (!list.children.length) draw(); })));
    return li;
  }
  function sumRow(s) {
    const text = h('span.memory-text', s.text);
    const li = h('li.memory-item', h('span.memory-text-wrap', h('span.understood-meta', `${s.title || 'A conversation'} · ${fmtDate(s.updated)}`), text),
      h('span.row.tight',
        iconButton('edit', 'Edit summary', () => editInPlace(text, s.text, (v) => withSensitiveConfirm((c) => patch(`/api/memory/summaries/${encodeURIComponent(s.conversation_id)}`, { text: v, confirm_sensitive: c || undefined })))),
        iconButton('trash', 'Forget this summary', async () => { await del(`/api/memory/summaries/${encodeURIComponent(s.conversation_id)}`); li.remove(); toast('Forgotten'); })));
    return li;
  }
  const add = async () => {
    const t = addInput.value.trim();
    if (!t) return;
    try {
      const r = await withSensitiveConfirm((c) => post('/api/memory', { text: t, kind: 'note', confirm_sensitive: c || undefined }));
      if (r) { addInput.value = ''; draw(); }
    } catch (e) { toast(e.message); }
  };
  addInput.addEventListener('keydown', (e) => { if (e.key === 'Enter') add(); });
  const body = h('div.form-stack',
    h('h3.memory-sub', 'Things I remember'), list,
    h('div.row.nowrap', addInput, button('Add', add, { cls: 'btn' })),
    h('h3.memory-sub', 'Summaries of earlier conversations'),
    h('p.small.muted', 'While memory is on, a short summary of each conversation helps later ones. Details of a crisis, and sensitive details about other people, are left out.'),
    sums,
    // exporting or forgetting everything at once works on the Mac only, not from a paired phone (PS4)
    !ON_MAC ? h('p.small.muted', 'Export and “forget everything” are available on the Mac itself. Here you can forget items one at a time.') : h('div.row.tight.memory-tools',
      h('a.btn.btn-small', { href: '/api/memory/export', download: 'ananta-memory.json' }, icon('download', { size: 16 }), h('span', 'Export what is remembered')),
      button('Forget everything remembered', async () => {
        const ok = await confirmDialog('Forget everything remembered across conversations?', { confirmLabel: 'Forget all', danger: true,
          detail: 'Every remembered item and every conversation summary is deleted from your Mac. Your conversations themselves stay.' });
        if (!ok) return;
        await del('/api/memory');
        toast('Forgotten');
        draw();
      }, { cls: 'btn btn-small btn-quiet danger', icon: 'trash' })));
  return { body, draw };
}

function conversationsBlock() {
  const list = h('ul.memory-list');
  (async () => {
    list.replaceChildren(spinner());
    let convs = [];
    try { convs = await get('/api/conversations'); } catch (e) { list.replaceChildren(h('li.muted', e.message)); return; }
    if (!convs.length) { list.replaceChildren(h('li.memory-empty', 'No saved conversations.')); return; }
    list.replaceChildren(...convs.slice(0, 50).map((c) => {
      const li = h('li.memory-item',
        h('span.memory-text-wrap', h('span.memory-text', c.title || 'Untitled'), h('span.understood-meta', fmtDate(c.updated || c.created))),
        h('span.row.tight',
          button('What I understood', () => openUnderstanding(c.id), { cls: 'btn btn-small btn-quiet' }),
          iconButton('trash', `Forget “${c.title || 'Untitled'}”`, async () => {
            const ok = await confirmDialog('Forget this conversation?', { confirmLabel: 'Forget it', danger: true,
              detail: 'Its messages, my notes on it and its summary are deleted from your Mac. This cannot be undone.' });
            if (!ok) return;
            await del(`/api/conversations/${encodeURIComponent(c.id)}`);
            li.remove();
            toast('Forgotten');
          })));
      return li;
    }));
  })();
  return list;
}

export async function memoryView(ctx) {
  const s = state.settings || {};
  const cid = ctx.query.get('c');
  let conv = null;
  if (cid) { try { conv = await get(`/api/conversations/${encodeURIComponent(cid)}`); } catch { conv = null; } }
  const items = itemsBlock();
  items.body.hidden = !s.memory_enabled;
  const tg = toggle('Remember across conversations', !!s.memory_enabled, async (on) => {
    try { await saveSettings({ memory_enabled: on }); } catch (e) { toast('Could not save: ' + e.message); return; }
    items.body.hidden = !on;
    toast(on ? 'Memory is on' : 'Memory is off — nothing new will be remembered', { timeout: 2400 });
    if (on) items.draw();
  }, { hint: 'Off by default. When on, the items you approve, and short summaries of related earlier conversations, are read at the start of a reply. Never in private conversations.' });
  if (s.memory_enabled) items.draw();

  const thisConv = conv ? h('section.memory-block', { 'aria-labelledby': 'mem-this' },
    h('h2.section-title#mem-this', 'This conversation'),
    h('p.small.muted', conv.title || ''),
    understandingPanel(cid, { isPrivate: !!conv.private }),
    conv.private ? null : h('div.row.tight', button('Forget this conversation', async () => {
      const ok = await confirmDialog('Forget this conversation?', { confirmLabel: 'Forget it', danger: true,
        detail: 'Its messages, my notes on it and its summary are deleted from your Mac. This cannot be undone.' });
      if (!ok) return;
      await del(`/api/conversations/${encodeURIComponent(cid)}`);
      forgetPrivate(cid);
      toast('Forgotten');
      go('/memory', { replace: true });
    }, { cls: 'btn btn-small btn-quiet danger', icon: 'trash' }))) : null;

  const el = h('div.page.narrow.memory-page',
    h('div.page-head', h('div', h('h1.page-title', 'Memory'),
      h('p.page-sub', 'Everything Ananta keeps about you is here, where you can read it, change it or let it go.'))),
    thisConv,
    h('section.memory-block', { 'aria-labelledby': 'mem-across' },
      h('h2.section-title#mem-across', 'Across conversations'),
      tg, items.body),
    h('section.memory-block', { 'aria-labelledby': 'mem-convs' },
      h('h2.section-title#mem-convs', 'Your conversations'),
      h('p.small.muted', 'Open my notes on any conversation, or forget one completely.'),
      conversationsBlock()),
    explainer());
  return { el, title: 'Memory', topbar: { title: 'Memory', back: cid ? `/c/${encodeURIComponent(cid)}` : '/settings' } };
}
