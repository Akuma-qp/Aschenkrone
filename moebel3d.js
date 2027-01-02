'use strict';
// ---------- Möbel und Deko aus Blender ----------
// Lädt modelle/<datei>.bin + _f.webp (gebaut mit werkzeuge/blender/moebel3d.py; moebel = Katalog und Dorf, hausrat = feste Einrichtung, stuben = eigene Möbel in Eichenhain, orte = eigene Möbel der anderen Orte) und zeichnet gleiche Möbel gesammelt, mit Licht, Schatten und Nebel aus r3d.js.
// Fehlt eine Datei oder steht die Qualität auf „Niedrig“, zeichnet furnGeo in r3d.js wie bisher die alte Form.
window.AKF=function(api,datei){const key='f_'+datei;
const F={tri:0,calls:0},{G,R,C}=api;let gl=null,ix=null,nd=null,ng=null,np={},Q=[],lp=null;const W1=[1,1,1];
const VS='attribute vec4 aP;attribute vec4 aN;attribute vec2 aU;attribute vec4 iP;attribute vec3 iA;attribute vec3 iB;uniform mat4 uSVP;uniform float uSc;vec3 dr(vec3 p){p*=vec3(sign(iP.w),1.0,sign(iP.w));return abs(iP.w)>8.0?vec3(p.z,p.y,-p.x):p;}vec3 wp(){float s=abs(iP.w);return dr(aP.xyz)*(s>8.0?s-16.0:s)*uSc+iP.xyz;}';
const VM=VS+'uniform mat4 uVP;varying vec3 vC;varying vec3 vN;varying vec3 vW;varying float vM;varying vec4 vS;varying vec3 vL;varying vec3 vLN;'+
 // Klasse je Punkt: +0 feste Farbe, +1 Hauptfarbe, +2 Akzentfarbe; +3 glänzend (Metall, Glasur), +6 leuchtet
 'void main(){float k=floor(aP.w*32767.0+0.5),g=floor(k/3.0+0.01),f=k-g*3.0;vec4 w=vec4(wp(),1.0);vW=w.xyz;vN=dr(aN.xyz);vLN=vec3(0.0);vL=vec3(aU,0.0);vM=g;vC=f<0.5?vec3(1.0):f<1.5?iA:iB;vS=uSVP*w;gl_Position=uVP*w;}';
const VD=VS+'void main(){gl_Position=uSVP*vec4(wp(),1.0);}';
const FM='uniform vec4 uWR;uniform vec4 uWH;uniform sampler2D uMF;void main(){vec3 V=normalize(uCam-vW),gem=vec3(0.0);float m=7.0,a=1.0,wrap=0.08,gs=0.05,gx=16.0,g=floor(vM+0.5);vec3 col;float d=distance(vW,uCam);'+
 'if(uWR.z>uWR.x&&(vW.x<uWR.x+0.17&&vW.y>uWH.x||vW.z<uWR.y+0.17&&vW.y>uWH.y||vW.x>uWR.z-0.17&&vW.y>uWH.z||vW.z>uWR.w-0.17&&vW.y>uWH.w))discard;if(uCut.z>0.0&&vW.y>uCutY&&dot(vW.xz-uHP.xy,uHP.zw)>0.12){vec2 cq=(gl_FragCoord.xy-uCut.xy)/vec2(uCut.z*1.1,uCut.z*1.4);float cr=dot(cq,cq);if(cr<1.0&&1.0/gl_FragCoord.w<uCut.w){float dth=hs(floor(gl_FragCoord.xy*0.5));if(cr<0.6||dth>(cr-0.6)/0.4)discard;}}'+
 'float sh=uSOn>0.5?shadow():1.0;vec3 n=normalize(vN);if(dot(n,V)<0.0)n=normalize(n-2.0*dot(n,V)*V);vec3 l=texture2D(uMF,vL.xy).rgb;l*=l*vC*vC;{'+
 'if(g>1.5){gem+=l*0.5;l*=0.1;}else if(g>0.5){gs=0.28;gx=42.0;float e=0.5+0.5*reflect(-V,n).y;l*=0.72+0.75*smoothstep(0.35,0.95,e);}';
async function load(){const v=api.ver||'';const [b,im]=await Promise.all([fetch('./modelle/'+datei+'.bin'+v).then(r=>{if(!r.ok)throw new Error(datei);return r.arrayBuffer();}),new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>no(new Error(datei+'_f'));i.src='./modelle/'+datei+'_f.webp'+v;})]);
 const hl=new DataView(b).getUint32(4,true),h=JSON.parse(new TextDecoder().decode(new Uint8Array(b,8,hl)));const neu={h,vb:new Uint8Array(b,8+hl,h.v*16),ib:new Uint8Array(b,8+hl+h.v*16,h.i*2),im};if(gl&&R.hochladen){const g0=gl;let v=null;if(await R.hochladen([im],x=>{v=textur(x);})&&gl===g0)vor=v;}nd=neu;if(R.erneuern)R.erneuern();}
