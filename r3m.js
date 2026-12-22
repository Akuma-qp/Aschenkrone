'use strict';
// ---------- Modelle aus Blender (Etappe Realismus) ----------
// Lädt fertige Modelle (modelle/*.bin + WebP-Texturen) und zeichnet sie mit Knochen, Relief und dem Licht, Schatten und Nebel aus r3d.js.
// Fehlt eine Datei oder ist ein Gerät zu schwach (Qualität „Niedrig“), zeichnet r3d.js wie bisher die alte Form.
window.AKM=function(api){
const M={ok:{},on:true},{G,R}=api;let gl=null,prog={},LU={},GPU={},queue=[],qs=[];const DATA={};
const PRE='attribute vec4 aP;attribute vec4 aN;attribute vec4 aT;attribute vec2 aU;attribute vec4 aJ;attribute vec4 aW;uniform mat4 uM;uniform mat4 uSVP;uniform float uSc;uniform vec4 uB[57];'+
 'vec3 bp(vec4 p){vec3 r=vec3(0.0);for(int k=0;k<4;k++){float w=k==0?aW.x:k==1?aW.y:k==2?aW.z:aW.w;if(w>0.0){int j=int((k==0?aJ.x:k==1?aJ.y:k==2?aJ.z:aJ.w)*3.0+0.5);r+=w*vec3(dot(uB[j],p),dot(uB[j+1],p),dot(uB[j+2],p));}}return r;}';
const VSM=PRE+'uniform mat4 uVP;uniform vec3 uTi[6];uniform vec4 uShl;varying vec3 vC;varying vec3 vN;varying vec3 vW;varying float vM;varying vec4 vS;varying vec3 vL;varying vec3 vLN;'+
 'void main(){float rg=floor(aP.w*32767.0+0.5);vec3 p=bp(vec4(aP.xyz*uSc,1.0)),n=normalize(bp(vec4(aN.xyz,0.0)));vec3 t=bp(vec4(aT.xyz,0.0));'+
 // Fell: Schalen wachsen entlang der Kämmrichtung (aT), Länge je Punkt in aN.w
 ' if(uShl.y>0.0){float s=uShl.x;p+=(n*(1.0-0.35*s)+t*(0.25+0.9*s))*s*aN.w*uShl.y;}'+
 ' vec4 w=uM*vec4(p,1.0);vW=w.xyz;vN=mat3(uM[0].xyz,uM[1].xyz,uM[2].xyz)*n;vLN=mat3(uM[0].xyz,uM[1].xyz,uM[2].xyz)*t;vL=vec3(aU,aT.w);vM=rg;vC=uTi[int(rg)];vS=uSVP*w;gl_Position=uVP*w;}';
const VSS=PRE+'void main(){gl_Position=uSVP*(uM*vec4(bp(vec4(aP.xyz*uSc,1.0)),1.0));}';
const MAIN='uniform sampler2D uMF;uniform sampler2D uMN;uniform vec4 uShl;void main(){vec3 V=normalize(uCam-vW),gem=vec3(0.0);float m=7.0,a=1.0,wrap=0.1,gs=0.03,gx=14.0,rg=floor(vM+0.5);vec3 col,alb=vC;float d=distance(vW,uCam);float sh=uSOn>0.5?shadow():1.0;'+
 'vec3 tx=texture2D(uMF,vL.xy).rgb,nt=texture2D(uMN,vL.xy).rgb;vec3 n=normalize(vN);if(!gl_FrontFacing&&rg>3.5&&rg<4.5)n=-n;{'+
 'bool hair=rg>3.5&&rg<4.5;if(hair&&nt.b<0.32+0.3*hs(gl_FragCoord.xy))discard;'+
 'vec3 l=tx*tx*vC*vC;float occ=1.0;'+
 'if(uShl.y>0.0){'+   // Fell-Schalen: feine Haare als Muster, unten dunkler
 ' vec2 q=vL.xy*uShl.z;float h=vn(q*0.42)*0.4+vn(q)*0.6;h=smoothstep(0.18,0.82,h);if(uShl.x>0.0&&h<uShl.x*(0.92+0.1*uShl.x))discard;occ=mix(0.42,1.12,uShl.x);l*=occ*(0.8+0.4*h);wrap=0.35;gs=0.05;gx=10.0;}'+
 'else if(!hair){vec3 T=normalize(vLN-n*dot(n,vLN)),b=cross(n,T)*(vL.z>0.0?1.0:-1.0);vec2 nm=nt.xy*2.0-1.0;n=normalize(T*nm.x+b*nm.y+n*sqrt(max(0.05,1.0-dot(nm,nm))));}'+
 'if(rg<0.5){wrap=0.28;gs=0.16;gx=18.0;float th=dot(n,uSun);l*=mix(vec3(1.0),vec3(1.16,0.93,0.86),smoothstep(0.55,0.0,abs(th-0.08)));}'+  // Haut: rötlicher Übergang ins Dunkle
 'else if(hair){vec3 t=normalize(cross(n,vec3(n.z,0.0,-n.x)+1e-4)),hh=normalize(uSun+V);float th=dot(t,hh);gem+=l*uSunC*pow(max(0.0,1.0-th*th),36.0)*0.55*sh;wrap=0.35;gs=0.02;}'+
 'else if(rg>2.5&&rg<3.5){gs=0.22;gx=26.0;if(tx.r>0.6&&tx.g>0.6){gs=0.9;gx=160.0;}}else if(rg>4.5){gs=0.9;gx=160.0;}';
function initGL(g){gl=g;prog={};LU={};GPU={};}
function getP(q,sh){const k=(sh?'s':'m')+q;if(prog[k]!==undefined)return prog[k];try{const FS=api.fs(q);let f;if(sh)f=api.sfs;else{const i=FS.indexOf('void main()'),j=FS.indexOf('  float ndl=max(');if(i<0||j<0)throw new Error('Shader');f=FS.slice(0,i)+MAIN+FS.slice(j);}
 const mk=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(o));return o;};const p=gl.createProgram();gl.attachShader(p,mk(gl.VERTEX_SHADER,sh?VSS:VSM));gl.attachShader(p,mk(gl.FRAGMENT_SHADER,f));['aP','aN','aT','aU','aJ','aW'].forEach((a,i)=>gl.bindAttribLocation(p,i,a));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(p));
 const n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS),l={};for(let i=0;i<n;i++){const a=gl.getActiveUniform(p,i).name;l[a.replace('[0]','')]=gl.getUniformLocation(p,a);}LU[k]=l;gl.useProgram(p);for(const [u,t] of [['uSh',1],['uD0',5],['uD1',6],['uMF',7],['uMN',8]])if(l[u])gl.uniform1i(l[u],t);return prog[k]=p;}catch(e){console.error('Modell-Shader',e);M.on=false;return prog[k]=null;}}
