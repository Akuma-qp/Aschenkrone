// Aschenkrone · kampf.js: wie Gegner sich im Kampf bewegen und wie Bosse ihre Angriffe wählen.
// Gegner: höchstens zwei (große Gruppen drei oder vier) greifen gleichzeitig an, die übrigen lauern im Kreis. Flinke Tiere springen nach dem Biss zurück, Bewaffnete umkreisen, Schwere bleiben stehen und sind dann offen.
// Bosse: kein fester Ablauf mehr, Angriffe passen zur Entfernung und wiederholen sich nicht direkt. Bei halbem Leben brüllen sie, nach einem verfehlten großen Angriff sind sie kurz offen.
// Ignarok (dragon) und Knut (knut, der Übungsboss) bleiben, wie sie sind.
(function(){'use strict';
if(!G.ATK||!G.SIG||!G.SIGSETS)return;
const {act,haz,thud,dust}=G.ATK,sfx=(...a)=>G.sfx&&G.sfx(...a),PI=Math.PI,rnd=(a,b)=>a+Math.random()*(b-a);

// ===================== 1) Normale Gegner =====================
const FLINK=new Set(['wolf','rat','spider','bat','wasp','ghost','bird','jackal','mantis','crow','vulture']);
const art=m=>{if(m._kart)return m._kart;const t=m.t,s=m.shape;return m._kart=!m.spd||t.worm?'fest':FLINK.has(s)&&m.r<18&&m.spd>105?'flink':s==='hum'&&t.wpn&&t.wpn!=='none'&&!t.zombie&&!t.mummy&&(t.scale||1)<1.15?'mensch':'stur';};
let gruppe=0,naechst=0;
// Verteilt alle Augenblicke neu, wer angreifen darf. Wer gerade zugeschlagen hat, macht Platz für Wartende
function ordnen(){const P=G.P,L=[];for(const m of G.mons){if(m.dead||m.boss||!m.aggro||m.evade||m.ai==='ranged'||m.flee||art(m)==='fest')continue;const dx=m.x-P.x,dy=m.y-P.y,d=Math.hypot(dx,dy);if(d>300){m._kw=0;continue;}m._kd2=d;L.push(m);}
 gruppe=L.length;const max=gruppe>5?4:gruppe>3?3:2;if(gruppe<=max){for(const m of L){m._kw=0;m._ks=0;}return;}
 for(const m of L)m._kp=(m.wind>0||m.st||m.sg?-1e4:0)+m._kd2+(m.atkCd>.3?90:0)-(m._kw?Math.min(120,(G.time-m._ks)*45):40);
 L.sort((a,b)=>a._kp-b._kp);L.forEach((m,i)=>{const w=i>=max?1:0;if(w&&!m._kw)m._ks=G.time;m._kw=w;});}
// Laufrichtung im Nahkampf: [x, y, Tempo] oder null für das gewohnte Zugehen auf den Spieler
G.kWeg=(m,dt,d,dx,dy)=>{if(G.time>=naechst||G.time<naechst-1){naechst=G.time+.12;ordnen();}
 const a=art(m);if(a==='fest'||m.boss||d>260)return null;const ux=dx/d,uy=dy/d;
 if(!m._kr||m._krT<G.time){m._kr=m._kr?(Math.random()<.35?-m._kr:m._kr):(Math.random()<.5?1:-1);m._krT=G.time+rnd(1.2,2.8);}
 const s=m._kr,wart=m._kw,nach=m.atkCd>.4;if(!nach)m._kz=0;let R,q,v;
 if(wart){R=m.r+(a==='flink'?74:60);if(d>R+50){if(gruppe>1&&d>90)return dreh(ux,uy,s*.5,1);return null;}q=.75;v=a==='stur'?.45:.7;}
 else if(nach&&a==='flink'){if(!m._kz){m._kz=1;m.atkCd+=.4;}R=m.r+46;q=.5;v=1;}
 else if(nach&&a==='mensch'){R=m.r+17;q=.9;v=.5;}
 else return gruppe>1&&d>120?dreh(ux,uy,s*.4,1):null;
 const k=Math.max(-1,Math.min(1,(d-R)/22));let x=ux*k-uy*s*q,y=uy*k+ux*s*q;const l=Math.hypot(x,y)||1;x/=l;y/=l;
 if(!G.canMove(m.x+x*14,m.y+y*14,m.cr)){m._kr=-s;m._krT=G.time+1.5;}
 m._kb=G.time+.1;return[x,y,v];};
const dreh=(x,y,a,v)=>{const c=Math.cos(a),s=Math.sin(a);return[x*c-y*s,x*s+y*c,v];};
// Beim Umkreisen und Zurückweichen bleibt der Blick auf dem Spieler
const upd0=G.update;
G.update=function(dt){upd0(dt);const P=G.P;for(const m of G.mons)if(m._kb>G.time&&!(m.festT>0)&&!m.dead&&!m.sg&&!m.st){const dx=P.x-m.x,dy=P.y-m.y,l=Math.hypot(dx,dy)||1;m.fx=dx/l;m.fy=dy/l;}};

// ===================== 2) Bosse =====================
const AUS=m=>m.boss==='dragon'||m.boss==='knut'||m.boss==='mini'&&!m.B.dboss||m.B&&m.B.lite;
// Entfernung, bei der ein Angriff am besten passt
const FERN=new Set(['charge','leap','snipe','line','blink','rain','pull','web','volley','spiral']),NAH=new Set(['slam','sweep','combo','quake']);
// Wählt den nächsten Angriff. Der erste Angriff eines Bosses ist immer sein eigener
G.bossWahl=(m,ab,d)=>{const n=m.abI;if(n!==m._kn){m.abI++;m._kn=m.abI;return m._kl=ab[n%ab.length];}
 m.abI++;m._kn=m.abI;const uniq=[...new Set(ab)],S=G.SIGSETS[m.boss]||m.B&&m.B.dk&&G.SIGSETS['d:'+m.B.dk],eigen=S&&S.abil[0];
 if(m._kf){m._kf=0;if(eigen)return m._kl=eigen;}
 let kids=0;for(const k of G.mons)if(k.parent===m&&!k.dead)kids++;
 const zul=m._kz||(m._kz={});let sum=0;const w=uniq.map(a=>{let g=1+Math.max(0,Math.min(3,m.abI-(zul[a]||0)))*.5;if(a===m._kl)g=0;if(a===eigen)g*=1.5;if(a==='summon')g*=kids>2?.05:kids?.5:.9;if(FERN.has(a))g*=d>170?1.7:.8;if(NAH.has(a))g*=d>170?.35:1.5;sum+=g;return g;});
 if(sum<=0)return m._kl=uniq[0];let r=Math.random()*sum,i=0;while(i<w.length-1&&(r-=w[i])>0)i++;zul[uniq[i]]=m.abI;return m._kl=uniq[i];};

// Zweite Phase: Gebrüll, eine Druckwelle ohne Schaden schiebt den Spieler weg, dann kommt der eigene Angriff
G.SIG.k_phase={go:m=>({dur:1.5,steps:[[0,()=>{act(m,'howl',.75,.6);sfx('horn');}],[.7,()=>{thud(m.x,m.y,.45);dust(m.x,m.y,22,260,'#ff7a4a');haz(m,{k:'sec',h:PI,r0:0,r:m.r+30,t:.01,life:.4,once:1,mul:0,knock:.22,c:'255,110,60',vis:'wave',wc:[1.6,.6,.25],up:(h,dt)=>{if(h.live===1){h.r=m.r+30+h.lt*430;h.r0=Math.max(0,h.r-40);}}});}]]})};
// Offen: nach einem großen Angriff ins Leere steht der Boss erschöpft da und nimmt mehr Schaden
G.SIG.k_offen={go:m=>({dur:1.7,steps:[[0,()=>{act(m,'gore',1.3,.3);m.vulnT=Math.max(m.vulnT||0,1.8);G.floats.push({x:m.x,y:m.y-m.r-30,t:'Offen!',c:'#fff59d',life:1.4});dust(m.x,m.y,8,70);}]]})};
const pre0=G.v58Pre,hp0=G.v57HP;
G.v57HP=(d,o)=>{if(o&&o.own)o.own._kt=G.time;return hp0?hp0(d,o):d;};
G.v58Pre=(m,dt)=>{if(!m.boss||AUS(m))return pre0?pre0(m,dt):false;const vor=m.sg,S=G.SIGSETS[m.boss]||m.B&&m.B.dk&&G.SIGSETS['d:'+m.B.dk];
 const r=pre0?pre0(m,dt):false;if(m.sg&&m.sg!==vor){m.sg.beg=G.time;}
 if(vor&&!m.sg&&!m.dead&&!m.evade&&m.aggro&&!G.P.dead){
  if(vor.k==='k_offen'){m.abT=Math.min(m.abT,.7);return r;}
  if(vor.k==='k_phase'){m.abT=.15;m._kf=1;return r;}
  if(S&&(vor.k===S.abil[0]||vor.k===S.wild[0])&&!((m._kt||-1)>=(vor.beg||0))&&G.time>(m._ko||0)&&Math.hypot(m.x-G.P.x,m.y-G.P.y)<420){m._ko=G.time+13;G.sigDo(m,'k_offen');return true;}}
 if(m.enraged&&!m._ph&&!m.sg&&!m.st&&m.aggro&&!m.evade&&!G.P.dead){m._ph=1;G.sigDo(m,'k_phase');return true;}
 return r;};
})();
