# Frisuren und Bärte als Strähnen-Karten: SEX=f|m, schreibt modelle/frisur_f.bin bzw. frisur_m.bin (nutzt die Texturen der Figur)
import os;WK=os.environ.get('WK','/tmp/work/');FR=os.environ.get('SEX')=='f'
exec(open('/tmp/work/bl/export.py').read())
D=pickle.load(open(WK+'hum.pkl','rb'));bpy.ops.wm.open_mainfile(filepath=WK+'hum.blend');BN=D['BN'];WB=D['WB'];B=D['B'];rng=np.random.default_rng(11)
vs=lambda o:(np.array([v.co[:] for v in o.data.vertices]),np.array([v.normal[:] for v in o.data.vertices]))
hd=bpy.data.objects['head'];co,nm=vs(hd);tc,tn=vs(bpy.data.objects['tunika']);hw=WB[:,BN.index('head')]
hs=B[hw>.6];ht=cKDTree(hs);C=np.array([0,-.045,.80]);TOP=hs[:,2].max()
# Körper und Stoff als Auflage für langes Haar
q=(co[:,2]<.72)&(co[:,2]>.5);SP=np.r_[co[q],tc];SN=np.r_[nm[q],tn];bt=cKDTree(SP);wt=cKDTree(B)
def elev(p):
    d=p-C;return np.degrees(np.arctan2(np.abs(d[...,0]),-d[...,1])),np.degrees(np.arctan2(d[...,2],np.hypot(d[...,0],d[...,1])))
HL=[45,44,36,22,12,16,6,-24,-40,-43] if FR else [50,49,40,26,14,18,8,-22,-38,-41]
hairline=lambda az:np.interp(az,[0,25,45,62,80,95,110,125,150,180],HL)
def on(c):a,e=elev(c);return (e>hairline(a))&(c[...,2]>.72)
me=hd.data;me.calc_loop_triangles();TR=np.array([x.vertices[:] for x in me.loop_triangles]);TC=co[TR].mean(1)
def samp(k,n):
    t=TR[k];a=np.linalg.norm(np.cross(co[t[:,1]]-co[t[:,0]],co[t[:,2]]-co[t[:,0]]),axis=1);i=rng.choice(len(t),n,p=a/a.sum());u=rng.random((n,2));m=u.sum(1)>1;u[m]=1-u[m];w=np.c_[1-u.sum(1),u];return (co[t[i]]*w[...,None]).sum(1),(nm[t[i]]*w[...,None]).sum(1)
U_=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
OUTP={};cur=None
def start(n):
    global cur;cur=OUTP[n]=dict(V=[],N=[],U=[],T=[],H=[])
def ribbon(pts,w,o,head=False,taper=.55):
    pts=np.asarray(pts);s=len(pts)-1;tg=U_(np.gradient(pts,axis=0));sd=U_(np.cross(tg,o));col=rng.integers(0,8);fl=rng.random()<.5;b=len(cur['V']);W=np.linspace(1,taper,s+1)**.6*w/2
    for i in range(s+1):
        for e in(-1,1):cur['V'].append(pts[i]+sd[i]*e*W[i]-o[i]*.002*(i>0));cur['N'].append(U_(o[i]*.9+sd[i]*e*.45));cur['U'].append(((col+(.04 if (e<0)!=fl else .96))/8,1-i/s))
    for i in range(s):a=b+i*2;cur['T']+=[[a,a+1,a+3],[a,a+3,a+2]]
