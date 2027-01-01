"""Der Anfang in Eichenhain als Film in sieben Einstellungen. Aufruf: anfang_film.py von bis [schritt], 24 Bilder je Sekunde
Umgebung: BR Breite, PR Proben, BILD Ausgabe, PLATTEN Ordner unter /tmp/w/film (klein oder gross)"""
from filmwerk import *
import filmwerk as FW;_sm=FW._sm;_st=FW._st
from schnitte_anfang import SCH
PLA=os.environ.get('PLATTEN','gross');N=int(33*FPS);von,bis=int(sys.argv[1]),int(sys.argv[2]);sch=int(sys.argv[3]) if len(sys.argv)>3 else 1
sin,cos,PI=math.sin,math.cos,math.pi;f=0;t=0.;q=0.;fb=S.fbm;SKY=dict(sp='speicher',vo='voegel',ra='raid',rb='raid',re='reiter',fl='fluss',mo='morgen')
# Himmel: Mond und Sonne an derselben Stelle wie im Standbild, obwohl der Himmel größer gemalt wird
_h0=FW._him
def _h1(H,W,v,horiz=.55,wolk=None,sterne=0,mond=None,sonne=None,seed=1):
    k=lambda m:m and (.5+(m[0]-.5)/1.6,horiz+(m[1]-horiz)/1.6,m[2]/1.6,m[3],(m[4][0]/1.6,m[4][1]))+tuple(m[5:]);return _h0(H,W,v,horiz,wolk,sterne/1.6,k(mond),k(sonne),seed)
