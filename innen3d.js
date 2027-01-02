// innen3d.js: Böden, Wände und Türrahmen in Häusern und Dungeons aus dem Baukasten (modelle/bau.bin und aussen.bin,
// gebaut mit bau.py und aussen.py). M.raumTeil(mb,tx,ty,t,room,sty) setzt eine Kachel und gibt true zurück, wenn sie fertig ist;
// false = Modelle fehlen oder "Niedrig", dann zeichnet r3d.js die alte Form.
'use strict';
window.AKINN=function(M,{G}){const T=G.T,PI=Math.PI,mul=(c,k)=>k.length?[c[0]*k[0],c[1]*k[1],c[2]*k[2]]:c.map(v=>v*k);
const zufall=(x,y,k)=>{const s=Math.sin(x*127.1+y*311.7+k*74.7)*43758.5453;return s-Math.floor(s);};
const HOEHLE=new Set(['cave','grotto','wolfden','banditcave','mine','icecave','kristall','huegelgrab','dornengrab','drachen']);
const wand=q=>q===T.IWALL||q===T.SWALL;
// Aussehen eines Raums: w = Wandteile, wf = Farben, b = Bodenteile, bf = Bodenfarben, e = Eckteil
function art(room,sty,keller){const id=room.id||'',L=room.long;if(L){const tn=L.tint||[1,1,1];
  if(HOEHLE.has(id)){const eis=id==='icecave',sand=G.SAH&&id!=='mine';return {aus:1,w:eis?['eiswand0','eiswand1','felswand1','felswand2']:['felswand0','felswand1','felswand2'],wf:[mul([.80,.76,.72],tn)],e:'felsecke',b:sand?['sandgrund']:eis?['eisgrund']:['felsgrund0','felsgrund1','felsgrund2'],bf:[mul(eis?[.56,.63,.70]:[.60,.60,.60],tn.map(v=>v*.45+.55))],k:[.085,.075,.07]};}
  if(id==='pyramid')return {aus:1,w:['reliefwand','gruftwand','reliefwand'],wf:[mul([.92,.80,.60],tn),mul([1.0,.86,.62],tn)],b:['steinboden'],bau:1,bf:[mul([.86,.74,.55],tn)],k:[.10,.08,.06]};
  return {aus:1,w:['gruftwand'],wf:[mul([.74,.72,.69],tn)],b:id==='cellar'||id==='hut'||id==='witchhut'?['bruchboden']:['steinboden'],bau:1,bf:[mul([.70,.68,.64],tn)],k:[.085,.078,.072]};}
 const wt=sty?sty.wt:[1,1,1],ft=sty?sty.ft:[1,1,1],dk=G.MOR?.86:1;
 // Dielen: altes, stumpfes Holz. Der Ton des Hauses (ft, wt) klingt nur noch leicht an, sonst wirkt es wie frisch geöltes Parkett
 const matt=(c,k)=>{const l=(c[0]+c[1]+c[2])/3;return c.map(v=>1+(v/l-1)*k);},holz=mul(mul([.385,.34,.295],matt(ft,.3)),dk),r={bau:1,duenn:1,w:null,b:['dielen0','dielen1'],bf:[holz,mul(holz,.87),mul(holz,1.07)],k:[.16,.135,.115]};
 const balken=mul([.33,.25,.19],dk);
 r.stein={w:['gruftwand'],aus:1,wf:[mul([.82,.79,.74],dk)]};
 if(keller)r.holz=r.stein;else if(G.SAH)r.holz={w:['putzwand0'],wf:[mul([.96,.84,.66],mul(wt,.25).map(v=>v+.75)),[.52,.35,.22]],e:'eckholz',ef:[[.52,.35,.22]]};
 else r.holz={w:['putzwand1','putzwand0','putzwand2','putzwand0'],wf:[mul(mul([.80,.70,.55],matt(wt,.18)),dk),balken],e:'eckholz',ef:[balken]};
 r.kr=G.SAH?[.62,.53,.40]:balken;
 const q=room.stil;if(q){if(q.stein)r.stein={w:[q.w||'gruftwand'],aus:q.w?0:1,wf:q.stein};if(q.hoch)r.hoch={w:r.holz.w[1]||r.holz.w[0],wf:r.holz.wf};}// eigener Stil der Schlösser (schloss.js)
 return r;}
// Drachenhöhle: Boden und Wände glühen in der Nähe von Lava, sonst dunkler Basalt
const glut=(tx,ty,f)=>{let g=0;const x0=Math.floor(tx),y0=Math.floor(ty);for(let j=-3;j<5;j++)for(let i=-3;i<5;i++)if(G.tileAt(x0+i,y0+j)===T.LAVA)g=Math.max(g,1-Math.hypot(x0+i-tx,y0+j-ty)/4);g*=g;return g?f.map(c=>[c[0]*(1+g*2.2),c[1]*(1+g*.75),c[2]*(1-g*.2)]):f;};
// In der Drachenhalle ragen Rückwand und Seiten mehr als doppelt so hoch auf, vorn bleibt der Blick frei
const hoheWand=(r,tx,ty)=>{const H=r.id==='drachen'&&G.DHALLE&&G.DHALLE.r;if(!H)return 0;const x=tx-r.x0,y=ty-r.y0;return x>=H[0]-1&&x<=H[2]+1&&y>=H[1]-1&&y<H[3]-3;};
const merk=new Map();M.istHoehle=r=>!!(r&&HOEHLE.has(r.id));
M.raumTeil=(mb,tx,ty,t,room,sty,keller,bod)=>{const o=mb.bau;if(!o||!o.aus||!room||t===T.STAIR)return 0;const key=room.id+(keller?1:0)+(G.SAH?'s':G.MOR?'m':'a');let A=merk.get(key);if(!A)merk.set(key,A=art(room,sty,keller));if(room.id==='drachen')A={...A,wf:glut(tx,ty,A.wf),bf:glut(tx,ty,A.bf)};
 const X=tx+.5,Z=ty+.5,at=(i,j)=>G.tileAt(tx+i,ty+j),r=zufall(tx,ty,3);
 if(wand(t)){const u=at(0,1),tief=u===T.VOID||u===T.DOOR,W=A.w?A:t===T.SWALL?A.stein:A.holz,p=(k,x,y,z,e)=>(W.aus?M.aus:M.bau)(o,k,x,y,z,e);
  let innen=1;for(let j=-1;j<2&&innen;j++)for(let i=-1;i<2;i++)if(!wand(at(i,j))&&at(i,j)!==T.VOID){innen=0;break;}
  const hk=!tief&&hoheWand(room,tx,ty)?2.3:1;if(A.duenn){if(innen)return 1;if(teilwand(tx,ty)){zwischenwand(o,A,W,tx,ty,bod,sty,keller);return 1;}duenn(o,W.aus?{...A,kr:[.50,.47,.43]}:A,X,Z,tief?.46:2.13,at);}else M.bau(o,'kappe',X,tief?.46:2.13*hk,Z,{f:[A.k]});if(innen)return 1;
  if(tief){for(const [dx,dz,ry] of [[0,-1,PI],[1,0,PI/2],[-1,0,-PI/2]])if(!wand(at(dx,dz))||at(dx,dz)===T.DOOR)if(A.duenn&&dz===0){if(at(dx,dz)===T.DOOR)M.bau(o,'lehmwand',X+dx*.49,-.02,ty+DI/2,{r:ry,s:[DI,.214,1],f:[mul(A.kr,1.1)]});}else M.bau(o,'lehmwand',X+dx*.49,-.02,Z+dz*.49,{r:ry,s:[1,.214,1],f:[mul(A.k,2.2)]});return 1;}
  const hoch=(i,j)=>{const q=at(i,j);if(!wand(q))return 0;const v=at(i,j+1);return v!==T.VOID&&v!==T.DOOR;};
  for(const [dx,dz,ry] of [[0,1,0],[1,0,PI/2],[0,-1,PI],[-1,0,-PI/2]]){if(hoch(dx,dz)&&!(A.duenn&&teilwand(tx+dx,ty+dz)))continue;const v=at(dx,dz);if(v===T.VOID&&dz<=0)continue;if(A.duenn&&dz===1&&wand(v)&&!hoch(0,1)){const pw=W.w[0]==='putzwand1'?'putzwand0':W.w[0];for(const i of [-1,1])if(!wand(at(i,0))&&at(i,0)!==T.VOID)p(pw,X+i*(.5-DI/2),0,Z+.5,{s:[DI,1,1],f:W.wf});if(wand(at(-1,0))===wand(at(1,0))&&wand(at(1,0)))p(pw,X,0,Z+.5,{f:W.wf});continue;}const n=Math.floor(room.id==='icecave'?zufall(Math.floor(tx/5),Math.floor(ty/5),7)*2+zufall(tx,ty,8)*2:zufall(tx,ty,7+dx*3+dz)*W.w.length);p(W.w[(W.w[0]==='putzwand1'?(dx?ty:tx)&3:n)%W.w.length],X+dx*.5,0,Z+dz*.5,{r:ry,s:[1,hk,1],f:W.wf});}
  if(W.e)for(const i of [-1,1])for(const j of [-1,1])if(!hoch(i,0)&&!hoch(0,j)&&at(i,0)!==T.VOID&&at(0,j)!==T.VOID)p(W.e,X+i*.48,0,Z+j*.48,{s:[1,hk,1],f:W.ef||W.wf});
  return 1;}
 if(t===T.WATER||t===T.LAVA)return room.long?2:0;
 if(t===T.DOOR){M.bau(o,'steinboden',X,.0,Z,{f:[[1.5,1.36,1.10]]});M.bau(o,'tuerrahmen',X,0,Z-.30,{f:[[.42,.30,.21],[.8,.78,.72]]});if(!room.long)M.bau(o,'fussmatte',X,.012,ty-.36,{f:[[.80,.68,.46]]});return 3;}
 const stroh=bod===T.STRAW,sand=bod===T.SAND,stein=bod===T.STONEF||keller;
 if(room.id==='drachen'&&mb.v){const E=(x,y)=>[[x,0,y],[0,1,0],glut(x-.5,y-.5,[[.27,.225,.21]])[0]],a=E(tx,ty),b=E(tx+1,ty),c=E(tx+1,ty+1),d=E(tx,ty+1),m=mb.mat;mb.mat=1.46;for(const q of [a,b,c,a,c,d])mb.v(q[0],q[1],q[2]);mb.mat=m;return 3;}// Basalt mit glühenden Rissen
 if(room.long){const k=A.b[Math.floor(r*A.b.length)],q=Math.floor(zufall(tx,ty,9)*4)*PI/2;if(stroh)M.aus(o,'felsgrund0',X,0,Z,{r:q,f:[[.52,.50,.43]]});else if(sand)M.aus(o,'sandgrund',X,0,Z,{r:q,f:A.bf});else (A.bau?M.bau:M.aus)(o,k,X,0,Z,{r:A.bau?(q>1.6?PI:0):q,f:A.bf});return 3;}
 M.raumBoden(o,tx,ty,bod,sty,keller,A,room);
 return 3;};
M.raumBoden=(o,tx,ty,bod,sty,keller,A,room=G.room)=>{const X=tx+.5,Z=ty+.5,r=zufall(tx,ty,3),stroh=bod===T.STRAW,sand=bod===T.SAND,stein=bod===T.STONEF||keller;
 if(stroh)M.aus(o,'felsgrund'+(r<.5?0:1),X,0,Z,{r:Math.floor(r*4)*PI/2,f:[[.62,.52,.38]]});
 else if(sand)M.aus(o,'sandgrund',X,0,Z,{f:[[1,.92,.76]]});
 else if(stein&&room&&room.stil&&room.stil.boden)M.bau(o,room.stil.fliesen&&((tx+ty)&1)?'fliesenboden':'steinboden',X,0,Z,{f:[room.stil.fliesen&&((tx+ty)&1)?room.stil.fliesen:room.stil.boden]});
 else if(stein)M.bau(o,keller?'bruchboden':'steinboden',X,0,Z,{r:r<.5?PI:0,f:[mul(sty&&!keller?mul([.80,.77,.72],sty.ft):[.72,.70,.67],G.MOR?.88:1)]});
 else if(G.SAH&&room&&room.b&&room.b.status>=2)M.bau(o,'fliesenboden',X,0,Z,{f:[[.42,.66,.70]]});
 else M.bau(o,'altdielen'+(tx%6)+(ty&1),X,0,Z,{f:A.bf});};
// Wände in Häusern sind nur so dick wie echte Fachwerkwände: schmale Krone aus Balkenholz, dahinter die Außenseite aus Lehm.
const DI=.26;
function duenn(o,A,X,Z,h,at){const tx=Math.floor(X),ty=Math.floor(Z),offen=(i,j)=>{const q=at(i,j);return (!wand(q)||teilwand(tx+i,ty+j))&&q!==T.VOID&&q!==T.DOOR;},k=(x,z,a,b)=>M.bau(o,'kappe',x,h,z,{s:[a,1,b],f:[A.kr]}),w1=(x,z,ry,l)=>M.bau(o,'lehmwand',x,-.02,z,{r:ry,s:[l,h/2.13+.025,1],f:[mul(A.kr,1.1)]});
 const n=offen(0,-1),s=offen(0,1),l=offen(-1,0),r=offen(1,0);if(n&&s||l&&r){k(X,Z,1,1);return;}
 const q=.5-DI/2,g=.5-DI;let z0=-.5,z1=.5;
 let unten=0;if(h>1){const h0=h;h=.46;unten=1;streifen();h=h0;unten=0;z0=-.5;z1=.5;}streifen();// unten liegt die Krone noch einmal, sie erscheint, wenn sich die Wand zur Kamera hin senkt
 function streifen(){const w=unten?()=>{}:w1,B=unten?DI*.8:DI,q=.5-DI/2-(unten?.015:0);
 if(n||s){const d=s?1:-1;k(X,Z+d*q,1,B);w(X,Z+d*g,s?PI:0,1);if(s)z1=.5-DI;else z0=DI-.5;}
 if(l||r){const d=r?1:-1;k(X+d*q,Z+(z0+z1)/2,B,z1-z0);w(X+d*g,Z+(z0+z1)/2,r?-PI/2:PI/2,z1-z0);}
 if(!(n||s||l||r))for(const i of [-1,1])for(const j of [-1,1])if(offen(i,j)){k(X+i*q,Z+j*q,B,B);w(X+i*q,Z+j*g,j>0?PI:0,DI);w(X+i*g,Z+j*q,i>0?-PI/2:PI/2,DI);}}}
// Zwischenwand: eine Kachel breite Wand mitten im Raum, von der nichts nach draußen zeigt. Gezeichnet wird nur eine dünne Wand in der Kachelmitte
const teilwand=(tx,ty)=>{if(!wand(G.tileAt(tx,ty)))return 0;const w=(i,j)=>wand(G.tileAt(tx+i,ty+j));for(let j=-1;j<2;j++)for(let i=-1;i<2;i++){const q=G.tileAt(tx+i,ty+j);if(q===T.VOID||q===T.DOOR)return 0;}
 for(const i of [-1,1])for(const j of [-1,1])if(w(i,0)&&w(0,j)&&w(i,j))return 0;return 1;};
G.teilwand=(tx,ty)=>G.settings.quality!=='low'&&G.room&&!G.room.long&&teilwand(tx,ty)?.5-DI/2:0;// so weit liegt ihre Fläche hinter dem Kachelrand (für Wandlichter)
function zwischenwand(o,A,W,tx,ty,bod,sty,keller){const X=tx+.5,Z=ty+.5,d=DI/2,w=(i,j)=>wand(G.tileAt(tx+i,ty+j)),R=w(1,0),L=w(-1,0),S=w(0,1),N=w(0,-1),au=W.aus?M.aus:M.bau,kr=W.aus?[.50,.47,.43]:A.kr,B=(k,x,z,ry,l)=>au(o,k,x,0,z,{r:ry,s:[l,1,1],f:W.wf}),K=(a,b,c,e)=>M.bau(o,'kappe',X+(a+b)/2,2.13,Z+(c+e)/2,{s:[b-a,1,e-c],f:[kr]});
 M.raumBoden(o,tx,ty,bod,sty,keller,A);
 const art=(n,q)=>n>.9?W.w[(W.w[0]==='putzwand1'?q&3:0)%W.w.length]:W.w[0]==='putzwand1'?'putzwand0':W.w[0];
 // Flächen: je Seite zusammenhängend, nur von abzweigenden Wänden unterbrochen
 const seite=(a0,b0,c0,quer,f)=>{for(const [a,b] of quer?[[a0,-d],[d,b0]]:[[a0,b0]])if(b-a>.01)f((a+b)/2,b-a);};
 const l=L?-.5:-d,r=R?.5:d,n=N?-.5:-d,s=S?.5:d;
 if(L||R||!N&&!S){seite(l,r,0,S,(m,q)=>B(art(q,tx),X+m,Z+d,0,q));seite(l,r,0,N,(m,q)=>B(art(q,tx),X+m,Z-d,PI,q));}else{if(!S)B(art(0),X,Z+d,0,DI);if(!N)B(art(0),X,Z-d,PI,DI);}
 if(N||S||!L&&!R){seite(n,s,0,R,(m,q)=>B(art(q,ty),X+d,Z+m,PI/2,q));seite(n,s,0,L,(m,q)=>B(art(q,ty),X-d,Z+m,-PI/2,q));}else{if(!R)B(art(0),X+d,Z,PI/2,DI);if(!L)B(art(0),X-d,Z,-PI/2,DI);}
 K(l,r,-d,d);if(N)K(-d,d,-.5,-d);if(S)K(-d,d,d,.5);
 // Pfosten an freien Enden und Ecken
 if(W.e&&(L+R+N+S<2||(L||R)&&(N||S)))for(const i of [-1,1])for(const j of [-1,1])au(o,W.e,X+i*(d-.02),0,Z+j*(d-.02),{f:W.ef||W.wf});}
// Hohe Säle (room.hoch aus schloss.js): Wände wachsen über die sichtbare Höhe hinaus weiter, darüber Balkendecke oder Gewölbe. Nur in der Ich-Ansicht
const saal=(r,tx,ty)=>{const x=tx-r.x0,y=ty-r.y0;return r.hoch.find(q=>x>=q[0]&&x<=q[2]&&y>=q[1]&&y<=q[3]);};
function hoheDecke(o,tx,ty,t,room,sty){const q=saal(room,tx,ty),X=tx+.5,Z=ty+.5,A=art(room,sty,0),st=A.hoch?{w:[A.hoch.w],aus:0,wf:A.hoch.wf}:A.stein,hell=(c,k)=>c.map(v=>v*k);
 if(!q){if(!wand(t)&&t!==T.DOOR)M.bau(o,'steinboden',X,2.14,Z,{s:[1,-1,1],f:[hell(st.wf[0],.8)]});return;}
 const H=q[4],off=(i,j)=>saal(room,tx+i,ty+j)?0:G.teilwand(tx+i,ty+j)||(!wand(G.tileAt(tx+i,ty+j))&&G.tileAt(tx+i,ty+j)!==T.DOOR?.5-DI/2:0),nx=(i,j)=>!saal(room,tx+i,ty+j);
 const l=nx(-1,0)?.4:0,r=nx(1,0)?.4:0,n=nx(0,-1)?.4:0,s=nx(0,1)?.4:0,mx=X+(r-l)/2,mz=Z+(s-n)/2,bx=1+l+r,bz=1+n+s,k=Math.max(1,Math.round((H-2.1)/2.1)),hh=(H-2.1)/k;
 for(const [i,j,ry] of [[0,-1,0],[-1,0,PI/2],[0,1,PI],[1,0,-PI/2]]){if(!nx(i,j))continue;const d=.5+off(i,j),a=i?(nx(0,-1)&&off(0,-1)?.37:0):(nx(-1,0)&&off(-1,0)?.37:0),b=i?(nx(0,1)&&off(0,1)?.37:0):(nx(1,0)&&off(1,0)?.37:0),m=(b-a)/2,x=X+i*d+(i?0:m),z=Z+j*d+(j?0:m);
  for(let e=0;e<k;e++)(st.aus?M.aus:M.bau)(o,st.w[0],x,2.1+e*hh,z,{r:ry,s:[1+a+b,hh/2.13,1],f:st.wf});
  M.bau(o,'kappe',x-i*.05,2.1,z-j*.05,{s:i?[.12,1,1+a+b]:[1+a+b,1,.12],f:[hell(st.wf[0],.62)]});
  const lauf=i?ty-room.y0-q[1]:tx-room.x0-q[0],lang=i?q[3]-q[1]:q[2]-q[0],mitte=Math.abs((lauf-lang/2)%3)<.51&&lauf>0&&lauf<lang;
  if(H>4&&mitte){const aus=!G.teilwand(tx+i,ty+j)&&wand(G.tileAt(tx+i,ty+j));if(aus)M.bau(o,'burgfenster',x-i*.06,2.5+(H-3.4)*.45,z-j*.06,{r:ry,s:Math.min(1.7,(H-2.5)/2),f:[hell(st.wf[0],.9),[.9,1.15,1.5],[.9,1.15,1.5]]});else if(H>5)M.bau(o,'banner',x-i*.06,H-1.0,z-j*.06,{r:ry,s:1.15,f:[(room.tuch||[[.10,.17,.36],[.46,.06,.08]])[lauf%2],[.30,.20,.12],[.85,.64,.22]]});}}
 if(t===T.PILLAR){if(A.hoch)M.bau(o,'pfosten',X,2.0,Z,{s:[2.6,(H-2)/2.25,2.6],f:[[.8,.7,.5],[.30,.21,.145]]});else M.bau(o,'saeule',X,2.1,Z,{s:[2,(H-2.1)/2.25,2],f:[room.stil&&room.stil.saeule||[.62,.60,.57]]});}
 const hz=[.30,.21,.145];if(q[5]==='h'){M.bau(o,'dielen'+(tx&1),mx,H,mz,{s:[bx,-1,bz],f:[hell(hz,1.05),hell(hz,.9),hell(hz,1.2)]});if(!((ty-room.y0-q[1])%2))M.bau(o,'deckenbalken',mx,H-.14,Z,{r:PI/2,s:[1.5,1.5,bx],f:[hell(hz,1.25)]});}
 else{M.bau(o,'steinboden',mx,H,mz,{s:[bx,-1,bz],f:[hell(st.wf[0],.8)]});if((ty-room.y0-q[1])%3===0)M.bau(o,'kappe',mx,H-.16,Z,{s:[bx,1,.34],f:[hell(st.wf[0],.62)]});}}
// Decke für die Ich-Ansicht: Holzdecke mit Balken in Häusern, Mauerwerk in Grüften, Fels in Höhlen
M.raumDecke=(o,tx,ty,room,sty,keller)=>{const t=G.tileAt(tx,ty);if(!o||!o.aus||!room||t===T.VOID)return;if(room.hoch){hoheDecke(o,tx,ty,t,room,sty);return;}if(wand(t)&&(room.long||!teilwand(tx,ty)))return;const key=room.id+(keller?1:0)+(G.SAH?'s':G.MOR?'m':'a');let A=merk.get(key);if(!A)merk.set(key,A=art(room,sty,keller));
 const X=tx+.5,Z=ty+.5,r=zufall(tx,ty,5),hell=(c,k)=>c.map(v=>v*k);
 const H=room.id==='drachen'&&G.DHALLE&&G.DHALLE.r,halle=(x,y)=>{x-=room.x0;y-=room.y0;return x>=H[0]&&x<=H[2]&&y>=H[1]&&y<=H[3];};
 // Drachenhalle: Kuppel statt niedriger Decke, die Felswände wachsen bis oben weiter
 if(H&&halle(tx,ty)){const kx=(tx-room.x0-(H[0]+H[2])/2)/((H[2]-H[0])/2),ky=(ty-room.y0-(H[1]+H[3])/2)/((H[3]-H[1])/2),h=4.2+5.2*Math.max(0,1-Math.pow(Math.max(Math.abs(kx),Math.abs(ky)),3))+zufall(tx>>1,ty>>1,6)*.5;M.aus(o,'felsgrund'+Math.floor(r*3),X,h,Z,{r:Math.floor(r*40)%4*PI/2,s:[1.05,-4,1.05],f:[hell(A.wf[0],.5)]});
  for(const [dx,dz,ry] of [[0,-1,0],[-1,0,PI/2],[0,1,PI],[1,0,-PI/2]]){const q=G.tileAt(tx+dx,ty+dz);if((wand(q)||!halle(tx+dx,ty+dz))&&!(wand(q)&&hoheWand(room,tx+dx,ty+dz)))M.aus(o,'felswand'+Math.floor(r*3),X+dx*.5,2.05,Z+dz*.5,{r:ry,s:[1,1.9,1],f:[hell(A.wf[0],.8)]});}return;}
 if(room.long&&!A.bau)M.aus(o,A.b[0]==='eisgrund'?'eisgrund':'felsgrund'+Math.floor(r*3),X,2.13,Z,{r:Math.floor(r*40)%4*PI/2,s:[1.02,-2,1.02],f:[hell(A.wf[0],.62)]});
 else if(room.long||keller)M.bau(o,'steinboden',X,2.12,Z,{s:[1,-1,1],f:[hell(room.long?A.wf[0]:[.74,.72,.69],.66)]});
 else{const b=A.holz.ef&&A.holz.ef[0]||[.42,.30,.21];M.bau(o,'dielen'+(tx&1),X,2.16,Z,{s:[1,-1,1],f:[hell(b,1.35),hell(b,1.2),hell(b,1.5)]});if(!(tx&1))M.bau(o,'deckenbalken',X,2.02,Z,{f:[hell(b,1.1)]});}};
};
