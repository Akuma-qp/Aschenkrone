'use strict';
// ---------- Möbel und Deko aus Blender ----------
// Lädt modelle/moebel.bin + moebel_f.webp (gebaut mit werkzeuge/blender/moebel3d.py) und zeichnet gleiche Möbel gesammelt, mit Licht, Schatten und Nebel aus r3d.js.
// Fehlt eine Datei oder steht die Qualität auf „Niedrig“, zeichnet furnGeo in r3d.js wie bisher die alte Form.
window.AKF=function(api){
const F={tri:0,calls:0},{G,R,C}=api;let gl=null,ix=null,nd=null,ng=null,np={},Q=[],lp=null;
const VS='attribute vec4 aP;attribute vec4 aN;attribute vec2 aU;attribute vec3 iP;attribute vec3 iA;attribute vec3 iB;uniform mat4 uSVP;uniform float uSc;';
const VM=VS+'uniform mat4 uVP;varying vec3 vC;varying vec3 vN;varying vec3 vW;varying float vM;varying vec4 vS;varying vec3 vL;varying vec3 vLN;'+
 // Klasse je Punkt: +0 feste Farbe, +1 Hauptfarbe, +2 Akzentfarbe; +3 glänzend (Metall, Glasur), +6 leuchtet
 'void main(){float k=floor(aP.w*32767.0+0.5),g=floor(k/3.0+0.01),f=k-g*3.0;vec4 w=vec4(aP.xyz*uSc+iP,1.0);vW=w.xyz;vN=aN.xyz;vLN=vec3(0.0);vL=vec3(aU,0.0);vM=g;vC=f<0.5?vec3(1.0):f<1.5?iA:iB;vS=uSVP*w;gl_Position=uVP*w;}';
const VD=VS+'void main(){gl_Position=uSVP*vec4(aP.xyz*uSc+iP,1.0);}';
const FM='uniform sampler2D uMF;void main(){vec3 V=normalize(uCam-vW),gem=vec3(0.0);float m=7.0,a=1.0,wrap=0.08,gs=0.05,gx=16.0,g=floor(vM+0.5);vec3 col;float d=distance(vW,uCam);'+
 'if(uCut.z>0.0&&vW.y>uCutY){vec2 cq=(gl_FragCoord.xy-uCut.xy)/vec2(uCut.z*1.1,uCut.z*1.4);float cr=dot(cq,cq);if(cr<1.0&&1.0/gl_FragCoord.w<uCut.w){float dth=hs(floor(gl_FragCoord.xy*0.5));if(cr<0.6||dth>(cr-0.6)/0.4)discard;}}'+
 'float sh=uSOn>0.5?shadow():1.0;vec3 n=normalize(vN);if(dot(n,V)<0.0)n=normalize(n-2.0*dot(n,V)*V);vec3 l=texture2D(uMF,vL.xy).rgb;l*=l*vC*vC;{'+
 'if(g>1.5){gem+=l*0.5;l*=0.1;}else if(g>0.5){gs=0.28;gx=42.0;float e=0.5+0.5*reflect(-V,n).y;l*=0.72+0.75*smoothstep(0.35,0.95,e);}';
async function load(){const v=api.ver||'';const [b,im]=await Promise.all([fetch('./modelle/moebel.bin'+v).then(r=>{if(!r.ok)throw new Error('moebel');return r.arrayBuffer();}),new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>no(new Error('moebel_f'));i.src='./modelle/moebel_f.webp'+v;})]);
 const hl=new DataView(b).getUint32(4,true),h=JSON.parse(new TextDecoder().decode(new Uint8Array(b,8,hl)));nd={h,vb:new Uint8Array(b,8+hl,h.v*16),ib:new Uint8Array(b,8+hl+h.v*16,h.i*2),im};if(R.dispose)R.dispose();}
F.load=()=>lp||(lp=load().catch(e=>console.warn('Modell fehlt: moebel',e&&e.message)));
F.initGL=g=>{gl=g;ng=null;np={};Q=[];ix=g.getExtension('ANGLE_instanced_arrays');};
F.on=()=>!!(nd&&gl&&ix&&api.q()>0);
// Möbel einsammeln: false = kein Modell da, alte Form benutzen. x/z = linke obere Ecke des Felds
F.add=(mb,id,x,y,z)=>{const d=G.FDECO[id];if(!d||!F.on())return false;const v=d.sh+'_'+id.split('_').pop(),n=nd.h.r[v]?v:d.sh,r=nd.h.r[n];if(!r)return false;const S=G.SHP[d.sh],o=mb.furn||(mb.furn={}),a=C(d.c1),b=C(d.c2);
 (o[n]||(o[n]=[])).push(x+S.w/2,y,r[4]?z+.03:z+S.h/2,a[0],a[1],a[2],b[0],b[1],b[2]);return true;};
