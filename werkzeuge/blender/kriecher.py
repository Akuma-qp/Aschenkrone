# Tiere mit Panzer oder Schuppen: kriecher.py <spinne|skorpion|echse|basilisk|krokodil|schlange>
import sys;sys.path.insert(0,'/tmp/work/bl')
exec(open('/tmp/work/bl/tier.py').read().split('def toes')[0])
A3=lambda *v:np.array(v,float)
def ch(P,pts,rs,fx=1,fz=1,k=.01):return U([rc(P,pts[i],pts[i+1],rs[i],rs[i+1],fx,fz) for i in range(len(pts)-1)],k)
def foot(P,x,z,a,n,ln,r,spread):   # Zehen, die in Laufrichtung a auffächern
    l=[ell(P,(x,r*1.1,z),(r*1.7,r*1.1,r*1.9))]
    for i in range(n):b=a+(i/(n-1)*2-1)*spread;L=ln*(1-.25*abs(i/(n-1)*2-1.2));l.append(rc(P,(x,r*1.0,z),(x+np.sin(b)*L,r*.5,z+np.cos(b)*L),r*.72,r*.36))
    return U(l,r*.45)
LEG=[]
if NAME=='spinne':
    for zh,yw,f in((.27,56,1.08),(.17,20,.92),(.06,-18,.90),(-.05,-54,1.14)):
        a=np.radians(yw);d=A3(np.cos(a),0,np.sin(a));h=A3(.12,.34,zh);LEG.append([h+d*q+A3(0,y,0) for q,y in((.0,0),(.40*f,.36),(.80*f,.03),(1.10*f,-.325))])
elif NAME=='skorpion':
    for zh,yw,f in((.26,34,.88),(.14,6,.92),(.02,-20,1.0),(-.10,-46,1.14)):
        a=np.radians(yw);d=A3(np.cos(a),0,np.sin(a));h=A3(.12,.17,zh);LEG.append([h+d*q+A3(0,y,0) for q,y in((.0,0),(.28*f,.17),(.50*f,.02),(.68*f,-.158))])