F.hat=n=>!!(nd&&nd.h.r[n]);
F.load=()=>lp||(lp=load().catch(e=>console.warn('Modell fehlt: '+datei,e&&e.message)));
F.initGL=g=>{gl=g;ng=vor=null;np=R.geteilt('moebel');Q=[];ix=g.getExtension('ANGLE_instanced_arrays');};
F.on=()=>!!(nd&&gl&&ix&&api.q()>0);
// Ein Stück einsammeln; in großen Räumen (mb.gross) feldweise, damit Unsichtbares wegfällt; s = Größe, negativ = um 180 Grad gedreht, plus 16 = Vierteldrehung (Vorderseite nach rechts, negativ nach links), siehe F.dreh. false = kein Modell da, alte Form benutzen
F.put=(mb,n,x,y,z,s,a,b)=>{if(!nd.h.r[n])return false;const o=mb[key]||(mb[key]={});a=a||W1;b=b||W1;const k=mb.gross?n+'|'+Math.floor(x/9)+'|'+Math.floor(z/9):n;(o[k]||(o[k]=[])).push(x,y,z,s||1,a[0],a[1],a[2],b[0],b[1],b[2]);return true;};
// Größe mit Drehung: r = 0 Vorderseite nach vorn, 1 nach rechts, 2 nach hinten, 3 nach links
F.dreh=(s,r)=>((r&1)?s+16:s)*(r>1?-1:1);
// Möbel aus dem Katalog; x/z = linke obere Ecke des Felds
F.add=(mb,id,x,y,z)=>{const d=G.FDECO[id];if(!d||!F.on())return false;const v=d.sh+'_'+id.split('_').pop(),n=nd.h.r[v]?v:d.sh,r=nd.h.r[n];if(!r)return false;const S=G.SHP[d.sh];return F.put(mb,n,x+S.w/2,y,r[4]?z+.03:z+S.h/2,1,C(d.c1),C(d.c2));};
F.end=mb=>{if(!mb[key])return null;const l=[];for(const k in mb[key]){const a=new Float32Array(mb[key][k]),b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,a,gl.STATIC_DRAW);const [n,X,Z]=k.split('|');l.push({g:nd.h.r[n],b,n:a.length/10,m:X?[X*9+4.5,Z*9+4.5]:null});}return l;};
F.free=l=>{if(l&&gl)for(const e of l){R.feldWeg(e);gl.deleteBuffer(e.b);}};
F.draw=l=>{if(l)for(const e of l)Q.push(e);};
// Liegt ein 9x9-Feld (mit Rand, bis Höhe 3) ganz außerhalb des Bilds? M = Kameramatrix
const weg=(M,m)=>{let a=1,b=1,c=1,d=1;for(let i=0;i<8;i++){const x=m[0]+(i&1?6:-6),y=i&2?3:0,z=m[1]+(i&4?6:-6),X=M[0]*x+M[4]*y+M[8]*z+M[12],Y=M[1]*x+M[5]*y+M[9]*z+M[13],W=M[3]*x+M[7]*y+M[11]*z+M[15];if(X<=W)a=0;if(X>=-W)b=0;if(Y<=W)c=0;if(Y>=-W)d=0;}return a||b||c||d;};
let vor=null;
function textur(i){const t=gl.createTexture();gl.activeTexture(gl.TEXTURE7);gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,i);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);const an=gl.getExtension('EXT_texture_filter_anisotropic');if(an)gl.texParameterf(gl.TEXTURE_2D,an.TEXTURE_MAX_ANISOTROPY_EXT,4);gl.activeTexture(gl.TEXTURE0);return t;}
function gpu(){if(ng)return ng;ng={vb:gl.createBuffer(),ib:gl.createBuffer(),t:vor||textur(nd.im)};vor=null;gl.bindBuffer(gl.ARRAY_BUFFER,ng.vb);gl.bufferData(gl.ARRAY_BUFFER,nd.vb,gl.STATIC_DRAW);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ng.ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,nd.ib,gl.STATIC_DRAW);return ng;}
function prog(q,sh){const k=(sh?'s':'m')+q;if(np[k]===null&&nd){nd=null;if(R.erneuern)R.erneuern();}if(np[k]!==undefined)return np[k];try{let f=api.sfs;if(!sh){const FS=api.fs(q),i=FS.indexOf('void main()'),j=FS.indexOf('  float ndl=max(');if(i<0||j<0)throw new Error('Shader');f=FS.slice(0,i)+FM+FS.slice(j);}
 const mk=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(o));return o;},p=gl.createProgram();gl.attachShader(p,mk(gl.VERTEX_SHADER,sh?VD:VM));gl.attachShader(p,mk(gl.FRAGMENT_SHADER,f));['aP','aN','aU',0,'iP','iA','iB'].forEach((a,i)=>a&&gl.bindAttribLocation(p,i,a));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(p));
 const l={};for(let i=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS)-1;i>=0;i--){const a=gl.getActiveUniform(p,i).name;l[a]=gl.getUniformLocation(p,a);}gl.useProgram(p);for(const [u,t] of [['uSh',1],['uD0',5],['uD1',6],['uMF',7]])if(l[u])gl.uniform1i(l[u],t);return np[k]={p,l};}catch(e){console.error('Möbel-Shader',e);nd=null;if(R.erneuern)R.erneuern();return np[k]=null;}}
