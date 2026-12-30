// Works offline: always tries the newest files first, and falls back to the saved copy.
// It also marks the pages as isolated, which lets the voice tool use more than one processor core.
const CACHE = 'animetion-1';
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
const mark = r => {
  if (!r || r.type === 'error' || r.type === 'opaque' || r.status === 0) return r;
  const h = new Headers(r.headers); h.set('Cross-Origin-Opener-Policy', 'same-origin'); h.set('Cross-Origin-Embedder-Policy', 'require-corp'); h.set('Cross-Origin-Resource-Policy', 'same-origin');
  return new Response(r.body, { status: r.status, statusText: r.statusText, headers: h });
};
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  if (/\/voice\/[^/]+\.(onnx|part\d)$/.test(u.pathname)) return; // big files: the voice tool keeps its own copy
  e.respondWith((async () => {
    const c = await caches.open(CACHE);
    try { const r = await fetch(e.request); if (r.ok) c.put(e.request, r.clone()); return mark(r); }
    catch { return mark((await c.match(e.request, { ignoreSearch: true })) || (e.request.mode === 'navigate' && await c.match('./')) || Response.error()); }
  })());
});
