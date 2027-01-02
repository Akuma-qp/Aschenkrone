'use strict';
// ---------- Ausrüstung an den Figuren (3D) ----------
// Legt fertige Modelle (modelle/rs_<set>_m|f, gebaut mit werkzeuge/blender/ruestung3d.py) über die Figuren aus r3m.js.
// Sie hängen an denselben Knochen. Fehlt ein Teil oder eine Datei, zeichnet r3d.js die ganze Figur wie bisher.
window.AKRS=function(M,api){
const {G}=api,can0=M.can,char0=M.char,W1=[1,1,1],DATEI=(set,o)=>'rs_'+set+(o.fem?'_f':'_m');
// Welche Modelle ein Set benutzt: Platz -> 'datei_teil', mehrere mit Leerzeichen. Sets teilen sich Formen, die Farbe kommt aus dem Look
const LEDER={legs:'waldlaeufer_legs',boots:'waldlaeufer_boots'},SATZ={
 ritter:{helm:'ritter_helm',chest:'ritter_chest',legs:'ritter_legs',boots:'ritter_boots'},
 waechter:{helm:'ritter_helm',chest:'ritter_chest waechter_chest',legs:'ritter_legs',boots:'ritter_boots'},
 waldlaeufer:{helm:'waldlaeufer_helm',chest:'waldlaeufer_chest',...LEDER},
 heiler:{helm:'hut_haube',chest:'robe_chest',...LEDER},
 magier:{helm:'hut_spitz',chest:'robe_chest',...LEDER},
 hitze:{helm:'hut_turban',chest:'robe_chest',...LEDER},
 pelz:{helm:'pelz_helm',chest:'pelz_chest',legs:'waldlaeufer_legs',boots:'pelz_boots'},
 pharao:{helm:'sah_nemes',chest:'sah_kragen',legs:'rock_legs',boots:'sah_sandalen'},
 nomade:{helm:'hut_turban',chest:'mantel_chest',...LEDER},
 unsterblich:{helm:'schuppen_helm',chest:'schuppen_chest',legs:'ritter_legs',boots:'ritter_boots'},
 wasserpr:{helm:'hut_haube',chest:'robe_chest',legs:'rock_legs',boots:'sah_sandalen'},
 kleopatra:{helm:'sah_diadem',chest:'robe_chest',legs:'rock_legs',boots:'sah_sandalen'},
 dornritter:{helm:'ritter_helm dorn_helm',chest:'ritter_chest dorn_chest',legs:'ritter_legs',boots:'ritter_boots'},
 rabenjaeger:{helm:'mor_maske',chest:'mantel_chest mor_federn',...LEDER},
 grabwacht:{helm:'ritter_helm',chest:'ritter_chest waechter_chest',legs:'ritter_legs',boots:'ritter_boots'},
 pestarzt:{helm:'mor_maske',chest:'mantel_chest',...LEDER},
 nekromant:{helm:'mor_knochen',chest:'robe_chest',legs:'rock_legs',boots:'waldlaeufer_boots'},
 faser:{helm:'faser_helm',chest:'faser_chest',legs:'faser_legs',boots:'faser_boots'},
 krone:{helm:'hut_krone'},
 stroh:{helm:'dorf_stroh'},wache:{helm:'dorf_eisenhut',chest:'dorf_waffenrock',legs:'waldlaeufer_legs',boots:'waldlaeufer_boots'},filz:{helm:'dorf_filz'},baecker:{helm:'dorf_baecker'},barett:{helm:'dorf_barett'},eisenhut:{helm:'dorf_eisenhut'},walkuere:{helm:'dorf_walkuere'}};
// Merkmale ohne Ausrüstungsplatz: Brille, Tierohren, Schwanz, Flügel
const OHR={fox:'tier_ohrfuchs',wolf:'tier_ohrwolf',cat:'tier_ohrkatze',dog:'tier_ohrhund'},SCHW={fox:'tier_schwfuchs',wolf:'tier_schwwolf',cat:'tier_schwkatze',dog:'tier_schwhund'};
function merkmale(o,helm){const L=[],f=o.fur||o.hair||'#8a6a4a',zu=(n,c)=>L.push([n,c,'zu',DATEI(n.split('_')[0],o)]);if(o.glasses&&!(helm&&OHNE_HAAR[helm]))zu('brille_helm');if(o.ears&&OHR[o.ears]){o.ohrweg=1;if(!helm||/krone|diadem/.test(helm))zu(OHR[o.ears],f);}if(o.tail&&SCHW[o.tail])zu(SCHW[o.tail],f);if(!(helm&&OHNE_HAAR[helm])){if(o.tnase)zu('tier_nase'+o.tnase,o.tnasC||(o.tnase==='katze'?'#c98880':'#3a2a26'));if(o.schnurr)zu('tier_schnurr',o.schnurC||'#f4f0e8');}if(o.wings)zu('tier_fluegel',o.wings);return L;}

// Welche alten Merkmale ein Teil ersetzt und welche Körperteile darunter verschwinden
const ERSATZ={helm:['crown','helm','hood','hat','witch','turban','beak','beakHat','diadem','boneCrown','nemes'],chest:['plate','coat','feath','robe','dress','skirt','collar'],legs:['dress','skirt'],boots:[],cape:['cape'],zu:['glasses','ears','tail','wings']};
const WEG={ritter_helm:['head','eyes'],ritter_chest:['hands','tunika','borte','guertel','schnalle','beutel'],ritter_boots:['stiefel'],waldlaeufer_chest:['borte','guertel','schnalle','beutel'],waldlaeufer_boots:['stiefel'],waldlaeufer_legs:['hose'],robe_chest:['tunika','hose','borte','guertel','schnalle','beutel'],pelz_chest:['tunika','borte','guertel','schnalle','beutel'],pelz_boots:['stiefel'],dorf_waffenrock:['tunika','borte','guertel','schnalle','beutel'],mantel_chest:['tunika','borte','guertel','schnalle','beutel'],schuppen_chest:['tunika','borte','guertel','schnalle','beutel'],
 faser_chest:['borte','guertel','schnalle','beutel'],faser_legs:['guertel','schnalle','beutel'],faser_boots:['stiefel'],sah_kragen:['borte'],sah_sandalen:['stiefel'],rock_legs:['hose','guertel','schnalle','beutel']};
const KOERPER=['head','hands','eyes','tunika','borte','hose','stiefel','guertel','schnalle','beutel'],OHNE_HAAR={ritter_helm:1,mor_maske:1};
// Kopfbedeckungen: Haare darüber oder außerhalb fallen weg, sonst stechen sie durch. Antwort true = weg (Meter im Ruhezustand)
const HUT={faser_helm:(x,y)=>y>.846,waldlaeufer_helm:(x,y)=>y>.850-.145*x,hut_spitz:(x,y)=>y>.850,hut_turban:(x,y)=>y>.866,dorf_stroh:(x,y)=>y>.866,dorf_filz:(x,y)=>y>.866,dorf_baecker:(x,y)=>y>.866,dorf_barett:(x,y)=>y>.862,dorf_walkuere:(x,y)=>y>.862,dorf_eisenhut:(x,y,z)=>y>.850||y<.70||(x/.092)**2+((z-.046)/.112)**2>1,pelz_helm:(x,y,z)=>y>.850||y>.76&&Math.abs(x)>.088,
 hut_haube:(x,y,z)=>y>.930||y<.70||(x/.108)**2+((z-.046)/.118)**2>1,
 // lange Haare stecken unter Robe und Mantel
 robe_chest:(x,y)=>y<.61,mantel_chest:(x,y)=>y<.64,schuppen_helm:(x,y,z)=>y>.838||y<.66||(x/.112)**2+((z-.046)/.128)**2>1,sah_nemes:(x,y,z)=>y>.838||y<.66||(x/.108)**2+((z-.046)/.122)**2>1,pelz_chest:(x,y)=>y<.66};
function hutHaar(n,k){const z=n+'|'+k;if(M.data[z])return z;const d=M.data[n],weg=HUT[k],S=d.h.s/32767,P=new Int16Array(d.vb.buffer,d.vb.byteOffset,d.h.v*14),I=new Uint16Array(d.ib.buffer.slice(d.ib.byteOffset,d.ib.byteOffset+d.ib.byteLength));
 const drin=v=>{const i=v*14;return weg(P[i]*S,P[i+1]*S,P[i+2]*S);},ib=[],vs=[],r={};
 let neu,sv;// 'name#1' und 'name#2' (sparsame Fassungen, haare3d.js) folgen direkt auf 'name' und teilen sich dessen Punkte
 for(const s in d.h.r){const [i0,m,v0]=d.h.r[s],st=ib.length;if(!s.includes('#')){neu=new Map();sv=vs.length;}for(let i=i0;i<i0+m;i+=3){const t=[I[i]+v0,I[i+1]+v0,I[i+2]+v0];if(t.some(drin))continue;for(const v of t){let q=neu.get(v);if(q===undefined){q=neu.size;neu.set(v,q);vs.push(v);}ib.push(q);}}r[s]=[st,ib.length-st,sv];}
 const vb=new Uint8Array(vs.length*28);vs.forEach((v,i)=>vb.set(d.vb.subarray(v*28,v*28+28),i*28));M.data[z]={h:{v:vs.length,i:ib.length,s:d.h.s,r},vb,ib:new Uint8Array(Uint16Array.from(ib).buffer),von:d.von};return z;}
let wo=null,wk=null;
// Unter Kleid und langer Robe sieht man die Hose nicht, sie würde beim Laufen nur durchstechen.
// Teile dieser Figur: [[Modellname, Farbe, Platz, Datei], …] oder null, wenn etwas fehlt
function teile(o){if(wo===o)return wk;wo=o;wk=null;const rs=o.crown&&!(o.rs&&o.rs.helm)?Object.assign({},o.rs,{helm:['krone']}):o.rs;const zu=o.glasses||o.ears||o.tail||o.wings;if(!rs&&!o.cape&&!zu||!M.on)return null;const L=[],kleid=!(rs&&(rs.chest||rs.legs&&/^(rock|faser)_legs$/.test((SATZ[rs.legs[0]]||{}).legs||'')))&&(o.dress||o.skirt),lang=rs&&rs.chest&&(SATZ[rs.chest[0]]||{}).chest==='robe_chest';if(o.robe&&!(rs&&rs.chest))return null;
 for(const s of ['helm','chest','legs','boots']){const t=rs&&rs[s];if(!t||s==='legs'&&(kleid||lang))continue;const q=SATZ[t[0]];if(!q)return null;for(const m of q[s].split(' '))L.push([m,t[1],s,DATEI(m.split('_')[0],o)]);}
 if(o.cape)L.push(['umhang_cape',o.cape,'cape',DATEI('umhang',o)]);if(zu)L.push(...merkmale(o,rs&&rs.helm&&(L[0]||[])[0]));let da=1;for(const t of L)if(!M.want(t[3]))da=0;return wk=da&&L.length?L:null;}
// Die ersetzten Merkmale stehen nur während des Aufrufs auf null. Das spart je Figur und Bild zwei Kopien der ganzen Beschreibung
const altK=[],altV=[];function ohne(o,L,f,W,s,px){const n=altK.length;for(const t of L)for(const k of ERSATZ[t[2]])if(o[k]!=null){altK.push(k);altV.push(o[k]);o[k]=null;}
 try{return f(o,W,s,px);}finally{while(altK.length>n)o[altK.pop()]=altV.pop();}}
// Farben eines Teils: je Modell und Farbe einmal gerechnet. Die Felder werden nur gelesen
let FT=new Map();function farbe(mn,c,s2,n){const z=mn+'|'+c+'|'+s2+'|'+n;let T=FT.get(z);if(T)return T;const f=c?api.C(c):W1,g=(f[0]+f[1]+f[2])/3;T=new Float32Array(30).fill(1);
 T.set(n[3]==='d'||n[3]==='t'&&mn[0]==='t'?f.map(v=>.03+v*1.12):f.map(v=>s2==='cape'?.05+v*1.05:.05+(v*.55+g*.45)*.86),3);const fell=/^tier_(ohr|schw)/.test(mn);/* Tierohren und Schweif wie das Haar einfärben (toene in r3m.js), innen heller und etwas rosig */if(fell){const l=f[0]*.3+f[1]*.6+f[2]*.1;T.set(f.map(v=>.05+(v+(l-v)*.32)*.95),3);}T.set(mn==='waldlaeufer_helm'?[.80,.72,.50]:fell?[.30+f[0]*.64,.21+f[1]*.68,.19+f[2]*.68]:[.70,.54,.43],6);T.set(f.map(v=>.06+v*.64),9);if(FT.size>800)FT.clear();FT.set(z,T);return T;}
M.can=o=>{const L=teile(o);return L?ohne(o,L,can0):can0(o);};
M.char=function(o,W,s,px){const L=teile(o);if(!L)return char0(o,W,s,px);const ws=ohne(o,L,char0,W,s,px),Q=M.queue(),e=Q[Q.length-1],r=M.data[e.n].h.r,weg={};
 for(const t of L){for(const k of WEG[t[0]]||[])weg[k]=1;if(HUT[t[0]]&&e.hr){e.hr=[hutHaar(e.hr[0],t[0]),e.hr[1]];}if(OHNE_HAAR[t[0]]){e.hr=null;e.rg=e.rg.slice(0,1);}}
 const farb=(c,i)=>{e.T=e.T.slice();e.T.set(c,i);};if(weg.tunika===undefined&&L.some(t=>t[0]==='waldlaeufer_chest'))farb([.78,.70,.56],3);if(L.some(t=>t[0]==='faser_chest'))farb([.50,.42,.27],3);if(L.some(t=>t[0]==='faser_legs'))farb([.40,.33,.22],6);if(L.some(t=>t[0]==='sah_kragen'))farb([.96,.93,.86],3);if(L.some(t=>t[0]==='ritter_legs'))farb([.42,.33,.27],6);
 const rg=[];for(const k of KOERPER)if(!weg[k]){const a=r[k],l=rg[rg.length-1];if(!a)continue;if(l&&l[0]+l[1]===a[0])l[1]+=a[1];else rg.push(a.slice());}
 if(!o.gest)e.rg=rg.concat(e.rg.slice(1));
 // Leder nimmt Farbe matter an als das Tuch des Umhangs
 for(const [mn,c,s2,n] of L){let T=farbe(mn,c,s2,n);if(mn==='sah_sandalen'||mn==='faser_boots'){T=T.slice();T[3]=e.T[0]/1.08;T[4]=e.T[1]/1.27;T[5]=e.T[2]/1.42;}const h=M.data[n].h.r,q=[h[mn.split('_')[1]]];if(mn==='waldlaeufer_chest'&&!o.cape)q.push(h.koecher);Q.push({n,M:e.M,B:e.B,T,fl:e.fl,rg:q,hr:null,T2:null});}
 return ws;};
// ---------- Hände ----------
// modelle/haende.bin (werkzeuge/blender/haende.py): Fingerhaltungen und je Haltung die Lage des Griffs in der Hand:
// g[Körper][Seite][Haltung] = [Punkt, Schaft Richtung Zeigefinger, Richtung der Finger, Richtung aus der Handfläche heraus]
let HD=null;
fetch('./modelle/haende.bin'+(api.ver||'')).then(r=>{if(!r.ok)throw new Error('haende');return r.arrayBuffer();}).then(b=>{const l=new DataView(b).getUint32(4,true);HD=Object.assign(JSON.parse(new TextDecoder().decode(new Uint8Array(b,8,l))),{b,o:8+l});}).catch(e=>console.warn('Modell fehlt:',e.message));
// Netz mit beiden Händen (bei der Ritterrüstung der ganze Brustteil mit Handschuhen), linke und rechte Haltung; '' = locker wie gebaut
function griffNetz(n,l,r){const z=n+'|g'+l+'|'+r;if(M.data[z])return z;const d=M.data[n],nb=n.split('|')[0],q=HD.n[nb==='kleid'?'frau':nb],[i0,m]=d.h.r[/^rs_/.test(n)?'chest':'hands'],I=new Uint16Array(d.ib.buffer.slice(d.ib.byteOffset,d.ib.byteOffset+d.ib.byteLength)),neu=new Map(),ib=new Uint16Array(m);
 for(let i=0;i<m;i++){const v=I[i0+i];let k=neu.get(v);if(k===undefined)neu.set(v,k=neu.size);ib[i]=k;}
 const vb=new Uint8Array(neu.size*28),S=new Int16Array(vb.buffer),o=HD.o+q[0],c=q[1],ix=new Uint16Array(HD.b.slice(o,o+c*2)),P=new Int16Array(HD.b.slice(o+c*2,o+c*2+c*6*HD.k.length)),N=new Int8Array(HD.b,o+c*2+c*6*HD.k.length,c*6*HD.k.length);
 for(const [v,k] of neu)vb.set(d.vb.subarray(v*28,v*28+28),k*28);
 for(let i=0;i<c;i++){const k=neu.get(ix[i]);if(k===undefined)continue;const h=HD.k.indexOf(S[k*14]>0?l:r);if(h<0)continue;for(let j=0;j<3;j++){S[k*14+j]=P[(h*c+i)*3+j];vb[k*28+8+j]=N[(h*2*c+i)*3+j];vb[k*28+12+j]=N[((h*2+1)*c+i)*3+j];}}
 M.data[z]={h:{v:neu.size,i:m,s:d.h.s,r:{hand:[0,m]}},vb,ib:new Uint8Array(ib.buffer),von:nb};return z;}
// Finger der Figur ab Eintrag i0 der Warteschlange in die gewünschte Haltung bringen
function finger(Q,i0,l,r){const e=Q[i0],n=e.n.split('|')[0],h=M.data[e.n].h.r.hands,neu=[];for(let i=i0+1;i<Q.length;i++){const x=Q[i];if(HD.n[x.n.split('|')[0]]&&x.rg.some(r=>r[0]===M.data[x.n].h.r.chest[0])){x.n=griffNetz(x.n,l,r);x.rg=[M.data[x.n].h.r.hand];return;}}
 let da=0;for(const [a,c] of e.rg){if(a<=h[0]&&a+c>=h[0]+h[1]){da=1;if(h[0]>a)neu.push([a,h[0]-a]);if(a+c>h[0]+h[1])neu.push([h[0]+h[1],a+c-h[0]-h[1]]);}else neu.push([a,c]);}
 if(!da||!HD.n[n==='kleid'?'frau':n])return;e.rg=neu;const z=griffNetz(n,l,r);Q.push({n:z,M:e.M,B:e.B,T:e.T,fl:e.fl,rg:[M.data[z].h.r.hand],hr:null,T2:null});}
const m3=(a,b)=>[a[0]*b[0]+a[1]*b[3]+a[2]*b[6],a[0]*b[1]+a[1]*b[4]+a[2]*b[7],a[0]*b[2]+a[1]*b[5]+a[2]*b[8],a[3]*b[0]+a[4]*b[3]+a[5]*b[6],a[3]*b[1]+a[4]*b[4]+a[5]*b[7],a[3]*b[2]+a[4]*b[5]+a[5]*b[8],a[6]*b[0]+a[7]*b[3]+a[8]*b[6],a[6]*b[1]+a[7]*b[4]+a[8]*b[7],a[6]*b[2]+a[7]*b[5]+a[8]*b[8]],v3=(a,v)=>[a[0]*v[0]+a[1]*v[1]+a[2]*v[2],a[3]*v[0]+a[4]*v[1]+a[5]*v[2],a[6]*v[0]+a[7]*v[1]+a[8]*v[2]],ab=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],plus=(a,b,k=1)=>[a[0]+b[0]*k,a[1]+b[1]*k,a[2]+b[2]*k],mal=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],kreuz=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],eins=v=>{const l=Math.hypot(v[0],v[1],v[2])||1;return[v[0]/l,v[1]/l,v[2]/l];};
// kleinste Drehung, die Richtung a auf b legt
function dreh(a,b){a=eins(a);b=eins(b);const [x,y,z]=kreuz(a,b),c=mal(a,b),k=1/Math.max(.02,1+c);return[x*x*k+c,x*y*k-z,x*z*k+y,x*y*k+z,y*y*k+c,y*z*k-x,x*z*k-y,y*z*k+x,z*z*k+c];}
const um=(n,w)=>{const [x,y,z]=n,c=Math.cos(w),s=Math.sin(w),k=1-c;return[x*x*k+c,x*y*k-z*s,x*z*k+y*s,x*y*k+z*s,y*y*k+c,y*z*k-x*s,x*z*k-y*s,y*z*k+x*s,z*z*k+c];},spalten=(a,b,c)=>[a[0],b[0],c[0],a[1],b[1],c[1],a[2],b[2],c[2]],quer=(v,s)=>eins(plus(v,s,-mal(v,s)));
// Drehung der Hand: Schaft s läuft zur Zeigefingerseite heraus, die Finger zeigen so weit wie möglich nach f. Beim Buch zeigt s aus der Handfläche
const reihe=(a,b,c)=>[a[0],a[1],a[2],b[0],b[1],b[2],c[0],c[1],c[2]];
function handR(g,s,f,buch){const u=g[1],d=quer(g[2],u),x=kreuz(u,d);if(buch){const N=s.map(v=>v*Math.sign(mal(x,g[3]))),D=quer(f,s);return m3(spalten(kreuz(D,N),D,N),reihe(u,d,x));}const D=quer(f,s);return m3(spalten(s,D,kreuz(s,D)),reihe(u,d,x));}
const lies=(B,i)=>{i*=12;return{R:[B[i],B[i+1],B[i+2],B[i+4],B[i+5],B[i+6],B[i+8],B[i+9],B[i+10]],t:[B[i+3],B[i+7],B[i+11]]};},an=(b,p)=>plus(v3(b.R,p),b.t),gr=(B,i)=>Math.hypot(B[i*12],B[i*12+4],B[i*12+8]),setz=(B,i,R,p,j)=>{const v=v3(R,j);for(let r=0;r<3;r++){for(let k=0;k<3;k++)B[i*12+r*4+k]=R[r*3+k];B[i*12+r*4+3]=p[r]-v[r];}};
// Unterarm auf Ellbogen e und Handgelenk w legen, die Drehung um die Längsachse halb von der Hand übernehmen
function unterarm(B,J,q,i,e,w,H){const la=lies(B,i),n=eins(ab(w,e)),j=ab(J.hand[q],J.larm[q]),A=m3(dreh(v3(la.R,j),n),la.R),C=m3(dreh(v3(H,j),n),H),p=quer([0,0,1],eins(j)),a=quer(v3(A,p),n),c=quer(v3(C,p),n);setz(B,i,m3(um(n,.5*Math.atan2(mal(kreuz(a,c),n),mal(a,c))),A),e,J.larm[q]);}
// Arm so beugen, dass die Hand den Griff bei p umschließt. k = 0 bis 1 Anteil; außer Reichweite bleibt der Arm, wo er ist. ell = wohin der Ellbogen zeigt, fd = feste Fingerrichtung. Antwort: Hand greift wirklich
function greifen(B,J,q,g,p,s,k,ell,fd){const o=q==='l'?0:1,ua=lies(B,7+o),la=lies(B,9+o),ha=lies(B,11+o),S=an(ua,J.uarm[q]),E0=an(la,J.larm[q]),W0=an(la,J.hand[q]),L1=Math.hypot(...ab(E0,S)),L2=Math.hypot(...ab(W0,E0)),L=(L1+L2)*.995,h=J.hand[q],hs=gr(B,11+o);
 let F=fd||eins(ab(p,S)),R,W,E=E0,D=1;for(let i=0;i<4;i++){R=handR(g,s,fd||F).map(v=>v*hs);W=ab(p,v3(R,ab(g[0],h)));D=Math.hypot(...ab(W,S));if(i===0)k*=1-Math.max(0,Math.min(1,(D/L-1.02)/.16));if(k<=.01)return false;
  let Z=plus(W0.map(v=>v*(1-k)),W,k);const v=ab(Z,S);let d=Math.hypot(...v);if(d>L){Z=plus(S,v,L/d);d=L;}d=Math.max(d,Math.abs(L1-L2)+.02);const n=eins(v),a=(L1*L1-L2*L2+d*d)/(2*d),c=Math.sqrt(Math.max(0,L1*L1-a*a)),H=quer(ell||plus(ab(E0,S),[0,-.25,0]),n);E=plus(plus(S,n,a),H,c);W=Z;F=eins(ab(W,E));}
 setz(B,7+o,m3(dreh(ab(E0,S),ab(E,S)),ua.R),S,J.uarm[q]);unterarm(B,J,q,9+o,E,W,k>.5?R:ha.R);setz(B,11+o,k>.5?R:m3(dreh(ab(W0,E0),ab(W,E)),ha.R),W,h);return k>.5;}
