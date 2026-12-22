# Tiere: Köpfe aus verschmolzenen Grundkörpern mit einzeln gesetztem Fell, dazu Rabe und Drache
import bpy
import symbole as S
from symbole import *


def lerp_chain(P, n=9):
    """Kette aus Ellipsoiden zwischen Stützpunkten (x, y, z, r, rz)"""
    out = []
    for a, b in zip(P, P[1:]):
        for i in range(n):
            t = i / n
            q = [x * (1 - t) + y * t for x, y in zip(a, b)]
            out.append(('e', q[:3], (q[3], q[3], q[4])))
    a = P[-1]
    return out + [('e', a[:3], (a[3], a[3], a[4]))]


def blob(parts, m, voxel=.045, smooth=6):
    """Verschmilzt Ellipsoide ('e', Mitte, Radien) und Kegel ('k', Fuß, Spitze, Radius, Plattheit) zu einem Körper"""
    vs, fs = [], []

    def add(f, nu, nv):
        k = len(vs)
        vs.extend(f(i / nu * TAU, j / nv) for i in range(nu) for j in range(nv + 1))
        fs.extend((k + i * (nv + 1) + j, k + i * (nv + 1) + j + 1, k + (i + 1) % nu * (nv + 1) + j + 1, k + (i + 1) % nu * (nv + 1) + j) for i in range(nu) for j in range(nv))
    for p in parts:
        if p[0] == 'e':
            c, r = p[1], p[2]
            add(lambda a, t, c=c, r=r: (c[0] + r[0] * math.cos(a) * math.sin(PI * (.001 + .998 * t)), c[1] - r[1] * math.cos(PI * (.001 + .998 * t)), c[2] - r[2] * math.sin(a) * math.sin(PI * (.001 + .998 * t))), 24, 14)
        else:
            a0, b0, r, fl = Vector(p[1]), Vector(p[2]), p[3], p[4]
            d = (b0 - a0).normalized()
            s = d.cross(Vector((0, 0, 1))).normalized()
            w = s.cross(d)
            add(lambda a, t: tuple(a0 + (b0 - a0) * t + (s * math.cos(a) + w * math.sin(a) * fl) * (r * (1 - t) ** .8 * min(1, t * 30 + .02) + .012)), 20, 16)
    o = obj('koerper', vs, fs, m)
    r = o.modifiers.new('r', 'REMESH')
    r.mode, r.voxel_size, r.use_smooth_shade = 'VOXEL', voxel, True
    k = o.modifiers.new('g', 'SMOOTH')
    k.iterations, k.factor = smooth, .5
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear()
    o.data = me
    me.materials.clear()
    me.materials.append(m)
    return o


def coat(o, n, length, flow, color, seed=1, width=.018, lift=.35):
    """Fell: Länge, Richtung und Farbe hängen von der Stelle ab"""
    q = rnd(seed)
    me = o.data
    ar = np.empty(len(me.polygons))
    me.polygons.foreach_get('area', ar)
    vs, fs, col = [], [], []
    for i in q.choice(len(ar), n, p=ar / ar.sum()):
        p = me.polygons[i]
        c = [me.vertices[k].co for k in p.vertices]
        a, b = q.random(2)
        b0 = c[0].lerp(c[1], a).lerp(c[-1].lerp(c[2 % len(c)], a), b)
        L = length(b0) * q.uniform(.65, 1.25)
        if L <= 0:
            continue
        no = p.normal
        d = Vector(flow(b0))
        d = d - no * d.dot(no)
        d = (d.normalized() + no * lift + Vector(q.normal(0, .14, 3))).normalized()
        s = d.cross(no).normalized() * width * min(1, .5 + L * 3)
        k = len(vs)
        vs += [b0 - s, b0 + s, b0 + d * L * .55 + s * .7, b0 + d * L * .55 - s * .7, b0 + d * L - no * L * .10]
        fs += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]
        r = Vector(color(b0))
        t = q.uniform(.75, 1.3)
        col += [(*(r * t * f), 1) for f in (.45, .45, .9, .9, 1.25)]
    f = obj('fell', vs, fs, None)
    at = f.data.attributes.new('farbe', 'FLOAT_COLOR', 'POINT')
    at.data.foreach_set('color', np.clip(np.array(col, dtype=np.float32), 0, 1).ravel())
    m = mat('fell', [(0, (1, 1, 1)), (1, (1, 1, 1))], rough=.75, bump=0, ao=0)
    nt = m.node_tree
    a = nt.nodes.new('ShaderNodeAttribute')
    a.attribute_name = 'farbe'
    nt.links.new(a.outputs['Color'], nt.nodes[m['p']].inputs['Base Color'])
    f.data.materials.append(m)
    f.parent = o.parent
    return f


