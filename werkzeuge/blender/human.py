import os;WK=os.environ.get('WK','/tmp/work/');FR=os.environ.get('SEX')=='f'
import sys;sys.path.insert(0,'/tmp/work/bl')
import bpy,bmesh,mh,rend,numpy as np,pickle,time,json
from scipy.spatial import cKDTree
rng=np.random.default_rng(7);T0=time.time()
FACE=[('head/head-age-incr',.25),('chin/chin-bones-incr',.35),('cheek/l-cheek-bones-incr',.4),('cheek/r-cheek-bones-incr',.4),('nose/nose-curve-convex',.25),('expression/units/caucasian/mouth-corner-puller',.42),('mouth/mouth-lowerlip-volume-incr',.3),('mouth/mouth-upperlip-volume-incr',.3),('expression/units/caucasian/eye-left-opened-up',.25),('expression/units/caucasian/eye-right-opened-up',.25),('expression/units/caucasian/eyebrows-left-up',.25),('expression/units/caucasian/eyebrows-right-up',.25)]
import os
if FR:FACE=[('expression/units/caucasian/mouth-corner-puller',.32),('mouth/mouth-lowerlip-volume-incr',.45),('mouth/mouth-upperlip-volume-incr',.45),('mouth/mouth-scale-horiz-decr',.25),('chin/chin-width-decr',.45),('chin/chin-jaw-drop-decr',.3),('nose/nose-scale-horiz-decr',.45),('nose/nose-scale-vert-decr',.25),('nose/nose-hump-decr',.4),('expression/units/caucasian/eye-left-closure',.13),('expression/units/caucasian/eye-right-closure',.13),('cheek/l-cheek-volume-decr',.5),('cheek/r-cheek-volume-decr',.5),('cheek/l-cheek-bones-incr',.3),('cheek/r-cheek-bones-incr',.3),('head/head-scale-horiz-decr',.3),('head/head-age-decr',.3),('head/head-oval',.4)]
FACE=[(n,w) for n,w in FACE if os.path.exists(mh.D+'targets/'+n+'.target.gz')]
V,VT,F,FT,G,J=mh.male(FACE);B=mh.toB(V);rend.reset();sc=bpy.context.scene
J={k:mh.toB(v) for k,v in J.items()}
# ---- Gewichte auf 19 Spielknochen zusammenfassen
BN=['pelvis','spine','chest','neck','head','clav_l','clav_r','uarm_l','uarm_r','larm_l','larm_r','hand_l','hand_r','thigh_l','thigh_r','calf_l','calf_r','foot_l','foot_r']
W0=mh.weights();NB=13380;FW={k:np.zeros(NB) for k in W0};WB=np.zeros((NB,19))
def mp(n):
    s=n[-2:] if n[-2:] in('_l','_r') else '';b=n[:-2] if s else n
    r={'Root':'pelvis','pelvis':'pelvis','spine_01':'spine','spine_02':'spine','spine_03':'chest','neck_01':'neck','head':'head','clavicle':'clav','upperarm':'uarm','lowerarm':'larm','thigh':'thigh','calf':'calf','foot':'foot','ball':'foot'}.get(b,'hand');return BN.index(r+s)
for k,l in W0.items():
    for i,w in l:
        if i<NB:FW[k][i]=w;WB[i,mp(k)]+=w
WB/=np.maximum(WB.sum(1,keepdims=True),1e-6);B0=B.copy()
# ---- Finger zur lockeren Faust krümmen
def rot(ax,a):
    x,y,z=ax/np.linalg.norm(ax);c,s=np.cos(a),np.sin(a);K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]);return np.eye(3)+s*K+(1-c)*K@K
for sd in'lr':
    f=lambda k,j:J['joint-%s-finger-%d-%d'%(sd,k,j)];ax=f(2,1)-f(5,1);d=f(3,1)-J['joint-%s-hand'%sd];pn=np.cross(ax,d);pn/=np.linalg.norm(pn)
    tip=f(1,4)-f(3,1);pn*=np.sign(pn@tip) or 1
    for fi,nm in((2,'index'),(3,'middle'),(4,'ring'),(5,'pinky'),(1,'thumb')):
        M=np.eye(4);ms=[]
        for j in(1,2,3):
            p=f(fi,j);dr=f(fi,j+1)-p;a=np.cross(dr,pn);ang=(.75,1.0,.7)[j-1] if fi>1 else (.15,.35,.35)[j-1]
            R=rot(a,ang);t=np.eye(4);t[:3,:3]=R;t[:3,3]=p-R@p;M=M@t;ms.append((nm+'_0%d_%s'%(j,sd),M.copy()))
        X=B0[:NB];H=np.c_[X,np.ones(NB)]
        for n,m in ms:B[:NB]+=FW[n][:,None]*((H@m.T)[:,:3]-X)
