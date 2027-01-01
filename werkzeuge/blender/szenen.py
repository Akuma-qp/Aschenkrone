"""Die Filmbilder des Intros. Aufruf: szenen.py szene   (Umgebung GR=.5 PR=24 für schnelle Proben)"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from film import *
rn=np.random.default_rng(7)
def streu(namen,n,flaeche,boden,gr=(1,1.6),frei=None,**k):
    x0,x1,y0,y1=flaeche;i=0;v=0
    while i<n and v<n*20:
        v+=1;x,y=rn.uniform(x0,x1),rn.uniform(y0,y1)
        if frei and not frei(x,y): continue
        i+=1;natur(namen[rn.integers(len(namen))],(x,y,float(boden(x,y))-.05),rn.uniform(0,6.3),rn.uniform(*gr),neig=(rn.normal(0,.05),rn.normal(0,.05)),**k)

def night():
    # Ignarok erwacht zwischen glühenden Felsen: Mond von hinten, Glut von unten
    neu();welt((.035,.05,.10),1.,(.01,.008,.01));GL=((1,.20,.03),34,.20,.016)
    b=lambda x,y:fbm(x*.16,y*.16,7,3,.52,True)*2.6+np.clip(np.abs(x)-6,0,30)**1.25*.42*(.5+fbm(x*.13,y*.13,5,9))+np.clip(y-9,0,60)*.10*fbm(x*.1,y*.1,5,5)*2-1.5-1.1*np.exp(-((x-.5)**2+(y-3)**2)/14)
    gelaende(b,-34,34,-9,60,620,fels((.018,.017,.02),(.075,.07,.075),glut=GL,schichten=5),eng=1.5)
    berg=lambda x,y:fbm(x*.028,y*.028,9,21,.5,True)*46*np.clip(1-np.abs(y-105)/50,0,1)-4
    gelaende(berg,-130,130,55,150,420,fels((.02,.02,.028),(.07,.07,.09),sc=.08,dist=1.2,glut=((1,.2,.03),14,.036,.008)))
    figur('drache_wach',(2.2,5.6,-2.4),-.42,1.55,glut=16,ton=(.42,.42,.46))
    st=fels((.03,.028,.032),(.11,.105,.11),schichten=4,sc=.9,dist=.08)
    for i,(x,y,g) in enumerate(((-5.2,-1.6,1.9),(5.9,.4,2.4),(-8.5,3.4,3.),(9.4,5.5,3.4),(-2.6,-4.4,.95),(2.7,-4.4,.8),(-.6,.2,1.2),(3.9,-1.6,1.),(-4.4,3.,1.6))): brocken((x,y,float(b(x,y))+g*.25),(g*1.1,g,g*.85),st,i,dreh=i)
    sonne((.55,.75,.62),(.62,.75,1),3.6,.01)
    punkt((-.6,1.2,-.4),(1,.26,.05),300,.8);punkt((3.6,2.6,-.2),(1,.24,.05),190,.8);punkt((-5,7,.2),(1,.24,.05),420,1.2);punkt((6,10,0),(1,.24,.05),500,1.4)
    nebel((-40,-3,-4),(40,60,14),.022,(.8,.8,.9),.35,.16,3.2)
    kamera((-2.2,-10.4,1.0),(.3,3.4,3.5),32);rechne('night',72)

def saeule(x,y,r,h,mat,z=0):
    """kannelierte Säule mit Sockel und Kapitell"""
    pr=[(1.5,0),(1.5,.25),(1.38,.3),(1.38,.45),(1.12,.6),(1.0,.75),(.97,h*.5),(.9,h-1.0),(1.02,h-.85),(1.0,h-.75),(1.35,h-.4),(1.45,h-.35),(1.45,h)];n=96;t=np.linspace(0,2*np.pi,n,endpoint=False);P=[]
    H=[];
    for (a,b),(c,d) in zip(pr[:-1],pr[1:]): H+=[(a+(c-a)*i/6,b+(d-b)*i/6) for i in range(6)]
    H.append(pr[-1])
    for q,zz in H:
        k=1-.055*np.abs(np.cos(t*10))**.6 if .75<=zz<=h-1.0 else 1;P.append(np.stack([np.cos(t)*q*r*k,np.sin(t)*q*r*k,np.full(n,zz)],1))
    P=np.concatenate(P);m=len(H);i=np.arange(n);j=(i+1)%n;F=np.concatenate([np.concatenate([np.stack([a*n+i,a*n+j,(a+1)*n+j],1),np.stack([a*n+i,(a+1)*n+j,(a+1)*n+i],1)]) for a in range(m-1)]);o=lage(netz('saeule',P,F,mat=mat),(x,y,z));kante(o,40);return o
def kante(o,grad):
    with bpy.context.temp_override(object=o,selected_objects=[o],active_object=o,selected_editable_objects=[o]): bpy.ops.object.shade_smooth_by_angle(angle=math.radians(grad))
def quader(mi,ma,mat,fase=.03,dreh=0):
    me=bpy.data.meshes.new('q');import bmesh
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);g=[b-a for a,b in zip(mi,ma)];bmesh.ops.scale(bm,vec=g,verts=bm.verts)
    if fase: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=fase,segments=2,affect='EDGES')
    bm.to_mesh(me);bm.free();o=bpy.data.objects.new('q',me);bpy.context.scene.collection.objects.link(o);me.materials.append(mat);o.location=[(a+b)/2 for a,b in zip(mi,ma)];o.rotation_euler[2]=dreh;return o
def aschenkrone(pos,r,neig=(0,0),bruch=None,glut=1.):
    """Die Aschenkrone: dunkles, geborstenes Metall mit Glut in den Rissen; bruch = Lücke im Reif (Bogenmaß)"""
    n=720;m=40;t=np.linspace(0,2*np.pi,n,endpoint=False);zack=9;u=(t*zack/(2*np.pi))%1;gross=(np.floor(t*zack/(2*np.pi)).astype(int)%3==0);sp=np.clip(1-np.abs(u-.5)*2.5,0,1)**1.25*np.where(gross,1.0,.62)+.05*fbm(t*9,t*0,4,3);hoehe=.34+sp*1.05
    ob=[];v=np.linspace(0,1,m)
    for s_,d in ((1,.055),(-1,-.055)):
        for a in v:
            z=a*hoehe;aus=1+.16*a*sp+.03*np.sin(a*np.pi*3)*(a<.3);ob.append(np.stack([np.cos(t)*(aus+d*(1-.6*a)),np.sin(t)*(aus+d*(1-.6*a)),z],1))
    P=np.concatenate(ob);P=P*(1+.012*(fbm(P[:,0]*7+P[:,2]*5,P[:,1]*7,5,4)-.5))[:,None];i=np.arange(n);j=(i+1)%n;F=[];ok=np.ones(n,bool)
    if bruch: w=.14;ok=np.abs(((t-bruch+np.pi)%(2*np.pi))-np.pi)>w
    i=i[ok];j=j[ok];q=lambda a,b,c,d:np.concatenate([np.stack([a,b,c],1),np.stack([a,c,d],1)])
    for a in range(m-1): F+=[q(a*n+i,a*n+j,(a+1)*n+j,(a+1)*n+i),q((m+a)*n+j,(m+a)*n+i,(m+a+1)*n+i,(m+a+1)*n+j)]
    F+=[q((m-1)*n+i,(m-1)*n+j,(2*m-1)*n+j,(2*m-1)*n+i),q(j,i,m*n+i,m*n+j)]
    k=N('aschenkrone');p=k.n('TexCoord').outputs['Object'];wv=k.n('TexVoronoi',feature='DISTANCE_TO_EDGE');wv.inputs['Scale'].default_value=2.6;nn=k.n('TexNoise');nn.inputs['Scale'].default_value=3;nn.inputs['Detail'].default_value=6;k.set(nn.inputs['Vector'],p);ad=k.n('VectorMath',operation='MULTIPLY_ADD');k.set(ad.inputs[0],nn.outputs[1]);ad.inputs[1].default_value=(.5,.5,.5);k.set(ad.inputs[2],p);k.set(wv.inputs['Vector'],ad.outputs[0]);e=k.rampe(wv.outputs[0],[(0,1),(.02,.35),(.075,0)]);rr=k.rausch(9,8,.7,p);b=k.n('Bump');b.inputs[0].default_value=.8;b.inputs[1].default_value=.03;k.set(b.inputs['Height'],k.math('ADD',rr,k.rampe(wv.outputs[0],[(0,0),(.05,1)])))
    bs=k.bsdf(Base_Color=k.rampe(rr,[(.35,(.02,.018,.018)),(.7,(.16,.13,.115))]),Metallic=.85,Roughness=k.rampe(rr,[(.35,.62),(.7,.30)]),Normal=b.outputs[0]);bs.inputs['Emission Color'].default_value=(1,.22,.03,1);k.set(bs.inputs['Emission Strength'],k.math('MULTIPLY',e,42*glut));o=lage(netz('krone',P,np.concatenate(F),mat=k.fertig(bs.outputs[0])),pos,0,r,neig);kante(o,50)
    # Rubine wie Glutstücke
    for a in range(zack):
        w=(a+.5)/zack*2*np.pi
        if bruch and abs(((w-bruch+np.pi)%(2*np.pi))-np.pi)<.3: continue
        g=lage(netz('stein',*[_ico_(3)[0]*np.array([.05,.05,.075]),_ico_(3)[1]],mat=einfach((.6,.02,.01),.08,0,((1,.09,.02),9*glut))),(0,0,0));g.matrix_world=o.matrix_world@Matrix.Translation((math.cos(w)*1.075,math.sin(w)*1.075,.17))
    return o
def _ico_(f):
    if f not in FM._ico: brocken((0,0,-999),(.01,.01,.01),None,0,f)
    return FM._ico[f]
import film as FM

def crown():
    # Gestalt ohne Gesicht setzt sich in einer verfallenen Halle die Aschenkrone auf
    neu();welt((.02,.016,.018),1.);st=fels((.035,.030,.03),(.11,.095,.09),sc=1.1,dist=.05,bump=.7);bo=fels((.02,.017,.017),(.06,.05,.048),sc=.8,dist=.04,rauh=.38,glut=((1,.2,.03),10,.33,.010))
    gelaende(lambda x,y:.05*fbm(x*.8,y*.8,5,2)-.05,-16,16,-9,42,260,bo)
    for i in range(6):
        for s in (-1,1):
            y=1.5+i*5.2
            if (i,s)==(2,1): saeule(s*5.2,y,.62,4.4,st);brocken((s*4.1,y-1.2,.45),(1.3,.6,.62),st,3);brocken((s*5.2,y,4.4),(.62,.6,.4),st,8);continue
            saeule(s*5.2,y,.62,11,st)
    for s in (-1,1): quader((s*9-.5,-9,0),(s*9+.5,42,14),st,0)
    for i in range(6): quader((-6,1.1+i*5.2,11),(6,1.9+i*5.2,12.3),st,.05)
    quader((-9.5,33,0),(-1.5,34,14),st,0);quader((1.5,33,0),(9.5,34,14),st,0);quader((-1.6,33,8.5),(1.6,34,14),st,0)
    quader((-9.5,-9,12.3),(9.5,34,12.8),st,0)
    for i in range(5):
        for s in (-1,1): punkt((s*7.2,4.1+i*5.2,2.2),(1,.42,.14),260,.3)
    for i in range(4): quader((-3.6+i*.55,2.4+i*.6,i*.22),(3.6-i*.55,9-i*.3,i*.22+.22),st,.03)
    for i in range(12): a=rn.uniform(-1,1);g=rn.uniform(.12,.4);brocken((np.sign(a)*2.7+a*2.6,rn.uniform(-3,9),g*.4),(g*1.2,g,g*.8),st,20+i,5)
    figur('kutte',(0,5.6,.88),0,1.32,ton=(.10,.075,.08));lage(netz('leer',_ico_(4)[0]*np.array([.115,.10,.15]),_ico_(4)[1],mat=einfach((0,0,0),1)),(0,5.47,3.0))
    aschenkrone((0,5.62,3.72),.36,(.16,0),glut=.3)
    punkt((0,5.0,4.15),(1,.30,.06),60,.25);strahler((0,30,13),(0,5,1.5),.62,(1,.42,.16),12000,.8);flaeche((0,38,5),(0,0,3),3,(1,.36,.12),900)
    flaeche((-7,-5,6),(0,5,2),4,(.35,.45,.85),800)
    for x,y in ((-3.3,3.4),(3.3,3.4)): 
        lage(netz('schale',*schale(),mat=einfach((.05,.04,.04),.4,.9)),(x,y,0),0,1);flamme((x,y,1.12),1.0,.26,60,x);punkt((x,y,1.7),(1,.36,.09),120,.15)
    nebel((-9,-8,0),(9,33,12),.011,(.9,.85,.8),.6,.35)
    kamera((0,-3.4,1.15),(0,5.6,2.75),32);rechne('crown',72)
def schale():
    pr=[(.34,0),(.30,.06),(.07,.14),(.06,.75),(.12,.85),(.40,1.02),(.46,1.16),(.42,1.16),(.30,1.05),(0.001,1.0)];n=48;t=np.linspace(0,2*np.pi,n,endpoint=False);P=np.concatenate([np.stack([np.cos(t)*a,np.sin(t)*a,np.full(n,z)],1) for a,z in pr]);i=np.arange(n);j=(i+1)%n;return P,np.concatenate([np.concatenate([np.stack([a*n+i,a*n+j,(a+1)*n+j],1),np.stack([a*n+i,(a+1)*n+j,(a+1)*n+i],1)]) for a in range(len(pr)-1)])

def linie(P,r,mat,zu=False):
    """leuchtender oder fester Strang entlang von Punkten"""
    c=bpy.data.curves.new('l','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=3;s=c.splines.new('POLY');s.points.add(len(P)-1)
    for q,p in zip(s.points,P): q.co=(*p,1)
    s.use_cyclic_u=zu;o=bpy.data.objects.new('l',c);bpy.context.scene.collection.objects.link(o);c.materials.append(mat);return o
def runenstein(x,y,z,h,farbe,st,dreh=0,seed=3):
    brocken((x,y,z+h*.42),(h*.27,h*.15,h*.62),fels((.05,.055,.055),(.16,.165,.16),oben=(.05,.07,.02),ob=(.6,.9),sc=1.6,dist=.04),seed,6,.72,dreh);m=einfach((.2,.2,.2),.5,0,(farbe,st))
    G=[[(-.3,0),(-.3,1),(.3,.7),(-.3,.4)],[(0,0),(0,1)],[(-.35,.7),(0,1),(.35,.7)],[(-.3,1),(.3,0)],[(.3,1),(-.3,0)],[(-.3,0),(-.3,1),(.3,.5),(-.3,.0)]]
    c,s=math.cos(dreh),math.sin(dreh)
    for i,g in enumerate(([0],[1,2],[3,4],[5])):
        for k in g: linie([(x+c*a*h*.13-s*(-.158*h),y+s*a*h*.13+c*(-.158*h),z+h*(.72-i*.17+b*.12)) for a,b in G[k]],h*.008,m)

def curse():
    # Der Fluch kriecht durchs Land: Tiere mit roten Augen vor dem Schein eines Runensteins
    neu();welt((.10,.045,.05),.9,(.02,.012,.012))
    b=lambda x,y:fbm(x*.12,y*.12,6,4)*2.2+np.clip(np.abs(x)-7,0,30)*.10-1.1+.75*np.exp(-(x*x+(y-4)**2)/16)
    gelaende(b,-32,32,-8,58,520,fels((.022,.016,.012),(.07,.05,.035),oben=(.035,.04,.014),sc=.9,dist=.05,bump=.6,glut=((1,.03,.012),7,.16,.012)),eng=1.4)
    streu(['tot0_0','tot1_0'],15,(-24,24,9,40),b,(1.3,2.3),lambda x,y:abs(x)>2.6+y*.06,holz=(.35,.28,.26));streu(['nadel0_0','nadel1_0','laub0_0'],34,(-32,32,17,56),b,(1.5,2.6),lambda x,y:abs(x)>3+y*.08,laub=(.34,.26,.18),holz=(.4,.33,.3))
    for x,y,d,g in ((-6.6,1.5,.4,1.9),(6.9,1.2,2.2,2.0),(-9.5,6,1,2.2),(10,7,3,2.3)): natur('tot0_0' if x<0 else 'tot1_0',(x,y,float(b(x,y))-.1),d,g,holz=(.22,.18,.17))
    streu(['busch_0','gras_0','gras_0','farn_0' if 0 else 'busch_0'],70,(-14,14,-4,14),b,(.7,1.3),lambda x,y:abs(x)>1.4 or y>6,laub=(.30,.24,.13));st=fels((.03,.028,.03),(.10,.09,.09),oben=(.03,.036,.012),sc=1.)
    for i in range(9): x=rn.uniform(-9,9);y=rn.uniform(-3,9);g=rn.uniform(.25,.7);(abs(x)>1.8 or y>7) and brocken((x,y,float(b(x,y))+g*.2),(g*1.2,g,g*.8),st,40+i,5)
    runenstein(0,4.6,float(b(0,4.6))-.15,2.5,(.25,.62,1),9);punkt((0,3.7,float(b(0,4))+1.5),(.28,.6,1),150,.4)
    R=((1,.03,.01),60);t=(.75,.7,.7)
    for n,x,y,d,g in (('wolf2',-2.35,-.6,.55,1.5),('wolf',-4.4,1.6,.7,1.5),('baer',3.0,.6,-.30,1.55),('dornhirsch',5.3,3.6,-.45,1.45),('wolf2',-6.6,4.6,.5,1.5),('dornhirsch',-3.3,7.2,.25,1.4),('wolf',7.6,2.2,-.6,1.45)): figur('hirsch' if n=='dornhirsch' else n,(x,y,float(b(x,y))),d,g,glut=R,ton=t)
    sonne((-.45,.85,.30),(1,.30,.12),3.2,.03);flaeche((0,-9,7),(0,4,1),6,(.5,.45,.7),420);nebel((-34,-4,-2),(34,58,9),.009,(.9,.7,.65),.5,.2,2.6)
    kamera((.2,-7.6,1.55),(0,4,1.75),30);rechne('curse',72)

def battle():
    # Am Aschenpass: Ritter der Silberwacht gegen Ignarok
    neu();welt((.10,.075,.075),1.,(.03,.018,.014));b=lambda x,y:fbm(x*.14,y*.14,7,6)*1.9+np.clip(np.abs(x)-10,0,40)**1.3*.34*(.5+fbm(x*.09,y*.09,6,8,.5,True))-1.0
    gelaende(b,-44,44,-10,72,620,fels((.028,.023,.02),(.10,.08,.07),sc=.5,schichten=3,dist=.15,glut=((1,.16,.025),8,.16,.008)),eng=1.5)
    berg=lambda x,y:fbm(x*.022,y*.022,9,3,.5,True)*56*np.clip(1-np.abs(y-130)/60,0,1)*(.45+np.clip(np.abs(x+6)/60,0,1))-6
    gelaende(berg,-170,170,70,190,380,fels((.03,.025,.03),(.09,.075,.08),sc=.08,dist=1.2));z=lambda x,y:float(b(x,y))
    D=(4.6,13);figur('drache_feuer',(*D,z(*D)-.1),-.62,1.75,glut=14,ton=(.75,.72,.72))
    strahl(MAUL,(-4.6,1.8,z(-4.6,1.8)+.5),1.75,26,2);punkt((-3.2,3.6,1.8),(1,.36,.08),2600,1.);punkt((.6,7.4,3.4),(1,.4,.1),900,.6)
    figur('r_schwert',(-.95,-2.2,z(-.95,-2.2)),2.75,1.05);figur('r_lauf',(-2.9,-.4,z(-2.9,-.4)),2.9,1.03);figur('r_speer',(2.0,-.9,z(2.,-.9)),2.95,1.03);figur('r_hieb',(3.9,1.6,z(3.9,1.6)),2.7,1.03);figur('r_lauf',(-6.2,2.4,z(-6.2,2.4)),2.5,1.03)
    for x,y,p,d in ((7.4,3.2,'pferd1',2.45),(-5.4,-2.0,'pferd2',2.75)): figur(p,(x,y,z(x,y)),d,1.);figur('r_ross',(x,y,z(x,y)+REIT),d,1.)
    for i in range(16): x=rn.uniform(-13,13);y=rn.uniform(-5,14);g=rn.uniform(.25,1.1);brocken((x,y,z(x,y)+g*.15),(g*1.2,g,g*.8),fels((.03,.026,.025),(.10,.085,.075),sc=1.),60+i,5) if abs(x)>3 else None
    for x,y,h in ((-10,8,2.2),(-8,12,1.7),(10,5,1.6),(-2,16,1.8),(13,10,2.),(-14,5,1.8)): flamme((x,y,z(x,y)-.1),h,h*.36,40,x);punkt((x,y-.5,z(x,y)+h*.6),(1,.35,.08),240,.4)
    for x,y,s in ((-11,10,1),(14,14,2),(-3,26,3)): rauch((x-4,y-3,-1),(x+4,y+3,16),1.1,sc=.4,seed=s)
    sonne((.5,.8,.5),(1,.45,.22),2.4,.03);flaeche((-6,-10,7),(0,2,1),7,(.45,.55,.9),420);nebel((-44,-9,-3),(44,70,18),.010,(.9,.8,.75),.5,.13,5)
    kamera((-.6,-7.4,1.35),(.9,6,2.75),27);rechne('battle',80)
def maul(id,pos,dreh,gr,vor=.42,tief=.30):
    """Punkt vor dem Drachenmaul, aus der Lage der Augen gerechnet"""
    T=json.load(open(f'{FM.FIG}/{id}.json'))[0];d=open(f'{FM.FIG}/{id}.bin','rb').read();a=lambda k:np.frombuffer(d,np.float32,T[k][1],T[k][0]);P=FM._um(a('P').reshape(-1,3))[a('K')==5].mean(0)+np.array([0,-vor,-tief]);c,s=math.cos(dreh),math.sin(dreh);return (pos[0]+gr*(c*P[0]-s*P[1]),pos[1]+gr*(s*P[0]+c*P[1]),pos[2]+gr*P[2])
MAUL=(.45,7.5,5.25);REIT=.86

def wolkenmeer(zf,x0=-60,x1=60,y0=-14,y1=150,farbe=(.86,.84,.86),n=560,glut=None):
    f=lambda x,y:zf(x,y);m=N('wolke');b=m.bsdf(Base_Color=(*farbe,1),Roughness=1,Specular_IOR_Level=0,Subsurface_Weight=.6,Subsurface_Scale=.8,Subsurface_Radius=(1,.9,.8));bu=m.n('Bump');bu.inputs[0].default_value=.55;bu.inputs[1].default_value=.5;p=m.n('TexCoord').outputs['Object'];m.set(bu.inputs['Height'],m.rausch(.9,8,.62,p));m.set(b.inputs['Normal'],bu.outputs[0]);return gelaende(f,x0,x1,y0,y1,n,m.fertig(b.outputs[0]),eng=1.5)
def ballen(x,y,s=0):
    """gequollene Wolkenoberfläche"""
    q=0;a=1.
    for i,f in enumerate((.09,.21,.47,1.05)): v=rausch2(x*f+i*7+s,y*f-i*5,s+i);q=q+a*(1-(2*v-1)**2)**1.0*1.0;a*=.46
    return q
def tor(x,y,z,h,gold,stein,offen=0.):
    """hohes Tor mit Flügeln aus Gold; offen = Öffnungswinkel"""
    w=h*.30
    for s in (-1,1):
        saeule(x+s*w*1.35,y,h*.075,h*1.02,stein,z);saeule(x+s*w*2.05,y+.4,h*.075,h*.86,stein,z);quader((x+s*w*1.35-h*.10,y-h*.10,z+h*1.02),(x+s*w*1.35+h*.10,y+h*.1,z+h*1.10),gold,.05)
        # Torflügel mit Kassetten
        L=[];d=.10*h/6
        o=quader((0,-d,0),(w*1.12,d,h*.98),gold,.03);L.append(o)
        for i in range(2):
            for j in range(6): L.append(quader((w*(.09+i*.52),-d*2.6,h*(.03+j*.16)),(w*(.51+i*.52),d*2.6,h*(.16+j*.16)),gold,.05));L.append(quader((w*(.15+i*.52),-d*4.2,h*(.05+j*.16)),(w*(.45+i*.52),d*4.2,h*(.14+j*.16)),gold,.09))
        M=Matrix.Translation((x+s*w*1.16,y,z))@Matrix.Rotation(-s*offen,4,'Z')@Matrix.Scale(-s,4,(1,0,0))
        for q in L: bpy.context.view_layer.update();q.matrix_world=M@q.matrix_world
    n=60;t=np.linspace(0,np.pi,n);r0,r1=w*1.22,w*1.75;P=[];zz=z+h*.98
    for d in (-h*.07,h*.07):
        for r in (r0,r1): P.append(np.stack([x+np.cos(t)*r,np.full(n,y+d),zz+np.sin(t)*r*.8],1))
    P=np.concatenate(P);i=np.arange(n-1);F=[];q=lambda a,b:np.concatenate([np.stack([a*n+i,a*n+i+1,b*n+i+1],1),np.stack([a*n+i,b*n+i+1,b*n+i],1)])
    for a,b_ in ((0,1),(2,3),(0,2),(1,3)): F.append(q(a,b_))
    netz('bogen',P,np.concatenate(F),mat=stein,glatt=False)
GOLD=lambda:einfach((.80,.42,.11),.34,1.,bump=.35,sc=3);MARMOR=lambda:marmor()

def valhalla():
    # Walküren über den Wolken verwehren dem gefallenen Ritter den Weg
    neu();welt((.30,.40,.72),.55,(.16,.12,.12));st=marmor();gd=GOLD()
    tor(0,17,-.6,12,gd,st,.62)
    for i in range(6): quader((-4.2-i*.5,6.4-i*.6,-.2-i*.22-.25),(4.2+i*.5,17.5,-.2-i*.22),st,.03)
    quader((-3.2,-6,-1.95),(3.2,5,-1.52),st,.04)
    for s in (-1,1):
        for y in (3.4,8.6,13.2): saeule(s*(5.6+(y<5)*.9),y,.34,3.4,st,-1.4 if y<5 else -.4);lage(netz('schale',*schale(),mat=gd),(s*(5.6+(y<5)*.9),y,(2.0 if y<5 else 3.0)),0,1);z=(3.1 if y<5 else 4.1);flamme((s*(5.6+(y<5)*.9),y,z),1.1,.3,40,y);punkt((s*(5.6+(y<5)*.9),y-.3,z+.7),(1,.55,.2),110,.2)
    W=(1.5,1.45,1.35)
    wolkenmeer(lambda x,y:ballen(x*.8,y*.8)*4.2-9.5+np.clip(np.hypot(x,(y-5)*.7)-16,0,60)*.10,-90,90,14,170,(.72,.70,.74),520)
    figur('walkuere',(0,7.6,-.2),0,1.5,fluegel=1.45);figur('walkuere',(-3.1,9.6,-.2),.22,1.35,fluegel=1.2);figur('walkuere',(3.1,9.6,-.2),-.22,1.35,fluegel=1.2)
    figur('held_ritter',(-.95,1.6,-1.5),math.pi-.12,1.05)
    flaeche((0,26,6.5),(0,0,1.5),7,(1,.74,.42),11000);sonne((-.55,.55,.62),(1,.78,.52),2.4,.03);flaeche((-6,-7,6),(0,7,1.5),5,(.70,.80,1),620)
    wolken((-80,-9,-9),(80,120,4.6),1.1,.105,2.1,frei=(0,5,9,16),eigen=.03);nebel((-50,-5,-4),(50,60,15),.0035,(1,.95,.9),.7,.12,6)
    kamera((.9,-5.2,.05),(-.05,7,2.25),30);rechne('valhalla',64,vb=2)

def raid():
    # Ignarok über Eichenhain
    neu();welt((.03,.032,.055),1.,(.02,.012,.01));b=lambda x,y:fbm(x*.07,y*.07,5,12)*1.8-1.+np.clip(y-26,0,60)*.10;z=lambda x,y:float(b(x,y))
    gelaende(b,-60,60,-10,110,460,fels((.025,.022,.016),(.07,.055,.035),oben=(.05,.055,.02),sc=.8,dist=.06),eng=1.4)
    H=[('haus3',-6.2,7.5,.55),('haus1',6.6,6.5,-.6),('haus5',-11.5,13,.4),('haus2',11.5,12.5,-.5),('kapelle',-4.2,19,.25),('haus4',5.4,17.5,-.3),('haus1',-16,20,.3),('scheune',15,20,-.4),('haus5',1.2,26,.1),('haus3',-10,28,.3),('haus3',10,28,-.2)]
    for n,x,y,d in H: bau(n,(x,y,z(x,y)+.25),d,1,2.2)
    bau('burg',(4,62,z(4,62)+3),.08,1.3,3);gelaende(lambda x,y:np.clip(9*np.exp(-((x-4)**2+(y-64)**2)/900)-1,-3,20),-50,60,40,110,120,fels((.02,.02,.016),(.05,.045,.03),oben=(.03,.035,.014),sc=.4))
    F=[(-6.8,6.6,4.4,2.6),(-4.8,8.6,3.6,3.2),(7.2,6.8,2.6,2.8),(11.6,12,2.4,3.6),(-11,12.6,4.2,3.),(5.2,17,2.5,3.2),(14.6,20,2.3,4.5),(-3.6,19,3.4,2.6),(1,26,4.3,4),(-1.9,6.2,0,1.3),(3.2,10.5,0,1.6)]
    for i,(x,y,h,g) in enumerate(F): flamme((x,y,z(x,y)+h*.8),g,g*.34,44,i*1.3);punkt((x,y-1.,z(x,y)+h*.8+g*.6),(1,.36,.08),150*g,.5)
    for i,(x,y,h,g) in enumerate(F[:9:2]): rauch((x-3.5,y-3,h),(x+4.5,y+3,h+17),1.3,sc=.4,seed=i)
    FL=(1.4,19,5.2);figur('drache_flugfeuer',FL,-.35,1.55,glut=16,ton=(.7,.66,.66));strahl(maul('drache_flugfeuer',FL,-.35,1.55),(-5.4,8.2,4.6),1.5,24,1)
    for n,x,y,d in (('flucht1',-1.1,.7,.25),('flucht3',-.35,1.0,.1),('flucht2',1.9,2.4,-.2),('wache',3.4,.4,2.6)): figur(n,(x,y,z(x,y)),d,1.)
    bau('karren',(-3.6,1.2,z(-3.6,1.2)),.7);bau('zaun',(5.2,1.6,z(5.2,1.6)),-.25);bau('brunnen',(2.6,8,z(2.6,8)),.4);streu(['laub0_0','laub1_0'],12,(-40,40,30,56),b,(1.5,2.2),laub=(.4,.4,.3))
    flaeche((-6,-9,8),(0,4,1),7,(.40,.50,.9),320);sonne((.4,.6,.7),(.5,.62,1),.9,.02);nebel((-55,-9,-3),(55,100,22),.0085,(.9,.8,.75),.45,.1,8)
    kamera((.3,-8.2,1.55),(-.2,10,5.0),25);rechne('raid',80)
MAUL2=(-1.6,12.6,11.6)

def ufer(b,wz,x0,x1,y0,y1,mat):
    P=np.array([[x0,y0,wz],[x1,y0,wz],[x1,y1,wz],[x0,y1,wz]]);netz('wasser',P,[[0,1,2],[0,2,3]],mat=mat,glatt=False)
def dawn():
    # Morgen am Fluss vor Eichenhain: Heilerin Mara findet dich
    neu();welt((.42,.50,.72),.8,(.30,.22,.18));fl=lambda y:-1.6-y*.02+np.sin(y*.10+.2)*2.6
    b=lambda x,y:fbm(x*.10,y*.10,6,5)*1.5-.55+np.clip(-(x-fl(y))*.10,-2.,.7)-1.6*np.exp(-((x-fl(y)-4.6)/3.1)**2)+np.clip(x-fl(y)-9,0,30)*.10;z=lambda x,y:float(b(x,y))
    gelaende(b,-46,50,-9,95,620,fels((.10,.075,.05),(.26,.20,.13),oben=(.085,.12,.03),ob=(.86,.97),sc=1.3,dist=.03,bump=.6,risse=0),eng=1.5);ufer(b,-.62,-46,50,-9,95,wasser((.015,.035,.04),2.2,.025))
    bau('burg',(-9,66,3.2),.05,1.15,1.5);gelaende(lambda x,y:np.clip(8.5*np.exp(-((x+9)**2+(y-68)**2)/700)-1,-3,20),-50,40,42,100,130,fels((.05,.06,.02),(.10,.11,.04),oben=(.08,.11,.03),sc=.4))
    for n,x,y,d in (('haus1',-14,34,.3),('haus3',-8.6,38,.1),('haus2',-19,38,.4),('kapelle',-3,42,-.1),('haus5',-13,44,.2),('haus4',2.5,45,-.2),('haus1',-22,46,.4)): bau(n,(x,y,z(x,y)+.3),d,1,2.)
    streu(['laub0_0','laub1_0','birke_0'],26,(-40,-9,16,70),b,(1.2,1.9),laub=(1.,.92,.62));streu(['laub0_0','birke_0'],14,(17,44,10,60),b,(1.3,2.1),laub=(1.,.9,.6));natur('birke_0',(-7.4,5.5,z(-7.4,5.5)),1,1.5);natur('laub0_0',(-10.5,9,z(-10.5,9)),2,1.7)
    streu(['gras_0','gras_0','blume_0','busch_0'],900,(-16,3,-3.5,24),b,(.35,.9),lambda x,y:x<fl(y)+.6+rn.normal(0,.8) and not(-2.6<x<1.8 and -.6<y<2.9));streu(['schilf_0'],60,(-2,9,3.5,26),b,(.9,1.5),lambda x,y:abs(x-fl(y)-2.6)<.5 or abs(x-fl(y)-7.2)<.6)
    st=fels((.08,.075,.07),(.24,.22,.2),sc=1.4,dist=.03)
    for i in range(22): x=rn.uniform(-3,9);y=rn.uniform(-3.6,14);g=rn.uniform(.08,.38);brocken((x,y,z(x,y)+g*.1),(g*1.3,g,g*.7),st,80+i,4) if not(-2.6<x<1.6 and y<3) else None
    q=.35;zk=z(-.35,q+1.0);figur('held_liegt',(-.25,q+.9,z(-.25,q+.9)-.07),1.35,1.,(.14,.04));figur('mara_kniet',(-.75,q+1.75,z(-.75,q+1.75)+.13),.35,1.,(.32,0));figur('r_waffe',(1.3,-.6,z(1.3,-.6)),0) if 0 else None
    streu(['gras_0','gras_0','blume_0'],46,(-1.6,1.4,.75,2.9),b,(.22,.42),lambda x,y:abs(y-1.25)>.24)
    sonne((.42,.86,.24),(1,.62,.32),5.,.02);nebel((-46,-8,-3),(50,92,9),.009,(1,.93,.86),.65,.12,2.4);flaeche((-5,-7,5),(0,1,.5),5,(.7,.8,1),160)
    kamera((-.05,-4.0,z(0,-4)+1.75),(-.15,4,.72),29);rechne('dawn',64)

def siegel(x,y,z,art,farbe,seed,dreh):
    """stehender Steinkreis mit leuchtendem Zeichen und Sprung"""
    st=fels((.05,.05,.055),(.17,.165,.17),sc=1.2,dist=.05);g=einfach((.1,.1,.1),.4,0,(farbe,4));n=128;R=1.55;pr=[(R*1.0,-.22),(R*1.08,-.16),(R*1.08,.16),(R,.22),(R*.86,.22),(R*.84,.14),(.001,.14)]
    t=np.linspace(0,2*np.pi,n,endpoint=False);P=np.concatenate([np.stack([np.cos(t)*a,np.full(n,-b),np.sin(t)*a],1) for a,b in pr]);i=np.arange(n);j=(i+1)%n;F=np.concatenate([np.concatenate([np.stack([a*n+i,(a+1)*n+j,a*n+j],1),np.stack([a*n+i,(a+1)*n+i,(a+1)*n+j],1)]) for a in range(len(pr)-1)]);O=[netz('siegel',P,F,mat=st)];kante(O[0],35)
    L=lambda q,r=.028,zu=False:O.append(linie([(a*R,-.17,b*R) for a,b in q],r,g,zu));K=lambda r,m=64:[(math.cos(k/m*2*np.pi)*r,math.sin(k/m*2*np.pi)*r) for k in range(m)]
    L(K(.72),.03,True);L(K(.60),.014,True)
    for k in range(24): a=k/24*2*np.pi;(k%3) and L([(math.cos(a)*.64,math.sin(a)*.64),(math.cos(a+.05*(k%2*2-1))*.69,math.sin(a+.05*(k%2*2-1))*.69)],.012)
    if art=='feuer':
        L([(0,-.42),(-.24,-.28),(-.31,-.02),(-.17,.20),(-.13,.02),(-.02,.24),(.02,.50),(.17,.24),(.27,.02),(.24,-.26),(0,-.42)],.034);L([(0,-.33),(-.12,-.2),(-.08,.0),(.03,.14),(.12,-.06),(.10,-.24),(0,-.33)],.02)
    elif art=='sand':
        L([(-.26,.42),(.26,.42),(-.26,-.42),(.26,-.42),(-.26,.42)],.034);L([(-.34,.42),(.34,.42)],.04);L([(-.34,-.42),(.34,-.42)],.04);L([(-.15,-.40),(0,-.18),(.15,-.40)],.018)
    else:
        L([(-.44,.02),(-.24,.22),(0,.29),(.24,.22),(.44,.02),(.24,-.18),(0,-.25),(-.24,-.18),(-.44,.02)],.032);L(K(.12,24),.03,True)
        for k in range(5): a=-np.pi/2+(k-2)*.42;L([(math.cos(a)*.30,math.sin(a)*.30+.02),(math.cos(a)*.46,math.sin(a)*.46+.02)],.022)
    r=np.random.default_rng(seed);q=[(-1.02,.45),(-.6,.33),(-.35,.36),(-.1,.05),(.12,.09),(.3,-.25),(.62,-.32),(1.0,-.62)] if seed%2 else [(.9,.62),(.55,.4),(.4,.12),(.08,.08),(-.12,-.22),(-.4,-.2),(-.6,-.55),(-.85,-.68)]
    O.append(linie([(a*R,-.15,b*R) for a,b in q],.05,einfach((0,0,0),1)));O.append(linie([(a*R,-.18,b*R) for a,b in q],.012,einfach((.1,.1,.1),.4,0,((1,.9,.8),30))))
    M=Matrix.Translation((x,y,z+R*1.08))@Matrix.Rotation(dreh,4,'Z')
    for o in O: o.matrix_world=M
    quader((x-1.1,y-.5,z-.35),(x+1.1,y+.5,z+.12),st,.05,dreh);punkt((x+math.sin(dreh)*1.4,y-math.cos(dreh)*1.4,z+1.7),farbe,70,.5)
def seals():
    # Die drei Siegel bekommen Risse: Feuer, Dürre, Fluch
    neu();welt((.018,.022,.045),1.);st=fels((.03,.03,.034),(.10,.10,.11),sc=.9,dist=.06);b=lambda x,y:fbm(x*.2,y*.2,6,8)*1.1-.75+np.clip(np.hypot(x,y-3)-8,0,40)**1.15*.10
    gelaende(b,-34,34,-9,50,420,fels((.022,.022,.026),(.075,.075,.085),sc=.6,dist=.12),eng=1.4)
    lage(netz('rund',*scheibe(6.6,.55),mat=st),(0,3.4,-.45))
    siegel(-3.5,3.2,.1,'feuer',(1,.20,.04),1,.42);siegel(0,4.7,.1,'sand',(1,.62,.18),2,0);siegel(3.5,3.2,.1,'fluch',(.35,1,.16),3,-.42)
    for i in range(11):
        a=i/11*2*np.pi+.2;x,y=math.cos(a)*9.6,4+math.sin(a)*8.6
        if y<-1.5: continue
        h=rn.uniform(2.2,5.2);brocken((x,y,h*.35-.4),(.55,.42,h*.62),st,120+i,5,.75,a)
    berg=lambda x,y:fbm(x*.03,y*.03,8,11,.5,True)*30*np.clip(1-np.abs(y-90)/45,0,1)-3
    gelaende(berg,-110,110,48,130,260,fels((.02,.02,.028),(.07,.07,.09),sc=.1,dist=1.))
    flaeche((-5,-8,6),(0,4,1.5),4,(.55,.65,1),260);sonne((.3,.85,.6),(.5,.62,1),2.6,.02);nebel((-34,-7,-2),(34,48,9),.016,(.8,.85,1),.5,.2,2.);kamera((0,-7.3,1.75),(0,4,1.35),30);rechne('seals',64)
def scheibe(r,h):
    n=128;t=np.linspace(0,2*np.pi,n,endpoint=False);pr=[(r*1.04,0),(r*1.04,h*.5),(r,h*.55),(r,h),(r*.7,h),(r*.69,h*.93),(r*.66,h*.93),(r*.65,h),(.001,h)];i=np.arange(n);j=(i+1)%n;return np.concatenate([np.stack([np.cos(t)*a,np.sin(t)*a,np.full(n,z)],1) for a,z in pr]),np.concatenate([np.concatenate([np.stack([a*n+i,a*n+j,(a+1)*n+j],1),np.stack([a*n+i,(a+1)*n+j,(a+1)*n+i],1)]) for a in range(len(pr)-1)])

def holz(): return einfach((.055,.038,.026),.85,bump=.8,sc=5)
def balken(a,b,d,mat):
    a,b=Vector(a),Vector(b);L=(b-a).length;o=quader((-d/2,-d/2,0),(d/2,d/2,L),mat,.02);o.matrix_world=Matrix.Translation(a)@(b-a).to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Translation((0,0,L/2));return o
def gallows():
    # Schwarzwall: der Strick ist abgeschnitten, Pestärztin Edda steht mit der Fackel da
    neu();welt((.040,.045,.075),1.,(.012,.010,.014));b=lambda x,y:fbm(x*.16,y*.16,6,14)*1.3-.9+1.25*np.exp(-((x+.3)**2+(y-3)**2)/26);z=lambda x,y:float(b(x,y))
    gelaende(b,-40,40,-9,72,560,fels((.022,.018,.016),(.07,.058,.048),oben=(.035,.036,.018),sc=.9,dist=.05,risse=0),eng=1.4);h=holz();s0=z(-1.1,3.6)
    balken((-1.5,3.6,s0-.4),(-1.5,3.6,s0+4.5),.24,h);balken((-1.85,3.6,s0+4.3),(1.5,3.6,s0+4.3),.20,h);balken((-1.5,3.6,s0+3.2),(-.45,3.6,s0+4.25),.15,h);balken((-2.3,3.6,s0-.1),(-1.5,3.6,s0+.9),.14,h);balken((-1.5,4.4,s0-.1),(-1.5,3.6,s0+.9),.14,h)
    se=einfach((.22,.16,.09),.9,bump=.6,sc=20);linie([(.95,3.6,s0+4.2),(.96,3.6,s0+3.75),(.93,3.6,s0+3.3),(.97,3.61,s0+3.05)],.03,se);[linie([(.97,3.61,s0+3.06),(.97+a,3.6+c,s0+2.92)],.009,se) for a,c in ((.05,.02),(-.04,.03),(.01,-.05),(.07,-.03))];[linie([(.95+.105*math.cos(t+k)*1,3.6+.105*math.sin(t+k),s0+4.3+.0) for t in np.linspace(0,6.3,9)],.028,se) for k in (0,)]
    figur('held_sitzt',(-1.30,2.95,z(-1.30,2.95)+.12),.35,1.02,(-.12,0));E=(1.15,2.7);figur('edda',(*E,z(*E)),-.75,1.05)
    import json as js;P=fackel('edda',(*E,z(*E)),-.75,1.05);flamme((P[0],P[1],P[2]-.03),.42,.11,60,2);punkt((P[0],P[1]-.12,P[2]+.18),(1,.42,.12),70,.08)
    K=[('kraehe',.35,3.55,s0+4.55,.8,.62),('kraehe2',-3.6,5.5,s0+5.6,.4,.7),('kraehe',3.4,6.2,s0+5.2,-.9,.75),('kraehe2',5.2,9,s0+6.8,-.4,.9),('kraehe',-6.4,9.5,s0+6.4,.7,.9),('kraehe2',1.9,12,s0+8.3,.2,1.)]
    for n,x,y,zz,d,g in K: figur(n,(x,y,zz-1.0*g),d,g,ton=(.35,.33,.38))
    streu(['tot0_0','tot1_0'],16,(-28,28,9,46),b,(1.4,2.5),lambda x,y:abs(x)>3.4,holz=(.25,.22,.22));natur('tot0_0',(-6.2,3.4,z(-6.2,3.4)),.5,2.,holz=(.22,.19,.19));natur('tot1_0',(6.4,4.2,z(6.4,4.2)),2.4,1.9,holz=(.22,.19,.19));streu(['gras_0','duerr_0','busch_0'],170,(-12,12,-3.5,14),b,(.4,.9),lambda x,y:not(-2.2<x<1.9 and y<4.2),laub=(.34,.31,.22))
    st=fels((.05,.05,.055),(.15,.15,.16),sc=1.5,dist=.03)
    for i in range(9): x=rn.uniform(-9,9);y=rn.uniform(5,17);quader((x-.28,y-.09,z(x,y)-.2),(x+.28,y+.09,z(x,y)+rn.uniform(.6,1.0)),st,.05,rn.normal(0,.3)) if abs(x)>2 else None
    bau('morkirche',(-15,34,z(-15,34)+.2),.4,1.3,2.5);bau('morhaus1',(12,36,z(12,36)),-.3,1.3,2.5);bau('morhaus3',(19,31,z(19,31)),-.5,1.3,2.5)
    sonne((.45,.85,.62),(.60,.72,1),2.5,.01);flaeche((-5,-8,6),(0,3,1),6,(.45,.55,.9),190);nebel((-40,-8,-2),(40,70,9),.030,(.82,.88,1),.55,.22,1.7)
    kamera((.1,-5.9,1.45),(0,4,2.35),26);rechne('gallows',72)
def fackel(id,pos,dreh,gr):
    """höchster Punkt der Fackel in der Hand"""
    T=[t for t in json.load(open(f'{FM.FIG}/{id}.json')) if t['tex'].startswith('rs_geraet')][0];d=open(f'{FM.FIG}/{id}.bin','rb').read();P=FM._um(np.frombuffer(d,np.float32,T['P'][1],T['P'][0]).reshape(-1,3));p=P[P[:,2]>P[:,2].max()-.05].mean(0);c,s=math.cos(dreh),math.sin(dreh);return (pos[0]+gr*(c*p[0]-s*p[1]),pos[1]+gr*(s*p[0]+c*p[1]),pos[2]+gr*p[2])

def ravencity():
    # Morwennas Burg über den Dächern von Schwarzwall
    neu();welt((.030,.032,.055),1.,(.015,.010,.014));b=lambda x,y:fbm(x*.06,y*.06,6,4)*1.6-1+np.clip(y-16,0,70)*.13+9*np.exp(-((x-1)**2+(y-66)**2)/420);z=lambda x,y:float(b(x,y))
    gelaende(b,-80,80,-9,130,420,fels((.02,.018,.02),(.06,.055,.06),oben=(.028,.03,.018),sc=.6,dist=.08,schichten=2),eng=1.3)
    bau('morburg',(1,64,z(1,62)-1.2),.06,1.12,5)
    H=[('morhaus1',-5.6,7.6,.7),('morhaus3',5.9,7.2,-.65),('morhaus2',-10.8,12.5,.6),('morhaus1',10.6,13.6,-.5),('morkirche',-7.4,22,.4),('morhaus3',4.6,20,-.15),('morhaus1',-2.6,27,.1),('morhaus2',9.6,24,-.4),('morhaus1',-14,28,.5),('morhaus3',15,30,-.4),('morhaus1',3.5,34,0),('morhaus3',-8,36,.2),('morhaus2',11,38,-.3),('morhaus1',-17,42,.4),('morhaus1',20,43,-.4)]
    for n,x,y,d in H: bau(n,(x,y,z(x,y)+.3),d,1,3.4,moos=.8)
    for x,y in ((-2.0,3.6),(2.5,6.2),(-1.7,12.5),(2.2,15.5)): bau('laterne',(x,y,z(x,y)),0,1,9);punkt((x,y-.1,z(x,y)+2.1),(1,.5,.16),75,.12)
    pf=fels((.035,.034,.038),(.11,.105,.11),sc=3.2,dist=.03,rauh=.42);gelaende(lambda x,y:b(x+np.sin(y*.12)*.8,y)*0+b(x,y)+.07-.03*(x*x)*.5,-1.9,1.9,-9,30,60,pf)
    figur('edda',(-.55,2.6,z(-.55,2.6)+.06),math.pi+.1,1.);P=fackel('edda',(-.55,2.6,z(-.55,2.6)+.06),math.pi+.1,1.);flamme((P[0],P[1],P[2]-.03),.36,.10,60,2);punkt((P[0]+.05,P[1],P[2]+.2),(1,.42,.12),55,.08);figur('held_kutte',(.45,2.5,z(.45,2.5)+.06),math.pi-.1,1.)
    for i in range(13): x=rn.uniform(-11,12);y=rn.uniform(11,40);figur('kraehe' if i%2 else 'kraehe2',(x,y,rn.uniform(5.5,9)+y*.24),rn.uniform(-1.5,1.5),rn.uniform(.8,1.1),ton=(.25,.24,.28))
    streu(['tot0_0','tot1_0','nadel0_0'],34,(-50,50,26,90),b,(1.6,2.8),lambda x,y:abs(x)>14,laub=(.22,.24,.2),holz=(.22,.2,.2));natur('tot0_0',(-8.6,3.6,z(-8.6,3.6)),1,2.1,holz=(.2,.18,.18))
    sonne((-.35,.85,.55),(.62,.72,1),2.3,.01);flaeche((4,-8,7),(0,5,1),7,(.45,.5,.9),230);nebel((-80,-8,-3),(80,120,26),.0085,(.82,.86,1),.5,.09,7);kamera((.2,-4.8,1.8),(.3,12,4.6),25);rechne('ravencity',72)

def sand(c=(.62,.40,.21)):
    m=N('sand');p=m.n('TexCoord').outputs['Object'];w=m.n('TexWave',wave_type='BANDS',bands_direction='DIAGONAL');w.inputs['Scale'].default_value=1.1;w.inputs['Distortion'].default_value=7;w.inputs['Detail'].default_value=3;w.inputs['Detail Scale'].default_value=.7;m.set(w.inputs['Vector'],p);b=m.n('Bump');b.inputs[0].default_value=.55;b.inputs[1].default_value=.05;m.set(b.inputs['Height'],m.math('ADD',w.outputs['Fac'],m.math('MULTIPLY',m.rausch(30,4,.6,p),.25)));l=m.mul((*c,1),m.rampe(m.rausch(.5,8,.6,p),[(.3,.78),(.7,1.12)]));return m.fertig(m.bsdf(Base_Color=l,Roughness=.9,Specular_IOR_Level=.2,Normal=b.outputs[0]).outputs[0])
def oasis():
    # Oase vor Sandfeste: Heilerin Zahra findet dich
    neu();welt((.36,.42,.70),.8,(.42,.28,.18));see=lambda x,y:np.exp(-(((x-3.4)/5.4)**2+((y-8.2)/4.6)**2)**2)
    b=lambda x,y:fbm(x*.09,y*.09,5,6)*1.5-.5-1.7*see(x,y)+np.clip(y-17,0,80)*.012+fbm(x*.025,y*.03,4,9,.45,True)*np.clip(y-20,0,40)*.055;z=lambda x,y:float(b(x,y))
    gelaende(b,-80,80,-9,150,640,sand(),eng=1.6);ufer(b,-.42,-6,14,1,16,wasser((.01,.07,.08),2.4,.018))
    H=[('palast',-7,72,0,1.35),('minarett',-22,66,0,1.3),('minarett',9,68,0,1.25),('lehm3',-16,60,.1,1.3),('lehm1',-25,60,.2,1.3),('lehm2',3,60,0,1.3),('lehm4',13,63,-.1,1.3),('lehm1',-3,58,0,1.3),('lehm3',20,66,-.2,1.3),('lehm4',-31,65,.1,1.3),('lehm2',-10,57,.1,1.3)]
    for n,x,y,d,g in H: bau(n,(x,y,z(x,y)+.2),d,g,1.6)
    for x,y,g,d in ((-4.6,5.4,1.9,.4),(-6.4,8.4,2.2,2.),(-3.4,11.4,1.8,4.),(9.0,6.4,2.0,1.),(10.4,10.6,2.3,3.),(7.4,14.2,1.9,5.),(1.2,15.4,2.0,2.5),(-9.5,14,2.1,.9),(14,15,2.2,2.2)): natur('palme0_0' if d<2.2 else 'palme1_0',(x,y,z(x,y)-.05),d,g,neig=(rn.normal(0,.06),rn.normal(0,.06)))
    streu(['gras_0','schilf_0','gras_0'],130,(-5,12,1.6,15.5),b,(.5,1.1),lambda x,y:.16<see(x,y)<.62 and not(-3<x<1.6 and y<4.6),laub=(1,.95,.7));streu(['agave_0','salbei_0','duerr_0'],50,(-15,16,-2,26),b,(.5,1.),lambda x,y:see(x,y)<.05 and not(-3<x<2.4 and y<3.6))
    q=.5;figur('held_liegt',(-.15,q+.9,z(-.35,q+1.)-.25),1.35,1.,(.02,.04));figur('zahra_kniet',(-.70,q+1.75,z(-.7,q+1.75)+.13),.35,1.,(.32,0));figur('kamel',(3.0,3.3,z(3.0,3.3)),-.75,1.)
    st=fels((.20,.13,.08),(.42,.29,.19),sc=1.3,dist=.03,risse=0)
    for i in range(12): x=rn.uniform(-7,9);y=rn.uniform(2.6,14);g=rn.uniform(.12,.42);.08<see(x,y)<.7 and abs(x)>1.4 and brocken((x,y,z(x,y)+g*.1),(g*1.3,g,g*.7),st,150+i,5)
    sonne((-.52,.80,.30),(1,.60,.30),5.2,.02);flaeche((4,-7,5),(0,1,.5),5,(.75,.8,1),200);nebel((-80,-8,-3),(80,150,16),.0035,(1,.88,.75),.6,None,5);kamera((-.05,-4.1,z(0,-4)+1.8),(-.1,4,1.25),28);rechne('oasis',64)

def sandcity():
    # Sandfeste: die Brunnen laufen über, Kinder tanzen im Wasser
    neu();welt((.42,.55,.90),.9,(.48,.36,.25));b=lambda x,y:0*x+.02*fbm(x*.9,y*.9,4,2)+np.clip(y-34,0,60)*.03;z=lambda x,y:float(b(x,y))
    pf=fels((.36,.26,.17),(.56,.43,.30),sc=1.5,dist=.02,bump=.5,rauh=.55);gelaende(b,-50,50,-9,110,300,pf,eng=1.3);f=MARMOR();T=einfach((.05,.30,.38),.25,bump=.1)
    W=wasser((.02,.13,.16),5.,.02,.03);P,F=scheibe(1.,.01);n=160;t=np.linspace(0,2*np.pi,n,endpoint=False);netz('pfuetze',np.stack([np.concatenate([[0],np.cos(t)*(4.6+.9*np.array([rausch2(3+2*math.cos(a),3+2*math.sin(a),5) for a in t]))]),np.concatenate([[0],np.sin(t)*(3.1+.7*np.array([rausch2(7+2*math.cos(a),3+2*math.sin(a),6) for a in t]))])+5.4,np.full(n+1,.045)],1),[[0,1+i,1+(i+1)%n] for i in range(n)],mat=W,glatt=False)
    def dreh(pr,x,y,zz,mat):
        n=96;t=np.linspace(0,2*np.pi,n,endpoint=False);i=np.arange(n);j=(i+1)%n;o=lage(netz('d',np.concatenate([np.stack([np.cos(t)*a,np.sin(t)*a,np.full(n,q)],1) for a,q in pr]),np.concatenate([np.concatenate([np.stack([a*n+i,a*n+j,(a+1)*n+j],1),np.stack([a*n+i,(a+1)*n+j,(a+1)*n+i],1)]) for a in range(len(pr)-1)]),mat=mat),(x,y,zz));kante(o,35);return o
    dreh([(2.3,0),(2.3,.12),(2.15,.16),(2.1,.55),(2.25,.62),(2.25,.72),(1.98,.72),(1.95,.4),(.001,.4)],0,6,0,f);dreh([(2.12,.22),(2.12,.46)],0,6,0,T);dreh([(1.97,.70),(.001,.70)],0,6,0,W);dreh([(.34,.4),(.30,.7),(.20,.9),(.18,1.5),(.30,1.62),(1.05,1.86),(1.10,1.98),(1.0,1.98),(.001,1.8)],0,6,0,f);dreh([(1.0,1.95),(.001,1.95)],0,6,0,W);dreh([(.16,1.8),(.11,2.1),(.10,2.5),(.42,2.66),(.44,2.74),(.38,2.74),(.001,2.65)],0,6,0,f)
    wg=N('wasserguss');g=wg.n('BsdfGlass');g.inputs['IOR'].default_value=1.2;g.inputs['Roughness'].default_value=.12;g.inputs['Color'].default_value=(.85,.96,1,1);e=wg.n('Emission');e.inputs[0].default_value=(.75,.9,1,1);e.inputs[1].default_value=.55;mx=wg.n('MixShader');mx.inputs[0].default_value=.45;wg.t.links.new(g.outputs[0],mx.inputs[1]);wg.t.links.new(e.outputs[0],mx.inputs[2]);wg=wg.fertig(mx.outputs[0])
    def bogen(r0,z0,r1,z1,h,n,d):
        for k in range(n):
            a=k/n*2*np.pi+rn.normal(0,.03);linie([(math.cos(a)*(r0+(r1-r0)*u),6+math.sin(a)*(r0+(r1-r0)*u),z0+(z1-z0)*u+h*4*u*(1-u)) for u in np.linspace(0,1,12)],d*rn.uniform(.6,1.3),wg)
    bogen(.05,2.75,.85,1.97,.55,20,.013);bogen(1.02,1.97,1.55,.72,.12,40,.015);bogen(2.18,.72,2.55,.06,.04,70,.012)
    H=[('lehm3',-8.4,9.5,.62,1.25),('lehm2',8.6,9,-.62,1.25),('lehm1',-10.5,17,.5,1.25),('lehm4',10.5,17,-.5,1.25),('minarett',-7.2,25,0,1.2),('minarett',7.2,25,0,1.2),('palast',0,36,0,1.4),('lehm2',-15,25,.3,1.3),('lehm3',15,25,-.3,1.3),('lehm1',17,34,-.2,1.3),('lehm4',-17,34,.2,1.3)]
    for n,x,y,d,g in H: bau(n,(x,y,z(x,y)),d,g,.6)
    bau('markt',(-5.4,4.6,0),.75,1.05);bau('markt',(5.5,4.4,0),-.75,1.05);[natur('palme0_0' if i%2 else 'palme1_0',(x,y,0),i,g) for i,(x,y,g) in enumerate(((-4.7,12.5,1.9),(4.7,12.5,1.9),(-4.4,20,1.8),(4.4,20,1.8),(-9.5,3.2,2.0),(9.7,2.8,2.)))]
    for n,x,y,d in (('kind',-1.75,2.3,.7),('kind2',-.55,1.75,-2.4),('kind',1.65,2.35,-1.0),('kind2',.75,2.9,2.2),('bashir',-3.6,3.9,.9),('zahra',-2.9,5.0,1.2),('samira',3.1,5.4,-1.1),('rashid',4.2,6.6,-.9),('jamila',3.7,3.6,-1.3),('sgreta',-4.0,6.8,1.1)): figur(n,(x,y,.03),d,1.)
    tr=N('tropfen');tr=tr.fertig(tr.bsdf(Base_Color=(.8,.93,1,1),Roughness=.05,Emission_Color=(.7,.88,1,1),Emission_Strength=.5).outputs[0]);Pq,Fq=_ico_(2)
    for i in range(70): c=((-1.75,2.3),(-.55,1.75),(1.65,2.35),(.75,2.9))[i%4];a=rn.uniform(0,6.3);r=rn.uniform(.15,.75);lage(netz('t',Pq*rn.uniform(.004,.010),Fq,mat=tr),(c[0]+math.cos(a)*r,c[1]+math.sin(a)*r,rn.uniform(.05,.75)))
    sonne((-.55,-.05,.62),(1,.82,.58),5.2,.01);nebel((-50,-8,-1),(50,110,24),.0035,(1,.92,.82),.5,None,9);kamera((0,-4.6,1.55),(0,6,2.25),27);rechne('sandcity',64)

def gates():
    # Die Tore Valhallas öffnen sich, du bleibst davor stehen
    neu();welt((.22,.28,.55),.5,(.12,.09,.10));gd=GOLD();st=marmor((.50,.46,.44));tor(0,15,0,13,gd,st,1.25)
    for i in range(7): quader((-3.2-i*.35,5.0-i*.55,-i*.2-.22),(3.2+i*.35,16,-i*.2),st,.03)
    quader((-2.4,-8,-1.75),(2.4,3,-1.38),st,.04)
    wolkenmeer(lambda x,y:ballen(x*.8,y*.8)*4.4-7.6+np.clip(np.hypot(x*.9,(y-6)*.55)-6,0,60)*.11,-90,90,-9,170,(.74,.72,.76),640)
    for s in (-1,1):
        for i,y in enumerate((2.2,6.6,11)): saeule(s*(4.9-i*.3),y,.30,2.7,st,-1.3+i*.5);x=s*(4.9-i*.3);lage(netz('schale',*schale(),mat=gd),(x,y,1.4+i*.5),0,1);flamme((x,y,2.5+i*.5),1.1,.3,38,y*s);punkt((x,y-.3,3.2+i*.5),(1,.5,.18),90,.2)
    figur('walkuere',(-2.0,9.4,0),.35,1.35,fluegel=1.3);figur('walkuere',(2.0,9.4,0),-.35,1.35,fluegel=1.3);figur('held_ritter',(0,1.0,-1.38),math.pi,1.08)
    flaeche((0,30,7.5),(0,0,1),13,(1,.68,.34),5200);strahler((0,24,9),(0,0,-.5),.55,(1,.75,.42),7000,1.);flaeche((0,-8,6),(0,4,1),5,(.6,.7,1),420);nebel((-60,-7,-4),(60,40,18),.0045,(1,.93,.85),.72,.12,7)
    kamera((0,-5.0,.45),(0,7,2.55),28);rechne('gates',64)

def victory():
    # Die Aschenkrone liegt zerbrochen im Staub, Licht fällt in die Halle
    neu();welt((.10,.11,.15),1.,(.05,.045,.04));st=fels((.10,.088,.078),(.27,.24,.21),sc=1.1,dist=.04,bump=.6);bo=fels((.085,.072,.062),(.22,.19,.16),sc=1.4,dist=.03,rauh=.6)
    gelaende(lambda x,y:.06*fbm(x*.9,y*.9,5,2)-.06,-14,14,-4,40,380,bo,eng=1.4)
    for i in range(6):
        for s in (-1,1):
            y=3.5+i*5.
            if (i,s)==(1,-1): saeule(s*4.8,y,.6,3.4,st);continue
            saeule(s*4.8,y,.6,10.5,st)
    for s in (-1,1):
        for i in range(7): quader((s*8.6-.5,-1.5+i*5,0),(s*8.6+.5,1.7+i*5,13.5),st,0)
        quader((s*8.6-.5,30,0),(s*8.6+.5,36,13.5),st,0);quader((s*8.6-.5,6.5,0),(s*8.6+.5,8.7,13.5),st,0);quader((s*8.6-.5,16.5,0),(s*8.6+.5,18.7,13.5),st,0);quader((s*8.6-.5,12.9,0),(s*8.6+.5,13.8,13.5),st,0);quader((s*8.6-.5,-4,0),(s*8.6+.5,40,2.4),st,0);quader((s*8.6-.5,-4,9),(s*8.6+.5,40,13.5),st,0)
    for i in range(6): quader((-5.6,3.1+i*5.,10.5),(5.6,3.9+i*5.,11.7),st,.05)
    quader((-9,34,0),(-1.7,35,13.5),st,0);quader((1.7,34,0),(9,35,13.5),st,0);quader((-1.8,34,8),(1.8,35,13.5),st,0);quader((-9,-4,11.7),(9,14,12.2),st,0);quader((-9,20,11.7),(9,35,12.2),st,0)
    kr=(0,.55,.10);aschenkrone(kr,.52,(.42,.16),1.2,.035);aschenkrone((1.12,.15,.06),.0001,(0,0)) if 0 else None
    gl=einfach((.05,.045,.042),.5,.8,((1,.2,.03),.0));gs=einfach((.45,.02,.01),.1,0,((1,.08,.02),2.5))
    for i in range(34): a=rn.uniform(-1.,2.6);r=rn.uniform(.6,1.9);g=rn.uniform(.02,.075);brocken((math.cos(a)*r+.1,.4+math.sin(a)*r*.7,g*.4),(g*1.6,g,g*.6),gl if i%6 else gs,170+i,4,dreh=a*3)
    for i in range(26): x=rn.uniform(-7,7);y=rn.uniform(2.2,24);g=rn.uniform(.1,.5);(abs(x)>1.8 or y>99) and brocken((x,y,g*.3),(g*1.2,g,g*.8),st,200+i,5)
    figur('held_ritter',(-.78,8.4,0),.12,1.05);figur('elara',(.72,8.6,0),-.18,1.05);figur('wache',(-3.0,11.5,0),.3,1.);figur('wache',(3.1,11.8,0),-.3,1.);figur('aldric',(1.9,10.6,0),-.25,1.05)
    sonne((-.62,.52,.62),(1,.74,.42),26.,.008);flaeche((0,38,5),(0,8,2),4,(1,.78,.48),4200);flaeche((1.5,-3.5,3.2),(0,.6,0),2,(1,.85,.65),110);nebel((-8.4,-3.6,0),(8.4,33.5,11.6),.030,(1,.95,.88),.45,None,None);kamera((.0,-2.35,.62),(0,3.4,.66),24,3.1,6.);rechne('victory',80)

def menu():
    # Titelbild: der Ritter blickt über das Tal auf Eichenhain, Ignarok zieht über den Bergen
    neu();welt((.13,.13,.26),.9,(.05,.035,.04));b=lambda x,y:fbm(x*.045,y*.045,6,4)*3.2-9.5+np.clip(np.abs(x-4)-26,0,80)*.10+np.clip(y-95,0,60)*.10;z=lambda x,y:float(b(x,y))
    wi=fels((.03,.035,.014),(.07,.07,.032),oben=(.06,.075,.022),ob=(.8,.95),sc=.5,dist=.06,risse=0);gelaende(b,-95,105,10,190,420,wi,eng=1.2)
    kl=lambda x,y:np.where(1,-1.25-.30*np.clip(y-1,0,30)**1.6*.35-np.clip(np.abs(x+5)-5.2,0,30)**1.35*.32,0)+fbm(x*.5,y*.5,6,5,.5,True)*.9-.35
    gelaende(kl,-20,12,-8,9,420,fels((.035,.032,.034),(.12,.11,.11),oben=(.05,.055,.02),sc=.8,dist=.10,schichten=3));k=lambda x,y:float(kl(np.array(x*1.),np.array(y*1.)))
    figur('held_ritter',(-4.1,1.5,k(-4.1,1.5)-.02),math.pi-.45,1.05);natur('tot1_0',(-7.4,2.2,k(-7.4,2.2)-.1),1.2,1.7,holz=(.3,.27,.27));streu(['gras_0','busch_0','gras_0'],60,(-11,0,-3,3),lambda x,y:kl(np.array(x),np.array(y)),(.5,1.),lambda x,y:abs(x+4.1)>.8,laub=(.75,.7,.5))
    hu=lambda x,y:np.clip(15.5*np.exp(-(np.clip(np.abs(x-24)-18,0,99)**2+np.clip(np.abs(y-98)-10,0,99)**2)/330)-12.9,-20,30);gelaende(hu,-20,70,56,150,200,wi);bau('burg',(24,97,1.2),-.16,1.45,3.2)
    H=[('haus1',4,66,.3),('haus3',11,62,-.1),('haus5',-3,70,.4),('kapelle',17,72,-.2),('haus2',24,64,-.3),('haus4',30,70,-.4),('haus1',36,64,-.3),('haus3',-9,78,.3),('scheune',42,72,-.3),('haus5',9,76,.1),('haus1',0,82,.2),('haus4',-14,68,.4),('haus2',18,58,0),('haus3',32,58,-.2)]
    for n,x,y,d in H: bau(n,(x,y,z(x,y)+.3),d,1.15,3.2)
    streu(['nadel0_0','nadel1_0','laub0_0'],330,(-85,95,30,150),b,(1.6,3.),lambda x,y:not(-20<x<50 and 36<y<112) and abs(x+6-math.sin(y*.045)*13)>6,laub=(.6,.6,.5));streu(['laub0_0','laub1_0','birke_0'],46,(-20,50,46,92),b,(1.,1.5),lambda x,y:abs(x+6-math.sin(y*.045)*13)>5,laub=(.7,.6,.4))
    fl=lambda y:-6+np.sin(y*.045)*13;n=60;ys=np.linspace(11,150,n);P=np.concatenate([np.stack([fl(ys)-2.6-ys*.012,ys,b(fl(ys),ys)*0+np.array([z(fl(q),q) for q in ys])+.35],1),np.stack([fl(ys)+2.6+ys*.012,ys,np.array([z(fl(q),q) for q in ys])+.35],1)]);i=np.arange(n-1);netz('fluss',P,np.concatenate([np.stack([i,n+i,n+i+1],1),np.stack([i,n+i+1,i+1],1)]),mat=wasser((.03,.05,.08),.6,.05),glatt=False)
    berg=lambda x,y:fbm(x*.011,y*.011,9,6,.5,True)*105*np.clip(1-np.abs(y-300)/110,0,1)-16;gelaende(berg,-330,330,185,420,420,fels((.035,.035,.045),(.12,.115,.13),oben=(.75,.78,.85),ob=(.72,.86),sc=.035,dist=2.5))
    figur('drache_flug',(-36,118,14.5),1.0,2.5,ton=(.30,.26,.28),glut=8)
    sonne((-.35,.90,.16),(1,.48,.24),4.2,.03);flaeche((-9,-6,4),(-4,2,0),4,(.55,.6,1),130);nebel((-100,8,-11),(110,190,10),.0026,(1,.85,.8),.6,.03,5)
    kamera((-.6,-6.2,1.35),(.6,30,1.5),30);rechne('menu',64)

# ---------- Neuer Anfang in Eichenhain (anfang.js) ----------
def vogel(pos,gr,dreh,schlag,mat):
    """dunkler Vogel aus wenigen Flächen, schlag = Stellung der Flügel"""
    a=schlag;P=np.array([[0,-.30,0],[.07,0,.03],[0,.42,0],[-.07,0,.03],[.42,-.02,a*.30],[.92,.14,a*.42],[.38,.20,a*.24],[-.42,-.02,a*.30],[-.92,.14,a*.42],[-.38,.20,a*.24]],float)
    lage(netz('vogel',P,[[0,1,2],[0,2,3],[1,4,6],[4,5,6],[1,6,2],[3,9,7],[7,9,8],[3,2,9]],mat=mat,glatt=False),pos,dreh,gr)
def sack(pos,gr,mat,seed=0,dreh=0):
    V,F=_ico_(4);V=np.asarray(V,float);n=fbm(V[:,0]*1.6+seed,V[:,1]*1.6+V[:,2]*1.3,4,seed+3);V=V*(.86+.32*n)[:,None];V[:,2]=np.sign(V[:,2])*np.abs(V[:,2])**.85
    lage(netz('sack',V*np.array(gr),F,mat=mat),pos,dreh)
def speicher(name='speicher',hell=0):
    # Nacht vor dem Drachen: letzte Schicht am Speicher, hinten liegt die Stadt mit Lichtern
    neu();welt((.045,.06,.115),1.,(.012,.011,.012));weg=lambda y:.9+np.sin(y*.09)*1.8
    b=lambda x,y:fbm(x*.06,y*.06,5,14)*1.5-.75+np.clip(np.abs(x)-24,0,60)*.05-.10*np.exp(-((x-weg(y))/1.3)**2);z=lambda x,y:float(b(x,y))
    gelaende(b,-60,60,-9,110,520,fels((.035,.028,.018),(.09,.07,.042),oben=(.075,.062,.022),sc=.9,dist=.05,risse=0),eng=1.5)
    bau('scheune',(-6.4,8.2,z(-6.4,8.2)+.2),.62,1.1,1.6);bau('karren',(-2.5,3.9,z(-2.5,3.9)),.9);bau('zaun',(5.8,4.6,z(5.8,4.6)),.18);bau('zaun',(-11,2.6,z(-11,2.6)),-.2)
    st=einfach((.34,.25,.15),.95,bump=.7,flecken=.3,sc=5)
    for i,(x,y,h,g) in enumerate(((-3.4,6.3,.22,1),(-2.9,6.6,.22,.95),(-3.2,6.5,.62,.9),(-2.5,3.9,.92,.9))): sack((x,y,z(x,y)+h),(.42*g,.30*g,.26*g),st,40+i,i*.9)
    hx,hy=1.15,1.5;figur('held_traegt',(hx,hy,z(hx,hy)),math.pi-.35,1.05);sack((hx-.27,hy-.05,z(hx,hy)+1.60),(.20,.38,.18),st,51,.35)
    streu(['gras_0'],4600,(-24,28,3.5,32),b,(.8,1.5),lambda x,y:abs(x-weg(y))>1.7 and not(-11<x<-1.4 and y<12.5) and (abs(x-weg(y))>3 or y>6),laub=(1.5,1.05,.42));streu(['gras_0','busch_0'],70,(-9,9,-1,5),b,(.35,.7),lambda x,y:abs(x-weg(y))>1.4,laub=(.9,.75,.4))
    hu=lambda x,y:np.clip(7.5*np.exp(-((x-7)**2+(y-74)**2)/800)-1.2,-3,20);gelaende(hu,-50,64,46,120,120,fels((.02,.02,.016),(.05,.045,.03),oben=(.03,.035,.014),sc=.4));bau('burg',(7,72,5.3),.06,1.25,5)
    for n,x,y,d in (('haus1',-4,56,.3),('haus3',2,54,.1),('haus5',8,55,-.1),('haus2',14,54,-.3),('kapelle',10,60,-.1),('haus4',20,57,-.3),('haus1',-10,60,.4),('haus3',26,61,-.4),('haus5',5,61,.1),('haus2',-1,63,.2)): bau(n,(x,y,float(hu(x,y))+.1),d,1.05,5)
    streu(['laub0_0','laub1_0'],34,(-52,58,40,70),b,(1.2,2.),lambda x,y:not(-14<x<30),laub=(.45,.45,.35))
    punkt((-3.9,5.4,z(-3.9,5.4)+2.2),(1,.50,.16),230,.12);punkt((-6,3.4,1.6),(1,.5,.16),60,.2);sonne((-.55,.55,.62),(.60,.74,1),1.9,.02);flaeche((3,-6,4),(1,2,1),4,(.45,.58,1),70)
    if hell: flaeche((9,96,16),(1,0,1),34,(1,.36,.09),52000);sonne((.10,.95,.22),(1,.38,.11),2.2,.05)
    if hell:
        m=einfach((.006,.006,.008),.9)
        for i in range(120):
            y=rn.uniform(8,40);k=y/40;vogel((rn.uniform(-.42,.50)*y+1.5,y,rn.uniform(.5,1)*(1.5+y*.30)+.6),rn.uniform(.42,.62),rn.uniform(-2.2,-.6),rn.uniform(-.9,1.2),m)
    nebel((-55,2,-3),(60,100,16),.0065,(.85,.85,.95),.5,.10,3.5);kamera((.35,-4.3,z(.35,-4.3)+1.55),(.2,9,2.35),29);rechne(name,64)
def voegel(): speicher('voegel',1)

def reiter():
    # Ignarok über den Dächern, auf seinem Rücken eine Gestalt mit Krone, ohne Gesicht
    neu();welt((.04,.035,.05),1.,(.05,.02,.01));D_=(1.2,17,-4.2);dw=-.80;gr=1.5;figur('drache_flugfeuer',D_,dw,gr,glut=16,ton=(.62,.56,.56))
    c_,s_=math.cos(dw),math.sin(dw);auf=lambda x,y,h:(D_[0]+gr*(c_*x-s_*y),D_[1]+gr*(s_*x+c_*y),D_[2]+gr*h)
    rx,ry,rz=auf(0,-.75,5.33);g=1.85;figur('kutte_reitet',(rx,ry,rz),-.22,g,ton=(.028,.022,.025));kx,ky,kz=rx+.01*g,ry,rz+1.10*g
    lage(netz('leer',_ico_(4)[0]*np.array([.115,.10,.15])*g*.85,_ico_(4)[1],mat=einfach((0,0,0),1)),(kx+.0,ky-.03*g,kz-.02));aschenkrone((kx,ky+.05*g,kz+.085*g),.158*g,(.10,0),glut=.12)
    bod=lambda x,y:fbm(x*.07,y*.07,5,12)*1.6-14.;gelaende(bod,-70,70,6,110,260,fels((.02,.018,.014),(.05,.04,.03),oben=(.03,.03,.014),sc=.6))
    for i in range(34):
        x,y=rn.uniform(-34,34),rn.uniform(20,80);bau(('haus1','haus2','haus3','haus5')[i%4],(x,y,float(bod(x,y))+.2),rn.uniform(-.5,.5),1.1,3)
        if i%2: h=rn.uniform(3,6);flamme((x,y-.5,float(bod(x,y))+3),h,h*.34,44,i*1.3);punkt((x,y-2,float(bod(x,y))+5),(1,.36,.08),420*h,.8)
    for i in range(5): x=rn.uniform(-26,26);y=rn.uniform(30,70);rauch((x-4,y-4,-10),(x+5,y+4,9),.7,sc=.3,seed=i)
    flaeche((0,12,-9),(0,17,3),10,(1,.36,.10),3600);strahler((rx+5,ry+9,rz+6),(rx,ry,rz+1),.7,(1,.45,.18),14000,.8);flaeche((-9,4,11),(0,17,4),6,(.42,.52,.9),2600);punkt((rx+1.6,ry-2.2,rz+1.6),(1,.42,.14),60,.3);strahl(maul('drache_flugfeuer',D_,dw,gr),(-13,10,-3),1.5,26,1)
    nebel((-70,6,-16),(70,110,10),.007,(.9,.8,.75),.5,.08,5);kamera((-1.2,-.5,6.6),(-.3,17,4.2),32);rechne('reiter',72)

def fluss():
    # Nur das Wasser: drüben brennt die Stadt, der Strom trägt alles fort
    neu();welt((.03,.03,.05),1.,(.02,.012,.01));b=lambda x,y:fbm(x*.09,y*.09,5,3)*1.3-2.2+np.clip((y-27)*.30,0,3.1)+np.clip((np.abs(x+4)-13)*.12,0,2)*np.clip(y/12,0,1);z=lambda x,y:float(b(x,y))
    gelaende(b,-60,60,-6,110,420,fels((.025,.022,.016),(.07,.055,.035),oben=(.04,.045,.018),sc=.8,dist=.06),eng=1.3);ufer(b,-.75,-60,60,-8,60,wasser((.008,.014,.02),1.1,.09,.05))
    hu=lambda x,y:np.clip(6.5*np.exp(-((x-3)**2+(y-66)**2)/900)-.8,-3,20);gelaende(hu,-50,60,42,110,110,fels((.02,.02,.016),(.05,.045,.03),sc=.4));bau('burg',(3,66,4.6),.08,1.2,4)
    for i,(n,x,y,d) in enumerate((('haus3',-9,41,.3),('haus1',-3,40,.1),('haus5',4,41,-.1),('haus2',10,40,-.3),('scheune',16,42,-.4),('kapelle',1,49,.1),('haus4',-14,46,.3),('haus1',8,49,-.2),('haus3',21,48,-.3),('haus5',-19,50,.3))):
        q=max(z(x,y),float(hu(x,y)));bau(n,(x,y,q+.2),d,1.1,3);h=3.2+(i*7%5)*.7;flamme((x+.4,y-.6,q+2.6),h,h*.34,46,i*1.3);punkt((x,y-2.5,q+4),(1,.36,.08),900,.6)
    for i in range(5): x=-15+i*8;rauch((x-4,44,3),(x+7,52,24),1.,sc=.3,seed=i)
    streu(['schilf_0'],46,(-9,9,1.6,5.5),b,(1.,1.6),lambda x,y:abs(x)>3.2+y*.3);streu(['laub0_0','tot1_0'],18,(-46,46,30,40),b,(1.3,2.),laub=(.35,.3,.25))
    ho=einfach((.05,.035,.022),.8,bump=.8)
    for i,(x,y,l,d) in enumerate(((-1.8,4.2,1.1,.5),(1.4,6.6,1.4,-.4),(.3,2.7,.6,1.2),(-3.2,9.5,1.5,.2))): brocken((x,y,-.72),(l,.11,.06),ho,60+i,4,.3,dreh=d)
    sonne((.3,.8,.3),(1,.42,.14),.5,.05);nebel((-55,-6,-2),(55,90,20),.007,(.9,.8,.75),.5,.1,6);kamera((0,-3.6,-.18),(.4,20,1.9),27);rechne('fluss',72)

def morgen():
    # Morgen am Ufer unterhalb der Stadt: du liegst im Gras, in der Ferne steht Rauch
    neu();welt((.42,.50,.72),.8,(.30,.22,.18));fl=lambda y:-1.6-y*.02+np.sin(y*.10+.2)*2.6
    b=lambda x,y:fbm(x*.10,y*.10,6,5)*1.5-.55+np.clip(-(x-fl(y))*.10,-2.,.7)-1.6*np.exp(-((x-fl(y)-4.6)/3.1)**2)+np.clip(x-fl(y)-9,0,30)*.10;z=lambda x,y:float(b(x,y))
    gelaende(b,-46,50,-9,95,620,fels((.10,.075,.05),(.26,.20,.13),oben=(.085,.12,.03),ob=(.86,.97),sc=1.3,dist=.03,bump=.6,risse=0),eng=1.5);ufer(b,-.62,-46,50,-9,95,wasser((.015,.035,.04),2.2,.025))
    hu=lambda x,y:np.clip(8.5*np.exp(-(np.clip(np.abs(x+9)-16,0,99)**2+np.clip(np.abs(y-82)-8,0,99)**2)/420)-2.2,-3,20);gelaende(hu,-70,56,48,130,150,fels((.05,.06,.02),(.10,.11,.04),oben=(.08,.11,.03),sc=.4));bau('burg',(-9,82,5.9),.05,1.2,0)
    for i,(x,y) in enumerate(((-15,76),(-8,80),(-1,77),(-22,82))): rauch((x-3,y-3,9),(x+6,y+3,40),1.6,(.045,.04,.04),.20,i)
    streu(['laub0_0','laub1_0','birke_0'],30,(-40,-7,16,74),b,(1.2,1.9),lambda x,y:abs(x+9)>5 or y<26,laub=(1.,.92,.62));streu(['laub0_0','birke_0'],16,(17,44,10,60),b,(1.3,2.1),laub=(1.,.9,.6));natur('birke_0',(-7.4,6.5,z(-7.4,6.5)),1,1.5)
    q=.35;hx,hy=-.35,q+1.0;streu(['gras_0','gras_0','blume_0','busch_0'],900,(-16,3,-3.5,24),b,(.35,.9),lambda x,y:x<fl(y)+.6+rn.normal(0,.8) and not(-2.6<x<1.8 and -1.2<y<2.9));streu(['schilf_0'],60,(-2,9,3.5,26),b,(.9,1.5),lambda x,y:abs(x-fl(y)-2.6)<.5 or abs(x-fl(y)-7.2)<.6)
    st=fels((.08,.075,.07),(.24,.22,.2),sc=1.4,dist=.03)
    for i in range(22): x=rn.uniform(-3,9);y=rn.uniform(-3.6,14);g=rn.uniform(.08,.38);brocken((x,y,z(x,y)+g*.1),(g*1.3,g,g*.7),st,80+i,4) if not(-2.6<x<1.6 and y<3) else None
    figur('held_unter',(-.25,q+.9,z(-.25,q+.9)-.07),1.35,1.,(.14,.04));streu(['gras_0','gras_0','blume_0'],46,(-1.6,1.4,.75,2.9),b,(.22,.42),lambda x,y:abs(y-1.25)>.34)
    ho=einfach((.10,.07,.045),.85,bump=.8);brocken((1.25,.55,z(1.25,.55)+.06),(.62,.07,.06),ho,71,4,.3,dreh=.7);brocken((-1.9,-.5,z(-1.9,-.5)+.05),(.5,.09,.05),ho,72,4,.3,dreh=-.4)
    sonne((.42,.86,.24),(1,.62,.32),5.,.02);nebel((-46,-8,-3),(50,92,9),.009,(1,.93,.86),.65,.12,2.4);flaeche((-5,-7,5),(0,1,.5),5,(.7,.8,1),160);kamera((-.05,-3.4,z(0,-3.4)+1.75),(-.15,4,.62),29);rechne('morgen',64)

if __name__=='__main__':
    for n in sys.argv[1:]: globals()[n]()
