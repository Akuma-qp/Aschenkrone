# Frisuren und Bärte in drei Längen: python3 haare.py m|f ZIEL.bin [stil …]. Anime-Frisuren: haare_anime.py
# KOERPER = Ordner mit mensch/frau .blend und .pkl (siehe grafik/koerper). Texturen: haartextur.py. Gelesen von haare3d.js.
# Bärte liegen in eigenen Dateien und wachsen auf dem neuen Gesicht: GESICHT=modelle/mensch.bin python3 haare.py m modelle/bart_m.bin (f: frau.bin, bart_f.bin)
# Jede Strähne ist ein Gitter aus Reihen und Spalten, gewachsen in voller Länge. Kürzere Längen schneiden sie am selben Verlauf ab (Tabelle K).
import sys,os,json,struct,pickle,zlib,numpy as np,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates,median_filter,gaussian_filter
SEX,OUT_=sys.argv[1],sys.argv[2];NUR=sys.argv[3:];FR=SEX=='f';KP=os.environ.get('KOERPER','/mnt/project-files/grafik/koerper')+'/'+('frau' if FR else 'mensch')
D=pickle.load(open(KP+'.pkl','rb'));bpy.ops.wm.open_mainfile(filepath=KP+'.blend');BN=list(D['BN']);WB=D['WB'];B=D['B'];rng=np.random.default_rng(11)
U=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
SS=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
vs=lambda o:(np.array([v.co[:] for v in o.data.vertices]),np.array([v.normal[:] for v in o.data.vertices]))
hd=bpy.data.objects['head'];co,nm=vs(hd);tc,tn=vs(bpy.data.objects['tunika']);C=np.array([0,-.045,.80])
q=(co[:,2]<.735)&(co[:,2]>.5);SP=np.r_[co[q],tc];SN=np.r_[nm[q],tn];bt=cKDTree(SP);wt=cKDTree(B)
me=hd.data;me.calc_loop_triangles();TR=np.array([x.vertices[:] for x in me.loop_triangles])
GES=os.environ.get('GESICHT')
if GES:   # Kopf aus der fertigen Spieldatei (gesicht2.py), Nahtpunkte zusammengelegt
    b_=open(GES,'rb').read();k_=struct.unpack_from('<I',b_,4)[0];h_=json.loads(b_[8:8+k_]);a_=np.frombuffer(b_,np.dtype([('p','<i2',3),('r','<i2'),('n','i1',4),('x','u1',16)]),h_['v'],8+k_);I_=np.frombuffer(b_,'<u2',h_['i'],8+k_+28*h_['v']).astype(int);r_=h_['r']['head'];I_=I_[r_[0]:r_[0]+r_[1]];ids_,inv_=np.unique(a_['p'][I_],axis=0,return_inverse=True);inv_=inv_.ravel();zb=lambda v:np.stack([v[:,0],-v[:,2],v[:,1]],-1).astype(float)
    nm=np.zeros((len(ids_),3));np.add.at(nm,inv_,a_['n'][I_][:,:3]);nm=zb(nm);nm=nm/(np.linalg.norm(nm,axis=1,keepdims=True)+1e-9);co=zb(ids_)*h_['s']/32767;TR=inv_.reshape(-1,3);TR=TR[(TR[:,0]!=TR[:,1])&(TR[:,1]!=TR[:,2])&(TR[:,0]!=TR[:,2])]
bvh=BVHTree.FromPolygons(co.tolist(),TR.tolist())
# Schädel als Höhenkarte über Richtung (Azimut 0 = Gesicht, Höhe): einmal mit Ohren, einmal ohne
NA,NE=180,90;AZ=np.linspace(-180,180,NA+1);EL=np.linspace(-90,90,NE+1)
def dirs(a,e):a,e=np.radians(a),np.radians(e);return np.stack([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)],-1)
RE=np.zeros((NA+1,NE+1))
for i,a in enumerate(AZ):
    for j,e in enumerate(EL):
        d=dirs(a,e);h=bvh.ray_cast(Vector(C+d*.4),Vector(-d),.4)[0];RE[i,j]=np.linalg.norm(np.array(h)-C) if h else .05
RO=median_filter(RE,(15,5),mode='wrap');RO=np.minimum(RE,RO);RG=np.maximum(gaussian_filter(RE,(2,1),mode=('wrap','nearest')),RE*.985)
def ang(p):d=p-C;return np.degrees(np.arctan2(d[...,0],-d[...,1])),np.degrees(np.arctan2(d[...,2],np.hypot(d[...,0],d[...,1])))
def rad(p,T=None):a,e=ang(p);return map_coordinates(RG if T is None else T,[(a+180)/360*NA,(e+90)/180*NE],order=1,mode='nearest')
HL=[45,44,36,22,14,17,10,-20,-36,-39] if FR else [50,48,38,24,17,19,12,-18,-34,-37]
hairline=lambda az:np.interp(np.abs(az),[0,25,45,62,80,95,110,125,150,180],HL)
def on(c):a,e=ang(c);return e>hairline(a)
TC=co[TR].mean(1);ON=on(TC)&(TC[:,2]>.715);AR=np.linalg.norm(np.cross(co[TR[:,1]]-co[TR[:,0]],co[TR[:,2]]-co[TR[:,0]]),axis=1)
def streu(p,n,r):
    """Auswahl von n Punkten mit möglichst gleichem Abstand"""
    tr=cKDTree(p)
    while True:
        frei=np.ones(len(p),bool);l=[]
        for i in range(len(p)):
            if frei[i]:
                l.append(i)
                if len(l)==n:return l
                frei[tr.query_ball_point(p[i],r)]=False
        r*=.92
def samp(m,n):
    """n gleichmäßig verteilte Ansätze auf der Kopfhaut"""
    t=np.where(m)[0];k=rng.choice(t,n*7,p=AR[t]/AR[t].sum());u=rng.random((n*7,2));s=u.sum(1)>1;u[s]=1-u[s];w=np.c_[1-u.sum(1),u];p=(co[TR[k]]*w[...,None]).sum(1)
    return p[streu(p,n,np.sqrt(AR[t].sum()/n)*.92)]
def rand_(n,a0=0,a1=180,h=2.5):
    """Ansätze genau am Haaransatz"""
    a=np.linspace(a0,a1,n)*np.where(rng.random(n)<.5,-1,1)+rng.normal(0,.7,n);e=hairline(a)+rng.random(n)*h;d=dirs(a,e);return C+d*rad(C+d,RO)[:,None]
# ---- Gitter sammeln
OUTP={};cur=None;NAME=''
cur_name=lambda:NAME
def start(n):
    global cur,NAME;NAME=n;cur=OUTP[n]=dict(G=[],P=[],N=[],U=[],A=[],F=[])
def gitter(P,N,UV,A=1.,F=0.,k=(1.,1.,1.)):
    r,c=P.shape[:2];cur['G'].append((r,c)+tuple(k))
    for a,v in(('P',P),('N',N),('U',UV)):cur[a].append(v.reshape(r*c,-1))
    for a,v in(('A',A),('F',F)):cur[a].append(np.broadcast_to(np.asarray(v,float),(r,c)).reshape(-1))
def karten(Q,wd,lay=None,k=None,sp=(0,1,2,3),taper=.62,tilt=.22,ao=(.42,1.),nach=None,rund=.42,enge=1.,ans=.5,ton=0.):
    """Strähnen-Karten entlang der Linien Q (n,reihen,3)"""
    n,s=Q.shape[:2];lay=np.ones(n)*.7 if lay is None else lay;tg=U(np.gradient(Q,axis=1));o=U(Q-(C if nach is None else nach));z=Q[...,2]
    u=SS(.74,.66,z)[...,None];oh=U((Q-np.array([0,-.02,0]))*[1,1,0]);o=U(o*(1-u)+oh*u);o=U(o-tg*(o*tg).sum(-1,keepdims=True));sd=np.cross(tg,o)
    w=np.asarray(wd)*np.ones(n)*(.85+.3*rng.random(n));tl=rng.normal(0,tilt,n);t=np.linspace(0,1,s)**enge;W=((1-t)**.8*(1-taper)+taper)*(ans+(1-ans)*SS(0,.14,t))
    for i in range(n):
        d=sd[i]*np.cos(tl[i])+o[i]*np.sin(tl[i]);h=(W*w[i]/2)[:,None];m=np.cross(d,tg[i]);col=sp[rng.integers(len(sp))];f=rng.random()<.5
        P=np.stack([Q[i]-d*h-m*h*.16,Q[i]+d*h-m*h*.16],1);N=np.stack([U(o[i]-d*rund),U(o[i]+d*rund)],1);e=(.03,.97) if f else (.97,.03)
        UV=np.stack([np.stack([np.full(s,(min(col,7)+x)/8),t if col<8 else .268+.218*t],-1) for x in e],1);a=(ao[0]+(ao[1]-ao[0])*lay[i])*(.62+.38*SS(0,.22,t))*(1-ton*rng.random() if ton else 1);gitter(P,N,UV,a[:,None],0,(1,1,1) if k is None else k[i])
def rohr(c,r,seiten=5,wdh=1.,flach=1.,k=(1,1,1),ao=1.,o=None):
    """Rohr mit gedrehter Haartextur (Zopf, Rasta, Knoten)"""
    c=np.asarray(c);n=len(c);tg=U(np.gradient(c,axis=0));up=np.array([.13,.97,.2]);s=U(np.cross(tg,up));q=np.cross(s,tg);r=np.broadcast_to(r,n);a=np.linspace(0,2*np.pi,seiten+1)
    v=s[:,None]*np.cos(a)[None,:,None]+q[:,None]*np.sin(a)[None,:,None]*flach;t=np.linspace(0,1,n)*wdh;y=.52+.46*np.abs((t%1)*2-1)
    uv=np.stack([np.broadcast_to((7.04+.92*np.abs(np.linspace(0,2,seiten+1)-1))/8,(n,seiten+1)),np.broadcast_to(y[:,None],(n,seiten+1))],-1);gitter(c[:,None]+v*r[:,None,None],U(v),uv,np.asarray(ao)*np.ones((n,seiten+1)),0,k)
# ---- Kopfhaut mit Haaransatz und Übergang. dichte(az,el) 0..1
def kappe(dichte=None,off=.0036,unter=4.6,weich=3.2,na=44,ne=14,glanz=.97,ansatz=None):
    a=np.linspace(-180,180,na+1);hl=(ansatz or hairline)(a)-unter;t=np.linspace(0,1,ne+1)**1.25;E=hl[None]+(89.-hl[None])*t[:,None];Az=np.broadcast_to(a,E.shape);d=dirs(Az,E);P=C+d*(rad(C+d,RO)+off)[...,None]
    N=U(d);w=np.clip((E-hl)/weich,0,1);f=w if dichte is None else np.minimum(w,dichte(np.abs(Az),E));u=(7+np.where(np.arange(na+1)%2,.90,.10))/8;v=np.where(np.arange(ne+1)%2,.22,.03)
    gitter(P,N,np.stack([np.broadcast_to(u,E.shape),np.broadcast_to(v[:,None],E.shape)],-1),glanz,1-f)
