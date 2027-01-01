'use strict';
// ---------- Frisuren und Bärte (3D) ----------
// Lädt modelle/haare_m|f.bin (gebaut mit werkzeuge/blender/haare.py) und die Haartexturen haar_f/haar_n.webp (haartextur.py).
// Jede Strähne liegt in voller Länge vor. Für „kurz“ und „mittel“ wird sie am selben Verlauf früher abgeschnitten, so braucht jede Frisur nur ein Modell.
// Das fertige Netz für eine Figur (Frisur, Länge, Bart) entsteht beim ersten Gebrauch und bleibt im Speicher.
window.AKHA=function(M,api){
const D=M.data,Q={},MAX=64,merk=new Map(),LEN={kurz:0,mittel:1,lang:2},KM=['.k','.m','.l'];let bild=null;
const img=u=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>no(new Error(u));i.src=u;});
async function lade(g,n='haare_'){const r=await fetch('./modelle/'+n+g[0]+'.bin'+(api.ver||''));if(!r.ok)throw new Error('haare_'+g);const b=await r.arrayBuffer(),hl=new DataView(b).getUint32(4,true),h=JSON.parse(new TextDecoder().decode(new Uint8Array(b,8,hl)));if(new Uint8Array(b,0,4)[3]!==51)throw new Error('haare_'+g+': alte Fassung');Q[g]={h,d:new Uint8Array(b,8+hl)};if(n==='haare_')await bart(g);}
// Bärte liegen in eigenen Dateien (bart_m|f.bin), weil sie genau auf dem Gesicht wachsen. Fehlt eine, gelten die alten aus haare_m|f.bin
async function bart(g){try{const r=await fetch('./modelle/bart_'+g+'.bin'+(api.ver||''));if(!r.ok)return;const b=await r.arrayBuffer(),hl=new DataView(b).getUint32(4,true),q={h:JSON.parse(new TextDecoder().decode(new Uint8Array(b,8,hl))),d:new Uint8Array(b,8+hl)};Q[g].b=q;for(const k in q.h.r)Q[g].h.r[k]=q.h.r[k];}catch(e){}}
// Eine Frisur auspacken (gepackt in haare.py, packe/strom): gespeichert ist je Punkt nur die Abweichung vom erwarteten Verlauf der Strähne
function auf(q,name){const [von,nv,L]=q.h.r[name],d=q.d;let o=von,rest=0,ng=0;for(const e of L)ng+=e[2];
 const zahl=()=>{let u=0,s=0,x;do{x=d[o++];u|=(x&127)<<s;s+=7;}while(x>127);return u;};
 const lies=()=>{if(rest){rest--;return 0;}const u=zahl();if(!u){rest=zahl()-1;return 0;}return u&1?-(u>>1):u>>1;};
 const plan=(A,n,k,R,mal)=>{const a=new A(n*k);for(let j=0;j<k;j++){rest=0;let p=j,vor=0;for(const [r,c,m] of R){for(let i=0;i<m;i++)for(let y=0;y<r;y++){let dl=0;for(let x=0;x<c;x++,p+=k){const e=lies();let w;
   if(!y){w=(x?reihe[x-1]:vor)+e;if(!x)vor=w;reihe[x]=w;}
   else{dl=x?dl+e:(y>1?schritt[0]:0)+e;if(!x)schritt[0]=dl;w=reihe[x]+=dl;}
   a[p]=w*mal;}}}}return a;};
 const reihe=[],schritt=[0],qp=q.h.qp,qn=q.h.qn;
 return{L,P:plan(Int16Array,nv,3,L,qp),N:plan(Int8Array,nv,3,L,qn),U:plan(Uint8Array,nv,2,L,1),J:plan(Uint8Array,nv,2,L,1),W:plan(Uint8Array,nv,1,L,1),A:plan(Uint8Array,nv,1,L,1),F:plan(Uint8Array,nv,1,L,1),K:plan(Uint8Array,ng,3,[[1,1,ng]],1)};}
