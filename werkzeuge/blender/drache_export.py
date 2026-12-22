# Teil 2: Hörner, Zacken, Krallen, Zähne, Flügel, Gewichte, Texturen -> modelle/drache.bin
bpy.ops.wm.open_mainfile(filepath=WK+'dr.blend');rng=np.random.default_rng(5)
BN=['body','hips','n1','n2','n3','head','jaw','t1','t2','t3','t4','ful','fur','fll','flr','hul','hur','hll','hlr'];B=BN.index
R_=lambda x0,y0,x1,y1:(x0/2048,y0/2048,x1/2048,y1/2048)
UVM=R_(0,1540,1020,2044);UVH=R_(1028,1540,1276,1788);UVS=R_(1284,1540,1530,1788);UVE=R_(1028,1796,1276,2044);UVT=R_(1284,1796,1530,2044)
def uvp(r,u,v):return np.stack([r[0]+(r[2]-r[0])*u,r[1]+(r[3]-r[1])*v],-1)
# Gewichte am Rumpf: Kette von hinten nach vorn
CH=[('t4',JU(1)-.0),('t3',JU(2)+.05),('t2',JU(3)+.1),('t1',JU(4)+.25),('hips',JU(6)+.12),('body',JU(9)-.12),('n1',JU(10)-.05),('n2',JU(11)-.02),('n3',JU(12)-.02),('head',99)]
def wtrunk(u):
    W=np.zeros((len(u),19));rest=np.ones(len(u))
    for n,e in CH:k=1-S(e-.16,e+.16,u) if e<90 else np.ones(len(u));W[:,B(n)]=rest*k;rest=rest*(1-k)
    return W
def weights_(p):
    P=np.c_[np.abs(p[:,0]),p[:,1:]];_,i=kS.query(p[:,1:3]);W=wtrunk(us[i]);h=S(1.0,1.12,p[:,2])*S(1.50,1.60,p[:,1]);H=np.zeros_like(W);H[:,B('head')]=1;W=W*(1-h[:,None])+H*h[:,None]
    g=legs(P);t=trunk(P);G=np.stack([t,g['fu'],g['fl'],g['hu'],g['hl']],1);w=np.exp(-(G-G.min(1,keepdims=True))/.028);w[:,1:3]*=(p[:,2]>-.05)[:,None];w[:,3:]*=(p[:,2]<-.02)[:,None];w/=w.sum(1,keepdims=True);O=W*w[:,:1];sd=(p[:,0]<0).astype(int)
    for k,n in((1,'fu'),(2,'fl'),(3,'hu'),(4,'hl')):
        for s,c in((0,'l'),(1,'r')):O[:,B(n+c)]+=w[:,k]*(sd==s)
    return O
parts=[];UPY=lambda uv:np.c_[uv[:,0],1-uv[:,1]]
for n in('leib','kiefer'):
    vi,p,nr,tg,uv,T=split(bpy.data.objects[n+'_low']);q=yup(p)
    if n=='leib':W=weights_(q)
    else:W=np.zeros((len(q),19));W[:,B('jaw')]=1
    j,w=top4(W);parts.append((n,q,yup(nr),np.c_[yup(tg[:,:3]),tg[:,3]],UPY(uv),np.full(len(q),3),j,w,T))
# Kegelförmige Teile sammeln
class Sam:
    def __init__(s):s.V=[];s.N=[];s.T=[];s.U=[];s.F=[];s.J=[];s.W=[];s.R=[]
    def add(s,V,N,T,U,F,j,w,reg):
        b=len(s.V) and sum(map(len,s.V));V=np.asarray(V);s.V.append(V);s.N.append(N);s.T.append(np.c_[T,np.ones(len(V))]);s.U.append(U);s.F.append(np.asarray(F)+(b or 0));s.J.append(np.broadcast_to(j,(len(V),4)));s.W.append(np.broadcast_to(w,(len(V),4)));s.R.append(np.full(len(V),reg))
    def part(s,n):c=np.concatenate;return (n,c(s.V),c(s.N),c(s.T),c(s.U),c(s.R),c(s.J),c(s.W),c(s.F))
