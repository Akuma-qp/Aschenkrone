import bpy,math
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def mesh(name,V,F,uv=None):
    m=bpy.data.meshes.new(name);m.from_pydata([tuple(map(float,v)) for v in V],[],[tuple(map(int,f)) for f in F]);m.update()
    o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o)
    for p in m.polygons:p.use_smooth=True
    return o
def mat(name,col,rough=.6):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;return m
def shot(path,target,dist,az=0,el=5,res=(600,800),lens=70,samples=24):
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=samples;s.cycles.use_denoising=True;s.cycles.device='CPU'
    if not s.world:s.world=bpy.data.worlds.new('w')
    s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.55,.62,.72,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.7
    if 'sun' not in bpy.data.objects:
        l=bpy.data.lights.new('sun','SUN');l.energy=3;l.angle=.05;o=bpy.data.objects.new('sun',l);o.rotation_euler=(.9,.25,.6);s.collection.objects.link(o)
    c=bpy.data.objects.get('cam')
    if not c:c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));s.collection.objects.link(c)
    c.data.lens=lens;a=math.radians(az);e=math.radians(el)
    from mathutils import Vector
    t=Vector(target);p=t+Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*dist
    c.location=p;c.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler();s.camera=c
    s.render.resolution_x,s.render.resolution_y=res;s.render.filepath=path;s.render.image_settings.file_format='JPEG' if path.endswith('jpg') else 'PNG';s.view_settings.view_transform='AgX'
    bpy.ops.render.render(write_still=True)
