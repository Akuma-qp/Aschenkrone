"""Werkzeugkasten für die gerechneten Intro-Bilder (Cycles).
Koordinaten: x rechts, y nach hinten, z hoch. Figuren schauen ohne Drehung zur Kamera (-y).
Umgebung: SPIEL = Ordner des Spiels (modelle/), FIG = Ordner mit den Figuren aus figuren.js, AUS = Zielordner."""
import bpy,numpy as np,json,struct,os,math,sys,time
from mathutils import Matrix,Vector
SPIEL=os.environ.get('SPIEL','/tmp/w/alles');FIG=os.environ.get('FIG','/tmp/w/fig');AUS=os.environ.get('AUS','/tmp/w/film')
MOD=SPIEL+'/modelle/'
_img={};_mat={};_nat=None;_natm={}

def neu():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _img.clear();_mat.clear();_natm.clear();_bm.clear();_nm.clear()
    s=bpy.context.scene;s.render.engine='CYCLES';w=bpy.data.worlds.new('W');s.world=w
    s.view_settings.view_transform='Raw';return s

def bild(name):
    if name not in _img:
        i=bpy.data.images.load(MOD+name+'.webp');i.colorspace_settings.name='Non-Color';_img[name]=i
    return _img[name]

class N:
    """kleine Hilfe zum Bauen von Materialien"""
    def __init__(s,name,ausg=True):
        s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.t=s.m.node_tree;s.t.nodes.clear()
        s.o=s.t.nodes.new('ShaderNodeOutputMaterial') if ausg else None
    def n(s,typ,**k):
        x=s.t.nodes.new('ShaderNode'+typ)
        for a,b in k.items(): setattr(x,a,b)
        return x
    def set(s,ein,v):
        if hasattr(v,'is_output'): s.t.links.new(v,ein)
        else: ein.default_value=v
    def math(s,op,a,b=0.0,clamp=False):
        x=s.n('Math',operation=op,use_clamp=clamp);s.set(x.inputs[0],a);s.set(x.inputs[1],b);return x.outputs[0]
    def mul(s,a,b,typ='MULTIPLY',f=1.0):
        x=s.n('MixRGB',blend_type=typ);s.set(x.inputs[0],f);s.set(x.inputs[1],a);s.set(x.inputs[2],b);return x.outputs[0]
    def rampe(s,f,pkt):
        x=s.n('ValToRGB');s.set(x.inputs[0],f);e=x.color_ramp.elements
        while len(e)<len(pkt): e.new(.5)
        for i,(p,c) in enumerate(pkt): e[i].position=p;e[i].color=(*c,1) if hasattr(c,'__len__') else (c,c,c,1)
        return x.outputs[0]
    def rausch(s,sc,det=6,rau=.55,vec=None,verz=0):
        x=s.n('TexNoise');x.inputs['Scale'].default_value=sc;x.inputs['Detail'].default_value=det;x.inputs['Roughness'].default_value=rau;x.inputs['Distortion'].default_value=verz
        if vec is not None: s.set(x.inputs['Vector'],vec)
        return x.outputs[0]
    def attr(s,name,aus='Color'):
        return s.n('Attribute',attribute_name=name).outputs[aus]
    def bsdf(s,**k):
        b=s.n('BsdfPrincipled')
        for a,v in k.items(): s.set(b.inputs[a.replace('_',' ')],v)
        return b
    def fertig(s,sh,vol=None,disp=None):
        if sh is not None: s.t.links.new(sh,s.o.inputs[0])
        if vol is not None: s.t.links.new(vol,s.o.inputs[1])
        if disp is not None: s.t.links.new(disp,s.o.inputs[2])
        return s.m

def netz(name,P,I,uv=None,attrs=None,nor=None,mat=None,glatt=True):
    me=bpy.data.meshes.new(name);F=np.asarray(I,np.int32).reshape(-1,3)
    me.vertices.add(len(P));me.vertices.foreach_set('co',np.asarray(P,np.float32).ravel())
    me.loops.add(F.size);me.loops.foreach_set('vertex_index',F.ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,F.size,3))
    if glatt: me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    if uv is not None:
        l=me.uv_layers.new(name='uv');q=np.asarray(uv,np.float32)[F.ravel()].copy();q[:,1]=1-q[:,1];l.data.foreach_set('uv',q.ravel())
    for k,v in (attrs or {}).items():
        v=np.asarray(v,np.float32)
        if v.ndim==2:
            a=me.attributes.new(k,'FLOAT_COLOR','POINT');a.data.foreach_set('color',np.hstack([v,np.ones((len(v),1),np.float32)]).ravel())
        else: a=me.attributes.new(k,'FLOAT','POINT');a.data.foreach_set('value',v)
    me.update()
    if nor is not None:
        n=np.asarray(nor,np.float32);n=n/np.maximum(1e-5,np.linalg.norm(n,axis=1,keepdims=True));me.normals_split_custom_set_from_vertices(n.tolist())
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
    if mat: me.materials.append(mat)
    return o

def _um(a): return np.stack([a[:,0],-a[:,2],a[:,1]],1)
def lage(o,pos=(0,0,0),dreh=0,gr=1,neig=(0,0)):
    o.matrix_world=Matrix.Translation(pos)@Matrix.Rotation(dreh,4,'Z')@Matrix.Rotation(neig[0],4,'X')@Matrix.Rotation(neig[1],4,'Y')@Matrix.Scale(gr,4);return o