// Griffmitte je Waffe (x, z) und Stelle der zweiten Hand entlang des Schafts
const SEHNE=-.178,SPANN=.18,MITTE={spear:[.009,0],halberd:[.009,0],scythe:[.005,0],bow:[0,-.002],longbow:[0,-.002]},ZWEI={greatsword:.105,warhammer:-.30,scythe:-.42,halberd:-.40,crossbow:-.27},BUCH_K=.80;
// Eigene Armhaltungen für Waffen, die man mit beiden Händen führt. t = Fortschritt des Schlags von 0 bis 1.
// Antwort im Raum der Brust: [Griffpunkt, Richtung der Klinge, Stelle der zweiten Hand, Ellbogen der Waffenhand, Fingerrichtung der Waffenhand]
const weich=t=>{t=Math.max(0,Math.min(1,t));return t*t*(3-2*t);};
function haltung(k,o,t){const sd=o.sdir===-1?-1:1,sl=o.swing>0;
 if(k==='crossbow')return sl?[[.10,.53,.17],[-.10,.02,1],-.25,[1,.1,-.6],[-.75,-.5,.1]]:[[.13,.40,.17],[-.45,-.42,.8],-.22,[1,-.2,-.5],[-.75,-.55,-.1]];
 // Geräte ruhig getragen: Fackel und Stab aufrecht, Angel schräg nach vorn, Harke geschultert. Beim Harken zieht sie mit beiden Händen über den Boden
 if(!sl&&!o.windup){const g=o.moving?Math.sin(o.anim*Math.PI*2)*.012:0;if(k==='torch')return[[.215,.44+g,.20],[.16,1,.34],null,[.7,-1,-.3]];if(k==='staff')return[[.225,.40+g,.17],[.05,1,.10],null,[.7,-1,-.4]];if(k==='rod')return[[.17,.38+g,.20],[-.04,.72,.70],null,[.7,-1,-.4]];if(k==='hoe')return[[.225,.36+g,.15],[.06,1,-.05],null,[.7,-1,-.4]];}
 if(!sl)return null;
 if(k==='hoe'){const v=Math.sin(t*Math.PI);return[[.15,.50-.02*v,.05+.12*v],[-.13,-.86,.52],-.24,[1,-.5,-.6]];}
 if(k==='spear'||k==='halberd'){const v=t<.6?Math.sin(Math.min(1,t*1.6)*Math.PI*.5):1-(t-.6)/.4;return[[.13-.02*v,.36+.06*v,.08+.24*v],[-.20+.1*v,.02,1],-.24+.10*v];}
 const top=o.sdir===0||k==='warhammer';
 if(top&&(k==='greatsword'||k==='warhammer'||k==='scythe')){const b=t<.35?.5+weich(t/.35)*1.7:2.2-weich((t-.35)/.65)*2.8,u=Math.max(0,Math.sin(b));return[[.05,.40+.20*u,.30-.04*u],[.02,Math.sin(b),Math.cos(b)],k==='greatsword'?.105:-.22];}
 if(k==='greatsword'||k==='scythe'){const a=(1.45-weich(t)*2.9)*sd;return[[.04+.10*Math.sin(a),k==='scythe'?.34:.43,.31],[Math.sin(a),k==='scythe'?-.30:.10,Math.cos(a)],k==='scythe'?-.22:.105];}
 return null;}
