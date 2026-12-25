# Rendert Pflanzenkarten (Eichenzweig, Fichtenzweig, Grasbüschel, Schilf/Blumen) und kachelbare Böden. Aufruf: karten.py <name>
import sys;sys.path.insert(0,'/tmp/work/bl')
import bpy,numpy as np,math,time
from rend import reset,mesh
K=sys.argv[-1];rng=np.random.default_rng(7);OUT='/tmp/work/nat/';reset();sc=bpy.context.scene
V=[];F=[];C=[]
def add(v,f,c):
    b=len(V);V.extend(map(tuple,v));F.extend([tuple(i+b for i in q) for q in f]);C.extend([tuple(c)]*len(v) if np.ndim(c)==1 else map(tuple,c))
def frame(d):
    d=np.array(d,float);d/=np.linalg.norm(d);u=np.array([0,0,1.]) if abs(d[2])<.9 else np.array([1.,0,0]);s=np.cross(d,u);s/=np.linalg.norm(s);return d,s,np.cross(s,d)
def stick(a,b,r0,r1,c,n=6):
    a=np.array(a,float);b=np.array(b,float);d,s,u=frame(b-a);v=[]
    for p,r in((a,r0),(b,r1)):v+=[p+(s*math.cos(k/n*6.283)+u*math.sin(k/n*6.283))*r for k in range(n)]
    add(v,[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)],c)
def leaf(p,d,up,L,w,c,shape='eiche',curl=.25):
    """Blatt aus 2x9 Streifen mit Mittelrippe, gewölbt und gebogen"""
    d=np.array(d,float);d/=np.linalg.norm(d);s=np.cross(d,up);s/=np.linalg.norm(s)+1e-9;n=np.cross(s,d);v=[];cc=[];N=15
    for i in range(N):
        t=i/(N-1)
        if shape=='eiche':h=(math.sin(math.pi*min(1,t*1.02+.0))**.7*(.55+.55*t)+.0)*(1+.30*math.cos(t*math.pi*9))*(1 if t<.97 else .5)+.03
        else:h=math.sin(math.pi*t**.8)**.9+.02
        m=np.array(p)+d*t*L-n*curl*L*t*t
        for q in(-1,-.5,0,.5,1):v.append(m+s*q*h*w/2+n*(abs(q)*.12*w));k=1.22 if q==0 else 1-.10*abs(q)+(.06 if i%3==0 else 0);cc.append(np.array(c)*k)
    f=[(i*5+j,i*5+j+1,i*5+j+6,i*5+j+5) for i in range(N-1) for j in range(4)];add(v,f,cc)
def blade(p,d,L,w,bend,c0,c1,N=7):
    """Halm: biegt sich in Richtung d"""
    p=np.array(p,float);d=np.array(d,float);s=np.array([-d[1],d[0],0.]);v=[];cc=[]
    for i in range(N):
        t=i/(N-1);m=p+np.array([0,0,1.])*L*(t-.35*bend*t*t)+d*L*bend*t*t;h=w*(1-t**2.2)*.5+w*.02
        for q in(-1,0,1):v.append(m+s*q*h+d*(-.25*w*(1-abs(q))));cc.append((np.array(c0)*(1-t)+np.array(c1)*t)*(1 if q else .86))
    add(v,[(i*3+j,i*3+j+1,i*3+j+4,i*3+j+3) for i in range(N-1) for j in range(2)],cc)
def pebble(p,r,c):
    n=7;m=5;v=[];sq=rng.uniform(.6,1.2,3);ph=rng.uniform(0,6,4)
    for i in range(m+1):
        for j in range(n):a=j/n*6.283;b=i/m*math.pi;x=np.array([math.sin(b)*math.cos(a),math.sin(b)*math.sin(a),math.cos(b)]);v.append(np.array(p)+x*sq*r*(1+.18*math.sin(x[0]*4+ph[0])+.14*math.sin(x[1]*5+ph[1])))
    add(v,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m) for j in range(n)],c)
