// Aschenkrone, Körperphysik für Besiegte (Gliederpuppe).
// Der Körper besteht aus Gelenkpunkten mit Gewicht, verbunden durch Knochen fester Länge (Verlet-Verfahren nach
// Jakobsen, "Advanced Character Physics"). Er startet genau in der Haltung und Bewegung des letzten Augenblicks.
// Dann lassen die Muskeln nach: zuerst Hals und Kopf, dann die Vorderbeine, zuletzt die Hinterbeine.
// Nur Darstellung: Kampf, Beute und Spielstand wissen nichts davon. Liegt der Körper still, wird nichts mehr gerechnet.
(function(){'use strict';const G=window.G;if(!G)return;
const H=1/120,TILE=32,cl=(v,a,b)=>v<a?a:v>b?b:v,rnd=(a,b)=>a+Math.random()*(b-a);
const ein=(a,b,x)=>{x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);};
// ---------- Bauplan: Punkte [Name, Ruhelage, Knochen, Dicke, Beweglichkeit (1/Gewicht)] ----------
// Punkte: sl sr Schultern, n Hals, b Brust, hl hr Hüften, t g Becken, y Wirbelsäule, k Kopfgelenk, m Kopf, e c v Vorderbein oder Arm,
// q f z Hinterbein oder Bein, u w Schwanz
const SEITEN=[['l',1],['r',-1]],sp=(p,s)=>[p[0]*s,p[1],p[2]];
function vierbeiner(J){const w=J.fu[0],P=[],hl=Math.hypot(J.head[1]-J.neck[1],J.head[2]-J.neck[2]),add=(n,p,b,r,m)=>P.push({n,p,b,r,m});
 for(const [e,s] of SEITEN)add('s'+e,sp(J.fu,s),'body',w*.55,.22);
 add('n',J.neck,'body',w*.95,.22);add('b',[0,J.fu[1]*.64,J.fu[2]-.06],'body',w*.5,.22);
 for(const [e,s] of SEITEN)add('h'+e,sp(J.hu,s),'hips',w*.5,.25);
 add('t',J.t1,'hips',w*.6,.25);add('g',[0,J.hu[1]*.74,J.hu[2]+.1],'hips',w*.45,.25);
 add('k',J.head,'head',w*.75,.45);add('m',[0,J.head[1]-hl*.12,J.head[2]+hl*.8],'head',w*.4,.6);
 for(const [e,s] of SEITEN){add('e'+e,sp(J.fl,s),'fl'+e,w*.38,.8);if(J.fp)add('c'+e,sp(J.fp,s),'fp'+e,w*.28,1);const f=J.fp||J.fl;add('v'+e,[f[0]*s,.02,f[2]+.05],(J.fp?'fp':'fl')+e,w*.15,1.1);}
 for(const [e,s] of SEITEN){add('q'+e,sp(J.hl,s),'hl'+e,w*.42,.7);if(J.hp)add('f'+e,sp(J.hp,s),'hp'+e,w*.28,1);const f=J.hp||J.hl;add('z'+e,[f[0]*s,.02,f[2]+f[1]*.2],(J.hp?'hp':'hl')+e,w*.15,1.1);}
 if(J.t2){add('u',J.t2,'t2',w*.3,1.2);add('w',[0,J.t2[1]*2-J.t1[1],J.t2[2]*2-J.t1[2]],'t2',w*.2,1.4);}return P;}
// N übersetzt die Knochennamen der beiden Bauarten (Mensch und Riese)
const NAMEN={mensch:{hips:'pelvis',body:'chest',ua:'uarm',fa:'larm',ha:'hand',th:'thigh',ca:'calf',fo:'foot'}};
function zweibeiner(J,typ){const N=NAMEN[typ],g=(n,s)=>{const q=J[N?N[n]:n];return q.l?q[s>0?'l':'r']:sp(q,s);},b=n=>N?N[n]:n,ruf=N?J.spine:J.body,neck=J.neck,head=J.head,U=g('ua',1),w=U[0],T=g('th',1),fu=g('fo',1),P=[],add=(n,p,b,r,m)=>P.push({n,p,b,r,m}),mi=(neck[1]-ruf[1]),kopf=N?Math.max(.1,w*.5):w*.55;
 for(const [e,s] of SEITEN)add('s'+e,g('ua',s),b('body'),w*.42,.25);
 add('n',neck,b('body'),w*.4,.25);add('b',[0,ruf[1]+mi*.3,U[2]+w*.1],b('body'),w*.5,.22);
 for(const [e,s] of SEITEN)add('h'+e,g('th',s),b('hips'),w*.45,.22);
 add('t',[0,T[1]+(ruf[1]-T[1])*.35,T[2]-w*.22],b('hips'),w*.36,.22);add('g',[0,T[1]-w*.1,T[2]+w*.2],b('hips'),w*.36,.22);add('y',ruf,b('hips'),w*.45,.22);
 add('k',head,'head',w*.34,.4);add('m',[0,head[1]+kopf,head[2]+kopf*.3],'head',kopf*1.05,.4);
 for(const [e,s] of SEITEN){const E=g('fa',s),H=g('ha',s);add('e'+e,E,b('fa')+e,w*.22,.9);add('c'+e,H,b('fa')+e,w*.2,1);}
 for(const [e,s] of SEITEN){const F=g('fo',s);add('q'+e,g('ca',s),b('ca')+e,w*.28,.6);add('f'+e,F,b('fo')+e,w*.22,.8);add('z'+e,[F[0]*1.05,F[1]-w*.3,F[2]+w*.8],b('fo')+e,w*.13,1);}return P;}
const RAHMEN=['sl','sr','n','b'],BECKEN=['hl','hr','t','g'];
// Verbindungen: [a, b, kleinste, größte Länge, Härte, Muskel (0 keiner, 1 Hals und Arme, 2 vorn oder Rumpf, 3 hinten oder Beine)]
function binden(P,I,d,d0,zwei){const V=[],i=n=>I[n],da=(a,b)=>I[a]!=null&&I[b]!=null,fest=(a,b,k)=>{if(!da(a,b))return;const l=d(a,b);V.push([i(a),i(b),l,l,k||1,0]);},weit=(a,b,u,o,k)=>{if(!da(a,b))return;const l=d0(a,b),j=d(a,b);V.push([i(a),i(b),Math.min(l*u,j),Math.max(l*o,j),k||1,0]);},muskel=(a,b,k,q)=>{if(!da(a,b))return;const l=d(a,b);V.push([i(a),i(b),l,l,k,q]);},ab=(a,b,l,k)=>{if(da(a,b))V.push([i(a),i(b),Math.min(l,d(a,b)),99,k||.7,0]);};
 for(const T of [RAHMEN,BECKEN])for(let a=0;a<4;a++)for(let b=a+1;b<4;b++)fest(T[a],T[b]);
 const w=P[I.sl].p[0];fest('k','m');fest('n','k');
 if(zwei){
  for(const n of [...RAHMEN,...BECKEN])fest('y',n);
  // Rumpf: weit nach vorn, etwas zur Seite, kaum nach hinten
  weit('b','g',.55,1.12,.8);weit('n','t',.86,1.12,.8);for(const [a,b] of [['sl','hl'],['sr','hr'],['sl','hr'],['sr','hl']])weit(a,b,.78,1.1,.7);
  muskel('b','g',.6,2);muskel('n','t',.6,2);for(const e of ['l','r'])muskel('s'+e,'h'+e,.6,2);
  weit('n','m',.8,1.02);weit('m','b',.62,1.22);for(const s of ['sl','sr'])weit('m',s,.72,1.22);muskel('m','b',.4,1);muskel('m','sl',.4,1);muskel('m','sr',.4,1);
  for(const e of ['l','r']){const o=e==='l'?'r':'l';fest('s'+e,'e'+e);fest('e'+e,'c'+e);const A=d('s'+e,'e'+e)+d('e'+e,'c'+e);V.push([i('s'+e),i('c'+e),A*.34,A*.995,.9,0]);ab('e'+e,'s'+o,w*1.45);ab('e'+e,'b',w*.85);ab('c'+e,'b',w*.8);ab('c'+e,'g',w*.7);ab('c'+e,'y',w*.75);ab('e'+e,'n',w*.95);ab('c'+e,'m',w*.75);
   muskel('s'+e,'c'+e,.35,1);muskel('e'+e,'h'+e,.3,1);muskel('e'+e,'b',.3,1);muskel('c'+e,'g',.15,1);
   fest('h'+e,'q'+e);fest('q'+e,'f'+e);fest('f'+e,'z'+e);const B=d('h'+e,'q'+e)+d('q'+e,'f'+e);V.push([i('h'+e),i('f'+e),B*.36,B*.997,1,0]);weit('q'+e,'z'+e,.86,1.12);
   weit('q'+e,'t',.75,1.12);weit('q'+e,'h'+o,.9,1.35);ab('q'+e,'b',d0('b','g')*.75);
   muskel('h'+e,'f'+e,.75,3);muskel('q'+e,'t',.6,3);muskel('q'+e,'g',.6,3);muskel('q'+e,'z'+e,.6,3);}
  for(const n of ['q','f','z'])ab(n+'l',n+'r',w*.62);return V;}
 // Wirbelsäule: biegt sich etwas, bricht aber nicht
 for(const [a,b] of [['n','t'],['sl','hl'],['sr','hr'],['sl','hr'],['sr','hl'],['b','g'],['n','g'],['b','t']])weit(a,b,.965,1.03,.9);
 weit('n','m',.86,1);weit('m','b',.6,1.35);weit('k','b',.7,1.25);weit('k','t',.9,1.03);weit('m','t',.84,1.04);for(const s of ['sl','sr']){weit('k',s,.76,1.25);weit('m',s,.78,1.25);}
 muskel('k','b',.5,1);muskel('m','b',.4,1);muskel('n','m',.5,1);
 for(const e of ['l','r']){const c=da('c'+e,'e'+e)?'c':'v',f=da('f'+e,'q'+e)?'f':'z';fest('s'+e,'e'+e);fest('e'+e,c+e);if(c==='c'){fest('c'+e,'v'+e);weit('e'+e,'v'+e,.5,1.02);muskel('e'+e,'v'+e,.7,2);}weit('s'+e,c+e,.42,1.01);weit('e'+e,'n',.75,1.6);weit('e'+e,'hl',.55,1.25);
  fest('h'+e,'q'+e);fest('q'+e,f+e);if(f==='f'){fest('f'+e,'z'+e);weit('q'+e,'z'+e,.5,1.3);muskel('q'+e,'z'+e,.7,3);}weit('h'+e,f+e,.45,1.12);weit('q'+e,'g',.8,1.9);weit('q'+e,'t',.75,1.35);
  muskel('s'+e,c+e,.7,2);muskel('e'+e,'n',.6,2);muskel('e'+e,'b',.6,2);muskel('v'+e,'g',.25,2);
  muskel('h'+e,f+e,.7,3);muskel('q'+e,'g',.6,3);muskel('q'+e,'t',.6,3);muskel('z'+e,'b',.25,3);}
 // Beine liegen aufeinander statt ineinander
 for(const n of ['e','c','v','q','f','z'])ab(n+'l',n+'r',w*.8);
 fest('t','u');fest('u','w');weit('t','w',.7,1);weit('u','g',.8,1.7);return V;}
// Knie knicken nur in ihre Richtung: [oben, Gelenk, unten, Seite, Achse vorn oder hinten]
const KNIE4=[['s','e','c',1,1],['e','c','v',-1,1],['h','q','f',-1,0],['q','f','z',1,0]],KNIE3=[['s','e','v',1,1],['h','q','z',-1,0]],KNIE2=[['h','q','f',-1,0]];
// Wann die Muskeln nachlassen (Sekunden): Hals, vorn, hinten
const DAUER4=[[0,.14],[.05,.26],[.17,.42]],DAUER2=[[0,.14],[.04,.28],[.03,.24]];
// ---------- Knochen, die der Reihe nach folgen: [Name, von, nach, Elternknochen] ----------
const KETTE4=[['neck','n','k','body'],['head','k','m','neck'],['t1','t','u','hips'],['t2','u','w','t1'],['fu','s','e','body'],['fl','e','c','fu'],['fp','c','v','fl'],['hu','h','q','hips'],['hl','q','f','hu'],['hp','f','z','hl']];
const KETTE2=[['neck','n','k','body'],['head','k','m','neck'],['ua','s','e','body'],['fa','e','c','ua'],['th','h','q','hips'],['ca','q','f','th'],['fo','f','z','ca']];
const ANHANG={spine:'body',clavl:'body',clavr:'body',jaw:'head',t1:'hips',t2:'t1',t3:'t2',t4:'t3',handl:'fal',handr:'far',hal:'fal',har:'far'};
const LISTE={};
// typ: 'vier', 'mensch' oder 'riese'. namen und O: Knochen der letzten Haltung (je 3x4, zeilenweise), W ihre Lage im Spiel
G.puppeBau=function(c,typ,art,J,namen,O,W,boden){
 const zwei=typ!=='vier',P=LISTE[art]||(LISTE[art]=zwei?zweibeiner(J,typ):vierbeiner(J)),n=P.length,I={};P.forEach((q,i)=>I[q.n]=i);const k=Math.hypot(W[0],W[1],W[2]),p=new Float64Array(n*3),v=new Float64Array(n*3),X=W[12],Y=boden(W[12],W[14]),Z=W[14],Ni={};namen.forEach((a,i)=>Ni[a.replace('_','')]=i);
 // Weltlage aller Knochen beim Tod, gemessen vom Fußpunkt
 const A=new Float64Array(namen.length*12);for(let i=0;i<namen.length;i++)for(let r=0;r<3;r++)for(let s=0;s<4;s++)A[i*12+r*4+s]=W[r]*O[i*12+s]+W[4+r]*O[i*12+4+s]+W[8+r]*O[i*12+8+s]+(s===3?W[12+r]-[X,Y,Z][r]:0);
 for(let i=0;i<n;i++){const q=P[i].p,b=Ni[P[i].b.replace('_','')]*12;for(let r=0;r<3;r++)p[i*3+r]=(A[b+r*4]*q[0]+A[b+r*4+1]*q[1]+A[b+r*4+2]*q[2]+A[b+r*4+3])/k;}
 const d=(a,b)=>Math.hypot(p[I[a]*3]-p[I[b]*3],p[I[a]*3+1]-p[I[b]*3+1],p[I[a]*3+2]-p[I[b]*3+2]),d0=(a,b)=>{const A=P[I[a]].p,B=P[I[b]].p;return Math.hypot(A[0]-B[0],A[1]-B[1],A[2]-B[2]);};
 const D={c,P,I,n,p,q:null,k,X,Y,Z,boden,V:binden(P,I,d,d0,zwei),KN:zwei?KNIE2:I.cl!=null?KNIE4:KNIE3,MU:zwei?DAUER2:DAUER4,kette:[],h:new Float64Array(n),t:0,rest:0,ruhe:0,schlaf:0,A,p0:p.slice(),O:new Float32Array(A.length),D:{},neu:1,auf:0,druck:new Float64Array(n),seit:0,zwei};
 // Welcher Knochen folgt welchem Punktepaar, der Rest hängt starr an seinem Nachbarn
 const N=NAMEN[typ],um=a=>{const s=/[lr]$/.test(a)&&a.length>2?a.slice(-1):'',r=s?a.slice(0,-1):a;if(N)for(const x in N)if(N[x]===r)return x+s;return N&&N[a]?a:N&&a===N.hips?'hips':N&&a===N.body?'body':a;},weg={body:-1,hips:-1};
 namen.forEach((a,i)=>{const nm=um(a.replace('_','')),e=/[lr]$/.test(nm)?nm.slice(-1):'',r=e?nm.slice(0,-1):nm,K=(zwei?KETTE2:KETTE4).find(q=>q[0]===nm||q[0]===r&&e);let f=null;if(K){const x=K[1]+(K[0]===nm?'':e);let y=K[2]+(K[0]===nm?'':e);if(I[y]==null)y=(r==='fl'?'v':r==='hl'?'z':'')+e;if(I[x]!=null&&I[y]!=null)f=[I[x]*3,I[y]*3,K[3]+(K[3]==='body'||K[3]==='hips'||K[3]==='neck'||K[3]==='t1'?'':e)];}
  D.kette.push({i,nm,f,an:f?null:nm==='body'||nm==='hips'?null:ANHANG[nm]||'body'});});
 // Eltern vor Kindern rechnen
 {const da=new Set(['body','hips']),L=[];let R=D.kette.slice(),z=0;L.push(...R.filter(q=>da.has(q.nm)));R=R.filter(q=>!da.has(q.nm));while(R.length&&z++<9){const j=R.filter(q=>da.has(q.f?q.f[2]:q.an));j.forEach(q=>da.add(q.nm));L.push(...j);R=R.filter(q=>!da.has(q.nm));}for(const q of R){q.f=null;q.an='body';L.push(q);}D.kette=L;}
 // Schwung: der Schlag trifft oben, die Füße stehen noch. Dazu der eigene Lauf und eine kleine Unwucht, damit kein Sturz dem anderen gleicht
 const f=1/TILE/k,s=c.stoss||{x:0,y:0,lx:0,ly:0},hoch=p[I.n*3+1]||1,seit=Math.random()<.5?-1:1,sx=p[I.sl*3]-p[I.sr*3],sz=p[I.sl*3+2]-p[I.sr*3+2],sl=Math.hypot(sx,sz)||1,u=.35*seit*(Math.hypot(s.x,s.y)>30?.4:1);
 for(let i=0;i<n;i++){const y=cl(p[i*3+1]/hoch,0,1.2),g=y*y,vorn=zwei?1:P[i].p[2]>0?1.12:.88;v[i*3]=(s.x*g*vorn+s.lx*(.35+.65*y))*f+sx/sl*u*g;v[i*3+2]=(s.y*g*vorn+s.ly*(.35+.65*y))*f+sz/sl*u*g;v[i*3+1]=Math.hypot(s.x,s.y)*f*.12*g;}
 D.seit=seit;D.q=p.map((a,i)=>a-v[i]*H);boeden(D);return D;};
function boeden(D){const p=D.p;for(let i=0;i<D.n;i++)D.h[i]=(D.boden(D.X+p[i*3]*D.k,D.Z+p[i*3+2]*D.k)-D.Y)/D.k+D.P[i].r;}
const L=[0,0,0];
// Auf geknickten Beinen bleibt kein schwerer Rumpf stehen: ohne Muskeln kippt er zu der Seite, zu der er schon hängt
function rollen(D,g){const {p,I,t}=D;for(let e=0;e<2;e++){const o=(e?I.t:I.n)*3,u=(e?I.g:I.b)*3,l=(e?I.hl:I.sl)*3,r=(e?I.hr:I.sr)*3,x=p[l]-p[r],z=p[l+2]-p[r+2],b=Math.hypot(x,z);if(b<1e-4)continue;
  const auf=(p[o+1]-p[u+1])/(Math.hypot(p[o]-p[u],p[o+1]-p[u+1],p[o+2]-p[u+2])||1),hang=((p[o]-p[u])*x+(p[o+2]-p[u+2])*z)/b;if(e&&Math.abs(hang)>.04)D.seit=hang<0?-1:1;
  const k=g*1.1*ein(.12,.5,t)*ein(-.05,.3,auf)*D.seit/b;p[o]+=x*k;p[o+2]+=z*k;p[u]-=x*k*.6;p[u+2]-=z*k*.6;}}
function schritt(D,runden){const {p,q,P,V,n,h,I,druck,KN}=D,g=13/D.k*H*H,t=D.t+=H,MU=[1,...D.MU.map(a=>1-ein(a[0],a[1],t))],zaeh=.996;
 for(let i=0;i<n*3;i++){const a=p[i];p[i]+=(a-q[i])*zaeh-(i%3===1?g:0);q[i]=a;}
 if(!D.zwei)rollen(D,g);
 druck.fill(0);
 for(let r=0;r<runden;r++){
  for(let j=0;j<V.length;j++){const c=V[j],mu=c[5]?MU[c[5]]:1;if(mu<.01)continue;const a=c[0]*3,b=c[1]*3,x=p[b]-p[a],y=p[b+1]-p[a+1],z=p[b+2]-p[a+2],l=Math.sqrt(x*x+y*y+z*z)||1e-6,o=l<c[2]?c[2]:l>c[3]?c[3]:l;if(o===l)continue;
   const wa=P[c[0]].m,wb=P[c[1]].m,s=(l-o)/l*c[4]*mu*(c[5]?mu:1)/(wa+wb),A=s*wa,B=s*wb;p[a]+=x*A;p[a+1]+=y*A;p[a+2]+=z*A;p[b]-=x*B;p[b+1]-=y*B;p[b+2]-=z*B;}
  for(let e=0;e<2;e++)for(let j=0;j<KN.length;j++){const K=KN[j],a=I[K[0]+'lr'[e]]*3,b=I[K[1]+'lr'[e]]*3,c=I[K[2]+'lr'[e]]*3,l=K[4]?I.sl*3:I.hl*3,o=K[4]?I.sr*3:I.hr*3;
   L[0]=p[l]-p[o];L[1]=p[l+1]-p[o+1];L[2]=p[l+2]-p[o+2];const dx=p[c]-p[a],dy=p[c+1]-p[a+1],dz=p[c+2]-p[a+2];let nx=L[1]*dz-L[2]*dy,ny=L[2]*dx-L[0]*dz,nz=L[0]*dy-L[1]*dx;const nl=Math.hypot(nx,ny,nz);if(nl<1e-5)continue;const s=K[3]/nl;nx*=s;ny*=s;nz*=s;
   const w=(p[b]-(p[a]+p[c])/2)*nx+(p[b+1]-(p[a+1]+p[c+1])/2)*ny+(p[b+2]-(p[a+2]+p[c+2])/2)*nz;if(w<0){const u=-w*.5;p[b]+=nx*u;p[b+1]+=ny*u;p[b+2]+=nz*u;p[a]-=nx*u*.25;p[a+1]-=ny*u*.25;p[a+2]-=nz*u*.25;p[c]-=nx*u*.75;p[c+1]-=ny*u*.75;p[c+2]-=nz*u*.75;}}
  for(let i=0;i<n;i++){const u=h[i]-p[i*3+1];if(u>0){p[i*3+1]=h[i];druck[i]+=u;}}}
 // Reibung am Boden, Aufprall ohne Nachfedern
 let tempo=0;for(let i=0;i<n;i++){const j=i*3;let dx=p[j]-q[j],dy=p[j+1]-q[j+1],dz=p[j+2]-q[j+2];if(druck[i]>0){if(dy>0&&dy<g*6){q[j+1]=p[j+1];dy=0;}const l=Math.hypot(dx,dz),f=l<1e-9?0:Math.min(1,(druck[i]*.5+.0005)/l);q[j]+=dx*f;q[j+2]+=dz*f;dx*=1-f;dz*=1-f;}
  // Wände
  const gx=D.X+p[j]*D.k,gz=D.Z+p[j+2]*D.k;if(P[i].m<.5&&wand(gx,gz)&&!wand(D.X+(p[j]-dx)*D.k,D.Z+(p[j+2]-dz)*D.k)){p[j]=q[j]=p[j]-dx;p[j+2]=q[j+2]=p[j+2]-dz;}
  tempo=Math.max(tempo,Math.abs(dx)+Math.abs(dy)+Math.abs(dz));}
 // Gewebe dämpft: Nachbarn gleichen ihr Tempo an
 for(let j=0;j<V.length;j++){const c=V[j];if(c[5]||c[2]!==c[3])continue;const a=c[0]*3,b=c[1]*3;for(let i=0;i<3;i++){const d=((p[b+i]-q[b+i])-(p[a+i]-q[a+i]))*.03;q[a+i]-=d;q[b+i]+=d;}}
 D.ruhe=tempo<.0012?D.ruhe+H:0;}
const wand=(x,z)=>G.isSolidT(G.tileAt(Math.floor(x),Math.floor(z)));
G.puppeTick=function(D,dt){if(D.schlaf)return;D.rest=Math.min(D.rest+dt,H*6);boeden(D);const r=G.settings.quality==='low'||G.leichen.length>5?4:7;while(D.rest>=H){schritt(D,r);D.rest-=H;}D.neu=1;
 const p=D.p,I=D.I,c=D.c,h=D.h;if(!D.auf&&(D.druck&&(D.druck[I.b]>0||D.druck[I.sl]>0||D.druck[I.sr]>0))){D.auf=1;if(c.aufprall)c.aufprall();}
 let mx=0,mz=0;for(const m of ['n','t','b','g']){mx+=p[I[m]*3]/4;mz+=p[I[m]*3+2]/4;}c.x=(D.X+mx*D.k)*TILE;c.y=(D.Z+mz*D.k)*TILE;
 if(D.ruhe>.2)D.schlaf=1;};
// ---------- Aus den Punkten wieder Knochen machen ----------
// Jeder Knochen bekommt die Bewegung seit dem Tod: starr mit Schulter- oder Beckenrahmen, Glieder zusätzlich in Richtung ihres Punktepaars geschwenkt
const kreuz=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],norm=a=>{const l=Math.hypot(a[0],a[1],a[2])||1;return[a[0]/l,a[1]/l,a[2]/l];};
const kreuzung=(a,b)=>{const x=norm(a),z=norm(kreuz(x,b));return[x,kreuz(z,x),z];};
const mal=(a,b)=>{const o=new Array(9);for(let i=0;i<3;i++)for(let j=0;j<3;j++)o[i*3+j]=a[i*3]*b[j]+a[i*3+1]*b[3+j]+a[i*3+2]*b[6+j];return o;},mv=(a,v)=>[a[0]*v[0]+a[1]*v[1]+a[2]*v[2],a[3]*v[0]+a[4]*v[1]+a[5]*v[2],a[6]*v[0]+a[7]*v[1]+a[8]*v[2]];
const schwenk=(a,b)=>{const v=kreuz(a,b),c=a[0]*b[0]+a[1]*b[1]+a[2]*b[2],k=1/Math.max(1e-4,1+c);return[v[0]*v[0]*k+c,v[0]*v[1]*k-v[2],v[0]*v[2]*k+v[1],v[1]*v[0]*k+v[2],v[1]*v[1]*k+c,v[1]*v[2]*k-v[0],v[2]*v[0]*k-v[1],v[2]*v[1]*k+v[0],v[2]*v[2]*k+c];};
function lagen(D){D.neu=0;const {p,p0,I,k}=D,B=D.D,pt=(A,i)=>[A[i],A[i+1],A[i+2]],ab=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],lage=(R,o,o0)=>{const v=mv(R,o0);return{R,t:[(o[0]-v[0])*k,(o[1]-v[1])*k,(o[2]-v[2])*k]};};
 const rahmen=(l,r,a,b)=>{const L=I[l]*3,r_=I[r]*3,a_=I[a]*3,b_=I[b]*3,F=kreuzung(ab(pt(p,L),pt(p,r_)),ab(pt(p,a_),pt(p,b_))),E=kreuzung(ab(pt(p0,L),pt(p0,r_)),ab(pt(p0,a_),pt(p0,b_))),R=[];for(let i=0;i<3;i++)for(let j=0;j<3;j++)R[i*3+j]=F[0][i]*E[0][j]+F[1][i]*E[1][j]+F[2][i]*E[2][j];const mi=A=>[(A[L]+A[r_])/2,(A[L+1]+A[r_+1])/2,(A[L+2]+A[r_+2])/2];return lage(R,mi(p),mi(p0));};
 B.body=rahmen('sl','sr','n','b');B.hips=rahmen('hl','hr','t','g');
 for(const q of D.kette){if(q.f){const e=B[q.f[2]],a=norm(mv(e.R,ab(pt(p0,q.f[1]),pt(p0,q.f[0])))),b=norm(ab(pt(p,q.f[1]),pt(p,q.f[0])));B[q.nm]=lage(mal(schwenk(a,b),e.R),pt(p,q.f[0]),pt(p0,q.f[0]));}else if(q.an)B[q.nm]=B[q.an]||B.body;}}
// Knochen für die Zeichnung, zurückgerechnet in die Lage W, mit der gezeichnet wird. O wird überschrieben
G.puppeKnochen=(D,O,W)=>{if(D.neu)lagen(D);const A=D.A,s=1/(W[0]*W[0]+W[1]*W[1]+W[2]*W[2]),dx=D.X-W[12],dy=D.Y-W[13],dz=D.Z-W[14];for(const q of D.kette){const B=D.D[q.nm],R=B.R,t=B.t,i=q.i*12;for(let c=0;c<4;c++){const a=A[i+c],b=A[i+4+c],d=A[i+8+c],e=c===3?1:0,x=R[0]*a+R[1]*b+R[2]*d+e*(t[0]+dx),y=R[3]*a+R[4]*b+R[5]*d+e*(t[1]+dy),z=R[6]*a+R[7]*b+R[8]*d+e*(t[2]+dz);for(let r=0;r<3;r++)O[i+r*4+c]=(W[r*4]*x+W[r*4+1]*y+W[r*4+2]*z)*s;}}return O;};
})();