TS=[A3(0,.21,-.44),A3(0,.26,-.66),A3(0,.43,-.85),A3(0,.66,-.90),A3(0,.87,-.80),A3(0,.99,-.60)]
def groups0(P):
    g={}
    if NAME=='spinne':
        g['body']=U([ell(P,(0,.365,.12),(.185,.115,.215)),ell(P,(0,.41,.27),(.115,.095,.12))],.05);g['abd']=U([ell(P,(0,.44,-.42),(.265,.245,.345)),ell(P,(0,.36,-.10),(.055,.05,.10)),ell(P,(0,.36,-.76),(.045,.04,.07))],.05)
        g['fang']=rc(P,(.058,.36,.355),(.062,.215,.425),.060,.045);g['palp']=ch(P,[(.105,.32,.33),(.19,.40,.50),(.175,.20,.66)],[.034,.034,.026])
        for i,L in enumerate(LEG):g['a%d'%i]=rc(P,L[0],L[1],.060,.046);g['b%d'%i]=rc(P,L[1],L[2],.048,.031);g['c%d'%i]=rc(P,L[2],L[3],.031,.012)
    elif NAME=='skorpion':
        g['body']=U([ell(P,(0,.205,.22),(.185,.095,.23)),ell(P,(0,.215,.34),(.12,.075,.12))]+[ell(P,(0,.205+.012*np.sin(i/6*3.14),.08-.082*i),(.222-.0135*i,.108-.006*i,.066)) for i in range(7)],.012)
        for i in range(5):a,b=TS[i],TS[i+1];d=(b-a);g['s%d'%i]=U([rc(P,a+d*.16,a+d*.80,.062-.004*i,.070-.005*i,1.08)],.01)
        g['s5']=ell(P,(0,1.005,-.485),(.062,.060,.105))
        g['pa']=rc(P,(.12,.19,.37),(.33,.25,.52),.042,.050);g['pb']=rc(P,(.33,.25,.53),(.27,.225,.80),.052,.058);g['pc']=U([ell(P,(.262,.205,.955),(.088,.070,.145)),rc(P,(.300,.205,1.04),(.262,.200,1.30),.040,.010)],.03);g['pd']=ch(P,[(.205,.205,1.03),(.190,.205,1.16),(.232,.200,1.285)],[.034,.026,.009])
        for i,L in enumerate(LEG):g['a%d'%i]=rc(P,L[0],L[1],.036,.032);g['b%d'%i]=ch(P,L[1:],[.032,.022,.009])
    elif NAME in('echse','basilisk'):
        q=1.22 if NAME=='basilisk' else 1.
        g['body']=U([ell(P,(0,.31,.12),(.165*q,.130*q,.32)),ell(P,(0,.29,.32),(.135*q,.105*q,.14))],.08);g['hips']=ell(P,(0,.30,-.29),(.140*q,.118*q,.27));g['neck']=rc(P,(0,.33,.36),(0,.425,.62),.110*q,.082*q)
        if NAME=='echse':h=U([ell(P,(0,.445,.70),(.080,.060,.105)),rc(P,(0,.440,.76),(0,.415,.935),.056,.036,1.12),ell(P,(.045,.482,.745),(.030,.022,.050))],.03);g['jaw']=U([rc(P,(0,.392,.69),(0,.388,.915),.052,.031,1.12)],.01)
        else:h=U([ell(P,(0,.465,.72),(.118,.085,.125)),rc(P,(0,.450,.79),(0,.420,.965),.078,.052,1.15),ell(P,(.075,.525,.765),(.036,.026,.075))],.035);g['jaw']=U([rc(P,(0,.385,.70),(0,.378,.945),.070,.044,1.15),ell(P,(.07,.41,.68),(.05,.06,.09))],.03)
        e=(.0705,.470,.762) if NAME=='echse' else (.103,.494,.802);h=-sm(-h,ell(P,e,(.013,.013,.016)),.006);g['head']=h
        g['fu']=rc(P,(.11*q,.29,.30),(.31*q,.27,.25),.062*q,.046*q);g['fl']=rc(P,(.31*q,.27,.25),(.335*q,.055,.34),.044*q,.029*q);g['hu']=rc(P,(.10*q,.29,-.36),(.32*q,.29,-.28),.078*q,.054*q);g['hl']=rc(P,(.32*q,.29,-.28),(.345*q,.055,-.42),.050*q,.031*q)
        g['fl']=sm(g['fl'],foot(P,.340*q,.355,.25,5,.155,.026*q,.75),.02);g['hl']=sm(g['hl'],foot(P,.350*q,-.40,.35,5,.175,.027*q,.70),.02)
        t=[(0,.285,-.50),(0,.180,-.86),(0,.095,-1.22),(0,.055,-1.60),(0,.032,-2.02)];r=np.array([.098,.070,.047,.029,.007])*q
        for i in range(4):g['t%d'%(i+1)]=rc(P,t[i],t[i+1],r[i],r[i+1],.92)
    elif NAME=='krokodil':
        g['body']=U([ell(P,(0,.245,.10),(.215,.125,.38)),ell(P,(0,.235,.36),(.165,.105,.16))],.08);g['hips']=ell(P,(0,.240,-.33),(.185,.118,.28));g['neck']=rc(P,(0,.245,.42),(0,.255,.62),.128,.100,1.15)
        h=U([ell(P,(0,.262,.72),(.125,.062,.13)),rc(P,(0,.248,.82),(0,.236,1.20),.062,.040,1.42),ell(P,(0,.240,1.225),(.066,.040,.052)),ell(P,(.062,.318,.775),(.032,.030,.050)),ell(P,(.022,.276,1.245),(.020,.016,.022))],.03);g['jaw']=U([rc(P,(0,.178,.70),(0,.182,1.20),.070,.034,1.45),ell(P,(.09,.20,.68),(.05,.06,.09))],.03);g['head']=-sm(-h,ell(P,(.086,.326,.792),(.013,.013,.018)),.005)
        g['fu']=rc(P,(.15,.22,.32),(.33,.20,.27),.060,.046);g['fl']=sm(rc(P,(.33,.20,.27),(.36,.05,.35),.045,.034),foot(P,.36,.36,.3,5,.13,.027,.75),.02);g['hu']=rc(P,(.13,.23,-.38),(.34,.22,-.31),.082,.058);g['hl']=sm(rc(P,(.34,.22,-.31),(.37,.05,-.45),.052,.036),foot(P,.37,-.43,.4,4,.16,.030,.65),.02)
        t=[(0,.235,-.55),(0,.190,-.90),(0,.150,-1.25),(0,.115,-1.58),(0,.090,-1.95)];r=[.118,.098,.078,.056,.012]
        for i in range(4):g['t%d'%(i+1)]=rc(P,t[i],t[i+1],r[i],r[i+1],.92-.16*i)
    else:
        z=np.clip((P[...,2]+2.08)/2.42,0,1);r=np.interp(z,[0,.06,.2,.45,.7,.9,1],[.004,.020,.052,.092,.100,.078,.056]);d=np.hypot(P[...,0],(P[...,1]-r*.92)/.92)-r;d=np.maximum(d*.9,np.maximum(P[...,2]-.36,-2.09-P[...,2]))
        g['body']=d;h=U([ell(P,(0,.078,.44),(.094,.050,.10)),rc(P,(0,.076,.50),(0,.068,.625),.052,.034,1.25),ell(P,(.062,.092,.47),(.034,.030,.062))],.03);g['head']=-sm(-h,ell(P,(.073,.098,.530),(.011,.012,.015)),.005);g['jaw']=rc(P,(0,.036,.41),(0,.038,.605),.042,.026,1.6)
    return g
LG=NAME in('spinne','skorpion');ST=dict(spinne=.0095,skorpion=.0075,echse=.0074,basilisk=.0074,krokodil=.0078,schlange=.0072)[NAME]
def groups(P0):P=P0.copy();P[...,0]=np.abs(P[...,0]);return groups0(P)
def sdf(P):
    g=groups(P)
    if NAME=='spinne':
        d=sm(g['body'],g['abd'],.02);d=sm(d,sm(g['fang'],g['palp'],.004),.012)
        for i in range(4):d=sm(d,sm(sm(g['a%d'%i],g['b%d'%i],.010),g['c%d'%i],.008),.022)
        return d
    if NAME=='skorpion':
        d=g['body'];t=U([g['s%d'%i] for i in range(6)],.012);p=U([g['pa'],g['pb'],g['pc']],.010);d=sm(sm(d,t,.012),p,.015);d=np.minimum(d,g['pd'])
        for i in range(4):d=sm(d,sm(g['a%d'%i],g['b%d'%i],.008),.014)
        return d
    if NAME=='schlange':return sm(sm(g['body'],g['head'],.05),g['jaw'],.018)
    d=U([g['body'],g['hips'],g['neck']],.08);d=sm(d,sm(g['head'],g['jaw'],.012),.05);d=sm(d,sm(g['fu'],g['fl'],.025),.05);d=sm(d,sm(g['hu'],g['hl'],.025),.055);return sm(d,U([g['t%d'%i] for i in range(1,5)],.04),.06)