def _gesicht(tex,skin,ge):
    """Haut samt Lippen, Brauen, Wimpern und Schminke zu einem Bild rechnen (wie der Shader im Spiel)"""
    from PIL import Image
    t=np.asarray(Image.open(MOD+tex+'_f.webp').convert('RGB'),np.float32)/255;H,W=t.shape[:2];l=t*t*np.asarray(skin,np.float32)
    gt=np.asarray(Image.open(MOD+'gesicht.webp').convert('RGB'));gh,gw=gt.shape[0]//2,gt.shape[1]//3
    x0,y0,x1,y1=[int(round(v)) for v in (.109375*W,.06640625*H,(.109375+.28125)*W,(.06640625+.2109375)*H)]
    def q(i): 
        r=int(ge['y'])*gh;return np.asarray(Image.fromarray(gt[r:r+gh,i*gw:(i+1)*gw]).resize((x1-x0,y1-y0),Image.LANCZOS),np.float32)/255
    g,h,k=q(0),q(1),q(2);L=l[y0:y1,x0:x1].copy();tx=t[y0:y1,x0:x1].sum(2,keepdims=True)*.34
    mix=lambda a,b,f:a*(1-f)+b*f
    li,mk,ls,br=[np.asarray(ge[a],np.float32) for a in ('li','mk','ls','br')];c=lambda a,i:a[...,i:i+1]
    L=mix(L,li[:3]**2*np.clip(.35+tx*1.35,.4,1.25),c(g,0)*li[3]);L=L*mix(np.ones(3),np.array([.52,.36,.27]),c(g,1)*mk[0]);L=mix(L,np.array([.035,.016,.010]),c(g,2)*mk[1])
    L=L*mix(np.ones(3),np.array([.66,.27,.24]),c(h,0)*mk[2]);L=mix(L,L*1.3+.02,c(h,1)*mk[2]);L=mix(L,ls[:3]**2,c(k,2)*ls[3])
    f=np.clip((c(k,0)-br[3]+.16)/.32,0,1);f=f*f*(3-2*f);L=mix(L,br[:3]**2,f*.9);L=mix(L,np.array([.022,.012,.010]),c(k,1)*.88);l[y0:y1,x0:x1]=L
    im=bpy.data.images.new('gesicht',W,H,float_buffer=True);im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(np.concatenate([l[::-1],np.ones((H,W,1),np.float32)],2).astype(np.float32).ravel());im.pack();return im

def _figmat(tex,art,haut=None,glut=0,ton=(1,1,1)):
    key=(tex,art,glut,ton) if haut is None else None
    if key in _mat and key: return _mat[key]
    m=N(tex+art);tf=m.n('TexImage',image=bild(tex+'_f') if haut is None else haut).outputs[0];ntex=m.n('TexImage',image=bild(tex+'_n')).outputs[0]
    c=m.attr('farbe');l=m.mul(m.mul(tf,tf),c) if haut is None else tf
    if ton!=(1,1,1): l=m.mul(l,(*ton,1))
    s3=m.n('SeparateColor');m.set(s3.inputs[0],ntex)
    if art=='haar':
        ao=m.attr('ao','Fac');l=m.mul(l,m.rampe(ao,[(0,.3),(1,1)]))
        b=m.bsdf(Base_Color=l,Roughness=.42,Specular_IOR_Level=.35,Anisotropic=.6);t=m.n('BsdfTransparent')
        al=m.math('GREATER_THAN',s3.outputs[2],.34);x=m.n('MixShader');m.set(x.inputs[0],al);m.t.links.new(t.outputs[0],x.inputs[1]);m.t.links.new(b.outputs[0],x.inputs[2]);r=m.fertig(x.outputs[0])
    else:
        # Kanaldreher: Normalen im Spiel nach WebGL (V nach unten), Blender rechnet V nach oben
        z=m.n('CombineColor');m.set(z.inputs[0],s3.outputs[0]);m.set(z.inputs[1],m.math('SUBTRACT',1,s3.outputs[1]));m.set(z.inputs[2],1.0)
        nm=m.n('NormalMap');nm.inputs[0].default_value=.8;m.set(nm.inputs[1],z.outputs[0])
        if art=='haut': b=m.bsdf(Base_Color=l,Roughness=.48,Normal=nm.outputs[0],Subsurface_Weight=.12,Subsurface_Scale=.012,Subsurface_Radius=(1,.35,.2))
        elif art=='metall':
            h=m.n('RGBToBW');m.set(h.inputs[0],tf);hell=m.rampe(h.outputs[0],[(.5,0),(.66,1)]);b=m.bsdf(Base_Color=l,Metallic=hell,Roughness=m.rampe(h.outputs[0],[(.5,.6),(.75,.28)]),Normal=nm.outputs[0])
        elif art=='auge': fa=(*glut[0],1) if isinstance(glut,tuple) else l;b=m.bsdf(Base_Color=l,Roughness=.06,Emission_Color=fa,Emission_Strength=glut[1] if isinstance(glut,tuple) else glut)
        else: b=m.bsdf(Base_Color=l,Roughness=.72,Specular_IOR_Level=.3,Normal=nm.outputs[0])
        r=m.fertig(b.outputs[0])
    if key: _mat[key]=r
    return r

