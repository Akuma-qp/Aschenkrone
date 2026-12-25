// land3d.js: Berge, Klippen und Felskanten als zusammenhängendes Gebirge statt einzelner Säulen.
// Aus den Klippenfeldern der Karte entsteht je Geländestück ein Höhennetz mit Stufen, Bruchkanten und Schnee, Moos oder Sand auf den flachen Stellen.
// Oberfläche: modelle/land_fels_f.webp / _n.webp (kachelbar, gebaut mit werkzeuge/blender/land_tex.py), von drei Seiten aufgelegt, damit nichts verzerrt.
// Aufruf: M.fels(mb.bau,tx,ty,'klippe'|'kante'); false = Modelle fehlen oder "Niedrig", dann zeichnet r3d.js die alte Form. Hängt sich wie aussen3d.js an M.bauNew/bauEnd/bauDraw/bauFree.
'use strict';
window.AKLAND=function(M,api){const {G}=api,T=G.T;let gl=null,im=null,gt=null,PR={},Q=[];const SZ=28;
const VER=((document.querySelector('script[src*="land3d.js"]')||{}).src||'').replace(/^[^?]*/,'');
const {initGL,load,flush,bauNew,bauEnd,bauDraw,bauFree}=M;const img=u=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>no(new Error(u));i.src=u;});
let lad=null;const an=()=>!!(im&&gl&&api.q()>0);
M.initGL=g=>{gl=g;gt=null;PR={};initGL(g);};
M.load=()=>{lad=lad||Promise.all(['f','n'].map(k=>img('./modelle/land_fels_'+k+'.webp'+VER))).then(async a=>{const v=[];if(gl&&api.R.hochladen&&await api.R.hochladen(a,(b,k)=>{v[k]=textur(b,k);}))gt=v;im=a;M.ok.land=true;if(api.R.erneuern)api.R.erneuern();}).catch(e=>console.warn('Modell fehlt: land_fels',e&&e.message));return Promise.all([load(),lad]);};