def grow(P,N,flow,L,wd,seg,lift,grav=.35,fk=.25,body=0,curl=0,cw=.03,xm=.17):
    for p,n in zip(P,N):
        n=U_(n);l=L(p)*(.8+.4*rng.random());d=U_(flow(p,n)*(1-lift)+n*lift);q=p-n*.002;pts=[q]
        f=flow(p,n)
        for s in range(seg):
            if body and s:o=U_((q-C)*[1,1,.25]);d=U_(d-o*max(0,d@o-.05))
            d=U_(d+f*fk+np.array([0,0,-grav*.35]));q=q+d*l/seg;_,ix=ht.query(q);o=U_(q-C);r=np.linalg.norm(hs[ix]-C)+.0045+.006*min(1,(s+1)/seg*2)*lift*2
            if np.linalg.norm(q-C)<r:q=C+o*r
            if body:
                for _ in range(2):
                    _,i4=bt.query(q,k=4);nb=U_(SN[i4].mean(0));h=(q-SP[i4].mean(0))@nb;nd=body*(.6+.8*rng.random())
                    if h<nd and q[2]<.72:q=q+nb*min(nd-h,.03)
            pts.append(q)
        pts=np.array(pts)
        if pts[:,2].max()>TOP+(.013 if body else .5) or np.abs(pts[:,0]).max()>xm:continue
        o=U_(pts-C)
        if curl:
            tg=U_(np.gradient(pts,axis=0));sd=U_(np.cross(tg,o));t=np.linspace(0,l,seg+1);ph=rng.random()*6;k=(np.minimum(1,t/l*4)*curl)[:,None];pts=pts+sd*k*np.sin(t*6.28/cw+ph)[:,None]+o*k*(1+np.cos(t*6.28/cw+ph))[:,None]*.6
        ribbon(pts,wd*(.75+.5*rng.random()),o)
def pull(P,G,wd,seg=6,lift=.004,part=None):
    """Haar straff über den Schädel zum Sammelpunkt G"""
    g=U_(np.array(G)-C);R=np.linalg.norm(np.array(G)-C)
    for p in P:
        a=U_(p-C);w=np.arccos(np.clip(a@g,-1,1));t=np.linspace(0,1,seg+1);d=(np.sin((1-t)*w)[:,None]*a+np.sin(t*w)[:,None]*g)/max(np.sin(w),1e-3);d=U_(d);d+=rng.normal(0,.012,3)*np.sin(t*np.pi)[:,None];d=U_(d)
        _,ix=ht.query(C+d*.12,k=3)
        for _ in range(3):
            r0=(np.linalg.norm(hs[ix]-C,axis=-1)).mean(1);_,ix=ht.query(C+d*r0[:,None],k=3)
        r=r0+lift*(.6+.8*rng.random())*np.minimum(1,t*5+.1);r=r*(1-t**6)+np.maximum(r,R)*t**6;x=C+d*r[:,None];a_,e_=elev(x[1:])
        if ((a_<75)&(e_<hairline(a_)-3)).any():continue   # keine Strähne quer übers Gesicht
        ribbon(x,wd*(.8+.4*rng.random()),d,taper=.45)
def tube(c,rad,sides=6,vrep=1,flat=1):
    c=np.asarray(c);n=len(c);tg=U_(np.gradient(c,axis=0));up=np.array([.13,.97,.2]);s=U_(np.cross(tg,up));o=np.cross(s,tg);b=len(cur['V']);col=rng.integers(0,8);rad=np.broadcast_to(rad,n)
    for i in range(n):
        for k in range(sides+1):
            a=k/sides*2*np.pi;v=s[i]*np.cos(a)+o[i]*np.sin(a)*flat;cur['V'].append(c[i]+v*rad[i]);cur['N'].append(U_(v));cur['U'].append(((col+.36+.28*abs(k/sides*2-1))/8,.80-.42*abs(((i/(n-1)*vrep)%1)*2-1)))
    for i in range(n-1):
        for k in range(sides):a=b+i*(sides+1)+k;d=a+sides+1;cur['T']+=[[a,a+1,d+1],[a,d+1,d]]
def path(pts,n):
    pts=np.array(pts,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))];from scipy.interpolate import CubicSpline;return CubicSpline(t,pts)(np.linspace(0,t[-1],n)),t[-1]
def rest(c,d):
    c=c.copy()
    for _ in range(3):
        _,i=bt.query(c,k=6);nb=U_(SN[i].mean(1));h=((c-SP[i].mean(1))*nb).sum(1);k=c[:,2]<.71;c+=nb*(np.clip(d-h,0,.04)*k)[:,None];c[1:-1]=c[1:-1]*.5+(c[:-2]+c[2:])*.25
    return c