BX=dict(spinne=((-1.30,-.012,-1.10),(1.30,.80,1.30)),skorpion=((-.96,-.012,-1.02),(.96,1.12,1.34)),echse=((-.52,-.012,-2.06),(.52,.56,1.0)),basilisk=((-.64,-.012,-2.08),(.64,.62,1.06)),krokodil=((-.56,-.012,-2.0),(.56,.42,1.32)),schlange=((-.16,-.012,-2.1),(.16,.22,.70)))[NAME]
st=ST;lo=np.array(BX[0]);hi=np.array(BX[1]);n=((hi-lo)/st).astype(int);ax=[lo[i]+np.arange(n[i])*st for i in range(3)];D=np.empty(n,np.float32);h2=n[0]
for i in range(0,n[0],8):D[i:i+8]=sdf(np.stack(np.meshgrid(ax[0][i:i+8],ax[1],ax[2],indexing='ij'),-1).astype(np.float32))
V,F,_,_=marching_cubes(D,0,spacing=(st,)*3);V=V+lo;F=F[:,::-1];print('netz',len(F),round(time.time()-T0,1))
def zup(v):return np.stack([v[:,0],-v[:,2],v[:,1]],-1)
rend.reset();o=rend.mesh('tier',zup(V),F);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
for p in o.data.polygons:p.use_smooth=True
bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.duplicate();l=bpy.context.object;l.name='low';m=l.modifiers.new('d','DECIMATE');m.ratio=dict(spinne=7600,skorpion=8200,schlange=2600).get(NAME,6800)/len(F);bpy.ops.object.modifier_apply(modifier='d')
MJ=dict(echse=(.4035,.72),basilisk=(.4035,.72),krokodil=(.2065,.72),schlange=(.0545,.45)).get(NAME)   # Maulspalte: Höhe und Mundwinkel
if MJ:
    bm=bmesh.new();bm.from_mesh(l.data);fs=[f for f in bm.faces if max(-v.co.y for v in f.verts)>MJ[1]-.03];gm_=set(fs)|{e for f in fs for e in f.edges}|{v for f in fs for v in f.verts}
    bmesh.ops.bisect_plane(bm,geom=list(gm_),dist=.0008,plane_co=(0,0,MJ[0]),plane_no=(0,0,1));fs=[f for f in bm.faces if max(-v.co.y for v in f.verts)>MJ[1]-.03];gm_=set(fs)|{e for f in fs for e in f.edges}|{v for f in fs for v in f.verts}
    bmesh.ops.bisect_plane(bm,geom=list(gm_),dist=.0008,plane_co=(0,-MJ[1],0),plane_no=(0,1,0));bmesh.ops.triangulate(bm,faces=bm.faces);bm.to_mesh(l.data);bm.free()
if NAME=='schlange':   # Querschnitte, damit sich der Körper rund biegt
    bm=bmesh.new();bm.from_mesh(l.data)
    for z in np.arange(-1.96,.34,.14):bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.002,plane_co=(0,-z,0),plane_no=(0,1,0))
    bmesh.ops.triangulate(bm,faces=bm.faces);bm.to_mesh(l.data);bm.free()
l.data.uv_layers.new(name='u');bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.4,island_margin=.004);bpy.ops.object.mode_set(mode='OBJECT')
for d in l.data.uv_layers[0].data:u,v=d.uv;d.uv=(u*.99+.005,.125+v*.87)
# ---- Farbe: hell und neutral gemalt, die Artfarbe kommt im Spiel dazu
nr=np.array([v.normal[:] for v in o.data.vertices]);N=np.stack([nr[:,0],nr[:,2],-nr[:,1]],-1);X,Y,Z=V.T;aX=np.abs(X);g=groups(V);gm=np.stack(list(g.values()),1);gi=np.array(list(g))[gm.argmin(1)];rng=np.random.default_rng(1)
S=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1));is_=lambda *k:np.isin(gi,k)*1.;one=np.ones(len(V));c=np.zeros((len(V),3));G_=lambda v:(v,v*.97,v*.92)
def mx(to,k):
    global c;c=c+(np.array(to,float)-c)*np.clip(k,0,1)[:,None]
def spot(x,y,z,sx,sy,sz):return np.exp(-((aX-x)/sx)**2-((Y-y)/sy)**2-((Z-z)/sz)**2)
wob=np.sin(Z*38+np.sin(X*31)*2)*.012+np.sin(Z*17+X*23)*.012;nz_=np.sin(X*61+3*np.sin(Z*23))*np.sin(Z*53+2*np.sin(X*37))*np.sin(Y*47+Z*11)
if NAME=='spinne':
    mx(G_(.40),one);ab=is_('abd');mx(G_(.24),ab);fol=S(.15,.10,aX+.035*np.sin(Z*34)+.10*np.abs(Z+.42))*S(.40,.50,Y)*ab;mx((.62,.50,.36),fol*.75);mx(G_(.12),ab*np.exp(-((aX-(.13+.03*np.sin(Z*34)-.08*np.abs(Z+.42)))/.016)**2)*S(.42,.52,Y)*.9);mx((.10,.08,.07),ab*np.exp(-(X/.010)**2)*S(.5,.6,Y)*.7)
    mx(G_(.22),is_('body')*.8);an=np.arctan2(X,Z-.06);mx((.60,.50,.38),is_('body')*np.clip(np.sin(an*8),0,1)*S(.43,.47,Y)*.45);mx((.10,.08,.07),is_('fang')*.8)
    for i,L in enumerate(LEG):
        for a_,b_,k_ in((L[0],L[1],'a%d'%i),(L[1],L[2],'b%d'%i),(L[2],L[3],'c%d'%i)):
            d=b_-a_;t=((np.c_[aX,Y,Z]-a_)@d)/(d@d);mx(G_(.17),is_(k_)*(S(.62,.80,t)+S(.22,.05,t)*(k_[0]!='a')));mx((.66,.52,.36),is_(k_)*np.exp(-((t-.36)/.13)**2)*.55)
