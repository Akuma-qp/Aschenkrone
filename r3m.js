'use strict';
// ---------- Modelle aus Blender (Etappe Realismus) ----------
// Lädt fertige Modelle (modelle/*.bin + WebP-Texturen) und zeichnet sie mit Knochen, Relief und dem Licht, Schatten und Nebel aus r3d.js.
// Fehlt eine Datei oder ist ein Gerät zu schwach (Qualität „Niedrig“), zeichnet r3d.js wie bisher die alte Form.
window.AKM=function(api){
const M={ok:{},on:true},{G,R}=api;let gl=null,prog={},LU={},GPU={},queue=[],qs=[];const DATA={};
const PRE='attribute vec4 aP;attribute vec4 aN;attribute vec4 aT;attribute vec2 aU;attribute vec4 aJ;attribute vec4 aW;uniform mat4 uM;uniform mat4 uSVP;uniform float uSc;uniform vec4 uB[57];'+
 'vec3 bp(vec4 p){vec3 r=vec3(0.0);for(int k=0;k<4;k++){float w=k==0?aW.x:k==1?aW.y:k==2?aW.z:aW.w;if(w>0.0){int j=int((k==0?aJ.x:k==1?aJ.y:k==2?aJ.z:aJ.w)*3.0+0.5);r+=w*vec3(dot(uB[j],p),dot(uB[j+1],p),dot(uB[j+2],p));}}return r;}';
const VSM=PRE+'uniform mat4 uVP;uniform vec3 uTi[10];uniform vec4 uShl;varying vec3 vC;varying vec3 vN;varying vec3 vW;varying float vM;varying vec4 vS;varying vec3 vL;varying vec3 vLN;'+
 'void main(){float rg=floor(aP.w*32767.0+0.5);vec3 p=bp(vec4(aP.xyz*uSc,1.0)),n=normalize(bp(vec4(aN.xyz,0.0)));vec3 t=bp(vec4(aT.xyz,0.0));'+
 // Fell: Schalen wachsen entlang der Kämmrichtung (aT), Länge je Punkt in aN.w
 ' if(uShl.y>0.0){float s=uShl.x;p+=(n*(1.0-0.35*s)+t*(0.25+0.9*s))*s*aN.w*uShl.y;}'+
 ' vec4 w=uM*vec4(p,1.0);vW=w.xyz;vN=mat3(uM[0].xyz,uM[1].xyz,uM[2].xyz)*n;vLN=mat3(uM[0].xyz,uM[1].xyz,uM[2].xyz)*t;vL=vec3(aU,aT.w);vM=rg<5.5?rg:rg<7.5?3.0:rg<8.5?4.0:5.0;vC=uTi[int(rg)];vS=uSVP*w;gl_Position=uVP*w;}';
const VSS=PRE+'void main(){gl_Position=uSVP*(uM*vec4(bp(vec4(aP.xyz*uSc,1.0)),1.0));}';
const MAIN='uniform sampler2D uMF;uniform sampler2D uMN;uniform vec4 uShl;void main(){vec3 V=normalize(uCam-vW),gem=vec3(0.0);float m=7.0,a=1.0,wrap=0.1,gs=0.03,gx=14.0,rg=floor(vM+0.5);vec3 col,alb=vC;float d=distance(vW,uCam);float sh=uSOn>0.5?shadow():1.0;'+
 'vec3 tx=texture2D(uMF,vL.xy).rgb,nt=texture2D(uMN,vL.xy).rgb;vec3 n=normalize(vN);if(!gl_FrontFacing&&rg>3.5&&rg<4.5)n=-n;{'+
 'bool hair=rg>3.5&&rg<4.5;if(hair&&nt.b<0.32+0.3*hs(gl_FragCoord.xy))discard;'+
 'vec3 l=tx*tx*vC*vC;float occ=1.0;'+
 'if(rg>4.5){float q=distance(vL.xy,vec2(0.8125,0.0625)),g=dot(tx,vec3(0.34));if(q<0.0235)l=g<0.85?g*g*vC*vC*3.4:tx*tx;else if(q<0.09)l=tx*tx;}'+
 'if(uShl.y>0.0){'+   // Fell-Schalen: feine Haare als Muster, unten dunkler
 ' vec2 q=vL.xy*uShl.z;float h=vn(q*0.42)*0.4+vn(q)*0.6;h=smoothstep(0.18,0.82,h);if(uShl.x>0.0&&h<uShl.x*(0.92+0.1*uShl.x))discard;occ=mix(0.42,1.12,uShl.x);l*=occ*(0.8+0.4*h);wrap=0.35;gs=0.05;gx=10.0;}'+
 'else if(!hair){vec3 T=normalize(vLN-n*dot(n,vLN)),b=cross(n,T)*(vL.z>0.0?1.0:-1.0);vec2 nm=nt.xy*2.0-1.0;n=normalize(T*nm.x+b*nm.y+n*sqrt(max(0.05,1.0-dot(nm,nm))));}'+
 'if(rg<0.5){wrap=0.28;gs=0.16;gx=18.0;float th=dot(n,uSun);l*=mix(vec3(1.0),vec3(1.16,0.93,0.86),smoothstep(0.55,0.0,abs(th-0.08)));}'+  // Haut: rötlicher Übergang ins Dunkle
 'else if(hair){vec3 t=normalize(cross(n,vec3(n.z,0.0,-n.x)+1e-4)),hh=normalize(uSun+V);float th=dot(t,hh);gem+=l*uSunC*pow(max(0.0,1.0-th*th),36.0)*0.55*sh;wrap=0.35;gs=0.02;}'+
 'else if(rg>2.5&&rg<3.5){gs=0.22;gx=26.0;if(tx.r>0.6&&tx.g>0.6){gs=0.9;gx=160.0;}}else if(rg>4.5){gs=0.9;gx=160.0;gem+=l*uShl.w;}else if(uShl.w>1.5){float bk=max(0.0,dot(-V,uSun));wrap=0.45;gem+=l*vec3(1.5,0.75,0.4)*uSunC*(0.35*max(0.0,-dot(n,uSun))+bk*bk*0.8)*sh;}';
function initGL(g){gl=g;prog={};LU={};GPU={};ng=null;np={};ix=g.getExtension('ANGLE_instanced_arrays');if(g.getParameter(g.MAX_VERTEX_ATTRIBS)<8||g.getParameter(g.MAX_COMBINED_TEXTURE_IMAGE_UNITS)<16)ix=null;}
function getP(q,sh){const k=(sh?'s':'m')+q;if(prog[k]!==undefined)return prog[k];try{const FS=api.fs(q);let f;if(sh)f=api.sfs;else{const i=FS.indexOf('void main()'),j=FS.indexOf('  float ndl=max(');if(i<0||j<0)throw new Error('Shader');f=FS.slice(0,i)+MAIN+FS.slice(j);}
 const mk=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(o));return o;};const p=gl.createProgram();gl.attachShader(p,mk(gl.VERTEX_SHADER,sh?VSS:VSM));gl.attachShader(p,mk(gl.FRAGMENT_SHADER,f));['aP','aN','aT','aU','aJ','aW'].forEach((a,i)=>gl.bindAttribLocation(p,i,a));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(p));
 const n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS),l={};for(let i=0;i<n;i++){const a=gl.getActiveUniform(p,i).name;l[a.replace('[0]','')]=gl.getUniformLocation(p,a);}LU[k]=l;gl.useProgram(p);for(const [u,t] of [['uSh',1],['uD0',5],['uD1',6],['uMF',7],['uMN',8]])if(l[u])gl.uniform1i(l[u],t);return prog[k]=p;}catch(e){console.error('Modell-Shader',e);M.on=false;return prog[k]=null;}}
// ---------- Laden ----------
async function load(n){const v=api.ver||'';const [b,f,r]=await Promise.all([fetch('./modelle/'+n+'.bin'+v).then(r=>{if(!r.ok)throw new Error(n);return r.arrayBuffer();}),img('./modelle/'+n+'_f.webp'+v),img('./modelle/'+n+'_n.webp'+v)]);
 const dv=new DataView(b),hl=dv.getUint32(4,true),h=JSON.parse(new TextDecoder().decode(new Uint8Array(b,8,hl)));DATA[n]={h,vb:new Uint8Array(b,8+hl,h.v*28),ib:new Uint8Array(b,8+hl+h.v*28,h.i*2),f,r};M.ok[n]=true;}
const img=u=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>no(new Error(u));i.src=u;});
// Frisuren und Bärte: kompaktes Format, benutzen die Texturen der Figur; r = [Start, Anzahl, erster Punkt]
async function loadHair(n){const r=await fetch('./modelle/'+n+'.bin'+(api.ver||''));if(!r.ok)throw new Error(n);const b=await r.arrayBuffer(),hl=new DataView(b).getUint32(4,true),h=JSON.parse(new TextDecoder().decode(new Uint8Array(b,8,hl))),v=h.v;let o=8+hl;
 const P=new Int16Array(b,o,v*3);o+=v*6;const U=new Uint16Array(b,o,v*2);o+=v*4;const ib=new Uint8Array(b,o,h.i*2);o+=h.i*2;const N=new Int8Array(b,o,v*3);o+=v*3;const J=new Uint8Array(b,o,v*2);o+=v*2;const W=new Uint8Array(b,o,v);
 const vb=new ArrayBuffer(v*28),s=new Int16Array(vb),u=new Uint16Array(vb),c=new Int8Array(vb),d=new Uint8Array(vb);for(let i=0;i<v;i++){const a=i*14,e=i*28;s[a]=P[i*3];s[a+1]=P[i*3+1];s[a+2]=P[i*3+2];s[a+3]=4;c[e+8]=N[i*3];c[e+9]=N[i*3+1];c[e+10]=N[i*3+2];c[e+12]=127;c[e+15]=127;u[a+8]=U[i*2];u[a+9]=U[i*2+1];d[e+20]=J[i*2];d[e+21]=J[i*2+1];d[e+24]=W[i];d[e+25]=255-W[i];}
 DATA[n]={h,vb:d,ib};M.ok[n]=true;}
