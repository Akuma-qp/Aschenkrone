# Naturklänge fürs Spiel: n_NAME = Schleife je Landschaft, e_NAME = einzelner Laut, der ab und zu erklingt.
# Aufnahmen aus FSD50K (freesound.org), nur CC0, Liste in klang/quellen-spiel.txt. Aufruf: naturklang.py ROHORDNER ZIELORDNER
import sys,os,subprocess as S,numpy as np,soundfile as sf
from scipy import signal as sg
R=32000;ROH,ZIEL=sys.argv[1:3];rg=np.random.default_rng(4)
def roh(nr):
    x,r=sf.read(f'{ROH}/{nr}.wav',always_2d=True);x=x[:,:1].repeat(2,1) if x.shape[1]==1 else x[:,:2];return sg.resample_poly(x,R,r) if r!=R else x
def filt(x,lo,hi):
    if lo:x=sg.sosfilt(sg.butter(2,lo,'hp',fs=R,output='sos'),x,axis=0)
    if hi:x=sg.sosfilt(sg.butter(2,hi,'lp',fs=R,output='sos'),x,axis=0)
    return x
def kreis(x,n,k):   # auf Länge n bringen, jede Naht überblendet, am Ende nahtlos zurück in den Anfang
    w=np.sin(np.linspace(0,np.pi/2,k))[:,None]
    while len(x)<n+k:
        y=x[:];a=np.zeros((len(x)+len(y)-k,2));a[:len(x)]+=np.concatenate([x[:-k],x[-k:]*w[::-1]]);a[len(x)-k:]+=np.concatenate([y[:k]*w,y[k:]]);x=a
    x=x[:n+k].copy();x[:k]=x[:k]*w+x[n:]*w[::-1];return x[:n]
# (Aufnahme, ab, bis, Lautstärke, Hochpass, Tiefpass)
# Keine Vögel in den Schleifen (die rufen einzeln, siehe EV in musik.js). Nicht 402801 nehmen: darin läuft jemand
B=dict(wiese=[(361414,1,18,.014,110,1800),(407013,.5,12.4,.005,150,2500)],
 forst=[(405137,1,27,.005,200,4000),(361414,1,18,.014,110,2200),(407013,.5,12.4,.006,150,3000)],
 sumpf=[(348266,.3,13.5,.016,250,5000),(405137,1,27,.010,150,3000),(414659,.5,18.5,.0025,1500,6000)],
 schnee=[(407013,.5,12.4,.026,120,5000),(256862,3,23,.014,100,2500),(400992,.4,9,.012,100,None)],
 wueste=[(361414,1,18,.026,110,2500),(256862,3,23,.010,200,1800),(145360,1,6.2,.0025,2500,9000)],
 hoehle=[(419741,.5,25.5,.014,200,5000),(256862,3,23,.012,50,260),(422863,.6,7,.005,200,2000)],
 meer=[(392647,.5,27,.022,120,6000),(372020,1,27,.012,120,4000)],
 stadt=[(260123,1,21,.010,180,1500),(361414,1,18,.010,110,1500)],
 asche=[(243780,.5,24,.030,35,260),(395883,1,12.5,.011,80,2500),(361414,1,18,.012,110,1500)])
# Ersatz für zwei Schleifen aus dem Intro, gleiche Länge wie vorher
BI=dict(b_nacht=([(146033,1,9,.014,None,7000),(222640,1,13.5,.006,2000,None),(361414,1,18,.008,110,900)],11),b_wald=([(361414,1,18,.014,110,1500),(222640,1,13.5,.005,2000,None),(405137,1,27,.006,300,4000)],12))
E=dict(vogel2=(392635,13.9,18.2,.35),vogel3=(427085,8,11.5,.3),eule=(72718,.5,4.2,.5),kauz=(164651,0,1.4,.45),wolf=(398430,.9,8,.5),rabe=(67356,.3,2.4,.5),hahn=(233160,.2,2.2,.4),schaf=(362283,8.6,13,.35),moewe=(331685,4,9.5,.4),tropfen=(422872,.5,1.5,.5),tropfen2=(422872,2.2,3.6,.5),vogel=(414710,.5,4,.35))
def hall(x,menge,sek):
    n=int(sek*R);i=filt(rg.normal(size=(n,2))*np.exp(-6.5*np.linspace(0,1,n))[:,None],200,3800);i/=np.sqrt((i**2).sum(0));x=np.pad(x,((0,n),(0,0)));return x+sg.fftconvolve(x,i,axes=0)[:len(x)]*menge
def aus(name,x,br):
    w=f'{ZIEL}/{name}.wav';sf.write(w,x,R);S.run(['ffmpeg','-v','error','-y','-i',w,'-c:a','libmp3lame','-b:a',br,w[:-3]+'mp3'],check=True);os.remove(w);print(name,round(len(x)/R,1),'s',round(20*np.log10(x.std()),1),'dB, Spitze',round(np.abs(x).max(),2),os.path.getsize(w[:-3]+'mp3'))
os.makedirs(ZIEL,exist_ok=True)
for k,L,s in [('n_'+k,L,22) for k,L in B.items()]+[(k,L,d-.6) for k,(L,d) in BI.items()]:
    n=int(s*R);z=np.zeros((n,2))
    for j,(nr,a,b,v,lo,hi) in enumerate(L):
        x=filt(roh(nr),lo,hi)[int(a*R):int(b*R)];h=np.sqrt(sg.fftconvolve((x**2).mean(1),np.hanning(R)/np.hanning(R).sum(),'same').clip(1e-12))
        g=np.minimum(1,1.6*np.median(h)/h);x=x*g[:,None];x=kreis(x,n,int(1.2*R));z+=np.roll(x,j*int(5.3*R),0)*v/x.std()   # laute Stellen zähmen
    z=.25*np.tanh(z/.25);p=int(.3*R);aus(k,np.concatenate([z[-p:],z,z[:p]]),'64k')   # Schleife .3 bis 22.3
for k,(nr,a,b,v) in E.items():
    x=filt(roh(nr)[int(a*R):int(b*R)],150,9000);f=int(.04*R);w=np.linspace(0,1,f)[:,None];x[:f]*=w;f*=5;x[-f:]*=np.linspace(1,0,f)[:,None];x=hall(x/np.abs(x).max(),.5 if 'tropf' in k else .35,2.6 if 'tropf' in k else 1.6);aus('e_'+k,x*v/np.abs(x).max(),'56k')
