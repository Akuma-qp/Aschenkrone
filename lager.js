// Aschenkrone – Zeltlager an den Straßen und das eigene Lager draußen (alle Welten)
// Durchreisende: Die Lager suchen sich beim Start selbst einen freien Platz an einer Straße, weit weg von Dörfern, Türen und Fundorten. Wer dort sitzt, ist eine Figur aus einem der Dörfer, die ein paar Tage unterwegs ist (GRUPPEN).
// Taschenrunenstein: wie ein Runenstein im Dorf, nur mit FUNF Feldern Radius (Eintrag in G.RUNES mit klein:1). Eigenes Lager: P.lager = {z:[x,y] Zelt, r:[x,y] Stein}. Die Werkbank gibt es schon (G.STATION).
// P.reise = {st, n}: 0 nichts, 1 Kreaturen ums Lager vertreiben (n = wie viele), 2 geschafft, 3 Stein bekommen.
(()=>{'use strict';
const T=G.TILE,t=G.T,W=G.W,FUNF=5,KILLS=8,AB=4,h2=G.h2,at=G.tileAt,K=G.KRAM||(G.KRAM=[]);if(!G.LEINEN)G.LEINEN=[];if(!G.HUNDE)G.HUNDE=[];
const FREI=new Set([t.GRASS,t.GRASS2,t.DGRASS,t.SAND,t.SNOW,t.DIRT,t.ASH,t.FLOWER,t.BURNT,t.STUMP]),NATUR=new Set([...FREI,t.TREE,t.DEAD,t.ROCK,t.CACTUS,t.MUSH,t.BONES,t.HERBS]);
const Z={};for(const [id,z] of [['lagerzelt',{n:'Reisezelt',ic:'⛺',name:'Reisezelt',price:150,sell:20,desc:'In die Hand nehmen und draußen auf freien Boden stellen, mit Feuerstelle davor. Ab 21 Uhr kannst du darin schlafen, am besten neben einem Taschenrunenstein. Du kannst es jederzeit wieder einpacken.'}],['taschenrune',{n:'Taschenrunenstein',ic:'🜂',name:'Taschenrunenstein',price:900,sell:0,desc:'Ein Runenstein für unterwegs. In die Hand nehmen und draußen aufstellen: Im Umkreis von fünf Schritten kommt keine Kreatur an dich heran. Du kannst ihn jederzeit wieder einpacken.'}]]){Z[id]=z;G.STACK[id]={name:z.name,type:'tool',tool:'bench',ic:z.ic,price:z.price,sell:z.sell,desc:z.desc};}
G.LAGER=Z;
G.CRAFT.push({id:'lagerzelt',cat:'m',out:'lagerzelt',n:1,in:G.STACK.faser?{stock:8,faser:14}:{stock:8,holz:4,harz:1}});
// Wer Ottos Zelt hat (zuhause.js), braucht kein zweites: Es gibt dann keins zu kaufen oder herzustellen
const otto=()=>!!(G.P&&G.P.home&&G.P.home.zelt),EINS='Du hast schon ein Zelt, eins reicht.';
{const w=G.craftWhy,c=G.craft;G.craftWhy=(r,n)=>r.id==='lagerzelt'&&otto()?EINS:w(r,n);G.craft=(id,n)=>{if(id==='lagerzelt'&&otto()){G.toast(EINS,'#ff8a80');return false;}return c(id,n);};}
// ---- Plätze für die Lager der Durchreisenden ----
const LAGER=[];
{const C=[],weit=(x,y)=>{if(G.cV(x,y)<(G.STADT||G.SEEH?G.CR:G.RV)+26||G.biome(x,y)==='village')return false;
  for(const o of G.TOWNS)if(Math.hypot(o.x-x,o.y-y)<o.r+20)return false;for(const b of G.BUILD)if(x>b.x-15&&x<b.x+b.w+15&&y>b.y-15&&y<b.y+b.h+15)return false;
  for(const L of [G.POI,G.OCH,G.WAYS])for(const o of L)if(Math.hypot(o.tx-x,o.ty-y)<14)return false;for(const o of [G.CAMP,G.RAUB,G.LEGION,G.BANDITS,G.CITADEL,G.HUNT,G.SCHWC,G.ASHVALE,G.LAIR,G.CRYPT,G.SUMMIT])if(o&&o.x!=null&&Math.hypot(o.x-x,o.y-y)<30)return false;
  for(const r of G.RUNES)if(Math.hypot(r.x-x,r.y-y)<22)return false;for(const e of K)if(Math.abs(e.x-x)<12&&Math.abs(e.y-y)<12)return false;return true;};
 const platz=(x,y)=>{for(let b=-5;b<=4;b++)for(let a=-5;a<=5;a++)if(!NATUR.has(at(x+a,y+b)))return false;return true;};
 for(let y=20;y<G.H-20;y++)for(let x=20;x<G.WW-20;x++){if(at(x,y)!==t.PATH||h2(x,y,733)>.12)continue;for(const [a,b] of [[0,-7],[0,7],[-7,0],[7,0]]){const p=x+a,q=y+b;if(p>15&&q>15&&p<G.WW-15&&q<G.H-15&&platz(p,q)&&weit(p,q)){C.push([p,q]);break;}}}
 // von der Heimat aus nach außen, jedes ein gutes Stück vom nächsten entfernt
 const heim=c=>Math.hypot(c[0]-G.VCX,c[1]-G.VCY),n=G.WORLD==='aldmark'?5:3;C.sort((a,b)=>heim(a)-heim(b));
 for(const c of C)if(LAGER.length<n&&LAGER.every(l=>Math.hypot(l[0]-c[0],l[1]-c[1])>150))LAGER.push(c);}
const setz=(x,y,v)=>{G.map[y*W+x]=v;},grund=(x,y)=>{const b=G.biome(x,y);return b==='winter'||b==='peaks'?t.SNOW:b==='desert'||b==='dune'?t.SAND:b==='ash'?t.ASH:t.DIRT;};
LAGER.forEach(([x,y],i)=>{for(let b=-5;b<=4;b++)for(let a=-5;a<=5;a++){const d=Math.hypot(a,b*1.15),q=at(x+a,y+b);if(d<2.9+h2(x+a,y+b,31)*1.3)setz(x+a,y+b,grund(x+a,y+b));else if(d<5.6&&!FREI.has(q))setz(x+a,y+b,grund(x,y)===t.DIRT?t.GRASS:grund(x,y));}
 setz(x-3,y-2,t.TENT);setz(x+3,y-3,t.TENT);setz(x,y,t.FIRE);G.RUNES.push({x:x+3,y:y+1,n:'Zeltlager',r:FUNF+2,klein:1});
 K.push({k:'karren',x:x-.5,y:y-3.5,r:0,felder:[[x-1,y-4],[x,y-4]],last:2},{k:i%2?'saecke':'kisten',x:x-3.5,y:y+1.5,r:0,felder:[[x-4,y+1]]});
 G.POI.push({id:'reise'+i,name:'Zeltlager an der Straße',text:'Hier rasten Leute aus anderen Dörfern. Am Feuer ist noch Platz, und der kleine Runenstein hält die Nacht draußen.',kind:'reise',tx:x,ty:y});});
G.REISELAGER=LAGER;
// ---- Wer unterwegs ist: [Händler, Bote, der Ängstliche]. Die erste Gruppe bleibt im ersten Lager, bis der Taschenrunenstein vergeben ist ----
const GRUPPEN=[
 {wer:['bodo','marlene','jan'],ware:['lagerzelt','fackel','arrow','bread'],t:['Bauholz aus Waldheim. In der Stadt zahlen sie das Doppelte, wenn es trocken ankommt. Ein Zelt hätte ich auch übrig, das hier ist ja schon aufgebaut.','Ich soll aushandeln, wer im Winter die Straße räumt. Waldheim sagt: die Stadt. Die Stadt sagt: Waldheim. Und ich sitze dazwischen auf einem Honigfass.','Hast du das gehört? Da, zwischen den Bäumen. Zwei rote Punkte. Ich bin Flößer, ich gehöre aufs Wasser. Da kommen sie wenigstens nicht hin.']},
 {wer:['olaf','freya','knut'],ware:['lagerzelt','met','fackel','potion'],t:['Stockfisch aus Frosthafen. Riecht streng, hält ewig. Zurück nehme ich Korn mit, bei uns wächst ja nichts.','Ich bringe Stoffproben in die Städte. Wenn sie unsere Wolle abnehmen, baut Frosthafen ein zweites Lagerhaus.','Ich habe mein Leben lang Bäume gefällt. Aber letzte Nacht hat einer zurückgeschaut. Ich gehe keinen Schritt weg von diesem Stein.']},
 {wer:['karim','nadia','tarik'],ware:['lagerzelt','wasser','potion2','fackel'],t:['Ware aus dem Süden. Der Weg ist weit, die Achse ist alt, und trotzdem lohnt es sich. Schau ruhig.','Ich verhandle über Zölle. Jedes Tor will Geld sehen, dabei kommt man vor lauter Kreaturen kaum bis zum nächsten.','Gestern waren wir noch zu viert. Der Vierte ist umgekehrt, als es im Gebüsch geknurrt hat. Ich wäre gern mitgegangen.']},
 {wer:['ruko','wiebke','oswin'],ware:['lagerzelt','bread','arrow','mpotion'],t:['Rüben gegen Nägel, das ist mein Geschäft. Bei uns wird gerade viel gebaut, und Nägel wachsen nicht auf dem Feld.','Torf für die Öfen in der Stadt. Ich soll einen festen Preis ausmachen, sonst heizen wir damit selbst.','Kohle brennt, Holz brennt, und trotzdem ist es hier draußen zu dunkel. Leg bitte noch etwas nach. Bitte.']},
 {wer:['ulf','skeggi','wilma'],ware:['lagerzelt','met','potion2','arrow'],t:['Felle und Hörner aus den Bergen. Oben tauscht man sie gegen Lieder, hier unten gegen Gold. Mir ist beides recht.','Ich trage Nachrichten zwischen den Höfen. Mein Rabe wäre schneller, aber der fliegt nicht mehr, seit der Drache da ist.','Ich bin nur Magd, ich sollte einen Korb abgeben. Jetzt sitze ich hier und zähle, wie oft es im Dunkeln knackt. Siebenundzwanzig Mal.']}];
if(G.WORLD==='aldmark')GRUPPEN.unshift({wer:['bw_kunz','bw_leopold','bw_emmerich'],ware:['lagerzelt','fackel','bread','potion'],t:['Waren aus Eichenhain, auf dem Rückweg Holz und Felle. Die Achse hält noch bis zum nächsten Dorf. Hoffe ich. Brauchst du etwas?','Ich verhandle über Tuch. Drei Dörfer wollen kaufen, keins will den Weg bezahlen. Dabei ist der Weg das Teuerste daran.','Ich sollte nur ein paar Klingen abliefern. Seit wir hier sitzen, schleicht etwas um das Lager. Ich habe rote Augen gesehen. Viele.']},
 {wer:['fv_luma','fv_jorun','fv_grau'],ware:['lagerzelt','bread','potion','mpotion'],t:['Körbe aus Roffelheim. In den Städten schauen sie erst auf meine Ohren und dann auf die Körbe. Gekauft wird trotzdem.','Ich trage einen Brief und darf nicht sagen, für wen. Nur so viel: Es geht um offene Tore.','Der Wald riecht falsch. Sonst weiß ich immer, was da draußen läuft. Heute nicht. Und das macht mir Angst.']},
 {wer:['bw_balduin','bw_richard','bw_ida'],ware:['lagerzelt','met','potion2','mpotion'],t:['Wein für den Norden. Die Fässer sind voll, noch. Ich schlafe auf ihnen, damit das so bleibt.','Ich kaufe Kräuter auf. Eichenhain hat zu viele Verletzte und zu wenig Salbe. Jedes Dorf gibt etwas, aber keins viel.','Ich bin mitgefahren, weil es hieß, die Straße sei sicher. Wer sagt so etwas? Ich nähe seit drei Nächten, damit meine Hände nicht zittern.']});
const rolle=new Map();GRUPPEN.forEach(g=>g.wer=g.wer.map(id=>G.npcById(id)));for(let i=GRUPPEN.length-1;i>=0;i--)if(GRUPPEN[i].wer.some(n=>!n))GRUPPEN.splice(i,1);
GRUPPEN.forEach((g,gi)=>g.wer.forEach((n,r)=>{rolle.set(n,[gi,r]);const v=n.vis;if(v)n.vis=()=>!!n._reise||v();}));
const reise=()=>G.P.reise||(G.P.reise={st:0,n:0}),SITZ=[[-1.35,.95],[1.5,-.35],[1.1,1.35]];
// In welchem Lager die Gruppe heute ist, sonst -1
const lagerVon=gi=>{if(!LAGER.length)return -1;const fest=!G.P.reise||G.P.reise.st<3;if(fest&&!gi)return 0;const d=Math.floor((G.P.dayT||0)/720),a=fest?1:0,n=GRUPPEN.length-a,m=LAGER.length-a;const c=((gi-a-d)%n+n)%n;return c<m?c+a:-1;};
const gebraucht=n=>{const s=G.curStep&&G.curStep();return !!s&&[s.giver,s.turnin,s.npc].includes(n.id);};
const ziel=n=>{const r=rolle.get(n);if(!r)return null;const l=lagerVon(r[0]);if(l<0||gebraucht(n))return null;const s=SITZ[r[1]];return{x:(LAGER[l][0]+.5+s[0])*T,y:(LAGER[l][1]+.5+s[1])*T,l};};
const heim=n=>{n._reise=0;n.sit=0;n.act=n.ract=null;n.loc=null;n.path=[];n.posed=0;n.x=n.hx;n.y=n.hy;n._n0=n._e=null;n._ft=0;};
const rt=G.routine;G.routine=(n,dt,dn)=>{if(!rolle.has(n))return rt(n,dt,dn);const P=G.P,z=ziel(n),fern=dn>T*45;
 if(n._reise&&(!z||z.l!==n._reise-1)&&fern)heim(n);
 if(z&&!n._reise&&fern&&(dn>1e8||Math.hypot(P.x-z.x,P.y-z.y)>T*45)){n.loc=null;n.lie=n.posed=0;n.path=[];n.act=n.ract=null;n.drin=0;n.x=z.x;n.y=z.y;n._reise=z.l+1;}
 if(!n._reise)return rt(n,dt,dn);
 const l=LAGER[n._reise-1],r=rolle.get(n)[1],d=G.dayInfo().t;n.moving=false;n.sit=r===2||d>=430||d<20?1:0;if(dn>=110||n.sit){const a=(l[0]+.5)*T-n.x,b=(l[1]+.5)*T-n.y,q=Math.hypot(a,b)||1;n.fx=a/q;n.fy=b/q;}return true;};
const alleSetzen=()=>{for(const n of rolle.keys()){if(n._reise)heim(n);if(G.P)G.routine(n,0,1e9);}};
// ---- Gespräche ----
G.SHOPS.reise={n:'Waren vom Karren',items:['lagerzelt']};const LV=()=>(G.P.level||1)>=Math.max(AB,LAGER.length?G.zoneLevel(...LAGER[0])-3:0);// in schwerer Gegend später
const schlafen=()=>{const d=G.dayInfo().t;return d>=450||d<20;};
const dr=G.npcDialog;G.npcDialog=function(n){const d=dr(n);if(!n._reise||!rolle.has(n)||gebraucht(n)||d.kurz)return d;const [gi,r]=rolle.get(n),g=GRUPPEN[gi],R=reise(),B=(l,f,c)=>({l,f,c,q:1});d.t=g.t[r];d.b=d.b||[];
 if(r===0)d.b.unshift(B('🛒 Handeln (Kaufen & Verkaufen)',()=>{const S=G.SHOPS.reise;S.items=g.ware.filter(i=>!(i==='lagerzelt'&&otto())&&G.STACK[i]&&G.STACK[i].price);if(R.st===3&&!G.countItem('taschenrune')&&!(G.P.lager&&G.P.lager.r))S.items.push('taschenrune');G.ui&&G.ui.openShop('reise','buy');},1));
 if(r===1)d.b.unshift(B('Was erzählt man sich unterwegs?',()=>G.toast(G.pick(['Überall wird gebaut, auch in den kleinen Dörfern. Wer Holz hat, ist gerade König.','Auf der Straße reist man bei Tag. Nachts gehört sie den anderen.','Fließendes Wasser halten die Kreaturen nicht aus. An einem Bach schläft man ruhiger.','Mit einem Zelt und einem kleinen Runenstein kommst du überall durch die Nacht.']),'#ffe9b0',true),1));
 if(r===2&&gi===0){
  if(R.st===0&&!LV())d.t+=' Du siehst aus, als könntest du selbst Hilfe brauchen. Komm wieder, wenn du mehr Übung hast.';
  else if(R.st===0){d.t+=` Mein Taschenrunenstein hält sie fünf Schritte weit weg, aber damit komme ich nie nach Hause. Wenn du hier in der Gegend ${KILLS} von ihnen erledigst, traue ich mich los. Dann gehört der Stein dir.`;d.b.unshift(B('Ich kümmere mich darum.',()=>{R.st=1;R.n=0;G.sfx('quest');G.toast(`📜 Angst am Lagerfeuer: Erledige ${KILLS} Kreaturen in der Nähe des Zeltlagers`,'#ffd54a',true);G.save();},1));}
  else if(R.st===1)d.t=`Ich zähle mit. ${R.n} von ${KILLS}. Bleib in der Nähe vom Lager, sonst nützt es mir nichts.`;
  else if(R.st===2){d.t='Es ist still geworden. Zum ersten Mal seit Tagen. Hier, nimm den Stein. Stell ihn auf, wo du schlafen willst, und bleib nah bei ihm. Weiter als fünf Schritte reicht er nicht.';d.b.unshift(B('Danke. Komm gut nach Hause.',()=>{if(!G.addItem(G.mkStack('taschenrune',1))){G.toast('Kein Platz im Rucksack','#ff8a80');return;}R.st=3;G.sfx('quest');G.invDirty=true;G.toast('Taschenrunenstein bekommen. Stell ihn draußen auf, er schützt fünf Schritte rundum.','#ffd54a',true);G.save();},1));}}
 if(schlafen())d.b.push(B('🔥 Am Feuer schlafen',()=>G.sleepNow(),1));return d;};
const nm=G.npcMark;G.npcMark=function(n){const r=n._reise&&rolle.get(n);if(r&&r[0]===0&&r[1]===2&&!gebraucht(n)){const s=reise().st;if(s===0&&LV())return '!';if(s===2)return '?';}return nm(n);};
const vk=G.v57Kill;G.v57Kill=m=>{vk&&vk(m);const P=G.P,R=P&&P.reise;if(!R||R.st!==1||m.room||G.room||!LAGER.length)return;const [x,y]=LAGER[0];if(Math.hypot(m.x/T-x,m.y/T-y)>45)return;R.n++;if(R.n>=KILLS){R.st=2;G.sfx('quest');G.toast('📜 Um das Zeltlager ist es ruhig geworden. Geh zurück ans Feuer.','#ffd54a',true);}else G.toast(`Kreaturen am Zeltlager: ${R.n}/${KILLS}`,'#ffe082');};
// ---- Das eigene Lager ----
const MZ={k:'zelt',x:0,y:0,r:0,felder:[],weg:true},MF={k:'feuerstelle',x:0,y:0,r:0,felder:[],weg:true},MR={x:0,y:0,n:'Dein Taschenrunenstein',r:FUNF,klein:1,mein:1};K.push(MZ,MF);let steht='';
const lager=()=>G.P&&G.P.lager||{},feuer=an=>{for(const L of [G.FEUER,G.FEUER2])if(L){const i=L.findIndex(f=>f.mein);if(i>=0)L.splice(i,1);if(an){const f=[Math.floor(MF.x),Math.floor(MF.y)];f.mein=1;L.push(f);}}};
function zeig(vds){const L=lager(),s=JSON.stringify([L.z,L.r]);if(s!==steht||vds){for(const e of [MZ,MF])if(!e.weg){for(const [a,b] of e.felder)if(!vds)G.VDS[b*W+a]=0;G.dirtyTile(Math.floor(e.x),Math.floor(e.y));}const i=G.RUNES.indexOf(MR);if(i>=0){G.RUNES.splice(i,1);if(!vds)G.VDS[MR.y*W+MR.x]=0;}steht=s;
  MZ.weg=MF.weg=!L.z;if(L.z){const [x,y]=L.z;MZ.x=x+.5;MZ.y=y+.5;MZ.felder=[[x-1,y],[x,y],[x+1,y]];MF.x=x+.5;MF.y=y+3.5;MF.felder=[[x,y+3]];for(const e of [MZ,MF]){for(const [a,b] of e.felder)G.VDS[b*W+a]=1;G.dirtyTile(Math.floor(e.x),Math.floor(e.y));}}
  if(L.r){MR.x=L.r[0];MR.y=L.r[1];G.RUNES.push(MR);G.VDS[MR.y*W+MR.x]=1;}feuer(!!L.z);if(G.kramNeu)G.kramNeu();}}
const mr=G.markRunes;G.markRunes=()=>{const i=G.RUNES.indexOf(MR);if(i>=0)G.RUNES.splice(i,1);mr();if(G.P)zeig(1);};
for(const k of ['load','newGame']){const a=G[k];G[k]=function(...x){const r=a.apply(this,x);if(k==='newGame'||r){zeig(1);alleSetzen();}return r;};}
// Wo etwas stehen darf
const ok=(x,y)=>G.decoAt(x,y)!==2&&x>3&&y>3&&x<G.WW-3&&y<G.H-3&&FREI.has(at(x,y))&&G.walkTile(x,y)&&!G.farmAt(x,y);
const innen=(x,y)=>G.townAt(x,y)||G.townIdAt&&G.townIdAt(x,y)||G.biome(x,y)==='village'||G.cV(x,y)<G.RV+2||G.inCastle(x,y);
const passt=(id,x,y)=>{const P=G.P,px=Math.floor(P.x/T),py=Math.floor(P.y/T);if(G.room||innen(x,y))return false;const F=id==='lagerzelt'?[[-1,0],[0,0],[1,0],[0,1],[0,2],[0,3]]:[[0,0]];if(!F.every(([a,b])=>ok(x+a,y+b)&&!(x+a===px&&y+b===py&&b!==1&&b!==2)))return false;
 for(const [a,b] of F)if(b!==1&&b!==2&&Math.max(Math.abs((x+a+.5)*T-P.x),Math.abs((y+b+.5)*T-P.y))<T/2+11)return false;
 return !G.BUILD.some(b=>b.door&&Math.abs(x-b.door.tx)<=3&&Math.abs(y-b.y-b.h)<=4)&&!G.WAYS.some(w=>Math.hypot(w.tx-x,w.ty-y)<4)&&!G.GATEP.some(g=>Math.hypot(g.x-x,g.y-y)<6);};
const stelle=id=>{const P=G.P,ax=P.x+P.fx*(id==='lagerzelt'?80:44),ay=P.y+P.fy*(id==='lagerzelt'?80:44),cx=Math.floor(P.x/T),cy=Math.floor(P.y/T),r=id==='lagerzelt'?5:2;let q=null,bd=1e9;for(let y=cy-r;y<=cy+r;y++)for(let x=cx-r;x<=cx+r;x++){const d=Math.hypot((x+.5)*T-ax,(y+.5)*T-ay);if(d<bd&&passt(id,x,y)){bd=d;q=[x,y];}}return q;};
const hand=()=>{const s=G.P.inv[G.P.sel];return s&&Z[s.id]?s.id:null;};
G.lagerAuf=id=>{const P=G.P,L=P.lager||(P.lager={}),f=id==='lagerzelt'?'z':'r';if(!Z[id]||P.dead||G.countItem(id)<1)return false;const nein=s=>{G.toast(s,'#ff8a80');return false;};
 if(L[f])return nein(id==='lagerzelt'?'Dein Zelt steht schon woanders. Pack es dort zuerst ein.':'Du hast schon einen Stein aufgestellt. Zwei vertragen sich nicht.');
 if(G.room||innen(Math.floor(P.x/T),Math.floor(P.y/T)))return nein('Ein Lager schlägst du draußen auf, vor den Mauern.');
 if(G.mons.some(m=>m.boss&&!m.dead&&Math.hypot(m.x-P.x,m.y-P.y)<T*26))return nein('Nicht hier. Etwas Großes ist ganz in der Nähe.');
 const s=stelle(id);if(!s)return nein('Hier ist zu wenig freier Boden. Such dir eine offene Stelle.');
 G.removeItem(id,1);L[f]=s;zeig();G.invDirty=true;G.sfx(id==='lagerzelt'?'door':'rare');G.toast(id==='lagerzelt'?'⛺ Dein Lager steht. Ab 21 Uhr kannst du darin schlafen.':'Der Stein leuchtet auf. Fünf Schritte rundum bist du sicher.','#a5d6a7',true);G.save();return true;};
const ab=f=>{const L=lager(),id=f==='z'?'lagerzelt':'taschenrune';if(!L[f])return;if(!G.addItem(G.mkStack(id,1))){G.toast('Kein Platz im Rucksack','#ff8a80');return;}L[f]=null;zeig();G.invDirty=true;G.sfx('hit');G.toast(`${Z[id].name} eingepackt`,'#ffe082');G.save();};
const sicher=()=>{const L=lager();return !!(L.z&&G.runeSafe((L.z[0]+.5)*T,(L.z[1]+.5)*T));};
// Ohne Runenstein wird man manchmal mitten in der Nacht geweckt
function schlaf(){const P=G.P;if(!schlafen()||sicher()||Math.random()<.5){G.sleepNow();return;}const d=G.dayInfo().t,z=lager().z;P.dayT+=d>=450?Math.max(20,(700-d)*.5):4;let n=0;
 for(let i=0;i<40&&n<2;i++){const a=Math.random()*6.283,x=(z[0]+.5)*T+Math.cos(a)*T*7,y=(z[1]+2)*T+Math.sin(a)*T*7;if(!G.canMove(x,y,12))continue;const m=G.mkMonster('zombie',Math.max(1,G.zoneLevel(Math.floor(x/T),Math.floor(y/T))),x,y);m.aggro=true;G.mons.push(m);n++;}
 G.sfx('horn');G.toast('Etwas schleicht um dein Zelt! Mit einem Taschenrunenstein daneben würdest du durchschlafen.','#ff8a65',true);}
const css=document.createElement('style');css.textContent='.lgF{position:fixed;inset:0;z-index:70;background:rgba(8,6,4,.6);display:flex;align-items:center;justify-content:center}.lgK{width:min(380px,92vw);background:#eadbb8;color:#2e1d0e;border:3px solid #6b4a26;border-radius:10px;padding:12px 16px;font-family:Georgia,serif;text-align:center;box-sizing:border-box}.lgK h3{margin:2px 0 6px;font-size:20px}.lgK p{margin:6px 0 10px;font-size:15px;line-height:1.4}.lgK .btn{display:block;width:100%;margin:8px 0 2px;min-height:44px;font-size:16px}';document.head.appendChild(css);
let offen=null;const zu=()=>{if(offen){offen.remove();offen=null;removeEventListener('keydown',taste,true);}},taste=e=>{e.stopImmediatePropagation();if(e.key==='Escape')zu();};
function zeltFenster(){zu();const f=offen=document.createElement('div');f.className='lgF';f.innerHTML=`<div class="lgK"><h3>Dein Lager</h3><p>${sicher()?'Der Runenstein leuchtet ruhig. Hier schläfst du sicher.':'Ohne Runenstein daneben schläfst du hier unruhig.'}</p><button class="btn" data-k="s">${schlafen()?'Schlafen':'Schlafen (ab 21 Uhr)'}</button><button class="btn" data-k="a">Zelt einpacken</button><button class="btn" data-k="x">Schließen</button></div>`;document.body.appendChild(f);G.input.x=G.input.y=0;G.attackHeld=false;addEventListener('keydown',taste,true);
 f.addEventListener('click',e=>{const b=e.target.closest('button'),k=b?b.dataset.k:e.target===f?'x':'';if(!k)return;zu();if(k==='s')schlaf();else if(k==='a')ab('z');});}
const u0=G.update;G.update=function(dt){if(offen)return;u0(dt);};
{const d=(x,y)=>Math.hypot((x+.5)*T-G.P.x,(y+.5)*T-G.P.y);
 const _t=G.extraTarget;G.extraTarget=(best,bd)=>{const r=_t(best,bd);if(G.room)return r;const h=hand();if(h){if(!r||r.k==='soil'||r.k==='fund'){const s=!lager()[h==='lagerzelt'?'z':'r']&&stelle(h);if(s)return{k:'lgauf',id:h,x:s[0],y:s[1]};}return r;}
  const L=lager(),p=r&&(G.extraPos(r)||G.targetPos(r)),dr=!p||r.k==='soil'?1e9:Math.hypot(p.x-G.P.x,p.y-G.P.y);let q=null,qd=Math.min(dr,64);for(const [f,w] of [['z',L.z],['r',L.r]])if(w){const e=d(w[0],w[1]);if(e<qd){qd=e;q={k:'lager',f,x:w[0],y:w[1]};}}return q||r;};
 const _p=G.extraPos;G.extraPos=q=>q.k==='lgauf'||q.k==='lager'?{x:(q.x+.5)*T,y:(q.y+.5)*T}:_p(q);
 const _l=G.extraLabel;G.extraLabel=q=>q.k==='lgauf'||q.k==='soil'&&hand()?[Z[q.id||hand()].ic,'Aufstellen']:q.k==='lager'?q.f==='z'?['⛺','Dein Lager']:[Z.taschenrune.ic,'Stein einpacken']:_l(q);
 const _a=G.extraAct;G.extraAct=q=>{if(q.k==='lgauf'){G.lagerAuf(q.id);return true;}if(q.k==='lager'){q.f==='z'?zeltFenster():ab('r');return true;}return _a(q);};
 const _b=G.benchUse;G.benchUse=(x,y,dry)=>{const h=hand();return h?dry?true:G.lagerAuf(h):_b(x,y,dry);};}
})();