let lp=null;M.load=()=>lp||(lp=Promise.all(['mensch','frau','kleid','wolf','drache','baer','keiler','ratte','fuchs'].map(n=>load(n).catch(e=>console.warn('Modell fehlt:',n,e&&e.message))).concat(['frisur_m','frisur_f'].map(n=>loadHair(n).catch(e=>console.warn('Modell fehlt:',n,e&&e.message)))).concat(loadNat().catch(e=>console.warn('Modell fehlt: natur',e&&e.message)))));
function gpu(n){let g=GPU[n];if(g)return g;const d=DATA[n];g=GPU[n]={h:d.h,vb:gl.createBuffer(),ib:gl.createBuffer(),t:[]};gl.bindBuffer(gl.ARRAY_BUFFER,g.vb);gl.bufferData(gl.ARRAY_BUFFER,d.vb,gl.STATIC_DRAW);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,g.ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,d.ib,gl.STATIC_DRAW);
 if(!d.f)return g;const an=gl.getExtension('EXT_texture_filter_anisotropic');for(const i of [d.f,d.r]){const t=gl.createTexture();gl.activeTexture(gl.TEXTURE7);gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,i);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);if(an)gl.texParameterf(gl.TEXTURE_2D,an.TEXTURE_MAX_ANISOTROPY_EXT,4);g.t.push(t);}gl.activeTexture(gl.TEXTURE0);return g;}
// ---------- Zeichnen (gesammelt am Ende der Szene) ----------
function bind(g,b){b=(b||0)*28;gl.bindBuffer(gl.ARRAY_BUFFER,g.vb);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,g.ib);const A=(i,n,t,z,o)=>gl.vertexAttribPointer(i,n,t,z,28,b+o);A(0,4,gl.SHORT,true,0);A(1,4,gl.BYTE,true,8);A(2,4,gl.BYTE,true,12);A(3,2,gl.UNSIGNED_SHORT,true,16);A(4,4,gl.UNSIGNED_BYTE,false,20);A(5,4,gl.UNSIGNED_BYTE,true,24);}
function setU(l,sh){const uv=api.uv;if(sh)gl.uniformMatrix4fv(l.uSVP,false,uv.uSVPs);else for(const k in uv){const x=uv[k],u=l[k];if(!u)continue;if(x.length===16)gl.uniformMatrix4fv(u,false,x);else if(x.length===1)gl.uniform1f(u,x[0]);else if(x.length===2)gl.uniform2fv(u,x);else if(x.length===3)gl.uniform3fv(u,x);else gl.uniform4fv(u,x);}}
M.flush=function(sh,cut){natFlush(sh,cut);const Q=queue;if(!Q.length)return;queue=[];const q=api.q(),p=getP(sh?0:q,sh);if(!p)return;const l=LU[(sh?'s':'m')+(sh?0:q)];gl.useProgram(p);gl.enableVertexAttribArray(4);gl.enableVertexAttribArray(5);
 setU(l,sh);
 if(!sh){gl.uniform1f(l.uStat,0);gl.uniform1f(l.uE,0);}let last=null;
 for(const e of Q){const g=gpu(e.n);if(g!==last){bind(g);last=g;gl.uniform1f(l.uSc,g.h.s);if(!sh){gl.activeTexture(gl.TEXTURE7);gl.bindTexture(gl.TEXTURE_2D,g.t[0]);gl.activeTexture(gl.TEXTURE8);gl.bindTexture(gl.TEXTURE_2D,g.t[1]);gl.activeTexture(gl.TEXTURE0);}}
  gl.uniformMatrix4fv(l.uM,false,e.M);gl.uniform4fv(l.uB,e.B);if(!sh){gl.uniform3fv(l.uTi,e.T);gl.uniform1f(l.uFl,e.fl);gl.uniform4f(l.uShl,0,0,1,e.gl||0);}
  for(const [s,c] of e.rg)gl.drawElements(gl.TRIANGLES,c,gl.UNSIGNED_SHORT,s*2);
  if(e.hr){const hg=gpu(e.hr[0]);for(const k of e.hr[1]){const x=hg.h.r[k];bind(hg,x[2]);if(!sh&&e.T2&&k[0]==='b')gl.uniform3fv(l.uTi,e.T2);gl.drawElements(gl.TRIANGLES,x[1],gl.UNSIGNED_SHORT,x[0]*2);}bind(g);}
  if(sh&&e.fur)gl.drawElements(gl.TRIANGLES,e.fur.rg[1],gl.UNSIGNED_SHORT,e.fur.rg[0]*2);
  if(!sh&&e.fur){const n=e.fur.n,[s,c]=e.fur.rg;for(let i=0;i<=n;i++){gl.uniform4f(l.uShl,i/n,e.fur.len,e.fur.dens,0);gl.drawElements(gl.TRIANGLES,c,gl.UNSIGNED_SHORT,s*2);}}}
 gl.disableVertexAttribArray(4);gl.disableVertexAttribArray(5);gl.useProgram(sh?api.progS():api.progM());};