def braid(pts,r=.013,n=None,tail=.05,r1=.6,body=True,sides=5):
    l=path(pts,8)[1];n=n or int(l/.0095);c,_=path(pts,n)
    if body:c=rest(c,r*1.3)
    tg=U_(np.gradient(c,axis=0));_,i=wt.query(c,k=3);o=U_(c-np.array([0,0,1])*c[:,2:]-[0,-.02,0]);o=U_(o-tg*(o*tg).sum(1)[:,None]);s=np.cross(tg,o);t=np.linspace(0,l,n);k=np.linspace(1,r1,n)
    for j in range(3):
        f=t/(r*5.2)*2*np.pi+j*2.094;tube(c+s*(np.sin(f)*r*.85*k)[:,None]+o*(np.sin(2*f)*r*.42*k)[:,None],r*.72*k,sides,vrep=l/.06)
    e=c[-1];d=U_(c[-1]-c[-4])
    for _ in range(10):
        v=U_(d+rng.normal(0,.16,3));P_=np.array([e-d*.006+v*x for x in np.linspace(0,tail,4)]);ribbon(P_,.014,np.tile(o[-1],(4,1)))
    return c
def bun(c,ax,R,turns=2.6,r=.0125):
    c=np.array(c,float);ax=U_(np.array(ax,float));a=U_(np.cross(ax,[.3,.2,1]));b=np.cross(ax,a);n=int(turns*18);t=np.linspace(0,1,n);an=t*turns*2*np.pi;rr=(R-r)*(1-t**1.4*.85);z=np.sqrt(np.maximum(0,1-(rr/R)**2))*R*.62
    tube(c+ax*z[:,None]+a*(np.cos(an)*rr)[:,None]+b*(np.sin(an)*rr)[:,None],r*(1-.2*t),6,vrep=turns*3)
    for i in range(16):
        f=rng.random()*6.28;t=np.linspace(0,1.5,5)+f;p=c+ax*(R*(.1+.45*rng.random()))+(a*np.cos(t)[:,None]+b*np.sin(t)[:,None])*(R*1.02);ribbon(p,.012,U_(p-c+ax*.01))
def lock(base,pts,n,wd,spread,curl=0,cw=.05,body=True,seg=9):
    """offener Schweif aus einem Bündel"""
    c,l=path(pts,seg+1);a=np.array([1.,0,0])
    if body:c=rest(c,.018)
    tg=U_(np.gradient(c,axis=0))
    for _ in range(n):
        o0=rng.normal(0,1,3);o0/=max(1,np.linalg.norm(o0)/1.3);t=np.linspace(0,1,seg+1)[:,None];off=(o0-tg*(tg@o0)[:,None])*spread*(.35+.65*np.sin(np.minimum(1,t*1.5)*1.57))*(1-.35*t);e=.78+.22*rng.random();p=c+off
        if e<1:
            x=np.linspace(0,e,seg+1)*seg;i=np.minimum(x.astype(int),seg-1);f=(x-i)[:,None];p=p[i]*(1-f)+p[i+1]*f
        o=U_(off+U_(c-[0,-.02,0]-np.array([0,0,1])*c[:,2:])*spread*.8)
        if curl:s=np.cross(tg,o);p=p+s*(curl*np.sin(t*l/cw*6.28+rng.random()*1.5)*np.minimum(1,t*4))
        ribbon(p,wd*(.8+.4*rng.random()),o,taper=.5)
# ---- Kopfhaut-Kappe unter allen Frisuren
def cap(name,fn=on,off=.0013):
    start(name);l=bpy.data.objects['head_low'];lc,ln=vs(l);tr=np.array([p.vertices[:] for p in l.data.polygons]);k=np.array([fn(lc[t].mean(0)) for t in tr]);tr=tr[k]
    for t in tr:
        b=len(cur['V'])
        for i in t:
            a,e=elev(lc[i]);f=np.clip((e-hairline(a))/9,0,1);cur['V'].append(lc[i]+ln[i]*off*(.3+.7*f));cur['N'].append(ln[i]);cur['U'].append(((int((lc[i][0]*60+50))%8*0+3+.5+.33*np.sin(lc[i][0]*90+lc[i][1]*70))/8,.12+.55*f))
        cur['T'].append([b,b+1,b+2])
cap('kappe')
CR=np.array([.015,.045,.925])
def flow(noise=.16,sw=.75):
    def f(p,n):
        d=p-CR;d=U_(d-n*(d@n));fr=np.clip((-p[1]-.06)/.08,0,1);d=d*(1-fr*.85)+np.array([sw*np.sign(p[0]+.012),.25,-.05])*fr*.85;d=d-n*(d@n)+rng.normal(0,noise,3);return U_(d)
    return f
