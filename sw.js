const prefix = 'pstack-adapters-' + self.registration.scope
const current = prefix + '94ea08232a33d747'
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
  if (event.request.method !== 'GET' || !urls.includes(event.request.url)) return
  event.respondWith(caches.open(current).then(async cache => {
    try {
      const response = await fetch(event.request)
      if (response.ok) {
        await cache.put(event.request, response.clone())
        return response
      }
      return (await cache.match(event.request)) || response
    } catch {
      return (await cache.match(event.request)) || Response.error()
    }
  }))
})