# ---- Strähnen wachsen lassen
def wachse(P,L,flow,lay,vol=.012,lift=.15,steif=.55,grav=.3,steps=22,seg=7,body=.010,eng=.25,gesicht=True,frei=False,luft=None,teil=False):
    """Alle Strähnen gleichzeitig: Richtung = Kämmfeld + Schwerkraft, auf Schädel und Schultern aufgelegt"""
    n=len(P);L=np.broadcast_to(np.asarray(L,float),n);q=P.copy();az0=np.abs(ang(P)[0]);vh=np.where(az0<62,-1.,1.);nr=U(P-C);s0=np.where(P[:,0]>=0,1.,-1.);d=U(flow(q,P)*(1-lift)+nr*lift);Q=[q.copy()];h=(L/steps)[:,None]
    for i in range(steps):
        t=(i+1)/steps;f=flow(q,P);u=SS(.735,.69,q[:,2])if not teil else SS(.80,.70,q[:,2])*.62;d=U(d*steif+f*(1-steif)+np.array([0,0,-1.])*grav*(.15+.85*t)+np.stack([-q[:,0]*5.*np.maximum(0,np.abs(q[:,0])/.09-.55),vh*.55*(q[:,2]>.56),-.5*np.ones(n)],-1)*u[:,None]);q=q+d*h
        v=q-C;r=np.linalg.norm(v,axis=1);dr=v/r[:,None];rk=rad(q);kopf=SS(.70,.745,q[:,2]);s=min(1,i/3.5)
        mn=rk+.0042+lay*vol*(.25+.75*s);nah=(r<mn)&(q[:,2]>.715);q=np.where(nah[:,None],C+dr*mn[:,None],q)
        if not frei:
            mx=mn+.004+vol*eng;fern=(r>mx)&(q[:,2]>.79);q=np.where(fern[:,None],C+dr*(mx+(r-mx)*.45)[:,None],q)
        if gesicht:   # Gesicht und Kehle bleiben frei, außer beim Pony
            hb=np.interp(q[:,2],[.60,.70,.73,.78,.84,.88],[.050,.052,.064,.074,.070,.050])+lay*.006;vorn=(q[:,1]<-.075)&(q[:,2]<.872)&(np.abs(q[:,0])<hb);sg=np.where(np.abs(q[:,0])>.012,np.sign(q[:,0]),s0);q[:,0]=np.where(vorn,sg*(np.abs(q[:,0])*.45+hb*.55),q[:,0])
        if body:
            for _ in range(2):
                dd,ix=bt.query(q,k=4);nb=U(SN[ix].mean(1));hh=((q-SP[ix].mean(1))*nb).sum(1);nd=body*(.5+1.1*lay);k=(hh<nd)&(q[:,2]<.735);q=q+nb*(np.clip(nd-hh,0,.03)*k)[:,None]
        d=U((q-Q[-1])*.65/h+d*.35);Q.append(q.copy())
    Q=np.stack(Q,1);Q[:,1:-1]=Q[:,1:-1]*.5+(Q[:,:-2]+Q[:,2:])*.25
    return Q
# Strähnen, die quer über die Schulter knicken, fallen weg
def ruhig(Q):return ~((np.abs(Q[...,0])>.116)&(Q[...,2]<.705)&(Q[...,2]>.52)).any(1)
def laenge(Q):s=np.linalg.norm(np.diff(Q,axis=1),axis=2);return np.c_[np.zeros(len(Q)),s.cumsum(1)]
def schnitt(Q,cut,P,jit=.03,zj=.0022):
    """cut = je Länge (z-Höhe oder Funktion(azimut am Ort) oder None, größte Länge oder Funktion(Ansatz) oder None) -> Anteil je Strähne"""
    S=laenge(Q);T=S[:,-1];out=[];zv=np.abs(rng.normal(0,zj,len(Q)))*np.where(rng.random(len(Q))<.25,2.2,1.)-zj*.3
    for z,l in cut:
        e=T.copy()
        if l is not None:e=np.minimum(e,(l(P) if callable(l) else np.full(len(P),l))*(1+rng.normal(0,jit,len(P))))
        if z is not None:
            a,_=ang(Q);zz=(z(np.abs(a)) if callable(z) else np.full(Q.shape[:2],z))+(zv if zj>.004 else rng.normal(0,zj,len(Q)))[:,None];u=(Q[...,2]<zz)&(np.arange(Q.shape[1])>0);i=np.argmax(u,1);w=u.any(1);r=np.arange(len(Q));j=np.maximum(i-1,0);z0,z1=Q[r,j,2]-zz[r,j],Q[r,i,2]-zz[r,i];t=np.where(z0>0,z0/np.maximum(z0-z1,1e-6),0).clip(0,1);e=np.where(w,np.minimum(e,S[r,j]+(S[r,i]-S[r,j])*t),e)
        out.append(e)
    return np.stack(out,1)
def kuerze(Q,l,seg,enge=1.):
    """auf Länge l (n) schneiden und in seg Stücke teilen, enge > 1: am Ansatz dichter, damit die Rundung am Kopf nicht eckig wird"""
    S=laenge(Q);n=len(Q);R=np.zeros((n,seg+1,3));t=np.linspace(0,1,seg+1)**enge
    for i in range(n):
        for j in range(3):R[i,:,j]=np.interp(t*l[i],S[i],Q[i,:,j])
    return R
def schwung(R,m,aus,ab,innen=.25,hoch=.55,quer=.0):
    """Spitzen nach außen (Anteil innen: nach innen) schwingen lassen, ab = Anteil der Länge, ab dem es losgeht"""
    n=len(R);b=np.arctan2(R[:,-1,0],-R[:,-1,1]);bu=.5+.5*np.sin(b*13+R[:,-1,2]*40);t=np.linspace(0,1,R.shape[1])[None,:];a=np.clip((t-ab)/(1-ab),0,1)**1.7;e=R[:,-1]-np.array([0,-.02,0]);o=U(e*[1,1,0]);v=np.where(rng.random(n)<innen,-.55,1.)*(.45+.75*bu)*rng.uniform(.85,1.15,n)*aus*np.minimum(1,m/.09)
    sd=np.stack([-o[:,1],o[:,0],np.zeros(n)],-1)*(.45*np.cos(b*13)+rng.normal(0,.10,n))[:,None]+np.array([0,-1.,0])*quer
    return R+((o+sd)*v[:,None])[:,None]*a[...,None]+(np.array([0,0,1.])*np.abs(v)[:,None]*hoch)[:,None]*(a**2)[...,None]
def buendeln(R,wieviele,stark=.6,ab=.25):
    """Spitzen benachbarter Strähnen laufen zu Locken zusammen, damit die Enden nicht wie ausgefranst aussehen"""
    n=len(R);m=max(2,min(n,int(wieviele)));z=np.zeros(n,int);ende=R[:,-1]*[1,1,.6];c=streu(ende,m,.03);_,z=cKDTree(ende[c]).query(ende);t=np.clip((np.linspace(0,1,R.shape[1])-ab)/(1-ab),0,1)**1.4
    return R+(R[np.array(c)[z]]-R)*(t[None,:]*stark*rng.uniform(.65,1.15,n)[:,None]).clip(0,.92)[...,None]
def biegen(R,P,ab,grad,ziel,streuung=.25,nd=.006):
    """Enden im Bogen zur Richtung ziel(P,Spitze) drehen, die Länge der Strähne bleibt. grad = Winkel an der Spitze"""
    n,k=R.shape[:2];g=U(ziel(P,R[:,-1]));t=np.clip((np.linspace(0,1,k)[1:]-ab)/(1-ab),0,1)**1.25;w=np.radians(np.broadcast_to(grad,n)*(1+rng.normal(0,streuung,n)))[:,None]*t[None]
    d=np.diff(R,axis=1);l=np.linalg.norm(d,axis=-1,keepdims=True);u=U(d);q=U(g[:,None]-u*(u*g[:,None]).sum(-1,keepdims=True));d=l*(u*np.cos(w)[...,None]+q*np.sin(w)[...,None]);X=np.concatenate([R[:,:1],R[:,:1]+np.cumsum(d,1)],1)
    # nicht in Hals, Schulter und Brust stechen
    for _ in range(3):
        f=X.reshape(-1,3);_,ix=bt.query(f,k=4);nb=U(SN[ix].mean(1));h=((f-SP[ix].mean(1))*nb).sum(1);f+=nb*(np.clip(nd-h,0,.03)*(f[:,2]<.735))[:,None]
    v=X-C;r=np.linalg.norm(v,axis=-1);mn=rad(X.reshape(-1,3)).reshape(n,k)+.0035;m=(r<mn)&(X[...,2]>.735)&(np.arange(k)>0)[None];X=np.where(m[...,None],C+v/r[...,None]*mn[...,None],X)
    for _ in range(3):X[:,1:-1]=X[:,1:-1]*.5+(X[:,:-2]+X[:,2:])*.25
    return X
sx=lambda P:np.where(P[:,0]>=0,1.,-1.)
RAUS=lambda P,E:U((E-[0,-.02,0])*[1,1,0])+np.array([0,0,.10])
MITTE=lambda P,E:np.stack([-sx(P),-.25+.0*E[:,1],.05*np.ones(len(P))],-1)
NACKEN=lambda P,E:-U((E-[0,-.02,0])*[1,1,0])+np.stack([-.5*sx(P),np.zeros(len(P)),np.zeros(len(P))],-1)
def haar(P,L,flow,cut,wd,seg=7,layr=(0,1),mn=.012,welle=0,wl=.06,karte={},seitlich=False,weg=0,spitze=None,zj=.0022,enge=None,buend=None,faecher=None,bogen=None,**kw):
    """cut: (kurz, mittel, lang)"""
    lay=np.linspace(*layr,len(P))[rng.permutation(len(P))];Q=wachse(P,L,flow,lay,**kw);g=ruhig(Q);P,lay,Q=P[g],lay[g],Q[g];l=np.maximum(schnitt(Q,cut,P,zj=zj),mn);l=np.where(l<weg,0,l);g=l.max(1)>0;P,lay,Q,l=P[g],lay[g],Q[g],l[g];m=l.max(1);enge=enge or (1.05 if welle>.005 else 1.3);R=kuerze(Q,m,seg,enge)
    if welle:
        tg=U(np.gradient(R,axis=1));o=U(R-C);sd=U(np.cross(tg,o));s=np.linspace(0,1,seg+1)[None]**enge*m[:,None];ph=np.round(np.arctan2(P[:,0],-P[:,1])*2.2)*1.7+rng.normal(0,.5,len(P));k=np.minimum(1,s/.05)[...,None]*welle
        R=R+sd*k*np.sin(s/wl*6.283+ph[:,None])[...,None]+o*k*.55*(1+np.cos(s/wl*6.283+ph[:,None]))[...,None]
    if buend:R=buendeln(R,*buend)
    if faecher:   # vorn über den Schlüsselbeinen auffächern: erst nach außen, die Enden wieder nach innen
        t=np.linspace(0,1,seg+1);R[...,0]+=np.sign(P[:,0])[:,None]*rng.uniform(*faecher,len(R))[:,None]*SS(.45,.80,t)*(1-.45*SS(.80,1.,t))
    if spitze:R=schwung(R,m,**spitze)
    if bogen:R=biegen(R,P,*bogen)
    if seitlich:karte=dict(karte,nach=R-(np.where(P[:,0]>=0,1.,-1.)[:,None]*[1.,0,0]+U(P-C)*.25)[:,None]*.05)
    karten(R,wd,lay,(l/m[:,None])**(1/enge),enge=enge,**karte)
# ---- Kämmfelder
def tang(d,q):n=U(q-C);return U(d-n*(d*n).sum(-1,keepdims=True)*SS(.70,.76,q[...,2])[...,None])
def scheitel(px=0.,vor=.0,hint=.55,z0=.0):
    def f(q,P):
        s=np.where(P[:,0]>px,1.,-1.);k=SS(0,.075,np.abs(q[:,0]-px));h=SS(.02,-.07,P[:,1]);y=hint*(1-.75*k)*(1-h*.55)-vor*h*(1-k)
        # hinter dem Oberkopf fällt das Haar strahlenförmig vom Wirbel, damit der Hinterkopf geschlossen ist
        w=q-np.array([px,-.012,.93]);w[:,0]*=1.15*SS(.72,.82,q[:,2]);w=U(w*[1,1,.5])+np.array([0,0,-.5]);b=SS(-.035,.012,P[:,1])[:,None]
        return tang(np.stack([s*(1.-.93*k),y+.12*SS(.80,.72,q[:,2]),-.12-1.5*k],-1)*(1-b)+w*b,q)
    return f
def zurueck(seit=.35):
    def f(q,P):k=SS(-.03,.05,q[:,1]);return tang(np.stack([q[:,0]*seit/.07*(1-k),1.05-.75*k,.10-1.3*k-.5*SS(.05,.085,np.abs(q[:,0]))],-1),q)
    return f
def wirbel(c=(.012,.012,.925),seit=0.,vor=0.):
    c=np.array(c)
    def f(q,P):d=U(q-c+np.array([0,-.010,0]))+np.array([0,-vor,0])+np.array([1.,0,0])*(seit*SS(.0,-.09,q[:,1]))[:,None];return tang(d+np.array([0,0,-.25]),q)
    return f
def rad_(noise=0):return lambda q,P:U(q-C)
azv=lambda x,y:(lambda a:np.interp(a,x,y))
S={}
def st(*n):
    def g(f):
        for k in n:S[k]=f
        return f
    return g
LIN=lambda *a:[(None,x) for x in a]
RT=lambda n,m=None:samp(ON if m is None else ON&m,n)
OBEN=TC[:,2]>.872
kurzfeld=lambda f:(lambda P:np.interp(P[:,2],[.74,.80,.86,.92],np.array([.016,.026,.046,.056])*f))
# Offenes Haar
def krone(c,L,f,cut,wd,n=34,r=.026,seg=4,**kw):
    """Ansätze dicht am Wirbel, damit dort keine kahle Stelle bleibt"""
    a=rng.random(n)*6.283;q=np.sqrt(rng.random(n))*r;p=np.array(c)+np.stack([np.cos(a)*q,np.sin(a)*q,np.zeros(n)],-1);d=U(p-C);haar(C+d*rad(C+d)[:,None],L,f,cut,wd,seg,(.55,1.),**kw)
