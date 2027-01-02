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
 night:{f:[.019,-0.007,.07],h:[.44,.52],m:.55,d:[.20,1,.55,.35],l:.16,p:['glut',46]},
 crown:{f:[0,.008,.09],h:[.5,.5],m:.45,d:[.16,1,.62,.38],l:.14,p:['glut',34]},
 curse:{f:[-0.019,.003,.06],h:[.62,.46],m:.5,d:[.24,.85,.35,.28],l:.10,p:['asche',40]},
 battle:{f:[.021,.003,.07],h:[.36,.52],m:.5,d:[.22,1,.62,.40],l:.18,p:['glut',70]},
 valhalla:{f:[0,.013,.08],h:[.42,.51],m:.45,d:[.22,1,.88,.70],l:.05,p:['staub',40]},
 raid:{f:[-0.017,-0.008,.07],h:[.40,.52],m:.5,d:[.16,1,.55,.34],l:.18,p:['glut',60]},
 dawn:{f:[.016,.004,.05],h:[.40,.50],m:.6,d:[.26,1,.86,.66],l:.03,p:['staub',36]},
 speicher:{f:[0.015,-0.004,.05],h:[.30,.60],m:.55,d:[.14,.62,.70,1],l:.10,p:['staub',18]},
 voegel:{f:[-0.012,-0.006,.07],h:[.62,.52],m:.5,d:[.18,1,.60,.38],l:.12,p:['asche',14]},
 reiter:{f:[0.018,0.006,.07],h:[.36,.54],m:.55,d:[.18,1,.58,.36],l:.14,p:['glut',56]},
 fluss:{f:[0,-0.004,.05],h:[.40,.62],m:.45,d:[.18,1,.56,.36],l:.20,p:['glut',40]},
 morgen:{f:[0.014,0.004,.05],h:[.42,.50],m:.6,d:[.24,1,.86,.66],l:.03,p:['staub',30]},
 // Anfang in Roffelheim (Aufnahmen aus dem Spiel, nachbearbeitet)
 rofnacht:{f:[.014,-.003,.06],h:[.34,.50],m:.5,d:[.22,.62,.74,1],l:.06,p:['staub',16]},
 rofwald:{f:[-.016,.003,.07],h:[.60,.44],m:.5,d:[.26,.60,.72,1],l:0,p:['nebel',0]},
 rofwall:{f:[.012,0,.09],h:[.56,.64],m:.55,d:[.30,.62,.72,.95],l:0,p:['nebel',0]},
 rofstadt:{f:[-.014,-.003,.06],h:[.40,.56],m:.5,d:[.20,.62,.72,1],l:.10,p:['staub',14]},
 rofmorgen:{f:[.012,.003,.05],h:[.58,.46],m:.55,d:[.22,1,.88,.66],l:.02,p:['staub',32]},
 seals:{f:[0,.003,.08],h:[.24,.76],m:.55,d:[.20,.65,.72,1],l:.08,p:['staub',26]},
 gallows:{f:[.016,0,.05],h:[.42,.58],m:.5,d:[.34,.68,.76,1],l:.12,p:['nebel',0]},
 ravencity:{f:[0,-0.007,.08],h:[.46,.50],m:.55,d:[.26,.70,.62,.92],l:.10,p:['nebel',0]},
 oasis:{f:[-0.017,.004,.05],h:[.48,.40],m:.55,d:[.12,1,.84,.62],l:.03,p:['staub',34]},
 sandcity:{f:[.015,.004,.05],h:[.46,.54],m:.5,d:[.08,1,.92,.78],l:.02,p:['staub',30]},
 gates:{f:[0,.01,.10],h:[.5,.5],m:.5,d:[.22,1,.86,.66],l:.06,p:['staub',44]},
 victory:{f:[.016,.006,.06],h:[.48,.50],m:.6,d:[.18,1,.90,.70],l:.05,p:['staub',60]}};
