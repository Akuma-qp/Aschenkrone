# Schleime, Geister, Pflanzen und Dämon: geister.py <schleim|geist|banshee|pilz|baumhirte|ranke|daemon>. hand() aus riese.py
exec(open('/tmp/work/bl/riese.py').read().split("if NAME=='troll':")[0])
BP=lambda ns:[a+s for a in ns for s in'lr']
MENSCH=['hips','body','neck','head','jaw']+BP(['ua','fa','ha','th','ca','fo'])
maul=None;fell=None;gewicht=None;reg=lambda p,G:3;tau=.02;aug={};hart=False
winkel=lambda P:np.arctan2(P[...,0],P[...,2])
def menschlich(k,kk=1.):   # Teile eines Zweibeiners verbinden, k = Rundung
    def sd(g):
        d=sm(sm(g['body'],g['hips'],k*1.6),g['neck'],k*1.4);d=sm(d,sm(g['head'],g['jaw'],.008),k);d=sm(d,sm(sm(g['ua'],g['fa'],k*.5),g['ha'],k*.45),k);d=sm(d,sm(sm(g['th'],g['ca'],k*.5),g['fo'],k*.45),k)
        for n in('t1','t2'):
            if n in g:d=sm(d,g[n],.02)
        return d
    return sd
if NAME=='schleim':
    BN=['b0','b1','b2','kern','krone']+BP(['lp'])
    def huelle(P):
        x,y,z=P[...,0],P[...,1],P[...,2];a=winkel(P);r=np.hypot(x,z);w=1+.035*np.sin(a*3+1)+.025*np.sin(a*5)+.05*S(.30,.02,y)*np.cos(a*9)
        d=U([ell(P,(0,.27,0),(.44,.335,.43)),ell(P,(.10,.44,-.04),(.23,.20,.22)),ell(P,(0,.045,0),(.56,.075,.55))],.10);d=d+(1-w)*.30;d=sm(d,rc(P,(.33,.22,.12),(.43,.05,.18),.055,.075),.06);d=sm(d,rc(P,(.27,.25,-.22),(.36,.05,-.34),.05,.07),.06);return np.maximum(d,-y+.0)
    def g(P):
        d=huelle(P);y=P[...,1];x=np.abs(P[...,0]);return dict(b0=np.maximum(d,y-.16),b1=np.maximum(d,np.maximum(.16-y,y-.36)),b2=np.maximum(d,.36-y),lp=np.maximum(d,np.maximum(.30-x,y-.26)))
    sd=lambda g:np.minimum.reduce(list(g.values()))
    def malen(f):f.mx(.60,1);f.mx(.42,S(.28,.02,f.Y)*.6);f.mx(.74,S(.35,.62,f.Y)*.6);f.mx(.50,S(.2,.9,f.no2)*.5)
    def extra(X):
        k=dict(mir=False);X.ball((0,.330,.075),.120,(0,.55,.4),'kern',12,8,cell=2,rg=7,sc=(.86,.92,1.02),**k);X.ball((0,.330,.075),.120,(0,-.2,-1),'kern',10,6,cell=2,rg=7,sc=(.84,.9,1.0),**k)
        X.ball((.043,.318,.150),.034,(.1,0,1),'kern',10,6,cell=1,rg=7,sc=(1,1,.75));X.ball((.043,.318,.165),.0135,(0,0,1),'kern',8,4);X.ball((0,.272,.178),.013,(0,0,1),'kern',6,4,cell=1,rg=7,sc=(1,1.3,.8),**k)
        X.ball((.055,.283,.135),.030,(.5,0,1),'kern',8,5,cell=2,rg=7);X.ball((0,.240,.135),.052,(0,-.1,1),'kern',10,5,cell=2,rg=7,sc=(.95,.55,.9),**k)
        for i in range(5):a=(i-2)*.34;X.horn((np.sin(a)*.050,.246,.135+np.cos(a)*.047),(0,-1,.05),(0,-1,0),.024,.0085,'kern',2,seg=2,sides=5,mir=False)
        t=np.linspace(0,1,9);X.rohr(np.stack([-.25+.26*t,.14+.05*np.sin(t*3),.05-.20*t],-1),np.interp(t,[0,.1,.25,.75,.9,1],[.030,.034,.015,.015,.032,.026]),'b1',2,7,mir=False);X.rohr(np.stack([.10+.18*t,.10+.09*t,.12-.02*t],-1),np.interp(t,[0,.15,.8,1],[.022,.011,.010,.020]),'b1',2,6,mir=False)
        for i in range(3):a=np.linspace(-.3,2.3,9);X.rohr(np.stack([.13*np.cos(a)-.02,.17+.035*i+.02*np.sin(a),-.12-.05*i+.09*np.sin(a)],-1),.0085*np.ones(9),'b1',2,5,mir=False)
        a=np.linspace(0,2*np.pi,25);q=np.stack([.135*np.cos(a),0*a+.625,.135*np.sin(a)-.03],-1);G=dict(ur=(72,46),mir=False)
        for y,r in((.625,.016),(.690,.011)):X.rohr(q*[1,0,1]+[0,y,0],[r]*25,'krone',4,6,**G)
        X.rohr(q*[1.0,0,1.0]+[0,.655,0],[.026]*25,'krone',4,5,flat=.3,**G)
        for i in range(8):b=i/8*2*np.pi;c=A3(.135*np.cos(b),.69,.135*np.sin(b)-.03);X.horn(c,(np.cos(b)*.2,1,np.sin(b)*.2),(np.cos(b)*.2,1,np.sin(b)*.2),.085,.024,'krone',4,seg=2,sides=5,**G);X.ball(c+A3(0,.09,0),.013,(0,1,0),'krone',6,4,cell=4,rg=7,mir=False)
    gold=lambda xx,yy:np.array([226,168,58])*(.78+.22*np.sin(yy*.2+xx*.3))[...,None]
    J=dict(b0=[0,.02,0],b1=[0,.16,0],b2=[0,.36,0],kern=[0,.28,.05],krone=[0,.58,-.03],lp=[.30,.16,0]);box=((-.66,-.012,-.66),(.66,.72,.66));st=.0125;tris=2600;aug=dict(auge=(255,240,190),pupille=None,zelle=gold);rel=(24,.0025,.04,1.);reg=lambda p,G:1;tau=.05