def flaum(f,n=70,l=.024,a1=100,wd=.017,lift=.12):
    """feine, lichte Härchen am Haaransatz, damit die Kante weich ausläuft"""
    haar(rand_(n,0,a1,2.6),l*1.5,f,[(None,lambda P:l*rng.uniform(.6,1.3,len(P)))]*3,wd,3,(0,.35),vol=.004,lift=lift,body=0,grav=.1,karte=dict(sp=(8,),taper=.9,tilt=.10,ans=1.))
def linie(px,L,f,cut,wd,seg,n=64,**kw):
    y=np.linspace(-.168,.0,n);x=px+np.where(np.arange(n)%2,1,-1)*.0022;d=U(np.stack([x,y+.045,np.full(n,.12)],-1));d=d[ang(C+d)[1]>hairline(0)+.6];haar(C+d*rad(C+d)[:,None],L,f,cut,wd,seg,(.35,.9),**dict(kw,lift=.06))
def offen(cuts,px=.012,n=430,wd=.024,seg=9,vol=.027,pony=None,welle=.0032,wl=.16,hint=.55,karte={},L=None,body=.013,ansatz=80,lift=.30,eng=.6,zj=.016,spitze=dict(aus=.011,ab=.72,innen=.45),vorn=70,teil=True,**kw):
    kappe();P=RT(n);zmin=min(c for c in cuts if not callable(c)) if not callable(cuts[0]) else .6;Lm=L or (.98-zmin)*1.25
    f=scheitel(px,hint=hint);c=[(z,None) for z in cuts];K=dict(dict(taper=.42,tilt=.26),**karte);g=dict(vol=vol,welle=welle,wl=wl,karte=K,body=body,weg=.034,teil=teil,lift=lift,eng=eng,zj=zj,spitze=spitze,enge=1.05 if welle>.005 else 1.65,**kw);haar(P,Lm,f,c,wd,seg,**g)
    haar(rand_(ansatz,0,150),Lm,f,c,wd*.72,seg,(.35,1),**g)
    # vordere Partie: fällt vor die Schultern und macht das Gesicht weich
    if vorn:haar(samp(ON&(np.abs(ang(TC)[0])>18)&(np.abs(ang(TC)[0])<66)&(TC[:,2]>.80),vorn),Lm,scheitel(px,vor=.35,hint=.05),c,wd*.85,seg,(.45,1),**g)
    # Scheitel: schmale Strähnen genau an der Linie
    linie(px,Lm,f,c,wd*.7,seg,**g)
    krone((px,.012,.925),Lm,f,c,wd*.7,34,.030,seg,**g);flaum(f)
def pony(cut,n=90,L=.13,wd=.020,vol=.012,breit=.058,**kw):
    P=samp(ON&(np.abs(TC[:,0])<breit)&(TC[:,1]<-.055)&(TC[:,2]>.865),n);haar(P,L,lambda q,P:tang(np.stack([(q[:,0])*3.,np.full(len(q),-1.),np.full(len(q),-.35)],-1),q),cut,wd,6,(.3,1),vol=vol,gesicht=False,grav=.5,**kw)
@st('long')
def _():offen([.655,.52 if FR else .57,.36],seg=10)
@st('shoulder')
def _():offen([.695,.645,.59],teil=False)
@st('bob')
def _():offen([.765,.722,.685],px=.03,vol=.028,n=400,seg=8,hint=.40,zj=.007,teil=False,spitze=dict(aus=.010,ab=.6,innen=.9),vorn=40)
@st('wavy')
def _():offen([.665,.55,.40],seg=12,welle=.0085,wl=.17,vol=.032,n=370,wd=.036,karte=dict(sp=(5,6,5,6,3),taper=.85,tilt=.34,rund=.6))
# Zusammengenommenes Haar
def schaedel(d,off=.006):d=U(np.array(d,float));p=C+d;return C+d*(rad(p[None],RO)[0]+off)
def straff(P,G,wd=.024,seg=6,off=.0045,quer=1.):
    """glatt über den Schädel zum Sammelpunkt"""
    g=U(np.array(G)-C);R=np.linalg.norm(np.array(G)-C);n=len(P);lay=rng.random(n);a=U(P-C);w=np.arccos(np.clip(a@g,-1,1));t=np.linspace(0,1,seg+1)
    d=U((np.sin((1-t)[None]*w[:,None])[...,None]*a[:,None]+np.sin(t[None]*w[:,None])[...,None]*g)/np.maximum(np.sin(w),1e-3)[:,None,None]);r=rad(C+d)+(.0044+off*lay)[:,None]*np.minimum(1,t*6+.55)
    r=r*(1-t**6)+np.maximum(r,R)*t**6;Q=C+d*r[...,None];az,el=ang(Q[:,1:]);gut=~((np.abs(az)<70)&(el<hairline(az)-3)).any(1)&~(el[:,:-1]<hairline(az)[:,:-1]-9).any(1);karten(Q[gut],wd,lay[gut],taper=.55,tilt=.10)
def zu(G,n=230,m=None,wd=.024,kap=True):
    if kap:kappe()
    P=RT(n,m);straff(P,G,wd);R=np.r_[rand_(84),rand_(60,0,62)];R=R if m is None else R[(R[:,0]*np.sign(np.array(G)[0])>-.002)];straff(R,G,wd*.72)
    if kap:flaum(zurueck(.3),110,.020,130)
def pfad(p,n):
    from scipy.interpolate import CubicSpline
    p=np.array(p,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];return CubicSpline(t,p)(np.linspace(0,t[-1],n)),t[-1]
def auflegen(c,d):
    c=c.copy()
    for _ in range(4):
        _,i=bt.query(c,k=6);nb=U(SN[i].mean(1));h=((c-SP[i].mean(1))*nb).sum(1);c+=nb*(np.clip(d-h,0,.04)*(c[:,2]<.72))[:,None];c[1:-1]=c[1:-1]*.5+(c[:-2]+c[2:])*.25;c[-1]=2*c[-2]-c[-3]
    return c
def schweif(pts,n=44,wd=.024,dicke=.020,seg=9,welle=0,wl=.08,spitz=.55,k=(1,1,1),karte={}):
    c,l=pfad(pts,seg+1);c=auflegen(c,dicke*.9);tg=U(np.gradient(c,axis=0));e1=U(np.cross(tg,[.05,1,.1]));e2=np.cross(tg,e1);t=np.linspace(0,1,seg+1);prof=np.interp(t,[0,.12,.4,1],[.45,.9,1,spitz])*dicke
    a=rng.random(n)*6.283;r=np.sqrt(rng.random(n));Q=c[None]+(e1[None]*np.cos(a)[:,None,None]+e2[None]*np.sin(a)[:,None,None])*(r[:,None]*prof[None])[...,None]
    if welle:s=np.sin(t*l/wl*6.283+(a*.5)[:,None])*np.minimum(1,t*5);Q=Q+e1[None]*(s*welle)[...,None]+e2[None]*(np.roll(s,1,1)*welle*.6)[...,None]
    ka=np.array([[x*(1+rng.normal(0,.03)) for x in k] for _ in range(n)]).clip(.05,1);ka[:,2]=1
    for i in range(n):karten(Q[i:i+1],wd,np.array([.25+.75*r[i]]),ka[i:i+1],nach=Q[i:i+1]-(e1*np.cos(a[i])+e2*np.sin(a[i]))[None]*.02,tilt=.3,taper=.7,**karte)
def zopf(pts,r=.013,ende=.05,r1=.62,anl=True,seiten=5,n=None):
    l=pfad(pts,8)[1];n=n or int(l/.0095);c,_=pfad(pts,n)
    if anl:c=auflegen(c,r*1.25)
    tg=U(np.gradient(c,axis=0));o=U(c-np.array([0,0,1])*c[:,2:]-[0,-.02,0]);o=U(o-tg*(o*tg).sum(1)[:,None]);s=np.cross(tg,o);t=np.linspace(0,l,n);k=np.linspace(1,r1,n)
    for j in range(3):f=t/(r*5.2)*2*np.pi+j*2.094;rohr(c+s*(np.sin(f)*r*.85*k)[:,None]+o*(np.sin(2*f)*r*.42*k)[:,None],r*.74*k,seiten,l/.05,ao=(.55+.45*(np.sin(2*f)*.5+.5))[:,None])
    e,d=c[-1],U(c[-1]-c[-4]);
    if ende>.012:rohr(np.array([e-d*.005,e+d*.004]),r*.80*r1,7,.1,ao=.35);Q=np.array([[e+U(d+v)*x for x in np.linspace(0,ende,4)] for v in rng.normal(0,.15,(12,3))]);karten(Q,.016,rng.random(12),nach=e-o[-1]*.03,taper=.8)
def dutt(c,ax,R,wind=2.6,r=.0125):
    c=np.array(c,float);ax=U(np.array(ax,float));a=U(np.cross(ax,[.3,.2,1]));b=np.cross(ax,a);n=int(wind*18);t=np.linspace(0,1,n);w=t*wind*2*np.pi;rr=(R-r)*(1-t**1.4*.85);z=np.sqrt(np.maximum(0,1-(rr/R)**2))*R*.62
    rohr(c+ax*z[:,None]+a*(np.cos(w)*rr)[:,None]+b*(np.sin(w)*rr)[:,None],r*(1-.2*t),6,wind*2.4,ao=(.6+.4*t)[:,None])
    f=rng.random(22)*6.283;t=np.linspace(0,1.5,6);p=c+ax*(R*(.1+.45*rng.random(22)))[:,None];Q=p[:,None]+(a*np.cos(t[None]+f[:,None])[...,None]+b*np.sin(t[None]+f[:,None])[...,None])*(R*1.02);karten(Q,.013,rng.random(22),nach=c,taper=.8)
KM=('k','m','l')
def je(n,f,*v):
    """je Länge ein eigener Teil"""
    for k,x in zip(KM,v):start(n+'.'+k);f(x)
NACK=schaedel([0,1,-.28]);HOCH=schaedel([0,.80,.60])
@st('tail')
def _():
    zu(NACK);rohr([NACK-[0,.006,0],NACK+[0,.012,-.004]],[.017,.016],8,ao=.4);z=.40;Z=[.62,.52 if FR else .56,z];p=[NACK,NACK+[0,.030,-.02],NACK+[0,.030,-.08],[0,.105,.58],[0,.115,z]]
    l=pfad(p,8)[1];schweif(p,k=[(l-(x-z))/l for x in Z])
@st('highpony')
def _():
    g=HOCH;zu(g);a=U(g-C);rohr([g-a*.006,g+a*.016],[.018,.017],8,ao=.4);p=[g,g+[0,.045,.026],g+[0,.080,-.05],g+[0,.07,-.18],[0,.14,.56],[0,.14,.42]];schweif(p,48,.026,.024,k=[.42,.72,1])
@st('braid')
def _():
    zu(NACK);je('braid',lambda z:zopf([NACK,NACK+[0,.022,-.02],NACK+[0,.022,-.08]]+([[0,.092,.57],[0,.084,z]] if z<.6 else []),.0148),.62,.50 if FR else .55,.36)
@st('sidebraid')
def _():
    g=schaedel([-.80,.45,-.52]);zu(g);p=[g,g+[-.010,-.005,-.03],[-.088,-.03,.655],[-.085,-.14,.56],[-.075,-.16,.46],[-.072,-.155,.34]];je('sidebraid',lambda n:zopf(p[:n],.0155),4,5,6)
@st('twin')
def _():
    kappe();gs=[]
    for s in(-1,1):g=schaedel([s*.75,.62,-.30]);gs.append(g);zu(g,125,TC[:,0]*s>-.003,kap=False)
    def f(n):
        for s,g in zip((-1,1),gs):zopf([g,g+[s*.012,.0,-.03],[s*.085,-.01,.66],[s*.088,-.135,.56],[s*.085,-.15,.47],[s*.082,-.15,.35]][:n],.0125)
    je('twin',f,4,5,6)
@st('bun')
def _():
    g=schaedel([0,1,.10] if FR else [0,.92,.42]);zu(g);je('bun',lambda R:dutt(g-[0,.004,0],g-C,R),.025,.034 if FR else .030,.043)
