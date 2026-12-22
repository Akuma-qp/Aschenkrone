// Nur für die Testversion: Direktstart in die Jägerhütte und ein kleines Testmenü.
// Gehört nicht ins veröffentlichte Spiel. testversion/bauen.sh setzt diese Datei beim Bauen ein.
(function(){
'use strict';
const G=window.G,TILE=G.TILE,ui=window.__ui,HUTSLOT=4; // Platz 4 zeigt das Spiel nicht an, die Plätze 1 bis 3 bleiben für eigene Spielstände frei
const el=(tag,css,html)=>{const e=document.createElement(tag);e.style.cssText=css||'';if(html!=null)e.innerHTML=html;return e;};
const hut=()=>G.ROOMS.find(r=>r.id==='hut');
const say=(t,c)=>G.toast(t,c||'#ffd54a');
const heal=()=>{const S=G.S=G.calc(),P=G.P;P.hp=S.maxhp;P.mp=S.maxMp;P.sta=S.maxSta||100;};
const give=(id,n)=>G.dev.give(G.dev.mkStack(id,n));
function levelTo(n){const P=G.P;let g=0;while(P.level<n&&g++<200)G.gainXP(G.xpNeed(P.level)-(P.xp||0)+1);}
function outside(){if(G.room)G.exitRoom();}
function place(tx,ty){const P=G.P;outside();for(let r=0;r<14;r++)for(let dy=-r;dy<=r;dy++)for(let dx=-r;dx<=r;dx++)if(G.walkTile(tx+dx,ty+dy)){P.x=(tx+dx+.5)*TILE;P.y=(ty+dy+.5)*TILE;P.prevX=null;G.invDirty=true;return;}}

function startHut(){
 if(G.WORLD!=='aldmark'){try{sessionStorage.setItem('ak_test_hut','1');}catch(e){}G.switchWorld('aldmark',{});return;}
 G.setSlot(HUTSLOT);G.wipe();G._pickRealm='aldmark';G.newGame('normal');
 const P=G.P;P.tut=99;levelTo(6);
 P.inv[0]=G.lootItem('sword',6,1,{});P.sel=0;
 for(const s of ['helm','chest','legs','boots'])P.eq[s]=G.genItem(s,6,1,{set:'waechter'});
 G.dev.give(G.lootItem('bow',6,1,{}));give('arrow',80);give('potion',10);
 const b=hut().b;place(b.door.tx,b.door.ty+2);G.enterRoom(hut());heal();G.save();ui.enterGame(true);
 say('🧪 Jägerhütte: Stufe 6, Ausrüstung, Bogen und 10 Heiltränke sind dabei.');
}

// ---------- Hauptmenü ----------
const mb=document.getElementById('menuBtns'),go=el('button','','🏚 Jägerhütte sofort spielen');go.className='mbtn';go.id='tHut';go.onclick=startHut;mb.insertBefore(go,mb.firstChild);
document.getElementById('menuFoot').textContent='Testversion · eigene Spielstände, getrennt vom echten Spiel';

// ---------- Testmenü im Spiel ----------
const btn=el('button','position:fixed;left:calc(8px + env(safe-area-inset-left));top:46%;z-index:6;display:none;min-width:44px;min-height:44px;padding:4px 7px;border-radius:9px;border:1px solid #c9a86a;background:rgba(20,12,4,.72);color:#ffe9b0;font:bold 11px/1.35 sans-serif;text-align:center');
btn.id='tBtn';document.body.appendChild(btn);
const ov=el('div','z-index:12'),pn=el('div');ov.className='overlay';ov.id='tMenu';pn.className='panel parch';ov.appendChild(pn);document.body.appendChild(ov);
let open=false;const paused=G.paused;G.paused=()=>open||paused();
const setOpen=v=>{open=v;ov.classList.toggle('show',v);if(v)draw();};
const BOSS=[['fenris','Fenris'],['schnitter','Vael'],['sandking','Khepri'],['dragon','Drache Ignarok']];
function boss(k){const P=G.P,b=hut().b;place(b.door.tx,b.door.ty+9);heal();G.mons=G.mons.filter(m=>!m.boss);const m=G.mkBoss(k,P.level,P.x+TILE*7,P.y);G.mons.push(m);say('⚔ '+m.name+' auf deiner Stufe');}
const ITEMS=[
 ['Jägerhütte',[['🏚 Zum Anfang der Jägerhütte',()=>{const b=hut().b;place(b.door.tx,b.door.ty+2);G.enterRoom(hut());heal();}]]],
 ['Bosse mit neuen Angriffen',BOSS.map(([k,n])=>['⚔ '+n,()=>boss(k)])],
 ['Dorf, Hausausbau und Handwerk',[
  ['🏘 Zum Dorf',()=>place(G.VCX,G.VCY+5)],
  ['🏠 Vor mein Haus',()=>{const d=G.HOME.b.door;place(d.tx,d.ty+1);}],
  ['🪙 80.000 Gold',()=>{G.P.gold+=80000;G.invDirty=true;say('🪙 80.000 Gold erhalten');}],
  ['⏩ 3 Tage vorspulen',()=>{G.P.dayT+=3*720;say('⏩ 3 Tage sind vergangen');}],
  ['🪵 Material fürs Handwerk',()=>{[['holz',60],['stock',40],['harz',10],['beere',9],['herb',6],['m_wolf',4],['m_rabbit',3]].forEach(([i,n])=>give(i,n));G.invDirty=true;say('🪵 Material liegt im Inventar');}]]],
 ['Hilfen',[['❤ Heilen',heal],['⬆ Eine Stufe höher',()=>levelTo(G.P.level+1)],['🛡 Unverwundbar: ',()=>{G.god=!G.god;},()=>G.god?'AN':'AUS']]]];
function draw(){pn.innerHTML='';const h=el('div','','<span>🧪 Testmenü</span>');h.className='ph';const x=el('button','','✕');x.className='x';x.id='tClose';x.onclick=()=>setOpen(false);h.appendChild(x);pn.appendChild(h);
 for(const [t,list] of ITEMS){pn.appendChild(el('div','font-weight:bold;margin:8px 0 4px',t));const w=el('div','display:flex;flex-wrap:wrap;gap:6px');for(const [l,f,st] of list){const b=el('button','min-height:42px',l+(st?st():''));b.className='btn';b.onclick=()=>{if(G.P.dead){setOpen(false);return;}f();if(st)draw();else setOpen(false);};w.appendChild(b);}pn.appendChild(w);}}
btn.onclick=()=>setOpen(true);
for(const e of [btn,ov])for(const n of ['pointerdown','touchstart'])e.addEventListener(n,ev=>ev.stopPropagation());

// Bildrate: Mittel der letzten Sekunde. Das Spiel selbst begrenzt auf 60.
let n=0,t0=performance.now();(function tick(t){n++;if(t-t0>=1000){btn.innerHTML='🧪 Test<br>'+Math.min(60,Math.round(n*1000/(t-t0)))+' Bilder/s';n=0;t0=t;btn.style.display=ui.state==='game'?'block':'none';}requestAnimationFrame(tick);})(t0);

let pend=null;try{pend=sessionStorage.getItem('ak_test_hut');sessionStorage.removeItem('ak_test_hut');}catch(e){}
if(pend)setTimeout(startHut,900);
})();
