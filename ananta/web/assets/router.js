// Hash router: #/path?query. Each route resolves to an async view function returning
// {el, title?, destroy?, topbar?:false|{title,back}}.

const routes = [];
let current = null;
let token = 0;
let mountFn = null;

export function route(pattern, load) { routes.push({ pattern, load }); }

export function parseHash(hash = location.hash) {
  const raw = hash.replace(/^#/, '') || '/';
  const qi = raw.indexOf('?');
  const path = qi >= 0 ? raw.slice(0, qi) : raw;
  const query = new URLSearchParams(qi >= 0 ? raw.slice(qi + 1) : '');
  return { path: path || '/', query };
}

export function go(path, { replace = false } = {}) {
  const target = '#' + path;
  if (location.hash === target) { render(); return; }
  if (replace) { history.replaceState(null, '', target); render(); }
  else location.hash = target;
}

export function back(fallback = '/') {
  // history.length > 1 is unreliable for deep links; track whether we navigated inside the app
  if (sessionStorage.getItem('ananta.navcount') > 1) history.back();
  else go(fallback, { replace: true });
}

export function currentRoute() { return parseHash(); }

/** mount(viewResult, ctx) is supplied by the app shell. */
export function start(mount) {
  mountFn = mount;
  window.addEventListener('hashchange', () => {
    sessionStorage.setItem('ananta.navcount', String(Number(sessionStorage.getItem('ananta.navcount') || 0) + 1));
    render();
  });
  sessionStorage.setItem('ananta.navcount', '1');
  render();
}

export async function render() {
  const my = ++token;
  const { path, query } = parseHash();
  for (const r of routes) {
    const m = path.match(r.pattern);
    if (!m) continue;
    const params = m.slice(1).map((x) => decodeURIComponent(x));
    const ctx = { path, query, params };
    if (current && current.destroy) {
      try { current.destroy(); } catch (e) { console.warn(e); }
    }
    current = null;
    let view;
    try {
      view = await r.load(ctx);
    } catch (e) {
      console.warn(e);
      view = { el: errorView(e), title: 'Something went wrong' };
    }
    if (my !== token) { view && view.destroy && view.destroy(); return; }  // a newer navigation won
    current = view;
    mountFn(view, ctx);
    return;
  }
  go('/', { replace: true });
}

function errorView(e) {
  const d = document.createElement('div');
  d.className = 'page narrow';
  d.innerHTML = '<div class="empty"><p class="empty-title serif">This page could not be opened</p><p class="muted"></p><p><a class="btn btn-quiet" href="#/">Return home</a></p></div>';
  d.querySelector('p.muted').textContent = (e && e.message) || String(e);
  return d;
}
