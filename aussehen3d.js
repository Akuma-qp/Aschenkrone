'use strict';
// ---------- Aussehen an den neuen Figuren (3D) ----------
// Oberweite, Brauenform, Lippenfarbe, Zeichen im Gesicht und Ohrringe für die Modelle aus r3m.js.
// Netze werden nur beim Ändern neu gerechnet und dann behalten, pro Bild kostet das nichts extra.
// Zahlen und Masken stammen aus werkzeuge/blender/aussehen.py (modelle/brust.json, modelle/gesicht.webp).
window.AKAU=function(M,api){
const G0=api.G,AKHT=window.AKHT,D=M.data,char0=M.char,STUFE=[0,.35,.7,1],MAX=24,FIG={mensch:'m',kleid_m:'m',frau:'f',kleid:'f'};
let feld=null,bild=null,tex=null,texGl=null;const merk=new Map();
// Rüstung aus Stoff und Leder macht die Form mit, Metall bleibt starr
const WEICH=/^rs_(faser|waldlaeufer|robe|pelz|mantel|mor|sah)/;
const v=api.ver||'';
fetch('./modelle/brust.json'+v).then(r=>{if(!r.ok)throw new Error('brust');return r.json();}).then(j=>{for(const g of 'mf')j[g].d=j[g].d.map(s=>Int8Array.from(atob(s),c=>c.charCodeAt(0)));feld=j;}).catch(e=>console.warn('Modell fehlt:',e.message));
{const i=new Image();i.onload=()=>{bild=i;};i.onerror=()=>console.warn('Modell fehlt: gesicht');i.src='./modelle/gesicht.webp'+v;}
// Haut des Gesichts von nahem: Farbe und Relief (werkzeuge/blender/gesicht2.py). Fehlen sie, bleibt die gröbere Haut des Modells
let fein=null,feinT=null,feinL=null;Promise.all(['gesichtf','gesichtr'].map(n=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>no(new Error(n));i.src='./modelle/'+n+'.webp'+v;}))).then(b=>{fein=b;}).catch(e=>console.warn('Modell fehlt:',e.message));
// Verschiebung nach vorn (in Modellmaß) an der Stelle x, y für Oberweite b von 0 bis 1
function mischung(g,b){const F=feld[g];let k=0;while(k<2&&b>STUFE[k+1])k++;const t=(b-STUFE[k])/(STUFE[k+1]-STUFE[k]),A=F.d[k],B=F.d[k+1],n=A.length,o=new Float32Array(n);for(let i=0;i<n;i++)o[i]=(A[i]*(1-t)+B[i]*t)*F.k;
 return(x,y)=>{const u=Math.abs(x)/F.s,w=(y-F.y0)/F.s;if(u>=F.nx-1||w<0||w>=F.ny-1)return 0;const i=u|0,j=w|0,a=u-i,c=w-j,p=j*F.nx+i;return(o[p]*(1-a)+o[p+1]*a)*(1-c)+(o[p+F.nx]*(1-a)+o[p+F.nx+1]*a)*c;};}
function merke(key,bau){let n=merk.get(key);if(n){merk.delete(key);merk.set(key,n);return n;}const d=bau();if(!d)return null;D[key]=d;merk.set(key,key);
 if(merk.size>MAX){const alt=merk.keys().next().value;merk.delete(alt);M.weg(alt);delete D[alt];}return key;}
// Punkte a bis e im Speicher vb nach vorn schieben, Richtungen passend mitdrehen
function form(vb,s,a,e,f){const S=new Int16Array(vb.buffer),C=new Int8Array(vb.buffer),k=s/32767;let n=0;
 for(let i=a;i<e;i++){const p=i*14,q=i*28,x=S[p]*k,y=S[p+1]*k,z=S[p+2]*k;if(z<-.03)continue;let arm=0;for(let j=0;j<4;j++){const b=vb[q+20+j];if(b>6&&b<13)arm+=vb[q+24+j]/255;}
  const g=Math.min(1,(z+.03)/.07)*(1-Math.min(1,arm*1.4)),d=f(x,y)*g;if(Math.abs(d)<1e-4)continue;n++;S[p+2]=Math.max(-32767,Math.min(32767,(z+d)/k));
  const h=.008,dx=(f(x+h,y)-f(x-h,y))/(2*h)*g,dy=(f(x,y+h)-f(x,y-h))/(2*h)*g;let nx=C[q+8]-dx*C[q+10],ny=C[q+9]-dy*C[q+10],nz=C[q+10],l=127/(Math.hypot(nx,ny,nz)||1);C[q+8]=nx*l;C[q+9]=ny*l;C[q+10]=nz*l;
  const tz=C[q+14]+dx*C[q+12]+dy*C[q+13];l=127/(Math.hypot(C[q+12],C[q+13],tz)||1);C[q+12]*=l;C[q+13]*=l;C[q+14]=tz*l;}
 return n;}
// ---------- Gesichtsregler ----------
// o.gf: Werte von -1 bis 1. Jeder Regler verschiebt den Raum um eine Stelle des Gesichts (Mitte, Reichweite, Verschiebung), darum gehen Brauen, Bart, Haare und Ohrringe von selbst mit.
// Stellen am Mann gemessen, bei der Frau liegen sie HF(name) höher. Verschiebung bekommt a = Abstand von der Mitte (x immer zur Seite hin positiv)
const HF=n=>/^(aug|bra|ohr)/.test(n)?0:/^(mun|lip)/.test(n)?.001:.005,AUGE=[.0315,.8216,.135],GESICHT={
 augg:[AUGE,[.021,.017,.04],(a,o)=>{o[0]=a[0]*.20;o[1]=a[1]*.26;o[2]=a[2]*.10;},1],
 auga:[AUGE,[.024,.020,.04],(a,o)=>{o[0]=.0045;},1],
 augh:[AUGE,[.030,.022,.04],(a,o)=>{o[1]=.005;},1],
 augn:[AUGE,[.024,.020,.04],(a,o)=>{o[1]=a[0]*.24;},1],
 brau:[[.040,.847,.150],[.040,.014,.04],(a,o)=>{o[1]=.006;}],
 brauv:[[.028,.845,.155],[.040,.013,.03],(a,o)=>{o[2]=.005;}],
 nasg:[[0,.787,.155],[.022,.024,.030],(a,o)=>{o[0]=a[0]*.28;o[1]=a[1]*.22;o[2]=a[2]*.40;},0,.6],
 nasl:[[0,.783,.172],[.017,.017,.022],(a,o)=>{o[1]=-.008;}],
 nasb:[[0,.783,.160],[.022,.020,.028],(a,o)=>{o[0]=a[0]*.45;},0,.7],
 nasr:[[0,.805,.166],[.011,.013,.022],(a,o)=>{o[2]=.0045;}],
 mundb:[[0,.752,.155],[.036,.012,.035],(a,o)=>{o[0]=a[0]*.32;}],
 lippen:[[0,.752,.158],[.026,.012,.025],(a,o)=>{o[1]=a[1]*.40;o[2]=.0030;}],
 mundh:[[0,.752,.155],[.034,.014,.035],(a,o)=>{o[1]=.004;}],
 mundw:[[.025,.752,.148],[.016,.013,.035],(a,o)=>{o[0]=.0008;o[1]=.0042;}],
 kinnl:[[0,.706,.125],[.038,.022,.055],(a,o)=>{o[1]=-.010;}],
 kinnv:[[0,.714,.145],[.030,.019,.045],(a,o)=>{o[2]=.009;}],
 kinnb:[[0,.714,.130],[.042,.019,.050],(a,o)=>{o[0]=a[0]*.38;}],
 kiefer:[[.052,.740,.060],[.032,.026,.055],(a,o)=>{o[0]=.0085;}],
 wange:[[.046,.763,.112],[.024,.022,.034],(a,o)=>{o[0]=.0055;o[2]=.0040;}],
 wangenk:[[.052,.797,.112],[.024,.013,.034],(a,o)=>{o[0]=.0045;o[2]=.0040;}],
 // Zweite Reihe Regler (31.12.2026)
 stirn:[[0,.880,.160],[.055,.030,.045],(a,o)=>{o[2]=.015;},0,.7],
 schlaefe:[[.070,.850,.100],[.024,.030,.045],(a,o)=>{o[0]=.0105;}],
 gbreit:[[0,.780,.110],[.085,.085,.080],(a,o)=>{o[0]=a[0]*.20;}],
 glang:[[0,.760,.130],[.085,.055,.070],(a,o)=>{o[1]=a[1]*.24;}],
 augt:[AUGE,[.026,.018,.050],(a,o)=>{o[2]=.0070;},1],
 braua:[[.020,.847,.155],[.022,.013,.040],(a,o)=>{o[0]=.0085;}],
 braun:[[.040,.847,.150],[.034,.013,.040],(a,o)=>{o[1]=a[0]*.42;}],
 nass:[[0,.784,.184],[.015,.012,.016],(a,o)=>{o[1]=.0095;}],
 nasw:[[0,.826,.155],[.011,.012,.022],(a,o)=>{o[2]=.0085;}],
 oberl:[[0,.757,.160],[.024,.0065,.022],(a,o)=>{o[1]=.0040;o[2]=.0045;}],
 unterl:[[0,.746,.158],[.022,.0070,.022],(a,o)=>{o[1]=-.0042;o[2]=.0048;}],
 mundv:[[0,.752,.155],[.034,.016,.035],(a,o)=>{o[2]=.0080;}],
 unterk:[[0,.694,.095],[.040,.016,.045],(a,o)=>{o[1]=-.019;o[2]=.006;},0,.45],
 kehl:[[0,.672,.085],[.015,.017,.035],(a,o)=>{o[2]=.0105;},0,.35],
 ohrab:[[.078,.800,.045],[.024,.045,.045],(a,o)=>{o[0]=Math.max(0,a[0]+.004)*.95;o[2]=-Math.max(0,a[0]+.004)*.25;},1,.6],
 ohrs:[[.086,.836,.030],[.016,.017,.030],(a,o)=>{const k=Math.max(0,Math.min(1,(a[0]+.014)/.008));o[1]=.040*k;o[2]=-.014*k;o[0]=.007*k;},0,.15],
 ohr:[[.078,.800,.045],[.024,.045,.045],(a,o)=>{const k=Math.max(0,a[0]+.004);o[0]=k*.45;o[1]=a[1]*.30*Math.min(1,k/.006);o[2]=a[2]*.30*Math.min(1,k/.006);},1]};
