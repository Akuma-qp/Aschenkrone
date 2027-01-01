# Anime-Frisuren nach Akumas neun Vorlagen (01.01.2027). Wird von haare.py geladen: python3 haare.py m|f modelle/haare2_m|f.bin anime [stil …]
# Baustein ist die „Zacke“: eine dicke Locke aus mehreren Karten, die zusammen in EINER Spitze enden.
ZS=dict(taper=.10,spitz=.04,kurz=.88,seg=8,wd=.0200,dick=.0055,ab=.42,sp=(0,1,2,3))
def zacken(P,L,feld,lift=.35,grav=.10,aus=.0,hoch=0.,steif=.6,m=5,hb=.0105,wd=.0200,dick=.006,off=.0045,lay=(.35,1.),seg=7,dreh=.0,taper=.10,sp=(0,1,2,3),body=.008,gesicht=True):
    """Zacken ab den Ansätzen P. L = Länge, lift = Abstehen am Ansatz, aus = Spitzen schwingen vom Kopf weg, hoch = Spitzen schwingen nach oben, dreh = seitlicher Bogen"""
    n=len(P);L=np.broadcast_to(np.asarray(L,float),n);st=18;h=(L/st)[:,None];q=P.copy();nr=U(P-C);ly=np.linspace(*lay,n)[rng.permutation(n)];d=U(U(feld(q,P))*(1-lift)+nr*lift);Q=[q.copy()];dz=rng.normal(0,1,n)*dreh
    for i in range(st):
        t=(i+1)/st;nn=U(q-C);f=U(feld(q,P));s=np.cross(nn,d);d=U(d*steif+f*(1-steif)*(1-t)+np.array([0,0,-1.])*grav*t+nn*(aus*t**2)+np.array([0,0,1.])*hoch*t**2+s*(dz*t)[:,None]);q=q+d*h
        v=q-C;r=np.linalg.norm(v,axis=1);mn=rad(q)+off*min(1,i/3+.2)*(.6+1.1*ly);k=(r<mn)&(q[:,2]>.73);q=np.where(k[:,None],C+v/r[:,None]*mn[:,None],q)
        if gesicht:hb_=np.interp(q[:,2],[.60,.70,.73,.78,.84,.87],[.050,.052,.064,.074,.066,.045]);vo=(q[:,1]<-.075)&(q[:,2]<.865)&(np.abs(q[:,0])<hb_);q[:,0]=np.where(vo,np.sign(q[:,0]+1e-6)*(np.abs(q[:,0])*.5+hb_*.5),q[:,0])
        if body:_,ix=bt.query(q,k=4);nb=U(SN[ix].mean(1));hh=((q-SP[ix].mean(1))*nb).sum(1);q=q+nb*(np.clip(body-hh,0,.03)*(q[:,2]<.735))[:,None]
        d=U((q-Q[-1])*.6/h+d*.4);Q.append(q.copy())
    Q=np.stack(Q,1)
    for _ in range(2):Q[:,1:-1]=Q[:,1:-1]*.5+(Q[:,:-2]+Q[:,2:])*.25
    Q=kuerze(Q,laenge(Q)[:,-1],seg);tg=U(np.gradient(Q,axis=1));o=U(Q-C);o=U(o-tg*(o*tg).sum(-1,keepdims=True));sd=np.cross(tg,o);t=np.linspace(0,1,seg+1);pr=np.interp(t,[0,.25,.45,1],[.55,1.,.95,.03])
    R=[];LL=[];N_=[]
    for j in range(m):
        u=(-1+2*j/max(1,m-1))+rng.normal(0,.12,n);v=rng.random(n);e=rng.uniform(.86,1.,n)*(1-.07*np.abs(u))
        X=Q+sd*(u[:,None]*pr*hb)[...,None]+o*(v[:,None]*pr*np.minimum(1,t*5)*dick)[...,None];X=kuerze(X,laenge(X)[:,-1]*e,seg);R.append(X);LL.append(ly*.75+v*.25);N_.append(X-o*.05)
    a=len(cur['N']);karten(np.concatenate(R),wd,np.concatenate(LL),nach=np.concatenate(N_),sp=sp,taper=taper,tilt=.20,ton=.24,ao=(.44,1.),ans=.65)
    # abstehende Zacken bekommen Licht wie der Kopf darunter, sonst werden sie von hinten schwarz
    for j in range(a,len(cur['N'])):v=cur['P'][j];cur['N'][j]=U(cur['N'][j]*.45+U(v-C+[0,0,.02])*SS(.72,.80,v[:,2])[:,None])