def tube(c,r,sides,uvr,flat=1,ref=(1,0,0),vr=(0,1),ur=(0,1),tip=True):
    c=np.asarray(c,float);n=len(c);r=np.broadcast_to(r,n);tg=nz(np.gradient(c,axis=0));a=nz(np.cross(tg,np.cross(np.broadcast_to(a3(*ref),c.shape),tg)));b=np.cross(tg,a);V=[];N=[];T=[];Uv=[];F=[]
    for i in range(n):
        for k in range(sides+1):
            an=k/sides*2*np.pi;d=a[i]*np.cos(an)*flat+b[i]*np.sin(an);nn=nz(a[i]*np.cos(an)/flat+b[i]*np.sin(an));V.append(c[i]+d*r[i]);N.append(nn);T.append(tg[i]);Uv.append(uvp(uvr,ur[0]+(ur[1]-ur[0])*abs(k/sides*2-1),vr[0]+(vr[1]-vr[0])*i/(n-1)))
    for i in range(n-1):
        for k in range(sides):e=i*(sides+1)+k;f=e+sides+1;F+=[[e,f,e+1],[e+1,f,f+1]]
    return np.array(V),np.array(N),np.array(T),np.array(Uv),F
one=lambda b:(np.array([b,0,0,0]),np.array([1.,0,0,0]))
H=Sam();mir=lambda X:[X[0]*[-1,1,1],X[1]*[-1,1,1],X[2]*[-1,1,1],X[3],np.array(X[4])[:,[0,2,1]]]
def horn(p0,d0,d1,ln,r,b,sides=7,seg=7,uvr=UVH,reg=7,flat=1,ref=(1,0,0),both=True,w=None,pw=.9):
    t=np.linspace(0,1,seg+1);d=nz(a3(*d0)*(1-t[:,None])+a3(*d1)*t[:,None]);c=np.array(p0,float)+np.r_[[[0,0,0]],np.cumsum((d[1:]+d[:-1])/2*ln/seg,axis=0)];X=tube(c,r*np.maximum(1-t**1.25,.03)**pw,sides,uvr,flat,ref);jj,ww=one(B(b)) if w is None else w
    H.add(*X,jj,ww,reg)
    if both:
        if w is None and b[-1]=='l' and b[:-1] in('fl','hl'):jj,ww=one(B(b[:-1]+'r'))
        H.add(*mir(X),jj,ww,reg)
horn(HS(.055,1.835,1.17),(.30,.62,-.75),(.10,-.12,-1),.62,.056,'head',9,11)
horn(HS(.092,1.80,1.13),(.72,.22,-.70),(.25,.18,-1),.34,.036,'head',7,8)
horn(HS(.112,1.745,1.13),(.75,-.20,-.65),(.35,-.05,-1),.22,.027,'head',6,6)
horn(HS(.088,1.700,1.10),(.65,-.55,-.55),(.3,-.3,-1),.15,.020,'head',6,5)
horn(HS(.0,1.628,1.44),(0,-1,.05),(0,-.7,-.8),.11,.022,'jaw',6,5,both=False)
for zz,l in((1.50,.06),(1.42,.075),(1.33,.055)):horn(HS(.0,1.79+(1.52-zz)*.22,zz),(0,.8,-.4),(0,.4,-1),l,.018,'head',5,3,flat=.5,both=False)
# Rückenzacken
def surf(p,d,f):
    lo,hi=0.,.7
    for _ in range(22):
        m=(lo+hi)/2;v=f((p+d*m)[None])[0]
        if v<0:lo=m
        else:hi=m
    return p+d*lo
u=.10
while u<JU(12)-.05:
    i=int(u/UM*259);p=surf(sp[i,:3],dor[i],full);th=sp[i,3];l=.075+.40*th;l*=1.15 if u>JU(9) else 1;d=nz(dor[i]*.75-tan[i]*.75);W=wtrunk(np.array([u]));j,w=top4(W);horn(p-d*.03,d,nz(dor[i]*.25-tan[i]),l*(.9+.2*rng.random()),.020+.11*th,'body',6,4,flat=.36,both=False,w=(j[0],w[0]));u+=.075+.34*th