FW._him=_h1
# Böden wie in szenen.py
B_sp=lambda x,y:fb(x*.06,y*.06,5,14)*1.5-.75+np.clip(np.abs(x)-24,0,60)*.05-.10*np.exp(-((x-(.9+np.sin(y*.09)*1.8))/1.3)**2)
B_ra=lambda x,y:fb(x*.07,y*.07,5,12)*1.8-1.+np.clip(y-26,0,60)*.10
B_re=lambda x,y:fb(x*.07,y*.07,5,12)*1.6-14.
_fl=lambda y:-1.6-y*.02+np.sin(y*.10+.2)*2.6
B_mo=lambda x,y:fb(x*.10,y*.10,6,5)*1.5-.55+np.clip(-(x-_fl(y))*.10,-2.,.7)-1.6*np.exp(-((x-_fl(y)-4.6)/3.1)**2)+np.clip(x-_fl(y)-9,0,30)*.10
BOD=dict(sp=B_sp,vo=B_sp,ra=B_ra,rb=B_ra,re=B_re,fl=B_ra,mo=B_mo);e_='sp';hoehe=lambda x,y:float(BOD[e_](np.float64(x),np.float64(y)))
rg=np.random.default_rng(5)
def hin(dx,dy): return math.atan2(dx,-dy)
def dreh_(w,v): c,s=cos(w),sin(w);return np.array([c*v[0]-s*v[1],s*v[0]+c*v[1],v[2]])
def wind(o,amp=.0022,flack=.5):
    """Laub und Gras im Hintergrund wiegen sich, Feuerschein flackert: das Bild der Platte wird an diesen Stellen leicht verschoben"""
    T=o.data.materials[0].node_tree;ti=next(n for n in T.nodes if n.type=='TEX_IMAGE');em=next(n for n in T.nodes if n.type=='EMISSION');im=ti.image;W,H=im.size;a=np.empty(W*H*4,np.float32);im.pixels.foreach_get(a);a=a.reshape(H,W,4)
    r,g,b=[np.clip(a[...,i],1e-4,None) for i in range(3)];w_=lambda m,s:np.asarray(ST_weich(m.astype(np.float32),s))
    laub=np.clip((g/r-.80)*6,0,1)*np.clip((g/b-1.25)*4,0,1);warm=np.clip((r/b-3.2)*.5,0,1)*np.clip(r*3,0,1);ma=np.zeros((H,W,4),np.float32);ma[...,0]=w_(laub,W/260);ma[...,1]=w_(warm,W/90);ma[...,3]=1
    mi=bpy.data.images.new('maske',W,H,float_buffer=True);mi.colorspace_settings.name='Non-Color';mi.pixels.foreach_set(ma.ravel());mi.pack()
    n=lambda ty,**k:(lambda x:[setattr(x,a_,b_) for a_,b_ in k.items()] and x or x)(T.nodes.new(ty));L=T.links.new
    uv=n('ShaderNodeTexCoord');m=n('ShaderNodeTexImage');m.image=mi;m.extension='EXTEND';L(uv.outputs['UV'],m.inputs[0]);sc=n('ShaderNodeSeparateColor');L(m.outputs[0],sc.inputs[0])
    def rausch(skal,det): mp=n('ShaderNodeMapping');mp.inputs['Scale'].default_value=skal;L(uv.outputs['UV'],mp.inputs[0]);no=n('ShaderNodeTexNoise');no.inputs['Scale'].default_value=1;no.inputs['Detail'].default_value=det;L(mp.outputs[0],no.inputs['Vector']);return mp,no
    m1,n1=rausch((22,12,1),2);s1=n('ShaderNodeVectorMath',operation='SUBTRACT');L(n1.outputs[1],s1.inputs[0]);s1.inputs[1].default_value=(.5,.5,.5);s2=n('ShaderNodeVectorMath',operation='MULTIPLY');L(s1.outputs[0],s2.inputs[0]);s2.inputs[1].default_value=(amp*4,amp*1.6,0)
    s3=n('ShaderNodeVectorMath',operation='SCALE');L(s2.outputs[0],s3.inputs[0]);L(sc.outputs[0],s3.inputs['Scale']);s4=n('ShaderNodeVectorMath',operation='ADD');L(uv.outputs['UV'],s4.inputs[0]);L(s3.outputs[0],s4.inputs[1]);L(s4.outputs[0],ti.inputs[0])
    m2,n2=rausch((3,2,1),1);k1=n('ShaderNodeMath',operation='SUBTRACT');L(n2.outputs[0],k1.inputs[0]);k1.inputs[1].default_value=.5;k2=n('ShaderNodeMath',operation='MULTIPLY');L(k1.outputs[0],k2.inputs[0]);L(sc.outputs[1],k2.inputs[1]);k3=n('ShaderNodeMath',operation='MULTIPLY_ADD');L(k2.outputs[0],k3.inputs[0]);k3.inputs[1].default_value=flack*2;k3.inputs[2].default_value=1;L(k3.outputs[0],em.inputs[1])
    return m1,m2
from entwickeln import weich as ST_weich
FE=[];WI=None;WA=[];SC=[]
B_fl=lambda x,y:fb(x*.09,y*.09,5,3)*1.3-2.2+np.clip((y-27)*.30,0,3.1)+np.clip((np.abs(x+4)-13)*.12,0,2)*np.clip(y/12,0,1)
def schilf(n,fl_,b,gr,frei,**k):
    v=set(bpy.data.objects);S.rn=np.random.default_rng(7);S.streu(['schilf_0'],n,fl_,b,gr,frei,**k);SC.extend((o,o.matrix_world.copy(),o.matrix_world.translation.x) for o in bpy.data.objects if o not in v)
FERN=3.   # beim Reiter steht der Hintergrund dreimal so weit weg, damit sich die Häuser bei der Kamerafahrt nicht verziehen
def feuerstelle(x,y,z,h,seed,st=44,li=150):
    if e_=='re': c=SCH['re'][3];x,y,z=[a+FERN*(b-a) for a,b in zip(c,(x,y,z))];h*=FERN;st/=FERN;li*=FERN
    o=F.flamme((x,y,z),h,h*.34,st,seed);p=F.punkt((x,y-1.,z+h*.6),(1,.36,.08),li*h,.5);FE.append((o,p,seed,li*h))