def str_(L,off=.012,n=6,hb=.011,beide=False,**kw):
    """Zacken von Hand in der Ansicht von vorn: je Zacke eine Liste (x,Höhe)"""
    for i,p in enumerate(L):vonvorn([(off+.0035*(i%3),n,hb,p)],.0012,beide,**dict(ZS,**kw))
def stirn(T,off=.0115,n=6,hb=.0115,px=0.,**kw):
    """Pony aus Zacken: T = Liste (x am Haaransatz, x der Spitze, Höhe der Spitze[, Breite])"""
    for i,e in enumerate(T):
        x0,x1,z=e[:3];b=(e[3] if len(e)>3 else 1.)*hb;zm=.5*(.872+z);vonvorn([(off+.0035*(i%3),n,b,[(px+(x0-px)*.18,.935),(px+(x0-px)*.66,.905),(x0,.874),(x0+(x1-x0)*.42,zm),(x1,z)])],.001,False,**dict(ZS,**kw))
def spiegel(T):return T+[(-e[0],-e[1])+tuple(e[2:]) for e in T]
def schlaefe(z=.755,x=.082,off=.010,**kw):
    """Strähnen vor den Ohren auf beiden Seiten"""
    str_([[(.045,.925),(.076,.880),(.083,.830),(x,z)],[(.050,.915),(.082,.865),(.088,.820),(x+.008,z+.018)]],off,5,.0085,True,**kw)
def fuell(n=34,l=.060,px=0.,lift=.10):
    """schließt die Lücke zwischen Pony und Schläfe"""
    P=np.r_[rand_(n,26,84,2.),samp(ON&(np.abs(ang(TC)[0])>24)&(np.abs(ang(TC)[0])<80)&(TC[:,2]>.835),n)];zacken(P,l*rng.uniform(.85,1.15,len(P)),lambda q,P:tang(np.stack([sx(P)*.75,np.full(len(q),.10),np.full(len(q),-1.)],-1),q),lift=lift,grav=.3,aus=.08,hb=.0120,wd=.0230,m=4,lay=(.0,.45),off=.003,seg=6)
AZ_=lambda:np.abs(ang(TC)[0])
def rauf(P0,a=.0):return lambda q,P:U(q-C)+np.array([0,a,.6])
def wind(c=(.0,.030,.925),seit=0.,wirr=.45,ab=-.25,fr=52):
    """vom Wirbel weg, dazu ruhig wechselnde Richtung, damit Nachbarn zusammenhalten"""
    ph=rng.random(4)*6.28;f0=wirbel(c)
    def f(q,P):x=P*fr;n=U(q-C);d=f0(q,P)+np.stack([np.sin(x[:,1]+ph[0]+x[:,2]*.7)+seit,np.sin(x[:,0]+ph[1]),.35*np.sin(x[:,0]+x[:,1]+ph[2])+ab],-1)*wirr;return U(d-n*(d*n).sum(1,keepdims=True)*.9)
    return f
LZ=lambda x,a=(.74,.80,.86,.92),b=(.040,.055,.075,.085),s=.14:(lambda P:np.interp(P[:,2],a,b)*x*rng.uniform(1-s,1+s,len(P)))
VOLL=lambda:(TC[:,1]>-.085)|(TC[:,2]>.885)
# ---- Kurz und wild
@st('anwind')
def _():
    # Bild 1: helle, luftige Mähne, Spitzen stehen nach allen Seiten ab, Pony fällt in Zacken zwischen die Augen
    kappe();fuell()
    def f(x):
        g=wind(wirr=.55);P=RT(56,VOLL()&(TC[:,2]<.875));zacken(P,LZ(1.2*x)(P),g,lift=.34,grav=.10,aus=.42,hb=.0185,wd=.0310,dreh=.20,lay=(.1,.7))
        P=RT(50,VOLL()&(TC[:,2]>.86));zacken(P,LZ(1.28*x)(P),g,lift=.42,grav=.0,aus=.34,hoch=.10,hb=.0190,wd=.0320,dreh=.24,lay=(.5,1.))
        P=rand_(26,100,180,2.);zacken(P,.050*x*rng.uniform(.85,1.2,len(P)),lambda q,P:np.stack([P[:,0]*3,np.full(len(q),.25),np.full(len(q),-1.)],-1),lift=.22,aus=.42,grav=.1,hb=.009,m=4)
        z=-.028*(x-1);stirn([(-.060,-.082,.800+z),(-.044,-.056,.806+z),(-.026,-.030,.796+z,1.15),(-.008,-.004,.812+z),(.010,.022,.800+z,1.1),(.030,.044,.792+z,1.1),(.050,.072,.800+z),(.064,.090,.812+z)],.016);schlaefe(.772+z*.6)
    je('anwind',f,.78,1.,1.25)