# ---- Teile
def act(o):
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def sub(name,fn,groups=('body',)):
    f=[a for a,g in zip(F,G) if g in groups and fn(a)];ids=sorted({i for a in f for i in a});m={i:k for k,i in enumerate(ids)};return rend.mesh(name,B[ids],[[m[i] for i in a] for a in f]),np.array(ids)
hw=WB[:,BN.index('head')]+WB[:,BN.index('neck')]
mouth=set()  # Mundhöhle weglassen
cen=lambda a:B[a].mean(0)
from PIL import Image
_im=np.array(Image.open(mh.D+'textures/mpfb_inside-mouth.jpg').convert('L'));_mv=np.zeros(NB)
for a,t,g in zip(F,FT,G):
    if g=='body':
        for i,k in zip(a,t):u,v=VT[k];_mv[i]=_im[min(2047,int((1-v)*2047)),min(2047,int(u*2047))]/255
def inhead(a):
    c=cen(a)
    if hw[a].mean()<.02 and not(c[2]>.60 and abs(c[0])<.13):return False
    if c[2]<.575:return False
    if _mv[a].mean()>.75:return False
    return True
# Lippenspalt = Rand zwischen Gesicht und (weggelassener) Mundhöhle
_i=set();_a=set()
for a,g in zip(F,G):
    if g=='body':(_i if _mv[a].mean()>.75 else _a).update(a)
SEAM=np.array([B[i] for i in _i&_a if abs(B[i][0])<.05 and B[i][1]<-.09 and .735<B[i][2]<.775]);print('Spalt',len(SEAM),SEAM[:,0].max(),SEAM[:,2].min(),SEAM[:,2].max())
head,_=sub('head',inhead)
hl,_=sub('hands',lambda a:WB[a][:,[11,12]].sum(1).mean()>.25)
eyes,_=sub('eyes',lambda a:True,('helper-l-eye','helper-r-eye'))
def load(n):
    v,p=pickle.load(open(WK+'c_%s.pkl'%n,'rb'));return np.array(v),p
def filt(v,p,fn):
    p=[f for f in p if fn(v[f].mean(0))];ids=sorted({i for f in p for i in f});m={i:k for k,i in enumerate(ids)};return v[ids],[[m[i] for i in f] for f in p]
tv,tp=load('tunika');hv,hp=load('hose');sv,sp=load('stiefel')
if os.environ.get('KL'):sv,sp=filt(sv,sp,lambda c:c[2]<-.515)   # unter dem Kleid nur Schuhe
hv,hp=filt(hv,hp,lambda c:-.50<c[2]<-.02)
for sdx in(-1,1):   # Hose im Schaft und unter dem Saum schlanker
    q=np.sign(hv[:,0])==sdx;kn=J['joint-l-knee'].copy();an=J['joint-l-ankle'];up=J['joint-l-upper-leg'];kn=kn*[sdx,1,1];an=an*[sdx,1,1];up=up*[sdx,1,1]
    z=hv[:,2];t=np.clip((kn[2]-z)/(kn[2]-an[2]),0,1)[:,None];axl=kn+(an-kn)*t;t2=np.clip((up[2]-z)/(up[2]-kn[2]),0,1)[:,None];axu=up+(kn-up)*t2;ax=np.where((z<kn[2])[:,None],axl,axu)
    k=np.clip((-.40-z)/.04,0,1)*.42+(np.clip((z+.25)/.06,0,1)*.38 if FR else np.clip((z+.17)/.05,0,1)*.10);hv[q]=(hv+(ax-hv)*k[:,None]*[1,1,0])[q]