def wasser(x0,x1,y0,y1,wz,farbe,welle,ho):
    m=F.wasser(farbe,welle,ho,.05);o=F.netz('wasser',np.array([[x0,y0,wz],[x1,y0,wz],[x1,y1,wz],[x0,y1,wz]]),[[0,1,2],[0,2,3]],mat=m,glatt=False);WA.extend(x for x in m.node_tree.nodes if x.type=='MAPPING')
def licht():
    global SA
    FE.clear();WA.clear();SC.clear();FW.ZT[0]=8. if e_=='re' else 1
    if e_ in('sp','vo'):
        F.welt((.045,.06,.115),1.,(.012,.011,.012));z=hoehe(-3.9,5.4);F.punkt((-3.9,5.4,z+2.2),(1,.50,.16),230,.12);F.punkt((-6,3.4,1.6),(1,.5,.16),60,.2);F.sonne((-.55,.55,.62),(.60,.74,1),1.9,.02);F.flaeche((3,-6,4),(1,2,1),4,(.45,.58,1),70);SA=F.einfach((.34,.25,.15),.95,bump=.7,flecken=.3,sc=5);SA.use_fake_user=True
        if e_=='vo': F.flaeche((9,96,16),(1,0,1),34,(1,.36,.09),52000);F.sonne((.10,.95,.22),(1,.38,.11),2.2,.05)
    elif e_ in('ra','rb'):
        F.welt((.03,.032,.055),1.,(.02,.012,.01))
        for i,(x,y,h,g) in enumerate([(-6.8,6.6,4.4,2.6),(-4.8,8.6,3.6,3.2),(7.2,6.8,2.6,2.8),(11.6,12,2.4,3.6),(-11,12.6,4.2,3.),(5.2,17,2.5,3.2),(14.6,20,2.3,4.5),(-3.6,19,3.4,2.6),(1,26,4.3,4),(-1.9,6.2,0,1.3),(3.2,10.5,0,1.6)]): feuerstelle(x,y,hoehe(x,y)+h*.8,g,i*1.3)
        F.flaeche((-6,-9,8),(0,4,1),7,(.40,.50,.9),320);F.sonne((.4,.6,.7),(.5,.62,1),.9,.02)
    elif e_=='re':
        F.welt((.04,.035,.05),1.,(.05,.02,.01));r=np.random.default_rng(11)
        for i in range(13): x,y=r.uniform(-30,30),r.uniform(24,75);h=r.uniform(3,6);feuerstelle(x,y,hoehe(x,y)+3,h,i*1.3,44,120)
        F.flaeche((0,12,-9),(0,17,3),10,(1,.36,.10),3600);F.strahler((5.4,25.5,9.8),(.4,16.2,4.8),.7,(1,.45,.18),9000,.8);F.flaeche((-9,4,11),(0,17,4),6,(.42,.52,.9),1500)
    elif e_=='fl':
        F.welt((.03,.03,.05),1.,(.02,.012,.01))
        for i,(x,y) in enumerate(((-9,41),(-3,40),(4,41),(10,40),(16,42),(1,49),(-14,46),(8,49),(21,48),(-19,50))): h=3.2+(i*7%5)*.7;feuerstelle(x+.4,y-.6,max(fb(x*.09,y*.09,5,3)*1.3-2.2+min(3.1,max(0,(y-27)*.30)),6.5*math.exp(-((x-3)**2+(y-66)**2)/900)-.8)+2.8,h,i*1.3,46,300)
        wasser(-60,60,-8,60,-.75,(.008,.014,.02),1.1,.09);F.sonne((.3,.8,.3),(1,.42,.14),.5,.05);schilf(46,(-9,9,1.6,5.5),B_fl,(1.,1.6),lambda x,y:abs(x)>3.2+y*.3);SA=F.einfach((.05,.035,.022),.8,bump=.8);SA.use_fake_user=True
    else:
        F.welt((.42,.50,.72),.8,(.30,.22,.18));wasser(-46,50,-9,95,-.62,(.015,.035,.04),2.2,.025);F.sonne((.42,.86,.24),(1,.62,.32),5.,.02);F.flaeche((-5,-7,5),(0,1,.5),5,(.7,.8,1),160);schilf(60,(-2,9,3.5,26),B_mo,(.9,1.5),lambda x,y:abs(x-_fl(y)-2.6)<.5 or abs(x-_fl(y)-7.2)<.6)