@st('anschwung')
def _():
    # Bild 3: voller Schopf zur Seite geworfen, Spitzen schwingen in kleinen Haken nach oben
    kappe();fuell()
    def f(x):
        g=wind((-.030,.020,.925),seit=.55,wirr=.40,fr=40);P=RT(58,VOLL()&(TC[:,2]<.88));zacken(P,LZ(1.3*x)(P),g,lift=.24,grav=.30,aus=.55,hb=.0185,wd=.0310,dreh=.16,lay=(.1,.7),seg=8)
        P=RT(44,VOLL()&(TC[:,2]>.865));zacken(P,LZ(1.36*x)(P),g,lift=.40,grav=.10,aus=.30,hoch=.45,hb=.0190,wd=.0320,dreh=.18,lay=(.5,1.),seg=8)
        P=rand_(26,95,180,2.);zacken(P,.058*x*rng.uniform(.85,1.2,len(P)),lambda q,P:np.stack([P[:,0]*3,np.full(len(q),.3),np.full(len(q),-1.)],-1),lift=.2,aus=.5,grav=.2,hb=.009,m=4)
        z=-.026*(x-1);str_([[(-.030,.936),(-.030,.905),(-.006,.872),(.034,.842+z),(.070,.832+z),(.104,.846+z)],[(-.030,.936),(-.040,.900),(-.022,.862),(.014,.830+z),(.052,.815+z),(.090,.822+z)],[(-.032,.934),(-.050,.894),(-.040,.852),(-.008,.818+z),(.026,.806+z)],[(-.034,.934),(-.062,.890),(-.066,.845),(-.050,.806+z)],[(-.036,.932),(-.072,.884),(-.084,.840),(-.092,.800+z)],[(-.028,.938),(-.010,.915),(.026,.885),(.066,.862),(.100,.862)],[(-.028,.938),(.006,.920),(.050,.895),(.086,.870),(.112,.880)]],.017,7,.0130,seg=10);schlaefe(.765+z)
    je('anschwung',f,.78,1.,1.22)
@st('anigel')
def _():
    # Bild 5 Nr. 1 und 2, Bild 9 Nr. 4: Stacheln nach oben und hinten, vorn kurze Zacken in die Stirn, Seiten kurz
    kappe()
    def f(x):
        oben=lambda q,P:U(np.stack([P[:,0]*5.+.25*np.sin(P[:,1]*120+P[:,0]*70),.55+4.*(P[:,1]+.05),np.full(len(q),.62)],-1))
        P=RT(52,TC[:,2]>.872);zacken(P,LZ(.95*x,(.86,.93),(.066,.080))(P),oben,lift=.30,aus=.16,hb=.0180,wd=.0300,grav=-.02,dreh=.22,gesicht=False,lay=(.4,1.))
        P=RT(44,(TC[:,2]<=.885)&(TC[:,2]>.82)&(AZ_()>40));zacken(P,.060*x*rng.uniform(.85,1.15,len(P)),lambda q,P:tang(np.stack([P[:,0]*4,np.full(len(q),1.),np.full(len(q),.10)],-1),q),lift=.26,aus=.34,hb=.0150,wd=.0260,dreh=.2,lay=(.2,.7))
        P=RT(56,(TC[:,2]<=.83)&(AZ_()>55));zacken(P,.038*x**.5*rng.uniform(.85,1.15,len(P)),lambda q,P:tang(np.stack([P[:,0]*2,np.full(len(q),.8),np.full(len(q),-.6)],-1),q),lift=.18,aus=.3,hb=.0110,wd=.0200,grav=.2,dreh=.2,m=4,seg=5,lay=(0,.5))
        z=-.020*(x-1);fuell(24,.036);stirn([(-.062,-.084,.838+z),(-.046,-.060,.846+z),(-.030,-.036,.838+z,1.1),(-.014,-.012,.850+z),(.002,.010,.836+z,1.15),(.018,.032,.848+z),(.036,.054,.838+z,1.1),(.054,.078,.842+z)],.016,hb=.0125)
    je('anigel',f,.72,1.,1.35)
