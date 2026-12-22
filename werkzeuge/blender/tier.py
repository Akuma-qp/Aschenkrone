# Vierbeiner mit Fell: tier.py <baer|keiler|ratte|fuchs>. Gleiche Knochen und gleicher Aufbau wie wolf.py
import sys;sys.path.insert(0,'/tmp/work/bl')
exec(open('/tmp/work/bl/export.py').read())
import bmesh,rend,time,os
from skimage.measure import marching_cubes
T0=time.time();NAME=sys.argv[1]
def ell(P,c,r):q=(P-np.array(c,float))/np.array(r,float);return (np.linalg.norm(q,axis=-1)-1)*min(r)
def rc(P,a,b,r1,r2,fx=1,fz=1):
    a=np.array(a,float);b=np.array(b,float);S=np.array([fx,1,fz]);p=(P-a)/S;d=(b-a)/S;t=np.clip((p@d)/(d@d),0,1);return (np.linalg.norm(p-t[...,None]*d,axis=-1)-(r1+(r2-r1)*t))*min(fx,1)*min(fz,1)
def sm(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def U(l,k):
    d=l[0]
    for x in l[1:]:d=sm(d,x,k)
    return d
def toes(P,x,z,rw,h,ln,n):
    return U([ell(P,(x,h,z),(rw,h*.95,ln))]+[ell(P,(x+rw*1.15*(i/(n-1)*2-1)*.82,h*.62,z+ln*(.95-.22*abs(i/(n-1)*2-1))),(rw*1.0/n*1.25,h*.60,ln*.42)) for i in range(n)],h*.28)
def g_baer(P):
    g={};g['body']=U([ell(P,(0,.73,.16),(.265,.30,.42)),ell(P,(0,.98,.34),(.15,.13,.22)),ell(P,(0,.60,-.08),(.235,.21,.40))],.12);g['hips']=ell(P,(0,.74,-.42),(.255,.29,.36))
    g['neck']=U([rc(P,(0,.86,.50),(0,.92,.78),.235,.170),ell(P,(0,.78,.58),(.19,.20,.20))],.08)
    h=U([ell(P,(0,.985,.93),(.130,.118,.150)),ell(P,(.075,.915,.93),(.068,.080,.095)),rc(P,(0,.930,1.03),(0,.895,1.20),.070,.050),rc(P,(0,.868,.99),(0,.852,1.165),.050,.030),ell(P,(.042,1.030,1.02),(.035,.024,.040))],.045);h=-sm(-h,ell(P,(.064,.990,1.062),(.017,.014,.018)),.010)
    e=ell(P,(.112,1.095,.88),(.052,.056,.026));e=-sm(-e,ell(P,(.114,1.095,.905),(.034,.038,.020)),.008);g['head']=sm(h,e,.025)
    g['fu']=U([ell(P,(.195,.66,.36),(.115,.23,.17)),rc(P,(.21,.52,.36),(.215,.36,.33),.125,.098)],.06);g['fl']=rc(P,(.215,.37,.33),(.21,.11,.355),.098,.076);g['fp']=toes(P,.21,.405,.082,.055,.105,5)
    g['hu']=U([ell(P,(.185,.61,-.48),(.135,.26,.22)),rc(P,(.205,.50,-.45),(.21,.34,-.36),.145,.105)],.06);g['hl']=rc(P,(.21,.35,-.36),(.205,.12,-.49),.100,.070);g['hp']=toes(P,.205,-.43,.078,.052,.11,5)
    g['t1']=rc(P,(0,.82,-.74),(0,.74,-.82),.05,.045);g['t2']=rc(P,(0,.74,-.82),(0,.70,-.84),.044,.036);return g
def g_keiler(P):
    g={};g['body']=U([ell(P,(0,.56,.20),(.180,.245,.31)),rc(P,(0,.745,.30),(0,.685,-.25),.075,.060)],.08);g['hips']=ell(P,(0,.545,-.28),(.150,.195,.27))
    g['neck']=U([rc(P,(0,.60,.40),(0,.565,.60),.205,.150)],.06)
    h=U([ell(P,(0,.565,.665),(.105,.120,.15)),rc(P,(0,.520,.74),(0,.425,1.00),.090,.050),ell(P,(.055,.50,.72),(.058,.075,.10)),rc(P,(0,.445,.76),(0,.385,.94),.052,.028),ell(P,(.046,.615,.755),(.030,.020,.045))],.045);h=-sm(-h,ell(P,(.070,.580,.790),(.013,.011,.014)),.008)
    d=rc(P,(0,.420,1.000),(0,.414,1.026),.057,.053);d=-sm(-d,ell(P,(.020,.416,1.082),(.010,.014,.014)),.004);h=sm(h,d,.012)
    e=rc(P,(.085,.665,.62),(.140,.815,.585),.052,.008,1,.42);e2=rc(P,(.088,.675,.645),(.140,.800,.597),.040,.005,1,.42);e=-sm(-e,e2,.006);g['head']=sm(h,e,.02)
    g['fu']=U([ell(P,(.110,.47,.26),(.078,.18,.125)),rc(P,(.118,.36,.26),(.115,.26,.235),.066,.043)],.04);g['fl']=rc(P,(.115,.27,.235),(.112,.075,.255),.037,.026);g['fp']=sm(rc(P,(.098,.06,.262),(.094,.021,.292),.024,.022),rc(P,(.126,.06,.262),(.130,.021,.292),.024,.022),.004)
    g['hu']=U([ell(P,(.105,.49,-.36),(.088,.18,.15)),rc(P,(.115,.38,-.34),(.118,.28,-.285),.074,.046)],.045);g['hl']=U([rc(P,(.118,.285,-.285),(.112,.20,-.385),.042,.028),rc(P,(.112,.20,-.385),(.112,.075,-.365),.028,.025)],.015);g['hp']=sm(rc(P,(.098,.06,-.36),(.094,.021,-.33),.024,.022),rc(P,(.126,.06,-.36),(.130,.021,-.33),.024,.022),.004)
    g['t1']=rc(P,(0,.63,-.51),(0,.50,-.585),.020,.013);g['t2']=rc(P,(0,.50,-.585),(0,.36,-.57),.013,.018);return g
def g_ratte(P):
    g={};g['body']=ell(P,(0,.275,.11),(.120,.132,.23));g['hips']=ell(P,(0,.290,-.19),(.150,.172,.26));g['neck']=rc(P,(0,.290,.27),(0,.305,.42),.108,.082)
    h=U([ell(P,(0,.312,.46),(.070,.068,.095)),ell(P,(.032,.285,.50),(.036,.038,.055)),rc(P,(0,.298,.53),(0,.266,.665),.050,.021),rc(P,(0,.258,.52),(0,.247,.615),.028,.014)],.03);h=-sm(-h,ell(P,(.0445,.330,.528),(.012,.011,.013)),.006)
    e=ell(P,(.070,.392,.42),(.047,.056,.017));e=-sm(-e,ell(P,(.073,.392,.436),(.036,.044,.014)),.006);g['head']=sm(h,e,.016)
    g['fu']=U([ell(P,(.090,.205,.20),(.050,.095,.075)),rc(P,(.10,.15,.20),(.105,.10,.18),.036,.025)],.025);g['fl']=rc(P,(.105,.10,.18),(.105,.030,.225),.023,.015);g['fp']=U([ell(P,(.105,.016,.245),(.020,.013,.030))]+[rc(P,(.105+x,.016,.255),(.105+x*2.1,.009,.300-abs(x)*.5),.0085,.0055) for x in(-.015,-.005,.005,.015)],.006)
    g['hu']=U([ell(P,(.120,.205,-.24),(.062,.120,.115)),rc(P,(.135,.13,-.20),(.140,.09,-.15),.048,.032)],.03);g['hl']=rc(P,(.140,.09,-.15),(.135,.035,-.265),.030,.018);g['hp']=U([rc(P,(.135,.020,-.265),(.140,.016,-.15),.017,.019)]+[rc(P,(.140+x,.016,-.15),(.140+x*2.1,.009,-.095-abs(x)*.6),.009,.006) for x in(-.015,-.005,.005,.015)],.007)
    g['t1']=rc(P,(0,.255,-.41),(0,.105,-.68),.042,.026);g['t2']=U([rc(P,(0,.105,-.68),(0,.040,-.98),.026,.017),rc(P,(0,.040,-.98),(0,.036,-1.36),.017,.005)],.01);return g
def g_fuchs(P):
    g={};g['body']=U([ell(P,(0,.625,.20),(.108,.155,.25)),ell(P,(0,.640,.0),(.100,.130,.25)),rc(P,(0,.725,.26),(0,.715,-.10),.056,.050)],.07);g['hips']=U([ell(P,(0,.655,-.20),(.084,.100,.2)),ell(P,(0,.670,-.37),(.096,.118,.16))],.07)
    g['neck']=rc(P,(0,.69,.33),(0,.845,.555),.112,.080)
    h=U([ell(P,(0,.890,.635),(.070,.064,.085)),ell(P,(.043,.862,.640),(.038,.046,.052)),rc(P,(0,.875,.70),(0,.848,.868),.036,.0185,1.05),rc(P,(0,.826,.68),(0,.822,.835),.026,.011)],.026);h=-sm(-h,ell(P,(.0425,.895,.722),(.0155,.012,.016)),.008);h=sm(h,ell(P,(0,.8495,.878),(.0135,.0115,.011)),.006)
    e=rc(P,(.047,.940,.612),(.080,1.105,.600),.046,.004,1,.40);e2=rc(P,(.050,.950,.632),(.081,1.088,.612),.036,.003,1,.45);e=-sm(-e,e2,.006);g['head']=sm(h,e,.016)
    g['fu']=U([ell(P,(.080,.60,.265),(.042,.120,.075)),rc(P,(.085,.54,.27),(.080,.425,.175),.052,.034)],.035);g['fl']=rc(P,(.080,.435,.18),(.076,.065,.22),.034,.0175);g['fp']=toes(P,.076,.24,.026,.026,.036,4)
    g['hu']=U([ell(P,(.073,.575,-.36),(.050,.140,.105)),rc(P,(.078,.52,-.35),(.082,.415,-.275),.066,.040)],.04);g['hl']=U([rc(P,(.082,.42,-.28),(.075,.245,-.445),.039,.0175),rc(P,(.075,.24,-.45),(.076,.065,-.41),.0185,.0165)],.018);g['hp']=toes(P,.076,-.39,.026,.026,.036,4)
    g['t1']=rc(P,(0,.715,-.50),(0,.60,-.68),.034,.062);g['t2']=U([rc(P,(0,.60,-.68),(0,.47,-.93),.064,.078),rc(P,(0,.47,-.93),(0,.39,-1.22),.074,.014)],.04);return g
groups0=globals()['g_'+NAME]
#      Schrittweite, Grenzen, Dreiecke
BD=dict(baer=(.0088,(-.36,-.012,-.96),(.36,1.20,1.28)),keiler=(.0066,(-.26,-.012,-.68),(.26,.88,1.10)),ratte=(.0044,(-.20,-.012,-1.40),(.20,.48,.72)),fuchs=(.0056,(-.20,-.012,-1.28),(.20,1.14,.92)))[NAME]
KS=dict(baer=1.35,keiler=1.,ratte=.55,fuchs=.95)[NAME]
def groups(P0):P=P0.copy();P[...,0]=np.abs(P[...,0]);return groups0(P)
def sdf(P):
    g=groups(P);tr=U([g['body'],g['hips'],g['neck']],.07*KS);tr=sm(tr,g['head'],.045*KS);f=sm(sm(g['fu'],g['fl'],.022*KS),g['fp'],.014*KS);h=sm(sm(g['hu'],g['hl'],.022*KS),g['hp'],.014*KS);tr=sm(tr,f,.045*KS);tr=sm(tr,h,.05*KS);return sm(tr,sm(g['t1'],g['t2'],.02*KS),.03*KS)
st=BD[0];lo=np.array(BD[1]);hi=np.array(BD[2]);n=((hi-lo)/st).astype(int);ax=[lo[i]+np.arange(n[i])*st for i in range(3)];D=np.empty(n,np.float32)
for i in range(0,n[0],8):D[i:i+8]=sdf(np.stack(np.meshgrid(ax[0][i:i+8],ax[1],ax[2],indexing='ij'),-1))
V,F,_,_=marching_cubes(D,0,spacing=(st,)*3);V=V+lo;F=F[:,::-1]
def zup(v):return np.stack([v[:,0],-v[:,2],v[:,1]],-1)
rend.reset();o=rend.mesh('tier',zup(V),F);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
for p in o.data.polygons:p.use_smooth=True
bpy.context.view_layer.objects.active=o;o.select_set(True)
bpy.ops.object.duplicate();l=bpy.context.object;l.name='low';m=l.modifiers.new('d','DECIMATE');m.ratio=5600/len(F);bpy.ops.object.modifier_apply(modifier='d')
l.data.uv_layers.new(name='u');bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.4,island_margin=.006);bpy.ops.object.mode_set(mode='OBJECT')
for d in l.data.uv_layers[0].data:u,v=d.uv;d.uv=(u*.99+.005,.125+v*.87)
# ---- Farbe
nr=np.array([v.normal[:] for v in o.data.vertices]);N=np.stack([nr[:,0],nr[:,2],-nr[:,1]],-1);X,Y,Z=V.T;aX=np.abs(X);g=groups(V);gm=np.stack(list(g.values()),1);gi=np.array(list(g))[gm.argmin(1)];rng=np.random.default_rng(1)
S=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1));is_=lambda *k:np.isin(gi,k)*1.;c=np.zeros((len(V),3))
def mx(to,k):
    global c;c=c+(np.array(to,float)-c)*np.clip(k,0,1)[:,None]