def part(px=-.012,noise=.07):
    def f(p,n):
        s=np.sign(p[0]-px+rng.normal(0,.004));b=np.clip((p[1]+.03)/.07,0,1);d=np.array([s*(.9-.78*b),.5-.2*b,-.35-.5*b]);return U_(d-n*(d@n)+rng.normal(0,noise,3))
    return f
def back(noise=.08):
    def f(p,n):d=np.array([p[0]*2,1,-.1-.9*np.clip((p[1]+.02)/.1,0,1)]);return U_(d-n*(d@n)+rng.normal(0,noise,3))
    return f
ON=on(TC)
def hang(z1,n=420,px=-.012,wd=.024,seg=8,curl=0,cw=.05,body=.008,lift=.10):
    L=lambda p:max(.04,(p[2]-z1)+.35*np.hypot(p[0],p[1]+.045)*(p[2]>.85)+.05*(p[2]>.88));P,N=samp(ON&(TC[:,2]>.745),n);grow(P,N,part(px),L,wd,seg,lift,1.15,.10,body,curl,cw)
    P,N=samp(ON&(np.abs(TC[:,0]-px)<.018)&(TC[:,2]>.85),int(n*.2));grow(P,N,part(px),L,wd,seg,.06,1.15,.10,body,curl,cw)
    a,e=elev(co);i=np.where((np.abs(e-hairline(a))<4)&(co[:,2]>.77))[0];i=rng.choice(i,min(70,len(i)),replace=False);grow(co[i],nm[i],part(px),L,wd*.8,seg,.13,1.15,.10,body,curl,cw)
def tight(G,n=230,k=None,wd=.022):
    m=ON if k is None else ON&k;P,_=samp(m,n);pull(P,G,wd);a,e=elev(co);h=(np.abs(e-hairline(a))<3)&(co[:,2]>.73)
    if k is not None:h&=KC
    i=np.where(h)[0];i=rng.choice(i,min(75,len(i)),replace=False);pull(co[i],G,wd*.8)
def skull(d,off=.006):d=U_(np.array(d,float));_,i=ht.query(C+d*.12);i=ht.query(C+d*np.linalg.norm(hs[i]-C))[1];return C+d*(np.linalg.norm(hs[i]-C)+off)
NAP=skull([0,1,-.25]);HIGH=skull([0,.75,.65]);CROWN=skull([0,.25,1])
BK=lambda z:[0,.135,z]
short_=lambda p:np.interp(p[2],[.74,.80,.86,.93],[.022,.038,.058,.060])
def rim(fl,L,wd,seg,lift,n=75,**k):
    a,e=elev(co);i=np.where((np.abs(e-hairline(a))<3.5)&(co[:,2]>.73))[0];i=rng.choice(i,min(n,len(i)),replace=False);grow(co[i],nm[i],fl,L,wd,seg,lift,**k)
top=TC[:,2]>.865
S={}
def st(f):S[f.__name__.strip('_')]=f;return f
@st
def tail():tight(NAP);z=.52 if FR else .57;tube([NAP-[0,.006,.0],NAP+[0,.012,-.004]],[.017,.016],8);lock(NAP,[NAP,NAP+[0,.03,-.02],NAP+[0,.035,-.08],BK(z)],34,.024,.017)
@st
def braid_():tight(NAP);braid([NAP,NAP+[0,.02,-.02],NAP+[0,.02,-.08],BK(.50 if FR else .56)],.0145)
@st
def bun_():
    g=skull([0,1,.15] if FR else [0,.9,.45]);tight(g);bun(g-[0,.004,0],g-C,.036 if FR else .030)
@st
def messy():
    if FR:hang(.70,290,.0,.023,6,.005,.12,lift=.3)
    else:P,N=samp(ON,380);grow(P,N,flow(.5),lambda p:short_(p)*1.25,.019,4,.36,.3);rim(flow(.4),lambda p:short_(p)*.9,.015,3,.3)
@st
def curly():
    if FR:hang(.66,300,0,.020,12,.013,.085,.014,.22)
    else:P,N=samp(ON,430);grow(P,N,flow(.6,.4),lambda p:short_(p)*1.05,.015,7,.5,.1,curl=.007,cw=.024);rim(flow(.4),lambda p:short_(p)*.7,.013,5,.4,curl=.005,cw=.02)
