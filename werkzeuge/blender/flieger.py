# Fliegende Kreaturen: flieger.py <geier|phoenix|harpyie|greif|fledermaus|wespe|muecke>
exec(open('/tmp/work/bl/werk.py').read())
def federbild(xx,yy):   # neutrales Federblatt: Schaft in der Mitte, schräge Äste, dunkler zur Spitze
    u=np.abs(xx-64)/58;t=yy/127.;k=.80-.30*t+.10*np.sin((yy-u*34)*1.15)-.12*S(.75,1.,u);k=np.where(u<.045,.95,k);return np.stack([k*150]*3,-1)*np.array([1,.97,.92])
def flammenbild(xx,yy):   # Phönix: gelb am Ansatz, rot an der Spitze
    b=federbild(xx,yy)/150.;t=np.clip(yy/127.+.18*np.sin(xx*.5)*np.sin(yy*.12),0,1)[...,None];return np.clip(b*np.where(t<.5,np.array([255,196,84])*(1-2*t)+np.array([250,112,30])*2*t,np.array([250,112,30])*(2-2*t)+np.array([176,26,14])*(2*t-1)),0,255)
def schwinge(X,sh,el,ha,n1,n2,n3,l1,l2,l3,br,rg=3,sp=(1,.05,.10),dk=1.):   # gefiederter Flügel: Schulter, Ellbogen, Handgelenk
    sh,el,ha=A3(*sh),A3(*el),A3(*ha);t=np.linspace(0,1,7)[:,None];tip=ha+A3(.16,.0,.0)*l1/.6;X.armrohr(np.r_[sh+(el-sh)*t,(el+(ha-el)*t)[1:],(ha+(tip-ha)*t)[1:]],np.r_[np.linspace(.062,.046,7),np.linspace(.044,.034,6),np.linspace(.032,.012,6)]*l1/.6,rg=rg)
    for lage,(f,dy,vr) in enumerate(((1,0,0),(.56,.016,.012),(.34,.030,.022))):
        for i in range(n1):
            q=i/(n1-1);a=np.radians(-4+82*q);d=(np.cos(a),.03,-np.sin(a));p=ha+(tip-ha)*(1-q)*.9+A3(0,dy,vr);X.feder(p,d,l1*(1-.30*q)*f*(1 if i else .86),br*(.80+.25*q),rg=rg,x=ha[0]+.12,hang=.08)
        for i in range(n2):q=(i+.5)/n2;p=ha+(el-ha)*q+A3(0,dy,vr);a=np.radians(80+8*q);X.feder(p,(np.cos(a),.02,-np.sin(a)),l2*f*(1-.05*q),br*1.18,rg=rg,hang=.12)
        for i in range(n3):q=(i+.4)/n3;p=el+(sh-el)*q+A3(0,dy,vr);X.feder(p,(-.05,.0,-1),l3*f*(1-.12*q),br*1.20,rg=rg,hang=.14)