const gA=[0,0,0],gO=[0,0,0];
// Verschiebung an der Stelle p (x schon positiv), Ergebnis in r
function zug(L,x,y,z,r){r[0]=r[1]=r[2]=0;for(const [G1,w,dy] of L){const [m,R,f,flach]=G1;gA[0]=x-m[0];gA[1]=y-m[1]-dy;gA[2]=z-m[2];const u=gA[0]/R[0],q=gA[1]/R[1],s=gA[2]/R[2],d=u*u+q*q+s*s;if(d>7)continue;const k=(w<0&&G1.length>4?w*G1[4]:w)*Math.exp(flach?-d*d*.7:-d);gO[0]=gO[1]=gO[2]=0;f(gA,gO);
  // Seitliche Verschiebung läuft zur Gesichtsmitte hin auf null aus
  r[0]+=k*gO[0]*(m[0]?Math.min(1,x/.012):1);r[1]+=k*gO[1];r[2]+=k*gO[2];}}
// ---------- Körperformen ----------
// o.km: dieselbe Rechnung an Po, Hüfte, Nacken und Brust. Kleidung, Rüstung, Umhang und lange Haare laufen durch dieselbe Verschiebung, darum schaut nichts heraus. Arme bleiben, wo sie sind
const RUMPF={
 po:[[.066,.005,-.100],[.088,.095,.095],(a,o)=>{o[2]=-.068;},0,.55],
 poh:[[.066,.000,-.120],[.085,.080,.085],(a,o)=>{o[1]=.042;}],
 pob:[[.175,.030,-.030],[.080,.105,.110],(a,o)=>{o[0]=.046;},0,.6],
 seite:[[.165,.255,.010],[.080,.060,.120],(a,o)=>{o[0]=.052;},0,.6],
 nacken:[[.095,.635,-.005],[.055,.045,.060],(a,o)=>{o[1]=.036;},0,.5],
 brusth:[[.075,.450,.150],[.085,.090,.070],(a,o)=>{o[1]=.040;}],
 brusta:[[.075,.450,.150],[.075,.085,.070],(a,o)=>{o[0]=.026;}],
 // Kein Regler: Unter dem weiten Ausschnitt des Heilergewands sinkt die Schulter am Hals etwas ein, sonst blitzt neben der Kapuze Haut durch
 kragen:[[.100,.625,-.010],[.045,.040,.060],(a,o)=>{o[1]=-.024;}]};
const rumpfwerte=(km,brust)=>{let k=null;for(const n in RUMPF)if(km&&km[n]&&(brust||n.slice(0,5)!=='brust'))(k||(k={}))[n]=Math.round(km[n]*50)/50;return k;};
function rumpf(vb,s,e,w){return zuege(vb,s,e,Object.keys(w).map(n=>[RUMPF[n],w[n],0]),-.35,.75,.32,true);}
const gesicht=(vb,s,e,gf,g)=>zuege(vb,s,e,Object.keys(gf).filter(n=>GESICHT[n]).map(n=>[GESICHT[n],gf[n],g==='f'?HF(n):0]),.62,9,.13,false);
function zuege(vb,s,e,L,von,bis,breit,arme){const S=new Int16Array(vb.buffer),C=new Int8Array(vb.buffer),k=s/32767,h=.0015,r=[0,0,0],a=[0,0,0],b=[0,0,0],c=[0,0,0];let n=0;
 for(let i=0;i<e;i++){const p=i*14,q=i*28,y=S[p+1]*k;if(y<von||y>bis)continue;const x0=S[p]*k,sg=x0<0?-1:1,x=x0*sg,z=S[p+2]*k;if(x>breit)continue;let frei=1;if(arme){for(let j=0;j<4;j++){const b=vb[q+20+j];if(b>6&&b<13)frei-=vb[q+24+j]/255*1.4;}if(frei<=0)continue;}zug(L,x,y,z,r);if(arme)for(let j=0;j<3;j++)r[j]*=frei;if(Math.abs(r[0])+Math.abs(r[1])+Math.abs(r[2])<2e-5)continue;n++;
  S[p]=(x+r[0])*sg/k;S[p+1]=(y+r[1])/k;S[p+2]=(z+r[2])/k;
  // Richtung mitdrehen: n' = n - (Ableitung der Verschiebung)^T n
  zug(L,x+h,y,z,a);zug(L,x,y+h,z,b);zug(L,x,y,z+h,c);if(arme)for(const v of [a,b,c])for(let j=0;j<3;j++)v[j]*=frei;const N=[C[q+8]*sg,C[q+9],C[q+10]],o=[a,b,c].map((v,j)=>N[j]-((v[0]-r[0])*N[0]+(v[1]-r[1])*N[1]+(v[2]-r[2])*N[2])/h),l=127/(Math.hypot(...o)||1);C[q+8]=o[0]*l*sg;C[q+9]=o[1]*l;C[q+10]=o[2]*l;}
 return n;}
