// Aschenkrone, Körperphysik für Besiegte (Gliederpuppe).
// Der Körper besteht aus Gelenkpunkten mit Gewicht, verbunden durch Knochen fester Länge (Verlet-Verfahren nach
// Jakobsen, "Advanced Character Physics"). Er startet genau in der Haltung und Bewegung des letzten Augenblicks.
// Dann lassen die Muskeln nach: zuerst Hals und Kopf, dann die Vorderbeine, zuletzt die Hinterbeine.
// Nur Darstellung: Kampf, Beute und Spielstand wissen nichts davon. Liegt der Körper still, wird nichts mehr gerechnet.
(function(){'use strict';const G=window.G;if(!G)return;
const H=1/120,TILE=32,cl=(v,a,b)=>v<a?a:v>b?b:v,rnd=(a,b)=>a+Math.random()*(b-a);
const ein=(a,b,x)=>{x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);};
// Punkte eines Vierbeiners aus den Gelenken des Modells (r3m.js, Knochenliste body, hips, neck, head, t1, t2, Beine)
// [Name, Ruhelage, Knochen, Dicke, Beweglichkeit (1/Gewicht)]
function vierbeiner(J){const w=J.fu[0],P=[],hl=Math.hypot(J.head[1]-J.neck[1],J.head[2]-J.neck[2]),x=(p,s)=>[p[0]*s,p[1],p[2]];
 const add=(n,p,b,r,m)=>P.push({n,p,b,r,m});
 for(const s of [1,-1]){const e=s>0?'l':'r';add('s'+e,x(J.fu,s),0,w*.55,.22);}
 add('n',J.neck,0,w*.95,.22);add('b',[0,J.fu[1]*.64,J.fu[2]-.06],0,w*.5,.22);
 for(const s of [1,-1]){const e=s>0?'l':'r';add('h'+e,x(J.hu,s),1,w*.5,.25);}
 add('t',J.t1,1,w*.6,.25);add('g',[0,J.hu[1]*.74,J.hu[2]+.1],1,w*.45,.25);
 add('k',J.head,3,w*.75,.45);add('m',[0,J.head[1]-hl*.12,J.head[2]+hl*.8],3,w*.4,.6);
 for(const s of [1,-1]){const e=s>0?'l':'r',i=s>0?0:1;add('e'+e,x(J.fl,s),8+i,w*.38,.8);add('c'+e,x(J.fp,s),10+i,w*.28,1);add('v'+e,[J.fp[0]*s,.02,J.fp[2]+.05],10+i,w*.15,1.1);}
 for(const s of [1,-1]){const e=s>0?'l':'r',i=s>0?0:1;add('q'+e,x(J.hl,s),14+i,w*.42,.7);add('f'+e,x(J.hp,s),16+i,w*.28,1);add('z'+e,[J.hp[0]*s,.02,J.hp[2]+J.hp[1]*.2],16+i,w*.15,1.1);}
 add('u',J.t2,5,w*.3,1.2);add('w',[0,J.t2[1]*2-J.t1[1],J.t2[2]*2-J.t1[2]],5,w*.2,1.4);return P;}
const RAHMEN=['sl','sr','n','b'],BECKEN=['hl','hr','t','g'];
// Verbindungen: [a, b, kleinste, größte Länge, Härte, Muskel (0 keiner, 1 Hals, 2 vorn, 3 hinten)]
function binden(P,I,d,d0){const V=[],i=n=>I[n],fest=(a,b,k)=>{const l=d0(a,b);V.push([i(a),i(b),l,l,k||1,0]);},weit=(a,b,u,o,k)=>{const l=d0(a,b);V.push([i(a),i(b),l*u,l*o,k||1,0]);},muskel=(a,b,k,q)=>{const l=d(a,b);V.push([i(a),i(b),l,l,k,q]);};
 for(const T of [RAHMEN,BECKEN])for(let a=0;a<4;a++)for(let b=a+1;b<4;b++)fest(T[a],T[b]);
 // Wirbelsäule: biegt sich etwas, bricht aber nicht
 for(const [a,b] of [['n','t'],['sl','hl'],['sr','hr'],['sl','hr'],['sr','hl'],['b','g'],['n','g'],['b','t']])weit(a,b,.965,1.03,.9);
 // Hals und Kopf
 fest('n','k');fest('k','m');weit('n','m',.86,1);weit('m','b',.6,1.35);weit('k','b',.7,1.25);weit('k','t',.9,1.03);weit('m','t',.84,1.04);for(const s of ['sl','sr']){weit('k',s,.76,1.25);weit('m',s,.78,1.25);}
 muskel('k','b',.5,1);muskel('m','b',.4,1);muskel('n','m',.5,1);
 for(const e of ['l','r']){fest('s'+e,'e'+e);fest('e'+e,'c'+e);fest('c'+e,'v'+e);weit('s'+e,'c'+e,.42,1.01);weit('e'+e,'v'+e,.5,1.02);weit('e'+e,'n',.75,1.6);weit('e'+e,'hl',.55,1.25);
  fest('h'+e,'q'+e);fest('q'+e,'f'+e);fest('f'+e,'z'+e);weit('h'+e,'f'+e,.45,1.12);weit('q'+e,'z'+e,.5,1.3);weit('q'+e,'g',.8,1.9);weit('q'+e,'t',.75,1.35);
  muskel('s'+e,'c'+e,.7,2);muskel('e'+e,'v'+e,.7,2);muskel('e'+e,'n',.6,2);muskel('e'+e,'b',.6,2);muskel('v'+e,'g',.25,2);
  muskel('h'+e,'f'+e,.7,3);muskel('q'+e,'z'+e,.7,3);muskel('q'+e,'g',.6,3);muskel('q'+e,'t',.6,3);muskel('z'+e,'b',.25,3);}
 // Beine liegen aufeinander statt ineinander
 const w=P[I.sl].p[0];for(const n of ['e','c','v','q','f','z'])V.push([i(n+'l'),i(n+'r'),w*.8,9,.7,0]);
 fest('t','u');fest('u','w');weit('t','w',.7,1);weit('u','g',.8,1.7);return V;}
// Knie knicken nur in ihre Richtung: [oben, Gelenk, unten, Seite]
const KNIE=[['s','e','c',1],['e','c','v',-1],['h','q','f',-1],['q','f','z',1]];
const DAUER=[0,[0,.14],[.05,.26],[.17,.42]];
const LISTE={};
// W = Lage im Spiel (mit Größe k), O = Knochen der letzten Haltung. boden(x,z) liefert die Geländehöhe in Kacheln
G.puppeBau=function(c,art,J,O,W,boden){
 const P=LISTE[art]||(LISTE[art]=vierbeiner(J)),n=P.length,I={};P.forEach((q,i)=>I[q.n]=i);const k=Math.hypot(W[0],W[1],W[2]),p=new Float64Array(n*3),v=new Float64Array(n*3),X=W[12],Y=boden(W[12],W[14]),Z=W[14];
 for(let i=0;i<n;i++){const q=P[i].p,b=P[i].b*12,x=O[b]*q[0]+O[b+1]*q[1]+O[b+2]*q[2]+O[b+3],y=O[b+4]*q[0]+O[b+5]*q[1]+O[b+6]*q[2]+O[b+7],z=O[b+8]*q[0]+O[b+9]*q[1]+O[b+10]*q[2]+O[b+11];
  p[i*3]=(W[0]*x+W[4]*y+W[8]*z)/k;p[i*3+1]=(W[1]*x+W[5]*y+W[9]*z+W[13]-Y)/k;p[i*3+2]=(W[2]*x+W[6]*y+W[10]*z)/k;}
 const len=(A,a,b)=>Math.hypot(A[a*3]-A[b*3],A[a*3+1]-A[b*3+1],A[a*3+2]-A[b*3+2]),d=(a,b)=>len(p,I[a],I[b]),d0=(a,b)=>{const A=P[I[a]].p,B=P[I[b]].p;return Math.hypot(A[0]-B[0],A[1]-B[1],A[2]-B[2]);};
 const D={c,P,I,n,p,q:null,k,X,Y,Z,boden,V:binden(P,I,d,d0),h:new Float64Array(n),t:0,rest:0,ruhe:0,schlaf:0,O:new Float32Array(228),W:new Float32Array([k,0,0,0,0,k,0,0,0,0,k,0,X,Y,Z,1]),neu:1,auf:0,J};
 // Schwung: der Schlag trifft oben, die Pfoten stehen noch. Dazu der eigene Lauf und eine kleine Unwucht, damit kein Sturz dem anderen gleicht
 const f=1/TILE/k,s=c.stoss||{x:0,y:0,lx:0,ly:0},hoch=P[I.n].p[1],seit=rnd(-1,1)<0?-1:1,sx=p[I.sl*3]-p[I.sr*3],sz=p[I.sl*3+2]-p[I.sr*3+2],sl=Math.hypot(sx,sz)||1,u=.35*seit*(Math.hypot(s.x,s.y)>30?.4:1);
 for(let i=0;i<n;i++){const y=cl(P[i].p[1]/hoch,0,1.2),g=y*y,vorn=P[i].p[2]>0?1.12:.88;v[i*3]=(s.x*g*vorn+s.lx*(.35+.65*y))*f+sx/sl*u*g;v[i*3+2]=(s.y*g*vorn+s.ly*(.35+.65*y))*f+sz/sl*u*g;v[i*3+1]=Math.hypot(s.x,s.y)*f*.12*g;}
 D.q=p.map((a,i)=>a-v[i]*H);boeden(D);knochen(D);return D;};
function boeden(D){const p=D.p;for(let i=0;i<D.n;i++)D.h[i]=(D.boden(D.X+p[i*3]*D.k,D.Z+p[i*3+2]*D.k)-D.Y)/D.k+D.P[i].r;}
const L=[0,0,0];
function schritt(D,runden){const {p,q,P,V,I,n,h}=D,g=13/D.k*H*H,t=D.t+=H,m1=1-ein(DAUER[1][0],DAUER[1][1],t),m2=1-ein(DAUER[2][0],DAUER[2][1],t),m3=1-ein(DAUER[3][0],DAUER[3][1],t),MU=[1,m1,m2,m3],zaeh=.996;
 for(let i=0;i<n*3;i++){const a=p[i];p[i]+=(a-q[i])*zaeh-(i%3===1?g:0);q[i]=a;}
 const druck=D.druck||(D.druck=new Float64Array(n));druck.fill(0);
 for(let r=0;r<runden;r++){
  for(let j=0;j<V.length;j++){const c=V[j],mu=c[5]?MU[c[5]]:1;if(mu<.01)continue;const a=c[0]*3,b=c[1]*3,x=p[b]-p[a],y=p[b+1]-p[a+1],z=p[b+2]-p[a+2],l=Math.sqrt(x*x+y*y+z*z)||1e-6,o=l<c[2]?c[2]:l>c[3]?c[3]:l;if(o===l)continue;
   const wa=P[c[0]].m,wb=P[c[1]].m,s=(l-o)/l*c[4]*mu*(c[5]?mu:1)/(wa+wb),A=s*wa,B=s*wb;p[a]+=x*A;p[a+1]+=y*A;p[a+2]+=z*A;p[b]-=x*B;p[b+1]-=y*B;p[b+2]-=z*B;}
  for(let e=0;e<2;e++)for(let j=0;j<4;j++){const K=KN[j],a=I[K[0]+'lr'[e]]*3,b=I[K[1]+'lr'[e]]*3,c=I[K[2]+'lr'[e]]*3,l=j<2?I.sl*3:I.hl*3,o=j<2?I.sr*3:I.hr*3;
   L[0]=p[l]-p[o];L[1]=p[l+1]-p[o+1];L[2]=p[l+2]-p[o+2];const dx=p[c]-p[a],dy=p[c+1]-p[a+1],dz=p[c+2]-p[a+2];let nx=L[1]*dz-L[2]*dy,ny=L[2]*dx-L[0]*dz,nz=L[0]*dy-L[1]*dx;const nl=Math.hypot(nx,ny,nz);if(nl<1e-5)continue;const s=K[3]/nl;nx*=s;ny*=s;nz*=s;
   const w=(p[b]-(p[a]+p[c])/2)*nx+(p[b+1]-(p[a+1]+p[c+1])/2)*ny+(p[b+2]-(p[a+2]+p[c+2])/2)*nz;if(w<0){const u=-w*.5;p[b]+=nx*u;p[b+1]+=ny*u;p[b+2]+=nz*u;p[a]-=nx*u*.25;p[a+1]-=ny*u*.25;p[a+2]-=nz*u*.25;p[c]-=nx*u*.75;p[c+1]-=ny*u*.75;p[c+2]-=nz*u*.75;}}
  for(let i=0;i<n;i++){const u=h[i]-p[i*3+1];if(u>0){p[i*3+1]=h[i];druck[i]+=u;}}}
 // Reibung am Boden, Aufprall ohne Nachfedern
 let tempo=0;for(let i=0;i<n;i++){const j=i*3;let dx=p[j]-q[j],dy=p[j+1]-q[j+1],dz=p[j+2]-q[j+2];if(druck[i]>0){if(dy>0&&dy<g*6){q[j+1]=p[j+1];dy=0;}const l=Math.hypot(dx,dz),f=l<1e-9?0:Math.min(1,(druck[i]*.75+.0006)/l);q[j]+=dx*f;q[j+2]+=dz*f;dx*=1-f;dz*=1-f;}
  // Wände
  const gx=D.X+p[j]*D.k,gz=D.Z+p[j+2]*D.k;if(P[i].m<.5&&wand(gx,gz)&&!wand(D.X+(p[j]-dx)*D.k,D.Z+(p[j+2]-dz)*D.k)){p[j]=q[j]=p[j]-dx;p[j+2]=q[j+2]=p[j+2]-dz;}
  tempo=Math.max(tempo,Math.abs(dx)+Math.abs(dy)+Math.abs(dz));}
 // Gewebe dämpft: Nachbarn gleichen ihr Tempo an
 for(let j=0;j<V.length;j++){const c=V[j];if(c[5]||c[2]!==c[3])continue;const a=c[0]*3,b=c[1]*3;for(let i=0;i<3;i++){const d=((p[b+i]-q[b+i])-(p[a+i]-q[a+i]))*.03;q[a+i]-=d;q[b+i]+=d;}}
 D.ruhe=tempo<.0012?D.ruhe+H:0;}
const wand=(x,z)=>G.isSolidT(G.tileAt(Math.floor(x),Math.floor(z)));
const KN=KNIE;
G.puppeTick=function(D,dt){if(D.schlaf)return;D.rest=Math.min(D.rest+dt,H*6);boeden(D);const r=G.settings.quality==='low'?4:7;while(D.rest>=H){schritt(D,r);D.rest-=H;}D.neu=1;
 const p=D.p,I=D.I,c=D.c,h=D.h;if(!D.auf&&(D.druck&&(D.druck[I.b]>0||D.druck[I.sl]>0||D.druck[I.sr]>0))){D.auf=1;if(c.aufprall)c.aufprall();}
 let mx=0,mz=0;for(const m of ['n','t','b','g']){mx+=p[I[m]*3]/4;mz+=p[I[m]*3+2]/4;}c.x=(D.X+mx*D.k)*TILE;c.y=(D.Z+mz*D.k)*TILE;
 if(D.ruhe>.2)D.schlaf=1;};
// ---------- Aus den Punkten wieder Knochen machen ----------
const kreuz=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],norm=a=>{const l=Math.hypot(a[0],a[1],a[2])||1;return[a[0]/l,a[1]/l,a[2]/l];};
// Achsenkreuz aus Hauptrichtung a und Nebenrichtung b
const kreuzung=(a,b)=>{const x=norm(a),z=norm(kreuz(x,b)),y=kreuz(z,x);return[x,y,z];};
function knochen(D){if(!D.neu)return;D.neu=0;const {p,I,P,O,J}=D,at=n=>{const i=I[n]*3;return[p[i],p[i+1],p[i+2]];},r=n=>P[I[n]].p,ab=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],mi=(a,b)=>[(a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2];
 const setz=(i,A,B,Ar,Br,o,or)=>{const F=kreuzung(A,B),E=kreuzung(Ar,Br),R=[];for(let a=0;a<3;a++)for(let b=0;b<3;b++)R[a*3+b]=F[0][a]*E[0][b]+F[1][a]*E[1][b]+F[2][a]*E[2][b];const j=i*12;for(let a=0;a<3;a++){O[j+a*4]=R[a*3];O[j+a*4+1]=R[a*3+1];O[j+a*4+2]=R[a*3+2];O[j+a*4+3]=o[a]-(R[a*3]*or[0]+R[a*3+1]*or[1]+R[a*3+2]*or[2]);}};
 const S=ab(at('sl'),at('sr')),Sr=ab(r('sl'),r('sr')),Q=ab(at('hl'),at('hr')),Qr=ab(r('hl'),r('hr'));
 // Rumpf vorn: Schultern und Blick zum Becken, damit Fell und Bauch glatt bleiben
 const sm=mi(at('sl'),at('sr')),smr=mi(r('sl'),r('sr')),hm=mi(at('hl'),at('hr')),hmr=mi(r('hl'),r('hr'));
 setz(0,S,ab(at('n'),at('b')),Sr,ab(r('n'),r('b')),sm,smr);setz(1,Q,ab(at('t'),at('g')),Qr,ab(r('t'),r('g')),hm,hmr);
 const kn=(i,a,b,l,lr)=>setz(i,ab(at(b),at(a)),l,ab(r(b),r(a)),lr,at(a),r(a));
 kn(2,'n','k',S,Sr);kn(3,'k','m',S,Sr);kn(4,'t','u',Q,Qr);kn(5,'u','w',Q,Qr);
 'lr'.split('').forEach((e,i)=>{kn(6+i,'s'+e,'e'+e,S,Sr);kn(8+i,'e'+e,'c'+e,S,Sr);kn(10+i,'c'+e,'v'+e,S,Sr);kn(12+i,'h'+e,'q'+e,Q,Qr);kn(14+i,'q'+e,'f'+e,Q,Qr);kn(16+i,'f'+e,'z'+e,Q,Qr);});}
G.puppeKnochen=D=>{knochen(D);return D.O;};
})();
