// The build supplies a content hash and a complete list of offline files.
// Keep the previous player active until every open game has closed.
const prefix = 'sip-pocket-' + self.registration.scope + ':'
const cacheID = prefix + '__VERSION__'
const assets = __FILES__.map(name => new URL(name, self.registration.scope).href)

self.addEventListener('install', event => {
  event.waitUntil(caches.open(cacheID).then(cache => cache.addAll(
    assets.map(url => new Request(url, { cache: 'reload' }))
  )))
})
self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    for (const key of await caches.keys()) {
      if (key.startsWith(prefix) && key !== cacheID) await caches.delete(key)
    }
    await self.clients.claim()
  })())
})
self.addEventListener('fetch', event => {
  if (event.request.method !== 'GET') return
  const url = new URL(event.request.url)
  url.search = ''
  if (url.href === self.registration.scope) url.pathname += 'index.html'
  if (!assets.includes(url.href)) return
  event.respondWith(caches.open(cacheID).then(async cache =>
    (await cache.match(url.href)) || fetch(event.request)))
})
