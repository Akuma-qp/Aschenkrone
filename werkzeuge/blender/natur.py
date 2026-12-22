# Baut Baum-, Fels-, Gras- und Schilfmodelle samt Bildatlas (modelle/natur.*). Karten vorher mit karten.py rendern.
import sys;sys.path.insert(0,'/tmp/work/bl')
import bpy,numpy as np,math,json,struct,time
from PIL import Image,ImageFilter
from scipy.ndimage import distance_transform_edt,gaussian_filter
from rend import reset,mesh
OUT='/home/user/Aschenkrone/modelle/';NAT='/tmp/work/nat/';rng=np.random.default_rng(11);T0=time.time()
A=2048;AH=1024   # Atlas: 4 Karten je 512 links/Mitte, rechts Rinde (2) und Fels (2)
CARD=dict(eiche=(0,0),fichte=(512,0),gras=(0,512),schilf=(512,512));BARK=dict(eiche=(1024,0),birke=(1280,0));ROCK=[(1536,0),(1536,512)]
f=np.zeros((AH,A,4),np.float32);n=np.zeros((AH,A,3),np.float32);n[...]=(.5,.5,1)
def srgb(l):return np.where(l<=.0031308,l*12.92,1.055*np.clip(l,1e-6,None)**(1/2.4)-.055)
for k,(x,y) in CARD.items():
    im=np.asarray(Image.open(NAT+k+'.png').convert('RGBA'),np.float32)/255;a=im[...,3];i=distance_transform_edt(a<.6,return_distances=False,return_indices=True);rgb=im[...,:3][i[0],i[1]]
    f[y:y+512,x:x+512,:3]=np.clip(rgb*1.12,0,1);f[y:y+512,x:x+512,3]=a
# ---- Rinde: senkrechte Schuppen, in v kachelbar (Höhe 1 = ein Kachel)
def pn(w,h,fx,fy,seed,oc=5):
    r=np.random.default_rng(seed);o=np.zeros((h,w));amp=1
    for k in range(oc):
        g=r.random((max(1,fy*2**k),max(1,fx*2**k)));yy=np.arange(h)/h*g.shape[0];xx=np.arange(w)/w*g.shape[1];y0=yy.astype(int);x0=xx.astype(int);ty=(yy-y0)[:,None];tx=(xx-x0)[None];ty=ty*ty*(3-2*ty);tx=tx*tx*(3-2*tx);y1=(y0+1)%g.shape[0];x1=(x0+1)%g.shape[1]
        o+=amp*((g[y0][:,x0]*(1-tx)+g[y0][:,x1]*tx)*(1-ty)+(g[y1][:,x0]*(1-tx)+g[y1][:,x1]*tx)*ty);amp*=.5
    return (o-o.min())/(o.max()-o.min())
def nmap(h,s):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*s;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*s;v=np.stack([-gx,gy,np.ones_like(h)],-1);return v/np.linalg.norm(v,axis=-1,keepdims=True)
W_,H_=256,1024;wob=pn(W_,H_,3,6,1);ri=1-np.abs(np.sin((np.arange(W_)[None]/W_*7+wob*1.5)*math.pi));cr=pn(W_,H_,5,22,2);h=np.clip(1-ri**1.7*1.1,0,1)*.7+cr*.3;h*=1-.6*(np.abs(np.sin((np.arange(H_)[:,None]/H_*11+pn(W_,H_,4,4,3)*2)*math.pi))<.10)
c=np.stack([.30+.36*h,.25+.32*h,.20+.27*h],-1)*(.85+.3*pn(W_,H_,8,16,4))[...,None];ms=np.clip((pn(W_,H_,3,5,5)-.56)*5,0,1)[...,None]*.45;c=c*(1-ms)+np.array([.36,.42,.22])*(.6+.6*h[...,None])*ms
x,y=BARK['eiche'];f[y:y+H_,x:x+W_,:3]=np.clip(c*1.25,0,1);f[y:y+H_,x:x+W_,3]=1;n[y:y+H_,x:x+W_]=nmap(gaussian_filter(h,1.0),3.2)*.5+.5
b=pn(W_,H_,3,8,6);l=np.zeros((H_,W_))
for i in range(95):
    yy=rng.integers(0,H_);xx=rng.integers(0,W_);w=rng.integers(10,70);t=rng.integers(1,5)
    for d in range(-t,t+1):l[(yy+d)%H_,np.arange(xx,xx+int(w*(1-abs(d)/(t+1)))) %W_]=1