@st('anzotte')
def _():
    # Bild 6: glatt vom Wirbel fallende Stufen, jede Stufe endet in Zacken nach außen, eine breite Spitze auf der Stirn
    kappe();fuell()
    def f(x):
        g=wind((0,.0,.93),wirr=.22);P=RT(52,VOLL()&(TC[:,2]<.87));zacken(P,LZ(1.25*x)(P),g,lift=.14,grav=.34,aus=.62,hb=.0185,wd=.0310,dreh=.12,lay=(.1,.5),seg=8)
        P=RT(32,VOLL()&(TC[:,2]>.865)&(TC[:,2]<.905));zacken(P,.100*x*rng.uniform(.85,1.1,len(P)),g,lift=.20,grav=.20,aus=.60,hb=.0190,wd=.0320,dreh=.12,lay=(.5,.8),seg=8,off=.008)
        P=RT(24,TC[:,2]>.90);zacken(P,.092*x*rng.uniform(.85,1.1,len(P)),g,lift=.24,grav=.06,aus=.48,hb=.0190,wd=.0320,dreh=.12,lay=(.8,1.),seg=8,off=.010)
        P=rand_(24,98,180,2.);zacken(P,.055*x*rng.uniform(.85,1.2,len(P)),lambda q,P:np.stack([P[:,0]*3,np.full(len(q),.2),np.full(len(q),-1.)],-1),lift=.15,aus=.5,grav=.2,hb=.0085,m=4)
        z=-.030*(x-1);str_([[(.004,.938),(.012,.905),(.012,.870),(.002,.835),(-.016,.798+z)],[(.002,.938),(.000,.905),(-.006,.868),(-.018,.835),(-.034,.806+z)],[(.008,.938),(.024,.905),(.030,.868),(.022,.835),(.008,.808+z)],[(-.002,.938),(-.020,.900),(-.036,.860),(-.054,.824),(-.060,.796+z)],[(.014,.938),(.040,.902),(.056,.862),(.064,.825),(.062,.790+z)],[(-.006,.938),(-.040,.896),(-.062,.852),(-.078,.812),(-.084,.780+z)],[(.018,.936),(.056,.890),(.074,.845),(.083,.805),(.086,.775+z)]],.014,7,.0135,seg=9);schlaefe(.750+z)
    je('anzotte',f,.80,1.,1.25)
@st('aneinauge')
def _():
    # Bild 2 und Bild 9 (ein Auge verdeckt): langer Pony fällt schräg über ein Auge
    kappe();fuell()
    def f(x):
        g=wind((.030,.015,.925),seit=-.25,wirr=.18);P=RT(66,VOLL()&(TC[:,2]<.88));zacken(P,LZ(1.25*x)(P),g,lift=.14,grav=.40,aus=.16,hb=.0185,wd=.0310,dreh=.10,lay=(.1,.6),seg=8)
        P=RT(46,VOLL()&(TC[:,2]>.87));zacken(P,.105*x*rng.uniform(.85,1.12,len(P)),g,lift=.20,grav=.16,aus=.24,hb=.0190,wd=.0320,dreh=.12,lay=(.6,1.),seg=8,off=.008)
        P=rand_(24,98,180,2.);zacken(P,.060*x*rng.uniform(.85,1.2,len(P)),lambda q,P:np.stack([-P[:,0]*1,np.full(len(q),.1),np.full(len(q),-1.)],-1),lift=.10,aus=.15,grav=.3,hb=.0085,m=4)
        z=-.035*(x-1);str_([[(.030,.936),(.026,.905),(.006,.868),(-.008,.826),(-.016,.776+z)],[(.030,.936),(.018,.902),(-.010,.862),(-.032,.820),(-.046,.765+z)],[(.028,.936),(.010,.902),(-.016,.858),(-.030,.805),(-.032,.748+z)],[(.028,.936),(.006,.900),(-.028,.856),(-.050,.808),(-.060,.738+z)],[(.028,.936),(-.006,.898),(-.046,.850),(-.066,.795),(-.072,.730+z)],[(.026,.936),(-.020,.896),(-.062,.846),(-.080,.790),(-.084,.738+z)],[(.022,.936),(-.034,.900),(-.072,.856),(-.085,.808),(-.088,.765+z)],[(.020,.936),(-.044,.896),(-.078,.850),(-.088,.800),(-.090,.750+z)],[(.032,.936),(.036,.905),(.024,.868),(.008,.835),(-.008,.806+z)],[(.034,.936),(.046,.902),(.046,.864),(.040,.832),(.032,.808+z)],[(.036,.934),(.060,.892),(.072,.850),(.076,.810),(.076,.778+z)]],.014,7,.0135,seg=10);schlaefe(.755+z)
    je('aneinauge',f,.82,1.,1.25)
