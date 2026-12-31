// Aschenkrone · tagesablauf.js: was die Figuren abends und nachts tun.
// Zeit t: 0 ist 06:00 Uhr, 30 sind eine Stunde, 720 ein Tag. Ein Plan reicht von 06:00 bis 06:00, die Nacht gehört also zum Abend davor.
// core.js (want) fragt G.abendWant. Antwort: {b: Haus, spot, act}, null = draußen (Arbeit oder Spaziergang laut JOBS).
(function(){'use strict';
const A=G.ablauf;if(!A)return;const {T,h2}=G,U=h=>((h+18)%24)*30;
// Neigung am Abend, die erste zählt am meisten: g Taverne, l lesen, a weiter arbeiten, w am Feuer sitzen, s noch eine Runde draußen.
// bett und auf in Uhrzeit, werk = womit die Figur abends arbeitet (Schlüssel aus WERK)
const HAND={schmied:[['anvil'],'hammer'],trank:[['cauldron','shelf'],'brew'],holz:[['bench','table'],'saw'],web:[['loom','wheel','table'],'spin'],naht:[['table','bench'],'sew'],schreib:[['desk','table'],'write'],back:[['oven','table'],'knead'],gold:[['desk','table','counter'],'count'],flick:[['bench','table'],'mend']};
const ART={
 mara:{a:'al',werk:'trank',bett:23.3},gunnar:{a:'gw'},hilda:{a:'ga',werk:'schmied'},bernd:{a:'wl',werk:'back',bett:20,auf:2.6},greta:{a:'gs',werk:'gold'},
 lukas:{a:'g',musik:1,bett:0.5},anselm:{a:'ls',bett:21.3},jorg:{a:'wg',bett:20.7,auf:5},hedwig:{a:'wl',bett:20.5},berta:{a:'sl',werk:'naht'},linde:{a:'sl',werk:'naht'},
 isolde:{a:'lg',werk:'schreib',bett:0},edwin:{a:'al',werk:'schreib',bett:0.3},matthes:{a:'gs',bett:21.7,auf:5.3},holger:{a:'ag',werk:'holz'},flora:{a:'sl',werk:'flick'},baldur:{a:'ga',werk:'schreib'},wenda:{a:'al',werk:'trank'},
 fiete:{a:'s',lang:23,bett:23.5},sven:{a:'gw',werk:'gold'},ylva:{a:'gl',musik:1},durin:{a:'ag',werk:'schmied',bett:23.7},brann:{a:'lg',werk:'schreib'},wendla:{a:'al',werk:'trank'},finn:{a:'ag',werk:'holz'},hakim:{a:'gs',werk:'gold'},
 olaf:{a:'gw',auf:5.5},freya:{a:'al',werk:'web'},knut:{a:'gs'},sigrun:{a:'ag',werk:'gold'},hanne:{a:'ga',werk:'gold'},gesa:{a:'gw',auf:5.5},jan:{a:'gs'},wiebke:{a:'gw'},ansgar:{a:'ga',werk:'gold'},bodo:{a:'ws',bett:21.5},rika:{a:'sg',bett:21,auf:4.8},
 kraut:{a:'la',werk:'trank'},leyla:{a:'ag',werk:'gold'},amir:{a:'gs'},nadia:{a:'al',werk:'web'},tarik:{a:'aw',werk:'flick'},mauz:{a:'as',werk:'trank'},wuffel:{a:'gs'},nala:{a:'aw',werk:'web'},ulf:{a:'gw'},randver:{a:'ag',werk:'holz'},skeggi:{a:'wl',bett:21.5},
 rike:{a:'as',werk:'gold',bett:1,auf:6.6},jost:{a:'wa',werk:'flick'},oswin:{a:'sw',lang:23.5,bett:0},moorhexe:{a:'sa',werk:'trank',lang:23,bett:1},seherin:{a:'sl',lang:23.5,bett:1},odo:{a:'ga',werk:'gold',bett:0.5}};
const BAUER=/_farm$/,FRUEH={a:'wl',bett:20.6,auf:5};
const art=n=>n._art||(n._art=n.child?{a:'swl',bett:20,auf:6.8}:ART[n.id]||(/^smith_/.test(n.id)?{a:'ga',werk:'schmied'}:/^pot_/.test(n.id)?{a:'al',werk:'trank'}:n.job22&&!n.bed22?{a:'gw'}:BAUER.test((A.houseOf(n)||{}).id||'')&&!n.lord?FRUEH:{a:['gw','wl','sg','lw'][Math.floor(zahl(n,1)*4)]}));
const saat=n=>n._saat||(n._saat=[...n.id].reduce((s,c)=>(s*33+c.charCodeAt(0))%99991,7));
const zahl=(n,k)=>h2(saat(n),k,4711);
// Nachtwache: Wer in einer Gruppe zusammen wohnt oder dient, wechselt sich jede Nacht ab und schläft am Vormittag danach aus
const WACHEN=[['otto','konrad'],['dieter','ilse','gerd']],WG={};WACHEN.forEach(g=>g.forEach((id,i)=>WG[id]=[g,i]));
const nachtDienst=(n,tag)=>{const w=WG[n.id];return !!w&&((tag%w[0].length)+w[0].length)%w[0].length===w[1];};
const ALLEIN=/^wache_(frost|moor|wald|sand|fell|schild)$/;
// Welche Möbel ein Raum hat, einmal gezählt. platz() nimmt das erste passende
const FELD={table:'TABLE',desk:'DESK',bench:'BENCH',divan:'DIVAN',shelf:'SHELF',hearth:'HEARTH',loom:'LOOM',wheel:'WHEEL',oven:'OVEN',cauldron:'CAULDRON',anvil:'ANVIL',counter:'COUNTER',bed:'BED'};
function moebel(r){if(r._moe)return r._moe;const da=new Set();for(let y=r.y0;y<r.y0+r.h;y++)for(let x=r.x0;x<r.x0+r.w;x++)da.add(G.tileAt(x,y));const m={};for(const k in FELD)if(da.has(T[FELD[k]]))m[k]=1;return r._moe=m;}
const platz=(b,L)=>{const m=moebel(b.room);return L.find(k=>m[k])||null;};
function taetig(n,b,a){const w=HAND[(art(n).werk)||'flick'];let s;
 if(a==='a'&&(s=platz(b,w[0])))return{b,spot:s,act:w[1]==='spin'&&s==='table'?'sew':w[1]};
 if(a==='l'&&(s=platz(b,['desk','divan','bench','table'])))return{b,spot:s,act:'read'};
 if((s=platz(b,['hearth'])))return{b,spot:s,act:'warm'};
 return{b,spot:platz(b,['table','divan'])||'any',act:'eat'};}
// Plätze in der Taverne: so viele Gäste wie freie Plätze an den Tischen, höchstens 9
function sitze(b){const r=b.room;if(r._sitz!=null)return r._sitz;const s=new Set();for(let y=r.y0;y<r.y0+r.h;y++)for(let x=r.x0;x<r.x0+r.w;x++)if(G.tileAt(x,y)===T.TABLE)for(const [dx,dy] of [[0,1],[0,-1],[1,0],[-1,0]]){const X=x+dx,Y=y+dy;if(X>=r.x0&&Y>=r.y0&&X<r.x0+r.w&&Y<r.y0+r.h&&!G.SOLIDS[G.tileAt(X,Y)]&&G.tileAt(X,Y)!==T.DOOR)s.add(X+','+Y);}return r._sitz=Math.min(9,Math.max(2,s.size-1));}
const kommt=n=>!n.lord&&!n.child&&!n.post&&!n.ally&&n.id!=='elara'&&n.id!=='aldric'&&!(n.job22&&n.job22.b===A.tavOf(n));
// Was jemand an diesem Tag vorhat: erste Neigung an gut der Hälfte der Tage, mittwochs ist Stammtisch
function neigung(n,tag){if(art(n).musik)return'g';const L=art(n).a,z=h2(saat(n),tag,31),mi=((tag%7)+7)%7===2;if(L.length<2&&!mi)return L;if(mi&&kommt(n)&&art(n).bett!==20&&z<.8)return'g';return z<.55?L[0]:z<.85?L[1]||L[0]:'wls'[Math.floor(h2(saat(n),tag,77)*3)];}
const vorrang=(n,b)=>art(n).musik||A.houseOf(n)===b?1:0,TAGE=new Map();
function gaeste(tag){let g=TAGE.get(tag);if(g)return g;g=new Set();const je=new Map();for(const n of A.npcs()){if(!kommt(n)||nachtDienst(n,tag)||neigung(n,tag)!=='g')continue;const b=A.tavOf(n);if(!b||!b.room)continue;if(!je.has(b))je.set(b,[]);je.get(b).push(n);}
 for(const [b,L] of je)L.sort((p,q)=>vorrang(q,b)-vorrang(p,b)||h2(saat(p),tag,5)-h2(saat(q),tag,5)).slice(0,sitze(b)).forEach(n=>g.add(n.id));
 TAGE.set(tag,g);if(TAGE.size>10)TAGE.delete(TAGE.keys().next().value);return g;}
// Plan eines Abends: Liste [ab, was], nach Zeit geordnet. Jede Figur hat eigene Zeiten, damit nicht alle zugleich loslaufen
function plan(n,tag){if(n._plan&&n._planT===tag)return n._plan;const o=art(n),b=A.houseOf(n),v=(zahl(n,3)-.5)*26+(h2(saat(n),tag,9)-.5)*12,ende=372+v,P=[];
 let bett=o.bett!=null?U(o.bett)+v*.6:500+v*1.3;let a=neigung(n,tag);if(a==='g'&&!gaeste(tag).has(n.id))a=(o.a.replace('g','')||'w')[0];
 if(a==='g'){const tv=A.tavOf(n),geh=Math.max(ende+75,Math.min(560,bett+(h2(saat(n),tag,13)-.4)*70));P.push([ende,o.musik?{b:tv,spot:platz(tv,['hearth','table']),act:'play'}:{b:tv,spot:'table',act:'drink'}]);bett=Math.max(bett,geh+14);P.push([geh,taetig(n,b,'w')]);}
 else{const spaet=Math.min(o.lang?U(o.lang):445+v,bett-15);if(a==='s'){P.push([spaet,taetig(n,b,h2(saat(n),tag,17)<.5?'l':'w')]);}
  else{P.push([ende,{b,spot:platz(b,['table','hearth'])||'any',act:'eat'}]);P.push([Math.min(ende+34,bett-30),taetig(n,b,a)]);}}
 P.push([bett,{b,spot:n.bed22?{x:n.bed22.x,y:n.bed22.y,bed:1}:'bed',act:'sleep'}]);
 const auf=o.auf!=null?U(o.auf):null;if(auf!=null&&auf>400)P.push([auf,o.werk==='back'?taetig(n,b,'a'):{b,spot:platz(b,['table','hearth'])||'any',act:'eat'}]);
 P.sort((p,q)=>p[0]-q[0]);n._planT=tag;return n._plan=P;}
const WACHE={act:'guard'};
G.abendWant=(n,t,tag,b,frueh)=>{
 if(WG[n.id]){if(tag>0&&nachtDienst(n,tag-1)&&t<215)return t<12?null:{b,spot:'bed',act:'sleep'};if(nachtDienst(n,tag))return t>=480?WACHE:null;}
 if(ALLEIN.test(n.id))return t>=600||t<55?{b,spot:'bed',act:'sleep'}:t>=480?WACHE:null;
 const o=art(n),laden=!!(G.SHOPS&&G.SHOPS[n.id]),auf=o.auf!=null&&U(o.auf)<400?U(o.auf):n.job22&&n.job22.b===A.tavOf(n)?62:o.auf!=null?0:laden?4+zahl(n,4)*8:14+zahl(n,4)*16;
 if(t<auf)return{b,spot:n.bed22?{x:n.bed22.x,y:n.bed22.y,bed:1}:'bed',act:'sleep'};
 if(t<(laden&&((tag%7)+7)%7!==6?20+zahl(n,6)*8:62+zahl(n,6)*26))return frueh(); // Händler sind um 07:00 Uhr am Stand, sonntags erst später
 const P=plan(n,tag);let w=null;for(const s of P){if(t<s[0])break;w=s[1];}return w;};
G.abendPlan={plan,gaeste,art,nachtDienst,sitze};
})();