def puls():
    """Flammen züngeln, Licht flackert, Wasser fließt, Laub wiegt sich"""
    for o,p,s,li in FE:
        for n in o.data.materials[0].node_tree.nodes:
            if n.type=='MAPPING': n.inputs['Location'].default_value=(s*3.1,s*1.7,s-t*1.7)
        p.data.energy=li*(1+.25*sin(t*17+s*5)+.18*sin(t*29+s*3))
    for o,M,x in SC: o.matrix_world=M@Matrix.Rotation(.035*sin(t*1.6+x*1.7)+.02*sin(t*3.1+x*3),4,'Y')
    for n in WA: n.inputs['Location'].default_value=(t*.22,t*.10,t*.45)
    if WI: WI[0].inputs['Location'].default_value=(-t*.9,0,t*.7);WI[1].inputs['Location'].default_value=(0,0,t*5.5)
def rauch_(x,y,z,hoch,n,gr,farbe=(.012,.009,.009),st=.5,zug=.25):
    for i in range(n): a=(t*.13+i/n)%1;staub(x+zug*a*hoch+sin(i*2.1+t*.5)*gr*.3,y,z+a*hoch,gr*(.5+1.5*a),st*min(1,a*6)*(1-a)**.7,farbe)
def kam(p0,p1,z0,z1,u,l,k=.01,lg=0):
    r=ruck(t,k) if not lg else tuple(k*sin(t*w_+i*2)for i,w_ in enumerate((.9,1.1,1.4)));F.kamera(tuple(a+b for a,b in zip(mix(p0,p1,u),r)),tuple(a+b for a,b in zip(mix(z0,z1,u),ruck(t,k*1.3,4) if not lg else (0,0,r[2]*2))),l)
def renn(id,x0,y0,dr,v,off=0,r=.5):
    x,y=x0+sin(dr)*v*q,y0-cos(dr)*v*q;i=int(q*FPS+off+1e-6)%72;z=hoehe(x,y);schatten(x,y,z,r);fig(id,i,(x,y,z+max(0,-tief(id,i))),dr,1.)
    for j in range(2): a=(t*2.6+j/2+off*.13)%1;staub(x-sin(dr)*(.3+a*1.5),y+cos(dr)*(.3+a*1.5),z+.12+a*.35,.22+a*.6,.45*(1-a)**1.2)
def maulk(i,p,dr,gr): F.FIG=FOL;return S.maul(f'dk_{i:03d}',p,dr,gr)
def speie(m,zi,an,r,st,li=1.):
    if an<=.02: return
    fl=1+.18*sin(t*23)+.12*sin(t*37+1);u=.2+.8*an;b=mix(m,zi,u);feuer(m,b,r*(.4+.6*u),st*min(1,an*1.5)*fl,t);w=mix(m,zi,.72*u);F.punkt((w[0],w[1],w[2]+.8),(1,.36,.08),2600*an*fl*li,1.)
GP=rg.uniform((-12,-4,-1),(14,20,9),(260,3));GV=rg.uniform((-1.2,-1.,.3),(.3,.4,1.5),(260,3))
def glut(n=260,st=30,gr=.02,mi=(0,0,0)):
    P=GP[:n]+np.array(mi);k=np.array(bpy.context.scene.camera.location);nah=np.linalg.norm(P+GV[:n]*(t%5)-k,axis=1)>3;funken(P[nah],GV[:n][nah],t%5,gr,st=st,fall=-.05)
