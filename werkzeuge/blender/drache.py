# Drache: Körper als Abstandsfeld (Muskelformen), Schuppen als Relief, Flügel mit Fingerknochen. Aufruf: drache.py netz|farbe|normal|ao|export
import sys;sys.path.insert(0,'/tmp/work/bl')
exec(open('/tmp/work/bl/export.py').read())
import bmesh,rend,time,os
T0=time.time();A=sys.argv[1];WK='/tmp/work/dr/';os.makedirs(WK,exist_ok=True);RES=2048
a3=lambda *v:np.array(v,float);nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9);S=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def ell(P,c,r):q=(P-a3(*c))/a3(*r);k=np.linalg.norm(q,axis=-1);return (k-1)*min(r)
def rc(P,a,b,r1,r2,fx=1,fy=1):
    s=a3(fx,fy,1);a,b=a3(*a),a3(*b);p=(P-a)/s;d=(b-a)/s;t=np.clip((p@d)/(d@d),0,1);return (np.linalg.norm(p-t[...,None]*d,axis=-1)-(r1+(r2-r1)*t))*min(fx,fy,1)
def sm(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def U(l,k):
    d=l[0]
    for x in l[1:]:d=sm(d,x,k)
    return d
# Rückgrat von der Schwanzspitze bis zum Kopf (y hoch, +z vorn) mit Dicke
SPL=np.array([[0,.34,-3.05,.020],[0,.24,-2.60,.055],[0,.25,-2.10,.098],[0,.42,-1.60,.145],[0,.64,-1.15,.200],[0,.80,-.75,.262],[0,.84,-.35,.305],[0,.85,.05,.345],[0,.93,.42,.330],[0,1.13,.76,.255],[0,1.37,.95,.205],[0,1.58,1.03,.178],[0,1.74,1.12,.150],[0,1.77,1.20,.12]])
HC=np.array([0,1.72,1.12]);HK=1.30;HS=lambda *p:HC+(np.array(p,float)-HC)*HK   # Kopf vergrößert
from scipy.interpolate import CubicSpline
_t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(SPL[:,:3],axis=0),axis=1))];CS=CubicSpline(_t,SPL);UM=_t[-1];us=np.linspace(0,UM,260);sp=CS(us);tan=nz(np.gradient(sp[:,:3],axis=0));dor=np.stack([0*us,tan[:,2],-tan[:,1]],-1)   # dor = Rückenseite
kS=cKDTree(sp[:,1:3]);JU=lambda i:_t[i]
SH=(.150,1.02,.30)
def legs(P):
    g={}
    g['fu']=U([ell(P,(.245,.80,.37),(.140,.245,.200)),rc(P,(.285,.66,.36),(.330,.47,.20),.135,.092)],.06)
    g['fl']=U([rc(P,(.330,.48,.20),(.312,.17,.37),.100,.064),ell(P,(.335,.40,.24),(.086,.12,.092)),ell(P,(.300,.078,.41),(.088,.062,.105))]+[U([rc(P,(.300+x*.6,.070,.44),(.300+x*1.35,.062,.50+z),.044,.040),rc(P,(.300+x*1.35,.062,.50+z),(.300+x*1.75,.026,.565+z),.038,.026)],.012) for x,z in((-.055,.0),(0,.025),(.055,.0))]+[rc(P,(.30,.06,.38),(.335,.03,.30),.03,.02)],.022)
    g['hu']=U([ell(P,(.215,.78,-.52),(.165,.270,.265)),rc(P,(.275,.66,-.46),(.335,.47,-.28),.170,.105)],.07)
    g['hl']=U([rc(P,(.335,.48,-.28),(.305,.25,-.60),.118,.060),ell(P,(.330,.40,-.38),(.090,.12,.11)),rc(P,(.305,.25,-.60),(.300,.08,-.47),.064,.056),ell(P,(.300,.078,-.42),(.092,.062,.110))]+[U([rc(P,(.300+x*.6,.070,-.39),(.300+x*1.35,.062,-.32+z),.046,.042),rc(P,(.300+x*1.35,.062,-.32+z),(.300+x*1.75,.026,-.25+z),.039,.027)],.012) for x,z in((-.058,.0),(0,.028),(.058,.0))]+[rc(P,(.30,.06,-.45),(.33,.03,-.54),.03,.02)],.022)
    return g
def trunk(P):
    d,i=kS.query(P[...,1:3]);e=[]
    idx=np.linspace(0,259,34).astype(int);r=[]
    for a,b in zip(idx[:-1],idx[1:]):
        w=1.0-.10*S(2.2,2.9,(us[a]));r.append(rc(P,sp[a,:3],sp[b,:3],sp[a,3],sp[b,3],.92 if us[a]<JU(8) else .86))
    t=np.minimum.reduce(r);t=sm(t,ell(P,(0,.73,.34),(.24,.33,.38)),.10)   # Brustkiel
    return sm(t,ell(P,(.12,1.00,.26),(.13,.13,.22)),.08)   # Flügelschulter