// Die Anime-Frisuren (haare_anime.py) stehen in eigenen Dateien haare2_m|f.bin. Sie werden erst geholt, wenn jemand so eine Frisur trägt, bis dahin zeigt die Figur die ähnlichste andere.
const ANIME=/^an[a-z]{4,}$/,holt={};
function anime(g,st){const q=Q[g+2];if(q)return q.h.r[st]||q.h.r[st+'.m']?q:null;const n=holt[g]=holt[g]||{t:0};if(performance.now()>n.t){n.t=performance.now()+2e4;lade(g+2,'haare2_').then(()=>window.G.haarNeu&&window.G.haarNeu()).catch(e=>console.warn('Haare fehlen:',e&&e.message));}return null;}
M.haarLaden=()=>{const v=api.ver||'';return[Promise.all([img('./modelle/haar_f.webp'+v),img('./modelle/haar_n.webp'+v)]).then(([f,r])=>{bild=1;D.haar={h:{s:2,v:0,i:0,r:{}},vb:new Uint8Array(0),ib:new Uint8Array(0),f,r};return M.vorab&&M.vorab('haar');})].concat(['m','f'].map(g=>lade(g))).map(p=>p.catch(e=>console.warn('Haare fehlen:',e&&e.message)));};
// Übergang (F) steckt in der Länge der Normalen: Umkehrung von smoothstep(.02,.14) im Shader
const FW=new Uint8Array(256);for(let i=0;i<256;i++){let a=0,b=1;for(let k=0;k<12;k++){const t=(a+b)/2;if(t*t*(3-2*t)<i/255)a=t;else b=t;}FW[i]=i?Math.round((.02+.12*a)*127):0;}
// Gefärbte Strähnen: je Muster eine Funktion, die für einen Punkt den Anteil der zweiten Farbe liefert (0 bis 1).
// a: Ansatz der Strähne [x,y,z] und x in ihrer Mitte, p: Punkt, t: Lage auf der Strähne, h: Lage zwischen Scheitel und tiefster Spitze, z: feste Zufallszahl je Strähne, k: Haaransatz-Kappe oder Zopfkörper
const weich=(a,b,x)=>{x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*(3-2*x);},zufall=i=>{const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x);};
const MUSTER={fein:(a,p,t,h,z,k)=>k||z>.34?0:weich(0,.22,t)*(.35+z*1.5),breit:(a,p,t,h,z,k)=>k||zufall(Math.floor((a[0]+a[2]*.55)/.013))>.36?0:weich(0,.14,t)*(.72+z*.28),
 vorn:(a,p,t,h,z,k)=>k||a[2]<.088||Math.abs(a[0])>.052?0:weich(0,.10,t),spitzen:(a,p,t,h)=>weich(.60,.76,h),verlauf:(a,p,t,h)=>weich(.18,.86,h),
 halb:(a,p,t,h,z,k)=>weich(-.004,.004,k?p[0]:a[3]),unter:(a,p,t,h,z,k)=>1-weich(.852,.866,k?p[1]:a[1])};