pa=np.clip((pn(W_,H_,2,5,8)-.70)*9,0,1);l=np.maximum(gaussian_filter(l,.7),pa);c=np.array([.88,.86,.81])*(.82+.22*b)[...,None];c=c*(1-l[...,None])+np.array([.15,.13,.12])*l[...,None];x,y=BARK['birke'];f[y:y+H_,x:x+W_,:3]=np.clip(c,0,1);f[y:y+H_,x:x+W_,3]=1;n[y:y+H_,x:x+W_]=nmap(gaussian_filter(-l*.5+b*.2,1),2)*.5+.5
# ---- Netze: (pos,nrm,tan,uv,region,ao)
PARTS={}
class Mb:
    def __init__(s):s.v=[];s.t=[]
    def ring(s,p,d,r,u0,v,k,ref):
        d=d/np.linalg.norm(d);sx=np.cross(ref,d);sx/=np.linalg.norm(sx);sy=np.cross(d,sx);b=len(s.v)
        for i in range(k+1):a=i/k*2*np.pi;nn=sx*math.cos(a)+sy*math.sin(a);s.v.append((*(p+nn*(r if np.ndim(r)==0 else r[i%k])),*nn,*(-sx*math.sin(a)+sy*math.cos(a)),i/k*u0,v,1,1.))
        return b
    def tube(s,P,R,k,bk,rep=1.,ao=None):
        P=np.array(P);x0,y0=BARK[bk];v=0.;ref=np.array([.31,.0,.95]);prev=None;L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
        for i in range(len(P)):
            d=P[min(i+1,len(P)-1)]-P[max(i-1,0)];v=min(.985,.01+L[i]*rep)if L[-1]*rep<1 else .01+.975*L[i]/L[-1]
            b=len(s.v);s.ring(P[i],d,R[i],1,v,k,ref)
            for j in range(b,len(s.v)):q=list(s.v[j]);q[9]=(x0+3+q[9]*250)/A;q[10]=(y0+v*1024)/AH;q[12]=ao(P[i]) if ao else 1.;s.v[j]=tuple(q)
            if prev is not None:
                for j in range(k):s.t+=[(prev+j,prev+j+1,b+j),(prev+j+1,b+j+1,b+j)]
            prev=b
    def card(s,p,up,side,w,h,kind,nf,ao,bend=0,crop=(0,1),reg=0,sway=1):
        x0,y0=CARD[kind];up=up/np.linalg.norm(up);side=side-up*(side@up);side/=np.linalg.norm(side);fn=np.cross(side,up);b=len(s.v)
        rows=3 if bend else 2
        for i in range(rows):
            t=i/(rows-1);m=p+up*h*t-fn*0+np.array([0,0,-1.])*bend*h*t*t
            for q in(0,1):
                P=m+side*(q-.5)*w;nn=nf(P,fn);s.v.append((*P,*nn,*side,(x0+3+(crop[0]+(crop[1]-crop[0])*q)*506)/A,(y0+3+(1-t)*506)/AH,reg,ao(P,t)))
        for i in range(rows-1):s.t+=[(b+i*2,b+i*2+1,b+i*2+3),(b+i*2,b+i*2+3,b+i*2+2)]
    def done(s,name):PARTS[name]=(np.array(s.v,float),np.array(s.t));print(name,len(s.v),'Punkte',len(s.t),'Dreiecke')