// ---------- Knochen ----------
const Rx=a=>{const c=Math.cos(a),s=Math.sin(a);return[1,0,0,0,c,-s,0,s,c];},Ry=a=>{const c=Math.cos(a),s=Math.sin(a);return[c,0,s,0,1,0,-s,0,c];},Rz=a=>{const c=Math.cos(a),s=Math.sin(a);return[c,-s,0,s,c,0,0,0,1];};
const mm=(a,b)=>{const o=new Array(9);for(let i=0;i<3;i++)for(let j=0;j<3;j++)o[i*3+j]=a[i*3]*b[j]+a[i*3+1]*b[3+j]+a[i*3+2]*b[6+j];return o;},mv=(a,v)=>[a[0]*v[0]+a[1]*v[1]+a[2]*v[2],a[3]*v[0]+a[4]*v[1]+a[5]*v[2],a[6]*v[0]+a[7]*v[1]+a[8]*v[2]];
const nrm=v=>{const l=Math.hypot(v[0],v[1],v[2])||1;return[v[0]/l,v[1]/l,v[2]/l];};
function align(a,b){a=nrm(a);b=nrm(b);const v=[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],c=a[0]*b[0]+a[1]*b[1]+a[2]*b[2],k=1/(1+c);return[v[0]*v[0]*k+c,v[0]*v[1]*k-v[2],v[0]*v[2]*k+v[1],v[1]*v[0]*k+v[2],v[1]*v[1]*k+c,v[1]*v[2]*k-v[0],v[2]*v[0]*k-v[1],v[2]*v[1]*k+v[0],v[2]*v[2]*k+c];}
// Knochen = Drehung (Modellraum) um den Gelenkpunkt, der am Elternknochen hängt
const at=(b,p)=>{const v=mv(b.R,p);return[v[0]+b.t[0],v[1]+b.t[1],v[2]+b.t[2]];},bone=(par,R,h)=>{const p=par?at(par,h):h,v=mv(R,h);return{R,t:[p[0]-v[0],p[1]-v[1],p[2]-v[2]]};};
const put=(o,i,b)=>{for(let r=0;r<3;r++){o[i*12+r*4]=b.R[r*3];o[i*12+r*4+1]=b.R[r*3+1];o[i*12+r*4+2]=b.R[r*3+2];o[i*12+r*4+3]=b.t[r];}};
const sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]];const ALS={};
const figur=o=>o.dress||o.skirt&&o.fem?'kleid':o.fem?'frau':'mensch';
function aligns(J){const a={};for(const s of 'lr'){a['ua'+s]=align(sub(J.larm[s],J.uarm[s]),[0,-1,0]);a['la'+s]=align(sub(J.hand[s],J.larm[s]),[0,-1,0]);const sp=sub(J.foot[s],J.thigh[s]);a['th'+s]=align(sub(J.calf[s],J.thigh[s]),[sp[0]*.45,-1,0]);a['ca'+s]=align(sub(J.foot[s],J.calf[s]),[sp[0]*.45,-1,0]);}return a;}
// Welche Figuren schon ein echtes Modell haben (der Rest folgt in den nächsten Etappen)
M.can=o=>M.on&&M.ok[figur(o)]&&api.q()>0&&!(o.skel||o.zombie||o.mummy||o.vamp||o.moss||o.robe||o.plate||o.helm||o.hood||o.hat||o.cape||o.coat||o.turban||o.horns||o.beak||o.beakHat||o.crown||o.diadem||o.boneCrown||o.ears||o.tail||o.wings||o.skirt&&!o.fem||o.glasses||o.eye&&!o.eyeC);
M.char=function(o,W,s,px){const fn=figur(o),h=DATA[fn].h,J=h.j,AL=ALS[fn]||(ALS[fn]=aligns(J));const t=G.time,ph=(o.anim||0)*12,w=o.moving?1:0,sw=w?Math.sin(ph):0;
 const br=Math.sin(t*1.7+px*.1),bob=w?Math.abs(Math.cos(ph))*.028-.012:0,I=[1,0,0,0,1,0,0,0,1],O=new Float32Array(228);const swp=o.swing>0?1-o.swing/.22:0,tw=o.swing>0?Math.sin(swp*Math.PI*.9)*.35-.15:o.windup?.35:0,sd0=o.sdir===-1?-1:1;
 const drop=o.sitLegs?-.46:0,pe=bone(null,Ry(sw*.10),J.pelvis);pe.t[1]+=bob+drop-h.boden;pe.t[0]+=w?Math.sin(ph)*.018:Math.sin(t*.5+px)*.006;
 const lean=w?.07:0,sp=bone(pe,mm(Ry(-sw*.03+tw*.3*sd0),Rx(lean*.6+br*.004)),J.spine),ch=bone(sp,mm(Ry(-sw*.13+tw*sd0),Rx(lean+br*.012)),J.chest);
 const look=w?0:Math.sin(t*.45+px*.013)*.22,nk=bone(ch,mm(Ry(look*.35),Rx(lean*.4)),J.neck),hd=bone(nk,mm(Ry(look),mm(Rx(-.02+br*.006),Rz(look*.12))),J.head);
 put(O,0,pe);put(O,1,sp);put(O,2,ch);put(O,3,nk);put(O,4,hd);
 for(const [s2,sg,oL] of [['l',1,1],['r',-1,0]]){let th,kb;if(o.sitLegs){th=1.45;kb=1.45;}else if(o.climb){const c=Math.sin(t*6)*sg;th=.45+c*.4;kb=.7+c*.35;}else{const p2=ph+(sg>0?0:Math.PI);th=w?Math.sin(p2)*(o.dress||o.skirt?.27:.46)+.04:0.015;kb=w?.12+Math.max(0,-Math.cos(p2))*(o.dress||o.skirt?.35:.85):.03;}
  const a=bone(pe,mm(Rx(-th),AL['th'+s2]),J.thigh[s2]),b=bone(a,mm(Rx(-(th-kb)),AL['ca'+s2]),J.calf[s2]),fa=o.sitLegs?0:Math.max(-.45,Math.min(.6,(kb-th)*.7)),f=bone(b,mm(Ry(sg*.09),Rx(fa)),J.foot[s2]);put(O,oL?13:14,a);put(O,oL?15:16,b);put(O,oL?17:18,f);}
 // Arme: gleiche Winkel wie in drawChar, damit Schläge und Treffer zeitgleich bleiben
 const wk=o.wkind&&o.wkind!=='none'?o.wkind:null,thr=wk==='spear'||wk==='halberd'||wk==='crossbow'||(wk&&wk.indexOf('tome')===0),lh=wk==='bow'||wk==='longbow';let rx=.12+sw*.5,sweep=0,wrx=-1.2;if(thr&&!o.swing)rx=-.6;if(o.windup){rx=-2.6;sweep=.3;}
 if(o.swing>0){const p=swp;rx=-1.45;sweep=thr?0:1.2-p*2.6;wrx=0;if(wk==='axe'||wk==='mace'||wk==='warhammer'){sweep=.15;rx=p<.35?-1.45-p/.35*1.5:-2.95+(p-.35)/.65*2.3;wrx=-.3;}else if(wk==='dagger'){sweep=.5-p;rx=-1.5-Math.sin(p*Math.PI)*.2;}else if(wk==='greatsword'||wk==='scythe'||wk==='flail'){sweep=1.7-p*3.4;rx=-1.3;}if(o.sdir===-1&&!thr)sweep=-sweep;else if(o.sdir===0&&!thr){sweep=.1;rx=p<.3?-1.45-p/.3*1.6:-3.05+(p-.3)/.7*2.6;wrx=-.3;}}
 let lx=o.climb?-2.7+Math.sin(t*6)*.4:o.windup?-1.2:o.sitLegs?-.9:-sw*.5+.05;if(o.climb){rx=-2.7-Math.sin(t*6)*.4;sweep=0;}if(o.sitLegs&&!(o.swing>0))rx=-.9;
 const abd=.17,el=o.climb?.2:o.sitLegs?.6:w?.28+Math.max(0,sw)*.4:.2,er=o.swing>0||o.windup?.08:wk?.34:w?.28+Math.max(0,-sw)*.4:.2;let WH=null;
 for(const [s2,sg,ax,e2,yw,oL] of [['l',1,rx,er,sweep,1],['r',-1,lx,el,0,0]]){const free=yw||(sg>0&&(o.swing>0||o.windup)),cl=bone(ch,mm(ch.R,Rz(sg*(free?.05:-.10))),J.clav[s2]),Rb=mm(mm(ch.R,Ry(yw)),mm(Rx(ax),Rz(free?0:sg*abd))),ua=bone(cl,mm(Rb,AL['ua'+s2]),J.uarm[s2]),Rl=mm(mm(Rb,Rz(free?0:-sg*.10)),Rx(-e2)),la=bone(ua,mm(Rl,AL['la'+s2]),J.larm[s2]),ha=bone(la,mm(mm(Rl,Ry(sg*-.35)),AL['la'+s2]),J.hand[s2]);
  put(O,oL?5:6,cl);put(O,oL?7:8,ua);put(O,oL?9:10,la);put(O,oL?11:12,ha);if((sg>0)!==lh)WH={p:at(ha,J.palm[s2]),R:Rl};}
 // Körperbau: Knochen quer zur Länge dicker oder schmaler (kräftig, muskulös, schlank), der Drehpunkt bleibt fest
 {const sc=(i,p,x,z)=>{for(let r=0;r<3;r++){const k=i*12+r*4;O[k+3]+=O[k]*p[0]*(1-x)+O[k+2]*p[2]*(1-z);O[k]*=x;O[k+2]*=z;}},b=o.build,f=o.fat||b==='fat',m=o.musc||b==='musc',s=b==='slim'||o.thin,br=b==='broad'||b==='stocky';
 if(f||m||s||br){const A=f?[1.17,1.30,1.15,1.26,1.08,1.14,1.14]:m?[1.03,1.04,1.05,1.05,1.11,1.12,1.22]:s?[.93,.92,.92,.90,.94,.93,.90]:[1.05,1.05,1.07,1.07,1.10,1.07,1.10],P=J.pelvis;sc(0,[0,0,P[2]],A[0],A[1]);sc(1,[0,0,J.spine[2]],A[2],A[3]);sc(2,[0,0,J.chest[2]],A[4],A[5]);
  for(const [q,k] of [['l',0],['r',1]]){sc(7+k,J.uarm[q],A[6],A[6]);sc(13+k,J.thigh[q],1+(A[6]-1)*.6,1+(A[6]-1)*.6);}}}
 const des=(c,k)=>{const l=c[0]*.3+c[1]*.6+c[2]*.1;return c.map(v=>v+(l-v)*k);},s0=api.C(o.skin||'#f1c27d'),lum=(s0[0]+s0[1]+s0[2])/3,sk=[s0[0]*.45+lum*1.22*.55,s0[1]*.45+lum*.97*.55,s0[2]*.45+lum*.81*.55],bd=api.C(o.body||'#3d6fb6'),lg=api.C(o.legs||'#4a3a2a'),hr=api.C(o.hair||'#3a2a1a'),ey=api.C(o.eyeC||'#4a3020'),T=new Float32Array(30);
 T.set([sk[0]*1.05,sk[1]*1.17,sk[2]*1.42],0);T.set(bd.map(v=>.05+v*1.12),3);T.set(lg.map(v=>.05+v*1.22),6);T.set([1,1,1],9);T.set(des(hr,.32).map(v=>.05+v*.95),12);T.set(ey,15);{const f=(c,a)=>c?des(api.C(c),.15).map((v,i)=>.04+v*.96/a[i]):[1,1,1];T.set(f(o.boots,[.44,.38,.33]),18);T.set(f(o.beltC,[.44,.37,.30]),21);T.set(des(api.C(o.browC||o.hair||'#3a2a1a'),.32).map(v=>.05+v*.95),24);T.set(o.eye2?api.C(o.eye2):ey,27);}
 const r=h.r,rg=[[0,r.beutel[0]+r.beutel[1]],r.braue],hn=o.fem||o.dress?'frisur_f':'frisur_m',hq=M.ok[hn]&&DATA[hn].h.r,hs=(o.hairStyle==='wild'?'messy':o.hairStyle)||(o.fem||o.dress?'long':'short'),hp=[];
 if(o.hair&&hs!=='bald'){if(hq){hp.push('kappe');if(hq[hs])hp.push(hs);else rg.push(r.haar);}else rg.push(r.haar);}
 let T2=null;if(o.beard&&!o.dress&&!o.fem){if(o.beard!==o.hair&&o.beard[0]==='#'){T2=T.slice();T2.set(des(api.C(o.beard),.32).map(v=>.05+v*.95),12);}const b='b_'+(o.beardS||'short');if(hq&&hq[b])hp.push(b);else if(r.bart)rg.push(r.bart);}
 queue.push({n:fn,M:W,B:O,T,fl:o.flash?1:0,rg,hr:hp.length?[hn,hp]:null,T2});
 return WH&&{lh,wrx:lh?-1.2:wk==='staff'?1.25:thr?-1.5:wrx,m:[WH.R[0],WH.R[3],WH.R[6],0,WH.R[1],WH.R[4],WH.R[7],0,WH.R[2],WH.R[5],WH.R[8],0,WH.p[0],WH.p[1],WH.p[2],1]};};
// ---------- Natur: Bäume, Büsche, Felsen, Gras als Instanzen (ein Zeichenaufruf je Sorte und Kachelblock) ----------
let nd=null,ng=null,np={},ix=null,nq=[];const NTX=['natur_f.webp','natur_n.webp','boden_gras.webp','boden_erde.webp'];
const NVS='attribute vec4 aP;attribute vec4 aN;attribute vec4 aT;attribute vec2 aU;attribute vec4 aW;attribute vec4 iA;attribute vec4 iB;attribute vec4 iC;uniform mat4 uSVP;uniform float uSc;uniform float uTime;'+
 'vec3 rt(vec3 v){float c=cos(iB.w),s=sin(iB.w);return vec3(c*v.x+s*v.z,v.y,c*v.z-s*v.x);}'+
 'vec4 wp(){vec3 p=rt(aP.xyz*uSc*iA.w*vec3(1.0,abs(iC.w),1.0));vec3 w=iA.xyz+p;float g=sin(uTime*1.3+iA.x*0.7+iA.z*0.5)+0.5*sin(uTime*2.9+w.x*2.1+w.z*1.7);w.xz+=vec2(0.8,0.5)*g*aW.x*0.035*min(iA.w,1.6);w.y+=aW.y*sin(uTime*3.7+w.x*5.0+w.z*4.0)*0.008;return vec4(w,1.0);}';
