import json,numpy as np,sys
def l(i,f):
    T=json.load(open(f'/tmp/w/folge/{i}_{f:03d}.json'));d=open(f'/tmp/w/folge/{i}_{f:03d}.bin','rb').read();return np.concatenate([np.frombuffer(d,np.float32,t['P'][1],t['P'][0]).reshape(-1,3) for t in T])
for i in sys.argv[1:]:
    P=[l(i,f) for f in range(0,40)];V=[];U=[]
    for a,b in zip(P,P[1:]):
        
        if len(a)!=len(b): continue
        w=(a[:,1]<.07)&(b[:,1]<.07)
        if w.sum()>5: V.append(-np.median((b-a)[w,2])*24)
    z=np.array([p[:,1].min() for p in P]);print(i,'Standfuß m/s median',np.round(np.median(V),2),'Bilder am Boden',len(V),'tiefster',z.min().round(2),z.max().round(2))