// Bewegte Stellen im Bild, Orte als Anteil von Breite und Höhe (0 bis 1, oben links = 0,0). Jede Zeile: [Art, Mitte x, y, Halbmesser x, y, ...]
//  D drehen: Drehpunkt x, y, Winkel, Tempo, Versatz      S verschieben: x, y, Tempo        A atmen: Größe, Tempo
//  F Feuer: Stärke, Richtung x, y (ohne Angabe nach oben), Tiefe, ab der Figuren davor stillhalten   W Wasser: Stärke                 T Tuch: Stärke
//  V Flügelschlag um die Mitte: Stärke, Tempo, Versatz    G Leuchten: Stärke, Tempo, Versatz O Auge, das sich nach einigen Sekunden öffnet: Sekunde
const Z={
 menu:[['S',.21,.25,.19,.21,.010,.012,.5],['D',.145,.25,.09,.11,.215,.25,.15,1.7],['D',.30,.275,.06,.08,.245,.25,-.13,1.7],['T',.072,.78,.05,.20,.006],['W',.58,.86,.10,.12,.0025]],
 night:[['D',.50,.30,.14,.21,.54,.50,.040,.7],['D',.455,.40,.07,.05,.54,.35,-.055,.7,.6],['A',.57,.70,.14,.26,.022,1.2],['D',.70,.56,.09,.20,.65,.76,.045,.6],['O',.515,.303,.020,.036,2.6],['G',.30,.68,.22,.22,.35,1.2],['G',.82,.20,.20,.26,.35,1,2]],
 crown:[['F',.066,.67,.055,.17,.40],['F',.930,.66,.055,.17,.40],['S',.50,.30,.07,.10,0,.009,1.1],['G',.50,.30,.10,.15,.50,1.7],['T',.50,.70,.07,.17,.005],['A',.50,.49,.07,.13,.014,1.1]],
 curse:[['G',.505,.49,.08,.22,.26,1.3],['G',.806,.467,.045,.05,.9,2.3],['G',.12,.57,.16,.08,.55,1.9,1],['G',.45,.83,.50,.09,.35,1.1],['A',.81,.60,.10,.18,.022,1.6],['D',.806,.47,.07,.10,.81,.62,.045,.8],['D',.235,.60,.05,.09,.21,.70,.06,1.1,1],['D',.115,.58,.04,.07,.10,.66,.05,.9,3],['A',.215,.68,.06,.11,.02,2.1],['D',.32,.50,.04,.12,.32,.62,.035,.6],['D',.89,.42,.05,.12,.89,.58,.03,.7,2]],
 battle:[['F',.17,.51,.155,.21,.24,-1,.5,.5],['F',.425,.36,.06,.09,.20,-1,.5],['G',.26,.48,.28,.24,.16,6],['D',.47,.23,.12,.16,.55,.42,.026,1.3],['D',.70,.30,.10,.24,.64,.52,.055,1],['A',.58,.50,.09,.20,.020,1.5],['T',.355,.77,.06,.15,.007],['T',.152,.72,.05,.13,.008],['T',.712,.74,.05,.13,.007],['T',.775,.73,.03,.10,.005]],
 valhalla:[['F',.195,.30,.03,.075,.40],['F',.280,.405,.02,.045,.35],['F',.845,.28,.03,.085,.40],['F',.775,.395,.02,.045,.35],['V',.503,.50,.16,.11,.24,1.2],['V',.340,.60,.13,.09,.24,1.2,1],['V',.690,.60,.14,.09,.24,1.2,2],['T',.335,.87,.045,.12,.005],['G',.53,.40,.07,.36,.22,.8]],
 raid:[['F',.40,.24,.11,.21,.18,-.6,1],['G',.40,.25,.14,.24,.16,6],['D',.79,.20,.21,.21,.57,.20,.065,1.6],['D',.475,.10,.06,.09,.52,.20,.035,1.3],['D',.57,.38,.05,.10,.56,.28,.05,1.6,1],['F',.535,.53,.03,.07,.40],['F',.655,.59,.025,.07,.40],['F',.845,.49,.08,.07,.35],['F',.195,.39,.03,.045,.35],['D',.41,.84,.03,.13,.41,.98,.030,1],['D',.47,.90,.025,.09,.47,.99,.035,1.3,2],['D',.62,.83,.03,.11,.62,.95,.030,1.1,4],['D',.775,.80,.03,.12,.775,.95,.025,.9,1]],
 dawn:[['W',.80,.82,.30,.22,.0030],['D',.75,.60,.11,.17,.76,.78,.035,.9],['D',.02,.10,.10,.24,0,0,.030,.8],['D',.42,.55,.045,.08,.42,.72,.032,.8],['A',.36,.73,.06,.045,.030,1.5],['G',.66,.35,.22,.24,.08,.5]],
 seals:[['G',.22,.45,.15,.27,.38,1.2],['G',.50,.45,.13,.24,.38,1.2,2],['G',.775,.45,.15,.27,.38,1.2,4],['F',.22,.44,.045,.12,.10]],
 gallows:[['V',.212,.135,.080,.102,.50,8],['V',.280,.060,.072,.087,.50,9,2],['V',.750,.085,.080,.102,.50,8.5,1],['D',.573,.21,.025,.13,.57,.12,.13,.9],['F',.562,.415,.016,.05,.40],['G',.565,.45,.10,.17,.22,6],['D',.592,.45,.03,.09,.595,.66,.022,.7],['T',.597,.60,.025,.09,.003],['D',.392,.58,.03,.055,.40,.68,.050,.8],['D',.84,.80,.08,.10,.84,.92,.025,1],['D',.93,.55,.07,.13,.97,.76,.022,.7]],
 ravencity:[['V',.298,.095,.036,.072,.50,9],['V',.702,.075,.072,.072,.50,8.5,2],['V',.380,.195,.043,.058,.50,9.5,4],['F',.447,.73,.016,.05,.40],['G',.345,.76,.06,.11,.25,3],['G',.67,.75,.05,.10,.25,3.4,2],['D',.43,.88,.045,.15,.43,1.02,.022,2.4],['D',.52,.87,.045,.15,.52,1.02,.022,2.4,1.6]],
 oasis:[['D',.32,.13,.12,.14,.33,.25,.045,.8],['D',.55,.13,.11,.14,.555,.25,.045,.9,1],['D',.83,.14,.12,.14,.825,.25,.045,.8,2],['D',.10,.10,.17,.17,.13,.24,.035,.7,3],['W',.62,.64,.20,.10,.0022],['D',.775,.46,.04,.10,.79,.60,.060,.7],['D',.43,.58,.045,.08,.43,.76,.032,.8],['A',.38,.765,.06,.04,.028,1.5],['D',.90,.60,.07,.14,.90,.73,.030,1]],
 sandcity:[['F',.50,.60,.11,.19,.07,0,1.6],['D',.34,.37,.08,.11,.35,.46,.050,.9],['D',.67,.37,.10,.11,.68,.47,.050,.8,2],['W',.45,.86,.36,.06,.0018],['D',.305,.74,.028,.13,.305,.88,.050,3],['D',.435,.76,.028,.13,.435,.90,.050,2.7,2],['D',.575,.73,.028,.13,.575,.86,.050,3.2,4],['D',.68,.76,.028,.13,.68,.88,.050,2.9,1]],
 gates:[['F',.20,.37,.028,.085,.40],['F',.797,.37,.028,.085,.40],['F',.297,.43,.02,.055,.35],['F',.708,.43,.02,.055,.35],['F',0,.22,.03,.12,.40],['F',1,.22,.03,.12,.40],['V',.39,.57,.13,.08,.24,1.2],['V',.61,.57,.13,.08,.24,1.2,1],['T',.50,.91,.05,.10,.004],['G',.50,.30,.13,.32,.14,.8]],
 victory:[['G',.51,.66,.18,.23,.45,1.3],['G',.69,.755,.07,.06,.6,2.1],['G',.955,.895,.04,.05,.6,1.8,2],['D',.545,.46,.022,.12,.545,.60,.025,.8],['D',.452,.47,.025,.12,.452,.60,.022,.9,2],['D',.60,.48,.022,.11,.60,.60,.022,.7,4]]};
