// bau3d.js: Häuser, Zäune, Brunnen, Marktstände aus dem Baukasten modelle/bau.bin (gebaut mit werkzeuge/blender/bau_tex.py und bau.py).
// Beim Aufbau eines Geländestücks werden die Teile zu einem einzigen Netz zusammengesetzt, je Stück also ein bis zwei Zeichenaufrufe.
// Teil setzen: M.bau(o,name,x,y,z,{r:Drehung um die Hochachse,s:[sx,sy,sz],f:[Farbe 1,2,3],sch:Scherung (y je x),moos:1}); o kommt aus M.bauNew(nah).
// Ohne Datei oder bei Qualität "Niedrig" liefert bauNew null, dann zeichnet r3d.js die alten einfachen Formen.
'use strict';
window.AKBAU=function(M,api){const {G,C}=api,SZ=28,DN=api.datei||'bau';let gl=null,D=null,gt=null,PR={},Q=[],lad=null;
const VER=((document.querySelector('script[src*="bau3d.js"]')||{}).src||'').replace(/^[^?]*/,'');const an=()=>!!(D&&gl&&api.q()>0);
const img=u=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>no(new Error(u));i.src=u;});
async function laden(){const v=VER;const [b,f,n]=await Promise.all([fetch('./modelle/'+DN+'.bin'+v).then(r=>{if(!r.ok)throw new Error('bau');return r.arrayBuffer();}),img('./modelle/'+DN+'_f.webp'+v),img('./modelle/'+DN+'_n.webp'+v)]);
 const hl=new DataView(b).getUint32(4,true),h=JSON.parse(new TextDecoder().decode(new Uint8Array(b,8,hl))),o=8+hl;const D0={h,i16:new Int16Array(b.slice(o,o+h.v*20)),im:[f,n]};D0.i8=new Int8Array(D0.i16.buffer);D0.u8=new Uint8Array(D0.i16.buffer);D0.u16=new Uint16Array(D0.i16.buffer);D0.ib=new Uint16Array(b.slice(o+h.v*20,o+h.v*20+h.i*2));if(gl&&api.R.hochladen){const v=[],g0=gl;if(await api.R.hochladen([f,n],(x,k)=>v.push(textur(x,k)))&&gl===g0)gt=v;}D=D0;M.ok.bau=true;if(api.R.erneuern)api.R.erneuern();}
const ini=M.initGL,ldn=M.load,fls=M.flush;
M.initGL=g=>{gl=g;gt=null;PR=api.R.geteilt('bau');for(const k in fest)delete fest[k];ini(g);};
M.load=()=>{lad=lad||laden().catch(e=>console.warn('Modell fehlt: '+DN,e&&e.message));return Promise.all([ldn(),lad]);};
// nah = 1: feine Teile, sonst die sparsamen (Teilname + '_1')
// Obere Stockwerke der hohen Häuser: eigenes Netz je Häuserreihe (z), damit sie ganz wegbleiben können, wenn sie die Sicht verdecken
M.bauOben=(o,z)=>{const m=o.oben||(o.oben=new Map());let l=m.get(z);if(!l){m.set(z,l=[]);l.nah=o.nah;}return l;};
M.bauNew=nah=>{if(!an())return null;const o=[];o.nah=nah&&api.q()>1;return o;};
const W1=[1,1,1],HZ=[.80,.66,.52];
// Oberkanten aller gebauten Schornsteine, für den Rauch
const SCHORN=M.schorn=new Map();
M.bau=(o,k,x,y,z,e)=>{const g=D.h.r[k+'_1'],r=(!o.nah||e&&e.grob)&&g||D.h.r[k];if(!r){console.warn('Bauteil fehlt:',k);return;}if(k==='schornstein')SCHORN.set(Math.round(x*4)+','+Math.round(z*4),{x,y:z,h:y+1.15*((e&&e.s&&e.s[1])||1)});o.push([r,x,y,z,e||{},g||r,!o.eins&&M.schneeig&&M.schneeig(x,z)?10:0]);};
// Farbe je Stoff an die Grundhelligkeit der Texturen angleichen (0 matt,1 Holz,2 Glas,3 Metall,4 Licht,5 Dach,6 glasiert,7 Stein)
const HELL=[1.10,1.85,1.4,1.2,1,1.62,1.25,1.12];
// Feine Stücke bekommen zusätzlich ein sparsames Netz (l.grob) für Ferne und Schatten
// bauStueck rechnet mit Pausen (yield), damit ein Dorf mit vielen Teilen kein Bild aufhält, bauEnd in einem Zug. aussen3d.js und land3d.js hängen sich an beide
M.bauStueck=function*(o){if(!o||!o.length)return null;const l=yield*netz(o);if(o.nah&&!o.eins)l.grob=yield*netz(o.map(e=>[e[5],e[1],e[2],e[3],e[4],0,e[6]]));return l;};
const DAT=()=>D,zuEnde=g=>{for(;;){const s=g.next();if(s.done)return s.value;}};
M.bauEnd=o=>zuEnde(M.bauStueck(o));
const netz=function*(o){const out=[],D=DAT();let a=0,pz=0;while(a<o.length){let n=0,m=0,b=a;while(b<o.length&&n+o[b][0][3]<65535){n+=o[b][0][3];m+=o[b][0][1];b++;}
  const buf=new ArrayBuffer(n*SZ),f=new Float32Array(buf),i8=new Int8Array(buf),u8=new Uint8Array(buf),u16=new Uint16Array(buf),ix=new Uint16Array(m);let v=0,q=0;const sc=D.h.s/32767;
  for(let i=a;i<b;i++){const [r,x,y,z,e,,sn]=o[i];if((pz+=r[3])>1500){pz=0;yield;}const c=Math.cos(e.r||0),s=Math.sin(e.r||0),S=e.s==null?1:e.s,sx=S.length?S[0]:S,sy=S.length?S[1]:S,sz=S.length?S[2]:S,sh=e.sch||0,F=e.f||[],mo=e.moos;
   for(let j=0;j<r[1];j++)ix[q++]=D.ib[r[0]+j]+v;
   for(let j=r[2],J=r[2]+r[3];j<J;j++,v++){const p=j*10,p8=j*20,w=v*7,w8=v*SZ,X=D.i16[p]*sc*sx,Y=D.i16[p+1]*sc*sy+X*sh,Z=D.i16[p+2]*sc*sz,g=D.u16[p+3],st=g>>2,pl=g&3;
    f[w]=x+c*X+s*Z;f[w+1]=y+Y;f[w+2]=z+c*Z-s*X;let nx=D.i8[p8+8]/sx,ny=D.i8[p8+9]/sy,nz=D.i8[p8+10]/sz;nx-=ny*sh;const l=127/Math.hypot(nx,ny,nz);nx*=l;ny*=l;nz*=l;
    i8[w8+12]=c*nx+s*nz;i8[w8+13]=ny;i8[w8+14]=c*nz-s*nx;i8[w8+15]=sn&&st!==2&&st!==4?st+sn:mo&&(st===5||st===7)?st===5?8:9:st;const tx=D.i8[p8+12],tz=D.i8[p8+14];i8[w8+16]=c*tx+s*tz;i8[w8+17]=D.i8[p8+13];i8[w8+18]=c*tz-s*tx;i8[w8+19]=D.i8[p8+15];
    u16[w8/2+10]=D.u16[p+8];u16[w8/2+11]=D.u16[p+9];const cl=pl?F[pl-1]||W1:st===1||st===2?HZ:W1,hk=pl?HELL[st]:1;for(let k=0;k<3;k++)u8[w8+24+k]=Math.min(255,cl[k]*hk*127.5);u8[w8+27]=D.u8[p8+11];}}
  const e={v:gl.createBuffer(),i:gl.createBuffer(),n:m,k:api.R.kasten(f,n*7,7)};gl.bindBuffer(gl.ARRAY_BUFFER,e.v);gl.bufferData(gl.ARRAY_BUFFER,buf,gl.STATIC_DRAW);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,e.i);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,ix,gl.STATIC_DRAW);out.push(e);a=b;}return out;};
