// Aschenkrone · tagebuch.js: Das Questbuch als Tagebuch in ganzen Sätzen und die Grenze für offene Aufgaben.
// Die Daten kommen aus G.questLog (core.js), gezeichnet wird in ui.js (renderQBook).
(function(){'use strict';
const MAX=5; // so viele Bitten von Leuten gleichzeitig. Gildenaufträge zählen extra (dort höchstens 3)
const ZW=['null','eins','zwei','drei','vier','fünf','sechs','sieben','acht','neun','zehn','elf','zwölf','dreizehn','vierzehn','fünfzehn','sechzehn','siebzehn','achtzehn','neunzehn','zwanzig'];
const zahl=n=>ZW[n]||String(n),gross=s=>s.charAt(0).toUpperCase()+s.slice(1),w=s=>G.wtx?G.wtx(s):s;
const punkt=s=>/[.!?…“]$/.test(s)?s:s+'.';
const name=id=>{const n=G.npcById(id);return n?n.name:id;};
// „Drei von acht habe ich schon erlegt, fünf fehlen noch.“
const stand=(h,z,verb)=>h<=0?(z===1?'Das habe ich noch vor mir.':`${gross(zahl(z))} sollen es sein, angefangen habe ich noch nicht.`):`${gross(zahl(h))} von ${zahl(z)} habe ich schon ${verb}, ${z-h===1?'eins fehlt':zahl(z-h)+' fehlen'} noch.`;
// Eine Aufgabe als Text: was gerade zu tun ist
G.tagebuchSatz=s=>{const wer=s.npc?name(s.npc):s.giver;
 if(s.art==='gilde')return s.h>=s.z?'Der Auftrag vom Gildenbrett ist erledigt. Den Lohn hole ich mir dort ab.':`Am Gildenbrett habe ich einen Auftrag angenommen. ${stand(s.h,s.z,'geschafft')}`;
 if(s.art==='weg')return `${wer} hat mir etwas mitgegeben. Ich soll es zu ${name(s.an)} bringen.`;
 if(s.art==='such')return s.h?`„${w(s.item)}“ habe ich gefunden. Jetzt bringe ich es zurück zu ${wer}.`:`Ich suche „${w(s.item)}“ für ${wer}. Gefunden habe ich es noch nicht.`;
 if(s.h>=s.z)return s.art==='bring'?`Ich habe alles beisammen und bringe es jetzt zu ${wer}.`:`Das ist erledigt. Jetzt gehe ich zurück zu ${wer}.`;
 return `${wer} hat mich um Hilfe gebeten. ${stand(s.h,s.z,s.art==='bring'?'dabei':'erledigt')}${s.hint?` Mein Tipp: ${punkt(w(s.hint))}`:''}`;};
// Die kurze Zeile darunter: was genau gezählt wird
G.tagebuchKurz=s=>s.art==='weg'?(s.hint&&w(s.hint)!==name(s.an)?w(s.hint):''):s.art==='such'?'':s.t.split(' – ')[0].replace(/^Beschaffe /,'');
// Das Ziel der Hauptquest: „…: 3/8“ und „(3/5)“ werden zu einem eigenen Satz
G.tagebuchZiel=t=>{let h=-1,z=0;t=t.replace(/^Glutsiegel (\d)\/(\d) – /,(m,a,b)=>{h=+a;z=+b;return '';}).replace(/:\s*([^:\d]+?)\s(\d+)\/(\d+)$/,(m,n,a,b)=>{h=+a;z=+b;return ' und besiege die '+n.replace(' & ',' und ');}).replace(/\s*\((\d+)\/(\d+)\)|:\s*(\d+)\/(\d+)$/,(m,a,b,c,d)=>{h=+(a||c);z=+(b||d);return '';});
 const S=t.split(' – ').map(x=>punkt(gross(x.trim()))).join(' ');return S+(z?h>=z?' Das habe ich geschafft.':' '+stand(h,z,'geschafft'):'');};
// In core.js steht die Geschichte über „den Spieler“, im Tagebuch schreibt der Held selbst
const ich=s=>s.replace(/\b([Dd])er Spieler hat\b/g,(m,d)=>(d==='D'?'I':'i')+'ch habe').replace(/\b([Dd])er Spieler ist\b/g,(m,d)=>(d==='D'?'I':'i')+'ch bin').replace(/\b([Dd])er Spieler war\b/g,(m,d)=>(d==='D'?'I':'i')+'ch war')
 .replace(/\bch habe sich\b/g,'ch habe mich').replace(/\bhat der Spieler\b/g,'habe ich').replace(/\bDer Spieler\b/g,'Ich').replace(/\bder Spieler\b/g,'ich').replace(/\bDem Spieler\b/g,'Mir').replace(/\bdem Spieler\b/g,'mir').replace(/\bDen Spieler\b/g,'Mich').replace(/\bden Spieler\b/g,'mich');
G.tagebuchIch=ich;
// Was schon geschehen ist: die letzten Schritte der Hauptquest
G.tagebuchBisher=()=>{const A=[];for(const m of Object.keys(G.MSQ).map(Number).sort((a,b)=>a-b))for(const st of G.MSQ[m])if(st.lore&&G.pastStep(st.id))A.push(ich(w(typeof st.lore==='function'?st.lore():st.lore)));return A.slice(-3);};
// Offene Bitten zählen, Aufträge der Gilde nicht
const FEST=['bread','wolves','ears','draugr','stall'];
G.offeneBitten=()=>{const P=G.P;let n=0;for(const k in P.side||{})if(G.SQ[k]&&P.side[k].st==='active')n++;for(const k of FEST)if(P.q&&P.q[k]==='active')n++;return n;};
G.maxBitten=MAX;
G.platzQ=()=>{if(G.offeneBitten()<MAX)return true;G.toast(`Dein Tagebuch ist voll: ${gross(zahl(MAX))} Aufgaben sind genug auf einmal. Erledige erst eine oder gib eine im Questbuch zurück.`,'#ff8a80',true);return false;};
G.bitteZurueck=k=>{const st=G.P.side&&G.P.side[k];if(!st||st.st!=='active')return false;const q=G.SQ[k];delete G.P.side[k];G.toast(`„${w(q.n)}“ zurückgegeben. Du kannst jederzeit wieder danach fragen.`,'#ffd54a');return true;};
})();