# ---- Einstellungen ----
def held(id,i,x,y,dr): z=hoehe(x,y);schatten(x,y,z,.5);fig(id,i,(x,y,z+max(0,-tief(id,i))),dr,1.05);return z
def sack(p,gr,s,dr): S.sack(tuple(p),gr,SA,s,dr)
def sp():
    i=int(round(q*FPS));dr=PI+.30;x,y=1.75+sin(dr)*.95*q,-.7-cos(dr)*.95*q;z=held('tr',i,x,y,dr);w=sin(q*2*PI/1.3*2);sack(np.array([x,y,z+1.70+.018*w])+dreh_(dr,(.20,-.02,0)),(.21,.40,.19),51,dr+.15)
    u=q/5;kam((.50,-4.9,1.62),(.22,-4.35,1.5),(.45,9,2.3),(-.1,9,2.5),ss(0,1,u),27,.012,1)
nV=130;VP=rg.uniform((-16,26,4),(26,64,15),(nV,3));VV=rg.normal((-2.4,-13,.9),(1.3,1.8,.5),(nV,3));VF=rg.uniform(3.2,5.2,nV);VO=rg.uniform(0,6.3,nV);VG=rg.uniform(.42,.62,nV)
def vo():
    i=int(round(q*FPS));x,y=.55,2.6;z=held('hs',i,x,y,PI+.12);sack((x+.75,y+.45,hoehe(x+.75,y+.45)+.17),(.36,.24,.20),51,.5)
    P=[];T=[];P0=np.array([[0,-.30,0],[.07,0,.03],[0,.42,0],[-.07,0,.03],[.42,-.02,.3],[.92,.14,.42],[.38,.20,.24],[-.42,-.02,.3],[-.92,.14,.42],[-.38,.20,.24]]);FL=np.array([[0,1,2],[0,2,3],[1,4,6],[4,5,6],[1,6,2],[3,9,7],[7,9,8],[3,2,9]])
    for j in range(nV):
        p=VP[j]+VV[j]*q+np.array([sin(q*2+VO[j])*.8,0,sin(q*3+VO[j])*.4]);a=sin(q*VF[j]*6.28+VO[j]);V=P0.copy();V[4:,2]*=a;V[[5,8],2]*=1+.5*cos(q*VF[j]*6.28+VO[j]);w=hin(-VV[j][0],-VV[j][1]);c,s=cos(w),sin(w);V=V*VG[j]*1.15
        if p[1]<-2.5: continue
        P.append(np.stack([c*V[:,0]-s*V[:,1],s*V[:,0]+c*V[:,1],V[:,2]],1)+p);T.append(FL+10*(len(P)-1))
    m=F.einfach((.006,.006,.008),.9);F.netz('voegel',np.concatenate(P),np.concatenate(T),mat=m,glatt=False)
    u=q/4.5;kam((.35,-4.7,1.5),(.35,-4.25,1.35),(.25,9,2.9),(.45,9,4.6),ss(.1,.9,u),25,.012,1);staub(0,0,-50,.1,.1)
def ra():
    i=min(167,14+int(round(q*FPS)));u=ss(0,1.9,q);D=(10-8.4*u-1.6*ss(1.5,4,q),32-12*u-2*ss(1.5,4,q),8.5-3.2*u+.25*sin(q*5));dr=-.80+.42*u;fig('dk',i,D,dr,1.55,glut=16,ton=(.7,.66,.66));m=maulk(i,D,dr,1.55);w=ss(1.3,3.8,q);speie(m,mix((3.6,7.6,3.4),(-6.6,7.2,4.4),w),ss(1.15,1.5,q),1.6,26)
    renn('v2',.9,6.8,.06,6.0,0);renn('v1',-.9,5.2,-.04,5.3,20);renn('v3',-.1,4.6,.02,3.75,9);renn('v4',2.0,-9.6,PI+.10,6.6,5);renn('v5',-3.4,9.5,.75,5.3,30);renn('v6',-.5,15.5,.03,5.6,33);renn('v1',.7,18.5,.02,5.3,50);renn('v5',-1.3,21,-.02,5.4,11)
    for x,y,z,k in ((-5.5,8.5,6,1),(7,8,5,1.2),(1,26,7,1.5)): rauch_(x,y,z,9*k,4,1.0*k)
    u=q/4;kam((.5,-8.1,1.45),(-.1,-7.0,1.25),(1.2,10,4.9),(-.6,10,4.7),ss(0,1,u),24,.02+.05*ss(1.2,1.5,q));glut()