M.bauFree=l=>{if(l&&gl)for(const e of l.grob?l.concat(l.grob):l){api.R.feldWeg(e);gl.deleteBuffer(e.v);gl.deleteBuffer(e.i);}};
// fern = 1: sparsames Netz
M.bauDraw=(l,mat,fern)=>{if(l)for(const e of fern&&l.grob||l)Q.push([e,mat||null]);};
// einzelnes bewegtes Teil (Mühlenflügel); mat = 4x4 Lage
const fest={};M.bauTeil=(k,mat,f,far)=>{if(!an())return false;const key=k+(f?f.join():'');let e=fest[key];if(!e||e.gl!==gl){const o=[];o.nah=o.eins=1;M.bau(o,k,0,0,0,{f});e=fest[key]={gl,l:M.bauEnd(o)};}M.bauDraw(e.l,mat);return true;};
const VS='attribute vec3 aP;attribute vec4 aN;attribute vec4 aT;attribute vec2 aU;attribute vec4 aC;uniform mat4 uM;uniform mat4 uVP;uniform mat4 uSVP;varying vec3 vC;varying vec3 vN;varying vec3 vW;varying float vM;varying vec4 vS;varying vec3 vL;varying vec3 vLN;varying float vA;void main(){vec4 w=uM*vec4(aP,1.0);vW=w.xyz;vN=mat3(uM)*aN.xyz;vLN=mat3(uM)*aT.xyz;vL=vec3(aU,aT.w);vM=floor(aN.w*127.0+0.5);vC=aC.rgb*2.0;vA=aC.a;vS=uSVP*w;gl_Position=uVP*w;}';
const VSH='attribute vec3 aP;uniform mat4 uM;uniform mat4 uSVP;void main(){gl_Position=uSVP*uM*vec4(aP,1.0);}';
const FSB='varying float vA;uniform vec4 uWR;uniform vec4 uWH;uniform float uNa;uniform sampler2D uMF;uniform sampler2D uMN;void main(){vec3 V=normalize(uCam-vW),gem=vec3(0.0);float m=7.0,a=1.0,wrap=0.0,gs=0.03,gx=14.0,rg=floor(vM+0.5),d=distance(vW,uCam);vec3 col,alb=vC;float sn=step(9.5,rg);rg-=sn*10.0;'+
 'if(uWR.z>uWR.x&&(vW.x<uWR.x+0.16&&vW.y>uWH.x||vW.z<uWR.y+0.16&&vW.y>uWH.y||vW.x>uWR.z-0.16&&vW.y>uWH.z||vW.z>uWR.w-0.16&&vW.y>uWH.w))discard;if(uHRY.y+uHRY.w>0.0&&hausWeg())discard;if(uCut.z>0.0&&vW.y>uCutY&&dot(vW.xz-uHP.xy,uHP.zw)>0.12&&!hausDrin()){vec2 cq=(gl_FragCoord.xy-uCut.xy)/vec2(uCut.z*1.1,uCut.z*1.4);float cr=dot(cq,cq);if(cr<1.0&&1.0/gl_FragCoord.w<uCut.w){float dth=hs(floor(gl_FragCoord.xy*0.5));if(cr<0.6||dth>(cr-0.6)/0.4)discard;}}'+
 'float sh=uSOn>0.5?shadow():1.0;vec3 tx=texture2D(uMF,vL.xy).rgb,n=normalize(vN),nt=texture2D(uMN,vL.xy).xyz*2.0-1.0;vec3 T=normalize(vLN-n*dot(n,vLN)),b=cross(n,T)*(vL.z>0.0?1.0:-1.0);float ny0=n.y;n=normalize(T*nt.x*1.35+b*nt.y*1.35+n*max(0.25,nt.z));vec3 l=tx*tx*vC*vC;'+
 // große, ruhige Helligkeitsunterschiede und Schmutz, damit sich nichts sichtbar wiederholt
 'float gr=vn(vec2(vW.x+vW.z,vW.y)*1.3)*0.6+vn(vec2(vW.x-vW.z*0.7,vW.y*0.8)*4.1+7.0)*0.4;l*=0.80+0.40*gr;if(rg<0.5){float st=vn(vec2((vW.x+vW.z)*7.0,vW.y*0.9));l=mix(l,l*vec3(0.78,0.70,0.60),smoothstep(0.55,0.9,st)*0.45);}'+
 'if(rg>7.5){bool da=rg<8.5;float mk=smoothstep(0.52,0.80,vn(da?vW.xz*1.1:vec2(vW.x+vW.z,vW.y)*1.4)*0.62+vn(da?vW.xz*6.0:vec2(vW.x+vW.z,vW.y)*7.0)*0.38+(da?0.05:-0.10)+0.20*(n.y-ny0)+(da?0.0:0.14*n.y));l=mix(l,vec3(0.050,0.062,0.024)*(0.45+1.1*vn(vW.xz*31.0+vW.y*23.0)),mk*0.66);}'+
 // Schnee auf allem, was nach oben zeigt
 'float skn=sn*smoothstep(0.50,0.78,ny0+0.42*(vn(vW.xz*2.3+vW.y)-0.45)+0.16*(vn(vW.xz*13.0)-0.5));l=mix(l,vec3(0.68,0.74,0.83),skn*0.95);'+
 'l*=mix(0.26,1.0,vA*vA*(3.0-2.0*vA));'+
 'if(rg>0.5&&rg<1.5){gs=0.07;gx=18.0;}else if(rg>1.5&&rg<2.5){float gl=1.0-smoothstep(0.30,0.46,max(tx.r,max(tx.g,tx.b)));vec3 R=reflect(-V,n);float fr=0.16+0.70*pow(1.0-max(0.0,dot(n,V)),4.0);gem+=gl*(mix(uAmbG,uFog,smoothstep(-0.2,0.5,R.y))*fr*(1.0-0.7*uNa)+uNa*vec3(1.0,0.56,0.20)*(0.55+0.75*vn(vW.xy*3.1+vW.z))*(0.5+0.5*tx.g/0.2));gs=mix(0.05,0.9,gl);gx=mix(16.0,120.0,gl);}'+
 'else if(rg>2.5&&rg<3.5){gs=0.55;gx=36.0;}else if(rg>3.5&&rg<4.5){gem+=vec3(1.0,0.60,0.22)*(0.22+2.0*uNa)*(0.92+0.08*sin(uTime*9.0+vW.x*3.0));}else if(rg>4.5&&rg<5.5||rg>7.5&&rg<8.5){gs=0.07;gx=14.0;}else if(rg>5.5&&rg<6.5){gs=0.55;gx=60.0;}{';
function prog(q,sh){const k=(sh?'s':'m')+q;if(PR[k]===null&&D){D=null;setTimeout(()=>api.R.dispose&&api.R.dispose(),0);}if(PR[k]!==undefined)return PR[k];try{let fs;if(sh)fs=api.sfs;else{const F=api.fs(q),i=F.indexOf('void main()'),j=F.indexOf('  float ndl=max(');if(i<0||j<0)throw new Error('Shader');fs=F.slice(0,i)+FSB+F.slice(j);}
 const mk=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(o));return o;},p=gl.createProgram();gl.attachShader(p,mk(gl.VERTEX_SHADER,sh?VSH:VS));gl.attachShader(p,mk(gl.FRAGMENT_SHADER,fs));['aP','aN','aT','aU','aC'].forEach((a,i)=>gl.bindAttribLocation(p,i,a));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(p));
 const n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS),l={};for(let i=0;i<n;i++){const a=gl.getActiveUniform(p,i).name;l[a]=gl.getUniformLocation(p,a);}gl.useProgram(p);for(const [u,t] of [['uSh',1],['uD0',5],['uD1',6],['uMF',7],['uMN',8]])if(l[u])gl.uniform1i(l[u],t);return PR[k]={p,l};}catch(e){console.error('Bau-Shader',e);D=null;PR[k]=null;setTimeout(()=>api.R.dispose&&api.R.dispose(),0);return null;}}
function textur(i,k){const ex=gl.getExtension('EXT_texture_filter_anisotropic');const t=gl.createTexture();gl.activeTexture(gl.TEXTURE7+k);gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,i);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);if(ex)gl.texParameterf(gl.TEXTURE_2D,ex.TEXTURE_MAX_ANISOTROPY_EXT,api.q()>1?6:3);gl.activeTexture(gl.TEXTURE0);return t;}
function tex(){return gt||(gt=D.im.map(textur));}
const EINH=new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]),FMT=[[3,5126,false,0],[4,5120,true,12],[4,5120,true,16],[2,5123,true,20],[4,5121,true,24]];
function zeichne(sh,cut){const L=Q;Q=[];if(!L.length||!D)return;const P=prog(sh?0:api.q(),sh);if(!P)return;const l=P.l;gl.useProgram(P.p);api.R.setU(l,sh);if(!sh){const t=tex();for(let k=0;k<2;k++){gl.activeTexture(gl.TEXTURE7+k);gl.bindTexture(gl.TEXTURE_2D,t[k]);}gl.activeTexture(gl.TEXTURE0);
  {const w=!sh&&api.R.wandWeg;if(l.uWR)gl.uniform4fv(l.uWR,w?w.r:[0,0,0,0]);if(w&&l.uWH)gl.uniform4fv(l.uWH,w.h);}gl.uniform1f(l.uStat,0);gl.uniform1f(l.uE,0);gl.uniform1f(l.uFl,0);gl.uniform4fv(l.uCut,cut?cut.c:[0,0,0,0]);if(cut)gl.uniform1f(l.uCutY,cut.y);const di=G.dayInfo();gl.uniform1f(l.uNa,Math.max(0,Math.min(1,(.72-di.light)/.3)));}
 gl.disable(gl.CULL_FACE);const na=sh?1:5,R=api.R,va=R.feldAn();if(!va)for(let i=0;i<5;i++)i<na?gl.enableVertexAttribArray(i):gl.disableVertexAttribArray(i);
 for(const [e,m] of L){if(!m&&R.kastenAus(e.k,sh))continue;gl.uniformMatrix4fv(l.uM,false,m||EINH);R.feld(e,'n',(F,neu)=>{gl.bindBuffer(gl.ARRAY_BUFFER,e.v);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,e.i);for(let i=0;i<(neu?5:na);i++){const [n,t,z,o]=FMT[i];F(i,n,t,z,SZ,o);}});gl.drawElements(gl.TRIANGLES,e.n,gl.UNSIGNED_SHORT,0);M.tri+=e.n/3;M.calls++;}
 R.feldAus();if(!va){for(let i=0;i<4;i++)gl.enableVertexAttribArray(i);gl.disableVertexAttribArray(4);}gl.useProgram(sh?api.progS():api.progM());}
M.flush=(sh,cut)=>{zeichne(sh,cut);fls(sh,cut);};
{const w0=M.waermen;M.waermen=()=>{if(w0)w0();prog(0,true);prog(api.q(),false);};}

// ======================================================================== Gebäude
const PI=Math.PI,h2=(a,b,c)=>{const s=Math.sin(a*127.1+b*311.7+c*74.7)*43758.5453;return s-Math.floor(s);},mul=(c,k)=>c.map(v=>v*k),rhD=d=>.8+d*.2;
// vier Seiten eines Rechtecks: fn(Seite 0 vorn, 1 rechts, 2 hinten, 3 links, Länge, Punkt(a, nach außen) -> [x,z], Drehung)
function seiten(x,z,w,d,fn){const cx=x+w/2,cz=z+d/2;fn(0,w,(a,o)=>[x+a,z+d+o],0);fn(1,d,(a,o)=>[x+w+o,z+d-a],PI/2);fn(2,w,(a,o)=>[x+w-a,z-o],PI);fn(3,d,(a,o)=>[x-o,z+a],-PI/2);}
M.dach=(o,x,z,w,d,top,art,e)=>{const T=Math.max(2,Math.min(5,Math.round(d))),sz=d/T,rh=rhD(d)*(e.steil||1),sy=rh/rhD(T),ov=e.ov==null?.26:e.ov,W=w+2*ov,n=Math.max(1,Math.round(W)),cz=z+d/2,y=top+rh+.02,f=[e.dach,e.holz],mo=e.moos;
 for(let i=0;i<n;i++){const px=x-ov+(i+.5)*W/n;for(const r of [0,PI])M.bau(o,art+'dach'+T,px,y,cz,{r,s:[W/n,sy,sz],f,moos:mo});M.bau(o,'first'+art,px,y,cz,{s:[W/n,1,1],f:[mul(e.dach,.82),e.holz],moos:mo});if(e.schnee)for(const r of [0,PI])M.bau(o,'schnee'+T,px,y,cz,{r,s:[W/n,sy,sz],f:[[1.0,1.03,1.08]]});}
 for(const q of [1,-1]){M.bau(o,'ortgang'+(art==='stroh'?'stroh':'')+T,q>0?x+w+ov:x-ov,y,cz,{r:q*PI/2,s:[sz,sy,1],f});M.bau(o,'giebel'+(e.giebel||'fach')+T,q>0?x+w-.04:x+.04,top+rh,cz,{r:q*PI/2,s:[sz,sy,1],f:[e.putz,e.holz]});}};