let zug=0;
// Beim Reiten hält die freie Hand die Zügel über dem Sattelknauf. M.zuegelHand = Faust in der Welt, r3d.js zieht von dort die Zügel zum Maul
function zuegel(o,e,J,G0,a){const B=e.B,ch=lies(B,2),sg=a==='l'?1:-1,p=an(ch,[sg*.035,.34,.235]);if(!greifen(B,J,a,G0[a].faust,p,eins(v3(ch.R,[sg*-.25,1,.30])),1,v3(ch.R,[sg*.8,-1,-.3])))return false;
 const w=e.M;M.zuegelHand=[0,1,2].map(i=>w[i]*p[0]+w[4+i]*p[1]+w[8+i]*p[2]+w[12+i]);return true;}
// Waffe in der Hand der Figur: Hand, Handgelenk und Lage der Waffe aufeinander abstimmen. ws = Vorschlag aus r3m.js
function fassen(o,Q,i0,ws){zug=0;const e=Q[i0],n=e.n.split('|')[0],k=o.wkind;if(o.ride)M.zuegelHand=null;if(!HD||!ws||!M.data[n]||!M.data[n].h.r.hands||e.rg.length<1)return ws;if(!k||k==='none'){if(o.ride&&zuegel(o,e,M.data[n].h.j,HD.g[/^(mensch|kleid_m)$/.test(n)?'mensch':'frau'],'r'))finger(Q,i0,'','faust');return ws;}const J=M.data[n].h.j,B=e.B,G0=HD.g[/^(mensch|kleid_m)$/.test(n)?'mensch':'frau'],q=ws.lh?'r':'l',a=ws.lh?'l':'r',buch=k.indexOf('tome')===0,art=buch?'buch':k==='crossbow'?'abzug':'faust',g=G0[q][art],o2=q==='l'?0:1,m=ws.m,X=[m[0],m[1],m[2]],Z=[m[8],m[9],m[10]],f=[-m[4],-m[5],-m[6]];
 let w=-ws.wrx,auf=false;if(ws.lh){zug=Math.max(0,Math.min(1,(ws.wrx+1.2)/2.7));w=1.22+.35*zug;auf=true;}else if(w<0){w+=Math.PI;auf=true;}w=Math.max(.62,Math.min(2,w));
 const ch=lies(B,2),raum=v=>an(ch,v),ri=v=>eins(v3(ch.R,v)),la=lies(B,9+o2),hl=o.mon&&k!=='staff'||o.sitLegs||o.climb?null:haltung(k,o,o.swing>0?1-o.swing/.22:0);
 if(ws.lh&&!o.mon&&!o.sitLegs)zug=o.swing>0?weich(o.swing/.12):o.windup?1:0;
 let s=plus(f.map(v=>v*Math.cos(w)),Z,Math.sin(w)),R,Mt,p,zw='',E=an(la,J.larm[q]),W=an(la,J.hand[q]),hand=g[0],d;const hs=gr(B,11+o2);
 const lage=(p,s,d)=>{const c=MITTE[k]||[0,0];let Y=auf?s:s.map(v=>-v),x,z;if(ws.lh){z=d;x=kreuz(Y,z);}else if(k==='crossbow'){z=quer(ri([0,1,0]),s);x=kreuz(Y,z);}else{x=d;z=kreuz(x,Y);}const u=plus(plus(p,x,-c[0]),z,-c[1]);return[x[0],x[1],x[2],Y[0],Y[1],Y[2],z[0],z[1],z[2],u[0],u[1],u[2]];},auf2=(y,z)=>plus(plus([Mt[9],Mt[10],Mt[11]],[Mt[3],Mt[4],Mt[5]],y),[Mt[6],Mt[7],Mt[8]],z);
 if(k==='lute'){ // Laute quer vor dem Bauch: eine Hand zupft über dem Schallloch, die andere greift den Hals
  const y=ri([-.86,.46,.20]),z=quer(ri([.05,.22,1]),y),x=kreuz(y,z),p0=raum([.045,.36,.215]),z1=Math.sin(G.time*8.5)*.016+Math.sin(G.time*3.1)*.008;Mt=[...x,...y,...z,...p0];
  if(greifen(B,J,q,G0[q].sehne,plus(plus(p0,z,.022),x,z1),y,1,v3(ch.R,[.8,-1,-.35]),ri([-.62,-.55,-.10])))zw='sehne';const zh=greifen(B,J,a,G0[a].faust,plus(plus(p0,y,.31+.02*Math.sin(G.time*1.3)),z,-.018),y,1,v3(ch.R,[-.6,-1,.15]))?'faust':'';finger(Q,i0,q==='l'?zw:zh,q==='l'?zh:zw);
  const r=Mt.slice(3,6);return{lh:ws.lh,wrx:0,m:[...x,0,...r,0,...z,0,Mt[9]-r[0]*.01,Mt[10]-r[1]*.01,Mt[11]-r[2]*.01,1]};}
 if(ws.lh&&(zug>.02||!o.mon&&o.swing>0&&!o.sitLegs)){ // Bogen heben: Griff vor die Schulter, Sehnenhand zieht zum Kinn
  R=handR(g,s,f);const p0=plus(W,v3(R,ab(hand,J.hand[q]))),v=o.mon?weich(zug*1.4):1,z1=ri([.10,.02,1]),s1=quer(ri([.10,1,0]),z1);s=eins(plus(s.map(a=>a*(1-v)),s1,v));d=quer(eins(plus(quer(f,s).map(a=>a*(1-v)),z1,v)),s);p=plus(p0.map(a=>a*(1-v)),raum([-.05,.55,.57]),v);
  greifen(B,J,q,g,p,s,1,null,d);Mt=lage(p,s,d);if(greifen(B,J,a,G0[a].sehne,auf2(0,SEHNE-SPANN*zug),s,Math.min(1,v*1.2),v3(ch.R,[1,.15,-.7])))zw='sehne';}
 else if(hl&&(p=raum(hl[0]),s=ri(hl[1]),greifen(B,J,q,g,p,s,1,hl[3]&&v3(ch.R,hl[3]),hl[4]&&ri(hl[4])))){const h=lies(B,11+o2);d=quer(v3(h.R,g[2]),s);if(k==='hoe')d=kreuz(s.map(v=>-v),quer(ri(o.swing>0?[0,1,0]:[0,0,-1]),s));p=an(h,hand);Mt=lage(p,s,d);if(hl[2]!==null&&greifen(B,J,a,G0[a].faust,auf2(hl[2],0),s,1))zw='faust';}
 else{if(buch){const N=quer([0,1,0],f);R=handR(g,N,f,1).map(v=>v*hs);p=plus(W,v3(R,ab(hand,J.hand[q])));Mt=buchLage(p,N,f);}else{R=handR(g,s,f).map(v=>v*hs);p=plus(W,v3(R,ab(hand,J.hand[q])));Mt=lage(p,s,quer(f,s));}
  unterarm(B,J,q,9+o2,E,W,R);setz(B,11+o2,R,W,J.hand[q]);if(ZWEI[k]&&!o.sitLegs&&!o.climb&&greifen(B,J,a,G0[a].faust,auf2(ZWEI[k],0),s,1))zw='faust';}
 if(o.ride&&!zw&&zuegel(o,e,J,G0,a))zw='faust';
 finger(Q,i0,q==='l'?art:zw,q==='l'?zw:art);
 // r3d.js rückt die Waffe noch um .01 entlang des Schafts
 const r=[Mt[3],Mt[4],Mt[5]];return{lh:ws.lh,wrx:0,m:[Mt[0],Mt[1],Mt[2],0,...r,0,Mt[6],Mt[7],Mt[8],0,Mt[9]-r[0]*.01,Mt[10]-r[1]*.01,Mt[11]-r[2]*.01,1]};}
