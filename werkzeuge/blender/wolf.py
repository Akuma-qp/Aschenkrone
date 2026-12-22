# Wolf: Anatomie als weich verschmolzene Muskelformen (Abstandsfeld) -> Netz -> Fellkarte, Knochen, Texturen
import sys;sys.path.insert(0,'/tmp/work/bl')
exec(open('/tmp/work/bl/export.py').read())
import bmesh,rend,time
from skimage.measure import marching_cubes
T0=time.time()
def ell(P,c,r):q=(P-c)/r;k=np.linalg.norm(q,axis=-1);return (k-1)*min(r)*1.0*np.where(k>1,1,1)
def rc(P,a,b,r1,r2,fx=1,fz=1):
    a=np.array(a,float);b=np.array(b,float);S=np.array([fx,1,fz]);p=(P-a)/S;d=(b-a)/S;t=np.clip((p@d)/(d@d),0,1);return (np.linalg.norm(p-t[...,None]*d,axis=-1)-(r1+(r2-r1)*t))*min(fx,1)*min(fz,1)
def sm(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def U(l,k):
    d=l[0]
    for x in l[1:]:d=sm(d,x,k)
    return d
def groups(P0):
    P=P0.copy();P[...,0]=np.abs(P[...,0]);g={}
    g['body']=U([ell(P,(0,.625,.20),(.128,.185,.25)),ell(P,(0,.635,.0),(.122,.155,.25)),rc(P,(0,.745,.26),(0,.735,-.10),.062,.055),ell(P,(.07,.60,.30),(.06,.12,.09))],.07)
    g['hips']=U([ell(P,(0,.655,-.20),(.098,.115,.2)),ell(P,(0,.675,-.38),(.112,.135,.17)),rc(P,(0,.735,-.10),(0,.735,-.44),.055,.05)],.07)
    g['neck']=U([rc(P,(0,.70,.34),(0,.865,.575),.135,.096),ell(P,(0,.70,.44),(.118,.15,.12))],.07)
    hd=U([ell(P,(0,.905,.655),(.072,.066,.088)),ell(P,(.045,.875,.66),(.042,.052,.055)),rc(P,(0,.892,.72),(0,.868,.872),.041,.0255,1.05),rc(P,(.028,.866,.71),(.012,.856,.862),.026,.018),ell(P,(.030,.928,.705),(.022,.014,.024)),rc(P,(0,.838,.70),(0,.836,.848),.030,.0145)],.028)
    so=ell(P,(.0455,.908,.742),(.0165,.0125,.017));hd=-sm(-hd,so,.008);hd=sm(hd,ell(P,(0,.8695,.888),(.0185,.0145,.014)),.008)
    e=rc(P,(.045,.950,.632),(.066,1.052,.622),.034,.005,1,.42);e2=rc(P,(.047,.957,.650),(.067,1.040,.632),.025,.003,1,.5);e=-sm(-e,e2,.006);g['head']=sm(hd,e,.018)
    g['fu']=U([ell(P,(.092,.60,.265),(.050,.135,.085)),rc(P,(.098,.54,.27),(.092,.425,.175),.062,.044)],.04)
    g['fl']=U([rc(P,(.092,.435,.18),(.087,.225,.205),.044,.0235),ell(P,(.087,.215,.207),(.026,.03,.027)),rc(P,(.087,.21,.207),(.087,.065,.228),.0225,.0215)],.02)
    toe=lambda z:U([ell(P,(.087,.032,z),(.034,.028,.042))]+[ell(P,(.087+dx,.021,z+dz),(.0125,.019,.025)) for dx,dz in((-.026,.022),(-.009,.038),(.009,.038),(.026,.022))],.008)
    g['fp']=toe(.243)
    g['hu']=U([ell(P,(.083,.575,-.36),(.058,.155,.115)),rc(P,(.09,.52,-.35),(.095,.415,-.275),.075,.050)],.045)
    g['hl']=U([rc(P,(.095,.42,-.28),(.086,.245,-.455),.048,.021),ell(P,(.086,.24,-.462),(.021,.033,.026)),rc(P,(.086,.23,-.462),(.087,.065,-.418),.0225,.0205)],.022)
    g['hp']=toe(-.40)
    g['t1']=rc(P,(0,.725,-.52),(0,.60,-.635),.030,.045);g['t2']=U([rc(P,(0,.60,-.635),(0,.43,-.695),.045,.048),rc(P,(0,.43,-.695),(0,.285,-.695),.048,.012)],.03)
    return g
def sdf(P):
    g=groups(P);tr=U([g['body'],g['hips'],g['neck']],.06);tr=sm(tr,g['head'],.045);f=sm(sm(g['fu'],g['fl'],.02),g['fp'],.014);h=sm(sm(g['hu'],g['hl'],.022),g['hp'],.014);tr=sm(tr,f,.04);tr=sm(tr,h,.045);return sm(tr,sm(g['t1'],g['t2'],.02),.03)
st=.0058;lo=np.array([-.24,-.012,-.80]);hi=np.array([.24,1.09,.93]);n=((hi-lo)/st).astype(int);ax=[lo[i]+np.arange(n[i])*st for i in range(3)];D=np.empty(n,np.float32)
for i in range(0,n[0],8):D[i:i+8]=sdf(np.stack(np.meshgrid(ax[0][i:i+8],ax[1],ax[2],indexing='ij'),-1))
V,F,_,_=marching_cubes(D,0,spacing=(st,)*3);V=V+lo;F=F[:,::-1]
def zup(v):return np.stack([v[:,0],-v[:,2],v[:,1]],-1)
rend.reset();o=rend.mesh('wolf',zup(V),F);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
for p in o.data.polygons:p.use_smooth=True
print('Netz',len(V),round(time.time()-T0,1))
bpy.context.view_layer.objects.active=o;o.select_set(True)
bpy.ops.object.duplicate();l=bpy.context.object;l.name='wolf_low';m=l.modifiers.new('d','DECIMATE');m.ratio=5200/len(F);bpy.ops.object.modifier_apply(modifier='d')
l.data.uv_layers.new(name='u');bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.4,island_margin=.006);bpy.ops.object.mode_set(mode='OBJECT')
uv=l.data.uv_layers[0].data
for d in uv:u,v=d.uv;d.uv=(u*.99+.005,.125+v*.87)
# ---- Farben auf dem dichten Netz
nr=np.array([v.normal[:] for v in o.data.vertices]);N=np.stack([nr[:,0],nr[:,2],-nr[:,1]],-1);X,Y,Z=V.T;aX=np.abs(X);g=groups(V);gm=np.stack(list(g.values()),1);gi=np.array(list(g))[gm.argmin(1)]
rng=np.random.default_rng(1)
S=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
C_=lambda *a:np.array(a,float)
cream=C_(.80,.73,.62);grey=C_(.52,.49,.45);dark=C_(.20,.185,.175);tan=C_(.62,.50,.37)
c=np.tile(grey,(len(V),1))
def mixc(to,k):
    global c;c=c+(to-c)*np.clip(k,0,1)[:,None]
