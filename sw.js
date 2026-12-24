// Keeps the app itself available offline. Recordings are saved by the page and never pass through here.
const V='recaps-43a5d382',CORE=["./", "index.html", "library.json", "covers.json", "manifest.json", "icon-180.png", "icon-512.png"];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(V).then(c=>c.addAll(CORE.map(u=>new Request(u,{cache:'reload'})))))});
self.addEventListener('activate',e=>e.waitUntil(clients.claim()));
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin||u.pathname.includes('/audio/'))return;
  e.respondWith((async()=>{const c=await caches.open(V),hit=await c.match(u.pathname.endsWith('/')?'./':u.href.split('?')[0]);
    if(!hit)return fetch(e.request);
    const net=fetch(e.request).then(r=>r.ok?r:hit).catch(()=>hit);
    return Promise.race([net,new Promise(r=>setTimeout(r,2500,hit))])})())});
