import json,struct,numpy as np
CT={5126:np.float32,5122:np.int16,5123:np.uint16,5121:np.uint8,5120:np.int8}
def qm(q):
    x,y,z,w=np.moveaxis(q,-1,0);return np.stack([np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],-1),np.stack([2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],-1),np.stack([2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1)],-2)
def lies(f,fps=30):
    """Gelenkpositionen je Bild: {name:(n,3)}, y oben"""
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=b[28+n:]
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];c={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];t=CT[a['componentType']];x=np.frombuffer(B,t,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c).astype(float)
        if a.get('normalized'): x=np.maximum(x/np.iinfo(t).max,-1)
        return x
    N=j['nodes'];A=j['animations'][0];T=max(acc(s['input']).max() for s in A['samplers']);t=np.arange(0,T,1/fps);loc={}
    for i,q in enumerate(N): loc[i]=[np.tile(q.get('translation',[0,0,0]),(len(t),1)).astype(float),np.tile(q.get('rotation',[0,0,0,1]),(len(t),1)).astype(float)]
    for c in A['channels']:
        s=A['samplers'][c['sampler']];x=acc(s['input'])[:,0];y=acc(s['output']);p=c['target']['path']
        if p=='scale': continue
        if p=='rotation':
            y=y.copy()
            for k in range(1,len(y)):
                if (y[k]*y[k-1]).sum()<0: y[k]*=-1
        o=np.stack([np.interp(t,x,y[:,k]) for k in range(y.shape[1])],1)
        if p=='rotation': o/=np.linalg.norm(o,axis=1,keepdims=True);loc[c['target']['node']][1]=o
        else: loc[c['target']['node']][0]=o
    par={k:i for i,q in enumerate(N) for k in q.get('children',[])};G={}
    def glob(i):
        if i in G: return G[i]
        R=qm(loc[i][1]);p=loc[i][0]
        if i in par: Rp,pp=glob(par[i]);p=np.einsum('nij,nj->ni',Rp,p)+pp;R=Rp@R
        G[i]=(R,p);return G[i]
    return {N[i].get('name',str(i)):glob(i)[1] for i in range(len(N))},t
