// Ananta service worker: keeps the app shell (HTML, CSS, JS, icons) available offline.
// It NEVER caches /api responses — conversations and scripture always come live from the local server.
// Strategy: network first (the server is local and fast, so updates show at once), cache as fallback.

const CACHE = 'ananta-shell-v9';
const SHELL = [
  '/',
  '/manifest.webmanifest',
  '/assets/base.css', '/assets/components.css', '/assets/views.css',
  '/assets/app.js', '/assets/api.js', '/assets/mock.js', '/assets/store.js', '/assets/router.js', '/assets/ui.js',
  '/assets/icons.js', '/assets/names.js', '/assets/render.js', '/assets/turns.js', '/assets/composer.js',
  '/assets/audio.js', '/assets/home.js', '/assets/conversations.js', '/assets/chat.js', '/assets/voice.js',
  '/assets/library.js', '/assets/reader.js', '/assets/catalog.js', '/assets/study.js', '/assets/settings.js',
  '/assets/paths.js',
  '/assets/onboarding.js',
  '/assets/icons/mark.svg', '/assets/icons/icon.svg', '/assets/icons/icon-180.png', '/assets/icons/icon-192.png',
  '/assets/icons/icon-512.png',
];

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim()));
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  if (url.pathname.startsWith('/api/') || url.pathname === '/pair' || url.pathname === '/open') return;   // never cached
  const isPage = req.mode === 'navigate';
  const isShell = isPage || url.pathname.startsWith('/assets/') || url.pathname === '/manifest.webmanifest';
  if (!isShell) return;
  event.respondWith((async () => {
    try {
      const res = await fetch(req);
      if (res.ok) {
        const copy = res.clone();
        caches.open(CACHE).then((c) => c.put(isPage ? '/' : req, copy)).catch(() => {});
      }
      return res;
    } catch (err) {
      const cached = await caches.match(isPage ? '/' : req);
      if (cached) return cached;
      throw err;
    }
  })());
});