def faecher(X,p,n,ln,br,spr,bone,rg=3,dn=.12):
    for f,dy in((1,0),(.55,.014)):
        for i in range((n+1)//2):q=i/max(1,(n-1)/2);a=np.radians(spr*q);X.feder(A3(*p)+A3(.018*i,dy-.003*i,.0),(np.sin(a),-dn,-np.cos(a)),ln*f*(1-.12*q),br,rg=rg,bone=bone,hang=.05,mir=i>0)
def kralle(P,x,z,L,r,n=3):return U([ell(P,(x,r*1.4,z),(r*1.3,r*1.3,r*1.6))]+[rc(P,(x,r*1.2,z),(x+np.sin(a)*L,r*.8,z+np.cos(a)*L),r*.95,r*.62) for a in(-.55,0,.55)]+[rc(P,(x,r*1.2,z),(x,r*.8,z-L*.62),r*.9,r*.6)],r*.5)
def zehkrallen(X,x,z,L,r,bone,ln):
    for a in(-.55,0,.55):X.horn((x+np.sin(a)*L*.96,r*.8,z+np.cos(a)*L*.96),(np.sin(a),.4,np.cos(a)),(np.sin(a),-1,np.cos(a)*.6),ln,r*.62,bone,1,seg=4,sides=5)
    X.horn((x,r*.8,z-L*.6),(0,.4,-1),(0,-1,-.5),ln*.9,r*.6,bone,1,seg=4,sides=5)
BB=['body','neck','head','jaw','tail']+[a+s for a in('th','ca') for s in'lr']
if NAME in('geier','phoenix'):
    ph=NAME=='phoenix'
    def g(P):
        g={};g['body']=U([ell(P,(0,.60,.04),(.160,.165,.245)),ell(P,(0,.60,.16),(.125,.13,.13))],.06);g['tail']=rc(P,(0,.58,-.16),(0,.53,-.40),.120,.035)
        if ph:g['neck']=rc(P,(0,.68,.18),(0,.87,.30),.110,.072)
        else:g['neck']=sm(ell(P,(0,.69,.24),(.135,.105,.085)),ch(P,[(0,.68,.25),(0,.735,.43),(0,.86,.46)],[.062,.045,.048],k=.03),.012)
        dy,dz=(.02,-.07) if ph else (.02,.07);g['head']=U([ell(P,(0,.875+dy,.395+dz),(.066,.064,.088)),rc(P,(0,.872+dy,.45+dz),(0,.862+dy,.535+dz),.043,.030,.85),rc(P,(0,.862+dy,.535+dz),(0,.795+dy,.572+dz),.029,.004,.8),ell(P,(.035,.900+dy,.425+dz),(.030,.014,.040))],.018);g['head']=-sm(-g['head'],ell(P,(.056,.884+dy,.430+dz),(.014,.013,.017)),.005)
        g['jaw']=rc(P,(0,.838+dy,.41+dz),(0,.828+dy,.520+dz),.034,.012,.95)
        g['th']=U([rc(P,(.080,.50,-.06),(.10,.30,.02),.078,.036)],.02);g['ca']=sm(rc(P,(.10,.30,.02),(.10,.04,-.02),.022,.018),kralle(P,.10,.0,.105,.017),.012);return g
    sd=lambda g:sm(sm(sm(g['body'],g['tail'],.06),g['neck'],.05 if ph else .008),sm(sm(sm(g['head'],g['jaw'],.004),1e3+0*g['head'],.01),sm(g['th'],g['ca'],.012),.002),.02)
    my,mz=.8475+.0+(.0),.42+(-.07 if ph else .07)
    def malen(f):
        f.mx(.42,1);f.mx(.27,S(.60,.72,f.Y)*f.is_('body','tail'));f.mx(.52,f.is_('body')*S(.58,.46,f.Y)*.7);b=f.is_('head','jaw');z=f.Z-(-.07 if ph else .07)
        if ph:f.mx((.62,.44,.26),f.is_('neck','head')*.8);f.mx((.80,.62,.34),f.is_('neck')*S(.3,.8,f.no2+f.no)*.5)
        else:f.mx((.80,.78,.74),f.is_('neck')*S(.40,.31,f.Z));f.mx((.66,.44,.39),np.clip(f.is_('neck')*S(.31,.36,f.Z)+b,0,1));f.mx((.45,.28,.26),(b+f.is_('neck')*S(.33,.38,f.Z))*S(.2,.8,f.no)*.5)
        f.mx((.50,.40,.24) if not ph else (.75,.60,.30),b*S(.462,.480,z));f.mx((.12,.10,.10),b*S(.535,.560,z)*.8);f.mx((.10,.07,.06),b*np.exp(-((f.Y-my-.02)/.0045)**2)*(z>.42));f.mx((.09,.06,.05),b*f.spot((.056,.904,.43+(-.07 if ph else .07)),(.02,.016,.022))*1.2);f.mx((.55,.47,.30),f.is_('ca'));f.mx((.30,.25,.17),f.is_('ca')*S(.3,.8,np.sin(f.Y*160)))
    def extra(X):
        dz=-.07 if ph else .07;RG=5 if ph else 3;X.ball((.0515,.904,.428+dz),.0155,(.93,.05,.36))
        schwinge(X,(.115,.68,.12),(.42,.735,.0),(.80,.745,.14),10,10,6,.66,.44,.38,.095,rg=RG);faecher(X,(0,.545,-.33),9,.42 if not ph else .50,.105,34,'tail',RG);zehkrallen(X,.10,.0,.105,.017,'cal',.055)
        if ph:
            for i,(x,l) in enumerate(((0,1.25),(.05,1.05),(.10,.85))):X.feder((x,.56,-.40),(x*1.4,-.10,-1),l,.085,rg=5,bone='tail',mir=x>0,hang=.12,seg=8)
            for i in range(5):X.feder((.0+.012*(i%2),.945-.012*i,.33-.035*i),(.12*(i%2),1-.12*i,-.8-.2*i),.20-.018*i,.035,rg=5,bone='head',mir=i%2>0,up=(1,0,0),hang=.22)
        else:
            for i in range(9):a=i/8*np.pi;X.feder((np.sin(a)*.10,.69+np.cos(a)*.085,.245),(np.sin(a)*.9,np.cos(a)*.7,.55),.105,.060,rg=3,bone='neck',mir=0<i<8,up=(0,.2,1),hang=-.35)
    def fell(p,G):
        L=dict(body=.030,tail=.020,neck=.022,head=.010,jaw=.003,th=.030,ca=0);l=np.array([L[k] for k in G]);z=p[:,2]-(-.07 if ph else .07);l[np.isin(G,['head','jaw'])&(z>.445)]=0
        if not ph:l[(G=='neck')&(p[:,2]>.33)]=.003;l[np.isin(G,['head','jaw'])]*=.3
        ax=np.c_[np.abs(p[:,0]),p[:,1:]];l[np.linalg.norm(ax-A3(.056,.904,.43+(-.07 if ph else .07)),axis=1)<.024]=0;c=np.tile([0,-.3,-1.],(len(p),1));c[G=='neck']=[0,-.8,-.5];c[G=='th']=[0,-1,-.2];return l,c
    J=dict(body=[0,.60,.0],tail=[0,.57,-.20],neck=[0,.69,.20],head=[0,.87,.29] if ph else [0,.86,.45],jaw=[0,my+.02,mz],th=[.085,.50,-.05],ca=[.10,.30,.02],w1=[.115,.68,.12],w2=[.42,.735,.0],w3=[.80,.745,.14])
    bau(NAME,g,sd,((-.28,-.012,-.46),(.28,1.02,.70)),.0062,3400,malen,(44,.004,.20,1.),BB,J,maul=(my+.02,mz,.07,.535+(-.07 if ph else .07)),extra=extra,fell=fell,auge=(230,170,50),zelle=flammenbild if ph else federbild,gelenk=(.42,.80),reg=lambda p,G:np.where(np.isin(G,['head','jaw','ca'])|(np.isin(G,['neck'])&(p[:,2]>.335)&(not ph)),7,1))
elif NAME=='harpyie':
    BN=['hips','body','neck','head','jaw','tail']+[a+s for a in('th','ca','fo') for s in'lr']
    def g(P):   # aufrechter Vogelmensch: gefiederter Rumpf, Flügel statt Arme, hageres Gesicht mit Hakenschnabel
        g={};g['hips']=ell(P,(0,.92,-.03),(.140,.130,.125));g['body']=U([ell(P,(0,1.27,.0),(.150,.17,.115)),ell(P,(0,1.08,-.01),(.105,.17,.090)),ell(P,(.12,1.36,-.01),(.075,.065,.070)),ell(P,(0,1.30,.07),(.125,.12,.07))],.06);g['neck']=rc(P,(0,1.40,.0),(0,1.54,.05),.062,.050)
        h=U([ell(P,(0,1.655,.055),(.080,.100,.098)),ell(P,(.030,1.615,.115),(.040,.045,.035)),ell(P,(.034,1.682,.135),(.032,.012,.020)),rc(P,(0,1.665,.140),(0,1.625,.215),.022,.017,.9),rc(P,(0,1.625,.215),(0,1.580,.225),.017,.004,.9),ell(P,(0,1.590,.115),(.045,.030,.040))],.020);g['head']=-sm(-h,ell(P,(.034,1.655,.152),(.016,.012,.014)),.007);g['jaw']=U([ell(P,(0,1.548,.095),(.044,.032,.055))],.01);g['tail']=rc(P,(0,.90,-.10),(0,.84,-.24),.065,.03)
        g['th']=U([rc(P,(.080,.88,-.02),(.115,.56,.09),.100,.052)],.03);g['ca']=rc(P,(.115,.56,.09),(.120,.20,-.08),.038,.024);g['fo']=sm(rc(P,(.120,.20,-.08),(.122,.05,.0),.024,.024),kralle(P,.122,.01,.150,.022),.012);return g
    def sd(g):
        d=sm(sm(g['body'],g['hips'],.06),g['neck'],.04);d=sm(d,sm(g['head'],g['jaw'],.008),.022);d=sm(d,g['tail'],.03);return sm(d,sm(sm(g['th'],g['ca'],.02),g['fo'],.015),.035)
    def malen(f):
        hf=np.clip(f.is_('head','jaw')+f.is_('neck')*S(1.46,1.52,f.Y),0,1);f.mx(.36,1);f.mx(.24,S(.02,-.06,f.Z)*.8);f.mx((.60,.55,.50),f.is_('body')*S(.05,.11,f.Z)*.6);f.mx((.62,.52,.47),hf);f.mx((.40,.31,.29),hf*S(.1,.7,f.no)*.5);f.mx((.25,.17,.17),f.is_('head')*f.spot((.036,1.655,.15),(.028,.020,.03))*1.1);f.mx((.46,.38,.26),f.is_('head')*S(.150,.175,f.Z)*(f.aX<.03));f.mx((.12,.05,.06),hf*np.exp(-((f.Y-1.574)/.005)**2)*(f.Z>.09));f.mx(.22,f.is_('head')*S(1.70,1.73,f.Y));f.mx(.22,f.is_('head')*S(.05,.02,f.Z));f.mx((.50,.43,.30),f.is_('fo')+f.is_('ca')*S(.42,.34,f.Y));f.mx((.24,.20,.14),(f.is_('fo')+f.is_('ca')*S(.42,.34,f.Y))*S(.3,.8,np.sin(f.Y*120))*.8)
    def extra(X):
        X.ball((.033,1.655,.142),.0150,(.25,.0,1));schwinge(X,(.15,1.37,-.02),(.52,1.30,-.10),(.92,1.42,.02),10,10,7,.80,.56,.46,.115);faecher(X,(0,.86,-.18),7,.52,.12,30,'tail',dn=.45);zehkrallen(X,.122,.01,.150,.022,'fol',.080)
        for i in range(26):   # Federmähne
            a=i/25*2-1;r=i%3;X.feder((.066*np.sin(a*1.9),1.735-.055*abs(a)-.022*r,.055-.045*r-.03*(1-abs(a))),(np.sin(a*1.9)*.8,.55-.28*r-.35*abs(a),-1),.25+.05*r,.050,rg=3,bone='head',mir=False,up=(0,1,.6),hang=.45)
        X.zaehne(.105,.142,3,.013,(9,))
    def fell(p,G):
        L=dict(hips=.036,body=.030,neck=.028,head=.0,jaw=.0,tail=.04,th=.046,ca=.018,fo=0);l=np.array([L[k] for k in G]);l[(G=='neck')&(p[:,1]>1.50)]=0;l[(G=='ca')&(p[:,1]<.42)]=0;c=np.tile([0,-1.,-.3],(len(p),1));return l,c
    J=dict(hips=[0,.92,-.03],body=[0,1.0,-.01],neck=[0,1.42,.0],head=[0,1.54,.04],jaw=[0,1.574,.07],tail=[0,.89,-.10],th=[.080,.88,-.02],ca=[.115,.56,.08],fo=[.120,.20,-.07],w1=[.15,1.37,-.02],w2=[.52,1.30,-.10],w3=[.92,1.42,.02])
    bau(NAME,g,sd,((-.34,-.012,-.34),(.34,1.80,.34)),.0066,4200,malen,(52,.003,.18,1.),BN,J,maul=(1.574,.085,.06,.148),extra=extra,fell=fell,auge=(240,190,40),pupille='schlitz',zelle=federbild,gelenk=(.52,.92),reg=lambda p,G:np.where(np.isin(G,['head','jaw','fo'])|((G=='neck')&(p[:,1]>1.50))|((G=='ca')&(p[:,1]<.42)),7,1))
elif NAME=='greif':
    BN=['body','hips','neck','head','jaw','t1','t2']+[a+s for a in('fu','fl','hu','hl','hp') for s in'lr']
    def g(P):
        g={};g['body']=U([ell(P,(0,.80,.20),(.175,.215,.30)),ell(P,(0,.80,-.06),(.150,.180,.28))],.09);g['hips']=ell(P,(0,.81,-.40),(.155,.180,.22));g['neck']=rc(P,(0,.92,.40),(0,1.17,.63),.180,.120)
        h=U([ell(P,(0,1.22,0.76),(.098,.092,.125)),rc(P,(0,1.215,0.84),(0,1.2,0.975),.062,.044,.82),rc(P,(0,1.2,0.975),(0,1.095,1.030),.043,.006,.8),ell(P,(0.052,1.255,0.805),(.044,.019,.060)),ell(P,(0.045,1.17,0.81),(.050,.045,.06))],.026);h=-sm(-h,ell(P,(0.08,1.232,0.825),(.020,.018,.024)),.007);e=rc(P,(0.055,1.29,0.69),(0.1,1.45,0.62),.034,.005,1,.5);g['head']=sm(h,e,.02);g['jaw']=rc(P,(0,1.162,0.79),(0,1.142,0.958),.050,.018,.95)
        g['fu']=U([ell(P,(.135,.72,.28),(.080,.17,.12)),rc(P,(.145,.60,.28),(.150,.40,.24),.078,.046)],.04);g['fl']=sm(rc(P,(.150,.40,.24),(.150,.06,.27),.036,.028),kralle(P,.150,.29,.130,.026),.015);g['hu']=U([ell(P,(.125,.70,-.44),(.085,.19,.15)),rc(P,(.135,.60,-.42),(.140,.42,-.33),.095,.058)],.05);g['hl']=rc(P,(.140,.42,-.33),(.140,.22,-.50),.054,.034)
        g['hp']=U([rc(P,(.140,.22,-.50),(.140,.06,-.46),.034,.034),ell(P,(.140,.040,-.42),(.055,.038,.075))]+[ell(P,(.140+.05*(i/3*2-1)*.8,.028,-.35),(.019,.026,.034)) for i in range(4)],.012);g['t1']=rc(P,(0,.85,-.58),(0,.62,-.86),.034,.024);g['t2']=sm(rc(P,(0,.62,-.86),(0,.50,-1.14),.024,.020),ell(P,(0,.49,-1.18),(.042,.042,.085)),.02);return g
    def sd(g):
        d=sm(sm(g['body'],g['hips'],.09),g['neck'],.08);d=sm(d,sm(g['head'],g['jaw'],.006),.04);d=sm(d,sm(g['fu'],g['fl'],.02),.05);d=sm(d,sm(sm(g['hu'],g['hl'],.03),g['hp'],.015),.055);return sm(d,sm(g['t1'],g['t2'],.02),.03)
    def malen(f):
        v=S(.02,.22,f.Z+.4*(f.Y-.8)+.05*f.no);f.mx((.52,.45,.36),1);f.mx((.38,.26,.15),(1-v)*S(.80,.98,f.Y)*.6);f.mx((.74,.62,.44),(1-v)*S(.70,.60,f.Y)*.6);k=f.is_('neck','head','jaw');f.mx((.42,.29,.17),f.is_('body','fu')*v*.8);f.mx((.86,.82,.74),k*S(.95,1.08,f.Y+.03*f.no));b=f.is_('head','jaw');f.mx((.80,.58,.18),b*S(.870,.890,f.Z));f.mx((.16,.13,.11),b*S(.980,1.015,f.Z)*.9);f.mx((.12,.08,.05),b*np.exp(-((f.Y-1.1685)/.006)**2)*(f.Z>.81));f.mx((.12,.08,.06),b*f.spot((0.08,1.232,0.825),(.030,.022,.034))*1.2);f.mx((.72,.54,.20),f.is_('fl'));f.mx((.42,.31,.12),f.is_('fl')*S(.3,.8,np.sin(f.Y*95))*.8);f.mx((.28,.17,.10),f.is_('t2')*S(-1.08,-1.14,f.Z))
    def extra(X):
        X.ball((0.0735,1.232,0.821),.0215,(.90,.08,.42));schwinge(X,(.15,.96,.18),(.56,1.06,.02),(1.06,1.08,.20),11,11,8,.92,.60,.52,.130);zehkrallen(X,.150,.29,.130,.026,'fll',.085)
        for i in range(4):X.horn((.140+.05*(i/3*2-1)*.8,.028,-.322),(0,.2,1),(0,-.9,.7),.035,.008,'hpl',1,seg=3,sides=5)
        for i in range(22):a=(i%11)/10*2-1;r=i//11;X.feder((.115*np.sin(a*1.5),1.10+.10*np.cos(a*1.5)-.10*r,.53-.06*r),(np.sin(a*1.5)*.7,.1-.5*abs(a),-.9),.20,.075,rg=7,bone='neck',mir=False,up=(0,1,.3),hang=.5)
    def fell(p,G):
        L=dict(body=.026,hips=.018,neck=.040,head=.018,jaw=.004,fu=.026,fl=0,hu=.018,hl=.010,hp=.006,t1=.012,t2=.012);l=np.array([L[k] for k in G]);l[(G=='t2')&(p[:,2]<-1.10)]=.075;l[np.isin(G,['head','jaw'])&(p[:,2]>.855)]=0;ax=np.c_[np.abs(p[:,0]),p[:,1:]];l[np.linalg.norm(ax-A3(0.08,1.232,0.825),axis=1)<.036]=0;c=np.tile([0,-.4,-1.],(len(p),1));c[G=='neck']=[0,-.9,-.4];c[np.isin(G,['fu','hu','hl','hp'])]=[0,-1,-.3];return l,c
    J=dict(body=[0,.84,.05],hips=[0,.84,-.20],neck=[0,.94,.36],head=[0,1.16,.64],jaw=[0,1.1685,.79],t1=[0,.85,-.57],t2=[0,.62,-.86],fu=[.135,.78,.28],fl=[.150,.40,.24],hu=[.125,.76,-.42],hl=[.140,.42,-.34],hp=[.140,.22,-.495],w1=[.15,.96,.18],w2=[.56,1.06,.02],w3=[1.06,1.08,.20])
    bau(NAME,g,sd,((-.32,-.012,-1.30),(.32,1.52,1.10)),.0082,5400,malen,(40,.003,.15,1.),BN,J,maul=(1.1685,.805,.09,.975),extra=extra,fell=fell,auge=(236,160,30),zelle=federbild,gelenk=(.56,1.06),reg=lambda p,G:np.where((G=='fl')|(np.isin(G,['head','jaw'])&(p[:,2]>.885)),7,1))
elif NAME=='fledermaus':
    BN=['body','neck','head','jaw','tail','thl','thr']
    def g(P):
        g={};g['body']=U([ell(P,(0,.52,.0),(.125,.135,.165)),ell(P,(0,.55,.09),(.11,.105,.09))],.04);g['tail']=ell(P,(0,.46,-.13),(.08,.075,.09));g['neck']=ell(P,(0,.60,.13),(.085,.08,.08))
        h=U([ell(P,(0,.655,.20),(.086,.082,.086)),rc(P,(0,.640,.26),(0,.632,.315),.046,.036,1.1),ell(P,(.018,.652,.340),(.016,.018,.014)),ell(P,(0,.675,.335),(.012,.022,.010)),ell(P,(.045,.690,.262),(.026,.014,.024))],.016);h=-sm(-h,ell(P,(.052,.672,.270),(.014,.013,.014)),.005);e=rc(P,(.055,.705,.185),(.110,.885,.150),.052,.006,1,.42);e=-sm(-e,rc(P,(.060,.715,.206),(.108,.860,.166),.041,.004,1,.5),.006);g['head']=sm(h,e,.015);g['jaw']=rc(P,(0,.598,.235),(0,.596,.312),.038,.024,1.15);g['th']=U([rc(P,(.050,.42,-.12),(.060,.27,-.10),.032,.013),ell(P,(.060,.25,-.085),(.016,.012,.026))],.01);return g
    sd=lambda g:sm(sm(sm(sm(g['body'],g['tail'],.05),g['neck'],.05),sm(g['head'],g['jaw'],.005),.03),g['th'],.02)
    def malen(f):
        f.mx(.42,1);f.mx(.60,f.is_('body','neck')*S(.02,.12,f.Z)*S(.60,.50,f.Y)*.7);f.mx(.28,S(.55,.66,f.Y)*(1-f.is_('head'))*.5);h=f.is_('head');f.mx((.46,.32,.30),h*(f.Z>.30));f.mx((.52,.34,.33),h*(f.Y>.735)*(f.N[:,2]>.3)*.9);f.mx(.22,h*(f.Y>.735)*(f.N[:,2]<=.3)*.6);f.mx((.09,.05,.05),h*f.spot((.018,.650,.352),(.008,.008,.012))*1.3);f.mx((.09,.04,.04),(h+f.is_('jaw'))*np.exp(-((f.Y-.6155)/.0045)**2)*(f.Z>.25));f.mx(.20,f.is_('th'))
    def haut(xx,yy):v=np.abs(np.sin(xx*.05+np.sin(yy*.07)*1.4))*np.abs(np.sin(yy*.06+np.sin(xx*.09)));k=.62+.25*np.clip(1-v*5,0,1)+.06*np.sin(xx*1.1);return np.stack([k*120,k*92,k*90],-1)
    def extra(X):
        X.ball((.0485,.672,.266),.0135,(.70,.15,.70));X.horn((.018,.622,.332),(0,-1,.1),(0,-1,-.2),.045,.0085,'head',2,seg=4,sides=5);X.horn((.030,.622,.310),(0,-1,0),(0,-1,0),.020,.006,'head',2,seg=2,sides=4)
        Sx,E_,H_=A3(.09,.585,.07),A3(.36,.68,-.03),A3(.66,.72,.14);F=[A3(1.34,.70,.02),A3(1.20,.64,-.32),A3(.86,.58,-.48)];bo=lambda a,b,n,k:np.array([a+(b-a)*t+A3(0,1,0)*k*np.sin(t*np.pi) for t in np.linspace(0,1,n)])
        X.armrohr(bo(Sx,E_,6,.0),np.linspace(.036,.024,6),cell=1);X.armrohr(bo(E_,H_,6,0),np.linspace(.024,.017,6),cell=1);fi=[bo(H_,f,9,.05) for f in F]
        for f in fi:X.armrohr(f,np.linspace(.013,.004,9),cell=1,sides=5)
        X.armrohr(np.array([H_,H_+A3(.01,.03,.05),H_+A3(.02,.02,.10)]),[.012,.009,.002],cell=1,sides=5)
        def uvs(a,b):q=np.zeros((a,b,2));q[...,0]=(518+116*np.linspace(0,1,b)[None,:])/1024;q[...,1]=(902+116*np.linspace(0,1,a)[:,None])/1024;return q
        for a,b in((0,1),(1,2)):
            P=np.array([[fi[a][i]*(1-s)+fi[b][i]*s for s in np.linspace(0,1,6)] for i in range(9)]);t=np.linspace(0,1,9)[:,None,None];k=np.sin(np.linspace(0,1,6)*np.pi)[None,:,None];P=H_+(P-H_)*(1-.20*k*t);P[...,1]+=.035*(k*np.sin(t*np.pi))[...,0];X.fluegel(P,uvs(9,6))
        lead=np.r_[bo(Sx,E_,5,0),bo(E_,H_,5,0)[1:]];tr=np.r_[bo(A3(.055,.40,-.17),A3(.40,.50,-.36),5,0),bo(A3(.40,.50,-.36),F[2],5,0)[1:]];s_=np.linspace(0,1,7);P=np.array([[l*(1-s)+q*s for l,q in zip(lead,tr)] for s in s_]);P[:,:,1]+=.05*np.sin(s_*np.pi)[:,None];P[:,8]=fi[2][np.linspace(0,8,7).round().astype(int)];X.fluegel(P,uvs(7,9))
        P=np.array([[A3(x,.42-.05*t-.0*x,-.14-.22*t*(1-.45*np.cos(x/.06*1.5))) for x in np.linspace(0,.075,4)] for t in np.linspace(0,1,4)]);X.fluegel(P,uvs(4,4),x=.0)
    def fell(p,G):
        L=dict(body=.042,neck=.045,head=.020,jaw=.008,tail=.034,th=.004);l=np.array([L[k] for k in G]);h=np.isin(G,['head','jaw']);l[h&(p[:,2]>.29)]=.002;l[h&(p[:,1]>.735)]=.004;ax=np.c_[np.abs(p[:,0]),p[:,1:]];l[np.linalg.norm(ax-A3(.052,.672,.27),axis=1)<.022]=0;c=np.tile([0,-.5,-1.],(len(p),1));return l,c
    J=dict(body=[0,.53,.0],tail=[0,.47,-.10],neck=[0,.59,.10],head=[0,.63,.15],jaw=[0,.6155,.235],th=[.05,.42,-.12],w1=[.09,.585,.07],w2=[.36,.68,-.03],w3=[.66,.72,.14])
    bau(NAME,g,sd,((-.22,.20,-.28),(.22,.92,.40)),.0050,3000,malen,(60,.002,.10,1.),BN,J,maul=(.6155,.25,.07,.342),extra=extra,fell=fell,auge=(120,20,14),zelle=haut,gelenk=(.36,.66),reg=lambda p,G:1)
else:
    mu=NAME=='muecke';BN=['body','head','abd']
    def g(P):
        g={}
        if mu:g['body']=U([ell(P,(0,.52,.04),(.085,.095,.115)),ell(P,(0,.57,.03),(.07,.06,.08))],.03);g['head']=U([ell(P,(0,.475,.185),(.055,.052,.050)),rc(P,(0,.455,.215),(0,.33,.36),.011,.005)],.012);g['abd']=ch(P,[(0,.49,-.06),(0,.47,-.24),(0,.40,-.50)],[.044,.062,.030],k=.03);ns=[(-.10-.055*i) for i in range(7)]
        else:g['body']=U([ell(P,(0,.55,.05),(.135,.140,.165)),ell(P,(0,.60,.02),(.10,.09,.12))],.03);g['head']=U([ell(P,(0,.545,.265),(.125,.110,.066)),ell(P,(.040,.465,.295),(.028,.045,.024)),ell(P,(0,.52,.320),(.050,.042,.018))],.018);g['abd']=U([rc(P,(0,.54,-.09),(0,.53,-.16),.036,.052),ell(P,(0,.505,-.30),(.125,.120,.155)),ell(P,(0,.445,-.44),(.105,.100,.135)),rc(P,(0,.41,-.53),(0,.35,-.66),.060,.016)],.035)
        return g
    def sd(g):
        return sm(sm(g['body'],g['head'],.010),g['abd'],.010)
    def malen(f):
        a=f.is_('abd');b=(f.Z*.93+f.Y*-.30)
        if mu:f.mx(.34,1);f.mx((.62,.58,.52),a*S(.2,.7,np.sin(b*95)));f.mx((.55,.20,.16),a*S(.47,.42,f.Y)*.45);f.mx(.18,f.is_('body')*S(.55,.60,f.Y)*(np.abs(f.aX-.03)<.012));f.mx(.16,f.is_('head'))
        else:f.mx((.075,.06,.05),1);f.mx((.80,.76,.66),a*S(-.25,.25,np.sin(b*56+.9*np.sin(f.aX*22))));f.mx((.075,.06,.05),a*S(-.60,-.63,f.Z)*.8);f.mx((.74,.70,.60),f.is_('head')*f.spot((0,.525,.33),(.055,.07,.05)));f.mx((.60,.56,.46),f.is_('body')*f.spot((.085,.61,.14),(.03,.03,.05)));f.mx((.50,.42,.28),f.is_('body')*S(.60,.70,f.Y+.02*f.no)*.35)
    def fl_(xx,yy):
        k=np.full(xx.shape,.72);v=(np.abs(np.sin(xx*.055+yy*.018))<.10)|(np.abs(np.sin(yy*.05+np.sin(xx*.05)))<.08);return np.stack([np.where(v,58,k*200),np.where(v,44,k*205),np.where(v,32,k*205)],-1)
    def dl_(xx,yy):v=(np.abs(np.sin(xx*.055+yy*.018))<.10)|(np.abs(np.sin(yy*.05+np.sin(xx*.05)))<.08);return np.where(v,.98,.66)
    def extra(X):
        def blatt(p0,d,ln,br):
            d=A3(*d);d/=np.linalg.norm(d);q=np.cross([0,1,0],d);t=np.linspace(0,1,7);bw=np.interp(t,[0,.2,.6,.88,1],[.12,.55,1,.8,.12])*br;P=np.array([[A3(*p0)+d*ln*a+q*b*(k-.35) for k in np.linspace(0,1,4)] for a,b in zip(t,bw)]);uv=np.array([[((518+116*a)/1024,(902+116*k)/1024) for k in np.linspace(0,1,4)] for a in t]);X.fluegel(P,uv,rg=4,x=0.)
        if mu:
            blatt((.035,.61,.02),(1,.10,-.75),.58,.17);X.ball((.038,.482,.200),.034,(.8,.1,.6),'head',8,5,cell=1,rg=7)
            for z,a in((.10,.5),(.03,-.1),(-.04,-.8)):X.rohr([(.05,.46,z),(.20,.60,z+a*.20),(.34,.38,z+a*.42),(.40,.10,z+a*.62),(.43,.03,z+a*.70)],[.012,.010,.008,.005,.003],'body',1,5)
            X.rohr([(.02,.52,.22),(.06,.56,.32),(.10,.52,.42)],[.006,.004,.002],'head',1,4)
        else:
            blatt((.055,.665,.06),(1,.10,-.48),.78,.22);blatt((.050,.640,-.02),(1,.02,-.85),.52,.17);X.ball((.088,.560,.272),.062,(.85,.15,.5),'head',12,7,cell=1,rg=7,sc=(.75,1.15,.7))
            for z,a in((.13,.7),(.04,-.1),(-.05,-.9)):X.rohr([(.08,.47,z),(.21,.47,z+a*.12),(.27,.27,z+a*.24),(.25,.12,z+a*.18),(.27,.05,z+a*.22)],[.022,.026,.019,.012,.007],'body',4,6,ur=(0,0),vr=(1016,0)) if 0 else X.rohr([(.08,.47,z),(.21,.47,z+a*.12),(.27,.27,z+a*.24),(.25,.12,z+a*.18),(.27,.05,z+a*.22)],[.022,.026,.019,.012,.007],'body',1,6)
            X.rohr([(.030,.60,.325),(.065,.70,.39),(.13,.71,.50),(.18,.66,.58)],[.011,.010,.010,.006],'head',1,5);X.horn((.040,.435,.30),(.2,-.7,.5),(-1,-.6,.3),.075,.018,'head',1,seg=5,sides=6);X.horn((0,.355,-.65),(0,-.55,-1),(0,-1,-.45),.16,.016,'abd',1,seg=6,mir=False)
    J=dict(body=[0,.55,.04],head=[0,.52,.15],abd=[0,.53,-.08],w1=[.045,.65,.02],w2=[3,.6,0],w3=[4,.6,0])
    bau(NAME,g,sd,((-.17,.28,-.72),(.17,.70,.40)),.0048,2400 if mu else 3200,malen,(90,.0008,.06,1.),BN,J,extra=extra,auge=(60,20,14),zelle=fl_,durch=dl_,gelenk=(3,4))