nz=lambda v:v/(np.linalg.norm(v)+1e-9)
def laubbaum(name,seed,bk,H,crown,cw,ncard,cs,lod,bare=False):
    """Echte Verzweigung: Punkte in der Krone ziehen Äste an (space colonization), Dicke nach Pipe-Modell"""
    r=np.random.default_rng(seed);C=np.array([0,0,H*.64]);E=np.array([cw,cw,H*.36]);lob=r.uniform(-1,1,(7,3));lob/=np.linalg.norm(lob,axis=1,keepdims=True)
    Q=r.uniform(-1,1,(9000,3));l=np.linalg.norm(Q,axis=1);u=Q/l[:,None];rad=.70+.38*np.max(np.exp((u@lob.T-1)*5),1);Q=Q[(l<rad)&(l>.30)][:900]*E+C
    N=[np.array([0,0,0.])];par=[-1];st=.11*H/2.4;d=np.array([.0,0,1.]);an=r.uniform(0,6.28)
    while N[-1][2]<H*.34:d=nz(d+np.array([math.cos(an),math.sin(an),0])*.05+r.normal(0,.05,3)*[1,1,.2]);N.append(N[-1]+d*st);par.append(len(N)-2)
    Q=list(Q);Q=np.array(Q)
    for it in range(70):
        X=np.array(N);D=np.linalg.norm(Q[:,None]-X[None],axis=2);k=D.argmin(1);m=D.min(1);act=m<H*.42;new=0
        for i in np.unique(k[act]):
            q=Q[act&(k==i)];v=nz((nz_(q-X[i])).sum(0)+r.normal(0,.12,3));p=X[i]+v*st
            if np.linalg.norm(X-p,axis=1).min()>st*.55:N.append(p);par.append(int(i));new+=1
        Q=Q[m>st*1.6]
        if not new or len(Q)<8 or len(N)>900:break
    X=np.array(N);n_=len(X);ch=[[] for _ in X];[ch[p].append(i) for i,p in enumerate(par) if p>=0]
    w=np.zeros(n_)
    for i in range(n_-1,-1,-1):w[i]=max(1,sum(w[c]**1. for c in ch[i]))
    R=.0075*H/2.4*w**.47;R*=(.056*H)/R[0];s=Mb();aoT=lambda p:float(np.clip(.45+.75*np.linalg.norm((p-C)/E),.4,1)) if p[2]>H*.40 else 1.
    # Äste als durchgehende Röhren, dickster Nachfolger führt weiter
    stack=[(0,-1)];mn=dict([(0,.0085),(1,.018)])[lod]*H/2.4
    while stack:
        i,p=stack.pop();ln=[p] if p>=0 else [];c=i
        while True:
            ln.append(c);kk=sorted(ch[c],key=lambda q:-w[q])
            for q in kk[1:]:
                if R[q]>mn:stack.append((q,c))
            if not kk or R[kk[0]]<mn*.8:break
            c=kk[0]
        if len(ln)>=2:
            P=X[ln];r_=R[ln].copy();r_[-1]*=.35
            if p>=0:r_[0]=r_[1]
            if len(ln)>3:keep=[0]+list(range(1 if lod==0 and p<0 else 2,len(ln)-1,1 if lod==0 and p<0 else 2+lod))+[len(ln)-1];P=P[keep];r_=r_[keep]
            k=(9 if lod==0 else 5) if p<0 else (5 if r_[0]>.02*H/2.4 and lod==0 else 3)
            rr=list(r_)
            if p<0:   # Wurzelanlauf
                P=np.vstack([P[0]-[0,0,.10],P[0]+[0,0,.03],P[0]+[0,0,.14],P[1:]]);fl=lambda q:r_[0]*(1+q*np.maximum(0,np.cos(np.arange(k)/k*2*np.pi*4+seed))*1.0+q*.35);rr=[fl(1.5),fl(.9),fl(.25)]+list(r_[1:])
            s.tube(P,rr,k,bk,.42*2.4/H,aoT)
    # Blattkarten an den feinen Zweigen
    tips=np.where(R<=np.quantile(R,.55))[0];o=r.permutation(tips);tp=X[o];cnt=0;taken=[]
    def nf(P,fn):q=(P-C)/E;return nz(nz(q)*.80+np.array([0,0,.25])+fn*np.sign(fn@q+1e-6)*.35)
    def ao(P,t):q=(P-C)/E;return float(np.clip(.34+.62*np.linalg.norm(q)**1.4+.16*q[2],.28,1))
    md=cs*(.30 if lod==0 else .42)
    for p in tp:
        if cnt>=ncard:break
        if taken and np.linalg.norm(np.array(taken)-p,axis=1).min()<md:continue
        taken.append(p);q=nz((p-C)/E);out=nz(q+r.normal(0,.45,3)+[0,0,.12]);sd=r.normal(0,1,3);z=cs*r.uniform(.8,1.2);s.card(p-out*z*.28,out,sd,z,z,'eiche',nf,ao,.10);cnt+=1
        if lod==0:s.card(p-out*z*.28,out,np.cross(out,sd),z*.9,z*.9,'eiche',nf,ao,.10)
    s.done(name)
