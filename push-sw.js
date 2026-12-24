// Loot Fleet attack alerts: shows a notification when another pilot takes one of your Galaxy systems.
// Registered with scope /push/ so it never controls or caches the game pages.
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('push',e=>{let d={};try{d=e.data?e.data.json():{}}catch(_){d={title:'Loot Fleet',body:e.data&&e.data.text()}}
 e.waitUntil(self.registration.showNotification(d.title||'Loot Fleet',{body:d.body||'',icon:'/icon-192.png',badge:'/icon-192.png',...(d.image?{image:d.image}:{}),tag:d.tag||'lf',renotify:true,requireInteraction:true,data:{url:d.url||'/game'}}))});
self.addEventListener('notificationclick',e=>{e.notification.close();const url=new URL((e.notification.data&&e.notification.data.url)||'/game',self.location.origin).href;
 e.waitUntil((async()=>{for(const c of await self.clients.matchAll({type:'window',includeUncontrolled:true}))if(new URL(c.url).pathname.startsWith('/game')){await c.focus();c.navigate(url);return}await self.clients.openWindow(url)})())});
