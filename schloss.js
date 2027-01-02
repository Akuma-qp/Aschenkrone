// Aschenkrone · schloss.js: Schloss Eichenhain hat mehrere Etagen, das Dach und drei Türme sind begehbar.
// Räume und Möbel stehen in einrichtung.js (schloss1, schloss2, schlossturm, schlossdach), die Burg von außen in bau3d.js (M.burg).
// Auf Dach und Türmen steht die Figur wie auf einem Balkon im Gelände des Hauses, nur höher (G.balk mit dach). In 2D und bei Grafik „Niedrig“ ist die Turmplattform ein Raum.
(function(){
'use strict';
const G=window.G,TILE=G.TILE,T=G.T,PI=Math.PI,K=G.STADT&&G.BUILD.find(b=>b.id==='keep'),KR=K&&K.room;if(!KR||!window.AKE||!G.raumNeu||K.w<30)return;
// ---- Räume ----
const frei=(w,h)=>{for(let y=640;y<G.H-h-4;y+=4)for(let x=G.WW+8;x+w+3<G.W;x+=6){let ok=1;for(let j=-2;j<h+4&&ok;j++)for(let i=-2;i<w+4;i++)if(G.map[(y+j)*G.W+x+i]!==T.VOID){ok=0;break;}if(ok)return[x,y];}return null;};
const R={};
for(const id of ['schloss1','schloss2','schlossturm','schlossdach']){const e=window.AKE('aldmark',id),w=e.plan[0].length,h=e.plan.length,s=frei(w,h);if(!s)return;
 const r=G.raumNeu(Object.assign({},K,{id,name:e.name,room:null,_dslot:s}),w,h);r.einr=e;r.zones=e.zonen;r.schloss=id;r.oben={schloss:1};r.stiegen=[];const holz=id==='schloss1'||id==='schloss2',bd=holz?T.WOOD:T.STONEF;r.floor=bd;for(let y=-1;y<=h;y++)for(let x=-1;x<=w;x++)if((x<0||y<0||x===w||y===h)&&G.tileAt(r.x0+x,r.y0+y)!==T.DOOR)G.map[(r.y0+y)*G.W+r.x0+x]=T.SWALL;
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){const c=e.plan[y][x],f=e.feld(x,y),t=c==='^'?T.STAIR:c==='#'?T.SWALL:c==='_'?T.CARPET:f?T[f[0]]:bd;if(c==='^')r.stiegen.push(r.x0+x);G.map[(r.y0+y)*G.W+r.x0+x]=t;}
 R[id]=r;}
const R1=R.schloss1,R2=R.schloss2,RT=R.schlossturm,RD=R.schlossdach;
G.map[R1.door.ty*G.W+R1.door.tx]=T.SWALL;G.map[KR.y0*G.W+12*G.W+KR.x0+16]=T.STAIR;R1.auf=R1.stiegen[1];RT.auf=RT.stiegen[0];
// Deckenhöhen für die Ich-Ansicht: [x0,y0,x1,y1,Höhe,Art]; h = Holzbalken, g = Gewölbe aus Stein
KR.hoch=[[9,0,26,10,7.4,'h'],[0,0,7,10,3.4,'g'],[28,0,35,10,3.6,'h'],[0,12,12,23,5.6,'h'],[14,12,21,23,5.6,'g'],[23,12,35,17,3.6,'h'],[23,19,35,23,4.4,'h']];
R1.hoch=[[0,0,12,10,5.6,'h'],[14,0,21,23,5,'g'],[23,0,35,10,4.4,'h'],[0,12,12,23,7,'g'],[23,12,35,17,3.3,'h'],[23,19,35,23,3.3,'h']];
R2.hoch=[[0,0,8,11,5,'h'],[10,0,17,11,3.4,'h'],[19,0,27,11,3,'h']];RT.hoch=[[0,0,7,7,4.2,'g']];
// ---- Dach und Türme ----
const X=K.x,Z=K.y,W=K.w,D=K.h,cx=X+W/2,cz=Z+D/2,zf=Z+D,DH=8.52,im=(x,z,a,b,c,d)=>x>a&&x<b&&z>c&&z<d,kreis=(x,z,a,b,r)=>Math.hypot(x-a,z-b)<r;
const WO={
 dach:{h:DH,n:'Dach von Schloss Eichenhain',ok:(x,z)=>x>X+.75&&x<X+W-.75&&z>Z+.75&&z<zf-.75&&!im(x,z,cx-15.9,cx-6.1,cz-7.9,cz+2.9)&&!im(x,z,cx+6.1,cx+15.9,cz-7.9,cz+2.9)&&!im(x,z,cx-4.4,cx+4.4,cz-5,cz+3.8)
   &&![[X,Z],[X+W,Z],[X,zf],[X+W,zf]].some(q=>kreis(x,z,q[0],q[1],2.9))&&!kreis(x,z,cx-6.5,zf+.2,1.95)&&!kreis(x,z,cx+6.5,zf+.2,1.95)&&![[-4,-4.6],[4,-4.6],[-4,3.4],[4,3.4]].some(q=>kreis(x,z,cx+q[0],cz+q[1],1.5))},
 berg:{h:DH+8,n:'Bergfried',ok:(x,z)=>Math.abs(x-cx)<3.6&&Math.abs(z-cz+.6)<3.6&&![[-4,-4.6],[4,-4.6],[-4,3.4],[4,3.4]].some(q=>kreis(x,z,cx+q[0],cz+q[1],1.5))&&!kreis(x,z,cx,cz-.6,.35)},
 west:{h:13.05,n:'Westturm',ok:(x,z)=>kreis(x,z,X,zf,2.0)},ost:{h:13.05,n:'Ostturm',ok:(x,z)=>kreis(x,z,X+W,zf,2.0)}};
const drei=()=>G.settings.mode!=='2d'&&G.settings.quality!=='low'&&!!G.R3D;
let war=false,an=[0,0];
const setz=(x,y,fx,fy)=>{const P=G.P;P.x=x*TILE;P.y=y*TILE;P.prevX=null;P.fx=fx;P.fy=fy;P.dodgeT=0;P.z=0;G.camYaw=Math.atan2(fx,-fy);G.camPitch=0;G.enterT=.7;war=true;an=[P.x,P.y];if(G.phSetz)G.phSetz();};
const rein=(r,x,y,fy,n)=>{G.balk=null;G.room=r;setz(x+.5,y+.5,0,fy);G.sfx('creak');if(n)G.toast(n,'#ffe9b0');};
const hin=(k,x,z,fx,fy)=>{const w=WO[k];G.room=null;G.balk={dach:w,b:K,y:(K._by!=null?K._by:G.hgt(cx,zf))+w.h,save:KR.ent,k};setz(x,z,fx,fy);G.sfx('door');G.toast((k==='dach'?'🏰 ':'🗼 ')+w.n,'#ffe9b0');};
// Türen: [Ort, x, z, Zeichen, Text, Ziel]
const stube=()=>rein(RT,RT.door.tx,RT.door.ty-1,-1),dachauf=()=>hin('dach',cx-11,cz+3.5,0,1);
const TUER=[['dach',cx-11,cz+2.7,'🚪','Ins Schloss',()=>rein(R2,R2.door.tx,R2.door.ty-1,-1)],['dach',cx,cz+3.5,'🗼','In den Bergfried',stube],
 ['dach',X+2.1,zf-2.1,'🗼','Auf den Westturm',()=>hin('west',X,zf-.3,0,1)],['dach',X+W-2.1,zf-2.1,'🗼','Auf den Ostturm',()=>hin('ost',X+W,zf-.3,0,1)],
 ['west',X+.9,zf-.9,'🪜','Hinunter',()=>hin('dach',X+2.6,zf-2.6,.7,-.7)],['ost',X+W-.9,zf-.9,'🪜','Hinunter',()=>hin('dach',X+W-2.6,zf-2.6,-.7,-.7)],
 ['berg',cx,cz-2.9,'🪜','Hinunter',()=>rein(RT,RT.stiegen[0],RT.y0+1,1)]];
const oT=G.obenTuer;G.obenTuer=()=>{const r=G.room;if(!r||!r.schloss)return oT();if(r===R1){G.room=null;G.balk=null;G.P.x=KR.ent.x;G.P.y=KR.ent.y;G.P.prevX=null;return;}if(war)return;
 if(r===R2)drei()?dachauf():stube();else if(r===RT)drei()?hin('dach',cx,cz+4.4,0,1):rein(R2,R2.door.tx,R2.door.ty-1,-1);else rein(RT,RT.stiegen[0],RT.y0+1,1);};
const oR=G.balkRauf;G.balkRauf=()=>{const r=G.room;if(!r||r!==KR&&!r.schloss)return oR();if(war)return;const x=Math.floor(G.P.x/TILE);
 if(r===KR)rein(R1,R1.stiegen[0],R1.y0+1,1,'🪜 Obere Halle');else if(r===R1)x>R1.x0+18?rein(R2,R2.stiegen[0],R2.y0+1,1,'🪜 Unter dem Dach'):rein(KR,KR.x0+16,KR.y0+13,1);else if(r===R2)rein(R1,R1.stiegen[1],R1.y0+1,1);else if(r===RT)drei()?hin('berg',cx,cz-2.2,0,1):rein(RD,RD.door.tx,RD.door.ty-1,-1,'🗼 Turmplattform');};
// Bedienung auf dem Dach: nur die Türen dort, nichts vom Hof darunter
const aE=G.extraTarget;G.extraTarget=(best,bd)=>{const q=G.balk;if(!q||!q.dach)return aE(best,bd);let t=null,m=1.35;for(const d of TUER)if(d[0]===q.k){const e=Math.hypot(d[1]-G.P.x/TILE,d[2]-G.P.y/TILE);if(e<m){m=e;t={k:'turm',d};}}return t;};
const aP=G.extraPos;G.extraPos=q=>q.k==='turm'?{x:q.d[1]*TILE,y:q.d[2]*TILE}:aP(q);const aL=G.extraLabel;G.extraLabel=q=>q.k==='turm'?[q.d[3],q.d[4]]:aL(q);const aA=G.extraAct;G.extraAct=q=>q.k==='turm'?q.d[5]():aA(q);
const aufTuer=()=>{const t=G.room&&G.tileAt(Math.floor(G.P.x/TILE),Math.floor((G.P.y+6)/TILE));return t===T.STAIR||t===T.DOOR;};
const up=G.update;G.update=dt=>{up(dt);const P=G.P,q=G.balk;if(!P)return;if(war&&!aufTuer()&&(Math.hypot((G.input||0).x||0,(G.input||0).y||0)<.2||Math.hypot(P.x-an[0],P.y-an[1])>TILE*1.3))war=false;
 if(!q||!q.dach)return;const x=P.x/TILE,z=P.y/TILE;if(G.room||P.dead||Math.abs(x-cx)>W/2+4||Math.abs(z-cz)>D/2+4){G.balk=null;if(G.phSetz)G.phSetz();return;}if(!drei()){stube();return;}if(K._by!=null)q.y=K._by+q.dach.h;if(!q.dach.ok(x,z)&&q.gut){P.x=q.gut[0];P.y=q.gut[1];}else q.gut=[P.x,P.y];};
G.SCHLOSS={R,WO,TUER,hin,K,auf:b=>b===K};
})();
