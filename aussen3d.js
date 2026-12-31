// aussen3d.js: Dinge im Freien aus modelle/aussen.bin (Zelte, Feuerstellen, Felder, Ruinen, Höhlen, Schreine, Pyramide), gebaut mit werkzeuge/blender/aussen_tex.py und aussen.py.
// Nutzt den Baukasten aus bau3d.js ein zweites Mal mit eigenem Bild. Hängt sich an M.bauNew/bauStueck/bauDraw/bauFree, r3d.js muss dafür nichts extra tun.
// Teil setzen: M.aus(mb.bau,name,x,y,z,{r,s,f,moos}); false = Modelle fehlen oder "Niedrig", dann die alte Form zeichnen.
// Flamme zeigen: M.flamme(x,y,z,Größe) in jedem Bild neu.
'use strict';
window.AKAUS=function(M,api){const {G}=api;let gl=null,FL=[],P=null,bf=null;
const A={ok:{},tri:0,calls:0,initGL(){},load:()=>Promise.resolve(),flush(){}};window.AKBAU(A,Object.assign({},api,{datei:'aussen'}));
const {initGL,load,flush,bauNew,bauStueck,bauDraw,bauFree,flushGh}=M;
M.initGL=g=>{gl=g;P=bf=null;initGL(g);A.initGL(g);};A.schneeig=(x,z)=>!!M.schneeig&&M.schneeig(x,z);
M.load=()=>Promise.all([load(),A.load()]);
M.flush=(sh,cut)=>{A.flush(sh,cut);M.tri+=A.tri;M.calls+=A.calls;A.tri=A.calls=0;flush(sh,cut);};
M.bauNew=nah=>{const o=bauNew(nah);if(o)o.aus=A.bauNew(nah);return o;};
M.bauStueck=function*(o){const l=yield*bauStueck(o),a=o&&o.aus?yield*A.bauStueck(o.aus):null;return a?{b:l,a}:l;};
M.bauDraw=(l,mat,fern)=>{if(l&&l.a){bauDraw(l.b,mat,fern);A.bauDraw(l.a,mat,fern);}else bauDraw(l,mat,fern);};
M.bauFree=l=>{if(l&&l.a){bauFree(l.b);A.bauFree(l.a);}else bauFree(l);};
M.ausDa=()=>!!A.ok.bau;
M.ausTeil=(k,mat,f)=>!!A.bauTeil&&A.bauTeil(k,mat,f);
M.aus=(o,k,x,y,z,e)=>{if(!o||!o.aus)return false;A.bau(o.aus,k,x,y,z,e);return true;};

// ---------- Flammen: eine zur Kamera gedrehte Fläche, Form aus aufsteigendem Rauschen ----------
const VS='attribute vec2 aP;uniform mat4 uVP;uniform vec4 uF;uniform vec2 uR;varying vec2 vU;void main(){vU=vec2(aP.x,aP.y);gl_Position=uVP*vec4(uF.xyz+vec3(uR.x*aP.x*0.62,aP.y*1.35-0.08,uR.y*aP.x*0.62)*uF.w,1.0);}';
const FS='precision mediump float;varying vec2 vU;uniform vec2 uZ;float h(vec2 p){return fract(sin(dot(mod(p,97.0),vec2(12.9898,78.233)))*4375.85);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.0-2.0*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}'+
 'void main(){float y=vU.y,t=uZ.x;vec2 q=vec2(vU.x*1.9+uZ.y,y*2.3-t*2.1);float a=n(q)*0.55+n(q*2.1+vec2(3.1,-t*1.3))*0.3+n(q*4.3+vec2(7.7,-t*2.2))*0.15;float x=vU.x+(a-0.5)*0.75*y+(n(vec2(t*1.6+uZ.y,1.0))-0.5)*0.35*y*y;'+
 'float w=0.60*pow(max(0.0,1.0-y),0.62)*smoothstep(-0.02,0.16,y)+0.02;float d=1.0-abs(x)/w;d=d*1.15-(1.0-a)*0.95*(0.35+y);float k=smoothstep(0.0,0.34,d)*(1.0-smoothstep(0.86,1.0,y));if(k<0.01)discard;'+
 'vec3 c=mix(vec3(0.95,0.17,0.02),vec3(1.0,0.50,0.07),smoothstep(0.02,0.38,d));c=mix(c,vec3(1.0,0.86,0.42),smoothstep(0.30,0.80,d)*(1.0-y*0.6));c*=1.0-0.35*smoothstep(0.10,0.0,y);gl_FragColor=vec4(c*k,k*0.72);}';
function prog(){if(P)return P;const mk=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(o));return o;},p=gl.createProgram();gl.attachShader(p,mk(gl.VERTEX_SHADER,VS));gl.attachShader(p,mk(gl.FRAGMENT_SHADER,FS));gl.bindAttribLocation(p,0,'aP');gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(p));
 P={p};for(const u of ['uVP','uF','uR','uZ'])P[u]=gl.getUniformLocation(p,u);bf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,bf);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,0,1,0,-1,1,1,1]),gl.STATIC_DRAW);return P;}
{const w0=M.waermen;M.waermen=()=>{w0();prog();};}
M.flamme=(x,y,z,s)=>{if(!gl||api.q()<1||!M.ok||!A.ok.bau)return false;FL.push([x,y,z,s]);return true;};
M.flushGh=()=>{const L=FL;FL=[];if(L.length)try{const l=prog(),c=api.uv.uCam;L.sort((a,b)=>Math.hypot(b[0]-c[0],b[2]-c[2])-Math.hypot(a[0]-c[0],a[2]-c[2]));gl.useProgram(l.p);gl.uniformMatrix4fv(l.uVP,false,api.uv.uVP);gl.bindBuffer(gl.ARRAY_BUFFER,bf);for(let i=1;i<5;i++)gl.disableVertexAttribArray(i);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,8,0);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);gl.disable(gl.CULL_FACE);
  for(const f of L){const dx=c[0]-f[0],dz=c[2]-f[2],d=Math.hypot(dx,dz)||1;gl.uniform4fv(l.uF,f);gl.uniform2f(l.uR,dz/d,-dx/d);gl.uniform2f(l.uZ,G.time%600,(f[0]*7.3+f[2]*3.1)%50);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);M.calls++;}
  gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);/* Mischen bleibt an: danach kommen Geister, Zauber und Funken */for(let i=1;i<4;i++)gl.enableVertexAttribArray(i);gl.useProgram(api.progM());}catch(e){console.error('Flammen',e);M.flamme=()=>false;gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);}
 if(flushGh)flushGh();};