WEHEN=None
def figur(id,pos=(0,0,0),dreh=0,gr=1,neig=(0,0),glut=0,ton=(1,1,1),ohne=(),fluegel=0):
    """Figur aus figuren.js einsetzen; gibt die Liste der Objekte zurück"""
    T=json.load(open(f'{FIG}/{id}.json'));d=open(f'{FIG}/{id}.bin','rb').read();out=[]
    augen=None
    for i,t in enumerate(T):
        if t['tex'] in ohne: continue
        a=lambda k,n=1,ty=np.float32:np.frombuffer(d,ty,t[k][1],t[k][0]).reshape((-1,n) if n>1 else -1)
        P,Nn,U,C,K,A,I=_um(a('P',3)),_um(a('N',3)),a('U',2),a('C',3),a('K'),a('A'),a('I',1,np.uint32).reshape(-1,3)
        if np.linalg.norm(P.max(0)-P.min(0))<1e-4: continue
        if (K==5).any(): augen=P[K==5]
        # Linkshänder sind im Spiel gespiegelt: Umlaufsinn der Dreiecke zurückdrehen
        if (np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]])*Nn[I].sum(1)).sum()<0: I=I[:,::-1]
        if fluegel and t['tex'].startswith('rs_tier'):
            # Flügel ausbreiten: jede Seite um ihre Schulter nach außen drehen, zur Spitze hin mehr, und verlängern
            P=P.copy();Nn=Nn.copy();zo=P[:,2].max()
            for q in (-1,1):
                w=P[:,0]*q>=0;px,pz=q*.10,zo-.12;u=np.clip((pz-P[w,2])/(zo-P[:,2].min()),0,1);a=-q*fluegel*(.72+.5*u);dx,dz=(P[w,0]-px)*1.55,(P[w,2]-pz)*1.55;P[w,0]=px+dx*np.cos(a)+dz*np.sin(a);P[w,2]=pz-dx*np.sin(a)+dz*np.cos(a);n=Nn[w];Nn[w]=np.stack([n[:,0]*np.cos(a)+n[:,2]*np.sin(a),n[:,1],-n[:,0]*np.sin(a)+n[:,2]*np.cos(a)],1)
        if WEHEN and 'umhang' in t['tex']:   # Umhang im Wind: (Stärke, Zeit, Versatz); um die Schulterlinie nach hinten drehen, mit laufenden Wellen
            sk,ze,vs=WEHEN;P=P.copy();Nn=Nn.copy();zo=P[:,2].max();oben=P[P[:,2]>zo-.12].mean(0);tf=np.clip((zo-P[:,2])/1.15,0,1);w=sk*(.55*tf**.5+.75*tf)+.16*sk*np.sin(tf*5.5-ze*15+vs+P[:,0]*2.2)*tf
            y,z=P[:,1]-oben[1],P[:,2]-zo;c,s_=np.cos(w),np.sin(w);P[:,1]=oben[1]+y*c-z*s_;P[:,2]=zo+y*s_+z*c;P[:,0]+=.10*sk*tf*np.sin(tf*4-ze*11+vs*1.7);y,z=Nn[:,1].copy(),Nn[:,2].copy();Nn[:,1]=y*c-z*s_;Nn[:,2]=y*s_+z*c
        kf=np.rint(K[I[:,0]])
        for k in np.unique(kf):
            F=I[kf==k];v,inv=np.unique(F.ravel(),return_inverse=True);haut=None;art='haar' if t.get('haar') or k==4 else 'haut' if k==0 and t['tex'] in('mensch','frau','kleid','kleid_m') else 'metall' if k==3 else 'auge' if k==5 else 'stoff'
            if t.get('fell') and k<3: _fell(P[F],Nn[F],T_uv=U[F],C=C[F]**2,tex=t['tex'],lang=t['fell'],lage_=(pos,dreh,gr,neig),out=out,auge=augen)
            if art=='haut' and t.get('ge'): haut=_gesicht(t['tex'],C[v[0]]**2,t['ge'])
            o=netz(f'{id}{i}_{int(k)}',P[v],inv,U[v],{'farbe':C[v]**2,'ao':A[v]},Nn[v],_figmat(t['tex'],art,haut,glut,ton));out.append(lage(o,pos,dreh,gr,neig))
    return out

def _fell(P,Nn,T_uv,C,tex,lang,lage_,out,n=110000,auge=None):
    """kurze Haare über die Felldreiecke streuen"""
    from PIL import Image
    im=np.asarray(Image.open(MOD+tex+'_f.webp').convert('RGB'),np.float32)/255;H,W=im.shape[:2];rn=np.random.default_rng(3);fl=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1);i=rn.choice(len(P),n,p=fl/fl.sum());a,b=rn.random((2,n));q=a+b>1;a[q]=1-a[q];b[q]=1-b[q];w=np.stack([1-a-b,a,b],1)[...,None]
    p=(P[i]*w).sum(1);no=(Nn[i]*w).sum(1);no/=np.linalg.norm(no,axis=1,keepdims=True)+1e-6;uv=(T_uv[i]*w).sum(1);c=(im[np.clip((uv[:,1]*H).astype(int),0,H-1),np.clip((uv[:,0]*W).astype(int),0,W-1)]**2)*(C[i]*w).sum(1)*rn.uniform(.6,1.3,(n,1))
    kamm=np.array([0,.9,-.35]);kamm=kamm-no*(no@kamm)[:,None];L=lang*.6*rn.uniform(.5,1.1,(n,1))
    if auge is not None and len(auge): L=L*np.clip(np.min([np.linalg.norm(p-q,axis=1) for q in (auge[auge[:,0]>auge[:,0].mean()].mean(0),auge[auge[:,0]<=auge[:,0].mean()].mean(0))],0)*2.6-.02,.10,1)[:,None]
    z=p[:,2]/max(P[...,2].max(),1e-6);bein=np.clip((z-.30)/.22,0,1)[:,None];L=L*(.22+.78*bein);kamm=kamm*bein+(1-bein)*np.array([0,.1,-1.]);no=no*(.45+.55*bein)
    d1=no*.55+kamm*.6+rn.normal(0,.12,(n,3));d2=no*.25+kamm*.95+rn.normal(0,.15,(n,3));pts=np.stack([p-no*.004,p+d1*L*.5,p+d1*L*.5+d2*L*.6],1)
    cu=bpy.data.hair_curves.new('fell');cu.add_curves([3]*n);cu.attributes['position'].data.foreach_set('vector',pts.astype(np.float32).ravel())
    ra=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT');ra.data.foreach_set('value',np.tile(np.array([.0022,.0018,.0004],np.float32),n));f=cu.attributes.new('farbe','FLOAT_COLOR','CURVE');f.data.foreach_set('color',np.hstack([c,np.ones((n,1))]).astype(np.float32).ravel())
    m=N('fell');cu.materials.append(m.fertig(m.bsdf(Base_Color=m.attr('farbe'),Roughness=.6,Specular_IOR_Level=.25).outputs[0]));o=bpy.data.objects.new('fell',cu);bpy.context.scene.collection.objects.link(o);out.append(lage(o,*lage_))

def _natur():
    global _nat
    if _nat is None:
        d=open(MOD+'natur.bin','rb').read();n=struct.unpack('<I',d[4:8])[0];h=json.loads(d[8:8+n]);v=h['v'];r=np.frombuffer(d,np.uint8,v*24,8+n).reshape(v,24)
        i16=r[:,:8].copy().view(np.int16).reshape(v,4);i8=r[:,8:16].copy().view(np.int8);u=r[:,16:20].copy().view(np.uint16)
        _nat=(h,i16[:,:3]/32767*h['s'],i16[:,3],i8/127.,u/65535.,np.frombuffer(d,np.uint16,h['i'],8+n+v*24))
    return _nat
