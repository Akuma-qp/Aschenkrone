"""Bewegungen fürs Spiel: Gang- und Laufschleifen, Stehen, Reden. Schreibt bewegung.js (Quaternionen als Int8, base64)"""
from backen import *;import base64,sys
F=60
def finde(g,Lr,vm,vx,ptp=.35,idle=False):
    P=roh(g,F,dreh='brust' if idle else 'start');r=P['root'];n=len(r);v=np.zeros((n,3));v[3:-3]=(r[6:]-r[:-6])*F/6;v=glatt(v,2);X=np.stack([P[k] for k in sorted(P) if k!='root'],1)-r[:,None]*[1,0,1]
    s=np.hypot(v[:,0],v[:,2]);a=np.unwrap(np.arctan2(v[:,0],v[:,2]));best=None;V=np.zeros_like(X);V[2:-2]=X[4:]-X[:-4]
    for i in range(8,n-Lr[0]-4,1 if not idle else 6):
        for j in range(i+Lr[0],min(n-4,i+Lr[1]),1 if not idle else 6):
            m=s[i:j].mean()
            if not idle and (s[i:j].min()<vm*.6 or m<vm or m>vx or np.ptp(a[i:j])>ptp): continue
            e=np.abs(X[i]-X[j]).mean()+1.5*np.abs(V[i]-V[j]).mean()
            if best is None or e<best[0]: best=(e,i,j,m)
    return P,best
def schleife(P,i,j,N,idle=False,B=8):
    r=P['root'];d=r[j]-r[i]
    if idle: w=0.
    else: w=-np.arctan2(d[0],d[2])
    c,s=np.cos(w),np.sin(w);R=np.array([[c,0,s],[0,1,0],[-s,0,c]]);P={k:(v-r[i]*[1,0,1])@R.T for k,v in P.items()};L=dreh(P);boden=np.percentile(np.minimum(P['lfoot'],P['rfoot'])[:,1],8)-.09
    leg=np.median(np.linalg.norm(P['lfemur']-P['ltibia'],axis=1)+np.linalg.norm(P['ltibia']-P['lfoot'],axis=1))+.17
    Q=np.stack([quat(m@R0[k].T if k<5 or k>=13 else m) for k,m in enumerate(L)],1);W=(P['root']-[0,boden,0])/leg;n=j-i;lin=(W[j]-W[i])*[1,0,1]/n;Y=W-np.arange(len(W))[:,None]*lin+i*lin
    q=Q[i:j].copy();y=Y[i:j].copy();b=min(B,i)
    for k in range(b):
        u=(k+1)/(b+1);u=u*u*(3-2*u);m=n-b+k;p=Q[i-b+k];p=p*np.sign((p*q[m]).sum(-1,keepdims=True));q[m]=nz(q[m]*(1-u)+p*u);y[m]=y[m]*(1-u)+Y[i-b+k]*u
    ph=np.arange(N)*n/N;lo=ph.astype(int);u=(ph-lo)[:,None];hi=(lo+1)%n;qa,qb=q[lo],q[hi];qb=qb*np.sign((qa*qb).sum(-1,keepdims=True));q=nz(qa*(1-u[...,None])+qb*u[...,None]);y=y[lo]*(1-u)+y[hi]*u;y[:,2]-=y[:,2].mean();y[:,0]-=y[:,0].mean()
    q[1:]*=1
    for k in range(1,N): q[k]*=np.sign((q[k]*q[k-1]).sum(-1,keepdims=True))
    # Phase so drehen, dass das linke Bein bei 0 am weitesten vorn ist: dann lassen sich Schleifen mischen
    if not idle:
        fz=lambda a:-(2*(a[:,1]*a[:,2]+a[:,0]*a[:,3]));k=int(np.argmax(fz(q[:,9])-fz(q[:,10])));q=np.roll(q,-k,0);y=np.roll(y,-k,0)
    return q,y,n/F,float(lin[2]*F)
if __name__=='__main__':
    out={}
    G=dict(geh1=('69_01-walk-forward',.8),geh2=('07_12-brisk-walk',1.1),geh3=('91_33-machowalk',.7),geh4=('137_24-graceful-lady-walk',.7),geh5=('08_05-walk-stride',1.),geh6=('82_12-happy-or-fast-walk-forward',1.),geh7=('132_17-walk-fast',1.2),alt=('137_33-old-man-walk',.2))
    for k,(g,vm) in G.items():
        P,b=finde(g,(44,120) if k=='alt' else (44,84),vm,3)
        if not b: print(k,'nichts');continue
        q,y,T,v=schleife(P,b[1],b[2],24);out[k]=(q,y,T,v);print(k,g,'fehler',round(b[0],3),'T',round(T,2),'v',round(v,2),'hoehe',y[:,1].mean().round(2))
    for k,g,L in (('steh1','111_28-standing-still',(300,540)),('steh2','137_28-normal-wait',(360,660)),('steh3','137_23-graceful-lady-wait',(360,660)),('steh4','140_06-idle',(300,540)),('stehalt','137_32-old-man-wait',(360,660)),('red','18_08-conversation-explain-with-hand-gestures-2-subjec',(420,900))):
        P,b=finde(g,L,0,9,idle=True);q,y,T,v=schleife(P,b[1],b[2],max(8,int((b[2]-b[1])/60*8)),True,40);out[k]=(q,y,T,0);print(k,'fehler',round(b[0],3),'T',round(T,1),'hoehe',y[:,1].mean().round(2),'N',len(q))
    import pickle;pickle.dump(out,open('spiel.pkl','wb'))
