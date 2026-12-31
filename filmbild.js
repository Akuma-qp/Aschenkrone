// filmbild.js: gerechnete Filmbilder für Intro und Enden (bilder/intro_NAME.webp, gebaut mit werkzeuge/blender/szenen.py und stimmung.py).
// Zu jedem Bild gehört eine kleine Tiefenkarte (intro_NAME_t.webp, hell = nah). Damit verschiebt ein kleiner Shader nahe und ferne
// Teile unterschiedlich, das ergibt eine echte Kamerafahrt. Darüber liegen ziehender Dunst, flackerndes Licht und Funken.
// F.zeichne(...) gibt false zurück, wenn das Bild (noch) fehlt; dann malt ui.js die alten Zeichnungen (auch in der 2D-Ansicht).
'use strict';
window.AKFILM=function(G){
// f = Kamerafahrt [seitlich, hoch, hinein], h = Bildmitte im Hochformat [Anfang, Ende], m = Schärfeebene (bleibt stehen),
// d = Dunst [Menge, r, g, b], ganz = auch im Hochformat bis unten, l = Flackern heller warmer Stellen, p = Teilchen [Art, Anzahl]
const S={
 menu:{f:[.022,-.004,.05],h:[.12,.60],m:.35,d:[.16,1,.78,.66],l:.05,p:['glut',22],ganz:1},
 night:{f:[0.019,-0.007,.07],h:[.44,.52],m:.55,d:[.20,1,.55,.35],l:.16,p:['glut',46]},
 crown:{f:[0,0.008,.09],h:[.5,.5],m:.45,d:[.16,1,.62,.38],l:.14,p:['glut',34]},
 curse:{f:[-0.019,0.003,.06],h:[.62,.46],m:.5,d:[.24,.85,.35,.28],l:.10,p:['asche',40]},
 battle:{f:[0.021,0.003,.07],h:[.36,.52],m:.5,d:[.22,1,.62,.40],l:.18,p:['glut',70]},
 valhalla:{f:[0,0.013,.08],h:[.42,.51],m:.45,d:[.22,1,.88,.70],l:.05,p:['staub',40]},
 raid:{f:[-0.017,-0.008,.07],h:[.40,.52],m:.5,d:[.16,1,.55,.34],l:.18,p:['glut',60]},
 dawn:{f:[0.016,0.004,.05],h:[.40,.50],m:.6,d:[.26,1,.86,.66],l:.03,p:['staub',36]},
 speicher:{f:[0.015,-0.004,.05],h:[.30,.60],m:.55,d:[.14,.62,.70,1],l:.10,p:['staub',18]},
 voegel:{f:[-0.012,-0.006,.07],h:[.62,.52],m:.5,d:[.18,1,.60,.38],l:.12,p:['asche',14]},
 reiter:{f:[0.018,0.006,.07],h:[.36,.54],m:.55,d:[.18,1,.58,.36],l:.14,p:['glut',56]},
 fluss:{f:[0,-0.004,.05],h:[.40,.62],m:.45,d:[.18,1,.56,.36],l:.20,p:['glut',40]},
 morgen:{f:[0.014,0.004,.05],h:[.42,.50],m:.6,d:[.24,1,.86,.66],l:.03,p:['staub',30]},
 seals:{f:[0,0.003,.08],h:[.24,.76],m:.55,d:[.20,.65,.72,1],l:.08,p:['staub',26]},
 gallows:{f:[0.016,0,.05],h:[.42,.58],m:.5,d:[.34,.68,.76,1],l:.12,p:['nebel',0]},
 ravencity:{f:[0,-0.007,.08],h:[.46,.50],m:.55,d:[.26,.70,.62,.92],l:.10,p:['nebel',0]},
 oasis:{f:[-0.017,0.004,.05],h:[.48,.40],m:.55,d:[.12,1,.84,.62],l:.03,p:['staub',34]},
 sandcity:{f:[0.015,0.004,.05],h:[.46,.54],m:.5,d:[.08,1,.92,.78],l:.02,p:['staub',30]},
 gates:{f:[0,0.01,.10],h:[.5,.5],m:.5,d:[.22,1,.86,.66],l:.06,p:['staub',44]},
 victory:{f:[0.016,0.006,.06],h:[.48,.50],m:.6,d:[.18,1,.90,.70],l:.05,p:['staub',60]}};
const VER=((document.querySelector('script[src*="filmbild.js"]')||{}).src||'').replace(/^[^?]*/,'');
const B={};let cv=null,gl=null,P=null,U={},buf=null,aus=false;
const lade1=u=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>no(new Error(u));i.src=u;});
function lade(n){if(!S[n]||B[n]&&!B[n].fehl)return;const b=B[n]={ok:false,fehl:false,t:null};Promise.all([lade1('./bilder/intro_'+n+'.webp'+VER),lade1('./bilder/intro_'+n+'_t.webp'+VER)]).then(q=>{b.i=q;b.ok=true;}).catch(()=>{b.fehl=true;});}
const VS='attribute vec2 a;varying vec2 v;void main(){v=a*.5+.5;gl_Position=vec4(a,0.,1.);}';
const FS='precision highp float;varying vec2 v;uniform sampler2D B,T;uniform vec4 A;uniform vec3 K;uniform float M,Z,L;uniform vec4 D;'+
 'float h(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}'+
 'float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}'+
 'float w(vec2 p){return n(p)*.55+n(p*2.1+7.)*.3+n(p*4.3+3.)*.15;}'+
 // Bildausschnitt, dann in vier Schritten die Stelle suchen, die nach der Kamerabewegung hier zu sehen ist
 'void main(){vec2 u=vec2(A.x+(v.x-.5)*A.z,A.y+(.5-v.y)*A.w),q=u;float t=0.;for(int i=0;i<4;i++){t=texture2D(T,q).r-M;q=vec2(.5)+(u-.5)*(1.-K.z*(1.+t))-K.xy*t;q=clamp(q,vec2(.001),vec2(.999));}'+
 'vec3 c=texture2D(B,q).rgb;float hell=max(c.r,max(c.g,c.b)),warm=smoothstep(.45,.95,hell)*smoothstep(.02,.25,c.r-c.b);'+
 'c*=1.+L*warm*(n(vec2(Z*5.,q.x*6.))*1.3+n(vec2(Z*11.,q.y*5.+4.))*.7-1.);'+
 'float fern=1.-clamp((t+M)*1.5,0.,1.),r=w(vec2(q.x*3.2-Z*.035,q.y*6.+Z*.012))*w(vec2(q.x*2.1+Z*.022+5.,q.y*4.5));float tief=smoothstep(.15,.75,q.y);'+
 'c+=D.gba*D.r*(r-.18)*(.25+.75*fern)*(.25+.75*tief)*(.35+c);gl_FragColor=vec4(c,1.);}';
