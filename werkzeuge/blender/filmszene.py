"""Eine Szene als Film: fertiger Hintergrund (platte.py) als Relief, davor bewegte Figuren aus filmfolge.js.
Aufruf: filmszene.py szene von bis [schritt]   Umgebung: BR Breite, PR Proben"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import szenen as S,film as F,bpy,json,math,time,numpy as np
from mathutils import Vector,Matrix
n=sys.argv[1];von,bis=int(sys.argv[2]),int(sys.argv[3]);sch=int(sys.argv[4]) if len(sys.argv)>4 else 1;FPS=24;FOL='/tmp/w/folge';AUS=os.environ.get('BILD','/tmp/w/film/b');os.makedirs(AUS,exist_ok=True)
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))));mix=lambda a,b,u:tuple(p+(q-p)*u for p,q in zip(a,b))
def ruck(t,k,seed=0): return tuple(k*(math.sin(t*5.1+seed+i*2)*.5+math.sin(t*8.7+seed*2+i*3)*.35+math.sin(t*17.3+i)*.2) for i in range(3))
def platte(name):
    """Hintergrund als leuchtendes Relief, von der Kamera der Platte aus gestreut"""
    d=np.load(f'/tmp/w/film/{name}_platte.npz');c=d['c'].astype(np.float32);a=d['a'].astype(np.float32);z=d['z'];H,W=z.shape;p,zi,l=json.load(open(f'/tmp/w/film/{name}_kam.json'));l*=.88
    c=c/np.maximum(a,.02)[...,None]
    im=bpy.data.images.new('pl',W,H,alpha=True,float_buffer=True);im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(np.dstack([c,a])[::-1].astype(np.float32).ravel());im.pack()
    k=3;zz=np.where(z>1e8,400,z);h,w=H//k,W//k;zz=zz[:h*k,:w*k].reshape(h,k,w,k).transpose(0,2,1,3).reshape(h,w,-1);zz=np.median(zz,2);u=(np.arange(w)+.5)*k/W;v=(np.arange(h)+.5)*k/H;U,V=np.meshgrid(u,v)
    M=Matrix.Translation(p)@(Vector(zi)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4();x=(U-.5)*36/l*zz;y=-(V-.5)*36*H/W/l*zz;P=np.stack([x,y,-zz],2).reshape(-1,3);R=np.array(M)[:3,:3];P=P@R.T+np.array(p)
    i=(np.arange(h-1)[:,None]*w+np.arange(w-1)).ravel();I=np.concatenate([np.stack([i,i+w,i+w+1],1),np.stack([i,i+w+1,i+1],1)])
    m=F.N('platte');t=m.n('TexImage');t.image=im;t.interpolation='Linear';t.extension='EXTEND';e=m.n('Emission');m.set(e.inputs[0],t.outputs[0]);tr=m.n('BsdfTransparent');mx=m.n('MixShader');m.set(mx.inputs[0],t.outputs[1]);m.set(mx.inputs[1],tr.outputs[0]);m.set(mx.inputs[2],e.outputs[0])
    uv=np.stack([U.ravel(),V.ravel()],1);o=F.netz('platte',P,I,uv,mat=m.fertig(mx.outputs[0]));
    for q in ('visible_diffuse','visible_glossy','visible_transmission','visible_shadow','visible_volume_scatter'): setattr(o,q,False)
    return o
_sm=[None]
def schatten(x,y,z,r,st=.62):
    """weicher Fleck unter den Füßen"""
    if _sm[0] is None or _sm[0].name not in bpy.data.materials:
        m=F.N('fleck');p=m.n('TexCoord').outputs['Object'];l=m.n('VectorMath',operation='LENGTH');m.set(l.inputs[0],p);f=m.rampe(l.outputs['Value'],[(0,(st,)*3),(.35,(st*.8,)*3),(1,(0,0,0))]);d=m.n('BsdfDiffuse');d.inputs[0].default_value=(0,0,0,1);tr=m.n('BsdfTransparent');mx=m.n('MixShader');m.set(mx.inputs[0],f);m.set(mx.inputs[1],tr.outputs[0]);m.set(mx.inputs[2],d.outputs[0]);_sm[0]=m.fertig(mx.outputs[0])
    a=np.linspace(0,2*np.pi,24,endpoint=False);P=np.concatenate([[[0,0,0]],np.stack([np.cos(a),np.sin(a),a*0],1)]);I=[[0,1+i,1+(i+1)%24] for i in range(24)];o=F.netz('fleck',P,I,mat=_sm[0]);o.matrix_world=Matrix.Translation((x,y,z+.05))@Matrix.Diagonal((r,r,r,1));o.visible_shadow=False;return o
def feuer(a,b,r,st,t,seed=2):
    """Feuerstrahl, dessen Glut vom Maul weg fliegt"""
    o=F.strahl(a,b,r,st,seed)
    for q in o.data.materials[0].node_tree.nodes:
        if q.type=='MAPPING': q.inputs['Location'].default_value=(seed+t*.25,seed*2,-seed-t*3.4)
    return o
def fig(id,f,pos,dreh,gr=1,**k): F.FIG=FOL;return F.figur(f'{id}_{f:03d}',pos,dreh,gr,**k)
def maul(f,pos,dreh,gr): FM=F;FM.FIG=FOL;return S.maul(f'drache_{f:03d}',pos,dreh,gr)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'folge_'+n+'.py')).read())
import entwickeln as E
hz={};him=E.himmel
def himmel(H,W,*a,**k):
    if (H,W) not in hz: hz[H,W]=him(H,W,*a,**k)
    return hz[H,W].copy()
E.himmel=himmel;E.AUS='/tmp/w/film';import stimmung as ST
ST.himmel=himmel
F.neu();S.neu=lambda:None;licht=aufbau();platte(n)
s=bpy.context.scene;c=s.cycles;br=int(os.environ.get('BR',960))
F.AUS='/tmp/w/film';os.environ.setdefault('GR','1')
alt=ST.fertig
for f in range(von,bis,sch):
    t0=time.time();t=f/FPS;vor=set(bpy.data.objects);bild(f,t,licht)
    neu=[o for o in bpy.data.objects if o not in vor];nm=f'{n}_{f:03d}'
    F.rechne(nm,int(os.environ.get('PR',12)),br,br*9//16)
    t1=time.time();q=dict(np.load(f'/tmp/w/film/{nm}.npz'));q['z'][q['z']>330]=1e10;np.savez(f'/tmp/w/film/{nm}.npz',**q)
    def fertig(name,sky,*a,**kw): return alt(nm,sky,*a,**kw)
    ST.fertig=fertig;ST.S[n]();os.replace(f'/tmp/w/film/intro_{nm}.webp',f'{AUS}/{nm}.webp');os.remove(f'/tmp/w/film/intro_{nm}_t.webp');os.remove(f'/tmp/w/film/{nm}.npz')
    for o in neu:
        d=o.data;bpy.data.objects.remove(o)
        if d is not None and d.users==0 and isinstance(d,bpy.types.Mesh): bpy.data.meshes.remove(d)
    for m in list(bpy.data.materials):
        if m.users==0 and m.name.startswith(('strahl','flamme')): bpy.data.materials.remove(m)
    print('BILD',f,round(time.time()-t0,1),'davon nachher',round(time.time()-t1,1),flush=True)
