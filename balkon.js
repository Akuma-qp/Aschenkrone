// Aschenkrone · balkon.js: begehbare Balkone an der Rückseite mancher Stadthäuser.
// Im Haus steht an der Rückwand eine Stiege (T.STAIR). Wer sie betritt, kommt auf den Balkon, durch die Balkontür geht es zurück, mit einem Sprung übers Geländer hinunter.
// Die Spielfigur steht dabei im Gelände hinter dem Haus (G.balk gesetzt), nur höher. Gespeichert wird deshalb immer ein begehbarer Platz.
(function(){
'use strict';
const G=window.G,TILE=G.TILE,T=G.T,PI=Math.PI,BL={},B2=1.42;G.BALKON=BL;G.balk=null;
const WER=['tavern','h1','h2','h5','h6','h8','h9','h11','bakery','trank','cas1','h3'];
const fest=new Set([T.HOUSE,T.WALL,T.CWALL,T.TOWER,T.WATER,T.TREE,T.WELL,T.ROCK,T.FWALL,T.CLIFF]),at=(x,y)=>G.tileAt(x,y);
if(G.STADT)for(const id of WER){const b=G.BUILD.find(q=>q.id===id),r=b&&b.room;if(!r||!(b.hoch>1)||r.player)continue;const cx=b.x+b.w/2;let ok=1;
 for(let y=b.y-3;y<b.y;y++)for(let x=Math.floor(cx-B2);x<=Math.floor(cx+B2);x++)if(fest.has(at(x,y)))ok=0;if(!ok)continue;
 let st=null;for(let x=0;x<r.w;x++){const a=at(r.x0+x,r.y0),c=at(r.x0+x,r.y0+1),f=t=>t===r.floor||t===T.CARPET;if(f(a)&&f(c)&&(!st||Math.abs(x-r.w/2)<Math.abs(st-r.w/2)))st=x+.001;}if(st==null)continue;st=Math.floor(st);
 G.map[r.y0*G.W+r.x0+st]=T.STAIR;BL[id]={b,r,sx:r.x0+st,sy:r.y0,cx,z:b.y};}
// Höhe des Balkonbodens über dem Gelände an der Stelle der Figur
G.balkH=()=>{const q=G.balk,P=G.P;if(!q||G.settings.mode==='2d')return 0;if(q.y==null){let m=-1e9;const b=q.b;for(let z=b.y;z<=b.y+b.h;z++)for(let x=b.x;x<=b.x+b.w;x++)m=Math.max(m,G.hgt(x,z));q.y=m+2.34;}const R=G.R3D,g=R&&R.groundH?R.groundH(P.x/TILE,P.y/TILE):G.hgt(P.x/TILE,P.y/TILE);return Math.max(0,q.y-g);};
// ---- Obergeschoss: Die Stiege führt in ein eigenes Zimmer, erst dessen Tür auf den Balkon. Im Plan liegt die Balkontür unten, das Haus ist dort also von hinten gesehen. ----
// Ein Zeichen je Feld wie in core.js (LEG), passend zu dem, der dort wohnt. '^' = Stiege nach unten
const LG={B:'BED',T:'TABLE',b:'BARREL',S:'SHELF',H:'HEARTH',c:'CRATE',k:'SACK',R:'RACK',L:'LOOM',W:'BENCH',M:'ARMOR',P:'DESK',Z:'WHEEL',V:'DIVAN',F:'FUR',_:'CARPET',h:'HAY',K:'CAULDRON',N:'COUNTER'};
const OBEN={tavern:['B.S#S.B#^bb','B..#..B#..c','...#...#...','#.###.##...','...__......','TT.__...V.P'],h1:['M.R.^.SS','........','B.____.P','B.____..','..TT...c'],h2:['BB.^.HS','BB.....','..__..Z','S.__..k'],h5:['S.B.^.c','..B....','.__..TT','.__...k'],h6:['L.Z.^S','L.....','..__.B','k.__.B'],h8:['SSS.^.K','......b','B.__..P','B.__..S'],
 h9:['k.h.^.B','k.....B','..TT...','S....bb'],h11:['B.B.^H','B.B...','..__.T','S.__.c'],bakery:['kk.^.BB','k....BB','..__...','S.__..T'],trank:['S.K.^.S','S.....b','.__..BB','.__..BB'],cas1:['S.BB.^..P.S','..BB.......','..__...___.','V.__...___.','V......TT..'],h3:['SP.^.BB','.....BB','.__....','.__..TT']};
const NAME={tavern:'Gästezimmer der Taverne',h1:'Kammer der Gilde',bakery:'Kammer über der Backstube',trank:'Kammer der Trankmischerin',cas1:'Schlafgemach der Villa',h8:'Kammer des Alchemisten',h9:'Kammer über der Gärtnerei'};
const baum=q=>{const L=OBEN[q.b.id];if(!L||!G.raumNeu)return;const r=G.raumNeu(Object.assign({},q.b,{id:'oben_'+q.b.id,name:NAME[q.b.id]||'Obergeschoss',room:null}),L[0].length,L.length);r.oben=q;q.o=r;
 L.forEach((z,y)=>[...z].forEach((c,x)=>{const t=c==='^'?T.STAIR:c==='#'?T.IWALL:LG[c]&&T[LG[c]];if(c==='^')q.ox=r.x0+x;if(t!=null)G.map[(r.y0+y)*G.W+r.x0+x]=t;}));q.oy=r.y0;};
for(const k in BL)baum(BL[k]);
const stell=(r,x,y,fy)=>{const P=G.P;G.room=r;P.x=(x+.5)*TILE;P.y=(y+.5)*TILE;P.prevX=null;P.fx=0;P.fy=fy;P.dodgeT=0;P.z=0;G.camYaw=fy>0?PI:0;G.enterT=.7;warte=true;an=[P.x,P.y];};
G.obenTuer=()=>{const q=G.room&&G.room.oben;if(q&&!warte)raus(q);};
let cam=null,warte=false,an=[0,0]; // warte: erst nach dem Loslassen der Richtung geht es durch die nächste Tür
function raus(q){const P=G.P;G.room=null;G.balk=q;P.x=q.cx*TILE;P.y=(q.z-.8)*TILE;P.prevX=null;P.fx=0;P.fy=-1;P.dodgeT=0;P.z=0;G.enterT=.7;warte=true;cam=[G.camRot||0,G.camTilt];G.camRot=PI;G.camYaw=0;G.camPitch=0;G.sfx('door');G.toast('🌿 Balkon · '+(q.r.name||'Wohnhaus'),'#ffe9b0');}
function weg(spaet){G.balk=null;if(spaet){warte=true;return;}if(cam){G.camRot=cam[0];G.camTilt=cam[1];cam=null;}}
function rein(q){const P=G.P;weg();if(q.o){stell(q.o,q.o.door.tx,q.o.door.ty-1,-1);G.sfx('creak');return;}G.room=q.r;P.x=(q.sx+.5)*TILE;P.y=(q.sy+1.5)*TILE;P.prevX=null;P.fx=0;P.fy=1;P.dodgeT=0;G.camYaw=PI;G.enterT=.7;warte=true;G.sfx('creak');}
G.balkRauf=()=>{const r=G.room;if(!r||warte)return;if(r.oben){const q=r.oben;stell(q.r,q.sx,q.sy+1,1);G.sfx('creak');return;}const q=BL[r.id];if(!q)return;if(q.o){stell(q.o,q.ox,q.oy+1,1);G.sfx('creak');G.toast('🪜 '+q.o.name,'#ffe9b0');}else raus(q);};
// Wer mit gedrückter Richtung ankommt, steht schon wieder auf Stiege oder Schwelle: erst hinuntertreten, dann geht es zurück
const aufStufe=()=>{if(!G.room)return false;const t=at(Math.floor(G.P.x/TILE),Math.floor((G.P.y+6)/TILE));return t===T.STAIR||t===T.DOOR;};
const up=G.update;G.update=dt=>{up(dt);if(warte&&!aufStufe()&&(Math.hypot((G.input||0).x||0,(G.input||0).y||0)<.2||G.room&&Math.hypot(G.P.x-an[0],G.P.y-an[1])>TILE*1.3)&&!(G.P.z>0)){warte=false;if(!G.balk&&cam&&!G.room)weg();}const q=G.balk,P=G.P;if(!q||q.dach)return;
 const x=P.x/TILE-q.cx,y=P.y/TILE-q.z;if(G.room||P.dead||Math.abs(x)>3||Math.abs(y+.7)>3){weg();return;}
 const I=G.input||{x:0,y:0},aus=Math.abs(x)>=B2-.2&&x*I.x>.3||y<=-1&&I.y<-.3;
 if(P.z>6&&aus){const nx=q.cx+(Math.abs(x)>=B2-.2&&x*I.x>.3?Math.sign(x)*1.95:x),ny=q.z+(y<=-1&&I.y<-.3?-1.9:y);if(!fest.has(at(Math.floor(nx),Math.floor(ny)))){weg(1);P.x=nx*TILE;P.y=ny*TILE;P.prevX=null;return;}}
 P.x=(q.cx+Math.max(-B2+.2,Math.min(B2-.2,x)))*TILE;P.y=(q.z+Math.max(-1.02,Math.min(-.3,y)))*TILE;
 if(G.enterT<=0&&!warte&&y>-.5&&Math.abs(x)<.55&&I.y>.3)rein(q);};
})();