F.waermen=()=>{prog(0,true);prog(api.q(),false);};
F.flush=(sh,cut)=>{const L=Q;Q=[];if(!L.length||!nd)return;const P=prog(sh?0:api.q(),sh);if(!P)return;const l=P.l,g=gpu(),uv=api.uv;gl.useProgram(P.p);
 R.setU(l,sh);if(!sh){
  {const w=!sh&&R.wandWeg;if(l.uWR)gl.uniform4fv(l.uWR,w?w.r:[0,0,0,0]);if(w&&l.uWH)gl.uniform4fv(l.uWH,w.h);}gl.uniform1f(l.uStat,1);gl.uniform1f(l.uE,0);gl.uniform1f(l.uFl,0);gl.uniform4fv(l.uCut,cut?cut.c:[0,0,0,0]);if(cut)gl.uniform1f(l.uCutY,cut.y);gl.activeTexture(gl.TEXTURE7);gl.bindTexture(gl.TEXTURE_2D,g.t);gl.activeTexture(gl.TEXTURE0);}
 gl.disable(gl.CULL_FACE);const va=R.feldAn();if(!va){gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,g.ib);for(let i=0;i<7;i++)if(i!==3)gl.enableVertexAttribArray(i);for(let i=4;i<7;i++)ix.vertexAttribDivisorANGLE(i,1);}
 const VP=sh?uv.uSVPs:uv.uVP;for(const e of L){if(e.m&&VP&&weg(VP,e.m))continue;const b=e.g[2]*16;gl.uniform1f(l.uSc,e.g[3]);R.feld(e,'n',F=>{gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,g.ib);gl.bindBuffer(gl.ARRAY_BUFFER,g.vb);F(0,4,gl.SHORT,true,16,b);F(1,4,gl.BYTE,true,16,b+8);F(2,2,gl.UNSIGNED_SHORT,true,16,b+12);
   gl.bindBuffer(gl.ARRAY_BUFFER,e.b);F(4,4,gl.FLOAT,false,40,0,1);F(5,3,gl.FLOAT,false,40,16,1);F(6,3,gl.FLOAT,false,40,28,1);});ix.drawElementsInstancedANGLE(gl.TRIANGLES,e.g[1],gl.UNSIGNED_SHORT,e.g[0]*2,e.n);F.tri+=e.g[1]/3*e.n;F.calls++;}
 R.feldAus();if(!va)for(let i=4;i<7;i++){ix.vertexAttribDivisorANGLE(i,0);gl.disableVertexAttribArray(i);}gl.useProgram(sh?api.progS():api.progM());};
