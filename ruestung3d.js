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
 krone:{helm:'hut_krone'},
 stroh:{helm:'dorf_stroh'},wache:{helm:'dorf_eisenhut',chest:'dorf_waffenrock',legs:'waldlaeufer_legs',boots:'waldlaeufer_boots'},filz:{helm:'dorf_filz'},baecker:{helm:'dorf_baecker'},barett:{helm:'dorf_barett'},eisenhut:{helm:'dorf_eisenhut'},walkuere:{helm:'dorf_walkuere'}};
// Merkmale ohne Ausrüstungsplatz: Brille, Tierohren, Schwanz, Flügel
const OHR={fox:'tier_ohrfuchs',wolf:'tier_ohrfuchs',cat:'tier_ohrkatze',dog:'tier_ohrhund'},SCHW={fox:'tier_schwfuchs',wolf:'tier_schwwolf',cat:'tier_schwkatze',dog:'tier_schwhund'};
function merkmale(o,helm){const L=[],f=o.fur||o.hair||'#8a6a4a',zu=(n,c)=>L.push([n,c,'zu',DATEI(n.split('_')[0],o)]);if(o.glasses&&!(helm&&OHNE_HAAR[helm]))zu('brille_helm');if(o.ears&&OHR[o.ears]&&!helm)zu(OHR[o.ears],f);if(o.tail&&SCHW[o.tail])zu(SCHW[o.tail],f);if(o.wings)zu('tier_fluegel',o.wings);return L;}

// Welche alten Merkmale ein Teil ersetzt und welche Körperteile darunter verschwinden
const ERSATZ={helm:['crown','helm','hood','hat','witch','turban','beak','beakHat','diadem','boneCrown','nemes'],chest:['plate','coat','feath','robe','dress','skirt','collar'],legs:['dress','skirt'],boots:[],cape:['cape'],zu:['glasses','ears','tail','wings']};
const WEG={ritter_helm:['head','eyes'],ritter_chest:['hands','tunika','borte','guertel','schnalle','beutel'],ritter_boots:['stiefel'],waldlaeufer_chest:['borte','guertel','schnalle','beutel'],waldlaeufer_boots:['stiefel'],waldlaeufer_legs:['hose'],robe_chest:['tunika','hose','borte','guertel','schnalle','beutel'],pelz_chest:['tunika','borte','guertel','schnalle','beutel'],pelz_boots:['stiefel'],dorf_waffenrock:['tunika','borte','guertel','schnalle','beutel'],mantel_chest:['tunika','borte','guertel','schnalle','beutel'],schuppen_chest:['tunika','borte','guertel','schnalle','beutel'],
 sah_kragen:['borte'],sah_sandalen:['stiefel'],rock_legs:['hose','guertel','schnalle','beutel']};
const KOERPER=['head','hands','eyes','tunika','borte','hose','stiefel','guertel','schnalle','beutel'],OHNE_HAAR={ritter_helm:1,mor_maske:1};
// Kopfbedeckungen: Haare darüber oder außerhalb fallen weg, sonst stechen sie durch. Antwort true = weg (Meter im Ruhezustand)
const HUT={waldlaeufer_helm:(x,y)=>y>.850-.145*x,hut_spitz:(x,y)=>y>.850,hut_turban:(x,y)=>y>.866,dorf_stroh:(x,y)=>y>.866,dorf_filz:(x,y)=>y>.866,dorf_baecker:(x,y)=>y>.866,dorf_barett:(x,y)=>y>.862,dorf_walkuere:(x,y)=>y>.862,dorf_eisenhut:(x,y,z)=>y>.850||y<.70||(x/.092)**2+((z-.046)/.112)**2>1,pelz_helm:(x,y,z)=>y>.850||y>.76&&Math.abs(x)>.088,
 hut_haube:(x,y,z)=>y>.930||y<.70||(x/.108)**2+((z-.046)/.118)**2>1,
 // lange Haare stecken unter Robe und Mantel
 robe_chest:(x,y)=>y<.61,mantel_chest:(x,y)=>y<.64,schuppen_helm:(x,y,z)=>y>.838||y<.66||(x/.112)**2+((z-.046)/.128)**2>1,sah_nemes:(x,y,z)=>y>.838||y<.66||(x/.108)**2+((z-.046)/.122)**2>1,pelz_chest:(x,y)=>y<.66};