// ---------- Feineres Netz an Brust, Bauch und Po ----------
// Die Kleidung hat dort nur wenige große Dreiecke, verschoben sehen sie eckig aus. Darum werden sie einmal je Modell geteilt (Punkte wölben sich nach den Richtungen der Nachbarn),
// an Brust und Po geglättet und dann behalten. Alte Punkte behalten ihre Nummern, die sparsamen Netze für die Ferne gelten also weiter. ab[i] = neues erstes Dreieck des alten Dreiecks i
const KANTE=.021,glocke=(x,y,z,m,r)=>Math.exp(-(((Math.abs(x)-m[0])/r[0])**2+((y-m[1])/r[1])**2+((z-m[2])/r[2])**2));
// Das dauert je Modell eine halbe Sekunde und mehr. Darum rechnet M.vorab es nach dem Start in kleinen Stücken fertig (yield = hier darf eine Pause sein), feiner(n) holt nur den Rest nach
function feiner(n){const d=D[n];if(d.fein!==undefined)return d.fein;const g=d.fg||(d.fg=feinerBau(n,d));while(!g.next().done);d.fg=null;return d.fein;}
const VORAB=['mensch','frau'];M.vorab=ms=>{const n=VORAB.find(k=>D[k]&&D[k].fein===undefined);if(!n)return false;const d=D[n],g=d.fg||(d.fg=feinerBau(n,d)),t=performance.now();do{if(g.next().done){d.fg=null;break;}}while(performance.now()-t<ms);return true;};
const faecher=()=>Array.from({length:64},()=>new Map());// viele kleine Tabellen statt einer großen: die braucht beim Wachsen jedes Mal mehrere Millisekunden
function*feinerBau(n,d){if(!d.ib||Object.values(d.h.r).some(q=>q.length>2))return d.fein=null;const s=d.h.s,k=s/32767,n0=d.h.v,I0=new Uint16Array(d.ib.buffer,d.ib.byteOffset,d.h.i),S0=new Int16Array(d.vb.slice().buffer),C0=new Int8Array(d.vb.slice().buffer);
 const P=[],N=[],T=[],U=[],B=[],R=[],arm=[];for(let i=0;i<n0;i++){if(!(i&127))yield;const p=i*14,q=i*28;P.push([S0[p]*k,S0[p+1]*k,S0[p+2]*k]);R.push(S0[p+3]);N.push([C0[q+8],C0[q+9],C0[q+10],C0[q+11]]);T.push([C0[q+12],C0[q+13],C0[q+14],C0[q+15]]);const u=new Uint16Array(S0.buffer,q+16,2);U.push([u[0],u[1]]);const w=new Map();let a=0;for(let j=0;j<4;j++){const b=d.vb[q+20+j],g=d.vb[q+24+j]/255;if(g)w.set(b,(w.get(b)||0)+g);if(b>6&&b<13)a+=g;}B.push(w);arm.push(a);}
 // Punkte an derselben Stelle (Nähte der Textur) gehören zusammen
 const ort=new Map(),W=[],naht=i=>{const p=P[i],y=Math.round(p[0]*2e4)+'|'+Math.round(p[1]*2e4)+'|'+Math.round(p[2]*2e4);let g=ort.get(y);if(g===undefined)ort.set(y,g=i);return g;};for(let i=0;i<n0;i++){if(!(i&255))yield;W.push(naht(i));}
 const richt=function*(L){const G=new Array(P.length);let z=0;for(const t of L){if(!(++z&255))yield;const a=P[t[0]],b=P[t[1]],c=P[t[2]],x=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],y=[c[0]-a[0],c[1]-a[1],c[2]-a[2]],f=[x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0]];for(const v of t){const g=G[W[v]]||(G[W[v]]=[0,0,0]);for(let j=0;j<3;j++)g[j]+=f[j];}}for(let i=0;i<G.length;i++){if(!(i&1023))yield;const g=G[i];if(!g)continue;const l=Math.hypot(...g)||1;for(let j=0;j<3;j++)g[j]/=l;}return G;};
 let L=[];for(let i=0;i<d.h.i;i+=3)L.push([I0[i],I0[i+1],I0[i+2],i/3]);const innen=(i)=>P[i][1]>-.30&&P[i][1]<.60&&arm[i]<.5;
 for(let g=0;g<3;g++){const V=yield*richt(L),mi=faecher(),n1=P.length,neu=[],teil=(a,b)=>{const p=P[a],q=P[b],l=Math.hypot(p[0]-q[0],p[1]-q[1],p[2]-q[2]);if(l<KANTE||!innen(a)||!innen(b))return-1;const y=a<b?a*65536+b:b*65536+a;const F=mi[y&63];let m=F.get(y);if(m!==undefined)return m;m=P.length;if(m>=65000)return-1;F.set(y,m);
   const c=[0,1,2].map(j=>(p[j]+q[j])/2),na=V[W[a]],nb=V[W[b]];if(na&&nb&&na[0]*nb[0]+na[1]*nb[1]+na[2]*nb[2]>.2){const h=(x,v)=>(c[0]-x[0])*v[0]+(c[1]-x[1])*v[1]+(c[2]-x[2])*v[2],ha=h(p,na),hb=h(q,nb),o=[0,1,2].map(j=>-.36*(ha*na[j]+hb*nb[j])),f=Math.min(1,.12*l/(Math.hypot(...o)||1));for(let j=0;j<3;j++)c[j]+=o[j]*f;}
   P.push(c);R.push(R[a]);const mix=(A,h)=>{const o=A[a].map((v,j)=>v+A[b][j]),e=127/(Math.hypot(o[0],o[1],o[2])||1);return[o[0]*e,o[1]*e,o[2]*e,h];};N.push(mix(N,N[a][3]));T.push(mix(T,T[a][3]));U.push([(U[a][0]+U[b][0])/2,(U[a][1]+U[b][1])/2]);const w=new Map();for(const x of [B[a],B[b]])for(const [i,v] of x)w.set(i,(w.get(i)||0)+v/2);B.push(w);arm.push((arm[a]+arm[b])/2);W.push(naht(m));return m;};
  let z0=0;for(const [a,b,c,t] of L){if(!(++z0&127))yield;const x=teil(a,b),y=teil(b,c),z=teil(c,a),e=(...v)=>neu.push([...v,t]);
   if(x<0&&y<0&&z<0)e(a,b,c);else if(x>=0&&y>=0&&z>=0){e(a,x,z);e(x,b,y);e(z,y,c);e(x,y,z);}
   else{const [p,q,r,u,v,w]=x>=0&&z<0||x>=0&&y<0&&z<0?[a,b,c,x,y,z]:y>=0&&x<0?[b,c,a,y,z,x]:[c,a,b,z,x,y];/* u geteilt, w nicht */if(v<0){e(p,u,r);e(u,q,r);}else{e(u,q,v);e(p,u,v);e(p,v,r);}}}
  L=neu;if(P.length===n1)break;}
 if(P.length===n0)return d.fein=null;
 // Glätten: Knicke der groben Falten an Brust und Po verschwinden, Säume bleiben
 const nb=new Array(P.length),kn=faecher();let z1=0;for(const t of L){if(!(++z1&127))yield;for(let j=0;j<3;j++){const a=W[t[j]],b=W[t[(j+1)%3]];if(a===b)continue;for(const [x,y] of [[a,b],[b,a]]){(nb[x]||(nb[x]=new Set())).add(y);}const y=Math.min(a,b)*65536+Math.max(a,b);const F=kn[y&63];F.set(y,(F.get(y)||0)+1);}}
 const rand=new Set();for(const F of kn){yield;for(const [y,c] of F)if(c===1){rand.add(y%65536);rand.add(Math.floor(y/65536));}}
 const wt=new Map();for(let i=0;i<nb.length;i++){if(!(i&255))yield;if(!nb[i]||rand.has(i)||arm[i]>.3)continue;const [x,y,z]=P[i],g=Math.min(1,1.5*Math.max(z>0?glocke(x,y,z,[.07,.43,.14],[.10,.13,.12]):0,z<.03?glocke(x,y,z,[.07,0,-.10],[.12,.13,.10]):0));if(g>.05)wt.set(i,g);}
 for(let g=0;g<14;g++){const f=g%2?-.40:.42,neu=[];let z=0;for(const [i,w] of wt){if(!(++z&127))yield;const m=[0,0,0],e=nb[i];for(const j of e)for(let c=0;c<3;c++)m[c]+=P[j][c]/e.size;neu.push([i,m.map((v,c)=>P[i][c]+(v-P[i][c])*f*w)]);}for(const [i,p] of neu)P[i]=p;}
 for(let i=0;i<P.length;i++)if(W[i]!==i&&wt.has(W[i]))P[i]=P[W[i]];
 // Richtungen bleiben die gemittelten alten: die Faltentextur ist genau darauf gerechnet
 const nv=P.length,vb=new Uint8Array(nv*28),S=new Int16Array(vb.buffer),C=new Int8Array(vb.buffer),Uu=new Uint16Array(vb.buffer);vb.set(d.vb.subarray(0,n0*28));
 for(let i=0;i<nv;i++){if(!(i&127))yield;const p=i*14,q=i*28;if(i<n0&&!wt.has(W[i]))continue;for(let j=0;j<3;j++)S[p+j]=Math.round(P[i][j]/k);S[p+3]=R[i];for(let j=0;j<4;j++){C[q+8+j]=Math.round(N[i][j]);C[q+12+j]=Math.round(T[i][j]);}if(i<n0)continue;Uu[p+8]=U[i][0];Uu[p+9]=U[i][1];const w=[...B[i]].sort((a,b)=>b[1]-a[1]).slice(0,4),su=w.reduce((a,b)=>a+b[1],0);let rest=255;for(let j=w.length-1;j>=0;j--){const g=j?Math.round(w[j][1]/su*255):rest;rest-=g;vb[q+20+j]=w[j][0];vb[q+24+j]=g;}}
 yield;const ab=new Uint32Array(d.h.i/3+1),ib=new Uint16Array(L.length*3);{let j=0;for(let i=0;i<L.length;i++){while(j<=L[i][3])ab[j++]=i;ib[i*3]=L[i][0];ib[i*3+1]=L[i][1];ib[i*3+2]=L[i][2];}while(j<ab.length)ab[j++]=L.length;}
 const um=([a,c])=>[ab[a/3]*3,(ab[(a+c)/3]-ab[a/3])*3],r={};for(const q in d.h.r)r[q]=um(d.h.r[q]);const sp=M.spar&&M.spar(n);
 return d.fein={h:Object.assign({},d.h,{v:nv,i:ib.length,r}),vb,ib:new Uint8Array(ib.buffer),um,sp:sp?new Map([...sp.values()].map(z=>{const u=um(z);return[u[0],[...u,...z.slice(2)]];})):undefined};}