def spot(x,y,z,sx,sy,sz):return np.exp(-((aX-x)/sx)**2-((Y-y)/sy)**2-((Z-z)/sz)**2)
wob=np.sin(Z*38+np.sin(Y*31)*2)*.02+np.sin(Z*17+Y*23)*.02;hd=is_('head');one=np.ones(len(V));black=(.045,.038,.036)
if NAME=='baer':
    mx((.30,.185,.095),one);mx((.17,.10,.055),S(.45,.15,Y)*.9);mx((.40,.265,.15),S(.78,1.02,Y+wob)*(1-hd)*.6);mx((.19,.115,.065),is_('body','hips')*S(.60,.45,Y)*.6)
    mx((.36,.235,.13),hd*.6);mx((.55,.40,.25),hd*S(1.04,1.12,Z)*.85);mx((.16,.10,.06),hd*spot(.055,.995,1.06,.04,.03,.04)*.8);mx((.20,.125,.07),hd*(Y>1.06)*.7);mx(black,hd*np.exp(-((Y-(.873+(1.2-Z)*.03))/.005)**2)*(Z>1.05));mx(black,hd*spot(0,.925,1.245,.034,.026,.022)*1.6);mx((.08,.06,.05),is_('fp','hp')*(Y<.03)*(np.abs(N[:,2])>.5)*.7)