def _natmat(laub,f1,f2,moos,nass):
    key=(laub,f1,f2,moos,nass)
    if key in _natm: return _natm[key]
    m=N('natur');ti=m.n('TexImage',image=bild('natur_f'));tf=ti.outputs[0];l=m.mul(m.mul(tf,tf),(*(f1 if laub else f2),1));l=m.mul(l,m.rampe(m.attr('ao','Fac'),[(0,.35),(1,1)]))
    if laub:
        b=m.bsdf(Base_Color=l,Roughness=.6);tl=m.n('BsdfTranslucent');m.set(tl.inputs[0],m.mul(l,(1.3,1.25,.6,1)));x=m.n('MixShader');x.inputs[0].default_value=.4;m.t.links.new(b.outputs[0],x.inputs[1]);m.t.links.new(tl.outputs[0],x.inputs[2])
        t=m.n('BsdfTransparent');y=m.n('MixShader');m.set(y.inputs[0],m.math('GREATER_THAN',ti.outputs[1],.4));m.t.links.new(t.outputs[0],y.inputs[1]);m.t.links.new(x.outputs[0],y.inputs[2]);r=m.fertig(y.outputs[0])
    else:
        nt=m.n('TexImage',image=bild('natur_n')).outputs[0];s3=m.n('SeparateColor');m.set(s3.inputs[0],nt);z=m.n('CombineColor');m.set(z.inputs[0],s3.outputs[0]);m.set(z.inputs[1],m.math('SUBTRACT',1,s3.outputs[1]));m.set(z.inputs[2],s3.outputs[2]);nm=m.n('NormalMap');nm.inputs[0].default_value=1.2;m.set(nm.inputs[1],z.outputs[0])
        go=m.n('NewGeometry')
        if moos:
            zz=m.n('SeparateXYZ');m.set(zz.inputs[0],go.outputs['Normal']);l=m.mul(l,(*moos,1),'MIX',m.math('MULTIPLY',m.rampe(m.math('ADD',zz.outputs[2],m.math('MULTIPLY',m.math('SUBTRACT',m.rausch(5),.5),1.4)),[(.45,0),(.85,1)]),.85))
        bu=m.n('Bump');bu.inputs[0].default_value=.5;bu.inputs[1].default_value=.05;m.set(bu.inputs['Height'],m.rausch(9,8,.65));m.set(bu.inputs['Normal'],nm.outputs[0])
        b=m.bsdf(Base_Color=l,Roughness=.85-.5*nass,Normal=bu.outputs[0]);r=m.fertig(b.outputs[0])
    _natm[key]=r;return r
_nm={}
def natur(name,pos,dreh=0,gr=1,laub=(1,1,1),holz=(1,1,1),moos=None,nass=0,neig=(0,0),hoch=1):
    h,P,R,X,U,I=_natur();a=h['r'][name];key=(name,laub,holz,moos,nass);out=[]
    if key not in _nm or _nm[key][0].name not in bpy.data.meshes:
        ix=I[a[0]:a[0]+a[1]].reshape(-1,3).astype(int);rg=R[ix[:,0]];lb=(rg==0)|(rg==3)|(rg==4);L=[]
        for q,ist in ((lb,True),(~lb,False)):
            if q.any():
                v,inv=np.unique(ix[q].ravel(),return_inverse=True);o=netz(name,_um(P[v]),inv,U[v],{'ao':np.clip(X[v,3],0,1)},_um(X[v,:3]),_natmat(ist,laub,holz,moos,nass));L.append(o.data);bpy.data.objects.remove(o)
        _nm[key]=L
    for me in _nm[key]:
        o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);o.matrix_world=Matrix.Translation(pos)@Matrix.Rotation(dreh,4,'Z')@Matrix.Rotation(neig[0],4,'X')@Matrix.Rotation(neig[1],4,'Y')@Matrix.Diagonal((gr,gr,gr*hoch,1));out.append(o)
    return out

_bm={}
def bau(id,pos=(0,0,0),dreh=0,gr=1,licht=0,ton=(1,1,1),moos=0,schnee=0):
    """Gebäude aus dem Baukasten des Spiels (figuren.js, art bau); licht = Stärke der Fenster"""
    key=(id,licht,ton,moos);out=[]
    if key not in _bm or _bm[key][0] not in bpy.data.meshes:
        T=json.load(open(f'{FIG}/{id}.json'));d=open(f'{FIG}/{id}.bin','rb').read();L=[]
        for t in T:
            a=lambda k,n=1,ty=np.float32:np.frombuffer(d,ty,t[k][1],t[k][0]).reshape((-1,n) if n>1 else -1)
            P,Nn,U,C,K,A,I=_um(a('P',3)),_um(a('N',3)),a('U',2),a('C',3),a('K'),a('A'),a('I',1,np.uint32).reshape(-1,3);I=np.where(((np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]])*Nn[I].sum(1)).sum(1)<0)[:,None],I[:,::-1],I);k=np.rint(K[I[:,0]]);gr_=np.where(k==2,2,np.where(k==4,4,np.where(k==3,3,np.where((k==6),6,np.where((k==5)|(k==7)|(k>7),5,0)))))
            for g in np.unique(gr_):
                F=I[gr_==g];v,inv=np.unique(F.ravel(),return_inverse=True);mk=('bau',int(g),licht,ton,moos)
                if mk not in _mat: _mat[mk]=_baumat(int(g),licht,ton,moos)
                o=netz(id,P[v],inv,U[v],{'farbe':C[v]**2,'ao':A[v]},Nn[v],_mat[mk]);L.append(o.data.name);bpy.data.objects.remove(o)
        _bm[key]=L
    for n in _bm[key]:
        o=bpy.data.objects.new(id,bpy.data.meshes[n]);bpy.context.scene.collection.objects.link(o);out.append(lage(o,pos,dreh,gr))
    return out