const NV=NVS+'uniform mat4 uVP;varying vec3 vC;varying vec3 vN;varying vec3 vW;varying float vM;varying vec4 vS;varying vec3 vL;varying vec3 vLN;void main(){float rg=floor(aP.w*32767.0+0.5);vec4 w=wp();vW=w.xyz;vN=rt(aN.xyz);vLN=rt(aT.xyz);vL=vec3(aU,aT.w);if(rg>1.5&&rg<2.5&&iC.x>0.5)rg=5.0;if(rg>2.5&&rg<3.5&&iC.x>0.5)rg=4.0;vM=rg+aN.w*0.9;vC=rg>0.5&&rg<1.5?iC.rgb:iB.rgb;vS=uSVP*w;gl_Position=uVP*w;}';
const NVSH=NVS+'varying vec2 vU;void main(){vU=aU;gl_Position=uSVP*wp();}';
const NF='uniform sampler2D uMF;uniform sampler2D uMN;void main(){vec3 V=normalize(uCam-vW),gem=vec3(0.0);float m=7.0,a=1.0,wrap=0.0,gs=0.02,gx=14.0,rg=floor(vM),ao=fract(vM)/0.9;vec3 col,alb=vC;float d=distance(vW,uCam);vec4 tx=texture2D(uMF,vL.xy);bool leaf=rg<0.5||(rg>2.5&&rg<4.5);if(leaf&&tx.a<mix(0.42,0.22,clamp(d/28.0,0.0,1.0)))discard;'+
 // Bäume vor der Figur werden wie bisher ausgeblendet
 'if(uCut.z>0.0&&vW.y>uCutY&&(rg<2.5||rg>4.5)){vec2 cq=(gl_FragCoord.xy-uCut.xy)/vec2(uCut.z*1.1,uCut.z*1.4);float cr=dot(cq,cq);if(cr<1.0&&1.0/gl_FragCoord.w<uCut.w){float dth=hs(floor(gl_FragCoord.xy*0.5));if(cr<0.6||dth>(cr-0.6)/0.4)discard;}}'+
 'float sh=uSOn>0.5?shadow():1.0;vec3 n=normalize(vN);vec3 t2=tx.rgb*tx.rgb,l=t2*vC*vC;{'+
 'if(leaf){if(rg>3.5)l=t2*mix(vec3(0.62,0.70,0.42),vC*vC,smoothstep(0.55,0.75,tx.b));l*=ao*(0.86+0.28*vn(vW.xz*0.9+vW.y));wrap=0.45;float bk=max(0.0,dot(-V,uSun));gem+=l*vec3(1.05,1.0,0.55)*uSunC*(bk*bk*bk*0.9+0.22*max(0.0,-dot(n,uSun)))*sh;}'+
 'else{vec3 nt=texture2D(uMN,vL.xy).xyz*2.0-1.0;vec3 T=normalize(vLN-n*dot(n,vLN)),b=cross(n,T)*(vL.z>0.0?1.0:-1.0);n=normalize(T*nt.x*1.3+b*nt.y*1.3+n*max(0.2,nt.z));l*=mix(0.35,1.0,ao);'+
 'if(rg>4.5){float k=smoothstep(0.35,0.75,n.y+0.55*(vn(vW.xz*4.0+vW.y*3.0)-0.5)+0.25*(vn(vW.xz*17.0)-0.5));l=mix(l,vec3(0.085,0.115,0.030)*(0.55+0.9*vn(vW.xz*38.0+vW.y*21.0)),k*0.85);}if(rg>1.5){gs=0.10;gx=20.0;}}';
const NIO=[[0,4,5122,true,0],[1,4,5120,true,8],[2,4,5120,true,12],[3,2,5123,true,16],[4,4,5121,true,20]],NAT=['aP','aN','aT','aU','aW','iA','iB','iC'];
async function loadNat(){const v=api.ver||'';const [b,...im]=await Promise.all([fetch('./modelle/natur.bin'+v).then(r=>{if(!r.ok)throw new Error('natur');return r.arrayBuffer();})].concat(NTX.map(n=>img('./modelle/'+n+v))));
 const hl=new DataView(b).getUint32(4,true),h=JSON.parse(new TextDecoder().decode(new Uint8Array(b,8,hl)));nd={h,vb:new Uint8Array(b,8+hl,h.v*24),ib:new Uint8Array(b,8+hl+h.v*24,h.i*2),im};M.ok.natur=true;if(R.dispose)R.dispose();}
function natGpu(){if(ng)return ng;ng={vb:gl.createBuffer(),ib:gl.createBuffer()};gl.bindBuffer(gl.ARRAY_BUFFER,ng.vb);gl.bufferData(gl.ARRAY_BUFFER,nd.vb,gl.STATIC_DRAW);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ng.ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,nd.ib,gl.STATIC_DRAW);const an=gl.getExtension('EXT_texture_filter_anisotropic');
 ng.t=nd.im.map((i,k)=>{const t=gl.createTexture();gl.activeTexture(gl.TEXTURE9+k);gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);const f=k?gl.RGB:gl.RGBA;gl.texImage2D(gl.TEXTURE_2D,0,f,f,gl.UNSIGNED_BYTE,i);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);const w=k<2?gl.CLAMP_TO_EDGE:gl.REPEAT;gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,w);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,w);if(an)gl.texParameterf(gl.TEXTURE_2D,an.TEXTURE_MAX_ANISOTROPY_EXT,k<2?2:6);return t;});gl.activeTexture(gl.TEXTURE0);return ng;}
M.natOn=()=>!!(M.on&&nd&&gl&&ix&&api.q()>0);
// Bodentexturen liegen auf Einheit 11 (Gras) und 12 (Erde); 0 = noch nicht geladen
M.ground=()=>{if(!M.natOn())return 0;natGpu();return 1;};
M.natNew=()=>M.natOn()?{}:null;
M.natAdd=(o,k,x,y,z,s,rot,c,b,hf)=>{(o[k]||(o[k]=[])).push(x,y,z,s,c[0],c[1],c[2],rot,b?b[0]:0,b?b[1]:0,b?b[2]:0,hf||1);return true;};
M.natEnd=o=>{if(!o)return null;const r=[];for(const k in o){const a=new Float32Array(o[k]),b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,a,gl.STATIC_DRAW);r.push({k,b,n:a.length/12});}return r;};
M.natFree=l=>{if(l&&gl)for(const e of l)gl.deleteBuffer(e.b);};
M.natDraw=(l,dd,sh)=>{if(l)for(const e of l){const gr=e.k==='gras'||e.k==='schilf'||e.k==='blume';const ki=e.k==='kies';if(sh&&(gr||ki)||ki&&dd>14)continue;const far=dd>(api.q()>1?15:6)||sh,n=gr?Math.ceil(e.n*Math.min(1,Math.max(.25,(R.fp?16:11)/Math.max(1,dd)))):e.n;nq.push({b:e.b,n,g:ki?nd.h.r.fels1_1:nd.h.r[e.k+(far&&nd.h.r[e.k+'_1']?'_1':'_0')]});}};
function natP(q,sh){const k=(sh?'s':'m')+q;if(np[k]!==undefined)return np[k];try{let f;if(sh)f=api.sfs.replace('void main(){','uniform sampler2D uMF;varying vec2 vU;void main(){if(texture2D(uMF,vU).a<0.4)discard;');else{const FS=api.fs(q),i=FS.indexOf('void main()'),j=FS.indexOf('  float ndl=max(');if(i<0||j<0)throw new Error('Shader');f=FS.slice(0,i)+NF+FS.slice(j);}
 const mk=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(o));return o;};const p=gl.createProgram();gl.attachShader(p,mk(gl.VERTEX_SHADER,sh?NVSH:NV));gl.attachShader(p,mk(gl.FRAGMENT_SHADER,f));NAT.forEach((a,i)=>gl.bindAttribLocation(p,i,a));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(p));
 const n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS),l={};for(let i=0;i<n;i++){const a=gl.getActiveUniform(p,i).name;l[a]=gl.getUniformLocation(p,a);}gl.useProgram(p);for(const [u,t] of [['uSh',1],['uD0',5],['uD1',6],['uMF',9],['uMN',10]])if(l[u])gl.uniform1i(l[u],t);return np[k]={p,l};}catch(e){console.error('Natur-Shader',e);nd=null;return np[k]=null;}}
function natFlush(sh,cut){const Q=nq;nq=[];if(!Q.length||!nd)return;const q=api.q(),P=natP(sh?0:q,sh);if(!P)return;const l=P.l,g=natGpu();gl.useProgram(P.p);setU(l,sh);gl.uniform1f(l.uSc,nd.h.s);if(sh)gl.uniform1f(l.uTime,G.time);else{gl.uniform1f(l.uStat,0);gl.uniform1f(l.uE,0);gl.uniform1f(l.uFl,0);gl.uniform4fv(l.uCut,cut?cut.c:[0,0,0,0]);if(cut)gl.uniform1f(l.uCutY,cut.y);}
 gl.disable(gl.CULL_FACE);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,g.ib);gl.bindBuffer(gl.ARRAY_BUFFER,g.vb);for(const [i,n,t,z,o] of NIO){gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,t,z,24,o);}for(let i=5;i<8;i++){gl.enableVertexAttribArray(i);ix.vertexAttribDivisorANGLE(i,1);}
 for(const e of Q){gl.bindBuffer(gl.ARRAY_BUFFER,e.b);for(let i=0;i<3;i++)gl.vertexAttribPointer(5+i,4,gl.FLOAT,false,48,i*16);ix.drawElementsInstancedANGLE(gl.TRIANGLES,e.g[1],gl.UNSIGNED_SHORT,e.g[0]*2,e.n);M.tri+=e.g[1]/3*e.n;M.by[e.g[0]]=(M.by[e.g[0]]||0)+e.g[1]/3*e.n;M.calls++;}
 for(let i=4;i<8;i++){if(i>4)ix.vertexAttribDivisorANGLE(i,0);gl.disableVertexAttribArray(i);}gl.useProgram(sh?api.progS():api.progM());}
