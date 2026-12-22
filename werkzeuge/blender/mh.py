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