elif NAME=='keiler':
    mx((.235,.165,.115),one);mx((.085,.062,.050),S(.60,.76,Y+wob)*(1-hd)*.85);mx((.36,.27,.19),S(.50,.36,Y+wob)*is_('body','hips')*.5);mx((.075,.055,.046),is_('fl','fp','hl','hp')*.9);mx((.075,.055,.046),is_('fu','hu')*S(.40,.28,Y)*.8);mx((.075,.055,.046),is_('t2')*.8)
    mx((.17,.12,.09),hd*.6);mx((.40,.31,.23),hd*spot(.07,.47,.80,.05,.04,.09)*.7);mx((.24,.150,.13),hd*S(.975,1.0,Z));mx((.06,.035,.03),hd*spot(.020,.416,1.036,.010,.014,.02)*1.4);mx((.08,.055,.05),hd*spot(.066,.583,.79,.026,.018,.03));mx((.05,.03,.03),hd*np.exp(-((Y-(.432-(Z-.76)*.10))/.005)**2)*(Z>.80)*(Z<.96)*.9)
elif NAME=='ratte':
    pink=(.60,.36,.30);mx((.30,.255,.21),one);mx((.17,.14,.12),S(.32,.44,Y+wob*.5)*(1-hd)*.8);mx((.50,.44,.37),S(.22,.13,Y)*.8);mx(pink,is_('fp','hp'));mx(pink,is_('fl','hl')*S(.05,.03,Y));mx((.50,.32,.27),is_('t1','t2')*S(-.44,-.50,Z));k=is_('t1','t2')*(np.sin(Z*330)>.3)*S(-.47,-.52,Z);mx((.33,.20,.17),k*.6)
    mx((.36,.31,.26),hd*.5);mx((.60,.38,.33),hd*S(.352,.372,Y)*(np.abs(Z-.42)<.035));mx((.60,.36,.32),hd*S(.655,.672,Z));mx((.55,.48,.41),hd*S(.285,.262,Y)*.8);mx((.08,.05,.05),hd*spot(.045,.330,.53,.02,.017,.02));mx((.22,.10,.09),hd*np.exp(-((Y-.262)/.0035)**2)*(Z>.56)*(Z<.65)*.9)
