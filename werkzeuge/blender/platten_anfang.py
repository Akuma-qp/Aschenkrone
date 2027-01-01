# platten_anfang.py breite proben einstellung.. : Hintergründe für den Anfang in Eichenhain
import sys,json,numpy as np;sys.path.insert(0,'/tmp/w/alles/werkzeuge/blender')
import szenen as S,film as F
from schnitte_anfang import SCH
br,pr=int(sys.argv[1]),int(sys.argv[2]);R=F.rechne;K=S.kamera;F.AUS='/tmp/w/film'
nix=lambda *a,**k:None
S.figur=lambda *a,**k:[];S.flamme=nix;S.strahl=nix;S.vogel=nix;S.aschenkrone=nix;S.maul=lambda *a,**k:(0,0,0);S.ufer=nix;_sk=S.sack
S.sack=lambda pos,gr,*a,**k:None if gr[0]==.20 else _sk(pos,gr,*a,**k)   # der Sack auf der Schulter bewegt sich mit
_br=S.brocken;S.brocken=lambda pos,gr,*a,**k:None if abs(pos[2]+.72)<1e-6 else _br(pos,gr,*a,**k)   # Treibholz schwimmt im Film
_str=S.streu;S.streu=lambda namen,n,*a,**k:None if namen==['schilf_0'] else _str(namen,n,*a,**k)   # Schilf steht im Film als echtes Modell im Wasser
for e in sys.argv[3:]:
    _,_,szene,p,z,l=SCH[e]
    json.dump([p,z,l/.88],open(f'/tmp/w/film/s_{e}_kam.json','w'))
    S.kamera=lambda *a,**k:K(p,z,l)
    S.rechne=lambda n,q=0,**k:([F.bpy.data.objects.remove(o) for o in list(F.bpy.data.objects) if o.name.startswith('leer')],R(f's_{e}_platte',pr,br,br*9//16,**k))
    S.strahler=nix if e=='re' else F.strahler
    S.rn=np.random.default_rng(7);getattr(S,szene)()