M.tri=0;M.calls=0;M.by={};
// ---------- Wolf ----------
// Vierbeiner mit Fell. Je Tier: Grundfarbe der Textur (0 = grau), Helligkeit, Schrittweite, Schritttempo
const lp3=(a,b,t)=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t],cl=(v,a,b)=>v<a?a:v>b?b:v,ss=(a,b,x)=>{x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);};
const TIER={wolf:[0,1.78,1,11],baer:['#6b4423',1.28,.80,8],keiler:['#6b4a33',1.6,.85,12],ratte:['#8a7a6a',1.4,.95,15],fuchs:['#d2691e',1.15,1,12]};
M.wolf=(m,W,col,k)=>M.tier('wolf',m,W,col,k);
M.tier=function(tn,m,W,col,k){if(!M.on||!M.ok[tn]||!api.q())return false;const TR=TIER[tn],sm_=TR[2],h=DATA[tn].h,J=h.j,t=G.time,mv_=(m.mvg||0)>.3||m.moving?1:0,run=mv_&&(m.aggro||m.st==='chase')?1:0,ph=m.anim*TR[3],s=Math.sin(ph),O=new Float32Array(228),sd=(m.x||0)*.01,br=Math.sin(t*2.6+sd),dt=cl(t-(m._wt||t),0,.1),Z=m._wz||(m._wz={});m._wt=t;
 // Haltungen aus angriffe.js (m.act, m.arm), weich übernommen: jedes Körperteil läuft seinem Ziel nach, nichts springt
 const go=(n,v,r)=>Z[n]=(Z[n]||0)+(v-(Z[n]||0))*(1-Math.exp(-dt*r)),A=m.act,ak=A?A.k:m.wind>0||m.swing>0?m._bk||'':'',hit=A?(A.t>A.w?1:0):m.swing>0?1:0,wu=go('wu',ak==='howl'?0:m.arm?m.arm.w:m.wind>0?1-m.wind/(m.windMax||.4):0,14),bite=go('bi',m.swing>0||m.arm&&m.arm.s>0?1:0,30),jump=go('ju',Math.min(1,(m.jump||0)*3),16),howl=go('ho',ak==='howl'?(hit?1:.45):0,8);
 // rear: aufbäumen, Vordertatzen angezogen. gore: Stoß mit dem Kopf von unten nach oben (toss). pw: eine Tatze schlägt
 const up_=(ak==='rear'||ak==='stomp')&&!hit?m.arm?m.arm.w:1:0,rear=go('re',up_,hit?28:9),toss=go('to',ak==='gore'?(hit?(A&&A.t<A.w+.35?-.75:-.2):.35*wu):0,hit?26:10),pw=q=>go('p'+q,ak===(q>0?'clawL':'clawR')?(hit?-.5:1):0,18);
 const x=(p,q)=>[Math.abs(p[0])*q,p[1],p[2]],I=Rx(0);const bd=bone(null,mm(Ry(mv_*s*.035),Rx(mv_*Math.sin(ph*2)*.025-jump*.25+wu*.12)),J.body);bd.t[1]+=mv_*Math.abs(Math.cos(ph))*.022-.01-wu*.07;
 const hp=bone(bd,mm(bd.R,mm(Ry(-mv_*s*.09),Rx(-mv_*Math.sin(ph*2+.6)*.05*(1+run)))),J.hips),lk=mv_?0:Math.sin(t*.55+sd)*.35*Math.max(0,Math.sin(t*.21+sd)),low=((run||m.aggro?.30:0)+wu*.25-bite*.25)*(1-howl)-howl*.55+toss;
 const nk=bone(bd,mm(bd.R,mm(Ry(lk*.5),Rx(low+mv_*Math.sin(ph*2)*.03+br*.012))),J.neck),hd=bone(nk,mm(nk.R,mm(Ry(lk*.7),Rx(-low*.75-toss*.25-howl*.75+br*.01))),J.head),tw=Math.sin(t*(mv_?5:1.8)+sd)*(mv_?.14:.2),up=m.aggro?-.5:mv_?-.32:-.05;
 const t1=bone(hp,mm(hp.R,mm(Ry(tw),Rx(-up))),J.t1),t2=bone(t1,mm(t1.R,mm(Ry(tw*.8),Rx(-up*.6))),J.t2);[bd,hp,nk,hd,t1,t2].forEach((b,i)=>put(O,i,b));
 for(const q of [1,-1]){const L=q>0?0:1;{const a=ph+(q>0?0:Math.PI),sw=mv_*Math.sin(a)*(.42+run*.15)*sm_+jump*.6,lf=mv_*Math.max(0,Math.cos(a)),c=pw(q),lg=Math.min(1,Math.abs(c)+rear),u=bone(bd,mm(bd.R,Rx(-sw-lf*.12+wu*.25*(1-lg)-c*1.1-rear*.7)),x(J.fu,q)),l=bone(u,mm(u.R,Rx(-lf*.55-wu*.35*(1-lg)-Math.max(0,c)*.7-rear*(q>0?.8:.55))),x(J.fl,q)),f=bone(l,mm(l.R,Rx(lf*1.0+Math.max(0,-sw)*.35)),x(J.fp,q));put(O,6+L,u);put(O,8+L,l);put(O,10+L,f);}
  {const a=ph+(q>0?Math.PI:0),sw=mv_*Math.sin(a)*(.40+run*.15)*sm_-jump*.6,lf=mv_*Math.max(0,Math.cos(a)),u=bone(hp,mm(hp.R,Rx(-sw-lf*.25-wu*.2)),x(J.hu,q)),l=bone(u,mm(u.R,Rx(lf*.65+wu*.4)),x(J.hl,q)),f=bone(l,mm(l.R,Rx(-lf*.55-wu*.3+Math.max(0,-sw)*.2)),x(J.hp,q));put(O,12+L,u);put(O,14+L,l);put(O,16+L,f);}}
 const T=new Float32Array(18).fill(1);const ec=m.t&&m.t.eye?api.C(m.t.eye):m.boss?[1.5,.5,.3]:[1.15,1.1,1];if(TR[0]){const bc=api.C(TR[0]);T.set(col.map((v,i)=>cl(v/bc[i],.3,2.4)*TR[1]),3);}else T.set(col.map(v=>v*TR[1]),3);T.set(ec,15);const r=h.r,q=api.q();
 const d=Math.hypot(W[12]-api.uv.uCam[0],W[13]-api.uv.uCam[1],W[14]-api.uv.uCam[2]),n=Math.max(4,Math.round((q>1?18:10)*Math.min(1,7/d)));
 queue.push({n:tn,M:W,B:O,T,fl:m.hitT>0?1:0,rg:[[r.eyel[0],r.eyel[1]+r.eyer[1]+(r.nose?r.nose[1]:0)]],fur:{n,rg:r.fell,len:.1*(m.type==='jackal'||m.var==='hyena'?.6:m.type==='icewolf'?1.25:1),dens:430}});return true;};
// ---------- Drache ----------
// Körper und Flügel haben eigene Knochenlisten (je Aufruf passen 19), beide aus drache.bin. k = Größe. Haltungen aus angriffe.js (m.act, m.arm) werden mitbenutzt.
M.dragon=function(m,W,col,k){if(!M.on||!M.ok.drache||!api.q())return false;const h=DATA.drache.h,J=h.j,Q=h.w,t=G.time,mv_=m.mvg!=null?cl(m.mvg,0,1):m.moving?1:0,ph=(m.anim||0)*(m.boss?4.2:7),sd=(m.x0||(m.x0=Math.random()*9)),air=ss(.02,.35,m.jump||0);
 const dt=cl(t-(m._dt||t),0,.1);m._dt=t;const ak=m.act?m.act.k:m.wind>0||m.swing>0?m._bk||'bite':'',wu0=m.arm?m.arm.w:m.wind>0?1-m.wind/(m.windMax||.4):0,st0=m.arm?(m.arm.s>0?1:0):m.swing>0?1:0;
 const Z=m._dz||(m._dz={wu:0,hit:0,jaw:0,sp:0,cl:0,ag:0,fr:0,tq:0});const go=(n,v,r)=>{Z[n]+=(v-Z[n])*(1-Math.exp(-dt*r));return Z[n];};
 const fire=ak==='breath'||ak==='cast'||ak==='shot',claw=ak==='clawL'?1:ak==='clawR'?-1:0,wu=go('wu',wu0,12),hit=go('hit',st0,24),fr=fire&&(st0||m.act&&m.act.t>m.act.w)?1:0;
 const jaw=go('jaw',fr?.46:ak==='howl'||ak==='wings'?.5:wu0>.2?.42:st0?.12:.05+.03*Math.sin(t*1.3+sd),14),sp=go('sp',Math.max(air,ak==='wings'||ak==='howl'?1:ak==='stomp'||ak==='rear'?.7:wu0*.35),7),cw=go('cl',claw*(wu0+st0),16),ag=go('ag',m.aggro?1:0,3);
 const br=Math.sin(t*1.35+sd),O=new Float32Array(228),s=Math.sin(ph),bob=mv_*Math.sin(ph*2)*.018;
 const bd=bone(null,mm(Ry(mv_*s*.04),mm(Rx(-air*.18-wu*.05+hit*.05),Rz(mv_*s*.025))),J.body);bd.t[1]+=bob+br*.006-wu*.05;
 const hp=bone(bd,mm(bd.R,mm(Ry(-mv_*s*.09),Rz(-mv_*s*.03))),J.hips),lk=(1-mv_)*Math.sin(t*.42+sd)*.30*(1-ag*.7),bk=wu*(1-Math.abs(cw)*.6);
 // Hals: beim Ausholen zurück in ein enges S, beim Zubeißen und Feuerspeien nach vorn und unten; im Kampf etwas gesenkt
 const lo=ag*.16+.42*go('fr',fr,9)+hit*.42*(fire?0:1)+air*.15,n1=bone(bd,mm(bd.R,mm(Ry(lk*.4+mv_*s*.03),Rx(lo*.9-bk*.38+br*.010))),J.n1),n2=bone(n1,mm(n1.R,mm(Ry(lk*.5),Rx(lo*.9-bk*.10+br*.012))),J.n2),n3=bone(n2,mm(n2.R,mm(Ry(lk*.5),Rx(lo*.25+bk*.30))),J.n3),hd=bone(n3,mm(n3.R,mm(Ry(lk*.4),Rx(-lo*1.35+bk*.22-jaw*.16+br*.012))),J.head),jw=bone(hd,mm(hd.R,Rx(jaw)),J.jaw);
 // Schwanzhieb (Haltung spin): beim Ausholen zur einen Seite eingerollt, beim Schlag peitscht er nach
 const spn=ak==='spin',tq=go('tq',spn?(m.act&&m.act.t>m.act.w?-.62:.42*wu0):0,spn&&m.act&&m.act.t>m.act.w?26:9),ts=t*(mv_>.3?2.6:.9)+sd,tw=i=>Math.sin(ts-i*.75)*(.10+.05*i)*(1+ag*.35),tu=air*.12;let p=hp;const tl=['t1','t2','t3','t4'].map((n,i)=>p=bone(p,mm(p.R,mm(Ry(tw(i)*(1-Math.min(1,Math.abs(tq)*1.4))+tq*(1+i*.18)),Rx((i?.035:-.02)*Math.sin(ts*.6-i)+(i>1?-1:1)*.04*ag+tu*(i<2?1:-.6)))),J[n]));
 [bd,hp,n1,n2,n3,hd,jw,...tl].forEach((b,i)=>put(O,i,b));const mx=(a,q)=>[a[0]*q,a[1],a[2]];
 for(const q of [1,-1]){const L=q>0?0:1,pf=ph+(q>0?0:Math.PI),sw=mv_*Math.sin(pf)*.34,lf=mv_*Math.max(0,Math.cos(pf)),c=q*cw>0?Math.abs(cw):0,cu=c*(wu0>0&&!st0?1:-.35);
  const u=bone(bd,mm(bd.R,mm(Rx(-sw-lf*.16+wu*.10-cu*1.0-air*.5),Rz(q*cu*.18))),mx(J.fu,q)),l=bone(u,mm(u.R,Rx(sw*.35-lf*.45+cu*.35+air*.9)),mx(J.fl,q));put(O,11+L,u);put(O,13+L,l);
  const p2=ph+(q>0?Math.PI:0)+.35,s2=mv_*Math.sin(p2)*.30,l2=mv_*Math.max(0,Math.cos(p2)),u2=bone(hp,mm(hp.R,Rx(-s2-l2*.18+air*.55)),mx(J.hu,q)),b2=bone(u2,mm(u2.R,Rx(s2*.4+l2*.42+air*.35)),mx(J.hl,q));put(O,15+L,u2);put(O,17+L,b2);}
 // Flügel: zwischen angelegt (0) und gespreizt (1)
 const F=new Float32Array(228),fl=air>.05||ak==='wings'?Math.sin(t*(m.boss?7:12)+sd)*(.30+.25*sp)*sp:Math.sin(t*1.35+sd)*.02+mv_*s*.03,FD=[[.48,.40,-.78],[.04,.26,.96],[.10,-.10,-.99],[.12,-.30,-.95],[.10,-.55,-.84],[.03,-.80,-.60]];put(F,0,bd);
 for(const q of [1,-1]){const o=q>0?1:7,f=sp,mr=v=>[v[0]*q,v[1],v[2]],dr=(a,b,i,e,c)=>{const r=nrm(sub(b,a)),v=nrm(lp3(FD[i],r,ss(0,1,f*1.15-c)));return mm(mm(bd.R,Rz(q*e*fl)),align(nrm(mr(r)),nrm(mr(v))));};
  const ua=bone(bd,dr(Q.s,Q.e,0,1,0),mr(Q.s)),fa=bone(ua,dr(Q.e,Q.h,1,1.25,.05),mr(Q.e));put(F,o,ua);put(F,o+1,fa);for(let i=0;i<4;i++)put(F,o+2+i,bone(fa,dr(Q.h,Q.f[i],2+i,.8-i*.1,.1),mr(Q.h)));}
 const T=new Float32Array(30).fill(1),b0=[.76,.155,.135],tn=col.map((v,i)=>cl(.12+.88*v/b0[i],.35,2.6));T.set(tn,9);T.set(tn.map(v=>.35+v*.65),6);T.set([1.25,1.15,1],15);const r=h.r,W2=W.slice?W.slice():W;for(let i=0;i<12;i++)W2[i]=W[i]*k;
 if(J.maul){const q=lp3(at(hd,J.maul),at(jw,J.maul),.32),w=i=>W2[i]*q[0]+W2[4+i]*q[1]+W2[8+i]*q[2]+W2[12+i],T_=api.TILE||32,g=w(1)-(W[13]||0);m.maul=[w(0)*T_,w(2)*T_,Math.max(6,g*T_),t];}
 const e={n:'drache',M:W2,T,fl:m.hitT>0?1:0};queue.push(Object.assign({B:O,gl:1.4,rg:[[0,r.auger[0]+r.auger[1]]]},e),Object.assign({B:F,gl:2,rg:[[r.fluegelarm[0],r.haut[0]+r.haut[1]-r.fluegelarm[0]]]},e));return true;};
