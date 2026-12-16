// Garde la page et les photos en cache pour qu'elle marche sans connexion.
const CACHE = "sc-v12";
const CORE = ["./", "index.html", "manifest.webmanifest", "icons/icon-32.png", "icons/icon-512-maskable.png", "icons/icon-180.png", "icons/icon-192.png", "icons/icon-512.png", "collections/liste.json", "collections/speed-champions.json", "collections/technic.json"];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  // Page : réseau d'abord (pour avoir la dernière version), cache si hors ligne.
  if (req.mode === "navigate") {
    e.respondWith(fetch(req).then(r => {
      const copy = r.clone(); caches.open(CACHE).then(c => c.put("index.html", copy)); return r;
    }).catch(() => caches.match("index.html")));
    return;
  }
  // Liste des galeries et fichiers des collections : réseau d'abord, pour voir les nouveautés.
  if (url.pathname.endsWith("gallery.json") || url.pathname.includes("/collections/")) {
    e.respondWith(fetch(req).then(r => {
      const copy = r.clone(); caches.open(CACHE).then(c => c.put(req, copy)); return r;
    }).catch(() => caches.match(req)));
    return;
  }
  // Photos, icônes et polices : cache d'abord, puis réseau.
  if (url.origin === location.origin || url.host.endsWith("gstatic.com") || url.host.endsWith("googleapis.com") || url.host === "unpkg.com") {
    e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(r => {
      if (r.ok || r.type === "opaque") { const copy = r.clone(); caches.open(CACHE).then(c => c.put(req, copy)); }
      return r;
    })));
  }
});
