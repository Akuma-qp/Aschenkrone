// Aschenkrone – Zuhause in Eichenhain und in Schwarzwall (Morhaven): erst ein Zelt vor der Mauer, dann die Bude vom Fürsten, dann Häuser zum Kaufen
// P.home.typ: 'zelt', 'bude', 'klein', 'mittel', 'gross'. Ohne typ (alte Spielstände) bleibt das bisherige Haus mit allen Ausbauten.
// P.home.zelt: 0 nichts, 1 Zelt als Gegenstand im Rucksack (hauszelt), 2 aufgebaut. P.home.zo: Feld, auf dem es steht (fehlt in älteren Ständen: Platz am Südtor). Grundrisse, Preise und Ausbauten stehen in core.js (HTYP).
(()=>{'use strict';
const MO=!!(G.MOR&&G.SEEH);if(!MO&&(G.WORLD!=='aldmark'||!G.STADT))return;
const T=G.TILE,X=G.VCX,Y=G.VCY,W=G.W,heim=()=>G.P&&G.P.home||{},zelt=()=>G.hausTyp()==='zelt',st=()=>zelt()?heim().zelt||0:-1,pt={x:0,y:0};
const dz=(x,y)=>Math.hypot(x-G.P.x,y-G.P.y),geld=n=>n.toLocaleString('de-DE'),B=(l,f,c)=>({l,f,c,q:1}),unterwegs=()=>MO?!!(G.P.mor&&G.P.mor.anf&&!G.P.mor.anf.rein):!!(G.P.anf&&G.P.anf.s<2||G.P.rof&&G.P.rof.s<4);
G.zeltPlatz=()=>heim().zelt===2?{x:pt.x,y:pt.y+T*1.6}:null;
// ---- Zelt in der Welt ----
const ID='hauszelt';G.STACK[ID]={name:MO?'Ruprechts Zelt':'Ottos Zelt',type:'tool',tool:'zelt',ic:'⛺',sell:0,desc:'Dein Zuhause für den Anfang. In die Hand nehmen und draußen aufstellen, wo du willst, nur nicht in Städten und Dörfern. Ab 21 Uhr kannst du darin schlafen. Nah an der Stadtmauer halten die Wachen Kreaturen fern.'};
const Z={k:'zelt',x:0,y:0,r:0,felder:[],weg:true};G.KRAM.push(Z);
const zeig=()=>{const h=heim(),steht=h.zelt===2,[tx,ty]=h.zo||[X-7,Y+104],mal=()=>{G.dirtyTile(Math.floor(Z.x),Math.floor(Z.y));for(const [a,b] of Z.felder)G.VDS[b*W+a]=Z.weg?0:1;};
 pt.x=(tx+.5)*T;pt.y=(ty+1)*T;if(Z.weg===steht||Z.x!==tx+.5||Z.y!==ty+1){Z.weg=true;mal();Z.x=tx+.5;Z.y=ty+1;Z.felder=[[tx-1,ty],[tx,ty],[tx+1,ty]];Z.weg=!steht;if(G.kramNeu)G.kramNeu();}if(steht)mal();};
const mr=G.markRunes;G.markRunes=()=>{mr();if(G.P)zeig();};
// Wo es stehen darf: freier Boden draußen, der Platz vor dem Eingang bleibt frei
const drin=(x,y)=>MO&&y<Y+44&&Math.hypot(x-X,y-Y)<134||G.cV(x,y)<G.RV+2||G.townIdAt(x,y)||G.townAt(x,y),q0=G.T,NIE=new Set([q0.PATH,q0.COBBLE,q0.BRIDGE,q0.DOOR,q0.FIELD,q0.CROP,q0.WATER,q0.WAYSTONE,q0.TREE,q0.DEAD]);
const passt=(x,y)=>x>4&&y>4&&x<G.WW-5&&y<G.H-5&&[[-1,0],[0,0],[1,0],[-1,1],[0,1],[1,1],[0,2]].every(([a,b])=>{a+=x;b+=y;return G.walkTile(a,b)&&!G.farmAt(a,b)&&G.decoAt(a,b)!==2&&!NIE.has(G.tileAt(a,b))&&!drin(a,b);})
 &&!G.WAYS.some(w=>Math.hypot(w.tx-x,w.ty-y)<4)&&!G.GATEP.some(g=>Math.hypot(g.x-x,g.y-y)<6)&&!G.BUILD.some(b=>b.door&&Math.abs(x-b.door.tx)<=3&&Math.abs(y-b.y-b.h)<=4);
// ---- Neues Spiel ----
const ng=G.newGame;G.newGame=function(d){ng(d);const P=G.P;if(P.realm!==(MO?'morhaven':'aldmark'))return;P.home={v:2,typ:'zelt',zelt:0,lvl:0,items:[]};if(G.room===G.HR){G.room=null;const o=MO&&G.npcById('otto');P.x=o?o.x:(X+.5)*T;P.y=o?o.y+T:(Y+3.5)*T;}G.applyHome();G.rebuildVillage();};
const ld=G.load;G.load=function(){const ok=ld();if(ok){zeig();if(G.P.home&&G.P.home.zelt===1&&!G.countItem(ID))G.addItem(G.mkStack(ID,1));}return ok;};
// ---- Gespräche: Wache Otto am Südtor gibt das Zelt, Fürst Aldric die Bude ----
let gefragt=0;
const AUD=()=>MO?G.P.main===32&&G.P.ms>=3||G.P.main>32:G.P.main>=3;// so viel hat man für die Stadt getan
const bewohnt=()=>st()===2||st()===1&&!!heim().zm;// zm: stand schon einmal
const geben=()=>{if(!G.addItem(G.mkStack(ID,1))){G.toast('Kein Platz im Rucksack','#ff8a80');return;}G.P.home.zelt=1;zeig();G.invDirty=true;G.sfx('quest');G.toast('⛺ Zelt bekommen. Nimm es in die Hand oder tippe es im Rucksack an, dann kannst du es draußen aufstellen.','#ffd54a',true);G.save();};
const dr=G.npcDialog;G.npcDialog=function(n){const P=G.P;
 if(n.id==='otto'&&st()===0&&!unterwegs()){
  if(MO)return{t:'Du bist das vom Galgen. Ich soll nicht mit dir reden. In der Stadt schläft nur, wem die Königin vertraut, und dir vertraut sie gerade gar nicht. Hier, ein Zelt. Es lag im Wachhaus, niemand vermisst es. Stell es draußen auf, am Ufer vor dem Steg. Ich habe dich nicht gesehen.',b:[B('Danke.',geben,1)],kurz:1};
  if(!gefragt)return{t:'Halt. Dich kenne ich nicht. Wer bist du, und was willst du in Eichenhain?',b:[B(P.rof?'Ich komme aus Roffelheim, mit einer Botschaft für den Fürsten.':'Ich war auf der Durchreise, als das Feuer kam.',()=>{gefragt=1;}),B('Ich suche einen Platz zum Schlafen.',()=>{gefragt=1;})],kurz:1};
  return{t:'Seit der Nacht klopfen hier viele an. In der Stadt wohnt nur, wem der Fürst vertraut, und dich kennt hier keiner. Aber ich lasse niemanden im Gras liegen. Nimm das Zelt von meinem Bruder. Stell es draußen auf, wo du willst. Nah am Tor habe ich dich im Blick, weiter weg musst du selbst aufpassen.',b:[B('Danke, Otto.',geben,1)],kurz:1};}
 if(n.id==='otto'&&st()===1&&!G.countItem(ID))return{t:MO?'Weg? Im Wachhaus lag noch eins. Jetzt liegt dort keins mehr.':'Das Zelt ist weg? Na gut. Mein Bruder hatte zwei. Auf das hier passt du besser auf.',b:[B(MO?'Danke.':'Danke, Otto.',geben,1)],kurz:1};
 if(n.id==='otto'&&st()===1&&!/[!?]/.test(G.mainMark(n)||''))return{t:'Such dir draußen einen freien Platz. Erst die Heringe fest in den Boden, dann die Plane darüber. Sonst liegt alles beim ersten Wind im Graben.',b:[],kurz:1};
 if(n.id==='aldric'&&bewohnt()&&AUD()&&!unterwegs())return{t:MO?'Bleib noch. Man sagt mir, du schläfst vor meiner Stadt im Schlamm, in einem Zelt, das meiner Garde gehört. Wer für mich arbeitet, arbeitet nicht hustend. Auf den Stegen im Westen steht eine Hütte leer. Drei Schritte lang, drei Schritte breit. Sie gehört dir, solange du mir nützt.':'Noch etwas. Otto sagt, du schläfst in einem Zelt vor meinen Mauern. Wer für diese Stadt blutet, soll auch in ihr wohnen. Neben der Wache am Südtor steht eine Hütte leer. Drei Schritte lang, drei Schritte breit, und das Dach ist fast dicht. Sie gehört dir.',b:[B(MO?'Ich danke Euch, Majestät.':'Ich danke Euch, Fürst Aldric.',()=>{umzug('bude');G.toast(MO?'🏠 Du hast jetzt eine eigene Bude auf den Stegen im Westen!':'🏠 Du hast jetzt eine eigene Bude, gleich neben der Wache am Südtor!','#ffd54a',true);},1)],kurz:1};
 return dr(n);};
const nm=G.npcMark;G.npcMark=function(n){if(G.P&&zelt()){if(n.id==='otto'&&st()===0&&!unterwegs())return '!';if(n.id==='aldric'&&bewohnt()&&AUD())return '!';}return nm(n);};
// Ziel oben, nur ganz am Anfang. Danach zählt wieder die Hauptquest.
const ob=G.objective;G.objective=function(){const P=G.P;if(P&&!MO&&zelt()&&P.main===0&&!unterwegs()){if(st()===0){const o=G.npcById('otto');return{t:'Sprich mit Wache Otto am Südtor, wo du schlafen kannst',to:o?{x:o.x,y:o.y}:null};}if(st()===1){const o=G.npcById('otto'),da=G.countItem(ID);if(!heim().zm)return{t:da?'Stell dein Zelt draußen auf, wo du willst (in die Hand nehmen)':'Hol dir bei Wache Otto am Südtor ein neues Zelt',to:!da&&o?{x:o.x,y:o.y}:null};}}return ob();};
// ---- Umziehen ----
function umzug(typ){const h=G.P.home;h.typ=typ;h.lvl=0;delete h.build;const l=G.einpassen();G.rebuildVillage();G.sfx('quest');G.invDirty=true;G.save();return l;}
G.hausGrund=typ=>{const H=G.HTYP[typ],P=G.P;return zelt()?st()===0?MO?'Die Stadt kennt dich noch nicht. Sprich zuerst mit Wache Ruprecht.':'Die Stadt kennt dich noch nicht. Sprich zuerst mit Wache Otto am Südtor.':MO?'In der Stadt darf nur wohnen, wem die Königin vertraut. Arbeite zuerst für sie.':'In der Stadt darf nur wohnen, wem der Fürst vertraut. Hilf ihm zuerst.':P.home.build?'Der Baumeister baut gerade noch an deinem jetzigen Haus. Warte, bis er fertig ist.':P.level<H.lv?`Dieses Haus verkauft die Stadt erst ab Stufe ${H.lv}.`:P.gold<H.p?`Dir fehlen noch ${geld(H.p-P.gold)} Gold.`:'';};
G.hausKauf=typ=>{const H=G.HTYP[typ],P=G.P;if(!H||!H.p||H.r<=G.HTYP[G.hausTyp()].r||G.hausGrund(typ))return false;P.gold-=H.p;const l=umzug(typ);G.sfx('coin');G.toast(`🏠 ${H.n} gekauft! Deine Möbel sind schon drin.${l?' Was nicht passte, liegt im Möbellager.':''}`,'#ffd54a',true);return true;};
// ---- Fenster ----
const css=document.createElement('style');css.textContent='.zhF{position:fixed;inset:0;z-index:70;background:rgba(8,6,4,.72);display:flex;align-items:center;justify-content:center;touch-action:none}.zhK{width:min(560px,96vw);max-height:96vh;overflow:auto;background:#eadbb8;color:#2e1d0e;border:3px solid #6b4a26;border-radius:10px;padding:12px 16px;font-family:Georgia,serif;box-sizing:border-box;text-align:center}.zhK h3{margin:2px 0 6px;font-size:20px}.zhK p{margin:6px 0;font-size:15px;line-height:1.4}.zhK canvas{width:100%;max-height:58vh;object-fit:contain;display:block;border-radius:6px;background:#6f8f4a}.zhK .btn{margin:8px 4px 2px;min-width:130px;min-height:44px;font-size:16px}.zhK ul{text-align:left;margin:6px auto;max-width:420px;font-size:14px;line-height:1.5}';document.head.appendChild(css);
let offen=null;G.fensterOffen=()=>!!offen;// hält das Spiel an und gibt in der Ich-Ansicht die Maus frei
const zu=()=>{if(!offen)return;offen.f.remove();window.removeEventListener('keydown',offen.k,true);window.removeEventListener('keyup',offen.u,true);offen=null;if(G.ui&&G.ui.regrab)G.ui.regrab();};
function fenster(html,taste){zu();const f=document.createElement('div');f.className='zhF';f.innerHTML=`<div class="zhK">${html}</div>`;document.body.appendChild(f);G.input.x=G.input.y=0;G.attackHeld=false;
 const k=e=>{e.stopImmediatePropagation();if(e.key==='Escape'){zu();return;}if(taste&&/^( |e|E|Enter)$/.test(e.key)){e.preventDefault();if(!e.repeat)taste(1);}},u=e=>{if(taste&&/^( |e|E|Enter)$/.test(e.key)){e.stopImmediatePropagation();taste(0);}};
 window.addEventListener('keydown',k,true);window.addEventListener('keyup',u,true);offen={f,k,u};return f;}
function schild(typ){const H=G.HTYP[typ],z=H.z.filter(q=>q[4]===0).map(q=>`${q[5]} ${q[2]-q[0]+1} x ${q[3]-q[1]+1}`).join(', '),gr=G.hausGrund(typ);
 const f=fenster(`<h3>🏠 ${H.n}: frei zum Kaufen</h3><p>Preis: <b>${geld(H.p)} Gold</b>. Du hast ${geld(G.P.gold)}.</p><p>Am Anfang: ${z} Felder. Die übrigen Räume sind noch mit Kisten zugestellt. Der Baumeister macht sie dir frei:</p><ul>${H.u.slice(1).map(u=>`<li>${u.n} (${geld(u.p)} Gold)</li>`).join('')}</ul><p>${gr||'Deine Möbel ziehen mit um. Dein jetziges Zuhause gibst du mit allen Ausbauten zurück.'}</p>${gr?'':'<button class="btn" data-k="1">Kaufen</button>'}<button class="btn" data-k="0">Schließen</button>`);
 f.addEventListener('click',e=>{const b=e.target.closest('button');if(b){zu();if(b.dataset.k==='1')G.hausKauf(typ);}});}
// ---- Platz wählen: Plan von oben wie beim Einrichten. Beim ersten Mal folgt das Aufbau-Spiel. ----
const vorn=()=>{const P=G.P,ax=Math.floor((P.x+P.fx*80)/T),ay=Math.floor((P.y+P.fy*80)/T);let q=null,bd=1e9;for(let y=ay-6;y<=ay+6;y++)for(let x=ax-6;x<=ax+6;x++){const d=Math.hypot(x-ax,y-ay);if(d<bd&&passt(x,y)){bd=d;q=[x,y];}}return q;};
G.zeltAuf=()=>{const P=G.P;if(heim().zelt!==1||P.dead||!G.countItem(ID))return false;const px=Math.floor(P.x/T),py=Math.floor(P.y/T);if(G.room||drin(px,py)){G.toast('⛺ Das Zelt stellst du draußen auf, nicht in Städten und Dörfern.','#ff8a80',true);return false;}
 const X0=px-10,Y0=py-7,C=32,t=G.T;let sel=vorn();const f=fenster('<h3>⛺ Wo soll dein Zelt stehen?</h3><canvas width="640" height="480"></canvas><p class="zhM"></p><button class="btn" data-k="1">✔ Hier aufstellen</button><button class="btn" data-k="0">Abbrechen</button>',d=>{if(d)ja();});
 const cv=f.querySelector('canvas'),c=cv.getContext('2d'),geht=()=>!!sel&&passt(sel[0],sel[1]);
 const farbe=(x,y)=>{const q=G.tileAt(x,y);return q===t.WATER||q===t.ICE?'#3b7cc0':q===t.TREE?'#2a5a24':q===t.PATH||q===t.COBBLE||q===t.BRIDGE?'#b8b0a0':q===t.FIELD||q===t.CROP?'#7a5a30':!G.walkTile(x,y)||G.decoAt(x,y)===2?'#4d5a3c':drin(x,y)?'#8a8a78':q===t.SAND?'#d6c086':q===t.SNOW?'#e8eef4':'#6fa04a';};
 const mal=()=>{for(let y=0;y<15;y++)for(let x=0;x<20;x++){c.fillStyle=farbe(X0+x,Y0+y);c.fillRect(x*C,y*C,C,C);c.strokeStyle='rgba(0,0,0,.15)';c.lineWidth=1;c.strokeRect(x*C+.5,y*C+.5,C,C);}
  c.fillStyle='#2a5aa8';c.strokeStyle='#fff';c.lineWidth=2;c.beginPath();c.arc((P.x/T-X0)*C,(P.y/T-Y0)*C,9,0,7);c.fill();c.stroke();
  if(sel){const a=(sel[0]-1-X0)*C,b=(sel[1]-Y0)*C;c.fillStyle='#d8c49a';c.strokeStyle='#6b4a26';c.beginPath();c.moveTo(a+2,b+46);c.lineTo(a+48,b-6);c.lineTo(a+94,b+46);c.closePath();c.fill();c.stroke();c.fillStyle='#3c2c1c';c.beginPath();c.moveTo(a+34,b+46);c.lineTo(a+48,b+10);c.lineTo(a+62,b+46);c.fill();c.strokeStyle=geht()?'#43a047':'#e53935';c.lineWidth=4;c.strokeRect(a,b-8,96,72);}
  f.querySelector('.zhM').textContent=geht()?'Tippe auf den Plan, um einen anderen Platz zu wählen. Der blaue Punkt bist du.':'Hier passt es nicht. Tippe auf eine freie grüne Stelle.';f.querySelector('[data-k="1"]').style.opacity=geht()?1:.45;};
 const ja=()=>{if(!geht())return;const o=sel;if(heim().zm){zu();fertig(o);}else aufbau(o);};
 f.addEventListener('pointerdown',e=>{if(e.target!==cv)return;e.preventDefault();const r=cv.getBoundingClientRect(),z=Math.min(r.width/640,r.height/480),x=(e.clientX-r.left-(r.width-640*z)/2)/z,y=(e.clientY-r.top-(r.height-480*z)/2)/z;sel=[X0+Math.floor(x/C),Y0+Math.floor(y/C)];mal();});
 f.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.k==='1')ja();else zu();});mal();return true;};
