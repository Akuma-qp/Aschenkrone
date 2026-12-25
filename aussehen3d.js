'use strict';
// ---------- Aussehen an den neuen Figuren (3D) ----------
// Oberweite, Brauenform, Lippenfarbe, Zeichen im Gesicht und Ohrringe für die Modelle aus r3m.js.
// Netze werden nur beim Ändern neu gerechnet und dann behalten, pro Bild kostet das nichts extra.
// Zahlen und Masken stammen aus werkzeuge/blender/aussehen.py (modelle/brust.json, modelle/gesicht.webp).
window.AKAU=function(M,api){
const D=M.data,char0=M.char,STUFE=[0,.35,.7,1],MAX=14,FIG={mensch:'m',kleid_m:'m',frau:'f',kleid:'f'};
let feld=null,bild=null,tex=null,texGl=null;const merk=new Map();
// Rüstung aus Stoff und Leder macht die Form mit, Metall bleibt starr
const WEICH=/^rs_(waldlaeufer|robe|pelz|mantel|mor|sah)/;
const v=api.ver||'';
fetch('./modelle/brust.json'+v).then(r=>{if(!r.ok)throw new Error('brust');return r.json();}).then(j=>{for(const g of 'mf')j[g].d=j[g].d.map(s=>Int8Array.from(atob(s),c=>c.charCodeAt(0)));feld=j;}).catch(e=>console.warn('Modell fehlt:',e.message));
{const i=new Image();i.onload=()=>{bild=i;};i.onerror=()=>console.warn('Modell fehlt: gesicht');i.src='./modelle/gesicht.webp'+v;}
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
// Eigene Fassung eines Netzes: gleiche Dreiecke und Texturen, andere Punkte
function koerper(n,b,br){const d=D[n],vb=d.vb.slice(),h=d.h;if(b!=null)form(vb,h.s,0,h.v,mischung(FIG[n]||(/_f$/.test(n)?'f':'m'),b));
 if(br!==1&&h.r.braue){const S=new Int16Array(vb.buffer),ix=new Uint16Array(d.ib.buffer,d.ib.byteOffset,h.i),[a,c]=h.r.braue;let lo=65535,hi=0;for(let i=a;i<a+c;i++){lo=Math.min(lo,ix[i]);hi=Math.max(hi,ix[i]);}
  for(let i=lo;i+1<=hi;i+=2)for(let j=0;j<3;j++){const p=i*14+j,m=(S[p]+S[p+14])/2;S[p]=m+(S[p]-m)*br;S[p+14]=m+(S[p+14]-m)*br;}}
 return{h,vb,ib:d.ib,von:n};}
// Haare, die über die Brust fallen, als kleines eigenes Netz
function haar(n,teile,b,g){const d=D[n],R=d.h.r,ix=new Uint16Array(d.ib.buffer,d.ib.byteOffset,d.ib.byteLength/2),r={};let nv=0,ni=0;const L=teile.map(k=>{const [a,c,f]=R[k];let m=0;for(let i=a;i<a+c;i++)if(ix[i]>m)m=ix[i];const q=[k,a,c,f||0,m+1,ni,nv];ni+=c;nv+=m+1;return q;});
 const vb=new Uint8Array(nv*28),ib=new Uint16Array(ni);for(const [k,a,c,f,m,i0,v0] of L){vb.set(d.vb.subarray(f*28,(f+m)*28),v0*28);ib.set(ix.subarray(a,a+c),i0);r[k]=[i0,c,v0];}
 if(!form(vb,d.h.s,0,nv,mischung(g,b)))return{leer:1,h:d.h,vb:new Uint8Array(0),ib:new Uint8Array(0)};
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
M.char=function(o,W,s,px){const Q=M.queue(),i0=Q.length,ws=char0(o,W,s,px),g=FIG[Q[i0]&&Q[i0].n];if(!g)return M.fassen?M.fassen(o,Q,i0,ws):ws;const e=Q[i0];
 if(o.km){const h=D[e.n].h;dehne(e.B,o,h.j,e.n,h.boden,ws);}
 const b=feld&&o.brust!=null?Math.round(Math.max(0,Math.min(1,o.brust))*40)/40:null,br=o.brows==='thin'?.55:o.brows==='thick'?1.65:1,form1=b!=null&&!(g==='m'&&b===0);
 for(let i=i0;i<Q.length;i++){const x=Q[i],n=x.n;if(i===i0){if(form1||br!==1)x.n=merke(n+'|'+(form1?b:'')+'|'+br,()=>koerper(n,form1?b:null,br));}else if(form1&&WEICH.test(n))x.n=merke(n+'|'+b,()=>koerper(n,b,1));
  if(form1&&x.hr){const [hn,hp]=x.hr,key=merke(hn+'|'+hp.join()+'|'+b,()=>haar(hn,hp,b,g));if(key&&!D[key].leer&&hp.every(k=>D[key].h.r[k]))x.hr=[key,hp];}}
 const mk=o.marks||(o.mark?[o.mark]:[]),hat=k=>mk.indexOf(k)>=0?1:0,lp=o.lipC?api.C(o.lipC):null;
 if(e.rg.length&&(lp||mk.length))e.ge={y:g==='f'?1:0,li:lp?[lp[0],lp[1],lp[2],.8]:[0,0,0,0],mk:[hat('freckles'),hat('mole'),hat('scar'),hat('paint')],pc:o.paintC?api.C(o.paintC):[.12,.18,.55]};
 if(o.ear&&o.ear!=='none'&&!(o.rs&&o.rs.helm||o.helm||o.hood)){const n='ohrring_'+g;if(!D[n])D[n]=ring(g);const T=new Float32Array(30).fill(1);T.set(o.ear==='gold'?GOLD:SILBER,9);Q.push({n,M:e.M,B:e.B,T,fl:e.fl,rg:[D[n].h.r.ring],hr:null,T2:null});}
 return M.fassen?M.fassen(o,Q,i0,ws):ws;};
// Von M.flush gerufen: Masken und Farben für diese Figur setzen
M.gesicht=(gl,l,e)=>{const g=e.ge;if(!l.uGa)return;if(!g||!bild){gl.uniform4f(l.uGa,0,0,0,0);return;}
 if(!tex||texGl!==gl){texGl=gl;tex=gl.createTexture();gl.activeTexture(gl.TEXTURE13);gl.bindTexture(gl.TEXTURE_2D,tex);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,bild);for(const [k,w] of [[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,k,w);gl.activeTexture(gl.TEXTURE0);}
 gl.uniform4f(l.uGa,1,g.y,0,0);gl.uniform4fv(l.uGl,g.li);gl.uniform4fv(l.uGm,g.mk);gl.uniform3fv(l.uGp,g.pc);};
M.gesichtWeg=()=>{tex=null;};
return M;};
