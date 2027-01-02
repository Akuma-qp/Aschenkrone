// Aschenkrone – Orte, die wachsen (alle Welten). Ein System für alle:
// Vorstadt (art 'vor'): vor jedem Ort entstehen nach und nach Häuser, später eine Palisade oder Vormauer.
// Außenposten (art 'post'): neue Siedlung an einer Stelle mit Rohstoffen (POSTEN). Runenstein setzen → Zelt → Häuser und Palisade → richtige Mauer. Wer sie gründet, zieht dorthin.
// Tempo: Hauptgeschichte + vergangene Tage + Hilfe des Spielers, mal Art des Ortes (Königreich schneller, Dorf langsamer), mal Rohstoffe in der Gegend.
// Die Plätze sucht das Programm beim Start selbst. Häuser sind Einträge in G.BUILD mit b.wt (Siedlung) und b.ab (ab so vielen Punkten steht es); G.brandStufe(b) gibt 0 nichts, 1 Baustelle, 2 fertig.
// Im Spielstand: P.bau = {<Siedlung>:{g: Gründungstag, h: Tag der Holzlieferung, m: Tag der Steinlieferung, n: Hilfe, a: Tag der letzten Ausbeute}, log:[[Tag, Siedlung, was]]}. log ist nur zum Nachschlagen für spätere Geschichten.
(()=>{'use strict';const t00=performance.now();
const T=G.TILE,t=G.T,W=G.W,h2=G.h2,at=G.tileAt,TAG=720,M=G.map,K=(x,y)=>y*W+x,SQ=G.SQ;
const FREI=new Set([t.GRASS,t.GRASS2,t.DGRASS,t.SAND,t.SNOW,t.DIRT,t.ASH,t.FLOWER,t.BURNT,t.STUMP,t.SWAMP]),NATUR=new Set([...FREI,t.TREE,t.DEAD,t.ROCK,t.CACTUS,t.MUSH,t.BONES,t.HERBS]),WEG=new Set([t.PATH,t.COBBLE]);
const grund=(x,y)=>{const b=G.biome(x,y);return b==='winter'||b==='peaks'?t.SNOW:b==='desert'||b==='dune'?t.SAND:b==='ash'?t.ASH:b==='waste'?t.DIRT:t.GRASS;};
// ---- Was es wo gibt ----
const HEIM={id:'heim',name:G.CAPN,x:G.VCX,y:G.VCY,r:G.STADT||G.SEEH?G.CR:G.RV,reich:1},REICH=new Set(['fell','sand','schwarz']);
const ORTE=[HEIM,...G.TOWNS.map(o=>({id:o.id,name:o.name,x:o.x,y:o.y,r:o.r,reich:REICH.has(o.id)?1:0,o}))];
// Außenposten: [Ort, Art, Name, Gründer (vorhandene Figur oder neue), was er sagt]
const ART={bruch:{was:['stein',6,'kohle',2,'eisenerz',2],ware:['stein','kohle','kupfererz','eisenerz','spitzhacke'],such:'fels',nutz:'Waffen, Rüstungen und Werkzeug'},holz:{was:['holz',6,'harz',1],ware:['holz','stock','harz','axt','arrow'],such:'wald'},hof:{was:['wheat',5,'carrot',3],ware:['bread','carrot','wheat'],such:'acker'},kraut:{was:['faser',6,'potion',1],ware:['faser','potion','mpotion'],such:'moor'},rast:{was:['faser',4,'wasser',1],ware:['wasser','bread','fackel','potion'],such:'weg'},jagd:{was:['faser',3,'holz',3],ware:['arrow','holz','fackel'],such:'wald'}};
const POSTEN=[
 ['heim','bruch','Hildas Bruch','hilda','Kennst du den alten Steinbruch vor der Mauer? Kupfer, Eisen, Kohle, alles in einer Wand. Und ich lasse es mir hier karrenweise bringen! Ich will dorthin, mit der ganzen Esse. Aber ohne Runenstein überlebt da draußen keiner die erste Nacht. Nimm diesen hier und setz ihn am Steinbruch. Emmerich führt so lange die Schmiede in der Stadt.'],
 ['heim','hof','Jorgs Außenhof','jorg','Hinter den Mauern ist kein Platz für richtige Felder. Drei Beete, und schon steht wieder ein Haus im Weg. Draußen liegt gute Erde, so weit du schauen kannst. Den Rüben ist es egal, was nachts herumschleicht, aber mir nicht. Setz mir dort einen Runenstein, dann ziehe ich hinaus.'],
 ['frost','holz','Tannschlag',['Holzfällerin Runa','Runa',1],'Wir verheizen mehr, als wir schlagen. Im Tannenwald steht genug für hundert Winter, nur kommt von dort abends keiner zurück. Mit einem Runenstein ginge es.'],
 ['glut','bruch','Glutschacht',['Steigerin Alma','Alma',1],'Unter der Asche liegt eine Ader, so dick wie mein Arm. Ich habe sie gesehen. Ich brauche nur einen Runenstein und Leute, die keine Angst vor Hitze haben.'],
 ['moor','kraut','Krautinsel',['Kräutersammler Veit','Veit',0],'Die besten Kräuter wachsen da, wo keiner hingeht. Ich würde hingehen. Ich würde sogar dort wohnen. Mit einem Runenstein vor der Tür.'],
 ['wald','holz','Eichenschlag',['Zimmermann Hartwig','Hartwig',0],'Alle wollen Bretter. Eichenhain, Roffelheim, sogar die im Süden. Ein Lager draußen im Wald, und wir könnten alle beliefern. Setzt du uns einen Runenstein?'],
 ['nebel','holz','Nebelschlag',['Waldläufer Arvid','Arvid',0],'Im Nebel stehen die härtesten Stämme des Landes. Man findet sie nur nicht wieder. Ein Runenstein leuchtet. Verstehst du, was ich meine?'],
 ['sand','rast','Brunnenrast',['Karawanenführerin Dalia','Dalia',1],'Zwischen hier und dem nächsten Brunnen liegt ein ganzer Tag Sand. Ich will auf halbem Weg eine Rast bauen. Schatten, Wasser, ein Runenstein. Den Stein müsstest du setzen.'],
 ['fell','jagd','Fährtenlager',['Jäger Farun','Farun',0],'Hier drinnen riecht alles nach Rauch. Draußen laufen die Fährten, und ich komme jeden Tag zu spät. Setz uns einen Runenstein in den Wald, dann bleiben wir über Nacht.'],
 ['schild','bruch','Hornschacht',['Bergfrau Sigrun','Sigrun',1],'Der Berg gibt uns Silber, wenn wir höflich fragen. Bisher fragen wir nur bei Tag. Mit einem Runenstein am Hang könnten wir auch nachts bleiben.'],
 ['schwarz','holz','Schwarzmeiler',['Köhlerin Wibke','Wibke',1],'Kohle braucht Holz, und Holz braucht Platz. Auf den Stegen habe ich beides nicht. Im Wald schon. Da fehlt nur ein Stein, der nachts aufpasst.'],
 ['palm','rast','Palmrast',['Händler Yunus','Yunus',0],'Wer hier vorbeizieht, soll auch anhalten wollen. Ein kleiner Rastplatz draußen, mehr brauche ich nicht. Und einen Runenstein, sonst hält nur einmal jemand.'],
 ['dorn','kraut','Dornengarten',['Gärtnerin Malwine','Malwine',1],'Draußen wächst Zeug, das die Apotheker in Gold aufwiegen. Ich ziehe hin, sobald dort ein Runenstein steht. Keinen Tag früher.']];
const BAULEUTE={heim:['Bauleiter Ansgar','Ansgar',0],frost:['Zimmerin Solveig','Solveig',1],glut:['Maurer Egon','Egon',0],moor:['Baumeisterin Grete','Grete',1],wald:['Baumeister Tilo','Tilo',0],nebel:['Maurerin Ylva','Ylva',1],sand:['Baumeister Farid','Farid',0],fell:['Baumeisterin Kessa','Kessa',1],schild:['Steinmetzin Helga','Helga',1],schwarz:['Zimmermann Gero','Gero',0],rotf:['Zimmerin Fenja','Fenja',1],wurz:['Baumeister Borko','Borko',0],palm:['Lehmbauerin Samia','Samia',1],dorn:['Zimmermann Volkmar','Volkmar',0]};
// ---- Plätze suchen ----
// Gefundene Plätze je Welt, damit der Start schnell geht. Passt einer nach einer Kartenänderung nicht mehr, wird neu gesucht (G.siedNeu=1, dann Liste erneuern: JSON.stringify(G.siedPlaetze()))
const FEST=(/*FEST*/{"aldmark":{"heim":[893,1045],"frost":[591,371],"glut":[1242,561],"moor":[363,1110],"wald":[1612,1005],"nebel":[2101,1020],"sand":[1735,1826],"fell":[1823,1108],"schild":[891,229],"schwarz":[386,1762],"rotf":[1768,824],"wurz":[1489,1428],"heim_bruch":[984,1177],"heim_hof":[915,941],"frost_holz":[470,403],"glut_bruch":[1123,509],"moor_kraut":[278,1078],"wald_holz":[1631,882],"nebel_holz":[2022,958],"sand_rast":[1535,1731],"fell_jagd":[1906,1042],"schild_bruch":[830,208],"schwarz_holz":[203,1696]},"saharim":{"heim":[652,619],"frost":[319,224],"glut":[717,327],"moor":[141,663],"wald":[928,582],"nebel":[1188,575],"sand":[895,1001],"fell":[1017,701],"schild":[494,123],"schwarz":[240,985],"palm":[719,683],"heim_bruch":[534,650],"heim_hof":[480,589],"frost_holz":[234,239],"glut_bruch":[632,317],"moor_kraut":[199,572],"wald_holz":[928,484],"nebel_holz":[1137,523],"sand_rast":[860,955],"fell_jagd":[1122,758],"schild_bruch":[534,153],"schwarz_holz":[115,982],"palm_rast":[779,582]},"morhaven":{"heim":[734,602],"frost":[319,224],"glut":[726,240],"moor":[141,663],"wald":[868,546],"nebel":[1188,575],"sand":[985,1034],"fell":[1017,701],"schild":[494,123],"schwarz":[240,985],"dorn":[359,804],"heim_bruch":[536,743],"heim_hof":[394,568],"frost_holz":[234,239],"glut_bruch":[632,317],"moor_kraut":[199,572],"wald_holz":[968,549],"nebel_holz":[1182,463],"sand_rast":[880,975],"fell_jagd":[1122,758],"schild_bruch":[534,153],"schwarz_holz":[120,982],"dorn_kraut":[395,766]}}/*FEST*/)[G.WORLD]||{};G.siedPlaetze=()=>Object.fromEntries(SIED.map(S=>[S.id,[S.x,S.y]]));
const SIED=[],BEL=[];// BEL: belegte Kreise [x,y,r]
const hg=(x,y)=>G.hgt?G.hgt(x,y):0;
const scheibe=(x,y,r,f)=>{for(let b=-r;b<=r;b++)for(let a=-r;a<=r;a++)if(a*a+b*b<=r*r+r*.6&&f(x+a,y+b)===false)return false;return true;};
const weitWeg=(x,y,r)=>{if(x<r+16||y<r+16||x>G.WW-r-16||y>G.H-r-16)return false;if(G.cV(x,y)<(G.STADT||G.SEEH?G.RV:G.RV)+r+3)return false;for(const o of G.TOWNS)if(!o.plan&&!o.see&&Math.hypot(o.x-x,o.y-y)<o.r+r+2)return false;
 for(const b of G.BUILD)if(x+r+3>b.x&&x-r-3<b.x+b.w&&y+r+3>b.y&&y-r-4<b.y+b.h)return false;for(const [a,b,c] of BEL)if(Math.hypot(a-x,b-y)<c+r+4)return false;
 for(const L of [G.POI,G.OCH,G.WAYS])for(const o of L)if(Math.hypot(o.tx-x,o.ty-y)<r+(o.kind==='bruch'?8:5))return false;for(const o of [G.CAMP,G.RAUB,G.LEGION,G.BANDITS,G.CITADEL,G.HUNT,G.SCHWC,G.ASHVALE,G.LAIR,G.CRYPT,G.SUMMIT])if(o&&o.x!=null&&Math.hypot(o.x-x,o.y-y)<r+26)return false;
 for(const q of G.RUNES)if(Math.hypot(q.x-x,q.y-y)<r+(q.klein?9:3))return false;for(const e of G.KRAM)if(Math.abs(e.x-x)<r+2&&Math.abs(e.y-y)<r+2)return false;return true;};
const eben=(x,y,r)=>{let a=1e9,b=-1e9;for(let i=0;i<9;i++){const v=i?hg(x+Math.cos(i*.785)*r*.8,y+Math.sin(i*.785)*r*.8):hg(x,y);a=Math.min(a,v);b=Math.max(b,v);}return b-a;};
function zaehl(x,y,r,S){let n=0;for(let b=-r;b<=r;b+=2)for(let a=-r;a<=r;a+=2)if(S.has(at(x+a,y+b)))n++;return n;}
const RES={fels:new Set([t.ROCK,t.CLIFF]),wald:new Set([t.TREE]),acker:new Set([t.GRASS,t.GRASS2,t.DIRT,t.FLOWER]),moor:new Set([t.SWAMP,t.MUSH,t.HERBS,t.DGRASS]),weg:new Set([t.PATH])};
let ERR=null;const erreicht=(x,y)=>{if(!ERR){ERR=new Uint8Array(W*G.H);const w=G.WAYS[0],q=[K(w.tx,w.ty+1)],ok=k=>{const v=M[k];return v===t.TREE||v===t.DEAD||!G.isSolidT(v);};ERR[q[0]]=1;for(let i=0;i<q.length;i++)for(const d of [1,-1,W,-W]){const k=q[i]+d;if(k<0||k>=ERR.length||ERR[k]||k%W>=G.WW||!ok(k))continue;ERR[k]=1;q.push(k);}}return ERR[K(x,y)];};
function platz(o,r,art,such){let best=null,bw=-1e9;const d0=o.r+r+2,d1=art==='vor'?o.r+r+(o.id==='schild'?60:26):o.r+r+75,S=art==='vor'?3:5,nur=G.QUARRY&&o===HEIM&&such==='fels'?G.QUARRY:null;
 const x0=nur?nur.tx-r-16:o.x-d1,x1=nur?nur.tx+r+16:o.x+d1,y0=nur?nur.ty-r-16:o.y-d1,y1=nur?nur.ty+r+16:o.y+d1;
 for(let y=y0;y<=y1;y+=nur?2:S)for(let x=x0;x<=x1;x+=nur?2:S){const d=Math.hypot(x-o.x,y-o.y);if(!nur&&(d>d1||d<(o.o&&(o.o.plan||o.o.see)?r+8:d0)))continue;if(nur&&Math.hypot(x-nur.tx,y-nur.ty)<r+8)continue;if(!NATUR.has(at(x,y))&&!WEG.has(at(x,y)))continue;let n=0;if(!weitWeg(x,y,r)||!erreicht(x,y)||art==='post'&&!nur&&BEL.some(([a,b,c])=>Math.hypot(a-x,b-y)<c+r+24)||!scheibe(x,y,r+1,(a,b)=>{const q=at(a,b);if(q===t.PATH){n++;return true;}return (NATUR.has(q)||q===t.CLIFF&&G.biome(a,b)==='peaks')&&!G.townAt0(a,b);}))continue;const e=eben(x,y,r);if(e>(G.biome(x,y)==='peaks'?6.5:2.6))continue;
  let w=-e*5+h2(x,y,77)*3;if(art==='vor')w+=Math.min(n,14)*.9-(d-o.r)*.5;else if(nur)w-=Math.hypot(x-nur.tx,y-nur.ty)*1.5;else w+=zaehl(x,y,r+12,RES[such])*(such==='acker'?.12:such==='weg'?.5:.16)+Math.min(n,8)*.3-Math.max(0,d-o.r-50)*.12-(d-o.r<34?14:0);
  if(w>bw){bw=w;best=[x,y];}}
 return best;}
G.townAt0=(x,y)=>G.TOWNS.some(o=>o.plan?o.plan.tief(x-o.x,y-o.y)>-3:o.see?G.SEE&&Math.hypot(x-o.x,y-o.y)<o.r+10&&G.SEE.tief&&G.SEE.tief(x-o.x+.5,y-o.y+.5)<6:Math.hypot(x-o.x,y-o.y)<o.r+2);
// ---- Aus einem Platz wird ein Grundriss: Weg, Häuser, Ring ----
const RI=[[1,0],[0,1],[-1,0],[0,-1]],DACH=['#7a4a2a','#6a5a3a','#8a5a2a','#5a4a3a','#7a3a2a'];
function stil(o){const B=G.BUILD.filter(b=>!b.wild&&b.door&&b.kind==='house'&&Math.hypot(b.x-o.x,b.y-o.y)<o.r+6),b=B.find(b=>!b.haus&&!b.brand&&!b.player)||{},s={};for(const k of ['snow','fell','flat','oase','sah','stone','mor'])if(b[k])s[k]=b[k];if(b.stilt)s.stroh=1;const R=B.map(b=>b.roof).filter(Boolean);return{s,R:R.length?R:DACH};}
function anlegen(o,art,typ,name,r,n,hoch){const id=art==='vor'?o.id:o.id+'_'+typ,fp=FEST[id],p=fp&&weitWeg(fp[0],fp[1],r-1)&&scheibe(fp[0],fp[1],r,(a,b)=>at(a,b)!==t.WATER&&at(a,b)!==t.HOUSE)?fp:platz(o,r,art,typ&&ART[typ].such);if(!p)return null;if(p!==fp)G.siedNeu=1;const [cx,cy]=p,S={id,o,art,typ,name,x:cx,y:cy,r,bl:[],ring:[],weg:[],feld:[],ur:new Map(),i:SIED.length};BEL.push([cx,cy,r]);
 const rad=a=>r*(.9+.07*Math.sin(a*2+cx)+.05*Math.sin(a*3+cy)+.04*Math.sin(a*5+cx*3)),drin=(x,y)=>Math.hypot(x-cx,y-cy)<=rad(Math.atan2(y-cy,x-cx)),weg=new Set(),L=[];
 for(let y=cy-r-1;y<=cy+r+1;y++)for(let x=cx-r-1;x<=cx+r+1;x++)if(drin(x,y)){L.push([x,y]);if(at(x,y)===t.PATH)weg.add(K(x,y));}
 for(let b=-2;b<=2;b++)for(let a=-2;a<=2;a++)if(a*a+b*b<6)weg.add(K(cx+a,cy+b));
 // Weg nach draußen: bis zur nächsten Straße, sonst Richtung Ort
 const H=new Set(),such=(sx,sy,ziel,max,frei)=>{const von=new Map([[K(sx,sy),-1]]),Q=[[sx,sy]];for(let i=0;i<Q.length&&i<max;i++){const [x,y]=Q[i];if(ziel(x,y)){const l=[];let k=K(x,y);while(k!==-1){l.push(k);k=von.get(k);}return l;}const dr=Math.floor(h2(x>>2,y>>2,12)*4);for(let j=0;j<4;j++){const [a,b]=RI[j+dr&3],k=K(x+a,y+b);if(von.has(k)||H.has(k)||!frei(x+a,y+b))continue;von.set(k,K(x,y));Q.push([x+a,y+b]);}}return null;};
 const A=such(cx,cy,(x,y)=>!(Math.abs(x-cx)<3&&Math.abs(y-cy)<3)&&WEG.has(at(x,y)),26000,(x,y)=>{const q=at(x,y);return (FREI.has(q)||q===t.TREE||q===t.DEAD||q===t.MUSH||q===t.CACTUS||q===t.BONES||q===t.HERBS||WEG.has(q))&&!BEL.some(([a,b,c])=>(a!==cx||b!==cy)&&Math.hypot(a-x,b-y)<c+1);});
 if(A)for(const k of A){weg.add(k);const x=k%W,y=(k-x)/W;if(!WEG.has(M[k]))S.weg.push([x,y]);if(drin(x,y)&&!WEG.has(M[k+1]))weg.add(k+1);}
 const ohneTor=!A;
 // Häuser: Tür nach Süden, davor zwei Felder frei, so nah wie möglich am Weg
 const ST=stil(o),besetzt=new Set(),frei0=art==='post'?4:2.6;
 for(let i=0;i<n;i++){const w=hoch?4+Math.floor(h2(cx,i,5)*3):4+Math.floor(h2(cx,i,5)*2),h=hoch?5:art==='post'&&!i?4:3+Math.floor(h2(cy,i,6)*2);let b=null,bw=1e9;
  for(const [x,y] of L){let ok=true;for(let v=0;v<=h+1&&ok;v++)for(let u=0;u<w&&ok;u++){const X=x+u,Y=y+v,k=K(X,Y),innen=u>=0&&u<w&&v>=0&&v<h;if(Math.hypot(X-cx,Y-cy)>rad(Math.atan2(Y-cy,X-cx))-(v<h?2.1:1.2)||besetzt.has(k)||innen&&(weg.has(k)||Math.hypot(X-cx,Y-cy)<frei0))ok=false;}
   if(!ok)continue;const tx=x+Math.floor(w/2),ty=y+h;let d=1e9;for(let v=0;v<7;v++)for(let u=-6;u<=6;u++)if(weg.has(K(tx+u,ty+v)))d=Math.min(d,Math.abs(u)+Math.abs(v-1));const q=Math.min(d,12)*1.2+Math.hypot(tx-cx,ty-cy)*.35+h2(x,y,i+9)*2.5;if(q<bw){bw=q;b={x,y,w,h};}}
  if(!b)break;for(let v=0;v<b.h;v++)for(let u=0;u<b.w;u++)H.add(K(b.x+u,b.y+v));for(let v=-1;v<=b.h+1;v++)for(let u=-1;u<=b.w;u++)besetzt.add(K(b.x+u,b.y+v));
  const e=Object.assign({id:'w_'+id+'_'+i,kind:ST.s.stroh?'hut':'house',kulisse:1,status:1,wt:S,brand:3,ab:i+1+(h2(cx,cy,i+40)-.5)*.5,x:b.x,y:b.y,w:b.w,h:b.h,hoch:hoch&&!ST.s.flat?2:0,giebel:b.w<6&&h2(b.x,b.y,2)<.6?1:0,roof:ST.R[Math.floor(h2(b.x,b.y,8)*ST.R.length)],door:{tx:b.x+Math.floor(b.w/2),ty:b.y+b.h-1}},ST.s);{const bi=G.biome(b.x,b.y);if(bi==='winter'||bi==='peaks')e.snow=1;else delete e.snow;}
  if(art==='post'&&!i){e.chimney=1;e.name=name;e.sign={bruch:'⚒',holz:'🪓',hof:'🌾',kraut:'🌿',rast:'⛺',jagd:'🏹'}[typ];}S.bl.push(e);}
 // Stichwege von den Türen zum Weg
 for(const b of S.bl){const l=such(b.door.tx,b.y+b.h,(x,y)=>weg.has(K(x,y)),900,(x,y)=>drin(x,y)&&!H.has(K(x,y)));b.pfad=[];if(l)for(const k of l)if(!WEG.has(M[k])){b.pfad.push(k);weg.add(k);}}
 // Ring mit Toren, wo ein Weg hinausführt
 const rand=L.filter(([x,y])=>{for(let b=-1;b<=1;b++)for(let a=-1;a<=1;a++)if(!drin(x+a,y+b))return true;return false;}),tor=([x,y])=>{for(let b=-1;b<=1;b++)for(let a=-1;a<=1;a++)if(weg.has(K(x+a,y+b)))return true;return ohneTor&&(Math.abs(x-cx)<2||Math.abs(y-cy)<2);};
 S.ring=rand.filter(q=>!tor(q)&&!H.has(K(q[0],q[1])));S.L=L;
 // Außenhof: große Felder neben dem Ring
 if(typ==='hof')for(const [a,b,w,h] of [[r+3,-9,15,8],[r+3,1,15,8],[-r-18,-9,15,8],[-r-18,1,15,8],[-8,r+3,16,8],[-8,-r-11,16,8]]){if(S.feld.length>=3)break;let ok=true;for(let v=-1;v<=h&&ok;v++)for(let u=-1;u<=w&&ok;u++)if(!NATUR.has(at(cx+a+u,cy+b+v))||weg.has(K(cx+a+u,cy+b+v)))ok=false;if(ok&&weitWeg(cx+a+(w>>1),cy+b+4,0))S.feld.push([cx+a,cy+b,w,h]);}
 for(const [x,y] of L)S.ur.set(K(x,y),WEG.has(at(x,y))?at(x,y):FREI.has(at(x,y))?at(x,y):grund(x,y));for(const [x,y] of S.weg)if(!S.ur.has(K(x,y)))S.ur.set(K(x,y),FREI.has(at(x,y))?at(x,y):grund(x,y));
 for(const [x,y,w,h] of S.feld)for(let v=0;v<h;v++)for(let u=0;u<w;u++)S.ur.set(K(x+u,y+v),grund(x+u,y+v));
 // Rohstoffe der Gegend bestimmen Tempo und Bauart
 const hz=zaehl(o.x,o.y,o.r+50,RES.wald),st=zaehl(o.x,o.y,o.r+50,RES.fels);S.res={holz:hz,stein:st};S.tempo=(o.reich?1:.6)*(.8+.45*Math.min(1,(hz+st*1.5)/(o.reich?2500:1400)));S.mauer=art==='vor'?(o.reich&&o.id!=='fell'||o.o&&o.o.wall==='stone'||st>hz?1:0):0;S.r2=G.STADT&&o===HEIM?1:0;
 for(const b of S.bl)G.BUILD.push(b);SIED.push(S);return S;}
for(const o of ORTE)anlegen(o,'vor',null,o.name,o.reich?18:13,o.reich?12:6,o.reich);
const von=(id,w)=>{const n=G.npcById(id),s=n?n.short:'Berit';return s+(/[sxzß]$/.test(s)?'’ ':'s ')+w;};
for(let [oid,typ,name,wer,text] of POSTEN){const o=ORTE.find(q=>q.id===oid);if(!o)continue;
 if(wer==='jorg')name=von('jorg','Außenhof');if(wer==='hilda'){if(G.npcById('bw_emmerich'))name=von('hilda','Bruch');else{/* ohne Lehrling bleibt die Schmiede in der Stadt besetzt, ein anderer zieht hinaus */name='Alter Bruch';wer=['Steinbrecher Wolfram','Wolfram',0];text='Kennst du den alten Steinbruch vor der Mauer? Kupfer, Eisen, Kohle, alles in einer Wand. Und jeden Abend müssen wir wieder hinein, weil es draußen keine Nacht gibt, die man überlebt. Mit einem Runenstein am Bruch würde ich dort wohnen. Setzt du ihn mir?';}}const S=anlegen(o,'post',typ,name,13,6,0);if(S){S.wer=wer;S.text=text;}}
G.SIEDLUNGEN=SIED;G.siedMs=performance.now()-t00;const SI=id=>SIED.find(S=>S.id===id);
// ---- Stand ----
const P_=()=>G.P,bau=S=>{const P=G.P,B=P.bau||(P.bau={});return B[S.id]||(B[S.id]={});},tag=()=>(G.P.dayT||0)/TAG;
const merk=(S,was)=>{const B=G.P.bau;(B.log||(B.log=[])).push([Math.floor(tag()),S.id,was]);};
function punkte(S){const B=bau(S),g=G.fortschritt(),N=S.bl.length,d=tag(),seit=(x,n)=>x==null?0:n*Math.min(1,(d-x)/1.2);
 if(S.art==='vor')return g*N*.62*S.tempo+Math.min(1,d*.03)*S.tempo+Math.min(2.5,(B.n||0)*.4)+seit(B.h,S.o.reich?3.5:2);
 if(B.g==null)return g>=.6?(g-.6)*2.5*3*S.tempo:0;// nach langer Zeit wagt sich auch ohne Hilfe jemand hinaus
 // erst nur Zelte, das erste Haus kommt mit dem Holz oder nach vielen Tagen von selbst
 return Math.min(2,Math.max(0,d-B.g-4)*.12)+(B.h!=null?1.2+g*1.5*S.tempo+Math.min(1,(d-B.h)*.06):0)*Math.min(1,(d-(B.h||0))/1.2)+seit(B.h,1.2)+seit(B.m,2);}
const da=S=>S.art==='vor'||bau(S).g!=null||G.fortschritt()>=.6;
// 0 nichts, 1 Palisade, 2 Mauer; .5 = halb fertig
const wall=S=>{const B=bau(S),d=tag(),g=G.fortschritt(),ab=(x,v)=>x==null?0:d-x>=1?v:v-.5;if(S.art==='vor')return Math.max(ab(B.m,1),S.o.reich&&g>=.85?1:0)*1;if(!da(S))return 0;return B.m!=null?(d-B.m>=1?2:1.5):B.h!=null?ab(B.h,1):0;};
const stufe=b=>{const p=b.wt.p||0;return !da(b.wt)?0:p>=b.ab?2:p>=b.ab-.7?1:0;};
const _bs=G.brandStufe;G.brandStufe=b=>b.wt?b._st||0:_bs(b);
// 1 Lager, 2 Siedlung mit Palisade, 3 befestigt
const rang=S=>!da(S)?0:bau(S).m!=null&&wall(S)>=2?3:bau(S).h!=null&&wall(S)>=1?2:1;G.siedlungRang=id=>{const S=SI(id);return S?rang(S):0;};
// ---- In die Welt setzen ----
for(const S of SIED){S.rune={x:S.x,y:S.y,n:S.name,r:S.art==='post'?7:0,klein:1};S.way={id:'w_'+S.id,name:S.name,tx:S.x+2,ty:S.y-2,wild:1};}
const feuer=(S,an)=>{for(const L of [G.FEUER,G.FEUER2])if(L){const i=L.findIndex(f=>f.sied===S.id);if(i>=0)L.splice(i,1);if(an){const f=[S.x-2,S.y+2];f.sied=S.id;L.push(f);}}};
function soll(S){const N=new Map(),D=da(S),put=(x,y,v)=>N.set(K(x,y),v),w=wall(S),B=S.bl;
 const tret=(x,y,p)=>{const k=K(x,y);if(S.ur.has(k)&&!WEG.has(S.ur.get(k))&&h2(x,y,91)<p)N.set(k,t.DIRT);};if(G.biome(S.x,S.y)!=='desert'&&G.biome(S.x,S.y)!=='winter'){for(const b of B)if(b._st)for(let v=-1;v<=b.h+1;v++)for(let u=-1;u<=b.w;u++)tret(b.x+u,b.y+v,v>=b.h?.95:.7);if(D&&(S.art==='post'||B.some(b=>b._st)))for(let v=-4;v<=4;v++)for(let u=-4;u<=4;u++)if(u*u+v*v<17)tret(S.x+u,S.y+v,.85);}
 if(S.art==='post'&&D||S.art==='vor'&&B.some(b=>b._st))for(const [x,y] of S.weg)put(x,y,t.PATH);
 for(const b of B)if(b._st){for(const k of b.pfad||[])N.set(k,t.PATH);for(let v=0;v<b.h;v++)for(let u=0;u<b.w;u++)put(b.x+u,b.y+v,t.HOUSE);}
 if(S.art==='post'&&D){put(S.x-2,S.y+2,t.FIRE);if(!B[0]||B[0]._st<2)put(S.x-3,S.y-1,t.TENT);if(B[1]&&B[1]._st<2)put(S.x+3,S.y+1,t.TENT);if(rang(S)>=2)put(S.way.tx,S.way.ty,t.WAYSTONE);}
 if(S.art==='vor'&&B.filter(b=>b._st===2).length>=3)put(S.x,S.y,t.WELL);
 if(w>0){const T_=S.art==='post'?(w>=2?t.CWALL:t.WALL):S.mauer?t.CWALL:t.WALL,halb=w%1>0;S.ring.forEach(([x,y],i)=>{const a=(Math.atan2(y-S.y,x-S.x)+Math.PI)/6.2832;if(halb&&a>.5){if(w>1)put(x,y,t.WALL);return;}put(x,y,T_);});}
 for(const [x,y,ww,h] of S.feld)if(D)for(let v=0;v<h;v++)for(let u=0;u<ww;u++)put(x+u,y+v,(B[0]&&B[0]._st===2&&(u%5!==4))?t.CROP:t.FIELD);
 return N;}
function zeig(S,voll){const P=G.P;S.p=punkte(S);const neu=S.bl.map(stufe),px=P.x/T,py=P.y/T;
 if(!voll&&!G.room)for(let i=0;i<neu.length;i++){const b=S.bl[i];if(neu[i]&&!b._st&&px>b.x-1.2&&px<b.x+b.w+1.2&&py>b.y-1.2&&py<b.y+b.h+1.2)neu[i]=0;}// nie auf den Helden bauen
 const w=wall(S),sig=neu.join('')+w+rang(S)+(da(S)?1:0);if(!voll&&sig===S.sig)return 0;
 if(!voll&&w!==S.w&&!G.room&&S.ring.some(([x,y])=>Math.abs(x+.5-px)<1.3&&Math.abs(y+.5-py)<1.3))return 0;
 const fertig=S.sig&&!voll?neu.filter((v,i)=>v===2&&S.bl[i]._st<2).length:0;S.sig=sig;S.w=w;S.bl.forEach((b,i)=>b._st=neu[i]);const N=soll(S);
 let x0=1e9,y0=1e9,x1=-1,y1=-1;for(const [k,u] of S.ur){const v=N.has(k)?N.get(k):u;if(M[k]!==v){M[k]=v;const x=k%W,y=(k-x)/W;G.dirtyTile(x,y);x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y);}}
 if(x1>=0&&G.R3D&&G.R3D.bodenNeu)try{G.R3D.bodenNeu(x0,y0,x1,y1);}catch(e){}
 const ri=G.RUNES.indexOf(S.rune),ra=S.art==='post'&&da(S)||S.art==='vor'&&w>=1;S.rune.r=S.art==='post'?(rang(S)>=2?S.r+1:7):S.r;if(S.art==='vor'){S.rune.x=S.x-2;S.rune.y=S.y-1;}
 if(ra&&ri<0)G.RUNES.push(S.rune);if(!ra&&ri>=0)G.RUNES.splice(ri,1);G.VDS[K(S.rune.x,S.rune.y)]=ra?1:0;
 const wi=G.WAYS.indexOf(S.way),wa=S.art==='post'&&rang(S)>=2;if(wa&&wi<0)G.WAYS.push(S.way);if(!wa&&wi>=0)G.WAYS.splice(wi,1);if(S.art==='post')feuer(S,da(S));return fertig;}
function alle(voll){if(!G.P)return;const L=[];for(const S of SIED)if(zeig(S,voll)&&!L.includes(S.name))L.push(S.name);
 if(L.length)G.toast(`🔨 Neu gebaut in ${L.length<3?L.join(' und '):L.slice(0,2).join(', ')+` und ${L.length-2} weiteren Orten`}.`,'#d8b070');
 if(voll&&!G.room){const P=G.P;let x=Math.floor(P.x/T),y=Math.floor(P.y/T);if(!G.walkTile(x,y)&&SIED.some(S=>Math.hypot(S.x-x,S.y-y)<S.r+2)){for(let r=1;r<20;r++)for(let k=0;k<24;k++){const a=x+Math.round(Math.cos(k*.2618)*r),b=y+Math.round(Math.sin(k*.2618)*r);if(G.walkTile(a,b)){P.x=(a+.5)*T;P.y=(b+.5)*T;return;}}}}}
G.wachsen=alle;let uhr=0;
// ---- Leute: Bauleitung je Vorstadt, Gründer je Außenposten, Siedler ----
const HAUT=['#f0d0b0','#e0b890','#e8b88a'],HAAR=['#5a3a1a','#2a1a10','#a8743a','#8a8a8a','#c9a227','#7a3a1a'];
function person(id,name,short,w,o,x,y,greet,persona,nr){const L=o.id==='sand'||o.id==='palm',f=o.id==='fell'||o.id==='rotf'||o.id==='wurz',c=HAAR[nr%6],look={body:['#6a5238','#4a5a42','#7a5030','#4f4a58'][nr%4],skin:L?'#c68642':HAUT[nr%3],hair:c,dress:0,fem:w?1:0,beard:!w&&nr%2?c:null};
 if(f){const a=['wolf','fox','cat','dog'][nr%4];look.ears=look.tail=a;look.fur=look.hair;look.beard=null;if(G.fellHaar)G.fellHaar(look,w?'hime,lang':'messy');}
 const n={id,name,short,abs:1,hidden:1,tx:x,ty:y,look,folk:f?1:0,persona,greet,wb:1};n.x=n.hx=(x+.5)*T;n.y=n.hy=(y+.5)*T;n.fx=0;n.fy=1;n.wt=n.vx=n.vy=n.anim=0;n._house=null;G.NPCS.push(n);return n;}
const frei=(S,x,y)=>{for(let r=0;r<6;r++)for(let k=0;k<16;k++){const a=x+Math.round(Math.cos(k*.3927)*r),b=y+Math.round(Math.sin(k*.3927)*r);if(S.ur.has(K(a,b))&&!S.bl.some(h=>a>=h.x-0&&a<h.x+h.w&&b>=h.y&&b<h.y+h.h)&&!S.ring.some(q=>q[0]===a&&q[1]===b)&&!(a===S.x&&b===S.y)&&!(a===S.x-2&&(b===S.y-1||b===S.y+2)))return[a,b];}return[x,y];};
const PLATZ=new Map();// Figur → {S, x, y, act}
let nr=0;for(const S of SIED){nr++;const o=S.o;
 if(S.art==='vor'){const q=frei(S,S.x+2,S.y+2),b=BAULEUTE[o.id]||['Baumeister Kurt','Kurt',0];S.leit=person('wb_'+o.id,b[0],b[1],b[2],o,q[0],q[1],['Hier wird gebaut. Gestern war das noch Wiese.','Vorsicht, frischer Mörtel.','Jeden Tag kommen Leute, die hier wohnen wollen.'],`Leitet den Ausbau von ${o.name}. Redet am liebsten über Balken, Steine und Wetter.`,nr*3+1);PLATZ.set(S.leit,{S,x:q[0],y:q[1],act:'hammer'});}
 else{const V=SI(o.id);if(typeof S.wer==='string')S.chef=G.npcById(S.wer);if(!S.chef){if(typeof S.wer==='string')S.wer=['Siedlerin Berit','Berit',1];const h=V?frei(V,V.x-3,V.y+3):frei(S,S.x+4,S.y);S.chef=person('wp_'+S.id,S.wer[0],S.wer[1],S.wer[2],o,h[0],h[1],['Da draußen ist Platz. Hier drinnen nur Nachbarn.','Ich habe schon gepackt.','Mut ist, wenn man trotzdem hingeht.'],`Will bei ${o.name} eine neue Siedlung gründen: ${S.name}.`,nr*3+2);}
  const q=frei(S,S.x+1,S.y+2);S.chefPl=q;}
 // zwei Siedler ziehen ein, sobald genug Häuser stehen
 for(let i=0;i<2;i++){const w=(nr+i)%2,q=frei(S,S.x+(i?4:-4),S.y+(i?-3:4)),N=w?['Alma','Birte','Cilly','Dora','Elke','Frieda','Gesa','Heide','Inga','Jette','Karla','Lene','Merle','Nele','Ortrun','Paula','Ronja','Silke','Tilda','Ute','Vera','Wilke','Xenia','Zita']:['Arne','Bero','Carsten','Detlev','Eike','Falko','Gerd','Hanno','Ivo','Jasper','Kaspar','Lars','Malte','Nils','Ole','Piet','Quirin','Rolf','Sönke','Till','Udo','Veit','Wolf','Zeno'],nm=N[nr*2%24+i>23?0:(nr*2+i)%24],n=person('ws_'+S.id+'_'+i,(w?'Siedlerin ':'Siedler ')+nm,nm,w,o,q[0],q[1],i?['Unser Dach ist noch nicht dicht, aber es ist unser Dach.','Früher habe ich zur Miete gewohnt. Nie wieder.']:['Wir sind erst seit ein paar Tagen hier.','Riechst du das? Frisches Holz.'],`Ist gerade erst nach ${S.name} gezogen.`,nr*5+i*2);n.vis=()=>S.bl.filter(b=>b._st===2).length>(i?3:0);PLATZ.set(n,{S,x:q[0],y:q[1],act:i?'hoe':null});}}
// Wer umzieht: am Tag draußen im Außenposten. Braucht die Geschichte die Figur, bleibt sie zu Hause
const gebraucht=n=>{const s=G.curStep&&G.curStep(),q=G.P.q||{};return !!s&&[s.giver,s.turnin,s.npc].includes(n.id)||n.id==='hilda'&&q.wolves==='active';};
const ZUG=new Map();for(const S of SIED)if(S.chef)ZUG.set(S.chef,S);
const hin=(n,x,y)=>{n.loc=null;n.lie=n.posed=n.sit=0;n.path=[];n.act=n.ract=null;n.x=(x+.5)*T;n.y=(y+.5)*T;n._n0=n._e=null;};
const zieht=n=>{const S=ZUG.get(n);return S&&bau(S).g!=null&&tag()-bau(S).g>.15&&!gebraucht(n)?S:null;};
const rt=G.routine;G.routine=(n,dt,dn)=>{const S=ZUG.get(n);if(S&&G.P){const z=zieht(n),P=G.P;
  if(!!z!==!!n._zug&&dn>T*40){if(z){if(dn>1e8||Math.hypot(P.x/T-S.x,P.y/T-S.y)>40){hin(n,...S.chefPl);n._zug=1;}}else{n._zug=0;n.x=n.hx;n.y=n.hy;n.loc=null;n._n0=n._e=null;}}
  if(n._zug)return steh(n,dt,dn,'hammer');if(!n.wb)return rt(n,dt,dn);return steh(n,dt,dn,null);}
 const q=PLATZ.get(n);return q?steh(n,dt,dn,q.act):rt(n,dt,dn);};
function steh(n,dt,dn,act){n.moving=false;const d=G.dayInfo().t,nacht=d>470||d<15;if(G.ui&&G.ui.dlgNpc===n||nacht||!act||dn<90){n.act=null;return true;}n.act=act;n.actT=(n.actT||0)+dt;if(n.actT>1){n.actT=0;if(dn<300)for(let i=0;i<3;i++)G.parts.push({x:n.x+n.fx*14,y:n.y+n.fy*14+6,z:6,vx:Math.random()*70-35,vy:Math.random()*40-35,life:.4,c:'#c9a468'});}return true;}
const leute=()=>{for(const n of ZUG.keys()){n._zug=0;if(G.P)G.routine(n,0,1e9);}};
for(const k of ['load','newGame']){const a=G[k];G[k]=function(...x){const r=a.apply(this,x);if(k==='newGame'||r){alle(1);leute();}return r;};}
// Nach gefällten und neu gewachsenen Bäumen alles noch einmal hinsetzen
{const a=G.applyTrees;if(a)G.applyTrees=r=>{a(r);if(r&&G.P)alle(1);};}
const u0=G.update;G.update=function(dt){u0(dt);uhr-=dt;if(uhr<=0&&G.P&&!G.P.dead){uhr=2;alle(0);}};
// ---- Aufträge (laufen über G.SQ, also mit Questbuch, Markierung und Spielstand) ----
const wo=(S,von)=>{const a=Math.atan2(S.y-von.y,S.x-von.x);return['Osten','Südosten','Süden','Südwesten','Westen','Nordwesten','Norden','Nordosten'][(Math.round(a/(Math.PI/4))+8)%8];};
const fertig=k=>{const s=G.P.side&&G.P.side[k];return !!s&&s.st==='done';},hilf=(S,f,was)=>()=>{bau(S)[f]=tag();merk(S,was);if(S.o.o&&G.realmOfTown){const r=G.realmOfTown(S.o.o);if(r)G.repAdd(r,4,'weil du beim Aufbau hilfst');}S.sig='';uhr=.5;G.toast('🔨 Das Material ist da. Morgen sieht man schon etwas davon.','#d8b070',true);};
G.STACK.gruendstein={name:'Runenstein für eine neue Siedlung',type:'quest',ic:'🜂',desc:'Schwer, warm und ein wenig lebendig. Setz ihn an der markierten Stelle in den Boden, dann kann dort jemand wohnen.',sell:0,qitem:0};
for(const S of SIED){const o=S.o,z=S.o===HEIM?5:Math.max(4,Math.min(60,(G.zoneLevel?G.zoneLevel(S.x,S.y):10)-2)),rw=(g,s)=>({gold:g+z*5,stack:s});
 if(S.art==='vor'){const n=S.leit.id,pal=!S.mauer,N=o.reich?16:10;
  SQ['wb_'+S.id+'_h']={npc:n,n:`Balken für ${o.name}`,lv:z+1,bring:'holz',cnt:N,hint:'Bäume fällen',give:`${o.name} platzt aus allen Nähten. Hier vor ${o.reich?'der Mauer':'dem Ort'} sollen neue Häuser stehen, aber mir fehlt Holz. Bring mir ${N} Stück, dann stehen bald mehr Dächer als Zelte da.`,done:'Das reicht für den Anfang und für ein bisschen mehr. Schau in ein, zwei Tagen wieder vorbei, du wirst den Platz nicht wiedererkennen.',rw:rw(40,['bread',3]),fin:hilf(S,'h','holz')};
  SQ['wb_'+S.id+'_m']={npc:n,n:pal?`Palisade für ${o.name}`:`Steine für die Vormauer von ${o.name}`,lv:z+2,req:()=>fertig('wb_'+S.id+'_h'),bring:pal?'holz':'stein',cnt:N+4,hint:pal?'Bäume fällen':'mit der Spitzhacke aus Felsen schlagen',give:pal?`Die Häuser stehen, aber nachts schläft hier keiner. Mit ${N+4} guten Stämmen ziehe ich eine Palisade um alles herum.`:`Die neuen Häuser stehen schutzlos vor ${o.name}. Ich will eine Vormauer, rundherum, mit Toren. Dafür brauche ich ${N+4} Steine.`,done:pal?'Zugespitzt, eingegraben, fertig. Und ein Runenstein kommt auch noch hinein. Heute Nacht schlafen sie.':'Gute Steine, gerade Kanten. Die Mauer steht morgen, und dann kommt ein Runenstein in die Mitte.',rw:rw(70,['potion',2]),fin:hilf(S,'m','ring')};}
 else{const n=S.chef.id,a='wp_'+S.id,ri=wo(S,o);
  SQ[a+'_g']={npc:n,n:`Ein Runenstein für ${S.name}`,lv:z,req:()=>n!=='hilda'||G.P.q.wolves==='done'||G.P.level>=12,kill:'gruendstein',cnt:1,wsetz:S,give:S.text+` (Die Stelle liegt im ${ri} von ${o.name}.)`,done:'Er steht. Ich habe ihn von hier aus leuchten sehen. Dann packe ich jetzt.',rw:rw(50,['potion',1]),fin:()=>{}};
  SQ[a+'_h']={npc:n,n:`${S.name}: ein Dach statt Zelt`,lv:z+1,req:()=>fertig(a+'_g'),bring:'holz',cnt:12,hint:'Bäume fällen',give:'Der Stein hält die Viecher fern, aber im Zelt friert mir nachts der Löffel am Topf fest. Zwölf Holz für ein richtiges Haus und eine Palisade. Dann kommen auch andere nach.',done:'Zwölf, genau richtig. Zuerst das Dach, dann die Palisade. Komm bald wieder, dann hast du hier auch einen Platz zum Schlafen.',rw:rw(60,['bread',4]),fin:hilf(S,'h','holz')};
  SQ[a+'_m']={npc:n,n:`${S.name}: eine richtige Mauer`,lv:z+3,req:()=>fertig(a+'_h'),bring:'stein',cnt:20,hint:'mit der Spitzhacke aus Felsen schlagen',give:`Holz brennt, und wir haben alle gesehen, was brennen heißt. ${S.name} soll bleiben. Zwanzig Steine, und die Palisade wird eine Mauer.`,done:'Jetzt kann kommen, was will. Na ja, fast. Was wir hier holen, bekommst du ab heute billiger, und ein Anteil liegt immer für dich bereit.',rw:rw(120,['potion2',2]),fin:hilf(S,'m','mauer')};}}
const setzS=()=>{const P=G.P;if(!P||!P.side)return null;for(const S of SIED){if(S.art!=='post')continue;const s=P.side['wp_'+S.id+'_g'];if(s&&s.st==='active'&&!s.c)return S;}return null;};
const offen=()=>SIED.filter(S=>{const s=S.art==='post'&&G.P.side&&G.P.side['wp_'+S.id+'_g'];return s&&s.st==='active'&&!s.c;});
{const q=G.questLog;G.questLog=function(){const o=q.apply(this,arguments);for(const e of o.side){const k=e.k&&SQ[e.k];if(k&&k.wsetz){const S=k.wsetz,s=G.P.side[e.k];if(!s.c){e.t='Setz den Runenstein an die markierte Stelle';e.to={x:(S.x+.5)*T,y:(S.y+.5)*T};e.art='weg';}else e.t=`Der Runenstein steht – zurück zu ${S.chef.short}`;}}return o;};}
const nah=S=>Math.hypot((S.x+.5)*T-G.P.x,(S.y+.5)*T-G.P.y);
{const _t=G.extraTarget;G.extraTarget=(b,d)=>{const r=_t(b,d);if(G.room)return r;for(const S of offen())if(nah(S)<90&&(!r||r.k==='soil'||r.k==='fund'||r.k==='tree'))return{k:'wsetz',S};return r;};
 const _p=G.extraPos;G.extraPos=q=>q.k==='wsetz'?{x:(q.S.x+.5)*T,y:(q.S.y+.5)*T}:_p(q);const _l=G.extraLabel;G.extraLabel=q=>q.k==='wsetz'?['🜂','Runenstein setzen']:_l(q);
 const _a=G.extraAct;G.extraAct=q=>{if(q.k!=='wsetz')return _a(q);const S=q.S,s=G.P.side['wp_'+S.id+'_g'];if(nah(S)<22){G.P.y=(S.y+1.6)*T;}s.c=1;bau(S).g=tag();merk(S,'gegruendet');zeig(S);G.sfx('rare');for(let i=0;i<26;i++){const a=i*.2417;G.parts.push({x:(S.x+.5)*T,y:(S.y+.5)*T,z:10,vx:Math.cos(a)*120,vy:Math.sin(a)*90,life:.9,c:'#a8d8ff'});}G.toast(`🜂 Der Runenstein leuchtet. ${S.name} ist gegründet.`,'#a5d6ff',true);if(G.kramNeu)G.kramNeu();G.save();return true;};}
// Hilfe in einem Ort (auch andere Nebenaufträge) lässt ihn schneller wachsen
{const _d=G.v57Dlg;let alt=null;const zaehlen=()=>{const P=G.P;if(!P||!P.side)return;let L=Object.keys(P.side).filter(k=>P.side[k].st==='done'&&!/^w[bp]_/.test(k));if(!P.bau)P.bau={};const B=P.bau;if(B.q===L.length)return;const neu=L.filter(k=>!(B.ql||'').includes(','+k+','));B.ql=','+L.join(',')+',';B.q=L.length;for(const k of neu){const n=SQ[k]&&G.npcById(SQ[k].npc);if(!n)continue;const x=n.hx/T,y=n.hy/T;let S=null,d=1e9;for(const s of SIED)if(s.art==='vor'){const e=Math.hypot(s.o.x-x,s.o.y-y)-s.o.r;if(e<d){d=e;S=s;}}if(S&&d<20)bau(S).n=(bau(S).n||0)+1;}};const a0=alle;G.wachsenHilfe=zaehlen;setInterval(()=>{try{if(G.P)zaehlen();}catch(e){}},5000);}
// ---- Was es bringt ----
// Rabatt im Ort und im Außenposten: 5, 10, 15 Prozent je nach Rang des besten Außenpostens
const hierS=()=>{const P=G.P,q=G.room?G.room.ent||P:P,x=q.x/T,y=q.y/T;return SIED.filter(S=>S.art==='post'&&(Math.hypot(S.x-x,S.y-y)<S.r+4||Math.hypot(S.o.x-x,S.o.y-y)<S.o.r+6));};
const rab=()=>{let m=0;if(G.P&&G.P.bau)for(const S of hierS())if(bau(S).g!=null)m=Math.max(m,rang(S)*5);return m;};
{const _b=G.buyPrice,_w=G.priceWhy;G.buyPrice=(id,n)=>{const r=rab();return Math.max(1,Math.round(_b(id,n)*(1-r/100)));};G.priceWhy=id=>{const r=rab(),w=_w(id);return r?[w,`Außenposten -${r} %`].filter(Boolean).join(' · '):w;};}
const ST=G.STACK,anteil=S=>{const A=ART[S.typ].was,r=rang(S),L=[];for(let i=0;i<A.length;i+=2)if(ST[A[i]])L.push([A[i],Math.max(1,Math.round(A[i+1]*(r===1?.5:r===2?1:1.6)))]);return L;};
for(const S of SIED)if(S.art==='post'&&S.chef.wb)G.SHOPS[S.chef.id]={n:S.name,items:ART[S.typ].ware.filter(i=>ST[i]&&ST[i].price)};
const dr=G.npcDialog;G.npcDialog=function(n){const P=G.P,B=(l,f,c)=>({l,f,c,q:1}),S=ZUG.get(n);const d=dr(n);if(d.kurz)return d;d.b=d.b||[];
 // Der Herrscher merkt, wer das Land aufbaut
 if(n.id==='aldric'&&P.bau){const L=SIED.filter(s=>s.art==='post'&&bau(s).g!=null);if(L.length&&!/[?]$/.test(d.t))d.t+=` Übrigens: Man erzählt sich von ${L[L.length-1].name}. Das Land wächst wieder, und dein Name fällt dabei oft.`;if(L.filter(s=>rang(s)>=2).length>=3&&!P.bau.lohn)d.b.push(B('👑 Drei neue Siedlungen stehen',()=>{P.bau.lohn=1;P.gold+=800;G.repAdd(G.HOMEK,10,'weil du das Land aufbaust');merk(L[0],'lohn');G.sfx('quest');G.toast('Der Herrscher dankt dir für drei neue Siedlungen: +800 Gold.','#ffd54a',true);G.save();},0));}
 if(n.id==='bw_emmerich'&&bau0('heim_bruch')){d.b.unshift(B('⚒ Schmiede: Umschmieden',()=>G.ui.openShop('hilda','forge'),1));d.b.unshift(B('⚔ Ausrüstung kaufen',()=>G.ui.openShop('hilda','gear'),1));d.b.unshift(B('🛒 Handeln (Kaufen & Verkaufen)',()=>G.ui.openShop('hilda','buy'),1));d.t='Hilda ist draußen am Steinbruch. Solange gehört der Hammer mir. Was darf es sein?';}
 if(n.wb&&!S){const V=PLATZ.get(n);if(V&&V.S.leit===n){const s=V.S,f=s.bl.filter(b=>b._st===2).length;d.t=f?`${f===1?'Ein neues Haus steht':f+' neue Häuser stehen'} schon${wall(s)>=1?', und der Ring drum herum ist zu':''}. ${s.res.stein>s.res.holz?'Stein haben wir genug, an Holz fehlt es immer.':'Holz haben wir genug, Stein muss man erst heranschaffen.'} ${f<s.bl.length?`Platz ist für ${s.bl.length}.`:'Mehr passt hier nicht hin.'}`:`Hier soll ${s.o.name} einmal weitergehen. Noch ist es nur eine Wiese mit Pflöcken.`;const k='wb_'+s.id;if(P.side&&P.side[k+'_h']&&P.side[k+'_h'].st==='active'||P.side&&P.side[k+'_m']&&P.side[k+'_m'].st==='active')d.t='Hast du das Material dabei? '+d.t;}}
 if(S&&n._zug){if(n.wb||!gebraucht(n)){const r=rang(S);if(!d.b.some(b=>/📜|✔/.test(b.l)))d.t=r===1?`Willkommen in ${S.name}. Ein Zelt, ein Feuer, ein Stein. Aber es ist meins.`:r===2?'Siehst du? Ein Dach, eine Palisade, Nachbarn. Und das alles, weil du einen Stein getragen hast.':`${S.name} steht jetzt auf richtigem Fundament. Die Leute sagen schon „bei uns“ und meinen hier.`;}
  const b=bau(S),h=Math.floor(tag());if(b.a!==h){const L=anteil(S);d.b.push(B(`🎁 Dein Anteil: ${L.map(([i,m])=>m+' '+ST[i].name).join(', ')}`,()=>{if(bau(S).a===h)return;bau(S).a=h;for(const [i,m] of L)G.dev.give(G.mkStack(i,m));G.sfx('coin');G.toast('Morgen liegt wieder etwas für dich bereit.','#ffe0a0');G.save();},0));}
  const t0=G.dayInfo().t;if(t0>=450||t0<20)d.b.push(B('🔥 Hier sicher schlafen',()=>G.sleepNow(),0));}
 return d;};
const bau0=id=>{const S=SI(id);return !!(S&&S.chef&&S.chef._zug);};
// ---- Namen auf der Karte und beim Betreten ----
let drinS=null;const u1=G.update;G.update=function(dt){u1(dt);const P=G.P;if(!P||G.room)return;const x=P.x/T,y=P.y/T;let S=null;for(const s of SIED)if(s.art==='post'&&Math.abs(s.x-x)<s.r&&Math.abs(s.y-y)<s.r&&da(s)){S=s;break;}if(S!==drinS){drinS=S;if(S)G.toast(`🜂 ${S.name}`,'#ffe9b0',true);}};
G.siedKarte=()=>G.P?SIED.filter(S=>S.art==='post'&&da(S)).map(S=>({n:S.name,x:S.x,y:S.y-S.r-1})):[];
})();