// Buch liegt mit dem Rücken auf der Handfläche: p = Punkt auf der Hand, N = aus der Hand heraus, f = Fingerrichtung
function buchLage(p,N,f){const z=N,y=quer(f,N),x=kreuz(y,z),k=BUCH_K,o=plus(plus(p,z,.066*k),y,.05*k);return[...x.map(v=>v*k),...y.map(v=>v*k),...z.map(v=>v*k),...o];}
// aussehen3d.js ruft das zum Schluss auf, wenn Körperform und Regler feststehen
M.fassen=(o,Q,i0,ws)=>o.nurHand||Q.length<=i0?ws:fassen(o,Q,i0,ws);
// Hand mit Ärmel für die Ich-Ansicht: W = Lage des Griffs (Schaft entlang Y, Zeigefinger zur Klinge bei −Y; oben = 1: zu +Y), E = Ellbogen, seite 1 = rechte Hand.
// Alle übrigen Knochen fallen in einem Punkt zusammen, vom Körper bleibt nichts zu sehen.
const LEER={hair:null,beard:null,cape:null,lcape:null,crown:null,helm:null,hood:null,hat:null,witch:null,turban:null,beak:null,beakHat:null,diadem:null,boneCrown:null,nemes:null,glasses:null,ears:null,tail:null,wings:null,ear:'none',marks:[],mark:null,lipC:null,wkind:'none',nurHand:1,windup:0,swing:0,moving:false,anim:0,build:'normal',fat:0,musc:0,thin:0,flash:0,sitLegs:0,climb:0,ride:0,km:null};
M.hand=function(o,W,E,seite,art,oben){if(!HD||!M.on||G.settings.quality==='low')return false;const q=Object.assign({},o,LEER,{rs:o.rs&&o.rs.chest?{chest:o.rs.chest}:null});if(!M.can(q))return false;
 const Q=M.queue(),i0=Q.length;M.char(q,W1M,1,0);if(Q.length===i0)return false;const e0=Q[i0],J=M.data[e0.n].h.j,sd=seite<0?'l':'r',i=seite<0?0:1,g=HD.g[/^(mensch|kleid_m)/.test(e0.n)?'mensch':'frau'][sd][art],buch=art==='buch',k=Math.hypot(W[4],W[5],W[6])*1.12,p=[W[12],W[13],W[14]],y=eins([W[4],W[5],W[6]]),s=buch?eins([W[8],W[9],W[10]]):oben?y:y.map(v=>-v);
 // Rechnung in Figurgröße um den Griff herum, erst die Matrix MW legt alles in die Welt
 const el=ab(E,p).map(v=>v/k),h=J.hand[sd];let F=el.map(v=>-v),R,w;for(let j=0;j<4;j++){R=handR(g,s,buch?y:F,buch);w=v3(R,ab(h,g[0]));F=ab(w,el);}
 const n=eins(F),jl=ab(h,J.larm[sd]),La=m3(dreh(v3(R,jl),n),R),pe=plus(w,n,-Math.hypot(...jl)),ju=ab(J.larm[sd],J.uarm[sd]),Ua=m3([0,1,2].flatMap(r=>[0,1,2].map(c=>(r===c?1:0)+1.6*n[r]*n[c])),m3(dreh(v3(La,ju),n),La)),ps=ab(pe,v3(Ua,ju));
 const O=new Float32Array(228),MW=new Float32Array([k,0,0,0,0,k,0,0,0,0,k,0,...p,1]);for(let b=0;b<19;b++)for(let r=0;r<3;r++)O[b*12+r*4+3]=ps[r];setz(O,7+i,Ua,pe,J.larm[sd]);setz(O,9+i,La,w,h);setz(O,11+i,R,w,h);
 finger(Q,i0,seite<0?art:'',seite<0?'':art);
 for(let b=i0;b<Q.length;b++){const e=Q[b];e.M=MW;e.B=O;if(b===i0){const br=M.data[e.n].h.r.braue[0];e.rg=e.rg.filter(r=>r[0]<br);e.hr=null;}}
 return true;};