for l,dx,dy in((.30,0,.10),(.24,.75,.1),(.20,0,-.55),(.17,.5,.6)):horn((0,.345,-3.0),(dx,dy,-.8),(dx*.5,dy*.5,-1),l,.030,'t4',6,5,flat=.5,ref=(1,0,0) if dx<.6 else (0,1,0),both=dx>0)
# Krallen
for x,z in((-.055,.0),(0,.025),(.055,.0)):horn((.300+x*1.75,.040,.555+z),(x*2,.25,1),(x*2,-.95,.55),.125,.030,'fll',6,5)
for x,z in((-.058,.0),(0,.028),(.058,.0)):horn((.300+x*1.75,.040,-.26+z),(x*2,.25,1),(x*2,-.95,.55),.125,.031,'hll',6,5)
horn((.335,.045,.31),(.3,.0,-1),(.2,-.6,-.8),.08,.02,'fll',5,4);horn((.33,.045,-.53),(.3,0,-1),(.2,-.6,-.8),.08,.02,'hll',5,4)
# Zähne entlang der Kieferkante
def edge(f,y,z):
    xs=np.linspace(0,.15,200);v=f(np.stack([xs,0*xs+y,0*xs+z],-1));k=np.where(v<0)[0];return xs[k[-1]] if len(k) else None
for f,b,y0,sgn,zz in((_skull,'head',1.690,-1,np.linspace(1.24,1.605,17)),(_jawf,'jaw',1.660,1,np.linspace(1.24,1.55,14))):
    for i,z in enumerate(zz):
        y=y0+(z-1.1)*-.03;x=edge(f,y+(.012 if sgn<0 else -.008),z)
        if x is None:continue
        big=1.75 if (sgn<0 and i in(14,11)) or (sgn>0 and i in(12,)) else 1;l=(.030+.012*rng.random())*big;horn(HS(max(.004,x-.010),y-sgn*.004,z),(.12,sgn,.0),(.0,sgn,-.35),l*HK,.0085*HK*(1.25 if big>1 else 1),b,5,3,uvr=UVT,pw=.75)
parts.append(H.part('horn'))
# Zunge
Z=Sam();t=np.linspace(0,1,8);c=np.stack([0*t,1.655+.012*np.sin(t*3),1.16+.34*t],-1);c=HC+(c-HC)*HK;X=tube(c,.050*np.sqrt(np.maximum(1-t**3,.02)),8,UVE,.0+1,(1,0,0),vr=(.86,.98),ur=(.86,.98));X[0][:,1]=c[0,1]+(X[0][:,1]-c[0,1])*.35;Z.add(*X,*one(B('jaw')),7);parts.append(Z.part('zunge'))
# Augen
def ball(cn,r,d,b,reg,name,sg=14,rg_=8):
    d=nz(a3(*d));s=nz(np.cross([0,1,0],d));up=np.cross(d,s);vs=[];uu=[];F=[]
    for a in range(rg_+1):
        th=a/rg_*np.pi*.62
        for k in range(sg):ph=k/sg*2*np.pi;vs.append(d*np.cos(th)+(s*np.cos(ph)+up*np.sin(ph))*np.sin(th));q=min(1,th/1.2)*.42;uu.append(uvp(UVE,.42+np.cos(ph)*q,.42-np.sin(ph)*q))
    for a in range(rg_):
        for k in range(sg):i=a*sg+k;m=a*sg+(k+1)%sg;F+=[[i,i+sg,m],[m,i+sg,m+sg]]
    vs=np.array(vs);j,w=one(B(b));return (name,np.array(cn)+vs*r,vs,np.c_[vs*0+s,np.ones(len(vs))],np.array(uu),np.full(len(vs),reg),np.broadcast_to(j,(len(vs),4)),np.broadcast_to(w,(len(vs),4)),np.array(F))
for s in(1,-1):parts.append(ball(HS(s*.077,1.793,1.300),.0315,(s*.90,.06,.42),'head',5,'auge'+('l' if s>0 else 'r')))
# ---- Flügel (eigene Knochenliste)
WN=['wb']+[a+s for s in'lr' for a in('ua','fa','f1','f2','f3','f4')];w_=WN.index
JS=a3(.17,1.10,.26);JE=a3(.72,1.42,-.04);JW=a3(1.36,1.66,.36);TP=[a3(3.20,1.42,.20),a3(2.92,1.18,-.90),a3(2.22,.98,-1.62),a3(1.36,.92,-1.72)]
F_=Sam();lt=np.linspace
def mj(*q):   # Paare (Knochen, Gewicht)
    return q
def bend(a,b,k,n):t=lt(0,1,n)[:,None];return a+(b-a)*t+a3(0,1,0)*k*np.sin(t*np.pi)
def addt(c,r,bn,uvr,sides=7,bl=None,vr=(0,1)):
    X=tube(c,r,sides,uvr,1,(0,1,0),vr=vr);n=len(c);k=sides+1;j=np.zeros((n*k,4),int);w=np.zeros((n*k,4));j[:,0]=w_(bn);w[:,0]=1
    if bl:
        f=S(.78,1,np.repeat(lt(0,1,n),k))*.5;j[:,1]=w_(bl);w[:,1]=f;w[:,0]=1-f
    FL.append((X,j,w))