elif NAME in('geist','banshee'):
    ban=NAME=='banshee';BN=['hips','body','neck','head','jaw','s1','s2']+BP(['ua','fa','ha'])
    def tuch(P):   # Umhang: weiter Kegel mit Falten, unten zerfetzt, vorne offen gerafft
        x,y,z=P[...,0],P[...,1],P[...,2];a=winkel(P-A3(0,0,-.03));t=np.clip(1.22-y,0,1.3);r=(.150 if ban else .185)+t*(.17 if ban else .20)+(0 if not ban else -.05*np.exp(-((y-1.02)/.10)**2));f=np.sin(a*9+1.3*np.sin(y*3))*.030+np.sin(a*17+y*5)*.012
        q=np.sqrt((x/1.05)**2+((z+.03+.22*np.clip(.75-y,0,1)**1.5)/.86)**2);d=(q-r-f*np.clip(t*1.5,0,1))*.72;zk=.10+.16*np.abs(np.sin(a*4.5+.6))+.09*np.abs(np.sin(a*11));d=np.maximum(d,zk-y);return np.maximum(d,y-1.36)
    def schaedel(P,x0=1.):
        h=U([ell(P,(0,1.575,.035),(.086,.098,.105)),ell(P,(.038,1.520,.085),(.040,.040,.045)),ell(P,(0,1.490,.095),(.044,.036,.050)),ell(P,(.036,1.572,.118),(.038,.012,.022))],.016)
        h=-sm(-h,ell(P,(.038,1.538,.130),(.025,.024,.034)),.007);h=-sm(-h,np.maximum(ell(P,(.008,1.505,.150),(.011,.020,.020)),-9),.004);h=-sm(-h,ell(P,(.082,1.505,.050),(.022,.030,.040)),.012);return h,U([ell(P,(0,1.425,.085),(.050,.026,.055)),rc(P,(.058,1.475,.030),(.038,1.425,.085),.016,.018)],.01)
    def knochenhand(P):
        l=[ell(P,(.445,.835,.225),(.020,.042,.036))]
        for i in range(4):z=.195+.022*i;l.append(ch(P,[(.445,.805,z),(.452,.755,z+.012),(.440,.705,z+.024),(.415,.665,z+.030)],[.0105,.0085,.0075,.004],k=.004))
        l.append(ch(P,[(.435,.83,.255),(.415,.795,.285),(.395,.755,.292)],[.010,.008,.004],k=.004));return U(l,.006)
    def g(P):
        g={};d=tuch(P);y=P[...,1];g['hips']=np.maximum(d,np.maximum(.72-y,y-.98));g['s1']=np.maximum(d,np.maximum(.42-y,y-.72));g['s2']=np.maximum(d,y-.42);g['body']=np.maximum(d,.98-y);k,j=schaedel(P)
        if ban:
            f=U([ell(P,(0,1.575,.035),(.082,.100,.100)),ell(P,(0,1.485,.075),(.056,.075,.066)),ell(P,(.040,1.510,.080),(.036,.036,.045)),rc(P,(0,1.555,.128),(0,1.515,.152),.011,.014),ell(P,(.034,1.568,.112),(.030,.010,.020))],.022);f=-sm(-f,ell(P,(.034,1.543,.132),(.019,.013,.018)),.008);f=-sm(-f,ell(P,(0,1.458,.130),(.022,.028,.040)),.008);g['head']=f;g['jaw']=ell(P,(0,1.418,.095),(.034,.020,.040));g['neck']=U([rc(P,(0,1.34,-.01),(0,1.46,.03),.046,.042),rc(P,(.02,1.335,.0),(.145,1.325,-.01),.045,.050),ell(P,(0,1.28,.0),(.13,.09,.085))],.03)
        else:
            a=ell(P,(0,1.560,.000),(.158,.185,.190));i=ell(P,(0,1.535,.085),(.112,.148,.190));sp=rc(P,(0,1.66,-.08),(0,1.60,-.30),.10,.012);hd=sm(sm(a,sp,.05),rc(P,(0,1.36,-.02),(0,1.30,0),.18,.21),.06);hd=-sm(-hd,i,.014);hd=np.maximum(hd,-(np.maximum(-P[...,2]+.10,ell(P,(0,1.50,.19),(.105,.150,.20)))));g['neck']=np.minimum(hd+.004*np.sin(winkel(P)*14),rc(P,(0,1.30,.0),(0,1.46,.03),.030,.026));g['head']=k;g['jaw']=j
        # weite Ärmel, innen hohl
        w=.95 if ban else 1.15;g['ua']=U([ell(P,(.165,1.300,-.02),(.070*w,.060,.066)),rc(P,(.185,1.29,-.02),(.330,1.06,.02),.062*w,.066*w)],.03);e=rc(P,(.330,1.06,.02),(.440,.885,.205),.062*w,.098*w);e=np.maximum(e,-rc(P,(.425,.905,.180),(.462,.848,.245),.040*w,.076*w));q=(P-A3(.330,1.06,.02))@(A3(.110,-.175,.185)/np.linalg.norm(A3(.110,-.175,.185)));e=np.maximum(e,q-.262-.035*np.sin(P[...,0]*60)*np.sin(P[...,1]*45));g['fa']=np.minimum(e,rc(P,(.33,1.06,.02),(.443,.850,.215),.018,.014));g['ha']=knochenhand(P)
        return g
    def sd(g):
        t=np.minimum.reduce([g['hips'],g['s1'],g['s2'],g['body']]);t=sm(t,g['neck'],.02 if not ban else .012);t=sm(t,g['ua'],.035);t=sm(t,g['fa'],.012);return np.minimum(np.minimum(t,g['ha']),sm(g['head'],g['jaw'],.004) if not ban else sm(sm(g['head'],g['jaw'],.012),g['neck'],.012))
    def malen(f):
        kn=f.is_('head','jaw','ha');f.mx(.52,1);f.mx(.34,S(-.2,.9,np.sin(winkel(f.V)*9+1.3*np.sin(f.Y*3)))*.6);f.mx(.42,S(.1,.9,f.no2)*.5);f.mx(.68,S(.5,.95,np.sin(f.Y*170)*np.sin(winkel(f.V)*150))*.25)
        c=(.72,.70,.62) if not ban else (.66,.68,.70);f.mx(c,kn);f.mx((.40,.36,.30),kn*S(.1,.9,f.no)*.55);h=f.is_('head','jaw')
        if not ban:
            f.mx((.05,.04,.05),h*f.spot((.038,1.538,.125),(.028,.026,.045))*1.4);f.mx((.06,.05,.05),h*f.spot((.008,1.505,.145),(.012,.020,.025))*1.3);z=np.abs(np.sin(f.X*150))**4*S(.024,.012,np.abs(f.Y-1.452))*(f.Z>.09);f.mx((.12,.09,.07),h*z);f.mx((.08,.06,.06),h*np.exp(-((f.Y-1.452)/.004)**2)*(f.Z>.07));f.mx((.05,.05,.06),f.is_('neck')*S(.15,.05,np.hypot(f.X,f.Y-1.53))*0)
        else:f.mx((.16,.14,.20),h*f.spot((.034,1.543,.125),(.030,.022,.03))*1.1);f.mx((.05,.02,.04),h*f.spot((0,1.458,.125),(.024,.031,.045))*1.6);f.mx((.60,.62,.66),f.is_('neck')*.9);f.mx((.42,.40,.50),h*f.spot((.048,1.490,.09),(.022,.03,.04))*.7)
    def extra(X):
        X.ball((.0365,1.538,.112) if not ban else (.0335,1.543,.120),.0135 if not ban else .0125,(0,0,1),'head',8,5)
        if ban:
            rg=np.random.default_rng(6)
            for i in range(44):
                a=np.pi*(-.80+1.60*(i+.5)/44)+np.pi;y=1.665-.05*(i%3)-.02*rg.random();r=.052+.020*(i%3);v=A3(np.sin(a),0,np.cos(a));L=.62+.30*rg.random();X.feder(A3(0,y,.015)+v*r*A3(1.0,0,1.15),(v[0]*.42,-.55-.35*rg.random(),v[2]*.5-.22),L*.85,.075,rg=8,bone='head',mir=False,up=(v[0]*.8,.6,v[2]*.8),hang=.20,seg=7)
            for i in range(7):X.feder((.012+.012*i,1.668-.004*i,.055),(.5+.10*i,-.15,.35-.12*i),.46,.060,rg=8,bone='head',up=(.3,1,.3),hang=.95,seg=7)
        else:
            for i in range(7):X.horn((-.036+.012*i,1.474,.138-abs(i-3)*.004),(0,-1,.02),(0,-1,0),.019,.0052,'head',2,seg=2,sides=4,mir=False)
        for i in range(9):   # lose Fetzen am Saum
            a=i/9*2*np.pi+.2;v=A3(np.sin(a),0,np.cos(a));X.feder(A3(0,.42,-.10)+v*.27,(v[0]*.35,-1,v[2]*.35-.25),.42,.085,rg=1,bone='s2',mir=False,up=tuple(v),hang=.12,seg=5)
    stoff=lambda xx,yy:np.stack([118*(.75+.25*np.sin(xx*.5+np.sin(yy*.07)))]*3,-1)
    haar=lambda xx,yy:np.stack([150*(.62+.38*np.sin(xx*.9+np.sin(yy*.05)*2)*np.sin(xx*.37+1))]*3,-1);deck=lambda xx,yy:np.clip((1.25-yy/127.)*(.55+.45*np.sin(xx*.8+np.sin(yy*.04)*2)),0,1)
    def fell(p,G):   # hier: wie stark der Stoff nach unten verblasst
        return np.where(np.isin(G,['s1','s2','hips']),.014*S(.62,.12,p[:,1]),0),np.tile([0,-1.,0],(len(p),1))
    J=dict(hips=[0,.98,-.02],body=[0,1.0,-.02],neck=[0,1.36,0],head=[0,1.46,.03],jaw=[0,1.468,.035],s1=[0,.72,-.04],s2=[0,.42,-.10],ua=[.165,1.30,-.02],fa=[.33,1.06,.02],ha=[.443,.85,.215]);box=((-.62,.04,-.62),(.62,1.80,.42));st=.0076;tris=7600;aug=dict(auge=(255,255,255),pupille=None,zelle=haar if ban else stoff);rel=(90,.0012,.06,1.2);tau=.03
    if ban:aug['durch']=deck
    reg=lambda p,G:np.where(np.isin(G,['head','jaw','ha'])|(ban&(G=='neck')),7,1)
