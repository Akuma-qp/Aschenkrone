"""Zwei Gangarten für den Helden: 'gang' (ruhig, lange Schritte) und 'renn' (kräftiger Lauf). Hängt sie an bewegung.js an."""
import re,json,base64,numpy as np,sys
src=open('renn.py').read().split("A=json.load")[0].replace('from spiel import *','nz=lambda q:q/np.linalg.norm(q,axis=-1,keepdims=True)')
exec(src)
F='/home/user/Aschenkrone/bewegung.js';s=open(F).read();K=json.loads(re.search(r'const K=(\[\[.*?\]\])',s)[1]);D=np.frombuffer(base64.b64decode(re.search(r"b=atob\('([^']+)'",s)[1]),'<i2')
C={};o=0
for n,N,T,v in K: C[n]=(N,T,v,D[o:o+N*63].reshape(N,63));o+=N*63
K=[k for k in K if k[0] not in('gang','renn')]
def bein(q):  # tiefster Fuß unter der Hüfte, in Beinlängen
    c=lambda a:np.cos(vor(a));return np.max([.52*c(q[:,9+i])+.48*c(q[:,11+i]) for i in(0,1)],0)
def bau(q,y,k,knie,arm):
    p=nz(weit(q,k,knie,arm));y=y.copy();y[:,1]+=bein(p)-bein(q);return p,y
def um(q,y,N):
    n=len(q);f=np.arange(N)*n/N;i=f.astype(int);u=(f-i)[:,None,None];a=q[i%n];b=q[(i+1)%n];b=b*np.sign((a*b).sum(-1,keepdims=True)+1e-9);return nz(a*(1-u)+b*u),y[i%n]*(1-u[:,0])+y[(i+1)%n]*u[:,0]
neu=[]
N,T,v,d=C['zuegig'];q=nz(d[:,:60].reshape(N,15,4)/32767.);y=d[:,60:]/1e4;kg=float(sys.argv[1]) if len(sys.argv)>1 else .10
th=lambda q:np.degrees(np.ptp(vor(q[:,9]))).round(1)
g,yg=bau(q,y,kg,.04,.05);neu.append(('gang',N,T,round(v*(1+kg*.95),3),g,yg));print('gang Winkel',th(q),th(g),'v',v,neu[-1][3])
A=json.load(open('alle.json'))['r1'];q=np.array(A['q']);y=np.array(A['w']);q,y=um(q,y,28)
for i,a in((0,.05),(1,.11),(2,.13),(3,.10),(4,.04)): q[:,i]=rx(q[:,i],np.full(len(q),-a))
neu.append(('renn',28,A['T'],round(A['v']*1.2,3),q,y));print('renn Winkel',th(q),A['T'],neu[-1][3],'hüfte',y[:,1].mean().round(3),C['lauf2'][3][:,61].mean()/1e4)
B=b''.join(C[k[0]][3].astype('<i2').tobytes() for k in K)
for n,N,T,v,q,y in neu:
    for i in range(1,N): q[i]*=np.sign((q[i]*q[i-1]).sum(-1,keepdims=True)+1e-9)
    K.append([n,N,T,v]);B+=np.concatenate([np.round(np.clip(q.reshape(N,-1),-1,1)*32767),np.round(np.clip(y,-3,3)*1e4)],1).astype('<i2').tobytes()
s=re.sub(r'const K=\[\[.*?\]\]',lambda m:'const K='+json.dumps(K,separators=(',',':')),s);s=re.sub(r"b=atob\('[^']+'",lambda m:"b=atob('"+base64.b64encode(B).decode()+"'",s);open(F,'w').write(s);print(len(s))
