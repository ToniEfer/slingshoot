// node tools/build.js → index.html (+ ?v=wersja na grafikach, version.json)
const fs=require('fs'),path=require('path'),R=process.argv[2]||path.join(__dirname,'..');
let h=fs.readFileSync(path.join(R,'src/tpl.html'),'utf8').replace('/*PHYS*/',fs.readFileSync(path.join(R,'src/phys.js'),'utf8'));
const v=(h.match(/APPVER='([\d.]+)'/)||[])[1],d=(h.match(/APPDATE='([^']+)'/)||[])[1];
h=h.replace(/(img\/[\w.-]+\.(?:png|jpg))(?!\?)/g,'$1?v='+v);
fs.writeFileSync(path.join(R,'index.html'),h);
const vf=path.join(R,'version.json');let notes='';try{notes=JSON.parse(fs.readFileSync(vf,'utf8')).notes||''}catch(e){}
fs.writeFileSync(vf,JSON.stringify({version:v,date:d,notes},null,1)+'\n');console.log('index.html v'+v);
// service worker (offline / iOS „Dodaj do ekranu początkowego”): lista plików gry, cache zależny od wersji
const walk=d=>fs.readdirSync(path.join(R,d),{withFileTypes:true}).flatMap(e=>e.isDirectory()?walk(d+'/'+e.name):[d+'/'+e.name]);
const ASSETS=['./','index.html','manifest.webmanifest',...['img','fonts','voice/radio'].flatMap(walk)].filter(f=>!/\.(json|DS_Store)$|\/\./.test(f)&&!/icon-1024/.test(f));
fs.writeFileSync(path.join(R,'sw.js'),`// generowane przez tools/build.js — nie edytuj
const CACHE='slingshoot-${v}',ASSETS=${JSON.stringify(ASSETS)};
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(CACHE).then(c=>Promise.all(ASSETS.map(a=>c.add(a).catch(()=>{})))));});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const r=e.request,u=new URL(r.url);if(r.method!=='GET'||u.origin!==location.origin)return;
 const net=/\\/(index\\.html|version\\.json|sw\\.js)?$/.test(u.pathname)||u.pathname.endsWith('version.json');
 if(net)e.respondWith(fetch(r).then(res=>{const c=res.clone();caches.open(CACHE).then(x=>x.put(r,c));return res;}).catch(()=>caches.match(r,{ignoreSearch:true})));
 else e.respondWith(caches.match(r,{ignoreSearch:true}).then(m=>m||fetch(r).then(res=>{const c=res.clone();caches.open(CACHE).then(x=>x.put(r,c));return res;})));});
`);console.log('sw.js',ASSETS.length,'plików');
