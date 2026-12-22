// Aschenkrone · angriffe3.js: eigene Fähigkeiten für Tiere und Ungeheuer.
// Glibbo, Arachna, Basiliskenkönigin, Sköll, Hrimthur, Zerberus, Mortholz, der Alte im Nebel, Panzerbüffel.
(function(){'use strict';
if(!G.ATK||!G.ATK.area)return;
const {area,strip,VIS,act,face,toP,distP,reach,move,lunge,shake,slash,thud,dust,brood,free}=G.ATK,sfx=(...a)=>G.sfx&&G.sfx(...a),TAU=Math.PI*2,PI=Math.PI,rnd=(a,b)=>a+Math.random()*(b-a);
const SLIME='120,220,90',WEB='225,225,235',VENOM='150,210,60',MOON='170,200,255',ICE='150,220,255',FIRE='255,110,30',ROOT='130,190,80',FOG='170,150,220',DUST='200,160,100';
const at=(x,y,a,d)=>[x+Math.cos(a)*d,y+Math.sin(a)*d],angD=(a,b)=>Math.atan2(Math.sin(a-b),Math.cos(a-b));
const fade=h=>h.live===2?Math.max(0,1-h.lt/h.af):Math.min(1,(h.lt||0)*6+.3),H=(h,i,k)=>G.h2(i,Math.floor(h.seed*31),k);

// ---------- Effekte ----------
// Dornen in einem Kreis, Farbe über h.col (Eis, Knochen, Eisen)
VIS.spikes=(h,add)=>{if(h.live<1)return;const e=fade(h),c=h.col||[.65,.85,1];for(let i=0;i<5;i++){const a=i*1.26+h.seed,d=i?h.r*(.35+H(h,i,3)*.3):0;add('s',h.x+Math.cos(a)*d,h.y+Math.sin(a)*d,h.r*(i?.75:1.25)*(.8+H(h,i,4)*.4)*e,h.r*.2,i?Math.cos(a)*.3:0,i?Math.sin(a)*.3:0,i%2?c.map(v=>v*.8):c);}};
// Dornen in einem Fächer
VIS.shards=(h,add)=>{if(h.live<1)return;const e=fade(h),c=h.col||[.65,.85,1],n=Math.max(2,Math.round(h.h*(h.r0+h.r)/34)),d=(h.r0+h.r)/2;for(let i=0;i<n;i++){const a=h.a-h.h+(i+.5)/n*h.h*2,q=H(h,i,5),dd=d+(q-.5)*(h.r-h.r0)*.5;add('s',h.x+Math.cos(a)*dd,h.y+Math.sin(a)*dd,(36+q*26)*e,10,Math.cos(a)*.3,Math.sin(a)*.3,q>.5?c:c.map(v=>v*.8));}};
// Pfütze oder Dunst, Farbe über h.col
VIS.cloud=(h,add)=>{if(h.live<1)return;const e=fade(h),c=h.col||[.4,.75,.25],t=G.time,sec=h.k==='sec',n=sec?18:7;for(let i=0;i<n;i++){const q=(t*.5+H(h,i,3))%1;let x,y;if(sec){const a=h.a+(H(h,i,5)-.5)*h.h*1.8,d=h.r0+20+H(h,i,7)*(h.r-h.r0-24);x=h.x+Math.cos(a)*d;y=h.y+Math.sin(a)*d;}else{const a=i/n*TAU+t*.4,d=i?h.r*.6*H(h,i,5):0;x=h.x+Math.cos(a)*d;y=h.y+Math.sin(a)*d;}add('b',x,y,6+q*14,(sec?24:h.r*.42)*(.6+.4*Math.sin(q*PI)),c,.55*(1-q*.6)*e);}};
// Spinnfaden
VIS.thread=(h,add)=>{if(h.live<1)return;add('k',h.x,h.y,h.a,h.len,9,2.5,[1.3,1.3,1.4],.85*fade(h));};

// Feuerwand aus kurzen Stücken rund um einen Punkt, skip = offene Stücke
function fireRing(m,x,y,R,n,o,skip){const L=2*R*Math.sin(PI/n);for(let i=0;i<n;i++){if(skip&&skip(i))continue;const a=(i+.5)/n*TAU,p=at(x,y,a,R*Math.cos(PI/n));strip(m,p[0],p[1],a+PI/2,L,Object.assign({w:30,t:.9,life:3,cd:.8,mul:.5,type:'magic',burn:1,c:FIRE,vis:'flames'},o));}}
G.ATK.fireRing=fireRing;G.ATK.at=at;
const wave=(m,a,h,v,o)=>area(m,Object.assign({k:'sec',a,h,r0:m.r,r:m.r+30,t:.01,life:320/v,once:1,mul:.85,vis:'wave',up:(q,dt)=>{q.r0+=v*dt;q.r+=v*dt;}},o));
G.ATK.wave=wave;

const SIG={
 // --- Schleimkönig Glibbo ---
 huepfer:{n:'Platschsprung!',tip:['Platschsprung','Hüpft dreimal auf dich zu und hinterlässt Schleim, der dich bremst. Nach dem dritten Sprung ist er platt und wehrlos.'],go:m=>{
  const N=m.enraged?4:3,steps=[];for(let i=0;i<N;i++){const t=i*.95;steps.push([t,()=>{const a=toP(m),p=reach(m,a,Math.min(210,distP(m)),1);face(m,a);act(m,'hop',.3,.35);m.sg.pt=p;area(m,{k:'dot',x:p[0],y:p[1],r:66+i*8,t:.78,mul:1.05,c:SLIME,fx:h=>{thud(h.x,h.y,.25);dust(h.x,h.y,14,160,'#8fd45a');area(m,{k:'dot',x:h.x,y:h.y,r:h.r*.8,t:.01,life:3.2,cd:.9,mul:.25,slow:1,c:SLIME,vis:'cloud',col:[.35,.75,.2]});}});}],[t+.32,()=>move(m,m.sg.pt[0],m.sg.pt[1],.46,.6)]);}
  return{dur:N*.95+1,steps};}},
 schleimring:{n:'Schleimkranz!',tip:['Schleimkranz','Schleimbatzen landen im Kreis um dich, dann platscht ein großer in die Mitte. Durch die Lücke im Kranz hinaus.'],go:m=>({dur:2.8,steps:[[0,()=>{face(m,toP(m));act(m,'rear',.6,.5);const P=G.P,x=P.x,y=P.y,o=rnd(0,TAU),n=9;for(let i=0;i<n-2;i++){const p=at(x,y,o+i/n*TAU,112);area(m,{k:'dot',x:p[0],y:p[1],r:36,t:.8+i*.05,life:1.7,cd:.9,mul:.5,slow:1,c:SLIME,vis:'cloud',col:[.35,.75,.2],fx:h=>dust(h.x,h.y,5,90,'#8fd45a')});}
   area(m,{k:'dot',x,y,r:82,t:1.9,mul:1.3,poison:1,c:'180,240,90',fx:h=>{thud(x,y,.35);dust(x,y,24,200,'#8fd45a');}});}],[1.3,()=>act(m,'smash',.55,.4)]]})},

 // --- Spinnenkönigin Arachna ---
 netz:{n:'Das große Netz!',tip:['Das große Netz','Spinnt ein Netz über den ganzen Boden. Zwischen den Fäden bist du sicher, wer einen Faden berührt, klebt fest.'],go:m=>({dur:2.4,steps:[[0,()=>{act(m,'howl',1.1,.5);const n=m.enraged?8:6,o=toP(m)+PI/n;for(let i=0;i<n;i++)area(m,{k:'line',a:o+i/n*TAU,len:340,w:20,t:1.15,life:.7,once:1,mul:.8,root:.9,c:WEB,vis:'thread'});
   for(const R of [125,235])for(let i=0;i<n;i++){const a=o+(i+.5)/n*TAU,p=at(m.x,m.y,a,R*Math.cos(PI/n));strip(m,p[0],p[1],a+PI/2,2*R*Math.sin(PI/n),{w:18,t:1.15,life:.7,once:1,mul:.8,root:.9,c:WEB,vis:'thread'});}}],[1.15,()=>sfx('swing',{heavy:1,x:m.x,y:m.y})]]})},
 speerbeine:{n:'Speerbeine!',tip:['Speerbeine','Sticht mit den Beinen schnell von einer Seite zur anderen. Gegen die Stichrichtung an ihr vorbeilaufen.'],go:m=>{const a=toP(m),d=Math.random()<.5?1:-1,N=m.enraged?10:8,steps=[];
  for(let i=0;i<N;i++)steps.push([i*.16,()=>{const b=a+d*(i/(N-1)-.5)*2;face(m,b);act(m,i%2?'clawL':'clawR',.12,.12);area(m,{k:'line',a:b,len:205,w:34,t:.6,mul:.85,poison:1,c:VENOM,fx:h=>{const p=at(m.x,m.y,b,170);dust(p[0],p[1],5,110,'#5a4a3a');slash(m,b,.14,195,d);}});}]);
  return{dur:N*.16+1.1,steps};}},

 // --- Basiliskenkönigin ---
 blick:{n:'Versteinernder Blick!',tip:['Versteinernder Blick','Ihr Blick folgt dir träge. Kurz vor dem Aufblitzen zur Seite aus dem Kegel laufen, sonst erstarrst du.'],go:m=>({dur:2.3,steps:[[0,()=>{m.sg.a=toP(m);act(m,'breath',1.35,.5);area(m,{k:'sec',a:m.sg.a,h:.36,r:390,t:1.35,mul:1,type:'magic',root:1.3,c:VENOM,af:.4,vis:'cloud',col:[.8,1.1,.3],up:(h,dt)=>{if(h.live||h.t<.3)return;const q=angD(toP(m),h.a);h.a+=Math.max(-.75*dt,Math.min(.75*dt,q));m.sg.a=h.a;},fx:()=>{shake(.3);sfx('boom',{x:m.x,y:m.y});}});}]],upd:()=>face(m,m.sg.a)})},
 giftgasse:{n:'Giftgasse!',tip:['Giftgasse','Giftwolken links und rechts lassen nur eine Gasse frei, durch die sie gleich zubeißt. Erst hinein, dann schnell zurück.'],go:m=>{const a=toP(m);return{dur:3,steps:[[0,()=>{face(m,a);act(m,'breath',.8,.4);for(const s of [-1,1])area(m,{k:'sec',a:a+s*.98,h:.62,r0:m.r,r:270,t:.8,life:1.5,cd:.7,mul:.45,type:'magic',poison:1,c:VENOM,vis:'cloud',col:[.5,.8,.2]});}],
   [1.2,()=>{act(m,'dash',.85,.4);const p=reach(m,a,190);m.sg.pt=p;area(m,{k:'line',a,len:235,w:84,t:.85,mul:1.4,knock:.12,c:'255,90,40'});}],[2.05,()=>{move(m,m.sg.pt[0],m.sg.pt[1],.16);slash(m,a,.5,130,1);shake(.25);}]]};}},

 // --- Sköll der Mondjäger ---
 mondsicheln:{n:'Mondsicheln!',tip:['Mondsicheln','Schleudert Sicheln aus Mondlicht, immer abwechselnd links und rechts von dir. Zwischen zwei Sicheln hindurchgehen.'],go:m=>{const N=m.enraged?6:4,steps=[];for(let i=0;i<N;i++)steps.push([i*.42,()=>{const a=toP(m)+(i%2?.42:-.42);face(m,toP(m));act(m,i%2?'clawL':'clawR',.3,.12);area(m,{k:'sec',a,h:.34,r:150,t:.42,mul:0,af:.05,c:MOON,fx:()=>{wave(m,a,.34,300,{mul:.9,type:'magic',chill:1,c:MOON});slash(m,a,.5,90,i%2?1:-1);}});}]);return{dur:N*.42+1.1,steps};}},
 frosthatz:{n:'Frosthatz!',tip:['Frosthatz','Rennt einen Eiskreis um dich und springt dann hinein. Raus, bevor sich der Kreis schließt.'],go:m=>{const P=G.P,x=P.x,y=P.y,R=138,d=Math.random()<.5?1:-1,a0=Math.atan2(m.y-y,m.x-x),D=1.5;let k=0;const steps=[[0,()=>{act(m,'dash',.2,1.2);const p=at(x,y,a0,R);if(free(m,p[0],p[1]))move(m,p[0],p[1],.25);}],
   [.3+D,()=>{const a=Math.atan2(y-m.y,x-m.x),p=reach(m,a,Math.hypot(x-m.x,y-m.y),1);face(m,a);act(m,'hop',.35,.4);m.sg.pt=p;area(m,{k:'dot',x:p[0],y:p[1],r:94,t:.8,mul:1.3,chill:1,c:MOON,fx:h=>{thud(h.x,h.y,.35);dust(h.x,h.y,18,180,'#cfe6ff');}});}],[.65+D,()=>move(m,m.sg.pt[0],m.sg.pt[1],.45,.5)]];
  return{dur:D+1.8,steps,upd:t=>{const u=(t-.3)/D;if(u<0||u>1)return;const a=a0+d*u*TAU*.86,p=at(x,y,a,R);if(free(m,p[0],p[1])){face(m,a+d*PI/2);m.x=p[0];m.y=p[1];}while(k<=u*16){const q=at(x,y,a0+d*k/16*TAU*.86,R);k++;area(m,{k:'dot',x:q[0],y:q[1],r:27,t:.3,life:1.9,cd:.9,mul:.5,chill:1,c:ICE,vis:'spikes'});}}};}},

 // --- Hrimthur der Frostriese ---
 eisbruch:{n:'Eisbruch!',tip:['Eisbruch','Eis bricht in versetzten Feldern aus dem Boden, danach in den anderen. Nach dem ersten Knall ein Feld weiter.'],go:m=>{const steps=[],a=toP(m),N=m.enraged?3:2;for(let r=0;r<N;r++)steps.push([r*1,()=>{act(m,'smash',.95,.35);for(let i=0;i<4;i++)for(let j=-2;j<=2;j++){if(((i+j+4)&1)!==(r&1))continue;area(m,{k:'sec',a:a+j*.5,h:.25,r0:50+i*72,r:122+i*72,t:.95,mul:1.1,chill:1,c:ICE,vis:'shards',af:.55});}}],[r+.95,()=>thud(m.x,m.y,.35)]);return{dur:N+.7,steps,upd:()=>face(m,a)};}},
 gletscherhammer:{n:'Gletscherhammer!',tip:['Gletscherhammer','Schlägt eine Spalte in den Boden, aus der seitlich Risse springen. Neben der Spalte zwischen zwei Rissen stehen.'],go:m=>{const a=toP(m);return{dur:2.9,steps:[[0,()=>{face(m,a);act(m,'smash',.95,.6);area(m,{k:'line',a,len:390,w:72,t:.95,mul:1.45,chill:1,c:ICE,vis:'wall',col:[.65,.85,1],af:.7,fx:()=>{thud(m.x,m.y,.5);const n=m.enraged?5:4;for(let i=0;i<n;i++)for(const s of [-1,1]){const p=at(m.x,m.y,a,75+i*82+(s>0?0:41));area(m,{k:'line',x:p[0],y:p[1],a:a+s*PI/2,len:170,w:32,t:.65+i*.08,mul:.9,chill:1,c:ICE,vis:'wall',col:[.7,.9,1],af:.5});}}});}]]};}},

 // --- Zerberus ---
 dreiflammen:{n:'Drei Köpfe, drei Feuer!',tip:['Drei Köpfe, drei Feuer','Die Köpfe speien nacheinander. Wo es zuerst gebrannt hat, ist es danach am sichersten.'],go:m=>{const a=toP(m),o=[-1,0,1].sort(()=>Math.random()-.5);if(m.enraged)o.push(o[0]);return{dur:o.length*.6+1.3,steps:[[0,()=>{act(m,'breath',.8,o.length*.6);m.feuer={t:G.time,o};o.forEach((s,i)=>area(m,{k:'sec',a:a+s*.8,h:.38,r:300,t:.8+i*.6,life:.5,cd:.6,mul:.95,type:'magic',burn:1,c:FIRE,vis:'breath',mz:30,kopf:s+1,fx:()=>shake(.2)}));}]],upd:t=>{const i=Math.max(0,Math.min(o.length-1,Math.floor((t-.6)/.6)));face(m,a+o[i]*.5);}};}},
 hoellenring:{n:'Tor zur Unterwelt!',tip:['Tor zur Unterwelt','Ein Feuerring schließt euch beide ein. Drinnen stürmt er mehrmals auf dich los, also nah an der Mitte bleiben und seitlich ausweichen.'],go:m=>{const steps=[],N=m.enraged?4:3;let cx=0,cy=0;steps.push([0,()=>{const P=G.P;cx=(m.x+P.x)/2;cy=(m.y+P.y)/2;act(m,'howl',.8,.4);sfx('aggro',{type:'wolf',x:m.x,y:m.y});fireRing(m,cx,cy,Math.max(200,distP(m)/2+90),14,{t:1,life:N*.95+.5});}]);
  for(let i=0;i<N;i++)steps.push([1.1+i*.95,()=>{const a=toP(m);let L=0;for(let d=12;d<=Math.min(300,distP(m)+90);d+=12){const p=at(m.x,m.y,a,d);if(Math.hypot(p[0]-cx,p[1]-cy)>185||!free(m,p[0],p[1]))break;L=d;}m.sg.pt=at(m.x,m.y,a,L);face(m,a);act(m,'dash',.5,.25);area(m,{k:'line',a,len:L+45,w:m.r*2,t:.5,life:.18,once:1,mul:1.1,knock:.05,c:'255,70,40'});}],[1.6+i*.95,()=>move(m,m.sg.pt[0],m.sg.pt[1],.2)]);
  return{dur:1.1+N*.95+.7,steps};}},

 // --- Herold Mortholz ---
 samenregen:{n:'Samenregen!',tip:['Samenregen','Samen fallen herab und brechen kurz darauf weit auf. Sofort Abstand von jedem gelandeten Samen halten.'],go:m=>({dur:3,steps:[[0,()=>{act(m,'howl',.6,.6);const P=G.P,n=m.enraged?8:6,o=rnd(0,TAU);for(let i=0;i<n;i++){const p=i?at(P.x,P.y,o+i/(n-1)*TAU,rnd(105,175)):[P.x,P.y];area(m,{k:'dot',x:p[0],y:p[1],r:20,t:.7+i*.07,mul:.6,c:ROOT,fx:h=>{dust(h.x,h.y,4,60,'#4a5a2a');area(m,{k:'dot',x:h.x,y:h.y,r:56,t:1.05,mul:1.1,root:.6,c:ROOT,vis:'roots',af:.7,fx:q=>{if(i%2===0)thud(q.x,q.y,.12);}});}});}}],[1.4,()=>act(m,'stomp',.4,.4)]]})},
 wurzelspirale:{n:'Wurzelspirale!',tip:['Wurzelspirale','Wurzelarme drehen sich vom Stamm nach außen. In der Lücke zwischen zwei Armen mitlaufen.'],go:m=>{const n=m.enraged?5:4,d=Math.random()<.5?1:-1,o=toP(m)+PI/n,steps=[[0,()=>act(m,'stomp',.6,.5)]];for(let i=0;i<9;i++)steps.push([i*.17,()=>{for(let q=0;q<n;q++){const p=at(m.x,m.y,o+q/n*TAU+d*i*.17,m.r+30+i*36);area(m,{k:'dot',x:p[0],y:p[1],r:25,t:.65,life:.35,once:1,mul:.95,root:.5,c:ROOT,vis:'roots',af:.6});}if(i%3===0)sfx('boom',{x:m.x,y:m.y});}]);return{dur:2.9,steps};}},

 // --- Der Alte im Nebel ---
 nebelarme:{n:'Arme aus dem Nebel!',tip:['Arme aus dem Nebel','Arme schlagen von außen durch die Mitte, einer nach dem anderen. Zwischen den Bahnen stehen und in Bewegung bleiben.'],go:m=>{const N=m.enraged?8:6,steps=[[0,()=>act(m,'cast',.9,.5)]];let o=rnd(0,TAU);for(let i=0;i<N;i++)steps.push([i*.24,()=>{const P=G.P;o+=2.4;const p=at(P.x,P.y,o,240);area(m,{k:'line',x:p[0],y:p[1],a:o+PI+rnd(-.15,.15),len:370,w:38,t:.8,mul:.9,type:'magic',c:FOG,vis:'dark',af:.4,fx:()=>sfx('swing',{heavy:1,x:P.x,y:P.y})});}]);return{dur:N*.24+1.3,steps};}},
 nebelviertel:{n:'Der Nebel kriecht!',tip:['Der Nebel kriecht','Nebel füllt zwei gegenüberliegende Viertel, dann die beiden anderen. Im Takt über die Grenze wechseln.'],go:m=>{const N=m.enraged?4:3,steps=[];let c=null,o=0;for(let i=0;i<N;i++)steps.push([i*1.05,()=>{const P=G.P;if(!c){c=[P.x,P.y];o=rnd(0,TAU);}act(m,'cast',.95,.3);for(const s of [0,PI])area(m,{k:'sec',x:c[0],y:c[1],a:o+s+i*PI/2,h:PI/4,r:235,t:.95,mul:1,type:'magic',slow:1,c:FOG,vis:'cloud',col:[.55,.5,.75],af:.5});}],[i*1.05+.95,()=>thud(m.x,m.y,.15)]);return{dur:N*1.05+.6,steps};}},

 // --- Panzerbüffel ---
 stampede:{n:'Stampede!',tip:['Stampede','Breite Bahnen werden der Reihe nach niedergetrampelt. Auf die Seite laufen, die schon dran war.'],go:m=>{const a=toP(m),d=Math.random()<.5?1:-1,N=5,steps=[[0,()=>{face(m,a);act(m,'dash',.9,.5);sfx('aggro',{type:'boar',x:m.x,y:m.y});const P=G.P;m.sg.pt=reach(m,a,Math.min(380,distP(m)+150));for(let i=0;i<N;i++){const p=at(P.x,P.y,a+PI/2,d*(i-2)*66);strip(m,p[0],p[1],a,470,{w:60,t:.9+i*.24,mul:1.1,knock:.1,ka:a,c:DUST,fx:h=>{for(let q=0;q<7;q++){const z=at(h.x,h.y,h.a,q*66+20);dust(z[0],z[1],3,130,'#a08058');}if(i%2===0)thud(h.x,h.y,.2);}});}}],[1.38,()=>move(m,m.sg.pt[0],m.sg.pt[1],.35)]];return{dur:2.9,steps};}},
 hufbeben:{n:'Hufbeben!',tip:['Hufbeben','Druckwellen laufen nach außen, jede hat ihre Lücke an einer anderen Stelle. Lücke suchen oder durchrollen.'],go:m=>{const N=m.enraged?4:3,o=toP(m)+PI,steps=[];for(let i=0;i<N;i++)steps.push([i*.8,()=>{act(m,'stomp',.6,.25);const g=o+i*2.1;area(m,{k:'sec',a:g,h:2.45,r0:m.r,r:m.r+60,t:.6,mul:.6,c:DUST,fx:()=>{thud(m.x,m.y,.3);dust(m.x,m.y,12,180,'#a08058');wave(m,g,2.45,230,{mul:.9,c:DUST,wc:[1.1,.9,.6]});}});}]);return{dur:N*.8+1,steps};}}
};
const SETS={
 slimeking:{abil:['huepfer','schleimring','summon','volley'],wild:['huepfer'],far:'huepfer'},
 arachna:{abil:['speerbeine','netz','leap','summon'],wild:['netz'],far:'netz'},
 basiliskq:{abil:['giftgasse','blick','volley'],wild:['pools'],far:'blick'},
 skoll:{abil:['mondsicheln','frosthatz','blink'],wild:['mondsicheln'],far:'mondsicheln'},
 hrimthur:{abil:['eisbruch','gletscherhammer','rain'],wild:['eisbruch'],far:'gletscherhammer'},
 cerberus:{abil:['dreiflammen','hoellenring','leap'],wild:['dreiflammen'],far:'hoellenring'},
 eldtree:{abil:['wurzelspirale','samenregen','summon','pull'],wild:['wurzelspirale'],far:'samenregen'},
 nebelalter:{abil:['nebelarme','nebelviertel','blink','summon'],wild:['nebelarme'],far:'nebelarme'},
 bueffel:{abil:['stampede','hufbeben','charge'],wild:['hufbeben'],far:'stampede'}};
G.sigAdd(SIG,SETS);
})();