// Fundament mit Stufen: base = Schwelle, fm = tiefster Boden, fr = Boden vor der Tür
// e.pfahl: Haus steht im See (Schwarzwall), statt Steinen ein Balkenrost auf Pfählen
M.sockel=(o,x,z,w,d,base,fm,fr,so,e)=>{if(e&&e.pfahl){const f=[[.20,.155,.12],[.20,.155,.12]];seiten(x,z,w,d,(s,L,p,r)=>{const n=Math.max(1,Math.round(L/2.4)),[a,c]=p(L/2,.05);M.bau(o,'bretterwand',a,base-.36,c,{r,s:[L+.2,.38/2.25,1],f});for(let i=0;i<n;i++){const [a,c]=p(i*L/n+.12,-.06);M.bau(o,'pfosten',a,base-2.2,c,{r,s:[1.9,1,1.9],f,grob:true});}});return;}const n=Math.max(1,Math.ceil(base-fm+.35));seiten(x,z,w,d,(s,L,p,r)=>{for(let i=0;i<L;i++){const [a,b]=p(i+.5,-.02);for(let k=0;k<n;k++)M.bau(o,'sockel',a,base-k,b,{r,moos:e&&e.moos});}});
 const st=Math.max(0,Math.min(8,Math.round((base-fr)/.22))),cx=x+w/2;for(let i=0;i<st;i++)M.bau(o,'stufe',cx,base-i*.22,z+d+.2+(so||0)+i*.26,{f:[[.68,.655,.61]],moos:e&&e.moos});};
// Wohnhaus. e = {putz,dach,holz,laden,wand:'fach'|'stein'|'bretter',art:'ziegel'|'schindel'|'stroh',wh,moos,schnee,blumen,lift,st,vh,nt}
M.haus=(o,b,base,fm,fr,e)=>{const x=b.x,z=b.y,w=b.w,d=b.h,cx=x+w/2,cz=z+d/2,r0=k=>h2(b.x,b.y,k),b0=base+(e.lift||0),hoch=e.wh>2.9,H0=hoch?2.02:e.wh,sy=H0/2.25,f=[e.putz,e.holz,e.laden],stein=e.wand==='stein';
 if(e.lift){for(const xx of [x+.18,x+w-.18,cx])for(const zz of [z+.18,z+d-.18])M.bau(o,'pfosten',xx,b0-2.2,zz,{s:[1.35,1,1.35],f});{const W=w+.36,DD=d+.36;for(let i=0;i<w;i++)for(let k=0;k<d;k++)for(const y of [0,-.12])M.bau(o,'bretterboden',x-.18+(i+.5)*W/w,b0+y,z-.18+(k+.5)*DD/d,{r:0,s:[W/w,1,DD/d],f:[mul(e.holz,1.3)]});seiten(x-.18,z-.18,W,DD,(s,L,p,r)=>{const [a,c]=p(L/2,0);M.bau(o,'bretterwand',a,b0-.12,c,{r,s:[L,.12/2.25,1],f:[e.holz]});});}for(let i=0;i<4;i++)M.bau(o,'zaunriegel',cx-.35,b0-.55-i*.25,z+d+.32+i*.05,{s:[.7,.35,1],f});}
 else M.sockel(o,x,z,w,d,base,fm,fr,0,e);
 const wand=(L,p,r,s,y,hh,oben)=>{const tuer=s===0&&!oben;for(let i=0;i<L;i++){const m=i+.5,[a,c]=p(m,-.04),nah=tuer&&Math.abs(m-L/2)<1,q=r0(20+s*7+i+(oben?40:0));M.bau(o,stein?'steinwand':e.wand==='bretter'?'bretterwand':'fach'+(nah?(q<.5?0:4):oben?1+Math.floor(q*3):Math.floor(q*5)),a,y,c,{r,s:[1,hh,1],f,moos:e.moos&&stein});if(!stein&&e.wand!=='bretter'&&i&&!(tuer&&Math.abs(i-L/2)<.6)){const [a2,c2]=p(i,-.04);M.bau(o,'pfosten',a2,y,c2,{r,s:[1,hh,1],f});}}
  const [ex,ez]=p(L,-.03);if(stein)M.bau(o,'eckstein',ex,y,ez,{r,s:[1,hh,1],f:[mul(e.putz,1.12)],moos:e.moos});else M.bau(o,'eckpfosten',ex,y,ez,{r,s:[1,hh,1],f});};
 seiten(x,z,w,d,(s,L,p,r)=>wand(L,p,r,s,b0,sy));
 // Tür, Laterne, Fenster
 M.bau(o,stein?'tuerbogen':'tuer',cx,b0,z+d+(stein?.02:.045),{f,s:[1,Math.min(1,sy*1.02),1]});M.bau(o,'wandlaterne',cx+(stein?.74:.66),b0+1.52*Math.min(1,sy),z+d+.02,{f});
 const fe=(p,m,r,l,y,k)=>{const [a,c]=p(m,.03);M.bau(o,(stein?l?'fensterstein':'fensterklstein':l?'fenster':'fensterklein'),a,y,c,{r,s:k||1,f:[e.laden,e.holz]});};const wy=b0+1.52*sy-(stein?.08:0);
 seiten(x,z,w,d,(s,L,p,r)=>{if(s===0){for(const m of L>=4?[.86,L-.86]:[.55])if(Math.abs(m-L/2)>.78){fe(p,m,r,L>=4,wy);if(e.blumen&&L>=4){const [a,c]=p(m,.07);M.bau(o,'blumenkasten',a,wy-.46,c,{r,f});if(e.nt)for(let i=0;i<4;i++)e.nt(a-.2+i*.13,wy-.43,c+.08,i);}}}else if(s===2)(L>=4?[L*.3,L*.7]:[L/2]).forEach(m=>fe(p,m,r,0,wy));else fe(p,L/2,r,d>=3,wy);});
 let top=b0+H0;
 if(hoch){const h1=e.wh-H0,o1=.0;seiten(x,z,w,d,(s,L,p,r)=>{wand(L,p,r,s,top,h1/2.25,1);if(s!==0)fe(p,L/2,r,0,top+h1*.52,.86);else for(const m of L>=4?[.86,L-.86]:[.5,L-.5])fe(p,m,r,0,top+h1*.52,.86);});
  const n=Math.max(2,Math.round(w*.6)),y=top+.03;for(let i=0;i<n;i++)M.bau(o,'balkon',cx+(i-(n-1)/2),y,z+d+.02,{f});for(const q of [1,-1]){M.bau(o,'balkonseite',cx+q*n/2,y,z+d+.02,{f});M.bau(o,'pfosten',cx+q*(n/2-.06),b0-.02,z+d+.50,{s:[.8,(y-b0)/2.25,.8],f});}top+=h1;}
 M.dach(o,x,z,w,d,top,e.art,Object.assign({giebel:stein?'stein':e.wand==='bretter'?'holz':'fach'},e));
 if(b.chimney)M.bau(o,'schornstein',x+w-.7,top+rhD(d)*.62+.35,z+d*.3,{f:[W1,[.80,.42,.30]],moos:e.moos});
 if(b.sign)M.bau(o,'schild',x+w+.0,b0+1.72,z+d-.4,{r:PI/2,f:[[.62,.42,.22],e.holz]});
 if(e.wild)return top;const v=Math.floor(e.vh*4),st=e.st;
 if(v===1&&!hoch&&!stein)M.bau(o,'vordach',cx,b0,z+d,{f:[mul(e.dach,.9),e.holz]});
 if(v===2&&w>=5&&!hoch&&!stein)M.bau(o,'erker',x+w*.2,b0+1.35,z+d-.02,{f:[e.putz,e.holz,mul(e.dach,.9)],s:[1,.9,1]});
 if((v===3||st>=2)&&!stein&&d>=3&&e.art!=='stroh'){const gx=x+w*(v===3?.7:.3),q=.52,m=rhD(d)/(d/2);const gy=top+rhD(d)-m*(d/2-q)+(e.schnee?.15:.05);M.bau(o,'gaube',gx,gy,z+d-q,{f:[e.putz,e.holz,e.dach],s:.95});if(e.schnee)M.bau(o,'gaubenschnee',gx,gy,z+d-q,{f:[[1.0,1.03,1.08]],s:.95});}
 if(st===0){M.bau(o,'kiste',x+w-.45,b0-(base-fr>.3?base-fr:0),z+d+.42,{r:.2,f});M.bau(o,'fass',x+.42,b0-(base-fr>.3?base-fr:0),z+d+.40,{f});}
 return top;};
// Teile um 90 Grad gedreht um (cx,cz) setzen: ein Dach mit Giebel zur Straße
const quer=(cx,cz,fn)=>{const b0=M.bau;M.bau=(o,k,x,y,z,e)=>b0(o,k,cx+(z-cz),y,cz-(x-cx),Object.assign({},e,{r:((e&&e.r)||0)+PI/2}));try{fn();}finally{M.bau=b0;}};
// Rückseite eines Stadthauses: Balkon (begehbar: 1,3 tief auf Pfosten, sonst 0,55 tief), Hintertür mit Vordach, Fässer, Blumenkästen, Gesims
M.rueckseite=(o0,o,x,z,w,base,fm,e,q)=>{const {r0,f}=q,cx=x+w/2,P=(l,k,X,y,a,m)=>M.bau(l,k,X,y,z-a,Object.assign({r:PI,f},m)),bl=(X,y,a)=>{P(o,'blumenkasten',X,y,a);if(e.nt)for(let i=0;i<4;i++)e.nt(X-.2+i*.13,y+.03,z-a-.08,i);};
 for(let g=1;g<e.n;g++){P(o,'bretterwand',cx,base+q.EG+(g-1)*q.OG-.11,.06,{s:[w,.20/2.25,1],f:[mul(e.holz,1.1)]});}
 if(q.hb){const y=base+q.EG+(q.hb-1)*q.OG+.02,n=e.balk?3:2,t=e.balk?.74:0;for(let i=0;i<n;i++){const X=cx-(n-1)/2+i;P(o,'balkon',X,y,t);if(t)P(o,'bretterboden',X,y+.01,t/2,{s:[1,1,t+.04],f:[mul(e.holz,1.7)]});}
  for(const s of [1,-1]){const X=cx+s*n/2;P(o,'balkonseite',X,y,t);if(t){P(o,'balkonseite',X,y,.16);P(o0,'pfosten',X-s*.1,fm-.1,1.2,{s:[1.2,(y-fm+.06)/2.25,1.2]});}else P(o,'deckenbalken',X-s*.18,y-.34,.24,{r:PI/2,s:[.5,1,1],f:[e.holz]});}
  P(o,'tuer',cx,y,.045,{s:[.92,.86,1]});for(const X of e.balk?[cx-.9,cx+.9]:[cx])bl(X,y+.30,t+.56);}
 if(q.tuer!=null){const X=q.tuer;P(o0,'tuer',X,base,.045,{s:[.95,.96,1]});if(r0(45)<.45)P(o0,'vordach',X,base,.0,{f:[mul(e.dach,.9),e.holz]});else P(o0,'wandlaterne',X+.72,base+1.6,.02);const s=X<cx?1:-1;if(base-fm<.5){P(o0,'fass',X+s*1.25,base-(base-fm),.42);if(r0(46)<.5)P(o0,'kiste',X+s*1.95,base-(base-fm),.44,{r:PI+.2});}}
 else if(!e.balk&&w>4&&r0(47)<.5&&base-fm<.5)P(o0,'holzstoss',cx,base-(base-fm),.36);
 if(w>4)for(const m of [.28,.72])if(r0(48+m*10)<.45&&e.n>1&&w<=6)bl(x+w*(1-m),base+q.EG+q.OG*.55-.44,.05);};