else:
    mx((.62,.27,.085),one);mx((.40,.155,.05),S(.68,.80,Y+wob)*(1-hd)*.6);w=(.86,.82,.76);mx(w,S(.57,.51,Y+wob*.6)*is_('body','hips')*.95);mx(w,is_('neck')*S(.72,.64,Y+wob*.6)*(N[:,2]>-.2));mx((.075,.055,.048),is_('fl','fp','hl','hp')*S(.44,.33,Y));mx((.36,.15,.06),is_('t2')*.4);mx(w,is_('t2')*S(-1.02,-1.10,Z+wob))
    mx(w,hd*S(.868,.846,Y+.10*(aX-.03))*(Z>.60)*1.);mx((.07,.05,.045),hd*(Y>.985)*(N[:,2]<.15)*.95);mx((.78,.68,.58),hd*(Y>.955)*(N[:,2]>.4)*.8);mx((.10,.055,.04),hd*spot(.0425,.895,.722,.021,.0135,.026)*1.2);mx((.05,.03,.03),hd*(Z>.71)*np.exp(-((Y-(.829+(.868-Z)*.04))/.0032)**2)*.95);mx(black,hd*(Z>.866)*(Y>.838))
c=np.clip(c,0.01,1);c*=(1+rng.normal(0,.05,len(V)))[:,None]
def bake(kind,name,sam,cage):
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=sam;img=bpy.data.images.new(name,1024,1024);img.colorspace_settings.name='sRGB' if kind=='DIFFUSE' else 'Non-Color'
    l.data.materials.clear();m=bpy.data.materials.new('t');m.use_nodes=True;l.data.materials.append(m);t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=img;m.node_tree.nodes.active=t
    sc.render.bake.use_pass_direct=sc.render.bake.use_pass_indirect=False;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);l.select_set(True);bpy.context.view_layer.objects.active=l
    bpy.ops.object.bake(type=kind,use_selected_to_active=True,cage_extrusion=cage,max_ray_distance=cage*2.5,margin=8);return (np.array(img.pixels).reshape(1024,1024,4)[::-1,:,:3]*255)
