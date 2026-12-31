// ===== v77: Lange Dungeons – viele Räume, Gitter, Wellen, Zwischenboss, Abkürzung =====
// Ein Dungeon mit Eintrag in PLAN bekommt einen eigenen, festen Grundriss statt des Standards aus core.js (dungeonMulti).
// Koordinaten sind relativ zum Raum. Die Bosskammer muss die Mitte oben (w/2, 2.5) enthalten, dort setzt core.js den Endboss hin.
(()=>{
'use strict';
const G=window.G,{T,W,TILE,map,SOLIDS,VDS,BUILD,h2,rnd,pick}=G;
const KEEP=45*60*1000;// so lange (ms) bleiben gesäuberte Räume nach dem Verlassen leer
// Stellschrauben für alle langen Dungeons. Ein Dungeon kann sie mit tune:{...} einzeln überschreiben.
// hp/dmg: Leben und Schaden der Gegner · mobs: Anzahl je Welle · waves: zusätzliche (+) oder weniger (-) Wellen je Raum · traps: Anzahl der Fallen
const TUNE={hp:1,dmg:1,mobs:1,waves:0,traps:1};
const PLAN={
 hut:{w:58,h:50,
  // r: [x0,y0,x1,y1] · f: Boden · waves: Gegnergruppen nacheinander, '*' = Elite · rest: Rastfeuer · opt: freiwillig · tr: Anzahl Fallen (Plätze sucht placeTraps)
  rooms:[
   {id:'ent',n:'Stube',r:[24,42,34,49],f:'WOOD',tr:1,waves:[['zombie','spider']],props:['BARREL','CRATE','SHELF','TABLE'],pn:7},
   {id:'cel',n:'Vorratskeller',r:[9,40,20,49],f:'WOOD',tr:2,waves:[['spider','spider','ghoul']],props:['BARREL','CRATE','SACK','BARREL','SHELF'],pn:16},
   {id:'tun',n:'Alter Stollen',r:[2,26,6,49],f:'STONEF',tr:2,waves:[['skeleton','skeleton','skarcher']],props:['ROCK','BONES','MUSH'],pn:9},
   {id:'lag',n:'Frachtlager',r:[10,28,22,37],f:'STONEF',tr:2,rest:[13,31],waves:[['zombie','skeleton','skarcher'],['skeleton','ghoul','zombie']],props:['CRATE','CRATE','SACK','BARREL','CART'],pn:18},
   {id:'kae',n:'Zwinger',r:[26,28,38,38],f:'STRAW',tr:2,waves:[['wolf','wolf'],['wolf','*wolf']],props:['HAY','BONES','TROUGH','BONES'],pn:12},
   {id:'tre',n:'Vergessene Kammer',r:[42,30,50,38],f:'STONEF',tr:2,opt:1,waves:[['*ghoul','spider','spider']],props:['PILLAR','SHELF','BONES'],pn:7},
   {id:'mid',n:'Alte Gruft',r:[36,14,54,26],f:'STONEF',tr:1,mini:{base:'legion',name:'Der Käfigmeister',at:[46,18],hp:.55,dmg:.85,abil:['slam','sweep','leap','summon'],minion:'wolf'},waves:[['skeleton']],props:['CRYPT','BONES','PILLAR'],pn:12},
   {id:'hal',n:'Säulenhalle',r:[14,15,32,25],f:'STONEF',tr:3,waves:[['skeleton','zombie','skarcher'],['skeleton','ghoul','*skeleton']],props:['BONES','PEW'],pn:7},
   {id:'gan',n:'Fallengang',r:[2,14,10,22],f:'STONEF',tr:4,msg:'Zwei Gitter heben sich – eines öffnet eine Abkürzung zurück zum Stollen.',waves:[['skarcher','*zombie']],props:['BONES','ROCK'],pn:4},
   {id:'vor',n:'Stille Kammer',r:[2,2,12,10],f:'STONEF',rest:[7,5],waves:[],props:['PILLAR','SHELF','BONES'],pn:5},
   {id:'boss',n:'Kammer des Wächters',r:[17,0,41,10],f:'STONEF',tr:2,boss:1,waves:[],props:['BONES'],pn:5},
   {id:'sch',n:'Schatzkammer',r:[45,2,54,9],f:'STONEF',waves:[],props:['GOLD','GOLD','BARREL'],pn:7}],
  // [von, nach, Durchgang x0,y0,x1,y1, Gitterfelder x0,y0,x1,y1, öffnet wenn dieser Raum leer ist]
  links:[['ent','cel',21,45,23,46,22,45,22,46,'ent'],['cel','tun',7,43,8,44,8,43,8,44,'cel'],['tun','lag',7,30,9,31,8,30,8,31,'tun'],
   ['lag','kae',23,32,25,33,24,32,24,33,'lag'],['kae','tre',39,34,41,35,40,34,40,35,'kae'],['kae','mid',36,27,37,27,36,27,37,27,'kae'],
   ['mid','hal',33,19,35,20,34,19,34,20,'mid'],['hal','gan',11,18,13,19,12,18,12,19,'hal'],['gan','tun',4,23,5,25,4,24,5,24,'gan'],
   ['gan','vor',5,11,6,13,5,12,6,12,'gan'],['vor','boss',13,5,16,6,15,5,15,6,'vor'],['boss','sch',42,5,44,6,43,5,43,6,'boss']],
  // Truhen: die ersten fünf entsprechen den alten Plätzen im Spielstand
  chests:[[10,40],[21,28],[53,14],[3,2],[20,49],[43,30],[49,30],[46,2],[53,2]],
  rock:'tun',tk:{gan:['pendel','spike','gas','dart']},
  fixed:[['HEARTH',29,42],['BED',24,48],['BED',24,49],['PILLAR',18,18],['PILLAR',23,18],['PILLAR',28,18],['PILLAR',18,22],['PILLAR',23,22],['PILLAR',28,22],['PILLAR',21,3],['PILLAR',37,3],['PILLAR',21,8],['PILLAR',37,8],['ALTAR',29,0],['ALTAR',45,14],['CRYPT',39,17],['CRYPT',39,22],['CRYPT',51,22],['STALL',29,30],['STALL',30,30],['STALL',33,30],['STALL',34,30],['STALL',30,36],['STALL',31,36]]},
 // Saharim: Mittelpunkt mit Rastfeuer. Erst beide Schöpfwerke (West und Ost), dann hebt sich das Schleusentor.
 zisterne:{w:62,h:46,
  rooms:[
   {id:'ent',n:'Brunnenschacht',r:[25,38,37,45],f:'STONEF',tr:1,waves:[['skorpling','rat','rat']],props:['BARREL','SACK','ROCK','BONES'],pn:9},
   {id:'hub',n:'Große Zisterne',r:[20,22,42,34],f:'STONEF',tr:2,rest:[31,28],waves:[['skorpling','skorpling','tarantel'],['krabbler','rat','rat']],props:['BONES','ROCK','BARREL'],pn:8,msg:'Zwei Gitter heben sich. Räume beide Schöpfwerke, dann öffnet sich das Schleusentor.'},
   {id:'wka',n:'Verschütteter Kanal',r:[4,27,15,34],f:'SAND',tr:2,waves:[['tarantel','skorpling','skorpling']],props:['ROCK','ROCK','BONES'],pn:12},
   {id:'wpu',n:'Westliches Schöpfwerk',r:[4,12,15,24],f:'STONEF',tr:2,waves:[['mummy','skarcher'],['*skorpling','skarcher']],props:['CRATE','BARREL','SACK'],pn:9,msg:'Das westliche Schöpfwerk läuft wieder. Ein Gitter öffnet den kurzen Weg zur Zisterne.'},
   {id:'oka',n:'Skarabäennest',r:[47,27,58,34],f:'SAND',tr:2,waves:[['rat','rat','rat'],['rat','rat','*rat']],props:['BONES','ROCK','BONES'],pn:12},
   {id:'opu',n:'Östliches Schöpfwerk',r:[47,12,58,24],f:'STONEF',tr:2,waves:[['krabbler','skarcher'],['*rat','tarantel']],props:['CRATE','BARREL','SACK'],pn:9,msg:'Das östliche Schöpfwerk läuft wieder. Ein Gitter öffnet den kurzen Weg zur Zisterne.'},
   {id:'tre',n:'Versiegelte Nische',r:[4,37,15,43],f:'STONEF',tr:1,opt:1,waves:[['*mummy']],props:['CRYPT','BONES','PILLAR'],pn:6},
   {id:'gru',n:'Skorpiongrube',r:[47,37,58,43],f:'SAND',tr:2,opt:1,waves:[['skorpling','skorpling','*skorpling']],props:['BONES','ROCK'],pn:8},
   {id:'mid',n:'Schleusenkammer',r:[21,12,41,19],f:'STONEF',tr:1,mini:{base:'wmumie',name:'Der Schleusenwärter',at:[31,14],hp:.4,dmg:.62,abil:['sweep','slam','summon'],minion:'rat'},waves:[['skorpling']],props:['BONES','PILLAR'],pn:5},
   {id:'boss',n:'Kammer des Brunnenkriechers',r:[19,0,43,9],f:'STONEF',tr:2,boss:1,waves:[],props:['BONES'],pn:6},
   {id:'sch',n:'Schatzkammer',r:[47,1,57,8],f:'STONEF',waves:[],props:['GOLD','GOLD','BARREL'],pn:7}],
  links:[['ent','hub',30,35,31,37,30,36,31,36,'ent'],['hub','wka',16,30,19,31,18,30,18,31,'hub'],['hub','oka',43,30,46,31,44,30,44,31,'hub'],
   ['wka','wpu',9,25,10,26,9,25,10,25,'wka'],['oka','opu',52,25,53,26,52,25,53,25,'oka'],['wpu','hub',16,23,19,24,17,23,17,24,'wpu'],['opu','hub',43,23,46,24,45,23,45,24,'opu'],
   ['wka','tre',9,35,10,36,9,35,10,35,'wka'],['oka','gru',52,35,53,36,52,35,53,35,'oka'],['hub','mid',30,20,32,21,30,21,32,21,['wpu','opu']],
   ['mid','boss',30,10,32,11,30,11,32,11,'mid'],['boss','sch',44,4,46,5,45,4,45,5,'boss']],
  chests:[[4,12],[58,12],[4,43],[47,1],[57,1],[14,43],[58,43],[41,12]],
  rock:'wka',
  fixed:[['WATER',23,25,28,31],['WATER',34,25,39,31],['WATER',8,16,11,20],['WATER',51,16,54,20],['PILLAR',21,22],['PILLAR',41,22],['PILLAR',21,34],['PILLAR',41,34],['PILLAR',24,2],['PILLAR',38,2],['PILLAR',24,7],['PILLAR',38,7],['WATER',19,0,21,1],['WATER',41,0,43,1],['WHEEL',12,14],['WHEEL',50,14]]},
 // Morhaven: Weggabelung. Links wenige harte Gegner, rechts viele schwache und Fallen. Ein Weg genügt, beide lohnen sich.
 pestgruft:{w:60,h:52,
  rooms:[
   {id:'ent',n:'Pesttor',r:[24,44,36,51],f:'STONEF',tr:1,waves:[['zombie','rat','rat']],props:['CRYPT','BONES','SACK'],pn:9},
   {id:'bei',n:'Beinhaus',r:[22,31,38,41],f:'STONEF',tr:2,rest:[30,33],waves:[['skeleton','skeleton','rat'],['skeleton','skarcher','rat']],props:['BONES','BONES','SHELF','CRYPT'],pn:18,msg:'Zwei Wege: links das Siechenhaus mit wenigen harten Gegnern, rechts der Rattengang mit vielen kleinen und Fallen.'},
   {id:'sie',n:'Siechenhaus',r:[3,30,17,41],f:'WOOD',tr:1,waves:[['moorleiche','zombie'],['*zombie','moorleiche']],props:['BED','SACK','SHELF','BARREL'],pn:10},
   {id:'lei',n:'Leichengrube',r:[3,16,17,27],f:'STONEF',tr:2,waves:[['*grabghul','aaskraehe'],['grabghul','aaskraehe']],props:['BONES','BONES','CART'],pn:16},
   {id:'rat',n:'Rattengang',r:[43,26,48,49],f:'STONEF',tr:5,waves:[['rat','rat','rat'],['rat','rat','rat']],props:['BONES','SACK','MUSH'],pn:10},
   {id:'kel',n:'Pestkeller',r:[43,14,57,23],f:'STONEF',tr:2,waves:[['muecken','muecken','rat'],['zombie','rat','rat']],props:['BARREL','CRATE','CAULDRON','MUSH'],pn:14},
   {id:'zel',n:'Verbotene Zelle',r:[3,3,14,11],f:'STONEF',tr:2,opt:1,waves:[['*moorleiche','aaskraehe']],props:['BONES','CRYPT','SHELF'],pn:7},
   {id:'mid',n:'Entweihte Kapelle',r:[22,15,38,28],f:'STONEF',tr:1,rest:[24,26],mini:{base:'necro',name:'Der Pestdoktor',at:[30,18],hp:.5,dmg:.5,abil:['volley','slam','summon'],minion:'rat'},waves:[['zombie']],props:['BONES'],pn:5,msg:'Der Pestdoktor ist besiegt. Der Weg zum Rattenkönig ist frei, und das Feuer der Kapelle wärmt wieder.'},
   {id:'boss',n:'Thron des Rattenkönigs',r:[18,0,42,10],f:'STONEF',tr:2,boss:1,waves:[],props:['BONES','SACK'],pn:9},
   {id:'sch',n:'Schatzkammer',r:[46,2,56,9],f:'STONEF',waves:[],props:['GOLD','GOLD','BARREL'],pn:7}],
  links:[['ent','bei',30,42,31,43,30,42,31,42,'ent'],['bei','sie',18,35,21,36,20,35,20,36,'bei'],['bei','rat',39,36,42,37,40,36,40,37,'bei'],
   ['sie','lei',9,28,10,29,9,28,10,28,'sie'],['rat','kel',45,24,46,25,45,24,46,24,'rat'],['lei','mid',18,21,21,22,20,21,20,22,'lei'],['kel','mid',39,18,42,19,40,18,40,19,'kel'],
   ['lei','zel',8,12,9,15,8,13,9,13,'lei'],['mid','boss',29,11,31,14,29,13,31,13,'mid'],['boss','sch',43,5,45,6,44,5,44,6,'boss']],
  chests:[[3,16],[57,14],[3,3],[46,2],[56,2],[14,3],[3,41],[48,49]],
  tk:{rat:['spike','dart','bear']},
  fixed:[['ALTAR',30,15],['PEW',26,20],['PEW',27,20],['PEW',33,20],['PEW',34,20],['PEW',26,23],['PEW',27,23],['PEW',33,23],['PEW',34,23],['BED',4,32],['BED',4,33],['BED',4,38],['BED',4,39],['BED',14,31],['BED',14,32],['PILLAR',22,4],['PILLAR',38,4],['PILLAR',22,8],['PILLAR',38,8],['PILLAR',25,34],['PILLAR',35,34],['PILLAR',25,38],['PILLAR',35,38]]}};
const need=(g,ok)=>g.any?g.need.some(ok):g.need.every(ok);
if(G.dungeonThemen)G.dungeonThemen(PLAN);G.DPLAN=PLAN;
const at=(r,x,y)=>(r.y0+y)*W+r.x0+x;
// Fallen verteilen: an Durchgängen, neben Truhen, an Wänden und auf Laufwegen, nie in der Raummitte.
// Jede Falle lässt einen fallenfreien Weg zu allen Räumen und Truhen offen (bad = gefährliche Felder).
const TPLACE={door:['spike','bear','ice','rune','fire','pit'],chest:['bear','gas','spike','thorn','rune','raven'],wall:['dart','fire','gas','spike','ice'],path:['pendel','spike','sand','raven','rune','thorn','pit','dart']};
const foot=(k,x,y)=>{const o=[],a=k==='gas'||k==='raven'?[-1,-1,1,1]:k==='pendel'?[-1,0,1,0]:k==='sand'||k==='thorn'?[0,0,1,1]:[0,0,0,0];for(let j=a[1];j<=a[3];j++)for(let i=a[0];i<=a[2];i++)o.push([x+i,y+j]);return o;};
// Schnelltest: Hängen die freien Nachbarn ringsum zusammen, kann ein gesperrtes Feld nichts abschneiden (spart die große Suche)
const RING=[[0,-1],[1,-1],[1,0],[1,1],[0,1],[-1,1],[-1,0],[-1,-1]];
const harmlos=(x,y,fr)=>{let n=0,geraden=0;const f=RING.map(([i,j])=>fr(x+i,y+j));for(let i=0;i<8;i++){if(f[i]&&!f[(i+1)%8])n++;if(!(i%2)&&f[i])geraden++;}return geraden>0&&(n===0||n===1&&![0,2,4,6].some(i=>f[i]&&!f[(i+7)%8]&&!f[(i+1)%8]&&geraden>1));};
function placeTraps(r,D,Z,bad,kp){const {w,h}=D,b=r.b,dx=Math.floor(w/2);let sd=0;const rn=()=>h2(b.x*5+(sd++)*17,b.y*11+sd*3,4409);
 const fr=(x,y)=>x>=0&&y>=0&&x<w&&y<h&&!SOLIDS[map[at(r,x,y)]];const no=[[dx,h-1,3],[dx,2,2]];
 for(const q of D.rooms){if(q.rest)no.push([q.rest[0],q.rest[1],3]);if(q.mini)no.push([q.mini.at[0],q.mini.at[1],2]);}
 const free=()=>{const seen=new Uint8Array(w*h),q=[(h-1)*w+dx],o0=at(r,0,0);seen[q[0]]=1;for(const k of bad){const c=k.indexOf(','),X=+k.slice(0,c),Y=+k.slice(c+1);if(X>=0&&Y>=0&&X<w&&Y<h&&!seen[Y*w+X])seen[Y*w+X]=2;}
  const zu=(X,Y)=>{const j=Y*w+X;if(X<0||Y<0||X>=w||Y>=h||seen[j]||SOLIDS[map[o0+Y*W+X]])return;seen[j]=1;q.push(j);};while(q.length){const i=q.pop(),x=i%w,y=(i-x)/w;zu(x+1,y);zu(x-1,y);zu(x,y+1);zu(x,y-1);}
  for(let y=0,i=0;y<h;y++)for(let x=0;x<w;x++,i++)if(!seen[i]&&!SOLIDS[map[o0+y*W+x]])return false;
  return D.chests.every(([x,y])=>[[1,0],[-1,0],[0,1],[0,-1]].some(([i,j])=>{const X=x+i,Y=y+j;return X>=0&&Y>=0&&X<w&&Y<h&&seen[Y*w+X]===1;}));};
 const put=(k,x,y,z)=>{const F=foot(k,x,y);if(F.some(([X,Y])=>!fr(X,Y)||no.some(n=>Math.max(Math.abs(X-n[0]),Math.abs(Y-n[1]))<n[2]))||r.traps.some(t=>Math.max(Math.abs(t.x-r.x0-x),Math.abs(t.y-r.y0-y))<3))return false;
  const lk=F.length===1&&harmlos(x,y,(X,Y)=>fr(X,Y)&&!bad.has(X+','+Y))&&!D.chests.some(c=>Math.abs(c[0]-x)+Math.abs(c[1]-y)===1);for(const p of F)bad.add(p+'');if(!lk&&!free()){for(const p of F)bad.delete(p+'');return false;}
  const tr={k,x:r.x0+x,y:r.y0+y,ph:h2(x,y,77)*6,z:{x0:r.x0+z[0],y0:r.y0+z[1],x1:r.x0+z[2],y1:r.y0+z[3]}};
  if(k==='dart'){tr.dir=x-z[0]>z[2]-x?1:-1;tr.sx=r.x0+(tr.dir>0?z[0]:z[2]);tr.ex=r.x0+(tr.dir>0?z[2]:z[0]);}r.traps.push(tr);for(const p of F)kp(p[0],p[1],1);return true;};
 const all=(D.kinds||G.DTRAP[r.id]||['spike','dart','gas']).filter(k=>k!=='rock');
 const cnt={};
 for(const q of D.rooms){const z=q.r,[x0,y0,x1,y1]=z,want=Math.round((q.tr||0)*r.tune.traps),K=(D.tk&&D.tk[q.id])||all;if(!want)continue;
  const mouth=[];for(const l of D.links)for(let y=l[3];y<=l[5];y++)for(let x=l[2];x<=l[4];x++)for(const [i,j] of [[1,0],[-1,0],[0,1],[0,-1]]){const X=x+i,Y=y+j;if(X>=x0&&X<=x1&&Y>=y0&&Y<=y1)mouth.push([X,Y,i,j]);}
  const ch=D.chests.filter(([x,y])=>x>=x0&&x<=x1&&y>=y0&&y<=y1),mx=(x0+x1)/2,my=(y0+y1)/2,narrow=x1-x0<7;
  const mid=(x,y)=>Math.abs(x-mx)<(narrow?0:(x1-x0)*.16)&&Math.abs(y-my)<(y1-y0)*.16;
  const cand={door:()=>{const m=mouth[Math.floor(rn()*mouth.length)];const d=rn()<.5?0:1;return[m[0]+m[2]*d,m[1]+m[3]*d];},
   chest:()=>{if(!ch.length)return null;const c=ch[Math.floor(rn()*ch.length)];return[c[0]+Math.floor(rn()*5)-2,c[1]+Math.floor(rn()*5)-2];},
   wall:()=>{const o=Math.floor(rn()*2);return rn()<.5?[rn()<.5?x0+o:x1-o,y0+1+Math.floor(rn()*(y1-y0-1))]:[x0+1+Math.floor(rn()*(x1-x0-1)),rn()<.5?y0+o:y1-o];},
   path:()=>{const P=mouth.concat(ch),a=P[Math.floor(rn()*P.length)],c=P[Math.floor(rn()*P.length)],t=.25+rn()*.5;return[Math.round(a[0]+(c[0]-a[0])*t+rn()*2-1),Math.round(a[1]+(c[1]-a[1])*t+rn()*2-1)];}};
  const ord=ch.length?['chest','door','path','wall']:['door','path','wall'];let n=0,c=Math.floor(rn()*ord.length);
  for(let t=0;t<240&&n<want;t++){const cat=ord[c%ord.length],L=TPLACE[cat].filter(k=>K.includes(k)),pool=(L.length?L:K).slice().sort((a,b)=>(cnt[a]||0)-(cnt[b]||0)||rn()-.5),k=pool[t%5<3?0:Math.floor(rn()*pool.length)],p=cand[cat]();
   if(!p||p[0]<x0||p[1]<y0||p[0]>x1||p[1]>y1||mid(p[0],p[1])){if(t%12===11)c++;continue;}if(put(k,p[0],p[1],z)){n++;c++;cnt[k]=(cnt[k]||0)+1;}else if(t%12===11)c++;}
  if(D.rock===q.id)r.traps.push({k:'rock',x:r.x0+Math.round(mx),y:r.y0+y0,ph:0,z:{x0:r.x0+x0,y0:r.y0+y0,x1:r.x0+x1,y1:r.y0+y1}});}
 // In längeren Durchgängen liegt manchmal eine einzelne Falle neben dem Laufweg
 for(const l of D.links){if(rn()>.45*r.tune.traps)continue;const L=all.filter(k=>['spike','ice','bear','fire'].includes(k)),T0=[];if(!L.length)break;for(let y=l[3];y<=l[5];y++)for(let x=l[2];x<=l[4];x++)if((x<l[6]-1||x>l[8]+1||y<l[7]||y>l[9])&&(y<l[7]-1||y>l[9]+1||x<l[6]||x>l[8])&&!(x>=l[6]&&x<=l[8]&&y>=l[7]&&y<=l[9]))T0.push([x,y]);
  if(T0.length){const p=T0[Math.floor(rn()*T0.length)];put(L[Math.floor(rn()*L.length)],p[0],p[1],[l[2],l[3],l[4],l[5]]);}}}
function build(r,D){const tu=r.tune=Object.assign({},TUNE,D.tune);
 for(const q of D.rooms){if(!q.waves.length||q.mini)continue;const n=Math.max(1,q.waves.length+tu.waves),a=q.waves;q.waves=Array.from({length:n},(_,i)=>{const v=a[Math.min(i,a.length-1)];return Array.from({length:Math.max(1,Math.round(v.length*tu.mobs))},(_,j)=>v[j%v.length]);});}
 const {w,h}=D,b=r.b,wl=T.SWALL;
 r.x0=D.at[0]+1;r.y0=D.at[1]+1;r.w=w;r.h=h;r.floor=T.STONEF;r.chests=[];r.traps=[];r.long=D;r.multi=1;r.sp=[];
 for(let y=-1;y<=h;y++)for(let x=-1;x<=w;x++)map[at(r,x,y)]=wl;
 const dx=Math.floor(w/2);r.door={tx:r.x0+dx,ty:r.y0+h};map[at(r,dx,h)]=T.DOOR;
 const Z={},keep=new Set(),kp=(x,y,n)=>{for(let j=-n;j<=n;j++)for(let i=-n;i<=n;i++)keep.add((x+i)+','+(y+j));};
 D.rooms.forEach((q,k)=>{const [x0,y0,x1,y1]=q.r;Z[q.id]={x0,y0,x1,y1,k};for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++)map[at(r,x,y)]=T[q.f];});
 const zid=new Int8Array(w*h).fill(-1),vm=new Int32Array(w*h);
 for(const q of D.rooms){const z=Z[q.id];for(let y=z.y0;y<=z.y1;y++)for(let x=z.x0;x<=z.x1;x++){zid[y*w+x]=z.k;vm[y*w+x]=1<<z.k;}}
 // Freie Formen (runde Höhlen, Seen, Schatzhügel): D.form(x,y,Raum) gibt die Kachel oder nichts zurück
 if(D.form)for(const q of D.rooms){const z=Z[q.id];for(let y=z.y0;y<=z.y1;y++)for(let x=z.x0;x<=z.x1;x++){const t=D.form(x,y,q);if(t){map[at(r,x,y)]=T[t];if(t!=='BRIDGE')keep.add(x+','+y);}}}
 r.gates=D.links.map(([a,c,x0,y0,x1,y1,gx0,gy0,gx1,gy1,nd])=>{for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){map[at(r,x,y)]=T.STONEF;vm[y*w+x]=1<<Z[a].k|1<<Z[c].k;kp(x,y,1);}
  return{x:r.x0+gx0,y:r.y0+gy0,x1:r.x0+gx1,y1:r.y0+gy1,vert:gy0===gy1,need:[].concat(nd).map(i=>Z[i].k),open:0,up:false};});
 kp(dx,h-1,1);kp(dx,h-2,1);kp(dx,2,2);
 const S=(x,y,t)=>{map[at(r,x,y)]=t;};
 for(const [t,x0,y0,x1=x0,y1=y0] of D.fixed)for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){S(x,y,T[t]);keep.add(x+','+y);}
 if(D.form){const seen=new Uint8Array(w*h),q=[(h-1)*w+dx];seen[q[0]]=1;while(q.length){const i=q.pop(),x=i%w,y=(i-x)/w;for(const [ox,oy] of [[1,0],[-1,0],[0,1],[0,-1]]){const nx=x+ox,ny=y+oy,j=ny*w+nx;if(nx<0||ny<0||nx>=w||ny>=h||seen[j]||SOLIDS[map[at(r,nx,ny)]])continue;seen[j]=1;q.push(j);}}
  for(let i=0;i<w*h;i++)if(!seen[i]&&!SOLIDS[map[at(r,i%w,Math.floor(i/w))]])S(i%w,Math.floor(i/w),wl);}// abgeschnittene Ecken schließen
 if(D.deko){r.deko=new Map();for(const [k,x,y,s,dr] of D.deko)r.deko.set((r.x0+x)+','+(r.y0+y),[k,s||1,dr||0]);}if(D.elara)r.elara=[r.x0+D.elara[0],r.y0+D.elara[1]];
 for(const [x,y] of D.chests){S(x,y,T.CHEST);kp(x,y,1);r.chests.push({tx:r.x0+x,ty:r.y0+y,loot:'dungeon',opened:false,at:0});}
 for(const q of D.rooms){if(q.mini)kp(q.mini.at[0],q.mini.at[1],1);if(q.rest){kp(q.rest[0],q.rest[1],1);S(q.rest[0],q.rest[1],T.STONEF);}}
 const bad=new Set();placeTraps(r,D,Z,bad,kp);
 // Einrichtung: fest je Dungeon, aber nie so, dass ein Feld unerreichbar wird
 const solid=(x,y)=>!!SOLIDS[map[at(r,x,y)]];
 const badF=new Uint8Array(w*h);for(const k of bad){const [x,y]=k.split(',').map(Number);if(x>=0&&y>=0&&x<w&&y<h)badF[y*w+x]=1;}
 const whole=()=>{const seen=new Uint8Array(w*h),q=[(h-1)*w+dx],o0=at(r,0,0);seen[q[0]]=1;const zu=(nx,ny)=>{const j=ny*w+nx;if(nx<0||ny<0||nx>=w||ny>=h||seen[j]||badF[j]||SOLIDS[map[o0+ny*W+nx]])return;seen[j]=1;q.push(j);};while(q.length){const i=q.pop(),x=i%w,y=(i-x)/w;zu(x+1,y);zu(x-1,y);zu(x,y+1);zu(x,y-1);}
  for(let y=0,i=0;y<h;y++)for(let x=0;x<w;x++,i++)if(!seen[i]&&!badF[i]&&!SOLIDS[map[o0+y*W+x]])return false;
  return D.chests.every(([x,y])=>[[1,0],[-1,0],[0,1],[0,-1]].some(([ox,oy])=>{const nx=x+ox,ny=y+oy;return nx>=0&&ny>=0&&nx<w&&ny<h&&seen[ny*w+nx];}));};
 let sd=0;const rn=()=>h2(b.x*7+(sd++)*13,b.y*3+sd*5,2973);
 for(const q of D.rooms){const z=Z[q.id];for(let i=0;i<q.pn*1.7;i++){let x=z.x0+Math.floor(rn()*(z.x1-z.x0+1)),y=z.y0+Math.floor(rn()*(z.y1-z.y0+1));const t=T[q.props[Math.floor(rn()*q.props.length)]];
   if(SOLIDS[t]&&rn()<.7){if(rn()<.5)x=rn()<.5?z.x0:z.x1;else y=rn()<.5?z.y0:z.y1;}// das meiste steht an der Wand
   if(keep.has(x+','+y)||solid(x,y))continue;const old=map[at(r,x,y)];const lk=!SOLIDS[t]||harmlos(x,y,(X,Y)=>X>=0&&Y>=0&&X<w&&Y<h&&!solid(X,Y)&&!bad.has(X+','+Y));S(x,y,t);if(!lk&&!whole())S(x,y,old);}}
 r.okReach=whole();
 // Sichtbarkeit: Wände gehören zu allen Räumen, an die sie grenzen
 const vm2=vm.slice();for(let y=0;y<h;y++)for(let x=0;x<w;x++){if(vm[y*w+x])continue;let m=0;for(let j=-1;j<=1;j++)for(let i=-1;i<=1;i++){const nx=x+i,ny=y+j;if(nx>=0&&ny>=0&&nx<w&&ny<h)m|=vm[ny*w+nx];}vm2[y*w+x]=m;}
 r.flAt=(tx,ty)=>{const k=zid[(ty-r.y0)*w+tx-r.x0];return k>=0&&tx>=r.x0&&tx<r.x0+w?T[D.rooms[k].f]:T.STONEF;};
 r.vmask=vm2;r.zid=zid;r.zrect=D.rooms.map(q=>Z[q.id]);r.zones=D.rooms.map(q=>[...q.r,q.n]);
 r.rests=D.rooms.filter(q=>q.rest).map(q=>({x:r.x0+q.rest[0],y:r.y0+q.rest[1]}));
 delete r._f;delete r._fk;}