// ---------- Form ----------
const hs=(a,b,c)=>{const s=Math.sin(a*127.1+b*311.7+c*74.7)*43758.5453;return s-Math.floor(s);},cl=(v,a,b)=>v<a?a:v>b?b:v,ss=(a,b,x)=>{x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);},mix=(a,b,t)=>a+(b-a)*t;
const vn=(x,z,k)=>{const i=Math.floor(x),j=Math.floor(z);let u=x-i,v=z-j;u=u*u*(3-2*u);v=v*v*(3-2*v);return mix(mix(hs(i,j,k),hs(i+1,j,k),u),mix(hs(i,j+1,k),hs(i+1,j+1,k),u),v);};
// Schollen: jede Zelle ist eine eigene gekippte Fläche, das gibt klare Bruchkanten
const scholle=(x,z,k)=>{const i=Math.floor(x),j=Math.floor(z);let d=9,w=0;for(let b=-1;b<2;b++)for(let a=-1;a<2;a++){const p=i+a+.15+.7*hs(i+a,j+b,k),q=j+b+.15+.7*hs(i+a,j+b,k+1),e=(x-p)*(x-p)+(z-q)*(z-q);if(e<d){d=e;w=hs(i+a,j+b,k+2)+(x-p)*(hs(i+a,j+b,k+3)-.5)*1.1+(z-q)*(hs(i+a,j+b,k+4)-.5)*1.1;}}return w;};
const TK=(x,y)=>{const t=G.tileAt(x,y);return t===T.CLIFF?1:t===T.LEDGE?2:0;};
// Abstand eines Klippenfeldes zum Rand in Feldern (1 bis 4): im Inneren wird das Gebirge höher
const tief=new Map();function tiefe(x,y){const k=x*4096+y;let v=tief.get(k);if(v===undefined){v=4;for(let r=1;r<4&&v===4;r++)for(let a=-r;a<=r;a++)if(!TK(x+a,y-r)||!TK(x+a,y+r)||!TK(x-r,y+a)||!TK(x+r,y+a)){v=r;break;}if(tief.size>60000)tief.clear();tief.set(k,v);}return v;}
const FARBE={ash:[.27,.225,.22],desert:[.70,.545,.39],waste:[.52,.455,.39],dark:[.42,.41,.38],peaks:[.50,.51,.54],winter:[.53,.55,.60],swamp:[.42,.44,.37],mist:[.46,.45,.52]},NORM=[.53,.515,.48];
// Auflage auf flachen Stellen: Farbe und Menge
const OBEN={peaks:[.88,.91,.96,1],winter:[.88,.91,.96,1],desert:[.80,.66,.42,.62],ash:[.13,.11,.11,.45],waste:[.56,.48,.36,.45],dark:[.19,.25,.13,.55],swamp:[.20,.28,.13,.75],mist:[.27,.24,.31,.5]},GRUEN=[.27,.36,.15,.62];
// art 1 Klippe, 2 begehbare Kante (Oberseite bleibt auf .70)
function hoehe(L,x,z){const wx=x+(vn(x*1.7,z*1.7,5)-.5)*.42,wz=z+(vn(x*1.7,z*1.7,6)-.5)*.42,i=Math.floor(wx),j=Math.floor(wz);let s=0,w=0,H=0,k2=0,dm=0;
 for(let b=-1;b<2;b++)for(let a=-1;a<2;a++){const dx=wx-(i+a+.5),dz=wz-(j+b+.5),g=Math.max(0,1.44-dx*dx-dz*dz),q=g*g,t=TK(i+a,j+b);w+=q;if(t){s+=q;if(t===2)k2+=q;else{H+=q*((G.biome(i+a,j+b)==='peaks'?1.9:1.45)+hs(i+a,j+b,3)*.9);dm+=q*tiefe(i+a,j+b);}}}
 if(!s)return 0;const f=s/w,ka=k2/s;let o=0;if(ka<1){const kl=s-k2;H/=kl;dm/=kl;H+=(dm-1)*.62*(.55+.9*vn(x*.23,z*.23,8));const rn=ss(.42,.85,f);H*=.86+.36*(scholle(x*.62,z*.62,20)-.1)*(.45+.55*rn);H+=(scholle(x*1.55,z*1.55,30)-.5)*(.22+.42*rn);
  // Stufen: Absätze mit steiler Wand dazwischen
  const st=.62+.25*vn(x*.3,z*.3,9),u=H/st,n=Math.floor(u),r=u-n;H=(n+mix(r,ss(.30,.78,r),.72))*st;o=Math.max(.5,H)*ss(.36,.62,f+.10*(vn(x*3.1,z*3.1,10)-.5));}
 if(ka>0){const e=ss(.34,.52,f+.08*(vn(x*2.6,z*2.6,11)-.5));const y=.66*e+(e>.98?.03*scholle(x*1.2,z*1.2,40):0);o=mix(o,y,ka);}return o;}