def skull(P):
    P=HC+(P-HC)/HK;return _skull(P)*HK
def jawf(P):
    P=HC+(P-HC)/HK;return _jawf(P)*HK
def _skull(P):
    h=U([ell(P,(0,1.775,1.20),(.108,.092,.145)),rc(P,(0,1.765,1.26),(0,1.722,1.56),.080,.054,1.12,.86),ell(P,(.068,1.735,1.20),(.058,.060,.10)),rc(P,(.030,1.80,1.30),(.022,1.765,1.54),.026,.019)],.035)
    so=ell(P,(.098,1.792,1.298),(.034,.021,.036));h=-sm(-h,so,.012)
    h=sm(h,rc(P,(.045,1.815,1.40),(.100,1.835,1.20),.012,.030),.040)              # Brauenwulst
    h=sm(h,rc(P,(.104,1.755,1.30),(.118,1.758,1.13),.018,.028),.02)                 # Jochbein
    h=sm(h,ell(P,(.034,1.772,1.575),(.022,.018,.030)),.014);h=-sm(-h,ell(P,(.043,1.778,1.592),(.010,.008,.013)),.006)   # Nüstern
    pl=(P[...,1]-(1.690+(P[...,2]-1.1)*-.03));k=np.where(P[...,2]>1.13,1,0);return np.where(k>0,-sm(-h,pl,.010),h)   # Gaumen flach
def _jawf(P):
    j=U([rc(P,(.0,1.655,1.16),(0,1.640,1.52),.060,.040,1.2,.62),rc(P,(.074,1.68,1.15),(.030,1.648,1.50),.026,.018)],.03);pl=-(P[...,1]-1.668);return -sm(-j,-(P[...,1]-(1.672+(P[...,2]-1.1)*-.03)),.006)
def full(P0):
    P=P0.copy();P[...,0]=np.abs(P[...,0]);g=legs(P);d=trunk(P);d=sm(d,sm(g['fu'],g['fl'],.03),.055);d=sm(d,sm(g['hu'],g['hl'],.03),.065);return sm(d,skull(P),.05)
def march(f,lo,hi,st):
    lo,hi=a3(*lo),a3(*hi);n=((hi-lo)/st).astype(int);ax=[lo[i]+np.arange(n[i])*st for i in range(3)];D=np.empty(n,np.float32)
    # grob vorprüfen, nur nahe Blöcke fein rechnen
    B=16
    for i in range(0,n[0],B):
        for k in range(0,n[2],B*2):
            for j in range(0,n[1],B*2):
                x,y,z=ax[0][i:i+B],ax[1][j:j+2*B],ax[2][k:k+2*B];c=np.array([[x.mean(),y.mean(),z.mean()]]);r=np.linalg.norm([np.ptp(x),np.ptp(y),np.ptp(z)])/2;v=f(c)[0]
                if abs(v)>r*2.2+.12:D[i:i+B,j:j+2*B,k:k+2*B]=v
                else:D[i:i+B,j:j+2*B,k:k+2*B]=f(np.stack(np.meshgrid(x,y,z,indexing='ij'),-1))
    from skimage.measure import marching_cubes
    V,F,_,_=marching_cubes(D,0,spacing=(st,)*3);return V+lo,F[:,::-1]