@st('spacebuns')
def _():
    kappe();gs=[]
    for s in(-1,1):g=schaedel([s*.70,.10,.86]);gs.append(g);zu(g,125,TC[:,0]*s>-.003,kap=False)
    je('spacebuns',lambda R:[dutt(g+U(g-C)*.010,g-C,R,2.4,.0115) for g in gs],.023,.030,.037)
@st('crown')
def _():
    zu(schaedel([0,1,-.05]))
    def f(r):a=np.linspace(0,2*np.pi,26);c=np.array([schaedel([np.sin(x),-np.cos(x),1.0-.50*(1-np.cos(x))/2],r*.55) for x in a]);zopf(c,r,.0,1,False,n=int(62*.0135/r))
    je('crown',f,.0105,.0135,.0165)
def seiten(d0,d1,oben=1.,z0=.80,z1=.872):
    """Übergang: Dichte an den Seiten von d0 (unten) nach d1 (oben), Deckhaar voll"""
    def f(a,e):p=C+dirs(a,e)*.105;return np.clip(d0+(d1-d0)*SS(z0,z1,p[...,2]),0,oben)
    return f
@st('topknot')
def _():
    kappe(seiten(.45,.80));g=schaedel([0,.45,1]);P=RT(170,TC[:,2]>.868);straff(P,g,.022);je('topknot',lambda R:dutt(g-[0,0,.004],g-C,R,2.2,.011),.020,.027,.034)
# Kurze und moderne Schnitte
@st('buzz')
def _():
    f=wirbel();kappe(lambda a,e:np.full(e.shape,.80),glanz=.95,off=.0046,unter=1.2,weich=13.)
    a,e=ang(TC);haar(RT(760,e>hairline(a)+6),.03,f,LIN(.0,.007,.015),.0135,2,(.3,.9),mn=.0,lift=.40,vol=.002,body=0,steps=6,karte=dict(sp=(8,),tilt=.2,taper=.9,ans=1.),grav=.1)
@st('short')
def _():
    kappe();f=wirbel(seit=.55);c=[(None,kurzfeld(x)) for x in(.62,1.,1.5)];KK=dict(taper=.34,tilt=.34);haar(RT(470),.12,f,c,.0175,4,vol=.021,lift=.32,eng=.7,body=0,grav=.16,karte=KK);krone((.012,.012,.925),.12,f,c,.015,40,vol=.018,lift=.30,body=0,grav=.16,karte=KK);flaum(f,60,.018,70);haar(rand_(80),.10,f,[(None,lambda P,x=x:kurzfeld(x)(P)*.8) for x in(.62,1.,1.5)],.014,3,(.2,.8),vol=.006,body=0,lift=.15)
@st('side')
def _():
    # Seitenscheitel: oben voll und zur Seite geworfen, Seiten kurz und anliegend
    kappe(seiten(.72,1.));px=.036;f=scheitel(px,vor=.10,hint=.95);K=dict(taper=.45,tilt=.32);w=lambda x:(lambda P:x*rng.uniform(.72,1.15,len(P)))
    haar(RT(300,TC[:,2]>.862),.17,f,LIN(w(.062),w(.092),w(.130)),.020,6,vol=.029,lift=.42,eng=.75,body=0,grav=.10,karte=K,spitze=dict(aus=.006,ab=.55,innen=.6))
    haar(rand_(46,0,48,2.),.17,lambda q,P:tang(np.stack([np.where(P[:,0]>px,.9,-.9),np.full(len(q),.62),np.full(len(q),.05)],-1),q),LIN(.060,.085,.115),.016,6,(.5,1),vol=.030,lift=.55,eng=.8,body=0,grav=.10,karte=K)
    haar(RT(230,TC[:,2]<=.872),.08,zurueck(.2),[(None,lambda P,x=x:np.interp(P[:,2],[.74,.86],[.015,.042])*x) for x in(.7,1,1.5)],.0155,3,vol=.010,lift=.2,body=0,karte=K);linie(px,.17,f,LIN(w(.062),w(.092),w(.130)),.014,6,56,vol=.028,eng=.7,body=0,grav=.1,karte=K);krone((px*.6,.014,.925),.1,f,LIN(.04,.055,.075),.015,34,vol=.024,lift=.3,body=0,grav=.1,karte=K);flaum(zurueck(.3),70,.018,100)
@st('pixie')
def _():
    kappe();f=wirbel((-.02,.015,.925),seit=.95);w=lambda x:(lambda P:np.interp(P[:,2],[.74,.80,.86,.92],[.026,.042,.068,.082])*x);KK=dict(taper=.45,tilt=.32);haar(RT(440),.15,f,[(.79,w(.7)),(.765,w(1)),(.745,w(1.45))],.0185,5,vol=.026,lift=.32,eng=.7,zj=.008,body=0,grav=.30,gesicht=False,karte=KK,spitze=dict(aus=.005,ab=.55,innen=.7));krone((-.02,.015,.925),.12,f,LIN(.045,.06,.08),.015,40,vol=.024,lift=.3,body=0,grav=.2,karte=KK)
    haar(rand_(90,20,170),.1,f,[(.79,.035),(.765,.05),(.745,.07)],.014,4,(.2,.8),vol=.008,body=0,grav=.6)
@st('messy')
def _():
    kappe();c0=wirbel(seit=.3);ph=rng.random((3,3))*6
    def f(q,P):x=P*46;return U(c0(q,P)+np.stack([np.sin(x[:,1]+ph[0,0]+x[:,2]*.6),np.sin(x[:,0]*1.1+ph[0,1]),.25*np.sin(x[:,0]+x[:,1])],-1)*.62)
    w=lambda x:(lambda P:np.interp(P[:,2],[.74,.80,.86,.92],[.022,.036,.062,.074])*x)
    haar(RT(400),.16,f,[(None,w(.65)),(None,w(1.)),(.74,w(1.7))],.020,5,vol=.024,lift=.42,body=0,grav=.12,eng=.9,karte=dict(sp=(3,3,1,4),tilt=.35,taper=.5));krone((.012,.012,.925),.13,f,LIN(.04,.06,.085),.016,40,vol=.026,lift=.45,eng=.9,body=0,grav=.1,karte=dict(taper=.5,tilt=.35));haar(rand_(80),.1,c0,[(None,.022),(None,.032),(.74,.055)],.014,3,(.2,.8),vol=.010,body=0,lift=.25)
LK=dict(sp=(5,6),tilt=.5,taper=.95,rund=.6)
@st('curly')
def _():
    kappe(glanz=.42);f=wirbel()
    if FR:
        g=scheitel(.012,hint=.45);haar(RT(300),.55,g,[(.76,None),(.665,None),(.55,None)],.040,11,vol=.034,lift=.32,welle=.007,wl=.055,karte=LK,eng=.9,body=.014,grav=.35);haar(RT(120,OBEN),.09,f,LIN(.05,.07,.08),.034,5,(.6,1),vol=.040,lift=.45,karte=LK,body=0,eng=1)
    else:haar(rand_(80,0,75),.15,f,LIN(.022,.034,.055),.024,5,(.2,.9),vol=.022,lift=.5,karte=LK,body=0,grav=.1,eng=1);haar(RT(400),.17,f,[(None,lambda P,x=x:np.interp(P[:,2],[.74,.80,.88],[.028,.044,.062])*x) for x in(.65,1,1.75)],.031,6,vol=.030,lift=.45,karte=LK,body=0,grav=.16,eng=1,welle=.004,wl=.03)
@st('undercut')
def _():
    kappe(seiten(.55,1.,z0=.78,z1=.875));m=(TC[:,2]>.872)&(np.abs(TC[:,0])<.066);f=scheitel(-.040,vor=.1,hint=.8);K=dict(taper=.5,tilt=.3);w=lambda x:(lambda P:x*rng.uniform(.70,1.12,len(P)));c=[(None,w(.065)),(None,w(.155 if FR else .100)),(None,w(.245 if FR else .160))];g=dict(vol=.032,lift=.42,eng=.75,body=0,grav=.14 if not FR else .3,karte=K,spitze=dict(aus=.007,ab=.6,innen=.6))
    haar(RT(300,m),.30 if FR else .2,f,c,.0205,7,**g);haar(rand_(40,0,40,2.),.30 if FR else .2,lambda q,P:tang(np.stack([np.where(P[:,0]>-.040,.9,-.9)*np.ones(len(q)),.75-.5*SS(.03,.07,np.abs(q[:,0])),-.9*SS(.03,.08,np.abs(q[:,0]))],-1),q),c,.016,7,(.5,1),**dict(g,lift=.6));linie(-.040,.30 if FR else .2,f,c,.015,7,56,**g);flaum(zurueck(.3),60,.016,80)
@st('mohawk')
def _():
    kappe(seiten(.35,.62),glanz=.95);m=(np.abs(TC[:,0])<.020)&(TC[:,2]>.80);P=RT(230,m)
    haar(P,.17,lambda q,P:U(U(q-C)+np.stack([-q[:,0]*7,np.full(len(q),.45),np.zeros(len(q))],-1)),[(None,lambda P,x=x:np.interp(P[:,2],[.78,.91],[.030,.056])*x) for x in(.7,1.35,2.2)],.024,5,lift=.8,vol=.0,body=0,grav=0,frei=True,karte=dict(taper=.6),seitlich=True)
@st('fade')
def _():
    kappe(seiten(.10,1.,z0=.795,z1=.866));f=wirbel(seit=.25,vor=.2);haar(RT(420,TC[:,2]>.858),.1,f,LIN(.018,.032,.054),.0165,4,vol=.014,lift=.35,body=0,grav=.05,karte=dict(sp=(3,1,0),tilt=.3,taper=.55));krone((.012,.012,.925),.08,f,LIN(.016,.026,.04),.013,30,vol=.012,lift=.35,body=0,grav=.05);flaum(f,46,.012,55,lift=.3)
@st('crop')
def _():
    kappe(seiten(.30,.95,z0=.79,z1=.872));f=wirbel((0,.035,.92),vor=.9);z=lambda h:azv([0,40,60,75,180],[h,h,h+.004,.86,.5])
    haar(RT(380,TC[:,2]>.858),.16,f,[(z(h),lambda P,x=x:x*(1-.6*SS(-.015,.045,P[:,1]))) for h,x in((.888,.055),(.874,.075),(.858,.10))],.0175,5,vol=.022,lift=.28,eng=.7,zj=.005,body=0,grav=.25,gesicht=False,karte=dict(sp=(3,1,2,0),tilt=.32,taper=.5));krone((0,.035,.92),.12,f,LIN(.026,.034,.042),.014,40,vol=.020,lift=.3,body=0,grav=.2,karte=dict(taper=.5))
@st('edgar')
def _():
    # Edgar: gerade Kante rund um den Kopf, Pony tief und waagerecht, darunter ausrasiert
    f0=wirbel((0,.020,.925),vor=.12)
    def rund(h):return azv([0,50,72,95,130,180],[h,h+.001,h+.004,h+.010,h+.016,h+.018])
    kappe(seiten(.12,1.,z0=.785,z1=.872));f=lambda q,P:tang(U(q-np.array([0,.030,.925]))+np.array([0,0,-.7]),q)
    haar(RT(520,TC[:,2]>.862),.22,f,[(rund(.878),None),(rund(.862),None),(rund(.846),None)],.021,7,vol=.008,lift=.05,eng=.0,body=0,grav=.55,gesicht=False,karte=dict(tilt=.08,taper=.92,sp=(0,1,2)))
# ---- Locken von Hand: Verlauf von einem Foto abgezeichnet, je Locke mehrere Karten, die zur Spitze zusammenlaufen
HZ=[.50,.54,.58,.62,.66,.69,.72,.75,.78,.81,.84,.87,.90,.93,.96]
HF=[-.183,-.160,-.142,-.118,-.085,-.085,-.105,-.150,-.158,-.160,-.163,-.160,-.146,-.115,-.075] # vorderste Stelle je Höhe
HB=[.30,.29,.26,.23,.17,.075,.062,.066,.076,.081,.078,.072,.061,.040,.010]                      # halbe Breite je Höhe
def vorn3(x,z,off):
    """Ort auf Kopf oder Brust zu einem Punkt der Ansicht von vorn"""
    f,b=np.interp(z,HZ,HF),np.interp(z,HZ,HB)+off;yc=np.interp(z,[.66,.74],[0.,-.055]);y=yc-(yc-f+off)*np.sqrt(max(0,1-min(1,abs(x)/b)**2));return[x,min(y,-.072-off*.4) if z<.72 else y,z]
