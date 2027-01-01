"""Werkzeuge für bewegte Szenen: Hintergrund als Relief, Figurenfolgen, Feuer, Funken, Staub, Himmel passend zur Kamera."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import szenen as S,film as F,bpy,json,math,time,numpy as np
from mathutils import Vector,Matrix
FPS=24;FOL='/tmp/w/folge';AUS=os.environ.get('BILD','/tmp/w/film/b');os.makedirs(AUS,exist_ok=True)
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
_nr=[0]
def fig(id,f,pos,dreh,gr=1,**k):
    F.FIG=FOL;L=F.figur(f'{id}_{f:03d}',pos,dreh,gr,**k)
    for o in L: _nr[0]+=1;o['fig']=1;o['bau']=_nr[0]
    return L
_ti={}
def tief(id,f):
    """tiefster Punkt der Figur: negativ, wenn ein Fuß im Boden steckt"""
    if (id,f) not in _ti:
        d=open(f'{FOL}/{id}_{f:03d}.bin','rb').read();_ti[id,f]=min(float(np.frombuffer(d,np.float32,q['P'][1],q['P'][0])[1::3].min()) for q in json.load(open(f'{FOL}/{id}_{f:03d}.json')))
    return _ti[id,f]
def unscharf(): r=bpy.context.scene.render;r.fps=FPS;r.use_motion_blur=True;r.motion_blur_shutter=.5;r.motion_blur_position='CENTER'
def _ort(o): n=len(o.data.vertices);a=np.empty(n*3,np.float32);o.data.vertices.foreach_get('co',a);M=np.array(o.matrix_world);return a.reshape(-1,3)@M[:3,:3].T+M[:3,3]
def _figs(vor): return [o for o in bpy.data.objects if o not in vor and 'fig' in o.keys() and o.type=='MESH']
def _kam(): c=bpy.context.scene.camera;return np.array(Matrix.Translation(c.location)@c.rotation_euler.to_matrix().to_4x4())
def merke(vor): bpy.context.view_layer.update();return _kam(),{o['nr']:_ort(o) for o in _num(vor)}
def _num(vor):
    """Figuren in der Reihenfolge des Aufbaus nummerieren"""
    # Staub und Rauch (zur) bleiben außen vor: sie springen beim Neustart und sind ohnehin weich
    L=sorted((o for o in _figs(vor) if 'zur' not in o.keys()),key=lambda o:o['bau'])
    for i,o in enumerate(L): o['nr']=i
    return L
def wege(vor,dann,df):
    """Geschwindigkeit je Punkt, so wie die Kamera sie sieht: Mitgehende Körper bleiben scharf, Beine und Klingen verwischen"""
    K1,D=dann;bpy.context.view_layer.update();K0=_kam();R=K0@np.linalg.inv(K1)
    for o in _num(vor):
        q=D.get(o['nr']);p=_ort(o)
        if q is None or len(q)!=len(p): continue
        v=(q@R[:3,:3].T+R[:3,3]-p)*FPS*df;n=np.linalg.norm(v,axis=1,keepdims=True);v=v*np.minimum(1,14/(n+1e-6));v=v@np.linalg.inv(np.array(o.matrix_world)[:3,:3]).T
        a=o.data.attributes.new('velocity','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',v.astype(np.float32).ravel())
def maul(f,pos,dreh,gr): FM=F;FM.FIG=FOL;return S.maul(f'drache_{f:03d}',pos,dreh,gr)

def funken(P,V,t,gr=.03,farbe=(1,.38,.08),st=60,fall=4.):
    """Funkenflug: Startpunkte P, Geschwindigkeiten V, t Sekunden nach dem Start; alles in einem Netz, in Flugrichtung gestreckt"""
    P=np.asarray(P,float);V=np.asarray(V,float);w=V+np.array([0,0,-fall])*t;Q=P+V*t+np.array([0,0,-.5*fall*t*t]);n=np.linalg.norm(w,axis=1,keepdims=True)+1e-6;w=w/n;a=np.cross(w,[.3,.8,.5]);a/=np.linalg.norm(a,axis=1,keepdims=True)+1e-6;b=np.cross(w,a);g=gr*np.random.default_rng(3).uniform(.4,1.3,(len(P),1));l=g*(1+np.minimum(n,8)*.8)
    X=np.stack([Q+w*l,Q-w*l,Q+a*g*.5,Q-a*g*.5,Q+b*g*.5,Q-b*g*.5],1).reshape(-1,3);F_=np.array([[0,2,4],[0,4,3],[0,3,5],[0,5,2],[1,4,2],[1,3,4],[1,5,3],[1,2,5]]);I=(F_[None]+np.arange(len(P))[:,None,None]*6).reshape(-1,3);o=F.netz('funken',X,I,mat=F.einfach((0,0,0),1,0,(farbe,st)));o.visible_shadow=False;o.visible_diffuse=False;return o
_sm=_sm if "_sm" in globals() else [None];_st={}
def staub(x,y,z,r,a,farbe=(.20,.115,.07),seed=0):
    """weiche Staubwolke, immer zur Kamera gedreht"""
    k=round(a,1)
    if k<=0: return
    if k not in _st or _st[k].name not in bpy.data.materials:
        m=F.N('staub');p=m.n('TexCoord').outputs['Object'];l=m.n('VectorMath',operation='LENGTH');m.set(l.inputs[0],p);f=m.math('MULTIPLY',m.rampe(l.outputs['Value'],[(0,(1,)*3),(1,(0,0,0))]),m.math('MULTIPLY',m.rampe(m.rausch(2.2,5,.6,p),[(.32,(0,)*3),(.7,(1,)*3)]),k));e=m.n('Emission');e.inputs[0].default_value=(*farbe,1);tr=m.n('BsdfTransparent');mx=m.n('MixShader');m.set(mx.inputs[0],f);m.set(mx.inputs[1],tr.outputs[0]);m.set(mx.inputs[2],e.outputs[0]);_st[k]=m.fertig(mx.outputs[0]);_st[k].use_fake_user=True
    w=np.linspace(0,2*np.pi,20,endpoint=False);P=np.concatenate([[[0,0,0]],np.stack([np.cos(w),np.sin(w),w*0],1)]);o=F.netz('staub',P,[[0,1+i,1+(i+1)%20] for i in range(20)],mat=_st[k]);o['zur']=1;o.location=(x,y,z);o.scale=(r,r,r);o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=False;return o
def zurkamera(objs):
    q=bpy.context.scene.camera.rotation_euler.to_quaternion()
    for i,o in enumerate(objs):
        if 'zur' in o.keys(): o.rotation_mode='QUATERNION';o.rotation_quaternion=q@Matrix.Rotation(i*1.3,3,'Z').to_quaternion()
import entwickeln as E,stimmung as ST
_hz={};_him=E.himmel;BLICK={};ZT=[1]   # ZT: so viel weiter weg steht der Hintergrund, für den Dunst zurückrechnen
def blick(): d=bpy.context.scene.camera.rotation_euler.to_quaternion()@Vector((0,0,-1));BLICK['gier']=math.atan2(d.x,d.y)
def himmel(H,W,v,horiz=.55,*a,**k):
    """einmal groß malen, dann den Ausschnitt nehmen, der zur Neigung und Drehung der Kamera passt"""
    G=1.6;h,w=int(H*G),int(W*G)
    if (h,w) not in _hz: _hz[h,w]=_him(h,w,v,horiz,*a,**k)
    c=bpy.context.scene.camera;d=c.matrix_world.to_quaternion()@Vector((0,0,-1)) if False else c.rotation_euler.to_quaternion()@Vector((0,0,-1));f=c.data.lens/36
    hy=.5+d.z/math.hypot(d.x,d.y)*f*W/H;gi=math.atan2(d.x,d.y);BLICK.setdefault('gier',gi);ox=int(np.clip(w*.5-W*.5+(gi-BLICK['gier'])*f*W,0,w-W));oy=int(np.clip(horiz*h-hy*H,0,h-H));return _hz[h,w][oy:oy+H,ox:ox+W].copy()
E.himmel=himmel;ST.himmel=himmel;E.AUS='/tmp/w/film';_alt=ST.fertig
def rechne(nm,stimmung):
    br=int(os.environ.get('BR',960));os.environ.setdefault('GR','1');F.AUS='/tmp/w/film';F.rechne(nm,int(os.environ.get('PR',6)),br,br*9//16)
    q=dict(np.load(f'/tmp/w/film/{nm}.npz'));z_=q['z'];q['z']=np.where((z_>45)&(z_<1e8),z_/ZT[0],z_) if ZT[0]!=1 else z_;q['z'][q['z']>330]=1e10;np.savez(f'/tmp/w/film/{nm}.npz',**q)
    ST.fertig=lambda name,sky,*a,**kw:_alt(nm,sky,*a,**kw);ST.S[stimmung]();os.replace(f'/tmp/w/film/intro_{nm}.webp',f'{AUS}/{nm}.webp');os.remove(f'/tmp/w/film/intro_{nm}_t.webp');os.remove(f'/tmp/w/film/{nm}.npz')
def raeume(vor):
    for o in [o for o in bpy.data.objects if o not in vor]:
        d=o.data;bpy.data.objects.remove(o)
        if isinstance(d,bpy.types.Mesh) and d.users==0: bpy.data.meshes.remove(d)
    for m in list(bpy.data.materials):
        if m.users==0 and m.name.startswith(('strahl','flamme')): bpy.data.materials.remove(m)
