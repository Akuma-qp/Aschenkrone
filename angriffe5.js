// Aschenkrone · angriffe5.js: Sandwurm und Dünenverschlinger.
// Beide laufen über G.wormTick (core.js), das alle übrigen Gegner-Abläufe überspringt. Darum hängt sich diese Datei dort ein.
// Der Wurm bleibt, wie er ist (unter dem Sand folgen, hervorbrechen, beißen, abtauchen). Dazwischen kommen die eigenen Fähigkeiten.
// Während einer Fähigkeit: m.ws='sig', m.tief=1 unter dem Sand (nicht angreifbar), 0 draußen.
(function(){'use strict';
if(!G.ATK||!G.ATK.fireRing||!G.wormTick||!G.sigTick)return;
const {area,VIS,act,face,toP,distP,reach,move,lunge,shake,thud,dust,brood,at}=G.ATK,sfx=(...a)=>G.sfx&&G.sfx(...a),TAU=Math.PI*2,PI=Math.PI,rnd=(a,b)=>a+Math.random()*(b-a);
const SAND='230,190,115',HELL='#e0c890',DUNKEL='#b8955a',KORN=[.85,.7,.45];
const fontaene=(x,y,n,v)=>{for(let i=0;i<n;i++){const a=rnd(0,TAU),w=rnd(.3,1)*v;G.parts.push({x,y,z:8,vx:Math.cos(a)*w,vy:Math.sin(a)*w,vz:rnd(110,300),life:rnd(.45,1),c:i%2?HELL:DUNKEL,k:i%3?'chunk':'dust',g:1});}};
// Bricht an einer Stelle aus dem Sand oder zieht sich zurück
const raus=(m,x,y)=>{m.x=x;m.y=y;m.tief=0;m.schnell=1;fontaene(x,y,26,210);thud(x,y,.4);},weg=m=>{m.tief=1;m.schnell=0;fontaene(m.x,m.y,8,90);};

// ---------- Effekte ----------
// Sandstrudel: Körner kreisen nach innen und unten
VIS.strudel=(h,add)=>{const t=G.time,e=h.live===2?1-h.lt/h.af:Math.min(1,h.age*2.5),R=h.zug||h.r;for(let i=0;i<66;i++){const u=1-((t*.42+i*.618)%1),a=i%3*2.094+t*2.2+(1-u)*5+(i%5)*.09,d=R*u;add('b',h.x+Math.cos(a)*d,h.y+Math.sin(a)*d,4+u*9,(6+u*9)*e,i%2?[.7,.54,.3]:[.9,.75,.48],(.5+.4*(1-u))*e);}};
// Aufgeworfener Sand entlang einer Bahn
VIS.pflug=(h,add)=>{if(h.live<1)return;const e=h.live===2?1-h.lt/h.af:1,n=Math.max(4,Math.round(h.len/20)),c=Math.cos(h.a),s=Math.sin(h.a);for(let i=0;i<n;i++){const u=(i+.5)/n*h.len,q=G.h2(i,Math.floor(h.seed*31),3);for(const v of [-1,1])add('b',h.x+c*u-s*v*h.w*.32,h.y+s*u+c*v*h.w*.32,8+q*16*e,(11+q*9)*e,q>.5?[.92,.78,.5]:[.76,.6,.36],.75*e);}};

// ---------- Fähigkeiten ----------
const SIG={
 // Unter dem Sand
 duenenpflug:{n:'Dünenpflug!',tip:['Dünenpflug','Zieht unter dem Sand mehrmals quer durch dich hindurch und bricht zuletzt hervor. Seitlich aus der Bahn gehen.'],go:m=>{const N=m.enraged?4:3,steps=[];for(let i=0;i<N;i++){const t0=i*1.2;
   steps.push([t0,()=>{const a=toP(m),p=reach(m,a,Math.min(400,distP(m)+150),1),L=Math.max(70,Math.hypot(p[0]-m.x,p[1]-m.y));face(m,a);m.sg.pt=p;area(m,{k:'line',a,len:L,w:m.r*2,t:.78,life:.22,once:1,mul:1,knock:.12,ka:a+(Math.random()<.5?1:-1)*PI/2,c:SAND,vis:'pflug',af:.5});sfx('boom',{vol:.3,x:m.x,y:m.y});}],
    [t0+.78,()=>{move(m,m.sg.pt[0],m.sg.pt[1],.3);shake(.2);}]);}
  const E=N*1.2;steps.push([E,()=>{const P=G.P;area(m,{k:'dot',x:P.x,y:P.y,r:62,t:.85,mul:1.35,knock:.12,c:SAND,fx:h=>raus(m,h.x,h.y)});}]);
  return{dur:E+1.3,steps,upd:()=>{if(m.sg.mv)fontaene(m.x,m.y,3,70);}};}},
 sandstrudel:{n:'Sandstrudel!',tip:['Sandstrudel','Der Sand zieht dich zur Mitte, dort schnappt er zu. Vom Strudel weglaufen, bis er vorbei ist.'],go:m=>{const D=m.enraged?2.9:2.5,Z=250;return{dur:D+1,steps:[[0,()=>{const P=G.P,a=rnd(0,TAU),c=at(P.x,P.y,a,85);m.sg.c=c;move(m,c[0],c[1],.5);sfx('boom',{vol:.4,x:c[0],y:c[1]});area(m,{k:'dot',x:c[0],y:c[1],r:88,t:D,mul:1.75,c:'255,110,60',vis:'strudel',zug:Z,af:.5,fx:h=>raus(m,h.x,h.y)});}]],
   upd:(t,dt)=>{if(t>D)return;const P=G.P,c=m.sg.c,dx=c[0]-P.x,dy=c[1]-P.y,d=Math.hypot(dx,dy);if(d<Z&&d>8&&!(P.dodgeT>0)){const v=(m.enraged?74:62)*Math.min(1,t*1.5)*(1.15-.5*d/Z)*dt,x=P.x+dx/d*v,y=P.y+dy/d*v;if(G.canMove(x,P.y,10))P.x=x;if(G.canMove(P.x,y,10))P.y=y;}if(Math.random()<dt*5)shake(.06);}};}},
 ausbruch:{n:'Dreifacher Ausbruch!',tip:['Dreifacher Ausbruch','Bricht mehrmals hintereinander unter deinen Füßen hervor. Nicht stehen bleiben und nicht im Kreis laufen.'],go:m=>{const N=m.enraged?4:3,T=1.35,steps=[];for(let i=0;i<N;i++){steps.push([i*T,()=>{const P=G.P;move(m,P.x,P.y,.35);area(m,{k:'dot',x:P.x,y:P.y,r:i===N-1?78:60,t:.82,mul:i===N-1?1.4:1.05,knock:.1,c:SAND,fx:h=>raus(m,h.x,h.y)});}]);if(i<N-1)steps.push([i*T+1.1,()=>weg(m)]);}
  return{dur:N*T+.2,steps,upd:(t,dt)=>{if(m.tief&&Math.random()<dt*30)fontaene(m.x+rnd(-20,20),m.y+rnd(-14,14),1,40);}};}},
 // Draußen
 koerperschlag:{n:'Körperschlag!',tip:['Körperschlag','Richtet sich auf und lässt sich der Länge nach fallen. Zur Seite gehen, danach liegt er kurz da und ist gut zu treffen.'],go:m=>{const N=m.enraged?2:1,steps=[];for(let i=0;i<N;i++)steps.push([i*1.9,()=>{const a=toP(m);face(m,a);act(m,'smash',.95,.8);area(m,{k:'line',a,len:m.r+195,w:m.r*2+6,t:.95,mul:1.55,knock:.14,ka:a+PI/2*(Math.random()<.5?1:-1),c:'255,110,60',vis:'pflug',af:.6,fx:h=>{thud(h.x+Math.cos(a)*110,h.y+Math.sin(a)*110,.5);for(let k=1;k<6;k++){const p=at(h.x,h.y,a,k*40);fontaene(p[0],p[1],4,120);}}});}]);return{dur:N*1.9+.2,steps};}},
 sandspeien:{n:'Sandspeien!',tip:['Sandspeien','Würgt Sand hoch und spuckt ihn in die Luft. Zwischen den Kreisen stehen, die Haufen bremsen eine Weile.'],go:m=>{const n=m.enraged?10:7;return{dur:2.7,steps:[[0,()=>{face(m,toP(m));act(m,'breath',.85,.7);}],[.85,()=>{const P=G.P,o=rnd(0,TAU);sfx('swing',{heavy:1,x:m.x,y:m.y});shake(.2);for(let i=0;i<n;i++){const p=i?at(P.x,P.y,o+i*2.4,45+i*(120/n)):[P.x,P.y];area(m,{k:'dot',x:p[0],y:p[1],r:36,t:.85+i*.07,mul:.85,slow:1,sx:m.x,sy:m.y,vis:'lob',obj:'glob',col:KORN,hi:130,c:SAND,fx:h=>{dust(h.x,h.y,9,120,HELL);area(m,{k:'dot',x:h.x,y:h.y,r:32,t:.01,life:1.9,cd:.9,mul:.12,slow:1,c:SAND,vis:'cloud',col:KORN});}});}}]],upd:t=>{if(t<.85)face(m,toP(m));}};}},
 rundumschlag:{n:'Rundumschlag!',tip:['Rundumschlag','Legt sich flach und fegt einmal im Kreis. Weit weg bleiben oder im letzten Moment durchrollen.'],go:m=>({dur:2,steps:[[0,()=>{face(m,toP(m));act(m,'spin',.95,.55);area(m,{k:'sec',h:PI,r:m.r+150,t:1.02,mul:1.25,knock:.16,c:'255,110,60',fx:()=>{shake(.35);sfx('swing',{heavy:1,x:m.x,y:m.y});for(let i=0;i<14;i++){const p=at(m.x,m.y,i/14*TAU,rnd(90,170));fontaene(p[0],p[1],2,110);}}});}]]})},
 brutruf:{n:'Ruf der Brut!',tip:['Ruf der Brut','Brüllt und lockt Dünenkrabbler aus dem Sand. Erst die Kleinen, dann ihn.'],go:m=>({dur:1.9,steps:[[0,()=>{face(m,toP(m));act(m,'howl',.6,.9);sfx('aggro',{type:'dragon',x:m.x,y:m.y});}],[.65,()=>{shake(.3);brood(m,'krabbler',m.enraged?3:2);}]]})}};
const SETS={duenen:{abil:['duenenpflug','koerperschlag','sandstrudel','sandspeien','brutruf','rundumschlag'],wild:['ausbruch','koerperschlag'],far:'duenenpflug'}};
G.sigAdd(SIG,SETS);if(G.BOSSES.duenen&&!G.BOSSES.duenen.minion)G.BOSSES.duenen.minion='krabbler';
const TIEF=['duenenpflug','sandstrudel'],OBEN=['koerperschlag','sandspeien','rundumschlag','brutruf'];

// ---------- Ablauf ----------
const tick0=G.wormTick;
function ende(m){m.schnell=0;if(m.tief){m.ws='under';m.under=1;m.wt=rnd(1,1.6);}else{m.ws='up';m.under=0;m.wt=rnd(2.6,3.4);m.bcd=.9;}m.taucht=0;m._wa=m.enraged?1.1:1.8;}
function boss(m,dt){
 if(m.ws==='sig'){m.biteT=0;m.wt=0;const ok=m.sg&&G.sigTick(m,dt);
  if(!m.sg){if(!ok){m.tief=1;}ende(m);return true;}
  m.emerge+=((m.tief?0:1)-m.emerge)*Math.min(1,dt*(m.schnell?13:m.tief?6:5));m.under=m.emerge<.3?1:0;return true;}
 const r=tick0(m,dt);if(m._wa==null)m._wa=1.2;m._wa-=dt;
 if(m._wa>0||!m.aggro||G.P.dead||m.biteT>0||m.bitePend>0||distP(m)>440)return r;
 const tief=m.ws==='under';
 // Höchstens zwei Fähigkeiten am Stück draußen, dann taucht er von selbst ab
 if(tief)m._ob=0;else if((m._ob||0)>=2)return r;
 if(!tief&&!(m.ws==='up'&&m.wt>.4&&m.emerge>.85))return r;
 const L=tief?m.enraged?TIEF.concat('ausbruch'):TIEF:OBEN,z=tief?'_wt':'_wo';let k=L[(m[z]=(m[z]||0)+1)%L.length];if(!tief&&k==='rundumschlag'&&distP(m)>m.r+150)k='sandspeien';
 if(!tief)m._ob=(m._ob||0)+1;m.tief=tief?1:0;m.ws='sig';if(!G.sigDo(m,k)){m.ws=tief?'under':'up';m._wa=2;}return r;}
// Der gewöhnliche Sandwurm spuckt einen Sandklumpen, wenn man außer Bissweite steht
function wurm(m,dt){const r=tick0(m,dt),d=distP(m);if(m.ws!=='up'||!m.aggro||G.P.dead)return r;m._sp=(m._sp==null?.8:m._sp)-dt;
 if(m._sp<=0&&d>95&&d<330&&!(m.biteT>0)&&m.wt>1){m._sp=2.6;const P=G.P;act(m,'breath',.3,.4);area(m,{k:'dot',x:P.x,y:P.y,r:32,t:1.15,mul:.7,slow:1,sx:m.x,sy:m.y,vis:'lob',obj:'glob',col:KORN,hi:95,c:SAND,fx:h=>dust(h.x,h.y,9,120,HELL)});}
 return r;}
G.wormTick=(m,dt)=>m.boss==='duenen'?boss(m,dt):wurm(m,dt);
})();