// ---------- Aufbau größerer Dinge ----------
const h2=(a,b,c)=>{const s=Math.sin(a*127.1+b*311.7+c*74.7)*43758.5453;return s-Math.floor(s);},m3=(c,k)=>c.map(v=>v*k);
const HZ=[.62,.50,.40],SCH=[.10,.09,.09];
// Höhle, Schrein, Pyramide; gH(x,z) = Bodenhöhe. b._fl merkt sich die Flammen für r3d.js
M.ausBau=(o,b,cx,base,cz,gH)=>{if(!o||!o.aus)return false;const p=(k,x,y,z,e)=>A.bau(o.aus,k,x,y,z,e),zf=b.y+b.h,fl=b._fl=[];
 const fackel=(x,z)=>{const y=gH(x,z);p('fackel',x,y,z,{r:x,f:[HZ,[.55,.45,.36]]});fl.push([x,y+1.33,z,.34]);};
 if(b.kind==='cave'){base=Math.max(base,Math.min(gH(cx,zf+.15),base+1.6)-.06);const id=b.id,tief=id==='wolfden';if(id==='drachen'){const fz=zf+.1,f=[[.50,.42,.40],[3.6,1.2,.25],[.78,.70,.60]];p('drachentor',cx,base,fz,{s:2,f});p('schlund',cx,base-.05,fz-2.0,{f:[[.10,.03,.02]]});for(const q of [-1,1]){const x=cx+q*3.5,z=zf+3.4,y=gH(x,z);p('feuerkorb',x,y,z,{s:1.7,f:[[.42,.38,.36],SCH]});fl.push([x,y+.98,z,.95]);}fl.push([cx-.8,base+.12,fz-.9,.55],[cx+.8,base+.12,fz-.95,.6]);return true;}const k=tief?'hoehle2':b.x%8<4?'hoehle0':'hoehle1',rk=G.SAH?[1.04,.88,.68]:G.MOR&&!b.snow?[.70,.68,.66]:id==='mine'?[1.04,.92,.78]:b.snow?[1.0,1.04,1.10]:id==='banditcave'?[.98,.90,.80]:[.84,.82,.78];
  p(k,cx,base,cz,{f:[rk,[.05,.045,.04],m3(rk,.86)],moos:!b.snow&&!G.SAH&&id!=='mine'});
  if(b.snow&&!tief){p(k+'schnee',cx,base,cz,{f:[[1.06,1.13,1.28]]});if(id!=='dwarf')p('eiszapfen',cx,base+1.36,zf+.42,{});}
  if(id==='mine')p('stollen',cx,base,zf+.42,{f:[HZ]});
  if(id==='dwarf')p('zwergentor',cx,base,zf+.42,{f:[[.96,.96,1.0]]});
  if(id==='banditcave')p('raeuberbanner',cx+1.75,gH(cx+1.75,zf+.7),zf+.7,{f:[HZ,[.30,.28,.28]]});
  if(tief)p('knochen',cx+.1,gH(cx,zf+1.1),zf+1.2,{f:[[1.25,1.18,1.02]]});
  if(!tief)for(const q of [-1,1]){const x=cx+q*1.5,z=zf+.75;if(b.snow&&id!=='dwarf')p('eiskristall',x,gH(x,z),z,{r:q+b.x,s:q>0?1:.8,f:[id==='kristall'?[1.0,.86,1.25]:[.86,1.02,1.16]]});else fackel(x,z);}
  return true;}
 if(b.kind==='shrine'){const s=b.id==='mistgate'?[.62,.60,.66]:[.58,.50,.48];p('schrein',cx,base,cz,{f:[s,m3(s,1.22),m3(s,.82)]});for(const x of [b.x-.35,b.x+b.w+.35]){const z=zf+.45,y=gH(x,z);p('feuerschale',x,y,z,{f:[m3(s,1.1),[.35,.30,.28]]});fl.push([x,y+.70,z,.62]);}return true;}
 if(b.kind==='pyramid'){p('pyramide',cx,base,cz,{f:[[1.0,.94,.84],[1.18,1.02,.76],[1.6,1.42,1.12]]});return true;}
 return false;};
return M;};