a=o.data.color_attributes.new('vc','FLOAT_COLOR','POINT');lin=np.where(c<=.04045,c/12.92,((np.clip(c,0,1)+.055)/1.055)**2.4);a.data.foreach_set('color',np.c_[lin,np.ones(len(c))].astype(np.float32).ravel())
m=bpy.data.materials.new('f');m.use_nodes=True;q=m.node_tree.nodes.new('ShaderNodeAttribute');q.attribute_name='vc';m.node_tree.links.new(q.outputs['Color'],m.node_tree.nodes['Principled BSDF'].inputs['Base Color']);o.data.materials.append(m)
cg=.012*KS;f=bake('DIFFUSE','f',1,cg);ao=bake('AO','a',20,cg)[...,0]/255;f=f*(.5+.5*ao)[...,None]
f[896:]=0;yy,xx=np.mgrid[0:128,0:128];x=(xx-63.5)/64;y=(yy-63.5)/64;r=np.hypot(x,y);an=np.arctan2(y,x);ic=dict(baer=(70,40,20),keiler=(96,58,28),ratte=(30,16,14),fuchs=(206,140,44))[NAME]
ir=np.stack([np.full_like(r,q) for q in ic],-1)*(.72+.28*np.sin(an*29+2*np.sin(an*7)))[...,None]*np.where(r>.62,.35,1)[...,None];pu=(r<.30) if NAME!='fuchs' else (np.abs(x)<.14*np.sqrt(np.clip(1-(y/.6)**2,0,1)));ir[pu]=6;ir[r>.74]=[20,14,10];ir[np.hypot(x+.22,y+.26)<.11]=245;f[896:,:128]=ir;f[896:,128:256]=dict(ratte=(170,96,86)).get(NAME,(20,18,19))
fb=np.zeros((128,128));fb[:]=np.sin(yy*.35)*.5+.5;f[896:,256:384]=(np.array([206,192,160])*(.62+.38*(yy/127.))[...,None]*(.90+.10*fb[...,None]))
nm=np.full((8,8,3),[128,128,255],np.uint8);Image.fromarray(np.clip(f,0,255).astype(np.uint8)).save(OUT+NAME+'_f.webp',quality=86,method=6);Image.fromarray(nm).save(OUT+NAME+'_n.webp',lossless=True)
# ---- Fell
vi,p,nn,tg,uv2,T=split(l);p=yup(p);nn=yup(nn);gg=groups(p);kk=list(gg);GM=np.stack([gg[k] for k in kk],1);G1=np.array(kk)[GM.argmin(1)];ax_=np.abs(p[:,0]);hd=G1=='head'
LEN=dict(baer=dict(body=.075,hips=.072,neck=.085,head=.028,fu=.060,fl=.040,fp=.010,hu=.062,hl=.040,hp=.010,t1=.05,t2=.05),keiler=dict(body=.040,hips=.036,neck=.050,head=.014,fu=.028,fl=.008,fp=0,hu=.028,hl=.008,hp=0,t1=.010,t2=.050),
 ratte=dict(body=.022,hips=.026,neck=.022,head=.009,fu=.014,fl=.004,fp=0,hu=.016,hl=.004,hp=0,t1=.002,t2=0),fuchs=dict(body=.045,hips=.044,neck=.062,head=.013,fu=.030,fl=.009,fp=.005,hu=.034,hl=.009,hp=.005,t1=.065,t2=.080))[NAME]
