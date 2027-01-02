# Geräusche fürs Intro, auf die Filme geschnitten. Alle Aufnahmen stammen aus FSD50K (freesound.org) und sind CC0 (gemeinfrei), siehe quellen.txt.
# Aufruf: geraeusche.py ROHORDNER ZIELORDNER [Name ...]    t_NAME = läuft einmal mit der Szene, b_NAME = Schleife im Hintergrund
import sys,numpy as np,soundfile as sf,glob,pyloudnorm as pl
from scipy import signal as sg
R=44100;ROH=sys.argv[1];ZIEL=sys.argv[2];rg=np.random.default_rng(7);_c={}
def roh(nr):
    if nr not in _c:
        x,r=sf.read(glob.glob(f'{ROH}/*_{nr}.wav')[0],always_2d=True);x=x[:,:1].repeat(2,1) if x.shape[1]==1 else x[:,:2]
        if r!=R:x=sg.resample_poly(x,R,r)
        _c[nr]=x
    return _c[nr]
def filt(x,lo=None,hi=None,o=2):
    if lo:x=sg.sosfilt(sg.butter(o,lo,'hp',fs=R,output='sos'),x,axis=0)
    if hi:x=sg.sosfilt(sg.butter(o,hi,'lp',fs=R,output='sos'),x,axis=0)
    return x
def huelle(x,an=.005,aus=.05):
    n=len(x);e=np.ones(n);a=min(n//2,int(an*R));b=min(n//2,int(aus*R))
    if a:e[:a]=np.linspace(0,1,a)
    if b:e[-b:]*=np.linspace(1,0,b)
    return x*e[:,None]
def s(nr,a=0,d=None,v=1,ton=1,lo=None,hi=None,an=.005,aus=.06):
    """Ausschnitt einer Aufnahme ab Sekunde a, d lang (in der Aufnahme), Spitze auf v, ton = Tonhöhe und Tempo"""
    x=roh(nr);x=x[int(a*R):int((a+d)*R) if d else None]
    if ton!=1:n=int(len(x)/ton);p=np.linspace(0,len(x)-1,n);x=np.stack([np.interp(p,np.arange(len(x)),x[:,c]) for c in(0,1)],1)
    x=huelle(filt(x-x.mean(0),lo,hi),an,aus);return x*v/max(1e-6,np.abs(x).max())
def rausch(d,f0,f1,v,hub=.5):
    """Luftstoß: gefiltertes Rauschen mit weicher Hülle"""
    n=int(d*R);x=filt(rg.normal(size=(n,2)),f0,f1);t=np.linspace(0,1,n);e=np.where(t<hub,np.sin(t/hub*np.pi/2)**2,np.cos((t-hub)/(1-hub)*np.pi/2)**2);x*=e[:,None];return x*v/np.abs(x).max()
def sub(d,f0,f1,v):
    n=int(d*R);f=np.geomspace(f0,f1,n);t=np.linspace(0,1,n);x=np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-4*t)*np.minimum(1,t*n/(.006*R));return np.stack([x,x],1)*v
def rolle(x,p):return x*np.array([min(1,1-p),min(1,1+p)])
_ir={}
def hall(x,menge,sek=1.8,hi=4500):
    k=(sek,hi)
    if k not in _ir:
        n=int(sek*R);i=rg.normal(size=(n,2))*np.exp(-6.5*np.linspace(0,1,n))[:,None];i[:int(.018*R)]*=.1;i=filt(i,120,hi,1);_ir[k]=i/np.sqrt((i**2).sum(0))
    w=sg.fftconvolve(np.pad(x,((0,int(sek*R)),(0,0))),_ir[k],axes=0)[:len(x)+int(sek*R)];return np.pad(x,((0,len(w)-len(x)),(0,0)))+w*menge