mix = lambda a, b, t: tuple(x * (1 - max(0, min(1, t))) + y * max(0, min(1, t)) for x, y in zip(a, b))
sst = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, (x - a) / (b - a))))


def eye(p, r, iris, slit=False, tilt=0., look=(0, 0, 1)):
    """Glänzendes Auge mit dunklem Lidrand"""
    d = Vector(look).normalized()
    dk = tri('lid', (.012, .010, .010), rough=.4)
    k = [N.egg((0, 0, -.03), (r * 1.42, r * 1.12, r * .52), dk, n=30), N.egg((0, 0, -.01), (r, r * .82, r * .55), tri('iris', iris, .7, 1.5, scale=9, rough=.05, bump=0, Coat_Weight=1), n=36),
         N.egg((0, 0, r * .42), ((.24 if slit else .46) * r, (.68 if slit else .46) * r, r * .16), tri('pup', (.004, .004, .005), rough=.03, Coat_Weight=1), n=24), N.egg((-r * .28, r * .30, r * .50), (r * .15, r * .15, r * .06), T.glow('licht', (1, 1, 1), 1.2), n=12)]
    e = group(k, (0, 0, 0), (0, 0, math.degrees(tilt)), 1)
    g = bpy.data.objects.new('auge', None)
    bpy.context.scene.collection.objects.link(g)
    e.parent = g
    g.location = p
    g.rotation_mode = 'QUATERNION'
    g.rotation_quaternion = d.to_track_quat('Z', 'Y')
    return g


def paint(o, color):
    """Färbt die Oberfläche punktweise (kurzes, glattes Fell)"""
    at = o.data.attributes.new('farbe', 'FLOAT_COLOR', 'POINT')
    at.data.foreach_set('color', np.array([(*color(v.co), 1) for v in o.data.vertices], dtype=np.float32).ravel())
    m = o.data.materials[0]
    nt = m.node_tree
    a, p = nt.nodes.new('ShaderNodeAttribute'), nt.nodes[m['p']]
    a.attribute_name = 'farbe'
    x = nt.nodes.new('ShaderNodeMix')
    x.data_type, x.blend_type = 'RGBA', 'MULTIPLY'
    x.inputs[0].default_value = 1
    nt.links.new(p.inputs['Base Color'].links[0].from_socket, x.inputs[6])
    nt.links.new(a.outputs['Color'], x.inputs[7])
    nt.links.new(x.outputs[2], p.inputs['Base Color'])


def quill_feather(*a):
    """Schwungfeder ohne hellen Kiel"""
    o, k = K.feather(*a)
    bpy.data.objects.remove(k)
    return o


