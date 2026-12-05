// Ananta — app shell: routes, top bar, theme, onboarding, keyboard shortcuts, offline shell.
import { h, iconButton, closeTopOverlay, closeAllOverlays, fmtElapsed, toast } from './ui.js';
import { icon, mark } from './icons.js';
import { route, start, back as goBack } from './router.js';
import { state, loadSettings, applyTheme, applyTextSize, onSettings, prefs } from './store.js';
import { onApiProblem, MOCK } from './api.js';
import { activeTurns, onTurnsChange } from './turns.js';

const lazy = (mod, name) => async (ctx) => (await import(mod))[name](ctx);

route(/^\/$/, lazy('./home.js', 'homeView'));
route(/^\/c\/(.+)$/, lazy('./chat.js', 'chatView'));
route(/^\/conversations$/, lazy('./conversations.js', 'conversationsView'));
route(/^\/voice$/, lazy('./voice.js', 'voiceView'));
route(/^\/library$/, lazy('./library.js', 'libraryView'));
route(/^\/library\/(.+)$/, lazy('./library.js', 'workView'));
route(/^\/read\/(.+)$/, lazy('./reader.js', 'readerView'));
route(/^\/passage\/(.+)$/, lazy('./reader.js', 'passageView'));
route(/^\/catalog$/, lazy('./catalog.js', 'catalogView'));
route(/^\/paths$/, lazy('./paths.js', 'pathsView'));
route(/^\/paths\/(.+)$/, lazy('./paths.js', 'pathView'));
route(/^\/study$/, lazy('./study.js', 'studyView'));
route(/^\/settings$/, lazy('./settings.js', 'settingsView'));
route(/^\/memory$/, lazy('./memory.js', 'memoryView'));

const NAV = [
  { href: '#/conversations', label: 'Conversations', icon: 'chat', match: /^\/(conversations|c\/)/ },
  { href: '#/library', label: 'Library', icon: 'books', match: /^\/(library|read|passage|catalog|paths)/ },
  { href: '#/study', label: 'Study', icon: 'book', match: /^\/study/ },
  { href: '#/settings', label: 'Settings', icon: 'sliders', match: /^\/(settings|memory)/ },
];

const topbar = document.getElementById('topbar');
const viewRoot = document.getElementById('view');
let lastPath = null;

function renderTopbar(view, ctx) {
  const tb = view.topbar;
  if (tb === false) { topbar.hidden = true; return; }
  topbar.hidden = false;
  const conf = tb || {};
  const left = h('div.topbar-left');
  if (conf.back) {
    left.append(iconButton('back', 'Back', () => goBack(typeof conf.back === 'string' ? conf.back : '/'), { cls: 'topbar-back' }));
  }
  left.append(h('a.brand', { href: '#/', 'aria-label': 'Ananta — home' }, mark({ size: 24 }), h('span.brand-word', 'Ananta')));
  const title = conf.title ? h('div.topbar-title-wrap',
    conf.private ? h('span.private-dot', { title: 'Private — not saved', 'aria-label': 'Private conversation' }, icon('lock', { size: 14 })) : null,
    h('span.topbar-title', conf.title)) : h('span.topbar-spacer');
  const right = h('div.topbar-right');
  const working = h('div.topbar-working');
  right.append(working);
  if (conf.actions) right.append(...conf.actions);
  else {
    const nav = h('nav.topnav', { 'aria-label': 'Sections' });
    for (const n of NAV) {
      const cur = n.match.test(ctx.path);
      nav.append(h('a.topnav-link' + (cur ? '.current' : ''), { href: n.href, 'aria-current': cur ? 'page' : null, title: n.label },
        icon(n.icon, { size: 20 }), h('span.topnav-text', n.label)));
    }
    right.append(nav);
  }
  topbar.replaceChildren(left, title, right);
  drawWorking();
}

