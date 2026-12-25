# Gegner in Menschengestalt: menschen.py <goblin|ork|skelett|zombie|mumie|kobold|grauzwerg>
# Gleiche 19 Knochen und gleiche Reihenfolge wie die Figur "mensch", damit M.char sie bewegt und Waffen in der Hand sitzen
exec(open('/tmp/work/bl/werk.py').read())
BN=['pelvis','spine','chest','neck','head']+[a+s for a in('clav','uarm','larm','hand','thigh','calf','foot') for s in'lr']
wi=lambda P:np.arctan2(P[...,0],P[...,2])
def gelenke(pel,spi,che,nec,hea,cl,ua,la,ha,pa,th,ca,fo,bo):
    q=lambda v:{'l':list(v),'r':[-v[0],v[1],v[2]]};return dict(pelvis=list(pel),spine=list(spi),chest=list(che),neck=list(nec),head=list(hea),clav=q(cl),uarm=q(ua),larm=q(la),hand=q(ha),palm=q(pa),thigh=q(th),calf=q(ca),foot=q(fo),boden=bo)
MJ=gelenke((0,.13,.007),(0,.28,-.016),(0,.34,-.024),(0,.686,.015),(0,.783,.047),(.023,.611,.027),(.209,.582,.022),(.372,.391,.019),(.504,.265,.207),(.541,.225,.272),(.110,.124,-.004),(.149,-.305,.031),(.196,-.746,.019),-.834)
def faust(P,h,p,r):   # Faust um den Griff: Handrücken und vier gekrümmte Finger
    h,p=A3(*h),A3(*p);d=(p-h)/np.linalg.norm(p-h);inn=A3(-.55,-.60,.10);inn-=d*(inn@d);inn/=np.linalg.norm(inn);q=np.cross(d,inn);q/=np.linalg.norm(q);l=[rc(P,h,h+d*np.linalg.norm(p-h)*.55,r*.62,r*.82),ell(P,p-inn*r*.35,(r*.92,)*3)]
    for i in range(4):o=p+q*(i-1.5)*r*.50+d*r*.25;l.append(ch(P,[o-inn*r*.25,o+d*r*.75+inn*r*.10,o+d*r*.70+inn*r*.85,o-d*r*.10+inn*r*.95],[r*.32,r*.31,r*.28,r*.22],k=.004))
    b=p-q*r*.9-d*r*.35;l.append(ch(P,[b,b+d*r*.8+inn*r*.55,b+d*r*1.2+inn*r*1.0+q*r*.5],[r*.34,r*.30,r*.24],k=.004));return U(l,r*.14)
def zehen(P,f,bo,b,L,n=4,k=1.):   # nackter Fuß
    x,y,z=f;h=(y-bo);l=[rc(P,(x,y,z),(x,bo+h*.42,z+.01),b*.62,b*.80),ell(P,(x,bo+.030,z-.035),(b*.62,.034,.045)),ell(P,(x,bo+.036,z+L*.45),(b*.95,.038,L*.50))]
    for i in range(n):q=i/(n-1)*2-1;a=q*.30*k;l.append(rc(P,(x+b*q*.72,bo+.026,z+L*.75),(x+b*q*.78+np.sin(a)*L*.4,bo+.016,z+L*(1.14-.07*abs(i-.8))),.021*b/.045,.015*b/.045))
    return U(l,.014)
def glied(P,a,b,r0,rm,r1,t=.35,off=(0,0,0)):   # Glied mit Muskelbauch
    a,b=A3(*a),A3(*b);m=a+(b-a)*t+A3(*off);return U([rc(P,a,m,r0,rm),rc(P,m,b,rm,r1)],min(r0,r1)*.6)
def kopf0(P,c,s):   # menschlicher Schädel als Grundform, c = Mitte
    x,y,z=c;return U([ell(P,(x,y+.028*s,z-.012*s),(.078*s,.092*s,.098*s)),ell(P,(x,y-.052*s,z+.030*s),(.060*s,.070*s,.070*s))],.03*s)
def verbinden(k):
    def sd(g):
        t=sm(sm(g['pelvis'],g['spine'],k*1.6),g['chest'],k*1.6);t=sm(t,g['clav'],k*1.2);t=sm(t,g['neck'],k);t=sm(t,g['head'],k*.5);a=sm(sm(g['uarm'],g['larm'],k*.5),g['hand'],k*.4);b=sm(sm(g['thigh'],g['calf'],k*.5),g['foot'],k*.4);return sm(sm(t,a,k),b,k*.9)
    return sd
