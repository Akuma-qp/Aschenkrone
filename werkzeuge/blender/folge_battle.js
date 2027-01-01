// Bewegungen der Figuren in der Schlacht, je Bild ein Eintrag (t in Sekunden, D = Dauer)
const S={helm:['ritter',2],chest:['ritter',2],legs:['ritter',2],boots:['ritter',2]},ss=(a,b,x)=>{x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*(3-2*x);},look={cape:'#24386e',gender:'m'};
const R=(id,f)=>({id,art:'char',sets:S,look,f});
// Hieb: Ausholen ab a, Schlag bei a+.45
const hieb=(t,a)=>t<a?{}:t<a+.45?{windup:ss(a,a+.35,t)}:t<a+.67?{swing:.22-(t-a-.45)}:{};
exports.D=7;exports.L=[
 {id:'drache',art:'mon',boss:'dragon',f:t=>{const o={aggro:1,moving:false,act:null,arm:null};
   if(t<1.25)Object.assign(o,{act:{k:'wings',t:1,w:.5,d:2}});
   else if(t<2.05)Object.assign(o,{act:{k:'breath',t:t-1.25,w:.8,d:4},arm:{w:ss(1.25,1.95,t),s:0}});
   else if(t<5.3)Object.assign(o,{act:{k:'breath',t:1+t-2.05,w:.8,d:4},arm:{w:0,s:1}});
   else Object.assign(o,{act:{k:'wings',t:1,w:.5,d:2}});return o;}},
 R('links',t=>({wkind:'sword',mon:1,sdir:0,moving:t<2.0,anim:.1+t,guard:t>1.9&&t<5.4?1:0,windup:t>=1.6?.9*ss(1.6,2.1,t)*(1-ss(5.3,5.8,t)):0})),
 R('mitte',t=>({wkind:'sword',mon:1,sdir:0,moving:t<1.9||t>5.2,anim:t,windup:ss(1.5,2.3,t)*(1-ss(5.9,6.4,t)*.4)})),
 R('speer',t=>({wkind:'spear',moving:true,anim:.3+t})),
 R('hieb',t=>Object.assign({wkind:'sword',mon:1,sdir:0,moving:t<2.9,anim:.45+t},t>2.9?hieb((t-2.9)%1.15,.1):{})),
 R('reiter',t=>({wkind:'spear',pose:'sit',ride:1,moving:true,anim:t})),
 {id:'pferd',art:'pferd',h:{moving:true,saddle:1,armor:'#9aa0a8'},f:t=>({anim:t*1.0})}];