legs=np.isin(gi,['fu','fl','fp','hu','hl','hp']);low=np.isin(gi,['fl','fp','hl','hp']);head=gi=='head';tail=np.isin(gi,['t1','t2'])
wob=np.sin(Z*38+np.sin(Y*31)*2)*.02+np.sin(Z*17+Y*23)*.02
mixc(tan,S(.60,.70,Y+wob)*(~head)*(1-S(.72,.80,Y))*.55)
mixc(dark,S(.70,.79,Y+wob+N[:,1]*.02)*(~head)*(~tail)*.85);mixc(dark,S(.12,.40,Z)*S(.62,.76,Y+wob)*(1-S(.50,.58,Z))*.35*(~head))
mixc(cream,S(.55,.44,Y+wob)*(~low)*(~tail)*.8);mixc(cream,(N[:,1]<-.35)*.7*(~head)*(~tail));mixc(cream,low*.72);mixc(tan,low*(N[:,2]>.4)*.35)
mixc(cream,(gi=='neck')*S(.70,.60,Y+wob)*.8)
# Kopf: graue Stirn, helle Wangen und Schnauzenseiten, dunkle Lippenlinie
mixc(tan,head*.45);mixc(dark,head*S(.918,.955,Y)*(Z<.72)*.55);mixc(cream,head*S(.892,.866,Y)*.95);mixc(cream,head*np.exp(-(((aX-.030)/.012)**2+((Y-.932)/.008)**2+((Z-.722)/.02)**2))*.8);mixc(dark,head*(Z>.72)*S(.010,.0,aX)*S(.87,.89,Y)*.45)
mixc(C_(.06,.05,.05),head*np.exp(-((aX-.0455)/.021)**2-((Y-.908)/.0125)**2-((Z-.742)/.028)**2)*1.25)
lipy=.846+(.872-Z)*.04;mixc(C_(.07,.05,.05),head*(Z>.735)*np.exp(-((Y-lipy)/.0035)**2)*.95);nose=head*(Z>.876)*(Y>.853);mixc(C_(.035,.032,.034),nose*1.0)
ear=head*(Y>.965);mixc(dark,ear*(N[:,2]<.1)*.65);mixc(C_(.66,.50,.42),ear*(N[:,2]>.45)*.75)
mixc(dark,(gi=='t2')*S(.38,.31,Y)*.9);mixc(dark,tail*(N[:,2]<-.5)*.4);mixc(C_(.06,.055,.05),(np.isin(gi,['fp','hp']))*(Y<.018)*(np.abs(Z-np.where(Z>0,.285,-.358))<.014)*.9)
c*=(1+rng.normal(0,.05,len(V)))[:,None]
# ---- Textur backen
def bake(kind,name,sam,cage=.012):
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=sam;img=bpy.data.images.new(name,1024,1024);img.colorspace_settings.name='sRGB' if kind=='DIFFUSE' else 'Non-Color'
    l.data.materials.clear();m=bpy.data.materials.new('t');m.use_nodes=True;l.data.materials.append(m);t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=img;m.node_tree.nodes.active=t
    sc.render.bake.use_pass_direct=sc.render.bake.use_pass_indirect=False;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);l.select_set(True);bpy.context.view_layer.objects.active=l
    bpy.ops.object.bake(type=kind,use_selected_to_active=True,cage_extrusion=cage,max_ray_distance=cage*2.5,margin=8);return (np.array(img.pixels).reshape(1024,1024,4)[::-1,:,:3]*255)