function netz(o,n){const L=o.fl,H=M.landH;let x0=1e9,z0=1e9,x1=-1e9,z1=-1e9;for(const [x,z] of L){x0=Math.min(x0,x);z0=Math.min(z0,z);x1=Math.max(x1,x);z1=Math.max(z1,z);}
 // Jedes Geländestück zeichnet nur seine eigenen 16x16 Felder, der Fuß darf ins Nachbarfeld laufen
 const cx=o.cx,cz=o.cz;x0=Math.max(cx,x0-1);z0=Math.max(cz,z0-1);x1=Math.min(cx+15,x1+1);z1=Math.min(cz+15,z1+1);
 const w=(x1-x0+1)*n+1,d=(z1-z0+1)*n+1,W=w+2,h=new Float32Array(W*(d+2)),gy=new Float32Array(W*(d+2)),nah=new Set();for(let z=z0-1;z<=z1+1;z++)for(let x=x0-1;x<=x1+1;x++){let t=0;for(let b=-1;b<2&&!t;b++)for(let a=-1;a<2;a++)if(TK(x+a,z+b)){t=1;break;}if(t)nah.add(x*4096+z);}
 const ht=(x,z)=>{const i=Math.floor(x),j=Math.floor(z),u=x-i,v=z-j;return mix(mix(H(i,j),H(i+1,j),u),mix(H(i,j+1),H(i+1,j+1),u),v);};
 for(let j=0;j<d+2;j++)for(let i=0;i<W;i++){const x=x0+(i-1)/n,z=z0+(j-1)/n,k=j*W+i,a=Math.floor(x),b=Math.floor(z);if(nah.has(a*4096+b)||nah.has((a-(x===a?1:0))*4096+b)||nah.has(a*4096+b-(z===b?1:0))){h[k]=hoehe(L,x,z);gy[k]=ht(x,z);}}
 // Nur Flächen, an denen Fels ist
 const id=new Int32Array(w*d).fill(-1),P=[],I=[];let v=0;const ev=(i,j)=>{const q=j*w+i;if(id[q]<0){id[q]=v++;P.push([i,j]);}return id[q];},hh=(i,j)=>h[(j+1)*W+i+1];
 for(let j=0;j<d-1;j++)for(let i=0;i<w-1;i++){const a=hh(i,j),b=hh(i+1,j),c=hh(i,j+1),e=hh(i+1,j+1);if(Math.max(a,b,c,e)<.03)continue;const p=ev(i,j),q=ev(i+1,j),r=ev(i,j+1),s=ev(i+1,j+1);if(Math.abs(a-e)<Math.abs(b-c))I.push(p,r,s,p,s,q);else I.push(p,r,q,q,r,s);}
 if(!v)return null;const buf=new ArrayBuffer(v*SZ),f=new Float32Array(buf),i8=new Int8Array(buf),u8=new Uint8Array(buf);
 P.forEach(([i,j],m)=>{const k=(j+1)*W+i+1,x=x0+i/n,z=z0+j/n,y=h[k];let gx=(gy[k+1]+h[k+1]-gy[k-1]-h[k-1])*n/2,gz=(gy[k+W]+h[k+W]-gy[k-W]-h[k-W])*n/2;const l=Math.hypot(gx,gz,1),nx=-gx/l,ny=1/l,nz=-gz/l;
  // Wände leicht nach außen und innen versetzen: Schichten statt glatter Rampe
  const st=(1-ny)*(vn(y*2.7+x*.35,z*.35+y,12)-.5)*.34*(y>.05?1:0),o4=m*SZ,q=m*7;f[q]=x+nx*st;f[q+1]=gy[k]+(y<.02?-.14:y);f[q+2]=z+nz*st;i8[o4+12]=nx*127;i8[o4+13]=ny*127;i8[o4+14]=nz*127;
  let s=0;for(const [a,b] of [[1,0],[-1,0],[0,1],[0,-1]]){const ii=cl(i+1+a*(n>2?2:1),0,W-1),jj=cl(j+1+b*(n>2?2:1),0,d+1);s+=cl(h[jj*W+ii]-y,-.5,1.6);}
  const ao=cl(.92-s*.17,.30,1)*(.66+.34*ss(0,.7,y));const bi=G.biome(Math.floor(x),Math.floor(z)),F=G.MOR&&bi!=='peaks'&&bi!=='winter'?(FARBE[bi]||NORM).map(c=>c*.82):FARBE[bi]||NORM,O=OBEN[bi]||GRUEN,t=.90+.2*vn(x*.4,z*.4,13);
  for(let c=0;c<3;c++){u8[o4+16+c]=cl(F[c]*t*220,0,255);u8[o4+20+c]=cl(O[c]*200,0,255);}u8[o4+19]=ao*255;u8[o4+23]=O[3]*255;u8[o4+24]=bi==='peaks'||bi==='winter'?255:0;});
 const ix=v<65536?new Uint16Array(I):null;if(!ix)return null;const e={v:gl.createBuffer(),i:gl.createBuffer(),n:I.length};gl.bindBuffer(gl.ARRAY_BUFFER,e.v);gl.bufferData(gl.ARRAY_BUFFER,buf,gl.STATIC_DRAW);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,e.i);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,ix,gl.STATIC_DRAW);return e;}
const weg=e=>{if(e&&gl){gl.deleteBuffer(e.v);gl.deleteBuffer(e.i);}};
M.bauNew=nah=>{const o=bauNew(nah);if(o){o.fl=[];o.fnah=nah;}return o;};
// Zu Beginn eines Geländestücks (16x16 Felder ab x,y): auch Felsen des Nachbarstücks beachten, deren Fuß herüberragt
M.felsAnfang=(o,x,y)=>{if(!o||!o.fl||!an())return;o.cx=x;o.cz=y;for(let i=-1;i<=16;i++)for(const [a,b] of [[x+i,y-1],[x+i,y+16],[x-1,y+i],[x+16,y+i]])if(TK(a,b))o.fl.push([a,b]);};
M.fels=(o,x,y)=>{if(!o||!o.fl||!an())return false;o.fl.push([x,y]);return true;};
M.bauEnd=o=>{const l=bauEnd(o);if(!o||!o.fl||!o.fl.length)return l;const hoch=api.q()>1,a=netz(o,o.fnah?hoch?5:4:2);return a?{land:a,fern:o.fnah?netz(o,2):null,b:l}:l;};
M.bauDraw=(l,mat,fern)=>{if(l&&l.land){Q.push(fern&&l.fern||l.land);if(l.b)bauDraw(l.b,mat,fern);}else bauDraw(l,mat,fern);};
M.bauFree=l=>{if(l&&l.land){weg(l.land);weg(l.fern);bauFree(l.b);}else bauFree(l);};

