// Baut die fertigen Karten karten/<welt>.bin, damit core.js sie beim Start nicht mehr berechnen muss.
// Nach jeder Änderung an Gelände, Häusern, Straßen oder der Weltberechnung aufrufen: node werkzeuge/karten.mjs
// Nur nachsehen, ob die Dateien noch passen: node werkzeuge/karten.mjs pruefen
// Veraltete Dateien machen nichts kaputt, betroffene Abschnitte werden dann beim Start wieder berechnet (nur langsamer).
import fs from 'fs';import path from 'path';import vm from 'vm';import {fileURLToPath} from 'url';
const W=path.join(path.dirname(fileURLToPath(import.meta.url)),'..'),core=fs.readFileSync(path.join(W,'core.js'),'utf8'),einr=fs.readFileSync(path.join(W,'einrichtung.js'),'utf8'),nur=process.argv[2]==='pruefen';
// core.js braucht zum Berechnen nur wenig vom Browser
function lauf(welt,karte){const nix=()=>{},el=new Proxy(function(){},{get:(t,k)=>k===Symbol.toPrimitive?()=>'':el,set:()=>true,apply:()=>el,construct:()=>el});
 const w={console:{log:nix,warn:nix,info:nix,error:console.error},location:{search:'?world='+welt},localStorage:{getItem:()=>null,setItem:nix,removeItem:nix},document:el,navigator:{userAgent:''},performance,setTimeout:nix,setInterval:nix,clearTimeout:nix,clearInterval:nix,addEventListener:nix,URLSearchParams,TextDecoder,AKKarte:karte,AKKarteBau:{}};
 w.window=w;w.self=w;vm.createContext(w);const t=performance.now();vm.runInContext(einr,w,{filename:'einrichtung.js'});vm.runInContext(core,w,{filename:'core.js'});return{w,ms:performance.now()-t};}
function rle(a){const o=[];for(let i=0;i<a.length;){let j=i+1;while(j<a.length&&a[j]===a[i])j++;o.push(a[i]);let n=j-i;while(n>127){o.push(n&127|128);n>>=7;}o.push(n);i=j;}return Uint8Array.from(o);}
const gleich=(a,b)=>a.length===b.length&&Buffer.compare(Buffer.from(a),Buffer.from(b))===0;let alt=0;
fs.mkdirSync(path.join(W,'karten'),{recursive:true});
const nurWelt=process.argv.slice(2).filter(a=>a!=='pruefen');// einzelne Welten: node werkzeuge/karten.mjs aldmark
for(const welt of ['aldmark','saharim','morhaven']){if(nurWelt.length&&!nurWelt.includes(welt))continue;const p=path.join(W,'karten',welt+'.bin'),r=lauf(welt),B=r.w.AKKarteBau,namen=Object.keys(B);
 if(!nur){const kopf={},D=[];let o=0;for(const n of namen){const l=rle(B[n].d),k=l.length<B[n].d.length,d=k?l:Uint8Array.from(B[n].d);kopf[n]=[B[n].ke,o,d.length,Object.assign({},B[n].z,k?{l:1}:{})];D.push(d);o+=d.length;}
  const h=Buffer.from(JSON.stringify(kopf)),n=Buffer.alloc(4);n.writeUInt32LE(h.length);fs.writeFileSync(p,Buffer.concat([n,h,...D]));}
 // Gegenprobe: mit der Datei muss dieselbe Welt herauskommen
 const b=fs.existsSync(p)?fs.readFileSync(p):Buffer.alloc(4),q=lauf(welt,new Uint8Array(b).buffer),G=r.w.G,H=q.w.G,fertig=[...H.karteFertig],ok=gleich(G.map,H.map)&&G.REACHFIX===H.REACHFIX&&JSON.stringify(G.OCH)===JSON.stringify(H.OCH);
 let t=true;for(let y=0;y<G.H;y+=3)for(let x=0;x<G.WW;x+=3)if(G.wdep(x,y)!==H.wdep(x,y)||G.biome(x,y)!==H.biome(x,y))t=false;
 const fehlt=namen.filter(n=>!fertig.includes(n));if(fehlt.length)alt++;if(!ok||!t)throw new Error(welt+': Karte aus der Datei weicht ab');
 console.log(welt,Math.round(b.length/1024)+' KB,','berechnet '+Math.round(r.ms)+' ms, aus der Datei '+Math.round(q.ms)+' ms',fehlt.length?'VERALTET: '+fehlt.join(', '):'passt');}
if(alt&&nur){console.log('Bitte neu bauen: node werkzeuge/karten.mjs');process.exitCode=1;}