def seite3(y,z,off,s):
    """dasselbe für die Ansicht von der Seite"""
    b=(np.interp(z,HZ,HB) if z>.735 else np.interp(z,[.62,.70,.735],[.085,.055,.060]))+off;f=np.interp(z,HZ,HF) if z>.735 else -.10;h=np.interp(z,[.66,.72,.78,.84,.90,.95],[.045,.02,.022,.045,.030,-.01]);m=(f+h)/2;t=(y-m)/((h-f)/2+off);return[s*b*np.sqrt(max(.02,1-min(1,abs(t))**2)),y,z]
def locke(pts,n=12,wd=.0165,hb=.012,dick=.007,seg=9,spitz=.16,welle=0.,wl=.07,lay=(.45,1.),sp=(0,1,2,3),kurz=.84,nd=.006,frei=False,ab=.45,taper=.40):
    c,l=pfad(pts,seg*3+1);t0=np.linspace(0,1,len(c))
    for _ in range(3):
        _,i=bt.query(c,k=4);nb=U(SN[i].mean(1));h=((c-SP[i].mean(1))*nb).sum(1);c=c+nb*(np.clip(nd-h,0,.04)*(c[:,2]<.735))[:,None]
        if not frei:v=c-C;r=np.linalg.norm(v,axis=1);mn=rad(c)+nd*.8*np.minimum(1,.1+t0*5);m=(r<mn)&(c[:,2]>.735);c=np.where(m[:,None],C+v/r[:,None]*mn[:,None],c)
        c[1:-1]=c[1:-1]*.5+(c[:-2]+c[2:])*.25
    tg=U(np.gradient(c,axis=0));k=SS(.76,.68,c[:,2])[:,None];o=U(c-C)*(1-k)+U((c-[0,.0,0])*[1,1,0])*k;o=U(o-tg*(o*tg).sum(1)[:,None]);sd=np.cross(tg,o);prof=np.interp(t0,[0,.2,ab,1],[.45,1.05,1.05,spitz]);ph=rng.random()*6.28
    if welle:w=np.sin(t0*l/wl*6.283+ph)*np.minimum(1,t0*3);c=c+sd*(w*welle)[:,None]+o*((1+np.cos(t0*l/wl*6.283+ph))*welle*.5*np.minimum(1,t0*3))[:,None]
    u=np.linspace(-1,1,n)[rng.permutation(n)]+rng.normal(0,.12,n);v=rng.random(n);Q=c[None]+sd[None]*(u[:,None]*prof[None]*hb)[...,None]+o[None]*(v[:,None]*(prof*np.minimum(1,t0*5))[None]*dick)[...,None]
    e=rng.uniform(kurz,1.,n)*(1-.10*np.abs(u));e[0]=1;a=rng.random(n)*.05;t=a[:,None]+(e-a)[:,None]*np.linspace(0,1,seg+1)[None];Q=np.stack([np.stack([np.interp(t[i],t0,Q[i,:,j]) for j in range(3)],-1) for i in range(n)])
    karten(Q,wd,lay[0]+(lay[1]-lay[0])*v,nach=Q-np.stack([np.stack([np.interp(t[i],t0,o[:,j]) for j in range(3)],-1) for i in range(n)])*.05,sp=sp,taper=taper,tilt=.22,ton=.30,ao=(.46,1.),ans=.6)
def vonvorn(L,wackel=.0035,beide=True,**kw):
    for g in L:
        off,n,hb,pts=g[:4];kk=dict(kw,**(g[4] if len(g)>4 else {}))
        for x_ in((-1,1) if beide else (1,)):locke([vorn3(x_*(x+rng.normal(0,wackel*min(1,i*.6))),z+rng.normal(0,wackel*min(1,i*.6)),off*min(1,.12+i*.6)) for i,(x,z) in enumerate(pts)],n,hb=hb,**kk)
def vonseite(L,wackel=.0035,**kw):
    for g in L:
        off,n,hb,pts=g[:4];kk=dict(kw,**(g[4] if len(g)>4 else {}))
        for x_ in(-1,1):locke([seite3(y+rng.normal(0,wackel*min(1,i*.6)),z+rng.normal(0,wackel*min(1,i*.6)),off*min(1,.12+i*.6),x_) for i,(y,z) in enumerate(pts)],n,hb=hb,**kk)
def fransen(n,z0,z1,streu_=.006,schief=0.,xm=.080,karten_=8,**kw):
    """Fransiger Pony: viele schmale Strähnen nebeneinander, in der Mitte leicht geteilt. z0, z1 = Höhe der Spitzen innen und außen"""
    kw=dict(dict(seg=9,wd=.0110,welle=.0022,wl=.075,kurz=.74,spitz=.22,dick=.0045),**kw)
    for x_ in(-1,1):
        for i in range(n):
            u=i/(n-1);xe=.007+(xm-.007)*u;zt=z0+(z1-z0)*u**1.3+rng.normal(0,streu_);b=schief*(1-u);off=.0105+.0035*(i%2)+.004*u
            pts=[(.004+.034*u,.931),(.007+.052*u,.896),(xe*.80,.861),(xe*.95+b*.5,.5*(.861+zt)),(xe+.004+b,zt)]
            locke([vorn3(x_*x+(0 if j<2 else rng.normal(0,.0012)),z,off*min(1,.12+j*.5)) for j,(x,z) in enumerate(pts)],karten_,hb=.0085,**kw)
def geteilt(z=.812,wild=0.,**kw):
    """Mittelscheitel: beide Hälften des Ponys schwingen über die Schläfen zur Seite, dazu wenige lose Härchen"""
    kw=dict(dict(seg=11,wd=.0120,welle=.0050,wl=.095,kurz=.76,spitz=.22,dick=.0050,sp=(0,1,2,5,3)),**kw);n=lambda:rng.normal(0,.005+wild)
    vonvorn([(.0100+.004*(i%2)+.007*u,10,.0085,[(.003+.026*u,.932),(.012+.050*u,.900),(.029+.058*u,.866),(.046+.050*u+n()*.3,.5*(.860+z)-.012*u),(.062+.034*u*(1 if wild else 1.8),z-.022*u+n())]) for i,u in enumerate(np.linspace(0,1,8))],.0012+wild*.3,**kw)
    vonvorn([(.011,3,.004,[(.003,.930),(.012,.892),(.022,.858),(.028,.830)]),(.012,3,.004,[(.006,.930),(.020,.892),(.034,.852),(.042,.815)])],.0015,seg=9,wd=.0085,sp=(4,),welle=.003,wl=.07)
def nackenspitz(P,b=.05):return np.abs(P[:,0])<b
def mullet(LO,K,locke_=0.):
    # Mullet: Schläfen ausrasiert, oben strubbelig und nach vorn, dichter Nacken bis zum Kragen
    def dicht(a,e):p=C+dirs(a,e)*.105;v=.92*np.clip((p[...,2]-.805)/.085,0,1)**.8;h=SS(84,122,a);return np.clip(.05+.95*np.maximum(v,h),0,1)
    kappe(dicht,glanz=.6 if locke_ else .97);ph=rng.random(4)*6
    def oben(q,P):x=P*62;return U(wirbel((0,.040,.92),vor=.95)(q,P)+np.stack([np.sin(x[:,1]+ph[0])*.55,np.zeros(len(q)),.10+.28*np.sin(x[:,0]+x[:,1]*.7+ph[1])],-1))
    vorn=lambda q,P:U(np.stack([q[:,0]*2.5+.34*np.sin(P[:,0]*90+ph[2]),np.full(len(q),-1.),.10+.22*np.sin(P[:,0]*140+P[:,1]*90)-24.*np.maximum(0,-.118-q[:,1])],-1))
    def nack(q,P):return tang(np.stack([-q[:,0]*(.2+1.2*SS(.78,.72,q[:,2])),.30-.85*SS(.80,.73,q[:,2]),np.full(len(q),-1.)],-1),q)
    W=dict(welle=locke_,wl=.040) if locke_ else dict(welle=.0030,wl=.036);WN=W if locke_ else dict(welle=.0085,wl=.090);K=dict(K,ton=.28)
    def f(v):
        x,zn,ln,aus=v;w=lambda P:np.interp(P[:,2],[.84,.87,.92],[.028,.048,.062])*x*rng.uniform(.80,1.15,len(P))
        haar(RT(290,(TC[:,2]>.872)&(TC[:,1]<.055)),.13,oben,[(None,w)]*3,.0185,8,(.2,1),vol=.021,lift=.27,body=0,grav=.18,eng=.8,karte=dict(K,taper=.40,tilt=.34),buend=(70,.75,.15),spitze=dict(aus=.008,ab=.4,innen=.3),**W)
        haar(samp(ON&(np.abs(TC[:,0])<.066)&(TC[:,1]<-.050)&(TC[:,2]>.862),125),.12,vorn,[(None,lambda P:.060*x*rng.uniform(.72,1.15,len(P)))]*3,.0165,8,(.4,1),vol=.020,lift=.26,body=0,grav=.44,gesicht=False,frei=True,karte=dict(K,taper=.36,tilt=.28),buend=(26,.75,.15),spitze=dict(aus=.011,ab=.4,innen=.2),**W)
        if not locke_:
            for p in RT(62,(TC[:,2]>.874)&(TC[:,1]<.050)):
                nn=U(p-C);v=U(np.array([rng.normal(0,.55)+p[0]*4,-1.+.9*SS(-.01,.05,p[1])+rng.normal(0,.35),0.]));w=rng.uniform(.8,1.15)*x;b=rng.normal(0,.012);dr=rng.uniform(-.016,.006);locke([p,p+nn*.014*w+v*.008*w,p+nn*.024*w+v*.024*w+[b*.4,0,0],p+nn*.024*w+v*.040*w+[b,0,dr]],6,.0125,.0075,.006,7,.25,welle=.0028,wl=.030,lay=(.4,1.),frei=True)
            for a in np.linspace(-46,46,15):
                a+=rng.normal(0,1.5);d=dirs(a,hairline(a)+rng.uniform(1.,5.));p=C+d*rad((C+d)[None])[0];v=U(np.array([np.sin(np.radians(a))*.75+rng.normal(0,.16),-1,0]));w=rng.uniform(.8,1.15)*x;dr=rng.uniform(-.034,-.012)
                locke([p,p+v*.012*w+[0,0,.013],p+v*.028*w+[0,0,.013],p+v*.042*w+[0,0,.002+dr*.3],p+v*.047*w+[rng.normal(0,.007),0,dr]],8,.0135,.0085,.007,8,.22,welle=.0026,wl=.032,lay=(.45,1.),frei=True)
        az=np.abs(ang(TC)[0]);h=(TC[:,1]>.006)&(az>92);g=dict(body=.006,grav=.55,teil=False,karte=dict(K,taper=.42,tilt=.24),**WN)
        # Hinterkopf: Stufen von oben nach unten, jede deckt den Ansatz der nächsten
        haar(RT(140,h&(TC[:,2]>.845)),.34,nack,[(zn+.075,lambda P:.085*ln*rng.uniform(.85,1.12,len(P)))]*3,.0195,10,(.55,1),vol=.026,lift=.34,eng=.7,zj=.012,buend=(30,.65),spitze=dict(aus=aus,ab=.5,innen=.1,hoch=.3),**g)
        haar(RT(150,h&(TC[:,2]>.80)&(TC[:,2]<.885)),.38,nack,[(zn+.034,lambda P:.120*ln*rng.uniform(.88,1.1,len(P)))]*3,.0195,11,(.25,.75),vol=.022,lift=.26,eng=.6,zj=.012,buend=(32,.65),spitze=dict(aus=aus,ab=.55,innen=.1,hoch=.3),**g)
        haar(RT(190,h&(TC[:,2]<.845)),.40,nack,[(zn,None)]*3,.0195,11,(0,.55),vol=.016,lift=.20,zj=.014,buend=(34,.6),spitze=dict(aus=aus*1.1,ab=.6,innen=.15,hoch=.25),**g)
        haar(rand_(56,106,180,2.),.36,nack,[(zn+.004,None)]*3,.0165,11,(.1,.6),vol=.016,lift=.2,zj=.010,spitze=dict(aus=aus*1.1,ab=.6,innen=.15,hoch=.25),**g)
    je(cur_name(),f,*LO)