def _baumat(g,licht,ton,moos):
    m=N('bau');tf=m.n('TexImage',image=bild('bau_f')).outputs[0];nt=m.n('TexImage',image=bild('bau_n')).outputs[0];l=m.mul(m.mul(m.mul(tf,tf),m.attr('farbe')),(*ton,1));go=m.n('NewGeometry').outputs['Position'];l=m.mul(l,m.rampe(m.rausch(.9,7,.6,go),[(.3,.62),(.7,1.15)]))
    s3=m.n('SeparateColor');m.set(s3.inputs[0],nt);z=m.n('CombineColor');m.set(z.inputs[0],s3.outputs[0]);m.set(z.inputs[1],m.math('SUBTRACT',1,s3.outputs[1]));m.set(z.inputs[2],s3.outputs[2]);nm=m.n('NormalMap');nm.inputs[0].default_value=1.2;m.set(nm.inputs[1],z.outputs[0])
    if moos and g==5: l=m.mul(l,(.02,.028,.010,1),'MIX',m.math('MULTIPLY',m.rampe(m.rausch(1.6,8,.65,go),[(.5,0),(.66,1)]),moos))
    ao=m.rampe(m.attr('ao','Fac'),[(0,.4),(1,1)]);l=m.mul(l,ao);b=m.bsdf(Base_Color=l,Roughness=.8 if g!=6 else .25,Normal=nm.outputs[0],Specular_IOR_Level=.3)
    if g==3: b.inputs['Metallic'].default_value=.7;b.inputs['Roughness'].default_value=.45
    if g in (2,4):
        h=m.n('RGBToBW');m.set(h.inputs[0],tf);gl=m.rampe(h.outputs[0],[(.30,1),(.46,0)]) if g==2 else 1.0;b.inputs['Roughness'].default_value=.25;m.set(b.inputs['Emission Color'],m.mul((1,.46,.13,1),m.rampe(m.rausch(1.3,3,.5,go),[(.3,.35),(.7,1.3)])));m.set(b.inputs['Emission Strength'],m.math('MULTIPLY',gl,licht*(1 if g==2 else 2.)))
    return m.fertig(b.outputs[0])

# ---------- Rauschen und Gelände ----------
from rauschen import rausch2,fbm
def gelaende(fn,x0,x1,y0,y1,n,mat,name='boden',eng=1.):
    """fn(x,y)->z auf einem Gitter; eng>1 legt mehr Punkte an den vorderen Rand"""
    nx=n;ny=max(2,int(n*(y1-y0)/(x1-x0)/1));ny=min(ny,int(n*1.5));u=np.linspace(0,1,nx);v=np.linspace(0,1,ny)**eng;X,Y=np.meshgrid(x0+(x1-x0)*u,y0+(y1-y0)*v);Z=fn(X,Y);P=np.stack([X,Y,Z],2).reshape(-1,3)
    i=np.arange(nx*(ny-1)).reshape(ny-1,nx)[:,:-1].ravel();F=np.concatenate([np.stack([i,i+1,i+nx+1],1),np.stack([i,i+nx+1,i+nx],1)]);return netz(name,P,F,np.stack([X.ravel()/4,Y.ravel()/4],1),mat=mat)
def fels(farbe=(.09,.085,.085),farbe2=(.20,.19,.18),oben=None,ob=(.62,.86),sc=.35,rauh=.85,bump=1.,glut=None,dist=.25,schichten=0,risse=1):
    """Fels- und Bodenmaterial; oben = Farbe auf flachen Stellen; glut=(Farbe,Stärke,Skala,Breite) = leuchtende Risse"""
    m=N('fels');go=m.n('NewGeometry');p=m.n('TexCoord').outputs['Object'];r1=m.rausch(sc,10,.6,p);r2=m.rausch(sc*7,8,.62,p);c=m.rampe(m.math('ADD',m.math('MULTIPLY',r1,.6),m.math('MULTIPLY',r2,.4)),[(.38,farbe),(.62,farbe2)])
    v=m.n('TexVoronoi',feature='DISTANCE_TO_EDGE');v.inputs['Scale'].default_value=sc*2.2
    w=m.n('VectorMath',operation='ADD');m.set(w.inputs[0],p);nn=m.n('TexNoise');nn.inputs['Scale'].default_value=sc*2;nn.inputs['Detail'].default_value=5;m.set(nn.inputs['Vector'],p);sk=m.n('VectorMath',operation='SCALE');m.set(sk.inputs[0],nn.outputs[1]);sk.inputs['Scale'].default_value=.9/sc*.5;m.set(w.inputs[1],sk.outputs[0]);m.set(v.inputs['Vector'],w.outputs[0])
    riss=m.rampe(v.outputs[0],[(0,0),(.09,1)]) if risse else 0.;c=m.mul(c,m.rampe(v.outputs[0],[(0,.35),(.07,1)])) if risse else c;rgh=rauh
    if oben:
        s=m.n('SeparateXYZ');m.set(s.inputs[0],go.outputs['Normal']);f=m.rampe(m.math('ADD',s.outputs[2],m.math('MULTIPLY',m.math('SUBTRACT',m.rausch(sc*5,6,.6,p),.5),.5)),[(ob[0],0),(ob[1],1)]);cc=m.rampe(m.rausch(sc*9,8,.65,p),[(.35,tuple(a*.55 for a in oben)),(.65,oben)]);c=m.mul(c,cc,'MIX',f)
    hh=m.math('ADD',m.math('MULTIPLY',riss,.45),m.math('ADD',m.math('MULTIPLY',r2,.7),m.math('MULTIPLY',m.rausch(sc*34,6,.7,p),.18)))
    if schichten:
        s=m.n('SeparateXYZ');m.set(s.inputs[0],p);wv=m.math('SINE',m.math('ADD',m.math('MULTIPLY',s.outputs[2],schichten),m.math('MULTIPLY',r1,9)));hh=m.math('ADD',hh,m.math('MULTIPLY',wv,.10));c=m.mul(c,m.rampe(m.math('MULTIPLY_ADD',wv,.5),[(0,.8),(1,1.1)]))
    b=m.n('Bump');b.inputs[0].default_value=min(1,.9*bump);b.inputs[1].default_value=dist;m.set(b.inputs['Height'],hh);bs=m.bsdf(Base_Color=c,Roughness=rgh,Normal=b.outputs[0],Specular_IOR_Level=.35)
    if glut:
        gc,gs,gk,gb=glut;v2=m.n('TexVoronoi',feature='DISTANCE_TO_EDGE');v2.inputs['Scale'].default_value=gk;m.set(v2.inputs['Vector'],w.outputs[0]);e=m.rampe(v2.outputs[0],[(0,1),(gb,.25),(gb*3.2,0)]);wo=m.rampe(m.rausch(gk*.45,3,.5,p),[(.46,0),(.60,1)]);m.set(bs.inputs['Emission Color'],m.mul((*gc,1),(1,.75,.6,1),'MIX',.3));m.set(bs.inputs['Emission Strength'],m.math('MULTIPLY',m.math('MULTIPLY',m.math('POWER',e,2.),wo),gs))
    return m.fertig(bs.outputs[0])