class Spur:
    def __init__(s_,d):s_.x=np.zeros((int(d*R),2))
    def __call__(s_,t,x,p=0,v=1):
        x=rolle(x,p)*v;a=int(t*R);
        if a<0:x=x[-a:];a=0
        n=min(len(x),len(s_.x)-a)
        if n>0:s_.x[a:a+n]+=x[:n]
        return s_
# ---- Bausteine ----
def fluegel(v=1,d=.62):return rausch(d,40,420,v,.42)+np.pad(rausch(d*.7,300,1500,v*.18,.5),((0,int(d*R)-int(d*.7*R)),(0,0)))
def bruell(v=1,ton=.62,d=2.2):   # Drache: drei Tierstimmen übereinander, tief gestimmt, dazu Druck von unten
    n=int(d*R);z=Spur(d+.3);z(0,s(320345,2.9,d*ton*1.15,v*.8,ton*1.15,60,5200,.04,.7));z(.03,s(326743,5.9,d*ton,v*.7,ton,50,3800,.03,.6));z(.05,s(185069,11.2,min(2.4,d*ton),v*.45,ton,60,3000,.05,.6))
    w=(np.sin(2*np.pi*np.cumsum(np.geomspace(74,40,n))/R)*(1+.5*np.sin(2*np.pi*23*np.arange(n)/R)))[:,None].repeat(2,1)*np.hanning(n)[:,None]**.6;z(0,w*v*.33);return hall(z.x,.35,2.2,3200)
def knurr(v=1,d=1.6):return hall(s(389615,0,1.0,v,.55,40,2500,.05,.4)[:int(d*R)]+0,.3,1.6,2500)
def feuer(d,v=1):   # Feuerstoß des Drachen
    a=s(33943,3.0,min(7.4,d),v,1,50,7000,.07,.35);k=s(395883,1,min(12,d),v*.35,.8,40,None,.1,.3);z=Spur(d+.1);z(0,a);z(0,k);z(0,s(267887,0,None,v*.6,.7));z(0,sub(.9,70,34,v*.5));return z.x
def schritte(t0,t1,takt,v,nr=401346,hi=5000):
    """einzelne Schritte aus einer Laufaufnahme, in neuem Takt gesetzt"""
    z=Spur(t1-t0+.6);x=roh(nr).mean(1);e=np.convolve(np.abs(x),np.ones(900)/900,'same');pk,_=sg.find_peaks(e,distance=int(.24*R),height=e.max()*.3);t=0;k=0
    while t<t1-t0:
        c=pk[k%len(pk)]/R;z(t+rg.normal(0,.012),s(nr,max(0,c-.05),.24,v*rg.uniform(.75,1),rg.uniform(.9,1.06),60,hi,.01,.1),.12*(-1)**k);t+=takt;k+=1
    return z.x
KL=[326800,326838,326848,326850]
def klinge(v=1,ton=1.0,k=0):   # Stahl auf Stahl
    z=Spur(1.3);z(0,s(KL[k%4],0,.95,v,ton,300,None,.001,.3));z(0,s(386114,0,.7,v*.22,ton*1.25,700,None,.001,.3));z(0,sub(.16,190,80,v*.35));return hall(z.x,.16,1.3)
def menge(d,v,hi=3800):return hall(s(124022,.4,d*.97,v,.97,180,hi,.3,.9),.4,1.8,3000)
def einschlag(v=1):z=Spur(3.2);z(0,sub(1.4,62,24,v*.9));z(0,s(401609,0,1.6,v*.55,.7,None,2500,.002,.5));z(0,s(388329,.12,2.6,v*.6,.8,None,1600,.004,1.2));return z.x
# ---- Szenen: t_ einmalig ----
def t_speicher():
    z=Spur(5.6);z(0,schritte(.15,4.8,.56,.34,401346,2600),.25);z(.2,s(221678,.5,.35,.05,.6,200,2500),.2);z(2.2,s(54545,3.2,1.6,.05,.95,300,2500,.05,.4),-.6);return z.x
