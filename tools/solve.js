const fs=require('fs');const li=+process.argv[2];
let src=fs.readFileSync(require('path').join(__dirname,'../src/phys.js'),'utf8').replace(/B\d/g,'99').replace(/S\d/g,'[0,0]');
eval(src+';global.LEVELS=LEVELS;global.simulate=simulate;');
const L=LEVELS[li];
const cfg=[[-30,30,5,2,5,.15,10],[-30,30,5,7.5,11.5,.25,10],[140,220,5,4,11,.3,8],[-25,25,5,7.5,11,.25,10],[-30,30,3,2.6,4.4,.02,2],[-90,-75,1,3.4,3.8,.01,1]][li];
let best=null,wins=[];
for(let d=0;d<=L.days;d+=cfg[6]){for(let th=cfg[0];th<=cfg[1];th+=cfg[2]){const a=th*Math.PI/180;
 for(let m=cfg[3];m<=cfg[4];m+=cfg[5]){if(best&&m>best.m+0.6)break;
  const r=simulate(L,{t0:d/365.25,launch:{pro:m*Math.cos(a),rad:m*Math.sin(a)},node:null});
  if(r.res.k==='win'){wins.push([+m.toFixed(2),d,th,+r.pts[r.res.i][2].toFixed(2),r.encBody?r.encBody.n:'-']);if(!best||m<best.m)best={m:+m.toFixed(2),d,th};break;}}}}
wins.sort((a,b)=>a[0]-b[0]);
console.log(li,JSON.stringify(best),wins.length,JSON.stringify(wins.slice(0,6)));
// window spread: days with win under best+0.5
const dd=[...new Set(wins.filter(w=>w[0]<=best.m+0.5).map(w=>w[1]))];console.log(li,'days',dd.length?Math.min(...dd)+'-'+Math.max(...dd):'');