function hutHaar(n,k){const z=n+'|'+k;if(M.data[z])return z;const d=M.data[n],weg=HUT[k],S=d.h.s/32767,P=new Int16Array(d.vb.buffer,d.vb.byteOffset,d.h.v*14),I=new Uint16Array(d.ib.buffer.slice(d.ib.byteOffset,d.ib.byteOffset+d.ib.byteLength));
 const drin=v=>{const i=v*14;return weg(P[i]*S,P[i+1]*S,P[i+2]*S);},ib=[],vs=[],r={};
 for(const s in d.h.r){const [i0,m,v0]=d.h.r[s],neu=new Map(),st=ib.length,sv=vs.length;for(let i=i0;i<i0+m;i+=3){const t=[I[i]+v0,I[i+1]+v0,I[i+2]+v0];if(t.some(drin))continue;for(const v of t){let q=neu.get(v);if(q===undefined){q=neu.size;neu.set(v,q);vs.push(v);}ib.push(q);}}r[s]=[st,ib.length-st,sv];}
 const vb=new Uint8Array(vs.length*28);vs.forEach((v,i)=>vb.set(d.vb.subarray(v*28,v*28+28),i*28));M.data[z]={h:{v:vs.length,i:ib.length,s:d.h.s,r},vb,ib:new Uint8Array(Uint16Array.from(ib).buffer)};return z;}
let wo=null,wk=null;
// Unter Kleid und langer Robe sieht man die Hose nicht, sie würde beim Laufen nur durchstechen.
// Teile dieser Figur: [[Modellname, Farbe, Platz, Datei], …] oder null, wenn etwas fehlt
function teile(o){if(wo===o)return wk;wo=o;wk=null;const rs=o.crown&&!(o.rs&&o.rs.helm)?Object.assign({},o.rs,{helm:['krone']}):o.rs;const zu=o.glasses||o.ears||o.tail||o.wings;if(!rs&&!o.cape&&!zu||!M.on)return null;const L=[],kleid=!(rs&&(rs.chest||rs.legs&&(SATZ[rs.legs[0]]||{}).legs==='rock_legs'))&&(o.dress||o.skirt),lang=rs&&rs.chest&&(SATZ[rs.chest[0]]||{}).chest==='robe_chest';if(o.robe&&!(rs&&rs.chest))return null;
 for(const s of ['helm','chest','legs','boots']){const t=rs&&rs[s];if(!t||s==='legs'&&(kleid||lang))continue;const q=SATZ[t[0]];if(!q)return null;for(const m of q[s].split(' '))L.push([m,t[1],s,DATEI(m.split('_')[0],o)]);}
 if(o.cape)L.push(['umhang_cape',o.cape,'cape',DATEI('umhang',o)]);if(zu)L.push(...merkmale(o,rs&&rs.helm&&(L[0]||[])[0]));let da=1;for(const t of L)if(!M.want(t[3]))da=0;return wk=da&&L.length?L:null;}
const ohne=(o,L)=>{const q=Object.assign({},o);for(const t of L)for(const k of ERSATZ[t[2]])q[k]=null;return q;};
M.can=o=>{const L=teile(o);return L?can0(ohne(o,L)):can0(o);};
M.char=function(o,W,s,px){const L=teile(o);if(!L)return char0(o,W,s,px);const ws=char0(ohne(o,L),W,s,px),Q=M.queue(),e=Q[Q.length-1],r=M.data[e.n].h.r,weg={};
 for(const t of L){for(const k of WEG[t[0]]||[])weg[k]=1;if(HUT[t[0]]&&e.hr){const i=t[2]==='helm'?e.rg.indexOf(r.haar):-1,z=e.hr[1].slice();if(i>0){e.rg.splice(i,1);z.push(o.fem?'shoulder':'side');}e.hr=[hutHaar(e.hr[0],t[0]),z];}if(OHNE_HAAR[t[0]]){e.hr=null;e.rg=e.rg.slice(0,1);}}
 if(weg.tunika===undefined&&L.some(t=>t[0]==='waldlaeufer_chest'))e.T.set([.78,.70,.56],3);if(L.some(t=>t[0]==='sah_kragen'))e.T.set([.96,.93,.86],3);if(L.some(t=>t[0]==='ritter_legs'))e.T.set([.42,.33,.27],6);
 const rg=[];for(const k of KOERPER)if(!weg[k]){const a=r[k],l=rg[rg.length-1];if(!a)continue;if(l&&l[0]+l[1]===a[0])l[1]+=a[1];else rg.push(a.slice());}
 if(!o.gest)e.rg=rg.concat(e.rg.slice(1));
 // Leder nimmt Farbe matter an als das Tuch des Umhangs
 for(const [mn,c,s2,n] of L){const f=c?api.C(c):W1,T=new Float32Array(30).fill(1);const g=(f[0]+f[1]+f[2])/3;T.set(n[3]==='d'||n[3]==='t'&&mn[0]==='t'?f.map(v=>.03+v*1.12):mn==='sah_sandalen'?[e.T[0]/1.08,e.T[1]/1.27,e.T[2]/1.42]:f.map(v=>s2==='cape'?.05+v*1.05:.05+(v*.55+g*.45)*.86),3);T.set(mn==='waldlaeufer_helm'?[.80,.72,.50]:[.70,.54,.43],6);T.set(f.map(v=>.06+v*.64),9);const h=M.data[n].h.r,q=[h[mn.split('_')[1]]];if(mn==='waldlaeufer_chest'&&!o.cape)q.push(h.koecher);Q.push({n,M:e.M,B:e.B,T,fl:e.fl,rg:q,hr:null,T2:null});}
 return ws;};