def rb():
    i=min(167,58+int(round(q*FPS)));u=q/3;y=32-25*u;D=(.6+sin(q*2)*.6,y,5.2-1.6*ss(0,1,u)+.25*sin(q*5));dr=.05*sin(q*2);fig('dk',i,D,dr,1.55,glut=16,ton=(.7,.66,.66));m=maulk(i,D,dr,1.55);zy=max(3.6,m[1]-9);speie(m,(sin(q*3)*1.2,zy,hoehe(0,zy)+.2),ss(.15,.5,q),1.7,26,.8)
    renn('v2',1.5,8.5,.05,5.9,12);renn('v1',-1.15,6.2,-.05,5.3,2);renn('v3',.55,4.6,.03,3.75,20);renn('v6',-.25,10.5,.0,5.6,40);renn('v4',-2.2,11.5,.14,6.8,25)
    for x,y,z,k in ((-5.5,8.5,6,1),(7,8,5,1.2)): rauch_(x,y,z,9*k,4,1.0*k)
    kam((.3,-4.0,.95),(.0,-3.6,.80),(.2,12,4.65),(.2,12,5.6),ss(0,1,u),19,.03+.06*ss(.3,2.6,q));glut(mi=(0,2,0))
def umhang(p,dr,g):
    """weiter Mantel über Schultern, Armen und Sattel: nur Umhang und Krone sind zu erkennen"""
    R=[(1.06,.10,.10),(.99,.17,.15),(.91,.33,.23),(.78,.41,.30),(.55,.46,.36),(.25,.53,.43),(-.05,.60,.50),(-.28,.66,.56)];n=96;w=np.linspace(0,2*PI,n,endpoint=False);P=[]
    for j,(z,a,b) in enumerate(R):
        k=j/7;fa=1+.10*k*np.sin(w*9+1.3*np.sin(w*2))+.05*k*np.sin(w*17+t*3);hi=np.clip(np.sin(w),0,1)*k**1.5;x=np.cos(w)*a*fa;y=np.sin(w)*b*fa+hi*(.45+.16*np.sin(t*9-k*5+w*3));P.append(np.stack([x,y,z+hi*(.16+.10*np.sin(t*7-k*4))+0*w],1))
    i=np.arange(n);j=(i+1)%n;I=np.concatenate([np.concatenate([np.stack([a*n+i,a*n+n+i,a*n+n+j],1),np.stack([a*n+i,a*n+n+j,a*n+j],1)]) for a in range(7)]);P=np.concatenate(P);c,s=cos(dr),sin(dr);P=P*g;P=np.stack([c*P[:,0]-s*P[:,1],s*P[:,0]+c*P[:,1],P[:,2]],1)+np.array(p)
    o=F.netz('umhang',P,I,mat=F.einfach((.006,.005,.006),.9));o['fig']=1;FW._nr[0]+=1;o['bau']=FW._nr[0]