@st('antenne')
def _():
    # Bild 9 Nr. 5: kurz und rund, Seitenpony, eine freche Strähne steht oben ab
    kappe();fuell()
    def f(x):
        g=wind((-.020,.015,.925),seit=.25,wirr=.14);P=RT(86,VOLL()&(TC[:,2]<.88));zacken(P,LZ(1.2*x)(P),g,lift=.12,grav=.45,aus=.10,hb=.0125,wd=.0225,dreh=.06,lay=(.1,.6),seg=8)
        P=RT(60,VOLL()&(TC[:,2]>.87));zacken(P,.115*x*rng.uniform(.88,1.1,len(P)),g,lift=.15,grav=.28,aus=.05,hb=.0130,wd=.0230,dreh=.06,lay=(.6,1.),seg=8,off=.008)
        P=rand_(24,98,180,2.);zacken(P,.045*x*rng.uniform(.85,1.2,len(P)),lambda q,P:np.stack([P[:,0]*1,np.full(len(q),.2),np.full(len(q),-1.)],-1),lift=.10,aus=.35,grav=.2,hb=.0085,m=4)
        z=-.028*(x-1);stirn([(-.064,-.082,.790+z),(-.048,-.058,.806+z),(-.030,-.026,.814+z,1.1),(-.010,.004,.818+z,1.1),(.012,.034,.816+z,1.15),(.034,.062,.808+z,1.1),(.056,.086,.796+z)],.013,px=-.022);schlaefe(.758+z)
        t=C+U(np.array([-.02,.01,1.]))*(rad((C+np.array([[-.02,.01,1.]])))[0]);h=.055+.018*x
        for s,l in((1,1.),(1,.62)):locke([t,t+[.004,-.004,.026*l],t+[.016,-.018,h*l],t+[.034,-.040,(h+.004)*l],t+[.046,-.062,(h-.018)*l]],5,.0120,.0060,.004,9,frei=True,taper=.10,spitz=.03,kurz=.9,lay=(.8,1.))
    je('antenne',f,.85,1.,1.25)
@st('anfluegel')
def _():
    # Bild 5 Nr. 11: stachelig, dazu zwei lange Strähnen vor den Schultern
    kappe();fuell()
    def f(x):
        g=wind(wirr=.45);P=RT(74,VOLL()&(TC[:,2]<.875));zacken(P,LZ(.95)(P),g,lift=.32,grav=.14,aus=.40,hb=.0125,wd=.0225,dreh=.18,lay=(.1,.7))
        P=RT(64,VOLL()&(TC[:,2]>.86));zacken(P,LZ(1.)(P),lambda q,P:g(q,P)+np.array([0,.1,.35]),lift=.50,aus=.22,hoch=.1,hb=.0125,wd=.0225,dreh=.2,lay=(.5,1.))
        P=rand_(24,100,180,2.);zacken(P,.050*rng.uniform(.85,1.2,len(P)),lambda q,P:np.stack([P[:,0]*3,np.full(len(q),.25),np.full(len(q),-1.)],-1),lift=.2,aus=.4,hb=.009,m=4)
        stirn([(-.060,-.076,.800),(-.040,-.048,.806),(-.020,-.022,.800,1.15),(.000,.004,.812),(.020,.028,.798,1.1),(.040,.052,.806),(.060,.078,.800)],.015)
        u=x;str_([[(.045,.925),(.080,.880),(.090,.820),(.092,.750),(.084,.690),(.078,.64-.02*u),(.072,.66-.105*u),(.066,.64-.140*u)],[(.050,.920),(.084,.870),(.094,.810),(.096,.745),(.092,.690),(.090,.65-.04*u),(.086,.64-.090*u)]],.013,8,.0165,True,seg=14,nd=.008,wd=.026)
    je('anfluegel',f,.4,1.,1.7)
