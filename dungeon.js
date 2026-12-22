// ===== v73: Lange Dungeons – viele Räume, Gitter, Wellen, Zwischenboss, Abkürzung =====
// Ein Dungeon mit Eintrag in PLAN bekommt einen eigenen, festen Grundriss statt des Standards aus core.js (dungeonMulti).
// Koordinaten sind relativ zum Raum. Die Bosskammer muss die Mitte oben (w/2, 2.5) enthalten, dort setzt core.js den Endboss hin.
(()=>{
'use strict';
const G=window.G,{T,W,TILE,map,SOLIDS,VDS,BUILD,h2,rnd,pick}=G;
const KEEP=45*60*1000;// so lange (ms) bleiben gesäuberte Räume nach dem Verlassen leer
const PLAN={
 hut:{at:[G.WW+8,1015],w:58,h:50,
  // r: [x0,y0,x1,y1] · f: Boden · waves: Gegnergruppen nacheinander, '*' = Elite · rest: Rastfeuer · opt: freiwillig
  rooms:[
   {id:'ent',n:'Stube',r:[24,42,34,49],f:'WOOD',waves:[['zombie','spider']],props:['BARREL','CRATE','SHELF','TABLE'],pn:7},
   {id:'cel',n:'Vorratskeller',r:[9,40,20,49],f:'WOOD',waves:[['spider','spider','ghoul']],props:['BARREL','CRATE','SACK','BARREL','SHELF'],pn:16},
   {id:'tun',n:'Alter Stollen',r:[2,26,6,49],f:'STONEF',waves:[['skeleton','skeleton','skarcher']],props:['ROCK','BONES','MUSH'],pn:9},
   {id:'lag',n:'Frachtlager',r:[10,28,22,37],f:'STONEF',rest:[13,31],waves:[['zombie','skeleton','skarcher'],['skeleton','ghoul','zombie']],props:['CRATE','CRATE','SACK','BARREL','CART'],pn:18},
   {id:'kae',n:'Zwinger',r:[26,28,38,38],f:'STRAW',waves:[['wolf','wolf'],['wolf','*wolf']],props:['HAY','BONES','TROUGH','BONES'],pn:12},
   {id:'tre',n:'Vergessene Kammer',r:[42,30,50,38],f:'STONEF',opt:1,waves:[['*ghoul','spider','spider']],props:['PILLAR','SHELF','BONES'],pn:7},
   {id:'mid',n:'Alte Gruft',r:[36,14,54,26],f:'STONEF',mini:{base:'legion',name:'Der Käfigmeister',at:[46,18],hp:.55,dmg:.85,abil:['slam','sweep','leap','summon'],minion:'wolf'},waves:[['skeleton']],props:['CRYPT','BONES','PILLAR'],pn:12},
   {id:'hal',n:'Säulenhalle',r:[14,15,32,25],f:'STONEF',waves:[['skeleton','zombie','skarcher'],['skeleton','ghoul','*skeleton']],props:['BONES','PEW'],pn:7},
   {id:'gan',n:'Fallengang',r:[2,14,10,22],f:'STONEF',waves:[['skarcher','*zombie']],props:['BONES','ROCK'],pn:4},
   {id:'vor',n:'Stille Kammer',r:[2,2,12,10],f:'STONEF',rest:[7,5],waves:[],props:['PILLAR','SHELF','BONES'],pn:5},
   {id:'boss',n:'Kammer des Wächters',r:[17,0,41,10],f:'STONEF',boss:1,waves:[],props:['BONES'],pn:5},
   {id:'sch',n:'Schatzkammer',r:[45,2,54,9],f:'STONEF',waves:[],props:['GOLD','GOLD','BARREL'],pn:7}],
  // [von, nach, Durchgang x0,y0,x1,y1, Gitterfelder x0,y0,x1,y1, öffnet wenn dieser Raum leer ist]
  links:[['ent','cel',21,45,23,46,22,45,22,46,'ent'],['cel','tun',7,43,8,44,8,43,8,44,'cel'],['tun','lag',7,30,9,31,8,30,8,31,'tun'],
   ['lag','kae',23,32,25,33,24,32,24,33,'lag'],['kae','tre',39,34,41,35,40,34,40,35,'kae'],['kae','mid',36,27,37,27,36,27,37,27,'kae'],
   ['mid','hal',33,19,35,20,34,19,34,20,'mid'],['hal','gan',11,18,13,19,12,18,12,19,'hal'],['gan','tun',4,23,5,25,4,24,5,24,'gan'],
   ['gan','vor',5,11,6,13,5,12,6,12,'gan'],['vor','boss',13,5,16,6,15,5,15,6,'vor'],['boss','sch',42,5,44,6,43,5,43,6,'boss']],
  // Truhen: die ersten fünf entsprechen den alten Plätzen im Spielstand
  chests:[[10,40],[21,28],[53,14],[3,2],[20,49],[43,30],[49,30],[46,2],[53,2]],
  fixed:[['HEARTH',29,42],['BED',24,48],['BED',24,49],['PILLAR',18,18],['PILLAR',23,18],['PILLAR',28,18],['PILLAR',18,22],['PILLAR',23,22],['PILLAR',28,22],['PILLAR',21,3],['PILLAR',37,3],['PILLAR',21,8],['PILLAR',37,8],['ALTAR',29,0],['ALTAR',45,14],['CRYPT',39,17],['CRYPT',39,22],['CRYPT',51,22],['STALL',29,30],['STALL',30,30],['STALL',33,30],['STALL',34,30],['STALL',30,36],['STALL',31,36]],
  traps:[['tun','spike',3,40],['tun','rock',5,36],['tun','dart',4,33],['cel','bear',14,44],['lag','gas',16,33],['tre','spike',46,34],['hal','pendel',16,20],['hal','dart',25,20],['gan','pendel',8,18],['gan','spike',5,20],['gan','spike',6,16],['gan','gas',3,17],['boss','spike',24,5],['boss','spike',34,5]]}};
G.DPLAN=PLAN;
const at=(r,x,y)=>(r.y0+y)*W+r.x0+x;
function build(r,D){const {w,h}=D,b=r.b,wl=T.SWALL;
 // Alten Platz leeren, damit dort nichts Unerreichbares übrig bleibt
 for(let y=-1;y<=r.h;y++)for(let x=-1;x<=r.w;x++)map[at(r,x,y)]=T.VOID;
 r.x0=D.at[0]+1;r.y0=D.at[1]+1;r.w=w;r.h=h;r.floor=T.STONEF;r.chests=[];r.traps=[];r.long=D;r.multi=1;r.sp=[];
 for(let y=-1;y<=h;y++)for(let x=-1;x<=w;x++)map[at(r,x,y)]=wl;
 const dx=Math.floor(w/2);r.door={tx:r.x0+dx,ty:r.y0+h};map[at(r,dx,h)]=T.DOOR;
 const Z={},keep=new Set(),kp=(x,y,n)=>{for(let j=-n;j<=n;j++)for(let i=-n;i<=n;i++)keep.add((x+i)+','+(y+j));};
 D.rooms.forEach((q,k)=>{const [x0,y0,x1,y1]=q.r;Z[q.id]={x0,y0,x1,y1,k};for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++)map[at(r,x,y)]=T[q.f];});
 const zid=new Int8Array(w*h).fill(-1),vm=new Int32Array(w*h);
 for(const q of D.rooms){const z=Z[q.id];for(let y=z.y0;y<=z.y1;y++)for(let x=z.x0;x<=z.x1;x++){zid[y*w+x]=z.k;vm[y*w+x]=1<<z.k;}}
 r.gates=D.links.map(([a,c,x0,y0,x1,y1,gx0,gy0,gx1,gy1,need])=>{for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){map[at(r,x,y)]=T.STONEF;vm[y*w+x]=1<<Z[a].k|1<<Z[c].k;kp(x,y,1);}
  return{x:r.x0+gx0,y:r.y0+gy0,x1:r.x0+gx1,y1:r.y0+gy1,vert:gy0===gy1,need:Z[need].k,open:0,up:false};});
 kp(dx,h-1,1);kp(dx,h-2,1);kp(dx,2,2);
 const S=(x,y,t)=>{map[at(r,x,y)]=t;};
 for(const [t,x,y] of D.fixed){S(x,y,T[t]);keep.add(x+','+y);}
 for(const [x,y] of D.chests){S(x,y,T.CHEST);kp(x,y,1);r.chests.push({tx:r.x0+x,ty:r.y0+y,loot:'dungeon',opened:false,at:0});}
 for(const q of D.rooms){if(q.mini)kp(q.mini.at[0],q.mini.at[1],1);if(q.rest){kp(q.rest[0],q.rest[1],1);S(q.rest[0],q.rest[1],T.STONEF);}}
 for(const [id,k,x,y] of D.traps){const z=Z[id],tr={k,x:r.x0+x,y:r.y0+y,ph:h2(x,y,77)*6,z:{x0:r.x0+z.x0,y0:r.y0+z.y0,x1:r.x0+z.x1,y1:r.y0+z.y1}};
  if(k==='dart'){tr.dir=x-z.x0>z.x1-x?1:-1;tr.sx=r.x0+(tr.dir>0?z.x0:z.x1);tr.ex=r.x0+(tr.dir>0?z.x1:z.x0);}r.traps.push(tr);kp(x,y,1);}
 // Einrichtung: fest je Dungeon, aber nie so, dass ein Feld unerreichbar wird
 const solid=(x,y)=>!!SOLIDS[map[at(r,x,y)]];
 const whole=()=>{const seen=new Uint8Array(w*h),q=[(h-1)*w+dx];seen[q[0]]=1;while(q.length){const i=q.pop(),x=i%w,y=(i-x)/w;for(const [ox,oy] of [[1,0],[-1,0],[0,1],[0,-1]]){const nx=x+ox,ny=y+oy,j=ny*w+nx;if(nx<0||ny<0||nx>=w||ny>=h||seen[j]||solid(nx,ny))continue;seen[j]=1;q.push(j);}}
  for(let i=0;i<w*h;i++)if(!seen[i]&&!solid(i%w,Math.floor(i/w)))return false;
  return D.chests.every(([x,y])=>[[1,0],[-1,0],[0,1],[0,-1]].some(([ox,oy])=>{const nx=x+ox,ny=y+oy;return nx>=0&&ny>=0&&nx<w&&ny<h&&seen[ny*w+nx];}));};
 let sd=0;const rn=()=>h2(b.x*7+(sd++)*13,b.y*3+sd*5,2973);
 for(const q of D.rooms){const z=Z[q.id];for(let i=0;i<q.pn*1.7;i++){let x=z.x0+Math.floor(rn()*(z.x1-z.x0+1)),y=z.y0+Math.floor(rn()*(z.y1-z.y0+1));const t=T[q.props[Math.floor(rn()*q.props.length)]];
   if(SOLIDS[t]&&rn()<.7){if(rn()<.5)x=rn()<.5?z.x0:z.x1;else y=rn()<.5?z.y0:z.y1;}// das meiste steht an der Wand
   if(keep.has(x+','+y)||solid(x,y))continue;const old=map[at(r,x,y)];S(x,y,t);if(SOLIDS[t]&&!whole())S(x,y,old);}}
 r.okReach=whole();
 // Sichtbarkeit: Wände gehören zu allen Räumen, an die sie grenzen
 const vm2=vm.slice();for(let y=0;y<h;y++)for(let x=0;x<w;x++){if(vm[y*w+x])continue;let m=0;for(let j=-1;j<=1;j++)for(let i=-1;i<=1;i++){const nx=x+i,ny=y+j;if(nx>=0&&ny>=0&&nx<w&&ny<h)m|=vm[ny*w+nx];}vm2[y*w+x]=m;}
 r.flAt=(tx,ty)=>{const k=zid[(ty-r.y0)*w+tx-r.x0];return k>=0&&tx>=r.x0&&tx<r.x0+w?T[D.rooms[k].f]:T.STONEF;};
 r.vmask=vm2;r.zid=zid;r.zrect=D.rooms.map(q=>Z[q.id]);r.zones=D.rooms.map(q=>[...q.r,q.n]);
 r.rests=D.rooms.filter(q=>q.rest).map(q=>({x:r.x0+q.rest[0],y:r.y0+q.rest[1]}));
 delete r._f;delete r._fk;}