elif NAME=='skorpion':
    mx(G_(.42),one);mx(G_(.30),is_('body')*S(.24,.30,Y)*.8);seg=np.abs(((.08-Z)/.082+.5)%1-.5);mx((.66,.56,.42),is_('body')*(Z<.10)*S(.40,.5,seg)*.8);mx(G_(.18),is_('body')*(Z>.12)*S(.27,.30,Y+wob)*.6);mx((.60,.50,.38),is_('body')*S(.15,.11,Y));mx((.64,.54,.42),is_('a0','a1','a2','a3')*.55);mx((.70,.60,.46),is_('b0','b1','b2','b3')*.7)
    mx(G_(.22),is_('pc','pd')*S(1.02,1.14,Z)*.9);mx(G_(.34),is_('pa','pb','pc')*.5);mx(G_(.24),is_('s4','s5')*.7)
    for i in range(5):d=TS[i+1]-TS[i];t=((V-TS[i])@d)/(d@d);mx(G_(.17),is_('s%d'%i)*S(.86,.97,t)*.7)
elif NAME=='schlange':
    r=np.interp(np.clip((Z+2.08)/2.42,0,1),[0,.06,.2,.45,.7,.9,1],[.004,.020,.052,.092,.100,.078,.056]);up=(Y-r*.92)/(r*.92+1e-6);an=np.arctan2(aX,up*r)/3.14;tr=np.abs((Z/.17)%1-.5)*2;mx((.56,.50,.40),one);kd=S(.10,-.04,an-.30*(1-tr)+wob);mx((.24,.19,.14),kd);mx((.40,.31,.22),S(.02,-.10,an-.30*(1-tr)+.02)*.8);mx((.22,.17,.13),np.exp(-((an-.52)/.06)**2-((tr-1)/.40)**2)*.8);mx((.80,.75,.64),S(.68,.80,an));hh=(Z>.36)*1.
    mx((.44,.38,.29),hh*S(.05,.09,Y)*.9);mx((.18,.14,.11),hh*np.exp(-((Y-(.088+(Z-.53)*.10))/.010)**2)*(Z<.55)*.9);mx((.18,.14,.11),hh*np.exp(-((aX-(.52-Z)*.5)/.012)**2)*(Y>.10)*.8);mx((.10,.05,.05),hh*np.exp(-((Y-.0545)/.0035)**2)*(aX>.02)*.95)
else:
    kr=NAME=='krokodil';mx((.40,.37,.31) if kr else (.46,.42,.34),one);bz=np.interp(Z,[-2,-1.2,-.5,0,.4,.7],[.05,.11,.27,.27,.30,.42]);hd=is_('head','jaw')
    mx((.27,.24,.20),S(.0,.10,Y-bz+wob)*(1-hd)*.7);mx((.76,.70,.56),S(-.03,-.09,Y-bz+wob*.7)*is_('body','hips','neck','t1','t2')*.85);band=S(.35,.8,np.sin(Z*(15 if kr else 24)+1.6*np.sin(aX*13)));mx((.19,.16,.13),band*S(-.04,.06,Y-bz+wob)*(1-hd)*(.65 if kr else .6))
    if not kr:mx((.70,.62,.46),S(.55,.8,nz_*1.6)*S(-.02,.06,Y-bz)*(1-hd)*.55);mx((.22,.18,.15),is_('fl','hl')*.35)
    j0={'echse':.4035,'basilisk':.4035,'krokodil':.2065}[NAME];mx((.78,.72,.60),is_('jaw')*S(j0,j0-.02,Y)*.8);mx((.09,.035,.035),hd*np.exp(-((Y-j0)/.0062)**2)*(Z>.70+(.04 if kr else .02)))
    ey={'echse':(.0705,.470,.762),'basilisk':(.103,.494,.802),'krokodil':(.086,.326,.792)}[NAME];mx((.10,.08,.07),hd*spot(*ey,.024,.022,.030)*1.1);mx((.16,.13,.11),hd*np.exp(-((Y-(ey[1]-.02+(ey[2]-Z)*.12))/.012)**2)*(Z<ey[2])*(aX>.04)*.7)
c=np.clip(c,.01,1);c*=(1+rng.normal(0,.035,len(V)))[:,None]*(1+.10*nz_)[:,None]
a=o.data.color_attributes.new('vc','FLOAT_COLOR','POINT');lin=np.where(c<=.04045,c/12.92,((np.clip(c,0,1)+.055)/1.055)**2.4);a.data.foreach_set('color',np.c_[lin,np.ones(len(c))].astype(np.float32).ravel())
m=bpy.data.materials.new('f');m.use_nodes=True;nt=m.node_tree;nn_=nt.nodes;lk=nt.links.new;bs=nn_['Principled BSDF'];q=nn_.new('ShaderNodeAttribute');q.attribute_name='vc';co=nn_.new('ShaderNodeTexCoord')
SC,hg,dk=dict(spinne=(70,.004,.25),skorpion=(60,.0010,.05),echse=(52,.010,.45),basilisk=(38,.014,.5),krokodil=(26,.016,.45),schlange=(62,.006,.35))[NAME]
vo=nn_.new('ShaderNodeTexVoronoi');vo.feature='DISTANCE_TO_EDGE';vo.inputs['Scale'].default_value=SC;lk(co.outputs['Object'],vo.inputs['Vector']);rp=nn_.new('ShaderNodeMapRange');rp.inputs['From Max'].default_value=.28;rp.interpolation_type='SMOOTHSTEP';lk(vo.outputs['Distance'],rp.inputs['Value'])
no=nn_.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=SC*2.2;no.inputs['Detail'].default_value=5;lk(co.outputs['Object'],no.inputs['Vector']);ad=nn_.new('ShaderNodeMath');ad.operation='MULTIPLY_ADD';ad.inputs[1].default_value=.45 if not LG else 1.2;lk(no.outputs['Fac'],ad.inputs[0]);lk(rp.outputs['Result'],ad.inputs[2])
bu=nn_.new('ShaderNodeBump');bu.inputs['Distance'].default_value=hg;bu.inputs['Strength'].default_value=1.;lk(ad.outputs[0],bu.inputs['Height']);lk(bu.outputs['Normal'],bs.inputs['Normal'])
mr=nn_.new('ShaderNodeMapRange');mr.inputs['To Min'].default_value=1-dk;lk(rp.outputs['Result'],mr.inputs['Value']);vm=nn_.new('ShaderNodeVectorMath');vm.operation='SCALE';lk(q.outputs['Color'],vm.inputs[0]);lk(mr.outputs['Result'],vm.inputs['Scale']);lk(vm.outputs[0],bs.inputs['Base Color']);o.data.materials.clear();o.data.materials.append(m)
def bake(kind,name,sam,cage):
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=sam;img=bpy.data.images.new(name,1024,1024,float_buffer=kind!='DIFFUSE');img.colorspace_settings.name='sRGB' if kind=='DIFFUSE' else 'Non-Color'
    l.data.materials.clear();m=bpy.data.materials.new('t');m.use_nodes=True;l.data.materials.append(m);t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=img;m.node_tree.nodes.active=t
    sc.render.bake.use_pass_direct=sc.render.bake.use_pass_indirect=False;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);l.select_set(True);bpy.context.view_layer.objects.active=l
    bpy.ops.object.bake(type=kind,use_selected_to_active=True,cage_extrusion=cage,max_ray_distance=cage*2.5,margin=8);return (np.array(img.pixels).reshape(1024,1024,4)[::-1,:,:3]*255)
