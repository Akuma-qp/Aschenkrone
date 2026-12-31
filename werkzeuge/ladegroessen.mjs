// Schreibt die Dateigrößen in laden.js, damit der Ladebalken weiß, wie viel noch kommt.
// Nach größeren Änderungen an Skripten oder Modellen aufrufen: node werkzeuge/ladegroessen.mjs
// Veraltete Zahlen machen nichts kaputt, der Balken wird dann nur etwas ungenauer.
import fs from 'fs';import path from 'path';import zlib from 'zlib';import {fileURLToPath} from 'url';
const W=path.join(path.dirname(fileURLToPath(import.meta.url)),'..'),kb=n=>Math.max(1,Math.round(n/1024));
const z=(dir,f)=>{const b=fs.readFileSync(path.join(W,dir,f)),roh=kb(b.length);return /\.webp$/.test(f)?[f,roh]:[f,roh,kb(zlib.gzipSync(b).length)];};
const L=[...fs.readdirSync(W).filter(f=>/\.js$/.test(f)&&f!=='laden.js'&&f!=='service-worker.js').map(f=>z('.',f)),...['modelle','bilder','karten'].flatMap(d=>fs.readdirSync(path.join(W,d)).filter(f=>/\.(bin|webp)$/.test(f)&&(d!=='bilder'||/^intro_menu/.test(f))).map(f=>z(d,f)))].filter(e=>e[e.length-1]>=20);
const t=L.map(e=>e.length>2?`${e[0]}:${e[1]}/${e[2]}`:`${e[0]}:${e[1]}`).join(' '),p=path.join(W,'laden.js');
const s=fs.readFileSync(p,'utf8'),n=s.replace(/(const GROESSEN=')[^']*(')/,(m,a,b)=>a+t+b);if(n===s&&!s.includes(t))throw new Error('Stelle in laden.js nicht gefunden');fs.writeFileSync(p,n);console.log(L.length+' Dateien, '+t.length+' Zeichen');
