// Aschenkrone – Anfänge draußen vor Roffelheim und vor Schwarzwall (nur neue Spiele). Der Anfang in Aldmark steht in anfang.js, hier gilt dasselbe Muster:
// Der Held ist fremd, liegt in Unterwäsche vor dem Ort, findet unterwegs eine erste Waffe und erste Kleidung und geht dann hinein.
// Roffelheim: P.rof mit f = 1 (Liegen, Gespräche und Hauptgeschichte stehen in roffelstart.js). Schwarzwall: P.mor.anf, s = 0 liegt, 1 unterwegs, 2 angekommen.
// wf, kl = Waffe und Kleidung gefunden, rein = im Ort angekommen, t = Zeit seit dem letzten Fund (danach hilft der Kompass).
// Alte Spielstände haben diese Merker nicht und laufen wie bisher.
(()=>{'use strict';
const T=G.TILE,W=G.W,m=(x,y)=>({x:(x+.5)*T,y:(y+.5)*T}),dz=(x,y)=>Math.hypot((x+.5)*T-G.P.x,(y+.5)*T-G.P.y);
// ---- Aussehen der Fundstücke an der Figur (alle Welten) ----
const HEMD={body:'#bfae86',arm:'#bfae86',legs:'#6a5843'},WAFFE={'Scharfer Stein':['fstein','#8b8a86'],'Zerbrochenes Ruder':['ruder','#8a6c48']},KLEID={'Häschermantel':{body:'#4d3d2c',arm:'#4d3d2c',legs:'#3b3128',cape:'#3c3024'},'Fischerkittel':{body:'#67747c',arm:'#67747c',legs:'#4b463e'}};
const al=G.anfLook;G.anfLook=o=>{al&&al(o);const P=G.P,h=o.wkind==='mace'&&G.held(),w=h&&WAFFE[h.name],c=P.eq.chest,k=c&&(KLEID[c.name]||(c.name==='Leinenhemd'&&(P.rof&&P.rof.f||P.mor&&P.mor.anf)?HEMD:null)),a=neu();
 if(w){o.wkind=w[0];o.wc=w[1];o.guard=null;}
 if(k){o.plate=null;o.dress=false;o.rs=o.rs&&o.rs.helm?{helm:o.rs.helm}:null;o.body=k.body;o.arm=k.arm;if(!P.eq.legs)o.legs=k.legs;if(k.cape&&!o.cape)o.cape=k.cape;}
 if(a&&!c&&!P.eq.legs){o.unter=1;o.body='#cfc6b4';o.arm=o.legs=o.boots=o.skin;o.dress=o.skirt=false;o.robe=null;o.cape=null;o.plate=null;}
 if(a&&a.s===0){o.pose='lie';o.flach=1;o.moving=false;}};
let O=null;const neu=()=>{const a=O&&G.P&&O.an();return a&&!a.rein?a:null;};
const waffe=(name,dmg)=>{const it=G.genItem('weapon',1,0,{kind:'mace',name});it.dmg=dmg;return it;},kleid=name=>{const h=G.genItem('chest',1,0,{set:'ritter',name});h.def=1;return h;};
// Wer ohne Kleidung ankommt, bekommt beim ersten wichtigen Gespräch ein Hemd
G.fremdHemd=()=>kleid('Leinenhemd');
// ---- Roffelheim: am Bach nördlich des Walls, am Weg steht der Karren der Häscher ----
if(G.ROFORT){const R=G.ROFORT;O={an:()=>G.P.rof&&G.P.rof.f?G.P.rof:null,ort:R,licht:[[...R.ufer,4.5],[...R.stein,2.5],[R.karren[0],R.karren[1]+1.8,6]],
 wf:{k:'fstein',d:54,l:['🪨','Stein aufheben'],it:()=>waffe('Scharfer Stein',3),t:'Scharf genug für Seile. Und für alles andere, was hier herumläuft.',p:R.stein},
 kl:{k:'mantel',d:62,l:['👕','Mantel nehmen'],it:()=>kleid('Häschermantel'),t:'Der Mantel riecht nach Eisen und fremdem Schweiß. Aber er ist warm.',p:R.mantel},
 kram:[['karren',R.karren,[[-1,0],[0,0],[1,0]],{last:2,schief:1}],['netzhaufen',R.netz,[],{}]],
 da:()=>dz(...R.innen)<T*9||G.ROFIN(Math.floor(G.P.x/T),Math.floor(G.P.y/T)),gruss:'Roffelheim. Von hier innen ist es größer, als es von draußen aussieht.',
 ziel:a=>!a.wf?{t:'Such am Bach nach einem scharfen Stein',to:a.t>12?m(...R.stein):null}:!a.kl?{t:'Folge dem Weg bis zum Karren der Häscher',to:a.t>25?m(...R.mantel):null}:{t:'Folge dem Weg bis zum Tor von Roffelheim',to:a.t>25?m(...R.innen):null}};}
// ---- Schwarzwall: Galgenhügel an der Straße im Süden, unten am Ufer ein kaputtes Ruder und Wäsche ----
if(G.MOR&&G.SEEH){const X=G.VCX,Y=G.VCY,q=(x,y)=>[X+x,Y+y],ORT={ufer:q(5.5,90),edda:q(6.8,89.5),galgen:q(8.2,91.4),ruder:q(2.7,70),leine:q(5,52.6),tor:q(0,41)},S=()=>G.P.mor&&G.P.mor.anf;G.MORORT=ORT;
 O={an:S,ort:ORT,licht:[[ORT.ufer[0]+1.5,ORT.ufer[1]+.5,6.8],[...ORT.ruder,2.5],[...ORT.leine,3.6]],helfer:['mara',ORT.edda,[q(1,41),q(1,48),q(1,60),q(0,70)]],
 wf:{k:'ruder',d:56,l:['🛶','Ruder aufheben'],it:()=>waffe('Zerbrochenes Ruder',3),t:'Zum Rudern taugt es nicht mehr. Zum Zuschlagen schon.',p:ORT.ruder},
 kl:{k:'wleine',d:66,l:['👕','Kittel nehmen'],it:()=>kleid('Fischerkittel'),t:'Ein Fischerkittel, noch feucht. Irgendwer wird heute Abend fluchen.',p:ORT.leine},
 kram:[['galgen',ORT.galgen,[[0,0]],{}]],
 da:()=>G.P.y/T-Y<42&&Math.hypot(G.P.x/T-X,G.P.y/T-Y)<130,gruss:'Schwarzwall. Die Stege knarren, und niemand sieht dich länger an als nötig.',
 ziel:a=>a.s===0?{t:'Komm zu dir',to:null}:!a.wf?{t:'Unten an der Straße liegt ein zerbrochenes Ruder am Wasser',to:a.t>12?m(...ORT.ruder):null}:!a.kl?{t:'Folge der Straße nach Norden. Am Ufer hängt Wäsche',to:a.t>25?m(...ORT.leine):null}:{t:'Geh über den langen Steg in die Stadt',to:a.t>25?m(...ORT.tor):null}};
 // Neues Spiel
 const ng=G.newGame;G.newGame=function(d){ng(d);const P=G.P;if(P.realm!=='morhaven'||G.keinAnfang)return;P.mor.anf={s:0,t:0};G.room=null;P.inv.fill(null);P.eq.chest=null;P.gold=0;const p=m(...ORT.ufer);P.x=p.x;P.y=p.y;P.fx=0;P.fy=1;P.dayT=30;G.S=G.calc();P.hp=Math.round(G.S.maxhp*.5);G.camYaw=.6;G.camPitch=-.4;frage=0;hilf=null;licht=null;for(const g of ['m','f']){const M=G.R3D&&G.R3D.MD;if(M&&M.want)M.want('haut_'+g);}};
 // Edda am Galgen
 let frage=0;const dr=G.npcDialog,C=(l,f,c)=>({l,f,c});
 const auf=()=>{const a=S();if(!a||a.s)return;a.s=1;a.t=0;offen=0;G.P.macc=true;G.P.mflag=0;if(hilf){hilf.n.sit=0;hilf.geht=.01;}G.toast('Dein Hals brennt. Aber du stehst.','#ffe9b0',true);G.save();};O.auf=auf;
 const edda=()=>frage===1?{t:'Die Garde wollte hier oben einen Jungen aufhängen, wegen eines Brots. Dann kam jemand die Straße herauf, den keiner kannte, und hat sich dazwischengestellt. Der Junge ist gelaufen. Der Strick war aber schon geknüpft.',b:[C('Lebt der Junge?',()=>{frage=2;}),C('Wo bin ich?',()=>{frage=3;})]}:
  frage===2?{t:'Er ist schneller als vier Männer in Rüstung. Also ja. Er weiß nur nicht, wer du bist. Das weiß hier niemand, ich auch nicht.',b:[C('Und jetzt?',()=>{frage=4;}),C('Wo bin ich?',()=>{frage=3;})]}:
  frage===3?{t:'Auf dem Galgenhügel vor Schwarzwall. Die Stadt steht auf Pfählen im See. Die meisten, die darin wohnen, wünschen sich, sie stünde woanders.',b:[C('Und jetzt?',()=>{frage=4;})]}:
  frage===4?{t:'Jetzt kommt der unangenehme Teil. Wer den Galgen überlebt, gehört der Königin. Das ist Gesetz. Läufst du weg, lässt sie dich suchen. Gehst du hin, ist sie vielleicht neugierig. Folge der Straße nach Norden, über den Steg, bis zur Dornenburg. Deine Sachen hat die Garde behalten, aber am Ufer hängt meistens Wäsche.',b:[C('Ich gehe zur Dornenburg',auf,1)]}:
  {t:'Nicht reden. Ich habe dich gerade erst abgeschnitten, und dein Hals weiß das noch nicht. Ich bin Edda. Die Maske ist gegen die Pest, nicht gegen dich.',b:[C('Was ist passiert?',()=>{frage=1;}),C('Wo bin ich?',()=>{frage=3;})]};
 G.npcDialog=function(n){const a=S();if(a&&n.id==='mara'&&!a.rein){if(a.s===0){(G.P.met||(G.P.met={})).mara=1;const d=edda();d.kurz=1;return d;}return{t:'Geh ruhig vor. Ich bin langsamer, seit ich diese Maske trage.',b:[],kurz:1};}return dr(n);};
 O.frage=()=>{frage=0;};
 // Die Hauptgeschichte kennt den Helden als Fremden, das Haus in der Stadt gibt es erst nach der Audienz
 const st=id=>G.MSQ[32].find(q=>q.id===id),g=st('galgen'),k=st('krone'),dn=g.done,it=g.items,fd=Object.getOwnPropertyDescriptor(k,'found').get,kg=k.give;
 g.done=()=>S()?'*Der Thronsaal ist kalt. Königin Morwenna sitzt reglos, bleich wie Kerzenwachs, und spricht so leise, dass du näher treten musst.* Ein Toter, der atmet. Man sagt mir, du hast dich für einen Brotdieb auf meinen Galgen gestellt. Niemand in dieser Stadt kennt dich, und niemand hat um dich gebeten. So jemand steht selten hier. Ich kann dich noch einmal hängen lassen, und diesmal mit einem neuen Strick. Oder du dienst mir, und wenn du dich bewährst, bekommst du ein Dach über dem Kopf. Was sagst du?':dn;
 g.items=L=>{const r=it(L);if(!S())return r;const w=G.genItem('weapon',1,0,{kind:'sword',name:'Alte Gardeklinge'});w.dmg=4;if(G.P.home.typ!=='zelt')G.toast('🏠 Ein leeres Haus in Schwarzwall gehört jetzt dir.','#ffd54a',true);return[w,...(G.P.eq.chest?[]:[G.fremdHemd()]),G.mkStack('bread',2),...r];};
 k.give=()=>S()&&G.P.mor.end==='dark'?'Ser Gawein steht vor dem Südtor. Er ist der beste Ritter, den Aldmark hat, und er ist deinetwegen hier. Geh.':kg();
 Object.defineProperty(k,'found',{configurable:true,get(){const t=fd.call(k);return S()?t.replace('„Du warst einer von uns …“','„Ich dachte, du stehst auf der richtigen Seite …“'):t;}});
 O.zu=()=>{const a=S();return !!a&&G.P.main===32&&!(G.P.ms>0);};
 const sc=G.storyContext;G.storyContext=function(){const s=sc();return S()?s+' Abweichend davon: Der Spieler ist kein Ritter, sondern ein Fremder auf der Durchreise, den in Morhaven niemand kannte. Er stellte sich am Galgen vor einen Jungen, der ein Brot gestohlen hatte, und wurde an dessen Stelle gehängt. Pestärztin Edda schnitt ihn ab.':s;};}
if(!O)return;
// ---- Lichtungen, damit weder Baum noch Schilf im Weg sind (die Bäume wachsen in jedem Spiel anders) ----
let licht=null;const lichten=()=>{if(licht===G.P)return;licht=G.P;const t=G.T,weg=[t.TREE,t.DEAD,t.ROCK,t.STUMP,t.MUSH];for(const [cx,cy,r] of O.licht)for(let y=Math.floor(cy-r);y<=cy+r;y++)for(let x=Math.floor(cx-r);x<=cx+r;x++){const i=y*W+x;if(Math.hypot(x+.5-cx,y+.5-cy)<=r&&weg.includes(G.map[i])){G.map[i]=t.GRASS;G.dirtyTile(x,y);}}};
// ---- Was hier steht ----
for(const [k,p,f,mehr] of O.kram)G.KRAM.push(Object.assign({k,x:p[0]+.5,y:p[1]+.5,r:0,felder:f.map(([a,b])=>[Math.floor(p[0])+a,Math.floor(p[1])+b])},mehr));
const E={};for(const z of ['wf','kl'])G.KRAM.push(E[z]={k:O[z].k,x:O[z].p[0]+.5,y:O[z].p[1]+.5,r:0,felder:[]});
const zeig=()=>{const a=neu();const s=(e,k,w)=>{if(e[k]!==w){e[k]=w;G.dirtyTile(Math.floor(e.x),Math.floor(e.y));}};s(E.wf,'weg',!(a&&!a.wf));s(E.kl,E.kl.k==='wleine'?'leer':'weg',!(a&&!a.kl));};
const mr=G.markRunes;G.markRunes=()=>{mr();if(G.P)zeig();};
// ---- Aufheben ----
const nimm=z=>{const a=neu(),P=G.P,it=O[z].it();a[z]=1;a.t=0;if(z==='wf'){const i=P.inv.findIndex(v=>!v);if(i>=0){P.inv[i]=it;if(!P.inv[P.sel]||i<9)P.sel=i;}else G.give(it);G.sfx('hit');}else{if(P.eq.chest)G.give(it);else P.eq.chest=it;G.sfx('door');}G.S=G.calc();G.invDirty=true;zeig();G.toast(O[z].t,'#ffe9b0',true);G.save();};
{const _t=G.extraTarget;G.extraTarget=(best,bd)=>{const a=neu();if(a&&a.s>=1&&!G.room)for(const z of ['wf','kl'])if(!a[z]&&dz(...O[z].p)<O[z].d)return{k:'dr_'+z};const r=_t(best,bd);return O.zu&&r&&r.k==='door'&&r.b===G.HOME.b&&O.zu()?{k:'dr_zu',b:r.b}:r;};
 const z=t=>/^dr_(wf|kl)$/.test(t.k)&&t.k.slice(3),_p=G.extraPos;G.extraPos=t=>z(t)?m(...O[z(t)].p):t.k==='dr_zu'?{x:(t.b.door.tx+.5)*T,y:(t.b.y+t.b.h+.2)*T}:_p(t);
 const _l=G.extraLabel;G.extraLabel=t=>z(t)?O[z(t)].l:t.k==='dr_zu'?['🔒','Verschlossen']:_l(t);
 const _a=G.extraAct;G.extraAct=t=>{if(z(t)){nimm(z(t));return true;}if(t.k==='dr_zu'){G.toast('Das Haus steht leer. Wer hier wohnen darf, entscheidet die Königin.','#ffcc80');return true;}return _a(t);};}
// ---- Ziel oben ----
const ob=G.objective;G.objective=function(){const a=neu();return a&&(O.helfer||a.s>=1)?O.ziel(a):ob();};
const nm=G.npcMark;G.npcMark=function(n){return neu()?'':nm(n);};
// ---- Edda kniet neben dir und geht danach in die Stadt (Nala steht in roffelstart.js) ----
let hilf=null,offen=0,warte=0;
const stelle=()=>{const [id,p]=O.helfer,n=G.npcById(id);if(!n)return;if(n.loc)n.loc=null;n.lie=n.posed=0;const q=m(...p);n.x=q.x;n.y=q.y;n.fx=-1;n.fy=.35;n.sit=1;n.path=[];n.moving=false;n.act=n.ract=null;hilf={n,geht:0};};
const frei=n=>{n.sit=0;n.moving=false;n.path=[];n._ft=0;hilf=null;};
const rt=G.routine;G.routine=(n,dt,dn)=>hilf&&hilf.n===n?true:rt(n,dt,dn);
function geht(dt){const n=hilf.n,P=G.P;if(!hilf.geht)return;if(!hilf.pfad){hilf.pfad=[];for(const [x,y] of O.helfer[2]){const q=G.ablauf.npcPath(n,Math.floor(x),Math.floor(y));if(q&&q.length){hilf.pfad=q;break;}}}
 hilf.geht+=dt;const z=hilf.pfad[0],d=Math.hypot(n.x-P.x,n.y-P.y);if(!z){n.moving=false;if(d>T*13||hilf.geht>60){n.x=n.hx;n.y=n.hy;frei(n);}return;}const dx=(z[0]+.5)*T-n.x,dy=(z[1]+.5)*T-n.y,l=Math.hypot(dx,dy),s=78*dt;if(l<=s){n.x+=dx;n.y+=dy;hilf.pfad.shift();}else{n.x+=dx/l*s;n.y+=dy/l*s;n.fx=dx/l;n.fy=dy/l;}n.moving=true;n.anim=(n.anim||0)+dt*1.5;}
// ---- Ablauf ----
if(O.helfer){const li=G.anfLiegt;G.anfLiegt=()=>{const a=neu();return !!(a&&a.s===0)||!!(li&&li());};const rs=G.respawn;G.respawn=()=>{rs();if(neu()){const p=m(...O.ort.ufer);G.P.x=p.x;G.P.y=p.y;}};}
const u0=G.update;G.update=function(dt){const a0=neu(),liegt=a0&&O.helfer&&a0.s===0&&!G.P.dead;if(liegt){const p=m(...O.ort.ufer);G.P.x=p.x;G.P.y=p.y;G.P.fx=0;G.P.fy=1;G.input.x=G.input.y=0;}
 if(O.an())lichten();u0(dt);zeig();if(hilf)geht(dt);const a=neu();if(!a)return;
 if(a.s===0){if(!O.helfer)return;if(!hilf)stelle();const n=hilf&&hilf.n;if(!n)return;if(G.ui&&G.ui.dlgNpc===n)offen=1;else if(offen)O.auf();else if((warte+=dt)>1.6){warte=0;O.frage();G.ui&&G.ui.openDialog&&G.ui.openDialog(n);}return;}
 a.t+=dt;
 // Bis zur ersten Waffe bleibt es ruhig, danach kommt höchstens eine Kreatur auf einmal
 let k=0;const lim=a.wf?1:0;G.mons=G.mons.filter(q=>q.boss||q.passive||q.room||++k<=lim);
 if(O.da()){a.rein=1;if(O.helfer)a.s=2;a.t=0;G.sfx('quest');G.toast(O.gruss,'#ffd54a',true);zeig();G.save();}};
const ld=G.load;G.load=function(){if(hilf)frei(hilf.n);offen=0;licht=null;const r=ld.apply(this,arguments);if(r)zeig();return r;};
})();