# ---- Zusammengebunden, vorn mit Pony
SEITPONY=[[(-.020,.936),(.030,.908),(.070,.868),(.085,.820),(.088,.765)],[(-.012,.937),(.045,.905),(.080,.855),(.088,.800),(.088,.750)],[(-.024,.936),(.020,.904),(.060,.862),(.080,.812),(.086,.772)],[(-.030,.936),(-.026,.905),(-.006,.868),(.016,.832),(.034,.796)],[(-.030,.936),(-.016,.902),(.012,.862),(.038,.822),(.056,.782)],[(-.028,.936),(-.004,.900),(.032,.856),(.058,.808),(.070,.760)],[(-.026,.936),(.010,.898),(.052,.848),(.074,.796),(.080,.738)],[(-.032,.936),(-.038,.905),(-.028,.868),(-.014,.835),(.004,.808)],[(-.034,.936),(-.048,.900),(-.050,.862),(-.046,.828),(-.036,.800)],[(-.036,.934),(-.062,.890),(-.074,.845),(-.078,.800),(-.076,.755)]]
def seitpony(off=.012,**kw):
    fuell(26,.050);str_(SEITPONY,off,7,.0130,seg=10,**kw)
GERADE=[(x,x*1.06,.826-abs(x)*.10) for x in np.linspace(-.066,.066,11)]
def geradpony(z=0.,**kw):stirn([(a,b,c+z+rng.normal(0,.002),1.) for a,b,c in GERADE],.010,7,.0098,**dict(dict(taper=.45,spitz=.45,kurz=.92,ab=.6),**kw))
def seitlang(z,off=.012,n=6,hb=.0100,x=.0785,**kw):
    """lange Strähnen vor den Ohren bis zur Höhe z"""
    z-=.028;m=max(z,.70);str_([[(.045,.925),(.076,.875),(x+.002,.820),(x,.5*(.82+m)),(x-.004,m)]+([(.082,.5*(.70+z)),(.072,z)] if z<.69 else [])],off,n,hb,True,seg=12,**kw)
@st('antiefzopf')
def _():
    # Bild 4: lange Fransen ins Gesicht, hinten ein lockerer, zackiger Zopf
    g=schaedel([0,1,.02]);zu(g,190);rohr([g-[0,.006,0],g+[0,.014,.002]],[.0165,.0155],8,ao=.4);seitpony(.013);seitlang(.738,hb=.0140,n=8);P=RT(26,(TC[:,2]>.885)&(TC[:,1]<.03));zacken(P,.085*rng.uniform(.8,1.1,len(P)),zurueck(.3),lift=.18,grav=.0,aus=.12,lay=(.7,1.),off=.008)
    def f(x):
        for i in range(17):
            a=rng.uniform(-1,1);b=rng.random();l=x*rng.uniform(.72,1.05);e=g+np.array([a*.060,.036+.045*b,-.155*l+.030*(1-b)]);locke([g+[a*.004,.010,.004],g+[a*.024,.030+.012*b,-.002+.010*b],g+[a*.046,.044+.030*b,-.055*l],e],6,.0200,.0100,.006,9,taper=.10,spitz=.04,lay=(.3+.5*b,.5+.5*b),frei=True)
        for s in(-1,1):locke([g+[0,.010,.006],g+[s*.020,.035,.030],g+[s*.045,.070,.034],g+[s*.062,.100,.050]],5,.016,.007,.005,8,taper=.1,spitz=.04,frei=True)
    je('antiefzopf',f,.72,1.05,1.75)
def ueberschulter(g,s,z):return [g,g+np.array([s*.012,.012,-.03]),[s*.086,-.012,.665],[s*.084,-.120,.580],[s*.070,-.150,.50],[s*.066,-.150,z]]
@st('anschulter')
def _():
    # Bild 5 Nr. 9 und 12: lockerer langer Zopf über eine Schulter, Spitzen geschwungen
    g=schaedel([.55,.72,-.50]);zu(g,200);rohr([g-[0,.005,0],g+[.006,.010,-.010]],[.0165,.016],8,ao=.4);seitpony();seitlang(.712,hb=.0135,n=8)
    p=ueberschulter(g,1,.36);l=pfad(p,8)[1];schweif(p,46,.026,.023,13,welle=.010,wl=.20,spitz=.30,k=[(l-.20)/l,(l-.09)/l,1],karte=dict(sp=(0,1,5,2)))
