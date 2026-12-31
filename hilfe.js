// Aschenkrone · hilfe.js: Wie viel das Spiel beim Finden hilft (Einstellung „Hilfe bei Quests“).
// genau = Ziel auf Karte und Kompass mit Entfernung, grob = nur ein Gebiet, keine = nur der Text im Questbuch.
// Dazu: Namen und Ausrufezeichen über Köpfen erst aus der Nähe. Gezeichnet wird in ui.js und r2d.js
(function(){'use strict';
const T=G.TILE||32,K=new Map();
// Die allererste Quest bekommt immer wenigstens ein Gebiet, sonst steht man ratlos im Dorf
const erste=P=>P.main===0||(P.main===30||P.main===32)&&!P.macc&&!P.ms;
G.hilfe=()=>{const h=G.settings.hilfe,P=G.P;return h==='grob'?'grob':h==='keine'?(P&&erste(P)?'grob':'keine'):'genau';};
// Ziel so, wie es gezeigt werden darf: {x,y,r}, r = Radius des Gebiets, 0 = genauer Punkt, null = nichts zeigen.
// Das Gebiet liegt absichtlich nicht mittig auf dem Ziel und bleibt liegen, solange das Ziel darin ist
G.zielZeig=(to,name)=>{if(!to)return null;const h=G.hilfe();if(h==='genau')return{x:to.x,y:to.y,r:0};if(h==='keine')return null;
 let c=K.get(name);if(!c||Math.hypot(to.x-c.x,to.y-c.y)>c.r*.8){const x=Math.floor(to.x/T),y=Math.floor(to.y/T),r=(G.inSafe&&G.inSafe(to.x,to.y)?9:16)*T,a=G.h2(x,y,61)*6.283,d=r*(.25+G.h2(x,y,62)*.3);
  c={x:to.x+Math.cos(a)*d,y:to.y+Math.sin(a)*d,r};if(K.size>40)K.clear();K.set(name,c);}return c;};
G.imGebiet=z=>!!(z&&z.r&&Math.hypot(z.x-G.P.x,z.y-G.P.y)<z.r);
// Text hinter einer Quest: Richtung mit Metern, nur die Richtung oder nichts
G.wegTxt=(to,name)=>{const z=G.zielZeig(to,name);if(!z)return'';if(!z.r)return G.dirTo(to);if(G.imGebiet(z))return'hier in der Gegend';const d=Math.hypot(z.x-G.P.x,z.y-G.P.y)/T;return G.dirTo(z).replace(/ · .*/,'')+(d<60?', nicht weit':d<200?', ein Stück zu gehen':', weit weg');};
// Sichtbarkeit über Köpfen, 0 bis 1, blendet weich ein. Mit wem man gerade reden kann, der ist immer beschriftet
const blende=(n,voll,weg)=>{const d=Math.hypot(n.x-G.P.x,n.y-G.P.y)/T;return d<=voll?1:d>=weg?0:(weg-d)/(weg-voll);};
G.nameNah=n=>n.bw?blende(n,2.6,3.6):blende(n,5,6.5);G.zeichenNah=n=>blende(n,9,11);
})();