def t_voegel():
    z=Spur(6);z(0,s(346692,.45,.7,.42,.8,None,1800));z(0,s(221678,.6,.3,.06,.5,150,2000))
    for i in range(34):   # der Schwarm steigt auf: kurze, dichte Flügelschläge, lauter und wieder leiser
        t=.55+i*.085+rg.uniform(0,.05);z(t,rausch(.11,500,3800,.11*np.exp(-((t-1.7)/1.0)**2)+.012,.35),rg.uniform(-.8,.8))
    z(.9,hall(s(69575,7.4,3.2,.20,1,500,None,.4,1.1),.3),-.2);z(1.3,hall(s(67356,.5,1.0,.16,.95,500),.4),.6)
    for t,v in((3.0,.34),(3.95,.52),(4.9,.6)):z(t,fluegel(v,.8),.3)
    n=int(3.4*R);z(2.3,(.24*np.sin(2*np.pi*40*np.arange(n)/R)*np.hanning(n))[:,None].repeat(2,1));z(3.7,hall(s(320345,3.0,1.4,.13,.55,50,900,.2,.9),1.2,3,1200),.4);return z.x
def t_raid():
    z=Spur(8.6);z(0,einschlag(.55));z(.05,bruell(1.15,.62,1.5),.25)
    for t in(.68,1.58,2.5,3.35,4.62,5.56,6.5):z(t-.12,fluegel(.66),.2 if t<4 else 0)
    z(1.25,feuer(2.75,.40),-.15);z(4.25,feuer(2.9,.46));z(6.2,feuer(1.2,.34));z(3.95,bruell(.75,.72,1.1))
    z(.2,menge(6.6,.34));z(1.5,hall(s(391358,0,1.1,.16,1,300,4000,.03,.3),.6),.6);z(2.7,hall(s(249791,.4,1.3,.20,1,200,3800,.03,.3),.6),-.6);z(4.9,hall(s(395736,.6,1.7,.15,1,300,4200,.04,.4),.6),.5);z(5.6,hall(s(391362,1.4,1.0,.17,.95,200,3600,.03,.3),.5),-.4)
    for a,p in((.3,-.5),(.5,.4),(.7,0)):z(a,schritte(0,6,.31+a*.05,.14),p)
    z(3.2,s(354104,2.1,1.6,.3,.7,None,4000),-.6);z(5.95,rausch(.5,120,1800,.3),-.5);z(6.1,rausch(.45,120,1500,.3),.4);return z.x
def t_reiter():
    z=Spur(8);z(0,bruell(.7,.55,1.3),-.2);z(.33,feuer(1.95,.45),-.45)
    for t in(.45,1.4,2.35,3.2,4.1,5.0):z(t-.1,fluegel(.42 if t<3 else .26,.75),.2)
    z(2.15,knurr(.55,2.4),-.3);z(3.0,einschlag(.42));z(3.2,hall(s(410369,.3,4.6,.2,.7,100,2500,.8,1.5),.6),.1);z(3.3,s(280205,2,2.6,.10,.8,120,3000,.2,.5),.3);z(5.1,knurr(.3,1.8));return z.x
def t_fluss():
    z=Spur(6.5);z(0,s(417752,.12,3.2,.62,.85,None,5000,.002,1.2));z(.02,sub(.7,90,36,.5));z(.25,filt(s(406672,0,3.9,.4,.6,None,700,.2,1.0),None,600));z(.6,hall(menge(4.0,.09,1100),.5),.3);z(2.2,hall(s(426217,1.4,3.6,.07,.8,150,1400,.02,1.4),.9,3,1500),.5);z(1.5,hall(s(320345,3.0,1.5,.10,.5,40,700,.2,.9),1.2,3,900),-.4);return z.x
def t_morgen():
    z=Spur(8.5);z(1.7,hall(s(219051,.02,2.5,.13,.9,150,2200,.004,1.4),1.0,3,2000),-.35);z(4.4,hall(s(219051,2.63,3.4,.12,.9,150,2200,.004,1.8),1.0,3,2000),-.35);z(.3,s(386440,1,2.5,.05,.8),.5);z(3.0,hall(s(389742,1.6,1.3,.07,.9),.5),.5);return z.x
