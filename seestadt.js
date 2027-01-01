// Aschenkrone – Schwarzwall auf dem See (Morhaven und, als Nachbarreich, Aldmark): Laternen an den Stegen, Boote, Fässer und Kisten vor den Häusern, Netze zum Trocknen
// Hier stehen nur die Orte, in denselben Listen wie in stadtleben.js. Gezeichnet wird in r3d.js (kramGeo, stadtLeben) und r2d.js (kram2).
(()=>{'use strict';
if(!G.SEE)return;
const T=G.TILE,K=G.T,X=G.SX,Y=G.SY,W=G.W,h2=G.h2,at=G.tileAt;
const KRAM=[],voll=new Set(),k2=(x,y)=>y*4000+x,steg=(x,y)=>at(x,y)===K.BRIDGE&&G.SEE.art(x-X,y-Y)===2,frei=(x,y)=>steg(x,y)&&G.walkTile(x,y)&&!voll.has(k2(x,y)),zu=new Set();
// Vor Türen, an Runensteinen, an Toren und wo Figuren stehen, bleibt frei
for(const b of G.BUILD)if(b.door)for(let y=0;y<3;y++)for(let x=-1;x<=1;x++)zu.add(k2(b.door.tx+x,b.y+b.h+y));
for(const n of G.NPCS)for(let y=-1;y<=1;y++)for(let x=-1;x<=1;x++)zu.add(k2(Math.floor(n.hx/T)+x,Math.floor(n.hy/T)+y));
for(const r of G.RUNES||[])for(let y=-1;y<=1;y++)for(let x=-1;x<=1;x++)zu.add(k2(r.x+x,r.y+y));
for(const g of G.GATEP||[])for(let y=-3;y<=3;y++)for(let x=-3;x<=3;x++)zu.add(k2(g.x+x,g.y+y));
for(const g of [[-116,1],[122,40],[0,44]])for(let y=-3;y<=3;y++)for(let x=-3;x<=3;x++)zu.add(k2(X+g[0]+x,Y+g[1]+y));
if(G.mailboxes)try{for(const m of G.mailboxes())zu.add(k2(Math.floor(m.x),Math.floor(m.y)));}catch(e){}
const stelle=(k,x,y,r,felder,mehr)=>{for(const [a,b] of felder)voll.add(k2(a,b));KRAM.push(Object.assign({k,x,y,r,felder},mehr));};
// Rand am Wasser: genau ein Nachbar ist Wasser, gegenüber bleiben zwei Felder Steg frei
const rand=(x,y)=>{if(!frei(x,y)||zu.has(k2(x,y)))return null;let q=null;for(const [a,c] of [[1,0],[-1,0],[0,1],[0,-1]])if(at(x+a,y+c)===K.WATER){if(q)return null;q=[a,c];}if(!q)return null;const [a,c]=q;return frei(x-a,y-c)&&frei(x-2*a,y-2*c)&&frei(x+c,y+a)&&frei(x-c,y-a)?q:null;};
// ---- Laternen alle neun Felder ----
const LAT=[];for(let i=0;i<30000&&LAT.length<130;i++){const x=X-120+Math.floor(h2(i,1,911)*245),y=Y-50+Math.floor(h2(i,2,911)*130),q=rand(x,y);if(!q||LAT.some(l=>Math.hypot(l[0]-x,l[1]-y)<9))continue;LAT.push([x,y]);stelle('laterne',x+.5+q[0]*.3,y+.5+q[1]*.3,Math.atan2(q[1],-q[0]),[[x,y]],{});}
// ---- Netze und Fischfässer am Hafen ----
let nz=0;for(let i=0;i<9000&&nz<9;i++){const x=X+52+Math.floor(h2(i,3,911)*70),y=Y+10+Math.floor(h2(i,4,911)*68),q=rand(x,y);if(!q||q[0]||!frei(x+1,y)||zu.has(k2(x+1,y))||KRAM.some(e=>Math.hypot(e.x-x,e.y-y)<(e.k==='netz'?11:3)))continue;nz++;stelle('netz',x+1,y+.5+q[1]*.25,0,[[x,y],[x+1,y]],{});}
// ---- Vor den Häusern ----
for(const b of G.BUILD){if(!b.see||!b.w||b.kind==='stall'||b.kind==='chapel'||b.kind==='mill'||h2(b.x,b.y,74)<.3)continue;const y=b.y+b.h,n=b.w>=10?3:1;for(let i=0;i<n;i++){const a=h2(b.x+i,b.y,73),k=a<.4?'faesser':a<.7?'kisten':'saecke',x=b.x+(n>1?Math.floor((i+.5)*b.w/n):h2(b.x,b.y,75)<.5?0:b.w-1);if(frei(x,y)&&!zu.has(k2(x,y))&&frei(x,y+1)&&frei(x,y+2))stelle(k,x+.5,y+.42,0,[[x,y]],{});}}
// ---- Boote liegen neben den Stegen. [x, y, Drehung, Größe] ----
const BOOTE=[[89.0,28.7,0.2,1],[-9.3,14.2,1.5,1],[106.4,43.1,-0.2,1.5],[92.2,77.3,0,1],[-89.2,60.6,0,1],[98.7,76.9,0,1.5],[-26.9,-16.2,1.5,1],[104.0,77.6,-0.2,1],[10.4,-11.8,0,1],[56.1,60.7,0,1],[-96.0,50.2,-0.2,1],[-100.1,19.7,0,1],[-69.8,-27.0,0,1],[-73.8,-8.5,0,1.5],[5.2,-12.6,0,1],[-93.5,13.6,0.2,1],[119.5,45.3,0,1],[10.0,15.6,0,1],[-96.2,39.0,0,1],[46.5,27.7,1.5,1],[72.4,23.5,-0.2,1],[-43.2,9.7,0,1],[-66.6,-9.9,0,1.5],[-102.0,-9.7,0.2,1.5],[39.0,-1.1,0,1.5],[-6.3,-20.0,-0.2,1],[-4.7,32.5,0,1],[84.3,74.9,0.2,1.5],[86.1,66.7,0,1.5],[114.7,44.9,-0.2,1],[-3.9,-40.9,0,1],[63.0,21.3,0,1],[-67.0,16.7,0.2,1],[29.1,-9.9,-0.2,1],[-92.6,56.7,-0.2,1.5],[34.6,30.6,0.2,1],[-50.3,11.3,0,1.5],[-96.0,8.6,0,1],[-68.7,9.9,1.5,1],[119.6,50.6,0,1],[5.3,-35.4,0,1],[93.8,25.6,0.2,1],[98.4,71.1,1.5,1],[-3.8,37.4,-0.2,1.5],[85.6,45.1,-0.2,1],[-2.8,-17.2,-0.2,1],[-99.6,-3.2,0,1],[-106.0,28.5,1.5,1],[-107.3,20.6,1.5,1],[-76.8,-17.0,0,1.5],[-50.9,2.9,0,1],[-78.2,43.6,-0.2,1.5],[-28.4,8.3,0.2,1],[-69.1,24.0,0,1.5],[105.3,72.6,-0.2,1.5],[121.3,60.9,0.2,1],[-61.2,-17.0,0,1.5],[60.8,66.4,0,1],[-60.4,25.7,1.5,1],[79.7,46.3,0,1],[106.4,68.1,0,1],[-83.0,-22.8,0,1.5],[89.9,46.4,-0.2,1],[99.8,25.0,0.2,1],[70.8,53.2,0,1],[92.4,21.1,0.2,1],[-14.0,13.2,0.2,1],[-8.4,-11.3,0,1],[-16.2,-8.0,0,1],[19.0,-18.7,1.5,1],[42.1,26.6,-0.2,1],[121.6,56.2,1.5,1],[-3.6,15.9,0.2,1],[5.5,42.9,0.2,1]];
for(const [bx,by,r0,g] of BOOTE){let best=null;for(const r of [r0,r0+Math.PI/2])for(const [dx,dy] of [[0,0],[1,0],[-1,0],[0,1],[0,-1],[1,1],[-1,-1],[1,-1],[-1,1]]){const x=X+bx+dx*.7,y=Y+by+dy*.7,c=Math.cos(r),s=-Math.sin(r);let ok=1;for(let u=-1.75*g;u<=1.76*g&&ok;u+=.5)for(const v of [-.8*g,0,.8*g]){const a=Math.floor(x+c*u-s*v),b=Math.floor(y+s*u+c*v);if(at(a,b)!==K.WATER||voll.has(k2(a,b))){ok=0;break;}}if(ok&&(!best||Math.hypot(dx,dy)<best[3]))best=[x,y,r,Math.hypot(dx,dy)];}
 if(best){const [x,y,r]=best,c=Math.cos(r),s=-Math.sin(r),f=[];for(let u=-1.75*g;u<=1.76*g;u+=.5){const k=[Math.floor(x+c*u),Math.floor(y+s*u)];if(!f.some(q=>q[0]===k[0]&&q[1]===k[1]))f.push(k);}stelle('boot',x,y,r,f,{g,nr:KRAM.length});}}
if(G.SEEH){G.KRAM=KRAM;G.LEINEN=[];G.HUNDE=[];}else G.KRAM.push(...KRAM);
// Eigene Deko und Beete des Spielers gehen vor
const sperre=()=>{const P=G.P,L=P&&P.vdeco&&P.vdeco.city||[],S=new Set();for(const it of L)if(G.FDECO[it.i])for(const [a,b] of G.decoFoot(it.i,it.x,it.y))S.add(k2(a,b));if(G.farm)for(const f of G.farm.values())S.add(k2(f.tx,f.ty));for(const e of KRAM){e.weg=e.felder.some(([a,b])=>S.has(k2(a,b)));if(!e.weg&&e.k!=='boot')for(const [a,b] of e.felder)G.VDS[b*W+a]=1;}};
const mr=G.markRunes;G.markRunes=()=>{mr();sperre();};sperre();
// Alte Spielstände: Steht der Held im Wasser, in einem Haus oder in einem Fass, rückt er auf den nächsten Steg
{const a=G.load;G.load=function(...q){const r=a.apply(this,q),P=G.P;if(r&&P&&!G.room){const x=Math.floor(P.x/T),y=Math.floor(P.y/T);if(G.SEE.art(x-X,y-Y)&&!G.walkTile(x,y)||voll.has(k2(x,y))||at(x,y)===K.WATER&&G.SEE.art(x-X,y-Y)===1){let b=null,bd=99;for(let j=-16;j<=16;j++)for(let i=-16;i<=16;i++){const d=Math.hypot(i,j);if(d<bd&&at(x+i,y+j)!==K.WATER&&G.walkTile(x+i,y+j)&&!voll.has(k2(x+i,y+j))){bd=d;b=[x+i,y+j];}}if(b){P.x=(b[0]+.5)*T;P.y=(b[1]+.5)*T;}}}return r;};}
})();