a=o.data.color_attributes.new('vc','FLOAT_COLOR','POINT');lin=np.where(c<=.04045,c/12.92,((np.clip(c,0,1)+.055)/1.055)**2.4);a.data.foreach_set('color',np.c_[lin,np.ones(len(c))].astype(np.float32).ravel())
m=bpy.data.materials.new('f');m.use_nodes=True;q=m.node_tree.nodes.new('ShaderNodeAttribute');q.attribute_name='vc';m.node_tree.links.new(q.outputs['Color'],m.node_tree.nodes['Principled BSDF'].inputs['Base Color']);o.data.materials.append(m)
f=bake('DIFFUSE','f',1);ao=bake('AO','a',24)[...,0]/255;f=f*(.5+.5*ao)[...,None]
# Augen, Nase im unteren Streifen (v<.125 -> y 896..1024)
f[896:]=0;yy,xx=np.mgrid[0:128,0:128];x=(xx-63.5)/64;y=(yy-63.5)/64;r=np.hypot(x,y);an=np.arctan2(y,x);ir=np.stack([np.full_like(r,196),np.full_like(r,140),np.full_like(r,52)],-1)*(.72+.28*np.sin(an*29+2*np.sin(an*7)))[...,None]*np.where(r>.62,.35,1)[...,None];ir[r<.26]=6;ir[r>.72]=[20,14,10];gl=np.hypot(x+.22,y+.26)<.11;ir[gl]=245;f[896:,:128]=ir;f[896:,128:256]=[20,18,19]
nm=np.zeros((1024,1024,3),np.uint8);nm[...]=[128,128,255]
Image.fromarray(np.clip(f,0,255).astype(np.uint8)).save(OUT+'wolf_f.webp',quality=88,method=6);Image.fromarray(nm).resize((8,8)).save(OUT+'wolf_n.webp',lossless=True)
# ---- Fell: Länge und Kämmrichtung je Punkt
vi,p,nn,tg,uv2,T=split(l);p=yup(p);nn=yup(nn);gg=groups(p);kk=list(gg);GM=np.stack([gg[k] for k in kk],1);G1=np.array(kk)[GM.argmin(1)]
LEN=dict(body=.052,hips=.048,neck=.078,head=.018,fu=.036,fl=.012,fp=.006,hu=.038,hl=.012,hp=.006,t1=.060,t2=.070)
w=np.exp(-(GM-GM.min(1,keepdims=True))/.022);w/=w.sum(1,keepdims=True);ln=(w*np.array([LEN[k] for k in kk])).sum(1);hd=G1=='head';ax_=np.abs(p[:,0])
ln*=np.where(hd,np.interp(p[:,2],[.60,.66,.72,.80,.88],[1.9,1.5,.55,.30,.12]),1);ln[hd&(p[:,1]>.965)]=.007;ln[hd&(np.linalg.norm(np.c_[ax_,p[:,1:]]-[.0455,.908,.742],axis=1)<.024)]=.0012;ln[hd&(p[:,2]>.874)&(p[:,1]>.85)]=0;ln+= (w[:,kk.index('body')]+w[:,kk.index('neck')])*np.clip((p[:,1]-.72)/.1,0,1)*.014+np.where((p[:,1]<.56)&(G1=='body'),.02,0)
cb=np.tile([0,-.5,-1.],(len(p),1));cb[np.isin(G1,['fl','hl','fp','hp'])]=[0,-1,-.15];cb[np.isin(G1,['fu','hu'])]=[0,-1,-.6];cb[hd]=[0,-.1,-1];cb[hd&(p[:,1]>.965)]=[0,1,-.1];cb[np.isin(G1,['t1','t2'])]=[0,-1,-.35];cb[G1=='neck']=[0,-.75,-.8];cb[:,0]=np.sign(p[:,0])*np.where(hd,.5,.12)
cb-=nn*(cb*nn).sum(1,keepdims=True);cb/=np.linalg.norm(cb,axis=1,keepdims=True)+1e-9
# ---- Knochen
BN=['body','hips','neck','head','t1','t2']+[a+s for a in('fu','fl','fp','hu','hl','hp') for s in'lr'];W=np.zeros((len(p),19))
w2=np.exp(-(GM-GM.min(1,keepdims=True))/.013);w2/=w2.sum(1,keepdims=True);side=p[:,0]>0
for i,k in enumerate(kk):
    if k+'l' in BN:W[side,BN.index(k+'l')]+=w2[side,i];W[~side,BN.index(k+'r')]+=w2[~side,i]
    else:W[:,BN.index(k)]+=w2[:,i]