const W1M=new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]);
// Waffe in der Hand: starr, W = Lage der Hand (Griff im Ursprung, Klinge nach unten). false = alte Form
const STARR=new Float32Array(228);for(let i=0;i<19;i++)for(let k=0;k<3;k++)STARR[i*12+k*5]=1;
const WAFFE={sword:'waffe',bow:'waffe',longbow:'waffe',dagger:'waffe',greatsword:'gross',crossbow:'gross',spear:'stange',halberd:'stange',scythe:'stange',axe:'stange',axt:'werkzeug',spitzhacke:'werkzeug',mace:'wucht',warhammer:'wucht',flail:'wucht',tome_fire:'buch',tome_frost:'buch',tome_storm:'buch',tome_light:'buch',staff:'geraet',rod:'geraet',hoe:'geraet',torch:'geraet',lute:'geraet'};
// Bogen mit beweglicher Sehne: Knochen 1 zieht die Mitte zurück, dazu ein Pfeil (nur gespannt gezeichnet)
function bogen(n,k){const z=n+'|'+k;if(M.data[z])return z;const d=M.data[n],S=d.h.s/32767,P=new Int16Array(d.vb.buffer.slice(d.vb.byteOffset,d.vb.byteOffset+d.h.v*28)),I=new Uint16Array(d.ib.buffer.slice(d.ib.byteOffset,d.ib.byteOffset+d.ib.byteLength)),[i0,m]=d.h.r[k],vb=[],ib=[],neu=new Map(),roh=new Uint8Array(P.buffer);
 let yo=0,uv=null,holz=null;const sehne=v=>Math.abs(P[v*14]*S)<.008&&P[v*14+2]*S<-.165,innen=v=>Math.abs(P[v*14+1]*S)<yo*.8;for(let i=i0;i<i0+m;i++)yo=Math.max(yo,Math.abs(P[I[i]*14+1]*S));
 for(let i=i0;i<i0+m;i+=3){const t=[I[i],I[i+1],I[i+2]];if(t.every(sehne)&&t.some(innen)){uv=t[0];continue;}for(const v of t){if(!holz&&Math.abs(P[v*14+1]*S)>yo*.3)holz=v;let q=neu.get(v);if(q===undefined){neu.set(v,q=vb.length);vb.push(roh.slice(v*28,v*28+28));}ib.push(q);}}
 const nh=ib.length,rohr=(von,L,r)=>{for(let a=0;a<L.length;a++)for(let j=0;j<=6;j++){const w=j/6*6.2832,c=Math.cos(w),s=Math.sin(w),[x,y,z,quer,g]=L[a],b=roh.slice(von*28,von*28+28),p=new Int16Array(b.buffer),e=new Int8Array(b.buffer),rr=r*(L[a][5]===undefined?1:L[a][5]),q=quer?[c*rr,s*rr,0]:[c*rr,0,s*rr];p[0]=(x+q[0])/S;p[1]=(y+q[1])/S;p[2]=(z+q[2])/S;for(let i=0;i<3;i++){e[8+i]=q[i]/(rr||1)*127;e[12+i]=(quer?[0,0,1]:[0,1,0])[i]*127;}b.fill(0,20,28);b[20]=0;b[21]=1;b[25]=Math.round(g*255);b[24]=255-b[25];if(a&&j){const t=vb.length;ib.push(t-8,t-7,t-1,t-7,t,t-1);}vb.push(b);}};
 const st=yo*.89;rohr(uv===null?holz:uv,[[0,-st,SEHNE,0,.06],[0,0,SEHNE,0,1],[0,st,SEHNE,0,.06]],.0032);const ns=ib.length;rohr(holz,[[.004,0,SEHNE,1,1],[.012,0,.40,1,1]],.0055);rohr(uv===null?holz:uv,[[.012,0,.40,1,1,1],[.012,0,.415,1,1,2.2],[.0125,0,.47,1,1,.05]],.0055);
 const V=new Uint8Array(vb.length*28);vb.forEach((b,i)=>V.set(b,i*28));M.data[z]={h:{v:vb.length,i:ib.length,s:d.h.s,r:{alles:[0,ns],pfeil:[ns,ib.length-ns]}},vb:V,ib:new Uint8Array(Uint16Array.from(ib).buffer),von:n};return z;}
