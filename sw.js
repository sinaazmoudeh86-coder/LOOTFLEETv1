// Loot Fleet v2 has no service worker. This file replaces the v1 worker:
// it clears v1's caches, unregisters itself and reloads open tabs so returning players get the new site.
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil((async()=>{
  for(const k of await caches.keys())await caches.delete(k);
  await self.registration.unregister();
  for(const c of await self.clients.matchAll({type:'window'}))c.navigate(c.url);
})()));