def re():
    i=min(167,24+int(round(q*FPS)));dw=-.80;gr=1.5;hb=.22*sin(q*6.3);D=(1.2,17,-4.2+hb);fig('dk',i,D,dw,gr,glut=16,ton=(.62,.56,.56));auf=lambda x,y,h:np.array(D)+gr*dreh_(dw,(x,y,h))
    cu=ss(.05,.95,q/5.5);kp=mix((-4.6,-1.0,4.7),(-2.0,7.6,7.0),cu);rx,ry,rz=auf(0,-.75,5.33);g=1.85;blick_=ss(3.0,4.3,q);d0=dw+.1;dr=d0+(hin(kp[0]-rx,kp[1]-ry)-d0)*blick_
    F.WEHEN=(.75,t,0);fig('ku',int(round(q*FPS))%120,(rx,ry,rz),dr,g,ton=(.010,.008,.009),ohne=('mensch','rs_robe_m','rs_umhang_m','rs_waldlaeufer_m'));F.WEHEN=None;umhang((rx,ry,rz),dr,g);kp_=np.array([rx,ry,rz+1.10*g]);n=dreh_(dr,(.0,-.035*g,-.02));A=S._ico_(4)
    F.netz('leer',A[0]*np.array([.118,.118,.15])*g*.9+kp_+n,A[1],mat=F.einfach((0,0,0),1));S.aschenkrone(tuple(kp_+np.array([0,.05*g*cos(dr),.085*g])),.158*g,(.10,0),glut=.12)
    m=maulk(i,D,dw,gr);speie(m,(-15,8,-4),ss(.55,.95,q)*(1-ss(4.4,4.8,q)),1.5,26,.7)
    kam((-4.6,-1.0,4.7),(-2.0,7.6,7.0),(-1.6,15,3.3),(rx,ry,rz+.92*g),cu,26+10*cu,.012+.03*(1-cu));glut(mi=(-2,4,0))
def fl():
    for j,(x,y,l,d) in enumerate(((-1.8,4.2,1.1,.5),(1.4,6.6,1.4,-.4),(.3,2.7,.6,1.2),(-3.2,9.5,1.5,.2))): F.brocken((x+.26*q,y-.10*q,-.73+.03*sin(t*1.7+j*2)),(l,.11,.06),SA,60+j,4,.3,dreh=d+.08*q)
    for j in range(5): rauch_(-7.3+j*3.1+.9*sin(j*4),21+j%2,3.0,11+2*(j%3),14,1.5+.3*(j%2),(.026,.014,.011),.8,.35)
    si=ss(3.9,5.0,q);b=lambda w,p:sin(t*w+p);kam((-.35+.05*b(1.3,0),-3.9,-.22+.07*b(1.9,1)-.42*si),(.35+.05*b(1.3,0),-3.3,-.22+.07*b(1.9,1)-.42*si),(-.2,20,2.1+.35*b(1.1,2)+2.5*si),(.7,20,2.1+.35*b(1.1,2)+2.5*si),q/5,26,.006,1);glut(120,24,.02,(0,6,0))
def mo():
    a=.35;vor=set(bpy.data.objects);fig('li',0,(-.25,a+.9,hoehe(-.25,a+.9)-.07),1.35,1.,neig=(.14,.04));c=np.array([-.25,a+.9,0])+dreh_(1.35,(0,-.15,0))
    for o in bpy.data.objects:   # Brust hebt und senkt sich
        if o not in vor and o.type=='MESH':
            n=len(o.data.vertices);P=np.empty(n*3,np.float32);o.data.vertices.foreach_get('co',P);P=P.reshape(-1,3);b=P[:,1];w=np.exp(-((P[:,1]-BR)/.17)**2)*(P[:,2]>.27);P[:,2]+=w*.020*(1+sin(q*2.3-1.2));o.data.vertices.foreach_set('co',P.ravel())
    for j,(x,y) in enumerate(((-15,76),(-8,80),(-1,77),(-22,82))): rauch_(x,y,9,26,5,3.2,(.16,.145,.14),.30)
    u=ss(0,1,q/6);kam((-.75,-2.5,1.15),(-.05,-3.5,1.72),(-.35,4,.45),(-.15,4,.72),u,27,.008,1)