zup=lambda v:np.stack([v[:,0],-v[:,2],v[:,1]],-1)
if A=='netz':
    V,F=march(full,(-.50,-.01,-3.12),(.50,2.02,1.80),.0125);n1=len(V)
    # Kopf feiner: eigenes Netz ab Halsansatz lohnt nicht, dafür Unterkiefer extra
    V2,F2=march(lambda p:jawf(np.concatenate([np.abs(p[...,:1]),p[...,1:]],-1)),(-.17,1.48,1.0),(.17,1.76,1.76),.009)
    rend.reset();obs=[]
    for nme,v,f,k in(('leib',V,F,8200),('kiefer',V2,F2,700)):
        o=rend.mesh(nme,zup(v),f);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
        for p in o.data.polygons:p.use_smooth=True
        bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.duplicate();l=bpy.context.object;l.name=nme+'_low'
        if nme=='leib':   # Kopf behält mehr Dreiecke
            vg=l.vertex_groups.new(name='k');w=.25+.75*S(1.0,1.25,v[:,2])*S(1.5,1.65,v[:,1]);[vg.add([i],float(1-x),'REPLACE') for i,x in enumerate(w)]
        m=l.modifiers.new('d','DECIMATE');m.ratio=k/len(f)
        if nme=='leib':m.vertex_group='k';m.vertex_group_factor=.6
        bpy.ops.object.modifier_apply(modifier='d');l.data.uv_layers.new(name='u');bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.35,island_margin=.004);bpy.ops.object.mode_set(mode='OBJECT')
        r=(0,.25,1,1) if nme=='leib' else (.75,.125,1,.25)
        for d in l.data.uv_layers[0].data:u,q=d.uv;d.uv=(r[0]+.002+u*(r[2]-r[0]-.004),r[1]+.002+q*(r[3]-r[1]-.004))
        print(nme,len(v),len(l.data.polygons),round(time.time()-T0,1))
        # Farbe und Reliefhöhe je Punkt
        V0=HC+(v-HC)/HK;X,Y,Z=v.T;aX=np.abs(X);N=np.array([q.normal[:] for q in o.data.vertices]);N=np.stack([N[:,0],N[:,2],-N[:,1]],-1);_,i=kS.query(v[:,1:3]);u=us[i];ven=((v-sp[i,:3])*-dor[i]).sum(1)/np.maximum(sp[i,3],.03);wd=aX/np.maximum(sp[i,3],.03);P=np.c_[aX,v[:,1:]];lg=legs(P);tr=trunk(P);ld=np.minimum.reduce(list(lg.values()));isl=S(.0,.05,tr-ld)
        rng=np.random.default_rng(1);wob=.05*np.sin(u*23+np.sin(X*31))+.04*np.sin(u*51+X*40)
        hd=S(1.10,1.20,V0[:,2])*(Y>1.45)
        bel=S(.30,.55,ven-.35*wd+wob*.4)*(1-isl)*(1-hd) if nme=='leib' else S(.0,-.6,N[:,1])*.7
        dk=a3(.050,.022,.020);md=a3(.27,.040,.028);li=a3(.42,.095,.045);be=a3(.50,.29,.145)
        c=np.tile(md,(len(v),1))
        def mx(to,k):
            global c;c=c+(a3(*to)-c)*np.clip(k,0,1)[:,None]
        mx(dk,S(-.15,-.85,ven+wob*2)*(1-isl)*(1-hd)*.95);mx(li,S(.0,.45,ven+wob)*(1-isl)*(1-hd)*.45);mx(be,bel)
        mx(dk,isl*S(.34,.10,Y)*.75);mx(dk,isl*(N[:,1]>.3)*.25);mx(dk,(np.sin(u*9+wob*8)>.45)*(1-bel)*(1-isl)*(1-hd)*.30)
        Yb,Zb,Xb=Y,Z,aX;aX=np.abs(V0[:,0]);Y=V0[:,1];Z=V0[:,2]
        mx(dk,hd*S(1.77,1.83,Y+wob*.1)*.8);mx(be,hd*S(1.725,1.695,Y)*.5)
        mouth=((N[:,1]<-.55)*(Z>1.15)*(Y<1.70)*(Y>1.62) if nme=='leib' else (N[:,1]>.6)*(Y>1.655)*(aX<.075));mx((.30,.055,.05),mouth*1.)
        mx((.035,.02,.018),hd*np.exp(-((aX-.100)/.03)**2-((Y-1.792)/.024)**2-((Z-1.298)/.042)**2)*1.3)
        Y,Z,aX=Yb,Zb,Xb
        c*=(1+rng.normal(0,.03,len(v)))[:,None]
        sc_=np.stack([bel,np.mod(u/.085,1),hd+S(1.2,2.0,0*u)*0+S(1.0,.2,u)*.6+isl*S(.3,.1,Y)*.6],-1)
        for an,val in(('vc',c),('rl',sc_)):a=o.data.color_attributes.new(an,'FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[val,np.ones(len(v))].astype(np.float32).ravel())
        m=bpy.data.materials.new(nme);m.use_nodes=True;o.data.materials.append(m);t=m.node_tree;L=t.links.new;nw=t.nodes.new;b=t.nodes['Principled BSDF']
        def math_(op,x,y=None,z=None):
            n=nw('ShaderNodeMath');n.operation=op
            for i,q in enumerate((x,y,z)):
                if q is None:continue
                if isinstance(q,(int,float)):n.inputs[i].default_value=q
                else:L(q,n.inputs[i])
            return n.outputs[0]
        tc=nw('ShaderNodeTexCoord').outputs['Object'];at=nw('ShaderNodeAttribute');at.attribute_name='vc';ar=nw('ShaderNodeAttribute');ar.attribute_name='rl';se=nw('ShaderNodeSeparateColor');L(ar.outputs['Color'],se.inputs[0])
        def cells(s):
            o_=[]
            for f_ in('DISTANCE_TO_EDGE','F1'):
                n=nw('ShaderNodeTexVoronoi');n.feature=f_;n.inputs['Scale'].default_value=s;L(tc,n.inputs['Vector']);o_.append(n)
            e=math_('SMOOTH_MIN',math_('MULTIPLY',o_[0].outputs['Distance'],5.),1.,.3);h=math_('ADD',math_('MULTIPLY',e,.7),math_('MULTIPLY',math_('SUBTRACT',1.,o_[1].outputs['Distance']),.5));return h,o_[1].outputs['Color'],e
        H1,C1,E1=cells(33.);H2,C2,E2=cells(62.);fk=math_('MINIMUM',math_('MAXIMUM',se.outputs[2],0.),1.);mxf=lambda a,b_,f_:math_('ADD',math_('MULTIPLY',a,math_('SUBTRACT',1.,f_)),math_('MULTIPLY',b_,f_))
        hs_=mxf(H1,math_('MULTIPLY',H2,.6),fk);saw=se.outputs[1];pl=math_('MULTIPLY',math_('MULTIPLY',math_('SMOOTH_MIN',math_('MULTIPLY',saw,6.),1.,.3),math_('SUBTRACT',1.25,math_('MULTIPLY',saw,.55))),1.5)
        nse=nw('ShaderNodeTexNoise');nse.inputs['Scale'].default_value=130;nse.inputs['Detail'].default_value=5;L(tc,nse.inputs['Vector'])
        ht=math_('ADD',mxf(hs_,pl,se.outputs[0]),math_('MULTIPLY',nse.outputs[0],.22));bp=nw('ShaderNodeBump');bp.inputs['Strength'].default_value=1.;bp.inputs['Distance'].default_value=.009;L(ht,bp.inputs['Height']);L(bp.outputs[0],b.inputs['Normal'])
        ed=mxf(mxf(E1,E2,fk),math_('SMOOTH_MIN',math_('MULTIPLY',saw,7.),1.,.3),se.outputs[0]);sr=nw('ShaderNodeSeparateColor');L(C1,sr.inputs[0]);va=math_('ADD',math_('MULTIPLY',sr.outputs[0],.30),.80)
        k=math_('MULTIPLY',mxf(va,1.,se.outputs[0]),math_('ADD',math_('MULTIPLY',ed,.50),.50));vm=nw('ShaderNodeVectorMath');vm.operation='SCALE';L(at.outputs['Color'],vm.inputs[0]);L(k,vm.inputs['Scale']);L(vm.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.5
    bpy.ops.wm.save_as_mainfile(filepath=WK+'dr.blend')
    if len(sys.argv)>2:
        for l in('leib_low','kiefer_low'):bpy.data.objects[l].hide_render=True
        rend.shot(WK+'p1.jpg',(0,.6,.95),8.0,az=55,el=8,res=(1100,700),lens=55,samples=16);rend.shot(WK+'p2.jpg',(0,-1.35,1.68),2.0,az=50,el=6,res=(800,600),lens=60,samples=16)
    print(round(time.time()-T0,1),'s')
elif A in('farbe','normal','ao'):
    bpy.ops.wm.open_mainfile(filepath=WK+'dr.blend');sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples={'farbe':4,'normal':4,'ao':24}[A];sc.cycles.use_denoising=False;R=RES if A!='ao' else 1024
    img=bpy.data.images.new('b',R,R);img.colorspace_settings.name='sRGB' if A=='farbe' else 'Non-Color';sc.render.bake.use_pass_direct=sc.render.bake.use_pass_indirect=False;cl=True
    if A=='ao':
        for n in('leib_low','kiefer_low'):bpy.data.objects[n].hide_render=True
    for n in('leib','kiefer'):
        lo,hi=bpy.data.objects[n+'_low'],bpy.data.objects[n];lo.hide_render=False;lo.data.materials.clear();m=bpy.data.materials.new('t');m.use_nodes=True;lo.data.materials.append(m);t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=img;m.node_tree.nodes.active=t
        bpy.ops.object.select_all(action='DESELECT');hi.select_set(True);lo.select_set(True);bpy.context.view_layer.objects.active=lo;c=.014 if n=='leib' else .006
        bpy.ops.object.bake(type={'farbe':'DIFFUSE','normal':'NORMAL','ao':'AO'}[A],use_selected_to_active=True,cage_extrusion=c,max_ray_distance=c*2.6,use_clear=cl,margin=8);cl=False;lo.hide_render=True
    img.filepath_raw=WK+A+'.png';img.file_format='PNG';img.save();print(A,round(time.time()-T0,1),'s')
else:exec(open('/tmp/work/bl/drache_export.py').read())
