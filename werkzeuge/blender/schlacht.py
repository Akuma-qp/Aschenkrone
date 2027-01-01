"""Die Schlacht am Aschenpass in sechs Einstellungen. Aufruf: schlacht.py von bis [schritt], Bilder mit 24 je Sekunde"""
from filmwerk import *
import filmwerk as FW;_sm=FW._sm;_st=FW._st
from schnitte_schlacht import SCH
N=269;von,bis=int(sys.argv[1]),int(sys.argv[2]);sch=int(sys.argv[3]) if len(sys.argv)>3 else 1
_b=lambda x,y:F.fbm(x*.14,y*.14,7,6)*1.9+np.clip(np.abs(x)-10,0,40)**1.3*.34*(.5+F.fbm(x*.09,y*.09,6,8,.5,True))-1.0
hoehe=lambda x,y:float(_b(np.float64(x),np.float64(y)))
D=(4.6,13);sin=math.sin;f=0;t=0.
rg=np.random.default_rng(5);GP=rg.uniform((-12,-6,-1),(14,18,9),(260,3));GV=rg.uniform((-1.6,-1.4,.3),(.2,.4,1.6),(260,3))
def licht():
    F.welt((.10,.075,.075),1.,(.03,.018,.014));F.sonne((.5,.8,.5),(1,.45,.22),2.4,.03);F.flaeche((-6,-10,7),(0,2,1),7,(.45,.55,.9),420)
    for x,y,h in ((-10,8,2.2),(-8,12,1.7),(10,5,1.6),(13,10,2.),(-14,5,1.8)): F.punkt((x,y-.5,hoehe(x,y)+h*.6),(1,.35,.08),240,.4)
    F.flaeche((-3,1,5.5),(4,12,4),4,(1,.55,.30),900)
def hin(dx,dy): return math.atan2(dx,-dy)
def steh(id,x,y,dreh,off=0,gr=1.03,r=.55,hoch=0,neig=(0,0),bild=None,**k):
    z=hoehe(x,y)
    if r: schatten(x,y,z,r)
    fig(id,(f+off)%N if bild is None else bild,(x,y,z+hoch),dreh,gr,neig=neig,**k);return z
LL={'s1':(6.35,0),'s2':(6.6,0),'s3':(5.65,0),'s4':(5.2,0),'pf':(8.7,0)}   # Tempo der Läufe in m/s, an den Standfüßen gemessen (rutsch.py), damit kein Fuß rutscht
def weh(s,o=0): F.WEHEN=(s*.62,t,o*1.3)
def renn(id,x1,y1,dreh,te,off=0,ta=0,st=True):
    """läuft geradeaus und ist zur Zeit te bei (x1,y1); dreh=0 heißt auf den Betrachter zu, pi zum Drachen"""
    v=LL[id][0];pf=id=='pf';ex,ey=sin(dreh),-math.cos(dreh);q=(t-te)*v;x,y=x1+ex*q,y1+ey*q;i=int(round((t-ta)*FPS))+off;m_=72 if pf else 96;w=1.4 if pf else .8;weh(1.05,off)
    z=steh('pferd' if pf else id,x,y,dreh,0,1. if pf else 1.03,1.2 if pf else .55,bild=i%m_,hoch=.1 if pf else max(0,-tief(id,i%m_)))
    if pf: p_=i%72/FPS*12.6;fig('reiter',i%72,(x,y,z+.1+S.REIT+.085*math.cos(p_-7.4)),dreh,1.,neig=(.10+.07*math.cos(p_-5.9),0))
    F.WEHEN=None
    if st:
        for i in range(3):
            a=((t*2.6+i/3+off*.13)%1);q=w*(.3+a*2.2);sx,sy=x-ex*q+sin(off+i)*.25,y-ey*q;staub(sx,sy,hoehe(sx,sy)+.12+a*.4*w,w*(.25+a*.75),.55*(1-a)**1.2)
    return x,y
def spiel(id,x,y,dreh,t0,n=56,r=.55,w=.5):
    """Folge ab t0 abspielen"""
    weh(w,x);z=steh(id,x,y,dreh,0,r=r,bild=min(n-1,max(0,int(round((t-t0)*FPS)))));F.WEHEN=None;return z