const ZN=14,zE=new Float32Array(ZN*4),zV=new Float32Array(ZN*4),zX=new Float32Array(ZN*4),ART={D:0,S:0,A:0,F:1,W:2,T:3,G:4,O:4,V:5};
// rechnet für diesen Augenblick aus, wie weit jede Stelle verschoben, gedreht oder aufgehellt ist
function stellen(n,t){const L=Z[n]||[],k=Math.min(L.length,ZN);for(let i=0;i<k;i++){const z=L[i],j=i*4,a=z[0],[,cx,cy,rx,ry,p,q,r,s,o=0]=z;zE[j]=cx;zE[j+1]=cy;zE[j+2]=rx;zE[j+3]=ry;zV.fill(0,j,j+4);zX.fill(0,j,j+4);zX[j+2]=ART[a];
  // zwei Schwingungen übereinander, damit nichts wie ein Uhrwerk aussieht
  const w=(v,ph)=>Math.sin(t*v+ph)*.8+Math.sin(t*v*.43+ph*1.7+1)*.35;
  if(a==='D'){zV[j]=p;zV[j+1]=q;zV[j+2]=r*w(s,o);}
  else if(a==='S'){zX[j]=p*w(r*.7,1);zX[j+1]=q*w(r,0);}
  else if(a==='A'){zV[j]=cx;zV[j+1]=cy;zV[j+3]=p*(.5+.5*Math.sin(t*q));}
  else if(a==='F'){zX[j+3]=p;zV[j]=q==null?0:q;zV[j+1]=r==null?-1:r;zV[j+2]=s||0;}
  else if(a==='V'){zX[j+3]=p*Math.sin(t*q+(r||0));}
  else if(a==='G'){zX[j+3]=p*(q>=5?.5*Math.sin(t*q)+.5*Math.sin(t*q*1.7+1):w(q,r||0));if(zX[j+3]<0)zX[j+3]*=.35;}
  else if(a==='O'){const u=Math.max(0,Math.min(1,(t-p)/.5));zX[j+3]=-.62*(1-u)+u*(1.6*Math.exp(-Math.max(0,t-p-.5)*.9)+.25+.2*Math.sin(t*2));}
  else zX[j+3]=p;
  if(kraft<1){if(a==='D'||a==='A'){zV[j+2]*=kraft;zV[j+3]*=kraft;}zX[j]*=kraft;zX[j+1]*=kraft;zX[j+3]*=kraft;}}
 return k;}