for(const id in PLAN){const b=BUILD.find(q=>q.id===id);if(b&&b.room&&b.room.dungeon)build(b.room,PLAN[id]);}

// ---- Ablauf
const zoneAt=(r,px,py)=>{const x=Math.floor(px/TILE)-r.x0,y=Math.floor(py/TILE)-r.y0;return x<0||y<0||x>=r.w||y>=r.h?-1:r.zid[y*r.w+x];};
const gateVDS=g=>{for(let y=g.y;y<=g.y1;y++)for(let x=g.x;x<=g.x1;x++)VDS[y*W+x]=g.up?0:1;};
G.gateBlock=(tx,ty)=>!!(G.room&&G.room.long&&VDS[ty*W+tx]);
// Beim Betreten (aus enterRoom in core.js): Fortschritt laden, Truhen und Gitter stellen
G.dlEnter=r=>{const P=G.P,all=P.dun||(P.dun={});let s=all[r.id];if(!s||s.done||Date.now()-s.at>KEEP||s.at>Date.now()+6e4){s=all[r.id]={m:0,at:Date.now(),done:0};for(const c of r.chests)c.opened=false;}
 r.st=r.long.rooms.map((q,k)=>({clr:!!(s.m&1<<k),on:false,wave:0,wt:0}));r.zNow=-1;r.stuckT=0;
 r.revM=1;r.st.forEach((q,k)=>{if(q.clr)r.revM|=1<<k;});
 for(const g of r.gates){g.up=r.st[g.need].clr;g.open=g.up?1:0;gateVDS(g);}
 // Ein laufender Nebenauftrag braucht immer eine Truhe, die sich öffnen lässt
 if(P.side)for(const k in P.side){const q=(G.SQ||{})[k],st=P.side[k];if(q&&q.fetch===r.id&&st&&st.st==='active'&&!st.got&&r.chests.every(c=>c.opened))r.chests[0].opened=false;}
 if(s.m)G.toast('Die Räume, die du schon freigekämpft hast, sind noch leer.','#c8e6c9');};