cg=.012;f=bake('DIFFUSE','f',1,cg);ao=bake('AO','a',16,cg)[...,0]/255;nm=bake('NORMAL','n',4,cg);f=f*(.45+.55*ao)[...,None];print('bake',round(time.time()-T0,1))
f[896:]=0;nm[896:]=(128,128,255);yy,xx=np.mgrid[0:128,0:128];x=(xx-63.5)/64;y=(yy-63.5)/64;r=np.hypot(x,y);an=np.arctan2(y,x);ic=dict(spinne=(60,14,10),skorpion=(26,18,14),echse=(210,140,40),basilisk=(236,190,40),krokodil=(190,160,60),schlange=(226,160,40))[NAME]
ir=np.stack([np.full_like(r,q) for q in ic],-1)*(.72+.28*np.sin(an*29+2*np.sin(an*7)))[...,None]*np.where(r>.62,.35,1)[...,None]
if not LG:ir[np.abs(x)<.13*np.sqrt(np.clip(1-(y/.62)**2,0,1))]=6
ir[r>.80]=[20,14,10];ir[np.hypot(x+.22,y+.26)<.11]=245;f[896:,:128]=ir;f[896:,128:256]=(26,20,18);f[896:,256:384]=np.array([214,200,168])*(.62+.38*(yy/127.))[...,None];f[896:,384:512]=np.array([120,30,34])
Image.fromarray(np.clip(f,0,255).astype(np.uint8)).save(OUT+NAME+'_f.webp',quality=86,method=6);Image.fromarray(np.clip(nm+.5,0,255).astype(np.uint8)).save(OUT+NAME+'_n.webp',quality=90,method=6)
# ---- Knochen und Gewichte
vi,p,nn,tg,uv2,T=split(l);p=yup(p);nn=yup(nn);tg=np.c_[yup(tg[:,:3]),tg[:,3]];JV=np.zeros(len(p),bool)
if MJ:   # Unterkiefer abtrennen: Punkte auf der Maulspalte verdoppeln
    ct=p[T].mean(1);jt=(ct[:,1]<MJ[0])&(ct[:,2]>MJ[1]);jv=np.unique(T[jt]);sh=np.intersect1d(jv,np.unique(T[~jt]));sh=sh[p[sh,2]>MJ[1]-.002];mp=np.arange(len(p));mp[sh]=len(p)+np.arange(len(sh));T[jt]=mp[T[jt]];p,nn,tg,uv2=[np.r_[q,q[sh]] for q in(p,nn,tg,uv2)];JV=np.zeros(len(p),bool);JV[np.unique(T[jt])]=True
gg=groups(p);kk=list(gg);GM=np.stack([gg[k] for k in kk],1);side=(p[:,0]<0).astype(int);aP=np.c_[np.abs(p[:,0]),p[:,1:]]
LISTS=dict(spinne=[['body','abd','fangl','fangr','palpl','palpr']+[a+str(i)+s for i in(0,3) for a in'abc' for s in'lr'],['body']+[a+str(i)+s for i in(1,2) for a in'abc' for s in'lr']],
 skorpion=[['body']+['s%d'%i for i in range(6)]+[a+s for a in('pa','pb','pc','pd') for s in'lr'],['body']+[a+str(i)+s for i in range(4) for a in'ab' for s in'lr']],schlange=[['b%d'%i for i in range(17)]+['head','jaw']]).get(NAME,[['body','hips','neck','head','jaw','t1','t2','t3','t4']+[a+s for a in('fu','fl','hu','hl') for s in'lr']])
ALL=[];[ALL.append(b) for L in LISTS for b in L if b not in ALL];W=np.zeros((len(p),len(ALL)))
if NAME=='schlange':
    zc=.30-.14*np.arange(17);s=np.clip((.30-p[:,2])/.14,0,16);i0=np.minimum(s.astype(int),15);fr=s-i0;W[np.arange(len(p)),i0]=1-fr;W[np.arange(len(p)),i0+1]=fr
    hw=S(.30,.42,p[:,2])[:,None];W*=1-hw;jw=JV*1.;W[:,17]+=hw[:,0]*(1-jw);W[:,18]+=hw[:,0]*jw
