"""Rennschleifen für den Film: nur wirklich schnelle Aufnahmen, lange Schritte. Ergänzt alle.json um r1..r4"""
from spiel import *
import json
def mul(a,b):
    x,y,z,w=np.moveaxis(a,-1,0);e,f,g,h=np.moveaxis(b,-1,0);return np.stack([w*e+x*h+y*g-z*f,w*f-x*g+y*h+z*e,w*g+x*f-y*e+z*h,w*h-x*e-y*f-z*g],-1)
def vor(q):   # Winkel nach vorn: Richtung des Knochens (-y)
    x,y,z,w=q.T;return np.arctan2(-2*(y*z+x*w),1-2*(x*x+z*z))
def rx(q,a): return mul(np.stack([-np.sin(a/2)*1,a*0,a*0,np.cos(a/2)],-1),q)
def weit(q,k=.30,knie=.38,arm=.35):
    """größere Schritte bei gleichem Takt: Oberschenkel weiter vor und zurück, Ferse im Schwung höher, Arme kräftiger"""
    q=q.copy();zy=lambda a,s=1.5:np.real(np.fft.ifft(np.fft.fft(a)*np.exp(-(np.fft.fftfreq(len(a))*len(a)/(4/s*1.5))**2)))
    for i in (0,1):
        th=np.unwrap(vor(q[:,9+i]));d=k*(th-th.mean());g=zy(np.gradient(np.concatenate([th[-3:],th,th[:3]]))[3:-3]);sw=zy(np.clip(g/g.max()*1.6,0,1));b=knie*sw
        q[:,9+i]=rx(q[:,9+i],d);q[:,11+i]=rx(q[:,11+i],d-b);q[:,13+i]=rx(q[:,13+i],(d-b)*sw)
        a=np.unwrap(vor(q[:,5+i]));e=arm*(a-a.mean());q[:,5+i]=rx(q[:,5+i],e);q[:,7+i]=rx(q[:,7+i],e)
    return q
A=json.load(open('alle_alt.json'))
for k,g,i,j in (('r1','143_42-run',174,217),('r2','143_03-start-to-run',82,115),('r3','139_10-run',298,329),('r4','143_02-run-to-stop',9,39)):
    q,y,T,v=schleife(roh(g,60),i,j,48);q=nz(weit(q));A[k]=dict(n=48,w=np.round(y,4).tolist(),q=np.round(q,4).tolist(),T=round(T,3),v=round(v,3));sp=np.abs(np.diff(np.concatenate([q,q[:1]]),axis=0)).sum((1,2));print(k,T,v,'Sprung max/mittel',(sp.max()/sp.mean()).round(2),'hub',np.ptp(y[:,1]).round(3),'hoehe',y[:,1].mean().round(2))
json.dump(A,open('alle.json','w'),separators=(',',':'))