// Alte Plätze erst alle leeren, dann die langen Dungeons in einem Raster rechts neben der Welt anlegen (4 Spalten, je 64x54 Felder)
const DA=Object.keys(PLAN).map(id=>BUILD.find(q=>q.id===id)).filter(b=>b&&b.room&&b.room.dungeon);
for(const {room:r} of DA)for(let y=-1;y<=r.h;y++)for(let x=-1;x<=r.w;x++)map[at(r,x,y)]=T.VOID;
DA.forEach((b,i)=>{const D=PLAN[b.id];D.at=D.at||[G.WW+8+(i%4)*64,790+Math.floor(i/4)*54];build(b.room,D);});

// ---- Ablauf
const zoneAt=(r,px,py)=>{const x=Math.floor(px/TILE)-r.x0,y=Math.floor(py/TILE)-r.y0;return x<0||y<0||x>=r.w||y>=r.h?-1:r.zid[y*r.w+x];};
const gateVDS=g=>{for(let y=g.y;y<=g.y1;y++)for(let x=g.x;x<=g.x1;x++)VDS[y*W+x]=g.up?0:1;};
G.gateBlock=(tx,ty)=>!!(G.room&&G.room.long&&VDS[ty*W+tx]);
// Beim Betreten (aus enterRoom in core.js): Fortschritt laden, Truhen und Gitter stellen
G.dlEnter=r=>{const P=G.P,all=P.dun||(P.dun={});let s=all[r.id];if(!s||s.done||Date.now()-s.at>KEEP||s.at>Date.now()+6e4){s=all[r.id]={m:0,at:Date.now(),done:0};for(const c of r.chests)c.opened=false;}
 r.st=r.long.rooms.map((q,k)=>({clr:!!(s.m&1<<k),on:false,wave:0,wt:0}));r.zNow=-1;r.stuckT=0;
 r.revM=1;r.st.forEach((q,k)=>{if(q.clr)r.revM|=1<<k;});
 for(const g of r.gates){g.up=need(g,k=>r.st[k].clr);g.open=g.up?1:0;gateVDS(g);}
 // Ein laufender Nebenauftrag braucht immer eine Truhe, die sich öffnen lässt
 if(P.side)for(const k in P.side){const q=(G.SQ||{})[k],st=P.side[k];if(q&&q.fetch===r.id&&st&&st.st==='active'&&!st.got&&r.chests.every(c=>c.opened))r.chests[0].opened=false;}
 if(s.m)G.toast('Die Räume, die du schon freigekämpft hast, sind noch leer.','#c8e6c9');};