else:
    w=np.exp(-(GM-GM.min(1,keepdims=True))/(.010 if LG else .020))
    if LG:
        tr=np.minimum(gg['body'],gg['abd']) if 'abd' in gg else gg['body']
        for i,k in enumerate(kk):
            if k[0] in'ab' and k[1:].isdigit():w[:,i]*=S(.004,.03,tr) if k[0]=='a' else 1
            elif k=='pa':w[:,i]*=S(.0,.03,tr)
        w[:,kk.index('body')]+=1e-9
    else:
        j0={'echse':.4035,'basilisk':.4035,'krokodil':.2065}[NAME];fw=S(.66,.72,p[:,2]);jl=np.where(p[:,2]>MJ[1]+.001,JV,(p[:,1]<j0)*S(.60,.72,p[:,2]))*1.;fw=fw*0+1;ij,ih=kk.index('jaw'),kk.index('head');tot=w[:,ij]+w[:,ih];hx=fw;w[:,ij]=tot*hx*jl;w[:,ih]=tot*(1-hx*jl)
        for k in('fu','fl','hu','hl'):w[:,kk.index(k)]*=S(.07,.15,aP[:,0])
    w/=w.sum(1,keepdims=True)
    for i,k in enumerate(kk):
        if k in ALL:W[:,ALL.index(k)]+=w[:,i]
        else:
            for s,c_ in((0,'l'),(1,'r')):W[:,ALL.index(k+c_)]+=w[:,i]*(side==s)
U2=np.c_[uv2[:,0],1-uv2[:,1]];HB=[]
def horn(p0,d0,d1,ln_,r,bone,cell=1,seg=6,sides=6,reg=7,mir=True,flat=1):
    t=np.linspace(0,1,seg+1);d=np.array(d0,float)*(1-t[:,None])+np.array(d1,float)*t[:,None];d/=np.linalg.norm(d,axis=1,keepdims=True);c=np.array(p0,float)+np.r_[[[0,0,0]],np.cumsum((d[1:]+d[:-1])/2*ln_/seg,axis=0)];q=np.cross(d,[.0,.2,1] if abs(d[0][2])<.9 else [0,1,.1]);q/=np.linalg.norm(q,axis=1,keepdims=True);b=np.cross(d,q);vs=[];ns=[];us=[];ts=[]
    for i in range(seg+1):
        for k in range(sides+1):a=k/sides*2*np.pi;e=q[i]*np.cos(a)*flat+b[i]*np.sin(a);vs.append(c[i]+e*r*max(1-t[i]**1.5,.03));e2=q[i]*np.cos(a)+b[i]*np.sin(a)*flat;ns.append(e2/np.linalg.norm(e2));us.append([(cell*128+6+k/sides*115)/1024,(902+t[i]*112)/1024])
    for i in range(seg):
        for k in range(sides):a=i*(sides+1)+k;f_=a+sides+1;ts+=[[a,f_,a+1],[a+1,f_,f_+1]]
    for s in((1,-1) if mir else (1,)):
        b2=bone[:-1]+'r' if s<0 and bone[-1]=='l' and bone not in('tail',) and bone in ALL and bone[:-1]+'r' in ALL else bone
        HB.append(['x',np.array(vs)*[s,1,1],np.array(ns)*[s,1,1],np.c_[np.tile([0,1.,0],(len(vs),1)),np.ones(len(vs))],np.array(us),np.full(len(vs),reg),b2,None,np.array(ts)[:,::s]])
EB=[]
def ball(cn,r,dirv,sg=12,rg_=7,name='auge'):
    for s in(1,-1):
        vs=[];us=[];ts=[];d=np.array(dirv,float)*[s,1,1];d/=np.linalg.norm(d);sx=np.cross([0,1,0],d);sx/=np.linalg.norm(sx);up=np.cross(d,sx)
        for a in range(rg_+1):
            th=a/rg_*np.pi*.62
            for b in range(sg):ph=b/sg*2*np.pi;vs.append(d*np.cos(th)+(sx*np.cos(ph)+up*np.sin(ph))*np.sin(th));us.append([(64+np.cos(ph)*60*min(1,th/1.25))/1024,(960-np.sin(ph)*60*min(1,th/1.25))/1024])
        for a in range(rg_):
            for b in range(sg):i=a*sg+b;k=a*sg+(b+1)%sg;ts+=[[i,i+sg,k],[k,i+sg,k+sg]]
        vs=np.array(vs);EB.append([name,np.array(cn)*[s,1,1]+vs*r,vs,np.c_[vs*0+sx,np.ones(len(vs))],np.array(us),np.full(len(vs),5),'head' if 'head' in ALL else 'body',None,np.array(ts)])
def surf(p0,d,k=None):   # Punkt auf der Oberfläche
    p0=A3(*p0);d=A3(*d);d/=np.linalg.norm(d);a,b=0.,.6
    for _ in range(22):
        m_=(a+b)/2
        if sdf((p0+d*m_)[None])[0]<0:a=m_
        else:b=m_
    return p0+d*a
if NAME=='spinne':
    horn((.062,.225,.432),(0,-1,.1),(-.25,-.7,-.75),.13,.026,'fangl',1)
    for x,y,z,r in((.034,.468,.345,.021),(.030,.425,.372,.016),(.082,.462,.325,.015),(.088,.425,.330,.013)):q=surf((x*.3,y-.04,.22),(x*.7,y-(y-.04),z-.22));ball(q-(q-A3(0,.40,.2))*.03,r,(x*6,.25,1),8,4)
    for i,L in enumerate(LEG):horn(L[3]+A3(0,.010,0),(L[3]-L[2])*[1,.1,1],(L[3]-L[2])*[1,-.6,1],.035,.008,'c%dl'%i,1,seg=3,sides=4)
elif NAME=='skorpion':
    horn((0,1.005,-.39),(0,.35,1),(0,-1,.15),.17,.030,'s5',1,seg=8,mir=False);q=surf((0,.21,.30),(.12,1,.05));ball(q,.017,(.6,.8,.1),8,4)
    for x in(.07,.09,.11):q=surf((0,.21,.36),(x,.05,.10));ball(q,.010,(.8,.3,.6),6,3)
    for z in np.linspace(1.08,1.24,5):horn((.262,.205,z),(-1,0,.1),(-1,0,.1),.022,.008,'pcl',2,seg=2,sides=4)
    horn((.045,.17,.43),(0,-.1,1),(-.2,-.9,.5),.06,.028,'body',1,seg=4)
    for i,L in enumerate(LEG):horn(L[3]+A3(0,.008,0),(L[3]-L[2])*[1,.1,1],(L[3]-L[2])*[1,-.5,1],.03,.006,'b%dl'%i,1,seg=3,sides=4)