w=np.exp(-(GM-GM.min(1,keepdims=True))/(.022*KS));w/=w.sum(1,keepdims=True);ln=(w*np.array([LEN[k] for k in kk])).sum(1);P=np.c_[ax_,p[:,1:]];near=lambda c_,r:np.linalg.norm(P-np.array(c_),axis=1)<r
if NAME=='baer':ln*=np.where(hd,np.interp(p[:,2],[.80,.95,1.05,1.12,1.22],[2.0,1.4,.5,.25,.1]),1);ln[hd&(p[:,1]>1.08)]=.022;ln[hd&near((.064,.99,1.062),.030)]=.001;ln[hd&(p[:,2]>1.215)&(p[:,1]>.90)]=0
elif NAME=='keiler':ln*=np.where(hd,np.interp(p[:,2],[.60,.72,.85,.97],[2.2,1.2,.6,0]),1);ln+=np.clip((.045-ax_)/.045,0,1)*np.clip((p[:,1]-.64)/.05,0,1)*.075*(1-hd);ln[hd&near((.07,.58,.79),.024)]=.001;ln[hd&(p[:,1]>.70)]=.012
elif NAME=='ratte':ln*=np.where(hd,np.interp(p[:,2],[.40,.50,.60,.65],[1.8,1.,.5,0]),1);ln[hd&(p[:,1]>.358)&(np.abs(p[:,2]-.42)<.04)]=.001;ln[(G1=='t1')&(p[:,2]<-.46)]=0;ln[hd&near((.0445,.33,.528),.018)]=.0005
else:ln*=np.where(hd,np.interp(p[:,2],[.58,.64,.70,.78,.86],[2.0,1.6,.6,.3,.1]),1);ln[hd&(p[:,1]>.96)]=.007;ln[hd&near((.0425,.895,.722),.022)]=.001;ln[hd&(p[:,2]>.864)&(p[:,1]>.835)]=0;ln[p[:,2]<-1.15]*=.7
cb=np.tile([0,-.5,-1.],(len(p),1));cb[np.isin(G1,['fl','hl','fp','hp'])]=[0,-1,-.15];cb[np.isin(G1,['fu','hu'])]=[0,-1,-.6];cb[hd]=[0,-.1,-1];cb[np.isin(G1,['t1','t2'])]=[0,-.6,-.8];cb[G1=='neck']=[0,-.75,-.8]
if NAME=='keiler':cb[(p[:,1]>.66)&~hd]=[0,.6,-.8]
cb[:,0]=np.sign(p[:,0])*np.where(hd,.5,.12);cb-=nn*(cb*nn).sum(1,keepdims=True);cb/=np.linalg.norm(cb,axis=1,keepdims=True)+1e-9
# ---- Knochen
BN=['body','hips','neck','head','t1','t2']+[a+s for a in('fu','fl','fp','hu','hl','hp') for s in'lr'];W=np.zeros((len(p),19));w2=np.exp(-(GM-GM.min(1,keepdims=True))/(.015*KS));w2/=w2.sum(1,keepdims=True);side=p[:,0]>0
for i,k in enumerate(kk):
    if k+'l' in BN:W[side,BN.index(k+'l')]+=w2[side,i];W[~side,BN.index(k+'r')]+=w2[~side,i]
    else:W[:,BN.index(k)]+=w2[:,i]
