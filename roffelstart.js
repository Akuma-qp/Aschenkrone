// Aschenkrone – der Anfang in Roffelheim (Welt Aldmark, nur neue Spiele mit G._pickStart==='fell'). Ersetzt Saharim in der Auswahl.
// Der Held ist ein Tiermensch (look.art) und hatte Wache am Nordtor, als die Häscher kamen. Danach geht es mit der Hauptgeschichte in Eichenhain weiter.
// P.rof gibt es nur in Spielständen, die so begonnen haben. s = 0 liegt bei Nala, 1 soll zu Sirka, 2 Bewährung vor dem Wall, 3 als Bote unterwegs zu Fürst Aldric, 4 angekommen.
(()=>{'use strict';
const T=G.TILE,tier=()=>!!(G.P&&G.P.look&&G.P.look.art);
// ---- Anrede: Das Fellvolk nennt einen Tiermenschen nicht „Mensch“ (gilt für alle Texte der Figuren) ----
const TX=[['Ein Mensch, hier? Na so was.','Du schon wieder? Na so was.'],['Deine Nase ist schlecht, Mensch, aber dein Herz scheint gut.','Deine Nase ist gut, und dein Herz auch.'],['Danke, Mensch. Vielleicht','Danke. Vielleicht'],
 ['Ein Mensch, der nicht mit Ketten kommt? Das ist selten. *Sie liest den Brief und schnuppert daran.* Ich bin Sirka Rotfell, Häuptlingin des Fellvolks. Unsere Nasen riechen den Aschenfluch, deshalb meiden wir eure Städte. Doch','Du bist zurück. Und mit einem Brief des Fürsten. *Sie liest ihn und schnuppert daran.* Er meint es ernst, das riecht man. Dann sollst du auch wissen, was hier los ist: '],
 ['Hilf uns – dann steht Roffelheim an Eichenhains Seite.','Hilf uns, dann steht Roffelheim an Eichenhains Seite.'],
 ['Das Fellvolk – Menschen mit den Ohren und Schweifen von Fuchs, Katze, Hund und Wolf. Sie leben verborgen in Roffelheim, tief im Finsterwald, weit im Osten, und meiden Fremde. Nimm diesen Brief von mir und Fürst Aldric mit – wir bieten ihnen ein Bündnis an.','Du kommst aus Roffelheim, das hört man an der Art, wie du durchs Laub gehst. Fürst Aldric und ich haben deinen Leuten einen Brief geschrieben. Wir bieten ihnen ein Bündnis an. Von dir nehmen sie ihn eher als von mir. Bringst du ihn deiner Häuptlingin?'],
 ['Ich suche das Fellvolk','Ich bringe ihn nach Hause'],['Haha! Hast du das gehört, Rübe? Ein netter Mensch! Die Rübe staunt auch!','Haha! Hast du das gehört, Rübe? Die Rübe staunt auch!'],['Deine Worte und dein Geruch passen zusammen. Das ist bei Menschen selten.','Deine Worte und dein Geruch passen zusammen. Das ist selten geworden.'],
 ['Gut gesagt. Für einen Menschen sogar sehr gut.','Gut gesagt. Sogar sehr gut.'],['Du bist gar nicht gruselig! Mama hat gesagt, Menschen sind gruselig.','Du bist gar nicht gruselig! Mama hat gesagt, die vom Nordtor sind gruselig.'],['Das ist mein Mensch! Den hab ich zuerst gesehen!','Das ist mein Freund! Den hab ich zuerst gesehen!'],
 ['Drei Rehe, ein Dachs und ein Mensch mit schiefem Absatz. Das warst du.','Drei Rehe, ein Dachs und jemand mit schiefem Absatz. Das warst du.'],['Die Steine summen leise. Ihr Menschen hört das nicht, oder?','Die Steine summen leise. Hörst du das auch?'],
 ['Ein Mensch. Na gut.','Ach, du bist es.'],['Hm. Ein Mensch.','Hm. Schon wieder auf den Beinen.'],['Ein Mensch!','Die Wache vom Nordtor!'],['Früher kam keiner von euch.','Früher war es hier stiller.'],['Du bist nicht von hier, oder?','Schönes Fell hast du.'],['Du riechst nach Stadt!','Du riechst nach Verband!'],['Menschengeld geht auch.','Für dich mit einer Rübe dazu.'],['Der Mensch guckt her.','Nicht so laut, wir werden gehört.']];
G.tierTx=t=>{if(typeof t!=='string'||!tier())return t;for(const [a,b] of TX)if(t.includes(a))t=t.replace(a,b);return t;};
{const nt=G.nameText;G.nameText=(n,t)=>nt(n,G.tierTx(t));}
{const ns=G.nameStellen;G.nameStellen=t=>ns(G.tierTx(t));}
if(G.WORLD!=='aldmark'||!G.WO)return;
const st=()=>G.P&&G.P.rof,vor=()=>{const a=st();return a&&a.s<4?a:null;},m=(x,y)=>({x:x*T,y:y*T}),F=G.TOWNS.find(t=>t.id==='fell');
const LAGER=m(1009.5,652.9),NALA=m(1010.5,652.6),KREIS=230,ARTN={fox:'Fuchs',cat:'Katze',dog:'Hund',wolf:'Wolf'};
const B=(l,f,c)=>({l,f,c,q:1}),npc=id=>G.npcById(id),zu=id=>{const n=npc(id);return n?G.npcPt(n):null;};
// ---- Gegner um Roffelheim: Wer hier anfängt, trifft erst schwache, sie wachsen mit der eigenen Stufe und mit der Entfernung bis zu ihrer normalen Stärke ----
G.rofStufe=(x,y,l)=>{const P=G.P;if(!P||!P.rof||l<2)return l;const d=Math.hypot(x-F.x,y-F.y);return d>KREIS?l:Math.min(l,Math.max(P.level,Math.round(1+(d-115)/10),1));};
const WALD=['rat','boar','fox','kobold','wolf','greydwarf','thornvine','wasp','slime'];
G.rofArt=(x,y,l)=>{const P=G.P;if(!P||!P.rof||l>7||Math.hypot(x-F.x,y-F.y)>KREIS)return null;const L=WALD.filter(k=>G.MT[k]&&G.MT[k].lv[0]<=l+1);return L.length?G.pick(L):null;};
// ---- Neues Spiel ----
const ng=G.newGame;G.newGame=function(d){const r=G._pickStart==='fell'&&G._pickRealm==='aldmark',k=G.keinAnfang;if(r)G.keinAnfang=1;try{ng(d);}finally{G.keinAnfang=k;}if(!r)return;const P=G.P;P.rof={s:0,t:0};if(P.rep)P.rep.aldmark=20;G.room=null;P.ways={fell:1};P.gold=0;P.inv.fill(null);P.x=LAGER.x;P.y=LAGER.y;P.fx=0;P.fy=1;P.dayT=40;G.S=G.calc();P.hp=Math.round(G.S.maxhp*.6);G.camYaw=1.15;G.camPitch=-.55;offen=0;warte=0;frage=0;halt=null;};
// ---- Nala kniet neben dir, bis du aufstehst ----
let offen=0,warte=0,frage=0,halt=null;
const stelle=()=>{const n=npc('nala');if(!n)return;if(n.loc)n.loc=null;n.lie=n.posed=0;n.x=NALA.x;n.y=NALA.y;n.fx=-1;n.fy=.25;n.sit=1;n.path=[];n.moving=false;n.act=n.ract=null;halt=n;};
const frei=()=>{if(!halt)return;halt.sit=0;halt.path=[];halt._ft=0;halt=null;};
const rt=G.routine;G.routine=(n,dt,dn)=>halt===n?true:rt(n,dt,dn);
const auf=()=>{const a=st();if(!a||a.s)return;a.s=1;a.t=0;offen=0;frei();G.toast('Der Boden hält still. Meistens.','#ffe9b0',true);G.save();};
const beiNala=()=>{const C=(l,f,c)=>({l,f,c});
 if(frage===1)return{t:'Du hattest Wache am Nordtor. Die Häscher waren schon fast am Wall, mit Netzen und Ketten. Du hast gerufen, und dann hat dich einer am Kopf erwischt. Mehr weiß ich auch nicht.',b:[C('Haben sie jemanden mitgenommen?',()=>{frage=2;}),C('Wo bin ich hier?',()=>{frage=3;})]};
 if(frage===2)return{t:'Nein. Die Jungen waren wach, bevor das Tor aufging, und alle sind unter die Wurzeln gekrochen. Weil du gerufen hast. Merk dir das, wenn dir nachher der Kopf wehtut.',b:[C('Und jetzt?',()=>{frage=4;}),C('Wo bin ich hier?',()=>{frage=3;})]};
 if(frage===3)return{t:'Vor dem Kräuterbau. Drinnen ist jedes Bett belegt, und ich wollte dich nicht durch den halben Ort tragen. Eigentlich webe ich. Aber nähen ist nähen.',b:[C('Und jetzt?',()=>{frage=4;})]};
 if(frage===4)return{t:'Jetzt stehst du langsam auf. Sirka will dich sehen, sobald du gerade gehen kannst. Sie ist oben an der Rotfellhalle, im Nordosten. Und kratz nicht am Verband.',b:[C('Danke, Nala.',auf,1)]};
 return{t:'Nicht so schnell. Bleib liegen, bis der Boden stillhält. Deine Ohren sind beide noch dran, das habe ich als Erstes nachgesehen.',b:[C('Was ist passiert?',()=>{frage=1;}),C('Wo bin ich hier?',()=>{frage=3;})]};};
// ---- Gespräche ----
const dr=G.npcDialog;
G.npcDialog=function(n){const a=vor(),P=G.P;if(!a)return dr(n);
 if(n.id==='nala'&&a.s===0){const d=beiNala();d.kurz=1;return d;}
 if(n.id==='nala'&&a.s===1)return{t:'Du stehst ja schon wieder. Dann geh zu Sirka, sie wartet an der Rotfellhalle. Und lass den Verband in Ruhe.',b:[],kurz:1};
 if(n.id==='sirka'){
  if(a.s<2)return{t:`Da ist ja die Wache vom Nordtor. Alle Jungen sind noch hier, das ist deine Arbeit. Ich würde dir gern eine Woche Ruhe geben, aber seit der Nacht stimmt draußen etwas nicht. Die Tiere am Wall haben rote Augen und gehen auf jeden los. Hier drin halten die Runensteine das ab. Nimm diese Klinge und sieh nach, wie schlimm es ist. ${G.qd('prove')} von ihnen, dann wissen wir mehr. Bleib nah am Wall, tiefer im Wald wird es schnell gefährlich.`,b:[B('Ich gehe hinaus',()=>{a.s=2;a.t=0;P.main=2;P.mN=0;P.gold+=15;const sw=G.genItem('weapon',1,0,{kind:'sword',name:'Alte Wachklinge'});sw.dmg=4;G.give(sw);G.give(G.mkStack('bread',2));G.sfx('quest');G.toast('📜 Hauptquest: Vor dem Wall','#ffd54a',true);G.save();},1)]};
  if(a.s===2&&P.mN<G.qd('prove'))return{t:`${P.mN} von ${G.qd('prove')} bisher. Geh zum Nordtor oder zum Westtor hinaus und bleib in der Nähe des Walls. Wenn es zu viel wird, lauf zurück. Das ist keine Schande.`,b:[]};
  if(a.s===2)return{t:'Rote Augen, und das Fell riecht nach kalter Asche. Dann ist es wahr. Vor drei Nächten war der Himmel im Westen hell, und der Wind hat verbranntes Korn bis zu uns getragen. Wir halten uns von den Städten der Menschen fern. Aber das hier macht vor keinem Wall halt. Jemand muss nach Eichenhain gehen und Fürst Aldric sagen, dass wir dasselbe sehen wie er. Ich möchte, dass du das bist.',b:[B('Ich gehe nach Eichenhain',()=>{a.s=3;a.t=0;P.ways.city=1;P.ways.fell=1;G.gainXP(60);const w=G.genItem('weapon',Math.max(2,P.level+1),1,{kind:'sword'});G.give(w);G.give(G.mkStack('potion',2));G.sfx('quest');G.toast('📜 Hauptquest: Ein Bote aus dem Wald','#ffd54a',true);G.toast('✨ Der Wegschrein am Markt bringt dich nach Eichenhain','#b388ff',true);G.save();},1)]};
  return{t:'Der Wegschrein am Markt bringt dich nach Eichenhain. Zu Fuß sind es mehrere Tage, und der Wald ist gerade kein guter Ort zum Schlafen. Frag nach Fürst Aldric, er wohnt in der Burg auf dem Hügel.',b:[]};}
 if(n.id==='aldric'){if(a.s<3)return{t:'Ich empfange heute niemanden. Wer hat dich überhaupt hereingelassen?',b:[]};
  const art=ARTN[P.look&&P.look.art];
  return{t:`${art?'Die Wache hat mir etwas von '+(art==='Katze'?'Katzenohren':art==='Hund'?'Hundeohren':art==='Wolf'?'Wolfsohren':'Fuchsohren')+' erzählt, und ich habe sie ausgelacht. Setz dich. ':''}Rote Augen, auch bei euch im Wald? Dann ist es nicht nur unser Land. Ignarok war hier, vor drei Nächten. Die Speicher sind verbrannt, und er hat meine Tochter mitgenommen. Ich habe zu viel Mauer und zu wenig Leute. Wenn du bleibst und hilfst, schreibe ich deiner Häuptlingin selbst. Unten am Markt steht ein kleines Haus leer, das kannst du haben.`,b:[B('Ich bleibe',()=>{a.s=4;P.main=3;P.ms=0;P.macc=false;P.mflag=0;G.gainXP(150);if(P.rep)P.rep.aldmark=Math.max(P.rep.aldmark||0,40);G.give(G.genItem('chest',Math.max(2,P.level),1,{set:'ritter'}));G.sfx('quest');G.toast('🏠 Du hast jetzt ein Haus in Eichenhain','#ffd54a',true);G.save();},1)]};}
 if(n.id==='mara')return{t:'Der Verband ist gut gemacht, da muss ich nichts ändern. Wer hat den genäht?',b:[B('Eine Weberin',()=>{},1)]};
 return dr(n);};
// ---- Ziel, Zeichen über den Köpfen, Kapitel ----
const ob=G.objective;G.objective=function(){const a=vor(),P=G.P;if(!a)return ob();if(a.s===0)return{t:'Komm zu dir',to:null};if(a.s===1)return{t:'Sprich mit Häuptlingin Sirka an der Rotfellhalle',to:zu('sirka')};
 if(a.s===2)return P.mN>=G.qd('prove')?{t:'Kehre zu Häuptlingin Sirka zurück',to:zu('sirka')}:{t:`Besiege Kreaturen vor dem Wurzelwall: ${P.mN}/${G.qd('prove')}`,to:null};
 const w=G.WAYS.find(w=>w.id==='fell'),d=Math.hypot(P.x/T-F.x,P.y/T-F.y);return d<125?{t:'Reise mit dem Wegschrein am Markt nach Eichenhain',to:m(w.tx+.5,w.ty+.5)}:{t:'Sprich mit Fürst Aldric in der Burg Eichenhain',to:zu('aldric')};};
const ruft=n=>{const a=vor();return !a?'':n.id==='sirka'?(a.s===1?'!':a.s===2&&G.P.mN>=G.qd('prove')?'?':''):n.id==='aldric'&&a.s===3?'?':'';};
const nm=G.npcMark;G.npcMark=function(n){const a=vor();if(!a)return nm(n);const r=ruft(n);if(r)return r;return n.id==='mara'||n.id==='aldric'||n.id==='sirka'||a.s<2?'':nm(n);};
const wb=G.weckbar;G.weckbar=n=>vor()?!!n.lie&&!n.dead&&!(n.ko>0)&&!!ruft(n):wb(n);
const ch=G.chapter;G.chapter=()=>{const a=vor();return a?'Kapitel 1: Asche über dem Finsterwald · '+['Erwachen','Die Häuptlingin','Vor dem Wall','Ein Bote aus dem Wald'][a.s]:ch();};
const sc=G.storyContext;G.storyContext=function(){const P=G.P,s=sc();return P.rof?s+` Abweichend davon: Der Spieler ist kein gefallener Ritter, sondern ein Tiermensch aus Roffelheim (${ARTN[P.look&&P.look.art]||'Fuchs'}, menschliches Gesicht, Tierohren, Schweif) und war Wache am Nordtor. Weberin Nala hat ihn versorgt, nicht Mara.`:s;};
// ---- Am Anfang liegend, Aufwachen nach einer Niederlage in der Nähe ----
const al=G.anfLook;G.anfLook=o=>{al&&al(o);const a=st();if(a&&a.s===0){o.pose='lie';o.flach=1;o.moving=false;}};
const li=G.anfLiegt;G.anfLiegt=()=>{const a=st();return !!(a&&a.s===0)||!!(li&&li());};
const rs=G.respawn;G.respawn=()=>{const P=G.P,d=Math.hypot(P.x/T-F.x,P.y/T-F.y),nah=vor()&&(G.P.rof.s<3||d<KREIS);rs();if(nah){P.x=LAGER.x;P.y=LAGER.y+T;}};
const zimmer=G.RENT&&G.RENT.inn_fell;
const u0=G.update;G.update=function(dt){const a=st();if(G.RENT)G.RENT.inn_fell=vor()?15:zimmer;if(!a||a.s){if(halt)frei();return u0(dt);}const P=G.P;
 if(!P.dead){P.x=LAGER.x;P.y=LAGER.y;P.fx=0;P.fy=1;G.input.x=G.input.y=0;}u0(dt);if(!halt)stelle();
 if(G.ui&&G.ui.dlgNpc===halt)offen=1;else if(offen)auf();else if((warte+=dt)>1.6){warte=0;frage=0;G.ui&&G.ui.openDialog&&G.ui.openDialog(halt);}};
const ld=G.load;G.load=function(){frei();offen=0;return ld.apply(this,arguments);};
})();