elif NAME=='pilz':
    BN=MENSCH;RH=.40
    hut=lambda P:np.maximum(ell(P,(0,.905,-.01),(RH,.300,RH)),-ell(P,(0,.800,-.01),(RH*.985,.135,RH*.985)))
    def g(P):
        g={};x,y,z=P[...,0],P[...,1],P[...,2];a=winkel(P);r=np.hypot(x,z);g['hips']=ell(P,(0,.315,-.01),(.150,.110,.135));g['body']=U([ell(P,(0,.440,.0),(.155,.150,.140)),ell(P,(0,.375,.045),(.145,.120,.125))],.04)
        ri=np.maximum(np.abs(y-.588+.30*np.clip(r-.12,0,1)-.014*np.sin(a*9))-.010,r-.215-.018*np.sin(a*13));g['neck']=np.minimum(ell(P,(0,.575,0),(.125,.075,.115)),ri*.75)
        h=np.maximum(ell(P,(0,.875,-.015),(RH,.300,RH))-.010*np.sin(a*3),.835-.055*S(.12,.38,r)-y);h=np.where(y<.90,h+.006*np.sin(a*44)*S(.36,.30,r),h);st_=rc(P,(0,.60,.0),(0,.86,-.01),.128,.120);br=ell(P,(.050,.742,.100),(.048,.018,.030));no=ell(P,(0,.690,.128),(.022,.028,.026));f=U([st_,br,no],.02);f=-sm(-f,ell(P,(.050,.712,.122),(.026,.022,.030)),.008);g['head']=sm(h,f,.03);g['jaw']=U([ell(P,(0,.610,.055),(.105,.045,.085))],.01)
        g['ua']=rc(P,(.150,.520,.0),(.235,.390,.01),.038,.032);g['fa']=U([rc(P,(.235,.390,.01),(.285,.250,.055),.034,.040)],.01);g['ha']=U([ell(P,(.290,.215,.070),(.034,.040,.040))]+[ch(P,[(.290,.195,.045+.026*i),(.297,.150,.043+.030*i),(.282,.115,.050+.030*i)],[.014,.012,.007]) for i in range(3)]+[rc(P,(.275,.215,.10),(.250,.185,.118),.013,.008)],.010)
        g['th']=rc(P,(.075,.270,.0),(.105,.170,.015),.072,.056);g['ca']=rc(P,(.105,.170,.015),(.112,.070,.0),.054,.050);g['fo']=U([ell(P,(.115,.040,.025),(.062,.042,.085))]+[rc(P,(.115,.030,.05),(.115+.075*np.sin(b),.012,.045+.105*np.cos(b)),.022,.008) for b in(-.9,-.3,.3,.9)]+[rc(P,(.115,.03,0),(.13,.01,-.10),.022,.007)],.015);return g
    sd=menschlich(.030)
    def malen(f):
        r=np.hypot(f.X,f.Z);a=winkel(f.V);H=f.is_('head')*S(.150,.185,r+np.maximum(0,f.Y-.85));o=H*S(-.05,.25,f.N[:,1]);f.mx((.80,.73,.60),1);f.mx((.58,.49,.37),S(.0,.9,f.no2)*.5);f.mx((.60,.50,.37),S(.3,.95,np.sin(a*40+f.Y*8))*.45);f.mx((.38,.33,.22),S(.18,.0,f.Y)*.7);f.mx(.54,o);f.mx(.34,o*S(.32,.40,r)*.7);f.mx(.72,o*S(1.06,1.17,f.Y)*.5);f.mx((.74,.62,.48),H*(1-S(-.05,.25,f.N[:,1])));f.mx((.40,.29,.21),H*(1-S(-.05,.25,f.N[:,1]))*S(.0,.9,np.sin(a*44))*.8)
        h=f.is_('head','jaw');f.mx((.10,.06,.06),h*f.spot((.050,.712,.125),(.032,.026,.03))*1.2);f.mx((.12,.05,.05),h*np.exp(-((f.Y-.640)/.006)**2)*(f.Z>.05))
    def extra(X):
        X.ball((.0485,.712,.112),.0165,(.15,.0,1));rg=np.random.default_rng(4);X.zaehne(.09,.118,4,.020,(1,))
        for i in range(22):
            a=i*2.4;r=RH*np.sqrt((i+.5)/22)*.93;p=X.surf((np.sin(a)*r*.55,.86,np.cos(a)*r*.55),(np.sin(a)*r*1.5,.42,np.cos(a)*r*1.5));n=p-A3(0,.80,0);n/=np.linalg.norm(n);X.ball(p-n*.010,.020+.022*rg.random(),tuple(n),'head',9,4,cell=4,rg=7,mir=False,sc=(1,.75,1))
        for x,y,s in((.12,.36,.05),(.10,.30,.038)):
            q=X.surf((0,y,0),(-1,0,.5));X.rohr([q,q+A3(-.02,.02,.01),q+A3(-.025,s,.012)],[.010,.008,.007],'body',4,6,mir=False);X.ball(q+A3(-.025,s,.012),s*.55,(0,1,0),'body',9,5,cell=4,rg=7,mir=False,sc=(1,.7,1))
    warze=lambda xx,yy:np.array([206,190,158])*(.80+.20*np.sin(xx*.35)*np.sin(yy*.31))[...,None]
    maul=(.640,.075,.10,.128);J=dict(hips=[0,.32,0],body=[0,.35,0],neck=[0,.55,0],head=[0,.60,0],jaw=[0,.640,.03],ua=[.145,.525,0],fa=[.235,.39,.01],ha=[.285,.245,.058],th=[.075,.28,0],ca=[.105,.17,.015],fo=[.112,.07,0]);box=((-.46,-.012,-.46),(.46,1.22,.46));st=.0074;tris=5600;aug=dict(auge=(255,190,70),pupille='rund',zelle=warze);rel=(80,.0015,.08,1.2);reg=lambda p,G:np.where((G=='head')&(np.hypot(p[:,0],p[:,2])+np.maximum(0,p[:,1]-.85)>.165)&(p[:,1]>.80),3,7)
