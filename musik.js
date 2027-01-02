// musik.js: Musik und Naturklänge im Spiel (Dateien in klang/, gebaut mit werkzeuge/ton/, Herkunft in klang/quellen*.txt).
// Jede Gegend hat eine kleine Liste von Stücken. Ein Stück spielt einmal, dann ist kurz nur die Natur zu hören, dann kommt das nächste.
// Geladen wird immer nur, was gerade klingt. Fehlen die Dateien (ohne Internet), springt die alte Musik aus sound.js ein.
'use strict';
(function(){
const G=window.G;if(!G||!G.setMood)return;
// Gegend: [Stücke am Tag, Stücke bei Nacht, Pause dazwischen in Sekunden]
const GEG={
 menu:[['o_titel','m_morgen'],0,4],
 stadt:[['m_morgen','o_nacht','m_summ'],['m_ruhe','o_nacht'],18],
 fell:[['o_fell','m_summ'],['m_wald','o_nacht'],14],
 basar:[['o_wueste','m_ruhe'],['o_wueste','o_nacht'],18],
 raben:[['o_raben','m_raben'],['m_raben','o_moor'],12],
 horst:[['o_frost','m_ruhe'],['o_nacht','o_frost'],16],
 hafen:[['o_frost','m_ruhe'],['o_nacht','o_frost'],16],
 glut:[['o_haus','m_ruhe'],['o_nacht','m_ruhe'],16],// Glutwacht: geborgen hinter den Mauern, draußen das Ascheland
 teich:[['m_ruhe','m_summ'],['o_nacht','m_ruhe'],18],// Dörfer in Moor und Nebel, die nicht zu Morhaven gehören
 taverne:[['o_dorf','o_markt'],0,10],teehaus:[['o_basar','o_wueste'],0,10],
 haus:[['o_haus','m_summ'],['o_haus','m_ruhe'],12],
 wiese:[['o_weite','m_ruhe'],['o_wildnacht','m_angst'],24],
 forst:[['o_weite','m_wald'],['o_wildnacht','m_wald','m_angst'],24],
 schnee:[['o_frost','m_verlust'],['o_frost','o_wildnacht'],24],
 wueste:[['o_wueste','m_verlust'],['o_wueste','o_wildnacht'],24],
 moor:[['o_moor','m_raben'],['o_moor','m_angst','o_wildnacht'],20],
 asche:[['o_asche','m_jagd'],0,20],
 dungeon:[['o_gewoelbe','m_angst'],0,26],
 d_feuer:[['o_asche','o_gewoelbe'],0,24],d_eis:[['m_verlust','o_gewoelbe'],0,26],d_wueste:[['o_gewoelbe','o_wueste'],0,26],d_gruft:[['o_gewoelbe','o_moor'],0,26],
 boss:[['o_kampf'],0,0],drache:[['m_drache'],0,0]};
// Stücke mit Schleife: [Anfang, Ende, Runden] in Sekunden, 0 Runden = ohne Ende
const SCHL={o_kampf:[.1,55.752,0],m_drache:[2,23.816,0],m_angst:[13,24,4],m_jagd:[2,18,4],m_morgen:[2,21.2,3],m_raben:[2,16.88,4],m_ruhe:[2,13.52,5],m_summ:[2,18.8,3],m_verlust:[2,17.2,4],m_wald:[2,16.4,4]};
const LAUT={m_drache:.62,m_jagd:.75,o_kampf:.8};
// Naturklang je Gegend: [Tag, Nacht], jeweils {Datei: Lautstärke}
const NAT={
 menu:[{n_wiese:.6}],stadt:[{n_wiese:.7},{b_nacht:.8}],fell:[{n_forst:.8},{b_wald:.9}],basar:[{n_wueste:.35},{b_nacht:.7}],raben:[{b_raben:.8}],hafen:[{n_meer:.6}],horst:[{n_schnee:.4}],glut:[{n_asche:.3}],
 teich:[{n_wiese:.6,n_sumpf:.25},{b_nacht:.7,n_sumpf:.25}],haus:[{b_feuer:.28}],taverne:[{b_feuer:.28}],teehaus:[{b_feuer:.28}],
 wiese:[{n_wiese:1},{b_nacht:1}],forst:[{n_forst:1},{b_wald:1}],schnee:[{n_schnee:.65}],wueste:[{n_wueste:.7}],moor:[{b_raben:.9},{b_raben:.7,n_sumpf:.3}],sumpf:[{n_sumpf:.8}],asche:[{n_asche:.6}],
 dungeon:[{n_hoehle:1}],d_feuer:[{n_asche:.6}],d_eis:[{n_hoehle:.7,n_schnee:.25}],d_wueste:[{n_hoehle:.5,n_wueste:.3}],d_gruft:[{n_hoehle:1}]};
// Dungeons mit eigener Stimmung, alle anderen sind 'dungeon'
const DUNG={shrine:'d_feuer',cellar:'d_feuer',drachen:'d_feuer',icecave:'d_eis',kristall:'d_eis',pyramid:'d_wueste',zisterne:'d_wueste',schlund:'d_wueste',sonnengrab:'d_wueste',abbey:'d_gruft',pestgruft:'d_gruft',rabenturm:'d_gruft',dornengrab:'d_gruft',koenigsgruft:'d_gruft',huegelgrab:'d_gruft'};
const BL={b_nacht:11,b_feuer:11,b_morgen:14,b_wind:14,b_wald:12,b_raben:11};
// einzelne Laute: Name in sound.js -> Aufnahmen. Mindestabstand in Sekunden
const EV={bird:[['e_vogel','e_vogel2','e_vogel3'],28],cuckoo:[[],0],owl:[['e_eule','e_kauz'],22],howl:[['e_wolf'],40],whisper:[['e_rabe'],18],drip:[['e_tropfen','e_tropfen2'],2],cricket:[[],0],frog:[[],0],chatter:[['e_schaf'],45],hahn:[['e_hahn'],50],moewe:[['e_moewe'],16]};
const VER=((document.querySelector('script[src*="musik.js"]')||{}).src||'').replace(/^[^?]*/,'');
let ac=null,mus=null,nat=null,mood='menu';
const D={};// Datei -> {buf, weg (Zeitpunkt eines Fehlers), zeit}
function wege(){if(ac)return true;const K=G.tonweg&&G.tonweg();if(!K)return false;ac=K.ac;mus=ac.createGain();mus.gain.value=0;mus.connect(K.master);nat=ac.createGain();nat.gain.value=0;nat.connect(K.master);return true;}
// mit 32 kHz entpackt: spart auf dem Handy ein Drittel Speicher
function entpacke(a,ok,nein){let c=ac;try{c=new (window.OfflineAudioContext||window.webkitOfflineAudioContext)(2,1,32000);}catch(e){}c.decodeAudioData(a,ok,nein);}
function hole(n){const d=D[n];if(d){d.zeit=ac.currentTime;if(!d.weg||ac.currentTime-d.weg<45)return d.buf||null;}const e=D[n]={zeit:ac.currentTime};const f=()=>{e.weg=ac.currentTime||.01;};
 fetch('./klang/'+n+'.mp3'+VER).then(r=>{if(!r.ok||/html/.test(r.headers.get('content-type')||''))throw 0;return r.arrayBuffer();}).then(a=>entpacke(a,b=>{e.buf=b;},f)).catch(f);return null;}
function raeume(){const t=ac.currentTime;for(const n in D){const d=D[n];if(d.buf&&t-d.zeit>(n[0]==='e'?60:8)&&!(akt&&akt.n===n)&&!betten[n])delete D[n];}}
const pegel=k=>Math.pow(Math.max(0,Math.min(100,G.settings[k]??70))/100,1.6);
// ---------- wo ist der Held ----------
function gegend(){if(mood==='menu'||!G.P)return'menu';
 if(mood==='boss'){const P=G.P;return G.mons.some(m=>m.boss&&!m.dead&&/drag|drache|ignarok/i.test(m.type+' '+m.boss)&&Math.hypot(m.x-P.x,m.y-P.y)<700)?'drache':'boss';}
 return platz();}
// der Ort selbst, ohne Rücksicht auf Kämpfe
function platz(){
 if(G.room){const d=G.room.id||'';return G.room.dungeon?DUNG[d]||'dungeon':/tav/.test(d)?(G.WORLD==='saharim'&&(d==='tavern'||d==='palm_tav')?'teehaus':'taverne'):'haus';}
 const x=Math.floor(G.P.x/G.TILE),y=Math.floor(G.P.y/G.TILE),b=G.biome(x,y),s=(G.townIdAt&&G.townIdAt(x,y))||(G.cV(x,y)<G.RV-1.5||(G.inBurg2&&G.inBurg2(x,y))?'city':null);
 // Eichenhain heißt in Saharim 'sand' und in Morhaven 'schwarz'
 if(s)return s==='fell'||s==='rotf'||s==='wurz'?'fell':s==='frost'?'hafen':s==='schild'?'horst':s==='palm'||(s==='sand'&&G.WORLD!=='saharim')?'basar':s==='glut'?'glut':s==='nebel'||s==='moor'?(G.WORLD==='morhaven'?'raben':'teich'):s==='dorn'?'raben':s==='city'&&G.WORLD!=='aldmark'?(G.WORLD==='saharim'?'basar':'raben'):'stadt';
 // feindliche Stadt Schwarzwall: Morhavens Walzer
 for(const o of G.TOWNS||[])if(o.hostile&&(o.see?G.SEE&&G.SEE.tief(x-o.x+.5,y-o.y+.5)<4:Math.hypot(x-o.x,y-o.y)<o.r))return'raben';
 return({meadow:'wiese',heath:'wiese',village:G.WORLD==='saharim'?'wueste':G.WORLD==='morhaven'?'moor':'wiese',forest:'forst',winter:'schnee',peaks:'schnee',desert:'wueste',dune:'wueste',swamp:'moor',dark:'moor',mist:'moor',ash:'asche',waste:'asche'})[b]||'wiese';}
const nachts=()=>!!(G.dayInfo&&G.P&&G.dayInfo().night);
// ---------- Musik ----------
const DRIN=/^(haus|taverne|teehaus|dungeon|d_.*)$/;
const INNEN=new Set(['stadt','fell','basar','raben','hafen','horst','glut','teich','haus','taverne','teehaus']);// zwischen Ort und Wildnis wechselt die Musik immer
let akt=null,ort='',soll='',seit=0,dann=0,will=null,fehlt=false;const nr={},stand={};
function blende(q,z){const t=ac.currentTime;q.g.gain.cancelScheduledValues(t);q.g.gain.setValueAtTime(q.g.gain.value,t);q.g.gain.linearRampToValueAtTime(0,t+z);try{q.s.stop(t+z+.05);}catch(e){}}
function aus(z){if(!akt)return;const t=ac.currentTime,S=SCHL[akt.n];if(!S&&t<akt.ende-15)stand[akt.n]={pos:akt.pos+t-akt.t,t};blende(akt,z);akt=null;}
function an(n,buf,ein){const s=ac.createBufferSource(),g=ac.createGain(),t=ac.currentTime+.03,S=SCHL[n],v=LAUT[n]||1;s.buffer=buf;let pos=0,ende;
 if(S){s.loop=true;s.loopStart=S[0];s.loopEnd=Math.min(S[1],buf.duration);ende=S[2]?t+S[0]+(S[1]-S[0])*S[2]:1e12;}
 else{const a=stand[n];if(a&&t-a.t<120)pos=a.pos;delete stand[n];ende=t+buf.duration-pos;}
 if(pos)ein=Math.max(ein,2.5);g.gain.setValueAtTime(ein?0:v,t);if(ein)g.gain.linearRampToValueAtTime(v,t+ein);
 if(S&&S[2]){g.gain.setValueAtTime(v,ende-7);g.gain.linearRampToValueAtTime(0,ende);}
 s.connect(g);g.connect(mus);s.start(t,pos);if(S&&S[2])s.stop(ende+.05);akt={n,s,g,t,pos,ende};}
function musik(){const t=ac.currentTime,o=gegend(),eil=/boss|drache|menu/.test(o+ort);
 if(o!==soll){soll=o;seit=t;}
 if(soll!==ort&&(eil||!ort||t-seit>(DRIN.test(soll)||DRIN.test(ort)?.6:4))){const war=ort;ort=soll;will=null;
  // dasselbe Stück passt auch hier: einfach weiterspielen
  const L=GEG[ort][0].concat(GEG[ort][1]||[]);if(!(akt&&L.includes(akt.n)&&!eil&&INNEN.has(ort)===INNEN.has(war))){const lief=!!akt;aus(/boss|drache/.test(ort)?.8:eil?2:4);dann=t+(/boss|drache/.test(ort)?0:/boss|drache/.test(war)?5:lief?2.2:.5);}}
 if(akt&&t>=akt.ende){akt=null;const p=GEG[ort][2];dann=t+p*(.7+Math.random()*.6);will=null;}
 if(akt||G.introTon)return;
 if(!will){const E=GEG[ort],L=E[1]&&nachts()?E[1]:E[0],k=ort+(L===E[1]?'n':'');nr[k]=(nr[k]??-1)+1;will=L[nr[k]%L.length];}
 if(dann-t<6){const b=hole(will),d=D[will];fehlt=!!(d&&d.weg);if(b&&t>=dann){an(will,b,ort==='boss'||ort==='drache'?.15:.4);fehlt=false;}}}
// ---------- Natur ----------
const betten={};
function natur(){const t=ac.currentTime,o=mood==='menu'?'menu':mood==='boss'?ort:ort,n=nachts();let N=NAT[o]||NAT[platz()]||{};
 if((o==='moor'||!NAT[o])&&G.P&&!G.room&&G.biome(Math.floor(G.P.x/G.TILE),Math.floor(G.P.y/G.TILE))==='swamp')N=NAT.sumpf;
 const W=G.introTon?{}:(n&&N[1])||N[0]||{};
 for(const k in betten)if(!W[k]){blende(betten[k],3);delete betten[k];}
 for(const k in W){const q=betten[k];if(q){if(q.v!==W[k]){q.v=W[k];q.g.gain.setTargetAtTime(W[k],t,1);}continue;}const b=hole(k);if(!b)continue;
  const s=ac.createBufferSource(),g=ac.createGain();s.buffer=b;s.loop=true;s.loopStart=.3;s.loopEnd=BL[k]?BL[k]-.3:22.3;g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(W[k],t+3);s.connect(g);g.connect(nat);s.start(t,.3+Math.random()*(s.loopEnd-.6));betten[k]={s,g,v:W[k]};}}
const zul={};
// gibt true zurück, wenn dieser Laut hier geregelt ist (sound.js lässt seinen künstlichen dann weg)
function laut(name,v){if(!ac||!Object.keys(betten).length)return false;
 if(name==='bird'){const h=G.dayInfo&&G.dayInfo();if(ort==='hafen')name='moewe';else if(ort==='stadt'&&h&&h.h>=5&&h.h<8)name='hahn';}else if(ort==='hafen'&&(name==='crack'||name==='chatter'))name='moewe';
 const E=EV[name];if(!E)return false;const t=ac.currentTime;if(!E[0].length||t-(zul[name]??-99)<E[1])return true;
 const n=E[0][Math.floor(Math.random()*E[0].length)],b=hole(n);if(!b)return true;zul[name]=t+Math.random()*E[1]*.6;
 const s=ac.createBufferSource(),g=ac.createGain();s.buffer=b;s.playbackRate.value=.95+Math.random()*.1;g.gain.value=(v||.8)*(name==='howl'?.1:name==='drip'?.3:.16);s.connect(g);
 if(ac.createStereoPanner){const p=ac.createStereoPanner();p.pan.value=Math.random()*1.4-.7;g.connect(p);p.connect(nat);}else g.connect(nat);s.start();return true;}
// ---------- Takt ----------
function tick(){if(!ac){if(!G.tonAn||!G.tonAn()||!wege())return;}if(ac.state!=='running')return;const t=ac.currentTime,mv=G.introTon?0:pegel('vMusic'),nv=G.settings.amb===false?0:1.05*pegel('vSfx');
 mus.gain.setTargetAtTime(mv,t,.15);nat.gain.setTargetAtTime(nv,t,.3);
 if(pegel('vMusic')>0)musik();else{ort='';if(akt)aus(.2);}
 if(nv>0)natur();raeume();}
setInterval(()=>{try{tick();}catch(e){if(!tick.f){tick.f=1;console.error('Musik',e);}}},250);
const alt=G.setMood;G.setMood=m=>{mood=m;alt(m);};
// Die alte Musik schweigt, solange die neue da ist
G.musik={platz,dran:()=>!fehlt,natur:()=>Object.keys(betten).length>0,laut,stand:()=>({ort,soll,stueck:akt&&akt.n,will,fehlt,betten:Object.keys(betten),geladen:Object.keys(D).filter(n=>D[n].buf),mb:Math.round(Object.values(D).reduce((a,d)=>a+(d.buf?d.buf.length*d.buf.numberOfChannels*4:0),0)/1e6)})};
})();