tun=rend.mesh('tunika',tv,tp);hos=rend.mesh('hose',hv,hp);sti=rend.mesh('stiefel',sv,sp)
# Gürtel
zb=.172;ang=np.linspace(0,2*np.pi,49)[:-1];band=[]
near=tv[(np.abs(tv[:,2]-zb)<.05)&(np.abs(tv[:,0])<.25)];na=np.arctan2(near[:,1]+.01,near[:,0]);nr=np.hypot(near[:,0],near[:,1]+.01)
rad=np.array([np.percentile(nr[np.abs((na-a+np.pi)%(2*np.pi)-np.pi)<.16],70) for a in ang]);rad=(np.roll(rad,1)+rad*2+np.roll(rad,-1))/4+.004
bv=[];bf=[]
for zi,(dz,dr) in enumerate([(-.024,-.004),(-.022,.003),(-.018,.005),(.018,.005),(.022,.003),(.024,-.004)]):
    for a,r in zip(ang,rad):bv.append([np.cos(a)*(r+dr),np.sin(a)*(r+dr)-.01,zb+dz])
for i in range(5):
    for k in range(48):bf.append([i*48+k,i*48+(k+1)%48,(i+1)*48+(k+1)%48,(i+1)*48+k])
belt=rend.mesh('guertel',bv,bf)
fr=rad[np.argmin(np.abs(ang-1.5*np.pi))]
bpy.ops.mesh.primitive_torus_add(major_segments=20,minor_segments=6,major_radius=.026,minor_radius=.0042,location=(0,-fr-.018,zb),rotation=(np.pi/2,0,0));bk=bpy.context.object;bk.name='schnalle';bk.scale=(1,1.05,1)
pv=.205;pa=1.5*np.pi+.95;pr=rad[np.argmin(np.abs(ang-pa))]
bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,location=(np.cos(pa)*(pr+.028),np.sin(pa)*(pr+.028)-.01,zb-.055),scale=(.045,.028,.052),rotation=(0,0,pa+np.pi/2));bt=bpy.context.object;bt.name='beutel'
for o in(bk,bt):
    act(o);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    for p in o.data.polygons:p.use_smooth=True
# ---- Haare: Strähnen-Karten, die am Schädel entlang wachsen
C=np.array([0,-.045,.80]);hs=B[[i for i in range(NB) if hw[i]>.6]];ht=cKDTree(hs)
co=np.array([v.co[:] for v in head.data.vertices]);nm=np.array([v.normal[:] for v in head.data.vertices])
def elev(p):
    d=p-C;az=np.degrees(np.arctan2(np.abs(d[...,0]),-d[...,1]));el=np.degrees(np.arctan2(d[...,2],np.hypot(d[...,0],d[...,1])));return az,el
def hairline(az):return np.interp(az,[0,25,45,62,80,95,110,125,150,180],[45,44,36,22,12,16,6,-24,-40,-43] if FR else [50,49,40,26,14,18,8,-22,-38,-41])
def tri_sample(o,fn,n):
    me=o.data;me.calc_loop_triangles();t=np.array([x.vertices[:] for x in me.loop_triangles]);c=co[t].mean(1);k=fn(c);t=t[k];a=np.linalg.norm(np.cross(co[t[:,1]]-co[t[:,0]],co[t[:,2]]-co[t[:,0]]),axis=1);i=rng.choice(len(t),n,p=a/a.sum());u=rng.random((n,2));m=u.sum(1)>1;u[m]=1-u[m];w=np.c_[1-u.sum(1),u];return (co[t[i]]*w[...,None]).sum(1),(nm[t[i]]*w[...,None]).sum(1)