elif NAME=='baumhirte':
    BN=MENSCH
    def rinde(P,d,k=1.):   # tiefe, gedrehte Furchen längs der Glieder
        x,y,z=P[...,0],P[...,1],P[...,2];return d+k*(.024*np.abs(np.sin(x*21+z*17+2.2*np.sin(y*4)))**.7+.006*np.sin(x*47-z*39+3*np.sin(y*9)))-.014*k
    def g(P):
        g={};g['hips']=U([ell(P,(0,.76,-.02),(.215,.16,.18)),rc(P,(.0,.86,0),(.12,.66,.0),.16,.12)],.06);g['body']=U([ell(P,(0,1.16,-.01),(.295,.31,.215)),ell(P,(.0,.92,.0),(.21,.20,.17)),rc(P,(.10,1.30,-.06),(.32,1.40,-.03),.15,.12),rc(P,(-.02,.80,.12),(.10,1.32,.17),.045,.035),rc(P,(.12,.85,.05),(.24,1.28,.10),.055,.045)],.06);g['neck']=rc(P,(0,1.36,.0),(0,1.52,.06),.17,.14)
        h=U([ell(P,(0,1.60,.08),(.140,.185,.140)),rc(P,(0,1.72,.04),(0,1.86,-.02),.11,.075),rc(P,(.02,1.665,.200),(.115,1.700,.165),.030,.038),rc(P,(0,1.635,.200),(0,1.555,.275),.028,.020),ell(P,(.085,1.575,.150),(.045,.045,.050))],.03);h=-sm(-h,ell(P,(.060,1.628,.195),(.034,.024,.045)),.010);g['head']=h;g['jaw']=U([ell(P,(0,1.445,.135),(.105,.060,.090))]+[rc(P,(x,1.43,.17),(x*1.4+.01,1.22-.35*x,.20),.026,.006) for x in(.0,.045,.085)],.02)
        g['ua']=U([ell(P,(.36,1.38,-.02),(.13,.12,.125)),rc(P,(.38,1.36,-.02),(.52,1.02,.0),.092,.072),rc(P,(.42,1.40,-.06),(.55,1.60,-.14),.040,.014)],.04);g['fa']=U([rc(P,(.52,1.02,.0),(.57,.66,.10),.080,.092),rc(P,(.55,.92,.0),(.70,1.02,-.10),.026,.008)],.04)
        l=[ell(P,(.575,.60,.12),(.070,.085,.085))]
        for i in range(4):z=.060+.044*i;l.append(ch(P,[(.580,.55,z),(.605,.45,z*1.15),(.585,.34,z*1.3),(.545,.25,z*1.35)],[.030,.025,.018,.007]))
        l.append(ch(P,[(.545,.60,.18),(.500,.52,.235),(.480,.44,.25)],[.028,.020,.007]));g['ha']=U(l,.016)
        g['th']=U([rc(P,(.125,.72,-.01),(.195,.42,.03),.130,.100)],.03);g['ca']=U([rc(P,(.195,.42,.03),(.215,.12,.0),.098,.108),rc(P,(.16,.45,.09),(.17,.12,.10),.034,.045)],.03);g['fo']=U([ell(P,(.22,.07,.02),(.12,.07,.13))]+[ch(P,[(.22,.07,.03),(.22+.14*np.sin(b),.045,.03+.17*np.cos(b)),(.22+.22*np.sin(b+.25),.012,.03+.27*np.cos(b+.25))],[.052,.034,.010]) for b in(-.8,-.15,.5,1.3,2.3,-2.4)],.03)
        return {k:rinde(P,v,.45 if k in('ha','jaw') else .7 if k=='head' else 1.) for k,v in g.items()}
    sd=menschlich(.050)
    def malen(f):
        x,y,z=f.X,f.Y,f.Z;u=np.abs(np.sin(x*21+z*17+2.2*np.sin(y*4)));f.mx((.40,.31,.22),1);f.mx((.17,.12,.085),S(.45,.95,u)*.85);f.mx((.55,.47,.37),S(.30,.02,u)*.5);f.mx((.28,.22,.17),S(.0,.9,f.no2)*.5);m=S(.30,.85,f.N[:,1]+.45*f.no+.25*f.no2);f.mx((.24,.33,.11),m*.9);f.mx((.38,.46,.18),m*S(.3,.8,np.sin(x*90)*np.sin(z*83+y*20)+.3)*.6);f.mx((.60,.60,.48),S(.80,.97,np.sin(x*13+4)*np.sin(y*11)*np.sin(z*14+1)+.45)*.5)
        h=f.is_('head','jaw');f.mx((.05,.035,.03),h*f.spot((.060,1.628,.19),(.040,.030,.05))*1.3);f.mx((.06,.04,.03),h*np.exp(-((y-1.500)/.010)**2)*(z>.10)*(f.aX<.11));f.mx((.25,.33,.13),f.is_('jaw')*S(1.42,1.36,y)*.7)
    def extra(X):
        X.ball((.0585,1.628,.176),.0215,(.05,.0,1));rg=np.random.default_rng(12)
        def ast(p,d,L,r,bone,tief,mir):
            n=6;d=A3(*d);d/=np.linalg.norm(d);c=[A3(*p)]
            for i in range(n):d=d+rg.normal(size=3)*.16+A3(0,.05,0);d/=np.linalg.norm(d);c.append(c[-1]+d*L/n)
            X.rohr(c,np.linspace(r,r*.35,n+1),bone,4,5,mir=mir,ur=(5,50));c=np.array(c)
            if tief:
                for i in(2,4,5):ast(c[i],d*.6+rg.normal(size=3)*.8+A3(0,.25,0),L*.58,r*.5,bone,tief-1,mir)
            for i in range(2,n+1):
                for _ in range(4 if tief else 5):
                    e=rg.normal(size=3);e*=1.25;e[1]=e[1]*.5;X.feder(c[i],tuple(d*.4+e),.078+.035*rg.random(),.066,rg=8,bone=bone,mir=mir,up=(rg.normal()*.5,1,rg.normal()*.5),hang=.25,seg=2)
        ast((.05,1.82,.0),(.75,1,-.05),.60,.040,'head',1,True);ast((.0,1.84,-.03),(-.05,1,-.35),.50,.040,'head',1,False);ast((.06,1.78,-.06),(.8,.6,-.7),.55,.032,'head',1,True)
        ast((.52,1.56,-.13),(.7,.9,-.3),.26,.018,'ual',0,True);ast((.66,.995,-.08),(.9,.4,-.3),.18,.012,'fal',0,True);ast((.18,1.40,-.17),(.3,1,-.9),.30,.028,'body',0,True)
        for i in range(5):q=X.surf((.0,1.0+.09*i,0),(-.8,0,-.5+.3*i));X.ball(q,.045-.004*i,(-.8,.3,-.3+.3*i),'body',9,4,cell=4,rg=7,mir=False,sc=(1,.35,1))
    def bild(xx,yy):   # links Rinde, rechts Laub: Blatt mit Adern über die ganze Breite bei Bereich 8
        u=np.abs(xx-64)/58;v=.72+.28*np.clip(np.abs(np.sin((yy-u*30)*.22))*2,0,1);v=np.where(u<.05,1.15,v);b=np.stack([v*92,v*128,v*46],-1);return b
    def deck(xx,yy):u=np.abs(xx-64)/58;return ((u<.98-.18*np.abs(np.sin(yy*.28)))&(yy<126))*1.
    maul=(1.500,.10,.115,.215);J=dict(hips=[0,.80,0],body=[0,.88,0],neck=[0,1.36,.0],head=[0,1.50,.05],jaw=[0,1.500,.08],ua=[.35,1.38,-.02],fa=[.52,1.02,0],ha=[.57,.66,.10],th=[.13,.74,0],ca=[.195,.42,.03],fo=[.215,.12,0]);box=((-.78,-.012,-.36),(.78,1.96,.38));st=.0098;tris=8200;aug=dict(auge=(255,190,70),pupille=None,zelle=bild,durch=deck);rel=(30,.0035,.08,1.5)