FL=[]
t=lt(0,1,9);addt(bend(JS,JE,.03,9),.085-.030*t+.030*np.sin(t*np.pi),'ual',UVS,8,'fal',(0,.5));addt(bend(JE,JW,.03,10),.056-.022*lt(0,1,10)+.020*np.sin(lt(0,1,10)*np.pi),'fal',UVS,8,None,(.1,.7))
FG=[]
for i,T_ in enumerate(TP):n=12;c=bend(JW,T_,.10,n);FG.append(c);addt(c,.030*(1-lt(0,1,n)*.82)+.007*np.abs(np.sin(lt(0,1,n)*np.pi*3))*(1-lt(0,1,n)),'f%dl'%(i+1),UVH,6,None,(.0,.6))
# Daumenkralle
c=JW+a3(0,.02,.02);d=np.array([[0,-.02,-.05],[.02,.05,.07],[.03,.06,.14],[.02,.03,.20]]);X=tube(c+d,[.032,.026,.016,.002],6,UVH,1,(1,0,0));j,w=one(w_('fal'));FL.append((X,np.broadcast_to(j,(len(X[0]),4)),np.broadcast_to(w,(len(X[0]),4))))
for X,j,w in FL:
    reg=3 if X[3][:,0].min()>UVS[0]-.001 and X[3][:,0].max()<UVS[2]+.001 else 7
    F_.add(*X,j,w,reg);j2=np.where(j>0,j+6,0);F_.add(*mir(X),j2,w,reg)
parts.append(F_.part('fluegelarm'))
M_=Sam();ns,nt=13,7
def sheet(P,Wj,Ww,uv):   # P[ns,nt,3]
    ns_,nt_=P.shape[:2];ds=np.gradient(P,axis=0);dt=np.gradient(P,axis=1);N=nz(np.cross(ds,dt));N*=np.sign(N[...,1:2].mean()+1e-9);F=[]
    for a in range(ns_-1):
        for b in range(nt_-1):i=a*nt_+b;F+=[[i,i+nt_,i+1],[i+1,i+nt_,i+nt_+1]]
    F=np.array(F);v=P.reshape(-1,3);n=N.reshape(-1,3);T=nz(ds.reshape(-1,3));j=Wj.reshape(-1,4);w=Ww.reshape(-1,4)
    for sgn in(1,-1):
        X=[v+n*sgn*.005,n*sgn,T,uv.reshape(-1,2),F if sgn>0 else F[:,[0,2,1]]];M_.add(*X,j,w,2);M_.add(*mir(X),np.where(j>0,j+6,0),w,2)
S_,T_=np.meshgrid(lt(0,1,ns),lt(0,1,nt),indexing='ij')
from scipy.interpolate import interp1d
gi=lambda c,s:interp1d(lt(0,1,len(c)),c,axis=0)(s)
for i in range(3):   # zwischen den Fingern
    a,b=FG[i],FG[i+1];lim=1-.20*np.sin(T_*np.pi)**.8;s=S_*lim*.985;P=gi(a,s)*(1-T_[...,None])+gi(b,s)*T_[...,None];P[...,1]-=np.sin(T_*np.pi)*s*.10;j=np.zeros((ns,nt,4),int);w=np.zeros((ns,nt,4));j[...,0]=w_('f%dl'%(i+1));j[...,1]=w_('f%dl'%(i+2));k=S(0,1,T_);w[...,0]=1-k;w[...,1]=k;sheet(P,j,w,uvp(UVM,(i+T_*.98+.01)/4,s))
