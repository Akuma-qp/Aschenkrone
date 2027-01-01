# platten.py breite proben einstellung.. : Hintergründe der Schlacht für jede Einstellung
import sys,json;sys.path.insert(0,'/tmp/w/alles/werkzeuge/blender')
import szenen as S,film as F
from schnitte_schlacht import SCH
br,pr=int(sys.argv[1]),int(sys.argv[2]);R=F.rechne;K=S.kamera;F.AUS='/tmp/w/film'
S.figur=lambda *a,**k:[];S.flamme=lambda *a,**k:None;S.strahl=lambda *a,**k:None
for e in sys.argv[3:]:
    _,_,p,z,l=SCH[e]
    json.dump([p,z,l/.88],open(f'/tmp/w/film/s_{e}_kam.json','w'))
    S.kamera=lambda *a,**k:K(p,z,l)
    S.rechne=lambda n,q=0,**k:R(f's_{e}_platte',pr,br,br*9//16,**k)
    import numpy as np;S.rn=np.random.default_rng(7);S.battle()