def t_battle():
    z=Spur(13);z(0,einschlag(.3))
    for a,p,k in((0,0,.30),(.08,-.5,.33),(.17,.5,.29)):z(a,schritte(0,1.8,k,.34,401346,3500),p)
    for i in range(16):z(.05+i*.115+rg.uniform(0,.04),s(386173 if i%2 else 390368,rg.uniform(0,.5),.16,.12,rg.uniform(1,1.3),900),rg.uniform(-.6,.6))   # Rüstungen im Lauf
    z(.2,hall(s(316640,1,2.2,.20,.95,150,3500,.2,.6),.4));z(1.45-.1,fluegel(.5),0);z(1.88,bruell(1.0,.6,1.9))
    z(2.42,feuer(.75,.50),-.5);z(3.08,feuer(1.8,.52),.1);z(3.35,s(346694,.4,.9,.5,.8));z(3.45,hall(s(249791,.4,1.2,.30,1,200,4200,.03,.3),.4),.3);z(4.0,hall(s(391362,0,1.0,.24,.95,200,4200,.03,.3),.4),.5);z(4.1,s(346692,.45,.8,.4,.8),.5)
    for k,(t,v,p,h) in enumerate([(5.1,.45,-.3,1.06),(5.3,.7,.3,1),(5.5,.6,-.1,1.12),(5.64,.75,.35,.94),(5.9,.72,-.05,1.05),(6.05,.5,.3,1.18),(6.3,.6,-.2,.98),(6.42,.8,.2,1.08),(6.56,.7,-.25,.92),(6.72,.6,.1,1.14),(6.95,.62,.1,1),(7.1,.75,.15,1.1)]):
        z(t,klinge(v*1.45,h,k),p);z(t-.13,s([395264,395265,59992][k%3],0,None,.20,rg.uniform(.9,1.1)),p)
    z(5.4,hall(s(256603,3.55,.5,.16,1,150,4000),.3),-.4);z(6.1,hall(s(256603,.3,.5,.16,.95,150,4000),.3),.4);z(6.6,hall(s(128227,1.2,.5,.25,1,150,4000),.3),-.5);z(6.55,rausch(.5,60,900,.5),-.3);z(6.66,s(346694,.4,.9,.55,.7),-.3)
    z(5.0,knurr(.35,2));z(7.25,rausch(1.1,250,1800,.22,.7),-.3);z(7.35,hall(s(169628,.2,.85,.20,.95,150,4200,.06,.3),.4),-.3);z(8.15,s(395264,0,None,.5,.7),0)
    z(8.34,klinge(1.5,.82,0));z(8.35,s(386113,0,None,.35,1.0,300));z(8.34,einschlag(.5));z(8.45,bruell(1.05,.66,1.6))
    z(8.98,fluegel(.95,.8));z(9.1,rausch(1.0,80,2500,.45,.25));z(9.2,hall(s(128227,4.1,.5,.2,1,150,4000),.4),-.5);z(9.66,s(346692,.45,.8,.55,.75),-.5);z(9.74,s(346694,.4,.9,.5,.8),.5);z(9.68,s(386213,0,None,.25,.9),-.4);z(9.62,fluegel(.6))
    z(9.95,feuer(1.9,.6));z(10.2,schritte(0,.9,.27,.35,401346,3500),.3);z(10.5,einschlag(.7));z(10.55,hall(s(391362,1.4,1.1,.26,.95,200,4200,.03,.3),.5),.2);return z.x
def t_rofnacht():
    z=Spur(7);z(.2,schritte(0,2.6,.62,.16,422739,3000),0);z(3.0,hall(s(54545,3.4,1.8,.06,.95,300,2500,.05,.4),.8),.6);z(4.2,hall(s(398430,1.2,2.4,.03,.9,200,1500,.5,.9),1),-.6);return z.x