tile=False;box=(1,1);res=(512,512);sam=48;top=False
G=lambda a=.09:np.clip(np.array([.60,.66,.46])*(1+rng.normal(0,a))*(1+rng.normal(0,.07,3)),0,1)
if K=='eiche':
    br=np.array([.30,.25,.20])
    def zweig(a,d,L,lv):
        n=5;p=np.array(a,float);d=np.array(d,float)
        for i in range(n):
            q=p+d*L/n;stick(p,q,.009*(1-i/n*.6)/(lv+1),.009*(1-(i+1)/n*.6)/(lv+1),br);d=d+rng.normal(0,.12,3)*[1,.6,1];d/=np.linalg.norm(d)
            if lv<1 and i>0:
                for sd in(-1,1):an=sd*rng.uniform(.7,1.1);e=np.array([d[0]*math.cos(an)-d[2]*math.sin(an),rng.normal(0,.25),d[0]*math.sin(an)+d[2]*math.cos(an)]);zweig(q,e/np.linalg.norm(e),L*rng.uniform(.38,.55),lv+1)
            if lv>0 or i>2:
                for k in range(3):an=rng.uniform(-1.5,1.5);e=np.array([d[0]*math.cos(an)-d[2]*math.sin(an),rng.normal(-.1,.35),d[0]*math.sin(an)+d[2]*math.cos(an)-.1]);leaf(q,e,np.array([rng.normal(0,.5),-1,rng.normal(.2,.5)]),rng.uniform(.10,.15),rng.uniform(.055,.075),G(.16),'eiche',rng.uniform(0,.4))
            p=q
    zweig([0,0,-.48],[.03,0,1],.80,0);zweig([0,0,-.40],[-.55,.1,.7],.52,0);zweig([0,0,-.40],[.55,.1,.7],.52,0)
elif K=='fichte':   # lockerer Fichtenast: einzelne Zweige mit Lücken dazwischen, helle Triebspitzen
    br=np.array([.33,.25,.19])
    def trieb(a,d,L,lv):
        n=max(4,int(L*30));p=np.array(a,float);d=np.array(d,float);d/=np.linalg.norm(d);nl=(.034,.042,.036)[lv]
        for i in range(n):
            if lv:d=d+np.array([0,0,-.035 if lv==1 else 0])+rng.normal(0,.03,3);d/=np.linalg.norm(d)
            q=p+d*L/n;r=lambda t:(.0095,.0048,.0030)[lv]*(1-t*.7);stick(p,q,r(i/n),r((i+1)/n),br,5);t=i/n
            for k in range((14,24,22)[lv]):
                an=rng.uniform(.45,1.0)*rng.choice([-1,1])*(1-.35*(t>.85));e=np.array([d[0]*math.cos(an)-d[2]*math.sin(an),rng.uniform(-.7,.5),d[0]*math.sin(an)+d[2]*math.cos(an)]);z=p+(q-p)*rng.random();l=nl*rng.uniform(.8,1.2);c=G(.13)*(np.array([1.28,1.30,.95]) if t>.70 and lv else np.array([.80,.86,.86]));b=z+e/np.linalg.norm(e)*l;s=np.array([-e[2],0,e[0]]);s=s/np.linalg.norm(s)*.0034;add([z-s,z+s,b+s*.4,b-s*.4],[(0,1,2,3)],c)
            st=(3,3)[lv] if lv<2 else 0
            if st and 0<i<n-1:
                for sd in(-1,1):
                    if (i+(sd>0)+(lv and rng.integers(0,2)))%st:continue
                    an=sd*rng.uniform(.80,1.05);e=np.array([d[0]*math.cos(an)-d[2]*math.sin(an),rng.normal(0,.15),d[0]*math.sin(an)+d[2]*math.cos(an)]);trieb(q,e,L*((1-t*.82)*.46 if lv==0 else (1-t*.6)*.34)*rng.uniform(.72,1.18),lv+1)
            p=q
    trieb([0,0,-.49],[0,0,1],.95,0)