cards={'V':[],'N':[],'UV':[],'F':[],'part':[]}
bk_=np.array([v.normal[:] for v in rend.mesh('kn',B[:NB],[a for a,g in zip(F,G) if g=='body']).data.vertices]);bt_=cKDTree(B[:NB]);bpy.data.objects.remove(bpy.data.objects['kn'])
def grow(P,N,flow,L,wd,seg,lift,part,grav=.35,strip=None,fk=.25,body=0):
    for p,n in zip(P,N):
        n=n/np.linalg.norm(n);f=flow(p,n);l=L(p)*(.8+.4*rng.random());d=f*(1-lift)+n*lift;d/=np.linalg.norm(d);q=p-n*.002;pts=[q]
        for s in range(seg):
            if body and s>0:o=(q-C)*[1,1,.25];o/=np.linalg.norm(o);d=d-o*max(0,d@o-.05);d/=np.linalg.norm(d)
            d=d+f*fk+np.array([0,0,-grav*.35]);d/=np.linalg.norm(d);q=q+d*l/seg;dist,ix=ht.query(q);o=(q-C);o/=np.linalg.norm(o);need=.0045+.006*min(1,(s+1)/seg*2)*lift*2
            r=np.linalg.norm(hs[ix]-C)
            if np.linalg.norm(q-C)<r+need:q=C+o*(r+need)
            if body:   # langes Haar liegt auf Nacken, Schultern und Rücken auf
                for _ in range(2):
                    ds,i4=bt_.query(q,k=4);nb=bk_[i4].mean(0);nb/=np.linalg.norm(nb);h_=(q-B[i4].mean(0))@nb;nd=body*(.6+.8*rng.random())+(.014 if q[2]<.66 else 0)
                    if h_<nd:q=q+nb*(nd-h_)
            pts.append(q)
        pts=np.array(pts)
        if body and (pts[:,2].max()>hs[:,2].max()+.011 or np.abs(pts[:,0]).max()>.17):continue
        w=wd*(.75+.5*rng.random());col=strip if strip is not None else rng.integers(0,8);fl=rng.random()<.5;b0=len(cards['V'])
        for s,q in enumerate(pts):
            tg=pts[min(s+1,seg)]-pts[max(s-1,0)];tg/=np.linalg.norm(tg)+1e-9;o=(q-C)/np.linalg.norm(q-C);sdv=np.cross(tg,o);sdv/=np.linalg.norm(sdv)+1e-9;k=w*(1 if s<seg else .55)/2
            for e in(-1,1):
                nn=o*.9+sdv*e*.45;cards['V'].append(q+sdv*e*k-o*.0022*(e*e)*(s>0));cards['N'].append(nn/np.linalg.norm(nn));cards['UV'].append([(col+(.04 if (e<0)!=fl else .96))/8,1-s/seg])
        for s in range(seg):a=b0+s*2;cards['F'].append([a,a+1,a+3,a+2]);cards['part'].append(part)
CR=np.array([.015,.045,.925])
def flowhair(p,n):
    d=p-CR;d=d-n*(d@n);d/=np.linalg.norm(d)+1e-6
    fr=np.clip((-p[1]-.06)/.08,0,1);sw=np.array([.75*np.sign(p[0]+.012),.25,-.05]);d=d*(1-fr*.85)+sw*fr*.85;d=d-n*(d@n);d+=rng.normal(0,.16,3);return d/(np.linalg.norm(d)+1e-6)
on=lambda c:(lambda a,e:e>hairline(a))(*elev(c))
P,N=tri_sample(head,lambda c:on(c)&(c[:,2]>.72),430)
if FR:   # schulterlang mit Scheitel
    def ff(p,n):
        s_=np.sign(p[0]+.012+rng.normal(0,.004));bk0=np.clip((p[1]+.03)/.07,0,1);d=np.array([s_*(.9-.78*bk0),.5-.2*bk0,-.35-.5*bk0]);d=d-n*(d@n);d+=rng.normal(0,.07,3);return d/np.linalg.norm(d)
    P,N=tri_sample(head,lambda c:on(c)&(c[:,2]>.745),620);grow(P,N,ff,lambda p:np.interp(p[2],[.74,.80,.87,.93],[.17,.215,.265,.30]),.024,9,.10,'haar',grav=1.15,fk=.10,body=.007)
    P,N=tri_sample(head,lambda c:on(c)&(np.abs(c[:,0]+.012)<.016)&(c[:,2]>.85),110);grow(P,N,ff,lambda p:.29,.026,9,.06,'haar',grav=1.15,fk=.10,body=.008)
    ea=elev(np.array(co));ids=np.where((np.abs(ea[1]-hairline(ea[0]))<4)&(co[:,2]>.77))[0];ids=rng.choice(ids,min(80,len(ids)),replace=False)
    grow(co[ids],nm[ids],ff,lambda p:np.interp(p[2],[.76,.80,.87,.93],[.16,.20,.25,.27]),.018,9,.14,'haar',grav=1.15,fk=.10,body=.006)
else:
  grow(P,N,flowhair,lambda p:np.interp(p[2],[.74,.80,.86,.93],[.022,.038,.058,.060]),.019,4,.17,'haar')
if not FR:
  e=elev(np.array(co));k=np.abs(e[1]-hairline(e[0]))<3.5;ids=np.where(k&(co[:,2]>.73))[0];ids=rng.choice(ids,min(90,len(ids)),replace=False)
  grow(co[ids],nm[ids],flowhair,lambda p:np.interp(p[2],[.74,.80,.86,.93],[.012,.022,.05,.055]),.015,3,.22,'haar')
