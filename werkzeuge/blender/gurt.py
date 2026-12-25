# Gürtel, Schnalle und Beutel bekommen die Knochengewichte der Tunika direkt darunter, damit sie bei jeder Körperform aufliegen.
# Dazu sitzen sie WEIT mal weiter außen, sonst taucht der Gürtel beim Gehen in den Stoff. Ein zweiter Lauf ändert nichts (Merker 'gurt').
# Und die Hose wird unter dem Saum der Tunika schmaler, sonst sticht der Oberschenkel beim Gehen durch den Stoff.
# Nach dem Bauen: python3 gurt.py modelle/mensch.bin modelle/frau.bin modelle/kleid.bin modelle/kleid_m.bin
import json,struct,sys
import numpy as np
from scipy.spatial import cKDTree
WEIT=1.045
ENG=.2
TYP=np.dtype([('p','<i2',3),('r','<i2'),('n','i1',4),('t','i1',4),('u','<u2',2),('j','u1',4),('w','u1',4)])
def voll(a):
    W=np.zeros((len(a),19));np.add.at(W,(np.arange(len(a))[:,None],a['j']),a['w']/255.);return W
def setze(a,i,W):
    j=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,j,1);w=np.round(w/w.sum(1,keepdims=True)*255).astype(int);w[:,0]+=255-w.sum(1);a['j'][i]=j;a['w'][i]=w
SAUM={}
def schmal(a,i,s,saum,J):
    p=a['p'][i]*s;f=np.clip((p[:,1]-saum+.005)/.05,0,1);f=f*f*(3-2*f)*ENG
    for k,m in(('l',p[:,0]>0),('r',p[:,0]<=0)):
        o,u=(np.array(J[n][k]) for n in('thigh','calf'));d=u-o;q=np.clip(((p[m]-o)@d)/(d@d),0,1)[:,None]*d+o;p[m]+=(q-p[m])*f[m,None]*[1,0,1]
    a['p'][i]=np.round(p/s)
def schreibe(pfad,h,rest):
    h['gurt']=1;k=json.dumps(h,separators=(',',':')).encode();k+=b' '*((4-len(k)%4)%4);open(pfad,'wb').write(b'AKM1'+struct.pack('<I',len(k))+k+rest);print(pfad)
for pfad in sys.argv[1:]:
    roh=bytearray(open(pfad,'rb').read());n=struct.unpack_from('<I',roh,4)[0];h=json.loads(bytes(roh[8:8+n]))
    if h.get('gurt'):continue
    a=np.frombuffer(roh,TYP,h['v'],8+n);ib=np.frombuffer(roh,'<u2',h['i'],8+n+28*h['v']);teil=lambda k:np.unique(ib[h['r'][k][0]:sum(h['r'][k][:2])])
    t=teil('tunika');baum=cKDTree(a['p'][t].astype(float));W=voll(a[t])
    g0=a['p'][teil('guertel')].astype(float);mitte=(g0.max(0)+g0.min(0))/2
    for k in('guertel','schnalle','beutel'):
        i=teil(k);p=a['p'][i].astype(float)
        if k!='guertel':p=p.mean(0,keepdims=True)
        d,q=baum.query(p,6);g=1/(d+1);w=(W[q]*g[...,None]).sum(1)/g.sum(1,keepdims=True)
        if k=='schnalle':w=voll(a[teil('guertel')])[cKDTree(g0).query(p,12)[1]].mean(1)   # Schnalle liegt auf dem Gürtel, nicht auf dem Stoff
        setze(a,i,np.broadcast_to(w,(len(i),19)))
        o=a['p'][i].astype(float);schub=(o if k=='guertel' else np.broadcast_to(o.mean(0),o.shape))-mitte;schub[:,1]=0;a['p'][i]=np.round(o+schub*(WEIT-1+(.05 if k=='schnalle' else 0)))
    if 'hose' in h['r']:
        SAUM[pfad.split('/')[-1][0]]=(a['p'][t][:,1].min()*h['s']/32767,h['j']);schmal(a,teil('hose'),h['s']/32767,*SAUM[pfad.split('/')[-1][0]])
    schreibe(pfad,h,roh[8+n:])
# Lederhose des Waldläufers (auch unter Pelz und Mantel) genauso, Saum der Tunika von der passenden Figur
for q,fig in(('m','m'),('f','f')):
    if fig not in SAUM:continue
    pfad=sys.argv[1].rsplit('/',1)[0]+'/rs_waldlaeufer_'+q+'.bin';roh=bytearray(open(pfad,'rb').read());n=struct.unpack_from('<I',roh,4)[0];h=json.loads(bytes(roh[8:8+n]))
    if h.get('gurt'):continue
    a=np.frombuffer(roh,TYP,h['v'],8+n);ib=np.frombuffer(roh,'<u2',h['i'],8+n+28*h['v']);x,c=h['r']['legs'][:2];schmal(a,np.unique(ib[x:x+c]),h['s']/32767,*SAUM[fig]);schreibe(pfad,h,roh[8+n:])