def wurf(id,x,y,dreh,t0,dx,dy,hoch,vor=None,n=40,dau=.8,dr=1.5,kipp=0):
    """wird getroffen und fliegt; vor: Folge davor (id, Anfang)"""
    u=min(1,max(0,(t-t0)/dau))
    if u<=0:
        if vor: spiel(vor[0],x,y,dreh,vor[1])
        return
    X,Y=x+dx*u,y+dy*u;schatten(X,Y,hoehe(X,Y),.7,.6*(1-.6*4*u*(1-u)));z=hoehe(x,y)*(1-u)+hoehe(X,Y)*u+4*hoch*u*(1-u);weh(1.1*(1-u)+.05,x)
    fig(id,min(n-1,int((t-t0)*FPS)),(X,Y,z),dreh+dr*u,1.03,neig=(-kipp*4*u*(1-u),.3*sin(u*3.1)));F.WEHEN=None
    if u>.88:
        for i in range(5): staub(X+sin(i*2)*.7,Y+math.cos(i*2)*.45,hoehe(X,Y)+.2,.6+(t-t0-.88*dau)*1.3,.65*(1-min(1,max(0,t-t0-dau)/.7)))
def drache(x,y,dr,z=None,gr=1.75):
    p=(x,y,(hoehe(x,y)+.22) if z is None else z)
    if z is None: schatten(x+.3,y+.4,hoehe(x,y),3.4,.5)
    fig('drache',f,p,dr,gr,glut=14,ton=(.75,.72,.72));return maul(f,p,dr,gr)
def speie(m,zi,an,r=1.75,st=26,li=1.):
    if an<=.02: return
    fl=1+.18*sin(t*23)+.12*sin(t*37+1);u=.2+.8*an;b=mix(m,zi,u);feuer(m,b,r*(.4+.6*u),st*min(1,an*1.5)*fl,t);q=mix(m,zi,.72*u);F.punkt((q[0],q[1],q[2]+1.1),(1,.36,.08),2600*an*fl*li,1.);F.punkt((m[0]-.4,m[1]-.8,m[2]-.6),(1,.4,.1),500*an*fl,.5)
def schlag(P,t0,n=70,k=5.):
    """Funken, wo Stahl auf Schuppen trifft"""
    d=t-t0
    if 0<=d<.55:
        r=np.random.default_rng(int(t0*100));V=r.normal(0,1,(n,3));V/=np.linalg.norm(V,axis=1,keepdims=True);V=V*r.uniform(.3,1,(n,1))*k+np.array([-1.,-1.5,1.5]);funken(np.tile(P,(n,1)),V,d,.011,(1,.6,.25),160*(1-d/.55),9.)
        if d<.1: F.punkt(P,(1,.65,.3),260,.1)
def kam(p0,p1,z0,z1,u,l,k=.02):
    r=ruck(t,k);q=ruck(t,k*1.5,4);F.kamera(tuple(a+b for a,b in zip(mix(p0,p1,u),r)),tuple(a+b for a,b in zip(mix(z0,z1,u),q)),l)
PI=math.pi
def a():
    # Sturmlauf: die Kamera rast zwischen den Rittern mit, der Drache brüllt
    drache(*D,-.62);z=1.9
    for id,x,y,dr,o in (('s2',-2.35,1.9,PI+.05,0),('s1',.55,.9,PI-.04,9),('s3',2.0,2.6,PI-.1,4),('s4',3.6,.6,PI,15),('s1',-4.3,3.2,PI-.12,21),('s2',.0,4.6,PI-.1,12),('s3',6.4,4.6,PI+.05,30),('s4',-1.1,6.0,PI-.2,27),('s1',2.6,5.6,PI-.05,35)): renn(id,x,y,dr,z,o)
    renn('pf',4.7,6.6,PI,z,2);renn('pf',-3.35,7.4,PI-.02,z,20)
    u=t/1.9;kam((-1.0,-10.2,1.0),(-.75,-1.7,.85),(1.6,8,3.3),(1.9,9,3.9),u,19,.05)
def b():
    # Ganz nah: das Maul geht auf, das Feuer bricht heraus
    m=drache(*D,-.62);an=ss(2.42,2.62,t);speie(m,(-6.6,3.6,hoehe(-6,3)+1.2),an,1.05,15,.45)
    if t<2.5: F.punkt((m[0]+.35,m[1]+.5,m[2]+.1),(1,.35,.08),260*ss(1.95,2.45,t),.2)
    renn('s2',-1.1,5.6,PI-.35,2.6,8,1.9);renn('s4',.9,3.6,PI-.2,2.6,3,1.9)
    u=(t-1.9)/1.2;kam((-3.5,1.5,1.2),(-2.9,2.0,1.0),(.6,8.4,4.9),(.4,8.3,4.6),ss(0,1,u),20.5,.012+.08*ss(2.42,2.55,t))