nz_=lambda v:v/(np.linalg.norm(v,axis=1,keepdims=True)+1e-9)
for v,sd in enumerate((3,8)):
    for lod in(0,1):laubbaum('laub%d_%d'%(v,lod),sd,'eiche',2.6,0,1.18,(190,120)[lod],(.56,.80)[lod],lod)
for lod in(0,1):laubbaum('birke_%d'%lod,21,'birke',2.8,0,.80,(150,90)[lod],(.44,.64)[lod],lod)
def nadelbaum(name,seed,H,wd,lod):
    r=np.random.default_rng(seed);s=Mb();K=7;P=np.array([[math.sin(i*1.3+seed)*.012,math.cos(i*1.7)*.012,-.1+(H+.05)*i/K] for i in range(K+1)]);s.tube(P,[.066*H/2.6*(1-i/K)**.9*(1.35 if i==0 else 1)+.004 for i in range(K+1)],7 if lod==0 else 4,'eiche',.4,lambda p:.55 if p[2]>H*.2 else .9)
    def nf(P,fn):return nz(np.array([P[0]*1.5/wd,P[1]*1.5/wd,.75])+fn*np.sign(fn[2]+1e-6)*.4)
    lv=(17,11)[lod]
    for i in range(lv):
        t=i/(lv-1);z=H*(.13+.83*t);L=wd*(1-t)**.82*(1+.12*math.sin(i*2.3+seed))+.07;m=max(4,round((9 if lod==0 else 6)*(1-t*.55)))
        for k in range(m):
            a=(k+.5*(i%2)+r.uniform(-.22,.22))/m*2*np.pi;l=L*r.uniform(.82,1.14);d=nz(np.array([math.cos(a),math.sin(a),-.28+.75*t+r.uniform(-.08,.08)]));sd=np.array([-math.sin(a),math.cos(a),r.uniform(-.25,.25)]);ao=lambda P,tt:float(np.clip(.38+.62*np.hypot(P[0],P[1])/L,.36,1))*(.8+.2*t)
            s.card(np.array([0,0,z]),d,sd,l*.98*(1.15 if lod==0 else 1.5),l,'fichte',nf,ao,.16)
            if lod==0 and l>.28:s.card(np.array([0,0,z-.015])+d*l*.18,d,np.cross(d,sd)+sd*.35,l*.55,l*.72,'fichte',nf,ao,.20)
    for k in range(2):s.card(np.array([0,0,H*.86]),np.array([0,0,1.]),np.array([1-k,k,0.]),.24,H*.17,'fichte',nf,lambda P,t:1.)
    s.done(name)
for lod in(0,1):nadelbaum('nadel0_%d'%lod,5,3.1,.92,lod);nadelbaum('nadel1_%d'%lod,9,3.5,.74,lod)
def busch(name,seed,lod):
    r=np.random.default_rng(seed);s=Mb();C=np.array([0,0,.20]);E=np.array([.42,.42,.36]);nf=lambda P,fn:nz((P-C)/E*.9+[0,0,.4]);ao=lambda P,t:float(np.clip(.35+.6*np.linalg.norm((P-C)/E),.3,1))
    for i in range((44,22)[lod]):a=i*2.399;e=math.acos(1-((i+.5)/(44,22)[lod])*.95);d=np.array([math.sin(e)*math.cos(a),math.sin(e)*math.sin(a),math.cos(e)*.9+.1]);z=(.36,.50)[lod]*r.uniform(.8,1.2);s.card(C*[1,1,.6]+d*E*.35,nz(d+r.normal(0,.2,3)),r.normal(0,1,3),z,z,'eiche',nf,ao,.08)
    s.done(name)