// ---------- Laden ----------
async function load(n){const v=api.ver||'';const [b,f,r]=await Promise.all([fetch('./modelle/'+n+'.bin'+v).then(r=>{if(!r.ok)throw new Error(n);return r.arrayBuffer();}),img('./modelle/'+n+'_f.webp'+v),img('./modelle/'+n+'_n.webp'+v)]);
 const dv=new DataView(b),hl=dv.getUint32(4,true),h=JSON.parse(new TextDecoder().decode(new Uint8Array(b,8,hl)));DATA[n]={h,vb:new Uint8Array(b,8+hl,h.v*28),ib:new Uint8Array(b,8+hl+h.v*28,h.i*2),f,r};M.ok[n]=true;}
const img=u=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>no(new Error(u));i.src=u;});
let lp=null;M.load=()=>lp||(lp=Promise.all(['mensch','wolf'].map(n=>load(n).catch(e=>console.warn('Modell fehlt:',n,e&&e.message)))));
function gpu(n){let g=GPU[n];if(g)return g;const d=DATA[n];g=GPU[n]={h:d.h,vb:gl.createBuffer(),ib:gl.createBuffer(),t:[]};gl.bindBuffer(gl.ARRAY_BUFFER,g.vb);gl.bufferData(gl.ARRAY_BUFFER,d.vb,gl.STATIC_DRAW);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,g.ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,d.ib,gl.STATIC_DRAW);
 const an=gl.getExtension('EXT_texture_filter_anisotropic');for(const i of [d.f,d.r]){const t=gl.createTexture();gl.activeTexture(gl.TEXTURE7);gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,i);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);if(an)gl.texParameterf(gl.TEXTURE_2D,an.TEXTURE_MAX_ANISOTROPY_EXT,4);g.t.push(t);}gl.activeTexture(gl.TEXTURE0);return g;}