def c():
    # Von der Seite: die Feuerwalze trifft die Reihe der Ritter, einer rollt darunter weg
    w=(t-3.1)/1.9;m=drache(*D,-.62+.42*(w-.35));zi=mix((-6.0,1.8,0),(2.6,.6,0),w);zi=(zi[0],zi[1],hoehe(zi[0],zi[1])+.55);speie(m,zi,1-ss(4.75,4.95,t),1.8,24)
    for id,x,y,dr,t0,dx,dy,h,k,vo in (('f1',-3.7,2.8,PI-.4,3.42,-1.9,-2.2,1.3,.5,'st'),('f2',-1.9,2.2,PI-.3,3.78,-1.4,-2.6,1.5,-.9,'st'),('f1',.3,2.9,PI-.3,4.2,.5,-3.0,1.7,1.1,'h3'),('f1',1.6,1.5,PI-.2,4.5,1.3,-2.3,1.4,.4,'h2')): wurf(id,x,y,dr,t0,dx,dy,h,(vo,3.0),kipp=k)
    if t>3.5: spiel('ro',-4.6,-.6,2.1,3.5,44,0,.4)
    renn('s2',3.6,2.4,PI-.1,4.2,9,3.1);renn('s3',5.0,4.4,PI-.05,4.2,5,3.1);renn('s1',-6.4,-1.4,2.3,3.6,14,3.1);renn('pf',8.6,3.,PI+.05,4.2,3,3.1)
    kam((-10.4,-.2,2.0),(-8.7,1.2,1.6),(1.0,6.0,2.9),(2.2,6.8,2.9),w,19.5,.05)
def d():
    # Am Fuß des Drachen: Hiebe, Prankenschläge
    z=lambda x,y,h:(x,y,hoehe(x,y)+h);drache(*D,-.62+.2*sin((t-5)*2.6))
    spiel('h2',2.5,9.0,PI-.5,5.0);wurf('f1',4.9,8.4,PI+.2,5.58,1.8,-2.6,1.5,('h1',4.75),dr=3,kipp=.6);wurf('f2',1.2,9.4,PI-.9,6.48,-2.6,-2.6,2.0,('h3',5.1),dr=-4,kipp=-1.2)
    spiel('h1',3.7,7.7,PI-.1,5.9)
    renn('s1',.6,8.0,PI-.35,6.6,3,5);renn('s4',5.9,7.8,PI,6.4,17,5)
    for p,t0 in ((z(2.9,9.9,1.5),5.40),(z(2.9,9.9,1.6),5.84),(z(4.9,9.3,1.5),5.22),(z(4.9,8.6,1.3),5.58),(z(2.9,9.9,1.5),6.28),(z(3.7,8.7,1.4),6.36),(z(1.3,9.5,1.4),6.48),(z(2.9,9.9,1.5),6.78),(z(3.7,8.7,1.4),7.12)): schlag(p,t0)
    w=(t-5)/2.2;kam((.1,2.2,.85),(1.2,3.5,.75),(3.6,12,3.3),(3.1,12,3.7),w,18,.04+.14*(ss(5.55,5.6,t)*(1-ss(5.65,5.95,t))+ss(6.45,6.5,t)*(1-ss(6.55,6.9,t))))