busch('busch_0',2,0);busch('busch_1',2,1)
def gras(name,seed,m,crop,kind,w,h):
    r=np.random.default_rng(seed);s=Mb();nf=lambda P,fn:nz(np.array([P[0]*.6,P[1]*.6,1.]))
    for k in range(m):a=k/m*math.pi+r.uniform(-.2,.2);sd=np.array([math.cos(a),math.sin(a),0.]);o=np.array([-sd[1],sd[0],0])*r.uniform(-.05,.05);le=np.array([-sd[1],sd[0],0])*r.uniform(-.30,.30);s.card(o+[0,0,-.02],np.array([0,0,1.])+le*1.7,sd,w,h,kind,nf,lambda P,t:.45+.55*t,.0,crop,3)
    s.done(name)
gras('gras_0',1,3,(0,1),'gras',.62,.40);gras('gras_1',1,2,(0,1),'gras',.74,.38);gras('schilf_0',2,3,(0,.5),'schilf',.62,1.24);gras('blume_0',3,2,(.5,1),'schilf',.26,.50)
# ---- Felsen: hochaufgelöst brechen und verwittern, dann auf wenige Dreiecke backen
def fels(i,seed):
    r=np.random.default_rng(seed);bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=7,radius=1);o=bpy.context.object;V=np.array([v.co[:] for v in o.data.vertices]);sc=r.uniform(.85,1.15,3)*[1,.86,.80]
    pl=r.normal(0,1,(22,3));pl=nz_(pl);pd=r.uniform(.56,.92,22);U=nz_(V);k=np.min(np.where(U@pl.T>.05,pd/np.maximum(U@pl.T,.05),9),1);V=U*np.minimum(k,1.02)[:,None]
    F0=r.normal(0,1,(60,3));ph=r.uniform(0,6.28,60);fr=np.r_[np.full(10,2.2),np.full(15,5),np.full(15,11),np.full(20,24)];am=np.r_[np.full(10,.020),np.full(15,.0085),np.full(15,.0042),np.full(20,.0020)]
    dsp=sum(a*np.sin(V@(f_*w_)+p) for a,f_,w_,p in zip(am,fr,F0,ph));st=np.abs(np.sin(V[:,2]*7.5+V[:,0]*1.6+np.sin(V[:,1]*3)*.8))**14*-.022;V=V+U*(dsp+st)[:,None];V*=sc;o.data.vertices.foreach_set('co',V.astype(np.float32).ravel());o.data.update()
    [setattr(p,'use_smooth',True) for p in o.data.polygons];N=np.array([v.normal[:] for v in o.data.vertices]);nn=sum(np.sin(V@(w_*f_*.8)+p) for f_,w_,p in zip(fr,F0,ph[::-1]))/7.7
    c=np.array([.56,.545,.52])*(1+nn*.12)[:,None]*(1+st*9)[:,None];mo=np.clip((N[:,2]-.45+nn*.3)*2.2,0,1)[:,None]*.0;li=np.clip((nn-.9)*3,0,1)[:,None]*.5;c=c*(1-li)+np.array([.68,.68,.60])*li
    l=o.copy();l.data=o.data.copy();bpy.context.scene.collection.objects.link(l);m=l.modifiers.new('d','DECIMATE');m.ratio=420/len(o.data.polygons);bpy.context.view_layer.objects.active=l;bpy.ops.object.select_all(action='DESELECT');l.select_set(True);bpy.ops.object.modifier_apply(modifier='d')
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.25,island_margin=.015);bpy.ops.object.mode_set(mode='OBJECT')
    a=o.data.color_attributes.new('vc','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[np.clip(c,0,1)**2.2,np.ones(len(c))].astype(np.float32).ravel());mt=bpy.data.materials.new('f');mt.use_nodes=True;q=mt.node_tree.nodes.new('ShaderNodeAttribute');q.attribute_name='vc';mt.node_tree.links.new(q.outputs['Color'],mt.node_tree.nodes['Principled BSDF'].inputs['Base Color']);o.data.materials.append(mt)
    S=bpy.context.scene;S.render.engine='CYCLES';res={}
    for kd,sm in(('DIFFUSE',1),('NORMAL',1),('AO',20)):
        S.cycles.samples=sm;im=bpy.data.images.new(kd,512,512);im.colorspace_settings.name='sRGB' if kd=='DIFFUSE' else 'Non-Color';l.data.materials.clear();m=bpy.data.materials.new('t');m.use_nodes=True;l.data.materials.append(m);t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;m.node_tree.nodes.active=t;S.render.bake.use_pass_direct=S.render.bake.use_pass_indirect=False
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True);l.select_set(True);bpy.context.view_layer.objects.active=l;bpy.ops.object.bake(type=kd,use_selected_to_active=True,cage_extrusion=.08,max_ray_distance=.2,margin=8);res[kd]=np.array(im.pixels).reshape(512,512,4)[::-1,:,:3]
    x,y=ROCK[i];f[y:y+512,x:x+512,:3]=res['DIFFUSE']*(.45+.55*res['AO']);f[y:y+512,x:x+512,3]=1;n[y:y+512,x:x+512]=res['NORMAL']
    from export import split
    for lod in(0,1):
        if lod:bpy.ops.object.select_all(action='DESELECT');l.select_set(True);bpy.context.view_layer.objects.active=l;m=l.modifiers.new('d','DECIMATE');m.ratio=.26;bpy.ops.object.modifier_apply(modifier='d')
        vi,p,nr,tg,uv,T=split(l);k='fels%d_%d'%(i,lod);PARTS[k]=(np.c_[p,nr,tg[:,:3],(x+uv[:,0]*512)/A,(y+(1-uv[:,1])*512)/AH,np.full(len(p),2),np.ones(len(p))],T);SG[k]=tg[:,3];print(k,len(p),len(T))
    o.hide_render=l.hide_render=True;bpy.data.objects.remove(o);bpy.data.objects.remove(l)
