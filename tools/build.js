// node tools/build.js  → składa src/tpl.html + src/phys.js w index.html
const fs=require('fs'),path=require('path'),R=path.join(__dirname,'..');
fs.writeFileSync(path.join(R,'index.html'),fs.readFileSync(path.join(R,'src/tpl.html'),'utf8').replace('/*PHYS*/',fs.readFileSync(path.join(R,'src/phys.js'),'utf8')));
console.log('index.html zbudowany');
