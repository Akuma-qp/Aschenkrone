// Vereinfachte Fassungen aller Figuren vorab berechnen: modelle/spar.bin
// Aufruf: node werkzeuge/sparnetze.mjs <Ordner von meshoptimizer> [modelle]     (npm pack meshoptimizer, MIT-Lizenz, wird nicht mit ausgeliefert)
// Nach jedem neu gebauten Modell noch einmal laufen lassen. Passt ein Modell nicht mehr zur Datei, zeichnet das Spiel einfach das volle Netz.
// Format AKS1: Länge, JSON {name:{v,i,t:[[Start,Anzahl,o1,n1,o2,n2],...]}}, dann alle Dreieckslisten als Uint16 (o, n in Einträgen; n = 0 heißt: volles Netz nehmen)
import fs from 'fs';import path from 'path';import {pathToFileURL} from 'url';
const [,,lib,ord='modelle']=process.argv;const {MeshoptSimplifier:S}=await import(pathToFileURL(path.resolve(lib,'meshopt_simplifier.js')));await S.ready;
const NICHT=/^(moebel|bau|aussen|hausrat|natur|spar|boden)/;
// je Stufe: Zielanteil, erlaubte Abweichung in Metern, Gewicht für Licht (Normalen), Textur, Knochen
const ST=[[.30,.006,.030,.25,.05],[.07,.022,.004,0,.05]];
const KOPF=[.50,.003,.030,.25,.05]; // Gesichter bleiben feiner
const kopf={},teile=[];let o=0,voll=0,s1=0,s2=0;
for(const f of fs.readdirSync(ord).filter(f=>f.endsWith('.bin')&&!NICHT.test(f)).sort()){const n=f.slice(0,-4),b=fs.readFileSync(path.join(ord,f)),art=b.toString('latin1',0,4),hl=b.readUInt32LE(4),h=JSON.parse(b.toString('utf8',8,8+hl));
 const haar=art==='AKH1';if(!haar&&art!=='AKM1'||!h.r)continue;if(!haar&&!h.b&&!n.startsWith('rs_'))continue;
 const B=Uint8Array.from(b.subarray(8+hl)).buffer,v=h.v,io=haar?v*10:v*28,I=new Uint16Array(B,io,h.i),D=new DataView(B),P=new Float32Array(v*3),A=new Float32Array(v*24);
 for(let i=0;i<v;i++){if(haar){for(let k=0;k<3;k++)P[i*3+k]=D.getInt16(i*6+k*2,true)/32767*h.s;continue;}
  const e=i*28;for(let k=0;k<3;k++){P[i*3+k]=D.getInt16(e+k*2,true)/32767*h.s;A[i*24+k]=D.getInt8(e+8+k)/127;}A[i*24+3]=D.getUint16(e+16,true)/65535;A[i*24+4]=D.getUint16(e+18,true)/65535;for(let k=0;k<4;k++)A[i*24+5+Math.min(18,D.getUint8(e+20+k))]+=D.getUint8(e+24+k)/255;}
 const t=[],zwei=[[],[]];for(const k in h.r){const [s,c,ba=0]=h.r[k];const z=[s,c];if(typeof s!=='number')continue;let mx=0;const idx=new Uint32Array(c);for(let i=0;i<c;i++){idx[i]=I[s+i];if(idx[i]>mx)mx=idx[i];}
  for(let q=0;q<2;q++){let r=null;const [an,ab,wn,wu,wb]=!q&&k==='head'?KOPF:ST[q],ziel=Math.max(36,Math.floor(c*an/3)*3);
   if(c>=240&&!(haar&&q===0)){const p=P.subarray(ba*3,(ba+mx+1)*3),a=A.subarray(ba*24,(ba+mx+1)*24);
    // Dünne Teile wie Federn dürfen nicht verschwinden: bleibt zu wenig Fläche übrig, mit mehr Dreiecken und kleinerer Abweichung wiederholen
    const fl=L=>{let F=0;for(let i=0;i<L.length;i+=3){const x=L[i]*3,y=L[i+1]*3,w=L[i+2]*3,a0=p[y]-p[x],a1=p[y+1]-p[x+1],a2=p[y+2]-p[x+2],b0=p[w]-p[x],b1=p[w+1]-p[x+1],b2=p[w+2]-p[x+2];F+=Math.hypot(a1*b2-a2*b1,a2*b0-a0*b2,a0*b1-a1*b0);}return F;},F0=fl(idx);
    for(let g=1;;g*=.6){r=haar?S.simplifySloppy(idx,p,3,null,Math.floor(c*.15/3)*3,1)[0]:S.simplifyWithAttributes(idx,p,3,a,24,[wn,wn,wn,wu,wu,...Array(19).fill(wb)],null,Math.min(c,Math.floor(ziel/g/3)*3),ab*g*g,['ErrorAbsolute','Sparse'])[0];
     if(haar||fl(r)>=F0*(q?.62:.94)||g<.1)break;}
    if(!r.length||r.length>c*.8)r=null;}
   if(!r&&!(haar&&q===0))r=idx; // unverändert übernehmen, damit alles in einem Rutsch gezeichnet wird
   const m=r?r.length:0;z.push(0,m);if(r)zwei[q].push([z,2+q*2,Uint16Array.from(r)]);if(q)s2+=m||c;else s1+=m||c;}
  voll+=c;t.push(z);}
 for(const l of zwei)for(const [z,i,r] of l){z[i]=o;teile.push(r);o+=r.length;} // je Stufe lückenlos hintereinander
 kopf[n]={v,i:h.i,t};if(process.env.V)console.log(n,h.i/3|0,t.reduce((a,z)=>a+(z[3]||z[1])/3,0)|0,t.reduce((a,z)=>a+(z[5]||z[1])/3,0)|0);}
let j=Buffer.from(JSON.stringify(kopf));while((8+j.length)%4)j=Buffer.concat([j,Buffer.from(' ')]);const k=Buffer.alloc(8);k.write('AKS1');k.writeUInt32LE(j.length,4);
fs.writeFileSync(path.join(ord,'spar.bin'),Buffer.concat([k,j,...teile.map(t=>Buffer.from(t.buffer))]));console.log('Dreiecke voll',voll/3|0,'fern',s1/3|0,'Schatten',s2/3|0,'Datei',fs.statSync(path.join(ord,'spar.bin')).size);
