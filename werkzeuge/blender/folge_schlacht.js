// Schlacht in sechs Einstellungen, Bewegungen je Bild (t in Sekunden ab Beginn der jeweiligen Folge)
const S={helm:['ritter',2],chest:['ritter',2],legs:['ritter',2],boots:['ritter',2]},ss=(a,b,x)=>{x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*(3-2*x);},look={cape:'#24386e',gender:'m'},M=require('/tmp/w/mocap/alle.json');
const R=(id,n,f,wk)=>({id,n,art:'char',sets:S,look,f:t=>({wkind:wk||'sword',mo:f(t)})}),weg=(P,t)=>{for(let i=1;i<P.length;i++)if(t<=P[i][0]){const [a,b]=P[i-1],[c,d]=P[i];return b+(d-b)*(t-a)/(c-a);}return P[P.length-1][1];};
const lf=(c,r)=>t=>t*r/M[c].T*M[c].n;
// Rennen in echtem Tempo (r1..r4 sind schnelle Aufnahmen mit langen Schritten, höchstens 3,4 Schritte je Sekunde): nie schneller abspielen, das sieht nach Trippeln aus
const l1=lf('r1',1),l2=lf('r1',1.06),l3=lf('r2',.88),l4=lf('r4',.84);
exports.D=11.2;exports.L=[
 {id:'drache',art:'mon',boss:'dragon',f:t=>{const o={aggro:1,moving:false,act:null,arm:null,jump:0},T=(k,a,w,g)=>{o.act={k,t:Math.min(1,t-a),w,d:4};o.arm=t<a+g?{w:ss(a,a+g*.95,t),s:0}:{w:0,s:1};};
   if(t<1.9)o.act={k:'wings',t:1,w:.5,d:2};
   else if(t<5.0){o.act={k:'breath',t:t-1.9,w:.6,d:5};o.arm=t<2.5?{w:ss(1.9,2.4,t),s:0}:{w:0,s:1};}
   else if(t<5.95)T('clawL',5,.55,.55);else if(t<7.2)T('clawR',5.95,.5,.5);
   else if(t<8.6){o.act={k:'breath',t:t-7.2,w:1.4,d:2};o.arm={w:ss(7.2,8.3,t),s:0};}
   else{o.jump=.6*ss(8.6,9.1,t);o.act=t<9.85?{k:'wings',t:1,w:.5,d:2}:{k:'breath',t:1+t-9.85,w:.5,d:4};if(t>=9.85)o.arm={w:0,s:1};}
   return o;}},
 R('s1',96,t=>({c:'r1',f:l1(t),wrx:-1,vor:.12})),
 R('s2',96,t=>({c:'r1',f:l2(t),wrx:-.5,ob:{ua:2.35+.12*Math.sin(t*9),la:2.75+.15*Math.sin(t*9+.6),zu:.25,g:1}})),
 R('s3',96,t=>({c:'r2',f:l3(t),wrx:-1.25,vor:.15}),'spear'),
 R('s4',96,t=>({c:'r4',f:l4(t),wrx:-.9,vor:.1,ob:{ua:.5,la:1.6,zu:.35,g:.55}})),
 R('h1',56,t=>({c:'hieb1',f:weg([[0,14],[.35,24],[.5,34],[.8,50],[1.15,74],[1.3,86],[1.7,103],[2.4,125]],t),wrx:-.75})),
 R('h2',56,t=>({c:'hieb2',f:weg([[0,118],[.3,127],[.45,137],[.75,159],[.9,171],[1.2,192],[1.35,204],[1.7,224],[1.85,236],[2.4,250]],t),wrx:-.7})),
 R('h3',56,t=>({c:'hieb3',f:weg([[0,86],[.3,94],[.45,105],[.8,118],[.95,126],[1.3,144],[1.45,156],[2.4,182]],t),wrx:-.6})),
 R('f1',40,t=>({c:'sturz',f:10+t*24*1.35,wrx:-.6})),
 R('f2',40,t=>({c:'gesicht',f:26+t*24*1.5,wrx:-.6})),
 R('ro',44,t=>({c:'rolle',f:4+t*24*1.4,wrx:-1})),
 R('sp',36,t=>{const h=ss(.05,.5,t),z=ss(1.0,1.2,t);return{c:'l1',f:+process.env.SPF+t*3,wrx:-.65+.3*z,vor:-.28*h+.75*z,ob:{b:1,ua:1.2+1.75*h-1.7*z,la:1.7+2.1*h-2.7*z,zu:-.18,zi:-.35,g:1}};}),
 R('st',48,t=>({c:'steht',f:t*24,wrx:-.8,ob:{ua:.7,la:1.9,zi:-.4,g:.85}})),
 R('reiter',72,t=>0,'spear'),
 {id:'pferd',n:72,art:'pferd',h:{moving:true,gal:1,saddle:1,armor:'#9aa0a8'},f:t=>({anim:t*1.8})}];
exports.L.find(a=>a.id==='reiter').f=t=>({wkind:'spear',pose:'sit',ride:1,moving:true,anim:t*1.8});
