// ===== v77: Themen für die übrigen langen Dungeons =====
// Ein Thema nimmt einen der fünf Grundrisse (hut, zisterne, pestgruft, rundgang, kehre), auf Wunsch gespiegelt,
// und füllt ihn mit eigenen Räumen, Gegnern, Böden, Farben und einem eigenen Zwischenboss.
(()=>{
'use strict';
const G=window.G;
// Rollen: w = schwach, n = normal, r = Fernkampf, s = stark, '*' = Elite
const BASIS={
 // Rundgang: linke Seite hinauf, Zwischenboss in der Mitte (öffnet den Rückweg zum Eingang), rechte Seite hinauf zum Endboss
 rundgang:{w:60,h:50,rooms:[
   {id:'ent',r:[24,41,35,49],tr:1,waves:['w w n'],pn:9},
   {id:'a',r:[4,38,20,49],f2:1,tr:2,waves:['n n w','n s'],pn:16},
   {id:'b',r:[4,23,14,34],tr:3,waves:['r w w'],pn:8},
   {id:'c',r:[19,23,40,36],tr:2,mini:[30,26],waves:['w'],pn:9,msg:'Der Rückweg zum Eingang ist offen, und tiefer hinein geht es auch.'},
   {id:'d',r:[45,23,55,37],f2:1,tr:3,waves:['n s','*n r'],pn:12},
   {id:'e',r:[44,11,55,19],tr:2,waves:['s r','n w'],pn:9},
   {id:'f',r:[19,14,40,19],tr:1,rest:[22,16],waves:['n n r','*s w'],pn:9,msg:'Zwei Gitter heben sich. Eines führt zum Wächter, das andere zurück zur Mitte.'},
   {id:'g',r:[4,12,14,19],opt:1,tr:2,waves:['*n s'],pn:7},
   {id:'boss',r:[17,0,42,10],boss:1,tr:2,waves:[],pn:7},
   {id:'sch',r:[4,2,13,8],waves:[],props:['GOLD','GOLD','BARREL'],pn:7}],
  links:[['ent','a',21,44,23,45,22,44,22,45,'ent'],['a','b',8,35,9,37,8,36,9,36,'a'],['b','c',15,28,18,29,17,28,17,29,'b'],['c','ent',29,37,30,40,29,39,30,39,'c'],
   ['c','d',41,29,44,30,43,29,43,30,'c'],['d','e',49,20,50,22,49,21,50,21,'d'],['e','f',41,15,43,16,42,15,42,16,'e'],['f','c',34,20,35,22,34,21,35,21,'f'],
   ['b','g',8,20,9,22,8,21,9,21,'b'],['f','boss',29,11,31,13,29,12,31,12,'f'],['boss','sch',14,5,16,6,15,5,15,6,'boss']],
  chests:[[4,49],[4,12],[14,12],[55,11],[4,2],[13,2],[55,37],[40,23]],
  fixed:[['PILLAR',23,26],['PILLAR',36,26],['PILLAR',23,33],['PILLAR',36,33],['PILLAR',21,3],['PILLAR',38,3],['PILLAR',21,8],['PILLAR',38,8],['POOL',10,42,14,45],['POOL',49,28,51,32]]},
 // Kehre: breite Hallen hin und zurück, Zwischenboss oben rechts, Ruhe vor dem Endboss
 kehre:{w:60,h:50,rooms:[
   {id:'ent',r:[24,41,35,49],tr:1,waves:['w w'],pn:9},
   {id:'h1',r:[30,30,55,37],tr:3,waves:['n w r','n s'],pn:15},
   {id:'h2',r:[4,30,25,37],f2:1,tr:2,rest:[15,32],waves:['n n w','*n w'],pn:14},
   {id:'h3',r:[4,19,19,26],tr:2,waves:['r n w','s r'],pn:10},
   {id:'h4',r:[24,19,37,26],f2:1,tr:2,waves:['n n','*s'],pn:9,msg:'Zwei Gitter heben sich. Eines ist eine Abkürzung zurück nach unten.'},
   {id:'mid',r:[42,15,55,26],tr:2,mini:[48,19],waves:['w'],pn:7},
   {id:'e',r:[44,2,55,11],rest:[50,6],waves:[],pn:7},
   {id:'g',r:[4,11,14,15],opt:1,tr:1,waves:['*s w'],pn:6},
   {id:'boss',r:[18,0,40,11],boss:1,tr:2,waves:[],pn:7},
   {id:'sch',r:[4,1,13,7],waves:[],props:['GOLD','GOLD','BARREL'],pn:7}],
  links:[['ent','h1',33,38,34,40,33,39,34,39,'ent'],['h1','h2',26,33,29,34,28,33,28,34,'h1'],['h2','h3',8,27,9,29,8,28,9,28,'h2'],['h3','h4',20,22,23,23,22,22,22,23,'h3'],
   ['h4','h1',34,27,35,29,34,28,35,28,'h4'],['h4','mid',38,21,41,22,40,21,40,22,'h4'],['mid','e',49,12,50,14,49,13,50,13,'mid'],['e','boss',41,5,43,6,42,5,42,6,'e'],
   ['h3','g',8,16,9,18,8,17,9,17,'h3'],['boss','sch',14,4,17,5,16,4,16,5,'boss']],
  chests:[[55,30],[4,30],[4,11],[14,11],[55,15],[4,1],[13,1],[37,19]],
  fixed:[['PILLAR',28,22],['PILLAR',33,22],['PILLAR',8,22],['PILLAR',15,22],['PILLAR',22,3],['PILLAR',36,3],['PILLAR',22,8],['PILLAR',36,8],['POOL',42,33,47,34]]}};
// tint: Farbe von Boden und Wänden · pool: Becken aus Wasser oder Lava, ohne Angabe Säulenreihe
const T=(basis,m,f2,tint,pool,mobs,mini,props,namen)=>({basis,m,f2,tint,pool,mobs,mini,props,namen});
const THEMEN={
 wolfden:T('rundgang',0,'STRAW',[1.02,.94,.8],'',{w:'fox',n:'wolf',r:'wolf',s:'shadowhound'},['bear','Der alte Höhlenbär',['slam','sweep','leap']],['BONES','BONES','ROCK','HAY'],
  ['Höhlenmaul','Schlafmulde','Enger Spalt','Knochenplatz','Welpenbau','Fuchsbau','Heulende Galerie','Verlassene Bärenhöhle','Lager der Wolfsmutter','Beuteversteck']),
 wtower:T('kehre',0,'WOOD',[.95,1.02,.95],'',{w:'ghost',n:'zombie',r:'witch',s:'ghoul'},['skeleton','Der letzte Turmhauptmann',['sweep','slam','summon']],['BARREL','CRATE','SHELF','BONES'],
  ['Turmtor','Wachstube','Mannschaftslager','Waffenkammer','Untere Treppe','Halle des Hauptmanns','Turmkammer','Zelle des Deserteurs','Hexenboden','Grimeldas Vorrat']),
 grotto:T('hut',1,'SAND',[1.05,.92,.78],'WATER',{w:'goblin',n:'orc',r:'shaman',s:'troll'},['troll','Schluchttroll Mork',['slam','leap','sweep']],['ROCK','BONES','CRATE','ROCK'],
  ['Schluchteingang','Goblinküche','Tropfsteingang','Beutelager','Kampfgrube','Geheime Spalte','Trollkammer','Trommelhalle','Hinterhalt','Stiller Winkel','Halle des Häuptlings','Kriegsbeute']),
 cellar:T('pestgruft',1,'WOOD',[.8,.74,.7],'',{w:'zombie',n:'skeleton',r:'shaman',s:'ghoul'},['necro','Die Aschewitwe',['volley','slam','leap']],['BARREL','CRATE','SHELF','BONES'],
  ['Verkohlte Treppe','Rußkeller','Verbranntes Archiv','Aschegrube','Weinkeller','Alte Küche','Zugemauerter Raum','Brandkapelle','Malriks Ofenhalle','Verschonte Kammer']),
 banditcave:T('rundgang',1,'WOOD',[1,.94,.84],'',{w:'goblin',n:'bandit',r:'archer',s:'trapper'},['orc','Rausschmeißer Hork',['slam','sweep','leap']],['CRATE','BARREL','SACK','TABLE'],
  ['Wachposten','Schlaflager','Schützengang','Kampfring','Hehlerlager','Fallenstellerwerkstatt','Spelunke','Gefangenenloch','Falks Thronsaal','Räuberschatz']),
 mine:T('zisterne',1,'SAND',[.95,.92,.9],'WATER',{w:'bat',n:'orc',r:'kobold',s:'golem'},['golem','Der Stollenbrecher',['slam','quake','sweep']],['ROCK','CRATE','CART','ROCK'],
  ['Förderschacht','Große Pumpenhalle','Eingestürzter Stollen','Westliches Pumpwerk','Fledermausnest','Östliches Pumpwerk','Vergessene Ader','Orklager','Brecherkammer','Erzherz','Goldkammer']),
 shrine:T('kehre',1,'STONEF',[1.18,.82,.66],'LAVA',{w:'lavaslime',n:'lavaslime',r:'imp',s:'knight'},['salamander','Der Glutwurm',['fire','slam','leap']],['BONES','PILLAR','ROCK'],
  ['Rauchportal','Halle der Glut','Pilgerraum','Aschegang','Rüstkammer der Flamme','Glutgrube','Ruhende Flamme','Versiegelter Altar','Allerheiligstes','Opferkammer']),
 cave:T('rundgang',0,'STONEF',[.86,.92,.86],'WATER',{w:'wasp',n:'spider',r:'spider',s:'slime'},['spider','Brutwächterin Skarra',['leap','volley','summon']],['BONES','MUSH','ROCK','BONES'],
  ['Verhangener Eingang','Kokonkammer','Klebriger Gang','Brutkessel','Wespennest','Netzgalerie','Spinnenhalle','Alter Jagdplatz','Ezzras Netz','Eingesponnener Schatz']),
 huegelgrab:T('pestgruft',0,'STONEF',[.9,.97,.92],'',{w:'skeleton',n:'draugr',r:'skarcher',s:'ghoul'},['draugr','Schildbruder Asgrim',['sweep','slam','leap']],['BONES','CRYPT','BONES','ROCK'],
  ['Hügeltor','Halle der Ahnen','Schiffsgrab','Kammer der Klingen','Runengang','Opferkeller','Grab ohne Namen','Hof des Schildbruders','Hrodgars Thron','Grabbeigaben']),
 pyramid:T('zisterne',0,'SAND',[1.22,1.02,.7],'WATER',{w:'jackal',n:'mummy',r:'skarcher',s:'scorpion'},['basilisk','Der Tempelbasilisk',['volley','slam','leap']],['PILLAR','BONES','ROCK','CRYPT'],
  ['Versandete Treppe','Halle der Sonne','Westliche Sandkammer','Kammer des Mondes','Östliche Sandkammer','Kammer der Sterne','Grab des Baumeisters','Grab der Dienerin','Wächterhalle','Thronsaal des Pharao','Goldene Kammer']),
 dwarf:T('kehre',0,'STONEF',[.88,.92,1],'LAVA',{w:'bat',n:'skeleton',r:'greydwarf',s:'troll'},['golem','Schmiedegolem Drom',['quake','slam','sweep']],['ANVIL','CRATE','ROCK','BARREL'],
  ['Bingentor','Schmelzhalle','Wohnstollen','Werkstatt','Runenhalle','Große Schmiede','Kalte Esse','Versperrter Tresor','Grimbarts Steinhalle','Schatz der Zwerge']),
 icecave:T('hut',1,'STONEF',[.82,1.02,1.28],'WATER',{w:'frostslime',n:'draugr',r:'icewitch',s:'icewolf'},['draugr','Der Eingefrorene',['slam','sweep','summon']],['ROCK','BONES','ROCK'],
  ['Eisspalte','Reifkammer','Gletschergang','Erstarrtes Lager','Wolfskessel','Blaue Nische','Halle des Eingefrorenen','Eiszapfenhalle','Spiegelgang','Windstille Kammer','Hrimgerds Eissaal','Gefrorener Schatz']),
 kristall:T('rundgang',1,'STONEF',[1,.86,1.26],'WATER',{w:'icewolf',n:'frostslime',r:'icewitch',s:'golem'},['griffin','Der Kristallgreif',['leap','sweep','volley']],['ROCK','ROCK','BONES'],
  ['Funkelnder Spalt','Geodenkammer','Splittergang','Greifenhorst','Klingende Höhle','Prismenkammer','Leuchtende Galerie','Blinde Druse','Herz des Berges','Kristallhort']),
 abbey:T('pestgruft',1,'WOOD',[.92,.95,1.05],'',{w:'ghost',n:'skeleton',r:'pilzling',s:'wraith'},['banshee','Schwester Isolde',['volley','summon','slam']],['PEW','SHELF','BONES','CRYPT'],
  ['Klosterpforte','Kreuzgang','Schlafsaal der Mönche','Krypta','Kräutergang','Verwilderter Garten','Büßerzelle','Kapelle der Schwester','Saal des Abtes','Reliquienkammer']),
 witchhut:T('kehre',1,'WOOD',[.86,1.05,.84],'WATER',{w:'wisp',n:'zombie',r:'witch',s:'ghoul'},['treant','Der Wurzelknecht',['slam','sweep','leap']],['CAULDRON','SHELF','MUSH','BARREL'],
  ['Schiefe Diele','Kräuterkeller','Kesselraum','Wurzelgang','Trockenboden','Wurzelgrube','Mondkammer','Puppenstube','Morghas Hexenkreis','Verbotene Truhe']),
 mistgate:T('zisterne',1,'STRAW',[.86,.95,1.06],'WATER',{w:'zecke',n:'sucher',r:'runenwirker',s:'treant'},['nebelgarde','Der Torhüter im Nebel',['sweep','slam','leap']],['DEAD','MUSH','BONES'],
  ['Wurzelpforte','Nebelsee','Moosige Höhle','Westliche Wurzelkammer','Zeckennest','Östliche Wurzelkammer','Verwachsene Nische','Sucherbau','Torhüterhalle','Schwarmthron','Verwurzelter Hort']),
 schlund:T('hut',0,'SAND',[1.2,1,.7],'',{w:'skorpling',n:'orc',r:'skarcher',s:'scorpion'},['basilisk','Die Sandnatter',['leap','slam','volley']],['ROCK','BONES','ROCK'],
  ['Schlundrand','Rutschende Kammer','Sandader','Karawanenwrack','Skorpionkessel','Vergrabene Kiste','Nest der Sandnatter','Säulen des Durstes','Treibsandgang','Schattiger Winkel','Kammer des Durstes','Karawanenschatz']),
 sonnengrab:T('kehre',1,'SAND',[1.28,1.06,.68],'WATER',{w:'skeleton',n:'mummy',r:'skarcher',s:'scorpion'},['skeleton','Hohepriester Senbi',['fire','summon','slam']],['PILLAR','BONES','CRYPT'],
  ['Sonnentor','Prozessionshalle','Priesterquartier','Gang der Spiegel','Balsamierkammer','Altar der Mittagssonne','Kühle Kammer','Grab des Schreibers','Ramets Ruhestätte','Grabschatz']),
 rabenturm:T('kehre',0,'WOOD',[.84,.86,.98],'',{w:'aaskraehe',n:'skeleton',r:'skarcher',s:'grabghul'},['wraith','Der Glöckner',['slam','sweep','summon']],['SHELF','BONES','CRATE'],
  ['Rabenpforte','Federhalle','Knochenarchiv','Zugige Treppe','Schreibstube','Glockenstuhl','Stilles Nest','Eingemauerte Kammer','Morvs Beschwörungskreis','Rabenhort']),
 dornengrab:T('rundgang',0,'STRAW',[.86,1.04,.8],'WATER',{w:'muecken',n:'moorleiche',r:'thornvine',s:'grabghul'},['treant','Der Dornenritter',['sweep','slam','leap']],['DEAD','BONES','CRYPT','MUSH'],
  ['Überwachsenes Tor','Rosengarten der Toten','Rankengang','Dornenring','Moderteich','Efeukammer','Blühende Halle','Grab des Gärtners','Schoß der Dornenmutter','Überwucherter Schatz']),
 koenigsgruft:T('zisterne',1,'STONEF',[.84,.88,1.04],'WATER',{w:'aaskraehe',n:'skeleton',r:'skarcher',s:'draugr'},['knight','Marschall Corvin',['sweep','leap','slam']],['CRYPT','BONES','PILLAR'],
  ['Königstreppe','Halle der Kronen','Gruft der Söhne','Westliche Siegelkammer','Gruft der Töchter','Östliche Siegelkammer','Grab des Narren','Grab der Leibwache','Wache des Marschalls','Thron des Krähenfürsten','Kronschatz'])};
// Gegner der drei ersten Grundrisse in Rollen übersetzen
const ROLLE={zombie:'n',spider:'w',ghoul:'s',skeleton:'n',skarcher:'r',wolf:'w',rat:'w',skorpling:'n',tarantel:'s',krabbler:'s',mummy:'s',moorleiche:'s',grabghul:'s',aaskraehe:'w',muecken:'w'};
const SANFT=['wtower','witchhut','cellar','grotto','schlund','pyramid','sonnengrab','kristall'],HOCH=['pyramid','dwarf','icecave','kristall','abbey','witchhut','mistgate'];
G.dungeonThemen=PLAN=>{const cp=o=>JSON.parse(JSON.stringify(o));
 for(const id in THEMEN){const t=THEMEN[id],roh=BASIS[t.basis],D=cp(roh||PLAN[t.basis]),w=D.w,mx=x=>t.m?w-1-x:x;
  const span=(a,i,j)=>{const p=mx(a[i]),q=mx(a[j]);a[i]=Math.min(p,q);a[j]=Math.max(p,q);};
  const wo=n=>D.rooms.findIndex(q=>q.id===n),na=n=>t.namen[wo(n)];
  D.rooms.forEach((q,i)=>{q.n=t.namen[i];span(q.r,0,2);if(q.rest)q.rest[0]=mx(q.rest[0]);
   q.f=q.f2||(q.f&&q.f!=='STONEF')?t.f2:'STONEF';if(q.id!=='sch')q.props=t.props;
   q.waves=q.waves.map(v=>(Array.isArray(v)?v:v.split(' ')).map(k=>{const e=k[0]==='*',b=e?k.slice(1):k;return(e?'*':'')+t.mobs[roh?b:ROLLE[b]];}));
   if(q.mini){const at=roh?q.mini:q.mini.at,b=G.MT[t.mini[0]];q.mini={base:t.mini[0],name:t.mini[1],at:[mx(at[0]),at[1]],hp:.55/b.hp,dmg:(b.ai==='ranged'?.52:.76)/b.dmg,abil:t.mini[2],minion:t.mobs.w};}});
  if(t.basis==='zisterne'){D.rooms[wo('hub')].msg=`Zwei Gitter heben sich. Räume „${na('wpu')}“ und „${na('opu')}“, dann öffnet sich das große Tor.`;for(const k of ['wpu','opu'])D.rooms[wo(k)].msg='Geschafft! Ein Gitter öffnet den kurzen Weg zurück zum Rastfeuer.';}
  if(t.basis==='pestgruft'){D.rooms[wo('bei')].msg=`Zwei Wege: „${na('sie')}“ mit wenigen harten Gegnern oder „${na('rat')}“ mit vielen kleinen und Fallen.`;D.rooms[wo('mid')].msg='Der Weg zum Wächter ist frei, und das Feuer hier wärmt wieder.';}
  if(t.basis==='hut')D.rooms[wo('gan')].msg='Zwei Gitter heben sich – eines öffnet eine Abkürzung zurück.';
  for(const l of D.links){span(l,2,4);span(l,6,8);}
  for(const c of D.chests)c[0]=mx(c[0]);
  D.fixed=D.fixed.filter(f=>['PILLAR','ALTAR','CRYPT','WATER','POOL'].includes(f[0])||f[0]==='PEW'&&id==='abbey').flatMap(f=>{const [k,x0,y0,x1=x0,y1=y0]=f,a=Math.min(mx(x0),mx(x1)),b=Math.max(mx(x0),mx(x1));
   if(k!=='WATER'&&k!=='POOL')return[[k,a,y0,b,y1]];if(t.pool)return[[t.pool,a,y0,b,y1]];return[['PILLAR',a,y0],['PILLAR',b,y0],['PILLAR',a,y1],['PILLAR',b,y1]];});
  delete D.rock;delete D.tk;const lang=D.rooms.find(q=>q.id==='tun'||q.id==='wka'||q.id==='b');if((G.DTRAP[id]||[]).includes('rock')&&lang)D.rock=lang.id;
  // Obergrenzen für Leben und Schaden je Rolle, damit alle Dungeons ähnlich schwer sind wie die Jägerhütte
  D.cap={};for(const k of ['s','r','n','w'])D.cap[t.mobs[k]]={w:[.85,.85],n:[1.15,1.05],r:[.75,.95],s:[1.55,1.15]}[k];
  // Feinabgleich nach Probeläufen: diese waren noch etwas zu hart, hohe Stufen zu zäh
  D.tune={dmg:SANFT.includes(id)?.85:1,hp:HOCH.includes(id)?.8:1};
  D.tint=t.tint.map(v=>1+(v-1)*.65);D.v=t.basis;PLAN[id]=D;}};
})();