// Sparsame Fassungen für die Ferne ('name#1') und für weit weg und Schatten ('name#2'): dieselben Strähnen und Punkte, nur weniger Stufen entlang und quer.
// Antwort: die benutzten Reihen von 0 bis n-1, die erste und die letzte sind immer dabei
const reihen=(n,k)=>{const o=[],z=Math.max(1,Math.round((n-1)/k));for(let i=0;i<=z;i++)o.push(Math.round(i*(n-1)/z));return o;};
function grob(ib,r,name,F,v0){for(const [st,lang,quer] of [[1,2,1],[2,4,2]]){const a=ib.length;for(const [v,z,c] of F){const Y=reihen(z,lang),X=reihen(c,quer);for(let y=1;y<Y.length;y++)for(let x=1;x<X.length;x++){const p=v+Y[y-1]*c+X[x-1],q=v+Y[y-1]*c+X[x],s=v+Y[y]*c+X[x],t=v+Y[y]*c+X[x-1];ib.push(p,q,s,p,s,t);}}r[name+'#'+st]=[a,ib.length-a,v0];}}
// Teile (Namen) in Länge l zu einem Netz zusammensetzen
function netz(g,teile,l,mu){const q=Q[g],G=[];let nv=0;const gr=api.q()<2?.7:1;
 for(const [name,n] of teile){const st=G.length,qn=ANIME.test(n)?Q[g+2]:q,R=qn.h.r;for(const k of [n,n+KM[l]]){if(!R[k])continue;const T=auf(qn.b&&qn.b.h.r[k]?qn.b:qn,k);let gi=0,vi=0;for(const [r,c,m] of T.L)for(let i=0;i<m;i++,gi++,vi+=r*c){const f=T.K[gi*3+l]/255;if(f<.03)continue;const z=c>4&&r>12&&f>.99?r:Math.max(2,Math.min(r,Math.ceil((r-1)*Math.pow(f,.6)*(c===2?gr:1))+1));G.push([vi,r,c,f,z,T]);nv+=z*c;}}G.push([name,st]);}
 const vb=new Uint8Array(nv*28),S=new Int16Array(vb.buffer),C=new Int8Array(vb.buffer),U=new Uint16Array(vb.buffer),ib=[],r={},ms=q.h.s/32767;let F=[],v=0,v0=0,i0=0,mf=null,top=-9,tief=9;
 if(mu){for(const e of G){if(e.length===2)break;const [a,rr,c,f,,{P}]=e,o=(a+Math.round(f*(rr-1))*c)*3+1;top=Math.max(top,P[a*3+1]*ms);tief=Math.min(tief,P[o]*ms);}mf=MUSTER[mu];}
 for(const e of G){if(e.length===2){mf=null;r[e[0]]=[i0,ib.length-i0,v0];grob(ib,r,e[0],F,v0);F=[];i0=ib.length;v0=v;continue;}const [a,rr,c,f,z,T]=e,{P,N}=T,wz=mf&&[P[a*3]*ms,P[a*3+1]*ms,P[a*3+2]*ms,P[(a+Math.round(f*(rr-1)*.5)*c)*3]*ms],zz=mf&&zufall(a);F.push([v-v0,z,c]);
  for(let y=0;y<z;y++){const t=y/(z-1),x=t*f*(rr-1),u=Math.min(rr-2,x|0),w=x-u,A=a+u*c,B=A+c,n=a+Math.round(x)*c,tt=t*(rr-1),t0=Math.min(rr-2,tt|0),tw=tt-t0;
   for(let k=0;k<c;k++,v++){const s=v*14,d=v*28,p=A+k,o=B+k,m=n+k;for(let j=0;j<3;j++){S[s+j]=P[p*3+j]*(1-w)+P[o*3+j]*w;C[d+8+j]=N[p*3+j]*(1-w)+N[o*3+j]*w;}
    // aT: Richtung quer zur Strähne, aT.w: Verschattung
    const k1=k<c-1?k+1:k,k2=k1-1;let X=P[(A+k1)*3]-P[(A+k2)*3],Y=P[(A+k1)*3+1]-P[(A+k2)*3+1],Z=P[(A+k1)*3+2]-P[(A+k2)*3+2];const q1=127/(Math.hypot(X,Y,Z)||1);
    S[s+3]=4;if(mf){const pp=[S[s]*ms,S[s+1]*ms,S[s+2]*ms],an=mf(wz,pp,t,top-tief>.24?(top-pp[1])/(top-tief):c>4&&rr>12&&f>.99?0:t,zz,c>4);if(an>.004)S[s+3]=16+Math.round(an*100);}C[d+11]=FW[T.F[m]];C[d+12]=X*q1;C[d+13]=Y*q1;C[d+14]=Z*q1;C[d+15]=T.A[m];const h=a+t0*c+k;U[s+8]=T.U[h*2]*257;U[s+9]=(T.U[h*2+1]*(1-tw)+T.U[(h+c)*2+1]*tw)*257;vb[d+20]=T.J[m*2];vb[d+21]=T.J[m*2+1];vb[d+24]=T.W[m];vb[d+25]=255-T.W[m];
    if(y<z-1&&k<c-1){const g0=v-v0;ib.push(g0,g0+1,g0+c+1,g0,g0+c+1,g0+c);}}}}
 return{h:{s:q.h.s,v:nv,i:ib.length,r},vb,ib:new Uint8Array(Uint16Array.from(ib).buffer),von:'haar'};}
// Für M.char: [Modell, Teile] oder null. rg = Bereiche der Figur; fehlen die Dateien, kommen dort die alten Haare hinein
M.haar=function(o,fem,r,rg){const g=fem?'f':'m',st0=(o.hairStyle==='wild'?'messy':o.hairStyle)||(fem?'long':'short'),an=o.hair&&ANIME.test(st0),st=an&&Q[g]&&!anime(g,st0)?window.G.haarForm(st0,o.hairL,1):st0,kopf=o.hair&&st!=='bald',bart=o.beard&&(o.fem!=null||!o.dress);
 if(!Q[g]||!bild){if(kopf)rg.push(r.haar);if(bart&&r.bart)rg.push(r.bart);return null;}
 const R=Q[g].h.r,L=[],l=LEN[o.hairL]??1;if(kopf)L.push(['haar',an&&st===st0||R[st]||R[st+'.m']?st:'short']);if(bart){const b='b_'+(o.beardS||'short');L.push([R[b]?b:'b_short',R[b]?b:'b_short']);}if(!L.length)return null;
 const mu=kopf&&o.hair2&&MUSTER[o.hairP]?o.hairP:'',key='haar|'+g+(api.q()<2?1:2)+'|'+l+mu+'|'+L.map(x=>x[1]).join();if(merk.has(key)){merk.delete(key);}else{D[key]=netz(g,L,l,mu);if(merk.size>=MAX){const a=merk.keys().next().value;merk.delete(a);M.weg(a);delete D[a];}}merk.set(key,1);return[key,L.map(x=>x[0])];};
};
