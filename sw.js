/* 새 글은 늘 인터넷에서 먼저 받고, 끊겼을 때만 저장해 둔 쪽을 보여 줍니다 */
const V = 'freud-v1';
const CORE = ['/offline.html', '/diary.html', '/index.html', '/saved.html'];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(V).then(async c => {
    for (const u of CORE) {
      try {
        const r = await fetch(u, { cache: 'reload' });
        if (!r.ok) continue;
        const h = await r.clone().text();
        await c.put(u, new Response(h, { headers: { 'Content-Type': 'text/html; charset=utf-8' } }));
        for (const m of h.matchAll(/(?:src|href)="\/?(assets\/[^"]+\?v=\w+)"/g)) await c.add('/' + m[1]);
      } catch (_) {}
    }
  }).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('freud-') && k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  const key = u.pathname === '/' ? '/index.html' : u.pathname + (u.pathname.startsWith('/assets/') ? u.search : '');
  e.respondWith(fetch(e.request).then(r => {
    if (r.ok && !r.redirected) { const c = r.clone(); caches.open(V).then(x => x.put(key, c)); }
    return r;
  }).catch(async () => (await caches.match(key)) || (e.request.mode === 'navigate' ? caches.match('/offline.html') : Response.error())));
});