BR=.16
def glatt_(e):
    """Tiefe der Platte für das Relief vorbereiten: Himmel bekommt die Tiefe des nächsten festen Punktes (die Deckkraft schneidet ihn aus), dann reißen die Umrisse nicht"""
    d=np.load(f'/tmp/w/film/{PLA}/s_{e}_platte.npz');z=d['z'].copy();H,W=z.shape;n=f'{PLA}/g{os.getpid()}_{e}'
    if e=='re': z[:]=100.
    else:
        zk=z[::4,::4].copy();fest=zk<1e8
        for _ in range(4):
            if fest.all(): break
            m=np.where(fest,zk,0);w=fest.astype(np.float32);s_=sum(np.roll(m,r,x) for r in(-1,1) for x in(0,1));c_=sum(np.roll(w,r,x) for r in(-1,1) for x in(0,1));neu_=(~fest)&(c_>0);zk[neu_]=s_[neu_]/c_[neu_];fest|=neu_
        zk[~fest]=66;g=np.repeat(np.repeat(zk,4,0),4,1)[:H,:W];z=np.where(z>1e8,g,z)
    # Nebelschleier im Himmel wegnehmen, sonst zeigt sich an Dachkanten ein heller Saum
    c=d['c'].astype(np.float32);a=d['a'].astype(np.float32);g=dict(sp=.12,vo=.12,ra=.26,rb=.26,mo=.14,fl=.05,re=0)[e];a2=np.where(d['z']>1e8,np.clip((a-g)/(1-g),0,1),a);c=c*(a2/np.maximum(a,1e-3))[...,None]
    if e in('fl','ra','rb'):   # fester Rauch endet an Kastenrändern: im Himmel je Zeile nur den gleichmäßigen Dunst behalten, Rauch kommt bewegt dazu
        h=d['z']>1e8
        for y in range(len(a2)):
            if h[y].sum()>20: m=np.percentile(a2[y][h[y]&(a[y]<.9)],12) if (h[y]&(a[y]<.9)).sum()>20 else 1;k=np.where(h[y],np.minimum(1,m/np.maximum(a2[y],1e-3)),1);w=np.clip((a[y]-.6)/.35,0,1);k=(k+(1-k)*w).astype(np.float32);a2[y]*=k;c[y]*=k[:,None]
    np.savez(f'/tmp/w/film/{n}_platte.npz',c=c,a=a2,z=z);import shutil;shutil.copy(f'/tmp/w/film/{PLA}/s_{e}_kam.json',f'/tmp/w/film/{n}_kam.json');return n
F.neu();S.neu=lambda:None;akt=None;FW._him=_h1
for f in range(von,min(N,bis),sch):
    t0=time.time();t=f/FPS;e=next(k for k,v in SCH.items() if v[0]<=t<v[1])
    if e!=akt:
        e_=e;F.neu();_sm[0]=None;_st.clear();FW._hz.clear();licht();po=platte(glatt_(e));po.visible_glossy=e=='fl';po.matrix_world=Matrix.Translation(SCH[e][3])@Matrix.Scale(FERN,4)@Matrix.Translation([-a for a in SCH[e][3]]) if e=='re' else Matrix();WI=wind(po);os.remove(f'/tmp/w/film/{PLA}/g{os.getpid()}_{e}_platte.npz');akt=e;BLICK.clear();v_=set(bpy.data.objects);tt,ff=t,f;f=math.ceil(SCH[e][0]*FPS-1e-6);t=f/FPS;q=t-SCH[e][0];globals()[e]();blick();raeume(v_);t,f=tt,ff
    unscharf();bpy.context.scene.view_layers[0].pass_alpha_threshold=.998 if e in('fl','mo','ra','rb') else .95;vor=set(bpy.data.objects);f0=f;df=1 if (f0+1)/FPS<SCH[e][1]-1e-6 and f0+1<N else -1;f=f0+df;t=f/FPS;q=t-SCH[e][0];globals()[e]();dann=merke(vor);raeume(vor);f=f0;t=f/FPS;q=t-SCH[e][0];puls();globals()[e]();wege(vor,dann,df);zurkamera([o for o in bpy.data.objects if o not in vor]);t1=time.time();rechne(f'anfang_{f:03d}',SKY[e]);raeume(vor);print('BILD',f,e,round(t1-t0,1),round(time.time()-t0,1),flush=True)