def wolf():
    base = tri('haut', (.16, .14, .13), rough=.9)
    P = [('e', (0, .22, 0), (.70, .62, .66)), ('e', (0, .10, .42), (.46, .42, .42)), ('e', (0, -.12, .80), (.29, .25, .40)), ('e', (0, -.17, 1.22), (.215, .18, .27)), ('e', (0, -.32, .95), (.20, .125, .38)),
         ('e', (.40, -.14, .10), (.40, .42, .42)), ('e', (-.40, -.14, .10), (.40, .42, .42)), ('e', (0, -.72, -.25), (.74, .72, .56)), ('e', (0, -1.05, -.2), (.60, .52, .46))]
    P += [('k', (s * .44, .55, -.12), (s * .62, 1.42, -.08), .34, .50) for s in (-1, 1)]
    b = blob(P, base)
    nose = Vector((0, -.02, 1.4))
    dark, grey, white = (.045, .042, .046), (.24, .215, .20), (.92, .88, .82)

    def color(c):
        x, y, z = c
        ax = abs(x)
        k = mix(grey, dark, sst(.15, .75, y) * .8 * (1 - sst(.25, .55, ax)) + .75 * sst(.95, 1.35, y))
        wh = max(sst(-.02, -.30, y) * sst(.0, .5, z + .1), math.exp(-((ax - .28) / .12) ** 2 - ((y - .50) / .09) ** 2) * (z > .2), sst(-.55, -.9, y) * sst(.45, .1, ax))
        e = abs(ax - (.45 + .20 * (y - .55)))
        if y > .72 and z > -.10:
            k = mix((.28, .17, .15), k, sst(.05, .13, e))
        if z > .55:
            wh = max(wh, sst(.07, .16, ax) * sst(.05, -.10, y - .05))
        return mix(k, white, wh)
    length = lambda c: .07 + .10 * sst(.8, .2, c.z) + .22 * sst(.1, -.5, c.y) * sst(.5, .1, c.z) + .14 * sst(.35, .7, abs(c.x)) * (c.y < .4) if c.z < 1.28 else .04
    ob = [b]
    f = coat(b, 26000, length, lambda c: (c - nose) * 1.0 + Vector((0, -.35, 0)) if c.y < .75 else Vector((c.x * .2, 1, 0)), color, 3)
    ob.append(f)
    blk = tri('nase', (.018, .016, .018), rough=.28, bump=.5, bscale=40, Coat_Weight=.5)
    ob += [N.egg((0, -.03, 1.45), (.135, .10, .09), blk, n=30)] + [N.egg((s * .058, -.05, 1.525), (.032, .025, .025), DARK(), n=12) for s in (-1, 1)]
    ob += [tube('maul', [(0, -.12, 1.50), (s * .05, -.24, 1.47), (s * .19, -.29, 1.22), (s * .28, -.26, .86)], [.016, .018, .018, .006], blk) for s in (-1, 1)]
    ob += [eye((s * .275, .215, .735), .098, (.88, .46, .04), False, s * .42, (s * .42, .12, 1)) for s in (-1, 1)]
    group(ob, (.06, .16, -.2), (4, -34, 0), .82)


