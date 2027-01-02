// Aschenkrone · physik.js: Schwung, Zusammenstöße, umfallende Gegner und Bäume, steckende Pfeile, springende Beute.
// Rechnet nur Bewegung und Darstellung. Schaden, Trefferflächen, Reichweiten und Beute bleiben unberührt.
// Spiellogik ruft über G.ph…-Haken aus core.js herein, r2d.js und r3d.js lesen nur ab.
(function(){
'use strict';
const G=window.G,TILE=G.TILE,T=G.T,PI=Math.PI;
const rnd=(a,b)=>a+Math.random()*(b-a),cl=(v,a,b)=>v<a?a:v>b?b:v,low=()=>G.settings.quality==='low';
const wink=d=>Math.atan2(Math.sin(d),Math.cos(d));
const staub=(x,y,n,v,c)=>{for(let i=0;i<n;i++){const a=i/n*6.283+rnd(-.3,.3);G.parts.push({x,y,z:2,vx:Math.cos(a)*v*rnd(.6,1.2),vy:Math.sin(a)*v*.7*rnd(.6,1.2),life:rnd(.4,.65),k:'dust',c:c||'#a89a84'});}};
const bodenfarbe=(x,y)=>{if(G.room)return '#a09484';const b=G.biome(Math.floor(x/TILE),Math.floor(y/TILE));return b==='winter'||b==='peaks'?'#e8eef4':b==='desert'?'#d8c49a':b==='ash'?'#5a504a':'#a08e6c';};

// ---------- Schwung beim Laufen ----------
// Die Figur braucht einen Augenblick zum Anlaufen, Wenden und Stehenbleiben. In der Luft lässt sich schwächer lenken.
const V={x:0,y:0},K={vor:0,quer:0,duck:0,duckV:0,ruck:0};
G.phLauf=(mx,my,dt)=>{const P=G.P,l=Math.hypot(mx,my);if(l>1){mx/=l;my/=l;}G._gleit=false;
 if(P.dead||P.climb||P.rootT>0||G.noclip){V.x=mx;V.y=my;return V;}
 if(P.dodgeT>0){V.x=P.ddx;V.y=P.ddy;return V;}
 const steht=l<=.15,tau=P.z>0?.15:steht?.055:.065,k=1-Math.exp(-dt/tau),ox=V.x,oy=V.y;
 V.x+=((steht?0:mx)-V.x)*k;V.y+=((steht?0:my)-V.y)*k;
 if(steht&&Math.hypot(V.x,V.y)<.17)V.x=V.y=0;G._gleit=steht&&(V.x||V.y)?true:false;
 // Körperneigung aus der Beschleunigung, in Blickrichtung zerlegt
 const ax=(V.x-ox)/Math.max(dt,.004),ay=(V.y-oy)/Math.max(dt,.004),f=P.fx*ax+P.fy*ay,q=P.fy*ax-P.fx*ay,g=1-Math.exp(-dt*8);
 // Nur ein Hauch: in Kurven höchstens gut 2 Grad, sonst sieht Laufen im Kreis nach Umfallen aus
 K.vor+=(cl(f*.01,-.07,.07)+(P.sprint?.05:0)-K.vor)*g;K.quer+=(cl(q*.006,-.04,.04)-K.quer)*g;return V;};
// Ausweichrolle: schneller Antritt, dann auslaufend. Im Mittel 1, die Strecke bleibt also gleich
G.phRolle=t=>.45+1.1*cl(t/G.ROLLE.dauer,0,1);
// Bild der Rolle: {w Überschlag 0 bis 2 Pi, k wie eng zusammengerollt 0 bis 1}, sonst null. Zu Pferd gibt es keinen Überschlag
const weich=(a,b,v)=>{v=cl((v-a)/(b-a),0,1);return v*v*(3-2*v);};
G.phRoll=()=>{const P=G.P;if(!(P.dodgeT>0)||P.dead||P.riding)return null;const u=1-P.dodgeT/G.ROLLE.dauer;return{w:2*PI*weich(-.12,1.06,u),k:weich(0,.26,u)*(1-weich(.72,1,u)),u};};
// Staub beim Abrollen und ein kleines Einfedern, wenn die Figur wieder steht
let rollt=false;G.phRollStaub=true;
function rolle(){const P=G.P,r=G.phRoll();if(r){if(!rollt){rollt=true;staub(P.x,P.y+6,5,45,bodenfarbe(P.x,P.y));}if(r.u>.2&&r.u<.8&&Math.random()<.35)G.parts.push({x:P.x+rnd(-6,6),y:P.y+7,z:2,vx:-P.ddx*rnd(10,40),vy:-P.ddy*rnd(10,40),life:rnd(.3,.5),k:'dust',c:bodenfarbe(P.x,P.y)});}
 else if(rollt){rollt=false;if(!P.dead&&!P.riding){K.duckV+=1.5;staub(P.x+P.ddx*8,P.y+6+P.ddy*8,5,38,bodenfarbe(P.x,P.y));if(G.sfx)G.sfx('step',{surf:'soft'});}}}

// ---------- Höhe der Figur: Sprung, Aufsetzen auf Felsen, Herunterfallen von Kanten ----------
// Angaben in Kacheln. P.z aus core.js entscheidet weiter allein, was übersprungen werden kann
let H=0,Hv=0,Hb=0,luft=false;
const stufe=P=>{if(G.balk)return G.balkH();if(P.climb||P.riding)return 0;const x=Math.floor(P.x/TILE),y=Math.floor(P.y/TILE),t=G.tileAt(x,y);return t===T.LEDGE?.72:t===T.ROCK&&G.lowRock(x,y)?.4:0;};
function hoehe(dt){const P=G.P,s=stufe(P);
 if(P.z>0){if(!luft){luft=true;Hb=H;}const h=Math.max(s,Hb+P.z/TILE*.9);Hv=(h-H)/Math.max(dt,.004);H=h;return;}
 luft=false;if(H>s+.001){Hv=Math.min(Hv,0)-27*dt;H+=Hv*dt;if(H<=s){H=s;land(-Hv);}}
 else{if(Hv<-1&&H>=s-.001)land(-Hv);H=s;Hv=0;}}
function land(v){const P=G.P;Hv=0;if(v<1.5||P.dead)return;K.duckV+=Math.min(3.4,v*.42);staub(P.x,P.y+6,v>6?8:5,30+v*5,bodenfarbe(P.x,P.y));if(v>9)G.addShake(.08);}
G.phHoch=()=>H;G.phSetz=()=>{H=stufe(G.P);Hv=0;luft=false;};// nach einer Treppe: sofort auf der neuen Höhe

// ---------- Haltung der Figur (3D): {vor,quer,duck} in Bogenmaß bzw. Anteil ----------
G.phHalt=()=>{const P=G.P;if(P.riding||P.climb)return null;const o={vor:K.vor-K.ruck*.24,quer:K.quer,duck:cl(K.duck,-.06,.22)};return Math.abs(o.vor)+Math.abs(o.quer)+Math.abs(o.duck)<.004?null:o;};
let tot=null;
G.phTot=()=>tot&&G.P.dead?tot.f:null;

// ---------- Gegner: Zusammenstöße untereinander und mit der Figur ----------
const fest=m=>m.boss||!(m.t&&m.t.spd)||m.st||m.sg,ruht=m=>m.dead||m.under||m.hid||m.t&&m.t.worm;
const schieb=(m,x,y)=>{const nx=m.x+x,ny=m.y+y,ok=(a,b)=>G.canMove(a,b,m.cr)&&(m.room||m.sahWave||!G.monBlocked(a,b));if(ok(nx,m.y))m.x=nx;if(ok(m.x,ny))m.y=ny;};
const nah=[];
function draengeln(dt){const P=G.P;nah.length=0;for(const m of G.mons)if(!ruht(m)&&Math.abs(m.x-P.x)<620&&Math.abs(m.y-P.y)<620&&nah.push(m)>=40)break;
 const k=Math.min(1,dt*9);
 for(let i=0;i<nah.length;i++){const a=nah[i],fa=fest(a);
  for(let j=i+1;j<nah.length;j++){const b=nah[j],fb=fest(b);if(fa&&fb)continue;const r=(a.r+b.r)*.85;let dx=b.x-a.x,dy=b.y-a.y;if(Math.abs(dx)>=r||Math.abs(dy)>=r)continue;let d=Math.hypot(dx,dy);if(d>=r)continue;if(d<.01){dx=.7;dy=(i&1)?.7:-.7;d=1;}
   const u=(r-Math.min(d,r))*k/d,A=a.r*a.r,B=b.r*b.r,w=fa?0:fb?1:B/(A+B);if(w)schieb(a,-dx*u*w,-dy*u*w);if(w<1)schieb(b,dx*u*(1-w),dy*u*(1-w));
   // Weggeschleuderte geben einen Teil ihres Schwungs weiter
   const s=((a.kx||0)*dx+(a.ky||0)*dy)/d;if(s>70&&!fb){b.kx=(b.kx||0)+dx/d*s*.4;b.ky=(b.ky||0)+dy/d*s*.4;a.kx*=.6;a.ky*=.6;}}
  if(P.dead||P.dodgeT>0||P.z>0||P.riding)continue;const r=a.r*.8+7,dx=a.x-P.x,dy=a.y-P.y,d=Math.hypot(dx,dy);if(d>=r||d<.01)continue;const u=(r-d)*k/d;
  if(!fa)schieb(a,dx*u,dy*u);else if(!a.st&&!a.sg){if(G.canMoveP(P.x-dx*u,P.y,10))P.x-=dx*u;if(G.canMoveP(P.x,P.y-dy*u,10))P.y-=dy*u;}}}
// Gegen eine Wand geschleudert: abprallen
G.phPrall=(m,quer)=>{const v=quer?m.ky:m.kx;if(Math.abs(v)<60)return;if(quer)m.ky=-v*.35;else m.kx=-v*.35;if(Math.abs(v)>110){staub(m.x,m.y,4,40,bodenfarbe(m.x,m.y));m.squash=Math.max(m.squash||0,.12);}};
// Betäubte Gegner werden vom Schlag sofort weggestoßen, nicht erst nach der Betäubung
G.phStoss=(m,dt)=>{if(!m.kx&&!m.ky)return;if(!m.boss)schieb(m,m.kx*dt,m.ky*dt);const f=Math.pow(.002,dt);m.kx*=f;m.ky*=f;if(m.squash>0)m.squash=Math.max(0,m.squash-dt);};
// Weiches Umdrehen, nur Darstellung
const blick=(m,dt)=>{if(m._blk==null||!m.fx&&!m.fy)m._blk=Math.atan2(m.fy||0,m.fx||1);const z=Math.atan2(m.fy,m.fx),d=wink(z-m._blk);m._blk+=d*(1-Math.exp(-dt*(m.boss?11:15)));m.bx=Math.cos(m._blk);m.by=Math.sin(m._blk);};

// ---------- Besiegte Gegner ----------
// Ablauf: umfallen, kurz liegen, Wölkchen, dann erst fällt die Beute. Sie wartet so lange in c.beute
G.leichen=[];G.puffs=[];let neu=null;
const ART=m=>{const s=m.shape;if(m.t&&m.t.worm||s==='worm'||s==='ghost'||m.type==='muecken'||m.hid||m.under)return null;return s==='blob'||s==='leech'?'zerfliess':s==='hum'||/^(treant|mushroom|vine|imp|werewolf|penguin|golem)$/.test(s)?'steif':'seite';};
const kill0=G.v57Kill;G.v57Kill=m=>{neu=null;if(kill0)kill0(m);try{sturz(m);}catch(e){console.error('Physik',e);}};
function sturz(m){const art=ART(m),P=G.P;for(const s of G.stecken)if(s.m===m)s.t=0;if(!art||Math.hypot(m.x-P.x,m.y-P.y)>TILE*22)return;
 let kx=m.kx||0,ky=m.ky||0,v=Math.hypot(kx,ky);const frisch=v>30;if(!frisch){const a=Math.random()*6.283;kx=Math.cos(a);ky=Math.sin(a);v=1;}
 const schwer=cl(13/m.r,.35,1.3),ux=kx/v,uy=ky/v;if(m.bx==null)blick(m,1);const bx=m.bx,by=m.by;
 // Richtung im Körper: x = seitlich, z = nach vorn. Zweibeiner fallen mit dem Schlag, Vierbeiner auf die Flanke
 let lx=ux*by-uy*bx,lz=ux*bx+uy*by;if(art==='seite'){lx=lx<0?-1:1;lz=0;}
 const c=Object.assign({},m,{dead:false,leiche:1,hitT:0,squash:0,wind:0,swing:0,act:null,arm:null,st:null,sg:null,burn:null,mvg:0,moving:false,frozenT:0,stunT:0,invT:0,zielt:0,jump:0,anim:m.anim||0,room:G.room||null,uhr:G.time,
  todX:m.x,todY:m.y,kx:frisch?ux*Math.min(v,330)*.6*schwer:0,ky:frisch?uy*Math.min(v,330)*.6*schwer:0,z:0,vz:frisch?80*schwer:0,ps:{p:0,r:0,w:0,y:0,z:0,s:0,f:0,phi:Math.atan2(lx,lz),dick:0,ab:0,art},art,w:.05,wv:frisch?2.2*Math.min(1,schwer):.8,tot:0,dreh:frisch?rnd(-1,1)*schwer:0,dauer:m.boss?2.7:1.5,dir2:Math.abs(ux)>.2?Math.sign(ux):(m.fx<0?1:-1)});
 // Startwerte für die Körperphysik (puppe.js): Schlag, eigener Lauf und die Haltung im letzten Augenblick
 {const l=m.moving||m.mvg>.3?(m.spd||m.t&&m.t.spd||60)*.4:0,h=(m.shape==='hum'?.3:.38)*Math.min(v,420)*Math.min(1,schwer),S=frisch?h:0,q=Math.min(1,150/(S+l+1));c.stoss={x:ux*S*q,y:uy*S*q,lx:bx*l*q,ly:by*l*q};c.lauf={moving:m.moving,mvg:m.mvg,act:m.act,arm:m.arm,wind:m.wind,swing:m.swing};
 c.aufprall=()=>{staub(c.x,c.y+4,c.r>15?10:6,24+c.r*2.2,bodenfarbe(c.x,c.y));if(c.r>=16&&Math.hypot(c.x-G.P.x,c.y-G.P.y)<400)G.addShake(c.boss?.28:.1);};}
 // Wo der Körper am Ende liegt: Mitte (mx,my) und halbe Länge (lx,ly), gemessen ab den Füßen
 {const wx=lx*by+lz*bx,wy=lz*by-lx*bx,hu=m.shape==='hum',o=art==='zerfliess'?0:hu?TILE*.85*(m.scale||1):m.r*(art==='seite'?.6:.9),l=art==='zerfliess'?0:hu?o*.8:m.r*.9;c.mx=wx*o;c.my=wy*o;c.lx=(art==='seite'?bx:wx)*l;c.ly=(art==='seite'?by:wy)*l;}
 c.halb=art==='seite'?m.r/TILE*(m.fly?.45:.62):m.shape==='hum'?.13*(m.scale||1):m.r/TILE*.35;c.ps.dir=c.dir2;
 G.leichen.push(c);neu=c;let zuviel=G.leichen.length-(low()?4:12);for(const o of G.leichen){if(zuviel--<=0)break;o.tot=Math.max(o.tot,o.dauer);}}
// killMonster legt die Beute wie immer auf den Boden (ab Stelle n), hier wird sie bis zum Wölkchen zurückgehalten
G.phBeute=(m,n)=>{const c=neu;neu=null;if(c){c.beute=G.grounds.splice(n);return;}if(!m.under&&Math.hypot(m.x-G.P.x,m.y-G.P.y)<TILE*22)puff(m.x,m.y,m.r,m.boss,0,0);};
G.phWartet=id=>{let k=0;for(const c of G.leichen)for(const g of c.beute||[])if(g.it.id===id)k++;return k;};
const gibBeute=c=>{const frei=G.canMove(c.x+c.mx,c.y+c.my,8),x=c.x+(frei?c.mx:0),y=c.y+(frei?c.my:0);for(const g of c.beute||[]){g.x+=x-c.todX;g.y+=y-c.todY;g.sx=x;g.sy=y;g.t=0;G.grounds.push(g);}c.beute=null;};
function puff(x,y,r,boss,lx,ly,dx2,dy2){const n=boss?(low()?11:22):low()?5:9,R=boss?Math.max(34,r*1.15):Math.max(15,r),b=[];
 for(let i=0;i<n;i++){const a=i/n*6.283+rnd(-.3,.3),v=R*rnd(.35,1),u=(i%2?1:-1)*Math.random(),h=1-.6*Math.abs(u);b.push([lx*u,ly*u,rnd(.2,.8)*R*h,Math.cos(a)*v,Math.sin(a)*v*.8,rnd(.3,1.1)*R*h,R*rnd(.45,.85),rnd(.8,1),rnd(.86,1)]);}
 G.puffs.push({x,y,dx2:dx2||0,dy2:dy2||0,b,t:0,max:boss?1.25:.75});if(G.puffs.length>16)G.puffs.shift();if(G.sfx)G.sfx('puff',{x,y,gross:!!boss});}
// Formen eines Wölkchens für beide Ansichten: schießt auf, bläht sich und verweht
// (2D zeichnet die Gefallenen etwas anders hingelegt, dafür dx2, dy2)
G.puffFx=(p,zwei)=>{const a=[],X=p.x+(zwei?p.dx2:0),Y=p.y+(zwei?p.dy2:0),k=1-Math.exp(-p.t*7/p.max);for(const q of p.b){const u=p.t/(p.max*q[7]);if(u>=1)continue;const h=q[8]*.92;a.push(['b',X+q[0]+q[3]*k,Y+q[1]+q[4]*k,q[2]+q[5]*(k+u*.5),q[6]*(.55+.6*k),[h,h*.97,h*.92],Math.min(1,p.t/.05)*.85*(1-u)*(1-u*u)]);}return a;};
function puffTick(dt){if(!G.puffs.length)return;for(const p of G.puffs)p.t+=dt;G.puffs=G.puffs.filter(p=>p.t<p.max);}
function leichenTick(dt){if(!G.leichen.length)return;let weg=0;for(const c of G.leichen){c.tot+=dt;if(c.room!==(G.room||null)){gibBeute(c);weg=c.weg=1;continue;}
  if(c.puppe&&!c.gepufft){G.puppeTick(c.puppe,dt);if(c.tot>=c.dauer){c.mx=c.my=0;c.ps.w=0;c.lx=c.bx*c.r;c.ly=c.by*c.r;}}
  if(c.tot>=c.dauer&&!c.gepufft){c.gepufft=1;const w=c.ps.w,co=Math.cos(w),si=Math.sin(w),d=(a,b)=>{const x=c[a],y=c[b];c[a]=x*co+y*si;c[b]=y*co-x*si;};d('mx','my');d('lx','ly');
   puff(c.x+c.mx,c.y+c.my,c.r,c.boss,c.lx,c.ly,c.art==='zerfliess'?0:c.dir2*(c.shape==='hum'?c.r*1.3:c.r*.4)-c.mx,c.r*.8-c.my);}
  if(c.tot>=c.dauer+.12){gibBeute(c);weg=c.weg=1;continue;}
  if(c.puppe)continue;const q=c.ps;
  if(c.kx||c.ky){const nx=c.x+c.kx*dt,ny=c.y+c.ky*dt,r=Math.min(c.cr||8,9);if(G.canMove(nx,c.y,r))c.x=nx;else c.kx*=-.4;if(G.canMove(c.x,ny,r))c.y=ny;else c.ky*=-.4;const f=Math.exp(-dt*(c.z>0?1.2:6.5));c.kx*=f;c.ky*=f;if(Math.abs(c.kx)+Math.abs(c.ky)<4)c.kx=c.ky=0;}
  if(c.vz||c.z>0){c.vz-=620*dt;c.z+=c.vz*dt;if(c.z<=0){c.z=0;c.vz=c.vz<-70?-c.vz*.25:0;}}
  c.jump=c.z/TILE*.9/3;
  if(c.art==='zerfliess'){q.f=1-Math.exp(-c.tot*5);}
  else if(!c.liegt){ // umgekehrtes Pendel: kippt erst langsam, dann schnell
   const gr=c.shape==='hum'?1.7*(c.scale||1):Math.max(.5,c.r/TILE*2),end=PI/2*(c.art==='seite'?.97:.96);c.wv+=14/gr*Math.sin(Math.max(.08,c.w))*dt;c.w+=c.wv*dt;
   if(c.w>=end){c.w=end;const v=c.wv;if(!c.auf){c.auf=1;staub(c.x+c.dir2*c.r*.6,c.y+4,c.r>15?10:6,24+c.r*2.2,bodenfarbe(c.x,c.y));if(c.r>=16&&Math.hypot(c.x-G.P.x,c.y-G.P.y)<400)G.addShake(c.boss?.28:.1);}
    c.wv=-v*.2;if(v<1.1){c.wv=0;c.liegt=1;}}
   q.w+=c.dreh*dt;q.f=c.w;}
  q.dick=c.halb*Math.sin(Math.min(q.f,PI/2));
 }
 if(weg)G.leichen=G.leichen.filter(c=>!c.weg);}

// ---------- Pfeile: Flugbogen und Steckenbleiben ----------
// Der Bogen ist nur zu sehen, getroffen wird wie bisher in der Ebene. Am Ende der Reichweite liegt der Pfeil am Boden
G.stecken=[];const PF=[.75,0];
G.phFlug=p=>{if(p.hoL==null)p.hoL=Math.max(.05,p.life+(p.age||0));const T0=p.hoL,f=cl(1-p.life/T0,0,1),a=.55*Math.min(1,T0/.7),h=.75+a*f-(.75+a)*f*f,s=(a-2*(.75+a)*f)/(T0*Math.hypot(p.vx,p.vy)/TILE);PF[0]=h;PF[1]=Math.atan(s);return PF;};
const holz=t=>t===T.WATER||t===T.LAVA;
G.phPfeil=p=>{if(p.kind!=='arrow'&&p.kind!=='bolt')return false;const fl=G.phFlug(p),l=Math.hypot(p.vx,p.vy)||1,ux=p.vx/l,uy=p.vy/l,m=p.hits&&p.life===0?p.hits[p.hits.length-1]:null,s={x:p.x,y:p.y,h:Math.max(.05,fl[0]),a:Math.atan2(p.vy,p.vx),n:fl[1],kind:p.kind,c:p.own?p.c:null,t:7,zit:.35,room:G.room||null,m:null};
 const tx=Math.floor(p.x/TILE),ty=Math.floor(p.y/TILE),t=G.tileAt(tx,ty);
 if(m&&Math.hypot(m.x-p.x,m.y-p.y)<m.r+30){if(m.dead||ruht(m)||m.shape==='ghost'||m.shape==='blob')return true;let n=0;for(const q of G.stecken)if(q.m===m&&++n>=4)q.t=0;blick(m,0);
  s.m=m;const w=m._blk;s.dw=s.a-w;s.h=cl(m.shape==='hum'?.95*(m.scale||1):m.r/TILE*1.1,.25,1.6);s.t=9;s.r=m.r*(m.shape==='hum'?.5:.6+.75*Math.abs(Math.cos(s.dw)));}
 else if(holz(t)&&!G.room){for(let i=0;i<6;i++)G.parts.push({x:p.x+rnd(-4,4),y:p.y,z:2,vx:rnd(-30,30),vy:rnd(-30,20),vz:rnd(50,110),g:1,life:.45,c:t===T.LAVA?'#ff8a2a':'#a8dcff'});return true;}
 else if((t===T.TREE||t===T.DEAD)&&!G.room){s.x=(tx+.5)*TILE-ux*7;s.y=(ty+.62)*TILE-uy*7;s.h=Math.max(.35,s.h);holzspan(s);}
 else if(G.isSolidT(t)){for(let i=0;i<6&&G.isSolidT(G.tileAt(Math.floor(s.x/TILE),Math.floor(s.y/TILE)));i++){s.x-=ux*4;s.y-=uy*4;}s.h=Math.max(.3,s.h);s.x-=ux*3;s.y-=uy*3;holzspan(s);}
 else{s.h=.13;s.n=-.5;s.boden=1;staub(s.x,s.y,3,18,bodenfarbe(s.x,s.y));}
 G.stecken.push(s);const max=low()?12:40;if(G.stecken.length>max)G.stecken.shift();return true;};
const holzspan=s=>{for(let i=0;i<4;i++)G.parts.push({x:s.x,y:s.y,z:s.h*TILE,vx:-Math.cos(s.a)*rnd(20,70)+rnd(-25,25),vy:-Math.sin(s.a)*rnd(20,70)+rnd(-25,25),vz:rnd(10,70),g:1,life:rnd(.25,.45),c:i%2?'#b89a6a':'#8a6a3a'});};
const hit0=G.prHit;G.prHit=p=>{const P=G.P,traf=p.kind==='arrow'&&Math.hypot(p.x-P.x,p.y-P.y)<(p.r||5)+13;if(hit0)hit0(p);if(p.kind==='arrow'&&!traf)G.phPfeil(p);};
// Lage eines steckenden Pfeils: [x,y,höhe,richtung,neigung]
const ST=[0,0,0,0,0];
G.phSteckt=s=>{const z=s.zit>0?Math.sin(s.zit*70)*s.zit*.22:0;if(s.m){const m=s.m,a=(m._blk==null?0:m._blk)+s.dw;ST[0]=m.x-Math.cos(a)*s.r;ST[1]=m.y-Math.sin(a)*s.r;ST[2]=s.h+(m.jump||0)*3;ST[3]=a+z;ST[4]=-.12;}else{ST[0]=s.x;ST[1]=s.y;ST[2]=s.h-(s.t<.6?(.6-s.t)*.25:0);ST[3]=s.a+z*.5;ST[4]=s.n+z;}return ST;};
function steckTick(dt){if(!G.stecken.length)return;let weg=0;for(const s of G.stecken){s.t-=dt;if(s.zit>0)s.zit-=dt;if(s.t<=0||s.room!==(G.room||null)||s.m&&(s.m.dead||s.m.under||s.m.hid)){s.t=0;weg=1;}}if(weg)G.stecken=G.stecken.filter(s=>s.t>0);}

// ---------- Beute springt aus dem Gegner und hüpft aus ----------
const HU=[0,0,0];
G.phHupf=g=>{const t=g.t,k=cl(t/.5,0,1),f=1-(1-k)*(1-k);HU[0]=g.sx==null?g.x:g.sx+(g.x-g.sx)*f;HU[1]=g.sy==null?g.y:g.sy+(g.y-g.sy)*f;const b=(a,d,h)=>{const u=(t-a)/d;return u>0&&u<1?4*h*u*(1-u):0;};HU[2]=b(-.06,.46,.75)+b(.40,.26,.2)+b(.66,.15,.06);return HU;};

// ---------- Gefällte Bäume ----------
G.baeume=[];
G.phBaum=(tx,ty,kind)=>{const P=G.P,X=(tx+.5)*TILE,Y=(ty+.62)*TILE;let dx=X-P.x,dy=Y-P.y;const d=Math.hypot(dx,dy)||1;let a=Math.atan2(dy/d,dx/d)+rnd(-.35,.35);
 // bevorzugt dorthin, wo Platz ist und kein Haus steht
 const frei=w=>{let n=0;for(let i=1;i<=3;i++){const t=G.tileAt(Math.floor((X+Math.cos(w)*TILE*i)/TILE),Math.floor((Y+Math.sin(w)*TILE*i)/TILE));if(!G.isSolidT(t)||t===T.WATER)n++;}return n;};
 let best=a,bn=-1;for(const o of [0,.45,-.45,.9,-.9,1.3,-1.3]){const n=frei(a+o)-Math.abs(o)*.3;if(n>bn+.01){bn=n;best=a+o;}}a=best;
 const gr=kind==='giant'?1.6:1;
 G.baeume.push({tx,ty,kind,x:X,y:Y,dx:Math.cos(a),dy:Math.sin(a),w:.03,wv:.12,t:0,gr,room:null,ab:0,L:2.5*gr});if(G.baeume.length>6)G.baeume.shift();
 G.sfx&&G.sfx('hit',{hard:true,heavy:true});for(let i=0;i<8;i++)G.parts.push({x:X,y:Y,z:12,vx:rnd(-80,80),vy:rnd(-60,60),vz:rnd(30,120),g:1,life:rnd(.4,.7),c:i%2?'#c8a06a':'#8a6a3a'});};
const LAUB={cherry:['#f0a8c0','#f8d0dc'],maple:['#c8501e','#e08a2a'],pine:['#2f5a34','#3f6f40'],spruce:['#2a5038','#3a6448'],dark:['#24402a','#30523a'],dry:['#6a5238','#54422e']};
function baumTick(dt){if(!G.baeume.length)return;let weg=0;for(const b of G.baeume){b.t+=dt;
  if(!b.liegt){b.wv+=4.6/b.gr*Math.sin(b.w)*dt+(b.t<.5?.25*dt:0);b.w+=b.wv*dt;const c=LAUB[b.kind]||['#4f8a34','#79a848'];
   if(b.w>.25&&Math.random()<dt*22){const h=rnd(1.2,2.6)*b.gr;G.parts.push({x:b.x+b.dx*Math.sin(b.w)*h*TILE+rnd(-14,14),y:b.y+b.dy*Math.sin(b.w)*h*TILE+rnd(-14,14),z:Math.cos(b.w)*h*TILE,vx:rnd(-30,30),vy:rnd(-30,30),vz:-20,life:.9,c:c[Math.random()*2|0]});}
   if(b.w>=1.42){const v=b.wv;b.w=1.42;b.wv=-v*.16;if(!b.auf){b.auf=1;b.t=0;const P=G.P,d=Math.hypot(b.x-P.x,b.y-P.y);if(d<TILE*14){G.addShake(.32*b.gr);G.sfx&&G.sfx('boom',{x:b.x,y:b.y});}
     for(let i=1;i<=5;i++){const h=i/5*b.L*TILE;staub(b.x+b.dx*h,b.y+b.dy*h,4,45,bodenfarbe(b.x,b.y));}
     for(let i=0;i<22;i++){const h=rnd(1.1,2.9)*b.gr*TILE;G.parts.push({x:b.x+b.dx*h+rnd(-22,22),y:b.y+b.dy*h+rnd(-22,22),z:rnd(6,24),vx:rnd(-90,90),vy:rnd(-90,90),vz:rnd(40,150),g:1,life:rnd(.6,1.2),c:c[i%2]});}}
    if(v<.35)b.liegt=1;}}
  if(b.auf&&b.t>2.6){b.ab=cl((b.t-2.6)/1.4,0,1);if(b.ab>=1)weg=b.weg=1;}}
 if(weg)G.baeume=G.baeume.filter(b=>!b.weg);}
// Beim Zeichnen des fallenden Baums ist das Feld schon leer: Baumart merken
const kind0=G.treeKind;G.treeKind=(tx,ty)=>{if(G.baeume.length)for(const b of G.baeume)if(b.tx===tx&&b.ty===ty)return b.kind;return kind0(tx,ty);};

// ---------- Takt ----------
const upd0=G.update;G.update=function(dt){upd0(dt);const P=G.P;if(!P)return;
 try{rolle();hoehe(dt);
  if(P.hurtT>.2&&!K.h){K.h=1;K.ruck=1;}if(!(P.hurtT>0))K.h=0;K.ruck*=Math.exp(-dt*9);
  K.duckV+=(-K.duck*210-K.duckV*19)*dt;K.duck+=K.duckV*dt;
  if(P.dead){if(!tot)tot={w:.06,v:1,f:0};if(tot.w<1.5){tot.v+=9*Math.sin(tot.w)*dt;tot.w=Math.min(1.5,tot.w+tot.v*dt);if(tot.w>=1.5)staub(P.x,P.y,7,45,bodenfarbe(P.x,P.y));}tot.f=tot.w;}else tot=null;
  for(const m of G.mons){if(m.dead||Math.abs(m.x-P.x)+Math.abs(m.y-P.y)>1100)continue;blick(m,dt);if(m.sg&&(m.kx||m.ky)){const f=Math.pow(.002,dt);m.kx*=f;m.ky*=f;}}
  draengeln(dt);leichenTick(dt);puffTick(dt);steckTick(dt);baumTick(dt);}catch(e){if(!G._phErr){G._phErr=1;console.error('Physik',e);}}};
})();
