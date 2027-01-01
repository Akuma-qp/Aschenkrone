"""Bewegungsaufnahmen (CMU) auf die 19 Knochen des Spielmenschen umrechnen. Ausgabe moc.json: je Clip n, w (Wurzel x,y,z), r (15 Drehungen als Quaternionen)
Reihenfolge: Becken, Bauch, Brust, Hals, Kopf, Oberarm l r, Unterarm l r, Oberschenkel l r, Wade l r, Fuß l r. Gespiegelt, weil die Figuren die Waffe an der Seite l tragen."""
import numpy as np,json,sys
from lies import lies
nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def basis(y,x):   # Achse y fest, x dazu rechtwinklig
    y=nz(y);x=nz(x-(x*y).sum(-1,keepdims=True)*y);return np.stack([x,y,np.cross(x,y)],-1)
def quat(R):
    w=np.sqrt(np.maximum(0,1+R[:,0,0]+R[:,1,1]+R[:,2,2]))/2;x=np.sqrt(np.maximum(0,1+R[:,0,0]-R[:,1,1]-R[:,2,2]))/2;y=np.sqrt(np.maximum(0,1-R[:,0,0]+R[:,1,1]-R[:,2,2]))/2;z=np.sqrt(np.maximum(0,1-R[:,0,0]-R[:,1,1]+R[:,2,2]))/2
    x=np.copysign(x,R[:,2,1]-R[:,1,2]);y=np.copysign(y,R[:,0,2]-R[:,2,0]);z=np.copysign(z,R[:,1,0]-R[:,0,1]);q=np.stack([x,y,z,w],1)
    for k in range(1,len(q)):
        if (q[k]*q[k-1]).sum()<0: q[k]*=-1
    return nz(q)
def glatt(a,s=1.0):
    k=np.exp(-.5*(np.arange(-3,4)/s)**2);k/=k.sum();p=np.pad(a,[(3,3)]+[(0,0)]*(a.ndim-1),'edge');return sum(k[i]*p[i:i+len(a)] for i in range(7))
def roh(name,fps,a=0,e=None,dreh='start',spiegel=True):
    P,t=lies(f'g/{name}.glb',fps);s=slice(int(a*fps),None if e is None else int(e*fps));P={k:v[s].copy() for k,v in P.items()};o=P['root'][0].copy()
    lat=P['lfemur']-P['rfemur'];
    if dreh=='weg': d=P['root'][-1]-P['root'][0];g=np.arctan2(d[0],d[2])
    elif dreh=='brust': l=(nz(lat)+nz(P['lhumerus']-P['rhumerus'])).mean(0);g=np.arctan2(-l[2],l[0])
    else: l=lat[:max(3,fps//6)].mean(0);g=np.arctan2(-l[2],l[0])
    c,q=np.cos(-g),np.sin(-g);R=np.array([[c,0,q],[0,1,0],[-q,0,c]])
    for k in P: P[k]=(P[k]-o*[1,0,1])@R.T
    if spiegel:
        for k in P: P[k][:,0]*=-1
        P={('r'+k[1:] if k[0]=='l' and 'r'+k[1:] in P else 'l'+k[1:] if k[0]=='r' and k!='root' and 'l'+k[1:] in P else k):v for k,v in P.items()}
    return P
def dreh(P):
    X=lambda a,b:P[a]-P[b];hx=X('lfemur','rfemur');sx=X('lhumerus','rhumerus');L=[basis(X('upperback','root'),hx),basis(X('thorax','lowerback'),nz(hx)+nz(sx)),basis(X('lowerneck','upperback'),sx),basis(X('head','lowerneck'),sx),basis(X('head_end','upperneck'),sx)]
    G=lambda o,m,u,vz,rf:(lambda c:basis_h(P[o],P[m],P[u],vz,rf))(0)
    def basis_h(o,m,u,vz,rf):
        a=nz(m-o);b=nz(u-m);h=np.cross(a,b)*vz+.22*nz(rf);return basis(-a,h),basis(-b,h)
    B={}
    for s in 'lr':
        B['ua'+s],B['la'+s]=basis_h(P[s+'humerus'],P[s+'radius'],P[s+'hand'],-1,sx);B['th'+s],B['ca'+s]=basis_h(P[s+'femur'],P[s+'tibia'],P[s+'foot'],1,hx)
        f=nz(P[s+'toes_end']-P[s+'foot']);B['fu'+s]=basis(np.cross(f,B['ca'+s][...,0]),B['ca'+s][...,0])
    return L+[B[k+s] for k in('ua','la','th','ca','fu') for s in 'lr']
S=roh('90_18-rugpullfall',24,0,.4);R0=[m.mean(0) for m in dreh(S)];
for i in range(len(R0)): u,_,v=np.linalg.svd(R0[i]);R0[i]=u@v
def clip(name,**k):
    P=roh(name,24,**k);L=dreh(P);out=[]
    leg=np.median(np.linalg.norm(P['lfemur']-P['ltibia'],axis=1)+np.linalg.norm(P['ltibia']-P['lfoot'],axis=1))+.13+.04
    for i,m in enumerate(L):
        if i<5 or i>=13: m=m@R0[i].T
        out.append(quat(m))
    q=nz(glatt(np.stack(out,1).reshape(len(L[0]),-1),.7).reshape(len(L[0]),15,4));w=glatt(P['root'],.7);w=w.copy();w=w/leg
    if name[:5] in('90_18','90_16'): w[:,1]-=.16
    return dict(n=len(w),w=np.round(w,4).tolist(),q=np.round(q,4).tolist())
D=dict(renn1=('139_10-run',dict(a=1.2,e=5.0,dreh='weg')),renn2=('143_42-run',dict(a=.9,e=3.7,dreh='weg')),renn3=('113_07-run',dict(a=.7,e=3.6,dreh='weg')),renn4=('104_55-startrun',dict(a=1.7,dreh='weg')),renn5=('127_03-run',dict(dreh='weg')),
 rolle=('127_24-run-dive-over-roll-run',dict(dreh='weg')),sturz=('90_18-rugpullfall',{}),gesicht=('90_16-fall-on-face',dict(a=1.9)),hieb1=('02_07-swordplay',dict(a=0,e=10,dreh='brust')),hieb2=('02_08-swordplay',dict(dreh='brust')),hieb3=('02_09-swordplay',dict(dreh='brust')),steht=('140_06-idle',dict(a=9,e=20,dreh='brust')),halt=('127_05-run-to-quick-stop',dict(dreh='weg')),gehen=('104_02-neutral-male-walk-exact-footfalls',dict(dreh='weg')))
if __name__=="__main__":
  M={k:clip(n,**a) for k,(n,a) in D.items()};json.dump(M,open('moc.json','w'),separators=(',',':'))
  for k,m in M.items(): w=np.array(m['w']);print(k,m['n'],'weg',(w[-1]-w[0]).round(1),'hoehe',w[:,1].min(),w[:,1].max())
