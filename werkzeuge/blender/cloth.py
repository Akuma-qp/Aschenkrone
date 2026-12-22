import os;WK=os.environ.get('WK','/tmp/work/');FR=os.environ.get('SEX')=='f'
# Kleidung: Hülle aus dem Körpermodell, danach Stoffsimulation für echte Falten
import sys;sys.path.insert(0,'/tmp/work/bl')
import bpy,bmesh,mh,rend,numpy as np,time,pickle
V,VT,F,FT,G,J=mh.male();B=mh.toB(V);rend.reset();sc=bpy.context.scene
def sub(sel,name,fn=None):
    f=[a for a,g in zip(F,G) if g in sel];
    if fn:f=[a for a in f if fn(B[a].mean(0))]
    ids=sorted({i for a in f for i in a});m={i:k for k,i in enumerate(ids)};return rend.mesh(name,B[ids],[[m[i] for i in a] for a in f])
def act(o):
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def fill(o):
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
def infl(o,d):
    m=o.data;n=np.array([v.normal[:] for v in m.vertices]);co=np.array([v.co[:] for v in m.vertices]);m.vertices.foreach_set('co',(co+n*d).ravel());m.update()
def join(a):
    bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in a];bpy.context.view_layer.objects.active=a[0];bpy.ops.object.join();return a[0]
def remesh(o,vs,sm=4):
    act(o);m=o.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=vs;m.use_smooth_shade=True;bpy.ops.object.modifier_apply(modifier='r')
    if sm:
        m=o.modifiers.new('s','SMOOTH');m.iterations=sm;m.factor=.5;bpy.ops.object.modifier_apply(modifier='s')
def cut(o,fn):
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[f for f in bm.faces if fn(f.calc_center_median())],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    for _ in range(3):
        bad=[f for f in bm.faces if sum(e.is_boundary for e in f.edges)>=2]
        if not bad:break
        bmesh.ops.delete(bm,geom=bad,context='FACES')
    bv=[v for v in bm.verts if v.is_boundary]
    for _ in range(14):
        n={v:sum((e.other_vert(v).co for e in v.link_edges if e.is_boundary),v.co*0)/max(1,sum(e.is_boundary for e in v.link_edges)) for v in bv}
        for v,c in n.items():v.co=v.co*.4+c*.6
    bm.to_mesh(o.data);bm.free()
def sim(o,frames,shrink,groups=None,mass=.25,bend=.4,tens=12,pin=None,smax=.16):
    act(o);m=o.modifiers.new('c','CLOTH');s=m.settings;s.quality=6;s.mass=mass;s.tension_stiffness=tens;s.compression_stiffness=tens;s.shear_stiffness=4;s.bending_stiffness=bend;s.air_damping=2;s.shrink_min=shrink
    if groups:
        vg=o.vertex_groups.new(name='sh')
        for v in o.data.vertices:vg.add([v.index],float(groups(v.co)),'REPLACE')
        s.vertex_group_shrink='sh';s.shrink_max=smax
    if pin:
        pg=o.vertex_groups.new(name='pin');pg.add([v.index for v in o.data.vertices if pin(v.co)],1,'REPLACE');s.vertex_group_mass='pin'
    m.collision_settings.distance_min=.004;m.collision_settings.collision_quality=3;m.collision_settings.use_self_collision=False
    m.point_cache.frame_end=frames
    t=time.time()
    for f in range(1,frames+1):sc.frame_set(f)
    act(o);bpy.ops.object.modifier_apply(modifier='c');print(o.name,len(o.data.vertices),'sim',round(time.time()-t),'s');sc.frame_set(1)
body=sub(['body'],'body');act(body);cm=body.modifiers.new('col','COLLISION');body.collision.thickness_outer=.006;body.collision.cloth_friction=12
hand=mh.toB(J['joint-l-hand']);elb=mh.toB(J['joint-l-elbow']);ax=(hand-elb)/np.linalg.norm(hand-elb)
wr=lambda c:((np.array([abs(c[0]),c[1],c[2]])-hand)@ax)
KL=os.environ.get('KL');HEM=-.57 if KL else -.17
W=sys.argv[1]
# Tunika
if W=='tunika':
  a=sub(['helper-tights'],'tunika',lambda c:c[2]>.06);fill(a);infl(a,.012);b=sub(['helper-skirt'],'rock',lambda c:c[2]>HEM-.04);fill(b);infl(b,.012);t=join([a,b]);remesh(t,.0085)
  cut(t,lambda c:c[2]<HEM or (abs(c[0])<.12 and c[2]>.655) or (abs(c[0])>.4 and wr(c)>-.035))
  sim(t,45,-.10,lambda c:max(0,1-abs(c.z-.17)/.05) if abs(c.x)<.25 else 0,smax=.3);o=t
# Hose
if W=='hose':
  h=sub(['helper-tights'],'hose',lambda c:c[2]<.17);fill(h);infl(h,.01);remesh(h,.0085);cut(h,lambda c:c[2]>.15 or c[2]<-.60)
  sim(h,35,-.09,lambda c:max(0,1-abs(c.z+.59)/.04)*.75,pin=lambda c:c.z>.13);o=h
# Stiefel
if W=='stiefel':
  s=sub(['helper-tights'],'stiefel',lambda c:c[2]<-.40);fill(s);infl(s,.013);remesh(s,.007,6)
  co=np.array([v.co[:] for v in s.data.vertices]);lo=co[:,2].min();k=co[:,2]<lo+.018;co[k,2]=lo;top=np.clip((co[:,2]+.50)/.09,0,1)
  for sd in(-1,1):
      q=np.sign(co[:,0])==sd;c=mh.toB(J['joint-l-knee'])*[sd,1,1];co[q,0]+= (co[q,0]-co[q&(co[:,2]>-.46),0].mean())*.10*top[q];co[q,1]+=(co[q,1]-co[q&(co[:,2]>-.46),1].mean())*.10*top[q]
  s.data.vertices.foreach_set('co',co.ravel());s.data.update();cut(s,lambda c:c.z>-.425)
  o=s
m=o.data;pickle.dump((np.array([v.co[:] for v in m.vertices]),[list(p.vertices) for p in m.polygons]),open(WK+'c_%s.pkl'%W,'wb'))