// Schafft das Gerät keine 20 Bilder je Sekunde, klingt die Bewegung sanft aus und das Bild ist so sparsam wie vorher.
let kraft=1,langsam=0,zuletzt=0;
function tempo(){const j=performance.now(),d=j-zuletzt;zuletzt=j;if(window.AKFILM.immer)return true;if(d<400)langsam=Math.max(0,langsam+(d>50?d:-d*2));if(langsam>1500)kraft=Math.max(0,kraft-d/1000);return kraft>0;}
const VER=((document.querySelector('script[src*="filmbild.js"]')||{}).src||'').replace(/^[^?]*/,'');
const B={};let cv=null,gl=null,P=null,U={},buf=null,aus=false;
const lade1=u=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>no(new Error(u));i.src=u;});
function lade(n){if(!S[n]||B[n]&&!B[n].fehl)return;const b=B[n]={ok:false,fehl:false,t:null};Promise.all([lade1('./bilder/intro_'+n+'.webp'+VER),lade1('./bilder/intro_'+n+'_t.webp'+VER)]).then(q=>{b.i=q;b.ok=true;}).catch(()=>{b.fehl=true;});}
// Echte Filme (bilder/film_NAME.bin, das sind gewöhnliche MP4-Dateien, gebaut mit werkzeuge/blender/filmszene.py). Bis der Film geladen ist und wo er nicht läuft, gilt das Bild darüber.
// Die Endung ist .bin, weil die fertigen Apps für Android und PC bei Updates keine Dateien mit .mp4 holen. Dort fehlten die Filme deshalb.
// u = Anteil der Höhe auf breiten Bildschirmen, darunter bleibt Platz für den Text   ab = Sekunde, ab der er nach dem Ende weich wieder einsetzt, solange noch gelesen wird; halt = er bleibt auf dem letzten Bild stehen
const V={battle:{ab:0},speicher:{halt:1},voegel:{halt:1},raid:{ab:0},reiter:{halt:1},fluss:{halt:1},morgen:{halt:1,u:.83}},MF={};
// Die Filme laden nacheinander, damit der erste auch bei langsamem Netz früh da ist
let reihe=Promise.resolve();
function filmLade(n){if(!V[n]||MF[n]||window.AKFILM.keinFilm)return;const m=MF[n]={v:null,url:null,ok:false,an:false,blend:0,alt:null};
 reihe=reihe.then(()=>MF[n]!==m?null:fetch('./bilder/film_'+n+'.bin'+VER).then(r=>{if(!r.ok||/html/.test(r.headers.get('content-type')||''))throw 0;return r.arrayBuffer();}).then(a=>{const b=new Blob([a],{type:'video/mp4'});if(MF[n]!==m)return;const v=m.v=document.createElement('video');v.muted=true;v.playsInline=true;v.setAttribute('playsinline','');v.preload='auto';v.onloadeddata=()=>{m.ok=true;};v.onerror=()=>{m.ok=false;m.fehl=true;};
  v.onended=()=>{m.aus=true;if(V[n].halt)return;const a=m.alt=m.alt||document.createElement('canvas');a.width=v.videoWidth;a.height=v.videoHeight;a.getContext('2d').drawImage(v,0,0);m.blend=.7;v.currentTime=V[n].ab;v.play().catch(()=>{});};v.src=m.url=URL.createObjectURL(b);v.load();}).catch(()=>{m.fehl=true;}));}
