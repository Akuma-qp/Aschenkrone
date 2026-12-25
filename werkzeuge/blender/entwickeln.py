"""Aus den gerechneten .npz (film.py) fertige Bilder machen: Himmel dahinter, Leuchten, Farbstimmung,
dazu die Tiefenkarte für die Kamerafahrt im Spiel. Aufruf: entwickeln.py szene [szene ...]"""
import numpy as np,sys,os
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rauschen import fbm,rausch2
AUS=os.environ.get('AUS','/tmp/w/film')
def weich(a,r):
    """breiter Weichzeichner, bei großem Radius auf kleinem Bild"""
    k=max(1,int(r//4));H,W=a.shape[:2];ch=[a[...,i] for i in range(a.shape[2])] if a.ndim==3 else [a];out=[]
    from PIL import ImageFilter
    for c in ch:
        i=Image.fromarray(c.astype(np.float32),'F')
        if k>1: i=i.resize((max(1,W//k),max(1,H//k)),Image.BOX)
        q=np.asarray(i);rr=max(1,int(round(r/k)))
        for _ in range(3):
            for ax in (0,1):
                p=np.pad(q,[(rr+1,rr) if x==ax else (0,0) for x in (0,1)],'edge');cs=np.cumsum(p,ax,dtype=np.float64);n=q.shape[ax];q=((np.take(cs,range(2*rr+1,2*rr+1+n),ax)-np.take(cs,range(0,n),ax))/(2*rr+1)).astype(np.float32)
        out.append(np.asarray(Image.fromarray(q.astype(np.float32),'F').resize((W,H),Image.BICUBIC)))
    return np.stack(out,2) if a.ndim==3 else out[0]
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def himmel(H,W,v,horiz=.55,wolk=None,sterne=0,mond=None,sonne=None,seed=1):
    """v = [(Höhe 0 oben bis 1 Horizont, Farbe linear)], wolk=(Menge, hell, dunkel, Streckung, Größe), mond/sonne=(x,y,Radius,Farbe,Hof)"""
    y,x=np.mgrid[0:H,0:W].astype(np.float32);u=x/W;w=y/H;h=np.clip(w/horiz,0,1.3);s=np.zeros((H,W,3),np.float32)
    P=[p for p,_ in v];F=np.array([c for _,c in v]);s=np.stack([np.interp(h,P,F[:,i]) for i in range(3)],2).astype(np.float32);asp=W/H
    if sterne:
        r=np.random.default_rng(seed);n=int(sterne*W*H/1440000);L=np.zeros((H,W),np.float32);yy=(r.random(n)*H*horiz).astype(int);xx=r.integers(0,W,n);m=r.random(n)**9*1.5+.07;np.add.at(L,(yy,xx),m);L=L*.8+weich(L,1.)*2.2;s+=L[...,None]*np.array([.85,.92,1.])*np.clip(1-h,0,1)[...,None]**.5
    for q in (mond,sonne):
        if q: 
            d=np.hypot((u-q[0])*asp,w-q[1]);s+=(np.exp(-d/q[4][0])*q[4][1])[...,None]*np.array(q[3])
    if mond:
        d=np.hypot((u-mond[0])*asp,w-mond[1]);sch=ss(mond[2]*1.02,mond[2]*.98,d);t=fbm((u-mond[0])*asp/mond[2]*1.6+9,(w-mond[1])/mond[2]*1.6+4,5,31);s=s*(1-sch[...,None])+sch[...,None]*np.array(mond[3])*(1.1*(.55+.6*ss(.38,.6,t)))[...,None]*mond[5]
    if sonne and sonne[2]>0:
        d=np.hypot((u-sonne[0])*asp,w-sonne[1]);s+=ss(sonne[2]*1.1,sonne[2]*.9,d)[...,None]*np.array(sonne[3])*sonne[5]
    if wolk:
        mg,he,du,st,gr=wolk;z=.10+np.clip(horiz-w,0,1)*1.1;px=(u-.5)*asp/z*gr*.35+7;py=1/z*gr*.35*st;q=fbm(px+.7*fbm(px*1.3,py*1.3,3,seed+5),py,7,seed,.55);k=ss(.62-mg*.25,.80-mg*.18,q)*ss(0,.10,horiz-w+.05)
        li=mond or sonne;lx,ly=(li[0],li[1]) if li else (.5,0);dx,dy=(lx-u)*.35,.10;q2=fbm(px+dx+.7*fbm(px*1.3,py*1.3,3,seed+5),py+dy,6,seed,.55);hl=np.clip(.45+(q-q2)*4.,0,1)
        if li: hl=np.clip(hl*(.55+.9*np.exp(-np.hypot((u-lx)*asp,w-ly)*2.2)),0,1.5)
        c=np.array(du)*(1-hl[...,None])+np.array(he)*hl[...,None];s=s*(1-k[...,None]*.94)+c*k[...,None]*.94
    return np.clip(s,0,None).astype(np.float32)
def film(x,beli=1.,kontrast=1.):
    """Filmkurve (ACES-Näherung)"""
    x=np.clip(x*beli,0,None);y=x*(2.51*x+.03)/(x*(2.43*x+.59)+.14);y=np.clip(y,0,1)**(1/2.2);return np.clip((y-.42)*kontrast+.42,0,1)
def fertig(name,sky,beli=1.,bluete=.10,schwelle=1.,dunst=None,ton=((1,1,1),(1,1,1)),satt=1.,kontrast=1.08,strahl=None,vign=.35,unten=.35,nah=None,zusatz=None,q=80):
    """dunst=(Farbe,Anfang,Länge,Stärke), ton=(Schatten,Lichter), strahl=(x,y,Stärke,Farbe), unten = Abdunkeln für den Text"""
    d=np.load(f'{AUS}/{name}.npz');c=d['c'].astype(np.float32);a=d['a'].astype(np.float32)[...,None];z=d['z'];H,W=z.shape;zr=np.pad(z,2,'edge');zr=np.stack([zr[i:i+H,j:j+W] for i in range(5) for j in range(5)]);zd=np.where(zr>1e8,0,zr).max(0);z=np.sort(zr,0)[19];zd=np.where((z>1e8)&(zd>0),zd,z);a=np.maximum(a,(z<1e8)[...,None]);s=sky(H,W) if callable(sky) else sky
    if dunst:
        f,an,la,st=dunst;k=(1-np.exp(-np.clip(zd-an,0,None)/la))*st;k=np.where(zd>1e8,0,k)[...,None];f=np.asarray(f,np.float32);c=c*(1-k)+f*k*a
    b=c+s*np.clip(1-a,0,1)
    if zusatz: b=zusatz(b,z,a[...,0])
    if strahl:
        lx,ly,st,fc=strahl;h=np.clip(b*(1-a)-.0,0,3).mean(2);k=4;Q=np.asarray(Image.fromarray(h,'F').resize((W//k,H//k),Image.BOX));yy,xx=np.mgrid[0:H//k,0:W//k].astype(np.float32);ak=np.zeros_like(Q);n=48
        for i in range(n):
            t=i/n*.8;sx=np.clip(xx+(lx*W/k-xx)*t,0,W//k-1).astype(int);sy=np.clip(yy+(ly*H/k-yy)*t,0,H//k-1).astype(int);ak+=Q[sy,sx]*(.965**i)
        b=b+np.asarray(Image.fromarray(weich(ak/n,3),'F').resize((W,H),Image.BICUBIC))[...,None]*st*np.asarray(fc,np.float32)
    g=np.clip(b-schwelle,0,8);e=W/1600;b=b+bluete*(weich(g,6*e)*1.2+weich(g,24*e)*1.+weich(g,90*e)*.9)
    l=b.mean(2,keepdims=True);b=np.clip(l+(b-l)*satt,0,None);v=film(b,beli,kontrast);h=v.mean(2,keepdims=True);v=v*(np.asarray(ton[0])*(1-h)+np.asarray(ton[1])*h)
    yy,xx=np.mgrid[0:H,0:W];r=np.hypot((xx/W-.5)*1.25,yy/H-.48);v=v*(1-vign*ss(.35,.85,r))[...,None]*(1-unten*ss(.72,1.,yy/H))[...,None]
    v=np.clip(v+np.random.default_rng(1).normal(0,.006,(H,W,1)),0,1);Image.fromarray((v*255+.5).astype(np.uint8)).save(f'{AUS}/intro_{name}.webp',quality=q,method=6)
    # Tiefe: hell = nah. Vordergrund etwas ausgedehnt, damit Kanten sauber mitwandern
    n=nah or np.percentile(z,3);t=np.clip(n/np.maximum(z,1e-3),0,1)**.75;t[z>1e8]=0
    from PIL import ImageFilter
    i=Image.fromarray((t*255).astype(np.uint8)).resize((400,225),Image.BOX).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(5));i.save(f'{AUS}/intro_{name}_t.webp',quality=70,method=6)
    print(name,[os.path.getsize(f'{AUS}/intro_{name}{e}.webp')//1024 for e in ('','_t')],'KB')
