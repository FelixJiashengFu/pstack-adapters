const prefix = 'pstack-adapters-' + self.registration.scope
const current = prefix + '4f71d35510ee96d5'
const assets = ["index.html", "icon.svg", "icon-192.png", "icon-512.png", "manifest.webmanifest"]
const urls = assets.map(
  name => new URL(name, self.registration.scope).href
)
self.addEventListener('install', event => {
  const assets = urls.map(url => new Request(url, {cache:'reload'}))
  event.waitUntil(caches.open(current).then(cache => cache.addAll(assets)).then(() => self.skipWaiting()))
})
self.addEventListener('activate', event => {
  event.waitUntil(caches.keys().then(keys => Promise.all(
    keys.filter(key => key.startsWith(prefix) && key !== current && /^[a-f0-9]{16}$/.test(key.slice(prefix.length)))
      .map(key => caches.delete(key))
  )).then(() => self.clients.claim()))
})
self.addEventListener('fetch', event => {
  if (event.request.method !== 'GET') return
  const url = new URL(event.request.url)
  url.hash = ''
  if (event.request.mode === 'navigate') url.search = ''
  const key = url.href === self.registration.scope ? urls[0] : url.href
  if (!urls.includes(key)) return
  event.respondWith(caches.match(key, {cacheName:current})
    .catch(() => undefined)
    .then(cached => cached || fetch(event.request)))
})