// Hand mit Ärmel für die Ich-Ansicht: die Figur steht so im Raum, dass ihre Waffenhand den Griff W umschließt (Schaft entlang Y),
// der Unterarm zeigt zum Ellbogen E. Alle übrigen Knochen fallen in einem Punkt zusammen, vom Körper bleibt nichts zu sehen.
const LEER={hair:null,beard:null,cape:null,lcape:null,crown:null,helm:null,hood:null,hat:null,witch:null,turban:null,beak:null,beakHat:null,diadem:null,boneCrown:null,nemes:null,glasses:null,ears:null,tail:null,wings:null,ear:'none',marks:[],mark:null,lipC:null,wkind:'sword',windup:0,swing:0,moving:false,anim:0,build:'normal',fat:0,musc:0,thin:0,flash:0,sitLegs:0,climb:0,ride:0};
const m3=(a,b)=>{const o=[];for(let r=0;r<3;r++)for(let c=0;c<3;c++)o.push(a[r*3]*b[c]+a[r*3+1]*b[3+c]+a[r*3+2]*b[6+c]);return o;},v3=(a,v)=>[0,3,6].map(r=>a[r]*v[0]+a[r+1]*v[1]+a[r+2]*v[2]),ab=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]];
function dreh(a,b){const L=v=>{const l=Math.hypot(...v)||1;return v.map(x=>x/l);};a=L(a);b=L(b);const [x,y,z]=[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],c=a[0]*b[0]+a[1]*b[1]+a[2]*b[2],k=1/Math.max(.02,1+c);return[x*x*k+c,x*y*k-z,x*z*k+y,x*y*k+z,y*y*k+c,y*z*k-x,x*z*k-y,y*z*k+x,z*z*k+c];}
// Noch nicht freigegeben: Fingerhaltung wird überarbeitet, bis dahin bleiben in der Ich-Ansicht die bisherigen Hände
const HAND_NEU=false;
M.hand=function(o,W,E,seite){if(!HAND_NEU||!M.on||G.settings.quality==='low')return false;const q=Object.assign({},o,LEER,{rs:o.rs&&o.rs.chest?{chest:o.rs.chest}:null});if(!M.can(q))return false;
 const Q=M.queue(),i0=Q.length,ws=M.char(q,W1M,1,0);if(!ws||Q.length===i0)return false;const e0=Q[i0],J=M.data[e0.n].h.j,B0=e0.B,K=i=>({R:[0,1,2,4,5,6,8,9,10].map(k=>B0[i*12+k]),t:[3,7,11].map(k=>B0[i*12+k])}),an=(b,p)=>v3(b.R,p).map((x,i)=>x+b.t[i]);
 // Lage des Griffs in der Figur: g = Drehung, gp = Punkt. Welt = W * Spiegel * (Punkt in Griffkoordinaten)
 const m=ws.m,rx=-1.35,c=Math.cos(rx),s=Math.sin(rx),g=m3([m[0],m[4],m[8],m[1],m[5],m[9],m[2],m[6],m[10]],[1,0,0,0,c,-s,0,s,c]),gt=[g[0],g[3],g[6],g[1],g[4],g[7],g[2],g[5],g[8]],gp=[m[12],m[13],m[14]],sp=seite<0?-1:1,hk=/axe|mace|hammer|flail/.test(o.wkind)?1.38:1.2;
 const ZR=[W[0]*sp,W[4],W[8],W[1]*sp,W[5],W[9],W[2]*sp,W[6],W[10]].map(v=>v*hk),MR=m3(ZR,gt),mv=v3(MR,gp),MW=new Float32Array([MR[0],MR[3],MR[6],0,MR[1],MR[4],MR[7],0,MR[2],MR[5],MR[8],0,W[12]-mv[0],W[13]-mv[1],W[14]-mv[2],1]);
 // Ellbogen in Figurkoordinaten (MR hat gleichmäßige Größe k)
 const k2=(W[4]*W[4]+W[5]*W[5]+W[6]*W[6])*hk*hk,d=[E[0]-MW[12],E[1]-MW[13],E[2]-MW[14]],el=[0,1,2].map(i=>(MR[i]*d[0]+MR[3+i]*d[1]+MR[6+i]*d[2])/k2);
 const ha=K(11),la=K(9),ua=K(7),ph=an(ha,J.hand.l),zu=ab(ph,el),la2=m3(dreh(v3(la.R,ab(J.hand.l,J.larm.l)),zu),la.R),lt=ab(ph,v3(la2,J.hand.l)),pe=v3(la2,J.larm.l).map((x,i)=>x+lt[i]),zl=Math.hypot(...zu)||1,zn=zu.map(x=>x/zl),
  // Oberarm gestreckt, damit der Ärmel immer bis aus dem Bild reicht
  ua2=m3([0,1,2].flatMap(r=>[0,1,2].map(c=>(r===c?1:0)+1.6*zn[r]*zn[c])),m3(dreh(v3(ua.R,ab(J.larm.l,J.uarm.l)),zu),ua.R)),ut=ab(pe,v3(ua2,J.larm.l)),ps=v3(ua2,J.uarm.l).map((x,i)=>x+ut[i]);
 const O=new Float32Array(228);for(let i=0;i<19;i++)for(let r=0;r<3;r++)O[i*12+r*4+3]=ps[r];const setz=(i,R,t)=>{for(let r=0;r<3;r++){for(let j=0;j<3;j++)O[i*12+r*4+j]=R[r*3+j];O[i*12+r*4+3]=t[r];}};setz(7,ua2,ut);setz(9,la2,lt);setz(11,ha.R,ha.t);
 for(let i=i0;i<Q.length;i++){const e=Q[i];e.M=MW;e.B=O;if(i===i0){e.rg=e.rg.slice(0,Math.max(1,e.rg.findIndex(r=>r===M.data[e.n].h.r.braue)));e.hr=null;}}
 return true;};