elif K=='gras':
    for i in range(190):
        x=rng.normal(0,.15);L=rng.uniform(.35,.92)*(1-min(1,abs(x)/.5)*.5);a=rng.choice([0,math.pi])+rng.normal(0,.7);dry=rng.random()<.16;c=np.array([.74,.66,.42]) if dry else G(.10);blade([x,rng.normal(0,.05),-.5],[math.cos(a)*np.sign(x+1e-6)*np.sign(math.cos(a)),math.sin(a)*.4,0],L,rng.uniform(.010,.019),rng.uniform(.05,.55),c*.42,c*1.1)
    for i in range(3):   # Rispen
        x=rng.normal(0,.12);t=np.array([x+rng.normal(0,.12),0,rng.uniform(.28,.46)]);stick([x,0,-.5],t,.0028,.0018,[.68,.62,.42],4)
        for k in range(16):q=t-np.array([0,0,k*.009]);e=rng.normal(0,.02,3);leaf(q,[e[0],e[1],.03],[0,-1,0],.026,.009,[.76,.68,.48],'x',0)
elif K=='boden_gras':
    tile=top=True;res=(1024,1024);sam=20
    for i in range(3):add([(-2,-2,-.02),(2,-2,-.02),(2,2,-.02),(-2,2,-.02)],[(0,1,2,3)],[.20,.16,.11]) if i==0 else 0
    for i in range(5200):
        x,y=rng.uniform(-.5,.5,2);cl=math.sin((x*2+.3*math.sin(y*6.283))*6.283)*math.sin(y*2*6.283+1)*.5+.5;a=rng.uniform(0,6.283);dry=rng.random()<.10+.12*(1-cl);c=np.array([.70,.60,.38])*rng.uniform(.6,1.05) if dry else np.array([.37,.47,.20])*(1+rng.normal(0,.13))*(.85+.25*cl)*(1+rng.normal(0,.06,3));L=rng.uniform(.045,.10);b=rng.uniform(.5,1.5)
        for ox in(-1,0,1):
            for oy in(-1,0,1):
                if abs(x+ox)<.62 and abs(y+oy)<.62:blade([x+ox,y+oy,-.02],[math.cos(a),math.sin(a),0],L,.0062,b,c*.45,c,4)
    for i in range(120):
        x,y=rng.uniform(-.5,.5,2);a=rng.uniform(0,6.283);c=np.array([.30,.42,.17])*rng.uniform(.8,1.2);r=rng.uniform(.012,.02)
        for ox in(-1,0,1):
            for oy in(-1,0,1):
                if abs(x+ox)<.55 and abs(y+oy)<.55:
                    for k in range(3):e=a+k*2.094;leaf([x+ox,y+oy,.035],[math.cos(e),math.sin(e),.1],[0,0,1],r*1.5,r*1.4,c,'x',.1)
elif K=='boden_erde':
    tile=top=True;res=(1024,1024);sam=20;n=257;g=np.linspace(-.64,.64,n);X,Y=np.meshgrid(g,g);H=0*X
    for k in range(60):
        fx,fy=rng.integers(-14,15,2);H+=np.sin((X*fx+Y*fy)*6.283+rng.uniform(0,6.28))*.012/(1+math.hypot(fx,fy)*.35)
    base=np.array([.42,.33,.235]);cc=base*(1+np.clip(H,-.03,.03)[...,None]*7);add(np.stack([X,Y,H*.45],-1).reshape(-1,3),[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)],cc.reshape(-1,3))
    def wrap(x,y,fn):
        st=rng.bit_generator.state
        for ox in(-1,0,1):
            for oy in(-1,0,1):
                if abs(x+ox)<.6 and abs(y+oy)<.6:rng.bit_generator.state=st;fn(x+ox,y+oy)
    for i in range(1500):
        x,y=rng.uniform(-.5,.5,2);r=.0022+.013*rng.random()**5;c=np.array([.46,.42,.36])*rng.uniform(.6,1.25)*(1+rng.normal(0,.05,3));wrap(x,y,lambda a,b:pebble([a,b,.002],r,c))
    for i in range(90):
        x,y=rng.uniform(-.5,.5,2);a=rng.uniform(0,6.28);c=np.array([.45,.30,.15])*rng.uniform(.55,1.1);wrap(x,y,lambda u,v:leaf([u,v,.008],[math.cos(a),math.sin(a),0],[0,0,1],.045,.024,c,'eiche',-.12))
    for i in range(110):
        x,y=rng.uniform(-.5,.5,2);a=rng.uniform(0,6.28);l=rng.uniform(.02,.07);wrap(x,y,lambda u,v:stick([u,v,.006],[u+math.cos(a)*l,v+math.sin(a)*l,.007],.0017,.001,[.36,.27,.18],4))