// Hohes Fachwerkhaus für die Stadt, Wand an Wand. e wie bei M.haus, dazu n = Stockwerke, giebel = Giebel zur Straße, li/re = Höhe des Nachbarn (Stockwerke, 0 = frei).
// Obere Stockwerke ragen zur Straße vor. Wände, die am Nachbarn anliegen, werden weggelassen.
M.hochhaus=(o0,b,base,fm,fr,e)=>{let o=o0;const x=b.x,z=b.y,w=b.w,d=b.h,cx=x+w/2,r0=k=>h2(b.x,b.y,k),f=[e.putz,e.holz,e.laden],EG=2.3,OG=2.0,V=.24,stein=r0(3)<.45,fs=[[.80,.76,.69],e.holz];
 // Rückseite: hb = Stockwerk mit Balkon, ht1 = Hintertür bei hx
 const hof=!e.ohneH&&e.hof,hb=hof?e.balk?1:w>4&&r0(41)<.42?1+(r0(44)<.4&&e.n>2?1:0):0:0,ht1=hof&&!(e.balk)&&w>3&&r0(42)<.62,hx=w*(r0(43)<.5?.27:.73);
 M.sockel(o,x,z,w,d,base,fm,fr,0,e);for(let i=0;i<w;i++)for(let k=0;k<d;k++)M.bau(e.decke||o,'bretterboden',x+i+.5,base+EG+.06,z+k+.5,{f:[mul(e.holz,1.5)]});
 const fe=(p,m,r,l,y,k)=>{const [a,c]=p(m,.03);M.bau(o,l?'fenster':'fensterklein',a,y,c,{r,s:k||1,f:[e.laden,e.holz]});};
 for(let g=0;g<e.n;g++){o=g?e.oben:o0;const y=g?base+EG+(g-1)*OG:base,hh=g?OG:EG,sy=hh/2.25,D=d+g*V,st=!g&&stein;
  seiten(x,z,w,D,(s,L,p,r)=>{if(s===1&&g<e.re||s===3&&g<e.li||s===2&&e.ohneH||!s&&g<(e.ohneV||0))return;const n=Math.max(1,Math.round(L)),q=L/n;
   for(let i=0;i<n;i++){const [a,c]=p((i+.5)*q,-.04),nah=!g&&!s&&!e.ohneT&&Math.abs((i+.5)*q-L/2)<1,v=Math.floor(r0(20+s*7+i+g*13)*5);M.bau(o,st?'steinwand':'fach'+(nah?0:g?1+v%4:v),a,y,c,{r,s:[q,sy,1],f:st?fs:f});
    if(!st&&!s&&i&&(g||Math.abs(i*q-L/2)>.6)){const [a2,c2]=p(i*q,-.04);M.bau(o,'pfosten',a2,y,c2,{r,s:[1,sy,1],f});}}
   if(g&&!s){const [a,c]=p(L/2,.05);M.bau(o,'bretterwand',a,y-.13,c,{r,s:[L,.24/2.25,1],f:[mul(e.holz,1.1)]});for(let i=0;i<=w;i++){const [a2,c2]=p(Math.min(w-.1,Math.max(.1,i)),-V-.02);M.bau(o,'sparren',a2,y-.12,c2+V,{r,f:[e.putz,e.holz]});}/* Unterseite des Überstands, sonst sieht man von unten durchs Haus */for(let i=0;i<w;i++)M.bau(o,'bretterboden',x+i+.5,y+.01,z+D-V/2-.03,{s:[1,1,V+.1],f:[e.holz]});}
   if(g){if(!s)for(let i=0;i<w;i++)fe(p,i+.5,r,e.gross&&i%2===0,y+hh*.55,.92);else if(s===2){const n=w>6?Math.round(w/2.3):w>3?2:1;for(let i=0;i<n;i++){const m=n===2?[.28,.72][i]:(i+.5)/n,t=(w-L*m)-w/2;if(!(g===hb&&Math.abs(t)<.95))fe(p,L*m,r,w>6&&(i+g)%2===0,y+hh*.55,.92);}}else fe(p,L/2,r,0,y+hh*.55,.92);}
   else if(s===2){const n=w>8?Math.round(w/3):w>4?2:1;for(let i=0;i<n;i++){const m=n===1?.3:n===2?[.25,.75][i]:(i+.5)/n;if(!(ht1&&Math.abs(w-L*m-hx)<1))fe(p,L*m,r,0,y+1.5);}}else if(s)fe(p,L/2,r,0,y+1.5);});
  for(const [k,X] of [[e.li,x],[e.re,x+w]]){const q=X===x?1:-1;M.bau(o,st?'eckstein':'eckpfosten',X===x?x+(st?0:.17):X,y,z+D-.02,{s:[1,sy,1],f:st?[mul(fs[0],1.1)]:f});if(!(g<k))M.bau(o,'eckpfosten',X===x?x+.17:X,y,z+.17,{s:[1,sy,1],f});}}
 if(hof)M.rueckseite(o0,e.oben,x,z,w,base,fm,e,{hb,tuer:ht1?x+hx:null,r0,EG,OG,f});
 o=o0;const tx=cx,vz=z+d;
 if(!e.ohneT){M.bau(o,stein?'tuerbogen':'tuer',tx,base,vz+(stein?.02:.045),{f});M.bau(o,'wandlaterne',tx+.74,base+1.6,vz+.02,{f});}
 if(!e.ohneV)for(const m of e.ohneT&&w>4?[.75,w/2,w-.75]:w>3?[.75,w-.75]:[.5]){M.bau(o,stein?'fensterklstein':'fenster',x+m,base+1.42,vz+.03,{f:[e.laden,e.holz],s:.95});if(e.blumen&&w>3){M.bau(o,'blumenkasten',x+m,base+1.0,vz+.07,{f});if(e.nt)for(let i=0;i<4;i++)e.nt(x+m-.2+i*.13,base+1.03,vz+.15,i);}}
 const T=d+(e.n-1)*V,top=base+EG+(e.n-1)*OG,cz=z+T/2;let first;o=e.oben;
 if(e.giebel){const S=1.75-.07*w;first=top+rhD(w)*S;quer(cx,cz,()=>M.dach(o,cx-T/2,cz-w/2,T,w,top,e.art,Object.assign({},e,{steil:S,ov:.2,giebel:'fach'})));const gy=top+rhD(w)*S*.36;M.bau(o,'fensterklein',cx,gy,z+T+.02,{f:[e.laden,e.holz],s:.9});M.bau(o,'deckenbalken',cx,first-.5,z+T+.1,{r:PI/2,s:[.5,1,1],f:[e.holz]});if(hof)M.bau(o,'fensterklein',cx,gy,z-.02,{r:PI,f:[e.laden,e.holz],s:.9});}
 else{const S=1.45;first=top+rhD(T)*S;M.dach(o,x,z,w,T,top,e.art,Object.assign({},e,{steil:S,ov:.02,giebel:'fach'}));const n=e.ohneV?0:w>4?2:1,m=rhD(T)*S/(T/2),q=.62;for(let i=0;i<n;i++)M.bau(o,'gaube',x+w*(i+1)/(n+1),first-m*(T/2-q)+.05,z+T-q,{f:[e.putz,e.holz,e.dach],s:1});if(hof)for(let i=0,k=w>8?Math.round(w/4):r0(49)<.7?1:0;i<k;i++)M.bau(o,'gaube',x+w*(i+1)/(k+1),first-m*(T/2-q)+.05,z+q,{r:PI,f:[e.putz,e.holz,e.dach],s:1});}
 if(r0(8)<.7){const X=x+(r0(9)<.5?.6:w-.6);M.bau(o,'schornstein',X,e.giebel?top+rhD(w)*.7:first-.55,z+T*.32,{f:[W1,[.80,.42,.30]],s:[1,1.3,1]});}
 if(b.sign&&!e.ohneT)M.bau(o0,'schild',x+w-.3,base+1.9,z+d+.1,{r:PI/2,f:[[.62,.42,.22],e.holz]});
 return first;};
// Großes Haus (Taverne, Casino, Handwerkshof): vorn mehrere Hausteile mit eigenem Dach und verschiedener Höhe, dahinter ein langer Flügel. Der mittlere Teil hat die Tür.
M.grosshaus=(o,b,base,fm,fr,e)=>{const w=b.w,d1=Math.floor(b.h/2),d2=b.h-d1,m=w%2?7:6,s=(w-m)/2,a=s>7?Math.floor(s/2):0,L=a?[a,s-a,m,a,s-a]:[s,m,s],mi=L.indexOf(m,a?2:1),N=L.map((_,i)=>i===mi?e.n:Math.max(2,e.n-((i+mi)%2?1:0))),low=Math.min(...N);let x=b.x;
 M.hochhaus(o,{x:b.x,y:b.y,w,h:d1},base,fm,base,Object.assign({},e,{giebel:0,ohneT:1,ohneV:low,li:e.li,re:e.re}));
 const pf=[e.putz,mul(e.putz,.93),[e.putz[0]*1.02,e.putz[1]*.95,e.putz[2]*.86]];
 L.forEach((q,i)=>{M.hochhaus(o,{x,y:b.y+d1,w:q,h:d2,sign:b.sign},base,fm,i===mi?fr:base,Object.assign({},e,{n:N[i],putz:pf[(i+(e.vh>.5?1:0))%3],giebel:i===mi||q<6&&i%2===0?1:0,ohneT:i!==mi,ohneH:1,li:i?N[i-1]:e.li,re:i<L.length-1?N[i+1]:e.re}));x+=q;});};
