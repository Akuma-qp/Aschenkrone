// ===== Ignaroks Drachenhöhle: Grundriss und Betreten =====
// Der größte Dungeon im Spiel (104x124 Felder, nur Aldmark). Er nutzt den Ablauf aus dungeon.js (Räume, Gitter, Wellen, Rastfeuer),
// hat aber freie Formen: runde Höhlen, einen Lavasee mit Brücke und am Ende die Drachenhalle mit Schatzhügel.
// Koordinaten sind relativ zum Dungeon, der Eingang ist unten in der Mitte. Der Kampf selbst steht in ignarok.js.
(()=>{
'use strict';
const G=window.G,{TILE,h2}=G;
const HALLE=[14,0,90,36],MITTE=[52,17],HORT=[52,9];
const el=(x,y,cx,cy,rx,ry)=>Math.hypot((x-cx)/rx,(y-cy)/ry);
// Räume mit natürlicher Höhlenform; der Rest (Esse, Halle der Drachentöter) ist gemauert und bleibt eckig
const RUND={ent:1,feld:1,brut:1,see:1,rast:1,grotte:1,boss:1,sch:1,frei:1};
const TOR=[];// Durchgänge: hier bleibt die Wand offen
function form(x,y,q){const [x0,y0,x1,y1]=q.r,cx=(x0+x1)/2,cy=(y0+y1)/2,rx=(x1-x0+1)/2,ry=(y1-y0+1)/2;
 if(RUND[q.id]&&!TOR.some(t=>x>=t[0]-1&&x<=t[2]+1&&y>=t[1]-3&&y<=t[3]+3||x>=t[0]-3&&x<=t[2]+3&&y>=t[1]-1&&y<=t[3]+1)){const u=Math.abs(x-cx)/rx,v=Math.abs(y-cy)/ry,p=q.id==='boss'?2.6:3.2,n=(h2(Math.floor(x/2),Math.floor(y/2),913)-.5)*.16;if(Math.pow(u,p)+Math.pow(v,p)>1+n)return'SWALL';}
 if(q.id==='boss'){const d=el(x,y,HORT[0],HORT[1],11,5.6),w=(h2(x,y,914)-.5)*.25;if(d+w<1)return'GOLD';
  for(const s of [-1,1]){if(el(x,y,MITTE[0]+s*27,19,6.5,9)+w*.5<1)return'LAVA';if(el(x,y,MITTE[0]+s*18,4,4.5,2.2)+w*.4<1)return'LAVA';}
  if(h2(x,y,915)<.018&&el(x,y,MITTE[0],MITTE[1]+3,17,12)>1)return'BONES';if(d<1.7&&h2(x,y,916)<.10)return'GOLD';}
 if(q.id==='see'){if(y>=68&&y<=79){if(x>=50&&x<=54)return y>=68&&x>=51&&x<=53?'BRIDGE':'LAVA';const w=(h2(Math.floor(x/2),Math.floor(y/2),917)-.5)*.5;if(el(x,y,37,73.5,12.5,6)+w*.4<1||el(x,y,67,73.5,12.5,6)+w*.4<1||x>=44&&x<=60)return'LAVA';}}
 if(q.id==='brut'&&el(x,y,20,95,3.4,3)<1)return'LAVA';
 if(q.id==='feld'&&h2(x,y,918)<.05)return'BONES';
 if(q.id==='sch'&&el(x,y,cx+1.5,cy,3.2,4.6)<1)return'GOLD';
 return null;}
const E=(x,y,s)=>['drachenei',x,y,s];
const plan={w:104,h:124,at:[G.WW+70,360],form,tint:[.66,.66,.72],tune:{dmg:.9,hp:.85},kinds:['fire','spike','pit'],elara:[5,14],
 cap:{lavaslime:[.95,.9],imp:[.75,.95],knight:[1.15,1.05],salamander:[1.4,1.1],wyrmling:[1.1,1],golem:[1.7,1.2],skeleton:[.9,.9],skarcher:[.75,.9]},
 rooms:[
  {id:'ent',n:'Schlund des Berges',r:[42,112,62,123],f:'STONEF',tr:1,waves:[['lavaslime','imp','lavaslime']],props:['ROCK','BONES','ROCK'],pn:9,msg:'Aus der Tiefe dröhnt ein Atemzug, so langsam wie Donner.'},
  {id:'feld',n:'Knochenfeld',r:[36,92,68,108],f:'STONEF',tr:3,waves:[['skeleton','skeleton','skarcher'],['knight','skeleton','imp']],props:['BONES','BONES','ROCK'],pn:26,msg:'Zwei Siegelgitter heben sich. Links kratzt etwas in der Bruthöhle, rechts glüht die alte Zwergenesse. Erst wenn beide still sind, öffnet sich der Weg zum Feuersee.'},
  {id:'brut',n:'Bruthöhle',r:[10,84,31,106],f:'STONEF',tr:1,waves:[['wyrmling','lavaslime','lavaslime'],['wyrmling','*wyrmling']],props:['BONES','ROCK','BONES'],pn:14,msg:'Die Brut schweigt. Das linke Siegel ist gebrochen.'},
  {id:'esse',n:'Verlassene Zwergenesse',r:[73,84,94,106],f:'STONEF',tr:3,waves:[['imp','lavaslime','lavaslime'],['*salamander','imp']],props:['CRATE','BARREL','ROCK','CART'],pn:16,msg:'Die Esse erlischt. Das rechte Siegel ist gebrochen.'},
  {id:'see',n:'Feuersee',r:[22,62,82,84],f:'STONEF',tr:2,waves:[['imp','salamander','lavaslime'],['*imp','salamander']],props:['ROCK','BONES','ROCK'],pn:14},
  {id:'ritter',n:'Halle der Drachentöter',r:[34,43,70,58],f:'STONEF',tr:2,mini:{base:'knight',name:'Hauptmann Varek, der Verbrannte',at:[52,46],hp:.44,dmg:.62,abil:['sweep','slam','leap','summon'],minion:'knight'},waves:[['knight']],props:['BONES','BONES','CRATE'],pn:14,msg:'Varek ist erlöst. Das Tor zur Drachenhalle steht offen. Links liegt das letzte Lager der Drachentöter, dort brennt noch ein Feuer.'},
  {id:'rast',n:'Letztes Lager',r:[11,43,28,57],f:'STONEF',rest:[19,49],waves:[],props:['SACK','CRATE','BARREL','BONES'],pn:9},
  {id:'grotte',n:'Vergessene Hortkammer',r:[77,44,95,58],f:'STONEF',tr:2,opt:1,waves:[['*golem','lavaslime']],props:['ROCK','GOLD','BONES'],pn:14},
  {id:'boss',n:'Ignaroks Halle',r:HALLE,f:'STONEF',tr:0,boss:1,still:1,waves:[],props:['ROCK'],pn:0,msg:'Ignarok ist gefallen! Die Gitter zum Drachenhort und zu Elaras Kerker heben sich.'},
  {id:'frei',n:'Elaras Kerker',r:[0,8,9,20],f:'STONEF',waves:[],props:['BONES','ROCK'],pn:3},
  {id:'sch',n:'Drachenhort',r:[95,6,103,23],f:'STONEF',waves:[],props:['GOLD','GOLD'],pn:8}],
 links:[['ent','feld',51,109,53,111,51,110,53,110,'ent'],['feld','brut',32,98,35,99,34,98,34,99,'feld'],['feld','esse',69,98,72,99,70,98,70,99,'feld'],
  ['feld','see',51,85,53,91,51,88,53,88,['brut','esse']],['see','ritter',51,59,53,61,51,60,53,60,'see'],['ritter','rast',29,49,33,50,31,49,31,50,'ritter'],
  ['rast','brut',18,58,19,83,18,60,19,60,'ritter'],['ritter','grotte',71,50,76,51,73,50,73,51,'ritter'],['ritter','boss',50,37,54,42,50,40,54,40,'ritter'],
  ['boss','frei',10,13,13,14,12,13,12,14,'boss'],['boss','sch',91,13,94,14,92,13,92,14,'boss']],
 chests:[[12,88],[92,86],[93,46],[79,56],[13,45],[101,9],[101,20],[97,8],[7,17],[60,120]],
 fixed:[['PILLAR',38,46],['PILLAR',44,46],['PILLAR',60,46],['PILLAR',66,46],['PILLAR',38,55],['PILLAR',44,55],['PILLAR',60,55],['PILLAR',66,55],
  ['ROCK',36,13,37,14],['ROCK',67,13,68,14],['ROCK',38,25,39,26],['ROCK',65,25,66,26],['ANVIL',83,92],['ANVIL',86,97],['LAVA',76,88,78,94],['LAVA',89,96,91,102],
  ['ROCK',44,33],['ROCK',60,33],['ROCK',46,3],['ROCK',58,3],['ROCK',14,101],['ROCK',16,103],['ROCK',18,102],['ROCK',26,88],['ROCK',28,90],['ROCK',25,103],['ROCK',27,101],['ROCK',13,92],
  ['ROCK',48,57],['ROCK',56,57],['ROCK',48,45],['ROCK',56,45]],
 // Schaustücke auf festen Feldern: [Teil, x, y, Größe, Drehung]
 deko:[['felssaeule',36,13,2],['felssaeule',67,13,2],['felssaeule',38,25,2],['felssaeule',65,25,2],['-',37,13],['-',36,14],['-',37,14],['-',68,13],['-',67,14],['-',68,14],['-',39,25],['-',38,26],['-',39,26],['-',66,25],['-',65,26],['-',66,26],
  ['feuerkorb',44,33,1.5],['feuerkorb',60,33,1.5],['feuerkorb',46,3,1.5],['feuerkorb',58,3,1.5],['feuerkorb',48,57,1.1],['feuerkorb',56,57,1.1],['feuerkorb',48,45,1.1],['feuerkorb',56,45,1.1],
  E(14,101,1.1),E(16,103,.95),E(18,102,1.2),E(26,88,1.15),E(28,90,.9),E(25,103,1),E(27,101,1.2),E(13,92,1.1)]};
for(const l of plan.links)TOR.push([l[2],l[3],l[4],l[5]]);
const vor=G.dungeonThemen;G.dungeonThemen=PLAN=>{if(vor)vor(PLAN);if(G.BUILD.some(b=>b.id==='drachen'))PLAN.drachen=plan;};
G.DHALLE={r:HALLE,m:MITTE,hort:HORT};
})();
