// Aschenkrone – Leben in den Straßen von Eichenhain (nur Aldmark): Laternen, Karren, Fässer und Säcke vor den Häusern, Wäscheleinen über den Gassen, Hunde, Zugpferde
// Hier stehen nur Ort und Verhalten. Gezeichnet wird in r3d.js (kramGeo, stadtLeben) und r2d.js (kram2, hund2).
// Alles wird bei jedem Start gleich berechnet. Was fest steht, sperrt sein Feld über G.VDS, wie aufgestellte Deko.
(()=>{'use strict';
if(G.WORLD!=='aldmark')return;
const T=G.TILE,K=G.T,X=G.VCX,Y=G.VCY,W=G.W,h2=G.h2,at=G.tileAt;
const KRAM=[],voll=new Set(),k2=(x,y)=>y*4000+x,frei=(x,y)=>G.walkTile(x,y)&&!voll.has(k2(x,y)),strasse=(x,y)=>at(x,y)===K.COBBLE;
const HAUS=G.BUILD.filter(b=>b.w&&b.kind!=='stall'&&b.kind!=='keep'&&b.kind!=='mill'&&Math.hypot(b.x-X,b.y-Y)<112),zu=new Set();
// Vor Türen, an Schreinen und wo Figuren stehen, bleibt frei
for(const b of G.BUILD)if(b.door)for(let y=0;y<4;y++)for(let x=-1;x<=1;x++)zu.add(k2(b.door.tx+x,b.y+b.h+y));
for(const n of G.NPCS)for(let y=-1;y<=1;y++)for(let x=-1;x<=1;x++)zu.add(k2(Math.floor(n.hx/T)+x,Math.floor(n.hy/T)+y));
for(const r of G.RUNES||[])for(let y=-1;y<=1;y++)for(let x=-1;x<=1;x++)zu.add(k2(r.x+x,r.y+y));
for(const g of G.GATEP||[])for(let y=-3;y<=3;y++)for(let x=-3;x<=3;x++)zu.add(k2(g.x+x,g.y+y));
if(G.mailboxes)try{for(const m of G.mailboxes())zu.add(k2(Math.floor(m.x),Math.floor(m.y)));}catch(e){}
const stelle=(k,x,y,r,felder,mehr)=>{for(const [a,b] of felder)voll.add(k2(a,b));KRAM.push(Object.assign({k,x,y,r,felder},mehr));};
// ---- Karren: am Tor, am Markt, vor Stall und Werkstatt. [Art, Mitte, Richtung] ----
const flaeche=(x0,y0,w,h)=>{for(let y=y0-1;y<=y0+h;y++)for(let x=x0-1;x<=x0+w;x++){const rand=x<x0||y<y0||x>=x0+w||y>=y0+h;if(rand?!G.walkTile(x,y)&&at(x,y)!==K.HOUSE:!frei(x,y)||zu.has(k2(x,y)))return false;}return true;};
const suche=(cx,cy,w,h,R)=>{let best=null,bd=1e9;for(let y=-R;y<=R;y++)for(let x=-R;x<=R;x++){const d=Math.hypot(x,y);if(d<bd&&flaeche(X+cx+x,Y+cy+y,w,h)){bd=d;best=[X+cx+x,Y+cy+y];}}return best;};
for(const [art,cx,cy] of [['gespann',-88,4],['gespann',14,72],['gespann',84,6],['karren',-22,4],['karren',2,-14],['karren',-52,-24],['karren',-34,24],['karren',58,48],['karren',-12,44],['karren',46,-18],['karren',-66,38],['karren',30,62],['karren',-46,64]]){
 const g=art==='gespann',w=g?5:3,h=2,p=suche(cx,cy,w,h,9);if(!p)continue;const f=[];for(let y=0;y<h;y++)for(let x=0;x<w;x++)f.push([p[0]+x,p[1]+y]);const links=h2(p[0],p[1],3)<.5;
 stelle('karren',p[0]+(g?links?3.6:1.4:1.5),p[1]+1,links?Math.PI:0,f,{last:Math.floor(h2(p[0],p[1],5)*3),pferd:g?{x:p[0]+(links?1.25:3.75),y:p[1]+1,fx:links?-1:1,c:['#6a4326','#8a8078','#3a2a20'][KRAM.length%3]}:null});}
// ---- Laternen: am Rand von Plätzen und Straßen, mit Abstand ----
const LAT=[],lat=(x,y)=>{if(!frei(x,y)||zu.has(k2(x,y))||LAT.some(l=>Math.hypot(l[0]-x,l[1]-y)<9.5))return;let s=0,q=[0,0];for(const [a,b] of [[1,0],[-1,0],[0,1],[0,-1]])if(strasse(x+a,y+b)){s++;q[0]+=a;q[1]+=b;}
 LAT.push([x,y]);stelle('laterne',x+.5,y+.5,Math.atan2(-q[1],q[0]),[[x,y]],{});};
for(const [x,y] of [[-9,4],[7,4],[-1,-9],[-1,14],[-19,3],[15,22]])lat(X+x,Y+y);
for(let i=0;i<9000&&LAT.length<74;i++){const x=X-96+Math.floor(h2(i,1,4711)*192),y=Y-46+Math.floor(h2(i,2,4711)*126);if(strasse(x,y)||at(x,y)===K.PATH||at(x,y)===K.HERBS||at(x,y)===K.FIELD)continue;let n=0;for(const [a,b] of [[1,0],[-1,0],[0,1],[0,-1]])if(strasse(x+a,y+b))n++;if(n)lat(x,y);}
// ---- Vor den Häusern: Fässer, Kisten, Säcke, Holz, Bänke. Die Gasse davor bleibt mindestens zwei Felder breit ----
for(const b of HAUS){const y=b.y+b.h,n=b.w>=10?4:2;if(b.kind==='chapel')continue;for(let i=0;i<n;i++){if(h2(b.x+i,b.y,72)>.78)continue;const a=h2(b.x+i,b.y,73),k=a<.26?'faesser':a<.46?'kisten':a<.62?'holz':a<.78?'saecke':'bank',w=k==='bank'||k==='holz'?2:1,x=b.x+Math.floor(h2(b.x+i,b.y,74)*(b.w-w+1));let ok=1;const f=[];
  for(let q=0;q<w;q++){f.push([x+q,y]);for(let v=0;v<4;v++)if(!frei(x+q,y+v)||v===0&&zu.has(k2(x+q,y)))ok=0;}if(ok&&!(G.farm&&f.some(([p,q])=>at(p,q)===K.FIELD||at(p,q)===K.HERBS)))stelle(k,x+w/2,y+.42,0,f,{});}}
// ---- Wäscheleinen quer über die Gasse: von einer Hausfront zur Rückwand gegenüber. Sie hängen hoch, darunter kann man gehen ----
const TUCH=[[.86,.84,.78],[.78,.76,.70],[.52,.60,.70],[.70,.46,.40],[.80,.72,.52],[.58,.62,.48]];G.LEINEN=[];
for(const b of HAUS){if(!(b.hoch>=2)||h2(b.x,b.y,91)>.42)continue;const x=b.x+.8+h2(b.x,b.y,92)*(b.w-1.6),y0=b.y+b.h;let L=0;while(L<9&&at(Math.floor(x),y0+L)!==K.HOUSE)L++;if(L<3||L>8)continue;const g=HAUS.find(c=>Math.floor(x)>=c.x&&Math.floor(x)<c.x+c.w&&c.y===y0+L);if(!g||!(g.hoch>=2)||G.LEINEN.some(l=>Math.hypot(l.x-x,l.y-y0)<7))continue;
 const st=[];let z=.45;for(let i=0;z<L-.7;i++){const w=.42+h2(b.x+i,b.y,93)*.45;if(z+w>L-.35)break;st.push({z,w,h:.5+h2(b.x+i,b.y,94)*.55,c:TUCH[Math.floor(h2(b.x+i,b.y,95)*TUCH.length)]});z+=w+.10+h2(b.x+i,b.y,96)*.25;}G.LEINEN.push({x,y:y0,L,h:2.95+h2(b.x,b.y,97)*.35,st});}
// ---- Roffelheim und seine Vordörfer: dasselbe in kleinerer Zahl, Laternen an Plätzen und Wegen, Karren am Markt und an den Toren ----
const WALD=G.WO?G.TOWNS.filter(t=>G.WO[t.id]):[];
for(const t of WALD){const weg=(x,y)=>{const a=G.waldArt(x,y);return a===1||a===2;},sand=t.id==='sand',R=sand?84:t.r>60?112:40,fell=t.id==='fell',H=G.BUILD.filter(b=>(b.fell||b.oase)&&b.w&&b.kind!=='stall'&&b.kind!=='keep'&&Math.hypot(b.x-t.x,b.y-t.y)<t.r+8);
 for(const [dx,dy] of fell?[[-18,10],[-32,-4],[-10,-10],[-98,30],[-26,-44],[46,-44],[-62,8],[88,10]]:sand?[[-60,-8],[-38,-14],[-52,8],[-40,30],[30,42],[52,30],[40,-18],[-20,-30]]:[[-8,4]]){const p=suche(t.x-X+dx,t.y-Y+dy,3,2,7);if(!p)continue;const f=[];for(let y=0;y<2;y++)for(let x=0;x<3;x++)f.push([p[0]+x,p[1]+y]);stelle('karren',p[0]+1.5,p[1]+1,h2(p[0],p[1],3)<.5?Math.PI:0,f,{last:Math.floor(h2(p[0],p[1],5)*3),pferd:null});}
 const L=[];for(let i=0;i<5000&&L.length<(fell?44:sand?34:7);i++){const x=t.x-R+Math.floor(h2(i,1,t.x)*R*2),y=t.y-R+Math.floor(h2(i,2,t.y)*R*2);if(weg(x,y)||!frei(x,y)||zu.has(k2(x,y))||at(x,y)===K.FIELD||at(x,y)===K.PATH||L.some(l=>Math.hypot(l[0]-x,l[1]-y)<11))continue;
  let q=[0,0],n=0;for(const [a,b] of [[1,0],[-1,0],[0,1],[0,-1]])if(weg(x+a,y+b)){n++;q[0]+=a;q[1]+=b;}if(n&&(q[0]||q[1])){L.push([x,y]);stelle('laterne',x+.5,y+.5,Math.atan2(-q[1],q[0]),[[x,y]],{});}}
 for(const b of H){const y=b.y+b.h;for(let i=0;i<(b.w>=9?3:2);i++){if(h2(b.x+i,b.y,72)>.62)continue;const a=h2(b.x+i,b.y,73),k=sand?a<.3?'faesser':a<.55?'kisten':a<.85?'saecke':'bank':a<.24?'faesser':a<.40?'kisten':a<.72?'holz':a<.84?'saecke':'bank',w=k==='bank'||k==='holz'?2:1,x=b.x+Math.floor(h2(b.x+i,b.y,74)*(b.w-w+1)),f=[];let ok=1;
   for(let q=0;q<w;q++){f.push([x+q,y]);for(let v=0;v<3;v++)if(!frei(x+q,y+v)||v===0&&zu.has(k2(x+q,y)))ok=0;}if(ok)stelle(k,x+w/2,y+.42,0,f,{});}}}
// ---- Erreichbarkeit: Schließt etwas eine Haustür oder ein Tor ab, kommt es weg ----
const pruefe=(X0,Y0,sx,sy,RR)=>{const erreicht=()=>{const s=new Set(),Q=[[sx,sy]];s.add(k2(sx,sy));while(Q.length){const [x,y]=Q.pop();for(const [a,b] of [[1,0],[-1,0],[0,1],[0,-1]]){const u=x+a,v=y+b,k=k2(u,v);if(s.has(k)||Math.abs(u-X0)>RR||Math.abs(v-Y0)>RR||!frei(u,v))continue;s.add(k);Q.push([u,v]);}}return s;};
const hatte=(()=>{const v=new Set(voll);voll.clear();const s=erreicht();for(const k of v)voll.add(k);return s;})();
for(let r=0;r<6;r++){const s=erreicht(),insel=[...hatte].filter(k=>!s.has(k)&&!voll.has(k));if(!insel.length)break;for(const k of insel){const x=k%4000,y=Math.floor(k/4000);for(let i=KRAM.length-1;i>=0;i--)if(KRAM[i].felder.some(([a,b])=>Math.abs(a-x)+Math.abs(b-y)===1)){for(const [a,b] of KRAM[i].felder)voll.delete(k2(a,b));KRAM.splice(i,1);}}}};
pruefe(X,Y,X-2,Y+4,112);for(const t of WALD){let p=null;for(let r=0;r<12&&!p;r++)for(let a=0;a<8&&!p;a++){const x=t.x+Math.round(Math.cos(a*.785)*r),y=t.y+Math.round(Math.sin(a*.785)*r);if(frei(x,y)&&G.waldArt(x,y)>0)p=[x,y];}if(p)pruefe(t.x,t.y,p[0],p[1],t.r+10);}
G.KRAM=KRAM;
// Wo der Spieler eigene Deko aufgestellt oder ein Beet angelegt hat, bleibt sie, und das Stück von hier fehlt
const sperre=()=>{const P=G.P,L=P&&P.vdeco&&P.vdeco.city||[],S=new Set();for(const it of L)if(G.FDECO[it.i])for(const [a,b] of G.decoFoot(it.i,it.x,it.y))S.add(k2(a,b));if(G.farm)for(const f of G.farm.values())S.add(k2(f.tx,f.ty));for(const e of KRAM){e.weg=e.felder.some(([a,b])=>S.has(k2(a,b)));if(!e.weg)for(const [a,b] of e.felder)G.VDS[b*W+a]=1;}};
const mr=G.markRunes;G.markRunes=()=>{mr();sperre();};sperre();
// Alte Spielstände: Steht der Held in einem Karren, rückt er auf das nächste freie Feld
{const a=G.load;G.load=function(...q){const r=a.apply(this,q),P=G.P;if(r&&P&&!G.room){const x=Math.floor(P.x/T),y=Math.floor(P.y/T);if(voll.has(k2(x,y))){let b=null,bd=99;for(let j=-6;j<=6;j++)for(let i=-6;i<=6;i++){const d=Math.hypot(i,j);if(d<bd&&G.walkTile(x+i,y+j)){bd=d;b=[x+i,y+j];}}if(b){P.x=(b[0]+.5)*T;P.y=(b[1]+.5)*T;}}}return r;};}
// ---- Hunde: streunen um ihren Platz, setzen sich, kommen neugierig näher ----
const HUNDE=G.HUNDE=[[-12,6,'#6e5a48'],[-56,-20,'#4a4038'],[-54,60,'#94866e'],[24,66,'#564a40'],[66,-18,'#b4aa98'],[-30,20,'#7c6a58']].map(([x,y,c],i)=>{let p=[X+x,Y+y];for(let r=0;r<6&&!G.walkTile(p[0],p[1]);r++)p=[X+x+r,Y+y+r];return{x:(p[0]+.5)*T,y:(p[1]+.5)*T,hx:p[0],hy:p[1],c,i,fx:1,fy:0,wt:i,anim:i*2,moving:false,sit:0,r:12};});
function hund(d,dt){const P=G.P,dn=Math.hypot(P.x-d.x,P.y-d.y);d.anim+=dt;if(dn>T*45){d.moving=false;return;}
 if(d.path&&d.path.length){const [a,b]=d.path[0],gx=(a+.5)*T,gy=(b+.5)*T,dx=gx-d.x,dy=gy-d.y,l=Math.hypot(dx,dy),s=(d.eil?92:56)*dt;if(dn<26&&dx*(P.x-d.x)+dy*(P.y-d.y)>0){d.path=null;d.moving=false;d.wt=1.5;return;}if(l<=s){d.x=gx;d.y=gy;d.path.shift();}else{d.x+=dx/l*s;d.y+=dy/l*s;d.fx+=(dx/l-d.fx)*Math.min(1,dt*9);d.fy+=(dy/l-d.fy)*Math.min(1,dt*9);}d.moving=true;return;}
 d.moving=false;if(dn<90){const l=dn||1;d.fx+=((P.x-d.x)/l-d.fx)*Math.min(1,dt*5);d.fy+=((P.y-d.y)/l-d.fy)*Math.min(1,dt*5);}
 d.wt-=dt;if(d.wt>0)return;d.wt=2+Math.random()*7;d.eil=Math.random()<.3;const nacht=G.dayInfo().night;if(nacht&&Math.random()<.8)return;
 const zuP=dn<T*7&&Math.random()<.35,a=zuP?Math.floor(P.x/T)+1:d.hx+Math.floor(Math.random()*17)-8,b=zuP?Math.floor(P.y/T)+1:d.hy+Math.floor(Math.random()*13)-6;if(G.walkTile(a,b))d.path=G.ablauf.npcPath(d,a,b);}
const u0=G.update;G.update=function(dt){u0(dt);if(G.P&&!G.room)for(const d of HUNDE)hund(d,dt);};
})();