def cat():
    base = tri('haut', (.34, .15, .05), rough=.9)
    P = [('e', (0, .05, 0), (.86, .74, .66)), ('e', (0, -.16, .40), (.46, .38, .32)), ('e', (.15, -.27, .62), (.19, .155, .15)), ('e', (-.15, -.27, .62), (.19, .155, .15)), ('e', (0, -.42, .55), (.17, .12, .14)),
         ('e', (.42, -.22, .12), (.42, .40, .42)), ('e', (-.42, -.22, .12), (.42, .40, .42)), ('e', (0, -.95, -.15), (.66, .62, .50))]
    P += [('k', (s * .50, .42, -.05), (s * .74, 1.30, -.05), .40, .45) for s in (-1, 1)]
    b = blob(P, base)
    nose = Vector((0, -.15, .8))
    hell, dunk, white = (.80, .38, .10), (.36, .11, .02), (.92, .87, .79)

    def color(c):
        x, y, z = c
        ax = abs(x)
        st = 0
        if y > .28:
            st = .5 + .5 * math.cos(x * 17)
            st = st ** 3 * sst(.28, .45, y) * sst(.55, .35, ax)
        elif ax > .42:
            st = (.5 + .5 * math.cos((y + .25 * ax) * 21)) ** 3 * sst(.42, .6, ax)
        if y > .62 and z > -.06:
            hh = mix((.80, .36, .28), hell, sst(.07, .17, abs(ax - (.51 + .25 * (y - .42)))))
            return mix(hh, dunk, st * .4)
        wh = max(sst(-.12, -.24, y) * sst(.34, .22, ax) * (z > .2), sst(-.62, -.8, y) * sst(.42, .2, ax), sst(.09, .03, ax) * sst(.25, .0, y) * (z > .4))
        return mix(mix(hell, dunk, st), white, wh)
    length = lambda c: .055 + .08 * sst(.6, .1, c.z) + .14 * sst(-.3, -.8, c.y) + .09 * sst(.55, .85, abs(c.x)) * (c.y < .3)
    ob = [b, coat(b, 27000, length, lambda c: (c - nose) + Vector((0, -.25, 0)) if c.y < .72 else Vector((c.x * .3, 1, 0)), color, 4, .016)]
    ob += [N.egg((0, -.155, .775), (.085, .058, .05), tri('nase', (.66, .22, .20), rough=.35), n=20)]
    dk = tri('maul', (.10, .035, .025), rough=.6)
    ob += [tube('maul', [(0, -.20, .79), (s * .015, -.30, .79), (s * .10, -.385, .765), (s * .21, -.36, .70)], [.012, .014, .014, .004], dk) for s in (-1, 1)]
    ob += [eye((s * .335, .105, .565), .165, (.36, .62, .07), True, s * .12, (s * .40, .05, 1)) for s in (-1, 1)]
    wk = tri('haar', (.95, .94, .90), rough=.3)
    ob += [tube('schnurr', [(s * .20, -.27 - .04 * i, .74), (s * .70, -.20 - .10 * i, .82), (s * 1.22, -.22 - .20 * i, .66)], [.011, .009, .002], wk, 6) for s in (-1, 1) for i in range(3)]
    group(ob, (0, .14, -.1), (4, -22, 0), .90)


def horse():
    base = mat('haut', [(.3, (.70, .70, .70)), (.7, (1, 1, 1))], scale=5, stretch=(1, 2, 1), rough=.42, bump=.12, bscale=60, ao=.55)
    P = lerp_chain([(1.15, -1.55, 0, .74, .46), (.86, -.75, 0, .60, .38), (.55, .05, 0, .46, .32), (.30, .55, 0, .36, .29)], 6)
    P += lerp_chain([(.28, .60, 0, .34, .28), (.02, .48, 0, .385, .30), (-.36, .10, 0, .29, .24), (-.72, -.32, 0, .225, .19), (-.90, -.56, 0, .225, .20)], 6)
    P += [('e', (-.98, -.70, 0), (.17, .13, .16)), ('e', (-.05, .34, 0), (.36, .34, .31))]
    P += [('k', (.24, .84, z), (.16 + .05, 1.36, z * 1.25), .135, .7) for z in (.15, -.15)]
    b = blob(P, base, .04)
    brown, dark, wh = (.38, .145, .048), (.045, .024, .016), (.90, .86, .80)

    def color(c):
        x, y, z = c
        k = mix(brown, dark, max(sst(-.62, -.98, x) * .95, sst(1.12, 1.36, y) * .8))
        d = (x + .36) * .72 - (y - .42) * .70           # Blesse: Vorderkante der Stirn
        return mix(k, wh, sst(-.10, -.20, d) * sst(.15, .10, abs(z)) * (y < .85) * sst(-.86, -.70, x))
    paint(b, color)
    ob = [b]
    hr = tri('maehne', (.040, .022, .015), .4, 3.0, scale=6, stretch=(6, 1, 6), rough=.38, bump=.2)
    q = rnd(6)
    crest = spline([(.30, .98, 0), (.62, .72, 0), (.98, .22, 0), (1.30, -.40, 0), (1.62, -1.05, 0)])
    for i in range(260):
        t = q.random()
        p = Vector(crest(t)) + Vector((-.06, -.06, .02))
        L = q.uniform(.55, .95)
        w = q.uniform(-.12, .12)
        ob.append(tube('m', [tuple(p), tuple(p + Vector((.02, .02, .22))), tuple(p + Vector((-.10 + w, -L * .5, .40 + .05 * q.random()))), tuple(p + Vector((-.02 + 1.6 * w, -L, .42)))], [.022, .030, .026, .003], hr, 5, res=4))
    for i in range(60):
        w = q.uniform(-.12, .14)
        ob.append(tube('schopf', [(.22, .98, .05 + w * .5), (.02, 1.0, .12 + w), (-.16 + .1 * q.random(), .72, .20 + w), (-.20 + .3 * w, .42 + .15 * q.random(), .24 + w * .6)], [.022, .028, .022, .003], hr, 5, res=4))
    dk = DARK()
    ob += [eye((-.055, .565, .285), .095, (.12, .045, .015), False, .5, (-.30, .10, 1)), N.egg((-.955, -.50, .175), (.052, .075, .03), dk, (0, 0, -.5), 16), tube('maul', [(-1.10, -.66, .06), (-.98, -.66, .16), (-.80, -.62, .185)], [.012, .016, .004], dk)]
    l, g = leather('zaum', (.20, .07, .025)), BRASS()
    band = lambda P, r=.032: tube('riemen', P, r, l)
    ob += [band([(-.86, -.10, .0), (-.76, -.17, .20), (-.62, -.28, .245), (-.48, -.42, .20), (-.42, -.50, 0)]), band([(-.62, -.26, .25), (-.32, .05, .305), (.02, .38, .345), (.24, .72, .315), (.30, .95, .12)]),
           band([(-.24, .78, 0), (-.10, .82, .20), (.18, .68, .315)]), band([(.18, .66, .325), (.22, .35, .345), (.20, .10, .24), (.15, .02, 0)])]
    ob += [ring('ring', .075, .024, g, (-.62, -.27, .27)), rivet((.19, .67, .34), .055, g)]
    group(ob, (-.10, .24, 0), (0, 24, 0), .82)