SG={};reset();fels(0,4);fels(1,13)
# ---- schreiben: 24 Byte je Punkt: pos i16x3+Region, nrm i8x3+AO, tan i8x3+Vorzeichen, uv u16x2, Wind u8x4
SC=4.0;vb=[];ib=[];rg={};base=io=0
for k,(v,t) in PARTS.items():
    a=np.zeros(len(v),dtype=[('p','<i2',3),('r','<i2'),('n','i1',4),('t','i1',4),('u','<u2',2),('w','u1',4)]);p=np.stack([v[:,0],v[:,2],-v[:,1]],-1);nr=np.stack([v[:,3],v[:,5],-v[:,4]],-1);tg=np.stack([v[:,6],v[:,8],-v[:,7]],-1);a['p']=np.round(p/SC*32767);a['r']=v[:,11];a['n'][:,:3]=np.round(nz_(nr)*127);a['n'][:,3]=np.round(v[:,12]*127);a['t'][:,:3]=np.round(nz_(tg)*127);a['t'][:,3]=np.round(SG.get(k,np.ones(len(v)))*127);a['u']=np.round(np.clip(v[:,9:11],0,1)*65535)
    H=p[:,1].max();a['w'][:,0]=np.round(255*np.clip(p[:,1]/H,0,1)**1.5*(v[:,11]!=2));a['w'][:,1]=255*((v[:,11]==0)|(v[:,11]==3));vb.append(a);ib.append(t.ravel()+base);rg[k]=[io,t.size,base,len(v)];base+=len(v);io+=t.size
vb=np.concatenate(vb);ib=np.concatenate(ib);h=json.dumps(dict(v=base,i=io,s=SC,r=rg),separators=(',',':')).encode();h+=b' '*((4-len(h)%4)%4);open(OUT+'natur.bin','wb').write(b'AKN1'+struct.pack('<I',len(h))+h+vb.tobytes()+ib.astype('<u2').tobytes())
im=Image.fromarray(np.round(np.clip(f,0,1)*255).astype(np.uint8),'RGBA');im.save(OUT+'natur_f.webp',quality=82,alpha_quality=80,method=5,exact=True);Image.fromarray(np.round(np.clip(n,0,1)*255).astype(np.uint8)).resize((1024,512)).save(OUT+'natur_n.webp',quality=85,method=5);im.convert('RGB').resize((1024,512)).save('/tmp/work/m.jpg')
for k in('gras','erde'):   # Böden: auf Mittelwert 0.5 normiert, die Farbe kommt aus der Landschaft
    q=np.asarray(Image.open(NAT+'boden_%s.png'%k).convert('RGB'),np.float32)/255;Image.fromarray(np.round(np.clip(q/q.mean((0,1))*.42,0,1)*255).astype(np.uint8)).save(OUT+'boden_%s.webp'%k,quality=80,method=5);print(k,q.mean((0,1)))
print(base,'Punkte',round(time.time()-T0,1),'s')
