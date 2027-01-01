# Schlacht am Aschenpass: brüllen, Feuer speien, Ritter stürmen an
_b=lambda x,y:F.fbm(x*.14,y*.14,7,6)*1.9+np.clip(np.abs(x)-10,0,40)**1.3*.34*(.5+F.fbm(x*.09,y*.09,6,8,.5,True))-1.0
hoehe=lambda x,y:float(_b(np.float64(x),np.float64(y)))
D=(4.6,13)
def aufbau():
    F.welt((.10,.075,.075),1.,(.03,.018,.014))
    F.sonne((.5,.8,.5),(1,.45,.22),2.4,.03);F.flaeche((-6,-10,7),(0,2,1),7,(.45,.55,.9),420)
    for x,y,h in ((-10,8,2.2),(-8,12,1.7),(10,5,1.6),(13,10,2.),(-14,5,1.8)): F.punkt((x,y-.5,hoehe(x,y)+h*.6),(1,.35,.08),240,.4)
    F.flaeche((-3,1,5.5),(4,12,4),4,(1,.55,.30),800)
    return [F.punkt((-3.2,3.6,1.8),(1,.36,.08),0,1.),F.punkt((.6,7.4,3.4),(1,.4,.1),0,.6)]
def weg(P,t):
    """Punkte (t,x,y): glatte Bahn, Laufrichtung aus der Bewegung"""
    T=[p[0] for p in P];x=np.interp(t,T,[p[1] for p in P]);y=np.interp(t,T,[p[2] for p in P]);return float(x),float(y)
def stehe(id,f,x,y,dreh,gr=1,r=.55,**k): z=hoehe(x,y);schatten(x,y,z,r);fig(id,f,(x,y,z),dreh,gr,**k);return z
def bild(f,t,L):
    an=ss(2.0,2.35,t)*(1-ss(5.15,5.4,t));fl=1+.18*math.sin(t*23)+.12*math.sin(t*37+1);L[0].data.energy=2600*an*fl;L[1].data.energy=900*an*fl
    sw=-.62+.10*math.sin((t-2)*1.15)*ss(1.6,3,t);p=(*D,hoehe(*D)+.22);fig('drache',f,p,sw,1.75,glut=14,ton=(.75,.72,.72))
    if an>.02:
        a=maul(f,p,sw,1.75);q=.55+.9*math.sin((t-2)*1.15);zi=(-4.6+q*1.0,1.8+q*.6,hoehe(-4.6,1.8)+.5);u=.25+.75*ss(2.0,2.4,t);feuer(a,mix(a,zi,u),1.75*(.5+.5*u),26*an*fl,t)
    x,y=weg([(0,-3.7,-3.9),(2,-2.9,-.3),(9,-2.9,-.3)],t);stehe('links',f,x,y,2.9,1.03)
    x,y=weg([(0,-1.5,-4.6),(1.9,-.95,-1.9),(5.2,-.95,-1.9),(7,-.4,1.8)],t);stehe('mitte',f,x,y,2.8,1.05)
    x,y=weg([(0,2.5,-4.2),(7,.9,9.)],t);stehe('speer',f,x,y,2.98,1.03)
    x,y=weg([(0,4.6,.4),(2.9,3.2,8.4),(9,3.2,8.4)],t);stehe('hieb',f,x,y,2.95 if t<2.9 else 2.7,1.03)
    x,y=weg([(0,9.2,-1.2),(7,3.2,14)],t);z=stehe('pferd',f,x,y,2.75,1.,1.3);fig('reiter',f,(x,y,z+S.REIT),2.75,1.)
    u=t/7;k=.012+.05*(1-ss(.9,1.5,t))+.045*an;r=ruck(t,k);F.kamera(tuple(a+b for a,b in zip(mix((-.95,-7.1,1.3),(.35,-6.0,1.55),u),r)),tuple(a+b for a,b in zip(mix((.7,6,2.75+.32*(1-ss(.9,2.0,t))),(1.1,6,2.85+.6*ss(5,6.2,t)),u),ruck(t,k*1.6,4))),27)