// Stadtkirche: hohes Mittelschiff, zwei Seitenschiffe mit Strebepfeilern, Turm über der Tür
M.kirche=(o0,b,base,fm,fr,e)=>{const x=b.x,z=b.y,w=b.w,d=b.h,cx=x+w/2,sb=3,nw=w-2*sb,H1=3.1,H=7,o=e.oben,f=[e.putz,e.holz],st=[mul(e.putz,1.08)],TW=4.4,tz=z+d-TW/2+.5,zf=tz+TW/2,TH=12.5,gl=[W1,[.20,.30,.52]];
 M.sockel(o0,x,z,w,d,base,fm,base,0,e);const nst=e.pfahl?0:Math.max(1,Math.min(8,Math.round((base-fr)/.22)));for(let i=0;i<nst;i++)M.bau(o0,'stufe',cx,base-i*.22,zf+.3+i*.26,{s:[1.7,1,1],f:[[.68,.655,.61]],moos:e.moos});
 const wand=(l,X,Z,W,D,y,h,nur)=>seiten(X,Z,W,D,(s,L,p,r)=>{if(nur&&!nur.includes(s))return;const n=Math.max(1,Math.round(L)),q=L/n,k=Math.max(1,Math.round(h/2.4));for(let i=0;i<n;i++)for(let j=0;j<k;j++){const [a,c]=p((i+.5)*q,-.04);M.bau(l,'steinwand',a,y+j*h/k,c,{r,s:[q,h/k/2.25,1],f,moos:e.moos});}for(let j=0;j<k;j++){const [ex,ez]=p(L,-.02);M.bau(l,'eckstein',ex,y+j*h/k,ez,{r,s:[1,h/k/2.25,1],f:st,moos:e.moos,grob:l===o});}});
 const fe=(l,p,m,r,y,s)=>{const [a,c]=p(m,.02);M.bau(l,'schallluke',a,y,c,{r,s,f:gl,grob:l===o});};// Fenster und Ecksteine weit oben sieht niemand aus der Nähe, dort reicht die sparsame Fassung
 wand(o0,x,z,w,d,base,H1);seiten(x,z,w,d,(s,L,p,r)=>{if(s===0){for(const m of [1.6,L-1.6])fe(o0,p,m,r,base+.8,[1.1,1.5,1]);return;}const n=s===2?3:Math.round(L/3.3);for(let i=0;i<n;i++)fe(o0,p,(i+.5)*L/n,r,base+.8,[1.2,1.6,1]);if(s!==2)for(let i=0;i<=n;i++){const [a,c]=p(Math.min(L-.25,Math.max(.25,i*L/n)),.22);M.bau(o0,'mauerwand',a,base-.3,c,{r,s:[.5,(H1+.1)/2.4,1.2],f});M.bau(o0,'mauerwand',a-(s===1?.25:-.25),base-.3,c,{r:0,s:[.5,(H1+.1)/2.4,1],f});}});
 for(const X of [x,x+w-2*sb])quer(X+sb,z+d/2,()=>M.dach(o,X+sb-d/2,z+d/2-sb,d,2*sb,base+H1,'ziegel',Object.assign({},e,{giebel:'stein',steil:1.15,ov:.16})));
 wand(o,x+sb,z+.05,nw,d,base+H1,H-H1,[0,1,2,3]);seiten(x+sb,z+.05,nw,d,(s,L,p,r)=>{if(s%2){const n=Math.round(L/3.3);for(let i=0;i<n;i++)fe(o,p,(i+.5)*L/n,r,base+H-1.75,[1.1,1.25,1]);}else if(s===2){M.bau(o,'rosette',cx,base+H-1.6,z-.0,{r:PI,s:[1.8,1.8,1],f:[[.10,.22,.62],[.62,.10,.14],[.85,.62,.16]]});}});
 quer(cx,z+d/2,()=>M.dach(o,cx-d/2,z+d/2-nw/2,d,nw,base+H,'ziegel',Object.assign({},e,{giebel:'stein',steil:1.75,ov:.2})));
 const tx=cx-TW/2,t0=tz-TW/2;wand(o0,tx,t0,TW,TW,base-.35,3.4,[0,1,3]);wand(o,tx,t0,TW,TW,base+3.05,TH-3.05);
 for(const y of [3.05,7.4,TH-.12])seiten(tx,t0,TW,TW,(s,L,p,r)=>{const [a,c]=p(L/2,.03);M.bau(o,'mauergang',a,base+y,c,{r,s:[L+.24,1,.34],f:st});});
 seiten(tx,t0,TW,TW,(s,L,p,r)=>{for(const q of [-.8,.8])fe(o,p,L/2+q,r,base+8.4,[1.25,2.1,1]);if(s)fe(o,p,L/2,r,base+5,[1,1.4,1]);});
 M.bau(o,'zeltdach',cx,base+TH,tz,{s:[TW+.5,6.2,TW+.5],f:[e.dach,e.holz],moos:e.moos});M.bau(o,'turmkreuz',cx,base+TH+6.05,tz,{s:1.6});for(const [q,k] of [[-1,-1],[1,-1],[-1,1],[1,1]])M.bau(o,'zeltdach',cx+q*(TW/2-.25),base+TH,tz+k*(TW/2-.25),{s:[.85,1.9,.85],f:[e.dach,e.holz]});
 M.bau(o,'rosette',cx,base+5.3,zf+.04,{s:[1.7,1.7,1],f:[[.10,.22,.62],[.62,.10,.14],[.85,.62,.16]]});M.bau(o0,'tuerbogen',cx,base,zf+.08,{s:[1.35,1.2,1.2]});for(const q of [-1,1])M.bau(o0,'wandlaterne',cx+q*1.35,base+1.9,zf+.02,{f,s:1.2});
 return base+H;};
M.kapelle=(o,b,base,fm,fr,e)=>{const x=b.x,z=b.y,w=b.w,d=b.h,cx=x+w/2,H=2.5,TW=1.56,tz=z+d-.25,zf=tz+TW/2,f=[e.putz,e.holz];M.sockel(o,x,z,w,d,base,fm,base,0,e);const st=Math.max(0,Math.min(8,Math.round((base-fr)/.22)));for(let i=0;i<st;i++)M.bau(o,'stufe',cx,base-i*.22,z+d+.55+i*.26,{f:[[.68,.655,.61]],moos:e.moos});
 const fe=(p,m,r)=>{const [a,c]=p(m,.02);M.bau(o,'schallluke',a,base+.95,c,{r,s:[.9,.95,1],f:[W1,[.25,.33,.5]]});};
 seiten(x,z,w,d,(s,L,p,r)=>{for(let i=0;i<L;i++){const [a,c]=p(i+.5,-.04);M.bau(o,'steinwand',a,base,c,{r,s:[1,H/2.25,1],f,moos:e.moos});}const [ex,ez]=p(L,-.02);M.bau(o,'eckstein',ex,base,ez,{r,s:[1,H/2.25,1],f:[mul(e.putz,1.1)],moos:e.moos});if(s)for(const m of [L*.28,L*.72])fe(p,m,r);else for(const m of [.62,L-.62])if(Math.abs(m-L/2)>1.1)fe(p,m,r);});
 M.dach(o,x,z,w,d,base+H,'ziegel',Object.assign({giebel:'stein'},e));
 const tx=cx-TW/2,tz0=tz-TW/2,TH=4.4,u=Math.max(1,Math.ceil(base-fm+.35));for(let k=0;k<2;k++)seiten(tx,tz0,TW,TW,(s,L,p,r)=>{for(let i=0;i<2;i++){const [a,c]=p((i+.5)*TW/2,0);M.bau(o,'steinwand',a,base+k*TH/2,c,{r,s:[TW/2,TH/2/2.25,1],f,moos:e.moos});if(!k)for(let j=0;j<u;j++)M.bau(o,'sockel',a,base-j,c,{r,s:[TW/2+.04,1,1],moos:e.moos});}const [ex,ez]=p(L,.01);M.bau(o,'eckstein',ex,base+k*TH/2,ez,{r,s:[1,TH/2/2.25,1],f:[mul(e.putz,1.1)],moos:e.moos});if(k){const [a,c]=p(L/2,.05);M.bau(o,'schallluke',a,base+3.18,c,{r,f:[W1,e.holz]});}});
 M.bau(o,'zeltdach',cx,base+TH,tz,{s:[TW+.42,2.1,TW+.42],f:[e.dach,e.holz],moos:e.moos});M.bau(o,'turmkreuz',cx,base+TH+2.04,tz,{});M.bau(o,'rosette',cx,base+2.52,zf+.03,{f:[[.10,.22,.62],[.62,.10,.14],[.85,.62,.16]]});M.bau(o,'tuerbogen',cx,base,zf+.06,{});return base+H;};
M.scheune=(o,b,base,fm,fr,e)=>{const x=b.x,z=b.y,w=b.w,d=b.h,cx=x+w/2,H=2.2,f=[e.putz,e.holz];M.sockel(o,x,z,w,d,base,fm,fr,0,e);seiten(x,z,w,d,(s,L,p,r)=>{for(let i=0;i<L;i++){const [a,c]=p(i+.5,-.04);M.bau(o,'bretterwand',a,base,c,{r,s:[1,H/2.25,1],f});if(i&&!(s===0&&Math.abs(i-L/2)<1)){const [a2,c2]=p(i,-.03);M.bau(o,'pfosten',a2,base,c2,{r,s:[1,H/2.25,1],f});}}const [ex,ez]=p(L,-.03);M.bau(o,'eckpfosten',ex,base,ez,{r,s:[1,H/2.25,1],f});});
 M.bau(o,'scheunentor',cx,base,z+d+.03,{f:[mul(e.putz,.8),e.holz]});M.dach(o,x,z,w,d,base+H,e.art,Object.assign({giebel:'holz'},e));return base+H;};
// Lehmhaus aus Saharim
M.lehmhaus=(o,b,base,fm,e)=>{const x=b.x,z=b.y,w=b.w,d=b.h,cx=x+w/2,cz=z+d/2,H=e.h,sy=H/2.25,f=[e.wand,e.trim],n=Math.ceil(Math.max(0,base-fm)/1);seiten(x,z,w,d,(s,L,p,r)=>{for(let i=0;i<L;i++){const [a,c]=p(i+.5,-.05);M.bau(o,'lehmwand',a,base,c,{r,s:[1,sy,1],f});for(let k=0;k<=n;k++)M.bau(o,'lehmwand',a,base-(k+1)*.8,c,{r,s:[1.03,.8/2.25,1],f:[mul(e.wand,.86)]});
   const [a2,c2]=p(i+.5,-.05);M.bau(o,'brustwehr',a2,base+H,c2,{r,f});if(s===0||s===2)M.bau(o,'sparren',a2,base+H-.22,c2,{r,f:[e.wand,[.42,.30,.18]]});}
  for(let i=0;i<L*2;i++){const [a,c]=p(i*.5+.25,-.05);if(e.zinnen)M.bau(o,'zinne',a,base+H+.28,c,{r,f});}
  const fe=m=>{const [a,c]=p(m,-.02);M.bau(o,'gitterfenster',a,base+1.42*Math.min(1.1,sy),c,{r,f});};if(s===0){for(const m of L>=4?[.80,L-.80]:L>=3?[.45]:[])if(Math.abs(m-L/2)>.8)fe(m);}else if(L>2)fe(L/2);});
 for(let i=0;i<w;i++)for(let k=0;k<d;k++)M.bau(o,'lehmboden',x+i+.5,base+H+.02,z+k+.5,{f:[mul(e.wand,.9)]});
 M.bau(o,'bogentuer',cx,base,z+d+.05,{f});M.bau(o,'wandlaterne',cx+.76,base+1.7,z+d-.03,{});
 if(e.kuppel)M.bau(o,'kuppel',cx,base+H+.04,cz,{s:e.kuppel[0],f:[e.wand,e.trim,e.kuppel[1]]});
 if(e.segel){const n2=Math.max(1,w-1);for(let i=0;i<n2;i++)M.bau(o,'markise',cx+(i-(n2-1)/2),base+2.02,z+d-.03,{s:[1,.8,1.15],f:[i%2?[.93,.88,.76]:e.trim,i%2?e.trim:[.93,.88,.76]]});for(const q of [1,-1])M.bau(o,'pfosten',cx+q*n2/2,base-.5,z+d+.78,{s:[.6,2.2/2.25,.6],f:[W1,[.42,.30,.18]]});}
 if(e.krug)for(let i=0;i<3;i++)M.bau(o,'krug',x+w-.45-i*.5,base+H+.02,z+.55,{s:.8+.15*(i%2),r:i,f:[[.74,.46,.30]]});};