// ---------- Zeichnen ----------
const VS='attribute vec3 aP;attribute vec3 aN;attribute vec4 aC;attribute vec4 aO;attribute vec4 aX;uniform mat4 uVP;uniform mat4 uSVP;varying vec3 vC;varying vec3 vN;varying vec3 vW;varying float vM;varying vec4 vS;varying vec3 vL;varying vec3 vLN;varying float vA;varying vec4 vO;void main(){vW=aP;vN=aN;vLN=aN;vL=vec3(aX.x);vM=0.0;vC=aC.rgb*1.159;vA=aC.a;vO=vec4(aO.rgb*1.275,aO.a);vS=uSVP*vec4(aP,1.0);gl_Position=uVP*vec4(aP,1.0);}';
const VSH='attribute vec3 aP;uniform mat4 uSVP;void main(){gl_Position=uSVP*vec4(aP,1.0);}';
const FSB='varying float vA;varying vec4 vO;uniform sampler2D uMF;uniform sampler2D uMN;void main(){vec3 V=normalize(uCam-vW),gem=vec3(0.0);float m=7.0,a=1.0,wrap=0.0,gs=0.02,gx=12.0,rg=0.0,d=distance(vW,uCam);vec3 col,alb=vC;'+
 'if(uCut.z>0.0&&vW.y>uCutY){vec2 cq=(gl_FragCoord.xy-uCut.xy)/vec2(uCut.z*1.1,uCut.z*1.4);float cr=dot(cq,cq);if(cr<1.0&&1.0/gl_FragCoord.w<uCut.w){float dth=hs(floor(gl_FragCoord.xy*0.5));if(cr<0.6||dth>(cr-0.6)/0.4)discard;}}'+
 'float sh=uSOn>0.5?shadow():1.0;vec3 n=normalize(vN),g=n,w=pow(abs(n),vec3(5.0));w/=w.x+w.y+w.z;'+
 // drei Seiten, jeweils mit Farbe und Relief
 'vec3 kq=vW*0.31;vec2 u1=vec2(kq.z,-kq.y),u2=vec2(kq.x,-kq.y)+0.37,u3=kq.xz+0.71;vec3 c1=texture2D(uMF,u1).rgb,c2=texture2D(uMF,u2).rgb,c3=texture2D(uMF,u3).rgb,n1=texture2D(uMN,u1).rgb,n2=texture2D(uMN,u2).rgb,n3=texture2D(uMN,u3).rgb;'+
 'vec3 tx=c1*w.x+c2*w.y*0.0+c2*w.z+c3*w.y;float hh=n1.b*w.x+n2.b*w.z+n3.b*w.y;vec2 r1=n1.xy*2.0-1.0,r2=n2.xy*2.0-1.0,r3=n3.xy*2.0-1.0;'+
 'vec3 dn=vec3(0.0,r1.y,r1.x)*w.x+vec3(r2.x,r2.y,0.0)*w.z+vec3(r3.x,0.0,-r3.y)*w.y;n=normalize(n+dn*1.15);'+
 'float gr=vn(vec2(vW.x+vW.z,vW.y*2.0)*0.55)*0.6+vn(vec2(vW.x-vW.z*0.7,vW.y*3.0)*1.7+7.0)*0.4;vec3 l=tx*tx*vC*vC*4.0*(0.70+0.55*gr);'+
 // senkrechte Wasserläufe an Wänden
 'l*=1.0-0.30*(1.0-w.y)*smoothstep(0.55,0.85,vn(vec2((vW.x+vW.z)*2.6,vW.y*0.35)));'+
 // Schnee, Sand oder Moos auf flachen Stellen, in Mulden zuerst
 'float fl=smoothstep(mix(0.62,0.50,vL.x),mix(0.88,0.74,vL.x),g.y*0.75+n.y*0.25+(vn(vW.xz*2.3)-0.5)*0.22-(hh-0.5)*mix(0.30,0.55,1.0-vL.x))*clamp(vO.a+vL.x,0.0,1.0);vec3 ob=vO.rgb*vO.rgb*(0.82+0.30*vn(vW.xz*mix(9.0,1.7,vL.x)));'+
 'l=mix(l,ob,fl);n=normalize(mix(n,g,fl*mix(0.45,0.80,vL.x)));if(vL.x>0.5){wrap=0.22*fl;gs=mix(gs,0.0,fl);}'+
 'l*=mix(0.24,1.0,vA*vA*(3.0-2.0*vA));{';
