// Aschenkrone · klopfen.js: Ist ein Laden zu, kann man an der Haustür der Händler klopfen.
// Wer daheim ist, kommt an die Tür und verkauft mit Aufschlag. core.js bestimmt weiter Ziele, Preise und Öffnungszeiten, hier kommt nur die Tür dazu.
(function(){'use strict';
const A=G.ablauf;if(!A)return;const T=32,AUF=1.2,sfx=(n,o)=>G.sfx&&G.sfx(n,o),wahl=L=>L[Math.floor(Math.random()*L.length)];
// Welche Händler in welchem Haus wohnen, einmal gesucht
let WER=null;const wer=b=>{if(!WER){WER=new Map();for(const n of A.npcs()){if(!G.SHOPS[n.id]||n.child||n.post)continue;const h=A.houseOf(n);if(h&&h.room){if(!WER.has(h))WER.set(h,[]);WER.get(h).push(n);}}}return WER.get(b);};
const daheim=(n,b)=>n.loc===b.room&&!n.dead&&!(n.ko>0)&&G.npcVisible(n),teuer=n=>!!(n&&n.tuer&&!G.shopOpen(n.id));
const fuer=n=>(G.WORLD&&G.wtx?G.wtx(n.short||n.name):n.short||n.name);
// Hat ein Laden im Haus offen (Taverne, Trankladen), geht man einfach hinein
const kannKlopfen=b=>{const L=wer(b);return !!L&&!L.some(n=>n.job22&&n.job22.b===b&&G.shopOpen(n.id))&&L.some(n=>!G.shopOpen(n.id))&&!(b._still>G.time);};
let K=null; // {b,n,t,wach} wartet hinter der Tür, dann {offen:1} steht in der Tür
function sprich(x,y,t,c){G.floats.push({x,y,t,c:c||'#ffe9b0',life:1.5});}
G.klopfen=b=>{const P=G.P;if(K)return;if(P.riding){G.toast('🐴 Steig erst ab.','#ffcc80');return;}sfx('klopfen');const L=wer(b).filter(n=>!G.shopOpen(n.id)),X=(b.door.tx+.5)*T,Y=(b.y+b.h)*T;P.fx=0;P.fy=-1;
 const da=L.filter(n=>daheim(n,b));da.sort((p,q)=>(p.lie?1:0)-(q.lie?1:0));const n=da[0];
 if(!n){b._still=G.time+8;const m=L[0],tv=A.tavOf(m);G.toast(tv&&m.loc===tv.room?`🚪 Niemand macht auf. ${fuer(m)} sitzt wohl noch in der Taverne.`:`🚪 Niemand macht auf. ${fuer(m)} ist noch unterwegs.`,'#ffcc80');return;}
 K={b,n,t:n.lie?2:1,schlief:!!n.lie};sprich(X,Y-52,n.lie?wahl(['Hm? … Wer ist da?','*gähn* … Moment!','Um diese Zeit?!']):wahl(['Ich komme!','Moment!','Wer klopft denn da?']));};
function raus(){const {n,b}=K,P=G.P,X=(b.door.tx+.5)*T,Y=(b.y+b.h)*T;
 if(G.room||P.dead||Math.hypot(P.x-X,P.y-Y)>T*3.5){if(!G.room)sprich(X,Y-52,'Hm? Niemand da …');K=null;return;}
 if(!daheim(n,b)){K=null;return;}
 n.lie=0;n.sit=0;n.spot=null;n.ract=null;n.act=null;n.job=null;n.posed=0;n.path=[];n.moving=false;n.loc=null;n.x=X;n.y=Y+T*.3;n.fx=0;n.fy=1;n.tuer=1;n._zt=G.time;K.offen=1;K.t=4;K.weg=0;sfx('door');}
function rein(){const {n,b}=K;K=null;n.tuer=0;if(n.loc)return;const r=b.room;n.loc=r;n.x=(r.door.tx+.5)*T;n.y=(r.door.ty-.5)*T;n.path=[];n.moving=false;sfx('door');}
const upd0=G.update;G.update=function(dt){upd0(dt);if(!K)return;const P=G.P;if(K.n.dead||K.n.ko>0){K.n.tuer=0;K=null;return;}
 if(!K.offen){K.t-=dt;if(K.t<=0)raus();return;}
 // Platz machen: Der Held tritt weich einen Schritt zurück, dann beginnt das Gespräch
 const n=K.n,d=Math.hypot(P.x-n.x,P.y-n.y);
 if(!K.sprach){K.weg+=dt;if(d<T*1.15&&K.weg<.6){const s=95*dt;if(G.canMove(P.x,P.y+s,10))P.y+=s;P.fx=0;P.fy=-1;return;}K.sprach=1;n._klopfT=null;if(G.ui&&G.ui.openDialog)G.ui.openDialog(n);return;}
 K.t-=dt;if(G.room||d>T*3||K.t<=0)rein();};
// Wer in der Tür steht, bleibt dort stehen und sieht den Helden an
const rou0=G.routine;G.routine=(n,dt,dn)=>{if(n.tuer){if(!K||K.n!==n){n.tuer=0;return rou0(n,dt,dn);}n.moving=false;n.path=[];const P=G.P,l=Math.hypot(P.x-n.x,P.y-n.y)||1;n.fx=(P.x-n.x)/l;n.fy=(P.y-n.y)/l;return true;}return rou0(n,dt,dn);};
// Tür: klopfen statt hineingehen, solange zu ist. Hineinlaufen geht weiterhin
const lab0=G.targetLabel;G.targetLabel=t=>t.k==='door'&&kannKlopfen(t.b)?['✊','Klopfen']:lab0(t);
const act0=G.extraAct;G.extraAct=t=>{if(t.k==='door'&&kannKlopfen(t.b)){G.klopfen(t.b);return true;}return act0?act0(t):false;};
// Gespräch an der Tür
const dlg0=G.npcDialog;G.npcDialog=function(n){const d=dlg0(n);if(!teuer(n))return d;const S=G.SHOPS[n.id],U=G.ui,B=(l,f)=>({l,f,c:1}),b=K&&K.b;
 d.b=(d.b||[]).filter(x=>!/^🔒/.test(x.l));
 if(!n._klopfT){const h=G.hourOf(G.dayInfo().t),nacht=h>=22||h<5;n._klopfT=(K&&K.schlief?wahl(nacht?['*gähnt* Weißt du, wie spät es ist? Na gut, du stehst ja schon da. Aber das kostet etwas mehr.','Ich habe tief geschlafen … Was brauchst du so dringend? Um diese Zeit nehme ich einen Aufschlag.','Bei allen Göttern, ich dachte, es brennt! Sag schnell, was du brauchst. Billig wird es nicht.']:['*reibt sich die Augen* So früh schon? Gut, aber vor der Öffnung kostet es etwas mehr.','Ich bin noch gar nicht richtig wach. Was brauchst du? Es kostet einen kleinen Aufschlag.']):wahl(['Eigentlich habe ich Feierabend. Für dich hole ich noch etwas heraus, es kostet nur ein wenig mehr.','Der Laden ist zu, aber wenn es dringend ist … mit einem kleinen Aufschlag geht das.','Oh, Besuch! Verkaufen kann ich dir etwas, nach Ladenschluss aber nicht zum gewohnten Preis.']));}
 if(!d.main&&!d.b.some(x=>x.q))d.t=n._klopfT;
 if(G.RENT[n.id])d.b.unshift(B('🛏 Zimmer mieten (mit Aufschlag)',()=>U.openOffers(n.id)));
 if(S.smith)d.b.unshift(B('⚔ Ausrüstung kaufen (mit Aufschlag)',()=>U.openShop(n.id,'gear')));
 d.b.unshift(B('🛒 Handeln (Kaufen mit Aufschlag)',()=>U.openShop(n.id,'buy')));
 const m=b&&(wer(b)||[]).find(q=>q!==n&&!G.shopOpen(q.id)&&daheim(q,b));if(m)d.b.push(B(`🚪 Laden: Ist ${fuer(m)} auch da?`,()=>{const schlief=!!m.lie;rein();K={b,n:m,t:schlief?1.6:.9,schlief};}));
 return d;};
// Preise: ein Fünftel mehr beim Kaufen, Verkaufen bleibt gleich
const inTuer=()=>G.curShop&&K&&K.offen&&K.n.id===G.curShop&&teuer(K.n),rund=v=>Math.max(1,Math.round(v*AUF));
const bp0=G.buyPrice,pw0=G.priceWhy;G.buyPrice=(id,n)=>inTuer()?Math.max(rund(bp0(id,n)),bp0(id,n)+1):bp0(id,n);
G.priceWhy=id=>[pw0(id),inTuer()?'nach Ladenschluss':''].filter(Boolean).join(' · ');
G.gearPrice=it=>inTuer()&&G.SHOPS[G.curShop].smith?Math.round(it.shopPrice*AUF/5)*5:it.shopPrice;
const of0=G.offers;G.offers=id=>{const L=of0(id);if(G.RENT[id]&&K&&K.offen&&K.n.id===id&&teuer(K.n))for(const o of L)o.price=rund(o.price);return L;};
G.klopfProbe={wer,kannKlopfen,stand:()=>K};
})();
