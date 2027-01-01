// Der Anfang in Eichenhain als Film: Figurenfolgen (t in Sekunden ab Beginn der Folge). Held nur von hinten oder liegend, der Reiter bleibt unkenntlich (Kapuze, Umhang, Krone)
const ss=(a,b,x)=>{x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*(3-2*x);},M=require('/tmp/w/mocap/alle.json'),lf=(c,r,o=0)=>t=>(t*r/M[c].T+o)*M[c].n,held={gender:'m',style:'messy',tunic:'#6a5a44'};
const V=(id,npc,c,r,o,mehr,look)=>({id,n:72,art:'npc',npc,look,n_:{moving:true},f:t=>Object.assign({wkind:'none',mo:{c,f:lf(c,r,o)(t),wrx:-1,vor:.06}},mehr)});
exports.D=7;exports.L=[
 {id:'tr',n:120,art:'char',look:held,f:t=>({wkind:'none',mo:{c:'geh',f:lf('geh',.95)(t),wrx:-1,vor:.07,ob:{ua:1.9,la:3.3,zu:.15,g:1}}})},
 {id:'hs',n:120,art:'char',look:held,f:t=>({wkind:'none',mo:{c:'ruhig',f:t*24,wrx:-1}})},
 {id:'li',n:1,art:'char',look:held,f:t=>({pose:'lie',unter:1})},
 V('v1','greta','r2',.86,0,{},{body:'#5a6a7a',hair:'#4a3626'}),V('v2','bernd','r1',.98,.3,{},{hat:null,body:'#6a5236',hair:'#3a2a1c'}),V('v3','mia','r4',.9,.6,{},{dress:0,body:'#5a7044',hair:'#2e2018'}),V('v4','otto','r1',1,.7),V('v5','bernd','r4',.84,.2,{},{hat:null,body:'#7a3a2a',hair:'#8a8078',beard:'#8a8078'}),V('v6','greta','r1',.92,.5,{},{body:'#8a7a4a',hair:'#b8a890'}),
 {id:'dk',n:168,art:'mon',boss:'dragon',f:t=>{const o={aggro:1,moving:false,jump:.6,act:null,arm:null};if(t<1.6)o.act={k:'wings',t:1,w:.5,d:2};else{o.act={k:'breath',t:t-1.6,w:.5,d:6};o.arm=t<2.1?{w:ss(1.6,2.1,t),s:0}:{w:0,s:1};}return o;}},
 {id:'ku',n:120,art:'char',sets:{helm:['heiler',3,'Kapuze'],chest:['heiler',3,'Robe'],legs:['heiler',3],boots:['heiler',3]},look:{cape:'#141014',gender:'m',style:'bald'},f:t=>({wkind:'none',pose:'sit',ride:1,moving:true,anim:t*.5})}];
