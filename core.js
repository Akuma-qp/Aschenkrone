'use strict';
(function(){
const G=window.G={};
// ===================== Hilfsfunktionen =====================
const h2=(x,y,s)=>{let h=Math.imul(x|0,374761393)^Math.imul(y|0,668265263)^Math.imul(s|0,1442695041);h=Math.imul(h^(h>>>13),1274126177);h^=h>>>16;return (h>>>0)/4294967296;};
const DX4=[1,-1,0,0],DY4=[0,0,1,-1];// Nachbarfelder ohne Array-Erzeugung
function noise(x,y,s){const xi=Math.floor(x),yi=Math.floor(y),xf=x-xi,yf=y-yi,u=xf*xf*(3-2*xf),v=yf*yf*(3-2*yf);const a=h2(xi,yi,s),b=h2(xi+1,yi,s),c=h2(xi,yi+1,s),d=h2(xi+1,yi+1,s);return a+(b-a)*u+(c-a)*v+(a-b-c+d)*u*v;}
const fbm=(x,y,s)=>noise(x/9,y/9,s)*.6+noise(x/4,y/4,s+1)*.3+noise(x,y,s+2)*.1;
const rnd=(a,b)=>a+Math.random()*(b-a),rint=(a,b)=>Math.floor(rnd(a,b+1)),pick=a=>a[Math.floor(Math.random()*a.length)];
const shuffle=a=>{for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;};
const clamp=(v,a,b)=>v<a?a:v>b?b:v;
const sm=(a,b,v)=>{const t=clamp((v-a)/(b-a),0,1);return t*t*(3-2*t);};
function shade(hx,a){const n=parseInt(hx.slice(1),16);const c=v=>Math.max(0,Math.min(255,v|0));return `rgb(${c((n>>16)+a)},${c(((n>>8)&255)+a)},${c((n&255)+a)})`;}
const hexRGB=hx=>{const n=parseInt(hx.slice(1),16);return [(n>>16)/255,((n>>8)&255)/255,(n&255)/255];};
Object.assign(G,{h2,noise,fbm,rnd,rint,pick,shuffle,clamp,sm,shade,hexRGB});
G.toast=(...a)=>{if(G.ui&&G.ui.toast)G.ui.toast(...a);};
const sfx=(n,o)=>{if(G.sfx)G.sfx(n,o);};

// ===================== Einstellungen & Schwierigkeit =====================
const SETK='eichenhain_settings_v2',SAVEK='eichenhain_save_v5',SAVEK4='eichenhain_save_v4';
G.settings={mode:'3d',hilfe:'genau',quality:'mid',diff:'normal',dmgNums:true,zoom:'normal',cam:'top',invX:'0',invY:'0',sens:'1',rd:'auto',win:'window',fps:'60',gui:'112',klar:'1',mini:'140',vMaster:80,vSfx:80,vMusic:55,vVoice:85,voices:'speech',rscale:'1',dynres:'1',parts:'1',bright:100,contrast:100,sat:100,fov:'60',clock:'1',qbox:'1',showFps:'0',joy:'1',vib:'1',muteBg:'1',autosave:'10',cb:'none',flash:'1',arach:'0',punch:'1',lupe:'1'};
try{const s=JSON.parse(localStorage.getItem(SETK)||'null');if(s){Object.assign(G.settings,s);if(s.shake===false)for(const k of ['punch','lupe'])if(s[k]==null)G.settings[k]='0';}else if((navigator.deviceMemory||8)<=3)G.settings.quality='low';}catch(e){}// v81: Handys mit wenig Speicher starten auf Niedrig
// v23: alte GUI-Stufen auf die neue (etwas größere) Skala heben
if(!G.settings.guiV){G.settings.gui=({'85':'95','100':'112','120':'128','140':'145'})[G.settings.gui]||G.settings.gui;G.settings.guiV=23;}
G.saveSettings=()=>{try{localStorage.setItem(SETK,JSON.stringify(G.settings));}catch(e){}};
G.DIFF={
 leicht:{n:'Leicht',d:'Für Entdecker. Monster sind schwächer, du steigst schneller auf und Quests sind kürzer.',mhp:1,mdmg:1,xpN:.75,pen:.05,ilvl:0,N:[55.544,28,12,4,0.446,0.005],B:[26.596,35,25,11,2.394,0.006],M:[41.24,32,18,7.5,1.24,0.01],chM:.6,chN:.30,chB:.70,gold:1,goldLoss:0},
 normal:{n:'Normal',d:'Ausgewogen. Gegner über deiner Stufe sind gefährlich, und gute Ausrüstung ist Pflicht.',mhp:1.5,mdmg:1.45,xpN:1,pen:.09,ilvl:1,N:[52.539,29,13,5,0.441,0.009],B:[23.988,35,26,12,2.982,0.018],M:[37.485,32,20,9,1.485,0.015],chM:.62,chN:.30,chB:.72,gold:1.15,goldLoss:.1},
 schwer:{n:'Schwer',d:'Für Veteranen. Gnadenlose Gegner und längere Quests, dafür aber deutlich besserer Loot.',mhp:2.2,mdmg:2,xpN:1.35,pen:.12,ilvl:3,N:[43.347,31,17,7.5,1.103,0.023],B:[15.16,30,32,18,4.74,0.06],M:[26.96,32,25,13,2.96,0.04],chM:.7,chN:.36,chB:.82,gold:1.35,goldLoss:.2},
};
const DK=['leicht','normal','schwer'];
G.D=()=>G.DIFF[G.settings.diff]||G.DIFF.normal;
G.di=()=>Math.max(0,DK.indexOf(G.settings.diff));
const QD={prove:[4,6,8],lvR:[2,3,4],knut:[4,5,6],lvE:[4,5,6],hermit:[6,7,8],lvWo:[6,7,8],wolfmom:[8,9,10],lvA:[17,18,19],malrik:[19,20,21],lvN:[19,20,21],falk:[21,22,23],lvW:[13,14,15],grimelda:[15,16,17],lvO:[15,16,17],brakka:[17,18,19],lvMo:[10,11,12],moorkill:[8,10,12],lvWa:[25,26,27],gobkill:[10,14,16],lvG:[30,31,32],grukk:[32,33,34],lvM:[43,44,45],morvax:[45,46,47],lvL:[46,47,48],legion:[6,8,10],severin:[49,50,51],lvZ:[49,50,51],grimbart:[52,53,54],lvV:[2,2,2],lvF1:[35,36,37],lvF2:[37,38,39],jagd:[6,8,10],grimmholt:[39,40,41],lvWk:[53,54,55],lvDo:[55,56,57],dorn:[6,8,10],morwenna:[59,60,61],lvH:[61,62,63],schnitter:[63,64,65],eldtree:[63,64,65],sandking:[64,65,66],lvD:[65,66,67],dragon:[67,68,69],lvN1:[69,70,71],lvN2:[70,71,72],sucherkill:[10,12,14],lvN3:[73,74,75],queen:[75,76,77],lvN4:[76,77,78],garde:[8,10,12],valdrik:[79,80,81],wolves:[6,8,12],ears:[4,6,9],draugr:[6,8,12],lvGi:[8,9,10],lvMw:[9,10,11],lvT:[13,14,15],lvS:[21,22,23],lvGl1:[22,23,24],lvGl2:[24,25,26],lvWa2:[27,28,29],lvS1:[39,40,41],lvS2:[41,42,43],glutkill:[8,10,12],sandkill:[10,12,14]};
const qd=k=>QD[k][G.di()];G.qd=qd;


// ===================== Welt =====================
const WORLD=(()=>{try{const u=new URLSearchParams(location.search).get('world');if(u==='saharim'||u==='aldmark'||u==='morhaven')return u;const l=localStorage.getItem('aschen_world');return l==='saharim'||l==='morhaven'?l:'aldmark';}catch(e){return'aldmark';}})(),SAH=WORLD==='saharim',MOR=WORLD==='morhaven',CAPN=SAH?'Sandfeste':MOR?'Schwarzwall':'Eichenhain';G.WORLD=WORLD;G.CAPN=CAPN;G.SAH=SAH;G.MOR=MOR;
const TILE=32,WW=1312,H=1152,W=WW+270,VCX=576,VCY=600,RV=48,CH=16,SEED=4242;
const T={GRASS:0,GRASS2:1,PATH:2,WATER:3,TREE:4,ROCK:5,SAND:6,COBBLE:7,HOUSE:8,FIELD:9,ASH:10,WALL:11,FLOWER:12,DEAD:13,SWAMP:14,LAVA:15,DIRT:16,WELL:17,CWALL:18,TOWER:19,TENT:20,FIRE:21,RUIN:22,BARRIER:23,CRYPT:24,CROP:25,VOID:26,WOOD:27,STONEF:28,IWALL:29,SWALL:30,DOOR:31,TABLE:32,BED:33,BARREL:34,SHELF:35,HEARTH:36,ANVIL:37,ALTAR:38,PEW:39,CARPET:40,CHEST:41,PILLAR:42,CRATE:43,THRONE:44,SNOW:45,ICE:46,GOLD:47,FWALL:48,WAYSTONE:49,CLIFF:50,CACTUS:51,MUSH:52,DGRASS:53,BONES:54,BURNT:55,STUMP:56,HERBS:57,BRIDGE:58,LEDGE:59,CLIMB:60,PFURN:61,HAY:62,STALL:63,STRAW:64,TROUGH:65,CART:66,SACK:67,PFENCE:68,OVEN:69,RACK:70,DUMMY:71,COUNTER:72,LOOM:73,CAULDRON:74,BENCH:75,ARMOR:76,DESK:77,GRIND:78,WHEEL:79,DIVAN:80,FUR:81,SLOTM:82,FELT:83,MISTW:84,STAIR:85};
const SOLIDS=new Uint8Array(96);[T.WATER,T.TREE,T.ROCK,T.HOUSE,T.WALL,T.LAVA,T.WELL,T.CWALL,T.TOWER,T.TENT,T.FIRE,T.RUIN,T.CRYPT,T.VOID,T.IWALL,T.SWALL,T.TABLE,T.BED,T.BARREL,T.SHELF,T.HEARTH,T.ANVIL,T.ALTAR,T.PEW,T.CHEST,T.PILLAR,T.CRATE,T.THRONE,T.FWALL,T.WAYSTONE,T.CLIFF,T.CACTUS,T.MUSH,T.STUMP,T.CLIMB,T.PFURN,T.HAY,T.STALL,T.TROUGH,T.CART,T.SACK,T.PFENCE,T.OVEN,T.RACK,T.DUMMY,T.COUNTER,T.LOOM,T.CAULDRON,T.BENCH,T.ARMOR,T.DESK,T.GRIND,T.WHEEL,T.DIVAN,T.SLOTM,T.FELT].forEach(t=>SOLIDS[t]=1);
const map=new Uint8Array(W*H),BIO=new Uint8Array(WW*H);
// ---------- Fertige Karte (karten/<welt>.bin, gebaut von werkzeuge/karten.mjs) ----------
// Vier teure Abschnitte der Weltberechnung liegen fertig in einer Datei, laden.js holt sie vor core.js: Landschaften, Grundkarte, Erreichbarkeit, Wassertiefe.
// Zu jedem Abschnitt gehört eine Kennung aus dem Quelltext der Berechnung und ihren Eingaben. Fehlt die Datei oder passt die Kennung nicht (Gelände, Häuser oder Code geändert),
// wird der Abschnitt wie früher berechnet. Eine veraltete Datei macht den Start also nur langsamer, nie falsch.
const summe=(a,h=7)=>{const n=a.length>>2,w=new Uint32Array(a.buffer,a.byteOffset,n);for(let i=0;i<n;i++)h=Math.imul(h^w[i],16777619)+(h>>>15)|0;for(let i=n*4;i<a.length;i++)h=Math.imul(h^a[i],16777619)|0;return h>>>0;};
const kennung=(...L)=>{let h=2166136261,g=5381;for(const x of L){const s=typeof x==='function'||typeof x==='string'?String(x):JSON.stringify(x);for(let i=0;i<s.length;i++){const c=s.charCodeAt(i);h=Math.imul(h^c,16777619);g=Math.imul(g,33)+c|0;}}return(h>>>0).toString(36)+(g>>>0).toString(36);};
// Datei: Länge des Kopfes, Kopf als JSON {name:[Kennung,Anfang,Länge,Zusatz]}, dann die Daten. l = Lauflängen (Wert, Anzahl), sonst roh
const FK=(()=>{try{const b=window.AKKarte;window.AKKarte=null;if(!b)return{};const n=new DataView(b).getUint32(0,true),k=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,n)));for(const i in k)k[i].d=new Uint8Array(b,4+n+k[i][1],k[i][2]);return k;}catch(e){return{};}})();
G.karteFertig=[];
function fertigTeil(name,ke,laenge){const k=FK[name];if(!k||k[0]!==ke)return null;const d=k.d;if(!k[3].l)return d.length===laenge?{d,z:k[3]}:null;const o=new Uint8Array(laenge);let p=0;for(let i=0;i<d.length;){const v=d[i++];let n=0,s=0,c;do{c=d[i++];n|=(c&127)<<s;s+=7;}while(c&128);if(v)o.fill(v,p,p+n);p+=n;}return p===laenge?{d:o,z:k[3]}:null;}
// ziel = Feld, das der Abschnitt füllt. nachher(z) übernimmt Zusatzwerte aus der Datei, rechne() liefert sie
function teil(name,ke,ziel,rechne,nachher){const f=fertigTeil(name,ke,ziel.length);if(f){ziel.set(f.d);G.karteFertig.push(name);if(nachher)nachher(f.z);return;}const z=rechne()||{};if(nachher)nachher(z);if(window.AKKarteBau)window.AKKarteBau[name]={ke,d:ziel.slice(),z};}
const BNAMES=['village','meadow','forest','swamp','waste','winter','ash','dark','desert','peaks','mist','dune','heath'];
const dV=(x,y)=>Math.hypot(x-VCX,y-VCY);
// Eichenhain hat eine gewachsene Mauer: STADT sind ihre Ecktürme rund um den Brunnen, die Tore liegen bei x=-101, x=99 und y=97.
// cV misst wie dV, aber zur Mauer hin: genau RV auf der Mauer, kleiner drinnen, größer draußen. CR = Radius, in den die ganze Stadt passt.
// Schwarzwall (Morhaven) steht ganz auf Holzpfählen in einem See. SEE rechnet vom Brunnen aus: ufer(w) = Ufer in Richtung w, art(x,y) = 0 Land, 1 Wasser, 2 Steg oder Platz, 3 Burginsel.
// MHAUS: begehbare Häuser (x, y, Breite, Tiefe, Stockwerke, Giebel zum Steg), MKUL: Kulisse, dazu kommt der Plan der Stege: Reihen (y, von, bis, halbe Breite, Phase), Querstege (Reihe, Reihe, x), Plätze (x, y, Halbachsen).
const MHAUS={chapel:[-84,-44,12,20,2,1],werk:[-96,17,24,11,2,0],healer:[-91,-26,6,5,2,1],trank:[-106,-23,8,6,3,1],cas2:[-112,-7,8,6,3,0],h2:[-69,-3,8,6,2,0],h5:[-60,-1,8,6,2,0],h9:[-114,44,8,6,2,0],h10:[-105,45,8,6,2,1],h11:[-88,42,8,6,2,0],mill:[-95,-6,7,7,3,1],tavern:[-30,-40,20,12,3,0],casino:[8,-35,22,10,3,0],guard:[-32,-10,8,6,3,0],smith:[26,-6,8,6,2,0],market:[17,17,6,5,2,0],bakery:[-18,18,8,6,2,0],h1:[-36,16,8,6,3,0],h3:[28,16,8,6,3,0],h4:[80,-3,24,13,2,0],farm:[67,3,8,6,2,0],stable:[100,29,11,7,1,0],barn:[59,54,9,6,1,0],cas1:[76,51,11,7,3,0],h6:[89,49,8,6,2,0],h8:[108,47,8,6,3,0],h12:[3,18,9,6,2,0],cas3:[-39,-34,8,6,3,0],h7:[-9,18,7,7,3,0],keep:[-15,-88,30,19],cbarr:[-20,-64,10,7,2,0],cstab:[9,-64,11,7]};
const MKUL=[[-9,-34,6,8,2,1],[-24,17,5,6,2,1],[-81,-7,6,8,2,1],[58,26,5,5,2,1],[69,27,5,7,3,1],[112,31,5,6,3,1],[99,49,5,5,2,1],[-32,-23,6,5,2,0],[-21,-23,6,7,2,1],[-14,-22,6,6,2,1],[3,-20,6,6,2,1],[10,-20,6,7,2,1],[26,-18,6,7,3,0],[-39,2,7,7,3,1],[-23,4,6,7,2,1],[17,6,5,7,3,0],[29,6,5,7,2,1],[36,6,5,6,3,1],[-26,28,7,5,3,1],[-14,30,6,7,2,1],[3,30,6,7,2,1],[11,29,5,7,3,1],[18,27,5,7,2,1],[25,27,7,7,2,1],[-95,-13,6,6,2,0],[-84,-16,6,7,2,1],[-70,-20,6,6,3,1],[-114,4,6,7,3,0],[-104,6,5,7,2,0],[-75,7,5,7,2,0],[-61,11,5,7,3,1],[-110,35,7,7,3,1],[-91,36,5,5,2,0],[-84,35,5,6,3,0],[-73,33,7,5,2,0],[-114,55,6,5,2,1],[-107,56,5,7,3,1],[-99,56,5,7,2,1],[68,14,5,5,3,1],[76,14,5,7,3,1],[83,15,7,7,2,1],[97,15,5,7,3,0],[103,17,5,7,3,0],[51,36,5,7,3,1],[58,38,6,7,3,0],[65,40,6,7,2,0],[92,42,7,6,2,1],[70,66,6,5,2,1],[79,65,5,7,3,1],[90,62,6,7,2,1],[103,58,5,7,2,1],[109,58,5,7,3,1],[33,-37,4,4,1,0],[75,-2,4,4,1,0],[-98,-32,5,5,1,0],[17,-12,4,4,1,0],[-112,-22,5,4,1,0],[-94,-38,5,5,1,0],[-40,10,5,4,1,0],[28,-40,4,4,1,0],[-109,-32,5,4,1,0],[83,23,4,4,1,0],[-112,14,4,4,1,0],[-63,-10,5,5,1,0],[-15,-14,4,4,1,0],[32,-32,4,4,1,0],[-12,-45,4,4,1,0],[75,22,4,4,1,0],[105,5,4,4,1,0]];
const MSTAND=[[-13,-5,'#3c3a4a'],[-8,-7,'#5a2f34'],[5,-7,'#3f4a3a'],[10,-5,'#4f4230'],[-13,6,'#2f4a52'],[-8,8,'#54402c'],[5,9,'#46324e'],[78,31,'#2f4a52'],[86,31,'#3f4a3a'],[79,41,'#54402c']];
const MRUNE=[[10,7],[-84,10],[90,42],[4,-60]];
const MFELD={feld:[60,20,5,3],kraut:[-87,-5,5,4],koppel:[117,44,8,6]};
// SEE gibt es in Morhaven (Mitte der Karte) und in Aldmark (unten links, TOWNS 'schwarz'). SX, SY = Brunnen von Schwarzwall, SEEH = See der Heimatstadt, SEEO = Schwarzwall als Nachbarreich
const SEE=!SAH?(()=>{const s=Math.sin,w=(x,y,p)=>4.6*s(x/19+y/23+p)+2.4*s(x/8.5-y/13+p*2);
 // Der See besteht aus Buchten um jedes Viertel: Mitte und Halbachsen. tief = Abstand zum Ufer, im Wasser negativ
 const L0=[[0,6,45,43],[-24,-30,23,18],[25,-31,24,18],[84,44,42,35],[88,8,31,24],[-84,8,37,43],[0,-72,42,33],[0,-38,17,20],[43,28,16,10],[-46,8,17,9],[98,62,30,24],[-88,-34,27,24],[-96,48,27,22]],tief=(x,y)=>{let v=0;for(const [cx,cy,a,b] of L0)v+=Math.exp(-(Math.hypot((x-cx)/a,(y-cy)/b)-1)*Math.min(a,b)/5);return -5*Math.log(Math.max(v,1e-12))+1.8*s(x/9+y/14)+1.3*s(y/7-x/16+1);};
 const R=[[-22,-40,42,1.9,0.0,0.03],[2,-42,42,2.4,0.9,0.03],[26,-38,38,1.9,1.8,0.08],[-17,-112,-60,1.9,2.7,-0.08],[5,-116,-56,2.1,3.6,0.06],[30,-114,-56,1.9,4.5,-0.06],[51,-116,-70,1.7,5.4,0.05],[14,58,116,1.9,6.3,0.08],[37,50,120,2.2,7.2,0.04],[59,58,120,1.9,8.1,-0.05]],Q=[[0,1,-22],[0,1,23],[1,2,-26],[1,2,26],[3,4,-98],[3,4,-72],[4,5,-104],[4,5,-64],[5,6,-92],[5,6,-76],[7,8,66],[7,8,96],[8,9,74],[8,9,104]],P=[[0,2,17,11],[-84,7,9,6.5],[84,37,10,6.5],[-84,53,7,4.5]],B=[[-38,-0.8,-58,8.4,1.9,2.5],[34,25.4,52,32.3,1.9,-2],[0,-52,0,50,2.3,1.2],[-114,0.8,-124,1.8,2.1,0],[118,40.3,133,40.3,2.2,0],[66,63.4,65,71,1.1,0.6],[77,63.0,78,75,1.1,0.6],[89,59.7,88,77,1.1,0.6],[101,56.4,102,75,1.1,0.6]],FI=[[35,-33,-20],[77,2,11],[-96,-27,-16],[19,-8,2],[-110,-18,-14],[-92,-33,-17],[-38,14,24],[30,-36,-22],[-107,-28,-14],[85,27,31],[-110,18,31],[-61,-5,7],[-13,-10,-7],[34,-28,-21],[-10,-41,-25],[77,26,32],[107,9,14]];
 const ry=(r,x)=>r[0]+r[5]*(x-(r[1]+r[2])/2)+(r===R[1]?.35*Math.min(1,Math.abs(x)/14):.55)*w(x,r[0],r[4]);
 const steg=(x,y)=>{for(const [cx,cy,a,b] of P){const X=(x-cx)/a,Y=(y-cy)/b;if(Math.abs(X)<1.1&&Math.abs(Y)<1.1&&Math.abs(X)**3.2+Math.abs(Y)**3.2<1+.05*s(5*Math.atan2(Y,X)+cx))return 1;}
  for(const [x1,y1,x2,y2,b,c] of B){const dx=x2-x1,dy=y2-y1,l=Math.hypot(dx,dy),t=((x-x1)*dx+(y-y1)*dy)/l/l;if(t>=0&&t<=1&&Math.abs(((x-x1)*dy-(y-y1)*dx)/l-c*s(t*Math.PI))<b)return 1;}
  for(const r of R)if(x>=r[1]&&x<=r[2]&&Math.abs(y-ry(r,x))<r[3])return 1;
  for(const [a,b,x0] of Q)if(Math.abs(x-x0-1.6*s(y/5+x0))<1.5&&y>ry(R[a],x0)&&y<ry(R[b],x0))return 1;return 0;};
 const insel=(x,y)=>{const a=Math.atan2(y+72,x);return Math.hypot(x/33,(y+72)/27)<1+.05*s(a*5+1)+.03*s(a*11)||Math.abs(x)<24&&y>-92&&y<-52;};
 const N=136,S=2*N+1,M=new Uint8Array(S*S),k=(x,y)=>(y+N)*S+x+N,H=new Uint8Array(S*S),F=new Uint8Array(S*S);
 const L=Object.keys(MHAUS).filter(i=>!/^(keep|cbarr|cstab)$/.test(i)).map(i=>MHAUS[i]).concat(MKUL);
 for(const [x,y,b,t] of L)for(let j=0;j<t;j++)for(let i=0;i<b;i++)H[k(x+i,y+j)]=1;
 for(let y=-N;y<=N;y++)for(let x=-N;x<=N;x++){const X=x+.5,Y=y+.5,t=tief(X,Y);if(t>2.5)continue;F[k(x,y)]=Math.max(1,Math.min(12,-t/1.4));if(insel(X,Y)){M[k(x,y)]=3;continue;}if(steg(X,Y)){M[k(x,y)]=2;continue;}if(t<0)M[k(x,y)]=1;}
 // Zwischen Haus und Steg liegen immer Bohlen, vorn vor der Tür und hinten
 const bohle=(x,y)=>{if(M[k(x,y)]===1)M[k(x,y)]=2;};
 for(const [x,y,b,t] of L)for(let i=x;i<x+b;i++)for(const [y0,d] of [[y+t,1],[y-1,-1]]){let n=0;while(n<6&&M[k(i,y0+n*d)]===1&&!H[k(i,y0+n*d)])n++;if(n&&n<6&&M[k(i,y0+n*d)]===2&&!H[k(i,y0+n*d)])for(let j=0;j<n;j++)bohle(i,y0+j*d);}
 for(const [x,a,b] of FI)for(let y=a;y<=b;y++)for(let i=0;i<2;i++)bohle(x+i,y);
 for(const q of [MFELD.feld,MFELD.kraut,MFELD.koppel])for(let y=-1;y<=q[3];y++)for(let x=-1;x<=q[2];x++)bohle(q[0]+x,q[1]+y);
 for(const [x,y] of MSTAND)for(let j=0;j<2;j++)for(let i=0;i<3;i++)bohle(x+i,y+j);
 {const a=MHAUS.smith;for(let j=1;j<4;j++)for(let i=0;i<3;i++)bohle(a[0]+a[2]+i,a[1]+a[3]-j);}
 let sum=0;for(let i=0;i<M.length;i++)sum=(sum*31+M[i])|0;
 const art=(x,y)=>x<-N||y<-N||x>N||y>N?0:M[k(x,y)];
 return{tief,art,weit:(x,y)=>F[k(x,y)],haus:(x,y)=>x<-N||y<-N||x>N||y>N?0:H[k(x,y)],sum};})():null,SEEH=MOR?SEE:null,SEEO=MOR?null:SEE,SX=MOR?VCX:196,SY=MOR?VCY:968;
const STADT=SAH||MOR?null:[[-101,7],[-101,-7],[-99,-20],[-88,-43],[-71,-55],[-60,-76],[-40,-98],[-8,-104],[30,-98],[38,-74],[57,-70],[80,-52],[88,-28],[99,-8],[99,8],[97,22],[84,41],[80,64],[58,79],[33,84],[8,97],[-8,97],[-22,92],[-45,95],[-66,79],[-74,56],[-93,38]],CR=STADT?107:SEEH?134:RV,BR=STADT?RV+9:SEEH?RV+6:RV+1;
const cV=SEEH?(x,y)=>{const X=x-VCX,Y=y-VCY,d=Math.hypot(X,Y);if(d>175)return RV+d-115;const t=SEE.tief(X,Y);return t<0?Math.max(0,RV+t*1.5):RV+t;}:!STADT?dV:(x,y)=>{const d=Math.hypot(x-VCX,y-VCY);if(d<80)return d*.5;if(d>150)return RV+d-107;const X=x-VCX,Y=y-VCY,n=STADT.length;let m=1e9,c=1;for(let i=0;i<n;i++){const a=STADT[i],b=STADT[(i+1)%n],ex=b[0]-a[0],ey=b[1]-a[1],px=X-a[0],py=Y-a[1],t=Math.max(0,Math.min(1,(px*ex+py*ey)/(ex*ex+ey*ey))),q=(px-t*ex)**2+(py-t*ey)**2;if(q<m)m=q;if((a[1]>Y)!==(b[1]>Y)&&X<ex*(Y-a[1])/ey+a[0])c=-c;}return RV+c*Math.sqrt(m);};
const TORE=STADT?[[-101,0],[99,0],[0,97]]:SEEH?[[-116,1],[122,40],[0,44]]:[[-RV,0],[RV,0],[0,RV]];
const TOWNS=[{id:'frost',name:'Frosthafen',x:300,y:190,r:23,gnd:'snow',wall:'wood',gates:[Math.PI/2,0]},
 {id:'glut',name:'Glutwacht',x:700,y:280,r:25,gnd:'ash',wall:'stone',gates:[Math.PI/2,-Math.PI/4]},
 {id:'moor',name:'Moorbruck',x:168,y:636,r:21,gnd:'swamp',wall:'wood',gates:[0,Math.PI/2]},
 {id:'wald',name:'Waldheim',x:910,y:546,ax:1000,ay:540,r:24,gnd:'forest',wall:'wood',gates:[Math.PI,Math.PI/2]},
 {id:'nebel',name:'Nebelwacht',x:1220,y:556,r:20,gnd:'mist',wall:'stone',gates:[Math.PI,Math.PI/2]},
 {id:'sand',name:'Sandfeste',x:940,y:1010,r:22,gnd:'sand',wall:'stone',gates:[-Math.PI*0.8,Math.PI/4]},
 // v20: neue Königreiche – Fellvolk (Tiermenschen), Walküren (Verbündete), Schwarzwall (feindlich)
 {id:'fell',name:'Rotfellhain',x:1064,y:700,ax:860,ay:790,r:24,gnd:'forest',wall:'wood',gates:[2.36,-Math.PI/2],realm:'Fellvolk'},
 {id:'schild',name:'Schildhorst',x:500,y:84,r:23,gnd:'snow',wall:'stone',gates:[Math.PI/2],realm:'Walküren'},
 {id:'schwarz',name:'Schwarzwall',x:196,y:968,ax:210,ay:1050,ar:23,r:23,gnd:'mist',wall:'stone',gates:[-1.71,0],hostile:1,realm:'Dornenreich'}];
// Das große Schwarzwall auf dem See: kein Ringwall, das Ortsgebiet ist der See samt Ufer
if(SEEO)Object.assign(TOWNS.find(t=>t.id==='schwarz'),{r:118,see:1,gates:[]});
// ax, ay: Platz vor v147. Alte Spielstände ziehen mit um (umzug)
// v57: zweite Dörfer der Reiche Saharim und Morhaven (nur in ihrer eigenen Welt)
if(SAH)TOWNS.push({id:'palm',name:'Palmengrund',x:756,y:684,ax:836,ay:604,r:19,gnd:'sand',wall:'wood',gates:[Math.PI,0],realm:'Saharim'});
if(MOR)TOWNS.push({id:'dorn',name:'Dornhag',x:372,y:838,ax:444,ay:716,r:19,gnd:'forest',wall:'wood',gates:[-.72,Math.PI/2],realm:'Morhaven'});
// ===== v51: Drei Reiche mit Wappen und Ruf =====
const REALMS={aldmark:{n:'Königreich Aldmark',k:'Aldmark',cap:'Eichenhain',town:null,crest:{bg:'#2f6b34',fg:'#f2efe6',s:'stag'},d:'Grüne Wiesen, alte Eichen und eine Burg auf dem Hügel. Hier ehrt man Wort und Handschlag – doch die Asche hat auch Aldmark erreicht.'},
 saharim:{n:'Oasenreich Saharim',k:'Saharim',cap:'Sandfeste',town:'sand',crest:{bg:'#c8892c',fg:'#fff2b0',s:'sun'},d:'Weiße Mauern, kostbare Brunnen und Karawanen, die alles kennen. Wer Wasser hat, hat Macht.'},
 morhaven:{n:'Schattenreich Morhaven',k:'Morhaven',cap:'Schwarzwall',town:'schwarz',crest:{bg:'#17151a',fg:'#b3262b',s:'raven'},d:'Dunkle Wälder, Dornen und eine Königin, über die man nur flüstert. Wer hier aufwächst, lernt früh zu schweigen.'}};
G.REALMS=REALMS;
const TREALM={palm:'saharim',dorn:'morhaven',sand:'saharim',schwarz:'morhaven',glut:'aldmark',moor:'aldmark'};
// v52 Weltwechsel: in der Saharim-Welt ist die große Hauptstadt Sandfeste, das kleine Eichenhain liegt im Südosten
const HOMEK=SAH?'saharim':MOR?'morhaven':'aldmark';G.HOMEK=HOMEK;if(MOR){const st=TOWNS.find(t=>t.id==='schwarz');st.name='Eichenhain';st.gnd='forest';delete st.hostile;st.realm='Aldmark';TREALM.schwarz='aldmark';REALMS.morhaven.town=null;REALMS.aldmark.town='schwarz';}if(SAH){const st=TOWNS.find(t=>t.id==='sand');st.name='Eichenhain';st.gnd='forest';TREALM.sand='aldmark';REALMS.saharim.town=null;REALMS.aldmark.town='sand';}
const realmOfTown=t=>t?(TREALM[t.id]||null):'aldmark';G.realmOfTown=realmOfTown;
const repStart=r=>({aldmark:{aldmark:60,saharim:0,morhaven:-60},morhaven:{aldmark:-40,saharim:0,morhaven:60}})[r]||{aldmark:0,saharim:0,morhaven:0};
const REP=()=>{if(!P.rep){P.rep=Object.assign({},repStart(P.realm||'aldmark'));if(G.pastStep){if(G.pastStep('sand1'))P.rep.saharim+=20;if(G.pastStep('sand2'))P.rep.saharim+=15;}}return P.rep;};
// Wappen zeichnen (Schild mit Wappentier)
G.drawCrest=(g,k,x,y,w)=>{const c=REALMS[k].crest,h=w*1.2;g.save();g.translate(x,y);const sh=()=>{g.beginPath();g.moveTo(-w/2,-h/2);g.lineTo(w/2,-h/2);g.lineTo(w/2,h*.05);g.quadraticCurveTo(w/2,h*.38,0,h/2);g.quadraticCurveTo(-w/2,h*.38,-w/2,h*.05);g.closePath();};
 sh();const gr=g.createLinearGradient(0,-h/2,0,h/2);gr.addColorStop(0,c.bg);gr.addColorStop(1,'#00000055');g.fillStyle=c.bg;g.fill();g.fillStyle=gr;g.fill();g.save();sh();g.clip();g.fillStyle=c.fg;g.strokeStyle=c.fg;const u=w/100;
 if(c.s==='stag'){g.beginPath();g.ellipse(0,8*u,13*u,20*u,0,0,7);g.fill();g.beginPath();g.ellipse(0,26*u,8*u,7*u,0,0,7);g.fill();g.beginPath();g.ellipse(-15*u,-6*u,7*u,4*u,-.5,0,7);g.ellipse(15*u,-6*u,7*u,4*u,.5,0,7);g.fill();g.lineWidth=4*u;g.lineCap='round';for(const sx of [-1,1]){g.beginPath();g.moveTo(sx*6*u,-8*u);g.quadraticCurveTo(sx*20*u,-28*u,sx*16*u,-44*u);g.stroke();g.beginPath();g.moveTo(sx*13*u,-22*u);g.lineTo(sx*28*u,-30*u);g.moveTo(sx*16*u,-34*u);g.lineTo(sx*8*u,-46*u);g.moveTo(sx*17*u,-30*u);g.lineTo(sx*32*u,-42*u);g.stroke();}g.fillStyle=c.bg;g.beginPath();g.arc(-5*u,6*u,2.2*u,0,7);g.arc(5*u,6*u,2.2*u,0,7);g.fill();}
 else if(c.s==='sun'){g.beginPath();g.arc(0,-6*u,16*u,0,7);g.fill();g.lineWidth=3.5*u;for(let i=0;i<12;i++){const a=i/12*6.283;g.beginPath();g.moveTo(Math.cos(a)*21*u,-6*u+Math.sin(a)*21*u);g.lineTo(Math.cos(a)*31*u,-6*u+Math.sin(a)*31*u);g.stroke();}g.fillStyle='#8a5216';g.beginPath();g.moveTo(-60*u,40*u);g.quadraticCurveTo(-25*u,12*u,8*u,30*u);g.quadraticCurveTo(30*u,16*u,60*u,28*u);g.lineTo(60*u,70*u);g.lineTo(-60*u,70*u);g.fill();g.fillStyle='#b87a2a';g.beginPath();g.moveTo(-60*u,50*u);g.quadraticCurveTo(-10*u,32*u,60*u,46*u);g.lineTo(60*u,70*u);g.lineTo(-60*u,70*u);g.fill();}
 else{g.beginPath();g.ellipse(4*u,10*u,22*u,13*u,-.25,0,7);g.fill();g.beginPath();g.arc(-17*u,-6*u,10*u,0,7);g.fill();g.beginPath();g.moveTo(-26*u,-8*u);g.lineTo(-40*u,-3*u);g.lineTo(-25*u,-1*u);g.fill();g.beginPath();g.moveTo(-2*u,4*u);g.quadraticCurveTo(18*u,-34*u,40*u,-30*u);g.quadraticCurveTo(30*u,-10*u,26*u,6*u);g.fill();g.beginPath();g.moveTo(22*u,16*u);g.lineTo(40*u,30*u);g.lineTo(34*u,18*u);g.lineTo(44*u,22*u);g.lineTo(26*u,8*u);g.fill();g.lineWidth=3*u;g.beginPath();g.moveTo(-2*u,22*u);g.lineTo(-6*u,36*u);g.moveTo(8*u,22*u);g.lineTo(8*u,36*u);g.stroke();g.fillStyle='#ffd54a';g.beginPath();g.arc(-19*u,-8*u,2.2*u,0,7);g.fill();}
 g.restore();sh();g.lineWidth=Math.max(2,w*.05);g.strokeStyle='#d8b24a';g.stroke();g.lineWidth=1;g.strokeStyle='rgba(0,0,0,.5)';g.stroke();g.restore();};
const stance=v=>v>=25?'Verbündet':v<=-25?'Feindlich':'Neutral';G.stance=k=>stance(REP()[k]||0);
G.repAdd=(k,d,why)=>{const r=REP(),o=r[k]||0;r[k]=Math.max(-100,Math.min(100,o+d));if(stance(o)!==stance(r[k]))G.toast(`⚜ ${REALMS[k].n} ist dir jetzt ${stance(r[k]).toLowerCase()} gesinnt${why?' – '+why:''}.`,stance(r[k])==='Feindlich'?'#ff8a80':'#9be7a0',true);};
G.repList=()=>Object.keys(REALMS).map(k=>({k,n:REALMS[k].n,st:stance(REP()[k]||0),v:REP()[k]||0,own:k===(P.realm||'aldmark')}));
const townHostile=t=>{if(!t||!t.hostile)return false;if(G.P&&G.pastStep&&G.pastStep('dorn'))return false;const rk=realmOfTown(t);return !rk||!G.P||(REP()[rk]||0)<=-25;};G.townHostile=townHostile;
// Orte nach Kartenfeldern (je 32x32) einsortiert, damit die Suche nicht mit der Zahl der Orte langsamer wird
let ortNetz=null,ortN=0;const orteBei=(x,y)=>{if(!ortNetz||ortN!==TOWNS.length){ortNetz=new Map();ortN=TOWNS.length;for(const t of TOWNS)for(let j=Math.floor((t.y-t.r-16)/32);j<=Math.floor((t.y+t.r+16)/32);j++)for(let i=Math.floor((t.x-t.r-16)/32);i<=Math.floor((t.x+t.r+16)/32);i++){const k=j*4096+i;if(!ortNetz.has(k))ortNetz.set(k,[]);ortNetz.get(k).push(t);}}return ortNetz.get(Math.floor(y/32)*4096+Math.floor(x/32))||[];};
const townAt=(x,y)=>orteBei(x,y).find(t=>t.see?SEE.tief(x-t.x+.5,y-t.y+.5)<4:Math.hypot(x-t.x,y-t.y)<t.r+.5);
G.SUMMIT={x:116,y:76,r:10};
const CANYON=[[428,904],[490,932],[556,940],[620,934],[690,956],[768,940]];
function segD(px,py,P){let best=1e9,bu=0,bi=0;for(let i=0;i<P.length-1;i++){const [ax,ay]=P[i],[bx,by]=P[i+1];const dx=bx-ax,dy=by-ay,L2=dx*dx+dy*dy;let u=((px-ax)*dx+(py-ay)*dy)/L2;u=clamp(u,0,1);const d=Math.hypot(px-ax-dx*u,py-ay-dy*u);if(d<best){best=d;bu=u;bi=i;}}return [best,bi+bu];}
const canyonW=(x,y)=>{const n=noise(x/9,y/9,611);return 3.2+n*1.6;};
function biomeRaw(x,y){const d=cV(x,y);if(d<BR)return'village';const mx=x+(noise(x/70,y/70,405)-.5)*70;if(mx>1180)return'mist';
 const wx=x+(noise(x/110,y/110,401)-.5)*160+(noise(x/28,y/28,403)-.5)*36,wy=y+(noise(x/110,y/110,402)-.5)*160+(noise(x/28,y/28,404)-.5)*36;
 if(wy<300||y<264){if(wx<472)return'winter';if(wx<600)return'peaks';return'ash';}
 if(wy>884||y>924){if(wx<444)return'dark';if(wx<744)return'waste';return'desert';}
 if(wx<304)return'swamp';if(wx>864)return'forest';return'meadow';}
// v23 (Ladezeit): gleiche Berechnung wie biomeRaw, aber Gitterwerte des Rauschens werden zwischengespeichert (identisches Ergebnis, viel schneller)
// mkNC(s) = noise(x,y,s) mit gemerkter Gitterzelle: gleiches Ergebnis, schneller beim zeilenweisen Durchgehen
const mkNC=s=>{let lx=1e9,ly=1e9,a=0,b=0,c=0,d=0;return(x,y)=>{const xi=Math.floor(x),yi=Math.floor(y);if(xi!==lx||yi!==ly){lx=xi;ly=yi;a=h2(xi,yi,s);b=h2(xi+1,yi,s);c=h2(xi,yi+1,s);d=h2(xi+1,yi+1,s);}const xf=x-xi,yf=y-yi,u=xf*xf*(3-2*xf),v=yf*yf*(3-2*yf);return a+(b-a)*u+(c-a)*v+(a-b-c+d)*u*v;};};
function landschaften(){
(()=>{
 const n405=mkNC(405),n401=mkNC(401),n403=mkNC(403),n402=mkNC(402),n404=mkNC(404),BI={};BNAMES.forEach((n,i)=>BI[n]=i);
 // Das Rauschen verschiebt x und y um höchstens 98 Felder (mx um 35): Gerechnet wird es nur dort, wo eine Grenze in Reichweite liegt. Ergebnis wie biomeRaw
 const nah=(v,a,b)=>Math.abs(v-a)<99||Math.abs(v-b)<99;
 for(let y=0;y<H;y++){const wyN=y>=264&&y<399||y>785&&y<=924,drin=Math.abs(y-VCY)<CR+12;for(let x=0;x<WW;x++){let r;if(drin&&Math.abs(x-VCX)<CR+12&&cV(x,y)<BR)r='village';else if(x>1144&&x+(n405(x/70,y/70)-.5)*70>1180)r='mist';else{
  const wy=wyN?y+(n402(x/110,y/110)-.5)*160+(n404(x/28,y/28)-.5)*36:y,z=wy<300||y<264?0:wy>884||y>924?2:1;
  const wx=(z===0?nah(x,472,600):z===2?nah(x,444,744):nah(x,304,864))?x+(n401(x/110,y/110)-.5)*160+(n403(x/28,y/28)-.5)*36:x;
  if(z===0)r=wx<472?'winter':wx<600?'peaks':'ash';else if(z===2)r=wx<444?'dark':wx<744?'waste':'desert';else r=wx<304?'swamp':wx>864?'forest':'meadow';}BIO[y*WW+x]=BI[r];}}})();
// v23 (Ladezeit): Glättung mit gleitendem Fenster statt 7×7-Zählung pro Feld – identisches Ergebnis
(()=>{const vi=BNAMES.indexOf('village'),NB=BNAMES.length;for(let it=0;it<2;it++){const src=BIO.slice();const col=new Int16Array(WW*NB),win=new Int16Array(NB),lauf=new Uint8Array(WW),letzt=new Uint8Array(WW).fill(255);// lauf = wie viele Felder übereinander gleich sind; ab 7 ist die ganze Spalte des Fensters einfarbig (rein = einfarbig, Farbe in letzt)
 const addRow=(yy,s1)=>{if(yy<0||yy>=H){if(s1>0)lauf.fill(0);return;}const o=yy*WW;for(let x=0;x<WW;x++){const b=src[o+x];if(b!==vi)col[x*NB+b]+=s1;if(s1>0){if(b===letzt[x]&&b!==vi){if(lauf[x]<7)lauf[x]++;}else{letzt[x]=b;lauf[x]=1;}}}};
 for(let yy=0;yy<=3;yy++)addRow(yy,1);
 for(let y=0;y<H;y++){if(y>0){addRow(y+3,1);addRow(y-4,-1);}win.fill(0);let tot=0;for(let x=0;x<=3&&x<WW;x++)for(let k=0;k<NB;k++){win[k]+=col[x*NB+k];tot+=col[x*NB+k];}
  for(let x=0;x<WW;x++){if(x>0){const xa=x+3,xr=x-4;if(xa<WW&&xr>=0&&lauf[xa]===7&&lauf[xr]===7){if(letzt[xa]!==letzt[xr]){win[letzt[xa]]+=7;win[letzt[xr]]-=7;}}else{if(xa<WW)for(let k=0;k<NB;k++){const v=col[xa*NB+k];win[k]+=v;tot+=v;}if(xr>=0)for(let k=0;k<NB;k++){const v=col[xr*NB+k];win[k]-=v;tot-=v;}}}
   const c=src[y*WW+x];if(c===vi)continue;let bb=c,bn=win[c];if(bn*2>tot){BIO[y*WW+x]=c;continue;}for(let k=0;k<NB;k++)if(win[k]>bn){bn=win[k];bb=k;}BIO[y*WW+x]=bb;}}}})();
// v52 Weltwechsel (Saharim): die Wiesen rund um die Hauptstadt werden zu Goldenen Dünen, rund um das kleine Eichenhain (früher Sandfeste) wächst grünes Land
if(SAH){const mi=BNAMES.indexOf('meadow'),di=BNAMES.indexOf('dune'),ei=BNAMES.indexOf('desert');for(let i=0;i<BIO.length;i++)if(BIO[i]===mi)BIO[i]=di;
 const ex=940,ey=1010;for(let y=ey-60;y<=ey+60;y++)for(let x=ex-60;x<=ex+60;x++){if(x<0||y<0||x>=WW||y>=H)continue;const i=y*WW+x;if(BIO[i]!==ei)continue;const d=Math.hypot(x-ex,y-ey)+(noise(x/14,y/14,771)-.5)*16;if(d<44)BIO[i]=mi;}}
// v57 Weltwechsel (Morhaven): die Wiesen werden zur düsteren Aschenheide, rund um das kleine Eichenhain (früher Schwarzwall) wächst grünes Land
if(MOR){const mi=BNAMES.indexOf('meadow'),hi=BNAMES.indexOf('heath'),di=BNAMES.indexOf('dark');for(let i=0;i<BIO.length;i++)if(BIO[i]===mi)BIO[i]=hi;
 const {x:ex,y:ey}=TOWNS.find(t=>t.id==='schwarz');for(let y=ey-60;y<=ey+60;y++)for(let x=ex-60;x<=ex+60;x++){if(x<0||y<0||x>=WW||y>=H)continue;const i=y*WW+x;if(BIO[i]!==di)continue;const d=Math.hypot(x-ex,y-ey)+(noise(x/14,y/14,771)-.5)*16;if(d<44)BIO[i]=mi;}}
// v147: Waldheim liegt am Waldrand, der Finsterwald reicht dort bis um das Dorf herum
{const fi=BNAMES.indexOf('forest'),frei=new Set(['meadow','dune','heath'].map(n=>BNAMES.indexOf(n))),{x:ex,y:ey}=TOWNS.find(t=>t.id==='wald');for(let y=ey-60;y<=ey+60;y++)for(let x=ex-60;x<=ex+60;x++){const i=y*WW+x;if(frei.has(BIO[i])&&Math.hypot(x-ex,y-ey)+(noise(x/16,y/16,773)-.5)*20<48)BIO[i]=fi;}}
}
teil('bio',kennung(landschaften,mkNC,noise,h2,cV,WORLD,TOWNS.map(t=>[t.x,t.y]),[WW,H,VCX,VCY,RV,STADT,BR].concat(SEEH?[SEE.sum,String(SEE.tief)]:[]),BNAMES),BIO,landschaften);
function biome(x,y){x=Math.floor(x);y=Math.floor(y);if(x>=WW)return'interior';if(x<0||y<0||y>=H)return'waste';return BNAMES[BIO[y*WW+x]];}
const BL={heath:'m',dune:'m',meadow:'m',forest:'f',swamp:'s',waste:'w',winter:'i',ash:'a',village:'v',interior:'x',dark:'d',desert:'e',peaks:'p',mist:'n'};
// Gegnerstufe: wächst mit der Entfernung zum Dorf (Stufe 1 bis 40), je Region etwas verschoben
const ZOFF={heath:-1,dune:-1,meadow:-1,forest:0,swamp:0,waste:1,winter:1,peaks:2,dark:1,desert:-4,ash:0,mist:0},ZMIN={heath:1,dune:1,meadow:1,forest:6,swamp:8,waste:12,winter:14,peaks:18,dark:16,desert:16,ash:20,mist:30},ZMAX={heath:16,dune:16,meadow:16,forest:30,swamp:28,waste:30,winter:36,peaks:38,dark:32,desert:36,ash:39,mist:40};
function zoneLevelOld(x,y){if(x>=WW)return G.room&&G.room.dungeon?oldOfNew(G.room.lvl):0;const b=biome(x,y);if(b==='village'||townAt(x,y))return 0;const base=1+Math.max(0,dV(x,y)-70)/16.5;return clamp(Math.round(base+ZOFF[b]),ZMIN[b],ZMAX[b]);}
// v45: Stufen bis 80 – jede Region hat ihren eigenen Bereich, innerhalb der Region wächst die Stufe mit der Entfernung zum Dorf
const NZ={heath:[1,10],dune:[1,10],meadow:[1,10],swamp:[8,18],waste:[14,24],ash:[19,30],forest:[24,38],desert:[36,48],winter:[44,54],peaks:[50,60],dark:[52,64],mist:[68,80]};if(SAH){NZ.meadow=[38,46];ZOFF.meadow=ZOFF.desert;ZMIN.meadow=ZMIN.desert;ZMAX.meadow=ZMAX.desert;}if(MOR){NZ.meadow=[52,62];ZOFF.meadow=ZOFF.dark;ZMIN.meadow=ZMIN.dark;ZMAX.meadow=ZMAX.dark;}G.NZ=NZ;
let ZD=null;function zdInit(){ZD={};for(let y=2;y<H;y+=6)for(let x=2;x<WW;x+=6){const b=biome(x,y);if(!NZ[b])continue;(ZD[b]=ZD[b]||[]).push(dV(x,y));}for(const b in ZD)ZD[b].sort((a,c)=>a-c);}
function zPct(b,d){const A=ZD[b];if(!A||!A.length)return 0;let lo=0,hi=A.length;while(lo<hi){const m=(lo+hi)>>1;if(A[m]<d)lo=m+1;else hi=m;}return lo/A.length;}
function zoneLevel(x,y){if(x>=WW)return G.room&&G.room.dungeon?G.room.lvl:0;const b=biome(x,y);if(b==='village'||townAt(x,y))return 0;const z=NZ[b];if(!z)return 1;if(!ZD)zdInit();return Math.round(z[0]+zPct(b,dV(x,y))*(z[1]-z[0]));}
// neue Stufe -> Stufe der alten Kurve (für die Auswahl der Gegnerarten)
function oldOfNew(l){return l<=10?l:Math.round(10+(l-10)*30/70);}
G.zoneLevel=zoneLevel;G.biomeRange=b=>NZ[b];
const ZN={heath:'Schwarzmoor',dune:'Goldene Dünen',mist:'Nebellande',interior:'Innenraum',village:SAH?'Sandfeste':MOR?'Schwarzwall':'Eichenhain',meadow:'Sonnenwiesen',forest:'Finsterwald',swamp:'Nebelmoor',waste:'Steinöde',winter:'Frostlande',ash:'Aschenberge',dark:'Schattenwald',desert:'Sengende Dünen',peaks:'Graukamm-Gebirge'};
const GC={heath:'#3e4a36',dune:'#d9c38c',mist:'#4f4a63',interior:'#3a2a1a',village:SAH?'#cdb27a':MOR?'#4a5442':'#64933f',meadow:'#5f9440',forest:'#43742f',swamp:'#4a5e3c',waste:'#8a7b5c',winter:'#e8eef4',ash:'#4a3f3c',dark:'#2e4630',desert:'#d6c086',peaks:'#77786f'};
const CASTLE=STADT?{x0:VCX-24,y0:VCY-93,x1:VCX+24,y1:VCY-50}:SAH?{x0:VCX+20,y0:VCY-11,x1:VCX+42,y1:VCY+11}:{x0:VCX-22,y0:VCY-90,x1:VCX+22,y1:VCY-54};
const inCastle=(x,y)=>x>=CASTLE.x0&&x<=CASTLE.x1&&y>=CASTLE.y0&&y<=CASTLE.y1;
// Zweite Burg auf der Karte: die Dornenburg, wenn Schwarzwall Nachbarreich ist
const BURG2=SEEO?{x0:SX-22,y0:SY-90,x1:SX+22,y1:SY-54,mx:SX}:null,inBurg2=(x,y)=>!!BURG2&&x>=BURG2.x0&&x<=BURG2.x1&&y>=BURG2.y0&&y<=BURG2.y1;
const HILL=SAH?{x:VCX+31,y:VCY,r:13,h:.9}:MOR?{x:VCX,y:VCY-72,r:32,h:0}:STADT?{x:VCX,y:VCY-72,r:32,h:4.2}:{x:VCX,y:VCY-29,r:21,h:3.2};
const CAMP={x:960,y:410},CRYPT={x:124,y:796},LAIR={x:1000,y:116},BANDITS={x:814,y:448},ASHVALE={x:744,y:412},RAUB={x:660,y:524},HUNT={x:900,y:852},LEGION={x:442,y:988},CITADEL={x:1226,y:758};
const V=(dx,dy)=>[VCX+dx,VCY+dy];
const BUILD=[
 {id:'bakery',kind:'house',x:-15,y:-10,w:5,h:3,roof:'#a0522d',name:'Bäckerei',sign:'🥖',annex:'oven'},
 {id:'smith',kind:'house',x:10,y:-10,w:5,h:3,roof:'#59606b',name:'Schmiede',sign:'⚒️',chimney:1,annex:'forge'},
 {id:'healer',kind:'house',x:16,y:-5,w:3,h:2,roof:'#6b8e23',name:'Heilerin',sign:'🌿',annex:'garden'},
 {id:'tavern',kind:'house',x:-17,y:3,w:6,h:3,roof:'#8b3a3a',name:'Taverne',sign:'🍺',chimney:1,annex:'barrels'},
 {id:'guard',kind:'house',x:10,y:3,w:5,h:3,roof:'#4a5a7a',name:'Wache',sign:'🛡️',annex:'rack'},
 {id:'chapel',kind:'chapel',x:5,y:10,w:4,h:4,roof:'#5a4a6a',name:'Kapelle',sign:'🔔'},
 {id:'market',kind:'stall',x:-8,y:9,w:3,h:2,roof:'#c0392b',name:'Markt',sign:'⚖️'},
 {id:'h1',kind:'house',x:-20,y:-6,w:4,h:3,roof:'#8a5a3a',annex:'woodpile'},
 {id:'h2',kind:'house',x:-10,y:16,w:4,h:3,roof:'#7a4a2a',annex:'garden'},
 {id:'h3',kind:'house',x:12,y:12,w:4,h:3,roof:'#6a5a3a',annex:'woodpile'},
 {id:'h4',kind:'house',x:16,y:5,w:4,h:3,roof:'#8a3a2a',chimney:1},
 {id:'mill',kind:'mill',x:-18,y:9,w:2,h:2,roof:'#7a4a2a',name:'Mühle'},
 {id:'farm',kind:'house',x:-31,y:5,w:5,h:3,roof:'#9a6a3a',name:'Hof Jorg',annex:'pen'},
 {id:'barn',kind:'barn',x:-31,y:11,w:4,h:3,roof:'#8a2a1a',name:'Scheune'},
 {id:'stable',kind:'barn',x:22,y:12,w:5,h:3,roof:'#6a4a2a',name:'Stallungen'},
 {id:'h5',kind:'house',x:-27,y:-15,w:4,h:3,roof:'#7a5a3a',annex:'woodpile'},
 {id:'h6',kind:'house',x:-6,y:24,w:4,h:3,roof:'#8a4a2a',annex:'garden'},
 {id:'h7',kind:'house',x:9,y:23,w:4,h:3,roof:'#6a4a3a',chimney:1},
 {id:'h8',kind:'house',x:20,y:-15,w:4,h:3,roof:'#7a3a2a',name:'Alchemist',sign:'⚗️',annex:'garden'},
 {id:'h9',kind:'house',x:-22,y:19,w:4,h:3,roof:'#5a4a3a',annex:'woodpile'},
 {id:'keep',kind:'keep',x:-7,y:-39,w:14,h:7,roof:'#555b66',name:'Burg Eichenhain',sign:'🏰'},
 {id:'cbarr',kind:'house',x:-12,y:-28,w:4,h:3,roof:'#4a5060',name:'Kaserne',annex:'rack'},
 {id:'cstab',kind:'barn',x:8,y:-28,w:4,h:3,roof:'#4a5060',name:'Burgstall'},
 // v22: größeres Eichenhain – Casino, Handwerkshof, Trankladen, neue Wohnhäuser
 {id:'casino',kind:'house',x:28,y:-6,w:8,h:4,roof:'#6a1a4a',name:'Casino „Goldene Krone“',sign:'🎰',chimney:1,status:3},
 {id:'cas1',kind:'house',x:32,y:4,w:4,h:3,roof:'#5a2a4a',name:'Villa Fortunato',status:3,annex:'garden'},
 {id:'cas2',kind:'house',x:30,y:-11,w:3,h:3,roof:'#4a2a3a',name:'Haus Kasimir',status:2},
 {id:'cas3',kind:'house',x:30,y:10,w:3,h:3,roof:'#6a3a4a',name:'Haus Bella',status:2},
 {id:'werk',kind:'house',x:-14,y:30,w:9,h:4,roof:'#7a5a2a',name:'Handwerkshof',sign:'🪚',chimney:1,status:2},
 {id:'trank',kind:'house',x:4,y:30,w:4,h:3,roof:'#3a6a5a',name:'Trankladen',sign:'🧪',annex:'garden',status:2},
 {id:'h10',kind:'house',x:14,y:28,w:4,h:3,roof:'#6a4a4a',name:'Pfarrhaus',status:1},
 {id:'h11',kind:'house',x:-24,y:26,w:4,h:3,roof:'#7a4a2a',annex:'garden',status:1},
 {id:'h12',kind:'house',x:34,y:16,w:4,h:3,roof:'#5a4a3a',annex:'woodpile',status:2},
];
// v52: Sandfeste hat einen eigenen Stadtplan – Basar in der Mitte, Palast im Osten
const SLAY={keep:[24,-6],cbarr:[23,5],cstab:[34,5],market:[-6,-5],bakery:[-12,-8],smith:[-10,4],healer:[5,-8],guard:[12,-6],tavern:[6,5],chapel:[-5,12],h1:[-19,4],h2:[-14,12],h3:[6,13],h4:[12,10],mill:[-26,-6],farm:[-34,7],barn:[-30,14],stable:[4,20],h5:[-22,-16],h6:[-8,22],h7:[12,18],h8:[-12,-16],h9:[-22,20],casino:[-12,-28],cas1:[5,-28],cas2:[-18,-24],cas3:[10,-22],werk:[-26,26],trank:[16,-14],h10:[-6,30],h11:[12,28],h12:[24,18]};
const SNAME={keep:'Palast von Sandfeste',chapel:'Wassertempel',casino:'Casino „Goldene Sonne“',tavern:'Karawanserei',market:'Basar',stable:'Kamelstall',cstab:'Palaststall',cbarr:'Palastwache',farm:'Dattelhof',barn:'Speicher',mill:'Ölmühle',h10:'Haus des Priesters'};
if(SAH)BUILD.forEach(b=>{b.ox=b.x;b.oy=b.y;const L=SLAY[b.id];if(L){b.x=L[0];b.y=L[1];}if(SNAME[b.id])b.name=SNAME[b.id];b.sah=1;});
// v57: Schwarzwall (Morhaven) – eigener Stadtplan rund um den Galgenplatz, dunkle Steinhäuser, die Dornenburg im Norden
const MNAME={keep:'Dornenburg',chapel:'Rabenkapelle',casino:'Spielhölle „Schwarze Sieben“',tavern:'Schenke „Zum Gehenkten“',market:'Schattenmarkt',stable:'Rappenstall',cstab:'Burgstall',cbarr:'Kaserne der Dornengarde',farm:'Krähenhof',barn:'Scheune',mill:'Knochenmühle',guard:'Wachhaus',smith:'Schwarzschmiede',healer:'Haus der Pestärztin',trank:'Giftküche',werk:'Sargtischlerei',h10:'Haus des Totengräbers',bakery:'Bäckerei'};
const MROOF=['#2a2a32','#33282c','#2c3030','#3a2e2a','#282430'];
if(MOR)BUILD.forEach((b,i)=>{b.ox=b.x;b.oy=b.y;b.ow=b.w;b.oh=b.h;const L=MHAUS[b.id];if(L){[b.x,b.y,b.w,b.h]=L;if(L[4]>1){b.hoch=L[4];b.giebel=L[5];}if(b.annex&&!/^forge$/.test(b.annex))b.annex=null;if(b.id==='chapel')b.gross=19;b.see=!/^(keep|cbarr|cstab)$/.test(b.id);}if(MNAME[b.id])b.name=MNAME[b.id];b.mor=1;b.roof=MROOF[i%MROOF.length];b.stone=b.see?0:1;});
if(MOR){MKUL.forEach((k,i)=>BUILD.push({id:'kul'+i,kind:'house',kulisse:1,see:true,x:k[0],y:k[1],w:k[2],h:k[3],hoch:k[4]>1?k[4]:0,giebel:k[5],roof:MROOF[(i*3+k[0]&7)%MROOF.length],status:1,mor:1}));MSTAND.forEach((k,i)=>BUILD.push({id:'stand'+i,kind:'stall',kulisse:1,see:true,mor:1,x:k[0],y:k[1],w:3,h:2,roof:k[2]}));}
// Eichenhain als gewachsene Stadt. ELAY: begehbare Häuser außen so groß wie innen (x, y, Breite, Tiefe, Stockwerke, Giebel zur Straße), vom Brunnen aus gezählt. EFELD: Felder, Beete, Mühle.
// EKUL: Häuser als Kulisse (kein Innenraum, Tür bleibt zu): x, y, Breite, Tiefe, Stockwerke, Giebel zur Straße, Dach. ESTAND: Marktstände.
const ELAY={chapel:[10,-1,12,20],werk:[-26,28,24,11,2,0],h4:[7,32,24,13,2,0],casino:[29,-16,22,13,3,0],tavern:[-48,-20,20,12,3,0],stable:[57,41,11,7],cas1:[59,-30,11,7,3,0],h12:[54,14,9,6,2,0],barn:[-73,31,9,6],cas2:[66,-9,8,6,3,0],cas3:[78,-11,8,6,3,0],bakery:[-38,13,8,6,2,0],smith:[-63,-32,8,6,2,0],guard:[-3,74,8,6,3,0],h1:[-36,-37,8,6,3,0],h2:[-42,46,8,6,2,0],h3:[37,15,8,6,3,0],h5:[-68,-43,8,6,2,0],h6:[-18,47,8,6,2,0],h7:[10,51,8,6,2,1],h8:[38,-31,8,6,3,0],h9:[-64,32,8,6,2,0],trank:[11,-31,8,6,3,0],h10:[31,37,8,6,2,1],h11:[-64,44,8,6,2,0],farm:[-88,15,8,6,2,0],healer:[30,18,6,5,2,1],keep:[-18,-91,36,24],cbarr:[-21,-62,10,7,2,0],cstab:[9,-62,11,7]},EFELD={feld1:[-87,9,7,5],kraut:[-94,9,5,4],feld2:[-69,8,5,4],muehle:[-79,35,2,2],beet1:[32,15,4,2],beet2:[-63,29,5,2]};
const EKUL=[[-48,46,5,6,3,1,"#7a4a2a"],[-27,46,6,8,2,1,"#7d3f2a"],[18,52,5,6,3,1,"#6f4a34"],[29,49,8,7,2,0,"#8a4a2e"],[37,48,6,6,2,1,"#8a5238"],[-69,54,6,6,3,1,"#6a3f30"],[-63,55,6,6,2,1,"#7a4a2a"],[-52,57,7,6,3,0,"#7d3f2a"],[-45,58,8,7,2,0,"#6f4a34"],[-37,60,5,7,2,1,"#8a4a2e"],[-22,59,6,8,3,1,"#8a5238"],[-16,61,7,6,2,0,"#6a3f30"],[1,62,6,6,3,1,"#7a4a2a"],[7,62,6,7,2,1,"#7d3f2a"],[13,63,6,6,2,1,"#6f4a34"],[24,63,7,6,3,0,"#8a4a2e"],[32,61,8,6,2,0,"#8a5238"],[49,56,7,6,3,0,"#6a3f30"],[56,54,6,6,2,1,"#7a4a2a"],[62,53,6,7,2,1,"#7d3f2a"],[68,54,6,6,3,1,"#6f4a34"],[-65,66,7,6,2,0,"#8a4a2e"],[-52,69,8,6,3,0,"#8a5238"],[-44,72,6,6,2,1,"#6a3f30"],[-38,72,9,7,2,0,"#7a4a2a"],[-29,73,6,8,3,1,"#7d3f2a"],[-19,75,6,6,2,1,"#6f4a34"],[5,74,6,6,3,1,"#8a4a2e"],[11,74,6,6,2,1,"#8a5238"],[21,74,5,6,2,1,"#6a3f30"],[26,74,6,6,3,1,"#7a4a2a"],[32,73,5,6,2,1,"#7d3f2a"],[37,71,5,7,3,1,"#6f4a34"],[42,70,6,6,2,1,"#8a4a2e"],[53,67,5,6,2,1,"#8a5238"],[6,51,4,6,3,1,"#6a3f30"],[-32,61,5,6,2,1,"#7a4a2a"],[40,59,5,6,3,1,"#7d3f2a"],[58,67,4,6,2,1,"#6f4a34"],[-60,-70,6,7,2,1,"#7a4a2a"],[28,-71,7,6,2,0,"#7d3f2a"],[36,-69,5,6,3,1,"#6f4a34"],[41,-68,6,7,3,0,"#8a4a2e"],[51,-66,6,7,2,1,"#8a5238"],[-68,-55,6,6,3,1,"#6a3f30"],[-62,-57,6,6,2,1,"#7a4a2a"],[34,-57,6,6,3,1,"#7d3f2a"],[40,-56,6,7,2,1,"#6f4a34"],[50,-54,8,7,2,0,"#8a4a2e"],[58,-53,5,6,3,0,"#8a5238"],[63,-54,8,6,3,0,"#6a3f30"],[-78,-40,6,6,3,1,"#7a4a2a"],[-60,-45,5,6,3,1,"#7d3f2a"],[-51,-48,6,6,2,1,"#6f4a34"],[-45,-50,6,7,3,1,"#8a4a2e"],[9,-46,8,6,2,0,"#8a5238"],[34,-44,9,6,3,0,"#6a3f30"],[43,-43,5,7,2,1,"#7a4a2a"],[54,-42,9,8,3,0,"#7d3f2a"],[63,-42,6,7,2,0,"#6f4a34"],[69,-44,5,8,3,1,"#8a4a2e"],[74,-45,5,7,3,1,"#8a5238"],[-87,-29,5,7,2,1,"#6a3f30"],[-77,-29,5,8,3,1,"#7a4a2a"],[-72,-29,5,7,3,1,"#7d3f2a"],[-50,-36,7,6,3,0,"#6f4a34"],[-43,-37,6,6,3,1,"#8a4a2e"],[-28,-37,5,6,2,1,"#8a5238"],[-17,-35,8,6,3,0,"#6a3f30"],[-9,-36,8,8,2,0,"#7a4a2a"],[22,-31,7,6,2,0,"#7d3f2a"],[29,-32,7,7,3,0,"#6f4a34"],[46,-30,5,7,3,1,"#8a4a2e"],[70,-31,6,7,3,1,"#8a5238"],[-94,-11,7,8,2,0,"#6a3f30"],[-87,-9,8,6,3,0,"#7a4a2a"],[-70,-10,9,8,2,0,"#7d3f2a"],[-61,-12,9,8,3,0,"#6f4a34"],[-17,-20,6,6,3,1,"#8a4a2e"],[-11,-22,6,8,3,1,"#8a5238"],[7,-21,5,6,2,1,"#6a3f30"],[20,-9,5,7,3,0,"#7a4a2a"],[58,-8,5,6,2,1,"#7d3f2a"],[86,-11,6,7,3,1,"#6f4a34"],[-94,14,6,8,3,1,"#8a4a2e"],[-71,13,8,8,2,0,"#8a5238"],[-63,15,6,6,3,1,"#6a3f30"],[-57,13,6,8,3,1,"#7a4a2a"],[-30,12,5,7,3,0,"#7d3f2a"],[45,15,6,6,3,1,"#6f4a34"],[63,14,6,7,2,0,"#8a4a2e"],[76,13,6,8,3,1,"#8a5238"],[82,15,7,6,3,0,"#6a3f30"],[89,13,5,7,2,1,"#7a4a2a"],[-89,30,9,8,2,0,"#7d3f2a"],[-56,33,6,6,2,1,"#6f4a34"],[-46,33,8,6,2,0,"#8a4a2e"],[-38,33,5,6,2,1,"#8a5238"],[42,34,5,6,3,1,"#6a3f30"],[53,31,6,6,3,0,"#7a4a2a"],[59,29,6,8,2,1,"#7d3f2a"],[72,31,6,6,2,1,"#6f4a34"],[78,32,5,6,2,1,"#8a4a2e"],[-73,43,9,6,3,0,"#8a5238"],[-10,48,8,6,2,0,"#6a3f30"],[-49,-60,5,6,2,0,"#7a4a2a"],[-72,-41,4,6,2,1,"#7d3f2a"],[-39,-49,5,6,2,0,"#6f4a34"],[-67,-29,4,6,2,1,"#8a4a2e"],[7,-31,4,6,3,1,"#8a5238"],[-79,-8,5,6,3,0,"#6a3f30"],[-28,-14,4,6,3,1,"#7a4a2a"],[16,-11,4,6,2,1,"#7d3f2a"],[-80,15,4,6,2,1,"#6f4a34"],[-50,-82,8,7,3,0,"#8a4a2e"],[-42,-82,8,7,2,0,"#8a5238"],[-34,-82,6,7,2,1,"#6a3f30"],[-49,-71,7,6,2,0,"#7a4a2a"],[-42,-71,7,6,2,0,"#7d3f2a"],[-35,-71,6,6,3,1,"#6f4a34"],[-44,-61,7,6,2,0,"#8a4a2e"],[-37,-61,7,6,2,0,"#8a5238"],[28,-60,6,7,3,0,"#6a3f30"],[-34,-49,7,6,2,0,"#7a4a2a"],[25,-46,7,6,3,0,"#7d3f2a"],[-86,-40,4,6,2,1,"#6f4a34"],[5,-46,4,6,3,0,"#8a4a2e"],[-91,-29,4,6,2,1,"#8a5238"],[-98,-9,4,6,2,1,"#6a3f30"],[-52,-11,4,6,2,1,"#7a4a2a"],[-46,13,6,7,2,0,"#7d3f2a"],[65,31,4,6,2,1,"#6f4a34"]];
const ESTAND=[[-9,-10,'#2f6f8a'],[-17,-7,'#8a6a1f'],[5,-9,'#3f7a3a'],[-17,8,'#6a3a7a'],[-13,14,'#a8541f'],[5,9,'#7a2f3a']];
if(STADT){BUILD.forEach(b=>{b.ox=b.x;b.oy=b.y;b.ow=b.w;b.oh=b.h;const L=ELAY[b.id]||b.id==='mill'&&EFELD.muehle;if(!L)return;[b.x,b.y,b.w,b.h]=L;if(L[4]){b.hoch=L[4];b.giebel=L[5];}if(b.annex&&!/^(forge|oven|pen)$/.test(b.annex))b.annex=null;const D={healer:'#5f5c34',trank:'#46554a',casino:'#5c2836',cas1:'#53303e',cas2:'#4a3238',cas3:'#5c3a3c'}[b.id];if(D)b.roof=D;if(b.id==='chapel'){b.name='Kirche';b.gross=19;}});
 ESTAND.forEach((k,i)=>BUILD.push({id:'stand'+i,kind:'stall',kulisse:1,x:k[0],y:k[1],w:3,h:2,roof:k[2]}));}
// Straßen als Kurven, damit nichts schnurgerade ist: [Mitte je Schritt, halbe Breite, von, bis, senkrecht]. PLATZ: Marktplatz mit krummem Rand
const PLATZ=(x,y)=>((x+3)/24)**2+((y-3)/19)**2<1+.16*Math.sin(5*Math.atan2(y-3,x+3)+1);
const EWEG=(()=>{const W=(x,y)=>4.2*Math.sin(x/21+y/47)+2.2*Math.sin(x/11-y/31+1),k=v=>Math.max(0,Math.min(1,v)),l=(y,f)=>x=>y+W(x,y)*(f||.9),q=(x,p)=>y=>x+4*Math.sin(y/19+p)+2*Math.sin(y/8+p*2);
 return[[x=>W(x,0)*.8*k((98-Math.abs(x))/22)*k(Math.abs(x)/24),3.3,-100,98],[y=>(6*Math.sin(y/17)+2*Math.sin(y/7))*k((94-y)/20)*k((y-12)/14),3.3,0,96,1],[y=>-4*Math.sin((y+12)/11),3.3,-50,0,1]]
  .concat([[-74],[-62],[-50],[-37],[-24],[24,.55],[43],[56],[68],[80]].map(([y,f])=>[l(y,f),2.1,-100,100]),[[-76,.9],[-49,1.4],[-24,2.6],[25,.7],[52,2.1],[76,3.4]].map(([x,p])=>[q(x,p),1.7,-100,100,1]));})();
if(STADT)EKUL.forEach((k,i)=>BUILD.push({id:'kul'+i,kind:'house',kulisse:1,x:k[0],y:k[1],w:k[2],h:k[3],hoch:k[4],giebel:k[5],roof:k[6],status:1}));
BUILD.forEach(b=>{b.x+=VCX;b.y+=VCY;if(b.ox!=null){b.ox+=VCX;b.oy+=VCY;}});
const TP=(id,dx,dy)=>{const t=TOWNS.find(q=>q.id===id);return{x:t.x+dx,y:t.y+dy};};
const SCHWC=SEEO?TP('schwarz',0,-61):TP('schwarz',6,-6);
const tb=(id,town,dx,dy,w,h,o)=>{const p=TP(town,dx,dy);BUILD.push(Object.assign({id,kind:'house',x:p.x,y:p.y,w,h,roof:'#5a4a3a'},o));};
tb('jarl','frost',-3,-9,7,3,{roof:'#5a4a3a',snow:1,name:'Jarlshalle',sign:'🪓',chimney:1,annex:'woodpile'});
tb('f1','frost',-10,-3,3,3,{roof:'#6a4a3a',snow:1,name:'Fischerhütte',annex:'barrels'});
tb('f2','frost',7,-3,3,3,{roof:'#5a3a2a',snow:1,name:'Jägerhaus',annex:'rack'});
tb('f3','frost',-8,3,3,3,{roof:'#6a5a4a',snow:1,name:'Skaldenhaus'});
tb('sven','frost',5,3,4,3,{roof:'#7a3a2a',snow:1,name:'Svens Handelshaus',sign:'⚖️',annex:'barrels'});
tb('gkeep','glut',-3,-8,6,3,{roof:'#3a3434',name:'Feste Glutwacht',sign:'🛡️',stone:1,annex:'rack'});
tb('gforge','glut',5,-4,4,3,{roof:'#4a3a3a',name:'Feldschmiede',chimney:1,stone:1,annex:'forge'});
tb('gbarr','glut',-9,-3,4,3,{roof:'#4a3434',name:'Lazarett',stone:1,annex:'barrels'});
tb('mhall','moor',-3,-7,6,3,{roof:'#4a5a3a',name:'Vogtshaus',sign:'⚖️',stilt:1});
tb('m1','moor',-8,0,3,3,{roof:'#5a5a3a',stilt:1,annex:'barrels'});tb('m2','moor',4,1,3,3,{roof:'#4a4a2a',stilt:1,name:'Kräuterkate',annex:'garden'});
tb('whall','wald',-3,-7,6,3,{roof:'#5a3a1a',name:'Försterhalle',sign:'🌲',annex:'woodpile'});
tb('w1','wald',-8,1,3,3,{roof:'#6a4a2a',annex:'woodpile'});tb('w2','wald',4,1,4,3,{roof:'#5a3a2a',name:'Bogenmacher',annex:'rack'});
tb('nhall','nebel',-3,-8,6,3,{roof:'#3a3448',name:'Halle der Nebelwacht',sign:'🛡️',stone:1,annex:'rack'});tb('n1','nebel',-9,0,3,3,{roof:'#4a4458',name:'Runenhaus',annex:'barrels'});tb('n2','nebel',5,0,4,3,{roof:'#3a3448',name:'Odos Lager',sign:'⚖️',annex:'barrels'});tb('n3','nebel',-4,6,4,3,{roof:'#4a4458',name:'Späherhaus',annex:'woodpile'});
tb('spal','sand',-4,-8,8,3,{roof:'#c9a060',name:'Palast der Fürstin',sign:'🌙',flat:1});
tb('s1','sand',-9,0,3,3,{roof:'#b89050',flat:1,annex:'barrels'});tb('s2','sand',5,0,4,3,{roof:'#c0a070',flat:1,name:'Basar',sign:'⚖️'});
// Update 13: Jede Stadt bekommt Markt, Bauernhof mit Feld und mehr Wohnhäuser
const TADD={
 frost:{stall:[-4,-4],farm:[3,-14],field:[6,-8],houses:[[-5,7,4,3,'Fischerkate'],[-9,-9,3,3,'Holzhauerhütte'],[3,7,3,3,'Webstube'],[-13,2,3,3,'Sigruns Haus']],roof:'#5a4a3a',snow:1},
 glut:{stall:[-4,-4],farm:[-6,-13],field:[4,-11],houses:[[-12,2,4,3,'Mannschaftshaus'],[8,2,3,3,'Quartiermeisterei'],[-11,-9,3,3,'Wachstube'],[-8,8,3,3,'Hannes Kate']],roof:'#4a3a34',stone:1},
 moor:{stall:[-4,3],farm:[9,-4],field:[4,-10],houses:[[-8,-8,4,3,'Flößerhaus'],[2,7,3,3,'Reetkate'],[-4,8,3,3,'Gesas Kate'],[-9,6,3,3,'Torfstecherhütte']],roof:'#4a5a3a',stilt:1},
 wald:{stall:[-5,-3],farm:[9,-4],field:[7,5],houses:[[-8,7,4,3,'Holzfällerhaus'],[-10,-5,3,3,'Jägerkate'],[-7,-10,3,3,'Ansgars Haus'],[5,-10,3,3,'Kräuterhütte']],roof:'#5a3a1a'},
 sand:SAH?{stall:[-4,-4],farm:[0,-14],field:[5,-8],houses:[[-6,7,4,3,'Weberei'],[-9,-7,3,3,'Brunnenhaus'],[8,4,3,3,'Liesels Haus'],[0,8,3,3,'Fachwerkhaus']],roof:'#7a4a2a'}:{stall:[-4,-4],farm:[0,-14],field:[5,-8],houses:[[-6,7,4,3,'Weberei'],[-9,-7,3,3,'Wasserträgerhaus'],[8,4,3,3,'Leylas Haus'],[0,8,3,3,'Lehmhaus']],roof:'#b89050',flat:1},
 fell:{stall:[-4,-4],farm:[10,-6],field:[4,5],houses:[[-9,4,4,3,'Bau der Jäger'],[-10,-5,3,3,'Kräuterbau'],[-6,-11,3,3,'Webstube'],[9,0,3,3,'Schnitzerhütte']],roof:'#8a4a22'},
 schild:{stall:[-4,-4],farm:[8,-5],field:[4,5],houses:[[-9,4,4,3,'Federhalle'],[-10,-5,3,3,'Schildschmiede'],[-6,-11,3,3,'Rabenhorst'],[11,2,3,3,'Wachhaus']],roof:'#5a5a6a',snow:1,stone:1},
 schwarz:{stall:[-5,2],farm:[-5,9],field:[3,8],houses:[[-11,3,4,3,'Gesindehaus'],[-11,-6,3,3,'Köhlerkate'],[-8,-12,3,3,'Kerkerturm'],[9,3,3,3,'Hehlerei']],roof:'#2a2a32',stone:1}};
if(SAH)TADD.palm={stall:[-4,-4],farm:[6,-10],field:[4,5],houses:[[-9,4,4,3,'Palmholzhütte'],[-10,-5,3,3,'Kräuterhaus'],[-5,-11,3,3,'Dattelspeicher'],[9,1,3,3,'Brunnenhaus']],roof:'#c8a060',flat:1};
if(MOR)TADD.dorn={stall:[-4,3],farm:[8,-6],field:[2,5],houses:[[-9,4,4,3,'Köhlerei'],[-10,-5,3,3,'Holzfällerhaus'],[-6,-11,3,3,'Kate der Witwe'],[7,1,3,3,'Krämerei']],roof:'#2e2a2a'};
if(SEEO)TADD.schwarz.field=MFELD.feld;
const TFIELDS=[],JOBS_ADD={},SHOP_ADD={};
for(const tid in TADD){const a=TADD[tid],ex={};for(const k of ['snow','stone','stilt','flat'])if(a[k])ex[k]=1;
 tb(tid+'_mkt',tid,a.stall[0],a.stall[1],3,2,{kind:'stall',roof:'#b03a2a',name:'Markt',sign:'⚖️'});
 tb(tid+'_farm',tid,a.farm[0],a.farm[1],4,3,Object.assign({roof:a.roof,name:'Bauernhof',sign:'🌾',annex:'pen'},ex));
 a.houses.forEach((h,i)=>tb(tid+'_h'+i,tid,h[0],h[1],h[2],h[3],Object.assign({roof:a.roof,name:h[4],annex:['woodpile','barrels','garden',null][i],chimney:i%2},ex)));
 const fp=TP(tid,a.field[0],a.field[1]);for(let y=0;y<3;y++)for(let x=0;x<5;x++)TFIELDS.push([fp.x+x,fp.y+y]);}
tb('fhall','fell',2,-9,6,3,{roof:'#7a3a1a',name:'Rotfellhalle',sign:'🦊',annex:'rack'});
tb('shall','schild',1,-10,8,4,{kind:'keep',roof:'#4a4a5a',name:'Walkürenburg',sign:'🪽',stone:1,snow:1,status:3,tx22:'keep'});
tb('dornkeep','schwarz',3,-13,8,4,{roof:'#1a1a22',name:'Dornenfeste',sign:'🥀',stone:1});
// Schwarzwall als Nachbarreich: die alten Häuser (mit ihren Räumen) ziehen in den Stadtplan auf dem See, der Rest ist Kulisse
if(SEEO){const alt={dornkeep:'keep',schwarz_farm:'farm',schwarz_mkt:'market',schwarz_h0:'h1',schwarz_h1:'h2',schwarz_h2:'guard',schwarz_h3:'trank'},da=new Set(Object.values(alt)),
  ort=(b,k,i)=>{const L=MHAUS[k],gr=/^(keep|cbarr|cstab)$/.test(k);b.x=SX+L[0];b.y=SY+L[1];b.w=L[2];b.h=L[3];if(L[4]>1){b.hoch=L[4];b.giebel=L[5];}b.see=!gr;b.mor=1;b.stone=gr?1:0;b.roof=MROOF[i%MROOF.length];return b;};
 let i=0;for(const id in alt){const b=ort(BUILD.find(q=>q.id===id),alt[id],i++);b.annex=null;}
 for(const k in MHAUS)if(!da.has(k)){const b=ort({id:'sw_'+k,kind:k==='chapel'?'chapel':k==='mill'?'mill':/^(barn|stable|cstab)$/.test(k)?'barn':'house',kulisse:1,status:1,name:MNAME[k]},k,i++);if(k==='chapel')b.gross=19;if(k==='smith')b.annex='forge';BUILD.push(b);}
 MKUL.forEach((k,i)=>BUILD.push({id:'skul'+i,kind:'house',kulisse:1,see:true,x:SX+k[0],y:SY+k[1],w:k[2],h:k[3],hoch:k[4]>1?k[4]:0,giebel:k[5],roof:MROOF[(i*3+k[0]&7)%MROOF.length],status:1,mor:1}));
 MSTAND.forEach((k,i)=>BUILD.push({id:'sstand'+i,kind:'stall',kulisse:1,see:true,mor:1,x:SX+k[0],y:SY+k[1],w:3,h:2,roof:k[2]}));}
// v22: Tavernen, Burgen, Schmieden & Trankläden in den Städten – freie Plätze werden gesucht
function townSpot(tid,w,h){return w>7&&townSpot0(tid,w,h,1,3)||townSpot0(tid,w,h,1,1)||townSpot0(tid,w,h,0,1);}
// eng=1: drei Felder vor jeder Tür bleiben frei, rand: Abstand zum Nachbarhaus (Burgen brauchen mehr)
function townSpot0(tid,w,h,eng,rand){const t=TOWNS.find(q=>q.id===tid);const occ=(x,y)=>{for(const b of BUILD)if(x>=b.x-rand&&x<b.x+b.w+rand&&y>=b.y-rand&&y<=b.y+b.h+1+eng)return true;for(const f of TFIELDS)if(f[0]===x&&f[1]===y)return true;return false;};
 let best=null;for(let rr=t.r-4;rr>=5&&!best;rr-=.5)for(let a=0;a<96;a++){const an=a/96*6.283+.2;{const x0=Math.round(t.x+Math.cos(an)*rr-w/2),y0=Math.round(t.y+Math.sin(an)*rr-h/2);let ok=true;
  for(let y=y0-1;y<=y0+h+2+eng&&ok;y++)for(let x=x0-1;x<=x0+w&&ok;x++){const dx=x-t.x,dy=y-t.y;if(Math.hypot(dx,dy)>t.r-1.8||Math.abs(dx)<=1||Math.abs(dy)<=1||occ(x,y))ok=false;const aa=Math.atan2(dy,dx);if(ok&&t.gates.some(g=>Math.abs(((aa-g)+Math.PI*3)%(Math.PI*2)-Math.PI)<.35))ok=false;}
  if(ok){best={x:x0,y:y0};break;}}if(best)break;}return best;}
const TEXTRA={glut:['tav','smith'],moor:['tav'],wald:['tav','keep','potion'],nebel:['tav','smith'],sand:['tav','potion'],fell:['tav','keep'],schild:['tav','smith'],frost:[]};if(SAH)TEXTRA.palm=['tav'];if(MOR)TEXTRA.dorn=['tav'];
const TXN={tav:['Taverne','🍺','#8b3a3a',6,3],keep:['Burg','🏰','#555b66',8,4],smith:['Schmiede','⚒️','#59606b',5,3],potion:['Trankladen','🧪','#3a6a5a',4,3]};
for(const tid in TEXTRA)for(const k of TEXTRA[tid]){const d=TXN[k],sp=townSpot(tid,d[3],d[4]);if(!sp){console.warn('kein Platz',tid,k);continue;}const tw=TOWNS.find(q=>q.id===tid);
 BUILD.push({id:tid+'_'+k,kind:k==='keep'?'keep':'house',x:sp.x,y:sp.y,w:d[3],h:d[4],roof:d[2],name:k==='keep'?'Burg '+tw.name:d[0],sign:d[1],chimney:k==='tav'||k==='smith'?1:0,stone:k==='keep'||TADD[tid]&&TADD[tid].stone?1:0,snow:TADD[tid]&&TADD[tid].snow?1:0,flat:TADD[tid]&&TADD[tid].flat?1:0,stilt:TADD[tid]&&TADD[tid].stilt&&k!=='keep'?1:0,annex:k==='smith'?'forge':k==='tav'?'barrels':null,status:k==='keep'?3:2,tx22:k});}
const WILD=[{id:'hut',kind:'hut',x:456,y:716,w:4,h:3,roof:'#3a2a1a',name:'Verlassene Jägerhütte',def:'boar'},
 {id:'cave',kind:'cave',x:1040,y:392,w:4,h:3,name:'Spinnenhöhle',def:'spider'},
 {id:'wtower',kind:'wtower',x:296,y:492,w:3,h:3,name:'Alter Wachturm',def:'skeleton'},
 {id:'mine',kind:'cave',x:592,y:1080,w:4,h:3,name:'Verlassene Mine',def:'golem'},
 {id:'icecave',kind:'cave',x:208,y:104,w:4,h:3,snow:1,name:'Eishöhle',def:'frostslime'},
 {id:'shrine',kind:'shrine',x:840,y:224,w:5,h:3,name:'Feuerschrein',def:'imp'},
 {id:'grotto',kind:'cave',x:552,y:936,w:4,h:3,name:'Schluchtgrotte',def:'orc',canyon:1},
 {id:'pyramid',kind:'pyramid',x:1052,y:1072,w:6,h:4,name:'Grab des Sandkönigs',def:'mummy'},
 {id:'abbey',kind:'wtower',x:344,y:1040,w:3,h:3,name:'Ruine der Abtei',def:'wraith',ruin:1},
 {id:'witchhut',kind:'hut',x:306,y:888,w:4,h:3,roof:'#2a2a1a',name:'Hexenkate',def:'witch'},
 {id:'dwarf',kind:'cave',x:524,y:184,w:4,h:3,name:'Zwergenbinge',def:'greydwarf',snow:1},
 {id:'banditcave',kind:'cave',x:806,y:418,w:4,h:3,name:'Räuberhöhle',def:'bandit'},
 {id:'cellar',kind:'hut',x:748,y:400,w:4,h:3,roof:'#2a2420',name:'Verkohlter Keller',def:'ghoul',burnt:1},
 {id:'wolfden',kind:'cave',x:460,y:448,w:4,h:3,name:'Wolfsbau',def:'wolf'},
 {id:'mistgate',kind:'shrine',x:1214,y:410,w:5,h:3,name:'Wurzeltor',def:'sucher'},
 {id:'angler',kind:'hut',x:466,y:558,w:4,h:3,roof:'#4a3a24',name:'Anglerhütte',peace:1}];
if(MOR)WILD.push({id:'pestgruft',kind:'hut',x:520,y:660,w:4,h:3,roof:'#2a2428',name:'Pestgruft',def:'rat',burnt:1},{id:'rabenturm',kind:'wtower',x:470,y:556,w:3,h:3,name:'Rabenturm',def:'skeleton'},{id:'dornengrab',kind:'cave',x:316,y:806,w:4,h:3,name:'Dornengrab',def:'spider'},{id:'koenigsgruft',kind:'shrine',x:660,y:500,w:5,h:3,name:'Gruft der Rabenkönige',def:'zombie'});
if(SAH)WILD.push({id:'zisterne',kind:'hut',x:536,y:676,w:4,h:3,roof:'#b8a070',name:'Alte Zisterne',def:'rat',burnt:1,sand:1},{id:'schlund',kind:'cave',x:636,y:934,w:4,h:3,name:'Sandschlund',def:'golem',canyon:1},{id:'sonnengrab',kind:'pyramid',x:476,y:1024,w:6,h:4,name:'Grab des Sonnenkönigs',def:'mummy'});
WILD.push({id:'kristall',kind:'cave',x:520,y:206,w:4,h:3,snow:1,name:'Kristallhöhle',def:'golem'},{id:'huegelgrab',kind:'cave',x:1090,y:850,w:4,h:3,name:'Hügelgrab',def:'skeleton'});
// Ignaroks Drachenhöhle im Goldberg (nur Aldmark, dort spielt die Drachengeschichte). Räume und Kampf: drachenhoehle.js, ignarok.js
const HORT=!SAH&&!MOR;if(HORT)WILD.push({id:'drachen',kind:'cave',gross:1,x:LAIR.x-3,y:LAIR.y-4,w:7,h:3,name:'Ignaroks Drachenhöhle',def:'wyrmling'});
if(MOR)for(const s of WILD)if(s.id==='angler'||s.id==='rabenturm')s.x-=26;// sonst ständen sie im See
WILD.forEach(s=>{s.wild=1;BUILD.push(s);});
BUILD.forEach(b=>{b.door={tx:b.x+Math.floor(b.w/2),ty:b.y+b.h-1};});
const FIELD_POS=TFIELDS.slice();if(SAH){for(let y=-5;y<=-4;y++)for(let x=-17;x<=-15;x++)FIELD_POS.push([VCX+x,VCY+y]);for(let y=12;y<=16;y++)for(let x=-40;x<=-36;x++)FIELD_POS.push([VCX+x,VCY+y]);}else if(STADT){for(const [a,c,w,h] of [EFELD.feld1,EFELD.feld2])for(let y=0;y<h;y++)for(let x=0;x<w;x++)FIELD_POS.push([VCX+a+x,VCY+c+y]);}else{const [a,c,w,h]=MFELD.feld;for(let y=0;y<h;y++)for(let x=0;x<w;x++)FIELD_POS.push([VCX+a+x,VCY+c+y]);}
const WAYS=[{id:'city',name:CAPN,tx:VCX+3,ty:VCY+3}];TOWNS.forEach(t=>WAYS.push({id:t.id,name:t.name,tx:t.x+2,ty:t.y+2}));
WAYS.push({id:'w_ash',name:'Ruinen von Aschental',tx:ASHVALE.x+4,ty:ASHVALE.y+17,wild:1},{id:'w_gob',name:'Goblinlager',tx:CAMP.x-14,ty:CAMP.y+3,wild:1},{id:'w_cry',name:'Krypta im Nebelmoor',tx:CRYPT.x+12,ty:CRYPT.y-4,wild:1},{id:'w_leg',name:'Kriegslager',tx:LEGION.x+3,ty:LEGION.y+18,wild:1},{id:'w_lair',name:'Fuß des Goldbergs',tx:LAIR.x+3,ty:LAIR.y+22,wild:1},{id:'w_cit',name:'Vor der Nebelzitadelle',tx:CITADEL.x+3,ty:CITADEL.y+19,wild:1});
const ROADS=[
 [STADT?V(-111,0):SEEH?V(-127,3):V(-37,0),[400,604],[300,612],[200,632],[192,636]],
 [[400,604],[376,480],[336,344],[304,220]],
 [STADT?V(109,0):SEEH?V(134,40):V(37,0),[760,592],[830,578],[884,547]],
 [[760,592],[744,464],[744,428],[724,352],[702,308]],[[744,428],[752,408]],
 [[720,258],[800,216],[844,232]],[[848,234],[920,168],[1000,148]],
 [STADT?V(0,107):SEEH?V(0,52):V(0,37),[580,800],[588,904],[584,940],[592,976],[612,1060],[612,1092],[596,1092]],[[584,940],[558,944]],
 [[580,800],[760,880],[880,972],[916,992]],
 [[580,800],[460,896],[330,936]].concat(SEEO?[]:[[250,962],[222,968]]),[[330,936],[352,990],[348,1050]],
 [[300,166],[236,124],[212,112]],[[330,190],[440,200],[528,194]],
 [[168,658],[144,740],[126,780]],[[910,573],[926,620],[985,676],[1044,720]],[[1064,672],[1060,560],[1046,470],[1044,402]],[[1046,470],[1002,436],[962,424],[946,415]],
 [[800,584],[812,524],[814,462]],[[300,612],[298,502]],[[400,604],[440,690],[460,724]],[[200,632],[186,760]].concat(SEEO?[[124,838],[78,884],[54,930],[56,968],[SX-127,SY+3]]:[[202,860],[193,942]]),[[960,1032],[1020,1060],[1058,1082]]];
ROADS.push([[1062,606],[1110,574],[1150,568],[1204,557]]);
if(SAH)ROADS.push([[624,600],[672,636],[706,676],[738,684]]);if(MOR)ROADS.push([[440,690],[424,766],[389,823]]);
ROADS.push([[760,880],[850,838],[950,776],[1044,721]],[[470,197],[486,150],[500,101]],[[850,838],[900,846]]);
// Schwarzwall: Wege vom Ost- und Südufer zur Straße bei der Abtei
if(SEEO)ROADS.push([[352,990],[346,1002],[SX+134,SY+40]],[[SX,SY+52],[208,1062],[256,1078],[306,1070],[347,1050]]);
const RLIST=[];
const HERALDRING=()=>{const ab=BUILD.find(b=>b.id==='abbey'),py=BUILD.find(b=>b.id==='pyramid');return[[ab.x+1,ab.y+5,9.2],[py.x+3,py.y+5,9.6]];};
const HERALDPOS=()=>{const ab=BUILD.find(b=>b.id==='abbey'),py=BUILD.find(b=>b.id==='pyramid');return{eldtree:{x:ab.x+1,y:ab.y+10},sandking:{x:py.x+3,y:py.y+10}};};G.HERALDPOS=HERALDPOS;
// v60: Schwarzwall – steinerner Kern, Kanäle mit Holzstegen am Rand, die Dornenburg auf einer Insel im Moorsee
function morTown(get,set){const fest=new Set([T.HOUSE,T.ANVIL,T.FIELD,T.CROP]),N=135;
 if(SEEO){const C=BURG2,my=(C.y0+C.y1)/2;for(let y=C.y0;y<=C.y1;y++)for(let x=C.x0;x<=C.x1;x++){if(get(x,y)===T.HOUSE)continue;const ex=x===C.x0||x===C.x1,ey=y===C.y0||y===C.y1,a=Math.abs(x-SX);set(x,y,ex&&ey||y===C.y1&&(a===3||a===4)||ex&&Math.abs(y-my)<1||ey&&a===9?T.TOWER:(ex||ey)&&!(a<=2&&y===C.y1)?T.CWALL:T.COBBLE);}}
 for(let y=-N;y<=N;y++)for(let x=-N;x<=N;x++){const q=SEE.art(x,y),X=SX+x,Y=SY+y,t=get(X,Y);
  if(!q){if(x<-119&&y>-1&&y<4||x>128&&y>37&&y<43||Math.abs(x)<2&&y>44&&y<56)set(X,Y,T.PATH);else if(SEEO?t!==T.PATH&&(t===T.WATER||SOLIDS[t])&&(SEE.tief(x+.5,y+.5)<4||x<-112&&x>-134&&Math.abs(y-2)<4||x>120&&Math.abs(y-40)<5||Math.abs(x)<4&&y>44&&y<58):t===T.BRIDGE||t===T.WATER&&cV(X,Y)<RV+4||t===T.WALL&&Math.abs(Math.hypot(x,y)-RV)<4)set(X,Y,T.DGRASS);continue;}
  if((inCastle(X,Y)||inBurg2(X,Y))||fest.has(t))continue;
  set(X,Y,q===1?T.WATER:q===2?T.BRIDGE:Math.abs(x)<=2&&y>-55?T.COBBLE:h2(x,y,8311)<.02?T.ROCK:h2(x,y,8313)<.07?T.DEAD:T.DGRASS);}
 if(SEEH){const ANG=BUILD.find(b=>b.id==='angler');for(let j=-1;j<2;j++)for(let i=-1;i<2;i++)if(SOLIDS[get(ANG.x+6+i,ANG.y+7+j)])set(ANG.x+6+i,ANG.y+7+j,T.DGRASS);}
 // Erreichbarkeit: Jede Tür muss vom Nebelmarkt aus zu erreichen sein, sonst kommt ein Steg nach Süden dazu
 const S=2*N+1,da=new Uint8Array(S*S),q=[],los=(x,y)=>{const X=x-SX+N,Y=y-SY+N;if(X<0||Y<0||X>=S||Y>=S||da[Y*S+X]||SOLIDS[get(x,y)])return;da[Y*S+X]=1;q.push(x,y);},lauf=()=>{while(q.length){const y=q.pop(),x=q.pop();los(x+1,y);los(x-1,y);los(x,y+1);los(x,y-1);}};
 los(SX,SY+3);lauf();G.morNeu=[];for(const b of BUILD){if(!b.see||b.kulisse)continue;const x=b.door.tx;let y=b.y+b.h;if(da[(y-SY+N)*S+x-SX+N])continue;G.morNeu.push(b.id);for(let n=0;n<12&&!da[(y-SY+N)*S+x-SX+N];n++,y++)if(get(x,y)===T.WATER){set(x,y,T.BRIDGE);set(x+1,y,get(x+1,y)===T.WATER?T.BRIDGE:get(x+1,y));}los(x,b.y+b.h);lauf();}}
function seaCoast(y){return Math.round(1266+noise(y/46,3.1,SEED+771)*16+noise(y/11,9.7,SEED+772)*5);}G.seaCoast=seaCoast;
let GRUND=null;
function grundkarte(){const nA=mkNC(SEED),nB=mkNC(SEED+1),nC=mkNC(SEED+2),nM=mkNC(SEED+50),nO=mkNC(SEED+7);
 for(let y=0;y<H;y++)for(let x=0;x<WW;x++){
  const d=dV(x,y),b=biome(x,y),X=x*.62,Y=y*.62,n=nA(X/9,Y/9)*.6+nB(X/4,Y/4)*.3+nC(X,Y)*.1,m=nM(x/3.2,y/3.2),r=h2(x,y,SEED+99),o=nO(x/30,y/30);let t=T.GRASS;
  if(b==='village'){t=SAH?T.SAND:MOR?(r<.6?T.DGRASS:T.GRASS2):(r<.5?T.GRASS:T.GRASS2);if(r>.95&&!SAH&&!MOR)t=T.FLOWER;const cross=Math.abs(x-VCX)<=1||Math.abs(y-VCY)<=1;if(SAH){if(d<7||(cross&&d<RV-.4))t=T.COBBLE;}else if(!STADT&&(d<5||(cross&&d<RV-.4&&y>=CASTLE.y0)))t=T.COBBLE;}
  else if(b==='meadow'){if(n<.26)t=T.WATER;else if(n<.29)t=T.SAND;else if(m>.78&&o>.35)t=T.TREE;else if(r<.004)t=T.ROCK;else t=r<.05?T.FLOWER:(r<.5?T.GRASS:T.GRASS2);}
  else if(b==='forest'){if(n<.25)t=T.WATER;else if(n<.28)t=T.SAND;else if(m>.52||r<.05)t=T.TREE;else if(r>.992)t=T.STUMP;else t=r<.5?T.GRASS:T.GRASS2;}
  else if(b==='swamp'){if(n<.34)t=T.WATER;else if((m>.69&&h2(x,y,SEED+123)<.5)||r<.022)t=h2(x,y,SEED+124)<.35?T.DEAD:T.TREE;else if(r>.988)t=T.MUSH;else t=T.SWAMP;}
  else if(b==='waste'){if(m>.66||r<.025)t=T.ROCK;else if(r>.993)t=T.BONES;else t=T.DIRT;}
  else if(b==='winter'){if(n<.3)t=T.ICE;else if(m>.6||r<.03)t=T.TREE;else if(r>.985)t=T.ROCK;else t=T.SNOW;}
  else if(b==='dark'){if(n<.24)t=T.WATER;else if(m>.48||r<.06)t=T.TREE;else if(r>.975)t=T.MUSH;else if(r>.965)t=T.BONES;else t=T.DGRASS;}
  else if(b==='heath'){const pk=noise(x/7,y/7,SEED+313);if(n<.3)t=T.WATER;else if((m>.74&&o>.28)||r<.012)t=h2(x,y,SEED+125)<.3?T.DEAD:T.TREE;else if(r>.99)t=T.MUSH;else if(r>.986)t=T.STUMP;else t=pk>.55?T.DGRASS:T.SWAMP;}
  else if(b==='dune'){if(n<.205&&o>.42)t=T.WATER;else if(n<.24&&o>.38)t=(m>.5?T.TREE:T.SAND);else if(m>.86&&o>.55)t=T.TREE;else if(r<.004)t=T.ROCK;else if(r<.009)t=T.CACTUS;else if(r>.996)t=T.BONES;else t=T.SAND;}
  else if(b==='desert'){if(n<.2&&o>.55)t=T.WATER;else if(r<.012)t=T.CACTUS;else if(m>.8&&r<.3)t=T.ROCK;else if(r>.994)t=T.BONES;else t=T.SAND;}
  else if(b==='mist'){const big=noise(x/9,y/9,SEED+61);if(n<.2)t=T.WATER;else if(big>.78||m>.7||r<.025)t=T.TREE;else if(r>.982)t=T.MUSH;else if(r>.976)t=T.BONES;else if(r>.972)t=T.ROCK;else t=T.DGRASS;}
  else if(b==='peaks'){const rg=noise(x/6,y/6,SEED+31);if(rg>.62)t=T.CLIFF;else if(m>.6||r<.05)t=T.ROCK;else t=(y<180||rg>.5)?T.SNOW:T.DIRT;}
  else{if(n<.3)t=T.LAVA;else if(m>.66||r<.03)t=T.ROCK;else if(r>.99)t=T.BONES;else t=T.ASH;}
  // Schlucht
  if(b==='waste'||b==='dark'||b==='desert'){const [dc]=segD(x,y,CANYON);const cw=canyonW(x,y);if(dc<cw)t=(r<.02)?T.ROCK:(r>.99?T.BONES:T.DIRT);else if(dc<cw+1.6)t=T.CLIFF;}
  if(SAH&&inCastle(x,y)){const ex=x===CASTLE.x0||x===CASTLE.x1,ey=y===CASTLE.y0||y===CASTLE.y1,cy=(CASTLE.y0+CASTLE.y1)/2,cx=(CASTLE.x0+CASTLE.x1)/2;const gate=(x===CASTLE.x0&&Math.abs(y-cy)<=2)||(x===CASTLE.x1&&Math.abs(y-cy)<=1);t=(ex&&ey)?T.TOWER:((ex||ey)&&!gate?T.CWALL:T.COBBLE);
   if(x===CASTLE.x0&&Math.abs(y-cy)===3)t=T.TOWER;if(ey&&Math.abs(x-cx)<1)t=T.TOWER;if(x===CASTLE.x1&&Math.abs(y-cy)===2)t=T.TOWER;if(x>=VCX+28&&x<=VCX+32&&y>=VCY+4&&y<=VCY+8)t=(x===VCX+30&&y===VCY+6)?T.WELL:T.WATER;}
  else if(inCastle(x,y)){const ex=x===CASTLE.x0||x===CASTLE.x1,ey=y===CASTLE.y0||y===CASTLE.y1;const gate=Math.abs(x-VCX)<=2&&y===CASTLE.y1;t=(ex&&ey)?T.TOWER:((ex||ey)&&!gate?T.CWALL:T.COBBLE);
   if(y===CASTLE.y1&&(Math.abs(x-VCX)===3||Math.abs(x-VCX)===4))t=T.TOWER;if((ex&&Math.abs(y-(CASTLE.y0+CASTLE.y1)/2)<1)||(ey&&Math.abs(x-VCX)===9))t=T.TOWER;if(Math.abs(x-VCX)<=2&&y>CASTLE.y0+8)t=T.COBBLE;}
  else if(STADT&&b==='village'){const c=cV(x,y);if(c>RV-3.2){const X=x-VCX,Y=y-VCY,quer=Math.min(Math.abs(X)>90?Math.abs(Y):99,Y>90?Math.abs(X):99);// Mauer, Türme und Wassergraben, an den Toren frei
   if(STADT.some(([a,e])=>Math.hypot(X-a,Y-e)<2.6))t=T.TOWER;else if(quer<=2)t=c>RV+1.6&&c<RV+6.4?T.BRIDGE:c>RV+1.2?T.PATH:T.COBBLE;else if(c>RV-1.05&&c<RV+1.05)t=T.CWALL;else if(c>RV&&c<RV+6.2)t=T.WATER;}}
  else if(b==='village'&&d>=RV-.6&&d<RV+.6&&!inCastle(x,y)){const gate=SAH?(Math.abs(x-VCX)<=1||Math.abs(y-VCY)<=1):((Math.abs(x-VCX)<=1&&y>VCY)||Math.abs(y-VCY)<=1);t=gate?T.COBBLE:T.WALL;}
  if(x<3||y<3||x>=WW-3||y>=H-3)t=(b==='ash'||b==='waste'||b==='winter'||b==='peaks'||b==='desert'||b==='dune')?T.CLIFF:T.TREE;
  GRUND[y*WW+x]=t;}
}
function gen(){
 map.fill(T.VOID);GRUND=new Uint8Array(WW*H);
 teil('grund',kennung(grundkarte,mkNC,noise,h2,dV,segD,canyonW,inCastle,biome,CASTLE,CANYON,T,cV,[WORLD,WW,H,VCX,VCY,RV,SEED,STADT].concat(SEEH?[SEE.sum]:[]),String(summe(BIO))),GRUND,grundkarte);
 for(let y=0;y<H;y++)map.set(GRUND.subarray(y*WW,y*WW+WW),y*W);GRUND=null;
 const set=(x,y,t)=>{if(x>=3&&y>=3&&x<WW-3&&y<H-3)map[y*W+x]=t;};
 const get=(x,y)=>map[y*W+x];
 const road=(x,y)=>{if(cV(x,y)<RV-.5||inCastle(x,y)||townAt(x,y))return;const t=get(x,y),b=biome(x,y);if(t===T.FWALL||t===T.BARRIER||t===T.BRIDGE)return;// Brücke bleibt Brücke, der breite Pinsel kommt an jedem Feld mehrmals vorbei
  set(x,y,t===T.WATER||t===T.ICE||t===T.LAVA?T.BRIDGE:(b==='desert'?T.PATH:T.PATH));};
 for(const R of ROADS)for(let i=0;i<R.length-1;i++){const [ax,ay]=R[i],[bx,by]=R[i+1];const L=Math.hypot(bx-ax,by-ay),nx=-(by-ay)/L,ny=(bx-ax)/L;for(let s=0;s<=L*2;s++){const u=s/(L*2),wb=Math.round(Math.sin((ax+ay+s*.5)*.12)*1.6*Math.min(1,s/6,(L*2-s)/6));const x=Math.round(ax+(bx-ax)*u+nx*wb),y=Math.round(ay+(by-ay)*u+ny*wb);road(x,y);road(x+1,y);road(x,y+1);road(x+1,y+1);RLIST.push(x,y);}}
 // Pfützen am Wegrand sind keine Brücke wert: Stücke unter vier Feldern werden aufgeschüttet
 {const war=new Set();for(let y=3;y<H-3;y++)for(let x=3;x<WW-3;x++){if(get(x,y)!==T.BRIDGE||war.has(y*W+x))continue;const c=[[x,y]];war.add(y*W+x);for(let i=0;i<c.length;i++)for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){const p=c[i][0]+dx,q=c[i][1]+dy;if(get(p,q)===T.BRIDGE&&!war.has(q*W+p)){war.add(q*W+p);c.push([p,q]);}}if(c.length<4)for(const [p,q] of c)set(p,q,T.PATH);}}
 // Städte
 for(const tw of TOWNS){if(tw.see)continue;const gt={snow:T.SNOW,ash:T.ASH,swamp:T.SWAMP,forest:T.GRASS,sand:T.SAND,mist:T.DGRASS}[tw.gnd];
  for(let dy=-tw.r-3;dy<=tw.r+3;dy++)for(let dx=-tw.r-3;dx<=tw.r+3;dx++){const dd=Math.hypot(dx,dy),x=tw.x+dx,y=tw.y+dy;if(dd>=tw.r+2.6)continue;let t=gt;const a=Math.atan2(dy,dx);
   const nearGate=tw.gates.some(g=>{let da=Math.abs(((a-g)+Math.PI*3)%(Math.PI*2)-Math.PI);return da*dd<1.6;});const cross=Math.abs(dx)<=1||Math.abs(dy)<=1;
   if(dd<tw.r-1.2){if(cross)t=tw.gnd==='sand'?T.SAND:T.COBBLE;if(dd<3)t=T.COBBLE;if(tw.gnd==='forest'&&h2(x,y,3)<.06)t=T.FLOWER;}
   else if(dd<tw.r+.5){t=nearGate?T.COBBLE:(tw.wall==='stone'?T.CWALL:T.WALL);}
   set(x,y,t);}
  for(const g of tw.gates)for(let k=tw.r-1;k<=tw.r+4;k++)for(let s=-1;s<=1;s++){const x=Math.round(tw.x+Math.cos(g)*k-Math.sin(g)*s),y=Math.round(tw.y+Math.sin(g)*k+Math.cos(g)*s);if(k>tw.r+.6){if(get(x,y)!==T.WALL&&get(x,y)!==T.CWALL)set(x,y,T.PATH);}else set(x,y,T.COBBLE);}}
 if(true){const tw=TOWNS.find(t=>t.id==='nebel');for(const g of tw.gates)for(let s=-1;s<=1;s++)set(Math.round(tw.x+Math.cos(g)*tw.r-Math.sin(g)*s),Math.round(tw.y+Math.sin(g)*tw.r+Math.cos(g)*s),T.MISTW);}// v22: Nebelschleier
 { const g=TOWNS[1];[[-6,4],[6,5],[-4,8],[3,8]].forEach(([a,b])=>set(g.x+a,g.y+b,T.TENT));set(g.x-1,g.y+3,T.FIRE);}
 // Goblinlager & Banditenlager
 for(const [C,rr,wall] of [[CAMP,7,false],[BANDITS,8,true]]){for(let dy=-rr-1;dy<=rr+1;dy++)for(let dx=-rr-1;dx<=rr+1;dx++){const dd=Math.hypot(dx,dy);if(dd<rr-.5)set(C.x+dx,C.y+dy,T.DIRT);else if(wall&&dd<rr+.5&&!(Math.abs(dx)<=1&&dy>0))set(C.x+dx,C.y+dy,T.WALL);}
  [[-3,-2],[3,-3],[-3,3],[4,2]].forEach(([a,b])=>set(C.x+a,C.y+b,T.TENT));set(C.x,C.y,T.FIRE);}
 // Räuberlager (Sonnenwiesen) & Kriegslager der Schwarzen Legion (Steinöde)
 {const C=RAUB,rr=6;for(let dy=-rr-1;dy<=rr+1;dy++)for(let dx=-rr-1;dx<=rr+1;dx++){const dd=Math.hypot(dx,dy);if(dd<rr-.5)set(C.x+dx,C.y+dy,T.DIRT);else if(dd<rr+.5&&!(Math.abs(dx)<=1&&dy>0))set(C.x+dx,C.y+dy,T.WALL);}
  [[-3,-2],[3,-2],[-3,2]].forEach(([a,b])=>set(C.x+a,C.y+b,T.TENT));set(C.x,C.y,T.FIRE);}
 {const C=HUNT,rr=7;for(let dy=-rr-1;dy<=rr+1;dy++)for(let dx=-rr-1;dx<=rr+1;dx++){const dd=Math.hypot(dx,dy);if(dd<rr-.5)set(C.x+dx,C.y+dy,T.DIRT);else if(dd<rr+.5&&!(Math.abs(dx)<=1&&dy>0))set(C.x+dx,C.y+dy,T.WALL);}
  [[-3,-2],[3,-2],[-3,2]].forEach(([a,b])=>set(C.x+a,C.y+b,T.TENT));set(C.x,C.y,T.FIRE);}
 {const C=LEGION,rr=11;for(let dy=-rr-1;dy<=rr+1;dy++)for(let dx=-rr-1;dx<=rr+1;dx++){const dd=Math.hypot(dx,dy);if(dd<rr-.5)set(C.x+dx,C.y+dy,T.DIRT);else if(dd<rr+.5&&!(Math.abs(dx)<=1&&dy>0))set(C.x+dx,C.y+dy,T.CWALL);}
  [[-6,-4],[-2,-7],[3,-7],[7,-3],[-7,3],[6,4],[-4,7],[4,7]].forEach(([a,b])=>set(C.x+a,C.y+b,T.TENT));[[0,-1],[-4,1],[4,1]].forEach(([a,b])=>set(C.x+a,C.y+b,T.FIRE));set(C.x-2,C.y+rr,T.TOWER);set(C.x+2,C.y+rr,T.TOWER);}
 {const C=CITADEL,rr=12;for(let dy=-rr-1;dy<=rr+1;dy++)for(let dx=-rr-1;dx<=rr+1;dx++){const dd=Math.hypot(dx,dy);if(dd<rr-.5)set(C.x+dx,C.y+dy,(h2(C.x+dx,C.y+dy,77)<.18)?T.DIRT:T.COBBLE);else if(dd<rr+.5&&!(Math.abs(dx)<=1&&dy>0))set(C.x+dx,C.y+dy,T.CWALL);}
  [[-7,-6],[7,-6],[-8,4],[8,4]].forEach(([a,b])=>set(C.x+a,C.y+b,T.TOWER));[[-3,-4],[3,-4],[0,3]].forEach(([a,b])=>set(C.x+a,C.y+b,T.PILLAR));set(C.x-2,C.y+rr,T.TOWER);set(C.x+2,C.y+rr,T.TOWER);}
 // Krypta
 for(let dy=-7;dy<=7;dy++)for(let dx=-7;dx<=7;dx++)if(Math.hypot(dx,dy)<6.5)set(CRYPT.x+dx,CRYPT.y+dy,T.SWAMP);
 for(let k=0;k<8;k++){const a=k*Math.PI/4;set(CRYPT.x+Math.round(Math.cos(a)*4.5),CRYPT.y+Math.round(Math.sin(a)*4.5),T.RUIN);}set(CRYPT.x,CRYPT.y-3,T.CRYPT);
 // Zerstörtes Dorf Aschental
 const AV=ASHVALE;for(let dy=-14;dy<=14;dy++)for(let dx=-14;dx<=14;dx++){const dd=Math.hypot(dx,dy),x=AV.x+dx,y=AV.y+dy;if(dd>13+noise(x/3,y/3,9)*3)continue;const t=get(x,y);if(t===T.PATH||t===T.BRIDGE)continue;const r=h2(x,y,71);set(x,y,r<.08?T.ASH:(r<.12?T.DEAD:(r<.14?T.BONES:T.BURNT)));}
 [[-9,-7,5,4],[3,-9,4,4],[-10,3,4,3],[6,4,5,4],[-2,9,4,3]].forEach(([a,b,w,h],i)=>{for(let y=0;y<h;y++)for(let x=0;x<w;x++){const ed=x===0||y===0||x===w-1||y===h-1;if(!ed)continue;if(h2(AV.x+a+x,AV.y+b+y,72+i)<.68)set(AV.x+a+x,AV.y+b+y,T.RUIN);}});
 set(AV.x-1,AV.y+1,T.WELL);
 // Drachenfestung auf dem Goldberg
 if(!HORT)for(let dy=-15;dy<=15;dy++)for(let dx=-15;dx<=15;dx++){const dd=Math.hypot(dx,dy),x=LAIR.x+dx,y=LAIR.y+dy;const gate=Math.abs(dx)<=1&&dy>0;
  if(dd<6)set(x,y,T.GOLD);else if(dd<9.6)set(x,y,(h2(x,y,5)<.25)?T.GOLD:T.ASH);else if(dd<10.6)set(x,y,T.BARRIER);else if(dd<12)set(x,y,gate?T.PATH:T.ASH);else if(dd<13.4)set(x,y,gate?T.PATH:T.FWALL);else if(dd<15)set(x,y,gate?T.PATH:T.ASH);}
 // verstreute Ruinen & Steinkreise
 const ruinBi=['dune','meadow','forest','swamp','waste','winter','dark','desert','peaks','ash','mist'];G.RUINS=[];
 for(let i=0;i<300;i++){const x=6+Math.floor(h2(i,1,901)*(WW-12)),y=6+Math.floor(h2(i,2,901)*(H-12));const b=biome(x,y);if(ruinBi.indexOf(b)<0||cV(x,y)<RV+12||townAt(x,y)||TOWNS.some(t=>Math.hypot(x-t.x,y-t.y)<t.r+8))continue;
  let near=false;for(let k=0;k<RLIST.length;k+=2*25)if(Math.abs(RLIST[k]-x)<4&&Math.abs(RLIST[k+1]-y)<4){near=true;break;}if(near)continue;
  const kind=h2(i,3,901)<.35?'circle':'house';G.RUINS.push({x,y,kind,b});
  const gt=get(x,y);const ground=SOLIDS[gt]||gt===T.WATER?({dune:T.SAND,desert:T.SAND,winter:T.SNOW,waste:T.DIRT,ash:T.ASH,dark:T.DGRASS,mist:T.DGRASS,swamp:T.SWAMP,peaks:T.DIRT}[b]||T.GRASS):gt;
  for(let dy=-4;dy<=4;dy++)for(let dx=-4;dx<=4;dx++)if(Math.hypot(dx,dy)<4.5)set(x+dx,y+dy,ground);
  if(kind==='circle'){for(let k=0;k<9;k++){const a=k/9*6.283;if(h2(i,k,902)<.8)set(x+Math.round(Math.cos(a)*3.2),y+Math.round(Math.sin(a)*3.2),T.RUIN);}set(x,y,T.BONES);}
  else{const w=4+Math.floor(h2(i,4,901)*3),h=3+Math.floor(h2(i,5,901)*2);for(let yy=0;yy<h;yy++)for(let xx=0;xx<w;xx++){if(!(xx===0||yy===0||xx===w-1||yy===h-1))continue;if(h2(x+xx,y+yy,903)<.62)set(x-2+xx,y-2+yy,T.RUIN);}}}
 // Wildnis-Strukturen freiräumen
 for(const b of BUILD){if(!b.wild)continue;const bi=biome(b.x,b.y),gt={dune:T.SAND,meadow:T.GRASS,forest:T.GRASS2,swamp:T.SWAMP,waste:T.DIRT,ash:T.ASH,winter:T.SNOW,dark:T.DGRASS,mist:T.DGRASS,desert:T.SAND,peaks:T.DIRT}[bi]||T.GRASS;for(let y=b.y-3;y<=b.y+b.h+3;y++)for(let x=b.x-3;x<=b.x+b.w+2;x++){const tt=get(x,y);if(SOLIDS[tt]||tt===T.WATER||tt===T.ICE||tt===T.LAVA)set(x,y,b.canyon?T.DIRT:gt);}}
 // Goldberg: Felsmassiv mit Höhlenmaul, davor ein verbrannter Vorplatz. Die Zauberwand steht quer vor dem Maul.
 if(HORT){const B=BUILD.find(b=>b.id==='drachen');for(let dy=-26;dy<=16;dy++)for(let dx=-27;dx<=27;dx++){const x=LAIR.x+dx,y=LAIR.y+dy;if(x>=B.x&&x<B.x+B.w&&y>=B.y&&y<B.y+B.h)continue;const n=(noise(x/4,y/4,61)-.5)*.42,berg=Math.hypot(dx/24,(dy+9)/16)+n<1,platz=Math.hypot(dx/9.4,(dy-6)/7.6)+n*.35<1&&dy>-1,weg=Math.abs(dx)<=1&&dy>8;
  if(dy===0&&Math.abs(dx)<=4)set(x,y,T.BARRIER);else if(dy<0&&dy>=-1&&Math.abs(dx)<=2)set(x,y,T.ASH);
  else if(platz||weg){const h=h2(x,y,62);set(x,y,Math.abs(dx)<=1?T.PATH:dy>2&&Math.hypot((Math.abs(dx)-6)/1.7,(dy-6)/2.3)<1?T.LAVA:h<.07&&Math.abs(dx)>2?T.BONES:h>.965&&Math.abs(dx)>2?T.GOLD:T.ASH);}
  else if(berg||dy<=1&&Math.abs(dx)<12)set(x,y,T.CLIFF);
  else if(Math.hypot(dx,dy)<17&&SOLIDS[get(x,y)])set(x,y,h2(x,y,63)<.05?T.BURNT:T.ASH);}}
 // ---- Sprung- & Kletterorte, Weiher, Gipfel ----
 {const AH=BUILD.find(b=>b.id==='angler'),P0={x:AH.x+2,y:AH.y+11};for(let dy=-6;dy<=6;dy++)for(let dx=-8;dx<=8;dx++){const d=Math.hypot(dx/1.3,dy)+noise((P0.x+dx)/3,(P0.y+dy)/3,77)*1.2;const x=P0.x+dx,y=P0.y+dy;if(d<4.2)set(x,y,T.WATER);else if(d<5.6)set(x,y,(h2(x,y,4)<.12)?T.FLOWER:T.DGRASS);}
  for(let y=P0.y-13;y<=P0.y-5;y++)for(let x=P0.x-6;x<=P0.x+4;x++){const t=get(x,y);if(SOLIDS[t]||t===T.WATER)set(x,y,T.DGRASS);}for(let x=P0.x-7;x<=P0.x+6;x++)if(!SOLIDS[get(x,P0.y-4)])set(x,P0.y-4,T.PATH);}
 for(const [cx,cy,rr] of HERALDRING())for(let dy=-11;dy<=11;dy++)for(let dx=-11;dx<=11;dx++){const d=Math.hypot(dx,dy);if(d<rr-.5||d>rr+.5)continue;const x=cx+dx,y=cy+dy,t=get(x,y);if(t===T.WATER||t===T.LAVA)continue;if(!SOLIDS[t]||t===T.TREE||t===T.ROCK||t===T.CACTUS||t===T.STUMP||t===T.DEAD)set(x,y,T.LEDGE);}
 {const S0=G.SUMMIT;for(let dy=-16;dy<=16;dy++)for(let dx=-16;dx<=16;dx++){const d=Math.hypot(dx,dy),x=S0.x+dx,y=S0.y+dy;if(d>15.5)continue;if(d<6.4)set(x,y,d<1.2?T.SNOW:(h2(x,y,6)<.08?T.ROCK:T.SNOW));else if(d<10.5){const climb=Math.abs(dx)<=1&&dy>0;set(x,y,climb?T.CLIMB:T.CLIFF);}else if(d<12)set(x,y,T.SNOW);}}
 for(let i=0;i<CANYON.length-1;i++){const [ax,ay]=CANYON[i],[bx,by]=CANYON[i+1];for(const u of [.3,.72]){const mx=ax+(bx-ax)*u,my=ay+(by-ay)*u,L=Math.hypot(bx-ax,by-ay),nx=-(by-ay)/L,ny=(bx-ax)/L;for(const sd of [-1,1])for(let k=0;k<=9;k++)for(const w of [-1,0,1]){const x=Math.round(mx+nx*sd*k+(bx-ax)/L*w),y=Math.round(my+ny*sd*k+(by-ay)/L*w);if(get(x,y)===T.CLIFF)set(x,y,T.CLIMB);}}}
 {const tx=VCX+(STADT?118:SEEH?138:56),ty=VCY+(STADT?8:SEEH?16:6);for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++)set(tx+dx,ty+dy,T.LEDGE);for(let dy=-3;dy<=3;dy++)for(let dx=-3;dx<=3;dx++){if(Math.abs(dx)<=1&&Math.abs(dy)<=1)continue;const t=get(tx+dx,ty+dy);if(SOLIDS[t]||t===T.WATER)set(tx+dx,ty+dy,T.GRASS);}}
 for(const b of BUILD)for(let y=b.y;y<b.y+b.h;y++)for(let x=b.x;x<b.x+b.w;x++)map[y*W+x]=T.HOUSE;
 // Anbauten & Höfe
 for(const b of BUILD){if(b.wild)continue;const by=b.y+b.h;if(b.annex==='forge'){set(b.x+b.w,b.y+b.h-1,T.ANVIL);}else if(b.annex==='garden'){for(let x=b.x-1;x<b.x+b.w+1;x++){if(x===b.door.tx)continue;const t=get(x,by+1);if(!SOLIDS[t]&&t!==T.COBBLE&&t!==T.PATH)set(x,by+1,T.HERBS);}}else if(b.annex==='barrels'){set(b.x-1,b.y+b.h-1,T.BARREL);}else if(b.annex==='woodpile'){set(b.x+b.w,b.y+1,T.CRATE);}else if(b.annex==='rack'){set(b.x-1,b.y+b.h-1,T.CRATE);}}
 for(const [x,y] of FIELD_POS)map[y*W+x]=T.FIELD;
 {const kx=STADT?EFELD.kraut[0]:MOR?MFELD.kraut[0]:-16,ky=STADT?EFELD.kraut[1]:MOR?MFELD.kraut[1]:SAH?19:12;for(let y=ky;y<ky+4;y++)for(let x=kx;x<kx+5;x++)map[(VCY+y)*W+VCX+x]=T.CROP;if(SEEO)for(let y=0;y<4;y++)for(let x=0;x<5;x++)map[(SY+MFELD.kraut[1]+y)*W+SX+MFELD.kraut[0]+x]=T.CROP;}
 // v61: Meer am Ostrand (alle Reiche) mit Strand
 for(let y=0;y<H;y++){const c=seaCoast(y);for(let x=c-3;x<WW;x++){if(x<c){const t=get(x,y);if(t===T.HOUSE||t===T.CWALL||t===T.WALL||t===T.COBBLE||t===T.TOWER||t===T.WATER)continue;set(x,y,h2(x,y,5)<.025?T.ROCK:T.SAND);}else set(x,y,T.WATER);}}
 if(SEE)morTown(get,set);
 map[VCY*W+VCX]=T.WELL;if(SEEO)map[SY*W+SX]=T.WELL;
 for(const w of WAYS){map[w.ty*W+w.tx]=T.WAYSTONE;if(SOLIDS[map[(w.ty+1)*W+w.tx]])map[(w.ty+1)*W+w.tx]=T.COBBLE;}
 if(STADT)stadtboden();
 trampelpfade();
}
// Eichenhain: Marktplatz, Straßen, Beete und Bäume in den Höfen
function stadtboden(){const at=(x,y)=>map[y*W+x],frei=new Set([T.GRASS,T.GRASS2,T.DGRASS,T.FLOWER,T.PATH]),burg=(x,y)=>x>=CASTLE.x0-3&&x<=CASTLE.x1+3&&y>=CASTLE.y0-3&&y<=CASTLE.y1+(Math.abs(x-VCX)<=3?0:3),leg=(x,y)=>{if(cV(x,y)<RV-3&&!burg(x,y)&&frei.has(at(x,y)))map[y*W+x]=T.COBBLE;};
 for(const k of ['beet1','beet2']){const [a,c,w,h]=EFELD[k];for(let y=0;y<h;y++)for(let x=0;x<w;x++)map[(VCY+c+y)*W+VCX+a+x]=T.HERBS;}
 for(let y=-24;y<=30;y++)for(let x=-34;x<=30;x++)if(PLATZ(x,y)||x>=9&&x<=23&&y>=17&&y<=25)leg(VCX+x,VCY+y);
 for(const [f,b,von,bis,hoch] of EWEG)for(let a=von;a<=bis;a++){const c=f(a+.5);for(let q=Math.floor(c-b-1);q<=c+b+1;q++)if(Math.abs(q+.5-c)<=b)leg(VCX+(hoch?q:a),VCY+(hoch?a:q));}
 // Mauergasse: innen an der Stadtmauer entlang und um die Burg, damit keine Gasse blind endet
 for(let y=VCY-CR;y<=VCY+CR;y++)for(let x=VCX-CR;x<=VCX+CR;x++){const c=cV(x,y),dx=Math.max(CASTLE.x0-x,x-CASTLE.x1),dy=Math.max(CASTLE.y0-y,y-CASTLE.y1),b=Math.max(dx,dy),w=RV-3.2-c;if((w>=0&&w<=3.1||b>=1&&b<=3&&c<RV-3)&&b>=1&&frei.has(at(x,y)))map[y*W+x]=T.COBBLE;}
 const baum=[];for(let y=VCY-CR;y<=VCY+CR;y++)for(let x=VCX-CR;x<=VCX+CR;x++){if(h2(x,y,8101)>.09||cV(x,y)>RV-6||burg(x,y))continue;let ok=1;for(let j=-1;j<=2&&ok;j++)for(let i=-1;i<=1;i++){const t=at(x+i,y+j);if(!frei.has(t)||t===T.PATH)ok=0;}if(ok&&!baum.some(([a,c])=>Math.hypot(a-x,c-y)<3))baum.push([x,y]);}
 for(const [x,y] of baum)map[y*W+x]=T.TREE;}
// Von jeder Haustür führt ein ausgetretener Pfad zur nächsten Straße. Pfade laufen zusammen, wo es passt, und umgehen Beete, Felder und Bäume.
function trampelpfade(){const frei=new Set([T.GRASS,T.GRASS2,T.DGRASS,T.FLOWER,T.DIRT,T.SAND,T.SNOW,T.ASH,T.SWAMP]),ziel=new Set([T.COBBLE,T.BRIDGE]),neu=new Set();
 for(const b of BUILD){if(b.kind==='keep'||!b.door)continue;const x0=b.door.tx,y0=b.y+b.h;/* Landstraßen enden nicht auf freiem Feld, sondern vor dem Eingang ihres Ziels */if(b.wild&&!ROADS.some(r=>[r[0],r[r.length-1]].some(q=>Math.hypot(q[0]-x0,q[1]-y0)<22)))continue;const R=b.wild?23:13,S=2*R+1,at=(x,y)=>x<1||y<1||x>=W-1||y>=H-1?-1:map[y*W+x];if(!frei.has(at(x0,y0)))continue;
  const D=new Float32Array(S*S).fill(1e9),V=new Int32Array(S*S).fill(-1),zu=new Uint8Array(S*S),off=[];let end=-1;const st=R*S+R;D[st]=0;off.push(st);
  while(off.length){let k=0;for(let i=1;i<off.length;i++)if(D[off[i]]<D[off[k]])k=i;const c=off.splice(k,1)[0];if(zu[c])continue;zu[c]=1;const cx=c%S,cy=(c/S)|0,x=x0+cx-R,y=y0+cy-R,t=at(x,y);if(ziel.has(t)||t===T.PATH&&!neu.has(y*W+x)){end=c;break;}
   for(const [dx,dy] of [[0,1],[1,0],[-1,0],[0,-1]]){const nx=cx+dx,ny=cy+dy;if(nx<0||ny<0||nx>=S||ny>=S)continue;const X=x+dx,Y=y+dy,u=at(X,Y),n=ny*S+nx;if(!(frei.has(u)||ziel.has(u)||u===T.PATH||b.wild&&(u===T.TREE||u===T.DEAD||u===T.ROCK)))continue;const w=u===T.PATH?.35:!frei.has(u)&&!ziel.has(u)?6:1+h2(X,Y,1717)*.7+(at(X-1,Y)===T.HOUSE||at(X+1,Y)===T.HOUSE||at(X,Y+1)===T.HOUSE?.8:0);if(D[c]+w<D[n]){D[n]=D[c]+w;V[n]=c;off.push(n);}}}
  for(let c=end<0?-1:V[end];c>=0;c=V[c]){const i=(y0+((c/S)|0)-R)*W+x0+c%S-R;if(map[i]!==T.PATH){map[i]=T.PATH;neu.add(i);}}}}
gen();

// ===================== Innenräume =====================
const ROOMS=[];
let BIGN=0;function makeRoom(b,w,h,floor,wall){const si=ROOMS.length;let ox=WW+8+(si%6)*18,oy=2+Math.floor(si/6)*15;if(b._dslot){ox=b._dslot[0];oy=b._dslot[1];}else if(w>16||h>13){ox=WW+8+(BIGN%2)*54;oy=700+Math.floor(BIGN/2)*34;BIGN++;}
 for(let y=oy;y<=oy+h+1;y++)for(let x=ox;x<=ox+w+1;x++){const edge=x===ox||y===oy||x===ox+w+1||y===oy+h+1;map[y*W+x]=edge?wall:floor;}
 const dx=ox+1+Math.floor(w/2),dy=oy+h+1;map[dy*W+dx]=T.DOOR;
 const r={id:b.id,name:b.name||'Wohnhaus',kind:b.kind,x0:ox+1,y0:oy+1,w,h,floor,door:{tx:dx,ty:dy},chests:[],b,dungeon:!!b.wild,ent:{x:(b.door.tx+.5)*TILE,y:(b.y+b.h+.65)*TILE}};
 if(r.dungeon)r.lvl=Math.max(2,zoneLevel(b.door.tx,b.door.ty+2)+1);ROOMS.push(r);b.room=r;return r;}
const F=(r,x,y,t)=>{map[(r.y0+y)*W+r.x0+x]=t;};
const CH_=(r,x,y,loot)=>{F(r,x,y,T.CHEST);r.chests.push({tx:r.x0+x,ty:r.y0+y,loot,opened:false,at:0});};
const LAYOUT={"cbarr": ["B.B.B.B.RR", "B.B.B.B..M", "..........", "TTTT....D.", "..........", "C........M", "bc...._.Rc"], "guard": ["B.B..RRM", "B.B.....", "........", "..TT..D.", "S.......", "SC....bc"], "gkeep": ["M.SPS..M", "........", ".TT...R.", ".TT...R.", "_......B", "C..._..B"], "gforge": ["HH.RR.bb", "........", ".A..G.t.", "........", "B......c", "B.....Cc"], "gbarr": ["B.B.B.SS", "B.B.B...", "........", "K....T.B", ".....T.B", "c.....C."], "smith": ["SHHH.RRb", "S.......", "S..A..G.", ".......t", "B......c", "B.....Cb"], "bakery": ["OHO..kkS", ".......S", ".TT.....", "........", "BNNN.NNc", "B....C.b"], "healer": ["SSK.SB", ".....B", ".TT...", ".....B", "C..._B"], "tavern": ["bbbNNNN.HS", "..........", "B.TT..TT.B", "B........B", "B.TT..TT.B", "B........B", "bc..._...C"], "jarl": ["S.H.Y..F.S", "I...._...I", ".TTT._.TTT", "....._....", ".TTT._.TTT", "B...._...B", "B..bc_cb.B"], "h1": ["M.R.._.M", "S......B", "........", ".TT..NN.", ".TT....F", "c..._.Cb"], "h2": ["B.B..H.b", "B.B.....", ".....TT.", ".....TT.", "S......c", "S..._..C"], "h3": [".HK.SS.B", ".......B", ".TT.....", ".TT....b", "c......L", "C..._..b"], "h5": ["B..H..cc", "B.......", "..TT..W.", "..TT....", "S......F", "S..._.Cb"], "h6": ["SS.H..BB", "......BB", ".TT.....", ".TT..Z..", "b.......", "bc.._..C"], "h9": ["B.K.H.SS", "B.......", "...TT...", "...TT..L", "c.......", "C..._.bb"], "farm": ["B..H.kkk", "B......h", ".TT....h", ".TT.....", "b.......", "bc.._.Cc"], "h7": ["SS.H.ccc", "B.......", "B.WW..T.", "......T.", "c.......", "cC.._.W."], "h8": ["SSS.KPSB", ".......B", ".TT.....", ".TT..K..", "S.......", "SC.._..b"], "f1": ["B..H.bbb", "B.......", ".TT...F.", ".TT.....", "c.......", "C..._.bc"], "f2": ["B.RR.H.M", "B.......", "..F..WW.", ".TT.....", ".TT....c", "S..._.Cb"], "f3": ["SSPS.H.B", ".......B", ".TT..F..", ".TT.....", "A.......", "c..._.Cb"], "sven": ["SS.H.ccB", ".......B", "NNN..kkc", "........", "bb......", "cbc._..C"], "mhall": ["S.PSP.HB", ".......B", ".TTTT...", "._____..", ".TTTT...", "S..._..C"], "m1": ["B..HK..S", "B......S", "..TT....", "..TT..Z.", "b.......", "bc.._.Cc"], "m2": ["SSK.H..B", ".......B", ".TT..K..", ".TT.....", "S.......", "S..._.Cc"], "whall": ["RR..H.MB", ".......B", ".TTTT...", "...F....", ".TTTT..B", "c..._.CB"], "w1": ["B..H..SS", "B.......", ".F.TT...", "...TT..L", "c.......", "C..._.bb"], "w2": ["RRR.H..B", ".......B", ".WW..cc.", "........", ".TT....R", ".TT._.CR"], "spal": ["I.VY_.VI", "...___..", "I..___.I", ".V.___V.", "I..___.B", "C..___.B"], "s1": ["B..VV.SS", "B.......", "..___...", "..___.T.", "b.....T.", "bc.._..C"], "s2": ["kkkc.V.B", ".......B", ".NNN..k.", ".___....", ".___..V.", "c..._.Cb"]};
const THEMES={"fisher": ["B.R.H.bb", "B......b", "..TT...t", "..TT....", "c.....F.", "ck.._.Cb"], "wood": ["B..H.ccc", "B......c", ".WW..G..", "........", "R.TT...k", "R.TT_.Cc"], "weave": ["L.L.H.SB", ".......B", "........", ".TT..kk.", ".TT....Z", "c..._.Ck"], "hunt": ["B.RR.H.M", "B.......", "..F..WW.", ".TT.....", ".TT....c", "S..._.Cb"], "barr": ["B.B.B.RM", "B.B.B...", "........", "..TT..D.", "S.TT....", "S..._.Cc"], "store": ["ccc.kkkB", ".......B", "NNN.....", "....bbb.", "cc......", "kc.._.Cc"], "hall": ["S.PYP.HB", ".......B", ".TTT.TT.", "._______", ".TTT.TT.", "M..._..C"], "rune": ["S.X.X.SB", "I......B", "..____..", "..____..", "I......I", "S..._.CS"], "water": ["B..H.bbb", "B......b", "..TT..tt", "..TT....", "k......b", "kb.._.Cb"], "peat": ["B..H.kkk", "B......k", "..TT....", "..TT...c", "hh......", "h...._Cc"], "home0": ["B..S.H.b", "B.......", "..TT....", "..TT..V.", "c.......", "S..._.Cb"], "home1": ["BB.H..SS", "........", ".TT...L.", ".TT.....", "........", "c..._.C."], "home2": ["B.S..H.B", "B......B", "...TT...", "...TT...", "_......k", "c..._.Cb"]};
const LEG={'B':T.BED,'T':T.TABLE,'b':T.BARREL,'S':T.SHELF,'H':T.HEARTH,'A':T.ANVIL,'c':T.CRATE,'k':T.SACK,'h':T.HAY,'O':T.OVEN,'R':T.RACK,'D':T.DUMMY,'N':T.COUNTER,'L':T.LOOM,'K':T.CAULDRON,'W':T.BENCH,'M':T.ARMOR,'P':T.DESK,'G':T.GRIND,'Z':T.WHEEL,'V':T.DIVAN,'F':T.FUR,'_':T.CARPET,'I':T.PILLAR,'X':T.ALTAR,'Y':T.THRONE,'t':T.TROUGH,'$':T.SLOTM,'J':T.FELT,'E':T.PEW};
const LOOTOF={smith:'smith',gforge:'smith',bakery:'bakery',healer:'healer',gbarr:'healer',h8:'healer',m2:'healer',tavern:'tavern',jarl:'tavern',guard:'guard',cbarr:'guard',gkeep:'guard'};
const STONEB={cbarr:1,gkeep:1,spal:1,gforge:1};
const LAY22={"casino": ["$.$.$.$.$.$.#S.P...S_C", "............#....V..__", ".__________.#V.......F", "____........#V....T...", "____........####.#####", "S...JJJI.........SSbbb", "S...JJJ........N....bb", "...............W.W.NNN", "V.JJJ..........T..T...", "V.JJJ..........T..T...", "..........___......TTb", "M..I...I..___..I.....M", "M.........___........M"], "werk": ["SWW...S#M......M#SP...PS", "......c#........#.......", "c.....c#..I..I..#..TT...", "W......#........#..TT...", "W......#........#.......", "cc....b#b......b#S.....S", "###.########.#####.#####", "________................", "________................", "________..........T....b", "________..............bb"], "tavern": ["B.c#B.c#B.c#B.c#BB.T", "B..#B..#B..#B..#BB._", "...#...#...#...#...S", "S..#S..#S..#S..#....", "#.###.###.###.###.##", "bbbbb..............H", ".TTTTT..............", "............TT......", ".TT.................", "...........TT.......", "b.................TT", "b.................C."], "tav": ["B.c#B.c#BB.T", "B..#B..#BB._", "##.###.###.#", "bbb........H", ".......TT...", ".TT.........", ".......TT...", "b..........b", "b..........c"], "potion": ["SKS..SSS", "........", "..NNNN..", "........", "B......b", "B.....Cb"], "keep2": ["S..I...Y...I..S", "_______________", "..I.........I..", "..........#####", "..TT......#B..S", "..TT......#B...", "..........#.._.", "M.........+....", "M.........#..C.", "C.........#####"]};
// v22: Räume aus ASCII-Plänen bauen ('#' Innenwand, '+' Durchgang)
function layRoom(b,L,floor,wall,loot){const r=makeRoom(b,L[0].length,L.length,floor,wall);for(let y=0;y<L.length;y++)for(let x=0;x<L[0].length;x++){const ch=L[y][x];if(ch==='#')F(r,x,y,wall);else if(ch==='C')CH_(r,x,y,loot||'home');else if(LEG[ch]!=null)F(r,x,y,LEG[ch]);}return r;}
const KIRCHE=['I...SXXS..CI','....____....','...______...','I.....__...I'].concat(...[0,1,2,3].map(()=>['..EEE__EEE..'.slice(0,12),'.....__.....','..EEE__EEE..','I....__....I'])).slice(0,20);
function bigKeep(b){const r=makeRoom(b,36,24,T.STONEF,T.SWALL),S=(x,y,t)=>F(r,x,y,t),wall=(x0,y0,x1,y1)=>{for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++)S(x,y,T.SWALL);};
 wall(8,0,8,10);wall(27,0,27,10);wall(0,11,35,11);wall(13,12,13,23);wall(22,12,22,23);wall(23,18,35,18);
 for(const [x,y] of [[17,11],[18,11],[13,16],[13,17],[22,14],[22,20],[8,5],[27,5],[4,11],[30,18]])S(x,y,T.STONEF);
 // Thronsaal
 S(17,1,T.THRONE);for(let y=2;y<=10;y++){S(17,y,T.CARPET);S(18,y,T.CARPET);}for(let y=12;y<=23;y++){S(17,y,T.CARPET);S(18,y,T.CARPET);}for(let x=15;x<=20;x++)S(x,1,x===17?T.THRONE:T.CARPET);
 [[11,3],[24,3],[11,7],[24,7],[14,5],[21,5]].forEach(([x,y])=>S(x,y,T.PILLAR));S(10,0,T.ARMOR);S(25,0,T.ARMOR);CH_(r,9,0,'keep');CH_(r,26,0,'keep');S(9,10,T.SHELF);S(26,10,T.SHELF);
 // Küche
 S(1,0,T.OVEN);S(2,0,T.OVEN);S(4,0,T.HEARTH);S(6,1,T.CAULDRON);S(3,4,T.TABLE);S(4,4,T.TABLE);S(3,7,T.TABLE);S(4,7,T.TABLE);S(0,9,T.SACK);S(0,10,T.SACK);S(1,10,T.BARREL);S(7,0,T.SHELF);S(7,9,T.BARREL);S(0,3,T.SHELF);
 // Waffenkammer
 S(29,0,T.RACK);S(31,0,T.RACK);S(33,0,T.RACK);S(35,2,T.ARMOR);S(35,4,T.ARMOR);S(35,6,T.ARMOR);S(31,6,T.DUMMY);S(34,10,T.CRATE);S(35,10,T.CRATE);S(28,10,T.ANVIL);
 // Festsaal
 for(let x=2;x<=10;x++){S(x,14,T.TABLE);S(x,20,T.TABLE);S(x,13,T.BENCH);S(x,21,T.BENCH);}S(6,12,T.HEARTH);S(0,23,T.BARREL);S(1,23,T.BARREL);S(12,23,T.BARREL);S(0,17,T.ARMOR);S(12,12,T.SHELF);for(let x=3;x<=9;x++)S(x,17,T.CARPET);
 // Flur
 [[15,14],[20,14],[15,19],[20,19]].forEach(([x,y])=>S(x,y,T.PILLAR));S(14,12,T.ARMOR);S(21,12,T.ARMOR);
 // Gemach des Fürsten
 S(33,12,T.BED);S(34,12,T.BED);S(33,13,T.BED);S(34,13,T.BED);S(25,12,T.DIVAN);S(35,16,T.SHELF);S(24,16,T.DESK);for(let y=14;y<=16;y++)for(let x=28;x<=31;x++)S(x,y,T.CARPET);S(35,12,T.LOOM);
 // Bibliothek
 for(const x of [23,24,25,26,28,29,31,32,33,34,35])S(x,19,T.SHELF);for(const x of [23,24,25,26,27,28,29,31,32,33,34,35])S(x,23,T.SHELF);S(28,21,T.DESK);S(32,21,T.DESK);S(25,21,T.CARPET);S(26,21,T.CARPET);
 r.name='Schloss Eichenhain';r.zones=[[9,0,26,10,'Thronsaal'],[0,0,7,10,'Schlossküche'],[28,0,35,10,'Waffenkammer'],[0,12,12,23,'Festsaal'],[14,12,21,23,'Schlossflur'],[23,12,35,17,'Gemach des Fürsten'],[23,19,35,23,'Bibliothek']];return r;}
function themeOf(b){const n=b.name||'';if(/_farm$/.test(b.id))return null;if(/Fischer|Flößer/.test(n))return'fisher';if(/Holzhauer|Holzfäller|Köhler|Schnitzer|Bogenmacher/.test(n))return'wood';if(/Web/.test(n))return'weave';if(/Jäger/.test(n))return'hunt';if(/Kräuter/.test(n))return null;if(/Mannschaft|Wach|Kerker|Späher|Gesinde/.test(n))return'barr';if(/Quartier|Lager|Hehler/.test(n))return'store';if(/Halle|Horst|Vogt|Feste/.test(n))return'hall';if(/Runen/.test(n))return'rune';if(/Wasser/.test(n))return'water';if(/Torf/.test(n))return'peat';if(/Schildschmiede/.test(n))return null;if(/Lehm|Reet|Kate|Haus/.test(n)&&!/Handelshaus|Pfarrhaus|Dein Haus|Holgers/.test(n))return'home'+Math.floor(h2(b.x,b.y,57)*3);return null;}
// v55: Dungeons mit eigenem Grundriss je Art (Höhle, Keller, Ruine, Schrein, Grab) – zufällig, aber fest je Dungeon
const DSIZE={cave:[16,12],hut:[13,10],wtower:[14,11],shrine:[15,11],pyramid:[16,13]};
function dungeonLayout(b){const K=b.kind,sz=DSIZE[K]||[14,11],w=sz[0],h=sz[1],stone=K!=='hut';const r=makeRoom(b,w,h,K==='pyramid'?T.SAND:stone?T.STONEF:T.WOOD,stone?T.SWALL:T.IWALL);
 let sd=0;const rn=()=>h2(b.x*7+(sd++),b.y*3+sd*5,991);const cx=Math.floor(w/2);
 const SP=[[3,4],[w-4,4],[cx,6],[2,h-4],[w-3,h-4]];const keep=new Set();const K_=(x,y)=>x+','+y;
 for(let y=h-3;y<h;y++)for(let x=cx-1;x<=cx+1;x++)keep.add(K_(x,y));for(let y=1;y<=4;y++)for(let x=cx-2;x<=cx+2;x++)keep.add(K_(x,y));for(const [x,y] of SP)for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++)keep.add(K_(x+dx,y+dy));keep.add(K_(1,0));keep.add(K_(w-2,0));keep.add(K_(1,1));keep.add(K_(w-2,1));
 const put=[];const S=(x,y,t)=>{if(x<0||y<0||x>=w||y>=h||keep.has(K_(x,y)))return;F(r,x,y,t);put.push([x,y]);};
 if(K==='cave'){for(let i=0;i<6;i++){const bx=1+Math.floor(rn()*(w-2)),by=1+Math.floor(rn()*(h-2)),n=2+Math.floor(rn()*3);for(let j=0;j<n;j++)S(bx+Math.floor(rn()*3)-1,by+Math.floor(rn()*3)-1,b.snow&&rn()<.5?T.ICE:T.ROCK);}
  if(!b.snow){const px=2+Math.floor(rn()*(w-5)),py=h-5;for(let y=0;y<2;y++)for(let x=0;x<3;x++)S(px+x,py+y,T.WATER);}for(let i=0;i<5;i++)S(Math.floor(rn()*w),Math.floor(rn()*h),rn()<.5?T.MUSH:T.BONES);}
 else if(K==='hut'){for(let i=0;i<5;i++){const bx=Math.floor(rn()*w),by=Math.floor(rn()*h);S(bx,by,rn()<.5?T.BARREL:T.CRATE);S(bx+1,by,T.CRATE);}S(2,2,T.TABLE);S(w-3,2,T.TABLE);S(1,h-2,T.HAY);S(w-2,h-2,T.BED);for(let i=0;i<4;i++)S(Math.floor(rn()*w),Math.floor(rn()*h),T.BONES);}
 else if(K==='wtower'){for(let y=2;y<h-3;y+=3){S(2,y,T.PILLAR);S(w-3,y,T.PILLAR);}for(let y=5;y<h-3;y+=2)for(let x=4;x<w-4;x++)if(Math.abs(x-cx)>1&&rn()<.55)S(x,y,T.PEW);S(cx,0,T.ALTAR);for(let i=0;i<5;i++)S(Math.floor(rn()*w),Math.floor(rn()*h),T.BONES);}
 else if(K==='shrine'){for(let y=1;y<h-1;y++){if(y%4!==2){S(3,y,T.LAVA);S(w-4,y,T.LAVA);}}for(const x of [1,w-2])for(let y=2;y<h-2;y+=3)S(x,y,T.PILLAR);S(cx,0,T.ALTAR);}
 else if(K==='pyramid'){for(let y=2;y<h-2;y+=2){S(2,y,T.PILLAR);S(w-3,y,T.PILLAR);}for(const x of [5,w-6])for(let y=6;y<h-4;y+=3)S(x,y,T.CRYPT);S(cx-1,0,T.ALTAR);S(cx+1,0,T.ALTAR);for(let i=0;i<4;i++)S(1+Math.floor(rn()*(w-2)),1+Math.floor(rn()*(h-2)),T.GOLD);for(let i=0;i<4;i++)S(Math.floor(rn()*w),Math.floor(rn()*h),T.BONES);}
 // Weg muss frei bleiben: von der Tür zu allen Spawnpunkten und Truhen
 const solid=(x,y)=>!!SOLIDS[map[(r.y0+y)*W+r.x0+x]];const reach=()=>{const seen=new Set([K_(cx,h-1)]),q=[[cx,h-1]];while(q.length){const [x,y]=q.pop();for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){const nx=x+dx,ny=y+dy,k=K_(nx,ny);if(nx<0||ny<0||nx>=w||ny>=h||seen.has(k)||solid(nx,ny))continue;seen.add(k);q.push([nx,ny]);}}return SP.concat([[cx,2],[1,1],[w-2,1]]).every(([x,y])=>seen.has(K_(x,y)));};
 let g=0;while(!reach()&&put.length&&g++<200){const [x,y]=put.splice(Math.floor(rn()*put.length),1)[0];F(r,x,y,K==='pyramid'?T.SAND:stone?T.STONEF:T.WOOD);}
 r.sp=SP;CH_(r,1,0,'dungeon');CH_(r,w-2,0,'dungeon');return r;}
// v61: Mehrkammer-Dungeons – Eingang, 4 Kammern, Schatzkammer, Bosskammer am Ende, Fallen je nach Dungeon-Art
let DGN=0;
const DTRAP={hut:['dart','bear','gas'],cellar:['dart','gas','spike'],witchhut:['gas','thorn','rune'],wolfden:['bear','spike','rock'],banditcave:['bear','dart','spike'],cave:['spike','rock','gas'],mine:['rock','spike','pit'],dwarf:['rock','spike','fire'],grotto:['spike','rock','bear'],icecave:['ice','rock','rune'],kristall:['rune','ice','rock'],shrine:['fire','pendel','rune'],mistgate:['rune','gas','pendel'],pyramid:['dart','sand','fire','spike'],sonnengrab:['dart','sand','pendel'],schlund:['sand','rock','spike'],zisterne:['gas','dart','spike'],wtower:['pendel','dart','rune'],abbey:['pendel','gas','dart'],huegelgrab:['pendel','spike','gas'],pestgruft:['gas','dart','bear'],rabenturm:['pendel','raven','dart'],dornengrab:['thorn','gas','spike'],koenigsgruft:['pendel','fire','rune']};
G.DTRAP=DTRAP;
function dungeonMulti(b){const K=b.kind,stone=K!=='hut'||['pestgruft','zisterne','cellar'].includes(b.id),w=31,h=24;
 const fl=K==='pyramid'?T.SAND:stone?T.STONEF:T.WOOD,wl=stone?T.SWALL:T.IWALL;
 const slot=DGN++;b._dslot=[WW+8+(slot%3)*35,800+Math.floor(slot/3)*29];
 const r=makeRoom(b,w,h,fl,wl);r.multi=1;
 let sd=0;const rn=()=>h2(b.x*7+(sd++)*13,b.y*3+sd*5,1991);const ri=(a,c)=>a+Math.floor(rn()*(c-a+1));
 for(let y=0;y<h;y++)for(let x=0;x<w;x++)F(r,x,y,wl);
 const carve=(x0,y0,x1,y1)=>{for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++)F(r,x,y,fl);};
 const s=rn()<.5?'L':'R',o=s==='L'?'R':'L';const COL={L:[0,8],M:[10,20],R:[22,30]},ROW={A:[9,14],B:[16,23]};const Z={};
 const zone=(n,c,rw)=>{const [x0,x1]=COL[c],[y0,y1]=ROW[rw];carve(x0,y0,x1,y1);Z[n]={x0,y0,x1,y1};};
 zone('ent','M','B');zone('b1',s,'B');zone('a1',s,'A');zone('a2','M','A');zone('a3',o,'A');zone('tre',o,'B');carve(2,0,28,7);Z.boss={x0:2,y0:0,x1:28,y1:7};
 const keep=new Set(),K_=(x,y)=>x+','+y,kp=(x,y,rr)=>{for(let dy=-rr;dy<=rr;dy++)for(let dx=-rr;dx<=rr;dx++)keep.add(K_(x+dx,y+dy));};
 const gap=(x0,y0,x1,y1)=>{carve(x0,y0,x1,y1);for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++)kp(x,y,1);};
 const gx=s==='L'?9:21,gxo=s==='L'?21:9,sc=COL[s],oc=COL[o];
 const g1=ri(18,20);gap(gx,g1,gx,g1+1);const g2=ri(sc[0]+2,sc[1]-3);gap(g2,15,g2+1,15);const g3=ri(10,12);gap(gx,g3,gx,g3+1);
 const g4=ri(10,12);gap(gxo,g4,gxo,g4+1);const g5=ri(oc[0]+2,oc[1]-3);gap(g5,15,g5+1,15);const g6=ri(oc[0]+2,oc[1]-3);gap(g6,8,g6+1,8);
 // Tür, Bossplatz
 for(let y=19;y<h;y++)kp(15,y,1);kp(15,2,2);
 const zc=n=>{const z=Z[n];return[Math.floor((z.x0+z.x1)/2),Math.floor((z.y0+z.y1)/2)];};
 const cl=(n,x,y)=>{const z=Z[n];return[Math.max(z.x0+1,Math.min(z.x1-1,x)),Math.max(z.y0+1,Math.min(z.y1-1,y))];};
 const SP=[];const addSp=(n,dx,dy)=>{const [cx,cy]=zc(n);const p=cl(n,cx+dx,cy+dy);SP.push(p);kp(p[0],p[1],1);};
 addSp('b1',-1,0);addSp('b1',2,1);addSp('a1',0,-1);addSp('a1',-2,1);addSp('a2',-3,0);addSp('a2',3,0);addSp('a2',0,1);addSp('a3',0,0);addSp('a3',2,-1);addSp('tre',0,-1);
 // Truhen
 const CHS=[];const chAt=(x,y)=>{CHS.push([x,y]);kp(x,y,1);};const tz=Z.tre;chAt(tz.x0+1,tz.y1);chAt(tz.x1-1,tz.y1);chAt(Z.a2.x0,Z.a2.y0);chAt(2,0);chAt(28,0);
 // Höhlen: unregelmäßige Ecken
 if(K==='cave')for(const n of ['ent','b1','a1','a2','a3','tre']){const z=Z[n];for(const [cx,cy,dx,dy] of [[z.x0,z.y0,1,1],[z.x1,z.y0,-1,1],[z.x0,z.y1,1,-1],[z.x1,z.y1,-1,-1]]){if(keep.has(K_(cx,cy)))continue;const n2=ri(1,3);for(let i=0;i<n2;i++){const x=cx+(i%2)*dx,y=cy+(i>1?dy:0);if(!keep.has(K_(x,y)))F(r,x,y,wl);}}}
 // Fallen
 const TL=DTRAP[b.id]||DTRAP[K]||['spike','dart','gas'];r.traps=[];const used=new Set();
 const okT=(x,y)=>!keep.has(K_(x,y))&&!used.has(K_(x,y));
 const placeT=(n,k)=>{const z=Z[n];for(let tries=0;tries<30;tries++){const x=ri(z.x0+1,z.x1-1),y=ri(z.y0+1,z.y1-1);let ok=okT(x,y);if(k==='sand'||k==='thorn')ok=ok&&okT(x+1,y)&&okT(x,y+1)&&okT(x+1,y+1);if(k==='pendel')ok=ok&&x-1>=z.x0&&x+1<=z.x1;if(!ok)continue;
   const tr={k,x:r.x0+x,y:r.y0+y,ph:rn()*6,z:{x0:r.x0+z.x0,y0:r.y0+z.y0,x1:r.x0+z.x1,y1:r.y0+z.y1}};
   if(k==='dart'){const lx=x-z.x0,rx=z.x1-x;tr.dir=lx>rx?1:-1;tr.sx=r.x0+(tr.dir>0?z.x0:z.x1);tr.ex=r.x0+(tr.dir>0?z.x1:z.x0);}
   r.traps.push(tr);for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++)used.add(K_(x+dx,y+dy));return;}};
 const path=['b1','a1','a2','a3'];let ti=ri(0,TL.length-1);for(const n of path){placeT(n,TL[ti++%TL.length]);if(n==='a2'||rn()<.25)placeT(n,TL[ti++%TL.length]);}placeT('tre',TL[ti++%TL.length]);if(rn()<.3)placeT('ent',TL[ti%TL.length]);
 for(const tr of r.traps)for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++)keep.add(K_(tr.x-r.x0+dx,tr.y-r.y0+dy));
 // Einrichtung je Art
 const put=[];const S=(x,y,t)=>{if(x<0||y<0||x>=w||y>=h||keep.has(K_(x,y))||map[(r.y0+y)*W+r.x0+x]!==fl)return;F(r,x,y,t);put.push([x,y]);};
 const rz=n=>{const z=Z[n];return[ri(z.x0,z.x1),ri(z.y0,z.y1)];};const ZN=['ent','b1','a1','a2','a3','tre'];
 const PR=K==='cave'?[T.ROCK,T.ROCK,T.MUSH,T.BONES]:K==='hut'?[T.BARREL,T.CRATE,T.BONES,T.HAY,T.SHELF,T.TABLE,T.BARREL]:K==='wtower'?[T.PILLAR,T.PEW,T.BONES,T.SHELF]:K==='shrine'?[T.PILLAR,T.BONES]:K==='pyramid'?[T.PILLAR,T.CRYPT,T.BONES,T.GOLD]:[T.BONES];
 for(const n of ZN){const c=ri(3,6);for(let i=0;i<c;i++){const [x,y]=rz(n);S(x,y,PR[Math.floor(rn()*PR.length)]);}}
 if(K==='cave'&&!b.snow){const [x,y]=rz('a2');S(x,y,T.WATER);S(x+1,y,T.WATER);}
 for(const x of [5,25])for(const y of [2,5])S(x,y,stone?T.PILLAR:T.BARREL);
 if(K==='wtower'||K==='shrine'||K==='pyramid')S(15,0,T.ALTAR);
 if(K==='shrine'){for(let y=1;y<=6;y++){if(y!==3&&y!==4){S(9,y,T.LAVA);S(21,y,T.LAVA);}}}
 if(K==='hut'){S(3,1,T.TABLE);S(27,1,T.TABLE);}
 for(const [x,y] of CHS)CH_(r,x,y,'dungeon');
 // Erreichbarkeit: Tür -> alle Spawns, Truhen (Nachbarfeld), Fallen, Boss
 const solid=(x,y)=>!!SOLIDS[map[(r.y0+y)*W+r.x0+x]];
 const reach=()=>{const seen=new Set([K_(15,h-1)]),q=[[15,h-1]];while(q.length){const [x,y]=q.pop();for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){const nx=x+dx,ny=y+dy,k=K_(nx,ny);if(nx<0||ny<0||nx>=w||ny>=h||seen.has(k)||solid(nx,ny))continue;seen.add(k);q.push([nx,ny]);}}
  const nb=(x,y)=>[[1,0],[-1,0],[0,1],[0,-1]].some(([dx,dy])=>seen.has(K_(x+dx,y+dy)));
  return SP.every(([x,y])=>seen.has(K_(x,y)))&&seen.has(K_(15,2))&&CHS.every(([x,y])=>nb(x,y))&&r.traps.every(t=>seen.has(K_(t.x-r.x0,t.y-r.y0)));};
 let g=0;while(!reach()&&put.length&&g++<300){const [x,y]=put.splice(Math.floor(rn()*put.length),1)[0];F(r,x,y,fl);}
 // Sichtbarkeit: jede Kammer wird erst beim Betreten aufgedeckt
 {const ZO=['ent','b1','a1','a2','a3','tre','boss'];const zid=new Int8Array(w*h).fill(-1);ZO.forEach((n,k)=>{const z=Z[n];for(let y=z.y0;y<=z.y1;y++)for(let x=z.x0;x<=z.x1;x++)zid[y*w+x]=k;});
  const fl_=(x,y)=>x>=0&&y>=0&&x<w&&y<h&&!SOLIDS[map[(r.y0+y)*W+r.x0+x]]||(x>=0&&y>=0&&x<w&&y<h&&map[(r.y0+y)*W+r.x0+x]===T.CHEST);
  const vm=new Uint8Array(w*h);for(let i=0;i<w*h;i++)if(zid[i]>=0)vm[i]=1<<zid[i];
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=y*w+x;if(zid[i]>=0||!fl_(x,y))continue;let m=0;for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){const nx=x+dx,ny=y+dy;if(nx<0||ny<0||nx>=w||ny>=h)continue;const j=ny*w+nx;if(zid[j]>=0)m|=1<<zid[j];}if(!m)for(const [dx,dy] of [[2,0],[-2,0],[0,2],[0,-2]]){const nx=x+dx,ny=y+dy;if(nx<0||ny<0||nx>=w||ny>=h)continue;const j=ny*w+nx;if(zid[j]>=0)m|=1<<zid[j];}vm[i]=m;}
  const vm2=vm.slice();for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=y*w+x;if(vm[i])continue;let m=0;for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){const nx=x+dx,ny=y+dy;if(nx<0||ny<0||nx>=w||ny>=h)continue;m|=vm[ny*w+nx];}vm2[i]=m;}
  r.vmask=vm2;r.zid=zid;r.zrect=ZO.map(n=>Z[n]);}
 r.sp=SP;r.zones=[[tz.x0,tz.y0,tz.x1,tz.y1,'Schatzkammer'],[2,0,28,7,'Kammer des Wächters'],[Z.ent.x0,Z.ent.y0,Z.ent.x1,Z.ent.y1,'Eingangshalle']];
 r.okReach=reach();return r;}
const DVAR={hut:['ghoul','spider','skeleton','zombie'],wolfden:['wolf','wolf','fox','shadowhound'],cellar:['ghoul','zombie','shaman','skeleton'],banditcave:['bandit','archer','trapper','goblin'],wtower:['zombie','witch','skeleton','ghost'],grotto:['orc','goblin','troll','shaman'],cave:['spider','spider','wasp','slime'],mine:['golem','greydwarf','kobold','orc'],icecave:['frostslime','icewolf','draugr','icewitch'],shrine:['imp','lavaslime','salamander','knight'],pyramid:['mummy','scorpion','jackal','basilisk'],abbey:['wraith','skeleton','banshee','pilzling'],witchhut:['witch','ghoul','wisp','thornvine'],dwarf:['greydwarf','golem','kobold','troll'],mistgate:['sucher','zecke','gjall','runenwirker'],zisterne:['rat','skorpling','tarantel','rat'],schlund:['scorpion','golem','basilisk','orc'],sonnengrab:['mummy','scorpion','skeleton','skarcher'],kristall:['golem','icewitch','frostslime','griffin'],huegelgrab:['skeleton','skarcher','draugr','ghoul']};G.DVAR=DVAR;
function furnish(b){let r;const k=b.id;
 {const e=window.AKE&&window.AKE(STADT?'aldmark':'',k);if(e){r=makeRoom(b,e.plan[0].length,e.plan.length,T[e.boden],T[e.wand]);r.einr=e;for(let y=0;y<r.h;y++)for(let x=0;x<r.w;x++){const ch=e.plan[y][x],f=e.feld(x,y);if(ch==='C')CH_(r,x,y,e.beute);else if(f)F(r,x,y,T[f[0]]);else if(ch==='#')F(r,x,y,T[e.wand]);else if(LEG[ch]!=null)F(r,x,y,LEG[ch]);}if(e.zonen)r.zones=e.zonen;if(e.roul)r.roul={x:r.x0+e.roul[0],y:r.y0+e.roul[1]};if(e.show)r.show=e.show;if(e.gast){const g=e.gast;r.guest=[r.x0+g[0],r.y0+g[1],r.x0+g[2],r.y0+g[3]];}return;}}
 if(k==='keep'){bigKeep(b);return;}
 if(k==='h4'){r=makeRoom(b,24,13,T.WOOD,T.IWALL);return;}
 if(k==='casino'){r=layRoom(b,LAY22.casino,T.WOOD,T.IWALL,'tavern');r.zones=[[13,0,21,3,'Büro des Inhabers']];for(let y=8;y<=9;y++)for(let x=9;x<=11;x++)F(r,x,y,T.FELT);r.roul={x:r.x0+9,y:r.y0+8};return;}// v23: Roulette-Tisch
 if(k==='werk'){r=layRoom(b,LAY22.werk,T.WOOD,T.IWALL);r.zones=[[0,0,6,5,'Schreinerei Holger'],[8,0,15,5,'Gartenkunst Flora'],[17,0,23,5,'Baumeister Baldur'],[0,7,7,10,'Schaufenster']];r.show=[[1,7],[4,7]];return;}
 if(k==='tavern'){r=layRoom(b,LAY22.tavern,T.WOOD,T.IWALL,'tavern');r.guest=[r.x0+16,r.y0,r.x0+19,r.y0+3];r.zones=[[16,0,19,3,'Gästezimmer']];return;}
 if(b.tx22==='tav'){r=layRoom(b,LAY22.tav,T.WOOD,T.IWALL,'tavern');r.guest=[r.x0+8,r.y0,r.x0+11,r.y0+1];r.zones=[[8,0,11,1,'Gästezimmer']];return;}
 if(b.tx22==='potion'||k==='trank'){r=layRoom(b,LAY22.potion,T.WOOD,T.IWALL,'healer');return;}
 if(b.tx22==='smith'){r=layRoom(b,LAYOUT.smith,T.STONEF,T.IWALL,'smith');return;}
 if(/Kräuter/.test(b.name||'')&&!LAYOUT[k]){r=layRoom(b,LAYOUT.m2,T.WOOD,T.IWALL,'healer');return;}if(/Schildschmiede/.test(b.name||'')&&!LAYOUT[k]){r=layRoom(b,LAYOUT.smith,T.STONEF,T.IWALL,'smith');return;}
 if(b.tx22==='keep'){r=layRoom(b,LAY22.keep2,T.STONEF,T.SWALL,'keep');return;}
 {const th=!LAYOUT[k]&&b.kind==='house'&&!b.wild&&themeOf(b);if(th){r=layRoom(b,THEMES[th],/barr|hall|rune|store/.test(th)&&/Kerker|Wach|Feste|Halle|Runen/.test(b.name||'')?T.STONEF:T.WOOD,/rune|hall/.test(th)&&/Runen|Nebel|Feste/.test(b.name||'')?T.SWALL:T.IWALL,th==='barr'?'guard':'home');return;}}
 if(b.kind==='house'&&!b.wild&&!LAYOUT[k]&&b.status!==1&&b.status!=null){const st=b.status;
  if(st===0){r=makeRoom(b,7,5,T.STRAW,T.IWALL);F(r,0,0,T.HAY);F(r,0,1,T.BED);F(r,5,0,T.HEARTH);F(r,6,0,T.SACK);F(r,6,1,T.BARREL);F(r,3,2,T.TABLE);F(r,6,3,T.CRATE);CH_(r,0,4,'home');return;}
  if(st===2){r=makeRoom(b,9,6,T.WOOD,T.IWALL);F(r,0,0,T.BED);F(r,1,0,T.BED);F(r,0,1,T.BED);F(r,1,1,T.BED);F(r,7,0,T.HEARTH);F(r,8,0,T.SHELF);F(r,4,0,T.SHELF);F(r,4,2,T.TABLE);F(r,5,2,T.TABLE);F(r,8,3,T.BARREL);for(let x=3;x<=6;x++)F(r,x,4,T.CARPET);F(r,0,4,T.DESK);CH_(r,8,5,'home');return;}
  if(st===3){r=makeRoom(b,11,7,T.WOOD,T.IWALL);F(r,0,0,T.BED);F(r,1,0,T.BED);F(r,0,1,T.BED);F(r,1,1,T.BED);F(r,9,0,T.HEARTH);F(r,10,0,T.SHELF);F(r,4,0,T.SHELF);F(r,5,0,T.SHELF);F(r,3,3,T.TABLE);F(r,4,3,T.TABLE);F(r,5,3,T.TABLE);F(r,10,3,T.DIVAN);F(r,10,4,T.DIVAN);F(r,0,5,T.DESK);F(r,0,3,T.ARMOR);for(let y=2;y<=5;y++)for(let x=7;x<=8;x++)F(r,x,y,T.CARPET);CH_(r,10,6,'home');return;}}
 if(LAYOUT[k]&&b.kind==='house'){const L=LAYOUT[k];r=makeRoom(b,L[0].length,L.length,STONEB[k]||k==='smith'?T.STONEF:T.WOOD,STONEB[k]?T.SWALL:T.IWALL);for(let y=0;y<L.length;y++)for(let x=0;x<L[0].length;x++){const ch=L[y][x];if(ch==='C')CH_(r,x,y,LOOTOF[k]||'home');else if(LEG[ch]!=null)F(r,x,y,LEG[ch]);}return;}
 if(b.kind==='keep'){r=makeRoom(b,12,9,T.STONEF,T.SWALL);F(r,6,0,T.THRONE);for(let y=1;y<9;y++)for(let x=5;x<=7;x++)F(r,x,y,T.CARPET);[[2,2],[9,2],[2,6],[9,6]].forEach(([x,y])=>F(r,x,y,T.PILLAR));F(r,0,4,T.TABLE);F(r,0,5,T.TABLE);F(r,11,4,T.TABLE);F(r,11,5,T.TABLE);F(r,3,0,T.SHELF);F(r,8,0,T.SHELF);CH_(r,0,0,'keep');CH_(r,11,0,'keep');return;}
 if(b.kind==='chapel'&&(STADT||SEEH)){b._dslot=[WW+125,700];r=layRoom(b,KIRCHE,T.STONEF,T.SWALL,'chapel');return;}
 if(b.kind==='chapel'){r=makeRoom(b,8,8,T.STONEF,T.SWALL);F(r,3,0,T.ALTAR);F(r,4,0,T.ALTAR);for(let y=1;y<8;y++){F(r,3,y,T.CARPET);F(r,4,y,T.CARPET);}for(const y of [2,4,6]){for(const x of [0,1,2,5,6,7])F(r,x,y,T.PEW);}CH_(r,7,0,'chapel');return;}
 if(b.wild&&b.peace){const stone=b.kind!=='hut';r=makeRoom(b,14,11,stone?T.STONEF:T.WOOD,stone?T.SWALL:T.IWALL);CH_(r,1,0,'dungeon');CH_(r,12,0,'dungeon');return;}
 if(b.wild){r=dungeonMulti(b);return;}
 if(k==='tavern'||k==='jarl'){r=makeRoom(b,10,7,T.WOOD,T.IWALL);for(let x=1;x<=5;x++)F(r,x,1,T.TABLE);for(let x=0;x<=4;x++)F(r,x,0,T.BARREL);F(r,9,0,T.HEARTH);F(r,7,3,T.TABLE);F(r,8,3,T.TABLE);F(r,1,4,T.TABLE);F(r,2,4,T.TABLE);F(r,8,5,T.TABLE);F(r,0,6,T.BARREL);CH_(r,9,6,k==='jarl'?'keep':'tavern');return;}
 if(k==='smith'){r=makeRoom(b,8,6,T.STONEF,T.IWALL);F(r,3,0,T.HEARTH);F(r,4,0,T.HEARTH);F(r,4,2,T.ANVIL);F(r,0,0,T.SHELF);F(r,0,1,T.SHELF);F(r,0,2,T.SHELF);F(r,7,0,T.BARREL);F(r,7,1,T.CRATE);CH_(r,7,5,'smith');return;}
 if(k==='bakery'){r=makeRoom(b,8,6,T.WOOD,T.IWALL);F(r,1,0,T.HEARTH);F(r,2,0,T.HEARTH);for(let x=4;x<=6;x++)F(r,x,1,T.TABLE);F(r,7,0,T.BARREL);F(r,7,1,T.BARREL);F(r,0,3,T.SHELF);F(r,0,4,T.SHELF);CH_(r,7,5,'bakery');return;}
 if(k==='healer'){r=makeRoom(b,6,5,T.WOOD,T.IWALL);F(r,0,0,T.SHELF);F(r,1,0,T.SHELF);F(r,2,0,T.SHELF);F(r,5,0,T.BED);F(r,5,1,T.BED);F(r,2,2,T.TABLE);F(r,2,3,T.CARPET);F(r,3,3,T.CARPET);CH_(r,0,4,'healer');return;}
 if(k==='guard'){r=makeRoom(b,8,6,T.WOOD,T.IWALL);F(r,0,0,T.BED);F(r,0,1,T.BED);F(r,0,3,T.BED);F(r,0,4,T.BED);F(r,7,0,T.SHELF);F(r,7,1,T.SHELF);F(r,7,2,T.SHELF);F(r,3,1,T.TABLE);F(r,4,1,T.TABLE);F(r,7,5,T.CRATE);CH_(r,1,5,'guard');return;}
 if(b.kind==='barn'){if(k==='barn'){r=makeRoom(b,9,6,T.STRAW,T.IWALL);[[0,0],[1,0],[2,0],[0,1],[1,1],[6,0],[7,0],[8,0],[8,1],[0,2]].forEach(([x,y])=>F(r,x,y,T.HAY));F(r,3,0,T.SHELF);F(r,4,0,T.SHELF);F(r,5,3,T.CART);F(r,6,3,T.CART);F(r,8,3,T.SACK);F(r,8,4,T.SACK);F(r,0,4,T.BARREL);F(r,0,5,T.CRATE);F(r,1,5,T.CRATE);CH_(r,8,5,'home');return;}
  r=makeRoom(b,11,7,T.STRAW,T.IWALL);for(const px of [2,5,8])for(let y=0;y<3;y++)F(r,px,y,T.STALL);for(const bx of [0,3,6,9]){F(r,bx,0,T.TROUGH);F(r,bx+1,0,T.HAY);}
  [[0,6],[0,5],[1,6],[10,6],[10,5]].forEach(([x,y])=>F(r,x,y,T.HAY));F(r,9,6,T.SACK);F(r,10,3,T.BARREL);CH_(r,10,4,'home');return;}
 r=makeRoom(b,8,6,T.WOOD,T.IWALL);F(r,0,0,T.BED);F(r,0,1,T.BED);F(r,6,0,T.HEARTH);F(r,7,0,T.BARREL);F(r,3,2,T.TABLE);F(r,4,2,T.TABLE);F(r,7,3,T.SHELF);F(r,3,4,T.CARPET);F(r,4,4,T.CARPET);CH_(r,0,5,'home');}
for(const b of BUILD){if(b.wild||b.status!=null)continue;const nm=b.name||'';b.status=/_farm$|^farm$/.test(b.id)||/Kate|Hütte|Bau\b|Torf/.test(nm)?0:/Handelshaus|Halle|Palast|Villa|Vogtshaus|Bäckerei|Schmiede|Alchemist|Basar|Feste|Jarl/.test(nm)||b.kind==='keep'?2:1;}
for(const b of BUILD)if(b.kind!=='mill'&&b.kind!=='stall'&&!b.kulisse)furnish(b);
if(SEEO){const b=BUILD.find(b=>b.id==='dornkeep');b.kind='keep';b.name='Dornenfeste';}// außen Burg, innen der alte Saal
{const gb=BUILD.find(b=>b.id==='h1');if(gb&&gb.room)gb.room.board={x:gb.room.x0+3,y:gb.room.y0};}
// v38: jedes Haus bekommt eigenen Boden, eigene Wände und eigenes Licht
const WOODV=[[[1,1,1],null],[[1.18,1.1,.96],'rgba(255,235,190,.16)'],[[.72,.66,.64],'rgba(25,12,4,.32)'],[[1.06,.82,.72],'rgba(150,45,20,.16)'],[[.94,.94,.9],'rgba(120,120,110,.12)']];
const STONEV=[[[1,1,1],null],[[1.1,1.0,.86],'rgba(230,200,140,.18)'],[[.8,.86,.94],'rgba(40,60,90,.2)']];
function roomStyle(r){if(r.sty)return r.sty;const h=h2(r.x0,r.y0,321),h3=h2(r.x0,r.y0,322),h4=h2(r.x0,r.y0,323);const n=(r.name||'')+' '+(r.b&&r.b.id||'');
 let lc,amb;const V=Math.floor(h*4);
 if(/Alchem|Trank|Kräuter|Heiler|healer|Lazarett|\bh8\b|\bm2\b|trank/.test(n)){lc=[.9,2.1,.9];amb=[[.5,.6,.48],[.24,.3,.22]];}
 else if(/Runen|Nebel/.test(n)){lc=[.8,1.6,2.5];amb=[[.46,.52,.68],[.2,.22,.32]];}
 else if(/Casino|Villa Fortunato/.test(n)){lc=[2.5,.9,.6];amb=[[.72,.48,.42],[.34,.2,.18]];}
 else if(/Kapelle|Pfarr|chapel/.test(n)){lc=[2.4,2.0,1.1];amb=[[.68,.62,.52],[.3,.28,.22]];}
 else if(/Wach|Kaserne|Kerker|Feste|Mannschaft|guard|cbarr/.test(n)){lc=[2.0,1.3,.6];amb=[[.52,.52,.58],[.24,.24,.28]];}
 else{lc=[[2.2,1.1,.35],[2.4,1.6,.6],[2.0,.9,.3],[2.3,1.4,.8]][V];amb=[[[.62,.5,.38],[.32,.24,.16]],[[.68,.58,.46],[.34,.28,.2]],[[.56,.44,.34],[.28,.2,.13]],[[.64,.55,.48],[.3,.26,.2]]][V];}
 const stone=r.floor===T.STONEF,fv=stone?STONEV[Math.floor(h3*STONEV.length)]:WOODV[Math.floor(h3*WOODV.length)];
 const pl=!r.dungeon&&!stone&&r.floor!==T.STRAW&&!r.player&&h4<.4;const wv=WOODV[Math.floor(h4*7)%WOODV.length];
 return r.sty={lc,amb,ft:fv[0],f2:fv[1],wt:pl?[1,1,1]:wv[0],w2:pl?'rgba(232,218,188,.6)':wv[1],pl};}
G.roomStyle=roomStyle;
const roomAt=(tx,ty)=>ROOMS.find(r=>tx>=r.x0-1&&tx<=r.x0+r.w&&ty>=r.y0-1&&ty<=r.y0+r.h);
G.ROOMS=ROOMS;G.roomAt=roomAt;G.room=null;
function hgt(x,y){if(x>WW+1)return 0;let h=0;{const sd=Math.hypot(x-G.SUMMIT.x-.5,y-G.SUMMIT.y-.5);if(sd<6.5)h+=7.2;else if(sd<11)h+=7.2*(.5+.5*Math.cos(Math.PI*(sd-6.5)/4.5));}const dc=Math.hypot(x-HILL.x,y-HILL.y);{const cdx=Math.max(CASTLE.x0-.5-x,0,x-CASTLE.x1-1.5),cdy=Math.max(CASTLE.y0-.5-y,0,y-CASTLE.y1-1.5),cd=Math.hypot(cdx,cdy);if(cd<10){const k=cd<=.6?1:.5*(1+Math.cos(Math.PI*Math.min(1,(cd-.6)/9.4)));h+=HILL.h*k*(STADT?sm(RV-1,RV-9,cV(x-.5,y-.5)):1);}}
 const dv=cV(x-.5,y-.5),st=SEEO&&x>SX-160&&x<SX+172&&y>SY-150&&y<SY+120?SEE.tief(x-SX,y-SY):99,sv=SEEH?dv:RV+(st<0?st*1.5:st);if(SEE&&sv<RV+3){const X=x-SX,Y=y-SY,a=Math.atan2(Y+72,X),i=Math.hypot(X/33,(Y+72)/27)-.05*Math.sin(a*5+1)-.03*Math.sin(a*11);h-=1.25*sm(RV+1.5,RV-.6,sv)*sm(.94,1.06,i);}let out=sm(RV,RV+8,dv)*(1-(dc<HILL.r+4?sm(HILL.r+4,HILL.r-2,dc):0));for(const tw of TOWNS){const dt=Math.hypot(x-tw.x,y-tw.y);out*=tw.see?sm(1,26,st):sm(tw.r+1,tw.r+7,dt);}
 const b=biome(x,y);
 if(out>0){h+=(noise(x/13,y/13,77)-.5)*1.7*out;h+=(noise(x/40,y/40,78)-.5)*2.2*out;
  if(b==='peaks'){const rg=noise(x/6,y/6,SEED+31);h+=(1.5+noise(x/9,y/9,91)*4.5+Math.max(0,rg-.45)*9)*out;}
  else if(y<320){h+=noise(x/7,y/7,88)*(x>600?2.4:1.6)*sm(330,280,y)*out;}
  if(b==='desert'||b==='dune')h+=Math.sin(x*.21+noise(x/8,y/8,92)*4)*.45*out;}
 if(y>840){const [dcn]=segD(x,y,CANYON);const cw=canyonW(x,y);if(dcn<cw+3){const k=sm(cw+2.2,cw-.3,dcn);let ramp=0;for(let i=0;i<RLIST.length;i+=6){if(Math.abs(RLIST[i]-x)<3&&Math.abs(RLIST[i+1]-y)<3){ramp=1;break;}}h-=k*(ramp?2.2:3.6);}}
 const dl=Math.hypot(x-LAIR.x,y-LAIR.y);if(dl<24)h+=4.5*.5*(1+Math.cos(Math.PI*(HORT?Math.max(0,dl-11)/13:dl/24)));
 return h;}
G.flags={barrier:false};
const tileAt=(tx,ty)=>(tx<0||ty<0||tx>=W||ty>=H)?T.ROCK:map[ty*W+tx];
const VDS=new Uint8Array(W*H);G.VDS=VDS;// v22: aufgestellte Möbel/Deko blockieren
const isSolidT=t=>SOLIDS[t]||(t===T.BARRIER&&!G.flags.barrier)||(t===T.MISTW&&!(G.mistOpen&&G.mistOpen()));
const walkTile=(tx,ty)=>!isSolidT(tileAt(tx,ty))&&!VDS[ty*W+tx];
// v21: Bäume blockieren nur am Stamm (kleiner Kreis) – Wälder sind durchquerbar
// am Baumstamm vorbeigleiten statt hängen zu bleiben
function treeSlide(nx,ny,sp){const P=G.P;const ax=P.x+nx*16,ay=P.y+ny*16,tx=Math.floor(ax/TILE),ty=Math.floor(ay/TILE);let best=null;for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){const qx=tx+dx,qy=ty+dy;if(tileAt(qx,qy)!==T.TREE)continue;const cx=(qx+.5)*TILE,cy=(qy+.62)*TILE,d=Math.hypot(cx-ax,cy-ay);if(!best||d<best.d)best={cx,cy,d};}if(!best)return;
 let px=-ny,py=nx;if((best.cx-P.x)*px+(best.cy-P.y)*py>0){px=-px;py=-py;}const sx=P.x+px*sp*.9+nx*sp*.3,sy=P.y+py*sp*.9+ny*sp*.3;if(canMoveP(sx,sy,10)){P.x=sx;P.y=sy;}}
const trunkHit=(px,py,tx,ty)=>{const dx=px-(tx+.5)*TILE,dy=py-(ty+.62)*TILE;return dx*dx+dy*dy<49;};
// v47: niedrige, flache Steine (etwa halbe Spielergröße) – man kann draufspringen und darüber laufen
const lowRock=(tx,ty)=>tx<WW&&tileAt(tx,ty)===T.ROCK&&(k=>k>=.4&&k<.75)(h2(tx,ty,14))&&!oreAt(tx,ty);G.lowRock=lowRock;
const solidPx=(px,py)=>{const tx=Math.floor(px/TILE),ty=Math.floor(py/TILE),t=tileAt(tx,ty);if(VDS[ty*W+tx]&&tx>=0&&ty>=0&&tx<W)return true;if((t===T.TREE||t===T.DEAD)&&tx<WW)return false;return isSolidT(t);};
// Kreis gegen Stamm: zwischen zwei benachbarten Bäumen passt man immer hindurch
const trunkNear=(x,y,r)=>{const tx=Math.floor(x/TILE),ty=Math.floor(y/TILE),lim=r*.6+5;for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){const qx=tx+dx,qy=ty+dy;const tq=qx<WW?tileAt(qx,qy):0;if(tq!==T.TREE&&tq!==T.DEAD)continue;const ex=x-(qx+.5)*TILE,ey=y-(qy+.62)*TILE;if(ex*ex+ey*ey<lim*lim)return true;}return false;};
// v37: Schafkoppeln mit festen Zäunen + echte Schafe
// Platz für das Gehege eines Hofs: links neben dem Haus, sonst rechts, dahinter oder in der Nähe. Nie auf Wegen, Beeten oder vor einer Haustür.
function gehegePlatz(b){if(b.pen)return b.pen;const frei=new Set([T.GRASS,T.GRASS2,T.DGRASS,T.FLOWER,T.DIRT,T.SAND,T.SNOW,T.ASH,T.SWAMP]),ok=(ox,oy)=>{const x0=Math.floor(b.x+ox),x1=Math.floor(b.x+ox+3.4),y0=Math.floor(b.y+oy),y1=Math.floor(b.y+oy+3);for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++)if(!frei.has(map[y*W+x]))return false;for(let y=y0-1;y<=y1+1;y++)for(let x=x0-1;x<=x1+1;x++)if(map[y*W+x]===T.WATER)return false;
  for(const q of BUILD)if(q!==b&&!q.wild&&x0<=q.door.tx+1&&x1>=q.door.tx-1&&y0<=q.y+q.h+(q.kind==='keep'?6:2)&&y1>=q.y+q.h)return false;return true;};
 const L=[[-4.2,.2],[b.w+.8,.2],[-4.2,-1.8],[b.w+.8,-1.8],[.2,-3.8],[-4.2,1.2],[b.w+.8,1.2]];for(let r=2;r<13;r++)for(let k=0;k<24;k++){const a=k/24*6.283;L.push([Math.round(b.w/2-1.7+Math.cos(a)*(r+3))+.2,Math.round(Math.sin(a)*(r+3))+.2]);}
 for(const [x,y] of L)if(ok(x,y))return b.pen=[x,y];return b.pen=[-4.2,.2];}
G.gehegePlatz=gehegePlatz;
let PENS=null;function pens(){if(PENS)return PENS;PENS=[];for(const b of BUILD){if(b.annex!=='pen')continue;const gp=gehegePlatz(b),px=(b.x+gp[0])*TILE,pz=(b.y+gp[1])*TILE,pw=3.4*TILE,pd=3*TILE;const segs=[[px,pz,px+pw,pz],[px,pz+pd,px+pw,pz+pd],[px,pz,px,pz+pd],[px+pw,pz,px+pw,pz+pd*.5]];PENS.push({b,px,pz,pw,pd,segs,gx:px+pw,gy:pz+pd*.75});}return PENS;}
G.pens=pens;
const penSegD=(x,y,s)=>{const dx=s[2]-s[0],dy=s[3]-s[1],l=dx*dx+dy*dy||1;let t=((x-s[0])*dx+(y-s[1])*dy)/l;t=Math.max(0,Math.min(1,t));return Math.hypot(x-s[0]-t*dx,y-s[1]-t*dy);};
function penBlock(x,y,r){if(x>=WW*TILE)return false;for(const p of pens()){if(x<p.px-r-6||x>p.px+p.pw+r+6||y<p.pz-r-6||y>p.pz+p.pd+r+6)continue;for(const s2 of p.segs)if(penSegD(x,y,s2)<r+3)return true;}return false;}
G.penBlock=penBlock;
function sheepBlock(x,y,r){if(!G.sheep)return false;for(const sh of G.sheep){if(sh.st==='in')continue;if(Math.abs(sh.x-x)<r+12&&Math.abs(sh.y-y)<r+12&&Math.hypot(sh.x-x,sh.y-y)<r+10)return true;}return false;}
const canMove=(x,y,r)=>!solidPx(x-r,y-r)&&!solidPx(x+r,y-r)&&!solidPx(x-r,y+r)&&!solidPx(x+r,y+r)&&!trunkNear(x,y,r)&&!penBlock(x,y,r);
const solidPP=(px,py)=>{const tx0=Math.floor(px/TILE),ty0=Math.floor(py/TILE),t=tileAt(tx0,ty0);if(VDS[ty0*W+tx0]&&tx0>=0&&ty0>=0&&tx0<W)return true;const p=G.P;if((t===T.TREE||t===T.DEAD)&&tx0<WW)return false;if(t===T.LEDGE)return!(p&&(p.z>13||p.onLedge));if(t===T.ROCK&&lowRock(tx0,ty0))return!(p&&(p.z>8||p.onRock||p.onLedge));if(t===T.CLIMB)return false;return isSolidT(t);};
const canMoveP=(x,y,r)=>!solidPP(x-r,y-r)&&!solidPP(x+r,y-r)&&!solidPP(x-r,y+r)&&!solidPP(x+r,y+r)&&!trunkNear(x,y,r)&&!penBlock(x,y,r)&&!sheepBlock(x,y,r);
G.canMoveP=canMoveP;G.isSolidT=isSolidT;
function sheepInit(){G.sheep=[];for(const p of pens()){for(let i=0;i<4;i++){const x=p.px+TILE*(.7+Math.random()*(p.pw/TILE-1.4)),y=p.pz+TILE*(.6+Math.random()*(p.pd/TILE-1.2));G.sheep.push({p,i,x,y,tx:x,ty:y,w:Math.random()*3,st:'out',path:null,face:1,mv:0,bl:Math.random()});}}}
function sheepTick(dt){if(!G.sheep)sheepInit();const h=hourOf((P.dayT||0)%DAYLEN);
 for(const sh of G.sheep){const p=sh.p,b=p.b;if(G.room||Math.abs(sh.x-P.x)>TILE*45||Math.abs(sh.y-P.y)>TILE*45){/* weit weg: Zustand direkt setzen */const outT=h>=7+sh.i*.12&&h<19.5+sh.i*.12;if(outT&&sh.st==='in'){sh.st='out';sh.x=p.px+p.pw*.5;sh.y=p.pz+p.pd*.5;sh.tx=sh.x;sh.ty=sh.y;}else if(!outT&&sh.st!=='in'){sh.st='in';}continue;}
  const outT=h>=7+sh.i*.12&&h<19.5+sh.i*.12,door=b.door?{x:(b.door.tx+.5)*TILE,y:(b.door.ty+1.1)*TILE}:{x:p.gx+TILE,y:p.gy};
  if(outT&&sh.st==='in'){sh.st='walk';sh.x=door.x;sh.y=door.y;sh.path=[{x:p.gx+TILE*.6,y:p.gy},{x:p.gx-TILE*.6,y:p.gy},{x:p.px+TILE*(.7+Math.random()*(p.pw/TILE-1.4)),y:p.pz+TILE*(.6+Math.random()*(p.pd/TILE-1.2))}];sh.after='out';}
  else if(!outT&&sh.st==='out'){sh.st='walk';sh.path=[{x:p.gx-TILE*.6,y:p.gy},{x:p.gx+TILE*.6,y:p.gy},door];sh.after='in';}
  if(sh.st==='in')continue;
  let tx,ty,sp=38;if(sh.st==='walk'){const wp=sh.path[0];tx=wp.x;ty=wp.y;sp=52;if(Math.hypot(tx-sh.x,ty-sh.y)<6){sh.path.shift();if(!sh.path.length){sh.st=sh.after;sh.tx=sh.x;sh.ty=sh.y;sh.w=1+Math.random()*3;}}}
  else{sh.w-=dt;if(sh.w<=0&&Math.hypot(sh.tx-sh.x,sh.ty-sh.y)<4){sh.tx=p.px+TILE*(.6+Math.random()*(p.pw/TILE-1.2));sh.ty=p.pz+TILE*(.55+Math.random()*(p.pd/TILE-1.1));sh.w=2+Math.random()*5;}tx=sh.tx;ty=sh.ty;}
  const dx=tx-sh.x,dy=ty-sh.y,d=Math.hypot(dx,dy);sh.mv=0;if(d>2){const st=Math.min(d,sp*dt);let nx=sh.x+dx/d*st,ny=sh.y+dy/d*st;const pd2=Math.hypot(nx-P.x,ny-P.y);if(pd2<20){const ax=(nx-P.x)/(pd2||1),ay=(ny-P.y)/(pd2||1);nx+=ax*12*dt*4;ny+=ay*12*dt*4;}
   if(sh.st==='walk'||!penBlock(nx,ny,6)){sh.x=nx;sh.y=ny;sh.mv=1;}else{sh.tx=sh.x;sh.ty=sh.y;sh.w=.5;}if(Math.abs(dx)>1)sh.face=dx>0?1:-1;}}}
G.sheepTick=sheepTick;
const vDist=(px,py)=>cV(px/TILE-.5,py/TILE-.5);
const inSafe=(px,py)=>{if(px>=WW*TILE)return !(G.room&&G.room.dungeon);const tx=px/TILE,ty=py/TILE;if(vDist(px,py)<RV-.4||inCastle(Math.floor(tx),Math.floor(ty)))return true;if(G.runeSafe&&G.runeSafe(px,py))return true;return orteBei(tx,ty).some(t=>!townHostile(t)&&Math.hypot(tx-t.x-.5,ty-t.y-.5)<t.r-.4);};
const monBlocked=(px,py)=>{const tx=px/TILE,ty=py/TILE;if(vDist(px,py)<RV+.6||inCastle(Math.floor(tx),Math.floor(ty)))return true;return orteBei(tx,ty).some(t=>!townHostile(t)&&Math.hypot(tx-t.x-.5,ty-t.y-.5)<t.r+1.2);};
Object.assign(G,{TILE,WW,W,H,VCX,VCY,RV,CR,STADT,TORE,SEE,SEEH,SEEO,SX,SY,BURG2,inBurg2,cV,CH,T,map,biome:(x,y)=>{const b=biome(x,y);return b==='dune'?'desert':b==='heath'?'swamp':b;},biomeL:biome,BL,zoneLevel,dV,hgt,CASTLE,inCastle,HILL,CAMP,CRYPT,LAIR,BANDITS,ASHVALE,RAUB,LEGION,CITADEL,HUNT,SCHWC,CANYON,ZN,GC,BUILD,TOWNS,WAYS,tileAt,isSolidT,walkTile,solidPx,canMove,monBlocked,vDist,inSafe,townAt,SOLIDS});

// ===================== Gegenstände =====================
const RAR=[{n:'Gewöhnlich',c:'#a6a6a6',d:'#6b6b6b'},{n:'Ungewöhnlich',c:'#41c94a',d:'#23852b'},{n:'Selten',c:'#3d8bff',d:'#1f5fd1'},{n:'Episch',c:'#b14cff',d:'#7d22c9'},{n:'Legendär',c:'#ffb300',d:'#b87500'},{n:'Mythisch',c:'#ff2d55',d:'#c8002a'}];
const RMULT=[1,1.08,1.17,1.27,1.38,1.5];const RMULT_OLD=[1,1.4,1.85,2.4,3.1,4.2];
const pw=l=>4+l*1.8+.06*l*l;G.pw=pw;
function rollRar(t){const r=Math.random()*100;let a=0;for(let i=5;i>=0;i--){a+=t[i];if(r<a)return i;}return 0;}
const METAL=['#b8bcc2','#d0d6dc','#e8eef6','#a9ecff','#ffd970','#ff7a96'];
const AFX={melee:v=>`+${v}% Nahkampfschaden`,ranged:v=>`+${v}% Fernkampfschaden`,spell:v=>`+${v}% Zauberschaden`,hp:v=>`+${v} Lebenspunkte`,defp:v=>`+${v}% Rüstung`,res:v=>`+${v}% Resistenz (Gift & Magie)`,spd:v=>`+${v}% Lauftempo`,crit:v=>`+${v}% Krit-Schaden`,regen:v=>`+${v} LP/Sek. Regeneration`,luck:v=>`+${v}% Beute-Chance`};
const AFX_SUF={melee:' der Stärke',ranged:' des Falken',spell:' des Arkanen',hp:' des Lebens',defp:' der Festung',res:' der Reinheit',spd:' des Windes',crit:' der Präzision',regen:' der Heilung',luck:' des Glücks'};
const SLOTN={weapon:'Waffe',helm:'Helm',chest:'Brustrüstung',legs:'Beinschutz',boots:'Stiefel',ring:'Ring',amulet:'Amulett'};
const WKIND={
 sword:{n:'schwert',cls:'melee',m:1,cd:.45,reach:46,arc:.95,sp:'Hieb im Bogen vor dir, ausgewogen',mat:'metal'},
 axe:{n:'streitaxt',cls:'melee',m:1.18,cd:.58,reach:46,arc:1.1,sp:'langsamer, breiter Hieb',mat:'metal'},
 mace:{n:'streitkolben',cls:'melee',m:1.32,cd:.7,reach:42,arc:.95,stag:1,sp:'wuchtig: stößt weit zurück und unterbricht Angriffe',mat:'metal'},
 dagger:{n:'dolch',cls:'melee',m:.72,cd:.24,reach:32,arc:.8,sp:'sehr kurz, sehr schnell, +8% Krit',mat:'metal'},
 spear:{n:'speer',cls:'melee',m:1.05,cd:.5,reach:94,arc:.2,thrust:1,sp:'nur gerader Stich nach vorn, größte Reichweite',mat:'metal'},
 halberd:{n:'hellebarde',cls:'melee',m:1.35,cd:.76,reach:86,arc:.3,thrust:1,sp:'schwerer gerader Stich, sehr große Reichweite',mat:'metal'},
 greatsword:{n:'zweihänder',cls:'melee',m:1.6,cd:.88,reach:56,arc:1.4,sp:'riesiger, langsamer Rundhieb',mat:'metal'},
 warhammer:{n:'kriegshammer',cls:'melee',m:1.75,cd:.98,reach:44,arc:1,stag:1,stun:.25,sp:'betäubt mit 25 % Chance, wirft zurück',mat:'metal'},
 flail:{n:'morgenstern',cls:'melee',m:1.42,cd:.8,reach:52,arc:1.6,stag:1,sp:'weit schwingend, unterbricht Angriffe',mat:'metal'},
 scythe:{n:'sense',cls:'melee',m:1.3,cd:.72,reach:64,arc:2.3,sp:'fast Rundumschlag – nur Sensenmänner tragen sie',mat:'metal'},
 bow:{n:'bogen',cls:'ranged',m:.8,cd:.5,range:330,spd:560,proj:'arrow',sp:'mittlere Reichweite, volle Bewegung beim Schießen',mat:'wood'},
 longbow:{n:'langbogen',cls:'ranged',m:.74,cd:.4,range:520,spd:820,proj:'arrow',draw:.6,sp:'schnellste Schussfolge, größte Reichweite, langsamer beim Zielen',mat:'wood'},
 crossbow:{n:'armbrust',cls:'ranged',m:1.95,cd:1.3,range:400,spd:880,proj:'bolt',pierce:1,kbk:2,sp:'langsam nachladen, massiver Schaden, durchschlagend',mat:'wood'},
 tome_fire:{mana:14,n:'Zauberbuch des Feuers',cls:'magic',m:1,cd:.8,range:320,spd:330,proj:'fire',elem:'fire',sp:'Feuerball, setzt in Brand',mat:'tome'},
 tome_frost:{mana:11,n:'Zauberbuch des Frostes',cls:'magic',m:.9,cd:.72,range:330,spd:380,proj:'frost',elem:'frost',sp:'Frostlanze, verlangsamt',mat:'tome'},
 tome_storm:{mana:12,n:'Zauberbuch der Blitze',cls:'magic',m:.82,cd:.62,range:300,spd:560,proj:'storm',elem:'storm',sp:'Blitz, springt über',mat:'tome'},
 tome_light:{mana:10,n:'Zauberbuch des Lichts',cls:'magic',m:.78,cd:.7,range:310,spd:420,proj:'light',elem:'holy',sp:'Lichtstrahl, heilt dich',mat:'tome'},
};
const SETS={
 ritter:{n:'Ritter',defm:1,mat:'metal',prim:'melee',pieces:{helm:'Ritterhelm',chest:'Ritterharnisch',legs:'Ritterbeinschienen',boots:'Rittersabatons'},b2:'+15% Nahkampfschaden',b4:'+25% Nahkampfschaden, +10% Krit',c:'#c0c6d0',fx:(s,n)=>{if(n>=2)s.melee+=15;if(n>=4){s.melee+=25;s.crit+=10;}}},
 waldlaeufer:{n:'Waldläufer',defm:.75,mat:'leather',prim:'ranged',pieces:{helm:'Waldläuferkappe',chest:'Waldläuferweste',legs:'Waldläuferhose',boots:'Waldläuferstiefel'},b2:'+15% Fernkampfschaden',b4:'+25% Fernkampfschaden, +15% Tempo',c:'#6a8a3a',fx:(s,n)=>{if(n>=2)s.ranged+=15;if(n>=4){s.ranged+=25;s.spd+=15;}}},
 waechter:{n:'Wächter',defm:1.35,mat:'metal',prim:'defp',pieces:{helm:'Wächterhelm',chest:'Wächterpanzer',legs:'Wächterbeinschutz',boots:'Wächterstiefel'},b2:'+20% Rüstung',b4:'+40% Rüstung, +15% Leben',c:'#7a8090',fx:(s,n)=>{if(n>=2)s.defp+=20;if(n>=4){s.defp+=40;s.hpPct+=15;}}},
 heiler:{n:'Heiler',defm:.7,mat:'cloth',prim:'res',pieces:{helm:'Heilerhaube',chest:'Heilerrobe',legs:'Heilerhose',boots:'Heilerschuhe'},b2:'+30% Resistenz gegen Gift & Magie',b4:'+60% Resistenz, +2% LP pro Sek.',c:'#f0f0e0',fx:(s,n)=>{if(n>=2)s.res+=30;if(n>=4){s.res+=30;s.regenPct+=2;}}},
 magier:{n:'Magier',defm:.6,mat:'cloth',prim:'spell',pieces:{helm:'Magierhut',chest:'Magierrobe',legs:'Magierhose',boots:'Magierschuhe'},b2:'+15% Zauberschaden',b4:'+30% Zauberschaden, 20% schnellere Zauber',c:'#5a3aa8',fx:(s,n)=>{if(n>=2)s.spell+=15;if(n>=4){s.spell+=30;s.castFast=1;}}},
};
Object.assign(SETS,{
 pelz:{n:'Pelz',theme:'clim',clim:'cold',defm:.85,mat:'leather',mats:['Schafsfell','Wolfsfell','Bärenfell','Eisbärenfell','Frostwolf','Yeti','Wintergeist'],prim:'defp',pieces:{helm:'Pelzmütze',chest:'Pelzmantel',legs:'Pelzhose',boots:'Fellstiefel'},b2:'Kälteschutz (je Teil 25 %)',b4:'Voller Kälteschutz, +10% Rüstung',c:'#d8c8a8',fx:(s,n)=>{if(n>=4)s.defp+=10;}},
 hitze:{n:'Wüstenschutz',theme:'clim',clim:'heat',defm:.7,mat:'cloth',mats:['Leinen','Baumwolle','Seide','Sonnenseide','Oasenseide','Dschinnseide','Götterseide'],prim:'res',pieces:{helm:'Sonnenturban',chest:'Kühlgewand',legs:'Leinenhose',boots:'Sandschuhe'},b2:'Hitzeschutz (je Teil 25 %)',b4:'Voller Hitzeschutz, +15% Resistenz',c:'#f0e6c8',fx:(s,n)=>{if(n>=4)s.res+=15;}},
 pharao:{n:'Pharaonen',theme:'sah',defm:1,mat:'metal',mats:['Leinen','Kupfer','Bronze','Gold','Sonnengold','Pharaonen','Götter'],prim:'melee',pieces:{helm:'Nemes-Kopftuch',chest:'Brustkragen',legs:'Königsschurz',boots:'Pharaonensandalen'},b2:'+15% Nahkampfschaden',b4:'+25% Nahkampfschaden, +10% Leben',c:'#d8a830',fx:(s,n)=>{if(n>=2)s.melee+=15;if(n>=4){s.melee+=25;s.hpPct+=10;}}},
 nomade:{n:'Wüstennomaden',theme:'sah',defm:.75,mat:'leather',mats:['Ziegenleder','Kamelleder','Gazellenleder','Krokodilleder','Löwenleder','Sphinxleder','Drachenleder'],prim:'ranged',pieces:{helm:'Wüstenturban',chest:'Nomadenmantel',legs:'Pluderhose',boots:'Dünenstiefel'},b2:'+15% Fernkampfschaden',b4:'+25% Fernkampfschaden, +15% Tempo',c:'#c8a070',fx:(s,n)=>{if(n>=2)s.ranged+=15;if(n>=4){s.ranged+=25;s.spd+=15;}}},
 unsterblich:{n:'Unsterblichen',theme:'sah',defm:1.35,mat:'metal',mats:['Kupfer','Bronze','Eisen','Damaszener','Sonnenstahl','Achämeniden','Götter'],prim:'defp',pieces:{helm:'Schuppenhaube',chest:'Schuppenpanzer der Unsterblichen',legs:'Schuppenbeinschutz',boots:'Persische Stiefel'},b2:'+20% Rüstung',b4:'+40% Rüstung, +15% Leben',c:'#7a6a4a',fx:(s,n)=>{if(n>=2)s.defp+=20;if(n>=4){s.defp+=40;s.hpPct+=15;}}},
 wasserpr:{n:'Wasserpriester',theme:'sah',defm:.7,mat:'cloth',mats:['Leinen','Baumwoll','Byssus','Seiden','Perlen','Quell','Götter'],prim:'res',pieces:{helm:'Priesterhaube der Quellen',chest:'Gewand der Quellen',legs:'Wickelrock der Quellen',boots:'Tempelsandalen'},b2:'+30% Resistenz gegen Gift & Magie',b4:'+60% Resistenz, +2% LP pro Sek.',c:'#3a8aa8',fx:(s,n)=>{if(n>=2)s.res+=30;if(n>=4){s.res+=30;s.regenPct+=2;}}},
 dornritter:{n:'Dornenritter',theme:'mor',defm:1,mat:'metal',mats:['Rost','Eisen','Schwarzeisen','Dornstahl','Nachtstahl','Raben','Schatten'],prim:'melee',pieces:{helm:'Dornenhelm',chest:'Dornenharnisch',legs:'Dornenbeinschienen',boots:'Dornenstiefel'},b2:'+15% Nahkampfschaden',b4:'+25% Nahkampfschaden, +10% Krit',c:'#4a3a42',fx:(s,n)=>{if(n>=2)s.melee+=15;if(n>=4){s.melee+=25;s.crit+=10;}}},
 rabenjaeger:{n:'Rabenjäger',theme:'mor',defm:.75,mat:'leather',mats:['Krähen','Raben','Nachtraben','Aaskrähen','Galgen','Totenvogel','Schatten'],prim:'ranged',pieces:{helm:'Rabenmaske',chest:'Federmantel',legs:'Rabenhose',boots:'Krallenstiefel'},b2:'+15% Fernkampfschaden',b4:'+25% Fernkampfschaden, +15% Tempo',c:'#2a2a30',fx:(s,n)=>{if(n>=2)s.ranged+=15;if(n>=4){s.ranged+=25;s.spd+=15;}}},
 grabwacht:{n:'Grabwächter',theme:'mor',defm:1.35,mat:'metal',mats:['Rost','Eisen','Schwarzeisen','Grabstahl','Gruft','Knochen','Schatten'],prim:'defp',pieces:{helm:'Grabhelm',chest:'Gruftpanzer',legs:'Grabbeinschutz',boots:'Gruftstiefel'},b2:'+20% Rüstung',b4:'+40% Rüstung, +15% Leben',c:'#5a5a58',fx:(s,n)=>{if(n>=2)s.defp+=20;if(n>=4){s.defp+=40;s.hpPct+=15;}}},
 pestarzt:{n:'Pestarzt',theme:'mor',defm:.7,mat:'leather',mats:['Wachs','Leder','Öl','Pech','Schierling','Tollkirschen','Schatten'],prim:'res',pieces:{helm:'Schnabelmaske',chest:'Wachsmantel',legs:'Lederbeinlinge',boots:'Pestarztstiefel'},b2:'+30% Resistenz gegen Gift & Magie',b4:'+60% Resistenz, +2% LP pro Sek.',c:'#3a3428',fx:(s,n)=>{if(n>=2)s.res+=30;if(n>=4){s.res+=30;s.regenPct+=2;}}},
 nekromant:{n:'Nekromanten',theme:'mor',defm:.6,mat:'cloth',mats:['Leichentuch','Grabtuch','Totenseiden','Gruft','Knochen','Seelen','Schatten'],prim:'spell',pieces:{helm:'Knochenkrone',chest:'Totenrobe',legs:'Gruftrock',boots:'Schattenschuhe'},b2:'+15% Zauberschaden',b4:'+30% Zauberschaden, 20% schnellere Zauber',c:'#3a2a4a',fx:(s,n)=>{if(n>=2)s.spell+=15;if(n>=4){s.spell+=30;s.castFast=1;}}},
 kleopatra:{n:'Kleopatra',theme:'sah',defm:.6,mat:'cloth',mats:['Leinen','Baumwoll','Byssus','Seiden','Goldfaden','Sonnen','Götter'],prim:'spell',pieces:{helm:'Kobra-Diadem',chest:'Seidengewand der Königin',legs:'Plisseerock',boots:'Goldsandalen'},b2:'+15% Zauberschaden',b4:'+30% Zauberschaden, 20% schnellere Zauber',c:'#2a6a9a',fx:(s,n)=>{if(n>=2)s.spell+=15;if(n>=4){s.spell+=30;s.castFast=1;}}}});
const MAT={metal:['Kupfer','Bronze','Eisen','Stahl','Mithril','Adamant','Drachen'],wood:['Kiefern','Eschen','Eiben','Ulmen','Elfen','Weltbaum','Drachenknochen'],leather:['Leder','Wildleder','Wolfsleder','Bärenleder','Wyvernleder','Greifenleder','Drachenleder'],cloth:['Leinen','Woll','Seiden','Mondseiden','Sternen','Himmels','Götter'],gem:['Kupfer','Silber','Gold','Saphir','Rubin','Smaragd','Sternen'],tome:['Abgegriffenes','Altes','Gelehrtes','Arkanes','Uraltes','Verbotenes','Göttliches']};
const band=l=>clamp(Math.floor((l-1)/4.4),0,6);
const SLM={helm:.6,chest:1,legs:.8,boots:.5};
const STACK={beere:{name:'Waldbeeren',type:'food',heal:6,ic:'🍒',desc:'Eine Handvoll wilder Beeren von einem Busch. Schmecken säuerlich und heilen 6 LP.',price:2,sell:1},beer:{name:'Bier',type:'food',heal:5,beer:1,desc:'Frisch gezapftes Bier aus der Taverne. Prost! Ab 3 Bier bist du betrunken, ab 10 kippst du um.',price:6,sell:2},met:{name:'Honigmet',type:'food',heal:10,beer:2,desc:'Starker Honigmet – zählt wie 2 Bier.',price:14,sell:5},bread:{name:'Brot',type:'food',heal:40,desc:'Heilt 40 LP. Tippen zum Essen.',price:8,sell:3},carrot:{name:'Karotte',type:'food',heal:25,plant:'carrot',desc:'Heilt 25 LP. Kann auch nahe Wasser gepflanzt werden.',price:4,sell:2},
 potion:{name:'Heiltrank',type:'food',pct:.5,desc:'Heilt 50 % deiner LP und heilt Gift. Tippen zum Trinken.',price:30,sell:10},potion2:{name:'Großer Heiltrank',type:'food',pct:1,desc:'Heilt alle LP und alle Zustände.',price:90,sell:30},
 seed:{name:'Weizensaat',type:'seed',plant:'wheat',desc:'Pflanzen: auf Gras/Erde nahe Wasser (max. 4 Felder) oder auf Ackerfeldern.',price:2,sell:1},hseed:{name:'Heilkrautsamen',type:'seed',plant:'herb',desc:'Pflanzen nahe Wasser. Heilkraut wird bei Mara zu Heiltränken.',price:6,sell:2},
 arrow:{name:'Pfeile',type:'ammo',desc:'Munition für Bogen und Langbogen. Jeder Schuss verbraucht einen Pfeil.',price:1,pack:20,sell:0},bolt:{name:'Armbrustbolzen',type:'ammo',desc:'Munition für die Armbrust. Jeder Schuss verbraucht einen Bolzen.',price:2,pack:12,sell:0},
 mpotion:{name:'Manatrank',type:'food',mana:.6,desc:'Füllt 60 % deines Manas auf. Tippen zum Trinken.',price:25,sell:8},
 wheat:{name:'Weizen',type:'material',desc:'Für Bäcker Bernd.',sell:2},herb:{name:'Heilkraut',type:'material',desc:'3 Heilkraut → 1 Heiltrank bei Heilerin Mara.',sell:4},ear:{name:'Goblin-Ohr',type:'quest',desc:'Für Wache Otto.',sell:0}};
// ===== v21 (Teil 3A): Garten, Holz, Gerichte =====
const FOODC=[['salat','Salat','🥬',[35,55],'leaf','#7ccf4a',18,4],['rbete','Rote Bete','🟣',[40,60],'root','#8a1a3a',22,5],['radies','Radieschen','🔴',[25,40],'root','#e03a4a',12,3],['kohl','Kohl','🥬',[55,80],'leaf','#9ad07a',30,7],['tomate','Tomate','🍅',[45,70],'vine','#e8302a',20,5],['kuerbis','Kürbis','🎃',[70,100],'pumpkin','#f08a1a',45,12],['zwiebel','Zwiebel','🧅',[40,60],'root','#e0c080',14,4],['lauch','Lauch','🥬',[45,65],'tall','#d8f0b0',16,4],['mais','Mais','🌽',[55,85],'corn','#f0d040',24,6],['gurke','Gurke','🥒',[40,60],'vine','#3a8a2a',16,4],['ruebe','Rübe','🟤',[40,60],'root','#e8d0a0',20,5],['spinat','Spinat','🥬',[30,45],'leaf','#2e7a2a',14,4],['erdbeere','Erdbeeren','🍓',[40,65],'vine','#e02040',18,6],['paprika','Paprika','🫑',[45,70],'vine','#e8a020',18,5],['knoblauch','Knoblauch','🧄',[45,65],'root','#f0ece0',12,5]];
const FLOWC=[['sonnenblume','Sonnenblume','🌻','#f8c818'],['rose','Rose','🌹','#d81e3a'],['kornblume','Kornblume','💠','#3a6ae8'],['mohn','Mohn','🌺','#e8281e'],['lavendel','Lavendel','💜','#9a7ae0'],['tulpe','Tulpe','🌷','#f05a8a'],['gaensebl','Gänseblümchen','🌼','#ffffff'],['veilchen','Veilchen','🪻','#6a3ab0'],['ringelbl','Ringelblume','🏵️','#f89a1a'],['lilie','Lilie','⚜️','#f8f0f0']];
const TREEC=[['eiche','Eiche','oak'],['birke','Birke','birch'],['kiefer','Kiefer','pine'],['weide','Weide','willow'],['ahorn','Ahorn','maple'],['kirsche','Kirschbaum','cherry']];
for(const [id,n,ic,,,col,heal,sl] of FOODC){STACK[id]={name:n,type:'food',heal,ic,desc:`Frische Feldfrucht. Heilt ${heal} LP. Zutat für Gerichte beim Bäcker.`,price:sl*3,sell:sl,crop:1};STACK['s_'+id]={name:n+'-Samen',type:'seed',plant:id,ic:'🌱',desc:'Lebensmittel-Saat: Boden erst mit der Harke lockern, max. 3 Felder von Wasser entfernt säen, dann mit der Gießkanne gießen.',price:3+Math.round(sl*.6),sell:1};}
for(const [id,n,ic,col] of FLOWC){STACK['fl_'+id]={name:n,type:'material',ic,desc:'Frisch gepflückte Blume. Hübsch – und der Gärtner kauft sie.',sell:4,flower:1};STACK['f_'+id]={name:n+'-Samen',type:'seed',plant:'fl_'+id,ic:'🌸',desc:'Blumensaat: wächst überall auf Gras und Erde (auch außerhalb der Mauern), ohne Gießen. Nicht auf Wasser, Lava oder Wegen.',price:5,sell:1};}
for(const [id,n] of TREEC)STACK['t_'+id]={name:n+'-Setzling',type:'seed',plant:'tr_'+id,ic:'🌳',desc:'Setzling: auf Gras oder Erde mit etwas Platz drumherum pflanzen (auch außerhalb der Mauern). Wächst in etwa zwei Tagen zu einem Baum.',price:25,sell:6};
Object.assign(STACK,{harke:{name:'Harke',type:'tool',tool:'hoe',ic:'⛏️',desc:'In die Hand nehmen und auf ein Feld (3×3 um dich) klicken/tippen oder ⚔ drücken: lockert den Boden für Lebensmittel-Saat.',price:40,sell:12},
 kanne:{name:'Gießkanne',type:'tool',tool:'can',ic:'🚿',desc:'Gießt gesäte Felder (ein Guss hält einen Tag). Leer? Am Wasser auffüllen.',price:35,sell:10},
 axt:{name:'Holzfälleraxt',type:'tool',tool:'axe',ic:'🪓',desc:'In die Hand nehmen und auf Bäume schlagen: gibt Holz, Stöcke und manchmal Harz oder Setzlinge. Gefällte Bäume wachsen nach ein paar Tagen nach.',price:45,sell:12},
 holz:{name:'Holz',type:'material',ic:'🪵',desc:'Rohstoff vom Holzfällen. Zutat fürs Handwerk (Inventar → 🔨 Handwerk). Förster und Händler kaufen es.',sell:2,wood:1},
 stock:{name:'Stock',type:'material',ic:'🥢',desc:'Rohstoff vom Holzfällen. Zutat fürs Handwerk (Inventar → 🔨 Handwerk).',sell:1,wood:1},
 harz:{name:'Harz',type:'material',ic:'🟠',desc:'Seltener Rohstoff aus Baumrinde. Zutat fürs Handwerk (Inventar → 🔨 Handwerk).',sell:6,wood:1},
 // Bergbau: Rohstoffe aus Felsen, Barren aus dem Schmelzofen
 spitzhacke:{name:'Spitzhacke',type:'tool',tool:'pick',ic:'⛏️',desc:'In die Hand nehmen und auf Felsen schlagen: gibt Steine, und aus Felsen mit farbigen Adern Kohle und Erze. Abgebaute Felsen kommen nach ein paar Tagen wieder.',price:45,sell:12},
 stahlaxt:{name:'Stahlaxt',type:'tool',tool:'axe',pow:1,ic:'🪓',desc:'Selbst geschmiedet. Fällt Bäume mit deutlich weniger Schlägen als die Holzfälleraxt.',price:0,sell:30},
 stahlspitzhacke:{name:'Stahlspitzhacke',type:'tool',tool:'pick',pow:2,ic:'⛏️',desc:'Selbst geschmiedet. Baut Felsen und Erze mit zwei Schlägen weniger ab als die einfache Spitzhacke.',price:0,sell:40},
 stein:{name:'Stein',type:'material',ic:'🪨',desc:'Aus Felsen geschlagen. Baustoff für Schmelzofen, Wege und Feuerstellen.',sell:1,ore:1},
 kohle:{name:'Kohle',type:'material',ic:'⚫',desc:'Brennstoff für den Schmelzofen. Steckt in dunklen Felsen, lässt sich aber auch aus Holz brennen.',sell:2,ore:1}});
for(const [id,n,ic,v,wo,b,bv] of [['kupfer','Kupfer','🟠',3,'rund um die erste Stadt und in der Wüste','Weiches, rötliches Metall für Schmuck und Gießkannen.',8],['eisen','Eisen','🔩',4,'fast überall, am meisten in Bergen und kargem Land','Hartes Metall für Werkzeug, Waffen und Rüstung.',10],['silber','Silber','⚪',6,'in Schnee, Gebirge, Wüste und dunklen Wäldern','Edelmetall für Schmuck und feine Klingen.',14],['gold','Gold','🟡',9,'nur in gefährlichen Gegenden wie den Aschenbergen und dem Gebirge','Kostbares Metall für den besten Schmuck.',20]]){
 STACK[id+'erz']={name:n+'erz',type:'material',ic,desc:`Rohes Erz. Du findest es ${wo}. Im Schmelzofen wird daraus ein ${n}barren.`,sell:v,ore:1};STACK[id+'barren']={name:n+'barren',type:'material',ic:'🧱',desc:b,sell:bv,ore:1};}
// Gerichte vom Bäcker – zeitlich begrenzte Stärkungen (wie in Stardew Valley)
const BUFFN={spd:['💨','Tempo +15 %'],regen:['💚','Regeneration'],str:['💪','Stärke +15 %'],res:['🛡','Resistenz +15'],luck:['🍀','Glück +15'],sta:['⚡','Ausdauer +40'],hp:['❤','Leben +20 %'],mp:['🔮','Mana +40']};G.BUFFN=BUFFN;
const DISH=[['d_eintopf','Gemüseeintopf','🍲',{kohl:1,carrot:1,zwiebel:1},'regen',240,60],['d_salat','Gartensalat','🥗',{salat:1,tomate:1,gurke:1},'spd',240,35],['d_kuerbis','Kürbiskuchen','🥧',{kuerbis:1,wheat:2},'hp',300,50],['d_kraut','Kräuterbrot','🥖',{bread:1,knoblauch:1,herb:1},'res',300,45],['d_erdbeer','Erdbeertörtchen','🍰',{erdbeere:2,wheat:1},'luck',300,30],['d_mais','Maisfladen mit Paprika','🫓',{mais:1,paprika:1},'sta',300,40],['d_suppe','Rote-Bete-Suppe','🥣',{rbete:1,ruebe:1,radies:1},'str',240,45],['d_quiche','Spinatquiche','🥧',{spinat:1,lauch:1,wheat:1},'mp',300,40]];
for(const [id,n,ic,ing,bf,dur,heal] of DISH)STACK[id]={name:n,type:'food',heal,ic,buff:bf,dur,desc:`Heilt ${heal} LP und gibt ${Math.round(dur/60)} Min. ${BUFFN[bf][1]}.`,sell:Math.round(heal/3)+8};
G.DISH=DISH;
const PRE={
 scharf:{n:'Scharf',c:'w',dmg:.1},schnell:{n:'Schnell',c:'w',spd:.1},wuchtig:{n:'Wuchtig',c:'w',dmg:.15,spd:-.05},toedlich:{n:'Tödlich',c:'w',dmg:.08,crit:5},
 flink:{n:'Flink',c:'w',spd:.15,dmg:-.05},meister:{n:'Meisterhaft',c:'w',dmg:.12,spd:.08,crit:3},legendaer:{n:'Legendär',c:'w',dmg:.15,spd:.1,crit:5,best:1},
 stumpf:{n:'Stumpf',c:'w',dmg:-.15},traege:{n:'Träge',c:'w',spd:-.12},kaputt:{n:'Kaputt',c:'w',dmg:-.2,crit:-3},
 hart:{n:'Hart',c:'a',def:.1},bewacht:{n:'Bewacht',c:'a',def:.15},vital:{n:'Vital',c:'a',hp:4},gluecklich:{n:'Glücklich',c:'a',crit:2,luck:5},
 leichtfuss:{n:'Leichtfüßig',c:'a',mspd:4},wehrhaft:{n:'Wehrhaft',c:'a',def:.2,hp:3,best:1},bruechig:{n:'Brüchig',c:'a',def:-.15},schwer:{n:'Schwerfällig',c:'a',mspd:-4}};
const preCls=it=>it.type==='weapon'?'w':'a';
function rollPre(it){const ks=Object.keys(PRE).filter(k=>PRE[k].c===preCls(it));return pick(ks);}
const reqLvl=it=>!it||it.stack?0:Math.max(1,it.ilvl-2);
// Waffen über der eigenen Stufe: benutzbar, aber mit Abzügen, die mit jeder fehlenden Stufe wachsen. Volle Kraft ab reqLvl (zwei Stufen unter der Waffenstufe).
// Der Schaden wird auf das Maß der eigenen Stufe gestutzt und dann weiter gesenkt, eine zu hohe Waffe ist also nie stärker als eine gleich gute passende.
// Bonuswerte und besondere Fähigkeiten wirken erst mit voller Kraft. Ergebnis: {f: fehlende Stufen, ab, dmg, spd, kost} als Faktoren, sonst null
const ABZUG={dmg:.03,dmgMin:.5,spd:.03,spdMin:.7,kost:.05,kostMax:1.5};
function abzug(it,L){if(!it||it.stack||it.type!=='weapon')return null;L=L||(P&&P.level)||1;const ab=reqLvl(it),f=ab-L;if(f<=0)return null;
 return{f,ab,dmg:pw(L+2)/pw(Math.max(it.ilvl,L+2))*Math.max(ABZUG.dmgMin,1-ABZUG.dmg*f),spd:Math.max(ABZUG.spdMin,1-ABZUG.spd*f),kost:Math.min(ABZUG.kostMax,1+ABZUG.kost*f)};}G.abzug=abzug;
const iname=it=>it.pre&&PRE[it.pre]?`${it.name} «${PRE[it.pre].n}»`:it.name;
const reforgeCost=it=>Math.round(12+(4+pw(it.ilvl)*1.5)*(1+it.rarity*.6)*.9);
// wirksame Werte eines Gegenstands inkl. Präfix
function itemEff(it){const p=(it.pre&&PRE[it.pre])||{};const e={};if(it.dmg!=null){const K=WKIND[it.kind];e.dmg=Math.round(it.dmg*(1+(p.dmg||0)));e.cd=K.cd/(1+(p.spd||0));e.crit=(p.crit||0)+(it.kind==='dagger'?8:0);}
 if(it.def!=null)e.def=Math.round(it.def*(1+(p.def||0)));if(p.c==='a'){if(p.hp)e.hpPct=p.hp;if(p.crit)e.crit=p.crit;if(p.luck)e.luck=p.luck;if(p.mspd)e.spd=p.mspd;}return e;}
const mkStack=(id,n)=>({id,stack:true,count:n,rarity:0,type:STACK[id].type,name:STACK[id].name});
let uidC=1;
const AFPOOL={dornritter:['melee','hp','crit','defp'],rabenjaeger:['ranged','spd','crit','luck'],grabwacht:['defp','hp','res','regen'],pestarzt:['res','regen','hp','spell'],nekromant:['spell','crit','res','spd'],pharao:['melee','hp','crit','defp'],nomade:['ranged','spd','crit','luck'],unsterblich:['defp','hp','res','regen'],wasserpr:['res','regen','hp','spell'],kleopatra:['spell','crit','res','spd'],melee:['melee','crit','hp','spd','luck','regen'],ranged:['ranged','crit','spd','luck','hp'],magic:['spell','crit','regen','res','luck'],ritter:['melee','hp','crit','defp'],waldlaeufer:['ranged','spd','crit','luck'],waechter:['defp','hp','res','regen'],heiler:['res','regen','hp','spell'],magier:['spell','crit','res','spd'],jewel:['melee','ranged','spell','hp','crit','spd','regen','luck','res','defp']};
function afxVal(k,l,r){const M=RMULT[r];switch(k){case'melee':case'ranged':case'spell':return Math.round((3+l*.25)*M*.8);case'hp':return Math.round(pw(l)*1.3*M);case'defp':return Math.round((3+l*.2)*M*.7);case'res':return Math.round((4+l*.3)*M*.6);case'spd':return Math.round(2+r*1.6);case'crit':return Math.round(2+r*1.5+l*.06);case'regen':return Math.round((.3+pw(l)*.035)*M*10)/10;case'luck':return Math.round(3+r*3);}return 0;}
// o: {kind,set,name,boss,bossy,f,src}
const RARN=['Gewöhnlich','Ungewöhnlich','Selten','Episch','Legendär','Mythisch'];const UFXD=u=>{const a=[];if(u.xring!=null)a.push('zusätzlicher Ringplatz'+(u.xring>=5?'':' (bis '+RARN[u.xring]+')'));if(u.xamu!=null)a.push('zusätzlicher Amulettplatz'+(u.xamu>=5?'':' (bis '+RARN[u.xamu]+')'));if(u.ward)a.push('+'+u.ward+' % Widerstand');if(u.regen)a.push('+'+u.regen+' LP/s Regeneration');if(u.mspd)a.push('+'+u.mspd+' % Lauftempo');if(u.luck)a.push('+'+u.luck+' Glück');if(u.stun)a.push(Math.round(u.stun*100)+' % Betäubung');if(u.poison)a.push('vergiftet');if(u.burn)a.push('setzt in Brand');if(u.slow)a.push('verlangsamt Gegner');if(u.pierce)a.push('Pfeile durchschlagen');if(u.crit)a.push('+'+u.crit+' % Krit');if(u.ls)a.push(String(Math.round(u.ls*1000)/10).replace('.',',')+' % Lebensraub');if(u.light)a.push('+'+Math.round(u.light*100)+' % Lichtschein in der Nacht');return a.join(', ');};
function mythExtra(u){return (u.xring!=null||u.xamu!=null||u.ward||u.regen||u.mspd||u.luck)?['ward',6,'Seelenschild']:u.burn?['crit',8,'Glutzorn']:u.poison?['ls',.05,'Giftblut']:u.slow?['crit',8,'Frostbiss']:u.pierce?['crit',10,'Adlerauge']:u.ls?['crit',8,'Blutrausch']:['ls',.05,'Seelendurst'];}
function ufxScale(u0,rar,d){if(rar<4)return[u0,d];const u=Object.assign({},u0),m=rar===5?1.6:1.25;if(u.crit)u.crit=Math.round(u.crit*m);if(u.ls)u.ls=Math.round(u.ls*m*100)/100;for(const k of ['ward','mspd','luck'])if(u[k])u[k]=Math.round(u[k]*m);if(u.regen)u.regen=Math.round(u.regen*m*10)/10;let pre=rar===5?'Mythisch verstärkt: ':'Legendär verstärkt: ';if(rar===5){const x=mythExtra(u0);u[x[0]]=Math.round(((u[x[0]]||0)+x[1])*100)/100;pre='Mythische Gabe „'+x[2]+'“: ';}return[u,pre+UFXD(u)];}
G.ufxPreview=(u,r)=>ufxScale(u,r,UFXD(u))[1];G.UFXD=UFXD;
// v55: Themen-Beute im Startgebiet (Saharim: Pharaonen, Nomaden, Unsterbliche … · Aldmark: Waldläufer & Ritter)
const SREP={ritter:'pharao',waldlaeufer:'nomade',waechter:'unsterblich',heiler:'wasserpr',magier:'kleopatra'},MREP={ritter:'dornritter',waldlaeufer:'rabenjaeger',waechter:'grabwacht',heiler:'pestarzt',magier:'nekromant'};
const MMAT=['Rost','Eisen','Schwarzeisen','Dornstahl','Nachtstahl','Raben','Schatten'],MWN={sword:'Henkersschwert',axe:'Henkersbeil',mace:'Totschläger',dagger:'Meuchlerdolch',spear:'Pfähler',halberd:'Galgenhellebarde',greatsword:'Richtschwert',warhammer:'Sargnagel',flail:'Geißel',scythe:'Schnitter',bow:'Rabenbogen',longbow:'Krähenbogen',crossbow:'Bolzenschleuder',tome_fire:'Grimoire der Asche',tome_frost:'Grimoire der Gruft',tome_storm:'Grimoire der Krähen',tome_light:'Grimoire des Mondes'};
const SMAT=['Kupfer','Bronze','Elektron','Gold','Sonnengold','Pharaonen','Götter'];
const SWN={sword:'Khopesch',axe:'Epsilon-Axt',mace:'Keulenzepter',dagger:'Krummdolch',spear:'Unsterblichen-Speer',halberd:'Sichelglefe',greatsword:'Shamshir',warhammer:'Streitkolben des Pharao',flail:'Geißel',scythe:'Sichelstab',bow:'Kompositbogen',longbow:'Partherbogen',crossbow:'Wüstenarmbrust',tome_fire:'Papyrus der Flammen',tome_frost:'Papyrus des Nilwassers',tome_storm:'Papyrus des Sandsturms',tome_light:'Papyrus der Sonne'};
const AWN={bow:'jagdbogen',spear:'saufeder',dagger:'waidmesser',axe:'bartaxt'};
function lootTheme(){if(!G.P)return null;const r=G.room;if(r){if(MOR)return (r.morStart||(r.b&&r.b.mor&&!r.dungeon)||(r.dungeon&&r.b&&biome(r.b.x,r.b.y)==='heath'))?'mor':null;if(SAH)return (r.sahStart||(r.b&&r.b.sah&&!r.dungeon)||(r.dungeon&&r.b&&biome(r.b.x,r.b.y)==='dune'))?'sah':null;return (r.b&&!r.dungeon&&cV(r.b.x,r.b.y)<RV+4)||(r.dungeon&&r.b&&biome(r.b.x,r.b.y)==='meadow')?'ald':null;}
 const b=biome(Math.floor(P.x/TILE),Math.floor(P.y/TILE));if(MOR)return (b==='heath'||b==='village')?'mor':null;if(SAH)return (b==='dune'||b==='village')?'sah':null;return (b==='meadow'||b==='village')?'ald':null;}
G.lootTheme=lootTheme;
function genItem(type,ilvl,rar,o){o=o||{};const TH=o.noTheme?null:lootTheme();if(rar>=4&&G.P&&G.P.level&&!o.fixL)ilvl=Math.max(ilvl,G.P.level);ilvl=Math.max(1,Math.round(ilvl));
 const it={uid:(Date.now()%1e8)+'-'+(uidC++),type,rarity:rar,ilvl,af:{},v13:1};const M=RMULT[rar]*(o.boss||o.bossy?1.2:1),b=band(ilvl);let pool,base;
 if(type==='weapon'){const k=WKIND[o.kind]?o.kind:pick(Object.keys(WKIND));const K=WKIND[k];it.kind=k;it.dmg=Math.round(pw(ilvl)*M*K.m);pool=AFPOOL[K.cls];
  base=TH==='sah'?(K.mat==='tome'?`${SMAT[b]}-${SWN[k]}`:`${SMAT[b]}-${SWN[k]||K.n}`):TH==='mor'?`${MMAT[b]}-${MWN[k]||K.n}`:K.mat==='tome'?`${MAT.tome[b]} ${K.n}`:MAT[K.mat][b]+(TH==='ald'&&AWN[k]?AWN[k]:K.n);if(TH)it.theme=TH;}
 else if(SLM[type]){let st=o.set||(TH==='sah'?pick(Object.values(SREP)):TH==='mor'?pick(Object.values(MREP)):TH==='ald'?pick(['waldlaeufer','waldlaeufer','ritter','waechter','heiler','magier']):pick(Object.keys(SETS).filter(k=>!SETS[k].theme)));if(TH==='sah'&&!o.name&&SREP[st])st=SREP[st];if(TH==='mor'&&!o.name&&MREP[st])st=MREP[st];if(SETS[st].theme&&SETS[st].theme!=='clim'&&SETS[st].theme!==TH&&!o.set){const inv={};for(const k in SREP)inv[SREP[k]]=k;for(const k in MREP)inv[MREP[k]]=k;st=inv[st]||st;}const S=SETS[st];it.set=st;it.def=Math.round(pw(ilvl)*.5*SLM[type]*S.defm*M);if(o.kind)it.kind=o.kind;pool=AFPOOL[st];base=(S.mats||MAT[S.mat])[b]+'-'+S.pieces[type];}
 else{pool=AFPOOL.jewel;base=TH==='sah'?SMAT[b]+(type==='ring'?'-Skarabäusring':'-Ankh-Amulett'):TH==='mor'?MMAT[b]+(type==='ring'?'-Siegelring':'-Rabenamulett'):MAT.gem[b]+(type==='ring'?'ring':'amulett');}
 let n=(type==='ring'||type==='amulet')?rar+1:rar;if(o.boss||o.bossy)n++;n=Math.min(n,pool.length);
 const keys=shuffle(pool.slice());if(it.set&&n>0){const p=SETS[it.set].prim;keys.splice(keys.indexOf(p),1);keys.unshift(p);}if(o.f&&keys.indexOf(o.f)>=0){keys.splice(keys.indexOf(o.f),1);keys.unshift(o.f);}else if(o.f&&n>0){keys.unshift(o.f);}
 for(let i=0;i<n;i++)it.af[keys[i]]=afxVal(keys[i],ilvl,rar);
 it.name=o.name||(base+(n>0&&rar>=2&&!(it.kind&&WKIND[it.kind].mat==='tome')?AFX_SUF[keys[0]]:''));
 if(o.boss)it.boss=o.boss;if(o.src)it.src=o.src;if(o.ufx){const U=ufxScale(o.ufx,rar,o.ud||UFXD(o.ufx));it.ufx=U[0];it.ud=U[1];if(o.uniq)it.uniq=1;}if(!o.name&&Math.random()<.3)it.pre=rollPre(it);return it;}
const itemScore=it=>{if(!it||it.stack)return 0;const p=(it.pre&&PRE[it.pre])||{};const pm=1+(p.dmg||0)+(p.spd||0)*.8+(p.crit||0)*.01+(p.def||0)+(p.hp||0)*.01+(p.luck||0)*.004+(p.mspd||0)*.01;return Math.round(pw(it.ilvl)*RMULT[it.rarity]*(it.boss?1.2:1)*pm*10);};
const SLOTS4=['helm','chest','legs','boots'];
function lootItem(key,ilvl,rar,o){o=o||{};if(WKIND[key])return genItem('weapon',ilvl,rar,Object.assign({},o,{kind:key}));if(SETS[key])return genItem(pick(SLOTS4),ilvl,rar,Object.assign({},o,{set:key}));if(SLOTS4.indexOf(key)>=0)return genItem(key,ilvl,rar,o);return genItem(key==='ring'||key==='amulet'?key:pick(['ring','amulet']),ilvl,rar,o);}
// it.cv: Selbstgemachtes bringt höchstens den Materialwert, sonst wäre Handwerk eine Goldquelle ohne Ende
const sellPrice=it=>it.stack?(STACK[it.id].sell||0)*it.count:Math.min(it.cv!=null?it.cv:Infinity,Math.round((4+pw(it.ilvl)*1.5)*(1+it.rarity*it.rarity*.9)*(it.pre&&PRE[it.pre].best?1.3:1)));
Object.assign(G,{PRE,rollPre,reqLvl,iname,reforgeCost,itemEff,RAR,RMULT,rollRar,METAL,AFX,SLOTN,WKIND,SETS,STACK,mkStack,genItem,sellPrice,itemScore,lootItem});

// Gerendertes Bild für einen Gegenstand (Namen siehe icons-art.js), sonst zeichnet drawIcon selbst
const ARTID={harke:'harke',stein:'stein',kohle:'kohle',kupfererz:'kupfererz',eisenerz:'eisenerz',silbererz:'silbererz',golderz:'golderz',kupferbarren:'kupferbarren',eisenbarren:'eisenbarren',silberbarren:'silberbarren',goldbarren:'goldbarren',spitzhacke:'spitzhacke',stahlspitzhacke:'spitzhacke',stahlaxt:'axt',
 potion:'heiltrank',potion_s:'heiltrank',potion2:'trank_gross',mpotion:'manatrank',mpotion_s:'manatrank',mpotion2:'manatrank',bread:'brot',arrow:'pfeile',bolt:'bolzen',c_tee:'tee',c_salbe:'salbe',feuersalbe:'salbe',c_glueck:'phiole_gift',c_flink:'phiole_licht',c_wolf:'phiole_frost',c_baer:'phiole_blut',c_geist:'phiole_geist',gegengift:'phiole_gift',potion_moor:'phiole_gift',nebelsicht:'phiole_geist',schattentrank:'trank_gross',
 beer:'bier',met:'met',carrot:'karotte',wheat:'weizen',herb:'heilkraut',beere:'beeren',kohl:'kohl',lauch:'lauch',spinat:'spinat',rbete:'rbete',radies:'radies',ruebe:'ruebe',fl_kornblume:'kornblume',fl_lavendel:'lavendel',fl_ringelbl:'ringelbl',fl_lilie:'lilie',d_quiche:'quiche',
 fackel:'fackel',wasser:'wasserschlauch',schlauch:'wasserschlauch',carp:'karpfen',salmon:'lachs',pike:'hecht',kelp:'seetang',seed:'saatbeutel',hseed:'saatbeutel',
 m_wolf:'fell',m_icewolf:'fell',m_bear:'fell',m_jackal:'fell',m_shadowhound:'fell',m_werewolf:'kralle',m_unicorn:'einhornhaar',m_wisp:'phiole_licht',m_ghost:'phiole_geist',m_frostslime:'phiole_frost',m_slime:'schleim',m_ghoul:'moorschlamm',m_sucherkrieger:'klingensplitter',m_reaper:'klingensplitter',
 m_zecke:'zeckenpanzer',m_gjall:'druese',m_legarch:'bogensehne',m_archer:'pfeilspitze',m_blackknight:'panzersplitter',m_phoenix:'feder',m_centaur:'huf',m_skarcher:'knochenpfeil',m_greydwarf:'moos',m_golem:'golemkern',m_minotaur:'horn',m_lavaslime:'lavaperle',glutstein:'glutstein',m_imp:'daemonenhorn',
 m_salamander:'salamanderschuppe',m_wyrmling:'drachenschuppe',m_kobold:'schleuder',m_wasp:'stachel',m_vampire:'fangzahn',m_wraith:'tuchfetzen',m_banshee:'tuchfetzen',m_thornvine:'ranke',m_icewitch:'kristall',
 q_vorrat:'saatbeutel',q_hut:'buch',q_wolf:'amulett_5',q_moorweg:'phiole_gift',q_nest:'schriftrolle',q_ash:'schriftrolle',q_glut1:'schriftrolle',q_sand1:'schriftrolle',q_walk:'schriftrolle',q_n1:'schriftrolle',q_grukk:'karte',q_morvax:'siegelstein',q_zwerg:'siegelstein',ear:'goblinohr',q_dorn:'ranke',q_n3:'abzeichen'};
// Farbton einzelner Gegenstände, die sich ein Bild teilen
const ARTIT={stahlaxt:['#7fa8d8',.75],stahlspitzhacke:['#7fa8d8',.75],feuersalbe:['#ff9a60',.8],potion_moor:['#c89a50',.9],schattentrank:['#6a6490',.9],schlauch:['#b4a898',.9],cfish:['#9fd0ff',.8],m_goblin:['#dccb8c'],m_orc:['#c8a47a'],m_frostgiant:['#bfe0ff'],m_sandwurm:['#f0c48a'],m_wolf:['#c4b8ac'],m_icewolf:['#dcecff'],m_bear:['#a8703f'],m_jackal:['#e0b478'],m_shadowhound:['#8a82a8'],
 m_draugr:['#a8e0c0'],m_icewitch:['#d0f4ff'],m_sucherkrieger:['#7fc8c0'],m_nebelgarde:['#b4c8dc'],m_tarantel:['#94745c'],m_shaman:['#e88854'],m_griffin:['#dcab62'],m_penguin:['#8e9ab4'],m_harpy:['#c49ad4'],m_geier:['#b8a490'],m_phoenix:['#ff8a34'],m_witch:['#d49cf0'],m_basilisk:['#bce468'],m_knight:['#746c84'],
 m_zombie:['#93b47c'],m_wraith:['#6e6488'],m_banshee:['#c8e8f0'],q_dorn:['#a89aa0'],q_morvax:['#d08cff']};
// Saatgut: Beutel mit dem Bild der Pflanze davor
const seedArt=id=>id==='seed'?'weizen':id==='hseed'?'heilkraut':/^s_/.test(id)?artOf({stack:1,id:id.slice(2)}):/^f_/.test(id)?artOf({stack:1,id:'fl_'+id.slice(2)}):null;
const ARTW={sword:'schwert',dagger:'dolch',greatsword:'zweihaender',spear:'speer',halberd:'hellebarde',scythe:'sense',mace:'streitkolben',warhammer:'kriegshammer',flail:'morgenstern',axe:'streitaxt',bow:'kurzbogen',longbow:'langbogen',crossbow:'armbrust',tome_fire:'buch_feuer',tome_frost:'buch_frost',tome_storm:'buch_sturm',tome_light:'buch_licht'};
// Rüstungsteile je Set: [Helm, Brust, Beine, Schuhe]; ohne Eintrag gilt die Metallrüstung
const ARTS={waldlaeufer:['helm_leder','weste','hose','schuhe_leder'],heiler:['helm_stoff','robe','hose','schuhe_leder'],magier:['magierhut','robe','hose','schuhe_leder'],pelz:['helm_pelz','pelzmantel','hose','schuhe_fell'],hitze:['turban','robe','hose','schuhe_leder'],
 pharao:['nemes','brustkragen','rock','sandalen'],nomade:['turban','langmantel','hose','schuhe_leder'],wasserpr:['helm_stoff','robe','rock','sandalen'],rabenjaeger:['schnabelmaske','rabenmantel','hose','schuhe_leder'],pestarzt:['schnabelmaske','langmantel','hose','schuhe_leder'],
 nekromant:['knochenkrone','robe','rock','schuhe_leder'],kleopatra:['diadem','robe','rock','sandalen'],
 unsterblich:['schuppenhelm','schuppenpanzer','beine_metall','schuhe_metall'],dornritter:['dornenhelm','dornenharnisch','beine_metall','schuhe_metall']};
const artGear=it=>{const nm=it.name||'';if(it.type==='ring')return'ring_'+(it.rarity||0);if(it.type==='amulet')return /Zahn|Zähne|Fang|Hauer|Kralle|Klaue|Knochen|Schädel|Grab/i.test(nm)?'amulett_zahn':/Feder|Schwinge/i.test(nm)?'amulett_feder':'amulett_'+(it.rarity||0);
 const i=['helm','chest','legs','boots'].indexOf(it.type);if(i<0)return null;if(i===0&&it.kind==='crown')return'krone';if(i===1){if(/Pelz|Fell/i.test(nm))return'pelzmantel';if(/Mantel|Umhang|Schleier/i.test(nm)&&it.set!=='rabenjaeger')return'langmantel';if(/Robe|Gewand|Binden/i.test(nm))return'robe';}
 return(ARTS[it.set]||['helm_metall','harnisch','beine_metall','schuhe_metall'])[i];};
// Einfärbung [Farbe, Stärke]: Stoff und Leder in Set-Farbe, edles Metall nach Seltenheit
const ARTM=[,,,'#9adcff','#ffcf5a','#ff6450'],ARTC={unsterblich:'#d09a52',rabenjaeger:'#6c6c7c',pestarzt:'#7c6a4c',nekromant:'#6e5290',dornritter:'#8a5c68'};
const artTint=(it,a)=>{if(it.stack)return ARTIT[it.id]||[];const R0=it.rarity||0;if(it.type==='weapon')return R0>2&&!/^tome/.test(it.kind)?[ARTM[R0],.7]:[];if(!it.set||!SLM[it.type]||/^(krone|nemes|brustkragen|knochenkrone|diadem|sandalen)$/.test(a))return[];
 if(it.set==='ritter')return R0>2?[ARTM[R0],.7]:[];return[ARTC[it.set]||SETS[it.set].c,SETS[it.set].mat==='metal'?.6:.8];};
G.artTint=it=>artTint(it,artGear(it));G.artGear=artGear;
const artOf=it=>it.type==='gold'?'muenze':it.type==='weapon'?(it.name==='Rostiges Schwert'?'schwert_rost':it.name==='Ast'?ICONS.artName('🥢'):ARTW[it.kind]):it.stack?(/^s_|^f_/.test(it.id)&&(STACK[it.id]||{}).type==='seed'?'saatbeutel':ARTID[it.id]||ICONS.artName((STACK[it.id]||{}).ic)):artGear(it);
// Möbel: eigenes Bild je Stück (bei manchen je Ausführung, z. B. Farn oder Kaktus), eingefärbt nach Material
G.furnArt=id=>{const d=(G.FDECO||{})[id];if(!d)return null;const i=(/_(\d+)$/.exec(id)||[])[1];return ICONS.duo('m_'+d.sh+'_'+i,d.c1,d.c2)||ICONS.duo('m_'+d.sh,d.c1,d.c2);};
function drawIcon(g,it,s){if(it.type==='furn'||it.id==='werkbank'||it.id==='schmelzofen'){const f=G.furnArt(it.type==='furn'?it.id:'d_'+it.id);if(f){g.imageSmoothingQuality='high';g.drawImage(f,0,0,s,s);return;}}{const a=artOf(it),q=it.type==='quest',z=q?.86:/potion_s$/.test(it.id)?.72:/potion$/.test(it.id)?.88:1;
  if(a&&q&&ICONS.art(g,a,0,0,0)){const gr=g.createRadialGradient(s/2,s/2,s/16,s/2,s/2,s/2);gr.addColorStop(0,'rgba(255,220,120,.55)');gr.addColorStop(1,'rgba(255,200,80,0)');g.fillStyle=gr;g.fillRect(0,0,s,s);}
  if(a&&ICONS.art(g,a,s*(1-z)/2,s*(1-z)/2,s*z,...artTint(it,a))){const p=a==='saatbeutel'&&seedArt(it.id);if(p)ICONS.art(g,p,s*.42,s*.42,s*.58);
   if(q){g.save();g.scale(s/32,s/32);g.textAlign='center';g.textBaseline='middle';g.font='bold 11px Georgia';g.lineWidth=2.5;g.strokeStyle='#2a1a08';g.strokeText('!',27,6);g.fillStyle='#ffd54a';g.fillText('!',27,6);g.restore();}return;}}
 const c=RAR[it.rarity||0].c;let mt=METAL[it.rarity||0];if(it.set){const S=SETS[it.set];if(S.mat==='leather')mt=['#7a5a32','#86653a','#946f40','#a07a48','#b08850','#c09858'][it.rarity||0];else if(S.mat==='cloth')mt=S.c;}g.save();g.scale(s/32,s/32);g.lineCap='round';g.lineJoin='round';g.lineWidth=1.5;
 {const S0=it.stack&&STACK[it.id];if(S0&&S0.ic){if(it.type==='quest'){const gr=g.createRadialGradient(16,16,2,16,16,16);gr.addColorStop(0,'rgba(255,220,120,.55)');gr.addColorStop(1,'rgba(255,200,80,0)');g.fillStyle=gr;g.fillRect(0,0,32,32);}g.font='21px serif';g.textAlign='center';g.textBaseline='middle';g.fillText(S0.ic,16,17);if(it.type==='quest'){g.fillStyle='#ffd54a';g.font='bold 10px Georgia';g.fillText('!',27,6);}g.restore();return;}}
 switch(it.type){
 case'weapon':{g.translate(16,16);g.rotate(Math.PI/4);const k=it.kind,wood=it.name==='Rostiges Schwert';
  if(k==='sword'||k==='dagger'){const L=k==='dagger'?10:15;g.fillStyle=wood?'#a07a5a':mt;g.beginPath();g.moveTo(-2.6,4);g.lineTo(-2.6,-L+3);g.lineTo(0,-L);g.lineTo(2.6,-L+3);g.lineTo(2.6,4);g.closePath();g.fill();g.strokeStyle='rgba(0,0,0,.45)';g.stroke();g.fillStyle=c;g.fillRect(-7,4,14,3.2);g.fillStyle='#6b4423';g.fillRect(-1.6,7,3.2,6);g.fillStyle=c;g.beginPath();g.arc(0,14,2.2,0,7);g.fill();}
  else if(k==='spear'||k==='halberd'){g.fillStyle='#7a5230';g.fillRect(-1.3,-6,2.6,22);g.fillStyle=mt;g.beginPath();g.moveTo(0,-16);g.lineTo(3.5,-7);g.lineTo(-3.5,-7);g.closePath();g.fill();if(k==='halberd'){g.beginPath();g.moveTo(1,-9);g.lineTo(9,-12);g.quadraticCurveTo(11,-6,8,-2);g.lineTo(1,-4);g.fill();}g.fillStyle=c;g.fillRect(-2.5,-7,5,2);}
  else if(k==='bow'||k==='longbow'){g.rotate(-Math.PI/4);g.strokeStyle='#8a5a2a';g.lineWidth=k==='longbow'?2.4:3;const R=k==='longbow'?14:11;g.beginPath();g.arc(-4,0,R,-1.25,1.25);g.stroke();g.strokeStyle='#eee';g.lineWidth=.8;g.beginPath();g.moveTo(-4+Math.cos(-1.25)*R,Math.sin(-1.25)*R);g.lineTo(-4+Math.cos(1.25)*R,Math.sin(1.25)*R);g.stroke();g.fillStyle=c;g.fillRect(R-6,-2,3,4);}
  else if(k==='crossbow'){g.rotate(-Math.PI/4);g.fillStyle='#5a3a1e';g.fillRect(-13,-2.5,24,5);g.fillStyle='#3e2814';g.fillRect(-14,-3.5,5,7);g.fillStyle='#8a8f96';g.fillRect(-5,-3,2,6);g.fillRect(4,-3,2,6);g.strokeStyle=mt;g.lineWidth=2.6;g.beginPath();g.moveTo(12,-12);g.quadraticCurveTo(6,-6,9,0);g.quadraticCurveTo(6,6,12,12);g.stroke();g.strokeStyle='#efe6cf';g.lineWidth=1;g.beginPath();g.moveTo(12,-12);g.lineTo(0,0);g.lineTo(12,12);g.stroke();g.fillStyle='#c9c9d2';g.beginPath();g.moveTo(16,0);g.lineTo(11,-2);g.lineTo(11,2);g.fill();g.fillStyle='#7a5a32';g.fillRect(0,-.8,11,1.6);g.fillStyle=c;g.fillRect(-9,2.5,3,3);}
  else if(k&&k.indexOf('tome')===0){g.rotate(-Math.PI/4);const ec={tome_fire:'#c0391b',tome_frost:'#2a7ab0',tome_storm:'#6a4ab0',tome_light:'#d8b030'}[k];g.fillStyle=ec;g.fillRect(-10,-12,20,24);g.fillStyle='#f4e6c4';g.fillRect(8,-11,3,22);g.fillStyle=c;g.fillRect(-10,-12,3,24);g.fillStyle='#fff3b0';g.beginPath();g.arc(1,0,4.5,0,7);g.fill();g.fillStyle=ec;g.beginPath();g.arc(1,0,2.2,0,7);g.fill();}
  else if(k==='greatsword'){g.fillStyle=mt;g.beginPath();g.moveTo(-3.4,6);g.lineTo(-3.4,-15);g.lineTo(0,-19);g.lineTo(3.4,-15);g.lineTo(3.4,6);g.closePath();g.fill();g.strokeStyle='rgba(0,0,0,.45)';g.stroke();g.fillStyle='rgba(255,255,255,.35)';g.fillRect(-.6,-15,1.2,20);g.fillStyle=c;g.fillRect(-8,6,16,3);g.fillStyle='#4a3020';g.fillRect(-1.6,9,3.2,8);}
  else if(k==='warhammer'){g.fillStyle='#7a5230';g.fillRect(-1.6,-10,3.2,26);g.fillStyle=mt;g.fillRect(-9,-16,18,9);g.strokeStyle='rgba(0,0,0,.5)';g.strokeRect(-9,-16,18,9);g.fillStyle=c;g.fillRect(-9,-13,18,2);}
  else if(k==='flail'){g.fillStyle='#7a5230';g.fillRect(-1.6,2,3.2,14);g.strokeStyle='#888';g.lineWidth=1.4;g.beginPath();g.moveTo(0,2);g.quadraticCurveTo(-6,-4,-2,-9);g.stroke();g.fillStyle=mt;g.beginPath();g.arc(-2,-12,5,0,7);g.fill();for(let i=0;i<8;i++){const a=i*Math.PI/4;g.beginPath();g.moveTo(-2+Math.cos(a)*4,-12+Math.sin(a)*4);g.lineTo(-2+Math.cos(a)*8,-12+Math.sin(a)*8);g.lineTo(-2+Math.cos(a+.3)*4,-12+Math.sin(a+.3)*4);g.fill();}}
  else if(k==='scythe'){g.fillStyle='#3a2a1a';g.fillRect(-1.4,-15,2.8,31);g.fillStyle=mt;g.beginPath();g.moveTo(1,-15);g.quadraticCurveTo(14,-14,15,-2);g.quadraticCurveTo(10,-10,1,-10);g.closePath();g.fill();g.strokeStyle=c;g.lineWidth=1.5;g.stroke();}
  else if(k==='axe'){g.fillStyle='#7a5230';g.fillRect(-1.6,-12,3.2,26);g.fillStyle=mt;g.beginPath();g.moveTo(1,-13);g.lineTo(9,-16);g.quadraticCurveTo(14,-8,9,0);g.lineTo(1,-4);g.closePath();g.fill();g.strokeStyle=c;g.lineWidth=2;g.stroke();}
  else{g.fillStyle='#7a5230';g.fillRect(-1.6,-5,3.2,19);g.fillStyle=c;g.fillRect(-2.6,6,5.2,2.5);g.fillStyle=mt;for(let i=0;i<6;i++){const a=i*Math.PI/3;g.beginPath();g.moveTo(Math.cos(a)*4,-9+Math.sin(a)*4);g.lineTo(Math.cos(a)*9,-9+Math.sin(a)*9);g.lineTo(Math.cos(a+.5)*4,-9+Math.sin(a+.5)*4);g.fill();}g.beginPath();g.arc(0,-9,6,0,7);g.fill();g.strokeStyle='rgba(0,0,0,.4)';g.stroke();}
  break;}
 case'helm':{if(it.kind==='crown'){g.fillStyle='#ffcf40';g.beginPath();g.moveTo(5,24);g.lineTo(5,10);g.lineTo(10,17);g.lineTo(16,7);g.lineTo(22,17);g.lineTo(27,10);g.lineTo(27,24);g.closePath();g.fill();g.strokeStyle='#8a6a00';g.stroke();g.fillStyle=c;g.beginPath();g.arc(16,19,3,0,7);g.fill();}
  else{g.fillStyle=mt;g.beginPath();g.arc(16,19,11,Math.PI,0);g.lineTo(27,26);g.lineTo(5,26);g.closePath();g.fill();g.strokeStyle=c;g.lineWidth=2;g.stroke();g.fillStyle='#333';g.fillRect(8,18,16,3);g.fillRect(15,18,2,8);g.fillStyle=c;g.fillRect(14.5,4,3,5);}break;}
 case'chest':{const S=it.set&&SETS[it.set],mat=S?S.mat:null,nm=it.name||'';const cloak=/Mantel|Umhang|Schleier/i.test(nm),fur=/Pelz|Fell/i.test(nm),robe=mat==='cloth'||/Robe|Gewand|Binden/i.test(nm);
  if(cloak){g.fillStyle=fur?'#7a5a3a':mt;g.beginPath();g.moveTo(16,3);g.quadraticCurveTo(9,4,8,10);g.lineTo(4,29);g.lineTo(28,29);g.lineTo(24,10);g.quadraticCurveTo(23,4,16,3);g.closePath();g.fill();g.strokeStyle=c;g.lineWidth=2;g.stroke();g.fillStyle='rgba(0,0,0,.45)';g.beginPath();g.ellipse(16,10,4.5,5,0,0,7);g.fill();g.strokeStyle='rgba(0,0,0,.3)';g.lineWidth=1;g.beginPath();g.moveTo(12,16);g.lineTo(10,28);g.moveTo(20,16);g.lineTo(22,28);g.stroke();if(fur){g.fillStyle='#c8b090';for(let i=0;i<7;i++){g.beginPath();g.arc(8+i*2.6,12+Math.sin(i)*1,2.2,0,7);g.fill();}}g.fillStyle=c;g.beginPath();g.arc(16,15,1.8,0,7);g.fill();}
  else if(robe){g.fillStyle=mt;g.beginPath();g.moveTo(11,4);g.quadraticCurveTo(16,8,21,4);g.lineTo(25,8);g.lineTo(23,13);g.lineTo(22,15);g.quadraticCurveTo(27,24,28,29);g.lineTo(4,29);g.quadraticCurveTo(5,24,10,15);g.lineTo(9,13);g.lineTo(7,8);g.closePath();g.fill();g.strokeStyle=c;g.lineWidth=2;g.stroke();g.fillStyle=c;g.fillRect(10,14,12,2.6);g.strokeStyle='rgba(0,0,0,.25)';g.lineWidth=1;g.beginPath();g.moveTo(12,17);g.lineTo(9,28);g.moveTo(16,17);g.lineTo(16,28);g.moveTo(20,17);g.lineTo(23,28);g.stroke();if(it.set==='magier'){g.fillStyle='rgba(255,240,180,.85)';g.beginPath();g.arc(16,22,1.4,0,7);g.arc(11,25,1,0,7);g.arc(21,24,1,0,7);g.fill();}else{g.fillStyle='rgba(255,255,255,.75)';g.fillRect(15,19,2,6);g.fillRect(13,21,6,2);}}
  else if(mat==='leather'||fur){g.fillStyle=fur?'#8a6a44':mt;g.beginPath();g.moveTo(9,5);g.lineTo(13,4);g.quadraticCurveTo(16,9,19,4);g.lineTo(23,5);g.lineTo(28,12);g.lineTo(24,15);g.lineTo(24,27);g.lineTo(8,27);g.lineTo(8,15);g.lineTo(4,12);g.closePath();g.fill();g.strokeStyle=c;g.lineWidth=2;g.stroke();g.strokeStyle='#3a2410';g.lineWidth=1.2;for(let i=0;i<4;i++){g.beginPath();g.moveTo(14.5,10+i*3.5);g.lineTo(17.5,12+i*3.5);g.moveTo(17.5,10+i*3.5);g.lineTo(14.5,12+i*3.5);g.stroke();}g.fillStyle='#5a3a1a';g.fillRect(8,21,16,2.5);if(fur){g.fillStyle='#d8c0a0';for(let i=0;i<6;i++){g.beginPath();g.arc(9.5+i*2.6,5.5,2,0,7);g.fill();}}}
  else{g.fillStyle=mt;g.beginPath();g.moveTo(9,6);g.lineTo(13,5);g.quadraticCurveTo(16,8,19,5);g.lineTo(23,6);g.lineTo(24,15);g.lineTo(24,28);g.lineTo(8,28);g.lineTo(8,15);g.closePath();g.fill();g.strokeStyle=c;g.lineWidth=2;g.stroke();
   g.fillStyle=mt;for(const sx of [-1,1]){g.beginPath();g.ellipse(16+sx*10,8,6,4.2,sx*.35,0,7);g.fill();g.stroke();}g.strokeStyle='rgba(0,0,0,.35)';g.lineWidth=1.2;g.beginPath();g.moveTo(16,9);g.lineTo(16,27);g.moveTo(9,17);g.quadraticCurveTo(16,20,23,17);g.moveTo(9,22);g.quadraticCurveTo(16,25,23,22);g.stroke();g.fillStyle='rgba(255,255,255,.35)';g.fillRect(11,10,2,8);if(/Drachen|Schuppe/i.test(nm)){g.fillStyle='rgba(0,0,0,.25)';for(let y=12;y<27;y+=4)for(let x=10;x<23;x+=4){g.beginPath();g.arc(x+(y%8?2:0),y,1.8,0,Math.PI);g.fill();}}}
  break;}
 case'legs':{g.fillStyle=mt;g.beginPath();g.moveTo(9,6);g.lineTo(23,6);g.lineTo(25,28);g.lineTo(18.5,28);g.lineTo(16,14);g.lineTo(13.5,28);g.lineTo(7,28);g.closePath();g.fill();g.strokeStyle=c;g.lineWidth=2;g.stroke();g.fillStyle=c;g.fillRect(8.5,5,15,3.5);break;}
 case'boots':{g.fillStyle=mt;g.beginPath();g.moveTo(9,5);g.lineTo(18,5);g.lineTo(18,19);g.lineTo(27,21);g.quadraticCurveTo(29,28,25,28);g.lineTo(9,28);g.closePath();g.fill();g.strokeStyle=c;g.lineWidth=2;g.stroke();g.fillStyle=c;g.fillRect(8,5,11,4);break;}
 case'ring':{const nm=it.name||'';const sig=/Siegel|Wappen/i.test(nm),scale=/Schuppe/i.test(nm),pearl=/Perle|Stein|Glitzer/i.test(nm),blood=/Blut/i.test(nm);g.strokeStyle=mt;g.lineWidth=4;g.beginPath();g.arc(16,20,8,0,7);g.stroke();g.strokeStyle='rgba(0,0,0,.3)';g.lineWidth=1;g.stroke();
  if(scale){g.fillStyle='rgba(0,0,0,.3)';for(let a=0;a<6.2;a+=.7){g.beginPath();g.arc(16+Math.cos(a)*8,20+Math.sin(a)*8,1.4,0,7);g.fill();}}
  if(sig){g.fillStyle=mt;g.fillRect(10,5,12,9);g.strokeStyle='rgba(0,0,0,.4)';g.strokeRect(10,5,12,9);g.fillStyle=c;g.beginPath();g.moveTo(16,6.5);g.lineTo(19.5,9.5);g.lineTo(16,12.5);g.lineTo(12.5,9.5);g.closePath();g.fill();}
  else if(pearl){g.fillStyle=nm.includes('Glitzer')?'#9adfff':'#f0ece0';g.beginPath();g.arc(16,9,5,0,7);g.fill();g.fillStyle='rgba(255,255,255,.9)';g.beginPath();g.arc(14.5,7.5,1.5,0,7);g.fill();g.strokeStyle=c;g.lineWidth=1.5;g.beginPath();g.arc(16,9,5,0,7);g.stroke();}
  else{g.fillStyle=blood?'#c01020':c;g.beginPath();g.moveTo(16,4);g.lineTo(21,9);g.lineTo(16,14);g.lineTo(11,9);g.closePath();g.fill();g.fillStyle='rgba(255,255,255,.7)';g.fillRect(14,7,2,2);}break;}
 case'amulet':{const nm=it.name||'';const tooth=/Zahn|Zähne|Fang|Hauer|Kralle|Klaue/i.test(nm),bone=/Knochen|Schädel|Grab/i.test(nm),eye=/Auge/i.test(nm),feather=/Feder|Schwinge/i.test(nm),heart=/Herz/i.test(nm),medal=/Medaillon|Orden|Siegel|Abzeichen|Halsband|Rosenkranz/i.test(nm),scale=/Schuppe/i.test(nm);
  g.strokeStyle=tooth||bone?'#6a4a2a':mt;g.lineWidth=tooth||bone?1.6:2;g.beginPath();g.moveTo(5,3);g.quadraticCurveTo(16,22,27,3);g.stroke();
  if(tooth||bone){for(let i=0;i<7;i++){const t=(i+.5)/7,x=5+t*22,y=3+(1-Math.pow(2*t-1,2))*9.4;const L=i===3?11:i%2?6:7.5;g.save();g.translate(x,y);g.rotate((t-.5)*-.9);g.fillStyle=bone&&i%2?'#d8d0c0':'#f2ead6';g.beginPath();if(bone&&i%2){g.ellipse(0,1.5,1.8,2.4,0,0,7);}else{g.moveTo(-2,0);g.quadraticCurveTo(-1.6,L*.7,0,L);g.quadraticCurveTo(1.6,L*.7,2,0);g.closePath();}g.fill();g.strokeStyle='rgba(80,50,20,.6)';g.lineWidth=.8;g.stroke();g.restore();}
   if(bone){g.fillStyle='#ece4d2';g.beginPath();g.arc(16,23,4.5,0,7);g.fill();g.fillStyle='#2a1a10';g.fillRect(13.8,22,1.6,1.6);g.fillRect(16.8,22,1.6,1.6);g.fillRect(15.4,25,1.4,1.4);}
   g.fillStyle=c;g.beginPath();g.arc(16,12.6,1.6,0,7);g.fill();}
  else if(feather){g.save();g.translate(16,20);g.rotate(-.35);g.fillStyle=c;g.beginPath();g.ellipse(0,0,3.6,9,0,0,7);g.fill();g.strokeStyle='rgba(0,0,0,.35)';g.lineWidth=1;g.beginPath();g.moveTo(0,-9);g.lineTo(0,10);for(let k=-6;k<8;k+=3){g.moveTo(0,k);g.lineTo(-3,k-2);g.moveTo(0,k);g.lineTo(3,k-2);}g.stroke();g.restore();}
  else if(eye){g.fillStyle=mt;g.beginPath();g.arc(16,21,7.5,0,7);g.fill();g.fillStyle='#e8e0a0';g.beginPath();g.ellipse(16,21,6,3.6,0,0,7);g.fill();g.fillStyle=c;g.beginPath();g.arc(16,21,3,0,7);g.fill();g.fillStyle='#000';g.beginPath();g.ellipse(16,21,1,2.8,0,0,7);g.fill();}
  else if(heart){g.fillStyle=c;g.beginPath();g.moveTo(16,28);g.bezierCurveTo(6,21,9,13,16,17);g.bezierCurveTo(23,13,26,21,16,28);g.fill();g.strokeStyle=mt;g.lineWidth=1.5;g.stroke();g.fillStyle='rgba(255,255,255,.6)';g.fillRect(12,18,2,2);}
  else if(scale){g.fillStyle=mt;g.beginPath();g.moveTo(16,13);g.quadraticCurveTo(25,17,16,29);g.quadraticCurveTo(7,17,16,13);g.fill();g.strokeStyle=c;g.lineWidth=1.5;g.stroke();g.strokeStyle='rgba(0,0,0,.3)';g.beginPath();g.moveTo(16,15);g.lineTo(16,27);g.stroke();}
  else if(medal){g.fillStyle=mt;g.beginPath();for(let i=0;i<16;i++){const a=i/16*6.283,r=i%2?7:8.6;g.lineTo(16+Math.cos(a)*r,21+Math.sin(a)*r);}g.closePath();g.fill();g.fillStyle=c;g.beginPath();g.arc(16,21,4.6,0,7);g.fill();g.strokeStyle='rgba(0,0,0,.4)';g.lineWidth=1;g.beginPath();g.arc(16,21,4.6,0,7);g.stroke();g.fillStyle='rgba(255,255,255,.7)';g.fillRect(14,19,1.8,1.8);}
  else{g.fillStyle=mt;g.beginPath();g.arc(16,21,7.5,0,7);g.fill();g.fillStyle=c;g.beginPath();g.arc(16,21,5,0,7);g.fill();g.fillStyle='rgba(255,255,255,.7)';g.fillRect(13.5,18,2,2);}break;}
 case'food':{if(it.id==='beer'||it.id==='met'){const m=it.id==='met';g.fillStyle=m?'#6b4a2a':'#8a5a2b';g.fillRect(7,9,15,20);g.fillStyle=m?'#4e341c':'#6b4220';g.fillRect(7,13,15,2);g.fillRect(7,23,15,2);g.strokeStyle=m?'#6b4a2a':'#8a5a2b';g.lineWidth=3;g.beginPath();g.arc(23,18,5,-1.3,1.3);g.stroke();g.fillStyle=m?'#ffe9a8':'#fffbe8';g.beginPath();g.ellipse(14.5,9,8.5,4,0,0,7);g.fill();g.beginPath();g.arc(10,7,3,0,7);g.arc(18,6.5,3.5,0,7);g.fill();g.fillStyle=m?'#e0a030':'#f2c14e';g.fillRect(9,12,2,14);break;}if(it.id==='carrot'){g.fillStyle='#ff8a1e';g.beginPath();g.moveTo(9,9);g.lineTo(25,25);g.lineTo(13,7);g.closePath();g.fill();g.beginPath();g.ellipse(11,9,5,4,.8,0,7);g.fill();g.fillStyle='#3fae3f';g.fillRect(5,3,3,7);g.fillRect(8,1,3,7);break;}if(/potion/.test(it.id)){const mana=/^mpotion/.test(it.id),big=/2$/.test(it.id),small=/_s$/.test(it.id),r=big?11:small?7:9,nk=big?8:9,cy=big?20:small?22:20;g.fillStyle='#cfe3ee';g.fillRect(13,cy-r-nk+3,6,nk);g.fillStyle='#8a5a24';g.fillRect(12.5,cy-r-nk+1,7,4);g.fillStyle=mana?(big?'#1a3ad0':'#2962ff'):(big?'#9a2ad3':'#d32f2f');g.beginPath();g.arc(16,cy,r,0,7);g.fill();g.strokeStyle='rgba(0,0,0,.35)';g.lineWidth=1.2;g.stroke();g.fillStyle='rgba(255,255,255,.55)';g.beginPath();g.arc(16-r*.38,cy-r*.38,r*.28,0,7);g.fill();}
  else{g.fillStyle='#c98a3e';g.beginPath();g.ellipse(16,18,13,8.5,0,0,7);g.fill();g.strokeStyle='#8a5a24';g.lineWidth=2;for(let i=0;i<3;i++){g.beginPath();g.moveTo(9+i*6,13);g.lineTo(12+i*6,22);g.stroke();}}break;}
 case'ammo':{const b=it.id==='bolt';for(let i=0;i<3;i++){g.save();g.translate(9+i*6,27);g.rotate(-.5+i*.05);g.strokeStyle='#7a5230';g.lineWidth=b?2.4:1.8;g.beginPath();g.moveTo(0,0);g.lineTo(9,-20);g.stroke();g.fillStyle='#c8ccd2';g.beginPath();g.moveTo(10.5,-23);g.lineTo(7,-17);g.lineTo(11,-16.5);g.closePath();g.fill();if(!b){g.fillStyle='#e8e0c8';g.fillRect(-1.5,-3,3,4);}g.restore();}break;}
 case'seed':{if(it.id==='hseed'){g.fillStyle='#4a8a3a';for(let i=0;i<6;i++){g.beginPath();g.arc(9+(i%3)*7,13+Math.floor(i/3)*8,2.6,0,7);g.fill();}g.strokeStyle='#2a5a1a';g.lineWidth=1;g.strokeRect(5,24,22,4);break;}g.fillStyle='#d8b450';for(let i=0;i<7;i++){g.beginPath();g.ellipse(8+(i%4)*5+(i>3?2:0),12+Math.floor(i/4)*8+(i%2)*2,2.6,3.6,.4,0,7);g.fill();}g.strokeStyle='#7a5a20';g.lineWidth=1;g.strokeRect(5,24,22,4);break;}
 case'material':{if(it.id==='herb'){g.fillStyle='#3a9a3a';for(let i=0;i<5;i++){g.save();g.translate(16,24);g.rotate(-1+i*.5);g.beginPath();g.ellipse(0,-9,3.5,8,0,0,7);g.fill();g.restore();}g.fillStyle='#e8f0a0';g.beginPath();g.arc(16,12,2.5,0,7);g.fill();break;}g.strokeStyle='#c9a64a';g.lineWidth=1.8;for(let i=-1;i<=1;i++){g.beginPath();g.moveTo(16,29);g.lineTo(16+i*7,6);g.stroke();g.fillStyle='#e8c95a';for(let j=0;j<4;j++){g.beginPath();g.ellipse(16+i*7-i*j*1.2-2,8+j*3.5,2,3,-.4,0,7);g.fill();g.beginPath();g.ellipse(16+i*7-i*j*1.2+2,8+j*3.5,2,3,.4,0,7);g.fill();}}break;}
 case'quest':{g.fillStyle='#7bb661';g.beginPath();g.moveTo(10,26);g.quadraticCurveTo(4,10,18,5);g.quadraticCurveTo(28,8,22,20);g.quadraticCurveTo(18,24,10,26);g.fill();g.strokeStyle='#3e6b2a';g.lineWidth=2;g.stroke();g.beginPath();g.moveTo(14,20);g.quadraticCurveTo(12,12,18,10);g.stroke();break;}
 case'furn':case'tool':{g.font='22px serif';g.textAlign='center';g.textBaseline='middle';g.fillText(it.type==='tool'?'🔨':(G.FDECO&&G.FDECO[it.id]||{}).ic||'🪑',16,17);break;}
 case'gold':{g.fillStyle='#b8860b';g.beginPath();g.arc(13,19,8,0,7);g.fill();g.fillStyle='#ffd54a';g.beginPath();g.arc(19,14,8,0,7);g.fill();g.strokeStyle='#8a6a00';g.lineWidth=1.5;g.stroke();g.fillStyle='#fff3b0';g.fillRect(16,11,3,3);break;}
 }g.restore();}
const iconCache=new Map();
G.icon=function(it){const k=it.type+'|'+(it.kind||it.id||'')+'|'+(it.set||'')+'|'+(it.rarity||0)+'|'+(it.name==='Rostiges Schwert'?1:it.name==='Ast'?2:0)+'|'+(it.type==='chest'||it.type==='ring'||it.type==='amulet'?it.name:'');let c=iconCache.get(k);if(!c){const e=document.createElement('canvas');e.width=e.height=128;drawIcon(e.getContext('2d'),it,128);c={cv:e,url:e.toDataURL()};iconCache.set(k,c);}return c;};
G.iconsReady=()=>{iconCache.clear();G.invDirty=true;};
G.goldIt={type:'gold',rarity:0};

// ===================== Monster =====================
const MT={
 rabbit:{n:'Feldhase',c:'#a0805a',r:8,spd:100,hp:.45,dmg:.5,xp:.6,lv:[1,3],shape:'rabbit',b:'m',lg:'beast',passive:1},
 rat:{n:'Riesenratte',c:'#8a7a6a',r:15,spd:85,hp:.6,dmg:.8,xp:.8,lv:[1,5],shape:'rat',b:'m',lg:'beast'},
 boar:{n:'Wildschwein',c:'#6b4a33',r:13,spd:70,hp:1,dmg:1.1,xp:1.1,lv:[2,8],shape:'boar',ai:'charge',b:'m',lg:'beast'},
 fox:{n:'Rotfuchs',c:'#d2691e',r:10,spd:150,sk:['leap'],hp:.7,dmg:.85,xp:.9,lv:[3,8],shape:'wolf',scale:.8,b:'m',lg:'beast'},
 wolf:{n:'Wolf',c:'#8d8d99',r:12,spd:140,sk:['leap','howl'],hp:.85,dmg:.95,xp:1,lv:[4,12],shape:'wolf',pack:2,b:'mf',lg:'beast'},
 unicorn:{n:'Einhorn',c:'#f4f4ff',r:16,spd:125,hp:1.6,dmg:1.3,xp:2.4,lv:[20,20],shape:'horse',horn:1,ai:'charge',b:'m',lg:'mythic',passive:1,rare:.08,minD:200},
 slime:{n:'Schleim',c:'#5fcf5f',r:11,spd:55,hp:.7,dmg:.7,xp:.8,lv:[6,9],shape:'blob',b:'f',lg:'slime'},
 sucher:{n:'Sucher',c:'#5a3a7a',r:13,spd:135,hp:1.25,dmg:1.3,xp:2.1,lv:[30,40],shape:'spider',scale:1.25,poison:1,sk:['leap'],b:'n',lg:'venom'},
 sucherkrieger:{n:'Sucher-Krieger',c:'#3a2050',r:16,spd:110,wind:.5,hp:2.2,dmg:1.55,xp:2.8,lv:[32,40],shape:'spider',scale:1.7,b:'n',lg:'venom'},
 zecke:{n:'Blutzecke',c:'#7a2030',r:8,spd:165,hp:.6,dmg:.9,xp:1.4,lv:[30,40],shape:'spider',scale:.55,poison:1,b:'n',lg:'venom'},
 runenwirker:{n:'Nebelzwerg-Runenwirker',c:'#3a4a6a',skin:'#d0b090',hood:'#2a2a4a',r:10,spd:80,hp:1,dmg:1.25,xp:2.2,lv:[30,40],shape:'hum',wpn:'staff',scale:.85,ai:'ranged',shot:{c:'#c07bff',spd:300,cd:2.2,kind:'orb'},b:'n',lg:'mythic'},
 gjall:{n:'Gjall',c:'#c9a6d8',r:16,spd:70,hp:1.8,dmg:1.4,xp:2.6,lv:[33,40],shape:'ghost',scale:1.7,ai:'ranged',shot:{c:'#ff7a3b',spd:260,cd:2.6,kind:'fire'},b:'n',lg:'spirit'},
 nebelgarde:{wind:.55,n:'Nebelgardist',c:'#2a2238',skin:'#777',helm:'#3a3048',r:13,spd:90,human:1,hp:1.8,dmg:1.45,xp:2.4,lv:[30,42],shape:'hum',wpn:'sword',eye:'#b77bff',b:'',lg:'knight'},
 legion:{n:'Legionär der Schwarzen Legion',c:'#3a1f1f',skin:'#e0ac7e',helm:'#4a4a52',r:12,spd:100,human:1,hp:1.15,dmg:1.1,xp:1.4,lv:[12,30],shape:'hum',wpn:'sword',b:'',lg:'knight'},
 legarch:{n:'Legionsschütze',c:'#2a1a1a',skin:'#e0ac7e',helm:'#4a4a52',r:11,spd:80,human:1,hp:.8,dmg:1,xp:1.4,lv:[12,30],shape:'hum',wpn:'bow',ai:'ranged',shot:{c:'#d8c08a',spd:360,cd:2.1,kind:'arrow'},b:'',lg:'hunter'},
 blackknight:{wind:.55,n:'Schwarzritter',c:'#1e1e28',skin:'#666',helm:'#18181c',r:13,spd:85,human:1,hp:1.6,dmg:1.3,xp:1.9,lv:[14,30],shape:'hum',wpn:'sword',eye:'#ff5a3b',b:'',lg:'knight'},
 bandit:{n:'Bandit',c:'#6b3a2a',skin:'#e0ac7e',hood:'#3a2a1a',r:11,spd:118,human:1,hp:.95,dmg:1,xp:1.1,lv:[6,12],shape:'hum',wpn:'sword',b:'f',lg:'outlaw'},
 archer:{n:'Banditenschütze',c:'#4a5a2a',skin:'#e0ac7e',hood:'#2a3a1a',r:11,spd:75,hp:.7,dmg:.9,xp:1.2,lv:[7,12],shape:'hum',wpn:'bow',ai:'ranged',shot:{c:'#d8c08a',spd:330,cd:2.2,kind:'arrow'},b:'f',lg:'hunter'},
 spider:{n:'Riesenspinne',c:'#2b2b33',r:13,spd:130,hp:.9,dmg:.8,xp:1.2,lv:[8,15],shape:'spider',poison:1,sk:['web'],b:'fsd',lg:'venom'},
 goblin:{n:'Goblin',c:'#7a4a2a',skin:'#7bb661',r:10,spd:125,hp:.85,dmg:1,xp:1,lv:[7,13],shape:'hum',wpn:'dagger',scale:.85,b:'f',lg:'goblin'},
 shaman:{n:'Goblin-Schamane',c:'#5a2a6a',skin:'#7bb661',r:10,spd:70,hp:.7,dmg:1.1,xp:1.3,lv:[8,14],shape:'hum',wpn:'staff',scale:.85,ai:'ranged',shot:{c:'#7cff6b',spd:240,cd:2.6,kind:'orb'},b:'f',lg:'goblin'},
 bear:{n:'Braunbär',c:'#6b4423',r:17,spd:110,wind:.6,sk:['leap'],hp:1.7,dmg:1.35,xp:1.6,lv:[10,15],shape:'bear',b:'f',lg:'beast'},
 centaur:{n:'Zentaur',c:'#8a5a3a',skin:'#e0ac7e',r:15,spd:105,hp:1.2,dmg:1.15,xp:1.8,lv:[12,15],shape:'horse',torso:1,ai:'ranged',shot:{c:'#d8c08a',spd:400,cd:1.9,kind:'arrow'},b:'f',lg:'hunter'},
 skeleton:{skel:1,n:'Skelett',c:'#d8d2bd',skin:'#eeeadc',r:11,spd:72,hp:1,dmg:1.1,xp:1.1,lv:[10,16],shape:'hum',wpn:'sword',eye:'#ff3b3b',b:'sw',lg:'bone'},
 skarcher:{skel:1,n:'Skelettschütze',c:'#cfc8b0',skin:'#eeeadc',r:11,spd:70,hp:.75,dmg:1,xp:1.3,lv:[11,17],shape:'hum',wpn:'bow',eye:'#ff3b3b',ai:'ranged',shot:{c:'#eeeadc',spd:360,cd:2,kind:'arrow'},b:'s',lg:'bone'},
 ghoul:{n:'Moorleiche',c:'#4a5a3a',skin:'#8a9a6a',r:12,spd:70,sk:['grab'],zombie:1,hp:1.6,dmg:1.15,xp:1.3,lv:[10,16],shape:'hum',wpn:'none',poison:1,b:'s',lg:'spirit'},
 witch:{sk:['blink'],n:'Sumpfhexe',c:'#2a3a2a',skin:'#9ab07a',hat:'#1a1a1a',r:11,spd:68,hp:.8,dmg:1.2,xp:1.5,lv:[11,24],shape:'hum',wpn:'staff',ai:'ranged',shot:{c:'#9cff3b',spd:220,cd:2.4,kind:'orb',poison:1},b:'sd',lg:'spirit'},
 ghost:{n:'Irrgeist',c:'#bfe6ff',r:11,spd:135,sk:['blink'],hp:.75,dmg:1.1,xp:1.3,lv:[13,18],shape:'ghost',b:'s',lg:'spirit'},
 basilisk:{n:'Basilisk',c:'#5a8a3a',r:15,spd:110,hp:1.4,dmg:1.3,xp:1.7,lv:[14,24],shape:'lizard',ai:'charge',poison:1,b:'se',lg:'venom'},
 orc:{n:'Ork',c:'#6b4a2b',skin:'#5b8a3c',r:14,spd:72,hp:1.3,dmg:1.2,xp:1.3,lv:[14,19],shape:'hum',wpn:'axe',scale:1.2,b:'w',lg:'brute'},
 golem:{n:'Steingolem',c:'#7d7a70',r:17,spd:60,hp:2.4,dmg:1.5,xp:1.8,lv:[15,26],shape:'golem',wind:.75,b:'wp',lg:'brute'},
 troll:{n:'Troll',c:'#5d6a6e',skin:'#8a989c',r:17,spd:80,hp:1.8,dmg:1.4,xp:1.6,lv:[16,25],shape:'hum',wpn:'mace',scale:1.5,wind:.7,sk:['regen'],b:'wdp',lg:'brute'},
 minotaur:{n:'Minotaurus',c:'#5a3a2a',skin:'#6b4a33',r:16,spd:80,hp:2,dmg:1.6,xp:2,lv:[18,21],shape:'hum',horns:1,wpn:'axe',scale:1.45,ai:'charge',b:'w',lg:'brute'},
 griffin:{n:'Greif',c:'#c8a050',r:16,spd:150,hp:1.4,dmg:1.4,xp:1.9,lv:[17,26],shape:'bird',sk:['leap'],b:'wp',lg:'mythic'},
 frostslime:{n:'Frostschleim',c:'#9fe3ff',r:12,spd:55,hp:.9,dmg:.9,xp:1,lv:[12,16],shape:'blob',chill:1,b:'i',lg:'frost'},
 penguin:{n:'Pinguin',c:'#20242a',r:9,spd:60,hp:.6,dmg:.6,xp:.8,lv:[12,15],shape:'penguin',pack:3,b:'i',lg:'frost'},
 icewolf:{n:'Eiswolf',c:'#dfe9f2',r:13,spd:150,sk:['leap','howl'],hp:1,dmg:1.05,xp:1.2,lv:[13,20],shape:'wolf',pack:2,chill:1,b:'i',lg:'beast'},
 draugr:{n:'Draugr',c:'#3a4a5a',skin:'#8ab0c0',helm:'#5a6a7a',eye:'#7fd8ff',r:12,spd:78,hp:1.4,dmg:1.25,xp:1.4,lv:[15,22],shape:'hum',wpn:'axe',b:'i',lg:'undead'},
 frostgiant:{n:'Frostriese',c:'#6a8aa8',skin:'#a8c8e8',r:19,spd:55,hp:2.4,dmg:1.6,xp:2.2,lv:[18,22],shape:'hum',wpn:'mace',scale:1.75,chill:1,b:'i',lg:'brute'},
 lavaslime:{n:'Lavaschleim',c:'#ff6a1a',r:12,spd:60,hp:1,dmg:1.1,xp:1.2,lv:[20,25],shape:'blob',burn:1,b:'a',lg:'fire'},
 imp:{sk:['blink'],n:'Feuerdämon',c:'#e0562a',r:12,spd:120,hp:1,dmg:1.3,xp:1.5,lv:[21,28],shape:'imp',ai:'ranged',shot:{c:'#ff8a2a',spd:260,cd:2.2,kind:'orb',burn:1},b:'a',lg:'fire'},
 salamander:{n:'Lavaechse',c:'#c0441a',r:14,spd:80,hp:1.3,dmg:1.4,xp:1.6,lv:[22,28],shape:'lizard',ai:'charge',burn:1,b:'a',lg:'fire'},
 wyrmling:{n:'Drachenwelpe',c:'#c0301a',r:16,spd:95,hp:1.5,dmg:1.5,xp:2,lv:[24,30],shape:'dragon',ai:'ranged',shot:{c:'#ff7a1a',spd:280,cd:2.2,kind:'orb',burn:1},b:'a',lg:'fire'},
 knight:{wind:.55,n:'Dunkelritter',c:'#2e2e3e',skin:'#555',helm:'#222',r:13,spd:80,hp:1.5,dmg:1.4,xp:1.6,lv:[24,30],shape:'hum',wpn:'sword',eye:'#ff3b3b',b:'a',lg:'knight'},
 kobold:{n:'Kobold-Schleuderer',c:'#7a6a3a',skin:'#b0905a',hood:'#4a3a1a',r:9,spd:120,hp:.55,dmg:.75,xp:.9,lv:[2,7],shape:'hum',wpn:'none',scale:.7,ai:'ranged',shot:{c:'#9a8a7a',spd:300,cd:2.2,kind:'rock'},b:'m',lg:'goblin'},
 wasp:{n:'Riesenwespe',c:'#e8c020',r:9,spd:165,hp:.45,dmg:.65,xp:.9,lv:[3,9],shape:'wasp',poison:1,wind:.3,fly:1,b:'mf',lg:'venom'},
 greydwarf:{n:'Grauzwerg',c:'#4a5a42',skin:'#7a8a6a',eye:'#9fffa0',r:10,spd:115,hp:.8,dmg:.9,xp:1,lv:[4,12],shape:'hum',wpn:'none',scale:.78,moss:1,ai:'ranged',shot:{c:'#8a8070',spd:280,cd:2.6,kind:'rock'},b:'mfp',lg:'brute'},
 zombie:{n:'Zombie',c:'#4a5a3a',skin:'#7a9a6a',r:11,spd:62,hp:1.3,dmg:1.05,xp:1.1,lv:[1,40],shape:'hum',wpn:'none',zombie:1,sk:['grab'],night:1,b:'',lg:'undead'},
 bat:{n:'Fledermaus',c:'#3a2a3a',r:8,spd:175,hp:.4,dmg:.6,xp:.8,lv:[1,40],shape:'bat',fly:1,wind:.25,night:1,b:'',lg:'beast'},
 vampire:{n:'Vampir',c:'#2a0a1a',skin:'#e0d8e0',hood:'#6a0a1a',r:11,spd:130,hp:1.3,dmg:1.25,xp:1.8,lv:[10,40],shape:'hum',wpn:'dagger',vamp:1,eye:'#ff2a2a',sk:['blink','pull'],night:1,b:'',lg:'spirit'},
 werewolf:{n:'Werwolf',c:'#4a3a2e',r:15,spd:160,hp:1.9,dmg:1.5,xp:2.2,lv:[5,40],shape:'werewolf',sk:['leap','howl'],wind:.4,night:1,b:'',lg:'beast'},
 wraith:{n:'Schattengeist',c:'#2a2a3e',r:12,spd:130,hp:1,dmg:1.25,xp:1.5,lv:[16,25],shape:'ghost',dark:1,sk:['blink','pull'],b:'dn',lg:'spirit'},
 pilzling:{n:'Pilzling',c:'#b0402a',r:11,spd:80,hp:1,dmg:1,xp:1.2,lv:[15,23],shape:'mushroom',ai:'ranged',shot:{c:'#d8c0ff',spd:200,cd:2.8,kind:'orb',slow:1},b:'dn',lg:'slime'},
 treant:{n:'Baumhirte',c:'#5a4428',r:18,spd:62,hp:2.6,dmg:1.6,xp:2.2,lv:[18,26],shape:'treant',wind:.8,sk:['pull','regen'],b:'d',lg:'brute'},
 scorpion:{n:'Riesenskorpion',c:'#a0702a',r:15,spd:125,hp:1.3,dmg:1.35,xp:1.6,lv:[15,24],shape:'scorpion',poison:1,sk:['leap'],b:'e',lg:'venom'},
 mummy:{n:'Mumie',c:'#c8b890',skin:'#a89870',r:12,spd:72,hp:1.6,dmg:1.3,xp:1.6,lv:[16,24],shape:'hum',wpn:'none',mummy:1,sk:['grab'],eye:'#3aff6a',b:'e',lg:'undead'},
 jackal:{n:'Schakal',c:'#b8904a',r:11,spd:155,hp:.8,dmg:1,xp:1.1,lv:[15,22],shape:'wolf',scale:.85,pack:3,sk:['leap'],b:'e',lg:'beast'},
 harpy:{n:'Harpyie',c:'#8a6a9a',skin:'#d8b0a0',r:13,spd:150,hp:1.1,dmg:1.25,xp:1.6,lv:[18,26],shape:'bird',harpy:1,ai:'ranged',shot:{c:'#c8a0ff',spd:300,cd:2.2,kind:'orb'},fly:1,b:'p',lg:'hunter'},
 thornvine:{n:'Dornenranke',c:'#3a6a2a',r:13,spd:0,hp:1.1,dmg:.8,xp:1.1,lv:[3,24],shape:'vine',sk:['root'],ai:'ranged',shot:{c:'#5a8a3a',spd:260,cd:2.6,kind:'thorn',mul:.7},b:'mfsd',lg:'slime'},
 trapper:{n:'Kobold-Fallensteller',c:'#6a5a2a',skin:'#a88a5a',hood:'#3a4a1a',r:9,spd:125,hp:.6,dmg:.7,xp:1,lv:[3,9],shape:'hum',wpn:'dagger',scale:.72,sk:['net'],b:'m',lg:'goblin'},
 icewitch:{n:'Eishexe',c:'#5a7aa0',skin:'#d8e8f0',hat:'#2a3a5a',r:11,spd:90,hp:.9,dmg:1.1,xp:1.5,lv:[13,22],shape:'hum',wpn:'staff',ai:'ranged',sk:['aura','root'],shot:{c:'#9be7ff',spd:240,cd:2.4,kind:'orb',chill:1},b:'ip',lg:'frost'},
 reaper:{n:'Sensenmann',c:'#141418',skin:'#e8e4d8',hood:'#0a0a0e',r:12,spd:135,hp:1.4,dmg:1.45,xp:2.2,lv:[8,40],shape:'hum',wpn:'scythe',skel:1,robe:1,eye:'#7affff',wind:.55,sk:['blink'],night:1,b:'',lg:'reaper'},
 banshee:{n:'Banshee',c:'#a0b0d8',r:11,spd:125,hp:.9,dmg:1.1,xp:1.6,lv:[6,40],shape:'ghost',sk:['scream','blink'],night:1,b:'',lg:'spirit'},
 shadowhound:{n:'Schattenhund',c:'#1a1a24',r:12,spd:170,hp:.8,dmg:1,xp:1.2,lv:[4,40],shape:'wolf',pack:3,eye:'#b04aff',sk:['leap'],night:1,b:'',lg:'beast'},
 necro:{n:'Nekromant',c:'#2a1a3a',skin:'#c8c0b0',hood:'#1a0a2a',r:11,spd:95,hp:1,dmg:1.15,xp:2,lv:[9,40],shape:'hum',wpn:'staff',ai:'ranged',shot:{c:'#b04aff',spd:250,cd:2.6,kind:'orb'},sk:['raise','blink'],night:1,b:'',lg:'spirit'},
 wisp:{n:'Irrlicht',c:'#a0ffe0',r:8,spd:150,hp:.5,dmg:.8,xp:1,lv:[2,40],shape:'ghost',wisp:1,ai:'ranged',shot:{c:'#a0ffe0',spd:280,cd:2,kind:'orb',slow:1},sk:['blink'],night:1,b:'',lg:'spirit'},
 phoenix:{n:'Phönix',c:'#ff9a2a',r:15,spd:120,hp:1.4,dmg:1.6,xp:2.3,lv:[27,30],shape:'bird',fire:1,ai:'ranged',shot:{c:'#ffb030',spd:320,cd:1.8,kind:'orb',burn:1},b:'a',lg:'mythic'},
};
const LG={reaper:['scythe'],bone:['bow','longbow','bow','sword','ritter','amulet'],hunter:['bow','longbow','waldlaeufer','waldlaeufer','dagger'],beast:['waldlaeufer','waldlaeufer','dagger','spear','amulet','ring'],slime:['ring','amulet','heiler','magier','dagger','tome_frost'],outlaw:['crossbow','flail','dagger','waldlaeufer','waldlaeufer','ring','crossbow'],goblin:['dagger','spear','tome_fire','magier','waldlaeufer','ring'],venom:['dagger','heiler','waldlaeufer','amulet','tome_storm'],undead:['sword','axe','greatsword','halberd','ritter','ritter','waechter'],spirit:['tome_frost','tome_light','tome_storm','heiler','magier','amulet','ring'],brute:['axe','mace','warhammer','halberd','waechter','waechter','ritter','amulet'],frost:['tome_frost','ring','amulet','magier','heiler','spear'],fire:['tome_fire','tome_storm','magier','heiler','amulet','ring'],knight:['sword','greatsword','halberd','mace','ritter','ritter','waechter'],mythic:['longbow','spear','tome_light','heiler','waldlaeufer','amulet','ring']};
const BOSSES={
 fenris:{n:'Rudelführer Fenris',base:'wolf',c:'#5d6b7a',r:24,lv:[5,10],b:'m',abil:['leap','slam','summon','combo'],loot:[{k:'dagger',name:"Fenris' Fangzahn",f:'crit'},{set:'waldlaeufer',s:'chest',name:'Wolfspelzmantel',f:'spd'},{t:'amulet',name:'Heulender Anhänger',f:'spd'}]},
 keiler:{n:'Eisenkeiler Borst',base:'boar',c:'#3a2a1a',r:26,lv:[3,8],b:'m',abil:['leap','slam','sweep','summon'],loot:[{k:'spear',name:'Keilerjäger-Speer',f:'melee'},{set:'waechter',s:'chest',name:'Borstenpanzer',f:'hp'},{t:'ring',name:'Hauerring',f:'crit'}]},
 slimeking:{n:'Schleimkönig Glibbo',base:'slime',c:'#22b573',r:30,lv:[6,10],b:'f',abil:['slam','summon'],loot:[{set:'heiler',s:'helm',name:'Glibbo-Krone',k:'crown',f:'regen'},{t:'ring',name:'Glibberring',f:'regen'},{k:'mace',name:'Klebrige Keule'}]},
 varg:{n:'Banditenhauptmann Varg',base:'bandit',c:'#4a1a1a',r:20,lv:[6,12],b:'f',abil:['slam','volley'],minion:'archer',loot:[{k:'longbow',name:'Vargs Jagdbogen',f:'ranged'},{set:'waldlaeufer',s:'boots',name:'Räuberstiefel',f:'spd'},{t:'ring',name:'Diebesring',f:'luck'}]},
 knut:{n:'Räuberhauptmann Knut',base:'bandit',c:'#5a2a1a',r:17,lv:[3,8],b:'',fixed:1,lite:1,abil:['slam','summon'],minion:'bandit',loot:[{k:'sword',name:'Knuts Entermesser',f:'melee'},{t:'ring',name:'Knuts Siegelring',f:'luck'},{set:'waldlaeufer',s:'boots',name:'Räuberstiefel',f:'spd'}]},
 valdrik:{n:'Kaiser Valdrik, der Nebelfürst',base:'nebelgarde',c:'#2a1240',r:22,lv:[30,45],b:'',fixed:1,abil:['slam','summon','volley','slam'],minion:'nebelgarde',loot:[{k:'greatsword',name:'Valdriks Kaiserklinge',f:'melee',ufx:{crit:10},d:'+10 % Krit'},{t:'amulet',name:'Herz des Nebels',f:'dmg'},{set:'ritter',s:'chest',name:'Nebelkaiser-Harnisch',f:'armor'}]},
 severin:{n:'Feldherr Severin',base:'blackknight',c:'#3a0f0f',r:20,lv:[16,30],b:'',fixed:1,abil:['slam','summon','slam'],minion:'legion',loot:[{k:'greatsword',name:'Severins Kriegsklinge',f:'melee',ufx:{crit:6},d:'+6 % Krit'},{t:'amulet',name:'Siegel der Schwarzen Legion',f:'dmg'},{k:'mace',name:'Legionskolben',f:'melee',ufx:{stun:.12},d:'12 % Betäubung'}]},
 grukk:{n:'Goblinhäuptling Grukk',base:'goblin',c:'#7a3a1a',r:22,lv:[8,12],b:'f',fixed:1,abil:['slam','summon','slam'],loot:[{k:'axe',name:'Grukks Hackbeil',f:'melee',ufx:{stun:.12},d:'12 % Betäubung'},{k:'dagger',name:'Grukks Zahnstocher',f:'melee',ufx:{poison:1,crit:5},d:'vergiftet, +5 % Krit'},{set:'waldlaeufer',s:'helm',name:'Häuptlingskrone',k:'crown',f:'luck'},{t:'ring',name:'Grukks Glücksring',f:'luck'}]},
 ursus:{n:'Ursus der Alte',base:'bear',c:'#4a2a14',r:30,lv:[10,15],b:'f',abil:['combo','leap','sweep','summon'],minion:'wolf',loot:[{k:'halberd',name:'Bärentöter',f:'melee'},{set:'waechter',s:'chest',name:'Bärenfellpanzer',f:'hp'},{t:'amulet',name:'Bärenkralle',f:'melee'}]},
 arachna:{n:'Spinnenkönigin Arachna',base:'spider',c:'#3a1a3a',r:28,lv:[10,15],b:'fs',poison:1,abil:['volley','slam','summon'],loot:[{k:'dagger',name:'Giftzahn',f:'crit'},{set:'heiler',s:'chest',name:'Seidenpanzer',f:'regen'},{t:'amulet',name:'Spinnenauge',f:'luck'}]},
 bonelord:{n:'Knochenfürst Morvax',base:'skeleton',c:'#5a4a6a',r:22,lv:[14,18],b:'s',fixed:1,abil:['volley','summon','slam'],minion:'skeleton',loot:[{k:'sword',name:'Grabesklinge',f:'melee',ufx:{ls:.07},d:'Lebensraub 7 %'},{k:'longbow',name:'Morvax’ Knochenbogen',f:'ranged',ufx:{pierce:1,crit:6},d:'durchschlagend, +6 % Krit'},{set:'ritter',s:'helm',name:'Knochenschädelhelm',f:'crit'},{k:'tome_frost',name:'Grimoire des Morvax',f:'spell'}]},
 basiliskq:{n:'Basiliskenkönigin',base:'basilisk',c:'#2a5a1a',r:28,lv:[14,18],b:'s',poison:1,abil:['volley','slam'],loot:[{k:'spear',name:'Versteinerter Speer',f:'crit'},{set:'heiler',s:'chest',name:'Schuppenrobe',f:'res'},{t:'ring',name:'Auge der Medusa',f:'spell'}]},
 brokk:{n:'Steintroll Brokk',base:'troll',c:'#4e5a5e',r:30,lv:[15,24],b:'wp',abil:['combo','leap','sweep','volley'],loot:[{k:'mace',name:'Trollfaust',f:'melee'},{set:'waechter',s:'legs',name:'Steinhaut-Beinschienen',f:'hp'},{set:'waechter',s:'boots',name:'Felsenstampfer',f:'hp'}]},
 asterion:{n:'Asterion, König des Labyrinths',base:'minotaur',c:'#3a1a0a',r:30,lv:[18,21],b:'w',abil:['combo','leap','sweep','slam'],loot:[{k:'axe',name:'Labrys',f:'melee'},{set:'ritter',s:'helm',name:'Stierhornhelm',f:'crit'},{t:'amulet',name:'Ariadnes Faden',f:'spd'}]},
 skoll:{n:'Sköll der Mondjäger',base:'icewolf',c:'#bcd0e0',r:26,lv:[13,20],b:'i',abil:['slam','summon','volley'],minion:'icewolf',loot:[{k:'bow',name:'Mondbogen',f:'ranged'},{set:'waldlaeufer',s:'helm',name:'Wolfskopfhaube',f:'crit'},{t:'ring',name:'Mondsteinring',f:'luck'}]},
 hrimthur:{n:'Hrimthur der Frostriese',base:'frostgiant',c:'#4a6a8a',r:34,lv:[18,22],b:'i',abil:['sweep','combo','volley','leap'],loot:[{k:'mace',name:'Gletscherhammer',f:'melee'},{set:'waechter',s:'legs',name:'Frostriesen-Beinschienen',f:'hp'},{k:'tome_frost',name:'Buch des ewigen Winters',f:'spell'}]},
 darkknight:{n:'Der Schwarze Ritter',base:'knight',c:'#1a1a2a',r:22,lv:[24,30],b:'a',abil:['combo','leap','sweep','summon'],minion:'knight',loot:[{k:'sword',name:'Klinge der Finsternis',f:'crit'},{set:'ritter',s:'chest',name:'Schattenharnisch',f:'hp'},{set:'ritter',s:'boots',name:'Schattenschreiter',f:'spd'}]},
 cerberus:{n:'Zerberus, Wächter der Unterwelt',base:'wolf',c:'#2a1a1a',r:32,lv:[25,30],b:'a',heads:3,abil:['fire','volley','summon'],minion:'lavaslime',loot:[{k:'dagger',name:'Höllenfang',f:'crit'},{set:'ritter',s:'chest',name:'Harnisch des Hades',f:'melee'},{t:'amulet',name:'Kette der Unterwelt',f:'res'}]},
 eldtree:{n:'Herold Mortholz, der Uralte Baumhirte',base:'treant',c:'#3a2a14',r:34,lv:[18,26],b:'d',fixed:1,herald:1,abil:['sweep','combo','summon','leap'],minion:'pilzling',loot:[{k:'warhammer',name:'Weltenwurzel',f:'melee',ufx:{stun:.2,ls:.04},d:'20 % Betäubung, Lebensraub 4 %'},{k:'tome_light',name:'Rinde des Weltenbaums',f:'spell',ufx:{ls:.05},d:'Lebensraub 5 %'},{set:'heiler',s:'chest',name:'Borkenrobe',f:'regen'},{t:'amulet',name:'Herz des Waldes',f:'hp',ufx:{},d:'pulsiert wie ein Herzschlag'}]},
 schnitter:{n:'Herold Vael, der Schnitter',base:'reaper',c:'#0c0c10',r:22,lv:[16,24],b:'',fixed:1,herald:1,abil:['combo','leap','sweep','summon'],minion:'skeleton',loot:[{k:'scythe',name:'Sense der Ewigen Nacht',f:'melee',ufx:{ls:.12},d:'Lebensraub 12 %'},{set:'magier',s:'chest',name:'Robe des Schnitters',f:'spell'},{t:'ring',name:'Seelenring',f:'crit',ufx:{crit:8},d:'+8 % Krit'},{k:'longbow',name:'Bogen der Totenwache',f:'ranged',ufx:{pierce:1},d:'Pfeile durchschlagen'}]},
 sandking:{n:'Herold Khepri, der Sandkönig',fixed:1,herald:1,base:'mummy',c:'#d8b860',r:26,lv:[16,26],b:'',abil:['combo','summon','leap','volley'],minion:'mummy',loot:[{k:'halberd',name:'Szepter des Sandkönigs',f:'melee',ufx:{poison:1},d:'vergiftet Gegner'},{k:'crossbow',name:'Skarabäus-Armbrust',f:'ranged',ufx:{pierce:1,crit:6},d:'durchschlagend, +6 % Krit'},{set:'magier',s:'helm',name:'Krone der Dünen',k:'crown',f:'spell'},{t:'ring',name:'Skarabäusring',f:'luck'}]},
 vampirelord:{n:'Graf Morgrath',base:'vampire',c:'#3a0a1a',r:20,lv:[12,30],b:'',night:1,abil:['combo','leap','summon','volley'],minion:'bat',loot:[{k:'dagger',name:'Blutdolch',f:'crit'},{set:'magier',s:'chest',name:'Mantel der Nacht',f:'spell'},{t:'ring',name:'Blutmondring',f:'regen'}]},
 dragon:{n:'Drache Ignarok',base:'imp',c:'#b3261e',r:40,lv:[28,33],b:'a',fixed:1,abil:['fire','volley','slam','summon'],minion:'wyrmling',loot:[{k:'sword',name:'Drachenzahn-Klinge',f:'melee'},{set:'ritter',s:'chest',name:'Drachenschuppen-Harnisch',f:'hp'},{set:'waldlaeufer',s:'helm',name:'Drachenhorn-Helm',f:'crit'},{k:'longbow',name:'Ignaroks Schwinge',f:'ranged'},{k:'tome_fire',name:'Herz des Drachen',f:'spell'},{t:'amulet',name:'Drachenherz-Amulett',f:'regen'}]},
 mini:{n:'Champion',fixed:1,mini:1,b:'',lv:[1,40],abil:['slam'],loot:[]},
};
BOSSES.nebelalter={n:'Der Alte im Nebel',base:'sucherkrieger',c:'#4a2a6a',r:26,lv:[32,45],b:'n',abil:['slam','summon','leap'],minion:'sucher',loot:[{k:'scythe',name:'Sichel des Alten',f:'melee',ufx:{poison:1},d:'vergiftet'},{t:'ring',name:'Ring der tausend Augen',f:'crit'}]};
Object.assign(BOSSES,{grimmholt:{n:'Häschermeister Grimmholt',base:'legarch',c:'#4a3a1a',r:19,lv:[20,34],b:'',fixed:1,abil:['volley','combo','summon','slam'],minion:'legion',loot:[{k:'crossbow',name:'Grimmholts Fangarmbrust',f:'ranged',ufx:{slow:1},d:'verlangsamt Gegner'},{k:'longbow',name:'Häscherbogen Grimmholts',f:'ranged',ufx:{crit:6},d:'+6 % Krit'},{t:'ring',name:'Grimmholts Käfigring',f:'luck'}]},
 morwenna:{n:'Königin Morwenna, die Fluchweberin',base:'necro',c:'#3a0a2a',r:21,lv:[24,44],b:'',fixed:1,abil:['volley','summon','fire','sweep','slam'],minion:'legion',loot:[{k:'tome_storm',name:'Morwennas Fluchgewebe',f:'spell',ufx:{ls:.05},d:'5 % Lebensraub'},{k:'dagger',name:'Dornendolch der Königin',f:'melee',ufx:{poison:1,crit:6},d:'vergiftet, +6 % Krit'},{t:'amulet',name:'Morwennas Dornenreif',f:'dmg'},{set:'magier',s:'chest',name:'Robe der Fluchweberin',f:'spell'}]}});
// v20: Jede Boss-Waffe bekommt eine passende Spezialfähigkeit (falls noch keine gesetzt ist)
const UFX_K=k=>k==='dagger'?[{poison:1,crit:4},'vergiftet, +4 % Krit']:(k==='axe'||k==='mace'||k==='warhammer'||k==='flail')?[{stun:.12},'12 % Betäubung']:(k==='bow'||k==='longbow')?[{crit:7},'+7 % Krit']:k==='crossbow'?[{slow:1},'verlangsamt Gegner']:k==='tome_fire'?[{burn:1},'setzt in Brand']:k==='tome_frost'?[{slow:1},'verlangsamt Gegner']:k==='tome_light'?[{ls:.05},'5 % Lebensraub']:k==='tome_storm'?[{crit:8},'+8 % Krit']:k==='scythe'?[{ls:.04},'4 % Lebensraub']:[{crit:6},'+6 % Krit'];
for(const k in BOSSES)for(const e of BOSSES[k].loot||[])if(e.k&&WKIND[e.k]&&!e.ufx){const u=UFX_K(e.k);e.ufx=u[0];e.d=u[1];}
for(const k in BOSSES){const B=BOSSES[k];if(!B.fixed&&B.lv)B.lv[1]=Math.max(B.lv[1],Math.min(45,Math.round(B.lv[1]*1.5)));}
G.MT=MT;G.BOSSES=BOSSES;G.LG=LG;
// v20: Seltene Mob-Trophäen (ca. 5 %) – Zutaten fürs Handwerk (Rezepte: CRAFT)
const MDROP='rabbit:Hasenpfote:🐾|rat:Rattenschwanz:🐀|boar:Wildschweinhauer:🦷|fox:Fuchsschwanz:🦊|wolf:Wolfsfell:🐺|unicorn:Einhornhaar:✨|slime:Schleimklumpen:🟢|sucher:Sucher-Chitin:🪲|sucherkrieger:Sucher-Klinge:🪲|zecke:Zeckenpanzer:🕷️|runenwirker:Runensplitter:🔷|gjall:Gjall-Drüse:🫧|nebelgarde:Nebelgarde-Abzeichen:🎖️|legion:Legionsabzeichen:🎖️|legarch:Legionsbogensehne:🏹|blackknight:Schwarzer Panzersplitter:⚫|bandit:Gestohlene Münze:🪙|archer:Gefiederte Pfeilspitze:🏹|spider:Spinnenseide:🕸️|goblin:Goblinzahn:🦷|shaman:Schamanenfeder:🪶|bear:Bärenpelz:🐻|centaur:Zentaurenhuf:🐎|skeleton:Knochensplitter:🦴|skarcher:Knochenpfeil:🦴|ghoul:Moorschlamm:🟤|witch:Hexenkraut:🌿|ghost:Geisteressenz:👻|basilisk:Basiliskenauge:👁️|orc:Orkhauer:🦷|golem:Golemkern:🪨|troll:Trollblut:🩸|minotaur:Minotaurenhorn:📯|griffin:Greifenfeder:🪶|frostslime:Frostgel:❄️|penguin:Pinguinfeder:🪶|icewolf:Eiswolfpelz:🐺|draugr:Draugr-Rune:🔷|frostgiant:Riesenzahn:🦷|lavaslime:Lavaperle:🔥|imp:Dämonenhorn:😈|salamander:Salamanderschuppe:🦎|wyrmling:Drachenschuppe:🐉|knight:Dunkelritter-Wappen:🛡️|kobold:Koboldschleuder:🪃|wasp:Wespenstachel:🐝|greydwarf:Grauzwerg-Moos:🌿|zombie:Verrottete Hand:✋|bat:Fledermausflügel:🦇|vampire:Vampirzahn:🧛|werewolf:Werwolfkralle:🐺|wraith:Schattenfetzen:🌫️|pilzling:Pilzhut:🍄|treant:Borkenstück:🪵|scorpion:Skorpionstachel:🦂|mummy:Mumienbinde:🩹|jackal:Schakalfell:🐕|harpy:Harpyienfeder:🪶|thornvine:Dornenranke:🌵|trapper:Fallenseil:🪢|icewitch:Eiskristall:💎|reaper:Sensensplitter:💀|banshee:Bansheeschleier:🌫️|shadowhound:Schattenfell:🐕|necro:Nekromantenschädel:💀|wisp:Irrlichtfunke:✨|phoenix:Phönixfeder:🔥'.split('|').map(x=>x.split(':'));
for(const [k,n,ic] of MDROP)if(MT[k]){const l0=(MT[k].lv&&MT[k].lv[0])||1;STACK['m_'+k]={name:n,type:'material',ic,desc:`Seltene Trophäe (${MT[k].n}).`,price:0,sell:2+Math.round(l0*.7),trophy:1};}
function mkMonster(key,lvl,x,y){const t=MT[key],D=G.D();const le=lvl<=40?lvl:40+(lvl-40)*.75;const hpS=1+Math.max(0,le-10)*.04,dmS=1+Math.max(0,le-15)*.02;
 const m={x,y,type:key,lvl,t,r:t.r,cr:Math.min(t.r,11),maxhp:Math.round((34+le*15)*hpS*t.hp*D.mhp),dmg:(5+le*2.8)*dmS*t.dmg*D.mdmg,spd:t.spd*rnd(.92,1.08),xp:Math.round((8+lvl*6+Math.max(0,lvl-40)*4)*t.xp),name:t.n,c:t.c,shape:t.shape,ai:t.ai||'melee',atkCd:.6,wd:{x:0,y:0,t:0},hitT:0,kx:0,ky:0,fx:1,fy:0,swing:0,anim:Math.random()*9,shotCd:rnd(.6,2),chCd:rnd(1,3),st:null,stT:0,strafe:Math.random()<.5?-1:1,scale:t.scale||1,home:{x,y},voiceT:0,passive:!!t.passive};m.hp=m.maxhp;
 if(t.lg==='beast'&&CORCH[key]!=null){const bi=biome(Math.floor(x/TILE),Math.floor(y/TILE));const ch=Math.min(.95,CORCH[key]+(bi==='ash'?.5:bi==='dark'||bi==='swamp'?.2:0)+(G.P&&G.P.main>=4?.15:0));if(Math.random()<ch){m.cor=1;m.passive=false;m.name=(key==='boar'?'Aschbefallenes ':key==='rabbit'?'Aschbefallener ':'Aschbefallener ')+t.n;m.maxhp=m.hp=Math.round(m.maxhp*1.15);m.dmg*=1.15;m.xp=Math.round(m.xp*1.25);m.spd*=1.08;}else if(key==='rabbit'||key==='fox'){m.passive=true;m.flee=1;}else if(key==='boar'){m.passive=true;m.terr=1;}}
 if(SAH&&G.sahSkin)G.sahSkin(m,x,y);if(MOR&&G.morSkin)G.morSkin(m,x,y);if(G.settings&&G.settings.arach==='1')m.name=arachN(m.name);return m;}
// Aschenfluch: Chance, dass ein Tier von Ignaroks Asche befallen ist (rote Augen, Ascheglut, aggressiv)
const CORCH={rabbit:.3,fox:.45,boar:.4,deer:.2,bear:.7};
function mkBoss(key,lvl,x,y){const B=BOSSES[key];const m=mkMonster(B.base,lvl,x,y);const dr=key==='dragon';m.boss=key;m.B=B;m.name=B.n;m.c=B.c;m.r=B.r;m.cr=Math.min(14,B.r*.5);const roam=!B.fixed,lite=!!B.lite;m.maxhp=m.hp=Math.round(m.maxhp*(dr?24:lite?5:roam?7:15));m.dmg*=dr?1.8:lite?1.3:roam?1.25:1.6;m.armor=dr?.3:lite?.05:roam?.05:.2;m.xp=Math.round(m.xp*(dr?8:4));m.spd*=.85;m.home={x,y};m.abT=3;m.abI=0;m.ai='melee';m.passive=false;m.scale=B.r/MT[B.base].r*(MT[B.base].scale||1);m.heads=B.heads||0;if(dr)m.shape='dragon';if(G.sahBossName)G.sahBossName(m,key);return m;}
function mkMini(key,lvl,x,y){const t=MT[key];const m=mkMonster(key,lvl,x,y);m.boss='mini';m.B={n:t.n,mini:1,fixed:1,abil:t.ai==='ranged'?['volley','slam']:['slam','summon'],minion:key,lg:t.lg,poison:t.poison};m.name=`${t.n}-${pick(['Champion','Koloss','Anführer','Urahn'])}`;
 m.maxhp=m.hp=Math.round(m.maxhp*4.5);m.dmg*=1.15;m.armor=0;m.xp=Math.round(m.xp*3);m.scale=(t.scale||1)*1.7;m.r=Math.round(t.r*1.7);m.cr=Math.min(14,m.r*.5);m.abT=3;m.abI=0;m.passive=false;return m;}
G.mkMonster=mkMonster;G.mkBoss=mkBoss;G.mkMini=mkMini;G.hitMonster=(...a)=>hitMonster(...a);
// v55: Spinnenphobie – Spinnen heißen und sehen aus wie Käfer
const arachN=s=>String(s).replace(/Tarantel/g,'Panzerkäfer').replace(/spinne/g,'käfer').replace(/Spinnen/g,'Käfer').replace(/Spinne/g,'Käfer');G.arachN=arachN;
G.applyArach=()=>{for(const m of G.mons||[]){if(!m.nm0)m.nm0=m.name;m.name=G.settings.arach==='1'?arachN(m.nm0):m.nm0;}};
function pickType(tx,ty,lvl){const bn=biome(tx,ty),bl=BL[bn],d=dV(tx,ty);if((SAH||MOR)&&bn==='meadow'&&lvl>16){const HM=['wolf','bear','boar','centaur','bandit','archer','griffin','werewolf'].filter(k=>MT[k]);return pick(HM);}let c=Object.keys(MT).filter(k=>{const t=MT[k];if(t.b.indexOf(bl)<0)return false;if(t.only&&t.only.indexOf(bn)<0)return false;if(bn==='dune'&&t.nodune)return false;if(bn==='heath'&&t.noheath)return false;if(t.rare)return d>=t.minD&&Math.random()<t.rare;return lvl>=t.lv[0]-1&&lvl<=Math.max(t.lv[1]*1.6+4,t.lv[1]+12);});
 if(!c.length)c=Object.keys(MT).filter(k=>MT[k].b.indexOf(bl)>=0&&!MT[k].rare&&!(MT[k].only&&MT[k].only.indexOf(bn)<0));if(!c.length)return 'rat';
 const rare=c.find(k=>MT[k].rare);if(rare)return rare;return pick(c);}
// ===================== NPCs =====================
const LORE='Das Spiel spielt im Königreich Eldmar. In der Mitte liegt die Stadt Eichenhain mit der mächtigen Burg Eichenhain auf einem Hügel im Norden der Stadt. Vor drei Nächten griff der Feuerdrache Ignarok das Land an, brannte das Dorf Aschental nieder und entführte Prinzessin Elara, die Tochter von Fürst Aldric. Der Spieler ist ein gefallener Ritter der Silberwacht, der am Aschenpass gegen Ignarok starb. Die Walküren verwehrten ihm den Einzug nach Valhalla, weil sein Werk unvollendet ist. Heilerin Mara fand ihn am Flussufer. Feinde: Die Schwarze Legion von Kaiser Valdrik aus dem Süden plant eine Invasion von Eldmar und bezahlt Räuber und Goblins; ihr Feldherr Severin hat ein Kriegslager in der Steinöde. Orte: Räuberlager von Räuberhauptmann Knut nordöstlich des Dorfes, die Hütte des Einsiedlers Bertolt im Südwesten der Wiesen, das Räubernest (Höhle von Räuberfürst Falk) bei Aschental, der alte Wachturm im Nebelmoor (Moorhexe Grimelda), Sonnenwiesen rund um Eichenhain (Tiere, Kobolde, Grauzwerge, Riesenwespen, am Rand selten Einhörner), Banditenlager im Osten der Wiesen, das zerstörte Dorf Aschental im Nordosten der Wiesen, der Finsterwald im Osten mit dem Dorf Waldheim (Försterin Liv), dem Goblinlager und der Spinnenhöhle, das Nebelmoor im Westen mit dem Pfahldorf Moorbruck (Vogt Aldwin) und der Krypta des Knochenfürsten Morvax, die Frostlande im Nordwesten mit Frosthafen (Jarl Ragna), das Graukamm-Gebirge im Norden mit der Zwergenbinge, die Aschenberge im Nordosten mit dem Außenposten Glutwacht und der Drachenfestung auf dem Goldberg, im Süden die Steinöde mit einer tiefen Schlucht und der verlassenen Mine, im Südosten die Sengenden Dünen mit Sandfeste (Fürstin Samira) und dem Grab des Sandkönigs, im Südwesten der finstere Schattenwald mit der Ruine der Abtei und einer Hexenkate. Nachts erheben sich Zombies, Skelette, Fledermäuse und Vampire, bei Vollmond Werwölfe. Der Aschenfluch: Seit Ignaroks Erwachen liegt ein Fluch über Eldmar, gewoben von Königin Morwenna (der Fluchweberin, Valdriks Schwester) in die Aschenkrone, die Kaiser Valdrik trägt. Außerhalb geweihter Mauern verfallen fast alle Geschöpfe dem Zorn; nur Runensteine der Dörfer und fließendes Wasser halten ihn fern – deshalb ist Angler Fiete an seinem Bach sicher. Der Drache ist nur Valdriks Werkzeug, nicht der eigentliche Feind. Weitere Völker: das Fellvolk in Rotfellhain tief im Finsterwald, weit im Osten und abseits von allen (Tiermenschen mit Ohren und Schweifen von Fuchs, Katze, Hund und Wolf; Häuptlingin Sirka), die Walküren und Einherjer auf dem Schildhorst hoch im Graukamm (Walküre Svanhild, die den Spieler einst nach Eldmar zurückschickte), und das feindliche Schattenreich Morhaven mit seiner Hauptstadt Schwarzwall im Schattenwald im Südwesten, wo Morwennas Dornenwachen jeden Fremden angreifen, während die unterdrückten Bürger friedlich sind. Stallmeister Matthes in Eichenhain hilft beim Zähmen von Pferden (mit Karotten) und gibt Reitern einen Sattel. Dorf Eichenhain (v21): Gärtnerin Linde (Gärtnerei) verkauft Saat, Setzlinge, Harke und Gießkanne; Lebensmittel brauchen gelockerten Boden, Wasser in höchstens 3 Feldern Nähe und Gießen; Blumen und Bäume wachsen überall außer auf Wasser, Lava und Wegen. Bäcker Bernd backt aus Feldfrüchten Gerichte mit zeitlich begrenzter Stärkung. Gildenmeisterin Isolde (Abenteurergilde) vergibt alle 3 Tage neue Aufträge und kauft Jagdbeute. Kartograph Edwin (Kartenstube) entziffert Karten, verkauft Ortsmarker und verbessert die Erkundungsreichweite. Försterin Liv in Waldheim verkauft Äxte; Holz, Stöcke und Harz sind Rohstoffe fürs Handwerk: Daraus stellt man Pfeile, Salben, Bögen und mehr selbst her, mit Trophäen von Monstern auch Schmuck, Pelzkleidung und stärkende Tränke. Jeder Händler kauft nur, was zu ihm passt; die Schmiedin nur Ausrüstung.';
const OX=VCX-96,OY=VCY-120;
const NPCS=[
 {id:'mara',name:'Heilerin Mara',short:'Mara',tx:113,ty:118,look:{body:'#5b8c5a',skin:'#f1c27d',hair:'#e8e8e8',dress:1},persona:'Ältere, weise Kräuterheilerin. Sie hat den Spieler bewusstlos am Flussufer gefunden und gesund gepflegt. Mütterlich, ruhig, ein wenig geheimnisvoll. Sie spürt, dass die Götter den Spieler zurückgeschickt haben. Sie braut aus Heilkraut Heiltränke.',greet:['Wie geht es deinen Wunden?','Die Kräuter blühen dieses Jahr spät …']},
 {id:'aldric',name:'Fürst Aldric',short:'Aldric',tx:95,ty:89,look:{body:'#6a1b2a',skin:'#e8b88a',hair:'#bdbdbd',crown:1,cape:'#8b0000'},persona:'Fürst von Eichenhain und Herr der Burg. Ernst und stolz, voller Sorge um seine entführte Tochter Elara. Spricht förmlich und gebieterisch, aber gerecht.',greet:['Sprich, Ritter.']},
 {id:'elara',name:'Prinzessin Elara',short:'Elara',abs:1,tx:LAIR.x+(HORT?3:0),ty:LAIR.y+(HORT?4:2),look:{body:'#6a4ab0',skin:'#f5d0b0',hair:'#e8c35a',dress:1,crown:1},persona:'Tochter von Fürst Aldric, vom Drachen entführt. Mutig, schlagfertig und alles andere als hilflos. Im Hort hat sie selbst nach einem Fluchtweg gesucht.',greet:['Da bist du ja, mein Retter!']},
 {id:'gunnar',name:'Drachenjäger Gunnar',short:'Gunnar',tx:82,ty:127,look:{body:'#7a2e2e',skin:'#d9a066',hair:'#c9a227',beard:'#c9a227',helm:'#8a8f96'},persona:'Rauer, vernarbter Drachenjäger aus dem Norden. Trinkt gern Met in der Taverne. Er hat seinen Bruder an Ignarok verloren und will Rache. Wortkarg, mit trockenem Humor. Er glaubt an Valhalla.',greet:['Hmpf.','Noch ein Met, und ich erzähl dir von Drachen.']},
 {id:'hilda',name:'Schmiedin Hilda',short:'Hilda',tx:108,ty:114,look:{body:'#5a4636',skin:'#e8b88a',hair:'#d35400'},persona:'Kräftige Schmiedin, direkt und laut, stolz auf ihr Handwerk. Sie hasst Wölfe, weil sie ihre Schafe reißen. Sie kennt sich mit Waffen aus: Speere stechen weit, Armbrüste durchschlagen, Langbögen treffen von weit weg.',greet:['Die Esse ist heiß!','Gute Klingen brauchen Geduld.']},
 {id:'bernd',name:'Bäcker Bernd',short:'Bernd',tx:87,ty:113,look:{body:'#e8e0cc',skin:'#f1c27d',hat:'#ffffff'},persona:'Gemütlicher, rundlicher Bäcker, redselig, lacht gern und macht schlechte Brotwitze. Er weiß, dass Saat nur nahe am Wasser gedeiht.',greet:['Frisches Brot – na ja, bald wieder!']},
 {id:'otto',name:'Wache Otto',short:'Otto',tx:108,ty:127,look:{body:'#4a5a7a',skin:'#f1c27d',helm:'#9aa0a6'},persona:'Pflichtbewusster, etwas ängstlicher Wachsoldat. Er hasst Goblins und erzählt gern, wie er beinahe einen gefangen hätte.',greet:['Alles ruhig. Glaube ich.']},
 {id:'greta',name:'Händlerin Greta',short:'Greta',tx:89,ty:132,shop:1,look:{body:'#b06a2a',skin:'#e8b88a',hair:'#5a2a1a',dress:1},persona:'Reisende Händlerin, geschäftstüchtig, feilscht gern und kennt Gerüchte aus fernen Ländern. Sie verkauft Heiltränke, Brot, Karotten und Saat und kauft Beute an.',greet:['Tränke, Brot, Saatgut! Und ich kaufe deine Beute!']},
 {id:'konrad',name:'Burgwache Konrad',short:'Konrad',tx:100,ty:106,look:{body:'#3a4a6a',skin:'#f1c27d',helm:'#9aa0a6'},persona:'Junger Wachsoldat am Burgtor. Gelangweilt, neugierig, liebt Gerüchte und Klatsch über den Hof.',greet:['Halt! Ach, du bist es.','Langweiliger Dienst heute.']},
 {id:'lukas',name:'Barde Lukas',short:'Lukas',tx:86,ty:124,wander:1.5,look:{body:'#2a7a6a',skin:'#f1c27d',hair:'#3a2a1a',hat:'#7a1a4a'},persona:'Eitler, fröhlicher Barde. Er reimt gern, übertreibt maßlos und will die Heldentaten des Spielers besingen.',greet:['♪ Oh tapfrer Recke, hör mein Lied … ♪']},
 {id:'anselm',name:'Bruder Anselm',short:'Anselm',tx:102,ty:135,wander:1,look:{body:'#6b4a2a',skin:'#e8c8a0',hair:'#9a9a9a',dress:1},persona:'Sanftmütiger Mönch der Kapelle. Er hütet alte Schriften über Drachen, Walküren, Valhalla und Fabelwesen wie Einhörner, Greife und Zentauren.',greet:['Friede sei mit dir.']},
 {id:'mia',name:'Mia',short:'Mia',tx:93,ty:124,wander:4,child:1,look:{body:'#d84a6a',skin:'#f5d0b0',hair:'#8a4a1a',dress:1},persona:'Neugieriges achtjähriges Mädchen. Sie will unbedingt Ritterin werden, stellt viele Fragen und plappert drauflos. Sie träumt davon, einmal ein Einhorn zu sehen.',greet:['Bist du ein echter Ritter?!']},
 {id:'jorg',name:'Bauer Jorg',short:'Jorg',tx:85,ty:131,wander:2,look:{body:'#7a6a3a',skin:'#d9a066',hat:'#c9a86a'},persona:'Grummeliger Bauer. Er schimpft über Wölfe, Wetter und Steuern, hat aber ein gutes Herz. Er weiß: Felder brauchen Wasser in der Nähe, sonst wächst nichts.',greet:['Diese verflixten Wölfe …']},
 {id:'hedwig',name:'Oma Hedwig',short:'Hedwig',tx:78,ty:118,wander:1,look:{body:'#5a4a6a',skin:'#e8c8a0',hair:'#ffffff',dress:1},persona:'Uralte Dorfälteste. Sie erzählt Geschichten vom letzten Drachenangriff vor 60 Jahren, ist etwas schwerhörig und sehr liebevoll.',greet:['Komm näher, Kind, ich hör so schlecht.']},
 {id:'ragna',name:'Jarl Ragna',short:'Ragna',abs:1,tx:TP('frost',0,-5).x,ty:TP('frost',0,-5).y,look:{body:'#3a4a6a',skin:'#f0d0b0',hair:'#e8c35a',helm:'#9aa0a6',cape:'#2a3a5a'},persona:'Stolze Kriegerin und Herrin von Frosthafen im hohen Norden. Hart, ehrlich, spricht wie eine Wikingerin. Die Draugr, untote Krieger, plagen ihre Stadt.',greet:['Skål, Fremder.']},
 {id:'sven',name:'Händler Sven',short:'Sven',abs:1,tx:TP('frost',7,7).x,ty:TP('frost',7,7).y,shop:2,look:{body:'#6a3a2a',skin:'#f0d0b0',hair:'#b05a1a',beard:'#b05a1a'},persona:'Dicker, fröhlicher Händler aus Frosthafen. Verkauft Große Heiltränke und Pelze, erzählt von Pinguinen und Frostriesen.',greet:['Kalt, was? Kauf was Warmes!']},
 {id:'ylva',name:'Skaldin Ylva',short:'Ylva',abs:1,tx:TP('frost',-4,1).x,ty:TP('frost',-4,1).y,wander:2,look:{body:'#4a6a8a',skin:'#f0d0b0',hair:'#ffffff',dress:1},persona:'Junge Skaldin, singt von Göttern, Walküren, Fenrir und Ragnarök. Poetisch und geheimnisvoll.',greet:['Die Nornen weben dein Schicksal, Fremder.']},
 {id:'brann',name:'Feldscher Brann',short:'Brann',abs:1,tx:TP('glut',-2,3).x,ty:TP('glut',-2,3).y,look:{body:'#5a2a1a',skin:'#d9a066',hair:'#3a2a1a',beard:'#3a2a1a',helm:'#5a5a5a'},persona:'Narbiger Feldscher und Anführer des Außenpostens Glutwacht am Rand der Aschenberge. Er heilt Verwundete und warnt vor Drachenwelpen, Lavaschleimen und dem Phönix.',greet:['Willkommen an der Glutwacht. Bleib nicht zu lange.']},
 {id:'aldwin',name:'Vogt Aldwin',short:'Aldwin',lord:1,abs:1,tx:TP('moor',0,-3).x,ty:TP('moor',0,-3).y,look:{body:'#3a4a2a',skin:'#e0b890',hair:'#5a4a3a',beard:'#5a4a3a',cape:'#2a3a1a'},persona:'Hagerer, misstrauischer Vogt von Moorbruck, einem Pfahldorf im Nebelmoor. Die Moorleichen und Irrlichter rauben ihm den Schlaf. Spricht leise und düster.',greet:['Leise … das Moor hört mit.']},
 {id:'wendla',name:'Kräuterweib Wendla',short:'Wendla',abs:1,tx:TP('moor',5,4).x,ty:TP('moor',5,4).y,wander:2,look:{body:'#4a5a3a',skin:'#d9b890',hair:'#9a9a8a',dress:1},persona:'Kauzige alte Kräuterfrau aus Moorbruck. Verkauft Tränke und murmelt Moorsprüche.',greet:['Kröte, Kraut und Krähenbein …']},
 {id:'liv',name:'Försterin Liv',short:'Liv',lord:1,abs:1,tx:TP('wald',0,-3).x,ty:TP('wald',0,-3).y,look:{body:'#3a5a2a',skin:'#f0d0b0',hair:'#c9a227',cape:'#2a4a1a'},persona:'Herrin von Waldheim, kühne Jägerin und Hüterin des Finsterwalds. Klar, schnell, spöttisch. Die Spinnen breiten sich gefährlich aus.',greet:['Leise Schritte, Fremder. Der Wald zählt sie.']},
 {id:'finn',name:'Bogenmacher Finn',short:'Finn',abs:1,tx:TP('wald',6,5).x,ty:TP('wald',6,5).y,look:{body:'#5a4a2a',skin:'#e0b890',hair:'#7a4a1a',hat:'#3a5a2a'},persona:'Bogenmacher in Waldheim. Prahlt mit seinen Langbögen und verkauft Pfeile und Bolzen.',greet:['Eibe, Sehne, Federn – mehr braucht es nicht.']},
 {id:'samira',name:'Fürstin Samira',short:'Samira',lord:1,abs:1,tx:TP('sand',0,-3).x,ty:TP('sand',0,-3).y,look:{body:'#c08a2a',skin:'#c68642',hair:'#1a1a1a',crown:1,cape:'#8a2a5a',dress:1},persona:'Stolze, kluge Fürstin der Wüstenstadt Sandfeste. Spricht blumig und bildreich. Aus dem Grab des Sandkönigs steigen Mumien, und das Skarabäus-Siegel ihrer Ahnen wurde dort begraben.',greet:['Der Wüstenwind hat dich hergetragen.']},
 {id:'hakim',name:'Händler Hakim',short:'Hakim',abs:1,tx:TP('sand',7,4).x,ty:TP('sand',7,4).y,look:{body:'#6a2a5a',skin:'#c68642',hair:'#1a1a1a',beard:'#1a1a1a',hat:'#e8e0cc'},persona:'Geschwätziger Basarhändler mit dem besten Wasser der Wüste.',greet:['Wasser, Tränke, Datteln! Beste Preise!']},
 {id:'durin',name:'Zwerg Durin',short:'Durin',abs:1,tx:TP('frost',-7,7).x,ty:TP('frost',-7,7).y,look:{body:'#5a3a2a',skin:'#e0a880',hair:'#a05a2a',beard:'#a05a2a',helm:'#8a8f96'},persona:'Grimmiger Zwergenschmied, letzter seines Clans. Die Zwergenbinge im Graukamm-Gebirge wurde von Grauzwergen und Golems überrannt; dort liegt der Ahnenhammer seines Vaters.',greet:['Bei meinem Bart …']},
 {id:'berta',name:'Witwe Berta',short:'Berta',tx:79,ty:139,wander:2,look:{body:'#4a3a4a',skin:'#e8c8a0',hair:'#9a8a7a',dress:1},persona:'Witwe aus Eichenhain. Banditen haben ihr den Ehering ihres verstorbenen Mannes gestohlen, als sie über die Felder ging. Traurig, aber zäh.',greet:['Ach … guten Tag.']}
];
// Update 13: neue Stadtbewohner (Bauer, Markthändler, Dorfleute) mit eigenem Zuhause & Tagesablauf
const TPPL={
 palm:[['jamal','Dattelbauer Jamal','Jamal','m','#c8a060','#1a1210','Dattelbauer aus Palmengrund, der Oase südöstlich von Sandfeste.',['Die Datteln sind dieses Jahr süß wie Honig.','Ohne die Quelle wäre hier nur Sand.']],['nasrin','Händlerin Nasrin','Nasrin','f','#2a7a8a','#1a1210','Händlerin in Palmengrund. Verkauft Karotten, Brot und Wasserschläuche an Karawanen.',['Frische Karotten aus dem Oasengarten!','Wasser ist hier billig – in der Wüste unbezahlbar.']],['yasmin','Kräuterkundige Yasmin','Yasmin','f','#4a6a3a','#2a1a10','Kräuterkundige der Oase. Kennt jedes Gift der Wüste und sein Gegenmittel.',['Skorpione, Taranteln, Schlangen – für jedes Gift wächst ein Kraut.','Zeig mir deine Wunde.']],['tarek','Palmholzfäller Tarek','Tarek','m','#8a5a2a','#2a1a10','Holzfäller, der die alten Palmen der Oase schlägt und Äxte verkauft.',['Palmholz ist zäh, aber biegsam.','Ohne Axt kein Holz, ohne Holz keine Brücke.']],['sami','Sami','Sami','m','#c8a050','#1a1210','Kleiner Junge aus Palmengrund, der Kamelen Namen gibt.',['Das Kamel da heißt Schnauf!','Fängst du mir einen Skorpion?'],1]],
 dorn:[['gerwald','Bauer Gerwald','Gerwald','m','#3a3a30','#5a4a3a','Bauer in Dornhag, dem Walddorf am Rand des Schwarzmoors.',['Die Rüben wachsen schief, seit die Raben kamen.','Halt dich vom Dornengrab fern.']],['margit','Krämerin Margit','Margit','f','#4a3a4a','#3a2a20','Krämerin in Dornhag. Verkauft Karotten, Brot und Fackeln.',['Karotten, Brot, Fackeln – was brauchst du?','Die Königin nimmt den Zehnten, ich nehme Gold.']],['bertolt','Köhler Bertolt','Bertolt','m','#2a2a2a','#3a3a3a','Köhler von Dornhag. Brennt Holzkohle aus Schwarzeiche, baut Laternen und verkauft Äxte.',['Rauch und Ruß, mein Leben lang.','Im Dornengrab wird es so dunkel, dass selbst Fackeln ersticken.']],['runa','Holzfällerin Runa','Runa','f','#3a4a2a','#8a4a2a','Holzfällerin aus Dornhag, schlägt Schwarzeichen im Wald.',['Schwarzeiche ist hart wie Eisen.','Die Bäume flüstern nachts. Ehrlich.']],['liese','Liese','Liese','f','#5a4a5a','#a07a4a','Kleines Mädchen aus Dornhag, das Rabenfedern sammelt.',['Willst du eine Feder? Die schwarzen bringen Glück!','Mama sagt, ich darf nicht in den Wald.'],1]],
 frost:[['eirik','Bauer Eirik','Eirik','m','#5a4a3a','#e8d8b0','Wortkarger Bauer aus Frosthafen. Baut Gerste und Rüben im kurzen Nordsommer an, schwört auf Schafsmist und hasst Frostriesen.',['Die Gerste mag keine Kälte. Ich auch nicht.','Wenn du Rüben willst – Sigrun am Markt hat welche.','Mein Schaf heißt Odin. Frag nicht.']],
  ['sigrun','Händlerin Sigrun','Sigrun','f','#6a2a2a','#d8a040','Resolute Markthändlerin aus Frosthafen. Kauft alles, was man tragen kann, und feilscht hart, aber fair.',['Kaufen, verkaufen – Hauptsache, die Münzen klingen!','Pelze, Fisch, Tränke … was brauchst du?','Ich nehme auch deinen Plunder. Zum fairen Preis!']],
  ['olaf','Fischer Olaf','Olaf','m','#3a4a5a','#c8c0b0','Alter Eisfischer. Erzählt von Seeschlangen unter dem Eis, die er natürlich alle selbst gesehen hat.',['Unter dem Eis lebt etwas Großes. Ich schwör’s.','Der Fang war mager. Die Asche verdirbt sogar das Wasser.','Setz dich, Fremder. Erzähl mir vom Süden.']],
  ['freya','Weberin Freya','Freya','f','#4a6a8a','#e8c35a','Junge Weberin, träumt davon, eines Tages mit einem Langschiff in den Süden zu segeln.',['Siehst du das Muster? Es zeigt Yggdrasil.','Eines Tages segle ich weit weg von hier.','Die Wolle von Eiriks Schafen ist die beste.']],
  ['knut','Holzhauer Knut','Knut','m','#5a3a2a','#a05a2a','Bärenstarker Holzhauer mit Rauschebart. Trinkt viel Met, lacht laut.',['Holz hacken wärmt zweimal!','Gestern sah ich einen Bären mit roten Augen. Asche im Fell, sag ich dir.','Skål, Freund!']]],
 glut:[['rurik','Feldkoch Rurik','Rurik','m','#5a3a2a','#3a2a1a','Feldkoch der Glutwacht. Baut zähen Aschenroggen an, weil sonst nichts in dieser verbrannten Erde wächst.',['Aschenroggen schmeckt bitter. Aber er macht satt.','Hunger ist der schlimmste Feind einer Wache.','Iss was, du siehst blass aus.']],
  ['hanne','Marketenderin Hanne','Hanne','f','#6a4a2a','#8a3a1a','Marketenderin, die die Soldaten versorgt. Geschäftstüchtig und schlagfertig.',['Tränke, Pfeile, Proviant – alles, was ein Soldat braucht.','Ich kaufe Beute an. Nichts Verfluchtes, bitte.','Die Drachenwelpen sind schlecht fürs Geschäft.']],
  ['dieter','Soldat Dieter','Dieter','m','#4a3a3a','#3a2a1a','Erschöpfter Soldat der Glutwacht, zählt die Tage bis zu seiner Ablösung.',['Noch 112 Tage Dienst. Dann geh ich heim.','Hörst du das Grollen? Die Berge atmen.','Halt die Augen offen hier draußen.']],
  ['ilse','Rekrutin Ilse','Ilse','f','#5a4a3a','#c9a227','Junge, übermotivierte Rekrutin, will unbedingt einen Drachenwelpen erlegen.',['Ich trainiere jeden Tag! Bald bin ich so stark wie du!','Hast du schon mal einen Drachen gesehen? Wie war’s?','Brann sagt, ich soll Geduld haben. Pah!']],
  ['gerd','Quartiermeister Gerd','Gerd','m','#3a3a3a','#7a7a7a','Pedantischer Quartiermeister, der jede Schraube zählt.',['Drei Schwerter fehlen im Bestand. DREI!','Wer hat meine Liste verlegt?','Ordnung ist das halbe Überleben.']]],
 moor:[['hinnerk','Torfbauer Hinnerk','Hinnerk','m','#4a4a2a','#6a5a3a','Torfbauer und Gemüsegärtner auf Pfählen. Kennt jedes Moorloch.',['Im Moor wächst mehr, als man denkt. Man muss nur wissen, wo.','Tritt nie auf das helle Moos. Nie.','Die Moorleichen stehlen mir die Rüben. Jede Nacht!']],
  ['gesa','Fischhändlerin Gesa','Gesa','f','#3a5a4a','#a05a2a','Laute Fischhändlerin vom Moorbrucker Markt. Hat für jeden einen Spruch.',['Frischer Aal! Fast noch lebendig!','Ich kauf dir alles ab, was nicht stinkt. Und manches, was stinkt.','Na, Held? Was darf’s sein?']],
  ['jan','Flößer Jan','Jan','m','#4a3a2a','#3a2a1a','Flößer, der Baumstämme durch die Kanäle bringt. Ruhig und abergläubisch.',['Wirf nie Brot ins Wasser. Die Toten werden hungrig.','Das Moor flüstert nachts.','Mein Floß ist mein Zuhause.']],
  ['lotte','Lotte','Lotte','f','#7a4a5a','#d08a3a','Neugieriges Moorkind, das Frösche sammelt.',['Willst du meinen Frosch sehen? Er heißt Herr Quak!','Mama sagt, ich darf nicht ins Moor. Aber die Frösche sind da!','Bist du ein echter Held?'],1],
  ['wiebke','Torfstecherin Wiebke','Wiebke','f','#5a4a3a','#9a9a8a','Ruppige Torfstecherin mit Herz aus Gold.',['Torf brennt langsam, aber lange. Wie ich.','Pass auf deine Stiefel auf, hier versinkt alles.','Schon wieder Nebel. Wie immer.']]],
 wald:[['marlene','Imkerin Marlene','Marlene','f','#6a5a2a','#c9a227','Imkerin und Bäuerin von Waldheim. Spricht mit ihren Bienen und baut Kürbisse an.',['Die Bienen sind unruhig. Die Asche verwirrt sie.','Honig heilt fast alles. Fast.','Willst du mithelfen? Nein? Schade.']],
  ['ansgar','Pelzhändler Ansgar','Ansgar','m','#5a3a1a','#5a3a1a','Pelzhändler und Markthändler in Waldheim. Kauft Felle, Fänge und Beute.',['Gute Felle, gute Preise.','Fuchspelz ist gefragt. Aber nur von gesunden Füchsen!','Was hast du mir mitgebracht?']],
  ['bodo','Holzfäller Bodo','Bodo','m','#6a3a2a','#3a2a1a','Holzfäller, riesig und sanft. Fällt nur kranke Bäume.',['Ich fälle nur, was krank ist. Der Wald dankt es mir.','Hörst du die Spechte? Gutes Zeichen.','Mein Rücken … ach.']],
  ['rika','Jägerin Rika','Rika','f','#3a5a2a','#7a4a1a','Junge Jägerin, Schülerin von Liv. Erklärt gern, warum manche Tiere rote Augen haben.',['Gesunde Füchse fliehen vor dir. Die mit roten Augen nicht – die hat Ignaroks Asche vergiftet.','Wildschweine greifen nur an, wenn du ihrem Revier zu nahe kommst.','Ein guter Jäger tötet nur, was er muss.']],
  ['kraut','Kräutermann Ole','Ole','m','#4a5a3a','#9a9a8a','Zerstreuter Kräutersammler.',['Hast du Pilzlinge gesehen? Nicht essen!','Die Schafgarbe blüht. Wunderbar.','Wo war ich? Ach ja. Kräuter.']]],
 sand:[['karim','Dattelbauer Karim','Karim','m','#8a6a3a','#1a1a1a','Dattelbauer am Rand der Oase. Bewässert sein Feld mit Kanälen, die sein Großvater grub.',['Ohne Wasser kein Leben. So einfach ist das.','Die Datteln sind dieses Jahr süß.','Der Sand frisst alles, was man nicht pflegt.']],
  ['leyla','Gewürzhändlerin Leyla','Leyla','f','#8a2a5a','#1a1a1a','Gewürzhändlerin auf dem Markt von Sandfeste. Kauft und verkauft alles, riecht nach Zimt.',['Safran, Zimt, Heiltränke – und ich kaufe deine Beute!','Hakim? Pah, meine Preise sind besser.','Komm näher, riech mal!']],
  ['amir','Wasserträger Amir','Amir','m','#e8e0cc','#1a1a1a','Fleißiger Wasserträger, kennt alle Gerüchte der Stadt.',['Wasser! Kühles Wasser!','Die Fürstin hat schlecht geschlafen, sagt man.','Hast du die Skorpione gesehen? Riesig!']],
  ['nadia','Weberin Nadia','Nadia','f','#c08a2a','#1a1a1a','Teppichweberin, deren Muster Geschichten erzählen.',['Dieser Teppich erzählt vom Sandkönig.','Jeder Faden ist eine Erinnerung.','Möchtest du einen Teppich? Er fliegt nicht. Leider.']],
  ['tarik','Töpfer Tarik','Tarik','m','#9a6a4a','#3a2a1a','Töpfer, der Krüge aus rotem Lehm brennt.',['Ein guter Krug hält das Wasser kühl.','Vorsicht, frisch gebrannt!','Die Mumien … sie stehlen meine Krüge. Warum?!']]]};
if(!SAH)delete TPPL.palm;if(!MOR)delete TPPL.dorn;
const TSHOP={nasrin:['carrot','bread','wasser','potion','arrow'],margit:['carrot','bread','fackel','potion','arrow'],sigrun:['potion','potion2','bread','carrot','arrow'],hanne:['potion','potion2','mpotion','arrow','bolt','bread','fackel'],gesa:['bread','carrot','potion','mpotion','arrow'],ansgar:['arrow','bolt','bread','potion','carrot'],leyla:['potion','potion2','mpotion','bread','arrow','bolt']};
// v20: Bewohner der neuen Königreiche
Object.assign(TPPL,{
 fell:[['ruko','Bauer Ruko','Ruko','m','#6a4a2a','#b8602a','Fuchsmann vom Fellvolk, baut Rüben und Pilze an. Redet schnell und lacht viel.',['Riechst du das? Regen kommt.','Meine Rüben sind die besten im ganzen Wald.','Ein Mensch, hier? Na so was.']],
  ['mauz','Händlerin Mauz','Mauz','f','#7a5a8a','#d9a060','Katzenfrau vom Fellvolk. Handelt mit Kräutern und Tränken und lässt sich nie übers Ohr hauen.',['Schnurr … was darf es sein?','Ich sehe im Dunkeln. Und ich sehe, wenn jemand schummelt.','Frische Kräuter, scharfe Preise.']],
  ['wuffel','Fährtenleser Bolder','Bolder','m','#5a4a3a','#8a6a4a','Hundemann vom Fellvolk, bester Spurenleser weit und breit. Treu bis in den Tod.',['Ich hab deine Spur schon vor einer Stunde gerochen.','Die Häscher riechen nach Eisen und Angst.','Wuff – äh, hallo.']],
  ['nala','Weberin Nala','Nala','f','#4a5a6a','#7a7a80','Graue Katzenfrau vom Fellvolk, webt Umhänge aus Wolfshaar.',['Fell ist wärmer als jede Wolle.','Die Legion hat meinen Bruder geholt …','Komm nicht zu nah an meine Spindel.']],
  ['tiko','Fuchsjunge Tiko','Tiko','m','#8a5a2a','#d07a32','Neugieriger Fuchsjunge vom Fellvolk, will Ritter werden.',['Bist du ein echter Ritter?!','Ich kann schon fast so schnell rennen wie Bolder!','Darf ich dein Schwert halten?'],1]],
 schild:[['ulf','Einherjer Ulf','Ulf','m','#5a6070','#c8b070','Gefallener Krieger, der auf dem Schildhorst auf seinen Platz in Valhalla wartet. Hütet die Bergziegen.',['Valhalla wartet. Ich habe Zeit.','Die Ziegen hier oben sind stärker als manche Krieger.','Auch du bist gefallen, nicht wahr? Ich sehe es an deinen Augen.']],
  ['brynja','Walküre Brynja','Brynja','f','#c8ccd8','#e8d8a8','Walküre, verwaltet Met und Vorräte des Horsts. Streng, aber gerecht.',['Met und Heiltrank, für alle, die noch kämpfen.','Wir wählen die Gefallenen. Nicht umgekehrt.','Steh gerade, Ritter.']],
  ['randver','Einherjer Randver','Randver','m','#4a5a4a','#6a4a2a','Gefallener Bogenschütze, der hier oben Pfeile schnitzt.',['Ein guter Pfeil fliegt gerade, wie ein guter Mann.','Der Wind hier oben trägt jeden Schuss.','Ich fiel bei Glutwacht. Lang ist es her.']],
  ['eira','Walküre Eira','Eira','f','#d8dce8','#f0e6c8','Junge Walküre und Heilerin des Horsts.',['Deine Wunden erzählen Geschichten.','Valhalla ist schöner, als du denkst.','Flieg nicht zu nah an die Sonne – auch wir lernen das.']],
  ['skeggi','Rabenhüter Skeggi','Skeggi','m','#3a3a3a','#2a2a2a','Wortkarger Alter, der die Raben des Horsts füttert. Die Raben bringen den Walküren Nachrichten.',['Krah.','Meine Raben sehen alles.','Die Raben sagen, du hast viel vor.']]],
 schwarz:[['wilma','Magd Wilma','Wilma','f','#5a4a4a','#6a4a3a','Magd auf den Feldern der Königin. Hasst die Dornenwachen, flüstert nur.',['Psst! Die Wachen hören alles.','Die Königin nimmt uns das halbe Korn.','Bist du … nicht von hier? Dann pass auf dich auf.']],
  ['rike','Hehlerin Rike','Rike','f','#3a3a4a','#2a1a1a','Verkauft unter der Hand, was die Dornenwachen nicht sehen sollen.',['Schnell, bevor die Wache vorbeikommt.','Keine Fragen, keine Namen.','Gold riecht nicht. Zum Glück.']],
  ['jost','Bettler Jost','Jost','m','#4a4038','#8a8a8a','Ehemaliger Schmied, dem die Königin die Werkstatt nahm.',['Eine Münze für einen alten Mann?','Ich habe einst Schwerter geschmiedet. Jetzt bettle ich.','Die Dornenfeste … dort gehen Menschen hinein, aber selten heraus.']],
  ['oswin','Köhler Oswin','Oswin','m','#2a2a2a','#3a3a3a','Köhler, der Holzkohle für die Schmieden der Legion brennen muss.',['Rauch und Asche, jeden Tag.','Die Legion braucht Kohle für ihre Klingen.','Wenn die Königin fällt … dann brenne ich nur noch für mich.']],
  ['ella','Ella','Ella','f','#6a5a7a','#a07a4a','Kleines Mädchen aus Schwarzwall, das heimlich Blumen pflanzt.',['Willst du eine Blume? Psst!','Die Wachen sind gemein.','Mama sagt, irgendwann kommt ein Ritter.'],1]]});
Object.assign(TSHOP,{mauz:['potion','potion2','mpotion','hseed','bread','arrow'],brynja:['potion','potion2','mpotion','met','arrow','bolt'],rike:['potion','potion2','bread','arrow','bolt']});
for(const tid in TPPL){const a=TADD[tid];const homes=[[tid+'_farm',a.farm[0],a.farm[1],4,3],[tid+'_h3',...a.houses[3]],[tid+'_h0',...a.houses[0]],[tid+'_h1',...a.houses[1]],[tid+'_h2',...a.houses[2]]];
 TPPL[tid].forEach((d,i)=>{const h=homes[i];const p=TP(tid,h[1]+Math.floor(h[3]/2),h[2]+h[4]);const fem=d[3]==='f';
  NPCS.push({id:d[0],name:d[1],short:d[2],abs:1,tx:p.x,ty:p.y,child:d[8]?1:0,wander:i>=2?2:0,town:tid,look:{body:d[4],skin:tid==='sand'?'#c68642':tid==='glut'?'#d9a066':'#f0d0b0',hair:d[5],dress:fem?1:0,hat:i===0?'#c9a86a':null,beard:!fem&&i%2===0&&!d[8]?d[5]:null},persona:d[6]+' Lebt in '+TOWNS.find(t=>t.id===tid).name+'.',greet:d[7]});
  if(i===0)JOBS_ADD[d[0]]=[['field','hoe',[8,12]],['door:'+tid+'_farm','idle',[3,5]],['field','hoe',[6,10]],['home','idle',[2,4]]];
  else if(i===1){JOBS_ADD[d[0]]=[['door:'+tid+'_mkt','idle',[7,10]],['home','idle',[2,4]]];SHOP_ADD[d[0]]={n:d[1].split(' ')[1]+'s Marktstand',items:TSHOP[d[0]]};}
  else JOBS_ADD[d[0]]=[['patrol','idle',[3,5]],['door:'+tid+'_mkt','idle',[3,5]],['home','idle',[3,6]],['patrol','idle',[2,4]]];});}
// Update 16: Stadtwachen
for(const [tid,nm,sh] of [['frost','Wache Torvald','Torvald'],['moor','Wache Hennes','Hennes'],['wald','Wache Kuno','Kuno'],['sand','Wache Rashid','Rashid'],['fell','Wächter Grauzahn','Grauzahn'],['schild','Walküre Gunnhild','Gunnhild']]){const tw=TOWNS.find(t=>t.id===tid);const p=TP(tid,1,tw.r-4);NPCS.push({id:'wache_'+tid,name:nm,short:sh,abs:1,tx:p.x,ty:p.y,town:tid,guard:1,look:{body:'#4a5a7a',skin:tid==='sand'?'#c68642':'#f0d0b0',helm:'#9aa0a6'},persona:'Stadtwache von '+tw.name+'. Streng, aber fair. Achtet auf Diebe und Unruhestifter.',greet:['Halte dich an die Gesetze, Fremder.','Alles ruhig in '+tw.name+'.','Diebe landen bei mir im Kerker.']});JOBS_ADD['wache_'+tid]=[['patrol','idle',[3,5]]];}
// v57: Moorhexe (Moorbruck) und Seherin (Nebelwacht)
for(const [id,nm,sh,tid,dx,body,hair,pers,greet] of [['moorhexe','Moorhexe Ilsabe','Ilsabe','moor',-2,'#2f4a32','#9a9a8a','Alte Kräuterhexe aus dem Moor. Kennt jeden Pfad durch den Sumpf und braut Tränke, die sonst niemand kann.',['Der Sumpf frisst Unvorsichtige. Mit den richtigen Stiefeln nicht.','Komm näher, ich beiße nicht. Meistens.','Mein Trank weckt Tote. Fast.']],['seherin','Seherin Ysolde','Ysolde','nebel',-2,'#4a4a7a','#d8d8e8','Blinde Seherin aus Nebelwacht. Sieht im Nebel, was anderen verborgen bleibt.',['Der Nebel lügt. Meine Augen nicht.','Du suchst etwas. Ich sehe es.','Verborgene Pfade für die, die sehen wollen.']]]){const tw=TOWNS.find(t=>t.id===tid);const p=TP(tid,dx,tw.r-4);NPCS.push({id,name:nm,short:sh,abs:1,tx:p.x,ty:p.y,town:tid,look:{body,skin:'#e8d0b8',hair,dress:1},persona:pers+' Lebt in '+tw.name+'.',greet});}
// Eichenhain: Figuren stehen vor der Tür des Hauses, neben dem sie im alten Dorf standen
const EORT={konrad:[4,-48],jorg:[-82,22],lukas:[-5,7]},EWOHN={lukas:'tavern',konrad:'cbarr',greta:'h2',mia:'h6',matthes:'h3'};
if(STADT){const weg=new Set();NPCS.forEach(n=>{if(n.abs)return;const E=EORT[n.id];if(E){n.tx=VCX+E[0]-OX;n.ty=VCY+E[1]-OY;return;}const X=n.tx+OX,Y=n.ty+OY;let best=null,bd=1e9;for(const b of BUILD){if(b.ox==null)continue;const d=Math.hypot(X-Math.max(b.ox,Math.min(b.ox+b.ow,X)),Y-Math.max(b.oy,Math.min(b.oy+b.oh,Y)));if(d<bd){bd=d;best=b;}}if(!best)return;
 const u=Math.max(-4,Math.min(4,X-best.ox-Math.floor(best.ow/2))),v=Math.max(1,Math.min(3,Y-best.oy-best.oh+1));let nx=best.door.tx+u,ny=best.y+best.h+v,ok=0;const frei=(x,y)=>walkTile(x,y)&&!weg.has(x+','+y)&&!(x===best.door.tx&&y<=best.y+best.h);for(let r=0;r<8&&!ok;r++)for(let dy=0;dy<=r&&!ok;dy++)for(let dx=-r;dx<=r&&!ok;dx++)if(frei(nx+dx,ny+dy)){nx+=dx;ny+=dy;ok=1;}weg.add(nx+','+ny);n.tx=nx-OX;n.ty=ny-OY;});}
NPCS.forEach(n=>{if(!n.abs){n.tx+=OX;n.ty+=OY;}n.x=n.hx=(n.tx+.5)*TILE;n.y=n.hy=(n.ty+.5)*TILE;n.fx=0;n.fy=1;n.wt=0;n.vx=0;n.vy=0;n.anim=0;});
G.NPCS=NPCS;G.LORE=LORE;
const JOBS={hilda:[['anvil','hammer',[7,12]],['home','idle',[3,6]],['anvil','hammer',[6,9]],['door:smith','idle',[2,4]]],
 jorg:[['field','hoe',[8,12]],['door:farm','idle',[3,5]],['field','hoe',[6,10]],['door:barn','idle',[2,4]]],
 mara:[['garden','hoe',[5,8]],['npc','heal',[3,4]],['home','idle',[3,6]],['npc','heal',[3,4]]],
 bernd:[['door:bakery','knead',[5,8]],['door:market','idle',[3,5]],['home','idle',[4,6]]],
 otto:[['patrol','idle',[2,4]],['patrol','idle',[2,4]],['home','idle',[3,5]]],konrad:[['patrol','idle',[2,3]],['home','idle',[4,6]]],
 greta:[['door:market','idle',[5,8]],['home','idle',[3,6]]],lukas:[['plaza','play',[5,8]],['door:tavern','play',[4,6]],['patrol','play',[3,5]]],
 mia:[['patrol','idle',[1,2]],['plaza','idle',[2,3]],['patrol','idle',[1,2]],['npc','idle',[2,3]]],anselm:[['door:chapel','pray',[5,8]],['garden','hoe',[4,6]],['home','idle',[3,5]]],
 hedwig:[['home','idle',[6,9]],['plaza','idle',[4,6]]],berta:[['patrol','idle',[3,5]],['home','idle',[4,6]]],gunnar:[['home','idle',[5,8]],['door:tavern','idle',[4,6]]],
 wendla:[['garden','hoe',[5,8]],['home','idle',[3,5]]],finn:[['patrol','idle',[3,5]],['home','idle',[3,5]]],hakim:[['patrol','idle',[3,5]],['home','idle',[4,6]]],durin:[['patrol','idle',[3,5]],['home','idle',[4,6]]],ylva:[['patrol','play',[3,5]],['home','play',[3,5]]],sven:[['home','idle',[4,7]],['patrol','idle',[3,5]]]};
Object.assign(JOBS,JOBS_ADD);
function npcSpot(n,at){const ht=Math.floor(n.hx/TILE),hy=Math.floor(n.hy/TILE);const ok=(x,y)=>walkTile(x,y)&&!SOLIDS[tileAt(x,y)];
 if(at==='home')return[ht,hy];if(at==='plaza')return[VCX+rint(-4,4),VCY+rint(2,4)];
 if(at.startsWith('door:')){const b=BUILD.find(q=>q.id===at.slice(5));if(b)return[b.door.tx+rint(-1,1),b.door.ty+2];}
 if(at==='anvil'){for(const b of BUILD)if(b.annex==='forge'&&Math.hypot(b.x-ht,b.y-hy)<14)return[b.x+b.w,b.y+b.h];}
 const scan=(test,R0)=>{const c=[];for(let y=hy-R0;y<=hy+R0;y++)for(let x=ht-R0;x<=ht+R0;x++)if(test(tileAt(x,y),x,y))c.push([x,y]);return c.length?pick(c):null;};
 if(at==='field'){const r=scan(t=>t===T.FIELD,14);if(r)return r;}
 if(at==='garden'){const r=scan((t,x,y)=>t===T.HERBS||(t===T.FLOWER),9);if(r)return r;}
 if(at==='npc'){const o=pick(NPCS.filter(q=>q!==n&&!q.abs&&Math.hypot(q.x-n.x,q.y-n.y)<TILE*16));if(o){n.healT=o;return[Math.floor(o.x/TILE)+1,Math.floor(o.y/TILE)];}}
 for(let k=0;k<12;k++){const x=ht+rint(-6,6),y=hy+rint(-6,6);if(ok(x,y))return[x,y];}return[ht,hy];}
// Kürzester Weg für Figuren, höchstens 70 Felder weit. Die Felder dafür werden wiederverwendet, damit abends beim Aufbruch nichts ruckelt
const PF_R=82,PF_W=PF_R*2+1,pfVon=new Int32Array(PF_W*PF_W),pfNr=new Uint16Array(PF_W*PF_W),pfQ=new Int32Array(9200);let pfLauf=0;
function npcPath(n,tx,ty){const sx=Math.floor(n.x/TILE),sy=Math.floor(n.y/TILE);if(sx===tx&&sy===ty)return[];const weit=Math.max(Math.abs(sx-tx),Math.abs(sy-ty));if(weit>70)return null;const R0=weit>16?weit+12:22,LIM=weit>16?9000:1800;
 if(++pfLauf>65535){pfNr.fill(0);pfLauf=1;}const ziel=(ty-sy+PF_R)*PF_W+tx-sx+PF_R,start=PF_R*PF_W+PF_R;let e=1,found=false;pfQ[0]=start;pfNr[start]=pfLauf;pfVon[start]=start;
 for(let i=0;i<e&&i<LIM&&!found;i++){const k=pfQ[i],dx=k%PF_W-PF_R,dy=(k/PF_W|0)-PF_R;if(k===ziel){found=true;break;}for(let q=0;q<4;q++){const nx=dx+DX4[q],ny=dy+DY4[q];if(nx>R0||nx<-R0||ny>R0||ny<-R0)continue;const m=(ny+PF_R)*PF_W+nx+PF_R;if(pfNr[m]===pfLauf||!walkTile(nx+sx,ny+sy))continue;pfNr[m]=pfLauf;pfVon[m]=k;if(e<pfQ.length)pfQ[e++]=m;}}
 if(!found)return null;const path=[];for(let k=ziel;k!==start;k=pfVon[k])path.push([k%PF_W-PF_R+sx,(k/PF_W|0)-PF_R+sy]);return path.reverse();}
function npcTick(n,dt,dn){const J=JOBS[n.id];if(!J&&!n.wander&&!n.wacht){if(n.path&&n.path.length&&stepPath(n,dt))return;n.moving=false;if(!n.loc&&n.hx!=null&&Math.hypot(n.x-n.hx,n.y-n.hy)>TILE*2&&dn>=70){n._ht=(n._ht||0)-dt;if(n._ht<=0){n._ht=3;goTo(n,Math.floor(n.hx/TILE),Math.floor(n.hy/TILE));if(!n.path.length)n.moving=false;}}return;}
 if(dn<70||(G.ui&&G.ui.dlgNpc===n)){n.moving=false;n.act=null;return;}
 if(!J){n.wt-=dt;if(n.wt<=0){n.wt=rnd(2,5);const s=npcSpot(n,'patrol');n.path=npcPath(n,s[0],s[1])||[];}}
 else if(!n.job||(n.job.done&&n.jobT<=0)){n.ji=((n.ji==null?Math.floor(Math.random()*J.length):n.ji)+1)%J.length;const j=J[n.ji];const s=npcSpot(n,j[0]);n.job={act:j[1],dur:j[2],done:false};n.path=npcPath(n,s[0],s[1])||[];n.act=null;n.jobT=0;}
 if(n.path&&n.path.length){geh(n,n.child?62:40,dt,1);n.act=null;return;}
 n.moving=false;if(n.job&&!n.job.done){n.job.done=true;n.jobT=rnd(n.job.dur[0],n.job.dur[1]);n.act=n.job.act==='idle'?null:n.job.act;if(n.act==='hammer'){n.fx=0;n.fy=-1;}if(n.act==='heal'&&n.healT){const o=n.healT,l=Math.hypot(o.x-n.x,o.y-n.y)||1;n.fx=(o.x-n.x)/l;n.fy=(o.y-n.y)/l;}}
 if(n.job)n.jobT-=dt;
 if(n.act){n.actT=(n.actT||0)+dt;const cyc=n.act==='hammer'?.9:n.act==='hoe'?1.1:1.4;if(n.actT>cyc){n.actT=0;
   if(n.act==='hammer'){for(let i=0;i<6;i++)G.parts.push({x:n.x+n.fx*14+rnd(-4,4),y:n.y+n.fy*14,z:14,vx:rnd(-90,90),vy:rnd(-90,30),life:.35,c:i%2?'#ffd54a':'#ff8a2a'});if(dn<260)sfx('hit',{x:n.x,y:n.y,vol:.25});}
   else if(n.act==='hoe'){for(let i=0;i<4;i++)G.parts.push({x:n.x+n.fx*14,y:n.y+n.fy*14+6,z:4,vx:rnd(-40,40),vy:rnd(-40,10),life:.4,c:'#6a4a2a'});}
   else if(n.act==='heal'&&n.healT){const o=n.healT;for(let i=0;i<8;i++)G.parts.push({x:o.x+rnd(-10,10),y:o.y+rnd(-6,6),z:10,vx:0,vy:-40,life:.7,c:i%2?'#7fff9a':'#c8ffd0'});}
   else if(n.act==='play'){G.parts.push({x:n.x+rnd(-6,6),y:n.y-6,z:30,vx:rnd(-20,20),vy:-40,life:.9,c:'#ffe9a0'});}
   else if(n.act==='pray'){G.parts.push({x:n.x,y:n.y-6,z:34,vx:0,vy:-25,life:.8,c:'#fff3b0'});}}}}
G.npcSwing=n=>n.swingAt&&G.time-n.swingAt<.3?Math.max(0,.22-(G.time-n.swingAt)):n.act==='hammer'||n.act==='hoe'?Math.max(0,.22-(n.actT||0)):0;
G.npcTool=n=>n.ally?'spear':G.isGuard&&G.isGuard(n)?(n.id==='wache_burg'||n.id==='konrad'?'sword':'spear'):n.id==='fiete'&&n.act==='fish'?'rod':n.ract==='saw'?'axe':n.act==='hammer'?'mace':n.act==='hoe'?'hoe':n.act==='heal'?'staff':n.act==='play'?'lute':n.ract==='read'&&n.sit?'tome_light':null;
G.npcVisible=n=>!n.dead&&!(n.vis&&!n.vis())&&(n.id!=='elara'||(G.P.main>=7&&G.P.main<30));
// In der Drachenhöhle steht Elara erst hinter der Halle (innen), nach dem Verlassen wartet sie draußen vor dem Maul
function placeElara(innen){const e=NPCS.find(n=>n.id==='elara');e.loc=null;if(HORT&&G.P.main===7){const q=innen&&G.room&&G.room.elara;if(q){e.loc=G.room;e.x=(q[0]+.5)*TILE;e.y=(q[1]+.5)*TILE;}else{e.x=(LAIR.x+3.5)*TILE;e.y=(LAIR.y+4.5)*TILE;}return;}if(G.P.main>=8){e.x=(VCX+2.5)*TILE;e.y=(VCY-(STADT?64.5:SEEH?65.5:29.5))*TILE;}else{e.x=(LAIR.x+.5)*TILE;e.y=(LAIR.y+2.5)*TILE;}}

// ===================== Spieler & Zustand =====================
const SPAWN={x:(VCX+15.5)*TILE,y:(VCY-.5)*TILE};if(STADT||SEEH){const b=BUILD.find(q=>q.id==='healer');SPAWN.x=(b.door.tx+.5)*TILE;SPAWN.y=(b.y+b.h+1.5)*TILE;}
let P;G.mons=[];G.grounds=[];G.proj=[];G.pproj=[];G.teles=[];G.floats=[];G.parts=[];G.farm=new Map();G.time=0;G.input={x:0,y:0};
G.fixT={grukk:0,bonelord:0,dragon:0,schnitter:0,eldtree:0,sandking:0};let bossT=300,spawnT=0;G.flashT=0;let fullT=0;
function newGame(diff){G.room=null;ROOMS.forEach(r=>r.chests.forEach(c=>{c.opened=false;c.at=0;}));if(diff)G.settings.diff=diff;G.saveSettings();
 P={x:SPAWN.x,y:SPAWN.y,fx:0,fy:1,hp:112,level:1,xp:0,gold:15,inv:new Array(36).fill(null),eq:{helm:null,chest:null,legs:null,boots:null,ring:null,amulet:null,ring2:null,amulet2:null},sel:0,q:{},main:0,ms:0,lgN:0,mN:0,macc:false,mflag:0,barrier:false,chat:{},kills:{},ways:{city:1},atkCd:0,swing:0,hurtT:0,dead:false,anim:0,moving:false,dodgeT:0,dodgeCd:0,poison:null,burn:null,slow:0,sta:100,mp:44,staT:0,dayT:60,side:{},z:0,vz:0,home:{bed:1},pet:null,och:{},diff:G.settings.diff,started:Date.now()};
 G.P=P;const sw=genItem('weapon',1,0,{kind:'sword',name:'Rostiges Schwert'});sw.dmg=4;P.inv[0]=sw;P.inv[1]=mkStack('bread',2);P.inv[2]=mkStack('seed',3);
 P.eq.chest=genItem('chest',1,0,{set:'ritter',name:'Leinenhemd'});P.eq.chest.def=1;
 G.slashes=[];G.farm=new Map();G.mons=[];G.grounds=[];G.leichen=[];G.puffs=[];G.proj=[];G.pproj=[];G.teles=[];G.fixT={grukk:0,bonelord:0,dragon:0,schnitter:0,eldtree:0,sandking:0};bossT=300;G.flags.barrier=false;placeElara();G.S=calc();}
G.newGame=newGame;
const xpNeed=l=>Math.round((8+6*l)*(12+1.15*Math.min(l,40)+.85*Math.max(0,l-40))*G.D().xpN);G.xpNeed=xpNeed;
const held=()=>{const it=P.inv[P.sel];return it&&it.type==='weapon'?it:null;};G.held=held;
function setCounts(){const c={};for(const k of SLOTS4){const it=P.eq[k];if(it&&it.set&&reqLvl(it)<=P.level)c[it.set]=(c[it.set]||0)+1;}return c;}G.setCounts=()=>setCounts();
// ===== Skilltree: 1 Punkt pro Stufe =====
const SKILLS=[
 {id:'vit',n:'Lebenskraft',ic:'❤',max:10,g:'Grundwerte',d:r=>`+${r*6}% max. Leben`},
 {id:'sta',n:'Ausdauer',ic:'⚡',max:10,g:'Grundwerte',d:r=>`+${r*6}% max. Ausdauer`},
 {id:'mana',n:'Geisteskraft',ic:'🔷',max:10,g:'Grundwerte',d:r=>`+${r*6}% max. Mana`},
 {id:'reg',n:'Regeneration',ic:'✚',max:10,g:'Grundwerte',d:r=>`+${r*12}% Regeneration (Leben, Ausdauer, Mana)`},
 {id:'str',n:'Waffenmeister',ic:'⚔',max:10,g:'Kampf',d:r=>`+${String(r*3.5).replace('.',',')}% Nahkampfschaden`},
 {id:'aim',n:'Adlerauge',ic:'🏹',max:10,g:'Kampf',d:r=>`+${String(r*3.5).replace('.',',')}% Fernkampfschaden`},
 {id:'arc',n:'Arkane Macht',ic:'🔮',max:10,g:'Kampf',d:r=>`+${String(r*3.5).replace('.',',')}% Zauberschaden`},
 {id:'tough',n:'Zähigkeit',ic:'🛡',max:10,g:'Kampf',d:r=>`−${(r*2.2).toFixed(1).replace('.0','').replace('.',',')}% erlittener Schaden`},
 {id:'swift',n:'Leichtfuß',ic:'🪶',max:5,g:'Besonderes',d:r=>`+${r*3}% Tempo, −${r*7}% Ausdauer für Sprinten, Springen & Ausweichen`},
 {id:'second',n:'Zweite Chance',ic:'🕯',max:1,g:'Besonderes',req:15,d:r=>`Ein tödlicher Treffer lässt dich mit 1 Leben überleben (+2 s unverwundbar). Lädt 10 Minuten nach.`}];
G.SKILLS=SKILLS;
const skR=id=>(P.skill&&P.skill[id])||0;
G.skillSpent=()=>{let n=0;for(const k in P.skill||{})n+=P.skill[k];return n;};
G.skillPts=()=>Math.max(0,(P.level-1)-G.skillSpent());
G.skillUp=id=>{const k=SKILLS.find(x=>x.id===id);if(!k)return false;P.skill=P.skill||{};const r=skR(id);if(r>=k.max||G.skillPts()<1)return false;if(k.req&&G.skillSpent()<k.req){G.toast(`Erst ${k.req} Punkte in andere Fähigkeiten stecken.`,'#ffcc80');return false;}P.skill[id]=r+1;G.S=calc();sfx('coin');G.save();return true;};
G.skillResetCost=()=>Math.max(50,P.level*25);
G.skillReset=()=>{const c=G.skillResetCost();if(!G.skillSpent())return false;if(P.gold<c){G.toast(`Zurücksetzen kostet ${c} Gold.`,'#ff8a80');return false;}P.gold-=c;P.skill={};G.S=calc();P.hp=Math.min(P.hp,G.S.maxhp);G.toast('Alle Skillpunkte zurückgesetzt.','#ffd54a');G.save();return true;};
function calc(){const L=P.level,s={base:3+L*1.2,def:0,maxhp:100+L*12,melee:0,ranged:0,spell:0,defp:0,res:0,crit:5,regen:.4,regenPct:0,hpPct:0,luck:0,spd:0,cd:.5,cls:'melee',kind:null,reach:52,arc:1.3,wdmg:0};
 const add=af=>{for(const k in af){if(k==='hp')s.maxhp+=af[k];else s[k]=(s[k]||0)+af[k];}};
 s.maxSta=100+Math.min(60,L*2);s.maxMp=40+L*4;s.mpRegen=2.5+L*.15;
 s.ufx={};const w=held();const zh=abzug(w,L);if(w){const K=WKIND[w.kind],e=itemEff(w);if(zh){s.tooHigh=w;s.abzug=zh;}else if(w.ufx){s.ufx=w.ufx;if(w.ufx.crit)s.crit+=w.ufx.crit;}s.wdmg=e.dmg*(zh?zh.dmg:1);s.cd=e.cd/(zh?zh.spd:1);if(!zh)s.crit+=e.crit;s.cls=K.cls;s.kind=w.kind;s.reach=K.reach||52;s.arc=K.arc||1.3;s.range=K.range;s.thrust=K.thrust;if(!zh)add(w.af);}
 for(const k in P.eq){const it=P.eq[k];if(!it)continue;if(reqLvl(it)>L){s.eqHigh=1;continue;}const e=itemEff(it);if(e.def)s.def+=e.def;if(e.hpPct)s.hpPct+=e.hpPct;if(e.crit)s.crit+=e.crit;if(e.luck)s.luck+=e.luck;if(e.spd)s.spd+=e.spd;if(it.ufx){const u=it.ufx;if(u.crit)s.crit+=u.crit;if(u.mspd)s.spd+=u.mspd;if(u.regen)s.regen+=u.regen;if(u.ward)s.res+=u.ward;if(u.luck)s.luck+=u.luck;if(u.ls)s.eqLs=(s.eqLs||0)+u.ls;if(u.light)s.light=(s.light||0)+u.light;}add(it.af);}
 if(s.eqLs){s.ufx=Object.assign({},s.ufx);s.ufx.ls=Math.round(((s.ufx.ls||0)+s.eqLs)*1000)/1000;}
 const sc=setCounts();s.sets=sc;for(const k in sc)SETS[k].fx(s,sc[k]);
 if(s.castFast&&s.cls==='magic')s.cd*=.8;if(sc.magier>=2){s.maxMp=Math.round(s.maxMp*1.3);s.mpRegen*=1.4;}if(s.spell>0)s.mpRegen*=1+s.spell/200;
 if(s.cls==='melee'){const K=WKIND[s.kind||'sword'];s.staCost=Math.round(5+K.cd*9);}else if(s.cls==='magic')s.mpCost=WKIND[s.kind].mana;if(zh){if(s.staCost)s.staCost*=zh.kost;if(s.mpCost)s.mpCost=Math.round(s.mpCost*zh.kost);}
 {const R=skR;s.hpPct+=R('vit')*6;s.maxSta=Math.round(s.maxSta*(1+R('sta')*.06));s.maxMp=Math.round(s.maxMp*(1+R('mana')*.06));const rg=1+R('reg')*.12;s.regen*=rg;s.mpRegen*=rg;s.staReg=rg;s.melee+=R('str')*3.5;s.ranged+=R('aim')*3.5;s.spell+=R('arc')*3.5;s.dr=R('tough')*.022;s.spd+=R('swift')*3;s.staMul=1-R('swift')*.07;if(s.staCost)s.staCost=Math.max(3,Math.round(s.staCost*s.staMul));}
 s.def=Math.round(s.def*(1+s.defp/100));s.maxhp=Math.round(s.maxhp*(1+s.hpPct/100));s.regen+=s.maxhp*s.regenPct/100;
 s.crit=Math.min(s.crit,75);s.spd=Math.min(s.spd,50);s.res=Math.min(s.res,80);
 const cb=s.cls==='magic'?s.spell:s.cls==='ranged'?s.ranged:s.melee;s.total=(s.base+s.wdmg)*(1+cb/100);s.speed=140*(1+s.spd/100)*(P.slow>0?.6:1)*((P.drunk||0)>=3?Math.max(.62,.88-((P.drunk||0)-3)*.04):1);if(P.hangover&&P.dayT<P.hangover)s.maxSta=Math.round((s.maxSta||100)*.75);if(P.rested&&P.dayT<P.rested.until){s.maxhp=Math.round(s.maxhp*(1+P.rested.b/100));s.regen*=1+P.rested.b/40;}if(P.pet)s.luck=(s.luck||0)+5;{const BF=P.buffs||{},on=k=>(BF[k]||0)>P.dayT;if(on('spd'))s.speed*=1.15;if(on('regen'))s.regen+=3+s.maxhp*.012;if(on('str'))s.total*=1.15;if(on('res'))s.res=Math.min(80,(s.res||0)+15);if(on('luck'))s.luck=(s.luck||0)+15;if(on('sta'))s.maxSta=(s.maxSta||100)+40;if(on('hp'))s.maxhp=Math.round(s.maxhp*1.2);if(on('mp')){s.maxMp+=40;s.mpRegen*=1.3;}}if(P.riding)s.speed*=1.65;if(P.climW){s.speed*=.8;s.base*=.8;s.climW=P.climW;}s.regen=Math.round(s.regen*10)/10;return s;}
G.calc=calc;

// v37: Zusatz-Schmuckplätze durch einzigartige Gegenstände
G.xslotCap=k=>{const key=k==='ring2'?'xring':'xamu';let c=-1;for(const q in P.eq){if(q===k)continue;const it=P.eq[q];if(it&&it.ufx&&it.ufx[key]!=null&&reqLvl(it)<=P.level)c=Math.max(c,it.ufx[key]);}return c;};
G.xslotCheck=()=>{for(const k of ['ring2','amulet2']){const it=P.eq[k];if(!it)continue;const c=G.xslotCap(k);if(c<0||(it.rarity||0)>c){P.eq[k]=null;if(!addItem(it)){dropGround(it,P.x,P.y+20);G.toast(`${it.name} passt nicht mehr – Inventar voll, liegt am Boden.`,'#ff8a80',true);}else G.toast(`${it.name} wurde abgelegt und ist im Inventar.`,'#ffcc80');G.invDirty=true;}}};
function addItem(it){if(it.stack){for(let i=0;i<P.inv.length;i++){const s=P.inv[i];const cap=it.type==='ammo'?999:64;if(s&&s.stack&&s.id===it.id&&s.count<cap){const mv=Math.min(cap-s.count,it.count);s.count+=mv;it.count-=mv;if(it.count<=0){G.invDirty=true;return true;}}}}
 for(let i=0;i<P.inv.length;i++)if(!P.inv[i]){P.inv[i]=it;G.invDirty=true;return true;}return false;}
function countItem(id){let n=0;for(const s of P.inv)if(s&&s.id===id)n+=s.count;return n;}
function removeItem(id,n){for(let i=0;i<P.inv.length&&n>0;i++){const s=P.inv[i];if(s&&s.id===id){const t=Math.min(n,s.count);s.count-=t;n-=t;if(s.count<=0)P.inv[i]=null;}}G.invDirty=true;}
function dropGround(it,x,y){G.grounds.push({x:x+rnd(-10,10),y:y+rnd(-10,10),sx:x,sy:y,it,t:0});}
function give(it){const nm=it.stack?`${it.name} ×${it.count}`:it.name;if(!addItem(it)){dropGround(it,P.x,P.y+20);G.toast('Inventar voll, liegt am Boden','#ff8a80');}G.toast('Erhalten: '+nm,RAR[it.rarity||0].c,false,it);}
// ===== Bier & Betrunkenheit =====
const drunkLvl=()=>{const d=P.drunk||0;return d<1?0:d<3?1:d<6?2:d<9?3:4;};G.drunkLvl=drunkLvl;
const DRUNKN=['Nüchtern','Angeheitert','Betrunken','Sturzbetrunken','Kurz vorm Umkippen'];G.DRUNKN=DRUNKN;
function drinkBeer(n){const before=drunkLvl();P.drunk=(P.drunk||0)+n;P.drunkTot=(P.drunkTot||0)+n;sfx('drink');G.floats.push({x:P.x,y:P.y-34,t:pick(['Prost! 🍺','Hicks!','Aaah …','Noch eins!']),c:'#ffd54a',life:1});
 if(P.drunk>=10){passOut();return;}const l=drunkLvl();if(l!==before&&l>=2)G.toast(`🍺 ${DRUNKN[l]}! ${l===2?'Du läufst etwas langsamer und schwankst.':'Die Welt dreht sich … du torkelst stark.'}`,'#ffd54a');G.S=calc();}
function passOut(){P.drunk=0;{const st=P.stats||(P.stats={});st.passOut=(st.passOut||0)+1;}if(G.ui&&G.ui.closeDialog)G.ui.closeDialog();G.sleepFx=3.2;G.reviveNPCs&&G.reviveNPCs();const n=Math.floor(P.dayT/DAYLEN),t=P.dayT%DAYLEN;P.dayT=(t>=28?n+1:n)*DAYLEN+60;P.poison=null;P.burn=null;G.mons=G.mons.filter(m=>m.boss==='dragon');G.proj=[];G.teles=[];
 G.room=HR;let bx=HR.door.tx,by=HR.door.ty-1;const hb=G.homeBed&&P.home&&P.home.items?G.homeBed():null,a=hb?[hb.x,hb.y]:null;if(a){const fp=G.decoFoot(hb.i,a[0],a[1]);let best=null;for(const [fx,fy] of fp)for(const [ox,oy] of [[1,0],[-1,0],[0,1],[0,-1]]){const x=HR.x0+fx+ox,y=HR.y0+fy+oy;if(x<=HR.x0||x>=HR.x0+HR.w-1||y<=HR.y0||y>=HR.y0+HR.h-1)continue;if(fp.some(([qx,qy])=>qx===fx+ox&&qy===fy+oy))continue;if(!walkTile(x,y)||SOLIDS[tileAt(x,y)])continue;best=[x,y];break;}if(best){bx=best[0];by=best[1];}}
 P.x=(bx+.5)*TILE;P.y=(by+.5)*TILE;P.prevX=null;const S=calc();G.S=S;P.hp=Math.max(P.hp,Math.round(S.maxhp*.6));P.sta=S.maxSta*.5;P.hangover=P.dayT+300;
 G.toast('😵 Du bist umgekippt …','#ffcc80',true);setTimeout(()=>G.toast('🏠 Du wachst mit dickem Kopf in deinem Haus auf. Kater: weniger Ausdauer für eine Weile.','#ffe9a0',true),1100);G.save();}
G.passOut=passOut;
function useItem(i){const it=P.inv[i];if(!it||it.type!=='food')return;const S=G.S;if(STACK[it.id].use){STACK[it.id].use(it,i);return;}if(STACK[it.id].buff){const sd=STACK[it.id];P.buffs=P.buffs||{};P.buffs[sd.buff]=P.dayT+sd.dur;G.S=calc();P.hp=Math.min(G.S.maxhp,P.hp+sd.heal);sfx('eat');G.floats.push({x:P.x,y:P.y-34,t:`${BUFFN[sd.buff][0]} ${BUFFN[sd.buff][1]}`,c:'#ffe082',life:1.3});G.toast(`${sd.ic||'🍽'} ${sd.name}: ${BUFFN[sd.buff][1]} für ${Math.round(sd.dur/60)} Min.`,'#ffe082');it.count--;if(it.count<=0)P.inv[i]=null;G.invDirty=true;return;}if(STACK[it.id].beer){drinkBeer(STACK[it.id].beer);P.hp=Math.min(S.maxhp,P.hp+STACK[it.id].heal);it.count--;if(it.count<=0)P.inv[i]=null;G.invDirty=true;return;}if(STACK[it.id].mana){if(P.mp>=S.maxMp){G.toast('Dein Mana ist schon voll','#ccc');return;}const v=Math.round(S.maxMp*STACK[it.id].mana);P.mp=Math.min(S.maxMp,P.mp+v);sfx('drink');G.floats.push({x:P.x,y:P.y-34,t:`+${v} Mana`,c:'#82b1ff',life:.9});it.count--;if(it.count<=0)P.inv[i]=null;G.invDirty=true;return;}if(P.hp>=S.maxhp&&!P.poison&&!P.burn){G.toast('Deine LP sind schon voll','#ccc');return;}const s=STACK[it.id];const h=s.pct?Math.round(S.maxhp*s.pct):s.heal;P.hp=Math.min(S.maxhp,P.hp+h);if(it.id.indexOf('potion')===0||s.cure){P.poison=null;P.burn=null;P.slow=0;}sfx(it.id.indexOf('potion')===0?'drink':'eat');G.floats.push({x:P.x,y:P.y-34,t:`+${h}`,c:'#69f0ae',life:.9});it.count--;if(it.count<=0)P.inv[i]=null;G.invDirty=true;}
function buy(id,n,price){const p=G.buyPrice?G.buyPrice(id,n):(price!=null?price:STACK[id].price*n);if(P.gold<p){G.toast('Nicht genug Gold','#ff8a80');return false;}P.gold-=p;sfx('coin');give(mkStack(id,n));return true;}
function quickHeal(){let i=P.inv.findIndex(s=>s&&s.id==='potion');if(i<0)i=P.inv.findIndex(s=>s&&s.id==='potion2');if(i<0)i=P.inv.findIndex(s=>s&&s.id==='c_salbe');if(i<0)i=P.inv.findIndex(s=>s&&(s.id==='bread'||s.id==='carrot'||s.id==='c_tee'));if(i<0){G.toast('Keine Heiltränke oder Essen dabei','#ff8a80');return;}useItem(i);}
Object.assign(G,{addItem,countItem,removeItem,give,useItem,dropGround,buy,quickHeal});
// ===================== Kampf =====================
function lvlMul(m){const d=m.lvl-P.level;return d>0?Math.max(.05,1-d*G.D().pen*1.6):1;}
// ---------- Kritische Treffer und Taumeln ----------
// Krits sind kein Zufall mehr: Sie entstehen nur im Rücken ('r') oder an einem taumelnden, betäubten oder gefrorenen Gegner ('t').
// Der Krit-Wert der Ausrüstung macht sie stärker (1.5 + Wert). Fliehende Tiere zählen nicht als Treffer in den Rücken
const KRIT={mal:1.5,ruecken:-.45,farbe:'#ff4436'};G.KRIT=KRIT;
function kritArt(m){if(m.stunT>0)return't';if(m.flee&&!m.aggro)return'';const dx=P.x-m.x,dy=P.y-m.y,d=Math.hypot(dx,dy)||1,bx=m.bx==null?m.fx:m.bx,by=m.by==null?m.fy:m.by;return d>4&&(bx*dx+by*dy)/d<KRIT.ruecken?'r':'';}
G.kritArt=kritArt;const kritMal=()=>KRIT.mal+Math.max(0,G.S.crit)/100;
// Haltung: Jeder Treffer rüttelt daran (gemessen an der Schlagdauer, damit schnelle und langsame Waffen gleich gut sind). Ist sie gebrochen, taumelt der Gegner.
// Nach vergessen Sekunden ohne Treffer ist sie wieder voll. Bosse halten mehr aus und bei jedem Mal noch etwas mehr
const HALT={klein:2.6,gross:3.7,champion:4.8,boss:5.8,vergessen:3,dauer:1.25,sperre:.1};G.HALT=HALT;
function haltung(m,g){if(m.dead||m.boss==='dragon'||m.t.worm||m.evade||m.stunT>0)return;if(G.time-(m.haltZ||0)>HALT.vergessen)m.halt=0;m.haltZ=G.time;m.halt=(m.halt||0)+g;
 const H=(m.boss==='mini'?HALT.champion:m.boss?HALT.boss:m.r>16?HALT.gross:HALT.klein)*(m.boss?1+.12*Math.min(6,m.taumN||0):1);if(m.halt<H||m.boss&&(m.sg||m.st||m.act)||m.jump>0)return;
 m.halt=0;m.taumN=(m.taumN||0)+1;m.stunT=m.taumT=HALT.dauer;m.wind=0;m.st=null;m.act=null;m.atkCd=Math.max(m.atkCd,HALT.sperre);G.floats.push({x:m.x,y:m.y-m.r-22,t:'Taumelt!',c:'#ffcc80',life:.9});sfx('taumeln',{gross:!!m.boss||m.r>16,x:m.x,y:m.y});}
let kritZ=-9;function kritFx(m,cr,ux,uy){const x=m.x-ux*m.r*.4,y=m.y-uy*m.r*.4,a0=Math.atan2(uy,ux);if(G.time-kritZ>.6||G.time<kritZ){kritZ=G.time;G.camPunch(.7);}
 for(let i=0;i<10;i++){const a=a0+(i%2?1:-1)*1.35+rnd(-.28,.28),v=rnd(150,340);G.parts.push({x,y,z:rnd(12,22),vx:Math.cos(a)*v,vy:Math.sin(a)*v,vz:rnd(20,90),g:1,life:rnd(.2,.38),k:'spark',c:i%3?KRIT.farbe:'#ffe3d6'});}
 G.floats.push({x:m.x,y:m.y-m.r-30,t:cr==='r'?'In den Rücken!':'Kritisch!',c:KRIT.farbe,life:.8});}
// Kurz vor dem Schlag und danach dreht sich ein Gegner nicht mehr mit (Sekunden). Wer sich dann hinter ihn rollt, trifft den Rücken
const FEST={vor:.26,nach:.75};
function hitMonster(m,dmg,cr,o){if(m.under||m.hid)return;if(G.v57HM)dmg=G.v57HM(m,dmg,cr,o);m.lastHit=G.time;o=o||{};if(m.dead)return;if(m.evade){G.floats.push({x:m.x,y:m.y-m.r-8,t:'Immun',c:'#9be7ff',life:.6});sfx('immune');return;}
 dmg=Math.max(1,Math.round(dmg*lvlMul(m)*(1-(m.armor||0))*(m.vulnT>0?1.3:1)));m.hp-=dmg;if(m.boss&&m.boss!=='mini'&&!m.enraged&&m.hp<m.maxhp*.4&&m.hp>0){m.enraged=1;m.dmg*=1.3;m.spd*=1.2;m.abT=Math.min(m.abT||3,.6);G.toast(`🔥 ${m.name} gerät in Raserei!`,'#ff8a65',true);for(let i=0;i<20;i++)G.parts.push({x:m.x,y:m.y,z:20,vx:rnd(-160,160),vy:rnd(-160,160),life:.7,c:'#ff5722'});}m.hitT=.12;m.aggro=true;m.provoked=true;
 if(o.pl){const uf=(G.S&&G.S.ufx)||{};if(uf.ls){const h=Math.max(1,Math.round(dmg*uf.ls));P.hp=Math.min(G.S.maxhp,P.hp+h);}if(uf.burn&&!o.elem)m.burn={t:3,dps:dmg*.15};if(uf.slow)m.slowT=2;if(uf.poison)m.burn={t:4,dps:dmg*.1};if(uf.stun&&Math.random()<uf.stun&&!m.boss)m.stunT=.9;}
 if(o.stag&&m.wind>0&&m.boss!=='dragon'){m.wind=0;m.atkCd=Math.max(m.atkCd,.6);G.floats.push({x:m.x,y:m.y-m.r-18,t:'Unterbrochen!',c:'#ffcc80',life:.6});if(o.halt)o.halt+=.6;}
 if(o.stun&&Math.random()<o.stun&&!m.boss){m.stunT=1;G.floats.push({x:m.x,y:m.y-m.r-18,t:'Betäubt!',c:'#fff59d',life:.7});}
 if(!m.st&&o.kb!==0){const dx=m.x-P.x,dy=m.y-P.y,d=Math.hypot(dx,dy)||1,kb=(m.boss?40:o.melee?220:150)*(o.kb||1)*(m.stunT>0&&!m.boss?.55:1);m.kx=dx/d*kb;m.ky=dy/d*kb;}
 // v49: Trefferwucht als Animation – Rückstoß-Zucken, Funken/Blut, Staub, Bildschirmwackeln, Krit-Zoom
 if(o.proj&&!o.fin&&komboHand().n>0&&komboHand().fx){const CI=komboHand();if(P._rcT!=null&&G.time-P._rcT<1.8)P.rcombo=(P.rcombo||0)+1;else P.rcombo=1;P._rcT=G.time;if(P.rcombo>=CI.n){P.rcombo=0;setTimeout(()=>comboFin([m],CI.fx,CI.n,G.S.total),0);}else if(P.rcombo>1)G.floats.push({x:P.x,y:P.y-48,t:`Kombo ${P.rcombo}/${CI.n}`,c:'#ffe082',life:.5});}
 if(o.pl){G.addShake(o.melee?(cr?.22:.13):(cr?.12:.05));m.squash=.18;m.rcx=m.x-P.x;m.rcy=m.y-P.y;
  const dx=m.x-P.x,dy=m.y-P.y,d=Math.hypot(dx,dy)||1,ux=dx/d,uy=dy/d,hard=m.undead||m.armor>.1||/skeleton|golem|knight|legion|blackknight|draugr|nebelgarde|frostgiant|treant/.test(m.type),ba=Math.atan2(uy,ux);
  for(let i=0;i<(cr?12:7);i++){const sp=rnd(180,380),a=ba+rnd(-.65,.65);G.parts.push({x:m.x-ux*m.r*.4,y:m.y-uy*m.r*.4,z:16,vx:Math.cos(a)*sp,vy:Math.sin(a)*sp,vz:rnd(30,110),g:1,life:rnd(.18,.34),k:hard?'spark':'blood',c:hard?(Math.random()<.5?'#fff3b0':'#ffc23a'):(Math.random()<.6?'#a01818':'#d83a2a')});}
  if(o.melee)for(let i=0;i<4;i++)G.parts.push({x:m.x+rnd(-6,6),y:m.y+m.r*.6,z:2,vx:-ux*rnd(10,40)+rnd(-20,20),vy:-uy*rnd(10,40)+rnd(-10,10),life:rnd(.4,.6),k:'dust',c:'#8f8572'});
  G._lastHard=hard;if(cr){kritFx(m,cr,ux,uy);if(o.proj)sfx('crit',{hard,x:m.x,y:m.y});}}
 if(o.elem==='fire')m.burn={t:3,dps:dmg*.18};if(o.elem==='frost')m.slowT=2.2;if(o.elem==='holy'){const h=Math.max(1,Math.round(dmg*.15));P.hp=Math.min(G.S.maxhp,P.hp+h);}
 {const n=4,col=m.undead||m.type==='skeleton'?'#e0e0e0':'#ff6b5a';for(let i=0;i<n;i++)G.parts.push({x:m.x,y:m.y,z:14,vx:rnd(-120,120),vy:rnd(-120,120),life:.28,c:col});}
 if(G.settings.dmgNums)G.floats.push({x:m.x+rnd(-6,6),y:m.y-m.r-8,t:cr?`${dmg}!`:`${dmg}`,c:cr?KRIT.farbe:(o.elem==='fire'?'#ffb070':o.elem==='frost'?'#9be7ff':'#fff'),life:.8,big:cr});
 for(let i=0;i<4;i++)G.parts.push({x:m.x,y:m.y,z:10,vx:rnd(-90,90),vy:rnd(-90,90),life:.35,c:o.pc||m.c});
 if(m.hp<=0)killMonster(m);else if(o.halt)haltung(m,o.halt);}
function pickTarget(range,cone){let best=null,bs=-1e9;const ax=G.aim?G.aim.x:P.fx,ay=G.aim?G.aim.y:P.fy;
 for(const m of G.mons){if(m.dead||m.passive&&!m.provoked&&!m.aggro&&false)continue;const dx=m.x-P.x,dy=m.y-P.y,d=Math.hypot(dx,dy);if(d-m.r>range)continue;const dot=(dx*ax+dy*ay)/(d||1);if(dot<cone)continue;const sc=dot*200-d;if(sc>bs){bs=sc;best=m;}}return best;}
let warnT=0;function warn(t){if(G.time-warnT<1.4)return;warnT=G.time;G.floats.push({x:P.x,y:P.y-40,t,c:'#ffcc80',life:1});}
// ===== v50: Waffen-Kombos – Länge und Finisher je nach Waffe; Einzigartige Waffen bringen ihren Effekt mit =====
const CMB={sword:[3,'bleed'],axe:[3,'shatter'],mace:[3,'stun'],dagger:[5,'poison'],spear:[3,'pierce'],halberd:[3,'pierce'],greatsword:[3,'whirl'],warhammer:[3,'quake'],flail:[4,'quake'],scythe:[4,'whirl'],
 bow:[4,'volley'],longbow:[4,'volley'],crossbow:[3,'pierce'],tome_fire:[4,'burn'],tome_frost:[4,'freeze'],tome_storm:[4,'chain'],tome_light:[4,'heal']};
const FXN={bleed:'Blutung',shatter:'Rüstungsbruch (+30 % Schaden)',stun:'Betäubung',poison:'Gift',pierce:'Durchbohren (trifft alle in einer Linie)',whirl:'Wirbelschlag (trifft alle ringsum)',quake:'Erdbeben (betäubt alle ringsum)',volley:'Pfeilhagel',burn:'Verbrennen',freeze:'Einfrieren',chain:'Kettenblitz',heal:'Heilung',lifesteal:'Lebensraub-Stoß'};
function comboInfo(w){if(!w||!w.uniq){const ml=!w||!WKIND[w.kind]||WKIND[w.kind].cls==='melee';return{n:ml?3:0,fx:null,name:'Wuchtschlag (+50 % Schaden, starker Rückstoß)'};}const k=w.kind||w.k;const b=CMB[k]||[3,'stun'];let n=b[0],fx=b[1];const u=(w&&w.ufx)||{};if(u.slow)fx='freeze';else if(u.burn)fx='burn';else if(u.poison)fx='poison';else if(u.stun)fx='stun';else if(u.ls)fx='lifesteal';
 const r=(w&&w.rarity)||0;if(r>=4)n++;if(r>=5)n++;n=Math.min(Math.max(n,4),6);
 // Nahkampf: immer drei Schläge. Was früher eine längere Kombo war, steckt jetzt in der Wucht des dritten Schlags
 if(!WKIND[k]||WKIND[k].cls==='melee'){const fin=1.5+.12*(n-3);return{n:3,fx,fin,name:`${FXN[fx]}, ${Math.round(fin*100-100)} % mehr Schaden`};}return{n,fx,name:FXN[fx]};}
G.comboInfo=comboInfo;
// Kombo der Waffe in der Hand. Ist sie noch zu hoch, bleibt es beim einfachen Wuchtschlag
const komboHand=()=>comboInfo(G.S.tooHigh?{kind:G.S.kind}:held());
function comboFin(targets,fx,N,dmg){if(!fx){G.floats.push({x:P.x,y:P.y-56,t:'Kombo-Finisher!',c:'#ffb74d',life:.8,big:1});return;}const cnt=targets.length;let txt=FXN[fx];const near=r=>G.mons.filter(m=>!m.dead&&!m.passive&&Math.hypot(m.x-P.x,m.y-P.y)<r);
 const ice=m=>{const d=m.boss?Math.min(2.5,N*.4):N;m.stunT=Math.max(m.stunT||0,d);m.frozenT=d;for(let i=0;i<8;i++)G.parts.push({x:m.x+rnd(-12,12),y:m.y+rnd(-8,8),z:rnd(4,30),vx:rnd(-30,30),vy:rnd(-30,30),vz:rnd(10,60),life:.6,k:'spark',c:'#bfefff'});};
 for(const m of targets){if(m.dead)continue;
  if(fx==='freeze')ice(m);
  else if(fx==='burn')m.burn={t:N+1,dps:dmg*.28,k:'fire'};
  else if(fx==='poison')m.burn={t:N+2,dps:dmg*.22,k:'poison'};
  else if(fx==='bleed')m.burn={t:N+1,dps:dmg*.22,k:'bleed'};
  else if(fx==='stun')m.stunT=Math.max(m.stunT||0,m.boss?.7:1+N*.3);
  else if(fx==='shatter')m.vulnT=4+N;
  else if(fx==='lifesteal'){const h=Math.round(G.S.maxhp*.06*N);P.hp=Math.min(G.S.maxhp,P.hp+h);G.floats.push({x:P.x,y:P.y-40,t:'+'+h,c:'#7be07f',life:.8});}
  else if(fx==='heal'){const h=Math.round(G.S.maxhp*.05*N);P.hp=Math.min(G.S.maxhp,P.hp+h);G.floats.push({x:P.x,y:P.y-40,t:'+'+h,c:'#fff3b0',life:.8});}}
 if(fx==='whirl'||fx==='quake'){const R0=(G.S.reach||40)*1.5;for(const m of near(R0+20)){if(targets.includes(m))continue;hitMonster(m,dmg*.6,false,{pl:1,kb:1.2});if(fx==='quake')m.stunT=Math.max(m.stunT||0,m.boss?.5:1.2);}if(fx==='quake')for(const m of targets)m.stunT=Math.max(m.stunT||0,m.boss?.5:1.2);G.parts.push({x:P.x,y:P.y+6,z:1,vx:0,vy:0,life:.45,k:'ring',r0:10,r1:R0+30,c:fx==='quake'?'#d8c49a':'#ffffff'});}
 if(fx==='pierce'||fx==='volley'||fx==='chain'){const t0=targets[0];if(t0){const L=fx==='chain'?near(220).filter(m=>m!==t0).slice(0,4):G.mons.filter(m=>!m.dead&&!m.passive&&m!==t0&&(()=>{const dx=m.x-P.x,dy=m.y-P.y,al=dx*P.fx+dy*P.fy,pe=Math.abs(-dx*P.fy+dy*P.fx);return al>0&&al<(fx==='volley'?320:200)&&pe<m.r+(fx==='volley'?40:16);})());for(const m of L){hitMonster(m,dmg*(fx==='chain'?.7:.8),false,{pl:1,kb:.6,elem:fx==='chain'?'storm':null});if(fx==='chain')for(let i=0;i<6;i++){const f=i/5;G.parts.push({x:t0.x+(m.x-t0.x)*f+rnd(-6,6),y:t0.y+(m.y-t0.y)*f+rnd(-6,6),z:16,vx:0,vy:0,life:.3,k:'spark',c:'#d0b0ff'});}}}}
 G.floats.push({x:P.x,y:P.y-62,t:`${N}er-Kombo: ${txt}!`,c:'#ffb74d',life:1.1,big:1});}
// Ein Nahkampfschlag trifft: A = Werte vom Beginn des Schlags (Richtung, Waffe, Nummer in der Kombo)
function schlagNah(A){const {S,RCH,t,weak,FIN,CS,CI,ux,uy}=A,fa=Math.atan2(uy,ux),finT=[];let hit=false,anyCrit=false;
  for(const m of G.mons){if(m.dead)continue;const dx=m.x-P.x,dy=m.y-P.y,d=Math.hypot(dx,dy);if(d>RCH+m.r+(FIN?20:6))continue;let a=Math.atan2(dy,dx)-fa;while(a>Math.PI)a-=6.283;while(a<-Math.PI)a+=6.283;
   let ok;if(S.thrust){const al=dx*ux+dy*uy,pe=Math.abs(-dx*uy+dy*ux);ok=al>-4&&pe<m.r+12;}else ok=Math.abs(a)<S.arc*(FIN?1.35:1)+Math.min(.45,(m.r+6)/Math.max(d,1));if(m===t)ok=true;
   if(ok){hit=true;let dmg=S.total*rnd(.85,1.15)*weak*(FIN?CI.fin||1.5:1+(CS-1)*.06);const cr=kritArt(m);if(cr){dmg*=kritMal();anyCrit=true;}const K=WKIND[S.kind]||{};hitMonster(m,dmg,cr,{halt:S.cd*weak*(K.stag?1.4:1)*(FIN?1.6:1),kb:(S.thrust?.6:K.stag?2.2:1)*(FIN?2.1:1),pl:1,melee:1,stag:K.stag||FIN,stun:K.stun});if(FIN)finT.push(m);}}
  if(FIN&&finT.length)comboFin(finT,CI.fx,CI.n,S.total);
  if(!hit){for(const n of NPCS){if(!G.npcVisible(n)||n.ko>0||n.lie||(G.room?n.loc!==G.room:!!n.loc))continue;const dx=n.x-P.x,dy=n.y-P.y,d=Math.hypot(dx,dy);if(d>RCH+10)continue;let a=Math.atan2(dy,dx)-fa;while(a>Math.PI)a-=6.283;while(a<-Math.PI)a+=6.283;if(Math.abs(a)<S.arc*.8){hitNPC(n,S.total);hit=true;break;}}}
  if(!hit&&!G.room){for(const c of G.CATS||[]){const dx=c.x-P.x,dy=c.y-P.y,d=Math.hypot(dx,dy);if(d>RCH+12)continue;let a=Math.atan2(dy,dx)-fa;while(a>Math.PI)a-=6.283;while(a<-Math.PI)a+=6.283;if(Math.abs(a)<S.arc+.3){hitCat(c);hit=true;break;}}}
  G.slashes.push({x:P.x,y:P.y,a:fa,arc:S.arc*(FIN?1.35:1),r:S.reach+(FIN?8:0),thrust:S.thrust,t:.18,dir:FIN?0:P.sdir,fin:FIN});P._cmbHit=hit;
  if(hit&&CS>1&&!FIN){G.floats.push({x:P.x,y:P.y-48,t:`Kombo ${CS}/${CI.n}`,c:'#ffe082',life:.6});}
  if(hit&&FIN)finWucht(ux,uy,finT);
  if(!hit)P.combo=0;
  if(hit)sfx(anyCrit?'crit':'hit',{hard:!!G._lastHard,heavy:!!(WKIND[S.kind]&&WKIND[S.kind].stag)||FIN});}
// ---------- Finisher (dritter Schlag) ----------
// dauer = Länge der Bewegung, treffer = Zeitpunkt des Aufpralls (Sekunden). Ausweichen bricht ihn ab
// Hoch in drei Vierteln der Zeit bis zum Aufprall, dann schnell herunter, langsam ausklingen. finS.p = Haltung im Augenblick des Treffers
let finW=null,finS=null;const FINI={dauer:.38,treffer:.17};G.FINI=FINI;
function finLand(){const A=finW;finW=null;if(!A||P.dead||P.dodgeT>0||A.room!==G.room){P.combo=0;return;}schlagNah(A);}
function finTick(dt){if(finS){const T=FINI.treffer,t=finS.t+=dt,h=finS.p,v=Math.min(.3,h*.6),u=clamp((t/T-.72)/.28,0,1),p=t<T?v*Math.sin(Math.min(1,t/T/.6)*1.571)+(h-v)*u*u:h+(1-h)*(t-T)/(FINI.dauer-T);P.swing=.22*(1-p);if(p>=1){finS=null;P.swing=0;}}
 if(finW&&((finW.w-=dt)<=0||P.dodgeT>0||P.dead))finLand();}
function finWucht(ux,uy,L){sfx('finisher',{hard:!!G._lastHard});G.addShake(.22);G.camPunch(1.25);G.zeitlupe();for(const q of L)q.hitT=.05;const m=L[0],x=m?m.x-ux*m.r*.5:P.x+ux*30,y=m?m.y-uy*m.r*.5:P.y+uy*30,ba=Math.atan2(uy,ux);
 G.parts.push({x,y:y+6,z:1,vx:0,vy:0,life:.45,k:'ring',r0:8,r1:78,c:'#fff3d0'});
 for(let i=0;i<14;i++){const a=ba+rnd(-1.1,1.1),v=rnd(170,430);G.parts.push({x,y,z:rnd(10,20),vx:Math.cos(a)*v,vy:Math.sin(a)*v,vz:rnd(50,190),g:1,life:rnd(.25,.5),k:'spark',d:.013,c:i%3?'#ffc23a':'#fff6cf'});}
 for(let i=0;i<12;i++){const a=i/12*6.283;G.parts.push({x,y:y+6,z:2,vx:Math.cos(a)*rnd(90,140),vy:Math.sin(a)*rnd(50,80),life:rnd(.45,.7),k:'dust',c:'#c8bca4'});}}
G.attack=()=>attack();function attack(){if(P.atkCd>0||P.dead||P.dodgeT>0||P.erhT>0)return;{const hs=P.inv[P.sel];if(hs&&hs.id==='rod'){if(!G._rodLatch){G._rodLatch=1;G.fishAct();}return;}if(hs&&STACK[hs.id]&&STACK[hs.id].tool&&!G.room){P.atkCd=.35;G.toolSwing();return;}}const S=G.S;if(S.cls==='melee'&&!G.room)cutGrass();
 if(S.tooHigh&&P._zhW!==S.tooHigh.uid){P._zhW=S.tooHigh.uid;warn(`Diese Waffe ist noch zu stark für dich (volle Kraft ab Stufe ${S.abzug.ab})`);}
 let weak=1;if(S.cls==='melee'){if(P.sta<S.staCost){weak=.45;P.sta=Math.max(0,P.sta-S.staCost*.3);warn('Erschöpft – schwacher Schlag!');}else P.sta-=S.staCost;P.staT=.7;}
 else if(S.cls==='magic'){if(P.mp<S.mpCost){warn('Kein Mana!');P.atkCd=.3;return;}P.mp-=S.mpCost;}
 else{const am=WKIND[S.kind].proj==='bolt'?'bolt':'arrow';if(countItem(am)<1){warn(am==='bolt'?'Keine Bolzen!':'Keine Pfeile!');P.atkCd=.4;return;}removeItem(am,1);}
 if(finW)finLand();P.atkCd=S.cd*(weak<1?1.35:1);P.swing=.22;finS=null;
 // v49: Angriffs-Kombo – 3 Schläge im Rhythmus: rechts, links, Finisher von oben
 const CI=komboHand();if(P._cmbW!==held()){P.combo=0;P.rcombo=0;}P._cmbW=held();if(S.cls==='melee'){if(P._cmbT!=null&&G.time-P._cmbT<S.cd+.75&&P._cmbHit&&P.combo<CI.n)P.combo++;else P.combo=1;P._cmbT=G.time;}
 const CS=P.combo||1,FIN=S.cls==='melee'&&CS===CI.n;P.sdir=FIN?0:CS%2===0?-1:1;if(FIN)P.atkCd*=1.25;
 if(G.aim){P.fx=G.aim.x;P.fy=G.aim.y;}const FPB=G.settings.cam==='fp'?12:0,RCH=S.reach+FPB;const rng=S.cls==='melee'?RCH+6:S.range;const precise=S.cls!=='melee'&&!!G.aim;const t=pickTarget(rng,S.cls==='melee'?(S.thrust?.9:.55):precise?.972:.86);
 if(t){const d=Math.hypot(t.x-P.x,t.y-P.y)||1;const k=S.cls==='melee'?1:precise?.5:.72;let fx=P.fx*(1-k)+(t.x-P.x)/d*k,fy=P.fy*(1-k)+(t.y-P.y)/d*k;const l=Math.hypot(fx,fy)||1;P.fx=fx/l;P.fy=fy/l;}P.atkFx=P.fx;P.atkFy=P.fy;
 if(S.cls==='melee'){const A={S,RCH,t,weak,FIN,CS,CI,ux:P.fx,uy:P.fy,room:G.room};sfx('swing',{heavy:!!(WKIND[S.kind]&&WKIND[S.kind].stag)||FIN});
  // Der Finisher holt sichtbar aus und trifft erst, wenn die Waffe unten ankommt
  if(FIN){finS={t:0,p:S.thrust?.5:.78};A.w=FINI.treffer;finW=A;}else schlagNah(A);return;}
 const K=WKIND[S.kind];const dmg=S.total*rnd(.9,1.1);
 const uf=S.ufx||{};G.pproj.push({x:P.x+P.fx*14,y:P.y+P.fy*14,vx:P.fx*K.spd,vy:P.fy*K.spd,dmg,halt:S.cd*.7,kind:K.proj,elem:K.elem||(uf.burn?'fire':uf.slow?'frost':null),pierce:(K.pierce?3:0)+(uf.pierce?2:0),kb:K.kbk||.4,life:K.range/K.spd+.05,hits:[]});
 sfx(K.cls==='magic'?'zap':'arrow');}
function jump(){if(P.dead||P.z>0||P.vz>0||P.climb||P.rootT>0||P.dodgeT>0)return;if(P.sta<6){warn('Erschöpft!');return;}P.sta-=6*(G.S.staMul||1);P.staT=.4;P.vz=262;P.z=.01;P.landSfx=true;sfx('dodge');}
G.jump=()=>jump();
// Ausweichrolle: P.dodgeT = Rolle läuft, P.schutzT = nur der erste Teil davon ist unverwundbar, P.erhT = kurze Erholung danach (langsamer, kein Angriff).
// Zu früh gedrückt (höchstens merk Sekunden) wird nachgeholt, sobald sie wieder geht. Alle Zeiten in Sekunden, weg = Strecke als Vielfaches des Lauftempos
const ROLLE={dauer:.46,schutz:.34,erholung:.16,pause:.95,merk:.18,weg:.858};G.ROLLE=ROLLE;
function dodge(){if(P.dead||P.climb)return;if(P.dodgeCd>0){if(P.dodgeCd<=ROLLE.merk)P.rolleWill=1;return;}P.rolleWill=0;if(P.sta<16){warn('Erschöpft!');return;}if(P.rootT>0){if(P.sta<35){warn('Erschöpft!');return;}P.sta-=15;P.rootT=0;G.floats.push({x:P.x,y:P.y-34,t:'Losgerissen!',c:'#a5d6a7',life:.8});}P.sta-=16*(G.S.staMul||1);P.staT=.7;let dx=G.input.x,dy=G.input.y;const l=Math.hypot(dx,dy);if(l<.2){dx=P.fx;dy=P.fy;}else{dx/=l;dy/=l;}P.ddx=dx;P.ddy=dy;P.dodgeT=ROLLE.dauer;P.schutzT=ROLLE.schutz;P.erhT=0;P.dodgeCd=ROLLE.pause;if(G.settings.cam!=='fp'&&!P.riding){P.fx=dx;P.fy=dy;}sfx(P.riding?'dodge':'rolle');}
// Schaden am Spieler: src {lvl, type:'phys'|'magic', poison, burn, chill}
function hitPlayer(dmg,src){if(P.dead||G.god)return;if(G.v57HP)dmg=G.v57HP(dmg,src);if(!(P.schutzT>0)&&G.S&&G.S.maxhp)G.addShake(Math.min(.55,.12+dmg/G.S.maxhp*2.2));if(P.frost&&src&&(src.burn||src.fire||src.boss==='dragon'||src.type==='dragon'))dmg*=.5;if(P.schutzT>0){G.floats.push({x:P.x,y:P.y-30,t:'Ausgewichen!',c:'#9be7ff',life:.6});return;}
 const D=G.D(),lvl=src.lvl||1,diff=Math.max(0,lvl-P.level),S=G.S;dmg*=1+diff*D.pen*2.4;
 const red=S.def/(S.def+50+lvl*6);if(src.type==='magic')dmg*=(1-S.res/100)*(1-red*.5);else dmg*=1-red;
 if(P.invT>0)return;dmg*=1-(S.dr||0);
 dmg=Math.max(1,Math.round(dmg*rnd(.9,1.1)));if(P.riding&&P.mount&&!P.mount.dead){const hd=Math.round(dmg*.45);dmg=Math.max(1,dmg-hd);if(hd>0)horseHurt(hd);}if(P.hp-dmg<=0&&skR('second')&&!(P.secondT>0)){dmg=Math.max(0,P.hp-1);P.secondT=600;P.invT=2;G.toast('🕯 Zweite Chance! Du überlebst mit letzter Kraft.','#ffd54a',true);for(let i=0;i<20;i++)G.parts.push({x:P.x,y:P.y,z:20,vx:rnd(-120,120),vy:rnd(-120,120),life:.8,c:'#ffe082'});}P.hp-=dmg;P.hurtT=.25;(G.onHurt&&G.onHurt(dmg)),sfx('hurt');G.floats.push({x:P.x,y:P.y-30,t:'-'+dmg,c:'#ff5252',life:.8});
 const rf=1-S.res/100;if(src.poison&&!(G.hasBuff&&G.hasBuff('antidote')))P.poison={t:3.5,dps:Math.max(1,dmg*.12*rf)};if(src.burn&&!(G.hasBuff&&G.hasBuff('fireres')))P.burn={t:3,dps:Math.max(1,dmg*.14*rf)};if(src.chill)P.slow=2*rf;if(src.root&&!(P.schutzT>0)){P.rootT=Math.max(P.rootT||0,src.root*rf);G.floats.push({x:P.x,y:P.y-30,t:src.net?'Im Netz gefangen!':'Festgehalten!',c:'#ff8a80',life:.9});}if(src.grab||src.slow)P.slow=Math.max(P.slow||0,(src.slow?2.4:1.4)*rf);if(src.pull&&!src.pull.dead){P.pullFrom=src.pull;P.pullT=.32;G.floats.push({x:P.x,y:P.y-30,t:'Herangezogen!',c:'#ff8a80',life:.8});}if(src.vamp&&!src.vamp.dead){src.vamp.hp=Math.min(src.vamp.maxhp,src.vamp.hp+dmg*.6);}
 if(P.hp<=0){P.hp=0;die();}}
function die(){sfx('death');P.dead=true;P.poison=null;P.burn=null;const loss=G.deathLoss?G.deathLoss():Math.floor(P.gold*G.D().goldLoss);P.gold-=loss;{const st=P.stats||(P.stats={});st.deaths=(st.deaths||0)+1;st.deathGold=(st.deathGold||0)+loss;}G.lastLoss=loss;G.ui&&G.ui.onDeath&&G.ui.onDeath(loss);}
G.respawn=()=>{if(G.room){G.mons=G.mons.filter(m=>m.room!==G.room.id);G.room=null;placeElara();}P.dead=false;P.x=SPAWN.x;P.y=SPAWN.y;G.S=calc();P.hp=G.S.maxhp;P.slow=0;G.teles=[];G.proj=[];G.mons.forEach(m=>m.aggro=false);};
function gainXP(x){P.xp+=x;let up=false;while(P.xp>=xpNeed(P.level)){P.xp-=xpNeed(P.level);P.level++;up=true;}if(up){sfx('levelup');const zv=G.S&&G.S.tooHigh;G.S=calc();G.invDirty=true;if(zv&&!G.S.tooHigh&&held()===zv)G.toast(`⚔ ${iname(zv)} hat jetzt volle Kraft`,'#ffd54a');P.hp=G.S.maxhp;G.toast(`⭐ Stufe ${P.level} erreicht! Volle Heilung. +1 Skillpunkt (Taste K / ⭐ im Inventar)`,'#ffd54a',true);for(let i=0;i<24;i++)G.parts.push({x:P.x,y:P.y,z:20,vx:rnd(-120,120),vy:rnd(-120,120),life:.8,c:'#ffd54a'});}}
G.gainXP=gainXP;
const UNIQ={
 skeleton:[{k:'bow',name:'Knochenbogen',ufx:{crit:10},d:'+10 % Krit'}],skarcher:[{k:'longbow',name:'Bogen des Grabwächters',ufx:{pierce:1},d:'Pfeile durchschlagen 2 weitere Gegner'}],
 reaper:[{k:'scythe',name:'Sense des Schnitters',ufx:{ls:.08},d:'Lebensraub 8 %',ch:.09},{t:'amulet',name:'Stundenglas des Todes',ufx:{crit:6},d:'+6 % Krit'}],
 vampire:[{k:'dagger',name:'Blutfang',ufx:{ls:.1},d:'Lebensraub 10 %'}],werewolf:[{k:'dagger',name:'Mondklaue',ufx:{crit:12},d:'+12 % Krit'},{set:'waldlaeufer',s:'chest',name:'Werwolfpelz',ufx:{},d:'Pelz einer Vollmondbestie'}],
 mummy:[{set:'heiler',s:'chest',name:'Binden des Pharao',ufx:{},d:'uralte Leinenbinden'}],treant:[{k:'warhammer',name:'Rindenhammer',ufx:{stun:.15},d:'zusätzlich 15 % Betäubung'}],
 scorpion:[{k:'spear',name:'Stachel der Dünen',ufx:{poison:1},d:'vergiftet Gegner'}],imp:[{k:'tome_fire',name:'Höllenfeuer-Kodex',ufx:{burn:1},d:'brennt stärker'}],
 frostgiant:[{k:'warhammer',name:'Gletscherbrecher',ufx:{slow:1},d:'verlangsamt Gegner'}],wraith:[{t:'amulet',name:'Schattenschleier',ufx:{},d:'aus Schatten gewoben'}],
 knight:[{k:'greatsword',name:'Zweihänder des Ordens',ufx:{crit:8},d:'+8 % Krit'}],draugr:[{k:'axe',name:'Draugr-Bartaxt',ufx:{slow:1},d:'verlangsamt Gegner'}],
 bandit:[{k:'flail',name:'Banditenflegel',ufx:{stun:.12},d:'12 % Betäubung'}],harpy:[{k:'longbow',name:'Federbogen der Harpyie',ufx:{crit:10},d:'+10 % Krit'}],centaur:[{k:'longbow',name:'Kentaurenbogen',ufx:{pierce:1},d:'Pfeile durchschlagen'}],
 necro:[{k:'tome_storm',name:'Buch der Toten',ufx:{ls:.05},d:'Lebensraub 5 %'}],banshee:[{t:'ring',name:'Ring der Klage',ufx:{crit:5},d:'+5 % Krit'}],
 golem:[{k:'warhammer',name:'Golemfaust',ufx:{stun:.2},d:'20 % Betäubung'}],greydwarf:[{k:'mace',name:'Moosknüppel',ufx:{slow:1},d:'verlangsamt Gegner'}],wasp:[{k:'dagger',name:'Wespenstachel',ufx:{poison:1},d:'vergiftet Gegner'}],
 kobold:[{k:'crossbow',name:'Koboldschleuder-Armbrust',ufx:{pierce:1},d:'durchschlagend'}],icewitch:[{k:'tome_frost',name:'Eisherz-Grimoire',ufx:{slow:1},d:'stärkere Verlangsamung'}],
 thornvine:[{k:'spear',name:'Dornenspieß',ufx:{poison:1},d:'vergiftet Gegner'}],shadowhound:[{k:'dagger',name:'Schattenzahn',ufx:{ls:.06},d:'Lebensraub 6 %'}]};
// v37: mehr passende Einzigartige je Monsterart + Boss-Einzigartige (mit Extra-Schmuckplätzen)
Object.assign(UNIQ,{kobold:[{t:'ring',name:'Glitzerstein der Kobolde',ufx:{luck:10,crit:3}}],
 wolf:[{t:'amulet',name:'Wolfszahn-Halskette',ufx:{crit:6}}],boar:[{k:'spear',name:'Keilerhauer-Speer',ufx:{stun:.1}}],fox:[{t:'ring',name:'Fuchsschwanz-Ring',ufx:{mspd:6}}],
 slime:[{t:'ring',name:'Schleimperle',ufx:{regen:1.5}}],spider:[{k:'dagger',name:'Spinnenfang',ufx:{poison:1,slow:1}}],goblin:[{k:'dagger',name:'Goblin-Zahnstocher',ufx:{crit:8}}],
 shaman:[{k:'tome_fire',name:'Kritzelbuch des Schamanen',ufx:{burn:1}}],bear:[{set:'waldlaeufer',s:'chest',name:'Bärenfell-Umhang',ufx:{regen:2}}],orc:[{k:'axe',name:'Orkischer Hackspalter',ufx:{crit:6,stun:.08}}],
 troll:[{k:'mace',name:'Trollkeule',ufx:{stun:.15}}],minotaur:[{k:'axe',name:'Labyrinth-Doppelaxt',ufx:{crit:8}}],basilisk:[{t:'amulet',name:'Versteinertes Basiliskenauge',ufx:{ward:8}}],
 ghoul:[{t:'ring',name:'Moorlicht-Ring',ufx:{regen:1}}],witch:[{k:'tome_storm',name:'Hexenkessel-Grimoire',ufx:{poison:1}}],icewolf:[{t:'amulet',name:'Frostzahn-Halskette',ufx:{crit:5,mspd:5}}],
 wyrmling:[{t:'ring',name:'Drachenschuppen-Ring',ufx:{ward:10}}],salamander:[{t:'amulet',name:'Glutechsen-Amulett',ufx:{ward:6,regen:1}}],trapper:[{k:'crossbow',name:'Fallenstellers Armbrust',ufx:{slow:1}}],
 legarch:[{k:'longbow',name:'Legionsbogen',ufx:{pierce:1,crit:4}}],nebelgarde:[{set:'ritter',s:'helm',name:'Nebelgardisten-Helm',ufx:{ward:6}}],sucher:[{k:'spear',name:'Sucherstachel',ufx:{poison:1}}],
 griffin:[{t:'amulet',name:'Greifenfeder-Talisman',ufx:{mspd:10}}],unicorn:[{t:'amulet',name:'Einhorn-Splitter',ufx:{regen:3}}],phoenix:[{t:'amulet',name:'Phönixfeder',ufx:{regen:4,ward:6}}],
 jackal:[{k:'dagger',name:'Schakalzahn',ufx:{crit:8}}],zombie:[{t:'ring',name:'Grabring',ufx:{regen:1}}],bat:[{t:'amulet',name:'Fledermausschwingen-Anhänger',ufx:{mspd:5}}],
 legion:[{set:'ritter',s:'chest',name:'Legionärs-Kürass',ufx:{ward:5}}],blackknight:[{set:'ritter',s:'chest',name:'Schwarzer Kürass',ufx:{ward:7}}]});
UNIQ.kobold[0].d=UFXD(UNIQ.kobold[0].ufx);
const BUNIQ={fenris:[{t:'amulet',name:'Rudelzahn-Halskette',ufx:{xamu:1,crit:4}}],grukk:[{t:'ring',name:'Häuptlingsring der Goblins',ufx:{xring:1}}],keiler:[{t:'amulet',name:'Eisenborsten-Amulett',ufx:{ward:5,regen:1}}],
 ursus:[{t:'amulet',name:'Herz des Alten Bären',ufx:{xamu:2,regen:2}}],arachna:[{t:'ring',name:'Ring der Spinnenkönigin',ufx:{xring:2,ward:5}}],asterion:[{t:'ring',name:'Labyrinthsiegel',ufx:{xring:3}}],
 darkknight:[{t:'amulet',name:'Orden des Schwarzen Ritters',ufx:{xamu:3,crit:5}}],cerberus:[{t:'amulet',name:'Dreifaches Höllenhalsband',ufx:{xamu:4,ward:8}}],vampirelord:[{t:'ring',name:'Blutsiegel Morgraths',ufx:{xring:4,regen:3}}],
 valdrik:[{t:'ring',name:'Siegelring des Nebelkaisers',ufx:{xring:5,crit:6}}],morwenna:[{t:'amulet',name:'Medaillon der Fluchweberin',ufx:{xamu:5,ward:10}}],dragon:[{t:'ring',name:'Ignaroks Herzschuppe',ufx:{xring:5,ward:12}}],
 'd:wtower':[{t:'amulet',name:'Grimeldas Krötenamulett',ufx:{xamu:1,regen:1.5}}],'d:witchhut':[{t:'ring',name:'Morghas Kesselring',ufx:{xring:2}}],'d:abbey':[{t:'amulet',name:'Rosenkranz des Abtes',ufx:{xamu:3,ward:6}}]};
G.BUNIQ=BUNIQ;

G.UNIQ=UNIQ;G.killMonster=m=>killMonster(m);G.hitPlayer=(d,o)=>hitPlayer(d,o||{});
G.mkUnique=(...a)=>mkUnique(...a);function mkUnique(e,il,src){const o={name:e.name,src,ufx:e.ufx,ud:e.d||(e.ufx?UFXD(e.ufx):''),uniq:1};const rr0=Math.random(),rar=rr0<.03?5:rr0<.3?4:3;if(e.k&&WKIND[e.k])return genItem('weapon',il+1,rar,Object.assign(o,{kind:e.k}));if(e.set)return genItem(e.s,il+1,rar,Object.assign(o,{set:e.set,kind:e.k}));return genItem(e.t,il+1,rar,o);}
function killMonster(m){const n=G.grounds.length;killMonster0(m);if(G.phBeute)G.phBeute(m,n);}
function killMonster0(m){m.dead=true;G.v57Kill&&G.v57Kill(m);if(m.lastHit&&G.time-m.lastHit<.2){G.addShake(m.boss?.6:.2);if(m.boss)G.camPunch(1.4);for(let i=0;i<(m.boss?36:12);i++)G.parts.push({x:m.x,y:m.y,z:12,vx:rnd(-200,200),vy:rnd(-200,200),vz:rnd(60,200),g:1,life:rnd(.4,.75),k:'chunk',c:i%3?m.c:'#ffffff'});G.parts.push({x:m.x,y:m.y+m.r*.5,z:1,vx:0,vy:0,life:.45,k:'ring',r0:m.r*.6,r1:m.r*2.6+18,c:'#e8dcc0'});for(let i=0;i<8;i++){const a=i/8*6.283;G.parts.push({x:m.x,y:m.y+m.r*.5,z:2,vx:Math.cos(a)*70,vy:Math.sin(a)*40,life:.6,k:'dust',c:'#a89a84'});}}if(m.boss&&!m.summoned){P.bossK=(P.bossK||0)+1;if(m.B&&m.B.dboss&&m.B.dk){const bs=P.bossSeen||(P.bossSeen={});bs['d_'+m.B.dk]=(bs['d_'+m.B.dk]||0)+1;}else if(BOSSES[m.boss]&&m.boss!=='mini'){const bs=P.bossSeen||(P.bossSeen={});bs[m.boss]=(bs[m.boss]||0)+1;}if(0){const bs=P.bossSeen||(P.bossSeen={});bs['d_'+m.B.dk]=(bs['d_'+m.B.dk]||0)+1;}G.onBossKill&&setTimeout(G.onBossKill,50);}if(m.realm)G.realmKilled(m);if(m.mistg)G.mistKilled(m);if(!m.summoned&&(m.type==='centaur'&&Math.random()<(m.boss?.6:.18)||m.boss&&m.boss!=='mini'&&Math.random()<.05)){const D=G.D();dropGround(mkBarding(m.lvl+(D.ilvl||0),Math.max(m.boss?2:0,rollRar(D.M))),m.x,m.y);G.toast('🐎 Eine Pferderüstung ist gefallen!','#ffd54a');}if(P.side)for(const k in SQ){const q=SQ[k],st=P.side[k];if(st&&st.st==='active'&&q.kill===m.type&&!m.summoned&&st.c<q.cnt){st.c++;if(st.c===q.cnt)G.toast(`📜 ${q.n}: erledigt! Zurück zu ${npcById(q.npc).short}.`,'#ffd54a',true);}}sfx(m.boss?'bosskill':'kill',m);if(m.boss==='dragon')sfx('aggro',{type:'dragon'});const D=G.D();const diff=m.lvl-P.level;let xp=m.xp;if(diff<=-7)xp*=.05;else if(diff<=-4)xp*=.3;else if(diff>=2)xp*=1+Math.min(diff,4)*.08;if(m.summoned)xp=0;if(m.boss){const bk=m.boss==='mini'?'mini:'+(m.room||m.type):m.boss;P.bossN=P.bossN||{};const bn=P.bossN[bk]||0;xp*=Math.max(.15,1/(1+bn*.8));P.bossN[bk]=bn+1;}xp=m.summoned?0:Math.max(1,Math.round(xp));
 if(xp>0){gainXP(xp);G.floats.push({x:m.x,y:m.y-m.r-22,t:`+${xp} XP`,c:'#b388ff',life:1.1});}
 for(let i=0;i<14;i++)G.parts.push({x:m.x,y:m.y,z:12,vx:rnd(-140,140),vy:rnd(-140,140),life:.55,c:m.c});
 const q=P.q;if(!m.boss&&!m.summoned)P.kills[m.type]=(P.kills[m.type]||0)+1;{const st=P.stats||(P.stats={});st.kills=(st.kills||0)+1;if(m.boss&&m.boss!=='mini')st.bosses=(st.bosses||0)+1;else if(m.boss==='mini')st.minis=(st.minis||0)+1;}
 if(P.main===2&&!m.summoned&&P.mN<qd('prove')){P.mN++;if(P.mN===qd('prove'))G.toast('⚔ Bewährt! Kehre zu Fürst Aldric zurück.','#ffd54a',true);}
 if(!m.summoned&&(m.type==='wolf'||m.type==='icewolf')&&q.wolves==='active'&&q.wolfN<qd('wolves')){q.wolfN++;if(q.wolfN===qd('wolves'))G.toast('🐺 Genug Wölfe erlegt! Zurück zu Schmiedin Hilda.','#ffd54a',true);}
 if(!m.summoned&&m.type==='draugr'&&q.draugr==='active'&&q.draugrN<qd('draugr')){q.draugrN++;if(q.draugrN===qd('draugr'))G.toast('⚔ Die Draugr sind zurückgeschlagen! Zurück zu Jarl Ragna.','#ffd54a',true);}
 if(!m.summoned&&m.type==='goblin'&&q.ears==='active'&&countItem('ear')+G.grounds.filter(g=>g.it.id==='ear').length+(G.phWartet?G.phWartet('ear'):0)<qd('ears')&&Math.random()<.5)dropGround(mkStack('ear',1),m.x,m.y);
 mainKill(m);
 if(m.boss){if(m.B.fixed&&BOSSES[m.boss]&&!m.B.mini)G.fixT[m.boss]=m.boss==='dragon'?180:240;
  if(m.B.herald&&P.main===5&&P.macc&&!(P.shards||{})[m.boss]){P.shards=P.shards||{};P.shards[m.boss]=1;const n=Object.keys(P.shards).length;G.flashT=1;G.toast(`🔥 Glutsiegel-Splitter erbeutet! (${n}/3)`+(n>=3?' Bring sie zu Gunnar!':''),'#ffd54a',true);}
  else if(m.boss==='dragon'&&P.main===6){P.main=7;placeElara(1);G.toast('🐉 IGNAROK IST GEFALLEN! Sprich mit Prinzessin Elara.','#ffd54a',true);G.flashT=1.2;}
  else G.toast(`🏆 ${m.name} besiegt!`,'#ffd54a',true);}
 if(m.summoned)return;
 if(Math.random()<.6||m.boss){const g=Math.max(1,Math.round(rint(m.lvl,m.lvl*3)*(m.boss?8:1)*D.gold));G.grounds.push({x:m.x+rnd(-8,8),y:m.y+rnd(-8,8),gold:g,it:G.goldIt,t:0});}
 if(Math.random()<(m.boss?.35:.05))dropGround(mkStack(m.lvl>=18&&Math.random()<.3?'potion2':'potion',1),m.x,m.y);
 if(!m.boss&&Math.random()<.04)dropGround(mkStack(pick(P.carrotOK?['seed','hseed','carrot']:['seed','hseed','seed']),rint(1,2)),m.x,m.y);
 if(m.t.shot&&m.t.shot.kind==='arrow'&&Math.random()<.45)dropGround(mkStack('arrow',rint(3,8)),m.x,m.y);else if(Math.random()<.04)dropGround(mkStack(Math.random()<.6?'arrow':'bolt',rint(2,6)),m.x,m.y);
 if(Math.random()<.025)dropGround(mkStack('mpotion',1),m.x,m.y);
 if(m.summoned)return;
 if(!m.boss&&STACK['m_'+m.type]&&Math.random()<.05*(1+G.S.luck/200)){dropGround(mkStack('m_'+m.type,1),m.x,m.y);G.floats.push({x:m.x,y:m.y-m.r-36,t:'✦ '+STACK['m_'+m.type].name,c:'#ffcc80',life:1.4});}
 {const bk2=m.B&&m.B.dk?'d:'+m.B.dk:m.boss&&m.boss!=='mini'?m.boss:null;if(bk2&&BUNIQ[bk2]&&Math.random()<.06*(1+G.S.luck/100)){const e=pick(BUNIQ[bk2]);const it=mkUnique(e,m.lvl+G.D().ilvl,`${m.name} (Stufe ${m.lvl})`);dropGround(it,m.x,m.y);G.flashT=.8;G.toast(`★ EINZIGARTIG: ${it.name}!`,'#ff3a3a',true,it);}}
 {const U=UNIQ[m.type]||(m.B&&m.B.mini&&UNIQ[m.B.base]);if(U){const e=pick(U);if(Math.random()<(e.ch||.035)*(m.boss?4:.08)*(1+G.S.luck/100)){const it=mkUnique(e,m.lvl+G.D().ilvl,`${m.name} (Stufe ${m.lvl})`);dropGround(it,m.x,m.y);G.flashT=.8;G.toast(`★ EINZIGARTIG: ${it.name}!`,'#ff3a3a',true,it);}}}
 const mini=m.B&&m.B.mini;const ch=m.B&&m.B.herald?1:Math.min(.95,(mini?D.chM:m.boss?D.chB:D.chN)*(1+G.S.luck/100));
 if(Math.random()<ch){const rar=rollRar(mini?D.M:m.boss?D.B:D.N);const il=m.lvl+D.ilvl+(m.boss?2:0);let it;const src=`${m.name} (Stufe ${m.lvl})`;
  if(m.boss&&(!mini||m.B.dboss)&&m.B.loot&&m.B.loot.length&&(m.B.herald||rar>=4||Math.random()<.6)){const e=pick(m.B.loot);const xo={ufx:e.ufx,ud:e.d};const rr=m.B.herald?Math.max(rar,3):rar;const bk=mini?undefined:m.boss;it=e.k&&WKIND[e.k]?genItem('weapon',il,rr,Object.assign({kind:e.k,name:e.name,boss:bk,f:e.f,src},xo)):e.set?genItem(e.s,il,rr,Object.assign({set:e.set,kind:e.k,name:e.name,boss:bk,f:e.f,src},xo)):genItem(e.t,il,rr,Object.assign({name:e.name,boss:bk,f:e.f,src},xo));if(!it.ufx&&it.af){const fk=e.f&&it.af[e.f]!=null?e.f:Object.keys(it.af)[0];if(fk){const sm=rr===5?2.2:rr===4?1.8:1.6;it.af[fk]=Math.round(it.af[fk]*sm*10)/10;it.ud=`${rr===5?'Mythischer ':''}Segen von ${m.name.split(',')[0]}: Hauptwert +${Math.round((sm-1)*100)} %`;}}}
  else{const lg=LG[(m.B&&m.B.lg)||(m.B?MT[m.B.base]&&MT[m.B.base].lg:null)||m.t.lg]||LG.beast;it=lootItem(pick(lg),il,rar,{bossy:!!m.boss,src});}
  dropGround(it,m.x,m.y);if(it.kind&&WKIND[it.kind]&&WKIND[it.kind].cls==='ranged')dropGround(mkStack(it.kind==='crossbow'?'bolt':'arrow',it.kind==='crossbow'?8:15),m.x,m.y);
  if(rar===5){G.flashT=2;G.toast(`✦✦ MYTHISCH! ${it.name} ✦✦`,RAR[5].c,true,it);}else if(rar>=3)G.toast(`${RAR[rar].n}e Beute ist gefallen!`,RAR[rar].c,false);}}
function shoot(m,ax,ay,s){if(s.root){s=Object.assign({},s);}sfx(s.kind==='arrow'||s.kind==='rock'?'arrow':'zap',m);const d=Math.hypot(ax,ay)||1;G.proj.push({own:m,x:m.x,y:m.y,vx:ax/d*s.spd,vy:ay/d*s.spd,dmg:m.dmg*(s.mul||1),lvl:m.lvl,c:s.c,kind:s.kind,poison:s.poison,burn:s.burn,chill:s.chill,slow:s.slow,pull:s.pull,root:s.root,net:s.net,blind:s.blind,type:s.kind==='arrow'||s.kind==='rock'?'phys':'magic',life:2.4,r:s.kind==='arrow'||s.kind==='rock'?5:7});}
function monSkills(m,dt,d,dx,dy){const sk=m.t.sk;if(!sk||m.boss==='dragon')return;m.skCd=(m.skCd==null?rnd(1.5,3.5):m.skCd)-dt;
 if(sk.indexOf('regen')>=0&&G.time-(m.lastHit||0)>3&&m.hp<m.maxhp){m.hp=Math.min(m.maxhp,m.hp+m.maxhp*.03*dt);if(Math.random()<.1)G.parts.push({x:m.x+rnd(-10,10),y:m.y,z:20,vx:0,vy:-30,life:.5,c:'#7fff7a'});}
 if(sk.indexOf('howl')>=0&&!m.howled&&!m.summoned&&m.aggro){m.howled=1;if(Math.random()<.5){sfx('aggro',{type:'wolf',x:m.x,y:m.y});G.floats.push({x:m.x,y:m.y-m.r-16,t:'Auuuu!',c:'#ffcc80',life:1});const k=mkMonster(m.type,m.lvl,m.x+rnd(-60,60),m.y+rnd(-60,60));if(canMove(k.x,k.y,k.cr)){k.aggro=true;k.howled=1;k.summoned=true;G.mons.push(k);}}}
 if(m.skCd>0||m.st)return;if(G.v58Sk&&G.v58Sk(m,dt,d,dx,dy))return;
 if(sk.indexOf('aura')>=0&&d<130){P.slow=Math.max(P.slow||0,.4);}
 const opts=sk.filter(k=>(k==='leap'&&d>70&&d<230)||(k==='web'&&d<300)||(k==='pull'&&d>90&&d<300)||(k==='blink'&&d>60&&d<320)||(k==='root'&&d<200)||(k==='net'&&d<260)||(k==='scream'&&d<220)||(k==='raise'&&d<300&&G.mons.filter(q=>q.summoner===m&&!q.dead).length<3));if(!opts.length)return;const a=pick(opts);
 if(a==='root'){G.teles.push({x:P.x,y:P.y,r:38,t:.85,max:.85,dmg:m.dmg*.4,lvl:m.lvl,c:'90,200,70',type:'phys',root:1.4});m.skCd=rnd(4,6);m.swing=.3;return;}
 if(a==='net'){shoot(m,dx,dy,{c:'#d8c8a0',spd:300,kind:'net',mul:.2,root:1,net:1});m.skCd=rnd(5,7);m.swing=.25;return;}
 if(a==='scream'){G.teles.push({x:m.x,y:m.y,r:150,t:.9,max:.9,dmg:m.dmg*.5,lvl:m.lvl,c:'190,160,255',type:'magic',slow:1,ring:1});m.skCd=rnd(6,8);return;}
 if(a==='raise'){for(let i=0;i<2;i++){const k=mkMonster(pick(['skeleton','zombie']),Math.max(1,m.lvl-1),m.x+rnd(-50,50),m.y+rnd(-50,50));if(canMove(k.x,k.y,k.cr)){k.aggro=true;k.summoned=true;k.summoner=m;G.mons.push(k);for(let j=0;j<8;j++)G.parts.push({x:k.x,y:k.y,z:4,vx:rnd(-50,50),vy:-60,life:.5,c:'#7a5aa0'});}}m.skCd=rnd(7,9);return;}
 if(a==='leap'){m.st='wind';m.stT=.45;m.ddx=dx/d;m.ddy=dy/d;m.skCd=rnd(3,5);}
 else if(a==='web'){shoot(m,dx,dy,{c:'#e8e8f0',spd:260,kind:'web',mul:.4,slow:1});m.skCd=rnd(4,6);m.swing=.25;}
 else if(a==='pull'){shoot(m,dx,dy,{c:m.t.vamp?'#c0102a':'#6a8a3a',spd:330,kind:'hook',mul:.5,pull:m});m.skCd=rnd(5,7);m.swing=.25;}
 else if(a==='blink'){m.st='blink';m.stT=.45;m.skCd=rnd(5,8);}}
// v20: Boss-Phasen, angekündigte Angriffe, thematische Diener
const ABN={slam:'Zerschmettern!',leap:'Sprungangriff!',combo:'Klingenwirbel!',sweep:'Rundumschlag!',fire:'Feuerregen!',volley:'Geschosshagel!',summon:'Ruft Diener!',line:'Sturmangriff!',quake:'Erdbeben!',inferno:'FEUERSTURM!'};
const MTHEME={zombie:'skeleton',ghoul:'skeleton',mummy:'scorpion',vampire:'bat',wraith:'skeleton',reaper:'skeleton',necro:'skeleton',banshee:'skeleton',treant:'pilzling',frostgiant:'icewolf',troll:'kobold',knight:'skeleton',basilisk:'salamander',minotaur:'bandit'};
const FIREB=new Set(['imp','lavaslime','salamander','wyrmling','phoenix']);
function bossExtra(m){if(m._ex)return m._ex;if(BPAT2[m.boss])return m._ex=BPAT2[m.boss];if(m.B&&m.B.dk&&BPAT2['d:'+m.B.dk])return m._ex=BPAT2['d:'+m.B.dk];const b=m.B.base||m.type,t=MT[b]||m.t||{};return m._ex=m.boss==='dragon'?['inferno','line']:FIREB.has(b)?['inferno']:t.ai==='ranged'||t.shot?['quake']:['line','quake'];}
function bossAbility(m,dt,d){const isB=m.boss!=='mini'||m.B.dboss;
 if(!m.enraged&&m.hp<m.maxhp*.5&&isB){m.enraged=true;m.spd*=1.2;sfx('horn');G.toast(`🔥 ${m.name} gerät in Raserei – neue Angriffe!`,'#ff6e6e',true);for(let i=0;i<14;i++)G.parts.push({x:m.x,y:m.y,z:20,vx:rnd(-160,160),vy:rnd(-160,160),life:.6,c:'#ff4a2a'});}
 if(!m.desp&&m.hp<m.maxhp*.25&&isB){m.desp=true;G.toast(`☠ ${m.name} kämpft verzweifelt – weich aus!`,'#ff5252',true);m.abT=Math.min(m.abT,.6);const kids=G.mons.filter(k=>k.parent===m&&!k.dead).length;if(kids<5)for(let i=0;i<3;i++){const k=mkMonster(m.B.minion||MTHEME[m.B.base]||m.type,Math.max(1,m.lvl-2),m.x+rnd(-70,70),m.y+rnd(-70,70));if(!canMove(k.x,k.y,k.cr)){k.x=m.x;k.y=m.y;}k.parent=m;k.aggro=true;k.provoked=true;k.passive=false;k.summoned=true;k.room=m.room;G.mons.push(k);}}
 bossTick(m,dt,d,isB);
 m.abT-=dt*(m.desp?1.7:m.enraged?1.35:1);
 if(isB&&m.boss!=='knut'&&!m.B.lite&&m.B.dk!=='wtower'&&!m.st&&m.farT>2.2&&d<520){const gc=['charge','leap','blink','pull','line'].filter(x=>m.B.abil.includes(x));m.farT=0;m.abT=Math.max(m.abT,1.4);const rg=(MT[m.B.base||m.type]||{}).ai==='ranged';const pick2=gc.length?gc[Math.floor(Math.random()*gc.length)]:rg?'rain':'charge';if(pick2==='leap'||pick2==='line'){m.abI=m.B.abil.indexOf(pick2);m.abT=0;}else{if(G.atkAct)G.atkAct(m,pick2);bossDo(m,pick2,d);return;}}
 if(m.abT>0||d>(m.hort?760:380)||m.st)return;const ab=m.enraged&&isB?m.B.abil.concat(bossExtra(m)):m.B.abil,a=G.bossWahl&&isB&&m.boss!=='dragon'&&m.boss!=='knut'&&!m.B.lite?G.bossWahl(m,ab,d):ab[m.abI++%ab.length],dr=m.boss==='dragon';m.abT=dr?2.6:(m.boss==='knut'||m.B.lite)?3.6:isB?3.0:3.6;if(G.sigDo&&G.sigDo(m,a))return;if(G.atkAct)G.atkAct(m,a);if(NEWAB.has(a)){bossDo(m,a,d);return;}
 if(ABN[a]&&(isB||a!=='slam'))G.floats.push({x:m.x,y:m.y-m.r-30,t:ABN[a],c:a==='inferno'||a==='fire'?'#ffb74d':'#ffe082',life:1.3});
 if(a==='inferno'){if(dr)G.toast('🔥 Ignarok holt tief Luft … such eine Lücke im Feuer!','#ff8a50',true);const safe=Math.random()*6.283,cx=P.x,cy=P.y;let n=0;for(let ring=0;ring<4;ring++){const R0=ring*78,cnt=ring?Math.round(ring*7):1;for(let i=0;i<cnt;i++){const an=i/cnt*6.283+ring*.4;let da=Math.abs(((an-safe)+Math.PI*3)%(Math.PI*2)-Math.PI);if(ring>0&&da<.55)continue;if(ring===0&&Math.random()<.5)continue;G.teles.push({x:cx+Math.cos(an)*R0,y:cy+Math.sin(an)*R0,r:46,t:1.75,max:1.75,dmg:m.dmg*1.35,lvl:m.lvl,c:'255,110,0',type:'magic',burn:1,q:n++>0});}}return;}
 if(a==='line'){const ux=(P.x-m.x)/(d||1),uy=(P.y-m.y)/(d||1);for(let i=0;i<12;i++){const dd=30+i*40;G.teles.push({x:m.x+ux*dd,y:m.y+uy*dd,r:34,t:1.2,max:1.2,dmg:m.dmg*1.3,lvl:m.lvl,c:'255,200,60',type:'phys',q:i>0});}m.st='leap';m.stT=1.1;m.lx=m.x+ux*Math.min(460,d+120);m.ly=m.y+uy*Math.min(460,d+120);if(!canMove(m.lx,m.ly,m.cr)){m.lx=P.x;m.ly=P.y;}m.sx0=m.x;m.sy0=m.y;return;}
 if(a==='quake'){for(let w=1;w<=3;w++){const R0=w*85,cnt=Math.round(R0/26);for(let i=0;i<cnt;i++){const an=i/cnt*6.283;G.teles.push({x:m.x+Math.cos(an)*R0,y:m.y+Math.sin(an)*R0,r:26,t:.8+w*.45,max:.8+w*.45,dmg:m.dmg*1.1,lvl:m.lvl,c:'200,160,90',type:'phys',q:i>0});}}return;}
 if(a==='leap'){const L2=isB&&m.boss!=='knut'?.6:0,tx=P.x+(m.pvx||0)*L2,ty=P.y+(m.pvy||0)*L2;m.st='leap';m.stT=1.1;m.lx=canMove(tx,ty,m.cr)?tx:P.x;m.ly=canMove(tx,ty,m.cr)?ty:P.y;m.sx0=m.x;m.sy0=m.y;G.teles.push({x:m.lx,y:m.ly,r:Math.max(60,m.r*2.2),t:1.1,max:1.1,dmg:m.dmg*1.5,lvl:m.lvl,c:'255,90,40',type:'phys'});return;}
 if(a==='combo'){const ux=(P.x-m.x)/(d||1),uy=(P.y-m.y)/(d||1);for(let i=0;i<3;i++){const dd=Math.min(d,40+i*38);G.teles.push({x:m.x+ux*dd,y:m.y+uy*dd,r:48+i*6,t:.75+i*.38,max:.75+i*.38,dmg:m.dmg*.9,lvl:m.lvl,c:'255,60,60',type:'phys'});}return;}
 if(a==='sweep'){G.teles.push({x:m.x,y:m.y,r:Math.max(110,m.r*3.6),t:1.25,max:1.25,dmg:m.dmg*1.2,lvl:m.lvl,c:'255,160,40',type:'phys',ring:1});return;}
 const LD=isB&&m.boss!=='knut'&&!m.B.lite?.5:0;
 if(a==='slam')G.teles.push({x:P.x+(m.pvx||0)*LD,y:P.y+(m.pvy||0)*LD,r:dr?82:64,t:1.05,max:1.05,dmg:m.dmg*1.4,lvl:m.lvl,c:dr?'255,130,0':'255,50,50',type:'phys'});
 else if(a==='fire'){for(let i=0;i<3;i++){const ox=i?rnd(-95,95):0,oy=i?rnd(-95,95):0;G.teles.push({x:P.x+ox,y:P.y+oy,r:72,t:1.1+i*.18,max:1.1+i*.18,dmg:m.dmg*1.25,lvl:m.lvl,c:'255,130,0',type:'magic',burn:1});}}
 else if(a==='volley'){const n=dr?14:10,col=dr||m.heads?'#ff7a1a':(m.B.poison?'#9cff3b':(m.t.chill?'#9fe3ff':'#c77dff'));for(let i=0;i<n;i++){const an=i/n*6.283+m.anim;shoot(m,Math.cos(an),Math.sin(an),{c:col,spd:dr?230:190,kind:'orb',mul:.7,poison:m.B.poison,burn:dr||m.heads?1:0,chill:m.t.chill});}}
 else if(a==='summon'){const kids=G.mons.filter(k=>k.parent===m&&!k.dead).length;if(kids<4)for(let i=0;i<2;i++){const k=mkMonster(m.B.minion||MTHEME[m.B.base]||m.type,Math.max(1,m.lvl-2),m.x+rnd(-50,50),m.y+rnd(-50,50));if(!canMove(k.x,k.y,k.cr)){k.x=m.x;k.y=m.y;}k.parent=m;k.aggro=true;k.provoked=true;k.passive=false;k.summoned=true;k.room=m.room;G.mons.push(k);}}}
Object.assign(G,{attack,dodge});
// ===================== Spawns =====================
// Spawns nur im Umkreis des Spielers; weniger Monster; Energiesparmodus außerhalb der Sichtweite
G.simR=()=>{const rd=G.settings.rd;const v=rd&&rd!=='auto'&&rd!=='0'?+rd:40;return TILE*Math.max(16,Math.min(40,v*.8));};
const inStart=()=>{if(G.room)return false;const b=biome(Math.floor(P.x/TILE),Math.floor(P.y/TILE));return SAH?b==='dune':b==='meadow';};G.inStart=inStart;
function spawnTick(dt){spawnT-=dt;if(spawnT>0)return;const IS=inStart();spawnT=IS?1.2:1.8;
 G.mons=G.mons.filter(m=>!m.dead&&(m.room&&G.room&&G.room.long&&m.room===G.room.id||m.boss==='dragon'||m.boss&&Math.hypot(m.x-P.x,m.y-P.y)<TILE*40||Math.hypot(m.x-P.x,m.y-P.y)<TILE*34));if(G.room)return;
 if(G.mons.filter(m=>!m.boss&&!m.passive).length>=(G.dayInfo().night?8:6)*(IS?1.5:1))return;
 const ptx=P.x/TILE,pty=P.y/TILE;
 for(let i=0;i<10;i++){const a=Math.random()*6.283,d=rnd(13,26);const tx=Math.floor(ptx+Math.cos(a)*d),ty=Math.floor(pty+Math.sin(a)*d);
  if(G.mons.some(m=>!m.dead&&Math.hypot(m.x-(tx+.5)*TILE,m.y-(ty+.5)*TILE)<TILE*7))continue;
  if(tx<2||ty<2||tx>=WW-2||ty>=H-2||!walkTile(tx,ty)||cV(tx,ty)<RV+9||townAt(tx,ty)||TOWNS.some(t=>Math.hypot(tx-t.x,ty-t.y)<t.r+6)||Math.hypot(tx-LAIR.x,ty-LAIR.y)<15||RUNES.some(r=>r.r&&Math.hypot(tx-r.x,ty-r.y)<r.r+6)||TOWNS.some(t=>Math.hypot(tx-t.x,ty-t.y)<t.r+4)||BUILD.some(b=>b.wild&&Math.abs(tx-b.x-2)<5&&Math.abs(ty-b.y-1)<5))continue;
  const lvl=Math.max(1,zoneLevel(tx,ty)+rint(-1,1)),ol=Math.max(1,zoneLevelOld(tx,ty)+rint(-1,1));const di=G.dayInfo();let key;if(di.night&&Math.random()<.55){const NL=['zombie','zombie','skeleton','spider','bat','shadowhound','wisp','banshee'];if(ol>=8)NL.push('reaper','necro');if(ol>=10)NL.push('vampire');if(di.full)NL.push('werewolf','werewolf','werewolf');key=pick(NL);}else key=pickType(tx,ty,ol);const t=MT[key];const L=t.night?lvl:(t.rare?Math.max(t.lv[0],lvl):clamp(lvl,t.lv[0],80));const n=1+(t.pack&&Math.random()<.5?rint(1,Math.min(2,t.pack)):0);
  for(let k=0;k<n;k++){const x=(tx+.5)*TILE+(k?rnd(-30,30):0),y=(ty+.5)*TILE+(k?rnd(-30,30):0);if(k&&!canMove(x,y,10))continue;G.mons.push(mkMonster(key,L,x,y));}break;}}
function spawnBoss(){const ptx=P.x/TILE,pty=P.y/TILE,zl=zoneLevel(Math.floor(ptx),Math.floor(pty)),zo=zoneLevelOld(Math.floor(ptx),Math.floor(pty));if(zl<1)return false;const bl=BL[biome(ptx,pty)];
 if(G.dayInfo().night&&zo>=12&&Math.random()<.35){for(let i=0;i<20;i++){const a=Math.random()*6.283,d=rnd(7,11);const tx=Math.floor(ptx+Math.cos(a)*d),ty=Math.floor(pty+Math.sin(a)*d);if(!walkTile(tx,ty)||townAt(tx,ty)||cV(tx,ty)<RV+2)continue;const m=mkBoss('vampirelord',clamp(Math.min(zl+1,P.level+2),12,80),(tx+.5)*TILE,(ty+.5)*TILE);G.mons.push(m);sfx('horn');G.toast(`🦇 ${m.name} erhebt sich aus der Nacht! (Stufe ${m.lvl})`,'#ff6e6e',true);return true;}}
 const bn0=biome(ptx,pty),onl=k=>!BOSSES[k].only||BOSSES[k].only.indexOf(bn0)>=0;let c=Object.keys(BOSSES).filter(k=>!BOSSES[k].fixed&&BOSSES[k].b.indexOf(bl)>=0&&onl(k)&&zo>=BOSSES[k].lv[0]-1&&zo<=BOSSES[k].lv[1]);if(!c.length)c=Object.keys(BOSSES).filter(k=>!BOSSES[k].fixed&&BOSSES[k].b.indexOf(bl)>=0&&onl(k));if(!c.length)return false;const key=pick(c);
 for(let i=0;i<25;i++){const a=Math.random()*6.283,d=rnd(7,11);const tx=Math.floor(ptx+Math.cos(a)*d),ty=Math.floor(pty+Math.sin(a)*d);
  if(tx>=WW-2||!walkTile(tx,ty)||cV(tx,ty)<RV+14||townAt(tx,ty)||TOWNS.some(t=>Math.hypot(tx-t.x,ty-t.y)<t.r+12))continue;const m=mkBoss(key,clamp(Math.min(zl+1,P.level+2),1,80),(tx+.5)*TILE,(ty+.5)*TILE);G.mons.push(m);sfx('horn');sfx('aggro',{type:'boss'});G.toast(`⚠ Ein Boss ist erschienen: ${m.name} (Stufe ${m.lvl})`,'#ff6e6e',true);return true;}return false;}
G.spawnBoss=spawnBoss;
const FIX=[{key:'knut',at:RAUB,lv:()=>qd('knut'),cond:()=>stepIs('raub')&&P.macc&&!P.mflag},
 {key:'grimmholt',at:HUNT,lv:()=>qd('grimmholt'),cond:()=>stepIs('jagd')&&P.macc&&!P.mflag&&(P.lgN||0)>=qd('jagd')},
 {key:'morwenna',at:SCHWC,lv:()=>qd('morwenna'),cond:()=>stepIs('dorn')&&P.macc&&!P.mflag&&(P.lgN||0)>=qd('dorn')},
 {key:'severin',at:LEGION,lv:()=>qd('severin'),cond:()=>stepIs('legion')&&P.macc&&!P.mflag&&(P.lgN||0)>=qd('legion')},
 {key:'valdrik',at:CITADEL,lv:()=>qd('valdrik'),cond:()=>stepIs('n4')&&P.macc&&!P.mflag&&(P.lgN||0)>=qd('garde')},
 {key:'grukk',at:CAMP,lv:()=>qd('grukk'),cond:()=>pastStep('grukk')||(stepIs('grukk')&&P.macc)},
 {key:'bonelord',at:CRYPT,lv:()=>qd('morvax'),cond:()=>pastStep('morvax')||(stepIs('morvax')&&P.macc)},
 {key:'dragon',at:LAIR,lv:()=>qd('dragon'),cond:()=>!HORT&&P.main<30&&P.main>=6&&(P.frost||P.main>6)},{key:'schnitter',at:{x:ASHVALE.x,y:ASHVALE.y-4},lv:()=>qd('schnitter'),cond:()=>P.main<30&&(P.main>5||(P.main===5&&P.macc))},{key:'eldtree',at:HERALDPOS().eldtree,lv:()=>qd('eldtree'),cond:()=>P.main<30&&(P.main>5||(P.main===5&&P.macc))},{key:'sandking',at:HERALDPOS().sandking,lv:()=>qd('sandking'),cond:()=>P.main<30&&(P.main>5||(P.main===5&&P.macc))}];
// v20: Dornenwachen von Schwarzwall – nur die Wachen greifen an, die Bürger nicht
const RPOST=SEEO?[[0,-48],[0,-20],[-6,4],[7,5],[1,15],[-108,1],[112,39],[1,38]]:[[-2,-14],[2,-8],[-6,-2],[6,0],[14,-1],[-3,9],[8,-5],[10,6]];G._realmDead=G._realmDead||{};
function realmTick(dt){G._rmT=(G._rmT||0)-dt;if(G._rmT>0||G.room)return;G._rmT=2;const t=TOWNS.find(q=>q.id==='schwarz');const near=Math.hypot(P.x/TILE-t.x,P.y/TILE-t.y)<t.r+30;
 if(!townHostile(t)||!near){for(const m of G.mons)if(m.realm&&!m.aggro)m.dead=true;return;}
 const lvl=Math.max(zoneLevel(t.x,t.y)+4,qd('lvDo')-2);RPOST.forEach(([dx,dy],i)=>{if(G.mons.some(m=>m.realm===i+1&&!m.dead))return;if((G._realmDead[i]||0)>G.time)return;const x=(t.x+dx+.5)*TILE,y=(t.y+dy+.5)*TILE;if(Math.hypot(P.x-x,P.y-y)<TILE*9)return;
  const m=mkMonster(i%3===2?'legarch':i===0?'blackknight':'legion',lvl,x,y);m.realm=i+1;m.passive=false;m.home={x,y};m.name='Dornenwache';G.mons.push(m);});}
G.realmKilled=m=>{if(m.realm)G._realmDead[m.realm-1]=G.time+150;};
function fixedTick(dt){campTick(dt);killAssist(dt);realmTick(dt);G.mistTick&&G.mistTick(dt);G.weekTick&&G.weekTick();for(const f of FIX){G.fixT[f.key]-=dt;if(G.fixT[f.key]>0||!f.cond())continue;if(G.mons.some(m=>m.boss===f.key&&!m.dead))continue;const px=(f.at.x+.5)*TILE,py=(f.at.y+.5)*TILE;if(Math.hypot(P.x-px,P.y-py)>TILE*40)continue;
 const m=mkBoss(f.key,f.lv(),px,f.key==='dragon'?py-TILE*1:py+TILE*1.5);G.mons.push(m);if(BOSSES[f.key].herald)G.toast(`☠ ${m.name} erwartet dich! (Stufe ${m.lvl})`,'#ff8a65',true);if(f.key==='dragon')sfx('aggro',{type:'dragon'});else{for(let i=0;i<3;i++){const FM={kadir:['bandit','bandit','archer'],grukk:['goblin','goblin','shaman'],eldtree:['pilzling','treant','thornvine'],sandking:['mummy','scorpion'],knut:['bandit','bandit','archer'],severin:['legion','legarch','blackknight'],grimmholt:['legion','legarch'],morwenna:['legion','blackknight','legarch'],valdrik:['nebelgarde','runenwirker','nebelgarde']};const k=mkMonster(pick(FM[f.key]||['skeleton','skarcher']),Math.max(1,m.lvl-2),m.x+rnd(-90,90),m.y+rnd(-90,90));if(canMove(k.x,k.y,k.cr))G.mons.push(k);}}}}

// ===================== Quests & Story =====================
const npcBei=new Map(),npcById=id=>{let n=npcBei.get(id);if(n&&n.id===id)return n;n=NPCS.find(n=>n.id===id);if(n)npcBei.set(id,n);return n;};G.npcById=npcById;const npcPt=n=>n?(n.loc&&G.room!==n.loc&&n.loc.ent?{x:n.loc.ent.x,y:n.loc.ent.y-10}:{x:n.x,y:n.y}):null;G.npcPt=npcPt;
const CHAP=['Kapitel 1: Asche über Eichenhain · Erwachen','Kapitel 1: Asche über Eichenhain · Audienz','Kapitel 1: Asche über Eichenhain · Bewährung','','','Kapitel 8: Die drei Herolde','Kapitel 9: Ignarok · Der Drachenhort','Kapitel 9: Ignarok · Die Prinzessin','Kapitel 9: Ignarok · Heimkehr','','Epilog'];
// v45: Empfehlung statt Sperre – grün = passt, gelb = knapp, rot = sehr gefährlich
const recC=lv=>P.level>=lv?'g':P.level>=lv-3?'y':'r';G.recC=recC;
// ===== Hauptquest-Schritte (P.main 3, 4 und 9; Unterschritt P.ms) =====
// kind: fix (Boss im Freien) | dungeon (Boss im Dungeon) | kill (Gegner zählen) | camp (Lager stürmen, dann Boss) | talk (zu jemandem reisen)
const tpT=(x,y)=>({x:(x+.5)*TILE,y:(y+.5)*TILE});const roomTo=id=>{const r=ROOMS.find(q=>q.id===id);return r?{x:r.ent.x,y:r.ent.y}:null;};
const MSQ={3:[
  {id:'vorrat',cn:1,arc:'Asche über Eichenhain',stn:'Nach dem Feuer',ch:'',qitem:'Saatbeutel vom Fürsten',qic:'🌾',gate:'lvV',kind:'bring',item:'wheat',n:5,turnin:'bernd',
  low:L=>'Komm erst wieder zu Kräften.',
  give:'Bevor wir uns um das Reich kümmern: Unser Dorf hungert. Vor drei Tagen hat Ignarok die Kornspeicher niedergebrannt, und Bäcker Bernd hat kein Mehl mehr. Geh zu Gärtnerin Linde in der Gärtnerei – sie gibt dir in meinem Namen Saat, Harke und Gießkanne. Bring Bernd fünf Bündel Weizen.',
  acc:'Ich kümmere mich um Weizen',goal:()=>`Baue Weizen an und bring Bäcker Bernd 5 Weizen (${countItem('wheat')}/5) – Saat & Werkzeug bei Gärtnerin Linde`,to:()=>{const n=npcById(P.q.lindeKit?'bernd':'linde');return npcPt(n);},
  wait:'Gärtnerin Linde in der Gärtnerei hilft dir mit Saat und Werkzeug. Bernd wartet in der Bäckerei.',ret:'Bring Bäcker Bernd 5 Weizen',
  done:'Fünf Bündel! Den Göttern sei Dank – heute riecht Eichenhain wieder nach Brot. Komm mit Zutaten von deinen Feldern zu mir: Ich backe dir Gerichte, die dich stärker, schneller oder zäher machen. Und Ritter – Fürst Aldric hat nach dir gefragt.',
  btn:'Weizen übergeben',gold:30,items:()=>[mkStack('bread',4)],lore:'Der Spieler hat Bäcker Bernd nach dem Drachenangriff mit Weizen versorgt.',after:()=>{P.q.bread='done';}},
  {id:'gilde',cn:1,arc:'Asche über Eichenhain',stn:'Die Abenteurergilde',ch:'',gate:'lvV',kind:'talk',turnin:'isolde',
  low:L=>'Ruh dich aus.',
  give:'Gut, dass du da bist. Die Abenteurergilde hat endlich wieder eine Meisterin: Isolde, eine alte Söldnerin. Melde dich bei ihr – sie hat ein Kopfgeld, das uns alle betrifft.',
  acc:'Ich gehe zur Gilde',goal:()=>'Melde dich bei Gildenmeisterin Isolde in der Abenteurergilde',to:()=>{const n=npcById('isolde');return npcPt(n);},
  wait:'Die Abenteurergilde liegt im Westen des Dorfes.',ret:'Sprich mit Gildenmeisterin Isolde',
  done:'Du bist also der Ritter, über den alle reden. Ich trage dich ein. Hier ist dein erster Aushang: Heute Nacht sind Räuber in die Burg eingestiegen und haben die Karte des Reiches gestohlen. Kopfgeld auf ihren Hauptmann Knut! Und merk dir: Bei der Gilde gibt es alle drei Tage neue Aufträge – und ich kaufe dir Jagdbeute ab.',
  btn:'Eingetragen!',gold:20,items:()=>[mkStack('potion',1)],lore:'Der Spieler ist der Abenteurergilde von Eichenhain beigetreten.'},
  {id:'raub',cn:1,arc:'Asche über Eichenhain',stn:'Die gestohlene Karte',ch:'',qitem:'Die Karte des Reiches (verschmiert)',qic:'🗺️',gate:'lvR',kind:'fix',boss:'knut',giver:'isolde',where:'Gildenmeisterin Isolde in der Abenteurergilde',turnin:'edwin',
  low:L=>`Du bist noch zu schwach, Ritter. Werde stärker, mindestens Stufe ${qd('lvR')} – die Wiesen vor den Toren sind ein guter Ort dafür. Du bist Stufe ${L}.`,
  give:'Das Kopfgeld: Räuberhauptmann Knut hat die Karte des Reiches gestohlen – mit allen Wegen, Furten und Festungen von Eldmar! Sein Lager liegt nordöstlich, ein gutes Stück hinter den Feldern. Hol die Karte zurück. Und bring sie zuerst zu Kartograph Edwin – Räuber kritzeln gern ihre eigenen Zeichen darauf.',
  acc:'Ich hole die Karte zurück',goal:()=>'Besiege Räuberhauptmann Knut im Räuberlager (nordöstlich des Dorfes)',to:()=>tpT(RAUB.x,RAUB.y),
  wait:'Das Räuberlager liegt nordöstlich des Dorfes. Folge dem goldenen ★.',ret:'Bring die Karte zu Kartograph Edwin in der Kartenstube',
  found:'📜 Die gestohlene Karte ist zurück! Knut trug außerdem einen Brief mit schwarzem Siegel bei sich.',
  done:'*Edwin rückt seine Brille zurecht.* Verschmiert, zerknittert … und die Räuber haben ihre Zeichen daraufgekritzelt. Moment … das sind keine Kritzeleien. Das ist eine Geheimschrift! Gib mir einen Augenblick … So. Ich habe sie entziffert und die Ortsmarker der Städte gleich mit eingetragen. Bring sie dem Fürsten.',
  btn:'Karte zum Entziffern geben',gold:40,items:()=>[mkStack('potion',2)],lore:'Der Spieler hat die gestohlene Karte von Räuberhauptmann Knut zurückgeholt und Kartograph Edwin hat sie entziffert.',after:()=>{P.mapMarks=1;G.ui&&G.ui.revealTowns&&G.ui.revealTowns();}},
  {id:'karte',cn:1,arc:'Asche über Eichenhain',stn:'Die entzifferte Karte',ch:'',qitem:'Entzifferte Karte des Reiches',qic:'🗺️',gate:'lvV',kind:'talk',giver:'edwin',where:'Kartograph Edwin in der Kartenstube',turnin:'aldric',
  low:L=>'…',give:'Die Räuber haben eine Geheimschrift benutzt – und zwar eine, die ich vom Siegel der Schwarzen Legion kenne. Da steht: „Die Ware zur Hütte des Einsiedlers“. Bring dem Fürsten die Karte, schnell!',
  acc:'Ich bringe sie dem Fürsten',goal:()=>'Bring die entzifferte Karte zu Fürst Aldric',to:()=>{const n=npcById('aldric');return npcPt(n);},wait:'Fürst Aldric wartet auf der Burg.',ret:'Bring die entzifferte Karte zu Fürst Aldric',
  done:'Meine Karte – und entziffert! Gut gemacht. Aber diese Geheimschrift … ein schwarzes Siegel mit einer eisernen Krone. Das Zeichen der Schwarzen Legion aus dem Süden! „Die Ware zur Hütte des Einsiedlers“. Bruder Anselm hat sich schon nach dem alten Bertolt erkundigt. Sprich mit ihm an der Kapelle.',
  btn:'Karte übergeben',gold:20,items:()=>[],lore:'Fürst Aldric hat die entzifferte Karte erhalten.'},
  {id:'hut',cn:1,arc:'Asche über Eichenhain',stn:'Die Hütte des Einsiedlers',ch:'',qitem:'Bertolts Zeichnungen',qic:'📓',gate:'lvE',kind:'dungeon',room:'hut',giver:'anselm',turnin:'aldric',where:'Bruder Anselm an der Kapelle',base:'ghoul',add:'spider',lv:'hermit',name:'Der verfluchte Einsiedler',
  enter:'☠ Ein fauliger Gestank … Etwas Untotes haust in der Hütte!',
  low:L=>`Die Hütte des Einsiedlers liegt weit draußen in den Wiesen. Komm mit Stufe ${qd('lvE')} wieder. Du bist Stufe ${L}.`,
  give:'Ritter, auf ein Wort. Der alte Einsiedler Bertolt kam jeden siebten Tag zur Andacht, bei Regen und bei Schnee. Seit Wochen nicht mehr. Und gestern hat Bauer Jorg grünes Licht über seiner Hütte gesehen, südwestlich am Rand der Wiesen. Der Fürst weiß Bescheid und bittet dich, nachzusehen. Ich bete für euch beide.',
  acc:'Ich sehe nach',goal:()=>'Erkunde die Hütte des Einsiedlers (Wiesen, Südwesten)',to:()=>roomTo('hut'),
  wait:'Die Hütte liegt südwestlich in den Wiesen. Folge dem goldenen ★.',ret:'Bring Bertolts Zeichnungen zu Fürst Aldric',
  found:'📜 Du findest beim Einsiedler Zeichnungen von Soldaten mit schwarzen Bannern – und von Wölfen in Käfigen!',
  done:'Bertolt … verflucht und untot. Möge er Frieden finden. Diese Zeichnungen: Legionäre, die Wölfe in Käfigen halten und mit Asche füttern! Das erklärt, warum die Wölfe so rasend sind. Stallmeister Matthes klagt seit Tagen über gerissene Schafe – geh zu ihm.',
  btn:'Zeichnungen übergeben',gold:60,items:L=>[genItem('chest',Math.max(3,L),1)],lore:'Der Einsiedler Bertolt wurde verflucht aufgefunden; die Legion füttert Wölfe mit Asche.'},
  {id:'wolf',cn:1,arc:'Asche über Eichenhain',stn:'Die Wolfsmutter',ch:'',qitem:'Glühendes Aschenamulett',qic:'🦷',gate:'lvWo',kind:'dungeon',room:'wolfden',giver:'matthes',turnin:'isolde',where:'Stallmeister Matthes am Stall',base:'wolf',add:'wolf',lv:'wolfmom',name:'Graumähne, die Wolfsmutter',
  enter:'🐺 Ein tiefes Knurren hallt durch den Bau … Augen glühen wie Kohlen.',
  low:L=>`Die Wölfe im Nordwesten zerreißen jeden Anfänger. Werde mindestens Stufe ${qd('lvWo')}. Du bist Stufe ${L}.`,
  give:'Ritter! Heute Nacht haben die Wölfe wieder zwei meiner Schafe gerissen und den Zaun der Koppel niedergetrampelt. Das sind keine normalen Wölfe – ihre Augen glühen wie Kohlen. Isolde hat ein Kopfgeld auf ihre Mutter ausgesetzt, Graumähne. Ihr Bau liegt im Nordwesten. Bitte, sonst habe ich bald keine Herde mehr.',
  acc:'Ich gehe zum Wolfsbau',goal:()=>'Erlöse Graumähne im Wolfsbau (Wiesen, Nordwesten)',to:()=>roomTo('wolfden'),
  wait:'Der Wolfsbau liegt nordwestlich in den Wiesen. Folge dem goldenen ★.',ret:'Bring das Aschenamulett zu Gildenmeisterin Isolde',
  found:'🐺 Graumähne ist erlöst. An ihrem Hals hing ein glühendes Aschenamulett mit dem Zeichen eines Brandstifters.',
  done:'Graumähne ist erlöst? Dann zahlt die Gilde gern. Zeig mal das Amulett … Dieses Zeichen kenne ich: Es wurde in den Ruinen von Aschental an die Wände geschmiert. Ich schicke dem Fürsten einen Boten. Und Matthes wird froh sein, dass seine Schafe wieder sicher sind. Geh zu Fürst Aldric – mir scheint, das Land brennt an mehr als einer Ecke.',
  btn:'Amulett übergeben',gold:80,items:L=>[genItem('helm',Math.max(4,L),1)],lore:'Graumähne, die Wolfsmutter, wurde mit einem Aschenamulett der Legion wahnsinnig gemacht.'},
  {id:'gift',cn:2,arc:'Gift im Nebelmoor',stn:'Das Moorgift',ch:'',qitem:'Bündel Heilkraut',qic:'🌿',gate:'lvGi',kind:'bring',item:'herb',n:3,turnin:'mara',
  low:L=>`Das Moor ist tödlich. Komm mit Stufe ${qd('lvW')} wieder. Du bist Stufe ${L}.`,
  give:'Isoldes Bote hat mir vom Aschenamulett berichtet. Doch es gibt Dringenderes: Aus Moorbruck, dem Dorf im Nebelmoor westlich von hier, kam ein Hilferuf. Ihre Brunnen sind vergiftet, die Menschen werden krank. Heilerin Mara kann ein Gegengift brauen – aber ihr fehlt Heilkraut. Gärtnerin Linde verkauft die Samen; sie wachsen nahe am Wasser. Bring Mara drei Heilkraut.',
  acc:'Ich besorge Heilkraut',goal:()=>`Bring Heilerin Mara 3 Heilkraut (${countItem('herb')}/3) – Samen bei Gärtnerin Linde`,to:()=>{const n=npcById('mara');return npcPt(n);},
  wait:'Heilkrautsamen gibt es bei Gärtnerin Linde. Sie wachsen nur nahe am Wasser.',ret:'Bring Heilerin Mara 3 Heilkraut',
  done:'Genau richtig! *Sie zerstößt das Kraut und murmelt etwas.* Hier – drei Fläschchen für dich. Und diese große Flasche ist für Moorbruck. Bring sie Vogt Aldwin, so schnell du kannst.',
  btn:'Kraut übergeben',gold:40,items:()=>[mkStack('potion2',2)],lore:'Heilerin Mara hat dem Spieler Gegengift gebraut.'},
 {id:'moorweg',cn:2,arc:'Gift im Nebelmoor',stn:'Gegengift für Moorbruck',ch:'',qitem:'Gegengift für Moorbruck',qic:'⚗️',gate:'lvMw',kind:'talk',giver:'mara',where:'Heilerin Mara in Eichenhain',turnin:'aldwin',
  low:L=>'',give:'Moorbruck liegt im Nebelmoor, im Westen. Folge der Straße aus dem Westtor – und aktiviere unterwegs die Wegschreine, dann kommst du schneller wieder heim. Vogt Aldwin regiert dort. Gib ihm das Gegengift.',
  acc:'Ich bringe es nach Moorbruck',goal:()=>'Bring das Gegengift nach Moorbruck (Nebelmoor, Westen) zu Vogt Aldwin',to:()=>npcPt(npcById('aldwin')),
  wait:'Moorbruck liegt im Nebelmoor im Westen.',ret:'Bring das Gegengift zu Vogt Aldwin in Moorbruck',
  done:'Gegengift aus Eichenhain? Den Göttern sei Dank – die Kinder können wieder Wasser trinken! Ich bin Aldwin, Vogt von Moorbruck. Fischer, Torfstecher und Flößer leben hier – einfache Leute, aber treu. Und wir brauchen dich noch: Das Moor ist voller Toter, die nicht ruhen.',
  btn:'Gegengift übergeben',gold:60,items:()=>[mkStack('potion',2)],lore:'Der Spieler hat Moorbruck ein Gegengift gebracht und Vogt Aldwin kennengelernt.'},
  {id:'moor',cn:2,arc:'Gift im Nebelmoor',stn:'Die Moorleichen von Moorbruck',ch:'',give:`Seit Wochen schickt die Moorhexe Grimelda ihre Moorleichen gegen uns – nachts kratzen sie an der Palisade. Erst die Brunnen, jetzt die Toten! Schick ${qd('moorkill')} von ihnen zurück ins Grab, dann zeig ich dir, wo die Hexe haust.`,gate:'lvMo',kind:'kill',giver:'aldwin',where:'Vogt Aldwin in Moorbruck (Nebelmoor, Westen)',types:['ghoul','zombie','skeleton','skarcher','ghost','banshee','wraith','wisp','reaper','necro','draugr'],cnt:'moorkill',near:()=>TP('moor',0,0),rad:110,
  low:L=>`Fürst Aldric schickt dich? Das Moor ist kein Ort für Stufe ${L}. Komm mit Stufe ${qd('lvMo')} wieder.`,
  
  acc:'Ich helfe Moorbruck',goal:()=>`Erschlage Untote rund um Moorbruck: ${P.lgN||0}/${qd('moorkill')}`,to:()=>null,
  wait:'Die Untoten streifen rund um Moorbruck durchs Moor.',ret:'Kehre zu Vogt Aldwin zurück',
  found:'💀 Genug Untote erschlagen! Kehre zu Vogt Aldwin zurück.',
  done:'Moorbruck atmet wieder auf. Danke, Ritter. Hör gut zu: Die Hexe haust im alten Wachturm am Ostrand des Nebelmoors, zwischen hier und Eichenhain. Mein Fährmann Jan hat sie dort Lichter anzünden sehen.',
  btn:'Wo ist die Hexe?',gold:200,items:L=>[genItem('boots',L,2)],lore:'Der Spieler hat Moorbruck von den Moorleichen befreit.'},
  {id:'turm',cn:2,arc:'Gift im Nebelmoor',stn:'Der Wachturm im Moor',ch:'',giver:'aldwin',turnin:'aldwin',where:'Vogt Aldwin in Moorbruck',qitem:'Grimeldas Hexenbuch',qic:'📕',gate:'lvT',kind:'dungeon',room:'wtower',base:'witch',add:'ghoul',lv:'grimelda',name:'Moorhexe Grimelda',
  enter:'🌫 Kichern hallt durch den Turm … die Moorhexe erwartet dich!',
  low:L=>`Das Nebelmoor verschlingt Unvorsichtige. Werde stärker, mindestens Stufe ${qd('lvW')}. Du bist Stufe ${L}.`,
  give:'Grimelda haust im alten Wachturm am Ostrand des Nebelmoors. Sie hat unsere Brunnen vergiftet und erschafft Moorleichen – für wen, weiß niemand. Halte sie auf, und bring mir alles, was du bei ihr findest.',
  acc:'Auf zum Wachturm',goal:()=>'Besiege Moorhexe Grimelda im alten Wachturm (Nebelmoor)',to:()=>roomTo('wtower'),
  wait:'Der alte Wachturm steht am Rand des Nebelmoors im Westen. Folge dem goldenen ★.',ret:'Bring Grimeldas Hexenbuch zu Vogt Aldwin nach Moorbruck',
  found:'📕 Grimelda ist besiegt! In ihrem Hexenbuch stecken ein Kryptaschlüssel und ein Brief an die Orks in der Schlucht.',
  done:'Grimeldas Hexenbuch … und darin ein Kryptaschlüssel und ein Brief an die Orks in der Schluchtgrotte! „Greift Eichenhain an, sobald die Legion das Zeichen gibt.“ Bei den Göttern – reite sofort heim und warne die Wache am Dorftor. Moorbruck steht in deiner Schuld. Mein Wegschrein steht dir immer offen.',
  btn:'Ich reite heim',gold:140,items:()=>[mkStack('potion2',1)],lore:'Moorhexe Grimelda ist besiegt, der Kryptaschlüssel gefunden.'},
  {id:'grotte',cn:3,arc:'Feuer und Verrat',stn:'Die Orks der Schlucht',ch:'',qitem:'Brakkas Kriegshorn',qic:'📯',gate:'lvO',kind:'dungeon',giver:'otto',turnin:'aldric',where:'Wache Otto am Dorftor',room:'grotto',base:'orc',add:'orc',lv:'brakka',name:'Orkhäuptling Brakka',
  enter:'🪓 „Menschling! Brakka zerquetscht dich!“',
  low:L=>`Orks sind keine Räuber. Werde stärker, mindestens Stufe ${qd('lvO')}. Du bist Stufe ${L}.`,
  give:'Ritter! Vogt Aldwins Bote kam vor dir an. Und ich … ich hab sie gesehen. Orks! Drei Späher, letzte Nacht, unten an der Schlucht. Die Schluchtgrotte liegt in der Steinöde im Süden, tief in der großen Schlucht. Dort sammelt Orkhäuptling Brakka seine Krieger. Schlag zu, bevor sie es tun, und bring sein Kriegshorn dem Fürsten – ohne Horn sammeln sich die Orks nicht.',
  acc:'Ich stelle mich den Orks',goal:()=>'Besiege Orkhäuptling Brakka in der Schluchtgrotte (Steinöde, Süden)',to:()=>roomTo('grotto'),
  wait:'Die Schluchtgrotte liegt in der Schlucht der Steinöde im Süden. Folge dem goldenen ★.',ret:'Bring Brakkas Kriegshorn zu Fürst Aldric',
  found:'📯 Brakka ist gefallen! In sein Kriegshorn sind Kerben geritzt – sie sehen aus wie Wege.',
  done:'Brakkas Kriegshorn … sieh dir die Kerben an: Das sind Marschwege! Sie führen alle durch die Ruinen von Aschental und weiter über die Aschenberge. Burgwache Konrad will dich sprechen. Sein Vater ist in Aschental gestorben.',
  btn:'Kriegshorn übergeben',gold:170,items:L=>[genItem('legs',L,2)],lore:'Orkhäuptling Brakka ist besiegt; in sein Kriegshorn sind die Marschwege der Legion geritzt.'},
  {id:'ash',cn:3,arc:'Feuer und Verrat',stn:'Asche über Aschental',ch:'',qitem:'Malriks Notizen',qic:'✉️',gate:'lvA',kind:'dungeon',giver:'konrad',turnin:'aldric',where:'Burgwache Konrad an der Burg',room:'cellar',base:'shaman',add:'ghoul',lv:'malrik',name:'Brandstifter Malrik',
  enter:'🔥 „Noch ein Held, der verbrennen will? Wie schön!“',
  low:L=>`Aschental ist gefährlich geworden. Komm mit Stufe ${qd('lvA')} wieder. Du bist Stufe ${L}.`,
  give:'Ich hab gehört, was du in der Schlucht getan hast. Hör zu: Mein Vater ist in Aschental gestorben, in der Nacht des Feuers. Überlebende sagen, sie hätten einen Mann mit Fackel gesehen, BEVOR der Drache kam. Er soll sich im verkohlten Keller unter den Ruinen verstecken – im Norden, an der Straße nach Glutwacht. Finde ihn und bring seine Papiere dem Fürsten.',
  acc:'Auf nach Aschental',goal:()=>'Besiege den Brandstifter im verkohlten Keller (Ruinen von Aschental)',to:()=>roomTo('cellar'),
  wait:'Die Ruinen von Aschental liegen nördlich an der Straße. Folge dem goldenen ★.',ret:'Bring Malriks Notizen zu Fürst Aldric',
  found:'📜 Brandstifter Malrik ist besiegt. Seine Notizen sprechen von Waffenlieferungen ins Räubernest.',
  done:'Malrik hat Aschental angezündet, BEVOR der Drache kam – im Auftrag der Legion! Und die Waffen dafür kamen aus dem Räubernest, der Höhle von Räuberfürst Falk östlich der Ruinen. Händlerin Greta hat gerade wieder einen Wagen verloren. Sie weiß, wo die Räuber zuschlagen.',
  btn:'Notizen übergeben',gold:90,items:L=>[genItem('weapon',Math.max(5,L),2)],lore:'Brandstifter Malrik hat Aschental im Auftrag der Legion angezündet.'},
  {id:'nest',cn:3,arc:'Feuer und Verrat',stn:'Das Räubernest',ch:'',qitem:'Falks Sold-Brief und Beuteliste',qic:'📃',gate:'lvN',kind:'dungeon',giver:'greta',turnin:'aldric',where:'Händlerin Greta am Markt',room:'banditcave',base:'bandit',add:'archer',lv:'falk',name:'Räuberfürst Falk',
  enter:'⚔ „Wer wagt es, in mein Nest einzudringen?!“',
  low:L=>`Im Räubernest hausen Dutzende Halsabschneider. Werde stärker, mindestens Stufe ${qd('lvN')}. Du bist Stufe ${L}.`,
  give:'Schon wieder! Die Räuber haben meinen Wagen mit Schwertern für die Burg geplündert, mitten auf der Straße. Der Fürst sagt, die Spur führt ins Räubernest, eine Höhle östlich der Ruinen von Aschental. Dort sitzt Räuberfürst Falk. Bring Beweise, für wen er arbeitet – die gehören zum Fürsten. Und wenn dir unterwegs Wegelagerer begegnen … ich wäre dir dankbar.',
  acc:'Auf ins Räubernest',goal:()=>'Besiege Räuberfürst Falk im Räubernest',to:()=>roomTo('banditcave'),
  wait:'Das Räubernest liegt östlich von Aschental. Folge dem goldenen ★.',ret:'Bring Falks Sold-Brief und seine Beuteliste zu Fürst Aldric',
  found:'📜 Falk trug einen Sold-Brief der Schwarzen Legion bei sich!',
  done:'Ein Sold-Brief, unterschrieben von Feldherr Severin! Die Legion bezahlt Räuber, Orks UND Goblins. Und Falks Liste: zwölf Fässer Pech über den Pass der Aschenberge – Richtung Glutwacht! Schmiedin Hilda hat etwas für dich vorbereitet. Hol es dir, dann reite nach Glutwacht.',
  btn:'Brief übergeben',gold:110,items:L=>[genItem('weapon',Math.max(6,L),2,{kind:'sword'})],lore:'Räuberfürst Falk ist besiegt; Feldherr Severin der Legion bezahlt Räuber, Orks und Goblins.'},
  {id:'schmied',giver:'hilda',where:'Schmiedin Hilda in Eichenhain',cn:3,arc:'Feuer und Verrat',stn:'Hildas Meisterstück',ch:'',gate:'lvS',kind:'talk',turnin:'hilda',
  low:L=>'…',give:'Der Fürst hat mir erzählt, wohin Falks Pechfässer gehen. Ich hab die ganze Nacht an der Esse gestanden – für das, was in den Aschenbergen lauert. Komm her, ich will sehen, ob es dir passt.',
  acc:'Ich gehe zu Hilda',goal:()=>'Sprich mit Schmiedin Hilda in der Schmiede',to:()=>{const n=npcById('hilda');return npcPt(n);},wait:'Die Schmiede liegt im Norden des Dorfes.',ret:'Sprich mit Schmiedin Hilda',
  done:'Da bist du ja! Für dich, Ritter – geschmiedet aus dem Eisen der alten Kornspeicher, die der Drache zerstört hat. Möge es Eichenhain rächen. Und jetzt hör zu: Falks Pechfässer gehen über den Pass der Aschenberge. Der Außenposten Glutwacht hält den Pass. Sein Waffenmeister Brandt ist ein alter Freund von mir – er wird dir helfen. Ich gebe dir einen Brief für ihn mit.',
  btn:'Danke, Hilda',gold:0,items:L=>[genItem('weapon',L+1,2,{name:'Hildas Meisterstück'})],lore:'Schmiedin Hilda hat dem Spieler eine Waffe geschmiedet.'},
 {id:'glut1',cn:3,arc:'Feuer und Verrat',stn:'Der Außenposten Glutwacht',ch:'',qitem:'Hildas Brief an Brandt',qic:'✉️',gate:'lvGl1',kind:'talk',giver:'hilda',where:'Schmiedin Hilda in Eichenhain',turnin:'smith_glut',
  low:L=>'',give:'Glutwacht ist der letzte Außenposten vor den Aschenbergen, im Norden hinter den Ruinen von Aschental. Gib Waffenmeister Brandt meinen Brief. Er hält mit einer Handvoll Soldaten den Pass.',
  acc:'Auf nach Glutwacht',goal:()=>'Reise nach Glutwacht (Aschenberge, Norden) und gib Waffenmeister Brandt Hildas Brief',to:()=>npcPt(npcById('smith_glut')),
  wait:'Glutwacht liegt nördlich der Ruinen von Aschental, am Fuß der Aschenberge.',ret:'Gib Waffenmeister Brandt in Glutwacht Hildas Brief',
  done:'Ein Brief von Hilda! *Er lacht rau.* Die Alte hat dich also geschickt. Hör zu, Ritter: Glutwacht hält den Pass, aber nicht mehr lange. Feuerkobolde und Salamander kriechen aus den Aschenbergen, und nachts schleichen Legionsspäher mit Pechfässern an uns vorbei. Feldkoch Rurik kocht für zwanzig, aber wir sind nur noch zwölf.',
  btn:'Brief übergeben',gold:80,items:()=>[mkStack('potion2',1)],lore:'Der Spieler hat Glutwacht erreicht und Waffenmeister Brandt kennengelernt.'},
 {id:'glut2',cn:3,arc:'Feuer und Verrat',stn:'Der Pass der Aschenberge',ch:'',gate:'lvGl2',kind:'kill',giver:'smith_glut',where:'Waffenmeister Brandt in Glutwacht',types:['imp','salamander','lavaslime','wyrmling','knight'],cnt:'glutkill',near:()=>TP('glut',0,0),rad:120,
  low:L=>'',give:`Halte den Pass mit uns! Erlege ${qd('glutkill')} Kreaturen der Aschenberge rund um Glutwacht – Kobolde, Salamander, Glutschleime, was immer aus dem Fels kriecht.`,
  acc:'Ich halte den Pass',goal:()=>`Erlege Kreaturen der Aschenberge rund um Glutwacht: ${P.lgN||0}/${qd('glutkill')}`,to:()=>null,
  wait:'Die Kreaturen der Aschenberge streifen rund um Glutwacht.',ret:'Kehre zu Waffenmeister Brandt in Glutwacht zurück',
  found:'🔥 Der Pass ist frei! Kehre zu Waffenmeister Brandt zurück.',
  done:'Der Pass ist frei! Und einer der Späher hatte das hier bei sich: Befehle an Goblinhäuptling Grukk im Finsterwald. Die Legion will Waldheim niederbrennen, damit niemand ihren Weg nach Süden kreuzt. Försterin Liv in Waldheim, am Rand des Waldes im Osten, braucht jede Hilfe. Reite hin – Glutwacht hält, dank dir.',
  btn:'Ich reite nach Waldheim',gold:240,items:L=>[genItem('helm',L,2)],lore:'Der Spieler hat den Pass bei Glutwacht freigekämpft.'}],
 4:[
  {id:'forst',giver:'liv',where:'Försterin Liv in Waldheim (Finsterwald, Osten)',cn:4,arc:'Krieg im Finsterwald',stn:'Holz für Waldheim',ch:'',qitem:'Bündel für die Palisade',qic:'🪵',gate:'lvWa',kind:'bring',item:'holz',n:10,turnin:'liv',
  low:L=>`Der Finsterwald ist gefährlich. Komm mit Stufe ${qd('lvWa')} wieder. Du bist Stufe ${L}.`,
  give:'Du kommst aus Glutwacht? Brandt hat mir einen Raben geschickt. Grukks Goblins haben unsere Palisade niedergebrannt, und ich habe niemanden mehr, der Holz schlägt. Hier, nimm diese Axt. Schlag zehn Holz und bring es mir.',
  acc:'Ich helfe Waldheim',goal:()=>`Schlag Holz und bring Försterin Liv 10 Holz (${countItem('holz')}/10) – die Axt gibt dir Liv`,to:()=>{const n=npcById('liv');return npcPt(n);},
  wait:'Waldheim liegt im Finsterwald im Osten.',ret:'Bring Försterin Liv 10 Holz',
  done:'Zehn Stämme! Damit flicken wir die Palisade noch heute. Behalte die Axt – Holz kauf ich dir immer ab, und Setzlinge gibt es bei mir auch. Aber die Goblins kommen wieder …',
  btn:'Holz übergeben',gold:80,items:()=>[mkStack('potion',2)],lore:'Der Spieler hat Waldheim mit Holz für die Palisade geholfen.'},
  {id:'wald',cn:4,arc:'Krieg im Finsterwald',stn:'Krieg im Finsterwald',ch:'',gate:'lvWa2',kind:'kill',giver:'liv',where:'Försterin Liv in Waldheim (Finsterwald, Osten)',types:['goblin','shaman'],cnt:'gobkill',near:()=>TP('wald',0,0),rad:140,
  low:L=>`Du willst im Finsterwald kämpfen? Mit Stufe ${L}? Komm mit Stufe ${qd('lvWa')} wieder.`,
  give:`Grukks Goblins brennen meinen Wald nieder! Erlege ${qd('gobkill')} Goblins rund um Waldheim, dann zeig ich dir den Weg zu ihrem Häuptling.`,
  acc:'Ich jage die Goblins',goal:()=>`Erlege Goblins rund um Waldheim: ${P.lgN||0}/${qd('gobkill')}`,to:()=>null,
  wait:'Die Goblins streifen durch den Finsterwald rund um Waldheim.',ret:'Kehre zu Försterin Liv zurück',
  found:'👺 Die Goblins fliehen! Kehre zu Försterin Liv zurück.',
  done:'Gute Jagd! Grukks Lager liegt nördlich von hier, tief im Wald. Er hat die Karte, die Aldrics Späher bei sich trug – den einzigen Weg zum Drachenhort.',
  btn:'Zeig mir den Weg',gold:220,items:L=>[genItem('weapon',L,2,{kind:'longbow'})],lore:'Der Spieler hat Waldheim gegen Grukks Goblins verteidigt.'},
  {id:'grukk',cn:4,arc:'Krieg im Finsterwald',stn:'Grukks Lager',ch:'',qitem:'Karte des Spähers',qic:'🦴',gate:'lvG',kind:'fix',boss:'grukk',giver:'liv',where:'Försterin Liv in Waldheim',turnin:'liv',
  low:L=>`Grukk ist kein gewöhnlicher Gegner. Werde stärker, mindestens Stufe ${qd('lvG')}. Du bist Stufe ${L}.`,
  give:'Grukks Lager liegt nördlich von Waldheim, tief im Finsterwald. Er hat die Karte, die Fürst Aldrics Späher bei sich trug. Hol sie dir!',
  acc:'Ich hole die Karte',goal:()=>'Besiege Goblinhäuptling Grukk im Goblinlager (südlich von Waldheim)',to:()=>tpT(CAMP.x,CAMP.y),
  wait:'Grukks Lager liegt nördlich von Waldheim. Folge dem goldenen ★.',ret:'Bring die Karte des Spähers zu Försterin Liv',
  found:'📜 Du hast die Karte des Spähers gefunden! Bring sie zu Försterin Liv.',
  done:'Die Karte des Spähers! Sie zeigt den Weg zum Drachenhort – aber der ist durch ein Aschensiegel versperrt. Behalte sie gut, Fürst Aldric wird sie brauchen. Und noch etwas: In Grukks Lager standen leere Käfige voller rotbrauner Haare. Die Legion jagt das Fellvolk von Rotfellhain, südlich von hier. Bring ihnen meine Warnung – und meinen Gruß.',
  btn:'Karte übergeben',gold:260,items:L=>[genItem('amulet',L+1,2)],lore:'Grukk ist besiegt und die Karte des Spähers gefunden.'},
  {id:'fell',cn:5,arc:'Das Fellvolk und die Dünen',stn:'Das Fellvolk',ch:'',giver:'liv',where:'Försterin Liv in Waldheim',gate:'lvF1',kind:'talk',turnin:'sirka',
  low:L=>`Ruh dich aus, Ritter. Mit Stufe ${qd('lvF1')} habe ich einen heiklen Auftrag für dich. Du bist Stufe ${L}.`,
  give:'Das Fellvolk – Menschen mit den Ohren und Schweifen von Fuchs, Katze, Hund und Wolf. Sie leben verborgen in Rotfellhain, tief im Finsterwald, weit im Osten, und meiden Fremde. Nimm diesen Brief von mir und Fürst Aldric mit – wir bieten ihnen ein Bündnis an.',
  acc:'Ich suche das Fellvolk',goal:()=>'Reise nach Rotfellhain (südlich des Finsterwalds) und sprich mit Häuptlingin Sirka',to:()=>{const n=npcById('sirka');return npcPt(n);},
  wait:'Rotfellhain liegt südlich des Finsterwalds, zwischen Wald und Dünen.',ret:'Sprich mit Häuptlingin Sirka in Rotfellhain',qitem:'Bündnisbrief des Fürsten',qic:'📜',
  done:'Ein Mensch, der nicht mit Ketten kommt? Das ist selten. *Sie liest den Brief und schnuppert daran.* Ich bin Sirka Rotfell, Häuptlingin des Fellvolks. Unsere Nasen riechen den Aschenfluch, deshalb meiden wir eure Städte. Doch die Schwarze Legion fängt unsere Jungen und verkauft sie als Spürhunde. Hilf uns – dann steht Rotfellhain an Eichenhains Seite.',
  btn:'Ich helfe euch',gold:350,items:()=>[mkStack('potion2',2)],lore:'Der Spieler hat das Fellvolk in Rotfellhain gefunden und ein Bündnis angeboten.'},
  {id:'jagd',cn:5,arc:'Das Fellvolk und die Dünen',stn:'Die Häscher',ch:'',gate:'lvF2',kind:'camp',giver:'sirka',where:'Häuptlingin Sirka in Rotfellhain',at:()=>HUNT,types:['legion','legarch','legarch','blackknight'],cnt:'jagd',lv:'grimmholt',boss:'grimmholt',
  low:L=>`Die Häscher sind gut bewaffnet. Komm mit Stufe ${qd('lvF2')} wieder. Du bist Stufe ${L}.`,
  give:'Südöstlich von hier, am Rand der Dünen, liegt das Häscherlager der Legion. Ihr Anführer heißt Grimmholt – er hält drei unserer Jungen in Käfigen. Zerschlag seine Wachen, dann wird er sich zeigen. Bring mir den Schlüssel zu den Käfigen.',
  acc:'Ich befreie die Jungen',goal:()=>(P.lgN||0)<qd('jagd')?`Stürme das Häscherlager: Häscher ${P.lgN||0}/${qd('jagd')}`:'Besiege Häschermeister Grimmholt im Häscherlager',to:()=>tpT(HUNT.x,HUNT.y),
  wait:'Das Häscherlager liegt südöstlich von Rotfellhain. Folge dem goldenen ★.',ret:'Bring den Käfigschlüssel zu Häuptlingin Sirka',qitem:'Käfigschlüssel der Häscher',qic:'🗝️',
  found:'🗝 Grimmholt ist gefallen! Du nimmst ihm den Käfigschlüssel ab – und einen Brief mit einem Dornensiegel.',
  done:'Die Jungen sind frei! Das Fellvolk vergisst das nie. Und dieser Brief … das Dornensiegel gehört Königin Morwenna von Schwarzwall, Valdriks Schwester. Man nennt sie die Fluchweberin. Doch hier steht noch mehr: Wasser und Vorräte bekommen die Häscher aus Sandfeste, der Oasenstadt hinter den Dünen. Fürstin Samira muss erfahren, dass Verräter in ihrer Stadt sitzen!',
  btn:'Ich reise nach Sandfeste',gold:400,items:L=>[genItem('weapon',L+1,3,{kind:'dagger',name:'Rotfell-Kralle'})],lore:'Der Spieler hat Häschermeister Grimmholt besiegt und die Jungen des Fellvolks befreit.'},
 {id:'sand1',cn:5,arc:'Das Fellvolk und die Dünen',stn:'Die Oasenstadt',ch:'',qitem:'Häscherbrief mit Wüstensiegel',qic:'✉️',gate:'lvS1',kind:'talk',giver:'sirka',where:'Häuptlingin Sirka in Rotfellhain',turnin:'samira',
  low:L=>'',give:'Sandfeste liegt im Süden hinter den Sengenden Dünen, eine Oasenstadt mit weißen Mauern. Fürstin Samira herrscht dort. Bring ihr den Brief – und pass in der Wüste auf Skorpione und Schakale auf.',
  acc:'Auf nach Sandfeste',goal:()=>'Reise nach Sandfeste (Sengende Dünen, Süden) und sprich mit Fürstin Samira',to:()=>npcPt(npcById('samira')),
  wait:'Sandfeste liegt in den Sengenden Dünen im Süden.',ret:'Bring den Häscherbrief zu Fürstin Samira in Sandfeste',
  done:'*Sie bricht das Siegel und wird blass.* Das ist das Siegel meines eigenen Wasserhauses. Jemand in meiner Stadt verkauft Wasser an die Häscher der Legion. Händler Hakim hat mich gewarnt, doch ich wollte es nicht glauben. Danke, Fremder. Sandfeste steht nun an der Seite von Eichenhain.',
  btn:'Brief übergeben',gold:300,items:()=>[mkStack('potion2',2)],rep:['saharim',20],lore:'Der Spieler hat Fürstin Samira von Sandfeste vor Verrätern gewarnt.'},
 {id:'sand2',cn:5,arc:'Das Fellvolk und die Dünen',stn:'Verrat in den Dünen',ch:'',gate:'lvS2',kind:'kill',giver:'samira',where:'Fürstin Samira in Sandfeste',types:['scorpion','mummy','jackal','basilisk'],cnt:'sandkill',near:()=>TP('sand',0,0),rad:130,
  low:L=>'',give:`Die Verräter sind geflohen – zu den Mumiengräbern in den Dünen. Seitdem wimmelt es um die Stadt von Skorpionen und Toten, die nicht ruhen. Erschlage ${qd('sandkill')} Wüstenkreaturen rund um Sandfeste, damit meine Karawanen wieder ziehen können.`,
  acc:'Ich säubere die Dünen',goal:()=>`Erschlage Wüstenkreaturen rund um Sandfeste: ${P.lgN||0}/${qd('sandkill')}`,to:()=>null,
  wait:'Die Kreaturen streifen durch die Dünen rund um Sandfeste.',ret:'Kehre zu Fürstin Samira in Sandfeste zurück',
  found:'🦂 Die Dünen sind sicherer! Kehre zu Fürstin Samira zurück.',
  done:'Die Karawanen ziehen wieder! Und meine Späher fanden bei den Verrätern eine Abschrift aus der Krypta des Morvax: Der Knochenfürst hütet einen Siegelstein – den einzigen Schlüssel zum Drachenhort. Bring diese Nachricht deinem Fürsten. Möge der Wind dir den Rücken stärken.',
  btn:'Ich reite heim',gold:360,items:L=>[genItem('chest',L,3)],rep:['saharim',15],lore:'Der Spieler hat die Dünen um Sandfeste gesäubert.'},
  {id:'morvax',cn:6,arc:'Der Siegelstein',stn:'Der Siegelstein',ch:'',qitem:'Siegelstein des Morvax',qic:'💠',gate:'lvM',kind:'fix',boss:'bonelord',
  low:L=>`Morvax hat ganze Heere ins Grab gebracht. Werde stärker, mindestens Stufe ${qd('lvM')}. Du bist Stufe ${L}.`,
  give:'Die Karte des Spähers … und Samiras Bericht! Der Weg zum Hort ist durch ein Aschensiegel versperrt. Nur der Siegelstein öffnet es – und den hütet Knochenfürst Morvax in seiner Krypta, weit im Südwesten des Nebelmoors. Grimeldas Kryptaschlüssel hast du schon. Bring mir den Siegelstein!',
  acc:'Auf zur Krypta',goal:()=>'Besiege Knochenfürst Morvax in der Krypta (Nebelmoor, Südwesten)',to:()=>tpT(CRYPT.x,CRYPT.y),
  wait:'Die Krypta liegt im Südwesten des Nebelmoors. Folge dem goldenen ★.',ret:'Bring den Siegelstein zu Fürst Aldric',
  found:'💠 Der Siegelstein ist dein! Bring ihn zu Fürst Aldric.',
  done:'Der Siegelstein … er glüht wie Kohle. Doch meine Späher melden Schreckliches: Die Schwarze Legion hat in der Steinöde ein Kriegslager errichtet. Sie will Eldmar überfallen, sobald Ignarok das Land in Brand setzt!',
  btn:'Siegelstein übergeben',gold:300,items:L=>[genItem('ring',L+1,2)],lore:'Morvax ist besiegt und der Siegelstein gefunden.'},
  {id:'legion',cn:6,arc:'Der Siegelstein',stn:'Die Schwarze Legion',ch:'',qitem:'Kriegspläne der Legion',qic:'📜',gate:'lvL',kind:'camp',at:()=>LEGION,types:['legion','legion','legarch','blackknight'],cnt:'legion',lv:'severin',boss:'severin',
  low:L=>`Das Kriegslager wird von Legionären und Schwarzrittern bewacht. Werde stärker, mindestens Stufe ${qd('lvL')}. Du bist Stufe ${L}.`,
  give:'Das Kriegslager der Schwarzen Legion liegt im Süden, in der Steinöde. Dring ein, schalte die Wachen und Ritter aus und besiege Feldherr Severin. Bring mir seine Kriegspläne!',
  acc:'Ich dringe ins Lager ein',goal:()=>(P.lgN||0)<qd('legion')?`Dring ins Kriegslager der Legion ein (Steinöde): Wachen & Ritter ${P.lgN||0}/${qd('legion')}`:'Besiege Feldherr Severin im Kriegslager',to:()=>tpT(LEGION.x,LEGION.y),
  wait:'Das Kriegslager liegt im Süden in der Steinöde. Folge dem goldenen ★.',ret:'Bring Severins Kriegspläne zu Fürst Aldric',
  found:'⚔ Feldherr Severin ist besiegt! Du erbeutest die Kriegspläne der Legion.',
  done:'Diese Pläne … Die Legion wartet nur darauf, dass Ignarok Eldmar niederbrennt – dann marschiert Kaiser Valdrik ein. Und der Siegelstein hat einen Riss! Nur die Glutesse der Zwerge kann ihn neu schmieden. Zwerg Durin in Frosthafen kennt den Weg.',
  btn:'Pläne übergeben',gold:350,items:L=>[genItem('weapon',L+1,3)],lore:'Feldherr Severin der Schwarzen Legion ist besiegt, seine Kriegspläne erbeutet.'},
  {id:'zwerg',cn:6,arc:'Der Siegelstein',stn:'Die Glutesse der Zwerge',ch:'',qitem:'Neu geschmiedeter Siegelstein',qic:'💎',gate:'lvZ',kind:'dungeon',room:'dwarf',base:'greydwarf',add:'golem',lv:'grimbart',name:'Steinkönig Grimbart',giver:'durin',where:'Zwerg Durin in Frosthafen (Frostlande, Nordwesten)',
  enter:'⛏ Steinstaub rieselt … der Steinkönig erhebt sich von seinem Thron!',
  low:L=>`Ein Riss im Siegelstein? Hm. Die Binge ist voller Ungeheuer, Stufe ${L} reicht da nicht. Komm mit Stufe ${qd('lvZ')} wieder.`,
  give:'Die Glutesse meiner Ahnen liegt in der Zwergenbinge im Graukamm-Gebirge. Ein Steinkönig aus Fels und Zorn hat sie besetzt. Besiege ihn, dann schmiede ich den Siegelstein neu.',
  acc:'Ich befreie die Binge',goal:()=>'Besiege Steinkönig Grimbart in der Zwergenbinge (Graukamm-Gebirge)',to:()=>roomTo('dwarf'),
  wait:'Die Zwergenbinge liegt im Graukamm-Gebirge östlich von Frosthafen. Folge dem goldenen ★.',ret:'Kehre zu Zwerg Durin zurück',
  found:'🔥 Die Glutesse brennt wieder! Kehre zu Durin zurück.',
  done:'Bei meinem Bart … die Esse brennt! *Hämmern* … Hier, der Siegelstein ist wieder ganz. Wenn die Zeit reif ist, bricht Gunnar, der Drachenjäger, damit das Aschensiegel. Doch erst müsst ihr den Fluch schwächen: Sirka vom Fellvolk hat dir doch von Morwenna erzählt? Gegen die Fluchweberin helfen nur die Walküren. Ihr Horst Schildhorst liegt auf den Gipfeln nördlich der Binge.',
  btn:'Danke, Durin',gold:400,items:L=>[genItem('chest',L+1,3)],lore:'Durin hat den Siegelstein in der Glutesse der Zwerge neu geschmiedet.'},
  {id:'walk',cn:7,arc:'Sturm auf Schwarzwall',stn:'Der Ruf der Walküren',ch:'',gate:'lvWk',kind:'talk',giver:'durin',where:'Zwerg Durin in Frosthafen',turnin:'svanhild',
  low:L=>`Der Weg zum Schildhorst ist eisig und gefährlich. Komm mit Stufe ${qd('lvWk')} wieder.`,
  give:'Der Walkürenhorst Schildhorst liegt auf den Gipfeln des Graukamms, nördlich der Zwergenbinge. Nimm Morwennas Brief mit. Wenn jemand weiß, wie man die Fluchweberin besiegt, dann die Töchter Valhallas.',
  acc:'Auf zum Schildhorst',goal:()=>'Reise zum Schildhorst (Graukamm-Gipfel, Norden) und sprich mit Walküre Svanhild',to:()=>{const n=npcById('svanhild');return npcPt(n);},
  wait:'Schildhorst liegt hoch im Graukamm, nördlich der Zwergenbinge.',ret:'Bring Morwennas Brief zu Walküre Svanhild',qitem:'Morwennas Brief mit Dornensiegel',qic:'✉️',
  done:'Ich kenne dich, Ritter. Wir waren es, die dich zurückschickten, als du am Aschenpass fielst. *Sie liest den Brief.* Morwenna … Sie webt den Fluch, der die Tiere zornig macht und die Toten nicht ruhen lässt. Solange sie lebt, nährt sie die Aschenkrone ihres Bruders. Zwei meiner Schwestern, Brynja und Eira, werden mit dir reiten und an deiner Seite kämpfen. Die Bürger von Schwarzwall aber sind Gefangene, keine Feinde. Verschone sie.',
  btn:'Ich gehe nach Schwarzwall',gold:400,items:L=>[genItem('amulet',L+1,3,{name:'Feder der Walküren'})],lore:'Die Walküren unterstützen den Spieler gegen Königin Morwenna.'},
  {id:'dorn',cn:7,arc:'Sturm auf Schwarzwall',stn:'Die Dornenfeste',ch:'',ally:['brynja','eira'],gate:'lvDo',kind:'camp',giver:'svanhild',where:'Walküre Svanhild auf dem Schildhorst',turnin:'aldric',at:()=>SCHWC,types:['legion','legion','legarch','blackknight'],cnt:'dorn',lv:'morwenna',boss:'morwenna',
  low:L=>`Morwennas Dornenwachen sind Elitekrieger. Du brauchst Stufe ${qd('lvDo')}. Du bist Stufe ${L}.`,
  give:'Schwarzwall liegt im Schattenwald, ganz im Südwesten von Eldmar. Brynja und Eira reiten mit dir – sobald du dich dem Burghof näherst, kämpfen sie an deiner Seite. Brecht gemeinsam durch die Dornenwachen, bis Morwenna selbst erscheint. Nur die Wachen und die Königin sind deine Feinde.',
  acc:'Für Eldmar!',goal:()=>(P.lgN||0)<qd('dorn')?`Stürme den Burghof von Schwarzwall: Dornenwachen ${P.lgN||0}/${qd('dorn')}`:'Besiege Königin Morwenna, die Fluchweberin',to:()=>tpT(SCHWC.x,SCHWC.y),
  wait:'Schwarzwall liegt im Schattenwald, ganz im Südwesten. Folge dem goldenen ★.',ret:'Bring Morwennas Dornenreif zu Fürst Aldric',qitem:'Zerbrochener Dornenreif',qic:'🥀',
  found:'🥀 Königin Morwenna ist gefallen! Ihr Fluchgewebe zerfällt zu Asche – doch die Aschenkrone selbst hält den Fluch noch. Kehre zu Fürst Aldric zurück.',
  done:'Morwenna tot und Schwarzwall frei? Bei allen Göttern … Das Fellvolk und die Walküren an unserer Seite – so etwas gab es in Eldmar seit tausend Jahren nicht. Doch der Fluch lebt weiter, solange Valdrik die Aschenkrone trägt. Zuerst aber der Drache: Geh zu Gunnar in die Taverne. Mit Durins Siegelstein könnt ihr das Aschensiegel brechen.',
  btn:'Zu Gunnar',gold:600,items:L=>[genItem('weapon',L+1,4)],lore:'Königin Morwenna von Schwarzwall ist besiegt, Schwarzwall ist befreit.'}],
 9:[
  {id:'n1',cn:10,arc:'Die Nebellande',stn:'Die Nebellande',ch:'',qitem:'Brief der Prinzessin',qic:'✉️',gate:'lvN1',kind:'talk',turnin:'runa',
  low:L=>`Ruh dich aus, Held. Wenn du Stufe ${qd('lvN1')} erreichst, habe ich eine letzte Bitte.`,
  give:'Elara hat mir etwas erzählt, das mir das Blut gefrieren lässt: Kaiser Valdrik hat einen Pakt mit etwas Uraltem in den Nebellanden geschlossen, ganz im Osten hinter dem Finsterwald. Reise nach Nebelwacht und sprich mit Wächterin Runa.',
  acc:'Ich reise in die Nebellande',goal:()=>'Reise nach Nebelwacht (Nebellande, ganz im Osten) und sprich mit Wächterin Runa',to:()=>{const n=npcById('runa');return npcPt(n);},
  wait:'Nebelwacht liegt ganz im Osten, hinter Waldheim.',ret:'Sprich mit Wächterin Runa',
  done:'Ein Ritter aus Eichenhain? Endlich. Valdrik ist hier. Er hat die Sucher geweckt – Wesen aus dem Nebel – und baut seine Zitadelle im Süden der Nebellande. Wir halten kaum noch stand.',
  btn:'Ich helfe euch',gold:300,items:()=>[mkStack('potion2',2)],lore:'Der Spieler ist in Nebelwacht in den Nebellanden angekommen.'},
  {id:'n2',cn:10,arc:'Die Nebellande',stn:'Das Summen im Nebel',ch:'',gate:'lvN2',kind:'kill',giver:'runa',where:'Wächterin Runa in Nebelwacht',types:['sucher','sucherkrieger','zecke','gjall','runenwirker'],cnt:'sucherkill',
  low:L=>`Die Sucher zerreißen dich in Stücken. Komm mit Stufe ${qd('lvN2')} wieder.`,
  give:`Die Sucher schwärmen um Nebelwacht wie Hornissen. Erschlage ${qd('sucherkill')} Kreaturen des Nebels, damit wir Luft holen können.`,
  acc:'Ich lichte den Nebel',goal:()=>`Erschlage Kreaturen der Nebellande: ${P.lgN||0}/${qd('sucherkill')}`,to:()=>null,
  wait:'Die Sucher schwärmen überall in den Nebellanden.',ret:'Kehre zu Wächterin Runa zurück',
  found:'🦗 Der Schwarm weicht zurück! Kehre zu Wächterin Runa zurück.',
  done:'Ihr Schwarm wird von einer Königin gelenkt. Sie nistet im Wurzeltor, nördlich von hier. Solange sie lebt, kommen immer neue.',
  btn:'Dann töte ich die Königin',gold:350,items:L=>[genItem('helm',L,3)],lore:'Der Spieler hat den Sucherschwarm um Nebelwacht zurückgeschlagen.'},
  {id:'n3',cn:10,arc:'Die Nebellande',stn:'Das Wurzeltor',ch:'',qitem:'Valdriks Siegel',qic:'🔱',gate:'lvN3',kind:'dungeon',room:'mistgate',base:'sucherkrieger',add:'sucher',lv:'queen',name:'Die Sucherkönigin',giver:'runa',where:'Wächterin Runa in Nebelwacht',
  enter:'👑 Ein schrilles Kreischen – die Sucherkönigin verteidigt ihr Nest!',
  low:L=>`Die Königin ist zu stark für dich. Komm mit Stufe ${qd('lvN3')} wieder.`,
  give:'Das Wurzeltor liegt nördlich von Nebelwacht, unter den Wurzeln eines toten Weltbaums. Töte die Sucherkönigin!',
  acc:'Auf zum Wurzeltor',goal:()=>'Töte die Sucherkönigin im Wurzeltor (nördlich von Nebelwacht)',to:()=>roomTo('mistgate'),
  wait:'Das Wurzeltor liegt nördlich von Nebelwacht. Folge dem goldenen ★.',ret:'Kehre zu Wächterin Runa zurück',
  found:'👑 Die Sucherkönigin ist tot! In ihrem Nest liegt Valdriks Siegel.',
  done:'Valdriks Siegel im Nest der Königin … er hat sie gezüchtet! Jetzt ist er allein mit seiner Nebelgarde. Seine Zitadelle liegt im Süden. Beende das, Ritter – für Eldmar und für Nebelwacht.',
  btn:'Für Eldmar!',gold:400,items:L=>[genItem('weapon',L+1,4)],lore:'Die Sucherkönigin ist tot.'},
  {id:'n4',cn:10,arc:'Die Nebellande',stn:'Die Nebelzitadelle',ch:'',qitem:'Valdriks Kaiserkrone (zerbrochen)',qic:'👑',gate:'lvN4',kind:'camp',giver:'runa',where:'Wächterin Runa in Nebelwacht',turnin:'aldric',at:()=>CITADEL,types:['nebelgarde','nebelgarde','runenwirker','sucherkrieger'],cnt:'garde',lv:'valdrik',boss:'valdrik',
  low:L=>`Die Nebelgarde ist Valdriks Elite. Du brauchst Stufe ${qd('lvN4')}. Du bist Stufe ${L}.`,
  give:'Die Nebelzitadelle liegt im Süden der Nebellande. Brich durch die Nebelgarde und stelle Kaiser Valdrik. Danach kehr heim zu deinem Fürsten.',
  acc:'Zur Nebelzitadelle',goal:()=>(P.lgN||0)<qd('garde')?`Stürme die Nebelzitadelle: Nebelgarde ${P.lgN||0}/${qd('garde')}`:'Besiege Kaiser Valdrik in der Nebelzitadelle',to:()=>tpT(CITADEL.x,CITADEL.y),
  wait:'Die Nebelzitadelle liegt im Süden der Nebellande. Folge dem goldenen ★.',ret:'Kehre zu Fürst Aldric nach Eichenhain zurück',
  found:'👑 KAISER VALDRIK IST GEFALLEN! Die Nebel lichten sich. Kehre heim zu Fürst Aldric.',
  done:'Valdrik ist tot … die Legion ist führerlos, der Drache besiegt, meine Tochter zu Hause. Du hast Eldmar zweimal gerettet. Von heute an bist du kein gefallener Ritter mehr – du bist der Schild von Eldmar.',
  btn:'Es war mir eine Ehre',gold:2000,items:L=>[genItem('weapon',qd('valdrik'),5,{name:'Nebelbrecher',kind:'greatsword',boss:'valdrik',f:'melee'})],lore:'Kaiser Valdrik ist besiegt.'}]};
G.MSQ=MSQ;
// v20: Quest-Gegenstände – fest im Inventar, nicht verkaufbar, nicht wegwerfbar, werden bei der Abgabe entfernt
for(const m of [3,4,9])MSQ[m].forEach(st=>{if(st.qitem)STACK['q_'+st.id]={name:st.qitem,type:'quest',ic:st.qic||'📜',desc:'Quest-Gegenstand: '+st.ret+'.',sell:0,qitem:1};});
const qHas=st=>st&&st.qitem&&P.inv.some(x=>x&&x.id==='q_'+st.id);
function qGive(st){if(!st||!st.qitem||qHas(st))return;const it=mkStack('q_'+st.id,1);let slot=-1;for(let i=9;i<P.inv.length;i++)if(!P.inv[i]){slot=i;break;}if(slot<0)for(let i=0;i<9;i++)if(!P.inv[i]){slot=i;break;}if(slot<0){slot=35;const old=P.inv[35];if(old&&!(STACK[old.id]&&STACK[old.id].qitem))dropGround(old,P.x,P.y);}P.inv[slot]=it;G.invDirty=true;G.toast(`${st.qic||'📜'} Quest-Gegenstand: ${st.qitem}`,'#ffd54a');}
function qTake(st){for(let i=0;i<P.inv.length;i++){const x=P.inv[i];if(x&&x.id==='q_'+st.id)P.inv[i]=null;}G.invDirty=true;}
// Abgleich: nur der aktuelle Schritt darf seinen Gegenstand haben (alte/verwaiste werden entfernt)
function qSync(){const st=curStep();for(let i=0;i<P.inv.length;i++){const x=P.inv[i];if(x&&STACK[x.id]&&STACK[x.id].qitem&&!(st&&x.id==='q_'+st.id&&P.macc))P.inv[i]=null;}if(st&&st.qitem&&P.macc&&(P.mflag||st.kind==='talk'||st.kind==='bring'))qGive(st);}
G.qSync=()=>{try{qSync();}catch(e){}};
const MORDER=[];for(const m of [3,4])MSQ[m].forEach((st,i)=>MORDER.push(st.id));MORDER.push('herald','dragon','elara','home');MSQ[9].forEach(st=>MORDER.push(st.id));
const curStep=()=>MSQ[P.main]?MSQ[P.main][Math.min(P.ms||0,MSQ[P.main].length-1)]:null;
const progIdx=()=>P.main>=30?-1:P.main<3?-1:P.main===3?(P.ms||0):P.main===4?MSQ[3].length+(P.ms||0):P.main<=8?MSQ[3].length+MSQ[4].length+(P.main-5):P.main===9?MSQ[3].length+MSQ[4].length+4+(P.ms||0):999;
const stepIs=id=>{const st=curStep();return !!st&&st.id===id;};const pastStep=id=>{if(P.mdone&&P.mdone.indexOf(id)>=0)return true;if(P.main>=30){const so=G.SORD||[],si=so.indexOf(id),bm=G.SMAIN||30;return si>=0&&(P.main>bm||(P.ms||0)>si);}const i=MORDER.indexOf(id);return i>=0&&progIdx()>i;};
G.curStep=curStep;G.pastStep=pastStep;
const npcName=id=>{const n=npcById(id);return n?n.name:id;};
const stepGiver=st=>st.giver||'aldric',stepTurn=st=>st.turnin||stepGiver(st);
const stepXP=st=>Math.round(xpNeed(qd(st.gate))*.45);
G.finishStepT=st=>finishStep(st);function finishStep(st){const L=P.level;if(st.rep)G.repAdd(st.rep[0],st.rep[1]);gainXP(stepXP(st));P.gold+=Math.round((st.gold||0)*G.D().gold);(st.items?st.items(L):[]).forEach(it=>give(it));G.toast(`+${Math.round((st.gold||0)*G.D().gold)} Gold`,'#ffd54a');if(st.after)st.after();
 qTake(st);P.macc=false;P.mflag=0;P.lgN=0;do{const last=P.ms>=MSQ[P.main].length-1;if(last){P.main=P.main===4?5:P.main+1;P.ms=0;}else P.ms++;}while(P.mdone&&MSQ[P.main]&&P.mdone.indexOf(MSQ[P.main][P.ms].id)>=0);if(P.mdone&&!MSQ[P.main])delete P.mdone;
 if(P.main===10){G.ui&&G.ui.cutscene&&G.ui.cutscene('outro');}else G.toast(`📜 Weiter: ${G.chapter()}`,'#ffd54a',true);G.save();}
// v46: Füller – wer für den nächsten Schritt noch zu schwach ist, bekommt eine passende Nebenquest empfohlen
function fillHint(rv){const L=P.level;if(L>=rv-1)return '';let best=null,bd=99;for(const k in SQ){const q=SQ[k];if(sqState(k)||q.req&&!q.req())continue;if(q.lv>L+2||q.lv<L-5)continue;const d=Math.abs(q.lv-L);if(d<bd){bd=d;best=q;}}if(!best)return `\n\n(Ehrlich gesagt wirkst du noch etwas unerfahren. Sammle ruhig erst ein wenig Erfahrung in der Gegend.)`;const nn=npcById(best.npc),hx=(nn.hx||nn.x)/TILE,hy=(nn.hy||nn.y)/TILE,tw=TOWNS.find(t=>Math.hypot(t.x-hx,t.y-hy)<t.r+12);return `\n\n(Ehrlich gesagt wirkst du noch etwas unerfahren. ${nn.name}${tw?' in '+tw.name:cV(hx,hy)<RV+15?' in Eichenhain':''} sucht Hilfe: „${best.n}“ – Stufe ${best.lv}. Das wäre eine gute Übung.)`;}
G.fillHint=fillHint;
function mainDialog(n){const st=curStep();if(!st)return null;const L=P.level,B=(l,f,c)=>({l,f,c}),gv=stepGiver(st),tn=stepTurn(st),TX=v=>typeof v==='function'?v():v;if(st.dlg){const cd=st.dlg(n,B);if(cd)return cd;}
 if(!P.macc&&n.id===gv){const rv=qd(st.gate);return{t:TX(st.give)+fillHint(rv),rec:rv,b:[Object.assign(B(st.acc,()=>{P.macc=true;P.mflag=0;P.lgN=0;G.toast(`📜 ${st.ch}`,'#ffd54a',true);{const hk={hut:'anselm_s',wolf:'lukas',ash:'konrad',nest:'greta',grotte:'otto_o',moor:'jan_q',turm:'hinnerk_q',glut2:'rurik_q',wald:'rika_q',grukk:'marlene_q',jagd:'tiko_q',sand2:'amir_q',zwerg:'olaf_q',walk:'randver_q',dorn:'oswin_q'}[st.id];const hq=hk&&SQ[hk];if(hq&&!sqState(hk)){const nm=npcById(hq.npc);if(nm)setTimeout(()=>G.toast(`💬 Nebenbei: ${nm.short||nm.name} hat auch ein Anliegen – „${hq.n}“. Ein Abstecher lohnt sich.`,'#ffe0a0',true),2600);}}if(st.kind==='talk'||st.kind==='bring')qGive(st);if(st.id==='forst'&&!P.q.livAxe&&countItem('axt')<1){P.q.livAxe=1;give(mkStack('axt',1));G.toast('🪓 Liv gibt dir ihre alte Axt.','#ffe0a0');}},1),{r:rv})]};}
 if(P.macc&&n.id===tn&&st.kind==='bring'){if(countItem(st.item)>=st.n)return{t:st.done,b:[B(st.btn,()=>{removeItem(st.item,st.n);finishStep(st);},1)]};return{t:`Du hast ${countItem(st.item)}/${st.n} ${STACK[st.item].name}. ${st.wait}`,b:[]};}
 if(P.macc&&n.id===tn&&(P.mflag||st.kind==='talk'))return{t:TX(st.done),b:st.choices?st.choices.filter(c=>!c.if||c.if()).map(c=>B(c.l,()=>{c.f();if(!c.stay)finishStep(st);},1)):[B(st.btn,()=>finishStep(st),1)]};
 if(P.macc&&n.id===gv)return{t:TX(st.wait),b:[]};
 if(n.id==='aldric'){const who=P.macc?(P.mflag||st.kind==='talk'?tn:null):gv;if(who&&who!=='aldric')return{t:`Geh zu ${st.where&&who===gv?st.where:npcName(who)}. Eldmar zählt auf dich.`,b:[]};}
 return null;}
G.mainDialog=mainDialog;
function mainMark(n){const st=curStep();if(!st)return '';const gv=stepGiver(st),tn=stepTurn(st);if(!P.macc&&n.id===gv)return '!';if(P.macc&&n.id===tn&&(P.mflag||st.kind==='talk'||st.kind==='bring'&&countItem(st.item)>=st.n))return '?';return '';}
G.mainMark=mainMark;
// Schlafende Figuren lassen sich wecken, wenn die Hauptquest gerade auf sie wartet
const wartetHaupt=n=>{switch(P.main){case 0:return n.id==='mara';case 1:case 8:return n.id==='aldric';case 2:return n.id==='aldric'&&P.mN>=qd('prove');case 5:return n.id==='gunnar'&&(!P.macc||Object.keys(P.shards||{}).length>=3);case 7:return n.id==='elara';}return !!mainMark(n);};
G.weckbar=n=>!!n.lie&&!n.dead&&!(n.ko>0)&&wartetHaupt(n);
// v21: Kapitel werden fortlaufend durchnummeriert (neue Dorf-Kapitel eingeschoben)
for(const m of [3,4,9])for(const st of MSQ[m])st.ch=`Kapitel ${st.cn}: ${st.arc} · ${st.stn}`;
// Spielstände: Schritt über seine ID wiederfinden (neue Schritte verschieben keine Fortschritte)
const OLDQ={3:['raub','hut','wolf','ash','nest','turm','grotte'],4:['moor','wald','grukk','morvax','legion','zwerg','fell','jagd','walk','dorn']};
const OLD44=['vorrat','gilde','raub','karte','hut','wolf','ash','nest','gift','schmied','turm','grotte','moor','forst','wald','grukk','morvax','legion','zwerg','fell','jagd','walk','dorn'];
G.questMigrate=()=>{if((P.qv||0)<45&&(P.main===3||P.main===4)){const L0=MSQ[P.main];const oid=P.msId||((P.qv||0)<21&&OLDQ[P.main]?OLDQ[P.main][P.ms]:(L0[P.ms]&&L0[P.ms].id));const oi=OLD44.indexOf(oid);if(oi>=0){const done=new Set(OLD44.slice(0,oi));if(done.has('moor'))done.add('moorweg');const NEW=[...MSQ[3].map(s=>[3,s.id]),...MSQ[4].map(s=>[4,s.id])];const t=NEW.find(x=>!done.has(x[1]))||NEW[NEW.length-1];if(t[1]!==oid){P.macc=false;P.mflag=0;P.lgN=0;}P.main=t[0];P.ms=MSQ[t[0]].findIndex(s=>s.id===t[1]);P.msId=t[1];P.mdone=[...done].filter(id=>{const k=NEW.findIndex(x=>x[1]===id),c=NEW.findIndex(x=>x[1]===t[1]);return k>c;});if(!P.mdone.length)delete P.mdone;}P.qv=45;}
 const L=MSQ[P.main];if(!L)return;let id=P.msId;if(!id&&(P.qv||0)<21&&OLDQ[P.main])id=OLDQ[P.main][P.ms];if(id){const i=L.findIndex(st=>st.id===id);if(i>=0)P.ms=i;}P.qv=Math.max(P.qv||0,45);P.msId=L[P.ms]&&L[P.ms].id;};
G.chapter=()=>{const st=curStep();return st?st.ch:P.main>=30?'Kapitel 8: Die Drei Siegel · folgt bald':CHAP[Math.min(P.main,10)];};
// Questfortschritt bei Kills (Kill- und Lager-Schritte)
function mainKill(m){if(m.summoned)return;const had=P.mflag;mainKill0(m);const st=curStep();if(!had&&P.mflag&&st)qGive(st);}
function mainKill0(m){const st=curStep();if(!st||!P.macc||P.mflag)return;
 if(st.kind==='kill'&&st.types.indexOf(m.type)>=0&&!m.summoned){if(st.near){const c=st.near();if(Math.hypot(m.x/TILE-c.x,m.y/TILE-c.y)>(st.rad||120))return;}P.lgN=(P.lgN||0)+1;if(P.lgN>=qd(st.cnt)){P.mflag=1;G.toast(st.found,'#ffd54a',true);}else G.toast(`⚔ ${st.stn}: ${P.lgN}/${qd(st.cnt)}`,'#ffe9a8');}
 else if(st.kind==='camp'&&m.camp&&(P.lgN||0)<qd(st.cnt)){P.lgN=(P.lgN||0)+1;if(P.lgN>=qd(st.cnt))G.toast(`⚔ Die Wachen sind gefallen! ${BOSSES[st.boss].n} stellt sich dir!`,'#ffd54a',true);}
 else if((st.kind==='fix'||st.kind==='camp')&&m.boss===st.boss){P.mflag=1;G.flashT=1;G.toast(st.found,'#ffd54a',true);}
 else if(st.kind==='dungeon'&&m.qkey===st.room){P.mflag=1;G.flashT=.6;G.toast(st.found,'#ffd54a',true);}}
// v61: Fallen in Dungeons + Wegfindung der Monster durch die Kammern
const TRAPC={spike:[3.2,.6,.9],ice:[3.4,.6,.9],fire:[4,.7,1.3],gas:[5,.8,1.8],raven:[4.5,.7,1.5],rune:[4.2,.7,1.1]};G.TRAPC=TRAPC;
const TRAPN={spike:'Stachelfalle',ice:'Eisdornen',fire:'Feuerdüse',gas:'Giftgas',raven:'Rabenschwarm',rune:'Frostrune',dart:'Pfeilfalle',pendel:'Pendelbeil',bear:'Bärenfalle',rock:'Steinschlag',sand:'Treibsand',thorn:'Dornenranken',pit:'Fallgrube'};G.TRAPN=TRAPN;
G.trapState=tr=>{const c=TRAPC[tr.k];if(!c)return{s:'idle',p:0};const t=((G.time+tr.ph)%c[0]+c[0])%c[0],a=c[0]-c[2],wn=a-c[1];if(t>=a)return{s:'act',p:(t-a)/c[2],n:Math.floor((G.time+tr.ph)/c[0])};if(t>=wn)return{s:'warn',p:(t-wn)/c[1]};return{s:'idle',p:t/wn};};
function trapHit(pct,src,txt){const S=G.S;if(!S||P.dead||G.god||!S.maxhp)return;const lvl=P.level,red=S.def/(S.def+50+lvl*6);const raw=pct*S.maxhp/Math.max(.25,(1-red)*(1-(S.dr||0)));hitPlayer(raw,Object.assign({lvl,type:'phys',trap:1},src||{}));if(txt&&!P.dead)G.floats.push({x:P.x,y:P.y-48,t:txt,c:'#ffcc80',life:1});}
function trapTick(dt){dunReveal();if(G.dlTick)G.dlTick(dt);const r=G.room;if(!r||!r.traps||P.dead)return;const px=P.x/TILE,py=P.y/TILE;r._darts=r._darts||[];r._rocks=r._rocks||[];let onTrap=false;
 const on=(tr,rad)=>Math.abs(px-(tr.x+.5))<(rad||.55)&&Math.abs(py-(tr.y+.5))<(rad||.55);
 for(const tr of r.traps){tr.cd=Math.max(0,(tr.cd||0)-dt);const k=tr.k;
  if(TRAPC[k]){const st=G.trapState(tr),rad=k==='gas'?1.5:k==='raven'?1.3:.55;if(st.s==='warn'&&on(tr,rad+.6)&&!tr._w){tr._w=1;sfx(k==='fire'?'whisper':k==='gas'?'bubble':k==='raven'?'hawk':'crack');}if(st.s!=='warn')tr._w=0;
   if(st.s==='act'&&on(tr,rad)){onTrap=true;if(k==='gas'||k==='raven'){if(tr.cd<=0){tr.cd=.6;trapHit(k==='gas'?.04:.05,k==='gas'?{poison:1}:{},TRAPN[k]);if(k==='raven')G.blindT=Math.max(G.blindT||0,.8);}}
    else if(tr.hitN!==st.n){tr.hitN=st.n;if(k==='spike')trapHit(.12,{},TRAPN[k]);else if(k==='ice')trapHit(.11,{chill:1},TRAPN[k]);else if(k==='fire')trapHit(.1,{burn:1},TRAPN[k]);else if(k==='rune'){trapHit(.09,{chill:1,root:.9},TRAPN[k]);}}}}
  else if(k==='dart'){if(on(tr,.5)){onTrap=true;if(tr.cd<=0){tr.cd=2.6;tr.fire=.25;sfx('click');}}if(tr.fire>0){tr.fire-=dt;if(tr.fire<=0){r._darts.push({x:tr.sx+.5+(tr.dir>0?-.3:.3),y:tr.y+.5,dir:tr.dir,ex:tr.ex+.5,t:0});sfx('arrow');}}}
  else if(k==='pendel'){const bx=tr.x+.5+Math.sin(G.time*2.4+tr.ph)*1.3;if(Math.abs(py-(tr.y+.5))<.6&&Math.abs(px-bx)<.42&&tr.cd<=0){tr.cd=1.1;trapHit(.11,{},TRAPN[k]);}if(Math.abs(py-(tr.y+.5))<.6&&Math.abs(px-(tr.x+.5))<1.6)onTrap=true;}
  else if(k==='bear'){if(tr.snap>0){tr.snap-=dt;}else if(on(tr,.42)){onTrap=true;tr.snap=8;sfx('chains');trapHit(.1,{root:1.3},TRAPN[k]);}}
  else if(k==='rock'){const z=tr.z;if(px>=z.x0&&px<=z.x1+1&&py>=z.y0&&py<=z.y1+1&&tr.cd<=0){tr.cd=1.9;const a=Math.random()*6.283,d=Math.random()*.7;r._rocks.push({x:px+Math.cos(a)*d,y:py+Math.sin(a)*d,t:.95,max:.95});if(!tr._told){tr._told=1;G.toast('Steine lösen sich von der Decke – bleib in Bewegung!','#ffcc80');}}}
  else if(k==='sand'||k==='thorn'){if(px>=tr.x&&px<tr.x+2&&py>=tr.y&&py<tr.y+2){onTrap=true;P.slow=Math.max(P.slow||0,.35);if(tr.cd<=0){tr.cd=.8;trapHit(k==='sand'?.025:.03,k==='thorn'?{}:{},TRAPN[k]);if(k==='thorn')for(let i=0;i<4;i++)G.parts.push({x:P.x+rnd(-8,8),y:P.y,z:10,vx:rnd(-40,40),vy:rnd(-40,40),life:.4,c:'#b71c1c',k:'blood'});}}}
  else if(k==='pit'){if(tr.open>0){tr.open-=dt;}else if(tr.crum>0){tr.crum-=dt;if(tr.crum<=0){tr.open=7;if(on(tr,.6)){trapHit(.1,{},TRAPN[k]);const sf=G._dsafe;if(sf){P.x=sf.x;P.y=sf.y;}sfx('boom');}}}else if(on(tr,.4)){onTrap=true;tr.crum=.45;sfx('crack');}}}
 for(const d of r._darts){const sp=11*dt*d.dir;d.x+=sp;d.t+=dt;if(Math.abs(d.y-py)<.45&&Math.abs(d.x-px)<.4&&!d.hit){d.hit=1;trapHit(.12,{},TRAPN.dart);}if((d.dir>0&&d.x>d.ex)||(d.dir<0&&d.x<d.ex))d.hit=1;}r._darts=r._darts.filter(d=>!d.hit&&d.t<4);
 for(const q of r._rocks){q.t-=dt;if(q.t<=0&&!q.done){q.done=1;q.land=.5;sfx('boom');for(let i=0;i<8;i++)G.parts.push({x:q.x*TILE,y:q.y*TILE,z:4,vx:rnd(-90,90),vy:rnd(-90,90),life:.5,c:'#7a7068'});if(Math.hypot(px-q.x,py-q.y)<.65)trapHit(.12,{},TRAPN.rock);}if(q.done)q.land-=dt;}r._rocks=r._rocks.filter(q=>!q.done||q.land>0);
 if(!onTrap){G._dsafeT=(G._dsafeT||0)+dt;if(G._dsafeT>.3){G._dsafe={x:P.x,y:P.y};}}else G._dsafeT=0;
 if(!r._trapInfo&&r.traps.length){r._trapInfo=1;if(!P.trapTip){P.trapTip=1;G.toast('Vorsicht: Dieser Dungeon hat Fallen. Achte auf Warnzeichen am Boden – mit einer Ausweichrolle kommst du heil durch.','#ffcc80',true);}}}
G.trapTick=trapTick;
G.dunVis=(tx,ty)=>{const r=G.room;if(!r||!r.vmask)return true;const x=Math.floor(tx)-r.x0,y=Math.floor(ty)-r.y0;if(x<-1||y<-1||x>r.w||y>r.h)return true;if(x<0||y<0||x>=r.w||y>=r.h)return true;return (r.vmask[y*r.w+x]&(r.revM||1))!==0;};
function dunReveal(){const r=G.room;if(!r||!r.zid)return;const x=Math.floor(P.x/TILE)-r.x0,y=Math.floor(P.y/TILE)-r.y0;if(x<0||y<0||x>=r.w||y>=r.h)return;const z=r.zid[y*r.w+x];if(z<0)return;const b=1<<z;if(r.revM&b)return;r.revM|=b;sfx('creak');if(r.long)return;if(z===6)G.toast('Die Kammer des Wächters!','#ff8a80');else if(z===5)G.toast('Eine Schatzkammer.','#ffd54f');}G.enterRoomX=(r)=>enterRoom(r);
// Wegfindung in Mehrkammer-Dungeons (Abstandsfeld vom Spieler aus)
function dunField(r){const ptx=Math.floor(P.x/TILE)-r.x0,pty=Math.floor(P.y/TILE)-r.y0,key=ptx+','+pty;if(r._fk===key&&r._f)return r._f;const w=r.w,h=r.h,f=r._f&&r._f.length===w*h?r._f:new Int16Array(w*h);f.fill(-1);r._fk=key;r._f=f;
 if(ptx<0||pty<0||ptx>=w||pty>=h)return f;const q=new Int32Array(w*h);let qh=0,qt=0;f[pty*w+ptx]=0;q[qt++]=pty*w+ptx;
 while(qh<qt){const i=q[qh++],x=i%w,y=(i-x)/w,dd=f[i]+1;for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){const nx=x+dx,ny=y+dy;if(nx<0||ny<0||nx>=w||ny>=h)continue;const j=ny*w+nx;if(f[j]>=0)continue;if(SOLIDS[map[(r.y0+ny)*W+r.x0+nx]]||r.long&&VDS[(r.y0+ny)*W+r.x0+nx]){f[j]=-2;continue;}f[j]=dd;q[qt++]=j;}}return f;}
function dunPD(m){const r=G.room;if(!r||!r.multi)return 0;const f=dunField(r),x=Math.floor(m.x/TILE)-r.x0,y=Math.floor(m.y/TILE)-r.y0;if(x<0||y<0||x>=r.w||y>=r.h)return 1e9;const v=f[y*r.w+x];return v<0?1e9:v*TILE;}
function dunSteer(m,vx,vy){const r=G.room,f=dunField(r),w=r.w,h=r.h,x=Math.floor(m.x/TILE)-r.x0,y=Math.floor(m.y/TILE)-r.y0;if(x<0||y<0||x>=w||y>=h)return null;const v=f[y*w+x];if(v<0)return null;
 const eu=Math.hypot(P.x-m.x,P.y-m.y)/TILE;if(v<=eu+1.3)return null;const tx=P.x-m.x,ty=P.y-m.y;if(vx*tx+vy*ty<=0)return null;
 let best=v,bx=0,by=0;for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1],[1,1],[1,-1],[-1,1],[-1,-1]]){const nx=x+dx,ny=y+dy;if(nx<0||ny<0||nx>=w||ny>=h)continue;if(dx&&dy&&(f[y*w+nx]<0||f[ny*w+x]<0))continue;const fv=f[ny*w+nx];if(fv>=0&&fv<best){best=fv;bx=nx;by=ny;}}
 if(best===v)return null;const gx=(r.x0+bx+.5)*TILE-m.x,gy=(r.y0+by+.5)*TILE-m.y,gl=Math.hypot(gx,gy)||1,l=Math.hypot(vx,vy)||1;return[gx/gl*l,gy/gl*l];}
G.dunPD=dunPD;
// v60: Kill-Schritte der Hauptquest – passende Gegner tauchen in der Nähe auf, falls zu wenige da sind
const UNDEADK=['zombie','skeleton','ghoul','grabghul','moorleiche','wraith','mummy','irrlicht','wisp','irrjaeger','aaskraehe'];
function killAssist(dt){const st=curStep();if(!st||st.kind!=='kill'||!st.near||!st.types||!P.macc||P.mflag||G.room)return;const ptx=P.x/TILE,pty=P.y/TILE,c=st.near();if(Math.hypot(ptx-c.x,pty-c.y)>(st.rad||120)-6)return;
 G._kaT=(G._kaT||0)-dt;if(G._kaT>0)return;G._kaT=7;if(cV(ptx,pty)<RV+4)return;
 const near=G.mons.filter(m=>!m.dead&&st.types.indexOf(m.type)>=0&&Math.hypot(m.x-P.x,m.y-P.y)<TILE*22).length;if(near>=3)return;
 const zl=Math.max(1,zoneLevel(Math.floor(ptx),Math.floor(pty)));let L=st.types.filter(k=>MT[k]&&!MT[k].rare&&!MT[k].boss&&(!MT[k].lv||MT[k].lv[0]<=zl+3));if(!L.length)return;const U=L.filter(k=>UNDEADK.indexOf(k)>=0);if(U.length&&Math.random()<.75)L=U;
 for(let i=0;i<14;i++){const a=Math.random()*6.283,d=rnd(10,16);const tx=Math.floor(ptx+Math.cos(a)*d),ty=Math.floor(pty+Math.sin(a)*d);if(tx<2||ty<2||tx>=WW-2||ty>=H-2||!walkTile(tx,ty)||SOLIDS[tileAt(tx,ty)]||tileAt(tx,ty)===T.WATER||cV(tx,ty)<RV+6||townAt(tx,ty))continue;
  const k=pick(L),t=MT[k];const lv=t.lv?clamp(zl+rint(-1,1),t.lv[0],80):zl;const m=mkMonster(k,lv,(tx+.5)*TILE,(ty+.5)*TILE);m.home={x:m.x,y:m.y};G.mons.push(m);break;}}
G.killAssist=killAssist;
// Lager-Schritte: Soldaten nachrücken lassen
function campTick(dt){const st=curStep();if(!st||st.kind!=='camp'||!P.macc||P.mflag||G.room)return;const C=st.at(),cx=(C.x+.5)*TILE,cy=(C.y+.5)*TILE;if(Math.hypot(P.x-cx,P.y-cy)>TILE*34)return;G._lgT=(G._lgT||0)-dt;if(G._lgT>0)return;G._lgT=5;if((P.lgN||0)>=qd(st.cnt))return;
 const alive=G.mons.filter(m=>m.camp&&!m.dead).length;if(alive>=6)return;for(let n=alive;n<Math.min(6,alive+3);n++){for(let i=0;i<12;i++){const a=Math.random()*6.283,d=rnd(2,9);const tx=Math.floor(C.x+Math.cos(a)*d),ty=Math.floor(C.y+Math.sin(a)*d);if(!walkTile(tx,ty)||SOLIDS[tileAt(tx,ty)])continue;const x=(tx+.5)*TILE,y=(ty+.5)*TILE;if(Math.hypot(P.x-x,P.y-y)<TILE*6)continue;const m=mkMonster(pick(st.types),qd(st.lv)-rint(1,2),x,y);m.camp=1;m.legion=1;m.passive=false;m.home={x,y};G.mons.push(m);break;}}}
// Jagd-Schritte: Der Kompass zeigt zum nächsten passenden Gegner, sonst zu einem festen Punkt im Jagdgebiet
let jagdM=null,jagdP=null;
function jagdZiel(st){const c=st.near?st.near():TP('nebel',0,0),rad=st.near?st.rad||120:90,ziel=st.to(),dP=Math.hypot(P.x/TILE-c.x,P.y/TILE-c.y);if(ziel&&dP>rad)return ziel;
 const gut=m=>!m.dead&&!m.summoned&&!m.room&&st.types.indexOf(m.type)>=0&&Math.hypot(m.x/TILE-c.x,m.y/TILE-c.y)<=rad&&Math.hypot(m.x-P.x,m.y-P.y)<TILE*42;
 if(!G.room){if(!jagdM||!gut(jagdM)||G.mons.indexOf(jagdM)<0){jagdM=null;let bd=1e9;for(const m of G.mons){const d=Math.hypot(m.x-P.x,m.y-P.y);if(d<bd&&gut(m)){bd=d;jagdM=m;}}}if(jagdM)return{x:jagdM.x,y:jagdM.y};}
 if(!jagdP||jagdP.id!==st.id)jagdP={id:st.id,p:jagdPunkt(c,rad)};return jagdP.p||ziel;}
// Freier Platz außerhalb der Mauern, möglichst auf der Seite des Helden
function jagdPunkt(c,rad){const a0=Math.atan2(P.y/TILE-c.y,P.x/TILE-c.x),r0=Math.hypot(c.x-VCX,c.y-VCY)<10?CR+14:26;
 for(let r=r0;r<rad-8;r+=6)for(let i=0;i<24;i++){const a=a0+(i%2?1:-1)*Math.ceil(i/2)*.2618,x=Math.floor(c.x+Math.cos(a)*r),y=Math.floor(c.y+Math.sin(a)*r);if(x<8||y<8||x>=WW-8||y>=H-8||cV(x,y)<RV+8||townAt(x,y))continue;
  let n=0;for(let j=-4;j<=4;j+=2)for(let k=-4;k<=4;k+=2)if(walkTile(x+k,y+j))n++;if(n>=20&&walkTile(x,y))return{x:(x+.5)*TILE,y:(y+.5)*TILE};}return null;}
G.objective=function(){const L=P.level;const tp=(x,y)=>({x:(x+.5)*TILE,y:(y+.5)*TILE});const N=id=>npcPt(npcById(id));
 switch(P.main){
 case 0:return{t:'Sprich mit Heilerin Mara',to:N('mara')};
 case 1:return{t:'Geh zur Burg und sprich mit Fürst Aldric',to:N('aldric')};
 case 2:return P.mN>=qd('prove')?{t:'Kehre zu Fürst Aldric zurück',to:N('aldric')}:{t:`Besiege Monster vor den Mauern: ${P.mN}/${qd('prove')}`,to:null};
 case 31:return{t:'Saharims Geschichte geht bald weiter: Kapitel 8 – Die Drei Siegel',to:null};
 case 3:case 4:case 9:case 30:case 32:{const st=curStep(),gv=stepGiver(st),tn=stepTurn(st);if(!P.macc){const rv=qd(st.gate);return{t:`Sprich mit ${gv!=='aldric'&&st.where?st.where:npcName(gv)}`+(L<rv?` (empfohlen ab Stufe ${rv})`:''),to:N(gv),rec:rv};}
  if(st.kind==='talk')return{t:st.goal(),to:st.to()};if(st.kind==='bring')return countItem(st.item)>=st.n?{t:typeof st.ret==="function"?st.ret():st.ret,to:N(tn)}:{t:st.goal(),to:st.to()};return P.mflag?{t:typeof st.ret==="function"?st.ret():st.ret,to:N(tn)}:{t:st.goal(),to:st.kind==='kill'?jagdZiel(st):st.to()};}
 case 5:{if(!P.macc)return{t:'Sprich mit Drachenjäger Gunnar in der Taverne'+(L<qd('lvH')?` (empfohlen ab Stufe ${qd('lvH')})`:''),to:N('gunnar'),rec:qd('lvH')};
  const sh=P.shards||{},n=Object.keys(sh).length;if(n>=3)return{t:'Bring die drei Glutsiegel-Splitter zu Gunnar'+(L<qd('lvD')?` (empfohlen ab Stufe ${qd('lvD')})`:''),to:N('gunnar'),rec:qd('lvD')};
  const H=[['schnitter','Vael, den Schnitter, in den Ruinen von Aschental',ASHVALE.x,ASHVALE.y-4],['eldtree','Mortholz, den Baumhirten, an der Abtei im Schattenwald',HERALDPOS().eldtree.x,HERALDPOS().eldtree.y],['sandking','Khepri, den Sandkönig, am Grab in den Dünen',HERALDPOS().sandking.x,HERALDPOS().sandking.y]].filter(h=>!sh[h[0]]);
  const near=H.reduce((a,h)=>Math.hypot(h[2]*TILE-P.x,h[3]*TILE-P.y)<Math.hypot(a[2]*TILE-P.x,a[3]*TILE-P.y)?h:a);return{t:`Glutsiegel ${n}/3 – besiege ${near[1]}`,to:tp(near[2],near[3])};}
 case 6:if(!P.frost)return{t:'Hol zuerst das Frostherz vom Frostgipfel (Frostlande, ganz im Nordwesten). Ohne das Herz verbrennst du in seiner Höhle',to:tp(G.SUMMIT.x,G.SUMMIT.y)};return{t:'Erschlage Ignarok in seiner Drachenhöhle im Goldberg (Aschenberge, Nordosten)',to:tp(LAIR.x,HORT?LAIR.y+1:LAIR.y)};
 case 7:return{t:'Sprich mit Prinzessin Elara im Drachenhort',to:N('elara')};
 case 8:return{t:'Kehre zu Fürst Aldric in die Burg zurück',to:N('aldric')};
 default:return{t:'Die Geschichte ist erzählt. Erkunde Eldmar, jage Bosse und finde alle Geheimnisse!',to:null};}};
// ===== v50: Gespräche mit Antwortoptionen – passend zu Lage, Fortschritt und Beruf; der Ton verändert die Beziehung =====
const LEADN=new Set(['aldric','aldwin','liv','samira','sirka','durin','ragna','svanhild','runa','smith_glut']);
const affOf=id=>(P.aff&&P.aff[id])||0;G.affOf=affOf;
const affName=a=>a>=60?'Vertrauter Freund':a>=30?'Freundlich':a>=10?'Wohlgesinnt':a<=-35?'Feindselig':a<=-15?'Verärgert':'Neutral';G.affName=affName;
function affAdd(n,d,topic){P.aff=P.aff||{};P.affD=P.affD||{};const key=n.id+':'+topic+':'+Math.floor((P.dayT||0)/720);if(P.affD[key])return 0;P.affD[key]=1;const k=Object.keys(P.affD);if(k.length>400)for(const x of k.slice(0,200))delete P.affD[x];
 const old=affOf(n.id),nw=Math.max(-50,Math.min(100,old+d));P.aff[n.id]=nw;P.affG=P.affG||{};
 for(const th of [30,60])if(old<th&&nw>=th&&!P.affG[n.id+th]){P.affG[n.id+th]=1;const gift=th===60?mkStack('potion2',2):mkStack('potion',2);give(gift);if(th===60)P.gold+=150;G.toast(`💝 ${n.short||n.name} mag dich${th===60?' sehr':''} und schenkt dir etwas!`,'#ffc0d8',true);}
 if(old>-35&&nw<=-35)G.toast(`😠 ${n.short||n.name} ist dir jetzt feindselig gesinnt.`,'#ff8a80');return nw-old;}
G.chatOpts=n=>{const o=[],st=curStep(),ob=G.objective(),tx=Math.floor(P.x/TILE),ty=Math.floor(P.y/TILE),di=G.dayInfo(),sh=SHOPS[n.id],gd=isGuard(n),aff=affOf(n.id);
 const add=(t,tone,topic,fb)=>o.push({t,tone,topic,fb});
 if(st&&(n.id===stepGiver(st)||n.id===stepTurn(st)))add(`Wegen deines Auftrags – „${st.stn}“: Was genau muss ich wissen?`,'n','quest',()=>P.macc?(st.wait||ob.t):st.give);
 else if(ob&&ob.t)add(`Ich soll gerade: ${ob.t.replace(/\s*\(empfohlen.*\)$/,'')}. Weißt du etwas darüber?`,'n','obj',()=>`${ob.t}. ${ob.to?'Es liegt '+G.dirTo(ob.to)+' von hier.':''}`);
 for(const k in SQ){const q=SQ[k],ss=sqState(k);if(q.npc===n.id&&ss&&ss.st==='active'){add(`Ich kümmere mich um „${q.n}“.`,'f','side',()=>sqOk(q,ss)?'Wirklich? Dann zeig her!':'Danke, dass du dich darum kümmerst. Ich zähle auf dich.');break;}}
 const evs=G.eventList?G.eventList():[],pl=G.priceList?Object.keys(G.priceList()):[];
 add('Was gibt es Neues in der Gegend?','n','news',()=>evs.length?`Hast du schon gehört? ${evs[0]}.`:pl.length?`Auf dem Markt reden alle davon: ${pl[0]}.`:'Viel Gerede, wenig Wahrheit. Aber die Aschenkrone lässt niemanden kalt.');
 const rg=G.regionOf({x:P.x,y:P.y});if(rg&&!G.room)add(`Wie gefährlich ist es hier draußen?`,'n','place',()=>`In ${rg.n} streifen Biester von Stufe ${rg.r[0]} bis ${rg.r[1]} umher. Pass auf dich auf.`);
 if(LEADN.has(n.id))add('Wie steht es um euer Reich?','n','realm',()=>'Wir halten durch – noch. Jede helfende Hand zählt.');
 else if(sh)add('Wie laufen die Geschäfte?','n','trade',()=>pl.length?`Bewegte Zeiten: ${pl[0]}.`:'Mal so, mal so. Wer zahlt, bekommt Ware.');
 else if(gd)add('Gibt es Ärger in letzter Zeit?','n','guard',()=>di.night?'Nachts kriechen die Untoten aus ihren Löchern. Bleib auf den Wegen.':'Ruhig. Zu ruhig, wenn du mich fragst.');
 else if(n.child)add('Was spielst du gerade?','f','child',()=>'Ritter und Drache! Ich bin immer der Drache.');
 if(P.hp<G.S.maxhp*.4)add('Ich bin ziemlich angeschlagen …','n','hurt',()=>'Du siehst furchtbar aus. Geh zu einer Heilerin, bevor du umkippst!');
 if(di.night&&!G.room)add('Was machst du so spät noch draußen?','n','night',()=>'Schlaf ist was für Leute ohne Sorgen.');
 add(pick(['Schön, dich zu sehen! Wie geht es dir?','Du hast immer ein gutes Wort für mich. Danke dafür.','Ich wollte einfach mal Hallo sagen.']),'f','kind',()=>aff>=30?'Mir geht es gut, jetzt wo du da bist!':'Danke, das ist lieb von dir.');
 add(pick(['Hast du eigentlich nichts Besseres zu tun?','Mach schnell, ich hab nicht ewig Zeit.','Du redest ganz schön viel für jemanden, der nichts weiß.']),'r','rude',()=>pick(['Wie bitte?! So redet man nicht mit mir.','Unverschämt. Merk ich mir.','Dann geh doch, wenn es dir nicht passt.']));
 return o.slice(0,7);};
G.chatPick=(n,op)=>{const d=op.tone==='f'?3:op.tone==='r'?-7:op.topic==='quest'||op.topic==='side'?1:0;return d?affAdd(n,d,op.topic):0;};
G.chatGreet=n=>{const a=affOf(n.id);if(a<=-35)return null;if(a>=60)return pick([`Da bist du ja! Schön, dich zu sehen, mein Freund.`,`Für dich habe ich immer Zeit.`]);if(a>=30)return pick(['Ah, du bist es! Komm, setz dich.','Schön, dich wiederzusehen.']);if(a<=-15)return pick(['Was willst du?','Ach, du schon wieder.']);return null;};
G.storyContext=function(){const o=G.objective();const q=P.q;const lore=[];for(const m of [3,4,9])for(const st of MSQ[m])if(pastStep(st.id)&&st.lore)lore.push(st.lore);return `${G.chapter()}. Aktuelles Ziel des Spielers: ${o.t}. Spielerstufe ${P.level}, Schwierigkeit ${G.D().n}. `+lore.join(' ')+' '+(P.main>=6?'Gunnar hat das Aschensiegel gebrochen. ':'')+(P.main>=7?'Ignarok ist tot! ':'')+(P.main>=8?'Elara ist wieder in der Burg. ':'')+(q.bread==='done'?'Der Spieler hat Bernd mit Weizen geholfen. ':'')+(q.wolves==='done'?'Der Spieler hat Hildas Wolfsplage beendet. ':'');};
// Zeichen über dem Kopf zum Anzeigen: höchstens alle 0,3 s neu bestimmt (in Gesprächen sofort)
G.npcZeichen=n=>{const t=performance.now();if(n._mz==null||t-n._mz>300||G.paused&&G.paused()){n._mz=t;n._mk=G.npcMark(n);}return n._mk;};
G.npcMark=function(n){{const em=G.extraMark&&G.extraMark(n);if(em)return em;if(n.lie)return G.weckbar(n)?mainMark(n)||npcMark0(n):'';}{const mm=mainMark(n);if(mm==='?'||mm==='!')return mm;}const sm0=G.sqMark(n);if(sm0==='?')return '?';const r0=npcMark0(n);return r0||sm0;};
const npcMark0=function(n){const q=P.q,L=P.level;switch(n.id){
 case'mara':return P.main===0?'!':'';
 case'ragna':return !q.draugr?(L>=26?'!':'.'):(q.draugr==='active'&&q.draugrN>=qd('draugr')?'?':'');
 case'aldric':{if(P.main===1||(P.main===2&&P.mN>=qd('prove'))||P.main===8)return'?';return '';}
 case'gunnar':return P.main===5?(!P.macc?'!':(Object.keys(P.shards||{}).length>=3?'?':'')):'';
 case'elara':return P.main===7?'?':'';
 case'bernd':return !q.bread?'!':(q.bread==='active'&&countItem('wheat')>=5?'?':'');
 case'hilda':return !q.wolves?(L>=4?'!':'.'):(q.wolves==='active'&&q.wolfN>=qd('wolves')?'?':'');
 case'otto':return !q.ears?(L>=12?'!':'.'):(q.ears==='active'&&countItem('ear')>=qd('ears')?'?':'');}return '';};
const SHOPS={wirt:{n:'Schankstube „Zum Krummen Krug“',items:['beer','met','bread']},greta:{n:'Gretas Marktstand',items:['potion','mpotion','bread','seed','hseed','arrow','bolt','fackel']},
 sven:{n:'Svens Handelshaus',items:['potion','potion2','mpotion','bread','arrow','bolt','fackel']},
 brann:{n:'Feldscher Brann',items:['potion','potion2','mpotion','arrow','bolt']},
 hilda:{n:'Hildas Schmiede',items:['axt','spitzhacke','harke','kanne','arrow','bolt'],smith:1}};Object.assign(SHOPS,SHOP_ADD);G.SHOPS=SHOPS;
// ===== v21: Jeder NPC kauft und verkauft nur, was zu ihm passt =====
Object.assign(SHOPS,{bernd:{n:'Bernds Backstube',items:['bread'],buys:'bake',recipes:1},
 linde:{n:'Lindes Gärtnerei',items:['carrot','harke','kanne',...FOODC.map(c=>'s_'+c[0]),'seed','hseed',...FLOWC.map(c=>'f_'+c[0]),...TREEC.map(c=>'t_'+c[0])],buys:'garden'},
 liv:{n:'Livs Försterhütte',items:['axt',...TREEC.map(c=>'t_'+c[0]),'arrow'],buys:'wood'},
 isolde:{n:'Abenteurergilde von Eichenhain',items:['potion','potion2','mpotion','arrow','bolt','fackel'],buys:'hunt'}});
SHOPS.hilda.buys='gear';SHOPS.wirt.buys='tavern';SHOPS.brann.buys='potion';SHOPS.fiete&&(SHOPS.fiete.buys='fish');
const BUYN={gear:'nur Waffen, Rüstungen, Schmuck, Werkzeug, Erze und Barren',garden:'nur Saatgut, Pflanzen, Blumen, Feldfrüchte und Gartenwerkzeug',bake:'nur Weizen, Feldfrüchte und Backwaren',tavern:'nur Speisen und Getränke',potion:'nur Tränke und Heilkräuter',hunt:'nur Jagdbeute und Trophäen von Monstern',wood:'nur Holz, Stöcke, Harz und Setzlinge',fish:'nur Fisch und Angelkram'};G.BUYN=BUYN;
function shopAccepts(sid,it){const r=(SHOPS[sid]&&SHOPS[sid].buys)||'all';if(!it)return false;const S=it.stack?STACK[it.id]:null;if(S&&(S.qitem||S.type==='quest'))return false;if(r==='all')return true;
 if(r==='gear')return !it.stack||!!S.ore||S.type==='tool'&&S.sell>0;if(!S)return false;const id=it.id;
 if(r==='garden')return S.type==='seed'||!!S.flower||!!S.crop||id==='wheat'||id==='carrot'||id==='herb'||id==='harke'||id==='kanne';
 if(r==='bake')return id==='wheat'||id==='carrot'||id==='bread'||!!S.crop||!!S.buff;
 if(r==='tavern')return S.type==='food'&&!/potion/.test(id);
 if(r==='potion')return /potion/.test(id)||id==='herb'||id==='hseed';
 if(r==='hunt')return !!S.trophy;
 if(r==='wood')return !!S.wood||/^t_/.test(id)||id==='axt';
 if(r==='fish')return !!S.fish||S.type==='junk'||id==='rod';return false;}
G.shopAccepts=shopAccepts;
G.shopPrice=(sid,it)=>{if(!sid)return sellPrice(it);if(!shopAccepts(sid,it))return 0;const S=it.stack&&STACK[it.id];return Math.round(sellPrice(it)*(S&&S.trophy&&SHOPS[sid].buys==='hunt'?1.5:1)*(it.stack&&G.priceMul?G.priceMul(it.id,'s'):1));};
G.shopWhy=sid=>{const r=SHOPS[sid]&&SHOPS[sid].buys;return r&&BUYN[r]?`${npcName(sid)} kauft ${BUYN[r]}. Alles andere bekommst du beim Händler los.`:'Das kauft hier niemand.';};
// Bäcker-Rezepte (Zutaten → Gericht mit Stärkung); 3 Weizen → 2 Brot bleibt
G.RECIPES=[['bread',2,{wheat:3}],...DISH.map(d=>[d[0],1,d[3]])];
G.cook=i=>{const r=G.RECIPES[i];if(!r)return false;for(const k in r[2])if(countItem(k)<r[2][k]){G.toast('Dir fehlen Zutaten.','#ff8a80');return false;}for(const k in r[2])removeItem(k,r[2][k]);give(mkStack(r[0],r[1]));sfx('coin');P.cooked=(P.cooked||0)+1;return true;};

const SQ={
 berta:{npc:'berta',n:'Bertas Ehering',lv:21,fetch:'banditcave',item:'Bertas Ehering',give:'Banditen haben mir den Ehering meines Mannes gestohlen … Sie hausen im Räubernest, einer Höhle östlich der Ruinen von Aschental. Bitte bring ihn mir zurück.',done:'Mein Ring! Den Göttern sei Dank. Nimm das, es ist nicht viel … aber von Herzen.',rw:{gold:180,xp:700,it:['ring',2]}},
 durin:{npc:'durin',n:'Der Ahnenhammer',lv:49,fetch:'dwarf',item:'Durins Ahnenhammer',give:'Die Zwergenbinge im Graukamm-Gebirge, östlich von hier … Grauzwerge und Golems haben sie überrannt. Der Hammer meines Vaters liegt dort in einer Truhe. Hol ihn, und ich schmiede dir etwas Feines.',done:'Bei meinem Bart! Vaters Hammer! Hier, nimm diesen – ich hab ihn für dich neu geschärft.',rw:{gold:300,xp:2400,it:['mace',3,'Runenhammer der Binge']}},
 samira:{npc:'samira',n:'Das Skarabäus-Siegel',lv:47,fetch:'pyramid',item:'Skarabäus-Siegel',give:'Im Grab des Sandkönigs, südöstlich meiner Stadt, ruht das Skarabäus-Siegel meiner Ahnen. Seit es dort liegt, wandeln die Toten. Bring es mir, und Sandfeste wird dich ehren.',done:'Das Siegel … die Wüste atmet auf. Nimm dieses Amulett meiner Mutter.',rw:{gold:350,xp:2200,it:['amulet',3,'Amulett der Dünenfürstin']}},
 liv:{npc:'liv',n:'Brut im Finsterwald',lv:28,kill:'spider',cnt:12,give:'Die Riesenspinnen fressen sich durch meinen Wald. Erlege zwölf von ihnen. Die Spinnenhöhle liegt weit im Nordosten von Waldheim.',done:'Gute Jagd! Dieser Bogen ist aus meiner eigenen Eibe.',rw:{gold:160,xp:900,it:['longbow',2,'Livs Eibenbogen']}},
 aldwin:{npc:'aldwin',n:'Die Hexen des Moors',lv:15,kill:'witch',cnt:6,give:'Grimeldas Schwestern, die Sumpfhexen, verfluchen unsere Brunnen. Bring sechs von ihnen zur Strecke.',done:'Das Wasser ist wieder klar. Nimm diese Robe, sie hält Gift fern.',rw:{gold:200,xp:1300,it:['heiler',2]}},
 anselm:{npc:'anselm',n:'Die verschollene Chronik',lv:56,fetch:'abbey',item:'Chronik von Eldmar',give:'In der Ruine der Abtei im Schattenwald, südwestlich, ruht die Chronik von Eldmar. Darin steht, wie Ignarok einst gebannt wurde. Bring sie mir.',done:'Die Chronik! Hier steht es … Ignarok fürchtet Licht. Nimm dieses heilige Buch.',rw:{gold:200,xp:2000,it:['tome_light',3,'Psalter der Morgenröte']}},
 brann:{npc:'brann',n:'Welpenplage',lv:28,kill:'wyrmling',cnt:6,give:'Drachenwelpen nisten in den Aschenbergen. Erlege sechs, bevor sie groß werden.',done:'Sechs weniger! Hier, ein Harnisch aus Welpenschuppen.',rw:{gold:400,xp:3500,it:['ritter',3]}},
 wendla:{npc:'wendla',n:'Hexenwerk',lv:56,fetch:'witchhut',item:'Hexenkessel-Rezept',give:'Die Sumpfhexe in ihrer Kate im Süden stiehlt meine Rezepte! Hol mir mein Kesselbuch zurück.',done:'Kröte, Kraut … ja, alles da! Nimm diese Tränke.',rw:{gold:120,xp:1200,stack:['potion2',3]}},
 jorg:{npc:'jorg',n:'Rattenplage',lv:2,kill:'rat',cnt:8,give:'Riesenratten fressen mir das Korn aus der Scheune! Erschlag acht von den Biestern draußen auf den Wiesen.',done:'Endlich Ruhe in der Scheune. Hier, für deine Mühe – und ein Brot von Bernd.',rw:{gold:30,xp:220,stack:['bread',3]}},
 hedwig:{npc:'hedwig',n:'Wilde Keiler',lv:4,kill:'boar',cnt:6,give:'Ach, die Wildschweine wühlen mir den Kräutergarten um, Kindchen. Jag sechs von ihnen fort, ja?',done:'Du bist ein Schatz. Nimm diesen alten Ring, er hat meinem Mann Glück gebracht.',rw:{gold:45,xp:420,it:['ring',1,'Hedwigs Glücksring']}},
 lukas:{npc:'lukas',n:'Die gestohlene Laute',lv:8,fetch:'wolfden',item:'Lukas’ Laute',give:'Meine Laute! Ein Wolf hat sie mir auf der Wiese aus der Hand gerissen und in seinen Bau im Nordwesten geschleppt. Ohne sie kann ich keine Balladen über dich singen!',done:'Meine Laute! Hör nur: „Der Ritter, der aus Valhalla kam …“ Nimm das, als Dank.',rw:{gold:80,xp:900,it:['amulet',2,'Bardenamulett']}},
 konrad:{npc:'konrad',n:'Das Schwert meines Vaters',lv:19,fetch:'cellar',item:'Konrads Familienschwert',give:'Mein Vater fiel in Aschental, als das Dorf brannte. Sein Schwert liegt noch im verkohlten Keller. Bring es mir, bitte.',done:'Vaters Schwert … Danke. Nimm meins, ich trage jetzt seins.',rw:{gold:90,xp:1200,it:['sword',2,'Wachschwert der Burg']}},
 greta:{npc:'greta',n:'Wegelagerer',lv:20,kill:'bandit',cnt:10,give:'Banditen überfallen meine Wagen am Rand des Finsterwalds. Erledige zehn von ihnen, dann fahre ich wieder.',done:'Meine Wagen rollen wieder! Hier, ein Anteil am Gewinn.',rw:{gold:180,xp:2100,stack:['potion',5]}},
 finn:{npc:'finn',n:'Zentaurenjagd',lv:32,kill:'centaur',cnt:6,give:'Die Zentauren schießen auf meine Holzfäller. Erlege sechs, und ich baue dir einen Bogen, wie du noch keinen gesehen hast.',done:'Sechs! Hier, mein Meisterstück.',rw:{gold:300,xp:5200,it:['longbow',3,'Finns Meisterbogen']}},
 hakim:{npc:'hakim',n:'Skorpione im Brunnen',lv:40,kill:'scorpion',cnt:10,give:'Riesenskorpione nisten bei den Wasserstellen der Dünen. Zehn von ihnen, und das Wasser gehört wieder uns!',done:'Wasser für alle! Hakim zahlt gut, mein Freund.',rw:{gold:420,xp:8000,stack:['potion2',3]}},
 sven:{npc:'sven',n:'Die Bernsteinkette',lv:51,fetch:'icecave',item:'Svens Bernsteinkette',give:'Ich hab die Bernsteinkette meiner Frau in der Eishöhle verloren, ganz im Norden. Da drin ist es bitterkalt und voller Biester. Holst du sie mir?',done:'Bei Odin, du hast sie! Meine Frau wird weinen vor Glück.',rw:{gold:600,xp:12000,it:['amulet',3,'Bernsteinamulett']}},
 ylva:{npc:'ylva',n:'Das Lied der Harpyien',lv:54,kill:'harpy',cnt:8,give:'Die Harpyien im Graukamm singen ein falsches Lied, das meine Skalden verwirrt. Bring sie zum Schweigen – acht sollten reichen.',done:'Stille … und dann mein Lied. Nimm diesen Umhang aus Rabenfedern.',rw:{gold:500,xp:10500,it:['waldlaeufer',3,'Rabenfeder-Rüstung']}},
 runa:{npc:'runa',n:'Feuer im Nebel',lv:74,kill:'gjall',cnt:5,give:'Die Gjall spucken Feuer auf unsere Palisaden. Hol fünf von ihnen vom Himmel.',done:'Die Palisaden stehen. Nebelwacht dankt dir.',rw:{gold:800,xp:20000,it:['ritter',4,'Rüstung der Nebelwacht']}},
 anselm_s:{npc:'anselm',n:'Spinnen im Gebälk',lv:8,kill:'spider',cnt:5,req:()=>stepIs('hut')||pastStep('hut'),give:'Noch etwas, Ritter: Seit Bertolt fort ist, kriechen Spinnen aus seiner Hütte bis in mein Kapellendach. Wenn du ohnehin dort bist – erlege fünf von ihnen. Die Gemeinde wird es dir danken.',done:'Fünf weniger! Endlich kann ich wieder predigen, ohne dass mir etwas in den Kragen fällt. Nimm diesen Segen – und diese Tränke.',rw:{gold:60,xp:600,stack:['potion',3]}},
 otto_o:{npc:'otto',n:'Ork-Späher',lv:18,kill:'orc',cnt:8,req:()=>stepIs('grotte')||pastStep('grotte'),give:'Und noch was: Bevor du zu Brakka gehst – die Späher! Wenn acht weniger durch die Steinöde schleichen, schlafe ich wieder ruhig. Ich gebe dir auch meinen Ersatzschild. Na ja, einen Teil meines Solds.',done:'Acht Orks! Ich werde allen erzählen, dass ich dabei war. Hier, mein Sold – hast du dir verdient.',rw:{gold:260,xp:3200,it:['ring',2,'Ottos Wachring']}},
 odo:{npc:'odo',n:'Nebelbernstein',lv:76,fetch:'mistgate',item:'Nebelbernstein',give:'Im Wurzeltor wächst Nebelbernstein, so groß wie eine Faust. Bring mir einen – ich zahle fürstlich.',done:'Prachtvoll! Fürstlich, wie versprochen.',rw:{gold:1500,xp:22000,stack:['potion2',5]}},
 olaf_q:{npc:'olaf',n:'Eiswölfe am Hafen',lv:46,kill:'icewolf',cnt:8,give:'Eiswölfe schleichen nachts über das Packeis bis an meine Netze. Acht von ihnen, dann kann ich wieder in Ruhe fischen.',done:'Acht Felle! Die Netze bleiben heil. Nimm diesen Ring – Walbein, glänzt wie Mondlicht.',rw:{gold:420,xp:0,it:['ring',3,'Walbeinring']}},
 eirik_q:{npc:'eirik',n:'Draugr auf dem Acker',lv:48,kill:'draugr',cnt:6,give:'Die Draugr steigen aus den alten Hügelgräbern und trampeln mir die Rübenfelder kaputt. Leg sechs von ihnen zurück in die Erde.',done:'Die Toten schlafen wieder. Hier – das hat mein Großvater in einem Hügelgrab gefunden.',rw:{gold:460,xp:0,it:['amulet',3,'Hügelgrab-Amulett']}},
 rurik_q:{npc:'rurik',n:'Fleisch für die Wache',lv:22,kill:'salamander',cnt:6,give:'Zwölf hungrige Mäuler und nichts im Topf! Salamanderfleisch ist zäh, aber es hält warm. Bring mir sechs von den Biestern.',done:'Riecht das! *Er rührt im Kessel.* Hier, nimm ein paar Rationen – und meinen Dank.',rw:{gold:160,xp:0,stack:['potion',4]}},
 gerd_q:{npc:'gerd',n:'Feuerkobolde im Lager',lv:24,kill:'imp',cnt:10,give:'Feuerkobolde stehlen mir Pfeile und Pech aus dem Lager. Zehn weniger, und ich kann die Listen wieder abschließen.',done:'Die Listen stimmen wieder! Hier, ein Stück aus der Kammer – offiziell verloren.',rw:{gold:200,xp:0,it:['ring',2,'Quartiermeister-Siegelring']}},
 jan_q:{npc:'jan',n:'Ghule am Kanal',lv:12,kill:'ghoul',cnt:8,give:'Wirf nie Brot ins Wasser … ich hab’s doch getan. Jetzt kommen die Ghule an meine Kanäle. Erschlag acht von ihnen, bitte.',done:'Das Wasser ist still. Danke, Ritter. Nimm mein Glücksamulett, es hat mich nie im Stich gelassen.',rw:{gold:110,xp:0,it:['amulet',2,'Flößeramulett']}},
 hinnerk_q:{npc:'hinnerk',n:'Der Blick im Torf',lv:17,kill:'basilisk',cnt:3,give:'Im Torfstich hat ein Basilisk drei meiner Ziegen zu Stein erstarren lassen. Jag drei von den Biestern, ohne ihnen in die Augen zu sehen.',done:'Drei Basilisken! Du bist mutiger als jeder Torfbauer. Hier, Torfgeld – und Wiebkes Tränke.',rw:{gold:160,xp:0,stack:['potion2',2]}},
 rika_q:{npc:'rika',n:'Bärenjagd',lv:29,kill:'bear',cnt:5,give:'Die Bären im Finsterwald sind vom Aschenfluch wild geworden. Fünf von ihnen bedrohen unsere Holzfäller. Jagst du mit mir?',done:'Fünf Felle für Ansgar und Frieden für Waldheim. Nimm meinen Ersatzbogen.',rw:{gold:260,xp:0,it:['longbow',3,'Rikas Jagdbogen']}},
 marlene_q:{npc:'marlene',n:'Goblins an den Bienenstöcken',lv:27,kill:'goblin',cnt:10,give:'Goblins plündern meine Bienenstöcke und werfen die Waben in den Dreck. Zehn von ihnen, dann gibt es Honig für alle.',done:'Die Bienen summen wieder! Ein Topf Honig und dieser Ring aus Bernstein.',rw:{gold:220,xp:0,it:['ring',2,'Honigbernstein']}},
 amir_q:{npc:'amir',n:'Schakale an der Oase',lv:38,kill:'jackal',cnt:10,give:'Die Schakale lauern mir an den Brunnen auf. Jeden Tag verliere ich einen Krug. Zehn von ihnen, und ich trage dir Wasser bis ans Ende der Welt.',done:'Mein Weg ist frei! Nimm diesen Ring. Er ist kühl, selbst in der Mittagssonne.',rw:{gold:380,xp:0,it:['ring',3,'Oasenring']}},
 tarik_q:{npc:'tarik',n:'Tote im Tonfeld',lv:43,kill:'mummy',cnt:6,give:'Wo ich Ton grabe, graben sich Mumien heraus. Sechs von ihnen sind mir in die Werkstatt gewankt. Sorg dafür, dass sie liegen bleiben.',done:'Endlich kann ich wieder töpfern. Hier, gebrannt im Feuer der Wüste.',rw:{gold:480,xp:0,it:['amulet',3,'Tonamulett des Töpfers']}},
 wuffel_q:{npc:'wuffel',n:'Die Fährte der Häscher',lv:36,kill:'archer',cnt:8,give:'Ich rieche sie noch: Häscher-Schützen, die im Wald auf unsere Jungen lauern. Acht von ihnen, und unser Wald ist wieder sicher.',done:'Ihre Fährte ist kalt. Das Fellvolk dankt dir – nimm diesen Ring aus Wolfszahn.',rw:{gold:340,xp:0,it:['ring',3,'Wolfszahnring']}},
 tiko_q:{npc:'tiko',n:'Spinnen am Fuchsbau',lv:34,kill:'spider',cnt:8,give:'Psst! Riesige Spinnen haben sich an unserem Bau eingenistet. Ich trau mich nicht mehr raus. Machst du acht von ihnen platt?',done:'Wow! Du bist ja ein echter Held! Hier, mein Schatz – den hab ich im Bach gefunden.',rw:{gold:240,xp:0,stack:['potion2',3]}},
 randver_q:{npc:'randver',n:'Greife über dem Horst',lv:55,kill:'griffin',cnt:5,give:'Greife reißen unsere Raben aus der Luft. Hol fünf von ihnen herunter – zeig mir, was ein Pfeil vermag.',done:'Ein guter Schuss, Ritter. Nimm diesen Bogen, ich hab ihn für einen Einherjer geschnitzt.',rw:{gold:600,xp:0,it:['longbow',3,'Randvers Horstbogen']}},
 skeggi_q:{npc:'skeggi',n:'Steinriesen am Pfad',lv:57,kill:'golem',cnt:6,give:'Golems wandern den Pfad zum Horst hinauf und zertrümmern unsere Rastplätze. Sechs von ihnen, dann ist der Weg wieder frei.',done:'Hugin und Munin haben alles gesehen. Nimm dieses Amulett, eine Rabenfeder ist darin eingeschlossen.',rw:{gold:640,xp:0,it:['amulet',3,'Rabenfeder-Amulett']}},
 oswin_q:{npc:'oswin',n:'Wandelnde Bäume',lv:54,kill:'treant',cnt:5,give:'Morwennas Fluch hat die Bäume um meinen Meiler aufgeweckt. Fünf von ihnen schlagen nachts nach meinem Feuer. Hilf mir, aber leise.',done:'Der Meiler glimmt wieder. Hier, Kohle bringt Gold – und dieser Ring bringt Glück.',rw:{gold:560,xp:0,it:['ring',3,'Köhlerring']}},
 jost_q:{npc:'jost',n:'Schatten in den Gassen',lv:58,kill:'wraith',cnt:6,give:'Nachts kriechen Schattengeister aus dem Wald in die Gassen. Die Wachen tun nichts. Sechs von ihnen, und ein Bettler schläft wieder ruhig.',done:'Danke, Fremder. Viel hab ich nicht … aber das hier hat mal einem Ritter gehört.',rw:{gold:300,xp:0,it:['amulet',3,'Bettleramulett']}},
 thrain_q:{npc:'smith_nebel',n:'Runenwirker',lv:72,kill:'runenwirker',cnt:6,give:'Die Runenwirker der Sucher stehlen die Macht aus meinen Runen. Sechs von ihnen, und ich schmiede dir eine Klinge mit ihrer Kraft.',done:'Die Runen glühen wieder! Hier – geschmiedet mit dem, was du mir gebracht hast.',rw:{gold:1200,xp:0,it:['sword',4,'Thrains Runenklinge']}},
 grimwald_q:{npc:'inn_nebel',n:'Zecken im Keller',lv:70,kill:'zecke',cnt:12,give:'Nebelzecken in meinem Bierkeller! Zwölf von den Biestern, sonst gibt es kein Bier mehr in Nebelwacht.',done:'Das Bier ist gerettet! Für dich geht jede Runde aufs Haus. Und das hier.',rw:{gold:900,xp:0,stack:['potion2',5]}},
 fiete_f:{npc:'fiete',n:'Fischsuppe für alle',lv:3,bring:'trout',cnt:4,hint:'Angeln am Fluss',give:'Seit der Drache die Kornspeicher verbrannt hat, essen die Leute nur noch Brei. Bring mir vier Forellen – ich koche eine Suppe für das ganze Viertel.',done:'Vier Prachtforellen! Heute Abend gibt es Suppe für alle. Nimm diese Angelschnur – nein, ich mein, nimm das Gold.',rw:{gold:40,stack:['potion',2]}},
 holger_r:{npc:'holger',n:'Ratten im Holzlager',lv:4,kill:'rat',cnt:8,give:'Ratten nagen mir die letzten Bretter an, die der Drache übrig gelassen hat. Erschlag acht von den Biestern, bevor nur noch Sägemehl übrig ist.',done:'Endlich Ruhe im Lager! Mehr Holz hab ich leider nicht – das gibt es erst draußen im Wald, wo die Holzfäller mit ihren Äxten sitzen.',rw:{gold:40,stack:['bread',2]}},
 holger_h:{npc:'holger',n:'Bretter für die Palisade',lv:14,req:()=>!!P.v2,bring:'holz',cnt:8,hint:'Bäume fällen – die Axt gibt es in der Schmiede',give:'Der Drache hat die halbe Palisade abgefackelt. Jetzt, wo du eine Axt kriegen kannst: Bring mir acht Holz, dann zimmere ich die Lücken zu.',done:'Gutes Holz! Damit hält das Tor wieder. Hier, für deine Mühe.',rw:{gold:55,it:['ring',1,'Zimmermannsring']}},
 matthes_f:{npc:'matthes',n:'Füchse im Hühnerstall',lv:3,kill:'fox',cnt:6,give:'Füchse holen sich nachts meine Hühner. Ohne Eier keine Kuchen, ohne Kuchen schlechte Laune im Dorf. Erleg sechs von ihnen.',done:'Ruhe im Stall! Die Hühner danken dir. Und ich auch.',rw:{gold:40,stack:['bread',3]}},
 linde_k:{npc:'linde',n:'Hasen im Karottenbeet',lv:4,req:()=>sqState('linde_d')&&sqState('linde_d').st==='done',kill:'rabbit',cnt:8,give:'Die Feldhasen fressen mir das ganze Karottenbeet kahl! Wenn du acht von ihnen verjagst, bleibt endlich genug übrig – dann verkaufe ich dir auch welche.',done:'Mein Beet steht wieder! Ab heute bekommst du bei mir Karotten. Pferde lieben sie übrigens – frag mal Stallmeister Matthes.',fin:()=>{P.lindeCarrot=1;P.carrotOK=1;G.toast('🥕 Gärtnerin Linde verkauft dir jetzt Karotten.','#ffd54a',true);},rw:{gold:35,stack:['carrot',2]}},
 linde_d:{npc:'linde',n:'Samen für die Heilerin',lv:2,deliver:'mara',hint:'Heilerin Mara',give:'Heilerin Mara wartet auf meine Heilkrautsamen, aber ich kann den Garten nicht allein lassen. Bringst du ihr das Säckchen?',done:'Lindes Samen! Wunderbar, damit kann ich wieder Tränke brauen. Hier, ein kleiner Dank.',rw:{gold:25,stack:['potion',2]}},
 bernd_k:{npc:'bernd',n:'Gemüse für die Armenküche',lv:6,bring:'kohl',cnt:5,hint:'Kohl-Samen bei Gärtnerin Linde',give:'Die Flüchtlinge aus Aschental haben Hunger. Bring mir fünf Köpfe Kohl, dann gibt es Eintopf für alle, die nichts mehr haben.',done:'Fünf Kohlköpfe! Der Eintopf reicht für zwei Tage. Danke, Ritter.',rw:{gold:60,stack:['d_eintopf',2]}},
 edwin_k:{npc:'edwin',n:'Koboldschleudern',lv:6,kill:'kobold',cnt:8,give:'Kobolde beschießen meine Vermesser mit Steinen. Wie soll ich so eine Karte zeichnen? Erledige acht von ihnen.',done:'Endlich kann ich wieder messen! Nimm dieses Amulett, ein alter Kompassstein.',rw:{gold:70,it:['amulet',1,'Kompassstein']}},
 bertram_w:{npc:'wache_burg',n:'Rudel vor dem Tor',lv:8,kill:'wolf',cnt:10,give:'Ein Wolfsrudel streift nachts vor dem Dorftor herum. Die Wachen sind zu wenige. Erlege zehn Wölfe.',done:'Zehn Wölfe! Die Nachtwache kann wieder schlafen – zumindest abwechselnd.',rw:{gold:90,it:['sword',2,'Torwachenschwert']}},
 jorg_h:{npc:'jorg',n:'Keilerhauer',lv:7,bring:'m_boar',cnt:2,hint:'Trophäen von Wildschweinen',give:'Die Keiler haben mir den halben Acker umgewühlt. Bring mir zwei Keilerhauer als Beweis, dass sie bezahlt haben.',done:'Zwei Hauer! Die hänge ich übers Scheunentor, als Warnung für die anderen.',rw:{gold:80,stack:['bread',4]}},
 gesa_f:{npc:'gesa',n:'Fisch für Moorbruck',lv:10,bring:'pike',cnt:3,hint:'Angeln',give:'Seit das Wasser vergiftet war, schwimmt kaum noch was in den Kanälen. Bring mir drei Hechte aus sauberem Wasser, dann haben die Kinder wieder Fisch.',done:'Drei Hechte! Die Kinder werden jubeln. Nimm das, Ritter.',rw:{gold:110,stack:['potion',3]}},
 lotte_d:{npc:'lotte',n:'Lottes Brief',lv:9,deliver:'inn_moor',hint:'Wirt Fenno in Moorbruck',give:'Kannst du Wirt Fenno meinen Brief bringen? Mein Papa sagt, er hat noch Brot für uns, aber ich trau mich nicht allein durchs Moor.',done:'Ein Brief von der kleinen Lotte? Natürlich kriegt sie Brot. Und du ein Bier aufs Haus. Hier.',rw:{gold:60,stack:['beer',2]}},
 wiebke_s:{npc:'wiebke',n:'Spinnen im Torfstich',lv:12,kill:'spider',cnt:8,give:'Riesenspinnen haben sich im Torfstich eingenistet. Ohne Torf frieren wir im Winter. Erledige acht von ihnen.',done:'Der Torfstich ist frei! Wir werden diesen Winter nicht frieren.',rw:{gold:130,it:['ring',2,'Torfsteinring']}},
 hennes_w:{npc:'wache_moor',n:'Knochenwanderer',lv:14,kill:'skeleton',cnt:10,give:'Skelette steigen aus den Moorgräbern und testen unsere Palisade. Zehn weniger, und meine Männer bekommen eine Pause.',done:'Zehn Knochenhaufen. Das Moor ist ruhiger heute Nacht.',rw:{gold:160,it:['chest',2]}},
 fenno_b:{npc:'inn_moor',n:'Beeren fürs Moorbier',lv:11,bring:'beere',cnt:10,hint:'Beerenbüsche außerhalb der Mauern',give:'Ohne Getreide brau ich Beerenbier. Schmeckt komisch, aber besser als nichts. Bring mir zehn Waldbeeren.',done:'Zehn Beeren! Das erste Fass gehört dir.',rw:{gold:100,stack:['beer',3]}},
 aldwin_g:{npc:'aldwin',n:'Irrlichter im Nebel',lv:16,kill:'ghost',cnt:6,give:'Geister locken meine Flößer vom Weg ins tiefe Moor. Erlöse sechs von ihnen.',done:'Die Flößer kehren wieder heim. Moorbruck schuldet dir viel.',rw:{gold:200,it:['amulet',2,'Moorlicht-Amulett']}},
 hanne_i:{npc:'hanne',n:'Dämonenhorn',lv:21,bring:'m_imp',cnt:2,hint:'Trophäen von Feuerkobolden',give:'Ein Händler in Eichenhain zahlt gut für Dämonenhörner. Wenn ich zwei hätte, könnte ich Proviant für die ganze Wache kaufen.',done:'Zwei Hörner! Damit essen wir einen Monat lang. Hier, dein Anteil.',rw:{gold:260,stack:['potion2',2]}},
 dieter_d:{npc:'dieter',n:'Brief an die Großmutter',lv:20,deliver:'hedwig',hint:'Hedwig in Eichenhain',give:'Noch 112 Tage Dienst … Würdest du meiner Großmutter Hedwig in Eichenhain diesen Brief bringen? Sie soll wissen, dass ich lebe.',done:'Ein Brief von meinem Dieter! Er lebt! Danke, Kindchen, danke. Nimm das, ich hab’s für ihn aufgehoben, aber du hast es dir verdient.',rw:{gold:150,it:['ring',2,'Hedwigs Erbstück']}},
 ilse_l:{npc:'ilse',n:'Glutschleime am Brunnen',lv:22,kill:'lavaslime',cnt:8,give:'Glutschleime kriechen zum Brunnen und lassen das Wasser kochen. Acht weniger, und wir können wieder trinken.',done:'Das Wasser ist wieder kalt! Danke, Ritter.',rw:{gold:220,it:['boots',2]}},
 hedda_h:{npc:'inn_glut',n:'Feuerholz für die Wache',lv:20,bring:'holz',cnt:12,hint:'Bäume fällen',give:'Paradox, oder? Am Feuerberg, und uns fehlt Feuerholz. Hier wächst nichts mehr. Bring mir zwölf Holz.',done:'Zwölf Scheite! Heute Abend gibt’s warmes Essen. Nimm das.',rw:{gold:180,stack:['d_eintopf',2]}},
 brandt_k:{npc:'smith_glut',n:'Schwarze Ritter am Pass',lv:28,kill:'knight',cnt:5,give:'Dunkle Ritter der Legion reiten nachts durch den Pass. Fünf von ihnen, und die Legion wird zweimal überlegen.',done:'Fünf Wappen der Dunkelritter! Ich schmiede dir etwas daraus.',rw:{gold:340,it:['mace',3,'Glutwächter-Hammer']}},
 bodo_s:{npc:'bodo',n:'Schamanenzauber',lv:30,kill:'shaman',cnt:5,give:'Goblinschamanen verfluchen meine Äxte, sie werden stumpf über Nacht. Erledige fünf Schamanen.',done:'Die Äxte sind wieder scharf. Hier, nimm eine davon.',rw:{gold:280,it:['axe',2,'Holzfällerbeil']}},
 ansgar_b:{npc:'ansgar',n:'Pelze für den Winter',lv:31,bring:'m_bear',cnt:2,hint:'Trophäen von Bären',give:'Die Leute aus Aschental haben keine Decken. Zwei Bärenpelze würden eine ganze Familie wärmen.',done:'Zwei Pelze! Das wird ein warmer Winter für zwei Familien.',rw:{gold:320,it:['chest',3,'Bärenfellmantel']}},
 ole_k:{npc:'kraut',n:'Heilkraut für Waldheim',lv:26,bring:'herb',cnt:6,hint:'Heilkrautsamen bei Linde',give:'Nach dem Goblinangriff gibt es viele Verwundete. Ich brauche sechs Heilkraut für Salben.',done:'Sechs Bündel! Die Verwundeten werden es dir danken.',rw:{gold:200,stack:['potion2',2]}},
 kuno_w:{npc:'wache_wald',n:'Wegelagerer im Wald',lv:28,kill:'bandit',cnt:10,give:'Banditen nutzen das Chaos und überfallen unsere Holzkarren. Zehn von ihnen, bitte.',done:'Die Karren rollen wieder. Danke, Ritter.',rw:{gold:240,it:['helm',2]}},
 maren_d:{npc:'inn_wald',n:'Honigmet für Pelzi',lv:33,deliver:'inn_fell',hint:'Wirtin Pelzi in Rotfellhain',give:'Wirtin Pelzi in Rotfellhain tauscht Pilze gegen meinen Honigmet. Bringst du ihr das Fass?',done:'Honigmet aus Waldheim! Das Fellvolk liebt das Zeug. Hier, Pilze und Gold für dich.',rw:{gold:260,stack:['met',3]}},
 ruko_r:{npc:'ruko',n:'Rüben für das Fellvolk',lv:34,bring:'ruebe',cnt:6,hint:'Rüben-Samen bei Linde',give:'Die Häscher haben unsere Felder zertrampelt. Sechs Rüben, und die Jungen haben wieder was im Bauch.',done:'Sechs Rüben! Die besten im ganzen Wald – weil du sie gebracht hast!',rw:{gold:280,stack:['d_eintopf',3]}},
 mauz_s:{npc:'mauz',n:'Spinnenseide',lv:35,bring:'m_spider',cnt:3,hint:'Trophäen von Spinnen',give:'Spinnenseide ist das beste Garn der Welt. Drei Ballen, und ich nähe dir etwas Feines.',done:'Drei Ballen! Hier, wie versprochen.',rw:{gold:300,it:['legs',3,'Seidenbeinlinge']}},
 nala_w:{npc:'nala',n:'Felle für Decken',lv:34,bring:'m_wolf',cnt:3,hint:'Trophäen von Wölfen',give:'Die befreiten Jungen frieren nachts. Drei Wolfsfelle für warme Decken – bitte.',done:'Weiche Decken für alle! Nala dankt dir.',rw:{gold:280,stack:['potion2',2]}},
 grauzahn_w:{npc:'wache_fell',n:'Räuber am Waldrand',lv:37,kill:'bandit',cnt:12,give:'Räuber verkaufen unsere Fährten an die Legion. Zwölf von ihnen, dann sind wir wieder unsichtbar.',done:'Gute Jagd. Das Fellvolk vergisst das nicht.',rw:{gold:360,it:['dagger',3,'Grauzahns Fänger']}},
 pelzi_d:{npc:'inn_fell',n:'Kräuterwein für die Häuptlingin',lv:35,deliver:'sirka',hint:'Häuptlingin Sirka',give:'Häuptlingin Sirka hat seit Tagen nicht geschlafen. Bring ihr meinen Kräuterwein, ja?',done:'Pelzis Kräuterwein … Danke, Mensch. Vielleicht schlafe ich heute.',rw:{gold:220,stack:['potion2',2]}},
 karim_b:{npc:'karim',n:'Basilisk am Kanal',lv:41,kill:'basilisk',cnt:4,give:'Basilisken liegen an meinen Kanälen und lassen das Wasser versteinern. Vier von ihnen, bitte.',done:'Das Wasser fließt! Meine Datteln danken dir.',rw:{gold:380,stack:['potion2',3]}},
 leyla_d:{npc:'leyla',n:'Gewürze für den Norden',lv:44,deliver:'sigrun',hint:'Händlerin Sigrun in Frosthafen',give:'Händlerin Sigrun in Frosthafen hat Gewürze bestellt. Die Karawanen fahren nicht mehr – bringst du ihr das Päckchen?',done:'Gewürze aus Sandfeste! Endlich schmeckt der Winter nach etwas. Hier, Gold und ein Dank an Leyla.',rw:{gold:420,it:['ring',3,'Gewürzhändlerring']}},
 nadia_s:{npc:'nadia',n:'Seide für Teppiche',lv:39,bring:'m_spider',cnt:3,hint:'Trophäen von Spinnen',give:'Meine Webstühle stehen still. Drei Ballen Spinnenseide, und Sandfeste hat wieder Teppiche zu verkaufen.',done:'Feinste Seide! Nimm diesen Umhang, gewebt aus dem ersten Faden.',rw:{gold:340,it:['chest',3,'Wüstenseiden-Robe']}},
 rashid_w:{npc:'wache_sand',n:'Grabwächter',lv:46,kill:'scorpion',cnt:12,give:'Die Skorpione bewachen die Gräber wie Soldaten. Zwölf von ihnen, und unsere Patrouillen kommen wieder durch.',done:'Gute Arbeit. Sandfeste ist sicherer.',rw:{gold:460,it:['spear',3,'Speer der Oasenwache']}},
 zahra_b:{npc:'pot_sand',n:'Basiliskenauge',lv:43,bring:'m_basilisk',cnt:2,hint:'Trophäen von Basilisken',give:'Zwei Basiliskenaugen, und ich braue einen Trank gegen Versteinerung. Den braucht die ganze Stadt.',done:'Perfekt erhaltene Augen! Hier, die ersten Tränke für dich.',rw:{gold:400,stack:['potion2',4]}},
 sigrun_f:{npc:'sigrun',n:'Lachs für Frosthafen',lv:45,bring:'salmon',cnt:4,hint:'Angeln',give:'Das Packeis macht das Fischen gefährlich. Vier Lachse, und Frosthafen hat genug für eine Woche.',done:'Prachtlachse! Odin segne dich.',rw:{gold:420,stack:['potion2',3]}},
 freya_w:{npc:'freya',n:'Eiswolfpelz',lv:47,bring:'m_icewolf',cnt:2,hint:'Trophäen von Eiswölfen',give:'Zwei Eiswolfpelze, und ich webe dir einen Mantel, in dem du nie frierst.',done:'Wunderschöne Pelze. Hier, dein Mantel.',rw:{gold:460,it:['chest',3,'Eiswolfmantel']}},
 knut_g:{npc:'knut',n:'Frostriesen im Holzschlag',lv:52,kill:'frostgiant',cnt:3,give:'Frostriesen zertrampeln meinen Holzschlag. Drei von ihnen, dann kann ich wieder Bäume fällen.',done:'Drei Riesen! Bei Thor, du bist ein Held.',rw:{gold:560,it:['axe',3,'Riesenspalter']}},
 torvald_w:{npc:'wache_frost',n:'Frostschleime am Hafen',lv:45,kill:'frostslime',cnt:10,give:'Frostschleime frieren die Schiffe im Hafen fest. Zehn von ihnen, bitte.',done:'Die Schiffe sind frei. Danke.',rw:{gold:420,it:['boots',3]}},
 ragna_h:{npc:'ragna',n:'Die Eishexen',lv:50,kill:'icewitch',cnt:4,give:'Eishexen verfluchen unsere Ernte, sodass nichts mehr wächst. Vier von ihnen, und Frosthafen wird nicht hungern.',done:'Der Fluch ist gebrochen. Frosthafen dankt dir.',rw:{gold:540,it:['amulet',3,'Ragnas Eisamulett']}},
 ulf_t:{npc:'ulf',n:'Trolle am Aufstieg',lv:53,kill:'troll',cnt:5,give:'Trolle blockieren den Aufstieg zum Horst. Fünf von ihnen, und die Pilger kommen wieder hoch.',done:'Gute Arbeit, Krieger. Valhalla sieht dich.',rw:{gold:560,it:['sword',3,'Einherjer-Klinge']}},
 gudrun_g:{npc:'smith_schild',n:'Golemkerne',lv:56,bring:'m_golem',cnt:2,hint:'Trophäen von Golems',give:'Zwei Golemkerne, und ich schmiede einen Schild, der Drachenfeuer abhält.',done:'Prächtige Kerne! Hier, dein Schild – na ja, dein Helm.',rw:{gold:600,it:['helm',3,'Golemkern-Helm']}},
 hrolf_m:{npc:'inn_schild',n:'Met für die Einherjer',lv:51,bring:'met',cnt:5,hint:'Honigmet beim Händler oder Wirt',give:'Die Einherjer trinken mehr Met als ich brauen kann. Fünf Fässer, und der Saal bleibt fröhlich.',done:'Fünf Fässer! Skål!',rw:{gold:500,stack:['potion2',3]}},
 gunnhild_w:{npc:'wache_schild',n:'Harpyien im Wind',lv:59,kill:'harpy',cnt:10,give:'Harpyien stürzen sich auf unsere Wachen. Zehn von ihnen, Krieger.',done:'Der Wind gehört wieder uns.',rw:{gold:640,it:['longbow',3,'Sturmbogen']}},
 wilma_k:{npc:'wilma',n:'Versteckte Vorräte',lv:53,bring:'wheat',cnt:10,hint:'Weizen anbauen oder kaufen',give:'Die Königin nimmt uns das halbe Korn. Bring mir zehn Weizen, dann verstecken wir es für den Winter.',done:'Zehn Garben! Die Wachen werden nichts finden. Danke.',rw:{gold:500,stack:['bread',5]}},
 rike_h:{npc:'rike',n:'Hexenkraut',lv:58,bring:'m_witch',cnt:2,hint:'Trophäen von Hexen',give:'Zwei Bündel Hexenkraut. Frag nicht, wofür. Ich zahle gut.',done:'Hervorragend. Kein Wort zu niemandem.',rw:{gold:620,it:['ring',3,'Hehlerring']}},
 ella_d:{npc:'ella',n:'Ellas Botengang',lv:52,deliver:'jost',hint:'Bettler Jost in Schwarzwall',give:'Kannst du Jost, dem Bettler, dieses Brot bringen? Mama sagt, er hat seit drei Tagen nichts gegessen.',done:'Brot … von der kleinen Ella? Die Götter segnen das Kind. Und dich.',rw:{gold:300,stack:['potion2',2]}},
 runa_s:{npc:'runa',n:'Sucher-Chitin',lv:71,bring:'m_sucher',cnt:3,hint:'Trophäen von Suchern',give:'Aus Sucher-Chitin schmieden wir die besten Schilde. Drei Platten, Ritter.',done:'Gute Platten. Thrain wird sich freuen.',rw:{gold:1000,stack:['potion2',4]}},
 odo_s:{npc:'odo',n:'Die Sucherplage',lv:73,kill:'sucher',cnt:15,give:'Sucher kriechen aus jedem Loch. Fünfzehn von ihnen, und unsere Späher kommen wieder durch.',done:'Fünfzehn! Fürstlich, wie immer.',rw:{gold:1200,it:['sword',4,'Nebelklinge']}},
 grimwald_d:{npc:'inn_nebel',n:'Proviant für die Späher',lv:70,deliver:'runa',hint:'Wächterin Runa',give:'Runas Späher haben seit Tagen nichts Warmes gegessen. Bring ihr diesen Proviantkorb.',done:'Warmes Brot im Nebel! Danke, Ritter.',rw:{gold:800,stack:['d_eintopf',3]}}};
G.SQ=SQ;
function sqState(k){return (P.side&&P.side[k])||null;}
// v46: Nebenquest-Arten: kill (erlegen), fetch (aus Dungeon holen), bring (beschaffen), deliver (zu jemandem bringen)
const sqOk=(q,st)=>q.kill?st.c>=q.cnt:q.bring?countItem(q.bring)>=q.cnt:q.deliver?false:!!st.got;G.sqOk=sqOk;
const sqName=it=>(STACK[it]||{}).name||it;
function sqFinish(k,n){const q=SQ[k],st=P.side[k];st.st='done';st.am=Math.round(P.dayT||0);if(q.fin)q.fin();{const hx=(n.hx||n.x)/TILE,hy=(n.hy||n.y)/TILE,tw=TOWNS.find(t=>Math.hypot(t.x-hx,t.y-hy)<t.r+12),rk=tw?TREALM[tw.id]:(cV(hx,hy)<RV+15?HOMEK:null);if(rk&&rk!=='morhaven')G.repAdd(rk,rk===(P.realm||'aldmark')?1:4);}if(q.bring)removeItem(q.bring,q.cnt);DONE(q.n);G.ui&&G.ui.showText&&G.ui.showText(n,q.done,[]);P.gold+=Math.round(q.rw.gold*G.D().gold);gainXP(Math.max(q.rw.xp||0,Math.round(xpNeed(q.lv)*.35)));if(q.rw.it)give(lootItem(q.rw.it[0],Math.max(P.level,q.lv)+1,q.rw.it[1],{name:q.rw.it[2],src:n.name}));if(q.rw.stack)give(mkStack(q.rw.stack[0],q.rw.stack[1]));}
const B0=(l,f,c)=>({l,f,c});
// v47: Licht-Schmuck zu kaufen – Licht ist nie der einzige Effekt
const LSHOP={isolde:{name:'Sonnenstein-Ring',t:'ring',price:450,ufx:{light:.8,luck:4,regen:2},d:'Ein Splitter Sonnenstein, gefasst in Bronze. Leuchtet sanft in der Nacht.'},wenda:{name:'Glühwurm-Amulett',t:'amulet',price:950,ufx:{light:1.1,mspd:4,crit:3},d:'Ein Fläschchen voller Glühwürmchen, die nie verlöschen.'}};
function lightShop(n,d){const o=LSHOP[n.id];if(!o)return;P.lbuy=P.lbuy||{};if(P.lbuy[n.id])return;d.b.push(B0(`✨ ${o.name} kaufen (${o.price} G)`,()=>{if(P.gold<o.price){G.toast(`Dafür fehlen dir ${o.price-P.gold} Gold.`,'#ff8a80');return;}P.gold-=o.price;P.lbuy[n.id]=1;const it=genItem(o.t,Math.max(1,P.level),3,{name:o.name,ufx:o.ufx,ud:UFXD(o.ufx),uniq:1,fixL:1});give(it);G.toast(`✨ ${o.name} gekauft! ${UFXD(o.ufx)}`,'#fff3b0',true);},0));}
function sqDialog(n,d){G.v57Dlg&&G.v57Dlg(n,d);lightShop(n,d);for(const k in SQ){const q=SQ[k];if(q.deliver===n.id){const st=sqState(k);if(st&&st.st==='active')d.b.unshift(B0(`✔ ${q.n}: ${q.what||'übergeben'}`,()=>sqFinish(k,n),0));}}
 for(const k in SQ){const q=SQ[k];if(q.npc!==n.id)continue;if(q.req&&!sqState(k)&&!q.req())continue;const st=sqState(k),B=(l,f,c)=>({l,f,c});
  if(!st){if((q.lv||1)>P.level+5)continue;
   d.b.unshift(Object.assign(B(`📜 Auftrag: ${q.n}`,()=>{G.ui&&G.ui.showText&&G.ui.showText(n,q.give,[{l:'Ich übernehme das',r:q.lv,f:()=>{if(G.platzQ&&!G.platzQ())return;P.side[k]={st:'active',c:0};QT(q.n);},c:1},{l:'Später',f:()=>{},c:1}]);},0),{r:q.lv}));}
  else if(st.st==='active'){const ok=sqOk(q,st);if(ok)d.b.unshift(B(`✔ ${q.n} abschließen`,()=>sqFinish(k,n),0));
   else d.t=(q.kill?`${q.n}: ${st.c}/${q.cnt}. `:q.bring?`${q.n}: ${sqName(q.bring)} ${countItem(q.bring)}/${q.cnt}. `:q.deliver?`Hast du ${npcById(q.deliver).short||npcById(q.deliver).name} schon besucht? `:`Hast du ${q.item} schon? `)+d.t;}}return d;}
G.sideList=()=>{const L=[];for(const k in SQ){const st=sqState(k);if(!st||st.st!=='active')continue;const q=SQ[k];L.push(q.kill?`📜 ${q.n}: ${st.c}/${q.cnt}`:q.bring?`📜 ${q.n}: ${sqName(q.bring)} ${countItem(q.bring)}/${q.cnt}`:q.deliver?`📜 ${q.n}: zu ${npcById(q.deliver).short||npcById(q.deliver).name}`:(st.got?`📜 ${q.n}: zurück zu ${npcById(q.npc).short}`:`📜 ${q.n}: finde „${q.item}“`));}return L;};
// Questbuch: strukturierte Liste (Haupt- + Nebenquests) mit Zielen
G.questLog=function(){const out={main:null,side:[],done:[],fertig:[]};const ob=G.objective();out.main={ch:G.chapter(),t:ob.t,to:ob.to};
 const q=P.q,bp=b=>b?{x:(b.door?b.door.tx+.5:b.x+b.w/2)*TILE,y:(b.door?b.door.ty+1:b.y+b.h)*TILE}:null;const nTo=id=>npcPt(npcById(id));
 if(G.gActive)for(const c of G.gActive()){const pr=G.gProg(c);out.side.push({n:'Gildenauftrag · '+G.GRANK[c.tier][0],t:`${c.t} – ${Math.min(pr,c.n)}/${c.n}${pr>=c.n?' – Lohn am Gildenbrett abholen':''}`,to:pr>=c.n?nTo('isolde'):null,giver:'Auftragsbrett der Gilde',art:'gilde',h:pr,z:c.n,was:c.t});}
 if(q.bread==='active')out.side.push({n:'Brot für den Bäcker',t:`Weizen ${G.countItem('wheat')}/5 – ernte oder kaufe Weizen`,to:G.countItem('wheat')>=5?nTo('bernd'):null,giver:'Bäcker Bernd',art:'bring',h:G.countItem('wheat'),z:5,npc:'bernd',hint:'Weizen selbst anbauen oder kaufen'});
 if(q.wolves==='active')out.side.push({n:'Wolfsplage',t:`Wölfe erlegt: ${q.wolfN}/${G.qd('wolves')} – im Wald nördlich des Dorfes`,to:null,giver:npcById('hilda').name,art:'kill',h:q.wolfN,z:G.qd('wolves'),npc:'hilda'});
 if(q.ears==='active')out.side.push({n:'Goblin-Ohren',t:`Ohren: ${G.countItem('ear')}/${G.qd('ears')} – Goblins hausen im Finsterwald im Osten (Goblinlager)`,to:{x:(CAMP.x-14.5)*TILE,y:(CAMP.y+.5)*TILE},giver:npcById('otto').name,art:'bring',h:G.countItem('ear'),z:G.qd('ears'),npc:'otto',hint:'Goblins im Finsterwald'});
 if(q.draugr==='active')out.side.push({n:'Draugr-Plage',t:`Draugr erschlagen: ${q.draugrN}/${G.qd('draugr')}`,to:q.draugrN>=G.qd('draugr')?nTo('ragna'):null,giver:npcById('ragna').name,art:'kill',h:q.draugrN,z:G.qd('draugr'),npc:'ragna'});
 if(q.stall==='active'){const h=Math.max(0,killsOf('wolf')-(q.stallW0||0));out.side.push({n:'Wölfe an der Koppel',t:`Wölfe erlegt: ${Math.min(h,6)}/6`,to:h>=6?nTo('matthes'):null,giver:npcById('matthes').name,art:'kill',h,z:6,npc:'matthes'});}
 for(const k in SQ){const st=sqState(k);if(!st)continue;const sq=SQ[k],gv=npcById(sq.npc);if(st.st==='done'){out.done.push(sq.n);out.fertig.push({n:sq.n,am:st.am||0,wer:gv&&gv.name,an:sq.deliver,sagt:sq.done});continue;}if(st.st!=='active')continue;
  let t,to=null;if(sq.bring){const h=countItem(sq.bring);t=h>=sq.cnt?`${sqName(sq.bring)} ${h}/${sq.cnt} – zurück zu ${gv.short}`:`Beschaffe ${sqName(sq.bring)}: ${h}/${sq.cnt}`+(sq.hint?` – ${sq.hint}`:'');if(h>=sq.cnt)to=nTo(sq.npc);}else if(sq.deliver){const tg=npcById(sq.deliver);t=`Bring es zu ${tg.name}`+(sq.hint?` (${sq.hint})`:'');to=nTo(sq.deliver);}else if(sq.kill){t=st.c>=sq.cnt?`Erledigt (${st.c}/${sq.cnt}) – zurück zu ${gv.short}`:`${MT[sq.kill]?MT[sq.kill].n:sq.kill}: ${st.c}/${sq.cnt}`;if(st.c>=sq.cnt)to=nTo(sq.npc);}
  else if(st.got){t=`„${sq.item}“ gefunden – zurück zu ${gv.short}`;to=nTo(sq.npc);}else{t=`Finde „${sq.item}“`;const b=G.BUILD.find(b=>b.id===sq.fetch);to=bp(b);}
  out.side.push({n:sq.n,t,to,giver:gv?gv.name:'',info:sq.give,k,npc:sq.npc,hint:sq.hint,art:sq.bring?'bring':sq.deliver?'weg':sq.kill?'kill':'such',h:sq.bring?countItem(sq.bring):sq.kill?st.c:st.got?1:0,z:sq.cnt||1,an:sq.deliver,item:sq.item});}
 return out;};
G.dirTo=function(to){if(!to)return '';const dx=to.x-P.x,dy=to.y-P.y,d=Math.hypot(dx,dy)/TILE;if(d<3)return 'hier';const a=(Math.atan2(dx,-dy)*180/Math.PI+360)%360;const D=['N','NO','O','SO','S','SW','W','NW'][Math.round(a/45)%8];const ar=['↑','↗','→','↘','↓','↙','←','↖'][Math.round(a/45)%8];return `${ar} ${D} · ${Math.round(d)} m`;};
let sqVon=null,sqN=0;// Aufträge nach Figur sortiert (Auftraggeber und Empfänger)
const sqBei=id=>{const n=Object.keys(SQ).length;if(!sqVon||sqN!==n){sqN=n;sqVon=new Map();for(const k in SQ)for(const i of new Set([SQ[k].npc,SQ[k].deliver]))if(i){if(!sqVon.has(i))sqVon.set(i,[]);sqVon.get(i).push(k);}}return sqVon.get(id)||[];};
G.sqMark=n=>{for(const k of sqBei(n.id)){const q=SQ[k];if(q.deliver===n.id){const st=sqState(k);if(st&&st.st==='active')return '?';}if(q.npc!==n.id)continue;if(q.req&&!sqState(k)&&!q.req())continue;const st=sqState(k);if(!st){if((q.lv||1)>P.level+5)continue;return '!';}if(st&&st.st==='active'&&sqOk(q,st))return '?';}return '';};
const QT=t=>{t=G.wtx?G.wtx(t):t;sfx('quest');G.toast('📜 Neue Quest: '+t,'#ffd54a',true);},DONE=t=>{t=G.wtx?G.wtx(t):t;sfx('quest');G.toast('✔ Quest abgeschlossen: '+t,'#ffd54a',true);G.mailQuest&&G.mailQuest(t);};
const npcDialog0=function(n){const q=P.q,L=P.level,B=(l,f,c)=>({l,f,c});
 switch(n.id){
 case'mara':{if(P.main===0)return{t:'Du bist wach, den Göttern sei Dank! Ich fand dich vor drei Tagen am Flussufer, halb erfroren und ohne Erinnerung. Doch in deinen Augen brennt etwas … als hätten dich die Walküren selbst zurückgeschickt. Eichenhain braucht dich: Der Drache Ignarok hat Prinzessin Elara entführt. Und seit er erwacht ist, liegt der Aschenfluch über dem Land. Draußen vor den Mauern verfällt fast jedes Geschöpf dem Zorn – Hasen, Keiler, Füchse, ja sogar Wanderer bekommen glühend rote Augen und greifen alles an. Nur die Runensteine unserer Mauern halten den Fluch fern, und fließendes Wasser wäscht ihn ab – darum lässt er den alten Angler Fiete an seinem Weiher in Ruhe. Woher der Fluch kommt? Das weiß niemand. Geh hinauf zur Burg und sprich mit Fürst Aldric.',b:[B('Ich gehe zur Burg',()=>{P.main=1;give(mkStack('potion',2));G.toast('📜 Hauptquest: Audienz beim Fürsten','#ffd54a',true);},1)]};
  const bb=[B('Heile mich',()=>{P.hp=G.S.maxhp;P.poison=null;P.burn=null;G.toast('❤ Vollständig geheilt','#ef9a9a');})];if(countItem('herb')>=3)bb.push(B('3 Heilkraut → Heiltrank',()=>{removeItem('herb',3);give(mkStack('potion',1));}));else bb.push(B('Heilkrautsamen (Geschenk)',()=>{if(q.maraSeed){G.toast('Mara: Pflanze die Samen nahe am Wasser.','#ccc');return;}q.maraSeed=1;give(mkStack('hseed',3));}));return{t:pick(['Komm zu mir, wann immer du verwundet bist. Innerhalb der Mauern heilen Wunden schneller.','Die Walküren warten auf dich, Ritter. Aber nicht heute.','Gift? Lass mich sehen … meine Kräuter helfen.']),b:bb};}
 case'aldric':{
  if(P.main===0)return{t:'Ein Fremder in meiner Burg? Die Heilerin Mara hat von dir erzählt. Ruh dich erst aus und sprich mit ihr.',b:[]};
  if(P.main===1)return{t:`Man nennt dich einen gefallenen Ritter? Mir ist gleich, woher du kommst, solange du ein Schwert führen kannst. Ignarok hat meine Tochter Elara geraubt. Bevor ich dir ihr Leben anvertraue, beweise dich: Erschlage ${qd('prove')} Kreaturen vor unseren Mauern.`,b:[B('Ich werde mich beweisen',()=>{P.main=2;P.mN=0;G.toast('📜 Hauptquest: Bewährung','#ffd54a',true);},1)]};
  if(P.main===2){if(P.mN>=qd('prove'))return{t:'Du kämpfst wie ein Ritter der alten Zeit. Nimm diese Klinge aus meiner Waffenkammer – du wirst sie brauchen.',b:[B('Bericht erstatten',()=>{P.main=3;P.ms=0;P.macc=false;P.mflag=0;gainXP(150);give(genItem('weapon',Math.max(2,L+1),1,{kind:'sword'}));},0)]};
   return{t:`Du hast erst ${P.mN} von ${qd('prove')} Kreaturen erschlagen. Die Wildnis vor den Toren wartet.`,b:[]};}
  if(P.main===3||P.main===4||P.main===9){const md=mainDialog(n);if(md)return md;return{t:'Eldmar zählt auf dich, Ritter.',b:[]};}
  if(P.main<8)return{t:P.main===5?'Gunnar wartet in der Taverne „Zum Goldenen Krug“.':'Bring mir meine Tochter zurück, Ritter. Ich flehe dich an.',b:[]};
  if(P.main===8)return{t:'Elara ist zurück … Du hast mir alles zurückgegeben, was ich verloren glaubte. Ganz Eldmar wird deinen Namen kennen. Nimm diese Klinge meiner Ahnen und den Dank eines Vaters.',b:[B('Es war mir eine Ehre',()=>{P.main=9;P.ms=0;P.macc=false;P.mflag=0;gainXP(Math.round(xpNeed(P.level)*.5));P.gold+=1000;give(genItem('weapon',qd('dragon')+2,4,{name:'Eichenhains Erbe',kind:'sword',boss:'dragon',f:'melee'}));G.toast('+1000 Gold','#ffd54a');G.toast('📜 Doch Eldmars Geschichte ist noch nicht zu Ende …','#ffd54a',true);},1)]};
  return{t:'Eichenhain steht für immer in deiner Schuld, Held. Die Tore meiner Burg stehen dir offen.',b:[]};}
 case'gunnar':{
  if(P.main<5)return{t:pick(['Hmpf. Noch ein Grünschnabel, der Drachen jagen will? Ignarok hat meinen Bruder geholt. Komm wieder, wenn du einen Weg zum Hort hast.','Met. Feuer. Rache. Mehr brauch ich nicht.']),b:[]};
  if(P.main===5&&!P.macc){
   return{rec:qd('lvH'),t:'Der Siegelstein allein reicht nicht. Das Aschensiegel nährt sich aus drei Glutsiegeln, getragen von Ignaroks Herolden. Vael, der Schnitter, spukt in den Ruinen von Aschental, dem Dorf, das der Drache zuerst verbrannt hat. Mortholz, ein uralter Baumhirte, verdorben von Drachenfeuer, wacht an der Abtei im Schattenwald. Und Khepri, der Sandkönig, ist vor seinem Grab in den Dünen erwacht. Bring mir ihre drei Splitter.',b:[Object.assign(B('Ich jage die Herolde',()=>{P.macc=true;P.shards={};G.toast('📜 Kapitel 8: Die drei Herolde','#ffd54a',true);},1),{r:qd('lvH')})]};}
  if(P.main===5){const n=Object.keys(P.shards||{}).length;if(n<3)return{t:`${n} von 3 Glutsiegel-Splittern. Die Herolde fallen nicht leicht – nutz deine Rolle, wenn sie ausholen. Und sie kehren zurück … ihre Beute ist es wert, sie öfter zu jagen.`,b:[]};
   return{rec:qd('lvD'),t:'Gib her. Ich weiß, wie man das Siegel bricht: Stein und Blut. Ignaroks Höhle liegt im Goldberg im Nordosten. Hier, nimm meinen Glücksbringer, er hat mich durch drei Drachenjagden gebracht. Das Siegel ist gebrochen, der Weg zum Hort ist offen. Tu, was ich nicht konnte.',b:[Object.assign(B('Für deinen Bruder',()=>{P.main=6;P.barrier=true;G.flags.barrier=true;give(genItem('amulet',L+1,3,{name:'Gunnars Glücksbringer',f:'luck'}));G.toast('🔥 Das Aschensiegel ist gebrochen!','#ff8a50',true);},1),{r:qd('lvD')})]};}
  if(P.main===6)return{t:'Ignarok schläft tief in seiner Höhle im Goldberg, ganz im Nordosten der Aschenberge. Du musst dich durch seine Brut kämpfen, bis du in seiner Halle stehst. Der Außenposten Glutwacht ist der letzte sichere Ort davor, aktiviere dort den Wegschrein. Weiche den glühenden Kreisen aus und nutze deine Rolle (🌀)! Und nimm Heiltränke mit.',b:[]};
  return{t:'Du hast es geschafft. Mein Bruder kann nun in Valhalla ruhen. Und du eines Tages auch.',b:[]};}
 case'elara':{if(P.main===7)return{t:'Du hast ihn besiegt?! Ich dachte schon, ich müsste mich selbst durch die Aschenberge kämpfen. Ich kenne einen geheimen Pfad nach Hause. Wir treffen uns auf der Burg, beeil dich!',b:[B('Bis gleich auf der Burg',()=>{P.main=8;if(G.room&&G.room.id==='drachen')exitRoom();placeElara();G.toast('📜 Hauptquest: Heimkehr','#ffd54a',true);},1)]};
  return{t:'Ohne dich wäre ich noch immer in diesem Hort. Danke, Ritter.',b:[]};}
 case'bernd':{const w=countItem('wheat');
  if(!q.bread)return{t:'Grüß dich! Seit der Drache da war, ist mein Weizen verbrannt, und ohne Mehl gibt es kein Brot! Hier hast du 5 Weizensaat. Pflanze sie auf den Äckern vor meiner Backstube oder auf Gras nahe am Wasser – höchstens vier Schritte entfernt, wie es die Alten lehrten. Ernte die goldenen Ähren und bring mir 5 Weizen.',b:[B('Ich helfe dir!',()=>{if(G.platzQ&&!G.platzQ())return;q.bread='active';give(mkStack('seed',5));QT('Brot für den Bäcker');},1)]};
  if(q.bread==='active'){if(w>=5)return{t:'Was für prächtiger Weizen! Gib her, dann backe ich dir etwas Feines.',b:[B('5 Weizen abgeben',()=>{removeItem('wheat',5);q.bread='done';gainXP(150);give(mkStack('bread',5));give(genItem(pick(['ring','amulet','boots']),Math.max(2,L),1));DONE('Brot für den Bäcker');})]};
   let grow=0;for(const f of G.farm.values())if(f.c==='wheat')grow++;const have=countItem('seed')+grow+w;const bb=[];
   return{t:`Du hast ${w}/5 Weizen. Saat gibt es bei Greta oder Linde. Stell dich mit Saat vor ein Ackerfeld oder auf Gras nahe Wasser und drück ✋. Weizen wächst langsam in vier Stufen. Ist er golden, erntest du ihn mit ✋ und bekommst auch neue Saat.`,b:bb};}
  return{t:'Dein Weizen war der beste im ganzen Land! Wenn du Brot, Gebäck oder Weizen handeln willst, schau in meinen Laden.',b:[]};}
 case'hilda':{const need=qd('wolves');
  if(!q.wolves){if(L<4)return{t:`Ich bin Hilda, die Schmiedin. Arbeit hätte ich, aber du bist noch grün hinter den Ohren. Komm ab Stufe 4 wieder. (Du bist Stufe ${L}.)`,b:[]};
   return{t:`Wölfe reißen jede Nacht unsere Schafe! Draußen in den Sonnenwiesen jagen sie im Rudel. Erlege ${need} Wölfe, und ich schmiede dir eine seltene Waffe.`,b:[B('Ich jage sie!',()=>{if(G.platzQ&&!G.platzQ())return;q.wolves='active';q.wolfN=0;QT('Wolfsplage');},1)]};}
  if(q.wolves==='active'){if(q.wolfN>=need)return{t:'Ha! Du bist ein echter Jäger. Hier, frisch aus der Esse und noch warm.',b:[B('Belohnung nehmen',()=>{q.wolves='done';gainXP(450);give(genItem('weapon',L+2,2));DONE('Wolfsplage');})]};
   return{t:`Du hast ${q.wolfN}/${need} Wölfe erlegt. Pass auf, sie kommen im Rudel!`,b:[]};}
  return{t:'Meine Esse glüht für dich, Held. Bring mir Geschichten von deinen Kämpfen.',b:[]};}
 case'otto':{const need=qd('ears');
  if(!q.ears){if(L<12)return{t:`Halt! Die Goblins am Rand des Finsterwalds werden immer frecher, aber dafür bist du zu unerfahren. Komm ab Stufe 12 wieder. (Du bist Stufe ${L}.)`,b:[]};
   return{t:`Goblins überfallen unsere Händler! Bring mir ${need} Goblin-Ohren als Beweis, dann bekommst du ein Stück aus der Waffenkammer. Goblins findest du im Finsterwald.`,b:[B('Wird erledigt!',()=>{if(G.platzQ&&!G.platzQ())return;q.ears='active';QT('Goblin-Ohren');},1)]};}
  if(q.ears==='active'){const e=countItem('ear');if(e>=need)return{t:'Ha, die Goblins werden es sich zweimal überlegen! Hier, eine Rüstung aus der Waffenkammer.',b:[B('Ohren abgeben',()=>{removeItem('ear',need);q.ears='done';gainXP(800);give(genItem(pick(['helm','chest','legs','boots']),L+2,2));DONE('Goblin-Ohren');})]};
   return{t:`Du hast ${e}/${need} Goblin-Ohren. Nicht jeder Goblin lässt eins fallen, also bleib dran!`,b:[]};}
  return{t:'Dank dir ist die Straße wieder sicherer.',b:[]};}
 case'ragna':{const need=qd('draugr');
  if(!q.draugr){if(L<26)return{t:`Skål, Fremder. Die Draugr erheben sich aus ihren Hügelgräbern und bedrängen Frosthafen. Doch du bist erst Stufe ${L}. Komm wieder ab Stufe 26, dann reden wir.`,b:[]};
   return{t:`Du hast den Blick eines Kriegers. Die Draugr, untote Krieger aus alter Zeit, ziehen durch die Frostlande. Erschlage ${need} von ihnen, und ich gebe dir eine Rüstung aus der Schatzkammer meiner Ahnen.`,b:[B('Für Frosthafen!',()=>{if(G.platzQ&&!G.platzQ())return;q.draugr='active';q.draugrN=0;QT('Draugr-Plage');},1)]};}
  if(q.draugr==='active'){if(q.draugrN>=need)return{t:'Die Toten ruhen wieder. Nimm diese Rüstung, sie hat schon meinem Großvater das Leben gerettet.',b:[B('Belohnung nehmen',()=>{q.draugr='done';gainXP(2500);give(genItem(pick(SLOTS4),L+2,3,{set:'waechter'}));DONE('Draugr-Plage');})]};
   return{t:`${q.draugrN}/${need} Draugr erschlagen. Sie wandern zwischen den verschneiten Grabhügeln.`,b:[]};}
  return{t:'Frosthafen wird dich nicht vergessen. Skål!',b:[]};}
 case'sven':return{t:`Hah, ein Kunde! Du hast ${P.gold} Gold. Hier oben braucht man Kraft, und gute Ware!`,b:[]};
 case'brann':return{t:'Der Atem der Drachenwelpen brennt durch jede Rüstung. Lass mich deine Wunden versorgen, bevor du weiterziehst.',b:[B('Heile mich',()=>{P.hp=G.S.maxhp;P.poison=null;P.burn=null;G.toast('❤ Vollständig geheilt','#ef9a9a');}),]};
 case'greta':return{t:`Willkommen an meinem Stand! Du hast ${P.gold} Gold. Was darf es sein?`,b:[]};
 }
 return{t:pick(n.greet||['Sei gegrüßt.']),b:[]};};
G.npcDialog=function(n){(P.met||(P.met={}))[n.id]=1;G._talkN=n;const st0=curStep();const d=(st0&&n.id!=='aldric'&&(n.id===stepGiver(st0)||n.id===stepTurn(st0))&&!(isGuard(n)&&P.bounty>0)&&mainDialog(n))||(G.extraDialog&&G.extraDialog(n))||mainDialog(n)||npcDialog0(n);d.b=d.b||[];if(G.weckbar(n)&&typeof d.t==='string')d.t='*reibt sich verschlafen die Augen* '+d.t;sqDialog(n,d);if(G.services)G.services(n,d);const sh=SHOPS[n.id];if(sh&&G.shopOpen&&!G.shopOpen(n.id)&&!(isGuard(n)&&P.bounty>0)){d.b.push({l:`🔒 Laden geschlossen – geöffnet ${G.shopHoursTxt(n.id)}`,f:()=>G.toast(`🕰 Es ist ${WDAY[wday()]}, ${clockStr(G.dayInfo().t)} Uhr. ${n.short||n.name} verkauft ${G.shopHoursTxt(n.id)}.`,'#ffcc80',true),c:0});return d;}if(sh){d.b=d.b||[];if(sh.smith){d.b.unshift({l:'⚒ Schmiede: Umschmieden',f:()=>G.ui&&G.ui.openShop(n.id,'forge'),c:1});d.b.unshift({l:'⚔ Ausrüstung kaufen',f:()=>G.ui&&G.ui.openShop(n.id,'gear'),c:1});}d.b.unshift({l:'🛒 Handeln (Kaufen & Verkaufen)',f:()=>G.ui&&G.ui.openShop(n.id,'buy'),c:1});}return d;};


// ===================== Update =====================

// v20: Jeder Dungeon hat immer denselben Boss (gezielt farmbar), mit eigenen Angriffen, Dienern und Beute
const DBOSS={
 kristall:{name:'Kristallkoloss',base:'golem',abil:['slam','quake','summon'],minion:'icewitch',loot:[{k:'warhammer',name:'Kristallbrecher',f:'melee',ufx:{stun:.15},d:'15 % Betäubung'},{t:'amulet',name:'Herz aus Bergkristall',f:'res'}]},
 huegelgrab:{name:'Grabkönig Hrodgar',base:'draugr',abil:['combo','summon','leap'],minion:'skeleton',loot:[{k:'axe',name:'Hrodgars Bartaxt',f:'melee',ufx:{ls:.05},d:'5 % Lebensraub'},{set:'waechter',s:'helm',name:'Krone des Grabkönigs',k:'crown',f:'defp'}]},
 hut:{abil:['slam','summon','line'],minion:'skeleton',loot:[{k:'scythe',name:'Sense des Einsiedlers',f:'melee',ufx:{poison:1},d:'vergiftet'},{t:'amulet',name:'Bertolts Fluchamulett',f:'regen'}]},
 wolfden:{abil:['leap','summon','line'],minion:'wolf',loot:[{k:'dagger',name:'Graumähnes Reißzahn',f:'melee',ufx:{crit:6},d:'+6 % Krit'},{set:'waldlaeufer',s:'chest',name:'Pelz der Wolfsmutter',f:'spd'}]},
 cellar:{abil:['fire','volley','summon'],minion:'ghoul',loot:[{k:'tome_fire',name:'Malriks Brandfibel',f:'spell',ufx:{burn:1},d:'setzt in Brand'},{t:'ring',name:'Malriks Zunderring',f:'spell'}]},
 banditcave:{abil:['volley','combo','summon','line'],minion:'archer',loot:[{k:'sword',name:'Räuberfürst Falks Säbel',f:'melee',ufx:{crit:5},d:'+5 % Krit'},{k:'bow',name:'Räuberfürst Falks Bogen',f:'ranged',ufx:{crit:6},d:'+6 % Krit'},{k:'dagger',name:'Räuberfürst Falks Dolch',f:'melee',ufx:{poison:1},d:'vergiftet'}]},
 wtower:{abil:['volley','summon','quake'],minion:'zombie',loot:[{k:'tome_storm',name:'Grimeldas Sumpfgrimoire',f:'spell',ufx:{slow:1},d:'verlangsamt Gegner'},{set:'magier',s:'helm',name:'Grimeldas Hexenhut',f:'spell'}]},
 grotto:{abil:['combo','leap','line','summon'],minion:'orc',loot:[{k:'axe',name:'Brakkas Schädelspalter',f:'melee',ufx:{stun:.12},d:'12 % Betäubung'},{k:'warhammer',name:'Brakkas Kriegshammer',f:'melee',ufx:{stun:.15},d:'15 % Betäubung'}]},
 dwarf:{abil:['quake','slam','summon'],minion:'golem',loot:[{k:'warhammer',name:'Grimbarts Essenhammer',f:'melee',ufx:{burn:1},d:'setzt in Brand'},{set:'ritter',s:'helm',name:'Steinkrone Grimbarts',f:'hp'}]},
 mistgate:{abil:['volley','summon','leap','quake'],minion:'sucher',loot:[{k:'spear',name:'Stachel der Sucherkönigin',f:'melee',ufx:{poison:1,crit:4},d:'vergiftet, +4 % Krit'},{t:'amulet',name:'Herz des Schwarms',f:'crit'}]},
 cave:{name:'Spinnenmutter Ezzra',base:'spider',add:'spider',abil:['volley','summon','leap'],minion:'spider',loot:[{k:'dagger',name:'Ezzras Giftzahn',f:'melee',ufx:{poison:1},d:'vergiftet'},{k:'crossbow',name:'Ezzras Netzwerfer',f:'ranged',ufx:{slow:1},d:'verlangsamt Gegner'}]},
 mine:{name:'Erzkoloss Grollbart',base:'golem',add:'greydwarf',abil:['quake','slam','line'],minion:'greydwarf',loot:[{k:'mace',name:'Faust des Erzkolosses',f:'melee',ufx:{stun:.15},d:'15 % Betäubung'},{set:'ritter',s:'chest',name:'Erzpanzer Grollbarts',f:'hp'}]},
 icecave:{name:'Eishexe Hrimgerd',base:'icewitch',add:'frostslime',abil:['volley','quake','summon'],minion:'frostslime',loot:[{k:'tome_frost',name:'Hrimgerds Frostfibel',f:'spell',ufx:{slow:1},d:'verlangsamt Gegner'},{t:'ring',name:'Hrimgerds Eisherz',f:'res'}]},
 shrine:{name:'Glutdämon Azhrak',base:'imp',add:'lavaslime',abil:['inferno','volley','summon'],minion:'imp',loot:[{k:'flail',name:'Azhraks Glutflegel',f:'melee',ufx:{burn:1},d:'setzt in Brand'},{t:'amulet',name:'Azhraks Höllenauge',f:'crit'}]},
 pyramid:{name:'Pharao Setnakht',base:'mummy',add:'scorpion',abil:['summon','combo','quake'],minion:'scorpion',loot:[{k:'scythe',name:'Setnakhts Sichelklinge',f:'melee',ufx:{ls:.04},d:'4 % Lebensraub'},{set:'magier',s:'helm',name:'Maske des Pharaos',f:'spell'}]},
 abbey:{name:'Abt Mordrian, der Schattengeist',base:'wraith',add:'skeleton',abil:['volley','summon','line'],minion:'skeleton',loot:[{k:'tome_light',name:'Mordrians Totenbuch',f:'spell',ufx:{ls:.04},d:'4 % Lebensraub'},{k:'halberd',name:'Mordrians Kirchenhellebarde',f:'melee',ufx:{crit:5},d:'+5 % Krit'}]},
 witchhut:{name:'Hexenmutter Morgha',base:'witch',add:'zombie',abil:['volley','summon','fire'],minion:'zombie',loot:[{k:'tome_storm',name:'Morghas Kessel-Grimoire',f:'spell',ufx:{poison:1},d:'vergiftet'},{t:'ring',name:'Morghas Krötenring',f:'luck'}]}};
G.DBOSS=DBOSS;
// ---- v37: neue Boss-Angriffe, eigene Muster je Boss, Anti-Kiten
const NEWAB=new Set(['charge','blink','pull','cone','rain','spiral','cage','pools','snipe','web']);
Object.assign(ABN,{charge:'Ansturm!',blink:'Schattensprung!',pull:'Sog!',cone:'Odem!',rain:'Hagel von oben!',spiral:'Todesspirale!',cage:'Kein Entkommen!',pools:'Giftlachen!',snipe:'Gezielte Schüsse!',web:'Netzfalle!'});
const thm=m=>{const b=m.B.base||m.type,t=MT[b]||{};return FIREB.has(b)||m.boss==='dragon'||/imp|fire|lava|glut/.test(b)?{c:'255,120,20',burn:1,col:'#ff7a1a'}:t.chill||/ice|frost/.test(b)?{c:'150,220,255',chill:1,col:'#9fe3ff'}:m.B.poison||t.poison||/spider|slime|basilisk|witch|ghoul|scorp/.test(b)?{c:'140,230,60',poison:1,col:'#9cff3b'}:{c:'200,120,255',col:'#c77dff'};};
function bossTick(m,dt,d,isB){if(d>200&&d<700)m.farT=(m.farT||0)+dt;else m.farT=Math.max(0,(m.farT||0)-dt*2);if(isB&&m.boss!=='knut'&&!m.B.lite){if(!m.spd0)m.spd0=m.enraged?m.spd/1.2:m.spd;m.spd=m.spd0*(m.enraged?1.2:1)*(m.farT>1.2?1.4:1);}
 if(m.lpx!=null&&dt>0){const vx=(P.x-m.lpx)/dt,vy=(P.y-m.lpy)/dt;m.pvx=(m.pvx||0)*.8+vx*.2;m.pvy=(m.pvy||0)*.8+vy*.2;}m.lpx=P.x;m.lpy=P.y;
 if(m.pullT>0){m.pullT-=dt;const dx=m.x-P.x,dy=m.y-P.y,dd=Math.hypot(dx,dy)||1;if(dd>40){const sp=150*dt,nx=P.x+dx/dd*sp,ny=P.y+dy/dd*sp;if(canMove(nx,ny,9)){P.x=nx;P.y=ny;}}if(Math.random()<.5)G.parts.push({x:P.x+rnd(-14,14),y:P.y+rnd(-14,14),z:10,vx:dx/dd*120,vy:dy/dd*120,life:.35,c:'#b9a6ff'});}
 if(m.spT>0){m.spT-=dt;m.spC=(m.spC||0)-dt;if(m.spC<=0){m.spC=.11;m.spA=(m.spA||0)+.42;const th=m._th||(m._th=thm(m));for(let k=0;k<3;k++){const an=m.spA+k*2.094;shoot(m,Math.cos(an),Math.sin(an),{c:th.col,spd:175,kind:'orb',mul:.55,burn:th.burn,poison:th.poison,chill:th.chill});}}}
 if(m.poolQ&&m.poolQ.length){for(const q of m.poolQ){q.t-=dt;if(q.t<=0&&q.n>0){q.n--;q.t=.55;G.teles.push({x:q.x,y:q.y,r:q.r,t:.55,max:.55,dmg:m.dmg*.35,lvl:m.lvl,c:q.c,type:'magic',poison:q.poison,burn:q.burn,chill:q.chill,q:1});}}m.poolQ=m.poolQ.filter(q=>q.n>0);}
 if(m.snQ>0){m.snT=(m.snT||0)-dt;if(m.snT<=0){m.snT=.32;m.snQ--;const sp=420,dx=P.x-m.x,dy=P.y-m.y,tt=Math.hypot(dx,dy)/sp;const tx=P.x+(m.pvx||0)*tt*.9,ty=P.y+(m.pvy||0)*tt*.9;shoot(m,tx-m.x,ty-m.y,{c:'#ffe082',spd:sp,kind:'arrow',mul:.8});}}}
function bossDo(m,a,d){const th=m._th||(m._th=thm(m));let ux=(P.x-m.x)/(d||1),uy=(P.y-m.y)/(d||1);if(ABN[a])G.floats.push({x:m.x,y:m.y-m.r-30,t:ABN[a],c:'#ffe082',life:1.3});
 if(a==='charge'){{const tx=P.x+(m.pvx||0)*.45,ty=P.y+(m.pvy||0)*.45,dd2=Math.hypot(tx-m.x,ty-m.y)||1;ux=(tx-m.x)/dd2;uy=(ty-m.y)/dd2;d=dd2;}const L=Math.min(520,d+160);for(let i=0;i<14;i++){const dd=24+i*L/14;G.teles.push({x:m.x+ux*dd,y:m.y+uy*dd,r:30,t:.57+i*.02,max:.57+i*.02,dmg:m.dmg*1.45,lvl:m.lvl,c:'255,70,40',type:'phys',q:i>0});}m.st='charge';m.stT=.85;let lx=m.x+ux*L,ly=m.y+uy*L;for(let k=0;k<8&&!canMove(lx,ly,m.cr);k++){lx-=ux*40;ly-=uy*40;}m.lx=lx;m.ly=ly;m.sx0=m.x;m.sy0=m.y;sfx('horn');return;}
 if(a==='blink'){const mv=Math.hypot(m.pvx||0,m.pvy||0);let bx,by;if(mv>30){bx=P.x+(m.pvx/mv)*90;by=P.y+(m.pvy/mv)*90;}else{const an=Math.random()*6.283;bx=P.x+Math.cos(an)*90;by=P.y+Math.sin(an)*90;}if(canMove(bx,by,m.cr)){for(let i=0;i<14;i++)G.parts.push({x:m.x,y:m.y,z:20,vx:rnd(-90,90),vy:rnd(-90,90),life:.5,c:'#6a4a8a'});m.x=bx;m.y=by;}G.teles.push({x:P.x,y:P.y,r:62,t:.8,max:.8,dmg:m.dmg*1.3,lvl:m.lvl,c:'170,90,255',type:'magic'});return;}
 if(a==='pull'){m.pullT=1.2;G.teles.push({x:m.x,y:m.y,r:Math.max(120,m.r*3.4),t:1.45,max:1.45,dmg:m.dmg*1.35,lvl:m.lvl,c:'170,120,255',type:'magic',ring:1});return;}
 if(a==='cone'){const base=Math.atan2(uy,ux);for(let r=0;r<5;r++)for(let k=-2;k<=2;k++){const an=base+k*.2,dd=50+r*48;G.teles.push({x:m.x+Math.cos(an)*dd,y:m.y+Math.sin(an)*dd,r:28+r*4,t:.95,max:.95,dmg:m.dmg*1.15,lvl:m.lvl,c:th.c,type:'magic',burn:th.burn,poison:th.poison,chill:th.chill,q:!(r===0&&k===0)});}return;}
 if(a==='rain'){for(let i=0;i<9;i++){const an=Math.random()*6.283,rr=i?40+Math.random()*170:0,lead=i<3?.6:0;G.teles.push({x:P.x+(m.pvx||0)*lead+Math.cos(an)*rr,y:P.y+(m.pvy||0)*lead+Math.sin(an)*rr,r:44,t:.9+i*.11,max:.9+i*.11,dmg:m.dmg*1.05,lvl:m.lvl,c:th.c,type:'magic',burn:th.burn,poison:th.poison,chill:th.chill,q:i>0});}return;}
 if(a==='spiral'){m.spT=2.2;m.spC=0;m.abT=Math.max(m.abT,3.4);return;}
 if(a==='cage'){const gap=Math.random()*6.283,R0=125,cnt=18;for(let i=0;i<cnt;i++){const an=i/cnt*6.283;const da=Math.abs(((an-gap)+Math.PI*3)%(Math.PI*2)-Math.PI);if(da<.42)continue;G.teles.push({x:P.x+Math.cos(an)*R0,y:P.y+Math.sin(an)*R0,r:30,t:2.1,max:2.1,dmg:m.dmg*1.2,lvl:m.lvl,c:th.c,type:'magic',q:i>0});}G.teles.push({x:P.x,y:P.y,r:R0-18,t:1.7,max:1.7,dmg:m.dmg*1.5,lvl:m.lvl,c:'255,60,60',type:'magic',burn:th.burn,poison:th.poison,chill:th.chill});return;}
 if(a==='pools'){m.poolQ=m.poolQ||[];for(let i=0;i<4;i++){const an=Math.random()*6.283,rr=i?60+Math.random()*120:0;m.poolQ.push({x:P.x+Math.cos(an)*rr,y:P.y+Math.sin(an)*rr,r:52,t:.3+i*.25,n:8,c:th.c,poison:th.poison||(!th.burn&&!th.chill?1:0),burn:th.burn,chill:th.chill});}return;}
 if(a==='snipe'){m.snQ=m.enraged?5:3;m.snT=.45;return;}
 if(a==='web'){for(let i=0;i<5;i++){const an=Math.random()*6.283,rr=i?50+Math.random()*110:0;G.teles.push({x:P.x+Math.cos(an)*rr,y:P.y+Math.sin(an)*rr,r:56,t:.85+i*.12,max:.85+i*.12,dmg:m.dmg*.6,lvl:m.lvl,c:'230,230,230',type:'phys',root:1,q:i>0});}m.abT=Math.max(m.abT,2.2);return;}}
const BPAT={keiler:['charge','sweep','charge','quake'],fenris:['leap','blink','summon','combo'],slimeking:['pools','rain','summon','volley'],varg:['snipe','combo','summon','charge'],
 valdrik:['cage','spiral','blink','line','summon','rain'],severin:['charge','combo','cone','summon','sweep'],grukk:['rain','summon','combo','charge'],ursus:['charge','quake','sweep','combo'],
 arachna:['web','pools','volley','summon','leap'],bonelord:['summon','spiral','cage','line'],basiliskq:['cone','pools','volley','charge'],brokk:['quake','rain','charge','slam'],
 asterion:['charge','combo','charge','quake','sweep'],skoll:['blink','cone','leap','summon'],hrimthur:['quake','rain','cone','sweep'],darkknight:['combo','charge','cone','spiral','summon'],
 cerberus:['cone','leap','volley','charge','cone'],eldtree:['pull','rain','summon','quake','web'],schnitter:['blink','sweep','spiral','cage'],sandking:['cage','rain','summon','pull'],
 vampirelord:['blink','spiral','summon','pull','cone'],nebelalter:['blink','spiral','cage','charge','summon'],grimmholt:['snipe','rain','charge','summon','line'],morwenna:['spiral','cage','pools','summon','pull','volley'],
 'd:hut':['pools','charge','summon','slam'],'d:wolfden':['charge','combo','summon','leap'],'d:cellar':['fire','cone','rain','summon'],'d:banditcave':['snipe','volley','combo','summon','charge'],
 'd:grotto':['charge','combo','sweep','quake','summon'],'d:dwarf':['quake','rain','slam','charge','summon'],'d:mistgate':['blink','spiral','cage','summon','leap'],'d:cave':['web','pools','volley','summon','leap'],
 'd:mine':['quake','rain','charge','line'],'d:icecave':['volley','cone','quake','summon','cage'],'d:shrine':['inferno','cone','rain','summon','charge'],'d:pyramid':['cage','rain','summon','combo','pull'],
 'd:abbey':['blink','spiral','summon','line'],'d:witchhut':['volley','summon','fire','pools']};
const BPAT2={keiler:['charge','charge'],fenris:['charge','cone'],slimeking:['spiral'],varg:['rain','snipe'],valdrik:['pull','charge'],severin:['spiral','cage'],grukk:['snipe'],ursus:['pull','charge'],arachna:['spiral','pull'],bonelord:['rain','pull'],basiliskq:['spiral','cage'],brokk:['charge','cage'],asterion:['charge','cage'],skoll:['spiral','charge'],hrimthur:['cage','pull'],darkknight:['blink','cage'],cerberus:['spiral','pull'],eldtree:['cage','spiral'],schnitter:['pull','rain'],sandking:['spiral','charge'],vampirelord:['cage','rain'],nebelalter:['rain','pull'],grimmholt:['cage','blink'],morwenna:['blink','rain'],
 'd:hut':['pull'],'d:wolfden':['charge','blink'],'d:cellar':['spiral'],'d:banditcave':['rain'],'d:wtower':['quake','pools'],'d:grotto':['charge','pull'],'d:dwarf':['cage'],'d:mistgate':['pull','rain'],'d:cave':['spiral','pull'],'d:mine':['cage','charge'],'d:icecave':['spiral'],'d:shrine':['spiral','cage'],'d:pyramid':['spiral'],'d:abbey':['cage','pull'],'d:witchhut':['spiral','cage']};
for(const k in BPAT){if(k.startsWith('d:')){const D=DBOSS[k.slice(2)];if(D)D.abil=BPAT[k];}else if(BOSSES[k])BOSSES[k].abil=BPAT[k];}

function dungeonBoss(r){const dq=[...MSQ[3],...MSQ[4],...MSQ[9],...(MSQ[30]||[]),...(MSQ[32]||[])].find(st=>st.kind==='dungeon'&&st.room===r.id);const D0=DBOSS[r.id]||{};
 const base=dq?dq.base:(D0.base||(r.b&&r.b.def)||'skeleton'),add=dq?dq.add:(D0.add||base),name=dq?dq.name:(D0.name||null);
 const lvl=dq?Math.max(r.lvl+1,qd(dq.lv)):r.lvl+1;return{dq,base,add,name,lvl,def:D0};}
function enterRoom(r){if(r.id==='drachen'&&!P.frost&&P.main<7&&!G.dracheProbe){if(!(G._hzT>G.time)){G._hzT=G.time+5;G.toast('🔥 Glühende Hitze schlägt dir entgegen. Ohne das Frostherz vom Frostgipfel verbrennst du da drin.','#ff8a65',true);}P.y+=6;return;}if(P.riding){dismount(true);G.toast(`🐴 Du sitzt ab – ${P.mount.name} wartet draußen.`,'#e8d0a0');}G.mons=G.mons.filter(m=>m.boss==='dragon');G.proj=[];G.teles=[];G.room=r;P.x=(r.door.tx+.5)*TILE;P.y=(r.door.ty-.5)*TILE;P.prevX=null;P.fx=0;P.fy=-1;G.enterT=.7;sfx('door');
 if(r.id==='drachen'&&G.dracheRein){G.dracheRein(r);return;}
 if(r.dungeon){if(!r.long)for(const c of r.chests)if(c.opened&&Date.now()-c.at>240000)c.opened=false;const b=r.b;const ks=Object.keys(P.kills||{}).filter(k=>MT[k]&&!MT[k].passive);const dq=curStep(),qa=dq&&dq.kind==='dungeon'&&dq.room===r.id&&P.macc&&!P.mflag;const DB=dungeonBoss(r);let key=DB.add;const m=mkMini(DB.base,qa?qd(dq.lv):DB.lvl,(r.x0+r.w/2)*TILE,(r.y0+2.5)*TILE);if(DB.name)m.name=DB.name;m.maxhp=m.hp=Math.round(m.maxhp*1.15);Object.assign(m.B,{dboss:1,dk:r.id,abil:DB.def.abil||m.B.abil,minion:DB.def.minion||DB.add,loot:DB.def.loot||[]});if(qa){m.qkey=r.id;G.toast(dq.enter,'#ff8a65',true);}m.room=r.id;G.mons.push(m);
  (r.sp||[[3,5],[r.w-4,5],[Math.floor(r.w/2),7]]).forEach(([x,y],i)=>{const VL=DVAR[r.id]||[key],kk=i===0?key:VL[(i+Math.floor(Math.random()*VL.length))%VL.length];const k=mkMonster(MT[kk]?kk:key,r.lvl,(r.x0+x+.5)*TILE,(r.y0+y+.5)*TILE);k.room=r.id;k.passive=false;G.mons.push(k);});
  G.toast(r.multi?`☠ ${r.name}: ${m.name} wartet in der letzten Kammer. ${r.long?'Kämpfe dich Raum für Raum zu ihm durch.':'Der Weg führt durch mehrere Räume.'}`:`☠ ${r.name}: ${m.name} lauert hier!`,'#ff8a80',true);if(r.traps)for(const tr of r.traps){tr.cd=0;tr.snap=0;tr.open=0;tr.crum=0;}r._darts=[];r._rocks=[];G._dsafe={x:P.x,y:P.y};r.revM=1;if(r.long)G.dlEnter(r);sfx('aggro',{type:'boss'});}
 else G.toast('🚪 '+r.name,'#ffe9b0');}
function exitRoom(){const r=G.room;if(!r)return;G.mons=G.mons.filter(m=>m.room!==r.id);G.proj=[];G.teles=[];P.x=r.ent.x;P.y=r.ent.y;P.prevX=null;P.fy=1;G.room=null;G.enterT=.7;sfx('door');if(r.id==='drachen')placeElara();}
function openChest(c){const r=G.room,L=Math.max(1,P.level),D=G.D();c.opened=true;let qf=false;if(r&&r.b&&P.side)for(const k in SQ){const q=SQ[k],st=P.side[k];if(st&&st.st==='active'&&q.fetch===r.b.id)qf=true;if(st&&st.st==='active'&&q.fetch===r.b.id&&!st.got){st.got=true;sfx('quest');G.toast(`📜 Gefunden: ${q.item}! Bring es zu ${npcById(q.npc).short}.`,'#ffd54a',true);}}c.at=Date.now();sfx('chest');if(r&&!r.player&&!r.dungeon&&r.b&&!qf&&G.chestTheft)G.chestTheft(r);const gold=n=>{P.gold+=n;G.floats.push({x:P.x,y:P.y-40,t:`+${n} Gold`,c:'#ffd54a',life:1});G.invDirty=true;};
 switch(c.loot){
 case'dungeon':gold(rint(r.lvl*4,r.lvl*10));if(Math.random()<.75){const rar=rollRar(D.M);const it=lootItem(pick(ALLK),r.lvl+D.ilvl+1,rar,{src:r.name});give(it);if(rar>=3)G.toast(`${RAR[rar].n}er Fund!`,RAR[rar].c,true);}if(Math.random()<.5)give(mkStack('potion',1));break;
 case'keep':gold(120);give(lootItem(pick(ALLK),L+2,2));break;
 case'smith':gold(15);give(genItem('weapon',L+1,1));break;
 case'healer':give(mkStack('potion',2));break;
 case'bakery':give(mkStack('bread',4));break;
 case'tavern':gold(25);give(mkStack('bread',2));break;
 case'chapel':gold(30);give(mkStack('potion',1));break;
 case'guard':gold(20);give(genItem(pick(['helm','chest','legs','boots']),L,1));break;
 default:gold(rint(5,20));if(Math.random()<.5)give(mkStack(Math.random()<.5?'bread':'potion',1));if(Math.random()<.2)give(lootItem(pick(ALLK),L,1));}
 if(!r.dungeon)G.toast('Diese Truhe ist nun leer.','#ccc');else if(!r.long)G.toast('Die Truhe füllt sich nach einigen Minuten wieder.','#ccc');}
Object.assign(G,{enterRoom,exitRoom});
const ALLK=Object.keys(WKIND).concat(Object.keys(SETS),['ring','amulet']);
// ---- Ackerbau (wie Minecraft: nahe Wasser, wächst langsam in Stufen)
const CROPS={wheat:{n:'Weizen',grow:[40,70],col:'#e8c95a',yield:()=>[['wheat',rint(1,2)],['seed',Math.random()<.4?1:0]]},carrot:{n:'Karotten',grow:[35,60],col:'#ff8a1e',yield:()=>[['carrot',rint(1,2)]]},herb:{n:'Heilkraut',grow:[45,80],col:'#4ac04a',yield:()=>[['herb',rint(1,2)],['hseed',Math.random()<.35?1:0]]}};
// v21: Lebensmittel (Harke + Wasser ≤3 + Gießkanne), Blumen (überall, ohne Gießen), Bäume (Setzlinge)
CROPS.wheat.kind=CROPS.carrot.kind=CROPS.herb.kind='food';CROPS.wheat.shape='wheat';CROPS.carrot.shape='carrot';CROPS.herb.shape='herb';
const SEEDBACK=.33;CROPS.carrot.yield=()=>[['carrot',rint(1,2)],['carrot',0]];
for(const [id,n,ic,gr,shape,col,heal,sl] of FOODC)CROPS[id]={n,grow:gr,col,shape,kind:'food',yield:()=>[[id,id==='kuerbis'?1:rint(1,2)],['s_'+id,Math.random()<SEEDBACK?1:0]]};
for(const [id,n,ic,col] of FLOWC)CROPS['fl_'+id]={n,grow:[30,50],col,shape:'flower',kind:'flower',yield:()=>[['fl_'+id,1],['f_'+id,Math.random()<.5?1:0]]};
for(const [id,n,kind] of TREEC)CROPS['tr_'+id]={n:n+'-Setzling',grow:[300,420],col:'#5a8a3a',shape:'sapling',kind:'tree',tree:kind,yield:()=>[]};
G.CROPS=CROPS;const fk=(x,y)=>x*2048+y;G.farmAt=(x,y)=>G.farm.has(fk(x,y));G.fk=fk;
const SAATGUT=new Set([T.GRASS,T.GRASS2,T.DIRT,T.FLOWER,T.SWAMP,T.SAND,T.FIELD,T.SNOW,T.DGRASS,T.ASH,T.CROP,T.HERBS,T.TREE,T.PATH]);
const FARMABLE=[T.GRASS,T.GRASS2,T.DIRT,T.FLOWER,T.SWAMP,T.SAND,T.FIELD,T.SNOW];
function nearWater(tx,ty,r){r=r||3;for(let dy=-r;dy<=r;dy++)for(let dx=-r;dx<=r;dx++)if(tileAt(tx+dx,ty+dy)===T.WATER)return true;return false;}
const BADGROUND=new Set([T.WATER,T.LAVA,T.PATH,T.COBBLE,T.BRIDGE,T.ICE,T.FIELD,T.STONEF,T.WOOD,T.CARPET]);
const FLOWERGROUND=new Set([T.GRASS,T.GRASS2,T.DIRT,T.FLOWER,T.DGRASS,T.SNOW,T.SAND,T.SWAMP,T.BURNT]);
const heldTool=()=>{const it=P.inv[P.sel];return it&&STACK[it.id]&&STACK[it.id].tool||null;};G.heldTool=heldTool;
// Ackerfelder (T.FIELD) im Dorf gelten als schon gelockert und bewässert.
function plantable(tx,ty,c){if(tx>=WW)return false;const f=G.farm.get(fk(tx,ty)),C=CROPS[c];if(!C)return false;const t=tileAt(tx,ty);
 if(C.kind==='food'){if(t===T.FIELD)return !f;return !!(f&&f.c==null)&&nearWater(tx,ty,3);}
 if(f||BADGROUND.has(t)||!FLOWERGROUND.has(t))return false;
 if(C.kind==='tree'){if(inSafe((tx+.5)*TILE,(ty+.5)*TILE)&&vDist((tx+.5)*TILE,(ty+.5)*TILE)<RV-2)return false;for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){const q=tileAt(tx+dx,ty+dy);if(SOLIDS[q]||q===T.WATER||q===T.LAVA||G.farm.has(fk(tx+dx,ty+dy))&&(dx||dy)&&CROPS[G.farm.get(fk(tx+dx,ty+dy)).c]&&CROPS[G.farm.get(fk(tx+dx,ty+dy)).c].kind==='tree')return false;}}
 return true;}
const tillable=(tx,ty)=>tx<WW&&!G.farm.has(fk(tx,ty))&&FARMABLE.indexOf(tileAt(tx,ty))>=0&&tileAt(tx,ty)!==T.FIELD;
function seedSlot(){const it=P.inv[P.sel];if(it&&STACK[it.id]&&STACK[it.id].plant)return P.sel;for(const id of ['seed','carrot','hseed']){const i=P.inv.findIndex(s=>s&&s.id===id);if(i>=0)return i;}return -1;}
const seedCrop=()=>{const i=seedSlot();return i<0?null:STACK[P.inv[i].id].plant;};
// Aktion auf ein Feld (Klick/Tipp oder ⚔ mit Werkzeug). Ziel wird auf das 3×3 um den Spieler gelegt.
function tileUse(tx,ty,dry){const f=G.farm.get(fk(tx,ty)),tool=heldTool(),sc=seedCrop(),t=tileAt(tx,ty);
 if(tool==='axe'&&(t===T.TREE)){if(dry)return true;const ch=P.chopHits;if(STACK[P.inv[P.sel].id].pow&&ch&&ch.k===fk(tx,ty))ch.n++;return chopTree(tx,ty);}// Stahlaxt: jeder weitere Schlag zählt doppelt
 if(tool==='pick'&&t===T.ROCK&&tx<WW)return dry||mineRock(tx,ty);
 if(tool==='bench')return G.benchUse(tx,ty,dry);
 if(tool==='can'&&t===T.WATER)return dry||refillCan();
 if(f){if(f.c&&f.s>=3)return dry||harvest(f);if(tool==='can'&&f.c)return dry||waterCrop(f);if(f.c==null&&sc&&plantable(tx,ty,sc))return dry||plant(tx,ty);
  if(dry)return false;if(f.c==null){G.toast(sc&&CROPS[sc].kind!=='food'?'🌱 Blumen und Setzlinge brauchen keinen gelockerten Boden – setz sie auf Gras.':(nearWater(tx,ty,3)?'🌱 Gelockerter Boden – jetzt Lebensmittel-Saat auswählen und säen.':'💧 Zu weit vom Wasser (max. 3 Felder) – hier wächst nichts.'),'#a5d6a7');return true;}
  const C=CROPS[f.c];G.toast(C.kind==='food'&&!cropWet(f)?`💧 ${C.n} ist trocken – mit der Gießkanne gießen!`:`🌱 ${C.n} wächst noch (Stufe ${f.s+1}/4)`,'#a5d6a7');return true;}
 if(tool==='hoe'&&tillable(tx,ty))return dry||till(tx,ty);
 if(sc&&plantable(tx,ty,sc))return dry||plant(tx,ty);
 return false;}
G.tileUse=tileUse;
// ===== v21: Natur-Schicht (hohes Gras, Gestrüpp, Riesenbüsche, große Blumen) – deterministisch, einmal berechnet =====
// 1 hohes Gras (schlagbar, Samen) · 2 Gestrüpp (durchquerbar, bremst leicht) · 3 Riesenbusch (durchquerbar, Versteck) · 4 große Blume
let DECO=null;const DECOP={meadow:[.17,.012,.004,.018],forest:[.08,.075,.022,.01],dark:[.05,.085,.025,0],swamp:[.13,.04,.006,0],village:[.05,0,0,.01],mist:[.03,.035,.01,0],peaks:[.02,0,0,0]};
function buildDeco(){DECO=new Uint8Array(WW*H);for(let ty=1;ty<H-1;ty++)for(let tx=1;tx<WW-1;tx++){const t=map[ty*W+tx];if(t!==T.GRASS&&t!==T.GRASS2&&t!==T.DGRASS&&t!==T.FLOWER)continue;const pr=DECOP[biome(tx,ty)];if(!pr)continue;
  const cl=.55+G.noise(tx*.09+WSO*.13,ty*.09,31)*.9,r=G.h2(tx,ty,301+WSO);let nearT=0;if(pr[1]>.03)for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]])if(map[(ty+dy)*W+tx+dx]===T.TREE)nearT++;
  let v=0,acc=pr[2]*cl;if(r<acc)v=3;else if(r<(acc+=pr[1]*cl*(1+nearT*.6)))v=2;else if(r<(acc+=pr[3]*cl))v=4;else if(r<(acc+=pr[0]*cl*1.2))v=1;if(!v)continue;
  if(vDist((tx+.5)*TILE,(ty+.5)*TILE)<RV+1.5||townAt(tx,ty)||inCastle(tx,ty))continue;let road=false;for(let q4=0;q4<4;q4++){const dx=DX4[q4],dy=DY4[q4];const q=map[(ty+dy)*W+tx+dx];if(q===T.PATH||q===T.COBBLE||q===T.BRIDGE||q===T.DOOR)road=true;}if(road&&v!==1)continue;DECO[ty*WW+tx]=v;}}
const decoCut=new Map();
function decoAt(tx,ty){if(tx<0||ty<0||tx>=WW||ty>=H)return 0;if(!DECO)buildDeco();const v=DECO[ty*WW+tx];if(!v)return 0;if(decoCut.size&&decoCut.has(fk(tx,ty)))return 0;if(G.farm.has(fk(tx,ty)))return 0;return v;}
G.decoAt=decoAt;
// v38: Beerensträucher (außerhalb der Mauern), pflückbar, wachsen nach 2 Tagen nach
const berryBush=(tx,ty)=>decoAt(tx,ty)===3&&h2(tx,ty,480)<.4;
G.berryAt=(tx,ty)=>{if(!berryBush(tx,ty))return 0;const b=P&&P.berry;const k=fk(tx,ty);if(b&&b[k]&&b[k]>P.dayT)return 1;return 2;};
function pickBerry(t){const b=P.berry||(P.berry={});const k=fk(t.x,t.y);b[k]=P.dayT+DAYLEN*2;for(const q in b)if(b[q]<P.dayT)delete b[q];const n=rint(2,4);give(mkStack('beere',n));sfx('swish');G.toast(`🍒 ${n} Waldbeeren gepflückt`,'#ffb0b8');G.dirtyTile(t.x,t.y);for(let i=0;i<5;i++)G.parts.push({x:(t.x+.5)*TILE+rnd(-10,10),y:(t.y+.5)*TILE,z:14,vx:rnd(-40,40),vy:rnd(-40,10),life:.5,c:i%2?'#d8304a':'#5a9a3a'});}
// Gras schlagen: Chance auf Samen (wie in Minecraft)
function cutGrass(){const cx=P.x+P.fx*TILE*.8,cy=P.y+P.fy*TILE*.8;const tx0=Math.floor(cx/TILE),ty0=Math.floor(cy/TILE);let n=0;for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){const tx=tx0+dx,ty=ty0+dy;if(decoAt(tx,ty)!==1)continue;const wx=(tx+.5)*TILE,wy=(ty+.5)*TILE;if(Math.hypot(wx-cx,wy-cy)>TILE*1.25)continue;
  decoCut.set(fk(tx,ty),P.dayT+DAYLEN*2);n++;G.dirtyTile(tx,ty);for(let i=0;i<5;i++)G.parts.push({x:wx+rnd(-10,10),y:wy,z:10,vx:rnd(-50,50),vy:rnd(-50,20),life:.5,c:i%2?'#7cbf4a':'#a6d86a'});
  if(Math.random()<.11*(1+G.S.luck/200)){const r=Math.random(),id=r<.55?'seed':r<.7?'hseed':r<.85?'s_'+pick(FOODC)[0]:'f_'+pick(FLOWC)[0];dropGround(mkStack(id,1),wx,wy);}}
 if(n)sfx('swish');}
G.cutGrass=cutGrass;
// nachwachsendes Gras (selten geprüft, billig)
G.decoTick=()=>{if(P.berry){for(const k in P.berry)if(P.berry[k]<P.dayT){delete P.berry[k];const q=+k;G.dirtyTile(Math.floor(q/2048),q%2048);}}if(!decoCut.size)return;for(const [k,t] of decoCut)if(t<P.dayT){decoCut.delete(k);const tx=Math.floor(k/2048),ty=k%2048;G.dirtyTile(tx,ty);}};
// ===== v21: Baumarten (nicht immer derselbe Baum) & Holzfällen =====
const ptree=new Map(),MODS=new Map();
G.dirtyTile=(tx,ty)=>{for(const r of [G.R2D,G.R3D])if(r&&r.dirtyTile)try{r.dirtyTile(tx,ty);}catch(e){}};
const setTileMod=(tx,ty,t)=>{const k=ty*W+tx;if(!MODS.has(k))MODS.set(k,map[k]);map[k]=t;G.dirtyTile(tx,ty);};
// Bestände im Winterwald: weiches Rauschen über etwa 9 Felder, 0..1
G.hain=(tx,ty)=>{const x=tx/9,y=ty/9,a=Math.floor(x),b=Math.floor(y),w=t=>t*t*(3-2*t),u=w(x-a),v=w(y-b),q=(i,j)=>G.h2(a+i,b+j,913+WSO);return (q(0,0)*(1-u)+q(1,0)*u)*(1-v)+(q(0,1)*(1-u)+q(1,1)*u)*v;};
G.treeKind=(tx,ty)=>{const k=ptree.get(fk(tx,ty));if(k)return k;const b=biome(tx,ty),r=G.h2(tx,ty,11+WSO),r2=G.h2(tx,ty,77+WSO);if(b==='dune'||b==='desert'){let nw=false;for(let dy=-3;dy<=3&&!nw;dy++)for(let dx=-3;dx<=3;dx++)if(map[(ty+dy)*W+tx+dx]===T.WATER){nw=true;break;}if(nw||(SAH&&r2<.35))return 'palm';return 'acacia';}if(SAH&&b==='village')return 'palm';
 if(b==='peaks')return r2<.35?'spruce':'pine';if(b==='winter'){const n=G.hain(tx,ty);return n>.56?(r2<.72?'beech':r2<.86?'birch':'spruce'):n<.38?(r2<.70?'spruce':r2<.94?'pine':'beech'):r2<.46?'pine':r2<.70?'spruce':r2<.92?'beech':'birch';}if(b==='swamp')return r2<.18?'birch':r2<.42?'alder':'willow';if(b==='heath'||(MOR&&b==='village'))return r2<.22?'birch':r2<.55?'alder':'willow';if(b==='dark')return r>.45?(r2<.5?'spruce':'pine'):'dark';if(b==='ash'||b==='waste')return 'dry';
 if(b==='forest')return r>.4?(r2<.45?'spruce':'pine'):r2<.16?'birch':r2<.26?'maple':r2<.32?'giant':r2<.5?'beech':r2<.6?'linden':'oak';
 return r2<.13?'birch':r2<.19?'cherry':r2<.25?'maple':r2<.29?'giant':r2<.44?'beech':r2<.54?'linden':'oak';};
const TREEFROM={beech:'eiche',linden:'eiche',spruce:'kiefer',alder:'birke',oak:'eiche',giant:'eiche',birch:'birke',pine:'kiefer',willow:'weide',maple:'ahorn',cherry:'kirsche',dark:'kiefer',dry:'eiche'};
function chopTree(tx,ty){if(tx>=WW)return false;const k=fk(tx,ty);P.chopHits=P.chopHits&&P.chopHits.k===k?P.chopHits:{k,n:0};P.chopHits.n++;sfx('hit');P.sta=Math.max(0,P.sta-4);
 for(let i=0;i<5;i++)G.parts.push({x:(tx+.5)*TILE+rnd(-6,6),y:(ty+.6)*TILE,z:18,vx:rnd(-50,50),vy:rnd(-40,10),life:.5,c:'#8a6a3a'});
 const need=G.treeKind(tx,ty)==='giant'?5:3;if(P.chopHits.n<need){G.floats.push({x:(tx+.5)*TILE,y:ty*TILE-10,t:'🪓 '+P.chopHits.n+'/'+need,c:'#e8d0a0',life:.6});return true;}
 const kind=G.treeKind(tx,ty);P.chopHits=null;setTileMod(tx,ty,T.GRASS);ptree.delete(k);P.chopped=P.chopped||{};P.chopped[k]=[P.dayT+DAYLEN*3,kind];if(G.phBaum)G.phBaum(tx,ty,kind);else sfx('boom');G.dirtyTile(tx,ty);
 const wx=(tx+.5)*TILE,wy=(ty+.5)*TILE;give(mkStack('holz',rint(2,4)+(kind==='giant'?3:0)));if(Math.random()<.7)give(mkStack('stock',rint(1,3)));if(Math.random()<.12)give(mkStack('harz',1));if(Math.random()<.15)dropGround(mkStack('t_'+TREEFROM[kind],1),wx,wy+16);
 P.woodN=(P.woodN||0)+1;return true;}
function growTree(f){G.farm.delete(fk(f.tx,f.ty));const kind=CROPS[f.c].tree;setTileMod(f.tx,f.ty,T.TREE);ptree.set(fk(f.tx,f.ty),kind);P.ptrees=P.ptrees||{};P.ptrees[fk(f.tx,f.ty)]=kind;G.dirtyTile(f.tx,f.ty);G.toast(`🌳 Dein ${CROPS[f.c].n.replace('-Setzling','')} ist ausgewachsen!`,'#a5d6a7');}
// gefällte Bäume wachsen nach; gepflanzte Bäume bleiben (gespeichert in P)
// v38: Natur wird je Spielstand neu verteilt (Bäume, Blumen, Büsche) – Dörfer, Wege und Orte bleiben fest
let WSB=null,WSO=0;G._ws=0;
function wsPrep(){const t0=performance.now();const prot=new Uint8Array(W*H);const NAT=new Set([T.GRASS,T.GRASS2,T.TREE,T.FLOWER,T.DGRASS,T.SNOW,T.SWAMP,T.WATER,T.ROCK,T.SAND,T.MUSH,T.DEAD,T.ASH,T.BURNT,T.CACTUS,T.HERBS,T.STUMP,T.DIRT,T.LAVA,T.CLIFF,T.BONES]);
 const mark=(cx,cy,r)=>{for(let y=Math.max(0,cy-r);y<=Math.min(H-1,cy+r);y++){const o=y*W;for(let x=Math.max(0,cx-r);x<=Math.min(WW-1,cx+r);x++)prot[o+x]=1;}};
 for(let y=0;y<H;y++){const o=y*W;for(let x=0;x<WW;x++){if(!NAT.has(map[o+x]))mark(x,y,2);}}
 for(const b of BUILD)mark(Math.round(b.x+b.w/2),Math.round(b.y+b.h/2),Math.max(b.w,b.h)+3);
 for(const w of WAYS)mark(w.tx,w.ty,4);for(const c of OCH)mark(c.tx,c.ty,4);for(const p of POI)mark(p.tx,p.ty,4);for(const r of RUNES||[])mark(r.x,r.y,4);
 for(const o of [CAMP,RAUB,LEGION,BANDITS,CITADEL,HUNT,SCHWC,ASHVALE,LAIR,CRYPT,G.SUMMIT])if(o&&o.x!=null)mark(Math.round(o.x),Math.round(o.y),12);
 for(const t of TOWNS)mark(t.x,t.y,t.r+5);mark(VCX,VCY,CR+6);mark(Math.round((CASTLE.x0+CASTLE.x1)/2),Math.round((CASTLE.y0+CASTLE.y1)/2),Math.max(CASTLE.x1-CASTLE.x0,CASTLE.y1-CASTLE.y0)+8);
 for(const n of NPCS)mark(Math.floor(n.hx/TILE),Math.floor(n.hy/TILE),3);
 const FL=new Set([T.GRASS,T.GRASS2,T.TREE,T.FLOWER,T.DGRASS]);const idx=[];for(let y=1;y<H-1;y++){const o=y*W;for(let x=1;x<WW-1;x++){const k=o+x;if(!prot[k]&&FL.has(map[k]))idx.push(k);}}
 const n=idx.length,orig=new Uint8Array(n),dT=new Uint8Array(n),dF=new Uint8Array(n),gnd=new Uint8Array(n);
 const isT=new Uint8Array(W*H),isF=new Uint8Array(W*H);for(let y=0;y<H;y++){const o=y*W;for(let x=0;x<WW;x++){const t=map[o+x];if(t===T.TREE)isT[o+x]=1;else if(t===T.FLOWER)isF[o+x]=1;}}
 const R=3,A=(2*R+1)*(2*R+1);const sat=(arr)=>{const S=new Int32Array((WW+1)*(H+1));for(let y=0;y<H;y++){let row=0;const o=y*W;for(let x=0;x<WW;x++){row+=arr[o+x];S[(y+1)*(WW+1)+x+1]=S[y*(WW+1)+x+1]+row;}}return S;};const ST=sat(isT),SF=sat(isF);
 const box=(S,x,y)=>{const x0=Math.max(0,x-R),y0=Math.max(0,y-R),x1=Math.min(WW,x+R+1),y1=Math.min(H,y+R+1);return (S[y1*(WW+1)+x1]-S[y0*(WW+1)+x1]-S[y1*(WW+1)+x0]+S[y0*(WW+1)+x0])/A;};
 for(let i=0;i<n;i++){const k=idx[i],x=k%W,y=(k-x)/W;orig[i]=map[k];dT[i]=Math.round(box(ST,x,y)*255);dF[i]=Math.round(box(SF,x,y)*255);const t=map[k];gnd[i]=t===T.TREE||t===T.FLOWER?(biome(x,y)==='swamp'||biome(x,y)==='dark'?T.DGRASS:(h2(x,y,9)<.5?T.GRASS:T.GRASS2)):t;}
 WSB={idx,orig,dT,dF,gnd};G._wsPrepMs=Math.round(performance.now()-t0);}
function applyWS(seed){if(!seed&&!WSB&&!G._ws)return;if(!WSB)wsPrep();const {idx,orig,dT,dF,gnd}=WSB,n=idx.length;
 if(!seed){for(let i=0;i<n;i++)map[idx[i]]=orig[i];}
 else{const so=(seed%9973)+1;for(let i=0;i<n;i++){const k=idx[i],x=k%W,y=(k-x)/W;const dt=dT[i]/255,df=dF[i]/255;const cl=noise(x/5+so*.37,y/5-so*.21,so)*.9+.55;let t=gnd[i];if(h2(x+so,y,1301)<dt*cl)t=T.TREE;else if(h2(x,y+so,1302)<df*(.5+cl*.7))t=T.FLOWER;map[k]=t;}}
 WSO=seed?(seed%9973)+1:0;G._ws=seed||0;DECO=null;decoCut.clear();try{G.R2D&&G.R2D.flush&&G.R2D.flush();}catch(e){}try{G.R3D&&G.R3D.dispose&&G.R3D.dispose();}catch(e){}try{G.ui&&G.ui.mmRepaint&&G.ui.mmRepaint();}catch(e){}}
G.applyWS=applyWS;
function applyTrees(reset){if(reset){for(const [k,t] of MODS){map[k]=t;G.dirtyTile(k%W,Math.floor(k/W));}MODS.clear();ptree.clear();if((P.wseed||0)!==(G._ws||0))applyWS(P.wseed||0);}const ch=P.chopped||{},pt=P.ptrees||{};
 for(const k in pt){const tx=Math.floor(k/2048),ty=k%2048;if(map[ty*W+tx]!==T.TREE&&!SOLIDS[map[ty*W+tx]])setTileMod(tx,ty,T.TREE);ptree.set(+k,pt[k]);}
 for(const k in ch){const tx=Math.floor(k/2048),ty=k%2048;if(ch[k][0]<P.dayT){delete ch[k];if(map[ty*W+tx]===T.GRASS)setTileMod(tx,ty,T.TREE);}else if(map[ty*W+tx]===T.TREE)setTileMod(tx,ty,T.GRASS);}}
G.applyTrees=applyTrees;
// ===== Bergbau: Felsen abbauen =====
// Welches Erz in einem Felsen steckt, hängt nur vom Ort ab (Landschaft + fester Zufall), im Steinbruch ist es festgelegt.
const OREW={tief:'kohle4 kupfererz4 eisenerz2',waste:'kohle3 eisenerz4 kupfererz2 silbererz1',ash:'kohle2 eisenerz3 golderz2 glutstein1',winter:'eisenerz4 silbererz2 kohle2',peaks:'eisenerz3 silbererz3 golderz1 kohle1',
 desert:'kupfererz4 silbererz2 golderz1',dune:'kupfererz4 kohle2 eisenerz2',dark:'eisenerz4 silbererz2 golderz1 kohle1',mist:'eisenerz3 silbererz2 golderz2'};
for(const k in OREW)OREW[k]=OREW[k].split(' ').flatMap(q=>Array(+q.slice(-1)).fill(q.slice(0,-1)));
const ORESH=.36;// Anteil der Felsen mit Erz
function oreAt(tx,ty){if(tx<0||ty<0||tx>=WW||ty>=H)return null;const q=QORE.get(fk(tx,ty));if(q!==undefined)return q;if(h2(tx,ty,1901)>=ORESH||oldStone(tx,ty))return null;const L=OREW[biome(tx,ty)]||OREW.tief;return L[Math.floor(h2(tx,ty,1902)*L.length)%L.length];}
// Steinkreise und Steinmännchen bleiben stehen
function oldStone(tx,ty){return POI.some(p=>(p.kind==='stones'||p.kind==='cairn'||p.kind==='rune')&&Math.abs(p.tx-tx)<5&&Math.abs(p.ty-ty)<5);}
const ORECOL={kohle:'#26262b',kupfererz:'#c8703a',eisenerz:'#8a4a34',silbererz:'#d4dce6',golderz:'#f0b83a',glutstein:'#ff7a2a'};
// Läuft die Brücke an dieser Stelle in x-Richtung? Klar längere Seite zuerst, sonst die Richtung des ganzen Stücks, damit die Bohlen einheitlich liegen
let BRX=new Map();const istBr=(x,y)=>tileAt(x,y)===T.BRIDGE;
G.brueckeX=(x,y)=>{const k0=x+','+y;if(BRX.has(k0))return BRX.get(k0);
 // Stege von Schwarzwall hängen alle zusammen: dort zählt, in welche Richtung der Steg an dieser Stelle länger ist
 if(SEE&&SEE.art(x-SX,y-SY)===2){const l=(a,b)=>{let n=0;for(const v of [1,-1])for(let i=1;i<14;i++){const q=SEE.art(x+a*i*v-SX,y+b*i*v-SY);if(q!==2&&q!==3)break;n++;}return n;},v=l(1,0)>=l(0,1);BRX.set(k0,v);return v;}
 const c=[[x,y]],war=new Set([k0]);let x0=x,x1=x,y0=y,y1=y;for(let i=0;i<c.length&&i<400;i++)for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){const p=c[i][0]+dx,q=c[i][1]+dy,k=p+','+q;if(war.has(k)||!istBr(p,q))continue;war.add(k);c.push([p,q]);x0=Math.min(x0,p);x1=Math.max(x1,p);y0=Math.min(y0,q);y1=Math.max(y1,q);}
 const nass=(p,q)=>{const t=tileAt(p,q);return t===T.WATER||t===T.ICE||t===T.LAVA;},ganz=x1-x0!==y1-y0?x1-x0>y1-y0:!nass(x0-1,y)||!nass(x1+1,y);
 for(const [p,q] of c){const n=(dx,dy)=>{let k=0;for(const s of [1,-1])for(let i=1;i<9&&istBr(p+dx*i*s,q+dy*i*s);i++)k++;return k;},d=n(1,0)-n(0,1);BRX.set(p+','+q,Math.abs(d)>=6?d>0:ganz);}return BRX.get(k0);};
G.oreAt=oreAt;G.floorAt=(x,y)=>{const t=map[y*W+x];return t===T.ROCK&&QORE.has(fk(x,y))?QFLOOR:t;};// Boden unter den Felsen im Steinbruch
G.ORECOL=ORECOL;
const rockGround=(x,y)=>{if(QORE.has(fk(x,y)))return QFLOOR;const b=biome(x,y);return b==='winter'?T.SNOW:b==='swamp'?T.SWAMP:b==='dark'||b==='mist'||b==='heath'?T.DGRASS:b==='desert'||b==='dune'?T.SAND:b==='waste'||b==='peaks'?T.DIRT:b==='ash'?T.ASH:T.GRASS;};
function mineRock(tx,ty){if(oldStone(tx,ty)){G.toast('Diese Steine sind uralt. Die lässt du lieber stehen.','#ffcc80');return true;}
 const k=fk(tx,ty),ore=oreAt(tx,ty),wx=(tx+.5)*TILE,wy=(ty+.5)*TILE;P.mineHits=P.mineHits&&P.mineHits.k===k?P.mineHits:{k,n:0};P.mineHits.n++;sfx('hit');P.sta=Math.max(0,P.sta-4);
 const chip=(n,v)=>{for(let i=0;i<n;i++)G.parts.push({x:wx+rnd(-8,8),y:wy+rnd(-2,8),z:12,vx:rnd(-v,v),vy:rnd(-v,v),vz:rnd(60,170),g:1,life:rnd(.5,.9),c:ore&&i%2?ORECOL[ore]:i%3?'#8a8780':'#5e5c58'});};chip(6,60);
 const need=(ore?/silber|gold|glut/.test(ore)?6:5:4)-((STACK[(P.inv[P.sel]||{}).id]||{}).pow||0);if(P.mineHits.n<need){G.floats.push({x:wx,y:ty*TILE-10,t:'⛏️ '+P.mineHits.n+'/'+need,c:'#e0dcd0',life:.6});return true;}
 P.mineHits=null;setTileMod(tx,ty,rockGround(tx,ty));(P.mined||(P.mined={}))[k]=P.dayT+DAYLEN*(QORE.has(k)?2:4);chip(14,95);sfx('boom');P.onRock=false;
 give(mkStack('stein',rint(1,3)+(ore?0:1)));if(ore)give(mkStack(ore,ore==='glutstein'?1:rint(2,3)));P.mineN=(P.mineN||0)+1;return true;}
// Abgebaute Felsen kommen nach ein paar Tagen wieder, aber nie unter dem Spieler, auf Beeten oder unter Aufgestelltem
function applyMined(reset){const M=P.mined;if(!M)return;for(const k in M){const tx=Math.floor(k/2048),ty=k%2048,i=ty*W+tx;if(reset&&map[i]!==T.ROCK){delete M[k];continue;}
  if(M[k]>=P.dayT){if(map[i]===T.ROCK)setTileMod(tx,ty,rockGround(tx,ty));continue;}
  const mh=G.HORSES&&P.mount,nah=o=>o&&!G.room&&Math.hypot(o.x/TILE-tx-.5,o.y/TILE-ty-.5)<3;
  if(nah(P)||nah(mh)||G.farm.has(+k)||VDS[i]||(VIDX.get(vchunk(tx,ty))||[]).some(it=>decoFoot(it.i,it.x,it.y).some(([a,b])=>a===tx&&b===ty))){M[k]=P.dayT+60;if(map[i]===T.ROCK)setTileMod(tx,ty,rockGround(tx,ty));continue;}
  delete M[k];if(map[i]!==T.ROCK)setTileMod(tx,ty,T.ROCK);}}
G.applyMined=applyMined;
// Einmaliger Hinweis am ersten Erzfelsen, solange man noch keine Spitzhacke hat
G.oreTip=()=>{if(P.oreTip||G.room||P.dead)return;if(P.inv.some(s=>s&&STACK[s.id]&&STACK[s.id].tool==='pick')){P.oreTip=1;return;}const px=Math.floor(P.x/TILE),py=Math.floor(P.y/TILE);
 for(let dy=-2;dy<=2;dy++)for(let dx=-2;dx<=2;dx++){const x=px+dx,y=py+dy,o=tileAt(x,y)===T.ROCK&&oreAt(x,y);if(o){P.oreTip=1;G.toast(`⛏️ In diesem Felsen steckt ${STACK[o].name}. Mit einer Spitzhacke baust du es ab, die gibt es in der Schmiede.`,'#ffe082',true);return;}}};
G.tapTile=(tx,ty)=>{if(G.room||P.dead)return false;if(Math.hypot(tx+.5-P.x/TILE,ty+.5-P.y/TILE)>4.6)return false;const px=Math.floor(P.x/TILE),py=Math.floor(P.y/TILE);if(Math.max(Math.abs(tx-px),Math.abs(ty-py))>1){const c=[];for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++)c.push([px+dx,py+dy]);c.sort((a,b)=>Math.hypot(a[0]-tx,a[1]-ty)-Math.hypot(b[0]-tx,b[1]-ty));const ok=c.find(([x,y])=>tileUse(x,y,true));if(!ok)return false;tx=ok[0];ty=ok[1];}return !!tileUse(tx,ty,false);};
// ⚔ mit Werkzeug in der Hand: Feld direkt vor dem Spieler (oder das beste im 3×3)
G.toolSwing=()=>{const px=Math.floor(P.x/TILE),py=Math.floor(P.y/TILE),fx=Math.floor((P.x+P.fx*TILE*.9)/TILE),fy=Math.floor((P.y+P.fy*TILE*.9)/TILE);P.swing=.22;if(tileUse(fx,fy,true))return tileUse(fx,fy,false);for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++)if(tileUse(px+dx,py+dy,true))return tileUse(px+dx,py+dy,false);const tl=heldTool();{let fels=false;for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++)if(tileAt(px+dx,py+dy)===T.ROCK)fels=true;if(tl==='axe'&&fels){warn('Für Felsen brauchst du eine Spitzhacke');return false;}}warn(tl==='axe'?'Kein Baum in Reichweite':tl==='pick'?'Kein Felsen in Reichweite':tl==='can'?'Nichts zu gießen':tl==='bench'?'Hier ist kein Platz':'Hier lässt sich nichts umgraben');return false;};
const cropWet=f=>tileAt(f.tx,f.ty)===T.FIELD||(f.wet||0)>P.dayT;G.cropWet=cropWet;
function till(tx,ty){G.farm.set(fk(tx,ty),{tx,ty,c:null,s:-1,t:0,wet:0});sfx('plant');for(let i=0;i<5;i++)G.parts.push({x:(tx+.5)*TILE+rnd(-8,8),y:(ty+.5)*TILE,z:6,vx:rnd(-30,30),vy:rnd(-30,10),life:.4,c:'#6a4a2a'});if(!nearWater(tx,ty,3))G.toast('⛏ Gelockert – aber hier ist kein Wasser in der Nähe (max. 3 Felder). Lebensmittel wachsen hier nicht.','#ffcc80');return true;}
function refillCan(){const it=P.inv[P.sel];it.wc=25;G.invDirty=true;sfx('splash');G.toast('🚿 Gießkanne aufgefüllt (25 Güsse)','#90caf9');return true;}
function waterCrop(f){const it=P.inv[P.sel];if(it.wc==null)it.wc=25;if(it.wc<=0){G.toast('🚿 Die Gießkanne ist leer – fülle sie am Wasser auf.','#90caf9');return true;}if(CROPS[f.c].kind!=='food'){G.toast('🌸 Das braucht kein Wasser.','#a5d6a7');return true;}
 let n=0;for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){const q=G.farm.get(fk(f.tx+dx,f.ty+dy));if(q&&q.c&&CROPS[q.c].kind==='food'&&!cropWet(q)&&it.wc>0&&(dx===0&&dy===0||n<8)){q.wet=P.dayT+DAYLEN;it.wc--;n++;}}if(!n){G.toast('💧 Schon gegossen.','#90caf9');return true;}
 for(let i=0;i<8;i++)G.parts.push({x:(f.tx+.5)*TILE+rnd(-14,14),y:(f.ty+.5)*TILE-10,z:16,vx:rnd(-10,10),vy:rnd(10,40),life:.5,c:'#7ec8ff'});sfx('splash');G.invDirty=true;return true;}
function plant(tx,ty){const i=seedSlot();if(i<0)return;const it=P.inv[i];const c=STACK[it.id].plant;const old=G.farm.get(fk(tx,ty));G.farm.set(fk(tx,ty),{tx,ty,c,s:0,t:rnd(...CROPS[c].grow),wet:old&&old.wet||0});it.count--;if(it.count<=0)P.inv[i]=null;G.invDirty=true;sfx('plant');const C=CROPS[c];G.toast(C.kind==='food'&&tileAt(tx,ty)!==T.FIELD?`🌱 ${C.n} gesät – jetzt mit der Gießkanne gießen!`:`🌱 ${C.n} gepflanzt`,'#a5d6a7');return true;}
function harvest(f){const C=CROPS[f.c];if(C.kind==='food'&&tileAt(f.tx,f.ty)!==T.FIELD)G.farm.set(fk(f.tx,f.ty),{tx:f.tx,ty:f.ty,c:null,s:-1,t:0,wet:f.wet||0});else G.farm.delete(fk(f.tx,f.ty));sfx('pickup');for(const [id,n] of C.yield())if(n>0)give(mkStack(id,n));return true;}
// ---- Wegschreine
G.travel=function(id){const w=WAYS.find(q=>q.id===id);if(!w||!P.ways[id])return;if(G.room)exitRoom();G.mons=G.mons.filter(m=>m.boss==='dragon');G.proj=[];G.teles=[];P.x=(w.tx+.5)*TILE;P.y=(w.ty+1.6)*TILE;P.fy=1;sfx('quest');G.toast('✨ Gereist nach '+w.name,'#b388ff',true);};
function act(){const t=target();if(!t)return;if(G.extraAct&&G.extraAct(t))return;if(t.k==='npc'){G.ui&&G.ui.openDialog(t.n);return;}
 if(t.k==='door'){enterRoom(t.b.room);return;}if(t.k==='exit'){exitRoom();return;}if(t.k==='chest'){openChest(t.c);return;}
 if(t.k==='way'){G.ui&&G.ui.openTravel&&G.ui.openTravel();return;}
 if(t.k==='soil'){tileUse(t.tx,t.ty,false);return;}
 if(t.k==='crop'){tileUse(t.f.tx,t.f.ty,false);}}
// ===== Umgebung: Nur was in der Nähe ist, wird jedes Bild angefasst =====
// G.nah('NPCS') = Einträge der Liste G.NPCS (BUILD, OCH, HORSES, CATS ...) rings um den Spieler, in derselben Reihenfolge. Neu gesucht wird alle 0,4 s, nach 6 Feldern Weg oder wenn die Liste sich ändert.
// Der Umkreis ist immer größer als die Sichtweite. Nur für Dinge benutzen, die fern ohnehin nichts bewirken
const NAH={};let nahUhr=0;
G.nahR=()=>{const rd=G.settings.rd;return Math.max(64,(rd==='0'?160:+rd||0)+18);};
G.nah=name=>{const L=G[name];if(!L||!P)return[];const x=P.x/TILE,y=P.y/TILE,R=G.nahR();let c=NAH[name];
 if(c&&c.L===L&&c.n===L.length&&c.R===R&&nahUhr-c.t<.4&&Math.abs(x-c.x)<6&&Math.abs(y-c.y)<6)return c.l;
 const l=[];for(const e of L){const ex=e.w!=null&&e.x!=null?e.x+e.w/2:e.tx!=null&&name!=='NPCS'?e.tx:e.x/TILE,ey=e.w!=null&&e.x!=null?e.y+e.h/2:e.tx!=null&&name!=='NPCS'?e.ty:e.y/TILE;if(Math.abs(ex-x)<R+6&&Math.abs(ey-y)<R+6)l.push(e);}
 NAH[name]={L,n:L.length,R,t:nahUhr,x,y,l};return l;};
function target(){let best=null,bd=52;
 if(G.room){const r=G.room;for(const c of r.chests){if(c.opened)continue;const d=Math.hypot((c.tx+.5)*TILE-P.x,(c.ty+.5)*TILE-P.y);if(d<bd){bd=d;best={k:'chest',c};}}const dd=Math.hypot((r.door.tx+.5)*TILE-P.x,(r.door.ty+.5)*TILE-P.y);if(dd<bd){bd=dd;best={k:'exit',r};}return G.extraTarget?G.extraTarget(best,bd):best;}
 for(const n of G.nah('NPCS')){const d=Math.hypot(n.x-P.x,n.y-P.y);if(d<bd&&G.npcVisible(n)){bd=d;best={k:'npc',n};}}
 for(const w of WAYS){const d=Math.hypot((w.tx+.5)*TILE-P.x,(w.ty+.5)*TILE-P.y);if(d<bd){bd=d;best={k:'way',w};}}
 const ptx=Math.floor(P.x/TILE),pty=Math.floor(P.y/TILE);for(let dy=-2;dy<=2;dy++)for(let dx=-2;dx<=2;dx++){const f=G.farm.get(fk(ptx+dx,pty+dy));if(!f)continue;const d=Math.hypot((f.tx+.5)*TILE-P.x,(f.ty+.5)*TILE-P.y)-(f.s>=3?6:0);if(d<Math.min(bd,44)){bd=d;best={k:'crop',f};}}
 const mt=G.mouseTile;if(mt&&Math.hypot(mt.x+.5-P.x/TILE,mt.y+.5-P.y/TILE)<3.6){const f=G.farm.get(fk(mt.x,mt.y));if(f)return{k:'crop',f};const hs=P.inv[P.sel];if(hs&&STACK[hs.id]&&(STACK[hs.id].plant||STACK[hs.id].tool)&&tileUse(mt.x,mt.y,true))return{k:'soil',tx:mt.x,ty:mt.y};}
 if((!best||(best.k==='crop'&&best.f.s<3))&&seedSlot()>=0&&!G.mouseTile){const ftx=Math.floor((P.x+P.fx*30)/TILE),fty=Math.floor((P.y+P.fy*30)/TILE);const c=[[ftx,fty],[ptx,pty]];for(const [x,y] of c)if(tileUse(x,y,true)){best={k:'soil',tx:x,ty:y};break;}}
 for(const b of G.nah('BUILD')){if(!b.room)continue;const d=Math.hypot((b.door.tx+.5)*TILE-P.x,(b.y+b.h+.25)*TILE-P.y);if(d<Math.min(bd,46)){bd=d;best={k:'door',b};}}return G.extraTarget?G.extraTarget(best,bd):best;}
G.targetPos=t=>t.k==='npc'?{x:t.n.x,y:t.n.y}:t.k==='crop'?{x:(t.f.tx+.5)*TILE,y:(t.f.ty+.5)*TILE}:t.k==='soil'?{x:(t.tx+.5)*TILE,y:(t.ty+.5)*TILE}:t.k==='way'?{x:(t.w.tx+.5)*TILE,y:(t.w.ty+.5)*TILE}:t.k==='door'?{x:(t.b.door.tx+.5)*TILE,y:(t.b.y+t.b.h+.2)*TILE}:t.k==='chest'?{x:(t.c.tx+.5)*TILE,y:(t.c.ty+.5)*TILE}:{x:(t.r.door.tx+.5)*TILE,y:(t.r.door.ty+.3)*TILE};
G.targetLabel=t=>t.k==='npc'?['💬','Reden']:t.k==='crop'?(t.f.c==null?(seedCrop()?['🌱','Säen']:['🟫','Feld']):t.f.s>=3?['🌾','Ernten']:heldTool()==='can'&&!cropWet(t.f)?['🚿','Gießen']:CROPS[t.f.c].kind==='food'&&!cropWet(t.f)?['💧','Trocken']:['⏳',`${t.f.s+1}/4`]):t.k==='soil'?(heldTool()==='hoe'?['⛏️','Umgraben']:heldTool()==='axe'?['🪓','Fällen']:heldTool()==='pick'?['⛏️','Abbauen']:heldTool()==='can'?['🚿','Auffüllen']:['🌱','Pflanzen']):t.k==='way'?['✨','Reisen']:t.k==='door'?['🚪','Betreten']:t.k==='chest'?['🧰','Öffnen']:['🚪','Verlassen'];
Object.assign(G,{act,target});
const DAYLEN=720;
G.dayInfo=()=>{const t=((G.P&&G.P.dayT)||0)%DAYLEN,n=Math.floor(((G.P&&G.P.dayT)||0)/DAYLEN);let L;if(t<470)L=1;else if(t<530)L=1-(t-470)/60*.78;else if(t<680)L=.22;else L=.22+(t-680)/40*.78;
 return{t,n,light:clamp(L,.22,1),night:t>=505&&t<700,dusk:t>=440&&t<540,full:h2(n,7,777)<.1,sunA:(t/DAYLEN)};};
// Sehr kurze, weiche Zeitlupe (echte Zeit .24 s, nie langsamer als 45 %, das Bild steht nie). ui.js schickt jeden Zeitschritt durch G.lupe
let luT=null;G.zeitlupe=()=>{if(G.settings.lupe!=='0'&&luT==null)luT=0;};G.lupe=dt=>{if(luT==null)return dt;luT+=dt;const u=luT/.24;if(u>=1){luT=null;return dt;}const s=Math.sin(u*Math.PI);return dt*(1-.55*s*s);};
G.shake=0;G.cpV=0;G.camPunch=(k)=>{if(G.settings&&G.settings.punch==='0')return;G.cpT=0;G.cpK=k||1;};G.addShake=a=>{if(G.settings&&G.settings.shake===false)return;G.shake=Math.min(1,(G.shake||0)+a);};
// Ein Schritt im Tageslauf einer Figur; dn = Abstand zum Spieler
function npcZug(n,dt,dn){n.anim+=dt;if(dn<110&&!n.lie&&!n.sit){const l=dn||1;n.fx=(P.x-n.x)/l;n.fy=(P.y-n.y)/l;}
  if(n.id==='elara')return;if((n.id==='brynja'||n.id==='eira')&&allyTick(n,dt))return;if(G.crimeTick(n,dt,dn))return;if(G.routine&&G.routine(n,dt,dn))return;if(n.id==='aldric'||n.lord&&!JOBS[n.id]){n.moving=false;return;}if(dn<TILE*40)npcTick(n,dt,dn);else n.moving=false;}
// Figuren in der Nähe jedes Bild, alle anderen reihum (je Bild 8) mit der seither vergangenen Zeit: Ihr Tageslauf geht auch in der Ferne weiter, kostet aber gleich viel, egal wie viele es gibt.
// Wer länger nicht dran war und jetzt in die Nähe kommt, wird zuerst dorthin gesetzt, wo er um diese Zeit sein soll
let npcNr=0,npcBild=0,helfer=[],helferN=-1;
function npcAlle(dt){npcBild++;const jetzt=G.time,seit=n=>n._zt==null||n._zt>jetzt?0:jetzt-n._zt;
 const zug=n=>{const s=seit(n),dn=Math.hypot(P.x-n.x,P.y-n.y);if(s>3){n._ft=0;npcZug(n,Math.min(s,5),1e9);}n._zt=jetzt;n._zb=npcBild;npcZug(n,dt,s>3?Math.hypot(P.x-n.x,P.y-n.y):dn);};
 for(const n of G.nah('NPCS'))zug(n);if(helferN!==NPCS.length){helferN=NPCS.length;helfer=NPCS.filter(n=>n.id==='brynja'||n.id==='eira');}for(const n of helfer)if(n._zb!==npcBild)zug(n);
 for(let i=Math.min(8,NPCS.length);i>0;i--){const n=NPCS[npcNr=(npcNr+1)%NPCS.length];if(n._zb===npcBild)continue;const s=Math.min(5,seit(n));n._zt=jetzt;n._zb=npcBild;npcZug(n,s||dt,Math.hypot(P.x-n.x,P.y-n.y));}}
G.update=function(dt){G.shake=Math.max(0,(G.shake||0)-dt*2.4);if(G.cpT!=null){G.cpT+=dt;const t=G.cpT,u=t<.09?t/.09:Math.max(0,1-(t-.09)/.42);G.cpV=u*u*(3-2*u);if(G.cpV<=0&&t>.1){G.cpT=null;G.cpV=0;}}if(P&&!P.dead){const st=P.stats||(P.stats={});st.time=(st.time||0)+dt;}P=G.P;G.time+=dt;nahUhr+=dt;P.dayT=(P.dayT||0)+dt;G.mailTick&&G.mailTick(dt);sheepTick(dt);G.v57Tick&&G.v57Tick(dt);G.v58Frame&&G.v58Frame(dt);G.compTick&&G.compTick(dt);G.v57Spark&&G.v57Spark(dt);if(!G._stegOK&&G.v57Steg){G._stegOK=1;G.v57Steg();}if(P.eq&&(P.eq.ring2||P.eq.amulet2))G.xslotCheck();if(G.parts&&!G.parts._pp){const pa=G.parts;pa._pp=1;pa.push=function(...x){const r=+G.settings.parts||1;if(r<1&&Math.random()>r)return this.length;return Array.prototype.push.apply(this,x);};}{const di=G.dayInfo();if(di.night!==G._wasNight){if(di.night){G.toast(di.full?'🌕 Vollmond! Werwölfe streifen umher …':'🌙 Die Nacht bricht herein. Untote erheben sich.','#b3c7ff',true);sfx('horn');}else if(G._wasNight!=null)G.toast('🌅 Der Morgen graut.','#ffe0a0');G._wasNight=di.night;}}const S=G.S=calc();if(P.hp>S.maxhp)P.hp=S.maxhp;
 let mx=G.input.x,my=G.input.y;
 if(P.drunk>0){const d0=P.drunk;P.drunk=Math.max(0,P.drunk-dt/20);if(d0>=3&&P.drunk<3){G.toast('🙂 Du bist wieder einigermaßen nüchtern.','#c8e6c9');G.S=calc();}else if(Math.floor(d0)!==Math.floor(P.drunk))G.S=calc();
  if(P.drunk>=3){const amp=Math.min(1.05,.38+(P.drunk-3)*.1),a=Math.sin(G.time*1.6)*amp+Math.sin(G.time*3.7+1)*amp*.35;if(Math.hypot(mx,my)>.05){const c=Math.cos(a),s2=Math.sin(a);const nx=mx*c-my*s2,ny=mx*s2+my*c;mx=nx;my=ny;}else if(P.drunk>=6&&!P.dead){const w=Math.sin(G.time*.9)*.22;mx=Math.cos(G.time*.7)*w;my=Math.sin(G.time*1.1)*w;}}}
 if(G.phLauf){const v=G.phLauf(mx,my,dt);mx=v.x;my=v.y;}const len=Math.hypot(mx,my);P.moving=false;
 P.dodgeCd-=dt;if(P.rolleWill&&P.dodgeCd<=0)dodge();if(P.schutzT>0)P.schutzT-=dt;if(P.erhT>0)P.erhT-=dt;if(P.invT>0)P.invT-=dt;if(P.secondT>0)P.secondT-=dt;
 {const ptx=Math.floor(P.x/TILE),pty=Math.floor(P.y/TILE),ct=tileAt(ptx,pty);const wasC=P.climb;P.onLedge=ct===T.LEDGE&&P.z<=1;P.onRock=ct===T.ROCK&&P.z<=1&&lowRock(ptx,pty);P.climb=ct===T.CLIMB;
  if(P.climb&&!wasC){P.climbFrom={x:P.prevX||P.x,y:P.prevY||P.y};G.tip('🧗 Beim Klettern sinkt deine Ausdauer – ist sie leer, rutschst du ab.','climb');}
  if(P.climb&&!P.dead){P.sta-=9*dt;P.staT=.6;if(P.sta<=0){P.sta=0;const f=P.climbFrom||{x:P.x,y:P.y};P.x=f.x;P.y=f.y;P.climb=false;const dmg=Math.round(G.S.maxhp*.15);P.hp=Math.max(1,P.hp-dmg);P.hurtT=.4;G.floats.push({x:P.x,y:P.y-34,t:'Abgerutscht! -'+dmg,c:'#ff8a80',life:1});sfx('hurt');}}
  P.sprint=!!(G.sprintHeld&&len>.15&&!P.climb&&P.sta>4&&!P.dead&&P.dodgeT<=0);if(P.sprint){P.sta-=9*dt*(G.S.staMul||1);P.staT=.5;if(Math.random()<.25)G.parts.push({x:P.x+rnd(-5,5),y:P.y+8,z:2,vx:-mx*30,vy:-my*30,life:.3,c:'#d8c8a0'});}
  if(P.z>0||P.vz>0){P.vz-=980*dt;P.z+=P.vz*dt;if(P.z<=0){P.z=0;P.vz=0;if(P.landSfx){sfx('step');P.landSfx=false;}}}
  if(!P.climb&&!P.onLedge&&!P.onRock&&P.z<=0&&!G.noclip&&tileAt(Math.floor(P.x/TILE),Math.floor(P.y/TILE))!==T.LEDGE&&solidPP(P.x,P.y)){const f=P.prevX!=null&&P.prevRoom===(G.room?G.room.id:null)&&Math.hypot(P.prevX-P.x,P.prevY-P.y)<TILE*1.5?{x:P.prevX,y:P.prevY}:null;if(f&&!solidPP(f.x,f.y)){P.x=f.x;P.y=f.y;}else{const rr=G.room;let done=0;for(let rad=6;rad<=TILE*3&&!done;rad+=6)for(let a=0;a<16&&!done;a++){const x=P.x+Math.cos(a*.3927)*rad,y=P.y+Math.sin(a*.3927)*rad;if(rr&&(x<rr.x0*TILE||y<rr.y0*TILE||x>=(rr.x0+rr.w)*TILE||y>=(rr.y0+rr.h)*TILE))continue;if(!solidPP(x,y)&&canMoveP(x,y,10)){P.x=x;P.y=y;done=1;}}}}
  P.prevX=P.x;P.prevY=P.y;P.prevRoom=G.room?G.room.id:null;}
 if(P.pullT>0&&P.pullFrom&&!P.dead&&P.dodgeT<=0){P.pullT-=dt;const m=P.pullFrom,ddx=m.x-P.x,ddy=m.y-P.y,dd=Math.hypot(ddx,ddy)||1;if(dd>m.r+18){const sp=520*dt;if(canMoveP(P.x+ddx/dd*sp,P.y,10))P.x+=ddx/dd*sp;if(canMoveP(P.x,P.y+ddy/dd*sp,10))P.y+=ddy/dd*sp;}}
 if(P.dodgeT>0&&!P.dead){const rt=Math.min(dt,P.dodgeT);P.dodgeT-=dt;if(P.dodgeT<=0){P.dodgeT=0;P.erhT=ROLLE.erholung;}const sp=S.speed*ROLLE.weg/ROLLE.dauer*rt*(G.phRolle?G.phRolle(P.dodgeT+rt*.5):1);if(canMoveP(P.x+P.ddx*sp,P.y,10))P.x+=P.ddx*sp;if(canMoveP(P.x,P.y+P.ddy*sp,10))P.y+=P.ddy*sp;P.moving=true;P.anim+=dt*1.5;if(!G.phRollStaub&&Math.random()<.6)G.parts.push({x:P.x,y:P.y+6,z:2,vx:rnd(-20,20),vy:rnd(-20,20),life:.3,c:'#d8c8a0'});}
 else if(P.rootT>0&&!P.dead){P.rootT-=dt;P.moving=false;if(Math.random()<.2)G.parts.push({x:P.x+rnd(-10,10),y:P.y+4,z:6,vx:0,vy:0,life:.3,c:'#5a8a3a'});}
 else if(len>.15&&!P.dead){const nx=mx/len,ny=my/len;if(G.fpDir){P.fx=G.fpDir.x;P.fy=G.fpDir.y;}else if((!G.aim||!G.attackHeld)&&!G._gleit){P.fx=nx;P.fy=ny;}const dr=G.attackHeld&&S.kind&&WKIND[S.kind].draw?WKIND[S.kind].draw:1;const dco=!G.room?decoAt(Math.floor(P.x/TILE),Math.floor(P.y/TILE)):0;const sp=S.speed*(P.erhT>0?.5:1)*Math.min(1,len)*dt*dr*(P.climb?.45:1)*(dco===2||dco===3?.82:1)*(P.sprint?1.6:1)*(G.devSpd||1)*(G.v57Spd?G.v57Spd():1);const ox0=P.x,oy0=P.y;if(G.noclip||canMoveP(P.x+nx*sp,P.y,10))P.x+=nx*sp;if(G.noclip||canMoveP(P.x,P.y+ny*sp,10))P.y+=ny*sp;if(!G.room&&!G.noclip&&Math.hypot(P.x-ox0,P.y-oy0)<sp*.3)treeSlide(nx,ny,sp);P.moving=true;P.anim+=dt;}
 {const rr=G.room;if(rr&&!P.dead&&(P.x<rr.x0*TILE||P.y<rr.y0*TILE||P.x>=(rr.x0+rr.w)*TILE||P.y>=(rr.y0+rr.h)*TILE)){if(rr.door){P.x=(rr.door.tx+.5)*TILE;P.y=(rr.door.ty-.5)*TILE;}}}
 G.enterT=(G.enterT||0)-dt;
 if(G.enterT<=0&&!P.dead){if(G.room){const dt0=tileAt(Math.floor(P.x/TILE),Math.floor((P.y+6)/TILE));if(dt0===T.DOOR){if(!G.room.long||P.dodgeT<=0&&G.input.y>.3)exitRoom();}else if(dt0===T.STAIR){if(G.room.player)G.homeStairs();else if(G.balkRauf)G.balkRauf();}}
  else if(P.moving&&P.fy<-.5){for(const b of G.nah('BUILD')){if(!b.room)continue;const fx=(b.door.tx+.5)*TILE,fy=(b.y+b.h)*TILE;if(Math.abs(P.x-fx)<16&&P.y-fy>0&&P.y-fy<16){enterRoom(b.room);break;}}}}
 if(G.v8tick){if(!G.attackHeld)G._rodLatch=0;G.v8tick(dt);}P.atkCd-=dt;if(finS||finW)finTick(dt);else P.swing-=dt;P.hurtT-=dt;P.staT-=dt;if(P.staT<=0)P.sta=Math.min(S.maxSta,P.sta+50*dt*(S.staReg||1));P.mp=Math.min(S.maxMp,P.mp+S.mpRegen*dt);if(G.attackHeld)attack();
 const safe=inSafe(P.x,P.y);if(!P.dead){P.hp=Math.min(S.maxhp,P.hp+S.regen*(safe?5:1)*dt);P.slow=Math.max(0,(P.slow||0)-dt);if(P.burn){P.burn.t-=dt;P.hp-=P.burn.dps*dt;if(Math.random()<.4)G.parts.push({x:P.x+rnd(-8,8),y:P.y,z:16,vx:0,vy:-40,life:.4,c:'#ff8a2a'});if(P.burn.t<=0)P.burn=null;if(P.hp<=0){P.hp=0;die();}}if(P.poison){P.poison.t-=dt;P.hp-=P.poison.dps*dt;if(Math.random()<.3)G.parts.push({x:P.x+rnd(-8,8),y:P.y,z:20,vx:0,vy:-30,life:.4,c:'#7cff6b'});if(P.poison.t<=0)P.poison=null;if(P.hp<=0){P.hp=0;die();}}}
 // Monster
 const SLEEPR=G.simR();for(const m of G.mons){if(m.dead)continue;if(!m.boss&&!m.aggro&&!m.room&&Math.abs(m.x-P.x)+Math.abs(m.y-P.y)>SLEEPR){m.mvg=0;continue;}m.atkCd-=dt;m.hitT-=dt;m.swing-=dt;{const _d=Math.hypot(m.x-(m._lx==null?m.x:m._lx),m.y-(m._ly==null?m.y:m._ly));m._lx=m.x;m._ly=m.y;m.mvg=(m.mvg||0)*.82+(_d>dt*6?.18:0);if(m.mvg>.3)m.anim+=dt*Math.min(1.6,Math.max(.5,_d/dt/55));}
  if(m.vulnT>0)m.vulnT-=dt;if(m.festT>0)m.festT-=dt;if(m.frozenT>0)m.frozenT-=dt;if(m.burn){m.burn.t-=dt;m.hp-=m.burn.dps*dt;if(Math.random()<.3)G.parts.push({x:m.x+rnd(-8,8),y:m.y,z:14,vx:0,vy:-40,vz:30,life:.4,c:m.burn.k==='poison'?'#7be07f':m.burn.k==='bleed'?'#b71c1c':'#ff8a2a',k:m.burn.k==='bleed'?'blood':null});if(m.burn.t<=0)m.burn=null;if(m.hp<=0){killMonster(m);continue;}}
  m.slowT=(m.slowT||0)-dt;if(m.stunT>0){m.stunT-=dt;m.wind=0;if(Math.random()<.15)G.parts.push({x:m.x+rnd(-8,8),y:m.y,z:m.r*2+8,vx:0,vy:0,life:.3,c:'#fff59d'});if(G.phStoss)G.phStoss(m,dt);continue;}
  if(!m.room&&!m.boss&&!m.realm&&!m.camp&&!m.evade&&!m.sahWave&&(cV(m.x/TILE,m.y/TILE)<RV-.3||townAt(m.x/TILE,m.y/TILE)||(G.runeSafe&&G.runeSafe(m.x,m.y)))){if(!m.home||cV(m.home.x/TILE,m.home.y/TILE)<RV+.5||townAt(m.home.x/TILE,m.home.y/TILE)){m.dead=true;continue;}m.aggro=false;m.provoked=false;m.evade=true;m.evT=0;m.st=null;}
  if(m.t.worm&&G.wormTick&&G.wormTick(m,dt))continue;if(G.v58Pre&&G.v58Pre(m,dt))continue;
  if(m.t.night&&!m.boss&&!m.room){const di=G.dayInfo();if(!di.night&&!di.dusk){m.hp-=m.maxhp*.2*dt;if(Math.random()<.4)G.parts.push({x:m.x+rnd(-8,8),y:m.y,z:12,vx:0,vy:-50,life:.6,c:'#555',smoke:1});if(m.hp<=0){m.dead=true;continue;}}}
  if(m.t.human&&m.aggro&&!m.wereCk&&!m.room){m.wereCk=1;const di=G.dayInfo();if(di.night&&di.full&&Math.random()<.4){const w=mkMonster('werewolf',m.lvl+1,m.x,m.y);w.aggro=true;Object.assign(m,{dead:true});G.mons.push(w);sfx('aggro',{type:'wolf',x:m.x,y:m.y});G.toast(`🌕 ${m.name} verwandelt sich in einen Werwolf!`,'#ffab91',true);for(let i=0;i<16;i++)G.parts.push({x:w.x,y:w.y,z:16,vx:rnd(-120,120),vy:rnd(-120,120),life:.6,c:'#5a4a3a'});continue;}}
  if(m.cor&&Math.random()<.12)G.parts.push({x:m.x+rnd(-m.r,m.r),y:m.y+rnd(-4,4),z:m.r*1.4,vx:rnd(-10,10),vy:-rnd(20,45),life:.7,c:Math.random()<.5?'#ff6a1a':'#3a2a22'});
  const dx=P.x-m.x,dy=P.y-m.y,d=Math.hypot(dx,dy)||1;let vx=0,vy=0,spd=m.spd*(m.slowT>0?.5:1);
  const aggroR=(P.buffs&&(P.buffs.shadow||0)>P.dayT&&!m.provoked&&!m.boss)?0:m.boss?(m.hort?620:340):(m.ai==='ranged'?300:240);
  m.voiceT-=dt;const hd0=Math.hypot(m.x-m.home.x,m.y-m.home.y);const leashed=m.boss==='dragon'&&!m.room?hd0>TILE*8:(hd0>TILE*(m.room?60:m.boss?30:m.realm?14:45)&&d>TILE*6);
  if(m.terr&&!m.provoked&&d<70&&!P.dead&&!safe){m.provoked=true;G.floats.push({x:m.x,y:m.y-m.r-14,t:'Grunz! Revier!',c:'#ffcc80',life:.9});}
  if(m.flee&&(m.provoked||d<90)&&!P.dead){m.aggro=false;m.provoked=false;const fx=-dx/d,fy=-dy/d;const sp2=m.spd*(m.slowT>0?.6:1.35)*dt;let nx=m.x+fx*sp2,ny=m.y+fy*sp2;if(!canMove(nx,ny,m.cr)){nx=m.x+fy*sp2;ny=m.y-fx*sp2;}if(canMove(nx,ny,m.cr)){m.x=nx;m.y=ny;m.fx=fx;m.fy=fy;}m.fleeT=(m.fleeT||0)+dt;if(d>TILE*14&&m.fleeT>4)m.dead=true;continue;}
  const can=!P.dead&&(!safe||m.sahWave)&&!leashed&&(!m.passive||m.provoked)&&(d<aggroR||(m.aggro&&d<aggroR*2.6))&&(!m.room||!G.room||!G.room.multi||dunPD(m)<(m.aggro?aggroR*3.2:aggroR*1.25));
  if(m.aggro&&!m.evade&&(P.dead||(safe&&!m.sahWave)||leashed)){m.aggro=false;m.evade=true;m.evT=0;m.st=null;G.floats.push({x:m.x,y:m.y-m.r-14,t:'Entkommen!',c:'#9be7ff',life:1});}
  if(m.evade){m.evT+=dt;m.hp=Math.min(m.maxhp,m.hp+m.maxhp*.6*dt);if(hd0<TILE*.9||m.evT>7){if(m.evT>7){m.x=m.home.x;m.y=m.home.y;}m.evade=false;m.hp=m.maxhp;}else{vx=(m.home.x-m.x)/hd0;vy=(m.home.y-m.y)/hd0;spd=m.spd*1.8;}}
  else if(m.st==='charge'){m.stT-=dt;if(m.stT>.28){m.jump=Math.random()*.05;}else{const p=1-Math.max(0,m.stT)/.28;m.x=m.sx0+(m.lx-m.sx0)*p;m.y=m.sy0+(m.ly-m.sy0)*p;if(Math.random()<.6)G.parts.push({x:m.x,y:m.y,z:4,vx:rnd(-60,60),vy:rnd(-60,60),life:.4,c:'#8a7a6a'});}if(m.stT<=0){m.st=null;m.jump=0;if(!canMove(m.x,m.y,m.cr)){m.x=m.sx0;m.y=m.sy0;}sfx('boom',m);}}else if(m.st==='leap'){m.stT-=dt;const p=1-Math.max(0,m.stT)/1.1;m.x=m.sx0+(m.lx-m.sx0)*p;m.y=m.sy0+(m.ly-m.sy0)*p;m.jump=Math.sin(p*Math.PI);if(m.stT<=0){m.st=null;m.jump=0;if(!canMove(m.x,m.y,m.cr)){m.x=m.sx0;m.y=m.sy0;}for(let i=0;i<12;i++)G.parts.push({x:m.x,y:m.y,z:4,vx:rnd(-140,140),vy:rnd(-140,140),life:.5,c:'#8a7a6a'});sfx('boom',m);}}
  else if(m.st==='blink'){m.stT-=dt;if(m.stT<=0){m.st=null;for(let k=0;k<10;k++){const a=Math.random()*6.283,r=rnd(50,80);const nx=P.x+Math.cos(a)*r,ny=P.y+Math.sin(a)*r;if(canMove(nx,ny,m.cr)&&(m.room||m.sahWave||!monBlocked(nx,ny))){for(let i=0;i<10;i++)G.parts.push({x:m.x,y:m.y,z:14,vx:rnd(-90,90),vy:rnd(-90,90),life:.4,c:'#6a3a8a'});m.x=nx;m.y=ny;m.atkCd=Math.min(m.atkCd,.2);break;}}}}
  else if(m.st==='wind'){m.stT-=dt;if(m.stT<=0){m.st='dash';m.stT=.45;m.hitDone=false;}}
  else if(m.st==='dash'){m.stT-=dt;vx=m.ddx;vy=m.ddy;spd=m.spd*3.6;if(!m.hitDone&&d<m.r+16){m.hitDone=true;hitPlayer(m.dmg*1.3,{lvl:m.lvl,type:'phys',burn:m.t.burn,chill:m.t.chill});}if(m.stT<=0){m.st=null;m.chCd=rnd(2.5,4);}}
  else if(can){if(m.cor&&!P.corSeen&&d<260){P.corSeen=1;G.toast('🔥 Rot glühende Augen … Der Aschenfluch hat dieses Tier ganz ergriffen. Befallene greifen alles an – weniger befallene Hasen und Füchse fliehen, Wildschweine verteidigen nur ihr Revier.','#ffab91',true);}if(!m.aggro&&m.voiceT<=0){sfx('aggro',{type:m.boss?(m.boss==='dragon'?'dragon':'boss'):m.type,x:m.x,y:m.y});m.voiceT=12;}m.aggro=true;
   if(m.ai==='ranged'){if(d<130){vx=-dx/d;vy=-dy/d;}else if(d>220){vx=dx/d;vy=dy/d;}else{vx=-dy/d*.45*m.strafe;vy=dx/d*.45*m.strafe;}
    m.shotCd-=dt;if(m.shotCd<=0&&d<340){if(!(G.shotDo&&G.shotDo(m,dx,dy)))shoot(m,dx,dy,m.t.shot);m.shotCd=m.t.shot.cd*rnd(.85,1.15);m.swing=.25;}monSkills(m,dt,d,dx,dy);}
   else{if(m.ai==='charge'){m.chCd-=dt;if(m.chCd<=0&&d<210&&d>50&&!(m.wind>0)){m.st='wind';m.stT=.6;m.ddx=dx/d;m.ddy=dy/d;}}
    if(!m.st){if(m.wind>0){m.wind-=dt;vx=dx/d*.15;vy=dy/d*.15;if(m.wind<FEST.vor){if(!(m.festT>0)){m.fx=dx/d;m.fy=dy/d;}m.festT=FEST.nach;}if(m.wind<=0){m.swing=.25;m.atkCd=m.boss?1.3:rnd(.92,1.22);if(d<m.r+26&&(m.fx*dx+m.fy*dy)/d>-.3){const T0=m.t;hitPlayer(m.dmg,{lvl:m.lvl,type:'phys',poison:T0.poison||(m.B&&m.B.poison),burn:T0.burn,chill:T0.chill,grab:(T0.sk||[]).indexOf('grab')>=0,vamp:T0.vamp?m:null});}else G.floats.push({x:m.x,y:m.y-m.r-10,t:'verfehlt',c:'#ccc',life:.5});}}
     else{const kw=G.kWeg?G.kWeg(m,dt,d,dx,dy):null;if(kw){vx=kw[0]*kw[2];vy=kw[1]*kw[2];}else if(d>m.r+12){vx=dx/d;vy=dy/d;}else if(m.atkCd<=0){m.wind=m.windMax=m.boss?(m.boss==='dragon'?.7:.6):(m.t.wind?Math.max(.42,m.t.wind):.5);}}}
    if(!(m.wind>0))monSkills(m,dt,d,dx,dy);}
   if(m.boss)bossAbility(m,dt,d);}
  else{m.aggro=false;if(m.hp<m.maxhp)m.hp=Math.min(m.maxhp,m.hp+m.maxhp*.04*dt);if(m.home&&hd0>TILE*(m.boss?2:5)){const hx=m.home.x-m.x,hy=m.home.y-m.y,hd=Math.hypot(hx,hy);vx=hx/hd;vy=hy/hd;if(m.hp<m.maxhp)m.hp=Math.min(m.maxhp,m.hp+m.maxhp*.08*dt);}
   else{m.wd.t-=dt;if(m.wd.t<=0){m.wd.t=rnd(1,3);if(Math.random()<.4){m.wd.x=0;m.wd.y=0;}else{const a=Math.random()*6.283;m.wd.x=Math.cos(a)*.45;m.wd.y=Math.sin(a)*.45;}}vx=m.wd.x;vy=m.wd.y;}}
  if((vx||vy)&&m.aggro&&m.room&&G.room&&G.room.multi&&!m.st){const sv=dunSteer(m,vx,vy);if(sv){vx=sv[0];vy=sv[1];}}
  if((vx||vy)&&!(m.festT>0)){const l=Math.hypot(vx,vy);m.fx=vx/l;m.fy=vy/l;}if(m.festT>.35&&!(m.wind>0))spd*=.45;
  const sx=(vx*spd+m.kx)*dt,sy=(vy*spd+m.ky)*dt;m.kx*=Math.pow(.002,dt);m.ky*=Math.pow(.002,dt);if(m.squash>0)m.squash=Math.max(0,m.squash-dt);
  if(canMove(m.x+sx,m.y,m.cr)&&(m.room||m.sahWave||!monBlocked(m.x+sx,m.y)))m.x+=sx;else{G.phPrall&&G.phPrall(m,0);m.wd.t=0;if(m.st==='dash')m.stT=0;}
  if(canMove(m.x,m.y+sy,m.cr)&&(m.room||m.sahWave||!monBlocked(m.x,m.y+sy)))m.y+=sy;else{G.phPrall&&G.phPrall(m,1);m.wd.t=0;if(m.st==='dash')m.stT=0;}}
 // Projektile
 for(const p of G.proj){p.life-=dt;p.x+=p.vx*dt;p.y+=p.vy*dt;if(solidPx(p.x,p.y)&&tileAt(Math.floor(p.x/TILE),Math.floor(p.y/TILE))!==T.WATER&&tileAt(Math.floor(p.x/TILE),Math.floor(p.y/TILE))!==T.LAVA)p.life=0;
  if(p.life>0&&!P.dead&&Math.hypot(p.x-P.x,p.y-P.y)<p.r+11){if(P.schutzT>0){}else{p.life=0;hitPlayer(p.dmg,p);}}
  if(p.life<=0){if(G.prHit)G.prHit(p);else for(let i=0;i<4;i++)G.parts.push({x:p.x,y:p.y,z:10,vx:rnd(-60,60),vy:rnd(-60,60),life:.3,c:p.c});}}
 G.proj=G.proj.filter(p=>p.life>0);
 for(const p of G.pproj){p.life-=dt;p.x+=p.vx*dt;p.y+=p.vy*dt;const tt=tileAt(Math.floor(p.x/TILE),Math.floor(p.y/TILE));if(isSolidT(tt)&&tt!==T.WATER&&tt!==T.LAVA&&tt!==T.FIELD||G.gateBlock&&G.gateBlock(Math.floor(p.x/TILE),Math.floor(p.y/TILE)))p.life=0;
  if(p.life>0)for(const m of G.mons){if(m.dead||p.hits.indexOf(m)>=0)continue;if(Math.hypot(m.x-p.x,m.y-p.y)<m.r+7){p.hits.push(m);const cr=kritArt(m);hitMonster(m,p.dmg*(cr?kritMal():1),cr,{halt:p.halt,elem:p.elem,kb:p.kb||.4,pl:1,proj:1,pc:p.kind==='fire'?'#ff8a2a':p.kind==='frost'?'#9be7ff':p.kind==='storm'?'#d0b0ff':p.kind==='light'?'#fff3b0':null});
   if(p.elem==='storm'){let n=0;for(const o of G.mons){if(o===m||o.dead||n>=2)continue;if(Math.hypot(o.x-m.x,o.y-m.y)<130){n++;G.parts.push({x:o.x,y:o.y,z:20,vx:0,vy:0,life:.25,c:'#e0d0ff'});hitMonster(o,p.dmg*.6,false,{elem:'storm',kb:0});}}}
   if(p.pierce>0)p.pierce--;else{p.life=0;break;}}}
  if(p.life<=0&&!(G.phPfeil&&G.phPfeil(p)))for(let i=0;i<4;i++)G.parts.push({x:p.x,y:p.y,z:10,vx:rnd(-60,60),vy:rnd(-60,60),life:.3,c:p.kind==='fire'?'#ff8a2a':p.kind==='frost'?'#9be7ff':'#e8e0c8'});}
 G.pproj=G.pproj.filter(p=>p.life>0);G.slashes=(G.slashes||[]).filter(s=>(s.t-=dt)>0);
 for(const f of G.farm.values())if(f.c&&f.s<3){const C=CROPS[f.c];if(C.kind==='food'&&!cropWet(f))continue;f.t-=dt*(tileAt(f.tx,f.ty)===T.FIELD?1.3:1);if(f.t<=0){f.s++;f.t=rnd(...C.grow);if(f.s>=3&&C.kind==='tree')growTree(f);}}
 if(!G.room)for(const w of WAYS){if(!P.ways[w.id]&&Math.hypot((w.tx+.5)*TILE-P.x,(w.ty+.5)*TILE-P.y)<TILE*3){P.ways[w.id]=1;sfx('quest');G.toast(`✨ Wegschrein „${w.name}“ entdeckt! Du kannst nun hierher reisen.`,'#b388ff',true);}}
 for(const t of G.teles){t.t-=dt;if(t.t<=0&&!t.done){t.done=true;if(!t.q)sfx('boom',t);if(Math.hypot(P.x-t.x,P.y-t.y)<t.r)hitPlayer(t.dmg,{lvl:t.lvl,type:t.type||'phys',burn:t.burn,root:t.root,slow:t.slow,poison:t.poison,chill:t.chill});for(let i=0;i<16;i++)G.parts.push({x:t.x+rnd(-t.r,t.r)*.7,y:t.y+rnd(-t.r,t.r)*.7,z:4,vx:rnd(-40,40),vy:rnd(-40,40),vz:rnd(40,120),life:.5,c:`rgb(${t.c})`});}}
 G.teles=G.teles.filter(t=>!t.done);
 // Boden
 fullT-=dt;for(const g of G.grounds){g.t+=dt;if(g.t>.4&&Math.hypot(g.x-P.x,g.y-P.y)<30){if(g.gold){sfx('coin');P.gold+=g.gold;g.gone=true;G.floats.push({x:P.x,y:P.y-40,t:`+${g.gold} Gold`,c:'#ffd54a',life:.9});G.invDirty=true;continue;}
  const nm=g.it.stack?`${g.it.name} ×${g.it.count}`:g.it.name;if(addItem(g.it)){g.gone=true;sfx((g.it.rarity||0)>=3?'rare':'pickup');G.toast('Aufgehoben: '+nm,RAR[g.it.rarity||0].c,false,g.it);}else if(fullT<=0){fullT=3;G.toast('Inventar voll!','#ff8a80');}}}
 G.grounds=G.grounds.filter(g=>!g.gone);if(G.grounds.length>70)G.grounds.shift();
 // NPCs
 npcAlle(dt);
 npcSep(dt);
 for(const f of G.floats){f.life-=dt;f.y-=28*dt;}G.floats=G.floats.filter(f=>f.life>0);
 const pf=Math.pow(.92,dt*60);for(const p of G.parts){p.life-=dt;p.x+=p.vx*dt;p.y+=p.vy*dt;p.vx*=pf;p.vy*=pf;if(p.g){p.vz=(p.vz||0)-520*dt;}p.z=(p.z||0)+(p.vz||0)*dt;if(p.g&&p.z<0){p.z=0;p.vz=-p.vz*.3;p.vx*=.6;p.vy*=.6;}}G.parts=G.parts.filter(p=>p.life>0);if(G.parts.length>400)G.parts.splice(0,G.parts.length-400);
 spawnTick(dt);if(!G.room)fixedTick(dt);else trapTick(dt);
 if(!P.curseTip&&P.main>=1&&!G.room&&vDist(P.x,P.y)>RV+3&&!townAt(Math.floor(P.x/TILE),Math.floor(P.y/TILE))){P.curseTip=1;G.toast('🜂 Du verlässt den Schutz der Runensteine. Hier draußen wirkt der Aschenfluch: Fast jedes Geschöpf ist dir feindlich gesinnt – selbst der kleinste Hase.','#ff8a65',true);}
 if(!safe&&!P.dead&&!G.room){bossT-=dt;if(bossT<=0){if(!G.mons.some(m=>m.boss&&!BOSSES[m.boss].fixed&&!m.dead)){bossT=(P.level>=3&&spawnBoss())?rnd(480,720):30;}else bossT=30;}}
 G.flashT-=dt;};

// ===================== Speichern =====================
G.slot=+(()=>{try{return localStorage.getItem('aschen_slot')||1}catch(e){return 1}})()||1;const SK=n=>n===1?SAVEK:SAVEK+'_s'+n;G.SK=SK;G.rawSlot=n=>{try{return localStorage.getItem(SK(n))||(n===1?localStorage.getItem(SAVEK4):null);}catch(e){return null;}};
G.setSlot=n=>{G.slot=n;try{localStorage.setItem('aschen_slot',n)}catch(e){}};
G.slotInfo=n=>{try{const raw=localStorage.getItem(SK(n))||(n===1?localStorage.getItem(SAVEK4):null);if(!raw)return null;const s=JSON.parse(raw);if(!s||!s.P)return null;const p=s.P;return{name:p.name||'',lvl:p.lvl||1,gold:p.gold||0,diff:p.diff,at:p.savedAt||0,look:p.look||null,chapter:p.chapter||null};}catch(e){return null;}};
G.wipeSlot=n=>{try{localStorage.removeItem(SK(n));if(n===1)localStorage.removeItem(SAVEK4);}catch(e){}};
// v52: Welt eines Spielstands vorab lesen (Saharim-Spielstände brauchen die Saharim-Welt)
G.slotWorld=n=>{try{const raw=localStorage.getItem(SK(n==null?G.slot:n));const o=JSON.parse(raw||'null');return o&&o.P&&(o.P.realm==='saharim'||o.P.realm==='morhaven')?o.P.realm:'aldmark';}catch(e){return'aldmark';}};
G.switchWorld=(w,pend)=>{try{localStorage.setItem('aschen_world',w);sessionStorage.setItem('aschen_pend',JSON.stringify(pend||{}));}catch(e){}const u=new URL(location.href);u.searchParams.delete('world');location.replace(u.toString());};
G.hasSave=()=>{try{return !!(localStorage.getItem(SK(G.slot))||(G.slot===1&&localStorage.getItem(SAVEK4)));}catch(e){return false;}};
G.save=function(){if(!G.P)return;try{if(MSQ[G.P.main])G.P.msId=(MSQ[G.P.main][G.P.ms]||{}).id;G.P.qv=45;const p=Object.assign({},G.P);delete p.dead;p.roomId=G.room?G.room.id:null;p.savedAt=Date.now();p.wv=2;p.kv=1;const ch={};ROOMS.forEach(r=>{if(r.chests.length)ch[r.id]=r.chests.map(c=>[c.opened?1:0,c.at]);});localStorage.setItem(SK(G.slot),JSON.stringify({P:p,farm:[...G.farm.values()],fixT:G.fixT,chests2:ch}));}catch(e){}};
// v147: Waldheim, Rotfellhain, Schwarzwall und Dornhag stehen an neuen Plätzen. Was im alten Dorf war (Held, Pferd, Deko, Beete, Bäume), zieht mit um
function umzug(s){const p=s.P;for(const t of TOWNS){if(t.ax==null)continue;const dx=t.x-t.ax,dy=t.y-t.ay,da=(x,y)=>Math.hypot(x-t.ax,y-t.ay)<(t.ar||t.r)+4;
  for(const o of [p,p.mount])if(o&&o.x<WW*TILE&&da(o.x/TILE,o.y/TILE)){o.x+=dx*TILE;o.y+=dy*TILE;if(o===p)p.prevX=p.prevY=null;}
  const L=(p.vdeco||{})[t.id];if(Array.isArray(L))for(const it of L)if(da(it.x,it.y)){it.x+=dx;it.y+=dy;}
  if(Array.isArray(s.farm))for(const f of s.farm)if(f&&da(f.tx,f.ty)){f.tx+=dx;f.ty+=dy;}
  const Q=p.ptrees;if(Q)for(const k of Object.keys(Q)){const x=Math.floor(k/2048),y=k%2048;if(da(x,y)){const v=Q[k];delete Q[k];Q[(x+dx)*2048+y+dy]=v;}}}
 p.kv=1;}
G.load=function(){try{let raw=localStorage.getItem(SK(G.slot)),mig=false;if(!raw&&G.slot===1){raw=localStorage.getItem(SAVEK4);mig=!!raw;}const s=JSON.parse(raw||'null');if(!s||!s.P)return false;if(!mig&&s.P.wv&&!(s.P.kv>=1))umzug(s);if(mig){delete s.farm;delete s.chests;s.P.roomId=null;s.P.x=SPAWN.x;s.P.y=SPAWN.y;}newGame(s.P.diff||G.settings.diff);Object.assign(P,s.P);if(P.sta==null)P.sta=100;if(P.mp==null)P.mp=40;P.staT=0;P.dead=false;P.poison=null;P.dodgeT=0;
 if(!Array.isArray(P.inv)||P.inv.length<36)return false;{const want=36+(P.invX||0);while(P.inv.length<want)P.inv.push(null);}if(!P.chat)P.chat={};const oldW=!P.wv;if(Array.isArray(s.farm))s.farm.forEach(f=>{if(f&&(f.c==null||CROPS[f.c])){if(oldW){const q=oldToNew(f.tx,f.ty);if(!q)return;f.tx=q[0];f.ty=q[1];}G.farm.set(fk(f.tx,f.ty),f);}});if(!P.kills)P.kills={};if(P.ms==null){P.ms=P.main===3?((P.macc||P.level>=qd('lvG'))?3:0):P.main===4?(P.macc?1:0):0;P.lgN=0;}if(!P.ways)P.ways={city:1};P.burn=null;P.slow=0;if(s.fixT)G.fixT=Object.assign({grukk:0,bonelord:0,dragon:0},s.fixT);
 G.flags.barrier=!!P.barrier;if(s.chests2)for(const id in s.chests2){const r=ROOMS.find(q=>q.id===id),a=s.chests2[id];if(r&&Array.isArray(a))a.forEach((v,j)=>{if(r.chests[j]){r.chests[j].opened=!!v[0];r.chests[j].at=v[1]||0;}});}if(!oldW&&!s.chests2&&Array.isArray(s.chests))s.chests.forEach((a,i)=>{const r=ROOMS[i];if(r&&Array.isArray(a))a.forEach((v,j)=>{if(r.chests[j]){r.chests[j].opened=!!v[0];r.chests[j].at=v[1]||0;}});});G.room=null;if(oldW){migrateWorld();}if(P.roomId){const r=ROOMS.find(q=>q.id===P.roomId);if(r){P.x=r.ent.x;P.y=r.ent.y;}}if(P.diff){G.settings.diff=P.diff;}if(!P.side)P.side={};if(P.dayT==null)P.dayT=60;if(mig){P.x=SPAWN.x;P.y=SPAWN.y;G.toast('🗺 Die Welt ist gewachsen! Du startest wieder in Eichenhain. Deine Ausrüstung und Stufe bleiben.','#ffd54a',true);}placeElara();P.furn=P.furn||{};P.inv.forEach((it,i)=>{if(it&&it.stack&&STACK[it.id]&&STACK[it.id].type==='furn'){P.furn[it.id]=(P.furn[it.id]||0)+it.count;P.inv[i]=null;}});{let nb=0;const fixIt=it=>{if(!it||it.stack||it.v13||it.rarity==null)return;const k=RMULT[it.rarity]/RMULT_OLD[it.rarity];if(it.dmg!=null)it.dmg=Math.max(1,Math.round(it.dmg*k));if(it.def!=null)it.def=Math.max(1,Math.round(it.def*k));it.v13=1;if(it.rarity>0)nb++;};(P.inv||[]).forEach(fixIt);for(const k in P.eq||{})fixIt(P.eq[k]);if(P.chest)(P.chest||[]).forEach(fixIt);if(nb)setTimeout(()=>G.toast('⚖ Update 13: Seltene Waffen & Rüstungen wurden neu ausbalanciert.','#ffd54a',true),3500);}if(!canMove(P.x,P.y,10)){P.x=SPAWN.x;P.y=SPAWN.y;}P.inv=P.inv.map(x=>x&&x.stack&&!STACK[x.id]?null:x);G.questMigrate();qSync();applyTrees(true);applyMined(true);G.S=calc();if(P.hp<=0)P.hp=G.S.maxhp;return true;}catch(e){console.error(e);return false;}};
G.wipe=()=>G.wipeSlot(G.slot);
// ===== v18: alte Spielstände (kleine Karte) auf die große Welt umrechnen =====
function oldToNew(x,y){const OT=t=>({x:(t.ax||t.x)/2,y:(t.ay||t.y)/2});let nx,ny;if(Math.hypot(x-288,y-300)<RV+4){nx=x+VCX-288;ny=y+VCY-300;}else{const t=TOWNS.find(t=>{const o=OT(t);return Math.hypot(x-o.x,y-o.y)<(t.ar||t.r)+4;});if(t){const o=OT(t);nx=t.x+(x-o.x);ny=t.y+(y-o.y);}else{nx=x*2;ny=y*2;}}
 for(let r=0;r<12;r++)for(let a=0;a<Math.max(1,r*8);a++){const xx=Math.round(nx+Math.cos(a/(r*8||1)*6.283)*r),yy=Math.round(ny+Math.sin(a/(r*8||1)*6.283)*r);if(xx>3&&yy>3&&xx<WW-3&&yy<H-3&&walkTile(xx,yy))return[xx,yy];}return null;}
function migrateWorld(){const tx=P.x/TILE,ty=P.y/TILE;if(tx<576){const q=oldToNew(Math.floor(tx),Math.floor(ty));if(q){P.x=(q[0]+.5)*TILE;P.y=(q[1]+.5)*TILE;}else{P.x=SPAWN.x;P.y=SPAWN.y;}}P.prevX=null;P.fog=null;
 // Hauptquest auf die neue, längere Questreihe abbilden
 const MAP3=[[3,0],[3,1],[3,4],[4,2]],MAP4=[[3,5],[4,3],[4,4]];let tgt=null;if(P.main===3)tgt=MAP3[Math.min(P.ms||0,3)];else if(P.main===4)tgt=MAP4[Math.min(P.ms||0,2)];
 if(tgt){const seq=[];for(const m of [3,4])MSQ[m].forEach((st,i)=>seq.push([m,i,st]));let idx=seq.findIndex(q=>q[0]===tgt[0]&&q[1]===tgt[1]);const cap=seq.findIndex(q=>qd(q[2].gate)>P.level+1);let keep=true;if(cap>=0&&cap<idx){idx=cap;keep=false;}P.main=seq[idx][0];P.ms=seq[idx][1];if(!keep||seq[idx][2].id!==(P.main===3?['raub','hut','nest','grukk'][0]:'')){}if(!keep){P.macc=false;P.mflag=0;}P.lgN=0;}
 setTimeout(()=>G.toast('🗺 Update 18: Die Welt ist doppelt so groß geworden! Deine Position und deine Quests wurden übernommen.','#ffd54a',true),1500);}
// ===================== v8: Zuhause, Möbel, Angeln, Katzen, Schätze, Tagesablauf =====================
const HOMEB=BUILD.find(b=>b.id==='h4'),HR=HOMEB.room;HOMEB.name='Dein Haus';HOMEB.sign='🏠';HOMEB.player=1;HR.name='Dein Haus';HR.player=true;HR.chests=[];HR.h=26; // Reihen 0–12 Erdgeschoss, 17–26 Keller (gleicher Kartenplatz, siehe homeBand)
const CARPB=BUILD.find(b=>b.id==='h7');
{const ab=BUILD.find(b=>b.id==='angler');if(ab&&ab.room){const r=ab.room;r.dungeon=false;r.name='Anglerhütte';for(let y=0;y<r.h;y++)for(let x=0;x<r.w;x++)F(r,x,y,T.WOOD);r.chests=[];F(r,0,0,T.BED);F(r,0,1,T.BED);F(r,r.w-1,0,T.HEARTH);F(r,4,3,T.TABLE);F(r,5,3,T.TABLE);F(r,r.w-1,3,T.BARREL);F(r,r.w-1,4,T.BARREL);F(r,2,0,T.SHELF);F(r,r.w-1,r.h-1,T.CRATE);CH_(r,1,r.h-1,'home');for(const [x,y,t] of [[4,0,T.RACK],[5,0,T.RACK],[7,0,T.SHELF],[9,0,T.RACK],[r.w-2,0,T.BARREL],[r.w-1,1,T.BARREL],[0,4,T.TROUGH],[0,5,T.TROUGH],[0,8,T.SACK],[0,9,T.CRATE],[r.w-1,7,T.CRATE],[r.w-2,r.h-1,T.BARREL],[3,6,T.FUR],[10,6,T.DIVAN],[10,7,T.DIVAN],[2,r.h-1,T.SACK],[r.w-1,5,T.HAY],[8,3,T.BENCH],[3,3,T.BENCH]])if(tileAt(r.x0+x,r.y0+y)===T.WOOD)F(r,x,y,t);for(let y=5;y<=7;y++)for(let x=5;x<=8;x++)if(tileAt(r.x0+x,r.y0+y)===T.WOOD)F(r,x,y,T.CARPET);}}
G.HOME={b:HOMEB,r:HR};
// v22: das alte Stufen-Möbelsystem wurde durch Einzelstücke ersetzt (siehe „Möbel & Deko“ weiter unten)
function applyHome(){}
let comfort=()=>0;
STACK.hammer={name:'Schreinerhammer',type:'tool',desc:'In der Hand halten: Rechtsklick (Handy: ✋ im Haus) öffnet dein Möbellager. Im eigenen Haus ein Möbelstück anvisieren und [F]/✋ drücken baut es ab.',price:60,sell:20};
function furnAdd(id,n){P.furn=P.furn||{};P.furn[id]=(P.furn[id]||0)+(n||1);}G.furnAdd=furnAdd;
G.HR=HR;
const hasHammerHeld=()=>{const h=P.inv[P.sel];return h&&h.id==='hammer';};G.hasHammer=()=>hasHammerHeld();
function furnAt(){return null;}
G.sleepNow=()=>sleep();
function sleep(){const di=G.dayInfo();if(!(di.t>=450||di.t<20)){const hh=Math.floor((6+di.t/DAYLEN*24)%24);G.toast(`😴 Du bist noch nicht müde (${hh} Uhr). Schlafen kannst du ab 21 Uhr.`,'#ccc');return;}if(G.reviveNPCs)G.reviveNPCs();const n=Math.floor(P.dayT/DAYLEN);P.dayT=(di.t>=450?(n+1):n)*DAYLEN+28;const S=calc();P.hp=S.maxhp;P.sta=S.maxSta;P.mp=S.maxMp;P.poison=null;P.burn=null;const c=G.room&&G.room!==HR&&G.rentedHere&&G.rentedHere()?12:comfort();if(G.room!==HR)P.rent=null;P.rested={until:P.dayT+680,b:Math.min(30,c)};G.sleepFx=2.6;G.mons=G.mons.filter(m=>m.room===undefined&&false);sfx('quest');if(P.mount){const wasDead=P.mount.dead;P.mount.dead=0;P.mount.hp=mountMax();if(wasDead)setTimeout(()=>G.toast(`🐎 ${P.mount.name} ist im Stall wieder auf den Beinen!`,'#a5d6a7',true),1800);}
 setTimeout(()=>{G.toast(`☀ Guten Morgen! Ausgeruht: +${Math.min(30,c)} % Leben & Regeneration (Gemütlichkeit ${c})`,'#ffe9a0',true);if(P.pet&&G.homeBed()&&G.FDECO[G.homeBed().i].sh==='bedk')G.toast(`😺 ${P.pet.name} hat sich die ganze Nacht neben dich gekuschelt.`,'#ffd0e0');else if(P.pet)G.toast(`🐱 ${P.pet.name} hat im ${G.homeItems().some(it=>G.FDECO[it.i].sh==='basket')?'Körbchen':'Eck'} geschlafen.`,'#ffd0e0');},900);G.save();}
// Schreiner & Angler
const mkN=(o)=>{o.x=o.hx=(o.tx+.5)*TILE;o.y=o.hy=(o.ty+.5)*TILE;o.fx=0;o.fy=1;o.wt=0;o.vx=0;o.vy=0;o.anim=0;NPCS.push(o);return o;};
mkN({id:'holger',name:'Schreiner Holger',short:'Holger',abs:1,tx:CARPB.door.tx+1,ty:CARPB.y+CARPB.h+1,look:{body:'#7a5a3a',skin:'#e0b890',hair:'#8a5a2a',beard:'#8a5a2a'},persona:'Gemütlicher, etwas brummiger Schreiner aus Eichenhain. Baut Betten, Tische und Kamine und liebt den Duft von frischem Holz.',greet:['Holz lebt, mein Freund.','Mein Hobel ist mein bester Freund.']});
mkN({id:'runa',name:'Wächterin Runa',short:'Runa',lord:1,abs:1,tx:TP('nebel',0,-3).x,ty:TP('nebel',0,-3).y,look:{body:'#3a3050',skin:'#e8c8a8',hair:'#d8d8e8',helm:'#7a7290',cape:'#2a2240'},persona:'Kühle, unerschütterliche Wächterin von Nebelwacht, dem letzten Außenposten am Rand der Nebellande. Spricht knapp, kennt die Sucher und die Nebelzwerge, hasst Kaiser Valdrik, der den Nebel geweckt hat.',greet:['Der Nebel schläft nie. Wir auch nicht.','Halte deine Klinge bereit.','Nebelwacht steht – noch.']});

// v20: Anführer der neuen Königreiche
mkN({id:'sirka',name:'Häuptlingin Sirka',short:'Sirka',lord:1,abs:1,tx:TP('fell',5,-5).x,ty:TP('fell',5,-5).y,look:{body:'#5a2a1a',skin:'#f0d0b0',hair:'#c8692a',cape:'#3a5a2a'},persona:'Häuptlingin des Fellvolks in Rotfellhain, eine Fuchsfrau mit rotem Haar, Fuchsohren und buschigem Schweif. Klug, misstrauisch gegenüber Menschen, aber ehrenhaft. Das Fellvolk riecht den Aschenfluch und meidet deshalb die Menschenstädte. Die Schwarze Legion jagt ihre Jungen.',greet:['Deine Nase ist schlecht, Mensch, aber dein Herz scheint gut.','Das Fellvolk vergisst nie – weder Freund noch Feind.','Rotfellhain steht.']});
mkN({id:'svanhild',name:'Walküre Svanhild',short:'Svanhild',lord:1,abs:1,tx:TP('schild',5,-5).x,ty:TP('schild',5,-5).y,look:{body:'#d8dce8',skin:'#f4dcc4',hair:'#f0e0a0',helm:'#c8ccd2',cape:'#6a7aa8'},persona:'Anführerin der Walküren auf dem Schildhorst. Sie hat den Spieler einst am Aschenpass zurückgeschickt, weil sein Werk unvollendet war. Spricht feierlich, wählt die Gefallenen für Valhalla. Walküren dürfen keine Burg der Lebenden betreten.',greet:['Valhalla wartet, Ritter. Noch nicht.','Wir sehen alles, was unter dem Himmel geschieht.','Dein Werk ist noch nicht vollendet.']});
{const SP={sirka:['fox','#c8692a'],ruko:['fox','#b8602a'],mauz:['cat','#d9a060'],wuffel:['dog','#8a6a4a'],nala:['cat','#7a7a80'],tiko:['fox','#d07a32'],wache_fell:['wolf','#8a8a90']};
 for(const n of NPCS){const sp=SP[n.id];if(sp){n.look.ears=sp[0];n.look.tail=sp[0];n.look.fur=sp[1];n.look.hair=sp[1];n.look.skin=sp[0]==='wolf'||sp[0]==='dog'?'#e0b890':'#f0d0b0';n.look.beard=null;n.look.hat=null;n.folk=1;if(n.id==='wache_fell'){n.look.helm=null;n.look.body='#4a3a2a';}}
  if(['svanhild','brynja','eira','wache_schild'].indexOf(n.id)>=0){n.look.wings='#f4f2ec';n.look.helm=n.look.helm||'#c8ccd2';n.look.dress=0;n.look.cape=n.look.cape||'#6a7aa8';}}}
mkN({id:'odo',name:'Händler Odo',short:'Odo',abs:1,tx:TP('nebel',7,4).x,ty:TP('nebel',7,4).y,look:{body:'#4a4060',skin:'#d8b890',hair:'#6a5a4a',beard:'#6a5a4a',hat:'#3a3048'},persona:'Zwielichtiger, aber ehrlicher Händler in Nebelwacht. Verkauft Tränke und kauft Nebelbeute zu guten Preisen.',greet:['Große Tränke, frisch aus dem Kessel!','Was der Nebel ausspuckt, kaufe ich.']});
SHOPS.odo={n:'Odos Nebelladen',items:['potion2','potion','mpotion','bread','arrow','bolt']};
const ANG=BUILD.find(b=>b.id==='angler');
mkN({id:'fiete',name:'Angler Fiete',short:'Fiete',abs:1,tx:ANG.x+6,ty:ANG.y+7,look:{body:'#3a4a5a',skin:'#d9a878',hair:'#9a9a8a',beard:'#9a9a8a',hat:'#4a5a3a'},persona:'Einsamer, wortkarger alter Angler, der an seinem Weiher in den Wiesen westlich von Eichenhain lebt. Redet gern über Fische, Köder und Katzen. Misstraut Städtern. Er ist der Einzige außerhalb der Mauern, den der Aschenfluch verschont: Fließendes Wasser wäscht den Fluch ab, und er lebt seit Jahren am Bach.',greet:['Psst. Du verscheuchst die Fische.','Heute beißen sie …','Der Fluch? Der kommt nicht übers Wasser. Die Fische und ich, wir haben unsere Ruhe.','Mein Weiher wird vom Bach gespeist. Fließendes Wasser – da hat der Aschenfluch nichts zu melden.']});
JOBS.holger=[['door:h7','saw',[6,10]],['home','idle',[3,5]],['door:h7','saw',[5,8]]];JOBS.fiete=[['home','fish',[12,20]],['door:angler','idle',[3,5]]];
SHOPS.fiete={n:'Fietes Angelkram',items:['bread','potion','arrow']};
const killsOf=s=>{let n=0;for(const k in P.kills||{})if(k.indexOf(s)>=0)n+=P.kills[k];return n;};
// Außentruhen
const OCH=[{id:'tut',tx:VCX+(STADT?118:SEEH?138:56),ty:VCY+(STADT?8:SEEH?16:6),loot:'small'},{id:'can1',tx:458,ty:918,loot:'canyon'},{id:'can2',tx:654,ty:944,loot:'canyon'},{id:'bait',tx:722,ty:948,loot:'bait'},{id:'summit',tx:G.SUMMIT.x+2,ty:G.SUMMIT.y-1,loot:'summit'},{id:'abbeyring',tx:HERALDRING()[0][0]-5,ty:HERALDRING()[0][1]+2,loot:'canyon'},{id:'pyrring',tx:HERALDRING()[1][0]+6,ty:HERALDRING()[1][1]+4,loot:'canyon'}];
for(const c of OCH){const t=tileAt(c.tx,c.ty);if(t!==T.LEDGE&&SOLIDS[t])map[c.ty*W+c.tx]=T.DIRT;}G.OCH=OCH;
function openOCH(c){P.och=P.och||{};if(P.och[c.id])return;P.och[c.id]=1;sfx('chest');const L=Math.max(P.level,zoneLevel(c.tx,c.ty)),D=G.D();const gold=n=>{P.gold+=n;G.floats.push({x:P.x,y:P.y-40,t:`+${n} Gold`,c:'#ffd54a',life:1});G.invDirty=true;};
 if(c.loot==='small'){gold(30);give(mkStack('potion',1));give(mkStack('arrow',20));G.tip('🦘 Gut gesprungen! Mit '+(G.ui&&G.ui.isPc&&G.ui.isPc()?'der Leertaste':'dem ⤒-Knopf')+' kommst du auf Felsstufen.','jump');G.toast('💰 Versteck gefunden!','#ffe0a0');}
 else if(c.loot==='bait'){gold(30);P.q.anglerBait=1;G.toast('🎣 Fietes goldener Köder! Bring ihn zum Angler am Weiher westlich von Eichenhain.','#ffd54a',true);sfx('quest');}
 else if(c.loot==='secret'){gold(rint(L*8,L*16));const rar=Math.max(3,rollRar(D.M+.5));give(lootItem(pick(ALLK),L+D.ilvl+2,rar,{src:'Geheimes Versteck'}));if(Math.random()<.5)give(mkStack('potion2',1));sfx('rare');G.toast('🗝 Ein geheimes Versteck! Erkunden lohnt sich.','#ffd54a',true);}
 else if(c.loot==='summit'){gold(250);give(lootItem(pick(ALLK),L+3,4,{src:'Frostgipfel'}));}
 else{gold(rint(L*6,L*12));const rar=Math.max(2,rollRar(D.M));give(lootItem(pick(ALLK),L+D.ilvl+2,rar,{src:'Versteckte Truhe'}));if(Math.random()<.6)give(mkStack('potion2',1));}}
// Frostherz
function takeFrost(){if(P.frost){G.toast('❄ Das Frostherz pulsiert in deinem Gepäck.','#b3e5fc');return;}P.frost=1;sfx('quest');G.flashT=1;give(genItem('amulet',Math.max(P.level,18),4,{name:'Frostherz',f:'hp',ufx:{},ud:'Halbiert Drachenfeuer und Verbrennungen'}));G.toast('❄ Du hast das FROSTHERZ! Ignaroks Feuer kann dir jetzt nur noch halb so viel anhaben.','#81d4fa',true);G.save();}
// Angeln
const FISH={trout:['Forelle',30,4],carp:['Karpfen',35,5],salmon:['Lachs',55,9],pike:['Hecht',70,14],goldfish:['Goldfisch',10,120],cfish:['Schluchtforelle',80,25]};
for(const k in FISH){const f=FISH[k];STACK[k]={name:f[0],type:'food',heal:f[1],fish:1,desc:`Fisch: heilt ${f[1]} LP. Katzen lieben ${f[0]==='Goldfisch'?'ihn (aber er ist sehr wertvoll)':'ihn'}! Tippen zum Essen.`,price:f[2]*3,sell:f[2]};}
STACK.boot={name:'Alter Stiefel',type:'junk',desc:'Nass und muffig. Vielleicht kauft ihn jemand …',price:2,sell:1};STACK.kelp={name:'Seetang',type:'junk',desc:'Glitschig.',price:1,sell:1};
STACK.rod={name:'Angelrute',type:'tool',desc:'Auswählen und mit ⚔/Linksklick zum Wasser hin auswerfen. Zuckt der Schwimmer („!“), sofort nochmal drücken!',price:0,sell:8};
STACK.bottle={name:'Flaschenpost',type:'food',open:1,desc:'Eine verkorkte Flasche. Tippen zum Öffnen.',price:0,sell:5};
const isFish=id=>!!FISH[id];G.isFish=isFish;
function fishAct(){const f=G.fish;if(f){if(f.st==='bite'){catchFish();return;}G.fish=null;G.toast('Eingeholt.','#ccc');return;}
 let wt=null;for(let d=1.2;d<=3.6;d+=.4){const x=P.x+P.fx*d*TILE,y=P.y+P.fy*d*TILE,t=tileAt(Math.floor(x/TILE),Math.floor(y/TILE));if(t===T.WATER){wt={x,y,t};break;}}
 if(!wt){G.toast('🎣 Schau zum Wasser, um die Angel auszuwerfen.','#ccc');return;}P.swing=.22;G.fish={x:wt.x,y:wt.y,t:0,bite:rnd(2.5,7),st:'wait',bx:P.x,by:P.y};sfx('swing');}
function catchFish(){const f=G.fish;G.fish=null;const ctx=tileAt(Math.floor(f.x/TILE),Math.floor(f.y/TILE));const can=f.y/TILE>440&&f.y/TILE<490&&f.x/TILE>200&&f.x/TILE<400;const night=G.dayInfo().night,lk=1+(G.S.luck||0)/100+(P.pet?.05:0);const r=Math.random()/lk;let it=null,msg='';
 if(r<.035){const sp=Math.random();if(sp<.4){it=mkStack('bottle',1);msg='📜 Eine Flaschenpost!';}else if(sp<.75){it=genItem('ring',P.level+2,4,{name:'Ring des Anglerglücks',f:'luck',ufx:{crit:5},ud:'+5 % Krit, mehr Glück beim Angeln'});msg='💍 Etwas glänzt am Haken!';}else{it=genItem('weapon',P.level+2,3+(Math.random()<.3?1:0),{kind:'spear',name:'Dreizack der Tiefe',ufx:{slow:1},ud:'verlangsamt Gegner'});msg='🔱 Ein Dreizack aus der Tiefe!';}}
 else if(r<.14){if(Math.random()<.5){P.gold+=rint(10,60);msg='💰 Ein Beutel voller Münzen!';}else{it=Math.random()<.5?mkStack('potion',1):mkStack('mpotion',1);msg='🧪 Eine Flasche treibt herbei.';}}
 else if(r<.28){it=mkStack(Math.random()<.5?'boot':'kelp',1);msg='🥾 Nur Müll …';}
 else{const roll=Math.random()*lk*(night?1.25:1);const id=can&&Math.random()<.35?'cfish':roll>1.18?'goldfish':roll>1.05?'pike':roll>.85?'salmon':roll>.45?'carp':'trout';it=mkStack(id,1);msg=`🐟 ${STACK[id].name} gefangen!`;}
 if(it)give(it);G.toast(msg,'#81d4fa');sfx('pickup');P.q.fishN=(P.q.fishN||0)+1;for(let i=0;i<10;i++)G.parts.push({x:f.x+rnd(-8,8),y:f.y,z:4,vx:rnd(-50,50),vy:rnd(-80,-20),life:.5,c:'#9be7ff'});}
G.fishTick=dt=>{const f=G.fish;if(!f)return;const h=P.inv[P.sel];if(!h||h.id!=='rod'||P.dead||Math.hypot(P.x-f.bx,P.y-f.by)>TILE*2.5){G.fish=null;return;}f.t+=dt;if(f.st==='wait'&&f.t>=f.bite){f.st='bite';f.bt=0;sfx('bell');G.floats.push({x:f.x,y:f.y-20,t:'!',c:'#ffeb3b',life:.8});}else if(f.st==='bite'){f.bt+=dt;if(f.bt>.95){f.st='wait';f.t=0;f.bite=rnd(2.5,6);G.toast('💨 Der Fisch ist entwischt!','#ccc');}}};
// Katzen
const CATC=['#d08a3a','#2a2a2a','#9a9a9a','#e8e0d0','#a0582a','#5a4a3a'],CATN=['Mieze','Minka','Felix','Tiger','Luna','Schnurri','Pfote','Mohrle'];
function spawnCats(){G.CATS=[];for(let i=0;i<6;i++){for(let k=0;k<30;k++){const x=VCX+rint(-24,24),y=VCY+rint(-14,24);if(walkTile(x,y)&&!SOLIDS[tileAt(x,y)]&&tileAt(x,y)!==T.WATER){G.CATS.push({x:(x+.5)*TILE,y:(y+.5)*TILE,fx:0,fy:1,c:CATC[i%CATC.length],wt:0,path:null,anim:Math.random()*9,moving:false,sit:0});break;}}}}
G.spawnCats=spawnCats;
function catTick(c,dt,pet){c.anim+=dt;if(pet){const inR=!!G.room;const tx=P.x-P.fx*24,ty=P.y-P.fy*24+6,d=Math.hypot(tx-c.x,ty-c.y);if(c.room!==G.room||d>TILE*9){c.x=P.x-P.fx*20;c.y=P.y+14;c.room=G.room;}
  if(inR&&G.room===HR&&G.dayInfo().night&&G.homeBed&&G.homeBed()&&G.FDECO[G.homeBed().i].sh==='bedk'){const b=G.homeFoot('bed');if(b.length){c.x=(b[1][0]+.5)*TILE;c.y=(b[0][1]+.7)*TILE;c.moving=false;c.lie=1;return;}}c.lie=0;
  if(d>20){const sp=Math.min(d,(d>60?P.sprint?230:150:80)*dt);c.x+=(tx-c.x)/d*sp;c.y+=(ty-c.y)/d*sp;c.fx=(tx-c.x)/d;c.fy=(ty-c.y)/d;c.moving=true;}else c.moving=false;return;}
 if(c.scared>0){c.scared-=dt;c.sit=0;const dx=c.x-P.x,dy=c.y-P.y,d=Math.hypot(dx,dy)||1;if(d<TILE*7){const sp=140*dt,nx=c.x+dx/d*sp,ny=c.y+dy/d*sp;if(canMove(nx,ny,6)){c.x=nx;c.y=ny;}else if(canMove(nx,c.y,6))c.x=nx;else if(canMove(c.x,ny,6))c.y=ny;c.fx=dx/d;c.fy=dy/d;c.moving=true;}else c.moving=false;return;}
 if(c.path&&c.path.length){const [px,py]=c.path[0];const gx=(px+.5)*TILE,gy=(py+.5)*TILE,dx=gx-c.x,dy=gy-c.y,dd=Math.hypot(dx,dy),sp=34*dt;if(dd<=sp){c.x=gx;c.y=gy;c.path.shift();}else{c.x+=dx/dd*sp;c.y+=dy/dd*sp;c.fx=dx/dd;c.fy=dy/dd;}c.moving=true;return;}
 c.moving=false;c.wt-=dt;if(c.wt<=0){c.wt=rnd(3,9);c.sit=Math.random()<.5?1:0;if(Math.random()<.7){const tx=Math.floor(c.x/TILE)+rint(-5,5),ty=Math.floor(c.y/TILE)+rint(-5,5);if(cV(tx,ty)<RV-2)c.path=npcPath(c,tx,ty);}}}
function feedCat(c){const fid=['trout','carp','salmon','pike','cfish','goldfish'].find(id=>countItem(id)>0);if(!fid){G.toast('🐱 Die Katze schnurrt kurz … Mit Fisch könntest du sie zähmen!','#ffd0e0');for(let i=0;i<3;i++)G.parts.push({x:c.x,y:c.y-10,z:16,vx:rnd(-20,20),vy:-30,life:.8,c:'#ff8fb0',k:'heart'});return;}
 if(P.pet){G.toast(`🐱 Du hast schon ${P.pet.name}. Die Katze frisst trotzdem gern.`,'#ffd0e0');removeItem(fid,1);return;}
 removeItem(fid,1);c.trust=(c.trust||0)+(fid==='salmon'||fid==='pike'||fid==='cfish'||fid==='goldfish'?2:1);for(let i=0;i<6;i++)G.parts.push({x:c.x+rnd(-6,6),y:c.y-10,z:16,vx:rnd(-20,20),vy:-40,life:.9,c:'#ff6f9a',k:'heart'});
 if(c.trust>=3){const nm=pick(CATN);P.pet={c:c.c,name:nm};G.CATS=G.CATS.filter(q=>q!==c);G.PET={x:c.x,y:c.y,fx:0,fy:1,c:c.c,anim:0,room:G.room,pet:1};sfx('quest');G.flashT=.6;G.toast(`😻 Die Katze folgt dir jetzt! Du nennst sie „${nm}“. (+5 % Glück)`,'#ff8fb0',true);G.save();}
 else{G.toast(`🐟 Die Katze frisst und schnurrt … (${c.trust}/3 Vertrauen)`,'#ffd0e0');sfx('pickup');}}
// Tagesablauf der Dorfbewohner
{const DLV={hut:6,wolfden:8,cellar:19,banditcave:21,wtower:15,grotto:17,dwarf:48,mistgate:75,kristall:55,huegelgrab:31};for(const r of ROOMS)if(r.dungeon&&DLV[r.id])r.lvl=DLV[r.id];}
for(const r of ROOMS){if(r.dungeon||r.player||r.kind==='barn')continue;let beds=0;for(let y=r.y0;y<r.y0+r.h;y++)for(let x=r.x0;x<r.x0+r.w;x++)if(tileAt(x,y)===T.BED)beds++;if(beds)continue;const want=r.b&&(r.b.id==='tavern'||r.b.id==='jarl')?3:r.b&&r.b.kind==='keep'?1:1;let placed=0;const fl=t=>t===T.WOOD||t===T.STONEF;
 for(let k=0;k<r.w&&placed<want;k++){const x=k%2?r.x0+r.w-1-Math.floor(k/2):r.x0+Math.floor(k/2);if(Math.abs(x-r.door.tx)<1)continue;const y=r.y0+r.h-2;if(fl(tileAt(x,y))&&fl(tileAt(x,y+1))&&tileAt(x,y+2)!==T.DOOR){map[y*W+x]=T.BED;map[(y+1)*W+x]=T.BED;placed++;}}}
const TAVS=BUILD.filter(b=>b.room&&(b.id==='tavern'||b.id==='jarl'||/taverne|schenke|gasthaus/i.test(b.name||'')));
function houseOf(n){if(n._house!==undefined)return n._house;if(STADT&&EWOHN[n.id])return n._house=BUILD.find(b=>b.id===EWOHN[n.id]);if(n.id==='konrad'||n.id==='otto'){n._house=BUILD.find(b=>b.id==='guard')||null;if(n._house)return n._house;}let best=null,bd=12;const hx=n.hx/TILE,hy=n.hy/TILE;for(const b of BUILD){if(!b.room||b.kind==='barn'||b.wild&&b.id!=='angler'||b.player||b.kind==='chapel'&&n.id!=='anselm'||b.kind==='keep'&&!(n.id==='aldric'))continue;const d=Math.hypot(b.door.tx-hx,b.y+b.h-hy);if(d<bd){bd=d;best=b;}}if(n.id==='aldric')best=BUILD.find(b=>b.id==='keep');if(n.id==='anselm')best=BUILD.find(b=>b.id==='chapel')||best;n._house=best;return best;}
function tavOf(n){let best=null,bd=70;for(const b of TAVS){const d=Math.hypot(b.door.tx-n.hx/TILE,b.door.ty-n.hy/TILE);if(d<bd){bd=d;best=b;}}return best;}
const ROLE={hilda:['anvil','hammer'],bernd:['hearth','knead'],mara:['shelf','brew'],anselm:['altar','pray'],durin:['anvil','hammer'],holger:['table','saw'],aldric:['throne','sit'],samira:['throne','sit'],liv:['table','eat'],aldwin:['table','eat'],jarl:['throne','sit']};
const FT={bed:T.BED,table:T.TABLE,hearth:T.HEARTH,shelf:T.SHELF,altar:T.ALTAR,anvil:T.ANVIL,throne:T.THRONE,pew:T.PEW,desk:T.DESK,bench:T.BENCH,divan:T.DIVAN,loom:T.LOOM,wheel:T.WHEEL,oven:T.OVEN,cauldron:T.CAULDRON,counter:T.COUNTER};
function phase(t){return t>=505||t<22?'sleep':t<75?'morning':t<370?'work':t<465?'social':'home';}
G.SOLIDS=SOLIDS;G.ablauf={npcPath:(...a)=>npcPath(...a),stepPath:(...a)=>stepPath(...a),want:(...a)=>want(...a),houseOf:n=>houseOf(n),tavOf:n=>tavOf(n),npcs:()=>NPCS}; // für tagesablauf.js
// Wo eine Figur um diese Zeit sein will. Arbeit und Andacht stehen hier, Abend und Nacht in tagesablauf.js (Fürsten halten sich an den alten festen Plan)
function want(n,t,dayO){const ph=phase(t),h=houseOf(n);if(n.id==='elara')return null;const day=dayO!=null?dayO:Math.floor(((P&&P.dayT)||0)/DAYLEN),r=h2(n.id.length*31+n.id.charCodeAt(0),day,991),wd=((day%7)+7)%7;
 {const J=G.jobNow&&G.jobNow(n,t,wd);if(J)return J;}
 const daheim=()=>{const ro=ROLE[n.id];if(ro&&(ph!=='social'||r<.86))return{b:ro[0]==='altar'&&n.id==='anselm'?BUILD.find(b=>b.id==='chapel'):h,spot:ro[0],act:ro[1]};return{b:h,spot:r<.5?'table':r<.75?'hearth':'any',act:r<.5?'eat':'warm'};};
 if(!h)return null;const fest=n.lord||n.id==='aldric';
 if(!fest&&G.abendWant){const a=G.abendWant(n,t,day,h,daheim);if(a)return a;}
 if(G.weekWant){const ww=G.weekWant(n,t,h,r,wd);if(ww)return ww;}
 if(!fest||ph==='work')return null;if(ph==='sleep')return{b:h,spot:'bed',act:'sleep'};if(ph==='social'&&r<.72)return null;
 return daheim();}
function spotIn(r,kind,n){if(kind&&typeof kind==='object'){if(kind.bed){const s=G.nbBed(r,kind.x,kind.y+1);return{fx:kind.x,fy:kind.y,sx:s[0],sy:s[1]};}return{fx:kind.x,fy:kind.y+1,sx:kind.x,sy:kind.y};}const want=FT[kind];const c=[];for(let y=r.y0;y<r.y0+r.h;y++)for(let x=r.x0;x<r.x0+r.w;x++){const t=tileAt(x,y);if(want!=null&&t!==want)continue;if(want==null){if(!SOLIDS[t]&&t!==T.DOOR)c.push({fx:x,fy:y,sx:x,sy:y});continue;}for(const [dx,dy] of [[0,1],[0,-1],[1,0],[-1,0]]){const ax=x+dx,ay=y+dy;if(ax<r.x0||ay<r.y0||ax>=r.x0+r.w||ay>=r.y0+r.h)continue;const at=tileAt(ax,ay);if(!SOLIDS[at]&&at!==T.DOOR)c.push({fx:x,fy:y,sx:ax,sy:ay});}}
 if(!c.length)return null;
 // Ein Bett ist zwei Felder lang und hat Platz für eine Person. Ist an Bett, Tisch oder Feuer nichts frei, gibt es null, dann wird irgendein freier Platz im Raum gesucht
 const bett=kind==='bed',key=q=>{if(!bett)return q.sx+','+q.sy;let o=q.fy;while(tileAt(q.fx,o-1)===T.BED)o--;return 'b'+q.fx+','+(o+((q.fy-o)>>1)*2);};
 const taken=new Set();for(const q of NPCS)if(q!==n&&q.spot&&q.loc===r)taken.add(key(q.spot));const free=c.filter(q=>!taken.has(key(q)));if(!free.length&&kind!=='any')return null;let L=free.length?free:c;
 if(kind==='table'){const st=L.filter(q=>q.sx===q.fx);if(st.length)L=st;} // Stühle stehen vor und hinter dem Tisch
 return L[Math.floor(h2(n.id.length,n.id.charCodeAt(1)||3,77)*L.length)%L.length];}
function goTo(n,x,y){n.path=npcPath(n,x,y)||[];n.moving=true;}
// v58: NPCs stehen nicht ineinander – wer still steht, macht Platz; wer festhängt, hört auf zu laufen
let sepT=0;function npcSep(dt){sepT-=dt;if(sepT>0)return;sepT=.35;const L=G.nah('NPCS').filter(n=>!n.dead&&!n.lie&&!n.sit&&!(n.posed&&n.loc)&&G.npcVisible(n)&&Math.hypot(n.x-P.x,n.y-P.y)<TILE*45);
 for(const n of L){if(n.moving){const d=Math.hypot(n.x-(n._wx||0),n.y-(n._wy||0));n._ws=d<2?(n._ws||0)+.35:0;n._wx=n.x;n._wy=n.y;if(n._ws>1.4){n.path=[];n.moving=false;n._ws=0;}}}
 for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){const a=L[i],b=L[j];if((a.loc||null)!==(b.loc||null))continue;const dx=b.x-a.x,dy=b.y-a.y,d=Math.hypot(dx,dy);if(d>=22)continue;const m=(a.moving&&!b.moving)?b:(b.moving&&!a.moving)?a:(a.lord||a.guard||a.post)?b:b;if(m.moving||m===G.ui&&0)continue;const tx0=Math.floor(m.x/TILE),ty0=Math.floor(m.y/TILE);let best=null,bd=1e9;for(const [ox,oy] of [[1,0],[-1,0],[0,1],[0,-1],[1,1],[-1,1],[1,-1],[-1,-1]]){const tx=tx0+ox,ty=ty0+oy;if(m.loc?false:!walkTile(tx,ty))continue;const cx=(tx+.5)*TILE,cy=(ty+.5)*TILE;if(L.some(o=>o!==m&&Math.hypot(o.x-cx,o.y-cy)<22))continue;const dd=Math.hypot(cx-m.x,cy-m.y);if(dd<bd){bd=dd;best=[tx,ty];}}if(best&&!m.loc&&!(G.ui&&G.ui.dlgNpc===m))m.path=[best];}}
// Ein Schritt auf dem Weg. Kommt jemand entgegen oder steht im Weg, geht die Figur ein Stück neben der Feldmitte (rechts vorbei),
// kreuzt jemand, wartet eine der beiden kurz. Wo nur ein Feld frei ist, reicht der Platz im Feld, zur Not schlüpfen sie aneinander vorbei
const WEICH=.18;
function schau(n,hx,hy){let ax=0,ay=0,br=1,nd=1e9;const seit=(m,weit)=>{const rx=-hy,ry=hx,tx=Math.floor((n.x+hx*20)/TILE+rx*m),ty=Math.floor((n.y+hy*20)/TILE+ry*m),frei=weit&&walkTile(tx,ty)&&walkTile(Math.floor(n.x/TILE+rx*m),Math.floor(n.y/TILE+ry*m));const w=(frei?weit:12)*m;ax=rx*w;ay=ry*w;return frei;};
 const pruef=(o,ox,oy,held)=>{const dx=ox-n.x,dy=oy-n.y,vor=dx*hx+dy*hy,quer=-dx*hy+dy*hx,d=Math.hypot(dx,dy);if(d>74||vor<-8||Math.abs(quer)>27||d>=nd)return;const geht=!held&&o.moving&&o.path&&o.path.length,gl=geht?(o._rx||0)*hx+(o._ry||0)*hy:0;
  if(geht&&gl>.5){if(vor>2&&d<30){br=Math.min(br,.45);}return;} // jemand geht voraus: nicht auflaufen
  if(geht&&gl>-.5){if(d<46&&vor>0&&!((o._wart||0)>0)&&n._saatW>o._saatW&&(n._wart||0)<1.4)br=Math.min(br,.12);return;} // Wege kreuzen sich
  nd=d;if(geht)seit(1,17);else{const m=quer>1?-1:quer<-1?1:1;if(!seit(m,23))seit(-m,23);}};
 for(const o of G.nah('NPCS'))if(o!==n&&!o.dead&&!o.lie&&(o.loc||null)===(n.loc||null)&&Math.abs(o.x-n.x)<74&&Math.abs(o.y-n.y)<74&&G.npcVisible(o))pruef(o,o.x,o.y,false);
 if((G.room||null)===(n.loc||null)&&Math.abs(P.x-n.x)<74)pruef(null,P.x,P.y,true);
 n._ax=ax;n._ay=ay;n._br=br;if(ax||ay)n._halt=.5;}
function geh(n,v,dt,frei){const [px,py]=n.path[0],mx=(px+.5)*TILE,my=(py+.5)*TILE;if(n._saatW==null)n._saatW=h2(n.id.length,n.id.charCodeAt(0)*31+n.id.charCodeAt(n.id.length-1),n.id.charCodeAt(1)||7);
 if(Math.hypot(P.x-n.x,P.y-n.y)<TILE*30||n.loc&&n.loc===G.room){n._sT=(n._sT||0)-dt;if(n._sT<=0){n._sT=WEICH*(.8+n._saatW*.4);const l=Math.hypot(mx-n.x,my-n.y)||1;const alt=[n._ax||0,n._ay||0];let hx=n._rx||0,hy=n._ry||0; /* eigene Laufrichtung, fx zeigt nahe am Helden zu ihm */if(!n.moving||hx*(mx-n.x)+hy*(my-n.y)<=0){hx=(mx-n.x)/l;hy=(my-n.y)/l;}if(Math.abs(hx)>Math.abs(hy)*1.8){hx=Math.sign(hx);hy=0;}else if(Math.abs(hy)>Math.abs(hx)*1.8){hy=Math.sign(hy);hx=0;}schau(n,hx,hy);if(!n._ax&&!n._ay&&n._halt>0){n._ax=alt[0];n._ay=alt[1];}}
  n._halt=(n._halt||0)-dt;n._wart=n._br<.3?(n._wart||0)+dt:Math.max(0,(n._wart||0)-dt*.5);}else{n._ax=n._ay=0;n._br=1;n._wart=0;}
 if((n._ax||n._ay)&&n.path.length>1){const q=n.path[1],ux=q[0]-px,uy=q[1]-py;if(Math.abs(ux)+Math.abs(uy)===1&&(mx-n.x)*ux+(my-n.y)*uy<14&&Math.abs((mx-n.x)*uy-(my-n.y)*ux)<15&&walkTile(q[0],q[1])){n.path.shift();return geh(n,v,dt,frei);}} // schräg vorbei statt seitwärts treten
 const ende=n.path.length<2&&!frei, /* wer frei umhergeht, bleibt am Ziel neben anderen stehen, an Türen und Möbeln zählt die Feldmitte */gx=mx+(ende?0:n._ax||0),gy=my+(ende?0:n._ay||0),dx=gx-n.x,dy=gy-n.y,d=Math.hypot(dx,dy),sp=v*(n._wart>1.4?1:n._br||1)*dt;
 if(d<=sp){n.x=gx;n.y=gy;n.path.shift();}else{n.x+=dx/d*sp;n.y+=dy/d*sp;n.fx=n._rx=dx/d;n.fy=n._ry=dy/d;}n.moving=true;}
function stepPath(n,dt){if(!n.path||!n.path.length)return false;geh(n,n.child?62:44,dt);n.anim+=dt;return true;}
function clearPose(n){n.lie=0;n.sit=0;n.spot=null;n.ract=null;n.act=null;}
function enterB(n,b){const r=b.room;n.loc=r;n.x=(r.door.tx+.5)*TILE;n.y=(r.door.ty-.5)*TILE;n.path=[];}
function leaveB(n){const r=n.loc;n.loc=null;const b=r.b;n.x=(b.door.tx+.5)*TILE;n.y=(b.y+b.h+.6)*TILE;n.path=[];clearPose(n);n.posed=0;n.job=null;}
G.routine=(n,dt,dn)=>{if(n.abs&&n.id==='elara')return false;const di=G.dayInfo(),w=want(n,di.t);n.wacht=!!w&&w.act==='guard';const near=dn<TILE*40;
 if(!near){n._ft=(n._ft||0)-dt;if(n._ft>0)return !!(w||n.loc);n._ft=2.5;if(w&&w.b&&w.b.room){if(n.loc!==w.b.room){n.loc=w.b.room;}if(n.spot&&n.ract===w.act&&n.posed&&n.loc===w.b.room){n.path=[];return true;}const s=spotIn(n.loc,w.spot,n)||spotIn(n.loc,'any',n);clearPose(n);n.path=[];n.moving=false;if(s){n.spot=s;n.x=(s.sx+.5)*TILE;n.y=(s.sy+.5)*TILE;n.ract=w.act;applyPose(n,s);}return true;}if(n.loc){leaveB(n);n.path=[];if(n.hx!=null&&n.hx<WW*TILE){n.x=n.hx;n.y=n.hy;}}if(n.lord||n.id==='aldric'){n.x=n.hx;n.y=n.hy;}return false;}
 if(dn>=70)n._hoe=0;else if(!n.lie&&(!n.path||!n.path.length)){n.moving=false;const da=w&&w.b&&w.b.room?n.loc===w.b.room:!n.loc;if(da||(n._hoe=(n._hoe||0)+dt)<3.5)return !!(w||n.loc);} // bleibt höflich stehen, geht nach kurzer Zeit aber weiter, auch wenn der Held in der Tür steht
 if(G.ui&&G.ui.dlgNpc===n){n.moving=false;return true;}
 if(!w||!w.b||!w.b.room){if(n.loc){const r=n.loc;if(n.lie||n.sit)clearPose(n);const tx=r.door.tx,ty=r.door.ty-1;if(Math.floor(n.x/TILE)===tx&&Math.floor(n.y/TILE)===ty){leaveB(n);return true;}if(!n.path||!n.path.length)goTo(n,tx,ty);if(!stepPath(n,dt)){n.x=(tx+.5)*TILE;n.y=(ty+.5)*TILE;}return true;}
  if((n.lord||n.id==='aldric')&&!JOBS[n.id]){const d=Math.hypot(n.x-n.hx,n.y-n.hy);if(d>8){if(!n.path||!n.path.length)goTo(n,Math.floor(n.hx/TILE),Math.floor(n.hy/TILE));if(!stepPath(n,dt)){n.x=n.hx;n.y=n.hy;}return true;}}return false;}
 const R0=w.b.room;
 if(n.loc!==R0){if(n.loc){const r=n.loc;if(n.lie||n.sit)clearPose(n);const tx=r.door.tx,ty=r.door.ty-1;if(Math.floor(n.x/TILE)===tx&&Math.floor(n.y/TILE)===ty){leaveB(n);return true;}if(!n.path||!n.path.length)goTo(n,tx,ty);if(!stepPath(n,dt)){n.x=(tx+.5)*TILE;n.y=(ty+.5)*TILE;}return true;}
  const b=w.b,tx=b.door.tx,ty=b.y+b.h;if(Math.abs(Math.floor(n.x/TILE)-tx)<=0&&Math.abs(Math.floor(n.y/TILE)-ty)<=1){enterB(n,b);return true;}n.act=null;n.job=null;if(!n.path||!n.path.length||n._goal!==b.id){n._goal=b.id;goTo(n,tx,ty);if(!n.path.length){n.x=(tx+.5)*TILE;n.y=(ty+.5)*TILE;}}if(!stepPath(n,dt)&&n.path&&!n.path.length&&!(Math.floor(n.y/TILE)>=ty-1)){n.x=(tx+.5)*TILE;n.y=(ty+.5)*TILE;}return true;}
 if(n.spot&&n.ract===w.act){if(!n.posed&&stepPath(n,dt))return true;if(!n.posed){n.path=[];applyPose(n,n.spot);}n.moving=false;poseAct(n,dt);return true;}
 clearPose(n);n.posed=0;const s=spotIn(R0,w.spot,n)||spotIn(R0,'any',n);if(!s)return true;n.spot=s;n.ract=w.act;goTo(n,s.sx,s.sy);if(!n.path.length){n.x=(s.sx+.5)*TILE;n.y=(s.sy+.5)*TILE;}return true;};
const SITZT=new Set(['drink','eat','sit','read','write','sew','count','mend']);
function applyPose(n,s){n.posed=1;const dx=s.fx-s.sx,dy=s.fy-s.sy,l=Math.hypot(dx,dy)||1;n.fx=dx/l||0;n.fy=dy/l||1;if(n.ract==='sleep'){n.lie=1;let top=s.fy;while(tileAt(s.fx,top-1)===T.BED)top--;const by=top+Math.floor((s.fy-top)/2)*2+1;n.x=(s.fx+.5)*TILE;n.y=(Math.min(by,s.fy+1)+.5)*TILE;if(tileAt(s.fx,Math.floor(n.y/TILE))!==T.BED)n.y=(s.fy+.5)*TILE;}else if(SITZT.has(n.ract)){n.sit=1;if(n.ract!=='sit'&&n.loc&&s.sx===s.fx&&tileAt(s.fx,s.fy)===T.TABLE)n.y=(s.sy+.5+n.fy*.34)*TILE; /* auf den Stuhl rücken */if(n.ract==='sit'){n.x=(s.fx+.5)*TILE;n.y=(s.fy+.62)*TILE;n.fx=0;n.fy=1;}}n.act=n.ract==='hammer'?'hammer':n.ract==='play'?'play':n.ract==='saw'?'hammer':n.ract==='knead'?'hoe':n.ract==='brew'?'heal':n.ract==='pray'?'pray':null;n.moving=false;}
function poseAct(n,dt){n.moving=false;n.actT=(n.actT||0)+dt;if(n.actT>1.3){n.actT=0;if(n.lie)G.parts.push({x:n.x+8,y:n.y-14,z:22,vx:8,vy:-18,life:1.2,c:'#cfd8ff',txt:'z'});else if(n.ract==='drink'&&Math.random()<.3)G.parts.push({x:n.x,y:n.y-10,z:26,vx:0,vy:-20,life:.8,c:'#ffd54a'});else if(n.ract==='play'){G.parts.push({x:n.x+rnd(-6,6),y:n.y-6,z:30,vx:rnd(-20,20),vy:-40,life:.9,c:'#ffe9a0'});}else if(n.ract==='brew')G.parts.push({x:n.x+n.fx*12,y:n.y+n.fy*12,z:18,vx:0,vy:-30,life:.8,c:'#7fff9a'});else if(n.ract==='hammer'||n.ract==='saw'){for(let i=0;i<4;i++)G.parts.push({x:n.x+n.fx*14,y:n.y+n.fy*14,z:14,vx:rnd(-60,60),vy:rnd(-60,20),life:.3,c:n.ract==='saw'?'#c8a070':'#ffb04a'});}}}
G.npcPose=n=>n.lie?'lie':n.sit?'sit':null;
// ===================== Kriminalität: Diebstahl, Angriffe, Kopfgeld, Wachen =====================
const GUARDS=new Set(['otto','konrad','dieter','ilse','gerd','wache_frost','wache_moor','wache_wald','wache_sand']);
const isGuard=n=>!!n&&(GUARDS.has(n.id)||!!n.guard);G.isGuard=isGuard;
const QUESTNPC=()=>{const s2=new Set(['mara','aldric','elara','gunnar','hilda','bernd','greta','holger','fiete','liv','ragna','samira','aldwin','brann','konrad','otto']);for(const k in SQ)s2.add(SQ[k].npc);return s2;};
const killable=n=>!!n.town&&!SHOPS[n.id]&&!isGuard(n)&&!QUESTNPC().has(n.id);
const STEALT=new Set([T.BARREL,T.CRATE,T.SACK,T.SHELF]);
const dayNo=()=>Math.floor((P.dayT||0)/720);
function witnesses(){const out=[];for(const n of NPCS){if(n.dead||n.ko>0||n.lie||!G.npcVisible(n))continue;if(G.room?n.loc!==G.room:!!n.loc)continue;if(G.room||Math.hypot(n.x-P.x,n.y-P.y)<TILE*8)out.push(n);}out.sort((a,b)=>(isGuard(b)?1:0)-(isGuard(a)?1:0));return out;}
// Fahndungsstufe (Sterne) aus dem Kopfgeld; Wachen werden mit der Stufe stärker
const wanted=()=>{const b=P.bounty||0;return b<=0?0:b<100?1:b<250?2:b<500?3:b<900?4:5;};G.wanted=wanted;
const guardLvl=()=>Math.max(2,P.level+wanted());G.guardLvl=guardLvl;
const hostile=()=>P.bounty>0&&(wanted()>=2||!!P.guardHostile);G.guardHostile=hostile;
function jail(why){G.reviveNPCs();const fine=Math.floor(P.gold*.25)+Math.min(Math.floor(P.gold*.75),Math.round((P.bounty||0)*.5));P.gold-=fine;const took=G.jailTake();P.guardKill=null;{const st=P.stats||(P.stats={});st.jail=(st.jail||0)+1;st.bountyPaid=(st.bountyPaid||0)+fine;}P.bounty=0;P.guardHostile=0;P.dayT+=720;if(G.room){G.room=null;}P.x=SPAWN.x;P.y=SPAWN.y;P.prevX=null;G.mons.length=0;P.hp=Math.max(P.hp,Math.round((G.S||calc()).maxhp*.5));for(const n of NPCS)if(isGuard(n)){n.ghp=0;}G.toast(`⛓ ${why||''}Du hast einen Tag im Kerker verbracht${fine?` und ${fine} Gold Strafe gezahlt`:''}. Das Kopfgeld ist erlassen.`,'#ffcc80',true);if(took.length)setTimeout(()=>G.toast(`👮 Die Wachen haben dir abgenommen: ${took.join(', ')}`,'#ff8a80',true),1200);G.save();}
G.jail=jail;
// Wirt in der Taverne
{const tv=ROOMS.find(r=>r.b&&r.b.id==='tavern');if(tv&&!NPCS.find(n=>n.id==='wirt')){let bx=0,by=0;for(const [rx,ry] of [[6,1],[6,0],[6,2],[7,1],[0,1],[0,2]]){const x=tv.x0+rx,y=tv.y0+ry;if(walkTile(x,y)&&!SOLIDS[tileAt(x,y)]){bx=x;by=y;break;}}
 if(bx)NPCS.push({id:'wirt',name:'Wirt Bodo',short:'Bodo',abs:1,tx:bx,ty:by,post:tv,look:{body:'#8a6a3a',skin:'#f0c8a0',hair:'#5a3a1a',beard:'#5a3a1a'},persona:'Gemütlicher, dicker Wirt der Taverne „Zum Krummen Krug“ in Eichenhain. Zapft Bier und Met, kennt jeden Tratsch im Dorf, lacht laut und warnt Gäste augenzwinkernd, nicht zu viel zu trinken.',greet:['Willkommen im Krummen Krug! Ein frisches Bier?','Na, durstig? Mein Bier ist das beste im ganzen Tal!','Pass auf, nach dem zehnten Krug hat noch keiner den Heimweg gefunden!'],hx:(bx+.5)*TILE,hy:(by+.5)*TILE,x:(bx+.5)*TILE,y:(by+.5)*TILE,fx:0,fy:1,wt:0,vx:0,vy:0,anim:0,loc:tv});}}
// Burgwache: steht immer in der Burg
{const keep=ROOMS.find(r=>r.id==='keep');if(keep&&!NPCS.find(n=>n.id==='wache_burg')){let bx=keep.x0+Math.floor(keep.w/2),by=keep.y0+Math.floor(keep.h/2),bd=1e9;const cx=keep.chests.length?keep.chests.reduce((a,c)=>a+c.tx,0)/keep.chests.length:bx,cy=keep.chests.length?keep.chests.reduce((a,c)=>a+c.ty,0)/keep.chests.length:by;const tx0=(cx+keep.door.tx)/2,ty0=(cy+keep.door.ty)/2;for(let y=keep.y0+1;y<keep.y0+keep.h-1;y++)for(let x=keep.x0+1;x<keep.x0+keep.w-1;x++){if(!walkTile(x,y)||SOLIDS[tileAt(x,y)])continue;if(x===keep.door.tx&&Math.abs(y-keep.door.ty)<2)continue;const d=Math.hypot(x-tx0,y-ty0);if(d<bd){bd=d;bx=x;by=y;}}
 NPCS.push({id:'wache_burg',name:'Burgwache Bertram',short:'Bertram',abs:1,tx:bx,ty:by,guard:1,lord:1,post:keep,look:{body:'#7a1b1b',skin:'#e8c0a0',helm:'#b0b6bc'},persona:'Burgwache in der Burg von Eichenhain. Pflichtbewusst, misstrauisch, lässt niemanden aus den Augen. Bewacht die Schatztruhen des Fürsten.',greet:['Ich behalte dich im Auge, Fremder.','Finger weg von den Truhen des Fürsten!','Die Burg steht unter dem Schutz des Fürsten.'],hx:(bx+.5)*TILE,hy:(by+.5)*TILE,x:(bx+.5)*TILE,y:(by+.5)*TILE,fx:0,fy:1,wt:0,vx:0,vy:0,anim:0,loc:keep});GUARDS.add('wache_burg');}}
function addBounty(v,why){P.bounty=Math.round((P.bounty||0)+v);{const tx=Math.floor(P.x/TILE),ty=Math.floor(P.y/TILE),tw=townAt(tx,ty),rk=tw?TREALM[tw.id]:(vDist(P.x,P.y)<RV+8?HOMEK:null);if(rk)G.repAdd(rk,-Math.max(1,Math.round(v/25)),'wegen deiner Verbrechen');}{const st=P.stats||(P.stats={});st.bountyTot=(st.bountyTot||0)+v;st.crimes=(st.crimes||0)+1;}G.toast(`🚨 ${why} Kopfgeld +${v} (gesamt ${P.bounty} Gold). Zahle es bei einer Wache.`,'#ff6b5a',true);sfx('horn');}
G.addBounty=addBounty;
function stealAt(t){const key=t.rid+':'+t.x+','+t.y;P.searched=P.searched||{};P.searched[key]=dayNo();sfx('pickup');
 const r=Math.random();let val=0;if(r<.42){const g=rint(2,12);P.gold+=g;val=g;G.floats.push({x:P.x,y:P.y-40,t:`+${g} Gold`,c:'#ffd54a',life:.9});}else if(r<.67){give(mkStack(pick(['bread','carrot','bread']),rint(1,2)));val=6;}else if(r<.77){give(mkStack('potion',1));val=15;}else if(r<.88){give(mkStack('arrow',rint(3,8)));val=6;}else{G.toast('Nichts Brauchbares gefunden.','#ccc');}
 const w=witnesses();if(w.length){const n=w[0];G.floats.push({x:n.x,y:n.y-46,t:'Dieb! Wachen!',c:'#ff5252',life:1.4});addBounty(20+val*2,`Diebstahl – ${n.short||n.name} hat dich gesehen!`);if(!isGuard(n))G.floats.push({x:n.x,y:n.y-60,t:'📣 Meldet es den Wachen!',c:'#ffcc80',life:1.6});}else if(val)G.toast('🤫 Niemand hat dich gesehen …','#b0bec5');G.save();}
function hitNPC(n,dmg){if(n.dead||n.ko>0)return;sfx('hit');if(isGuard(n)&&!hostile()){P.guardHostile=1;addBounty(80,`Angriff auf ${n.short||n.name}!`);n.ghp=0;return;}
 if(isGuard(n)&&hostile()){const gl=guardLvl(),mx=60+gl*22;if(!(n.ghp>0))n.ghp=mx;const d=Math.max(1,Math.round(dmg*rnd(.85,1.15)));n.ghp-=d;n.hitFlash=.15;if(G.settings.dmgNums)G.floats.push({x:n.x+rnd(-6,6),y:n.y-44,t:`${d}`,c:'#fff',life:.8});P.bounty+=5;if(n.ghp<=0){n.ghp=0;G.guardDown(n);addBounty(150,`${n.short||n.name} getötet!`);G.toast(`☠ ${n.short||n.name} ist tot. Das Kopfgeld kannst du erst morgen früh bei einer anderen Wache begleichen.`,'#ffcc80',true);}return;}
 n.scared=6;n.hitCnt=(n.hitCnt||0)+1;G.floats.push({x:n.x,y:n.y-40,t:pick(['Au!','Hey!','Lass das!','Hilfe!']),c:'#ff8a80',life:.9});
 if(!P.npcWarn||G.time-P.npcWarn>90){P.npcWarn=G.time;n.hitCnt=0;G.toast('⚠ Vorsicht! Wer Bürger angreift, bekommt Kopfgeld und die Wachen jagen ihn.','#ffcc80',true);return;}
 addBounty(isGuard(n)?80:40,`Angriff auf ${n.short||n.name}!`);
 if(n.hitCnt>=4){n.hitCnt=0;if(killable(n)){n.dead=1;n.deadUntil=(P.dayT||0)+1080;n.loc=null;n.path=[];addBounty(250,`${n.name} ist tot!`);}else{n.ko=45;n.lie=1;n.path=[];G.toast(`💫 ${n.short||n.name} ist bewusstlos.`,'#ffcc80');}}}
G.hitNPC=hitNPC;
G.chestTheft=r=>{const w=witnesses();if(w.length){const n=w[0];G.floats.push({x:n.x,y:n.y-46,t:isGuard(n)?'Halt! Dieb!':'Dieb! Wachen!',c:'#ff5252',life:1.4});addBounty(r.id==='keep'?120:50,`Truhe geplündert – ${n.short||n.name} hat dich gesehen!`);}else G.toast('🤫 Niemand hat dich gesehen …','#b0bec5');};
function hitCat(c){sfx('hit');c.trust=0;c.scared=5;c.path=null;c.sit=0;G.floats.push({x:c.x,y:c.y-24,t:pick(['Miau!!','Fauch!','Mrrrau!']),c:'#ff8a80',life:.9});for(let i=0;i<5;i++)G.parts.push({x:c.x,y:c.y,z:6,vx:rnd(-60,60),vy:rnd(-60,60),life:.3,c:'#ddd'});addBounty(30,'Tierquälerei – du hast eine Katze angegriffen!');}
G.hitCat=hitCat;
G.reviveNPCs=()=>{for(const n of NPCS){if(n.dead){n.dead=0;n.x=n.hx;n.y=n.hy;n.loc=null;n.path=[];}if(n.ko>0||n.dead===0){n.ko=0;n.lie=0;}n.ghp=0;n.hitCnt=0;n.scared=0;}};
G.crimeTick=(n,dt,dn)=>{if(n.dead){if((P.dayT||0)>=(n.deadUntil||0)){n.dead=0;n.x=n.hx;n.y=n.hy;n.loc=null;n.lie=0;}return true;}
 if(n.ko>0){n.ko-=dt;n.moving=false;if(n.ko<=0){n.ko=0;n.lie=0;}return true;}
 const same=G.room?n.loc===G.room:!n.loc;
 if(n.post&&!(n.ko>0)){if(n.loc!==n.post){n.loc=n.post;n.x=n.hx;n.y=n.hy;}if(!(P.bounty>0&&G.room===n.post)){n.lie=0;n.sit=0;n.path=[];const dx=n.hx-n.x,dy=n.hy-n.y,d=Math.hypot(dx,dy);if(d>3){const sp=Math.min(d,70*dt);n.x+=dx/d*sp;n.y+=dy/d*sp;n.fx=dx/d;n.fy=dy/d;n.moving=true;n.anim+=dt;}else{n.moving=false;n.fx=0;n.fy=1;}return true;}}
 if(P.bounty>0&&isGuard(n)&&hostile()&&same&&!n.lie&&!P.dead&&dn<TILE*24&&!(G.ui&&G.ui.dlgNpc)){const dx=P.x-n.x,dy=P.y-n.y,d=Math.hypot(dx,dy)||1;n.sit=0;n.path=[];n.fx=dx/d;n.fy=dy/d;if(!P._hostT||G.time-P._hostT>30){P._hostT=G.time;G.toast(`⚔ Die Wachen (Stufe ${guardLvl()}) greifen dich an! Sprich eine Wache an, um dich zu ergeben.`,'#ff6b5a',true);}
  if(d<34){n.moving=false;n.gcd=(n.gcd||0)-dt;if(n.gcd<=0){n.gcd=1.15;n.swingAt=G.time;const gl=guardLvl(),raw=4+gl*1.6;if(P.hp<=raw*1.4&&!(P.invT>0)&&!(P.schutzT>0)){jail(`${n.short||n.name} hat dich überwältigt. `);return true;}hitPlayer(raw,{lvl:gl,type:'melee',name:n.name});}return true;}
  n.gcd=Math.min(n.gcd||0,.5);const sp=150*dt;const nx=n.x+dx/d*sp,ny=n.y+dy/d*sp;if(canMove(nx,ny,10)||G.room){n.x=nx;n.y=ny;}else if(canMove(nx,n.y,10))n.x=nx;else if(canMove(n.x,ny,10))n.y=ny;n.moving=true;n.anim+=dt;if(!n._shout||G.time-n._shout>4){n._shout=G.time;G.floats.push({x:n.x,y:n.y-44,t:pick(['Ergib dich!','Halt, Verbrecher!','Im Namen des Fürsten!']),c:'#ff8a80',life:1.2});}return true;}
 if(P.bounty>0&&isGuard(n)&&same&&!n.lie&&!P.dead&&dn<TILE*16&&(G.time>(P.guardCd||0))&&!(G.ui&&G.ui.dlgNpc)){const dx=P.x-n.x,dy=P.y-n.y,d=Math.hypot(dx,dy)||1;n.sit=0;n.path=[];if(d<38){P.guardCd=G.time+25;P.guardHostile=1;n.moving=false;G.ui&&G.ui.openDialog&&G.ui.openDialog(n);return true;}const sp=150*dt;const nx=n.x+dx/d*sp,ny=n.y+dy/d*sp;if(canMove(nx,ny,10)||G.room){n.x=nx;n.y=ny;}else if(canMove(nx,n.y,10))n.x=nx;else if(canMove(n.x,ny,10))n.y=ny;n.fx=dx/d;n.fy=dy/d;n.moving=true;n.anim+=dt;if(!n._shout||G.time-n._shout>4){n._shout=G.time;G.floats.push({x:n.x,y:n.y-44,t:'Halt! Stehen bleiben!',c:'#ffcc80',life:1.2});}return true;}
 if(n.scared>0&&isGuard(n))n.scared=0;
 if(n.scared>0){n.scared-=dt;if(!same||n.lie)return false;const dx=n.x-P.x,dy=n.y-P.y,d=Math.hypot(dx,dy)||1;if(d<TILE*6){const sp=120*dt;const nx=n.x+dx/d*sp,ny=n.y+dy/d*sp;if(canMove(nx,ny,10)){n.x=nx;n.y=ny;n.moving=true;n.fx=dx/d;n.fy=dy/d;n.anim+=dt;}}return true;}
 return !!n.post;};
function guardDialog(n){const b=P.bounty,B=(l,f,c)=>({l,f,c}),st=wanted();if(G.bountyBlocked())return{t:`Du hast heute eine Wache getötet! Mit dir verhandle ich nicht – erst morgen früh kann das Kopfgeld (${b} Gold) beglichen werden. Bis dahin: Ergib dich oder flieh!`,b:[B('⛓ Ergeben (Kerker)',()=>jail(''),1),B('🏃 Fliehen',()=>{P.guardCd=G.time+12;P.guardHostile=1;},1)]};return{t:`Halt, im Namen des Gesetzes! Auf deinen Kopf sind ${b} Gold ausgesetzt (Fahndungsstufe ${'★'.repeat(st)}). Bezahl, oder du wanderst in den Kerker.`,b:[
 B(`⚖ Kopfgeld bezahlen (${b} Gold)`,()=>{if(P.gold<b){G.toast(`Du hast nur ${P.gold} Gold.`,'#ff8a80');return;}P.gold-=b;{const st=P.stats||(P.stats={});st.bountyPaid=(st.bountyPaid||0)+b;}P.bounty=0;P.guardHostile=0;for(const q of NPCS)if(isGuard(q))q.ghp=0;sfx('coin');G.toast('⚖ Kopfgeld bezahlt. Du bist wieder ein freier Bürger.','#a5d6a7',true);},1),
 B('⛓ Ins Gefängnis (Kopfgeld wird erlassen)',()=>jail(''),1),
 B('🏃 Fliehen',()=>{P.guardCd=G.time+12;P.bounty+=10;P.guardHostile=1;G.toast('🏃 Widerstand! Die Wachen greifen dich jetzt an.','#ff8a80');},1)]};}
// Ziel-Erweiterung: Truhen, Gipfel, Bett, Katzen
G.extraTarget=(best,bd)=>{if(G.room){if(G.room===HR&&hasHammerHeld()){const f=furnAt();if(f)return f;return{k:'furnbox'};}if(G.room===HR&&!hasHammerHeld()){for(const [x,y] of G.homeFoot('bed')){const d=Math.hypot((x+.5)*TILE-P.x,(y+.5)*TILE-P.y);if(d<Math.min(bd,50)){bd=d;best={k:'bed',x,y};}}}
  {const r=G.room;if(r.guest&&G.rentedHere()){for(let y=r.guest[1];y<=r.guest[3];y++)for(let x=r.guest[0];x<=r.guest[2];x++){if(tileAt(x,y)!==T.BED)continue;const d=Math.hypot((x+.5)*TILE-P.x,(y+.5)*TILE-P.y);if(d<Math.min(bd,50)){bd=d;best={k:'bed',x,y};}}}
   if(r.board){const x=r.board.x+1,y=r.board.y+.7;const d=Math.hypot(x*TILE-P.x,y*TILE-P.y);if(d<Math.min(bd,62)){bd=d;best={k:'gboard',x:x-.5,y:y-.5};}}
   if(r.roul){const x=r.roul.x+1.5,y=r.roul.y+1;const d=Math.hypot(x*TILE-P.x,y*TILE-P.y);if(d<Math.min(bd,70)){bd=d;best={k:'roul',x:x-.5,y:y-.5};}}
   if(r.id==='casino'){const ptx=Math.floor(P.x/TILE),pty=Math.floor(P.y/TILE);for(let yy=pty-1;yy<=pty+1;yy++)for(let xx=ptx-1;xx<=ptx+1;xx++){if(tileAt(xx,yy)!==T.SLOTM)continue;const d=Math.hypot((xx+.5)*TILE-P.x,(yy+.5)*TILE-P.y);if(d<Math.min(bd,46)){bd=d;best={k:'slot',x:xx,y:yy};}}}
   if(r.show){for(const s0 of r.show){const x=r.x0+s0[0]+.5,y=r.y0+s0[1]+.5;const d=Math.hypot(x*TILE-P.x,y*TILE-P.y);if(d<Math.min(bd,62)){bd=d;best={k:'show',x:x-.5,y:y-.5};}}}}
  for(const n of G.nah('NPCS')){if(n.loc!==G.room||n.dead||n.lie&&!G.weckbar(n)||!G.npcVisible(n))continue;const d=Math.hypot(n.x-P.x,n.y-P.y);if(d<Math.min(bd,52)){bd=d;best={k:'npc',n};}}
  {const r=G.room;if(r&&!r.player&&!r.dungeon&&r.b&&r.kind!=='stall'){const ptx=Math.floor(P.x/TILE),pty=Math.floor(P.y/TILE),dn=dayNo();for(let yy=pty-1;yy<=pty+1;yy++)for(let xx=ptx-1;xx<=ptx+1;xx++){if(!STEALT.has(tileAt(xx,yy)))continue;if(P.searched&&P.searched[r.id+':'+xx+','+yy]===dn)continue;const d=Math.hypot((xx+.5)*TILE-P.x,(yy+.5)*TILE-P.y);if(d<Math.min(bd,44)){bd=d;best={k:'steal',rid:r.id,x:xx,y:yy};}}}}for(const h of G.HORSES||[]){if(h.room!==G.room)continue;const d=Math.hypot(h.x+h.fx*28-P.x,h.y+h.fy*28-P.y);if(d<Math.min(bd,46)){bd=d;best={k:'horse',h};}}if(G.PET&&G.PET.room===G.room){}return best;}
 if(hasHammerHeld()&&G.townIdAt(Math.floor(P.x/TILE),Math.floor(P.y/TILE)))return{k:'vdeco'};
 if(G.mailboxes)for(const mb of G.mailboxes()){const d=Math.hypot(mb.x*TILE-P.x,mb.y*TILE-P.y);if(d<Math.min(bd,44)){bd=d;best={k:'mail',mb};}}
 {const ptx=Math.floor(P.x/TILE),pty=Math.floor(P.y/TILE);for(let yy=pty-1;yy<=pty+1;yy++)for(let xx=ptx-1;xx<=ptx+1;xx++){if(G.berryAt(xx,yy)!==2)continue;const d=Math.hypot((xx+.5)*TILE-P.x,(yy+.5)*TILE-P.y);if(d<Math.min(bd,46)){bd=d;best={k:'berry',x:xx,y:yy};}}}
 for(const c of G.nah('OCH')){if(P.och&&P.och[c.id])continue;const d=Math.hypot((c.tx+.5)*TILE-P.x,(c.ty+.5)*TILE-P.y);if(d<Math.min(bd,48)){bd=d;best={k:'och',c};}}
 {const d=Math.hypot((G.SUMMIT.x+.5)*TILE-P.x,(G.SUMMIT.y+.5)*TILE-P.y);if(d<Math.min(bd,60)){bd=d;best={k:'frost'};}}
 for(const c of G.CATS||[]){const d=Math.hypot(c.x-P.x,c.y-P.y);if(d<Math.min(bd,44)){bd=d;best={k:'cat',c};}}for(const h of G.HORSES||[]){if(h.room)continue;const d=Math.hypot(h.x+h.fx*20-P.x,h.y+h.fy*20-P.y);if(d<Math.min(bd,52)){bd=d;best={k:'horse',h};}}return best;};
G.extraAct=t=>{if(t.k==='gboard'){G.ui&&G.ui.openBoard&&G.ui.openBoard();return true;}if(t.k==='berry'){pickBerry(t);return true;}if(t.k==='mail'){if(t.mb.own){G.ui&&G.ui.openMail&&G.ui.openMail();}else G.toast('Das ist nicht dein Briefkasten. Fremde Post ist tabu!','#ffcc80');return true;}if(t.k==='roul'){G.ui&&G.ui.openCasino('roulette');return true;}if(t.k==='vdeco'){G.ui&&G.ui.openBuild('town');return true;}if(t.k==='slot'){G.ui&&G.ui.openCasino('slots');return true;}if(t.k==='show'){G.ui&&G.ui.openShowcase();return true;}if(t.k==='steal'){stealAt(t);return true;}if(t.k==='furnbox'){G.ui&&G.ui.openFurnBox&&G.ui.openFurnBox();return true;}if(t.k==='bed'){sleep();return true;}if(t.k==='och'){openOCH(t.c);return true;}if(t.k==='frost'){takeFrost();return true;}if(t.k==='cat'){feedCat(t.c);return true;}if(t.k==='horse'){feedHorse(t.h);return true;}return false;};
G.extraPos=t=>t.k==='gboard'?{x:(t.x+.5)*TILE,y:(t.y+.3)*TILE}:t.k==='berry'?{x:(t.x+.5)*TILE,y:(t.y+.5)*TILE}:t.k==='mail'?{x:t.mb.x*TILE,y:t.mb.y*TILE}:t.k==='roul'?{x:(t.x+.5)*TILE,y:(t.y+.5)*TILE}:t.k==='vdeco'?{x:P.x,y:P.y}:t.k==='slot'||t.k==='show'||(t.k==='bed'&&t.x!=null)?{x:(t.x+.5)*TILE,y:(t.y+.5)*TILE}:t.k==='steal'?{x:(t.x+.5)*TILE,y:(t.y+.5)*TILE}:t.k==='furnbox'?{x:P.x,y:P.y}:t.k==='furnpick'?{x:(t.x+.5)*TILE,y:(t.y+.5)*TILE}:t.k==='och'?{x:(t.c.tx+.5)*TILE,y:(t.c.ty+.5)*TILE}:t.k==='frost'?{x:(G.SUMMIT.x+.5)*TILE,y:(G.SUMMIT.y+.5)*TILE}:t.k==='cat'?{x:t.c.x,y:t.c.y}:t.k==='horse'?{x:t.h.x+t.h.fx*20,y:t.h.y+t.h.fy*20}:t.k==='bed'?(()=>{const b=G.homeFoot('bed')[0];return{x:(b[0]+.5)*TILE,y:(b[1]+.5)*TILE};})():null;
G.extraLabel=t=>t.k==='gboard'?['📋','Auftragsbrett']:t.k==='berry'?['🍒','Beeren pflücken']:t.k==='mail'?['✉',t.mb.own?(G.mailUnread()?'Briefkasten ('+G.mailUnread()+' neu)':'Briefkasten'):'Fremder Briefkasten']:t.k==='roul'?['🎡','Roulette']:t.k==='vdeco'?['🏡','Dorf dekorieren']:t.k==='slot'?['🎰','Spielautomat']:t.k==='show'?['🪟','Schaufenster']:t.k==='steal'?['🖐','Stehlen']:t.k==='furnbox'?['📦','Möbellager']:t.k==='horse'?(countItem('carrot')>0&&(!P.mount||G.HORSES.indexOf(t.h)===P.mount.idx)?['🥕','Füttern']:['🐴','Streicheln']):t.k==='bed'?['🛏','Schlafen']:t.k==='och'?['🧰','Öffnen']:t.k==='frost'?['❄','Frostherz']:t.k==='cat'?(['trout','carp','salmon','pike','cfish','goldfish'].some(id=>countItem(id)>0)?['🐟','Füttern']:['🐱','Streicheln']):null;
// Dialoge
// ===== v21: Abenteurergilde – Aufträge rotieren alle 3 Tage und skalieren mit der Spielerstufe =====
const GTYPES=['rabbit','boar','fox','wolf','slime','spider','goblin','bandit','skeleton','ghoul','bear','centaur','orc','zombie','wasp','jackal','scorpion','icewolf','draugr','imp','salamander','troll','wraith','minotaur','golem','harpy','mummy','frostgiant','vampire','reaper','sucher','nebelgarde','legion','blackknight','shadowhound','banshee'];
// ===== v38: Gilden-Auftragsbrett mit Rängen (Bronze → Adamantit) =====
const GRANK=[['Bronze','#c8844a'],['Silber','#cfd6de'],['Gold','#ffd54a'],['Platin','#a8ece6'],['Mithril','#8ac4ff'],['Adamantit','#d08aff']];G.GRANK=GRANK;
const GRPTS=[0,6,16,32,56,90];G.GRPTS=GRPTS;
const GTL=[[1,10],[6,17],[13,25],[20,33],[28,42],[36,70]];
function mkContract(tier){const [a,b]=GTL[tier],Lt=clamp(Math.max(P.level,a),a,b);const fit=GTYPES.filter(k=>MT[k]&&MT[k].lv&&MT[k].lv[0]<=Lt+2&&MT[k].lv[1]>=Lt-3);const pool=fit.length?fit:['wolf','boar'];const k=pick(pool),mn=MT[k].n,r=Math.random();
 const gold=Math.round((40+Lt*16)*(1+tier*.3)*G.D().gold),xp=Math.round(xpNeed(Math.min(Lt,P.level+2))*(.22+tier*.03)),it=Math.random()<.3+tier*.08;
 if(tier>=2&&r<.18)return{k:'boss',n:1+(tier>=4?1:0),t:tier>=4?'Erschlage zwei Bosse oder Dungeon-Bosse':'Erschlage einen Boss oder Dungeon-Boss',gold:gold*2,xp:xp*2,it:1};
 if(r<.45&&STACK['m_'+k]){const n=1+Math.floor(tier/2);return{k:'trophy',id:'m_'+k,n,t:`Bring ${n}× ${STACK['m_'+k].name} (${mn})`,gold:Math.round(gold*1.15),xp,it};}
 const n=Math.round(5+tier*2+Lt*.25);return{k:'kill',type:k,n,t:`Erlege ${n}× ${mn}`,gold,xp,it};}
const gRank=()=>P.gRank||0;
function guildBoard(){const cyc=Math.floor(Math.floor(P.dayT/DAYLEN)/3);if(P.gv!==1){P.gv=1;P.gRank=0;P.gPts=Math.min(5,(P.guildN||0)*2);}
 let g=P.gb;if(!g||g.cyc!==cyc){const keep=g?g.list.filter(c=>c.st===1||c.st===2):[];const list=keep.slice();const top=Math.min(5,gRank()+1);for(let t=0;t<=top;t++){const have=list.filter(c=>c.tier===t).length;for(let i=have;i<(t===gRank()?4:3);i++){let c=mkContract(t);for(let k=0;k<8&&list.some(q=>q.tier===t&&q.t===c.t);k++)c=mkContract(t);c.tier=t;c.st=0;c.uid=Math.random().toString(36).slice(2,8);list.push(c);}}g=P.gb={cyc,list};}
 return g;}
const gBase=c=>c.k==='kill'?killsOf(c.type):c.k==='boss'?(P.bossK||0):0;
const gProg=c=>{if(c.st!==1)return c.st===2?c.n:0;return c.k==='kill'?killsOf(c.type)-c.base:c.k==='boss'?(P.bossK||0)-c.base:countItem(c.id);};
const gPtsOf=c=>Math.max(1,2+(c.tier-gRank()));
G.guildBoard=guildBoard;G.gProg=gProg;G.gPtsOf=gPtsOf;G.gRank=gRank;
G.gNext=()=>{const r=gRank();return r>=5?null:GRPTS[r+1];};
G.gCanPromote=()=>{const nx=G.gNext();return nx!=null&&(P.gPts||0)>=nx;};
G.gAccept=uid=>{const g=guildBoard(),c=g.list.find(q=>q.uid===uid);if(!c||c.st)return false;if(c.tier>gRank()+1){G.toast('Dafür ist dein Gildenrang zu niedrig.','#ff8a80');return false;}if(g.list.filter(q=>q.st===1).length>=3){G.toast('Du kannst höchstens 3 Aufträge gleichzeitig annehmen.','#ff8a80');return false;}c.st=1;c.base=gBase(c);QT('Gildenauftrag: '+c.t);sfx('quest');return true;};
G.gDrop=uid=>{const g=guildBoard(),c=g.list.find(q=>q.uid===uid);if(!c||c.st!==1)return false;c.st=0;return true;};
G.gClaim=uid=>{const g=guildBoard(),c=g.list.find(q=>q.uid===uid);if(!c||c.st!==1||gProg(c)<c.n)return false;if(c.k==='trophy')removeItem(c.id,c.n);c.st=3;P.gold+=c.gold;gainXP(c.xp);if(c.it)give(genItem(pick(['ring','amulet','boots','helm','legs']),Math.max(2,Math.min(P.level+1,GTL[c.tier][1])),Math.min(4,1+Math.floor(c.tier/2)+(Math.random()<.25?1:0))));const pts=gPtsOf(c);P.gPts=(P.gPts||0)+pts;P.guildN=(P.guildN||0)+1;DONE('Gildenauftrag: '+c.t);G.toast(`🏅 +${pts} Gildenpunkte`,GRANK[gRank()][1]);if(G.gCanPromote())setTimeout(()=>G.toast('🎖 Du kannst befördert werden! Sprich mit Gildenmeisterin Isolde.','#ffd54a',true),900);return true;};
G.gPromote=()=>{if(!G.gCanPromote())return false;P.gRank=gRank()+1;const R=GRANK[P.gRank];const bonus=[0,300,900,2200,5000,12000][P.gRank];P.gold+=bonus;sfx('quest');G.toast(`🎖 Beförderung: Gildenrang ${R[0]}! (+${bonus} Gold)`,R[1],true);const g=guildBoard(),t=Math.min(5,gRank()+1);if(!g.list.some(c=>c.tier===t&&c.st!==3))for(let i=0;i<3;i++){const c=mkContract(t);c.tier=t;c.st=0;c.uid=Math.random().toString(36).slice(2,8);g.list.push(c);}return true;};
G.gActive=()=>{if(!P.gb)return[];return P.gb.list.filter(c=>c.st===1);};
// alt (für ältere Spielstände/Anzeigen)
function guildState(){return{done:0,acc:0,ct:{n:1}};}const guildProg=()=>0;G.guildState=guildState;G.guildProg=guildProg;
G.extraDialog=n=>{const q=P.q,B=(l,f,c)=>({l,f,c});
 if(isGuard(n)&&P.bounty>0)return guardDialog(n);
 if(n.id==='isolde'){{const md=mainDialog(n);if(md)return md;}guildBoard();const R=GRANK[gRank()],nx=G.gNext();
  if(G.gCanPromote()){const R2=GRANK[gRank()+1];return{t:`Ich hab deine Akte gelesen. ${P.gPts} Punkte, keine Beschwerden, nur ein paar Verletzte – auf deiner Seite jedenfalls nicht. Ab heute trägst du das Abzeichen ${R2[0]}. Damit hängen am Brett auch die härteren Aufträge für dich.`,b:[B(`🎖 Zum Rang ${R2[0]} befördern`,()=>{G.gPromote();},1)]};}
  const act=G.gActive(),rdy=act.filter(c=>gProg(c)>=c.n).length;
  return{t:`Du bist Gildenmitglied im Rang ${R[0]}${nx!=null?` (${P.gPts||0}/${nx} Punkte bis ${GRANK[gRank()+1][0]})`:' – höher geht es nicht'}. Aufträge hängen am Brett an der Wand – nimm dir dort bis zu drei auf einmal, und dort holst du dir auch den Lohn ab.${rdy?` Du hast ${rdy} erledigte${rdy>1?'':'n'} Auftrag${rdy>1?'e':''} – ab zum Brett!`:''} Jagdbeute kaufe ich dir gern ab.`,b:[B('📋 Zum Auftragsbrett',()=>{G.ui&&G.ui.openBoard&&G.ui.openBoard();})]};}
 if(n.id==='edwin'){{const md=mainDialog(n);if(md)return md;}const lv=P.mapR||0;return{t:`Willkommen in meiner Kartenstube. Ich verkaufe Ortsmarker für alle Städte und verbessere deine Karte, damit du beim Erkunden mehr siehst.${lv>=3?' Deine Karte ist so gut, wie Karten nur sein können.':''} Und wenn du alte oder beschädigte Karten findest – bring sie mir, ich entziffere sie.`,b:[]};}
 if(n.id==='linde'){const st=curStep();if(st&&st.id==='vorrat'&&P.macc&&!P.q.lindeKit){return{t:'Aldric schickt dich? Dann bekommst du das hier umsonst: eine Harke, eine Gießkanne und Weizensaat. So geht’s: Mit der Harke den Boden nahe am Wasser lockern (höchstens 3 Felder entfernt), dann säen und mit der Gießkanne gießen. Die Ackerfelder im Dorf sind schon gelockert und bewässert – da reicht säen.',b:[B('Danke, Linde!',()=>{P.q.lindeKit=1;give(mkStack('harke',1));give(mkStack('kanne',1));give(mkStack('seed',6));},1)]};}
  return{t:'Lebensmittel: Boden mit der Harke lockern, max. 3 Felder vom Wasser entfernt säen, dann gießen – ein Guss hält einen Tag. Blumen wachsen überall ohne Gießen, Setzlinge werden in zwei Tagen zu Bäumen – auch draußen vor den Mauern, nur nicht auf Wasser, Lava oder Wegen. Bei der Ernte springt manchmal Saat zurück.',b:[]};}
 if(n.id==='liv'){const st=curStep();if(st&&st.id==='forst'&&P.macc&&!P.q.livAxe&&countItem('holz')<10&&countItem('axt')<1)return{t:'Holz für die Palisade? Endlich jemand, der anpackt! Hier, nimm meine alte Axt. Drei, vier Schläge, dann fällt ein Baum. Und keine Sorge – gefällte Bäume wachsen bei uns nach ein paar Tagen nach.',b:[B('Axt nehmen',()=>{P.q.livAxe=1;give(mkStack('axt',1));},1)]};}
 if(n.id==='matthes'){const L=P.level,need=6;
  if(!q.stall){if(L<3)return{t:`Die Wölfe werden frech … Komm wieder, wenn du Stufe 3 bist. Dann hätte ich Arbeit für dich.`,b:[]};if(!P.lindeCarrot)return{t:'Ein Pferd willst du? Ohne Karotten vertraut dir keins. Und Karotten zieht hier nur Gärtnerin Linde – hilf ihr ein bisschen im Garten, dann verkauft sie dir welche. Danach reden wir über die Wölfe.',b:[]};return{t:'Seit dem Fluch kommen die Wölfe bis an die Koppel und reißen mir die Schafe. Erschlag sechs von ihnen, dann zeig ich dir, wie man ein Pferd zähmt.',b:[B('Ich jage die Wölfe',()=>{if(G.platzQ&&!G.platzQ())return;q.stall='active';q.stallW0=killsOf('wolf');QT('Wölfe an der Koppel');},1)]};}
  if(q.stall==='active'){const k=killsOf('wolf')-(q.stallW0||0);if(k>=need)return{t:'Ha! Meine Schafe sind wieder sicher. Und hier, drei Karotten zum Anfangen: Gib einem Pferd drei Karotten, dann vertraut es dir. Komm dann wieder – ein Pferd ohne Sattel ist nur ein großer Hund.',b:[B('Belohnung nehmen',()=>{q.stall='done';give(mkStack('carrot',3));P.gold+=Math.round(40*G.D().gold);gainXP(Math.round(xpNeed(P.level)*.25));DONE('Wölfe an der Koppel');},1)]};return{t:`${Math.max(0,k)}/${need} Wölfe erschlagen. Sie streunen in den Wiesen rund ums Dorf.`,b:[]};}
  if(!P.mount)return{t:'Such dir ein Pferd aus – in der Koppel oder im Stall. Drei Karotten, und es folgt dir überallhin.',b:[]};
  if(!P.mount.saddle)return{t:`${P.mount.name}? Ein prächtiges Tier! Hier, nimm diesen Sattel. Damit kannst du reiten – schneller als zu Fuß, und du kannst vom Pferd aus kämpfen. Aber pass auf: Was dich trifft, trifft auch dein Pferd. Fällt es, pflege ich es im Stall – erst nach einer Nacht, in der du wirklich geschlafen hast, ist es wieder bei Kräften.`,b:[B('Sattel nehmen',()=>{P.mount.saddle=1;sfx('quest');DONE('Ein eigenes Pferd');G.toast('🐎 Sattel erhalten! Auf- und Absitzen: Taste R (PC) oder 🐴-Knopf (Handy).','#ffd54a',true);G.save();},1)]};
  if(P.mount.dead)return{t:`${P.mount.name} liegt hier im Stroh und schnauft. Ich hab die Wunden versorgt. Schlaf dich aus – morgen früh steht es wieder.`,b:[]};
  return{t:`${P.mount.name} sieht gut aus${P.mount.armor?' in der '+P.mount.armor.name:''}. Pferderüstung findest du bei Zentauren in den Wiesen und Wäldern – je stärker der Zentaur, desto besser die Rüstung. Und Karotten heilen dein Pferd unterwegs.`,b:[]};}
 if(n.id==='holger')return{t:`Na, ${P.level>=10?'Held':'Neuling'}? Dein Haus ist ${comfort()<6?'ja noch ziemlich leer':comfort()<15?'schon recht gemütlich':'richtig prächtig'} (Gemütlichkeit ${comfort()}). Jedes Stück baue ich einzeln – stell so viele auf, wie du magst. Mein Laden im Handwerkshof hat ${G.shopHoursTxt('holger')} geöffnet.`,b:[]};
 if(n.id==='fiete'){if(n.lie)return{t:'Zzz … hm? Die Fische schlafen auch, Junge. Komm morgen wieder.',b:[]};
  if(!q.angler)return{t:'Psst! Du verscheuchst die Fische. … Na gut, wo du schon da bist: Meine Angelschnur ist gerissen, und die beste Schnur macht man aus Spinnenseide. Erlege 6 Spinnen, dann knüpfe ich mir eine neue.',b:[B('Ich jage Spinnen für dich',()=>{q.angler='spiders';q.anglerK=killsOf('spider');G.toast('📜 Nebenquest: Fietes Angelschnur (6 Spinnen)','#ffd54a',true);},1)]};
  if(q.angler==='spiders'){const k=killsOf('spider')-q.anglerK;if(k<6)return{t:`${k} von 6 Spinnen. Die fetten sitzen im Finsterwald und in der Spinnenhöhle.`,b:[]};return{t:'Prächtige Seide! Jetzt fehlt nur mein goldener Köder. Der ist mir in die Schlucht im Süden gefallen, als ich übers Geröll gestiegen bin. Runter kommst du nur über die Kletterwände an den Schluchträndern, behalte deine Ausdauer im Auge!',b:[B('Ich hole den Köder',()=>{q.angler='bait';G.toast('📜 Fietes goldener Köder (Schlucht, klettern!)','#ffd54a',true);},1)]};}
  if(q.angler==='bait'){if(!q.anglerBait)return{t:'Der Köder liegt in der Schlucht, ganz im Osten, in einer alten Truhe. Kletterwände erkennst du an den Ranken und Seilen.',b:[]};return{t:'Mein Glücksköder! Hier, nimm meine zweite Angelrute. Wähle sie aus, schau aufs Wasser und wirf mit ⚔ aus. Wenn der Schwimmer zuckt, sofort einholen! Und noch was: Die Streunerkatzen in Eichenhain würden für Fisch alles tun. Ein paar Fische, und eine bleibt bei dir.',b:[B('Danke, Fiete!',()=>{q.angler='done';give(mkStack('rod',1));gainXP(Math.round(xpNeed(P.level)*.3));G.toast('🎣 Du hast eine ANGELRUTE!','#81d4fa',true);sfx('quest');},1)]};}
  return{t:pick([`${q.fishN||0} Fische hast du schon rausgezogen. ${(q.fishN||0)>30?'Respekt!':'Weiter so.'}`,'Nachts beißen die großen Hechte.','In der Schlucht schwimmen Forellen, die es sonst nirgends gibt.','Goldfische bringen ein Vermögen beim Händler.']),b:[]};}
 if(n.lie&&!G.weckbar(n))return{t:pick(['Zzz … *gähn* … Was ist denn? Es ist mitten in der Nacht!','Hm? … Komm morgen wieder, ich schlafe.','*schnarch* … oh! Du hast mich erschreckt.']),b:[],keep:1};
 return null;};
G.extraMark=n=>{const q=P.q;if(n.id==='isolde'){const mm=mainMark(n);if(mm)return mm;return P.gb&&G.gCanPromote()?'?':'';}if(n.id==='linde'){const st=curStep();return st&&st.id==='vorrat'&&P.macc&&!q.lindeKit?'!':'';}if(n.id==='liv'){const st=curStep();if(st&&st.id==='forst'&&P.macc&&!q.livAxe&&countItem('holz')<10&&countItem('axt')<1)return '!';}if(n.id==='matthes')return !q.stall?(P.level>=3&&P.lindeCarrot?'!':'.'):q.stall==='active'&&killsOf('wolf')-(q.stallW0||0)>=6?'?':(P.mount&&!P.mount.saddle?'?':'');if(n.id==='fiete')return !q.angler?'!':q.angler==='spiders'&&killsOf('spider')-q.anglerK>=6?'?':q.angler==='bait'&&q.anglerBait?'?':'';if(n.id==='holger')return '';return null;};
// ===== v9: Pferde & Koppel =====
const PEN={x0:309,y0:316,x1:316,y1:320};{const sb=BUILD.find(b=>b.id==='stable');if(sb){PEN.x0=sb.x-1;PEN.x1=sb.x+sb.w+1;PEN.y0=sb.y+sb.h+1;PEN.y1=PEN.y0+4;if(STADT){PEN.x0=sb.x-7;PEN.x1=sb.x-1;PEN.y0=sb.y+2;PEN.y1=sb.y+7;}if(SEEH){const [x,y,w,h]=MFELD.koppel;PEN.x0=VCX+x;PEN.y0=VCY+y;PEN.x1=PEN.x0+w-1;PEN.y1=PEN.y0+h-1;}}
 let ok=true;for(let y=PEN.y0;y<=PEN.y1;y++)for(let x=PEN.x0;x<=PEN.x1;x++){const t=tileAt(x,y);if(SOLIDS[t]&&t!==T.TREE||t===T.WATER||t===T.DOOR)ok=false;}
 if(ok){for(let y=PEN.y0;y<=PEN.y1;y++)for(let x=PEN.x0;x<=PEN.x1;x++){const ring=x===PEN.x0||x===PEN.x1||y===PEN.y0||y===PEN.y1;map[y*W+x]=ring?T.PFENCE:(h2(x,y,5)<.15?T.FLOWER:T.GRASS);}}else PEN.none=1;}
G.PEN=PEN;
// v21: Gärtnerin, Abenteurergilde, Kartograph – in bisher namenlose Häuser von Eichenhain
{const place=(bid,name,sign)=>{const b=BUILD.find(q=>q.id===bid);if(!b)return {x:VCX,y:VCY+3};b.name=name;b.sign=sign;if(b.room)b.room.name=name;let x=b.door?b.door.tx+1:b.x+b.w,y=b.y+b.h+1;for(let k=0;k<20&&!walkTile(x,y);k++){x=b.x+(k%(b.w+2))-1;y=b.y+b.h+1+Math.floor(k/(b.w+2));}return{x,y};};
 const pl=place('h9','Gärtnerei','🌻'),pg=place('h1','Abenteurergilde','⚔'),pk=place('h3','Kartenstube','🗺');
 mkN({id:'linde',name:'Gärtnerin Linde',short:'Linde',abs:1,tx:pl.x,ty:pl.y,look:{body:'#4a7a3a',skin:'#f0d0b0',hair:'#b86a2a',hat:'#c9a64a',dress:1},persona:'Gärtnerin von Eichenhain. Liebt Pflanzen, redet mit ihren Blumen, verkauft Saatgut, Setzlinge, Harken und Gießkannen. Erklärt geduldig: Lebensmittel brauchen gelockerten Boden, Wasser in max. 3 Feldern Nähe und die Gießkanne; Blumen und Bäume wachsen fast überall.',greet:['Erde unter den Fingernägeln ist ein gutes Zeichen.','Gieß deine Beete, sonst wächst nichts!','Blumen sind die Freude, Gemüse das Brot.']});
 mkN({id:'isolde',name:'Gildenmeisterin Isolde',short:'Isolde',abs:1,tx:pg.x,ty:pg.y,look:{body:'#5a3a2a',skin:'#e8c4a0',hair:'#2a2a2a',cape:'#7a2a2a'},persona:'Meisterin der Abenteurergilde von Eichenhain, ehemalige Söldnerin mit Narbe über dem Auge. Vergibt Kopfgelder und Jagdaufträge, die alle drei Tage wechseln, und kauft Jagdbeute wie Wolfsfelle und Wildschweinhauer zu guten Preisen.',greet:['Neue Aufträge alle drei Tage. Wer zögert, verliert.','Bring mir Felle und Hauer – ich zahl besser als jeder Krämer.','Die Gilde vergisst keinen, der liefert.']});
 mkN({id:'edwin',name:'Kartograph Edwin',short:'Edwin',abs:1,tx:pk.x,ty:pk.y,look:{body:'#3a4a6a',skin:'#f0d8c0',hair:'#9a9a9a',beard:'#9a9a9a',hat:'#4a3a2a'},persona:'Alter, pedantischer Kartograph in der Kartenstube von Eichenhain. Kann alte und beschädigte Karten entziffern, verkauft Ortsmarker und verbessert Karten, damit man beim Erkunden mehr sieht. Liebt Tinte und Pergament.',greet:['Vorsicht, die Tinte ist noch feucht!','Eine Karte ist nur so gut wie der, der sie zeichnet.','Weißt du, wie viele Furten es in Eldmar gibt? Ich schon.']});}
// v20: Stallmeister Matthes – Schafe, Pferde, Karotten und Sättel
{let mx=PEN.none?VCX+20:PEN.x0-2,my=PEN.none?VCY+16:PEN.y0+2;for(let k=0;k<12&&!walkTile(mx,my);k++){mx--;}mkN({id:'matthes',name:'Stallmeister Matthes',short:'Matthes',abs:1,tx:mx,ty:my,look:{body:'#6a5a3a',skin:'#e0b890',hair:'#7a5a3a',beard:'#7a5a3a',hat:'#8a6a3a'},persona:'Stallmeister von Eichenhain. Kümmert sich um Pferde und Schafe, riecht nach Heu, redet mit seinen Tieren mehr als mit Menschen. Gibt Reitern Sättel und erklärt, wie man Pferde zähmt (drei Karotten) und reitet.',greet:['Ein Pferd ist ein Freund, kein Werkzeug.','Hast du Karotten dabei? Die Tiere riechen das.','Pass auf die Hufe auf.']});}
const HCOL=[['#7a4a26','#2a1a10'],['#2a2422','#141010'],['#d8d2c6','#efe9dc'],['#a0582a','#5a2a12'],['#8a7a6a','#3a3028']];
function spawnHorses(){G.HORSES=[];let ci=0;const mk=(x,y,fx,fy,room,pen)=>G.HORSES.push({x,y,fx,fy,camel:SAH?1:0,c:SAH?['#c8a070','#b08a5a','#d8b884','#a07848','#e0c8a0'][ci%5]:HCOL[ci%5][0],mane:SAH?'#7a5a3a':HCOL[ci%5][1],ci:ci++,room,pen,anim:Math.random()*9,moving:false,graze:Math.random()<.5?1:0,gt:0,wt:1+Math.random()*4,tx:x,ty:y,pat:0,hx0:x,hy0:y,hroom:room,hpen:pen,hfx:fx,hfy:fy});
 for(const r of ROOMS){if(r.kind!=='barn'||r.id==='barn')continue;const boxes=r.id==='stable'?[0,3,9]:[0,6];for(const bx of boxes)mk((r.x0+bx+1)*TILE,(r.y0+1.95)*TILE,0,-1,r,null);}
 if(!PEN.none)for(let i=0;i<2;i++)mk((PEN.x0+2+i*3)*TILE,(PEN.y0+2.5)*TILE,i?-1:1,0,null,PEN);}
function horseTick(h,dt){if(h.ridden){h.x=P.x;h.y=P.y;h.fx=P.fx;h.fy=P.fy;h.moving=P.moving;h.anim=P.anim||0;return;}h.anim+=dt*(h.moving?1:.3);if(h.pat>0)h.pat-=dt;h.gt-=dt;if(h.gt<=0){h.graze=h.room?(Math.random()<.6?1:0):(Math.random()<.7?1:0);h.gt=2+Math.random()*6;}
 if(!h.pen)return;if(h.moving){const dx=h.tx-h.x,dy=h.ty-h.y,d=Math.hypot(dx,dy),sp=24*dt;if(d<=sp){h.moving=false;h.wt=3+Math.random()*7;}else{h.x+=dx/d*sp;h.y+=dy/d*sp;const k=Math.min(1,dt*3);h.fx+=(dx/d-h.fx)*k;h.fy+=(dy/d-h.fy)*k;const l=Math.hypot(h.fx,h.fy)||1;h.fx/=l;h.fy/=l;}return;}
 h.wt-=dt;if(h.wt<=0&&h.pat<=0){const p=h.pen,o=G.HORSES.find(q=>q!==h&&q.pen);for(let k=0;k<8;k++){const nx=(p.x0+1.9+Math.random()*(p.x1-p.x0-2.8))*TILE,ny=(p.y0+1.9+Math.random()*(p.y1-p.y0-2.8))*TILE;if(o&&Math.hypot(nx-o.x,ny-o.y)<TILE*2.2)continue;if(Math.hypot(nx-h.x,ny-h.y)<TILE)continue;h.tx=nx;h.ty=ny;h.moving=true;h.graze=0;break;}if(!h.moving)h.wt=2;}}
function horseVisible(h){if(h.ridden||(P&&P.mount&&P.mount.dead&&G.HORSES&&G.HORSES[P.mount.idx]===h))return false;return h.room?G.room===h.room:!G.room;}
// ===================== v20: Reiten =====================
const HORSEN=['Blitz','Sturmwind','Asche','Donner','Falbe','Mira','Kastanie','Nebel','Rabe','Funke','Sleipnir','Wolke'];
const mountMax=()=>Math.round(140+P.level*9+(P.mount&&P.mount.armor?P.mount.armor.hp||0:0));G.mountMax=mountMax;
const myHorse=()=>P.mount&&G.HORSES?G.HORSES[P.mount.idx]:null;
function feedHorse(h){const idx=G.HORSES.indexOf(h);if(countItem('carrot')<1){patHorse(h);if(!P.mount&&!h._hint){h._hint=1;setTimeout(()=>G.toast(P.carrotOK?'🥕 Mit Karotten könntest du das Pferd zähmen (3 Stück).':'🥕 Pferde lieben Karotten – doch die sind gerade knapp. Gärtnerin Linde zieht welche, aber nur für Leute, denen sie vertraut.','#e8d0a0'),900);}return;}
 if(P.mount){if(idx===P.mount.idx){removeItem('carrot',1);P.mount.hp=Math.min(mountMax(),P.mount.hp+60);h.pat=3;G.toast(`🥕 ${P.mount.name} frisst genüsslich. (+60 Pferde-LP)`,'#e8d0a0');}else{patHorse(h);G.toast(`🐴 Du hast schon ${P.mount.name}.`,'#e8d0a0');}return;}
 removeItem('carrot',1);h.trust=(h.trust||0)+1;h.pat=3;h.graze=0;h.moving=false;for(let i=0;i<6;i++)G.parts.push({x:h.x+rnd(-8,8),y:h.y-14,z:22,vx:rnd(-20,20),vy:-40,life:.9,c:'#ff9a3a'});
 if(h.trust>=3){const nm=pick(HORSEN);P.mount={idx,c:h.c,mane:h.mane,name:nm,hp:0,dead:0,armor:null,saddle:0};P.mount.hp=mountMax();sfx('quest');G.flashT=.5;G.toast(`🐎 Das Pferd vertraut dir! Du nennst es „${nm}“. Für einen Ritt brauchst du noch einen Sattel – Stallmeister Matthes am Stall hilft dir.`,'#ffd54a',true);G.save();}
 else{G.toast(`🥕 Das Pferd frisst und stupst dich an … (${h.trust}/3 Vertrauen)`,'#e8d0a0');sfx('pickup');}}
function dismount(quiet){if(!P.riding)return;P.riding=false;const h=myHorse();if(h){h.ridden=0;let px=P.x-P.fy*26,py=P.y+P.fx*26;if(!canMove(px,py,12)){px=P.x+P.fy*26;py=P.y-P.fx*26;}if(!canMove(px,py,12)){px=P.x;py=P.y+20;}h.x=px;h.y=py;h.fx=P.fx||1;h.fy=P.fy||0;h.room=null;h.pen=null;h.moving=false;h.free=1;}G.S=calc();if(!quiet)G.toast('🐴 Abgesessen.','#e8d0a0');}
G.dismount=dismount;
G.toggleRide=function(){if(P.dead)return;if(P.riding){dismount();return;}
 if(!P.mount){G.toast('🐴 Du hast noch kein Pferd. Zähme eines mit drei Karotten.','#e8d0a0');return;}
 if(!P.mount.saddle){G.toast('🐴 Ohne Sattel kannst du nicht reiten. Stallmeister Matthes am Stall von Eichenhain hilft dir.','#e8d0a0');return;}
 if(P.mount.dead){G.toast(`🐴 ${P.mount.name} ist verletzt und wird im Stall gepflegt. Schlaf eine Nacht in deinem Bett – dann ist es wieder auf den Beinen.`,'#ffab91',true);return;}
 if(G.room){G.toast('🐴 Drinnen kann man nicht reiten.','#e8d0a0');return;}
 const h=myHorse();if(h){const far=h.room||Math.hypot(h.x-P.x,h.y-P.y)>TILE*3;h.ridden=1;h.free=0;G.toast(far?`🐎 Ein Pfiff – ${P.mount.name} trabt herbei. Aufgesessen!`:`🐎 Aufgesessen auf ${P.mount.name}!`,'#ffd54a');}
 P.riding=true;sfx('click');G.S=calc();};
G.canRide=()=>!!(P&&P.mount&&P.mount.saddle);
function horseHurt(d){const m=P.mount;if(!m||m.dead)return;const def=m.armor?m.armor.def:0;d=Math.max(1,Math.round(d*70/(70+def)));m.hp-=d;G.floats.push({x:P.x+14,y:P.y-18,t:'🐴-'+d,c:'#ffb38a',life:.7});if(m.hp<=0)horseDie();}
function horseDie(){const m=P.mount;m.hp=0;m.dead=1;P.riding=false;const h=myHorse();if(h){h.ridden=0;h.free=0;h.x=h.hx0;h.y=h.hy0;h.room=h.hroom;h.pen=h.hpen;h.fx=h.hfx;h.fy=h.hfy;h.trust=3;}G.S=calc();sfx('hurt');G.flashT=.5;G.toast(`💀 ${m.name} ist zusammengebrochen! Stallmeister Matthes bringt es in den Stall. Erst wenn du eine Nacht in deinem Bett geschlafen hast, ist es wieder auf den Beinen.`,'#ff8a80',true);G.save();}
G.mountTick=dt=>{const m=P.mount;if(!m)return;if(m.dead){if(P.riding)P.riding=false;return;}const mx=mountMax();if(m.hp>mx)m.hp=mx;if(m.hp<mx&&!(P.hurtT>0))m.hp=Math.min(mx,m.hp+mx*(P.riding?.004:.02)*dt);if(P.riding&&(G.room||P.dead))dismount(true);};
// Pferderüstung (Barde): fällt bei Zentauren (und selten bei Bossen), stufenabhängig
const BARDN=['Leder-Pferdedecke','Beschlagene Pferdedecke','Kettenbarde','Plattenbarde','Drachenbarde','Mythische Barde'];
function mkBarding(ilvl,rar){ilvl=Math.max(1,Math.round(ilvl));rar=Math.max(0,Math.min(5,rar|0));const M=RMULT[rar]||1;return{uid:(Date.now()%1e8)+'-'+(uidC++),type:'barding',rarity:rar,ilvl,def:Math.round((6+ilvl*1.7)*M),hp:Math.round((20+ilvl*4.5)*M),name:BARDN[rar],v13:1,af:{}};}
G.mkBarding=mkBarding;
G.equipBarding=idx=>{const it=P.inv[idx];if(!it||it.type!=='barding')return false;if(!P.mount){G.toast('🐴 Du brauchst erst ein eigenes Pferd.','#ff8a80');return false;}if(P.level<reqLvl(it)){G.toast(`Benötigt Stufe ${reqLvl(it)}`,'#ff8a80');return false;}const old=P.mount.armor;P.mount.armor=it;P.inv[idx]=old||null;P.mount.hp=Math.min(mountMax(),P.mount.hp+(it.hp||0));G.invDirty=true;G.toast(`🐎 ${P.mount.name} trägt jetzt: ${it.name} (Rüstung ${it.def})`,'#ffd54a');G.save();return true;};
function patHorse(h){h.pat=3;h.graze=0;h.moving=false;h.wt=3;sfx('click');G.toast(pick(['🐴 Das Pferd schnaubt zufrieden und stupst dich an.','🐴 Es wiehert leise und lässt sich den Hals kraulen.','🐴 Das Pferd legt dir den Kopf auf die Schulter.','🐴 Weiches Fell, warme Nüstern. Es mag dich.']),'#e8d0a0');}
function horsePush(){if(P.riding)return;for(const h of G.HORSES||[]){if(!horseVisible(h))continue;const hx=h.x,hy=h.y;if(Math.abs(hx-P.x)>TILE*2||Math.abs(hy-P.y)>TILE*2)continue;const L=.72*TILE;const ax=hx-h.fx*L,ay=hy-h.fy*L,bx=hx+h.fx*L,by=hy+h.fy*L;const vx=bx-ax,vy=by-ay;let t=((P.x-ax)*vx+(P.y-ay)*vy)/(vx*vx+vy*vy);t=Math.max(0,Math.min(1,t));const cx=ax+vx*t,cy=ay+vy*t;const dx=P.x-cx,dy=P.y-cy,d=Math.hypot(dx,dy),R=.42*TILE+10;if(d<R&&d>.01){const nx=cx+dx/d*R,ny=cy+dy/d*R;if(canMoveP(nx,ny,10)){P.x=nx;P.y=ny;}}}}
G.horseVisible=horseVisible;
G.smithStock=()=>{const day=Math.floor((P.dayT||0)/720);let st=P.smithStock;if(!st||st.day!==day||st.lvl!==P.level){const L=P.level||1,maxR=L<6?1:L<12?2:L<20?3:L<30?4:5,items=[];const keys=['sword','axe','mace','spear','dagger','greatsword','halberd','warhammer','bow','longbow','crossbow','ritter','waechter','waldlaeufer','magier','heiler','ring','amulet'].filter(k=>WKIND[k]||SETS[k]||k==='ring'||k==='amulet');
  for(let i=0;i<8;i++){const rr=Math.random();let r=rr<.45?0:rr<.75?1:rr<.9?2:rr<.97?3:4;if(i===0)r=maxR;r=Math.min(r,maxR);const it=lootItem(pick(keys),L,r,{});if(!it)continue;it.shopPrice=Math.round(sellPrice(it)*7/(1+r*.35)/5)*5;items.push(it);}
  st=P.smithStock={day,lvl:L,items};}return st.items;};
G.buyGear=i=>{const st=G.smithStock(),it=st[i];if(!it)return false;if(P.gold<it.shopPrice){G.toast('Nicht genug Gold','#ff8a80');return false;}if(!P.inv.some((s,k)=>k>=9&&!s)&&!P.inv.some(s=>!s)){G.toast('Kein Platz im Rucksack','#ff8a80');return false;}P.gold-=it.shopPrice;const c=Object.assign({},it);delete c.shopPrice;give(c);st.splice(i,1);sfx('coin');G.invDirty=true;return true;};
G.dev={mkStack,give,genItem,gainXP,STACK,RAR,BUILD,spawnHorses:()=>{G.HORSES=null;}};

// ===== v12.3: Waldpfad zum Angler & Entdeckungen =====
{const A=BUILD.find(b=>b.id==='angler'),sx=A.door.tx,sy=A.door.ty+1;let best=null,bd=1e9;for(let k=0;k<RLIST.length;k+=2){const d=Math.hypot(RLIST[k]-sx,RLIST[k+1]-sy);if(d<bd){bd=d;best=[RLIST[k],RLIST[k+1]];}}
 const carve=(x,y)=>{const t=tileAt(x,y);if(t===T.HOUSE||t===T.DOOR||t===T.BRIDGE||t===T.WAYSTONE||t===T.CHEST||t===T.PATH)return;map[y*W+x]=t===T.WATER?T.BRIDGE:T.PATH;};
 if(best){const [ex,ey]=best,n=Math.ceil(bd*2);for(let k=0;k<=n;k++){const f=k/n,x=Math.round(sx+(ex-sx)*f+Math.sin(f*7)*1.6),y=Math.round(sy+(ey-sy)*f+Math.cos(f*5)*1.2);carve(x,y);}
  // kleines Schild am Abzweig
  G.ANGSIGN={tx:ex,ty:ey};}}
for(const b of BUILD){if(!b.room||!b.door)continue;for(let d=1;d<=2;d++){const x=b.door.tx,y=b.door.ty+d,t=tileAt(x,y);if(t===T.HOUSE||t===T.DOOR)continue;if(SOLIDS[t]||t===T.WATER||t===T.SWAMP||t===T.LAVA||t===T.ICE)map[y*W+x]=T.COBBLE;}}
const POI=[];G.POI=POI;
{const groundOf=b=>b==='winter'?T.SNOW:b==='desert'||b==='dune'?T.SAND:b==='ash'?T.ASH:b==='waste'||b==='peaks'?T.DIRT:T.GRASS;
 const DEF=[[120,660,'skeleton','Gefallener Abenteurer','Ein Skelett in rostiger Rüstung umklammert noch seinen Beutel. Er hat es nicht aus dem Moor geschafft.'],
  [340,460,'stones','Alter Steinkreis','Uralte Steine stehen im Kreis. Man sagt, hier hätten die ersten Könige von Eldmar geschworen.'],
  [910,580,'camp','Verlassenes Jägerlager','Die Glut ist längst kalt. Wer hier lagerte, ist in großer Eile aufgebrochen.'],
  [1040,500,'grove','Verborgene Lichtung','Sonnenlicht fällt durch die Baumkronen. Die Luft riecht nach Blüten, du fühlst dich erfrischt.'],
  [460,260,'cairn','Gipfelsteinmann','Wanderer haben hier Steine aufgeschichtet. In einen ist eingeritzt: „Der Drache schläft nie ganz.“'],
  [190,260,'stones','Frostkreis','Die Steine sind von Raureif überzogen, aber in der Mitte schmilzt der Schnee nie.'],
  [940,220,'skeleton','Verkohlte Überreste','Ein Abenteurer, der dem Drachen zu nahe kam. Seine Schätze hat das Feuer verschont.'],
  [600,940,'cairn','Grenzstein der Alten','Ein verwitterter Stein markiert die alte Grenze des Königreichs. Darunter ist etwas vergraben.'],
  [940,1010,'camp','Karawanenrast','Eine verlassene Rast der Wüstenhändler. In einer Kiste liegt noch Ware.'],
  [120,940,'grove','Elfenlichtung','Glühende Pilze bilden einen Ring. Es heißt, wer hier rastet, kehrt gestärkt zurück.'],
  [370,1000,'skeleton','Verirrter Pilger','Er suchte die Abtei und fand nur den Schattenwald.'],
  [720,770,'stones','Sonnenstein','Ein einzelner Stein, der mittags keinen Schatten wirft.'],
  [690,700,'cairn','Steinmännchen mit Inschrift','In einen Stein ist geritzt: „Diese Welt erschuf Akuma. Wer dies liest, hat zu viel Zeit – und genau richtig erkundet.“'],
  [520,520,'grove','Feenring','Ein Kreis aus winzigen Pilzen. In der Mitte liegt ein Hut, nicht größer als dein Daumen. Du fühlst dich erfrischt.'],
  [640,780,'skeleton','Der ungeduldige Abenteurer','Neben dem Skelett liegt ein Zettel: „Bin gleich wieder da. Nur kurz Level 40 holen.“'],
  [420,620,'stones','Verwitterter Steinkreis','Zwölf Steine, einer fehlt. Bauer Jorg schwört, dass er ihn nicht für seinen Stall geklaut hat.'],
  [760,720,'camp','Lager eines Kartografen','Überall Skizzen derselben Wiese. Auf der letzten steht nur: „Alles ist doppelt so groß geworden?!“'],
  [880,380,'rune','Runenstein von Aschental','Die Runen erzählen von einem Dorf, das zweimal brannte – einmal durch Feuer, einmal durch Verrat.'],
  [330,520,'skeleton','Versunkener Fischer','Er wollte im Moor angeln. Seine Rute ragt noch aus dem Schlamm.'],
  [210,700,'rune','Moorstein','„Wer im Nebel wandelt, hört die Toten flüstern. Wer zurückflüstert, bleibt.“'],
  [90,880,'grove','Irrlichtlichtung','Kleine Lichter tanzen über dem Wasser und weichen dir aus. Eines setzt sich kurz auf deine Schulter.'],
  [960,640,'camp','Verlassenes Holzfällerlager','Die Axt steckt noch im Stamm. Daneben eine Spur aus Goblinfüßen.'],
  [1100,460,'cairn','Grenzstein des Finsterwalds','„Bis hierher und nicht weiter“, steht darauf. Dahinter beginnt der Nebel.'],
  [1080,760,'skeleton','Gefallener Späher','Er trägt das Wappen von Eichenhain. In seiner Hand: ein leerer Kartenköcher.'],
  [520,1000,'rune','Runenstein der Schlucht','Eine Zeichnung zeigt Orks, die einer Gestalt mit eiserner Krone huldigen.'],
  [700,1080,'camp','Verlassene Grabungsstelle','Spitzhacken, Seile und ein Tagebuch: „Tag 40: Golems. Überall Golems.“'],
  [360,1100,'grove','Schattenquelle','Eine Quelle, so klar wie Glas, mitten im finstersten Wald. Das Wasser schmeckt nach Minze.'],
  [180,1040,'skeleton','Der letzte Pilger','Auf seinem Grabstein steht: „Er hatte nur eine Zeile Text.“'],
  [960,1100,'cairn','Sandbedeckter Obelisk','Eine Inschrift warnt: „Wer den Sandkönig weckt, weckt auch seinen Hunger.“'],
  [1180,1000,'camp','Oase des Händlers','Ein Teppich, eine leere Wasserkanne und ein Schild: „Bin beten. Nicht klauen.“'],
  [1040,300,'skeleton','Verbrannter Drachenjäger','Ein Helm mit Hörnern. Gunnar würde ihn erkennen.'],
  [820,160,'rune','Runenstein der Asche','„Ignarok war einst ein Wächter. Dann vergaß er, was er bewachte.“'],
  [640,220,'stones','Hügelkreis der Zwerge','Zwergenrunen: „Hier tranken Durins Ahnen auf jedes neue Bier.“'],
  [400,120,'skeleton','Erfrorener Sammler','Er umklammert eine Feder von etwas sehr Großem.'],
  [260,320,'grove','Nordlichtlichtung','Selbst im Schnee blühen hier blaue Blumen. Der Himmel schimmert grün.'],
  [150,240,'cairn','Steinmann der Skalden','„Die beste Geschichte ist die, die du selbst erlebst.“ – Skaldin Ylva'],
  [1250,700,'rune','Nebelrune','Die Rune leuchtet violett, als du näherkommst. Ein Summen geht davon aus.'],
  [1260,500,'skeleton','Gefallener Nebelwächter','Seine Rüstung trägt das Zeichen von Nebelwacht. Er fiel mit dem Gesicht zum Nebel.'],
  [1290,860,'grove','Herz des Nebels','Hier lichtet sich der Nebel. Ein uralter Baumstumpf atmet ruhig wie ein schlafendes Tier.'],
  [1230,360,'camp','Lager der Nebelzwerge','Seltsame Werkzeuge aus blauem Metall. Ein Topf mit noch warmem Eintopf.'],
  [560,440,'cairn','Ein rostiges Schwert im Stein','Es steckt fest. Ganz fest. Vielleicht später. Vielleicht nie.'],
  [600,860,'stones','Der singende Stein','Wenn der Wind darüber streicht, klingt es fast wie Lukas’ Laute. Nur schöner.']];
 const near=(x,y)=>BUILD.some(b=>x>b.x-8&&x<b.x+b.w+8&&y>b.y-8&&y<b.y+b.h+8)||TOWNS.some(t=>Math.hypot(t.x-x,t.y-y)<t.r+8)||cV(x,y)<RV+4;
 DEF.forEach(([x0,y0,kind,name,text],i)=>{let best=null;for(let r=0;r<30&&!best;r+=2)for(let k=0;k<16&&!best;k++){const an=k/16*6.283,x=Math.round(x0+Math.cos(an)*r),y=Math.round(y0+Math.sin(an)*r);if(x<8||y<8||x>WW-8||y>H-8||near(x,y))continue;let wat=0;for(let dy=-3;dy<=3;dy++)for(let dx=-3;dx<=3;dx++){const t=tileAt(x+dx,y+dy);if(t===T.WATER||t===T.LAVA||t===T.HOUSE||t===T.WAYSTONE||t===T.PATH||t===T.COBBLE)wat++;}if(!wat)best=[x,y];}
  if(!best)return;const [cx,cy]=best,g=groundOf(biome(cx,cy));for(let dy=-4;dy<=4;dy++)for(let dx=-4;dx<=4;dx++){if(dx*dx+dy*dy>18)continue;map[(cy+dy)*W+cx+dx]=g;}
  const id='poi'+i;let chest=true;
  if(kind==='stones'){for(let k=0;k<8;k++){const an=k/8*6.283;map[(cy+Math.round(Math.sin(an)*3))*W+cx+Math.round(Math.cos(an)*3)]=T.ROCK;}}
  else if(kind==='cairn'){map[(cy-1)*W+cx]=T.RUIN;map[(cy-1)*W+cx+1]=T.ROCK;}
  else if(kind==='rune'){map[(cy-1)*W+cx]=T.WAYSTONE===undefined?T.ROCK:T.RUIN;chest=h2(cx,cy,5)<.5;}
  else if(kind==='camp'){map[(cy-2)*W+cx-1]=T.TENT;map[cy*W+cx+2]=T.FIRE;map[(cy+1)*W+cx-2]=T.STUMP;}
  else if(kind==='skeleton'){map[cy*W+cx-1]=T.BONES;map[(cy+1)*W+cx+1]=T.BONES;}
  else if(kind==='grove'){for(let k=0;k<10;k++){const an=k/10*6.283;const x=cx+Math.round(Math.cos(an)*3),y=cy+Math.round(Math.sin(an)*3);map[y*W+x]=biome(cx,cy)==='dark'?T.MUSH:T.FLOWER;}chest=false;}
  if(chest)OCH.push({id:'c_'+id,tx:cx,ty:cy,loot:'canyon'});POI.push({id,name,text,kind,tx:cx,ty:cy});});}
// Steinbruch gleich vor den Mauern der ersten Stadt (in jedem Reich): halbrunde Felskante mit festen Erzen, damit man dort alles für den Anfang findet
const QORE=new Map(),QFLOOR=/^(dune|desert)$/.test(biome(VCX,VCY+CR+12))?T.SAND:T.DIRT;let QUARRY=null;
{const FREE=new Set([T.GRASS,T.GRASS2,T.DIRT,T.FLOWER,T.SAND,T.TREE,T.ROCK,T.DGRASS,T.SWAMP,T.DEAD,T.STUMP,T.MUSH,T.CACTUS,T.BONES,T.HERBS]),R0=8;
 const ok=(x,y)=>{if(cV(x,y)<RV+R0+2||x<R0+4||y<R0+4||x>WW-R0-4||y>H-R0-4)return false;for(let dy=-R0;dy<=R0;dy++)for(let dx=-R0;dx<=R0;dx++)if(dx*dx+dy*dy<=R0*R0&&!FREE.has(tileAt(x+dx,y+dy)))return false;
  const near=(l,d)=>l.some(o=>Math.hypot((o.tx!=null?o.tx:o.x)-x,(o.ty!=null?o.ty:o.y)-y)<d);return !near(POI,14)&&!near(OCH,12)&&!near(WAYS,12)&&!near(TOWNS.map(t=>({x:t.x,y:t.y})),40)&&!BUILD.some(b=>x>b.x-12&&x<b.x+b.w+12&&y>b.y-12&&y<b.y+b.h+12)&&!inCastle(x,y);};
 for(let d=CR+R0+3;d<CR+90&&!QUARRY;d+=2)for(let k=0;k<48&&!QUARRY;k++){const an=Math.PI/2+(k%2?1:-1)*Math.ceil(k/2)/48*6.283,x=Math.round(VCX+Math.cos(an)*d),y=Math.round(VCY+Math.sin(an)*d);if(ok(x,y))QUARRY={tx:x,ty:y};}
 if(QUARRY){const {tx:cx,ty:cy}=QUARRY,put=(x,y,o)=>{map[y*W+x]=T.ROCK;QORE.set(fk(x,y),o);};
  for(let dy=-6;dy<=6;dy++)for(let dx=-7;dx<=7;dx++)if(dx*dx/49+dy*dy/36<=1.02)map[(cy+dy)*W+cx+dx]=QFLOOR;
  const Q='kupfererz,,eisenerz,kohle,,kupfererz,eisenerz,,kohle,kupfererz,,eisenerz,,kohle,kupfererz,,eisenerz,kupfererz,kohle,'.split(',');let i=0;
  for(let k=0;k<20;k++){const an=Math.PI*(.96+k/19*1.08),x=cx+Math.round(Math.cos(an)*6.2),y=cy+Math.round(Math.sin(an)*5.2);if(!QORE.has(fk(x,y)))put(x,y,Q[i++%Q.length]||null);}
  for(const [dx,dy,o] of [[-3,-3,'eisenerz'],[3,-2,'kohle'],[0,-3,null],[4,1,'kupfererz'],[-4,0,null],[-2,2,'eisenerz']])put(cx+dx,cy+dy,o);
  POI.push({id:'bruch',name:'Alter Steinbruch',text:'In der Felskante glänzen Kupfer, Eisen und Kohle. Mit einer Spitzhacke holst du sie heraus.',kind:'bruch',tx:cx,ty:cy});
  const w=['Osten','Südosten','Süden','Südwesten','Westen','Nordwesten','Norden','Nordosten'][(Math.round(Math.atan2(cy-VCY,cx-VCX)/(Math.PI/4))+8)%8];QUARRY.dir=w;
  STACK.spitzhacke.desc+=` Ein Steinbruch liegt im ${w} vor den Stadtmauern.`;}
 else console.warn('kein Platz für den Steinbruch');G.QUARRY=QUARRY;}
// ===== v18: Wildwechsel-Pfade, versteckte Truhen und Erreichbarkeit =====
(()=>{const R=(i,k)=>h2(i,k,1801);const okB=new Set(['forest','dark','mist','meadow','winter','swamp']);
 const groundAt=(x,y)=>{const b=biome(x,y);return b==='winter'?T.SNOW:b==='swamp'?T.SWAMP:(b==='dark'||b==='mist'||b==='heath')?T.DGRASS:b==='desert'||b==='dune'?T.SAND:b==='waste'||b==='peaks'?T.DIRT:b==='ash'?T.ASH:T.GRASS2;};
 const SOFT=new Set([T.TREE,T.DEAD,T.STUMP,T.MUSH,T.ROCK,T.CACTUS]);
 const carve1=(x,y)=>{if(x<4||y<4||x>=WW-4||y>=H-4)return;const t=map[y*W+x];if(SOFT.has(t))map[y*W+x]=groundAt(x,y);};
 let made=0;for(let i=0;i<3000&&made<260;i++){let x=8+Math.floor(R(i,1)*(WW-16)),y=8+Math.floor(R(i,2)*(H-16));const b=biome(x,y);if(!okB.has(b)||cV(x,y)<RV+12||townAt(x,y))continue;
  let tr=0;for(let dy=-3;dy<=3;dy++)for(let dx=-3;dx<=3;dx++)if(map[(y+dy)*W+x+dx]===T.TREE)tr++;if(tr<16)continue;
  made++;let a=R(i,3)*6.283;const len=16+Math.floor(R(i,4)*36);for(let st=0;st<len;st++){carve1(Math.round(x),Math.round(y));a+=(h2(i,st,1802)-.5)*.9;x+=Math.cos(a);y+=Math.sin(a);if(x<6||y<6||x>WW-6||y>H-6)break;}
  if(made%3===0){const cx=Math.round(x),cy=Math.round(y);if(cx>6&&cy>6&&cx<WW-6&&cy<H-6&&!townAt(cx,cy)){for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++)carve1(cx+dx,cy+dy);const t=map[cy*W+cx];if(!SOLIDS[t]&&t!==T.WATER&&t!==T.LAVA)OCH.push({id:'s_'+i,tx:cx,ty:cy,loot:'secret'});}}}
 function erreichbar(){
 // Erreichbarkeit: abgeschlossene Inseln mit dem Rest der Welt verbinden (Bäume/Felsen weg, über Wasser Stege)
 const N=WW*H,par=new Int32Array(N).fill(-1),SOFTA=new Uint8Array(128);SOFT.forEach(t=>SOFTA[t]=1);const cost=i=>{const y0=(i/WW)|0,t=map[y0*W+i-y0*WW];if(!SOLIDS[t]||t===T.CLIMB||t===T.BARRIER||t===T.LEDGE||t===T.WAYSTONE)return 0;if(SOFTA[t])return 1;if(t===T.WATER)return 2;return -1;};
 const start=VCY*WW+VCX+2;const best=new Int32Array(N).fill(1e9);best[start]=0;
 // Dijkstra mit kleiner Gewichtung über Ringpuffer (0-1-2-BFS)
 const buckets=[[start],[],[]];let cur=0,bi=0,guard=0;const done=new Uint8Array(N);
 while(guard++<40000000){let list=buckets[bi%3];if(!list.length){let any=false;for(let k=1;k<=2;k++)if(buckets[(bi+k)%3].length){any=true;break;}if(!any)break;bi++;continue;}const i=list.pop();if(done[i])continue;done[i]=1;const x=i%WW,y=(i/WW)|0;
  for(let q4=0;q4<4;q4++){const dx=DX4[q4],dy=DY4[q4];const nx=x+dx,ny=y+dy;if(nx<3||ny<3||nx>=WW-3||ny>=H-3)continue;const j=ny*WW+nx;if(done[j])continue;const c=cost(j);if(c<0)continue;const nd=best[i]+c;if(nd<best[j]){best[j]=nd;par[j]=i;buckets[(bi+c)%3].push(j);}}}
 // Inseln (begehbare Felder, die nur über Umwege erreichbar sind) finden und verbinden
 const seen=new Uint8Array(N);let fixed=0;
 for(let i=0;i<N;i++){if(seen[i]||best[i]===0||best[i]>=1e9||cost(i)!==0)continue;const comp=[i];seen[i]=1;let mi=i;for(let k=0;k<comp.length;k++){const c=comp[k],x=c%WW,y=(c/WW)|0;if(best[c]<best[mi])mi=c;for(let q4=0;q4<4;q4++){const dx=DX4[q4],dy=DY4[q4];const j=(y+dy)*WW+x+dx;if(!seen[j]&&best[j]>0&&best[j]<1e9&&cost(j)===0){seen[j]=1;comp.push(j);}}}
  if(comp.length<5)continue;let c=mi,g2=0;while(c>=0&&best[c]>0&&g2++<4000){const x=c%WW,y=(c/WW)|0,t=map[y*W+x];if(SOFT.has(t))map[y*W+x]=groundAt(x,y);else if(t===T.WATER)map[y*W+x]=T.BRIDGE;c=par[c];}fixed++;}
 // winzige, weiterhin unerreichbare Lücken (1–4 Felder) zuwachsen lassen, damit man nirgends feststecken kann
 {const pass=i=>{const t=map[Math.floor(i/WW)*W+i%WW];return !SOLIDS[t]||t===T.CLIMB||t===T.BARRIER||t===T.LEDGE;};const rs=new Uint8Array(N);const q=[start];rs[start]=1;for(let k=0;k<q.length;k++){const c=q[k],x=c%WW,y=(c/WW)|0;for(let q4=0;q4<4;q4++){const dx=DX4[q4],dy=DY4[q4];const nx=x+dx,ny=y+dy;if(nx<1||ny<1||nx>=WW-1||ny>=H-1)continue;const j=ny*WW+nx;if(!rs[j]&&pass(j)){rs[j]=1;q.push(j);}}}
  const s3=new Uint8Array(N);for(let i=0;i<N;i++){if(rs[i]||s3[i]||!pass(i))continue;const comp=[i];s3[i]=1;for(let k=0;k<comp.length&&comp.length<6;k++){const c=comp[k],x=c%WW,y=(c/WW)|0;for(let q4=0;q4<4;q4++){const dx=DX4[q4],dy=DY4[q4];const j=(y+dy)*WW+x+dx;if(!rs[j]&&!s3[j]&&pass(j)){s3[j]=1;comp.push(j);}}}
   if(comp.length<5)for(const c0 of comp){const x=c0%WW,y=(c0/WW)|0,t=map[y*W+x];if(t===T.WATER||t===T.BRIDGE||t===T.WAYSTONE||t===T.PATH||t===T.COBBLE||t===T.LEDGE||t===T.CLIMB)continue;if(OCH.some(o=>o.tx===x&&o.ty===y))continue;const b=biome(x,y);map[y*W+x]=(b==='desert'||b==='waste'||b==='ash'||b==='peaks')?T.ROCK:T.TREE;}}}
 return{fixed};}
 // In der Datei stehen nur die Änderungen an der Karte (vorher XOR nachher), fast alles 0
 const AEND=new Uint8Array(W*H);
 teil('wege',kennung(erreichbar,groundAt,String(summe(map)),String(summe(BIO)),[...SOLIDS].join(''),[...SOFT],DX4,DY4,OCH.map(o=>[o.tx,o.ty])),AEND,()=>{const vor=map.slice(),z=erreichbar();for(let i=0;i<vor.length;i++){AEND[i]=map[i]^vor[i];map[i]=vor[i];}return z;},z=>{G.REACHFIX=z.fixed;});
 for(let i=0;i<AEND.length;i++)if(AEND[i])map[i]^=AEND[i];})();
// v45: Regionshinweis beim ersten Betreten (Gegnerstufen + Einschätzung)
function regionTick(){const tx=Math.floor(P.x/TILE),ty=Math.floor(P.y/TILE);{const tw=townAt(tx,ty);if(tw){P.tseen=P.tseen||{};if(!P.tseen[tw.id]){P.tseen[tw.id]=1;const rk=TREALM[tw.id];G.toast(`🏰 ${tw.name}${rk?' · '+REALMS[rk].n+' ('+stance(REP()[rk]||0)+')':''}`,'#ffe9b0',true);}return;}}const b=biome(tx,ty);const z=NZ[b];if(!z||townAt(tx,ty))return;P.bseen=P.bseen||{};if(P.bseen[b])return;P.bseen[b]=1;const L=P.level,c=L>=z[0]?'#7be07f':L>=z[0]-3?'#ffd54a':'#ff7a6a',t=L>=z[0]?'Du bist bereit.':L>=z[0]-3?'Vorsicht – die Gegner sind etwas stärker als du.':'Sehr gefährlich – sammle erst Erfahrung in einer leichteren Region.';G.toast(`🧭 ${ZN[b]} · Gegner Stufe ${z[0]}–${z[1]}. ${t}`,c,true);}
G.regionOf=pt=>{if(!pt)return null;const tx=Math.floor(pt.x/TILE),ty=Math.floor(pt.y/TILE);if(tx<0||tx>=WW)return null;const b=biome(tx,ty);const z=NZ[b];return z?{b,n:ZN[b],r:z}:null;};
// v45: Walküren Brynja und Eira kämpfen beim Sturm auf Schwarzwall an der Seite des Spielers
function allyTick(n,dt){const st=curStep();const on=!!st&&st.id==='dorn'&&P.macc&&!P.mflag&&!G.room&&!P.dead&&Math.hypot(P.x/TILE-SCHWC.x,P.y/TILE-SCHWC.y)<75;
 if(!on){if(n.ally){n.ally=0;n.x=n.hx;n.y=n.hy;n.path=[];n.moving=false;n.act=null;n.loc=n._aloc||null;}return false;}
 const side=n.id==='brynja'?-1:1;if(!n.ally){n.ally=1;n._aloc=n.loc;n.loc=null;n.path=[];n.x=P.x+side*40;n.y=P.y+30;G.toast(`🛡 Walküre ${n.short||n.name} kämpft an deiner Seite!`,'#9be7ff',true);}
 n.atk=(n.atk||0)-dt;const dP=Math.hypot(P.x-n.x,P.y-n.y);if(dP>TILE*14){n.x=P.x+side*40;n.y=P.y+30;}
 let tg=null,bd=1e9;for(const m of G.mons){if(m.dead||m.passive&&!m.aggro)continue;const d=Math.hypot(m.x-n.x,m.y-n.y);if(d<TILE*8&&Math.hypot(m.x-P.x,m.y-P.y)<TILE*11&&d<bd){bd=d;tg=m;}}
 let gx,gy,reach=0;if(tg){gx=tg.x;gy=tg.y;reach=28+(tg.r||12);}else{gx=P.x+side*44;gy=P.y+26;reach=18;}
 const dx=gx-n.x,dy=gy-n.y,d=Math.hypot(dx,dy)||1;n.moving=d>reach;if(n.moving){const sp=Math.min(d-reach+2,200*dt),nx=n.x+dx/d*sp,ny=n.y+dy/d*sp;if(canMove(nx,ny,9)){n.x=nx;n.y=ny;}else if(canMove(nx,n.y,9))n.x=nx;else if(canMove(n.x,ny,9))n.y=ny;}n.fx=dx/d;n.fy=dy/d;
 if(tg&&d<=reach+16&&n.atk<=0){n.atk=.75;n.swingAt=G.time;const S=G.S||calc();hitMonster(tg,Math.max((S.total||10)*.6,tg.maxhp*(tg.boss?.012:.07)/Math.max(.2,lvlMul(tg))/(1-Math.min(.9,tg.armor||0))),false,{ally:1});for(let i=0;i<5;i++)G.parts.push({x:tg.x,y:tg.y-10,z:14,vx:rnd(-60,60),vy:rnd(-60,60),life:.35,c:'#bfe8ff'});}
 return true;}
G.allyOn=()=>NPCS.some(n=>n.ally);
// v46: Brennende Stellen in den Aschenbergen (Feuer verbrennt den Spieler) + lebendige Umgebung
const fireAt=(tx,ty)=>{if(G.tileAt(tx,ty)!==T.ASH||biome(tx,ty)!=='ash'||townAt(tx,ty))return false;return h2(tx,ty,SEED+555)<.014&&cV(tx,ty)>RV+20;};G.fireAt=fireAt;
// v47: Lichtschein des Spielers – dezent; Fackel und Licht-Schmuck vergrößern ihn
G.plLight=()=>{const h=P.inv&&P.inv[P.sel];let l=1;if(h&&h.id==='fackel')l+=1.3;if(G.v57Light)l+=G.v57Light();const S=G.S||{};l+=(S.light||0);return l;};G.torchOn=()=>{const h=P.inv&&P.inv[P.sel];return !!(h&&(h.id==='fackel'||h.id==='laterne'));};
let ambT=0,fireHT=0;function ambientTick(dt){if(G.room||P.dead)return;ambT-=dt;fireHT-=dt;const ptx=Math.floor(P.x/TILE),pty=Math.floor(P.y/TILE),b=biome(ptx,pty);
 if(fireAt(ptx,pty)&&fireHT<=0){fireHT=.6;hitPlayer(Math.max(4,Math.round(G.S.maxhp*.035)),{fire:1,burn:1,type:'fire',lvl:zoneLevel(ptx,pty)});if(!P._fireTip){P._fireTip=1;G.toast('🔥 Das Feuer verbrennt dich – geh nicht durch die Flammen!','#ff8a50',true);}}
 if(ambT>0)return;ambT=.08;const di=G.dayInfo();
 if(b==='ash'){if(!G._fires||G._fireK!==ptx+','+pty){G._fireK=ptx+','+pty;G._fires=[];for(let y=pty-10;y<=pty+10;y++)for(let x=ptx-14;x<=ptx+14;x++)if(fireAt(x,y))G._fires.push([x,y]);}for(const [tx,ty] of G._fires)for(let k=0;k<2;k++)G.parts.push({x:(tx+.2+Math.random()*.6)*TILE,y:(ty+.2+Math.random()*.6)*TILE,z:6,vx:rnd(-10,10),vy:rnd(-10,10),vz:rnd(50,110),life:rnd(.35,.8),c:Math.random()<.5?'#ff6a1a':'#ffc23a'});}
 if(b==='ash'&&Math.random()<.6)G.parts.push({x:P.x+rnd(-400,400),y:P.y+rnd(-300,300),z:rnd(20,90),vx:rnd(-12,12),vy:rnd(-6,6),vz:rnd(5,20),life:rnd(1.2,2.4),c:Math.random()<.3?'#ff7a2a':'#8a8580'});
 else if((b==='winter'||b==='peaks')&&Math.random()<.8)G.parts.push({x:P.x+rnd(-420,420),y:P.y+rnd(-320,320),z:rnd(60,120),vx:rnd(-20,5),vy:rnd(-4,4),vz:-rnd(15,30),life:rnd(2,3.5),c:'#f4f8ff'});
 else if(di.night&&(b==='swamp'||b==='dark'||b==='mist'||b==='forest'||b==='meadow')&&Math.random()<(b==='swamp'||b==='dark'?.45:.22))G.parts.push({x:P.x+rnd(-380,380),y:P.y+rnd(-280,280),z:rnd(10,50),vx:rnd(-15,15),vy:rnd(-15,15),vz:rnd(-5,5),life:rnd(2,4),c:b==='mist'?'#b8a8ff':'#d8ff6a',ff:b==='mist'?'184,168,255':'216,255,106'});
 else if(b==='meadow'&&!di.night&&Math.random()<.12)G.parts.push({x:P.x+rnd(-380,380),y:P.y+rnd(-280,280),z:rnd(10,40),vx:rnd(-25,25),vy:rnd(-25,25),vz:rnd(-5,5),life:rnd(1.5,2.5),c:pick(['#fff3a0','#ffd0f0','#ffffff'])});}
let poiT=0;function poiTick(dt){poiT+=dt;if(poiT<.5||G.room)return;poiT=0;try{regionTick();}catch(e){}P.disc=P.disc||{};for(const p of POI){if(P.disc[p.id])continue;if(Math.hypot(P.x/TILE-p.tx,P.y/TILE-p.ty)<4.5){P.disc[p.id]=1;const n=Object.keys(P.disc).length;sfx('rare');gainXP(60+zoneLevel(p.tx,p.ty)*12);if(p.kind==='grove'){const S=G.calc();P.hp=S.maxhp;P.mp=S.maxMp;}G.toast(`✦ Entdeckt: ${p.name} (${n}/${POI.length})\n${p.text}`,'#ffe9a0',true);G.save();}}}
// Hooks
G.v8tick=dt=>{poiTick(dt);if(P.home&&P.home.build)G.homeBuildTick();try{ambientTick(dt);}catch(e){}G._natT=(G._natT||0)-dt;if(G._natT<=0){G._natT=5;G.decoTick();if(P.buffs){let ch=false;for(const k in P.buffs)if(P.buffs[k]<=P.dayT){delete P.buffs[k];ch=true;}if(ch){G.S=calc();G.toast('⌛ Eine Stärkung ist abgeklungen.','#ccc');}}if(P.chopped&&Object.keys(P.chopped).length)applyTrees();if(P.mined)applyMined();try{G.oreTip();}catch(e){}}if(!G.HORSES)spawnHorses();if(P.riding){const mh=myHorse();if(mh&&!mh.ridden)mh.ridden=1;}G.mountTick(dt);for(const h of G.HORSES)if(h.ridden||(h.room?G.room===h.room:(!G.room&&Math.hypot(h.x-P.x,h.y-P.y)<TILE*40)))horseTick(h,dt);horsePush();G.fishTick(dt);if(!G.CATS)spawnCats();for(const c of G.CATS)if(!G.room&&Math.hypot(c.x-P.x,c.y-P.y)<TILE*30)catTick(c,dt,false);if(P.pet){if(!G.PET)G.PET={x:P.x,y:P.y+14,fx:0,fy:1,c:P.pet.c,anim:0,room:G.room,pet:1};catTick(G.PET,dt,true);}
 if(P.main===6&&!P.frost&&!P.q.frostHint){P.q.frostHint=1;G.toast('❄ Gunnar: „Ohne das Frostherz vom Frostgipfel verbrennt dich Ignarok! Klettere hinauf, ganz im Nordwesten der Frostlande.“','#81d4fa',true);}
 if(G.sleepFx>0)G.sleepFx-=dt;};
G.fishAct=fishAct;

// ===================== v22 (Teil 3B): Möbel & Deko, Haus-Upgrades, Wochentage, Casino, Läden, Strafen =====================
// ---- Wochentage & Uhrzeit (Tag 0 = Montag, t=0 entspricht 06:00 Uhr)
const WDAY=['Montag','Dienstag','Mittwoch','Donnerstag','Freitag','Samstag','Sonntag'],WD2=['Mo','Di','Mi','Do','Fr','Sa','So'];
const wday=()=>Math.floor(((P&&P.dayT)||0)/DAYLEN)%7;
const hourOf=t=>(6+t/DAYLEN*24)%24;
const clockStr=t=>{const h=hourOf(t),hh=Math.floor(h),mm=Math.floor((h-hh)*60/10)*10;return String(hh).padStart(2,'0')+':'+String(mm).padStart(2,'0');};
Object.assign(G,{WDAY,WD2,wday,hourOf,clockStr});
// ---- Öffnungszeiten (Stunden von–bis, Tage-Maske; bis < von = über Mitternacht)
const HOURS={chapel:[7,20,'all'],craft:[9,18,'MoSa'],shop:[8,19,'MoSa'],inn:[10,2,'all'],potion:[8,20,'all'],casino:[12,2,'all'],guild:[8,20,'MoSa']};
const HCLS=id=>id==='anselm'?'chapel':id==='holger'||id==='flora'||id==='baldur'?'craft':id==='edwin'||id==='isolde'?'guild':/^(wirt|inn_)/.test(id)?'inn':/^(fortunato|kasimir|bella)$/.test(id)?'casino':/^(wenda|pot_)/.test(id)||id==='brann'||id==='mara'?'potion':'shop';
G.shopOpen=(id,t,wd)=>{const c=HOURS[HCLS(id)],h=hourOf(t==null?G.dayInfo().t:t);if(wd==null)wd=wday();let open=c[1]>c[0]?(h>=c[0]&&h<c[1]):(h>=c[0]||h<c[1]);if(c[2]==='MoSa'&&wd===6)open=false;return open;};
G.shopHoursTxt=id=>{const c=HOURS[HCLS(id)];return `${String(c[0]).padStart(2,'0')}:00–${String(c[1]).padStart(2,'0')}:00 Uhr, ${c[2]==='MoSa'?'Mo–Sa (sonntags Ruhetag)':'täglich'}`;};

// ---- Möbel- & Deko-Katalog: Formen × Materialien
// sh: Form-Schlüssel | w,h Grundfläche | s: blockiert | l: Ebene (f=flach am Boden, w=Wand, n=normal) | o: Außen | p: Grundpreis | c: Gemütlichkeit
const SHP={
 bed1:{n:'Strohlager',ic:'🛏',w:1,h:1,s:1,p:400,c:1,bed:1},bed2:{n:'Einzelbett',ic:'🛏',w:1,h:2,s:1,p:1400,c:3,bed:1},bed3:{n:'Doppelbett',ic:'🛏',w:2,h:2,s:1,p:3600,c:5,bed:1},bedk:{n:'Himmelbett',ic:'👑',w:2,h:2,s:1,p:9500,c:8,bed:1},
 table1:{n:'Runder Tisch',ic:'🪵',w:1,h:1,s:1,p:500,c:1},table2:{n:'Langer Tisch',ic:'🪵',w:2,h:1,s:1,p:1300,c:2},chair:{n:'Stuhl',ic:'🪑',w:1,h:1,s:0,p:300,c:1},stool:{n:'Hocker',ic:'🪑',w:1,h:1,s:0,p:150,c:0},
 bench:{n:'Sitzbank',ic:'🪑',w:2,h:1,s:1,p:700,c:1},sofa:{n:'Sofa',ic:'🛋',w:2,h:1,s:1,p:2600,c:4},shelf:{n:'Wandregal',ic:'📚',w:1,h:1,s:1,l:'w',p:700,c:1},bookcase:{n:'Bücherschrank',ic:'📚',w:2,h:1,s:1,l:'w',p:2400,c:3},
 wardrobe:{n:'Kleiderschrank',ic:'🚪',w:1,h:1,s:1,l:'w',p:1900,c:2},chest:{n:'Truhe',ic:'🧰',w:1,h:1,s:1,p:900,c:1},hearth:{n:'Kamin',ic:'🔥',w:2,h:1,s:1,l:'w',p:3800,c:5},stove:{n:'Kachelofen',ic:'🔥',w:1,h:1,s:1,p:2300,c:3},
 lampf:{n:'Stehlampe',ic:'🕯',w:1,h:1,s:0,p:800,c:1},candle:{n:'Kerzenständer',ic:'🕯',w:1,h:1,s:0,p:250,c:1},rug:{n:'Teppich',ic:'🟥',w:2,h:2,s:0,l:'f',p:1500,c:2},rugs:{n:'Kleiner Teppich',ic:'🟧',w:1,h:1,s:0,l:'f',p:500,c:1},
 plant:{n:'Topfpflanze',ic:'🪴',w:1,h:1,s:0,p:350,c:1},vase:{n:'Blumenvase',ic:'🏺',w:1,h:1,s:0,p:600,c:1},painting:{n:'Gemälde',ic:'🖼',w:1,h:1,s:0,l:'w',p:1600,c:2},tapestry:{n:'Wandteppich',ic:'🧶',w:2,h:1,s:0,l:'w',p:2600,c:3},
 mirror:{n:'Spiegel',ic:'🪞',w:1,h:1,s:0,l:'w',p:1700,c:1},clock:{n:'Standuhr',ic:'🕰',w:1,h:1,s:1,p:2900,c:2},statue:{n:'Statue',ic:'🗿',w:1,h:1,s:1,p:4200,c:2},armor:{n:'Rüstungsständer',ic:'🛡',w:1,h:1,s:1,p:3600,c:2},
 barrel:{n:'Fass',ic:'🛢',w:1,h:1,s:1,p:250,c:0},crate:{n:'Kiste',ic:'📦',w:1,h:1,s:1,p:200,c:0},desk:{n:'Schreibtisch',ic:'✒',w:2,h:1,s:1,p:1900,c:2},piano:{n:'Spinett',ic:'🎹',w:2,h:1,s:1,p:7200,c:5},
 globe:{n:'Globus',ic:'🌍',w:1,h:1,s:1,p:2600,c:2},aquarium:{n:'Aquarium',ic:'🐠',w:2,h:1,s:1,p:5200,c:4},bath:{n:'Badezuber',ic:'🛁',w:2,h:1,s:1,p:3900,c:4},basket:{n:'Katzenkorb',ic:'🧺',w:1,h:1,s:0,p:450,c:1,cat:1},
 trophy:{n:'Jagdtrophäe',ic:'🦌',w:1,h:1,s:0,l:'w',p:2100,c:2},banner:{n:'Wappenbanner',ic:'🚩',w:1,h:1,s:0,l:'w',p:900,c:1},throne:{n:'Thron',ic:'👑',w:1,h:1,s:1,p:12000,c:6},harp:{n:'Harfe',ic:'🎼',w:1,h:1,s:1,p:4800,c:3},
 // Außen
 obench:{n:'Parkbank',ic:'🪑',w:2,h:1,s:1,o:1,p:900},lantern:{n:'Laterne',ic:'🏮',w:1,h:1,s:1,o:1,p:1200},fountain:{n:'Springbrunnen',ic:'⛲',w:2,h:2,s:1,o:1,p:8500},fbed:{n:'Blumenbeet',ic:'🌷',w:2,h:1,s:0,l:'f',o:1,p:700},
 ostatue:{n:'Denkmal',ic:'🗽',w:1,h:1,s:1,o:1,p:5200},hedge:{n:'Hecke',ic:'🌳',w:1,h:1,s:1,o:1,p:400},arch:{n:'Rosenbogen',ic:'🌹',w:1,h:1,s:0,o:1,p:1900},sign:{n:'Wegweiser',ic:'🪧',w:1,h:1,s:1,o:1,p:500},
 birdbath:{n:'Vogeltränke',ic:'🐦',w:1,h:1,s:1,o:1,p:1500},owell:{n:'Zierbrunnen',ic:'🪣',w:1,h:1,s:1,o:1,p:4600},pavilion:{n:'Pavillon',ic:'⛺',w:2,h:2,s:1,o:1,p:9200},flag:{n:'Fahnenmast',ic:'🚩',w:1,h:1,s:1,o:1,p:800},
 planter:{n:'Kübelbäumchen',ic:'🌲',w:1,h:1,s:1,o:1,p:900},scarecrow:{n:'Vogelscheuche',ic:'🎃',w:1,h:1,s:1,o:1,p:600},sundial:{n:'Sonnenuhr',ic:'☀',w:1,h:1,s:1,o:1,p:2600},campfire:{n:'Feuerschale',ic:'🔥',w:1,h:1,s:1,o:1,p:700},
 fence:{n:'Zierzaun',ic:'🚧',w:1,h:1,s:1,o:1,p:150},stonepath:{n:'Pflasterstein',ic:'🪨',w:1,h:1,s:0,l:'f',o:1,p:120},pond:{n:'Zierteich',ic:'💧',w:2,h:2,s:1,o:1,p:3600},cart:{n:'Blumenkarren',ic:'🛒',w:2,h:1,s:1,o:1,p:1700},
 hay:{n:'Heuballen',ic:'🌾',w:1,h:1,s:1,o:1,p:400},workbench:{n:'Werkbank',ic:'🪚',w:1,h:1,s:1,p:0,c:0,hide:1},smelter:{n:'Schmelzofen',ic:'🔥',w:1,h:1,s:1,p:0,c:0,hide:1},obelisk:{n:'Obelisk',ic:'🗼',w:1,h:1,s:1,o:1,p:6200},picnic:{n:'Picknicktisch',ic:'🧺',w:2,h:1,s:1,o:1,p:1400},swing:{n:'Schaukel',ic:'🎠',w:2,h:1,s:1,o:1,p:2400}};
// Materialien: [Name, Hauptfarbe, Akzentfarbe, Preisfaktor]
const MW=[['Kiefer','#a07a4a','#7a4a2a',1],['Eiche','#73502a','#a02828',1.25],['Nussbaum','#4e3420','#2a5a9a',1.5],['Birke','#d8c8a0','#3a7a4a',1.3],['Kirschholz','#8a3a26','#e0b040',1.7],['Weiß lackiert','#ece6da','#6a8ab0',1.8],['Ebenholz','#2a1e18','#c8a040',2.2]];
const MC=[['Rot','#a02828','#e8d0a0',1],['Blau','#2a4a8a','#e0e0e8',1.1],['Grün','#2a6a3a','#e8d8a0',1.1],['Gold','#d8a830','#7a1020',1.8],['Violett','#5a2a7a','#e0c060',1.5],['Beige','#d8c8a0','#8a5a30',1]];
const MS=[['Sandstein','#c8b088','#8a7050',1],['Granit','#8a8a90','#5a5a62',1.2],['Marmor','#ece8e0','#b0a890',1.8],['Bronze','#a8743a','#5a3a1a',2],['Moosstein','#7a8a70','#3a6a2a',1.3]];
const MFL=[['Rosen','#d83a5a','#3a7a3a',1],['Tulpen','#f0c020','#3a8a3a',1],['Lavendel','#8a6ad8','#4a7a4a',1.1],['Sonnenblumen','#f0b020','#4a7a2a',1.2],['Vergissmeinnicht','#5a8ae8','#3a7a3a',1.1]];
const SHMAT={bed1:[['Stroh','#d8c070','#8a6a3a',1],['Heu & Decke','#c8a860','#a03030',1.3]],bed2:MW.slice(0,6),bed3:MW,bedk:MW.slice(1),table1:MW.slice(0,5),table2:MW,chair:MW,stool:MW.slice(0,4),bench:MW.slice(0,5),sofa:MC,
 shelf:MW.slice(0,5),bookcase:MW,wardrobe:MW,chest:MW.slice(0,5),hearth:MS,stove:[['Weiße Kacheln','#ece8e0','#3a6ab0',1],['Grüne Kacheln','#3a7a5a','#e8e0c0',1.2],['Rote Kacheln','#a04030','#e8d8b0',1.2]],lampf:[['Messing','#c8a040','#ffe0a0',1],['Eisen','#4a4a50','#ffd080',1],['Silber','#c8ccd4','#e0f0ff',1.6]],
 candle:[['Eisen','#3a3a40','#ffe0a0',1],['Messing','#c8a040','#ffe0a0',1.4],['Silber','#c8ccd4','#fff0c0',2]],rug:MC,rugs:MC,plant:[['Farn','#3a8a3a','#a06a3a',1],['Palme','#4a9a3a','#c88a5a',1.5],['Kaktus','#5a8a4a','#d07040',1.2],['Zitronenbaum','#4a8a2a','#f0e030',2]],
 vase:MFL,painting:[['Landschaft','#4a8ad0','#c8a040',1],['Porträt','#8a5a3a','#c8a040',1.3],['Seestück','#2a5a8a','#a07a3a',1.2],['Stillleben','#a06a3a','#c8a040',1.1],['Drachenjagd','#a02828','#c8a040',2]],
 tapestry:MC,mirror:[['Holzrahmen','#73502a','#cfe0ec',1],['Goldrahmen','#d8a830','#cfe0ec',2]],clock:MW.slice(1),statue:MS,armor:[['Eisen','#8a8e96','#73502a',1],['Ritter','#c8ccd4','#a02828',1.5],['Gold','#d8a830','#2a2a30',2.5]],barrel:MW.slice(0,3),crate:MW.slice(0,3),desk:MW,
 piano:[['Ebenholz','#2a1e18','#ece6da',1],['Weiß','#ece6da','#2a1e18',1.1],['Nussbaum','#4e3420','#ece6da',1]],globe:[['Messing','#c8a040','#4a8ad0',1],['Holz','#73502a','#4a9a6a',.9]],aquarium:[['Klar','#73502a','#4ab0d0',1],['Korallen','#2a1e18','#e07a5a',1.3]],bath:[['Holz','#8a5a30','#bfe0f0',1],['Kupfer','#b8703a','#bfe0f0',1.4]],
 basket:[['Weide','#b08850','#d8c8a0',1],['Kuschelkissen','#b08850','#d070a0',2]],trophy:[['Hirsch','#73502a','#d8c8a0',1],['Keiler','#4e3420','#ece6da',1.2],['Wolf','#5a5a60','#ece6da',1.4]],banner:MC,throne:[['Eiche','#73502a','#a02828',1],['Gold','#d8a830','#7a1020',1.8]],harp:[['Gold','#d8a830','#ece6da',1],['Holz','#73502a','#ece6da',.8]],
 obench:MW.slice(0,4).concat([['Schmiedeeisen','#2a2a30','#73502a',1.4]]),lantern:[['Eisen','#2a2a30','#ffd080',1],['Messing','#c8a040','#ffe0a0',1.3],['Steinsockel','#8a8a90','#ffd080',1.5]],fountain:MS,fbed:MFL,ostatue:MS,
 hedge:[['Buchs','#3a6a2a','#2a4a1a',1],['Eibe','#2a5a32','#1a3a22',1.1],['Blühend','#3a7a3a','#e870a0',1.4]],arch:MFL.slice(0,3),sign:MW.slice(0,3),birdbath:MS.slice(0,4),owell:MS.slice(0,3),pavilion:[['Weiß','#ece6da','#a02828',1],['Grün','#2a6a3a','#ece6da',1.1],['Blau','#2a4a8a','#ece6da',1.1]],
 flag:MC,planter:[['Buchskugel','#3a7a2a','#a06a3a',1],['Zypresse','#2a5a32','#8a8a90',1.2],['Apfelbäumchen','#4a8a2a','#d03030',1.4]],scarecrow:[['Klassisch','#c8a860','#a02828',1],['Kürbiskopf','#c8a860','#e07a20',1.3]],sundial:MS.slice(1,4),campfire:[['Eisen','#3a3a40','#ff8a30',1],['Stein','#8a8a90','#ff8a30',1.2]],
 fence:[['Weißer Lattenzaun','#ece6da','#c8c0b0',1],['Holzzaun','#73502a','#4e3420',1],['Schmiedeeisen','#2a2a30','#c8a040',2]],stonepath:MS.slice(0,3),pond:[['Seerosen','#3a6aa0','#e870a0',1],['Goldfische','#3a6aa0','#f08020',1.2]],cart:MFL.slice(0,3),hay:[['Stroh','#d8c070','#a08040',1]],
 obelisk:MS.slice(1,4),picnic:MW.slice(0,3),swing:MW.slice(0,3)};
const FDECO={};let DECO_N=0;
const mkDeco=(sh,m,i,ex)=>{const S=SHP[sh],id='d_'+sh+'_'+(ex?'x':'')+i;const price=Math.round(S.p*m[3]*(ex?2.6:1)/50)*50;FDECO[id]={id,sh,c1:m[1],c2:m[2],n:ex?`${S.n} „${m[0]}“`:`${S.n} (${m[0]})`,mat:m[0],price,o:!!S.o,ex:!!ex,ic:S.ic};DECO_N++;};
for(const sh in SHMAT)SHMAT[sh].forEach((m,i)=>mkDeco(sh,m,i,0));
// Exklusive Schaufenster-Stücke (nur einzeln im Schaufenster, täglich wechselnd)
const MEX=[['Drachenglut','#7a1010','#ffb030'],['Mondsilber','#b8c8e0','#5a7ab0'],['Feenholz','#c8e0b0','#e890c0'],['Obsidian','#1a1420','#9a5ad8'],['Elfenbein','#f4ecd8','#c8a040'],['Smaragd','#1a7a4a','#e8d890'],['Bernstein','#d88a20','#5a3010'],['Kristall','#bfeaf4','#ffffff'],['Sturmfeder','#3a4a6a','#e0e8f0']];
const EXSH=['bedk','sofa','throne','clock','statue','hearth','harp','lampf','fountain','ostatue','pavilion','lantern'];
{let k=0;for(let i=0;i<MEX.length;i++)for(let j=0;j<8;j++){const sh=EXSH[(i*5+j)%EXSH.length];mkDeco(sh,[MEX[i][0],MEX[i][1],MEX[i][2],1],k++,1);}}
// Werkbank: nicht im Möbelkatalog, wird selbst gebaut (siehe Handwerk)
FDECO.d_werkbank={id:'d_werkbank',sh:'workbench',c1:'#8a6438',c2:'#8a8e96',n:'Werkbank',mat:'Holz',price:0,o:false,ex:false,ic:'🪚'};
FDECO.d_schmelzofen={id:'d_schmelzofen',sh:'smelter',c1:'#8c8478',c2:'#a86a48',n:'Schmelzofen',mat:'Stein',price:0,o:false,ex:false,ic:'🔥'};
G.FDECO=FDECO;G.SHP=SHP;
for(const id in FDECO){const d=FDECO[id],S=SHP[d.sh];STACK[id]={name:d.n,type:'furn',deco:1,desc:`${S.o?'Außen-Deko fürs Dorf':'Möbelstück fürs Haus'} · ${S.w}×${S.h} Felder${S.s?'':' · begehbar'}${S.l==='w'?' · an die Wand':''}${S.c?` · Gemütlichkeit +${S.c}`:''}`,sell:Math.round(d.price*.3)};}
const decoFoot=(id,x,y)=>{const S=SHP[FDECO[id].sh],o=[];for(let j=0;j<S.h;j++)for(let i=0;i<S.w;i++)o.push([x+i,y+j]);return o;};
G.decoFoot=decoFoot;G.decoInfo=id=>{const d=FDECO[id];return d?Object.assign({},SHP[d.sh],d):null;};
// Alte Möbel (Stufen-System) auf neue Einzelstücke abbilden
const OLDF={bed:[null,'d_bed1_0','d_bed2_0','d_bed2_1','d_bed3_1','d_bedk_1'],table:[null,'d_table1_0','d_table2_0','d_table2_1','d_table2_4'],hearth:[null,'d_hearth_0','d_hearth_1','d_hearth_2'],shelf:[null,'d_shelf_0','d_bookcase_1','d_trophy_0'],rug:[null,'d_rugs_5','d_rug_0','d_rug_3'],lamp:[null,'d_candle_0','d_lampf_0','d_lampf_2'],deco:[null,'d_plant_0','d_painting_0','d_tapestry_0','d_armor_1'],basket:[null,'d_basket_0','d_basket_1']};
for(const k in OLDF)OLDF[k].forEach((id,t)=>{if(id&&!STACK['f_'+k+t])STACK['f_'+k+t]={name:FDECO[id].n,type:'furn',desc:'Altes Möbelstück – wird ins Möbellager übernommen.',sell:1};});
const oldFid=id=>{const m=/^f_([a-z]+)(\d)$/.exec(id);return m&&OLDF[m[1]]?OLDF[m[1]][+m[2]]:null;};

// ---- Haus: großer Grundriss, Ausbaustufen schalten Räume frei
const HZ=[[8,7,15,12,0,'Stube'],[8,0,15,5,1,'Schlafzimmer'],[0,0,6,12,2,'Westflügel'],[17,0,23,12,3,'Ostflügel'],[6,18,17,25,4,'Keller']];
const HUPG=[null,{n:'Schlafzimmer-Anbau',p:8000,d:'Ein zweiter Raum im Norden – Platz für Betten, Schränke und mehr.'},{n:'Westflügel',p:15000,d:'Ein großer Raum im Westen, zum Beispiel für eine Bibliothek oder ein Bad.'},{n:'Ostflügel',p:15000,d:'Ein großer Raum im Osten, zum Beispiel als Festsaal oder Trophäenzimmer.'},{n:'Gewölbekeller',p:40000,d:'Eine Treppe in der Stube führt hinab in ein eigenes Untergeschoss aus Stein. Auch hier kannst du Möbel aufstellen.'}];
G.HUPG=HUPG;G.HZ=HZ;
const HSTU=[[15,7],[15,8]],HSTD=[[15,24],[15,25]],HLAND=[[15,9],[15,23]]; // Treppe in der Stube, Treppe im Keller, Plätze davor
const HDOORS={1:[[11,6],[12,6]],2:[[7,9],[7,10]],3:[[16,9],[16,10]]};
// Nur gebaute Räume bekommen Boden und Wände, alles andere bleibt leer
function homeLayout(){const lv=(P.home&&P.home.lvl)||0,L=(x,y,t)=>F(HR,x,y,t),A=(x,y)=>tileAt(HR.x0+x,HR.y0+y);
 for(let y=-1;y<=HR.h;y++)for(let x=-1;x<=HR.w;x++)if(A(x,y)!==T.DOOR)L(x,y,T.VOID);
 for(const z of HZ){if(z[4]>lv)continue;const t=z[4]===4?T.STONEF:T.WOOD;for(let y=z[1];y<=z[3];y++)for(let x=z[0];x<=z[2];x++)L(x,y,t);}
 for(const z of HZ){if(z[4]>lv)continue;const t=z[4]===4?T.SWALL:T.IWALL;for(let y=z[1]-1;y<=z[3]+1;y++)for(let x=z[0]-1;x<=z[2]+1;x++)if(A(x,y)===T.VOID)L(x,y,t);}
 for(const k in HDOORS)if(k<=lv)for(const [x,y] of HDOORS[k])L(x,y,T.WOOD);
 if(lv>=4)for(const [x,y] of HSTU.concat(HSTD))L(x,y,T.STAIR);
 if(G._homeLv!==lv){G._homeLv=lv;if(G.R2D&&G.R2D.flush)G.R2D.flush();}}
// Etage, in der der Spieler steht, und die Kartenreihen, die davon gezeichnet werden
G.homeFloor=()=>G.room===HR&&P.y>=(HR.y0+15)*TILE?1:0;
G.homeBand=()=>G.homeFloor()?[17,26]:[-1,13];
G.homeStairs=()=>{const dn=!G.homeFloor(),[x,y]=HLAND[dn?1:0];P.x=(HR.x0+x+.5)*TILE;P.y=(HR.y0+y+.5)*TILE;P.prevX=null;P.fx=0;P.fy=dn?-1:1;P.dodgeT=0;G.enterT=.7;sfx('creak');};
G.homeLayout=homeLayout;
// Feste Kollision für platzierte Stücke (Haus, Schaufenster, Dorf) – billige Lookup-Tabelle
const markItems=(list,ox,oy,on)=>{for(const it of list){const S=SHP[(FDECO[it.i]||{}).sh];if(!S||!S.s)continue;for(const [x,y] of decoFoot(it.i,ox+it.x,oy+it.y))VDS[y*W+x]=on?1:0;}};
function homeItems(){const h=P.home||(P.home={});if(!h.items)h.items=[];return h.items;}
G.homeItems=homeItems;
applyHome=function(){if(!P.home)P.home={};homeLayout();for(let y=HR.y0;y<HR.y0+HR.h;y++)for(let x=HR.x0;x<HR.x0+HR.w;x++)VDS[y*W+x]=0;markItems(homeItems(),HR.x0,HR.y0,1);G.homeV=(G.homeV||0)+1;};
G.applyHome=applyHome;
// Alte Spielstände: Stufen-Möbel → Einzelstücke, Lager-IDs umschreiben
function migrateHome(){const h=P.home||(P.home={});if(!h.v){h.v=2;if((h.lvl||0)>=2)h.lvl=3;} // früher waren beide Flügel eine Stufe
 if(h.items)return;h.items=[];h.lvl=h.lvl||0;
 for(const k in OLDF){const t=h[k]||0;if(!t)continue;const id=OLDF[k][t];const pos=h.pos&&h.pos[k];let x,y;if(pos){x=pos[0]+8;y=pos[1]+7;}else{const d={bed:[8,7],table:[12,9],hearth:[14,7],shelf:[11,7],rug:[12,10],lamp:[10,7],deco:[13,7],basket:[14,12]}[k];x=d[0];y=d[1];}h.items.push({i:id,x,y});delete h[k];}
 delete h.pos;if(!h.items.some(it=>SHP[FDECO[it.i].sh].bed))h.items.push({i:'d_bed1_0',x:8,y:7});
 const f=P.furn||{},nf={};for(const id in f){const nid=FDECO[id]?id:oldFid(id);if(nid&&f[id]>0)nf[nid]=(nf[nid]||0)+f[id];}P.furn=nf;
 for(let i=0;i<P.inv.length;i++){const s=P.inv[i];if(s&&s.stack&&/^f_/.test(s.id)){const nid=oldFid(s.id);if(nid)P.furn[nid]=(P.furn[nid]||0)+s.count;P.inv[i]=null;}}
 // ungültige Plätze (z. B. nach dem Umbau) ins Lager
 homeLayout();h.items=h.items.filter(it=>{if(!itemFits(it.i,it.x,it.y,it,'home')){P.furn[it.i]=(P.furn[it.i]||0)+1;return false;}return true;});}
G.migrateHome=migrateHome;
const floorOK=t=>t===T.WOOD||t===T.STONEF||t===T.CARPET||t===T.STRAW;
const wallT=t=>t===T.IWALL||t===T.SWALL;
// Darf ein Stück hier stehen? mode 'home' (relativ zum Haus) oder 'town' (Weltkoordinaten)
function itemFits(id,x,y,skip,mode){const d=FDECO[id];if(!d)return false;const S=SHP[d.sh],lay=S.l||'n';const fp=decoFoot(id,x,y);
 if(mode==='home'){if(S.o)return false;const dx=HR.door.tx-HR.x0,dy=12;for(const [a,b] of fp){if(a<0||b<0||a>=HR.w||b>=HR.h)return false;if(!floorOK(tileAt(HR.x0+a,HR.y0+b)))return false;if(lay!=='f'&&lay!=='w'&&a===dx&&b>=dy-1&&b<=dy)return false;if(S.s&&P.home.lvl>=4&&HLAND.some(([c,e])=>c===a&&e===b))return false;if(lay==='w'&&!wallT(tileAt(HR.x0+a,HR.y0+b-1)))return false;}
  const px=Math.floor(P.x/TILE)-HR.x0,py=Math.floor(P.y/TILE)-HR.y0;if(G.room===HR&&S.s&&fp.some(([a,b])=>a===px&&b===py))return false;
  for(const it of homeItems()){if(it===skip)continue;const S2=SHP[FDECO[it.i].sh],l2=S2.l||'n';if(l2!==lay)continue;if(decoFoot(it.i,it.x,it.y).some(([a,b])=>fp.some(([c,e])=>a===c&&b===e)))return false;}return true;}
 // Dorf
 if(!S.o)return false;const tw=G.townIdAt(x,y);if(!tw)return false;
 for(const [a,b] of fp){if(G.townIdAt(a,b)!==tw)return false;if(G.RUNES&&G.RUNES.some(r=>r.x===a&&r.y===b))return false;const t=tileAt(a,b);if(SOLIDS[t]||t===T.WATER||t===T.FIELD||t===T.CROP||t===T.WELL||t===T.WAYSTONE)return false;if(S.s&&(t===T.COBBLE||t===T.PATH||t===T.BRIDGE))return false;
  if(S.s)for(const bb of BUILD)if(!bb.wild&&a>=bb.door.tx-1&&a<=bb.door.tx+1&&b>=bb.y+bb.h&&b<=bb.y+bb.h+1)return false;}
 if(fp.some(([a,b])=>((P.vdeco&&P.vdeco.werk)||[]).some(q=>q.x===a&&q.y===b)))return false;
 for(const it of townItems(tw)){if(it===skip)continue;const S2=SHP[FDECO[it.i].sh],l2=S2.l||'n';if(l2!==lay&&!(S.s&&S2.s))continue;if(decoFoot(it.i,it.x,it.y).some(([a,b])=>fp.some(([c,e])=>a===c&&b===e)))return false;}
 if(S.s){const px=Math.floor(P.x/TILE),py=Math.floor(P.y/TILE);if(fp.some(([a,b])=>a===px&&b===py))return false;}return true;}
G.itemFits=itemFits;
// Gemütlichkeit (Schlaf-Bonus) aus allen aufgestellten Stücken
comfort=()=>{let c=0;for(const it of homeItems()){const d=FDECO[it.i];if(d)c+=(SHP[d.sh].c||0)*(d.ex?2:1);}return Math.min(60,c);};G.comfort=comfort;
// ===== Briefkasten & Post (v29) =====
const MAILH=['h1','h2','h3','h4','h5','h6','h7','h8','h9','h10','h11','h12','farm'];let MBX=null;
// v38: Runensteine – in jedem Dorf und bei Fiete; halten den Aschenfluch fern
const RUNES=[];{const used=new Set();const ok=(x,y,strict)=>{const t=tileAt(x,y);if(!walkTile(x,y)||t===T.DOOR||t===T.WELL||t===T.WAYSTONE||t===T.BRIDGE&&!(SEE&&SEE.art(x-SX,y-SY)===2)||t===T.WATER)return false;if(strict&&(t===T.PATH||t===T.COBBLE))return false;for(const [dx,dy] of [[0,1],[0,-1],[1,0],[-1,0],[1,1],[-1,-1],[1,-1],[-1,1]]){const q=tileAt(x+dx,y+dy);if(q===T.DOOR||q===T.WELL||q===T.WAYSTONE)return false;if(dx===0||dy===0){if(!walkTile(x+dx,y+dy)&&!(dx===0&&dy===-1))return false;}}for(const b of BUILD)if(b.door&&Math.abs(x-b.door.tx)<=1&&y>=b.y+b.h&&y<=b.y+b.h+2)return false;return true;};
 const add=(cx,cy,nm,r)=>{for(const strict of [true,false])for(let k=0;k<90;k++){const a=k*2.399,d=k?1+k*.09:0;const x=Math.round(cx+Math.cos(a)*d),y=Math.round(cy+Math.sin(a)*d);if(used.has(x+','+y)||!ok(x,y,strict))continue;used.add(x+','+y);RUNES.push({x,y,n:nm,r:r||0});return;}};
 if(SEEH)MRUNE.forEach(([x,y],i)=>add(VCX+x,VCY+y,CAPN,i<3?36:30));else add(VCX+4,VCY+3,CAPN);for(const t of TOWNS)if(t.see)add(SX+MRUNE[0][0],SY+MRUNE[0][1],t.name);else add(t.x+2,t.y+2,t.name);if(SEEO)for(const [x,y] of MRUNE.slice(1))add(SX+x,SY+y,'Schwarzwall');const A=BUILD.find(b=>b.id==='angler');if(A)add(A.door.tx+3,A.door.ty+3,'Fietes Weiher',7);}
G.RUNES=RUNES;G.GATEP=TORE.map(([x,y],i)=>({x:VCX+x,y:VCY+y,a:[Math.PI,0,Math.PI/2][i]}));TOWNS.forEach(t=>(t.gates||[]).forEach(g=>G.GATEP.push({x:Math.round(t.x+Math.cos(g)*t.r),y:Math.round(t.y+Math.sin(g)*t.r),a:g})));if(SEEO)[[-116,1,Math.PI],[122,40,0],[0,44,Math.PI/2]].forEach(([x,y,a])=>G.GATEP.push({x:SX+x,y:SY+y,a}));G.markRunes=()=>{for(const r of RUNES)VDS[r.y*W+r.x]=1;};G.markRunes();
G.runeSafe=(px,py)=>{for(const r of RUNES)if(r.r&&Math.hypot(px/TILE-r.x-.5,py/TILE-r.y-.5)<r.r)return r;return null;};
G.mailboxes=()=>{if(MBX)return MBX;MBX=[];for(const id of MAILH){const b=BUILD.find(q=>q.id===id);if(!b||!b.door)continue;const x=b.door.tx+1.55,y=b.door.ty+1.18;MBX.push({id,x,y,own:b===HOMEB});}return MBX;};
const PST=()=>{const p=P.post||(P.post={l:[],q:[],sent:{},ti:{},n:0});if(p.nn==null){const d=dayNo();p.nn=d+1+Math.floor(Math.random()*2);p.nh=d+7+Math.floor(Math.random()*8);p.nv=d+21;}return p;};
const hourNow=()=>(6+((P.dayT||0)%DAYLEN)/DAYLEN*24)%24;
const dateStr=d=>`${WDAY[((d%7)+7)%7]}, Tag ${d+1}`;
const mrnd=a=>a[Math.floor(Math.random()*a.length)];
function postLetter(o){const p=PST();p.n++;const L={id:p.n,f:o.f,s:o.s,t:o.t,d:dayNo(),r:0,k:o.k||'npc',g:o.g||null,st:o.st||0};p.l.unshift(L);if(p.l.length>60){const i=p.l.map(x=>x.r).lastIndexOf(1);p.l.splice(i>=0?i:p.l.length-1,1);}
 if(!o.quiet&&(!G.room||G.room!==HR)){G.toast('✉ Neuer Brief in deinem Briefkasten: „'+o.s+'“','#ffe9a0');}sfx('pickup');return L;}
G.mailList=()=>PST().l;G.mailUnread=()=>PST().l.filter(l=>!l.r).length;
G.mailRead=id=>{const L=PST().l.find(l=>l.id===id);if(L)L.r=1;};
G.mailDel=id=>{const p=PST();p.l=p.l.filter(l=>l.id!==id);};
G.mailDelRead=()=>{const p=PST();p.l=p.l.filter(l=>!l.r||(l.g&&!l.gc));};
G.mailGiftName=L=>{const g=L.g;if(!g)return'';if(g.gold)return g.gold.toLocaleString('de-DE')+' Gold';if(g.st){const s=STACK[g.st[0]];return(s?s.name:g.st[0])+' ×'+g.st[1];}return'';};
G.mailClaim=id=>{const L=PST().l.find(l=>l.id===id);if(!L||!L.g||L.gc)return false;L.gc=1;if(L.g.gold){P.gold+=L.g.gold;sfx('coin');G.toast('+'+L.g.gold+' Gold','#ffd54a');}else if(L.g.st&&STACK[L.g.st[0]])give(mkStack(L.g.st[0],L.g.st[1]));return true;};
// --- Dankesbriefe nach Quests ---
const THX=[
 (n,q)=>`Ich wollte mich noch einmal in aller Ruhe bedanken. Seit „${q}“ erledigt ist, schlafe ich wieder durch. Wenn du mal etwas brauchst – meine Tür steht dir offen.`,
 (n,q)=>`Zwei Tage ist es her, und ich erzähle immer noch jedem, der zuhört, wie du „${q}“ gemeistert hast. Manche glauben mir schon nicht mehr, so oft habe ich es erzählt.`,
 (n,q)=>`Ich bin nicht gut mit Worten, deshalb schreibe ich sie lieber auf: Danke. Für „${q}“ und dafür, dass du nicht gefragt hast, warum ich es nicht selbst getan habe.`,
 (n,q)=>`Gestern Abend habe ich auf dich angestoßen. Und vorgestern auch. Ich glaube, ich stoße heute noch einmal an. „${q}“ war wirklich eine große Hilfe.`,
 (n,q)=>`Nur ein kurzer Gruß: Alles ist wieder in Ordnung, seit du „${q}“ erledigt hast. Ich habe dir eine Kleinigkeit beigelegt. Sag nicht nein, sonst bin ich gekränkt.`,
 (n,q)=>`Meine Nachbarn fragen, wer dieser Held ist, der in Eichenhain ein und aus geht. Ich sage dann: Der hat „${q}“ für mich erledigt – mehr müsst ihr nicht wissen.`,
 (n,q)=>`Ich habe lange überlegt, wie ich dir danken kann. Ein Denkmal war zu teuer, ein Lied kann ich nicht singen. Also bleibt es bei diesem Brief – und einem ehrlichen Danke für „${q}“.`,
 (n,q)=>`Weißt du, was das Schönste ist? Nicht nur, dass „${q}“ erledigt ist, sondern dass ich mir keine Sorgen mehr machen muss. Das ist mehr wert als jeder Sack Gold.`,
 (n,q)=>`Ich habe heute Morgen an dich gedacht, als die Sonne über die Dächer kam. Ohne deine Hilfe bei „${q}“ wäre dieser Morgen nicht halb so friedlich gewesen.`,
 (n,q)=>`Falls du je an dir zweifelst: Denk an „${q}“. Du hast etwas bewegt, und ich werde es nicht vergessen.`,
 (n,q)=>`Man sagt, Dankbarkeit wird mit der Zeit kleiner. Bei mir nicht. Zwei Tage nach „${q}“ bin ich dir noch genauso dankbar wie am ersten Tag – eher mehr.`,
 (n,q)=>`Ich schreibe selten Briefe, also fühl dich geehrt. „${q}“ – gut gemacht. Wirklich gut gemacht.`,
 (n,q)=>`Mein Großvater sagte immer: Wer hilft, ohne zu zögern, ist ein Freund fürs Leben. Nach „${q}“ weiß ich, was er meinte.`,
 (n,q)=>`Ich hatte schon fast aufgegeben, bis du kamst. Danke für „${q}“. Beim nächsten Mal, wenn du vorbeischaust, geht etwas aufs Haus.`,
 (n,q)=>`Kurz und ehrlich: „${q}“ hat mir mehr geholfen, als du ahnst. Pass auf dich auf da draußen.`,
 (n,q)=>`Das ganze Dorf redet noch davon. Und ich rede am lautesten. Danke für „${q}“!`];
const THXG={bernd:['bread',4],mara:['potion',2],linde:['s_erdbeere',4],jorg:['carrot',5],hilda:['arrow',20],gunnar:['arrow',15],hedwig:['d_eintopf',2],holger:['d_stool_0',1],flora:['d_plant_0',1],matthes:['carrot',6],wenda:['potion2',1],wirt:['beer',3],lukas:['met',2],anselm:['potion',1],greta:null,isolde:null,edwin:null};
G.mailQuest=t=>{const n=G._talkN;if(!n||n.dead||!n.name)return;const p=PST();p.q.push({d:dayNo()+2,f:n.id,qt:t});};
function sendThanks(e){const n=npcById(e.f);if(!n||n.dead)return;const p=PST();const used=p.ti.thx||(p.ti.thx=[]);let pool=THX.map((_,i)=>i).filter(i=>!used.includes(i));if(!pool.length){used.length=0;pool=THX.map((_,i)=>i);}const i=mrnd(pool);used.push(i);
 const gg=THXG[e.f];const g=gg===undefined?{gold:20+Math.floor(Math.random()*4)*10}:gg?{st:gg}:{gold:60};postLetter({f:n.name,s:'Danke für „'+e.qt+'“',t:THX[i](n,e.qt),g});}
// --- Dorfneuigkeiten (jede nur einmal) ---
const NEWS=[
['nb1','bernd','Rauch über der Backstube','Ich muss mich einmal beschweren, und du bist der Einzige, der neutral ist: Hildas Esse qualmt so sehr, dass mein Roggenbrot nach Eisen schmeckt! Gestern hat ein Kunde gefragt, ob ich jetzt Hufeisen backe. Sprich du mal mit ihr – auf mich hört sie nicht.'],
['nb2','hilda','Wegen Bernd','Bernd hat dir bestimmt geschrieben. Er übertreibt. Aber gut – ich habe die Esse um zwei Meter erhöht. Jetzt zieht der Rauch über die Felder. Wenn sein Brot immer noch nach Eisen schmeckt, liegt es an seinem Ofen, nicht an meinem.','nb1'],
['nb3','bernd','Frieden in der Gasse','Hilda hat ihre Esse erhöht! Zur Feier habe ich ein neues Brot erfunden: das „Schmiedebrot“, mit einer Kruste so hart wie ein Amboss. Hilda hat es probiert und gelacht. Ich lege dir eins bei – Zähne gut festhalten.','nb2',['bread',3]],
['mc1','mia','Krümel ist weg!','Hast du meine Katze Krümel gesehen? Sie ist grau mit einem weißen Fleck am Ohr und seit gestern verschwunden. Mama sagt, Katzen kommen immer wieder. Aber was, wenn nicht? Bitte halt die Augen offen!'],
['mc2','mia','KRÜMEL IST WIEDER DA','Sie lag die ganze Zeit in Oma Hedwigs Wollkorb und hat drei Knäuel aufgeribbelt! Oma Hedwig sagt, sie strickt jetzt einen Pullover in Katzenform. Danke, dass du mitgesucht hast (auch wenn du sie nicht gefunden hast).','mc1'],
['hb1','holger','Ein Wort unter Handwerkern','Baldur erzählt herum, mein Dach über der Mühle sei „windschief“. Windschief! Das Dach steht seit elf Wintern. Seins am Brunnenhaus hat schon nach dem dritten Sturm geleckt. Ich sage nur: Holz arbeitet, Stein schweigt – und Baldur redet zu viel.'],
['hb2','baldur','Zum Thema Dächer','Holger ist beleidigt. Das tut mir leid, aber ein Baumeister muss ehrlich sein. Trotzdem – ich habe ihm angeboten, gemeinsam die neue Brücke am Bach zu bauen. Stein von mir, Holz von ihm. Mal sehen, ob wir uns dabei nicht gegenseitig in den Bach schubsen.','hb1'],
['hb3','holger','Die Brücke steht','Baldur und ich haben die Brücke fertig. Keiner ist in den Bach gefallen, nur sein Hut. Ich gebe zu: Seine Steinpfeiler sind ordentlich. Sag ihm das bloß nicht. Ich lege dir einen Hocker bei, den ich in den Pausen geschnitzt habe.','hb2',['d_stool_1',1]],
['lf1','linde','Der große Blumenstreit','Flora meint, ihre Beete seien die schönsten im Dorf. Dabei hat sie nur teure Samen aus der Stadt! Ich ziehe meine Blumen selbst, aus eigenem Saatgut, mit Geduld und Liebe. Wir haben einen Wettstreit vereinbart. Heilerin Mara soll entscheiden.'],
['lf2','flora','Zum Wettstreit','Linde hat dir sicher erzählt, dass ich „nur gekaufte Samen“ habe. Gärtnern ist eine Kunst, liebe Seele, keine Frage des Geldbeutels. Aber gut, sie hat ein Händchen für Kornblumen, das muss man ihr lassen. Mara urteilt am Sonntag.','lf1'],
['lf3','mara','Das Urteil','Ich sollte den Blumenwettstreit entscheiden. Ich habe beide Beete gleich lang betrachtet, an beiden gerochen und mich dann ehrlich nicht entscheiden können. Beide haben gewonnen. Beide waren unzufrieden. Und beide haben mir danach Blumen geschenkt. Mein Haus riecht jetzt wie eine Wiese.','lf2'],
['lu1','lukas','Ein neues Lied','Ich schreibe gerade an einer Ballade über dich! Bisher reimt sich „Held“ auf „Feld“, „Geld“ und „Zelt“. Hast du vielleicht ein Abenteuer mit einem Zelt erlebt? Das würde mir sehr helfen.'],
['lu2','lukas','Die Ballade ist fertig','Sie heißt „Der Wanderer von Eichenhain“ und hat dreiundzwanzig Strophen. Ab jetzt singe ich sie jeden Samstagabend ab 19 Uhr in der Taverne – wer zuhört, bekommt einen Becher Met aufs Haus. Das Zelt habe ich erfunden. Ich hoffe, das stört dich nicht. Die Leute lieben das Zelt.','lu1',['met',2],null,'ballad'],
['ot1','otto','Wachbericht','Lichter im Norden, zwei Nächte hintereinander. Ich habe die Laterne genommen und bin nachsehen gegangen. Glühwürmchen. Hunderte. Ich melde es trotzdem, Vorschrift ist Vorschrift. Sonst ist alles ruhig. Zu ruhig, wenn du mich fragst.'],
['ot2','otto','Armdrücken','Burgwache Konrad hat behauptet, die Burgwache sei stärker als die Dorfwache. Also haben wir Armdrücken gemacht, vor der Taverne. Er hat gewonnen. Dann hat Mia gegen ihn gewonnen. Ich glaube, er hat sie gewinnen lassen. Ich hoffe es zumindest.','ot1'],
['ot3','konrad','Gerüchte aus dem Dorf','Falls Otto dir vom Armdrücken erzählt hat: Ja, ich habe gegen ein Kind verloren. Nein, ich habe sie nicht gewinnen lassen. Dieses Mädchen hat einen Griff wie ein Schraubstock. Ich trainiere jetzt jeden Morgen.','ot2'],
['gr1','greta','Marktbericht','Weizen ist gerade teuer, weil die Händler aus dem Süden ausbleiben. Wer Felder hat, sollte jetzt verkaufen: Die nächsten 4 Tage zahlt Bäcker Bernd 40 % mehr für Weizen. Tränke dagegen gibt es billig – Wenda hat zu viele gemischt. Bei ihr und bei mir kosten Heil- und Manatränke 3 Tage lang 25 % weniger.',null,null,null,'gr1'],
['gr2','greta','Ein Händler mit Schnurrbart','Ein fremder Händler war hier und wollte mir „echte Drachenschuppen“ verkaufen. Es waren bemalte Fischschuppen. Ich habe ihn vom Markt geworfen. Falls er dir begegnet: Er heißt angeblich Barnabas und trägt einen Hut mit Feder. Kauf ihm nichts ab.','gr1'],
['jo1','jorg','Ernte und Wetter','Die Kartoffeln sind dieses Jahr dick wie Fäuste. Der Regen kam genau richtig. Und meine neue Kuh hat zum ersten Mal Milch gegeben. Ich habe sie Berta genannt. Schöner Name, oder?'],
['jo2','berta','Eine Kuh namens Berta','Bauer Jorg hat seine Kuh nach mir benannt. NACH MIR. Das ganze Dorf lacht. Wenn jemand ruft „Berta, komm her!“, weiß ich nicht mehr, ob ich gemeint bin oder das Rindvieh. Ich habe ihm gesagt, was ich davon halte.','jo1'],
['jo3','jorg','Die Sache mit der Kuh','Witwe Berta war sehr böse. Ich habe die Kuh umbenannt in „Frau Huber“. Jetzt ist Berta zufrieden. Leider gibt es im Nachbardorf eine Frau Huber. Ich hoffe, die liest keine Briefe.','jo2',['carrot',4]],
['an1','anselm','Die Glocke läutet wieder','Nach drei Monaten Stille hat die Kapellenglocke wieder ihren Klang. Schmiedin Hilda hat den Riss geschweißt, Baumeister Baldur den Glockenstuhl verstärkt. Wenn du sonntags das Läuten hörst, denk daran: Das ganze Dorf hat daran mitgewirkt.'],
['an2','anselm','Chorprobe','Wir suchen Stimmen für den Chor! Bisher singen nur Oma Hedwig, Mia und ich. Oma Hedwig singt sehr laut, Mia sehr hoch und ich sehr falsch. Jede weitere Stimme kann es nur besser machen. Mittwochs nach Sonnenuntergang in der Kapelle – wer zuhört, geht gestärkt nach Hause.','an1',null,null,'choir'],
['is1','isolde','Neuigkeiten der Gilde','Die Gilde hat neue Aufträge am Brett ausgehängt. Ein paar davon sind gefährlich, ein paar nur langweilig, und einer ist beides. Komm vorbei, wenn du Zeit hast. Die Gilde zahlt pünktlich – meistens.'],
['ed1','edwin','Eine alte Karte','Beim Aufräumen habe ich eine Karte gefunden, die älter ist als das Dorf selbst. Darauf ist Eichenhain nur ein kleiner Kreis mit der Notiz „Eichen, viele“. Unsere Vorfahren waren nicht sehr ausführlich. Falls du alte Karten findest, bring sie mir!'],
['ma1','matthes','Ein Fohlen!','Heute Nacht wurde im Stall ein Fohlen geboren. Rotbraun mit weißer Blesse. Mia durfte es taufen, sie hat es „Funke“ genannt. Funke stolpert noch über die eigenen Beine, aber in einem Jahr wird sie das schnellste Pferd im Fürstentum sein.'],
['ma2','matthes','Funke wächst','Funke ist heute zum ersten Mal über die Koppel galoppiert und direkt in den Heuhaufen gerannt. Sie hat sich nicht wehgetan, aber jetzt ist sie in Heu verliebt. Ich lege dir ein paar Karotten bei, falls dein eigenes Pferd neidisch wird.','ma1',['carrot',5]],
['fo1','fortunato','Einladung zum Glücksabend','Verehrter Gast! Ab sofort veranstaltet das Casino jeden Freitagabend ab 18 Uhr einen Glücksabend mit Musik und Wein. An diesen Abenden legt das Haus auf jeden Gewinn 20 % obendrauf. Ich verspreche nichts, aber das Glück ist ein launischer Freund – und Freitage mag es besonders.',null,null,null,'casino'],
['kb1','kasimir','Unter uns Kartenspielern','Bella behauptet, sie sei die schnellste Kartengeberin des Fürstentums. Ich habe gestern 52 Karten in neun Herzschlägen gemischt. Sie in elf. Ich wollte nur, dass es irgendwo schriftlich festgehalten ist. Danke.'],
['kb2','bella','Richtigstellung','Kasimir hat dir geschrieben, ich weiß es. Er hat die Herzschläge selbst gezählt – und sein Herz schlägt, wenn er aufgeregt ist, doppelt so schnell. Wir haben vereinbart, dass Fortunato das nächste Mal zählt. Fortunato kann nur bis zehn.','kb1'],
['we1','wenda','Kleiner Unfall','Falls du gestern einen Knall gehört hast: Das war ich. Ein neuer Trank, Grundlage Feuerwurz, sehr vielversprechend. Mir geht es gut. Meine Augenbrauen sind leider weg. Mara sagt, sie wachsen nach.'],
['we2','wenda','Augenbrauen-Bericht','Sie wachsen nach! Die linke etwas schneller als die rechte, weshalb ich momentan dauerhaft skeptisch aussehe. Der Trank funktioniert übrigens jetzt. Ich lege dir einen bei. Bitte nicht in der Nähe von Kerzen öffnen.','we1',['potion2',1]],
['ko1','konrad','Nachricht aus der Burg','Fürst Aldric hat Geburtstag. Er möchte kein Fest, sagt er. Wir planen trotzdem eins. Falls er dich fragt: Du weißt von nichts. Falls du einen guten Wein auftreiben kannst, wäre das allerdings sehr hilfreich.'],
['ko2','konrad','Das Fest','Der Fürst hat sich gefreut, auch wenn er es nicht zugeben wollte. Er hat sogar getanzt – mit Oma Hedwig. Ich habe es mit eigenen Augen gesehen und werde es nie wieder vergessen.','ko1'],
['gu1','gunnar','Ein Wort von Drachenjäger zu Abenteurer','Man erzählt sich Geschichten über dich. Gute Geschichten. Aber denk daran: Jede Geschichte über einen Helden endet irgendwann mit einem Drachen. Ich hoffe, du bist bereit, wenn deiner kommt. Ich war es damals nicht.'],
['he1','hedwig','Mein Eintopf-Rezept','Liebes Kind, du siehst immer so hungrig aus. Hier ist mein Rezept: Kartoffeln, Lauch, eine Rübe, viel Geduld und ein Löffel Liebe. Das Letzte bekommt man leider nicht auf dem Markt. Ich habe dir zwei Portionen beigelegt.',null,['d_eintopf',2]],
['he2','hedwig','Ein Pullover für eine Katze','Mias Katze Krümel trägt jetzt den Pullover, den ich ihr gestrickt habe. Sie hasst ihn. Sie trägt ihn trotzdem, weil sie weiß, dass ich ihn mit Liebe gestrickt habe. Katzen sind klüger, als man denkt.','mc2'],
['mr1','mara','Gesund durch den Winter','Die Nächte werden kälter. Bitte vergiss nicht, dich warm anzuziehen, wenn du durch die Wildnis ziehst. Und wenn du dich verletzt: Komm lieber einmal zu früh als einmal zu spät zu mir. Ich lege dir zwei Tränke bei, für den Notfall.',null,['potion',2]],
['fl1','flora','Neue Schätze für Dorf und Garten','Ich habe neue Stücke bekommen: Rosenbögen, Vogeltränken und eine Sonnenuhr, die angeblich auch bei Regen die Zeit anzeigt. Das stimmt nicht, aber sie ist sehr hübsch. Komm vorbei, wenn du das Dorf verschönern möchtest!'],
['ba1','baldur','Pläne für einen neuen Brunnen','Ich zeichne gerade einen Brunnen für den Dorfplatz. Mit drei Becken, Löwenköpfen und einem Wasserspiel. Der Fürst sagt, das sei zu teuer. Ich sage, Schönheit hat keinen Preis. Der Fürst sagt, doch, genau diesen. Wir verhandeln noch.'],
['bl1','bella','Ein verlorener Ohrring','Ich habe beim Kartengeben einen goldenen Ohrring verloren, in Form eines kleinen Mondes. Falls du ihn findest – er bedeutet mir viel. Er ist ein Geschenk meiner Mutter. Kasimir sagt, er sucht mit, aber er sucht vor allem unter den Spieltischen nach Münzen.'],
['bl2','bella','Gefunden!','Der Ohrring war im Roulettekessel! Er hat sich drei Abende lang mitgedreht. Fortunato sagt, er bringt Glück, und wollte ihn behalten. Ich habe abgelehnt. Danke trotzdem, dass du die Augen offen gehalten hast.','bl1'],
['ho2','holger','Der Dorfzaun','Ich habe den Zaun am Westrand geflickt. Wildschweine hatten ein Loch hineingedrückt, groß wie ein Scheunentor. Falls du draußen Wildschweine siehst: Grüß sie nicht von mir.'],
['ot4','otto','Alles ruhig in Eichenhain','Nur eine kurze Meldung: Die Nächte sind ruhig, die Straßen sicher, und das Einzige, was gestern gestohlen wurde, war ein Kuchen von Bernds Fensterbank. Der Täter hatte vier Pfoten und einen weißen Fleck am Ohr.','mc2'],
['li2','linde','Der erste Frost','Heute Morgen lag Raureif auf den Beeten. Ich habe alle Pflanzen mit Stroh zugedeckt und ihnen gut zugeredet. Flora lacht mich dafür aus, aber meine Rosen haben noch jeden Winter überlebt. Ich lege dir ein paar Samen bei – für den Frühling.',null,['s_kohl',4]],
['is2','isolde','Ein Lob von der Gilde','Die Gildenmitglieder sprechen gut von dir. Das kommt nicht oft vor – die meisten sprechen über niemanden gut, am wenigsten über sich selbst. Mach weiter so.','is1',null,60],
['mi2','mia','Ich will Abenteurerin werden','Wenn ich groß bin, will ich so werden wie du. Ich übe schon: Ich habe einen Stock als Schwert und einen Topfdeckel als Schild. Mama sagt, ich soll den Topfdeckel zurückbringen. Kannst du mir mal zeigen, wie man richtig kämpft?','mc2'],
['fu1','fortunato','Ein großer Gewinn','Gestern hat jemand am Roulettetisch auf die Doppelnull gesetzt – und gewonnen! Das ganze Casino hat gejubelt, sogar ich, obwohl es mich ein kleines Vermögen gekostet hat. Wer es war? Ein Gentleman schweigt. Aber er trug einen Hut mit Feder.','fo1'],
['gr3','greta','Barnabas ist zurück','Der Mann mit dem Federhut, von dem ich dir erzählt habe, hat im Casino groß gewonnen und kauft jetzt im Dorf ehrliche Ware. Vielleicht wird aus einem Schwindler doch noch ein anständiger Kunde. Ich behalte ihn trotzdem im Auge.',['fu1','gr2']]
];
function newsPick(){const p=PST(),d=dayNo();const ok=NEWS.filter(e=>{if(p.sent[e[0]]!=null)return false;const n=npcById(e[1]);if(!n||n.dead)return false;if(e[4]&&[].concat(e[4]).some(r=>p.sent[r]==null||d-p.sent[r]<3))return false;return true;});if(!ok.length)return null;
 // Fortsetzungen bevorzugen, damit Geschichten nicht ewig offen bleiben
 const cont=ok.filter(e=>e[4]);return Math.random()<.45&&cont.length?mrnd(cont):mrnd(ok);}
function sendNews(){const e=newsPick();if(!e)return false;const p=PST();p.sent[e[0]]=dayNo();const n=npcById(e[1]);postLetter({f:n.name,s:e[2],t:e[3],g:e[5]?{st:e[5]}:e[6]?{gold:e[6]}:null});if(e[7])letterFx(e[7]);return true;}
// ===== v47: Briefe mit echten Auswirkungen – Preise und Veranstaltungen =====
const POTS=['potion_s','potion','potion2','mpotion_s','mpotion','mpotion2'],FISHI=['trout','carp','salmon','pike','goldfish','cfish'];
const PMS=()=>{const p=PST();return p.pm||(p.pm={});};
function setPrice(ids,o,days,why){const pm=PMS(),d=dayNo();for(const id of ids)pm[id]={b:o.b||1,s:o.s||1,u:d+days,w:why};}
G.priceMul=(id,k)=>{const e=P&&P.post&&P.post.pm&&P.post.pm[id];if(!e)return 1;if(dayNo()>e.u){delete P.post.pm[id];return 1;}return k==='s'?e.s:e.b;};
G.priceWhy=id=>{const e=P&&P.post&&P.post.pm&&P.post.pm[id];const w=e&&dayNo()<=e.u?e.w:'';const m=G.affMul?G.affMul():1;return [w,m<1?'Freundschaftspreis':m>1?'Ärger mit dem Händler':''].filter(Boolean).join(' · ');};
G.basePrice=(id,n)=>STACK[id].price*n;const affMul=()=>{if(!G.curShop)return 1;const a=affOf(G.curShop);return a>=60?.9:a>=30?.95:a<=-15?1.12:1;};G.affMul=affMul;G.buyPrice=(id,n)=>Math.max(1,Math.round(STACK[id].price*n*G.priceMul(id,'b')*affMul()));
G.priceList=()=>{const pm=(P.post&&P.post.pm)||{},d=dayNo(),o={};for(const id in pm){const e=pm[id];if(d>e.u||!STACK[id])continue;const k=e.w;(o[k]=o[k]||[]).push(STACK[id].name);}return o;};
const EVN={casino:{room:'casino',wd:4,h0:18,h1:26,n:'Glücksabend im Casino',t:'🎉 Glücksabend im Casino! Heute Abend legt das Haus auf jeden Gewinn 20 % obendrauf.'},
 ballad:{room:'tavern',wd:5,h0:19,h1:24,n:'Lukas singt in der Taverne',t:'🎵 Lukas singt „Der Wanderer von Eichenhain“ – der Met geht aufs Haus!',gift:['met',1]},
 choir:{room:'chapel',wd:2,h0:19,h1:23,n:'Chorprobe in der Kapelle',t:'🎶 Der Chor probt. Oma Hedwig singt sehr laut, Mia sehr hoch – du fühlst dich trotzdem gestärkt (volle Heilung).',heal:1}};
function letterFx(k){const p=PST();p.ev=p.ev||{};
 if(k==='gr1'){setPrice(['wheat'],{s:1.4},4,'Weizen ist knapp (Greta)');setPrice(POTS,{b:.75},3,'Wenda hat zu viele Tränke gemischt');}
 else if(EVN[k])p.ev[k]=1;
 else if(MKT[k])MKT[k].fx();}
// läuft gerade eine Veranstaltung? (Wochentag + Uhrzeit, nur wenn per Brief angekündigt)
G.eventNow=k=>{const e=EVN[k],p=P&&P.post;if(!e||!p||!p.ev||!p.ev[k])return false;let h=hourNow(),d=dayNo();if(h<6){h+=24;d--;}return ((d%7)+7)%7===e.wd&&h>=e.h0&&h<e.h1;};
G.eventList=()=>{const p=P&&P.post;if(!p||!p.ev)return[];return Object.keys(p.ev).filter(k=>EVN[k]).map(k=>`${EVN[k].n}: jeden ${WDAY[EVN[k].wd]} ab ${EVN[k].h0} Uhr`+(G.eventNow(k)?' (läuft gerade!)':''));};
function eventTick(){if(!G.room)return;const p=PST();p.evSeen=p.evSeen||{};for(const k in EVN){const e=EVN[k];if(G.room.id!==e.room||!G.eventNow(k))continue;const key=k+dayNo();if(p.evSeen[k]===key)continue;p.evSeen[k]=key;G.toast(e.t,'#ffe9a0',true);if(e.gift)give(mkStack(e.gift[0],e.gift[1]));if(e.heal){P.hp=G.S.maxhp;P.mp=G.S.maxMp;}}}
// regelmäßige Marktbriefe: Preisänderung wird wirklich angewendet
const MKT={
 m_wheat:{f:'jorg',s:'Weizen ist knapp',t:'Der Hagel hat die halbe Ernte erwischt. Bernd zahlt deshalb die nächsten 4 Tage 50 % mehr für jeden Weizen, den du ihm bringst. Wenn du Felder hast: Jetzt ist die Zeit!',fx:()=>setPrice(['wheat'],{s:1.5},4,'Hagelschaden (Bauer Jörg)')},
 m_pots:{f:'wenda',s:'Zu viele Tränke',t:'Ich habe mich verrechnet und viel zu viele Tränke gebraut. Die nächsten 3 Tage kosten alle Heil- und Manatränke 30 % weniger – bei mir und bei allen Händlern im Dorf.',fx:()=>setPrice(POTS,{b:.7},3,'Überproduktion (Trankmischerin Wenda)')},
 m_beer:{f:'wirt',s:'Das Bier fließt',t:'Der neue Braukessel ist zu gut: Ich habe Bier für einen ganzen Winter. 3 Tage lang kosten Bier und Met 40 % weniger. Komm vorbei, bevor es schal wird!',fx:()=>setPrice(['beer','met'],{b:.6},3,'Überproduktion (Wirt)')},
 m_bread:{f:'bernd',s:'Mehl wird teuer',t:'Der Müller verlangt mehr für sein Mehl, und ich muss es weitergeben: Brot kostet die nächsten 4 Tage 30 % mehr. Es tut mir leid. Wer Weizen bringt, hilft uns allen.',fx:()=>setPrice(['bread'],{b:1.3},4,'Teures Mehl (Bäcker Bernd)')},
 m_fish:{f:'fiete',s:'Die Fische beißen nicht',t:'Seit Tagen ist der Weiher wie leergefegt. Wer trotzdem Fisch fängt: Ich zahle 4 Tage lang 50 % mehr für jeden Fisch.',fx:()=>setPrice(FISHI,{s:1.5},4,'Fischmangel (Fiete)')},
 m_arrow:{f:'greta',s:'Pfeile im Angebot',t:'Ein Pfeilmacher aus Waldheim hat mir eine ganze Wagenladung geschickt. 3 Tage lang kosten Pfeile und Bolzen 30 % weniger.',fx:()=>setPrice(['arrow','bolt'],{b:.7},3,'Wagenladung aus Waldheim (Greta)')},
 m_seed:{f:'linde',s:'Saatgut-Woche',t:'Der Frühling kommt bestimmt! 4 Tage lang kostet alles Saatgut bei mir 25 % weniger.',fx:()=>setPrice(Object.keys(STACK).filter(k=>STACK[k].type==='seed'),{b:.75},4,'Saatgut-Woche (Gärtnerin Linde)')},
 m_troph:{f:'isolde',s:'Trophäen gesucht',t:'Ein Sammler aus der Hauptstadt kauft Jagdtrophäen. Die Gilde zahlt deshalb 4 Tage lang 40 % mehr für jede Trophäe.',fx:()=>setPrice(Object.keys(STACK).filter(k=>STACK[k].trophy),{s:1.4},4,'Sammler aus der Hauptstadt (Isolde)')}};
function sendMarket(){const p=PST();const keys=Object.keys(MKT).filter(k=>{const n=npcById(MKT[k].f);return n&&!n.dead&&p.mk!==k;});if(!keys.length)return false;const k=mrnd(keys),m=MKT[k],n=npcById(m.f);p.mk=k;postLetter({f:n.name,s:m.s,t:m.t});m.fx();return true;}
// --- Gutachten: Silberstein & Quast ---
const FIRM='Silberstein & Quast · Gutachter für Haus, Hof und Gemeinde';
const SIGN=['Ignaz Quast, Obergutachter','Theodora Silberstein, Gutachterin','Fridolin Quast, Gutachter in Ausbildung','Eleonore Brandhuber, Außenprüferin'];
const STARS=s=>'★'.repeat(s)+'☆'.repeat(5-s);
const HCAT=[['ein Schlafplatz',['bed1','bed2','bed3','bedk']],['ein Tisch',['table1','table2','desk']],['Sitzgelegenheiten',['chair','stool','bench','sofa','throne']],['Licht',['lampf','candle','hearth']],['Wärme',['hearth','stove']],['Stauraum',['shelf','bookcase','wardrobe','chest','barrel','crate']],['Wohnschmuck',['rug','rugs','plant','vase','painting','tapestry','mirror','clock','statue','trophy','banner']],['etwas Besonderes',['piano','globe','aquarium','bath','harp','armor','throne','bedk']]];
const VCAT=[['Grün',['hedge','planter','fbed','arch','pond']],['Beleuchtung',['lantern','campfire']],['Plätze zum Verweilen',['obench','picnic','swing','pavilion']],['Wasserspiele',['fountain','birdbath','owell','pond']],['Wahrzeichen',['ostatue','obelisk','pavilion','sundial','flag']],['Wege und Zäune',['stonepath','fence','sign']],['ländlicher Charme',['scarecrow','hay','cart']]];
const NOMANY=new Set(['chair','stool','candle','plant','rugs','barrel','crate','vase','hedge','fbed','lantern','fence','stonepath','planter','hay','obench','flag']);
function scoreSet(items,CAT,ideal){const sh={},mt={};for(const it of items){const d=FDECO[it.i];if(!d)continue;sh[d.sh]=(sh[d.sh]||0)+1;mt[d.mat]=(mt[d.mat]||0)+1;}
 const have=CAT.filter(c=>c[1].some(s=>sh[s])),miss=CAT.filter(c=>!c[1].some(s=>sh[s]));const cov=have.length/CAT.length;const n=items.length;
 const dens=n/Math.max(1,ideal);const ds=dens<1?dens:dens<1.7?1:Math.max(.2,1-(dens-1.7)*.7);
 let top=0,topM='';for(const k in mt)if(mt[k]>top){top=mt[k];topM=k;}const ms=n<4?.5:Math.min(1,top/n*1.6);
 let dupK=null,dupN=0;for(const k in sh)if(!NOMANY.has(k)&&sh[k]>dupN){dupN=sh[k];dupK=k;}const dup=dupN>3?Math.min(.25,(dupN-3)*.05):0;
 return{sh,n,cov,have,miss,dens,ds,ms,topM,top,dup,dupK,dupN};}
function rateHome(){const its=homeItems();const lv=(P.home&&P.home.lvl)||0;let area=0;for(const z of HZ)if(z[4]<=lv)area+=(z[2]-z[0]+1)*(z[3]-z[1]+1);
 const S=scoreSet(its,HCAT,area/9);const bed=its.find(it=>FDECO[it.i]&&['bed1','bed2','bed3','bedk'].includes(FDECO[it.i].sh));const bz=bed?HZ.find(z=>bed.x>=z[0]&&bed.x<=z[2]&&bed.y>=z[1]&&bed.y<=z[3]):null;
 const seat=['chair','stool','bench','sofa','throne'].some(s=>S.sh[s]),tab=['table1','table2','desk'].some(s=>S.sh[s]);let pl=.5;if(bed&&(lv<1||(bz&&bz[5]==='Schlafzimmer')))pl+=.3;if(tab&&seat)pl+=.2;else if(tab&&!seat)pl-=.2;
 const cf=Math.min(1,comfort()/40);const sc=Math.max(0,.34*S.cov+.22*S.ds+.16*S.ms+.16*cf+.12*pl-S.dup);const st=Math.max(1,Math.min(5,Math.round(sc*5)));
 const R=[];const nm=k=>SHP[k]?SHP[k].n:k;
 if(S.n<=2)R.push(mrnd(['Beim Betreten Ihres Hauses hallten unsere Schritte. Das liegt nicht an der Bauweise, sondern daran, dass kaum etwas darin steht.','Unser Gutachter fand mehr Staub als Möbel vor. Das Haus hat Charme, doch es wartet noch darauf, eingerichtet zu werden.','Ein Haus mit so viel freier Fläche haben wir selten gesehen. Ein Tanzsaal wäre beeindruckt, ein Wohnhaus eher weniger.','Die Einrichtung war schnell begutachtet – zu schnell. Hier ist noch viel Platz für Ihre Ideen.']));
 else if(S.dens>1.7)R.push(`Mit ${S.n} Einrichtungsstücken ist Ihr Haus beeindruckend gefüllt – unser Gutachter musste sich an einigen Stellen seitwärts bewegen. Etwas weniger wäre hier mehr.`);
 else if(S.dens>=.8)R.push(`Mit ${S.n} Einrichtungsstücken hat Ihr Haus genau die richtige Fülle: wohnlich, ohne vollgestellt zu wirken.`);
 else R.push(`${S.n} Einrichtungsstücke verteilen sich auf eine recht großzügige Fläche. Es wirkt noch etwas leer; ein paar weitere Stücke würden gut tun.`);
 if(S.miss.length&&S.miss.length<=3)R.push(mrnd(['Was uns noch fehlte: ','Zur Vollständigkeit fehlen noch: ','Vermisst haben wir: '])+S.miss.map(c=>c[0]).join(', ')+'.');else if(S.miss.length>3)R.push(mrnd(['Es fehlt noch an Grundlegendem – etwa: ','Noch fehlt Wesentliches, zum Beispiel: '])+S.miss.slice(0,3).map(c=>c[0]).join(', ')+'.');else R.push('Vom Schlafplatz bis zum besonderen Prunkstück ist alles vorhanden, was ein vollständiges Heim ausmacht.');
 if(S.n>=4){if(S.ms>=.85)R.push(`Besonders gefiel uns die stimmige Materialwahl – ${S.topM} zieht sich wie ein roter Faden durch das Haus.`);else if(S.ms<.55)R.push('Die Materialien wirken etwas zusammengewürfelt. Wenn Sie sich auf zwei, drei Hölzer oder Stoffe festlegen, wirkt alles ruhiger.');}
 if(S.dup>0)R.push(`${S.dupN} Mal ${nm(S.dupK)} in einem Haus ist für unseren Geschmack eine Spur zu viel des Guten.`);
 if(tab&&!seat)R.push('Ein Tisch ohne Stühle ist wie eine Suppe ohne Löffel. Gönnen Sie Ihren Gästen eine Sitzgelegenheit.');
 if(bed&&lv>=1&&bz&&bz[5]!=='Schlafzimmer')R.push('Ihr Bett steht nicht im Schlafzimmer. Das ist erlaubt, aber ungewöhnlich.');
 if(cf>=.75)R.push('Die Gemütlichkeit ist hervorragend – wir hätten am liebsten gleich hier übernachtet.');else if(cf<.25&&S.n>2)R.push('An Gemütlichkeit mangelt es noch; ein Kamin, Teppiche oder ein bequemes Bett wirken Wunder.');
 const lastH=PST().lh;let cmp='';if(lastH){cmp=st>lastH?'Gegenüber unserem letzten Besuch hat sich Ihr Heim sichtbar verbessert. ':st<lastH?'Gegenüber unserem letzten Besuch hat Ihr Heim leider etwas eingebüßt. ':'Gegenüber unserem letzten Besuch ist das Urteil gleich geblieben. ';}PST().lh=st;
 const V=['Ein Heim mit viel Luft nach oben.','Ordentlich, aber noch ohne eigene Handschrift.','Ein gemütliches, solides Zuhause.','Ein ausgesprochen schönes Heim mit Charakter.','Ein Musterhaus – wir werden es weiterempfehlen.'][st-1];
 const g=st>=5?{gold:300}:st>=4?{gold:150}:null;
 return{f:FIRM,k:'firm',st,s:'Hausgutachten: '+STARS(st),t:`Sehr geehrte Bewohnerin, sehr geehrter Bewohner des Hauses in Eichenhain,\n\n${mrnd(['im Rahmen unserer unangekündigten Begehung haben wir Ihr Heim begutachtet.','unser Gutachter hat Ihr Haus in Ihrer Abwesenheit durch das Fenster und – mit freundlicher Genehmigung des Dorfes – auch von innen betrachtet.','wie angekündigt (oder auch nicht) waren wir erneut zur Begutachtung Ihres Heims vor Ort.','auf unserer Rundreise durch das Fürstentum haben wir auch Ihrem Haus einen Besuch abgestattet.'])} ${R.join(' ')}\n\n${cmp}Unser Gesamturteil: ${STARS(st)} – ${V}${g?`\n\nAls Anerkennung liegt diesem Schreiben eine Prämie von ${g.gold} Gold bei.`:''}\n\nHochachtungsvoll,\n${mrnd(SIGN)}\n${FIRM}`,g};}
function rateVillage(){const its=(P.vdeco&&P.vdeco.city)||[];const S=scoreSet(its,VCAT,40);const sec=new Set();for(const it of its)sec.add(Math.floor(((Math.atan2(it.y-VCY,it.x-VCX)+Math.PI)/(2*Math.PI))*6)%6);const sp=sec.size/6;
 const lit=(S.sh.lantern||0)+(S.sh.campfire||0);const sc=Math.max(0,.3*S.cov+.25*S.ds+.15*S.ms+.2*sp+.1*Math.min(1,lit/6)-S.dup);const st=Math.max(1,Math.min(5,Math.round(sc*5)));
 const R=[];if(S.n===0)R.push('Eichenhain besitzt keinerlei Schmuck auf Straßen und Plätzen. Die Häuser sind hübsch, doch das Dorf als Ganzes wirkt nüchtern.');
 else if(S.dens>1.7)R.push(`${S.n} Zierstücke stehen im Dorf – an manchen Ecken kommt man kaum noch durch. Weniger, dafür gezielter platziert, wäre eleganter.`);
 else if(S.dens>=.8)R.push(`${S.n} Zierstücke schmücken das Dorf – eine gelungene Menge.`);else R.push(`Erst ${S.n} Zierstücke schmücken das Dorf. Ein Anfang ist gemacht, doch da geht noch einiges.`);
 if(S.n){if(sp>=.8)R.push('Erfreulich: Der Schmuck verteilt sich über das ganze Dorf, kein Viertel wurde vergessen.');else if(sp<.5)R.push('Der Schmuck ballt sich auf wenige Ecken; andere Viertel wirken dagegen vernachlässigt.');
  if(S.miss.length)R.push(mrnd(['Im Ortsbild fehlen noch: ','Was wir vermissten: ','Noch ausbaufähig sind: '])+S.miss.slice(0,3).map(c=>c[0]).join(', ')+'.');else R.push('Vom Grün bis zum Wahrzeichen ist alles vertreten, was ein Dorf lebenswert macht.');
  if(S.n>=5){if(S.ms>=.8)R.push('Die einheitlichen Materialien verleihen dem Ortsbild eine schöne Ruhe.');else if(S.ms<.5)R.push('Die vielen verschiedenen Materialien lassen das Ortsbild etwas unruhig wirken.');}
  if(lit===0)R.push('Nach Einbruch der Dunkelheit ist es auf den Wegen stockfinster – Laternen wären ein Gewinn.');else if(lit>=6)R.push('Die abendliche Beleuchtung ist vorbildlich.');
  if(S.dup>0)R.push(`Von „${SHP[S.dupK]?SHP[S.dupK].n:S.dupK}“ haben wir ${S.dupN} Stück gezählt; ein wenig Abwechslung täte gut.`);}
 const place=Math.max(1,Math.min(14,15-Math.round(sc*14)));const lv=PST().lv;let cmp='';if(lv){cmp=place<lv?`Damit verbessert sich Eichenhain gegenüber der letzten Bewertung von Platz ${lv} auf Platz ${place}. `:place>lv?`Damit fällt Eichenhain von Platz ${lv} auf Platz ${place} zurück. `:`Eichenhain hält damit Platz ${place}. `;}else cmp=`Damit belegt Eichenhain Platz ${place} von 14 Dörfern des Fürstentums. `;PST().lv=place;
 const V=['Ein Dorf mit viel ungenutztem Potenzial.','Ein ordentliches Dorf ohne besondere Akzente.','Ein ansehnliches, freundliches Dorf.','Ein ausgesprochen schönes Dorf mit eigenem Charakter.','Ein Schmuckstück des Fürstentums.'][st-1];
 const g=st>=5?{gold:Math.max(400,Math.round((P.gold||0)*.2))}:st>=4?{gold:Math.max(150,Math.round((P.gold||0)*.1))}:null;
 return{f:FIRM,k:'firm',st,s:'Dorfbewertung Eichenhain: '+STARS(st),t:`An die Bürgerinnen und Bürger von Eichenhain,\n\n${mrnd(['wie alle drei Wochen haben wir das Ortsbild Ihres Dorfes begutachtet.','unser Außenprüfer ist erneut durch die Gassen von Eichenhain spaziert, Notizbuch in der Hand.','die turnusmäßige Begutachtung der Dörfer des Fürstentums führte uns wieder nach Eichenhain.'])} ${R.join(' ')}\n\n${cmp}Unser Gesamturteil: ${STARS(st)} – ${V}${g?`\n\nDie Gemeinde erhält eine Verschönerungsprämie von ${g.gold.toLocaleString('de-DE')} Gold, die wir Ihnen als treibender Kraft zukommen lassen.`:''}\n\nMit freundlichen Grüßen,\n${mrnd(SIGN)}\n${FIRM}`,g};}
G.rateHome=rateHome;G.rateVillage=rateVillage;
let mailAcc=0;
G.mailTick=dt=>{mailAcc+=dt;if(mailAcc<2)return;mailAcc=0;if(!P||P.dead)return;try{eventTick();}catch(e){}const p=PST(),d=dayNo(),h=hourNow();if(!p.evm){p.evm=1;p.ev=p.ev||{};if(p.sent.fo1!=null)p.ev.casino=1;if(p.sent.lu2!=null)p.ev.ballad=1;if(p.sent.an2!=null)p.ev.choir=1;}if(!p.wel){p.wel=1;const b=npcById('baldur');postLetter({quiet:1,f:b?b.name:'Baumeister Baldur',s:'Dein eigener Briefkasten',t:'Willkommen in deinem Haus! Ich habe dir neben der Tür einen Briefkasten angeschraubt. Wenn ein Ausrufezeichen darüber leuchtet, wartet Post auf dich. Die Leute im Dorf schreiben gern – und manchmal kommt sogar Post von weit her. Nur in deinen eigenen Kasten darfst du hineinschauen, versteht sich.'});return;}
 if(h<7.5||h>21)return;
 for(let i=p.q.length-1;i>=0;i--){if(p.q[i].d<=d){const e=p.q.splice(i,1)[0];sendThanks(e);return;}}
 if(d>=p.nh){p.nh=d+7+Math.floor(Math.random()*8);postLetter(rateHome());return;}
 if(d>=p.nv){p.nv=d+21;postLetter(rateVillage());return;}
 if(p.nmk==null)p.nmk=d+3+Math.floor(Math.random()*3);
 if(d>=p.nmk&&h>=8){p.nmk=d+5+Math.floor(Math.random()*4);if(sendMarket())return;}
 if(d>=p.nn&&h>=9){p.nn=d+1+Math.floor(Math.random()*3);sendNews();}};
const homeBed=()=>{let best=null;for(const it of homeItems()){const S=SHP[FDECO[it.i].sh];if(S.bed&&(!best||S.c>SHP[FDECO[best.i].sh].c))best=it;}return best;};
G.homeBed=homeBed;
G.homeFoot=k=>{if(k!=='bed')return[];const b=homeBed();return b?decoFoot(b.i,HR.x0+b.x,HR.y0+b.y):[];};
G.homePut=(id,x,y)=>{if(!(P.furn&&P.furn[id]>0)||!itemFits(id,x,y,null,'home'))return false;P.furn[id]--;if(P.furn[id]<=0)delete P.furn[id];homeItems().push({i:id,x,y});applyHome();sfx('door');G.invDirty=true;G.save();return true;};
G.homeMove=(it,x,y)=>{if(!itemFits(it.i,x,y,it,'home'))return false;it.x=x;it.y=y;applyHome();sfx('door');G.save();return true;};
G.homeTake=it=>{const L=homeItems(),i=L.indexOf(it);if(i<0)return;L.splice(i,1);furnAdd(it.i);applyHome();sfx('hit');G.invDirty=true;G.save();};
G.homeAt=(x,y)=>{let hit=null;for(const it of homeItems())if(decoFoot(it.i,it.x,it.y).some(([a,b])=>a===x&&b===y)){const l=SHP[FDECO[it.i].sh].l||'n';if(!hit||l==='n'||(l==='w'&&(SHP[FDECO[hit.i].sh].l==='f')))hit=it;}return hit;};

// ---- Dorf-Deko: nur im Dorf, in dem man gerade steht
G.townIdAt=(x,y)=>{if(cV(x,y)<RV-1.5&&!inCastle(x,y))return'city';for(const t of TOWNS)if(!t.hostile&&Math.hypot(x-t.x,y-t.y)<t.r-1.5)return t.id;return null;};
function townItems(tid){const v=P.vdeco||(P.vdeco={});return v[tid]||(v[tid]=[]);}
G.townItems=townItems;
const VIDX=new Map();G.VIDX=VIDX;// Chunk-Schlüssel → Liste für Renderer
const vchunk=(x,y)=>Math.floor(x/CH)+','+Math.floor(y/CH);
function rebuildVillage(){VIDX.clear();VDS.fill(0);if(G.markRunes)G.markRunes();markItems(homeItems(),HR.x0,HR.y0,1);if(G.showMark)G.showMark();
 if(!SAH){// Eichenhain und Schwarzwall wachsen: Deko und Beete aus alten Spielständen, auf denen jetzt ein Haus steht. Die Deko kommt zurück ins Gepäck.
  const L=(P.vdeco||{}).city;if(L)for(let i=L.length-1;i>=0;i--)if(FDECO[L[i].i]&&decoFoot(L[i].i,L[i].x,L[i].y).some(([a,b])=>tileAt(a,b)===T.HOUSE)){furnAdd(L[i].i);L.splice(i,1);}const samen=c=>{const id=Object.keys(STACK).find(k=>STACK[k].plant===c);if(id)addItem(mkStack(id,1));};for(const [k,f] of G.farm)if(!SAATGUT.has(tileAt(f.tx,f.ty))){G.farm.delete(k);if(f.c)samen(f.c);}
  for(const k in P.ptrees||{}){const tx=Math.floor(k/2048),ty=k%2048,t=MODS.has(ty*W+tx)?MODS.get(ty*W+tx):tileAt(tx,ty);if(cV(tx,ty)<RV+7&&(SOLIDS[t]&&t!==T.TREE||t===T.COBBLE||t===T.PATH||t===T.BRIDGE||t===T.HERBS)){if(MODS.has(ty*W+tx)){map[ty*W+tx]=t;MODS.delete(ty*W+tx);}const c=Object.keys(CROPS).find(q=>CROPS[q].tree===P.ptrees[k]);delete P.ptrees[k];ptree.delete(+k);if(c)samen(c);}}}
 for(const tid in (P.vdeco||{}))for(const it of P.vdeco[tid]){const k=vchunk(it.x,it.y);if(!VIDX.has(k))VIDX.set(k,[]);VIDX.get(k).push(it);markItems([it],0,0,1);}G.vdecoV=(G.vdecoV||0)+1;}
G.rebuildVillage=rebuildVillage;
const dirtyFoot=(id,x,y)=>{for(const [a,b] of decoFoot(id,x,y))G.dirtyTile&&G.dirtyTile(a,b);};
G.townPut=(id,x,y)=>{const tw=G.townIdAt(x,y);if(!tw||!(P.furn&&P.furn[id]>0)||!itemFits(id,x,y,null,'town'))return false;P.furn[id]--;if(P.furn[id]<=0)delete P.furn[id];const it={i:id,x,y};townItems(tw).push(it);const k=vchunk(x,y);if(!VIDX.has(k))VIDX.set(k,[]);VIDX.get(k).push(it);markItems([it],0,0,1);G.vdecoV=(G.vdecoV||0)+1;dirtyFoot(id,x,y);sfx('door');G.save();return true;};
const vUnlink=it=>{const k=vchunk(it.x,it.y),L=VIDX.get(k);if(L){const i=L.indexOf(it);if(i>=0)L.splice(i,1);}markItems([it],0,0,0);dirtyFoot(it.i,it.x,it.y);};
G.townMove=(it,x,y)=>{if(!itemFits(it.i,x,y,it,'town'))return false;vUnlink(it);it.x=x;it.y=y;const k=vchunk(x,y);if(!VIDX.has(k))VIDX.set(k,[]);VIDX.get(k).push(it);markItems([it],0,0,1);G.vdecoV=(G.vdecoV||0)+1;dirtyFoot(it.i,x,y);sfx('door');G.save();return true;};
G.townTake=it=>{const tw=G.townIdAt(it.x,it.y)||Object.keys(P.vdeco||{}).find(k=>P.vdeco[k].includes(it));const L=townItems(tw),i=L.indexOf(it);if(i<0)return;L.splice(i,1);vUnlink(it);furnAdd(it.i);G.vdecoV=(G.vdecoV||0)+1;sfx('hit');G.save();};
G.townAt=(x,y)=>{const tw=G.townIdAt(x,y);if(!tw)return null;let hit=null;for(const it of townItems(tw))if(decoFoot(it.i,it.x,it.y).some(([a,b])=>a===x&&b===y))if(!hit||(SHP[FDECO[it.i].sh].l||'n')!=='f')hit=it;return hit;};

// ---- Schaufenster im Handwerkshof: täglich 1–2 zufällige Exklusiv-Stücke
const WERK=ROOMS.find(r=>r.id==='werk');G.WERK=WERK;
const EXPOOL=Object.keys(FDECO).filter(id=>FDECO[id].ex);G.EXPOOL_N=EXPOOL.length;
function showcase(){const dn=Math.floor(((P&&P.dayT)||0)/DAYLEN);if(!P.shopSeed)P.shopSeed=1+Math.floor(Math.random()*99999);const sd=P.shopSeed;
 const n=h2(dn,sd,4401)<.45?1:2,out=[];let k=0;while(out.length<n&&k<20){const id=EXPOOL[Math.floor(h2(dn*7+k,sd,4402)*EXPOOL.length)];if(!out.includes(id))out.push(id);k++;}
 const sold=(P.showSold&&P.showSold.d===dn)?P.showSold.ids:[];return out.map((id,i)=>({i:id,x:WERK.show[i][0],y:WERK.show[i][1],sold:sold.includes(id)}));}
G.showcase=showcase;G.showDay=()=>Math.floor(((P&&P.dayT)||0)/DAYLEN);
G.showMark=()=>{if(!WERK)return;for(let y=WERK.y0+7;y<WERK.y0+WERK.h;y++)for(let x=WERK.x0;x<WERK.x0+8;x++)VDS[y*W+x]=0;markItems(showcase().filter(s=>!s.sold),WERK.x0,WERK.y0,1);};
G.buyShow=id=>{const s=showcase().find(q=>q.i===id);if(!s||s.sold)return false;if(!G.shopOpen('baldur')){G.toast('🔒 Der Laden ist gerade geschlossen.','#ffcc80');return false;}const d=FDECO[id];if(P.gold<d.price){G.toast(`Zu wenig Gold (${d.price} nötig)`,'#ff8a80');return false;}
 P.gold-=d.price;furnAdd(id);const dn=G.showDay();if(!P.showSold||P.showSold.d!==dn)P.showSold={d:dn,ids:[]};P.showSold.ids.push(id);G.showMark();G.showV=(G.showV||0)+1;sfx('coin');G.toast(`✨ ${d.n} gehört dir! Es liegt in deinem Möbellager.`,'#ffd54a',true);G.save();return true;};
G.buyDeco=id=>{const d=FDECO[id];if(!d||d.ex)return false;if(P.gold<d.price){G.toast(`Zu wenig Gold (${d.price} nötig)`,'#ff8a80');sfx('click');return false;}P.gold-=d.price;furnAdd(id);sfx('coin');G.invDirty=true;G.save();return true;};
// v73: Ausbauten einzeln kaufen, danach baut Baldur. Fertig am Morgen (06:00) nach HBAUT Spieltagen
const HBAUT=3;
const buildWhen=t=>{const n=Math.max(1,Math.floor(t/DAYLEN)-Math.floor(P.dayT/DAYLEN));return n===1?'morgen früh':`in ${n} Tagen (${WDAY[Math.floor(t/DAYLEN)%7]} früh)`;};
function startBuild(l){const u=HUPG[l];if(!u||P.home.build||(P.home.lvl||0)!==l-1)return false;P.home.build={l,t:(Math.floor(P.dayT/DAYLEN)+HBAUT)*DAYLEN};sfx('quest');G.toast(`🏗 ${u.n}: Baldur fängt an. Fertig ${buildWhen(P.home.build.t)}.`,'#ffd54a',true);return true;}
G.buyUpgrade=()=>{const l=(P.home.lvl||0)+1,u=HUPG[l];if(!u||P.home.build)return false;if(P.gold<u.p){G.toast(`Zu wenig Gold (${u.p.toLocaleString('de-DE')} nötig)`,'#ff8a80');return false;}P.gold-=u.p;startBuild(l);G.save();return true;};
// Möbel, die im neuen Durchgang oder auf der neuen Treppe stehen, rücken zur Seite oder kommen ins Möbellager
const HCLEAR={1:[[11,7],[12,7]],2:[[8,9],[8,10]],3:[[15,9],[15,10]],4:[[15,7],[15,8],[15,9]]};
function clearForBuild(l){const its=homeItems(),keep=[];for(const k in HCLEAR)if(k<=l)keep.push(...HCLEAR[k]);const hits=(id,x,y,cells)=>decoFoot(id,x,y).some(([a,b])=>cells.some(([c,e])=>a===c&&b===e));let moved=0,stored=0;
 for(const it of its.slice()){const S=SHP[FDECO[it.i].sh];if(!(S.s||S.l==='w'||l===4)||!hits(it.i,it.x,it.y,HCLEAR[l]))continue;let best=null,bd=1e9;const z=HZ[0];
  for(let y=z[1];y<=z[3];y++)for(let x=z[0];x<=z[2];x++){const d=Math.hypot(x-it.x,y-it.y);if(d<bd&&!hits(it.i,x,y,keep)&&itemFits(it.i,x,y,it,'home')){bd=d;best=[x,y];}}
  if(best){it.x=best[0];it.y=best[1];moved++;}else{its.splice(its.indexOf(it),1);furnAdd(it.i);stored++;}}
 return stored?`${stored===1?'Ein Möbelstück stand':stored+' Möbelstücke standen'} im Weg und ${stored===1?'liegt':'liegen'} jetzt in deinem Möbellager.`:moved?'Was im Weg stand, habe ich zur Seite gerückt.':'';}
G.homeBuildTick=()=>{const h=P.home,b=h.build;if(P.dayT<b.t||P.dead)return;const u=HUPG[b.l];if(b.l===4&&G.room===HR&&!G.homeFloor()&&P.x>=(HR.x0+14.6)*TILE&&P.x<(HR.x0+16)*TILE&&P.y<(HR.y0+9.4)*TILE)return; // nicht unter den Füßen aufreißen
 delete h.build;if(!u)return;h.lvl=Math.max(h.lvl||0,b.l);homeLayout();const note=clearForBuild(b.l);applyHome();sfx('quest');G.toast(`🏗 ${u.n} fertig! ${b.l===4?'Die Treppe ist in der Stube.':`Dein Haus hat jetzt ${HZ.filter(z=>z[4]<=h.lvl).length} Räume.`}`,'#ffd54a',true);
 const n=npcById('baldur'),nx=HUPG[b.l+1];postLetter({quiet:1,f:n?n.name:'Baumeister Baldur',s:`${u.n} ist fertig`,t:`Die Arbeit ist getan. ${b.l===4?'Die Treppe in den Keller findest du in der Stube, hinten rechts.':'Die Wand ist durchbrochen, der neue Raum gehört dir.'}${note?' '+note:''}\n\n${nx?'Wenn du weiterbauen willst, komm in den Handwerkshof. Als Nächstes könnte ich dir das hier bauen: '+nx.n+'.':'Mehr gibt dieses Grundstück nicht her. Mach was draus.'}`});G.save();};

// ---- Neue Bewohner: Handwerkshof, Casino, Trankläden, Tavernen, Schmieden, Schlosswachen
const inRoom=(id,rx,ry)=>{const r=ROOMS.find(q=>q.id===id),e=r&&r.einr&&r.einr.platz,m=e&&e[rx+','+ry];/* eigener Plan: Platz ist umgezogen */if(m)[rx,ry]=m;return r?{r,x:r.x0+rx,y:r.y0+ry}:null;};
const homeDoor=id=>{const b=BUILD.find(q=>q.id===id);return b?{x:b.door.tx,y:b.y+b.h+1,b}:null;};
function mkWorker(o,home,job,bed){const hd=homeDoor(home);if(!hd)return null;const n=mkN(Object.assign({abs:1,tx:hd.x,ty:hd.y},o));n._house=hd.b;if(job){const J=inRoom(job[0],job[1],job[2]);if(J)n.job22={b:J.r.b,x:J.x,y:J.y};}if(bed){const B=inRoom(bed[0],bed[1],bed[2]);if(B)n.bed22={x:B.x,y:B.y};}return n;}
// Holger zieht in den Handwerkshof (wohnt weiter im alten Haus)
{const ho=npcById('holger');if(ho){ho._house=BUILD.find(b=>b.id==='h7');const J=inRoom('werk',3,3);ho.job22={b:J.r.b,x:J.x,y:J.y};const hd=homeDoor('h7');ho.hx=ho.x=(hd.x+.5)*TILE;ho.hy=ho.y=(hd.y+.5)*TILE;}
 const cb=BUILD.find(b=>b.id==='h7');cb.name='Holgers Haus';cb.sign=null;cb.room.name='Holgers Haus';}
mkWorker({id:'flora',name:'Gartenkünstlerin Flora',short:'Flora',look:{body:'#4a7a3a',skin:'#f0d0b0',hair:'#c8602a',dress:1,hat:'#d8c070'},persona:'Fröhliche Gartenkünstlerin im Handwerkshof von Eichenhain. Verkauft Bänke, Laternen, Brunnen, Beete und Statuen, mit denen man das Dorf schmücken kann. Schwärmt von Rosen.',greet:['Ein Dorf ist nur so schön wie seine Beete!','Eine Laterne hier, ein Brunnen da …','Riechst du die Rosen?']},'h11',['werk',12,3]);
mkWorker({id:'baldur',name:'Baumeister Baldur',short:'Baldur',look:{body:'#5a4a3a',skin:'#e0b890',hair:'#7a7a7a',beard:'#7a7a7a',hat:'#8a6a3a'},persona:'Bärbeißiger, genauer Baumeister im Handwerkshof von Eichenhain. Baut Häuser aus und plant neue Räume. Rechnet alles zweimal nach und mag keine Ausreden.',greet:['Erst messen, dann sägen.','Ein Haus wächst mit seinem Besitzer.','Gutes Handwerk hat seinen Preis.']},'h12',['werk',20,3]);
mkWorker({id:'fortunato',name:'Casinobesitzer Fortunato',short:'Fortunato',look:{body:'#5a1a3a',skin:'#e8c098',hair:'#1a1a1a',beard:'#1a1a1a',hat:'#2a1a2a',cape:'#3a0a2a'},persona:'Charmanter, geschniegelter Besitzer des Casinos „Goldene Krone“ in Eichenhain. Liebt Glücksspiel, Gold und große Worte. Ehrlich im Spiel, aber nie um einen Spruch verlegen.',greet:['Willkommen in der Goldenen Krone! Das Glück wartet.','Das Haus gewinnt immer? Nicht heute, mein Freund!','Setz dein Gold weise.']},'cas1',['casino',16,2]);
mkWorker({id:'kasimir',name:'Croupier Kasimir',short:'Kasimir',look:{body:'#2a2a3a',skin:'#e8c8a8',hair:'#3a2a1a',beard:'#3a2a1a'},persona:'Ruhiger, undurchschaubarer Croupier am Pokertisch des Casinos. Spricht leise, verzieht nie eine Miene.',greet:['Die Karten lügen nicht.','Setzen Sie, bitte.','Pokerface, mein Freund.']},'cas2',['casino',3,7]);
mkWorker({id:'bella',name:'Croupière Bella',short:'Bella',look:{body:'#7a1a2a',skin:'#f0d0b8',hair:'#e0c060',dress:1},persona:'Flinke, freundliche Croupière am Blackjack-Tisch des Casinos. Zählt schneller als jeder andere im Dorf.',greet:['Einundzwanzig – oder drüber?','Karten gefällig?','Viel Glück am Tisch!']},'cas3',['casino',5,4]);
mkWorker({id:'wenda',name:'Trankmischerin Wenda',short:'Wenda',look:{body:'#3a6a5a',skin:'#f0d0b0',hair:'#6a3a8a',dress:1},persona:'Junge Trankmischerin mit eigenem Laden in Eichenhain. Verkauft kleine Heil- und Manatränke für Anfänger. Riecht immer nach Minze.',greet:['Klein, aber wirksam!','Frisch gemischt, heute früh!','Für die großen Tränke musst du weiter reisen.']},'trank',['trank',4,1],['trank',0,4]);
// Bewohner in den Städten: Wirte, Schmiede, Trankhändler – wohnen in ihren Häusern
const TNPC={glut_tav:['inn_glut','Wirtin Hedda','Hedda','f'],moor_tav:['inn_moor','Wirt Fenno','Fenno','m'],wald_tav:['inn_wald','Wirtin Maren','Maren','f'],nebel_tav:['inn_nebel','Wirt Grimwald','Grimwald','m'],sand_tav:['inn_sand','Wirt Yusuf','Yusuf','m'],fell_tav:['inn_fell','Wirtin Pelzi','Pelzi','f'],schild_tav:['inn_schild','Wirt Hrolf','Hrolf','m'],
 glut_smith:['smith_glut','Waffenmeister Brandt','Brandt','m'],nebel_smith:['smith_nebel','Runenschmied Thrain','Thrain','m'],schild_smith:['smith_schild','Schildschmiedin Gudrun','Gudrun','f'],wald_potion:['pot_wald','Kräuterhändler Alrik','Alrik','m'],sand_potion:['pot_sand','Alchemistin Zahra','Zahra','f']};
for(const bid in TNPC){const b=BUILD.find(q=>q.id===bid);if(!b)continue;const [id,name,short,sx]=TNPC[bid],tw=TOWNS.find(t=>Math.hypot(b.x-t.x,b.y-t.y)<t.r+2),k=b.tx22;const fem=sx==='f';
 const job=k==='tav'?[bid,6,3]:k==='smith'?[bid,4,3]:[bid,4,1],bed=k==='tav'?[bid,4,0]:k==='smith'?[bid,0,4]:[bid,0,4];
 const n=mkWorker({id,name,short,town:tw&&tw.id,look:{body:k==='smith'?'#4a4a50':k==='tav'?'#8a6a3a':'#3a6a5a',skin:tw&&tw.id==='sand'?'#c68642':'#f0d0b0',hair:fem?'#8a4a2a':'#5a3a1a',dress:fem?1:0,beard:!fem?'#5a3a1a':null},persona:`${k==='tav'?'Wirt der Taverne':k==='smith'?'Schmied':'Trankhändler'} in ${tw?tw.name:'der Stadt'}.${k==='tav'?' Vermietet ein Gästezimmer für die Nacht.':''}`,greet:k==='tav'?['Ein Zimmer für die Nacht?','Setz dich, das Feuer brennt!','Bier, Met oder ein Bett?']:k==='smith'?['Der Amboss ruft.','Gutes Eisen, gute Klinge.','Für Anfänger hab ich nichts.']:['Tränke für jede Wunde.','Frisch destilliert!','Nur das Beste aus dem Kessel.']},bid,job,bed);
 if(!n)continue;if(k==='tav')SHOPS[id]={n:'Taverne '+(tw?tw.name:''),items:['beer','met','bread'],buys:'tavern',inn:1};else if(k==='smith')SHOPS[id]={n:name,items:['arrow','bolt'],smith:1,buys:'gear'};else SHOPS[id]={n:name,items:[],buys:'potion'};}
// Bodo: Arbeit hinter dem Tresen, eigenes Bett in der Taverne
{const bo=npcById('wirt');if(bo){bo.post=null;const tv=BUILD.find(b=>b.id==='tavern');bo._house=tv;const J=inRoom('tavern',6,5);bo.job22={b:tv,x:J.x,y:J.y};const B=inRoom('tavern',12,0);bo.bed22={x:B.x,y:B.y};const hd=homeDoor('tavern');bo.hx=(hd.x+.5)*TILE;bo.hy=(hd.y+.5)*TILE;}
 SHOPS.wirt&&(SHOPS.wirt.inn=1);}
// Jorg schläft in seinem Hof, Bruder Anselm im Pfarrhaus (tagsüber in der Kapelle)
{const j=npcById('jorg');if(j)j._house=BUILD.find(b=>b.id==='farm');const a=npcById('anselm');if(a){a._house=BUILD.find(b=>b.id==='h10');const J=inRoom('chapel',3,2);if(J)a.job22={b:J.r.b,x:J.x,y:J.y};}}
// Zwei Schlosswachen am Thron
{const K=ROOMS.find(r=>r.id==='keep');if(K)[[15,2,'wache_s1','Schlosswache Edmund','Edmund'],[20,2,'wache_s2','Schlosswache Wilhelm','Wilhelm']].forEach(([rx,ry,id,name,short])=>{const x=K.x0+rx,y=K.y0+ry;NPCS.push({id,name,short,abs:1,tx:x,ty:y,guard:1,lord:1,post:K,look:{body:'#7a1b1b',skin:'#e8c0a0',helm:'#c8ccd4',cape:'#5a0a10'},persona:'Schlosswache im Thronsaal von Schloss Eichenhain. Steht stramm neben dem Thron des Fürsten und spricht nur das Nötigste.',greet:['Halt. Der Fürst empfängt nur zu festen Zeiten.','Benimm dich im Thronsaal.','Für Eichenhain!'],hx:(x+.5)*TILE,hy:(y+.5)*TILE,x:(x+.5)*TILE,y:(y+.5)*TILE,fx:0,fy:1,wt:0,vx:0,vy:0,anim:0,loc:K});GUARDS.add(id);});}
// ---- Läden nach Spielerfortschritt staffeln: Schmiede (max. Stufe) & Tränke (klein / mittel / groß)
const SMCAP={hilda:12,smith_glut:24,smith_schild:36,smith_nebel:50};G.SMCAP=SMCAP;
Object.assign(STACK,{potion_s:{name:'Kleiner Heiltrank',type:'food',pct:.3,desc:'Heilt 30 % deiner LP und heilt Gift. Tippen zum Trinken.',price:14,sell:5},
 mpotion_s:{name:'Kleiner Manatrank',type:'food',mana:.35,desc:'Füllt 35 % deines Manas auf. Tippen zum Trinken.',price:12,sell:4},
 mpotion2:{name:'Großer Manatrank',type:'food',mana:1,desc:'Füllt dein Mana komplett auf.',price:80,sell:26}});
STACK.potion.name='Mittlerer Heiltrank';STACK.mpotion.name='Mittlerer Manatrank';
// v47: Fackel (in der Hand = mehr Licht in der Nacht)
STACK.fackel={name:'Fackel',type:'tool',ic:'🔥',desc:'In die Hand nehmen (Schnellleiste), um nachts deutlich mehr zu sehen. Brennt ewig – Zauberpech von Hanne.',price:45,sell:12};
// v47: eigene Icons für alles, was sonst als Brot angezeigt wurde
{const IC={trout:'🐟',carp:'🐟',salmon:'🐟',pike:'🐟',goldfish:'🐠',cfish:'🐟',bottle:'📜',boot:'🥾',kelp:'🌿',rod:'🎣',hammer:'🔨'};for(const k in IC)if(STACK[k]&&!STACK[k].ic)STACK[k].ic=IC[k];}
const PTIER=tid=>!tid||tid==='city'?0:({frost:1,moor:1,wald:1,glut:1,fell:1,sand:2,schild:2,nebel:2,schwarz:2})[tid]||1;
const PSET=[['potion_s','mpotion_s'],['potion_s','potion','mpotion_s','mpotion'],['potion','potion2','mpotion','mpotion2']];
const shopTown=id=>{const n=npcById(id);if(!n)return null;if(n.town)return n.town;const x=n.hx/TILE,y=n.hy/TILE;if(x>=WW&&n._house)return G.townIdAt(n._house.x,n._house.y);return G.townIdAt(Math.floor(x),Math.floor(y))||(TOWNS.find(t=>Math.hypot(x-t.x,y-t.y)<t.r+6)||{}).id||null;};
const isPot=id=>/^m?potion/.test(id);
for(const sid in SHOPS){const sh=SHOPS[sid];if(!sh.items)continue;const tier=PTIER(shopTown(sid));const hadPot=sh.items.some(isPot)||/^pot_|^wenda$/.test(sid);sh.items=sh.items.filter(i=>!isPot(i));if(hadPot)sh.items=PSET[tier].concat(sh.items);}
SHOPS.wenda={n:'Wendas Trankladen',items:PSET[0].slice(),buys:'potion'};SHOPS.pot_wald&&(SHOPS.pot_wald.items=PSET[1].slice());SHOPS.pot_sand&&(SHOPS.pot_sand.items=PSET[2].slice());
// Schmiede-Ware: je Schmied eigene Höchststufe
{const _ss=G.smithStock;G.smithStock=sid=>{sid=sid||G._shopSid||'hilda';const cap=SMCAP[sid]||P.level;const L0=P.level;const st=P.smithStocks||(P.smithStocks={});const day=Math.floor((P.dayT||0)/720);let s=st[sid];
 if(!s||s.day!==day||s.lvl!==L0){const keep=P.smithStock;P.smithStock=null;P.level=Math.min(L0,cap);try{_ss();}finally{P.level=L0;}s=st[sid]={day,lvl:L0,items:P.smithStock.items,cap};P.smithStock=keep;}return s.items;};
 G.buyGear=i=>{const st=G.smithStock(),it=st[i];if(!it)return false;if(P.gold<it.shopPrice){G.toast('Nicht genug Gold','#ff8a80');return false;}if(!P.inv.some(s=>!s)){G.toast('Kein Platz im Rucksack','#ff8a80');return false;}P.gold-=it.shopPrice;const c=Object.assign({},it);delete c.shopPrice;give(c);st.splice(i,1);sfx('coin');G.invDirty=true;return true;};}
// quickHeal kennt auch kleine Tränke
{const _qh=quickHeal;quickHeal=G.quickHeal=function(){if(!P.inv.some(s=>s&&(s.id==='potion'||s.id==='potion2'))){const i=P.inv.findIndex(s=>s&&s.id==='potion_s');if(i>=0){useItem(i);return;}}return _qh();};}

// ---- Tagesabläufe: Arbeitszeiten, Sonntags-Andacht, Mittwochs-Stammtisch, feste Betten
G.jobNow=(n,t,wd)=>{if(!n.job22||!G.shopOpen(n.id,t,wd))return null;return{b:n.job22.b,spot:{x:n.job22.x,y:n.job22.y},act:'work'};};
const CHAPEL=BUILD.find(b=>b.id==='chapel');
G.weekWant=(n,t,h,r,wd)=>{
 if(wd===6&&t>=90&&t<165&&!n.lord&&!n.job22&&r<.75){if(!n.town&&CHAPEL)return{b:CHAPEL,spot:'pew',act:'sit'};const tv=n.town&&BUILD.find(b=>b.id===n.town+'_tav');if(tv&&tv.room)return{b:tv,spot:'table',act:'sit'};}
 return null;};
G.nbBed=(r,x,y)=>{for(const [dx,dy] of [[1,0],[-1,0],[0,1],[1,1],[-1,1],[0,2],[1,2],[-1,2]]){const ax=x+dx,ay=y+dy;if(ax<r.x0||ay<r.y0||ax>=r.x0+r.w||ay>=r.y0+r.h)continue;const t=tileAt(ax,ay);if(!SOLIDS[t]&&t!==T.DOOR&&!VDS[ay*W+ax])return[ax,ay];}return[x,y];};

// ---- Gästezimmer mieten (eine Nacht)
const RENT={wirt:60,inn_moor:90,inn_wald:120,inn_glut:180,inn_fell:150,inn_sand:300,inn_schild:350,inn_nebel:500};G.RENT=RENT;
G.rentRoom=(id,paid)=>{const pr=RENT[id]||100,n=npcById(id),b=n&&n._house;if(!b||!b.room||!b.room.guest)return false;if(!paid){if(P.gold<pr){G.toast(`Zu wenig Gold (${pr} nötig)`,'#ff8a80');return false;}P.gold-=pr;}P.rent={r:b.room.id,until:(Math.floor((P.dayT||0)/DAYLEN)+1)*DAYLEN+90};sfx('coin');G.toast(`🛏 Das Gästezimmer gehört heute Nacht dir. Leg dich ab dem Abend ins Bett (bis morgen 09:00 Uhr).`,'#ffd54a',true);G.save();return true;};
G.rentedHere=()=>!!(P.rent&&G.room&&P.rent.r===G.room.id&&(P.dayT||0)<P.rent.until);

// ---- Wachen: getötete Wachen bleiben bis zum Morgen liegen; Kopfgeld nur bei lebenden Wachen
G.guardDown=n=>{n.dead=1;n.ko=0;n.lie=1;n.path=[];const dn=Math.floor((P.dayT||0)/DAYLEN),t=(P.dayT||0)%DAYLEN;n.deadUntil=(t<0?dn:dn+1)*DAYLEN+5;P.guardKill=dn;};
G.bountyBlocked=()=>P.guardKill!=null&&P.guardKill===Math.floor((P.dayT||0)/DAYLEN);

// ---- Nebelwacht: Nebelschleier an den Toren, bis die Reise in die Nebellande beginnt; Nebelwächter halten die Zufahrt
const NEB=TOWNS.find(t=>t.id==='nebel');
// Der Schritt, der in die Nebellande führt, heißt je Reich anders
const NEBELSCHRITT=MOR?'seele_nebel':'n1';
G.mistOpen=()=>!!(P&&(P.devMist||G.pastStep(NEBELSCHRITT)||(G.curStep&&G.curStep()&&G.curStep().id===NEBELSCHRITT&&P.macc)));
const MISTPOST=[];NEB.gates.forEach(g=>{for(const k of [6,9])for(const s2 of [-2,2])MISTPOST.push([Math.round(NEB.x+Math.cos(g)*(NEB.r+k)-Math.sin(g)*s2),Math.round(NEB.y+Math.sin(g)*(NEB.r+k)+Math.cos(g)*s2)]);});
G._mistDead={};
function mistTick(dt){G._msT=(G._msT||0)-dt;if(G._msT>0)return;G._msT=2;const op=G.mistOpen();if(op!==G._mistWas){G._mistWas=op;for(const g of NEB.gates)for(let s2=-1;s2<=1;s2++){const x=Math.round(NEB.x+Math.cos(g)*NEB.r-Math.sin(g)*s2),y=Math.round(NEB.y+Math.sin(g)*NEB.r+Math.cos(g)*s2);G.dirtyTile&&G.dirtyTile(x,y);}}
 if(G.room)return;const near=Math.hypot(P.x/TILE-NEB.x,P.y/TILE-NEB.y)<NEB.r+34;if(!near){for(const m of G.mons)if(m.mistg&&!m.aggro)m.dead=true;return;}
 if(!op&&!P._mistTip&&Math.hypot(P.x/TILE-NEB.x,P.y/TILE-NEB.y)<NEB.r+6){P._mistTip=1;G.toast(`🌫 Ein uralter Nebelschleier versiegelt die Tore von Nebelwacht. Erst wenn dich die Hauptquest in die Nebellande führt, öffnet ${MOR?'sich der Weg':'Wächterin Runa den Weg'}.`,'#c8b8ff',true);}
 const lvl=Math.max(68,zoneLevel(NEB.x-30,NEB.y));MISTPOST.forEach(([x0,y0],i)=>{if(G.mons.some(m=>m.mistg===i+1&&!m.dead))return;if((G._mistDead[i]||0)>G.time)return;const x=(x0+.5)*TILE,y=(y0+.5)*TILE;if(Math.hypot(P.x-x,P.y-y)<TILE*10||!walkTile(x0,y0))return;
  const m=mkMonster(i%4===0?'runenwirker':'sucherkrieger',lvl+(i%4===0?2:0),x,y);m.mistg=i+1;m.passive=false;m.home={x,y};m.name='Nebelwächter';G.mons.push(m);});}
G.mistKilled=m=>{if(m.mistg)G._mistDead[m.mistg-1]=G.time+240;};
G.mistTick=mistTick;

// ---- Härtere Strafen: Tod & Kerker
G.deathLoss=()=>{const D=G.D();const pct=Math.max(D.goldLoss||0,G.settings.diff==='leicht'?.08:G.settings.diff==='schwer'?.3:.2);return Math.floor(P.gold*pct)+Math.min(P.gold,Math.round(P.level*15*(G.settings.diff==='leicht'?.5:1)));};
G.jailTake=()=>{const cand=[];P.inv.forEach((s,i)=>{if(s&&!(s.stack&&STACK[s.id]&&(STACK[s.id].qitem||STACK[s.id].type==='quest'))&&i!==P.sel)cand.push(i);});const out=[];for(let k=0;k<3&&cand.length;k++){const j=cand.splice(Math.floor(Math.random()*cand.length),1)[0],s=P.inv[j];out.push(G.iname?G.iname(s)+(s.count>1?' ×'+s.count:''):s.id);P.inv[j]=null;}G.invDirty=true;return out;};


// ---- Angebote (Shop-Fenster mit Bild, Beschreibung & Werten) und Dienste der NPCs
const OB=(l,f,c)=>({l,f,c:c==null?1:c});
G.offers=id=>{const lv=P.mapR||0,out=[];
 if(id==='edwin'){out.push({ic:'🗺',n:'Ortsmarker aller Städte',d:'Trägt alle Städte, Dörfer und Königreiche dauerhaft auf deiner Karte ein – auch die, die du noch nicht besucht hast.',st:['Einmaliger Kauf','Wirkt sofort','Das ganze Reich auf einen Blick'],price:18000,own:!!P.mapMarks,buy:()=>{P.mapMarks=1;G.ui&&G.ui.revealTowns&&G.ui.revealTowns();G.toast('🗺 Alle Städte und Dörfer sind jetzt auf deiner Karte eingetragen.','#ffd54a',true);}});
  for(const t of G.TOWNS){const dist=Math.hypot(t.x-G.VCX,t.y-G.VCY),pr=Math.round((1200+dist*6)/50)*50;out.push({ic:'🗺',n:'Ortsmarker: '+t.name,d:'Trägt '+t.name+' mit Umgebung dauerhaft auf deiner Karte ein. Edwin hat die Lage aus alten Reiseberichten.',st:['Einmaliger Kauf','Wirkt sofort'],price:pr,own:!!P.mapMarks||!!(P.mapTown&&P.mapTown[t.id]),buy:()=>{(P.mapTown||(P.mapTown={}))[t.id]=1;G.ui&&G.ui.revealTown&&G.ui.revealTown(t);G.toast('🗺 '+t.name+' ist jetzt auf deiner Karte eingetragen.','#ffd54a',true);}});}
  [250,600,1400].forEach((c,i)=>out.push({ic:'🔭',n:`Kartenverbesserung Stufe ${i+1}`,d:'Beim Erkunden deckst du einen größeren Bereich um dich herum auf der Karte auf.',st:[`Sichtweite ${9+i*3} → ${12+i*3} Felder`,i?`Benötigt Stufe ${i}`:'Erste Stufe'],price:c,own:lv>i,lock:lv<i,buy:()=>{P.mapR=i+1;sfx('quest');G.toast(`🔭 Beim Erkunden deckst du jetzt ${12+i*3} Felder um dich auf.`,'#ffd54a',true);}}));}
 if(id==='greta'){const x=P.invX||0;[['Lederne Gürteltasche','Eine feste Gürteltasche aus Rindsleder.',9000],['Reiserucksack','Ein großer Rucksack mit Fächern für lange Reisen.',28000],['Abenteurer-Packtasche','Meisterstück des Sattlers aus Glutwacht – Platz für fast alles.',70000]].forEach(([n,d,pr],i)=>out.push({ic:'🎒',n,d:d+' Erweitert dein Inventar dauerhaft um eine ganze Reihe (9 Plätze).',st:[`Inventar ${36+i*9} → ${45+i*9} Plätze`,i?`Benötigt Stufe ${i}`:'Erste Stufe'],price:pr,own:x>=(i+1)*9,lock:x<i*9,buy:()=>{P.invX=(i+1)*9;while(P.inv.length<36+P.invX)P.inv.push(null);G.invDirty=true;G.toast('🎒 Dein Inventar hat jetzt '+P.inv.length+' Plätze!','#ffd54a',true);}}));}
 if(id==='holger')out.push({ic:'🔨',n:'Schreinerhammer',d:'Werkzeug zum Einrichten. Halte ihn im eigenen Haus in der Hand und öffne mit ✋ / Rechtsklick den Einrichtungsplan.',st:['Werkzeug','Unbegrenzt haltbar'],price:60,own:countItem('hammer')>0,buy:()=>give(mkStack('hammer',1))});
 if(id==='baldur'){const L=P.home.lvl||0,B=P.home.build; // nur Gebautes und der nächste Schritt, Späteres bleibt verborgen
  HUPG.forEach((u,i)=>{if(!u||i>L+1)return;const on=B&&B.l===i,z=HZ.filter(q=>q[4]===i).reduce((a,q)=>a+(q[2]-q[0]+1)*(q[3]-q[1]+1),0);out[L>=i?'push':'unshift']({ic:'🏗',n:u.n,d:u.d,st:[`Neue Fläche: ${z} Felder`,L>=i?'Fertig gebaut':on?`Fertig ${buildWhen(B.t)}`:`Bauzeit: ${HBAUT} Tage`],price:u.p,own:L>=i,lock:!!on,lockT:on?'🏗 Im Bau':null,plan:i,buy:()=>startBuild(i)});});}
 if(RENT[id]){const n=npcById(id),b=n&&n._house;out.push({ic:'🛏',n:'Gästezimmer für eine Nacht',d:'Ein eigenes Zimmer mit Bett in dieser Taverne. Ab 21 Uhr kannst du dort schlafen – mit vollem Ausruh-Bonus wie zu Hause.',st:['Gilt bis morgen 09:00 Uhr','Leben, Ausdauer & Mana voll',`Ausgeruht-Bonus +12 %`],price:RENT[id],own:!!(P.rent&&b&&b.room&&P.rent.r===b.room.id&&(P.dayT||0)<P.rent.until),buy:()=>G.rentRoom(id,1)});}
 return out;};
G.buyOffer=(id,k)=>{const o=G.offers(id)[k];if(!o||o.own||o.lock)return false;if(P.gold<o.price){G.toast(`Zu wenig Gold (${o.price} nötig)`,'#ff8a80');sfx('click');return false;}P.gold-=o.price;o.buy();sfx('coin');G.invDirty=true;G.save();return true;};
G.services=(n,d)=>{const id=n.id,open=!G.shopOpen||G.shopOpen(id),U=G.ui;if(!U)return;const add=(l,f)=>d.b.unshift(OB(l,f));
 if(['holger','flora','baldur','edwin','fortunato','kasimir','bella'].includes(id)||RENT[id]){if(!open){if(!SHOPS[id])d.b.push(OB(`🔒 Geschlossen – geöffnet ${G.shopHoursTxt(id)}`,()=>G.toast(`🕰 ${WDAY[wday()]}, ${clockStr(G.dayInfo().t)} Uhr – ${n.short} ist ${G.shopHoursTxt(id)} für dich da.`,'#ffcc80',true),0));return;}
  const inShop=n.job22&&n.loc===n.job22.b.room;if((id==='holger'||id==='flora'||id==='baldur')&&!inShop){d.b.push(OB('🏪 Verkauf nur im Laden (Handwerkshof)',()=>G.toast('🪚 Holger, Flora und Baldur verkaufen nur in ihrem Handwerkshof im Süden des Dorfs.','#ffcc80',true),0));return;}
  if(id==='holger'){add('🔨 Werkzeug',()=>U.openOffers('holger'));add('🪑 Möbelkatalog',()=>U.openCatalog('in'));}
  if(id==='flora')add('🌷 Dorf- & Park-Deko',()=>U.openCatalog('out'));
  if(id==='baldur'){add('🪟 Schaufenster (heute)',()=>U.openShowcase());add('🏗 Haus ausbauen',()=>U.openOffers('baldur'));}
  if(id==='edwin')add('🗺 Kartenladen',()=>U.openOffers('edwin'));
  if(id==='greta'&&open)add('🎒 Taschen & Rucksäcke',()=>U.openOffers('greta'));
  if(RENT[id])add(`🛏 Zimmer mieten (${RENT[id]} G)`,()=>U.openOffers(id));
  if(id==='kasimir')add('🃏 Casino Hold’em spielen',()=>U.openCasino('poker'));
  if(id==='bella')add('🂡 Blackjack spielen',()=>U.openCasino('bj'));
  if(id==='fortunato'){add('🎡 Roulette',()=>U.openCasino('roulette'));add('🎰 Spielautomat',()=>U.openCasino('slots'));const q=P.q||(P.q={});if(!q.casino)d.b.push(OB('Gibt es hier auch Arbeit?',()=>{q.casino='on';q.casW0=P.casWins||0;G.toast('📜 Nebenquest: Glückssträhne – gewinne 5 Runden im Casino.','#ffd54a',true);}));else if(q.casino==='on'&&(P.casWins||0)-(q.casW0||0)>=5)d.b.unshift(OB('🍀 Glückssträhne abgeben',()=>{q.casino='done';P.gold+=400;furnAdd('d_flag_3');gainXP(Math.round(xpNeed(P.level)*.15));G.toast('🍀 Fortunato: „Ein Naturtalent!“ +400 Gold und ein goldener Fahnenmast fürs Dorf.','#ffd54a',true);sfx('quest');G.save();}));}}};
// Casino: Ein- und Auszahlungen
G.casinoBet=v=>{v=Math.floor(v);if(v<=0||P.gold<v)return false;P.gold-=v;G.invDirty=true;return true;};
G.casinoPay=(v,win)=>{v=Math.floor(v);if(win&&v>0&&G.eventNow('casino')){const bo=Math.round(v*.2);v+=bo;G.toast(`🎉 Glücksabend-Bonus: +${bo} Gold`,'#ffd54a');}if(v>0)P.gold+=v;if(win){P.casWins=(P.casWins||0)+1;}const st=P.stats||(P.stats={});st.casino=(st.casino||0)+1;G.invDirty=true;G.save();};

// Neuer Tag: Wochentag ansagen
G.weekTick=()=>{const dn=Math.floor((P.dayT||0)/DAYLEN);if(G._wdN===dn)return;const first=G._wdN==null;G._wdN=dn;if(first)return;const wd=wday();G.toast(`📅 ${WDAY[wd]}${wd===6?' – Sonntag: Die Läden im Handwerkshof haben Ruhetag, viele gehen in die Kapelle.':wd===2?' – abends trifft sich das Dorf in der Taverne.':''}`,'#ffe9b0');if(G.showMark)G.showMark();G.showV=(G.showV||0)+1;};


// ===================== v23 (Teil 4): Guide-Buch – Daten (spoilerfrei, schaltet sich durch Spielen frei) =====================
const GUIDE_MECH=[
 ['🧭 Steuerung & Grundlagen','Laufen mit WASD bzw. dem linken Stick, angreifen mit Linksklick bzw. ⚔. Mit ✋ / Rechtsklick sprichst du mit Leuten, öffnest Türen und Kisten oder nutzt Werkzeuge. Hinter Wegpunkt-Steinen kannst du später schnell reisen.'],
 ['🌱 Anbauen (Harke & Gießkanne)','Mit der Harke lockerst du Erde auf, nur höchstens 3 Felder vom Wasser entfernt. Säe, dann gieße mit der Gießkanne – ein Guss hält einen Tag. Die Kanne füllst du am Wasser wieder auf. Pflanzen wachsen nur, solange sie nass sind. Die Ackerfelder im Dorf gelten schon als bewässert. Beim Ernten springt manchmal Saat zurück.'],
 ['🌸 Blumen & Setzlinge','Blumen wachsen ohne Gießen. Setzlinge werden nach etwa zwei Tagen zu echten Bäumen. Beides geht auch außerhalb der Mauern – aber nie auf Wasser, Lava oder Wegen.'],
 ['🌾 Gras schneiden für Samen','Hohes Gras kannst du mit jeder Waffe oder jedem Werkzeug abschlagen. Ab und zu fallen dabei Samen heraus. Das Gras wächst mit der Zeit nach.'],
 ['🪓 Holzfällen','Mit einer Axt in der Hand fällst du Bäume mit wenigen Schlägen. Du bekommst Holz, Stöcke, manchmal Harz und Setzlinge. Gefällte Bäume wachsen nach ein paar Tagen nach.'],
 ['⛏ Steine und Erze','Mit einer Spitzhacke aus der Schmiede schlägst du Steine aus jedem Felsen. In Felsen mit farbigen Adern stecken Kohle, Kupfer, Eisen, Silber oder Gold. Gleich vor den Mauern der ersten Stadt liegt ein Steinbruch für den Anfang, die wertvollen Erze findest du in gefährlicheren Gegenden. Im Schmelzofen wird aus Erz und Kohle ein Barren, an der Werkbank daraus Werkzeug, Waffen, Rüstung und Schmuck. Abgebaute Felsen kommen nach ein paar Tagen wieder.'],
 ['🔨 Handwerk','Im Inventar unter 🔨 Handwerk machst du überall Pfeile, Tee, Salben und stärkende Tränke. Dort baust du aus Holz und Stöcken auch eine Werkbank. Nimm sie in die Hand und stelle sie auf freien Boden, im eigenen Haus oder draußen, auch weit weg vom Dorf. An ihr entstehen Bolzen, Speere, Bögen, Schmuck, warme Pelzkleidung und Möbel. Du kannst sie jederzeit wieder einpacken. Auch Holgers Werkbank im Handwerkshof darfst du benutzen. Selbstgemachte Ausrüstung richtet sich nach deiner Stufe, aber jedes Rezept hat eine Obergrenze.'],
 ['🌳 Wald & Gestrüpp','Bäume blockieren nur am Stamm – du gleitest daran vorbei. Gestrüpp und Riesenbüsche kannst du durchqueren; sie bremsen dich etwas, verstecken dich aber auch.'],
 ['🐱 Katzen zähmen','Streunende Katzen sind scheu. Wer geduldig ist und ihnen immer wieder etwas Leckeres anbietet, gewinnt vielleicht einen treuen Begleiter fürs eigene Haus.'],
 ['🐴 Pferde & Reiten','Am Stall gibt es Pferde und Zubehör. Mit der Reit-Taste (R bzw. 🐎) steigst du auf und ab. Pferde mögen Karotten. Ein gestürztes Pferd erholt sich erst, wenn du richtig geschlafen hast.'],
 ['🔍 Geheimnisse & Kisten','Eldmar ist voller versteckter Kisten, Höhlen und Orte, die man nicht gleich sieht. Schau hinter Felsen, in Ruinen, an Ufern und am Ende von Pfaden. Manche Wege öffnen sich erst später.'],
 ['🛏 Schlafen & Gemütlichkeit','Schlafen geht ab 21 Uhr im eigenen Bett oder in einem gemieteten Gästezimmer. Danach bist du „ausgeruht“. Je gemütlicher dein Haus eingerichtet ist, desto stärker wirkt das.'],
 ['🏡 Einrichten & Dorf-Deko','Mit dem Schreinerhammer in der Hand öffnest du im eigenen Haus (oder in einem befreundeten Dorf) einen zoombaren Plan. Dort stellst du gekaufte Möbel bzw. Deko frei auf – so viele du willst.'],
 ['📅 Woche & Öffnungszeiten','Eine Woche hat sieben Tage. Händler haben Arbeitszeiten, manche einen Ruhetag. Die genauen Zeiten einer Person stehen hier im Buch, sobald du einmal mit ihr gesprochen hast.'],
 ['⚔ Waffen-Kombos','Mit jeder Nahkampfwaffe gilt: Drei Treffer im Rhythmus ergeben eine Kombo, der dritte ist ein Wuchtschlag. Er holt kurz aus, mit einer Ausweichrolle brichst du ihn ab. EINZIGARTIGE Waffen haben am Ende einen Spezialeffekt – Schwert: Blutung · Axt: Rüstungsbruch · Streitkolben: Betäubung · Dolch: Gift · Speer/Hellebarde: Durchbohren · Zweihänder/Sense: Wirbelschlag · Kriegshammer/Morgenstern: Erdbeben. Je seltener die Waffe, desto härter der dritte Schlag. Bögen und Zauberbücher brauchen 3 bis 6 Treffer: Pfeilhagel, Verbrennen, Einfrieren, Kettenblitz oder Heilung. Einzigartige Waffen bringen ihren eigenen Effekt mit (z. B. Frost → Einfrieren). Kombo und Finisher stehen bei jeder Waffe in der Beschreibung.'],
 ['🍞 Kochen & Stärkungen','Bäcker backen aus Zutaten Gerichte, die dich für einige Minuten stärken (Tempo, Stärke, Glück …). Aktive Stärkungen siehst du oben neben deinem Gold.'],
 ['⚖ Gesetz & Strafen','Diebstahl und Angriffe bringen Kopfgeld. Wachen bieten Bezahlen, Kerker oder Flucht an. Im Kerker verlierst du Gold und die Wachen nehmen dir Gegenstände ab. Auch der Tod kostet spürbar Gold – sei vorsichtig.'],
 ['💰 Was sich zum Farmen lohnt','Gildenaufträge bringen gutes Gold und wechseln alle drei Tage. Jagdtrophäen verkaufst du am besten bei der Abenteurergilde. Holz, Ernte und Blumen sind sichere Einnahmen. Bosse lassen öfter starke Ausrüstung fallen. Im Handwerkshof gibt es täglich wechselnde Einzelstücke – schau öfter vorbei.']];
G.GUIDE_MECH=GUIDE_MECH;
const TNAME=tid=>tid==='city'?CAPN:tid==='wild'?'Unterwegs in Eldmar':(TOWNS.find(t=>t.id===tid)||{}).name||tid;
const npcTown=n=>{if(n.town)return n.town;let x=n.hx/TILE,y=n.hy/TILE;if(x>=WW){const b=n._house||(n.loc&&n.loc.b)||(n.post&&n.post.b);if(b){x=b.x;y=b.y;}else{const r=ROOMS.find(q=>x>=q.x0&&x<q.x0+q.w&&y>=q.y0&&y<q.y0+q.h);if(r&&r.b){x=r.b.x;y=r.b.y;}}}
 const tx=Math.floor(x),ty=Math.floor(y);if(cV(tx,ty)<RV+6)return'city';const t=TOWNS.find(q=>Math.hypot(tx-q.x,ty-q.y)<q.r+6);return t?t.id:'wild';};
const ROLEW=n=>{const nm=n.name||'',sh=n.short||'';const r=nm.replace(sh,'').trim();return r&&r!==nm?r:(n.child?'Kind':'Bewohner');};
function npcCan(n){const id=n.id,c=[],sh=SHOPS[id];if(sh){if(sh.smith)c.push('Schmiedeware & Ausrüstung');else c.push('Handel: '+(sh.n||'Waren'));}
 if(id==='holger')c.push('Möbel & Schreinerhammer');if(id==='flora')c.push('Dorf- & Park-Deko');if(id==='baldur')c.push('Hausausbau & Schaufenster');if(id==='edwin')c.push('Karten & Ortsmarker');
 if(RENT[id])c.push('Gästezimmer');if(id==='fortunato')c.push('Spielautomaten & Roulette');if(id==='kasimir')c.push('Casino Hold’em');if(id==='bella')c.push('Blackjack');if(id==='mara')c.push('Heilung');if(id==='isolde')c.push('Gildenaufträge');
 if(isGuard(n))c.push('Wache – Kopfgeld begleichen');if(n.horse||id==='matthes')c.push('Pferde & Stall');return c;}
const SERVD={mara:['💚 Heilt dich gegen Gold, wenn du verletzt oder vergiftet bist.','🧪 Verkauft Heil- und Manatränke.'],
 hilda:['⚔ Verkauft Waffen, Rüstungen und Schmuck – das Angebot wechselt regelmäßig.','💰 Kauft deine gefundene Ausrüstung an.','⚒ Umschmieden: gibt einem Gegenstand gegen Gold einen neuen zufälligen Zusatz (z. B. Scharf, Schnell, Wehrhaft).','🏹 Verkauft Pfeile und Bolzen.','⛏ Verkauft alles Werkzeug: Axt, Spitzhacke, Harke und Gießkanne. Kauft Erze und Barren an, und du darfst die Esse zum Schmelzen benutzen.'],
 bernd:['🍞 Bäcker: verkauft frisches Brot (heilt etwas und stillt den Hunger).','💰 Nimmt dir Waren ab – Brot gegen Beute tauschen geht hier.'],
 greta:['🛒 Marktstand: Tränke, Brot, Karotten, Saatgut, Pfeile und Bolzen.','💰 Kauft fast alles an, was du findest.','🎒 Verkauft Taschen & Rucksäcke, die dein Inventar dauerhaft um eine Reihe erweitern (teuer).'],
 holger:['🪑 Schreiner: verkauft Möbel und Hausdeko für dein Haus (Möbelkatalog).','🔨 Verkauft den Schreinerhammer zum Einrichten.','🏪 Verkauft nur in seinem Laden im Handwerkshof.'],
 flora:['🌷 Gartenkünstlerin: verkauft Außendeko für Dorf und Park – Laternen, Brunnen, Hecken, Bänke, Statuen, Blumenbeete.','🏪 Verkauft nur in ihrem Laden im Handwerkshof.'],
 baldur:['🏗 Baumeister: baut dein Haus Stück für Stück aus. Jeder Ausbau dauert drei Tage.','🪟 Schaufenster mit wechselnden Einzelstücken.','🏪 Verkauft nur in seinem Laden im Handwerkshof.'],
 edwin:['🗺 Kartograph: verkauft Ortsmarker (einzelne Städte oder alle auf einmal) und Kartenverbesserungen für mehr Sicht beim Erkunden.','🔍 Entziffert Karten und Geheimschriften, die du findest.'],
 linde:['🌱 Gärtnerin: verkauft Saatgut, Setzlinge, Harke und Gießkanne.','🥕 Erklärt dir, wie Felder und Gärten funktionieren.'],
 matthes:['🐎 Stallmeister: hilft beim Zähmen von Pferden (mit Karotten) und gibt Reitern einen Sattel.','🐑 Kümmert sich um Pferde und Schafe der Koppel.'],
 isolde:['📜 Gildenmeisterin: vergibt Gildenaufträge mit Belohnung (alle paar Tage neu).','🛒 Verkauft Tränke, Pfeile und Bolzen.'],
 wirt:['🍺 Wirt: verkauft Bier, Met und Brot.','🛏 Vermietet Gästezimmer zum Ausruhen.','🎶 Mittwochabends trifft sich hier das halbe Dorf.'],
 wenda:['🧪 Trankmischerin: verkauft Heil- und Manatränke – je nach Ausbau ihrer Werkstatt auch stärkere.'],
 fortunato:['🎰 Casinobesitzer: Spielautomaten und Roulette.','🍀 Hat manchmal Arbeit für dich.'],kasimir:['🃏 Croupier: Casino Hold’em.'],bella:['🂡 Croupière: Blackjack.'],
 fiete:['🎣 Angler: verkauft Angelkram, Tränke und Pfeile.','🐟 Hat einen Auftrag für Angler.'],anselm:['⛪ Kapelle: sonntags Andacht.','🙏 Kennt die alten Geschichten des Dorfes.'],
 aldric:['👑 Fürst von Eichenhain – gibt dir die Hauptaufträge der Geschichte.'],otto:['🛡 Wache: hier kannst du ein Kopfgeld begleichen, wenn du gesucht wirst.'],konrad:['🛡 Burgwache: hier kannst du ein Kopfgeld begleichen.'],
 liv:['🌲 Försterin: verkauft Axt und Baumsetzlinge.'],gunnar:['🐉 Drachenjäger – weiß viel über Drachen und gefährliche Bestien.']};
function npcServ(n){const id=n.id,o=[];if(SERVD[id])o.push(...SERVD[id]);else{const sh=SHOPS[id];if(sh&&sh.smith)o.push('⚔ Verkauft Waffen, Rüstungen und Schmuck und kauft deine Ausrüstung an.','⚒ Umschmieden: neuer zufälliger Zusatz für einen Gegenstand.');else if(/^inn_/.test(id))o.push('🍺 Verkauft Bier, Met und Brot.','🛏 Vermietet Gästezimmer.');else if(/^pot_/.test(id))o.push('🧪 Verkauft Heil- und Manatränke.');else if(sh)o.push('🛒 Händler: kauft deine Beute an und verkauft '+[...new Set(sh.items.map(i=>STACK[i]&&STACK[i].name).filter(Boolean))].slice(0,6).join(', ')+'.');
  if(isGuard(n))o.push('🛡 Wache: hier kannst du ein Kopfgeld begleichen.');}
 return o;}
function npcDetail(n){const id=n.id,o=[...npcServ(n)];const hrs=(SHOPS[id]||G.offers(id).length||['fortunato','kasimir','bella','anselm'].includes(id))?G.shopHoursTxt(id):null;if(hrs)o.push('🕰 '+hrs);
 if(n.job22){const b=n.job22.b;o.push('🛠 Arbeitet '+(b&&b.name?'im Gebäude „'+b.name+'“':'an festem Platz')+'.');}
 const h=n._house||(typeof houseOf==='function'?houseOf(n):null);if(h&&h.name)o.push('🛏 Schläft nachts: '+h.name+'.');else if(h)o.push('🛏 Schläft nachts in ihrem/seinem Haus.');
 if(!n.lord&&!n.job22&&!isGuard(n)){const tw=npcTown(n);o.push(tw==='city'?'⛪ Sonntagvormittag oft in der Kapelle, mittwochabends in der Taverne.':'🍺 Mittwochabends meist in der Taverne.');}
 const sh=SHOPS[id];if(sh&&sh.items&&sh.items.length)o.push('💰 Preise: '+sh.items.slice(0,10).map(i=>STACK[i]&&STACK[i].price?`${STACK[i].name} ${STACK[i].price*(STACK[i].pack||1)} G`:'').filter(Boolean).join(' · '));
 if(SMCAP[id])o.push(`⚒ Ausrüstung bis höchstens Stufe ${SMCAP[id]}.`);if(RENT[id])o.push(`🛏 Gästezimmer: ${RENT[id]} Gold pro Nacht.`);
 if(id==='baldur'){const B=P.home.build,u=HUPG[B?B.l:(P.home.lvl||0)+1];o.push(u?`🏗 Ausbau: ${u.n} ${B?'· fertig '+buildWhen(B.t):u.p.toLocaleString('de-DE')+' G'}`:'🏗 Dein Haus ist voll ausgebaut');}if(id==='edwin')o.push('🗺 '+G.offers('edwin').map(x=>`${x.n} ${x.price} G`).join(' · '));
 return o;}
// v24: genauer Wochenplan einer Person – direkt aus derselben Tagesablauf-Logik berechnet, nach der sie im Spiel läuft
const ACTN={hammer:'schmiedet',knead:'backt',brew:'braut Tränke',saw:'sägt',mend:'flickt',write:'schreibt',spin:'spinnt',stir:'kocht',sleep:'schläft',work:'arbeitet',drink:'sitzt bei einem Getränk',eat:'isst',warm:'wärmt sich am Feuer',sit:'sitzt',pray:'betet',read:'liest',cook:'kocht',sew:'näht',craft:'werkelt',count:'zählt Gold',guard:'hält Wache',play:'macht Musik'};
const placeName=b=>b?(b.room&&b.room.name)||b.name||(b.kind==='keep'?'Burg':b.kind==='chapel'?'Kapelle':'Haus'):'';
const outsideName=n=>{const x=n.hx/TILE,y=n.hy/TILE;let best=null,bd=1e9;for(const b of BUILD){if(b.wild||!b.name)continue;const d=Math.hypot(b.x+b.w/2-x,b.y+b.h/2-y);if(d<bd){bd=d;best=b;}}const tw=npcTown(n);return (bd<14&&best?'bei „'+best.name+'“':'draußen')+(tw==='wild'?'':' ('+TNAME(tw)+')');};
G.weekPlan=n=>{const dn=Math.floor((P.dayT||0)/DAYLEN),ws=dn-dn%7,out=[];const fixed=n.post&&n.post.b?placeName(n.post.b):null;
 for(let wd=0;wd<7;wd++){const segs=[];let cur=null;for(let t=0;t<DAYLEN;t+=15){let lab;if(fixed)lab='hält sich in „'+fixed+'“ auf';else{const w=want(n,t,ws+wd);if(!w)lab=(phase(t)==='sleep'?'unterwegs ':'ist ')+outsideName(n);else{const pl=placeName(w.b);lab=(ACTN[w.act]||'ist')+(pl?' – '+pl:'');}}
  if(!cur||cur.l!==lab){cur={l:lab,a:t,b:t+15};segs.push(cur);}else cur.b=t+15;}
  // über Mitternacht (06:00-Grenze) zusammenfassen bleibt getrennt, damit die Uhrzeiten stimmen
  out.push({wd,name:WDAY[wd],today:wd===dn%7,segs:segs.map(q=>({from:clockStr(q.a),to:clockStr(q.b%DAYLEN),l:q.l,now:wd===dn%7&&(P.dayT%DAYLEN)>=q.a&&(P.dayT%DAYLEN)<q.b}))});}
 return out;};
G.guideNPCs=()=>{const g={};for(const n of NPCS){if(n.hidden||n.id==='elara'&&!G.npcVisible(n))continue;const tw=npcTown(n);(g[tw]||(g[tw]=[])).push(n);}
 const order=['city'].concat(TOWNS.map(t=>t.id),['wild']).filter(k=>g[k]);return order.map(k=>({id:k,name:TNAME(k),list:g[k].sort((a,b)=>(a.name||'').localeCompare(b.name||'')).map(n=>{const met=!!(P.met&&P.met[n.id]);return{id:n.id,name:n.name,role:ROLEW(n),can:npcCan(n),met,det:met?npcDetail(n):null};})}));};
const BIOME_ORDER=['m','f','s','w','i','a','d','e','p','n',''];const BIOME_N={m:'Sonnenwiesen',f:'Finsterwald',s:'Nebelmoor',w:'Steinöde',i:'Frostlande',a:'Aschenberge',d:'Schattenwald',e:'Sengende Dünen',p:'Graukamm-Gebirge',n:'Nebellande','':'Nachtwesen, Legion & Söldner'};const RSK_G={};
const GSK={leap:['Sprungangriff','Springt aus mittlerer Entfernung auf dich zu. Seitlich ausweichen, sobald er sich duckt.'],web:['Spinnennetz','Schießt Netze, die dich verlangsamen. In Bewegung bleiben.'],pull:['Haken','Zieht dich mit einem Haken zu sich heran. Abstand allein schützt nicht.'],blink:['Teleport','Verschwindet kurz und taucht an anderer Stelle wieder auf.'],root:['Wurzelfalle','Lässt unter dir Wurzeln wachsen, die dich festhalten. Den grünen Kreis sofort verlassen.'],net:['Netzwurf','Wirft ein Netz, das dich kurz bewegungsunfähig macht.'],scream:['Schrei','Ein Kreis um ihn herum, der magischen Schaden macht und verlangsamt. Auf Abstand gehen.'],raise:['Totenerweckung','Ruft bis zu drei Skelette oder Zombies herbei. Den Beschwörer zuerst ausschalten.'],grab:['Packen','Seine Treffer halten dich fest und verlangsamen dich.']};
const GAB=G.GAB={leap:['Sprungangriff','Markiert deine Position und landet dort mit großem Schaden. Raus aus dem roten Kreis!'],slam:['Bodenschlag','Schlägt auf die markierte Stelle unter dir.'],summon:['Diener rufen','Ruft Verstärkung. Diener früh ausschalten, sonst wird es eng.'],combo:['Dreifachschlag','Drei Schläge hintereinander in deine Richtung. Zur Seite ausweichen statt zurück.'],sweep:['Rundumschlag','Großer Kreis um den Boss herum. Rechtzeitig Abstand nehmen.'],volley:['Geschosshagel','Feuert Geschosse in alle Richtungen. Zwischen die Geschosse stellen.'],fire:['Feuerregen','Mehrere Feuerkreise um dich herum, die dich anzünden.'],inferno:['Inferno','Ringe aus Feuer – suche die Lücke!'],line:['Feuerschneise','Eine gerade Linie aus Feuer in deine Richtung.'],quake:['Erdbeben','Wellen breiten sich ringförmig aus.'],charge:['Ansturm','Duckt sich kurz und rast dann in gerader Linie durch dich hindurch – seitlich ausweichen!'],blink:['Schattensprung','Taucht plötzlich hinter dir auf (dort, wohin du läufst) und schlägt zu.'],pull:['Sog','Zieht dich zu sich heran, während ein Schlagring um ihn auflädt. Dagegen anlaufen!'],cone:['Odem','Fächer aus Feuer, Gift oder Frost in deine Richtung – zur Seite, nicht zurück.'],rain:['Hagel von oben','Viele Einschläge rund um dich, einige zielen dorthin, wo du hinläufst.'],spiral:['Todesspirale','Dreht sich und feuert eine Spirale aus Geschossen – durch die Lücken bewegen.'],cage:['Kein Entkommen','Ein Ring schließt dich ein, die Mitte explodiert. Finde die eine Lücke!'],pools:['Giftlachen','Hinterlässt Lachen, die mehrere Sekunden lang Schaden machen.'],snipe:['Gezielte Schüsse','Schnelle Schüsse, die vorhalten, wohin du läufst – Richtung wechseln!'],web:['Netzfalle','Netze, die dich kurz festhalten.']};
const SHOTN={arrow:'Pfeile',fire:'Feuerbälle',orb:'magische Kugeln',rock:'Steinwürfe',thorn:'Dornen'};
const mStat=(t,l0)=>{const D=G.D(),l=l0<=40?l0:40+(l0-40)*.75,hpS=1+Math.max(0,l-10)*.04,dmS=1+Math.max(0,l-15)*.02;return[Math.round((34+l*15)*hpS*(t.hp||1)*D.mhp),Math.round((5+l*2.8)*dmS*(t.dmg||1)*D.mdmg)];};
// v45: Stufenbereich auf der neuen Kurve (für das Handbuch)
const BLR={};for(const k in BL)BLR[BL[k]]=k;
function newLv(codes,lo,hi){let a=99,b=0;for(const c of codes||''){const bn=BLR[c],z=NZ[bn];if(!z)continue;const o0=ZMIN[bn],o1=ZMAX[bn],f=v=>clamp(Math.round(z[0]+(clamp(v,o0,o1)-o0)/Math.max(1,o1-o0)*(z[1]-z[0])),z[0],z[1]);a=Math.min(a,f(lo));b=Math.max(b,f(hi));}return a>b?[lo,hi]:[a,b];}
const spdN=v=>v>=170?'sehr schnell':v>=125?'schnell':v>=85?'normal':'langsam';
function mobInfo(t){const a=[],tr=[];const ai=t.ai||'melee';if(ai==='ranged'&&t.shot){let x='Greift mit '+(SHOTN[t.shot.kind]||'Geschossen')+' aus der Ferne an';const fx=[];if(t.shot.poison)fx.push('vergiften');if(t.shot.burn)fx.push('entzünden');if(t.shot.chill)fx.push('lassen frieren');if(t.shot.slow)fx.push('verlangsamen');if(fx.length)x+=' – die Treffer '+fx.join(', ');a.push(['Fernkampf',x+'. Hält Abstand: nah rangehen oder hinter Hindernisse.']);}
 else if(ai==='charge')a.push(['Sturmangriff','Nimmt Anlauf und stürmt auf dich zu. Kurz vor dem Ansturm zur Seite gehen.']);else a.push(['Nahkampf','Greift dich direkt an.']);
 {const n=G.normAtk&&G.normAtk(Object.keys(MT).find(k=>MT[k]===t));if(n)a.push([n[0],n[1]]);}for(const k of t.sk||[])if(GSK[k])a.push(GSK[k]);
 if(t.poison)tr.push('Treffer vergiften');if(t.burn)tr.push('Treffer setzen dich in Brand');if(t.chill)tr.push('Treffer lassen dich frieren (langsamer)');if(t.vamp)tr.push('saugt dir Leben ab');if(t.night)tr.push('vor allem nachts unterwegs');if(t.pack)tr.push('tritt im Rudel auf');if(t.fly)tr.push('fliegt');if(t.passive)tr.push('friedlich, solange du es nicht angreifst');if(t.lg==='beast'&&CORCH[t.k0]!=null)tr.push('kann von der Asche befallen sein (stärker und aggressiv)');
 return{a,tr};}
function dqDone(dq){if(!dq)return false;if(MSQ[30]){const i=MSQ[30].indexOf(dq);if(i>=0)return P.main>30||(P.main===30&&(P.ms||0)>i);}if(MSQ[32]){const i=MSQ[32].indexOf(dq);if(i>=0)return P.main>32||(P.main===32&&(P.ms||0)>i);}for(const c of [3,4,9]){const i=MSQ[c].indexOf(dq);if(i>=0)return (P.main||0)<30&&((P.main||0)>c||((P.main||0)===c&&(P.ms||0)>i));}return false;}
const TYPN={weapon:'Waffe',helm:'Helm',chest:'Brustrüstung',legs:'Beinschutz',boots:'Stiefel',ring:'Ring',amulet:'Amulett'};
function bossLootInfo(loot,base,mini,herald,D,luck,bk){const ch=herald?1:Math.min(.95,(mini?D.chM:D.chB)*luck),R=(mini?D.M:D.B).map(v=>v/100),n=loot.length||1;const out=[];
 for(const e of loot){let leg=0,myth=0,tot=0;for(let r=0;r<6;r++){const rr=herald?Math.max(r,3):r;const nm=herald||r>=4?1:.6;const p=ch*R[r]*nm/n;tot+=p;if(rr===4)leg+=p;if(rr===5)myth+=p;}
  const W=e.k&&WKIND[e.k];const typ=W?(W.n||'').replace(/^./,c=>c.toUpperCase()):TYPN[e.s||e.t]||'Ausrüstung';
  const eff=e.ufx?UFXD(e.ufx):(e.f?'Segen: stark erhöhter Hauptwert':'');const mx=e.ufx?ufxScale(e.ufx,5,'')[1]:'Mythischer Segen: Hauptwert +120 %';
  out.push({name:e.name,typ,eff,myth:mx,tot,leg,mythc:myth,set:e.set||null});}
 if(bk&&BUNIQ[bk])for(const e of BUNIQ[bk]){const p=Math.min(1,.06*luck)/BUNIQ[bk].length;out.push({name:e.name,typ:(TYPN[e.t]||'Ausrüstung')+' · Einzigartig',eff:UFXD(e.ufx),myth:ufxScale(e.ufx,5,'')[1],tot:p,leg:p*.27,mythc:p*.03,uq:1});}
 const U=UNIQ[base];if(U)for(const e of U){const p=Math.min(1,(e.ch||.035)*4*luck)/U.length;const W=e.k&&WKIND[e.k];out.push({name:e.name,typ:(W?(W.n||'').replace(/^./,c=>c.toUpperCase()):TYPN[e.s||e.t]||'Ausrüstung')+' · Einzigartig',eff:e.ufx?UFXD(e.ufx):'',myth:e.ufx?ufxScale(e.ufx,5,'')[1]:'',tot:p,leg:p*.27,mythc:p*.03,uq:1});}
 return out;}
G.guideMobs=()=>{const D=G.D(),luck=1+(G.S.luck||0)/100,pc=v=>v>=.995?'100 %':v>=.1?Math.round(v*100)+' %':(Math.round(v*1000)/10).toLocaleString('de-DE')+' %';const out=BIOME_ORDER.map(b=>({b,name:BIOME_N[b],list:[]}));
 out.push({b:'dg',name:'Dungeons & Verliese',list:[]});if(SAH){const sm=out.find(s=>s.b==='m');if(sm)sm.name='Goldene Dünen';}if(MOR){const sm=out.find(s=>s.b==='m');if(sm)sm.name='Schwarzmoor';}
 const DGT=new Set();for(const k in DVAR)for(const t of DVAR[k])DGT.add(t);
 for(const k in MT){const t=MT[k],n=(P.kills||{})[k]||0;let bl=[...new Set((t.b||'').split(''))];if(!bl.length)bl=[''];if(DGT.has(k))bl.push('dg');const secs=bl.map(b=>out.find(s=>s.b===b)).filter(s=>s&&!(SAH&&s.b==='m'&&(t.nodune||(t.only&&t.only.indexOf('dune')<0)))&&!(MOR&&s.b==='m'&&t.noheath));if(!SAH&&t.only&&t.only.indexOf('meadow')<0&&!(MOR&&t.only.indexOf('heath')>=0)){const i=secs.findIndex(s=>s.b==='m');if(i>=0)secs.splice(i,1);}const sec={list:{push:o=>{for(const s of secs)s.list.push(s.b==='m'&&(SAH||MOR)&&RSK_G[k]&&o.name?Object.assign({},o,{name:RSK_G[k]}):o);}}};if(!n){sec.list.push({k,unknown:1});continue;}
  const dr=[['🪙 Gold',pc(.6)],['⚔ Ausrüstung (zufällig)',pc(Math.min(.95,D.chN*luck))],['🧪 Heiltrank',pc(.05)],['🔷 Manatrank',pc(.025)],['🌱 Saat',pc(.04)],[t.shot&&t.shot.kind==='arrow'?'🏹 Pfeile':'🏹 Pfeile/Bolzen',pc(t.shot&&t.shot.kind==='arrow'?.45:.04)]];
  if(STACK['m_'+k])dr.push(['✦ '+STACK['m_'+k].name,pc(.05*(1+(G.S.luck||0)/200))]);for(const e of UNIQ[k]||[])dr.push(['★ '+e.name+(e.d?' ('+e.d+')':''),pc((e.ch||.035)*luck)]);
  const I=mobInfo(Object.assign({k0:k},t)),NLV=t.rare||t.night?[t.lv[0],Math.max(t.lv[1],t.lv[0])]:newLv(t.b,t.lv[0],t.lv[1]*1.6+4),s0=mStat(t,NLV[0]),s1=mStat(t,NLV[1]);sec.list.push({k,name:t.n,kills:n,lv:NLV,passive:!!t.passive,drops:dr,hp:[s0[0],s1[0]],dmg:[s0[1],s1[1]],spd:spdN(t.spd),atk:I.a,tr:I.tr});}
 const bosses=Object.keys(BOSSES).map(k=>{const B=BOSSES[k],n=(P.bossSeen||{})[k]||0;if(!n)return{k,unknown:1};const T0=MT[B.base]||{},dr=k==='dragon',lite=!!B.lite,roam=!B.fixed,FX=FIX.find(f=>f.key===k),BLV=FX?[FX.lv(),FX.lv()]:roam?newLv(B.b,B.lv[0],B.lv[1]):B.lv,s0=mStat(T0,BLV[0]),s1=mStat(T0,BLV[1]),hm=dr?24:lite?5:roam?7:15,dm=dr?1.8:lite?1.3:roam?1.25:1.6;const ab=(B.abil||[]).filter(a=>GAB[a]).map(a=>GAB[a]);const tr=[];if(B.minion)tr.push('hat Diener ('+((MT[B.minion]||{}).n||B.minion)+')');if(B.poison)tr.push('Angriffe vergiften');if(B.night)tr.push('zeigt sich nur nachts');tr.push(B.fixed?'bewacht einen festen Ort':'streift umher');const ar=dr?30:lite?5:roam?5:20;
 return{k,name:B.n,kills:n,lv:BLV,hp:[Math.round(s0[0]*hm),Math.round(s1[0]*hm)],dmg:[Math.round(s0[1]*dm),Math.round(s1[1]*dm)],armor:ar,spd:spdN((T0.spd||100)*.85),atk:[['Nahkampf','Schwere Schläge aus nächster Nähe.']].concat(ab),tr,loot:bossLootInfo(B.loot||[],B.base,false,!!B.herald,D,luck,k),drops:[['⚔ Zufällige Beute (Gewöhnlich bis Mythisch)',pc(Math.min(.95,(B.herald?1:D.chB*luck)))],['🪙 Viel Gold','immer'],['🧪 Heiltrank',pc(.35)]]};});
 const dg=[];for(const r of ROOMS){if(!r.dungeon||r.id==='drachen')continue;const DB=dungeonBoss(r),D0=DB.def||{};const n=(P.bossSeen||{})['d_'+r.id]||(dqDone(DB.dq)?1:0);const nm=DB.name||(MT[DB.base]||{}).n||r.name;if(!n){dg.push({k:'d_'+r.id,unknown:1,dung:r.name});continue;}
  const T0=MT[DB.base]||{},lv=DB.lvl,st=mStat(T0,lv),ab=(D0.abil||[]).filter(a=>GAB[a]).map(a=>GAB[a]);const tr=['Endgegner im Dungeon „'+r.name+'“'];if(D0.minion||DB.add)tr.push('hat Diener ('+((MT[D0.minion||DB.add]||{}).n||'')+')');if(T0.poison)tr.push('Angriffe vergiften');
  dg.push({k:'d_'+r.id,name:nm,dung:r.name,kills:(P.bossSeen||{})['d_'+r.id]||n,lv:[lv,lv],hp:[Math.round(st[0]*5.175),Math.round(st[0]*5.175)],dmg:[Math.round(st[1]*1.15),Math.round(st[1]*1.15)],armor:0,spd:spdN(T0.spd||100),atk:[['Nahkampf','Schwere Schläge aus nächster Nähe.']].concat(ab),tr,loot:bossLootInfo(D0.loot||[],DB.base,true,false,D,luck,'d:'+r.id),drops:[['⚔ Zufällige Beute (Gewöhnlich bis Mythisch)',pc(Math.min(.95,D.chM*luck))],['🪙 Gold','immer'],['📦 Dungeon-Truhen','im Dungeon verteilt']]});}
 return{biomes:out.filter(s=>s.list.length),bosses:bosses.filter(b=>b.k!=='mini'),dbosses:dg};};
G.guideQuests=()=>{const QL=G.questLog();const st=P.stats||{};return{main:QL.main,side:QL.side,done:Object.values(P.q||{}).filter(v=>v==='done').length,kills:st.kills||0,bosses:st.bosses||0,met:Object.keys(P.met||{}).length,npcs:NPCS.length};};


// ===================== v23: Einzigartige Menschen in 3D – Statur nach Stand/Beruf, Frisur, Gesichtsmerkmale, Händigkeit =====================
const FAT=/Fürst|König|Jarl|Kaufmann|Händler|Wirt|Casinobesitzer|Bürgermeister|Vogt|Bäcker|Koch|Köchin|Graf|Sultan|Kämmerer/,MUSC=/Schmied|Wache|Hauptmann|Förster|Holzfäll|Bauer|Bäuerin|Knecht|Jäger|Söldner|Walküre|Krieger|Ritter|Waffenmeister|Stallmeister|Fischer|Zimmermann|Schreiner|Baumeister|Bergmann|Gladiator|Schlosswache|Torwache/,THIN=/Witwe|Heiler|Bettler|Gelehrt|Kartograph|Schreiber|Bruder|Mönch|Alchemist|Trank|Croupier|Kräuter|Prophet|Seher|Nonne|Weise|Bibliothek|Waise/,SCHOL=/Kartograph|Gelehrt|Schreiber|Baumeister|Bibliothek|Alchemist|Astrolog|Chronist/;
const HSM=['short','messy','side','buzz','curly','wavy','short','side','bald','undercut','shoulder','topknot'],HSF=['long','wavy','curly','bun','braid','long','side','bun','shoulder','highpony','bob','tail'],BEARDS=['short','stubble','mustache','goatee','long','small','full','anchor','mutton','forked','braided','stubble'];
G.look3=n=>{if(n._l3)return n._l3;const l=n.look||{},nm=n.name||'',id=n.id||'x';let h=0;for(let i=0;i<id.length;i++)h=(h*31+id.charCodeAt(i))>>>0;const r=k=>h2(h%9973,k,5101);const fem=!!(l.dress||l.fem);
 const o={};if(!n.child){if(FAT.test(nm)||r(1)<.08)o.fat=FAT.test(nm)?1:.6;else if(MUSC.test(nm)||r(2)<.1)o.musc=1;else if(THIN.test(nm)||r(3)<.12)o.thin=1;o.ht=.94+r(4)*.12+(o.musc?.03:0);}
 if(!l.hairStyle&&l.hair)o.hairStyle=fem?HSF[Math.floor(r(5)*HSF.length)]:HSM[Math.floor(r(5)*HSM.length)];
 if(!l.hairL)o.hairL=r(13)<.3?'kurz':r(13)>.72?'lang':'mittel';
 if(l.beard&&!l.beardS)o.beardS=BEARDS[Math.floor(r(6)*BEARDS.length)];
 const mk=r(7);o.mark=l.mark||(mk<.14?'freckles':mk<.22?'scar':mk<.3?'mole':null);if(SCHOL.test(nm)||r(8)<.07)o.glasses=1;if(r(9)<.12)o.lefty=1;
 o.eyeC=l.eyeC||['#4a3020','#2a4a7a','#3a6a3a','#6a5a3a','#3a3a3a'][Math.floor(r(10)*5)];if(fem&&!l.lips)o.lips=['#b0505a','#a04040','#c06070'][Math.floor(r(11)*3)];if(!fem&&r(12)<.3)o.brows='thick';
 return n._l3=o;};
{const _tp=G.targetPos,_tl=G.targetLabel;G.targetPos=t=>G.extraPos(t)||_tp(t);G.targetLabel=t=>G.extraLabel(t)||_tl(t);}
{const _ng=G.newGame;G.newGame=function(d){_ng(d);P.realm=G._pickRealm||'aldmark';P.rep=Object.assign({},repStart(P.realm));P.qv=45;P.home={lvl:0,items:[{i:'d_bed1_0',x:8,y:7}]};P.vdeco={};P.furn={};G.migrateHome();applyHome();G.rebuildVillage();G._wdN=null;if(!G._noWS)P.wseed=1+Math.floor(Math.random()*999999);try{G.applyTrees(true);G.applyMined(true);}catch(e){}G.CATS=null;G.PET=null;G.room=HR;P.x=(HR.door.tx+.5)*TILE;P.y=(HR.y0+9.5)*TILE;P.fx=0;P.fy=1;for(const n of NPCS){n.loc=null;clearPose(n);}};}
{const _ld=G.load;G.load=function(){const ok=_ld();if(ok){if(!P.home)P.home={bed:1};P.och=P.och||{};P.z=0;P.vz=0;G.migrateHome();applyHome();G.rebuildVillage();G._wdN=null;{const tx=Math.floor(P.x/TILE),ty=Math.floor(P.y/TILE);if(tx>=HR.x0-1&&tx<=HR.x0+HR.w&&ty>=HR.y0-1&&ty<=HR.y0+HR.h&&!walkTile(tx,ty)){P.x=(HR.door.tx+.5)*TILE;P.y=(HR.door.ty-1.5)*TILE;}}G.CATS=null;G.PET=null;}return ok;};}
// ===================== v52: Oasenreich Saharim – Weltwechsel, Wüstengegner, Sandwurm, Geschichte Kapitel 1–3 =====================
// --- Sandwurm (beide Welten, Dünen und Sengende Dünen) + neue Dünenbewohner ---
MT.sandwurm={n:'Sandwurm',c:'#c4a066',r:24,spd:170,hp:3.4,dmg:1.3,xp:3.4,lv:[5,48],shape:'worm',b:'me',only:['dune','desert'],lg:'beast',rare:.05,minD:95,worm:1};MT.sandwurm.dmg=1.15;G.pickType=(...a)=>pickType(...a);
MT.skorpling={n:'Sandskorpion',c:'#c49048',r:11,spd:120,hp:.75,dmg:.85,xp:1,lv:[2,9],shape:'scorpion',scale:.62,poison:1,b:'m',only:['dune'],lg:'venom'};
MT.geier={n:'Aasgeier',c:'#4a3a2e',r:13,spd:165,hp:.6,dmg:.8,xp:1,lv:[3,16],shape:'vulture',fly:1,sk:['leap'],b:'me',only:['dune','desert'],lg:'beast'};
MT.tarantel={n:'Tarantel',c:'#4a3020',r:13,spd:118,hp:1,dmg:1,xp:1.2,lv:[3,16],shape:'tarantula',poison:1,sk:['leap'],b:'me',only:['dune','desert'],lg:'venom'};
for(const k of ['greydwarf','unicorn'])if(MT[k])MT[k].nodune=1;
STACK.m_sandwurm={name:'Sandwurmzahn',type:'material',ic:'🦷',desc:'Seltene Trophäe (Sandwurm).',price:0,sell:12,trophy:1};
STACK.m_skorpling={name:'Skorpionstachel',type:'material',ic:'🦂',desc:'Seltene Trophäe (Sandskorpion).',price:0,sell:3,trophy:1};
STACK.m_tarantel={name:'Tarantelhaar',type:'material',ic:'🕸️',desc:'Seltene Trophäe (Tarantel).',price:0,sell:3,trophy:1};STACK.m_geier={name:'Geierfeder',type:'material',ic:'🪶',desc:'Seltene Trophäe (Aasgeier).',price:0,sell:3,trophy:1};
// --- Dünen-Gestalt der vertrauten Tiere (gleiche Art, damit alle Quests erfüllbar bleiben) ---
const RSK={rabbit:['Wüstenspringer','#d8b884'],rat:['Sandratte','#b89a70'],boar:['Wüstenwaran','#8a7a52','lizard','waran'],fox:['Fennek','#e8d2a0',null,'fennec'],wolf:['Hyäne','#b8995e',null,'hyena'],kobold:['Sandkobold-Schleuderer','#a08a5a'],trapper:['Sandkobold-Fallensteller','#9a7a4a'],wasp:['Wüstenhornisse','#e0a028'],thornvine:['Kaktusranke','#5a9a4a'],bandit:['Dünenräuber','#a8703a'],archer:['Dünenschütze','#8a6a3a'],spider:['Wüstenspinne','#8a6a40'],bear:['Sandbär','#a07848']};
const RSKB={fenris:'Hyänenmutter Shazra',keiler:'Riesenwaran Borst'};
const inSahLand=(x,y)=>{if(x>=WW*TILE)return !!(G.room&&G.room.sah);return biome(Math.floor(x/TILE),Math.floor(y/TILE))==='dune';};
G.sahSkin=(m,x,y)=>{if(!(inSahLand(x,y)||m.sahWave))return;const r=RSK[m.type];if(!r)return;m.name=(m.cor?(/e$/.test(r[0])?'Verdorrte ':'Verdorrter '):'')+r[0];m.c=r[1];if(r[2])m.shape=r[2];if(r[3])m.var=r[3];if(r[3]==='fennec')m.scale=(m.scale||1)*.85;};
G.sahBossName=(m,k)=>{if(SAH&&RSKB[k]&&inSahLand(m.x,m.y)){m.name=RSKB[k];if(k==='keiler'){m.shape='lizard';m.var='waran';m.c='#6a5a3a';}if(k==='fenris'){m.var='hyena';m.c='#8a7044';}}};
// --- Sandwurm-Verhalten: gräbt sich ein, folgt dir unter dem Sand, bricht mit offenem Maul unter dir hervor ---
G.wormTick=(m,dt)=>{const d=Math.hypot(m.x-P.x,m.y-P.y);if(m.ws==null){m.ws='under';m.under=1;m.wt=rnd(1,2);m.emerge=0;m.biteT=0;}
 m.wt-=dt;m.biteT=Math.max(0,m.biteT-dt);const tgtE=(m.ws==='up')?1:(m.ws==='burst'?1:0);m.emerge+=(tgtE-m.emerge)*Math.min(1,dt*(m.ws==='burst'?14:m.ws==='dive'?3:5));
 const free=(x,y)=>{const tx=Math.floor(x/TILE),ty=Math.floor(y/TILE),t=tileAt(tx,ty);return t!==T.WATER&&t!==T.LAVA&&t!==T.BRIDGE&&cV(tx,ty)>RV+3&&!townAt(tx,ty)&&!inCastle(tx,ty);};
 if(P.dead){m.aggro=false;}else if(d<460&&!G.room===!m.room)m.aggro=true;else if(d>900)m.aggro=false;
 if(m.ws==='under'){m.under=1;let tx=m.home.x,ty=m.home.y;if(m.aggro){tx=P.x;ty=P.y;}else{m.wa=(m.wa||Math.random()*6)+dt*.6;tx=m.home.x+Math.cos(m.wa)*120;ty=m.home.y+Math.sin(m.wa)*120;}
  const dx=tx-m.x,dy=ty-m.y,L=Math.hypot(dx,dy)||1,sp=m.spd*(m.aggro?1.05:.4)*dt;if(L>6){const nx=m.x+dx/L*sp,ny=m.y+dy/L*sp;if(free(nx,ny)){m.x=nx;m.y=ny;}m.fx=dx/L;m.fy=dy/L;}
  if(Math.random()<dt*14)G.parts.push({x:m.x+rnd(-14,14),y:m.y+rnd(-10,10),z:2,vx:rnd(-30,30),vy:rnd(-30,30),vz:rnd(30,70),life:rnd(.4,.8),c:pick(['#d8c08a','#c8a870','#e8d4a0']),k:'dust',g:1});
  if(m.aggro&&d<70&&m.wt<=0){m.ws='tell';m.wt=.95;m.tx=P.x;m.ty=P.y;sfx('boom',{vol:.35});}return true;}
 if(m.ws==='tell'){m.under=1;m.x+=(m.tx-m.x)*Math.min(1,dt*8);m.y+=(m.ty-m.y)*Math.min(1,dt*8);if(Math.random()<dt*40){const a=Math.random()*6.283,rr=rnd(10,42);G.parts.push({x:m.tx+Math.cos(a)*rr,y:m.ty+Math.sin(a)*rr*.7,z:2,vx:Math.cos(a)*20,vy:Math.sin(a)*20,vz:rnd(60,140),life:rnd(.3,.6),c:pick(['#d8c08a','#b8955a']),k:'chunk',g:1});}
  if(G.addShake&&Math.random()<dt*6)G.addShake(.08);
  if(m.wt<=0){m.ws='burst';m.wt=.35;m.under=0;m.x=m.tx;m.y=m.ty;sfx('boom');G.addShake&&G.addShake(.5);for(let i=0;i<34;i++){const a=Math.random()*6.283,v=rnd(80,240);G.parts.push({x:m.x,y:m.y,z:8,vx:Math.cos(a)*v,vy:Math.sin(a)*v,vz:rnd(120,320),life:rnd(.5,1.1),c:pick(['#e0c890','#c8a870','#a88a5a']),k:i%3?'chunk':'dust',g:1});}
   const pd=Math.hypot(P.x-m.x,P.y-m.y);if(pd<TILE*1.45&&!P.dead){hitPlayer(m.dmg*1.9,{lvl:m.lvl,type:'phys'});if(!P.dead){const a=Math.atan2(P.y-m.y,P.x-m.x)||0;for(let k=0;k<6;k++){const nx=P.x+Math.cos(a)*8,ny=P.y+Math.sin(a)*8;if(canMove(nx,ny,10)){P.x=nx;P.y=ny;}}G.camPunch&&G.camPunch(1);}G.toast('Der Sandwurm schnappt mit weit aufgerissenem Maul zu!','#ff8a65');}}return true;}
 if(m.ws==='burst'){if(m.wt<=0){m.ws='up';m.wt=rnd(3.2,4.4);m.bcd=1.1;}return true;}
 if(m.ws==='up'){m.under=0;const dx=P.x-m.x,dy=P.y-m.y,L=Math.hypot(dx,dy)||1;m.fx+=(dx/L-m.fx)*Math.min(1,dt*3);m.fy+=(dy/L-m.fy)*Math.min(1,dt*3);m.bcd-=dt;
  if(m.bcd<=0&&d<TILE*2.7&&!P.dead){m.bcd=1.5;m.biteT=.45;m.bitePend=.22;}
  if(m.bitePend>0){m.bitePend-=dt;if(m.bitePend<=0){if(Math.hypot(P.x-m.x,P.y-m.y)<TILE*2.6)hitPlayer(m.dmg*1.15,{lvl:m.lvl,type:'phys'});sfx('swing',{heavy:1});}}
  if(m.wt<=0){m.ws='dive';m.wt=.8;}return true;}
 if(m.ws==='dive'){if(m.wt<=0){m.ws='under';m.under=1;m.wt=rnd(1.6,2.6);}return true;}
 return true;};
if(SAH){
// --- Namen: Sandfeste (Hauptstadt) und das kleine Eichenhain im Südosten ---
const VREN={mara:['Heilerin Zahra','Zahra'],aldric:['Fürstin Samira','Samira',1],hilda:['Schmiedin Jamila','Jamila',1],bernd:['Bäcker Bashir','Bashir'],otto:['Wache Rashid','Rashid'],greta:['Händlerin Soraya','Soraya',1],konrad:['Palastwache Selim','Selim'],lukas:['Barde Malik','Malik'],anselm:['Wasserpriester Idris','Idris'],mia:['Nuri','Nuri',1],jorg:['Bauer Jabir','Jabir'],hedwig:['Oma Halima','Halima',1],berta:['Witwe Basma','Basma',1],holger:['Schreiner Hamid','Hamid'],wirt:['Wirt Bilal','Bilal'],wache_burg:['Palastwache Murad','Murad'],linde:['Gärtnerin Laila','Laila',1],isolde:['Gildenmeisterin Ishara','Ishara',1],edwin:['Kartograph Ebrahim','Ebrahim'],matthes:['Stallmeister Masud','Masud'],flora:['Gartenkünstlerin Farah','Farah',1],baldur:['Baumeister Badr','Badr'],wenda:['Trankmischerin Warda','Warda',1],wache_s1:['Palastwache Emre','Emre'],wache_s2:['Palastwache Walid','Walid']};
const TREN={samira:['Vogt Aldhelm','Aldhelm'],hakim:['Händler Hinrich','Hinrich'],karim:['Bauer Ansgar','Ansgar'],leyla:['Gewürzhändlerin Liesel','Liesel'],amir:['Wasserträger Arno','Arno'],nadia:['Weberin Gesine','Gesine'],tarik:['Töpfer Torben','Torben'],wache_sand:['Wache Gerold','Gerold'],inn_sand:['Wirt Ulrich','Ulrich'],pot_sand:['Alchemistin Ilse','Ilse']};
const WT=[['Burg Eichenhain','Palast von Sandfeste'],['Schloss Eichenhain','Palast von Sandfeste'],['Sonnenwiesen','Goldene Dünen'],['Eichenhain','Sandfeste'],['der Fürst','die Fürstin'],['Der Fürst','Die Fürstin'],['den Fürsten','die Fürstin'],['dem Fürsten','der Fürstin'],['des Fürsten','der Fürstin'],['Riesenratten','Sandratten'],['Riesenratte','Sandratte'],['Wildschweinen','Waranen'],['Wildschweine','Warane'],['Wildschwein','Waran'],['Wilde Keiler','Wilde Warane'],['Keilerhauer','Waranschuppen'],['Keiler','Warane'],['Füchse','Fenneks'],['Fuchs','Fennek'],['Wölfen','Hyänen'],['Wölfe','Hyänen'],['Wiesen','Dünen'],['Wiese','Düne'],['Feldhasen','Wüstenspringer'],['Kobolde','Sandkobolde'],['Kapelle','Wassertempel'],['Taverne','Karawanserei']];
for(const id in VREN){const n=npcById(id);if(!n)continue;WT.push([n.name,VREN[id][0]]);if(n.short&&n.short!==VREN[id][1])WT.push([n.short,VREN[id][1]]);}
WT.sort((a,b)=>b[0].length-a[0].length);const WM={};for(const [a,b] of WT)WM[a]=b;
const esc=s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');const WRX=new RegExp('(?<![A-Za-zÄÖÜäöüß])('+WT.map(w=>esc(w[0])).join('|')+')(?=s?(?![A-Za-zÄÖÜäöüß]))','g');
G.wtx=s=>typeof s==='string'?s.replace(WRX,k=>WM[k]||k):s;for(const k in RSK)RSK_G[k]=RSK[k][0];RSK_G.skorpling=MT.skorpling.n;if(STACK.m_boar)STACK.m_boar.name='Waranschuppe';
const SKN=['#c68642','#b07a4a','#d9a066','#8d5a36','#a8704a'],ROBE=['#e8e0cc','#d8c8a0','#2a7a8a','#c8a050','#8a3a2a','#f0ece0','#3a5a8a'];
let ki=0;for(const n of NPCS){const V=VREN[n.id],Tn=TREN[n.id];if(V){n.name=V[0];n.short=V[1];if(n.look&&!/gunnar|fortunato|kasimir|bella/.test(n.id)){n.look=Object.assign({},n.look,{skin:SKN[ki%SKN.length]});if(!n.look.helm&&!n.look.crown)n.look.body=ROBE[ki%ROBE.length];ki++;}n._l3=null;}
 if(Tn){n.name=Tn[0];n.short=Tn[1];if(n.look)n.look=Object.assign({},n.look,{skin:'#f0d0b0'});if(n.persona)n.persona=n.persona.replace(/Sandfeste/g,'Eichenhain');n._l3=null;}
 if(n.persona&&!Tn)n.persona=G.wtx(n.persona)+(V?' Lebt in Sandfeste, der Hauptstadt des Oasenreichs Saharim – einer Oasenstadt mit weißen Mauern, Basar und dem Kuppelpalast von Fürstin Samira.':'');if(n.greet&&!Tn)n.greet=n.greet.map(g=>G.wtx(g));}
{const al=npcById('aldric');if(al){al.look=Object.assign({},al.look,{dress:1,hair:'#1a1210',body:'#e8d8a8',cape:'#1f7a8a',crown:1,skin:'#c68642'});al.persona='Fürstin Samira von Saharim. Stolz, klug, kühl berechnend, aber ihrem Volk treu. Die versiegenden Brunnen machen ihr Angst, doch das zeigt sie niemandem. Sie misstraut Fremden und belohnt Loyalität. Ihr ehrgeiziger Bruder Rashan steht oft hinter ihr.';}
 const ma=npcById('mara');if(ma)ma.persona='Heilerin Zahra aus Sandfeste. Sanft, aber zäh, kennt jede Heilpflanze der Wüste. Sie fand den Spieler halb verdurstet am Rand einer Oase und pflegte ihn gesund. Sie glaubt, dass die Götter ihn geschickt haben, weil die Brunnen versiegen.';}
// Stadtplan: Bewohner wandern mit ihren Häusern mit
{const VB=BUILD.filter(b=>b.sah&&b.ox!=null);for(const n of NPCS){if(n.post||n.loc||TREN[n.id])continue;const hx=n.hx!=null?n.hx/TILE:n.tx,hy=n.hy!=null?n.hy/TILE:n.ty;if(hx>=WW||cV(hx,hy)>RV+2)continue;let best=null,bd=1e9;for(const b of VB){const cx=Math.max(b.ox,Math.min(b.ox+b.w,hx)),cy=Math.max(b.oy,Math.min(b.oy+b.h,hy)),dd=Math.hypot(hx-cx,hy-cy);if(dd<bd){bd=dd;best=b;}}
 if(!best||bd>12)continue;let nx=Math.floor(hx+best.x-best.ox),ny=Math.floor(hy+best.y-best.oy);for(let r=0;r<8&&!walkTile(nx,ny);r++){let f=false;for(let dy=-r;dy<=r&&!f;dy++)for(let dx=-r;dx<=r&&!f;dx++)if(walkTile(nx+dx,ny+dy)){nx+=dx;ny+=dy;f=true;}}
 n.tx=nx;n.ty=ny;n.x=n.hx=(nx+.5)*TILE;n.y=n.hy=(ny+.5)*TILE;}}
G.LORE='Das Spiel spielt im Land Eldmar, im Oasenreich Saharim. Die Hauptstadt Sandfeste ist eine Oasenstadt mit weißen Mauern, einem großen Basar und dem Kuppelpalast von Fürstin Samira im Osten der Stadt; ihr Bruder Rashan ist ehrgeizig und hart. Rund um die Stadt liegen die Goldenen Dünen. Die Brunnen versiegen, niemand weiß warum. Alte Legenden erzählen von Azhur, dem Dürrefürsten, der einst durch eines der Drei Siegel von Eldmar gebunden wurde. Der Spieler ist ein gefallener Ritter der Silberwacht, der am Aschenpass starb; die Walküren verwehrten ihm Valhalla, weil sein Werk unvollendet ist. Heilerin Zahra fand ihn halb verdurstet an einer Oase. Nachbarreiche: das Königreich Aldmark (Fürst Aldric, dessen Grenzstadt Eichenhain im Südosten liegt) und das düstere Schattenreich Morhaven mit der Festung Schwarzwall.';
// --- Orte ---
const spot=(x,y)=>{for(let r=0;r<20;r++)for(let dy=-r;dy<=r;dy++)for(let dx=-r;dx<=r;dx++){if(Math.max(Math.abs(dx),Math.abs(dy))!==r)continue;let ok=true;for(let j=-2;j<=2&&ok;j++)for(let i=-2;i<=2&&ok;i++){const t=tileAt(x+dx+i,y+dy+j);if(isSolidT(t)||t===T.WATER)ok=false;}if(ok)return{x:x+dx,y:y+dy};}return{x,y};};
const KAD=spot(758,418),ENV=spot(578,404);G.SAHPOS={KAD,ENV};
for(const [dx,dy,t] of [[-4,-2,T.TENT],[4,-3,T.TENT],[-3,4,T.TENT],[5,3,T.CRATE],[0,-5,T.BARREL]]){const x=KAD.x+dx,y=KAD.y+dy;if(!isSolidT(tileAt(x,y))&&tileAt(x,y)!==T.WATER)map[y*W+x]=t;}
for(const [dx,dy,t] of [[-3,-2,T.CART],[3,-2,T.SACK],[3,2,T.CRATE]]){const x=ENV.x+dx,y=ENV.y+dy;if(!isSolidT(tileAt(x,y))&&tileAt(x,y)!==T.WATER)map[y*W+x]=t;}
{const zr=ROOMS.find(r=>r.id==='zisterne');if(zr){zr.sah=1;zr.sahStart=1;zr.lvl=7;}}
// --- Neue Figuren ---
const wpt=(x,y)=>{let nx=x,ny=y;for(let r=0;r<8&&!walkTile(nx,ny);r++){let f=false;for(let dy=-r;dy<=r&&!f;dy++)for(let dx=-r;dx<=r&&!f;dx++)if(walkTile(x+dx,y+dy)){nx=x+dx;ny=y+dy;f=true;}}return[nx,ny];};
const al=npcById('aldric');const [fx,fy]=wpt(VCX-3,VCY+3),[yx,yy]=wpt(VCX+3,VCY-4),[rx,ry]=al?wpt(Math.floor(al.hx/TILE)+3,Math.floor(al.hy/TILE)):wpt(VCX+30,VCY+2);
mkN({id:'faris',name:'Brunnenmeister Faris',short:'Faris',abs:1,tx:fx,ty:fy,look:{body:'#2a6a8a',skin:'#a8704a',hair:'#d8d0c0',beard:'#d8d0c0',hat:'#e8e0cc'},persona:'Alter Brunnenmeister von Sandfeste. Kennt jeden Brunnen, jede Zisterne und jeden Kanal der Stadt. Besorgt, gründlich, spricht langsam und bedächtig. Er misstraut den Schreibern des Wasserhauses.',greet:['Das Wasser sinkt jeden Tag eine Handbreit …','Hörst du das? Der Brunnen klingt hohl.']});
mkN({id:'yusuf',name:'Wasserschreiber Yusuf',short:'Yusuf',abs:1,tx:yx,ty:yy,look:{body:'#5a4a7a',skin:'#c68642',hair:'#1a1210',beard:'#1a1210'},vis:()=>!(P.sah&&(P.sah.yus==='accuse'||P.sah.yus==='flee')),persona:'Schreiber im Wasserhaus von Sandfeste. Nervös, höflich, schwitzt viel. Verwaltet die Wasserrationen der Stadt und hat ein schlechtes Gewissen.',greet:['Die Rationen sind gerecht verteilt, ganz gerecht …','Ich habe zu tun, verzeih.']});
mkN({id:'rashan',name:'Prinz Rashan',short:'Rashan',abs:1,tx:rx,ty:ry,lord:1,look:{body:'#1a2a4a',skin:'#b07a4a',hair:'#0e0a08',beard:'#0e0a08',cape:'#8a1a1a'},persona:'Rashan, jüngerer Bruder von Fürstin Samira. Ehrgeizig, hart, verachtet Schwäche und Fremde. Er glaubt, Saharim brauche eine eiserne Hand statt Samiras Diplomatie.',greet:['Was willst du, Fremder?','Meine Schwester ist zu gutmütig.']});
mkN({id:'edric',name:'Gesandter Ser Edric',short:'Edric',abs:1,tx:ENV.x,ty:ENV.y,look:{body:'#2f6b34',skin:'#f0d0b0',hair:'#8a5a2a',beard:'#8a5a2a',helm:'#9aa0a6'},vis:()=>P.main===30&&stepIs('gesandter'),persona:'Ser Edric, Gesandter des Königreichs Aldmark auf dem Weg nach Sandfeste. Höflich, stolz, verwundet. Er trägt versiegelte Briefe von Fürst Aldric.',greet:['Im Namen Aldmarks – hilf mir!']});
// --- Kadir, der Wüstenfuchs ---
BOSSES.kadir={n:'Kadir, der Wüstenfuchs',base:'bandit',c:'#8a5a2a',r:20,lv:[8,12],b:'',fixed:1,lite:1,abil:['slam','summon','volley'],minion:'archer',loot:[{k:'sword',name:'Kadirs Krummsäbel',f:'melee',ufx:{crit:6},d:'+6 % Krit'},{k:'dagger',name:'Wüstenfuchs-Dolch',f:'melee',ufx:{poison:1},d:'vergiftet'},{t:'ring',name:'Kadirs Siegelring',f:'luck'}]};
FIX.push({key:'kadir',at:KAD,lv:()=>qd('kadir'),cond:()=>stepIs('kadir')&&P.macc&&!P.mflag});G.fixT.kadir=0;
DBOSS.zisterne={abil:['leap','summon','line'],minion:'rat',loot:[{k:'dagger',name:'Stachel des Brunnenkriechers',f:'melee',ufx:{poison:1},d:'vergiftet'},{t:'amulet',name:'Tropfen der Zisterne',f:'regen'}]};
Object.assign(QD,{sv1:[1,1,1],sv2:[2,3,3],sk1:[6,8,10],sk2:[10,12,15],sv3:[4,4,5],sv4:[6,7,7],zboss:[7,8,9],sv5:[6,7,7],sv6:[8,9,10],kadir:[9,10,11],sv7:[9,10,10],sv8:[10,10,11]});
// --- Geschichte: Kapitel 1–3 (P.main 30) ---
const S0=()=>P.sah||(P.sah={fav:0});const fav=d=>{S0().fav=(S0().fav||0)+d;};
const tpS=p=>({x:(p.x+.5)*TILE,y:(p.y+.5)*TILE});const NP=id=>npcPt(npcById(id));
const favTxt=()=>{const f=S0().fav||0;return f>=10?'Samira mustert dich mit kaum verhohlener Wärme.':f<0?'Samira sieht dich an, als hätte sie Sand im Mund.':'Samira nickt knapp.';};
MSQ[30]=[
 {id:'erwachen',cn:1,arc:'Erwachen in der Oase',stn:'Am Rand der Oase',ch:'',gate:'sv1',kind:'talk',giver:'mara',turnin:'aldric',where:'Heilerin Zahra',
  give:'Den Quellen sei Dank, du atmest! Ich fand dich am Rand der Oase, halb verdurstet, ein rostiges Schwert in der Hand und Asche im Haar – Asche, so weit im Süden? Du sprichst im Schlaf von Walküren … Hör mir zu: Seit Wochen versiegen unsere Brunnen. Die Fürstin empfängt jeden, der helfen kann. Geh in den Palast im Osten der Stadt und sprich mit Fürstin Samira.',
  acc:'Ich gehe zum Palast',goal:()=>'Geh zum Palast im Osten von Sandfeste und sprich mit Fürstin Samira',to:()=>NP('aldric'),wait:'Der Palast liegt im Osten der Stadt, hinter dem Basar.',
  done:'*Samira sitzt auf einem Diwan, hinter ihr steht ein Mann mit harten Augen – ihr Bruder Rashan.* Zahra sagt, die Walküren hätten dich hergeschickt. Ich glaube nicht an Wunder, Fremder. Ich glaube an Wasser. Und das geht uns aus. Also: Wer bist du, und was willst du in meiner Stadt?',
  choices:[{l:'„Meine Klinge gehört Saharim, Fürstin.“ (ehrerbietig)',f:()=>{fav(15);G.toast('Samira hebt eine Braue. Das gefällt ihr.','#ffe0a0',true);}},
   {l:'„Ich bin hier, um zu helfen. Mehr nicht.“ (sachlich)',f:()=>{fav(3);G.toast('Samira nickt knapp.','#ffe0a0',true);}},
   {l:'„Ich verneige mich vor niemandem.“ (frech)',f:()=>{fav(-20);G.toast('Rashan lacht leise. Samiras Blick wird eisig.','#ff8a65',true);}}],
  gold:20,items:()=>[mkStack('potion',2)],lore:'Der Spieler erwachte bei Heilerin Zahra und sprach mit Fürstin Samira von Saharim.'},
 {id:'oase',cn:1,arc:'Erwachen in der Oase',stn:'Die Wasserträger',ch:'',gate:'sv2',kind:'kill',giver:'aldric',turnin:'aldric',where:'Fürstin Samira im Palast',types:['rat','fox','wolf','boar','skorpling','geier','tarantel','rabbit','kobold','trapper','wasp'],get cnt(){return (S0().fav||0)<0?'sk2':'sk1';},near:()=>({x:VCX,y:VCY}),rad:175,
  give:()=>(S0().fav||0)<0?`Du hältst dich für etwas Besonderes? Gut. Dann zeig es mir. Meine Wasserträger werden draußen in den Dünen von Bestien angefallen. Erschlage ${qd('sk2')} von ihnen – ohne Hilfe meiner Wachen.`:`Meine Wasserträger werden draußen in den Dünen von Bestien angefallen – Sandratten, Hyänen, Skorpione. Erschlage ${qd('sk1')} von ihnen rund um die Stadt, dann reden wir weiter.`,
  acc:'Ich räume die Dünen frei',goal:()=>`Erschlage Dünenbestien rund um Sandfeste: ${P.lgN||0}/${qd(MSQ[30][1].cnt)}`,to:()=>null,wait:'Die Bestien streifen durch die Goldenen Dünen rund um die Stadt.',ret:'Kehre zu Fürstin Samira in den Palast zurück',
  found:'⚔ Die Wege der Wasserträger sind frei! Kehre zu Fürstin Samira zurück.',
  done:()=>(S0().fav||0)<0?'Du lebst noch. Rashan hatte gewettet, dass nicht. Nimm diese Klinge – nicht als Dank, sondern weil ich Werkzeuge pflege, die funktionieren.':'Meine Träger sind wieder unterwegs. Du kämpfst gut, Fremder. Nimm diesen Krummsäbel aus der Waffenkammer – und hör mir weiter zu.',
  btn:'Bericht erstatten',gold:50,items:L=>[genItem('weapon',Math.max(2,L+1),1,{kind:'sword',name:'Krummsäbel der Palastwache'})],lore:'Der Spieler hat die Dünen um Sandfeste von Bestien befreit.'},
 {id:'brunnen',cn:2,arc:'Die versiegenden Brunnen',stn:'Der hohle Brunnen',ch:'',gate:'sv3',kind:'talk',giver:'aldric',turnin:'faris',where:'Fürstin Samira im Palast',
  give:()=>`${favTxt()} Die Wahrheit ist: Unsere Brunnen sinken schneller, als es die Hitze erklärt. Brunnenmeister Faris am großen Brunnen auf dem Basar glaubt, dass jemand nachhilft. Geh zu ihm. Und Fremder … kein Wort davon auf dem Basar. Wenn das Volk Angst bekommt, brennt die Stadt.`,
  acc:'Ich spreche mit Faris',goal:()=>'Sprich mit Brunnenmeister Faris am großen Brunnen auf dem Basar',to:()=>NP('faris'),wait:'Faris steht am großen Brunnen mitten auf dem Basar.',
  done:'*Faris lässt einen Kiesel in den Brunnen fallen. Viel zu spät plätschert es.* Hörst du? Hohl. Das Wasser kommt durch einen alten Kanal aus der Alten Zisterne südwestlich der Stadt. Wenn der Zufluss verstopft ist, stirbt Sandfeste in einem Monat. Ich bin zu alt, um selbst hinabzusteigen. Aber du …',
  btn:'Ich sehe mir die Zisterne an',gold:30,lore:'Brunnenmeister Faris vermutet Sabotage am Zufluss der Alten Zisterne.'},
 {id:'zisterne',cn:2,arc:'Die versiegenden Brunnen',stn:'Die Alte Zisterne',ch:'',qitem:'Zerbrochenes Wassersiegel',qic:'🔱',gate:'sv4',kind:'dungeon',room:'zisterne',giver:'faris',turnin:'faris',where:'Brunnenmeister Faris auf dem Basar',base:'scorpion',add:'rat',lv:'zboss',name:'Der Brunnenkriecher',
  give:'Die Alte Zisterne liegt südwestlich vor der Stadtmauer, ein Treppenschacht im Sand. Seit Tagen hört man dort unten etwas kratzen. Sei vorsichtig.',
  acc:'Ich steige hinab',goal:()=>'Erkunde die Alte Zisterne (südwestlich vor der Stadt)',to:()=>roomTo('zisterne'),wait:'Die Zisterne liegt südwestlich vor der Stadtmauer. Folge dem goldenen ★.',ret:'Bring das Siegel zu Brunnenmeister Faris',
  enter:'☠ Etwas Riesiges kratzt im Dunkeln über den Stein …',found:'🔱 Im Schlamm vor dem verstopften Zufluss steckt ein zerbrochenes Siegel – das Zeichen des Wasserhauses!',
  done:'*Faris dreht das Siegel in den Händen und wird grau im Gesicht.* Das ist das Siegel des Wasserhauses. Nur drei Männer tragen so eines – und nur einer war in den letzten Wochen nachts draußen: Yusuf, der Wasserschreiber. Er sitzt am Basar über seinen Büchern. Rede mit ihm, bevor er Wind davon bekommt.',
  btn:'Ich stelle Yusuf zur Rede',gold:70,items:L=>[genItem('chest',Math.max(3,L),1)],lore:'In der Alten Zisterne fand der Spieler das Siegel des Wasserhauses.'},
 {id:'verraeter',cn:2,arc:'Die versiegenden Brunnen',stn:'Der Wasserschreiber',ch:'',qitem:'Zerbrochenes Wassersiegel',qic:'🔱',gate:'sv5',kind:'talk',giver:'faris',turnin:'yusuf',where:'Brunnenmeister Faris auf dem Basar',
  give:'Yusuf sitzt nahe dem Basar über seinen Büchern. Zeig ihm das Siegel und sieh, was er sagt.',acc:'Ich gehe zu Yusuf',goal:()=>'Stelle Wasserschreiber Yusuf am Basar zur Rede',to:()=>NP('yusuf'),wait:'Yusuf sitzt nahe dem Basar.',
  done:'*Yusuf wird bleich, als er das Siegel sieht.* Ich … ich hatte keine Wahl! Kadir, der Wüstenfuchs, hält meine Familie in seinem Lager im Nordosten. Er wollte Wasser, Fässer voller Wasser, jede Nacht. Ich habe den alten Kanal umgeleitet, damit es niemand merkt. Bitte … was hast du mit mir vor?',
  choices:[{l:'Ihn bei der Fürstin anklagen',f:()=>{S0().yus='accuse';fav(10);G.repAdd('saharim',5,'weil du einen Verräter gestellt hast');G.toast('Die Palastwache führt Yusuf ab.','#ffe0a0',true);}},
   {l:'Schweigen – gegen Bezahlung (Erpressung)',f:()=>{S0().yus='blackmail';P.gold+=150;G.toast('+150 Gold · Yusuf zahlt für dein Schweigen. Er wird dir noch nützlich sein … und das Wasserhaus holt sich das Geld über die Preise zurück.','#ffd54a',true);}},
   {l:'Ihn fliehen lassen',f:()=>{S0().yus='flee';fav(-5);G.repAdd('saharim',-3);G.toast('Yusuf verschwindet in der Nacht. Wohin, weiß niemand.','#ffe0a0',true);}}],
  gold:40,lore:'Der Wasserschreiber Yusuf hat Wasser an Kadir, den Wüstenfuchs, umgeleitet.'},
 {id:'kadir',cn:3,arc:'Die Karawane nach Norden',stn:'Der Wüstenfuchs',ch:'',gate:'sv6',kind:'fix',boss:'kadir',giver:'aldric',turnin:'aldric',where:'Fürstin Samira im Palast',
  give:()=>{const y=S0().yus;return (y==='accuse'?'Yusuf sitzt im Kerker und hat alles gestanden. ':y==='blackmail'?'Faris sagt, du hättest mit Yusuf gesprochen … und dann nichts. Seltsam. Nun gut. ':'Yusuf ist verschwunden. Bedauerlich. ')+`Kadir, der Wüstenfuchs, stiehlt unser Wasser und überfällt Karawanen. Morgen soll eine Karawane nach Norden aufbrechen – solange Kadir lebt, kommt sie nicht weit. Sein Lager liegt nordöstlich der Stadt in den Dünen. Bring mir seinen Kopf.`+((S0().fav||0)<0?' Allein. Rashan meint, du schaffst das. Ich bin gespannt.':' Meine Wachen sichern die Straße hinter dir.');},
  acc:'Ich jage den Wüstenfuchs',goal:()=>'Besiege Kadir, den Wüstenfuchs, in seinem Lager (nordöstlich von Sandfeste)',to:()=>tpS(KAD),wait:'Kadirs Lager liegt nordöstlich der Stadt in den Dünen. Folge dem goldenen ★.',ret:'Kehre zu Fürstin Samira zurück',
  found:'☠ Kadir, der Wüstenfuchs, ist gefallen! In seinem Zelt findest du leere Wasserfässer mit dem Zeichen des Wasserhauses.',
  done:'Der Wüstenfuchs ist tot. Auf seinen Kopf war ein Kopfgeld ausgesetzt – zweihundertfünfzig Gold. Es gehört dir. Was du damit machst, ist deine Sache.',
  choices:[{l:'Das Kopfgeld einstreichen (+250 Gold)',f:()=>{S0().bounty='keep';P.gold+=250;G.toast('+250 Gold','#ffd54a');}},
   {l:'Das Kopfgeld den Durstigen im Armenviertel spenden',f:()=>{S0().bounty='give';fav(5);G.repAdd('saharim',8,'weil du das Armenviertel mit Wasser versorgt hast');G.toast('Im Armenviertel spricht man deinen Namen mit Dankbarkeit.','#ffe0a0',true);}}],
  gold:80,items:L=>[genItem('chest',Math.max(4,L),2)],lore:'Der Spieler hat Kadir, den Wüstenfuchs, besiegt.'},
 {id:'gesandter',cn:3,arc:'Die Karawane nach Norden',stn:'Der Gesandte aus Aldmark',ch:'',gate:'sv7',kind:'talk',giver:'aldric',turnin:'edric',where:'Fürstin Samira im Palast',
  give:'Die Karawane ist aufgebrochen. Doch ein Reiter meldet Kampflärm am Nordbrunnen, an der Straße nach Norden: Ein Gesandter aus Aldmark wurde überfallen. Aldmark … sie schicken nie jemanden ohne Grund. Geh hin. Was du dort tust, überlasse ich dir.',
  acc:'Ich reite zum Nordbrunnen',goal:()=>'Finde den Gesandten aus Aldmark am Nordbrunnen (nördlich von Sandfeste)',to:()=>tpS(ENV),wait:'Der Nordbrunnen liegt nördlich der Stadt an der Straße.',
  done:'*Ein verwundeter Ritter in grünem Umhang lehnt an einem umgestürzten Karren, eine Ledertasche mit Siegeln an sich gepresst.* Bei den Göttern … ein Freund? Ich bin Ser Edric, Gesandter Fürst Aldrics. Räuber verfolgen mich, sie kommen zurück! Bitte – hilf mir, nach Sandfeste zu gelangen!',
  choices:[{l:'Ihn retten und die Räuber zurückschlagen',stay:1,f:()=>{S0().envoy='save';const e=npcById('edric');const L=Math.max(3,qd('sv7'));S0().wave=1;for(let i=0;i<6;i++){const a=i/6*6.283,k=mkMonster(i%3===2?'archer':i%3===1?'wolf':'bandit',L,e.x+Math.cos(a)*TILE*7,e.y+Math.sin(a)*TILE*7);k.sahWave=1;G.sahSkin(k,k.x,k.y);k.aggro=true;k.passive=false;if(!canMove(k.x,k.y,k.cr)){k.x=e.x+Math.cos(a)*TILE*3;k.y=e.y+Math.sin(a)*TILE*3;}G.mons.push(k);}G.toast('⚔ Die Räuber greifen an! Beschütze Ser Edric!','#ff8a65',true);}},
   {l:'Ihn zurücklassen – und seine Briefe lesen',f:()=>{S0().envoy='letters';fav(8);G.repAdd('aldmark',-10,'weil du ihren Gesandten im Stich gelassen hast');G.repAdd('saharim',5);G.toast('📜 Die Briefe: Aldmark bittet Saharim um ein Bündnis gegen die Aschenkrone … und Aldric fragt nach den „Drei Siegeln“.','#ffe0a0',true);}},
   {l:'Sich raushalten und weiterreiten',f:()=>{S0().envoy='none';G.repAdd('aldmark',-3);G.toast('Ser Edric schleppt sich allein in die Dünen davon.','#ffe0a0',true);}}],
  gold:60,lore:'Der Spieler traf Ser Edric, den Gesandten aus Aldmark, am Nordbrunnen.'},
 {id:'heimkehr',cn:3,arc:'Die Karawane nach Norden',stn:'Heimkehr nach Sandfeste',ch:'',gate:'sv8',kind:'talk',giver:'aldric',turnin:'aldric',where:'Fürstin Samira im Palast',
  give:()=>{const e=S0().envoy;return e==='save'?'Ein Gesandter Aldmarks, lebend in meinem Palast, weil du ihn gerettet hast. Das wird Rashan nicht gefallen. Erzähl mir, was er dir gesagt hat.':e==='letters'?'Du bringst mir Aldmarks Briefe … und ihren Boten ließest du in der Wüste. Kalt. Klug. Zeig her.':'Du kommst mit leeren Händen vom Nordbrunnen zurück. Nun. Manchmal ist Schweigen die klügste Wahl. Erzähl.';},
  acc:'Ich berichte',goal:()=>'Berichte Fürstin Samira im Palast',to:()=>NP('aldric'),wait:'Samira erwartet dich im Palast.',
  done:()=>{const s=S0(),f=s.fav||0;return (s.envoy==='letters'||s.envoy==='save'?'„Drei Siegel“ … Aldric weiß etwas, das wir nicht wissen. ':'')+'Die Brunnen sinken weiter, auch ohne Kadir. Faris sagt, das Wasser verschwinde nicht – es werde gezogen, tief unter dem Sand, nach Süden, zum Sandschlund. '+(f>=15?'Ich vertraue dir, Fremder. Mehr als meinem eigenen Bruder.':f<0?'Ich brauche dich. Das heißt nicht, dass ich dich mag.':'Ruh dich aus. Wir brauchen dich bald wieder.')+'\n\n(Ende von Kapitel 3. Die Geschichte von Saharim geht in der nächsten Version weiter.)';},
  btn:'Kapitel abschließen',gold:120,items:L=>[genItem('chest',Math.max(5,L),2)],rep:['saharim',6],lore:'Samira vermutet, dass das Wasser zum Sandschlund im Süden gezogen wird.'}];
// ===== v53: Saharim Kapitel 4–7 =====
Object.assign(QD,{sv9:[11,12,12],schk:[8,10,12],schk2:[12,14,16],sv10:[12,13,13],sv11:[14,15,15],szb:[16,17,18],sv12:[16,16,17],sv13:[18,19,19],grb:[20,21,22],sv14:[21,21,22],veyra:[22,23,24],sv15:[22,23,23],spy:[23,24,25],sv16:[24,24,25],sv17:[25,25,26],sv18:[25,26,26]});
const SCH=spot(622,906),SPY=spot(702,1038),VEYP=spot(VCX,VCY-58);G.SAHPOS.SCH=SCH;G.SAHPOS.SPY=SPY;
for(const [dx,dy,t] of [[-3,-2,T.TENT],[3,-2,T.TENT],[0,3,T.CRATE]]){const x=SCH.x+dx,y=SCH.y+dy;if(!isSolidT(tileAt(x,y))&&tileAt(x,y)!==T.WATER)map[y*W+x]=t;}
for(const [dx,dy,t] of [[-4,-2,T.TENT],[4,-3,T.TENT],[-3,4,T.TENT],[4,3,T.BARREL]]){const x=SPY.x+dx,y=SPY.y+dy;if(!isSolidT(tileAt(x,y))&&tileAt(x,y)!==T.WATER)map[y*W+x]=t;}
for(const [id,l] of [['schlund',15],['sonnengrab',19]]){const r=ROOMS.find(q=>q.id===id);if(r){r.sah=1;r.lvl=l;}}
DBOSS.schlund={abil:['slam','summon','quake'],minion:'golem',loot:[{k:'warhammer',name:'Hammer des Durstwächters',f:'melee',ufx:{stun:.15},d:'15 % Betäubung'},{t:'amulet',name:'Splitter-Amulett',f:'res'}]};
DBOSS.sonnengrab={abil:['combo','summon','volley'],minion:'mummy',loot:[{k:'halberd',name:'Sonnenspeer des Ramet',f:'melee',ufx:{burn:1},d:'setzt in Brand'},{set:'magier',s:'helm',name:'Krone des Sonnenkönigs',k:'crown',f:'spell'},{t:'ring',name:'Skarabäus der Morgenröte',f:'luck'}]};
BOSSES.veyra={n:'Lady Veyra, Stimme Morhavens',base:'necro',c:'#2a0a2a',r:19,lv:[20,26],b:'',fixed:1,lite:1,abil:['volley','summon','fire'],minion:'shadowhound',loot:[{k:'tome_storm',name:'Veyras Schattenbrevier',f:'spell',ufx:{crit:8},d:'+8 % Krit'},{t:'ring',name:'Rabenring von Morhaven',f:'crit'}]};
BOSSES.spymaster={n:'Schattenmeister Corvin',base:'legion',c:'#1a1020',r:19,lv:[21,27],b:'',fixed:1,lite:1,abil:['combo','summon','leap'],minion:'legarch',loot:[{k:'dagger',name:'Corvins Schattendolch',f:'melee',ufx:{poison:1,crit:5},d:'vergiftet, +5 % Krit'},{set:'waldlaeufer',s:'chest',name:'Mantel des Schattenmeisters',f:'spd'}]};
FIX.push({key:'spymaster',at:SPY,lv:()=>qd('spy'),cond:()=>stepIs('spione')&&P.macc&&!P.mflag});G.fixT.spymaster=0;
{const am=wpt(SCH.x+1,SCH.y+1);mkN({id:'amina',name:'Späherin Amina',short:'Amina',abs:1,tx:am[0],ty:am[1],look:{body:'#c8a050',skin:'#a8704a',hair:'#1a1210',dress:1,hood:'#8a6a3a'},vis:()=>P.main===30&&(P.ms||0)>=9&&(P.ms||0)<=10,persona:'Amina, Späherin der Fürstin von Saharim. Schnell, wortkarg, misstraut Städtern. Kennt die Steinöde und die Schluchten wie ihre Westentasche.',greet:['Leise. Hier unten hört der Sand mit.']});
 const vy=wpt(VCX+24,VCY+2);mkN({id:'veyra',name:'Lady Veyra',short:'Veyra',abs:1,tx:vy[0],ty:vy[1],lord:1,look:{body:'#2a0a2a',skin:'#e0d8e0',hair:'#0e0a08',dress:1,cape:'#5a0a14'},vis:()=>(P.main===30&&(P.ms||0)===13&&S0().morh!=='kill'&&S0().morh!=='refuse')||(S0().morh==='ally'&&(P.main>30||(P.ms||0)>13)),persona:'Lady Veyra, Gesandte des Schattenreichs Morhaven am Hof von Sandfeste. Kühl, höflich, gefährlich. Spricht in Andeutungen und Rätseln. Ihre Königin will die Tafel des Sonnenkönigs.',greet:['Die Wüste ist so … laut. Morhaven ist stiller.']});}
const RUL=()=>S0().samira==='dead'?'rashan':'aldric';G.sahRuler=RUL;
{const al=npcById('aldric');if(al)al.vis=()=>!(P.sah&&P.sah.samira==='dead');}
const W2=(kinds,L,cx,cy,n,nm)=>{for(let i=0;i<n;i++){const a=i/n*6.283,k=mkMonster(kinds[i%kinds.length],L,cx+Math.cos(a)*TILE*6,cy+Math.sin(a)*TILE*6);k.sahWave=1;k.aggro=true;k.passive=false;if(nm)k.name=nm[i%nm.length];if(!canMove(k.x,k.y,k.cr)){k.x=cx+Math.cos(a)*TILE*2.5;k.y=cy+Math.sin(a)*TILE*2.5;}G.mons.push(k);}S0().wave=1;};
const RN=()=>npcName(RUL());
// alter Abschluss von Kapitel 3 – jetzt geht es weiter
{const h=MSQ[30].find(q=>q.id==='heimkehr');const od=h.done;h.done=()=>od().replace(/\n\n\(Ende von Kapitel 3[^)]*\)/,'');}
MSQ[30].push(
 {id:'spur',cn:4,arc:'Der Sandschlund',stn:'Der Ruf des Wassers',ch:'',gate:'sv9',kind:'talk',giver:'aldric',turnin:'faris',where:'Fürstin Samira im Palast',
  give:'Faris hat etwas gefunden, das er nur dir zeigen will. Er sitzt seit Tagen über seinen Messstäben. Geh zu ihm.',acc:'Ich gehe zu Faris',goal:()=>'Sprich mit Brunnenmeister Faris am Basar',to:()=>NP('faris'),wait:'Faris wartet am großen Brunnen.',
  done:'*Faris legt drei Messstäbe in den Sand, alle zeigen nach Süden.* Das Wasser fließt nicht weg, es wird gezogen. Tief unter der Steinöde, in der großen Schlucht, die die Alten den Sandschlund nennen. Die Späherin der Fürstin, Amina, hat dort ein Lager aufgeschlagen. Sie wartet auf dich.',
  btn:'Ich reise zum Sandschlund',gold:90,lore:'Das Wasser Saharims wird zum Sandschlund in der Steinöde gezogen.'},
 {id:'schlucht',cn:4,arc:'Der Sandschlund',stn:'Die Wächter der Schlucht',ch:'',gate:'sv10',kind:'kill',giver:'faris',turnin:'amina',where:'Brunnenmeister Faris am Basar',types:['orc','golem','troll','minotaur','griffin','skeleton','skarcher','basilisk','sandwurm','scorpion','bat','zombie','werewolf','shadowhound'],get cnt(){return (S0().fav||0)<0?'schk2':'schk';},near:()=>SCH,rad:120,
  give:()=>`Aminas Lager liegt am Rand der großen Schlucht in der Steinöde, südlich der Dünen. Die Schlucht ist voller Bestien. `+((S0().fav||0)<0?`Samira schickt dir keine Wachen mit. Du musst ${qd('schk2')} der Biester allein erledigen.`:`Samira schickt dir zwei Wachen nach. Mit ihnen reichen ${qd('schk')} erlegte Bestien.`),
  acc:'Ich räume die Schlucht frei',goal:()=>`Erschlage Bestien rund um Aminas Lager am Sandschlund: ${P.lgN||0}/${qd(MSQ[30].find(q=>q.id==='schlucht').cnt)}`,to:()=>tpS(SCH),wait:'Aminas Lager liegt in der Steinöde, südlich der Dünen.',ret:'Sprich mit Späherin Amina im Lager',
  found:'⚔ Der Weg in die Schlucht ist frei! Sprich mit Späherin Amina.',
  done:'Gute Arbeit. Hör genau hin … dieses Rauschen. Das ist unser Wasser, Fremder, es läuft unter uns nach unten in die Höhle dort. Irgendetwas da drin trinkt es.',
  btn:'Ich steige in den Schlund',gold:110,items:L=>[genItem('chest',L,2)],lore:'Amina hat das Lager am Sandschlund gehalten.'},
 {id:'schlund',cn:4,arc:'Der Sandschlund',stn:'Im Sandschlund',ch:'',qitem:'Splitter des Durstkristalls',qic:'💠',gate:'sv11',kind:'dungeon',room:'schlund',giver:'amina',turnin:'aldric',where:'Späherin Amina am Sandschlund',base:'golem',add:'scorpion',lv:'szb',name:'Der Durstwächter',
  give:'Die Höhle dort unten. Ich gehe nicht mit, jemand muss das Lager halten. Was immer da unten trinkt … töte es.',acc:'Ich steige hinab',goal:()=>'Erkunde den Sandschlund (Höhle in der Schlucht)',to:()=>roomTo('schlund'),wait:'Die Höhle liegt unten in der Schlucht.',ret:()=>'Bring den Kristallsplitter zu '+RN()+' in den Palast',
  enter:'☠ Ein Kristall pulsiert im Dunkeln. Das Wasser kriecht die Wände hinauf, zu ihm hin …',found:'💠 Der Durstwächter zerfällt zu Sand. Vom pulsierenden Kristall bleibt nur ein Splitter. Das Rauschen wird leiser.',
  done:'*Samira hält den Splitter gegen das Licht. Er ist warm wie eine Hand.* In den Brunnen steigt das Wasser wieder, eine Handbreit. Aber das hier ist kein Wüstenstein. Bruder Idris im Wassertempel kennt die alten Schriften. Bring ihn zu ihm.',
  btn:'Splitter übergeben',gold:160,items:L=>[genItem('chest',L,2)],rep:['saharim',6],lore:'Der Spieler zerstörte den Durstkristall im Sandschlund; das Wasser steigt wieder etwas.'},
 {id:'gelehrter',cn:5,arc:'Das Grab des Sonnenkönigs',stn:'Die alten Schriften',ch:'',gate:'sv12',kind:'talk',giver:'aldric',turnin:'anselm',where:'Fürstin Samira im Palast',
  give:'Geh mit dem Splitter zu Wasserpriester Idris im Wassertempel. Er ist alt und redet viel, aber er weiß mehr als jeder in dieser Stadt.',acc:'Ich gehe zum Wassertempel',goal:()=>'Bring den Kristallsplitter zu Wasserpriester Idris im Wassertempel',to:()=>NP('anselm'),wait:'Der Wassertempel liegt südlich des Basars.',
  done:'*Idris wird blass.* Ein Durstkristall … Die Schriften sagen, dass König Ramet, der Sonnenkönig, vor tausend Jahren einen Dürrefürsten namens Azhur mit einem Siegel gebunden hat, einem von dreien. Ramets Grab liegt im Süden der Steinöde. Wenn dort noch etwas über das Siegel steht, müssen wir es wissen. Aber sei achtsam: Wer ein Königsgrab plündert, weckt die Toten.',
  btn:'Ich suche das Grab',gold:80,lore:'Idris erzählt von König Ramet, Azhur dem Dürrefürsten und den Drei Siegeln.'},
 {id:'grab',cn:5,arc:'Das Grab des Sonnenkönigs',stn:'Das Grab des Sonnenkönigs',ch:'',qitem:'Tafel des Sonnenkönigs',qic:'📜',gate:'sv13',kind:'dungeon',room:'sonnengrab',giver:'anselm',turnin:'anselm',where:'Wasserpriester Idris im Wassertempel',base:'mummy',add:'mummy',lv:'grb',name:'Der Sonnenwächter',
  give:'Das Grab des Sonnenkönigs liegt im Süden der Steinöde, eine kleine Pyramide aus gelbem Stein. In der Grabkammer sollte eine Tafel liegen. Bring sie mir. Und lass Ramet seinen Schatz.',
  acc:'Ich gehe zum Grab',goal:()=>'Hol die Tafel aus dem Grab des Sonnenkönigs (Süden der Steinöde)',to:()=>roomTo('sonnengrab'),wait:'Das Grab liegt im Süden der Steinöde.',ret:'Bring die Tafel zu Wasserpriester Idris',
  enter:'☠ Goldstaub rieselt von der Decke. Etwas Bandagiertes richtet sich im Sarkophag auf …',found:'📜 Der Sonnenwächter fällt. Hinter ihm liegt die steinerne Tafel – und ein Sarkophag voller Gold.',
  done:'*Idris streicht über die Tafel.* „Das zweite Siegel wurde aus Wasser und Sonne geschmiedet …“ Es steht alles hier! Sag mir nur eins, ehrlich: Hast du Ramets Grabschatz angerührt?',
  choices:[{l:'„Ich habe den Schatz liegen lassen.“',f:()=>{S0().loot=0;G.repAdd('saharim',4);G.toast('Idris nickt erleichtert. „Ramet wird ruhen.“','#ffe0a0',true);}},
   {l:'„Ich habe den Grabschatz mitgenommen.“ (+450 Gold)',f:()=>{S0().loot=1;P.gold+=450;G.toast('+450 Gold · Idris wird bleich: „Dann wandeln die Toten bald durch die Dünen …“','#ffb080',true);}}],
  gold:150,items:L=>[genItem('chest',L,2)],lore:'Die Tafel des Sonnenkönigs beschreibt das zweite Siegel, das Azhur band.'},
 {id:'gesandtin',cn:6,arc:'Schatten am Hof',stn:'Die Stimme Morhavens',ch:'',gate:'sv14',kind:'talk',giver:'aldric',turnin:'veyra',where:'Fürstin Samira im Palast',
  give:()=>(S0().loot?'Die Dünen sind voller wandelnder Toter, seit du in Ramets Grab warst. Darüber reden wir noch. ':'')+'Wir haben Besuch. Eine Gesandte aus Morhaven, Lady Veyra. Sie wartet im Palasthof und will mit dem sprechen, der die Tafel gefunden hat. Mit dir. Rashan traut ihr nicht, ich auch nicht. Hör sie an.',
  acc:'Ich höre sie an',goal:()=>'Sprich mit Lady Veyra im Palasthof',to:()=>NP('veyra'),wait:'Lady Veyra wartet im Palasthof.',
  done:'*Lady Veyra lächelt, ohne dass ihre Augen mitmachen.* Meine Königin bietet Saharim ein Bündnis an. Morhaven kennt Wege, Wasser aus Stein zu ziehen. Als Gegenleistung wünscht sie nur eine Abschrift eurer Tafel. Ein kleiner Preis für eine Stadt, die verdurstet, nicht wahr? *Hinter einer Säule fängst du Rashans Blick auf. Er fährt sich mit dem Daumen über die Kehle.*',
  choices:[{l:'Das Bündnis empfehlen',f:()=>{S0().morh='ally';fav(-5);G.repAdd('morhaven',25,'weil du ihr Bündnis unterstützt');G.toast('Veyra neigt den Kopf. Samira runzelt die Stirn, stimmt aber zu.','#ffe0a0',true);}},
   {l:'Das Bündnis ablehnen',f:()=>{S0().morh='refuse';fav(6);G.repAdd('morhaven',-10);G.toast('„Wie bedauerlich.“ Veyra reist noch am selben Abend ab.','#ffe0a0',true);}},
   {l:'Rashans Wink folgen: Veyra vor der Stadt abfangen',stay:1,f:()=>{S0().morh='kill';const px=(VEYP.x+.5)*TILE,py=(VEYP.y+.5)*TILE;const m=mkBoss('veyra',qd('veyra'),px,py);m.sahWave=1;m.aggro=true;G.mons.push(m);W2(['shadowhound','legion'],qd('veyra')-2,px,py,3);G.toast('☠ Veyra verlässt die Stadt durchs Nordtor. Fang sie dort ab!','#ff8a65',true);}}],
  gold:120,lore:'Lady Veyra aus Morhaven bot Saharim ein Bündnis gegen eine Abschrift der Tafel an.'},
 {id:'spione',cn:6,arc:'Schatten am Hof',stn:'Der Schattenmeister',ch:'',gate:'sv15',kind:'fix',boss:'spymaster',giver:'aldric',turnin:'aldric',where:'Fürstin Samira im Palast',
  give:()=>{const m=S0().morh;return (m==='kill'?'Veyra ist tot. Rashan nennt dich einen Helden, ich nenne es Mord in meinem Namen. Morhaven wird das nicht vergessen. ':m==='ally'?'Das Bündnis ist geschlossen. Und trotzdem: ':'Veyra ist abgereist. Doch ')+`Meine Leute haben ein Lager mit Spionen im Süden der Steinöde entdeckt. Ihr Anführer, ein gewisser Corvin, kauft Wachen und Diener in meinem Palast. Finde ihn und bring mir, was er bei sich trägt.`;},
  acc:'Ich jage den Schattenmeister',goal:()=>'Besiege Schattenmeister Corvin in seinem Lager (Süden der Steinöde)',to:()=>tpS(SPY),wait:'Das Spionagelager liegt im Süden der Steinöde.',ret:()=>'Kehre zu '+RN()+' zurück',
  found:'☠ Corvin ist gefallen. Bei ihm findest du eine Liste: Namen von Palastdienern … und ein Datum. Morgen Nacht.',
  done:'*Samira liest die Liste zweimal.* Morgen Nacht ist das Fest der Quellen. Der ganze Hof wird da sein. Wenn jemand zuschlagen will, dann dann. Ruh dich aus, Fremder. Morgen Nacht brauche ich dich.',
  btn:'Liste übergeben',gold:180,items:L=>[genItem('chest',L,3)],rep:['saharim',5],lore:'Corvins Liste verrät einen Anschlag am Fest der Quellen.'},
 {id:'warnung',cn:7,arc:'Die Nacht der Messer',stn:'Eine Warnung',ch:'',gate:'sv16',kind:'talk',get giver(){const s=S0();return s.nuri===1?'mia':s.yus==='blackmail'?'yusuf':'aldric';},turnin:'aldric',get where(){const s=S0();return s.nuri===1?'Nuri auf dem Basar':s.yus==='blackmail'?'Wasserschreiber Yusuf':'Fürstin Samira im Palast';},
  give:()=>{const s=S0();if(s.nuri===1)return '*Nuri zieht dich hinter einen Marktstand.* Du hast mir damals Wasser gegeben. Jetzt helfe ich dir! Ich hab gehört, wie zwei Männer in schwarzen Tüchern über die Fürstin geredet haben. Heute Nacht, wenn die Lampen am Palast angehen. Sie haben Messer!';if(s.yus==='blackmail')return '*Yusuf flüstert, ohne dich anzusehen.* Du wolltest, dass ich die Ohren offen halte. Heute Nacht kommen Meuchler in den Palast. Einer von ihnen hat beim Wasserhaus Wasser für zehn Männer gekauft. Ich habe dir nichts gesagt.';return 'Das Fest der Quellen beginnt heute Nacht. Halte dich im Palast bereit. Wenn Corvins Liste stimmt, wird es nicht ruhig bleiben.';},
  acc:'Zum Palast!',goal:()=>'Eile zu Fürstin Samira in den Palast',to:()=>NP('aldric'),wait:'Der Palast liegt im Osten der Stadt.',
  done:()=>S0().nuri===1||S0().yus==='blackmail'?'*Du stürmst in den Palasthof, als die ersten Lampen angehen. Samira sieht dich, dann die Schatten auf den Mauern.* Was …? Wachen!':'*Das Fest ist in vollem Gang. Musik, Lampen, Gelächter. Dann erlöschen die Lichter, und von den Mauern springen Schatten mit Messern.*',
  choices:[{l:'Samira mit deiner Klinge schützen!',stay:1,f:()=>{const s=S0();s.warned=(s.nuri===1||s.yus==='blackmail')?1:0;if(!s.warned){s.samira='dead';G.toast('☠ Ein Messer aus dem Dunkel trifft Samira, bevor du sie erreichst …','#ff8a65',true);}const al=npcById('aldric');W2(['bandit','bandit','archer','legion'],qd('sv17'),al.x,al.y+TILE*3,s.warned?5:7,['Meuchler','Meuchler','Meuchelschütze','Schattenklinge']);G.toast('⚔ Meuchler im Palast! Lass keinen an die Fürstin heran!','#ff8a65',true);}}],
  gold:0,lore:'Am Fest der Quellen griffen Meuchler den Palast an.'},
 {id:'morgen',cn:7,arc:'Die Nacht der Messer',stn:'Der Morgen danach',ch:'',gate:'sv18',kind:'talk',get giver(){return RUL();},get turnin(){return RUL();},get where(){return RUL()==='rashan'?'Prinz Rashan im Palast':'Fürstin Samira im Palast';},
  give:()=>{const s=S0();if(s.samira==='dead')return (s.jailed?'*Man zerrt dich aus dem Kerker. Rashan sitzt auf dem Diwan seiner Schwester.* ':'*Rashan sitzt auf dem Diwan seiner Schwester. Seine Hände sind sauber, seine Augen kalt.* ')+'Meine Schwester ist tot. Ich bin jetzt Herrscher von Saharim. Und ich habe Fragen.';return '*Samira hat einen Verband am Arm und Feuer in den Augen.* Du hast mir das Leben gerettet. Komm, wir müssen reden.';},
  acc:'Ich höre',goal:()=>'Sprich mit '+RN()+' im Palast',to:()=>NP(RUL()),wait:'Im Palast.',
  done:()=>{const s=S0(),dead=s.samira==='dead';return (dead?'Die Meuchler trugen Rabenringe. Morhaven. Oder jemand, der will, dass wir das glauben. Ich werde Saharim mit eiserner Hand halten. Du wirst mir dienen, wie du meiner Schwester gedient hast, oder du verlässt mein Reich. ':'Die Meuchler trugen Rabenringe. Morhaven … oder jemand, der will, dass wir das glauben. Rashan war beim Angriff nirgends zu sehen. Ich weiß nicht, wem ich noch trauen kann. Außer dir. ')+'Idris sagt, die Tafel spricht von Drei Siegeln. Eines davon hielt Azhur. Wenn es gebrochen ist, müssen wir herausfinden, wer es gebrochen hat und wie wir es neu schmieden.\n\n(Ende von Kapitel 7. Kapitel 8–10 folgen in der nächsten Version.)';},
  btn:'Kapitel abschließen',gold:260,items:L=>[genItem('chest',L,3)],rep:['saharim',6],lore:'Nach der Nacht der Messer suchen Saharims Herrscher nach den Drei Siegeln.'});
// Welle besiegt -> Schritt erledigt (Retten / Veyra / Meuchler)
{const _mt=G.mistTick;G.mistTick=dt=>{_mt&&_mt(dt);const s=P.sah;if(!s)return;
 if(s.wave&&!G.mons.some(m=>m.sahWave&&!m.dead)){s.wave=0;const st=curStep();if(st&&st.id==='gesandtin'){G.toast('✔ Veyra ist tot. Kehre zu Fürstin Samira zurück.','#ffd54a',true);finishStep(st);}else if(st&&st.id==='rettung'){G.repAdd(s.thr||'aldmark',25,'weil du sie in der Not verteidigt hast');G.toast('✔ Die Stadt ist gehalten!','#ffd54a',true);finishStep(st);}else if(st&&st.id==='warnung'){if(s.samira!=='dead'){s.samira='alive';G.toast('✔ Die Meuchler sind erledigt. Samira lebt!','#ffd54a',true);}else if((s.fav||0)<0){s.jailed=1;P.gold=Math.floor(P.gold*.8);G.toast('☠ Rashans Wachen geben dir die Schuld und werfen dich für eine Nacht in den Kerker – du verlierst ein Fünftel deines Goldes.','#ff8a65',true);}else G.toast('☠ Die Meuchler sind tot, doch Samira ist gefallen. Rashan übernimmt den Thron.','#ff8a65',true);finishStep(st);}}
 // Mumienfluch nach der Plünderung
 if(s.loot&&!G.room){s.plT=(s.plT||0)-dt;const di=G.dayInfo();if(s.plT<=0&&di.night&&biome(Math.floor(P.x/TILE),Math.floor(P.y/TILE))==='dune'){s.plT=35;if(G.mons.filter(m=>m.plague&&!m.dead).length<3){const a=Math.random()*6.283,m=mkMonster('mummy',Math.max(4,zoneLevel(Math.floor(P.x/TILE),Math.floor(P.y/TILE))+2),P.x+Math.cos(a)*TILE*12,P.y+Math.sin(a)*TILE*12);if(canMove(m.x,m.y,m.cr)){m.plague=1;m.name='Fluchmumie aus Ramets Grab';m.aggro=true;m.passive=false;G.mons.push(m);}}}}};}
// Ohne Warnung startet der Angriff sofort, mit Warnung hat man Zeit – Rashan-Dialoge
{const _ed=G.extraDialog;G.extraDialog=n=>{const s=S0();if(n.id==='rashan'&&s.samira==='dead'&&!mainDialog(n))return{t:pick(['Saharim gehört jetzt mir. Vergiss das nicht.','Meine Schwester war zu weich. Die Wüste verzeiht keine Schwäche.']),b:[]};if(n.id==='veyra'&&s.morh==='ally'&&!mainDialog(n))return{t:pick(['Morhaven hält seine Versprechen. Meistens.','Eure Brunnen werden nicht wieder versiegen … solange wir Freunde sind.']),b:[]};if(n.id==='anselm'&&s.loot&&!mainDialog(n))return{t:'Die Toten wandeln nachts durch die Dünen, seit Ramets Schatz fort ist. Ich bete, dass es endet.',b:[]};if(n.id==='amina'&&!mainDialog(n))return{t:pick(npcById('amina').greet),b:[]};return _ed?_ed(n):null;};}
G.SORD=MSQ[30].map(st=>st.id);

// ===== v54: Saharim Kapitel 8–10 =====
Object.assign(QD,{sv19:[27,28,28],sv20:[29,30,31],fk:[10,12,14],sv21:[33,34,34],fhb:[35,36,37],sv22:[38,39,40],kk:[12,14,16],sv23:[44,45,46],dhb:[47,48,49],sv24:[48,49,50],wk:[14,16,18],sv25:[54,55,56],flb:[57,58,59],sv26:[56,57,57],sv27:[57,58,58],rett:[57,58,59],sv28:[59,60,61],sv29:[61,62,63],hk:[14,16,18],sv30:[63,64,65],azhur:[66,67,68],sv31:[65,66,67]});
for(const [id,l] of [['shrine',34],['pyramid',46],['abbey',56]]){const r=ROOMS.find(q=>q.id===id);if(r)r.lvl=l;}
const AZH=spot(1006,1112);G.SAHPOS.AZH=AZH;
DBOSS.shrine=Object.assign({},DBOSS.shrine||{},{abil:['fire','summon','volley'],minion:'imp',loot:[{k:'tome_fire',name:'Glutsiegel-Folio',f:'spell',ufx:{burn:1},d:'setzt in Brand'},{t:'ring',name:'Ring der ersten Flamme',f:'dmg'}]});
DBOSS.pyramid=Object.assign({},DBOSS.pyramid||{},{abil:['combo','summon','volley'],minion:'mummy',loot:[{k:'scythe',name:'Sichel des Dürrehüters',f:'melee',ufx:{ls:.06},d:'6 % Lebensraub'},{t:'amulet',name:'Sanduhr-Amulett',f:'spd'}]});
DBOSS.abbey=Object.assign({},DBOSS.abbey||{},{abil:['volley','summon','sweep'],minion:'wraith',loot:[{k:'tome_frost',name:'Dornengebet',f:'spell',ufx:{slow:1},d:'verlangsamt Gegner'},{t:'ring',name:'Ring der Dornenmutter',f:'res'}]});
BOSSES.azhur={n:'Azhur, der Dürrefürst',base:'troll',c:'#b8955a',r:34,lv:[60,70],b:'',fixed:1,abil:['sweep','combo','summon','fire','volley'],minion:'sandwurm',loot:[{k:'greatsword',name:'Klinge der Verdorrten Sonne',f:'melee',ufx:{burn:1,crit:6},d:'setzt in Brand, +6 % Krit'},{k:'tome_storm',name:'Herz der Dürre',f:'spell',ufx:{ls:.06},d:'6 % Lebensraub'},{set:'ritter',s:'chest',name:'Harnisch des Dürrefürsten',f:'hp'},{t:'amulet',name:'Tropfen der letzten Quelle',f:'regen'}]};
FIX.push({key:'azhur',at:AZH,lv:()=>qd('azhur'),cond:()=>stepIs('azhur')&&P.macc&&!P.mflag});G.fixT.azhur=0;
{const _mb=G.sahBossName;G.sahBossName=(m,k)=>{_mb&&_mb(m,k);if(k==='azhur'){m.scale=(m.scale||1)*1.15;const s=S0();const a=(s.allyA?1:0)+(s.allyM?1:0);if(a){m.maxhp=m.hp=Math.round(m.maxhp*(1-.15*a));setTimeout(()=>G.toast(a>1?'⚔ Ritter aus Aldmark und Schatten aus Morhaven stürmen mit dir gegen Azhur!':s.allyA?'⚔ Die Ritter Aldmarks reiten an deiner Seite gegen Azhur!':'⚔ Die Schatten Morhavens kämpfen an deiner Seite gegen Azhur!','#ffe0a0',true),400);}}};}
const THR=()=>S0().thr||((REP().morhaven||0)>(REP().aldmark||0)?'morhaven':'aldmark');const THN=()=>THR()==='morhaven'?'oswin':'gerd';const THT=()=>THR()==='morhaven'?'Schwarzwall':'Glutwacht';
{const mh=MSQ[30].find(q=>q.id==='morgen');const od=mh.done;mh.done=()=>od().replace(/\n\n\(Ende von Kapitel 7[^)]*\)/,'');}
const n9=id=>MSQ[9].find(q=>q.id===id);
MSQ[30].push(
 {id:'siegel',cn:8,arc:'Die Drei Siegel',stn:'Die Tafel spricht',ch:'',get giver(){return RUL();},turnin:'anselm',gate:'sv19',kind:'talk',get where(){return RN()+' im Palast';},
  give:'Idris hat die Tafel des Sonnenkönigs entziffert. Geh zu ihm in den Wassertempel. Was er herausgefunden hat, entscheidet über das Schicksal von Saharim.',acc:'Ich gehe zu Idris',goal:()=>'Sprich mit Wasserpriester Idris im Wassertempel',to:()=>NP('anselm'),wait:'Der Wassertempel liegt südlich des Basars.',
  done:'*Idris breitet Skizzen aus.* Drei Siegel hielten drei Mächte: das Feuersiegel band den Drachen Ignarok, das Dürresiegel band Azhur, das Fluchsiegel band die Dornenmutter. Jemand hat alle drei gebrochen, um daraus eine Krone zu schmieden: die Aschenkrone. Das Feuersiegel liegt in einem Schrein in den Aschenbergen, nahe Glutwacht. Beginne dort. Wenn wir wissen, wie sie gebrochen wurden, wissen wir vielleicht, wie man sie heilt.',
  btn:'Ich reise zu den Siegeln',gold:300,lore:'Idris erklärt die Drei Siegel: Feuer (Ignarok), Dürre (Azhur), Fluch (Dornenmutter).'},
 {id:'feuer',cn:8,arc:'Die Drei Siegel',stn:'Glut über Glutwacht',ch:'',giver:'anselm',turnin:'gerd',gate:'sv20',kind:'kill',where:'Wasserpriester Idris im Wassertempel',types:['lavaslime','imp','salamander','wyrmling','knight','phoenix','golem','troll','skeleton','wraith'],cnt:'fk',near:()=>TP('glut',0,0),rad:140,
  give:()=>`Glutwacht ist ein Außenposten Aldmarks in den Aschenbergen, im Nordosten. Die Feuerwesen dort sind seit Wochen außer Rand und Band. Erschlage ${qd('fk')} von ihnen rund um Glutwacht und sprich dann mit Quartiermeister Gerd.`,
  acc:'Auf nach Glutwacht',goal:()=>`Erschlage Feuerwesen rund um Glutwacht: ${P.lgN||0}/${qd('fk')}`,to:()=>tpS(TP('glut',0,0)),wait:'Glutwacht liegt in den Aschenbergen im Nordosten.',ret:'Sprich mit Quartiermeister Gerd in Glutwacht',
  found:'🔥 Die Feuerwesen weichen zurück. Sprich mit Quartiermeister Gerd in Glutwacht.',
  done:'Ein Fremder aus dem Süden, der uns hilft? Seltsame Zeiten. Der alte Feuerschrein liegt östlich von hier. Seit die Asche fällt, kommt von dort ein Leuchten, und niemand, der hingegangen ist, kam zurück.',
  btn:'Ich gehe zum Schrein',gold:350,items:L=>[genItem('chest',L,3)],rep:['aldmark',6],lore:'Der Spieler half Glutwacht gegen die Feuerwesen.'},
 {id:'feuersiegel',cn:8,arc:'Die Drei Siegel',stn:'Das Feuersiegel',ch:'',qitem:'Scherbe des Feuersiegels',qic:'🔥',gate:'sv21',kind:'dungeon',room:'shrine',giver:'gerd',turnin:'anselm',where:'Quartiermeister Gerd in Glutwacht',base:'imp',add:'imp',lv:'fhb',name:'Hüter des Feuersiegels',
  give:'Der Feuerschrein liegt östlich von Glutwacht. Viel Glück. Du wirst es brauchen.',acc:'Ich betrete den Schrein',goal:()=>'Erkunde den Feuerschrein (östlich von Glutwacht)',to:()=>roomTo('shrine'),wait:'Der Schrein liegt östlich von Glutwacht.',ret:'Bring die Scherbe zu Wasserpriester Idris',
  enter:'☠ Auf dem Altar liegt ein zerbrochenes Siegel aus Glut. Etwas aus Flammen erhebt sich …',found:'🔥 Das Feuersiegel ist zerbrochen, sauber gespalten, wie mit einer Klinge. Du nimmst eine Scherbe mit.',
  done:'*Idris betrachtet die Scherbe.* Gespalten, nicht zersprungen. Jemand hat das mit Absicht getan, mit einem Werkzeug aus Nebel. Das Dürresiegel muss unter dem Grab des Sandkönigs in den Sengenden Dünen liegen, weit im Südosten, hinter dem kleinen Eichen⁠hain. Der Weg dorthin führt über die alten Karawanenstraßen.',
  btn:'Ich ziehe weiter',gold:400,items:L=>[genItem('weapon',L+1,3)],lore:'Das Feuersiegel wurde absichtlich gespalten.'},
 {id:'karawanenweg',cn:8,arc:'Die Drei Siegel',stn:'Die Straße nach Eichen⁠hain',ch:'',giver:'anselm',turnin:'samira',gate:'sv22',kind:'kill',where:'Wasserpriester Idris im Wassertempel',types:['scorpion','mummy','jackal','basilisk','sandwurm','harpy','werewolf','reaper','vampire','wolf','bear','boar','centaur','bandit','archer','griffin'],cnt:'kk',near:()=>TP('sand',0,0),rad:160,
  give:()=>`Die Karawanenstraße in den Südosten ist gefährlich geworden. Kämpf dich bis zum kleinen Eichen⁠hain durch, einer Grenzstadt Aldmarks. Erledige ${qd('kk')} Bestien rund um die Stadt, dann sprich mit Vogt Aldhelm. Er kennt die Sengenden Dünen.`,
  acc:'Auf nach Eichen⁠hain',goal:()=>`Erschlage Bestien rund um Eichen⁠hain im Südosten: ${P.lgN||0}/${qd('kk')}`,to:()=>tpS(TP('sand',0,0)),wait:'Eichen⁠hain liegt weit im Südosten.',ret:'Sprich mit Vogt Aldhelm in Eichen⁠hain',
  found:'⚔ Die Straße nach Eichen⁠hain ist frei. Sprich mit Vogt Aldhelm.',
  done:'Saharim schickt uns Hilfe? Da soll noch einer sagen, Wunder gibt es nicht. Das Grab des Sandkönigs liegt südöstlich von hier, eine riesige Pyramide. Nachts glüht es dort, und der Sand bewegt sich gegen den Wind. Geh nicht ohne Wasser.',
  btn:'Ich gehe zur Pyramide',gold:420,items:L=>[genItem('chest',L,3)],rep:['aldmark',5],lore:'Der Spieler hat die Straße nach Eichen⁠hain gesichert.'},
 {id:'duerresiegel',cn:8,arc:'Die Drei Siegel',stn:'Das Dürresiegel',ch:'',qitem:'Scherbe des Dürresiegels',qic:'⏳',gate:'sv23',kind:'dungeon',room:'pyramid',giver:'samira',turnin:'samira',where:'Vogt Aldhelm in Eichen⁠hain',base:'mummy',add:'scorpion',lv:'dhb',name:'Hüter des Dürresiegels',
  give:'Die Pyramide liegt südöstlich von Eichen⁠hain. Komm lebend zurück, Fremder.',acc:'Ich betrete die Pyramide',goal:()=>'Erkunde das Grab des Sandkönigs (südöstlich von Eichen⁠hain)',to:()=>roomTo('pyramid'),wait:'Die Pyramide liegt südöstlich von Eichen⁠hain.',ret:'Kehre zu Vogt Aldhelm zurück',
  enter:'☠ Die Luft ist so trocken, dass sie in der Kehle brennt. Etwas erhebt sich aus dem Staub …',found:'⏳ Das Dürresiegel ist leer. Was es band, ist fort. Im Staub: Fußspuren, die nach draußen führen, riesig.',
  done:'*Aldhelm starrt auf die Scherbe.* Leer? Dann wandelt dieses Ding schon irgendwo da draußen herum. Ich schicke einen Reiter nach Sandfeste. Und du … man sagt, das letzte Siegel liegt im Schattenwald, in der Ruine der alten Abtei.',
  btn:'Weiter zum letzten Siegel',gold:480,items:L=>[genItem('weapon',L+1,3)],rep:['aldmark',5],lore:'Das Dürresiegel ist leer – Azhur ist frei.'},
 {id:'wuestensturm',cn:8,arc:'Die Drei Siegel',stn:'Der Sturm in den Dünen',ch:'',giver:'samira',turnin:'samira',gate:'sv24',kind:'kill',where:'Vogt Aldhelm in Eichen⁠hain',types:['scorpion','mummy','jackal','basilisk','sandwurm','harpy','reaper','vampire','werewolf','banshee','shadowhound','necro'],cnt:'wk',near:()=>TP('sand',0,0),rad:220,
  give:()=>`Seit du in der Pyramide warst, kommen die Bestien aus der Wüste bis an unsere Mauern. Ich kann dich erst gehen lassen, wenn Eichen⁠hain sicher ist. Erschlage ${qd('wk')} von ihnen.`,
  acc:'Ich halte die Mauern',goal:()=>`Erschlage Wüstenbestien rund um Eichen⁠hain: ${P.lgN||0}/${qd('wk')}`,to:()=>null,wait:'Die Bestien streifen um Eichen⁠hain herum.',ret:'Kehre zu Vogt Aldhelm zurück',
  found:'⚔ Die Wüste wird still. Kehre zu Vogt Aldhelm zurück.',
  done:'Eichen⁠hain steht noch. Danke, Fremder. Die Abtei liegt im Südwesten, im Schattenwald, nahe Schwarzwall. Morhavens Land. Geh vorsichtig.',
  btn:'Zum Schattenwald',gold:520,items:L=>[genItem('chest',L,3)],rep:['aldmark',4],lore:'Der Spieler hat Eichen⁠hain gegen die Wüste verteidigt.'},
 {id:'fluchsiegel',cn:8,arc:'Die Drei Siegel',stn:'Das Fluchsiegel',ch:'',qitem:'Scherbe des Fluchsiegels',qic:'🥀',gate:'sv25',kind:'dungeon',room:'abbey',get giver(){return 'samira';},get turnin(){return RUL();},where:'Vogt Aldhelm in Eichen⁠hain',base:'wraith',add:'wraith',lv:'flb',name:'Hüter des Fluchsiegels',
  give:'Die Abteiruine liegt im Südwesten des Landes, im Schattenwald. Bring die Scherbe direkt nach Sandfeste, sobald du sie hast.',acc:'Ich gehe zur Abtei',goal:()=>'Erkunde die Ruine der Abtei im Schattenwald',to:()=>roomTo('abbey'),wait:'Die Abtei liegt im Schattenwald im Südwesten.',ret:()=>'Bring die drei Scherben zu '+RN()+' nach Sandfeste',
  enter:'☠ Dornen wachsen aus den Wänden. Ein Flüstern füllt die Ruine …',found:'🥀 Auch das Fluchsiegel ist gespalten. Du hast nun Scherben aller drei Siegel.',
  done:()=>(RUL()==='rashan'?'*Rashan wiegt die Scherben in der Hand.* ':'*Samira legt die drei Scherben nebeneinander.* ')+'Alle drei gebrochen. Und Boten aus allen Richtungen: Die Länder brennen, verdorren, verfaulen. Am schlimmsten trifft es '+THT()+'. Wenn '+THT()+' fällt, fällt das Reich dahinter. Ich höre mir deinen Rat an, bevor ich entscheide.',
  btn:'Rat geben',gold:600,items:L=>[genItem('weapon',L+1,4)],lore:'Alle drei Siegel sind gebrochen.'},
 {id:'bedroht',cn:8,arc:'Die Drei Siegel',stn:'Ein Reich in Not',ch:'',get giver(){return RUL();},get turnin(){return RUL();},gate:'sv26',kind:'talk',get where(){return RN()+' im Palast';},
  give:()=>{S0().thr=THR();return THT()+' wird belagert, von Kreaturen, die aus den gebrochenen Siegeln kommen. '+(THR()==='aldmark'?'Aldmark':'Morhaven')+' fleht um Hilfe. Was rätst du mir?';},acc:'Mein Rat lautet …',goal:()=>'Gib '+RN()+' deinen Rat',to:()=>NP(RUL()),wait:'Im Palast.',
  done:()=>'Sprich offen. Was tun wir mit '+THT()+'?',
  choices:[{l:'Hilfe schicken – ich selbst kämpfe für sie',f:()=>{const s=S0();s.big='help';if(s.thr==='morhaven')s.allyM=1;else s.allyA=1;G.toast('Du brichst sofort nach '+THT()+' auf.','#ffe0a0',true);}},
   {l:'Ihre Not ausnutzen und Tribut fordern (+1500 Gold)',f:()=>{const s=S0();s.big='exploit';P.gold+=1500;G.repAdd(s.thr,-30,'weil Saharim ihre Not ausgenutzt hat');G.repAdd('saharim',10);P.mdone=(P.mdone||[]).concat(['rettung']);G.toast('+1500 Gold · '+THT()+' zahlt – und wird es nie vergessen.','#ffd54a',true);}},
   {l:'Nur an Saharim denken und die Mauern verstärken',f:()=>{const s=S0();s.big='home';fav(5);G.repAdd(s.thr,-10);P.mdone=(P.mdone||[]).concat(['rettung']);G.toast('Saharim schließt seine Tore. '+THT()+' muss sich selbst helfen.','#ffe0a0',true);}}],
  gold:200,lore:'Der Spieler hat entschieden, wie Saharim einem bedrohten Reich begegnet.'},
 {id:'rettung',cn:8,arc:'Die Drei Siegel',stn:'Die Rettung',ch:'',get giver(){return RUL();},get turnin(){return THN();},gate:'sv27',kind:'talk',get where(){return RN()+' im Palast';},
  give:()=>'Dann geh. Reite nach '+THT()+' und halte die Stadt, bis die Kreaturen fliehen.',acc:'Ich reite los',goal:()=>'Reise nach '+THT()+' und sprich mit '+npcName(THN()),to:()=>NP(THN()),wait:()=>THT()+' wartet auf dich.',
  done:()=>THR()==='morhaven'?'*Köhler Oswin packt dich am Arm.* Du bist gekommen? Die Dornen kriechen über die Mauern, die Toten stehen auf! Hilf uns!':'*Gerd ist rußverschmiert.* Du bist zurück! Sie kommen aus der Glut, Dutzende! Halt die Stellung mit uns!',
  choices:[{l:'Die Stadt verteidigen!',stay:1,f:()=>{const n=npcById(THN());W2(THR()==='morhaven'?['wraith','pilzling','treant','shadowhound']:['imp','salamander','lavaslime','wyrmling'],qd('rett'),n.x,n.y+TILE*4,7);G.toast('⚔ Sie kommen! Verteidige '+THT()+'!','#ff8a65',true);}}],
  gold:700,items:L=>[genItem('chest',L,4)],lore:'Der Spieler hat ein bedrohtes Reich verteidigt.'},
 {id:'azhurruf',cn:9,arc:'Azhur',stn:'Der Dürrefürst erwacht',ch:'',get giver(){return RUL();},turnin:'faris',gate:'sv28',kind:'talk',get where(){return RN()+' im Palast';},
  give:()=>{const s=S0();return (s.big==='help'?'Man spricht in ganz Eldmar davon, wie du '+THT()+' gehalten hast. ':s.big==='exploit'?'Das Gold aus '+THT()+' füllt meine Truhen. Freunde haben wir dort keine mehr. ':'Unsere Mauern stehen. Ob die anderen noch stehen, weiß ich nicht. ')+'Jetzt kommt es zu uns: Die Brunnen sind über Nacht leer. Faris sagt, er hat so etwas noch nie gesehen. Geh zu ihm.';},
  acc:'Ich gehe zu Faris',goal:()=>'Sprich mit Brunnenmeister Faris am Basar',to:()=>NP('faris'),wait:'Faris steht am großen Brunnen.',
  done:'*Faris kniet am Brunnen, die Hände voller trockenem Sand.* Er ist da draußen, Fremder. Azhur. Ich spüre ihn. Er trinkt ganz Saharim leer, Brunnen um Brunnen. Er wandert durch die Sengenden Dünen im Südosten, und seine Diener schwärmen ihm voraus.',
  btn:'Ich stelle mich ihm',gold:500,lore:'Azhur trinkt die Brunnen Saharims leer.'},
 {id:'wuestenheer',cn:9,arc:'Azhur',stn:'Das Wüstenheer',ch:'',giver:'faris',turnin:'faris',gate:'sv29',kind:'kill',where:'Brunnenmeister Faris am Basar',types:['scorpion','mummy','jackal','basilisk','sandwurm','harpy','reaper','vampire','werewolf','banshee','shadowhound','necro','wolf','bear','boar','centaur','griffin'],cnt:'hk',near:()=>AZH,rad:230,
  give:()=>`Bevor du an Azhur herankommst, musst du durch sein Heer. Erschlage ${qd('hk')} seiner Diener in den Sengenden Dünen, dann zeigt er sich.`,
  acc:'Ich breche sein Heer',goal:()=>`Erschlage Azhurs Diener in den Sengenden Dünen: ${P.lgN||0}/${qd('hk')}`,to:()=>tpS(AZH),wait:'Azhurs Heer streift durch die Sengenden Dünen im Südosten.',ret:'Kehre zu Brunnenmeister Faris zurück',
  found:'⚔ Azhurs Heer wankt. Kehre zu Faris zurück.',
  done:'Gut. Jetzt ist er allein mit seinen Würmern. Er wartet im tiefen Süden der Dünen, wo der Sand glüht. Nimm alles Wasser mit, das du tragen kannst.',
  btn:'Zum Dürrefürsten',gold:600,items:L=>[genItem('chest',L,4)],lore:'Azhurs Heer ist zerschlagen.'},
 {id:'azhur',cn:9,arc:'Azhur',stn:'Der Dürrefürst',ch:'',gate:'sv30',kind:'fix',boss:'azhur',giver:'faris',get turnin(){return RUL();},where:'Brunnenmeister Faris am Basar',
  give:()=>{const s=S0(),a=[];if(s.allyA)a.push('die Ritter Aldmarks'+(s.envoy==='save'?' mit Ser Edric an der Spitze':''));if(s.allyM)a.push('die Schatten Morhavens');return 'Azhur wartet im tiefen Süden der Sengenden Dünen. '+(a.length?'Du bist nicht allein: '+a.join(' und ')+' reiten mit dir!':'Niemand wird dir beistehen. Du hast nur dich.');},
  acc:'Für Saharim!',goal:()=>'Besiege Azhur, den Dürrefürsten (Sengende Dünen, tiefer Süden)',to:()=>tpS(AZH),wait:'Azhur wartet im Süden der Sengenden Dünen.',ret:()=>'Kehre zu '+RN()+' nach Sandfeste zurück',
  found:'☠ AZHUR, DER DÜRREFÜRST, IST GEFALLEN! Aus dem Sand quillt Wasser, zum ersten Mal seit Jahrhunderten.',
  done:()=>(RUL()==='rashan'?'*Rashan steht am vollen Brunnen und sagt lange nichts.* Du hast getan, was meine Schwester von dir erhofft hat. Ich … danke dir.':'*Samira lacht, zum ersten Mal, seit du sie kennst.* Die Brunnen laufen über! Die Kinder spielen im Wasser!')+' Doch Idris sagt: Wer die Siegel gebrochen hat, trägt die Aschenkrone. Kaiser Valdrik. Er ist in den Nebellanden im fernen Osten.',
  btn:'Ich ende, was er begann',gold:1200,items:L=>[genItem('weapon',qd('azhur'),5,{name:'Wasserbringer',kind:'sword',f:'melee'})],rep:['saharim',15],lore:'Azhur, der Dürrefürst, ist besiegt; das Wasser kehrt zurück.'},
 Object.assign({},n9('n1'),{qitem:null,where:'Sandfeste',give:'Die Nebellande liegen ganz im Osten, hinter dem Finsterwald. Wächterin Runa in Nebelwacht kämpft dort gegen Valdriks Kreaturen. Geh zu ihr. Saharim wird nie vergessen, was du getan hast.',done:'Ein Kämpfer aus dem Süden, der den Dürrefürsten erschlagen hat? Davon hat man selbst hier gehört. Valdrik ist hier. Er hat die Sucher geweckt, Wesen aus dem Nebel, und baut seine Zitadelle im Süden der Nebellande. Wir halten kaum noch stand.',lore:'Der Spieler ist in Nebelwacht angekommen.'}),
 Object.assign({},n9('n2')),
 Object.assign({},n9('n3'),{done:'Valdriks Siegel im Nest der Königin. Er hat sie gezüchtet! Jetzt ist er allein mit seiner Nebelgarde. Seine Zitadelle liegt im Süden. Beende das, für Eldmar und für Saharim.',btn:'Für Saharim!'}),
 Object.assign({},n9('n4'),{give:'Die Nebelzitadelle liegt im Süden der Nebellande. Brich durch die Nebelgarde und stelle Kaiser Valdrik. Danach kehr heim nach Sandfeste.',ret:()=>'Kehre zu '+RN()+' nach Sandfeste zurück',found:'👑 KAISER VALDRIK IST GEFALLEN! Die Aschenkrone zerbricht. Kehre heim nach Sandfeste.',
  done:()=>{const s=S0();return (RUL()==='rashan'?'*Rashan erhebt sich vom Diwan, als du eintrittst.* ':'*Samira kommt dir im Hof entgegen.* ')+'Die Aschenkrone ist zerbrochen, die Siegel sind frei von ihm. Saharim hat wieder Wasser. '+(s.big==='help'?THT()+' nennt dich einen Freund. ':s.big==='exploit'?THT()+' nennt dich einen Erpresser, aber Saharim ist reich. ':'')+(s.nuri===1?'Und Nuri hat allen erzählt, dass der Wassermann gewinnt. ':'')+'Du kamst als Fremder aus dem Sand. Du bleibst als Held von Saharim.';},
  btn:'Es war mir eine Ehre',after:()=>{S0().done=1;setTimeout(()=>{try{G.ui&&G.ui.cutscene&&G.ui.cutscene('outro_s');}catch(e){}},400);},lore:'Kaiser Valdrik ist besiegt, die Aschenkrone zerbrochen.'})
);
{const q1=MSQ[30].find(q=>q.id==='n1'),q4=MSQ[30].find(q=>q.id==='n4');Object.defineProperty(q1,'giver',{get:()=>RUL(),configurable:true});Object.defineProperty(q4,'turnin',{get:()=>RUL(),configurable:true});}
{const _ob=G.objective;G.objective=function(){if(P.main===31&&P.sah&&P.sah.done)return{t:'Die Geschichte von Saharim ist erzählt. Erkunde Eldmar, jage Bosse und finde alle Geheimnisse!',to:null};return _ob();};const _ch=G.chapter;G.chapter=()=>P.main===31&&P.sah&&P.sah.done?'Epilog':_ch();}
{const _ed=G.extraDialog;G.extraDialog=n=>{const s=S0();if(s.done&&(n.id==='aldric'||n.id==='rashan')&&!mainDialog(n))return{t:'Sandfeste steht für immer in deiner Schuld, Held von Saharim. Die Tore meines Palastes stehen dir offen.',b:[]};if(n.id==='faris'&&(P.main>30||(P.ms||0)>MSQ[30].findIndex(q=>q.id==='azhur'))&&!mainDialog(n))return{t:'Hörst du das? Der Brunnen singt wieder. Ich hätte nicht gedacht, dass ich das noch erlebe.',b:[]};return _ed?_ed(n):null;};}

G.SORD=MSQ[30].map(st=>st.id);
for(const st of MSQ[30])st.ch=`Kapitel ${st.cn}: ${st.arc} · ${st.stn}`;
G.enterRoomT=r=>enterRoom(r);G.SORD=MSQ[30].map(st=>st.id);MSQ[30].forEach(st=>{if(st.qitem)STACK['q_'+st.id]={name:st.qitem,type:'quest',ic:st.qic||'📜',desc:'Quest-Gegenstand für die Hauptgeschichte.',sell:0,qitem:1};});
// Rettungs-Welle am Nordbrunnen + Ereignisse
{const _mt=G.mistTick;G.mistTick=dt=>{_mt&&_mt(dt);const s=P.sah;if(!s||!s.wave||!stepIs('gesandter'))return;if(!G.mons.some(m=>m.sahWave&&!m.dead)){s.wave=0;P.mflag=1;G.toast('✔ Die Räuber sind geflohen. Sprich mit Ser Edric.','#ffd54a',true);}};}
// Nach der Rettung: der Gesandte dankt, dann weiter zur Fürstin
{const st=MSQ[30].find(q=>q.id==='gesandter');st.dlg=(n,B)=>{const s=S0();if(n.id!=='edric'||s.envoy!=='save')return null;if(s.wave)return{t:'Sie kommen! Halt sie auf!',b:[]};return{t:'Du hast mir das Leben gerettet. Aldmark vergisst so etwas nicht. Nimm diesen Ring – und bring mich zu deiner Fürstin. Ich habe Briefe, die nur sie lesen darf.',b:[B('Auf nach Sandfeste',()=>{s.edricOk=1;G.repAdd('aldmark',15,'weil du ihren Gesandten gerettet hast');give(genItem('ring',Math.max(3,P.level),2,{name:'Ring der Silberwacht'}));finishStep(st);},1)]};};}
// Kleine Entscheidung: Nuri bittet um Wasser · Standardsätze der Saharim-Figuren
{const _ed=G.extraDialog;G.extraDialog=n=>{const s=S0(),B=(l,f,c)=>({l,f,c});
 if(n.id==='mia'&&P.main===30&&(P.ms||0)>=2&&s.nuri==null)return{t:'*Ein kleines Mädchen mit rissigen Lippen zupft an deinem Ärmel.* Hast du … hast du einen Schluck Wasser? Nur einen. Die Rationen im Armenviertel reichen nicht mehr.',b:[
  B(countItem('potion')>0?'Ihr deinen Heiltrank geben':'Ihr einen Krug Wasser kaufen (10 Gold)',()=>{if(countItem('potion')>0)removeItem('potion',1);else if(P.gold>=10)P.gold-=10;else{G.toast('Du hast nichts, was du ihr geben könntest.','#ff8a80');return;}s.nuri=1;G.repAdd('saharim',2);G.toast('Nuri strahlt dich an. „Ich vergesse das nie!“','#ffe0a0',true);},1),
  B('„Ich habe selbst kaum genug.“',()=>{s.nuri=-1;G.toast('Nuri senkt den Blick und verschwindet in der Menge.','#ccc');},1)]};
 if(n.id==='mia'&&s.nuri===1)return{t:pick(['Du bist der Wassermann! Ich hab allen von dir erzählt.','Weißt du, was ich nachts höre? Unter dem Sand rauscht es. Wie ein Fluss, der wegläuft.']),b:[]};
 if(n.id==='yusuf'&&s.yus==='blackmail')return{t:pick(['*flüstert* Ich halte die Ohren offen – für dich. Wie vereinbart.','Die Preise? Nicht meine Schuld. Das Wasserhaus braucht das Geld … du weißt schon, wofür.']),b:[]};
 if(n.id==='rashan')return{t:(s.fav||0)<0?pick(['Du bist noch hier? Erstaunlich.','Meine Schwester hält dich für nützlich. Ich halte dich für überflüssig.']):pick(['Samira vertraut zu leicht. Ich nicht.','Saharim braucht keine Fremden. Saharim braucht Wasser.']),b:[]};
 const r=_ed?_ed(n):null;if(r)return r;
 if(n.id==='aldric'&&!mainDialog(n))return{t:P.main>30?'Die Brunnen sinken weiter. Bald brauche ich dich wieder, Fremder.':'Saharim braucht Wasser, nicht Worte.',b:[]};
 if(n.id==='faris'&&!mainDialog(n))return{t:pick(npcById('faris').greet),b:[]};
 return null;};}
// Preise steigen nach der Erpressung (nur in Sandfeste)
{const inCity=()=>vDist(P.x,P.y)<RV+2||(G.room&&G.room.b&&G.room.b.sah);const hi=()=>P.sah&&P.sah.yus==='blackmail'&&inCity();const _bp=G.buyPrice,_pw=G.priceWhy;G.buyPrice=(id,n)=>Math.max(1,Math.round(_bp(id,n)*(hi()?1.1:1)));G.priceWhy=id=>{const w=_pw(id);return hi()?[w,'Wasserhaus verlangt mehr'].filter(Boolean).join(' · '):w;};}
// Quest-Texte und Ziele in Saharim-Namen
{const _ob=G.objective;G.objective=function(){const o=_ob();if(o&&o.t)o.t=G.wtx(o.t);return o;};const _ql=G.questLog;G.questLog=function(){const o=_ql();if(o.main){o.main.t=G.wtx(o.main.t);}for(const q of o.side){q.t=G.wtx(q.t);q.n=G.wtx(q.n);if(q.info)q.info=G.wtx(q.info);}o.done=o.done.map(G.wtx);return o;};
 const _co=G.chatOpts;if(_co)G.chatOpts=n=>{const r=_co(n);if(Array.isArray(r))r.forEach(o=>{if(o&&o.t)o.t=G.wtx(o.t);});return r;};
 const _sc=G.storyContext;G.storyContext=function(){const s=S0(),l=[];for(const st of MSQ[30])if(pastStep(st.id)&&st.lore)l.push(st.lore);if(s.yus)l.push({accuse:'Yusuf wurde angeklagt und sitzt im Kerker.',blackmail:'Der Spieler erpresst Yusuf heimlich.',flee:'Yusuf ist geflohen.'}[s.yus]);if(s.envoy)l.push({save:'Der Spieler hat Ser Edric aus Aldmark gerettet.',letters:'Der Spieler hat Ser Edric zurückgelassen und Aldmarks Briefe gelesen.',none:'Der Spieler hielt sich beim Gesandten aus Aldmark heraus.'}[s.envoy]);l.push((s.fav||0)>=10?'Fürstin Samira schätzt den Spieler.':(s.fav||0)<0?'Fürstin Samira mag den Spieler nicht.':'Fürstin Samira ist dem Spieler gegenüber neutral.');const o=G.objective();return `${G.chapter()}. Aktuelles Ziel: ${o.t}. Spielerstufe ${P.level}. `+l.join(' ');};}
// Neues Spiel in Saharim beginnt mit Kapitel 1
{const _ng=G.newGame;G.newGame=function(d){_ng(d);if(P.realm==='saharim'){P.main=30;P.ms=0;P.macc=false;P.mflag=0;P.sah={fav:0,q:53};}};}
{const _ld=G.load;G.load=function(){const ok=_ld();if(ok&&P.realm==='saharim'){if(!P.sah)P.sah={fav:0};if(P.main===31&&!(P.sah.q>=53)){P.main=30;P.ms=MSQ[30].findIndex(q=>q.id==='spur');P.macc=false;P.mflag=0;P.lgN=0;}P.sah.q=53;}return ok;};}
}else if(MOR){
// ===================== v57: Schattenreich Morhaven – Weltwechsel, Schwarzmoor, Geschichte =====================
// --- Gestalt der vertrauten Tiere im Schwarzmoor (gleiche Art, damit alle Quests erfüllbar bleiben) ---
const MRSK={rabbit:['Grabhase','#6a6058'],rat:['Pestratte','#4a3e36'],boar:['Dornkeiler','#3a2a26'],fox:['Aschfuchs','#6a6060'],wolf:['Nachtwolf','#34343e'],kobold:['Grabkobold','#5a6a4a'],trapper:['Grabkobold-Fallensteller','#4a5a3a'],wasp:['Leichenfliege','#3a4a2a'],thornvine:['Blutdorn','#4a2a2a'],bandit:['Galgenstrick','#3a2e2e'],archer:['Krähenschütze','#2e2a30'],spider:['Grabspinne','#2a2428'],bear:['Moderbär','#3a3026']};
const MRSKB={fenris:'Nachtwolf Graumaul',keiler:'Dornkeiler Schwarzborst'};
const inMorLand=(x,y)=>{if(x>=WW*TILE)return !!(G.room&&G.room.mor);return biome(Math.floor(x/TILE),Math.floor(y/TILE))==='heath';};
G.morSkin=(m,x,y)=>{if(!(inMorLand(x,y)||m.morWave))return;const r=MRSK[m.type];if(!r)return;m.name=(m.cor?'Verfluchter ':'')+r[0];m.c=r[1];};
G.sahBossName=(m,k)=>{if(MRSKB[k]&&inMorLand(m.x,m.y))m.name=MRSKB[k];};
// neue Bewohner der Schwarzmoor
MT.aaskraehe={n:'Aaskrähe',c:'#1c1a20',r:12,spd:170,hp:.55,dmg:.8,xp:1,lv:[2,16],shape:'vulture',fly:1,sk:['leap'],b:'m',only:['heath'],lg:'beast'};
MT.grabghul={n:'Grabghul',c:'#3a3a30',skin:'#8a8a78',r:12,spd:74,sk:['grab'],zombie:1,hp:1.3,dmg:1.05,xp:1.2,lv:[3,18],shape:'hum',wpn:'none',b:'m',only:['heath'],lg:'undead'};
MT.irrlicht={n:'Irrlicht',c:'#9fe8a8',r:10,spd:140,sk:['blink'],hp:.6,dmg:.9,xp:1.1,lv:[4,18],shape:'ghost',night:1,b:'m',only:['heath'],lg:'spirit'};
// --- Namen: Schwarzwall (Hauptstadt) und das kleine Eichenhain im Südwesten ---
const VREN={mara:['Pestärztin Edda','Edda',1],aldric:['Königin Morwenna','Morwenna',1],hilda:['Schmied Grimm','Grimm'],bernd:['Bäcker Vitus','Vitus'],otto:['Wache Ruprecht','Ruprecht'],greta:['Hehlerin Agathe','Agathe',1],konrad:['Dornengardist Kain','Kain'],lukas:['Spielmann Elias','Elias'],anselm:['Rabenpriester Malachias','Malachias'],mia:['Waise Lene','Lene',1],jorg:['Bauer Gerwin','Gerwin'],hedwig:['Kräuterweib Hedda','Hedda',1],berta:['Witwe Ottilie','Ottilie',1],holger:['Sargtischler Holm','Holm'],wirt:['Wirt Bastian','Bastian'],wache_burg:['Dornengardist Veit','Veit'],linde:['Gärtnerin Mechthild','Mechthild',1],isolde:['Kopfgeldmeisterin Ravenna','Ravenna',1],edwin:['Kartograph Silas','Silas'],matthes:['Stallmeister Rappold','Rappold'],flora:['Grabgärtnerin Ilse','Ilse',1],baldur:['Baumeister Gernot','Gernot'],wenda:['Giftmischerin Wanda','Wanda',1],wache_s1:['Dornengardist Lorenz','Lorenz'],wache_s2:['Dornengardist Hagen','Hagen']};
const TREN={wilma:['Magd Wilma','Wilma'],rike:['Händlerin Rike','Rike'],jost:['Bettler Jost','Jost'],oswin:['Köhler Oswin','Oswin'],ella:['Ella','Ella']};
const WT=[['Burg Eichenhain','Dornenburg'],['Schloss Eichenhain','Dornenburg'],['Sonnenwiesen','Schwarzmoor'],['Eichenhain','Schwarzwall'],['der Fürst','die Königin'],['Der Fürst','Die Königin'],['den Fürsten','die Königin'],['dem Fürsten','der Königin'],['des Fürsten','der Königin'],['Riesenratten','Pestratten'],['Riesenratte','Pestratte'],['Wildschweinen','Dornkeilern'],['Wildschweine','Dornkeiler'],['Wildschwein','Dornkeiler'],['Wilde Keiler','Wilde Dornkeiler'],['Keiler','Dornkeiler'],['Füchse','Aschfüchse'],['Fuchs','Aschfuchs'],['Wölfen','Nachtwölfen'],['Wölfe','Nachtwölfe'],['auf der Wiese','im Moor'],['auf die Wiese','ins Moor'],['der Wiese','dem Moor'],['die Wiese','das Moor'],['Die Wiese','Das Moor'],['Wiesen','Moore'],['Wiese','Moor'],['Feldhasen','Grabhasen'],['Kobolde','Grabkobolde'],['Kapelle','Rabenkapelle'],['Taverne','Schenke']];
for(const id in VREN){const n=npcById(id);if(!n)continue;WT.push([n.name,VREN[id][0]]);if(n.short&&n.short!==VREN[id][1])WT.push([n.short,VREN[id][1]]);}
WT.sort((a,b)=>b[0].length-a[0].length);const WM={};for(const [a,b] of WT)WM[a]=b;
const esc=s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');const WRX=new RegExp('(?<![A-Za-zÄÖÜäöüß])('+WT.map(w=>esc(w[0])).join('|')+')(?=s?(?![A-Za-zÄÖÜäöüß]))','g');
G.wtx=s=>typeof s==='string'?s.replace(WRX,k=>WM[k]||k):s;for(const k in MRSK)RSK_G[k]=MRSK[k][0];if(STACK.m_boar)STACK.m_boar.name='Dornkeilerhauer';
const SKN=['#e8d8c8','#d8c4b0','#f0e0d0','#c8b4a0','#e0ccb8'],ROBE=['#2a2a32','#3a2e34','#2e3430','#4a3a3a','#1e1e26','#3a3440','#2a2e3a'];
let ki=0;for(const n of NPCS){const V=VREN[n.id],Tn=TREN[n.id];if(V){n.name=V[0];n.short=V[1];if(n.look&&!/gunnar|fortunato|kasimir|bella/.test(n.id)){n.look=Object.assign({},n.look,{skin:SKN[ki%SKN.length]});if(!n.look.helm&&!n.look.crown)n.look.body=ROBE[ki%ROBE.length];ki++;}n._l3=null;}
 if(Tn){n.name=Tn[0];n.short=Tn[1];n.persona='Bewohner von Eichen⁠hain, der kleinen Grenzstadt Aldmarks im Südwesten. Misstrauisch gegenüber allen, die aus Schwarzwall kommen.';n._l3=null;}
 if(n.persona&&!Tn)n.persona=G.wtx(n.persona)+(V?' Lebt in Schwarzwall, der düsteren Hauptstadt des Schattenreichs Morhaven – einer Steinstadt mit Galgenplatz, Rabenkapelle und der Dornenburg von Königin Morwenna.':'');if(n.greet&&!Tn)n.greet=n.greet.map(g=>G.wtx(g));}
{const al=npcById('aldric');if(al){al.look=Object.assign({},al.look,{dress:1,hair:'#0a0808',body:'#1a1018',cape:'#5a0a14',crown:1,skin:'#efe4dc'});al.persona='Königin Morwenna von Morhaven. Bleich, schön, leise und tödlich. Sie spricht nie laut, weil niemand es wagt, sie zu unterbrechen. Sie glaubt, dass nur Angst ein Reich zusammenhält, und will um jeden Preis ewig herrschen. Sie belohnt Treue großzügig und bestraft Verrat grausam.';}
 const ma=npcById('mara');if(ma)ma.persona='Pestärztin Edda aus Schwarzwall. Trägt die Schnabelmaske, spricht trocken und schwarzhumorig. Sie schnitt den Spieler vom Galgen, als die Raben schon kamen, weil sie spürte, dass er noch atmete. Sie hasst die Königin heimlich.';
 const an=npcById('anselm');if(an)an.persona='Rabenpriester Malachias, Hüter der Rabenkapelle von Schwarzwall. Alt, blind auf einem Auge, flüstert mit seinen Raben. Er kennt die Geheimnisse der Toten und fürchtet, was die Königin mit ihnen vorhat.';}
{const MPER={"hilda": ["Schmied Grimm, breitschultrig, wortkarg, Ruß im Bart. Schmiedet Klingen aus Moorerz, das er selbst aus dem Torf sticht, und schwört, dass Moorstahl nie rostet. Er hasst die Dornengarde, weil sie ihm die besten Klingen ohne Bezahlung abnimmt. Kennt sich mit Waffen aus: Speere halten Moorleichen auf Abstand, Armbrüste durchschlagen Rüstungen. Lebt in Schwarzwall, der Hauptstadt des Schattenreichs Morhaven: ein steinerner Kern mit Galgenplatz und Rabenkapelle, drumherum Pfahlhäuser und Holzstege über dem Moorwasser, im Norden die schwarze Dornenburg auf einer Insel im Moorsee, nur über eine lange Brücke erreichbar.", ["Moorerz. Rostet nie. Fast nie.", "Klinge oder Ärger? Ich hab beides.", "Die Esse ist das einzig Warme in dieser Stadt."]], "bernd": ["Bäcker Vitus, hager und blass für einen Bäcker. Backt dunkles Torfbrot und Wollgras-Fladen, weil Weizen im Moor kaum wächst. Erzählt flüsternd Schauergeschichten aus dem Nebel und lacht dann nervös. Er weiß, dass Saat nur auf den trockenen Torfinseln gedeiht. Lebt in Schwarzwall, der Hauptstadt des Schattenreichs Morhaven: ein steinerner Kern mit Galgenplatz und Rabenkapelle, drumherum Pfahlhäuser und Holzstege über dem Moorwasser, im Norden die schwarze Dornenburg auf einer Insel im Moorsee, nur über eine lange Brücke erreichbar.", ["Torfbrot, frisch aus dem Ofen. Schmeckt nach Erde – im Guten.", "Hast du den Nebel heute Nacht gesehen? Der hatte Augen.", "Kauf was, solange ich noch Mehl habe."]], "otto": ["Wache Ruprecht, steht seit zwanzig Jahren am selben Steg und hat Angst vor dem Wasser, weil er nicht schwimmen kann. Er hasst Moorleichen und schwört, dass eine ihn einmal am Knöchel gepackt hat. Lebt in Schwarzwall, der Hauptstadt des Schattenreichs Morhaven: ein steinerner Kern mit Galgenplatz und Rabenkapelle, drumherum Pfahlhäuser und Holzstege über dem Moorwasser, im Norden die schwarze Dornenburg auf einer Insel im Moorsee, nur über eine lange Brücke erreichbar.", ["Bleib auf den Stegen. Was unten ist, bleibt unten.", "Ruhig heute. Zu ruhig für Schwarzwall.", "Die Irrlichter? Nicht hinsehen. Niemals hinsehen."]], "greta": ["Hehlerin Agathe, freundliches Lächeln, kalte Augen. Handelt mit allem, was aus dem Moor gezogen wird, und fragt nie, wem es gehörte. Kennt jeden Schmuggelpfad durch das Schilf. Lebt in Schwarzwall, der Hauptstadt des Schattenreichs Morhaven: ein steinerner Kern mit Galgenplatz und Rabenkapelle, drumherum Pfahlhäuser und Holzstege über dem Moorwasser, im Norden die schwarze Dornenburg auf einer Insel im Moorsee, nur über eine lange Brücke erreichbar.", ["Alles hat seinen Preis. Auch Schweigen.", "Frisch aus dem Moor. Der Vorbesitzer braucht es nicht mehr.", "Ich hab nichts gesehen. Du auch nicht."]], "konrad": ["Dornengardist Kain, jung, ehrgeizig und der Königin blind ergeben. Trägt die schwarze Dornenrüstung mit Stolz und verachtet alle, die über die Königin flüstern. Lebt in Schwarzwall, der Hauptstadt des Schattenreichs Morhaven: ein steinerner Kern mit Galgenplatz und Rabenkapelle, drumherum Pfahlhäuser und Holzstege über dem Moorwasser, im Norden die schwarze Dornenburg auf einer Insel im Moorsee, nur über eine lange Brücke erreichbar.", ["Für die Königin. Immer.", "Halt dich von der Brücke fern, wenn du keinen Grund hast.", "Man flüstert nicht über Königin Morwenna."]], "lukas": ["Spielmann Elias, spielt traurige Moorballaden auf einer verstimmten Laute. Sammelt Geschichten über die Ertrunkenen und glaubt, dass Lieder die Toten ruhig halten. Lebt in Schwarzwall, der Hauptstadt des Schattenreichs Morhaven: ein steinerner Kern mit Galgenplatz und Rabenkapelle, drumherum Pfahlhäuser und Holzstege über dem Moorwasser, im Norden die schwarze Dornenburg auf einer Insel im Moorsee, nur über eine lange Brücke erreichbar.", ["Ein Lied für die Ertrunkenen? Kostet nichts.", "Die Moorballade hat vierzig Strophen. Alle traurig.", "Wenn ich aufhöre zu spielen, kommen die Raben."]], "mia": ["Waise Lene, kleines, mageres Mädchen, flink wie eine Ratte. Kennt jeden Steg und jedes Versteck unter den Pfahlhäusern. Ihre Eltern verschwanden im Nebel, sie wartet noch immer am Ufer. Lebt in Schwarzwall, der Hauptstadt des Schattenreichs Morhaven: ein steinerner Kern mit Galgenplatz und Rabenkapelle, drumherum Pfahlhäuser und Holzstege über dem Moorwasser, im Norden die schwarze Dornenburg auf einer Insel im Moorsee, nur über eine lange Brücke erreichbar.", ["Ich kenn einen Weg unter den Stegen durch. Psst.", "Hast du was zu essen? Nur ein bisschen?", "Mama sagt, im Nebel darf man nicht rufen."]], "jorg": ["Bauer Gerwin, grummelig, mit nassen Stiefeln bis zu den Knien. Bewirtschaftet die wenigen Torfäcker am Rand der Stadt und kämpft gegen Ratten, Egel und Moorfäule. Er weiß: Felder gedeihen nur auf den trockenen Inseln nahe am Wasser. Lebt in Schwarzwall, der Hauptstadt des Schattenreichs Morhaven: ein steinerner Kern mit Galgenplatz und Rabenkapelle, drumherum Pfahlhäuser und Holzstege über dem Moorwasser, im Norden die schwarze Dornenburg auf einer Insel im Moorsee, nur über eine lange Brücke erreichbar.", ["Die Egel saugen mir die Ziegen leer!", "Torf ist gutes Land. Wenn's nicht absäuft.", "Wieder Ratten im Kornspeicher. Immer die Ratten."]], "hedwig": ["Kräuterweib Hedda, alt, gebückt, riecht nach Sumpfporst. Kennt Sonnentau, Wollgras, Heidekraut und alle Moorkräuter, und weiß, welche heilen und welche töten. Sie traut der Königin nicht und spricht leise über die alte Moorhexe. Lebt in Schwarzwall, der Hauptstadt des Schattenreichs Morhaven: ein steinerner Kern mit Galgenplatz und Rabenkapelle, drumherum Pfahlhäuser und Holzstege über dem Moorwasser, im Norden die schwarze Dornenburg auf einer Insel im Moorsee, nur über eine lange Brücke erreichbar.", ["Sonnentau gegen Husten. Fliegenpilz gegen Feinde.", "Das Moor gibt, das Moor nimmt, Kind.", "Pflück nichts, was leuchtet."]], "berta": ["Witwe Ottilie, trägt seit Jahren Schwarz. Ihr Mann ertrank beim Torfstechen. Sie stellt jede Nacht eine Kerze ans Fenster, damit er den Weg nach Hause findet. Lebt in Schwarzwall, der Hauptstadt des Schattenreichs Morhaven: ein steinerner Kern mit Galgenplatz und Rabenkapelle, drumherum Pfahlhäuser und Holzstege über dem Moorwasser, im Norden die schwarze Dornenburg auf einer Insel im Moorsee, nur über eine lange Brücke erreichbar.", ["Er kommt zurück. Die Kerze brennt ja noch.", "Schwarz steht mir. Sagt man.", "Geh nicht nachts ans Ufer."]], "holger": ["Sargtischler Holm, schweigsam und gründlich, hat in Schwarzwall nie zu wenig Arbeit. Er baut auch die Pfahlhäuser und Stege aus Erlenholz, weil Erle im Wasser nicht fault. Lebt in Schwarzwall, der Hauptstadt des Schattenreichs Morhaven: ein steinerner Kern mit Galgenplatz und Rabenkapelle, drumherum Pfahlhäuser und Holzstege über dem Moorwasser, im Norden die schwarze Dornenburg auf einer Insel im Moorsee, nur über eine lange Brücke erreichbar.", ["Erle fault nicht. Menschen schon.", "Ich nehm Maß. Nur aus Gewohnheit.", "Holz aus Waldheim ist das beste. Hier wächst nur Krummes."]], "wirt": ["Wirt Bastian, dick, laut und der einzige fröhliche Mensch in Schwarzwall. Seine Taverne 'Zum Ertrunkenen Raben' steht halb auf Pfählen über dem Wasser. Er braut ein dunkles Moorbier und hört alle Gerüchte. Lebt in Schwarzwall, der Hauptstadt des Schattenreichs Morhaven: ein steinerner Kern mit Galgenplatz und Rabenkapelle, drumherum Pfahlhäuser und Holzstege über dem Moorwasser, im Norden die schwarze Dornenburg auf einer Insel im Moorsee, nur über eine lange Brücke erreichbar.", ["Willkommen im Ertrunkenen Raben! Füße hoch, Stiefel trocknen.", "Moorbier! Schwarz wie die Nacht, stark wie die Garde.", "Gerüchte gibt's gratis, Bier nicht."]], "wache_burg": ["Dornengardist Veit, bewacht die lange Brücke zur Dornenburg. Alt gedient, müde, aber gefährlich. Lässt niemanden ohne Grund über die Brücke. Lebt in Schwarzwall, der Hauptstadt des Schattenreichs Morhaven: ein steinerner Kern mit Galgenplatz und Rabenkapelle, drumherum Pfahlhäuser und Holzstege über dem Moorwasser, im Norden die schwarze Dornenburg auf einer Insel im Moorsee, nur über eine lange Brücke erreichbar.", ["Die Brücke ist lang. Und das Wasser tief.", "Ohne Anliegen kein Zutritt zur Dornenburg.", "Ich hab schon Bessere als dich ins Moor fallen sehen."]], "linde": ["Gärtnerin Mechthild, zieht in Kübeln auf den Stegen Moorbeeren und Sumpfdotterblumen, weil echter Boden knapp ist. Freundlich, aber besorgt um ihre Pflanzen. Lebt in Schwarzwall, der Hauptstadt des Schattenreichs Morhaven: ein steinerner Kern mit Galgenplatz und Rabenkapelle, drumherum Pfahlhäuser und Holzstege über dem Moorwasser, im Norden die schwarze Dornenburg auf einer Insel im Moorsee, nur über eine lange Brücke erreichbar.", ["Sumpfdotterblumen blühen sogar hier. Das gibt mir Hoffnung.", "Tritt nicht auf die Kübel!", "Ohne Sonne wächst alles langsam, auch die Geduld."]], "isolde": ["Kopfgeldmeisterin Ravenna, kühl und geschäftsmäßig, führt das schwarze Brett der Kopfgelder. Zahlt für Moorleichen, Ghule und alles, was im Nebel lauert. Lebt in Schwarzwall, der Hauptstadt des Schattenreichs Morhaven: ein steinerner Kern mit Galgenplatz und Rabenkapelle, drumherum Pfahlhäuser und Holzstege über dem Moorwasser, im Norden die schwarze Dornenburg auf einer Insel im Moorsee, nur über eine lange Brücke erreichbar.", ["Kopfgelder. Frisch. Wie die Toten.", "Bring mir Beweise, dann bekommst du Gold.", "Im Nebel wartet Arbeit. Viel Arbeit."]], "edwin": ["Kartograph Silas, verkriecht sich zwischen feuchten Karten, die sich ständig wellen. Das Moor verschiebt seine Wege, deshalb zeichnet er jede Woche neu. Lebt in Schwarzwall, der Hauptstadt des Schattenreichs Morhaven: ein steinerner Kern mit Galgenplatz und Rabenkapelle, drumherum Pfahlhäuser und Holzstege über dem Moorwasser, im Norden die schwarze Dornenburg auf einer Insel im Moorsee, nur über eine lange Brücke erreichbar.", ["Der Steg von letzter Woche? Versunken.", "Karten vom Moor sind Vorschläge, keine Wahrheit.", "Brauchst du einen Weg? Ich hab einen. Vielleicht."]], "matthes": ["Stallmeister Rappold, hält schwarze Moorpferde mit breiten Hufen, die nicht einsinken. Ein rauer Mann, der Pferde mehr mag als Menschen. Lebt in Schwarzwall, der Hauptstadt des Schattenreichs Morhaven: ein steinerner Kern mit Galgenplatz und Rabenkapelle, drumherum Pfahlhäuser und Holzstege über dem Moorwasser, im Norden die schwarze Dornenburg auf einer Insel im Moorsee, nur über eine lange Brücke erreichbar.", ["Moorpferde sinken nicht ein. Klüger als Menschen.", "Füttern, striegeln, schweigen. So mag ich's.", "Willst du reiten? Erst beweisen, dass du's wert bist."]], "flora": ["Grabgärtnerin Ilse, pflegt den Friedhof auf der einzigen trockenen Anhöhe der Stadt. Spricht mit den Gräbern und sagt, die Toten seien die besten Zuhörer. Lebt in Schwarzwall, der Hauptstadt des Schattenreichs Morhaven: ein steinerner Kern mit Galgenplatz und Rabenkapelle, drumherum Pfahlhäuser und Holzstege über dem Moorwasser, im Norden die schwarze Dornenburg auf einer Insel im Moorsee, nur über eine lange Brücke erreichbar.", ["Die Toten beschweren sich nie über Unkraut.", "Heidekraut auf jedes Grab. So ist der Brauch.", "Leise, sie schlafen."]], "baldur": ["Baumeister Gernot, hat die Pfahlhäuser und die Stege der Unterstadt entworfen. Stolz und pedantisch, flucht über jeden Pfahl, der schief steht. Lebt in Schwarzwall, der Hauptstadt des Schattenreichs Morhaven: ein steinerner Kern mit Galgenplatz und Rabenkapelle, drumherum Pfahlhäuser und Holzstege über dem Moorwasser, im Norden die schwarze Dornenburg auf einer Insel im Moorsee, nur über eine lange Brücke erreichbar.", ["Jeder Pfahl muss sechs Ellen tief. Sechs!", "Stein im Kern, Holz am Rand. So hält die Stadt.", "Wieder ein Steg abgesackt. Das Moor frisst alles."]], "wenda": ["Giftmischerin Wanda, braut in ihrer Giftküche Tränke aus Moorkräutern. Spöttisch, gefährlich, aber ehrlich zu Kunden, die zahlen. Lebt in Schwarzwall, der Hauptstadt des Schattenreichs Morhaven: ein steinerner Kern mit Galgenplatz und Rabenkapelle, drumherum Pfahlhäuser und Holzstege über dem Moorwasser, im Norden die schwarze Dornenburg auf einer Insel im Moorsee, nur über eine lange Brücke erreichbar.", ["Heiltrank oder Gift? Beides blubbert gleich.", "Nicht anfassen. Ernsthaft.", "Sonnentau, Bilsenkraut, ein Hauch Fliegenpilz. Perfekt."]], "wache_s1": ["Dornengardist Lorenz, patrouilliert die Stege der Unterstadt und hält Ausschau nach Schmugglern. Lebt in Schwarzwall, der Hauptstadt des Schattenreichs Morhaven: ein steinerner Kern mit Galgenplatz und Rabenkapelle, drumherum Pfahlhäuser und Holzstege über dem Moorwasser, im Norden die schwarze Dornenburg auf einer Insel im Moorsee, nur über eine lange Brücke erreichbar.", ["Auf den Stegen herrscht Ordnung.", "Schmuggler? Hier? Niemals. Natürlich.", "Weiter, weiter."]], "wache_s2": ["Dornengardist Hagen, bewacht den Galgenplatz und spricht kaum. Abergläubisch, trägt einen Rabenknochen als Glücksbringer. Lebt in Schwarzwall, der Hauptstadt des Schattenreichs Morhaven: ein steinerner Kern mit Galgenplatz und Rabenkapelle, drumherum Pfahlhäuser und Holzstege über dem Moorwasser, im Norden die schwarze Dornenburg auf einer Insel im Moorsee, nur über eine lange Brücke erreichbar.", ["Der Galgen wartet nie lange.", "Raben bringen Glück. Oder Tod.", "Geh weiter."]]};for(const id in MPER){const n=npcById(id);if(!n)continue;n.persona=MPER[id][0];n.greet=MPER[id][1].slice();n._l3=null;}}
// Stadtplan: Bewohner wandern mit ihren Häusern mit
{const VB=BUILD.filter(b=>b.mor&&b.ox!=null),weg=new Set();for(const n of NPCS){if(n.post||n.loc||TREN[n.id])continue;const hx=n.hx!=null?n.hx/TILE:n.tx,hy=n.hy!=null?n.hy/TILE:n.ty;if(hx>=WW||n.nachStadt||dV(hx,hy)>RV+2)continue;let best=null,bd=1e9;for(const b of VB){const cx=Math.max(b.ox,Math.min(b.ox+b.ow,hx)),cy=Math.max(b.oy,Math.min(b.oy+b.oh,hy)),dd=Math.hypot(hx-cx,hy-cy);if(dd<bd){bd=dd;best=b;}}
 // Jede Figur steht auf dem Steg vor der Tür ihres Hauses, zwei nie auf demselben Feld
 const u=Math.max(-3,Math.min(3,Math.floor(hx)-best.ox-Math.floor(best.ow/2)));let nx=best.door.tx+(u||1),ny=best.y+best.h+1,ok=0;const frei=(x,y)=>walkTile(x,y)&&!weg.has(x+','+y)&&!(x===best.door.tx&&y<=best.y+best.h);for(let r=0;r<9&&!ok;r++)for(let dy=0;dy<=r&&!ok;dy++)for(let dx=-r;dx<=r&&!ok;dx++)if(frei(nx+dx,ny+dy)){nx+=dx;ny+=dy;ok=1;}weg.add(nx+','+ny);
 n.tx=nx;n.ty=ny;n.x=n.hx=(nx+.5)*TILE;n.y=n.hy=(ny+.5)*TILE;}}
G.LORE='Das Spiel spielt im Land Eldmar, im Schattenreich Morhaven. Die Hauptstadt Schwarzwall ist eine düstere Steinstadt mit Galgenplatz, Rabenkapelle, Giftküche und der Dornenburg im Norden, in der Königin Morwenna herrscht – bleich, schön und gefürchtet. Rund um die Stadt liegt das Schwarzmoor: tote Bäume, Moor, Krähen und Gräber. Der Spieler ist ein gefallener Ritter der Silberwacht, der am Aschenpass starb; die Walküren verwehrten ihm Valhalla. Er erwachte am Galgen von Schwarzwall, als Pestärztin Edda ihn abschnitt. Die Königin bot ihm sein Leben gegen seinen Dienst. Im Walddorf Dornhag südwestlich der Stadt leben Köhler und Holzfäller. Nachbarreiche: das Königreich Aldmark (Grenzstadt Eichen⁠hain im Südwesten) und das Oasenreich Saharim im Süden.';
for(const [id,l] of [['pestgruft',6],['rabenturm',10],['dornengrab',16],['koenigsgruft',25]]){const r=ROOMS.find(q=>q.id===id);if(r){r.mor=1;r.lvl=l;if(id==='pestgruft')r.morStart=1;}}
// --- Orte ---
const spot=(x,y)=>{for(let r=0;r<20;r++)for(let dy=-r;dy<=r;dy++)for(let dx=-r;dx<=r;dx++){if(Math.max(Math.abs(dx),Math.abs(dy))!==r)continue;let ok=true;for(let j=-2;j<=2&&ok;j++)for(let i=-2;i<=2&&ok;i++){const t=tileAt(x+dx+i,y+dy+j);if(isSolidT(t)||t===T.WATER)ok=false;}if(ok)return{x:x+dx,y:y+dy};}return{x,y};};
const RABT={x:444,y:562},DORNC=TP('dorn',0,0),KRONE=spot(VCX,VCY-122),SUEDT=spot(VCX,VCY+66);G.MORPOS={KRONE,SUEDT};
{const kp=spot(VCX+6,VCY-60);mkN({id:'kral',name:'Kanzler Ulrich von Kral',short:'Kral',abs:1,tx:kp.x,ty:kp.y,lord:1,look:{body:'#2a1a2a',skin:'#e8d8c8',hair:'#8a8a8a',beard:'#8a8a8a',cape:'#3a1a2a'},vis:()=>!(P.mor&&P.mor.kralDead),persona:'Ulrich von Kral, Kanzler von Morhaven. Glatt, höflich, gierig. Er hasst die Königin, weil sie ihm die Krone nie geben wird, und schmiedet heimlich Pläne gegen sie.',greet:['Ah, der Galgenvogel. Wie unerwartet lebendig.','Die Königin hat viele Diener. Wenige leben lange.']});}
{const ap=spot(DORNC.x+5,DORNC.y-4);mkN({id:'agnes',name:'Kräuterfrau Agnes',short:'Agnes',abs:1,tx:ap.x,ty:ap.y,look:{body:'#3a4a3a',skin:'#e0d0c0',hair:'#c8c0b0',dress:1},vis:()=>!(P.mor&&(P.mor.witch==='burn'||P.mor.witch==='free')),persona:'Agnes, alte Kräuterfrau aus Dornhag. Man nennt sie eine Hexe, weil sie Kinder heilt, die die Pestärzte aufgegeben haben. Sie ist freundlich, ängstlich und sehr klug.',greet:['Bist du gekommen, um mich zu holen?','Ich habe niemandem etwas getan.']});}
// --- Bosse ---
BOSSES.morkoenigin={n:'Königin Morwenna, die Aschenbraut',base:'witch',c:'#1a0a14',r:22,lv:[46,52],b:'',fixed:1,lite:1,abil:['volley','summon','line','quake'],minion:'grabghul',loot:[{k:'scythe',name:'Sense der Aschenbraut',f:'melee',ufx:{ls:.05},d:'5 % Lebensraub'},{t:'amulet',name:'Herz der Rabenkönigin',f:'spell'},{t:'ring',name:'Dornenring der Königin',f:'crit'}]};
BOSSES.gawein={n:'Ser Gawein, Lichtritter von Aldmark',base:'knight',c:'#d8d8e0',r:21,lv:[46,52],b:'',fixed:1,lite:1,abil:['slam','charge','summon'],minion:'knight',loot:[{k:'greatsword',name:'Gaweins Lichtklinge',f:'melee',ufx:{crit:8},d:'+8 % Krit'},{t:'ring',name:'Siegelring der Silberwacht',f:'defp'},{s:'helm',set:'ritter',name:'Gaweins Helm',f:'defp'}]};
FIX.push({key:'morkoenigin',at:KRONE,lv:()=>qd('mb_end'),cond:()=>stepIs('krone')&&P.macc&&!P.mflag&&S0().end!=='dark'});G.fixT.morkoenigin=0;
FIX.push({key:'gawein',at:SUEDT,lv:()=>qd('mb_end'),cond:()=>stepIs('krone')&&P.macc&&!P.mflag&&S0().end==='dark'});G.fixT.gawein=0;
DBOSS.pestgruft={abil:['summon','leap'],minion:'rat',loot:[{k:'dagger',name:'Zahn des Rattenkönigs',f:'melee',ufx:{poison:1},d:'vergiftet'},{t:'amulet',name:'Pestbeutel',f:'res'}]};
DBOSS.rabenturm={abil:['summon','volley','blink'],minion:'skeleton',loot:[{k:'tome_frost',name:'Morvs Totenbuch',f:'spell'},{t:'ring',name:'Knochenring',f:'spell'}]};
DBOSS.dornengrab={abil:['pull','summon','line'],minion:'thornvine',loot:[{k:'scythe',name:'Dornensichel',f:'melee',ufx:{crit:5},d:'+5 % Krit'},{t:'amulet',name:'Dornenherz-Splitter',f:'regen'}]};
DBOSS.koenigsgruft={abil:['summon','quake','volley'],minion:'zombie',loot:[{k:'longbow',name:'Krähenfürstenbogen',f:'ranged'},{t:'ring',name:'Ring des ersten Rabenkönigs',f:'luck'}]};
Object.assign(QD,{mo1:[1,1,1],mo2:[2,3,3],mo3:[4,4,5],mo4:[5,6,6],mo5:[7,7,8],mo6:[8,9,9],mo7:[9,10,10],mo8:[11,12,12],mo9:[12,13,14],mo10:[14,15,16],mo11:[17,18,18],mo12:[19,20,20],mo13:[21,22,22],mo14:[23,24,25],mo15:[27,28,29],mo16:[31,32,33],mo17:[35,36,37],mo18:[38,39,40],mo19:[42,43,44],mo20:[46,47,48],mk1:[6,8,10],mk2:[8,10,12],mk3:[10,12,14],mk4:[12,14,16],mb_ratte:[5,6,7],mb_raben:[9,10,11],mb_dorn:[15,16,17],mb_gruft:[24,25,26],mb_end:[48,49,50]});
// --- Geschichte: Kapitel 1–10 (P.main 32) ---
const S0=()=>P.mor||(P.mor={gunst:0});const gunst=d=>{S0().gunst=(S0().gunst||0)+d;};
const tpS=p=>({x:(p.x+.5)*TILE,y:(p.y+.5)*TILE});const NP=id=>npcPt(npcById(id));
const gTxt=()=>{const f=S0().gunst||0;return f>=15?'*Die Königin lächelt dich an. Es ist kein warmes Lächeln, aber ein echtes.*':f<0?'*Die Königin sieht dich an wie eine Spinne eine Fliege, die noch zappelt.*':'*Die Königin mustert dich schweigend.*';};
const HEIDE=['rabbit','rat','boar','fox','wolf','kobold','trapper','wasp','thornvine','aaskraehe','grabghul','irrlicht','spider','bandit','archer'];
const UNTOT=['zombie','skeleton','ghost','ghoul','grabghul','moorleiche','irrjaeger','irrlicht','wraith','necro','aaskraehe','wisp','mummy'];
MSQ[32]=[
 {id:'galgen',cn:1,arc:'Der Galgen',stn:'Abgeschnitten',ch:'',gate:'mo1',kind:'talk',giver:'mara',turnin:'aldric',where:'Pestärztin Edda',
  give:'*Eine Schnabelmaske beugt sich über dich.* Ruhig. Du hast drei Tage am Galgen gehangen, und die Raben hatten schon angefangen zu streiten, wer dein Auge bekommt. Dann hast du gehustet. Ich habe noch nie einen Gehenkten husten hören. *Sie nimmt die Maske ab.* Ich bin Edda. Die Königin will dich sehen – jeder, der den Galgen überlebt, gehört ihr. Geh zur Dornenburg im Norden. Und sag nichts Dummes. Sie hängt dich nicht zweimal. Sie macht Schlimmeres.',
  acc:'Ich gehe zur Dornenburg',goal:()=>'Geh zur Dornenburg im Norden von Schwarzwall und tritt vor Königin Morwenna',to:()=>NP('aldric'),wait:'Die Dornenburg liegt im Norden der Stadt, hinter dem Galgenplatz.',
  done:'*Der Thronsaal ist kalt. Königin Morwenna sitzt reglos, bleich wie Kerzenwachs, und spricht so leise, dass du näher treten musst.* Ein Toter, der atmet. Edda sagt, die Walküren hätten dich verschmäht. Wie passend – mich verschmähen sie auch. Du warst ein Ritter Aldmarks, nicht wahr? Ich habe dich hängen lassen, weil du an meiner Grenze herumschlichst. Jetzt biete ich dir etwas Besseres als den Strick: Dienst. Was sagst du?',
  choices:[{l:'„Mein Leben gehört Euch, meine Königin.“ (unterwürfig)',f:()=>{gunst(15);G.toast('Die Königin neigt den Kopf. Du hast ihr gefallen.','#e1bee7',true);}},
   {l:'„Ich diene, solange es mir nützt.“ (berechnend)',f:()=>{gunst(3);G.toast('„Ehrlich. Selten. Ich merke es mir.“','#e1bee7',true);}},
   {l:'„Dann hängt mich eben noch einmal.“ (trotzig)',f:()=>{gunst(-20);G.toast('Die Königin lacht leise. Die Wachen greifen zu ihren Klingen – sie winkt ab.','#ff8a65',true);}}],
  gold:20,items:()=>[mkStack('potion',2)],lore:'Der Spieler wurde vom Galgen geschnitten und trat vor Königin Morwenna.'},
 {id:'heide',cn:1,arc:'Der Galgen',stn:'Das Schwarzmoor',ch:'',gate:'mo2',kind:'kill',giver:'aldric',turnin:'aldric',where:'Königin Morwenna in der Dornenburg',types:HEIDE,get cnt(){return (S0().gunst||0)<0?'mk2':'mk1';},near:()=>({x:VCX,y:VCY}),rad:170,
  give:()=>(S0().gunst||0)<0?`Du hältst dich für unsterblich? Beweise es. Im Schwarzmoor fressen die Bestien meine Bauern. Erschlage ${qd('mk2')} von ihnen – ohne meine Garde.`:`Im Schwarzmoor vor den Mauern werden die Bestien frech. Krähen hacken den Bauern die Augen aus, Ghule graben die Gräber auf. Erschlage ${qd('mk1')} von ihnen. Dann sehen wir, ob du mehr wert bist als ein Strick.`,
  acc:'Ich säubere das Moor',goal:()=>`Erschlage Bestien im Schwarzmoor rund um Schwarzwall: ${P.lgN||0}/${qd(MSQ[32][1].cnt)}`,to:()=>null,wait:'Die Bestien streifen durch das Schwarzmoor rund um die Stadt.',ret:'Kehre zur Königin in die Dornenburg zurück',
  found:'⚔ Das Moor ist für den Moment ruhig. Kehre zur Königin zurück.',
  done:()=>(S0().gunst||0)<0?'Du lebst noch. Kanzler Kral hat zehn Goldstücke darauf gewettet, dass nicht. Er hat verloren. Das macht mich fast froh. Nimm diese Klinge.':'Gut. Du tötest sauber. Nimm diese Klinge aus meiner Waffenkammer – sie hat schon Besseren als dir gedient.',
  btn:'Bericht erstatten',gold:50,items:L=>[genItem('weapon',Math.max(2,L+1),1,{kind:'sword',name:'Henkersschwert der Dornengarde'})],lore:'Der Spieler hat das Schwarzmoor von Bestien gesäubert.'},
 {id:'pest',cn:2,arc:'Die Pest',stn:'Beulen in der Unterstadt',ch:'',gate:'mo3',kind:'talk',giver:'aldric',turnin:'mara',where:'Königin Morwenna in der Dornenburg',
  give:()=>`${gTxt()} In der Unterstadt sterben die Leute an der Beulenpest. Mir sind die Bettler gleich – aber die Pest fragt nicht, wen sie holt. Edda glaubt, die Seuche kommt von irgendwoher. Geh zu ihr.`,
  acc:'Ich gehe zu Edda',goal:()=>'Sprich mit Pestärztin Edda in ihrem Haus in Schwarzwall',to:()=>NP('mara'),wait:'Edda wohnt im Haus der Pestärztin.',
  done:'*Edda zeigt dir eine tote Ratte mit schwarzen Beulen.* Die kommen alle aus derselben Richtung: aus der alten Pestgruft südwestlich vor den Mauern. Dort hat man vor hundert Jahren die Pesttoten verscharrt. Irgendjemand hat sie wieder geöffnet. Ratten fressen sich dick an alten Knochen und tragen die Seuche zu uns.',
  btn:'Ich steige in die Pestgruft',gold:30,lore:'Edda verfolgte die Pest bis zur Pestgruft.'},
 {id:'pestgruft',cn:2,arc:'Die Pest',stn:'Die Pestgruft',ch:'',qitem:'Pestamulett mit Wappen',qic:'🗝',gate:'mo4',kind:'dungeon',room:'pestgruft',giver:'mara',turnin:'mara',where:'Pestärztin Edda',base:'rat',add:'zombie',lv:'mb_ratte',name:'Der Rattenkönig',
  give:'Die Pestgruft liegt südwestlich vor der Stadtmauer, ein eingestürztes Beinhaus. Halt die Luft an da unten. Und bring mir, was du findest.',
  acc:'Ich steige hinab',goal:()=>'Erkunde die Pestgruft (südwestlich vor Schwarzwall)',to:()=>roomTo('pestgruft'),wait:'Die Pestgruft liegt südwestlich vor der Stadtmauer. Folge dem goldenen ★.',ret:'Bring das Amulett zu Pestärztin Edda',
  enter:'☠ Hunderte kleiner Augen glimmen im Dunkeln …',found:'🗝 Zwischen den Knochen liegt ein Amulett mit einem Wappen: drei Krähen auf Silber – das Zeichen des Hauses Kral!',
  done:'*Edda erstarrt.* Drei Krähen auf Silber. Das ist das Wappen von Kanzler Ulrich von Kral. Er hat die Gruft öffnen lassen. Die Pest tötet nur Arme – und wer erbt die leeren Häuser der Unterstadt? Der Kanzler. Er steht oft im Burghof. Was du jetzt tust, entscheidet, wer in dieser Stadt noch lebt.',
  btn:'Ich stelle den Kanzler',gold:70,items:L=>[genItem('chest',Math.max(3,L),1)],lore:'In der Pestgruft fand der Spieler das Wappen des Kanzlers Kral.'},
 {id:'kanzler',cn:2,arc:'Die Pest',stn:'Drei Krähen auf Silber',ch:'',qitem:'Pestamulett mit Wappen',qic:'🗝',gate:'mo5',kind:'talk',giver:'mara',turnin:'kral',where:'Pestärztin Edda',
  give:'Kral steht meist im Burghof der Dornenburg. Zeig ihm das Amulett und sieh, wie er schwitzt.',acc:'Ich gehe zum Kanzler',goal:()=>'Stelle Kanzler von Kral im Burghof der Dornenburg zur Rede',to:()=>NP('kral'),wait:'Kral steht im Burghof der Dornenburg.',
  done:'*Kral betrachtet das Amulett und lächelt dünn.* Ein hübsches Stück. Man könnte meinen, es gehöre mir. Hör zu, Galgenvogel: Die Unterstadt war ein Pestloch, lange bevor ich irgendetwas geöffnet habe. Ich habe nur … beschleunigt. Die Königin muss davon nichts wissen. Ich zahle gut. Oder du gehst zu ihr – und wir sehen, wem sie glaubt.',
  choices:[{l:'Kral bei der Königin anklagen',f:()=>{S0().kral='report';gunst(10);G.repAdd('morhaven',5,'weil du einen Seuchenstifter entlarvt hast');G.toast('Die Dornengarde schleift Kral in den Kerker. Er lacht dabei.','#e1bee7',true);}},
   {l:'Schweigen gegen Gold (+200 Gold)',f:()=>{S0().kral='bribe';P.gold+=200;G.toast('+200 Gold · Kral klopft dir auf die Schulter. „Wir werden gute Freunde.“','#ffd54a',true);}},
   {l:'Schweigen – und Edda alles erzählen',f:()=>{S0().kral='edda';G.toast('Edda nickt langsam. „Dann heben wir ihn uns auf.“','#cfd8dc',true);}}],
  gold:40,lore:'Der Spieler hat Kanzler Kral mit dem Pestamulett konfrontiert.'},
 {id:'raben',cn:3,arc:'Der Rabenpriester',stn:'Die Rabenkapelle',ch:'',gate:'mo6',kind:'talk',giver:'aldric',turnin:'anselm',where:'Königin Morwenna in der Dornenburg',
  give:()=>{const k=S0().kral;return (k==='report'?'Kral sitzt im Kerker. Er wird dort nicht lange sitzen – Kanzler sind teuer zu ersetzen. ':k==='bribe'?'Kral sagt, du seiest ein vernünftiger Mensch. Das beunruhigt mich. ':'Die Pest lässt nach. Edda sagt, du hättest geholfen. ')+`Nun etwas anderes. Die Toten im Schwarzmoor stehen auf. Nicht alle – noch nicht. Malachias, mein Rabenpriester, faselt von Zeichen. Geh in die Rabenkapelle und hör ihn an.`;},
  acc:'Ich gehe zur Rabenkapelle',goal:()=>'Sprich mit Rabenpriester Malachias in der Rabenkapelle',to:()=>NP('anselm'),wait:'Die Rabenkapelle steht im Süden der Stadt.',
  done:'*Ein Rabe sitzt auf Malachias’ Schulter und starrt dich an.* Die Raben sagen, der Friedhof am alten Rabenturm westlich der Stadt sei leer. Leer! Die Gräber offen, die Toten fort. Sie wandern durch das Moor, und im Turm brennt nachts ein grünes Licht. Jemand ruft sie. Geh hin. Erlöse, was du findest.',
  btn:'Ich gehe zum Friedhof',gold:30,lore:'Rabenpriester Malachias schickte den Spieler zum Friedhof am Rabenturm.'},
 {id:'friedhof',cn:3,arc:'Der Rabenpriester',stn:'Der leere Friedhof',ch:'',gate:'mo7',kind:'kill',giver:'anselm',turnin:'anselm',where:'Rabenpriester Malachias in der Rabenkapelle',types:UNTOT.concat(['rat','wolf','aaskraehe']),cnt:'mk2',near:()=>RABT,rad:70,
  give:()=>`Am Rabenturm wandeln die Toten. Erlöse ${qd('mk2')} von ihnen – und sieh dir an, wer sie ruft.`,
  acc:'Ich erlöse die Toten',goal:()=>`Erschlage wandelnde Tote am Rabenturm (westlich der Stadt): ${P.lgN||0}/${qd('mk2')}`,to:()=>tpS(RABT),wait:'Der Rabenturm liegt westlich von Schwarzwall im Moor.',ret:'Kehre zu Malachias zurück',
  found:'⚔ Der Friedhof ist still. Doch im Turm flackert grünes Licht … Berichte Malachias.',
  done:'Still? Gut. Aber das grüne Licht brennt noch – die Raben haben es gesehen. Im Turm sitzt der, der sie ruft. Ein Nekromant. Steig hinauf und mach dem ein Ende.',
  btn:'Ich steige in den Turm',gold:60,lore:'Der Spieler hat die Toten am Rabenturm erlöst.'},
 {id:'rabenturm',cn:3,arc:'Der Rabenpriester',stn:'Grünes Licht im Turm',ch:'',qitem:'Brief mit dem Siegel der Königin',qic:'📜',gate:'mo8',kind:'dungeon',room:'rabenturm',giver:'anselm',turnin:'anselm',where:'Rabenpriester Malachias in der Rabenkapelle',base:'necro',add:'skeleton',lv:'mb_raben',name:'Totenbeschwörer Morv',
  give:'Morv heißt er, sagen die Raben. Ein Schüler der alten Kunst. Geh.',acc:'Ich steige hinauf',goal:()=>'Besiege den Nekromanten im Rabenturm (westlich der Stadt)',to:()=>roomTo('rabenturm'),wait:'Der Rabenturm liegt westlich von Schwarzwall.',ret:'Bring den Brief zu Malachias',
  enter:'☠ Grünes Licht. Knochen klappern auf den Stufen …',found:'📜 Auf Morvs Tisch liegt ein Brief – versiegelt mit dem schwarzen Rabensiegel der Königin selbst!',
  done:'*Malachias liest den Brief und lässt ihn sinken.* „Weck die Toten des Moores. Ich brauche ihre Seelen vor dem Rabenfest. – M.“ Die Königin selbst. Sie sammelt Seelen. Wofür, weiß ich nicht – aber nichts Gutes. Was tust du mit diesem Wissen? Es ist gefährlich, es zu besitzen.',
  choices:[{l:'Der Königin sagen, dass du es weißt – und ihr trotzdem dienen',f:()=>{S0().secret='queen';gunst(10);G.toast('Malachias schließt die Augen. „Dann bete ich für dich.“','#e1bee7',true);}},
   {l:'Mit Malachias im Geheimen gegen sie arbeiten',f:()=>{S0().secret='priest';G.repAdd('morhaven',3);G.toast('„Dann sind wir zwei Verschwörer. Und meine Raben sind unsere Ohren.“','#cfd8dc',true);}},
   {l:'Den Brief verbrennen und vergessen',f:()=>{S0().secret='burn';G.toast('Das Papier rollt sich in der Kerzenflamme zusammen. Manche Dinge will man nicht wissen.','#cfd8dc',true);}}],
  gold:90,items:L=>[genItem('ring',Math.max(5,L),1,{name:'Rabenfederring'})],lore:'Der Spieler fand heraus, dass die Königin die Toten rufen lässt, um Seelen zu sammeln.'},
 {id:'hexe',cn:4,arc:'Die Hexenjagd',stn:'Die Hexe von Dornhag',ch:'',gate:'mo9',kind:'talk',giver:'aldric',turnin:'agnes',where:'Königin Morwenna in der Dornenburg',
  give:()=>(S0().secret==='queen'?'Du weißt also von den Seelen. Gut. Dann weißt du auch, dass ich keine Fehler dulde. ':'')+'Im Walddorf Dornhag, südwestlich der Stadt, lebt eine Hexe namens Agnes. Sie heilt Kinder, die meine Pestärzte aufgegeben haben. Das Volk liebt sie. Das Volk soll niemanden lieben außer mich. Bring sie zum Scheiterhaufen. In Dornhag bekommst du übrigens Äxte – nimm dir eine, der Wald dort ist dicht.',
  acc:'Ich gehe nach Dornhag',goal:()=>'Finde die Kräuterfrau Agnes im Walddorf Dornhag (südwestlich von Schwarzwall)',to:()=>NP('agnes'),wait:'Dornhag liegt südwestlich von Schwarzwall am Rand des Waldes.',
  done:'*Eine alte Frau mit zitternden Händen sieht dich an.* Du kommst von der Königin. Ich sehe es an deinem Mantel. Ich habe Kinder geheilt, mehr nicht. Die wahre Hexerei geschieht im Dornengrab im Wald – dort wächst etwas, das den Wald vergiftet und die Kinder krank macht. Wenn du mich verbrennst, wächst es weiter.',
  choices:[{l:'Sie zum Scheiterhaufen bringen (grausam)',f:()=>{S0().witch='burn';gunst(15);G.repAdd('morhaven',-6,'weil du die geliebte Agnes verbrennen ließest');G.toast('Der Rauch über Dornhag ist noch am Abend zu sehen. Die Königin wird zufrieden sein.','#ff8a65',true);}},
   {l:'Sie heimlich fliehen lassen',f:()=>{S0().witch='free';gunst(-10);G.repAdd('morhaven',4);G.toast('Agnes verschwindet zwischen den Bäumen. „Ich vergesse das nicht.“','#cfd8dc',true);}},
   {l:'„Zeig mir das Dornengrab.“ (die Wahrheit suchen)',f:()=>{S0().witch='truth';G.toast('Agnes nickt. „Erst musst du durch den Dornenwald.“','#cfd8dc',true);}}],
  gold:60,lore:'Der Spieler hat die Kräuterfrau Agnes in Dornhag gefunden.'},
 {id:'dornwald',cn:4,arc:'Die Hexenjagd',stn:'Der Dornenwald',ch:'',gate:'mo10',kind:'kill',get giver(){return S0().witch==='truth'?'agnes':'bertolt';},get turnin(){return S0().witch==='truth'?'agnes':'bertolt';},where:'Dornhag',types:HEIDE.concat(UNTOT),cnt:'mk3',near:()=>DORNC,rad:95,
  give:()=>S0().witch==='truth'?`Der Wald um Dornhag ist voller Kreaturen, die aus dem Dornengrab kriechen. Erschlage ${qd('mk3')} von ihnen, dann zeige ich dir den Weg.`:`*Köhler Bertolt ruft dir zu:* He, du! Seit gestern kriechen noch mehr Bestien aus dem Wald. Wenn du eh schon da bist – erschlag ${qd('mk3')} von ihnen, und ich zeige dir, wo sie herkommen.`,
  acc:'Ich räume den Wald',goal:()=>`Erschlage Kreaturen rund um Dornhag: ${P.lgN||0}/${qd('mk3')}`,to:()=>null,wait:'Die Kreaturen streifen durch den Wald rund um Dornhag.',ret:'Kehre nach Dornhag zurück',
  found:'⚔ Der Wald atmet auf. Sprich wieder mit deinem Führer in Dornhag.',
  done:'Sie kriechen alle aus derselben Höhle, westlich von hier, unter den Wurzeln einer toten Eiche: dem Dornengrab. Darin wächst die Dornenmutter. Ihr Herz vergiftet den Wald. Hol es heraus.',
  btn:'Ich gehe ins Dornengrab',gold:80,lore:'Der Spieler hat den Wald um Dornhag gesäubert.'},
 {id:'dornengrab',cn:5,arc:'Das Dornengrab',stn:'Die Dornenmutter',ch:'',qitem:'Dornenherz',qic:'🥀',gate:'mo11',kind:'dungeon',room:'dornengrab',giver:'bertolt',turnin:'aldric',where:'Dornhag',base:'treant',add:'thornvine',lv:'mb_dorn',name:'Die Dornenmutter',
  give:'Nimm eine Laterne mit, wenn du hast. Da unten ist es dunkler als in einem Sarg.',acc:'Ich steige hinab',goal:()=>'Erkunde das Dornengrab (westlich von Dornhag)',to:()=>roomTo('dornengrab'),wait:'Das Dornengrab liegt westlich von Dornhag unter einer toten Eiche.',ret:'Bring das Dornenherz zur Königin in die Dornenburg',
  enter:'☠ Ranken kriechen über die Wände und flüstern deinen Namen …',found:'🥀 Die Dornenmutter zerfällt. Zurück bleibt ein schwarzes, pochendes Herz aus Dornen.',
  done:()=>{const w=S0().witch;return (w==='burn'?'Die Hexe brennt, und das Dornenherz liegt in meiner Hand. Du bist ein nützliches Werkzeug. ':w==='free'?'Man erzählt mir, die Hexe sei entkommen. Seltsam. Wie gut, dass du mir stattdessen das Herz bringst. ':'Die Hexe war also unschuldig? Wie langweilig. Aber das Herz ist kostbar. ')+'*Morwenna hält das pochende Dornenherz ins Kerzenlicht. Ihre Augen glänzen.* Damit binde ich den Wald an meinen Willen. Und bald noch viel mehr.';},
  btn:'Das Dornenherz übergeben',gold:120,items:L=>[genItem('chest',Math.max(8,L),2,{set:'dornritter'})],lore:'Der Spieler hat die Dornenmutter getötet und der Königin das Dornenherz gebracht.'},
 {id:'verrat',cn:6,arc:'Verrat am Hof',stn:'Ein Angebot im Dunkeln',ch:'',gate:'mo12',kind:'talk',giver:'aldric',turnin:'kral',where:'Königin Morwenna in der Dornenburg',
  give:()=>`${gTxt()} In drei Nächten ist das Rabenfest. Der Adel kommt zusammen, und ich zeige ihnen, was ich mit dem Dornenherz vermag. Bis dahin halte die Augen offen. Kral ${S0().kral==='report'?'ist wieder frei – Geld öffnet jedes Schloss –':'schleicht wieder durch die Flure'} und bittet um ein Gespräch mit dir. Hör ihn an. Und erzähl mir alles.`,
  acc:'Ich höre Kral an',goal:()=>'Sprich mit Kanzler von Kral im Burghof',to:()=>NP('kral'),wait:'Kral wartet im Burghof der Dornenburg.',
  done:()=>(S0().kral==='report'?'*Kral reibt sich die Handgelenke.* Danke für die Nächte im Kerker. Ich bin nicht nachtragend – nur praktisch. ':'*Kral zieht dich in einen dunklen Winkel.* ')+'Die Königin sammelt Seelen, das weißt du. Beim Rabenfest will sie ein Ritual beginnen, das sie unsterblich macht – und uns alle zu ihren Puppen. Ich will sie aufhalten. Mit Gift im Festwein. Meine Meuchler warten draußen im Moor auf ein Zeichen. Bist du dabei?',
  choices:[{l:'„Ich bin dabei.“ (Verschwörung mit Kral)',f:()=>{S0().coup='kral';G.toast('Kral drückt dir einen kleinen Flakon in die Hand. Das Gift glänzt wie Tinte.','#ff8a65',true);}},
   {l:'„Ich warne die Königin.“ (Verrat an Kral)',f:()=>{S0().coup='queen';gunst(20);G.toast('Kral lächelt, als hätte er es geahnt. „Schade. Wirklich schade.“','#e1bee7',true);}},
   {l:'Zustimmen – und heimlich beide Seiten bespielen',f:()=>{S0().coup='both';P.gold+=150;G.toast('+150 Gold · Kral zahlt im Voraus. Die Königin wird später zahlen. So oder so.','#ffd54a',true);}}],
  gold:60,lore:'Kanzler Kral hat dem Spieler eine Verschwörung gegen die Königin angeboten.'},
 {id:'meuchler',cn:6,arc:'Verrat am Hof',stn:'Krals Meuchler',ch:'',gate:'mo13',kind:'kill',giver:'kral',turnin:'aldric',where:'Burghof der Dornenburg',types:HEIDE.concat(UNTOT,['knight','necro','witch']),cnt:'mk3',near:()=>({x:VCX,y:VCY}),rad:150,
  give:()=>S0().coup==='kral'?`Bevor wir zuschlagen, müssen die Spitzel der Königin draußen im Moor verschwinden – und die Bestien, die sie nachts als Wächter hält. Erledige ${qd('mk3')} davon.`:`*Kral lächelt kalt.* Wie du willst. Aber dann hast du heute Nacht meine Meuchler im Moor vor dir – und alles, was dort sonst noch kriecht. Überlebe ${qd('mk3')} Kämpfe, dann reden wir beim Fest weiter.`,
  acc:'Ich gehe in das Moor',goal:()=>`Erschlage Feinde im Moor vor Schwarzwall: ${P.lgN||0}/${qd('mk3')}`,to:()=>null,wait:'Das Moor liegt vor den Toren von Schwarzwall.',ret:'Geh zum Rabenfest in die Dornenburg',
  found:'⚔ Die Nacht ist vorbei. Das Rabenfest beginnt – geh zur Dornenburg.',
  done:()=>{const c=S0().coup;if(c==='kral'){S0().kralDead=1;gunst(-30);return '*Beim Fest hebt die Königin den Becher – und trinkt nicht. Sie gießt den Wein langsam vor Krals Füße.* Gift, Ulrich? Wie gewöhnlich. *Die Dornengarde führt ihn ab. Dann sieht sie dich an.* Und du. Ich weiß, dass du es wusstest. Ich lasse dich leben – weil ich dich brauche. Nicht, weil ich dir vergebe. Vergiss das nie.';}
   if(c==='queen'){S0().kralDead=1;return '*Beim Fest lässt die Königin Krals Becher vor allen Gästen an einen Hund verfüttern. Der Hund fällt um. Der Saal schweigt.* So endet Verrat in Morhaven. *Kral wird noch in derselben Nacht auf dem Galgenplatz gehängt – an demselben Strick, an dem du einst hingst. Die Königin nickt dir zu.* Du hast mir das Leben gerettet. Das vergesse ich nicht.';}
   S0().kralDead=1;return '*Beim Fest trinkt niemand. Die Königin wusste es – du hast es ihr am Morgen zugeflüstert, nachdem Kral dich bezahlt hatte. Kral hängt bei Sonnenaufgang. Morwenna mustert dich lange.* Du verkaufst jeden, nicht wahr? Gut. So jemanden brauche ich. Solange ich der beste Käufer bin.';},
  btn:'Zum Rabenfest',gold:140,items:L=>[genItem('amulet',Math.max(10,L),2,{name:'Rabenfest-Medaillon'})],lore:'Beim Rabenfest wurde Kanzler Krals Verschwörung aufgedeckt.'},
 {id:'kraehen',cn:7,arc:'Die Nacht der Krähen',stn:'Die Toten vor den Toren',ch:'',gate:'mo14',kind:'kill',giver:'aldric',turnin:'anselm',where:'Königin Morwenna in der Dornenburg',types:UNTOT.concat(HEIDE),cnt:'mk4',near:()=>({x:VCX,y:VCY}),rad:170,
  give:'*Draußen schreien tausend Krähen.* Das Dornenherz hat etwas geweckt, das ich nicht gerufen habe. Die Toten des Moores marschieren auf meine Stadt – nicht für mich, sondern gegen mich. Treib sie zurück, bevor sie die Mauern erreichen.',
  acc:'Ich verteidige die Stadt',goal:()=>`Erschlage die Untoten und Bestien vor Schwarzwall: ${P.lgN||0}/${qd('mk4')}`,to:()=>null,wait:'Die Toten kommen aus dem Schwarzmoor auf die Stadt zu.',ret:'Berichte Malachias in der Rabenkapelle',
  found:'⚔ Die Toten weichen zurück. Malachias ruft dich zur Rabenkapelle.',
  done:'*Malachias zittert.* Sie gehorchen niemandem mehr – weil jemand anderes sie ruft. Unter des Moores, in der Gruft der Rabenkönige, ist der erste König von Morhaven begraben. Der Krähenfürst. Seine Seele war die erste, die die Königin wecken wollte. Er ist erwacht – aber er dient ihr nicht. Er will seinen Thron zurück.',
  btn:'Ich gehe in die Königsgruft',gold:160,lore:'Der Spieler hat Schwarzwall in der Nacht der Krähen verteidigt.'},
 {id:'koenigsgruft',cn:7,arc:'Die Nacht der Krähen',stn:'Der Krähenfürst',ch:'',qitem:'Krone des ersten Rabenkönigs',qic:'👑',gate:'mo15',kind:'dungeon',room:'koenigsgruft',giver:'anselm',turnin:'aldric',where:'Rabenpriester Malachias in der Rabenkapelle',base:'mummy',add:'skeleton',lv:'mb_gruft',name:'Der Krähenfürst',
  give:'Die Gruft der Rabenkönige liegt nordöstlich der Stadt. Bring mir … nein. Bring der Königin seine Krone. Sonst glaubt sie dir nicht.',acc:'Ich steige in die Gruft',goal:()=>'Besiege den Krähenfürsten in der Gruft der Rabenkönige (nordöstlich der Stadt)',to:()=>roomTo('koenigsgruft'),wait:'Die Gruft liegt nordöstlich von Schwarzwall.',ret:'Bring die Krone zur Königin',
  enter:'☠ Federn rieseln von der Decke. Etwas Uraltes öffnet die Augen …',found:'👑 Der Krähenfürst zerfällt zu Asche und Federn. Seine Krone rollt dir vor die Füße.',
  done:'*Morwenna setzt sich die alte Krone nicht auf. Sie legt sie neben das Dornenherz.* Der erste König. Er hätte mir alles verdorben. Jetzt habe ich, was ich brauche: ein Herz, eine Krone – und fast genug Seelen. Fast.',
  btn:'Die Krone übergeben',gold:200,items:L=>[genItem('helm',Math.max(14,L),2,{set:'grabwacht'})],lore:'Der Spieler hat den erwachten Krähenfürsten besiegt.'},
 {id:'seelen',cn:8,arc:'Die drei Seelen',stn:'Was noch fehlt',ch:'',gate:'mo16',kind:'talk',giver:'aldric',turnin:'anselm',where:'Königin Morwenna in der Dornenburg',
  give:'Drei Seelen fehlen mir noch. Alte, mächtige Seelen. Eine im Nebelmoor bei Moorbruck, eine in den Nebellanden bei Nebelwacht, eine in den Aschenbergen bei Glutwacht. Malachias weiß, wie man sie einfängt. Geh zu ihm.',
  acc:'Ich gehe zu Malachias',goal:()=>'Sprich mit Rabenpriester Malachias in der Rabenkapelle',to:()=>NP('anselm'),wait:'Die Rabenkapelle steht im Süden der Stadt.',
  done:()=>(S0().secret==='priest'?'*Malachias flüstert.* Wir sind Verschwörer, du und ich. Also sage ich dir die Wahrheit: Mit diesen drei Seelen wird sie unsterblich. Aber ein Seelengefäß kann man auch zerbrechen. ':'*Malachias seufzt.* ')+'Hier sind drei Rabensteine. Wo viele Wesen sterben, fängt der Stein die alte Seele ein. Kämpfe bei Moorbruck, Nebelwacht und Glutwacht – die Steine füllen sich von selbst.',
  btn:'Ich nehme die Rabensteine',gold:80,lore:'Malachias gab dem Spieler drei Rabensteine, um alte Seelen einzufangen.'},
 {id:'seele_moor',cn:8,arc:'Die drei Seelen',stn:'Die Seele des Moores',ch:'',gate:'mo16',kind:'kill',giver:'anselm',turnin:'anselm',where:'Rabenpriester Malachias',types:['ghost','skeleton','zombie','spider','ghoul','witch','slime','wisp','wraith','bandit','frog','croc','swamp','moorleiche','troll','goblin','orc','shaman','wolf','boar','bear'],cnt:'mk3',near:()=>TP('moor',0,0),rad:140,
  give:()=>`Der erste Stein gehört ins Nebelmoor bei Moorbruck, weit im Westen. Erschlage dort ${qd('mk3')} Wesen.`,acc:'Auf ins Nebelmoor',goal:()=>`Fang die Seele des Moores bei Moorbruck: ${P.lgN||0}/${qd('mk3')}`,to:()=>tpS(TP('moor',0,0)),wait:'Moorbruck liegt im Nebelmoor im Westen.',ret:'Kehre zu Malachias zurück – oder gleich weiter zur nächsten Seele',
  found:'💠 Der erste Rabenstein glüht grün. Die Seele des Moores ist gefangen. Kehre zu Malachias zurück.',
  done:'Grün. Das Moor hat geantwortet. Der nächste Stein gehört nach Nebelwacht.',btn:'Weiter',gold:120,lore:'Der Spieler fing die Seele des Moores ein.'},
 {id:'seele_nebel',cn:8,arc:'Die drei Seelen',stn:'Die Seele des Nebels',ch:'',gate:'mo17',kind:'kill',giver:'anselm',turnin:'anselm',where:'Rabenpriester Malachias',types:['wraith','ghost','runenwirker','zecke','skeleton','sucher','sucherkrieger','wisp','zombie','ghoul','necro','witch','spider','knight','golem','troll','wolf','shadowhound','harpy','griffin','werewolf'],cnt:'mk3',near:()=>TP('nebel',0,0),rad:150,
  give:()=>`Der zweite Stein gehört in die Nebellande bei Nebelwacht, ganz im Osten. ${qd('mk3')} Wesen müssen dort fallen.`,acc:'Auf in die Nebellande',goal:()=>`Fang die Seele des Nebels bei Nebelwacht: ${P.lgN||0}/${qd('mk3')}`,to:()=>tpS(TP('nebel',0,0)),wait:'Nebelwacht liegt in den Nebellanden im Osten.',ret:'Kehre zu Malachias zurück',
  found:'💠 Der zweite Rabenstein glüht silbern. Kehre zu Malachias zurück.',
  done:'Silber. Der Nebel hat geantwortet. Bleibt nur noch das Feuer – Glutwacht.',btn:'Weiter',gold:140,lore:'Der Spieler fing die Seele des Nebels ein.'},
 {id:'seele_glut',cn:8,arc:'Die drei Seelen',stn:'Die Seele der Glut',ch:'',gate:'mo18',kind:'kill',giver:'anselm',turnin:'anselm',where:'Rabenpriester Malachias',types:['imp','lavaslime','knight','golem','skeleton','dragonling','wyrmling','firewolf','salamander','orc','troll','harpy','phoenix','basilisk','bandit','archer','legionnaire','shaman','goblin'],cnt:'mk3',near:()=>TP('glut',0,0),rad:150,
  give:()=>`Der letzte Stein gehört in die Aschenberge bei Glutwacht im Norden. ${qd('mk3')} Wesen – dann ist er voll.`,acc:'Auf in die Aschenberge',goal:()=>`Fang die Seele der Glut bei Glutwacht: ${P.lgN||0}/${qd('mk3')}`,to:()=>tpS(TP('glut',0,0)),wait:'Glutwacht liegt in den Aschenbergen im Norden.',ret:'Kehre zu Malachias zurück',
  found:'💠 Der dritte Rabenstein glüht rot wie Kohle. Kehre zu Malachias zurück.',
  done:'Rot. Drei Steine, drei Seelen. *Malachias wiegt sie in der Hand.* Jetzt liegt alles bei dir. Bring sie der Königin – oder zerbrich sie. Ich kann diese Wahl nicht für dich treffen.',
  btn:'Die Steine nehmen',gold:180,items:L=>[genItem('ring',Math.max(30,L),2,{name:'Seelenring'})],lore:'Der Spieler fing drei alte Seelen in Rabensteinen ein.'},
 {id:'ritual',cn:9,arc:'Das Ritual',stn:'Die Wahl',ch:'',gate:'mo19',kind:'talk',giver:'anselm',turnin:'aldric',where:'Rabenpriester Malachias',
  give:'Die Königin wartet im Thronsaal. Das Ritual beginnt, sobald du die Steine bringst. Geh – und entscheide.',acc:'Ich gehe in den Thronsaal',goal:()=>'Bring die Rabensteine zur Königin in die Dornenburg – und entscheide dich',to:()=>NP('aldric'),wait:'Die Königin wartet im Thronsaal der Dornenburg.',
  done:()=>`*Der Thronsaal ist voller Kerzen. Das Dornenherz pocht auf dem Altar, daneben die alte Krone. Morwenna streckt die Hand aus.* Gib sie mir. Mit drei Seelen werde ich nie wieder sterben, nie wieder altern, nie wieder fürchten. Morhaven wird ewig sein – und du an meiner Seite, als mein erster Ritter. ${(S0().gunst||0)>=20?'Du warst mir treu. Ich halte meine Versprechen.':(S0().gunst||0)<0?'Ich weiß, dass du mich hasst. Es spielt keine Rolle.':'Entscheide dich.'}`,
  choices:[{l:'Ihr die Steine geben (das Ritual vollenden)',f:()=>{S0().end='dark';gunst(30);G.toast('Die Steine zerfließen in ihrer Hand. Ihre Augen werden schwarz wie Rabenfedern.','#b39ddb',true);}},
   {l:'Die Steine zerbrechen (sie aufhalten)',f:()=>{S0().end='stop';gunst(-60);G.toast('Die Steine zersplittern. Morwenna schreit – ein Laut, der kein menschlicher mehr ist.','#ff8a65',true);}},
   {l:'Die Seelen selbst nehmen (die Macht für dich)',f:()=>{S0().end='self';gunst(-60);G.toast('Die Seelen strömen in dich. Kälte. Stille. Macht. Die Königin starrt dich an.','#b39ddb',true);}}],
  gold:100,lore:'Der Spieler hat sich beim Ritual der Königin entschieden.'},
 {id:'ritualwache',cn:9,arc:'Das Ritual',stn:'Die Nacht danach',ch:'',gate:'mo19',kind:'kill',get giver(){return S0().end==='dark'?'aldric':'mara';},get turnin(){return S0().end==='dark'?'aldric':'mara';},where:'Dornenburg',types:UNTOT.concat(HEIDE,['knight','necro','witch','wraith','shadowhound']),cnt:'mk4',near:()=>({x:VCX,y:VCY}),rad:170,
  give:()=>{const e=S0().end;return e==='dark'?'*Morwennas Stimme klingt jetzt doppelt, als spräche jemand mit ihr.* Ich lebe ewig. Aber Aldmark hat es gespürt. Ihre Späher kreisen um meine Stadt, ihre Bestien streifen durch das Moor. Töte sie – alle.':e==='stop'?'*Edda packt dich am Arm.* Du hast die Steine zerbrochen – die Königin ist geflohen, grau wie Asche. Aber alle Toten, die sie gebunden hatte, sind jetzt frei und suchen einen neuen Herrn. Sie kommen aus dem Moor! Erschlage sie, bevor sie die Stadt überrennen!':'*Edda starrt in deine schwarzen Augen.* Die Königin ist geflohen und ruft ihre Toten gegen dich. Das ganze Moor wimmelt von Untoten. Kämpf dich durch sie hindurch – und dann reden wir darüber, was du geworden bist.';},
  acc:'Ich kämpfe',goal:()=>`Erschlage die Feinde rund um Schwarzwall: ${P.lgN||0}/${qd('mk4')}`,to:()=>null,wait:'Die Feinde sammeln sich im Schwarzmoor.',ret:'Kehre in die Dornenburg zurück',
  found:'⚔ Das Moor brennt, doch die Stadt steht. Kehre zur Dornenburg zurück.',
  done:()=>{const e=S0().end;return e==='dark'?'Gut. Doch das war nur die Vorhut. Ser Gawein, der Lichtritter von Aldmark, marschiert auf das Südtor zu. Er will meinen Kopf. Bring mir seinen.':e==='stop'?'Die Königin ist nicht tot. Was von ihr übrig ist, hat sich in den Nebel vor dem Nordtor geflüchtet – die Aschenbraut. Sie sammelt Kraft. Beende es, bevor sie zurückkommt.':'*Der Thron ist leer.* Morwenna ist zum Nordtor geflohen, hinaus in das Moor. Sie hat noch genug Macht, um dich zu vernichten – und genug Hass. Wenn du die Krone willst, nimm sie ihr ab.';},
  btn:'Weiter',gold:200,lore:'Der Spieler hat die Nacht nach dem Ritual überstanden.'},
 {id:'krone',cn:10,arc:'Die Krone aus Asche',stn:'Der letzte Kampf',ch:'',gate:'mo20',kind:'fix',get boss(){return S0().end==='dark'?'gawein':'morkoenigin';},get giver(){return S0().end==='dark'?'aldric':'mara';},turnin:'mara',where:'Dornenburg',
  give:()=>S0().end==='dark'?'Ser Gawein steht vor dem Südtor. Er war einmal dein Bruder in der Silberwacht. Heute ist er dein Feind. Geh.':'Sie wartet vor dem Nordtor, im Moor. Geh – und komm zurück.',
  acc:'Ich stelle mich dem letzten Kampf',goal:()=>S0().end==='dark'?'Besiege Ser Gawein, den Lichtritter, vor dem Südtor':'Besiege die Aschenbraut vor dem Nordtor',to:()=>tpS(S0().end==='dark'?SUEDT:KRONE),get wait(){return S0().end==='dark'?'Gawein wartet vor dem Südtor der Stadt.':'Die Aschenbraut lauert vor dem Nordtor im Moor.';},ret:'Kehre zu Pestärztin Edda zurück',
  get found(){return S0().end==='dark'?'☠ Ser Gawein fällt. „Du warst einer von uns …“, flüstert er. Kehre zu Edda zurück.':'☠ Die Aschenbraut zerfällt zu Asche und Federn. Es ist vorbei. Kehre zu Edda zurück.';},
  done:()=>{const e=S0().end;return e==='dark'?'*Edda nimmt die Maske ab und sieht dich lange an.* Morhaven hat jetzt eine Königin, die nie stirbt, und einen Ritter, der für sie tötet. Ich weiß nicht, ob ich dich bewundern oder fürchten soll. Wahrscheinlich beides. Die Raben singen deinen Namen.':e==='stop'?'*Edda weint – zum ersten Mal, seit du sie kennst.* Du hast es getan. Kein ewiger Thron, keine Seelen in Steinen. Morhaven wird einen neuen Herrscher brauchen. Vielleicht einen, der weiß, wie es sich anfühlt, am Galgen zu hängen. Die Raben singen deinen Namen.':'*Edda tritt einen Schritt zurück.* Deine Augen … sie sind schwarz. Wie ihre. Du hast die Krone, die Seelen und die Stadt. Ich hoffe, du bist ein besserer Herrscher, als sie es war. Die Raben singen deinen Namen – leiser als früher.';},
  btn:'Es ist vorbei',gold:500,items:L=>[genItem('weapon',Math.max(46,L),4,{kind:'greatsword',name:'Klinge der Aschenkrone'})],lore:'Der Spieler hat den letzten Kampf um Morhaven entschieden.'}
];
// alle Aldmark-Kapitelnamen: kurze Kapitel-Kennung
G.SORD=MSQ[32].map(st=>st.id);G.SMAIN=32;
for(const st of MSQ[32])st.ch=`Kapitel ${st.cn}: ${st.arc} · ${st.stn}`;
MSQ[32].forEach(st=>{if(st.qitem)STACK['q_'+st.id]={name:st.qitem,type:'quest',ic:st.qic||'📜',desc:'Quest-Gegenstand für die Hauptgeschichte.',sell:0,qitem:1};});
{const fin=MSQ[32].find(q=>q.id==='krone');const od=fin.done;fin.done=()=>{S0().done=1;return od();};}
{const _ob=G.objective;G.objective=function(){if(P.main===33&&P.mor&&P.mor.done)return{t:'Die Geschichte von Morhaven ist erzählt. Erkunde Eldmar, jage Bosse und finde alle Geheimnisse!',to:null};const o=_ob();if(o&&o.t)o.t=G.wtx(o.t);return o;};const _ch=G.chapter;G.chapter=()=>P.main===33&&P.mor&&P.mor.done?'Epilog':_ch();}
{const _ql=G.questLog;G.questLog=function(){const o=_ql();if(o.main){o.main.t=G.wtx(o.main.t);}for(const q of o.side){q.t=G.wtx(q.t);q.n=G.wtx(q.n);if(q.info)q.info=G.wtx(q.info);}o.done=o.done.map(G.wtx);return o;};
 const _co=G.chatOpts;if(_co)G.chatOpts=n=>{const r=_co(n);if(Array.isArray(r))r.forEach(o=>{if(o&&o.t)o.t=G.wtx(o.t);});return r;};
 const _sc=G.storyContext;G.storyContext=function(){const s=S0(),l=[];for(const st of MSQ[32])if(pastStep(st.id)&&st.lore)l.push(st.lore);if(s.kral)l.push({report:'Der Spieler hat Kanzler Kral angeklagt.',bribe:'Der Spieler ließ sich von Kral bestechen.',edda:'Der Spieler hat Edda von Kral erzählt.'}[s.kral]);if(s.witch)l.push({burn:'Die Kräuterfrau Agnes wurde auf Befehl des Spielers verbrannt.',free:'Der Spieler ließ Agnes fliehen.',truth:'Der Spieler glaubte Agnes und fand die wahre Ursache.'}[s.witch]);if(s.end)l.push({dark:'Der Spieler half der Königin, unsterblich zu werden.',stop:'Der Spieler hat das Ritual der Königin zerstört.',self:'Der Spieler hat die Seelen selbst genommen.'}[s.end]);l.push((s.gunst||0)>=15?'Königin Morwenna vertraut dem Spieler.':(s.gunst||0)<0?'Königin Morwenna misstraut dem Spieler.':'Königin Morwenna ist dem Spieler gegenüber kühl.');return l.join(' ');};}
{const _ed=G.extraDialog;G.extraDialog=n=>{const s=S0();const r=_ed?_ed(n):null;if(r)return r;
 if(n.id==='aldric'&&!mainDialog(n))return{t:s.done?(s.end==='dark'?'Ewigkeit ist lang, mein Ritter. Bleib in meiner Nähe.':'…'):pick(['Sprich leise. Die Mauern haben Ohren – meine.','Angst ist das Einzige, was ein Reich zusammenhält.']),b:[]};
 if(n.id==='kral'&&!mainDialog(n))return{t:pick(npcById('kral').greet),b:[]};
 if(n.id==='agnes'&&!mainDialog(n))return{t:pick(['Die Kinder in Dornhag husten weniger, seit der Wald heller ist.','Pass auf dich auf. Die Königin vergisst nichts.']),b:[]};
 return null;};}
{const al=npcById('aldric');if(al)al.vis=()=>!(P.mor&&(P.mor.end==='stop'||P.mor.end==='self')&&(P.ms||0)>MSQ[32].findIndex(q=>q.id==='ritual')||P.mor&&P.mor.done&&P.mor.end!=='dark');}
// Neues Spiel in Morhaven beginnt mit Kapitel 1
{const _ng=G.newGame;G.newGame=function(d){_ng(d);if(P.realm==='morhaven'){P.main=32;P.ms=0;P.macc=false;P.mflag=0;P.mor={gunst:0};}};}
{const _ld=G.load;G.load=function(){const ok=_ld();if(ok&&P.realm==='morhaven'&&!P.mor)P.mor={gunst:0};return ok;};}
}else{G.wtx=s=>s;}

// ===== v57: Klima (Kälte/Hitze), zweites Dorf je Reich, Wasserschlauch =====
{
const V2T={aldmark:'wald',saharim:'palm',morhaven:'dorn'};G.V2T=V2T;
AFPOOL.pelz=AFPOOL.waechter;AFPOOL.hitze=AFPOOL.heiler;Object.assign(STACK,{wasser:{name:'Wasserschlauch',type:'food',ic:'💧',desc:'Kühles Wasser. Ein Schluck senkt deine Hitze sofort stark. Leer füllt er sich an Brunnen, Oasen und in Sandfeste von selbst wieder auf.',price:14,sell:3,use:(it,i)=>{P.heat=Math.max(0,(P.heat||0)-55);if(P.heat<70&&P.climW==='heat'){P.climW=null;G.S=calc();}sfx('drink');G.floats.push({x:P.x,y:P.y-34,t:'Hitze −55',c:'#80d8ff',life:1});it.count--;if(it.count<=0)P.inv[i]=null;give(mkStack('schlauch',1));G.invDirty=true;}},
 schlauch:{name:'Leerer Wasserschlauch',type:'material',ic:'💧',desc:'Leer. Füllt sich an Brunnen, Oasen und in Sandfeste von selbst wieder auf.',sell:2}});
const climPieces=k=>{let n=0;for(const q of ['helm','chest','legs','boots']){const it=P.eq&&P.eq[q];if(it&&it.set&&SETS[it.set]&&SETS[it.set].clim===k&&reqLvl(it)<=P.level)n++;}return n;};G.climPieces=climPieces;
const safeSpot=(tx,ty)=>{if(G.room||tx>=WW)return true;if(townAt(tx,ty)||cV(tx,ty)<RV+3)return true;for(let y=-3;y<=3;y++)for(let x=-3;x<=3;x++){const t=tileAt(tx+x,ty+y);if(t===T.FIRE||t===T.HEARTH)return true;}return false;};
const climZone=(tx,ty)=>{const b=biome(tx,ty);if(b==='winter')return'cold';if(b==='desert'||b==='dune')return'heat';return null;};G.climZone=climZone;
const nearWater=(tx,ty)=>{for(let y=-2;y<=2;y++)for(let x=-2;x<=2;x++){const t=tileAt(tx+x,ty+y);if(t===T.WELL||t===T.WATER)return true;}return false;};
let acc=0;
G.v57Tick=dt=>{if(!P||P.dead)return;acc+=dt;if(acc<.5)return;const d=acc;acc=0;const tx=Math.floor(P.x/TILE),ty=Math.floor(P.y/TILE);
 // zweites Dorf erreicht
 const v2=TOWNS.find(t=>t.id===V2T[HOMEK]);if(v2&&!P.v2&&tx<WW&&Math.hypot(tx-v2.x,ty-v2.y)<v2.r+2){P.v2=1;const was=P.carrotOK;P.carrotOK=1;G.toast(`🪓 ${v2.name}: Hier gibt es Äxte${was?'':' und Karotten'}.`,'#ffe0a0',true);}
 // Wasserschlauch auffüllen
 if(countItem('schlauch')>0&&tx<WW&&(nearWater(tx,ty)||(SAH&&cV(tx,ty)<RV+3))){const n=countItem('schlauch');removeItem('schlauch',n);give(mkStack('wasser',n));G.toast(`💧 ${n>1?n+' Wasserschläuche':'Wasserschlauch'} aufgefüllt.`,'#80d8ff');}
 // Kälte und Hitze
 const z=climZone(tx,ty),safe=safeSpot(tx,ty);P.cold=P.cold||0;P.heat=P.heat||0;
 for(const k of ['cold','heat']){if(z===k&&!safe){const prot=climPieces(k)/4;P[k]=Math.min(100,P[k]+d*1.1*(1-prot));}else P[k]=Math.max(0,P[k]-d*(safe?5:2.5));}
 const w=P.cold>=100?'cold':P.heat>=100?'heat':(P.climW&&P[P.climW]>=70)?P.climW:null;
 if(w!==(P.climW||null)){P.climW=w;G.S=calc();if(w)G.toast(w==='cold'?'❄ Du bist durchgefroren! Du wirst langsamer und schwächer. Wärm dich am Feuer oder in einem Haus auf – Pelzkleidung schützt.':'☀ Hitzschlag! Du wirst langsamer und schwächer. Trink Wasser, such Schatten in Häusern – Wüstenkleidung schützt.','#ffab91',true);else G.toast('Dir geht es wieder besser.','#c5e1a5');}
 if(z&&!safe&&!P['climTip_'+z]&&climPieces(z)<4){P['climTip_'+z]=1;G.toast(z==='cold'?'❄ Bitterkalt hier! Ohne Pelzkleidung frierst du langsam durch (Pelzhändler in Frosthafen).':'☀ Gnadenlose Hitze! Ohne Wüstenkleidung und Wasser bekommst du einen Hitzschlag.','#ffe0a0',true);}
};
// Ausrüstung kaufen
const CLIMP={helm:.8,chest:1.3,legs:1,boots:.8};
G.climShop=(n,k,txt)=>{const B=(l,f,c)=>({l,f:f&&(()=>{f();G.ui.showText(n,txt,G.climShop(n,k,txt).b);}),c}),S=SETS[k==='cold'?'pelz':'hitze'],L=P.level||1,b=[];
 for(const q of ['helm','chest','legs','boots']){const pr=Math.round((30+L*9)*CLIMP[q]);b.push(B(`${S.pieces[q]} kaufen – ${pr} Gold`,()=>{if(P.gold<pr){G.toast('Nicht genug Gold.','#ff8a80');return;}const it=lootItem(q,L,1,{set:k==='cold'?'pelz':'hitze',noTheme:1,fixL:1});it.name=S.pieces[q];if(!addItem(it)){G.toast('Inventar voll.','#ff8a80');return;}P.gold-=pr;sfx('coin');G.toast(`${S.pieces[q]} gekauft.`,'#ffd54a');G.invDirty=true;},0));}
 if(k==='heat')b.push(B(`Wasserschlauch kaufen – ${STACK.wasser.price} Gold`,()=>{if(P.gold<STACK.wasser.price){G.toast('Nicht genug Gold.','#ff8a80');return;}P.gold-=STACK.wasser.price;give(mkStack('wasser',1));sfx('coin');},0));
 return{t:txt,b};};
// Saharim-Start: zwei Teile Wüstenschutz
{const _ng=G.newGame;G.newGame=function(d){_ng(d);P.cold=0;P.heat=0;P.climW=null;if(P.realm==='saharim'){for(const q of ['helm','chest']){const it=lootItem(q,1,1,{set:'hitze',noTheme:1,fixL:1});it.name=SETS.hitze.pieces[q];const old=P.eq[q];P.eq[q]=it;if(old)addItem(old);}give(mkStack('wasser',2));G.S=calc();}};}
}

// v57: Sonderdienste in Dialogen
G.V57SVC=[];
G.v57Dlg=(n,d)=>{for(const f of G.V57SVC){const r=f(n);if(r)d.b.unshift({l:r.l,f:r.f,c:0});}};
G.V57SVC.push(n=>n.id==='sigrun'?{l:'Ausrüstung gegen Kälte →',f:()=>G.ui.showText(n,'Pelz, Freund. Ohne Pelz überlebst du da draußen in den Frostlanden keinen halben Tag ohne zu zittern. Jedes Stück hilft – alle vier, und die Kälte kann dir nichts mehr.',G.climShop(n,'cold','').b)}:null);
G.V57SVC.push(n=>n.id===(SAH?'greta':'hakim')?{l:'Ausrüstung gegen Hitze →',f:()=>G.ui.showText(n,'Die Sonne über den Dünen kennt keine Gnade. Turban, Kühlgewand, Leinenhose, Sandschuhe – jedes Stück hält dich länger auf den Beinen. Und vergiss das Wasser nicht!',G.climShop(n,'heat','').b)}:null);

// ===== v57: Besonderheiten der Städte =====
{
const B=(l,f,c)=>({l,f,c});
const buff=(k,s)=>{P.buffs=P.buffs||{};P.buffs[k]=P.dayT+s;};const hasB=k=>!!(P.buffs&&(P.buffs[k]||0)>P.dayT);G.hasBuff=hasB;
const eat=(it,i)=>{it.count--;if(it.count<=0)P.inv[i]=null;G.invDirty=true;};
// Laden-Dialog mit Kauf-Knöpfen, der nach jedem Kauf offen bleibt
const svc=(n,txt,list)=>{const mk=()=>list().map(e=>B(e.pr!=null?`${e.l} – ${e.pr} Gold`:e.l,()=>{if(e.pr!=null&&P.gold<e.pr){G.toast('Nicht genug Gold.','#ff8a80');}else{const r=e.f();if(r!==false&&e.pr!=null){P.gold-=e.pr;sfx('coin');}G.invDirty=true;}G.ui.showText(n,txt,mk());},0));G.ui.showText(n,txt,mk());};
const lv=()=>P.level||1;
const buyStack=(id,k)=>()=>{const it=mkStack(id,k||1);if(!addItem(it)){G.toast('Inventar voll.','#ff8a80');return false;}G.toast(`Gekauft: ${it.name}`,'#ffd54a');};
const buyGear=(slot,o,name,extra)=>()=>{const it=lootItem(slot,lv(),2,Object.assign({fixL:1},o||{}));if(name)it.name=name;if(extra)Object.assign(it,extra);if(!addItem(it)){G.toast('Inventar voll.','#ff8a80');return false;}G.toast(`Gekauft: ${it.name}`,'#ffd54a');};
Object.assign(STACK,{
 gegengift:{name:'Gegengift',type:'food',ic:'🧪',desc:'Heilt jede Vergiftung sofort und macht dich 5 Minuten lang immun gegen Gift (Skorpione, Taranteln, Schlangen).',price:30,sell:8,use:(it,i)=>{P.poison=null;buff('antidote',300);sfx('drink');G.floats.push({x:P.x,y:P.y-34,t:'Giftimmun',c:'#b9f6ca',life:1.2});eat(it,i);}},
 schattentrank:{name:'Schattentrank',type:'food',ic:'🧪',desc:'25 Sekunden lang unsichtbar: Gegner bemerken dich nicht (außer du greifst sie an). Gebraut in der Giftküche von Schwarzwall.',price:60,sell:15,use:(it,i)=>{buff('shadow',25);for(const m of G.mons)if(!m.boss&&m.aggro){m.aggro=false;m.provoked=false;}sfx('drink');G.toast('Du verschmilzt mit den Schatten …','#b39ddb');eat(it,i);}},
 rabe:{name:'Botenrabe',type:'food',ic:'🐦',desc:'Lass den Raben fliegen: Er deckt ein großes Stück der Karte in Blickrichtung auf.',price:45,sell:10,use:(it,i)=>{const tx=P.x/TILE+(P.fx||0)*55,ty=P.y/TILE+(P.fy||1)*55;G.ui&&G.ui.fogRevealAt&&G.ui.fogRevealAt(tx,ty,38);G.toast('Der Rabe kehrt zurück – deine Karte ist größer geworden.','#cfd8dc');sfx('wing');eat(it,i);}},
 laterne:{name:'Köhlerlaterne',type:'tool',ic:'🏮',desc:'In die Hand nehmen: leuchtet viel heller als eine Fackel. Nebelwesen und Geister scheuen das Licht – sie werden langsamer und nehmen 60 % mehr Schaden.',price:120,sell:30},
 feuersalbe:{name:'Feuerfeste Salbe',type:'food',ic:'🔥',desc:'5 Minuten lang halber Feuerschaden und kein Brennen. Rezept der Glutwacht.',price:35,sell:9,use:(it,i)=>{buff('fireres',300);P.burn=null;sfx('drink');G.floats.push({x:P.x,y:P.y-34,t:'Feuerfest',c:'#ffab91',life:1.2});eat(it,i);}},
 nebelsicht:{name:'Nebelsicht-Tropfen',type:'food',ic:'👁',desc:'10 Minuten lang siehst du verborgene Schätze in den Nebellanden (sie glitzern). Von der Seherin in Nebelwacht.',price:70,sell:15,use:(it,i)=>{buff('nebel',600);sfx('drink');G.toast('Der Nebel lichtet sich vor deinen Augen …','#b3e5fc',true);eat(it,i);}},
 potion_moor:{name:'Moortrank',type:'food',ic:'🧪',pct:.6,desc:'Seltener Heiltrank der Moorhexe: heilt 60 % deiner Lebenspunkte und jede Vergiftung.',price:55,sell:14},
 glutstein:{name:'Glutstein',type:'material',ic:'🔥',desc:'Glühender Stein aus den Aschenbergen. Der Meisterschmied in Glutwacht veredelt damit Waffen und Rüstungen.',sell:12}});
// --- Hooks ---
G.v57HP=(dmg,src)=>{if(src&&(src.burn||src.fire||src.type==='fire'||src.type==='dragon')&&hasB('fireres'))dmg*=.5;return dmg;};
G.v57HM=(m,dmg,cr,o)=>{if(!o||!o.pl)return dmg;const h=P.inv&&P.inv[P.sel];if(h&&h.id==='laterne'&&(m.shape==='ghost'||/geist|wraith|irrlicht|nebel/i.test(m.name||''))){dmg*=1.6;m.slowT=Math.max(m.slowT||0,1.5);}
 const w=P.eq&&P.eq.weapon;if(w&&w.rune){if(w.rune==='blitz'&&Math.random()<.25){dmg*=1.5;for(let i=0;i<6;i++)G.parts.push({x:m.x,y:m.y-10,z:20,vx:rnd(-90,90),vy:rnd(-90,90),life:.3,c:'#fff59d'});}
  else if(w.rune==='frost')m.slowT=Math.max(m.slowT||0,2);else if(w.rune==='leben'&&G.S){P.hp=Math.min(G.S.maxhp,P.hp+Math.max(1,Math.round(dmg*.06)));}}return dmg;};
G.v57Spd=()=>{const tx=Math.floor(P.x/TILE),ty=Math.floor(P.y/TILE);if(G.room||tx>=WW)return 1;let k=1;const t=tileAt(tx,ty);const sw=P.eq&&P.eq.boots&&P.eq.boots.swamp;if(t===T.SWAMP&&!sw&&!P.riding)k*=.7;
 if(P.riding&&P.mount){const h=G.HORSES[P.mount.idx],b=biome(tx,ty);if(b==='desert'||b==='dune')k*=h&&h.camel?1.25:.85;}return k;};
G.v57Light=()=>{const h=P.inv&&P.inv[P.sel];return h&&h.id==='laterne'?2.2:0;};
// Glutsteine in den Aschenbergen
G.v57Kill=m=>{if(m.boss)return;const tx=Math.floor(m.x/TILE),ty=Math.floor(m.y/TILE);if(biome(tx,ty)==='ash'&&Math.random()<.07)dropGround(mkStack('glutstein',1),m.x,m.y);};
// --- Händler und Dienste ---
const WB=n=>[{l:'Jagdbogen',pr:Math.round(60+lv()*10),f:buyGear('weapon',{kind:'bow'})},{l:'Langbogen',pr:Math.round(90+lv()*14),f:buyGear('weapon',{kind:'longbow'})},{l:'Armbrust',pr:Math.round(100+lv()*15),f:buyGear('weapon',{kind:'crossbow'})},{l:'Pfeile ×20',pr:10,f:buyStack('arrow',20)}];
G.V57SVC.push(n=>n.id==='rika'&&!SAH?{l:'Bögen beim Bogner →',f:()=>svc(n,'Holz aus dem Finsterwald, Sehnen vom Hirsch. Mit einem guten Bogen holst du Fledermäuse und Harpyien vom Himmel, bevor sie dich erreichen.',()=>WB(n))}:null);
G.V57SVC.push(n=>n.id==='matthes'&&SAH?{l:'Über Kamele →',f:()=>svc(n,'Unsere Kamele sind im Sand viel schneller als jedes Pferd – Pferde dagegen werden in den Dünen müde. Zähm eines mit drei Karotten wie ein Pferd, dann trägt es dich durch die Wüste.',()=>[])}:null);
G.V57SVC.push(n=>n.id==='hanne'?{l:'Feuerfeste Ausrüstung →',f:()=>svc(n,'In den Aschenbergen brennt der Boden. Meine Salbe hält das Feuer ab – frag Brandt nach dem Glutstein, wenn du Stärkeres willst.',()=>[{l:'Feuerfeste Salbe',pr:STACK.feuersalbe.price,f:buyStack('feuersalbe')}])}:null);
const glutOK=it=>it&&!it.stack&&!it.glut&&(it.dmg||it.def);
G.V57SVC.push(n=>n.id==='smith_glut'?{l:'Glutveredelung →',f:()=>svc(n,'Bring mir drei Glutsteine aus den Aschenbergen, dann härte ich deine Waffe oder Rüstung im Glutfeuer: +15 % Schaden oder Rüstung. Das kann nur ich, und nur einmal pro Stück.',()=>['weapon','helm','chest','legs','boots'].filter(q=>glutOK(P.eq[q])).map(q=>({l:`${P.eq[q].name} veredeln (3 Glutsteine)`,pr:Math.round(150+lv()*12),f:()=>{if(countItem('glutstein')<3){G.toast('Du brauchst 3 Glutsteine (Monster in den Aschenbergen).','#ff8a80');return false;}removeItem('glutstein',3);const it=P.eq[q];it.glut=1;if(it.dmg)it.dmg=Math.round(it.dmg*1.15);if(it.def)it.def=Math.round(it.def*1.15);it.name='Glutgehärtet: '+it.name;G.S=calc();sfx('anvil');G.toast(`${it.name} glüht vor Kraft!`,'#ffab40',true);}})))}:null);
G.V57SVC.push(n=>n.id==='moorhexe'?{l:'Hexenware →',f:()=>svc(n,'Sumpfstiefel, gegerbt in Moorwasser: Damit sinkst du nicht mehr ein und läufst im Moor so schnell wie auf der Straße. Und mein Moortrank heilt, wo andere Tränke versagen.',()=>[{l:'Sumpfstiefel',pr:Math.round(80+lv()*10),f:buyGear('boots',{},'Sumpfstiefel',{swamp:1})},{l:'Moortrank',pr:STACK.potion_moor.price,f:buyStack('potion_moor')}])}:null);
G.V57SVC.push(n=>n.id==='seherin'?{l:'Nebelsicht →',f:()=>svc(n,'In den Nebellanden liegen Schätze, die kein Auge sieht. Nimm meine Tropfen, dann glitzern sie für dich.',()=>[{l:'Nebelsicht-Tropfen',pr:STACK.nebelsicht.price,f:buyStack('nebelsicht')}])}:null);
const RUNEN={blitz:['Blitzrune','25 % Chance auf 150 % Schaden'],frost:['Frostrune','Treffer verlangsamen Gegner'],leben:['Lebensrune','6 % des Schadens heilen dich']};
G.V57SVC.push(n=>n.id==='smith_schild'?{l:'Runen einsetzen →',f:()=>svc(n,'Walkürenrunen, geschmiedet im Sturm. Eine Rune pro Waffe – eine neue ersetzt die alte.',()=>{const w=P.eq.weapon;if(!w)return[{l:'(Du hast keine Waffe angelegt.)',f:()=>false}];return Object.keys(RUNEN).map(k=>({l:`${RUNEN[k][0]} in ${w.name} (${RUNEN[k][1]})`,pr:Math.round(200+lv()*15),f:()=>{w.rune=k;w.runeN=RUNEN[k][0];G.toast(`${RUNEN[k][0]} leuchtet auf deiner Waffe.`,'#80d8ff',true);sfx('anvil');}}));})}:null);
G.V57SVC.push(n=>n.id==='wuffel'?{l:'Tiergefährte →',f:()=>svc(n,P.comp?`Dein ${P.comp.k==='wolf'?'Wolf':'Fuchs'} hört auf dich. Er kämpft an deiner Seite und erholt sich, wenn er müde wird.`:'Das Fellvolk spricht mit den Tieren. Ich bringe dir einen jungen Wolf oder Fuchs, der dir folgt und mit dir kämpft.',()=>P.comp?[{l:'Gefährten entlassen',f:()=>{P.comp=null;G.COMP=null;G.toast('Dein Gefährte kehrt in den Wald zurück.','#ccc');}}]:[{l:'Wolf als Gefährte (stark)',pr:Math.round(300+lv()*20),f:()=>{P.comp={k:'wolf'};G.COMP=null;G.toast('Ein junger Wolf folgt dir jetzt!','#ffd54a',true);}},{l:'Fuchs als Gefährte (schnell)',pr:Math.round(250+lv()*16),f:()=>{P.comp={k:'fox'};G.COMP=null;G.toast('Ein junger Fuchs folgt dir jetzt!','#ffd54a',true);}}])}:null);
const AXT=()=>({l:'Axt',pr:40,f:()=>{if(!addItem(mkStack('axt',1))){G.toast('Inventar voll.','#ff8a80');return false;}G.toast('Gekauft: Axt – jetzt kannst du Bäume fällen.','#ffd54a');}});
G.V57SVC.push(n=>n.id==='tarek'?{l:'Äxte →',f:()=>svc(n,'Eine gute Axt für Palmholz. Damit fällst du jeden Baum – und mit Holz reparierst du kaputte Stege überall im Land.',()=>[AXT()])}:null);
G.V57SVC.push(n=>n.id==='yasmin'?{l:'Gegengift →',f:()=>svc(n,'Mein Gegengift heilt jedes Wüstengift und schützt dich danach eine Weile. Nimm es mit, bevor du in die tiefe Wüste gehst – Skorpione verzeihen nichts.',()=>[{l:'Gegengift',pr:STACK.gegengift.price,f:buyStack('gegengift')}])}:null);
G.V57SVC.push(n=>n.id==='bertolt'?{l:'Laternen und Äxte →',f:()=>svc(n,'Meine Laterne brennt mit Schwarzeichenkohle – heller als jede Fackel. Nebelwesen und Geister hassen dieses Licht. Und eine Axt für Schwarzeiche hab ich auch.',()=>[{l:'Köhlerlaterne',pr:STACK.laterne.price,f:buyStack('laterne')},AXT()])}:null);
G.V57SVC.push(n=>n.id==='runa'?{l:'Äxte →',f:()=>svc(n,'Schwarzeiche frisst schlechte Äxte. Meine halten.',()=>[AXT()])}:null);
G.V57SVC.push(n=>n.id==='anselm'&&MOR?{l:'Botenraben →',f:()=>svc(n,'Meine Raben fliegen weiter, als ein Mensch in einer Woche geht. Lass einen frei, und er zeigt dir, was hinter dem Horizont liegt.',()=>[{l:'Botenrabe',pr:STACK.rabe.price,f:buyStack('rabe')}])}:null);
G.V57SVC.push(n=>n.id==='wenda'&&MOR?{l:'Giftküche →',f:()=>svc(n,'Ein Schluck Schattentrank, und für einen Atemzug bist du nur noch ein Gerücht. Gegner sehen dich nicht – bis du zuschlägst.',()=>[{l:'Schattentrank',pr:STACK.schattentrank.price,f:buyStack('schattentrank')},{l:'Gegengift',pr:STACK.gegengift.price,f:buyStack('gegengift')}])}:null);
// --- Tiergefährte ---
G.compTick=dt=>{if(!P.comp||P.dead){G.COMP=null;return;}if(G.room){if(G.COMP)G.COMP.hide=1;return;}let c=G.COMP;if(!c||c.k!==P.comp.k){c=G.COMP=mkMonster(P.comp.k,P.level,P.x-30,P.y+20);c.k=P.comp.k;c.comp=1;c.passive=true;c.name=P.comp.k==='wolf'?'Dein Wolf':'Dein Fuchs';c.atk=0;}c.hide=0;c.lvl=P.level;
 let tg=null,bd=220;for(const m of G.mons){if(m.dead||m.passive&&!m.aggro)continue;const d=Math.hypot(m.x-P.x,m.y-P.y);if(d<bd){bd=d;tg=m;}}
 const tx=tg?tg.x:P.x-28*(P.fx||0)-20,ty=tg?tg.y:P.y-28*(P.fy||1);const dx=tx-c.x,dy=ty-c.y,d=Math.hypot(dx,dy)||1;const far=Math.hypot(P.x-c.x,P.y-c.y);if(far>520){c.x=P.x-20;c.y=P.y+20;}
 const sp=(P.comp.k==='fox'?260:220)*(tg?1:Math.min(1.4,far/120+.3));const stop=tg?(tg.r||12)+14:24;c.moving=d>stop;c.mvg=c.moving?1:0;if(c.moving){c.x+=dx/d*sp*dt;c.y+=dy/d*sp*dt;c.fx=dx/d;c.fy=dy/d;c.anim+=dt*1.6;}
 c.atk=(c.atk||0)-dt;if(tg&&d<=stop+6&&c.atk<=0){c.atk=P.comp.k==='fox'?.55:.8;const S=G.S||calc();hitMonster(tg,Math.max((S.total||10)*(P.comp.k==='wolf'?.45:.32),5),false,{ally:1});c.swing=.2;}};
// --- Kaputte Stege: mit Holz reparieren ---
let STEG=null;const stegSites=()=>{if(STEG)return STEG;STEG=[];const okL=(x,y)=>{const t=tileAt(x,y);return t!==T.WATER&&!SOLIDS[t];};for(let y=30;y<H-30&&STEG.length<10;y+=3)for(let x=30;x<WW-30&&STEG.length<10;x+=2){if(tileAt(x,y)!==T.WATER||okL(x-1,y)===false)continue;
  let L=0;while(tileAt(x+L,y)===T.WATER&&L<6)L++;if(L<2||L>4||!okL(x+L,y)||!okL(x-1,y))continue;const b=biome(x,y);if(b==='village'||townAt(x,y)||cV(x,y)<RV+20||h2(x,y,77)>.06)continue;
  if(STEG.some(s=>Math.hypot(s.x-x,s.y-y)<90))continue;let br=false;for(let yy=y-25;yy<=y+25&&!br;yy++)for(let xx=x-25;xx<=x+25;xx++)if(tileAt(xx,yy)===T.BRIDGE){br=true;break;}if(br)continue;STEG.push({id:x+'_'+y,x,y,L});}return STEG;};
const stegBuild=s=>{BRX.clear();for(let i=0;i<s.L;i++){setTileMod(s.x+i,s.y,T.BRIDGE);G.dirtyTile(s.x+i,s.y);}};
G.v57Sites=()=>[stegSites(),hidSites()];G.v57Steg=()=>{const S=stegSites();P.stege=P.stege||{};for(const s of S)if(P.stege[s.id]&&tileAt(s.x,s.y)===T.WATER)stegBuild(s);};
// --- Verborgene Schätze in den Nebellanden ---
let HID=null;const hidSites=()=>{if(HID)return HID;HID=[];for(let i=0;i<4000&&HID.length<8;i++){const x=40+Math.floor(h2(i,5,91)*(WW-80)),y=40+Math.floor(h2(i,7,93)*(H-80));if(biome(x,y)!=='mist'||townAt(x,y))continue;const t=tileAt(x,y);if(SOLIDS[t]||t===T.WATER)continue;if(HID.some(s=>Math.hypot(s.x-x,s.y-y)<40))continue;HID.push({id:'h'+x+'_'+y,x,y});}return HID;};
let sparkT=0;G.v57Spark=dt=>{if(G.room||!hasB('nebel'))return;sparkT-=dt;if(sparkT>0)return;sparkT=.12;P.hidden=P.hidden||{};for(const s of hidSites()){if(P.hidden[s.id])continue;const wx=(s.x+.5)*TILE,wy=(s.y+.5)*TILE;if(Math.hypot(wx-P.x,wy-P.y)>TILE*16)continue;G.parts.push({x:wx+rnd(-10,10),y:wy+rnd(-6,6),z:rnd(4,26),vx:0,vy:0,vz:rnd(10,30),life:.7,c:Math.random()<.5?'#e1f5fe':'#fff59d'});}};
// Interaktion
const _et=G.extraTarget;G.extraTarget=(best,bd)=>{const r=_et(best,bd);if(G.room)return r;const near=(x,y)=>Math.hypot((x+.5)*TILE-P.x,(y+.5)*TILE-P.y);
 for(const s of stegSites()){if(P.stege&&P.stege[s.id])continue;if(near(s.x-1,s.y)<46)return{k:'steg',s,x:s.x-1,y:s.y};if(near(s.x+s.L,s.y)<46)return{k:'steg',s,x:s.x+s.L,y:s.y};}
 if(hasB('nebel'))for(const s of hidSites()){if(P.hidden&&P.hidden[s.id])continue;if(near(s.x,s.y)<44)return{k:'hidden',s,x:s.x,y:s.y};}return r;};
const _el=G.extraLabel;G.extraLabel=t=>t.k==='steg'?['🪵',countItem('holz')>=6?'Steg reparieren (6 Holz)':'Kaputter Steg – 6 Holz nötig']:t.k==='hidden'?['💎','Verborgenen Schatz bergen']:_el(t);
const _ea=G.extraAct;G.extraAct=t=>{if(t.k==='steg'){if(countItem('holz')<6){G.toast('Ein kaputter Steg. Mit 6 Holz könntest du ihn reparieren (Bäume fällen, die Axt gibt es in der Schmiede).','#ffcc80');return true;}removeItem('holz',6);P.stege=P.stege||{};P.stege[t.s.id]=1;stegBuild(t.s);sfx('hit');gainXP(Math.round(xpNeed(P.level)*.12));G.toast('Der Steg ist repariert – ein neuer Weg ist frei!','#c5e1a5',true);return true;}
 if(t.k==='hidden'){P.hidden=P.hidden||{};P.hidden[t.s.id]=1;const L=Math.max(P.level,zoneLevel(t.s.x,t.s.y));give(lootItem(pick(ALLK),L+1,Math.random()<.35?4:3,{src:'Verborgener Schatz'}));P.gold+=Math.round((80+L*12)*G.D().gold);sfx('coin');G.toast('Ein verborgener Schatz!','#fff59d',true);return true;}return _ea(t);};
}

// v58: Startpositionen entzerren – kein NPC steht in einem anderen
{const L=NPCS.filter(n=>!n.loc&&n.x<WW*TILE);for(let i=0;i<L.length;i++){const a=L[i];if(!L.some((b,j)=>j!==i&&j<i&&Math.hypot(a.x-b.x,a.y-b.y)<24))continue;const tx0=Math.floor(a.x/TILE),ty0=Math.floor(a.y/TILE);let done=false;
 for(let r=1;r<=4&&!done;r++)for(let oy=-r;oy<=r&&!done;oy++)for(let ox=-r;ox<=r&&!done;ox++){if(Math.max(Math.abs(ox),Math.abs(oy))!==r)continue;const tx=tx0+ox,ty=ty0+oy;if(!walkTile(tx,ty))continue;const cx=(tx+.5)*TILE,cy=(ty+.5)*TILE;if(L.some(b=>b!==a&&Math.hypot(b.x-cx,b.y-cy)<26))continue;a.x=cx;a.y=cy;if(a.hx!=null){a.hx=cx;a.hy=cy;}a.tx=tx;a.ty=ty;done=true;}}}

// ===== v59 Etappe 2: eigene Gegner je Startgebiet (Wüste, Moor, Wiese) mit eigenen Angriffsmustern =====
{
Object.assign(MT,{
 schrecke:{n:'Wiesenschrecke',c:'#7aa83a',r:12,scale:1.35,spd:150,hp:.6,dmg:.8,xp:1,lv:[2,8],shape:'hopper',sk:['leap'],b:'m',only:['meadow'],lg:'beast'},
 steppenwolf:{n:'Steppenwolf',c:'#a08a64',r:12,spd:152,hp:.95,dmg:1,xp:1.2,lv:[6,14],shape:'wolf',var:'steppe',sk:['leap','howl','circle'],pack:2,b:'m',only:['meadow'],lg:'beast'},
 dornhirsch:{n:'Dornhirsch',c:'#7a5a3a',r:15,spd:128,hp:1.5,dmg:1.2,xp:1.5,lv:[5,14],shape:'deer',ai:'charge',terr:1,b:'m',only:['meadow'],lg:'beast'},
 buffalo:{n:'Panzerbüffel',c:'#4a3a2e',r:22,spd:120,hp:2.5,dmg:1.4,xp:2,lv:[8,16],shape:'buffalo',ai:'charge',b:'',lg:'beast'},
 guerteltier:{n:'Sandgürteltier',c:'#b8946a',r:12,spd:108,hp:1.3,dmg:1,xp:1.2,lv:[4,14],shape:'armadillo',sk:['roll'],shell:1,b:'m',only:['dune'],lg:'beast'},
 krabbler:{n:'Dünenkrabbler',c:'#a8885a',r:13,spd:118,hp:1.1,dmg:1.1,xp:1.3,lv:[5,16],shape:'crawler',sk:['ambush','leap'],b:'m',only:['dune'],lg:'venom'},
 glutgeist:{n:'Glutgeist',c:'#ff7a2a',r:12,spd:130,hp:.9,dmg:1.2,xp:1.4,lv:[20,44],shape:'ghost',var:'ember',sk:['blink','gust'],burn:1,b:'ae',only:['ash','desert'],lg:'spirit'},
 schleicher:{n:'Schilfschleicher',c:'#4a6a3a',r:12,spd:140,hp:1,dmg:1.1,xp:1.3,lv:[5,16],shape:'lizard',var:'reed',sk:['ambush','leap'],b:'m',only:['heath'],lg:'beast'},
 irrjaeger:{n:'Irrlichtjäger',c:'#a8f0c8',r:12,spd:120,hp:1,dmg:1.1,xp:1.5,lv:[8,18],shape:'ghost',var:'lure',sk:['pull','blink'],night:1,b:'m',only:['heath'],lg:'spirit'},
 muecken:{n:'Mückenschwarm',c:'#3a3428',r:9,spd:165,hp:.35,dmg:.5,xp:.6,lv:[2,12],shape:'mosquito',scale:.6,fly:1,vamp:1,pack:3,b:'m',only:['heath'],lg:'beast'}});
MT.wmumie=Object.assign({},MT.mummy,{n:'Wüstenmumie',lv:[8,16],b:'m',only:['dune'],night:1});
MT.moorleiche=Object.assign({},MT.grabghul||MT.zombie,{n:'Moorleiche',c:'#3a4030',skin:'#7a8268',lv:[3,16],b:'m',only:['heath']});if(MT.grabghul){MT.grabghul.b='';}
if(MT.unicorn)MT.unicorn.noheath=1;for(const k of ['schrecke','steppenwolf','dornhirsch'])MT[k].nodune=1;
// Gestalt und Verhalten je Reich: gleiche Art (damit Quests zählen), aber ganz anderes Tier
const RV={sah:{rabbit:{n:'Wüstenspringmaus',c:'#d8b884',var:'jerboa',flee:1},rat:{n:'Riesenskarabäus',c:'#2e3a4a',shape:'beetle',sk:['roll']},boar:{n:'Wüstenwaran',c:'#8a7a52',shape:'lizard',var:'waran',poison:1,sk:['leap'],ai:'melee'},
  fox:{n:'Fennek',c:'#e8d2a0',var:'fennec',hitrun:1,scale:.85},wolf:{n:'Hyäne',c:'#b8995e',var:'hyena'},kobold:{n:'Staubgeist',c:'#d8c49a',shape:'ghost',var:'dust',ai:'melee',sk:['gust','blink']},
  wasp:{n:'Aasgeier',c:'#3a2e26',shape:'vulture',fly:1,sk:['leap'],carrion:1},trapper:{n:'Wüstenräuber',c:'#a8703a',sk:['sand'],scale:1.25},thornvine:{n:'Sandviper',c:'#c8a060',shape:'snake',scale:1.5,ai:'melee',sk:['ambush','leap'],poison:1},
  greydwarf:{n:'Wüstenräuber-Schleuderer',c:'#8a5a2a',sk:['sand'],scale:1.2},bandit:{n:'Dünenräuber',c:'#a8703a',sk:['sand']},archer:{n:'Dünenschütze',c:'#8a6a3a'},spider:{n:'Wüstenspinne',c:'#8a6a40'},bear:{n:'Sandbär',c:'#a07848'}},
 mor:{rabbit:{n:'Moorkröte',c:'#5a6a3a',shape:'toad',scale:1.35,sk:['pull'],ai:'melee'},rat:{n:'Sumpfegel',c:'#3a2a30',shape:'leech',vamp:1,sk:['grab']},boar:{n:'Schnappschildkröte',c:'#4a5a3a',shape:'turtle',shell:1,ai:'melee'},
  fox:{n:'Moorhund',c:'#2e3036',var:'moor',sk:['vanish','leap']},wolf:{n:'Sumpfkrokodil',c:'#3e4a32',shape:'croc',sk:['ambush'],ai:'melee'},kobold:{n:'Giftpilz',c:'#8a3a5a',shape:'mushroom',sk:['spores'],ai:'ranged',shot:{c:'#a8e060',spd:220,cd:2.4,kind:'spore',poison:1,mul:.8},scale:1},
  wasp:{n:'Blutmücke',c:'#5a2a2a',shape:'mosquito',vamp:1,scale:1.5},trapper:{n:'Moorkultist',c:'#3a3a2a',ai:'ranged',shot:{c:'#7be07f',spd:240,cd:2.2,kind:'flask',poison:1},scale:1.25},thornvine:{n:'Rankenwesen',c:'#3a5a2a'},
  greydwarf:{n:'Moorritter',c:'#5a4a3a',ai:'melee',scale:1.3},bandit:{n:'Moorkultist',c:'#3a3a2a'},archer:{n:'Moorkultist-Giftwerfer',c:'#2e3a2a'},spider:{n:'Moorspinne',c:'#2a2a22'},bear:{n:'Moderbär',c:'#3a3026'}}};
G.RVAR=RV;/* G.RV ist der Radius der Hauptstadt und darf nicht überschrieben werden */
const applyRV=(m,v,cor)=>{if(!v)return;const t=Object.assign({},m.t);for(const k of ['sk','poison','vamp','shell','carrion','hitrun','shot','fly'])if(v[k]!==undefined)t[k]=v[k];m.t=t;if(v.ai){m.ai=v.ai==='melee'?null:v.ai;if(v.ai==='ranged'){m.shotCd=m.shotCd||1;m.strafe=m.strafe||(Math.random()<.5?1:-1);}}
 m.name=(cor?(/e$/.test(v.n)||/(kröte|mücke|spinne|maus)$/i.test(v.n)?'Verdorrte ':'Verdorrter '):'')+v.n;m.c=v.c;if(v.shape)m.shape=v.shape;if(v.var)m.var=v.var;if(v.scale)m.scale=(m.scale||1)*v.scale;if(v.flee&&!cor)m.flee=1;if(v.fly)m.fly=1;if(t.sk&&t.sk.indexOf('ambush')>=0)m.hid=1;};
const landOf=(x,y,m)=>{if(m&&m.sahWave)return'sah';if(m&&m.morWave)return'mor';if(x>=WW*TILE){const r=G.room;return r&&r.sah?'sah':r&&r.mor?'mor':null;}const b=biome(Math.floor(x/TILE),Math.floor(y/TILE));return b==='dune'?'sah':b==='heath'?'mor':null;};
G.sahSkin=(m,x,y)=>{if(landOf(x,y,m)==='sah')applyRV(m,RV.sah[m.type],m.cor);if(m.t.sk&&m.t.sk.indexOf('ambush')>=0&&m.hid==null)m.hid=1;};
G.morSkin=(m,x,y)=>{if(landOf(x,y,m)==='mor')applyRV(m,RV.mor[m.type],m.cor);if(m.t.sk&&m.t.sk.indexOf('ambush')>=0&&m.hid==null)m.hid=1;};
{const R=SAH?RV.sah:MOR?RV.mor:null;if(R)for(const k in R)RSK_G[k]=R[k].n;}
// Biom-Bosse
for(const k of ['fenris','keiler'])if(BOSSES[k])BOSSES[k].only=null;
BOSSES.bueffel={n:'Der Panzerbüffel',base:'buffalo',c:'#3a2e26',r:34,lv:[8,16],b:'m',only:['meadow'],abil:['charge','slam','sweep','quake'],loot:[{k:'warhammer',name:'Büffelhornhammer',f:'melee'},{set:'waechter',s:'chest',name:'Büffelhaut-Panzer',f:'defp'},{t:'amulet',name:'Horn des Steppenherrn',f:'hp'}]};
if(SAH)BOSSES.duenen={n:'Der Dünenverschlinger',base:'sandwurm',c:'#b08a50',r:40,lv:[8,16],b:'m',only:['dune'],abil:['quake','summon'],minion:'krabbler',loot:[{k:'greatsword',name:'Zahn des Verschlingers',f:'melee'},{t:'ring',name:'Ring aus Wüstenglas',f:'crit'},{set:'nomade',s:'boots',name:'Dünenläufer',f:'spd'}]};
if(MOR)BOSSES.hueter={n:'Der versunkene Hüter',base:'treant',c:'#2e3a22',r:36,lv:[8,16],b:'m',only:['heath'],abil:['pull','summon','quake','line'],minion:'thornvine',loot:[{k:'staff',name:'Wurzelstab des Hüters',f:'spell'},{t:'amulet',name:'Herz des Moores',f:'regen'},{set:'grabwacht',s:'legs',name:'Moorwurzel-Beinschienen',f:'defp'}]};
// --- Verhalten ---
G.blindT=0;let push=null;
G.v58Pre=(m,dt)=>{const dx=P.x-m.x,dy=P.y-m.y,d=Math.hypot(dx,dy)||1;
 if(m.hid){m.mvg=0;if(d<85&&!P.dead){m.hid=0;m.aggro=true;m.provoked=true;m.st='wind';m.stT=.25;m.ddx=dx/d;m.ddy=dy/d;sfx('aggro',{type:m.type,x:m.x,y:m.y});for(let i=0;i<14;i++)G.parts.push({x:m.x+rnd(-14,14),y:m.y+rnd(-8,8),z:4,vx:rnd(-80,80),vy:rnd(-80,10),vz:60,g:1,life:.7,c:m.shape==='croc'?'#6a8a7a':'#c8a870'});G.floats.push({x:m.x,y:m.y-m.r-14,t:'Hinterhalt!',c:'#ffab91',life:1});}
  else{if(Math.random()<.04)G.parts.push({x:m.x+rnd(-10,10),y:m.y+rnd(-6,6),z:2,vx:0,vy:0,vz:12,life:.6,c:m.shape==='croc'?'#9ab8a8':'#d8c49a'});return true;}}
 if(m.invT>0)m.invT-=dt;if(m.rollT>0)m.rollT-=dt;
 if(m.t.carrion&&!m.aggro&&!P.dead&&G.S&&P.hp<G.S.maxhp*.5&&d<520&&!m.room){m.aggro=true;m.provoked=true;G.floats.push({x:m.x,y:m.y-m.r-16,t:'wittert Schwäche',c:'#ffab91',life:1});}
 if(m.t.hitrun){if(m.swing>.2&&!m._hr){m._hr=1;m.kx=-dx/d*320;m.ky=-dy/d*320;}if(m.swing<=0)m._hr=0;}
 if(m.flee&&m.var==='jerboa'&&Math.random()<.05){m.kx+=rnd(-180,180);m.ky+=rnd(-180,180);}
 return false;};
G.v58Sk=(m,dt,d,dx,dy)=>{const sk=m.t.sk||[];const o=[];if(sk.indexOf('roll')>=0&&d>60&&d<280)o.push('roll');if(sk.indexOf('gust')>=0&&d<150)o.push('gust');if(sk.indexOf('sand')>=0&&d<170&&d>40)o.push('sand');if(sk.indexOf('vanish')>=0&&d<260)o.push('vanish');if(sk.indexOf('spores')>=0&&d<260)o.push('spores');if(sk.indexOf('circle')>=0&&d<200&&d>60)o.push('circle');
 if(!o.length||Math.random()<.35)return false;const a=pick(o);
 if(a==='roll'){m.st='wind';m.stT=.5;m.ddx=dx/d;m.ddy=dy/d;m.rollT=1.1;m.skCd=rnd(3.5,5);G.floats.push({x:m.x,y:m.y-m.r-12,t:'rollt sich ein!',c:'#ffcc80',life:.8});return true;}
 if(a==='gust'){m.skCd=rnd(5,7);m.swing=.3;G.teles.push({x:m.x,y:m.y,r:120,t:.6,max:.6,dmg:m.dmg*.5,lvl:m.lvl,c:m.var==='ember'?'255,140,60':'220,200,150',type:'phys',ring:1,burn:m.t.burn});setTimeout(()=>{if(Math.hypot(P.x-m.x,P.y-m.y)<130&&!P.dead){push={x:(P.x-m.x)/(Math.hypot(P.x-m.x,P.y-m.y)||1),y:(P.y-m.y)/(Math.hypot(P.x-m.x,P.y-m.y)||1),t:.3};}},600);return true;}
 if(a==='sand'){shoot(m,dx,dy,{c:'#d8c49a',spd:330,kind:'sand',mul:.3,blind:1});m.skCd=rnd(5,7);m.swing=.25;return true;}
 if(a==='vanish'){m.invT=2.2;m.skCd=rnd(6,8);for(let i=0;i<12;i++)G.parts.push({x:m.x,y:m.y,z:12,vx:rnd(-60,60),vy:rnd(-60,60),life:.6,c:'#8a8a9a',smoke:1});return true;}
 if(a==='spores'){G.teles.push({x:P.x,y:P.y,r:46,t:.9,max:.9,dmg:m.dmg*.5,lvl:m.lvl,c:'170,220,90',type:'magic',poison:1});m.skCd=rnd(4,6);m.swing=.3;return true;}
 if(a==='circle'){const s=Math.random()<.5?1:-1;m.kx=-dy/d*260*s;m.ky=dx/d*260*s;m.skCd=rnd(2,3.5);return true;}return false;};
G.v58Frame=dt=>{if(G.blindT>0)G.blindT-=dt;if(push&&!P.dead){const s=520*dt;const nx=P.x+push.x*s,ny=P.y+push.y*s;if(canMove(nx,P.y,10))P.x=nx;if(canMove(P.x,ny,10))P.y=ny;push.t-=dt;if(push.t<=0)push=null;}};
{const _hp=G.v57HP;G.v57HP=(dmg,src)=>{dmg=_hp?_hp(dmg,src):dmg;if(src&&src.blind){G.blindT=2.6;P.slow=Math.max(P.slow||0,.8);G.floats.push({x:P.x,y:P.y-40,t:'Sand in den Augen!',c:'#ffe0a0',life:1});}return dmg;};}
{const _hm=G.v57HM;G.v57HM=(m,dmg,cr,o)=>{dmg=_hm?_hm(m,dmg,cr,o):dmg;if(m.t.shell&&o&&o.pl){const dx=P.x-m.x,dy=P.y-m.y,d=Math.hypot(dx,dy)||1;if((m.fx||0)*dx/d+(m.fy||0)*dy/d>.35||m.st==='dash'||m.st==='wind'){dmg*=.35;if(Math.random()<.5)G.floats.push({x:m.x,y:m.y-m.r-12,t:'Panzer!',c:'#cfd8dc',life:.6});}}if(m.invT>0)m.invT=0;return dmg;};}
}
// ===== v59: eigene Startquests und Texte je Reich (keine Wolfsplage bei Hyänen, kein Bauer, der über Wölfe schimpft und Ratten meint) =====
{const jo=npcById('jorg');if(jo&&!SAH&&!MOR){jo.greet=['Diese verflixten Riesenratten …','Mein Korn! Alles angefressen!'];jo.persona=jo.persona.replace('über Wölfe','über Riesenratten');}}
Object.assign(SQ,{
 jorg_s:{npc:'jorg',n:'Schrecken im Weizen',lv:3,kill:'schrecke',cnt:6,req:()=>!SAH&&!MOR,give:'Erst die Ratten, jetzt diese Wiesenschrecken! Die springen aus dem hohen Gras und fressen die Ähren kahl. Erschlag sechs von ihnen.',done:'Ruhe im Feld. Du bist schneller als die Biester – das will was heißen.',rw:{gold:35,stack:['bread',2]}},
 hedwig_d:{npc:'hedwig',n:'Der Dornhirsch',lv:8,kill:'dornhirsch',cnt:3,req:()=>!SAH&&!MOR,give:'Ein Dornhirsch hat sein Revier direkt an meinem Kräuterhang. Wer zu nah kommt, wird aufgespießt. Drei sind es inzwischen. Vertreib sie, aber pass auf ihr Geweih auf.',done:'Mein Hang ist wieder frei. Hier, Kindchen, für deine Mühe.',rw:{gold:90,it:['amulet',1,'Hirschhorn-Anhänger']}},
 sah_viper:{npc:'hedwig',n:'Vipern am Brunnen',lv:3,kill:'thornvine',cnt:5,req:()=>SAH,give:'Sandvipern liegen im Sand rund um die Brunnen vor der Stadt und warten, bis jemand Wasser holt. Man sieht sie erst, wenn es zu spät ist! Erschlag fünf von ihnen – und schau genau hin, wo der Sand sich bewegt.',done:'Fünf Vipern weniger. Die Wasserträgerinnen können wieder atmen.',rw:{gold:40,stack:['wasser',2]}},
 sah_geier:{npc:'mia',n:'Geier über der Karawane',lv:5,kill:'wasp',cnt:6,req:()=>SAH,give:'Die Aasgeier folgen jeder Karawane und stürzen sich auf jeden, der schwach wird. Mein Onkel wurde letzte Woche fast gefressen! Holst du sechs vom Himmel?',done:'Danke! Mein Onkel sagt, er spendiert dir eine Dattel. Nur eine. Er ist geizig.',rw:{gold:45,stack:['bread',2]}},
 sah_guertel:{npc:'holger',n:'Panzer für die Wache',lv:6,kill:'guerteltier',cnt:5,req:()=>SAH,give:'Sandgürteltiere rollen sich ein und rammen dich wie ein Rammbock. Ihr Panzer ist hart wie Leder – genau richtig für Schildbezüge. Erleg fünf, und ich zahle gut.',done:'Fünf Panzer! Die Wache wird sich freuen.',rw:{gold:70,it:['chest',1,'Gürteltierpanzer']}},
 sah_krabbler:{npc:'otto',n:'Etwas unter dem Sand',lv:8,kill:'krabbler',cnt:6,req:()=>SAH,give:'Händler verschwinden in den Dünen – einfach weg. Ich glaube, da gräbt sich etwas ein und greift von unten an. Dünenkrabbler, sagen die Alten. Finde und töte sechs von ihnen.',done:'Sechs! Die Händlerstraße ist wieder sicherer. Danke, Fremder.',rw:{gold:110,it:['boots',1,'Krabbler-Sandalen']}},
 mor_muecke:{npc:'hedwig',n:'Blutmücken am Kräuterbeet',lv:3,kill:'wasp',cnt:6,req:()=>MOR,give:'Diese Blutmücken! So groß wie eine Faust und durstiger als Wirt Bastian. Sie saugen jeden aus, der in meinem Kräuterbeet arbeitet. Erschlag sechs von ihnen, Kindchen.',done:'Endlich kann ich wieder Kräuter schneiden, ohne auszubluten. Nimm das.',rw:{gold:40,stack:['potion',2]}},
 mor_leiche:{npc:'berta',n:'Die Toten im Moor',lv:5,kill:'moorleiche',cnt:6,req:()=>MOR,give:'Mein Mann liegt da draußen im Moor. Und jetzt … jetzt steht er manchmal auf. Die Moorleichen packen jeden, der vorbeigeht. Erlöse sechs von ihnen. Ich hoffe, er ist dabei.',done:'Danke. Vielleicht findet er jetzt Ruhe.',rw:{gold:60,it:['ring',1,'Ehering aus dem Moor']}},
 mor_schleicher:{npc:'holger',n:'Schleicher im Schilf',lv:6,kill:'schleicher',cnt:5,req:()=>MOR,give:'Im Schilf am Stadtrand liegen Schilfschleicher auf der Lauer. Man sieht sie nicht, bis sie zuschnappen. Ich brauche ihre Haut für Stiefel. Fünf Stück!',done:'Fünf Häute. Die besten Stiefel von ganz Schwarzwall werden das.',rw:{gold:70,it:['boots',1,'Schleicherhaut-Stiefel']}},
 mor_irr:{npc:'anselm',n:'Falsche Lichter',lv:8,kill:'irrjaeger',cnt:4,req:()=>MOR,give:'Nachts tanzen Lichter über dem Moor und locken Leute vom Weg. Wer ihnen folgt, kommt nicht wieder. Irrlichtjäger nennen wir sie. Erlösche vier von ihnen – aber folge ihnen nicht.',done:'Die Raben sagen, das Moor ist heute dunkler. Gut so.',rw:{gold:100,it:['amulet',1,'Rabenauge']}}});
const RT={sah:{jorg:{n:'Skarabäenplage',give:'Riesenskarabäen rollen mir nachts durch den Kornspeicher und fressen alles kahl! Wenn sie sich einrollen, rammen sie dich um. Erschlag acht von ihnen draußen in den Dünen.',done:'Endlich Ruhe im Speicher. Hier, für deine Mühe – und Fladenbrot aus der Backstube.'},
  hedwig:{n:'Waranbisse',give:'Ach, die Warane kriechen mir in den Kräutergarten, Kindchen, und ihr Biss ist giftig. Jag sechs von ihnen fort, ja?',done:'Du bist ein Schatz. Nimm diesen alten Ring, er hat meinem Mann Glück gebracht.'},
  holger_r:{n:'Skarabäen im Holzlager',give:'Riesenskarabäen fressen mir die letzten Bretter an, die der Drache übrig gelassen hat. Erschlag acht von ihnen, bevor nur noch Sägemehl übrig ist.',done:'Endlich Ruhe im Lager! Mehr Holz hab ich leider nicht – Palmholz gibt es erst draußen in Palmengrund, wo die Holzfäller mit ihren Äxten sitzen.'},
  matthes_f:{n:'Fenneks im Hühnerstall',give:'Fenneks schleichen nachts in meinen Stall, schnappen sich ein Huhn und sind weg, bevor du blinzelst. Erleg sechs von ihnen.',done:'Ruhe im Stall! Die Hühner danken dir. Und ich auch.'},
  linde_k:{n:'Springmäuse im Karottenbeet',give:'Die Wüstenspringmäuse fressen mir das ganze Karottenbeet kahl! Sie springen im Zickzack davon, wenn man sie jagt. Erwisch acht von ihnen – dann verkaufe ich dir auch Karotten.',done:'Mein Beet steht wieder! Ab heute bekommst du bei mir Karotten. Kamele lieben sie übrigens – frag mal den Stallmeister.'},
  edwin_k:{n:'Staubgeister',give:'Staubgeister wirbeln über die Dünen und werfen meine Vermesser um. Wie soll ich so eine Karte zeichnen? Erledige acht von ihnen.',done:'Endlich kann ich wieder messen! Nimm dieses Amulett, ein alter Kompassstein.'},
  jorg_h:{n:'Waranschuppen',hint:'Trophäen von Waranen',give:'Die Warane haben mir den halben Acker zerwühlt. Bring mir zwei Waranschuppen als Beweis, dass sie bezahlt haben.',done:'Zwei Schuppen! Die hänge ich übers Tor, als Warnung für die anderen.'},
  bertram_w:{n:'Hyänen vor dem Tor',give:'Ein Hyänenrudel streift nachts vor dem Tor herum und lacht uns aus. Erlege zehn von ihnen.',done:'Zehn Hyänen! Jetzt lacht keiner mehr.'}},
 mor:{fiete_f:{give:'Seit die Raben die Kornspeicher geplündert haben, essen die Leute nur noch dünnen Brei. Bring mir vier Forellen aus dem Moorwasser – ich koche eine Suppe für die ganze Unterstadt.'},holger_h:{give:'Das Moor hat mir die halbe Palisade weggefressen, alles fault hier. Jetzt, wo du eine Axt kriegen kannst: Bring mir acht Holz, dann zimmere ich das Tor neu.'},bernd_k:{give:'In der Unterstadt hungern die Torfstecher. Bring mir fünf Köpfe Kohl, dann gibt es Eintopf für alle, die nichts mehr haben.',done:'Fünf Kohlköpfe! Der Eintopf reicht für zwei Tage. Danke, Fremder vom Galgen.'},lukas:{done:'Meine Laute! Hör nur: „Der vom Galgen kam, und die Raben flohen …“ Nimm das, als Dank.'},jorg:{n:'Egelplage',give:'Sumpfegel kriechen mir aus dem Graben in die Scheune und saugen sich an meinen Kühen fest! Erschlag acht von den Biestern draußen im Moor.',done:'Endlich Ruhe in der Scheune. Hier, für deine Mühe – und ein Brot von Vitus.'},
  hedwig:{n:'Schnappschildkröten',give:'Ach, die Schnappschildkröten graben mir den Kräutergarten um, Kindchen. Von vorne beißt du dir an ihrem Panzer die Zähne aus – greif sie von der Seite an. Sechs Stück, ja?',done:'Du bist ein Schatz. Nimm diesen alten Ring, er hat meinem Mann Glück gebracht.'},
  holger_r:{n:'Egel im Holzlager',give:'Sumpfegel kriechen mir ins feuchte Holzlager und machen das Holz glitschig und faul. Erschlag acht von ihnen.',done:'Endlich Ruhe im Lager! Gutes Holz gibt es erst in Dornhag, wo die Holzfäller mit ihren Äxten sitzen.'},
  matthes_f:{n:'Moorhunde am Stall',give:'Moorhunde schleichen nachts um meinen Stall. Sie tauchen aus dem Nebel auf und verschwinden wieder. Erleg sechs von ihnen.',done:'Ruhe im Stall! Die Rappen danken dir. Und ich auch.'},
  linde_k:{n:'Kröten im Karottenbeet',give:'Moorkröten hocken in meinem Karottenbeet und fressen alles, was sie mit der Zunge erwischen – auch Finger! Verjag acht von ihnen, dann verkaufe ich dir Karotten.',done:'Mein Beet steht wieder! Ab heute bekommst du bei mir Karotten. Pferde lieben sie übrigens – frag mal Stallmeister Rappold.'},
  edwin_k:{n:'Giftpilze',give:'Giftpilze wachsen hier nicht nur – sie laufen! Und sie spucken Sporen auf meine Vermesser. Erledige acht von ihnen.',done:'Endlich kann ich wieder messen, ohne zu husten! Nimm dieses Amulett, ein alter Kompassstein.'},
  jorg_h:{n:'Panzerplatten',hint:'Trophäen von Schnappschildkröten',give:'Die Schnappschildkröten haben mir den halben Acker zerwühlt. Bring mir zwei Panzerplatten als Beweis, dass sie bezahlt haben.',done:'Zwei Platten! Die nagle ich übers Scheunentor.'},
  bertram_w:{n:'Krokodile am Graben',give:'Im Burggraben lauern Sumpfkrokodile und schnappen nach jedem, der zu nah kommt. Erlege zehn von ihnen.',done:'Zehn Krokodile! Der Graben ist wieder sicher.'}}};
{const R=SAH?RT.sah:MOR?RT.mor:null;if(R)for(const k in R)if(SQ[k])Object.assign(SQ[k],R[k]);
 if(SAH||MOR){const jo=npcById('jorg');if(jo)jo.greet=SAH?['Diese verflixten Skarabäen …','Mein Speicher! Alles angefressen!']:['Diese verfluchten Egel …','Meine Kühe sind ganz blutleer!'];
  const TROPH=SAH?{m_boar:'Waranschuppe',m_rat:'Skarabäuspanzer',m_rabbit:'Springmausfell',m_fox:'Fennekohr',m_wolf:'Hyänenzahn',m_wasp:'Geierfeder',m_spider:'Spinnenbein'}:{m_boar:'Panzerplatte',m_rat:'Egelhaut',m_rabbit:'Krötenhaut',m_fox:'Moorhundfell',m_wolf:'Krokodilzahn',m_wasp:'Mückenrüssel',m_spider:'Spinnenbein'};for(const k in TROPH)if(STACK[k])STACK[k].name=TROPH[k];}
 const PH=SAH?[['Wolfsplage','Hyänenplage'],['Rudel vor dem Tor','Hyänen vor dem Tor'],['Wölfe an der Koppel','Hyänen an der Koppel'],['Riesenratten','Riesenskarabäen'],['Riesenratte','Riesenskarabäus'],['Feldhasen','Wüstenspringmäuse'],['Kobold-Schleuderer','Staubgeister'],['Wildschweine','Warane'],['Wildschwein','Waran'],['Ratten','Skarabäen'],['Hasen','Springmäuse'],['Füchse','Fenneks'],['Keilerhauer','Waranschuppen']]
  :MOR?[['Wolfsplage','Krokodilplage'],['Rudel vor dem Tor','Krokodile am Graben'],['Wölfe an der Koppel','Krokodile an der Koppel'],['Wölfe reißen jede Nacht unsere Schafe! Draußen in den Sonnenwiesen jagen sie im Rudel.','Sumpfkrokodile reißen jede Nacht unsere Schafe am Ufer! Draußen im Moor lauern sie im Wasser.'],['Wölfe','Sumpfkrokodile'],['Wolf','Sumpfkrokodil'],['Riesenratten','Sumpfegel'],['Riesenratte','Sumpfegel'],['Feldhasen','Moorkröten'],['Kobold-Schleuderer','Giftpilze'],['Kobolde','Giftpilze'],['Wildschweine','Schnappschildkröten'],['Wildschwein','Schnappschildkröte'],['Keiler','Schnappschildkröten'],['Ratten','Egel'],['Hasen','Kröten'],['Füchse','Moorhunde'],['Fuchs','Moorhund'],['Keilerhauer','Panzerplatten']]:null;
 if(PH){PH.sort((a,b)=>b[0].length-a[0].length);const esc=s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');const RX=new RegExp('(?<![A-Za-zÄÖÜäöüß])('+PH.map(p=>esc(p[0])).join('|')+')(?![a-zäöüß])','g');const PM={};for(const [a,b] of PH)PM[a]=b;const base=G.wtx;G.wtx=s=>typeof s==='string'?base(s.replace(RX,k=>PM[k]||k)):s;}}

// ===================== v61: Meer + Wassertiefe =====================
{for(let y=0;y<H;y++)for(let x=seaCoast(y);x<WW;x++)map[y*W+x]=T.WATER;
 const isW=(x,y)=>map[y*W+x]===T.WATER;const fix=o=>{if(!o||o.tx==null||o.tx>=WW)return;let g=0;while(isW(o.tx,o.ty)&&g++<60)o.tx--;};(G.POI||[]).forEach(fix);(G.OCH||[]).forEach(fix);
 if(G.RUINS)G.RUINS=G.RUINS.filter(r=>!isW(r.x,r.y));
 const D=new Uint8Array(WW*H);function tiefe(){
 const q=new Int32Array(WW*H);let qh=0,qt=0;
 for(let y=0;y<H;y++)for(let x=0;x<WW;x++){if(!isW(x,y))continue;let sh=false;for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){const nx=x+dx,ny=y+dy;if(nx<0||ny<0||nx>=WW||ny>=H)continue;const t=map[ny*W+nx];if(t!==T.WATER&&t!==T.BRIDGE){sh=true;break;}}if(sh){D[y*WW+x]=1;q[qt++]=y*WW+x;}}
 while(qh<qt){const i=q[qh++],x=i%WW,y=(i-x)/WW,d=D[i];if(d>=24)continue;for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){const nx=x+dx,ny=y+dy;if(nx<0||ny<0||nx>=WW||ny>=H)continue;const j=ny*WW+nx;if(D[j]||!isW(nx,ny))continue;D[j]=d+1;q[qt++]=j;}}
 for(let i=0;i<WW*H;i++)if(!D[i]&&map[(Math.floor(i/WW))*W+i%WW]===T.WATER)D[i]=24;
 }
 teil('tiefe',kennung(tiefe,isW,String(summe(map)),[W,WW,H]),D,tiefe);
 G.wdep=(x,y)=>x<0||y<0||x>=WW||y>=H?0:D[y*WW+x];G.isSea=(x,y)=>x<WW&&x>=seaCoast(y)-1;}
// Zugriff für angriffe.js (eigene Boss-Fähigkeiten)
G.BX={hitPlayer,monBlocked,shoot,ABN};

// ===================== v70: Handwerk =====================
// Einfaches (Pfeile, Tee, Salbe, Tränke und die Werkbank selbst) entsteht überall im Inventar.
// Waffen, Schmuck, Pelzkleidung und Möbel (wb:1) brauchen eine Werkbank in der Nähe: die eigene oder die in Holgers Werkstatt.
// Alle Mengen, Stufen und Werte sind erste Annahmen zur Balance – hier zentral anpassen.
{const ST={werkbank:{i:'d_werkbank',ic:'🪚',n:'Werkbank',w:'die Werkbank'},schmelzofen:{i:'d_schmelzofen',ic:'🔥',n:'Schmelzofen',w:'den Schmelzofen'}},SID={d_werkbank:'werkbank',d_schmelzofen:'schmelzofen'};G.STATION=ST;
STACK.werkbank={name:'Werkbank',type:'tool',tool:'bench',ic:'🪚',sell:10,desc:'In die Hand nehmen und auf freien Boden stellen, im eigenen Haus oder draußen, auch außerhalb der Mauern. Daran stellst du Waffen, Schmuck, Pelzkleidung und Möbel her. Du kannst sie jederzeit wieder einpacken.'};
STACK.schmelzofen={name:'Schmelzofen',type:'tool',tool:'bench',ic:'🔥',sell:18,desc:'In die Hand nehmen und auf freien Boden stellen, zu Hause oder draußen. Darin wird aus Erz und Kohle ein Metallbarren. Du kannst ihn jederzeit wieder einpacken. In der Schmiede steht auch einer.'};
// Aufgestellte Werkbänke draußen liegen in P.vdeco.werk (Zeichnen, Kollision und Speichern wie bei der Dorf-Deko), im Haus bei den Möbeln.
const benches=()=>{if(G.room){if(G.room===HR)return homeItems().filter(it=>SID[it.i]).map(it=>({it,id:SID[it.i],home:1,x:HR.x0+it.x,y:HR.y0+it.y}));
  const o=[],r=G.room,all=(t,f)=>{for(let y=r.y0;y<r.y0+r.h;y++)for(let x=r.x0;x<r.x0+r.w;x++)if(tileAt(x,y)===t)f(x,y);};if(r===WERK)all(T.BENCH,(x,y)=>o.push({x,y,id:'werkbank',fix:1}));
  if(r.b){let amb=false;all(T.ANVIL,()=>amb=true);if(amb)all(T.HEARTH,(x,y)=>o.push({x,y,id:'schmelzofen',fix:1}));}return o;}// Esse in jeder Schmiede
 return ((P.vdeco&&P.vdeco.werk)||[]).map(it=>({it,id:SID[it.i],x:it.x,y:it.y}));};
const benchD=b=>Math.hypot((b.x+.5)*TILE-P.x,(b.y+.5)*TILE-P.y);
G.nearBench=id=>{let q=null,bd=TILE*2.4;for(const b of benches()){if(id&&b.id!==id)continue;const d=benchD(b);if(d<bd){bd=d;q=b;}}return q;};
const benchFits=(x,y)=>{if(Math.max(Math.abs((x+.5)*TILE-P.x),Math.abs((y+.5)*TILE-P.y))<TILE/2+11)return false;// nicht in den Spieler hinein
 if(G.room)return G.room===HR&&itemFits('d_werkbank',x-HR.x0,y-HR.y0,null,'home');
 if(x<1||y<1||x>=WW-1||y>=H-1||!walkTile(x,y)||G.farm.has(fk(x,y)))return false;const t=tileAt(x,y);
 if(t===T.WATER||t===T.TREE||t===T.DEAD||t===T.DOOR||t===T.BRIDGE||t===T.FIELD||t===T.CROP||t===T.WAYSTONE)return false;
 if((t===T.PATH||t===T.COBBLE)&&(G.townIdAt(x,y)||inCastle(x,y)||cV(x,y)<RV+1))return false;// Dorfwege, Türen und Tore bleiben frei
 if(BUILD.some(b=>b.door&&Math.abs(x-b.door.tx)<=1&&y>=b.y+b.h-1&&y<=b.y+b.h+1))return false;if(WAYS.some(w=>Math.hypot(w.tx-x,w.ty-y)<2)||G.GATEP.some(g=>Math.hypot(g.x-x,g.y-y)<4))return false;
 return !(VIDX.get(vchunk(x,y))||[]).some(it=>decoFoot(it.i,it.x,it.y).some(([a,b])=>a===x&&b===y));};
const benchSpot=()=>{const ax=P.x+P.fx*44,ay=P.y+P.fy*44,cx=Math.floor(P.x/TILE),cy=Math.floor(P.y/TILE);let q=null,bd=1e9;for(let y=cy-2;y<=cy+2;y++)for(let x=cx-2;x<=cx+2;x++){const d=Math.hypot((x+.5)*TILE-ax,(y+.5)*TILE-ay);if(d<bd&&benchFits(x,y)){bd=d;q=[x,y];}}return q;};
const hasBench=()=>{const s=P.inv[P.sel];return s&&ST[s.id]?s.id:null;};
G.placeBench=(x,y,id)=>{id=id||hasBench()||'werkbank';const BI=ST[id].i;if(countItem(id)<1||P.dead)return false;if(x==null){const s=benchSpot();if(!s){G.toast(G.room&&G.room!==HR?'Drinnen geht das nur in deinem eigenen Haus.':`Hier ist kein Platz für ${ST[id].w}.`,'#ff8a80');return false;}[x,y]=s;}else if(!benchFits(x,y))return false;
 removeItem(id,1);if(G.room){homeItems().push({i:BI,x:x-HR.x0,y:y-HR.y0});applyHome();}
 else{const v=P.vdeco||(P.vdeco={}),it={i:BI,x,y};(v.werk||(v.werk=[])).push(it);const k=vchunk(x,y);if(!VIDX.has(k))VIDX.set(k,[]);VIDX.get(k).push(it);markItems([it],0,0,1);G.vdecoV=(G.vdecoV||0)+1;dirtyFoot(BI,x,y);}
 sfx('door');G.toast(`${ST[id].ic} ${ST[id].n} aufgestellt`,'#a5d6a7');G.save();return true;};
G.takeBench=id=>{const b=G.nearBench(id);if(!b||b.fix)return false;if(!addItem(mkStack(b.id,1))){G.toast('Kein Platz im Rucksack','#ff8a80');return false;}
 const L=b.home?homeItems():P.vdeco.werk;L.splice(L.indexOf(b.it),1);if(b.home)applyHome();else{vUnlink(b.it);G.vdecoV=(G.vdecoV||0)+1;}sfx('hit');G.toast(`${ST[b.id].ic} ${ST[b.id].n} eingepackt`,'#ffe082');G.save();return true;};
{const _t=G.extraTarget;G.extraTarget=(best,bd)=>{let r=_t(best,bd);if(hasBench()){if(!r||r.k==='soil'||r.k==='bed'){const s=benchSpot();if(s)return{k:'bput',x:s[0],y:s[1]};}return r;}
  const b=G.nearBench();if(b&&benchD(b)<54){const p=r&&(G.extraPos(r)||G.targetPos(r));if(!p||r.k==='soil'||Math.hypot(p.x-P.x,p.y-P.y)>benchD(b))return{k:'bench',x:b.x,y:b.y,id:b.id};}return r;};
 const _p=G.extraPos;G.extraPos=t=>t.k==='bput'||t.k==='bench'?{x:(t.x+.5)*TILE,y:(t.y+.5)*TILE}:_p(t);
 const _l=G.extraLabel;G.extraLabel=t=>t.k==='bput'||(t.k==='soil'&&heldTool()==='bench')?[(ST[hasBench()]||ST.werkbank).ic,'Aufstellen']:t.k==='bench'?[ST[t.id].ic,ST[t.id].n]:_l(t);
 const _a=G.extraAct;G.extraAct=t=>{if(t.k==='bput'){G.placeBench(t.x,t.y);return true;}if(t.k==='bench'){G.ui&&G.ui.openCraft&&G.ui.openCraft(t.id==='schmelzofen'?'e':null);return true;}return _a(t);};
 G.benchUse=(x,y,dry)=>benchFits(x,y)&&(dry||G.placeBench(x,y));}
const sud=(id,name,ic,buff,dur,heal)=>{STACK[id]={name,type:'food',ic,heal,buff,dur,crafted:1,sell:2,desc:`Selbst gebraut. Heilt ${heal} LP und gibt ${Math.round(dur/60)} Min. ${BUFFN[buff][1]}.`};};
Object.assign(STACK,{c_tee:{name:'Rindentee',type:'food',ic:'🥣',heal:20,crafted:1,sell:1,desc:'Bitterer Tee aus Rinde und Zweigen. Heilt 20 LP.'},
 c_salbe:{name:'Harzsalbe',type:'food',ic:'🩹',pct:.35,cure:1,crafted:1,sell:3,desc:'Zähe Wundsalbe aus Baumharz. Heilt 35 % deiner LP und stoppt Gift und Feuer.'}});
sud('c_glueck','Glückstrunk','🍀','luck',240,15);sud('c_flink','Fuchssud','🦊','spd',240,15);sud('c_wolf','Wolfssud','🐺','str',240,20);sud('c_baer','Bärensud','🐻','hp',300,40);sud('c_geist','Geistertee','👻','mp',300,20);
// cat: a = Munition, v = Tränke & Salben, g = Ausrüstung, m = Möbel, Werkbank & Ofen, e = Schmelzen, w = Werkzeug · wb: 1 Werkbank nötig, 2 Schmelzofen nötig · in: Zutaten · lv: [ab Spielerstufe, höchste Gegenstandsstufe]
// Ausrüstung wächst mit der Spielerstufe bis zur Obergrenze; Bosse und Schmiedin sollen interessant bleiben.
const CRAFT=[
 {id:'werkbank',cat:'m',out:'werkbank',n:1,in:{holz:8,stock:4}},
 {id:'schmelzofen',cat:'m',out:'schmelzofen',n:1,in:{stein:16,holz:4}},
 {id:'pfeile',cat:'a',out:'arrow',n:10,in:{holz:1,stock:2}},
 {id:'bolzen',cat:'a',wb:1,out:'bolt',n:8,in:{holz:2,stock:1}},
 {id:'epfeile',cat:'a',wb:1,out:'arrow',n:30,in:{eisenbarren:1,stock:3}},
 {id:'ebolzen',cat:'a',wb:1,out:'bolt',n:24,in:{eisenbarren:1,holz:2}},
 {id:'fackel',cat:'w',out:'fackel',n:1,in:{stock:4,kohle:1,harz:1}},
 {id:'tee',cat:'v',out:'c_tee',n:2,in:{holz:1,stock:1}},
 {id:'salbe',cat:'v',out:'c_salbe',n:2,in:{harz:1,stock:1}},
 {id:'glueck',cat:'v',out:'c_glueck',n:2,in:{m_rabbit:1,beere:3}},
 {id:'flink',cat:'v',out:'c_flink',n:2,in:{m_fox:1,beere:3}},
 {id:'wolf',cat:'v',out:'c_wolf',n:2,in:{m_wolf:1,herb:1}},
 {id:'baer',cat:'v',out:'c_baer',n:2,in:{m_bear:1,herb:2}},
 {id:'geist',cat:'v',out:'c_geist',n:2,in:{m_ghost:1,herb:1}},
 {id:'holzkohle',cat:'e',wb:2,out:'kohle',n:2,in:{holz:3}},
 ...[['kupfer',1],['eisen',1],['silber',1],['gold',1]].map(([m,k])=>({id:'b_'+m,cat:'e',wb:2,out:m+'barren',n:1,in:{[m+'erz']:2,kohle:k}})),
 {id:'w_axt',cat:'w',wb:1,out:'axt',n:1,in:{eisenbarren:1,stock:2}},
 {id:'w_hacke',cat:'w',wb:1,out:'spitzhacke',n:1,in:{eisenbarren:1,stock:2}},
 {id:'w_harke',cat:'w',wb:1,out:'harke',n:1,in:{eisenbarren:1,stock:2}},
 {id:'w_kanne',cat:'w',wb:1,out:'kanne',n:1,in:{kupferbarren:2}},
 {id:'w_saxt',cat:'w',wb:1,out:'stahlaxt',n:1,in:{eisenbarren:3,kohle:2,stock:2,harz:1}},
 {id:'w_shacke',cat:'w',wb:1,out:'stahlspitzhacke',n:1,in:{eisenbarren:4,kohle:2,stock:2,harz:1}},
 {id:'speer',cat:'g',wb:1,gear:'spear',name:'Geschnitzter Speer',rar:0,lv:[1,15],in:{holz:5,stock:3}},
 {id:'bogen',cat:'g',wb:1,gear:'bow',name:'Selbstgebauter Bogen',rar:1,f:'ranged',lv:[3,25],in:{holz:6,stock:4,harz:1}},
 {id:'armbrust',cat:'g',wb:1,gear:'crossbow',name:'Selbstgebaute Armbrust',rar:1,f:'ranged',lv:[10,35],in:{holz:10,stock:4,harz:2}},
 {id:'pfote',cat:'g',wb:1,gear:'amulet',name:'Hasenpfoten-Talisman',rar:1,f:'luck',lv:[1,15],in:{m_rabbit:2,stock:1}},
 {id:'hauer',cat:'g',wb:1,gear:'amulet',name:'Hauer-Amulett',rar:1,f:'melee',lv:[2,20],in:{m_boar:2,stock:1}},
 {id:'muetze',cat:'g',wb:1,gear:'helm',set:'pelz',name:'Wolfspelzmütze',rar:1,f:'defp',lv:[5,30],in:{m_wolf:2,harz:1}},
 {id:'mantel',cat:'g',wb:1,gear:'chest',set:'pelz',name:'Bärenpelzmantel',rar:2,f:'defp',lv:[10,40],in:{m_bear:2,harz:2}},
 {id:'knochen',cat:'g',wb:1,gear:'ring',name:'Knochenring',rar:1,f:'defp',lv:[8,35],in:{m_skeleton:2,harz:1}},
 {id:'seide',cat:'g',wb:1,gear:'ring',name:'Spinnenseidenring',rar:2,f:'crit',lv:[10,40],in:{m_spider:2,harz:1}},
 {id:'feder',cat:'g',wb:1,gear:'amulet',name:'Greifenfeder-Amulett',rar:2,f:'ranged',lv:[17,50],in:{m_griffin:1,harz:2}},
 {id:'schuppe',cat:'g',wb:1,gear:'amulet',name:'Drachenschuppen-Amulett',rar:3,f:'hp',lv:[22,60],in:{m_wyrmling:2,harz:3}},
 {id:'e_schwert',cat:'g',wb:1,gear:'sword',name:'Eisenschwert',rar:1,f:'melee',lv:[4,30],in:{eisenbarren:3,stock:1}},
 {id:'e_kolben',cat:'g',wb:1,gear:'mace',name:'Eisenkolben',rar:1,f:'melee',lv:[6,30],in:{eisenbarren:3,stock:2}},
 {id:'e_axt',cat:'g',wb:1,gear:'axe',name:'Eiserne Streitaxt',rar:1,f:'melee',lv:[8,35],in:{eisenbarren:4,stock:3}},
 {id:'s_dolch',cat:'g',wb:1,gear:'dagger',name:'Silberdolch',rar:2,f:'crit',lv:[12,40],in:{silberbarren:3,harz:1}},
 {id:'e_zwei',cat:'g',wb:1,gear:'greatsword',name:'Geschmiedeter Zweihänder',rar:2,f:'melee',lv:[16,45],in:{eisenbarren:7,kohle:3,harz:2}},
 {id:'e_helm',cat:'g',wb:1,gear:'helm',set:'ritter',name:'Eisenhelm',rar:1,lv:[6,30],in:{eisenbarren:3,harz:1}},
 {id:'e_brust',cat:'g',wb:1,gear:'chest',set:'ritter',name:'Eisenharnisch',rar:1,lv:[8,30],in:{eisenbarren:6,harz:2}},
 {id:'e_beine',cat:'g',wb:1,gear:'legs',set:'ritter',name:'Eiserne Beinschienen',rar:1,lv:[7,30],in:{eisenbarren:4,harz:1}},
 {id:'e_schuhe',cat:'g',wb:1,gear:'boots',set:'ritter',name:'Eisenstiefel',rar:1,lv:[6,30],in:{eisenbarren:3,harz:1}},
 {id:'r_kupfer',cat:'g',wb:1,gear:'ring',name:'Kupferring',rar:0,f:'hp',lv:[1,15],in:{kupferbarren:2}},
 {id:'r_silber',cat:'g',wb:1,gear:'ring',name:'Silberring',rar:1,f:'spell',lv:[8,35],in:{silberbarren:2}},
 {id:'r_gold',cat:'g',wb:1,gear:'ring',name:'Goldring',rar:2,f:'luck',lv:[15,50],in:{goldbarren:2}},
 {id:'a_gold',cat:'g',wb:1,gear:'amulet',name:'Goldamulett',rar:2,f:'hp',lv:[18,50],in:{goldbarren:2,silberbarren:1}},
 {id:'r_glut',cat:'g',wb:1,gear:'ring',name:'Glutring',rar:3,f:'melee',lv:[25,60],in:{goldbarren:2,glutstein:2}},
 {id:'weg',cat:'m',wb:1,furn:'d_stonepath_0',in:{stein:4}},
 {id:'feuer',cat:'m',wb:1,furn:'d_campfire_1',in:{stein:8,holz:4}},
 {id:'kamin',cat:'m',wb:1,furn:'d_hearth_1',in:{stein:24,eisenbarren:1}},
 {id:'kerze',cat:'m',wb:1,furn:'d_candle_0',in:{kupferbarren:1,harz:1}},
 {id:'laterne',cat:'m',wb:1,furn:'d_lantern_0',in:{eisenbarren:2,kohle:1}},
 {id:'zaun',cat:'m',wb:1,furn:'d_fence_2',in:{eisenbarren:1}},
 {id:'hocker',cat:'m',wb:1,furn:'d_stool_0',in:{holz:3,stock:3}},
 {id:'stuhl',cat:'m',wb:1,furn:'d_chair_0',in:{holz:5,stock:4}},
 {id:'tisch',cat:'m',wb:1,furn:'d_table1_0',in:{holz:10,stock:2}},
 {id:'regal',cat:'m',wb:1,furn:'d_shelf_0',in:{holz:14,harz:1}},
 {id:'parkbank',cat:'m',wb:1,furn:'d_obench_0',in:{holz:16,stock:4,harz:1}},
 {id:'keiler',cat:'m',wb:1,furn:'d_trophy_1',in:{m_boar:3,holz:6,harz:2}},
 {id:'wolfkopf',cat:'m',wb:1,furn:'d_trophy_2',in:{m_wolf:3,holz:6,harz:2}}
].filter(r=>Object.keys(r.in).every(k=>STACK[k])&&(!r.furn||FDECO[r.furn])&&(!r.out||STACK[r.out]));
const craftVal=r=>Object.keys(r.in).reduce((a,k)=>a+(STACK[k].sell||0)*r.in[k],0);
const craftItem=r=>{if(r.furn)return mkStack(r.furn,1);if(r.out)return mkStack(r.out,r.n);const o={name:r.name,f:r.f,noTheme:1},l=clamp(P.level,r.lv[0],r.lv[1]);if(r.set)o.set=r.set;else if(WKIND[r.gear])o.kind=r.gear;
 const it=genItem(WKIND[r.gear]?'weapon':r.gear,l,r.rar,o);it.cv=craftVal(r);return it;};
// '' = herstellbar, sonst der Grund
const craftWhy=(r,n)=>r.lv&&P.level<r.lv[0]?`Ab Stufe ${r.lv[0]}`:Object.keys(r.in).some(k=>countItem(k)<r.in[k]*(n||1))?'Dir fehlen Materialien.':r.wb&&!G.nearBench(r.wb===2?'schmelzofen':'werkbank')?r.wb===2?'Dafür brauchst du einen Schmelzofen in der Nähe. In der Schmiede steht einer.':'Dafür brauchst du eine Werkbank in der Nähe.':'';
G.CRAFT=CRAFT;G.craftItem=craftItem;G.craftWhy=craftWhy;G.craftUses=id=>CRAFT.filter(r=>r.in[id]);
G.craft=(id,n)=>{const r=CRAFT.find(q=>q.id===id);n=n||1;if(!r||!P||P.dead)return false;const why=craftWhy(r,n);if(why){G.toast(why,'#ff8a80');return false;}
 // Passt das Ergebnis nicht in den Rucksack, bleibt alles wie vorher und es geht kein Material verloren
 const old=P.inv.map(s=>s&&s.stack?Object.assign({},s):s);for(const k in r.in)removeItem(k,r.in[k]*n);let last=null;
 for(let i=0;i<n;i++){const it=craftItem(r);last=r.out?mkStack(r.out,r.n*n):it;if(r.furn){furnAdd(r.furn);continue;}if(!addItem(it)){for(let j=0;j<old.length;j++)P.inv[j]=old[j];G.invDirty=true;G.toast('Kein Platz im Rucksack','#ff8a80');return false;}}
 sfx('hit');G.toast(`🔨 Hergestellt: ${last.name}${last.stack?' ×'+last.count:''}`,RAR[last.rarity||0].c,false,last);return true;};
for(const k in STACK){const S=STACK[k];if(S.ore&&!/erz$/.test(k))S.desc+=' Zutat fürs Handwerk (Inventar → 🔨 Handwerk).';if(!S.trophy)continue;const u=G.craftUses(k).map(r=>r.name||STACK[r.out||r.furn].name);S.desc+=u.length?` Handwerk: ${u.join(', ')}.`:' Noch ohne Rezept – die Abenteurergilde kauft sie.';}}

})();
