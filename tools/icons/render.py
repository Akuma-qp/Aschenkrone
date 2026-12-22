# Aschenkrone – Icons als 3D-Modelle bauen und mit Blender rendern.
# Aufruf:  pip install bpy pillow numpy
#          python3 tools/icons/render.py AUSGABE_ORDNER [name …]
# Danach:  python3 tools/icons/pack.py AUSGABE_ORDNER   (schreibt icons-art.js)
# Alle Modelle liegen in der XY-Ebene (+Y = oben im Bild) und werden von +Z gesehen.
import math, os, sys
import bpy
import numpy as np
from mathutils import Vector, noise

SIZE = 400
TAU = math.tau


# ---------------------------------------------------------------- Szene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.samples = 72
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


ICONS = {
    'schwert': lambda: sword(False), 'schwert_rost': lambda: sword(True), 'heiltrank': potion, 'brot': bread,
    'holz': logs, 'stock': sticks, 'harz': resin, 'hammer': hammer, 'schriftrolle': scroll, 'rucksack': backpack,
}

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name in sys.argv[2:] or ICONS:
        reset()
        ICONS[name]()
        bpy.context.scene.render.filepath = os.path.join(out, name + '.png')
        bpy.ops.render.render(write_still=True)
        print('fertig:', name)