def einfach(c,rauh=.7,metall=0,glut=None,bump=None,flecken=.35,sc=6):
    m=N('einfach');p=m.n('TexCoord').outputs['Object'];l=m.mul((*c,1),m.rampe(m.rausch(sc,7,.6,p),[(.3,1-flecken),(.7,1+flecken*.4)]));b=m.bsdf(Base_Color=l,Roughness=rauh,Metallic=metall)
    if glut: b.inputs['Emission Color'].default_value=(*glut[0],1);b.inputs['Emission Strength'].default_value=glut[1]
    if bump: u=m.n('Bump');u.inputs[0].default_value=bump;u.inputs[1].default_value=.03;m.set(u.inputs['Height'],m.rausch(sc*4,8,.65,p));m.set(b.inputs['Normal'],u.outputs[0])
    return m.fertig(b.outputs[0])
def wasser(farbe=(.01,.03,.04),welle=2.,hoehe=.05,rauh=.04):
    m=N('wasser');p=m.n('TexCoord').outputs['Object'];b=m.n('Bump');b.inputs[0].default_value=.6;b.inputs[1].default_value=hoehe;mp=m.n('Mapping');mp.inputs['Scale'].default_value=(1,2.6,1);m.set(mp.inputs[0],p);m.set(b.inputs['Height'],m.rausch(welle,5,.55,mp.outputs[0]));return m.fertig(m.bsdf(Base_Color=(*farbe,1),Roughness=rauh,Normal=b.outputs[0],Specular_IOR_Level=.6).outputs[0])

_ico={}
def brocken(pos,gr,mat,seed=0,fein=6,kanten=.55,dreh=0):
    """kantiger Felsbrocken: Kugel, an zufälligen Ebenen abgeschnitten und verwittert. gr=(x,y,z)"""
    if fein not in _ico:
        import bmesh
        bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=fein,radius=1);bm.verts.ensure_lookup_table();_ico[fein]=(np.array([v.co[:] for v in bm.verts]),np.array([[v.index for v in f.verts] for f in bm.faces]));bm.free()
    P,F=_ico[fein];r=np.random.default_rng(seed+100);L=np.ones(len(P))*1.25
    for _ in range(16):
        n=r.normal(size=3);n/=np.linalg.norm(n);d=r.uniform(kanten,1.);c=P@n;L=np.minimum(L,np.where(c>.05,d/np.maximum(c,.05),9))
    Q=P*L[:,None];o=seed*3.7;rau=fbm(Q[:,0]*2.2+Q[:,2]*1.7+o,Q[:,1]*2.2-Q[:,2]*1.3,6,seed,.55,True);Q=Q*(1+(rau-.45)*.22)[:,None]
    return lage(netz('brocken',Q*np.asarray(gr),F,mat=mat),pos,dreh)

# ---------- Licht, Luft, Himmel ----------
def welt(farbe,st=1.,unten=None):
    w=bpy.context.scene.world;w.use_nodes=True;t=w.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputWorld');b=t.nodes.new('ShaderNodeBackground');b.inputs[1].default_value=st;t.links.new(b.outputs[0],o.inputs[0])
    if unten:
        c=t.nodes.new('ShaderNodeTexCoord');s=t.nodes.new('ShaderNodeSeparateXYZ');r=t.nodes.new('ShaderNodeValToRGB');t.links.new(c.outputs['Generated'],s.inputs[0]);t.links.new(s.outputs[2],r.inputs[0]);r.color_ramp.elements[0].color=(*unten,1);r.color_ramp.elements[1].color=(*farbe,1);r.color_ramp.elements[1].position=.6;t.links.new(r.outputs[0],b.inputs[0])
    else: b.inputs[0].default_value=(*farbe,1)
