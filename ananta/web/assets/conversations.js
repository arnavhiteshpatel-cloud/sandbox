// Conversations list: saved conversations (newest first) and this tab's private ones, clearly marked.
import { get, del } from './api.js';
import { h, fmtDate, emptyState, iconButton, confirmDialog, spinner } from './ui.js';
import { icon } from './icons.js';
import { privateConversations, forgetPrivate } from './store.js';

export async function conversationsView() {
  const list = h('ul.conv-list');
  const el = h('div.page.narrow',
    h('div.page-head', h('h1.page-title.serif', 'Conversations'),
      h('a.btn.btn-primary', { href: '#/' }, icon('plus', { size: 18 }), h('span', 'New'))),
    list);
  list.append(spinner());
  const [convs, privs] = await Promise.all([get('/api/conversations'), Promise.resolve(privateConversations())]);
  list.replaceChildren();
  const row = (c, priv) => {
    const li = h('li.conv-row',
      h('a.conv-link', { href: `#/c/${encodeURIComponent(c.id)}` },
        h('span.conv-title', c.title || 'Untitled'),
        h('span.conv-meta',
          priv ? h('span.badge.badge-private', icon('lock', { size: 12 }), 'Private · this session only') : null,
          h('span', fmtDate(c.updated || c.created)),
          c.n ? h('span', `${c.n} message${c.n === 1 ? '' : 's'}`) : null)),
      iconButton('trash', priv ? 'Forget this private conversation' : 'Delete conversation', async () => {
        const ok = await confirmDialog(priv ? 'Forget this private conversation?' : `Delete “${c.title || 'Untitled'}”?`, { confirmLabel: priv ? 'Forget' : 'Delete', danger: true, detail: 'This cannot be undone.' });
        if (!ok) return;
        try { await del(`/api/conversations/${encodeURIComponent(c.id)}`); } catch { /* already gone */ }
        if (priv) forgetPrivate(c.id);
        li.remove();
        if (!list.children.length) list.replaceWith(emptyList());
      }, { cls: 'conv-delete' }));
    return li;
  };
  for (const c of privs) list.append(row(c, true));
  for (const c of convs) list.append(row(c, false));
  const emptyList = () => emptyState('No conversations yet', 'When you talk with Ananta, your conversations are kept here — only on your Mac.', h('a.btn.btn-quiet', { href: '#/' }, 'Begin'));
  if (!list.children.length) list.replaceWith(emptyList());
  return { el, title: 'Conversations', topbar: { title: 'Conversations' } };
}