elif NAME=='schlange':
    ball((.0655,.0975,.530),.0135,(.9,.25,.35));horn((.028,.060,.590),(0,-1,.05),(0,-.8,-.6),.055,.0065,'head',2,seg=5,sides=5)
else:
    q=dict(echse=(.0645,.470,.757,.0155),basilisk=(.0955,.494,.795,.0185),krokodil=(.080,.327,.786,.0165))[NAME];ball(q[:3],q[3],(.92,.18,.35))
    Q=1.22 if NAME=='basilisk' else 1.
    for (x,z,b,a,n,L,r,sp) in ((.340*Q,.355,'fll',.25,5,.155,.026*Q,.75),(.350*Q,-.40,'hll',.35,5,.175,.027*Q,.70)) if NAME!='krokodil' else ((.36,.36,'fll',.3,5,.13,.027,.75),(.37,-.43,'hll',.4,4,.16,.030,.65)):
        for i in range(n):e=a+(i/(n-1)*2-1)*sp;l_=L*(1-.25*abs(i/(n-1)*2-1.2))*.96;horn((x+np.sin(e)*l_,r*.55,z+np.cos(e)*l_),(np.sin(e),.35,np.cos(e)),(np.sin(e),-.9,np.cos(e)),.048*Q,.010*Q,b,1,seg=4,sides=5)
    jy,z0,z1,nt_,tl=dict(echse=(.4035,.78,.955,8,.018),basilisk=(.4035,.80,1.00,9,.034),krokodil=(.2065,.80,1.25,15,.032))[NAME]
    def edge(y,z):
        xs=np.linspace(0,.16,200);v=sdf(np.stack([xs,0*xs+y,0*xs+z],-1));k=np.where(v<0)[0];return xs[k[-1]] if len(k) else None
    for up in(1,0):
        for i,z in enumerate(np.linspace(z0,z1,nt_)+(0 if up else .012)):
            e=edge(jy+(.008 if up else -.008),z)
            if e:sg=-1 if up else 1;l_=tl*(1.5 if i%4==1 else .8+.4*rng.random());horn((max(.004,e-.007),jy-sg*.006,z),(.18,sg,0),(.0,sg,-.2),l_,tl*.22,'head' if up else 'jaw',2,seg=3,sides=4)
    bo=lambda z:'neck' if z>.40 else 'body' if z>-.10 else 'hips' if z>-.5 else 't1' if z>-.86 else 't2' if z>-1.22 else 't3' if z>-1.58 else 't4'
    if NAME=='basilisk':
        for z in np.arange(.60,-1.75,-.085):h=.12*np.interp(z,[-1.75,-.5,.1,.6],[.25,.8,1.15,.7]);yc=np.interp(z,[-2.02,-1.6,-1.22,-.86,-.5,0,.36,.62],[.032,.055,.095,.18,.285,.30,.33,.425]);q=surf((0,yc,z),(0,1,0));horn(q-A3(0,.012,0),(0,1,-.35),(0,.5,-1),h,.030*np.interp(z,[-1.75,-.5],[.4,1]),bo(z),1,seg=4,sides=5,mir=False,flat=.45)
        for x,y,z,d,L in((.045,.53,.66,(.25,.8,-.7),.17),(.085,.50,.65,(.7,.55,-.7),.15),(.108,.45,.66,(.95,.1,-.6),.12)):horn((x,y,z),d,(d[0]*.5,d[1]+.4,d[2]),L,.024,'head',2,seg=6)
    if NAME=='krokodil':
        for z in np.arange(.52,-1.86,-.075):
            for x in((.05,.13) if z>-.85 else (.035,) if z>-1.3 else (0,)):
                yc=np.interp(z,[-1.95,-1.58,-1.25,-.9,-.55,0,.5],[.09,.115,.15,.19,.235,.245,.25]);q=surf((0,yc,z),(x,.18 if x else 1,0));h=.030 if z>-.5 else .055;horn(q-A3(0,.012,0),(x,1,-.5),(x,.5,-1),h,.026,bo(z),1,seg=2,sides=5,mir=x>0,flat=.6)
if MJ:   # Gaumen und Zunge schließen das Maul innen ab
    jy_,zc=MJ;zz=np.linspace(zc-.01,{'schlange':.625,'krokodil':1.262}.get(NAME,.945 if NAME=='echse' else .985),12);es=[]
    for z in zz:
        xs=np.linspace(0,.18,240);v=sdf(np.stack([xs,0*xs+jy_,0*xs+z],-1));k=np.where(v<0)[0];es.append(xs[k[-1]] if len(k) else .001)
    for bn,sg in(('head',1),('jaw',-1)):
        vs=[];us=[];ts=[]
        for a,(z,e) in enumerate(zip(zz,es)):
            for b in range(5):u=b/4*2-1;vs.append((u*e*.985,jy_+sg*.16*e*(1-u*u)-(0 if sg>0 else -.10*e*np.exp(-(u/.45)**2)*(a>1)),z));us.append(((3*128+14+b*25)/1024,(910+a*8)/1024))
        for a in range(11):
            for b in range(4):i=a*5+b;q=[[i,i+5,i+1],[i+1,i+5,i+6]];ts+=q+[t[::-1] for t in q]
        n0=len(vs);HB.append(['x',np.array(vs),np.tile([0,-sg*1.,0],(n0,1)),np.tile([1,0,0,1.],(n0,1)),np.array(us),np.full(n0,6),bn,None,np.array(ts)])