def t_rofwald():
    z=Spur(7.5);z(.2,rausch(3.4,180,2600,.34,.45),-.3);z(.6,rausch(3.2,500,5000,.12,.5),.4);z(3.0,hall(s(390368,0,1.7,.16,.9,800,7000),.5),.7);z(4.2,s(354099,.5,.7,.26,1,200),.6);z(4.9,hall(s(386173,0,None,.14,.8,700),.5),.6);z(5.0,schritte(0,1.8,.5,.10,422739,2500),.6);return z.x
def t_rofwall():
    z=Spur(8)
    for a,p in((0,-.5),(.11,.4),(.2,0),(.33,.6)):z(a,schritte(0,5.6,.52,.24,319225,3000),p)
    for i in range(9):z(.3+i*.62+rg.uniform(0,.15),hall(s([390368,386213,386173][i%3],0,.8,.22,rg.uniform(.75,.95),500),.3),rg.uniform(-.6,.6))
    for t,p in((1.8,-.5),(3.4,.5)):z(t,rausch(.7,300,3000,.26,.5),p)
    z(4.4,hall(s(256603,7.0,.5,.08,.8,150,2500),.5),.4);return z.x
def t_rofstadt():
    z=Spur(8.5);z(.1,hall(s(169628,.1,1.5,.5,1,150,5000,.04,.4),.7));z(.3,schritte(0,2.6,.31,.35),0);z(1.5,hall(s(54545,3.1,5,.14,1,300,4000,.05,.5),.5),.6);z(1.9,hall(s(316640,2,3.4,.17,.97,200,2800,.5,1),.6),-.3);z(2.6,hall(s(386213,0,None,.3,.9),.4),-.5);z(3.0,hall(s(405029,2,3.0,.10,1.1,300,4000,.02,.8),.5),.5)
    z(5.0,rausch(.22,300,2200,.3,.8));x=z.x;k=int(5.2*R);x[k:]=filt(x[k:],None,420)*.5;z(5.2,s(346692,.45,.8,.85,.7));z(5.2,sub(.8,95,30,.8));z(5.55,s(187136,.35,.6,.5,.8));return z.x
def t_rofmorgen():
    z=Spur(4);z(.8,s(422739,.1,.8,.06,.9,200,3000),.4);z(2.2,hall(s(389742,1.6,1.3,.06,.9),.5),-.5);return z.x
def t_ravencity():
    z=Spur(8);z(.3,schritte(0,4.5,.6,.14,401346,2200));z(.9,hall(s(67356,.5,1.0,.15,.95,500),.6),-.6);z(3.5,hall(s(219051,.02,2.5,.15,.62,90,1600,.004,1.4),1.0,3,1400),.3);z(2.2,s(95264,1.5,1.6,.10,.8,100,2500,.1,.4),.6);return z.x
def t_gallows():   # dazwischengehen
    z=Spur(8);z(0,hall(s(316640,3,5.6,.22,.95,150,2600,.5,1.6),.5),.1);z(.7,schritte(0,1.4,.3,.34));z(1.2,hall(s(69575,7,3,.10,1,500),.4),-.5);z(2.1,s(346694,.4,.9,.55,.85),-.2);z(2.1,hall(s(256603,.3,.5,.3,1,150,4000),.3),-.2);z(2.5,schritte(0,2.6,.27,.20,401346,4000),.7);z(2.9,hall(s(386213,0,None,.35,.9),.4),.2);z(3.4,klinge(.35,1.1,1),.2);z(4.6,s(349847,2,1.4,.12,.6,100,2000),0);return z.x
def t_gallows2():  # losgeschnitten
    z=Spur(8);z(.2,hall(s(67356,.5,1.0,.14,.95,500),.6),-.6);z(.3,s(95264,7.5,1.3,.10,.75,100,2200,.1,.3));z(1.6,s(349847,8.2,4.7,.34,1.3,150,6000,.05,.05));z(5.25,s(354099,.72,.3,.25,1.2,200));z(5.45,s(346694,.4,.9,.75,.8));z(5.5,s(187136,.35,.6,.4,.8));z(5.9,hall(s(328846,.1,1.6,.12,1,500),.6),.6);return z.x