@st
def long():hang(.50 if FR else .60,320,seg=7)
@st
def shoulder():hang(.665,330,seg=6)
@st
def buzz():P,N=samp(ON,520);grow(P,N,back(.3),lambda p:.010,.015,1,.12)
@st
def undercut():
    P,N=samp(ON,240);grow(P,N,back(.3),lambda p:.008,.015,1,.12);k=ON&(TC[:,2]>.875)&(np.abs(TC[:,0])<.062);P,N=samp(k,240)
    f=part(.045 if not FR else .04,.1);grow(P,N,f,lambda p:.085 if not FR else .15,.022,6,.2,.8,.15,.006 if FR else 0)
@st
def short():
    P,N=samp(ON,430);grow(P,N,flow(),short_,.019,4,.17);rim(flow(),lambda p:short_(p)*.8,.015,3,.22,90)
@st
def side():
    P,N=samp(ON&(TC[:,2]>.86),230);grow(P,N,part(.035,.08),lambda p:.082,.021,6,.14,.7,.2);P,N=samp(ON&(TC[:,2]<=.865),200);grow(P,N,back(.12),lambda p:np.interp(p[2],[.74,.86],[.02,.045]),.018,3,.10);rim(part(.035),lambda p:np.interp(p[2],[.74,.8,.87,.93],[.012,.022,.07,.08]),.015,4,.16)
@st
def mohawk():
    P,N=samp(ON,220);grow(P,N,back(.3),lambda p:.008,.015,1,.12);k=ON&(np.abs(TC[:,0])<.02)&((TC[:,1]<.02)|(TC[:,2]>.80));P,N=samp(k,230);grow(P,N,lambda p,n:U_(np.array([0,.5,.1])+rng.normal(0,.08,3)),lambda p:np.interp(p[2],[.78,.9],[.045,.08]),.022,4,.86,-.1,.12)
@st
def topknot():
    P,N=samp(ON,200);grow(P,N,back(.3),lambda p:.008,.015,1,.12);g=skull([0,.45,1]);P,_=samp(ON&(TC[:,2]>.855),190);pull(P,g,.022);bun(g-[0,0,.004],g-C,.027,2.2,.011)
@st
def wavy():hang(.53,290,-.012,.027,12,.011,.13)
@st
def highpony():g=HIGH;tight(g);tube([g-U_(g-C)*.006,g+U_(g-C)*.014],[.018,.017],8);lock(g,[g,g+[0,.045,.022],g+[0,.075,-.05],g+[0,.06,-.16],BK(.60)],38,.026,.019)
@st
def twin():
    global KC
    for s in(-1,1):
        KC=co[:,0]*s>0;g=skull([s*.75,.62,-.28]);tight(g,120,TC[:,0]*s>-.003);braid([g,g+[s*.012,.0,-.03],[s*.085,-.01,.66],[s*.088,-.135,.56],[s*.085,-.15,.47]],.0125)
@st
def sidebraid():
    global KC;g=skull([-.8,.45,-.5]);tight(g);braid([g,g+[-.01,-.005,-.03],[-.088,-.03,.655],[-.085,-.14,.56],[-.075,-.16,.46]],.0155)
@st
def crown():
    tight(skull([0,1,-.05]));a=np.linspace(0,2*np.pi,26);c=np.array([skull([np.sin(x),-np.cos(x),.72-.42*np.cos(x)*-1*.0-.30*(1-np.cos(x))/2],.007) for x in a])
    braid(c,.0135,n=62,tail=.004,r1=1,body=False)
@st
def bob():hang(.715,330,.02,.025,6,0,body=.006)
@st
def pixie():P,N=samp(ON,400);grow(P,N,part(.03,.14),lambda p:np.interp(p[2],[.74,.80,.86,.93],[.025,.045,.075,.085]),.019,5,.15,.6,.2);rim(part(.03,.1),lambda p:np.interp(p[2],[.76,.80,.87,.93],[.03,.05,.07,.07]),.015,4,.16,grav=.6)
@st
def spacebuns():
    global KC
    for s in(-1,1):KC=co[:,0]*s>0;g=skull([s*.72,.18,.85]);tight(g,120,TC[:,0]*s>-.003);bun(g-U_(g-C)*.004,g-C,.030,2.4,.0115)
