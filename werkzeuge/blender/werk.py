# Gemeinsamer Ablauf für Kreaturen: Formfunktion -> Netz -> Farbe und Relief backen -> Knochen -> modelle/<name>.bin
# Benutzt von riese.py und flieger.py. Koordinaten: x links/rechts (spiegelgleich), y oben, +z vorn.
import sys;sys.path.insert(0,'/tmp/work/bl')
exec(open('/tmp/work/bl/tier.py').read().split('def toes')[0])
A3=lambda *v:np.array(v,float)
S=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def ch(P,pts,rs,fx=1,fz=1,k=.01):return U([rc(P,pts[i],pts[i+1],rs[i],rs[i+1],fx,fz) for i in range(len(pts)-1)],k)
def zup(v):return np.stack([v[:,0],-v[:,2],v[:,1]],-1)
def sym(f):return lambda P:f(np.concatenate([np.abs(P[...,:1]),P[...,1:]],-1))
class Farbe:   # malt auf die Punkte des feinen Netzes
    def __init__(s,V,N,g):
        s.V,s.N,s.g=V,N,g;s.X,s.Y,s.Z=V.T;s.aX=np.abs(s.X);k=list(g);s.gi=np.array(k)[np.stack([g[q] for q in k],1).argmin(1)];s.c=np.zeros((len(V),3));X,Y,Z=s.X,s.Y,s.Z
        s.no=np.sin(X*31+3*np.sin(Z*13+Y*7))*np.sin(Y*27+2*np.sin(X*19))*np.sin(Z*29+Y*11);s.no2=np.sin(X*9+2*np.sin(Z*5))*np.sin(Y*8+2*np.sin(X*6+Z*7))
    def is_(s,*k):return np.isin(s.gi,k)*1.
    def mx(s,to,k):
        if np.isscalar(to):to=(to,to*.97,to*.92)
        s.c+=(np.array(to,float)-s.c)*np.clip(np.broadcast_to(k,len(s.V)),0,1)[:,None]
    def spot(s,p,r):return np.exp(-((s.aX-p[0])/r[0])**2-((s.Y-p[1])/r[1])**2-((s.Z-p[2])/r[2])**2)