fell=None;reg=lambda p,G:0;aug={};tau=.018;k_=.03;scale=2.4
def adern(f,w,c):f.mx(c,.30*w*S(.80,.99,np.sin(f.X*38+2*np.sin(f.Y*23+f.Z*9))*np.sin(f.Y*29+2*np.sin(f.Z*21+f.X*7))+.30))
leder=lambda f,w:(f.mx((.36,.35,.33),w),f.mx((.24,.23,.21),w*S(.1,.9,f.no2)*.5),f.mx((.50,.48,.45),w*S(.6,.95,f.no)*.25))
saum=lambda P,n,b:b*np.abs((wi(P)*n/6.283*2)%2-1)+b*.5*np.sin(wi(P)*n*1.7+1)
if NAME in('goblin','kobold','grauzwerg'):
    kob,gr=NAME=='kobold',NAME=='grauzwerg'
    J=gelenke((0,.0,-.02),(0,.13,-.045),(0,.21,-.05),(0,.440,.05),(0,.490,.125),(.03,.43,.0),(.185,.415,.0),(.335,.215,-.02),(.455,.035,.135),(.487,-.012,.195),(.095,.0,-.015),(.165,-.33,.075),(.175,-.735,-.02),-.834);bo=-.834;H=A3(0,.655,.135)
    def g(P):
        g={};x,y,z=P[...,0],P[...,1],P[...,2];g['pelvis']=U([ell(P,(0,.01,-.02),(.125,.095,.105)),ell(P,(.055,-.03,-.075),(.065,.070,.060))],.03);g['spine']=U([ell(P,(0,.13,.0),(.125 if not gr else .15,.115,.115))],.03);g['chest']=U([ell(P,(0,.30,-.035),(.158,.140,.120)),ell(P,(.070,.335,.045),(.078,.055,.050)),ell(P,(.075,.40,-.085),(.095,.070,.065))],.035);g['clav']=ell(P,(.150,.405,-.012),(.080,.052,.066));g['neck']=rc(P,(0,.40,-.02),(0,.50,.115),.074,.060);V=A3(0,-.065,.045);P=P-V;x,y,z=P[...,0],P[...,1],P[...,2]
        c=H
        if kob:   # Kobold: Schnauze wie ein Hund, lange Ohren nach hinten
            h=U([ell(P,(0,.685,.115),(.105,.100,.115)),rc(P,(0,.655,.19),(0,.625,.335),.062,.036,1.05),ell(P,(0,.640,.352),(.024,.019,.018)),rc(P,(0,.600,.17),(0,.590,.312),.050,.030,1.1),rc(P,(.025,.725,.195),(.085,.735,.165),.020,.016),ell(P,(.070,.655,.170),(.040,.036,.050))],.022)
            h=-sm(-h,ell(P,(.047,.700,.215),(.024,.017,.026)),.008);h=-sm(-h,np.maximum(np.maximum(ell(P,(0,.609,.27),(.080,.0070,.11)),-(z-.20)),-h-.012),.003);e=rc(P,(.075,.735,.075),(.200,.800,-.085),.042,.007,1,.45);e=-sm(-e,rc(P,(.090,.744,.080),(.185,.794,-.062),.026,.003,1,.5),.005);h=sm(h,e,.018)
        elif gr:   # Grauzwerg: knorriger Kopf ohne Ohren, tiefe Augenhöhlen, Wurzelbart kommt später dazu
            h=U([ell(P,(0,.690,.105),(.118,.125,.120)),rc(P,(.0,.725,.215),(.090,.735,.175),.026,.030),rc(P,(0,.69,.215),(0,.640,.285),.026,.034),ell(P,(.070,.640,.170),(.050,.050,.055)),ell(P,(0,.585,.155),(.080,.050,.080)),rc(P,(.03,.79,.08),(.055,.90,.02),.045,.012),rc(P,(-.03,.79,.05),(-.02,.86,-.02),.040,.010)],.022);h=-sm(-h,ell(P,(.050,.688,.215),(.030,.024,.040)),.010);h=-sm(-h,ell(P,(0,.612,.235),(.050,.010,.050)),.006)
        else:
            h=U([ell(P,(0,.700,.105),(.115,.102,.125)),rc(P,(.0,.722,.222),(.085,.732,.180),.020,.024),rc(P,(0,.705,.225),(0,.655,.330),.021,.027),rc(P,(0,.655,.330),(0,.622,.322),.026,.018),ell(P,(.024,.648,.302),(.021,.018,.024)),ell(P,(.070,.645,.175),(.044,.038,.050)),ell(P,(0,.595,.175),(.076,.044,.080)),rc(P,(0,.580,.225),(0,.545,.262),.026,.012)],.020)
            h=-sm(-h,ell(P,(.048,.692,.218),(.025,.018,.028)),.008);h=-sm(-h,np.maximum(ell(P,(0,.604-.0,.225),(.078,.0065,.075)),-(z-.16)),.004);e=rc(P,(.085,.700,.085),(.335,.790,-.045),.052,.006,1,.40);e=-sm(-e,rc(P,(.115,.712,.092),(.315,.785,-.028),.034,.003,1,.45),.006);h=sm(h,e,.018)
        g['head']=h;P=P+V;x,y,z=P[...,0],P[...,1],P[...,2];g['uarm']=U([glied(P,(.180,.410,-.01),(.335,.215,-.02),.048,.050,.034,.35,(.01,.01,.02)),ell(P,(.185,.40,-.005),(.056,.056,.058))],.02);g['larm']=glied(P,(.335,.215,-.02),(.452,.038,.132),.036,.046,.026,.30);g['hand']=faust(P,(.455,.035,.135),(.487,-.012,.195),.047)
        g['thigh']=glied(P,(.090,-.02,-.015),(.165,-.33,.075),.078,.074,.048,.35,(.01,0,.02));g['calf']=U([glied(P,(.165,-.33,.075),(.175,-.735,-.02),.048,.054,.029,.30,(0,0,-.03))],.02);g['foot']=zehen(P,(.175,-.735,-.02),bo,.046,.135)
        if not gr:   # Lederweste und Schurz mit ausgefranstem Rand
            v=np.maximum(sm(g['chest'],sm(g['spine'],g['clav'],.03),.04)-.013,np.maximum(.075+saum(P,7,.018)-y,y-.445));v=np.maximum(v,-(np.abs(x)-.035-.10*np.clip(y-.16,0,1))*np.where(z>0,1,-1)*1.);g['chest']=np.minimum(g['chest'],np.where(z>0,v,np.maximum(g['chest']-.013,.075+saum(P,7,.018)-y)))
        w=.02*np.sin(wi(P)*8);r=np.hypot(x/1.05,(z+.02)/.92);s_=np.maximum(np.abs(r-.142-.16*np.clip(.03-y,0,.4)+w*np.clip(.05-y,0,.3)*3)-.010,np.maximum(y-.055,-.175-saum(P,6,.05)-y));g['pelvis']=np.minimum(g['pelvis'],s_);g['pelvis']=np.minimum(g['pelvis'],np.maximum(np.abs(np.hypot(x/1.10,(z+.018)/.95)-.143)-.014,np.abs(y-.048)-.024))
        if gr:g={q:v+.010*np.abs(np.sin(x*31+z*23+2*np.sin(y*7)))+.005*np.sin(x*63-z*51+4*np.sin(y*13))-.007 for q,v in g.items()}
        return g
    def rg_(p,G):
        r=np.hypot(p[:,0]/1.05,(p[:,2]+.02)/.92);sh=(G=='pelvis')&(r>.128+.16*np.clip(.03-p[:,1],0,.4)*.9)&(p[:,1]<.076);we=np.isin(G,['chest','clav'])&(sd_(p)>-.004)&(kern(p)>.006) if not gr else np.zeros(len(p),bool);return np.where(sh&(p[:,1]>.022),3,np.where(sh,2,np.where(we,1,0)))
    def kern(p):   # Abstand zur nackten Brust
        P=np.c_[np.abs(p[:,0]),p[:,1:]];b=U([ell(P,(0,.30,-.035),(.158,.140,.120)),ell(P,(.070,.335,.045),(.078,.055,.050)),ell(P,(.075,.40,-.085),(.095,.070,.065))],.035);return sm(b,sm(ell(P,(0,.13,.0),(.125,.115,.115)),ell(P,(.150,.405,-.012),(.080,.052,.066)),.03),.04)
    sd_=lambda p:np.zeros(len(p))-0.;reg=rg_
    def malen(f):
        h=f.is_('head');f.mx(.60,1);f.mx(.46,S(.0,.9,f.no2)*.6);f.mx(.72,f.is_('chest','spine')*S(.02,.10,f.Z)*.5);adern(f,1,.38);f.mx(.40,f.is_('hand','foot')*.45);R=rg_(f.V,f.gi)
        if gr:u=np.abs(np.sin(f.X*31+f.Z*23+2*np.sin(f.Y*7)));f.mx((.46,.42,.36),1);f.mx((.22,.19,.16),S(.5,.95,u)*.8);f.mx((.34,.46,.20),S(.25,.8,f.N[:,1]+.4*f.no)*.95);f.mx((.60,.62,.52),S(.8,.97,np.sin(f.X*23)*np.sin(f.Y*19)*np.sin(f.Z*21)+.4)*.4)
        leder(f,(R==1)*1.);leder(f,(R==2)*1.);f.mx((.17,.11,.07),(R==3)*1.);f.mx((.62,.50,.26),(R==3)*(np.hypot(f.X,f.Y-.048)<.026)*(f.Z>0))
        f.Y=f.Y+.065;f.Z=f.Z-.045
        f.mx((.62,.40,.34) if not gr else (.3,.2,.15),h*f.spot((0,.650,.335),(.03,.035,.03))*(.45 if not kob else 0));f.mx((.12,.08,.07),h*f.spot((.048,.692,.216) if not kob else (.047,.700,.214),(.034,.022,.035))*1.1);f.mx((.10,.04,.04),h*np.exp(-((f.Y-(.604 if not kob else .612))/.006)**2)*(f.Z>.17)*(f.aX<.08));f.mx((.66,.42,.38),h*(f.aX>.13)*S(-.1,.5,f.N[:,2])*.5)
        if kob:f.mx((.10,.08,.08),h*f.spot((0,.640,.358),(.026,.022,.022))*1.4);f.mx(.80,h*(f.Z>.2)*(f.Y<.63)*.5)
    def extra(X0):
        V=A3(0,-.065,.045)
        class X:   # alles am Kopf mit verschoben
            ball=lambda p,*a,**k:X0.ball(A3(*p)+V,*a,**k);horn=lambda p,*a,**k:X0.horn(A3(*p)+V,*a,**k);rohr=lambda q=None,*a,c=None,**k:X0.rohr(np.asarray(c if q is None else q,float)+V,*a,**k) if q is not None else X0.rohr(np.asarray(c,float)+V,**k);surf=lambda p,d:X0.surf(A3(*p)+V,d)-V;rand=lambda y,z,s:X0.rand(y+V[1],z+V[2],s)
        a=(.0455,.692,.207) if not kob else (.0450,.700,.202)
        if gr:a=(.0475,.688,.195)
        X.ball(a,.0165,(.20,-.05,1));c='head'
        if kob:
            for i in range(6):z=.225+.017*i;X.horn((X.rand(.612,z,.08)-.004,.615,z),(.2,-1,0),(0,-1,0),.017,.0042,c,2,seg=3,sides=4)
        elif not gr:
            for i in range(5):x=.010+.013*i;z=.262-.010*i-.006*i*i*.5;X.horn((x,.612,z-.006),(0,-1,.2),(0,-1,0),.024 if i%2 else .016,.0050,c,2,seg=3,sides=4)
            X.horn((.040,.592,.236),(.1,1,.35),(0,1,0),.045,.0085,c,2,seg=4,sides=5)
        if gr:
            rg=np.random.default_rng(3)
            for i in range(13):x=(i-6)*.014;p=X.surf((x,.60,.15),(x*3,-.35,1));n=6;d=A3(x*2,-1,.35);q=[p-A3(0,0,.01)]; [q.append(q[-1]+(d+rg.normal(0,.35,3))*.030) for _ in range(n)];X.rohr(q,np.linspace(.0095,.002,n+1),c,2,4,rg=6,mir=False)
            X=X0
            for i in range(30):b=rg.uniform(-2.6,2.6);y=rg.uniform(.30,.47);p=X.surf((0,y,-.03),(np.sin(b),.25,np.cos(b)));X.feder(p-A3(np.sin(b),0,np.cos(b))*.01,(np.sin(b)*.6,.35,np.cos(b)*.6),.10,.045,rg=8,bone='chest',mir=False,up=(0,1,0),hang=.6,seg=3)
        X=X0
        for i in range(4):q=i/3*2-1;an=q*.30;X.horn((.175+.046*q*.78+np.sin(an)*.054,bo+.020,-.02+.135*(1.14-.07*abs(i-.8))+.008),(0,.2,1),(0,-1,.6),.030,.0085,'footl',1,seg=3,sides=5)
        if not gr:
            t=np.linspace(-1.1,1.1,9);X.rohr([X.surf((0,.40-.05*np.cos(a),0),(np.sin(a),0,np.cos(a)))+A3(0,0,.004) for a in t],[.0045]*9,'chest',1,4,mir=False)
            for i in range(5):a=(i-2)*.24;p=X.surf((0,.355,0),(np.sin(a),0,np.cos(a)));X.horn(p+A3(0,.0,.006),(0,-1,.25),(0,-1,0),.040,.0085,'chest',2,seg=3,sides=5,mir=False)
    if gr:
        def moos(xx,yy):u=np.abs(xx-64)/58;return np.stack([(.6+.4*np.sin(xx*.9)*np.sin(yy*.35))*c for c in(96,122,52)],-1)
        aug.update(zelle=moos,durch=lambda xx,yy:((np.abs(xx-64)/58<.95-.5*np.abs(np.sin(yy*.35)))&(yy<120))*1.)
    aug['auge']=(250,200,60) if not gr else (170,255,170);aug['pupille']='schlitz' if not gr else None;box=((-.56,-.846,-.24),(.56,.90,.47));st=.0068;tris=6200;rel=(75 if not gr else 40,.0007 if not gr else .003,.10,1.2)
