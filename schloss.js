// Aschenkrone · schloss.js: Schlösser mit mehreren Etagen und begehbaren Dächern, Türmen und Terrassen.
// Räume und Möbel stehen in einrichtung.js (Block OBEN), die Gebäude von außen in bau3d.js (M.burg, M.wuestenpalast, M.ausguck).
// Auf Dach und Türmen steht die Figur wie auf einem Balkon im Gelände des Hauses, nur höher (G.balk mit dach). In 2D und bei Grafik „Niedrig“ ist der Ausblick ein Raum.
(function(){
'use strict';
const G=window.G,TILE=G.TILE,T=G.T;if(!G.STADT||!window.AKE||!G.raumNeu)return;
const frei=(w,h)=>{for(let y=640;y<G.H-h-4;y+=4)for(let x=G.WW+8;x+w+3<G.W;x+=6){let ok=1;for(let j=-2;j<h+4&&ok;j++)for(let i=-2;i<w+4;i++)if(G.map[(y+j)*G.W+x+i]!==T.VOID){ok=0;break;}if(ok)return[x,y];}return null;};
const drei=()=>G.settings.mode!=='2d'&&G.settings.quality!=='low'&&!!G.R3D;
const im=(x,z,a,b,c,d)=>x>a&&x<b&&z>c&&z<d,kreis=(x,z,a,b,r)=>Math.hypot(x-a,z-b)<r;
let war=false,an=[0,0];
const setz=(x,y,fx,fy)=>{const P=G.P;P.x=x*TILE;P.y=y*TILE;P.prevX=null;P.fx=fx;P.fy=fy;P.dodgeT=0;P.z=0;G.camYaw=Math.atan2(fx,-fy);G.camPitch=0;G.enterT=.7;war=true;an=[P.x,P.y];if(G.phSetz)G.phSetz();};
const rein=(r,x,y,fy,n)=>{G.balk=null;G.room=r;setz(x+.5,y+.5,0,fy);G.sfx('creak');if(n)G.toast('🪜 '+n,'#ffe9b0');};
const zurTuer=(r,n)=>rein(r,r.door.tx,r.door.ty-1,-1,n),zurTreppe=(r,i,n)=>rein(r,r.stiegen[i],r.y0+1,1,n);
// Ein Raum nach seinem Plan; wand und boden wie im Plan angegeben
const raum=(b,id,anders)=>{const e=window.AKE('aldmark',id),w=e.plan[0].length,h=e.plan.length,s=frei(w,h);if(!s)return null;
 const r=G.raumNeu(Object.assign({},b,{id,name:e.name,room:null,_dslot:s}),w,h);r.einr=e;r.zones=e.zonen;r.schloss=id;r.oben={schloss:1};r.stiegen=[];const bd=anders||T[e.boden]||T.STONEF,wd=T[e.wand]||T.SWALL;r.floor=bd;
 for(let y=-1;y<=h;y++)for(let x=-1;x<=w;x++)if((x<0||y<0||x===w||y===h)&&G.tileAt(r.x0+x,r.y0+y)!==T.DOOR)G.map[(r.y0+y)*G.W+r.x0+x]=wd;
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){const c=e.plan[y][x],f=e.feld(x,y),t=c==='^'?T.STAIR:c==='#'?wd:c==='_'?T.CARPET:f?T[f[0]]:bd;if(c==='^')r.stiegen.push(r.x0+x);if(c==='C')r.truhe=[r.x0+x,r.y0+y];G.map[(r.y0+y)*G.W+r.x0+x]=t;}
 return r;};
// Ein Schloss: c = {id, g:Erdgeschoss oder 0, e:[Etagen], t:Turmstube, d:Ausblick als Raum (2D), stiege:[x,y] im Erdgeschoss, hoch:{Raum:[…]}, n:[Namen der Etagen], draussen(b)}
// c.draussen liefert {WO:{Ort:{h,n,ok}}, TUER:[[Ort,x,z,Zeichen,Text,Ziel]], an:[Ort,x,z] vor der Tür der obersten Etage, turm:[x,z] vor der Turmtür, spitze:[Ort,x,z]}
const alle=[],von=new Map();
function bauen(c){const b=G.BUILD.find(q=>q.id===c.id);if(!b||!b.room||c.breit&&b.w<c.breit)return;const S={K:b,c,R:{}},L=[...c.e,c.t,c.d].filter(Boolean);
 for(const id of L){const r=S.R[id]=raum(b,id,c.holz&&c.holz.includes(id)?T.WOOD:0);if(!r)return;von.set(r,S);}
 let g=b.room;if(c.g){const r=raum(b,c.g);if(!r)return;// neues, größeres Erdgeschoss: bekommt Kennung, Truhe und Platz des alten Raums
  const A=G.ROOMS,i=A.indexOf(g),j=A.indexOf(r);A[i]=r;A[j]=g;const id=g.id;g.id=id+'_alt';r.id=id;r.oben=null;g.chests.forEach((t,k)=>{const [x,y]=r.truhe;t.tx=x+k;t.ty=y;G.map[y*G.W+x+k]=T.CHEST;r.chests.push(t);});g.chests=[];b.room=r;g=r;S.gs=[r.stiegen[0],r.y0];}
 else{S.gs=[g.x0+c.stiege[0],g.y0+c.stiege[1]];G.map[S.gs[1]*G.W+S.gs[0]]=T.STAIR;}
 von.set(g,S);S.g=g;S.E=c.e.map(id=>S.R[id]);S.top=S.E[S.E.length-1];S.RT=S.R[c.t];S.RD=S.R[c.d];
 if(S.E[1]){const r=S.E[0];G.map[r.door.ty*G.W+r.door.tx]=T.SWALL;r.auf=r.stiegen[1];}if(S.RT)S.RT.auf=S.RT.stiegen[0];
 for(const k in c.hoch)(k==='g'?g:S.R[k]).hoch=c.hoch[k];if(c.tuch)for(const r of [g,...Object.values(S.R)]){r.tuch=c.tuch;r.stil=c.stil;r.sty=Object.assign({},G.roomStyle(r),c.licht);}
 S.hin=(k,x,z,fx,fy)=>{const w=S.D.WO[k];G.room=null;G.balk={dach:w,b,S,y:(b._by!=null?b._by:G.hgt(b.x+b.w/2,b.y+b.h))+w.h,save:g.ent,k};setz(x,z,fx,fy);G.sfx('door');G.toast((k==='dach'?'🏰 ':'🗼 ')+w.n,'#ffe9b0');};
 S.stube=()=>zurTuer(S.RT);S.innen=()=>zurTuer(S.top);S.D=c.draussen(b,S);alle.push(S);return S;}
// Türen und Treppen in den Räumen
const oT=G.obenTuer;G.obenTuer=()=>{const r=G.room,S=r&&r.schloss&&von.get(r);if(!S)return oT();if(r===S.g||S.E[1]&&r===S.E[0]){G.room=null;G.balk=null;G.P.x=S.g.ent.x;G.P.y=S.g.ent.y;G.P.prevX=null;return;}if(war)return;const D=S.D;
 if(r===S.top)drei()?S.hin(...D.an,0,1):S.RT?S.stube():zurTuer(S.RD,S.RD.name);else if(r===S.RT)drei()?S.hin('dach',...D.turm,0,1):S.innen();else if(r===S.RD)S.RT?zurTreppe(S.RT,0):S.innen();};
const oR=G.balkRauf;G.balkRauf=()=>{const r=G.room,S=r&&von.get(r);if(!S)return oR();if(war)return;const E=S.E,n=S.c.n;
 if(r===S.g)zurTreppe(E[0],0,n[0]);else if(r===E[1])zurTreppe(E[0],1);else if(r===E[0])Math.floor(G.P.x/TILE)>r.stiegen[0]+3&&E[1]?zurTreppe(E[1],0,n[1]):rein(S.g,S.gs[0],S.gs[1]+1,1);else if(r===S.RT)drei()?S.hin(...S.D.spitze,0,1):zurTuer(S.RD,S.RD.name);};
// Bedienung auf dem Dach: nur die Türen dort, nichts vom Hof darunter
const aE=G.extraTarget;G.extraTarget=(best,bd)=>{const q=G.balk;if(!q||!q.S)return aE(best,bd);let t=null,m=1.35;for(const d of q.S.D.TUER)if(d[0]===q.k){const e=Math.hypot(d[1]-G.P.x/TILE,d[2]-G.P.y/TILE);if(e<m){m=e;t={k:'turm',d};}}return t;};
const aP=G.extraPos;G.extraPos=q=>q.k==='turm'?{x:q.d[1]*TILE,y:q.d[2]*TILE}:aP(q);const aL=G.extraLabel;G.extraLabel=q=>q.k==='turm'?[q.d[3],q.d[4]]:aL(q);const aA=G.extraAct;G.extraAct=q=>q.k==='turm'?q.d[5]():aA(q);
const aufTuer=()=>{const t=G.room&&G.tileAt(Math.floor(G.P.x/TILE),Math.floor((G.P.y+6)/TILE));return t===T.STAIR||t===T.DOOR;};
const up=G.update;G.update=dt=>{up(dt);const P=G.P,q=G.balk;if(!P)return;if(war&&!aufTuer()&&(Math.hypot((G.input||0).x||0,(G.input||0).y||0)<.2||Math.hypot(P.x-an[0],P.y-an[1])>TILE*1.3))war=false;
 if(!q||!q.S)return;const x=P.x/TILE,z=P.y/TILE,b=q.b;if(G.room||P.dead||Math.abs(x-b.x-b.w/2)>b.w/2+4||Math.abs(z-b.y-b.h/2)>b.h/2+4){G.balk=null;if(G.phSetz)G.phSetz();return;}if(!drei()){q.S.RT?q.S.stube():q.S.innen();return;}if(b._by!=null)q.y=b._by+q.dach.h;if(!q.dach.ok(x,z)&&q.gut){P.x=q.gut[0];P.y=q.gut[1];}else q.gut=[P.x,P.y];};
// Dach einer großen Steinburg (M.burg): zwei Palasgebäude, Bergfried in der Mitte, vorn zwei offene Ecktürme
const steinburg=(H,n,nb)=>(b,S)=>{const X=b.x,Z=b.y,W=b.w,cx=X+W/2,cz=Z+b.h/2,zf=Z+b.h,vier=[[-4,-4.6],[4,-4.6],[-4,3.4],[4,3.4]],hin=S.hin,pz=Z+14.7;return{
 WO:{dach:{h:H+.02,n,ok:(x,z)=>x>X+.75&&x<X+W-.75&&z>Z+.75&&z<zf-.75&&!im(x,z,cx-15.9,cx-6.1,Z+4.1,Z+14.9)&&!im(x,z,cx+6.1,cx+15.9,Z+4.1,Z+14.9)&&!im(x,z,cx-4.4,cx+4.4,cz-5,cz+3.8)
   &&![[X,Z],[X+W,Z],[X,zf],[X+W,zf]].some(q=>kreis(x,z,q[0],q[1],2.9))&&!kreis(x,z,cx-6.5,zf+.2,1.95)&&!kreis(x,z,cx+6.5,zf+.2,1.95)&&!vier.some(q=>kreis(x,z,cx+q[0],cz+q[1],1.5))},
  berg:{h:H+8.02,n:nb,ok:(x,z)=>Math.abs(x-cx)<3.6&&Math.abs(z-cz+.6)<3.6&&!vier.some(q=>kreis(x,z,cx+q[0],cz+q[1],1.5))&&!kreis(x,z,cx,cz-.6,.35)},
  west:{h:H+4.55,n:'Westturm',ok:(x,z)=>kreis(x,z,X,zf,2.0)},ost:{h:H+4.55,n:'Ostturm',ok:(x,z)=>kreis(x,z,X+W,zf,2.0)}},
 TUER:[['dach',cx-11,pz,'🚪','Ins Schloss',S.innen],['dach',cx,cz+3.5,'🗼','In den Bergfried',S.stube],
  ['dach',X+2.1,zf-2.1,'🗼','Auf den Westturm',()=>hin('west',X,zf-.3,0,1)],['dach',X+W-2.1,zf-2.1,'🗼','Auf den Ostturm',()=>hin('ost',X+W,zf-.3,0,1)],
  ['west',X+.9,zf-.9,'🪜','Hinunter',()=>hin('dach',X+2.6,zf-2.6,.7,-.7)],['ost',X+W-.9,zf-.9,'🪜','Hinunter',()=>hin('dach',X+W-2.6,zf-2.6,-.7,-.7)],
  ['berg',cx,cz-2.9,'🪜','Hinunter',()=>zurTreppe(S.RT,0)]],
 an:['dach',cx-11,pz+.8],turm:[cx,cz+4.4],spitze:['berg',cx,cz-2.2]};};
// Deckenhöhen für die Ich-Ansicht: [x0,y0,x1,y1,Höhe,Art]; h = Holzbalken, g = Gewölbe aus Stein
const EI=bauen({id:'keep',breit:30,e:['schloss1','schloss2'],t:'schlossturm',d:'schlossdach',holz:['schloss1','schloss2'],stiege:[16,12],n:['Obere Halle','Unter dem Dach'],draussen:steinburg(8.5,'Dach von Schloss Eichenhain','Bergfried'),hoch:{
 g:[[9,0,26,10,7.4,'h'],[0,0,7,10,3.4,'g'],[28,0,35,10,3.6,'h'],[0,12,12,23,5.6,'h'],[14,12,21,23,5.6,'g'],[23,12,35,17,3.6,'h'],[23,19,35,23,4.4,'h']],
 schloss1:[[0,0,12,10,5.6,'h'],[14,0,21,23,5,'g'],[23,0,35,10,4.4,'h'],[0,12,12,23,7,'g'],[23,12,35,17,3.3,'h'],[23,19,35,23,3.3,'h']],
 schloss2:[[0,0,8,11,5,'h'],[10,0,17,11,3.4,'h'],[19,0,27,11,3,'h']],schlossturm:[[0,0,7,7,4.2,'g']]}});
bauen({id:'dornkeep',breit:30,g:'dorn0',e:['dorn1'],t:'dornturm',d:'dorndach',n:['Dunkle Galerie'],tuch:[[.17,.07,.24],[.10,.09,.11]],
 stil:{stein:[[.50,.475,.53]],boden:[.43,.41,.46],saeule:[.34,.32,.37],laeufer:[.16,.05,.22]},licht:{lc:[1.5,.9,2.1],amb:[[.62,.58,.74],[.29,.26,.38]]},draussen:steinburg(5.6,'Dach der Dornenfeste','Bergfried der Dornenfeste'),hoch:{
 g:[[9,0,20,18,8,'g'],[0,0,7,9,4,'h'],[0,11,7,18,3.4,'g'],[22,0,29,9,5.4,'g'],[22,11,29,18,3.4,'h']],dorn1:[[0,0,8,14,4,'h'],[10,0,17,14,5.2,'g'],[19,0,27,14,7,'g']],dornturm:[[0,0,7,7,4.2,'g']]}});
bauen({id:'fhall',e:['rot1'],d:'rotdach',stiege:[13,0],n:['Diele'],tuch:[[.42,.17,.06],[.16,.28,.16]],stil:{hoch:1,laeufer:[.16,.28,.16]},licht:{},hoch:{g:[[0,0,15,11,6.4,'h']],rot1:[[0,0,7,10,4.2,'h'],[9,0,11,10,3,'h'],[13,0,19,10,4.2,'h']]},
 draussen:(b,S)=>{const cx=b.x+b.w/2,cz=b.y+b.h/2;return{WO:{warte:{h:b.warte=10.4,n:'Ausguck der Rotfellhalle',ok:(x,z)=>Math.abs(x-cx)<2.2&&Math.abs(z-cz)<1.7}},TUER:[['warte',cx-1.6,cz-1.1,'🪜','Hinunter',S.innen]],an:['warte',cx,cz]};}});
bauen({id:'spal',e:['palast1'],d:'palastdach',stiege:[11,0],n:['Palmenhof'],tuch:[[.07,.30,.32],[.60,.42,.16]],
 stil:{w:'putzwand0',stein:[[1.0,.90,.72],[.10,.42,.44]],boden:[.98,.88,.70],fliesen:[.30,.62,.64],saeule:[.96,.88,.72],laeufer:[.07,.30,.32]},licht:{lc:[2.3,1.7,.9],amb:[[.78,.72,.60],[.40,.36,.28]]},hoch:{g:[[0,0,15,11,6.6,'g']],palast1:[[0,0,8,10,4.6,'g'],[10,0,14,10,5.4,'g'],[16,0,23,10,6,'g']]},
 draussen:(b,S)=>{const X=b.x,Z=b.y,W=b.w,cx=X+W/2,zf=Z+b.h;return{WO:{terr:{h:3.94,n:'Dachterrasse des Palasts',ok:(x,z)=>x>X+.7&&x<X+W-.7&&z>Z+.7&&z<zf-.7&&!im(x,z,X+4.6,X+W-4.6,Z,zf-3.6)&&![X+.7,X+W-.7].some(a=>kreis(x,z,a,zf-.7,2)||kreis(x,z,a,Z+.7,2))&&!kreis(x,z,cx-9.6,zf-2.4,1.7)&&!kreis(x,z,cx+9.6,zf-2.4,1.7)}},TUER:[['terr',cx,zf-3.5,'🚪','In den Palast',S.innen]],an:['terr',cx,zf-2.6]};}});
if(EI)G.SCHLOSS={R:EI.R,WO:EI.D.WO,TUER:EI.D.TUER,hin:EI.hin,K:EI.K,alle,auf:b=>b.w>20&&alle.some(S=>S.K===b)};
})();
