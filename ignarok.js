// ===== Ignarok: Betreten der Höhle, Aufwachen und die drei Kampfphasen in der Drachenhalle =====
// Baut auf angriffe.js auf (SIG, sigDo, haz). Grundattacken bleiben dort. Hier neu:
// Er schläft auf dem Hort, erwacht mit Gebrüll, steigt bei 66 und 33 Prozent Leben zum Feuersturm auf und lässt danach Lava ausbrechen.
(()=>{
'use strict';
const G=window.G,{TILE,rnd}=G,A=G.ATK;if(!A||!G.sigAdd)return;
const {haz,act,face,toP,distP,move,shake,thud,dust}=A,TAU=Math.PI*2,H=G.DHALLE;
const punkt=(r,x,y)=>[(r.x0+x+.5)*TILE,(r.y0+y+.5)*TILE];
const inHalle=(r,x,y,rand)=>{const tx=x/TILE-r.x0,ty=y/TILE-r.y0,[a,b,c,d]=H.r,q=rand||0;return tx>=a+q&&tx<=c+1-q&&ty>=b+q&&ty<=d+1-q;};
const brennt=(x,y,n)=>{for(let i=0;i<n;i++){const a=Math.random()*TAU,s=rnd(30,130);G.parts.push({x,y,z:6,vx:Math.cos(a)*s,vy:Math.sin(a)*s,vz:rnd(160,330),life:rnd(.5,1),c:Math.random()<.5?'#ffb04a':'#ff5a14',g:1});}};

// ---- Betreten (aus enterRoom in core.js)
G.dracheRein=r=>{const P=G.P;const MD=G.R3D&&G.R3D.MD;if(MD&&MD.want&&G.settings.mode!=='2d'&&G.settings.quality!=='low')MD.want('drache');G.toast('🐉 '+r.name+': Kämpfe dich durch die Brut bis in Ignaroks Halle.','#ff8a80',true);
 for(const t of r.traps){t.cd=0;t.snap=0;t.open=0;t.crum=0;}r._darts=[];r._rocks=[];G._dsafe={x:P.x,y:P.y};r.revM=1;G.dlEnter(r);G.sfx('aggro',{type:'boss'});
 const k=r.long.rooms.findIndex(q=>q.boss);if(!r.st[k].clr&&P.main!==7)setzen(r);/* solange Elara wartet, bleibt er tot */};
function setzen(r){const p=punkt(r,H.hort[0],H.hort[1]),m=G.mkBoss('dragon',G.qd?G.qd('dragon'):30,p[0],p[1]);
 m.B=Object.assign(Object.create(m.B),{abil:['feueratem','schwanz','lavaausbruch','sturzflug','schwingen','summon']});
 m.hort=1;m.room=r.id;m.schlaf=1;m.phase=0;m.fx=0;m.fy=1;m.scale*=52/m.r;m.r=52;m.maxhp=m.hp=Math.round(m.maxhp*1.1);G.mons.push(m);return m;}

// ---- Titel beim Aufwachen
function titel(a,b){let e=document.getElementById('bossTitel');if(!e){e=document.createElement('div');e.id='bossTitel';e.style.cssText='position:fixed;left:0;right:0;top:24%;text-align:center;pointer-events:none;z-index:40;opacity:0;transition:opacity .7s,letter-spacing 3.4s ease-out;color:#ffd9a0;font-family:Georgia,"Times New Roman",serif;text-shadow:0 0 22px #ff5a14,0 2px 6px #000';document.body.appendChild(e);}
 e.innerHTML='';const x=document.createElement('div'),y=document.createElement('div');x.textContent=a;y.textContent=b;x.style.cssText='font-size:clamp(30px,7.5vw,84px);font-weight:700';y.style.cssText='font-size:clamp(13px,2.2vw,24px);margin-top:.3em;letter-spacing:.18em;color:#e9b98a';e.append(x,y);
 e.style.letterSpacing='.02em';void e.offsetWidth;e.style.opacity='1';e.style.letterSpacing='.22em';clearTimeout(e._t);e._t=setTimeout(()=>{e.style.opacity='0';},3000);}

const SIG={
 erwachen:{n:'',tip:['Erwachen','Hebt den Kopf vom Gold, spreizt die Flügel und brüllt. Noch greift er nicht an.'],go:m=>({dur:3.9,steps:[
  [0,()=>{face(m,Math.PI/2);act(m,'howl',.5,.2);G.sfx('aggro',{type:'dragon'});shake(.35);}],
  [.9,()=>{act(m,'wings',.9,.9);G.sfx('aggro',{type:'dragon'});shake(.7);if(G.camPunch)G.camPunch(1.3);titel('IGNAROK','DER ASCHENDRACHE');dust(m.x,m.y,26,260,'#ffcf5a');}],
  [1.7,()=>{shake(.5);for(const s of [-1,1]){const r=G.room;if(r){const p=punkt(r,H.m[0]+s*27,19);brennt(p[0],p[1],26);G.sfx('boom',{x:p[0],y:p[1]});}}}],
  [2.7,()=>{act(m,'stomp',.4,.4);}],[3.1,()=>{thud(m.x,m.y,.6);dust(m.x,m.y,24,240,'#ffcf5a');}]]})},
 // Aus der Lava und den Bodenrissen schießen Säulen hoch, die erste unter dem Spieler, die übrigen auf seinem Weg
 lavaausbruch:{n:'Lavaausbruch!',tip:['Lavaausbruch','Stampft auf, danach brechen nacheinander Lavasäulen aus dem Boden. Nicht stehen bleiben und nicht geradeaus laufen.'],go:m=>{const n=m.enraged?11:8,st=[[0,()=>{act(m,'stomp',.55,.4);}],[.55,()=>{thud(m.x,m.y,.55);dust(m.x,m.y,18,200);}]];
  for(let i=0;i<n;i++)st.push([.6+i*.17,()=>{const P=G.P,l=Math.hypot(P.fx,P.fy)||1,v=P.moving&&i%2?rnd(50,130):0,q=Math.random()*TAU,d=i?rnd(0,i%2?60:150):0;
   haz(m,{k:'dot',x:P.x+P.fx/l*v+Math.cos(q)*d,y:P.y+P.fy/l*v+Math.sin(q)*d,r:50,t:.85,mul:.95,type:'magic',burn:1,vis:'lava',af:.5,c:'255,90,10',fx:h=>{brennt(h.x,h.y,12);shake(.12);if(i%2===0)G.sfx('boom',{x:h.x,y:h.y});}});}]);
  return{dur:.9+n*.17+.9,steps:st};}},
 // Steigt auf und überfliegt die Halle in brennenden Bahnen, danach regnet Glut, zum Schluss schlägt er auf
 feuersturm:{n:'FEUERSTURM!',tip:['Feuersturm','Bei zwei Dritteln und einem Drittel Leben steigt er auf und zieht brennende Bahnen durch die Halle. Die leuchtende Bahn quer verlassen. Wo er landet, schlägt eine Druckwelle ein.'],go:m=>{const r=G.room,N=m.phase>1?4:3,st=[[0,()=>{act(m,'wings',.5,.5);G.sfx('aggro',{type:'dragon'});shake(.5);G.toast('Ignarok steigt auf! Raus aus den brennenden Bahnen!','#ffb74d',true);}],[.5,()=>{m.sg.up=1;dust(m.x,m.y,26,260);}]];
  for(let i=0;i<N;i++){const t0=1.3+i*2.05;st.push([t0,()=>{const P=G.P,a=[.12,Math.PI-.12,Math.PI/2+.35,Math.PI/2-.35][(i+(m.phase>1?1:0))%4]+rnd(-.15,.15),c=Math.cos(a),s=Math.sin(a);let u=0,v=0;while(u<900&&inHalle(r,P.x-c*u,P.y-s*u,2))u+=16;while(v<900&&inHalle(r,P.x+c*v,P.y+s*v,2))v+=16;
     const x=P.x-c*u,y=P.y-s*u,L=u+v;m.sg.b=[x,y,x+c*L,y+s*L,a];move(m,x,y,.75);face(m,Math.atan2(y-m.y,x-m.x));
     haz(m,{k:'line',x,y,a,len:L,w:116,t:1.25,mul:1.35,burn:1,c:'255,90,20',knock:.12,ka:a+Math.PI/2,fx:h=>{shake(.35);G.sfx('boom',{x:G.P.x,y:G.P.y});haz(m,{k:'line',x:h.x,y:h.y,a:h.a,len:h.len,w:80,t:.1,life:3.1,cd:.7,mul:.32,type:'magic',burn:1,c:'255,110,0',vis:'flames'});}});}],
    [t0+.8,()=>{face(m,m.sg.b[4]);act(m,'breath',.3,.6);}],[t0+1.05,()=>{move(m,m.sg.b[2],m.sg.b[3],.8);G.sfx('swing',{heavy:1,x:m.x,y:m.y});}]);}
  const E=1.3+N*2.05;st.push([E,()=>{const p=punkt(r,H.m[0],H.m[1]);move(m,p[0],p[1],1);face(m,Math.atan2(p[1]-m.y,p[0]-m.x));for(let i=0;i<9;i++){const q=Math.random()*TAU,d=i?rnd(40,190):0;haz(m,{k:'dot',x:G.P.x+Math.cos(q)*d,y:G.P.y+Math.sin(q)*d,r:44,t:.8+i*.09,mul:.8,type:'magic',burn:1,c:'255,120,20',fx:h=>{brennt(h.x,h.y,7);if(i%3===0)G.sfx('boom',{x:h.x,y:h.y});}});}}],
   [E+1.05,()=>{haz(m,{k:'dot',r:210,t:.75,mul:1.3,knock:.25,c:'255,70,30',fx:()=>{thud(m.x,m.y,.9);dust(m.x,m.y,34,320);}});}],[E+1.55,()=>{m.sg.up=0;act(m,'stomp',.25,.5);}]);
  return{dur:E+2.6,steps:st,upd:(t,dt)=>{const w=m.sg.up?1.15:0;m.jump=(m.jump||0)+(w-(m.jump||0))*Math.min(1,dt*(w?3.2:9));}};}}
};
G.sigAdd(SIG,{});

// ---- Ablauf je Bild
const vor=G.v58Pre;G.v58Pre=(m,dt)=>{if(m.hort){const r=G.room,P=G.P;
  if(m.schlaf){m.aggro=false;m.wind=0;m.moving=false;if(r&&r.id===m.room&&!P.dead&&(m.hp<m.maxhp||inHalle(r,P.x,P.y)&&distP(m)<TILE*17)){m.schlaf=0;m.aggro=m.provoked=true;m.abT=1.2;G.sigDo(m,'erwachen');}
   else{if(Math.random()<dt*2.4)G.parts.push({x:m.x+rnd(-10,10),y:m.y+m.r*1.6,z:16,vx:rnd(-8,8),vy:rnd(6,20),life:1.1,c:'#6a5a50',smoke:1});return true;}}
  if(!m.sg&&!m.st&&!m.dead&&m.aggro&&(m.stunT||0)<=0&&m.phase<2&&m.hp<m.maxhp*(m.phase?.33:.66)){m.phase++;m.wind=0;G.sigDo(m,'feuersturm');}
  // Verlässt der Spieler die Halle, kehrt er auf den Hort zurück, statt in der Tür zu hängen
  if(!m.sg&&m.aggro&&r&&!inHalle(r,P.x,P.y,-1)&&distP(m)>TILE*12){m.home=m.home||{x:m.x,y:m.y};const dx=m.home.x-m.x,dy=m.home.y-m.y,d=Math.hypot(dx,dy);if(d>24){const s=m.spd*1.4*dt/d;m.x+=dx*s;m.y+=dy*s;face(m,Math.atan2(dy,dx));m.moving=true;}return true;}}
 return vor?vor(m,dt):false;};
// Blick weiter weg in der großen Halle (nur Ansicht von oben)
// und in Richtung des Drachen verschoben, damit er im Bild bleibt
G.hallK=1;G.hallO=[0,0];const up=G.update;G.update=function(dt){up(dt);const r=G.room,P=G.P,O=G.hallO,drin=r&&r.id==='drachen'&&P&&inHalle(r,P.x,P.y),z=drin?1.42:1,m=drin&&!P.dead&&G.mons.find(m=>m.hort&&!m.dead);
 G.hallK+=(z-G.hallK)*Math.min(1,dt*1.6);if(Math.abs(z-G.hallK)<.004)G.hallK=z;let x=0,y=0;if(m&&distP(m)<TILE*26){x=(m.x-P.x)/TILE*.36;y=(m.y-P.y)/TILE*.36;const l=Math.hypot(x*.7,y)/4.6;if(l>1){x/=l;y/=l;}}
 const k=Math.min(1,dt*(r?2:9));O[0]+=(x-O[0])*k;O[1]+=(y-O[1])*k;if(!r&&Math.abs(O[0])+Math.abs(O[1])<.02)O[0]=O[1]=0;};
})();
