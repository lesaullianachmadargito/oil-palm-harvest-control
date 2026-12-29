const NAMA = "panen-1", BERKAS = ["./", "index.html", "style.css", "data.js", "grafik.js", "app.js", "manifest.webmanifest", "img/ikon.svg"];
self.addEventListener("install", e => e.waitUntil(caches.open(NAMA).then(c => c.addAll(BERKAS)).then(() => self.skipWaiting())));
self.addEventListener("activate", e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x !== NAMA).map(x => caches.delete(x)))).then(() => self.clients.claim())));
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET" || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(fetch(e.request).then(r => { if (r.ok) { const s = r.clone(); caches.open(NAMA).then(c => c.put(e.request, s)); } return r; }).catch(() => caches.match(e.request, { ignoreSearch: true })));
});