F.end=mb=>{if(!mb.furn)return null;const l=[];for(const k in mb.furn){const a=new Float32Array(mb.furn[k]),b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,a,gl.STATIC_DRAW);l.push({g:nd.h.r[k],b,n:a.length/9});}return l;};
F.free=l=>{if(l&&gl)for(const e of l)gl.deleteBuffer(e.b);};
F.draw=l=>{if(l)for(const e of l)Q.push(e);};
function gpu(){if(ng)return ng;ng={vb:gl.createBuffer(),ib:gl.createBuffer(),t:gl.createTexture()};gl.bindBuffer(gl.ARRAY_BUFFER,ng.vb);gl.bufferData(gl.ARRAY_BUFFER,nd.vb,gl.STATIC_DRAW);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ng.ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,nd.ib,gl.STATIC_DRAW);
 gl.activeTexture(gl.TEXTURE7);gl.bindTexture(gl.TEXTURE_2D,ng.t);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,nd.im);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);const an=gl.getExtension('EXT_texture_filter_anisotropic');if(an)gl.texParameterf(gl.TEXTURE_2D,an.TEXTURE_MAX_ANISOTROPY_EXT,4);gl.activeTexture(gl.TEXTURE0);return ng;}
function prog(q,sh){const k=(sh?'s':'m')+q;if(np[k]!==undefined)return np[k];try{let f=api.sfs;if(!sh){const FS=api.fs(q),i=FS.indexOf('void main()'),j=FS.indexOf('  float ndl=max(');if(i<0||j<0)throw new Error('Shader');f=FS.slice(0,i)+FM+FS.slice(j);}
 const mk=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(o));return o;},p=gl.createProgram();gl.attachShader(p,mk(gl.VERTEX_SHADER,sh?VD:VM));gl.attachShader(p,mk(gl.FRAGMENT_SHADER,f));['aP','aN','aU',0,'iP','iA','iB'].forEach((a,i)=>a&&gl.bindAttribLocation(p,i,a));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(p));
 const l={};for(let i=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS)-1;i>=0;i--){const a=gl.getActiveUniform(p,i).name;l[a]=gl.getUniformLocation(p,a);}gl.useProgram(p);for(const [u,t] of [['uSh',1],['uD0',5],['uD1',6],['uMF',7]])if(l[u])gl.uniform1i(l[u],t);return np[k]={p,l};}catch(e){console.error('Möbel-Shader',e);nd=null;if(R.dispose)R.dispose();return np[k]=null;}}
F.flush=(sh,cut)=>{const L=Q;Q=[];if(!L.length||!nd)return;const P=prog(sh?0:api.q(),sh);if(!P)return;const l=P.l,g=gpu(),uv=api.uv;gl.useProgram(P.p);
 if(sh)gl.uniformMatrix4fv(l.uSVP,false,uv.uSVPs);else{for(const k in uv){const x=uv[k],u=l[k];if(!u)continue;if(x.length===16)gl.uniformMatrix4fv(u,false,x);else if(x.length===1)gl.uniform1f(u,x[0]);else if(x.length===2)gl.uniform2fv(u,x);else if(x.length===3)gl.uniform3fv(u,x);else gl.uniform4fv(u,x);}
  gl.uniform1f(l.uStat,1);gl.uniform1f(l.uE,0);gl.uniform1f(l.uFl,0);gl.uniform4fv(l.uCut,cut?cut.c:[0,0,0,0]);if(cut)gl.uniform1f(l.uCutY,cut.y);gl.activeTexture(gl.TEXTURE7);gl.bindTexture(gl.TEXTURE_2D,g.t);gl.activeTexture(gl.TEXTURE0);}
 gl.disable(gl.CULL_FACE);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,g.ib);for(let i=0;i<7;i++)if(i!==3)gl.enableVertexAttribArray(i);for(let i=4;i<7;i++)ix.vertexAttribDivisorANGLE(i,1);
 for(const e of L){const b=e.g[2]*16;gl.bindBuffer(gl.ARRAY_BUFFER,g.vb);gl.vertexAttribPointer(0,4,gl.SHORT,true,16,b);gl.vertexAttribPointer(1,4,gl.BYTE,true,16,b+8);gl.vertexAttribPointer(2,2,gl.UNSIGNED_SHORT,true,16,b+12);gl.uniform1f(l.uSc,e.g[3]);
  gl.bindBuffer(gl.ARRAY_BUFFER,e.b);for(let i=0;i<3;i++)gl.vertexAttribPointer(4+i,3,gl.FLOAT,false,36,i*12);ix.drawElementsInstancedANGLE(gl.TRIANGLES,e.g[1],gl.UNSIGNED_SHORT,e.g[0]*2,e.n);F.tri+=e.g[1]/3*e.n;F.calls++;}
 for(let i=4;i<7;i++){ix.vertexAttribDivisorANGLE(i,0);gl.disableVertexAttribArray(i);}gl.useProgram(sh?api.progS():api.progM());};
return F;};