j,w4=top4(W);U2=np.c_[uv2[:,0],1-uv2[:,1]]
def ball(cn,r,dirv,reg,u0,name,bone,sc=(1,1,1),sg=12,rg_=8):
    vs=[];us=[];ts=[];d=np.array(dirv,float);d/=np.linalg.norm(d);s=np.cross([0,1,0],d);s/=np.linalg.norm(s);up=np.cross(d,s)
    for a in range(rg_+1):
        th=a/rg_*np.pi*.62
        for b in range(sg):ph=b/sg*2*np.pi;vs.append(d*np.cos(th)+(s*np.cos(ph)+up*np.sin(ph))*np.sin(th));us.append([(u0+64+np.cos(ph)*60*min(1,th/1.25))/1024,(960-np.sin(ph)*60*min(1,th/1.25))/1024])
    for a in range(rg_):
        for b in range(sg):i=a*sg+b;k=a*sg+(b+1)%sg;ts+=[[i,i+sg,k],[k,i+sg,k+sg]]
    vs=np.array(vs);n0=len(vs);w=np.zeros((n0,4));w[:,0]=1;jj=np.zeros((n0,4),int);jj[:,0]=BN.index(bone);return [name,np.array(cn)+vs*r*np.array(sc),vs,np.c_[vs*0+s,np.ones(n0)],np.array(us),np.full(n0,reg),jj,w,np.array(ts)]
def horn(p0,d0,d1,ln_,r,bone,dark=0,seg=7,sides=7):
    t=np.linspace(0,1,seg+1);d=np.array(d0,float)*(1-t[:,None])+np.array(d1,float)*t[:,None];d/=np.linalg.norm(d,axis=1,keepdims=True);c=np.array(p0,float)+np.r_[[[0,0,0]],np.cumsum((d[1:]+d[:-1])/2*ln_/seg,axis=0)];q=np.cross(d,[.3,.2,1]);q/=np.linalg.norm(q,axis=1,keepdims=True);b=np.cross(d,q);vs=[];ns=[];us=[];ts=[]
    for i in range(seg+1):
        for k in range(sides+1):a=k/sides*2*np.pi;e=q[i]*np.cos(a)+b[i]*np.sin(a);vs.append(c[i]+e*r*max(1-t[i]**1.4,.03));ns.append(e);us.append([((132+k/sides*115) if dark else (262+k/sides*115))/1024,(902+t[i]*112)/1024])
    for i in range(seg):
        for k in range(sides):a=i*(sides+1)+k;f_=a+sides+1;ts+=[[a,f_,a+1],[a+1,f_,f_+1]]
    n0=len(vs);w=np.zeros((n0,4));w[:,0]=1;jj=np.zeros((n0,4),int);jj[:,0]=BN.index(bone);return ['x',np.array(vs),np.array(ns),np.c_[np.tile([0,1.,0],(n0,1)),np.ones(n0)],np.array(us),np.full(n0,3),jj,w,np.array(ts)]
def hm(p0,d0,d1,l_,r,bone,dark=0,**k):
    s=[-1,1,1];m=lambda v:[a*b for a,b in zip(v,s)];b2=bone[:-1]+'r' if bone[-1]=='l' and bone[:-1] in('fp','hp') else bone;return [horn(p0,d0,d1,l_,r,bone,dark,**k),horn(m(p0),m(d0),m(d1),l_,r,b2,dark,**k)]
EY=dict(baer=((.058,.990,1.057),.0165,(.62,.15,.77)),keiler=((.0635,.581,.785),.0135,(.85,.18,.5)),ratte=((.0405,.329,.523),.0125,(.78,.25,.57)),fuchs=((.0378,.8945,.7165),.0112,(.70,.10,.70)))[NAME]
pt=[ball((s*EY[0][0],*EY[0][1:]),EY[1],(s*EY[2][0],*EY[2][1:]),5,0,'eye'+('l' if s>0 else 'r'),'head') for s in(1,-1)];ex=[]
if NAME=='baer':
    ex+=[ball((0,.922,1.212),.030,(0,.18,1),3,128,'nose','head',(1.15,.78,.75))]
    for i in range(5):
        q=(i/4*2-1)*.082*.94;ex+=hm((.21+q,.040,.405+.105*(1.26-.2*abs(i/2-1))),(0,.1,1),(0,-.9,.6),.075,.0115,'fpl',1,seg=5,sides=5)
        ex+=hm((.205+q*.95,.036,-.43+.11*(1.24-.2*abs(i/2-1))),(0,.1,1),(0,-.9,.6),.050,.010,'hpl',1,seg=4,sides=5)
