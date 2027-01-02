// Aschenkrone – Fundstücke: Stöcke, Steine und Faserbüschel liegen draußen herum, daraus wird das erste Werkzeug (Rezepte: CRAFT in core.js)
// G.fundAt(x, y): 0 nichts, 1 Stock, 2 Stein, 3 Fasern. Wo etwas liegt, folgt aus dem Spielstand (G._ws), gespeichert wird nur, was aufgehoben ist (P.fund: Feld → Tag, ab dem dort wieder etwas liegt).
// G.fundLegen([[x, y, art], …]) legt für den laufenden Spielstand zusätzlich etwas hin. Gezeichnet wird in r3d.js (fundGeo) und r2d.js (drawFund).
(()=>{'use strict';
const T=G.TILE,t=G.T,W=G.W,h2=G.h2,fk=G.fk,NEU=720*3;
const FREI=new Set([t.GRASS,t.GRASS2,t.DGRASS,t.SAND,t.SNOW,t.DIRT,t.ASH,t.SWAMP,t.FLOWER,t.BURNT]),KARG=new Set(['desert','dune','winter','ash','waste','peaks']);
const ART=[null,['stock','🥢','Stock aufheben',1,2],['stein','🪨','Stein aufheben',1,2],['faser','🌾','Fasern sammeln',2,4]];
// Großes, das in der Landschaft steht, und die Fundstellen der Anfänge bleiben frei
let belegt=null,bn=-1;const besetzt=(x,y)=>{const K=G.KRAM||[];if(bn!==K.length){bn=K.length;belegt=new Set();for(const e of K){const r=e.w?Math.ceil(e.w/2):1,q=e.h?Math.ceil(e.h/2):1;for(let j=-q;j<=q;j++)for(let i=-r;i<=r;i++)belegt.add(fk(Math.floor(e.x)+i,Math.floor(e.y)+j));for(const [a,b] of e.felder||[])belegt.add(fk(a,b));}
  for(const [L,ox,oy] of [[G.ANFORT,G.VCX,G.VCY],[G.ROFORT,0,0],[G.MORORT,0,0]])for(const k in L||{}){const [a,b]=L[k];for(let j=-3;j<=3;j++)for(let i=-3;i<=3;i++)belegt.add(fk(Math.floor(ox+a)+i,Math.floor(oy+b)+j));}}return belegt.has(fk(x,y));};
let extra=null,ep=null;const extras=()=>{const P=G.P;if(ep!==P||!extra){ep=P;extra=new Map((P&&P.fundX||[]).map(([x,y,a])=>[fk(x,y),a]));}return extra;};
const weg=k=>{const F=G.P&&G.P.fund;return !!(F&&F[k]>G.P.dayT);};
G.fundAt=(x,y)=>{if(!G.P||x<2||y<2||x>=G.WW-2||y>=G.H-2)return 0;
 const E=extras();if(E.size&&E.has(fk(x,y)))return weg(fk(x,y))?0:E.get(fk(x,y));
 const r=h2(x,y,611+(G._ws||0)%9973);if(r>=.075||!FREI.has(G.map[y*W+x]))return 0;
 // Äste liegen unter Bäumen, Steine an Felsen und am Ufer, Faserbüschel eher dort, wo kein hohes Gras wächst
 let baum=0,fels=0,nass=0;for(let j=-1;j<=1;j++)for(let i=-1;i<=1;i++){const q=G.urTile(x+i,y+j);if(q===t.TREE||q===t.DEAD||q===t.STUMP)baum=1;else if(q===t.ROCK)fels=1;else if(q===t.WATER)nass=1;}
 const b=G.biome(x,y),s=baum?.034:.004,st=s+(fels?.030:nass?.016:.005),f=st+(KARG.has(b)?.011:.006);if(r>=f)return 0;
 if(b==='village'||G.townIdAt(x,y)||G.decoAt(x,y)||G.VDS[y*W+x]||G.farmAt(x,y)||weg(fk(x,y))||besetzt(x,y))return 0;
 if((b==='desert'||b==='dune')&&h2(x,y,501)<.131)return 0;// dort stehen schon Wüstenpflanzen
 return r<s?1:r<st?2:3;};
G.fundLegen=L=>{const P=G.P;P.fundX=(P.fundX||[]).concat(L.map(([x,y,a])=>[Math.floor(x),Math.floor(y),a]));extra=null;for(const [x,y] of L)G.dirtyTile(Math.floor(x),Math.floor(y));};
const TIP={1:'🥢 Stöcke liegen unter Bäumen. Mit Steinen und Faserseil wird daraus dein erstes Werkzeug.',2:'🪨 Ein handlicher Stein. Steine liegen oft an Felsen und am Ufer.',3:'🌾 Zähe Fasern. Hohes Gras gibt auch welche, wenn du daraufschlägst. Im Inventar unter 🔨 Handwerk wird daraus Faserseil und Kleidung.'};
const tipp=a=>{const P=G.P,g=P.fundTip|0;if(!(g&1<<a)){P.fundTip=g|1<<a;G.toast(TIP[a],'#ffe9b0',true);}};
function nimm(x,y){const a=G.fundAt(x,y);if(!a)return;const P=G.P,[id,,,lo,hi]=ART[a];(P.fund||(P.fund={}))[fk(x,y)]=P.dayT+NEU;G.dirtyTile(x,y);G.give(G.mkStack(id,lo+Math.floor(Math.random()*(hi-lo+1))));G.sfx(a===3?'swish':'step');tipp(a);geht();}
// Sobald eines der ersten Stücke zum ersten Mal machbar ist, sagt das Spiel es einmal
function geht(){const P=G.P,F=P.fundKann||(P.fundKann=[]);const L=G.CRAFT.filter(r=>/^(st|fa)_/.test(r.id)&&!F.includes(r.id)&&!G.craftWhy(r));if(!L.length)return;for(const r of L)F.push(r.id);const n=L.slice(0,2).map(r=>G.craftItem(r).name);G.toast(`🔨 Das kannst du jetzt herstellen: ${n.join(', ')}${L.length>2?' und mehr':''} (${matchMedia('(pointer:coarse)').matches?'Rucksack → Handwerk':'Handwerk, Taste '+String((G.settings.keys||{}).craft||'b').toUpperCase()})`,'#c8f0a0',true);}
// Hohes Gras: core.js meldet jedes geschlagene Büschel hier
G.grasFaser=(x,y)=>{if(Math.random()<.6){G.dropGround(G.mkStack('faser',1+(Math.random()<.35?1:0)),x,y);tipp(3);}};
{const _t=G.extraTarget;G.extraTarget=(best,bd)=>{const r=_t(best,bd);if(G.room||r&&r.k!=='soil')return r;const P=G.P,px=Math.floor(P.x/T),py=Math.floor(P.y/T);let d0=46,z=null;
  for(let y=py-1;y<=py+1;y++)for(let x=px-1;x<=px+1;x++){const d=Math.hypot((x+.5)*T-P.x,(y+.5)*T-P.y);if(d<d0&&G.fundAt(x,y)){d0=d;z={k:'fund',x,y,a:G.fundAt(x,y)};}}return z||r;};
 const _p=G.extraPos;G.extraPos=q=>q.k==='fund'?{x:(q.x+.5)*T,y:(q.y+.5)*T}:_p(q);
 const _l=G.extraLabel;G.extraLabel=q=>q.k==='fund'?[ART[q.a][1],ART[q.a][2]]:_l(q);
 const _a=G.extraAct;G.extraAct=q=>{if(q.k==='fund'){nimm(q.x,q.y);return true;}return _a(q);};}
{const _d=G.decoTick;G.decoTick=()=>{_d();const F=G.P.fund;if(F)for(const k in F)if(F[k]<=G.P.dayT){delete F[k];G.dirtyTile(Math.floor(k/2048),k%2048);}};}
})();