function spots(r,k,n){const P=G.P,z=r.zrect[k],L=[];for(let y=z.y0;y<=z.y1;y++)for(let x=z.x0;x<=z.x1;x++){const tx=r.x0+x,ty=r.y0+y;if(!G.walkTile(tx,ty)||r.traps.some(t=>t.x===tx&&t.y===ty))continue;L.push([(tx+.5)*TILE,(ty+.5)*TILE]);}
 const out=[];for(const gap of [[4.5,2],[3,1.4],[1.5,0]]){for(let t=0;t<60&&out.length<n&&L.length;t++){const p=pick(L);if(Math.hypot(p[0]-P.x,p[1]-P.y)<gap[0]*TILE||out.some(o=>Math.hypot(o[0]-p[0],o[1]-p[1])<gap[1]*TILE)||!G.canMove(p[0],p[1],11))continue;out.push(p);}}
 while(out.length<n)out.push([(r.x0+(z.x0+z.x1+1)/2)*TILE,(r.y0+(z.y0+z.y1+1)/2)*TILE]);return out;}
const puff=(x,y)=>{for(let i=0;i<10;i++)G.parts.push({x:x+rnd(-12,12),y:y+rnd(-8,8),z:4,vx:rnd(-50,50),vy:rnd(-50,30),life:.6,c:'#8a8074',smoke:1});};
function spawnWave(r,k,i){const kinds=r.long.rooms[k].waves[i],sp=spots(r,k,kinds.length);kinds.forEach((kk,j)=>{const el=kk[0]==='*',t=el?kk.slice(1):kk,m=G.mkMonster(t,r.lvl,sp[j][0],sp[j][1]);
  m.room=r.id;m.passive=false;m.flee=0;m.dz=k;m.xp=Math.max(1,Math.round(m.xp*.6));// mehr Gegner als früher, deshalb weniger Erfahrung je Gegner
  if(el){m.elite=1;m.maxhp=m.hp=Math.round(m.maxhp*1.7);m.dmg*=1.15;m.xp=Math.round(m.xp*1.8);m.scale*=1.18;m.r=Math.round(m.r*1.15);m.name='Elite-'+m.name;}
  if(i>0){m.aggro=true;m.provoked=true;puff(m.x,m.y);}G.mons.push(m);});}
