// Keeps the app and card list on the device so it opens instantly and offline.
// Change VERSION whenever any file below changes, or phones keep the old copy.
const VERSION = 'card-finder-19';
const FILES = ['./', 'sets.json', 'cards-new.json', 'cards-old.json', 'manifest.webmanifest', 'icon-180.png', 'icon-192.png', 'pumpkin.png',
  'scan-worker.js', 'scan-cards.json', 'scan-cards.bin', 'scan-art.bin'];

self.addEventListener('install', e => e.waitUntil(
  caches.open(VERSION).then(c => c.addAll(FILES.map(f => new Request(f, {cache: 'reload'}))))));

self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (k.startsWith('card-finder-') && k !== VERSION) await caches.delete(k);
  await self.clients.claim();
})()));

self.addEventListener('message', e => { if (e.data === 'update') self.skipWaiting(); });

self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(caches.open(VERSION).then(c => c.match(e.request, {ignoreSearch: true})).then(r => r || fetch(e.request)));
});