// ---------- Spinne, Skorpion, Echsen, Schlange ----------
// Werden erst geladen, wenn das erste Tier dieser Art zu sehen ist; bis dahin zeichnet r3d.js die alte Form. h.l = Knochenlisten (je Aufruf höchstens 19).
const wants={};M.want=n=>{if(M.ok[n])return true;if(!wants[n])wants[n]=load(n).catch(e=>console.warn('Modell fehlt:',n,e&&e.message));return false;};
// Gemeinsame Werte: mv Laufen 0..1, wu Ausholen, hit Zuschlagen, ag Kampfhaltung. m.arm und m.act kommen aus angriffe.js.
function haltung(m){const t=G.time,dt=cl(t-(m._mt||t),0,.1),Z=m._mz||(m._mz={mv:0,wu:0,hit:0,ag:0});m._mt=t;const go=(n,v,r)=>Z[n]+=(v-Z[n])*(1-Math.exp(-dt*r));if(m.x0==null)m.x0=Math.random()*9;
 return{t,sd:m.x0,ph:m.anim||0,mv:go('mv',m.mvg!=null?cl(m.mvg,0,1):m.moving?1:0,12),wu:go('wu',m.arm?m.arm.w:m.wind>0?1-m.wind/(m.windMax||.4):0,16),hit:go('hit',m.arm?(m.arm.s>0?1:0):m.swing>0?1:0,26),ag:go('ag',m.aggro?1:0,4),air:ss(.02,.35,m.jump||0)};}
const gross=(W,k)=>{const o=new Float32Array(W);for(let i=0;i<12;i++)o[i]=W[i]*k;return o;},fern=W=>Math.hypot(W[12]-api.uv.uCam[0],W[13]-api.uv.uCam[1],W[14]-api.uv.uCam[2]),spg=(p,q)=>[p[0]*q,p[1],p[2]];
// Farbe: Texturen sind neutral gemalt (Helligkeit g), die Artfarbe wird aufgelegt
const farbe=(col,g,ec)=>{const T=new Float32Array(30).fill(1),lu=col[0]*.3+col[1]*.55+col[2]*.15,c=col.map(v=>cl((v*.62+lu*.38)/g,.28,2.6));T.set(c,3);T.set(c,9);T.set(ec,15);T.set(c.map(v=>.45+v*.3),21);T.set([.52,.52,.52],18);return T;};
// Startpunkt für Gift, Netze und Feuer: m.maul (Skorpion: m.stachel) = [x, y, Höhe, Zeit] in Spielkoordinaten, wie beim Drachen
const SPITZE={spinne:['body',0,.24,.46],skorpion:['s5',0,.98,-.23],echse:['head',0,.40,.95],basilisk:['head',0,.40,.98],krokodil:['head',0,.21,1.25],schlange:['head',0,.055,.62],troll:['head',0,1.63,.47],golem:['head',0,1.66,.34],werwolf:['head',0,1.68,.67],geier:['head',0,.86,.60],phoenix:['head',0,.86,.48],harpyie:['head',0,1.57,.18],greif:['head',0,1.15,.99],fledermaus:['head',0,.61,.33],wespe:['abd',0,.30,-.78],muecke:['head',0,.33,.36]};
function teile(n,m,W,k,b,T,o){const h=DATA[n].h,r=h.r,Mk=gross(W,k),sp=SPITZE[n],q=at(b[sp[0]],sp.slice(1)),w=i=>Mk[i]*q[0]+Mk[4+i]*q[1]+Mk[8+i]*q[2]+Mk[12+i],T_=api.TILE||32;m[n==='skorpion'||n==='wespe'?'stachel':'maul']=[w(0)*T_,w(2)*T_,Math.max(4,(w(1)-W[13])*T_),G.time];h.l.forEach((L,i)=>{const B=new Float32Array(228);L.forEach((a,j)=>put(B,j,b[a]));const rg=['leib','horn','auge'].map(a=>r[a+i]).filter(Boolean),f=o&&o.fur&&r['leib'+i]?{fur:Object.assign({rg:rg.shift()},o.fur)}:null;
  queue.push(Object.assign({n,M:Mk,B,T,fl:m.hitT>0?1:0,gl:o&&o.gl||0,rg},f));});return true;}
// Acht Beine in zwei Gruppen, die abwechselnd auftreten
function beine(b,J,H,seg,am){for(let i=0;i<4;i++)for(const q of [1,-1]){const s=q>0?'l':'r',p=H.ph*am.v+((i+(q>0?0:1))%2?Math.PI:0)+i*.35,sw=H.mv*Math.sin(p)*am.s+(1-H.mv)*Math.sin(H.t*1.1+i*1.7+q+H.sd)*.02,vo=i?0:am.f||0,lf=H.mv*Math.max(0,Math.cos(p))*am.h+vo+H.air*.35;
  const a=J['a'+i],k=J['b'+i],y=Math.atan2(k[2]-a[2],(k[0]-a[0])),dr=w=>mm(Ry(-y*q),mm(Rz(q*w),Ry(y*q)));let u=bone(b.body,mm(b.body.R,mm(Ry(-q*(sw+vo*.5)),dr(lf))),spg(a,q));b['a'+i+s]=u;u=bone(u,mm(u.R,dr(lf*.35-H.air*.5)),spg(k,q));b['b'+i+s]=u;if(seg>2)b['c'+i+s]=bone(u,mm(u.R,dr(-lf*.5)),spg(J['c'+i],q));}}
M.spinne=function(m,W,col,k){if(!M.on||!api.q()||!M.want('spinne'))return false;const J=DATA.spinne.h.j,H=haltung(m),b={},br=Math.sin(H.t*2+H.sd);
 b.body=bone(null,mm(Ry(H.mv*Math.sin(H.ph*14)*.03),Rx(-H.wu*.38+H.hit*.16)),[0,.3,-.1]);b.body.t[1]+=H.mv*Math.abs(Math.sin(H.ph*14))*.012+H.wu*.07-H.hit*.05;b.body.t[2]+=H.hit*.16-H.wu*.08;
 b.abd=bone(b.body,mm(b.body.R,mm(Ry(H.mv*Math.sin(H.ph*14+1)*.05),Rx(br*.018+H.wu*.30-H.ag*.06))),J.abd);
 for(const q of [1,-1]){const s=q>0?'l':'r';b['fang'+s]=bone(b.body,mm(b.body.R,mm(Rz(q*(H.wu*.22+H.ag*.05)),Rx(-H.wu*.75+H.hit*.25))),spg(J.fang,q));b['palp'+s]=bone(b.body,mm(b.body.R,mm(Ry(-q*.12*H.wu),Rx(Math.sin(H.t*(3+H.mv*6)+q*1.4)*.12-H.wu*.45))),spg(J.palp,q));}
 beine(b,J,H,3,{v:14,s:.24,h:.30,f:H.wu*.85-H.hit*.12});const n=Math.max(3,Math.round((api.q()>1?12:7)*Math.min(1,5/fern(W))));
 return teile('spinne',m,W,k,b,farbe(col,.28,m.boss?[1.8,.45,.35]:[1.1,.8,.8]),{gl:m.boss?1.2:.15,fur:{n,len:.1,dens:520}});};
