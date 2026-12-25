// innen3d.js: Böden, Wände und Türrahmen in Häusern und Dungeons aus dem Baukasten (modelle/bau.bin und aussen.bin,
// gebaut mit bau.py und aussen.py). M.raumTeil(mb,tx,ty,t,room,sty) setzt eine Kachel und gibt true zurück, wenn sie fertig ist;
// false = Modelle fehlen oder "Niedrig", dann zeichnet r3d.js die alte Form.
'use strict';
window.AKINN=function(M,{G}){const T=G.T,PI=Math.PI,mul=(c,k)=>k.length?[c[0]*k[0],c[1]*k[1],c[2]*k[2]]:c.map(v=>v*k);
const zufall=(x,y,k)=>{const s=Math.sin(x*127.1+y*311.7+k*74.7)*43758.5453;return s-Math.floor(s);};
const HOEHLE=new Set(['cave','grotto','wolfden','banditcave','mine','icecave','kristall','huegelgrab','dornengrab']);
const wand=q=>q===T.IWALL||q===T.SWALL;
// Aussehen eines Raums: w = Wandteile, wf = Farben, b = Bodenteile, bf = Bodenfarben, e = Eckteil
function art(room,sty,keller){const id=room.id||'',L=room.long;if(L){const tn=L.tint||[1,1,1];
  if(HOEHLE.has(id)){const eis=id==='icecave',sand=G.SAH&&id!=='mine';return {aus:1,w:eis?['eiswand0','eiswand1','felswand1','felswand2']:['felswand0','felswand1','felswand2'],wf:[mul([.80,.76,.72],tn)],e:'felsecke',b:sand?['sandgrund']:eis?['eisgrund']:['felsgrund0','felsgrund1','felsgrund2'],bf:[mul(eis?[.56,.63,.70]:[.60,.60,.60],tn.map(v=>v*.45+.55))],k:[.085,.075,.07]};}
  if(id==='pyramid')return {aus:1,w:['reliefwand','gruftwand','reliefwand'],wf:[mul([.92,.80,.60],tn),mul([1.0,.86,.62],tn)],b:['steinboden'],bau:1,bf:[mul([.86,.74,.55],tn)],k:[.10,.08,.06]};
  return {aus:1,w:['gruftwand'],wf:[mul([.74,.72,.69],tn)],b:id==='cellar'||id==='hut'||id==='witchhut'?['bruchboden']:['steinboden'],bau:1,bf:[mul([.70,.68,.64],tn)],k:[.085,.078,.072]};}
 const wt=sty?sty.wt:[1,1,1],ft=sty?sty.ft:[1,1,1],dk=G.MOR?.86:1;
 const holz=mul(mul([.58,.45,.33],ft),dk),r={bau:1,w:null,b:['dielen0','dielen1'],bf:[holz,mul(holz,.86),mul(holz,1.10)],k:[.16,.135,.115]};
 const balken=mul([.40,.29,.21],dk);
 r.stein={w:['gruftwand'],aus:1,wf:[mul([.82,.79,.74],dk)]};
 if(keller)r.holz=r.stein;else if(G.SAH)r.holz={w:['putzwand0'],wf:[mul([.96,.84,.66],mul(wt,.25).map(v=>v+.75)),[.52,.35,.22]],e:'eckholz',ef:[[.52,.35,.22]]};
 else if(sty&&sty.pl)r.holz={w:['putzwand1','putzwand0','putzwand2','putzwand0'],wf:[mul([.98,.92,.81],dk),balken],e:'eckholz',ef:[balken]};
 else r.holz={w:['taefelwand'],wf:[mul(mul([.62,.48,.36],wt),dk),mul(mul([.44,.32,.23],wt),dk)],e:'eckholz',ef:[mul(mul([.44,.32,.23],wt),dk)]};
 return r;}
const merk=new Map();M.istHoehle=r=>!!(r&&HOEHLE.has(r.id));
M.raumTeil=(mb,tx,ty,t,room,sty,keller,bod)=>{const o=mb.bau;if(!o||!o.aus||!room||t===T.STAIR)return 0;const key=room.id+(keller?1:0)+(G.SAH?'s':G.MOR?'m':'a');let A=merk.get(key);if(!A)merk.set(key,A=art(room,sty,keller));
 const X=tx+.5,Z=ty+.5,at=(i,j)=>G.tileAt(tx+i,ty+j),r=zufall(tx,ty,3);
 if(wand(t)){const u=at(0,1),tief=u===T.VOID||u===T.DOOR,W=A.w?A:t===T.SWALL?A.stein:A.holz,p=(k,x,y,z,e)=>(W.aus?M.aus:M.bau)(o,k,x,y,z,e);
  let innen=1;for(let j=-1;j<2&&innen;j++)for(let i=-1;i<2;i++)if(!wand(at(i,j))&&at(i,j)!==T.VOID){innen=0;break;}
  M.bau(o,'kappe',X,tief?.46:2.13,Z,{f:[A.k]});if(innen)return 1;
  if(tief){for(const [dx,dz,ry] of [[0,-1,PI],[1,0,PI/2],[-1,0,-PI/2]])if(!wand(at(dx,dz))||at(dx,dz)===T.DOOR)M.bau(o,'lehmwand',X+dx*.49,-.02,Z+dz*.49,{r:ry,s:[1,.214,1],f:[mul(A.k,2.2)]});return 1;}
  const hoch=(i,j)=>{const q=at(i,j);if(!wand(q))return 0;const v=at(i,j+1);return v!==T.VOID&&v!==T.DOOR;};
  for(const [dx,dz,ry] of [[0,1,0],[1,0,PI/2],[0,-1,PI],[-1,0,-PI/2]]){if(hoch(dx,dz))continue;const v=at(dx,dz);if(v===T.VOID&&dz<=0)continue;const n=Math.floor(room.id==='icecave'?zufall(Math.floor(tx/5),Math.floor(ty/5),7)*2+zufall(tx,ty,8)*2:zufall(tx,ty,7+dx*3+dz)*W.w.length);p(W.w[(W.w[0]==='putzwand1'?(dx?ty:tx)&3:n)%W.w.length],X+dx*.5,0,Z+dz*.5,{r:ry,f:W.wf});}
  if(W.e)for(const i of [-1,1])for(const j of [-1,1])if(!hoch(i,0)&&!hoch(0,j)&&at(i,0)!==T.VOID&&at(0,j)!==T.VOID)p(W.e,X+i*.48,0,Z+j*.48,{f:W.ef||W.wf});
  return 1;}
 if(t===T.WATER||t===T.LAVA)return room.long?2:0;
 if(t===T.DOOR){M.bau(o,'steinboden',X,.0,Z,{f:[[1.5,1.36,1.10]]});M.bau(o,'tuerrahmen',X,0,Z-.30,{f:[[.42,.30,.21],[.8,.78,.72]]});if(!room.long)M.bau(o,'fussmatte',X,.012,ty-.36,{f:[[.80,.68,.46]]});return 3;}
 const stroh=bod===T.STRAW,sand=bod===T.SAND,stein=bod===T.STONEF||keller;
 if(room.long){const k=A.b[Math.floor(r*A.b.length)],q=Math.floor(zufall(tx,ty,9)*4)*PI/2;if(stroh)M.aus(o,'felsgrund0',X,0,Z,{r:q,f:[[.52,.50,.43]]});else if(sand)M.aus(o,'sandgrund',X,0,Z,{r:q,f:A.bf});else (A.bau?M.bau:M.aus)(o,k,X,0,Z,{r:A.bau?(q>1.6?PI:0):q,f:A.bf});return 3;}
 if(stroh)M.aus(o,'felsgrund'+(r<.5?0:1),X,0,Z,{r:Math.floor(r*4)*PI/2,f:[[.62,.52,.38]]});
 else if(sand)M.aus(o,'sandgrund',X,0,Z,{f:[[1,.92,.76]]});
 else if(stein)M.bau(o,keller?'bruchboden':'steinboden',X,0,Z,{r:r<.5?PI:0,f:[mul(sty&&!keller?mul([.80,.77,.72],sty.ft):[.72,.70,.67],G.MOR?.88:1)]});
 else if(G.SAH&&room.b&&room.b.status>=2)M.bau(o,'fliesenboden',X,0,Z,{f:[[.42,.66,.70]]});
 else M.bau(o,'dielen'+(tx&1),X,0,Z,{f:A.bf});
 return 3;};
// Decke für die Ich-Ansicht: Holzdecke mit Balken in Häusern, Mauerwerk in Grüften, Fels in Höhlen
M.raumDecke=(o,tx,ty,room,sty,keller)=>{const t=G.tileAt(tx,ty);if(!o||!o.aus||!room||t===T.VOID||wand(t))return;const key=room.id+(keller?1:0)+(G.SAH?'s':G.MOR?'m':'a');let A=merk.get(key);if(!A)merk.set(key,A=art(room,sty,keller));
 const X=tx+.5,Z=ty+.5,r=zufall(tx,ty,5),hell=(c,k)=>c.map(v=>v*k);
 if(room.long&&!A.bau)M.aus(o,A.b[0]==='eisgrund'?'eisgrund':'felsgrund'+Math.floor(r*3),X,2.13,Z,{r:Math.floor(r*40)%4*PI/2,s:[1.02,-2,1.02],f:[hell(A.wf[0],.62)]});
 else if(room.long||keller)M.bau(o,'steinboden',X,2.12,Z,{s:[1,-1,1],f:[hell(room.long?A.wf[0]:[.74,.72,.69],.66)]});
 else{const b=A.holz.ef&&A.holz.ef[0]||[.42,.30,.21];M.bau(o,'dielen'+(tx&1),X,2.16,Z,{s:[1,-1,1],f:[hell(b,1.35),hell(b,1.2),hell(b,1.5)]});if(!(tx&1))M.bau(o,'deckenbalken',X,2.02,Z,{f:[hell(b,1.1)]});}};
};