elif NAME=='ork':
    J=gelenke((0,.10,.0),(0,.25,-.02),(0,.33,-.03),(0,.630,.03),(0,.690,.095),(.04,.60,.0),(.265,.570,.0),(.430,.335,-.01),(.560,.165,.160),(.600,.110,.235),(.130,.10,.0),(.185,-.33,.045),(.215,-.735,.0),-.834);bo=-.834
    def g(P):
        g={};x,y,z=P[...,0],P[...,1],P[...,2];g['pelvis']=U([ell(P,(0,.09,.0),(.185,.115,.145)),ell(P,(.08,.04,-.075),(.085,.09,.075))],.03);g['spine']=U([ell(P,(0,.25,.01),(.185,.140,.150)),ell(P,(.045,.22,.115),(.045,.038,.028)),ell(P,(.045,.30,.118),(.045,.036,.028))],.025);g['chest']=U([ell(P,(0,.46,-.02),(.245,.180,.165)),ell(P,(.105,.500,.105),(.115,.082,.060)),ell(P,(.12,.58,-.10),(.15,.10,.085)),ell(P,(.15,.42,-.11),(.10,.14,.06))],.035);g['clav']=ell(P,(.215,.590,-.02),(.115,.075,.090));g['neck']=rc(P,(0,.58,-.02),(0,.700,.075),.130,.100);P=P-A3(0,-.055,.030);x,y,z=P[...,0],P[...,1],P[...,2]
        h=U([ell(P,(0,.870,.070),(.105,.112,.122)),rc(P,(0,.875,.180),(.082,.885,.150),.026,.028),ell(P,(0,.810,.190),(.036,.026,.030)),rc(P,(0,.860,.175),(0,.818,.200),.018,.026),ell(P,(.075,.815,.135),(.045,.040,.055)),ell(P,(0,.755,.130),(.092,.058,.092)),ell(P,(0,.735,.190),(.062,.036,.042)),ell(P,(.085,.745,.080),(.040,.050,.060))],.022);h=-sm(-h,ell(P,(.047,.850,.178),(.024,.016,.026)),.007);h=-sm(-h,np.maximum(ell(P,(0,.773,.190),(.066,.0060,.060)),-(z-.12)),.004);e=rc(P,(.100,.855,.055),(.185,.900,.0),.032,.006,1,.42);e=-sm(-e,rc(P,(.110,.860,.063),(.172,.893,.012),.020,.003,1,.5),.005);g['head']=sm(h,e,.015);P=P+A3(0,-.055,.030);x,y,z=P[...,0],P[...,1],P[...,2]
        g['uarm']=U([glied(P,(.265,.565,-.01),(.430,.335,-.01),.088,.092,.062,.40,(.0,.0,.02)),ell(P,(.275,.560,-.005),(.108,.100,.104)),ell(P,(.345,.455,-.055),(.060,.090,.055))],.03);g['larm']=glied(P,(.430,.335,-.01),(.556,.170,.156),.066,.086,.046,.32);g['hand']=faust(P,(.560,.165,.160),(.600,.110,.235),.068)
        g['thigh']=U([glied(P,(.125,.07,.0),(.185,-.33,.045),.122,.116,.074,.35,(.01,0,.025))],.03);g['calf']=glied(P,(.185,-.33,.045),(.215,-.735,.0),.076,.086,.046,.30,(0,0,-.035))
        x0,y0,z0=.215,bo,.0;s=U([ell(P,(x0,bo+.048,z0-.030),(.058,.058,.062)),ell(P,(x0,bo+.046,z0+.075),(.068,.050,.105)),rc(P,(x0,-.735,z0),(x0,bo+.05,z0),.062,.062)],.02);g['foot']=np.maximum(s,bo+.002-y)
        g['calf']=np.minimum(g['calf'],np.maximum(glied(P,(.185,-.33,.045),(.215,-.735,.0),.076,.086,.046,.30,(0,0,-.035))-.020-.006*np.sin(y*95+x*20),np.maximum(y+.50+.012*np.sin(wi(P-A3(.2,0,.02))*9),-.80-y)))   # Fellgamaschen
        r=np.hypot(x/1.12,z/.95);w=.02*np.sin(wi(P)*7);s_=np.maximum(np.abs(r-.188-.14*np.clip(.10-y,0,.5)+w*np.clip(.1-y,0,.35)*3)-.012,np.maximum(y-.135,-.245-saum(P,7,.045)-y));g['pelvis']=np.minimum(g['pelvis'],s_);g['pelvis']=np.minimum(g['pelvis'],np.maximum(np.abs(np.hypot(x/1.14,z/.97)-.186)-.019,np.abs(y-.128)-.036))
        g['larm']=np.minimum(g['larm'],np.maximum(glied(P,(.430,.335,-.01),(.556,.170,.156),.066,.086,.046,.32)-.013,np.maximum((P-A3(.430,.335,-.01))@(A3(.126,-.165,.166)/.266)-.235,.075-(P-A3(.430,.335,-.01))@(A3(.126,-.165,.166)/.266))));return g
    AX=A3(.126,-.165,.166)/.266
    def reg(p,G):
        r=np.hypot(p[:,0]/1.12,p[:,2]/.95);a=np.c_[np.abs(p[:,0]),p[:,1:]];sh=(G=='pelvis')&(r>.176+.14*np.clip(.10-p[:,1],0,.5)*.9)&(p[:,1]<.168);s=(a-A3(.430,.335,-.01))@AX;ar=np.char.startswith(G.astype(str),'larm')&(s>.073)&(s<.237);st_=np.char.startswith(G.astype(str),'foot')|(np.char.startswith(G.astype(str),'calf')&(p[:,1]<-.49));return np.where(sh&(p[:,1]>.090),3,np.where(sh,2,np.where(ar,3,np.where(st_,3,0))))
    def malen(f):
        h=f.is_('head');f.mx(.58,1);f.mx(.44,S(.0,.9,f.no2)*.6);f.mx(.68,f.is_('chest','spine')*S(.05,.16,f.Z)*.5);adern(f,1,.40);f.mx(.42,f.is_('hand')*.4);R=reg(f.V,f.gi);leder(f,(R==2)*1.);w=(R==3)*1.;f.mx((.25,.16,.10),w);f.mx((.14,.09,.06),w*S(0,.9,f.no2)*.6);fu=w*f.is_('calf');f.mx((.42,.34,.26),fu);f.mx((.22,.17,.13),fu*S(.2,.9,np.sin(f.Y*95+f.X*20)*.5+.5*np.sin(f.X*170+f.Z*130)))
        f.mx((.46,.43,.40),w*f.is_('pelvis')*(np.hypot(f.X,f.Y-.128)<.045)*(f.Z>0));f.mx((.12,.08,.07),h*f.spot((.047,.795,.210),(.032,.020,.035))*1.1);f.mx((.10,.04,.04),h*np.exp(-((f.Y-.718)/.006)**2)*(f.Z>.16)*(f.aX<.07));f.mx((.55,.36,.33),h*f.spot((0,.690,.235),(.055,.018,.03))*.4);f.mx((.80,.20,.16),f.is_('chest','spine','head')*(np.abs(f.X-.09-.10*np.sin(f.Y*6))<.012)*(f.Z>.05)*(f.Y>.42)*.65*(f.Y<.60))
    def extra(X):
        X.ball((.0445,.795,.198),.0145,(.15,-.05,1));X.horn((.040,.707,.242),(.25,1,.45),(.05,1,-.1),.066,.0145,'head',2,seg=6,sides=7)
        for x in(.010,.024):X.horn((x,.713,.252-x*.3),(0,1,.1),(0,1,0),.020,.006,'head',2,seg=2,sides=5)
        rg=np.random.default_rng(5)
        for i in range(46):   # Kriegerschopf
            t=i/45;a=-.55+1.9*t;p=A3((rg.random()-.5)*.030,.815+.108*np.cos(a),.100-.118*np.sin(a));X.feder(p,(rg.normal()*.22,np.cos(a)*1.0+.2,-np.sin(a)-.45),.17+.10*t,.075,rg=8,bone='head',mir=False,up=(1,0,.2),hang=.45+.4*t,seg=5)
        # Schulterplatte aus Eisen mit Dornen (links), Riemen quer über die Brust
        ce=A3(.285,.585,-.005)
        for q in range(3):
            ne=A3(np.cos(1.15-.62*q),np.sin(1.15-.62*q),0);pr=[ce+ne*.136*np.cos(b)+A3(0,0,.132*np.sin(b)) for b in np.linspace(-1.25,1.25,9)]
            X.rohr(pr,[.050-.003*q]*9,'clavl',1,6,flat=.22,mir=False,nor=[ne*np.cos(b)+A3(0,0,np.sin(b)) for b in np.linspace(-1.25,1.25,9)])
        for i in range(3):b=(i-1)*.75;X.horn(ce+A3(.056,.122,0)*np.cos(b)+A3(0,0,.122*np.sin(b)),(.35,1,.5*np.sin(b)),(.3,1,.4*np.sin(b)),.085,.021,'clavl',2,seg=4,sides=6,mir=False)
        for i in range(12):a=i*2.4;p=X.surf((0,-.30-.004*i,0) if 0 else (.198,-.505-.02*(i%3),.02),(np.sin(a),0,np.cos(a)),.2);X.feder(p,(np.sin(a)*.4,-1,np.cos(a)*.4),.10,.05,rg=8,bone='calfl',up=(np.sin(a),0,np.cos(a)),hang=.1,seg=3)
    haar=lambda xx,yy:np.stack([150*(.62+.38*np.sin(xx*.9+np.sin(yy*.05)*2)*np.sin(xx*.37+1))]*3,-1);aug.update(zelle=haar,durch=lambda xx,yy:np.clip((1.75-yy/110.)*(.62+.38*np.sin(xx*.8+np.sin(yy*.04)*2)),0,1),auge=(230,90,30),pupille='rund');box=((-.70,-.846,-.27),(.70,1.00,.36));st=.0080;tris=6800;rel=(70,.0008,.10,1.3);k_=.036
