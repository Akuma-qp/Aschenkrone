# Haartexturen: python3 haartextur.py ZIELORDNER -> haar_f.webp (Helligkeit) und haar_n.webp (Blau = Deckung)
# 8 Spalten: 0-3 dichte glatte Strähnen, 4 lichte Strähne, 5-6 gelockt, 7 oben Stoppeln (kachelbar), 7 unten gedrehte Strähne (Zopf, Rasta)
import sys,numpy as np
from PIL import Image,ImageDraw,ImageFilter
W,H,S=256,1024,2
rng=np.random.default_rng(5)
def karte(n,breite,welle=0,wl=.25,spitze=(.70,1.0),dick=(.55,1.25),buend=6,anfang=.05,frei=0.):
    """n einzelne Haare in Bündeln: vorn und hinten verschieden lang, zu den Spitzen hin laufen die Bündel zusammen"""
    f=Image.new('L',(W*S,H*S),120);a=Image.new('L',(W*S,H*S),0);df,da=ImageDraw.Draw(f),ImageDraw.Draw(a)
    t=np.linspace(0,1,64);cl=np.linspace(-breite*.86,breite*.86,buend)+rng.normal(0,breite*.07,buend);ph=rng.uniform(0,6.28,buend);he=rng.uniform(-.10,.10,buend);la=rng.uniform(-.13,.0,buend)
    x0=np.sort(rng.uniform(-breite,breite,n));o=rng.permutation(n)
    for q,i in enumerate(o):
        k=np.argmin(abs(cl-x0[i]));einzeln=rng.random()<frei;r=(x0[i]-cl[k])/(breite/buend);e=np.clip(rng.uniform(*spitze)+la[k]-.16*min(1.4,abs(r))**2*rng.random()-.10*(abs(x0[i])/breite)**4,.3,1.);t0=rng.random()**2*anfang*(1+2.5*(abs(x0[i])/breite)**3);tt=t0+t*(e-t0)
        zu=(0 if einzeln else .72)*np.clip(tt/e,0,1)**2.1;x=x0[i]+(cl[k]-x0[i])*zu+rng.normal(0,.010)*np.sin(tt*rng.uniform(3,7)+rng.uniform(0,6))+(rng.normal(0,.05)*tt**2 if einzeln else 0)
        if welle:x=x*.72+welle*np.sin(tt*6.283/wl+ph[k]*.35+rng.normal(0,.22))*np.minimum(1,tt*6+.3)
        # Bündel rund schattieren: Mitte hell, Rand dunkel, oben liegende Haare heller
        g=int(255*np.clip(.68+he[k]*.7+.11*q/n-.11*min(1.3,abs(r))**2+rng.normal(0,.055),.30,1));w=rng.uniform(*dick)*S
        P=[((.5+u)*W*S,v*H*S) for u,v in zip(x,tt)]
        for s in range(len(P)-1):
            b=max(2,int(round(w*(1-.62*max(0,(tt[s]/e-.60)/.40)))));df.line(P[s:s+2],fill=g,width=b);da.line(P[s:s+2],fill=255,width=b)
    # Farbe unter die Lücken ziehen, damit Ränder nicht dunkel ausfransen
    F=np.asarray(f.resize((W,H),Image.BOX),float);A=np.asarray(a.resize((W,H),Image.BOX),float)/255
    B=np.asarray(Image.fromarray((F*A).astype('u1')).filter(ImageFilter.GaussianBlur(7)),float)/np.maximum(np.asarray(Image.fromarray((A*255).astype('u1')).filter(ImageFilter.GaussianBlur(7)),float)/255,.02)
    return np.where(A>.5,F,np.where(B<60,140,np.clip(B,90,235))),A
f=np.zeros((H,W*8));a=np.zeros((H,W*8))
for c in range(8):
    if c<4:F,A=karte(640,.49,buend=[6,8,7,5][c],spitze=(.88,1.0),dick=(.8,1.5),frei=.04)
    elif c==4:F,A=karte(150,.44,buend=6,spitze=(.66,1.0),dick=(1.1,1.8),anfang=.12,frei=.25)
    elif c<7:F,A=karte(420,.32,welle=.17,wl=[.17,.21][c-5],buend=4,spitze=(.84,1.0),frei=.05)
    else:
        # Stoppeln: Schwellwertbild, je höher der Wert, desto länger bleibt das Haar beim Ausdünnen stehen
        h=H//2;F=np.full((h,W),146.);A=np.full((h,W),.0);A[:]=rng.uniform(.50,.62,(h,W))
        Z0=np.zeros((h,W))
        for i in range(8200):
            x,y=rng.integers(0,W),rng.integers(0,h);l=rng.integers(7,17);d=rng.normal(0,.35);w=rng.uniform(.58,1.2);g=rng.uniform(120,215)
            for s in range(l):
                X,Y=int(x+d*s)%W,(y+s)%h
                if w>A[Y,X] or not Z0[Y,X]:A[Y,X]=w;F[Y,X]=g;Z0[Y,X]=1
        # Flaum (v .26 bis .49): wenige einzelne, spitz auslaufende Härchen für den Haaransatz und ganz kurze Schnitte
        y0,y1=int(.26*H),int(.495*H);b=Image.new('L',(W*4,(y1-y0)*4),0);g=Image.new('L',b.size,165);db,dg=ImageDraw.Draw(b),ImageDraw.Draw(g)
        for i in range(15):
            x=(i+.5+rng.normal(0,.35))/15*.94+.03;e=rng.uniform(.45,.98);t0=rng.random()*.10;k=rng.normal(0,.05);w0=rng.uniform(8,12)*4;ton=int(rng.uniform(125,215))
            for z in np.linspace(0,1,60):
                w=w0*(1-z)**.6*min(1,.35+z*5);X,Y=(x+k*z*z)*W*4,(t0+(e-t0)*z)*(y1-y0)*4
                for dd,cc in((db,255),(dg,ton)):dd.ellipse([X-w/2,Y-3,X+w/2,Y+3],fill=cc)
        A[y0:y1]=np.asarray(b.resize((W,y1-y0),Image.BOX),float)/255;F[y0:y1]=np.asarray(g.resize((W,y1-y0),Image.BOX),float)
        yy,xx=np.mgrid[0:h,0:W];u=(xx/W+yy/h*4)%1;r=np.abs(u*2-1);fi=np.sin((xx/W*3+yy/h*44)*6.283+rng.normal(0,.5,(h,W)))
        F2=(132+80*(1-r**2.2))*(1+.12*fi)+rng.normal(0,7,(h,W));F=np.r_[F,F2];A=np.r_[A,np.ones((h,W))]
    f[:,c*W:c*W+W]=F;a[:,c*W:c*W+W]=A
Z=sys.argv[1]+'/';F=Image.fromarray(np.clip(f,0,255).astype('u1'));A=np.clip(a*255,0,255).astype('u1')
F.convert('RGB').save(Z+'haar_f.webp',quality=74,method=6)
Image.merge('RGB',(Image.new('L',F.size,128),Image.new('L',F.size,128),Image.fromarray(A))).save(Z+'haar_n.webp',quality=72,method=6)