function spots(r,k,n){const P=G.P,z=r.zrect[k],L=[];for(let y=z.y0;y<=z.y1;y++)for(let x=z.x0;x<=z.x1;x++){const tx=r.x0+x,ty=r.y0+y;if(!G.walkTile(tx,ty)||r.traps.some(t=>t.x===tx&&t.y===ty))continue;L.push([(tx+.5)*TILE,(ty+.5)*TILE]);}
 const out=[];for(const gap of [[4.5,2],[3,1.4],[1.5,0]]){for(let t=0;t<60&&out.length<n&&L.length;t++){const p=pick(L);if(Math.hypot(p[0]-P.x,p[1]-P.y)<gap[0]*TILE||out.some(o=>Math.hypot(o[0]-p[0],o[1]-p[1])<gap[1]*TILE)||!G.canMove(p[0],p[1],11))continue;out.push(p);}}
 while(out.length<n)out.push([(r.x0+(z.x0+z.x1+1)/2)*TILE,(r.y0+(z.y0+z.y1+1)/2)*TILE]);return out;}
const puff=(x,y)=>{for(let i=0;i<10;i++)G.parts.push({x:x+rnd(-12,12),y:y+rnd(-8,8),z:4,vx:rnd(-50,50),vy:rnd(-50,30),life:.6,c:'#8a8074',smoke:1});};
function spawnWave(r,k,i){const kinds=r.long.rooms[k].waves[i],sp=spots(r,k,kinds.length);kinds.forEach((kk,j)=>{const el=kk[0]==='*',t=el?kk.slice(1):kk,m=G.mkMonster(t,r.lvl,sp[j][0],sp[j][1]);
  m.room=r.id;m.passive=false;m.flee=0;m.hid=0;m.dz=k;m.xp=Math.max(1,Math.round(m.xp*.6));m.maxhp=m.hp=Math.round(m.maxhp*r.tune.hp);m.dmg*=r.tune.dmg;// mehr Gegner als früher, deshalb weniger Erfahrung je Gegner
  if(el){m.elite=1;m.maxhp=m.hp=Math.round(m.maxhp*1.7);m.dmg*=1.15;m.xp=Math.round(m.xp*1.8);m.scale*=1.18;m.r=Math.round(m.r*1.15);m.name='Elite-'+m.name;}
  // Sehr zähe Arten (Golem, Troll) etwas zurücknehmen, weil hier viele nacheinander kommen
  const mt=G.MT[t],cap=r.long.cap&&r.long.cap[t]||[1.6,1.35];if(mt.hp>cap[0])m.maxhp=m.hp=Math.round(m.maxhp*cap[0]/mt.hp);if(mt.dmg>cap[1])m.dmg*=cap[1]/mt.dmg;
  if(mt.ai==='ranged'&&m.spd>85)m.spd=85;// sonst laufen flinke Schützen im geschlossenen Raum endlos davon
  if(i>0){m.aggro=true;m.provoked=true;puff(m.x,m.y);}G.mons.push(m);});}
