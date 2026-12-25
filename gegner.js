// Aschenkrone · gegner.js: Geschosse mit eigener Form und ein eigener Angriff je normaler Gegnerart.
// Schwächer und vorhersehbarer als bei Bossen: eine Ankündigung, ein bis drei Treffer, danach Pause.
(function(){'use strict';
if(!G.ATK||!G.ATK.fireRing)return;
const {area,strip,VIS,act,face,toP,distP,reach,move,lunge,shake,slash,thud,dust,free,fireRing,at,wave}=G.ATK,sfx=(...a)=>G.sfx&&G.sfx(...a),TAU=Math.PI*2,PI=Math.PI,rnd=(a,b)=>a+Math.random()*(b-a);
// Stellschrauben: Pause zwischen zwei Sonderangriffen eines Gegners, wie viele gleichzeitig einen ausführen dürfen, Schaden
const PAUSE=[4.5,7.5],GLEICHZEITIG=2,DMG=.9;

// ===================== 1) Geschosse =====================
// b, s, k wie in angriffe.js · d = Stab [x,y,z,drehung,länge,dicke,farbe,neigung] · t = Spitze [x,y,z,drehung,länge,breite,farbe,neigung] · o = Kugel [x,y,z,r,farbe,leuchten]
const HEX=c=>{const n=parseInt((c||'#ffffff').slice(1),16);return[(n>>16&255)/255,(n>>8&255)/255,(n&255)/255];},hexC=new Map(),col=c=>{let q=hexC.get(c);if(!q)hexC.set(c,q=HEX(c));return q;},lit=(c,k)=>c.map(v=>v*k);
const STY={
 arrow(p,a,add){const c=col(p.c),z=16;add('d',p.x,p.y,z,a,20,1.5,[.45,.3,.17],0);const f=at(p.x,p.y,a,12);add('t',f[0],f[1],z,a,7,4,lit(c,1.05),0);const h=at(p.x,p.y,a,-9);for(const s of [-.5,.5])add('d',h[0],h[1],z,a+s,6,1.8,[.9,.88,.8],0);for(let i=1;i<4;i++){const q=at(p.x,p.y,a,-12-i*8);add('b',q[0],q[1],z,3.4-i*.6,[.9,.9,.85],.22-i*.05);}},
 fire(p,a,add){for(let i=0;i<7;i++){const q=at(p.x,p.y,a,-i*6.5),w=Math.sin(G.time*22+i*1.7)*i*.8;add('b',q[0]-Math.sin(a)*w,q[1]+Math.cos(a)*w,17+i*.8,p.r*(1.65-i*.17),i<2?[1.9,1.5,.55]:i<4?[1.8,.75,.15]:[.8,.22,.08],.95-i*.11);}},
 ice(p,a,add){const s=p.age*9;add('t',...at(p.x,p.y,a,7),16,a,15,8,[.75,.95,1.25],0);add('t',...at(p.x,p.y,a,-4),16,a+PI,9,8,[.6,.85,1.2],0);for(let i=0;i<3;i++){const q=s+i*2.1,z=at(p.x,p.y,a,-10-i*7);add('b',z[0]+Math.cos(q)*4,z[1]+Math.sin(q)*4,16,3.4-i*.6,[.75,.92,1],.55-i*.13);}},
 poison(p,a,add){const c=col(p.c),w=Math.sin(p.age*16);add('b',p.x,p.y,16,p.r*(1.5+w*.18),lit(c,1),.95);add('b',p.x+2,p.y-2,19,p.r*.6,lit(c,1.7),.7);for(let i=1;i<5;i++){const q=at(p.x,p.y,a,-i*8);add('b',q[0],q[1],16-i*2.6+Math.sin(p.age*12+i)*2,p.r*(.75-i*.12),lit(c,.75),.7-i*.1);}},
 dark(p,a,add){const c=col(p.c),s=p.age*8;add('b',p.x,p.y,17,p.r*1.9,lit(c,.8),.5);add('o',p.x,p.y,17,p.r*.75,[.08,.04,.12],0);for(let i=0;i<3;i++){const q=s+i*TAU/3;add('b',p.x+Math.cos(q)*p.r*1.5,p.y+Math.sin(q)*p.r*1.5,17+Math.sin(q*1.3)*5,2.6,lit(c,1.35),.9);}for(let i=1;i<5;i++){const q=at(p.x,p.y,a,-i*7);add('b',q[0],q[1],17,p.r*(1.2-i*.2),lit(c,.6),.45-i*.08);}},
 skull(p,a,add){const c=col(p.c);STY.dark(p,a,add);add('o',p.x,p.y,18,p.r*.95,[.88,.85,.76],0);const f=at(p.x,p.y,a,p.r*.75);for(const s of [-1,1])add('o',f[0]-Math.sin(a)*s*3,f[1]+Math.cos(a)*s*3,20,1.7,lit(c,2),1);},
 spirit(p,a,add){const c=col(p.c),w=Math.sin(p.age*10);for(let i=0;i<8;i++){const q=at(p.x,p.y,a,-i*6),u=Math.sin(p.age*11-i*.8)*i*1.1;add('b',q[0]-Math.sin(a)*u,q[1]+Math.cos(a)*u,17+w,p.r*(1.2-i*.13),lit(c,i?.8:1),.75-i*.08);}},
 wind(p,a,add){const c=col(p.c);for(let i=-3;i<=3;i++){const b=a+i*.36,q=at(p.x,p.y,b,p.r*1.7);add('b',q[0],q[1],16,p.r*(.75-Math.abs(i)*.12),lit(c,1),.7-Math.abs(i)*.12);const r=at(p.x,p.y,b,p.r*.7);add('b',r[0],r[1],16,p.r*(.6-Math.abs(i)*.1),lit(c,.9),.35);}},
 feather(p,a,add){const c=col(p.c);add('d',p.x,p.y,16,a,16,2.2,lit(c,.8),Math.sin(p.age*14)*.2);add('t',...at(p.x,p.y,a,10),16,a,7,4,lit(c,1.1),0);add('b',...at(p.x,p.y,a,-13),16,3,lit(c,1),.25);},
 rock(p,a,add){const z=14+Math.sin(Math.min(1,p.age/.9)*PI)*16,s=p.age*12;add('o',p.x,p.y,z,p.r*1.15,[.46,.42,.37],0);for(let i=0;i<3;i++){const q=s+i*2.1;add('o',p.x+Math.cos(q)*p.r*.55,p.y+Math.sin(q)*p.r*.3,z+Math.sin(q)*p.r*.55,p.r*.65,[.38,.35,.31],0);}add('b',...at(p.x,p.y,a,-9),z,4,[.6,.55,.48],.3);},
 thorn(p,a,add){for(const s of [-.28,0,.28]){const q=at(p.x,p.y,a+s,s?3:7);add('t',q[0],q[1],15,a+s*.6,s?11:15,s?3.6:4.6,s?[.3,.42,.18]:[.4,.55,.22],0);}add('b',...at(p.x,p.y,a,-9),15,3.5,[.4,.6,.25],.35);},
 spore(p,a,add){const c=col(p.c);for(let i=0;i<8;i++){const q=i*2.4+p.age*2.2,d=p.r*(.3+(i*.37%1)*1.1);add('b',p.x+Math.cos(q)*d,p.y+Math.sin(q)*d,17+Math.sin(p.age*4+i)*6,p.r*(.5+(i%3)*.14),lit(c,i%3?.8:1),.38);}},
 bone(p,a,add){const s=p.age*15;add('d',p.x,p.y,17,s,15,2.8,[.9,.86,.74],0);for(const e of [-1,1]){const q=at(p.x,p.y,s,e*8);add('o',q[0],q[1],17,2.9,[.94,.9,.8],0);}},
 blade(p,a,add){const s=p.age*18,q=at(p.x,p.y,s,5);add('d',...at(p.x,p.y,s,-5),17,s,7,2.4,[.35,.22,.14],0);add('t',q[0],q[1],17,s,14,3.6,[.8,.83,.9],0);add('b',...at(p.x,p.y,a,-9),17,4,[.85,.9,1],.25);},
 web(p,a,add){const s=p.age*5,R=6+Math.min(10,p.age*18);for(let i=0;i<6;i++){const q=s+i*PI/3;add('k',p.x,p.y,q,R,16,.9,[1.2,1.2,1.3],.85);}add('b',p.x,p.y,16,3.5,[.9,.9,.95],.5);},
 net(p,a,add){STY.web(p,a,add);for(let i=0;i<6;i++){const R=6+Math.min(10,p.age*18),q=at(p.x,p.y,p.age*5+i*PI/3,R);add('o',q[0],q[1],16,2,[.45,.35,.22],0);}},
 hook(p,a,add){const c=col(p.c),m=p.pull;if(m){const dx=p.x-m.x,dy=p.y-m.y,n=Math.min(16,Math.max(2,Math.round(Math.hypot(dx,dy)/13)));for(let i=0;i<n;i++)add('o',m.x+dx*i/n,m.y+dy*i/n,16+Math.sin(i*.9+p.age*18)*2,2.2,lit(c,.9),.2);}add('t',...at(p.x,p.y,a,6),16,a,13,8,lit(c,1.2),0);},
 sand(p,a,add){for(let i=0;i<8;i++){const q=at(p.x,p.y,a+(i%3-1)*.35,-i*5+Math.sin(p.age*20+i)*3);add('b',q[0],q[1],13+(i%4)*3,p.r*(1.2-i*.07),i%2?[.85,.7,.45]:[.95,.84,.6],.6-i*.05);}},
 storm(p,a,add){const c=[1.2,1,2];for(let i=0;i<4;i++){const q=at(p.x,p.y,a,-i*7),j=(G.h2(Math.floor(G.time*24)+i,3,7)-.5)*12;add('k',q[0],q[1],a+PI+(j>0?.6:-.6),9,17,2,c,.95-i*.18);}add('b',p.x,p.y,17,5,[.7,.65,1.2],.6);},
 light(p,a,add){add('b',p.x,p.y,17,8,[1,.85,.4],.6);add('b',p.x,p.y,17,3.5,[1.6,1.5,1],.9);for(let i=1;i<6;i++)add('b',...at(p.x,p.y,a,-i*7),17,5.5-i*.8,[1,.85,.4],.45-i*.07);}};
const KIND={arrow:'arrow',bolt:'arrow',rock:'rock',fire:'fire',web:'web',net:'net',hook:'hook',sand:'sand',thorn:'thorn',frost:'ice',storm:'storm',light:'light'};
const BY={shaman:'poison',runenwirker:'dark',necro:'skull',wisp:'spirit',harpy:'wind',pilzling:'spore',greydwarf:'rock'};
const style=p=>p.sty||KIND[p.kind]||(p.burn?'fire':p.chill?'ice':p.poison?'poison':p.slow?'spirit':'dark');
const PR=[];const padd=(...a)=>{PR.push(a);};
// Neue Modelle melden ihr Maul oder ihren Stachel als [x,y,höhe,zeit]. Nur die Darstellung beginnt dort, Flugbahn und Treffer bleiben gleich
const mund=m=>{const q=m&&(m.stachel||m.maul);return q&&G.time-q[3]<.3?q:null;};
G.prFx=p=>{PR.length=0;if(p.age==null)p.age=0;const f=STY[style(p)];if(!f)return null;if(!p.r)p.r=6;f(p,Math.atan2(p.vy,p.vx),padd);
 if(p.own&&p._mu===undefined){const q=p.age<.1?mund(p.own):null;p._mu=q?[q[0]-p.x,q[1]-p.y,q[2]-16]:null;}
 if(p._mu&&p.age<.3){const k=1-p.age/.3;for(const e of PR){e[1]+=p._mu[0]*k;e[2]+=p._mu[1]*k;e[3]+=p._mu[2]*k;}}return PR;};
// Aufprall passend zum Geschoss
const HIT={fire:['#ff9a3a','#ffd070'],ice:['#cfeeff','#8fd0ff'],poison:['#9cff3b','#5fae2a'],spore:['#d8c0ff','#f0e4ff'],rock:['#8a8074','#5f574e'],arrow:['#b89a6a','#e0d8c0'],bone:['#eeeadc','#c8c0a8'],thorn:['#5a8a3a','#86b45a'],sand:['#d8c49a','#efe0b8']};
G.prHit=p=>{const c=HIT[style(p)]||[p.c,'#ffffff'],n=p.kind==='arrow'?5:9;for(let i=0;i<n;i++){const a=rnd(0,TAU),v=rnd(30,120);G.parts.push({x:p.x,y:p.y,z:14,vx:Math.cos(a)*v,vy:Math.sin(a)*v,vz:rnd(10,90),g:1,life:rnd(.25,.5),c:c[i&1]});}};
// Flugverhalten: hom = lenkt träge nach (rad/s), wav = Schlangenlinie, slowdown = bremst ab
function fly(dt){const P=G.P;for(const p of G.proj){p.age=(p.age||0)+dt;
  if(p.hom&&p.age<1.5){const v=Math.hypot(p.vx,p.vy),a=Math.atan2(p.vy,p.vx),w=Math.atan2(P.y-p.y,P.x-p.x),d=Math.atan2(Math.sin(w-a),Math.cos(w-a)),b=a+Math.max(-p.hom*dt,Math.min(p.hom*dt,d));p.vx=Math.cos(b)*v;p.vy=Math.sin(b)*v;}
  if(p.wav){const v=Math.hypot(p.vx,p.vy)||1,s=Math.cos(p.age*7+(p.wp||0))*p.wav*dt;p.x+=-p.vy/v*s;p.y+=p.vx/v*s;}
  if(p.drag){const k=Math.exp(-p.drag*dt);p.vx*=k;p.vy*=k;}
  if(p.split&&p.age>p.split){p.split=0;const v=Math.hypot(p.vx,p.vy),a=Math.atan2(p.vy,p.vx);for(const o of [-.32,.32])G.proj.push(Object.assign({},p,{vx:Math.cos(a+o)*v,vy:Math.sin(a+o)*v,dmg:p.dmg*.6,r:p.r*.8}));p.dmg*=.6;p.r*=.8;}}
 for(const p of G.pproj||[])p.age=(p.age||0)+dt;}

// ---------- Effekte für geworfene Dinge: fliegen im Bogen zum Zielkreis ----------
const LOB={rock:STY.rock,bomb(p,a,add){add('o',p.x,p.y,p.z,6,[.12,.11,.12],0);add('b',p.x,p.y,p.z+9,4+Math.sin(G.time*40),[1.9,1.2,.4],.95);},potion(p,a,add){add('o',p.x,p.y,p.z,5.5,p.col,.5);add('d',p.x,p.y,p.z+6,a,3,2.5,[.6,.5,.35],0);},
 fire(p,a,add){for(let i=0;i<5;i++)add('b',...at(p.x,p.y,a,-i*6),p.z-i*2*(1-2*p.u),11-i*1.6,i<2?[1.9,1.4,.5]:[1.7,.6,.12],.95-i*.14);},arrow(p,a,add){const t=(1-2*p.u)*1.1;add('d',p.x,p.y,p.z,a,18,1.5,[.45,.3,.17],t);add('t',...at(p.x,p.y,a,10),p.z+t*8,a,7,4,[.85,.85,.8],t);},
 web(p,a,add){STY.web(Object.assign(p,{r:7}),a,add);},glob(p,a,add){add('b',p.x,p.y,p.z,9,p.col,.95);add('b',...at(p.x,p.y,a,-7),p.z-2,6,p.col,.6);}};
VIS.lob=(h,add)=>{if(h.live===0){const u=1-Math.max(0,h.t)/h.max;if(u<.25){const q=mund(h.m);if(q&&!h._mu)h._mu=q.slice();}
   const mu=h._mu,sx=mu?mu[0]:h.sx,sy=mu?mu[1]:h.sy,p={x:sx+(h.x-sx)*u,y:sy+(h.y-sy)*u,z:(mu?mu[2]+(18-mu[2])*u:18)+Math.sin(u*PI)*(h.hi||85),u,age:u,r:6,c:'#ffffff',col:h.col||[.6,.6,.6]},a=Math.atan2(h.y-sy,h.x-sx);
   if(h.obj==='rock'){add('o',p.x,p.y,p.z,h.r*.26,[.46,.42,.37],0);add('o',p.x+3*Math.cos(u*20),p.y,p.z+3*Math.sin(u*20),h.r*.2,[.38,.35,.31],0);}else LOB[h.obj](p,a,add);}
 else if(h.aft&&VIS[h.aft])VIS[h.aft](h,add);};
// kreisende Wurfaxt
VIS.axe=(h,add)=>{if(h.live!==1)return;const s=h.lt*17,q=at(h.x,h.y,s,8);add('d',h.x,h.y,20,s,20,2.4,[.42,.28,.16],0);add('t',q[0],q[1],20,s+PI/2,9,11,[.72,.74,.78],0);add('b',h.x,h.y,20,9,[.8,.82,.85],.18);};
function lob(m,x,y,r,t,mul,o){return area(m,Object.assign({k:'dot',x,y,r,t,mul,sx:m.x,sy:m.y,vis:'lob',obj:'rock',c:'255,150,80',fx:h=>dust(h.x,h.y,9,130)},o));}

// ===================== 2) Bausteine für Nahkampf =====================
const RED='255,95,70',el=m=>({burn:m.t.burn,chill:m.t.chill,poison:m.t.poison}),COLR=m=>m.t.burn?'255,130,40':m.t.chill?'150,215,255':m.t.poison?'150,215,70':RED;
const A=(m,o)=>area(m,Object.assign({c:COLR(m)},el(m),o,{mul:(o.mul==null?1:o.mul)*DMG}));
// Fächerschlag, Stoß, Rundschlag, Einschlag
const cone=(m,pose,t,h,r,mul,o={})=>{const a=toP(m)+(o.off||0);face(m,a);act(m,pose,t,.35);const f=o.fx;return A(m,Object.assign({k:'sec',a,h,r:m.r+r,t,mul},o,{fx:q=>{if(o.vis==null)slash(m,a,h,m.r+r-4,o.dir||1);if(f)f(q);}}));};
const line=(m,pose,t,len,w,mul,o={})=>{const a=toP(m)+(o.off||0);face(m,a);act(m,pose,t,.35);return A(m,Object.assign({k:'line',a,len,w,t,mul},o));};
const ring=(m,pose,t,r0,r,mul,o={})=>{act(m,pose,t,.35);return A(m,Object.assign({k:'sec',h:PI,r0,r:m.r+r,t,mul},o));};
// Ansturm durch eine angezeigte Bahn
const rush=(t0,t,far,mul,o={})=>[[t0,m=>{const a=toP(m)+(o.off||0),p=reach(m,a,Math.min(far,distP(m)+(o.over==null?60:o.over)),o.fly),L=Math.max(40,Math.hypot(p[0]-m.x,p[1]-m.y));face(m,a);act(m,o.pose||'dash',t,.3);m.sg.pt=p;A(m,{k:'line',a,len:L+m.r,w:m.r*2+(o.w||6),t,life:.16,once:1,mul,knock:o.knock,vis:o.vis,slow:o.slow,root:o.root});}],[t0+t,m=>{move(m,m.sg.pt[0],m.sg.pt[1],o.d||.18,o.j||0);if(!o.still)sfx('swing',{x:m.x,y:m.y});if(o.trail)o.trail(m);}]];
// Sprung auf eine Stelle
const jump=(t0,t,r,mul,o={})=>[[t0,m=>{const a=toP(m),p=reach(m,a,Math.min(o.far||190,distP(m)),1);face(m,a);act(m,'hop',t*.45,.35);m.sg.pt=p;A(m,Object.assign({k:'dot',x:p[0],y:p[1],r,t,mul},o,{fx:h=>{dust(h.x,h.y,9,130);sfx('boom',{x:h.x,y:h.y});if(o.fx)o.fx(h,m);}}));}],[t0+t*.45,m=>move(m,m.sg.pt[0],m.sg.pt[1],t*.55,o.j||.35)]];
const puddle=(m,x,y,r,life,o)=>A(m,Object.assign({k:'dot',x,y,r,t:.01,life,cd:1,mul:.2,slow:1,vis:'cloud'},o));
const chain=(m,a,n,o)=>{for(let i=0;i<n;i++){const p=at(m.x,m.y,a,m.r+24+i*(o.step||30));A(m,Object.assign({k:'dot',x:p[0],y:p[1],r:17,vis:'roots',af:.5},o,{t:(o.t||.65)+i*.07}));}};
const S=(dur,...st)=>()=>({dur,steps:st.flatMap(x=>typeof x[0]==='number'?[x]:x)}); // Liste aus [Zeit, m=>...]
const GREEN=[.4,.75,.22],MUD=[.32,.26,.16],GREY=[.6,.6,.64];
const tail=o=>m=>{for(let i=0;i<4;i++){const p=[m.x+(m.sg.pt[0]-m.x)*(i+.5)/4,m.y+(m.sg.pt[1]-m.y)*(i+.5)/4];puddle(m,p[0],p[1],17,1.6,o);}};

// ===================== 3) Ein eigener Angriff je Art =====================
// [Name, Handbuchtext, Mindestabstand, Höchstabstand, Ablauf]
const NV={
 rat:['Nagebiss','Beißt dreimal schnell hintereinander. Einen Schritt zurück, dann trifft nichts davon.',0,60,S(1.5,[0,.38,.76].map((t,i)=>[t,m=>{cone(m,'bite',.34,.5,26,.4,{dir:i%2?-1:1});}]))],
 boar:['Hauerstoß','Reißt den Kopf hoch und stößt dich weg. Seitlich stehen.',0,70,S(1.3,[0,m=>{cone(m,'gore',.65,.55,36,.9,{knock:.12});}])],
 fox:['Haken schlagen','Springt erst zur Seite und beißt dann zu.',40,170,S(1.6,[0,m=>{const s=Math.random()<.5?1:-1,p=at(G.P.x,G.P.y,toP(m)+PI+s*1,42);act(m,'dash',.15,.2);if(free(m,p[0],p[1]))move(m,p[0],p[1],.28,.1);}],[.4,m=>{cone(m,'bite',.5,.5,34,.9);}])],
 wolf:['Kehlenbiss','Duckt sich und schießt durch dich hindurch. Zur Seite gehen.',60,190,S(1.4,...rush(0,.62,210,.95))],
 steppenwolf:['Doppelter Satz','Zwei kurze Sprünge hintereinander.',50,190,S(2,...rush(0,.6,150,.6),...rush(.95,.45,150,.6))],
 jackal:['Sandtritt','Scharrt dir Sand entgegen, der dich bremst.',0,110,S(1.4,[0,m=>{cone(m,'clawL',.6,.5,92,.4,{slow:1,c:'225,195,130',vis:'cloud',col:[.88,.74,.48],af:.5});}])],
 icewolf:['Eisatem','Haucht Kälte im Fächer. Hinter ihn laufen.',0,120,S(1.5,[0,m=>{cone(m,'breath',.7,.42,105,.75,{vis:'shards',af:.45});}])],
 shadowhound:['Schattenriss','Reißt eine dunkle Bahn durch dich und verschwindet kurz.',60,200,S(1.4,...rush(0,.65,230,.95,{vis:'dark',d:.1}))],
 slime:['Platscher','Hüpft auf dich und hinterlässt eine bremsende Pfütze.',30,150,S(1.7,...jump(0,.85,36,.8,{c:'120,215,90',fx:(h,m)=>puddle(m,h.x,h.y,30,2.2,{c:'120,215,90',col:GREEN})}))],
 frostslime:['Eisstacheln','Zieht sich zusammen und treibt Stacheln rundum aus.',0,75,S(1.5,[0,m=>{ring(m,'stomp',.75,0,42,.85,{vis:'shards',af:.45});}])],
 lavaslime:['Glutpfütze','Spuckt Lava auf deine Stelle, die kurz weiterbrennt.',40,210,S(1.6,[0,m=>{const P=G.P;act(m,'rear',.4,.4);lob(m,P.x,P.y,30,.85,.7*DMG,{obj:'fire',burn:1,fx:h=>{dust(h.x,h.y,8,110,'#ff8a2a');A(m,{k:'line',x:h.x-24,y:h.y,a:0,len:48,w:44,t:.01,life:1.8,cd:1,mul:.2,vis:'flames'});}});}])],
 spider:['Beinstiche','Drei Stiche im Fächer. Zwischen zwei Bahnen stehen.',0,120,S(1.5,[0,m=>{const a=toP(m);face(m,a);act(m,'rear',.65,.35);for(const o of [-.5,0,.5])A(m,{k:'line',a:a+o,len:m.r+100,w:20,t:.65,mul:.7});}])],
 zecke:['Saugsprung','Springt dich an und saugt sich fest. Früh ausweichen.',40,150,S(1.4,...jump(0,.7,28,.85,{root:.5}))],
 tarantel:['Haarwolke','Schüttelt reizende Haare ab. Kurz Abstand halten.',0,90,S(1.8,[0,m=>{ring(m,'spin',.7,0,62,.5,{life:.7,cd:.9,slow:1,vis:'cloud',col:[.62,.45,.3],c:'200,150,100'});}])],
 sucher:['Säurespritzer','Spuckt zwei Säurekleckse vor deine Füße.',40,220,S(1.7,[0,m=>{const P=G.P;act(m,'rear',.4,.4);for(let i=0;i<2;i++){const p=i?at(P.x,P.y,rnd(0,TAU),44):[P.x,P.y];lob(m,p[0],p[1],25,.8+i*.15,.6*DMG,{obj:'glob',col:GREEN,poison:1,c:'150,215,70'});}}])],
 sucherkrieger:['Klauenkreuz','Schlägt ein Kreuz in den Boden. In ein freies Viertel treten.',0,110,S(1.6,[0,m=>{const P=G.P,a=toP(m);face(m,a);act(m,'smash',.75,.35);for(const o of [.785,-.785])strip(m,P.x,P.y,a+o,150,{w:24,t:.75,mul:.85*DMG,c:RED});}])],
 scorpion:['Stachelhieb','Hebt den Schwanz und sticht weit nach vorn.',0,130,S(1.5,[0,m=>{line(m,'sting',.75,m.r+115,24,1);}])],
 skorpling:['Zangengriff','Kneift erst von links und rechts, dann in die Mitte.',0,80,S(1.7,[0,m=>{for(const s of [-1,1])cone(m,'clawL',.55,.32,46,.5,{off:s*.7,dir:s});}],[.65,m=>{cone(m,'sting',.45,.3,60,.7);}])],
 krabbler:['Sandfalle','Der Sand unter dir sackt ab und hält dich kurz fest.',40,190,S(1.7,[0,m=>{const P=G.P;act(m,'stomp',.5,.4);A(m,{k:'dot',x:P.x,y:P.y,r:36,t:.85,mul:.5,root:.5,c:'225,195,130',vis:'cloud',col:[.8,.65,.4],af:.5,fx:h=>dust(h.x,h.y,8,80,'#d8c49a')});}])],
 bear:['Prankenhiebe','Erst links, dann rechts. Auf die Seite gehen, die schon dran war.',0,85,S(1.9,[0,m=>{cone(m,'clawL',.6,.7,46,.8,{off:.45,dir:1,knock:.06});}],[.75,m=>{cone(m,'clawR',.5,.7,46,.8,{off:-.45,dir:-1,knock:.06});}])],
 bandit:['Ausfallschritt','Sticht weit nach vorn. Danach steht er offen.',30,140,S(1.7,...rush(0,.65,120,.95,{pose:'sting',over:10,d:.12}))],
 goblin:['Rückwurf','Hüpft zurück und wirft einen Dolch.',0,120,S(1.2,[0,m=>{const p=reach(m,toP(m)+PI,70);act(m,'hop',.1,.2);move(m,p[0],p[1],.25,.2);}],[.45,m=>{act(m,'shot',.25,.2);face(m,toP(m));}],[.72,m=>fire1(m,0,{c:'#c8ccd8',spd:280,kind:'dagger',mul:.7},{sty:'blade'})])],
 trapper:['Stolperfalle','Wirft zwei Fallen aus. Nicht hineintreten.',30,220,S(1.4,[0,m=>{const P=G.P,a=toP(m);act(m,'shot',.3,.4);for(const s of [-1,1]){const p=at(P.x,P.y,a+s*1.6,26);lob(m,p[0],p[1],17,.7,.4*DMG,{obj:'glob',col:[.35,.36,.4],life:4,once:1,root:.7,aft:'spikes',c:'200,205,220',up:h=>{if(h.live===1&&h.hc>0)h.lt=h.life;}});}}])],
 legion:['Schildstoß','Rammt dich mit dem Schild zurück. Seitlich ausweichen.',0,80,S(1.5,[0,m=>{cone(m,'dash',.6,.5,42,.6,{knock:.2,fx:()=>lunge(m,toP(m),Math.max(0,Math.min(30,G.ATK.distP(m)-m.r-8)))});}])],
 blackknight:['Dreihieb','Zwei Hiebe und ein Stoß, immer im gleichen Takt.',0,95,S(2.3,[0,m=>{cone(m,'slashL',.5,.7,48,.6,{dir:1});}],[.6,m=>{cone(m,'slashR',.45,.7,48,.6,{dir:-1});}],[1.15,m=>{line(m,'sting',.55,m.r+95,26,.9);}])],
 knight:['Rundhieb','Dreht sich einmal mit der Klinge. Abstand halten.',0,80,S(1.6,[0,m=>{ring(m,'spin',.75,0,58,.95,{fx:()=>{for(const q of [0,2.1,4.2])slash(m,q,1.05,m.r+54,1);}});}])],
 nebelgarde:['Nebelschritt','Löst sich auf und steht plötzlich neben dir.',50,200,S(1.7,[0,m=>{dust(m.x,m.y,14,80,'#a9b4c8');const p=at(G.P.x,G.P.y,toP(m)+PI+(Math.random()<.5?1.2:-1.2),58);if(free(m,p[0],p[1])){m.x=p[0];m.y=p[1];}dust(m.x,m.y,12,80,'#a9b4c8');cone(m,'slashL',.7,.7,46,.9,{c:'170,185,220'});}])],
 skeleton:['Knochenwurf','Reißt sich einen Knochen heraus und wirft ihn.',60,240,S(1.1,[0,m=>{face(m,toP(m));act(m,'shot',.55,.25);}],[.56,m=>fire1(m,0,{c:'#eeeadc',spd:250,kind:'bone',mul:.8},{sty:'bone'})])],
 draugr:['Frostspalte','Schlägt die Axt in den Boden, eine Eisspur läuft auf dich zu.',30,190,S(1.7,[0,m=>{const a=toP(m);face(m,a);act(m,'smash',.6,.45);chain(m,a,5,{mul:.75,chill:1,c:'150,215,255',vis:'spikes'});}])],
 ghoul:['Moorgalle','Würgt Gift im Fächer hervor, das kurz liegen bleibt.',0,110,S(1.9,[0,m=>{cone(m,'breath',.75,.45,88,.5,{life:.8,cd:.9,poison:1,vis:'cloud',col:GREEN});}])],
 moorleiche:['Schlammwurf','Wirft einen Schlammklumpen, der dich bremst.',50,220,S(1.4,[0,m=>{const P=G.P;act(m,'shot',.35,.4);lob(m,P.x,P.y,32,.85,.6*DMG,{obj:'glob',col:MUD,slow:1,c:'150,120,70',fx:h=>puddle(m,h.x,h.y,28,2,{c:'150,120,70',col:MUD})});}])],
 grabghul:['Hände aus dem Grab','Knochenhände greifen dort zu, wo du stehst.',40,210,S(1.6,[0,m=>{const P=G.P;act(m,'stomp',.6,.4);A(m,{k:'dot',x:P.x,y:P.y,r:32,t:.8,mul:.7,root:.6,vis:'spikes',col:[.85,.8,.68],c:'225,215,190',af:.5});}])],
 zombie:['Fallenlassen','Lässt sich nach vorn fallen. Träge, aber schwer.',0,90,S(2.1,[0,m=>{line(m,'smash',.95,m.r+66,36,1.1,{fx:()=>{lunge(m,toP(m),Math.max(0,Math.min(34,G.ATK.distP(m)-m.r-8)));thud(m.x,m.y,.1);}});}])],
 mummy:['Bandagen','Schleudert Bandagen, die dich kurz festhalten.',40,190,S(1.6,[0,m=>{line(m,'cast',.75,185,20,.5,{root:.7,vis:'thread',c:'225,210,170'});}])],
 wmumie:['Wüstenhauch','Atmet Sand aus, der dir die Sicht und das Tempo nimmt.',0,120,S(1.6,[0,m=>{cone(m,'breath',.75,.5,96,.6,{slow:1,vis:'cloud',col:[.88,.74,.48],af:.6,c:'225,195,130'});}])],
 vampire:['Krallentanz','Huscht um dich herum und schlägt zweimal zu.',0,150,S(2,...[0,.75].flatMap((t,i)=>[[t,m=>{const p=at(G.P.x,G.P.y,toP(m)+PI+(i?-1.3:1.3),50);act(m,'dash',.1,.1);if(free(m,p[0],p[1]))move(m,p[0],p[1],.18);}],[t+.2,m=>{cone(m,i?'clawR':'clawL',.42,.55,40,.6,{c:'220,50,70',dir:i?-1:1});}]]))],
 werewolf:['Klauenwirbel','Drei Hiebe, jeder mit einem Schritt nach vorn. Rückwärts reicht nicht, geh zur Seite.',0,110,S(2.1,[0,.5,1].map((t,i)=>[t,m=>{cone(m,i%2?'clawR':'clawL',.42,.6,44,.55,{dir:i%2?-1:1,fx:()=>lunge(m,toP(m),Math.max(0,Math.min(36,G.ATK.distP(m)-m.r-8)))});}]))],
 orc:['Axtwurf','Wirft die Axt geradeaus, und sie kommt zurück.',50,220,S(2.1,[0,m=>{const a=toP(m);face(m,a);act(m,'slashL',.6,.4);A(m,{k:'line',a,len:210,w:36,t:.6,mul:0,af:.05,fx:h=>{const x=h.x,y=h.y;A(m,{k:'dot',x,y,r:19,t:.01,life:1.2,cd:.8,mul:.75,vis:'axe',c:'210,200,190',up:q=>{const d=Math.sin(Math.min(1,q.lt/1.2)*PI)*210;q.x=x+Math.cos(a)*d;q.y=y+Math.sin(a)*d;}});}});}])],
 troll:['Keulenschlag','Holt weit aus und schlägt eine lange Furche.',0,140,S(1.9,[0,m=>{line(m,'smash',.9,m.r+125,42,1.15,{fx:h=>{const p=at(h.x,h.y,h.a,90);thud(p[0],p[1],.2);dust(p[0],p[1],10,140);}});}])],
 golem:['Bodenwelle','Stampft auf, Steine brechen in einer Reihe hervor.',20,200,S(1.8,[0,m=>{const a=toP(m);face(m,a);act(m,'stomp',.6,.5);chain(m,a,6,{mul:.8,vis:'spikes',col:[.55,.51,.45],c:'190,170,140'});}],[.6,m=>thud(m.x,m.y,.15)])],
 minotaur:['Axtkreis','Schwingt die Axt im Kreis, dicht an ihm ist es sicher.',0,130,S(1.7,[0,m=>{ring(m,'spin',.85,m.r+22,98,1.05,{fx:()=>{for(const q of [0,2.1,4.2])slash(m,q,1.05,m.r+92,1);}});}])],
 frostgiant:['Froststampfer','Stampft, dann platzt um ihn ein Eisring auf.',0,130,S(2,[0,m=>{ring(m,'stomp',.75,0,52,.85,{fx:()=>thud(m.x,m.y,.2)});}],[.7,m=>{A(m,{k:'sec',h:PI,r0:m.r+52,r:m.r+100,t:.65,mul:.7,vis:'shards',af:.5});}])],
 griffin:['Sturzflug','Steigt auf und stürzt in einer Bahn über dich hinweg.',60,240,S(1.8,...rush(0,.8,260,1,{pose:'swoop',fly:1,j:.5,d:.32,over:90}))],
 geier:['Flügelschlag','Bläst dich mit den Flügeln weg.',0,110,S(1.5,[0,m=>{cone(m,'wings',.6,.7,82,.35,{knock:.18,vis:'cloud',col:[.8,.75,.65],af:.4,c:'225,215,190'});}])],
 aaskraehe:['Federhagel','Schlägt mit den Flügeln und verschießt drei Federn.',50,240,S(1.1,[0,m=>{face(m,toP(m));act(m,'wings',.5,.3);}],[.52,m=>{for(const o of [-.25,0,.25])fire1(m,o,{c:'#3a3640',spd:260,kind:'feather',mul:.45},{sty:'feather'});}])],
 penguin:['Bauchrutscher','Wirft sich auf den Bauch und rutscht los.',50,220,S(1.7,...rush(0,.6,240,.75,{over:100,d:.4,knock:.1,trail:tail({slow:1,mul:0,c:'150,215,255',col:[.75,.92,1.1]})}))],
 wasp:['Stachelflug','Zittert in der Luft und schießt dann geradeaus.',50,200,S(1.3,...rush(0,.6,210,.85,{pose:'sting',fly:1,d:.12}))],
 bat:['Zickzackflug','Flattert erst zur Seite, dann auf dich zu.',40,190,S(1.5,[0,m=>{const p=at(m.x,m.y,toP(m)+(Math.random()<.5?1.2:-1.2),48);if(free(m,p[0],p[1]))move(m,p[0],p[1],.25,.15);act(m,'wings',.2,.1);}],...rush(.35,.45,170,.75,{pose:'swoop',fly:1}))],
 muecken:['Stichwolke','Umschwirrt dich eine Weile. Einfach herauslaufen.',20,140,S(2.4,[0,m=>{const P=G.P;act(m,'cast',.7,.8);A(m,{k:'dot',x:P.x,y:P.y,r:46,t:.75,life:1.4,cd:.7,mul:.3,vis:'bats',c:'160,140,120'});}])],
 basilisk:['Schwanzpeitsche','Dreht sich um und peitscht mit dem Schwanz.',0,90,S(1.6,[0,m=>{cone(m,'spin',.7,1.5,56,.85,{knock:.1});}])],
 salamander:['Glutspur','Rennt los und lässt eine brennende Spur zurück.',50,200,S(2,...rush(0,.65,210,.8,{over:80,trail:m=>{const a=Math.atan2(m.sg.pt[1]-m.y,m.sg.pt[0]-m.x);A(m,{k:'line',x:m.x,y:m.y,a,len:Math.max(40,Math.hypot(m.sg.pt[0]-m.x,m.sg.pt[1]-m.y)),w:28,t:.25,life:1.8,cd:1,mul:.25,vis:'flames'});}}))],
 schleicher:['Schlammpeitsche','Peitscht mit dem Schwanz und verspritzt Schlamm.',0,100,S(1.7,[0,m=>{cone(m,'spin',.65,1.1,68,.7,{slow:1,vis:'cloud',col:MUD,c:'150,120,70',af:.5});}])],
 treant:['Wurzelhieb','Wurzeln laufen in einer Reihe auf dich zu.',20,210,S(1.8,[0,m=>{const a=toP(m);face(m,a);act(m,'stomp',.6,.5);chain(m,a,6,{mul:.75,root:.4,c:'130,190,80'});}])],
 reaper:['Sensenbogen','Ein sehr weiter Schwung. Ganz nah an ihm vorbeigehen.',0,130,S(1.8,[0,m=>{const a=toP(m);face(m,a);act(m,'slashL',.85,.4);A(m,{k:'sec',a,h:1.3,r0:m.r+14,r:m.r+98,t:.85,mul:1.05,c:'90,220,220',fx:()=>slash(m,a,1.3,m.r+94,1)});}])],
 ghost:['Kalte Hand','Eine Geisterhand fährt durch dich hindurch und bremst dich.',30,190,S(1.6,[0,m=>{line(m,'cast',.75,185,26,.75,{slow:1,type:'magic',vis:'dark',c:'180,190,240'});}])],
 wraith:['Schattenkreis','Schatten sammeln sich unter dir und brechen auf.',30,220,S(1.7,[0,m=>{const P=G.P;act(m,'cast',.8,.4);for(let i=0;i<3;i++){const p=i?at(P.x,P.y,i*PI+toP(m),52):[P.x,P.y];A(m,{k:'dot',x:p[0],y:p[1],r:27,t:.75+i*.12,mul:.7,type:'magic',vis:'cloud',col:[.3,.18,.42],c:'150,100,220',af:.5});}}])],
 banshee:['Klageruf','Eine Schallwelle läuft auf dich zu. Durchrollen oder zur Seite.',40,220,S(1.8,[0,m=>{const a=toP(m);face(m,a);act(m,'howl',.65,.5);A(m,{k:'sec',a,h:.42,r:120,t:.65,mul:0,af:.05,c:'190,160,255',fx:()=>wave(m,a,.42,230,{life:.95,mul:.75*DMG,type:'magic',slow:1,c:'190,160,255',wc:[1,.8,1.5]})});}])],
 irrlicht:['Lichtblitz','Leuchtet auf und entlädt sich rundum.',0,85,S(1.4,[0,m=>{ring(m,'cast',.7,0,56,.75,{type:'magic',slow:1,vis:'cloud',col:[.9,1.5,1.3],c:'160,255,225',af:.4});}])],
 glutgeist:['Glutring','Ein Feuerring entsteht um dich. Drinnen stehen bleiben oder früh hinaus.',30,180,S(2.3,[0,m=>{const P=G.P;act(m,'cast',.8,.6);fireRing(m,P.x,P.y,66,6,{t:.85,life:1.1,mul:.4*DMG,cd:.9,w:22});}])],
 irrjaeger:['Fanglicht','Ein Lichtkreis zieht dir langsam nach und schnappt dann zu.',40,240,S(2,[0,m=>{const P=G.P;act(m,'cast',1.1,.4);A(m,{k:'dot',x:P.x,y:P.y,r:32,t:1.1,mul:.8,type:'magic',root:.5,vis:'pillar',col:[.8,1.7,1],c:'150,255,190',up:(h,dt)=>{if(h.live||h.t<.4)return;const dx=G.P.x-h.x,dy=G.P.y-h.y,d=Math.hypot(dx,dy)||1,v=Math.min(d,75*dt);h.x+=dx/d*v;h.y+=dy/d*v;}});}])],
 dornhirsch:['Geweihstoß','Wirft das Geweih hoch und schleudert dich weg.',0,85,S(1.5,[0,m=>{cone(m,'gore',.7,.75,48,.85,{knock:.16});}])],
 buffalo:['Hufstampfer','Bäumt sich auf und stampft. Weg von den Vorderhufen.',0,100,S(1.7,[0,m=>{const a=toP(m),p=at(m.x,m.y,a,m.r+22);face(m,a);act(m,'rear',.8,.4);A(m,{k:'dot',x:p[0],y:p[1],r:50,t:.8,mul:1.05,knock:.1,fx:h=>{thud(h.x,h.y,.2);dust(h.x,h.y,10,140);}});}])],
 schrecke:['Stampfsprung','Springt sehr hoch und landet auf deiner Stelle.',50,220,S(1.8,...jump(0,1,38,.9,{far:230,j:.8}))],
 guerteltier:['Panzerprall','Rollt sich ein und prallt zweimal ab.',50,200,S(2.3,...rush(0,.6,190,.6,{pose:'roll',over:70}),...rush(1,.5,190,.6,{pose:'roll',over:70}))],
 // Tierarten der anderen Reiche, die sich nur Werte mit einer Art aus Aldmark teilen (Art_Gestalt)
 rat_beetle:['Hornstoß','Senkt den Kopf und hebelt dich mit dem Horn weg. Seitlich stehen.',0,75,S(1.4,[0,m=>{cone(m,'gore',.65,.5,38,.85,{knock:.13});}])],
 rat_leech:['Festsaugen','Richtet sich auf, schnellt vor und hält dich kurz fest.',20,130,S(1.5,...rush(0,.65,120,.65,{pose:'bite',over:4,d:.13,root:.4}))],
 boar_turtle:['Schnapphals','Zieht den Kopf ein und schnappt dann überraschend weit nach vorn.',0,95,S(1.6,[0,m=>{line(m,'bite',.8,m.r+74,28,1.05);}])],
 rabbit_toad:['Zungenschuss','Bläst die Kehle auf und zieht dich mit der Zunge heran. Seitlich ausweichen.',30,190,S(1.5,[0,m=>{const a=toP(m);line(m,'shot',.75,178,20,.55,{knock:.17,ka:a+PI,vis:'tongue',af:.4,c:'235,130,140'});}])],
 boar_lizard:['Schwanzhieb','Dreht sich um und fegt dich mit dem Schwanz weg.',0,95,S(1.6,[0,m=>{cone(m,'spin',.7,1.4,58,.8,{knock:.1});}])],
 kobold_ghost:['Windhose','Dreht sich immer schneller und fegt dann über dich hinweg. Zur Seite gehen, der Sand bremst.',30,190,S(2,...rush(0,.75,210,.7,{pose:'spin',fly:1,over:80,d:.38,slow:1,trail:tail({mul:0,c:'225,195,130',col:[.88,.74,.48]})}))],
 wolf_croc:['Todesschnapper','Liegt still, dann schießt der Kiefer vor. Nicht vor dem Maul stehen.',0,130,S(1.7,[0,m=>{line(m,'bite',.8,m.r+92,34,1.05,{fx:()=>lunge(m,toP(m),Math.max(0,Math.min(44,G.ATK.distP(m)-m.r-8)))});}])],
 wasp_vulture:['Flügelschlag','Bläst dich mit den Flügeln weg.',0,110,S(1.5,[0,m=>{cone(m,'wings',.6,.7,82,.35,{knock:.18,vis:'cloud',col:[.8,.75,.65],af:.4,c:'225,215,190'});}])]};
// Zunge der Kröte: schnellt aus dem Maul und wieder zurück
VIS.tongue=(h,add)=>{if(h.live!==2)return;const e=Math.sin(Math.min(1,h.lt/h.af)*PI),q=mund(h.m),x=q?q[0]:h.x,y=q?q[1]:h.y,z=q?q[2]:12,L=Math.max(6,(h.len-14)*e),c=at(x,y,h.a,L/2),s=at(x,y,h.a,L);add('d',c[0],c[1],z,h.a,L,2.4,[.88,.36,.42],0);add('o',s[0],s[1],z,3.6,[.95,.45,.5],0);};

// ===================== 4) Fernkampf: abwechselnde Schüsse =====================
// Ein Schuss mit Ablenkwinkel; ex setzt Aussehen und Flugverhalten
function fire1(m,off,s,ex){const a=toP(m)+(off||0);G.BX.shoot(m,Math.cos(a),Math.sin(a),s);const p=G.proj[G.proj.length-1];if(p){p.sty=BY[m.type];Object.assign(p,ex);p.age=0;}return p;}
const sh=(m,k)=>Object.assign({},m.t.shot,k);
const fan=(offs,k,ex)=>m=>{for(const o of offs)fire1(m,o,sh(m,k),ex);};
const seq=(n,gap,k,ex,off)=>m=>({sig:{dur:n*gap+.35,steps:[...Array(n)].map((_,i)=>[i*gap,()=>{face(m,toP(m));act(m,'shot',.05,.12);fire1(m,off?off(i):0,sh(m,k),ex);}])}});
const drop=(n,r,t,spread,o)=>m=>({sig:{dur:t+.35,steps:[[0,()=>{face(m,toP(m));act(m,'shot',.25,.35);const P=G.P;for(let i=0;i<n;i++){const p=i?at(P.x,P.y,i*2.4+rnd(0,1),spread):[P.x,P.y];lob(m,p[0],p[1],r,t+i*.13,(o.mul||.7)*DMG,Object.assign({},o,{mul:(o.mul||.7)*DMG}));}}]]}});
const RG={
 archer:['Doppelpfeil','Schießt manchmal zwei Pfeile kurz nacheinander.',[0,seq(2,.28,{mul:.6})]],
 legarch:['Pfeilregen','Schießt manchmal hoch in die Luft, dann fallen drei Pfeile herab.',[0,drop(3,24,1,48,{obj:'arrow',hi:150,mul:.85,c:'200,210,235'})]],
 skarcher:['Knochenfächer','Legt manchmal drei Knochenpfeile gleichzeitig auf.',[0,fan([-.24,0,.24],{mul:.75,spd:300})]],
 centaur:['Schüsse im Galopp','Verschießt im Lauf drei schnelle Pfeile.',[0,0,seq(3,.2,{mul:.6},0,i=>(i-1)*.12)]],
 shaman:['Giftgeist','Sein grüner Zauber dreht dir träge nach.',[0,m=>{fire1(m,0,sh(m,{spd:165}),{hom:1.1,r:9});}]],
 runenwirker:['Runenfalle','Zeichnet manchmal eine Rune unter dich, die kurz darauf zündet.',[0,m=>({sig:{dur:1.4,steps:[[0,()=>{const P=G.P;face(m,toP(m));act(m,'cast',.9,.3);A(m,{k:'dot',x:P.x,y:P.y,r:38,t:.95,mul:1,type:'magic',c:'192,123,255',vis:'pillar',col:[1.1,.6,1.7],af:.4});}]]}})]],
 gjall:['Feuertropfen','Lässt brennende Tropfen in weitem Bogen fallen.',[0,drop(3,28,1.05,62,{obj:'fire',burn:1,mul:.85,hi:120,c:'255,130,40',fx:h=>dust(h.x,h.y,9,120,'#ff8a2a')})]],
 witch:['Gifttrank','Wirft manchmal eine Flasche, die eine Giftpfütze hinterlässt.',[0,m=>({sig:{dur:1.3,steps:[[0,()=>{const P=G.P;face(m,toP(m));act(m,'shot',.25,.3);lob(m,P.x,P.y,32,.9,.5*DMG,{obj:'potion',col:[.6,1.3,.25],poison:1,c:'150,215,70',fx:h=>{dust(h.x,h.y,8,110,'#9cff3b');puddle(m,h.x,h.y,34,2.4,{poison:1,slow:0,c:'150,215,70',col:GREEN});}});}]]}})]],
 imp:['Dreierfeuer','Wirft manchmal drei kleine Feuerbälle im Fächer.',[0,fan([-.3,0,.3],{mul:.75,spd:220},{r:5})]],
 wyrmling:['Kleiner Feueratem','Kommst du nah heran, speit er kurz Feuer.',[0,m=>distP(m)>170?0:({sig:{dur:1.6,steps:[[0,()=>{const a=toP(m);face(m,a);act(m,'breath',.65,.6);A(m,{k:'sec',a,h:.32,r:190,t:.65,life:.45,once:1,mul:1,burn:1,c:'255,130,40',vis:'breath',mz:16});}]]}})]],
 kobold:['Steinhagel','Wirft manchmal drei Steine nacheinander in hohem Bogen.',[0,drop(3,23,.85,44,{obj:'rock',mul:.8,c:'190,170,140'})]],
 greydwarf:['Großer Brocken','Hebt manchmal einen großen Stein und wirft ihn hoch.',[0,0,drop(1,42,1.15,0,{obj:'rock',mul:.95,hi:120,c:'190,170,140',fx:h=>{thud(h.x,h.y,.15);dust(h.x,h.y,12,150);}})]],
 pilzling:['Sporenwolke','Pustet eine langsame Wolke, die kurz stehen bleibt.',[0,m=>{fire1(m,0,sh(m,{spd:190,mul:.7}),{sty:'spore',r:15,drag:1.1});}]],
 harpy:['Federfächer','Wechselt zwischen Windsicheln und fünf Federn.',[0,fan([-.4,-.2,0,.2,.4],{c:'#8a6ab0',mul:.6,spd:250},{sty:'feather',r:5})]],
 thornvine:['Dornensalve','Verschießt drei Dornen dicht hintereinander.',[0,seq(3,.22,{mul:.5},0,i=>(i-1)*.15)]],
 icewitch:['Splitternder Zapfen','Ihr Eiszapfen zerspringt unterwegs in drei Teile.',[0,m=>{fire1(m,0,sh(m,{spd:210}),{r:9,split:.45});}]],
 necro:['Verfolgender Schädel','Schickt einen Schädel, der dir träge folgt. Im Bogen ausweichen.',[0,m=>{fire1(m,0,sh(m,{spd:175}),{hom:1.25,r:9});}]],
 wisp:['Tanzende Lichter','Zwei Lichter schlängeln sich auf dich zu.',[0,m=>{for(const w of [0,PI])fire1(m,0,sh(m,{spd:200,mul:.7}),{wav:95,wp:w});}]],
 phoenix:['Glutfedern','Verstreut drei brennende Federn in weitem Bogen.',[0,fan([-.35,0,.35],{mul:.75,spd:260},{sty:'fire',r:5}),drop(2,30,.95,58,{obj:'fire',burn:1,mul:.6,hi:110,c:'255,150,50'})]]};

// ===================== 5) Einbau =====================
// Steht der Gegner zu dicht dran, springt er vorher einen Satz zurück (auch das ist eine Ankündigung)
const BACK=.42;
const base=(m,s,min)=>{const b=distP(m)<min-4?BACK:0,out=Object.assign({},s,{dur:s.dur+b});out.steps=s.steps.map(([t,f])=>[t+b,()=>f(m)]);
 if(b)out.steps.unshift([0,()=>{let a=toP(m)+PI,p=null;for(const o of [0,.7,-.7,1.3,-1.3]){const q=reach(m,a+o,min+14-distP(m)*.6,FLYER.has(m.type));if(Math.hypot(q[0]-m.x,q[1]-m.y)>18){p=q;break;}}face(m,toP(m));act(m,'hop',.1,.25);if(p)move(m,p[0],p[1],.3,.16);}]);return out;};
const FLYER=new Set(['wasp','bat','griffin','geier','aaskraehe','muecken','ghost','wraith','banshee','irrlicht','glutgeist','irrjaeger']);
for(const k in NV){const [n,tip,a,b,go]=NV[k];G.SIG['n_'+k]={tip:[n,tip],min:a,max:b,go:m=>base(m,go(m),a)};}
G.SIG.n_shot={tip:['',''],go:m=>m._ns};
G.normAtk=k=>(NV[k]||RG[k]||null);
const busy=()=>{let n=0;for(const q of G.mons)if(q.sg&&!q.boss&&!q.dead)n++;return n;};
// Schuss eines Fernkämpfers: der Reihe nach normaler und besonderer Schuss
G.shotDo=(m,dx,dy)=>{if(m.boss)return false;const R=RG[m.type],L=R&&R[2];m._rn=(m._rn==null?Math.floor(Math.random()*4):m._rn)+1;const f=L&&L[m._rn%L.length];if(!f){fire1(m,0,m.t.shot);return true;}
 const r=f(m);if(r===0){fire1(m,0,m.t.shot);return true;}if(r&&r.sig){if(busy()>=GLEICHZEITIG){fire1(m,0,m.t.shot);return true;}m._ns=r.sig;G.sigDo(m,'n_shot');}return true;};
const pre0=G.v58Pre,frame0=G.v58Frame;
G.v58Pre=(m,dt)=>{if(pre0&&pre0(m,dt))return true;if(m.boss||m.sg||!m.aggro||m.evade||m.flee||m.st||m.wind>0||m.swing>0||G.P.dead)return false;const ar=G.SIG['n_'+m.type+'_'+m.shape]?m.type+'_'+m.shape:m.type,N=G.SIG['n_'+ar];if(!N)return false;
 if(m._nv==null)m._nv=rnd(.5,3);m._nv-=dt;if(m._nv>0)return false;const d=distP(m);if(d>N.max)return false;if(busy()>=GLEICHZEITIG){m._nv=rnd(.4,1.1);return false;}
 m._nv=rnd(PAUSE[0],PAUSE[1]);if(m.skCd!=null)m.skCd=Math.max(m.skCd,1.5);return!!G.sigDo(m,'n_'+ar);};
G.v58Frame=dt=>{for(const m of G.mons)if(m.sg&&!m.boss&&(m.stunT>0||m.dead)){for(const h of G.haz)if(h.m===m&&h.live===0)h.gone=1;G.sigStop(m);m.act=null;}if(frame0)frame0(dt);fly(dt);};
})();