const ts=G.toolSwing;G.toolSwing=()=>{const s=G.P.inv[G.P.sel];if(s&&s.id===ID){G.attackHeld=false;G.zeltAuf();return;}return ts();};
// ---- Am Zelt: schlafen oder einpacken ----
function amZelt(){const f=fenster('<h3>⛺ Dein Zelt</h3><button class="btn" data-k="s">Schlafen (ab 21 Uhr)</button><button class="btn" data-k="e">Einpacken</button><button class="btn" data-k="x">Schließen</button>');
 f.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;zu();if(b.dataset.k==='s')G.sleepNow();else if(b.dataset.k==='e'){if(!G.addItem(G.mkStack(ID,1))){G.toast('Kein Platz im Rucksack','#ff8a80');return;}heim().zelt=1;heim().zm=1;zeig();G.invDirty=true;G.sfx('hit');G.toast('⛺ Zelt eingepackt','#ffe082');G.save();}});}
// ---- Aufbau-Spiel: vier Heringe einschlagen (im grünen Feld treffen), dann dreimal die Plane spannen (halten, im grünen Feld loslassen) ----
function aufbau(wo){const s={h:[0,0,0,0],i:0,pl:0,t:0,kraft:0,zieh:0,schlag:0,gut:0,msg:'Schlag zu, wenn der Zeiger im grünen Feld ist.',fertig:0};
 const f=fenster('<h3>⛺ Zelt aufbauen</h3><canvas width="640" height="400"></canvas><p class="zhM"></p><button class="btn" data-k="1">🔨 Zuschlagen</button><button class="btn" data-k="0">Später</button>',d=>druck(d));
 const cv=f.querySelector('canvas'),c=cv.getContext('2d'),m=f.querySelector('.zhM'),bt=f.querySelector('[data-k="1"]');
 const pos=()=>{const v=(s.t*(.75+.12*s.i))%2;return v<1?v:2-v;},PF=[[120,330],[520,330],[190,215],[450,215]];
 function druck(d){if(s.fertig)return;
  if(s.i<4){if(!d||s.schlag>0)return;s.schlag=.28;const v=pos();if(Math.abs(v-.5)<.13){s.h[s.i]++;G.sfx('hit');if(s.h[s.i]>=2){s.i++;s.msg=s.i<4?`Der sitzt! Noch ${4-s.i}.`:'Alle Heringe sitzen. Jetzt die Plane: halten und im grünen Feld loslassen.';if(s.i===4)bt.textContent='✊ Halten und ziehen';}else s.msg='Gut getroffen. Noch ein Schlag.';}else{s.msg=v<.5?'Zu früh, der Hering wackelt nur.':'Zu spät, knapp daneben.';G.sfx('click');}return;}
  if(d){s.zieh=1;return;}if(!s.zieh)return;s.zieh=0;if(s.kraft>.62&&s.kraft<.9){s.pl++;G.sfx('door');s.msg=s.pl<3?`Straff! Noch ${3-s.pl}.`:'Das Zelt steht!';if(s.pl>=3){s.fertig=.01;bt.style.display='none';}}else s.msg=s.kraft>=.9?'Zu fest, die Plane rutscht dir weg.':'Zu locker, zieh länger.';s.kraft=0;}
 const auf=e=>{if(e.target.closest('[data-k="0"]')){zu();return;}if(e.target===cv||e.target.closest('[data-k="1"]')){e.preventDefault();druck(1);}};
 f.addEventListener('pointerdown',auf);f.addEventListener('pointerup',()=>druck(0));f.addEventListener('pointercancel',()=>druck(0));f.addEventListener('contextmenu',e=>e.preventDefault());
 const P4=(p,q)=>{c.fillStyle=q;c.beginPath();p.forEach(([a,b],i)=>i?c.lineTo(a,b):c.moveTo(a,b));c.closePath();c.fill();},L=(a,b,d,e,w,q)=>{c.strokeStyle=q;c.lineWidth=w;c.beginPath();c.moveTo(a,b);c.lineTo(d,e);c.stroke();};
 function mal(){const g=c.createLinearGradient(0,0,0,400);g.addColorStop(0,'#a9c6d8');g.addColorStop(.3,'#d9e2cf');g.addColorStop(.301,'#7f9c55');g.addColorStop(1,'#587538');c.fillStyle=g;c.fillRect(0,0,640,400);
  c.fillStyle='#8c8578';c.fillRect(0,62,640,58);for(let i=0;i<14;i++)c.fillRect(i*48+6,48,26,16);c.fillStyle='rgba(0,0,0,.12)';for(let i=0;i<40;i++)c.fillRect(i*41%640,70+i*17%46,18,2);
  for(let i=0;i<70;i++)L(i*97%640,130+i*53%265,i*97%640+3,122+i*53%265,2,'rgba(50,75,30,.5)');
  const k=s.pl/3+(s.zieh?Math.min(1,s.kraft)*.12:0),A=[320,70];c.fillStyle='rgba(0,0,0,.2)';c.beginPath();c.ellipse(320,300,210,46,0,0,7);c.fill();L(320,300,320,62,9,'#6a4a2a');L(320,232,320,62,5,'#8a6640');
  if(k>0){const n=(p)=>[A[0]+(p[0]-A[0])*k,A[1]+(p[1]-A[1])*k];const [a,b,d,e]=PF.map(n);P4([A,d,e],'#a89166');P4([A,a,d],'#bfa878');P4([A,b,e],'#9c855a');P4([A,a,b],'#d8c49a');if(k>=.99)P4([[320,150],[284,330],[356,330]],'#3c2c1c');}
  else P4([[250,372],[390,372],[382,350],[258,350]],'#cdb98e');
  PF.forEach(([x,y],i)=>{const t=s.h[i]*13,an=i===s.i;if(i<s.i&&!s.pl)L(x,y-4,320,80,1.5,'rgba(70,50,30,.7)');L(x,y+6,x+(an?Math.sin(s.schlag*40)*3*(s.schlag>0):0),y-34+t,8,'#5c3d20');L(x-7,y-30+t,x+6,y-33+t,4,'#7a5632');
   if(an){const w=s.schlag>0?-.1:.9+Math.sin(s.t*3)*.05;c.save();c.translate(x+62,y-26+t);c.rotate(w-.25);L(0,0,-58,0,7,'#8a6640');c.fillStyle='#55504a';c.fillRect(-72,-14,20,30);c.restore();}});
  const bx=(x,w,u,o,v)=>{c.fillStyle='#2e1d0e';c.fillRect(x-4,374,w+8,20);c.fillStyle='#b5683e';c.fillRect(x,378,w,12);c.fillStyle='#6fae3c';c.fillRect(x+w*u,378,w*(o-u),12);c.fillStyle='#fff8dc';c.fillRect(x+w*v-3,371,6,26);};
  if(!s.fertig)s.i<4?bx(120,400,.37,.63,pos()):bx(120,400,.62,.9,Math.min(1,s.kraft));}
 let l=performance.now();const lauf=t=>{if(!offen||offen.f!==f)return;const dt=Math.min(.05,Math.max(0,(t-l)/1000));l=t;s.t+=dt;s.schlag=Math.max(0,s.schlag-dt);if(s.zieh)s.kraft=Math.min(1.05,s.kraft+dt*.75);mal();m.textContent=s.msg;if(s.fertig&&(s.fertig+=dt)>1.1){zu();fertig(wo);return;}requestAnimationFrame(lauf);};requestAnimationFrame(lauf);
 G._zelt=s;}