elif K=='schilf':
    # links Rohrkolben, rechts Wiesenblumen (weiß, färbbar)
    for i in range(20):
        x=-.26+rng.normal(0,.075);a=rng.choice([-1,1]);c=G(.1)*[1,1,.85];blade([x,rng.normal(0,.03),-.5],[a,0,0],rng.uniform(.6,.97),.014,rng.uniform(.02,.26),c*.5,c*1.05,9)
    for x,h in((-.31,.36),(-.235,.45),(-.18,.27)):
        stick([x*.8-.05,0,-.5],[x,0,h],.0045,.003,[.60,.62,.40]);stick([x,0,h-.16],[x,0,h-.02],.0145,.0145,[.36,.21,.11],10);stick([x,0,h-.02],[x,0,h+.05],.004,.0015,[.62,.52,.33])
    for i in range(34):x=.25+rng.normal(0,.075);c=G(.1);blade([x,.03,-.5],[rng.choice([-1,1]),0,0],rng.uniform(.2,.5),.012,rng.uniform(.1,.5),c*.5,c)
    for x,h in((.13,.10),(.20,.30),(.27,.17),(.35,.36),(.40,.02)):
        stick([.25+(x-.25)*.5,0,-.5],[x,0,h],.0035,.0025,[.55,.62,.38]);e0=rng.uniform(0,6)
        for k in range(13):e=e0+k/13*6.283;leaf([x,-.01,h],[math.cos(e),-.35,math.sin(e)*.75],[0,-1,.35],.058,.026,np.array([.95,.95,.95])*rng.uniform(.88,1.03),'x',.2)
        pebble([x,-.03,h],.016,[.86,.66,.16])
elif K=='palme':   # Dattelpalmwedel, hochkant: Mittelrippe mit gefalteten Fiedern
    res=(256,1024);br=np.array([.66,.60,.36])
    for i in range(24):
        t=i/24;u=(i+1)/24;stick([0,0,-.495+.95*t],[0,0,-.495+.95*u],.0085*(1-t*.75),.0085*(1-u*.75),br,6)
    for i in range(74):
        t=.13+.86*i/73;z=-.495+.95*t;L=.112*min(1,(t-.06)*4.5)**.6*(1-max(0,t-.80)*1.6)
        for sd in(-1,1):
            an=1.05-.55*t+rng.normal(0,.05);c=G(.06)*(.80+.3*t)
            for ww,f in((.0125,.92),):leaf([0,rng.normal(0,.006),z],[sd*math.sin(an),rng.normal(-.1,.12),math.cos(an)],[0,-1,rng.normal(.2,.25)],L*rng.uniform(.9,1.1),ww,c,'x',rng.uniform(.05,.22))
elif K=='akazie':   # doppelt gefiederte Blättchen an feinen Zweigen mit Dornen
    br=np.array([.42,.35,.27])
    def fieder(p,d,L):
        d=np.array(d,float);d/=np.linalg.norm(d);n=11;p=np.array(p,float)
        stick(p,p+d*L,.0016,.0008,br,3)
        for i in range(n):
            q=p+d*L*(i+.6)/n
            for sd in(-1,1):an=sd*1.15;e=[d[0]*math.cos(an)-d[2]*math.sin(an),rng.normal(-.2,.3),d[0]*math.sin(an)+d[2]*math.cos(an)];leaf(q,e,[rng.normal(0,.4),-1,rng.normal(.2,.4)],.017,.0095,G(.08),'x',.05)
    def zw(a,d,L,lv):
        p=np.array(a,float);d=np.array(d,float);n=7
        for i in range(n):
            q=p+d*L/n;stick(p,q,.0075*(1-i/n*.7)/(lv*1.4+1),.0075*(1-(i+1)/n*.7)/(lv*1.4+1),br);d=d+rng.normal(0,.10,3)*[1,.5,1];d/=np.linalg.norm(d)
            for k in range(6):an=rng.uniform(-1.6,1.6);fieder(p+(q-p)*rng.random(),[d[0]*math.cos(an)-d[2]*math.sin(an),rng.normal(0,.3),d[0]*math.sin(an)+d[2]*math.cos(an)],rng.uniform(.05,.085))
            if lv<1 and i>0:
                for sd in(-1,1):an=sd*rng.uniform(.6,1.0);zw(q,[d[0]*math.cos(an)-d[2]*math.sin(an),rng.normal(0,.2),d[0]*math.sin(an)+d[2]*math.cos(an)],L*.42*(1-i/n*.5),1)
            p=q
    zw([0,0,-.49],[.02,0,1],.86,0);zw([0,0,-.44],[-.6,0,.75],.52,0);zw([0,0,-.44],[.6,0,.75],.52,0)