// der Film, wenn er in dieser Szene läuft; fängt mit der Szene an
function filmVon(n,t){const m=MF[n];if(!m||!m.ok||m.fehl)return null;if(t<m.t||!m.t){m.an=t<.6;if(m.an){m.blend=0;m.aus=false;m.v.currentTime=0;m.v.play().catch(()=>{m.fehl=true;});}}m.dt=Math.max(0,Math.min(.1,t-(m.t||0)));m.t=t;return m.an&&m.v.readyState>1?m:null;}
const VS='attribute vec2 a;varying vec2 v;void main(){v=a*.5+.5;gl_Position=vec4(a,0.,1.);}';
const FS='precision highp float;varying vec2 v;uniform sampler2D B,T;uniform vec4 A;uniform vec3 K;uniform float M,Z,L;uniform vec4 D;uniform vec4 E[14];uniform vec4 V[14];uniform vec4 X[14];uniform float N;'+
 'float h(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}'+
 'float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}'+
 'float w(vec2 p){return n(p)*.55+n(p*2.1+7.)*.3+n(p*4.3+3.)*.15;}'+
 // bewegte Stellen: liefert die Verschiebung an der Stelle q, in g die Aufhellung
 // wie frei eine Stelle von Figuren im Vordergrund ist (0 bis 1), g ist die Tiefe, ab der etwas davor steht
 'float frei(vec2 q,float g){float w=0.;for(int i=-3;i<4;i++){float o=float(i)*.011;w+=smoothstep(g-.06,g+.04,texture2D(T,q+vec2(o,abs(o)*.6)).r)*(i==0?3.:1.);}return 1.-smoothstep(0.,3.,w);}'+
 'vec2 regt(vec2 q,out float g){vec2 s=vec2(0.);g=0.;for(int i=0;i<14;i++){if(float(i)>=N)break;vec4 e=E[i],a=V[i],x=X[i];vec2 p=(q-e.xy)/e.zw;float l=dot(p,p);if(l>=1.)continue;float k=1.-smoothstep(.40,1.,sqrt(l));'+
 'if(x.z<.5){vec2 d=(q-a.xy)*vec2(1.778,1.);float c=cos(a.z),o=sin(a.z);vec2 r=vec2(c*d.x+o*d.y,c*d.y-o*d.x)*(1.-a.w);s+=k*((r-d)/vec2(1.778,1.)-x.xy);}'+
 'else if(x.z<1.5){if(a.z>0.){k*=frei(q,a.z);if(k<.01)continue;}vec2 f=p*vec2(2.0,1.6)-a.xy*Z*2.4;vec2 v=k*x.w*e.zw*vec2(n(f+3.)+.5*n(f*2.3+8.)-.75,n(f*1.2+19.)+.5*n(f*2.1+31.)-.75);s+=v;g+=k*.5*max(-.06,n(f*.7+Z)-.5);}'+
 'else if(x.z<2.5)s.x+=k*x.w*(sin(q.y*150.-Z*2.2+q.x*14.)+.7*sin(q.y*83.+Z*1.5-q.x*31.));'+
 'else if(x.z<3.5)s.x+=k*x.w*(p.y*.5+.5)*(sin(q.y*21.-Z*2.7+q.x*8.)+.6*sin(q.y*37.-Z*4.1+q.x*40.));'+
 'else if(x.z<4.5)g+=k*x.w;'+
 'else s.y+=k*x.w*e.w*(pow(abs(p.x),1.4)-.12);}return s;}'+
 // Bildausschnitt, dann in vier Schritten die Stelle suchen, die nach der Kamerabewegung hier zu sehen ist
 'void main(){vec2 u=vec2(A.x+(v.x-.5)*A.z,A.y+(.5-v.y)*A.w),q=u;float t=0.;for(int i=0;i<4;i++){t=texture2D(T,q).r-M;q=vec2(.5)+(u-.5)*(1.-K.z*(1.+t))-K.xy*t;q=clamp(q,vec2(.001),vec2(.999));}'+
 'float gl;q=clamp(q+regt(q,gl),vec2(.001),vec2(.999));vec3 c=texture2D(B,q).rgb;float hell=max(c.r,max(c.g,c.b)),warm=smoothstep(.45,.95,hell)*smoothstep(.02,.25,c.r-c.b);'+
 'c*=max(0.,1.+gl*smoothstep(.10,.55,hell));c*=1.+L*warm*(n(vec2(Z*5.,q.x*6.))*1.3+n(vec2(Z*11.,q.y*5.+4.))*.7-1.);'+
 'float fern=1.-clamp((t+M)*1.5,0.,1.),r=w(vec2(q.x*3.2-Z*.035,q.y*6.+Z*.012))*w(vec2(q.x*2.1+Z*.022+5.,q.y*4.5));float tief=smoothstep(.15,.75,q.y);'+
 'c+=D.gba*D.r*(r-.18)*(.25+.75*fern)*(.25+.75*tief)*(.35+c);gl_FragColor=vec4(c,1.);}';