@st('anflecht')
def _():
    # Bild 5 Nr. 10 und Bild 8: dicker, lockerer Flechtzopf über eine Schulter, mit Seitenpony
    g=schaedel([.60,.66,-.50]);zu(g,200);seitpony();seitlang(.706,hb=.0135,n=8);je('anflecht',lambda n:zopf([g,g+[.012,.0,-.03],[.088,-.012,.665],[.084,-.125,.58],[.074,-.152,.50],[.070,-.152,.40]][:n],.0195,.07),4,5,6)
@st('anzweizopf')
def _():
    # Bild 7 Nr. 6: zwei Flechtzöpfe, vorn voller Seitenpony
    kappe();gs=[]
    for s in(-1,1):g=schaedel([s*.80,.52,-.46]);gs.append(g);zu(g,120,TC[:,0]*s>-.003,kap=False)
    seitpony();seitlang(.716,hb=.0130,n=8)
    def f(n):
        for s,g in zip((-1,1),gs):zopf([g,g+[s*.012,.0,-.03],[s*.088,-.012,.665],[s*.090,-.130,.57],[s*.086,-.150,.48],[s*.082,-.150,.38]][:n],.0140,.045)
    je('anzweizopf',f,4,5,6)
@st('anzweischweif')
def _():
    # Bild 7 Nr. 7: zwei lockere Zöpfe tief an den Seiten, Spitzen wellig
    kappe();gs=[]
    for s in(-1,1):g=schaedel([s*.84,.40,-.34]);gs.append(g);zu(g,120,TC[:,0]*s>-.003,kap=False)
    seitpony();seitlang(.716,hb=.0130,n=8)
    for s,g in zip((-1,1),gs):
        rohr([g-[s*.004,0,0],g+[s*.012,.004,-.004]],[.0135,.013],8,ao=.4);p=[g,g+[s*.034,.004,-.006],[s*.136,-.030,.700],[s*.130,-.095,.60],[s*.108,-.130,.50],[s*.122,-.135,.40]];l=pfad(p,8)[1];schweif(p,34,.024,.021,12,welle=.010,wl=.15,spitz=.28,k=[(l-.20)/l,(l-.09)/l,1],karte=dict(sp=(0,5,1,2)))
@st('anseitlocken')
def _():
    # Bild 7 Nr. 2: hoher Seitenzopf mit großen Locken, gerader Pony
    g=schaedel([.66,.30,.72]);zu(g,200);a=U(g-C);rohr([g-a*.006,g+a*.014],[.0165,.016],8,ao=.4);geradpony();seitlang(.700,hb=.0125,n=8)
    def f(x):
        for i in range(30):
            b=rng.uniform(-1,1);c=rng.random();l=x*rng.uniform(.75,1.05);locke([g+a*.008,g+a*.040+np.array([.012,b*.018,.016*c]),g+np.array([.050+.045*c,b*.052,.022]),g+np.array([.052+.080*c,b*.072,-.085*l]),g+np.array([.046+.085*c,b*.078,-.200*l])],6,.028,.0130,.010,13,taper=.5,spitz=.35,welle=.0150,wl=.095,sp=(5,6,5),lay=(.25+.5*c,.5+.5*c),frei=True)
    je('anseitlocken',f,.62,1.,1.6)
@st('anseitdutt')
def _():
    # Bild 7 Nr. 8: Dutt schräg oben, Pony und lose Strähnen
    g=schaedel([.66,.22,.84]);zu(g,200);seitpony();seitlang(.690,hb=.0135,n=8);a=U(g-C);je('anseitdutt',lambda R:(dutt(g+a*.012,a,R,2.5,.0140),[locke([g+a*.02,g+a*(R+.012)+np.array([.01,y,.02]),g+a*(R+.018)+np.array([.030,y*2.2,-.01])],4,.013,.006,.004,6,taper=.1,spitz=.04,frei=True) for y in(-.014,.004,.018)]),.030,.039,.048)
@st('anduttpony')
def _():
    # Bild 9 Nr. 11: zwei Dutts mit geteiltem Pony und langen Strähnen vorn
    kappe();gs=[]
    for s in(-1,1):g=schaedel([s*.74,.14,.80]);gs.append(g);zu(g,120,TC[:,0]*s>-.003,kap=False)
    str_([[(.004,.938),(.014,.905),(.026,.870),(.036,.836),(.040,.806)],[(.006,.938),(.022,.902),(.042,.862),(.058,.824),(.066,.790)],[(.002,.938),(.006,.905),(.010,.870),(.014,.842),(.014,.816)],[(.010,.938),(.036,.904),(.064,.862),(.078,.818),(.080,.782)],[(.014,.937),(.050,.900),(.076,.855),(.084,.810),(.086,.765)]],.011,7,.0120,True,seg=9)
    je('anduttpony',lambda v:([dutt(g+U(g-C)*.010,g-C,v[0],2.4,.0115) for g in gs],seitlang(v[1],hb=.0125,n=8)),(.024,.725),(.031,.600),(.038,.470))
