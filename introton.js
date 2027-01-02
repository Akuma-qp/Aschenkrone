// introton.js: Musik und Geräusche für die Zwischensequenzen (Dateien in klang/, gebaut mit werkzeuge/ton/, Herkunft in klang/quellen.txt).
// Der Ton hängt am Namen des Bildes, nicht an der Stelle in CUTS. Kommt ein Bild zum zweiten Mal vor, gilt NAME2, falls es das gibt.
// t = Geräusche, die genau auf den Film geschnitten sind und einmal laufen   m = Musik (läuft weiter, wenn die nächste Szene dieselbe hat)   b = leiser Hintergrund
'use strict';
window.AKTON=function(G){
const SZ={
 speicher:{t:1,m:'ruhe',b:'nacht'},voegel:{t:1,m:'angst'},raid:{t:1,m:'drache',b:'feuer'},reiter:{t:1,m:'drache',b:'feuer'},fluss:{t:1,m:'verlust',b:'fluss'},morgen:{t:1,m:'morgen',b:'morgen'},
 battle:{t:1,m:'drache',b:'feuer'},
 rofnacht:{t:1,m:'wald',b:'wald'},rofwald:{t:1,m:'wald',b:'wald'},rofwall:{t:1,m:'jagd',b:'wald'},rofstadt:{t:1,m:'jagd',b:'wald'},rofmorgen:{t:1,m:'summ',b:'morgen'},
 ravencity:{t:1,m:'raben',b:'raben'},gallows:{t:1,m:'raben',b:'raben'},gallows2:{t:1,m:'raben',b:'raben'},
 seals:{m:'angst',b:'wind'},crown:{m:'angst',b:'wind'},curse:{m:'verlust',b:'wind'},valhalla:{m:'verlust',b:'wind'},oasis:{m:'ruhe',b:'wind'},sandcity:{m:'morgen'},victory:{m:'morgen'},gates:{m:'morgen'},dawn:{m:'morgen',b:'morgen'}};
// Schleifen in Sekunden [Anfang, Ende]
const ML={angst:[13,24],drache:[2,23.816],jagd:[2,18],morgen:[2,21.2],raben:[2,16.88],ruhe:[2,13.52],summ:[2,18.8],verlust:[2,17.2],wald:[2,16.4]},BL={nacht:11,feuer:11,fluss:10,morgen:14,wind:14,wald:12,raben:11};
const VER=((document.querySelector('script[src*="introton.js"]')||{}).src||'').replace(/^[^?]*/,'');
const D={};// Datei -> {roh, buf, fertig}
let bus=null,mus=null,bett=null,ton=null,name=null;
const dateien=k=>{const s=SZ[k];return s?[s.t&&'t_'+k,s.m&&'m_'+s.m,s.b&&'b_'+s.b].filter(Boolean):[];};
function hole(n){if(D[n])return;const d=D[n]={fertig:false};fetch('./klang/'+n+'.mp3'+VER).then(r=>{if(!r.ok||/html/.test(r.headers.get('content-type')||''))throw 0;return r.arrayBuffer();}).then(a=>{d.roh=a;entpacke(d);}).catch(()=>{d.fertig=true;});}
function entpacke(d){const K=G.tonweg&&G.tonweg();if(!K||!d.roh)return;const a=d.roh;d.roh=null;try{K.ac.decodeAudioData(a,b=>{d.buf=b;d.fertig=true;},()=>{d.fertig=true;});}catch(e){d.fertig=true;}}
// Namen je Stelle der Liste: das zweite Mal dasselbe Bild heißt NAME2
function schluessel(liste){const z={};return liste.map(n=>{z[n]=(z[n]||0)+1;return z[n]>1&&SZ[n+z[n]]?n+z[n]:n;});}
function spiel(n,v,ein,schl,versatz){const K=G.tonweg(),d=D[n];if(!d||!d.buf)return null;const s=K.ac.createBufferSource(),g=K.ac.createGain(),t=K.ac.currentTime;s.buffer=d.buf;if(schl){s.loop=true;s.loopStart=schl[0];s.loopEnd=Math.min(schl[1],d.buf.duration);}
 g.gain.setValueAtTime(ein?.0001:v,t);if(ein)g.gain.linearRampToValueAtTime(v,t+ein);s.connect(g);g.connect(bus);s.start(t,versatz||0);return{n,s,g};}
function weg(q,z){if(!q)return;const t=G.tonweg().ac.currentTime;q.g.gain.cancelScheduledValues(t);q.g.gain.setValueAtTime(q.g.gain.value,t);q.g.gain.linearRampToValueAtTime(.0001,t+z);try{q.s.stop(t+z+.05);}catch(e){}}
const laut=(k,f)=>f*Math.pow(Math.max(0,Math.min(100,G.settings[k]))/100,1.6);
return{
 schluessel,
 lade(liste){for(const k of new Set(schluessel(liste)))dateien(k).forEach(hole);},
 // true, solange für die Szene noch etwas geladen wird
 wartet(k){if(!G.tonweg||!G.tonweg())return false;return dateien(k).some(n=>{const d=D[n];if(!d)return false;if(d.roh)entpacke(d);return !d.fertig;});},
 szene(k){const K=G.tonweg&&G.tonweg(),s=SZ[k];if(!K||!s)return;if(!bus){bus=K.ac.createGain();bus.connect(K.master);}
  if(!dateien(k).some(n=>D[n]&&D[n].buf)){/* nichts geladen: das vorige Bild nicht weiterklingen lassen */weg(mus,1);weg(bett,.5);weg(ton,.35);mus=bett=ton=name=null;return;}G.introTon=true;name=k;const mv=laut('vMusic',2.5),gv=laut('vSfx',1.5);
  if(!mus||mus.n!=='m_'+s.m){weg(mus,s.m==='drache'||s.m==='jagd'?.25:1.4);mus=s.m?spiel('m_'+s.m,mv,s.m==='drache'||s.m==='jagd'?0:.5,ML[s.m]):null;}
  if(!bett||bett.n!=='b_'+s.b){weg(bett,.5);bett=s.b?spiel('b_'+s.b,gv,.5,[.3,BL[s.b]-.3]):null;}
  weg(ton,.35);ton=s.t?spiel('t_'+k,gv,0):null;},
 // der Film der Szene fängt von vorn an
 nochmal(){if(!name||!SZ[name].t)return;weg(ton,.35);ton=spiel('t_'+name,laut('vSfx',1.5),0);},
 // so lange soll die Szene mindestens stehen, damit ihre Geräusche zu Ende erzählen (der Nachhall darf in die nächste reichen)
 dauer:()=>ton&&name?ton.s.buffer.duration-1.6:0,
 ende(z){z=z||.8;if(bus){weg(mus,z);weg(bett,z);weg(ton,Math.min(z,.5));}mus=bett=ton=name=null;for(const n in D)delete D[n];G.introTon=false;},
 stand:()=>({name,m:mus&&mus.n,b:bett&&bett.n,t:ton&&ton.n,da:Object.keys(D).filter(n=>D[n].buf).length,von:Object.keys(D).length})};};
