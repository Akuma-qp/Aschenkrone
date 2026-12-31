// Aschenkrone – Angriffe: weiche Bewegungen für alle Gegner und eigene Fähigkeiten für Bosse.
// Lädt nach core.js. Hängt sich über G.v58Pre (pro Gegner) und G.v58Frame (pro Bild) ein.
//
// 1) BEWEGUNG: Für jeden Gegner wird eine Körperhaltung m.ps berechnet (vor, hoch, neigen, kippen, drehen, stauchen).
//    Beide Renderer legen sie als Ganzes auf die Figur. Sie hängt damit nicht an einem bestimmten Modell und gilt auch für neue.
//    Humanoide bekommen zusätzlich m.arm = {w: Ausholen 0..1, s: Schlag (Restzeit), e: Ausklang 1..0} und m.sdir (1/-1 seitlich, 0 von oben).
// 2) FLÄCHEN: G.haz enthält Angriffsflächen (Fächer, Ring, Linie, Schachbrett, Kreis), die erst warnen und dann treffen
//    oder eine Zeit lang gefährlich bleiben. G.hazFx(h) liefert die Effekte dazu, für 2D und 3D gleich.
// 3) FÄHIGKEITEN: SIG = eigene Angriffe einzelner Bosse, SETS = welcher Boss welche benutzt.
(function(){
const TILE=G.TILE,TAU=Math.PI*2,BX=G.BX,rnd=G.rnd,clamp=(v,a,b)=>v<a?a:v>b?b:v;
const sfx=(n,o)=>{if(G.sfx)G.sfx(n,o);};
const eOut=u=>1-(1-u)*(1-u),eIn=u=>u*u,eIO=u=>u*u*(3-2*u);
const angD=(a,b)=>{let d=(a-b)%TAU;if(d>Math.PI)d-=TAU;else if(d<-Math.PI)d+=TAU;return d;};

// ===================== 1) Bewegung =====================
// Je Bewegung: [ausholen, zuschlagen]. z = nach vorn, y = hoch (in Körpergrößen), p = nach vorn neigen, r = zur Seite kippen, w = drehen, s = stauchen
const MOVES={
 bite:  [{z:-.28,p:-.12,s:.12},{z:.8,y:.06,p:.2,s:-.08}],
 clawL: [{z:-.15,p:-.12,r:-.2,w:-.5},{z:.5,p:.18,r:.18,w:.55}],
 clawR: [{z:-.15,p:-.12,r:.2,w:.5},{z:.5,p:.18,r:-.18,w:-.55}],
 rear:  [{z:-.1,y:.08,p:-.5},{z:.4,p:.3,s:.14}],
 gore:  [{z:-.2,p:.14,s:.1},{z:.45,y:.04,p:-.26,s:-.05}],
 hop:   [{z:-.1,s:.32},{z:.7,y:.45,s:-.22}],
 swoop: [{z:-.4,y:.5,p:-.3},{z:.95,y:-.15,p:.45}],
 slashL:[{z:-.12,p:-.08,w:-.45},{z:.35,p:.16,w:.4}],
 slashR:[{z:-.12,p:-.08,w:.45},{z:.35,p:.16,w:-.4}],
 smash: [{z:-.18,y:.04,p:-.22},{z:.45,p:.36,s:.07}],
 sting: [{z:-.2,p:-.1,s:.1},{z:.45,p:.34}],
 cast:  [{z:-.08,y:.06,p:-.12},{z:.18,p:.18}],
 shot:  [{z:-.05,p:-.05},{z:-.22,p:-.16}],
 dash:  [{z:-.35,p:.08,s:.24},{z:.25,p:.2,s:-.1}],
 howl:  [{z:-.1,p:.1,s:.12},{y:.08,p:-.42,s:-.08}],
 breath:[{z:-.35,p:-.26,s:-.1},{z:.12,p:.12}],
 spin:  [{z:-.05,w:-.7,s:.08},{s:-.04}],
 wings: [{y:.3,p:-.35},{y:.05,z:.25,p:.22}],
 roll:  [{z:-.18,s:.12},{z:.1}],
 stomp: [{y:.22,p:-.16,s:-.1},{p:.1,s:.2}]};
const FLY=new Set(['wasp','bat','harpy','griffin','vulture','phoenix','crow','ghost']),HEAVY=new Set(['bear','buffalo','troll','golem','treant','giant','werewolf']);
// Zwei bis drei Schläge je Körperbau, die sich abwechseln
function basicMoves(m){const s=m.shape;if(s==='hum'){const w=m.t.wpn;return w==='spear'||w==='halberd'?['sting','slashL']:w==='axe'||w==='mace'||w==='warhammer'?['smash']:w==='none'||!w?['clawL','clawR']:['slashL','slashR','smash'];}
 if(s==='blob')return['hop'];if(s==='dragon')return['bite','clawL','clawR'];if(FLY.has(s))return['swoop'];if(HEAVY.has(s))return['clawL','clawR','rear'];if(s==='scorpion'||s==='vine')return['sting'];if(s==='spider'||s==='tarantula')return['rear','bite'];return['bite','clawL','bite','clawR'];}
const DIR={slashL:1,slashR:-1,clawL:1,clawR:-1,smash:0,rear:0,cast:0,stomp:0,spin:1};
// Bewegung zu den gemeinsamen Boss-Fähigkeiten: [Haltung, Zeit bis zum Einschlag, Ausklang]
const ACTS={slam:['smash',1.05,.45],combo:['slashL',.75,.1],sweep:['spin',1.25,.5],quake:['stomp',1.2,.5],fire:['cast',1.1,.5],volley:['cast',.18,.4],summon:['howl',.25,.8],inferno:['breath',1.7,.6],
 cone:['breath',.95,.5],rain:['cast',.9,.6],spiral:['spin',.25,2],cage:['cast',1.7,.4],pools:['cast',.4,.4],snipe:['shot',.45,.9],web:['cast',.8,.4],pull:['howl',.3,1.1],blink:['slashL',.8,.35]};
function act(m,k,wind,rec){m.act={k,t:0,w:Math.max(.01,wind),rec:rec||.35};if(DIR[k]!=null)m.sdir=DIR[k];}
G.atkAct=(m,a)=>{const A=ACTS[a];if(A){act(m,A[0],A[1],A[2]);if(a==='combo')m.act.next=[['slashR',.28,.1],['smash',.28,.45]];}};
// ---------- Ansage: Jeder Angriff kündigt sich mit einem Laut an, der zum Gegner passt, und blitzt immer gleich lang vor dem Treffer auf ----------
// BLITZ = Sekunden vor dem Treffer. So lernt man, wann man rollen muss (Schutz der Rolle: .34 s). m.glz läuft dabei von 0 bis 1
const BLITZ=.26,LAUT={wolf:'tier',bear:'tier',boar:'tier',rat:'tier',buffalo:'tier',lizard:'tier',croc:'tier',armadillo:'tier',turtle:'tier',deer:'tier',horse:'tier',rabbit:'tier',werewolf:'tier',dragon:'riese',golem:'riese',treant:'riese',spider:'kaefer',tarantula:'kaefer',scorpion:'kaefer',beetle:'kaefer',crawler:'kaefer',hopper:'kaefer',wasp:'kaefer',mosquito:'kaefer',ghost:'geist',imp:'geist',blob:'schleim',leech:'schleim',toad:'schleim',snake:'schleim',worm:'riese',bird:'vogel',vulture:'vogel',bat:'vogel',penguin:'vogel',vine:'holz',sapling:'holz',flower:'holz',mushroom:'holz'};
function lautArt(m,k){if(k==='shot'&&/^(bow|longbow|crossbow)$/.test(m.t.wpn||''))return'sehne';if(m.shape==='hum'){if(k==='cast'||m.ai==='ranged'&&m.t.shot&&!m.t.wpn)return'zauber';if(/^(troll|minotaur|frostgiant)$/.test(m.type))return'riese';return/^(axe|mace|warhammer|greatsword|halberd|flail)$/.test(m.t.wpn||'')?'wucht':m.t.wpn&&m.t.wpn!=='none'?'klinge':'wucht';}return LAUT[m.shape]||'tier';}
function ansage(m,k,d){if(Math.abs(m.x-G.P.x)+Math.abs(m.y-G.P.y)<TILE*14)sfx('ausholen',{art:lautArt(m,k),d,gross:!!m.boss||m.r>22,x:m.x,y:m.y});}
const glz=(m,rest)=>{m.glz=rest>0&&rest<BLITZ?1-rest/BLITZ:0;};
// Das Aufblitzen als Formen für beide Ansichten: bei Menschen neben dem Kopf, wo die Waffe erhoben ist, sonst am Maul oder Stachel
const GF=[];G.glanzFx=m=>{GF.length=0;const u=m.glz;if(!(u>0)||m.dead)return GF;const l=Math.hypot(m.fx,m.fy)||1,fx=m.fx/l,fy=m.fy/l,q=m.stachel||m.maul,hum=m.shape==='hum',sc=m.scale||1;let x,y,z;
 const kl=m.klinge,zwei=G.settings.mode==='2d';if(!zwei&&kl&&G.time-kl[3]<.12){x=kl[0];y=kl[1];z=kl[2];}else if(!zwei&&!hum&&q&&G.time-q[3]<.2){x=q[0]+fx*5;y=q[1]+fy*5;z=q[2]+m.r*.95;}else if(hum){x=m.x+fx*7*sc;y=m.y+fy*4*sc;z=(zwei?34:46)*sc;}else{x=m.x+fx*m.r*.6;y=m.y+fy*m.r*.6;z=m.r*1.1;}
 // Ich-Ansicht: Steht der Gegner dicht vor einem, sind Waffe und Maul außerhalb des Bildes. Dann blitzt es zwischen Auge und Gegner
 let na=1,qx=1,qy=0;if(!zwei&&G.settings.cam==='fp'){const P=G.P,dx=m.x-P.x,dy=m.y-P.y,d=Math.hypot(dx,dy)||1;if(d<TILE*2.6){const e=Math.min(d*.5,TILE);x=P.x+dx/d*e;y=P.y+dy/d*e;z=TILE*1.33+(P.z||0)*.9+e*Math.tan(G.camPitch||0)*.8;na=.05+.3*e/TILE;qx=-dy/d;qy=dx/d;}}
 const k=Math.sin(Math.min(1,u*1.15)*Math.PI),g=na*(m.boss?1.5:1)*(G.settings.flash==='0'?.6:1),R=TILE*.4*g*k;GF.push(['b',x,y,z,R*.8,[1.4,1,.45],.28*k],['b',x,y,z,R*.3,[2,1.9,1.5],.95*k]);
 for(let i=1;i<4;i++)for(const s of [-1,1]){const e=s*i*R*.34,r=R*(.19-i*.045);GF.push(['b',x+e*qx,y+e*qy,z,r,[2,1.7,1.1],.8*k],['b',x,y,z+e,r,[2,1.7,1.1],.8*k]);}return GF;};
const T={z:0,y:0,p:0,r:0,w:0,s:0},KEYS=['z','y','p','r','w','s'];
const zero=()=>{T.z=T.y=T.p=T.r=T.w=T.s=0;},set=(o,k)=>{T.z=(o.z||0)*k;T.y=(o.y||0)*k;T.p=(o.p||0)*k;T.r=(o.r||0)*k;T.w=(o.w||0)*k;T.s=(o.s||0)*k;};
function poseTick(m,dt){let rate=9,arm=0,sw=0,spin=0;zero();const A=m.act;m.glz=0;
 // zi: Schütze zielt gleich (kurz vor dem Schuss). m.zielt dreht ihn unten in G.update zum Spieler
 const sh=!m.boss&&m.t&&m.t.shot&&m.aggro&&!(m.stun>0),zi=sh&&!A&&m.shotCd>0&&m.shotCd<.4&&!(m.swing>0)&&Math.hypot(G.P.x-m.x,G.P.y-m.y)<340;
 m.zielt=!!(sh&&(zi||m.swing>0||A&&(A.k==='shot'||A.k==='cast')));
 if(m.taumT>0){m.taumT-=dt;const t=G.time*6.5+(m._bs||0);T.p=-.2+Math.sin(t*.7)*.1;T.r=Math.sin(t)*.24;T.w=Math.sin(t*.8+1)*.3;T.z=-.12+Math.sin(t*.5)*.06;T.s=.09;arm=.12;rate=13;if(!(m.stunT>0))m.taumT=0;}
 else if(A){A.t+=dt;const M=MOVES[A.k];
  if(A.t<A.w){const u=A.t/A.w;if(A.w>=.3&&A.k!=='hop'){if(!A.an){A.an=1;ansage(m,A.k,A.w);}if(A.k!=='howl')glz(m,A.w-A.t);}set(M[0],eOut(Math.min(1,u*1.25)));if(u>.75){T.p+=Math.sin(G.time*44)*.012;}arm=eOut(Math.min(1,u*1.2));rate=10;}
  else{const v=(A.t-A.w)/A.rec;if(A.k==='spin')spin=eIO(Math.min(1,v))*TAU*(A.rec>2.2?Math.round(A.rec*1.6):A.rec>1?2:1);if(v<.55||A.hold){set(M[1],1);rate=v<.35?30:12;sw=A.hold?0:.22*(1-v/.55);if(A.hold)arm=1;}else rate=8;
   if(v>=1&&!A.hold){const nx=A.next;m.act=null;if(nx&&nx.length){const n=nx[0];act(m,n[0],n[1],n[2]);m.act.next=nx.slice(1);}}}}
 else if(m.wind>0){if(!m._bw){m._bw=1;const L=basicMoves(m);m._bn=(m._bn||0)+1;m._bk=L[(m._bn+(m._bs||(m._bs=1+Math.floor(Math.random()*9))))%L.length];m.sdir=DIR[m._bk]!=null?DIR[m._bk]:1;ansage(m,m._bk,m.wind);}glz(m,m.wind);
  const u=1-m.wind/(m.windMax||.42);set(MOVES[m._bk][0],eOut(Math.min(1,u*1.3))*1.35);arm=eOut(Math.min(1,u*1.25));rate=14;}
 else if(zi){const u=1-m.shotCd/.4;if(!m._zan){m._zan=1;ansage(m,m.t.wpn?'shot':'cast',.4);}glz(m,m.shotCd);set(MOVES.shot[0],eOut(u));arm=eOut(u);rate=14;}
 else if(m.st==='wind'){if(!m._san){m._san=1;ansage(m,'dash',.6);}glz(m,m.stT);set(MOVES.dash[0],1);rate=12;arm=.7;}
 else if(m.st==='dash'){set(MOVES.dash[1],1);rate=26;}
 else if(m.st==='charge'){set(MOVES.dash[m.stT>.28?0:1],1);rate=m.stT>.28?12:30;}
 else if(m.st==='leap'){const p=1-m.stT/1.1;T.p=p<.12?.1:-.42*Math.cos(p*Math.PI);T.s=p<.12?.25:-.12;rate=16;arm=1;}
 else if(m.st==='blink'){T.s=.35;T.w=1.2;rate=12;}
 else if(m.swing>0){set(MOVES[m._bw&&m._bk||(m.ai==='ranged'?'shot':'cast')][1],1);sw=m.swing*.88;rate=32;}
 else{m._bw=0;if(m.ai==='ranged'&&m.aggro&&m.shotCd<.35&&m.shotCd>0){set(MOVES.shot[0],1);arm=.5;}else rate=8;}
 if(!zi)m._zan=0;if(m.st!=='wind')m._san=0;
 let q=m.ps;const big=Math.abs(T.z)+Math.abs(T.y)+Math.abs(T.p)+Math.abs(T.r)+Math.abs(T.w)+Math.abs(T.s);
 if(!q){if(big<.001&&!spin&&!arm&&!sw){return;}q=m.ps={z:0,y:0,p:0,r:0,w:0,s:0,sp:0};}
 const k=1-Math.exp(-dt*rate);let sum=0;for(const n of KEYS){q[n]+=(T[n]-q[n])*k;sum+=Math.abs(q[n]);}q.sp=spin;
 const a=m.arm||(m.arm={w:0,s:0,e:0});a.w=arm>0?a.w+(arm-a.w)*(1-Math.exp(-dt*18)):sw>0?0:Math.max(0,a.w-dt*4);if(sw>0){a.s=sw;a.e=1;}else{a.s=0;a.e=Math.max(0,a.e-dt*3.2);}
 if(sum<.004&&!spin&&!m.act&&a.w<.01&&a.e<=0&&!sw){m.ps=null;m.arm=null;}}

// ===================== 2) Angriffsflächen =====================
G.haz=[];
// k: 'sec' Fächer (a Richtung, h halbe Breite, r0..r) · 'line' (a, len, w) · 'dot' (r) · 'grid' (n Felder, sz, par)
// t Warnzeit, life = so lange danach gefährlich (0 = ein Schlag), up(h,dt) bewegt, fx(h) beim Einschlag, vis = Effekt
function haz(m,o){const h=Object.assign({m,x:m.x,y:m.y,a:0,r0:0,t:.8,life:0,c:'255,70,50',mul:1,type:'phys',cd:.6,af:.28,age:0,hc:0,live:0},o);h.max=h.t;h.room=G.room;h.seed=Math.random()*99;G.haz.push(h);return h;}
function inside(h,px,py){const dx=px-h.x,dy=py-h.y;if(h.k==='dot')return Math.hypot(dx,dy)<h.r+3;
 if(h.k==='sec'){const d=Math.hypot(dx,dy);if(d>h.r+3||d<h.r0-3)return false;return h.h>=Math.PI||d<14&&h.r0<=0||Math.abs(angD(Math.atan2(dy,dx),h.a))<h.h;}
 const u=dx*Math.cos(h.a)+dy*Math.sin(h.a),v=-dx*Math.sin(h.a)+dy*Math.cos(h.a);
 if(h.k==='line')return u>-4&&u<h.len+4&&Math.abs(v)<h.w/2+4;
 const i=Math.floor(dx/h.sz+h.n/2),j=Math.floor(dy/h.sz+h.n/2);return i>=0&&j>=0&&i<h.n&&j<h.n&&((i+j)&1)===h.par;}
G.hazIn=inside;
function strike(h){const P=G.P;if(P.dead||!h.mul&&!h.knock||!inside(h,P.x,P.y))return false;const roll=P.schutzT>0;
 if(h.mul)BX.hitPlayer(h.m.dmg*h.mul,{lvl:h.m.lvl,boss:h.m.boss,type:h.type,burn:h.burn,poison:h.poison,chill:h.chill,slow:h.slow,root:h.root});
 if(h.knock&&!roll){const a=h.ka!=null?h.ka:Math.atan2(P.y-h.m.y,P.x-h.m.x);kn={x:Math.cos(a),y:Math.sin(a),t:h.knock};}return true;}
let kn=null;
function dust(x,y,n,v,c){for(let i=0;i<n;i++){const a=Math.random()*TAU,s=rnd(.3,1)*v;G.parts.push({x,y,z:4,vx:Math.cos(a)*s,vy:Math.sin(a)*s,vz:rnd(40,150),life:rnd(.35,.75),c:c||'#8a7a6a',g:1});}}
function hazTick(dt){const P=G.P;if(kn){const s=520*dt,nx=P.x+kn.x*s,ny=P.y+kn.y*s;if(!P.dead){if(G.canMove(nx,P.y,10))P.x=nx;if(G.canMove(P.x,ny,10))P.y=ny;}kn.t-=dt;if(kn.t<=0)kn=null;}
 if(!G.haz.length)return;for(const h of G.haz){if(h.m.dead||h.m.evade||P.dead||h.room!==G.room){h.gone=1;continue;}h.age+=dt;
  if(h.live===0){h.t-=dt;if(h.up)h.up(h,dt);if(h.t<=0){h.live=1;h.lt=0;if(h.fx)h.fx(h);if(!h.life){if(strike(h))h.m._kt=G.time;h.live=2;}}}
  else if(h.live===1){h.lt+=dt;h.hc-=dt;if(h.up)h.up(h,dt);const gl=h.vis==='flames'||h.vis==='sun';if(h.hc<=0&&!(gl&&h.m._glut>G.time)&&strike(h)){h.m._kt=G.time;h.hc=h.once?99:h.cd;if(gl)h.m._glut=G.time+h.cd;}if(h.lt>=h.life){h.live=2;h.lt=0;h.fade=1;}}
  else{h.lt+=dt;if(h.lt>=h.af)h.gone=1;}}
 G.haz=G.haz.filter(h=>!h.gone);}

// Effekte je Fläche, eine Liste einfacher Formen für beide Renderer.
// b = Kugel/Flamme [x,y,z,r,farbe,deckkraft] · s = Dorn [x,y,hoch,r,kippX,kippY,farbe] · c = Lichtsäule [x,y,hoch,r,farbe,deckkraft] · w = Sense [x,y,z,drehung,größe] · k = leuchtende Wand [x,y,a,len,hoch,dick,farbe,deckkraft]
// Glut am Boden (flames) trifft über alle Flächen zusammen nur einmal je Abklingzeit, damit sich Pfützen nicht aufsummieren.
const FX=[];const fp=(...a)=>{FX.push(a);};
const FIRE=u=>u<.35?[1.9,1.5,.55]:u<.7?[1.8,.75,.15]:[.75,.22,.08];
G.hazFx=h=>{FX.length=0;const t=G.time,al=h.live===2?Math.max(0,1-h.lt/h.af):1,ca=Math.cos(h.a),sa=Math.sin(h.a),H=(i,k)=>G.h2(i,Math.floor(h.seed*31),k);
 if(h.vis==='breath'&&h.live>0){const n=64;for(let i=0;i<n;i++){const u=(t*1.7+i/n+H(i,3)*.2)%1,a=h.a+(H(i,5)-.5)*h.h*1.7*(.35+u*.65),d=26+u*(h.r-20);const z=(1-u)*h.mz+8+Math.sin(u*5+i)*4;
   // Meldet das Modell sein Maul (m.maul = [x,y,höhe,zeit]), kommt das Feuer genau von dort
   const q=h.kopf!=null&&h.m.maeuler?h.m.maeuler[h.kopf]:h.m.maul;if(q&&t-q[3]<.2){const ex=h.x+Math.cos(a)*h.r,ey=h.y+Math.sin(a)*h.r;fp('b',q[0]+(ex-q[0])*u,q[1]+(ey-q[1])*u,(1-u)*q[2]+8+Math.sin(u*5+i)*4*u,6+u*31,FIRE(u),(.85-u*.45)*al);}
   else fp('b',h.x+Math.cos(a)*d,h.y+Math.sin(a)*d,z,7+u*30,FIRE(u),(.85-u*.45)*al);}}
 else if(h.vis==='flames'&&h.live>0){const n=Math.min(34,Math.max(3,Math.round(h.len/15)));for(let i=0;i<n;i++){const u=(i+.5)/n*h.len,v=(H(i,7)-.5)*h.w*.8,f=.65+.35*Math.sin(t*9+i*2.1),q=(t*1.5+H(i,9))%1;const x=h.x+ca*u-sa*v,y=h.y+sa*u+ca*v;fp('b',x,y,9,17*f*al+3,FIRE(.5),.85*al);fp('b',x+Math.sin(t*5+i)*3,y,14+q*34,14*(1-q*.7)*al+1,FIRE(.25+q*.6),.8*(1-q)*al);}}
 else if(h.vis==='roots'&&h.live>0){const up=h.live===2?(h.lt<.07?h.lt/.07:1-Math.max(0,(h.lt-.3)/(h.af-.3))):1;for(let i=0;i<6;i++){const a=i*1.05+h.seed,d=i?h.r*(.3+H(i,3)*.35):0;fp('s',h.x+Math.cos(a)*d,h.y+Math.sin(a)*d,(i?34:52)*(.75+H(i,4)*.5)*up,i?6:9,i?Math.cos(a)*.35:0,i?Math.sin(a)*.35:0,i%2?[.2,.15,.09]:[.27,.2,.11]);}}
 else if(h.vis==='sand'&&h.live===1){const n=Math.max(4,Math.round(h.len/15)),e=Math.min(1,h.lt*5)*Math.min(1,(h.life-h.lt)*4),dx=Math.cos(h.dir),dy=Math.sin(h.dir);for(let i=0;i<n;i++){const u=(i+.5)/n*h.len,b=Math.sin(t*7+i*1.7)*4,x=h.x+ca*u,y=h.y+sa*u;fp('b',x-dx*20,y-dy*20,10,26*e,[.62,.47,.27],.6);fp('b',x,y,14+b,30*e,[.78,.6,.35],.95);fp('b',x+dx*12,y+dy*12,34+b,21*e,[.97,.83,.56],.9);}}
 else if(h.vis==='lava'){if(h.live===0){const q=1-h.t/h.max;for(let i=0;i<5;i++){const a=i*1.26+t*3,d=h.r*.5*(1-q*.6);fp('b',h.x+Math.cos(a)*d,h.y+Math.sin(a)*d,3+((t*2+i*.3)%1)*16,5+q*7,FIRE(.6),.25+.5*q);}}else{const q=h.lt/h.af,hoch=Math.sin(Math.min(1,q*1.15)*Math.PI);for(let i=0;i<16;i++){const u=i/15,a=i*2.4+h.seed,d=h.r*(.12+.38*u*H(i,3));fp('b',h.x+Math.cos(a)*d,h.y+Math.sin(a)*d,6+u*135*hoch,(26-15*u)*(1-q*.35),FIRE(u*.75),.95*al);}}}
 else if(h.vis==='sun'){const e=h.live===0?.25+.3*eIn(1-h.t/h.max):al;fp('c',h.x,h.y,420,h.r*(h.live===0?.35:.8),[1.7,1.25,.5],.28*e);fp('c',h.x,h.y,420,h.r*(h.live===0?.12:.34),[2,1.8,1.2],.75*e);}
 else if(h.vis==='scythe'&&h.live===1)fp('w',h.x,h.y,24,h.lt*17,1.25);
 else if(h.vis==='blade'&&h.live>0){fp('k',h.x,h.y,h.a,h.len,7,6,[.55,1.6,1.7],.5*al);fp('k',h.x,h.y,h.a,h.len,15,2,[1.2,2,2],.75*al);}
 else if(h.vis==='wave'&&h.live>0){const n=Math.max(5,Math.round(h.h*2*h.r/26)),d=(h.r0+h.r)/2,l=h.h*2*d/n,c=h.wc||[.75,.95,1.5];for(let i=0;i<n;i++){const a=h.a-h.h+(i+.5)/n*h.h*2,b=a+Math.PI/2,e=Math.sin((i+.5)/n*Math.PI);for(const [dd,z,k] of [[0,8,.55],[-9,15,.35],[-18,20,.18]])fp('k',h.x+Math.cos(a)*(d+dd)-Math.cos(b)*l/2,h.y+Math.sin(a)*(d+dd)-Math.sin(b)*l/2,b,l,z*e,5,c,k*al*(.4+.6*e));}}
 else if(h.vis==='slabs'&&h.live===2){const up=Math.sin(Math.min(1,h.lt/h.af)*Math.PI);for(let i=0;i<h.n;i++)for(let j=0;j<h.n;j++)if(((i+j)&1)===h.par)fp('s',h.x+(i+.5-h.n/2)*h.sz,h.y+(j+.5-h.n/2)*h.sz,46*up,h.sz*.36,0,0,[.8,.66,.4]);}
 else if(h.vis==='mud'&&h.live===0){for(let i=0;i<14;i++){const q=(t*.8+H(i,3))%1,a=i/14*TAU+t*.5,d=h.r0+(h.r-h.r0)*H(i,5);fp('b',h.x+Math.cos(a)*d,h.y+Math.sin(a)*d,q*16,9+9*Math.sin(q*Math.PI),[.2,.3,.16],.7*(1-q));}}
 return FX;};

// ===================== 3) Eigene Fähigkeiten =====================
const face=(m,a)=>{m.fx=Math.cos(a);m.fy=Math.sin(a);},toP=m=>Math.atan2(G.P.y-m.y,G.P.x-m.x),distP=m=>Math.hypot(G.P.x-m.x,G.P.y-m.y);
const free=(m,x,y)=>G.canMove(x,y,m.cr)&&(m.room||m.sahWave||!BX.monBlocked(x,y))&&(m.boss!=='dragon'||m.room||Math.hypot(x-m.home.x,y-m.home.y)<TILE*7.4);
// weitester freier Punkt auf einer Strecke
function reach(m,a,L,fly){let bx=m.x,by=m.y;for(let d=12;d<=L;d+=12){const x=m.x+Math.cos(a)*d,y=m.y+Math.sin(a)*d;if(free(m,x,y)){bx=x;by=y;}else if(!fly)break;}return[bx,by];}
function move(m,x,y,dur,jump){m.sg.mv={x0:m.x,y0:m.y,x,y,t:0,d:dur,j:jump||0};}
function lunge(m,a,L,dur){const p=reach(m,a,L);move(m,p[0],p[1],dur||.16);}
const shake=k=>{if(G.addShake)G.addShake(k);};
const slash=(m,a,arc,r,dir)=>{(G.slashes=G.slashes||[]).push({x:m.x,y:m.y,a,arc,r,t:.18,dir,fin:1});sfx('swing',{heavy:1,x:m.x,y:m.y});};
const thud=(x,y,k)=>{sfx('boom',{x,y});shake(k||.2);};
function brood(m,type,n){const kids=G.mons.filter(k=>k.parent===m&&!k.dead).length;for(let i=0;i<n&&kids+i<4;i++){const k=G.mkMonster(type||m.B.minion||m.type,Math.max(1,m.lvl-2),m.x+rnd(-70,70),m.y+rnd(-70,70));if(!G.canMove(k.x,k.y,k.cr)){k.x=m.x;k.y=m.y;}Object.assign(k,{parent:m,aggro:true,provoked:true,passive:false,summoned:true,room:m.room});G.mons.push(k);dust(k.x,k.y,8,70,'#8a7a9a');}}

// Jede Fähigkeit liefert {dur, steps:[[Zeit, Funktion]...], upd(t,dt)}. n = Name im Spiel, tip = Text im Handbuch.
const SIG={
 // --- Fenris: jagt, statt stehen zu bleiben ---
 beisskette:{n:'Dreifachbiss!',tip:['Dreifachbiss','Zwei schnelle Prankenhiebe von links und rechts, dann ein Sprungbiss. Nach dem Sprung ist er kurz offen.'],go:m=>{
  const claw=(k,dir)=>()=>{const a=toP(m);face(m,a);act(m,k,.45,.3);haz(m,{k:'sec',a,h:.8,r:m.r+74,t:.45,mul:.85,fx:()=>{lunge(m,a,34);slash(m,a,.8,m.r+70,dir);}});};
  return{dur:2.5,steps:[[0,claw('clawL',1)],[.6,claw('clawR',-1)],[1.2,()=>{const a=toP(m),d=Math.min(230,distP(m)),p=reach(m,a,d);face(m,a);act(m,'hop',.32,.45);haz(m,{k:'dot',x:p[0],y:p[1],r:62,t:.75,mul:1.3,fx:h=>{thud(h.x,h.y,.3);dust(h.x,h.y,14,150);}});m.sg.pt=p;}],[1.52,()=>move(m,m.sg.pt[0],m.sg.pt[1],.43,.4)]]};}},
 jagd:{n:'Die Jagd beginnt!',tip:['Hetzjagd','Umkreist dich und schießt dann mehrmals quer durch dich hindurch. Seitlich aus der Bahn gehen.'],go:m=>{
  const N=m.enraged?4:3,steps=[];let run=1,dir=Math.random()<.5?1:-1;for(let i=0;i<N;i++){const t0=1+i*1.05;
   steps.push([t0,()=>{run=0;const a=toP(m),L=Math.min(380,distP(m)+170),p=reach(m,a,L),l=Math.max(60,Math.hypot(p[0]-m.x,p[1]-m.y));face(m,a);act(m,'dash',.5,.35);m.sg.pt=p;haz(m,{k:'line',a,len:l+20,w:m.r*2+10,t:.5,life:.2,once:1,mul:1.2,knock:.1});}],
    [t0+.5,()=>{move(m,m.sg.pt[0],m.sg.pt[1],.22,.06);sfx('swing',{heavy:1,x:m.x,y:m.y});}],[t0+.75,()=>{run=1;dir=-dir;}]);}
  return{dur:1+N*1.05,steps,upd:(t,dt)=>{if(!run||m.sg.mv)return;const P=G.P,a=Math.atan2(m.y-P.y,m.x-P.x)+dir*2.1*dt,R=distP(m)+(165-distP(m))*Math.min(1,dt*4),x=P.x+Math.cos(a)*R,y=P.y+Math.sin(a)*R;if(free(m,x,y)){face(m,Math.atan2(y-m.y,x-m.x));m.x=x;m.y=y;}else dir=-dir;if(Math.random()<.3)dust(m.x,m.y,1,30);}};}},
 geheul:{n:'Mondgeheul!',tip:['Mondgeheul','Zwei Schallwellen laufen nach außen. Durch eine der Lücken gehen oder durchrollen. Ruft außerdem sein Rudel.'],go:m=>{
  const wave=off=>()=>{thud(m.x,m.y,.25);for(let i=0;i<3;i++)haz(m,{k:'sec',a:off+i*TAU/3,h:.8,r0:m.r,r:m.r+30,t:.01,life:1.35,once:1,mul:.8,type:'magic',slow:1,c:'170,200,255',vis:'wave',up:(h,dt)=>{h.r0+=235*dt;h.r+=235*dt;}});};
  const o=Math.random()*TAU;return{dur:2.5,steps:[[0,()=>{face(m,toP(m));act(m,'howl',.75,1.3);sfx('aggro',{type:'wolf',x:m.x,y:m.y});}],[.8,wave(o)],[1.1,()=>brood(m,m.type,2)],[1.55,wave(o+TAU/6)]]};}},

 // --- Vael, der Schnitter: weite Sensenschwünge und die Zeit ---
 sense:{n:'Sensenmahd!',tip:['Sensenmahd','Zwei weite Halbkreise, dann ein Ring. Beim Ring ist es direkt bei ihm sicher.'],go:m=>{
  const cut=(k,dir)=>()=>{const a=toP(m);face(m,a);act(m,k,.7,.35);haz(m,{k:'sec',a:a+dir*.35,h:1.15,r:150,t:.7,mul:1.1,c:'90,230,230',fx:()=>{lunge(m,a,46);slash(m,a+dir*.35,1.15,146,dir);}});};
  return{dur:3.3,steps:[[0,cut('slashL',1)],[.95,cut('slashR',-1)],[1.95,()=>{act(m,'spin',.9,.4);haz(m,{k:'sec',h:Math.PI,r0:66,r:200,t:.9,mul:1.35,c:'90,230,230',fx:()=>{for(const q of [0,2.1,4.2])slash(m,q,1.05,190,1);shake(.3);}});}]]};}},
 seelen:{n:'Seelenernte!',tip:['Seelenernte','Wirft die Sense. Sie fliegt aus und kommt zu ihm zurück, also auch auf den Rückweg achten.'],go:m=>{
  const off=m.enraged?[-.45,0,.45]:[-.2,.2],R=Math.min(430,Math.max(260,distP(m)+110));return{dur:2.9,steps:[[0,()=>{const a=toP(m);face(m,a);act(m,'slashL',.65,.4);for(const o of off)haz(m,{k:'line',a:a+o,len:R,w:44,t:.65,mul:0,af:.05,c:'90,230,230',fx:h=>{const b=h.a,x0=h.x,y0=h.y;haz(m,{k:'dot',x:x0,y:y0,r:30,t:.01,life:1.75,cd:.7,mul:.95,type:'magic',c:'90,230,230',vis:'scythe',up:q=>{const u=clamp(q.lt/1.75,0,1),e=Math.sin(u*Math.PI),k=u>.5?(u-.5)*2:0;q.x=x0+Math.cos(b)*R*e+(m.x-x0)*k;q.y=y0+Math.sin(b)*R*e+(m.y-y0)*k;}});}});}],[.66,()=>sfx('swing',{heavy:1,x:m.x,y:m.y})],[2.1,()=>act(m,'cast',.3,.3)]],upd:t=>{if(t>.8&&t<2)face(m,toP(m));}};}},
 totenuhr:{n:'Die Totenuhr schlägt!',tip:['Totenuhr','Zwei Zeiger drehen sich um ihn. Lauf mit den Zeigern mit oder roll hindurch. Dicht bei ihm ist der Weg am kürzesten.'],go:m=>{
  const dir=Math.random()<.5?1:-1,L=310,D=m.enraged?5:4;return{dur:D+1.5,steps:[[0,()=>{const a=toP(m)+Math.PI/2;act(m,'cast',1,.4);m.act.hold=1;for(const o of [0,Math.PI])haz(m,{k:'line',a:a+o,len:o?L*.72:L,w:24,t:1.1,life:D,cd:.9,mul:.9,type:'magic',c:'90,230,230',vis:'blade',up:(h,dt)=>{if(h.live)h.a+=dir*dt*Math.min(.95,.3+h.lt*.3);}});haz(m,{k:'sec',h:Math.PI,r0:L-3,r:L+3,t:1.1,life:D,mul:0,c:'90,230,230'});}],[1.1,()=>thud(m.x,m.y,.25)],[D+1.05,()=>{if(m.act)m.act.hold=0;}]],
   upd:t=>{if(t>1.1&&Math.floor(t)!==Math.floor(t-.017))sfx('click');}};}},

 // --- Khepri, der Sandkönig: Sand, Sonne und Grabplatten ---
 sandwelle:{n:'Wüstensturm!',tip:['Wüstensturm','Drei Sandwellen rollen auf dich zu. Jede hat an anderer Stelle eine Lücke.'],go:m=>{
  const steps=[];const a=toP(m),W=440,n=[-Math.sin(a),Math.cos(a)];for(let i=0;i<3;i++)steps.push([i*.95,()=>{face(m,a);act(m,'cast',.6,.3);const g=G.P,off=clamp((g.x-m.x)*n[0]+(g.y-m.y)*n[1],-120,120),gp=off+rnd(-95,95),gw=92,x0=m.x+Math.cos(a)*30,y0=m.y+Math.sin(a)*30;
   for(const [s,e] of [[off-W/2,gp-gw/2],[gp+gw/2,off+W/2]]){if(e-s<20)continue;haz(m,{k:'line',x:x0+n[0]*s,y:y0+n[1]*s,a:a+Math.PI/2,len:e-s,w:34,t:.6,life:2,once:1,mul:.95,slow:1,knock:.12,ka:a,dir:a,c:'230,190,110',vis:'sand',up:(h,dt)=>{if(!h.live)return;h.x+=Math.cos(a)*215*dt;h.y+=Math.sin(a)*215*dt;}});}}],[i*.95+.6,()=>{sfx('boom',{x:m.x,y:m.y});shake(.15);}]);
  return{dur:3.1,steps};}},
 sonnenauge:{n:'Auge der Sonne!',tip:['Auge der Sonne','Ein Lichtstrahl verfolgt dich und lässt glühenden Sand zurück. In Bewegung bleiben, aber nicht im Kreis.'],go:m=>{
  const D=m.enraged?4.2:3.4;return{dur:D+1.1,steps:[[0,()=>{act(m,'howl',.8,.4);m.act.hold=1;let dp=0;const P=G.P;haz(m,{k:'dot',x:P.x,y:P.y,r:44,t:.9,life:D,cd:.75,mul:.6,type:'magic',burn:1,c:'255,200,80',vis:'sun',up:(h,dt)=>{const dx=P.x-h.x,dy=P.y-h.y,d=Math.hypot(dx,dy)||1,v=(h.live?m.enraged?125:108:60)*dt;if(d>v){h.x+=dx/d*v;h.y+=dy/d*v;}if(h.live!==1)return;dp-=dt;if(dp<=0){dp=.32;haz(m,{k:'line',x:h.x-20,y:h.y,a:0,len:40,w:40,t:.25,life:1.7,cd:.8,mul:.25,type:'magic',burn:1,c:'255,130,30',vis:'flames'});}}});}],[D+.9,()=>{if(m.act)m.act.hold=0;}]],upd:()=>face(m,toP(m))};}},
 grabplatten:{n:'Siegel des Grabes!',tip:['Siegel des Grabes','Der Boden bricht wie ein Schachbrett auf. Nach dem ersten Schlag sofort auf ein Feld wechseln, das schon gebrochen ist.'],go:m=>{
  const sz=74,n=7;return{dur:m.enraged?3.6:2.7,steps:[[0,()=>{act(m,'stomp',1.05,.35);m.act.next=[['stomp',.55,.35]].concat(m.enraged?[['stomp',.55,.35]]:[]);const P=G.P,x=P.x+rnd(-20,20),y=P.y+rnd(-20,20),hit=h=>{thud(h.x,h.y,.35);dust(P.x,P.y,10,120,'#d8b878');};
   haz(m,{k:'grid',x,y,n,sz,par:0,t:1.05,mul:1.15,c:'255,190,70',vis:'slabs',af:.5,fx:hit});haz(m,{k:'grid',x,y,n,sz,par:1,t:1.95,mul:1.15,c:'255,120,50',vis:'slabs',af:.5,fx:hit,wait:1.05});if(m.enraged)haz(m,{k:'grid',x,y,n,sz,par:0,t:2.85,mul:1.15,c:'255,70,50',vis:'slabs',af:.5,fx:hit,wait:1.95});}]]};}},

 // --- Der versunkene Hüter: Wurzeln und Moor ---
 wurzeln:{n:'Wurzeln der Tiefe!',tip:['Wurzeln der Tiefe','Wurzelspieße verfolgen dich unter der Erde. In scharfen Haken laufen, sie drehen nur langsam.'],go:m=>{
  const trails=(m.enraged?[-.7,.7]:[0]).map(o=>({x:m.x,y:m.y,a:toP(m)+o,n:0})),steps=[[0,()=>{face(m,toP(m));act(m,'smash',.35,.4);}],[.4,()=>thud(m.x,m.y,.3)]];
  for(let i=0;i<15;i++)steps.push([.4+i*.13,()=>{for(const q of trails){const w=Math.atan2(G.P.y-q.y,G.P.x-q.x);q.a+=clamp(angD(w,q.a),-.42,.42);q.x+=Math.cos(q.a)*38;q.y+=Math.sin(q.a)*38;haz(m,{k:'dot',x:q.x,y:q.y,r:33,t:.42,mul:.95,root:.7,c:'130,190,80',vis:'roots',af:.75,fx:h=>{dust(h.x,h.y,4,60,'#4a3a22');if(i%3===0)sfx('boom',{x:h.x,y:h.y});}});}}]);
  return{dur:2.9,steps};}},
 faeuste:{n:'Zorn des Waldes!',tip:['Zorn des Waldes','Schlägt links, dann rechts, dann mit beiden Fäusten geradeaus. Immer auf die gerade getroffene Seite wechseln.'],go:m=>{const a=toP(m);
  const f=(k,s)=>()=>{face(m,a);act(m,k,.75,.35);haz(m,{k:'sec',a:a+s*.8,h:.8,r:185,t:.75,mul:1.15,c:'190,150,70',fx:h=>{thud(m.x+Math.cos(h.a)*90,m.y+Math.sin(h.a)*90,.35);dust(m.x+Math.cos(h.a)*90,m.y+Math.sin(h.a)*90,16,170,'#5a4a2a');slash(m,h.a,.8,150,s);}});};
  return{dur:3.1,steps:[[0,f('clawL',1)],[.8,f('clawR',-1)],[1.65,()=>{act(m,'rear',.85,.5);haz(m,{k:'line',a,len:330,w:86,t:.85,mul:1.45,knock:.16,c:'220,120,50',fx:()=>{thud(m.x,m.y,.55);for(let i=1;i<8;i++){const x=m.x+Math.cos(a)*i*42,y=m.y+Math.sin(a)*i*42;dust(x,y,5,110,'#5a4a2a');haz(m,{k:'dot',x,y,r:26,t:.01,mul:0,vis:'roots',af:.7,c:'130,190,80'});}}});}]]};}},
 moorschlund:{n:'Das Moor verschlingt dich!',tip:['Moorschlund','Rund um ihn sinkt der Boden ein. Sicher ist es nur direkt am Stamm. Danach sofort wieder weg, denn dort schlägt er als Nächstes zu.'],go:m=>({dur:3.2,steps:[[0,()=>{act(m,'cast',1.7,.3);haz(m,{k:'sec',h:Math.PI,r0:88,r:290,t:1.7,mul:1.35,type:'magic',poison:1,c:'90,150,60',vis:'mud',fx:()=>{thud(m.x,m.y,.45);for(let i=0;i<12;i++){const q=i/12*TAU;dust(m.x+Math.cos(q)*190,m.y+Math.sin(q)*190,3,90,'#3a4a24');}}});}],[1.95,()=>{act(m,'rear',.75,.45);haz(m,{k:'dot',r:104,t:.75,mul:1.35,knock:.16,c:'220,120,50',fx:()=>{thud(m.x,m.y,.5);dust(m.x,m.y,20,190,'#5a4a2a');}});}]],
  upd:t=>{const P=G.P,d=distP(m);if(t<1.7&&d>88&&d<290)P.slow=Math.max(P.slow||0,.12);}})},

 // --- Ignarok: kämpft wie ein Drache ---
 feueratem:{n:'FEUERATEM!',tip:['Feueratem','Holt Luft und schwenkt dann eine Feuerwand von einer Seite zur anderen. Mit dem Schwenk mitlaufen oder hinter ihn gelangen.'],go:m=>{
  const dir=Math.random()<.5?1:-1,D=m.enraged?1.7:2.1,W=2.1,a0=toP(m)-dir*W/2;return{dur:D+1.6,steps:[[0,()=>{act(m,'breath',.95,.5);m.act.hold=1;face(m,a0);sfx('aggro',{type:'dragon',x:m.x,y:m.y});const mo=()=>[m.x+Math.cos(m.sa)*m.r*1.3,m.y+Math.sin(m.sa)*m.r*1.3];m.sa=a0;const p=mo();
    haz(m,{k:'sec',x:p[0],y:p[1],a:a0,h:.3,r:330,t:.95,life:D,cd:.55,mul:.8,type:'magic',burn:1,c:'255,110,0',vis:'breath',mz:46,up:(h,dt)=>{if(h.live===1)m.sa+=dir*W/D*dt;face(m,m.sa);const q=mo();h.x=q[0];h.y=q[1];h.a=m.sa;if(h.live===1&&Math.random()<.4)G.parts.push({x:h.x+Math.cos(h.a)*rnd(80,300),y:h.y+Math.sin(h.a)*rnd(80,300),z:20,vx:rnd(-20,20),vy:rnd(-20,20),vz:rnd(40,90),life:.7,c:'#ff9a3a'});}});
    haz(m,{k:'sec',x:p[0],y:p[1],a:a0+dir*W/2,h:W/2+.3,r:330,t:.95,mul:0,af:.05,c:'255,150,60',faint:1});}],[.95+D,()=>{if(m.act){m.act.hold=0;m.act.t=m.act.w+m.act.rec*.6;}}]],upd:t=>{if(t>.95&&t<.95+D){shake(.02);}}};}},
 sturzflug:{n:'Sturzflug!',tip:['Sturzflug','Steigt auf und stürzt in einer Bahn über dich hinweg. Die Bahn brennt danach weiter.'],go:m=>{
  const N=m.enraged?2:1,steps=[[0,()=>{act(m,'wings',.45,.3);sfx('aggro',{type:'dragon',x:m.x,y:m.y});}],[.4,()=>{m.sg.up=1;dust(m.x,m.y,22,200);shake(.3);}]];
  for(let i=0;i<N;i++){const t0=1.15+i*2.1;steps.push([t0,()=>{const P=G.P,a=toP(m),b=a+Math.PI,s=reach(m,b,150,1);move(m,s[0],s[1],.4);}],[t0+.42,()=>{const a=toP(m),p=reach(m,a,Math.min(560,distP(m)+240),1),L=Math.max(120,Math.hypot(p[0]-m.x,p[1]-m.y));face(m,a);m.sg.pt=p;act(m,'swoop',.9,.5);
    haz(m,{k:'line',a,len:L,w:92,t:.95,mul:1.5,burn:1,c:'255,90,20',knock:.12,ka:a+Math.PI/2,fx:h=>{shake(.4);sfx('boom',{x:m.x,y:m.y});haz(m,{k:'line',x:h.x,y:h.y,a,len:L,w:64,t:.12,life:2.4,cd:.7,mul:.35,type:'magic',burn:1,c:'255,110,0',vis:'flames'});}});}],[t0+1.3,()=>{move(m,m.sg.pt[0],m.sg.pt[1],.42);m.sg.dive=1;}],[t0+1.75,()=>{m.sg.dive=0;}]);}
  const E=1.15+N*2.1;steps.push([E,()=>{m.sg.up=0;act(m,'stomp',.4,.4);}],[E+.42,()=>{thud(m.x,m.y,.5);dust(m.x,m.y,20,190);}]);
  return{dur:E+.7,steps,upd:(t,dt)=>{const w=m.sg.up?m.sg.dive?.28:.8:0;m.jump=(m.jump||0)+(w-(m.jump||0))*Math.min(1,dt*(m.sg.dive?11:w?5:9));}};}},
 schwanz:{n:'Schwanzhieb!',tip:['Schwanzhieb und Biss','Fegt mit dem Schwanz fast rundum. Nur direkt vor dem Maul ist es sicher, und dorthin beißt er gleich danach.'],go:m=>{const a=toP(m);
  return{dur:2.3,steps:[[0,()=>{face(m,a);act(m,'spin',.85,.45);haz(m,{k:'sec',a:a+Math.PI,h:2.5,r:178,t:.85,mul:1.2,knock:.18,c:'255,130,40',fx:()=>{for(const q of [1.2,3.1,5])slash(m,a+q,1,165,1);shake(.35);dust(m.x,m.y,16,190);}});}],[1.35,()=>{const b=toP(m);face(m,b);act(m,'bite',.5,.35);haz(m,{k:'sec',a:b,h:.62,r:158,t:.5,mul:1.35,c:'255,60,30',fx:()=>{lunge(m,b,40);slash(m,b,.55,140,1);}});}]]};}},
 schwingen:{n:'Sturmschwingen!',tip:['Sturmschwingen','Ein Windstoß drückt dich weg, danach regnet Glut auf die Stelle, an der du landest.'],go:m=>{const a=toP(m);
  return{dur:2.7,steps:[[0,()=>{face(m,a);act(m,'wings',.85,.45);haz(m,{k:'sec',a,h:1.05,r:320,t:.85,mul:.35,knock:.3,c:'235,215,180',fx:()=>{shake(.4);sfx('swing',{heavy:1,x:m.x,y:m.y});for(let i=0;i<24;i++){const b=a+rnd(-1,1),d=rnd(40,260);G.parts.push({x:m.x+Math.cos(b)*d,y:m.y+Math.sin(b)*d,z:8,vx:Math.cos(b)*420,vy:Math.sin(b)*420,vz:30,life:.6,c:'#cbb896',k:'dust'});}}});}],
   [1.3,()=>{const P=G.P;for(let i=0;i<(m.enraged?10:7);i++){const q=Math.random()*TAU,d=i?rnd(50,170):0;haz(m,{k:'dot',x:P.x+Math.cos(q)*d,y:P.y+Math.sin(q)*d,r:44,t:.75+i*.08,mul:.9,type:'magic',burn:1,c:'255,120,20',fx:h=>{dust(h.x,h.y,9,120,'#ff8a2a');if(i%2===0)sfx('boom',{x:h.x,y:h.y});}});}}]]};}}
};
// abil = Reihenfolge, wild = zusätzlich ab halbem Leben, far = womit der Boss Fliehende einholt
const SETS={
 fenris:{abil:['beisskette','jagd','geheul','leap'],wild:['jagd'],far:'jagd'},
 schnitter:{abil:['sense','seelen','summon','totenuhr'],wild:['seelen','blink'],far:'seelen'},
 sandking:{abil:['sandwelle','grabplatten','summon','sonnenauge'],wild:['grabplatten','cage'],far:'sandwelle'},
 hueter:{abil:['faeuste','wurzeln','moorschlund','summon'],wild:['wurzeln'],far:'wurzeln'},
 dragon:{abil:['feueratem','schwanz','sturzflug','schwingen','summon'],wild:['inferno','sturzflug'],far:'schwingen'}};
// Meldet Fähigkeiten und Boss-Listen an. Weitere Dateien (angriffe2.js) hängen sich hier ein.
G.sigAdd=(sig,sets)=>{Object.assign(SIG,sig);Object.assign(SETS,sets);for(const k in sets){const B=k.startsWith('d:')?G.DBOSS[k.slice(2)]:G.BOSSES[k];if(B)B.abil=sets[k].abil;}for(const k in sig){BX.ABN[k]=sig[k].n;if(G.GAB)G.GAB[k]=sig[k].tip;}};
G.sigAdd(SIG,SETS);G.ATK={haz,act,face,toP,distP,free,reach,move,lunge,shake,slash,thud,dust,brood};
function start(m,k){const S=SIG[k];if(!S)return false;m.wind=0;m.st=null;m.swing=0;m.kx=m.ky=0;m.sg={k,t:0,i:0};const d=S.go(m);Object.assign(m.sg,d);
 if(S.n)G.floats.push({x:m.x,y:m.y-m.r-30,t:S.n,c:'#ffe082',life:1.3});return true;}
G.sigDo=start;G.sigTick=(m,dt)=>sigTick(m,dt);G.SIG=SIG;G.SIGSETS=SETS;
function stop(m){m.sg=null;m.jump=0;if(m.act)m.act.hold=0;m.lpx=null;}
G.sigStop=stop;
function sigTick(m,dt){const s=m.sg,P=G.P;if(P.dead||m.evade||(G.inSafe(P.x,P.y)&&!m.sahWave&&!G.room)){for(const h of G.haz)if(h.m===m)h.gone=1;stop(m);if(!G.canMove(m.x,m.y,m.cr)){m.x=m.home.x;m.y=m.home.y;}return false;}
 s.t+=dt;m.kx=m.ky=0;m.wind=0;m.aggro=true;
 while(s.i<s.steps.length&&s.steps[s.i][0]<=s.t)s.steps[s.i++][1]();
 const v=s.mv;if(v){v.t+=dt;const u=Math.min(1,v.t/v.d);m.x=v.x0+(v.x-v.x0)*u;m.y=v.y0+(v.y-v.y0)*u;if(v.j)m.jump=Math.sin(u*Math.PI)*v.j;if(u>=1){s.mv=null;if(v.j)m.jump=0;}}
 if(s.upd)s.upd(s.t,dt);if(s.t>=s.dur){stop(m);m.abT=m.enraged?1.5:1.9;m.atkCd=Math.max(m.atkCd,.5);m.farT=0;}return true;}
const pre0=G.v58Pre,frame0=G.v58Frame,update0=G.update;
// Schützen schauen beim Zielen und Schießen zum Spieler, auch wenn sie gerade zurückweichen. Erst nach der Gegner-KI, die setzt die Laufrichtung
G.update=function(dt){update0(dt);const P=G.P;for(const m of G.mons)if(m.zielt&&!m.dead){const dx=P.x-m.x,dy=P.y-m.y,l=Math.hypot(dx,dy)||1;m.fx=dx/l;m.fy=dy/l;}};
G.v58Pre=(m,dt)=>{if(m.sg&&sigTick(m,dt))return true;const S=m.boss&&(SETS[m.boss]||m.B&&m.B.dk&&SETS['d:'+m.B.dk]);
 if(S){if(!m._ex)m._ex=S.wild;if(m.farT>1.9&&S.far&&G.time>(m._farN||0)&&m.aggro&&!m.st&&!m.evade&&!G.P.dead&&distP(m)<520){m.farT=0;m._farN=G.time+8;if(start(m,S.far)){sigTick(m,dt);return true;}}}
 return pre0?pre0(m,dt):false;};
G.v58Frame=dt=>{if(frame0)frame0(dt);hazTick(dt);const P=G.P;for(const m of G.mons){if(m.dead)continue;if(!m.act&&!m.ps&&Math.abs(m.x-P.x)+Math.abs(m.y-P.y)>1100)continue;if(m.stunT>0){if(m.act&&!m.sg)m.act=null;}poseTick(m,dt);}};
})();
