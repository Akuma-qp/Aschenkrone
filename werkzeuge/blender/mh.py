# Lädt das freie Körpermodell (MPFB2/MakeHuman, CC0) und formt daraus eine Figur
import numpy as np,gzip,json,os
D='/tmp/anny/anny/data/mpfb2/'
def load_obj():
    V=[];VT=[];F=[];FT=[];G=[];g=None
    for l in open(D+'3dobjs/base.obj'):
        if l.startswith('v '):V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('vt '):VT.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('g '):g=l.split()[1]
        elif l.startswith('f '):
            a=[x.split('/') for x in l.split()[1:]];F.append([int(x[0])-1 for x in a]);FT.append([int(x[1])-1 for x in a]);G.append(g)
    return np.array(V),np.array(VT),F,FT,np.array(G)
def target(V,name,w):
    p=D+'targets/'+name+'.target.gz'
    for l in gzip.open(p,'rt'):
        if l[0]=='#' or not l.strip():continue
        a=l.split();V[int(a[0])]+=w*np.array([float(x) for x in a[1:4]])
def weights():
    return json.load(open(D+'rigs/standard/weights.game_engine.json'))['weights']
def rig():
    r=json.load(open(D+'rigs/standard/rig.game_engine.json'));return r.get('bones',r)
def male(extra=()):
    import os
    return frau(extra) if os.environ.get('SEX')=='f' else _male(extra)
def _male(extra=()):
    V,VT,F,FT,G=load_obj()
    for n,w in [('macrodetails/caucasian-male-young',1),('macrodetails/universal-male-young-averagemuscle-averageweight',.45),('macrodetails/universal-male-young-maxmuscle-averageweight',.55),
      ('macrodetails/proportions/male-young-averagemuscle-averageweight-idealproportions',.6)]+list(extra):target(V,n,w)
    # Gelenke aus den Würfeln
    J={}
    for g in set(G):
        if g.startswith('joint'):
            ids=sorted({i for f,gg in zip(F,G) if gg==g for i in f});J[g]=V[ids].mean(0)
    return V,VT,F,FT,G,J
def toB(v):  # y-oben dm -> z-oben m
    v=np.asarray(v);return np.stack([v[...,0],-v[...,2],v[...,1]],-1)*.1

def frau(extra=()):
    """Frau: gleiche Punktnummern wie der Mann; Höhen stückweise auf die Gelenkhöhen des Mannes gelegt, damit Kleidung, Knochen und Animation passen"""
    M=_male(extra)[0];V,VT,F,FT,G=load_obj()
    for n,w in [('macrodetails/caucasian-female-young',1),('macrodetails/universal-female-young-averagemuscle-averageweight',1),('macrodetails/proportions/female-young-averagemuscle-averageweight-idealproportions',.75),('breast/female-young-averagemuscle-averageweight-averagecup-maxfirmness',.5)]+list(extra):
        import os
        if os.path.exists(D+'targets/'+n+'.target.gz'):target(V,n,w)
        else:print('fehlt',n)
    J={g:V[sorted({i for f,gg in zip(F,G) if gg==g for i in f})].mean(0) for g in set(G) if g.startswith('joint')}
    JM={g:M[sorted({i for f,gg in zip(F,G) if gg==g for i in f})].mean(0) for g in set(G) if g.startswith('joint')}
    k=[J[a][1] for a in('joint-l-ankle','joint-l-knee','joint-l-upper-leg','joint-l-shoulder','joint-neck','joint-l-eye')];q=[JM[a][1] for a in('joint-l-ankle','joint-l-knee','joint-l-upper-leg','joint-l-shoulder','joint-neck','joint-l-eye')]
    mu=[V[493][1]];mq=[M[493][1]];k=[V[:13380,1].min()]+k[:5]+mu+k[5:]+[V[:13380,1].max()];q=[M[:13380,1].min()]+q[:5]+mq+q[5:]+[M[:13380,1].max()]
    sc=(JM['joint-l-eye'][1]-JM['joint-l-ankle'][1])/(J['joint-l-eye'][1]-J['joint-l-ankle'][1]);arm=J['joint-l-shoulder'];armM=JM['joint-l-shoulder'];W=weights();aw=np.zeros(len(V))
    for b,l in W.items():
        if any(x in b for x in('upperarm','lowerarm','hand','index','middle','ring','pinky','thumb')):
            for i,w in l:aw[i]+=w
    y=np.interp(V[:,1],k,q);N=V*sc;N[:,1]=y
    # Arme gleichmäßig skaliert statt gestaucht
    top=np.interp(arm[1],k,q)
    h=np.array([g.startswith('helper') or g.startswith('joint') for g in G])
    if h.any():
        from scipy.spatial import cKDTree
        ids=sorted({i for f,x in zip(F,h) if x for i in f if i>=13380});aw[ids]=aw[:13380][cKDTree(V[:13380]).query(V[ids])[1]]
    ya=top+(V[:,1]-arm[1])*sc;a=np.clip(aw,0,1);N[:,1]=N[:,1]*(1-a)+ya*a
    # Körpertiefe an den Mann angleichen (Augenlinie)
    N[:,2]+=JM['joint-l-eye'][2]-J['joint-l-eye'][2]*sc
    J={g:N[sorted({i for f,gg in zip(F,G) if gg==g for i in f})].mean(0) for g in J}
    return N,VT,F,FT,G,J