def raven():
    m = tri('feder', (.020, .023, .034), .4, 3.6, scale=3, stretch=(1, 4, 1), rough=.30, bump=.25, bscale=18, Coat_Weight=.5)
    P = lerp_chain([(.62, -.42, 0, .34, .30), (.18, -.22, 0, .55, .44), (-.28, .16, 0, .48, .40), (-.50, .62, 0, .34, .31), (-.60, .84, 0, .335, .30)], 6)
    b = blob(P, m, .04)
    ob = [b]
    n0 = Vector((-.95, .85, 0))
    ob.append(coat(b, 6500, lambda c: .10 + .16 * sst(.6, -.3, c.y), lambda c: Vector((.75, -.75, 0)), lambda c: (.030, .036, .060) if noise.noise(c * 3) < .1 else (.055, .070, .125), 7, .045, .10))
    bk = tri('schnabel', (.035, .035, .040), rough=.25, Coat_Weight=.6)
    ob += [horn('s1', [(-.80, .92, 0), (-1.12, .92, 0), (-1.42, .74, 0)], lambda v: .150 * (1 - v ** 1.6) + .008, bk, 24), horn('s2', [(-.80, .80, 0), (-1.08, .79, 0), (-1.30, .70, 0)], lambda v: .095 * (1 - v ** 1.5) + .006, bk, 24)]
    ob.append(eye((-.70, .945, .262), .062, (.20, .10, .04), False, 0, (-.25, .1, 1)))
    # Flügel und Schwanz aus einzelnen Schwungfedern
    fm = tri('schwinge', (.026, .032, .052), .45, 3.2, scale=3, stretch=(5, 1, 1), rough=.28, bump=.15, Coat_Weight=.5)
    for r, (n, L0, L1, z, x0, y0) in enumerate(((9, 1.25, 1.55, .40, -.30, .30), (8, .85, 1.0, .455, -.32, .34), (7, .50, .55, .50, -.32, .36))):
        for i in range(n):
            t = i / (n - 1)
            a = -.28 - .62 * t
            L = L0 + (L1 - L0) * (1 - t)
            ob += [quill_feather((x0 + .10 * t, y0 - .30 * t * (1 - .2 * r), z + .010 * i - .06 * t), a, L, fm, .125, -.12)]
    for i in range(6):
        ob += [quill_feather((.60, -.42, -.10 + .05 * i), -.42 - .07 * i, 1.08, fm, .13, 0)]
    lg = tri('bein', (.05, .05, .055), rough=.6, bump=.5)
    for x, z in ((.02, .20), (.26, -.12)):
        ob.append(tube('bein', [(x, -.62, z), (x + .04, -.92, z), (x, -1.20, z)], [.075, .042, .045], lg))
        ob += [horn('zeh', [(x, -1.20, z), (x + dx * .6, -1.19, z + dz), (x + dx, -1.27, z + dz * 1.3)], lambda v: .042 * (1 - v) + .006, lg, 12) for dx, dz in ((-.30, .08), (-.32, -.06), (-.20, .18), (.24, 0))]
    # Brief am Bein
    p = PAPER()
    ob += [group([tube('rolle', [(-.30, 0, 0), (.30, 0, 0)], .115, p), tube('b', [(.0, .12 * math.cos(t), .12 * math.sin(t)) for t in np.linspace(0, TAU, 20)], .022, tri('band', (.55, .02, .02)))], (.03, -.98, .30), (0, 0, 8), 1)]
    ob.append(tube('ast', [(-1.05, -1.38, .05), (-.2, -1.30, .05), (.9, -1.36, 0)], [.07, .10, .08], wood('ast', (.8, .7, .6), 0)))
    group(ob, (.02, .16, 0), (0, 12, 0), .98)