function init(){if(cv||aus)return;try{cv=document.createElement('canvas');gl=cv.getContext('webgl',{alpha:false,antialias:false,depth:false,preserveDrawingBuffer:false});if(!gl)throw new Error('kein WebGL');
  const ich=cv;cv.addEventListener('webglcontextlost',e=>{e.preventDefault();if(cv===ich)weg();});
  const mk=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(o));return o;};P=gl.createProgram();gl.attachShader(P,mk(gl.VERTEX_SHADER,VS));gl.attachShader(P,mk(gl.FRAGMENT_SHADER,FS));gl.bindAttribLocation(P,0,'a');gl.linkProgram(P);if(!gl.getProgramParameter(P,gl.LINK_STATUS))throw new Error('Shader');
  gl.useProgram(P);for(const k of ['B','T','A','K','M','Z','L','D','E','V','X','N'])U[k]=gl.getUniformLocation(P,k);gl.uniform1i(U.B,0);gl.uniform1i(U.T,1);buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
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
 // filmWartet: der Film zu diesem Bild lädt noch; zeit: Stelle im Film und ob er schon einmal durch ist (null, wenn keiner läuft)
 filmWartet:n=>!!MF[n]&&!MF[n].ok&&!MF[n].fehl,zeit:n=>{const m=MF[n];return m&&m.an&&m.v&&!m.fehl?{t:m.v.currentTime,aus:!!m.aus}:null;},
 lade:L=>L.forEach(n=>{lade(n);filmLade(n);}),
 // g = Zeichenfläche, w/h = Größe in CSS-Pixeln, dpr = Pixeldichte, t = Zeit in der Szene, dauer = geschätzte Lesezeit
 zeichne(g,w,h,dpr,n,t,dauer){const b=B[n],s=S[n];if(!b||!b.ok)return false;for(const q in MF)if(q!==n&&MF[q].v&&!MF[q].v.paused)MF[q].v.pause();const mf=filmVon(n,t);if(!mf)init();const u=Math.min(1,t/Math.max(6,dauer)),e=u*(2-u)*.92+.08*Math.min(1,t/60),[bi]=b.i,IW=bi.naturalWidth,IH=bi.naturalHeight,hoch=w/h<.95,voll=!hoch||s.ganz;
  // Hochformat: Bild füllt den oberen Teil, die Kamera schwenkt darüber, unten bleibt Platz für den Text
  const H=voll?Math.round(h*(!hoch&&mf&&V[n].u||1)):Math.round(h*.74),asp=w/H,ia=IW/IH,vh=asp>ia?ia/asp:1,vw=asp>ia?1:asp/ia,ru=1.035,cx=hoch?s.h[0]+(s.h[1]-s.h[0])*e:.5,ax=Math.max(vw/2/ru,Math.min(1-vw/2/ru,cx)),unt=voll&&H<h,ay=asp>ia?unt?1:.46:.5;g.fillStyle='#000';g.fillRect(0,0,w,h);
  const f=[s.f[0]*(e*2-1)+Math.sin(t*.31)*.0022,s.f[1]*(e*2-1)+Math.cos(t*.24)*.0018,s.f[2]*e];
  if(mf){const vw_=mf.v.videoWidth,vh_=mf.v.videoHeight,z=(q,a)=>{g.globalAlpha=a;g.drawImage(q,Math.max(0,Math.min(1-vw,ax-vw/2))*vw_,Math.max(0,Math.min(1-vh,ay-vh/2))*vh_,vw*vw_,vh*vh_,0,0,w,H);};const a0=g.globalAlpha;z(mf.v,a0);if(mf.blend>0){z(mf.alt,a0*mf.blend/.7);mf.blend-=mf.dt;}g.globalAlpha=a0;}
  else if(gl){const T=tex(b),k=Math.min(1,1600/(w*dpr)),W=Math.max(2,Math.round(w*dpr*k)),HH=Math.max(2,Math.round(H*dpr*k));if(cv.width!==W||cv.height!==HH){cv.width=W;cv.height=HH;}gl.viewport(0,0,W,HH);gl.useProgram(P);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,T[0]);gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,T[1]);
   gl.uniform4f(U.A,ax,ay,vw/ru,vh/ru);gl.uniform3f(U.K,f[0],f[1],f[2]);gl.uniform1f(U.M,s.m);gl.uniform1f(U.Z,t);gl.uniform1f(U.L,s.l);gl.uniform4fv(U.D,s.d);gl.uniform1f(U.N,tempo()?stellen(n,t):0);gl.uniform4fv(U.E,zE);gl.uniform4fv(U.V,zV);gl.uniform4fv(U.X,zX);gl.drawArrays(gl.TRIANGLES,0,3);g.drawImage(cv,0,0,w,H);}
  else{const z=1/(ru*(1+f[2]*.7)),sw=vw*z*IW,sh=vh*z*IH;g.drawImage(bi,Math.max(0,Math.min(IW-sw,ax*IW-sw/2-f[0]*IW*.4)),Math.max(0,Math.min(IH-sh,ay*IH-sh/2)),sw,sh,0,0,w,H);}
  teilchen(g,w,H,t,s.p[0],s.p[1]);
  if(!hoch&&!s.ganz&&!unt){const v=g.createLinearGradient(0,h*.52,0,h);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(.6,'rgba(0,0,0,.42)');v.addColorStop(1,'rgba(0,0,0,.6)');g.fillStyle=v;g.fillRect(0,h*.52,w,h*.48);}
  if(!voll||unt){const F=unt?.9:.8,v=g.createLinearGradient(0,H*F,0,H);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,'#000');g.fillStyle=v;g.fillRect(0,H*F,w,H*(1-F)+1);}
  return true;},
 // nach dem Film: Speicher der Grafikkarte freigeben
 ende(){for(const n in MF){const m=MF[n];if(m.v){m.v.onended=null;m.v.pause();m.v.removeAttribute('src');m.v.load();}if(m.url)URL.revokeObjectURL(m.url);delete MF[n];}if(gl){for(const k in B)if(B[k].t){B[k].t.forEach(t=>gl.deleteTexture(t));B[k].t=null;}const x=gl.getExtension('WEBGL_lose_context');cv=null;const g0=gl;gl=null;P=null;if(x)try{x.loseContext();}catch(e){}}for(const k in B)if(B[k].ok)delete B[k];}};
return F;};