elif NAME=='ranke':
    BN=['st0','st1','st2','head','jaw']+BP(['va1','va2','va3','vb1','vb2','vb3'])
    VA=[(.13,.06,.12),(.36,.20,.24),(.44,.50,.30),(.32,.78,.42),(.40,.96,.58)];VB=[(.13,.06,-.12),(.40,.16,-.24),(.50,.46,-.30),(.40,.74,-.22),(.47,.95,-.12)]
    def glatt(p,n=22):
        p=np.array(p,float);t=np.linspace(0,len(p)-1,n);c=np.array([np.interp(t,range(len(p)),p[:,i]) for i in range(3)]).T
        for _ in range(4):c[1:-1]=(c[:-2]+2*c[1:-1]+c[2:])/4
        return c
    def g(P):
        g={};y=P[...,1];g['st0']=U([ell(P,(0,.05,0),(.24,.085,.23)),rc(P,(0,.03,0),(0,.30,-.05),.115,.085)]+[ch(P,[(.10*np.sin(a),.05,.10*np.cos(a)),(.27*np.sin(a),.045,.27*np.cos(a)),(.42*np.sin(a+.2),.0,.42*np.cos(a+.2))],[.050,.032,.008]) for a in(.0,.65,1.3,1.95,2.6,3.14)],.03);g['st1']=rc(P,(0,.30,-.05),(0,.58,-.09),.085,.070);g['st2']=rc(P,(0,.58,-.09),(0,.80,.0),.070,.062)
        q=P-A3(0,.90,.13);n=.010*np.cos(P[...,0]*70);o=np.maximum(ell(q,(0,.0,.03),(.185,.165,.225)),-(q[...,1]+.012-.10*np.clip(q[...,2],0,1)));o=np.maximum(o,-ell(q,(0,-.012,.05),(.150,.115,.190)));u=np.maximum(ell(q,(0,-.01,.03),(.175,.140,.215)),q[...,1]+.026-.02*np.clip(q[...,2],0,1));u=np.maximum(u,-ell(q,(0,-.012,.05),(.140,.095,.180)));g['head']=np.minimum(o,np.maximum(ell(P,(0,.86,-.02),(.10,.11,.10)),0-9))+n*.4;g['jaw']=u+n*.4
        for k,V in(('va',VA),('vb',VB)):
            c=glatt(V);r=np.interp(np.linspace(0,1,len(c)),[0,.5,1],[.052,.034,.008]);m=len(c)
            for i,(a,b) in enumerate(((0,8),(7,15),(14,m-1))):g['%s%d'%(k,i+1)]=np.minimum.reduce([rc(P,c[j],c[j+1],r[j],r[j+1]) for j in range(a,b)])
        return g
    def sd(g):
        d=sm(sm(g['st0'],g['st1'],.03),g['st2'],.03);d=sm(d,sm(g['head'],g['jaw'],.012),.03)
        for k in('va','vb'):d=sm(d,np.minimum.reduce([g[k+c] for c in'123']),.03)
        return d
    def malen(f):
        q=f.V-A3(0,.90,.13);f.mx((.30,.42,.19),1);f.mx((.18,.27,.12),S(.0,.9,f.no2)*.6);f.mx((.42,.52,.26),S(.4,.95,f.no)*.4);f.mx((.27,.20,.12),f.is_('st0')*S(.22,.08,f.Y)*.9);f.mx((.44,.24,.26),S(.55,.95,f.Y)*f.is_('va3','vb3','va2','vb2')*.6);h=f.is_('head','jaw');inn=h*(ell(q,(0,-.012,.05),(.158,.122,.197))<.004);f.mx((.62,.12,.17),inn);f.mx((.34,.03,.08),inn*S(.12,-.05,q[:,2]));f.mx((.80,.52,.42),inn*S(.75,.95,np.sin(q[:,0]*90)*np.sin(q[:,2]*85)+.2)*.7);f.mx((.55,.26,.24),h*(1-inn)*S(.10,.25,q[:,2])*.55);f.mx((.20,.30,.12),h*(1-inn)*S(.6,1,np.cos(q[:,0]*70))*.5)
    def extra(X):
        for up in(1,0):   # Reißzähne am Rand der Falle
            for i in range(11):
                a=(i-5)*.27;R=(.176,.214) if up else (.166,.204);p=A3(np.sin(a)*R[0],.90+(-.010+.10*np.cos(a)*.2 if up else -.026),.16+np.cos(a)*R[1]);X.horn(p,(np.sin(a)*.25,-1 if up else 1,.45*np.cos(a)),(-np.sin(a)*.3,-1 if up else 1,-.25),.082 if i%2 else .058,.0095,'head' if up else 'jaw',2,seg=4,sides=5,mir=False)
        for i in range(12):a=i/12*2*np.pi;v=A3(np.cos(a),np.sin(a),0);X.feder(A3(0,.905,-.02)+v*.115,(v[0],v[1],-.10+.12*(i%2)),.27-.05*(i%2),.135,rg=2,bone='head',mir=False,up=(0,0,1),hang=-.35,seg=5)
        for i,(y,a) in enumerate(((.10,.5),(.14,2.1),(.12,3.6),(.16,5.0),(.42,1.2),(.52,4.0))):v=A3(np.sin(a),.35,np.cos(a));X.feder(A3(0,y,-.03)+v*.06,tuple(v),.34 if y<.3 else .20,.15 if y<.3 else .09,rg=8,bone='st0' if y<.3 else 'st1',mir=False,up=(0,1,0),hang=.35,seg=5)
        for k,V in(('va',VA),('vb',VB)):
            c=glatt(V)
            for j in range(2,20):a=j*2.1;d=c[j+1]-c[j];d/=np.linalg.norm(d);u=np.cross(d,A3(0,.3,1));u/=np.linalg.norm(u);w=np.cross(d,u);n=u*np.cos(a)+w*np.sin(a);r=np.interp(j/21,[0,.5,1],[.052,.034,.008]);X.horn(c[j]+n*r*.7,tuple(n+d*.3),tuple(n*.4+d),.062-.0018*j,.0115-.0003*j,'%s%dl'%(k,1 if j<8 else 2 if j<15 else 3),2,seg=3,sides=5)
        for i in range(6):a=i*1.9;p=X.surf((0,.34+.08*i,-.07 if i<4 else -.03),(np.sin(a),0,np.cos(a)));X.horn(p,(np.sin(a),.3,np.cos(a)),(np.sin(a),1,np.cos(a)),.055,.012,'st1' if i<3 else 'st2',2,seg=3,sides=5,mir=False)
    def blatt(xx,yy):u=np.abs(xx-64)/58;v=.70+.30*np.clip(np.abs(np.sin((yy-u*34)*.20))*2,0,1);return np.stack([np.where(u<.05,1.2,v)*150]*3,-1)
    J=dict(st0=[0,.02,0],st1=[0,.30,-.05],st2=[0,.58,-.09],head=[0,.82,.0],jaw=[0,.885,-.02]);J.update({k+str(i+1):[float(round(q,3)) for q in glatt(V)[n]] for k,V in(('va',VA),('vb',VB)) for i,n in enumerate((0,7,14))});box=((-.62,-.012,-.50),(.62,1.12,.66));st=.0072;tris=6800;aug=dict(zelle=blatt);rel=(80,.0016,.10,1.2);tau=.012