def dragon():
    m = tri('schuppen', (.33, .030, .018), .35, 2.0, scale=3, rough=.35, bump=0, Coat_Weight=.45)
    # Schuppenrelief über Voronoi
    nt = m.node_tree
    pn = nt.nodes[m['p']]
    v = nt.nodes.new('ShaderNodeTexVoronoi')
    v.inputs['Scale'].default_value = 11
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nt.links.new(tc.outputs['Object'], v.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump')
    bp.invert = True
    bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = .9, .06
    nt.links.new(v.outputs['Distance'], bp.inputs['Height'])
    nt.links.new(bp.outputs[0], pn.inputs['Normal'])
    P = lerp_chain([(1.20, -1.60, 0, .70, .48), (.98, -.80, 0, .55, .42), (.62, -.05, 0, .45, .38), (.30, .38, 0, .42, .38)], 6)
    P += lerp_chain([(.28, .40, 0, .42, .38), (-.18, .30, 0, .34, .33), (-.62, .16, 0, .24, .26), (-1.02, .06, 0, .21, .23), (-1.18, .02, 0, .20, .22)], 6)       # Oberkiefer
    P += lerp_chain([(.10, .02, 0, .30, .30), (-.32, -.28, 0, .17, .22), (-.72, -.46, 0, .13, .18), (-.98, -.54, 0, .115, .15)], 6)                                  # Unterkiefer
    P += [('e', (-.10, .56, z), (.26, .13, .12)) for z in (.24, -.24)] + [('e', (-1.18, .20, z), (.12, .10, .08)) for z in (.12, -.12)]
    b = blob(P, m, .04)
    ob = [b]
    h = mat('horn', [(.3, (.16, .10, .055)), (.52, (.48, .36, .21)), (.78, (.78, .66, .45))], scale=3, stretch=(1, 3, 1), rough=.4, bump=.3)
    for z in (.24, -.24):
        ob.append(horn('horn', [(.28, .62, z), (.72, .95, z * 1.3), (1.18, 1.02, z * 1.7), (1.55, 1.38, z * 1.9)], lambda v: .175 * (1 - v) ** .75 + .006, h, 40, 14, .14))
        ob.append(horn('horn2', [(.45, .22, z * 1.35), (.80, .28, z * 2.0), (1.10, .16, z * 2.3)], lambda v: .10 * (1 - v) ** .8 + .005, h, 24, 8, .12))
    crest = spline([(.62, .50, 0), (.95, .08, 0), (1.28, -.55, 0), (1.62, -1.25, 0)])
    for i in range(7):
        p = Vector(crest(i / 6.2))
        d = Vector((.80, .60, 0))
        ob.append(horn('stachel', [tuple(p - d * .15), tuple(p + d * .16 + Vector((.04, .02, 0))), tuple(p + d * .40 + Vector((.12, -.03, 0)))], lambda v: .13 * (1 - v) + .004, h, 16))
    tz = mat('zahn', [(0, (.80, .72, .55)), (1, (.95, .90, .78))], rough=.25, bump=0)
    for z in (.17, -.17):
        for i, x in enumerate((-1.14, -.98, -.82, -.66, -.50, -.36)):
            L = (.26, .15, .17, .13, .13, .10)[i]
            y = -.12 + .10 * (x + 1.14)
            ob.append(horn('z', [(x, y + .04, z), (x - .01, y - L * .5, z), (x + .02, y - L, z)], lambda v: .050 * (1 - v) + .003, tz, 12))
        for i, x in enumerate((-.95, -.80, -.64, -.48)):
            y = -.43 + .30 * (x + .95) * .9
            ob.append(horn('z', [(x, y - .04, z * .8), (x, y + .08, z * .85), (x + .02, y + (.20, .13, .14, .11)[i], z * .85)], lambda v: .042 * (1 - v) + .003, tz, 12))
    ob.append(tube('zunge', [(-.10, -.12, 0), (-.50, -.24, 0), (-.88, -.28, .02), (-1.16, -.18, .04)], [.13, .12, .09, .02], tri('zunge', (.50, .05, .06), rough=.2, Coat_Weight=.8)))
    ob += [eye((-.17, .435, .315), .105, (1.0, .55, .02), True, -.25, (-.30, .10, 1)), N.egg((-1.26, .17, .17), (.045, .035, .03), DARK(), (0, 0, .5), 14)]
    ob += [horn('kinn', [(x, y, 0), (x + .06, y - .14, 0), (x + .16, y - .26, 0)], lambda v: .065 * (1 - v) + .004, h, 14) for x, y in ((-.86, -.60), (-.52, -.50), (-.16, -.38))]
    group(ob, (-.08, .24, 0), (0, 22, 0), .80)
    bpy_light((-1.0, -.2, 1.4), 9, (1, .4, .1))


def goblin_ear():
    m = tri('haut', (.20, .30, .075), .5, 1.5, scale=4, rough=.5, bump=.4, bscale=16, Subsurface_Weight=.1)
    attr_mix(m, 'innen', (.42, .20, .12))

    def f(u, v):
        t = 2 * u - 1
        w = .62 * math.sin(PI * min(1, .13 + .87 * v ** .62)) ** .85 * (1 + .03 * math.sin(v * 22))
        x, y = t * w + .30 * v * v, -1.25 + 2.75 * v
        rim = math.exp(-((abs(t) - .90) / .10) ** 2)
        z = -.30 * (1 - t * t) * math.sin(PI * min(1, .1 + v * .9)) + .10 * rim + .09 * math.exp(-((t + .25 - .3 * v) / .10) ** 2) * (v < .6)
        return x, y, z, max(0, 1 - abs(t) * 1.45) * math.sin(PI * min(1, .15 + .8 * v)) * .9
    ob = [thick(grid('ohr', f, 60, 100, m, attrs=('innen',)), .09), ring('ring', .21, .045, gold(), (-.36, -1.02, .05)), N.egg((.02, -1.22, -.04), (.20, .10, .16), tri('rand', (.35, .06, .03), rough=.7), n=24)]
    group(ob, (-.02, -.05, 0), (0, 18, -20), 1.0)


TIERE = {'goblinohr': goblin_ear, 'wolf': wolf, 'katze': cat, 'pferd': horse, 'rabe': raven, 'drache': dragon}