@st('mullet')
def _():mullet([(.86,.725,.85,.007),(1.04,.676,1.15,.011),(1.2,.625,1.6,.014)],dict(sp=(3,5,1,0,6,2)))
@st('lockmullet')
def _():mullet([(.98,.722,.85,.006),(1.16,.682,1.15,.010),(1.34,.618,1.7,.012)],dict(sp=(5,6,5)),.0060)
def vorhang(z,n=150,px=0.,b=.058,schief=0.,welle=.0030,bogen=46,eng=.40):
    """Vorhang-Pony: fällt neben dem Scheitel über die Stirn und schwingt an der Wange im Bogen nach außen"""
    def f(q,P):
        s=np.where(P[:,0]>px,1.,-1.);k=SS(.900,.80,q[:,2]);return tang(np.stack([s*(eng+.62*k)+schief,np.full(len(q),-.80),np.full(len(q),-1.05)],-1),q)
    ziel=lambda P,E:np.stack([np.where(P[:,0]>px,1.,-1.),np.full(len(P),.30),np.full(len(P),.10)],-1)
    P=samp(ON&(np.abs(TC[:,0]-px)<b)&(TC[:,1]<-.040)&(TC[:,2]>.862),n);c=lambda P:(lambda u:.108*(1-u)+.158*u)(np.clip(np.abs(P[:,0]-px)/b,0,1))*z*rng.uniform(.90,1.08,len(P))
    g=dict(body=0,grav=.36,gesicht=False,eng=.5,welle=welle,wl=.085,bogen=(.42,bogen,ziel));K=dict(sp=(0,1,2,3),taper=.34,tilt=.18,ton=.25)
    haar(P,.27,f,[(None,c)]*3,.0170,9,(.35,1),vol=.021,lift=.32,karte=K,buend=(24,.62),**g)
    haar(rand_(34,0,34,1.5),.27,f,[(None,c)]*3,.0135,9,(.3,.8),vol=.018,lift=.30,karte=K,buend=(10,.5),**g)
    linie(px,.27,f,[(None,lambda P:.155*z*rng.uniform(.9,1.05,len(P)))]*3,.0135,9,46,vol=.019,karte=K,**g)
    haar(P[:26],.27,f,[(None,lambda P:c(P)*.9)]*3,.0100,9,(.8,1),vol=.024,lift=.36,karte=dict(sp=(4,),taper=.5,tilt=.4),**g)
# Verläufe (x, Höhe) von Akumas Bildern, je Eintrag: Abstand vom Kopf, Karten, halbe Breite, Punkte
FOTO={.470:([ # Bild 1: Vorhang-Pony schwingt vom Scheitel über die Wange nach außen, Stufen, unten ein großer Bogen zur Mitte
 (.012,13,.010,[(.005,.930),(.018,.888),(.035,.846),(.054,.812),(.082,.788),(.120,.778)],dict(welle=.0035,wl=.11)),
 (.016,13,.012,[(.010,.936),(.032,.890),(.050,.846),(.069,.812),(.098,.790),(.144,.782)],dict(welle=.0035,wl=.11)),
 (.020,13,.013,[(.018,.938),(.050,.896),(.069,.850),(.088,.814),(.116,.794),(.160,.790)]),
 (.007,6,.007,[(.004,.930),(.012,.890),(.026,.850),(.043,.818),(.064,.798)],dict(wd=.010,sp=(4,0))),
 (.024,13,.014,[(.030,.938),(.074,.892),(.094,.845),(.108,.806),(.130,.782),(.170,.776)]),
 (.018,13,.014,[(.040,.940),(.082,.870),(.096,.810),(.104,.765),(.120,.736),(.160,.722)]),
 (.016,13,.014,[(.045,.930),(.088,.850),(.100,.780),(.106,.720),(.122,.682),(.164,.664)]),
 (.012,12,.012,[(.040,.915),(.078,.850),(.084,.790),(.078,.745),(.060,.712),(.034,.694)]),
 (.014,13,.013,[(.045,.915),(.084,.840),(.092,.760),(.084,.700),(.064,.655),(.034,.628)]),
 (.016,14,.014,[(.050,.915),(.090,.830),(.100,.740),(.096,.665),(.074,.610),(.036,.578)]),
 (.018,14,.021,[(.055,.915),(.094,.820),(.106,.730),(.112,.650),(.096,.585),(.056,.545),(.020,.530)]),
 (.020,15,.023,[(.060,.915),(.097,.810),(.110,.720),(.125,.640),(.122,.575),(.090,.528),(.040,.500)]),
 (.022,15,.023,[(.066,.910),(.100,.800),(.114,.710),(.136,.635),(.140,.575),(.116,.525),(.066,.490),(.026,.480)]),
 (.012,12,.015,[(.055,.900),(.092,.800),(.100,.710),(.104,.640),(.100,.580),(.074,.535)])],dict(seg=14,wd=.0185,welle=.0100,wl=.150,sp=(0,1,2,5,3,6))),
 .590:([ # Bild 2 (Pony: fransen): fransiger Pony bis zu den Augen, wellige Stufen, unten kinn- bis schulterlang und durcheinander
 (.026,12,.013,[(.040,.934),(.084,.885),(.102,.838),(.112,.806),(.132,.786)]),
 (.020,12,.013,[(.050,.940),(.096,.860),(.106,.800),(.102,.765),(.118,.744),(.152,.738)]),
 (.013,12,.012,[(.045,.915),(.083,.840),(.090,.778),(.078,.735),(.066,.700),(.044,.680)]),
 (.018,12,.013,[(.055,.920),(.095,.830),(.104,.765),(.098,.715),(.112,.682),(.144,.670)]),
 (.015,13,.013,[(.050,.910),(.088,.820),(.095,.750),(.082,.700),(.084,.665),(.060,.640)]),
 (.018,13,.014,[(.060,.910),(.095,.810),(.106,.735),(.100,.690),(.106,.655),(.090,.630)]),
 (.012,11,.012,[(.055,.900),(.090,.800),(.092,.730),(.076,.680),(.050,.652)])],dict(seg=14,wd=.0165,welle=.0100,wl=.110,kurz=.74,sp=(0,1,5,2,6,3)))}
@st('wolf')
def _():
    # Wolf Cut nach Akumas Bildern: glatter Oberkopf, Vorhang-Pony, Stufen an Wange und Kiefer schwingen nach außen, unten lang und nach innen gebogen
    kappe()
    def f(v):
        zu_,zk,zw,pl,we,wl=v;fl=scheitel(0,vor=.16,hint=.42);K=dict(sp=(0,1,5,2,3,6),taper=.40,tilt=.24,ton=.28);t=zu_<.66;az=np.abs(ang(TC)[0]);Lu=1.05*(.98-zu_)+.14
        g=dict(grav=.45,teil=t,eng=.5,welle=we,wl=wl);g2=dict(g,teil=False);D=dict(K,sp=(4,),taper=.5,tilt=.5)
        # unten: hinten und seitlich, Enden rollen im Bogen nach innen
        haar(RT(215),Lu,fl,[(zu_,None)]*3,.0250,15,(0,.45),vol=.018,lift=.22,body=.012,zj=.018,karte=K,buend=(40,.60),bogen=(.62,58,NACKEN),**g)
        haar(rand_(56,24,150),Lu,fl,[(zu_+.006,None)]*3,.0185,15,(.2,.6),vol=.018,lift=.24,body=.012,zj=.016,karte=K,buend=(16,.55),bogen=(.62,55,NACKEN),**g)
        seite=lambda q,P:tang(np.stack([-q[:,0]*3.*SS(.78,.72,q[:,2]),.05-1.3*(P[:,1]+.02),np.full(len(q),-1.)],-1),q)
        haar(RT(105,(az>58)&(az<138)&(TC[:,2]<.89)),.36,seite,[(max(zu_,.640),None)]*3,.0235,12,(.0,.5),vol=.018,lift=.22,body=.010,zj=.014,karte=dict(K,taper=.55),buend=(24,.40),bogen=(.66,24,RAUS),**g2)
        # vorn über die Schlüsselbeine: weiter Bogen nach außen, die Spitzen laufen zur Mitte zusammen
        if FOTO.get(zu_):vonvorn(FOTO[zu_][0],**FOTO[zu_][1])
        if zu_==.590:geteilt()
        if t and zu_<.55 or not FOTO.get(zu_) and t:
            for vor,x0,n_,fa,h,gr in((.55,0.,60,(-.004,.034),.030,70),(.20,.35,70,(.016,.064),.0,88),(.40,.15,34,(.010,.050),.055,52)):
                haar(RT(n_,(az>34+x0*40)&(az<84+x0*40)&(TC[:,2]>.79)),Lu,scheitel(0,vor=vor,hint=.02),[(zu_-.004+h,None)]*3,.0255,15,(.15,.75),vol=.022,lift=.26,body=.014,zj=.020,karte=K,buend=(9,.55),faecher=tuple(x*(1. if zu_<.55 else .62) for x in fa),bogen=(.78 if zu_<.55 else .66,gr,MITTE),**g)
        # Stufe am Kiefer: vorn zum Hals gebogen, seitlich und hinten nach außen
        haar(RT(135,(TC[:,2]>.826)&(az>52)),.42,fl,[(zk,None)]*3,.0220,14,(.35,.75),vol=.025,lift=.28,body=.012,zj=.018,karte=K,buend=(28,.66),bogen=(.66,40,RAUS),**g2)
        if not FOTO.get(zu_):haar(RT(64,(TC[:,2]>.80)&(az>50)&(az<92)),.42,scheitel(0,vor=.22,hint=.05),[(zk-.004,None)]*3,.0205,14,(.35,.85),vol=.024,lift=.28,body=.012,zj=.018,karte=K,buend=(12,.62),bogen=(.66,46,MITTE),**g2)
        # Stufe an der Wange, Oberkopf, Scheitel
        haar(RT(140,TC[:,2]>.866),.36,fl,[(zw,None)]*3,.0210,13,(.6,1),vol=.024,lift=.28,body=0,zj=.018,karte=K,buend=(26,.60),bogen=(.62,38,RAUS),**g)
        krone((0,.012,.925),.36,fl,[(zw+.01,None)]*3,.017,34,.030,10,vol=.027,lift=.28,body=0,zj=.014,karte=K,buend=(12,.5),bogen=(.62,36,RAUS),**g)
        linie(0,.36,fl,[(zw,None)]*3,.0155,10,50,vol=.027,body=0,zj=.014,karte=K,buend=(14,.55),bogen=(.62,38,RAUS),**g)
        # einzelne lose Haare
        haar(RT(26,TC[:,2]>.85),.38,fl,[(zw-.02,None)]*3,.0110,10,(.9,1),vol=.026,lift=.30,body=.012,zj=.030,karte=D,bogen=(.6,34,RAUS),**g2)
        haar(RT(24,TC[:,2]>.82),.44,fl,[(zk-.02,None)]*3,.0110,11,(.7,1),vol=.024,lift=.28,body=.014,zj=.030,karte=D,bogen=(.65,36,RAUS),**g2)
        if not FOTO.get(zu_):vorhang(pl,welle=we*.75)
    # unten, Kiefer, Wange, Pony, Welle und ihre Länge
    je('wolf',f,(.690,.742,.792,.84,.0095,.085),(.590,.702,.777,.90,.0145,.115),(.470,.668,.765,.98,.0160,.150))