elif NAME=='keiler':ex+=hm((.040,.425,.915),(.9,.15,.25),(.05,1,-.45),.150,.0145,'head')+hm((.044,.445,.905),(.9,.0,.2),(.25,1,-.2),.075,.0135,'head')
elif NAME=='ratte':
    ex+=[ball((0,.270,.678),.0135,(0,.1,1),3,128,'nose','head',(1.1,.85,.8))]+hm((.0055,.252,.655),(0,-1,.15),(0,-1,-.3),.032,.0065,'head',seg=3,sides=5)
    for q in(-.032,-.011,.011,.032):ex+=hm((.105+q,.010,.294-abs(q)*.25),(0,.1,1),(0,-.9,.6),.016,.0035,'fpl',seg=3,sides=4)+hm((.140+q,.010,-.100-abs(q)*.3),(0,.1,1),(0,-.9,.6),.018,.004,'hpl',seg=3,sides=4)
else:ex+=[ball((0,.8515,.876),.0125,(0,.12,1),3,128,'nose','head',(1.1,.85,.75))]
if ex:   # Kleinteile zu einem Stück verbinden
    b=0;ts=[]
    for q in ex:ts.append(q[8]+b);b+=len(q[1])
    pt.append(['nose']+[np.concatenate([q[i] for q in ex]) for i in range(1,8)]+[np.concatenate(ts)])
JT=dict(baer=dict(body=[0,.76,.12],hips=[0,.78,-.22],neck=[0,.86,.50],head=[0,.95,.82],t1=[0,.82,-.74],t2=[0,.74,-.82],fu=[.19,.74,.36],fl=[.215,.365,.33],fp=[.21,.10,.355],hu=[.18,.68,-.46],hl=[.21,.345,-.36],hp=[.205,.11,-.49]),
 keiler=dict(body=[0,.58,.12],hips=[0,.58,-.16],neck=[0,.62,.40],head=[0,.565,.60],t1=[0,.63,-.51],t2=[0,.50,-.585],fu=[.11,.52,.26],fl=[.115,.265,.235],fp=[.112,.07,.255],hu=[.105,.52,-.35],hl=[.118,.282,-.285],hp=[.112,.07,-.365]),
 ratte=dict(body=[0,.29,.05],hips=[0,.30,-.08],neck=[0,.295,.27],head=[0,.305,.41],t1=[0,.255,-.41],t2=[0,.105,-.68],fu=[.09,.23,.20],fl=[.105,.10,.18],fp=[.105,.028,.225],hu=[.12,.23,-.23],hl=[.14,.09,-.15],hp=[.135,.03,-.265]),
 fuchs=dict(body=[0,.68,.10],hips=[0,.69,-.18],neck=[0,.70,.34],head=[0,.86,.58],t1=[0,.715,-.50],t2=[0,.60,-.68],fu=[.08,.64,.27],fl=[.08,.43,.178],fp=[.076,.065,.22],hu=[.076,.60,-.36],hl=[.082,.415,-.278],hp=[.075,.24,-.45]))[NAME]
_p=pack
def pack(path,parts,bones,meta,scale):
    _p(path,parts,bones,meta,scale);b=bytearray(open(path,'rb').read());hl=struct.unpack('<I',b[4:8])[0];v=np.frombuffer(b,np.int8,offset=8+hl).copy();n=sum(len(q[1]) for q in parts);v=v[:n*28].reshape(n,28);v[:len(ln),11]=np.clip(np.round(ln/.1*127),0,127);b[8+hl:8+hl+n*28]=v.tobytes();open(path,'wb').write(b)
pack(OUT+NAME+'.bin',[('fell',p,nn,np.c_[cb,np.ones(len(p))],U2,np.full(len(p),1),j,w4,T)]+[tuple(q) for q in pt],BN,dict(j=JT),1.45);print(NAME,round(time.time()-T0,1),'s')
