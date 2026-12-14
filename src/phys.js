const GM=4*Math.PI*Math.PI, KMS=4.7404;
const D2R=Math.PI/180;let EPOCH=0;
// real J2000 elements: a[AU], e, varpi (long. of perihelion), L0 (mean longitude); game masses (scaled)
const PL={
 mercury:{n:'Merkury',a:0.38710,e:0.20563,w:77.456,L0:252.251,m:2e-5,col:'#b3aca3',sz:3,soi:0.06,crash:0.006},
 venus:{n:'Wenus',a:0.72333,e:0.00677,w:131.533,L0:181.980,m:2e-4,col:'#e8c47a',sz:5,soi:0.12,crash:0.01},
 earth:{n:'Ziemia',a:1.00000,e:0.01671,w:102.947,L0:100.464,m:0,col:'#4fa3ff',sz:5,soi:0,crash:0},
 mars:{n:'Mars',a:1.52368,e:0.09340,w:336.041,L0:355.453,m:5e-5,col:'#e0603a',sz:4,soi:0.1,crash:0.008},
 jupiter:{n:'Jowisz',a:5.20260,e:0.04849,w:14.331,L0:34.351,m:0.02,col:'#d9a066',sz:9,soi:0.7,crash:0.04},
 saturn:{n:'Saturn',a:9.55491,e:0.05551,w:93.057,L0:50.077,m:0.008,col:'#e6d28a',sz:8,soi:0.6,crash:0.035},
 // komety: elementy oskulacyjne z epoki przelotu sondy, L0 przeliczone na J2000 (płaski model, bez nachylenia)
 tempel1:{n:'Tempel 1',a:3.121,e:0.5175,w:247.78,L0:248.2,m:0,col:'#bfe6ff',sz:3,soi:0,crash:0,comet:1},
 wild2:{n:'Wild 2',a:3.441,e:0.5400,w:177.8,L0:327.3,m:0,col:'#bfe6ff',sz:3,soi:0,crash:0,comet:1}
};
for(const k in PL){const p=PL[k];p.T=Math.pow(p.a,1.5);p.nn=2*Math.PI/p.T;p.wr=p.w*D2R;p.M0=(p.L0-p.w)*D2R;p.b=p.a*Math.sqrt(1-p.e*p.e);p.cw=Math.cos(p.wr);p.sw=Math.sin(p.wr);p.id=k;}
function kep(p,t){const M=p.M0+p.nn*(t+EPOCH);let E=M+p.e*Math.sin(M);for(let i=0;i<5;i++)E-=(E-p.e*Math.sin(E)-M)/(1-p.e*Math.cos(E));return E;}
function ppos(p,t){const E=kep(p,t),x=p.a*(Math.cos(E)-p.e),y=p.b*Math.sin(E);return[x*p.cw-y*p.sw,x*p.sw+y*p.cw];}
function pvel(p,t){const E=kep(p,t),dE=p.nn/(1-p.e*Math.cos(E)),x=-p.a*Math.sin(E)*dE,y=p.b*Math.cos(E)*dE;return[x*p.cw-y*p.sw,x*p.sw+y*p.cw];}
function orbitPts(p,n){const o=[];for(let i=0;i<=n;i++){const E=i/n*2*Math.PI,x=p.a*(Math.cos(E)-p.e),y=p.b*Math.sin(E);o.push([x*p.cw-y*p.sw,x*p.sw+y*p.cw]);}return o;}
function simulate(L,plan){EPOCH=L.ep;
 const E=PL.earth,pos=ppos(E,plan.t0),v=pvel(E,plan.t0),sv=Math.hypot(v[0],v[1]),rp=Math.hypot(pos[0],pos[1]);
 const lp=plan.launch.pro/KMS,lr=plan.launch.rad/KMS;
 let x=pos[0],y=pos[1],vx=v[0]+lp*v[0]/sv+lr*pos[0]/rp,vy=v[1]+lp*v[1]/sv+lr*pos[1]/rp,t=0,nodeF=null;
 const G=L.grav.map(k=>PL[k]),NG=G.length,TI=G.indexOf(PL[L.target]),GMS=G.map(p=>L.gm&&L.gm[p.id]!=null?L.gm[p.id]:p.m),GCR=G.map(p=>L.gm&&L.gm[p.id]!=null?0.006:p.crash),EI=G.indexOf(PL.earth),ESC=L.esc||0;
 const pts=[[x,y,0]];let nodeDone=!plan.node,res=null,minD=1e9,minI=0,firstEnc=-1,encBody=null;
 const at=tt=>{const o=new Array(NG);for(let j=0;j<NG;j++)o[j]=ppos(G[j],tt);return o;};
 function acc(x,y,P){const r2=x*x+y*y,r=Math.sqrt(r2),f=-GM/(r2*r);let ax=f*x,ay=f*y;
  for(let j=0;j<NG;j++){if(j===EI&&t<ESC)continue;const q=P[j],dx=x-q[0],dy=y-q[1],d2=dx*dx+dy*dy+1e-6,d=Math.sqrt(d2),g=-GM*GMS[j]/(d2*d);ax+=g*dx;ay+=g*dy;}return[ax,ay];}
 let P0=at(plan.t0);
 while(t<L.maxT){
  let dt=0.002;
  for(let j=0;j<NG;j++){if(j===EI&&t<ESC)continue;const q=P0[j],d=Math.hypot(x-q[0],y-q[1]);if(d<0.4)dt=Math.min(dt,Math.max(0.0001,0.002*d/0.4));}
  if(!nodeDone&&t+dt>=plan.node.t){dt=plan.node.t-t;if(dt<=1e-9){const sp=Math.hypot(vx,vy),ux=vx/sp,uy=vy/sp;let nx=-uy,ny=ux;if(nx*x+ny*y<0){nx=-nx;ny=-ny;}
   const p=plan.node.pro/KMS,r=plan.node.rad/KMS;vx+=p*ux+r*nx;vy+=p*uy+r*ny;nodeF=[x,y,ux,uy,nx,ny];nodeDone=true;continue;}}
  const ta=plan.t0+t,h=dt/2,PH=at(ta+h),P1=at(ta+dt);
  const a1=acc(x,y,P0);
  const x2=x+vx*h,y2=y+vy*h,vx2=vx+a1[0]*h,vy2=vy+a1[1]*h,a2=acc(x2,y2,PH);
  const x3=x+vx2*h,y3=y+vy2*h,vx3=vx+a2[0]*h,vy3=vy+a2[1]*h,a3=acc(x3,y3,PH);
  const x4=x+vx3*dt,y4=y+vy3*dt,vx4=vx+a3[0]*dt,vy4=vy+a3[1]*dt,a4=acc(x4,y4,P1);
  x+=dt/6*(vx+2*vx2+2*vx3+vx4);y+=dt/6*(vy+2*vy2+2*vy3+vy4);
  vx+=dt/6*(a1[0]+2*a2[0]+2*a3[0]+a4[0]);vy+=dt/6*(a1[1]+2*a2[1]+2*a3[1]+a4[1]);
  t+=dt;pts.push([x,y,t]);P0=P1;
  const i=pts.length-1,r=Math.hypot(x,y);
  if(r<0.08){res={k:'sun',i};break;}
  if(r>L.rmax*1.3){res={k:'out',i};break;}
  for(let j=0;j<NG;j++){const p=G[j],q=P1[j],d=Math.hypot(x-q[0],y-q[1]);
   if(j===TI){if(d<minD){minD=d;minI=i;}if(d<L.winR){res={k:'win',i};break;}}
   if(j===EI&&t<ESC)continue;
   if(d<GCR[j]){res={k:'crash',p,i};break;}
   if(firstEnc<0&&d<(j===EI&&ESC?0.12:p.soi)){firstEnc=i;encBody=p;}}
  if(res)break;
 }
 if(!res)res={k:'time',i:pts.length-1};
 return{pts,res,minD,minI,firstEnc,encBody,nodeF};
}
const LEVELS=[
 {name:'1. Mariner — Mars',e1:['dolecieć do Marsa',''],opt:{d:330,th:10,m:2.75},goal:'Dolecieć do Marsa',target:'mars',ep:-36,real:[1964,11,28],grav:['mercury','venus','mars','jupiter'],show:['mercury','venus','earth','mars'],budget:4.0,stars:[3.5,3.1],rmax:1.75,p:0.85,days:800,maxT:1.2,winR:0.06,reveal:0.3,
  brief:'Wyślij sondę do Marsa. Mars krąży wolniej niż Ziemia — celuj tam, gdzie BĘDZIE, gdy dolecisz.',
  tip:'Ustaw datę startu tak, by Mars wyprzedzał Ziemię o ok. 45°. To okno startowe — otwiera się co 26 miesięcy. Orbita Marsa jest wyraźnie eliptyczna: w peryhelium Mars jest bliżej i lot jest tańszy.'},
 {name:'2. Pioneer — Jowisz',e1:['zdjęcie Jowisza < 0,25 AU',''],opt:{d:210,th:-15,m:7.75},goal:'Zdjęcie Jowisza z < 0,25 AU',target:'jupiter',ep:-28.5,real:[1972,3,3],grav:['mercury','venus','mars','jupiter','saturn'],show:['mercury','venus','earth','mars','jupiter'],budget:10,stars:[9.2,8.4],rmax:6.2,p:0.6,days:400,maxT:5,winR:0.25,reveal:0.4,
  brief:'Zrób zdjęcie Jowisza z odległości mniejszej niż 0,25 AU. Lot trwa ok. 2 lat.',
  tip:'Start w kierunku ruchu Ziemi daje darmowe 30 km/s jej prędkości orbitalnej.'},
 {name:'3. MESSENGER — Merkury',e1:['dolecieć do Merkurego','hamowanie'],opt:{d:368,th:180,m:5.8},goal:'Dolecieć do Merkurego',target:'mercury',ep:4,real:[2004,8,3],grav:['mercury','venus','mars'],show:['mercury','venus','earth'],budget:7.2,stars:[6.6,6.1],rmax:1.15,p:0.85,days:400,maxT:0.8,winR:0.04,reveal:0.3,
  brief:'Dolecieć do Merkurego. Paradoks: żeby zbliżyć się do Słońca, trzeba HAMOWAĆ — odpal silnik przeciwnie do ruchu Ziemi.',
  tip:'Orbita Merkurego jest najbardziej eliptyczna w Układzie (e = 0,21). Najłatwiej trafić go w aphelium, gdy jest najdalej od Słońca. Przelot obok Wenus może wyhamować sondę za darmo.'},
 {name:'4. Voyager — Saturn',e1:['dolecieć do Saturna','proca przy Jowiszu'],opt:{d:220,th:-10,m:8.5},goal:'Dolecieć do Saturna (proca przy Jowiszu)',target:'saturn',ep:-23,real:[1977,8,20],grav:['mercury','venus','mars','jupiter','saturn'],show:['earth','mars','jupiter','saturn'],budget:9.6,stars:[9.2,8.8],rmax:10.6,p:0.55,days:400,maxT:8,winR:0.35,reveal:0.9,
  brief:'Paliwa nie wystarczy na lot prosto do Saturna. Przeleć blisko Jowisza — jego grawitacja rozpędzi sondę.',
  tip:'Przelot ZA Jowiszem (po jego tylnej stronie) przyspiesza sondę. Przed nim — hamuje.'},
 {name:'5. Deep Impact — Tempel 1',e1:['trafić w kometę','uderzenie'],opt:{d:42,th:0,m:3.08},goal:'Uderzyć w jądro komety Tempel 1',target:'tempel1',ep:4.92,real:[2005,1,12],grav:['mercury','venus','mars','tempel1'],show:['mercury','venus','earth','mars','tempel1'],budget:4.4,stars:[3.6,3.2],rmax:2.3,p:0.8,days:240,maxT:1.2,winR:0.012,reveal:0.3,
  brief:'Uderz w kometę Tempel 1. Jej jądro ma tylko 6 km — strefa trafienia jest maleńka, a kometa pędzi po wydłużonej orbicie.',
  tip:'Kometa jest najbliżej Słońca (1,5 AU) na początku lipca. Celuj w punkt, w którym będzie wtedy — sonda doleci tam po ok. pół roku.'},
 {name:'6. Stardust — Wild 2',e1:['przelot obok Wild 2','proca przy Ziemi'],opt:{d:89,th:-82,m:3.41},goal:'Przelecieć obok komety Wild 2 (proca przy Ziemi)',target:'wild2',ep:-1.08,real:[1999,2,7],grav:['venus','earth','mars','wild2'],gm:{earth:2e-4},esc:0.3,show:['venus','earth','mars','wild2'],budget:5,stars:[4.3,3.8],rmax:2.6,p:0.8,days:150,maxT:5.3,winR:0.03,reveal:0.4,
  brief:'Dolecieć do komety Wild 2. Paliwa nie starczy na lot wprost — okrąż Słońce i wróć do Ziemi po procę grawitacyjną.',
  tip:'Lot wprost kosztuje ok. 7 km/s. Wystartuj bokiem, w stronę Słońca (HDG ok. −80°): sonda wróci do Ziemi po ok. 16 miesiącach. Przelot tuż ZA Ziemią doda prędkości i wyrzuci ją w stronę Wild 2. Celuj przelotem manewrem korekcyjnym.'}
];