# Listen trennen: Dreiecke gehören zu der Liste, die ihre Knochen kennt
parts=[];lens=dict(spinne=1).get(NAME,0);ln=np.zeros(len(p))
if NAME=='spinne':
    q=dict(abd=.055,body=.030,fang=.016,palp=.022);G1=np.array(kk)[GM.argmin(1)];ln=np.array([q.get(k,dict(a=.034,b=.030,c=.014).get(k[0],.02)) for k in G1]);ln[aP[:,2]>.30]*=np.where(G1[aP[:,2]>.30]=='body',.35,1)
lb=[[ALL.index(b) for b in L] for L in LISTS];tl_=np.zeros(len(T),int)
if len(LISTS)>1:
    onlyB=[i for i in lb[1] if i not in lb[0]];onlyA=[i for i in lb[0] if i not in lb[1]];W[W<.02]=0;wa=W[:,onlyA].sum(1);wb=W[:,onlyB].sum(1);cA=(wa>0)&(wb>0);W[np.ix_(np.where(cA&(wa>=wb))[0],onlyB)]=0;W[np.ix_(np.where(cA&(wa<wb))[0],onlyA)]=0
    hb=W[:,onlyB].sum(1)>0;tl_=hb[T].any(1).astype(int);bad=np.unique(T[tl_==1]);W[np.ix_(bad,onlyA)]=0;W[W.sum(1)<1e-6,0]=1;W/=W.sum(1,keepdims=True)
cb=np.c_[tg[:,:3],np.ones(len(p))]
if NAME=='spinne':
    cb[:,:3]=[0,-.4,-1.]
    for i,L in enumerate(LEG):
        for a_,b_,k_ in((L[0],L[1],'a'),(L[1],L[2],'b'),(L[2],L[3],'c')):q=G1==k_+str(i);d=(b_-a_)/np.linalg.norm(b_-a_);cb[q,:3]=d*np.c_[np.where(p[q,0]<0,-1,1),np.ones(q.sum()),np.ones(q.sum())]
    cb[:,:3]-=nn*(cb[:,:3]*nn).sum(1,keepdims=True);cb[:,:3]/=np.linalg.norm(cb[:,:3],axis=1,keepdims=True)+1e-9
lnA=[];M_=max(len(L) for L in LISTS)
def loc(b,i):return LISTS[i].index(b)
for i,L in enumerate(LISTS):
    t=T[tl_==i];us_,inv=np.unique(t,return_inverse=True);Wl=np.c_[W[us_][:,lb[i]],np.zeros((len(us_),4))];j,w4=top4(Wl);j=np.minimum(j,len(L)-1);parts.append(('leib%d'%i,p[us_],nn[us_],cb[us_] if NAME=='spinne' else tg[us_],U2[us_],np.full(len(us_),1 if NAME=='spinne' else 3),j,w4,inv.reshape(-1,3)));lnA.append(ln[us_])
    for nme,src in(('horn%d'%i,[h for h in HB if h[6] in L and (h[6]!='body' or i==0)]),('auge%d'%i,EB if i==0 else [])):
        if not src:continue
        b=0;ts=[];J=[]
        for h in src:ts.append(h[8]+b);b+=len(h[1]);J.append(np.tile([loc(h[6],i),0,0,0],(len(h[1]),1)))
        J=np.concatenate(J);w1=np.zeros((b,4));w1[:,0]=1;parts.append((nme,)+tuple(np.concatenate([h[k] for h in src]) for k in range(1,6))+(J,w1,np.concatenate(ts)));lnA.append(np.zeros(b))
JT=dict(spinne=dict(body=[0,.35,.1],abd=[0,.36,-.09],fang=[.058,.37,.35],palp=[.105,.32,.33],**{a+str(i):L[k].round(4).tolist() for i,L in enumerate(LEG) for k,a in enumerate('abc')}),
 skorpion=dict(body=[0,.2,.1],pa=[.12,.19,.37],pb=[.33,.25,.53],pc=[.27,.22,.82],pd=[.215,.205,1.0],**{'s%d'%i:TS[i].tolist() for i in range(6)},**{a+str(i):L[k].round(4).tolist() for i,L in enumerate(LEG) for k,a in enumerate('ab')}) if NAME=='skorpion' else 0,
 schlange=dict(z0=.30,dz=.14,head=[0,.07,.38],jaw=[0,.0545,.45]),krokodil=dict(body=[0,.25,.05],hips=[0,.25,-.18],neck=[0,.25,.42],head=[0,.24,.64],jaw=[0,.2065,.72],t1=[0,.235,-.53],t2=[0,.19,-.9],t3=[0,.15,-1.25],t4=[0,.115,-1.58],fu=[.15,.22,.32],fl=[.33,.2,.27],hu=[.13,.23,-.38],hl=[.34,.22,-.31])).get(NAME)
if JT is None:Q=1.22 if NAME=='basilisk' else 1.;JT=dict(body=[0,.31,.05],hips=[0,.31,-.14],neck=[0,.33,.38],head=[0,.42,.62],jaw=[0,.4035,.72],t1=[0,.285,-.48],t2=[0,.18,-.86],t3=[0,.095,-1.22],t4=[0,.055,-1.6],fu=[.11*Q,.29,.30],fl=[.31*Q,.27,.25],hu=[.10*Q,.29,-.36],hl=[.32*Q,.29,-.28])
pack(OUT+NAME+'.bin',parts,LISTS[0],dict(j=JT,l=LISTS),2.2)
if NAME=='spinne':
    path=OUT+NAME+'.bin';b=bytearray(open(path,'rb').read());hl=struct.unpack('<I',b[4:8])[0];L_=np.concatenate(lnA);v=np.frombuffer(b,np.int8,offset=8+hl)[:len(L_)*28].copy().reshape(-1,28);v[:,11]=np.clip(np.round(L_/.1*127),0,127);b[8+hl:8+hl+len(L_)*28]=v.tobytes();open(path,'wb').write(b)
print(NAME,round(time.time()-T0,1),'s')