// Eigene Fassung eines Netzes: gleiche Dreiecke und Texturen, andere Punkte
// Tiermenschen haben oben Tierohren, die Menschenohren werden an den Kopf gelegt (unter dem Haar)
// Menschenohren weg (Tiermenschen): Alles, was über die Schläfe hinaussteht, auf die Kopfseite legen. SCHLAEFE = halbe Kopfbreite in mm je Höhe (Zeilen) und Tiefe (Spalten)
const OY=[.745,.775,.79,.805,.82,.835,.88],OZ=[-.03,-.005,.015,.035,.055,.075,.09],SCHLAEFE={m:[[25,36,50,57,56,55,55],[30,40,57,60,62,63,62],[33,48,58,64,67,66,64],[36,55,63,69,69,68,66],[39,56,69,72,71,68,66],[41,57,70,72,71,67,65],[43,58,64,69,67,63,61]],f:[[20,28,37,47,53,52,52],[25,35,47,60,63,68,65],[28,42,56,63,70,72,69],[32,58,67,72,73,73,70],[34,60,69,74,75,74,70],[34,65,71,75,76,73,70],[36,58,66,71,70,69,67]]};
const kopfB=(g,y,z)=>{const T=SCHLAEFE[g],f=(A,v)=>{let i=0;while(i<A.length-2&&v>A[i+1])i++;return[i,Math.max(0,Math.min(1,(v-A[i])/(A[i+1]-A[i])))];},[a,u]=f(OY,y),[b,w]=f(OZ,z);return((T[a][b]*(1-w)+T[a][b+1]*w)*(1-u)+(T[a+1][b]*(1-w)+T[a+1][b+1]*w)*u)/1000;};
function ohrweg(vb,s,e,g){const S=new Int16Array(vb.buffer),C=new Int8Array(vb.buffer),k=s/32767,W=[null,null],d=[9,9],F=[];
 for(let i=0;i<e;i++){const p=i*14,q=i*28,x=S[p]*k,y=S[p+1]*k,z=S[p+2]*k;if(y<.755||y>.85||z>.088||z<0)continue;const sg=x<0?-1:1,l=kopfB(g,y,z)+.0005;
  const w=sg>0?1:0,a=Math.abs(y-.800)+Math.abs(z-.084)+Math.abs(x*sg-.066);if(a<d[w]){d[w]=a;W[w]=[S[p+8],S[p+9]];}
  if(x*sg<=l+(y>.766&&y<.834&&z>.006&&z<.079?-.016:.0015))continue; /* auch die Vertiefungen der Muschel glätten */S[p]=(l+(x*sg-l)*.02)*sg/k;const ny=(kopfB(g,y-.01,z)-kopfB(g,y+.01,z))*50,nz=(kopfB(g,y,z-.012)-kopfB(g,y,z+.012))*41,m=127/Math.hypot(1,ny,nz);C[q+8]=sg*m;C[q+9]=ny*m;C[q+10]=nz*m;F.push(p,w);}
 for(let i=0;i<F.length;i+=2){const u=W[F[i+1]];if(u){S[F[i]+8]=u[0];S[F[i]+9]=u[1];}} /* Hautbild der Wange statt der aufgemalten Ohrmuschel */}
function koerper(n,b,br,gf,g,kf,ow){const d=(b!=null||kf)&&feiner(n)||D[n],vb=d.vb.slice(),h=d.h;if(b!=null)form(vb,h.s,0,h.v,mischung(FIG[n]||(/_f$/.test(n)?'f':'m'),b));
 if(br!==1&&h.r.braue){const S=new Int16Array(vb.buffer),ix=new Uint16Array(d.ib.buffer,d.ib.byteOffset,h.i),[a,c]=h.r.braue;let lo=65535,hi=0;for(let i=a;i<a+c;i++){lo=Math.min(lo,ix[i]);hi=Math.max(hi,ix[i]);}
  for(let i=lo;i+1<=hi;i+=2)for(let j=0;j<3;j++){const p=i*14+j,m=(S[p]+S[p+14])/2;S[p]=m+(S[p]-m)*br;S[p+14]=m+(S[p+14]-m)*br;}}
 if(kf)rumpf(vb,h.s,h.v,kf);if(gf)gesicht(vb,h.s,h.v,gf,g);if(ow)ohrweg(vb,h.s,h.v,g==='f'?'f':'m');
 const o={h,vb,ib:d.ib,von:n};if(d.um){o.um=d.um;if(d.sp)o.sp=d.sp;}return o;}
// Haare, die über die Brust fallen, als kleines eigenes Netz
function haar(n,teile,b,g,gf,kf){const d=D[n],R=d.h.r,grob=[],ix=new Uint16Array(d.ib.buffer,d.ib.byteOffset,d.ib.byteLength/2),r={};let nv=0,ni=0;const L=teile.map(k=>{const [a,c,f]=R[k];let m=0;for(let i=a;i<a+c;i++)if(ix[i]>m)m=ix[i];const q=[k,a,c,f||0,m+1,ni,nv];ni+=c;nv+=m+1;return q;});
 for(const q of L)for(const s of ['#1','#2']){const z=R[q[0]+s];if(z){grob.push([q[0]+s,z[0],z[1],ni,q[6]]);ni+=z[1];}}// sparsame Fassungen auf denselben Punkten
 const vb=new Uint8Array(nv*28),ib=new Uint16Array(ni);for(const [k,a,c,i0,v0] of grob){ib.set(ix.subarray(a,a+c),i0);r[k]=[i0,c,v0];}for(const [k,a,c,f,m,i0,v0] of L){vb.set(d.vb.subarray(f*28,(f+m)*28),v0*28);ib.set(ix.subarray(a,a+c),i0);r[k]=[i0,c,v0];}
 if(!((b!=null?form(vb,d.h.s,0,nv,mischung(g,b)):0)+(kf?rumpf(vb,d.h.s,nv,kf):0)+(gf?gesicht(vb,d.h.s,nv,gf,g):0)))return{leer:1,h:d.h,vb:new Uint8Array(0),ib:new Uint8Array(0)};
 return{h:{s:d.h.s,v:nv,i:ni,r},vb,ib:new Uint8Array(ib.buffer),von:d.von};}