# hinterer Lappen: Finger 4 bis Körper
nt2=11;S2,T2=np.meshgrid(lt(0,1,ns),lt(0,1,nt2),indexing='ij');FR_=np.array([JW,(JW+JE)/2+[0,.03,0],JE,(JE+JS)/2+[0,.03,0],JS+[.03,-.03,-.03]]);BK_=a3(.21,.94,-.86);fr=gi(FR_,T2);bk=TP[3]*(1-T2[...,None])+BK_*T2[...,None];lim=(1-.24*np.sin(T2*np.pi)**.8);s=S2*lim*.985;P=fr*(1-s[...,None])+bk*s[...,None];e=T2<1e-6;P[:,0]=gi(FG[3],s[:,0]);P[...,1]-=np.sin(T2*np.pi)*s*.10
j=np.zeros((ns,nt2,4),int);w=np.zeros((ns,nt2,4));j[...,0]=w_('f4l');j[...,1]=w_('fal');j[...,2]=w_('ual');j[...,3]=0
kf=np.stack([S(.45,0,T2)*S(0,.35,s)+S(.08,0,T2),S(.5,0,T2)*(1-S(0,.5,s))+.0,np.exp(-((T2-.62)/.25)**2)*(1-S(.25,1,s)),S(.35,1,T2)*(.15+S(0,.7,s))+S(.93,1,T2)],-1)+1e-4;w=kf/kf.sum(-1,keepdims=True);sheet(P,j,w,uvp(UVM,(3+T2*.98+.01)/4,s))
# vordere Spannhaut Schulter-Ellbogen-Handgelenk
ns3,nt3=5,9;S3,T3=np.meshgrid(lt(0,1,ns3),lt(0,1,nt3),indexing='ij');fr=gi(np.array([JS,(JS+JE)/2,JE,(JE+JW)/2,JW]),T3);ed=(JS+a3(0,.02,.12))*(1-T3[...,None])+JW*T3[...,None];ed[...,2]-=np.sin(T3*np.pi)*.10;P=fr*(1-S3[...,None])+ed*S3[...,None];j=np.zeros((ns3,nt3,4),int);j[...,0]=w_('ual');j[...,1]=w_('fal');k=S(.25,.75,T3);w=np.zeros((ns3,nt3,4));w[...,2]=S(.15,0,T3);w[...,0]=(1-k)*(1-w[...,2]);w[...,1]=k*(1-w[...,2]);sheet(P,j,w,uvp(UVM,.02+S3*.2,.05+T3*.4))
parts.append(M_.part('haut'))
r4=lambda v:np.asarray(v).round(4).tolist();sj=lambda i:r4(sp[int(_t[i]/UM*259),:3])
meta=dict(j=dict(body=[0,.85,.0],hips=sj(6),n1=sj(9),n2=sj(10),n3=sj(11),head=r4(HS(0,1.73,1.10)),jaw=r4(HS(0,1.68,1.15)),t1=sj(4),t2=sj(3),t3=sj(2),t4=sj(1),fu=[.24,.84,.37],fl=[.330,.47,.20],hu=[.21,.82,-.52],hl=[.335,.475,-.28],maul=r4(HS(0,1.675,1.60))),w=dict(s=r4(JS),e=r4(JE),h=r4(JW),f=[r4(x) for x in TP]))
parts=[(n,p,nr,tg,uv,rg,np.asarray(j),np.asarray(w),T) for n,p,nr,tg,uv,rg,j,w,T in parts]
pack(OUT+'drache.bin',parts,BN,meta,3.4);print({q[0]:len(q[8]) for q in parts})
# ---- Texturen
f=np.array(Image.open(WK+'farbe.png').convert('RGB')).astype(np.float32);n=np.array(Image.open(WK+'normal.png').convert('RGB')).copy();ao=np.array(Image.open(WK+'ao.png').convert('L').resize((2048,2048),Image.BILINEAR)).astype(np.float32)/255;f*=(.42+.58*ao)[...,None]
def patch(r,c,h,st):
    x0,y0,x1,y1=[int(round(q*2048)) for q in r];x0=max(0,x0-3);y0-=3;x1=min(2048,x1+3);y1=min(2048,y1+3);H,W=y1-y0,x1-x0;im=lambda a:np.array(Image.fromarray(a.astype(np.float32)).resize((W,H),Image.BILINEAR));C=np.stack([im(c[...,k]) for k in range(3)],-1);h=im(h);gy,gx=np.gradient(h);nn=nz(np.stack([-gx*st,gy*st,np.ones_like(h)],-1));f[y0:y1,x0:x1]=np.clip(C,0,255);n[y0:y1,x0:x1]=np.round((nn*.5+.5)*255)