// ---------- Zeichnen (gesammelt am Ende der Szene) ----------
function bind(g){gl.bindBuffer(gl.ARRAY_BUFFER,g.vb);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,g.ib);const A=(i,n,t,z,o)=>gl.vertexAttribPointer(i,n,t,z,28,o);A(0,4,gl.SHORT,true,0);A(1,4,gl.BYTE,true,8);A(2,4,gl.BYTE,true,12);A(3,2,gl.UNSIGNED_SHORT,true,16);A(4,4,gl.UNSIGNED_BYTE,false,20);A(5,4,gl.UNSIGNED_BYTE,true,24);}
M.flush=function(sh){const Q=queue;if(!Q.length)return;queue=[];const q=api.q(),p=getP(sh?0:q,sh);if(!p)return;const l=LU[(sh?'s':'m')+(sh?0:q)];gl.useProgram(p);gl.enableVertexAttribArray(4);gl.enableVertexAttribArray(5);const uv=api.uv;
 if(sh)gl.uniformMatrix4fv(l.uSVP,false,uv.uSVPs);else for(const k in uv){const x=uv[k],u=l[k];if(!u)continue;if(x.length===16)gl.uniformMatrix4fv(u,false,x);else if(x.length===1)gl.uniform1f(u,x[0]);else if(x.length===2)gl.uniform2fv(u,x);else if(x.length===3)gl.uniform3fv(u,x);else gl.uniform4fv(u,x);}
 if(!sh){gl.uniform1f(l.uStat,0);gl.uniform1f(l.uE,0);}let last=null;
 for(const e of Q){const g=gpu(e.n);if(g!==last){bind(g);last=g;gl.uniform1f(l.uSc,g.h.s);if(!sh){gl.activeTexture(gl.TEXTURE7);gl.bindTexture(gl.TEXTURE_2D,g.t[0]);gl.activeTexture(gl.TEXTURE8);gl.bindTexture(gl.TEXTURE_2D,g.t[1]);gl.activeTexture(gl.TEXTURE0);}}
  gl.uniformMatrix4fv(l.uM,false,e.M);gl.uniform4fv(l.uB,e.B);if(!sh){gl.uniform3fv(l.uTi,e.T);gl.uniform1f(l.uFl,e.fl);gl.uniform4f(l.uShl,0,0,1,0);}
  for(const [s,c] of e.rg)gl.drawElements(gl.TRIANGLES,c,gl.UNSIGNED_SHORT,s*2);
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
const sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]];let AL=null;
function aligns(J){const a={};for(const s of 'lr'){a['ua'+s]=align(sub(J.larm[s],J.uarm[s]),[0,-1,0]);a['la'+s]=align(sub(J.hand[s],J.larm[s]),[0,-1,0]);const sp=sub(J.foot[s],J.thigh[s]);a['th'+s]=align(sub(J.calf[s],J.thigh[s]),[sp[0]*.45,-1,0]);a['ca'+s]=align(sub(J.foot[s],J.calf[s]),[sp[0]*.45,-1,0]);}return a;}
// Welche Figuren schon ein echtes Modell haben (der Rest folgt in den nächsten Etappen)
M.can=o=>M.on&&M.ok.mensch&&api.q()>0&&!(o.skel||o.zombie||o.mummy||o.vamp||o.moss||o.robe||o.dress||o.fem||o.plate||o.helm||o.hood||o.hat||o.cape||o.coat||o.turban||o.horns||o.beak||o.beakHat||o.crown||o.diadem||o.boneCrown||o.ears||o.tail||o.wings||o.skirt||o.glasses||o.musc||o.fat||o.build==='fat'||o.eye&&!o.eyeC);
M.char=function(o,W,s,px){const h=DATA.mensch.h,J=h.j;if(!AL)AL=aligns(J);const t=G.time,ph=(o.anim||0)*12,w=o.moving?1:0,sw=w?Math.sin(ph):0;
 const br=Math.sin(t*1.7+px*.1),bob=w?Math.abs(Math.cos(ph))*.028-.012:0,I=[1,0,0,0,1,0,0,0,1],O=new Float32Array(228);const swp=o.swing>0?1-o.swing/.22:0,tw=o.swing>0?Math.sin(swp*Math.PI*.9)*.35-.15:o.windup?.35:0,sd0=o.sdir===-1?-1:1;
 const drop=o.sitLegs?-.46:0,pe=bone(null,Ry(sw*.10),J.pelvis);pe.t[1]+=bob+drop-h.boden;pe.t[0]+=w?Math.sin(ph)*.018:Math.sin(t*.5+px)*.006;
 const lean=w?.07:0,sp=bone(pe,mm(Ry(-sw*.03+tw*.3*sd0),Rx(lean*.6+br*.004)),J.spine),ch=bone(sp,mm(Ry(-sw*.13+tw*sd0),Rx(lean+br*.012)),J.chest);
 const look=w?0:Math.sin(t*.45+px*.013)*.22,nk=bone(ch,mm(Ry(look*.35),Rx(lean*.4)),J.neck),hd=bone(nk,mm(Ry(look),mm(Rx(-.02+br*.006),Rz(look*.12))),J.head);
 put(O,0,pe);put(O,1,sp);put(O,2,ch);put(O,3,nk);put(O,4,hd);
 for(const [s2,sg,oL] of [['l',1,1],['r',-1,0]]){let th,kb;if(o.sitLegs){th=1.45;kb=1.45;}else if(o.climb){const c=Math.sin(t*6)*sg;th=.45+c*.4;kb=.7+c*.35;}else{const p2=ph+(sg>0?0:Math.PI);th=w?Math.sin(p2)*.46+.04:0.015;kb=w?.12+Math.max(0,-Math.cos(p2))*.85:.03;}
  const a=bone(pe,mm(Rx(-th),AL['th'+s2]),J.thigh[s2]),b=bone(a,mm(Rx(-(th-kb)),AL['ca'+s2]),J.calf[s2]),fa=o.sitLegs?0:Math.max(-.45,Math.min(.6,(kb-th)*.7)),f=bone(b,mm(Ry(sg*.09),Rx(fa)),J.foot[s2]);put(O,oL?13:14,a);put(O,oL?15:16,b);put(O,oL?17:18,f);}
 // Arme: gleiche Winkel wie in drawChar, damit Schläge und Treffer zeitgleich bleiben
 const wk=o.wkind&&o.wkind!=='none'?o.wkind:null,thr=wk==='spear'||wk==='halberd'||wk==='crossbow'||(wk&&wk.indexOf('tome')===0),lh=wk==='bow'||wk==='longbow';let rx=.12+sw*.5,sweep=0,wrx=-1.2;if(thr&&!o.swing)rx=-.6;if(o.windup){rx=-2.6;sweep=.3;}
 if(o.swing>0){const p=swp;rx=-1.45;sweep=thr?0:1.2-p*2.6;wrx=0;if(wk==='axe'||wk==='mace'||wk==='warhammer'){sweep=.15;rx=p<.35?-1.45-p/.35*1.5:-2.95+(p-.35)/.65*2.3;wrx=-.3;}else if(wk==='dagger'){sweep=.5-p;rx=-1.5-Math.sin(p*Math.PI)*.2;}else if(wk==='greatsword'||wk==='scythe'||wk==='flail'){sweep=1.7-p*3.4;rx=-1.3;}if(o.sdir===-1&&!thr)sweep=-sweep;else if(o.sdir===0&&!thr){sweep=.1;rx=p<.3?-1.45-p/.3*1.6:-3.05+(p-.3)/.7*2.6;wrx=-.3;}}
 let lx=o.climb?-2.7+Math.sin(t*6)*.4:o.windup?-1.2:o.sitLegs?-.9:-sw*.5+.05;if(o.climb){rx=-2.7-Math.sin(t*6)*.4;sweep=0;}if(o.sitLegs&&!(o.swing>0))rx=-.9;
 const abd=.17,el=o.climb?.2:o.sitLegs?.6:w?.28+Math.max(0,sw)*.4:.2,er=o.swing>0||o.windup?.08:wk?.34:w?.28+Math.max(0,-sw)*.4:.2;let WH=null;
 for(const [s2,sg,ax,e2,yw,oL] of [['l',1,rx,er,sweep,1],['r',-1,lx,el,0,0]]){const free=yw||(sg>0&&(o.swing>0||o.windup)),cl=bone(ch,mm(ch.R,Rz(sg*(free?.05:-.10))),J.clav[s2]),Rb=mm(mm(ch.R,Ry(yw)),mm(Rx(ax),Rz(free?0:sg*abd))),ua=bone(cl,mm(Rb,AL['ua'+s2]),J.uarm[s2]),Rl=mm(mm(Rb,Rz(free?0:-sg*.10)),Rx(-e2)),la=bone(ua,mm(Rl,AL['la'+s2]),J.larm[s2]),ha=bone(la,mm(mm(Rl,Ry(sg*-.35)),AL['la'+s2]),J.hand[s2]);
  put(O,oL?5:6,cl);put(O,oL?7:8,ua);put(O,oL?9:10,la);put(O,oL?11:12,ha);if((sg>0)!==lh)WH={p:at(ha,J.palm[s2]),R:Rl};}
 const des=(c,k)=>{const l=c[0]*.3+c[1]*.6+c[2]*.1;return c.map(v=>v+(l-v)*k);},s0=api.C(o.skin||'#f1c27d'),lum=(s0[0]+s0[1]+s0[2])/3,sk=[s0[0]*.45+lum*1.22*.55,s0[1]*.45+lum*.97*.55,s0[2]*.45+lum*.81*.55],bd=api.C(o.body||'#3d6fb6'),lg=api.C(o.legs||'#4a3a2a'),hr=api.C(o.hair||'#3a2a1a'),ey=api.C(o.eyeC||'#4a3020'),T=new Float32Array(18);
 T.set([sk[0]*1.05,sk[1]*1.17,sk[2]*1.42],0);T.set(bd.map(v=>.05+v*1.12),3);T.set(lg.map(v=>.05+v*1.22),6);T.set([1,1,1],9);T.set(des(hr,.32).map(v=>.05+v*.95),12);T.set(ey,15);
 const r=h.r,rg=[[0,r.beutel[0]+r.beutel[1]],r.braue];if(o.hair)rg.push(r.haar);if(o.beard&&o.beardS!=='mustache')rg.push(r.bart);queue.push({n:'mensch',M:W,B:O,T,fl:o.flash?1:0,rg});
 return WH&&{lh,wrx:lh?-1.2:wk==='staff'?1.25:thr?-1.5:wrx,m:[WH.R[0],WH.R[3],WH.R[6],0,WH.R[1],WH.R[4],WH.R[7],0,WH.R[2],WH.R[5],WH.R[8],0,WH.p[0],WH.p[1],WH.p[2],1]};};