elif NAME=='skelett':
    J=MJ;bo=-.834
    kn=lambda P,a,b,r,e:U([rc(P,a,b,r,r),ell(P,a,(e,)*3),ell(P,b,(e*.92,)*3)],.014)
    def g(P):
        g={};x,y,z=P[...,0],P[...,1],P[...,2]
        be=U([ell(P,(.085,.165,-.020),(.075,.085,.040)),ell(P,(.050,.095,.035),(.050,.026,.030)),ell(P,(.095,.075,-.010),(.040,.060,.036)),ell(P,(0,.140,-.055),(.050,.075,.028))],.018);g['pelvis']=-sm(-be,ell(P,(.078,.185,.018),(.050,.060,.030)),.010)
        wb=lambda y0,y1,n,z0,z1:np.minimum.reduce([U([ell(P,(0,y0+(y1-y0)*i/(n-1),z0+(z1-z0)*i/(n-1)),(.023,.0125,.021)),rc(P,(0,y0+(y1-y0)*i/(n-1),z0+(z1-z0)*i/(n-1)-.015),(0,y0+(y1-y0)*i/(n-1)-.014,z0+(z1-z0)*i/(n-1)-.045),.007,.004)],.006) for i in range(n)])
        g['spine']=np.minimum(wb(.195,.345,6,-.042,-.040),rc(P,(0,.19,-.045),(0,.35,-.042),.013,.013));rib=[]
        for i in range(9):
            t=i/8;yb=.575-.030*i;a=.075+.092*np.sin(min(1,t*1.5+.22)*1.5);b=.072+.045*np.sin(min(1,t*1.3+.25)*1.5);zc=-.045+b*.62;sl=.42+.30*t;q=np.sqrt((x/a)**2+((z-zc)/b)**2);dr=np.abs(q-1)*(a*b)**.5;dy=(y-(yb-sl*(z-zc+b)*.55-.02*np.abs(x)/a));d=np.sqrt(dr**2+(dy*.85)**2)-.0088
            if i>6:d=np.maximum(d,z-zc-.02+.05*(i-7))
            rib.append(np.maximum(d,(z-.110) if i<7 else z-9))
        g['chest']=np.minimum(np.minimum(np.minimum.reduce(rib),wb(.365,.640,10,-.045,-.012)),U([rc(P,(0,.535,.055),(0,.415,.085),.020,.016,1,.5),ell(P,(0,.545,.050),(.030,.022,.012)),rc(P,(0,.42,.085),(0,.375,.082),.010,.004)],.008));g['chest']=np.minimum(g['chest'],rc(P,(0,.36,-.045),(0,.64,-.014),.012,.012))
        g['clav']=np.minimum(ch(P,[(.020,.560,.050),(.100,.590,.035),(.190,.590,.0)],[.0125,.0095,.013]),U([ell(P,(.105,.490,-.092),(.052,.075,.009)),rc(P,(.075,.560,-.090),(.190,.590,-.020),.011,.015),rc(P,(.09,.42,-.095),(.13,.55,-.085),.010,.008)],.010))
        g['neck']=np.minimum(wb(.650,.720,3,-.005,.022),rc(P,(0,.64,-.012),(0,.75,.035),.012,.012))
        c=A3(0,.828,.055);h=U([ell(P,c+A3(0,.020,-.012),(.080,.090,.102)),ell(P,c+A3(.036,-.034,.048),(.036,.036,.042)),ell(P,c+A3(0,-.062,.058),(.040,.032,.046)),ell(P,c+A3(.034,.012,.074),(.036,.012,.022)),rc(P,c+A3(.055,-.030,.062),c+A3(.078,-.018,.0),.010,.008)],.014)
        h=-sm(-h,ell(P,c+A3(.034,-.014,.088),(.0235,.022,.036)),.006);h=-sm(-h,ell(P,c+A3(.007,-.044,.104),(.010,.019,.022)),.003);h=-sm(-h,ell(P,c+A3(.080,-.045,.010),(.024,.026,.040)),.012)
        k=U([ch(P,[c+A3(.066,-.040,-.005),c+A3(.060,-.095,.012),c+A3(.030,-.120,.075),c+A3(0,-.122,.088)],[.010,.014,.0145,.016]),ell(P,c+A3(0,-.108,.080),(.032,.014,.018))],.008);g['head']=np.minimum(h,k)
        g['uarm']=kn(P,(.209,.582,.022),(.372,.391,.019),.0125,.0235);a,b=A3(.372,.391,.019),A3(.504,.265,.207);o=A3(.010,.008,-.008);g['larm']=np.minimum(kn(P,a+o,b+o*.9,.0088,.014),kn(P,a-o,b-o*.9,.0080,.015))
        h0,p=A3(.504,.265,.207),A3(.541,.225,.272);d=(p-h0)/np.linalg.norm(p-h0);inn=A3(-.55,-.60,.10);inn-=d*(inn@d);inn/=np.linalg.norm(inn);q=np.cross(d,inn);l=[ell(P,h0+d*.012,(.019,.016,.019))]
        for i in range(4):o=(i-1.5)*.0150;s0=h0+d*.022+q*o*.7;s1=p+q*o*1.2-inn*.010;l+=[rc(P,s0,s1,.0058,.0066),rc(P,s1,s1+d*.030+inn*.006,.0066,.0055),rc(P,s1+d*.030+inn*.006,s1+d*.026+inn*.032,.0056,.0050),rc(P,s1+d*.026+inn*.032,s1+d*.004+inn*.038,.005,.0036)]
        b_=h0+d*.02-q*.022;l+=[rc(P,b_,b_+d*.030+inn*.014-q*.006,.0066,.0066),rc(P,b_+d*.030+inn*.014-q*.006,b_+d*.055+inn*.034,.006,.0040)];g['hand']=np.minimum.reduce(l)
        g['thigh']=U([rc(P,(.150,.110,-.004),(.149,-.29,.028),.0165,.0175),ell(P,(.110,.124,-.004),(.024,.024,.024)),rc(P,(.110,.124,-.004),(.152,.105,-.004),.014,.018),ell(P,(.149,-.300,.028),(.034,.024,.030))],.010);g['calf']=np.minimum(U([rc(P,(.149,-.335,.028),(.194,-.735,.018),.0155,.0115),ell(P,(.149,-.332,.028),(.032,.018,.026)),ell(P,(.196,-.742,.018),(.019,.018,.020)),ell(P,(.149,-.312,.064),(.017,.019,.010))],.010),rc(P,(.176,-.345,.010),(.214,-.74,.008),.0070,.0070))
        l=[ell(P,(.198,bo+.028,-.022),(.020,.026,.030)),ell(P,(.198,bo+.052,.030),(.024,.018,.034))]
        for i in range(5):e=(i-2)*.013;l+=[rc(P,(.198+e*.6,bo+.042,.050),(.202+e*1.3,bo+.016,.112-abs(i-1)*.004),.0070,.0072),rc(P,(.202+e*1.3,bo+.016,.115),(.203+e*1.5,bo+.010,.150-abs(i-.6)*.007),.0064,.0042)]
        g['foot']=np.minimum.reduce(l);w=.022*np.sin(wi(P)*7);r=np.hypot(x/1.04,(z+.005)/.84)   # zerrissener Lendenschurz
        s_=np.maximum(np.abs(r-.132-.12*np.clip(.16-y,0,.5)+w*np.clip(.16-y,0,.4)*2.6)-.0085,np.maximum(y-.222,-.150-saum(P,5,.11)-y));g['pelvis']=np.minimum(g['pelvis'],s_);return g
    sd_=lambda g:np.minimum.reduce(list(g.values()))
    def reg(p,G):r=np.hypot(p[:,0]/1.04,(p[:,2]+.005)/.84);return np.where((G=='pelvis')&(r>.118+.12*np.clip(.16-p[:,1],0,.5)*.75)&(p[:,1]<.24),1,0)
    def malen(f):
        R=reg(f.V,f.gi)==1;f.mx((.80,.76,.68),1);f.mx((.56,.47,.34),S(-.1,.9,f.no2)*.6);f.mx((.40,.31,.21),S(.4,.95,f.no)*.5);f.mx((.86,.83,.77),f.is_('head')*S(.82,.89,f.Y)*.5);c=A3(0,.828,.055);h=f.is_('head')
        f.mx((.05,.035,.03),h*f.spot(c+A3(.034,-.014,.080),(.026,.024,.045))*1.5);f.mx((.06,.04,.035),h*f.spot(c+A3(.006,-.044,.100),(.011,.020,.028))*1.4);f.mx((.18,.13,.09),h*np.exp(-((f.Y-.740)/.0055)**2)*(f.Z>.05)*.9);ri=np.abs(np.sin(f.X*170+f.Z*60));f.mx((.30,.23,.16),h*(np.abs(f.Y-.740)<.020)*(f.Z>.095)*S(.25,.05,ri)*.9);f.mx((.34,.27,.19),h*S(.97,.995,np.sin(f.X*60+3*np.sin(f.Y*40))*np.sin(f.Z*50+2*np.sin(f.X*50)))*.6);f.mx((.36,.35,.33),R*1.);f.mx((.22,.20,.18),R*S(-.1,.8,f.no2)*.6);f.mx((.17,.12,.08),R*S(.188,.196,f.Y))
    def extra(X):
        c=A3(0,.828,.055);X.ball(c+A3(.0335,-.014,.068),.0095,(0,0,1),'head',8,5)
        for i in range(6):x=.0045+.0088*i;z=.152-.018*(x/.05)**2*1.6-.002;X.horn((x,.748,z),(0,-1,.05),(0,-1,0),.0135,.0046,'head',2,seg=2,sides=4);X.horn((x*.95,.724,z-.006),(0,1,.05),(0,1,0),.0125,.0042,'head',2,seg=2,sides=4)
    aug.update(auge=(255,120,90),pupille=None);box=((-.62,-.846,-.20),(.62,1.00,.36));st=.0052;tris=8600;rel=(95,.0009,.10,1.4);tau=.006
