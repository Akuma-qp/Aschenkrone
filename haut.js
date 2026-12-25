'use strict';
// ---------- Falten und Tattoos auf der Haut (3D) ----------
// Malt eine Hautschicht für Kopf, Hals und Schultern: rot = Tattoo, grün = Tiefe der Falten, blau = weiche Schatten.
// Koordinaten 0 bis 1 im Kopf-Viertel der Hauttextur, bei allen vier Figuren gleich: Augen .5±.095/.30, Nase .41, Mund .50, Kinn .61, Hals .68 bis .86, Kragen ab .90.
// Gemalt wird nur, wenn sich etwas ändert, und nur für Figuren, die Falten oder Tattoos haben.
window.AKHT=(()=>{
const N=1024;let c=null,x=null;
const ROT=a=>`rgba(255,0,0,${a})`;
// Am Hals ist die Hauttextur vorn seitlich gestaucht und zu den Schultern hin gedehnt. Motive dort werden in echten Abständen gezeichnet und hier umgerechnet
const HD=[0,.022,.053,.089,.133,.190,.290,.42,.60],HU=[0,.05,.10,.15,.20,.25,.30,.38,.52];let hals=false;
const X=a=>{if(!hals)return a;const d=Math.abs(a-.5),g=a<.5?-1:1;let i=0;while(i<HD.length-2&&d>HD[i+1])i++;return .5+g*(HU[i]+(d-HD[i])/(HD[i+1]-HD[i])*(HU[i+1]-HU[i]));};
const linie=(p,w)=>{x.lineWidth=w;x.beginPath();x.moveTo(X(p[0]),p[1]);if(p.length===4)x.lineTo(X(p[2]),p[3]);else if(p.length===6)x.quadraticCurveTo(X(p[2]),p[3],X(p[4]),p[5]);else x.bezierCurveTo(X(p[2]),p[3],X(p[4]),p[5],X(p[6]),p[7]);x.stroke();};
// auf beiden Seiten des Gesichts
const beide=f=>{f();x.save();x.translate(1,0);x.scale(-1,1);f();x.restore();};
const voll=(...p)=>{x.beginPath();x.moveTo(X(p[0]),p[1]);for(let i=2;i<p.length;i+=4)x.quadraticCurveTo(X(p[i]),p[i+1],X(p[i+2]),p[i+3]);x.fill();};
const punkt=(a,b,r)=>{x.beginPath();for(let i=0;i<20;i++)x.lineTo(X(a+Math.cos(i*.31416)*r),b+Math.sin(i*.31416)*r);x.closePath();x.fill();};
const eck=(...p)=>{x.beginPath();for(let i=0;i<p.length;i+=2)x.lineTo(X(p[i]),p[i+1]);x.closePath();x.fill();};
const mitTon=(m,f)=>{x.save();x.globalCompositeOperation=m;f();x.restore();};
// Runen aus dem älteren Futhark: f, r, k, b, l, a, h, m (in einem Kästchen von 1 x 1)
const RUNEN=[[[.2,0,.2,1],[.2,.35,.8,.05],[.2,.65,.7,.35]],[[.2,0,.2,1],[.2,0,.75,.25],[.75,.25,.2,.5],[.2,.5,.8,1]],[[.75,.1,.25,.5],[.25,.5,.75,.9]],[[.2,0,.2,1],[.2,0,.75,.25],[.75,.25,.2,.5],[.2,.5,.75,.75],[.75,.75,.2,1]],[[.3,0,.3,1],[.3,0,.75,.35]],[[.25,0,.25,1],[.25,0,.8,.3],[.25,.35,.8,.65]],[[.15,0,.15,1],[.85,0,.85,1],[.15,.35,.85,.65]],[[.15,0,.15,1],[.85,0,.85,1],[.15,0,.85,.45],[.85,0,.15,.45]]];
const rune=(i,mx,my,h,w)=>{for(const [a,b,d,e] of RUNEN[i%8])linie([mx+(a-.5)*h*.7,my+(b-.5)*h,mx+(d-.5)*h*.7,my+(e-.5)*h],w);};
const blatt=(a,b,r,l)=>{const dx=Math.cos(r)*l,dy=Math.sin(r)*l,nx=-dy*.38,ny=dx*.38;voll(a,b,a+dx*.45+nx,b+dy*.45+ny,a+dx,b+dy,a+dx*.45-nx,b+dy*.45-ny,a,b);};
// Kurve als Punktliste mit Richtung
const kurve=(p,n)=>{const o=[];for(let i=0;i<=n;i++){const t=i/n,u=1-t,f=k=>u*u*u*p[k]+3*u*u*t*p[2+k]+3*u*t*t*p[4+k]+t*t*t*p[6+k],d=k=>3*u*u*(p[2+k]-p[k])+6*u*t*(p[4+k]-p[2+k])+3*t*t*(p[6+k]-p[4+k]);o.push([f(0),f(1),Math.atan2(d(1),d(0)),t]);}return o;};
// Band um den Hals: vorn etwas tiefer als im Nacken
const band=(u,d)=>.716+d-.030*Math.min(1,Math.abs(u-.5)*4);
const reif=(d,w,f)=>{for(let i=0;i<240;i++){const a=-.07+i/240*1.14,b=a+1.14/240;linie([a,band(a,d+(f?f(a):0)),b,band(b,d+(f?f(b):0))],w);}};
const TATTOO={
 // Gesicht
 runen(){for(let i=0;i<5;i++)rune([0,5,1,3,4][i],.5+(i-2)*.060,.150+Math.abs(i-2)*.005,.060,.0095);},
 krieger(){beide(()=>{voll(.560,.372,.62,.408,.735,.352,.65,.366,.560,.372);voll(.572,.408,.64,.446,.748,.398,.66,.406,.572,.408);voll(.590,.446,.65,.482,.735,.446,.66,.446,.590,.446);});voll(.5,.080,.522,.15,.5,.245,.478,.15,.5,.080);},
 kinnlinien(){for(const k of [-1,0,1])linie([.5+k*.024,.553,.5+k*.022,.606-Math.abs(k)*.006],k?.0085:.0130);beide(()=>{for(const [a,b] of [[.556,.558],[.553,.577],[.548,.596]])punkt(a,b,.0066);});},
 augenband(){beide(()=>{x.beginPath();x.moveTo(.499,.262);x.bezierCurveTo(.56,.236,.66,.244,.775,.262);x.lineTo(.742,.284);x.lineTo(.790,.300);x.lineTo(.738,.314);x.lineTo(.770,.340);x.bezierCurveTo(.68,.356,.58,.372,.499,.352);x.closePath();x.fill();});},
 mond(){punkt(.5,.158,.040);mitTon('destination-out',()=>punkt(.5,.141,.0350));punkt(.5,.139,.0095);beide(()=>{punkt(.561,.150,.0085);punkt(.589,.147,.0068);punkt(.613,.147,.0052);});voll(.5,.206,.514,.224,.5,.250,.486,.224,.5,.206);},
 ranke(){x.translate(1,0);x.scale(-1,1);for(const [p,n] of [[[.640,.130,.775,.180,.790,.340,.690,.430],8],[[.690,.430,.640,.470,.600,.440,.628,.412],3]]){linie(p,.0085);kurve(p,n).forEach(([a,b,r,t],i)=>{if(i<n)blatt(a,b,r+(i%2?1:-1)*.9,.046-.010*t);});}punkt(.630,.412,.009);},
 // Hals
 knoten(){const A=.019,F=26*Math.PI,g=u=>Math.sin((u-.5)*F+Math.PI/2)*A;reif(0,.0125,g);reif(0,.0125,u=>-g(u));
  // Überkreuzungen: abwechselnd liegt ein Strang oben, der andere bekommt daneben eine Lücke
  for(let k=-15;k<15;k++){const u=.5+(k+.5)/26,s=k%2?1:-1;if(Math.abs(u-.5)>.55)continue;const h=.0085;for(const q of [-1,1])mitTon('destination-out',()=>linie([u-h,band(u,s*g(u-h))+q*.0088,u+h,band(u,s*g(u+h))+q*.0088],.0042));}
  reif(-.034,.0070);reif(.034,.0070);},
 runenband(){for(let i=-9;i<=9;i++){const u=.5+i*.060;rune((i+9)*3+(i+9>>1),u,band(u,0),.046,.0085);}reif(-.036,.0070);reif(.036,.0070);},
 rabe(){x.translate(1,0);x.scale(-1,1);const t=(...p)=>p.map((v,i)=>i%2?.648+v*1.15:.655+v*1.15);
  voll(...t(-.070,-.018,-.052,-.040,-.030,-.036,.000,-.030,.030,.012,.050,.030,.082,.062,.050,.052,.030,.046,.000,.044,-.026,.018,-.040,.000,-.044,-.012,-.058,-.014,-.070,-.018));
  voll(...t(-.022,-.020,.010,-.080,.070,-.090,.052,-.074,.058,-.062,.076,-.060,.082,-.056,.062,-.046,.056,-.036,.070,-.032,.074,-.028,.050,-.018,.030,.014,.000,.010,-.022,-.020));
  mitTon('destination-out',()=>{punkt(...t(-.044,-.026),.0050);for(const p of [[.004,-.020,.026,-.050,.054,-.070],[.012,-.010,.034,-.034,.058,-.046],[.020,.002,.036,-.014,.056,-.026]])linie(t(...p),.0050);});
  linie(t(-.002,.036,-.010,.058),.007);linie(t(.012,.042,.006,.062),.007);},
 schlange(){const p=[],n=260;for(let i=0;i<=n;i++){const t=i/n,u=.20+t*.50;p.push([u,band(u,-.030*Math.sin(t*17)+.010)]);}for(let i=1;i<=n;i++)linie([...p[i-1],...p[i]],.025*Math.min(1,i/n*4+.12));
  mitTon('destination-out',()=>{for(let i=34;i<250;i+=9)punkt(p[i][0],p[i][1],.0055);});const [a,b]=p[n],[a0,b0]=p[n-6],w=Math.atan2(b-b0,a-a0),c=Math.cos(w),d=Math.sin(w),t=(...q)=>{const o=[];for(let i=0;i<q.length;i+=2)o.push(a+q[i]*c-q[i+1]*d,b+q[i]*d+q[i+1]*c);return o;};
  voll(...t(-.010,-.0125,.012,-.032,.046,-.007,.054,0,.046,.007,.012,.032,-.010,.0125));linie(t(.050,0,.070,0),.0045);linie(t(.070,0,.082,-.008),.0040);linie(t(.070,0,.082,.008),.0040);mitTon('destination-out',()=>{punkt(...t(.018,-.009),.0045);punkt(...t(.018,.009),.0045);});},
 // Schultern und Schlüsselbein
 schwingen(){beide(()=>{voll(.516,.812,.60,.762,.780,.756,.67,.786,.516,.828);for(let i=0;i<7;i++){const a=.530+i*.032,b=.818-i*.0065,l=.050+i*.0022;voll(a,b,a+.026,b+.004,a+.042,b+l,a+.010,b+.032,a-.003,b+.004,a,b);}});eck(.5,.785,.513,.815,.5,.872,.487,.815);},
 dornen(){beide(()=>{const p=[.5,.815,.58,.770,.67,.845,.785,.792];linie(p,.0100);kurve(p,9).forEach(([a,b,r],i)=>{if(!i)return;const s=i%2?1:-1,q=r+s*1.2;eck(a-Math.cos(r)*.011,b-Math.sin(r)*.011,a+Math.cos(r)*.011,b+Math.sin(r)*.011,a+Math.cos(q)*.036,b+Math.sin(q)*.036);});});punkt(.5,.815,.016);},
 sonne(){const m=.796;punkt(.5,m,.031);mitTon('destination-out',()=>punkt(.5,m,.0225));punkt(.5,m,.013);for(let i=0;i<16;i++){const r=i/16*6.2832,l=i%2?.056:.076,q=.15;eck(.5+Math.cos(r-q)*.037,m+Math.sin(r-q)*.037,.5+Math.cos(r+q)*.037,m+Math.sin(r+q)*.037,.5+Math.cos(r)*l,m+Math.sin(r)*l);}},
 sterne(){const P=[[.250,.790,1],[.325,.822,.8],[.390,.790,1.15],[.455,.824,.85],[.525,.796,1.3],[.595,.828,.8],[.660,.790,1.1],[.745,.808,.95]];P.forEach(([a,b,g],i)=>{const q=[];for(let k=0;k<8;k++){const w=k/8*6.2832-1.57,l=(k%2?.0068:.024)*g;q.push(a+Math.cos(w)*l,b+Math.sin(w)*l);}eck(...q);if(i){const [c,d]=P[i-1],l=.026/Math.hypot(a-c,b-d);linie([c+(a-c)*l,d+(b-d)*l,a-(a-c)*l,b-(b-d)*l],.0042);}});for(const [a,b] of [[.29,.836],[.355,.772],[.425,.768],[.49,.764],[.56,.772],[.62,.768],[.70,.838],[.71,.772]])punkt(a,b,.0048);}
};
const AMHALS=/^(knoten|runenband|rabe|schlange|schwingen|dornen|sonne|sterne)$/;
// Weiche Furche: Querschnitt wie eine Glocke, läuft an beiden Enden aus
function furche(p,w,t){if(p.length===4)p=[p[0],p[1],(p[0]+p[2])/2,(p[1]+p[3])/2,p[2],p[3]];const q=p.length===6?[p[0],p[1],p[0]+(p[2]-p[0])*2/3,p[1]+(p[3]-p[1])*2/3,p[4]+(p[2]-p[4])*2/3,p[5]+(p[3]-p[5])*2/3,p[4],p[5]]:p,k=kurve(q,26);w*=1.25;
 for(let i=0;i<k.length;i++){const [a,b,,s]=k[i],e=Math.pow(Math.sin(Math.PI*(.04+s*.92)),.7),r=w*(1.2+1.3*e),g=x.createRadialGradient(a,b,0,a,b,r);for(const [o,v] of [[0,1],[.3,.72],[.6,.26],[1,0]])g.addColorStop(o,`rgba(0,${Math.round(255*v*t*e)},0,1)`);x.fillStyle=g;x.fillRect(a-r,b-r,2*r,2*r);}}
function schatten(a,b,rx,ry,t){x.save();x.translate(a,b);x.scale(rx,ry);const g=x.createRadialGradient(0,0,0,0,0,1);g.addColorStop(0,`rgb(0,0,${Math.round(255*t)})`);g.addColorStop(.5,`rgb(0,0,${Math.round(128*t)})`);g.addColorStop(1,'#000');x.fillStyle=g;x.fillRect(-1,-1,2,2);x.restore();}
function falten(){
 // Stirn
 for(const [y,b,s,w] of [[.112,.090,.006,.0042],[.146,.108,-.005,.0050],[.181,.094,.007,.0046]]){furche([.5-b,y+.008,.5-b*.4,y-.012+s,.5-.004,y+.003],w,.95);furche([.5-.012,y+.004,.5+b*.45,y-.012-s*.6,.5+b,y+.007],w,.95);}
 // Zornesfalten
 furche([.487,.262,.483,.240,.486,.216],.0044,.95);furche([.514,.258,.517,.240,.515,.222],.0040,.8);
 beide(()=>{
  // Krähenfüße
  furche([.668,.292,.692,.280,.716,.262],.0036,.85);furche([.672,.304,.700,.302,.726,.294],.0038,.95);furche([.668,.316,.694,.324,.716,.330],.0036,.85);
  // Unter dem Auge
  furche([.548,.336,.585,.362,.634,.342],.0044,.80);furche([.556,.352,.590,.374,.626,.362],.0034,.45);schatten(.592,.345,.050,.020,.50);
  // Nase zum Mundwinkel, Mundwinkel zum Kinn
  furche([.557,.402,.592,.430,.602,.470,.594,.512],.0050,1);schatten(.590,.455,.022,.055,.28);furche([.587,.520,.596,.545,.588,.572],.0038,.6);schatten(.588,.545,.018,.030,.22);
  // Wange
  furche([.640,.420,.655,.455,.646,.500],.0034,.28);schatten(.668,.440,.050,.060,.40);
  // Fältchen über der Oberlippe
  for(const k of [.012,.027,.042])furche([.5+k,.476-k*.05,.5+k*1.06,.488],.0026,.45);
  // Hals
  furche([.5,.742,.60,.752,.70,.722],.0046,.75);furche([.5,.792,.61,.800,.72,.766],.0042,.60);
 });
 furche([.470,.560,.5,.548,.530,.560],.0046,.6);
}
return{TATTOO,N,
 // l = Liste der Motive, f = Falten malen
 male(l,f){if(!c){c=document.createElement('canvas');c.width=c.height=N;x=c.getContext('2d');}
  x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,N,N);x.globalCompositeOperation='source-over';x.setTransform(N,0,0,N,0,0);x.lineCap='round';x.lineJoin='round';x.strokeStyle=x.fillStyle=ROT(1);
  for(const k of l)if(TATTOO[k]){x.save();hals=AMHALS.test(k);TATTOO[k]();hals=false;x.restore();}
  x.globalCompositeOperation='destination-over';x.fillStyle='#000';x.fillRect(0,0,1,1);if(f){x.globalCompositeOperation='lighten';falten();}x.globalCompositeOperation='source-over';return c;}};
})();