function fertig(wo){const P=G.P;if(P.home.zelt===2)return;if(wo)P.home.zo=wo;if(G.countItem(ID))G.removeItem(ID,1);G.invDirty=true;P.home.zelt=2;P.home.zm=1;G.rebuildVillage();zeig();P.x=pt.x;P.y=pt.y+T*1.6;P.prevX=null;G.sfx('quest');G.toast('⛺ Dein Zelt steht. Ab 21 Uhr kannst du darin schlafen.','#ffd54a',true);G.save();}
G.zeltFertig=fertig;
// ---- Was man vor Ort tun kann ----
const zuTuer=()=>{const H=G.HTYP[G.hausTyp()],R=G.HR,l=G.P.home.lvl||0;let q=null,bd=52;for(const k in H.d)if(+k>l)for(const [a,b] of H.d[k]){const x=(R.x0+a+.5)*T,y=(R.y0+b+.5)*T,d=dz(x,y);if(d<bd){bd=d;q={k:'raumzu',n:+k,x,y,d};}}return q;};
const nachts=()=>{const t=G.dayInfo().t;return t>=450||t<20;},post=()=>!nachts()&&zelt()&&G.mailUnread&&G.mailUnread()>0;
{const _t=G.extraTarget;G.extraTarget=(best,bd)=>{if(G.room===G.HR&&G.raumZu()){const z=zuTuer();if(z&&(!best||best.k==='soil'||z.d<bd))return z;}if(!G.room){const s=heim().zelt||0,nimm=(d,max,t)=>{if(d<Math.min(bd,max)){bd=d;best=t;}};if(s===2)nimm(dz(pt.x,pt.y),80,{k:'zelt'});else if(s===1&&(!best||best.k==='soil'||best.k==='fund')){const h=G.P.inv[G.P.sel],q=h&&h.id===ID&&!drin(Math.floor(G.P.x/T),Math.floor(G.P.y/T))&&vorn();if(q)return{k:'zeltbau',x:q[0],y:q[1]};}
   const ich=G.HTYP[G.hausTyp()].r;for(const b of G.nah('BUILD'))if(b.haus&&!b.room&&G.HTYP[b.haus].p&&G.HTYP[b.haus].r>ich)nimm(dz((b.door.tx+.5)*T,(b.y+b.h+.25)*T),50,{k:'hauskauf',b});}
  return _t(best,bd);};
 const _p=G.extraPos;G.extraPos=t=>t.k==='raumzu'?{x:t.x,y:t.y}:t.k==='zeltbau'?{x:(t.x+.5)*T,y:(t.y+.5)*T}:t.k==='zelt'?pt:t.k==='hauskauf'?{x:(t.b.door.tx+.5)*T,y:(t.b.y+t.b.h)*T}:_p(t);
 const _l=G.extraLabel;G.extraLabel=t=>t.k==='raumzu'?['🔒','Zugestellt']:t.k==='zeltbau'?['⛺','Zelt aufstellen']:t.k==='zelt'?post()?['✉','Post lesen']:['⛺','Dein Zelt']:t.k==='hauskauf'?['🏠','Haus ansehen']:_l(t);
 const _a=G.extraAct;G.extraAct=t=>{if(t.k==='raumzu'){const u=G.HTYP[G.hausTyp()].u[t.n],b=G.P.home.build;G.toast(b&&b.l===t.n?`🔒 ${u.n}: Der Baumeister räumt hier gerade frei.`:`🔒 ${u.n}: Hier stehen noch Kisten im Weg. Der Baumeister macht den Raum für ${geld(u.p)} Gold frei${t.n>(G.P.home.lvl||0)+1?', aber erst nach den anderen davor':''}.`,'#ffe9b0',true);return true;}if(t.k==='zeltbau'){G.zeltAuf();return true;}if(t.k==='zelt'){if(post()&&G.ui&&G.ui.openMail)G.ui.openMail();else amZelt();return true;}if(t.k==='hauskauf'){schild(t.b.haus);return true;}return _a(t);};}
// Solange das Fenster offen ist, steht das Spiel still. Am Zelt halten die Wachen Kreaturen fern.
const u0=G.update;G.update=function(dt){if(offen)return;u0(dt);{const P=G.P;if((P.rof||MO)&&st()===0&&!P.home.tipp&&!unterwegs()&&!G.room){P.home.tipp=1;G.toast(MO?'⛺ Wache Ruprecht weiß vielleicht, wo Fremde schlafen können.':'⛺ Wache Otto am Südtor weiß, wo Neue schlafen können.','#ffe9b0',true);}}if(heim().zelt===2&&!G.room&&G.cV(Math.floor(pt.x/T),Math.floor(pt.y/T))<G.RV+(MO?60:40)&&dz(pt.x,pt.y)<T*16)G.mons=G.mons.filter(q=>q.boss||q.passive||q.room||Math.hypot(q.x-pt.x,q.y-pt.y)>T*9);};
})();