function prog(q,sh){const k=(sh?'s':'m')+q;if(PR[k]!==undefined)return PR[k];try{let fs;if(sh)fs=api.sfs;else{const F=api.fs(q),i=F.indexOf('void main()'),j=F.indexOf('  float ndl=max(');if(i<0||j<0)throw new Error('Shader');fs=F.slice(0,i)+FSB+F.slice(j);}
 const mk=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(o));return o;},p=gl.createProgram();gl.attachShader(p,mk(gl.VERTEX_SHADER,sh?VSH:VS));gl.attachShader(p,mk(gl.FRAGMENT_SHADER,fs));['aP','aN','aC','aO','aX'].forEach((a,i)=>gl.bindAttribLocation(p,i,a));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(p));
 const n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS),l={};for(let i=0;i<n;i++){const a=gl.getActiveUniform(p,i).name;l[a]=gl.getUniformLocation(p,a);}gl.useProgram(p);for(const [u,t] of [['uSh',1],['uD0',5],['uD1',6],['uMF',7],['uMN',8]])if(l[u])gl.uniform1i(l[u],t);return PR[k]={p,l};}catch(e){console.error('Land-Shader',e);im=null;PR[k]=null;setTimeout(()=>api.R.erneuern&&api.R.erneuern(),0);return null;}}
function textur(i,k){const ex=gl.getExtension('EXT_texture_filter_anisotropic'),t=gl.createTexture();gl.activeTexture(gl.TEXTURE7+k);gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,i);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);if(ex)gl.texParameterf(gl.TEXTURE_2D,ex.TEXTURE_MAX_ANISOTROPY_EXT,api.q()>1?6:3);return t;}
function tex(){return gt=gt||im.map(textur);}
const FMT=[[3,5126,false,0],[3,5120,true,12],[4,5121,true,16],[4,5121,true,20],[4,5121,true,24]];
function setU(l,sh){const uv=api.uv;if(sh){gl.uniformMatrix4fv(l.uSVP,false,uv.uSVPs);return;}for(const k in uv){const x=uv[k],u=l[k];if(!u)continue;if(x.length===16)gl.uniformMatrix4fv(u,false,x);else if(x.length===1)gl.uniform1f(u,x[0]);else if(x.length===2)gl.uniform2fv(u,x);else if(x.length===3)gl.uniform3fv(u,x);else gl.uniform4fv(u,x);}}
function zeichne(sh,cut){const L=Q;Q=[];if(!L.length||!im)return;const P=prog(sh?0:api.q(),sh);if(!P)return;const l=P.l;gl.useProgram(P.p);setU(l,sh);if(!sh){const t=tex();for(let k=0;k<2;k++){gl.activeTexture(gl.TEXTURE7+k);gl.bindTexture(gl.TEXTURE_2D,t[k]);}gl.activeTexture(gl.TEXTURE0);gl.uniform1f(l.uStat,0);gl.uniform1f(l.uE,0);gl.uniform1f(l.uFl,0);gl.uniform4fv(l.uCut,cut?cut.c:[0,0,0,0]);if(cut)gl.uniform1f(l.uCutY,cut.y);}
 gl.disable(gl.CULL_FACE);const na=sh?1:5;for(let i=0;i<5;i++)i<na?gl.enableVertexAttribArray(i):gl.disableVertexAttribArray(i);
 for(const e of L){gl.bindBuffer(gl.ARRAY_BUFFER,e.v);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,e.i);for(let i=0;i<na;i++){const [n,t,z,o]=FMT[i];gl.vertexAttribPointer(i,n,t,z,SZ,o);}gl.drawElements(gl.TRIANGLES,e.n,gl.UNSIGNED_SHORT,0);M.tri+=e.n/3;M.calls++;}
 for(let i=0;i<4;i++)gl.enableVertexAttribArray(i);gl.disableVertexAttribArray(4);gl.useProgram(sh?api.progS():api.progM());}
M.flush=(sh,cut)=>{zeichne(sh,cut);flush(sh,cut);};
};