// Ohrringe: kleiner Reif je Seite, am Kopfknochen
const OHR={m:[.0745,.773,.050],f:[.0805,.771,.054]},GOLD=[1.02,1.05,1.0],SILBER=[1.0,1.24,2.0];
function ring(g){const [x0,y0,z0]=OHR[g],N=18,K=7,R=.0105,r0=.0017,nv=2*(N+1)*(K+1),vb=new Uint8Array(nv*28),S=new Int16Array(vb.buffer),C=new Int8Array(vb.buffer),U=new Uint16Array(vb.buffer),ib=[],von=g==='f'?'frau':'mensch',mt=D[von],mi=new Uint16Array(mt.ib.buffer,mt.ib.byteOffset,mt.h.i),mu=new Uint16Array(mt.vb.slice().buffer),t0=mt.h.r.schnalle[0],uv=[0,1].map(k=>(mu[mi[t0]*14+8+k]+mu[mi[t0+1]*14+8+k]+mu[mi[t0+2]*14+8+k])/3);let i=0;
 for(const sg of [1,-1])for(let a=0;a<=N;a++)for(let b=0;b<=K;b++){const A=a/N*6.2832,B=b/K*6.2832,ca=Math.cos(A),sa=Math.sin(A),cb=Math.cos(B),sb=Math.sin(B),n=[sb,cb*sa,cb*ca],p=i*14,q=i*28;const P=[sg*(x0+.002)+r0*sb,y0-R*.85+(R+r0*cb)*sa,z0+(R+r0*cb)*ca];
   for(let j=0;j<3;j++){S[p+j]=P[j]/2*32767;C[q+8+j]=n[j]*127;}S[p+3]=3;C[q+12]=0;C[q+13]=ca*127;C[q+14]=-sa*127;C[q+15]=127;U[p+8]=uv[0];U[p+9]=uv[1];vb[q+20]=4;vb[q+24]=255;if(a<N&&b<K){const m=i+K+1;ib.push(i,m,i+1,i+1,m,m+1);}i++;}
 return{h:{s:2,v:nv,i:ib.length,r:{ring:[0,ib.length]}},vb,ib:new Uint8Array(new Uint16Array(ib).buffer),von};}
// ---------- Körperregler ----------
// o.km: Werte von -1 bis 1 je Körperteil. Jeder Knochen wird in Ruhelage um sein Gelenk gedehnt (längs und quer), die Kinder rücken nach.
// Kleidung, Rüstung und Haare hängen an denselben Knochen und machen alles mit. Arme sind schräg, darum zählt dort die Knochenrichtung
const ELTERN=[-1,0,1,2,3,2,2,5,6,7,8,9,10,0,0,13,14,15,16],SK=['pelvis','spine','chest','neck','head'],GL=['clav','uarm','larm','hand','thigh','calf','foot'];
const gelenk=(J,i)=>i<5?J[SK[i]]:J[GL[(i-5)>>1]][i%2?'l':'r'];
const SCHOSS=.92;
function masse(k){const v=n=>k[n]||0,w=v('gewicht'),m=v('muskel'),ru=1+v('rumpf')*.14,al=1+v('arml')*.16,bl=1+v('beinl')*.16;
 const z={becken:[1+v('huefte')*.20+w*.22,1,1+v('huefte')*.14+w*.30],bauch:[1+v('taille')*.16+v('bauch')*.08+w*.34-m*.02,ru,1+v('bauch')*.50+v('taille')*.06+w*.50],brust:[1+v('brustk')*.18+m*.09+w*.16,ru,1+v('brustk')*.22+m*.11+w*.20],
  hals:[1+v('hals')*.32+m*.20+w*.22,1+v('halsl')*.50],kopf:1+v('kopf')*.20,glied:[[1+m*.12+w*.05,1+v('schulter')*.32+m*.10+Math.max(0,w)*.20],[1+v('ober')*.32+m*.24+w*.24,al],[1+v('unter')*.30+m*.15+w*.15,al],[1+v('hand')*.26,1+v('hand')*.26],[1+v('schenkel')*.28+m*.14+w*.26,bl],[1+v('wade')*.30+m*.12+w*.12,bl],[1+v('fuss')*.22,1+v('fuss')*.22]]};
 // Nach unten sanft begrenzen (mehrere Regler auf Minimum dürfen den Körper nicht einklappen lassen)
 const eng=x=>x<1?1-(1-x)/(1+(1-x)*1.2):x;for(const n of ['becken','bauch','brust','hals'])z[n]=z[n].map(eng);z.glied=z.glied.map(q=>q.map(eng));
 // Der Schoß hängt am Becken: es bleibt weit genug für die Oberschenkel, sonst sticht die Hose beim Gehen durch. Bauch und Becken treffen sich am Gürtel
 const t=z.glied[4][0]*SCHOSS;for(const j of [0,2]){z.becken[j]=Math.max(z.becken[j],t);z.bauch[j]=Math.max(z.bauch[j],z.becken[j]*.78);}
 return z;}
function dehnung(z,J,i){if(i<3){const a=[z.becken,z.bauch,z.brust][i];return[a[0],0,0,0,a[1],0,0,0,a[2]];}if(i===3)return[z.hals[0],0,0,0,z.hals[1],0,0,0,z.hals[0]];if(i===4)return[z.kopf,0,0,0,z.kopf,0,0,0,z.kopf];
 const g=(i-5)>>1,[a,b]=z.glied[g];if(g===3||g===6)return[a,0,0,0,a,0,0,0,a];const p=gelenk(J,i),q=gelenk(J,i+2),d=[q[0]-p[0],q[1]-p[1],q[2]-p[2]],l=Math.hypot(...d)||1,o=[];for(let r=0;r<3;r++)for(let c=0;c<3;c++)o.push((r===c?a:0)+(b-a)*d[r]*d[c]/(l*l));return o;}
const punkt=(B,i,p,r)=>{const k=i*12+r*4;return B[k]*p[0]+B[k+1]*p[1]+B[k+2]*p[2]+B[k+3];};
let zK=null,zN='',zS=null;   // die zuletzt berechneten Dehnungen (der Held ist fast immer dieselbe Figur)
function dehne(B,o,J,n,boden,ws){const key=n+JSON.stringify(o.km);if(zN!==key){zN=key;zK=masse(o.km);zS=ELTERN.map((_,i)=>dehnung(zK,J,i));}
 const alt=B.slice(),hand=ws?ws.lh?12:11:0,palm=ws&&J.palm[ws.lh?'r':'l'];
 for(let i=0;i<19;i++){const S=zS[i],p=gelenk(J,i),e=ELTERN[i],c=[0,1,2].map(r=>p[r]-S[r*3]*p[0]-S[r*3+1]*p[1]-S[r*3+2]*p[2]);
  for(let r=0;r<3;r++){const k=i*12+r*4,a=alt[k],b=alt[k+1],d=alt[k+2];for(let j=0;j<3;j++)B[k+j]=a*S[j]+b*S[3+j]+d*S[6+j];B[k+3]=alt[k+3]+a*c[0]+b*c[1]+d*c[2]+(e<0?0:punkt(B,e,p,r)-punkt(alt,e,p,r));}}
 // Füße bleiben auf dem Boden, im Sitzen und Reiten bleibt das Becken, wo es ist
 let y=0;if(!o.sitLegs&&!o.ride&&!o.climb){let a=9,b=9;for(const [i,s] of [[17,'l'],[18,'r']]){const f=J.foot[s];a=Math.min(a,punkt(alt,i,f,1));b=Math.min(b,punkt(B,i,f,1)-(f[1]-boden)*(zK.glied[6][0]-1));}y=a-b;for(let i=0;i<19;i++)B[i*12+7]+=y;}
 if(ws)for(let r=0;r<3;r++)ws.m[12+r]+=punkt(B,hand,palm,r)-punkt(alt,hand,palm,r);}
