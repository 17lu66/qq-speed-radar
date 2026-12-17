const C='qqradar-pro-9.0.4',core=['./','./index.html','./radar.js','./radar.css','./search.json','./core.json','./status.json','./manifest.webmanifest','./icon-192.png','./icon-512.png']
self.addEventListener('install',e=>e.waitUntil(caches.open(C).then(c=>c.addAll(core.map(u=>new Request(u,{cache:'reload'})))).then(()=>self.skipWaiting())))
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('qqradar-')&&k!==C).map(k=>caches.delete(k)))).then(()=>clients.claim())))
self.addEventListener('fetch',e=>{
 const r=e.request,u=new URL(r.url);if(r.method!=='GET'||u.origin!==location.origin||!u.href.startsWith(self.registration.scope))return
 e.respondWith((async()=>{let c=await caches.open(C);try{let res=await fetch(r,{cache:'no-cache'});if(!res.ok)throw Error();if(u.pathname.endsWith('.json'))await res.clone().json();await c.put(u.pathname,res.clone());return res}catch{return await c.match(u.pathname)||(r.mode==='navigate'?await c.match('./index.html'):Response.error())}})())
})
