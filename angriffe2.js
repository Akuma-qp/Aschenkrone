// Aschenkrone · angriffe2.js: eigene Fähigkeiten für die zweite Boss-Gruppe.
// Borst, Ursus, Brokk, Asterion, Severin und der Schwarze Ritter teilten sich vorher Ansturm, Beben, Rundschlag und Hiebfolge.
// Baut auf G.ATK und G.sigAdd aus angriffe.js auf und stellt Helfer für angriffe3.js und angriffe4.js bereit.
(function(){'use strict';
if(!G.ATK||!G.sigAdd)return;
const sfx=(...a)=>G.sfx&&G.sfx(...a),{haz,act,face,toP,distP,reach,move,lunge,shake,slash,thud,dust}=G.ATK,TAU=Math.PI*2,rnd=(a,b)=>a+Math.random()*(b-a);
// Gemeinsame Stellschrauben: Vorwarnzeit und Schaden aller Fähigkeiten in angriffe2.js bis angriffe4.js
const WARN=1,DMG=1;
const area=(m,o)=>haz(m,Object.assign({},o,{t:o.t*WARN,mul:(o.mul==null?1:o.mul)*DMG}));
// Bahn mit Mittelpunkt statt Startpunkt
const strip=(m,x,y,a,len,o)=>area(m,Object.assign({k:'line',x:x-Math.cos(a)*len/2,y:y-Math.sin(a)*len/2,a,len},o));
const STONE='190,170,140',STEEL='200,210,235',NIGHT='150,90,230',EARTH='200,140,70';

// ---------- Effekte ----------
const VIS={
 // Steinspitzen entlang einer Bahn
 wall(h,add){if(h.live<1)return;const up=h.live===2?Math.sin(Math.min(1,h.lt/h.af)*Math.PI):1,n=Math.max(3,Math.round(h.len/24));
  for(let i=0;i<n;i++){const u=(i+.5)/n*h.len,q=G.h2(i,Math.floor(h.seed*31),3),v=(q-.5)*h.w*.35;add('s',h.x+Math.cos(h.a)*u-Math.sin(h.a)*v,h.y+Math.sin(h.a)*u+Math.cos(h.a)*v,(34+q*22)*up,h.w*.36,(q-.5)*.3,(.5-q)*.3,q>.5?(h.col||[.5,.46,.4]):(h.col?h.col.map(c=>c*.78):[.4,.37,.33]));}},
 // Pfeile, die in der Bahn stecken bleiben
 arrows(h,add){if(h.live<1)return;const al=h.live===2?1-h.lt/h.af:1,n=Math.max(4,Math.round(h.len/20));
  for(let i=0;i<n;i++){const u=(i+.5)/n*h.len,q=G.h2(i,Math.floor(h.seed*31),5),v=(q-.5)*h.w*.8;add('s',h.x+Math.cos(h.a)*u-Math.sin(h.a)*v,h.y+Math.sin(h.a)*u+Math.cos(h.a)*v,26*Math.min(1,al*2),2.2,.25,-.2,[.5,.36,.2]);}},
 // rollender Fels
 rock(h,add){if(h.live!==1)return;const r=h.r*.62;for(let i=0;i<7;i++){const a=i/7*TAU+h.lt*5,d=i?r*.45:0;add('s',h.x+Math.cos(a)*d,h.y+Math.sin(a)*d,r*(i%2?1.25:1.6),r*.72,Math.cos(a)*.35,Math.sin(a)*.35,i%2?[.42,.39,.35]:[.52,.48,.42]);}},
 // violette Klingenbahn
 dark(h,add){if(h.live<1)return;const al=h.live===2?1-h.lt/h.af:1;add('k',h.x,h.y,h.a,h.len,30*al,7,[.7,.25,1.5],.45*al);add('k',h.x,h.y,h.a,h.len,16*al,3,[1.5,1.1,2],.8*al);}};
// angriffe3.js und angriffe4.js nutzen dieselben Helfer und tragen ihre Effekte in VIS ein
Object.assign(G.ATK,{area,strip,VIS});
const fx0=G.hazFx;G.hazFx=h=>{const f=VIS[h.vis];if(!f)return fx0(h);const out=[];f(h,(...p)=>{out.push(p);});return out;};

const SIG={
 // --- Eisenkeiler Borst ---
 zickzack:{n:'Zickzack-Sturm!',tip:['Zickzack-Sturm','Alle Bahnen erscheinen gleich zu Beginn. Merk dir die Lücken, dann stürmt er sie der Reihe nach ab.'],go:m=>{
  const N=m.enraged?5:4,steps=[],pts=[];steps.push([0,()=>{const a=toP(m),side=Math.random()<.5?1:-1;let x=m.x,y=m.y;act(m,'dash',.9,.2);face(m,a);const x0=m.x,y0=m.y;
   for(let i=0;i<N;i++){const b=Math.atan2(G.P.y-y,G.P.x-x)+(i%2?0:side*.45);m.x=x;m.y=y;const p=reach(m,b,250),L=Math.max(40,Math.hypot(p[0]-x,p[1]-y));area(m,{k:'line',x,y,a:b,len:L,w:m.r*2+8,t:.95+i*.5,life:.18,once:1,mul:1.05,knock:.1,c:EARTH});pts.push([p[0],p[1],b]);x=p[0];y=p[1];}m.x=x0;m.y=y0;}]);
  for(let i=0;i<N;i++)steps.push([.95*WARN+i*.5,()=>{const p=pts[i];face(m,p[2]);act(m,'dash',.01,.4);move(m,p[0],p[1],.3,.05);dust(m.x,m.y,8,120,'#6a5236');G.ATK.shake(.12);}]);
  return{dur:.95*WARN+N*.5+.7,steps};}},
 wuehlen:{n:'Erdwühler!',tip:['Erdwühler','Reißt mit den Hauern drei Furchen auf, die nacheinander aufbrechen. Zwischen zwei Furchen stehen bleiben.'],go:m=>{
  const a=toP(m),lanes=m.enraged?[-.75,-.37,0,.37,.75]:[-.5,0,.5],steps=[[0,()=>{face(m,a);act(m,'rear',.6,.5);}],[.6,()=>thud(m.x,m.y,.3)]];
  for(let i=0;i<7;i++)steps.push([.25+i*.13,()=>{for(const o of lanes){const d=m.r+34+i*42;area(m,{k:'dot',x:m.x+Math.cos(a+o)*d,y:m.y+Math.sin(a+o)*d,r:20+i*2,t:.6,mul:.9,c:EARTH,vis:'roots',af:.6,fx:h=>dust(h.x,h.y,4,90,'#6a5236')});}}]);
  return{dur:2.4,steps};}},

 // --- Ursus der Alte ---
 erdstampfer:{n:'Erdstampfer!',tip:['Erdstampfer','Drei Ringe von innen nach außen. Lauf nach dem ersten Schlag nach innen, dort ist es dann sicher.'],go:m=>{
  const R=[[0,95],[95,180],[180,270]],ring=(i,t)=>()=>{act(m,'stomp',t,.3);area(m,{k:'sec',h:Math.PI,r0:R[i][0],r:R[i][1],t,mul:1.2,knock:i?0:.12,c:EARTH,fx:()=>{thud(m.x,m.y,.35);const n=10+i*6,d=(R[i][0]+R[i][1])/2;for(let q=0;q<n;q++)dust(m.x+Math.cos(q/n*TAU)*d,m.y+Math.sin(q/n*TAU)*d,2,120,'#7a6246');}});};
  const steps=[[0,ring(0,.85)],[.9,ring(1,.65)],[1.6,ring(2,.65)]];if(m.enraged)steps.push([2.3,ring(1,.6)],[2.95,ring(0,.6)]);
  return{dur:m.enraged?4:2.8,steps};}},
 umarmung:{n:'Bärenumarmung!',tip:['Bärenumarmung','Springt heran, dann schließen sich die Pranken von beiden Seiten. Nach hinten weg oder dicht hinter ihn.'],go:m=>{
  return{dur:2.8,steps:[[0,()=>{const a=toP(m),p=reach(m,a,Math.max(0,Math.min(260,distP(m)-60)));face(m,a);act(m,'hop',.3,.3);m.sg.pt=p;}],[.3,()=>move(m,m.sg.pt[0],m.sg.pt[1],.4,.35)],
   [.75,()=>{const a=toP(m);m.sg.a=a;face(m,a);thud(m.x,m.y,.2);act(m,'rear',.8,.5);for(const s of [-1,1])area(m,{k:'sec',a:a+s*1.45,h:.42,r:175,t:.7,life:.45,once:1,mul:1,c:EARTH,up:(h,dt)=>{if(h.live===1)h.a-=s*2.3*dt;}});}],
   [1.45,()=>{slash(m,m.sg.a+.7,.8,165,1);slash(m,m.sg.a-.7,.8,165,-1);}],[1.75,()=>{act(m,'bite',.35,.4);area(m,{k:'sec',a:m.sg.a,h:.5,r:135,t:.35,mul:1.3,c:'255,70,40',fx:()=>{lunge(m,m.sg.a,24);shake(.25);}});}]]};}},

 // --- Steintroll Brokk ---
 felsrollen:{n:'Rollender Fels!',tip:['Rollender Fels','Stößt Felsen an, die immer schneller werden. Seitlich aus der Bahn gehen, am Ende zerspringen sie.'],go:m=>{
  const N=m.enraged?3:2,steps=[];for(let i=0;i<N;i++)steps.push([i*.8,()=>{const a=toP(m);face(m,a);act(m,'smash',.65,.3);area(m,{k:'line',a,len:400,w:66,t:.65,mul:0,af:.05,c:STONE,fx:()=>{thud(m.x,m.y,.2);
    area(m,{k:'dot',x:m.x+Math.cos(a)*m.r,y:m.y+Math.sin(a)*m.r,r:33,t:.01,life:1.35,once:1,mul:1.25,knock:.14,ka:a,c:STONE,vis:'rock',up:(h,dt)=>{if(h.live!==1)return;const v=(150+h.lt*260)*dt,x=h.x+Math.cos(a)*v,y=h.y+Math.sin(a)*v,end=h.lt+dt>=h.life||!G.canMove(x,y,8);if(!end){h.x=x;h.y=y;return;}
     h.lt=h.life;thud(h.x,h.y,.25);dust(h.x,h.y,18,190,'#8a8074');for(let q=0;q<5;q++){const b=q/5*TAU+a;area(m,{k:'dot',x:h.x+Math.cos(b)*62,y:h.y+Math.sin(b)*62,r:26,t:.4,mul:.7,c:STONE,fx:s=>dust(s.x,s.y,5,90,'#8a8074')});}}});}});}]);
  return{dur:N*.8+1.6,steps};}},
 splitter:{n:'Splitterhagel!',tip:['Splitterhagel','Brocken schlagen ein und bersten danach über Kreuz. Schräg neben einen Brocken stellen.'],go:m=>{
  return{dur:3,steps:[[0,()=>{act(m,'howl',.5,.4);const P=G.P,n=m.enraged?4:3,o=Math.random()*TAU;for(let i=0;i<n;i++){const d=i?125:0,x=P.x+Math.cos(o+i*TAU/(n-1))*d,y=P.y+Math.sin(o+i*TAU/(n-1))*d;
    area(m,{k:'dot',x,y,r:40,t:.95+i*.12,mul:1.1,c:STONE,af:.4,fx:h=>{thud(h.x,h.y,.2);dust(h.x,h.y,12,150,'#8a8074');for(const q of [0,Math.PI/2])strip(m,x,y,q+i*.4,230,{w:26,t:.75,mul:.9,c:STONE,vis:'wall',af:.5});}});}}],[.9,()=>act(m,'stomp',.8,.4)]]};}},

 // --- Asterion, König des Labyrinths ---
 mauern:{n:'Mauern des Labyrinths!',tip:['Mauern des Labyrinths','Erst brechen Mauern in einer Richtung hervor, dann quer dazu. In den Gang stellen und danach in den nächsten wechseln.'],go:m=>{
  const steps=[],N=m.enraged?3:2;let b=0,c=null;for(let i=0;i<N;i++)steps.push([i*1.05,()=>{const P=G.P;if(!c){c=[P.x,P.y];b=toP(m);}act(m,'stomp',.95,.3);const a=b+i*Math.PI/2,off=i%2?42:0;for(let j=-2;j<=2;j++){const d=j*84+off;strip(m,c[0]-Math.sin(a)*d,c[1]+Math.cos(a)*d,a,430,{w:36,t:.95,mul:1.15,c:STONE,vis:'wall',af:.6,fx:j?null:()=>thud(c[0],c[1],.35)});}}]);
  return{dur:N*1.05+.6,steps};}},
 hornwirbel:{n:'Hornwirbel!',tip:['Hornwirbel','Stürmt durch dich hindurch und wirbelt am Ende herum. Seitlich ausweichen und ihm nicht direkt nachlaufen.'],go:m=>{
  const N=m.enraged?3:2,steps=[];for(let i=0;i<N;i++){const t=i*1.45;steps.push([t,()=>{const a=toP(m),p=reach(m,a,Math.min(360,distP(m)+110)),L=Math.max(50,Math.hypot(p[0]-m.x,p[1]-m.y));face(m,a);act(m,'dash',.6,.25);m.sg.pt=p;area(m,{k:'line',a,len:L,w:m.r*2+10,t:.6,life:.2,once:1,mul:1.15,knock:.14,c:'255,110,60'});
     area(m,{k:'dot',x:p[0],y:p[1],r:112,t:1.15,mul:1.2,c:'255,110,60',fx:h=>{for(const q of [0,2.1,4.2])slash(m,q,1.05,106,1);thud(h.x,h.y,.3);dust(h.x,h.y,14,170);}});}],
    [t+.6*WARN,()=>move(m,m.sg.pt[0],m.sg.pt[1],.24)],[t+.6*WARN+.26,()=>act(m,'spin',.28,.3)]);}
  return{dur:N*1.45+.4,steps};}},

 // --- Feldherr Severin ---
 pfeilreihen:{n:'Schützen, Feuer!',tip:['Schützen, Feuer!','Pfeile gehen in Reihen nieder, erst jede zweite, dann die übrigen. Nach dem ersten Einschlag eine Reihe weiter.'],go:m=>{
  return{dur:m.enraged?3.6:2.6,steps:[[0,()=>{const P=G.P,a=toP(m),x=P.x,y=P.y;face(m,a);act(m,'howl',.5,.5);for(let r=0;r<(m.enraged?3:2);r++)for(let j=-3;j<=3;j++){if(((j+4)&1)!==(r&1))continue;strip(m,x+Math.cos(a)*j*58,y+Math.sin(a)*j*58,a+Math.PI/2,380,{w:54,t:1+r*.9,mul:.95,c:STEEL,vis:'arrows',af:.7,fx:Math.abs(j)<2?h=>G.ATK.thud(x,y,.12):null});}}]]};}},
 ausfall:{n:'Dreifacher Ausfall!',tip:['Dreifacher Ausfall','Drei gezielte Stiche, jeder schneller als der vorige. Erst ausweichen, wenn die Bahn erscheint, danach ist er offen.'],go:m=>{
  const T=m.enraged?[.6,.48,.4,.34]:[.7,.55,.45],steps=[];let t=0;for(const w of T){const t0=t;steps.push([t0,()=>{const a=toP(m),p=reach(m,a,Math.min(210,distP(m)+40));face(m,a);act(m,'sting',w,.2);m.sg.pt=p;area(m,{k:'line',a,len:Math.max(90,Math.hypot(p[0]-m.x,p[1]-m.y)+50),w:38,t:w,mul:1,c:STEEL,fx:()=>{move(m,m.sg.pt[0],m.sg.pt[1],.12);slash(m,a,.25,120,1);}});}]);t+=w*WARN+.24;}
  return{dur:t+.8,steps};}},

 // --- Der Schwarze Ritter ---
 schattenkreuz:{n:'Schattenkreuz!',tip:['Schattenkreuz','Dunkle Klingen kreuzen sich unter dir, dann noch einmal gedreht. In eines der freien Viertel treten.'],go:m=>{
  const N=m.enraged?3:2,steps=[],a0=Math.random()*TAU;for(let i=0;i<N;i++)steps.push([i*.85,()=>{const P=G.P;face(m,toP(m));act(m,i%2?'slashR':'slashL',.8,.3);for(const q of [0,Math.PI/2])strip(m,P.x,P.y,a0+q+i*Math.PI/4,460,{w:40,t:.8,mul:1.05,type:'magic',c:NIGHT,vis:'dark',af:.4,fx:q?null:()=>{sfx('swing',{heavy:1,x:P.x,y:P.y});shake(.15);}});}]);
  return{dur:N*.85+.8,steps};}},
 klingensturm:{n:'Klingensturm!',tip:['Klingensturm','Wirbelt mit der Klinge auf dich zu. Weglaufen, bis er langsamer wird, dann zustechen.'],go:m=>{
  const D=m.enraged?3.2:2.5;return{dur:D+1.6,steps:[[0,()=>{act(m,'spin',.75,D);area(m,{k:'dot',r:100,t:.75,life:D,cd:.6,mul:.7,c:NIGHT,up:h=>{h.x=m.x;h.y=m.y;}});}]],
   upd:(t,dt)=>{const s=t-.75*WARN;if(s<0||s>D)return;const a=toP(m),v=(m.enraged?122:108)*Math.min(1,(D-s)*1.4)*dt;if(distP(m)>20){const p=reach(m,a,12);if(p[0]!==m.x||p[1]!==m.y){m.x+=Math.cos(a)*v;m.y+=Math.sin(a)*v;}}face(m,a);if(Math.floor(s*4)!==Math.floor((s-dt)*4))slash(m,s*9,1.3,96,1);}};}}
};
// abil = Reihenfolge, wild = zusätzlich ab halbem Leben, far = womit der Boss Fliehende einholt
const SETS={
 keiler:{abil:['zickzack','wuehlen','charge'],wild:['wuehlen'],far:'zickzack'},
 ursus:{abil:['umarmung','erdstampfer','quake'],wild:['erdstampfer'],far:'umarmung'},
 brokk:{abil:['felsrollen','slam','splitter'],wild:['splitter'],far:'felsrollen'},
 asterion:{abil:['hornwirbel','mauern','combo'],wild:['mauern'],far:'hornwirbel'},
 severin:{abil:['ausfall','pfeilreihen','summon','cone'],wild:['ausfall'],far:'pfeilreihen'},
 darkknight:{abil:['schattenkreuz','klingensturm','summon','spiral'],wild:['blink'],far:'schattenkreuz'}};
G.sigAdd(SIG,SETS);
})();