// Um wie viel der Kopf durch die Regler höher sitzt (für die Kamera im Editor)
M.hoeher=(km,fem)=>{const d=D[fem?'frau':'mensch'];if(!km||!d)return 0;const J=d.h.j,z=masse(km);return(J.thigh.l[1]-J.foot.l[1])*(z.glied[4][1]-1)+(J.foot.l[1]-d.h.boden)*(z.glied[6][0]-1)+(J.neck[1]-J.spine[1])*(z.bauch[1]-1)+(J.head[1]-J.neck[1])*(z.hals[1]-1);};
// Ansicht in Unterwäsche (o.unter, gesetzt vom Editor und von ausgezogen in r2d.js, 2 = Hose bleibt an): Kopf und Hände bleiben, statt der Kleidung kommt der Körper aus haut_m oder haut_f (werkzeuge/blender/unterwaesche.py)
const STOFFU={m:[.15,.19,.27],f:[.17,.15,.19]};// dunkle Wäsche, hebt sich von jeder Haut ab
function ausziehen(e,g,Q,o){const r=D[e.n].h.r,h=D['haut_'+g].h.r,n='haut_'+g,oben=g==='f'||o.brust>0,rg=[];for(const [a,c] of e.rg)for(const k of ['head','hands','eyes','braue','bart','haar']){const q=r[k];if(q&&q[0]>=a&&q[0]+q[1]<=a+c)rg.push(q.slice());}
 const T=e.T.slice();T.set(STOFFU[g],3);const ob=oben?'top':'brusthaut',zu=(n,T,L)=>{const q=D[n].h.r;Q.push({n,M:e.M,B:e.B,T,fl:e.fl,rg:L.map(k=>q[k].slice()),hr:null,T2:null});};
 if(o.unter!==2||o.skirtC)zu(n,T,['haut','hose',ob]);
 else{for(const k of ['guertel','schnalle'])if(r[k])rg.push(r[k].slice());const H=e.T.slice(),c=api.C(o.hoseC||'#4a3a2a').map(v=>.04+v*.62);H.set(c.map((v,i)=>v*[1.15,1.4,1.68][i]),0);H.set(c,3);const z=hosenhaut(n,g);zu(z,T,['haut',ob]);zu(z,H,['bein','hose']);}
 e.rg=rg;}
// Hose ohne Oberteil: die Hosen der Rüstungen beginnen erst am Oberschenkel, weil sonst das Hemd darüber liegt. Dafür gilt die Haut vom Bund bis zum Knöchel als eigener Bereich 'bein' und bekommt mit der Unterhose zusammen die Farbe der Hose
function hosenhaut(n,g){const z='haut_h_'+g;if(D[z])return z;const d=D[n],s=d.h.s/32767,P=new Int16Array(d.vb.slice().buffer),I=new Uint16Array(d.ib.slice().buffer),[a,c]=d.h.r.haut,A=[],B=[];
 const bein=v=>{const q=v*28;let m=0;for(let j=1;j<4;j++)if(d.vb[q+24+j]>d.vb[q+24+m])m=j;const b=d.vb[q+20+m],y=P[v*14+1]*s;return b>12&&b<17&&y>-.70||b<2&&y<.185;};
 for(let i=a;i<a+c;i+=3){const t=[I[i],I[i+1],I[i+2]];(t.every(bein)?B:A).push(...t);}I.set(A,a);I.set(B,a+A.length);
 D[z]={h:Object.assign({},d.h,{r:Object.assign({},d.h.r,{haut:[a,A.length],bein:[a+A.length,B.length]})}),vb:d.vb,ib:new Uint8Array(I.buffer),von:n};return z;}
// ---------- Tiermensch ----------
// Eigene Werte des Helden für Ohren, Schweif, Schnurrhaare, Nase, Eckzahn und Pupillen (o.tm aus lookDraw in r2d.js). Die Modelle stehen in rs_tier_m|f, hier werden sie nur umgeformt.
// Bereich 0 = zweite Fellfarbe, der Übergang zu Bereich 1 (Fell) läuft dadurch weich
const OHRW=[.051,.916,.057],BUSCH=[[0,.100,-.110],[.004,.020,-.215],[.012,-.110,-.300],[.020,-.260,-.330],[.026,-.390,-.300],[.030,-.480,-.265]],SCHWANZ={schwfuchs:BUSCH,schwwolf:BUSCH,
 schwkatze:[[0,.100,-.110],[.004,.000,-.190],[.016,-.130,-.265],[.040,-.250,-.330],[.075,-.290,-.430],[.110,-.215,-.505],[.125,-.110,-.500]],schwhund:[[0,.100,-.110],[0,.090,-.215],[.006,.130,-.320],[.012,.215,-.385],[.016,.310,-.380]]},LINIE={};
// Mittellinie des Schweifs in 49 Punkten, [x, y, z, Anteil der Länge]
function linie(k){if(LINIE[k])return LINIE[k];const P=SCHWANZ[k],n=P.length-1,L=[];let w=0;for(let a=0;a<=48;a++){const f=Math.min(n-.001,a/48*n),i=f|0,t=f-i,A=P[Math.max(0,i-1)],B=P[i],C=P[i+1],E=P[Math.min(n,i+2)],q=[0,1,2].map(j=>.5*(2*B[j]+(C[j]-A[j])*t+(2*A[j]-5*B[j]+4*C[j]-E[j])*t*t+(3*B[j]-A[j]-3*C[j]+E[j])*t*t*t));if(a)w+=Math.hypot(q[0]-L[a-1][0],q[1]-L[a-1][1],q[2]-L[a-1][2]);q.push(w);L.push(q);}for(const q of L)q[3]/=w;return LINIE[k]=L;}
const punkte=(d,k)=>{const m=d.pk||(d.pk={});if(m[k])return m[k];const [a,c]=d.h.r[k],I=new Uint16Array(d.ib.buffer,d.ib.byteOffset,d.h.i);let lo=65535,hi=0;for(let i=a;i<a+c;i++){if(I[i]<lo)lo=I[i];if(I[i]>hi)hi=I[i];}return m[k]=[lo,hi+1];};
// Nur die Punkte dieses Teils werden kopiert und verschoben, als kleines eigenes Netz
function tierteil(n,k,t,gf,g){const d=D[n],[a,e]=punkte(d,k),[i0,c]=d.h.r[k],s=d.h.s/32767,vb=d.vb.slice(a*28,e*28),S=new Int16Array(vb.buffer),nv=e-a,I=new Uint16Array(d.ib.buffer,d.ib.byteOffset,d.h.i),ib=new Uint16Array(c);for(let i=0;i<c;i++)ib[i]=I[i0+i]-a;
 const ohr=k.startsWith('ohr'),sch=SCHWANZ[k]&&linie(k),haar=k==='schnurr',w=-t.on*.5,cw=Math.cos(w),sw=Math.sin(w),gr=1+t.og*.38,br=1+t.ob*.34,L=1+t.sl*(t.sl<0?.42:.30),B=1+t.sb*.50,r=[0,0,0],zl=haar&&gf?Object.keys(gf).filter(q=>GESICHT[q]).map(q=>[GESICHT[q],gf[q],g==='f'?HF(q):0]):null;
 let top=0,xm=0,ym=9;if(ohr)for(let i=0;i<nv;i++){const y=S[i*14+1]*s;top=Math.max(top,y);ym=Math.min(ym,y);xm=Math.max(xm,Math.abs(S[i*14]*s)-OHRW[0]);}
 for(let i=0;i<nv;i++){const p=i*14,x0=S[p]*s,sg=x0<0?-1:1;let x=x0*sg,y=S[p+1]*s,z=S[p+2]*s;
  if(ohr){const u=x-OHRW[0],v=y-OHRW[1],h=v/(top-OHRW[1]);if(t.ot&&(k==='ohrhund'?u>xm*.45&&y<ym+(top-ym)*.38:h>.62))S[p+3]=0;const a=u*br*gr-Math.max(0,v)*.32*gr*(br-1),b=v*gr;x=OHRW[0]+a*cw-b*sw;y=OHRW[1]+a*sw+b*cw;z=OHRW[2]+(z-OHRW[2])*gr*(1+(br-1)*.5);}
  else if(sch){let m=0,md=1e9;for(let j=0;j<49;j++){const q=sch[j],f=(x0-q[0])**2+(y-q[1])**2+(z-q[2])**2;if(f<md){md=f;m=j;}}const q=sch[m],o=sch[0],f=Math.min(1,m/5),b=1+(B-1)*f,v=[x0,y,z].map((h,j)=>o[j]+(q[j]-o[j])*L+(h-q[j])*b);
   if(t.mu==='spitze')S[p+3]=q[3]>.74?0:1;else if(t.mu==='ringel')S[p+3]=q[3]>.90||q[3]>.22&&(q[3]*7.2)%1<.42?0:1;else if(t.mu==='aus')S[p+3]=1;S[p]=v[0]/s;S[p+1]=v[1]/s;S[p+2]=v[2]/s;continue;}
  else if(haar){const wx=.030,f=Math.max(0,x-wx);if(zl){zug(zl,Math.min(x,.034),y,Math.max(z,.13),r);}x=Math.min(x,wx)+f*(1+t.sn*.55)+r[0];y+=r[1];z+=r[2];}
  S[p]=x*sg/s;S[p+1]=y/s;S[p+2]=z/s;}
 // Die Nase des Helden ist etwas kleiner als die der Bewohner und lässt sich einstellen, die Spitze bleibt dabei an ihrer Stelle
 if(/^nase/.test(k)&&t.ng!=null){const q=(k==='nasefuchs'?.86:.97)*(1+t.ng*(t.ng<0?.18:.26));let yl=1e6,yh=-1e6,zl=-1e6;for(let i=0;i<nv;i++){const y=S[i*14+1],z=S[i*14+2];yl=Math.min(yl,y);yh=Math.max(yh,y);zl=Math.max(zl,z);}const cy=(yl+yh)/2;for(let i=0;i<nv;i++){const p=i*14;S[p]*=q;S[p+1]=cy+(S[p+1]-cy)*q;S[p+2]=zl+(S[p+2]-zl)*q;}}
 if(!haar&&!ohr&&!sch&&gf)gesicht(vb,d.h.s,nv,gf,g);
 return{h:{s:d.h.s,v:nv,i:c,r:{[k]:[0,c]}},vb,ib:new Uint8Array(ib.buffer),von:d.von||n};}