def _li(typ,name,pos,ziel,farbe,st):
    l=bpy.data.lights.new(name,typ);l.color=farbe;l.energy=st;o=bpy.data.objects.new(name,l);bpy.context.scene.collection.objects.link(o);o.location=pos
    if ziel is not None: o.rotation_euler=(Vector(ziel)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    return o
def sonne(richtung,farbe,st,weich=.02):
    o=_li('SUN','sonne',(0,0,0),tuple(-Vector(richtung)),farbe,st);o.data.angle=weich;return o
def punkt(pos,farbe,st,r=.3): o=_li('POINT','punkt',pos,None,farbe,st);o.data.shadow_soft_size=r;return o
def flaeche(pos,ziel,gr,farbe,st): o=_li('AREA','flaeche',pos,ziel,farbe,st);o.data.size=gr;o.visible_camera=False;return o
def strahler(pos,ziel,winkel,farbe,st,r=.2): o=_li('SPOT','strahler',pos,ziel,farbe,st);o.data.spot_size=winkel;o.data.spot_blend=.6;o.data.shadow_soft_size=r;return o
def nebel(mi,ma,dichte,farbe=(.8,.85,.95),aniso=.45,flecken=None,abnahme=None):
    bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.location=[(a+b)/2 for a,b in zip(mi,ma)];o.scale=[b-a for a,b in zip(mi,ma)]
    m=N('nebel');v=m.n('VolumePrincipled');v.inputs['Color'].default_value=(*farbe,1);v.inputs['Anisotropy'].default_value=aniso;d=dichte;p=m.n('NewGeometry').outputs['Position']
    if flecken: d=m.math('MULTIPLY',dichte,m.rampe(m.rausch(flecken,4,.55,p),[(.35,.15),(.68,1.6)]))
    if abnahme:
        s=m.n('SeparateXYZ');m.set(s.inputs[0],p);d=m.math('MULTIPLY',d,m.math('EXPONENT',m.math('MULTIPLY',s.outputs[2],-1/abnahme)))
    m.set(v.inputs['Density'],d);o.data.materials.append(m.fertig(None,v.outputs[0]));return o
def flamme(pos,h=1.,b=.35,st=40,seed=0,neig=0):
    """weiche Flamme als leuchtendes Volumen in einer Kugel"""
    bpy.ops.mesh.primitive_cube_add(size=2);o=bpy.context.object;o.matrix_world=Matrix.Translation((pos[0],pos[1],pos[2]+h*.5))@Matrix.Rotation(neig,4,'Y')@Matrix.Diagonal((b*1.5,b*1.5,h*.62,1));m=N('flamme');p=m.n('TexCoord').outputs['Object'];mp=m.n('Mapping');mp.inputs['Location'].default_value=(seed*3.1,seed*1.7,seed);mp.inputs['Scale'].default_value=(1.1,1.1,.75);m.set(mp.inputs[0],p)
    s=m.n('SeparateXYZ');m.set(s.inputs[0],p);nn=m.n('TexNoise');nn.inputs['Scale'].default_value=1.7;nn.inputs['Detail'].default_value=5;m.set(nn.inputs['Vector'],mp.outputs[0]);c=m.n('SeparateColor');m.set(c.inputs[0],nn.outputs[1]);u=m.math('MULTIPLY_ADD',s.outputs[2],.5);m.t.nodes[-1].inputs[2].default_value=.5
    wx=m.math('ADD',s.outputs[0],m.math('MULTIPLY',m.math('SUBTRACT',c.outputs[0],.5),m.math('MULTIPLY',u,2.2)));wy=m.math('ADD',s.outputs[1],m.math('MULTIPLY',m.math('SUBTRACT',c.outputs[1],.5),m.math('MULTIPLY',u,2.2)))
    r=m.math('SQRT',m.math('ADD',m.math('MULTIPLY',wx,wx),m.math('MULTIPLY',wy,wy)));br=m.rampe(u,[(0,.25),(.16,.62),(.5,.40),(1,0.0)]);k=m.math('SUBTRACT',1,m.math('DIVIDE',r,m.math('ADD',br,.001)));k=m.math('ADD',k,m.math('MULTIPLY',m.math('SUBTRACT',c.outputs[2],.55),1.5),True)
    f=m.rampe(m.math('MULTIPLY',k,m.math('SUBTRACT',1.35,u)),[(0,(1,.10,.01)),(.35,(1,.30,.05)),(.9,(1,.72,.30))]);e=m.n('Emission');m.set(e.inputs[0],f);m.set(e.inputs[1],m.math('MULTIPLY',m.math('POWER',k,1.4),st));o.data.materials.append(m.fertig(None,e.outputs[0]));o.visible_shadow=False;return o

def strahl(von,nach,r,st=30,seed=0):
    """Feuerstrahl: Kegel aus wirbelnder Glut von einem Punkt zum anderen, r = Radius am Ende"""
    a,b=Vector(von),Vector(nach);L=(b-a).length;bpy.ops.mesh.primitive_cube_add(size=2);o=bpy.context.object;o.matrix_world=Matrix.Translation((a+b)/2)@(b-a).to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Diagonal((r*1.25,r*1.25,L/2,1));m=N('strahl');p=m.n('TexCoord').outputs['Object'];s=m.n('SeparateXYZ');m.set(s.inputs[0],p);u=m.math('MULTIPLY',m.math('ADD',s.outputs[2],1),.5)
    mp=m.n('Mapping');mp.inputs['Scale'].default_value=(1,1,L/r*.33);mp.inputs['Location'].default_value=(seed,seed*2,-seed);m.set(mp.inputs[0],p);nn=m.n('TexNoise');nn.inputs['Scale'].default_value=2.1;nn.inputs['Detail'].default_value=6;nn.inputs['Roughness'].default_value=.6;m.set(nn.inputs['Vector'],mp.outputs[0]);c=m.n('SeparateColor');m.set(c.inputs[0],nn.outputs[1])
    w=[m.math('ADD',s.outputs[i],m.math('MULTIPLY',m.math('SUBTRACT',c.outputs[i],.5),m.math('MULTIPLY',u,1.3))) for i in (0,1)];q=m.math('SQRT',m.math('ADD',m.math('MULTIPLY',w[0],w[0]),m.math('MULTIPLY',w[1],w[1])));br=m.rampe(u,[(0,.05),(.12,.12),(.6,.42),(.88,.72),(1,.2)]);k=m.math('SUBTRACT',1,m.math('DIVIDE',q,br));k=m.math('ADD',k,m.math('MULTIPLY',m.math('SUBTRACT',c.outputs[2],.5),m.math('ADD',.5,m.math('MULTIPLY',u,2.4))),True);k=m.math('MULTIPLY',k,m.rampe(u,[(0,1),(.86,1),(1,0)]))
    f=m.rampe(m.math('MULTIPLY',k,m.math('SUBTRACT',1.5,u)),[(0,(1,.09,.01)),(.4,(1,.30,.05)),(1,(1,.75,.36))]);e=m.n('Emission');m.set(e.inputs[0],f);m.set(e.inputs[1],m.math('MULTIPLY',m.math('POWER',k,1.5),m.math('DIVIDE',st,m.math('ADD',.25,m.math('MULTIPLY',u,1.6)))));o.data.materials.append(m.fertig(None,e.outputs[0]));o.visible_shadow=False;return o
def rauch(mi,ma,dichte,farbe=(.05,.045,.045),sc=.35,seed=0,schwelle=(.45,.7)):
    """aufsteigender Rauch als Wolke im Quader"""
    bpy.ops.mesh.primitive_cube_add(size=2);o=bpy.context.object;o.location=[(a+b)/2 for a,b in zip(mi,ma)];o.scale=[(b-a)/2 for a,b in zip(mi,ma)];m=N('rauch');t=m.n('TexCoord');p=t.outputs['Object'];wp=m.n('NewGeometry').outputs['Position'];s=m.n('SeparateXYZ');m.set(s.inputs[0],p);r=m.math('SQRT',m.math('ADD',m.math('MULTIPLY',s.outputs[0],s.outputs[0]),m.math('MULTIPLY',s.outputs[1],s.outputs[1])));mp=m.n('Mapping');mp.inputs['Location'].default_value=(seed*7,seed*3,0);mp.inputs['Scale'].default_value=(1,1,.7);m.set(mp.inputs[0],wp);n=m.rampe(m.rausch(sc,7,.6,mp.outputs[0],1.),[(schwelle[0],0),(schwelle[1],1)]);u=m.math('MULTIPLY',m.math('ADD',s.outputs[2],1),.5);rand=m.math('SUBTRACT',m.math('ADD',.35,m.math('MULTIPLY',u,.65)),r,True);d=m.math('MULTIPLY',m.math('MULTIPLY',n,m.math('MULTIPLY',rand,3,True)),m.rampe(u,[(0,1),(.6,.7),(1,0)]));v=m.n('VolumePrincipled');v.inputs['Color'].default_value=(*farbe,1);m.set(v.inputs['Density'],m.math('MULTIPLY',d,dichte));o.data.materials.append(m.fertig(None,v.outputs[0]));return o

def wolken(mi,ma,dichte,sc=.16,oben=1.,farbe=(1,.98,.96),eigen=.05,efarbe=(.7,.75,.95),frei=None,seed=0):
    """Wolkenmeer als Volumen; Oberkante quillt um 'oben' auf und ab; frei=(x,y,rx,ry) bleibt offen"""
    bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.location=[(a+b)/2 for a,b in zip(mi,ma)];o.scale=[b-a for a,b in zip(mi,ma)];m=N('wolken');p=m.n('NewGeometry').outputs['Position'];s=m.n('SeparateXYZ');m.set(s.inputs[0],p)
    mp=m.n('Mapping');mp.inputs['Location'].default_value=(seed*5.3,seed*2.1,0);mp.inputs['Scale'].default_value=(1,1,1.5);m.set(mp.inputs[0],p);r=m.rausch(sc,8,.6,mp.outputs[0],.4);h=m.math('SUBTRACT',m.math('MULTIPLY',m.math('SUBTRACT',r,.5),oben*7),m.math('SUBTRACT',s.outputs[2],ma[2]-oben*2.2))
    if frei:
        q=m.math('ADD',m.math('POWER',m.math('DIVIDE',m.math('SUBTRACT',s.outputs[0],frei[0]),frei[2]),2),m.math('POWER',m.math('DIVIDE',m.math('SUBTRACT',s.outputs[1],frei[1]),frei[3]),2));h=m.math('SUBTRACT',h,m.math('MULTIPLY',m.math('SUBTRACT',1.6,q,True),oben*3.2))
    d=m.math('MULTIPLY',h,1.6/oben,True);v=m.n('VolumePrincipled');v.inputs['Color'].default_value=(*farbe,1);v.inputs['Anisotropy'].default_value=.35;m.set(v.inputs['Density'],m.math('MULTIPLY',d,dichte));v.inputs['Emission Color'].default_value=(*efarbe,1);m.set(v.inputs['Emission Strength'],m.math('MULTIPLY',d,eigen*dichte));o.data.materials.append(m.fertig(None,v.outputs[0]));return o
def marmor(c=(.62,.58,.54),ader=(.30,.26,.24),rauh=.35):
    m=N('marmor');p=m.n('TexCoord').outputs['Object'];r=m.rausch(.7,9,.62,p,1.6);k=m.rampe(m.math('ABSOLUTE',m.math('SUBTRACT',r,.5)),[(0,1),(.022,.25),(.07,0)]);l=m.mul(m.mul((*c,1),m.rampe(m.rausch(1.7,6,.6,p),[(.3,.78),(.7,1.1)])),(*ader,1),'MIX',m.math('MULTIPLY',k,.7));b=m.n('Bump');b.inputs[0].default_value=.12;b.inputs[1].default_value=.02;m.set(b.inputs['Height'],m.rausch(6,7,.65,p));return m.fertig(m.bsdf(Base_Color=l,Roughness=rauh,Normal=b.outputs[0]).outputs[0])

def kamera(pos,ziel,brenn=35,schaerfe=None,blende=4.):
    c=bpy.data.cameras.new('k');o=bpy.data.objects.new('k',c);bpy.context.scene.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(ziel)-Vector(pos)).to_track_quat('-Z','Y').to_euler();c.lens=brenn;c.clip_end=5000;bpy.context.scene.camera=o
    if schaerfe: c.dof.use_dof=True;c.dof.focus_distance=schaerfe;c.dof.aperture_fstop=blende
    return o