# ---- Offen mit Pony
@st('anseite')
def _():
    # Bild 7 Nr. 1, 3 und 5: lang und glatt, Seitenpony fällt über die Stirn, Spitzen leicht geschwungen
    offen([.66,.52,.36],px=-.030,seg=11,n=350,vol=.018,welle=.0045,wl=.24,karte=dict(tilt=.16,taper=.40,sp=(0,1,2)),vorn=60,spitze=dict(aus=.018,ab=.72,innen=.3));seitpony(.021);seitlang(.70,.016)
@st('anpuppe')
def _():
    # Bild 7 Nr. 4, Bild 8 Nr. 1: dichter Pony, oben glatt, unten große Locken
    offen([.72,.69,.65],px=.0,seg=8,n=250,vol=.018,karte=dict(tilt=.16,taper=.5,sp=(0,1,2)),vorn=30,teil=False);geradpony()
    def f(z):
        for s in(-1,1):
            for i in range(21):
                u=i/20;a=np.radians(40+u*136);r=.5+.5*np.sin(i*2.4);sn,cs=s*np.sin(a),-np.cos(a);zz=z+rng.uniform(-.02,.04)+.02*u;w=.085+.020*r
                p=[[sn*.086,-.045+cs*.086,.850],[sn*.096,-.043+cs*.094,.775],[sn*w*1.10,-.030+cs*.088,.700],[sn*w*1.28,-.040+cs*.108,.640]]
                if z<.60:p+=[[sn*w*1.22,-.045+cs*.118,.5*(.640+zz)]]
                p+=[[sn*w*1.10,-.045+cs*.115,zz-.01]];locke(p,7,.030,.0150,.011,15,taper=.62,spitz=.42,welle=.0135,wl=.100,sp=(5,6,5),lay=(.3+.4*r,.6+.4*r),nd=.014)
    je('anpuppe',f,.645,.520,.390)
@st('ankorken')
def _():
    # Bild 9 unten rechts: gerader Pony und Korkenzieherlocken
    offen([.755,.740,.725],px=.0,n=330,vol=.020,seg=9,hint=.35,zj=.006,teil=False,spitze=dict(aus=.008,ab=.6,innen=.9),vorn=30);geradpony()
    def dreh(p,n_,r,wd_):
        c,l=pfad(p,n_*9);c=auflegen(c,r*1.3);t=np.linspace(0,1,len(c));tg=U(np.gradient(c,axis=0));e1=U(np.cross(tg,[.05,1,.1]));e2=np.cross(tg,e1);w=t*n_*6.283;R_2=r*np.interp(t,[0,.12,.7,1],[.55,1,.85,.25]);o=e1*np.cos(w)[:,None]+e2*np.sin(w)[:,None];m=c+o*R_2[:,None]
        h=(wd_*np.interp(t,[0,.1,.85,1],[.6,1,.9,.15])/2)[:,None];P=np.stack([m-tg*h+o*.0012,m+o*.0035,m+tg*h-o*.0010],1);N=np.stack([U(o-tg*.55),o,U(o+tg*.55)],1);uv=np.stack([np.stack([np.full(len(t),(1+x)/8),.06+.80*np.abs((t*n_*.5)%2-1)],-1) for x in(.05,.5,.95)],1);gitter(P,N,uv,np.stack([np.full(len(t),.62),np.full(len(t),1.),np.full(len(t),.80)],1))
        rohr(c,R_2*.66,6,l/.07,ao=.34)
    def f(v):
        z,n_=v
        for s in(-1,1):
            for x,y,d in((.094,-.088,0),(.108,-.045,.02),(.098,.002,.01),(.060,.034,.0),(.020,.044,.015)):dreh([[s*x*.86,y,.800],[s*(x+.004),y-.004,.745],[s*(x+.012),y-.030+.3*y if y<0 else y+.010,.665],[s*(x+.006),y-.050+.3*y if y<0 else y+.022,.5*(.665+z)],[s*(x+.002),y-.052+.3*y if y<0 else y+.026,z+d]],n_,.0200,.0275)
    je('ankorken',f,(.640,5),(.560,8),(.450,11))
