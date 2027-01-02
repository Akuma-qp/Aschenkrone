# Aschenkrone – Icons als 3D-Modelle bauen und mit Blender rendern.
# Aufruf:  pip install bpy pillow numpy
#          python3 tools/icons/render.py AUSGABE_ORDNER [name …]
# Danach:  python3 tools/icons/pack.py AUSGABE_ORDNER   (schreibt icons-art.js)
# Alle Modelle liegen in der XY-Ebene (+Y = oben im Bild) und werden von +Z gesehen.
import math, os, sys
import bpy
import numpy as np
from mathutils import Vector, noise

SIZE = int(os.environ.get('ICON_SIZE', 300))      # kleiner für schnelle Entwürfe
SAMPLES = int(os.environ.get('ICON_SAMPLES', 72))
TAU = math.tau


# ---------------------------------------------------------------- Szene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.samples = SAMPLES
    if os.environ.get('ICON_THREADS'):
        s.render.threads_mode, s.render.threads = 'FIXED', int(os.environ['ICON_THREADS'])
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 10
    s.render.resolution_x = s.render.resolution_y = SIZE
    s.render.film_transparent = True
    s.cycles.film_transparent_glass = True
    s.render.image_settings.color_mode = 'RGBA'
    s.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w')
    s.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes['Background'] if 'Background' in nt.nodes else nt.nodes.new('ShaderNodeBackground')
    # Heller Himmel oben, dunkler Boden unten: gibt Metall und Glas etwas zum Spiegeln
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = .32
    ramp.color_ramp.elements[0].color = (.045, .03, .02, 1)
    ramp.color_ramp.elements[1].position = .75
    ramp.color_ramp.elements[1].color = (.62, .68, .78, 1)
    m = nt.nodes.new('ShaderNodeMapRange')
    m.inputs['From Min'].default_value = -1
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    nt.links.new(sep.outputs['Y'], m.inputs['Value'])
    nt.links.new(m.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = .75
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    s.collection.objects.link(cam)
    s.camera = cam
    cam.data.type = 'PERSP'
    cam.data.lens = 90
    cam.location = (0, 0, 8.4)
    light('key', (-3.2, 4.2, 4.6), 430, 1.6, (1, .93, .82))
    light('fill', (4.5, -.5, 3.5), 95, 3, (.75, .85, 1))
    light('rim', (2.6, 3.4, -2.2), 260, 1.6, (1, .85, .65))


def light(name, loc, power, size, col):
    d = bpy.data.lights.new(name, 'AREA')
    d.energy, d.size, d.color = power, size, col
    o = bpy.data.objects.new(name, d)
    o.location = loc
    o.rotation_euler = (-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.collection.objects.link(o)


# ---------------------------------------------------------------- Material
def mat(name, stops, scale=6, stretch=(1, 1, 1), rough=.6, metal=0, bump=.3, bscale=None,
        detail=9, distort=0, ao=.7, **kw):
    """Farbverlauf über Rauschen, dazu Relief und dunklere Fugen (AO).
    stops: [(pos, (r,g,b)), …] in linearem RGB. kw: weitere Principled-Eingänge."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    p = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None) or N.new('ShaderNodeBsdfPrincipled')
    tc = N.new('ShaderNodeTexCoord')
    mp = N.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = stretch
    L.new(tc.outputs['Object'], mp.inputs[0])

    def nz(sc, det):
        n = N.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = sc
        n.inputs['Detail'].default_value = det
        n.inputs['Roughness'].default_value = .62
        n.inputs['Distortion'].default_value = distort
        L.new(mp.outputs[0], n.inputs['Vector'])
        return n.outputs[0]
    f = nz(scale, detail)
    r = N.new('ShaderNodeValToRGB')
    cr = r.color_ramp
    while len(cr.elements) < len(stops):
        cr.elements.new(.5)
    for e, (pos, c) in zip(cr.elements, stops):
        e.position, e.color = pos, (*c, 1)
    L.new(f, r.inputs[0])
    col = r.outputs[0]
    if ao:
        a = N.new('ShaderNodeAmbientOcclusion')
        a.inputs['Distance'].default_value = .28
        a.samples = 8
        mr = N.new('ShaderNodeMapRange')
        mr.inputs['To Min'].default_value = 1 - ao
        L.new(a.outputs['AO'], mr.inputs[0])
        mul = N.new('ShaderNodeVectorMath')
        mul.operation = 'SCALE'
        L.new(col, mul.inputs[0])
        L.new(mr.outputs[0], mul.inputs['Scale'])
        col = mul.outputs[0]
    L.new(col, p.inputs['Base Color'])
    p.inputs['Metallic'].default_value = metal
    rr = N.new('ShaderNodeMapRange')
    rr.inputs['To Min'].default_value = min(1, rough * 1.35)
    rr.inputs['To Max'].default_value = rough * .65
    L.new(f, rr.inputs[0])
    L.new(rr.outputs[0], p.inputs['Roughness'])
    if bump:
        b = N.new('ShaderNodeBump')
        b.inputs['Strength'].default_value = bump
        b.inputs['Distance'].default_value = .06
        L.new(nz(bscale or scale * 2.5, 12), b.inputs['Height'])
        L.new(b.outputs[0], p.inputs['Normal'])
    for k, v in kw.items():
        p.inputs[k.replace('_', ' ')].default_value = v
    m['p'] = p.name
    return m


def attr_mix(m, attr, color, rough=None, metal=None):
    """Mischt an Stellen mit Vertex-Wert `attr` eine zweite Farbe ein."""
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    p = N[m['p']]
    a = N.new('ShaderNodeAttribute')
    a.attribute_name = attr
    mx = N.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    old = p.inputs['Base Color'].links[0].from_socket
    L.new(a.outputs['Fac'], mx.inputs[0])
    L.new(old, mx.inputs[6])
    if isinstance(color, tuple):
        mx.inputs[7].default_value = (*color, 1)
    else:
        L.new(color, mx.inputs[7])
    L.new(mx.outputs[2], p.inputs['Base Color'])
    for key, v in (('Roughness', rough), ('Metallic', metal)):
        if v is None:
            continue
        mf = N.new('ShaderNodeMix')
        inp = p.inputs[key]
        if inp.links:
            L.new(inp.links[0].from_socket, mf.inputs[2])
        else:
            mf.inputs[2].default_value = inp.default_value
        mf.inputs[3].default_value = v
        L.new(a.outputs['Fac'], mf.inputs[0])
        L.new(mf.outputs[0], inp)


def steel(name='stahl', dark=.0):
    k = 1 - dark
    return mat(name, [(.3, (.44 * k, .455 * k, .48 * k)), (.55, (.74 * k, .76 * k, .79 * k)), (.8, (.92 * k, .94 * k, .97 * k))],
               scale=5, rough=.36, metal=.82, bump=.12, bscale=22, ao=.4)


def wood(name='holz', tint=(1, 1, 1), along=1):
    st = [7, 7, 7]
    st[along] = .8
    t = lambda *c: tuple(a * b for a, b in zip(c, tint))
    return mat(name, [(.3, t(.10, .042, .016)), (.52, t(.27, .125, .05)), (.75, t(.42, .22, .10))],
               scale=2.4, stretch=st, rough=.62, bump=.45, distort=.6)


def leather(name, base, rough=.55):
    d = lambda k: tuple(min(1, c * k) for c in base)
    return mat(name, [(.28, d(.45)), (.5, d(1)), (.74, d(1.7))], scale=3.2, rough=rough, bump=.35, bscale=26)


BRASS = lambda: mat('messing', [(.3, (.32, .16, .035)), (.55, (.72, .43, .12)), (.8, (.95, .66, .26))], scale=6, rough=.32, metal=1, bump=.12)
TWINE = lambda: mat('schnur', [(.3, (.24, .15, .07)), (.6, (.55, .39, .2)), (.8, (.72, .56, .33))], scale=30, rough=.9, bump=.6)


# ---------------------------------------------------------------- Geometrie
def obj(name, verts, faces, m, smooth=True, attrs=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    if smooth:
        me.shade_smooth()
    for k, v in (attrs or {}).items():
        a = me.attributes.new(k, 'FLOAT', 'POINT')
        a.data.foreach_set('value', np.asarray(v, dtype=np.float32))
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if m:
        me.materials.append(m)
    return o


def grid(name, fn, nu, nv, m, wrapu=False, wrapv=False, attrs=(), smooth=True):
    """Fläche aus fn(u,v) → (x,y,z[, attr…]) mit u,v in 0..1"""
    vs, at = [], [[] for _ in attrs]
    for i in range(nu):
        u = i / (nu if wrapu else nu - 1)
        for j in range(nv):
            r = fn(u, j / (nv if wrapv else nv - 1))
            vs.append(r[:3])
            for k, a in enumerate(r[3:]):
                at[k].append(a)
    fs = []
    for i in range(nu if wrapu else nu - 1):
        for j in range(nv if wrapv else nv - 1):
            a, b = i * nv + j, ((i + 1) % nu) * nv + j
            c, d = ((i + 1) % nu) * nv + (j + 1) % nv, i * nv + (j + 1) % nv
            fs.append((a, b, c, d))
    return obj(name, vs, fs, m, smooth, dict(zip(attrs, at)))


def lathe(name, prof, m, seg=96, sub=1):
    """Drehkörper um Y. prof: [(radius, y), …]"""
    o = grid(name, lambda u, v: (lambda p: (p[0] * math.cos(u * TAU), p[1], -p[0] * math.sin(u * TAU)))(prof[round(v * (len(prof) - 1))]),
             seg, len(prof), m, wrapu=True)
    return smooth_mod(o, sub)


def smooth_mod(o, sub=1, bevel=0):
    if bevel:
        b = o.modifiers.new('b', 'BEVEL')
        b.width, b.segments, b.limit_method = bevel, 3, 'ANGLE'
    if sub:
        s = o.modifiers.new('s', 'SUBSURF')
        s.levels = s.render_levels = sub
    return o


def tube(name, pts, rad, m, seg=14, caps=True, res=8):
    """Rohr entlang einer glatten Linie; rad: Zahl oder Liste je Punkt."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = 1
    cu.bevel_resolution = seg // 4
    cu.resolution_u = res
    cu.use_fill_caps = caps
    sp = cu.splines.new('NURBS')
    sp.points.add(len(pts) - 1)
    sp.order_u, sp.use_endpoint_u = min(4, len(pts)), True
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
        sp.points[i].radius = rad[i] if isinstance(rad, (list, tuple)) else rad
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    cu.materials.append(m)
    return o


def box(name, c, s, m, bevel=.03, rot=(0, 0, 0)):
    x, y, z = (k / 2 for k in s)
    vs = [(a * x, b * y, d * z) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = obj(name, vs, fs, m)
    o.location, o.rotation_euler = c, rot
    return smooth_mod(o, 0, bevel)


def group(objs, loc=(0, 0, 0), rot=(0, 0, 0), scale=1):
    e = bpy.data.objects.new('grp', None)
    bpy.context.scene.collection.objects.link(e)
    for o in objs:
        if o.parent is None:
            o.parent = e
    e.location, e.rotation_euler, e.scale = loc, [math.radians(a) for a in rot], (scale,) * 3
    return e


def fb(x, y=0, z=0, s=1, o=5):
    return noise.fractal(Vector((x * s, y * s, z * s)), 1, 2, o)


# ---------------------------------------------------------------- Icons
def sword(rust):
    """Einfaches Langschwert, Spitze oben rechts (so hält es auch die Ego-Ansicht im Spiel)."""
    m = steel('klinge')
    if rust:
        m = mat('rost', [(.30, (.09, .033, .014)), (.43, (.36, .125, .038)), (.52, (.46, .27, .16)), (.62, (.55, .53, .50))],
                scale=4.5, rough=.62, metal=.65, bump=.9, bscale=14)
    L, W = 2.1, .25

    def blade(u, v):
        # u: um den Querschnitt, v: von Parier zur Spitze
        y = v * L
        t = max(0, (y - L * .8) / (L * .2))
        w = W * (1 - .22 * v) * math.sqrt(max(0, 1 - t ** 1.6))
        a = u * TAU
        cx, cz = math.cos(a), math.sin(a)
        x = cx * w
        prof = 1 - abs(cx)
        z = math.copysign(.075 * prof ** .9, cz) * (1 if t < 1 else 0) * (1 - t * .7)
        if abs(x) < .07 and v < .62:
            z *= .62  # Hohlkehle
        if rust and abs(cx) > .85:
            x *= 1 - max(0, fb(y, cx, 3, 3.2)) * .32  # Scharten
        return x, y, z
    ob = [grid('klinge', blade, 48, 110, m, wrapu=True, smooth=True)]
    ob[0].modifiers.new('e', 'EDGE_SPLIT').split_angle = math.radians(28)
    g = steel('parier', .6) if rust else BRASS()
    ob.append(smooth_mod(box('p', (0, -.03, 0), (.3, .16, .24), g, .03), 0))
    for s in (-1, 1):
        ob.append(tube('q', [(s * .08, -.03, 0), (s * .3, -.03, 0), (s * .47, .0, 0), (s * .6, .07, 0)], [.075, .07, .072, .098], g))
    gl = leather('griff', (.12, .05, .022) if rust else (.17, .055, .025))

    def grip(u, v):
        y = -.1 - v * .62
        r = .088 + .012 * math.sin(v * math.pi) + .013 * abs(math.sin((v * 8 + u) * math.pi))
        return r * math.cos(u * TAU), y, .85 * r * math.sin(u * TAU)
    ob.append(grid('griff', grip, 40, 120, gl, wrapu=True))
    k = lathe('knauf', [(.001, -.17), (.08, -.165), (.15, -.12), (.175, -.03), (.175, .03), (.15, .12), (.08, .165), (.001, .17)], g)
    k.location, k.rotation_euler, k.scale = (0, -.84, 0), (math.pi / 2, 0, 0), (1, .55, 1)
    ob.append(k)
    group(ob, (-.45, -.45, 0), (0, 24, -45), .92)


def potion():
    """Bauchige Glasflasche mit Heiltrank, Korken und Schnur."""
    liq = mat('trank', [(.3, (.30, .001, .004)), (.7, (.62, .004, .008))], scale=2, rough=.12, bump=0, ao=0,
              Coat_Weight=1, Coat_Roughness=.03, Emission_Color=(.8, .004, .008, 1), Emission_Strength=.16)
    glass = mat('glas', [(0, (.86, .95, .95)), (1, (.9, .98, .98))], rough=.03, bump=0, ao=0, Transmission_Weight=1, IOR=1.3)
    body = [(.001, -1.02), (.3, -1.02), (.48, -.99), (.66, -.84), (.78, -.58), (.8, -.3), (.74, -.02), (.58, .24), (.38, .42), (.255, .54),
            (.225, .68), (.225, .92)]
    # Flüssigkeit liegt knapp innen und endet mit einem Spiegel
    inner = [(max(.001, r - .055), y + (.05 if y < -.9 else 0)) for r, y in body if y < .0] + [(.64, .06), (.6, .075), (.001, .075)]
    ob = [lathe('trank', inner, liq)]
    wall = body + [(.18, .92), (.18, .66), (.21, .52), (.34, .39), (.54, .2), (.7, -.03), (.755, -.3), (.735, -.56), (.63, -.8), (.46, -.94), (.3, -.965), (.001, -.965)]
    ob.append(lathe('glas', wall, glass))
    ob.append(lathe('lippe', [(.2, .84), (.29, .85), (.325, .9), (.29, .96), (.2, .97)], glass))
    cork = mat('kork', [(.35, (.12, .055, .022)), (.5, (.5, .3, .15)), (.75, (.68, .46, .27))], scale=9, rough=.9, bump=.6)
    ob.append(smooth_mod(lathe('kork', [(.001, .7), (.17, .7), (.185, .95), (.235, 1.0), (.25, 1.24), (.22, 1.29), (.001, 1.295)], cork, sub=0), 0, .02))
    tw = TWINE()
    for i in range(4):
        y = .55 + i * .052
        ob.append(tube('s', [(.27 * math.cos(a / 16 * TAU), y + .012 * math.sin(a), .27 * math.sin(a / 16 * TAU)) for a in range(18)], .03, tw))
    ob.append(tube('e1', [(.1, .62, .26), (.2, .5, .38), (.26, .3, .52), (.24, .12, .66)], .024, tw))
    ob.append(tube('e2', [(.05, .62, .27), (.03, .48, .42), (.08, .34, .56)], .024, tw))
    group(ob, (0, -.12, 0), (16, 0, -9), 1.0)


def bread():
    """Rustikaler Laib mit drei Schnitten."""
    m = mat('kruste', [(.25, (.17, .055, .014)), (.48, (.42, .165, .045)), (.72, (.62, .30, .10))], scale=2.6, rough=.62, bump=.4, bscale=20, ao=.75)
    attr_mix(m, 'krume', (.86, .62, .33), .85)
    attr_mix(m, 'rand', (.09, .026, .008))
    cuts = (-.62, 0, .62)

    def f(u, v):
        a, b = u * TAU, (v - .5) * math.pi
        ca = math.copysign(abs(math.cos(b)) ** .82, 1)
        x = 1.32 * math.sin(b)
        y, z = .66 * ca * math.cos(a), .56 * ca * math.sin(a)
        n = fb(x, y, z, 1.5) * .055 + fb(x, y, z, 7) * .012
        kr = rd = 0
        h = 0
        if z > 0:
            for c in cuts:
                d = (x - c - y * .55 + fb(x, y, 5, 3) * .03) / .15   # Abstand quer zum Schnitt
                e = max(0, 1 - (abs(y) / (.52 * max(.25, ca))) ** 4)
                g = math.exp(-d * d * 1.6) * e
                h += -.13 * g + .075 * math.exp(-((abs(d) - 1.45) / .5) ** 2) * e
                kr = max(kr, min(1, max(0, (g - .3) * 2.4)))
                rd = max(rd, math.exp(-((abs(d) - 1.3) / .3) ** 2) * e * .75)
        k = 1 + n + h
        return x * (1 + n), y * k, z * k, kr * (.75 + .5 * fb(x, y, 1, 9)), rd * (1 - kr)
    o = grid('brot', f, 220, 260, m, wrapu=True, attrs=('krume', 'rand'))
    group([o], (0, 0, 0), (-28, 8, 24), .98)


def log(m_bark, m_end, L, R, seed, twig=False):
    def f(u, v):
        a = u * TAU
        y = (v - .5) * L
        q = Vector((math.cos(a) * 1.9 + seed, y * .55, math.sin(a) * 1.9))
        ridge = 1 - abs(noise.fractal(q * 2.1, 1, 2, 5)) * 2.1   # längs gerissene Borke
        r = R * (1 + .05 * noise.noise(q * .7)) + .062 * max(-1, ridge) - .04
        return r * math.cos(a), y, r * math.sin(a), max(0, min(1, .95 - ridge * 1.25))
    o = [grid('borke', f, 150, 150, m_bark, wrapu=True, attrs=('riss',))]
    for s in (-1, 1):
        def e(u, v, s=s):
            x, y, z, _ = f(u, 0 if s < 0 else 1)
            return x * v, y + s * (.012 - .02 * v), z * v, math.hypot(x, z) * v / R + .055 * noise.noise(Vector((x * v * 3, z * v * 3, seed))) + .012 * noise.noise(Vector((x * v * 14, z * v * 14, seed)))
        o.append(grid('schnitt', e, 100, 30, m_end, wrapu=True, attrs=('ring',)))
    return o


def logs():
    bark = mat('borke', [(.3, (.14, .070, .033)), (.52, (.33, .185, .095)), (.75, (.52, .34, .20))], scale=3, stretch=(1, .5, 1), rough=.9, bump=.7, ao=.6)
    attr_mix(bark, 'riss', (.022, .010, .005))
    end = mat('hirnholz', [(.3, (.66, .38, .16)), (.7, (.90, .62, .33))], scale=4, rough=.75, bump=.25, ao=.35)
    # Jahresringe
    nt = end.node_tree
    N, K = nt.nodes, nt.links
    p = N[end['p']]
    a = N.new('ShaderNodeAttribute')
    a.attribute_name = 'ring'
    s = N.new('ShaderNodeMath')
    s.operation = 'MULTIPLY'
    s.inputs[1].default_value = 58
    si = N.new('ShaderNodeMath')
    si.operation = 'SINE'
    r = N.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].color = (.66, .56, .46, 1)
    r.color_ramp.elements[1].color = (1, 1, 1, 1)
    r.color_ramp.elements[1].position = .6
    edge = N.new('ShaderNodeValToRGB')
    edge.color_ramp.elements[0].position, edge.color_ramp.elements[1].position = .86, .93
    edge.color_ramp.elements[0].color, edge.color_ramp.elements[1].color = (1, 1, 1, 1), (.16, .1, .07, 1)
    K.new(a.outputs['Fac'], s.inputs[0]); K.new(s.outputs[0], si.inputs[0]); K.new(si.outputs[0], r.inputs[0]); K.new(a.outputs['Fac'], edge.inputs[0])
    c = p.inputs['Base Color'].links[0].from_socket
    for e in (r, edge):
        v = N.new('ShaderNodeVectorMath')
        v.operation = 'MULTIPLY'
        K.new(c, v.inputs[0]); K.new(e.outputs[0], v.inputs[1])
        c = v.outputs[0]
    K.new(c, p.inputs['Base Color'])
    R = .43
    for i, (x, z, dy) in enumerate([(-.46, 0, 0), (.46, 0, .1), (.0, .8, -.06)]):
        g = group(log(bark, end, 2.05, R, i * 7.3), (x, dy, z), (0, i * 70, 0))
        g.parent = bpy.data.objects.get('stapel') or bpy.data.objects.new('stapel', None)
        if g.parent.name not in bpy.context.scene.collection.objects:
            bpy.context.scene.collection.objects.link(g.parent)
    st = bpy.data.objects['stapel']
    st.rotation_euler = [math.radians(a) for a in (-52, 0, 0)]
    group([st], (.02, -.2, 0), (0, 30, 24), .92)


def sticks():
    """Ein paar krumme Äste, mit Schnur zusammengebunden."""
    ms = [mat(f'ast{i}', [(.3, (.12 * k, .06 * k, .028 * k)), (.55, (.36 * k, .205 * k, .105 * k)), (.78, (.55 * k, .37 * k, .22 * k))],
              scale=4, stretch=(3, .7, 3), rough=.85, bump=.8, bscale=11) for i, k in enumerate((1, 1.45, .8, 1.2))]
    cut = mat('schnitt', [(.3, (.55, .34, .16)), (.7, (.8, .58, .34))], scale=8, rough=.8)
    ob = []
    for i, (x0, x1, z, r, sd) in enumerate([(-.42, .3, 0, .115, 1), (.36, -.36, .16, .105, 5), (.02, .06, .3, .125, 9), (-.16, .56, .1, .085, 14)]):
        pts = [(x0 + (x1 - x0) * t + .13 * noise.noise(Vector((t * 3.4, sd, 0))) * (1 if .2 < t < .95 else .3), -1.3 + 2.6 * t, z + .06 * noise.noise(Vector((t * 3, sd, 4)))) for t in [k / 9 for k in range(10)]]
        rad = [r * (1.12 - .5 * k / 9) * (1 + .16 * noise.noise(Vector((k * .9, sd, 7)))) for k in range(10)]
        ob.append(tube('ast', pts, rad, ms[i], seg=20))
        for e, q in ((0, 1), (9, 8)):
            d = (Vector(pts[e]) - Vector(pts[q])).normalized()
            c = Vector(pts[e])
            ob.append(tube('c', [tuple(c - d * .02), tuple(c + d * .012)], rad[e] * .8, cut))
        # abgebrochene Seitentriebe
        for k, s in ((6, 1), (3, -1)) if i != 2 else ((7, -1), (6, 1)):
            b = Vector(pts[k])
            ob.append(tube('trieb', [tuple(b), tuple(b + Vector((s * .12, .12, .03))), tuple(b + Vector((s * .22, .3, .05)))], [rad[k] * .7, rad[k] * .5, rad[k] * .32], ms[i]))
    tw = TWINE()
    for j in range(5):
        y = -.17 + j * .07
        ob.append(tube('s', [(.03 + .34 * math.cos(a / 16 * TAU), y + .02 * math.sin(a * 1.3 + j), .13 + .31 * math.sin(a / 16 * TAU)) for a in range(18)], .037, tw))
    ob.append(tube('e', [(.1, .0, .46), (.2, -.15, .5), (.3, -.38, .42), (.27, -.52, .36)], .033, tw))
    group(ob, (0, 0, 0), (-12, 14, -38), .98)


def resin():
    """Bernsteinfarbener Harztropfen auf einem Stück Rinde."""
    bark = mat('rinde', [(.3, (.08, .038, .018)), (.52, (.24, .125, .06)), (.76, (.42, .26, .14))], scale=3.5, stretch=(1, .5, 1), rough=.92, bump=.8)
    attr_mix(bark, 'riss', (.016, .007, .004))

    def f(u, v):
        x, y = (u - .5) * 1.75, (v - .5) * 2.5
        edge = min(1, (1 - max(abs(u - .5), abs(v - .5)) * 2) * 9)
        rd = 1 - abs(noise.fractal(Vector((x * 2.6, y * .9, 2)), 1, 2, 5)) * 2.2
        w = 1 + .16 * fb(y, u > .5, 3, 1.5)
        return x * w, y * (1 + .1 * fb(x, v > .5, 8, 2.2)), .22 * math.cos(x * 1.5) + .11 * rd - .2 * (1 - edge) - .1, max(0, min(1, .9 - rd * 1.2))
    a = grid('rinde', f, 130, 150, bark, attrs=('riss',))
    so = a.modifiers.new('d', 'SOLIDIFY')
    so.thickness, so.offset = .16, -1
    amber = mat('harz', [(.3, (.48, .085, .003)), (.55, (.85, .23, .008)), (.8, (1, .42, .035))], scale=1.6, rough=.07, bump=.04, bscale=3, ao=0,
                Coat_Weight=1, Coat_Roughness=.02, Subsurface_Weight=.55, Subsurface_Scale=.35, Subsurface_Radius=(1, .4, .08),
                Emission_Color=(1, .32, .02, 1), Emission_Strength=.16)
    mb = bpy.data.metaballs.new('harz')
    mb.resolution = mb.render_resolution = .035
    for x, y, z, r in [(.0, .3, .3, .8), (-.16, .56, .24, .62), (.2, .04, .27, .66), (.12, -.3, .22, .5), (.1, -.58, .24, .42), (.09, -.8, .27, .46), (-.24, .08, .2, .52), (-.27, -.18, .2, .36)]:
        e = mb.elements.new()
        e.co, e.radius = (x, y, z), r
    o = bpy.data.objects.new('harz', mb)
    bpy.context.scene.collection.objects.link(o)
    mb.materials.append(amber)
    group([a, o], (0, 0, 0), (-24, 16, -16), .96)


def hammer():
    """Schmiedehammer: Eisenkopf mit Bahn und Finne auf Eschenstiel."""
    iron = mat('eisen', [(.3, (.10, .10, .11)), (.52, (.27, .275, .29)), (.76, (.50, .51, .53))], scale=4, rough=.38, metal=1, bump=.3, bscale=9)
    bright = steel('bahn')
    w = wood('stiel', (1.35, 1.25, 1.1))
    ob = []

    def handle(u, v):
        y = -1.45 + v * 2.45
        r = .15 - .04 * math.sin(v * math.pi) + .035 * max(0, 1 - v * 7)
        return 1.0 * r * math.cos(u * TAU), y, .82 * r * math.sin(u * TAU)
    ob.append(grid('stiel', handle, 40, 60, w, wrapu=True))
    ob.append(lathe('ende', [(.001, -1.5), (.12, -1.49), (.185, -1.45)], w))
    ob.append(box('keil', (0, 1.0, 0), (.2, .06, .16), wood('h2', (.6, .55, .5)), .02))
    # Kopf entlang X: links Bahn (achteckig), rechts Finne (Keil)
    secs = [(-.86, .30, .30), (-.80, .335, .335), (-.56, .335, .335), (-.5, .27, .27), (-.3, .25, .27), (-.24, .30, .31), (.24, .30, .31), (.3, .26, .28), (.42, .25, .28), (.82, .075, .31), (.86, .05, .29)]
    vs, fs, n = [], [], 8
    for x, a, b in secs:
        c = .32
        for sx, sy in [(-1, -1 + c), (-1, 1 - c), (-1 + c, 1), (1 - c, 1), (1, 1 - c), (1, -1 + c), (1 - c, -1), (-1 + c, -1)]:
            vs.append((x, .74 + a * sy, b * sx))
    for i in range(len(secs) - 1):
        for j in range(n):
            fs.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    fs += [tuple(range(n)), tuple(reversed(range((len(secs) - 1) * n, len(secs) * n)))]
    h = obj('kopf', vs, fs, iron)
    smooth_mod(h, 0, .022)
    h.data.materials.append(bright)
    for f in h.data.polygons:
        if f.center.x < -.79 or f.center.x > .8:
            f.material_index = 1
    bpy.context.view_layer.update()
    ob.append(h)
    group(ob, (-.12, .06, 0), (-16, 30, -32), .98)


def scroll():
    """Pergamentrolle mit Schrift und rotem Wachssiegel."""
    pg = mat('pergament', [(.25, (.42, .25, .10)), (.5, (.74, .55, .31)), (.75, (.86, .70, .45))], scale=1.6, rough=.8, bump=.25, bscale=18, ao=.65)
    attr_mix(pg, 'tinte', (.05, .022, .01))
    attr_mix(pg, 'alt', (.20, .095, .03))
    W, H = 1.62, 1.75

    def sheet(u, v):
        x, y = (u - .5) * W, (v - .5) * H
        z = .06 * math.sin(u * 5 + 1) + .05 * math.cos(v * 4)
        rough_e = .028 * fb(v * 6, u > .5, 2, 1.3) * (1 if abs(u - .5) > .4 else 0)
        ink = 0
        row = (.5 - y / H) * 13
        if 1.8 < row < 9.6 and .13 < u < .87 - (.35 if row > 7.5 else 0) - .08 * abs(math.sin(int(row) * 5)):
            wob = noise.noise(Vector((u * 34, int(row) * 3.1, 0)))
            word = noise.noise(Vector((u * 9, int(row) * 7.7, 5)))
            ink = 1 if abs(row % 1 - .5 + wob * .2) < .13 and word > -.3 else 0
        ed = max(0, 1 - min(u, 1 - u) * 14)
        return x + math.copysign(rough_e, u - .5), y, z, ink * .85, ed * (.55 + .5 * fb(u * 5, v * 9, 0, 1))
    ob = [grid('blatt', sheet, 300, 300, pg, attrs=('tinte', 'alt'))]
    for s in (-1, 1):
        def roll(u, v, s=s):
            a = u * TAU * 2.2
            r = .1 + .105 * u
            x = (v - .5) * (W + .1) + .03 * fb(u * 3, v > .5, s, 2)
            return x, s * (H / 2 + .02) + r * math.cos(a) * s, .1 - r * math.sin(a), 0, max(0, 1 - min(v, 1 - v) * 16) * .9
        ob.append(grid('rolle', roll, 150, 60, pg, attrs=('tinte', 'alt')))
    wax = mat('wachs', [(.3, (.27, .008, .008)), (.7, (.58, .02, .016))], scale=3, rough=.28, bump=.15, Coat_Weight=.4, Subsurface_Weight=.15)

    def seal(u, v):
        a = u * TAU
        R = .29 * (1 + .1 * math.sin(a * 5 + 1) + .06 * math.sin(a * 3))
        r = v * R
        z = .1 * (1 - max(0, (v - .82) / .18) ** 2) - (.045 if v < .66 else 0)
        st = .2 * (.62 + .38 * math.cos(a * 5))     # eingeprägter Stern
        return r * math.cos(a), r * math.sin(a), z + (.035 if r < st * .85 else 0)
    k = grid('siegel', seal, 120, 40, wax, wrapu=True)
    k.location = (.42, -.52, .06)
    ob.append(k)
    group(ob, (0, 0, 0), (-20, 16, -10), .97)


def backpack():
    """Lederner Rucksack mit Klappe, Schnallen und Deckenrolle."""
    lt = leather('leder', (.25, .105, .04))
    dk = leather('riemen', (.10, .04, .018))
    br = BRASS()
    wool = mat('decke', [(.3, (.10, .13, .07)), (.55, (.2, .235, .125)), (.75, (.3, .33, .19))], scale=5, rough=.95, bump=.7, bscale=40)

    def se(a, n):  # Superellipse
        c, s = math.cos(a), math.sin(a)
        return math.copysign(abs(c) ** (2 / n), c), math.copysign(abs(s) ** (2 / n), s)

    def body(u, v):
        cx, cz = se(u * TAU, 3.2)
        b = (v - .5) * math.pi
        k = math.cos(b) ** .32 if abs(b) < 1.5707 else 0
        y = -.27 + .82 * math.sin(b)
        bulge = 1 + .1 * (.5 - v) + .035 * fb(cx, y * 1.4, cz, 1.6)
        return .76 * cx * k * bulge, y, .44 * cz * k * bulge
    ob = [grid('sack', body, 120, 90, lt, wrapu=True)]

    def flap(u, v):
        x = (u - .5) * 1.52
        lo = .64 - .16 * abs(u - .5) ** 2 * 4      # unten geschwungen
        t = v
        a = min(1, t / .42) * math.pi / 2
        z = -.1 + .62 * math.sin(a) + .02 * fb(x, t, 1, 2)
        y = .3 + .3 * math.cos(a) - max(0, t - .42) / .58 * lo
        z -= .1 * (abs(u - .5) * 2) ** 5
        return x * (1 - .04 * t), y, z
    fl = grid('klappe', flap, 60, 60, leather('klappe', (.33, .145, .055)))
    s = fl.modifiers.new('d', 'SOLIDIFY')
    s.thickness = .05
    ob.append(fl)
    ob.append(tube('naht', [(flap(u, .955)[0] * .95, flap(u, .955)[1] + .02, flap(u, .955)[2] + .03) for u in [i / 14 for i in range(15)]], .014, TWINE()))
    for x in (-.36, .36):
        ob.append(box('riemen', (x, -.17, .565), (.15, .8, .045), dk, .015))
        ob.append(box('riemen2', (x, -.72, .47), (.15, .42, .045), dk, .015, (.25, 0, 0)))
        for a, b, w, h in ((0, .1, .27, .045), (0, -.1, .27, .045), (-.115, 0, .045, .24), (.115, 0, .045, .24)):
            ob.append(box('schnalle', (x + a, -.42 + b, .605), (w, h, .055), br, .015))
        ob.append(box('dorn', (x, -.4, .63), (.03, .2, .03), br, .01))
    # Seitentasche und Träger
    for sx in (-1, 1):
        ob.append(smooth_mod(box('tasche', (sx * .82, -.52, .0), (.26, .52, .5), lt, .1), 0))
        ob.append(tube('traeger', [(sx * .5, .4, -.36), (sx * .95, .1, -.6), (sx * 1.0, -.5, -.6), (sx * .6, -.9, -.4)], .055, dk))

    def roll(u, v):
        x = (v - .5) * 1.95
        r = .25 * (1 + .04 * fb(x, u * 4, 0, 2)) - .035 * sum(math.exp(-((x - c) / .07) ** 2) for c in (-.45, .45))
        return x, .77 + r * math.cos(u * TAU), .1 + r * math.sin(u * TAU)
    ob.append(grid('decke', roll, 60, 110, wool, wrapu=True))
    for sx in (-1, 1):
        def cap(u, v, sx=sx):  # aufgerollte Enden
            a = u * TAU * 3
            r = .235 * u
            return sx * (.975 + .03 * (v - .5) - .02 * math.cos(u * 40)), .77 + r * math.cos(a), .1 + r * math.sin(a)
        ob.append(tube('spirale', [(sx * .975, .77 + .23 * t * math.cos(t * TAU * 2.6), .1 + .23 * t * math.sin(t * TAU * 2.6)) for t in [i / 40 for i in range(41)]], .036, wool))
        ob.append(tube('gurt', [(sx * .45, .77 + .235 * math.cos(a / 14 * TAU), .1 + .235 * math.sin(a / 14 * TAU)) for a in range(16)], .045, dk))
    group(ob, (0, .03, 0), (16, -24, 0), .96)


# ---------------------------------------------------------------- Etappe 2: Menüs, Werte, Munition, Tränke
def prism(name, pts, depth, m, bevel=.03):
    """Umriss (gegen den Uhrzeigersinn) in Z ausgezogen und mittig auf z=0"""
    n, h = len(pts), depth / 2
    vs = [(x, y, -h) for x, y in pts] + [(x, y, h) for x, y in pts]
    fs = [tuple(reversed(range(n))), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    return smooth_mod(obj(name, vs, fs, m), 0, bevel)


def ring(name, r, thick, m, loc=(0, 0, 0), flat=1, arc=1, start=0, n=40):
    k = round(n * arc)
    o = tube(name, [(r * math.cos(start + i / n * TAU), r * math.sin(start + i / n * TAU), 0) for i in range(k + (3 if arc == 1 else 1))], thick, m)
    o.location, o.scale = loc, (1, 1, flat)
    return o


def turned(o, loc=(0, 0, 0)):
    """Drehkörper von der Y- auf die Z-Achse kippen (Münzen, Scheiben)"""
    o.rotation_euler, o.location = (math.pi / 2, 0, 0), loc
    return o


def gold(name='gold'):
    return mat(name, [(.3, (.55, .27, .05)), (.55, (.92, .56, .14)), (.8, (1, .76, .32))], scale=5, rough=.3, metal=.9, bump=.15, bscale=18)


def crossed():
    before = set(bpy.data.objects)
    sword(False)
    g1 = [o for o in bpy.data.objects if o not in before and o.type == 'EMPTY'][0]
    before = set(bpy.data.objects)
    sword(False)
    g2 = [o for o in bpy.data.objects if o not in before and o.type == 'EMPTY'][0]
    c = math.radians(45)
    g1.rotation_euler, g1.location = (0, math.radians(14), -c), (-.42, -.42, .16)
    g2.rotation_euler, g2.location = (0, math.radians(-14), c), (.42, -.42, -.16)


def shield():
    """Holzschild mit Eisenrand, Buckel und blauem Anstrich."""
    paint = mat('farbe', [(.36, (.035, .06, .13)), (.5, (.055, .12, .30)), (.72, (.10, .20, .44))], scale=3, stretch=(6, .8, 1), rough=.55, bump=.5)
    attr_mix(paint, 'holz', (.30, .16, .07), .8)
    iron = steel('rand', .3)

    def half(y):   # halbe Breite in Höhe y (oben 1.15, Spitze -1.4)
        return .98 if y > .1 else .98 * math.sqrt(max(0, 1 - ((.1 - y) / 1.5) ** 1.9))

    def f(u, v):
        y = 1.12 - 2.52 * v
        x = (2 * u - 1) * half(y)
        gap = min(abs((x + 5) % .39 - .195), 1)
        plank = max(0, 1 - abs(gap - .195) * 60)
        w = max(0, fb(x * 3, y * .8, 4, 2.2) * 2.2 - .55)
        return x, y, .34 * (1 - x * x) - .06 * y * y - .035 * plank, min(1, w + plank * .5)
    a = grid('brett', f, 120, 140, paint, attrs=('holz',))
    a.modifiers.new('d', 'SOLIDIFY').thickness = .09
    a.location = (0, 0, -.09)
    ob = [a]
    edge = [f(0, v) for v in np.linspace(0, .995, 30)] + [f(1, v) for v in np.linspace(.995, 0, 30)] + [f(u, 0) for u in np.linspace(1, 0, 14)]
    ob.append(tube('rand', [p[:3] for p in edge], .075, iron))
    for p in edge[2::5]:
        ob.append(lathe('niete', [(.001, 0), (.05, 0), (.045, .03), (.001, .045)], iron, 16))
        ob[-1].rotation_euler, ob[-1].location = (math.pi / 2, 0, 0), (p[0] * .985, p[1] * .985, p[2] + .06)
    br = gold()
    ob.append(tube('kreuz1', [f(.5, v)[:3] for v in np.linspace(.04, .95, 12)], .06, br))
    ob.append(tube('kreuz2', [f(u, .36)[:3] for u in np.linspace(.04, .96, 12)], .06, br))
    ob.append(turned(lathe('buckel', [(.44, -.02), (.43, .04), (.34, .06), (.31, .12), (.22, .25), (.1, .31), (.001, .32)], iron), (0, .22, .33)))
    group(ob, (0, .1, 0), (-14, -24, 3), .95)


def arrow_parts(L, fletch, fat=1.0):
    w = wood('schaft', (1.5, 1.4, 1.25))
    st = steel('spitze')
    ob = [tube('schaft', [(0, -L / 2, 0), (0, 0, 0), (0, L / 2, 0)], .042 * fat, w)]
    k = L / 2
    ob.append(obj('spitze', [(0, k + .42, 0), (.15 * fat, k + .02, 0), (0, k + .1, .05 * fat), (-.15 * fat, k + .02, 0), (0, k + .1, -.05 * fat)],
                  [(0, 2, 1), (0, 3, 2), (0, 1, 4), (0, 4, 3), (1, 2, 4), (2, 3, 4)], st, smooth=False))
    ob.append(tube('wicklung', [(.05 * fat * math.cos(a), k - .1 + a * .006, .05 * fat * math.sin(a)) for a in np.linspace(0, 30, 90)], .012, TWINE()))
    fm = mat('feder', [(.35, (.45, .40, .33)), (.5, (.85, .80, .70)), (.7, (.95, .92, .86))], scale=3, stretch=(1, 9, 1), rough=.8, bump=.5)
    fr = mat('feder2', [(.35, (.32, .03, .02)), (.6, (.62, .06, .04))], scale=3, stretch=(1, 9, 1), rough=.8, bump=.5)
    for i in range(3 if fletch else 2):
        a = i * TAU / 3 + .5 if fletch else i * math.pi + .25
        h = .19 if fletch else .1

        def vane(u, v, a=a, h=h):
            e = h * math.sin(min(1, v * 1.5) * math.pi / 2) * (1 if v < .85 else (1 - v) / .15) * (1 + .05 * math.sin(v * 60))
            r = .03 + u * e
            return r * math.cos(a), -L / 2 + .08 + .62 * (1 - v) - u * .1, r * math.sin(a)
        ob.append(grid('fahne', vane, 6, 40, fr if i == 0 and fletch else fm))
    return ob


def ammo(bolt):
    for i, (x, r, z) in enumerate([(-.42, 13, 0), (0, 0, .16), (.42, -13, .02)]):
        L = 1.35 if bolt else 1.95
        g = group(arrow_parts(L, not bolt, 1.55 if bolt else 1.15), (x * (.9 if bolt else 1), 0, z), (0, i * 25, -r))
        g.parent = bpy.data.objects.get('buendel') or bpy.data.objects.new('buendel', None)
        if i == 0:
            bpy.context.scene.collection.objects.link(g.parent)
    b = bpy.data.objects['buendel']
    b.rotation_euler, b.scale = (0, 0, math.radians(-38)), (1.0,) * 3


def bow():
    w = wood('bogenholz', (1.35, 1.1, .9))
    ob, pts, rad = [], [], []
    for i in range(25):
        t = i / 12 - 1
        pts.append((.62 - .95 * t * t + .42 * max(0, abs(t) - .74) * 2.2, 1.42 * t, 0))
        rad.append(.095 - .05 * abs(t) + (.012 if abs(t) < .16 else 0))
    ob.append(tube('bogen', pts, rad, w))
    ob.append(tube('griff', [p for p in pts[10:15]], .115, leather('griffleder', (.2, .075, .03))))
    e = pts[1], pts[-2]
    ob.append(tube('sehne', [e[0], (e[0][0], 0, 0), e[1]], .017, mat('sehne', [(0, (.8, .74, .6)), (1, (.95, .9, .78))], rough=.8)))
    for p in (pts[2], pts[-3]):
        ob.append(ring('wicklung', .06, .022, TWINE(), p))
        ob[-1].rotation_euler = (math.pi / 2, 0, 0)
    a = group(arrow_parts(1.75, True, 1.2), (.3, 0, .1), (0, 0, -90))
    a.parent = group(ob, (-.05, .05, 0), (10, 12, 38), 1.0)


def heart():
    """Geschliffener Rubin in Herzform mit Goldfassung."""
    ruby = mat('rubin', [(.3, (.34, .002, .006)), (.7, (.72, .008, .016))], scale=1.6, rough=.08, bump=0, ao=0, Coat_Weight=1, Coat_Roughness=.02,
               Emission_Color=(.9, .005, .012, 1), Emission_Strength=.13)

    def out(a):
        x = .98 * math.sin(a) ** 3
        y = (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16.5
        return x, y + .12
    pts = [out(-i / 72 * TAU) for i in range(72)]

    def f(u, v):
        x, y = out(u * TAU)
        return x * v, (y - .1) * v + .1, .5 * math.sqrt(max(0, 1 - v ** 2.3))
    o = grid('stein', f, 160, 40, ruby, wrapu=True)
    group([o, tube('fassung', [(x * 1.02, (y - .1) * 1.02 + .1, 0) for x, y in pts + pts[:3]], .085, gold())], (0, 0, 0), (-10, -18, 0), 1.05)


def star():
    """Goldener Stern als Abzeichen."""
    g = gold()
    n, vs = 5, []
    for i in range(2 * n):
        a, r = math.pi / 2 + i * math.pi / n, (.56 if i % 2 else 1.28)
        vs.append((r * math.cos(a), r * math.sin(a), 0))
    fs = [(i, (i + 1) % 10, 10) for i in range(10)] + [((i + 1) % 10, i, 11) for i in range(10)]
    o = obj('stern', vs + [(0, 0, .42), (0, 0, -.3)], fs, g, smooth=False)
    smooth_mod(o, 0, .03)
    group([o], (0, -.06, 0), (-14, -20, 6), 1.05)


def coin_geo(m, seed=0):
    prof = [(.001, .085), (.6, .085), (.66, .1), (.68, .135), (.76, .135), (.8, .1), (.8, -.1), (.74, -.135), (.001, -.1)]
    o = lathe('muenze', prof, m, 72, 0)
    cr = prism('praegung', [(-.4, -.27), (.4, -.27), (.47, .25), (.21, .02), (0, .36), (-.21, .02), (-.47, .25)], .08, m, .02)
    cr.location = (0, 0, .1)
    pearls = [lathe('perle', [(.001, -.035), (.035, 0), (.001, .035)], m, 10) for _ in range(24)]
    for i, p in enumerate(pearls):
        p.location = (.6 * math.cos(i / 24 * TAU), .6 * math.sin(i / 24 * TAU), .09)
    return [turned(o), cr] + pearls


def coin():
    group(coin_geo(gold()), (0, 0, 0), (-20, 24, -8), 1.45)


def pouch():
    """Lederner Geldbeutel mit Münzen davor."""
    lt = leather('beutel', (.30, .14, .055))

    def f(u, v):
        a, y = u * TAU, -1.0 + 1.95 * v
        r = .86 * math.sin(min(1, (v + .04) / .5) * math.pi / 2) ** .6 if v < .4 else .86 - .6 * math.sin(min(1, (v - .4) / .36) * math.pi / 2) ** 2
        if v > .76:
            r = .26 + (v - .76) * 1.35
        k = max(0, v - .35) * 1.25
        r *= 1 + .13 * k * math.sin(a * 11 + 2 * fb(y, u > .5, 1)) + .05 * fb(math.cos(a), y, math.sin(a), 1.3)
        return r * math.cos(a), y, r * math.sin(a) * .85
    ob = [grid('sack', f, 160, 90, lt, wrapu=True)]
    tw = TWINE()
    for i in range(2):
        ob.append(tube('schnur', [(.31 * math.cos(a / 16 * TAU), .5 + i * .07, .27 * math.sin(a / 16 * TAU)) for a in range(18)], .042, tw))
    ob.append(tube('ende', [(.1, .52, .28), (.25, .35, .5), (.36, .08, .68), (.33, -.1, .8)], .035, tw))
    b = group(ob, (-.12, .12, 0), (14, 0, 0), 1.0)
    g = gold()
    for p, r in (((.62, -.86, .75), (-22, 26, 10)), ((.02, -1.0, .95), (-50, -8, 0))):
        group(coin_geo(g), p, r, .5)


def book():
    lt = leather('einband', (.24, .045, .025))
    br = BRASS()
    pg = mat('seiten', [(.35, (.45, .33, .18)), (.6, (.85, .72, .50))], scale=2, stretch=(.6, .6, 45), rough=.9, bump=.5)
    ob = [box('deckel', (0, 0, .25), (1.62, 2.1, .08), lt, .03), box('deckel2', (0, 0, -.25), (1.62, 2.1, .08), lt, .03),
          box('seiten', (.0, 0, 0), (1.5, 1.98, .44), pg, .02)]
    ob.append(tube('ruecken', [(-.8, -1.04, 0), (-.8, 0, 0), (-.8, 1.04, 0)], .29, lt))
    ob[-1].scale = (.5, 1, 1)
    ob[-1].location = (-.4, 0, 0)
    for y in (-.62, 0, .62):
        ob.append(ring('bund', .3, .035, lt, (-.8, y, 0)))
        ob[-1].rotation_euler, ob[-1].scale = (math.pi / 2, 0, 0), (.52, 1, 1)
    for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        c = prism('ecke', [(0, 0), (-.42, 0), (-.3, -.12), (-.12, -.3), (0, -.42)], .07, br, .015)
        c.scale = (sx, sy, 1)
        c.location = (.82 * sx if sx > 0 else -.7, 1.06 * sy, .28)
        ob.append(c)
    ob.append(turned(lathe('medaillon', [(.3, 0), (.3, .04), (.25, .06), (.22, .03), (.001, .03)], br), (.05, 0, .28)))
    ob.append(turned(lathe('stein', [(.15, .02), (.12, .08), (.001, .12)], mat('smaragd', [(0, (.01, .16, .06)), (1, (.02, .34, .13))], rough=.1, bump=0, ao=0, Coat_Weight=1)), (.05, 0, .29)))
    for y in (-.45, .45):
        ob.append(box('schliesse', (.78, y, 0), (.14, .17, .62), br, .02))
    group(ob, (.05, 0, 0), (-24, 28, -10), 1.0)


def treasure_map():
    pg = mat('karte', [(.25, (.40, .23, .09)), (.5, (.74, .54, .29)), (.75, (.88, .70, .44))], scale=1.5, rough=.85, bump=.3, bscale=16, ao=.6)
    attr_mix(pg, 'gruen', (.24, .27, .09))
    attr_mix(pg, 'wasser', (.12, .27, .33))
    attr_mix(pg, 'tinte', (.07, .03, .012))
    attr_mix(pg, 'rot', (.55, .02, .012))
    path = [(-.85, -.5), (-.5, -.28), (-.3, -.45), (.0, -.12), (.3, -.1), (.42, .2)]

    def f(u, v):
        x, y = (u - .5) * 2.35, (v - .5) * 1.8
        s = u * 4 % 2
        z = (.22 * (s if s < 1 else 2 - s)) + .02 * fb(x, y, 0, 2)
        ex = .035 * fb(y * 3, u > .5, 0, 2) if abs(u - .5) > .47 else 0
        ey = .035 * fb(x * 3, v > .5, 3, 2) if abs(v - .5) > .47 else 0
        river = abs(y - .38 * math.sin(x * 2.6 + .6) - .25)
        w = 1 if river < .055 else 0
        ink = 1 if .055 <= river < .078 else 0
        fr = max(abs(x) / 1.05, abs(y) / .78)
        ink = max(ink, 1 if .96 < fr < .99 else 0)
        for mx, my in ((-.75, .5), (-.5, .58), (.72, -.45), (.9, -.38)):   # Berge
            d = abs(x - mx)
            if abs((my + .13 - d * 1.5) - y) < .022 and y > my - .1:
                ink = 1
        dash = 0
        L = 0
        for (ax, ay), (bx, by) in zip(path, path[1:]):
            dx, dy = bx - ax, by - ay
            ll = math.hypot(dx, dy)
            t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / ll ** 2))
            if math.hypot(x - ax - t * dx, y - ay - t * dy) < .028 and ((L + t * ll) * 7) % 1 < .6:
                dash = 1
            L += ll
        rx, ry = x - .55, y - .33
        if min(abs(rx - ry), abs(rx + ry)) < .05 and max(abs(rx), abs(ry)) < .15:
            dash = 1
        if fr > .97:
            w = dash = 0
        g = max(0, min(.55, fb(x, y, 7, 1.1) * 1.6)) if fr < .97 else 0
        return x + math.copysign(ex, x), y + math.copysign(ey, y), z, g, w * .85, ink * .85, dash
    o = grid('karte', f, 420, 330, pg, attrs=('gruen', 'wasser', 'tinte', 'rot'))
    o.modifiers.new('d', 'SOLIDIFY').thickness = .02
    group([o], (0, 0, 0), (-24, 12, 10), 1.0)


def compass():
    br = BRASS()
    face = mat('blatt', [(.3, (.70, .58, .38)), (.7, (.93, .85, .66))], scale=2, rough=.6, bump=.1, ao=.4)
    ink = mat('tinte', [(0, (.03, .018, .01)), (1, (.06, .03, .02))], rough=.7, bump=0)
    red = mat('nadelrot', [(0, (.55, .012, .008)), (1, (.72, .03, .02))], rough=.3, bump=0)
    ob = [turned(lathe('gehaeuse', [(.001, -.24), (.9, -.24), (1.05, -.16), (1.1, 0), (1.09, .14), (1.02, .2), (.93, .2), (.9, .12), (.9, .02)], br)),
          turned(lathe('blatt', [(.93, .02), (.001, .02)], face, sub=0), (0, 0, .02))]
    for i in range(32):
        a = i / 32 * TAU
        big = i % 8 == 0
        b = box('strich', (.8 * math.cos(a), .8 * math.sin(a), .05), (.17 if big else .09, .045 if big else .02, .01), ink, 0)
        b.rotation_euler = (0, 0, a)
        ob.append(b)
    for i in range(8):
        a, r = i / 8 * TAU + math.pi / 2, (.36 if i % 2 else .6)
        c = [(0, 0), (.1 * math.cos(a - .78), .1 * math.sin(a - .78)), (r * math.cos(a), r * math.sin(a)), (.1 * math.cos(a + .78), .1 * math.sin(a + .78))]
        ob.append(prism('rose', c, .012, ink if i % 2 == 0 else br, 0))
        ob[-1].location = (0, 0, .052 + .004 * (i % 2 == 0))
    st = steel('nadel')
    na = math.radians(62)
    for m, s in ((red, 1), (st, -1)):
        o = obj('nadel', [(.72 * s, 0, .15), (0, .12, .13), (0, -.12, .13), (0, 0, .2)], [(0, 1, 3), (0, 3, 2)], m, smooth=False)
        o.rotation_euler = (0, 0, na)
        ob.append(o)
    ob.append(turned(lathe('zapfen', [(.09, 0), (.08, .05), (.001, .08)], br, 24), (0, 0, .17)))
    ob.append(ring('oese', .2, .055, br, (0, 1.3, 0)))
    group(ob, (0, -.1, 0), (-24, 20, 8), .98)


def lock():
    ir = mat('schlosseisen', [(.3, (.13, .12, .115)), (.52, (.30, .29, .28)), (.76, (.52, .50, .47))], scale=4, rough=.42, metal=.9, bump=.35, bscale=10)
    br = BRASS()
    dark = mat('loch', [(0, (.004, .003, .002)), (1, (.01, .008, .006))], rough=1, bump=0, ao=0)
    body = [(-.72, -.95), (.72, -.95), (.86, -.75), (.86, .1), (.72, .28), (-.72, .28), (-.86, .1), (-.86, -.75)]
    ob = [prism('korpus', body, .56, ir, .06)]
    ob.append(tube('buegel', [(-.52, .1, 0), (-.52, .55, 0), (-.5, .98, 0), (-.25, 1.24, 0), (.25, 1.24, 0), (.5, .98, 0), (.52, .55, 0), (.52, .1, 0)], .135, steel('buegel', .15)))
    ob.append(prism('platte', [(x * .52, -.36 + y * .52) for x, y in [(-.6, -.95), (.6, -.95), (.85, 0), (.6, .8), (0, 1), (-.6, .8), (-.85, 0)]], .09, br, .02))
    ob[-1].location = (0, 0, .3)
    ob.append(turned(lathe('loch', [(.12, 0), (.12, .015), (.001, .015)], dark, 32, 0), (0, -.27, .345)))
    ob.append(prism('schlitz', [(-.05, -.62), (.05, -.62), (.035, -.3), (-.035, -.3)], .02, dark, 0))
    ob[-1].location = (0, 0, .35)
    for x in (-.68, .68):
        for y in (-.74, .06):
            ob.append(turned(lathe('niete', [(.085, 0), (.075, .05), (.001, .075)], br, 20), (x, y, .27)))
    group(ob, (0, -.12, 0), (-16, 24, 0), .98)


def key():
    br = mat('altmessing', [(.3, (.30, .15, .035)), (.55, (.70, .43, .13)), (.8, (.95, .68, .28))], scale=5, rough=.36, metal=.9, bump=.25, bscale=12)
    ob = [tube('schaft', [(0, .5, 0), (0, -.3, 0), (0, -1.25, 0)], .1, br)]
    for a in (0, 1, 2):   # Kleeblattgriff
        w = a * TAU / 3 + math.pi / 2
        ob.append(ring('griff', .27, .085, br, (.33 * math.cos(w), .92 + .33 * math.sin(w), 0)))
    for y, r in ((.46, .17), (.32, .145), (-.62, .14)):
        ob.append(lathe('ring', [(.08, y - .05), (r, y - .03), (r, y + .03), (.08, y + .05)], br, 32))
    ob.append(prism('bart', [(.05, -1.2), (.52, -1.2), (.52, -1.04), (.34, -1.04), (.34, -.95), (.52, -.95), (.52, -.74), (.05, -.74)], .12, br, .018))
    ob.append(lathe('ende', [(.001, -1.34), (.08, -1.32), (.1, -1.25)], br, 24))
    group(ob, (0, 0, 0), (-10, 26, -40), 1.05)


def crown():
    g = gold()
    ob = []

    def band(u, v):
        a = u * TAU
        k = abs((u * 8) % 1 - .5) * 2          # 1 = Zacke, 0 = Tal
        top = .12 + .72 * k ** 1.7
        y = -.62 + v * (.62 + top)
        r = .92 + .16 * (y + .62)
        return r * math.cos(a), y, r * math.sin(a)
    b = grid('reif', band, 320, 30, g, wrapu=True)
    b.modifiers.new('d', 'SOLIDIFY').thickness = .06
    ob.append(b)
    for y, r in ((-.6, .945), (-.18, 1.01)):
        o = ring('wulst', r, .05, g, (0, y, 0))
        o.rotation_euler = (math.pi / 2, 0, 0)
        ob.append(o)
    cols = [mat(n, [(0, a), (1, b)], rough=.08, bump=0, ao=0, Coat_Weight=1, Emission_Color=(*b, 1), Emission_Strength=.15)
            for n, a, b in (('rubin', (.4, .002, .01), (.75, .01, .03)), ('saphir', (.01, .05, .35), (.03, .14, .7)))]
    for i in range(8):
        a = i / 8 * TAU
        c, s = math.cos(a), math.sin(a)
        p = lathe('kugel', [(.001, -.09), (.065, -.065), (.09, 0), (.065, .065), (.001, .09)], g, 20)
        p.location = (1.17 * c, .9, 1.17 * s)
        ob.append(p)
        j = lathe('stein', [(.001, -.05), (.1, -.03), (.13, .02), (.08, .08), (.001, .09)], cols[i % 2], 24)
        a2 = a + TAU / 16 * 0
        j.location = (1.0 * math.cos(a2), -.39, 1.0 * math.sin(a2))
        j.rotation_euler = Vector((c, 0, s)).to_track_quat('Y', 'Z').to_euler()
        ob.append(j)
    group(ob, (0, -.12, 0), (22, 10, 5), .98)


def axe():
    w = wood('axtstiel', (1.35, 1.25, 1.1))
    ob = []

    def handle(u, v):
        y = -1.45 + v * 2.75
        r = .115 + .035 * max(0, 1 - v * 9)
        return .09 * math.sin(v * 5.2) + 1.25 * r * math.cos(u * TAU), y, .8 * r * math.sin(u * TAU)
    ob.append(grid('stiel', handle, 36, 80, w, wrapu=True))
    ir = mat('axteisen', [(.3, (.15, .15, .16)), (.52, (.33, .335, .35)), (.76, (.56, .57, .59))], scale=4, rough=.4, metal=.9, bump=.3, bscale=9)
    attr_mix(ir, 'schneide', (.88, .90, .93), .22)

    def head(u, v):
        t = v                      # 0 = Haus am Stiel, 1 = Schneide
        x = -.2 + 1.22 * t
        up = .24 + .03 * math.cos(t * 9) + .52 * max(0, t - .28) ** 1.5
        lo = .24 + .95 * max(0, t - .22) ** 1.45
        s = 2 * u if u < .5 else 2 - 2 * u
        yy = -lo + s * (up + lo)
        x += .17 * t * t * (1 - (2 * s - 1) ** 2)       # gebogene Schneide
        th = (.21 if t < .28 else .21 * (1 - (t - .28) / .72) ** .85) + .004
        z = th * (1 if u < .5 else -1) * min(1, math.sin(max(.0, min(1, s)) * math.pi) * 5)
        return x, .92 + yy, z, max(0, min(1, (t - .84) * 14))
    ob.append(grid('blatt', head, 100, 90, ir, wrapu=True, attrs=('schneide',)))
    ob.append(box('ruecken', (-.22, .92, 0), (.2, .44, .4), ir, .04))
    group(ob, (-.2, .02, 0), (-8, 18, -30), .98)


def gear():
    ir = mat('zahneisen', [(.3, (.16, .155, .15)), (.52, (.36, .35, .34)), (.76, (.58, .57, .55))], scale=4, rough=.4, metal=.88, bump=.4, bscale=10)
    pts, n = [], 10
    for i in range(n):
        for da, r in ((-.5, .92), (-.27, .92), (-.18, 1.24), (.18, 1.24), (.27, .92)):
            a = (i + da) / n * TAU
            pts.append((r * math.cos(a), r * math.sin(a)))
    hole = [(.72 * math.cos(-i / 50 * TAU + (-.5 / n) * TAU), .72 * math.sin(-i / 50 * TAU + (-.5 / n) * TAU)) for i in range(50)]
    # Kranz als Band zwischen Außen- und Innenkontur
    inn = [(.72 * x / math.hypot(x, y), .72 * y / math.hypot(x, y)) for x, y in pts]
    m, h, N = len(pts), .19, len(pts)
    vs = [(x, y, z) for z in (-h, h) for x, y in pts] + [(x, y, z) for z in (-h, h) for x, y in inn]
    fs = []
    for i in range(m):
        j = (i + 1) % m
        fs += [(i, j, j + N, i + N), (i + 3 * N, j + 3 * N, j + 2 * N, i + 2 * N), (i + N, j + N, j + 3 * N, i + 3 * N), (j, i, i + 2 * N, j + 2 * N)]
    ob = [smooth_mod(obj('kranz', vs, fs, ir), 0, .025)]
    for i in range(5):
        a = i / 5 * TAU + .3
        b = box('speiche', (.48 * math.cos(a), .48 * math.sin(a), 0), (.62, .19, .2), ir, .04)
        b.rotation_euler = (0, 0, a)
        ob.append(b)
    ob.append(turned(lathe('nabe', [(.13, -.26), (.32, -.26), (.35, -.2), (.35, .2), (.32, .26), (.17, .26), (.13, .22), (.13, -.26)], BRASS(), 48, 0)))
    group(ob, (0, 0, 0), (-24, 26, 0), 1.0)


def crystal():
    """Blauer Manakristall."""
    m = mat('kristall', [(.3, (.004, .05, .36)), (.55, (.02, .2, .85)), (.78, (.18, .55, 1))], scale=1.5, rough=.07, bump=0, ao=0, Coat_Weight=1,
            Coat_Roughness=.02, Transmission_Weight=.6, IOR=1.45, Emission_Color=(.02, .2, 1, 1), Emission_Strength=.16)
    rock_m = mat('fels', [(.3, (.10, .095, .09)), (.6, (.27, .26, .25)), (.8, (.42, .41, .40))], scale=4, rough=.9, bump=.8)
    ob = []
    for x, z, L, r, rx, rz, s in [(0, 0, 2.05, .38, 0, -3, 1), (-.42, .12, 1.3, .25, 6, 24, 2), (.45, .1, 1.45, .27, 4, -23, 3), (.18, .42, .85, .2, 20, -9, 4), (-.2, .42, .65, .17, 24, 14, 5)]:
        vs = [(r * k * math.cos(i / 6 * TAU + s), y, r * k * math.sin(i / 6 * TAU + s)) for y, k in ((0, .8), (L * (.7 + .02 * s), 1)) for i in range(6)] + [(.05 * r, L, .05)]
        fs = [(i, (i + 1) % 6, (i + 1) % 6 + 6, i + 6) for i in range(6)] + [(i + 6, (i + 1) % 6 + 6, 12) for i in range(6)]
        o = obj('kristall', vs, fs, m, smooth=False)
        smooth_mod(o, 0, .012)
        o.location, o.rotation_euler = (x, -.85, z), (math.radians(rx), 0, math.radians(rz))
        ob.append(o)

    def base(u, v):
        a, b = u * TAU, (v - .5) * math.pi
        q = Vector((math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)))
        k = 1 + .5 * noise.noise(q * 1.7) + .22 * noise.noise(q * 4)
        return .82 * q.x * k, -.98 + .3 * q.y * k, .6 * q.z * k
    ob.append(grid('fels', base, 80, 50, rock_m, wrapu=True))
    group(ob, (0, 0, 0), (14, 14, 0), 1.0)


def target():
    straw = mat('stroh', [(.3, (.30, .19, .06)), (.55, (.66, .47, .19)), (.8, (.85, .67, .34))], scale=9, rough=.95, bump=1, bscale=30)
    ob = []
    for i in range(6):
        ob.append(ring('wulst', .12 + i * .185, .125, straw, (0, 0, 0)))
    cloth = mat('leinen', [(.3, (.62, .52, .38)), (.7, (.90, .83, .68))], scale=4, rough=.9, bump=.4, bscale=40)
    attr_mix(cloth, 'rot', (.55, .035, .022))

    def f(u, v):
        a, r = u * TAU, v * 1.0
        w = .02 * fb(math.cos(a) * r, math.sin(a) * r, 0, 2)
        rr = r + w
        return r * math.cos(a), r * math.sin(a), .185 + .03 * fb(r * math.cos(a), r * math.sin(a), 3, 1.5), 1 if rr < .2 or .42 < rr < .66 or rr > .87 else 0
    ob.append(grid('tuch', f, 160, 90, cloth, wrapu=True, attrs=('rot',)))
    g = group(ob, (-.06, -.06, 0), (-10, 26, 0), 1.08)
    a = group(arrow_parts(1.5, True, 1.5), (0, 0, 0), (0, 0, 0))
    d = Vector((-.62, -.5, -.72))
    a.rotation_euler = d.to_track_quat('Y', 'Z').to_euler()
    a.location = Vector((.0, .0, .2)) - d.normalized() * .92


def flask(kind):
    """Andere Flaschenformen, damit sich die Tränke auch ohne Farbe unterscheiden."""
    c = {'mana': ((.002, .015, .30), (.006, .06, .66)), 'gross': ((.13, .002, .20), (.36, .008, .50))}[kind]
    liq = mat('trank', [(.3, c[0]), (.7, c[1])], scale=2, rough=.12, bump=0, ao=0, Coat_Weight=1, Coat_Roughness=.03,
              Emission_Color=(*c[1], 1), Emission_Strength=.3)
    glass = mat('glas', [(0, (.86, .95, .95)), (1, (.9, .98, .98))], rough=.03, bump=0, ao=0, Transmission_Weight=1, IOR=1.3)
    if kind == 'mana':     # schlanker Kegel
        body = [(.001, -1.05), (.6, -1.05), (.72, -1.0), (.74, -.9), (.6, -.45), (.42, .1), (.29, .42), (.23, .56), (.225, .68), (.225, .95)]
        lvl = (.37, .1)
    else:                  # breite Doppelbauchflasche
        body = [(.001, -1.08), (.5, -1.08), (.82, -1.0), (.95, -.78), (.94, -.5), (.78, -.22), (.58, -.06), (.58, .04), (.62, .16), (.55, .36), (.36, .52), (.27, .6), (.26, .7), (.26, .95)]
        lvl = (.56, .1)
    ob = [lathe('trank', [(max(.001, r - .055), y + (.05 if y < -.95 else 0)) for r, y in body if y < lvl[1] - .03] + [lvl, (lvl[0] - .03, lvl[1] + .015), (.001, lvl[1] + .015)], liq)]
    ob.append(lathe('glas', body + [(max(.001, r - .045), y + (.05 if y < -.95 else 0)) for r, y in reversed(body)], glass))
    ob.append(lathe('lippe', [(.2, .86), (.31, .87), (.345, .92), (.31, .98), (.2, .99)], glass))
    cork = mat('kork', [(.35, (.12, .055, .022)), (.5, (.5, .3, .15)), (.75, (.68, .46, .27))], scale=9, rough=.9, bump=.6)
    if kind == 'gross':
        wax = mat('wachs', [(.3, (.42, .22, .04)), (.7, (.72, .45, .12))], scale=3, rough=.3, metal=.7, bump=.2)
        ob.append(lathe('kappe', [(.3, .9), (.33, 1.0), (.31, 1.2), (.2, 1.3), (.001, 1.32)], wax))
        for r, y in ((.6, -.01), (.3, .64)):
            o = ring('band', r, .045, BRASS(), (0, y, 0))
            o.rotation_euler = (math.pi / 2, 0, 0)
            ob.append(o)
    else:
        ob.append(smooth_mod(lathe('kork', [(.001, .7), (.17, .7), (.185, .97), (.235, 1.02), (.25, 1.26), (.001, 1.31)], cork, sub=0), 0, .02))
        ob += [tube('s', [(.265 * math.cos(a / 16 * TAU), .6 + i * .052, .265 * math.sin(a / 16 * TAU)) for a in range(18)], .03, TWINE()) for i in range(3)]
    group(ob, (0, -.12, 0), (16, 0, 9 if kind == 'mana' else -6), 1.0)


def tea():
    w = wood('schale', (1.75, 1.65, 1.5))
    liq = mat('tee', [(.3, (.10, .022, .003)), (.7, (.26, .075, .010))], scale=2, rough=.1, bump=.03, ao=.3, Coat_Weight=1)
    ob = [lathe('schale', [(.001, -.62), (.42, -.62), (.45, -.52), (.75, -.36), (1.02, -.02), (1.12, .36), (1.09, .42), (1.03, .38), (.93, .02), (.7, -.26), (.001, -.42)], w),
          lathe('tee', [(1.0, .2), (.001, .2)], liq, sub=0)]
    bark = mat('rinde', [(.3, (.12, .055, .025)), (.7, (.38, .2, .09))], scale=5, rough=.9, bump=.7)
    leaf = mat('blatt', [(.3, (.05, .12, .02)), (.7, (.16, .30, .06))], scale=4, rough=.55, bump=.3)
    for x, z, r in ((-.35, .25, .6), (.1, -.35, 2), (-.05, .5, 1.1)):
        ob.append(tube('span', [(x - .2 * math.cos(r), .22, z - .2 * math.sin(r)), (x, .25, z), (x + .2 * math.cos(r), .22, z + .2 * math.sin(r))], .05, bark))
    for x, z, r in ((.45, .2, .4), (.32, .42, 2.3)):
        o = grid('blatt', lambda u, v: ((v - .5) * .5, .02 * math.sin(v * 5), (u - .5) * .3 * math.sin(v * math.pi)), 10, 20, leaf)
        o.location, o.rotation_euler = (x, .24, z), (0, r, 0)
        ob.append(o)
    group(ob, (0, .02, 0), (42, 0, -5), 1.12)


def salve():
    clay = mat('ton', [(.3, (.24, .10, .045)), (.55, (.50, .24, .11)), (.8, (.66, .37, .19))], scale=3, stretch=(1, 4, 1), rough=.75, bump=.35)
    sal = mat('salbe', [(.3, (.60, .33, .07)), (.7, (.88, .62, .22))], scale=2.5, rough=.3, bump=.35, bscale=3, Coat_Weight=.6, Subsurface_Weight=.3, Subsurface_Scale=.2)
    ob = [lathe('tiegel', [(.001, -.75), (.62, -.75), (.72, -.68), (.92, -.3), (.94, .05), (.84, .3), (.8, .38), (.9, .46), (.88, .54), (.76, .54), (.7, .4), (.7, .2), (.001, .2)], clay)]

    def f(u, v):
        a, r = u * TAU, v * .74
        return r * math.cos(a), .42 + .16 * (1 - v) ** .8 + .05 * math.sin(a * 2 + v * 11) * v * (1 - v) * 4, r * math.sin(a)
    ob.append(grid('salbe', f, 100, 40, sal, wrapu=True))
    ob += [tube('s', [((.85 + .01 * i) * math.cos(a / 20 * TAU), .29 - i * .06, (.85 + .01 * i) * math.sin(a / 20 * TAU)) for a in range(22)], .035, TWINE()) for i in range(3)]
    w = wood('spatel', (1.5, 1.4, 1.2))
    ob.append(tube('spatel', [(.05, .3, 0), (.42, .85, -.1), (.8, 1.42, -.2)], [.12, .06, .065], w))
    group(ob, (-.08, -.12, 0), (30, 0, 4), 1.08)



ICONS = {
    'schwert': lambda: sword(False), 'schwert_rost': lambda: sword(True), 'heiltrank': potion, 'brot': bread,
    'holz': logs, 'stock': sticks, 'harz': resin, 'hammer': hammer, 'schriftrolle': scroll, 'rucksack': backpack,
    'schwerter': crossed, 'schild': shield, 'pfeile': lambda: ammo(False), 'bolzen': lambda: ammo(True), 'bogen': bow, 'herz': heart,
    'stern': star, 'muenze': coin, 'geldbeutel': pouch, 'buch': book, 'karte': treasure_map, 'kompass': compass, 'schloss': lock,
    'schluessel': key, 'krone': crown, 'axt': axe, 'zahnrad': gear, 'kristall': crystal, 'zielscheibe': target,
    'manatrank': lambda: flask('mana'), 'trank_gross': lambda: flask('gross'), 'tee': tea, 'salbe': salve,
}

def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name in sys.argv[2:] or ICONS:
        reset()
        ICONS[name]()
        bpy.context.scene.render.filepath = os.path.join(out, name + '.png')
        bpy.ops.render.render(write_still=True)
        if name in MOEBEL:              # Farbmaske: welche Stellen Haupt- und Akzentfarbe bekommen
            mask_scene()
            bpy.context.scene.render.filepath = os.path.join(out, 'masken', name + '.png')
            bpy.ops.render.render(write_still=True)
        print('fertig:', name)


if __name__ == '__main__':
    from ausruestung import EQUIP      # Waffen, Rüstungen, Schmuck
    from ruestung import RUEST
    from natur import NATUR            # Essen, Pflanzen, Fische, Gartengeräte
    from trophaeen import TROPHAEEN    # Beute der Kreaturen
    from symbole import SYMBOLE        # Menüs, Orte, Wetter, Casino
    from tiere import TIERE
    from moebel import MOEBEL, mask_scene  # Möbel und Dorf-Deko
    from bergbau import BERGBAU, WELT  # Kohle, Erze, Barren, Schmelzofen
    from faser import FASER            # Fundstücke, erstes Werkzeug, Kleidung aus Fasern
    MOEBEL.update(WELT)
    ICONS.update(EQUIP)
    ICONS.update(RUEST)
    ICONS.update(NATUR)
    ICONS.update(TROPHAEEN)
    ICONS.update(SYMBOLE)
    ICONS.update(TIERE)
    ICONS.update(MOEBEL)
    ICONS.update(BERGBAU)
    ICONS.update(FASER)
    main()