def rechne(name,proben=64,br=1600,ho=900,vb=0):
    """rechnet und legt lineare Farbe, Deckkraft und Tiefe als .npz ab (entrauscht)"""
    import OpenEXR
    k=float(os.environ.get('GR',1));s=bpy.context.scene;s.render.resolution_x=int(br*k);s.render.resolution_y=int(ho*k);s.cycles.samples=int(os.environ.get('PR',proben));s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.02;s.cycles.use_denoising=False
    s.cycles.volume_biased=True;s.cycles.volume_step_rate=float(os.environ.get('VS',3));s.cycles.volume_max_steps=80;s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2;s.cycles.transparent_max_bounces=24;s.cycles.volume_bounces=vb;s.cycles.sample_clamp_indirect=4;s.cycles.sample_clamp_direct=40;s.render.film_transparent=True;s.render.threads_mode='AUTO'
    v=s.view_layers[0];v.use_pass_z=True;v.cycles.denoising_store_passes=True;im=s.render.image_settings
    if hasattr(im,'media_type'): im.media_type='MULTI_LAYER_IMAGE'
    im.file_format='OPEN_EXR_MULTILAYER';im.color_depth='32';s.render.filepath=f'{AUS}/{name}.exr';t=time.time();bpy.ops.render.render(write_still=True)
    ch={q:c for t_ in OpenEXR.File(f'{AUS}/{name}.exr',separate_channels=True).parts for q,c in t_.channels.items()};g=lambda e:next(np.asarray(c.pixels,np.float32) for q,c in ch.items() if q.endswith(e))
    st=lambda n,x:np.stack([g(n+'.'+a) for a in x],2).copy(order='C');col=st('Combined','RGB');a=g('Combined.A').copy();z=g(next(q for q in ch if 'Depth' in q)).copy()
    sys.path.insert(0,os.environ.get('OIDN','/tmp/w/oidn'));import pyoidn
    alb=np.clip(st('Denoising Albedo','RGB'),0,1);nor=st('Denoising Normal','XYZ')
    alb=np.clip(pyoidn.denoise(alb),0,1);nor=np.clip(pyoidn.denoise(nor*.5+.5)*2-1,-1,1);col=pyoidn.denoise(np.nan_to_num(col),alb,nor,hdr=True,clean_aux=True);a3=pyoidn.denoise(np.repeat(np.clip(a,0,1)[...,None],3,2).copy(order='C'));np.savez(f'{AUS}/{name}.npz',c=col.astype(np.float16),a=a3[...,0].astype(np.float16),z=z.astype(np.float32));os.remove(f'{AUS}/{name}.exr');print(name,'fertig',round(time.time()-t,1),'s')
