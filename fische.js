// Fische, Haie und Wale: schwimmen frei statt im Kreis. Nur Zierde, ohne Spiellogik. 2D und 3D zeigen dieselben Tiere.
// Gerechnet wird ein Schwarm nur, wenn ihn jemand zeichnet (schwarm wird dann je Bild einmal aufgerufen). Maße in Feldern.
(()=>{const G=window.G;if(!G)return;const S=new Map(),R=Math.random,rnd=(a,b)=>a+R()*(b-a),wk=(a,b)=>Math.atan2(Math.sin(b-a),Math.cos(b-a));
// Tempo ruhig, Tempo Flucht, Streifgebiet, Platzbedarf, nötiger Abstand vom Ufer
const ART={fisch:[.55,4.2,3.6,.2,1],shark:[.95,2.2,11,.7,5],whale:[.55,.8,16,2.4,10]};
function frei(s,x,z){const p=s.a[3],d=s.a[4];if(s.sea&&G.R3D&&G.R3D.felsNah&&G.settings.mode!=='2d'&&G.R3D.felsNah(x,z)>(s.k==='fisch'?.45:.1))return false;if(d>1)return G.wdep(Math.floor(x),Math.floor(z))>=d;
 return G.wdep(Math.floor(x-p),Math.floor(z-p))>0&&G.wdep(Math.floor(x+p),Math.floor(z-p))>0&&G.wdep(Math.floor(x-p),Math.floor(z+p))>0&&G.wdep(Math.floor(x+p),Math.floor(z+p))>0;}
function weg(s,x0,z0,x1,z1){const n=Math.ceil(Math.hypot(x1-x0,z1-z0)/.7);for(let i=1;i<=n;i++)if(!frei(s,x0+(x1-x0)*i/n,z0+(z1-z0)*i/n))return false;return true;}
// Neues Ziel des Schwarms, vom Wasser umschlossen und auf geradem Weg erreichbar
function ziel(s){for(let i=0;i<8;i++){const a=rnd(0,6.28),r=Math.sqrt(R())*s.a[2],x=s.x+Math.cos(a)*r,z=s.z+Math.sin(a)*r;if(Math.hypot(x-s.mx,z-s.mz)>s.a[2]*.25&&weg(s,s.mx,s.mz,x,z)){s.zx=x;s.zz=z;return;}}s.zx=s.x;s.zz=s.z;}
function neu(k,sea,x,z,n){const s={k,sea,a:ART[k],x,z,mx:x,mz:z,zx:x,zz:z,t:G.time,ruhe:k==='fisch'&&R()<.4?rnd(1,5):0,bis:rnd(3,8),f:[]};for(let i=0;i<n;i++){let fx=x+rnd(-.5,.5),fz=z+rnd(-.5,.5);if(n<2||!frei(s,fx,fz)){fx=x;fz=z;}s.f.push({x:fx,z:fz,g:rnd(0,6.28),v:.2,dr:0,ox:rnd(-.55,.55),oz:rnd(-.55,.55),e:rnd(.85,1.2),ti:rnd(.06,.3),tz:.15,sch:rnd(0,6),amp:.2,fl:0,war:0,fg:0,pu:rnd(0,3),h:0,hv:0,nick:0});}ziel(s);return s;}
function rechne(s,dt){const fi=s.k==='fisch',P=G.P,px=P.x/32,pz=P.y/32,gz=Math.hypot(px-(s.px===undefined?px:s.px),pz-(s.pz===undefined?pz:s.pz))/Math.max(dt,.001);s.px=px;s.pz=pz;
 // Scheu: wer rennt, vertreibt sie früher. Steht man still, trauen sie sich näher heran
 const scheu=!fi||G.room||P.dead?0:gz>3.5?3.3:gz>.4?2.5:1.15,an=G.fish&&!G.room?G.fish:null;
 s.bis-=dt;if(s.bis<=0){if(s.ruhe>0||R()>.45||!fi){s.ruhe=0;s.bis=rnd(4,10)*(fi?1:2.5);ziel(s);}else{s.ruhe=1;s.bis=rnd(2,7);}}
 let zx=s.zx,zz=s.zz;if(fi&&an){const ax=an.x/32,az=an.y/32;if(Math.hypot(ax-s.mx,az-s.mz)<5&&weg(s,s.mx,s.mz,ax,az)){zx=ax;zz=az;s.ruhe=0;}}
 const dx=zx-s.mx,dz=zz-s.mz,dl=Math.hypot(dx,dz),tempo=s.a[0];if(!s.ruhe&&dl>.15){const w=Math.min(dl,tempo*.8*dt),nx=s.mx+dx/dl*w,nz=s.mz+dz/dl*w;if(frei(s,nx,nz)){s.mx=nx;s.mz=nz;}else ziel(s);}else if(!s.ruhe&&!an)s.bis=Math.min(s.bis,fi?.4:0);if(!s.ruhe&&dl>.3)s.zg=Math.atan2(dz,dx);
 for(const f of s.f){let wx=s.mx+f.ox-f.x,wz=s.mz+f.oz-f.z,wl=Math.hypot(wx,wz),v=s.ruhe?Math.max(0,Math.min(tempo,wl*.9-.12)):Math.min(tempo*1.5,tempo*.5+wl*.55)*f.e,dreh=s.ruhe?1.6:fi?3.2:s.k==='shark'?.8:.3;
  if(!fi){wx=zx-f.x;wz=zz-f.z;wl=Math.hypot(wx,wz);v=tempo;if(wl<2.5)s.bis=0;}
  // Schreck läuft durch den Schwarm: jeder reagiert einen Wimpernschlag später und in eine etwas andere Richtung
  if(scheu&&f.fl<=0&&f.war<=0){const qx=f.x-px,qz=f.z-pz,q=Math.hypot(qx,qz);if(q<scheu){f.war=rnd(.02,.22);f.fg=Math.atan2(qz,qx)+rnd(-.7,.7);}}
  if(f.war>0){f.war-=dt;if(f.war<=0){f.fl=rnd(.55,1.05);s.ruhe=0;s.bis=rnd(1.5,3);if(R()<.5){const a=f.fg,x=f.x+Math.cos(a)*3,z=f.z+Math.sin(a)*3;if(weg(s,s.mx,s.mz,x,z)){s.zx=x;s.zz=z;}}f.tz=rnd(.2,.38);}}
  let g=wl>.02?Math.atan2(wz,wx):f.g;
  if(f.fl>0){f.fl-=dt;g=f.fg;v=s.a[1]*Math.min(1,.25+f.fl*1.3);dreh=13;}
  else if(fi){ // Abstand halten, im Ruhen nur stehen und ab und zu drehen
   for(const o of s.f)if(o!==f){const ex=f.x-o.x,ez=f.z-o.z,e=Math.hypot(ex,ez);if(e<.3&&e>.001){wx+=ex/e*(.3-e)*5;wz+=ez/e*(.3-e)*5;v=Math.max(v,.12);}}
   if(wl>(s.ruhe?.15:.4))g=Math.atan2(wz,wx);else if(!s.ruhe){g=s.zg===undefined?f.g:s.zg;v=Math.min(v,tempo*.8);}if(!s.ruhe)g+=Math.sin(G.time*.9*f.e+f.ox*9)*.45;if(s.ruhe&&v<.1){if(R()<dt*.25)f.rg=f.g+rnd(-1.4,1.4);g=f.rg===undefined?f.g:f.rg;}
   f.pu-=dt;if(f.pu<=0)f.pu=rnd(.7,2.2);v*=f.pu<.45?1.5:.8;} // Schub, dann gleiten
  // Ufer und Felsen: vorausschauen und rechtzeitig abdrehen
  const vor=fi?.35+f.v*.3:s.k==='shark'?2.2:5;if(!frei(s,f.x+Math.cos(g)*vor,f.z+Math.sin(g)*vor)){const se=wk(f.g,g)>=0?1:-1;for(const a of [.6,-.6,1.2,-1.2,1.9,-1.9,2.6,-2.6])if(frei(s,f.x+Math.cos(g+a*se)*vor,f.z+Math.sin(g+a*se)*vor)){g+=a*se;dreh*=1.6;break;}}
  const d=Math.max(-dreh*dt,Math.min(dreh*dt,wk(f.g,g)));f.g+=d;f.dr+=(d/Math.max(dt,.001)-f.dr)*Math.min(1,dt*8);f.v+=(v-f.v)*Math.min(1,dt*(f.fl>0?14:fi?2.2:.8));
  const nx=f.x+Math.cos(f.g)*f.v*dt,nz=f.z+Math.sin(f.g)*f.v*dt;if(frei(s,nx,nz)){f.x=nx;f.z=nz;}else{f.v*=.5;const zg=Math.atan2(s.mz-f.z,s.mx-f.x);f.g+=wk(f.g,zg)*Math.min(1,dt*6);if(!frei(s,f.x,f.z)){f.x+=(s.mx-f.x)*Math.min(1,dt*2);f.z+=(s.mz-f.z)*Math.min(1,dt*2);}}
  f.sch+=dt*(fi?3.5+f.v*7:s.k==='shark'?2.2+f.v*1.4:1.1);f.amp+=((fi?.14+Math.min(.5,f.v*.22)+Math.min(.25,Math.abs(f.dr)*.06):.4)-f.amp)*Math.min(1,dt*6);
  if(fi){if(R()<dt*.12)f.tz=rnd(.06,.34);f.ti+=(f.tz-f.ti)*Math.min(1,dt*1.2);
   // Ab und zu springt einer, auch nach Mücken (nicht, wenn er gerade flieht)
   if(f.hv||f.h>0){f.h+=f.hv*dt;f.hv-=5.5*dt;f.nick=Math.max(-1,Math.min(1,f.hv*.55));if(f.h<=0&&f.hv<0){f.h=0;f.hv=0;f.nick=0;f.ti=.3;f.ring=G.time;f.rx=f.x;f.rz=f.z;}}
   else if(!s.sea&&f.fl<=0&&f.v>.3&&R()<dt*.012){f.hv=rnd(1.5,2.2);f.v=1.3;f.ring=G.time;f.rx=f.x;f.rz=f.z;}}}}
// k: fisch, shark oder whale. id macht den Schwarm eindeutig (Feld), n ist die Zahl der Tiere
G.schwarm=(k,sea,x,z,n)=>{const id=k[0]+Math.floor(x)+','+Math.floor(z);let s=S.get(id);if(!s||s.f.length!==n){if(S.size>160){for(const [i,o] of S)if(G.time-o.t>20||o.t>G.time)S.delete(i);}S.set(id,s=neu(k,sea,x,z,n));}
 let dt=G.time-s.t;if(dt){s.t=G.time;if(dt>0){dt=Math.min(dt,.25);for(const m=Math.ceil(dt/.05);dt>1e-5;){const e=Math.min(.05,dt);rechne(s,e);dt-=e;if(m>5)break;}}}return s.f;};
})();