function wake(r,k){const s=r.st[k],q=r.long.rooms[k];s.on=true;
 if(q.mini){const c=q.mini,m=G.mkMini(c.base,r.lvl+1,(r.x0+c.at[0]+.5)*TILE,(r.y0+c.at[1]+.5)*TILE);m.name=c.name;m.maxhp=m.hp=Math.round(m.maxhp*c.hp);m.dmg*=c.dmg;Object.assign(m.B,{abil:c.abil,minion:c.minion});m.room=r.id;m.dz=k;m.dmini=1;G.mons.push(m);G.toast(`${c.name} versperrt dir den Weg!`,'#ff8a65',true);G.sfx('aggro',{type:'boss'});}
 if(q.waves.length)spawnWave(r,k,0);
 if(q.boss)G.toast('Die Kammer des Wächters!','#ff8a80',true);else if(!q.mini)G.toast(q.n+(q.opt?' – ein Umweg, der sich lohnen kann':''),'#ffd54f');}
const left=(r,k)=>{let n=0;for(const m of G.mons)if(!m.dead&&m.dz===k&&m.room===r.id)n++;return n;};
function clear(r,k){const P=G.P,s=r.st[k],q=r.long.rooms[k];s.clr=true;const sv=(P.dun||(P.dun={}))[r.id]||(P.dun[r.id]={m:0,at:0,done:0});sv.m|=1<<k;sv.at=Date.now();
 if(q.boss)sv.done=1;// nach dem Endboss ist der Dungeon beim nächsten Besuch wieder voll
 let n=0;for(const g of r.gates)if(g.need===k&&!g.up){g.up=true;gateVDS(g);n++;}if(n){r._fk=null;G.sfx('chains');G.addShake(.15);}
 if(q.id==='gan')G.toast('Zwei Gitter heben sich – eines öffnet eine Abkürzung zurück zum Stollen.','#c8e6c9',true);
 else if(q.boss)G.toast('Der Wächter ist gefallen. Die Schatzkammer steht offen!','#ffd54a',true);
 else if(q.mini)G.toast('Der Weg in die Tiefe ist frei.','#ffd54a',true);
 else if(n&&(q.waves.length))G.toast('Geschafft! Das Gitter hebt sich.','#c8e6c9');}