@st('wolfwild')
def _():
    # Wolf Cut, strubbelig: Mittelscheitel, Pony fällt zu beiden Seiten, Ohr halb frei, Nacken gestuft
    kappe();ph=rng.random(3)*6
    def f(v):
        zu_,zk,zw,pl,sw=v;f0=scheitel(0.,vor=.12,hint=.62);K=dict(sp=(0,1,5,3,2,6),taper=.38,tilt=.30,ton=.28)
        def fl(q,P):x=P*44;return U(f0(q,P)+np.stack([np.sin(x[:,1]+ph[0]),.5*np.sin(x[:,0]+ph[1]),.25*np.sin(x[:,0]+x[:,1])],-1)*.14)
        def nack(q,P):return tang(np.stack([-q[:,0]*.6,np.full(len(q),.30),np.full(len(q),-1.)],-1),q)
        az=np.abs(ang(TC)[0]);g=dict(grav=.42,eng=.65,welle=.0125,wl=.100);bo=lambda i,ab,n:dict(buend=(n,.66),bogen=(ab+.12,sw*i,RAUS))
        haar(RT(230,(az>94)&(TC[:,1]>.004)&(TC[:,2]<.90)),.48,nack,[(zu_,None)]*3,.0195,12,(0,.5),vol=.018,lift=.22,body=.012,zj=.013,karte=K,**bo(.8,.55,34),**g)
        haar(rand_(50,96,180,2.),.48,nack,[(zu_+.006,None)]*3,.0165,12,(.1,.6),vol=.018,lift=.22,body=.012,zj=.013,karte=K,**bo(.8,.55,14),**g)
        haar(RT(170,(TC[:,2]>.835)&(TC[:,1]>-.055)),.36,fl,[(lambda a,zk=zk:np.interp(a,[60,95,120],[zk+.052,zk+.030,zk]),None)]*3,.0195,12,(.35,.8),vol=.017,lift=.20,body=.010,zj=.013,karte=K,**bo(1.,.48,28),**g)
        haar(RT(165,TC[:,2]>.868),.32,fl,[(zw,None)]*3,.0195,12,(.55,1),vol=.017,lift=.20,body=0,zj=.013,karte=K,**bo(1.05,.44,30),**g)
        haar(RT(85,(az>58)&(az<100)&(TC[:,2]<.875)),.14,zurueck(.1),[(None,lambda P:np.interp(P[:,2],[.76,.86],[.022,.060])*rng.uniform(.88,1.12,len(P)))]*3,.0155,5,(.1,.6),vol=.014,lift=.22,body=0,karte=K)
        krone((0,.012,.925),.3,fl,[(zw+.02,None)]*3,.016,36,.030,9,vol=.019,lift=.18,body=0,zj=.010,karte=K,**bo(1.,.46,12),**g)
        haar(RT(26,TC[:,2]>.85),.34,fl,[(zw-.01,None)]*3,.0105,12,(.9,1),vol=.020,lift=.16,body=.01,zj=.03,karte=dict(K,sp=(4,),taper=.5,tilt=.5),bogen=(.6,36,RAUS),**g)
        q=(zu_-.655)*.8
        geteilt(.792,.004,welle=.0065,wl=.085)
        vonseite([(.017,12,.013,[(-.045,.930),(-.052,.900),(-.060,.850),(-.058,.815),(-.050,.786)]),(.019,12,.014,[(-.030,.930),(-.010,.905),(.012,.862),(.034,.825),(.056,.800)]),(.018,12,.014,[(-.020,.930),(.005,.890),(.028,.835),(.042,.795),(.062,.768)]),
            (.018,12,.013,[(-.010,.930),(.010,.870),(.028,.810),(.034,.765),(.058,.740)]),(.012,12,.013,[(0.,.90),(.012,.82),(.014,.755),(.034,.712+q),(.062,.692+q)]),(.010,12,.012,[(-.004,.88),(.004,.80),(.004,.735),(.010,.69+q),(.030,.665+q)]),(.010,9,.010,[(-.008,.86),(-.008,.785),(-.010,.73),(-.004,.69+q),(-.012,.672+q)])],seg=13,wd=.0140,welle=.0090,wl=.100,kurz=.72,wackel=.005,sp=(0,1,5,2,6,3))
    je('wolfwild',f,(.715,.768,.820,.80,20),(.655,.742,.806,.89,24),(.600,.712,.795,1.0,27))
@st('curtain')
def _():
    # Mittelscheitel, vorn wie ein Vorhang zu beiden Seiten
    kappe(seiten(.75,1.));f=scheitel(.0,vor=.55,hint=.5);K=dict(sp=(0,1,3),taper=.45,tilt=.3);w=lambda x:(lambda P:x*rng.uniform(.62,1.1,len(P)));g=dict(vol=.032,lift=.45,eng=.75,body=0,grav=.36,zj=.018,karte=K,spitze=dict(aus=.012,ab=.55,innen=.25));c=[(.845,w(.105)),(.805,w(.150)),(.755,w(.205))];haar(RT(330,TC[:,2]>.856),.24,f,c,.0215,7,**g);krone((0,.012,.925),.2,f,c,.016,34,**g);linie(0,.24,f,c,.015,7,56,**g);flaum(f,50,.018,60)
    haar(RT(190,TC[:,2]<=.862),.10,zurueck(.15),[(None,lambda P,x=x:np.interp(P[:,2],[.74,.86],[.014,.042])*x) for x in(.7,1,1.7)],.017,4,vol=.007,body=0)
@st('quiff')
def _():
    # Tolle: vorn hoch und nach hinten gekämmt
    kappe(seiten(.35,.95,z0=.79,z1=.872))
    def f(q,P):v=SS(-.02,-.10,P[:,1]);r=np.linalg.norm(q-P,axis=1)/.05;a=np.stack([P[:,0]*3,.35+.75*np.minimum(1.4,r),1.35-1.25*r],-1);return U(a*v[:,None]+zurueck(.35)(q,P)*(1-v)[:,None])
    haar(RT(330,TC[:,2]>.868),.17,f,[(None,lambda P,x=x:(.042+.056*SS(.0,-.10,P[:,1]))*x*rng.uniform(.8,1.12,len(P))) for x in(.7,1,1.45)],.020,7,vol=.022,lift=.45,frei=True,body=0,grav=.05,steif=.35,karte=dict(sp=(0,1,2,3),taper=.48,tilt=.3));haar(RT(220,(TC[:,2]<=.876)&(TC[:,2]>.838)),.05,zurueck(.15),[(None,lambda P,x=x:np.interp(P[:,2],[.76,.87],[.008,.026])*x) for x in(.7,1,1.4)],.0125,3,vol=.006,lift=.25,body=0,karte=dict(taper=.5,sp=(3,1,4)));flaum(zurueck(.3),80,.016,95,lift=.3)
@st('slick')
def _():
    kappe(seiten(.85,1.));haar(RT(400,(TC[:,2]>.80)),.40,zurueck(.35),[(.80,.13),(.752,.20),(.66,.34)],.022,8,vol=.019,lift=.22,eng=.35,grav=.22,body=.010,zj=.007,karte=dict(tilt=.14,sp=(0,1,2)));haar(rand_(90,0,120),.3,zurueck(.30),[(.80,.12),(.752,.18),(.66,.28)],.015,7,(.4,1),vol=.020,lift=.36,eng=.4,grav=.2,karte=dict(tilt=.14,ans=.35));flaum(zurueck(.3),110,.020,120)
@st('afro')
def _():
    def f(R):
        kappe(glanz=.35);a=np.linspace(-180,180,29)
        # dunkler Kern, damit nichts durchscheint
        el=np.linspace(0,1,11);hl=hairline(a)+3;E=hl[None]+(89-hl[None])*el[:,None];d=dirs(np.broadcast_to(a,E.shape),E);pr=np.minimum(1,(el*1.7)**1.1)[:,None]*.85;gitter(C+d*(rad(C+d,RO)+.004+R*.62*pr)[...,None],d,np.stack([np.broadcast_to((7+np.where(np.arange(29)%2,.98,.02))/8,E.shape),np.broadcast_to(np.where(np.arange(11)%2,.24,0)[:,None],E.shape)],-1),.40,0)
        P=np.r_[RT(540),rand_(110,0,180,5)];n=U(P-C);az,e=ang(P);k=np.minimum(1,((e-hairline(az))/22+.12).clip(0)**.6);l=.75+.25*rng.random(len(P));Q=[]
        t=np.linspace(0,1,5);s=U(np.cross(n,rng.normal(0,1,n.shape)));b=np.cross(n,s);m=.016+R*.16;w=rng.random(len(P))*6
        for i in range(len(P)):c=P[i]+n[i]*(.004+R*k[i]*l[i]*.86);Q.append([c+s[i]*m*np.cos(w[i]+x*2.6)*.8+n[i]*m*.75*np.sin(x*3.14)+b[i]*m*.6*np.sin(w[i]+x*3) for x in t])
        karten(np.array(Q),.022+R*.10,l*1.6-1.0,sp=(5,6),tilt=.5,taper=1.,rund=.7,ao=(.6,1.05))
    je('afro',f,.030,.058,.090)
