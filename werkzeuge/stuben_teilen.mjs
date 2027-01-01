// Teilt die eigenen Möbel (Namen e_…) auf zwei Dateien auf: stuben.bin (Eichenhain, lädt mit dem Start) und orte.bin (alle anderen Orte, lädt danach).
// Schreibt werkzeuge/blender/stuben.txt mit den Namen für stuben.bin, alles andere gehört in orte.bin. Danach: moebel3d.py pack ORDNER stuben und pack ORDNER orte
import fs from 'fs';import path from 'path';import {fileURLToPath} from 'url';
const W=path.dirname(fileURLToPath(import.meta.url)),q=fs.readFileSync(path.join(W,'..','einrichtung.js'),'utf8');
const H=(()=>{const w={};new Function('window',q.replace('window.AKE=','window.H=HAUS;window.AKE='))(w);return w.H.aldmark;})(),ids=Object.keys(H),grenze=ids.findIndex(i=>/^(fell_|fhall)/.test(i));
const namen=L=>new Set(L.flatMap(i=>[...Object.values(H[i].f).map(e=>e[1]),...H[i].deko.map(e=>e[0])]).filter(n=>typeof n==='string'&&n[0]==='e'));
const hier=namen(ids.slice(0,grenze)),dort=[...namen(ids.slice(grenze))].filter(n=>!hier.has(n)).sort();
fs.writeFileSync(path.join(W,'blender','stuben.txt'),[...hier].sort().join('\n')+'\n');console.log('Eichenhain:',ids.slice(0,grenze).join(' '),'\n'+hier.size+' hier, '+dort.length+' nur anderswo');