else:
    mu=NAME=='mumie';J=MJ;bo=-.834
    def g(P):
        g={};x,y,z=P[...,0],P[...,1],P[...,2];b=1.0 if not mu else 1.06
        g['pelvis']=U([ell(P,(0,.115,-.005),(.135 if not mu else .128,.095,.098)),ell(P,(.060,.075,-.050),(.060,.075,.055 if not mu else .046))],.03);g['spine']=ell(P,(0,.245,-.010),(.112*b if not mu else .132,.125,.082 if not mu else .092));g['chest']=U([ell(P,(0,.440,-.022),(.150*b,.155,.108)),ell(P,(.070,.480,.055),(.075,.060,.035)),ell(P,(.08,.52,-.075),(.09,.08,.045))],.035);g['clav']=U([ell(P,(.150,.590,.0),(.080,.042,.058))],.02);g['neck']=U([rc(P,(0,.60,-.01),(0,.75,.035),.058,.050),rc(P,(.02,.665,-.020),(.150,.600,-.012),.040,.030)],.03)
        c=A3(0,.828,.055);h=U([ell(P,c+A3(0,.020,-.012),(.082,.092,.102)),ell(P,c+A3(0,-.055,.040),(.054,.062,.058)),ell(P,c+A3(.036,-.032,.055),(.032,.028,.036)),ell(P,c+A3(.034,.010,.078),(.034,.011,.022)),rc(P,c+A3(0,.0,.098),c+A3(0,-.034,.112),.010,.013),ell(P,c+A3(0,-.104,.066),(.034,.022,.028))],.018)
        h=-sm(-h,ell(P,c+A3(.034,-.012,.090),(.024,.018,.028)),.009);h=-sm(-h,ell(P,c+A3(.056,-.060,.062),(.020,.024,.030)),.014)
        if not mu:h=-sm(-h,ell(P,c+A3(.006,-.074,.098),(.026,.013,.036)),.005);h=sm(h,ell(P,c+A3(.084,-.012,-.006),(.012,.030,.020)),.008)
        g['head']=h;g['uarm']=U([glied(P,(.209,.578,.018),(.372,.391,.019),.050,.044,.034,.35),ell(P,(.212,.575,.015),(.054,.052,.054))],.02);g['larm']=glied(P,(.372,.391,.019),(.504,.265,.207),.034,.040,.024,.30);h0,p=A3(.504,.265,.207),A3(.541,.225,.272);d=(p-h0)/np.linalg.norm(p-h0);inn=A3(-.55,-.60,.10);inn-=d*(inn@d);inn/=np.linalg.norm(inn);q=np.cross(d,inn);l=[rc(P,h0,p,.024,.034,1,1)]
        for i in range(4):o=(i-1.5)*.021;s=p+q*o;l.append(ch(P,[s-d*.01,s+d*.045+inn*.004,s+d*.080+inn*.022,s+d*.098+inn*.046],[.0125,.0110,.0095,.0060],k=.004))
        s=h0+d*.02-q*.026;l.append(ch(P,[s,s+d*.035+inn*.016-q*.012,s+d*.062+inn*.036],[.013,.011,.007],k=.004));g['hand']=U(l,.008)
        g['thigh']=glied(P,(.105,.09,-.004),(.149,-.305,.031),.082,.078,.050,.32,(.005,0,.015));g['calf']=glied(P,(.149,-.305,.031),(.196,-.746,.019),.050,.056,.032,.28,(0,0,-.030));g['foot']=zehen(P,(.196,-.746,.019),bo,.042,.120)
        if mu:   # Bindenlagen: Rillen quer zum Glied
            def bd(d,a,b,n,s=0):u=(P-A3(*a))@((A3(*b)-A3(*a))/np.linalg.norm(A3(*b)-A3(*a)));w=(u*n+.22*np.sin(wi(P-A3(*a))+s)+.10*np.sin(wi(P)*3+u*9))%1;return d-.010-.0060*w
            g['uarm']=bd(g['uarm'],(.209,.58,.02),(.372,.391,.019),21);g['larm']=bd(g['larm'],(.372,.391,.019),(.504,.265,.207),23,1);g['thigh']=bd(g['thigh'],(.11,.09,0),(.149,-.305,.031),17,2);g['calf']=bd(g['calf'],(.149,-.305,.031),(.196,-.746,.019),19)
            for k,s in(('pelvis',0),('spine',2),('chest',1),('clav',1)):g[k]=bd(g[k],(0,0,0),(0,1,0),17,s)
            g['neck']=bd(g['neck'],(0,.6,0),(0,.77,.03),26);v=(y*24+x*7+.5*np.sin(wi(P-c)*1+1))%1;ho=np.minimum.reduce([ell(P,c+A3(.034,-.012,.090),(.028,.022,.05))]);g['head']=np.where(ho<.004,g['head'],g['head']-.009*S(.0,.012,ho)-.0050*v*S(.0,.012,ho));g['foot']=g['foot']-.006*S(.03,.0,z-.05)
        else:   # zerrissenes Hemd und Hose
            hd=sm(sm(g['chest'],g['spine'],.04),g['clav'],.03);t=np.maximum(hd-.014-.006*np.sin(wi(P)*9+y*11),np.maximum(.065+saum(P,9,.040)-y,y-.605-.03*np.sin(wi(P)*2)));lo_=ell(P,(0,.375,.100),(.062,.080,.07));lo2=ell(P,(.125,.235,.06),(.028,.045,.06));t=np.maximum(t,-lo_+.010*np.sin(y*90));g['chest']=np.minimum(g['chest'],np.maximum(t,.33-y));g['spine']=np.minimum(g['spine'],np.maximum(t,y-.34))
            # Rippen in der Wunde
            g['chest']=np.maximum(g['chest'],-np.maximum(ell(P,(0,.375,.085),(.052,.066,.045)),-.006+.010*np.abs(np.sin(y*105+x*20))-.004));ar=np.maximum(g['uarm']-.013-.005*np.sin(y*40+x*31),(P-A3(.209,.578,.018))@(A3(.163,-.187,0)/.248)-.175-.030*np.sin(wi(P-A3(.29,.48,.02))*4));g['uarm']=np.minimum(g['uarm'],ar)
            ho=np.maximum(g['thigh']-.012-.005*np.sin(y*33+x*41),y-.12);hc=np.maximum(g['calf']-.014-.005*np.sin(y*37+x*41),-.62+.05*np.sin(wi(P-A3(.17,0,.02))*5)+.03*np.sin(wi(P-A3(.17,0,.02))*11)-y);g['thigh']=np.minimum(g['thigh'],ho);g['calf']=np.minimum(g['calf'],hc);g['pelvis']=np.minimum(g['pelvis']-.012,np.maximum(np.abs(np.hypot(x/1.12,(z+.008)/.86)-.128)-.012,np.abs(y-.165)-.018))
        return g
    def nackt(p):
        P=np.c_[np.abs(p[:,0]),p[:,1:]];b=U([ell(P,(0,.440,-.022),(.150,.155,.108)),ell(P,(.070,.480,.055),(.075,.060,.035)),ell(P,(.08,.52,-.075),(.09,.08,.045))],.035);b=sm(sm(b,ell(P,(0,.245,-.010),(.112,.115,.082)),.04),ell(P,(.150,.590,.0),(.080,.042,.058)),.03);return b,glied(P,(.209,.578,.018),(.372,.391,.019),.050,.044,.034,.35),glied(P,(.105,.09,-.004),(.149,-.305,.031),.082,.078,.050,.32,(.005,0,.015)),glied(P,(.149,-.305,.031),(.196,-.746,.019),.050,.056,.032,.28,(0,0,-.030))
    def reg(p,G):
        if mu:return np.where(np.isin(G,['handl','handr','hand'])&(p[:,1]<.235),0,np.where((G=='head')&(np.abs(np.abs(p[:,0])-.034)<.024)&(np.abs(p[:,1]-.816)<.017)&(p[:,2]>.09),0,1))
        b,u,t,c=nackt(p);q=np.char.rstrip(G.astype(str),'lr') if 0 else G.astype(str);s=lambda n:np.char.startswith(q,n);return np.where((s('chest')|s('spine')|s('clav'))&(b>.007)|s('uarm')&(u>.006)&(p[:,1]<.56),1,np.where(s('pelvis')&(np.abs(p[:,1]-.165)<.019),3,np.where(s('pelvis')|s('thigh')&(t>.005)|s('calf')&(c>.006),2,0)))
    def malen(f):
        R=reg(f.V,f.gi);h=f.is_('head');c=A3(0,.828,.055)
        if mu:
            f.mx((.74,.70,.60),1);f.mx((.50,.43,.32),S(-.1,.9,f.no2)*.65);f.mx((.34,.28,.20),S(.5,.98,f.no)*.5);u=(f.Y*17+.22*np.sin(wi(f.V)))%1;f.mx((.40,.33,.24),S(.14,.0,u)*.5*f.is_('chest','spine','pelvis'));f.mx((.24,.19,.14),(R==0)*.9)
        else:
            f.mx(.56,1);f.mx((.36,.38,.34),S(-.1,.9,f.no2)*.6);f.mx((.52,.32,.30),S(.45,.95,f.no)*.45);adern(f,1,(.28,.24,.30));f.mx((.42,.12,.10),f.spot((0,.375,.09),(.058,.072,.06))*1.0);f.mx((.72,.66,.54),f.spot((0,.375,.09),(.044,.058,.06))*S(.3,.9,np.abs(np.sin(f.Y*105+f.X*20)))*1.)
            for i in(1,2):w=(R==i)*1.;f.mx((.42,.41,.39),w);f.mx((.26,.25,.23),w*S(-.1,.8,f.no2)*.6);f.mx((.20,.12,.08),w*S(.55,.95,f.no)*.6);f.mx((.30,.07,.05),w*f.spot((0,.29,.10),(.07,.09,.06))*.7)
            f.mx((.18,.12,.08),(R==3)*1.);f.mx((.10,.06,.06),h*f.spot(c+A3(.006,-.074,.095),(.030,.015,.03))*1.5);f.mx((.30,.20,.24),h*f.spot(c+A3(.034,-.012,.085),(.034,.026,.03))*.8);f.mx((.46,.14,.10),h*f.spot(c+A3(.03,-.09,.08),(.035,.02,.03))*.6);f.mx((.20,.16,.12),h*S(.886,.926,f.Y+.02*f.no)*.6)
    def extra(X):
        c=A3(0,.828,.055);X.ball(c+A3(.0335,-.012,.076),.0125,(.05,0,1),'head',9,6);rg=np.random.default_rng(8)
        if mu:
            for p,d,b,L in(((.36,.38,.0),(.1,-1,-.3),'larml',.26),((.50,.25,.19),(.0,-1,.1),'handl',.20),((.10,.30,.075),(.05,-1,.10),'spine',.20),((.09,.10,.085),(.05,-1,.12),'pelvis',.24),((.185,-.42,.04),(.15,-1,.15),'calfl',.16),((.075,.815,.03),(.2,-1,.0),'head',.22)):X.feder(p,d,L,.045,rg=1,bone=b,mir=b[-1]=='l' and b!='pelvis',up=(0,.2,1),hang=.15,seg=6)
        else:
            for i in range(5):x=.005+.0095*i;X.horn((x,.766,.160-.012*(x/.04)**2),(0,-1,.05),(0,-1,0),.013,.0045,'head',2,seg=2,sides=4) if i!=2 else 0;X.horn((x*.9,.743,.156-.012*(x/.04)**2),(0,1,.05),(0,1,0),.012,.0042,'head',2,seg=2,sides=4) if i!=1 else 0
            for i in range(20):a=rg.uniform(1.1,5.2);y=0;v=A3(np.sin(a),0,np.cos(a));X.feder(c+A3(0,.075-.05*rg.random(),-.012)+v*.055,(v[0]*.6,-.5,v[2]*.6),.16+.10*rg.random(),.045,rg=8,bone='head',mir=False,up=(v[0]*.6,1,v[2]*.6),hang=.5,seg=4)
    if mu:aug.update(zelle=lambda xx,yy:np.stack([(.75+.15*np.sin(yy*1.6)+.1*np.sin(xx*1.4))*c for c in(215,202,170)],-1),auge=(160,255,170),pupille=None)
    else:aug.update(zelle=lambda xx,yy:np.stack([120*(.62+.38*np.sin(xx*.9+np.sin(yy*.05)*2)*np.sin(xx*.37+1))]*3,-1),durch=lambda xx,yy:np.clip((1.1-yy/127.)*(.5+.5*np.sin(xx*.8+np.sin(yy*.04)*2)),0,1),auge=(226,222,190),pupille='rund')
    box=((-.66,-.846,-.24),(.66,1.02,.42));st=.0064;tris=7000;rel=(85,.0006,.10,1.2) if not mu else (160,.0008,.10,1.4);k_=.022;tau=.014
bau(NAME,g,sd_ if NAME=='skelett' else verbinden(k_),box,st,tris,malen,rel,BN,J,extra=extra,reg=reg,tau=tau,**aug)
