// Aschenkrone – der neue Anfang in Eichenhain (nur Aldmark, nur neue Spiele): Aufwachen am Fluss, erste Kleidung, ein Ast, der Weg zur Stadt
// P.anf gibt es nur in Spielständen, die so begonnen haben. s = 0 liegt am Ufer, 1 unterwegs, 2 in der Stadt angekommen.
// ast, kleid, turm = erledigt; t = Zeit seit dem letzten Fund (danach hilft der Kompass). Alte Spielstände haben kein P.anf und laufen wie bisher.
// Vogelscheuche, Acker und der verbrannte Speicher stehen als eigene Arten in G.KRAM. Gezeichnet wird in r3d.js (kramGeo, stadtLeben) und r2d.js (kram2).
(()=>{'use strict';
if(G.WORLD!=='aldmark')return;
const T=G.TILE,X=G.VCX,Y=G.VCY,W=G.W,an=()=>G.P&&G.P.anf,neu=()=>{const a=an();return a&&a.s<2?a:null;},m=(x,y)=>({x:(X+x+.5)*T,y:(Y+y+.5)*T});
const ORT={ufer:[7,161.6],mara:[8.1,161.2],ast:[5.6,163.3],turm:[-9,132.5],scheuche:[10.5,128.5],tor:[0,97]};G.ANFORT=ORT;
// Am Ufer eine kleine sandige Lichtung, damit beim Aufwachen weder Baum noch Schilf im Weg ist (die Bäume wachsen in jedem Spiel anders)
let licht=null;const lichten=()=>{const P=G.P;if(licht===P)return;licht=P;const t=G.T;for(let y=157;y<=165;y++)for(let x=3;x<=11;x++){const d=Math.hypot(x-7,(y-161.6)*(y>161?.75:1)),i=(Y+y)*W+X+x,q=G.map[i];if(q===t.WATER||q===t.COBBLE||q===t.BRIDGE||q===t.PATH)continue;const n=d<1.9?t.SAND:d<4.3&&(q===t.TREE||q===t.DEAD||q===t.ROCK||q===t.STUMP)?t.GRASS:q;if(n!==q){G.map[i]=n;G.dirtyTile(X+x,Y+y);}}};
// ---- Was hier steht ----
const feld=(x,y,w,h,aus)=>{const f=[];for(let b=0;b<h;b++)for(let a=0;a<w;a++)if(!aus||!aus(a,b))f.push([X+x+a,Y+y+b]);return f;};
const S=(k,x,y,felder,mehr)=>{const e=Object.assign({k,x:X+x,y:Y+y,r:0,felder},mehr);G.KRAM.push(e);return e;};
// Der Speicher: Mauerreste rundum, vorn und rechts kommt man hinein
S('brand',-9,132.5,feld(-12,131,7,4,(a,b)=>a>0&&a<6&&b>0&&b<3||b===3&&a>1&&a<5||a===6&&b===2),{w:7,h:4});
S('acker',10.5,128.9,[],{w:9,h:4.4});
const puppe=S('scheuche',10.5,128.5,[[X+10,Y+128]]),stock=S('ast',5.6,163.3,[],{});
S('karren',4.5,142.6,feld(3,142,3,2),{last:1,schief:1});S('saecke',2.6,144.4,[[X+2,Y+144]],{});
const mr=G.markRunes;G.markRunes=()=>{mr();stock.weg=!(neu()&&!an().ast);};G.markRunes();
const zeig=(nur)=>{const a=an(),n=!!(a&&!a.kleid&&a.s<2),w=!(neu()&&!a.ast);if(puppe.zieh!==n){puppe.zieh=n;G.dirtyTile(Math.floor(puppe.x),Math.floor(puppe.y));}if(stock.weg!==w){stock.weg=w;G.dirtyTile(Math.floor(stock.x),Math.floor(stock.y));}};
// ---- Neues Spiel ----
const ng=G.newGame;G.newGame=function(d){ng(d);const P=G.P;if(P.realm!=='aldmark'||G.keinAnfang)return;P.anf={s:0,t:0};G.room=null;P.inv.fill(null);P.eq.chest=null;P.gold=0;const p=m(...ORT.ufer);P.x=p.x;P.y=p.y;P.fx=0;P.fy=1;P.dayT=25;G.S=G.calc();P.hp=Math.round(G.S.maxhp*.6);G.camYaw=1.15;G.camPitch=-.55;mara=null;lichten();zeig();const M=G.R3D&&G.R3D.MD;if(M&&M.want)for(const g of['m','f'])M.want('haut_'+g);};
// ---- Mara am Fluss: kniet neben dir, geht danach flussabwärts zu anderen Verletzten und lebt dann ihren normalen Tag ----
let mara=null,offen=0,warte=0;
const stelle=()=>{const n=G.npcById('mara'),p=m(...ORT.mara);if(!n)return;if(n.loc)n.loc=null;n.lie=n.posed=0;n.x=p.x;n.y=p.y;n.fx=-1;n.fy=.35;n.sit=1;n.path=[];n.moving=false;n.act=n.ract=null;mara={n,geht:0};};
const frei=n=>{n.sit=0;n.moving=false;n.path=[];n.x=n.hx;n.y=n.hy;n._ft=0;mara=null;};
const rt=G.routine;G.routine=(n,dt,dn)=>mara&&mara.n===n?true:rt(n,dt,dn);
function maraWeg(dt){const n=mara.n,P=G.P,d=Math.hypot(n.x-P.x,n.y-P.y);if(!mara.geht)return;if(!mara.pfad){for(const [x,y] of [[30,162],[27,161],[24,161],[20,161],[17,162]]){const q=G.ablauf.npcPath(n,X+x,Y+y);if(q&&q.length){mara.pfad=q;break;}}if(!mara.pfad)mara.pfad=[];}
 mara.geht+=dt;const z=mara.pfad[0];if(!z){n.moving=false;if(d>T*13||mara.geht>40)frei(n);return;}const gx=(z[0]+.5)*T,gy=(z[1]+.5)*T,dx=gx-n.x,dy=gy-n.y,l=Math.hypot(dx,dy),s=78*dt;if(l<=s){n.x=gx;n.y=gy;mara.pfad.shift();}else{n.x+=dx/l*s;n.y+=dy/l*s;n.fx=dx/l;n.fy=dy/l;}n.moving=true;n.anim=(n.anim||0)+dt*1.5;if(d>T*22)frei(n);}
const auf=()=>{const a=an();if(!a||a.s)return;a.s=1;a.t=0;offen=0;const n=G.npcById('mara');if(mara){n.sit=0;mara.geht=.01;}G.toast('Du kommst auf die Beine. Alles tut weh, aber alles ist noch dran.','#ffe9b0',true);G.save();};
let frage=0;
const amFluss=()=>{const B=(l,f,c)=>({l,f,c});
 if(frage===1)return{t:'Ein Stück flussabwärts von Eichenhain. Den Speichern nach, würde ich sagen. Du bist nicht von hier, oder? Ich kenne die meisten Gesichter in der Gegend, deins nicht.',b:[B('Was ist mit der Stadt?',()=>{frage=2;}),B('Was ist mit meinen Kleidern?',()=>{frage=3;})]};
 if(frage===2)return{t:'Ein Drache. Er hat die Speicher verbrannt, und es hat viele erwischt, die auf den Feldern waren. Vorhin kam mir ein Junge entgegen, schwarz vor Ruß. Er sagt, jemand sei zu ihm ins Feuer gelaufen und habe ihn durch die Wand geschoben. Den Namen wusste er nicht. Ich glaube, das warst du.',b:[B('Und jetzt?',()=>{frage=4;}),B('Was ist mit meinen Kleidern?',()=>{frage=3;})]};
 if(frage===3)return{t:'Verbrannt. Was noch übrig war, musste ich aufschneiden. Sei froh, dass es nur der Stoff war.',b:[B('Und jetzt?',()=>{frage=4;})]};
 if(frage===4)return{t:'Jetzt stehst du auf, und ich muss weiter. Weiter unten liegen noch mehr. Siehst du den Rauch über den Feldern? Halte darauf zu, dahinter führt die Straße nach Eichenhain. Dort kennt dich keiner, also sag, dass Mara dich schickt. Nimm dir einen Ast mit. Die Tiere sind seit der Nacht nicht mehr, wie sie waren.',b:[B('Danke, Mara.',auf,1)]};
 return{t:'Langsam. Bleib noch einen Moment liegen. Du hast viel Wasser geschluckt, und dein Arm ist verbrannt. Ich habe ihn verbunden. Ich bin Mara.',b:[B('Wo bin ich?',()=>{frage=1;}),B('Was ist passiert?',()=>{frage=2;})]};};
const dr=G.npcDialog;
G.npcDialog=function(n){const a=an(),P=G.P,B=(l,f,c)=>({l,f,c,q:1});if(!a||P.main>1)return dr(n);
 if(n.id==='mara'){if(a.s===0){(P.met||(P.met={})).mara=1;const d=amFluss();d.b.forEach(b=>{b.q=0;});d.kurz=1;return d;}
  if(a.s===1)return{t:'Ich komme zurecht. Geh du in die Stadt, wir sehen uns dort.',b:[],kurz:1};
  if(P.main===0){if(a.m===1)return{t:'Und da ist noch etwas. Prinzessin Elara ist seit der Nacht verschwunden. Der Drache hat sie mitgenommen, sagen die Wachen. Fürst Aldric sucht jeden, der laufen und zuschlagen kann. Geh zu ihm hinauf auf die Burg. Nimm das hier mit, es hat jemandem gehört, der es nicht mehr braucht.',b:[B('Ich gehe zur Burg',()=>{P.main=1;a.m=2;P.gold+=15;const sw=G.genItem('weapon',1,0,{kind:'sword',name:'Rostiges Schwert'});sw.dmg=4;G.give(sw);G.give(G.mkStack('bread',2));G.give(G.mkStack('potion',2));G.give(G.mkStack('seed',3));if(!a.kleid){a.kleid=1;hemd();}G.toast('📜 Hauptquest: Audienz beim Fürsten','#ffd54a',true);},1)]};
   return{t:(a.kleid?'Da bist du ja. Und du hast sogar etwas zum Anziehen gefunden.':'Da bist du ja. Und genau so bist du durch das Tor gelaufen? Warte, ich habe noch ein Hemd hier.')+' Setz dich, ich sehe nach dem Verband. Die Speicher sind weg, das Korn für den ganzen Winter. Und draußen ist etwas über die Tiere gekommen. Sie haben rote Augen und gehen auf jeden los. Hier drin halten die Runensteine das ab, und fließendes Wasser hilft auch. Warum das so ist, kann dir keiner sagen.',b:[B('Was kann ich tun?',()=>{a.m=1;})]};}}
 if(n.id==='aldric'){if(P.main===0)return{t:'Du kannst dich ja kaum auf den Beinen halten. Geh erst zu Heilerin Mara und lass dich ansehen. Danach reden wir.',b:[]};
  return{t:`Mara schickt dich, also weißt du es schon. Ignarok war hier, und meine Tochter ist fort. Dich habe ich hier noch nie gesehen, und Mara sagt, du bist für einen fremden Jungen ins Feuer gelaufen. Ich habe zu viel Mauer und zu wenig Leute. Ich brauche jemanden, der hinausgeht. Bevor ich dir ihr Leben anvertraue, zeig mir, dass du draußen zurechtkommst: Erschlage ${G.qd('prove')} Kreaturen vor unseren Mauern.`,b:[B('Ich werde mich beweisen',()=>{P.main=2;P.mN=0;G.toast('📜 Hauptquest: Bewährung','#ffd54a',true);},1)]};}
 return dr(n);};
// ---- Ast und Kleidung ----
const hemd=()=>{const P=G.P,h=G.genItem('chest',1,0,{set:'ritter',name:'Leinenhemd'});h.def=1;if(P.eq.chest)G.give(h);else P.eq.chest=h;G.S=G.calc();G.invDirty=true;};
const nimmAst=()=>{const a=an(),P=G.P,it=G.genItem('weapon',1,0,{kind:'mace',name:'Ast'});it.dmg=3;a.ast=1;a.t=0;const i=P.inv.findIndex(v=>!v);if(i>=0){P.inv[i]=it;if(!P.inv[P.sel]||i<9)P.sel=i;}else G.give(it);G.S=G.calc();G.invDirty=true;G.sfx('hit');zeig();G.toast('Ein angeschwemmter Ast. Schwer genug, um damit zuzuschlagen.','#ffe9b0',true);G.save();};
const nimmHemd=()=>{const a=an();a.kleid=1;a.t=0;hemd();G.sfx('door');zeig();G.toast('Hemd und Hose der Vogelscheuche. Sie kratzen, aber sie passen fast.','#ffe9b0',true);G.save();};
const dz=(x,y)=>Math.hypot(x*T-G.P.x,y*T-G.P.y);
{const _t=G.extraTarget;G.extraTarget=(best,bd)=>{const a=neu();if(a&&a.s===1&&!G.room){if(!a.ast&&dz(stock.x,stock.y)<52)return{k:'anfast'};if(!a.kleid&&dz(puppe.x,puppe.y+.4)<58)return{k:'anfhemd'};}return _t(best,bd);};
 const _p=G.extraPos;G.extraPos=t=>t.k==='anfast'?{x:stock.x*T,y:stock.y*T}:t.k==='anfhemd'?{x:puppe.x*T,y:puppe.y*T}:_p(t);
 const _l=G.extraLabel;G.extraLabel=t=>t.k==='anfast'?['🥢','Ast aufheben']:t.k==='anfhemd'?['👕','Kleidung nehmen']:_l(t);
 const _a=G.extraAct;G.extraAct=t=>{if(t.k==='anfast'){nimmAst();return true;}if(t.k==='anfhemd'){nimmHemd();return true;}return _a(t);};}
// ---- Ziel oben: erst nur ein Hinweis, nach einer Weile zeigt auch der Kompass hin ----
const ziel=a=>a.s===0?{t:'Komm zu dir',to:null}:!a.ast?{t:'Nimm dir einen Ast vom Ufer',to:a.t>12?m(...ORT.ast):null}:!a.turm&&!a.kleid?{t:'Halte auf den Rauch über den Feldern zu, die Straße hinauf',to:a.t>40?m(...ORT.turm):null}:!a.kleid?{t:'Auf dem Acker gegenüber steht eine Vogelscheuche. Sie trägt mehr als du',to:a.t>15?m(...ORT.scheuche):null}:{t:'Folge der Straße nach Norden, bis du die Stadt findest',to:a.t>35?m(...ORT.tor):null};
const ob=G.objective;G.objective=function(){const a=neu();return a?ziel(a):ob();};
// ---- Aussehen: ohne Kleidung, der Ast in der Hand, am Anfang liegend ----
G.anfLook=o=>{const a=an(),P=G.P;if(o.wkind==='mace'){const h=G.held();if(h&&h.name==='Ast'){o.wkind='ast';o.wc='#6b4c30';o.guard=null;}}
 if(P.anf&&P.eq.chest&&P.eq.chest.name==='Leinenhemd'){o.plate=null;o.dress=false;o.body='#bfae86';o.arm='#bfae86';o.rs=o.rs&&o.rs.helm?{helm:o.rs.helm}:null;if(!P.eq.legs)o.legs='#6a5843';}
 if(a&&!a.kleid&&!P.eq.chest&&!P.eq.legs){o.unter=1;o.body='#cfc6b4';o.arm=o.legs=o.boots=o.skin;o.dress=o.skirt=false;o.robe=null;o.cape=null;o.plate=null;}
 if(a&&a.s===0){o.pose='lie';o.flach=1;o.moving=false;}};
G.anfLiegt=()=>{const a=an();return !!(a&&a.s===0);};
// Mara hat am Fluss nichts Wichtiges mehr zu sagen, das Ausrufezeichen kommt erst in der Stadt
const nm=G.npcMark;G.npcMark=function(n){return n.id==='mara'&&neu()?'':nm(n);};
const sc=G.storyContext;G.storyContext=function(){const s=sc();return G.P.anf?s+' Abweichend davon: Der Spieler ist kein Ritter, sondern ein Fremder auf der Durchreise, den in Eichenhain niemand kannte. In der Nacht des Angriffs lief er in den brennenden Speicher und holte einen Jungen heraus. Mara fand ihn morgens am Fluss.':s;};
// ---- Ablauf ----
const rs=G.respawn;G.respawn=()=>{rs();const a=neu();if(a){const P=G.P,p=m(...ORT.ufer);P.x=p.x;P.y=p.y;}};
const inStadt=()=>{const P=G.P,x=P.x/T-X,y=P.y/T-Y;return !G.room&&y<94&&y>-100&&Math.abs(x)<104&&G.biome(Math.floor(P.x/T),Math.floor(P.y/T))==='village';};
const u0=G.update;G.update=function(dt){const a0=neu();if(a0&&a0.s===0&&!G.P.dead){const p=m(...ORT.ufer);G.P.x=p.x;G.P.y=p.y;G.P.fx=0;G.P.fy=1;G.input.x=G.input.y=0;}
 u0(dt);const a=neu();if(G.P.anf)lichten();zeig();if(mara)maraWeg(dt);if(!a){return;}const P=G.P;
 if(a.s===0){if(!mara)stelle();const n=mara.n;if(G.ui&&G.ui.dlgNpc===n)offen=1;else if(offen)auf();else if((warte+=dt)>1.6){warte=0;frage=0;G.ui&&G.ui.openDialog&&G.ui.openDialog(n);}return;}
 a.t+=dt;
 // Bis zum Ast bleibt es ruhig, danach kommt höchstens eine Kreatur auf einmal
 let k=0;const lim=a.ast?1:0;G.mons=G.mons.filter(q=>q.boss||q.passive||q.room||++k<=lim);
 if(!a.turm&&dz(X+ORT.turm[0]+.5,Y+ORT.turm[1]+.5)<T*7){a.turm=1;a.t=0;G.toast('Der Speicher. Gestern Abend hast du hier noch Säcke gegen ein Nachtlager getragen.','#ffcc80',true);G.save();}
 if(inStadt()){a.s=2;G.sfx('quest');G.toast('Eichenhain. Die Mauer steht noch.','#ffd54a',true);G.save();}};
G.anfRauch=()=>{const a=an();return a&&G.P.dayT<720*3?ORT.turm:null;};
})();