def f_():
    # Der Sprung: ein Ritter springt mit erhobenem Schwert auf den Kopf des Drachen zu
    s=t-7.2;u=s/1.4;m=drache(*D,-.62-.10*ss(0,1,u));v=min(1,s/1.14);zx,zy,zz=m[0]-.75,m[1]-.35,m[2]-1.15-hoehe(0,7.8);x,y=-3.6+(zx+3.6)*v,4.2+(zy-4.2)*v;h=.1+zz*v+1.7*4*v*(1-v)*.55-max(0,s-1.14)*1.5
    weh(1.2,3);fig('sp',min(35,int(round(s*FPS))),(x,y,hoehe(-3,4.5)*(1-u)+hoehe(0,7.8)*u+h),PI-.72,1.03,neig=(.05,.05));F.WEHEN=None
    F.punkt((m[0]+.2,m[1]+.4,m[2]),(1,.35,.08),700*ss(.2,1.2,s),.25);F.punkt((x+1.6,y-2.0,h+1.5),(.6,.7,1),70,.6)
    for i in range(5):
        a=s*1.2-i*.02
        if a<1: staub(-3+sin(i*2)*.5,4.4+math.cos(i*2)*.4,hoehe(-3,4.4)+.2,.4+a,.6*(1-a))
    if s>1.12: schlag((m[0]-.3,m[1]-.4,m[2]+.3),7.2+1.12,160,8)
    renn('s2',-.4,7.4,PI-.4,8.6,4,7.2)
    kam((3.2,1.0,.8),(2.6,1.8,.9),(-.9,7.4,3.3),(-.2,8.4,4.3),ss(0,1,u),19.5,.02+.12*ss(1.1,1.16,s))
def e():
    # Er hebt ab, kommt über uns und speit Feuer auf den Letzten, der noch steht
    q=t-8.6;w=q/2.6;h=ss(.1,1.4,q);x,y=D[0]+(1.7-D[0])*h,D[1]+(8.8-D[1])*h;m=drache(x,y,-.62+.42*h,hoehe(*D)+.22+.7*h+.25*sin(t*7)*h,1.75)
    if h<.8: schatten(x,y,hoehe(x,y),3.4*(1+h),.5*(1-h))
    for i in range(12):
        a_=(q-.1)*1.0-i*.03
        if 0<a_<1: k=i*2*PI/12;r=1.5+a_*6;staub(D[0]+math.cos(k)*r,D[1]-1+sin(k)*r*.7,hoehe(D[0],D[1]-1)+.5+a_*1.3,1.1+a_*2.2,.75*(1-a_))
    wurf('f1',2.9,4.6,PI,8.9,1.4,-3.4,1.6,('st',8.5),kipp=.5);wurf('f2',-2.6,3.4,PI,9.05,-1.6,-3.0,1.2,('st',8.3),kipp=-.5,dr=-1);spiel('ro',4.8,1.6,2.6,8.75,44,.3,.4)
    P=(0,0,0)
    if q>.75: X,Y=renn('s2',.45,-.6,PI-.10,11.0,2,9.3);P=(X,Y,1.2)
    speie(m,mix((.3,1.4,.6),(P[0],P[1]+.6,1.1),ss(1.6,2.2,q)),ss(1.25,1.7,q),1.9+1.6*ss(1.8,2.45,q),26,.6)
    kam((-1.3,-7.0,1.2),(-1.0,-5.8,.95),(2.0,9,3.7),(1.0,8,6.2),ss(0,.75,w),18-2.6*ss(.05,.6,w),.03+.09*ss(1.25,1.6,q))
F.neu();S.neu=lambda:None;akt=None
for f in range(von,bis,sch):
    t0=time.time();unscharf();t=f/FPS;e_=next(k for k,v in SCH.items() if v[0]<=t<v[1])
    if e_!=akt:
        F.neu();_sm[0]=None;_st.clear();unscharf();licht();platte('s_'+e_);akt=e_;BLICK.clear();v_=set(bpy.data.objects);tt,ff=t,f;f=math.ceil(SCH[e_][0]*FPS-1e-6);t=f/FPS;globals()['f_' if e_=='f' else e_]();blick();raeume(v_);t,f=tt,ff   # Himmel richtet sich nach dem ersten Bild der Einstellung
    vor=set(bpy.data.objects);bau=globals()['f_' if e_=='f' else e_]
    # Bewegungsunschärfe: dieselbe Szene ein Bild später aufbauen (am Ende der Einstellung ein Bild früher) und den Weg jedes Punktes merken
    f0=f;df=1 if (f0+1)/FPS<SCH[e_][1] and f0+1<N else -1;f=f0+df;t=f/FPS;bau();dann=merke(vor);raeume(vor);f=f0;t=f/FPS;bau();wege(vor,dann,df);nah=np.linalg.norm(GP+GV*(t%6)-np.array(bpy.context.scene.camera.location),axis=1)>3.;funken(GP[nah],GV[nah],(t*1.)%6,.02,st=30,fall=-.05);zurkamera([o for o in bpy.data.objects if o not in vor]);rechne(f'schlacht_{f:03d}','battle');raeume(vor);print('BILD',f,e_,round(time.time()-t0,1),flush=True)