M.skorpion=function(m,W,col,k){if(!M.on||!api.q()||!M.want('skorpion'))return false;const J=DATA.skorpion.h.j,H=haltung(m),b={};
 b.body=bone(null,mm(Ry(H.mv*Math.sin(H.ph*14)*.03),Rx(H.wu*.10-H.hit*.05)),J.body);b.body.t[1]+=H.mv*Math.abs(Math.sin(H.ph*14))*.008;b.body.t[2]+=H.hit*.08;let p=b.body;const tw=Math.sin(H.t*1.3+H.sd)*.05+H.mv*Math.sin(H.ph*7)*.04;
 for(let i=0;i<6;i++)p=b['s'+i]=bone(p,mm(p.R,mm(Ry(tw),Rx(-.10*H.wu*(i<4?1:-.5)+H.hit*(i<4?.19:-.10)+H.ag*.02+Math.sin(H.t*1.7-i*.5+H.sd)*.018))),J['s'+i]);
 for(const q of [1,-1]){const s=q>0?'l':'r',o=Math.max(0,Math.sin(H.t*.9+q*1.3+H.sd))*.12+H.wu*.45+H.ag*.14;let u=b['pa'+s]=bone(b.body,mm(b.body.R,mm(Ry(q*(H.wu*.30-H.hit*.10)+Math.sin(H.t*1.1+q)*.03),Rx(-H.ag*.10-H.wu*.28))),spg(J.pa,q));u=b['pb'+s]=bone(u,mm(u.R,mm(Ry(-q*H.wu*.25),Rx(-H.ag*.10))),spg(J.pb,q));u=b['pc'+s]=bone(u,u.R,spg(J.pc,q));b['pd'+s]=bone(u,mm(u.R,Ry(-q*(o-H.hit*.4*o))),spg(J.pd,q));}
 beine(b,J,H,2,{v:14,s:.24,h:.26});return teile('skorpion',m,W,k,b,farbe(col,.40,[1,.9,.8]),{gl:.1});};
// Echsen und Krokodil: Beine seitlich, der Körper schlängelt mit
M.kriech=function(tn,m,W,col,k){if(!M.on||!api.q()||!M.want(tn))return false;const J=DATA[tn].h.j,H=haltung(m),kr=tn==='krokodil',b={},ph=H.ph*(kr?8:9.5),s=Math.sin(ph),sl=H.t*.8+H.sd,br=Math.sin(H.t*1.6+H.sd);
 b.body=bone(null,mm(Ry(H.mv*s*.13),Rx(-H.air*.2-H.wu*.05)),J.body);b.body.t[1]+=br*.004+H.mv*Math.abs(Math.cos(ph))*.012-H.wu*.03;b.body.t[2]+=H.hit*.16-H.wu*.08;b.hips=bone(b.body,mm(b.body.R,Ry(-H.mv*s*.26)),J.hips);const lk=(1-H.mv)*Math.sin(H.t*.5+H.sd)*.28*(1-H.ag);
 b.neck=bone(b.body,mm(b.body.R,mm(Ry(-H.mv*s*.10+lk*.6),Rx(-H.ag*.06-H.wu*.30+H.hit*.14+br*.01))),J.neck);b.head=bone(b.neck,mm(b.neck.R,mm(Ry(-H.mv*s*.08+lk*.6),Rx(H.wu*.12-H.hit*.05))),J.head);b.jaw=bone(b.head,mm(b.head.R,Rx(H.wu*(kr?.62:.48)+H.ag*.05+H.hit*.08)),J.jaw);
 let p=b.hips;for(let i=1;i<5;i++)p=b['t'+i]=bone(p,mm(p.R,mm(Ry(H.mv*Math.sin(ph-i*.9)*.24+(1-H.mv)*Math.sin(sl-i*.7)*(.05+.02*i)),Rx(H.air*.1))),J['t'+i]);
 for(const q of [1,-1]){const n=q>0?'l':'r';for(const [u,l,pr,o] of [['fu','fl',b.body,q>0?0:Math.PI],['hu','hl',b.hips,q>0?Math.PI:0]]){const f=ph+o,sw=H.mv*Math.sin(f)*.50,lf=H.mv*Math.max(0,Math.cos(f)),U=b[u+n]=bone(pr,mm(pr.R,mm(Ry(-q*sw),Rz(q*(lf*.34+H.air*.3)))),spg(J[u],q));b[l+n]=bone(U,mm(U.R,mm(Ry(q*sw*.45),Rz(-q*lf*.18))),spg(J[l],q));}}
 const lava=m.type==='salamander',T=farbe(col,kr?.27:.36,m.boss?[1.7,.6,.3]:[1.15,1.1,1]);return teile(tn,m,W,k,b,T,{gl:m.boss||lava?1.2:.12});};
M.schlange=function(m,W,col,k){if(!M.on||!api.q()||!M.want('schlange'))return false;const h=DATA.schlange.h,J=h.j,H=haltung(m),b={},dz=J.dz,up=cl(H.ag*.55+H.wu*.75-H.hit*.55+(1-H.mv)*.12,0,1.2),w=H.ph*8+H.t*.5+H.sd;
 // Windung je Abschnitt; der Vorderkörper richtet sich auf (PT), beim Ausholen zieht er sich zu einem S zusammen
 const PT=[-.35,.05,.55,.85,.75,.35],ya=[],pi=[];for(let i=0;i<17;i++){ya.push(Math.cos(w-i*.62)*(.85+.10*H.wu)*ss(-1,5,i)+(i<6?H.wu*Math.cos(i*1.15+.6)*.75:0));pi.push(i<6?PT[i]*up:0);}
 const P=[];P[9]=[0,0,J.z0-9*dz];const st=(i,q)=>{const c=Math.cos(pi[i])*dz*q;return[Math.sin(ya[i])*c,Math.sin(pi[i])*dz*q,Math.cos(ya[i])*c];};for(let i=8;i>=0;i--){const d=st(i,1);P[i]=[P[i+1][0]+d[0],P[i+1][1]+d[1],P[i+1][2]+d[2]];}for(let i=10;i<17;i++){const d=st(i,-1);P[i]=[P[i-1][0]+d[0],P[i-1][1]+d[1],P[i-1][2]+d[2]];}
 const mx=P.reduce((v,q)=>v+q[0],0)/17;for(const q of P){q[0]-=mx;q[2]+=.45;}
 for(let i=0;i<17;i++){const R=mm(Ry(i?(ya[i]+ya[i-1])/2:ya[0]),Rx(-(i?(pi[i]+pi[i-1])/2:pi[0]))),c=[0,.07,J.z0-i*dz],v=mv(R,c);b['b'+i]={R,t:[P[i][0]-v[0],P[i][1]+.07-v[1],P[i][2]+H.hit*.34*(1-i/17)-v[2]]};}
 b.head=bone(b.b0,mm(b.b0.R,mm(Ry(-ya[0]*.8+(1-H.mv)*Math.sin(H.t*.6+H.sd)*.2),Rx(pi[0]*1.0+H.wu*-.15))),J.head);b.jaw=bone(b.head,mm(b.head.R,Rx(Math.max(H.wu,H.hit)*.85)),J.jaw);return teile('schlange',m,W,k,b,farbe(col,.44,[1.2,1.1,1]),{gl:.2});};
// Zweibeiner: Troll (Keule rechts), Golem (beide Fäuste), Werwolf (Krallen, Schwanz). st Schrittweite, tp Tempo, vb Vorbeugen
const RIESE={troll:{st:.40,tp:7,vb:.10,g:.40},golem:{st:.34,tp:6,vb:.02,g:.44},werwolf:{st:.62,tp:9.5,vb:.24,g:.34}};
M.riese=function(tn,m,W,col,k){if(!M.on||!api.q()||!M.want(tn))return false;const J=DATA[tn].h.j,H=haltung(m),V=RIESE[tn],b={},ww=tn==='werwolf',go=tn==='golem',ph=H.ph*V.tp,s=Math.sin(ph),br=Math.sin(H.t*1.5+H.sd),lk=(1-H.mv)*(1-H.ag)*Math.sin(H.t*.45+H.sd)*.35,run=H.mv*H.ag,wu=H.wu,hi=H.hit;
 b.hips=bone(null,mm(Ry(H.mv*s*.10),Rz(-H.mv*s*.03)),J.hips);b.hips.t[1]+=H.mv*(Math.abs(Math.cos(ph))-.6)*.035-wu*.05-hi*.07-H.ag*(ww?.05:.01);
 const vb=V.vb+run*(ww?.28:.08)-wu*(go?.26:.20)+hi*(ww?.22:.42),tw=(go?0:ww?1:1)*(wu*.34-hi*.40);b.body=bone(b.hips,mm(b.hips.R,mm(Ry(-H.mv*s*.18-tw),mm(Rx(vb+br*.012),Rz(H.mv*s*.035)))),J.body);
 b.neck=bone(b.body,mm(b.body.R,mm(Ry(H.mv*s*.06+lk*.5+tw*.5),Rx(-vb*.45+br*.01))),J.neck);b.head=bone(b.neck,mm(b.neck.R,mm(Ry(lk*.6+tw*.4),Rx(-vb*.42-wu*.05))),J.head);b.jaw=bone(b.head,mm(b.head.R,Rx(go?wu*.18:Math.max(wu*.55,hi*.40)+H.ag*(ww?.12:.05)+Math.max(0,br)*.02)),J.jaw);
 for(const q of [1,-1]){const n=q>0?'l':'r',f=ph+(q>0?0:Math.PI),sl=go||q<0?1:ww?.25:.15,w=wu*sl,h=hi*sl,sw=H.mv*Math.sin(f)*(ww?.55:.38)*(1-Math.max(w,h)*.8);
  const ab=(ww?.10:.05)+H.ag*.10+br*.012+w*(ww?.75:.22),ua=b['ua'+n]=bone(b.body,mm(b.body.R,mm(Rz(q*ab),mm(Ry(ww?-q*h*.9:0),Rx(sw-vb*.55-H.ag*.12-w*(ww?1.1:2.35)-h*(ww?1.25:.75)-H.air*.8)))),spg(J.ua,q));
  const fa=b['fa'+n]=bone(ua,mm(ua.R,Rx(-.12-H.ag*(ww?.55:.20)-H.mv*(ww?.45:.15)-w*(go?.35:.75)+h*.10)),spg(J.fa,q));b['ha'+n]=bone(fa,mm(fa.R,mm(Rx(!ww&&!go&&q<0?.10+w*.35-h*.35:ww?-w*.4+h*.3:0),Ry(0))),spg(J.ha,q));
  const g=f+Math.PI,s2=H.mv*Math.sin(g)*V.st*(1+run*.25),lf=H.mv*Math.max(0,Math.cos(g)),kn=wu*.10+hi*.22+H.ag*(ww?.10:.03),th=b['th'+n]=bone(b.hips,mm(b.hips.R,mm(Rz(q*(H.ag*.05+hi*.05)),Rx(-s2-lf*.38-kn-H.air*.5+(q<0?hi*.25:-hi*.12)))),spg(J.th,q)),ca=b['ca'+n]=bone(th,mm(th.R,Rx(lf*(ww?.75:.80)+kn*1.9+Math.max(0,-s2)*.25+H.air*.8)),spg(J.ca,q));b['fo'+n]=bone(ca,mm(ca.R,Rx(-lf*.25-kn*.9+Math.max(0,s2)*-.12+Math.max(0,-s2)*.35)),spg(J.fo,q));}
 if(ww){const t=Math.sin(H.t*(1.6+run*4)+H.sd)*(.18+.1*run);b.t1=bone(b.hips,mm(b.hips.R,mm(Ry(t),Rx(run*.55+H.ag*.25))),J.t1);b.t2=bone(b.t1,mm(b.t1.R,mm(Ry(t*.9),Rx(run*.25))),J.t2);}
 // tieferen Fuß auf den Boden setzen
 let fy=9;for(const n of ['l','r'])for(const z of [-.05,.18])fy=Math.min(fy,at(b['fo'+n],[(n==='l'?1:-1)*J.fo[0],0,J.fo[2]+z])[1]);fy*=1-H.air;for(const n in b)b[n].t[1]-=fy;
 const T=farbe(col,V.g,go?[1.2,1.2,1.2]:m.boss?[1.7,.6,.35]:[1.1,1.05,1]);if(tn==='troll')T.set([1,1,1],21);const o={gl:m.boss||ww?1.3:.25};if(go)o.gl=1.45+.35*Math.sin(H.t*2.2+H.sd)+wu*.6;if(ww)o.fur={n:Math.max(4,Math.round((api.q()>1?15:8)*Math.min(1,7/fern(W)))),len:.1,dens:470};return teile(tn,m,W,k,b,T,o);};