def bau(NAME,groups0,sdf0,box,st,tris,malen,relief,bones,joints,maul=None,extra=None,reg=lambda p,G:3,fell=None,auge=(200,150,50),pupille='rund',tau=.02,gewicht=None,zelle=None,hart=False,zunge=(120,30,34),scale=2.4,tex=1024,gelenk=None,durch=None):   # gelenk: x von Ellbogen und Handgelenk der Flügel (eigene Knochenliste)
    groups=sym(groups0);sdf=lambda P:sdf0(groups(P));lo,hi=np.array(box[0],float),np.array(box[1],float);n=((hi-lo)/st).astype(int);ax=[lo[i]+np.arange(n[i])*st for i in range(3)];D=np.empty(n,np.float32)
    for i in range(0,n[0],8):D[i:i+8]=sdf(np.stack(np.meshgrid(ax[0][i:i+8],ax[1],ax[2],indexing='ij'),-1).astype(np.float32))
    V,F,_,_=marching_cubes(D,0,spacing=(st,)*3);V=V+lo;F=F[:,::-1];print('netz',len(F),round(time.time()-T0,1))
    rend.reset();o=rend.mesh('fein',zup(V),F);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
    for p in o.data.polygons:p.use_smooth=True
    bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.duplicate();l=bpy.context.object;m=l.modifiers.new('d','DECIMATE');m.ratio=tris/len(F);bpy.ops.object.modifier_apply(modifier='d')
    if maul:   # Maulspalte: Höhe y, Mundwinkel z
        bm=bmesh.new();bm.from_mesh(l.data)
        for co,no in(((0,0,maul[0]),(0,0,1)),((0,-maul[1],0),(0,1,0))):
            fs=[f for f in bm.faces if max(-v.co.y for v in f.verts)>maul[1]-.03 and abs(sum(v.co.z for v in f.verts)/len(f.verts)-maul[0])<.35 and max(abs(v.co.x) for v in f.verts)<maul[2]];gm=set(fs)|{e for f in fs for e in f.edges}|{v for f in fs for v in f.verts};bmesh.ops.bisect_plane(bm,geom=list(gm),dist=.0008,plane_co=co,plane_no=no)
        bmesh.ops.triangulate(bm,faces=bm.faces);bm.to_mesh(l.data);bm.free()
    l.data.uv_layers.new(name='u');bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.4,island_margin=.004);bpy.ops.object.mode_set(mode='OBJECT')
    for d in l.data.uv_layers[0].data:u,v=d.uv;d.uv=(u*.99+.005,.125+v*.87)
    nr=np.array([v.normal[:] for v in o.data.vertices]);f_=Farbe(V,np.stack([nr[:,0],nr[:,2],-nr[:,1]],-1),groups(V));malen(f_);rng=np.random.default_rng(1);c=np.clip(f_.c,.01,1)*(1+rng.normal(0,.035,len(V)))[:,None]*(1+.10*f_.no)[:,None]
    a=o.data.color_attributes.new('vc','FLOAT_COLOR','POINT');lin=np.where(c<=.04045,c/12.92,((np.clip(c,0,1)+.055)/1.055)**2.4);a.data.foreach_set('color',np.c_[lin,np.ones(len(c))].astype(np.float32).ravel())
    m=bpy.data.materials.new('f');m.use_nodes=True;nt=m.node_tree;N_=nt.nodes;lk=nt.links.new;bs=N_['Principled BSDF'];q=N_.new('ShaderNodeAttribute');q.attribute_name='vc';co=N_.new('ShaderNodeTexCoord');SC,hg,dk,rau=relief
    vo=N_.new('ShaderNodeTexVoronoi');vo.feature='DISTANCE_TO_EDGE';vo.inputs['Scale'].default_value=SC;lk(co.outputs['Object'],vo.inputs['Vector']);rp=N_.new('ShaderNodeMapRange');rp.inputs['From Max'].default_value=.28;rp.interpolation_type='SMOOTHSTEP';lk(vo.outputs['Distance'],rp.inputs['Value'])
    no=N_.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=SC*(3.2 if hart else 1.6);no.inputs['Detail'].default_value=9;lk(co.outputs['Object'],no.inputs['Vector']);ad=N_.new('ShaderNodeMath');ad.operation='MULTIPLY_ADD';ad.inputs[1].default_value=rau;lk(no.outputs['Fac'],ad.inputs[0]);lk(rp.outputs['Result'],ad.inputs[2])
    bu=N_.new('ShaderNodeBump');bu.inputs['Distance'].default_value=hg;bu.inputs['Strength'].default_value=1.;lk(ad.outputs[0],bu.inputs['Height']);lk(bu.outputs['Normal'],bs.inputs['Normal'])
    mr=N_.new('ShaderNodeMapRange');mr.inputs['To Min'].default_value=1-dk;lk(rp.outputs['Result'],mr.inputs['Value']);vm=N_.new('ShaderNodeVectorMath');vm.operation='SCALE';lk(q.outputs['Color'],vm.inputs[0]);lk(mr.outputs['Result'],vm.inputs['Scale']);lk(vm.outputs[0],bs.inputs['Base Color']);o.data.materials.clear();o.data.materials.append(m)
    def bake(kind,name,sam,cage=.016):
        sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=sam;img=bpy.data.images.new(name,tex,tex,float_buffer=kind!='DIFFUSE');img.colorspace_settings.name='sRGB' if kind=='DIFFUSE' else 'Non-Color'
        l.data.materials.clear();m=bpy.data.materials.new('t');m.use_nodes=True;l.data.materials.append(m);t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=img;m.node_tree.nodes.active=t
        sc.render.bake.use_pass_direct=sc.render.bake.use_pass_indirect=False;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);l.select_set(True);bpy.context.view_layer.objects.active=l
        bpy.ops.object.bake(type=kind,use_selected_to_active=True,cage_extrusion=cage,max_ray_distance=cage*2.5,margin=8);return np.array(img.pixels).reshape(tex,tex,4)[::-1,:,:3]*255
    f=bake('DIFFUSE','f',1);ao=bake('AO','a',16)[...,0]/255;nm=bake('NORMAL','n',4);f=f*(.42+.58*ao)[...,None];print('gebacken',round(time.time()-T0,1))
    # Farbfelder unten im Bild: 0 Auge, 1 dunkles Horn, 2 helles Horn/Zahn, 3 Maul, 4 eigenes Feld (zelle)
    f[896:]=0;nm[896:]=(128,128,255);yy,xx=np.mgrid[0:128,0:128];x=(xx-63.5)/64;y=(yy-63.5)/64;r=np.hypot(x,y);an=np.arctan2(y,x)
    ir=np.stack([np.full_like(r,q) for q in auge],-1)*(.72+.28*np.sin(an*29+2*np.sin(an*7)))[...,None]*np.where(r>.62,.35,1)[...,None]
    if pupille:ir[(r<.28) if pupille=='rund' else np.abs(x)<.13*np.sqrt(np.clip(1-(y/.62)**2,0,1))]=6
    ir[r>.80]=[20,14,10];ir[np.hypot(x+.22,y+.26)<.11]=245;gr=.62+.38*(yy/127.)[...,None];f[896:,:128]=ir;f[896:,128:256]=(34,28,25);f[896:,256:384]=np.array([214,200,168])*gr;f[896:,384:512]=np.array(zunge)
    if zelle is not None:f[896:,512:640]=zelle(xx,yy)
    if durch is not None:nm[896:,512:640,2]=durch(xx,yy)*255   # Deckkraft für Bereich 4
    Image.fromarray(np.clip(f,0,255).astype(np.uint8)).save(OUT+NAME+'_f.webp',quality=86,method=6);Image.fromarray(np.clip(nm+.5,0,255).astype(np.uint8)).save(OUT+NAME+'_n.webp',quality=90,method=6)
    # Knochen
    vi,p,nn,tg,uv2,T=split(l);p=yup(p);nn=yup(nn);tg=np.c_[yup(tg[:,:3]),tg[:,3]];JV=np.zeros(len(p),bool)
    if maul:
        ct=p[T].mean(1);jt=(ct[:,1]<maul[0])&(ct[:,1]>maul[0]-.35)&(ct[:,2]>maul[1])&(np.abs(ct[:,0])<maul[2]);jv=np.unique(T[jt]);sh=np.intersect1d(jv,np.unique(T[~jt]));sh=sh[(p[sh,2]>maul[1]-.002)&(np.abs(p[sh,1]-maul[0])<.004)];mp=np.arange(len(p));mp[sh]=len(p)+np.arange(len(sh));T[jt]=mp[T[jt]];p,nn,tg,uv2=[np.r_[q,q[sh]] for q in(p,nn,tg,uv2)];JV=np.zeros(len(p),bool);JV[np.unique(T[jt])]=True
    G=groups(p);kk=list(G);GM=np.stack([G[k] for k in kk],1);G1=np.array(kk)[GM.argmin(1)];side=(p[:,0]<0).astype(int);w=np.exp(-(GM-GM.min(1,keepdims=True))/tau)
    if hart:w=(GM==GM.min(1,keepdims=True))*1.
    if gewicht:w=gewicht(w,kk,p,GM)
    if maul:ij,ih=kk.index('jaw'),kk.index('head');tot=w[:,ij]+w[:,ih];jl=np.where(p[:,2]>maul[1]+.001,JV,(p[:,1]<maul[0])*S(maul[1]-.10,maul[1],p[:,2])*(G1=='jaw'))*1.;w[:,ij]=tot*jl;w[:,ih]=tot*(1-jl)
    w/=w.sum(1,keepdims=True);W=np.zeros((len(p),19));ko=lambda k:k
    for i,k in enumerate(kk):
        b=k if k in bones or k+'l' in bones else {'rock':'hips'}.get(k,'body')
        if b in bones:W[:,bones.index(b)]+=w[:,i]
        else:
            for s,c_ in((0,'l'),(1,'r')):W[:,bones.index(b+c_)]+=w[:,i]*(side==s)
    BF=['body']+[a+s for a in('w1','w2','w3') for s in'lr'];WB=[];HB=[];EB=[];U2=np.c_[uv2[:,0],1-uv2[:,1]]
    class X:pass
    X=X();X.sdf=sdf;X.groups=groups;X.rng=rng
    def gegen(b):return b[:-1]+'r' if b[-1]=='l' and b[:-1]+'r' in bones else b
    def rohr(c,rr,bone,cell=1,sides=7,rg=7,mir=True,flat=1,ur=(6,115),vr=(902,112),nor=None):   # Rohr entlang der Punkte c
        c=np.asarray(c,float);n_=len(c);d=np.gradient(c,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True);ref=A3(0,.2,1) if abs(d[0][2])<.9 else A3(0,1,.1);q=np.cross(d,ref);q=q if nor is None else np.asarray(nor,float);q/=np.linalg.norm(q,axis=1,keepdims=True);b=np.cross(d,q);vs=[];ns=[];us=[];ts=[]
        for i in range(n_):
            for k in range(sides+1):a=k/sides*2*np.pi;vs.append(c[i]+(q[i]*np.cos(a)*flat+b[i]*np.sin(a))*rr[i]);e=q[i]*np.cos(a)+b[i]*np.sin(a)*flat;ns.append(e/np.linalg.norm(e));us.append([(cell*128+ur[0]+k/sides*ur[1])/1024,(vr[0]+i/(n_-1)*vr[1])/1024])
        for i in range(n_-1):
            for k in range(sides):a=i*(sides+1)+k;g_=a+sides+1;ts+=[[a,g_,a+1],[a+1,g_,g_+1]]
        for s in((1,-1) if mir else (1,)):HB.append([np.array(vs)*[s,1,1],np.array(ns)*[s,1,1],np.c_[np.tile([0,1.,0],(len(vs),1)),np.ones(len(vs))],np.array(us),np.full(len(vs),rg),gegen(bone) if s<0 else bone,np.array(ts)[:,::s]])
    def horn(p0,d0,d1,ln_,r,bone,cell=1,seg=6,sides=6,**k):
        t=np.linspace(0,1,seg+1);d=np.array(d0,float)*(1-t[:,None])+np.array(d1,float)*t[:,None];d/=np.linalg.norm(d,axis=1,keepdims=True);rohr(np.array(p0,float)+np.r_[[[0,0,0]],np.cumsum((d[1:]+d[:-1])/2*ln_/seg,axis=0)],r*np.maximum(1-t**1.5,.03),bone,cell,sides,**k)
    def ball(cn,r,dirv,bone='head',sg=12,rg_=7,cell=0,rg=5,mir=True,sc=(1,1,1),ziel=None):
        for s in((1,-1) if mir else (1,)):
            d=np.array(dirv,float)*[s,1,1];d/=np.linalg.norm(d);sx=np.cross([0,1,0],d);sx/=np.linalg.norm(sx);up=np.cross(d,sx);vs=[];us=[];ts=[]
            for a in range(rg_+1):
                th=a/rg_*np.pi*.62
                for b in range(sg):ph=b/sg*2*np.pi;vs.append(d*np.cos(th)+(sx*np.cos(ph)+up*np.sin(ph))*np.sin(th));us.append([(cell*128+64+np.cos(ph)*60*min(1,th/1.25))/1024,(960-np.sin(ph)*60*min(1,th/1.25))/1024])
            for a in range(rg_):
                for b in range(sg):i=a*sg+b;k=a*sg+(b+1)%sg;ts+=[[i,i+sg,k],[k,i+sg,k+sg]]
            vs=np.array(vs);(EB if rg==5 else HB).append([np.array(cn)*[s,1,1]+vs*r*np.array(sc),vs,np.c_[vs*0+sx,np.ones(len(vs))],np.array(us),np.full(len(vs),rg),gegen(bone) if s<0 else bone,np.array(ts)])
    def flgew(x):   # Gewichte im Flügel nach Abstand von der Körpermitte
        x=np.asarray(x,float);e,h=gelenk;a=S(e-.06,e+.06,x);b=S(h-.07,h+.07,x);return np.stack([1-a,a*(1-b),a*b,0*x],-1)
    def fluegel(P,uv,N=None,rg=3,x=None,beide=True):   # Fläche P[a,b,3]; x: Ansatzpunkt für die Gewichte (Federn bleiben starr)
        P=np.asarray(P,float);a,b=P.shape[:2];N_=np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1)) if N is None else N;N_=N_/(np.linalg.norm(N_,axis=-1,keepdims=True)+1e-12);N_=N_*np.sign(N_[...,1:2].mean()+1e-9);v=P.reshape(-1,3);n0=len(v);ts=[]
        for i in range(a-1):
            for k in range(b-1):q=i*b+k;ts+=[[q,q+b,q+1],[q+1,q+b,q+b+1]]
        ts=np.array(ts);ts=np.concatenate([ts,ts[:,::-1]]) if beide else ts;w=flgew(np.full(n0,x) if x is not None else v[:,0])
        for s in(1,-1):WB.append([v*[s,1,1],N_.reshape(-1,3)*[s,1,1],np.tile([s*1.,0,0,1],(n0,1)),np.asarray(uv,float).reshape(-1,2),np.full(n0,rg),np.tile([1,3,5,0] if s>0 else [2,4,6,0],(n0,1)),w,ts[:,::s]])
    def feder(p0,d,ln_,br,rg=3,x=None,hang=.10,up=(0,1,0),bone=None,mir=True,seg=5):   # eine Feder: gewölbtes Blatt mit Spitze, Textur aus Feld 4
        d=A3(*d);d/=np.linalg.norm(d);q=np.cross(A3(*up),d);q/=np.linalg.norm(q);u=np.cross(d,q);t=np.linspace(0,1,seg+1);bw=np.interp(t,[0,.12,.55,.85,1],[.35,.80,1,.72,.10])*br/2;P=np.zeros((seg+1,3,3));uv=np.zeros((seg+1,3,2))
        for i in range(seg+1):
            c=A3(*p0)+d*ln_*t[i]-u*hang*ln_*t[i]**2
            for k in(0,1,2):P[i,k]=c+q*bw[i]*(k-1)-u*abs(k-1)*bw[i]*.22;uv[i,k]=((512+6+58*k)/1024,(900+120*t[i])/1024)
        if bone is None:fluegel(P,uv,rg=rg,x=x if x is not None else p0[0])
        else:
            n0=(seg+1)*3;ts=[];N=np.tile(u,(n0,1))
            for i in range(seg):
                for k in(0,1):g_=i*3+k;ts+=[[g_,g_+3,g_+1],[g_+1,g_+3,g_+4]]
            ts=np.array(ts);ts=np.concatenate([ts,ts[:,::-1]])
            for s in((1,-1) if mir else (1,)):HB.append([P.reshape(-1,3)*[s,1,1],N*[s,1,1],np.c_[np.tile(d*[s,1,1],(n0,1)),np.ones(n0)],uv.reshape(-1,2),np.full(n0,rg),gegen(bone) if s<0 else bone,ts[:,::s]])
    def armrohr(c,rr,cell=4,rg=3,sides=6):   # Flügelarm und Finger
        k=len(HB);rohr(c,rr,bones[0],cell,sides,rg,mir=False);h=HB.pop();v,n_=h[0],h[1];n0=len(v);w=flgew(v[:,0])
        for s in(1,-1):WB.append([v*[s,1,1],n_*[s,1,1],h[2],h[3],h[4],np.tile([1,3,5,0] if s>0 else [2,4,6,0],(n0,1)),w,h[6][:,::s]])
    def surf(p0,d,mx=.8):
        p0=A3(*p0);d=A3(*d);d/=np.linalg.norm(d);a,b=0.,mx
        for _ in range(22):
            m_=(a+b)/2
            if sdf((p0+d*m_)[None])[0]<0:a=m_
            else:b=m_
        return p0+d*a
    def rand(y,z,mx=.3):   # halbe Breite in Höhe y
        xs=np.linspace(0,mx,240);v=sdf(np.stack([xs,0*xs+y,0*xs+z],-1));k=np.where(v>0)[0];return xs[max(k[0]-1,0)] if len(k) else mx
    def zaehne(z0,z1,n_,ln_,gross=(1,),bone=('head','jaw'),cell=2):
        for up in(1,0):
            for i,z in enumerate(np.linspace(z0,z1,n_)+(0 if up else (z1-z0)/n_*.5)):
                e=rand(maul[0]+(.008 if up else -.008),z)
                if e>.004:sg=-1 if up else 1;l_=ln_*(1.6 if i%4 in gross else .75+.4*rng.random());horn((max(.004,e-.007),maul[0]-sg*.006,z),(.18,sg,0),(0,sg,-.2),l_,ln_*.24,bone[0 if up else 1],cell,seg=3,sides=4)
    X.rohr,X.horn,X.ball,X.surf,X.rand,X.zaehne,X.fluegel,X.feder,X.armrohr=rohr,horn,ball,surf,rand,zaehne,fluegel,feder,armrohr
    if maul:
        zz=np.linspace(maul[1]-.01,maul[3],10);es=[rand(maul[0],z,maul[2]) if sdf(A3(0,maul[0],z)[None])[0]<0 else .001 for z in zz]
        for bn,sg in(('head',1),('jaw',-1)):
            vs=[];us=[];ts=[]
            for a,(z,e) in enumerate(zip(zz,es)):
                for b in range(5):u=b/4*2-1;vs.append((u*e*.985,maul[0]+sg*.16*e*(1-u*u)-(0 if sg>0 else -.10*e*np.exp(-(u/.45)**2)*(a>1)),z));us.append(((398+b*25)/1024,(910+a*9)/1024))
            for a in range(9):
                for b in range(4):i=a*5+b;q=[[i,i+5,i+1],[i+1,i+5,i+6]];ts+=q+[t[::-1] for t in q]
            n0=len(vs);HB.append([np.array(vs),np.tile([0,-sg*1.,0],(n0,1)),np.tile([1,0,0,1.],(n0,1)),np.array(us),np.full(n0,6),bn,np.array(ts)])
    if extra:extra(X)
    R=np.broadcast_to(reg(p,G1),len(p)).astype(int);tan=tg;ln=np.zeros(len(p))
    if fell:   # fell(p,G1,nn) -> Länge, Kämmrichtung
        ln,cb=fell(p,G1);cb=np.array(cb,float);cb-=nn*(cb*nn).sum(1,keepdims=True);cb/=np.linalg.norm(cb,axis=1,keepdims=True)+1e-9;tan=np.c_[cb,np.ones(len(p))]
    j,w4=top4(W);parts=[('leib0',p,nn,tan,U2,R,j,w4,T)]
    for nme,src in(('horn0',HB),('auge0',EB)):
        if not src:continue
        b=0;ts=[];J=[]
        for h in src:ts.append(h[6]+b);b+=len(h[0]);J.append(np.tile([bones.index(h[5]),0,0,0],(len(h[0]),1)))
        w1=np.zeros((b,4));w1[:,0]=1;parts.append((nme,)+tuple(np.concatenate([h[k] for h in src]) for k in range(5))+(np.concatenate(J),w1,np.concatenate(ts)))
    if WB:
        of=np.cumsum([0]+[len(h[0]) for h in WB]);ts=[h[7]+o_ for h,o_ in zip(WB,of)]
        parts.append(('horn1',)+tuple(np.concatenate([h[k] for h in WB]) for k in range(7))+(np.concatenate(ts),))
    path=OUT+NAME+'.bin';pack(path,parts,bones,dict(j=joints,l=[bones]+([BF] if WB else [])),scale)
    if fell:b=bytearray(open(path,'rb').read());hl=struct.unpack('<I',b[4:8])[0];v=np.frombuffer(b,np.int8,offset=8+hl)[:len(ln)*28].copy().reshape(-1,28);v[:,11]=np.clip(np.round(ln/.1*127),0,127);b[8+hl:8+hl+len(ln)*28]=v.tobytes();open(path,'wb').write(b)
    print(NAME,round(time.time()-T0,1),'s')
