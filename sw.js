const prefix = 'pstack-adapters-' + self.registration.scope
const current = prefix + 'f392e4d631b8d671'
const urls = ['./', 'index.html', 'manifest.webmanifest', 'icon.svg'].map(
  name => new URL(name, self.registration.scope).href
)
self.addEventListener('install', event => {
  event.waitUntil(caches.open(current).then(cache => cache.addAll(urls)).then(() => self.skipWaiting()))
})
self.addEventListener('activate', event => {
  event.waitUntil(caches.keys().then(keys => Promise.all(
    keys.filter(key => key.startsWith(prefix) && key !== current).map(key => caches.delete(key))
  )).then(() => self.clients.claim()))
})
self.addEventListener('fetch', event => {
  if (event.request.method !== 'GET') return
  const url = new URL(event.request.url)
  url.hash = ''
  if (event.request.mode === 'navigate') url.search = ''
  const key = url.href
  if (!urls.includes(key)) return
  event.respondWith(caches.open(current).then(async cache => {
    try {
      const response = await fetch(event.request)
      if (response.ok) {
        await cache.put(key, response.clone()).catch(() => {})
        return response
      }
      return (await cache.match(key)) || response
    } catch {
      return (await cache.match(key)) || Response.error()
    }
  }))
})