// Fliegende Kreaturen. fq Schlagtempo, am Ausschlag, sl Gleiten (Pausen zwischen den Schlägen), fo Flügel am Boden anlegen
const FLUG={geier:{fq:7,am:.55,sl:1,g:.34},phoenix:{fq:6,am:.50,sl:.5,g:.40},harpyie:{fq:7.5,am:.60,sl:.2,g:.34},greif:{fq:6,am:.55,sl:0,fo:1,g:.44},fledermaus:{fq:17,am:.62,sl:.25,g:.34},wespe:{fq:75,am:.55,sl:0,g:.62},muecke:{fq:80,am:.6,sl:0,g:.24}};
M.flieger=function(tn,m,W,col,k){if(!M.on||!api.q()||!M.want(tn))return false;const J=DATA[tn].h.j,H=haltung(m),V=FLUG[tn],b={},t=H.t,sd=H.sd,wu=H.wu,hi=H.hit,ins=tn==='wespe'||tn==='muecke',gr=tn==='greif',hp=tn==='harpyie',br=Math.sin(t*1.5+sd),ph=H.ph*10,s=Math.sin(ph),FT=t*V.fq+sd*7;
 const gl=V.sl?cl(.5+.9*Math.sin(t*.55+sd*2),0,1)*V.sl*(1-Math.max(wu,hi)):0,fly=V.fo?Math.max(H.air,wu*.8,hi*.5):1,fp=Math.sin(FT)*V.am*(1-gl*.85),bob=ins?Math.sin(t*3.1+sd)*.03:-Math.sin(FT-.5)*.045*(1-gl)*fly;
 const pit=gr?-wu*.32+hi*.12-H.air*.25+H.mv*Math.sin(ph*2)*.02:hp?H.mv*.42-wu*.25+hi*.30:ins?-.10+H.mv*.18-wu*.35+hi*.30:H.mv*.10-wu*.40+hi*.35-(1-H.mv)*(1-gl)*.18;
 const root=hp?'hips':'body',R0_=mm(Ry(gr?H.mv*s*.035:Math.sin(t*.7+sd)*.05),mm(Rx(pit),Rz(ins||gr?0:Math.sin(t*.9+sd)*.06*(1-H.ag))));b[root]=bone(null,R0_,J[root]);b[root].t[1]+=bob+(gr?H.mv*Math.abs(Math.cos(ph))*.03:0)-hi*(ins||gr?0:.10);b[root].t[2]+=hi*.16-wu*.08;if(hp)b.body=bone(b.hips,mm(b.hips.R,Rx(-H.mv*.10+br*.012)),J.body);const bd=b.body,lk=(1-H.mv)*Math.sin(t*.6+sd)*.35*(1-H.ag);
 if(ins){b.head=bone(bd,mm(bd.R,mm(Ry(lk*.6),Rx(-pit*.6))),J.head);b.abd=bone(bd,mm(bd.R,Rx(-.08*br+wu*.75+hi*.55-H.ag*.10)),J.abd);}
 else{b.neck=bone(bd,mm(bd.R,mm(Ry(lk*.5),Rx(-pit*.45-wu*.12+hi*.25))),J.neck);b.head=bone(b.neck,mm(b.neck.R,mm(Ry(lk*.6),Rx(-pit*.50+wu*.10-hi*.10))),J.head);b.jaw=bone(b.head,mm(b.head.R,Rx(Math.max(wu*.55,hi*.30)+H.ag*.05)),J.jaw);
  if(J.tail)b.tail=bone(hp?b.hips:bd,mm((hp?b.hips:bd).R,mm(Ry(Math.sin(t*1.2+sd)*.08),Rx(-pit*.5+(hp?.35*H.mv:0)+fp*.10))),J.tail);}
 for(const q of [1,-1]){const n=q>0?'l':'r',f=V.fo?1-fly:0;let w;if(ins){w=bone(bd,mm(bd.R,mm(Ry(q*.10*Math.cos(FT)),Rz(q*(.25+fp)))),spg(J.w1,q));b['w1'+n]=b['w2'+n]=b['w3'+n]=w;}
  else{const up=wu*.65-hi*.55,a=(fp+up*.6)*(1-f),la=Math.sin(FT-.9)*V.am*(1-gl*.85)*.55*(1-f)-up*.10,lb=Math.sin(FT-1.7)*V.am*(1-gl*.85)*.45*(1-f);
   // angelegt: Flügel nach hinten gedreht, Federn hängen an der Flanke herunter, Arm verkürzt
   let R=mm(bd.R,Rz(q*(a+.12)));if(f>.01){const fo=mm(Ry(q*(1.38+.03*br)*f),Rx(-1.28*f)),e=1-.42*f;R=mm(mm(bd.R,mm(Rz(q*(a+.12)*(1-f)),fo)),[e,0,0,0,1,0,0,0,e]);}
   w=b['w1'+n]=bone(bd,R,spg(J.w1,q));w=b['w2'+n]=bone(w,mm(w.R,mm(Ry(q*(gl*.05+hi*.25)),Rz(q*la))),spg(J.w2,q));b['w3'+n]=bone(w,mm(w.R,mm(Ry(q*hi*.25),Rz(q*lb))),spg(J.w3,q));}
  if(gr){const go=(u,l,o,pr,am)=>{const g=ph+o,sw=H.mv*Math.sin(g)*am*(1+H.ag*.25),lf=H.mv*Math.max(0,Math.cos(g)),fr=u==='fu',c=fr?wu*.95-hi*.30:0,U=b[u+n]=bone(pr,mm(pr.R,Rx(-sw-lf*.2-c-H.air*.5+(fr?0:-pit*.9))),spg(J[u],q)),L=b[l+n]=bone(U,mm(U.R,Rx(fr?-lf*.55+wu*.6+H.air*.6:lf*.6)),spg(J[l],q));if(!fr)b['hp'+n]=bone(L,mm(L.R,Rx(-lf*.5)),spg(J.hp,q));};if(!b.hips){b.hips=bone(bd,mm(bd.R,mm(Ry(-H.mv*s*.08),Rx(-H.mv*Math.sin(ph*2+.6)*.05))),J.hips);const ts=Math.sin(t*1.7+sd)*.22;b.t1=bone(b.hips,mm(b.hips.R,mm(Ry(ts),Rx(.12+H.mv*.3))),J.t1);b.t2=bone(b.t1,mm(b.t1.R,mm(Ry(ts),Rx(.35))),J.t2);}go('fu','fl',q>0?0:Math.PI,bd,.46);go('hu','hl',q>0?Math.PI:0,b.hips,.42);}
  else if(!ins){const pr=hp?b.hips:bd,c=hi*1.1-wu*.25,dr=hp?.35:.9,z=Math.sin(t*2.3+q+sd)*.06;const T=b['th'+n]=bone(pr,mm(pr.R,Rx(dr*(1-hi)*(1-wu*.5)*(tn==='fledermaus'?.6:1)*(hp?H.mv+.2:1)-c*.9+z)),spg(J.th,q));if(J.ca){const C_=b['ca'+n]=bone(T,mm(T.R,Rx(.25+wu*.5-hi*.35+z)),spg(J.ca,q));if(J.fo)b['fo'+n]=bone(C_,mm(C_.R,Rx(.45-hi*.6)),spg(J.fo,q));}}}
 const T=farbe(col,V.g,m.boss?[1.7,.6,.35]:[1.1,1.05,1]);if(tn==='wespe'||tn==='muecke'){T.set([1.15,1.15,1.15],12);T.set([1,1,1],21);}if(tn==='phoenix')T.set([1.12,1.05,.95],15);if(!ins)T.set([1.1,1.02,.96],21);
 const o={gl:tn==='phoenix'?.55+.15*Math.sin(t*3+sd):m.boss?1.3:.2};if(!ins)o.fur={n:Math.max(3,Math.round((api.q()>1?11:6)*Math.min(1,5/fern(W)))),len:.1,dens:tn==='fledermaus'?520:430};return teile(tn,m,W,k,b,T,o);};
Object.assign(M,{initGL,DATA,push:e=>queue.push(e),mat:{Rx,Ry,Rz,mm,mv,bone,at,put,align,sub}});return M;};