// A quiet pill in the top bar while a reply is being written elsewhere
function drawWorking() {
  const slot = topbar.querySelector('.topbar-working');
  if (!slot) return;
  const here = location.hash.replace(/^#/, '');
  const t = activeTurns().find((x) => !here.startsWith(`/c/${encodeURIComponent(x.cid)}`) && !here.startsWith('/voice'));
  slot.replaceChildren(t ? h('a.working-pill.compact', { href: `#/c/${encodeURIComponent(t.cid)}`, title: 'Ananta is replying — open the conversation' },
    h('span.breath.small-breath', { 'aria-hidden': 'true' }), h('span.working-text', 'Replying'), h('span.faint', fmtElapsed((Date.now() - t.startedAt) / 1000))) : '');
}
onTurnsChange(drawWorking);
setInterval(drawWorking, 1000);

function mount(view, ctx) {
  closeAllOverlays();
  document.body.className = view.bodyClass || '';
  renderTopbar(view, ctx);
  viewRoot.replaceChildren(view.el);
  document.title = view.title && view.title !== 'Ananta' ? `${view.title} · Ananta` : 'Ananta';
  if (ctx.path !== lastPath && !view.keepScroll) window.scrollTo(0, 0);
  lastPath = ctx.path;
  if (view.focus) view.focus();
}

// ------------------------------------------------------------------ keyboard
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') {
    if (closeTopOverlay()) { e.preventDefault(); return; }
  }
  const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName) || document.activeElement?.isContentEditable;
  if (typing || e.metaKey || e.ctrlKey || e.altKey) return;
  if (e.key === '/') {
    const target = document.querySelector('.search-input, .composer-input');
    if (target) { e.preventDefault(); target.focus(); }
  }
});

// ------------------------------------------------------------------ problems
let pairShown = false;
onApiProblem((kind, msg) => {
  if (kind === 'signin' && !pairShown) {
    // On the Mac, Ananta answers only a browser signed in by its own app (so other accounts and programs on this
    // Mac cannot read your conversations): open it from the Ananta icon, which signs this browser in.
    pairShown = true;
    viewRoot.replaceChildren(h('div.page.narrow', h('div.empty',
      mark({ size: 40 }),
      h('p.empty-title.serif', 'Open Ananta from its app'),
      h('p.muted', 'For your privacy, Ananta only opens in a browser it has signed in. Open the Ananta icon in Applications (or Spotlight: “Ananta”). In Terminal you can also run: ananta open'))));
    topbar.hidden = true;
    return;
  }
  if (kind === 'unpaired' && !pairShown) {
    pairShown = true;
    viewRoot.replaceChildren(h('div.page.narrow', h('div.empty',
      mark({ size: 40 }),
      h('p.empty-title.serif', 'This device isn’t paired yet'),
      h('p.muted', msg || 'Open the pairing link shown in Ananta’s Settings on your Mac (Settings › Use on iPhone).'))));
    topbar.hidden = true;
  }
});

// ------------------------------------------------------------------ boot
async function boot() {
  if (MOCK) document.documentElement.dataset.mock = MOCK;
  try {
    await loadSettings();
    applyTheme(state.settings.theme);
    applyTextSize(prefs().textSize);
  } catch (e) {
    if (e.status === 401) return;          // the sign-in / pairing message is already shown
    viewRoot.replaceChildren(h('div.page.narrow', h('div.empty', mark({ size: 40 }),
      h('p.empty-title.serif', 'Ananta isn’t answering'),
      h('p.muted', 'The local server could not be reached. If you closed it, start Ananta again on your Mac, then reload this page.'),
      h('p.small.faint', e.message),
      h('button.btn.btn-quiet', { type: 'button', onclick: () => location.reload() }, 'Reload'))));
    return;
  }
  onSettings((s) => { applyTheme(s.theme); applyTextSize(prefs().textSize); });
  matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => applyTheme(state.settings && state.settings.theme));
  start(mount);
  if (!state.settings.onboarded) {
    const { showOnboarding } = await import('./onboarding.js');
    showOnboarding();
  }
}

if ('serviceWorker' in navigator && window.isSecureContext) {
  window.addEventListener('load', () => navigator.serviceWorker.register('/sw.js').catch(() => {}));
}
window.addEventListener('unhandledrejection', (e) => {
  if (e.reason && e.reason.name === 'AbortError') { e.preventDefault(); return; }
  console.warn(e.reason);
  if (e.reason && e.reason.message) toast(e.reason.message);
  e.preventDefault();
});

boot();