const W1M=new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]);
// Waffe in der Hand: starr, W = Lage der Hand (Griff im Ursprung, Klinge nach unten). false = alte Form
const STARR=new Float32Array(228);for(let i=0;i<19;i++)for(let k=0;k<3;k++)STARR[i*12+k*5]=1;
const WAFFE={sword:'waffe',bow:'waffe',longbow:'waffe',dagger:'waffe',greatsword:'gross',crossbow:'gross',spear:'stange',halberd:'stange',scythe:'stange',axe:'stange',mace:'wucht',warhammer:'wucht',flail:'wucht',tome_fire:'buch',tome_frost:'buch',tome_storm:'buch',tome_light:'buch'};
M.waffe=(kind,W,c)=>{const n='rs_'+WAFFE[kind]+'_m';if(!WAFFE[kind]||!M.on||G.settings.quality==='low'||!M.want(n))return false;const f=c&&!/bow$|^tome/.test(kind)||kind==='crossbow'&&c?api.C(c):W1,T=new Float32Array(30).fill(1);T.set([.72,.66,.60],6);T.set(f.map(v=>.06+v*.64),9);
 const r=M.data[n].h.r,Z=(M,k)=>r[k]&&Q.push({n,M:Float32Array.from(M),B:STARR,T,fl:0,rg:[r[k]],hr:null,T2:null}),Q=M.queue();if(!Z(W,kind.replace('_','')))return false;
 // Kugel des Morgensterns pendelt am Ende des Stiels
 if(kind==='flail'){const a=Math.sin(G.time*5)*.3,co=Math.cos(a),si=Math.sin(a),y=-.45,N=Float32Array.from(W);for(let i=0;i<4;i++){const A=W[i],B=W[4+i];N[i]=A*co+B*si;N[4+i]=B*co-A*si;N[12+i]=W[12+i]+A*(si*y)+B*(y-co*y);}Z(N,'kugel');}
 return true;};
return M;};