def rastas(n,cut,r,seg,L,wdh,m=None,px=.0,hint=.6,seiten_=4,vol=.020):
    a,e=ang(TC);P=RT(n,(np.abs(a)>48)|(e>hairline(a)+7));P=np.r_[P,C+(lambda d:d*rad(C+d)[:,None])(dirs(rng.uniform(150,210,n//7),rng.uniform(-20,25,n//7)))];n=len(P);lay=rng.random(n);Q=wachse(P,L,scheitel(px,hint=hint),lay,vol=vol,lift=.3,body=.012,grav=.45,eng=.5);g=ruhig(Q);P,lay,Q=P[g],lay[g],Q[g];n=len(P);l=np.maximum(schnitt(Q,[(z,None) for z in cut],P),.02);mx=l.max(1);R=kuerze(Q,mx,seg)
    for i in range(n):t=np.linspace(0,1,seg+1);rohr(R[i],r*(1-.25*t),seiten_,mx[i]*wdh,k=tuple(l[i]/mx[i]),ao=((.5+.5*lay[i])*(.6+.4*SS(0,.15,t)))[:,None])
@st('dreads')
def _():kappe(glanz=.40);rastas(150,[.74,.655,.50],.0074,9,.62,7)
@st('rasta')
def _():kappe(glanz=.40);rastas(235,[.70,.56,.38],.0047,10,.74,15,seiten_=3,vol=.016)
@st('hime')
def _():
    # Gerader Pony, kinnlange Seitensträhnen, hinten lang und glatt
    offen([.66,.52,.37],px=.0,seg=9,n=360,vol=.013,karte=dict(tilt=.08,taper=.95,sp=(0,1,2)));z=lambda h:azv([0,45,60,90],[h,h,h-.004,h-.01]);pony([(z(.868),None),(z(.856),None),(z(.846),None)],120,karte=dict(tilt=.06,taper=.95,sp=(0,1,2)))
    P=C+dirs(np.tile(np.linspace(46,66,15),2)*np.r_[-np.ones(15),np.ones(15)],np.tile(np.linspace(40,30,15),2));P=C+U(P-C)*rad(P)[:,None];haar(P,.32,scheitel(0,hint=.0),[(.775,None),(.745,None),(.715,None)],.022,7,(.7,1),vol=.014,karte=dict(tilt=.06,taper=.95,sp=(0,1,2)))
@st('bangs')
def _():
    offen([.70,.60,.46],px=.0,seg=9,n=370,vol=.020,welle=.003,wl=.14);z=lambda h:azv([0,30,50,65,90],[h,h-.002,h-.012,h-.03,h-.04]);pony([(z(.868),None),(z(.856),None),(z(.848),None)],95,karte=dict(sp=(3,1,4),tilt=.2),breit=.062)
@st('bobpony')
def _():
    # Bob mit geradem, leicht fransigem Pony
    offen([.775,.735,.695],px=.0,n=370,vol=.022,seg=9,hint=.40,zj=.007,teil=False,spitze=dict(aus=.010,ab=.6,innen=.95),vorn=40);fransen(10,.838,.826,.003,wd=.0125,welle=.0012,kurz=.88,spitz=.55)
@st('fransen')
def _():
    # Lockere Wellen mit fransigem Pony bis zu den Augen
    offen([.690,.610,.470],px=.0,seg=12,n=350,wd=.027,welle=.0090,wl=.15,vol=.024,karte=dict(sp=(0,1,5,2,6,3),taper=.45,tilt=.28));fransen(10,.836,.802,.008,seg=10,welle=.0050,wl=.075)
@st('ponykurz')
def _():
    # Kurz und strubbelig, Pony fällt in die Stirn
    kappe();f=wirbel((0,.020,.925),vor=.35);w=lambda x:(lambda P:np.interp(P[:,2],[.74,.80,.86,.92],[.018,.030,.052,.066])*x*rng.uniform(.85,1.12,len(P)));K=dict(sp=(0,1,5,3,2),taper=.42,tilt=.30,ton=.25)
    haar(RT(470),.15,f,[(None,w(x)) for x in(.7,1.,1.45)],.0180,7,vol=.018,lift=.26,eng=.7,body=0,grav=.26,karte=K,welle=.0045,wl=.055,buend=(110,.32));krone((0,.020,.925),.12,f,LIN(.04,.055,.075),.015,36,vol=.018,lift=.24,body=0,grav=.2,karte=K)
    je('ponykurz',lambda z:fransen(10,z,z-.022,.007,.004,seg=9,welle=.0045,wl=.070),.858,.840,.822)
@st('halfup')
def _():
    offen([.67,.55,.40],px=.0,seg=9,n=330,vol=.012,hint=.8);g=schaedel([0,.86,.50]);P=RT(150,(TC[:,2]>.868));straff(P,g,.024,off=.012);dutt(g-U(g-C)*.004,g-C,.021,2.,.0095)
# ---- Bärte: Bereiche wie bisher
AA,EE=ang(TC);AA=np.abs(AA);Z,X,Y=TC[:,2],np.abs(TC[:,0]),TC[:,1]

# Oberkante der Oberlippe und Unterkante der Unterlippe über |x|
OL=lambda x:np.interp(x,[0,.004,.009,.017,.024,.032],[.7600,.7612,.7603,.7572,.7535,.7475]);UL=lambda x:np.interp(x,[0,.008,.016,.024,.034],[.7420,.7425,.7455,.7500,.7500])
FULL=(Z<np.interp(AA,[0,20,35,60,85],[.7385,.740,.754,.785,.835]))&(Z>np.interp(AA,[0,40,90],[.700,.708,.75]))&(Y<-.045)&(AA<92)&~((X<.034)&(Z>UL(X)-.0015));MU=(Z>OL(X)+.0002)&(Z<OL(X)+np.interp(X,[0,.012,.024,.034],[.0088,.0100,.0110,.0100]))&(X<.033)&(Y<-.10)&(Z>.749);CH=FULL&(X<.026);JAW=FULL&(Z<np.interp(AA,[0,30,60,85],[.722,.728,.765,.835]))
SN_=cKDTree(co)
def bart(m,n,L,wd,seg=3,lift=.16,grav=.4,lay=(0,1),neig=1.1,sp=(3,1,0),dicht=1.):
    """Haarbüschel, die aus der Haut wachsen: viele schmale Karten, am Ansatz flach, unten über dem Kinn nach vorn und unten. neig = wie weit der Schnurrbart zur Seite fällt"""
    n=int(n*1.9);wd=wd*.62;seg=seg+1;t=np.where(m)[0];k=rng.choice(t,n*4,p=AR[t]/AR[t].sum());u=rng.random((n*4,2));s=u.sum(1)>1;u[s]=1-u[s];w=np.c_[1-u.sum(1),u];P=(co[TR[k]]*w[...,None]).sum(1);N=U((nm[TR[k]]*w[...,None]).sum(1));l=streu(P,n,np.sqrt(AR[t].sum()/n)*.9)
    P,N=P[l],N[l];n=len(P);La=np.linspace(*lay,n)[rng.permutation(n)];ob=(P[:,2]>OL(np.abs(P[:,0]))-.001)&(np.abs(P[:,0])<.035)&(P[:,1]<-.10);wange=SS(.752,.80,P[:,2])*~ob;Le=(L(P) if callable(L) else np.full(n,L))*(.80+.34*rng.random(n))*(1-.55*wange);lf_=(lift*(.7+.6*rng.random(n))*(1-.75*wange))[:,None];sx=np.where(np.abs(P[:,0])>.0008,np.sign(P[:,0]),np.where(rng.random(n)<.5,1,-1))
    # Kämmrichtung: Schnurrbart zur Seite und über die Lippe, Wangen nach unten, Kinn leicht zur Mitte
    F=np.stack([np.where(ob,sx*neig*(.16+26*np.minimum(np.abs(P[:,0]),.022)),-P[:,0]*4*(P[:,2]<.74)),np.full(n,.04),np.full(n,-1.)],-1)+rng.normal(0,.13,(n,3));d=U(F-N*(F*N).sum(1)[:,None]);d=U(d*(1-lf_)+N*lf_);q=P-N*.0009;Q=[q]
    for s in range(seg):
        d=U(d+U(F)*.3+np.array([0,0,-grav*.3]));q=q+d*(Le/seg)[:,None];_,ix=SN_.query(q,k=3);nb=U(nm[ix].mean(1));h=((q-co[ix].mean(1))*nb).sum(1);nd=.0009+La*.0032*min(1,(s+1)/2);q=q+nb*np.where(h<nd,np.minimum(nd-h,.012),0)[:,None];Q.append(q)
    karten(np.stack(Q,1),wd,La,sp=sp,tilt=.28,taper=.45,ao=(.55,1.),nach=np.array([0,-.075,.775]),rund=.30,ans=.75)
def stoppel(off=.0011,ton=.8,voll=.72):
    na,ne=65,49;a=np.linspace(-92,92,na);e=np.linspace(-62,8,ne);A,E=np.meshgrid(a,e);d=dirs(A,E);P=np.zeros(d.shape);N=np.zeros(d.shape);F=np.ones(A.shape)
    for i in np.ndindex(A.shape):
        h=bvh.ray_cast(Vector(C+d[i]*.4),Vector(-d[i]),.4);p=np.array(h[0]) if h[0] else C+d[i]*.08;_,ix=SN_.query(p);nn=nm[ix];P[i]=p+nn*off;N[i]=nn;z,x=p[2],abs(p[0]);aa=abs(A[i])
        o=min(z-np.interp(aa,[0,40,90],[.698,.706,.75]),np.interp(aa,[0,20,35,60,85],[.7405,.742,.756,.787,.837])-z);m=min(z-OL(x),OL(x)+np.interp(x,[0,.012,.024,.036],[.0085,.0100,.0120,.0120])-z) if x<.038 and p[1]<-.10 and z>.747 else -1
        if x<.030 and p[1]<-.11:o=min(o,UL(x)-z)
        f=max(SS(-.001,.011,o),SS(-.0004,.0042,m))*(1-SS(76,84,aa));F[i]=1-voll*f
    gitter(P,N,np.stack([np.broadcast_to((7+np.where(np.arange(na)%2,.92,.08))/8,A.shape),np.broadcast_to(np.where(np.arange(ne)%2,.17,.02)[:,None],A.shape)],-1),ton,F)
lf=lambda a_,b_:(lambda p:np.where((p[:,2]<.75)&(np.abs(p[:,0])<.045),a_,b_))
BA={}
def bt_(f):BA[f.__name__]=f
@bt_
def b_stubble():stoppel(ton=.30,voll=.46)
@bt_
def b_mustache():bart(MU,130,.020,.0110,3,.14,.3)
@bt_
def b_goatee():bart(CH,170,.028,.0115);bart(MU,80,.014,.0100,2,.12,.3)
@bt_
def b_anchor():bart(FULL&(X<.030)&(Z<.728),160,.021,.0115);bart(FULL&(X<.007),50,.012,.0095,2,.12,.3);bart(MU,95,.018,.0100,2,.12,.3)
@bt_
def b_mutton():bart(FULL&(X>.034),330,.017,.0115,2,.18,.3)
@bt_
def b_small():bart(JAW,280,.013,.0115,2,.12,.3)
@bt_
def b_short():stoppel();bart(FULL,430,.018,.0115,2,.13,.35);bart(MU,95,.014,.0100,2,.12,.3)
@bt_
def b_full():stoppel();bart(FULL,440,lf(.042,.025),.0130,3,.18,.5);bart(MU,95,.018,.0110,2,.14,.3)
@bt_
def b_long():stoppel();bart(FULL,440,lf(.118,.038),.0165,6,.15,1.);bart(MU,95,.024,.0115,3,.14,.3)
KN=co[(np.abs(co[:,0])<.012)&(co[:,2]>.695)&(co[:,2]<.725)];KN=KN[np.argmin(KN[:,1])]
@bt_
def b_forked():
    stoppel();bart(FULL,340,.025,.0130);bart(MU,95,.020,.0115,2,.14,.3)
    for s in(-1,1):
        c,_=pfad([KN+[s*.016,.004,-.006],KN+[s*.024,-.006,-.036],KN+[s*.034,-.008,-.090]],6);t=np.linspace(0,1,6);o=rng.normal(0,1,(26,3))*.0052;karten(c[None]+o[:,None]*(1.1-.7*t)[None,:,None],.0145,rng.random(26),nach=c[0]+np.array([0,.05,0]),tilt=.4,taper=.6)
@bt_
def b_braided():stoppel();bart(FULL,340,.026,.0130);bart(MU,95,.022,.0115,3,.14,.3);b=KN+[0,.002,-.008];zopf([b,b+[0,-.012,-.03],b+[0,-.012,-.10]],.0105,.02,.7,False,n=20)
# ---- Anime-Frisuren liegen in einer eigenen Datei: python3 haare.py m|f modelle/haare2_m|f.bin anime [stil …]
if NUR[:1]==['anime']:NUR=NUR[1:];S.clear();BA.clear();exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'haare_anime.py')).read(),'haare_anime.py','exec'))
# ---- Bauen
for n in S:
    if GES:break
    if NUR and n not in NUR:continue
    rng=np.random.default_rng(zlib.crc32(n.encode()));start(n);S[n]()
for n in BA:
    if not GES:break   # seit 01.01.2027 eigene Dateien
    if NUR and n not in NUR:continue
    rng=np.random.default_rng(zlib.crc32(n.encode()));start(n);BA[n]()
yup=lambda v:np.stack([v[:,0],v[:,2],-v[:,1]],-1)
def strom(x):
    """ganze Zahlen zu Bytes: Vorzeichen in Bit 0, dann 7-Bit-Stücke; Byte 0 und eine Anzahl steht für eine Folge von Nullen"""
    x=np.asarray(x,int).ravel();o=bytearray();n=len(x);i=0
    def zahl(u):
        while u>127:o.append(u&127|128);u>>=7
        o.append(u)
    while i<n:
        if x[i]==0:
            j=i
            while j<n and x[j]==0:j+=1
            o.append(0);zahl(j-i);i=j
        else:zahl(int(abs(x[i]))*2+int(x[i]<0));i+=1
    return bytes(o)
def packe(X,r):
    """Unterschied zur Reihe davor (in der ersten Reihe zum Nachbarn, am Gitteranfang zum Gitter davor), je Kanal ein Strom"""
    X=np.asarray(X,int);X=X.reshape(len(X),-1);D=np.zeros_like(X);v=0;vor=np.zeros(X.shape[1],int)
    for a,c,m in r:
        G=X[v:v+a*c*m].reshape(m,a,c,-1);d=np.zeros_like(G);d[:,1:]=G[:,1:]-G[:,:-1];d[:,0,1:]=G[:,0,1:]-G[:,0,:-1];d[1:,0,0]=G[1:,0,0]-G[:-1,0,0];d[0,0,0]=G[0,0,0]-vor;vor=G[-1,0,0]
        # Reihen: rechte Spalten gegen die linke, die linke gegen ihren letzten Schritt
        e=d.copy();e[:,1:,1:]=d[:,1:,1:]-d[:,1:,:-1];e[:,2:,0]=d[:,2:,0]-d[:,1:-1,0];D[v:v+a*c*m]=e.reshape(-1,X.shape[1]);v+=a*c*m
    return b''.join(strom(D[:,k]) for k in range(X.shape[1]))
QP,QN=4,6 # Rundung: Lage auf 0,24 mm, Richtung auf etwa 3 Grad
R_={};BL=[];g=v=0
for n,c in OUTP.items():
    if not c['G']:continue
    V,N,UV,A,F=(np.concatenate(c[k]) for k in 'PNUAF');b=n.startswith('b_');r=[];K=[]
    # gleiche Gitter hintereinander zusammenfassen: [Reihen, Spalten, Anzahl]
    for G in c['G']:
        if r and r[-1][:2]==[G[0],G[1]]:r[-1][2]+=1
        else:r.append([G[0],G[1],1])
        K.append(G[2:])
    if b:N=U(N*[1,1,.5]+[0,-.1,.35])
    _,i=wt.query(V,k=8);W=WB[i].mean(1);H=np.zeros_like(W);H[:,BN.index('head')]=1;k=(np.ones(len(V)) if n in('b_long','b_forked','b_braided') else np.zeros(len(V))) if b else np.clip((V[:,2]-.60)/.10,0,1)
    W=W*(1-k)[:,None]+H*k[:,None]
    if not b:W[:,2]+=W[:,5:].sum(1);W[:,5:]=0
    W/=W.sum(1,keepdims=True)+1e-9;j=np.argsort(-W,1)[:,:2];w=np.take_along_axis(W,j,1);w/=w.sum(1,keepdims=True)
    k=lambda x,m:np.round(np.clip(x,-1,1)*m).astype(int)
    B_=b''.join(packe(x,r) for x in(k(yup(V)/2,32767/QP),k(U(yup(N)),127/QN),k(UV,255),j,np.minimum(k(w[:,:1],64)*4,255),np.minimum(k(A,32)*4,127),np.minimum(k(F,64)*4,255)))+packe(k(np.array(K,float),255),[[1,1,len(K)]])
    R_[n]=[sum(map(len,BL)),len(V),r];BL.append(B_);g+=len(c['G']);v+=len(V);print(n,len(c['G']),sum((a-1)*(b_-1)*2*x for a,b_,x in r),end=' | ')
h=json.dumps(dict(v=v,g=g,s=2.0,qp=QP,qn=QN,r=R_),separators=(',',':')).encode();h+=b' '*((4-len(h)%4)%4)
open(OUT_,'wb').write(b'AKH3'+struct.pack('<I',len(h))+h+b''.join(BL));print('\n',OUT_,v,'Punkte',os.path.getsize(OUT_)//1024,'KB')