const fighting=()=>G.mons.some(m=>!m.dead&&m.aggro);
G.dlTick=dt=>{const r=G.room,P=G.P;if(!r||!r.long||!r.st||P.dead)return;
 for(const g of r.gates){if(g.up&&g.open<1)g.open=Math.min(1,g.open+dt*1.1);gateVDS(g);}// jedes Bild neu setzen: der Dorfumbau leert VDS
 const k=zoneAt(r,P.x,P.y);if(k>=0){r.zNow=k;if(!r.st[k].on&&!r.st[k].clr)wake(r,k);}
 r.st.forEach((s,i)=>{if(!s.on||s.clr)return;const q=r.long.rooms[i];
  if(q.boss){if(!G.mons.some(m=>m.B&&m.B.dboss&&!m.dead&&m.room===r.id))clear(r,i);return;}
  const n=left(r,i);if(s.wave+1<q.waves.length){if(n<=1){s.wt+=dt;if(s.wt>1.1){s.wt=0;s.wave++;G.toast('Verstärkung!','#ff8a65',true);G.sfx('horn');spawnWave(r,i,s.wave);}}}
  else if(!n)clear(r,i);});
 // Festhängende Gegner zurückholen, sonst bliebe ein Gitter für immer zu
 r.stuckT+=dt;if(r.stuckT>1){r.stuckT=0;for(const m of G.mons){if(m.dead||m.dz==null||m.room!==r.id)continue;const s=r.st[m.dz];if(r.zNow===m.dz&&G.dunPD(m)>=1e9||!G.canMove(m.x,m.y,m.cr))m._stk=(m._stk||0)+1;else m._stk=0;if(m._stk>=5&&s&&!s.clr){const p=spots(r,m.dz,1)[0];m.x=p[0];m.y=p[1];m.home={x:p[0],y:p[1]};m.st=null;m.jump=0;m._stk=0;puff(m.x,m.y);}}}
 // Hinweis am geschlossenen Gitter
 G._gtT=(G._gtT||0)-dt;if(G._gtT<=0)for(const g of r.gates)if(!g.up&&Math.abs(P.x/TILE-(g.x+g.x1+1)/2)<1.6&&Math.abs(P.y/TILE-(g.y+g.y1+1)/2)<1.6){G._gtT=6;const n=left(r,g.need);G.toast(g.need===r.zNow&&n?`Das Gitter bleibt zu, bis der Raum leer ist. Noch ${n} Gegner.`:'Dieses Gitter öffnet sich erst von der anderen Seite.','#ffcc80');break;}
 // Rastfeuer
 for(const f of r.rests){if(Math.hypot(P.x/TILE-f.x-.5,P.y/TILE-f.y-.5)<2.6&&!fighting()){const S=G.S;if(P.hp<S.maxhp)P.hp=Math.min(S.maxhp,P.hp+S.maxhp*.12*dt);P.mp=Math.min(S.maxMp,P.mp+S.maxMp*.12*dt);if(!r._restT){r._restT=1;G.toast('Am Rastfeuer erholst du dich, solange dich niemand angreift.','#ffcc80',true);}}
  if(Math.random()<dt*9)G.parts.push({x:(f.x+.5)*TILE+rnd(-5,5),y:(f.y+.5)*TILE,z:14,vx:rnd(-8,8),vy:-30,life:.6,c:'#ff9a3a'});}};
// Anzeige oben: Raumname und verbleibende Gegner
G.dlHud=r=>{if(!r||!r.long||!r.st||r.zNow<0)return'';const q=r.long.rooms[r.zNow],s=r.st[r.zNow],n=s.on&&!s.clr&&!q.boss?left(r,r.zNow):0;return`${q.n}${n?` · noch ${n}${s.wave+1<q.waves.length?'+':''} Gegner`:''} · ${r.name}, Stufe ~${r.lvl}`;};
})();