# Brauen
ey=J['joint-l-eye'];
for sd in(-1,1):
    t=np.linspace(0,1,15);px=sd*(.016+t*.042);pz=ey[2]+.0225+np.sin(np.clip(t*1.25,0,1)*np.pi*.75)*.0055-t**3*.006
    for x,z in zip(px,pz):
        m=np.abs(co[:,0]-x)+np.abs(co[:,2]-z)*1.0+(co[:,1]>-.05)*9;i=np.argsort(m)[:4];y=co[i,1].mean();p=np.array([x,y-.0008,z]);n=nm[i].mean(0);b0=len(cards['V']);d=np.array([sd*.85,0,.38-abs(x)*9]);d/=np.linalg.norm(d);s2=np.cross(d,n);s2/=np.linalg.norm(s2)
        for a in(0,1):
            for e2 in(-1,1):cards['V'].append(p+d*(a-.4)*.0125+n*.0012+s2*e2*(.0027 if FR else .0042)*(1-.3*abs(x)/.058));cards['N'].append(n/np.linalg.norm(n));cards['UV'].append([(rng.integers(0,2)+(.1 if e2<0 else .9))/8,1-a])
        cards['F'].append([b0,b0+1,b0+3,b0+2]);cards['part'].append('braue')
# Bart
def beardmask(c):
    az,el=elev(c);z=c[:,2];x=np.abs(c[:,0]);lipz=.7645
    k=(z<np.interp(az,[0,20,35,60,85],[.737,.737,.752,.785,.835]))&(z>np.interp(az,[0,40,90],[.700,.708,.75]))&(c[:,1]<-.045)&(az<92)
    m=(np.abs(z-(lipz-x*.25))<.0050)&(x<.034)&(c[:,1]<-.10);return k|m
FY=co[(np.abs(co[:,0])<.02)&(np.abs(co[:,2]-.81)<.02),1].min();print('nase',FY)
if not FR:P,N=tri_sample(head,beardmask,620)
if not FR:grow(P,N,lambda p,n:np.array([np.sign(p[0])*1.1*(p[2]>.787),.04,-1.0])+rng.normal(0,.16,3),lambda p:.013 if p[2]>.787 else np.interp(p[2],[.72,.75,.83],[.024,.022,.010]),.0115,2,.13,'bart',grav=.3)
hc=np.array(cards['V']);print('Karten',len(cards['F']))
haar=rend.mesh('haar',hc,cards['F'])
# ---- vereinfachen, UV, Gewichte
def dec(o,n):
    act(o);bpy.ops.object.duplicate();l=bpy.context.object;l.name=o.name+'_low';m=l.modifiers.new('t','TRIANGULATE');bpy.ops.object.modifier_apply(modifier='t');k=n/len(l.data.polygons)
    if k<1:m=l.modifiers.new('d','DECIMATE');m.ratio=k;bpy.ops.object.modifier_apply(modifier='d')
    return l