function wake(r,k){const s=r.st[k],q=r.long.rooms[k];s.on=true;
 if(q.mini){const c=q.mini,m=G.mkMini(c.base,r.lvl+1,(r.x0+c.at[0]+.5)*TILE,(r.y0+c.at[1]+.5)*TILE);m.name=c.name;m.maxhp=m.hp=Math.round(m.maxhp*c.hp*r.tune.hp);m.dmg*=c.dmg*r.tune.dmg;Object.assign(m.B,{abil:c.abil,minion:c.minion});m.room=r.id;m.dz=k;m.dmini=1;G.mons.push(m);G.toast(`${c.name} versperrt dir den Weg!`,'#ff8a65',true);G.sfx('aggro',{type:'boss'});}
 if(q.waves.length)spawnWave(r,k,0);
 if(q.boss&&q.still){}else if(q.boss)G.toast('Die Kammer des Wächters!','#ff8a80',true);else if(!q.mini)G.toast(q.n+(q.opt?' – ein Umweg, der sich lohnen kann':''),'#ffd54f');}
const left=(r,k)=>{let n=0;for(const m of G.mons)if(!m.dead&&m.dz===k&&m.room===r.id)n++;return n;};
function clear(r,k){const P=G.P,s=r.st[k],q=r.long.rooms[k];s.clr=true;const sv=(P.dun||(P.dun={}))[r.id]||(P.dun[r.id]={m:0,at:0,done:0});sv.m|=1<<k;sv.at=Date.now();
 if(q.boss)sv.done=1;// nach dem Endboss ist der Dungeon beim nächsten Besuch wieder voll
 let n=0;for(const g of r.gates)if(!g.up&&need(g,i=>r.st[i].clr)){g.up=true;gateVDS(g);n++;}if(n){r._fk=null;G.sfx('chains');G.addShake(.15);}
 if(q.msg)G.toast(q.msg,'#c8e6c9',true);
 else if(q.boss)G.toast('Der Wächter ist gefallen. Die Schatzkammer steht offen!','#ffd54a',true);
 else if(q.mini)G.toast('Der Weg in die Tiefe ist frei.','#ffd54a',true);
 else if(n&&(q.waves.length))G.toast('Geschafft! Das Gitter hebt sich.','#c8e6c9');}
