// node tools/build.js → index.html (+ ?v=wersja na grafikach, version.json)
const fs=require('fs'),path=require('path'),R=process.argv[2]||path.join(__dirname,'..');
let h=fs.readFileSync(path.join(R,'src/tpl.html'),'utf8').replace('/*PHYS*/',fs.readFileSync(path.join(R,'src/phys.js'),'utf8'));
const v=(h.match(/APPVER='([\d.]+)'/)||[])[1],d=(h.match(/APPDATE='([^']+)'/)||[])[1];
h=h.replace(/(img\/[\w.-]+\.(?:png|jpg))(?!\?)/g,'$1?v='+v);
fs.writeFileSync(path.join(R,'index.html'),h);
const vf=path.join(R,'version.json');let notes='';try{notes=JSON.parse(fs.readFileSync(vf,'utf8')).notes||''}catch(e){}
fs.writeFileSync(vf,JSON.stringify({version:v,date:d,notes},null,1)+'\n');console.log('index.html v'+v);
