import os;WK=os.environ.get('WK','/tmp/work/');FR=os.environ.get('SEX')=='f'
# Backt Farbe, Relief und Verdeckung je Teil: python bake.py <art> ; art = farbe|normal|ao
import sys;sys.path.insert(0,'/tmp/work/bl')
import bpy,rend,numpy as np,pickle,time
A=sys.argv[1];RES=1024;T0=time.time()
bpy.ops.wm.open_mainfile(filepath=WK+'hum.blend');sc=bpy.context.scene;D=pickle.load(open(WK+'hum.pkl','rb'));J=D['J'];ey=D['ey']
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples={'farbe':8,'normal':8,'ao':20}[A];sc.cycles.use_denoising=False;sc.render.threads_mode='FIXED';sc.render.threads=2
img=bpy.data.images.new('b',RES,RES,float_buffer=False);img.colorspace_settings.name='Non-Color' if A!='farbe' else 'sRGB'
names=['head','hands','eyes','tunika','hose','stiefel','guertel','schnalle','beutel']
class N:  # kleiner Helfer für Shaderknoten
    def __init__(s,m):s.t=m.node_tree;s.b=s.t.nodes.get('Principled BSDF');s.tc=s.t.nodes.new('ShaderNodeTexCoord').outputs['Object']
    def noise(s,sc_,det=6,scale=(1,1,1),rough=.6,typ='noise'):
        mp=s.t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=scale;s.t.links.new(s.tc,mp.inputs[0]);n=s.t.nodes.new('ShaderNodeTexNoise' if typ=='noise' else 'ShaderNodeTexVoronoi');n.inputs['Scale'].default_value=sc_
        if typ=='noise':n.inputs['Detail'].default_value=det;n.inputs['Roughness'].default_value=rough
        elif typ=='edge':n.feature='DISTANCE_TO_EDGE'
        s.t.links.new(mp.outputs[0],n.inputs['Vector']);return n.outputs[0]
    def ramp(s,f,a,b,ca,cb):
        r=s.t.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=a;r.color_ramp.elements[1].position=b;r.color_ramp.elements[0].color=(*ca,1);r.color_ramp.elements[1].color=(*cb,1);s.t.links.new(f,r.inputs[0]);return r.outputs[0]
    def mix(s,a,b,f=1,mode='MULTIPLY'):
        m=s.t.nodes.new('ShaderNodeMix');m.data_type='RGBA';m.blend_type=mode;m.inputs[0].default_value=f if isinstance(f,(int,float)) else 1
        if not isinstance(f,(int,float)):s.t.links.new(f,m.inputs[0])
        for i,x in((6,a),(7,b)):
            if isinstance(x,tuple):m.inputs[i].default_value=(*x,1)
            else:s.t.links.new(x,m.inputs[i])
        return m.outputs[2]
    def attr(s,n):
        a=s.t.nodes.new('ShaderNodeAttribute');a.attribute_name=n;return a.outputs['Color']
    def bump(s,f,st,d):
        b=s.t.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=st;b.inputs['Distance'].default_value=d;s.t.links.new(f,b.inputs['Height']);prev=getattr(s,'pn',None)
        if prev:s.t.links.new(prev,b.inputs['Normal'])
        s.pn=b.outputs[0];s.t.links.new(s.pn,s.b.inputs['Normal'])
    def col(s,c):s.t.links.new(c,s.b.inputs['Base Color'])