from scipy.ndimage import gaussian_filter as gf
yy,xx=np.mgrid[0:256,0:256]/255.;ns_=gf(rng.normal(0,1,(256,256)),3)*6
# Horn: unten dunkel und rissig, Spitze heller, Ringe
ring=np.sin(yy*70+ns_*1.4)*.5+.5;fib=gf(rng.normal(0,1,(256,256)),(14,.7))*3;hb=.55+.45*ring;c=(a3(46,36,30)*(1-yy[...,None])+a3(150,128,98)*yy[...,None])*(1+.25*fib[...,None])*(.72+.28*hb[...,None]);patch(UVH,c,(hb*.6+fib*.4)*(1.2-yy)*3,1.0)
c=np.tile(a3(152,140,112),(256,256,1))*(.62+.38*S(0,.35,yy))[...,None]*(1+.1*fib[...,None]);patch(UVT,c,fib,.6)
# Schuppen
pt=rng.random((150,2));pp=np.concatenate([pt+[a,b] for a in(-1,0,1) for b in(-1,0,1)]);d,i=cKDTree(pp).query(np.stack([xx,yy],-1),k=2);e=np.clip((d[...,1]-d[...,0])/.03,0,1);tone=(.8+.4*rng.random(150))[i[...,0]%150];c=a3(96,22,16)*(tone*(.45+.55*e))[...,None];patch(UVS,c,e*3-d[...,0]*20,1.0)
# Flughaut 1020x504: vier Felder nebeneinander, v = vom Handgelenk nach außen; Adern, Falten, dunkle Ränder
H_,W_=504,1020;yy,xx=np.mgrid[0:H_,0:W_];v=yy/H_;fx=(xx/W_*4)%1;fi=(xx/W_*4).astype(int);nz1=gf(rng.normal(0,1,(H_,W_)),9)*14;nz2=gf(rng.normal(0,1,(H_,W_)),(10,2))*6;ve=np.zeros((H_,W_))
from PIL import ImageDraw
im=Image.new('L',(W_*2,H_*2));dr=ImageDraw.Draw(im)
def vein(x,y,a,w,dep,lo,hi):
    while y<H_*2 and w>.7:
        l=18;x2=x+np.sin(a)*l;y2=y+np.cos(a)*l
        if x2<lo or x2>hi:a=-a*.6;x2=np.clip(x2,lo,hi)
        dr.line([x,y,x2,y2],fill=255,width=max(1,int(w)));x,y=x2,y2;a+=rng.normal(0,.10)-a*.05;w*=.988
        if rng.random()<.085 and dep<4:vein(x,y,a+rng.choice([-1,1])*rng.uniform(.5,1.1),w*.62,dep+1,lo,hi)
for k in range(4):
    lo,hi=k*W_/2+4,(k+1)*W_/2-4
    for q in(.03,.97,.3,.52,.74):vein(lo+(hi-lo)*q,0,rng.normal(0,.08),5 if q in(.03,.97) else 4,0,lo,hi)
ve=np.array(im.resize((W_,H_),Image.BILINEAR)).astype(float)/255;vb=gf(ve,1.2);edg=np.exp(-np.minimum(fx,1-fx)/.05)
c=(a3(104,30,20)[None,None]*(1-v[...,None])+a3(150,58,34)[None,None]*v[...,None])*(1+.16*nz1+.16*nz2)[...,None];c=c*(1-.50*vb[...,None])*(1-.45*edg[...,None])*(1-.35*S(.90,1,v))[...,None]
patch(UVM,c,vb*4+nz2*2.2+nz1*2,.55)
# Auge: Schlitzpupille, glühend; Ecke: Maulfleisch
yy,xx=np.mgrid[0:256,0:256]/255.;x=(xx-.42)/.42;y=(yy-.42)/.42;r=np.hypot(x,y);an=np.arctan2(y,x);c=(a3(255,196,60)*(1-np.clip(r,0,1))[...,None]+a3(225,84,12)*np.clip(r,0,1)[...,None])*(.78+.22*np.sin(an*41+3*np.sin(an*9)))[...,None];c[(np.abs(x)<.13*np.sqrt(np.clip(1-(y/.82)**2,0,1)))]=[8,4,3];c[r>.92]=[26,10,8];c[np.hypot(x+.28,y+.3)<.12]=255;c[(xx>.85)|(yy>.85)]=[104,34,34];patch(UVE,c,yy*0,0)
n[...,2]=255
Image.fromarray(np.clip(f,0,255).astype(np.uint8)).save(OUT+'drache_f.webp',quality=82,method=6);Image.fromarray(n).save(OUT+'drache_n.webp',quality=80,method=6);print([os.path.getsize(OUT+'drache'+e)//1024 for e in('.bin','_f.webp','_n.webp')],round(time.time()-T0,1),'s')
