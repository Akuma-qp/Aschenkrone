'use strict';
// ---------- Aufgeräumte Spielansicht am Handy ----------
// Schaltet die Klasse „klar“ (handy.css) und meldet Gold und Ort nur kurz, wenn sich etwas ändert. Spiellogik bleibt unberührt.
(()=>{const $=i=>document.getElementById(i),b=document.body,hot=$('hotbar'),inv=$('bInv'),ctr=$('ctrls');let an=false,gold=null,ort=null,n=0,q=0;const uhr={};
const an0=()=>!b.classList.contains('pc')&&G.settings.klar!=='0';
const zeig=(e,s)=>{e.classList.add('neu');clearTimeout(uhr[e.id]);uhr[e.id]=setTimeout(()=>e.classList.remove('neu'),s*1000);};
function schalte(v){an=v;b.classList.toggle('klar',v);G.kompassY=null;if(v)hot.append(inv);else ctr.prepend(inv);n=0;dispatchEvent(new Event('resize'));}
function tick(){if(an!==an0())schalte(!an);const P=G.P;if(!an||!P||!P.inv)return;
 // Schnellleiste: belegte Plätze, der gewählte und ein freier
 let frei=0,z=1,k='';const sl=hot.querySelectorAll('.slot');sl.forEach((e,i)=>{const voll=!!P.inv[i]||P.sel===i,sicht=voll||!frei;if(!voll&&!frei)frei=1;if(sicht)z++;k+=sicht?1:0;e.classList.toggle('leer',!sicht);});if(z!==n){n=z;hot.style.setProperty('--n',z);}
 $('lvl').style.setProperty('--xp',$('xpf').style.width||'0%');
 if(gold!==P.gold){if(gold!==null)zeig($('gold'),4);gold=P.gold;}$('gold').classList.toggle('fest',P.bounty>0);
 const o=$('zone').textContent;if(o!==ort){ort=o;zeig($('zone'),5);}
 // Kompass unter Karte und Uhr (hoch) oder ganz oben (quer)
 G.kompassY=innerHeight>innerWidth?148+(parseFloat(getComputedStyle(b).getPropertyValue('padding-top'))||0):14;}
// Stufe antippen zeigt alles, was sonst ausgeblendet ist
$('lvl').addEventListener('pointerdown',()=>{if(!an)return;b.classList.add('zahl');clearTimeout(uhr.zahl);uhr.zahl=setTimeout(()=>b.classList.remove('zahl'),6000);zeig($('gold'),6);zeig($('zone'),6);});
setInterval(tick,200);})();