ALL=(['short'] if FR else [])+['long','wavy','tail','braid','twin','sidebraid','bun','crown','bob','pixie','curly','messy','shoulder','highpony','spacebuns','side','mohawk','topknot','undercut','buzz']
# Schon gebaute Frisuren bleiben unverändert, neue werden hinten angehängt. ALLES=1 baut alle neu.
F_=OUT+('frisur_f' if FR else 'frisur_m')+'.bin';ALT=None
if os.path.exists(F_) and not os.environ.get('ALLES'):
    b_=open(F_,'rb').read();n_=struct.unpack('<I',b_[4:8])[0];ALT=(json.loads(b_[8:8+n_]),b_[8+n_:])
hat=lambda n:bool(ALT) and n in ALT[0]['r']
KC=None
for n in ALL:
    if not hat(n):start(n);S[n]()
# ---- Bärte
if not hat('b_full') or FR and not hat('b_short'):
    a,e=elev(TC);z=TC[:,2];x=np.abs(TC[:,0]);y=TC[:,1];FULL=(z<np.interp(a,[0,20,35,60,85],[.737,.737,.752,.785,.835]))&(z>np.interp(a,[0,40,90],[.700,.708,.75]))&(y<-.045)&(a<92);MU=(np.abs(z-(.7645-x*.25))<.0055)&(x<.036)&(y<-.10);CH=FULL&(x<.026);JAW=FULL&(z<np.interp(a,[0,30,60,85],[.722,.728,.765,.835]))
    dn=lambda s=1.1,nz=.16:(lambda p,n:np.array([np.sign(p[0])*s*(p[2]>.755),.04,-1.0])+rng.normal(0,nz,3));mu=lambda p:.017
    def B_(n,*l):
        start('b_'+n)
        for k,c,L,w,sg,li,gr in l:P,N=samp(k,c);grow(P,N,dn(),(L if callable(L) else (lambda p,L=L:L)),w,sg,li,grav=gr)
    def stub(c):
        a,e=elev(c);z=c[2];x=abs(c[0]);return ((np.interp(a,[0,40,90],[.698,.706,.75])<z<np.interp(a,[0,20,35,60,85],[.739,.739,.754,.787,.837])) and c[1]<-.045 and a<92) or (abs(z-(.766-x*.25))<.007 and x<.038 and c[1]<-.10)
    cap('b_stubble',stub,.0010);cur['U']=[(u,.06+.05*rng.random()) for u,v in cur['U']]
    B_('mustache',(MU,120,.020,.0115,3,.14,.3))
    B_('goatee',(CH,150,.030,.012,3,.16,.4),(MU,70,.014,.0105,2,.12,.3))
    B_('anchor',(FULL&(x<.030)&(z<.728),150,.022,.012,3,.16,.4),(FULL&(x<.007),50,.012,.010,2,.12,.3),(MU,90,.018,.0105,2,.12,.3))
    B_('mutton',(FULL&(x>.034),300,.017,.012,2,.2,.3))
    B_('small',(JAW,260,.013,.012,2,.12,.3))
    if FR and not hat('b_short'):B_('short',(FULL,430,.021,.0125,2,.15,.35),(MU,90,.015,.011,2,.12,.3))   # Mann: steckt schon im Modell
    lf=lambda a_,b_:(lambda p:a_ if p[2]<.75 and abs(p[0])<.045 else b_)
    B_('full',(FULL,420,lf(.045,.026),.0135,3,.2,.5),(MU,90,.018,.012,2,.14,.3))
    B_('long',(FULL,430,lf(.125,.04),.017,6,.16,1.0),(MU,90,.024,.012,3,.14,.3))
    B_('forked',(FULL,330,.026,.0135,3,.18,.5),(MU,90,.02,.012,2,.14,.3))
    ch=co[(np.abs(co[:,0])<.012)&(co[:,2]>.695)&(co[:,2]<.725)];ch=ch[np.argmin(ch[:,1])]
    for s in(-1,1):b=ch+[s*.016,.004,-.006];lock(b,[b,b+[s*.008,-.010,-.03],b+[s*.018,-.012,-.085]],16,.015,.010,body=False,seg=5)
    B_('braided',(FULL,330,.028,.0135,3,.18,.5),(MU,90,.022,.012,3,.14,.3));b=ch+[0,.002,-.008];braid([b,b+[0,-.012,-.03],b+[0,-.012,-.10]],.0105,n=20,tail=.02,body=False)
