// Keeps the app and card list on the device so it opens instantly and offline.
// The lists below are written by tools/release.py: each file with a short code made from its contents.
// A new version only downloads the files whose code changed. Run that script after changing any file, or phones keep the old copy.
const VERSION = 'dexo-42';
const FILES = {
  "index.html": "6ff2297d0456",
  "sets.json": "75bf68bc2d6d",
  "sets-ja.json": "4e93d70a3c21",
  "cards-new.json": "7ebb87675d69",
  "cards-old.json": "2240f02ccaa9",
  "cards-ja.json": "803d159a2882",
  "dex.json": "e4c4f9db0312",
  "worlds.json": "01d4cc18df9a",
  "manifest.webmanifest": "9fa6404b2d2e",
  "icon-180.png": "f91b19a35d2b",
  "icon-192.png": "cc69f9e80bd7",
  "pumpkin.png": "d197a38682aa",
  "pikachu.png": "da36193e5e05",
  "fonts/figtree.woff2": "85d7f36bea53",
  "fonts/figtree-ext.woff2": "d954d6400242",
  "fonts/bagel.woff2": "b5f233f2c9b3",
  "scan-worker.js": "7bf0f31445a7",
  "scan-cards.json": "6d8167f37519",
  "scan-cards.bin": "9cd8e1e8c552",
  "scan-art.bin": "d0b456d8e573"
};
// Only downloaded, and then kept, by people who scan Japanese cards
const LATER = {
  "scan-cards-ja.json": "fbb5af5195b1",
  "scan-cards-ja.bin": "eb93cdbfca3f",
  "scan-art-ja.bin": "524b6df57cc4"
};

const ALL = {...FILES, ...LATER}, STORE = 'dexo-files', BASE = new URL('./', location.href).href;
const key = f => BASE + f + '?v=' + ALL[f];
const code = async r => [...new Uint8Array(await crypto.subtle.digest('SHA-256', await r.arrayBuffer()))].slice(0, 6).map(b => b.toString(16).padStart(2, '0')).join('');

self.addEventListener('install', e => e.waitUntil((async () => {
  const c = await caches.open(STORE), before = (await caches.keys()).filter(k => /^dexo-\d+$/.test(k));
  await Promise.all(Object.keys(ALL).map(async f => {
    if (await c.match(key(f))) return;
    // versions up to 40 kept a whole copy each: take over what is still the same
    for (const k of before) {
      const old = await (await caches.open(k)).match(BASE + (f === 'index.html' ? '' : f), {ignoreSearch: true});
      if (old && await code(old.clone()) === ALL[f]) return c.put(key(f), old);
    }
    if (f in LATER) return;
    const r = await fetch(BASE + f, {cache: 'no-cache'});
    if (!r.ok || await code(r.clone()) !== ALL[f]) throw Error('Not up to date yet: ' + f); // the browser tries again next time
    await c.put(key(f), r);
  }));
})()));

self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (/^dexo-\d+$/.test(k)) await caches.delete(k);
  const c = await caches.open(STORE), now = new Set(Object.keys(ALL).map(key));
  for (const r of await c.keys()) if (!now.has(r.url)) await c.delete(r);
  await self.clients.claim();
})()));

self.addEventListener('message', e => { if (e.data === 'update') self.skipWaiting(); if (e.data === 'version') e.ports[0]?.postMessage(VERSION); });

self.addEventListener('fetch', e => {
  const url = e.request.url.split(/[?#]/)[0], f = url.slice(BASE.length) || 'index.html';
  if (e.request.method !== 'GET' || !url.startsWith(BASE) || !(f in ALL)) return;
  e.respondWith(caches.open(STORE).then(async c => {
    const had = await c.match(key(f)); if (had) return had;
    const r = await fetch(e.request);
    if (r.ok && f in LATER) { const copy = r.clone(); e.waitUntil(code(r.clone()).then(x => x === LATER[f] && c.put(key(f), copy))); }
    return r;
  }));
});
