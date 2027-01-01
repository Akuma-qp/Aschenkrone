"""Richtet die Haltung in bewegung.js auf: einmal nach schreibe.py und gang.py laufen lassen.
Die Aufnahme für alte Leute ('stehalt') war um 72 Grad vorgebeugt, jetzt leicht gebeugt. In den übrigen Standschleifen und beim eiligen Gehen beugt sich niemand mehr tief vor."""
import re,json,base64,numpy as np,sys
F=sys.argv[1] if len(sys.argv)>1 else '/home/user/Aschenkrone/bewegung.js'
s=open(F).read();K=json.loads(re.search(r'const K=(\[\[.*?\]\])',s)[1]);D=np.frombuffer(base64.b64decode(re.search(r"b=atob\('([^']+)'",s)[1]),'<i2').astype(float)
C={};o=0
for n,N,T,v in K: C[n]=D[o:o+N*63].reshape(N,63).copy();o+=N*63
nz=lambda q:q/np.linalg.norm(q,axis=-1,keepdims=True)
def mul(a,b):
    x,y,z,w=np.moveaxis(a,-1,0);e,f,g,h=np.moveaxis(b,-1,0);return np.stack([w*e+x*h+y*g-z*f,w*f-x*g+y*h+z*e,w*g+x*f-y*e+z*h,w*h-x*e-y*f-z*g],-1)
def vor(q):  # Neigung nach vorn in Grad
    x,y,z,w=q.T;return np.degrees(np.arctan2(2*(y*z+x*w),1-2*(x*x+z*z)))
def dreh(q,d): a=np.radians(d)/2;return mul(np.stack([np.sin(a),a*0,a*0,np.cos(a)],-1),q)
def holen(n): d=C[n];return nz(d[:,:60].reshape(len(d),15,4)/32767),d[:,60:].copy()
def setzen(n,q,y):
    q=nz(q);N=len(q)
    for i in range(1,N): q[i]*=np.sign((q[i]*q[i-1]).sum(-1,keepdims=True)+1e-9)
    C[n]=np.concatenate([np.round(np.clip(q.reshape(N,-1),-1,1)*32767),np.round(y)],1)
def zeig(n,w): q,_=holen(n);print(w,n,[(round(vor(q[:,j]).mean()),round(vor(q[:,j]).max())) for j in range(5)])
for n in C:
    if n in('stehalt','steh1','steh2','eilig'): zeig(n,'vorher ')
q,y=holen('stehalt');q1,y1=holen('steh1');f=np.arange(len(q))*len(q1)/len(q);i=f.astype(int)%len(q1);u=(f-f.astype(int))[:,None]
b=q1[i];b2=q1[(i+1)%len(q1)];b2=b2*np.sign((b*b2).sum(-1,keepdims=True)+1e-9);b=nz(b*(1-u[...,None])+b2*u[...,None]);yb=y1[i]*(1-u)+y1[(i+1)%len(q1)]*u
b=b*np.sign((q*b).sum(-1,keepdims=True)+1e-9);q[:,5:]=nz(q[:,5:]*.15+b[:,5:]*.85);y=y*.15+yb*.85
for j,z in enumerate((3,8,14,13,5)): g=vor(q[:,j]);q[:,j]=dreh(q[:,j],z+np.clip((g-g.mean())*.6,-4,4)-g)
setzen('stehalt',q,y)
for n in('steh1','steh2'):
    q,y=holen(n)
    for j,z in enumerate((5,5,5)): g=vor(q[:,j]);q[:,j]=dreh(q[:,j],np.where(g>z,z+(g-z)*.25,g)-g)
    setzen(n,q,y)
q,y=holen('eilig')
for j in range(3): g=vor(q[:,j]);q[:,j]=dreh(q[:,j],-g.mean()*.5+g*0)
setzen('eilig',q,y)
for n in('stehalt','steh1','steh2','eilig'): zeig(n,'nachher')
B=b''.join(C[k[0]].astype('<i2').tobytes() for k in K);s=re.sub(r"b=atob\('[^']+'",lambda m:"b=atob('"+base64.b64encode(B).decode()+"'",s);open(F,'w').write(s)