# ---- Hintergrund: Schleifen ----
def schleife(x,f=.6):   # Ende in den Anfang blenden, danach läuft sie nahtlos
    k=int(f*R);w=np.linspace(0,1,k)[:,None];y=x[k:].copy();y[-k:]=y[-k:]*np.sqrt(1-w)+x[:k]*np.sqrt(w);return y
def teppich(L,d):   # mehrere Aufnahmen auf gleiche Länge
    z=Spur(d)
    for nr,a,v,hi,lo in L:
        x=filt(roh(nr)[int(a*R):],lo,hi);x=x[:int((d)*R)]
        if len(x)<d*R:x=np.concatenate([x[:-int(.5*R)]]*9)[:int(d*R)]
        x=x*v/np.sqrt((x**2).mean());z(0,x)
    return schleife(z.x)
B=dict(nacht=([(146033,1,.018,None,1500),(222640,1,.007,None,2000),(402801,1,.006,700,80)],11),
 feuer=([(234548,1.5,.05,6000,40),(395883,1,.022,3000,60),(400409,.5,.02,None,600)],11),
 fluss=([(433602,.1,.03,5000,150),(395883,1,.012,900,60)],10),
 morgen=([(427085,1,.018,None,1500),(405138,1,.012,2500,200),(395417,1,.006,6000,500)],14),
 wind=([(256862,4,.035,1800,80),(361414,1,.012,900,80)],14),
 wald=([(402801,1,.012,1500,80),(222640,1,.005,None,2000),(388733,1,.008,5000,500)],12),
 raben=([(256862,8,.03,1500,80),(69575,0,.010,None,600)],11))
LAUT=dict(speicher=-25,voegel=-19,raid=-13,reiter=-14.5,fluss=-18,morgen=-24,battle=-12.5,rofnacht=-26,rofwald=-21,rofwall=-20,rofstadt=-15,rofmorgen=-29,ravencity=-22,gallows=-18,gallows2=-20)   # Ziel in LUFS, damit laute Szenen laut bleiben und leise leise
def pegel(x,ziel,decke=.89):   # auf Ziel bringen, Spitzen weich abfangen
    for _ in range(3):
        x=x*10**((ziel-pl.Meter(R).integrated_loudness(x))/20);h=np.abs(x).max(1);g=np.minimum(1,decke/np.maximum(1e-6,h));g=-sg.fftconvolve(np.pad(-np.minimum.reduce([np.roll(g,k) for k in range(-220,221,20)]),(200,200),'edge'),np.hanning(401)/np.hanning(401).sum(),'valid');x=x*np.minimum(g,1)[:,None]
    return np.clip(x,-.97,.97)
if __name__=='__main__':
    T={k:v for k,v in globals().items() if k.startswith('t_')};nur=sys.argv[3:]
    for k,f in T.items():
        if nur and k not in nur:continue
        x=pegel(huelle(f(),.002,.6),LAUT[k[2:]]);sf.write(f'{ZIEL}/{k}.wav',x,R);print(k,round(len(x)/R,1),'s Spitze',round(np.abs(x).max(),2),'LUFS',round(pl.Meter(R).integrated_loudness(x),1))
    for k,(L,d) in B.items():
        if nur and 'b_'+k not in nur:continue
        x=teppich(L,d);x=.3*np.tanh(x/.3);x=np.concatenate([x[-int(.3*R):],x,x[:int(.3*R)]]);sf.write(f'{ZIEL}/b_{k}.wav',x,R);print('b_'+k,round(len(x)/R,1),'s Spitze',round(np.abs(x).max(),2),'LUFS',round(pl.Meter(R).integrated_loudness(x),1))