j,w4=top4(W);U2=np.c_[uv2[:,0],1-uv2[:,1]]
def ball(cn,r,dirv,reg,u0,name,bone,sc=(1,1,1),sg=12,rg_=8):
    vs=[];us=[];ts=[];d=np.array(dirv,float);d/=np.linalg.norm(d);s=np.cross([0,1,0],d);s/=np.linalg.norm(s);up=np.cross(d,s)
    for a in range(rg_+1):
        th=a/rg_*np.pi*.62
        for b in range(sg):ph=b/sg*2*np.pi;vs.append(d*np.cos(th)+(s*np.cos(ph)+up*np.sin(ph))*np.sin(th));us.append([(u0+64+np.cos(ph)*62*min(1,th/1.25))/1024,(960-np.sin(ph)*62*min(1,th/1.25))/1024])
    for a in range(rg_):
        for b in range(sg):i=a*sg+b;k=a*sg+(b+1)%sg;ts+=[[i,i+sg,k],[k,i+sg,k+sg]]
    vs=np.array(vs);n0=len(vs);w=np.zeros((n0,4));w[:,0]=1;jj=np.zeros((n0,4),int);jj[:,0]=BN.index(bone);return (name,np.array(cn)+vs*r*np.array(sc),vs,np.c_[vs*0+s,np.ones(n0)],np.array(us),np.full(n0,reg),jj,w,np.array(ts))
pt=[ball((s*.0405,.9075,.7365),.0118,(s*.72,.10,.70),5,0,'eye'+('l' if s>0 else 'r'),'head') for s in(1,-1)]+[ball((0,.8715,.886),.0165,(0,.12,1),3,128,'nose','head',(1.1,.82,.75))]
body=['fell',p,nn,np.c_[cb,np.ones(len(p))],U2,np.full(len(p),1),j,w4,T]
jt=dict(body=[0,.68,.10],hips=[0,.70,-.18],neck=[0,.71,.36],head=[0,.875,.60],t1=[0,.725,-.52],t2=[0,.60,-.635],fu=[.092,.64,.27],fl=[.092,.43,.178],fp=[.087,.065,.228],hu=[.088,.60,-.36],hl=[.095,.415,-.278],hp=[.086,.24,-.46])
_p=pack
def pack(path,parts,bones,meta,scale=2.0):
    _p(path,parts,bones,meta,scale);b=bytearray(open(path,'rb').read());hl=struct.unpack('<I',b[4:8])[0];v=np.frombuffer(b,np.int8,offset=8+hl).copy();n=sum(len(q[1]) for q in parts);v=v[:n*28].reshape(n,28);v[len(parts[0][1])*0:len(ln),11]=np.clip(np.round(ln/.1*127),0,127);b[8+hl:8+hl+n*28]=v.tobytes();open(path,'wb').write(b)
pack(OUT+'wolf.bin',[tuple(body)]+pt,BN,dict(j=jt),1.2);print(round(time.time()-T0,1),'s')