// ---------- Wolf ----------
M.wolf=function(m,W,col,k){if(!M.on||!M.ok.wolf||!api.q())return false;const h=DATA.wolf.h,J=h.j,t=G.time,mv_=(m.mvg||0)>.3||m.moving?1:0,run=mv_&&(m.aggro||m.st==='chase')?1:0,ph=m.anim*11,s=Math.sin(ph),O=new Float32Array(228),sd=(m.x||0)*.01,br=Math.sin(t*2.6+sd),wu=m.wind>0?1-m.wind/(m.windMax||.4):0,bite=m.swing>0?1:0,jump=m.jump>0?1:0;
 const x=(p,q)=>[Math.abs(p[0])*q,p[1],p[2]],I=Rx(0);const bd=bone(null,mm(Ry(mv_*s*.035),Rx(mv_*Math.sin(ph*2)*.025-jump*.25+wu*.12)),J.body);bd.t[1]+=mv_*Math.abs(Math.cos(ph))*.022-.01-wu*.07;
 const hp=bone(bd,mm(bd.R,mm(Ry(-mv_*s*.09),Rx(-mv_*Math.sin(ph*2+.6)*.05*(1+run)))),J.hips),lk=mv_?0:Math.sin(t*.55+sd)*.35*Math.max(0,Math.sin(t*.21+sd)),low=(run||m.aggro?.30:0)+wu*.25-bite*.25;
 const nk=bone(bd,mm(bd.R,mm(Ry(lk*.5),Rx(low+mv_*Math.sin(ph*2)*.03+br*.012))),J.neck),hd=bone(nk,mm(nk.R,mm(Ry(lk*.7),Rx(-low*.75+br*.01))),J.head),tw=Math.sin(t*(mv_?5:1.8)+sd)*(mv_?.14:.2),up=m.aggro?-.5:mv_?-.32:-.05;
 const t1=bone(hp,mm(hp.R,mm(Ry(tw),Rx(-up))),J.t1),t2=bone(t1,mm(t1.R,mm(Ry(tw*.8),Rx(-up*.6))),J.t2);[bd,hp,nk,hd,t1,t2].forEach((b,i)=>put(O,i,b));
 for(const q of [1,-1]){const L=q>0?0:1;{const a=ph+(q>0?0:Math.PI),sw=mv_*Math.sin(a)*(.42+run*.15)+jump*.6,lf=mv_*Math.max(0,Math.cos(a)),u=bone(bd,mm(bd.R,Rx(-sw-lf*.12+wu*.25)),x(J.fu,q)),l=bone(u,mm(u.R,Rx(-lf*.55-wu*.35)),x(J.fl,q)),f=bone(l,mm(l.R,Rx(lf*1.0+Math.max(0,-sw)*.35)),x(J.fp,q));put(O,6+L,u);put(O,8+L,l);put(O,10+L,f);}
  {const a=ph+(q>0?Math.PI:0),sw=mv_*Math.sin(a)*(.40+run*.15)-jump*.6,lf=mv_*Math.max(0,Math.cos(a)),u=bone(hp,mm(hp.R,Rx(-sw-lf*.25-wu*.2)),x(J.hu,q)),l=bone(u,mm(u.R,Rx(lf*.65+wu*.4)),x(J.hl,q)),f=bone(l,mm(l.R,Rx(-lf*.55-wu*.3+Math.max(0,-sw)*.2)),x(J.hp,q));put(O,12+L,u);put(O,14+L,l);put(O,16+L,f);}}
 const T=new Float32Array(18).fill(1);const ec=m.t&&m.t.eye?api.C(m.t.eye):m.boss?[1.5,.5,.3]:[1.15,1.1,1];T.set(col.map(v=>v*1.78),3);T.set(ec,15);const r=h.r,q=api.q();
 const d=Math.hypot(W[12]-api.uv.uCam[0],W[13]-api.uv.uCam[1],W[14]-api.uv.uCam[2]),n=Math.max(4,Math.round((q>1?18:10)*Math.min(1,7/d)));
 queue.push({n:'wolf',M:W,B:O,T,fl:m.hitT>0?1:0,rg:[[r.eyel[0],r.eyel[1]+r.eyer[1]+r.nose[1]]],fur:{n,rg:r.fell,len:.1*(m.type==='jackal'?.6:m.type==='icewolf'?1.25:1),dens:430}});return true;};
Object.assign(M,{initGL,DATA,push:e=>queue.push(e),mat:{Rx,Ry,Rz,mm,mv,bone,at,put,align,sub}});return M;};