const TM0={og:0,ob:0,on:0,sl:0,sb:0,sn:0};
function tierisch(o,Q,i0,gf,gk,g){const t=o.tm||TM0;for(let i=i0;i<Q.length;i++){const x=Q[i];if(!/^rs_tier_/.test(x.n))continue;const R=D[x.n].h.r,k=Object.keys(R).find(k=>R[k][0]===x.rg[0][0]);if(!k||k==='fluegel')continue;const ohr=k.startsWith('ohr'),sch=!!SCHWANZ[k],ges=!ohr&&!sch;
  const key=ohr?[t.og,t.ob,t.on,t.ot?1:0]:sch?[t.sl,t.sb,t.mu||'']:k==='schnurr'?[t.sn]:/^nase/.test(k)&&t.ng!=null?['n',t.ng]:[];if(!(key.some(q=>q)||ges&&gf))continue;const nn=merke(x.n+'|'+k+'|'+key.join()+(ges?gk:''),()=>tierteil(x.n,k,t,ges?gf:null,g));
  if(t.f2&&(ohr||sch)){const f=api.C(t.f2);x.T=x.T.slice();x.T.set(f.map(v=>.04+v*.98),0);}x.n=nn;x.rg=[D[nn].h.r[k].slice()];}}
// Kleine Eckzähne, die über die Unterlippe schauen
function zaehne(g,zwei){const von=g==='f'?'frau':'mensch',mt=D[von],N=8,K=4,sd=zwei?[1,-1]:[1],nv=sd.length*(N+1)*(K+1),vb=new Uint8Array(nv*28),S=new Int16Array(vb.buffer),C=new Int8Array(vb.buffer),U=new Uint16Array(vb.buffer),ib=[],mi=new Uint16Array(mt.ib.buffer,mt.ib.byteOffset,mt.h.i),mu=new Uint16Array(mt.vb.slice().buffer),t0=mt.h.r.schnalle[0],uv=[0,1].map(k=>(mu[mi[t0]*14+8+k]+mu[mi[t0+1]*14+8+k]+mu[mi[t0+2]*14+8+k])/3);let i=0;const [X,Y,Z]=ZAHN[g];
 for(const sg of sd)for(let b=0;b<=K;b++)for(let a=0;a<=N;a++){const A=a/N*6.2832,v=b/K,r=.0021*(1-v**1.6)+.00015,ca=Math.cos(A),sa=Math.sin(A),p=i*14,q=i*28,P=[sg*X+r*ca,Y-v*.0078,Z+r*sa*.8+v*.0008],n=[ca,-.25,sa];for(let j=0;j<3;j++){S[p+j]=P[j]/2*32767;C[q+8+j]=n[j]*122;}S[p+3]=3;C[q+13]=127;C[q+15]=127;U[p+8]=uv[0];U[p+9]=uv[1];vb[q+20]=4;vb[q+24]=255;if(a<N&&b<K){const m=i+N+1;ib.push(i,i+1,m,i+1,m+1,m);}i++;}
 return{h:{s:2,v:nv,i:ib.length,r:{zahn:[0,ib.length]}},vb,ib:new Uint8Array(new Uint16Array(ib).buffer),von};}
const ZAHN={m:[.0115,.7545,.1600],f:[.0105,.7550,.1622]};
// Unter Helm und Kapuze bleiben Ohren und Stirn in der Grundform, sonst stechen sie durch
const HELMZU=['ohrab','ohrs','stirn','schlaefe','gbreit'];
function unterHelm(o,gf){if(!gf||!(o.helm||o.hood||o.rs&&o.rs.helm&&o.rs.helm[0]!=='krone')||!HELMZU.some(k=>gf[k]))return gf;const r={};let n=0;for(const k in gf)if(!HELMZU.includes(k)){r[k]=gf[k];n++;}return n?r:null;}
// Bewohner: jeder bekommt aus seinem Namen eigene Gesichtszüge (Nase, Nasenrücken, Kiefer, Kinn, Wangen, Mund, Brauen), verschoben wird erst beim Zeichnen (gz in r3m.js).
// Wer graue oder weiße Haare hat, bekommt Falten
const ZUG3=new WeakMap();
function zuege3(n,o){let z=ZUG3.get(n);if(z)return z;let h=2166136261;for(const c of String(n.id||n.name||'x'))h=Math.imul(h^c.charCodeAt(0),16777619);const w=new Float32Array(8);
 for(let i=0;i<8;i++){h=Math.imul(h^h>>>15,2246822519);h=Math.imul(h^h>>>13,3266489917);h^=h>>>16;const t=(h>>>0)/4294967296*2-1;w[i]=Math.sign(t)*Math.pow(Math.abs(t),.7)*.95;}
 const d=(o.fat||0)*.9-(o.thin?.7:0);w[4]=Math.max(-1,Math.min(1.3,w[4]*.7+d));w[2]=Math.max(-1,Math.min(1.2,w[2]*(o.fem||o.dress?.6:1)+d*.4));w[7]=2+w[7]; /* über 0,5 heißt: an, ab 2 gezählt die Gesichtsbreite */
 let alt=0;const hf=o.hair&&o.hair[0]==='#'&&!o.ears?api.C(o.hair):null;if(hf&&!n.child){const a=Math.max(...hf),b=Math.min(...hf);if(a-b<.10&&a>.48)alt=.45+((h>>>8)%100)/100*.4;}ZUG3.set(n,z={w,alt});return z;}
