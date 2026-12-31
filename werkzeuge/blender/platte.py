# platte.py szene breite proben : Hintergrund ohne Figuren und Flammen, linear, mit Tiefe
import sys;sys.path.insert(0,'/tmp/w/alles/werkzeuge/blender')
import szenen as S,film as F,bpy,time
n,br,pr=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
S.figur=lambda *a,**k:[]
S.flamme=lambda *a,**k:None
S.strahl=lambda *a,**k:None
K=S.kamera
def kam(p,z,l,*a):
    import json;json.dump([list(map(float,p)),list(map(float,z)),l],open(f'/tmp/w/film/{n}_kam.json','w'));return K(p,z,l*.88,*a)
S.kamera=kam
R=F.rechne
S.rechne=lambda name,p=0,**k:R(name+'_platte',pr,br,br*9//16,**k)
F.AUS='/tmp/w/film';getattr(S,n)()