// ---- Sandfeste ----
const LH=[.42,.30,.18];
// Lehmhaus mit mehreren Stockwerken, jedes kleiner als das darunter, davor Dachterrassen. e.oben nimmt alles über dem Erdgeschoss auf
M.oasenhaus=(o0,b,base,fm,e)=>{const H1=2.35,H2=2.15,r=k=>{const q=Math.sin((b.x*13.7+b.y*7.3+k)*12.9898)*43758.5453;return q-Math.floor(q);},n=e.n||1,f=[e.wand,e.trim];
 M.lehmhaus(o0,b,base,fm,{h:H1,wand:e.wand,trim:e.trim,zinnen:0,segel:0,krug:0});let x=b.x,z=b.y,w=b.w,d=b.h,y=base+H1;const o=e.oben;
 for(let i=1;i<(b.w>6?3:2);i++)for(const q of b.w>6?[-1,1]:[]){const m=b.w/2+q*(b.w/2-.8-i*1.35+1.35);if(Math.abs(m-b.w/2)>1.3)M.bau(o0,'gitterfenster',b.x+m,base+1.42,b.y+b.h+.02,{f});}
 for(let g=1;g<n;g++){const ox=x,oz=z,ow=w,od=d,v=Math.max(2,Math.round(d*.34)),s=w>5?1+(w>8?1:0):0,li=r(g)<.5;d-=v;w-=s;if(!li)x+=s;z+=0;
  seiten(x,z,w,d,(s2,L,p,ro)=>{for(let i=0;i<L;i++){const [a,c]=p(i+.5,-.05);M.bau(o,'lehmwand',a,y,c,{r:ro,s:[1,H2/2.25,1],f});M.bau(o,'brustwehr',a,y+H2,c,{r:ro,f});if(s2===0)M.bau(o,'sparren',a,y+H2-.22,c,{r:ro,f:[e.wand,LH]});}
   const k=Math.max(1,Math.round(L/2.4));for(let i=0;i<k;i++){const m=(i+.5)*L/k;if(s2===0&&Math.abs(m-L/2)<.9)continue;const [a,c]=p(m,-.02);M.bau(o,'gitterfenster',a,y+1.3,c,{r:ro,f});}});
  for(let i=0;i<w;i++)for(let k=0;k<d;k++)M.bau(o,'lehmboden',x+i+.5,y+H2+.02,z+k+.5,{f:[mul(e.wand,.9)]});
  M.bau(o,'bogentuer',x+w/2,y+.02,z+d+.05,{f,s:[.9,.9,1]});
  const t=oz+od;if(r(g+9)<.62){const m=Math.max(2,Math.min(4,ow-2)),cx=ox+ow/2+(li?1:-1)*(ow-m)/4;for(let i=0;i<m;i++)M.bau(o,'markise',cx+i-(m-1)/2,y+1.95,z+d-.03,{s:[1,.7,1.2],f:[i%2?[.93,.88,.76]:e.tuch,i%2?e.tuch:[.93,.88,.76]]});for(const q of [1,-1])M.bau(o,'pfosten',cx+q*m/2,y,z+d+.84,{s:[.6,1.45/2.25,.6],f:[W1,LH]});}
  else for(let i=0;i<3;i++)M.bau(o,'krug',ox+ow-.5-i*.5,y+.02,t-.55,{s:.8+.15*(i%2),r:i,f:[[.74,.46,.30]]});
  if(s&&r(g+5)<.5)M.bau(o,'kiste',li?ox+ow-.6:ox+.6,y+.02,z+.8,{s:.8,f:[LH]});y+=H2;}
 const q=e.auf,cx=x+w/2,cz=z+d/2,u=n>1?o:e.dach||o;
 if(q==='kuppel')M.bau(u,'kuppel',cx,y+.04,cz,{s:Math.min(2.4,Math.min(w,d)*.36),f:[e.wand,e.trim,e.kuppel]});
 else if(q==='wind'){const wx=x+(r(3)<.5?1:w-1),wz=z+1;seiten(wx-.6,wz-.6,1.2,1.2,(s2,L,p,ro)=>{const [a,c]=p(.6,0);M.bau(u,'lehmwand',a,y,c,{r:ro,s:[1.2,2.6/2.25,1],f});M.bau(u,'gitterfenster',a,y+1.9,c,{r:ro,f,s:[.9,1,1]});M.bau(u,'brustwehr',a,y+2.6,c,{r:ro,f,s:[1.25,1,1]});});M.bau(u,'lehmboden',wx,y+2.62,wz,{s:[1.2,1,1.2],f});}
 else if(q==='segel'){const m=Math.max(2,w-2);for(let i=0;i<m;i++)M.bau(u,'markise',x+1.5+i,y+1.5,z+.3,{s:[1,.45,1.9],f:[i%2?[.93,.88,.76]:e.tuch,i%2?e.tuch:[.93,.88,.76]]});for(const a of [x+1,x+1+m])for(const c of [z+.3,z+1.9])M.bau(u,'pfosten',a,y,c,{s:[.6,1.3/2.25,.6],f:[W1,LH]});}
 else if(q==='zinnen')seiten(x,z,w,d,(s2,L,p,ro)=>{for(let i=0;i<L*2;i++){const [a,c]=p(i*.5+.25,-.05);M.bau(u,'zinne',a,y+.28,c,{r:ro,f});}});
 return y;};
// Stadtmauer aus hellem Lehm: Fuß in o, alles über 2,3 in o2
M.lehmmauer=(o,o2,x,z,y,ry,L,n,e)=>{const f=[e.stein,e.trim],c=Math.cos(ry),s=Math.sin(ry),D=.95;for(const q of [0,PI]){const k=q?-1:1,a=x+s*D*k,b=z+c*D*k,r=ry+q;M.bau(o,'lehmwand',a,y-.5,b,{r,s:[L*1.04,(MH+.5)/2.25,1],f});M.bau(o2,'lehmwand',a,y+MH-.02,b,{r,s:[L*1.04,1.95/2.25,1],f});M.bau(o2,'brustwehr',a,y+4.2,b,{r,s:[L*1.04,1.1,1],f});
  for(const m of [-.25,.25])M.bau(o2,'zinne',a+c*m*L,y+4.5,b-s*m*L,{r,f,s:1.35});if(n%4===1){M.bau(o,'lehmwand',a+s*.22*k,y-.5,b+c*.22*k,{r,s:[.8,(MH+.5)/2.25,1.3],f:[mul(e.stein,.95),e.trim]});M.bau(o2,'lehmwand',a+s*.16*k,y+MH-.02,b+c*.16*k,{r,s:[.7,1.3/2.25,1.2],f:[mul(e.stein,.95),e.trim]});}}
 for(const [u,h] of [[o,MH],[o2,4.22]])M.bau(u,'lehmboden',x,y+h,z,{r:ry,s:[L*1.04,1,D*2],f:[mul(e.stein,.9)]});};
M.lehmrund=(o,o2,x,z,y,R,h,e)=>{const f=[e.stein,LH,e.trim];M.bau(o,'lehmturm',x,y,z,{s:[R*1.01,(MH+.3)/4,R*1.01],f:[e.stein,mul(e.stein,.8),e.trim]});M.bau(o,'lehmboden',x,y+MH+.2,z,{s:[R*1.3,1,R*1.3],f:[mul(e.stein,.9)]});M.bau(o2,'lehmturm',x,y+.02,z,{s:[R,h/4,R],f:[e.stein,mul(e.stein,.72),e.trim]});M.bau(o2,'lehmkranz',x,y+h,z,{s:R,f});if(e.kuppel)M.bau(o2,'kuppel',x,y+h+.2*R,z,{s:R*.9,f:[e.stein,e.trim,e.kuppel]});else M.bau(o2,'lehmboden',x,y+h+.1,z,{s:[R*1.3,1,R*1.3],f:[mul(e.stein,.9)]});};
M.lehmtor=(o1,o,x,z,y,ry,e)=>{const f=[e.stein,LH],ft=[e.stein,e.trim],c=Math.cos(ry),s=Math.sin(ry),P=(t,n)=>[x+c*t+s*n,z-s*t+c*n];for(const n of [-.7,.7]){const [a,b]=P(0,n);M.bau(o,'torbogen',a,y,b,{r:ry,f});}
 for(const q of [1,-1]){const r=q>0?ry:ry+PI;for(let i=-2;i<=2;i++){const [a,b]=P(i,q*1.3);M.bau(o,'lehmwand',a,y+4.05,b,{r,f:ft,s:[1.03,1,1]});M.bau(o,'brustwehr',a,y+6.3,b,{r,f:ft});for(const m of [-.25,.25]){const [u,v]=P(i+m,q*1.3);M.bau(o,'zinne',u,y+6.58,v,{r,f:ft,s:1.2});}if(i&1){const [u,v]=P(i*1.1,q*1.34);M.bau(o,'gitterfenster',u,y+5.2,v,{r,f:ft,s:1.2});}}
  const [a,b]=P(0,q*1.42);M.bau(o,'banner',a,y+6.1,b,{r,s:1.05,f:[e.trim,LH,[.95,.72,.25]]});for(const t of [-2.1,2.1]){const [u,v]=P(t,q*1.4);M.bau(o,'wandlaterne',u,y+2.95,v,{r,s:1.3});}}
 for(let i=-2;i<=2;i++){const [a,b]=P(i,0);M.bau(o,'lehmboden',a,y+6.32,b,{r:ry,f:[mul(e.stein,.9)],s:[1.02,1,2.6]});}
 for(const t of [-4.55,4.55]){const [a,b]=P(t,0);M.lehmrund(o1,o,a,b,y-.3,2.3,8.6,{stein:e.stein,trim:e.trim,kuppel:e.trim});}};