def vcol(o,c):
    a=o.data.color_attributes.new('vc','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype(np.float32).ravel())
g=lambda x,y=None,z=None:(x,x if y is None else y,x if z is None else z)
for n in names:
    hi=bpy.data.objects[n];m=bpy.data.materials.new(n);m.use_nodes=True;hi.data.materials.clear();hi.data.materials.append(m)
    if n in('head','hands','tunika','hose') :
        s=hi.modifiers.new('s','SUBSURF');s.levels=s.render_levels=2 if n=='head' else 1;rend_o=hi;bpy.ops.object.select_all(action='DESELECT');hi.select_set(True);bpy.context.view_layer.objects.active=hi;bpy.ops.object.modifier_apply(modifier='s')
    P=np.array([v.co[:] for v in hi.data.vertices]);X,Y,Z=P.T;q=N(m);gs=lambda d,r:np.exp(-(d/r)**2)[:,None]
    if n=='head':   # Haut: gerötete Wangen, Nase, Ohren, Lippen; dunkler um die Augen
        c=np.tile([.80,.585,.465],(len(P),1));red=np.array([.74,.37,.29]);ax=np.abs(X);d3=lambda x,y,z:np.sqrt((ax-x)**2+(Y-y)**2+(Z-z)**2);fy=Y[(ax<.02)&(np.abs(Z-.80)<.01)].min()
        def bl(k,to,a):
            global c;c=c+(np.array(to)-c)*np.clip(k*a,0,1)
        e=ey;bl(gs(d3(.045,-.125,e[2]-.038),.026),red,.42);bl(gs(d3(0,fy,.806),.017),red,.5);bl(gs(d3(.078,-.03,e[2]-.01),.03)*(ax>.068)[:,None],red,.45);bl(gs(np.hypot((ax-e[0])*.8,(Z-e[2])*1.3)+np.maximum(0,Y+.09)*3,.019),[.66,.42,.34],.22);bl(gs(np.abs(Z-.70),.05),[.74,.51,.40],.5)
        # Lippen genau am echten Lippenspalt: Amorbogen oben, vollere Unterlippe, dunkle Fuge, zarter Schatten darunter
        sm=D['seam'];o_=np.argsort(np.abs(sm[:,0]));sx=np.abs(sm[o_,0]);wm=sx.max();bx=np.linspace(0,wm,9);sz=np.interp(ax,(bx[1:]+bx[:-1])/2,[sm[o_,2][(sx>=a-.001)&(sx<=b_+.001)].mean() for a,b_ in zip(bx,bx[1:])]);t=np.clip(ax/(wm*1.03),0,1);front=(Y<-.09)
        hu=.0088*(1-t**2.4)**.8*(1-.20*np.exp(-(ax/.0035)**2));hd_=.0100*(1-t**2.2)**.9;dz=Z-sz;h_=np.where(dz>0,hu,hd_)+1e-5;lip=((1/(1+np.exp((np.abs(dz)-h_)/.0009)))*front*(ax<wm*1.03))[:,None]
        bl(lip,np.where(dz[:,None]>0,[[.60,.27,.24]],[[.69,.33,.29]]),.86);bl((np.exp(-(dz/.0013)**2)*front*(ax<wm*1.05))[:,None],[.20,.075,.07],.9);bl((np.exp(-((dz+.0145)/.004)**2-(ax/.016)**2)*front)[:,None],[.60,.40,.32],.4)
        if FR:   # Wimpernkranz und zartes Rouge
            de=np.hypot((ax-ey[0]),(Z-ey[2]-.001)*1.75);bl((np.exp(-((de-.0150)/.0022)**2)*(Y<-.08)*np.clip((Z-ey[2]-.001)/.006,.0,1))[:,None],[.10,.065,.055],.8);bl(gs(d3(.050,-.115,ey[2]-.045),.02),[.80,.40,.34],.25)
        az=np.degrees(np.arctan2(ax,-(Y+.045)));el=np.degrees(np.arctan2(Z-.80,np.hypot(X,Y+.045)));hl=np.interp(az,[0,25,45,62,80,95,110,125,150,180],[45,44,36,22,12,16,6,-24,-40,-43] if FR else [50,49,40,26,14,18,8,-22,-38,-41]);D['hl']=1
        bl((1/(1+np.exp(-(el-hl-1)/1.6)))[:,None]*(~((ax>.067)&(Z<.835)&(Y>-.065)&(Y<.0)))[:,None],[.62,.47,.38],.35)
        vcol(hi,c);k=q.ramp(q.noise(38,8),.3,.72,g(.86,.80,.78),g(1.0));k2=q.ramp(q.noise(420,3),.35,.6,g(.93,.90,.88),g(1.0));q.col(q.mix(q.mix(q.attr('vc'),k),k2));q.bump(q.noise(900,3),.22,.0006);q.bump(q.noise(110,6),.22,.0012)
        q.bump(q.noise(1400,2,typ='edge'),.12,.0005)
    elif n=='hands':q.col(q.mix(q.mix((.78,.55,.43),(.74,.40,.32),q.noise(24,4),'MIX'),q.ramp(q.noise(130,6),.35,.65,g(.82),g(1.0))));q.bump(q.noise(160,8),.35,.0015)
    elif n=='eyes':
        s=np.sign(X);r=np.hypot(X-s*ey[0],Z-ey[2]);q.col(q.attr('vc'));c=np.tile([.80,.76,.72],(len(P),1));c=c+(np.array([.62,.40,.36])-c)*np.clip((r-.0085)/.006,0,1)[:,None]*.7;vcol(hi,c)
    elif n=='tunika':   # Leinen: neutral hell, wird im Spiel eingefärbt; Webmuster, Schmutz am Saum, Naht
        dirt=np.clip((Z+.02)/-.16,0,1)**1.4;nk=np.clip((Z-.60)/.06,0,1);wr=np.clip((np.abs(X)-.40)/.10,0,1);sweat=np.exp(-(((np.abs(X)-.20)/.05)**2+((Z-.47)/.06)**2))
        c=np.ones((len(P),3))*.80;c*=(1-dirt[:,None]*[.30,.36,.44])*(1-wr[:,None]*[.14,.17,.21])*(1-sweat[:,None]*[.13,.13,.15]);vcol(hi,c)
        a=q.ramp(q.noise(9,8),.3,.7,g(.80,.78,.75),g(1.0));f=q.ramp(q.noise(210,3,(1,1,.12)),.3,.7,g(.80),g(1.0));f2=q.ramp(q.noise(210,3,(.12,.12,1)),.3,.7,g(.82),g(1.0));q.col(q.mix(q.mix(q.mix(q.attr('vc'),a),f),f2));q.bump(q.noise(260,3,(1,1,.12)),.3,.0011);q.bump(q.noise(260,3,(.12,.12,1)),.3,.0011);q.bump(q.noise(28,7),.3,.004)
    elif n=='hose':
        dirt=np.clip((-.22-Z)/.25,0,1);vcol(hi,.74*(1-dirt[:,None]*[.28,.32,.38]));a=q.ramp(q.noise(12,8),.3,.7,g(.74),g(1.0));f=q.ramp(q.noise(240,3,(1,1,.15)),.3,.7,g(.76),g(1.0));q.col(q.mix(q.mix(q.attr('vc'),a),f));q.bump(q.noise(240,3,(1,1,.15)),.35,.0013);q.bump(q.noise(30,7),.3,.004)
    elif n=='stiefel':
        lo=Z.min();sole=(Z<lo+.022);mud=np.clip((lo+.16-Z)/.14,0,1)[:,None];c=np.tile([.30,.17,.095],(len(P),1));c=c*(1-mud*.45)+np.array([.25,.19,.13])*mud*.45;c[sole]=[.055,.04,.03];toe=np.clip((-.10-Y)/.06,0,1)[:,None];c=c+(np.array([.42,.27,.16])-c)*toe*.45;c[np.abs(Z+.435)<.012]*=.62;vcol(hi,c)
        q.col(q.mix(q.mix(q.attr('vc'),q.ramp(q.noise(16,9),.3,.7,g(.55),g(1.15))),q.ramp(q.noise(95,3,typ='edge'),0,.08,g(.78),g(1.0))));q.bump(q.noise(26,8,(1,1,3.2)),.9,.012);q.bump(q.noise(300,3,typ='edge'),.3,.001)
    elif n in('guertel','beutel'):
        c=np.tile([.235,.125,.06],(len(P),1))
        if n=='guertel':c[np.abs(np.abs(Z-D['zb'])-.0175)<.004]*=.5
        vcol(hi,c);q.col(q.mix(q.mix(q.attr('vc'),q.ramp(q.noise(40,8),.3,.7,g(.6),g(1.2))),q.ramp(q.noise(170,3,typ='edge'),0,.08,g(.75),g(1.0))));q.bump(q.noise(60,8),.6,.004);q.bump(q.noise(400,3,typ='edge'),.3,.001)
    else:q.col(q.ramp(q.noise(120,7),.3,.7,g(.36,.24,.10),g(.80,.62,.30)));q.bump(q.noise(220,5),.4,.001)
for o in bpy.data.objects:
    if o.type=='MESH':o.hide_render=o.name.endswith('_low')
clear=True;sc.render.bake.use_selected_to_active=True;sc.render.bake.margin=6;sc.render.bake.use_pass_direct=False;sc.render.bake.use_pass_indirect=False;sc.render.bake.use_pass_color=True
for n in names:
    lo=bpy.data.objects[n+'_low'];hi=bpy.data.objects[n];lo.data.materials.clear();m=bpy.data.materials.new('t');m.use_nodes=True;lo.data.materials.append(m);t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=img;m.node_tree.nodes.active=t
    lo.hide_render=False
    if A=='ao':
        for o in bpy.data.objects:
            if o.type=='MESH' and not o.name.endswith('_low'):o.hide_render=(o.name=='haar' or n=='tunika' and bool(os.environ.get('KL')) and o.name in('hose','stiefel'))   # langes Kleid: kein Schattenfleck vom Schaft darunter
    bpy.ops.object.select_all(action='DESELECT');hi.select_set(True);lo.select_set(True);bpy.context.view_layer.objects.active=lo
    ce=.004 if n not in('tunika','hose','stiefel') else .009
    bpy.ops.object.bake(type={'farbe':'DIFFUSE','normal':'NORMAL','ao':'AO'}[A],cage_extrusion=ce,max_ray_distance=ce*2.5,use_clear=clear,margin=6,use_selected_to_active=True);clear=False;lo.hide_render=True
img.filepath_raw=WK+'hum_%s.png'%A;img.file_format='PNG';img.save();print(A,round(time.time()-T0),'s')