# ---- Export
parts=[]
for n,c in OUTP.items():
    if hat(n):continue
    V=np.array(c['V']);N=np.array(c['N']);U=np.array(c['U']);T=np.array(c['T']);U=np.c_[.75+U[:,0]*.25,1-U[:,1]*.5]
    if n[:2]=='b_':N=U_(N*[1,1,.4]+[0,-.1,.45])
    _,i=wt.query(V,k=8);W=WB[i].mean(1);H=np.zeros_like(W);H[:,BN.index('head')]=1;k=np.clip((V[:,2]-(.60 if n[:2]!='b_' else .5))/.10,0,1)[:,None]
    if n[:2]=='b_':k=np.full_like(k,1) if n[2:] in('long','forked','braided') else k*0
    W=W*(1-k)+H*k;W[:,5:]*=.0 if n[:2]!='b_' else 1;W/=W.sum(1,keepdims=True)+1e-9;j,w=top4(W);parts.append((n,yup(V),yup(N),np.tile([1.,0,0,1],(len(V),1)),U,np.full(len(V),4),j,w,T));print(n,len(V),len(T),end=' | ')
# Kompaktes Format AKH1: je Punkt Lage, Richtung, Bildstelle, zwei Knochen; Dreiecke zählen je Frisur ab null
R_={};vb=[[],[],[],[],[]];ib=[];b=io=0
if ALT:
    h0,d0=ALT;b,io,R_=h0['v'],h0['i'],h0['r'];o_=0
    for l,t_,k_ in((vb[0],'<i2',3),(vb[1],'<u2',2),(ib,'<u2',0),(vb[2],'i1',3),(vb[3],'u1',2),(vb[4],'u1',1)):
        a=np.frombuffer(d0,t_,io if not k_ else b*k_,o_);o_+=a.nbytes;l.append(a.reshape(-1,k_) if k_ else a)
for n,p,nr,tg,uv,rg_,jo,we,tr in parts:
    w2=we[:,:2]/we[:,:2].sum(1,keepdims=True);R_[n]=[io,len(tr)*3,b]
    for l,a in zip(vb,(np.round(np.clip(p/2,-1,1)*32767).astype('<i2'),np.round(np.clip(uv,0,1)*65535).astype('<u2'),np.round(nr*127).astype('i1'),jo[:,:2].astype('u1'),np.round(w2[:,:1]*255).astype('u1'))):l.append(a)
    ib.append(tr.ravel().astype('<u2'));b+=len(p);io+=len(tr)*3
# Offenes Haar: Strähnen, die quer vor der Kehle hängen oder steil abstehen, fallen weg
Pa=np.concatenate(vb[0])/32767*2;Ia=np.concatenate(ib).astype(int)
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
for n,(a,c,f) in R_.items():
    if n in('kappe','twin','braid','sidebraid','tail') or n[:2]=='b_':continue
    t=Ia[a:a+c].reshape(-1,3);m=t.max()+1;p=Pa[f:f+m];k=connected_components(coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),(m,m)),False)[1]
    weg=np.unique(k[(np.abs(p[:,0])<.047)&(p[:,2]>.0)&(p[:,1]<.715)|(n=='undercut')&(p[:,1]>.949)]);x=np.isin(k[t[:,0]],weg)
    if x.any():t[x]=0;Ia[a:a+c]=t.ravel();print(n,'Kehle frei:',x.sum())
ib=[Ia.astype('<u2')]
h=json.dumps(dict(v=b,i=io,s=2.0,r=R_),separators=(',',':')).encode();h+=b' '*((4-len(h)%4)%4)
open(F_,'wb').write(b'AKH1'+struct.pack('<I',len(h))+h+b''.join(np.concatenate(vb[k]).tobytes() for k in(0,1))+np.concatenate(ib).tobytes()+b''.join(np.concatenate(vb[k]).tobytes() for k in(2,3,4)));print('\n',F_,b,io//3,os.path.getsize(F_)//1024,'KB')