// Palast der Fürstin: breiter Sockel mit Säulengang, darüber ein zweiter Bau, vier Kuppeltürme und die goldene Kuppel
M.wuestenpalast=(o,o2,b,y,e)=>{b._by=y;const x=b.x,z=b.y,w=b.w,d=b.h,cx=x+w/2,f=[e.stein,e.trim],H=3.9,G2=[.95,.70,.22],R=(u,X,Z,W_,D_,Y,h,zi)=>{seiten(X,Z,W_,D_,(s,L,p,r)=>{for(let i=0;i<L;i++){const [a,c]=p(i+.5,-.05);M.bau(u,'lehmwand',a,Y,c,{r,s:[1,h/2.25,1],f});M.bau(u,'brustwehr',a,Y+h,c,{r,f});if(zi)for(const m of [-.25,.25]){const [a2,c2]=p(i+.5+m,-.05);M.bau(u,'zinne',a2,Y+h+.28,c2,{r,f,s:1.15});}}});for(let i=0;i<W_;i+=2)for(let k=0;k<D_;k+=2){const a=Math.min(2,W_-i),c=Math.min(2,D_-k);M.bau(u,'lehmboden',X+i+a/2,Y+h+.02,Z+k+c/2,{s:[a,1,c],f:[mul(e.stein,.9)]});}},
  fe=(u,X,Z,W_,D_,Y,ab,k0)=>seiten(X,Z,W_,D_,(s,L,p,r)=>{const n=Math.round(L/ab);for(let i=0;i<n;i++){const m=(i+.5)*L/n;if(k0&&s===0&&Math.abs(m-L/2)<1.9)continue;const [a,c]=p(m,-.01);M.bau(u,'gitterfenster',a,Y,c,{r,f,s:1.35});}});
 seiten(x,z,w,d,(s,L,p,r)=>{for(let i=0;i<L;i++){const [a,c]=p(i+.5,.02);M.bau(o,'lehmwand',a,y-.9,c,{r,s:[1,1.2/2.25,1],f:[mul(e.stein,.86),e.trim]});}});
 R(o,x,z,w,d,y,H,1);fe(o,x,z,w,d,y+1.6,2.6,1);M.bau(o,'bogentuer',cx,y,z+d+.06,{f:[e.stein,G2],s:[1.9,1.75,1]});
 const n=10;for(let i=0;i<n;i++){const a=x+.9+i*(w-1.8)/(n-1);if(Math.abs(a-cx)<1.2)continue;M.bau(o,'saeule',a,y-.02,z+d+1.5,{f,s:[1.2,1.15,1.2]});}
 for(let i=0;i<w;i++){const a=x+i+.5,t=i%2?e.trim:[.94,.88,.74];if(Math.abs(a-cx)>1.6)M.bau(o,'markise',a,y+3.25,z+d-.03,{s:[1,.4,2.15],f:[t,i%2?[.94,.88,.74]:e.trim]});}
 for(const q of [-1,1]){M.bau(o,'banner',cx+q*2.2,y+3.7,z+d+.04,{s:[.9,.9,1],f:[e.trim,LH,G2]});M.bau(o,'wandlaterne',cx+q*1.5,y+2.1,z+d+.02,{s:1.4});}
 const X2=x+5,W2=w-10,Z2=z+1,D2=d-5,Y2=y+H;R(o2,X2,Z2,W2,D2,Y2,3.1,1);fe(o2,X2,Z2,W2,D2,Y2+1.6,2.3,0);M.bau(o2,'bogentuer',cx,Y2+.02,Z2+D2+.05,{f:[e.stein,G2],s:[1.3,1.2,1]});
 M.bau(o2,'lehmturm',cx,Y2+3.1,Z2+D2/2,{s:[3.3,1.7/4,3.3],f:[e.stein,LH,e.trim]});for(let i=0;i<10;i++){const a=i*PI/5+.3;M.bau(o2,'gitterfenster',cx+Math.sin(a)*3.22,Y2+4,Z2+D2/2+Math.cos(a)*3.22,{r:a,f});}M.bau(o2,'lehmkranz',cx,Y2+4.8,Z2+D2/2,{s:3.3,f:[e.stein,LH,e.trim]});M.bau(o2,'kuppel',cx,Y2+5.2,Z2+D2/2,{s:3.2,f:[e.stein,G2,G2]});
 for(const q of [-1,1]){M.bau(o2,'kuppel',cx+q*6,Y2+3.14,Z2+D2/2,{s:1.5,f:[e.stein,e.trim,G2]});M.bau(o2,'kuppel',cx+q*9.6,Y2+.04,z+d-2.4,{s:1.3,f:[e.stein,e.trim,e.trim]});}
 for(const [a,c] of [[x+.7,z+.7],[x+w-.7,z+.7],[x+.7,z+d-.7],[x+w-.7,z+d-.7]])M.lehmrund(o,o2,a,c,y-.4,1.55,8.2,{stein:e.stein,trim:e.trim,kuppel:e.trim});};
// Ausguck auf dem Dach (schloss.js): Plattform aus Brettern mit Geländer, y = Höhe des Bodens
M.ausguck=(o,b,y,e)=>{const cx=b.x+b.w/2,cz=b.y+b.h/2,f=[e.putz,e.holz,e.laden];for(let i=0;i<5;i++)for(let j=0;j<4;j++)M.bau(o,'bretterboden',cx+i-2,y,cz+j-1.5,{f:[mul(e.holz,1.7)]});
 for(const s of [-1,1]){for(const k of [-1,1])M.bau(o,'pfosten',cx+s*2.3,y-3.4,cz+k*1.8,{s:[1.4,3.5/2.25,1.4],f});for(let i=0;i<5;i++)M.bau(o,'balkon',cx+i-2,y-.01,cz+s*1.6,{r:s>0?0:PI,f});for(let j=0;j<4;j++)M.bau(o,'balkon',cx+s*2.1,y-.01,cz+j-1.5,{r:s*PI/2,f});}
 M.bau(o,'fahne',cx+2.3,y,cz-1.8,{s:2,f:[[.42,.17,.06]]});};
// ---- Burg. f = [Stein, Holz, ..]
const krone=(o,p,L,r,y,f,moos)=>{for(let i=0;i<L;i++){const [a,c]=p(i+.5,.02);M.bau(o,'mauerkrone',a,y,c,{r,f,moos});}};
// Mauerstück auf Kachel (x,z); frei = [vorn, rechts, hinten, links] offene Seiten
M.burgmauer=(o,x,z,y,frei,e)=>{const f=[e.stein,W1],q=e.hoch||1;seiten(x,z,1,1,(s,L,p,r)=>{if(!frei[s])return;const [a,c]=p(.5,.0);M.bau(o,e.lehm?'lehmwand':'mauerwand',a,y-(e.lehm?.5:0),c,{r,f,moos:e.moos,s:e.lehm?[1,2.9*q/2.25,1]:[1,q,1]});if(e.lehm){const [a2,c2]=p(.5,-.02);M.bau(o,'brustwehr',a2,y+2.4*q,c2,{r,f});for(const m of [.25,.75]){const [u,v]=p(m,-.02);M.bau(o,'zinne',u,y+2.4*q+.28,v,{r,f,s:1.15});}}else krone(o,p,1,r,y+2.4*q,f,e.moos);if(e.scharte&&s===e.scharte-1){const [u,v]=p(.5,.02);M.bau(o,'schiessscharte',u,y+1.45*q,v,{r,f});}});M.bau(o,e.lehm?'lehmboden':'mauergang',x+.5,y+2.4*q+.02,z+.5,{f:[mul(e.stein,.9)]});};
// Ringmauer kleiner Orte: Stück 1,2 lang entlang der Drehung ry
M.ringmauer=(o,x,z,y,ry,e)=>{const f=[e.stein,W1],c=Math.cos(ry),s=Math.sin(ry);for(const q of [0,PI]){const k=q?-1:1,a=x+s*.38*k,b=z+c*.38*k;if(e.lehm){M.bau(o,'lehmwand',a,y-.4,b,{r:ry+q,s:[1.22,2.35/2.25,1],f});M.bau(o,'brustwehr',a,y+1.95,b,{r:ry+q,s:[1.22,1,1],f});for(const m of [-.3,.3])M.bau(o,'zinne',a+c*m,y+2.23,b-s*m,{r:ry+q,f,s:1.1});}else{M.bau(o,'mauerwand',a,y,b,{r:ry+q,s:[1.22,.80,1],f,moos:e.moos});M.bau(o,'mauerkrone',a,y+1.92,b,{r:ry+q,s:[1.22,.9,1],f,moos:e.moos});}}M.bau(o,e.lehm?'lehmboden':'mauergang',x,y+1.94,z,{r:ry,s:[1.22,1,.8],f:[mul(e.stein,.9)]});};
// Stadtmauer: Stück der Länge L entlang der Drehung ry, zwei Lagen Stein, Wehrgang und Zinnen auf beiden Seiten. Alles über 2,3 liegt in o2 und verschwindet, wenn es dem Helden die Sicht nimmt.
const MH=2.28;M.stadtmauer=(o,o2,x,z,y,ry,L,n,e)=>{const f=[e.stein,W1],c=Math.cos(ry),s=Math.sin(ry),D=.86;for(const q of [0,PI]){const k=q?-1:1,a=x+s*D*k,b=z+c*D*k,r=ry+q;M.bau(o,'mauerwand',a,y-.1,b,{r,s:[L*1.02,1,1],f,moos:e.moos});M.bau(o2,'quaderwand',a,y+MH,b,{r,s:[L*1.02,1.75/2.25,1],f});M.bau(o2,'mauerkrone',a,y+4.0,b,{r,s:[L*1.02,1.1,1],f,moos:e.moos});
  if(n%5===2)M.bau(o2,'schiessscharte',a+s*.03*k,y+2.9,b+c*.03*k,{r,f});}for(const [u,h] of [[o,MH],[o2,4.02]])M.bau(u,'mauergang',x,y+h,z,{r:ry,s:[L*1.02,1,D*2],f:[mul(e.stein,.9)]});};