// Aus Stock und Stein (die Farbe STEINZEUG setzt playerLook in r2d.js): eigene Modelle in natürlichen Farben
const STEINZEUG='#8b8881',ROH={axt:1,spitzhacke:1,hoe:1,spear:1};
M.waffe=(kind,W,c,zu)=>{const zg=zu===undefined?zug:zu;zug=0;const n='rs_'+(c===STEINZEUG&&ROH[kind]?'steinzeug':WAFFE[kind])+'_m';if(!WAFFE[kind]||!M.on||G.settings.quality==='low'||!M.want(n))return false;const f=c&&!/bow$|^tome/.test(kind)||kind==='crossbow'&&c?api.C(c):W1,T=new Float32Array(30).fill(1);T.set([.72,.66,.60],6);T.set(f.map(v=>.06+v*.64),9);
 const r=M.data[n].h.r,Z=(M,k)=>r[k]&&Q.push({n,M:Float32Array.from(M),B:STARR,T,fl:0,rg:[r[k]],hr:null,T2:null}),Q=M.queue();if(/bow$/.test(kind)&&kind!=='crossbow'&&r[kind]){const z=bogen(n,kind),b=STARR.slice();b[12+11]=-SPANN*zg;const a=M.data[z].h.r;Q.push({n:z,M:Float32Array.from(W),B:b,T,fl:0,rg:zg>.05?[a.alles,a.pfeil]:[a.alles],hr:null,T2:null});return true;}
 if(!Z(W,kind.replace('_','')))return false;
 // Kugel des Morgensterns pendelt am Ende des Stiels
 if(kind==='flail'){const a=Math.sin(G.time*5)*.3,co=Math.cos(a),si=Math.sin(a),y=-.45,N=Float32Array.from(W);for(let i=0;i<4;i++){const A=W[i],B=W[4+i];N[i]=A*co+B*si;N[4+i]=B*co-A*si;N[12+i]=W[12+i]+A*(si*y)+B*(y-co*y);}Z(N,'kugel');}
 return true;};
return M;};