function init(){if(cv||aus)return;try{cv=document.createElement('canvas');gl=cv.getContext('webgl',{alpha:false,antialias:false,depth:false,preserveDrawingBuffer:false});if(!gl)throw new Error('kein WebGL');
  const ich=cv;cv.addEventListener('webglcontextlost',e=>{e.preventDefault();if(cv===ich)weg();});
  const mk=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(o));return o;};P=gl.createProgram();gl.attachShader(P,mk(gl.VERTEX_SHADER,VS));gl.attachShader(P,mk(gl.FRAGMENT_SHADER,FS));gl.bindAttribLocation(P,0,'a');gl.linkProgram(P);if(!gl.getProgramParameter(P,gl.LINK_STATUS))throw new Error('Shader');
  gl.useProgram(P);for(const k of ['B','T','A','K','M','Z','L','D'])U[k]=gl.getUniformLocation(P,k);gl.uniform1i(U.B,0);gl.uniform1i(U.T,1);buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
 }catch(e){console.warn('Filmbild ohne Tiefe',e&&e.message);aus=true;cv=null;gl=null;}}
function weg(){for(const k in B)B[k].t=null;cv=null;gl=null;P=null;}
function tex(b){if(b.t)return b.t;for(const k in B)if(B[k].t&&B[k]!==b){B[k].t.forEach(t=>gl.deleteTexture(t));B[k].t=null;}
 b.t=b.i.map((i,k)=>{const t=gl.createTexture();gl.activeTexture(gl.TEXTURE0+k);gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,i);for(const [a,w] of [[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,a,w);return t;});return b.t;}
// weiche Lichtpunkte, einmal vorgemalt
const SP={};function punkt(c){if(SP[c])return SP[c];const q=document.createElement('canvas');q.width=q.height=32;const g=q.getContext('2d'),r=g.createRadialGradient(16,16,0,16,16,16);r.addColorStop(0,`rgba(${c},1)`);r.addColorStop(.25,`rgba(${c},.55)`);r.addColorStop(1,`rgba(${c},0)`);g.fillStyle=r;g.fillRect(0,0,32,32);return SP[c]=q;}
const h2=(i,k)=>{const s=Math.sin(i*127.1+k*311.7)*43758.5453;return s-Math.floor(s);};
function teilchen(g,w,h,t,art,n){if(!n)return;const m=Math.min(w,h);n=Math.round(n*Math.min(1,.45+w/1500));g.save();if(art!=='asche')g.globalCompositeOperation='lighter';
 for(let i=0;i<n;i++){const nah=h2(i,3),k=.35+nah*nah*1.6;
  if(art==='glut'){const u=(t*(.045+.06*h2(i,1))*k+h2(i,2))%1,x=((h2(i,4)+Math.sin(t*.7*k+i)*.02+u*.10*(h2(i,5)-.3))%1)*w,y=h*(1.04-u*1.1),s=m*.0075*k*(1.15-u);g.globalAlpha=Math.min(1,u*8)*(1-u)*(.55+.45*Math.sin(t*9*h2(i,6)+i));const l=1+2*Math.abs(Math.sin(t*2+i));g.drawImage(punkt(h2(i,7)<.4?'255,190,90':'255,110,35'),x-s,y-s*l,s*2,s*2*l);}
  else if(art==='asche'){const u=(t*(.02+.03*h2(i,1))*k+h2(i,2))%1,x=((h2(i,4)+Math.sin(t*.5+i)*.03+u*.2)%1)*w,y=h*(u*1.1-.05),s=m*.0022*k+.6;g.globalAlpha=.55*Math.sin(u*Math.PI);g.fillStyle=h2(i,7)<.25?'#ff5a30':'#1c1214';g.beginPath();g.ellipse(x,y,s*1.5,s*(.4+.6*Math.abs(Math.sin(t*2+i))),i+t,0,7);g.fill();}
  else{const u=(t*(.012+.012*h2(i,1))+h2(i,2))%1,x=((h2(i,4)+Math.sin(t*.22+i*2)*.035+u*.08)%1)*w,y=h*((h2(i,5)+Math.cos(t*.17+i)*.03+1-u*.16)%1)*.92,s=m*.006*k;g.globalAlpha=Math.sin(u*Math.PI)*(.18+.34*Math.abs(Math.sin(t*.8*h2(i,6)+i)));g.drawImage(punkt('255,226,170'),x-s,y-s,s*2,s*2);}}
 g.restore();}
const F={
 hat:n=>!!S[n],bereit:n=>!!(B[n]&&B[n].ok),fehlt:n=>!S[n]||!!(B[n]&&B[n].fehl),
 lade:L=>L.forEach(lade),
 // g = Zeichenfläche, w/h = Größe in CSS-Pixeln, dpr = Pixeldichte, t = Zeit in der Szene, dauer = geschätzte Lesezeit
 zeichne(g,w,h,dpr,n,t,dauer){const b=B[n],s=S[n];if(!b||!b.ok)return false;init();const u=Math.min(1,t/Math.max(6,dauer)),e=u*(2-u)*.92+.08*Math.min(1,t/60),[bi]=b.i,IW=bi.naturalWidth,IH=bi.naturalHeight,hoch=w/h<.95,voll=!hoch||s.ganz;
  // Hochformat: Bild füllt den oberen Teil, die Kamera schwenkt darüber, unten bleibt Platz für den Text
  const H=voll?h:Math.round(h*.74),asp=w/H,ia=IW/IH,vh=asp>ia?ia/asp:1,vw=asp>ia?1:asp/ia,ru=1.035,cx=hoch?s.h[0]+(s.h[1]-s.h[0])*e:.5,ax=Math.max(vw/2/ru,Math.min(1-vw/2/ru,cx)),ay=asp>ia?.46:.5;g.fillStyle='#000';g.fillRect(0,0,w,h);
  const f=[s.f[0]*(e*2-1)+Math.sin(t*.31)*.0022,s.f[1]*(e*2-1)+Math.cos(t*.24)*.0018,s.f[2]*e];
  if(gl){const T=tex(b),k=Math.min(1,1600/(w*dpr)),W=Math.max(2,Math.round(w*dpr*k)),HH=Math.max(2,Math.round(H*dpr*k));if(cv.width!==W||cv.height!==HH){cv.width=W;cv.height=HH;}gl.viewport(0,0,W,HH);gl.useProgram(P);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,T[0]);gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,T[1]);
   gl.uniform4f(U.A,ax,ay,vw/ru,vh/ru);gl.uniform3f(U.K,f[0],f[1],f[2]);gl.uniform1f(U.M,s.m);gl.uniform1f(U.Z,t);gl.uniform1f(U.L,s.l);gl.uniform4fv(U.D,s.d);gl.drawArrays(gl.TRIANGLES,0,3);g.drawImage(cv,0,0,w,H);}
  else{const z=1/(ru*(1+f[2]*.7)),sw=vw*z*IW,sh=vh*z*IH;g.drawImage(bi,Math.max(0,Math.min(IW-sw,ax*IW-sw/2-f[0]*IW*.4)),Math.max(0,Math.min(IH-sh,ay*IH-sh/2)),sw,sh,0,0,w,H);}
  teilchen(g,w,H,t,s.p[0],s.p[1]);
  if(!hoch&&!s.ganz){const v=g.createLinearGradient(0,h*.52,0,h);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(.6,'rgba(0,0,0,.42)');v.addColorStop(1,'rgba(0,0,0,.6)');g.fillStyle=v;g.fillRect(0,h*.52,w,h*.48);}
  if(!voll){const v=g.createLinearGradient(0,H*.80,0,H);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,'#000');g.fillStyle=v;g.fillRect(0,H*.80,w,H*.2+1);}
  return true;},
 // nach dem Film: Speicher der Grafikkarte freigeben
 ende(){if(gl){for(const k in B)if(B[k].t){B[k].t.forEach(t=>gl.deleteTexture(t));B[k].t=null;}const x=gl.getExtension('WEBGL_lose_context');cv=null;const g0=gl;gl=null;P=null;if(x)try{x.loseContext();}catch(e){}}for(const k in B)if(B[k].ok)delete B[k];}};
return F;};