const fighting=()=>G.mons.some(m=>!m.dead&&m.aggro);
G.dlTick=dt=>{const r=G.room,P=G.P;if(!r||!r.long||!r.st||P.dead)return;
 for(const g of r.gates){if(g.up&&g.open<1)g.open=Math.min(1,g.open+dt*1.1);gateVDS(g);}// jedes Bild neu setzen: der Dorfumbau leert VDS
 const k=zoneAt(r,P.x,P.y);if(k>=0){r.zNow=k;if(!r.st[k].on&&!r.st[k].clr)wake(r,k);}
 r.st.forEach((s,i)=>{if(!s.on||s.clr)return;const q=r.long.rooms[i];
  if(q.boss){if(!G.mons.some(m=>(m.hort||m.B&&m.B.dboss)&&!m.dead&&m.room===r.id))clear(r,i);return;}
  const n=left(r,i);if(s.wave+1<q.waves.length){if(n<=1){s.wt+=dt;if(s.wt>1.1){s.wt=0;s.wave++;G.toast('Verstärkung!','#ff8a65',true);G.sfx('horn');spawnWave(r,i,s.wave);}}}
  else if(!n)clear(r,i);});
 // Festhängende Gegner zurückholen, sonst bliebe ein Gitter für immer zu
 r.stuckT+=dt;if(r.stuckT>1){r.stuckT=0;for(const m of G.mons){if(m.dead||m.dz==null||m.room!==r.id)continue;const s=r.st[m.dz];if(r.zNow===m.dz&&G.dunPD(m)>=1e9||!G.canMove(m.x,m.y,m.cr))m._stk=(m._stk||0)+1;else m._stk=0;if(m._stk>=5&&s&&!s.clr){const p=spots(r,m.dz,1)[0];m.x=p[0];m.y=p[1];m.home={x:p[0],y:p[1]};m.st=null;m.jump=0;m._stk=0;puff(m.x,m.y);}}}
 // Hinweis am geschlossenen Gitter
 G._gtT=(G._gtT||0)-dt;if(G._gtT<=0)for(const g of r.gates)if(!g.up&&Math.abs(P.x/TILE-(g.x+g.x1+1)/2)<1.6&&Math.abs(P.y/TILE-(g.y+g.y1+1)/2)<1.6){G._gtT=6;const o=g.need.filter(i=>!r.st[i].clr),n=left(r,o[0]);G.toast(o[0]===r.zNow&&n?`Das Gitter bleibt zu, bis der Raum leer ist. Noch ${n} Gegner.`:g.need.length>1?'Hier fehlt noch: '+o.map(i=>r.long.rooms[i].n).join(' und ')+'.':'Dieses Gitter öffnet sich erst von der anderen Seite.','#ffcc80');break;}
 // Rastfeuer
 for(const f of r.rests){if(Math.hypot(P.x/TILE-f.x-.5,P.y/TILE-f.y-.5)<2.6&&!fighting()){const S=G.S;if(P.hp<S.maxhp)P.hp=Math.min(S.maxhp,P.hp+S.maxhp*.12*dt);P.mp=Math.min(S.maxMp,P.mp+S.maxMp*.12*dt);if(!r._restT){r._restT=1;G.toast('Am Rastfeuer erholst du dich, solange dich niemand angreift.','#ffcc80',true);}}
  if(Math.random()<dt*9)G.parts.push({x:(f.x+.5)*TILE+rnd(-5,5),y:(f.y+.5)*TILE,z:14,vx:rnd(-8,8),vy:-30,life:.6,c:'#ff9a3a'});}};
// Anzeige oben: Raumname und verbleibende Gegner
G.dlHud=r=>{if(!r||!r.long||!r.st||r.zNow<0)return'';const q=r.long.rooms[r.zNow],s=r.st[r.zNow],n=s.on&&!s.clr&&!q.boss?left(r,r.zNow):0;return`${q.n}${n?` · noch ${n}${s.wave+1<q.waves.length?'+':''} Gegner`:''} · ${r.name}, Stufe ~${r.lvl}`;};
})();