#      Name: Dreiecke, UV-Rechteck, Farbbereich
PL={'head':(3400,(0,.5,.5,1)),'hands':(1100,(.5,.75,.75,1)),'eyes':(200,(.75,.875,.875,1)),'tunika':(3000,(0,0,.5,.5)),'hose':(900,(.5,.25,.75,.5)),'stiefel':(1100,(.5,.5,.75,.75)),'guertel':(400,(.75,.75,1,.875)),'schnalle':(200,(.875,.875,.9375,1)),'beutel':(220,(.9375,.875,1,1))}
HI={o.name:o for o in(head,hl,eyes,tun,hos,sti,belt,bk,bt)};LO={}
for n,(k,r) in PL.items():
    l=dec(HI[n],k);LO[n]=l;act(l)
    while l.data.uv_layers:l.data.uv_layers.remove(l.data.uv_layers[0])
    l.data.uv_layers.new(name='u')
    if n=='head':  # Seiten-/Frontprojektion: Gesicht ohne Naht
        me=l.data;uv=me.uv_layers[0].data
        for p in me.polygons:
            v=[me.vertices[i].co for i in p.vertices];a=[np.arctan2(x.x,-(x.y+.03)) for x in v]
            if max(a)-min(a)>np.pi:a=[q+2*np.pi if q<0 else q for q in a]
            for li,x,q in zip(p.loop_indices,v,a):
                rr=np.hypot(x.x,x.y+.03);s=np.sign(q)*(abs(q)/np.pi)**.72;t=(x.z-.575)/(.93-.575);uv[li].uv=(min(1,max(0,.5+s*.5)),min(1,max(0,t)))
    elif n=='eyes':
        me=l.data;uv=me.uv_layers[0].data
        for p in me.polygons:
            for li,i in zip(p.loop_indices,p.vertices):
                x=me.vertices[i].co;s=1 if x.x>0 else -1;e0=J['joint-l-eye']*[s,1,1];uv[li].uv=(.5+(x.x-e0[0])*30,.5+(x.z-e0[2])*30)
    elif n=='guertel':
        me=l.data;uv=me.uv_layers[0].data
        for p in me.polygons:
            v=[me.vertices[i].co for i in p.vertices];a=[np.arctan2(x.y+.01,x.x)/6.2832+.5 for x in v]
            if max(a)-min(a)>.5:a=[q+1 if q<.5 else q for q in a]
            for li,x,q in zip(p.loop_indices,v,a):uv[li].uv=(min(1,q),(x.z-zb+.024)/.048)
    else:
        bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.45,island_margin=.012);bpy.ops.object.mode_set(mode='OBJECT')
    uv=l.data.uv_layers[0].data;pad=.004
    for d in uv:u,v=d.uv;d.uv=(r[0]+pad+u*(r[2]-r[0]-2*pad),r[1]+pad+v*(r[3]-r[1]-2*pad))
bpy.context.view_layer.update()
pickle.dump(dict(J=J,BN=BN,cards={k:np.array(v) for k,v in cards.items()},B0=B0[:NB],B=B[:NB],WB=WB,ey=ey,zb=zb,hair=None,seam=SEAM),open(WK+'hum.pkl','wb'))
bm=bmesh.new();bm.from_mesh(tun.data);ed={}
for e in bm.edges:
    if e.is_boundary:
        a,b=e.verts;ed.setdefault(a.index,[]).append(b.index);ed.setdefault(b.index,[]).append(a.index)
bm.verts.ensure_lookup_table();seen=set();tr=[]
for s0 in ed:
    if s0 in seen:continue
    lp=[s0];seen.add(s0);c=s0
    while True:
        nx=[q for q in ed[c] if q not in seen]
        if not nx:break
        c=nx[0];seen.add(c);lp.append(c)
    if len(lp)<18:continue
    L=np.array([bm.verts[i].co[:] for i in lp]);NL=np.array([bm.verts[i].normal[:] for i in lp])
    for _ in range(25):L=L*.5+(np.roll(L,1,0)+np.roll(L,-1,0))*.25;NL=NL*.5+(np.roll(NL,1,0)+np.roll(NL,-1,0))*.25
    d=np.r_[0,np.cumsum(np.linalg.norm(np.roll(L,-1,0)-L,axis=1))];n=int(np.clip(d[-1]/.02,24,64));t=np.linspace(0,d[-1],n+1);LL=np.r_[L,L[:1]];NN=np.r_[NL,NL[:1]]
    p=np.stack([np.interp(t,d,LL[:,k]) for k in range(3)],-1);nn=np.stack([np.interp(t,d,NN[:,k]) for k in range(3)],-1);nn/=np.linalg.norm(nn,axis=1,keepdims=True)
    tg=np.gradient(p,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True);iw=np.cross(tg,nn);cn=np.array([bm.verts[i].co[:] for i in lp]).mean(0);
    inner=np.array([bm.verts[bm.verts[i].link_edges[0].other_vert(bm.verts[i]).index].co[:] for i in lp]).mean(0)
    vv=np.array([v.co[:] for v in bm.verts]);kd=cKDTree(vv);s1=kd.query(p+iw*.012)[0].mean();s2=kd.query(p-iw*.012)[0].mean();iw=iw if s1<s2 else -iw
    w=.020;tr.append((p,nn,iw,w,t/ .04))
bm.free();print('Borten',len(tr),[len(x[0]) for x in tr]);pickle.dump(tr,open(WK+'borten.pkl','wb'))
bpy.ops.wm.save_as_mainfile(filepath=WK+'hum.blend');print({n:len(l.data.polygons) for n,l in LO.items()},round(time.time()-T0),'s')