else:
    BN=MENSCH+['t1','t2']
    def g(P):
        g={};g['hips']=ell(P,(0,.70,-.02),(.125,.105,.105));g['body']=U([ell(P,(0,1.02,-.01),(.185,.170,.125)),ell(P,(0,.83,.0),(.115,.150,.095)),ell(P,(.080,1.06,.075),(.090,.066,.050)),ell(P,(.10,1.13,-.05),(.12,.075,.075)),ell(P,(.034,.90,.080),(.030,.028,.022)),ell(P,(.034,.83,.078),(.030,.028,.022))],.03);g['neck']=rc(P,(0,1.13,-.01),(0,1.27,.05),.075,.062)
        h=U([ell(P,(0,1.355,.070),(.086,.096,.102)),ell(P,(.036,1.372,.140),(.040,.014,.026)),rc(P,(0,1.355,.150),(0,1.318,.182),.013,.020),ell(P,(.050,1.312,.115),(.032,.030,.040)),ell(P,(0,1.290,.125),(.050,.028,.050))],.018);h=-sm(-h,ell(P,(.038,1.348,.152),(.022,.013,.020)),.007);e=rc(P,(.080,1.350,.05),(.195,1.430,-.03),.030,.004,1,.4);e=-sm(-e,rc(P,(.09,1.360,.062),(.185,1.425,-.018),.018,.002,1,.5),.005);g['head']=sm(h,e,.015);g['jaw']=U([ell(P,(0,1.245,.100),(.058,.034,.070)),rc(P,(0,1.240,.150),(0,1.205,.172),.022,.007)],.012)
        g['ua']=U([ell(P,(.215,1.10,-.02),(.072,.066,.070)),rc(P,(.23,1.08,-.02),(.305,.86,-.035),.052,.038),ell(P,(.262,.985,.005),(.038,.065,.040))],.02);g['fa']=U([rc(P,(.305,.86,-.035),(.350,.63,.055),.040,.028),ell(P,(.320,.80,-.015),(.042,.070,.044))],.02);g['ha']=hand(P,(.355,.575,.075),.044,.150,.8)
        g['th']=U([rc(P,(.080,.68,-.02),(.130,.42,.075),.086,.052)],.02);g['ca']=U([rc(P,(.130,.42,.075),(.132,.18,-.09),.050,.026),ell(P,(.131,.35,.015),(.038,.070,.045))],.02);g['fo']=U([rc(P,(.132,.18,-.09),(.133,.055,-.02),.027,.030),ell(P,(.133,.035,.035),(.044,.034,.070))]+[rc(P,(.133,.03,.05),(.133+.055*(i-1),.020,.125),.020,.014) for i in range(3)],.014);g['t1']=ch(P,[(0,.68,-.09),(0,.55,-.24),(0,.40,-.33)],[.036,.028,.022]);g['t2']=ch(P,[(0,.40,-.33),(0,.28,-.45),(0,.30,-.60),(0,.40,-.70)],[.022,.017,.013,.010]);return g
    sd=menschlich(.032)
    def malen(f):
        f.mx((.52,.17,.11),1);f.mx((.34,.09,.07),S(.0,.9,f.no2)*.6);f.mx((.66,.27,.16),f.is_('body')*S(.05,.12,f.Z)*.5);f.mx((.10,.065,.06),f.is_('ha','fo','t2')*.9+f.is_('fa')*S(.80,.66,f.Y)*.85+f.is_('ca')*S(.36,.24,f.Y)*.85);r=np.abs(np.sin(f.X*24+2*np.sin(f.Y*17+f.Z*9)))*np.abs(np.sin(f.Y*21+2*np.sin(f.Z*15+f.X*8)));f.mx((.14,.06,.05),S(.10,.02,r)*(1-f.is_('head','jaw'))*.8);h=f.is_('head','jaw');f.mx((.38,.09,.07),h*.4);f.mx((.09,.04,.04),h*f.spot((.038,1.348,.148),(.030,.018,.03))*1.2);f.mx((.10,.03,.03),h*np.exp(-((f.Y-1.274)/.0045)**2)*(f.Z>.10));f.mx((.24,.05,.04),h*S(1.42,1.45,f.Y)*.6)
    def haut(xx,yy):v=np.abs(np.sin(xx*.05+np.sin(yy*.07)*1.4))*np.abs(np.sin(yy*.06+np.sin(xx*.09)));k=.62+.25*np.clip(1-v*5,0,1)+.06*np.sin(xx*1.1);return np.stack([k*150,k*52,k*34],-1)
    def extra(X):
        X.ball((.0365,1.348,.143),.0145,(.12,.0,1));X.zaehne(.135,.166,4,.024,(1,));bo=lambda a,b,n,k:np.array([a+(b-a)*t+A3(0,1,0)*k*np.sin(t*np.pi) for t in np.linspace(0,1,n)])
        c=np.array([(.050,1.425,.095),(.095,1.500,.085),(.150,1.560,.030),(.165,1.650,-.030),(.135,1.735,-.040)]);t=np.linspace(0,4,14);c=np.array([np.interp(t,range(5),c[:,i]) for i in range(3)]).T
        for _ in range(2):c[1:-1]=(c[:-2]+2*c[1:-1]+c[2:])/4
        X.rohr(c,np.interp(t,[0,2,4],[.034,.024,.002])*(1+.07*np.sin(t*13)),'head',1,8);X.horn((0,1.440,.125),(0,1,.5),(0,1,-.2),.06,.014,'head',1,seg=3,sides=5,mir=False)
        for q in range(4):z=.075+.044*(-.72+1.45*q/3);L=.150*(1-.18*abs(q-1.2)/4);X.horn((.365-L*.24,.540-L*.93,z+.02),(-.3,-1,.1),(-.9,-.7,.1),.058,.0085,'hal',1,seg=4,sides=5)
        for i in range(3):X.horn((.133+.055*(i-1),.022,.125),(0,.2,1),(0,-.8,.8),.040,.010,'fol',1,seg=3,sides=5)
        for i in range(7):q=X.surf((0,1.18-.07*i,-.02),(0,.2,-1));X.horn(q+A3(0,0,.01),(0,.5,-1),(0,.1,-1),.060-.004*i,.012,'body' if i<6 else 'hips',1,seg=3,sides=5,mir=False)
        X.horn((0,.40,-.70),(0,.9,-.5),(0,.6,-1),.10,.030,'t2',1,seg=3,sides=4,mir=False)
        def riss(p0,pts,bone,d):   # glühende Risse
            for a,b in zip(pts[:-1],pts[1:]):A=X.surf(A3(*p0)+A3(a[0],a[1],0),d);B=X.surf(A3(*p0)+A3(b[0],b[1],0),d);X.rohr([A,(A+B)/2,B],[.0050,.0068,.0050],bone,0,5,rg=5,ur=(56,4),vr=(938,3))
        riss((0,1.02,0),[(.0,-.13),(.018,-.06),(.004,.0),(.030,.05),(.075,.075),(.12,.06)],'body',(0,0,1));riss((0,1.02,0),[(.030,.05),(.045,.10),(.040,.135)],'body',(0,0,1));riss((0,.98,0),[(.10,.06),(.135,.0),(.11,-.07)],'body',(0,0,1));riss((.262,.98,0),[(.0,.05),(.012,.0),(-.004,-.06)],'ual',(.3,0,1));riss((.325,.78,0),[(-.01,.06),(.008,.0),(.0,-.06)],'fal',(.3,0,1));riss((.108,.56,0),[(.0,.07),(.018,.02),(-.008,-.05)],'thl',(.2,0,1));riss((.0,1.02,0),[(.03,.10),(.075,.03),(.04,-.06)],'body',(0,0,-1))
        Sx,E_,H_=A3(.085,1.12,-.105),A3(.36,1.34,-.24),A3(.60,1.30,-.20);F=[A3(1.02,1.02,-.30),A3(.86,.78,-.36),A3(.58,.66,-.36)]
        X.armrohr(bo(Sx,E_,6,.02),np.linspace(.032,.022,6),cell=1);X.armrohr(bo(E_,H_,6,.02),np.linspace(.022,.016,6),cell=1);fi=[bo(H_,f,9,.05) for f in F]
        for f in fi:X.armrohr(f,np.linspace(.012,.004,9),cell=1,sides=5)
        X.armrohr(np.array([H_,H_+A3(.0,.05,.02),H_+A3(-.01,.10,.05)]),[.013,.009,.002],cell=1,sides=5)
        def uvs(a,b):q=np.zeros((a,b,2));q[...,0]=(518+116*np.linspace(0,1,b)[None,:])/1024;q[...,1]=(902+116*np.linspace(0,1,a)[:,None])/1024;return q
        for a,b in((0,1),(1,2)):
            P=np.array([[fi[a][i]*(1-s)+fi[b][i]*s for s in np.linspace(0,1,6)] for i in range(9)]);t=np.linspace(0,1,9)[:,None,None];k=np.sin(np.linspace(0,1,6)*np.pi)[None,:,None];P=H_+(P-H_)*(1-.20*k*t);P[...,2]-=.03*(k*np.sin(t*np.pi))[...,0];X.fluegel(P,uvs(9,6))
        lead=np.r_[bo(Sx,E_,5,.02),bo(E_,H_,5,.02)[1:]];tr=np.r_[bo(A3(.07,.86,-.12),A3(.32,.82,-.28),5,0),bo(A3(.32,.82,-.28),F[2],5,0)[1:]];s_=np.linspace(0,1,7);P=np.array([[l*(1-s)+q*s for l,q in zip(lead,tr)] for s in s_]);P[:,:,2]-=.04*np.sin(s_*np.pi)[:,None];P[:,8]=fi[2][np.linspace(0,8,7).round().astype(int)];X.fluegel(P,uvs(7,9))
    maul=(1.274,.105,.060,.170);J=dict(hips=[0,.72,-.02],body=[0,.78,-.01],neck=[0,1.14,-.01],head=[0,1.28,.04],jaw=[0,1.274,.075],ua=[.205,1.10,-.02],fa=[.305,.86,-.035],ha=[.350,.62,.06],th=[.085,.69,-.02],ca=[.130,.42,.07],fo=[.132,.17,-.085],t1=[0,.68,-.09],t2=[0,.40,-.33],w1=[.085,1.12,-.105],w2=[.36,1.34,-.24],w3=[.60,1.30,-.20]);box=((-.46,-.012,-.76),(.46,1.50,.26));st=.0066;tris=6400;aug=dict(auge=(255,200,70),pupille='schlitz',zelle=haut,gelenk=(.36,.60));rel=(75,.0018,.12,1.4)
if fell:aug['fell']=fell
if maul:aug['maul']=maul
bau(NAME,g,sd,box,st,tris,malen,rel,BN,J,extra=extra,reg=reg,tau=tau,**aug)