elif K=='salbei':   # Wüstenstrauch: viele Ruten, kleine graugrüne Blätter
    br=np.array([.50,.44,.36])
    for i in range(46):
        p=np.array([rng.normal(0,.05),rng.normal(0,.05),-.495]);a=rng.normal(0,.50);d=np.array([math.sin(a),rng.normal(0,.3),math.cos(a)]);L=rng.uniform(.45,.92)*(1-abs(a)*.16);n=9
        for j in range(n):
            q=p+d*L/n;stick(p,q,.0042*(1-j/n*.75),.0042*(1-(j+1)/n*.75),br*rng.uniform(.8,1.1),4);d=d+rng.normal(0,.10,3)*[1,.5,1];d/=np.linalg.norm(d)
            if j>2:
                for k in range(7):e=rng.normal(0,1,3)+d*.9;leaf(p+(q-p)*rng.random(),e/np.linalg.norm(e),[rng.normal(0,.5),-1,.3],rng.uniform(.020,.034),.0115,np.array([.62,.65,.54])*rng.uniform(.82,1.15),'x',.15)
            p=q
elif K=='duerr':   # trockenes Wüstengras, strohfarben
    for i in range(150):
        x=rng.normal(0,.07);L=rng.uniform(.4,.95);a=rng.choice([0,math.pi])+rng.normal(0,.6);c=np.array([.80,.70,.48])*rng.uniform(.75,1.12);blade([x,rng.normal(0,.05),-.5],[math.cos(a),math.sin(a),0],L,.0085,rng.uniform(.15,.95),c*.62,c)
    for i in range(12):
        x=rng.normal(0,.05);t=np.array([x+rng.normal(0,.20),0,rng.uniform(.18,.44)]);stick([x,0,-.5],t,.0030,.0018,[.78,.68,.46],4)
        for k in range(20):q=t-np.array([(t[0]-x)*.012*k,0,k*.0085]);e=rng.normal(0,.02,3);leaf(q,[e[0],e[1],.03],[0,-1,0],.030,.009,[.86,.76,.54],'x',0)
n=len(V);o=mesh('k',V,F);a=o.data.color_attributes.new('vc','FLOAT_COLOR','POINT');c=np.clip(np.array(C),0,1);lin=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);a.data.foreach_set('color',np.c_[lin,np.ones(n)].astype(np.float32).ravel())
m=bpy.data.materials.new('m');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];q=m.node_tree.nodes.new('ShaderNodeAttribute');q.attribute_name='vc';m.node_tree.links.new(q.outputs['Color'],b.inputs['Base Color']);b.inputs['Roughness'].default_value=1;b.inputs['Specular IOR Level'].default_value=0;o.data.materials.append(m)
sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);cam.data.type='ORTHO';cam.data.ortho_scale=1;cam.location=(0,0,3) if top else (0,-3,0);cam.rotation_euler=(0,0,0) if top else (math.pi/2,0,0);sc.camera=cam
if top:   # leichtes, sehr weiches Streiflicht für Tiefe
    l=bpy.data.lights.new('s','SUN');l.energy=1.2;l.angle=1.2;lo=bpy.data.objects.new('s',l);lo.rotation_euler=(.7,0,.8);sc.collection.objects.link(lo);sc.world.node_tree.nodes['Background'].inputs[1].default_value=.7
sc.render.engine='CYCLES';sc.cycles.samples=sam;sc.cycles.use_denoising=False;sc.render.film_transparent=not top;sc.view_settings.view_transform='Standard';sc.render.resolution_x,sc.render.resolution_y=res;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB' if top else 'RGBA';sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.filepath=OUT+K+'.png';bpy.ops.render.render(write_still=True);print(K,n,'fertig')