M.char=function(o,W,s,px){const wer=o.ent||o.wer||o.zugVon,z3=wer&&wer.look&&!o.gf?zuege3(wer,o):null;if(z3&&z3.alt&&!o.falten)o.falten=z3.alt;const r=char1(o,W,s,px,z3);return r;};
function char1(o,W,s,px,z3){const Q=M.queue(),i0=Q.length,ws=char0(o,W,s,px),g=FIG[Q[i0]&&Q[i0].n];if(!g)return M.fassen?M.fassen(o,Q,i0,ws):ws;const e=Q[i0];
 if(o.unter&&M.want('haut_'+g))ausziehen(e,g,Q,o);
 if(o.km){const h=D[e.n].h;dehne(e.B,o,h.j,e.n,h.boden,ws);}
 const b=feld&&o.brust!=null?Math.round(Math.max(0,Math.min(1,o.brust))*40)/40:null,br=o.brows==='thin'?.55:o.brows==='thick'?1.65:1,form1=b!=null&&!(g==='m'&&b===0),gf=unterHelm(o,o.gf||null),gk=gf?'|'+JSON.stringify(gf):'',kf=rumpfwerte(o.km&&o.km.nacken&&o.rs&&o.rs.chest?Object.assign({},o.km,{nacken:0}):o.km,b>0),kk=kf?'|k'+JSON.stringify(kf):'',kh=o.rs&&o.rs.chest&&o.rs.chest[0]==='heiler'?Object.assign({kragen:g==='f'?2:1},kf):kf,khk=kh?'|k'+JSON.stringify(kh):'';
 for(let i=i0;i<Q.length;i++){const x=Q[i],n=x.n;if(x===e){if(form1||br!==1||gf||kh||o.ohrweg)x.n=merke(n+'|'+(form1?b:'')+'|'+br+gk+khk+(o.ohrweg?'|ow':''),()=>koerper(n,form1?b:null,br,gf,g,kh,o.ohrweg));if(D[x.n].um)x.rg=x.rg.map(D[x.n].um);}else{const w=form1&&(WEICH.test(n)||n.startsWith('haut_')),k=kf&&/^(rs_|umhang|haut_)/.test(n);if(w||k)x.n=merke(n+'|'+(w?b:'')+kk,()=>koerper(n,w?b:null,1,null,g,kf));if(D[x.n].um)x.rg=x.rg.map(D[x.n].um);}
  if((form1||gf||kf)&&x.hr){const [hn,hp]=x.hr,key=merke(hn+'|'+hp.join()+'|'+(form1?b:'')+gk+kk,()=>haar(hn,hp,form1?b:null,g,gf,kf));if(key&&!D[key].leer&&hp.every(k=>D[key].h.r[k]))x.hr=[key,hp];}}
 const mk=o.marks||(o.mark?[o.mark]:[]),hat=k=>mk.indexOf(k)>=0?1:0,lp=o.lipC?api.C(o.lipC):null;
 if(e.rg.length&&bild){const hc=api.C(o.skin||'#f1c27d'),hk=Math.min(1,.58+.5*(hc[0]+hc[1]+hc[2])/3);const rb=D[e.n].h.r.braue;e.rg=e.rg.filter(a=>a[0]!==rb[0]||a[1]!==rb[1]);const bc=api.C(o.browC||(o.hair&&o.hair[0]==='#'?o.hair:'#3a2a1a'));e.ge={br:[bc[0]*.54,bc[1]*.54,bc[2]*.54,o.brows==='thin'?.70:o.brows==='thick'?.30:.50],ls:o.lidC?api.C(o.lidC).concat(.55):[0,0,0,0],y:g==='f'?1:0,li:lp?[lp[0]*hk,lp[1]*hk,lp[2]*hk,.8]:[0,0,0,0],mk:[hat('freckles'),hat('mole'),hat('scar'),hat('paint')],pc:o.paintC?api.C(o.paintC):[.12,.18,.55],ha:AKHT&&(o.falten||o.tat)?{f:o.falten||0,t:o.tat||[],c:api.C(o.tatC||'#1d2a33')}:null};}
 if(o.ears||o.tail||o.schnurr||o.tnase)tierisch(o,Q,i0,gf,gk,g);
 if(o.tm&&e.ge){e.ge.sl=o.tm.pup?1:0;const z=o.tm.zahn;if(z&&!(o.rs&&o.rs.helm&&/^(ritter|rabenjaeger|pestarzt|grabwacht|dornritter)$/.test(o.rs.helm[0]))){const n='zahn'+z+'_'+g;if(!D[n])D[n]=zaehne(g,z==='zwei');const T=new Float32Array(30).fill(1);T.set([1.5,1.48,1.72],9);Q.push({n:gf?merke(n+gk,()=>{const d=D[n],vb=d.vb.slice();gesicht(vb,d.h.s,d.h.v,gf,g);return{h:d.h,vb,ib:d.ib,von:d.von};}):n,M:e.M,B:e.B,T,fl:e.fl,rg:[D[n].h.r.zahn],hr:null,T2:null});}}
 if(o.ear&&o.ear!=='none'&&!o.ears&&!(o.rs&&o.rs.helm||o.helm||o.hood)){const n='ohrring_'+g;if(!D[n])D[n]=ring(g);const T=new Float32Array(30).fill(1);T.set(o.ear==='gold'?GOLD:SILBER,9);Q.push({n:gf&&gf.ohr?merke(n+gk,()=>{const d=D[n],vb=d.vb.slice();gesicht(vb,d.h.s,d.h.v,gf,g);return{h:d.h,vb,ib:d.ib,von:d.von};}):n,M:e.M,B:e.B,T,fl:e.fl,rg:[D[n].h.r.ring],hr:null,T2:null});}
 if(z3&&px>70)for(let i=i0;i<Q.length;i++)if(Q[i].B===e.B)Q[i].gv=z3.w;
 return M.fassen?M.fassen(o,Q,i0,ws):ws;}
// Die zwei feinen Bilder in Ruhe auf die Grafikkarte bringen, bis dahin gilt die gröbere Haut. Auf „Mittel“ reicht die halbe Größe
function feinHoch(gl){const halb=b=>{const c=document.createElement('canvas');c.width=b.width>>1;c.height=b.height>>1;c.getContext('2d').drawImage(b,0,0,c.width,c.height);return c;},L=G0.settings.quality!=='high'?fein.map(halb):fein,t=[],mein=feinL={};
 const fertig=ok=>{if(feinL!==mein)return;if(ok&&t.length===2)feinT=t;feinL=null;};if(!G0.R3D.hochladen){L.forEach(b=>t.push(M.textur(b)));fertig(true);return;}G0.R3D.hochladen(L,b=>t.push(M.textur(b))).then(fertig,()=>{});}
// Von M.flush gerufen: Masken und Farben für diese Figur setzen
M.gesicht=(gl,l,e)=>{const g=e.ge;if(!l.uGa)return;if(!g||!bild){gl.uniform4f(l.uGa,0,0,0,0);if(l.uHa)gl.uniform4f(l.uHa,0,0,0,0);return;}
 if(!tex||texGl!==gl){texGl=gl;tex=gl.createTexture();gl.activeTexture(gl.TEXTURE13);gl.bindTexture(gl.TEXTURE_2D,tex);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,bild);for(const [k,w] of [[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,k,w);gl.activeTexture(gl.TEXTURE0);}
 if(fein&&!feinT&&!feinL)feinHoch(gl);if(feinT){gl.activeTexture(gl.TEXTURE15);gl.bindTexture(gl.TEXTURE_2D,feinT[0]);gl.activeTexture(gl.TEXTURE3);gl.bindTexture(gl.TEXTURE_2D,feinT[1]);gl.activeTexture(gl.TEXTURE0);}
 gl.uniform4f(l.uGa,1,g.y,g.sl||0,feinT?1:0);gl.uniform4fv(l.uGl,g.li);gl.uniform4fv(l.uGm,g.mk);gl.uniform3fv(l.uGp,g.pc);gl.uniform4fv(l.uGb,g.br);gl.uniform4fv(l.uGs,g.ls);hautschicht(gl,l,g.ha);};
// Falten und Tattoos: eine Hautschicht, neu gemalt nur bei anderer Auswahl (die Stärke der Falten regelt der Shader). Zwei Plätze reichen, meist ist es nur der Held
let HT=[];
function hautschicht(gl,l,h){if(!l.uHa)return;if(!h){gl.uniform4f(l.uHa,0,0,0,0);return;}const key=h.t.join()+(h.f?'|f':'');let e=HT.find(q=>q.key===key);
 if(!e){if(HT.length<2)HT.push(e={t:gl.createTexture()});else e=HT.shift(),HT.push(e);e.key=key;const c=AKHT.male(h.t,h.f>0);gl.activeTexture(gl.TEXTURE14);gl.bindTexture(gl.TEXTURE_2D,e.t);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,c);gl.generateMipmap(gl.TEXTURE_2D);for(const [k,w] of [[gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,k,w);}
 else{gl.activeTexture(gl.TEXTURE14);gl.bindTexture(gl.TEXTURE_2D,e.t);}
 gl.activeTexture(gl.TEXTURE0);gl.uniform4f(l.uHa,1,h.f,.94,0);gl.uniform3fv(l.uHc,h.c);}
M.gesichtWeg=()=>{tex=null;HT=[];feinT=feinL=null;};
return M;};
