// laden.js: Ladebildschirm mit echtem Fortschritt.
// 1. Start: holt alle Skripte aus <template id="spiel"> (index.html), zählt die Bytes mit und führt sie danach der Reihe nach aus.
// 2. Im Menü: holt die Modelle der 3D-Welt schon im Hintergrund.
// 3. Betreten der Welt (enterGame in ui.js): bleibt stehen, bis die Modelle da und die ersten Geländestücke gebaut sind. So lange steht das Spiel still (G.laedt).
// Die Ebenen des Titelbilds baut werkzeuge/ladebild.py, die Größenliste werkzeuge/ladegroessen.mjs.
'use strict';
(function(){
const $=i=>document.getElementById(i),boot=$('boot'),fuell=$('bootF'),satz=$('bootT'),proz=$('bootP'),dauerT=$('bootR'),tip=$('bootTip'),knopf=$('bootK');
// Name:KB oder Name:KB/KB gepackt
const GROESSEN='bewegung.js:64/47 core.js:938/354 dialoge.js:137/55 einrichtung.js:107/27 icons-art.js:2905/2122 r2d.js:270/83 r3d.js:558/206 r3m.js:128/51 ui.js:253/92 aussen.bin:3060/1979 aussen_f.webp:338 aussen_n.webp:584 baer.bin:182/115 baer_f.webp:36 banshee.bin:340/181 banshee_f.webp:162 banshee_n.webp:301 bart_f.bin:749/336 bart_m.bin:739/326 basilisk.bin:277/163 basilisk_f.webp:83 basilisk_n.webp:196 bau.bin:3778/1544 bau_f.webp:446 bau_n.webp:668 baumhirte.bin:534/282 baumhirte_f.webp:120 baumhirte_n.webp:270 bergbau.bin:267/169 bergbau_f.webp:185 boden_erde.webp:63 boden_gras.webp:386 bueffel.bin:275/120 bueffel_f.webp:102 bueffel_n.webp:271 daemon.bin:288/169 daemon_f.webp:88 daemon_n.webp:265 drache.bin:485/251 drache_f.webp:217 drache_n.webp:546 echse.bin:239/148 echse_f.webp:82 echse_n.webp:193 egel.bin:94/62 egel_f.webp:72 egel_n.webp:243 einhorn.bin:239/139 einhorn_f.webp:61 einhorn_n.webp:90 fledermaus.bin:133/79 fledermaus_f.webp:68 fledermaus_n.webp:193 frau.bin:962/592 frau_f.webp:136 frau_n.webp:105 frostriese.bin:280/164 frostriese_f.webp:142 frostriese_n.webp:334 fuchs.bin:155/105 fuchs_f.webp:54 geier.bin:264/130 geier_f.webp:88 geier_n.webp:198 geist.bin:290/161 geist_f.webp:153 geist_n.webp:294 gesicht.webp:76 gesichtf.webp:117 gesichtr.webp:133 goblin.bin:219/135 goblin_f.webp:112 goblin_n.webp:175 golem.bin:225/135 golem_f.webp:135 golem_n.webp:320 grauzwerg.bin:254/155 grauzwerg_f.webp:133 grauzwerg_n.webp:270 greif.bin:333/170 greif_f.webp:96 greif_n.webp:166 guerteltier.bin:151/90 guerteltier_f.webp:122 guerteltier_n.webp:237 haar_f.webp:170 haar_n.webp:101 haare2_f.bin:4121/2020 haare2_m.bin:4121/2020 haare_f.bin:6152/3107 haare_m.bin:6136/3094 haende.bin:309/205 harpyie.bin:300/148 harpyie_f.webp:89 harpyie_n.webp:239 hase.bin:98/61 hase_f.webp:110 hase_n.webp:245 hausrat.bin:1588/884 hausrat_f.webp:600 haut_f.bin:618/433 haut_f_f.webp:36 haut_m.bin:629/437 haut_m_f.webp:36 hirsch.bin:195/116 hirsch_f.webp:52 hirsch_n.webp:137 kaefer.bin:149/85 kaefer_f.webp:61 kaefer_n.webp:222 kamel.bin:159/104 kamel_f.webp:69 kamel_n.webp:129 katze.bin:109/67 katze_f.webp:103 katze_n.webp:181 keiler.bin:155/106 keiler_f.webp:22 kleid.bin:931/571 kleid_f.webp:120 kleid_m.bin:669/399 kleid_m_f.webp:130 kleid_m_n.webp:90 kleid_n.webp:96 kobold.bin:227/138 kobold_f.webp:127 kobold_n.webp:199 krabbler.bin:159/89 krabbler_f.webp:75 krabbler_n.webp:232 kroete.bin:168/106 kroete_f.webp:134 kroete_n.webp:326 krokodil.bin:310/173 krokodil_f.webp:63 krokodil_n.webp:180 land_fels_f.webp:197 land_fels_n.webp:245 mensch.bin:696/416 mensch_f.webp:128 mensch_n.webp:97 minotaurus.bin:269/161 minotaurus_f.webp:89 minotaurus_n.webp:306 moebel.bin:4129/2608 moebel_f.webp:949 muecke.bin:70/46 muecke_f.webp:42 muecke_n.webp:144 mumie.bin:258/159 mumie_f.webp:221 mumie_n.webp:286 natur.bin:1204/758 natur_f.webp:888 natur_n.webp:99 ork.bin:276/168 ork_f.webp:133 ork_n.webp:228 orte.bin:5277/2938 orte_f.webp:850 pferd.bin:230/134 pferd_f.webp:52 pferd_n.webp:90 phoenix.bin:259/128 phoenix_f.webp:69 phoenix_n.webp:167 pilz.bin:234/140 pilz_f.webp:201 pilz_n.webp:334 pinguin.bin:108/68 pinguin_f.webp:75 pinguin_n.webp:233 ranke.bin:292/172 ranke_f.webp:95 ranke_n.webp:220 ratte.bin:173/109 ratte_f.webp:46 rs_buch_m.bin:136/56 rs_buch_m_f.webp:127 rs_buch_m_n.webp:182 rs_dorf_f.bin:498/299 rs_dorf_f_f.webp:89 rs_dorf_f_n.webp:99 rs_dorf_m.bin:475/286 rs_dorf_m_f.webp:89 rs_dorf_m_n.webp:101 rs_dorn_f_f.webp:48 rs_dorn_f_n.webp:25 rs_dorn_m_f.webp:46 rs_dorn_m_n.webp:25 rs_faser_f.bin:634/380 rs_faser_f_f.webp:199 rs_faser_f_n.webp:219 rs_faser_m.bin:612/366 rs_faser_m_f.webp:195 rs_faser_m_n.webp:223 rs_geraet_m.bin:175/84 rs_geraet_m_f.webp:127 rs_geraet_m_n.webp:162 rs_gross_m.bin:76/39 rs_gross_m_f.webp:54 rs_gross_m_n.webp:40 rs_hut_f.bin:316/170 rs_hut_f_f.webp:155 rs_hut_f_n.webp:135 rs_hut_m.bin:316/170 rs_hut_m_f.webp:155 rs_hut_m_n.webp:135 rs_mantel_f.bin:167/104 rs_mantel_f_f.webp:55 rs_mantel_f_n.webp:36 rs_mantel_m.bin:152/96 rs_mantel_m_f.webp:57 rs_mantel_m_n.webp:35 rs_mor_f.bin:139/74 rs_mor_f_f.webp:92 rs_mor_f_n.webp:145 rs_mor_m.bin:139/75 rs_mor_m_f.webp:92 rs_mor_m_n.webp:148 rs_pelz_f.bin:684/405 rs_pelz_f_f.webp:217 rs_pelz_f_n.webp:58 rs_pelz_m.bin:678/400 rs_pelz_m_f.webp:217 rs_pelz_m_n.webp:58 rs_ritter_f.bin:433/240 rs_ritter_f_f.webp:184 rs_ritter_f_n.webp:69 rs_ritter_m.bin:440/242 rs_ritter_m_f.webp:191 rs_ritter_m_n.webp:72 rs_robe_f.bin:150/95 rs_robe_f_f.webp:137 rs_robe_f_n.webp:163 rs_robe_m.bin:140/89 rs_robe_m_f.webp:131 rs_robe_m_n.webp:167 rs_rock_f.bin:50/30 rs_rock_f_f.webp:36 rs_rock_f_n.webp:33 rs_rock_m.bin:51/30 rs_rock_m_f.webp:37 rs_rock_m_n.webp:36 rs_sah_f.bin:234/129 rs_sah_f_f.webp:159 rs_sah_f_n.webp:44 rs_sah_m.bin:242/133 rs_sah_m_f.webp:170 rs_sah_m_n.webp:52 rs_sattel_m.bin:332/178 rs_sattel_m_f.webp:192 rs_sattel_m_n.webp:89 rs_schuppen_f.bin:362/194 rs_schuppen_f_f.webp:127 rs_schuppen_f_n.webp:34 rs_schuppen_m.bin:354/188 rs_schuppen_m_f.webp:127 rs_schuppen_m_n.webp:33 rs_stange_m.bin:147/78 rs_stange_m_f.webp:76 rs_stange_m_n.webp:67 rs_steinzeug_m.bin:246/99 rs_steinzeug_m_f.webp:111 rs_steinzeug_m_n.webp:183 rs_tier_f.bin:458/256 rs_tier_f_f.webp:179 rs_tier_f_n.webp:151 rs_tier_m.bin:457/256 rs_tier_m_f.webp:180 rs_tier_m_n.webp:155 rs_umhang_f.bin:104/64 rs_umhang_f_f.webp:42 rs_umhang_f_n.webp:34 rs_umhang_m.bin:104/64 rs_umhang_m_f.webp:42 rs_umhang_m_n.webp:35 rs_waechter_f_f.webp:26 rs_waechter_m_f.webp:27 rs_waffe_m.bin:152/70 rs_waffe_m_f.webp:107 rs_waffe_m_n.webp:101 rs_waldlaeufer_f.bin:426/251 rs_waldlaeufer_f_f.webp:189 rs_waldlaeufer_f_n.webp:225 rs_waldlaeufer_m.bin:403/233 rs_waldlaeufer_m_f.webp:188 rs_waldlaeufer_m_n.webp:236 rs_werkzeug_m_f.webp:39 rs_werkzeug_m_n.webp:45 rs_wucht_m.bin:140/75 rs_wucht_m_f.webp:113 rs_wucht_m_n.webp:68 sandwurm.bin:320/187 sandwurm_f.webp:167 sandwurm_n.webp:281 schaf.bin:138/79 schaf_f.webp:175 schaf_n.webp:322 schildkroete.bin:195/120 schildkroete_f.webp:116 schildkroete_n.webp:295 schlange.bin:158/98 schlange_f.webp:44 schlange_n.webp:107 schleim.bin:134/75 schleim_f.webp:85 schleim_n.webp:144 schrecke.bin:151/86 schrecke_f.webp:100 schrecke_n.webp:264 skelett.bin:348/204 skelett_f.webp:218 skelett_n.webp:262 skorpion.bin:257/162 skorpion_f.webp:99 skorpion_n.webp:148 spar.bin:4113/3073 spinne.bin:236/142 spinne_f.webp:93 spinne_n.webp:236 stuben.bin:5417/3052 stuben_f.webp:883 troll.bin:281/173 troll_f.webp:146 troll_n.webp:360 werwolf.bin:249/148 werwolf_f.webp:112 werwolf_n.webp:313 wespe.bin:104/66 wespe_f.webp:49 wespe_n.webp:199 wolf.bin:142/98 wolf_f.webp:94 zentaur.bin:157/104 zentaur_f.webp:71 zentaur_n.webp:133 zerberus.bin:331/190 zerberus_f.webp:63 zerberus_n.webp:277 zombie.bin:248/154 zombie_f.webp:132 zombie_n.webp:217 intro_menu.webp:58 aldmark.bin:3311/1058 morhaven.bin:891/317 saharim.bin:718/260';
const GR={};for(const e of GROESSEN.split(' ')){const m=/^(.+):(\d+)(?:\/(\d+))?$/.exec(e);if(m)GR[m[1]]=[+m[2],+(m[3]||m[2])];}
const name=u=>u.replace(/[?#].*/,'').split('/').pop(),warte=ms=>new Promise(r=>setTimeout(r,ms));
// zwei Bilder abwarten; im verdeckten Tab ruht requestAnimationFrame, dann genügt die Zeit
const bild=()=>new Promise(r=>{let n=0;const f=()=>{if(!n++)requestAnimationFrame(()=>requestAnimationFrame(f));else r();};f();setTimeout(r,120);});

// ---------- Messen ----------
// Ein Posten je Datei. Gezählt wird in KB, wie sie über die Leitung gehen.
function zaehler(){const P=[];return{P,
 neu(u){const g=GR[name(u)]||[20,20],p={g:g[1],roh:g[0]*1024,da:0,k:0};P.push(p);return{plus(n){p.da+=n;p.k=Math.min(.98,p.da/p.roh);},fertig(){p.k=1;}};},
 get alles(){let s=0;for(const p of P)s+=p.g;return s;},get da(){let s=0;for(const p of P)s+=p.g*p.k;return s;}};}
// Antwort durchreichen und dabei mitzählen
async function lesen(r,z){if(!r.body||!r.body.getReader){const b=await r.arrayBuffer();z.fertig();return b;}const l=r.body.getReader(),T=[];let n=0;for(;;){const {done,value}=await l.read();if(done)break;T.push(value);n+=value.length;z.plus(value.length);}z.fertig();const b=new Uint8Array(n);let o=0;for(const t of T){b.set(t,o);o+=t.length;}return b.buffer;}

// ---------- Anzeige ----------
let stand=0,offen=true,tempo=null;
const mb=k=>(k/1024).toFixed(k<10240?1:0).replace('.',',');
// s = Dauer in Sekunden: der Balken gleitet so lange zum Ziel, auch während gerechnet wird (die Zahl bleibt dann stehen)
function zeig(p,t,s){const von=stand;p=Math.max(stand,Math.min(100,p));stand=p;fuell.style.transition='transform '+(s||.35)+'s '+(s>.5?'cubic-bezier(.2,.5,.6,1)':'ease-out');fuell.style.transform='translateX('+(p-100)+'%)';{const q=Math.floor(s>.5?von:p);proz.textContent=q+' %';boot.setAttribute('aria-valuenow',q);}if(t)satz.textContent=t;}
// Restzeit aus dem Tempo der letzten Sekunden, erst wenn genug gemessen ist
function restzeit(z){const n=performance.now(),da=z.da;if(!tempo||tempo.z!==z)tempo={z,L:[[n,da]]};const L=tempo.L;if(n-L[L.length-1][0]>240)L.push([n,da]);while(L.length>2&&n-L[0][0]>5000)L.shift();const dt=(n-L[0][0])/1000,v=(da-L[0][1])/dt;if(dt<1.5||!(v>0)){dauerT.textContent='';return 0;}const r=(z.alles-da)/v;dauerT.textContent=r>90?'noch etwa '+Math.round(r/60)+' Minuten':r>3?'noch etwa '+(r>15?Math.round(r/5)*5:Math.ceil(r))+' Sekunden':'';return r;}
let tipUhr=0;const TIPS=[
 'Beim Schmied kannst du Ausrüstung umschmieden. Sie bekommt dann neue Werte.','Am Auftragsbrett der Gilde steigst du vom Bronze- bis zum Adamantit-Rang auf.','Schlafen kannst du ab 21 Uhr. Im eigenen, gemütlichen Bett erholst du dich am besten.','An Büschen vor den Mauern wachsen Waldbeeren. Einfach pflücken.','Runensteine halten den Aschenfluch von Dörfern fern, auch von Fietes Weiher.','Weiche glühenden Kreisen der Bosse mit der Rolle aus.','Greta verkauft Rucksäcke, die dein Inventar vergrößern.','Kartograf Edwin trägt Städte auf deiner Karte ein, gegen gutes Gold.','Jagdtrophäen verkaufst du am besten bei der Abenteurergilde.','Bäcker Bernd backt aus Feldfrüchten Gerichte, die dich stärken.','Drei Karotten, und ein Pferd vertraut dir.','Einzigartige Gegenstände leuchten rot und fallen meist von Bossen.','Jeder neue Spielstand verteilt Bäume, Blumen und Büsche neu.','Im Guide-Buch steht, was jeder Händler anbietet.','Viele Dorfbewohner haben eigene Anliegen. Ein Abstecher lohnt sich.'];let tipI=Math.floor(Math.random()*TIPS.length);
function tipps(an){clearInterval(tipUhr);if(!an)return;const n=()=>{tip.style.opacity=0;setTimeout(()=>{tip.textContent=TIPS[tipI++%TIPS.length];tip.style.opacity=1;},450);};tip.textContent=TIPS[tipI++];tipUhr=setInterval(n,7000);}
// Bild: Titelbild in Ebenen, für die beiden anderen Reiche ihre Hauptstadt
const REICH={saharim:'intro_sandcity',morhaven:'intro_ravencity'},NAME={aldmark:'Aldmark',saharim:'Saharim',morhaven:'Morhaven'};
function szene(w){const b=REICH[w];boot.classList.toggle('flach',!!b);$('bootH').textContent=w?NAME[w]||NAME.aldmark:'Aschenkrone';$('bootH2').textContent=w?'Aschenkrone · Die Chroniken von Eldmar':'Die Chroniken von Eldmar';if(b)$('bootS').style.backgroundImage='url(bilder/'+b+'.webp)';}
function auf(w){offen=true;stand=0;tempo=null;szene(w);knopf.hidden=true;dauerT.textContent='';fuell.style.transition='none';fuell.style.transform='translateX(-100%)';boot.style.transition='none';boot.classList.remove('zu');boot.style.display='';void boot.offsetWidth;boot.style.transition='';tipps(1);}
function zu(){if(!offen)return;offen=false;knopf.hidden=true;dauerT.textContent='';boot.classList.add('zu');setTimeout(()=>{if(!offen){boot.style.display='none';tipps(0);}},950);}
function fehler(){tipps(0);satz.textContent='Die Verbindung ist abgebrochen.';dauerT.textContent='';tip.textContent='Prüfe dein Internet. Deine Spielstände sind sicher.';knopf.textContent='Nochmal versuchen';knopf.hidden=false;knopf.onclick=()=>location.reload();}

// ---------- 1. Start ----------
// Wie lange das Berechnen auf diesem Gerät beim letzten Mal gedauert hat. Damit stimmt der Anteil im Balken.
const MK='aschen_ladezeit';let alt=null;try{alt=JSON.parse(localStorage.getItem(MK));}catch(e){}
let pend=null;try{pend=JSON.parse(sessionStorage.getItem('aschen_pend')||'null');}catch(e){}
const direkt=!!(pend&&pend.a==='load');   // Wechsel in ein anderes Reich: der Bildschirm bleibt bis in die Welt stehen
let welt0=null;try{welt0=new URLSearchParams(location.search).get('world')||localStorage.getItem('aschen_world');}catch(e){}
async function start(){
 const urls=[...$('spiel').content.querySelectorAll('script[src]')].map(s=>s.getAttribute('src')),z=zaehler(),t0=performance.now();
 // Anteil des Holens am Start: gemessen, sonst geschätzt. Beim Reichswechsel ist der Start nur der kleinere Teil des Balkens.
 const ende=direkt?22:100,teil=ende*(alt&&alt.h>=0&&alt.c>0?Math.min(.85,Math.max(.3,alt.h/(alt.h+alt.c+alt.r))):.7);
 const uhr=setInterval(()=>{zeig(teil*z.da/z.alles,'Das Spiel wird geladen · '+mb(z.da)+' von '+mb(z.alles)+' MB');restzeit(z);},120);
 const holen=async(u,p)=>{for(let v=0;;v++)try{const r=await fetch(u);if(!r.ok)throw new Error(r.status);await lesen(r,p);return;}catch(e){if(v>2)throw e;await warte(700*(v+1)*(v+1));}};
 // Titelbild des Hauptmenüs gleich mitholen, damit der Ladebildschirm ohne Sprung hineinübergeht (filmbild.js nimmt es aus dem Zwischenspeicher)
 let m3=true;try{m3=(JSON.parse(localStorage.getItem('eichenhain_settings_v2')||'{}').mode||'3d')==='3d';}catch(e){}
 const titel=direkt||!m3||!urls.some(u=>/^filmbild\.js/.test(u))?null:Promise.all(['intro_menu.webp','intro_menu_t.webp'].map(n=>new Promise(ok=>{const p=z.neu(n),i=new Image();i.onload=i.onerror=()=>{p.fertig();ok();};i.src='./bilder/'+n+(/\?.*/.exec(urls[0])||[''])[0];})));
 // Fertig berechnete Karte der Welt (core.js, werkzeuge/karten.mjs). Klappt das nicht, rechnet core.js sie selbst aus, deshalb wird darauf auch nicht lange gewartet
 const kn='./karten/'+(REICH[welt0]?welt0:'aldmark')+'.bin',kp=z.neu(kn),karte=fetch(kn+(/\?.*/.exec(urls[0])||[''])[0]).then(r=>r.ok?lesen(r,kp):null).then(b=>{window.AKKarte=b;},()=>{}).then(()=>kp.fertig());
 try{await Promise.all(urls.map(u=>[u,z.neu(u)]).map(([u,p])=>holen(u,p)));await Promise.race([karte,warte(4000)]);}catch(e){clearInterval(uhr);console.error('Laden',e);fehler();return;}
 clearInterval(uhr);dauerT.textContent='';const t1=performance.now();
 const lauf=L=>Promise.all(L.map(u=>new Promise((ok,no)=>{const s=document.createElement('script');s.async=false;s.onload=ok;s.onerror=()=>no(new Error(u));s.src=u;document.body.appendChild(s);})));
 // core.js berechnet die Welt am Stück; der Balken gleitet derweil in der Zeit weiter, die es zuletzt gebraucht hat
 const k=urls.findIndex(u=>/^core\.js/.test(u)),rc=alt&&alt.c>0?alt.c/(alt.c+alt.r):.7;
 try{zeig(teil+1);await lauf(urls.slice(0,k));zeig(teil+(ende-teil)*rc,'Die Welt wird berechnet',Math.max(.4,(alt&&alt.c||900)/1000));await bild();
  const c0=performance.now();await lauf([urls[k]]);const c1=performance.now();
  zeig(direkt?20:97,'Burgen, Wälder und Drachen erwachen',Math.max(.35,(alt&&alt.r||400)/1000));await bild();const c2=performance.now();await lauf(urls.slice(k+1));const c3=performance.now();
  try{localStorage.setItem(MK,JSON.stringify({h:Math.round(t1-t0),c:Math.round(c1-c0),r:Math.round(c3-c2)}));}catch(e){}
 }catch(e){console.error('Laden',e);fehler();return;}
 if(direkt){zeig(22);await warte(1500);if(!inWelt)zu();return;}   // ui.js ruft gleich enterGame auf
 if(titel)await Promise.race([titel,warte(3000)]);zeig(100,'Bereit');await bild();await warte(titel?500:250);if(!inWelt)zu();setTimeout(vorladen,300);
}

// ---------- 2. Modelle der 3D-Welt ----------
let vor=null;const fertigL=[];
const brauchtModelle=()=>{const G=window.G;return !!(G&&G.R3D&&G.R3D.laden&&G.settings.mode==='3d'&&G.settings.quality!=='low');};
function vorladen(){
 if(vor)return vor;if(!brauchtModelle()){danachAb();return null;}
 const z=zaehler(),of=window.fetch,OI=window.Image,B=[];vor={z,fertig:false};
 // Nur während dieses einen Aufrufs mitzählen, welche Dateien die Modellteile anfordern
 window.fetch=(u,o)=>{const p=z.neu(String(u));return of.call(window,u,o).then(async r=>{if(!r.ok){p.fertig();return r;}const b=await lesen(r,p);return new Response(b,{status:200,headers:{'content-type':r.headers.get('content-type')||''}});},e=>{p.fertig();throw e;});};
 window.Image=function(w,h){const i=new OI(w,h);B.push(i);return i;};
 let L;try{L=window.G.R3D.laden();}finally{window.fetch=of;window.Image=OI;}
 for(const i of B){const p=z.neu(i.src);i.addEventListener('load',p.fertig);i.addEventListener('error',p.fertig);}
 vor.p=Promise.resolve(L).catch(e=>console.warn('Modelle',e)).then(()=>{vor.fertig=true;danachAb();});
 {const w=window.G.WORLD;if(REICH[w])new OI().src='bilder/'+REICH[w]+'.webp';}
 return vor;}
function danachAb(){while(fertigL.length)try{fertigL.shift()();}catch(e){console.warn(e);}}

// ---------- 3. Welt betreten ----------
let inWelt=false;
// o.los = Spiel starten, o.fertig = Bildschirm ist weg
async function welt(o){
 if(inWelt)return;inWelt=true;const G=window.G;
 if(!direkt||!offen)auf(G.WORLD);const ab=stand,p=(k,t,s)=>zeig(ab+(100-ab)*k,t,s);
 try{const v=vorladen();let A=.05;   // Anteil, ab dem gebaut wird: sind die Modelle schon da, ist Bauen fast alles
  if(v&&!v.fertig){A=.87;let weiter=false;const t0=performance.now(),g=v.z.alles,uhr=setInterval(()=>{const z=v.z;p(.85*z.da/z.alles,'Die Welt wird geladen · '+mb(z.da)+' von '+mb(z.alles)+' MB');const r=restzeit(z);
    if(knopf.hidden&&performance.now()-t0>9000&&(r>8||!r)){knopf.textContent='Schon losspielen, der Rest lädt nach';knopf.hidden=false;knopf.onclick=()=>{weiter=true;};}},120);
   await Promise.race([v.p,(async()=>{while(!weiter)await warte(100);})()]);clearInterval(uhr);knopf.hidden=true;dauerT.textContent='';}
  p(A,'Gelände und Häuser werden gebaut');await bild();G.laedt=true;o.los();
  // Fertig, wenn zwei Bilder lang kein Geländestück mehr fehlt
  const R=G.R3D,t1=performance.now();let ruhe=0,max=1;for(let n=0;ruhe<2&&performance.now()-t1<20000;n++){await bild();if(G.settings.mode!=='3d'||!R.ok)break;const f=G.room?0:R._offen||0;max=Math.max(max,f);if(n)p(A+(.97-A)*(1-f/max));ruhe=n>1&&!f&&!R._built?ruhe+1:0;}
  p(1,'Bereit');
 }catch(e){console.error('Laden',e);if(!G.laedt)o.los();}
 G.laedt=false;inWelt=false;zu();if(o.fertig)o.fertig();
}
window.AKLaden={start,welt,vorladen,
 // wahr, solange der Bildschirm beim Betreten der Welt steht (die Apps fragen sonst mittendrin nach einem Neustart)
 get laeuft(){return inWelt;},
 // f läuft, sobald die Modelle da sind (oder keine gebraucht werden), spätestens nach zwei Minuten
 danach(f){if(vor&&vor.fertig){f();return;}let e=0;const g=()=>{if(!e++)f();};fertigL.push(g);setTimeout(g,120000);}};
if(direkt)szene(welt0||'aldmark');tipps(1);
{const f=$('bootFunken');for(let i=0;i<26;i++){const e=document.createElement('i'),n=Math.random();e.style.cssText='left:'+Math.random()*100+'%;--g:'+(2+n*n*5).toFixed(1)+'px;--x:'+(Math.random()*160-40).toFixed(0)+'px;animation-duration:'+(6+Math.random()*8).toFixed(1)+'s;animation-delay:-'+(Math.random()*14).toFixed(1)+'s';f.appendChild(e);}}
})();
