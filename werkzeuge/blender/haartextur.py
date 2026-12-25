# Haartexturen: python3 haartextur.py ZIELORDNER -> haar_f.webp (Helligkeit) und haar_n.webp (Blau = Deckung)
# 8 Spalten: 0-3 dichte glatte Strähnen, 4 lichte Strähne, 5-6 gelockt, 7 oben Stoppeln (kachelbar), 7 unten gedrehte Strähne (Zopf, Rasta)
import sys,numpy as np
from PIL import Image,ImageDraw,ImageFilter
W,H,S=128,512,3
rng=np.random.default_rng(5)
def karte(n,breite,welle=0,wl=.25,spitze=(.70,1.0),dick=(1.0,2.0),buend=5):
    f=Image.new('L',(W*S,H*S),120);a=Image.new('L',(W*S,H*S),0);df,da=ImageDraw.Draw(f),ImageDraw.Draw(a)
    t=np.linspace(0,1,70);cl=rng.uniform(-breite*.8,breite*.8,buend);ph=rng.uniform(0,6.28,buend)
    x0=np.sort(rng.uniform(-breite,breite,n));o=rng.permutation(n)
    for q,i in enumerate(o):
        k=np.argmin(abs(cl-x0[i]));e=rng.uniform(*spitze)-.10*(abs(x0[i])/breite)**3;tt=t*e
        x=x0[i]+(cl[k]-x0[i])*.45*tt**2+rng.normal(0,.012)*np.sin(tt*rng.uniform(2,5)+rng.uniform(0,6))
        if welle:x=x*.72+welle*np.sin(tt*6.283/wl+ph[k]*.35+rng.normal(0,.22))*np.minimum(1,tt*6+.3)
        g=int(255*np.clip(.50+.40*q/n+rng.normal(0,.075),.32,1));w=rng.uniform(*dick)*S
        P=[((.5+u)*W*S,v*H*S) for u,v in zip(x,tt)]
        for s in range(len(P)-1):
            b=max(1,int(round(w*(1-.62*max(0,(tt[s]/e-.72)/.28)))));df.line(P[s:s+2],fill=g,width=b);da.line(P[s:s+2],fill=255,width=b)
    # Farbe unter die Lücken ziehen, damit Ränder nicht dunkel ausfransen
    F=np.asarray(f.resize((W,H),Image.BOX),float);A=np.asarray(a.resize((W,H),Image.BOX),float)/255
    B=np.asarray(Image.fromarray((F*A).astype('u1')).filter(ImageFilter.GaussianBlur(5)),float)/np.maximum(np.asarray(Image.fromarray((A*255).astype('u1')).filter(ImageFilter.GaussianBlur(5)),float)/255,.02)
    return np.where(A>.5,F,np.where(B<60,140,np.clip(B,90,235))),A
f=np.zeros((H,W*8));a=np.zeros((H,W*8))
for c in range(8):
    if c<4:F,A=karte(150,.47,buend=[4,5,6,3][c],spitze=(.80,1.0),dick=(1.1,2.3))
    elif c==4:F,A=karte(46,.40,buend=4,spitze=(.60,1.0),dick=(.9,1.7))
    elif c<7:F,A=karte(120,.30,welle=.17,wl=[.17,.21][c-5],buend=3,spitze=(.80,1.0),dick=(1.0,2.0))
    else:
        # Stoppeln: Schwellwertbild, je höher der Wert, desto länger bleibt das Haar beim Ausdünnen stehen
        h=H//2;F=np.full((h,W),118.);A=np.full((h,W),.0);A[:]=rng.uniform(.50,.62,(h,W))
        Z0=np.zeros((h,W))
        for i in range(4200):
            x,y=rng.integers(0,W),rng.integers(0,h);l=rng.integers(4,9);d=rng.normal(0,.35);w=rng.uniform(.60,1.2);g=rng.uniform(125,215)
            for s in range(l):
                X,Y=int(x+d*s)%W,(y+s)%h
                if w>A[Y,X] or not Z0[Y,X]:A[Y,X]=w;F[Y,X]=g;Z0[Y,X]=1
        yy,xx=np.mgrid[0:h,0:W];u=(xx/W+yy/h*4)%1;r=np.abs(u*2-1);fi=np.sin((xx/W*3+yy/h*22)*6.283+rng.normal(0,.5,(h,W)))
        F2=(105+115*(1-r**2.2))*(1+.13*fi)+rng.normal(0,7,(h,W));F=np.r_[F,F2];A=np.r_[A,np.ones((h,W))]
    f[:,c*W:c*W+W]=F;a[:,c*W:c*W+W]=A
Z=sys.argv[1]+'/';F=Image.fromarray(np.clip(f,0,255).astype('u1'));A=np.clip(a*255,0,255).astype('u1')
F.convert('RGB').save(Z+'haar_f.webp',quality=88,method=6)
Image.merge('RGB',(Image.new('L',F.size,128),Image.new('L',F.size,128),Image.fromarray(A))).save(Z+'haar_n.webp',quality=90,method=6)