// Rundturm in zwei Teilen: Fuß (bleibt) und der Rest darüber
M.stadtturm=(o,o2,x,z,y,R,h,e)=>{M.bau(o,'turmrund',x,y,z,{s:[R,(MH+.3)/4,R],f:[e.stein,e.holz,W1],moos:e.moos});for(const r of [0,PI/8,PI/4,PI*3/8])M.bau(o,'mauergang',x,y+MH+.27+r*.01,z,{r,s:[R*1.48,1,R*1.48],f:[mul(e.stein,.9)]});M.rundturm(o2,x,z,y+MH+.25,R,h-MH-.25,e);};
// Stadttor: Torbogen mit Wehrgeschoss zwischen zwei großen Rundtürmen, quer zur Drehung ry
M.stadttor=(o1,o,x,z,y,ry,e)=>{const f=[e.stein,e.holz],c=Math.cos(ry),s=Math.sin(ry),P=(t,n)=>[x+c*t+s*n,z-s*t+c*n];for(const n of [-.62,.62]){const [a,b]=P(0,n);M.bau(o,'torbogen',a,y,b,{r:ry,f,moos:e.moos});}
 for(const q of [1,-1]){const r=q>0?ry:ry+PI;for(let i=-2;i<=2;i++){const [a,b]=P(i,q*1.22);M.bau(o,'quaderwand',a,y+4.05,b,{r,f,s:[1.02,.9,1]});M.bau(o,'mauerkrone',a,y+6.05,b,{r,f});if(i&1){const [u,v]=P(i*1.1,q*1.25);M.bau(o,'burgfenster',u,y+4.35,v,{r,f});}}const [a,b]=P(0,q*1.34);M.bau(o,'banner',a,y+5.7,b,{r,s:.95,f:[e.fahne,e.holz,[.95,.72,.25]]});for(const t of [-2.1,2.1]){const [u,v]=P(t,q*1.3);M.bau(o,'wandlaterne',u,y+2.95,v,{r,s:1.2});}}
 for(let i=-2;i<=2;i++){const [a,b]=P(i,0);M.bau(o,'mauergang',a,y+6.07,b,{r:ry,f:[mul(e.stein,.9)],s:[1.02,1,2.5]});}
 for(const t of [-4.55,4.55]){const [a,b]=P(t,0);M.stadtturm(o1,o,a,b,y-.3,2.15,8.4,{stein:mul(e.stein,1.03),dach:e.dach,holz:e.holz,dachh:4,fahne:e.fahne,moos:e.moos,dreh:ry+(t>0?.5:-.5)});}};
M.rundturm=(o,x,z,y,R,h,e)=>{const f=[e.stein,e.holz||[.42,.30,.18],e.trim||W1],n=Math.max(1,Math.round(h/4.4)),st=h/n;if(e.lehm){M.bau(o,'lehmturm',x,y,z,{s:[R,h/4,R],f});M.bau(o,'lehmkranz',x,y+h,z,{s:R,f});if(e.kuppel)M.bau(o,'kuppel',x,y+h+.2*R,z,{s:R*.86,f:[e.stein,e.trim,e.kuppel]});return;}
 for(let i=0;i<n;i++)M.bau(o,i?'turmrund':'turmrund',x,y+i*st,z,{s:[R*(i?.999:1),st/4,R*(i?.999:1)],f,r:i*.5,moos:e.moos});M.bau(o,'turmkranz',x,y+h,z,{s:[R,Math.min(1.1,.7+R*.35),R],f,moos:e.moos});
 const k=Math.max(3,Math.round(h/1.7));for(let i=0;i<k-1;i++){const a=(e.dreh||.4)+i*2.4;M.bau(o,'schiessscharte',x+Math.sin(a)*R*1.0,y+1.3+i*(h-2)/Math.max(1,k-2),z+Math.cos(a)*R*1.0,{r:a,f});}
 if(e.dach){M.bau(o,'kegeldach',x,y+h+.20,z,{s:[R*.98,e.dachh||2.2,R*.98],f:[e.dach,e.holz||HZ],moos:e.moos});if(e.fahne)M.bau(o,'fahne',x,y+h+.1+(e.dachh||2.2),z,{f:[e.fahne]});}};
// Bergfried mit vier Ecktürmen
// Wohnflügel auf der Burg: Steinmauern mit steilem Schieferdach
M.palas=(o,x,z,w,d,y,h,e)=>{const f=[e.stein,e.holz,e.trim];seiten(x,z,w,d,(s,L,p,r)=>{for(let i=0;i<L;i++){const [a,c]=p(i+.5,0);M.bau(o,'quaderwand',a,y,c,{r,f,s:[1,h/2.25,1]});}for(let i=0;i<Math.floor(L/2.5);i++){const [a,c]=p((i+.5)*2.5+.3,.03);M.bau(o,'burgfenster',a,y+h*.45,c,{r,f});}});M.dach(o,x,z,w,d,y+h,'schindel',{dach:e.dach,holz:e.holz,putz:e.stein,giebel:'stein',steil:1.35,ov:.2});};
M.burg=(o,b,y,e)=>{b._by=y;const x=b.x,z=b.y,w=b.w,d=b.h,cx=x+w/2,cz=z+d/2,H=e.h,gr=w>20,k=gr?4:2,hh=H/k,f=[e.stein,e.holz,e.trim],zf=z+d;
 seiten(x,z,w,d,(s,L,p,r)=>{for(let i=0;i<L;i++)for(let j=0;j<k;j++){const [a,c]=p(i+.5,0);if(!j)M.bau(o,'mauerwand',a,y,c,{r,f,s:[1,hh/2.4,1],moos:e.moos});else M.bau(o,'quaderwand',a,y+j*hh-.02,c,{r,f,s:[1,hh/2.25,1]});}krone(o,p,L,r,y+H,f,0);const n=Math.max(1,Math.floor(L/3));for(let i=0;i<n;i++){const m=(i+.5)*L/n;if(s===0&&Math.abs(m-L/2)<(gr?2.6:1.6))continue;const [a,c]=p(m,.03);if(gr){M.bau(o,'burgfenster',a,y+H*.38,c,{r,f,s:1.2});M.bau(o,'burgfenster',a,y+H*.72,c,{r,f,s:1.2});}else M.bau(o,'burgfenster',a,y+H*.55,c,{r,f});}});
 for(let i=0;i<w;i++)for(let j=0;j<d;j++)M.bau(o,'mauergang',x+i+.5,y+H+.02,z+j+.5,{f:[mul(e.stein,.85)]});
 for(const [tx,tz] of [[x,z],[x+w,z],[x,zf],[x+w,zf]]){const auf=gr&&tz===zf&&G.SCHLOSS&&G.SCHLOSS.auf(b);if(auf){const Y=y+H+4.2;for(let i=-2;i<2;i++)for(let j=-2;j<2;j++)M.bau(o,'mauergang',tx+i+.5,Y+.32,tz+j+.5,{f:[mul(e.stein,.85)]});M.bau(o,'fahne',tx+(tx<cx?-1.5:1.5),Y+.3,tz+1.2,{s:1.5,f:[e.trim]});M.bau(o,'bogentuer',tx+(tx<cx?1:-1)*1.74,y+H,tz-1.74,{r:tx<cx?PI*.75:-PI*.75,f:[e.holz,e.holz,e.stein]});}M.rundturm(o,tx,tz,y-.3,gr?2.5:1.05,H+(gr?4.5:1.6),{stein:mul(e.stein,1.03),dach:auf?0:e.dach,holz:e.holz,dachh:gr?5:2.5,fahne:e.trim,moos:e.moos,dreh:tx<cx?-.6:.6});}
 if(gr){for(const q of [-6.5,6.5])M.rundturm(o,cx+q,zf+.2,y-.3,1.6,H+2.4,{stein:e.stein,dach:e.dach,holz:e.holz,dachh:3.6,fahne:e.trim,moos:e.moos,dreh:q<0?-.5:.5});for(const q of [-11,11]){M.bau(o,'banner',cx+q,y+H*.8,zf+.04,{s:1.6,f:[e.trim,e.holz,[.95,.72,.25]]});}
  for(const q of [-1,1]){const X=cx+q*11-4.5,Z=z+4.5;M.palas(o,X,Z,9,10,y+H,3.2,e);}}
 // Torbau
 seiten(cx-1.5,zf,3,.55,(s,L,p,r)=>{if(s===2)return;const n=s?1:3;for(let i=0;i<n;i++){const [a,c]=p((i+.5)*L/n,0);M.bau(o,'mauerwand',a,y,c,{r,f,s:[L/n,3.1/2.4,1]});if(!s)M.bau(o,'mauerkrone',a,y+3.1,c+.02,{r,f});}});M.bau(o,'mauergang',cx,y+3.12,zf+.27,{s:[3,1,.55],f});
 M.bau(o,'burgtor',cx,y,zf+.66,{f});for(const q of [-1,1]){M.bau(o,'wandlaterne',cx+q*1.28,y+1.75,zf+.58,{s:1.4});if(w>8)M.bau(o,'banner',cx+q*3.5,y+H*.86,zf+.04,{f:[e.trim,e.holz,[.95,.72,.25]]});}
 M.bau(o,'banner',cx,y+H-.35,zf+.04,{s:.72,f:[e.trim,e.holz,[.95,.72,.25]]});
 if(gr&&G.SCHLOSS&&G.SCHLOSS.auf(b))for(const [a,c] of [[cx,cz+3.45],[cx-11,z+14.55]])M.bau(o,'bogentuer',a,y+H+.04,c,{f:[e.holz,e.holz,e.stein]});
 const D=gr?8:Math.min(3.4,w-3,d-1),h2_=gr?8:3.3,dx=cx-D/2,dz=cz-.6-D/2,n=gr?8:3;if(gr){seiten(dx,dz,D,D,(s,L,p,r)=>{for(let j=0;j<3;j++)for(let i=0;i<n;i++){const [a,c]=p((i+.5)*D/n,0);M.bau(o,'quaderwand',a,y+H+j*h2_/3,c,{r,f,s:[D/n,h2_/3/2.25,1]});if(j===2)M.bau(o,'mauerkrone',a,y+H+h2_,c,{r,f});}for(const q of [2.2,5])for(const m of [.3,.7]){const [a,c]=p(D*m,.03);M.bau(o,'burgfenster',a,y+H+q,c,{r,f,s:1.2});}});for(const [q,k] of [[-1,-1],[1,-1],[-1,1],[1,1]])M.rundturm(o,cx+q*D/2,cz-.6+k*D/2,y+H-.1,1.15,h2_+2,{stein:mul(e.stein,1.03),dach:e.dach,holz:e.holz,dachh:3,moos:e.moos});for(let i=0;i<D;i++)for(let j=0;j<D;j++)M.bau(o,'mauergang',dx+i+.5,y+H+h2_+.02,dz+j+.5,{f});M.bau(o,'fahne',cx,y+H+h2_,cz-.6,{s:2.6,f:[e.trim]});return;}seiten(dx,dz,D,D,(s,L,p,r)=>{for(let i=0;i<n;i++){const [a,c]=p((i+.5)*D/n,0);M.bau(o,'quaderwand',a,y+H,c,{r,f,s:[D/n,h2_/2.25,1]});M.bau(o,'mauerkrone',a,y+H+h2_,c,{r,f,s:[D/n,1,1]});}const [a,c]=p(D/2,.03);M.bau(o,'burgfenster',a,y+H+1.5,c,{r,f});});M.bau(o,'mauergang',cx,y+H+h2_+.02,cz-.6,{s:[D,1,D],f});M.bau(o,'fahne',cx,y+H+h2_,cz-.6,{s:1.6,f:[e.trim]});};
return M;};
