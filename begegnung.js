'use strict';
// Aschenkrone – erste Begegnung: Beim ersten Gespräch kennt dich niemand. Die Figur fragt, wer du bist, du antwortest, danach kommen die normalen Sätze.
// Nur in neuen Spielen: P.kn merkt sich je Figur, ob ihr euch vorgestellt habt. Alte Spielstände haben kein P.kn und bleiben, wie sie waren.
// ICH: eigene Texte je Figur, [Frage, Antwort auf die Vorstellung]. Alle anderen bekommen einen Satz passend zu ihrer Art (ART).
(()=>{
const G=window.G,rof=()=>!!(G.P&&G.P.rof);
// Diese Figuren stellen sich in der Geschichte selbst vor oder haben dich gefunden
const OHNE=new Set(['mara','nala','aldric','elara','sirka','svanhild','samira','ragna','aldwin']);
const ICH=G.MOR?{
otto:['Halt. Wer bist du? Und warum hast du einen roten Streifen am Hals?','Vom Galgen? Dann bist du das. Ich habe nichts gesehen. Ich sehe hier nie etwas.'],
konrad:['Stehen bleiben. Dein Gesicht gehört nicht hierher.','Ich merke mir Gesichter. Deins ab jetzt auch.'],
hilda:['Kunde oder Gaffer? Für Gaffer ist es hier zu heiß.','Gut. Dann weiß ich, wem die Klinge gehört, wenn man sie irgendwo findet.'],
bernd:['Dich habe ich hier noch nie gesehen. Hast du Hunger? Du siehst danach aus.','Dann willkommen in Schwarzwall. Das Brot ist dunkel, aber es macht satt.'],
greta:['Ein neues Gesicht. Kaufst du, verkaufst du, oder fragst du zu viel?','Mehr muss ich nicht wissen. Weniger wäre auch gegangen.'],
lukas:['Warte, sag nichts. Nein, ich komme nicht drauf. Wer bist du?','Jemand, der vom Galgen gestiegen ist. Daraus wird ein Lied, ob du willst oder nicht.'],
anselm:['Die Raben waren heute unruhig. Bist du der Grund?','Dann haben sie dich wieder hergegeben. Das tun sie selten.'],
mia:['Ich kenne dich nicht. Ich rede nicht mit Leuten, die ich nicht kenne.','Gut. Jetzt kenne ich dich. Ein bisschen.'],
jorg:['Suchst du jemanden? Hierher kommt sonst keiner zum Spaß.','Na dann. Tritt mir nicht auf die Setzlinge.'],
hedwig:['Komm näher ans Licht, Kind. Nein, dich kenne ich nicht.','Edda hat mir von einem erzählt, dem das Seil nicht gereicht hat. Jetzt habe ich ein Gesicht dazu.']
}:{
otto:['Halt. Dich kenne ich nicht. Wer bist du, und was willst du hier?','Gut. Ich musste das fragen, es steht so in der Dienstanweisung.'],
konrad:['Moment. Wer hat dich hier hereingelassen?','Hm. Otto also. Der lässt auch Katzen rein. Benimm dich, dann haben wir keinen Ärger.'],
gunnar:['Du stehst mir im Licht. Wer bist du?','Hab ich noch nie gehört. Muss nichts heißen, ich höre schlecht zu.'],
hilda:['He, Abstand von der Esse! Wer bist du überhaupt? Bist du neu?','Ha, na dann! Ich bin Hilda. Wenn etwas glüht, nicht anfassen. Mehr Regeln gibt es hier nicht.'],
bernd:['Nanu, ein neues Gesicht! Bist du neu in der Stadt?','Mara hat so etwas erzählt, als sie ihr Brot geholt hat! Ich bin Bernd. Merk es dir mit Brot, das fängt genauso an.'],
greta:['Hm. Dich habe ich noch nicht auf der Liste. Wer bist du?','Neue Leute, neue Münzen. Ich bin Greta. Anfassen ist umsonst, mitnehmen nicht.'],
lukas:['Halt, nicht weitergehen! Ich kenne jedes Gesicht in der Stadt, und deins fehlt mir. Wer bist du?','Daraus lässt sich etwas machen. Es reimt sich noch nicht, aber das wird.'],
anselm:['Friede sei mit dir. Ich glaube, wir sind uns noch nicht begegnet?','Dann sei willkommen. Ich frage selten nach dem Woher. Das Wohin ist meistens schwerer.'],
mia:['Wer bist denn du? Bist du neu? Kannst du kämpfen?','Cool! Ich bin Mia. Ich bin acht, aber fast neun.'],
jorg:['Suchst du was? Wenn du Arbeit willst: Ich kann gerade keinen bezahlen.','Ach so. Jorg. Bauer. Also, im Moment eher jemand mit verbranntem Acker.'],
hedwig:['Komm mal näher, meine Augen sind nicht mehr die besten. Nein. Nein, dich kenne ich wirklich nicht.','Ach, von dir hat Mara erzählt! Du bist ja viel zu dünn. Ich bin die Hedwig, alle sagen Oma.'],
holger:['Ja bitte? Wir kennen uns nicht, oder?','Holger. Schreiner. Wenn etwas wackelt, war es schon so.'],
wirt:['Na, wen haben wir denn da? Dich habe ich hier noch nie sitzen sehen.','Dann fängst du heute damit an. Bodo, mein Name. Die Bank hinten wackelt, nimm die vordere.'],
linde:['Oh! Ich habe dich gar nicht kommen hören. Kennen wir uns?','Jetzt schon. Ich bin Linde. Bitte auf den Wegen bleiben, die Beete hatten es schwer genug.'],
isolde:['Du stehst in keinem meiner Bücher. Wer bist du?','Dann schreibe ich dich unter „Sonstiges“. Dort stehen die interessanten Leute.'],
edwin:['Vorsicht, die Tinte ist noch feucht! Und wer bist du?','Von außerhalb? Dann hast du Wege gesehen, die auf meinen Karten fehlen. Wir müssen uns unterhalten.'],
matthes:['Langsam, du machst mir die Pferde scheu. Die kennen dich nicht. Ich auch nicht.','Matthes. Lass sie erst an deiner Hand riechen, dann geht der Rest von allein.'],
baldur:['Wenn du wegen des Dachs kommst: Ich bin dran. Moment, wer bist du?','Also kein Dach. Gut. Baldur, ich baue hier so ziemlich alles.'],
wenda:['Nicht niesen! So. Wer bist du?','Wenda. Ich mische Tränke. Wenn es blubbert, geh einen Schritt zurück.'],
sven:['Oh, Kundschaft! Oder verlaufen? Dich kenne ich nicht.','Beides ist gut fürs Geschäft. Sven, mein Name.'],
ruko:['Hm. Dich kenne ich nicht.','Hm. Na gut. Ruko.'],
mauz:['Dich habe ich hier noch nie gerochen! Wer bist du?','Mauz! Ich verkaufe alles, was nicht wegläuft.'],
tiko:['Wer bist du? Wohnst du jetzt hier? Kannst du klettern?','Ich bin Tiko! Ich kann am höchsten klettern von allen!'],
wache_fell:['Stehen bleiben. *Er schnuppert.* Diesen Geruch kenne ich nicht.','Gut. Jetzt kenne ich ihn. Den vergesse ich nicht mehr.']
};
// Wer in Roffelheim begonnen hat, den hat nicht Mara gefunden
const WALD={bernd:['Nanu, ein neues Gesicht! Bist du neu in der Stadt?','Mit solchen Ohren bist du mir jedenfalls die erste Kundschaft! Ich bin Bernd. Merk es dir mit Brot, das fängt genauso an.'],hedwig:['Komm mal näher, meine Augen sind nicht mehr die besten. Nein. Nein, dich kenne ich wirklich nicht.','Von so weit her, und dann so dünn angezogen. Ich bin die Hedwig, alle sagen Oma.']};
const ART={kind:[['Wer bist du denn? Ich hab dich noch nie gesehen!','Cool! Ich sag das gleich den anderen!'],['Bist du neu? Du siehst neu aus.','Ich wusste es! Ich erkenne Neue sofort.'],['Mama sagt, ich soll nicht mit Fremden reden. Bist du fremd?','Dann bist du jetzt nicht mehr fremd. Glaube ich.']],
 heil:[['Dich habe ich noch nie behandelt. Wer bist du?','Gut. Hoffentlich lernen wir uns nicht von der anderen Seite kennen.'],['Neu hier? Zeig mal die Hände. Schon gut, alte Gewohnheit.','Dann willkommen. Wenn etwas weh tut, komm früher, nicht später.']],
 wache:[['Halt. Dich kenne ich nicht. Wer bist du?','In Ordnung. Mach keinen Ärger, dann mache ich auch keinen.'],['Ein neues Gesicht. Name, woher, wohin?','Das reicht mir. Weitergehen darfst du.']],
 wirt:[['Dich habe ich hier noch nie gesehen. Neu in der Gegend?','Hauptsache, du hast Durst. Setz dich, wohin du willst.'],['Neue Gäste erkenne ich an den Schuhen. Wer bist du?','Dann fühl dich wie zu Hause. Aber wisch dir die Füße ab.']],
 volk:[['Kennen wir uns? Nein, oder?','Dann jetzt. {ich} Man sieht sich bestimmt noch.'],['Hm? Wer bist du denn? Bist du neu hier?','Ach so. {ich} Neue Leute sind selten geworden.'],['Redest du mit mir? Ich habe dich hier noch nie gesehen.','Na dann, willkommen. {ich}'],['Suchst du jemanden? Du siehst aus, als wärst du nicht von hier.','Dachte ich mir. {ich} Frag ruhig, wenn du etwas wissen willst.'],['Oh. Ein Gesicht, das ich nicht kenne. Das passiert mir selten.','Gut zu wissen. {ich}']],
 fell:[['*Die Ohren zucken.* Dich habe ich hier noch nie gerochen. Wer bist du?','Gut. {ich} Den Geruch merke ich mir.'],['Nala hat erzählt, dass jemand am Bach lag. Bist du das?','Dann hast du uns alle geweckt. Zum Glück. {ich}'],['Bist du neu? Du läufst, als würdest du den Weg suchen.','Nach einer Woche findest du ihn im Schlaf. {ich}']],
 schwarz:[['Was starrst du so? Kennen wir uns?','Dann belassen wir es dabei. {ich}'],['Ein neues Gesicht. Die meisten wollen hier weg, nicht her.','Jeder hat seine Gründe. {ich}'],['Leise. Wer bist du?','Gut. {ich} Und geh nachts nicht ans Wasser.']]};
const HEIL=new Set(['brann','eira','wenda','wendla','yasmin','agnes','moorhexe','kraut']);
const streu=s=>{let h=7;for(let i=0;i<s.length;i++)h=(h*31+s.charCodeAt(i))>>>0;return h;};
const text=n=>{if(ICH[n.id]&&(!n.town||n.town==='fell'))return rof()&&WALD[n.id]||ICH[n.id];
 const a=n.child?'kind':G.isGuard(n)?'wache':HEIL.has(n.id)?'heil':/^inn_|^wirt$/.test(n.id)?'wirt':n.town==='fell'&&rof()?'fell':G.MOR&&!n.town?'schwarz':'volk',L=ART[a],[f,t]=L[streu(n.id)%L.length];
 return[f,t.replace('{ich}',`Ich bin ${n.short||n.name}.`).replace(/\s+/g,' ')];};
// ---- Was du über dich sagst ----
const daheim=n=>n.town==='fell';
const woher=n=>{if(G.MOR)return 'Man hat mich am Galgen vergessen. Zum Glück.';if(rof())return daheim(n)?'Ich war auf der Durchreise, als die Häscher kamen.':'Ich komme aus dem Wald im Osten, über Roffelheim.';return 'Ich war auf der Durchreise, als das Feuer kam.';};
let da=null;// gerade laufende Vorstellung: {id, t: Antwort}
const fertig=(n,r)=>{const P=G.P;P.kn[n.id]=1;if(r==='name'){(P.nk||(P.nk={}))[n.id]=2;}da={n,t:(r==='stumm'?(n.child?'Du bist ja komisch. ':'Wie du meinst. '):'')+text(n)[1]};};
const noetig=n=>{const P=G.P;if(!P||!P.kn||P.kn[n.id]||OHNE.has(n.id)||n.ko>0||n.dead)return false;if(G.isGuard(n)&&P.bounty>0)return false;return true;};
const dr=G.npcDialog;
G.npcDialog=function(n){const P=G.P;
 if(da&&(da.n!==n||G.ui&&G.ui.dlgNpc!==n))da=null;
 if(noetig(n)){const ob=P.home&&P.home.zelt===0&&n.id==='otto'&&G.npcMark(n)==='!';// Otto fragt am Südtor selbst, wer du bist (zuhause.js)
  if(ob){P.kn.otto=1;return dr(n);}
  (P.met||(P.met={}))[n.id]=1;const name=G.heldName?G.heldName():'',B=(l,r)=>({l,f:()=>fertig(n,r),q:1});
  return{t:text(n)[0],b:[...(name?[B(`Ich bin ${name}.`,'name')]:[]),B(woher(n),'woher'),B('Nur jemand, der vorbeikommt.','stumm')],kurz:1};}
 if(da){const t=da.t,wichtig=/[!?]/.test(G.npcMark(n)||'');
  // Hat die Figur etwas Wichtiges zu sagen, kommt das als Nächstes, sonst stehen gleich ihre normalen Antworten da
  if(wichtig)return{t,b:[{l:'Was gibt es?',f:()=>{da=null;},q:1}],kurz:1};
  const d=dr(n);d.t=t;return d;}
 return dr(n);};
const ng=G.newGame;G.newGame=function(){da=null;ng.apply(this,arguments);if(G.P)G.P.kn={};};
const ld=G.load;G.load=function(){da=null;return ld.apply(this,arguments);};
})();