return F;};

// ---------- Einrichtung der Häuser ----------
// Setzt für jedes Feld und jede Wand die passenden Modelle; false = alte Form aus r3d.js zeichnen.
window.AKH=function(api){
const {G,T,h2,FD,HD,ED,OD}=api,A={},EI=[.45,.31,.17],DK=[.34,.22,.13],GOLD=[.92,.70,.24],STEIN=[.66,.63,.58],STAHL=[.78,.80,.84];
const DECKE=[[.62,.15,.14],[.22,.32,.58],[.26,.46,.28],[.60,.47,.24]],ROT=[.60,.12,.10],WEB=[[.46,.08,.08],[.42,.10,.12],[.14,.20,.38],[.16,.28,.18]];
A.on=()=>!!(FD&&HD&&FD.on()&&HD.on());
const at=(x,y)=>G.tileAt(x,y),lauf=(tx,ty,dx,dy,t)=>{let n=0;while(at(tx+dx*(n+1),ty+dy*(n+1))===t)n++;return n;};
// Eigene Pläne je Haus (einrichtung.js): Kennung am Anfang sagt, aus welcher Datei das Modell kommt
const stueck=(mb,n,x,y,z,s,r,c1,c2)=>{const d=n[0]==='e'?(ED.hat(n)?ED:OD):n[0]==='h'?HD:FD;return d.put(mb,n[0]==='m'?n.slice(2):n,x,y,z,FD.dreh(s||1,r||0),c1,c2);};
// Möbel der Orte außerhalb von Eichenhain liegen in orte.bin. Braucht ein Haus sie und fehlen sie noch, werden sie geholt, so lange gilt die alte Form
const braucht=E=>E._ort!==undefined?E._ort:E._ort=[...Object.values(E.f).map(q=>q[1]),...E.deko.map(q=>q[0])].some(n=>n&&n[0]==='e'&&!ED.hat(n));
const eigen=r=>{if(!r||!r.einr||!ED||!ED.on())return null;if(braucht(r.einr)&&!OD.on()){OD.load();return null;}return r.einr;};
const RK={h8:'healer',m2:'healer',gbarr:'healer',cbarr:'guard',gkeep:'guard',gforge:'smith',sven:'goods',s2:'goods',farm:'goods',f1:'goods'};
const RM={healer:'trank',tavern:'wein',jarl:'wein',bakery:'brot',barn:'zeug',stable:'zeug',cstab:'zeug',goods:'waren',smith:'eisen',guard:'eisen'};
A.tile=(mb,tx,ty,t,room)=>{const X=tx+.5,Z=ty+.5,r=h2(tx,ty,11),b=room&&room.b,rid=b?b.id:'';
 const p=(n,x,y,z,s,c1,c2)=>HD.put(mb,'h_'+n,X+(x||0),y||0,Z+(z||0),s,c1,c2),f=(n,x,y,z,s,c1,c2)=>FD.put(mb,n,X+(x||0),y||0,Z+(z||0),s,c1,c2);
 const reihe=n=>{const l=at(tx-1,ty)===t,q=at(tx+1,ty)===t;return p(n+(l&&q?'_m':q?'_l':l?'_r':'_e'));};
 const E=eigen(room),e=E&&E.feld(tx-room.x0,ty-room.y0);if(e&&T[e[0]]===t&&e[1]!=null)return e[1]===0||stueck(mb,e[1],X+(e[3]||0),0,Z+(e[4]||0),e[5],e[2],e[6],e[7]);
 switch(t){
 case T.TABLE:return reihe('tisch');
 case T.BED:{const o=lauf(tx,ty,0,-1,t);if(o%2)return true;if(at(tx,ty+1)!==t)return false;if(rid==='cbarr'||rid==='guard')return p('stockbett',0,0,.5,1,[.36,.40,.30]);if(rid==='gbarr')return p('krankenbett',0,0,.5,1,[.66,.16,.15]);if(rid==='spal')return p('himmel',0,0,.5,1,GOLD,[.55,.12,.34]);
  const l=lauf(tx,ty,-1,0,t),c=DECKE[Math.floor(h2(tx-l%2,ty,9)*4)];if(l%2)return true;return at(tx+1,ty)===t&&at(tx+1,ty+1)===t?p('dbett',.5,0,.5,1,EI,c):p('bett',0,0,.5,1,EI,c);}
 case T.BARREL:return f('barrel',0,0,0,.78,EI);
 case T.CRATE:if(r>.5)f('crate',.05,.52,0,.5,[.62,.46,.27]);return f('crate',0,0,0,.76,[.56,.41,.23]);
 case T.SHELF:{const k=b&&(b.id||b.kind)||'';return p('regal_'+(RM[RK[k]||k]||'buch'));}
 case T.HEARTH:{const l=lauf(tx,ty,-1,0,t),n=l+1+lauf(tx,ty,1,0,t);if(n===3)return l?true:f('hearth',1,0,-.5,1.3,STEIN,STEIN);if(l%2)return true;return at(tx+1,ty)===t?f('hearth',.5,0,-.5,1,STEIN,STEIN):p('kamin');}
 case T.ANVIL:return p('amboss');
 case T.ALTAR:return p('altar');
 case T.HAY:return room&&room.id!=='barn'&&at(tx-1,ty)===T.TROUGH?p('raufe'):p('heu_'+(r>.8?3:r>.35?2:1));
 case T.STALL:return p(at(tx,ty+1)!==t?'boxwand_l':'boxwand_m');
 case T.TROUGH:return p('trog');
 case T.CART:return at(tx-1,ty)===t||p('heuwagen');
 case T.SACK:return p('saecke');
 case T.OVEN:return p('backofen');
 case T.RACK:return p(rid==='w2'||rid==='f2'||rid==='whall'?'boegen':'waffen',0,0,0,1,ROT);
 case T.DUMMY:return p('uebungspuppe');
 case T.COUNTER:reihe('theke');{const a=rid==='bakery'?'brote':rid==='tavern'||rid==='jarl'?'krug':rid==='sven'?'waage':rid==='s2'?(tx%2?'waage':'gewuerz'):'';if(a)p('auf_'+a,0,.98);}return true;
 case T.LOOM:return p('webstuhl',0,0,0,1,DECKE[Math.floor(r*4)],[.86,.80,.62]);
 case T.CAULDRON:return p('kessel',0,0,0,1,rid==='h8'||rid==='m2'?[.35,.85,.38]:rid==='healer'||rid==='gbarr'?[.40,.72,.88]:[.62,.42,.24]);
 case T.BENCH:return reihe('werkbank');
 case T.ARMOR:return f('armor',0,0,0,1,rid==='spal'?GOLD:STAHL,ROT);
 case T.DESK:f('stool',0,0,.44,.85,DK,ROT);return p('pult');
 case T.GRIND:return p('schleifstein');
 case T.WHEEL:return p('spinnrad');
 case T.SLOTM:return p('automat');
 case T.FELT:if((tx+ty)%2)p('spielsachen',0,.785);return p('spieltisch');
 case T.DIVAN:{const c=[[.60,.12,.26],[.18,.32,.56],[.60,.44,.16],[.26,.46,.36]][Math.floor(h2(tx-lauf(tx,ty,-1,0,t)%2,ty,11)*4)],k=[.88,.76,.46],l=lauf(tx,ty,-1,0,t);if(l%2)return true;return at(tx+1,ty)===t?f('sofa',.5,0,0,1,c,k):p('sessel',0,0,0,1,c,k);}
 case T.FUR:return p('fell',0,0,0,1,rid==='f1'?[.60,.55,.48]:rid==='w1'||rid==='whall'?[.90,.89,.85]:[.46,.32,.20]);
 case T.CARPET:{const c=room&&room.stil&&room.stil.laeufer||WEB[Math.floor(h2(room?room.x0:0,room?room.y0:0,57)*4)],k=[.60,.47,.24];if(at(tx,ty+1)!==t)p('borte_z',0,0,0,1,c,k);if(at(tx,ty-1)!==t)p('borte_z',0,0,0,-1,c,k);if(at(tx+1,ty)!==t)p('borte_x',0,0,0,1,c,k);if(at(tx-1,ty)!==t)p('borte_x',0,0,0,-1,c,k);return p('laeufer',0,0,0,1,c,k);}
 case T.PEW:return p('kirchbank');
 case T.PILLAR:return p('saeule');
 case T.THRONE:return f('throne',0,0,0,1,GOLD,ROT);
 }return false;};
// Wandschmuck je Haus: [Modell, Anteil der Raumbreite, Höhe, Größe, Hauptfarbe, Akzentfarbe]; m_ = Modell aus dem Möbelkatalog
const MESS=[.80,.62,.24],WAND={
 f1:[['wandnetz',.76]],f2:[['m_trophy_0',.24,.1,.85,DK],['m_trophy_1',.74,.1,.85,DK]],whall:[['m_trophy_2',.22,.1,.85,DK],['m_trophy_0',.76,.1,.85,DK]],f3:[['wandlaute',.78]],
 spal:[['m_tapestry',.16,-.1,.8,[.62,.13,.28],MESS],['m_tapestry',.84,-.1,.8,[.20,.32,.56],MESS]],s1:[['m_tapestry',.2,-.1,.7,[.80,.55,.18],[.45,.1,.1]],['m_tapestry',.66,-.1,.7,[.62,.13,.28],MESS]],s2:[['m_tapestry',.74,-.1,.7,[.20,.32,.56],MESS]],
 cbarr:[['wandschwerter',.2,0,.8,ROT],['wandschwerter',.8,0,.8,ROT]],gkeep:[['wandschwerter',.5,0,.8,ROT]],m2:[['wandkraeuter',.4],['wandkraeuter',.7]],h8:[['wandkraeuter',.3],['wandkraeuter',.6]],h7:[['wandwerkzeug',.35]],
 smith:[['wandwerkzeug',.62]],guard:[['wandschwerter',.5,0,.8,ROT]],bakery:[['wandkraeuter',.5]],healer:[['wandkraeuter',.5]],keep:[['m_banner',.2,0,1,ROT,MESS],['m_banner',.8,0,1,ROT,MESS]],chapel:[['m_banner',.25,0,1,[.85,.81,.70],MESS],['m_banner',.75,0,1,[.85,.81,.70],MESS]]};
const GL={gforge:'smith',cbarr:'cbarr',gbarr:'healer'};
A.decor=(mb,r)=>{if(r.dungeon||r.player)return;const E=eigen(r);if(E){for(const [n,x,y,z,s,d,c1,c2] of E.deko)stueck(mb,n,r.x0+x,y,r.y0+z,s,d,c1,c2);return;}const id=r.b&&(r.b.id||r.b.kind)||'home',X0=r.x0,Z0=r.y0,Wd=r.w,hs=i=>h2(X0+i,Z0,55);
 const kind={gforge:'smith',cbarr:'guard',gkeep:'keep',h8:'healer',m2:'healer',gbarr:'healer',spal:'keep'}[id]||id;
 const p=(n,x,y,z,s,c1,c2)=>n[1]==='_'&&n[0]==='m'?FD.put(mb,n.slice(2),x,y,z,s,c1,c2):HD.put(mb,'h_'+n,x,y,z,s,c1,c2);
 const voll=[],HOCH=new Set([T.SHELF,T.HEARTH,T.RACK,T.OVEN,T.LOOM,T.THRONE,T.PILLAR,T.ARMOR,T.SLOTM]),wand=q=>q===T.IWALL||q===T.SWALL;
 // Wandlichter, wo nichts Hohes davorsteht und kein Schmuck hängt
 const lichter=()=>{for(let ty=Z0-1;ty<Z0+r.h-1;ty++)for(let tx=X0;tx<X0+Wd;tx++){const q=at(tx,ty+1);if(wand(at(tx,ty))&&!wand(q)&&!HOCH.has(q)&&h2(tx,ty,77)<.28&&!(ty===Z0-1&&voll.some(v=>Math.abs(v[0]-tx-.5)<v[1]+.2)))p('wandlicht',tx+.5,0,ty+1-(G.teilwand?G.teilwand(tx,ty):0),1);}};
 if(r.kind==='barn'){lichter();if(id!=='barn'){for(let k=0;k<2;k++)p('sattel',X0+4.5+k*2.2,0,Z0+.02,.9);for(const x of [X0+2,X0+Wd-2])p('stalllaterne',x,1.75,Z0+r.h-.6,1);}else p('stalllaterne',X0+Wd/2,1.75,Z0+r.h-.6,1);return;}
 // Wandschmuck nur an freien Wandstücken: nicht hinter Regalen, Kaminen oder Ständern
 const frei=(x,w)=>{for(let tx=Math.floor(x-w);tx<=Math.floor(x+w);tx++){if(tx<X0||tx>=X0+Wd||HOCH.has(at(tx,Z0)))return false;if(!wand(at(tx,Z0-1)))return false;}return true;};
 const platz=(x,w)=>{for(let d=0;d<Wd;d+=.5)for(const s of [1,-1])if(frei(x+d*s,w)&&!voll.some(v=>Math.abs(v[0]-x-d*s)<v[1]+w))return x+d*s;return null;};
 let L=WAND[id]||WAND[kind];if(!L){const n=Math.floor(hs(3)*4);L=[['m_painting_'+n,.2+hs(0)*.25,.15,.85,MESS,MESS]];if(Wd>7)L.push(hs(5)>.5?['m_painting_'+(n+1)%4,.6+hs(1)*.25,.15,.85,MESS,MESS]:['m_mirror',.6+hs(1)*.25,.1,.85,MESS,MESS]);}
 for(const [n,a,y,s,c1,c2] of L){const w=/tapestry/.test(n)?.75:/netz|kraeuter|werkzeug/.test(n)?.5:.42,x=platz(X0+a*Wd,w);if(x===null)continue;voll.push([x,w]);p(n,x,y||0,Z0+.03,s||1,c1,c2);}
 lichter();
 // Tische decken und Stühle dazustellen
 const pol=DECKE[Math.floor(hs(12)*4)],boden=q=>q===T.WOOD||q===T.STONEF||q===T.CARPET;
 for(let ty=r.y0;ty<r.y0+r.h;ty++)for(let tx=r.x0;tx<r.x0+r.w;tx++){if(at(tx,ty)!==T.TABLE)continue;const X=tx+.5,Z=ty+.5,rr=h2(tx,ty,31);
  if(boden(at(tx,ty+1)))p('m_chair',X,0,Z+.60,-.86,EI,pol);if(boden(at(tx,ty-1))&&rr>.5)p('m_chair',X,0,Z-.60,.86,EI,pol);
  const n=kind==='tavern'||kind==='jarl'?(rr>.5?'essen':'krug'):kind==='bakery'?'brote':kind==='healer'?'traenke':kind==='guard'?(tx%2?'plan':'zinn'):id==='gkeep'?'plan':id==='mhall'||id==='f3'?'papier':kind==='keep'?'pokal':id==='h7'?'papier':rr>.4?'kerze':'teller';p('auf_'+n,X,.6,Z,1);}
 if(kind==='home'||/^h\d/.test(kind)||kind==='farm')p('m_rugs',X0+Wd/2,0,Z0+r.h-1.6,1.65,DECKE[Math.floor(hs(9)*4)],[.90,.82,.62]);};
return A;};
