# Modelle für Möbel und Dorf-Deko (Schlüssel wie in SHP in core.js).
# +Y ist oben, +Z zeigt nach vorn, der Boden liegt ungefähr bei y=0. show() dreht und passt das Stück ins Bild ein.
# Materialien mit c1_/c2_ sind neutral hell: core.js färbt sie mit Haupt- und Akzentfarbe des Möbelstücks.
# Dafür rendert render.py zusätzlich eine Maske (rot = Hauptfarbe, grün = Akzentfarbe).
import bpy
import tiere as TI
from tiere import *

GREY = ((.30, .285, .27), (.60, .58, .56), (.86, .84, .82))


def tone(name, k=1.0, **kw):
    return mat(name, [(p, tuple(x * k for x in c)) for p, c in zip((.28, .52, .77), GREY)], **kw)


def wd(n=1, along=1, k=1.0):
    """Holz in Haupt- (1) oder Akzentfarbe (2), Maserung entlang der Achse"""
    st = [7, 7, 7]
    st[along] = .8
    return tone(f'c{n}_holz', k, scale=2.4, stretch=st, rough=.5, bump=.45, distort=.6, Coat_Weight=.15)


cl = lambda n=2, k=1.0: tone(f'c{n}_stoff', k * 1.08, scale=3, rough=.92, bump=.35, bscale=60)
st1 = lambda n=1, k=1.0: tone(f'c{n}_stein', k, scale=4, rough=.88, bump=.55, bscale=14)
me = lambda n=1, k=1.0: mat(f'c{n}_metall', [(.3, (.40 * k,) * 3), (.55, (.68 * k,) * 3), (.8, (.92 * k,) * 3)], scale=5, rough=.32, metal=.75, bump=.12, bscale=20, ao=.5)
lf = lambda n=1, k=1.0: tone(f'c{n}_blatt', k, scale=5, rough=.5, bump=.3, Coat_Weight=.2)
linen = lambda: tri('leinen', (.80, .76, .66), .75, 1.15, rough=.95, bump=.4, bscale=40)
iron = lambda: tri('eisen', (.10, .10, .11), .4, 2.2, rough=.4, metal=.8)
water = lambda c=(.05, .22, .30): tri('wasser', c, .7, 1.6, scale=2.5, rough=.05, bump=.25, bscale=5, Coat_Weight=1)
soil = lambda: tri('erde', (.085, .045, .022), rough=1, bump=1, bscale=16)


def show(ob, yaw=-30, pitch=20, fill=1.40, fit=None):
    """Dreiviertelansicht, automatisch mittig und bildfüllend"""
    e = group(ob, (0, 0, 0), (0, 0, 0), 1)
    e.rotation_mode = 'YXZ'
    e.rotation_euler = (math.radians(pitch), math.radians(yaw), 0)
    dg = bpy.context.evaluated_depsgraph_get()
    P = []
    for i in dg.object_instances:
        o = i.object
        if o.type in ('MESH', 'CURVE') and not i.is_instance:
            P += [i.matrix_world @ Vector(c) for c in o.bound_box]
    # Hüllquader reicht als grobe Schätzung, danach genau über die Punkte der Netze
    Q = []
    for i in dg.object_instances:
        o = i.object
        if o.type in ('MESH', 'CURVE'):
            m = o.to_mesh()
            if m and len(m.vertices):
                a = np.empty(len(m.vertices) * 3, dtype=np.float32)
                m.vertices.foreach_get('co', a)
                M = np.array(i.matrix_world)
                Q.append(a.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
            o.to_mesh_clear()
    Q = np.concatenate(Q)
    lo, hi = Q.min(0), Q.max(0)
    zc = (lo[2] + hi[2]) / 2
    s = 2 * fill / max(hi[0] - lo[0], hi[1] - lo[1])
    for _ in range(3):                    # Perspektive: nahe Teile wirken größer
        w = 8.4 / (8.4 - (Q[:, 2] - zc) * s)
        x, y = (Q[:, 0]) * w, (Q[:, 1]) * w
        s = 2 * fill / max(np.ptp(x), np.ptp(y))
    e.scale = (s,) * 3
    e.location = (-(x.min() + x.max()) / 2 * s, -(y.min() + y.max()) / 2 * s, -zc * s)
    return e


def pil(c, s, m, p=3.2, rot=(0, 0, 0), n=60, wob=.02):
    """Kissenform (abgerundeter Quader)"""
    def f(a, d):
        k = (abs(d.x) ** p + abs(d.y) ** p + abs(d.z) ** p) ** (-1 / p)
        k *= 1 + wob * noise.noise(d * 3 + Vector(c))
        return d.x * k * s[0] / 2, d.y * k * s[1] / 2, d.z * k * s[2] / 2
    o = ball('kissen', f, m, n, n * 2 // 3)
    o.location, o.rotation_euler = c, rot
    return o


def tleg(x, z, h, m, r=.09, y=0):
    """Gedrechseltes Bein"""
    o = lathe('bein', [(.001, 0), (r * .8, 0), (r, h * .08), (r * .55, h * .16), (r * .95, h * .34), (r * .8, h * .62), (r * .5, h * .72), (r * 1.05, h * .80), (r * 1.05, h)], m, 32)
    o.location = (x, y, z)
    return o


def legs4(w, d, h, m, r=.09):
    return [tleg(x * w, z * d, h, m, r) for x in (-1, 1) for z in (-1, 1)]


def blossom(p, r, m, n=6, out=(0, .4, 1), eye_m=None):
    """Kleine Blüte, die nach `out` schaut"""
    q = []
    for i in range(n):
        a = i * TAU / n
        o = egg((math.cos(a) * r * .55, math.sin(a) * r * .55, .02), (r * .50, r * .36, r * .16), m, (0, -.35, a), 14)
        o.rotation_euler = (0, 0, a)
        q.append(o)
    q.append(egg((0, 0, r * .10), (r * .26, r * .26, r * .20), eye_m or tri('mitte', (.62, .36, .04), rough=.8), n=12))
    e = group(q)
    e.rotation_euler = Vector(out).to_track_quat('Z', 'Y').to_euler()
    e.location = p
    return e


def foliage(c, r, m, n=420, L=.17, seed=1, dens=lambda d: True, core=True):
    """Dichtes Laub: viele kleine Blätter auf einer (verformten) Kugel, als ein Netz"""
    q, vs, fs = rnd(seed), [], []
    while len(vs) < n * 6:
        d = Vector(q.normal(0, 1, 3)).normalized()
        if not dens(d):
            continue
        k = q.uniform(.86, 1.06)
        p = Vector((c[0] + d.x * r[0] * k, c[1] + d.y * r[1] * k, c[2] + d.z * r[2] * k))
        t = (d * .55 + Vector(q.normal(0, .55, 3)) + Vector((0, -.15, 0))).normalized()
        s = t.cross(d + Vector(q.normal(0, .3, 3))).normalized()
        l = L * q.uniform(.7, 1.25)
        o = len(vs)
        up = s.cross(t) * l * .12
        vs += [p, p + t * l * .45 + s * l * .30 - up, p + t * l * .45 + up, p + t * l * .45 - s * l * .30 - up, p + t * l, p + t * l * .75]
        fs += [(o, o + 1, o + 2), (o, o + 2, o + 3), (o + 1, o + 4, o + 2), (o + 2, o + 4, o + 3)]
    ob = [obj('laub', vs, fs, m)]
    if core:
        dk = tri('kern', (.012, .025, .008), rough=1)
        o = egg(c, tuple(x * .86 for x in r), dk, n=40)
        ob.append(o)
    return ob


def bookrow(x0, x1, y, z, h, seed, d=.30):
    q, ob, x = rnd(seed), [], x0
    C = [(.32, .03, .025), (.04, .10, .25), (.05, .17, .07), (.30, .17, .04), (.17, .05, .16), (.36, .28, .16)]
    M = [leather('ein%d' % i, c) for i, c in enumerate(C)]
    g = BRASS()
    while x < x1 - .05:
        w = q.uniform(.075, .13)
        k = h * q.uniform(.74, .97)
        if x + w > x1:
            break
        t = q.uniform(-.02, .02) if q.random() < .85 else -.14
        ob.append(box('buch', (x + w / 2, y + k / 2, z), (w * .94, k, d), M[int(q.integers(len(M)))], .02, (0, 0, t)))
        ob += [box('bund', (x + w / 2, y + k * f, z + d / 2), (w * .96, .022, .02), g, .004, (0, 0, t)) for f in (.22, .78)]
        x += w + .008
    return ob


# ---------------------------------------------------------------- Betten und Sitzmöbel
def straw_bed(_=0):
    s, q, ob = tone('c1_stroh', 1, scale=6, stretch=(1, 6, 6), rough=.9, bump=.8, bscale=30), rnd(3), []
    ob.append(pil((0, .22, 0), (2.3, .50, 1.35), s, 3.2, wob=.12))
    vs, fs = [], []
    for i in range(1500):
        a = q.uniform(0, TAU)
        k = q.random() ** .4
        x, z = 1.15 * k * math.cos(a), .68 * k * math.sin(a)
        x, z = x * (1.12 if k > .8 else 1), z * (1.12 if k > .8 else 1)
        y = .02 + .47 * max(0, 1 - k ** 5) + q.uniform(0, .05)
        d = Vector((q.normal(), q.normal() * .28, q.normal() * .7)).normalized() * q.uniform(.12, .26)
        n = Vector((0, 1, 0)).cross(d).normalized() * .011
        o, p = len(vs), Vector((x, y, z))
        vs += [p - n, p + n, p + d + n, p + d - n]
        fs.append((o, o + 1, o + 2, o + 3))
    ob.append(obj('halme', vs, fs, tone('c1_halm', 1.12, scale=9, rough=.7, bump=0)))
    b = cl(2)

    def f(u, v):
        x, z = -.10 + 1.10 * u, (v - .5) * 1.72
        y = .54 + .02 * math.sin(x * 9 + z * 3) + .02 * noise.noise(Vector((x * 4, z * 4, 1)))
        e = max(0, abs(z) - .55)
        return x, y - e * 1.45 - .22 * max(0, x - .82), z - math.copysign(e * .45, z)
    ob.append(solid(grid('decke', f, 70, 70, b), .05))
    ob.append(pil((-.78, .56, 0), (.52, .26, .92), linen(), 2.8, (0, 0, .15)))
    show(ob, -28, 32)


def bed(w, canopy=False):
    """Kopfteil hinten (−Z), Fußteil vorn"""
    wo, wx = wd(1), wd(1, 0)
    L, b, ob = 1.12, cl(2), []
    ph = 2.35 if canopy else 1.18
    for x in (-1, 1):
        ob += [box('seite', (x * w, .34, 0), (.09, .26, 2 * L), wd(1, 2), .02), tleg(x * w, -L, ph, wo, .085), tleg(x * w, L, ph if canopy else .78, wo, .085)]
        if not canopy:
            ob += [egg((x * w, y + .04, z), (.10, .10, .10), wo, n=24) for y, z in ((1.18, -L), (.78, L))]
    top = [(-w, .30), (w, .30), (w, .92)] + [(w * math.cos(t), .92 + .30 * math.sin(t)) for t in np.linspace(.15, PI - .15, 18)] + [(-w, .92)]
    k = prism('kopf', top, .08, wx, .02)
    k.location = (0, 0, -L)
    ob += [k, box('fuss', (0, .44, L), (2 * w, .40, .08), wx, .02), box('fl', (0, .66, L), (2 * w, .07, .12), wx, .025)]
    ob.append(pil((0, .50, 0), (2 * w - .06, .34, 2 * L - .08), linen(), 7))

    def f(u, v):
        x, z = (u - .5) * 2 * (w + .16), -.42 + 1.50 * v
        e = max(0, abs(x) - w + .06)
        y = .72 + .025 * math.sin(x * 5 + z * 2.4) + .03 * noise.noise(Vector((x * 2.6, z * 3.1, 2)))
        return x - math.copysign(e * .55, x), y - 1.55 * e - .10 * sst(.95, 1.08, z), z
    ob.append(solid(grid('decke', f, 90, 90, b), .06))
    ob.append(pil((0, .765, -.40), (2 * w + .06, .13, .26), linen(), 4))
    for x in ((0,) if w < .7 else (-w / 2, w / 2)):
        ob.append(pil((x, .82, -.80), (w * 1.5 if w < .7 else w * .92, .30, .46), linen(), 2.7, (.35, 0, 0)))
    if canopy:
        ob += [box('r', (0, ph, z), (2 * w + .22, .14, .12), wx, .03) for z in (-L, L)] + [box('r', (x * w, ph, 0), (.12, .14, 2 * L), wd(1, 2), .03) for x in (-1, 1)]
        ob += [egg((x * w, ph + .14, z * L), (.09, .12, .09), gold(), n=20) for x in (-1, 1) for z in (-1, 1)]
        ob.append(pil((0, ph + .07, 0), (2 * w, .22, 2 * L), b, 5))

        def cur(x0, z0, dx, dz, W):
            def g(u, v):
                g_ = 1 - .55 * math.exp(-((v - .42) / .22) ** 2) * 0 - .35 * v
                s = (u - .5) * W * g_
                r = .05 * math.sin(u * TAU * 4)
                return x0 + dx * s + dz * r, ph - .05 - v * (ph - .22), z0 + dz * s + dx * r
            return solid(grid('vorhang', g, 80, 40, b), .025)
        ob += [cur(x * w, z * (L - .24), 0, 1, .55) for x in (-1, 1) for z in (-1, 1)] + [cur(0, -L + .08, 1, 0, 2 * w)]

        def fr(u, v):
            x = (u - .5) * (2 * w + .1)
            return x, ph - .06 - v * (.16 + .07 * abs(math.sin(u * PI * 5))), L + .07 + .015 * math.sin(u * 60)
        ob.append(solid(grid('volant', fr, 120, 8, b), .03))
    show(ob, -32, 24 if canopy else 30)


def table1():
    m = wd(1, 0)
    ob = [lathe('platte', [(.001, 1.0), (1.15, 1.0), (1.22, 1.04), (1.22, 1.10), (1.17, 1.15), (.001, 1.15)], m), lathe('saeule', [(.30, 1.0), (.16, .92), (.12, .72), (.22, .55), (.24, .42), (.13, .30), (.20, .18), (.001, .14)], wd(1))]
    for i in range(3):
        a = i * TAU / 3 + .5
        ob.append(tube('fuss', [(.08 * math.cos(a), .32, .08 * math.sin(a)), (.42 * math.cos(a), .36, .42 * math.sin(a)), (.66 * math.cos(a), .10, .66 * math.sin(a)), (.86 * math.cos(a), .06, .86 * math.sin(a))], [.10, .09, .08, .09], wd(1)))
    cy = tri('zinn', (.42, .42, .42), .5, 1.6, metal=.8, rough=.35)
    o = lathe('krug', [(.001, 0), (.15, 0), (.17, .10), (.13, .28), (.15, .36), (.11, .36), (.09, .10), (.001, .06)], cy, 40)
    o.location = (-.30, 1.15, .10)
    ob.append(o)
    t = lathe('teller', [(.001, .02), (.22, .02), (.32, .06), (.31, .08), (.20, .04), (.001, .04)], cy, 48)
    t.location = (.32, 1.15, .15)
    ob += [t, egg((.32, 1.24, .15), (.20, .10, .14), tri('brot', (.42, .20, .06), rough=.9, bump=.7), (0, .5, 0), 24)]
    show(ob, -20, 26)


def table2():
    m = wd(1, 0)
    ob = [box('b', (0, 1.05, (i - 1.5) * .29), (3.0, .11, .285), m, .02) for i in range(4)] + [box('z', (0, .92, z), (2.6, .18, .06), m, .015) for z in (-.44, .44)]
    ob += legs4(1.25, .44, 1.0, wd(1), .11) + [box('steg', (0, .25, 0), (2.5, .09, .09), m, .02)] + [box('q', (x, .25, 0), (.09, .09, .9), wd(1, 2), .02) for x in (-1.25, 1.25)]

    def f(u, v):
        x, z = (v - .5) * 2.0, (u - .5) * .52
        return x, 1.125 + .008 * math.sin(x * 7), z
    ob.append(solid(grid('laeufer', f, 14, 60, cl(2)), .025))
    g = BRASS()
    wx = tri('wachs', (.88, .78, .56), .8, 1.1, rough=.45)
    for x, h in ((-.18, .38), (.18, .28)):
        ob += [N.egg((x, 1.16, 0), (.12, .05, .12), g, n=24), tube('k', [(x, 1.16, 0), (x, 1.18 + h, 0)], .055, wx)] + flame((x, 1.18 + h, 0), .22, .055, x + 1, 0)
    show(ob, -26, 24)


def chair():
    m, mx = wd(1), wd(1, 0)
    ob = [box('sitz', (0, .90, 0), (1.05, .10, 1.0), mx, .03), pil((0, 1.0, .02), (.92, .20, .88), cl(2), 4)]
    ob += [tleg(x * .44, .42, .86, m, .075) for x in (-1, 1)]
    for x in (-1, 1):
        ob.append(tube('holm', [(x * .44, 0, -.46), (x * .44, .9, -.44), (x * .45, 1.5, -.50), (x * .46, 2.22, -.66)], [.07, .075, .07, .055], m))
        ob.append(egg((x * .46, 2.25, -.665), (.08, .09, .08), m, n=20))
    ob += [box('lehne', (0, y, z), (.90, h, .06), mx, .025, (-.17, 0, 0)) for y, z, h in ((1.35, -.50, .14), (2.02, -.62, .26))]
    ob += [tube('stab', [(x, 1.35, -.50), (x, 2.0, -.62)], .035, m) for x in (-.26, 0, .26)]
    ob += [box('st', (0, .32, z), (.88, .06, .06), mx, .02) for z in (.42, -.45)] + [box('st', (x, .42, 0), (.06, .06, .86), wd(1, 2), .02) for x in (-.44, .44)]
    show(ob, -32, 20)


def stool():
    m = wd(1)
    ob = [lathe('sitz', [(.001, .95), (.62, .95), (.70, .99), (.70, 1.06), (.64, 1.11), (.001, 1.09)], wd(1, 0)), pil((0, 1.13, 0), (1.10, .16, 1.10), cl(2), 2.4)]
    for i in range(3):
        a = i * TAU / 3 + .9
        c, s = math.cos(a), math.sin(a)
        ob.append(tube('bein', [(.36 * c, .98, .36 * s), (.48 * c, .5, .48 * s), (.62 * c, 0, .62 * s)], [.10, .085, .065], m))
        b = a + TAU / 3
        ob.append(tube('st', [(.50 * c, .42, .50 * s), (.50 * math.cos(b), .42, .50 * math.sin(b))], .04, m))
    show(ob, -20, 24, 1.3)


def bench(outside=False):
    m, mx = wd(1), wd(1, 0)
    g = iron() if outside else m
    ob = [box('b', (0, .84 + .01 * i, .34 - i * .27), (2.7, .08, .25), mx, .025) for i in range(3)]
    ob += [box('l', (0, y, z), (2.7, .20, .07), mx, .025, (-.18, 0, 0)) for y, z in ((1.22, -.44), (1.50, -.50))]
    if outside:
        for x in (-1.12, 1.12):
            ob += [tube('g', [(x, 0, .52), (x, .35, .38), (x, .76, .42), (x, .78, 0), (x, .76, -.30), (x, 1.0, -.40), (x, 1.66, -.58)], .055, g), tube('g', [(x, .76, -.28), (x, .35, -.34), (x, 0, -.52)], .055, g)]
            ob += [tube('arm', [(x, 1.24, -.44), (x, 1.32, 0), (x, 1.22, .42), (x, 1.02, .46), (x, .80, .40)], .05, g), ring('s', .15, .035, g, (x, .38, .02))]
            ob[-1].rotation_euler = (0, PI / 2, 0)
    else:
        ob += [box('l', (0, 1.78, -.56), (2.74, .22, .08), mx, .04, (-.18, 0, 0)), pil((0, .92, .08), (2.24, .14, .74), cl(2), 5)]
        for x in (-1.24, 1.24):
            ob += [box('w', (x, .42, 0), (.10, .84, .80), m, .03), tube('p', [(x, .8, -.36), (x, 1.9, -.60)], .07, m), box('arm', (x, 1.22, .05), (.12, .08, .90), wd(1, 2), .03), tube('p', [(x, .8, .40), (x, 1.2, .40)], .055, m)]
    show(ob, -28, 20)


def sofa():
    c, ob = cl(1), []
    w = wood('fuss', (.8, .7, .6))
    ob += [tleg(x * 1.35, z, .24, w, .10) for x in (-1, 1) for z in (.42, -.40)] + [box('leiste', (0, .26, .50), (2.8, .10, .08), wood('l', (.8, .7, .6), 0), .03)]
    ob += [pil((0, .45, 0), (3.0, .44, 1.1), c, 7), pil((0, 1.05, -.44), (2.9, 1.15, .40), c, 4.5, (-.14, 0, 0))]
    ob += [pil((s * .66, .78, .08), (1.30, .30, .96), c, 4.5) for s in (-1, 1)]
    for s in (-1, 1):
        ob += [pil((s * 1.46, .70, .02), (.34, .85, 1.1), c, 5), N.egg((s * 1.46, 1.10, .02), (.24, .20, .57), c, n=40)]
        r = lathe('schnecke', [(.001, .03), (.08, .04), (.17, .0), (.19, -.03)], w, 40)
        r.rotation_euler, r.location = (PI / 2, 0, 0), (s * 1.46, 1.10, .57)
        ob.append(r)
    ob += [pil((s * 1.02, 1.05, .02), (.58, .56, .24), cl(2), 2.6, (-.30, 0, s * -.12)) for s in (-1, 1)]
    ob += [N.egg((x, y, -.20 - (y - 1.05) * .14), (.035, .035, .025), BRASS(), n=12) for y in (1.12, 1.36) for x in (-.45, 0, .45)]
    ob.append(tube('schwung', [(-1.42, 1.56, -.52), (-.7, 1.66, -.54), (0, 1.80, -.55), (.7, 1.66, -.54), (1.42, 1.56, -.52)], .07, w))
    show(ob, -24, 20)


def throne():
    m, mx, c, g = wd(1), wd(1, 0), cl(2), gold()
    ob = [box('stufe', (0, .08, .1), (1.9, .16, 1.7), st1(9, .55), .03), box('kasten', (0, .55, 0), (1.35, .72, 1.05), mx, .03), pil((0, .98, .06), (1.10, .24, .98), c, 4)]
    b = [(-.66, .9), (.66, .9), (.66, 2.3), (.40, 2.55), (.22, 2.52), (0, 2.95), (-.22, 2.52), (-.40, 2.55), (-.66, 2.3)]
    k = prism('lehne', b, .14, m, .03)
    k.location = (0, 0, -.52)
    ob += [k, pil((0, 1.65, -.42), (.96, 1.20, .14), c, 5)]
    ob += [N.egg((x, y, -.33), (.03, .03, .02), g, n=10) for y in (1.35, 1.65, 1.95) for x in (-.24, 0, .24)]
    for s in (-1, 1):
        ob += [box('pf', (s * .68, 1.2, -.50), (.15, 2.4, .17), m, .03), egg((s * .68, 2.50, -.50), (.12, .15, .12), g, n=24), box('arm', (s * .66, 1.32, .04), (.17, .11, 1.05), wd(1, 2), .04), box('p', (s * .66, .8, .48), (.15, 1.0, .14), m, .03), egg((s * .66, 1.34, .58), (.13, .13, .13), g, n=24)]
        ob += [pil((s * .66, 1.40, .0), (.15, .08, .70), c, 4)]
    dm = tri('rubin', (.55, .01, .02), rough=.06, Coat_Weight=1)
    ob += [egg((0, 2.52, -.43), (.11, .13, .07), dm, n=20), ring('fassung', .13, .03, g, (0, 2.52, -.44))]
    ob += [tube('zier', [(-.6, 2.28, -.43), (-.40, 2.47, -.43), (-.2, 2.44, -.43), (0, 2.80, -.43), (.2, 2.44, -.43), (.40, 2.47, -.43), (.6, 2.28, -.43)], .028, g)]
    show(ob, -26, 16)


# ---------------------------------------------------------------- Schränke und Regale
def shelf():
    m, mx = wd(1), wd(1, 0)
    ob = [box('brett', (0, y, 0), (2.4, .10, .46), mx, .025) for y in (0, .86)] + [box('s', (x, .52, 0), (.10, 1.24, .46), m, .025) for x in (-1.16, 1.16)] + [box('rw', (0, .5, -.20), (2.3, 1.1, .04), mx, .01)]
    ob += bookrow(-1.05, .30, .05, .02, .74, 2) + bookrow(-.35, 1.05, .91, .02, .58, 5)
    ob += [box('buch', (.72, .11 + i * .11, .02), (.52, .10, .34), leather('b%d' % i, c), .02, (0, .2 * i - .2, 0)) for i, c in enumerate(((.30, .04, .03), (.05, .12, .24), (.32, .2, .05)))]
    t = lathe('topf', [(.001, 0), (.14, 0), (.20, .16), (.17, .30), (.20, .34), (.15, .34), (.14, .05), (.001, .04)], N.clay(), 40)
    t.location = (-.78, .91, .02)
    ob += [t]
    show(ob, -26, 14)


def bookcase():
    m, mx = wd(1), wd(1, 0)
    ob = [box('s', (x, 1.45, 0), (.12, 2.9, .56), m, .02) for x in (-1.0, 1.0)] + [box('rw', (0, 1.45, -.25), (1.95, 2.8, .05), m, .01)]
    ob += [box('b', (0, y, 0), (1.95, .09, .52), mx, .02) for y in (.10, .80, 1.50, 2.20)] + [box('kranz', (0, 2.92, .02), (2.32, .14, .70), mx, .05), box('kr2', (0, 2.80, .01), (2.18, .12, .62), mx, .04), box('sockel', (0, .03, .02), (2.2, .14, .64), mx, .03)]
    for i, y in enumerate((.145, .845, 1.545, 2.245)):
        ob += bookrow(-.92, .92 if i != 1 else .25, y, .04, .58 if i < 3 else .50, 11 + i, .34)
    ob += [k for k in [lathe('kugel', [(.001, 0), (.18, 0), (.10, .06), (.05, .10), (.17, .22), (.20, .32), (.15, .44), (.001, .50)], BRASS(), 40)]]
    ob[-1].location = (.58, .845, .06)
    show(ob, -26, 12)


def wardrobe():
    m, mx, g = wd(1), wd(1, 0), BRASS()
    ob = [box('k', (0, 1.4, 0), (1.9, 2.5, .85), m, .03), box('sockel', (0, .14, .02), (2.02, .24, .95), mx, .03), box('kranz', (0, 2.72, .02), (2.14, .16, 1.0), mx, .06)]
    gb = [(-.95, 0), (.95, 0), (.70, .16), (.30, .22), (0, .42), (-.30, .22), (-.70, .16)]
    p = prism('giebel', gb, .10, mx, .03)
    p.location = (0, 2.80, .44)
    ob.append(p)
    d = wd(1, 1, .82)
    for s in (-1, 1):
        ob.append(box('t', (s * .47, 1.42, .44), (.88, 2.26, .06), m, .02))
        for y, h in ((1.92, 1.0), (.82, .86)):
            ob += [box('f', (s * .47, y, .47), (.62, h, .02), d, .01)] + [box('r', (s * .47 + a, y, .485), (.05, h + .05, .04), m, .015) for a in (-.32, .32)] + [box('r', (s * .47, y + b, .485), (.68, .05, .04), mx, .015) for b in (-h / 2, h / 2)]
        ob += [egg((s * .09, 1.36, .54), (.05, .05, .05), g, n=16), tube('gr', [(s * .09, 1.34, .55), (s * .09, 1.18, .56)], .018, g)]
    ob += [box('pf', (s * .93, 1.42, .43), (.10, 2.3, .10), m, .03) for s in (-1, 1)]
    show(ob, -28, 12)


def closed_chest():
    m, g = wd(1, 0), iron()
    ob = [box('k', (0, .45, 0), (2.2, .85, 1.25), m, .03)]

    def lid(u, v):
        a = PI * u
        return (v - .5) * 2.2, .90 + .45 * math.sin(a), .62 * math.cos(a)
    ob.append(thick(grid('deckel', lid, 40, 20, m), .08))
    for s in (-1, 1):
        ob.append(prism('wange', [(.60 * math.cos(t), .45 * math.sin(t)) for t in np.linspace(0, PI, 24)], .07, wd(1), .01))
        ob[-1].rotation_euler, ob[-1].location = (0, PI / 2, 0), (s * 1.07, .90, 0)
    for x in (-.85, 0, .85):
        ob += [box('band', (x, .45, 0), (.17, .88, 1.31), g, .02), thick(grid('band', lambda u, v, x=x: (x + (v - .5) * .17, .90 + .49 * math.sin(PI * u), .66 * math.cos(PI * u)), 40, 6, g), .04)]
        ob += [N.egg((x, y, .665), (.035, .035, .025), g, n=10) for y in (.12, .45, .78)]
    b = BRASS()
    ob += [box('kante', (0, .90, .64), (2.26, .07, .06), g, .02), box('schloss', (0, .74, .69), (.32, .38, .07), b, .05), egg((0, .76, .73), (.05, .05, .02), DARK(), n=14), box('sl', (0, .66, .73), (.035, .14, .02), DARK(), 0)]
    r = ring('griff', .17, .035, g, (1.15, .5, 0), arc=.5, start=PI)
    r.rotation_euler = (0, PI / 2, 0)
    show(ob + [r], -28, 24)


def desk():
    m, mx, g = wd(1), wd(1, 0), BRASS()
    ob = [box('pl', (0, 1.12, 0), (2.8, .11, 1.25), mx, .03), pil((0, 1.18, .08), (1.35, .03, .75), leather('auflage', (.05, .13, .07)), 9, wob=0)]
    for s in (-1, 1):
        ob += [box('kast', (s * .98, .60, -.02), (.74, .92, 1.05), m, .025)]
        ob += [o for y in (.92, .64, .33) for o in (box('sch', (s * .98, y, .52), (.62, .24, .05), mx, .02), N.egg((s * .98, y, .57), (.045, .045, .04), g, n=14))]
        ob += [tleg(s * .98 + a, z, .15, m, .07) for a in (-.3, .3) for z in (-.45, .45)]
    ob += [box('r', (0, .62, -.50), (1.3, .85, .05), m, .01), box('sch', (0, .98, .50), (1.18, .17, .05), mx, .02)]
    p = PAPER()
    ob += [box('blatt', (-.10, 1.215, .10), (.50, .012, .62), p, 0, (0, .18, 0)), box('blatt', (.12, 1.205, .02), (.50, .012, .62), p, 0, (0, -.16, 0))]
    ob += [box('zeile', (-.10 + .02 * i, 1.224, -.10 + i * .075), (.34, .004, .014), INK(), 0, (0, .18, 0)) for i in range(5)]
    t = lathe('tinte', [(.001, 0), (.12, 0), (.13, .10), (.06, .17), (.07, .21), (.04, .21), (.001, .15)], tri('glas', (.02, .03, .07), rough=.06, Coat_Weight=1), 32)
    t.location = (.62, 1.18, -.18)
    f, k = K.feather((.62, 1.30, -.18), 1.15, .85, linen(), .11, .3)
    ob += [t, f, k] + bookrow(-1.2, -.75, 1.18, -.35, .48, 8)
    show(ob, -26, 26)


# ---------------------------------------------------------------- Feuer und Licht
def hearth():
    s, s2, ob, q = st1(1), st1(2, 1.05), [], rnd(4)
    for r in range(7):
        y = .14 + r * .24
        for x in np.arange(-1.15 + .16 * (r % 2), 1.25, .36):
            if abs(x) < .72 and y < 1.12:
                continue
            ob.append(box('st', (x, y, .0), (.35, .23, .9 + .04 * q.random()), s, .05, (0, 0, .01 * q.normal())))
    ob += [box('sims', (0, 1.76, .06), (2.9, .16, 1.16), s2, .05), box('sims2', (0, 1.64, .04), (2.6, .10, 1.02), s2, .03), box('herd', (0, -.04, .22), (2.8, .14, 1.5), s2, .04)]
    for r in range(4):
        w = 1.0 - r * .10
        ob += [box('ab', (x * w, 1.98 + r * .25, -.10), (w, .24, .7 - .05 * r), s, .05) for x in (-.5, .5)] if r % 2 else [box('ab', (0, 1.98 + r * .25, -.10), (w * 1.05, .24, .7 - .05 * r), s, .05), box('ab', (-.72 * w, 1.98 + r * .25, -.10), (.42 * w, .24, .7 - .05 * r), s, .05), box('ab', (.72 * w, 1.98 + r * .25, -.10), (.42 * w, .24, .7 - .05 * r), s, .05)]
    ob += [box('loch', (0, .6, -.36), (1.6, 1.3, .1), tri('russ', (.02, .014, .010), rough=1), 0)]
    lg = wood('scheit', (.7, .6, .5), 0)
    ob += [tube('scheit', [(-.52, .12, .10), (.50, .16, .22)], .10, lg), tube('scheit', [(-.46, .13, .34), (.52, .13, .10)], .10, lg), tube('scheit', [(-.36, .28, .20), (.38, .30, .24)], .09, lg)]
    ob += flame((0, .22, .2), .95, .42, .7, 5)
    ob += [N.egg((x, 1.98, .30), (.10, .15, .10), N.clay(), n=20) for x in (-1.05,)] + bookrow(.65, 1.1, 1.85, .25, .36, 4, .24)
    bpy_light((0, .1, 1.2), 30, (1, .45, .12))
    show(ob, -20, 12)


def stove():
    t, r, g, ob = tone('c1_kachel', 1.08, scale=2, rough=.12, bump=.1, Coat_Weight=1), tone('c2_kachel', 1.05, scale=2, rough=.15, bump=.1, Coat_Weight=1), iron(), []
    for z0, w, y0, n, k in ((0, 1.7, .30, 3, 4), (-.05, 1.25, 1.75, 3, 3)):
        a = w / k
        ob.append(box('kern', (0, y0 + n * a / 2, z0), (w - .06, n * a, w * .78 - .06), tri('fuge', (.30, .27, .23), rough=1), 0))
        for i in range(k):
            for j in range(n):
                x, y = -w / 2 + (i + .5) * a, y0 + (j + .5) * a
                if y0 < 1 and i in (1, 2) and j < 2:
                    continue
                ob += [box('ka', (x, y, z0 + w * .39), (a * .95, a * .95, .06), t, .025), N.egg((x, y, z0 + w * .39 + .025), (a * .25, a * .25, .035), r, n=20)]
        for i in range(3):
            for j in range(n):
                for s in (-1, 1):
                    b = w * .78 / 3
                    ob += [box('ka', (s * w / 2, y0 + (j + .5) * a, z0 - w * .39 + (i + .5) * b), (.06, a * .95, b * .95), t, .025), N.egg((s * (w / 2 + .025), y0 + (j + .5) * a, z0 - w * .39 + (i + .5) * b), (.035, a * .25, a * .25), r, n=16)]
    ob += [box('sims', (0, 1.66, -.0), (1.90, .16, 1.52), r, .05), box('krone', (0, 3.06, -.05), (1.46, .15, 1.16), r, .05), box('sockel', (0, .24, 0), (1.86, .14, 1.48), r, .04)]
    ob += [tleg(x * .75, z * .55, .20, g, .10) for x in (-1, 1) for z in (-1, 1)]
    ob += [box('tuer', (0, .70, .68), (.80, .78, .08), g, .05), box('glut', (0, .66, .725), (.50, .40, .02), glow('glut', (1, .28, .03), 1.6), .01)] + [box('git', (x, .66, .745), (.035, .42, .03), g, .005) for x in (-.16, 0, .16)] + [N.egg((.33, .95, .74), (.04, .04, .04), BRASS(), n=12)]
    show(ob, -28, 14)


def lampf():
    m = me(1)
    ob = [lathe('fuss', [(.001, 0), (.52, 0), (.54, .06), (.40, .13), (.16, .20), (.09, .32), (.06, .5), (.10, .60), (.055, .70), (.05, 1.35), (.10, 1.45), (.05, 1.55), (.05, 2.0), (.001, 2.05)], m)]
    sh = mat('schirm', [(.3, (.80, .52, .20)), (.7, (.95, .72, .36))], scale=3, stretch=(6, 1, 6), rough=.9, bump=.3, ao=.2, Emission_Color=(1, .55, .18, 1), Emission_Strength=.55)
    ob += [thick(lathe('schirm', [(.72, 1.92), (.62, 2.18), (.46, 2.50), (.34, 2.78)], sh, 80), .02), lathe('r', [(.70, 1.90), (.74, 1.90), (.75, 1.96), (.71, 1.96)], m), lathe('r', [(.33, 2.75), (.37, 2.75), (.37, 2.81), (.33, 2.81)], m), egg((0, 2.92, 0), (.06, .10, .06), m, n=20), tube('d', [(0, 2.0, 0), (0, 2.9, 0)], .025, m)]
    ob += [tube('fr', [(.72 * math.cos(a), 1.92, .72 * math.sin(a)), (.72 * math.cos(a), 1.80, .72 * math.sin(a))], .018, m, 6) for a in np.linspace(0, TAU, 30, endpoint=False)]
    show(ob, 0, 8)


def candelabra():
    m = me(1)
    wx = tri('wachs', (.88, .78, .56), .8, 1.1, rough=.45, Subsurface_Weight=.3)
    ob = [lathe('fuss', [(.001, 0), (.50, 0), (.52, .07), (.34, .16), (.12, .24), (.08, .40), (.15, .52), (.07, .64), (.06, 1.05), (.13, 1.16), (.06, 1.26), (.06, 1.50), (.001, 1.52)], m)]
    for s in (-1, 1):
        ob.append(tube('arm', [(0, 1.12, 0), (s * .30, .84, 0), (s * .74, .96, 0), (s * .76, 1.32, 0)], [.05, .05, .045, .05], m))
        ob.append(ring('schn', .10, .025, m, (s * .30, 1.16, 0)))
    for x, y, h in ((-.76, 1.32, .52), (0, 1.52, .62), (.76, 1.32, .44)):
        t = lathe('teller', [(.001, 0), (.08, 0), (.22, .06), (.23, .09), (.10, .08), (.11, .16), (.08, .16), (.001, .10)], m, 40)
        t.location = (x, y, 0)
        ob += [t, tube('k', [(x, y + .1, 0), (x, y + .1 + h, 0)], .075, wx), tube('tr', [(x + .06, y + .1 + h, .04), (x + .08, y + h * .7, .05)], .025, wx)] + flame((x, y + .10 + h, 0), .38, .085, x + 2, 0)
    show(ob, -14, 12)


def street_lantern():
    m, gl = me(1), mat('licht', [(.3, (1, .62, .22)), (.7, (1, .82, .45))], scale=2, bump=0, ao=0, rough=.2, Emission_Color=(1, .55, .15, 1), Emission_Strength=1.0)
    ob = [lathe('mast', [(.001, 0), (.42, 0), (.42, .12), (.26, .20), (.20, .38), (.12, .50), (.09, .8), (.14, .9), (.08, 1.0), (.07, 2.0), (.15, 2.12), (.08, 2.2), (.20, 2.28), (.001, 2.30)], m)]
    cage = [(.24, 2.30), (.36, 2.95)]
    for i in range(6):
        a, b = i * TAU / 6, (i + 1) * TAU / 6
        P = lambda r, y, a: (r * math.cos(a), y, r * math.sin(a))
        ob += [obj('glas', [P(.23, 2.32, a), P(.23, 2.32, b), P(.35, 2.94, b), P(.35, 2.94, a)], [(0, 1, 2, 3)], gl, False), tube('k', [P(.25, 2.30, a), P(.37, 2.96, a)], .028, m), tube('k', [P(.37, 2.95, a), P(.37, 2.95, b)], .035, m)]
    o = lathe('dach', [(.48, 2.95), (.46, 3.0), (.22, 3.18), (.12, 3.32), (.05, 3.36), (.08, 3.44), (.001, 3.54)], m, 6, 0)
    ob += [o, tube('quer', [(-.42, 2.05, 0), (.42, 2.05, 0)], .035, m)] + [egg((s * .44, 2.05, 0), (.06, .06, .06), m, n=16) for s in (-1, 1)]
    show(ob, -15, 10)


def firebowl():
    m, ob = me(1), []
    ob.append(lathe('schale', [(.10, .42), (.60, .52), (.98, .78), (1.10, 1.02), (1.18, 1.04), (1.17, 1.10), (1.04, 1.08), (.90, .84), (.55, .62), (.001, .58)], m))
    for i in range(3):
        a = i * TAU / 3 + .5
        c, s = math.cos(a), math.sin(a)
        ob.append(tube('bein', [(.98 * c, .96, .98 * s), (.72 * c, .5, .72 * s), (.66 * c, .2, .66 * s), (.92 * c, 0, .92 * s)], [.05, .065, .06, .075], m))
    lg, q = wood('scheit', (.6, .5, .42)), rnd(2)
    for i in range(7):
        a = i * TAU / 7
        ob.append(tube('scheit', [(.80 * math.cos(a), .92, .80 * math.sin(a)), (.05 * math.cos(a), 1.38, .05 * math.sin(a))], .10, lg))
    ob += [N.egg((.6 * math.cos(a) * r, .98, .6 * math.sin(a) * r), (.13, .09, .12), glow('glut', (1, .22, .02), .9), n=10) for a, r in zip(q.uniform(0, TAU, 20), q.uniform(.2, 1.2, 20))]
    ob += flame((0, 1.02, 0), 1.75, .66, .3, 6)
    bpy_light((0, .3, 1.6), 25, (1, .45, .12))
    show(ob, -10, 16)


# ---------------------------------------------------------------- Teppiche, Bilder, Wandschmuck
def rug(big):
    c, d, ob = cl(1), cl(2), []
    w, h = (1.5, 1.05) if big else (1.2, .85)
    wav = lambda x, y: .03 * math.sin(x * 2.4 + y) + .02 * math.sin(y * 4)
    ob.append(solid(grid('teppich', lambda u, v: ((u - .5) * 2 * w, (v - .5) * 2 * h, wav((u - .5) * 2 * w, (v - .5) * 2 * h)), 60, 50, c), .05))

    def line(P, r=.022, close=True):
        P = P + [P[0]] if close else P
        Q = []
        for a, b in zip(P, P[1:]):
            Q += [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in np.linspace(0, 1, 14, endpoint=False)]
        ob.append(tube('muster', [(x, y, wav(x, y) + .008) for x, y in Q + [Q[0]]], r, d, 6))
    R_ = lambda k: [(-w + k, -h + k), (w - k, -h + k), (w - k, h - k), (-w + k, h - k)]
    line(R_(.10), .035)
    line(R_(.30), .020)
    if big:
        line([(-.80, 0), (0, -.55), (.80, 0), (0, .55)], .035)
        line([(-.55, 0), (0, -.38), (.55, 0), (0, .38)], .02)
        dots = [(x, s * (h - .20)) for x in np.arange(-1.2, 1.3, .3) for s in (-1, 1)] + [(s * (w - .20), y) for y in (-.6, -.3, 0, .3, .6) for s in (-1, 1)] + [(sx * 1.0, sy * .55) for sx in (-1, 1) for sy in (-1, 1)]
    else:
        dots = [(x, s * (h - .20)) for x in np.arange(-.9, 1.0, .3) for s in (-1, 1)]
        line([(.36 * math.cos(t), .30 * math.sin(t)) for t in np.linspace(0, TAU, 12, endpoint=False)], .035)
    ob += [prism('raute', [(x - .06, y), (x, y - .06), (x + .06, y), (x, y + .06)], .05, d, .01) for x, y in dots]
    ob += [prism('stern', [(p * (.5 if big else .7), q * (.5 if big else .7)) for p, q in star4(.42)], .07, d, .01)]
    for o in ob[-len(dots) - 1:]:
        o.location = (0, 0, .03)
    q = rnd(1)
    ob += [tube('franse', [(s * w, y, 0), (s * (w + .10), y + .01 * q.normal(), -.02), (s * (w + .20), y + .03 * q.normal(), 0)], .018, linen(), 6) for s in (-1, 1) for y in np.arange(-h + .03, h, .065)]
    show(ob, -8, -48)


def frame(w, h, m, d=.10, t=.17):
    ob = []
    for s in (-1, 1):
        ob += [prism('r', [(-w - t, s * (h + t)), (w + t, s * (h + t)), (w, s * h), (-w, s * h)][::-s or 1], d, m, .035), prism('r', [(s * (w + t), -h - t), (s * (w + t), h + t), (s * w, h), (s * w, -h)][::s], d, m, .035)]
        ob += [N.egg((s * (w + t * .5), y * (h + t * .5), d * .5), (.10, .10, .05), m, n=20) for y in (-1, 1)]
    ob += [N.egg((x, s * (h + t * .5), d * .5), (.07, .05, .04), m, n=16) for x in (-.4, 0, .4) for s in (-1, 1)]
    return ob


def picture(kind):
    """Gerahmtes Ölgemälde: Leinwand als bemaltes Relief"""
    m = me(2)
    w, h = (.80, 1.05) if kind == 1 else (1.22, .86)
    n = noise.noise

    def pix(x, y):
        k = lambda s, o=0: n(Vector((x * s, y * s, o)))
        if kind == 0:                    # Hügel mit Fluss im Abendlicht
            c = mix((.86, .56, .26), (.16, .30, .52), sst(-.05, .8, y + .10 * k(2)))
            c = mix(c, (.92, .78, .58), sst(.15, .4, k(1.6, 3) - .02) * .7)
            if y < .22 + .22 * math.sin(x * 2.1 + .8) + .05 * k(5):
                c = mix((.16, .22, .30), (.30, .34, .36), .5 + k(6))
            if y < -.08 + .13 * math.sin(x * 1.7 - 1) + .02 * k(9):
                c = mix((.06, .13, .035), (.24, .30, .06), .5 + k(5, 2))
            r = abs(x - .25 * math.sin(y * 5) - .1) - .30 * max(0, -y - .02) ** 1.0
            if y < -.10 and r < 0:
                c = (.42, .55, .60)
            for tx, ty, tr in ((-.80, .02, .36), (-.42, -.18, .20), (.95, -.10, .26)):
                if (x - tx) ** 2 + ((y - ty) * .85) ** 2 < (tr * (1 + .35 * k(6, tx))) ** 2:
                    c = mix((.02, .06, .015), (.16, .24, .04), .5 + k(9) + (y - ty))
                if abs(x - tx) < .035 and ty - tr * 1.5 < y < ty - tr * .5:
                    c = (.05, .025, .01)
            return c
        if kind == 1:                    # Porträt eines Edelmanns
            c = mix((.045, .03, .02), (.20, .13, .07), sst(1.0, .1, math.hypot(x + .15, y - .2)) + .3 * k(3))
            e = lambda cx, cy, rx, ry, w=.10: sst(1 + w, 1 - w, math.hypot((x - cx) / rx, (y - cy) / ry))
            sh = sst(-.95, -.12, y + 1.0 * max(0, abs(x) - .20) ** 1.3)          # Schultern
            if y < -.10:
                c = mix(c, mix((.030, .035, .060), (.13, .15, .24), .55 - x * .9 + .3 * k(4)), sst(-.14, -.20, y + .85 * max(0, abs(x) - .14)))
                if y + .85 * max(0, abs(x) - .14) < -.22 and abs(abs(x) - .34 - .10 * y) < .035:
                    c = (.62, .42, .12)
                g_ = math.hypot(x / .34, (y + .22) / .26)
                if abs(g_ - 1) < .06 and y < -.22:
                    c = (.80, .56, .18)
                c = mix(c, (.55, .02, .02), e(0, -.52, .055, .065))
            c = mix(c, (.07, .032, .014), e(0, .26, .37, .47))                   # Haar
            c = mix(c, (.07, .032, .014), e(-.02, -.02, .33, .26))
            c = mix(c, (.40, .20, .11), e(.0, -.10, .13, .20))                   # Hals
            f = mix((.30, .13, .065), (.86, .58, .40), .66 - (x + .06) * 1.9 + .10 * k(5) + .25 * y)
            c = mix(c, f, e(0, .19, .235, .335, .05))
            c = mix(c, (.62, .22, .14), .35 * (e(-.12, .08, .07, .05, .6) + e(.12, .08, .07, .05, .6)))
            for q_ in (-.095, .095):
                c = mix(c, (.25, .11, .06), .7 * e(q_, .235, .062, .045, .5))     # Augenhöhle
                c = mix(c, (.80, .74, .66), e(q_, .222, .042, .018, .2))
                c = mix(c, (.05, .03, .02), e(q_ + .006, .222, .019, .020, .2))
                c = mix(c, (.07, .03, .015), e(q_, .292 - .25 * abs(abs(x) - .08), .068, .013, .3))
            c = mix(c, (.28, .12, .06), .75 * e(.032, .14, .017, .085, .6))        # Nase
            c = mix(c, (.95, .70, .52), .6 * e(-.008, .13, .017, .07, .6))
            c = mix(c, (.22, .08, .045), .8 * e(0, .052, .045, .014, .4))
            bart = e(0, -.075, .19, .13, .15)
            c = mix(c, (.085, .038, .016), max(bart * (1 - e(0, -.03, .075, .032, .3)), e(0, .018, .105, .020, .3)))
            c = mix(c, (.50, .17, .12), e(0, -.028, .055, .018, .3))
            hut = e(.0, .56, .47, .105, .06) if y < .60 else e(-.02, .60, .36, .24, .06)
            c = mix(c, mix((.10, .008, .010), (.40, .03, .03), .6 - x * .9 + .3 * k(4)), hut)
            c = mix(c, (.75, .52, .16), e(-.18, .56, .045, .045, .2))
            fe = abs(x - .22 - .28 * (y - .55) ** 1.0 * 1.2) / .07 if y > .52 else 9
            c = mix(c, mix((.62, .58, .50), (.92, .90, .84), .5 + .5 * math.sin((y - x) * 60)), sst(1.1, .8, fe) * sst(.92, .84, y))
            return c
        if kind == 2:                    # Schiff in rauer See
            c = mix((.62, .60, .52), (.10, .17, .26), sst(-.1, .8, y + .3 * k(1.8)))
            sea = -.18 + .07 * math.sin(x * 5 + 1) + .03 * math.sin(x * 11)
            hull = -.18 < x < .62 and -.26 < y + .10 * (x - .2) ** 2 * -3 < -.02 and y > -.27 + .4 * max(0, .0 - x) + .5 * max(0, x - .45)
            for mx_, top, wd_ in ((.05, .50, .17), (.32, .66, .21)):
                if abs(x - mx_) < .012 and -.05 < y < top + .06:
                    c = (.06, .03, .015)
                for a, b in ((.02, top * .5), (top * .54, top)):
                    if a < y < b and abs(x - mx_ + .04 * math.sin((y - a) / (b - a) * PI)) < wd_ * (1 - .3 * y):
                        c = mix((.60, .50, .34), (.93, .88, .74), .5 - (x - mx_) * 2)
            if hull:
                c = mix((.07, .03, .012), (.26, .12, .045), .5 + (y + .1) * 3)
            if y < sea:
                c = mix((.012, .06, .10), (.10, .26, .32), .5 + .5 * math.sin(y * 34 + 3 * math.sin(x * 4)) + k(4))
                if math.sin(y * 34 + 3 * math.sin(x * 4) + 2 * k(5)) > .90 or y > sea - .02:
                    c = (.72, .80, .80)
            return c
        if kind == 3:                    # Stillleben mit Obst und Krug
            c = mix((.03, .018, .01), (.16, .09, .045), sst(1.4, 0, math.hypot(x + .5, y - .3)))
            if y < -.34:
                c = mix((.13, .055, .022), (.36, .18, .07), .5 + k(3) + .3 * math.sin(y * 40) * 0)
            if abs(x + .62) < .25 * math.sqrt(max(0, 1 - ((y + .10) / .48) ** 2)) + .06 and -.55 < y < .52:
                c = mix((.05, .10, .16), (.40, .56, .66), sst(.25, -.25, x + .62 + .08))
            for fx, fy, r, cc in ((-.08, -.36, .24, (.52, .02, .015)), (.36, -.40, .22, (.72, .30, .03)), (.15, -.10, .22, (.46, .42, .04)), (.72, -.42, .17, (.50, .03, .03))) + tuple((.60 + .12 * (i % 3) - .06 * (i // 3 % 2), -.18 + .10 * (i // 3), .085, (.13, .03, .15)) for i in range(9)):
                d = math.hypot(x - fx, y - fy)
                if d < r:
                    q = sst(r * 1.7, 0, math.hypot(x - fx + r * .35, y - fy - r * .4))
                    c = mix(tuple(t * .18 for t in cc), tuple(min(1, t * 1.5 + .06) for t in cc), q)
                    if math.hypot(x - fx + r * .38, y - fy - r * .42) < r * .13:
                        c = (.95, .90, .80)
            return c
        c = mix((.90, .34, .05), (.13, .02, .02), sst(-.4, .9, y + .4 * k(1.7)))      # Drachenjagd
        c = mix(c, (1, .74, .30), sst(.55, .05, math.hypot(x + .55, y - .15)) * .8)
        if y < -.52 + .08 * math.sin(x * 3) + .03 * k(8):
            c = mix((.02, .012, .010), (.09, .04, .02), .5 + k(5))
        if math.hypot((x + .72) * 1.5, y + .36) < .16 or math.hypot(x + .72, y + .15) < .055:
            c = (.42, .42, .46) if x < -.72 else (.12, .12, .14)
        if abs((y + .22) - .9 * (x + .62)) < .016 and -.62 < x < -.28:
            c = (.85, .85, .85)
        return c
    nx = 300
    ny = int(nx * h / w)
    vs, fs, col = [], [], []
    for j in range(ny):
        for i in range(nx):
            x, y = (i / (nx - 1) - .5) * 2 * w, (j / (ny - 1) - .5) * 2 * h
            vs.append((x, y, .006 * n(Vector((x * 30, y * 9, 0)))))
            col.append((*[max(0, min(1, t)) for t in pix(x / w * (1.22 if kind != 1 else .80), y / h * (.86 if kind != 1 else 1.05))], 1))
    fs = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    p = mat('oel', [(0, (1, 1, 1)), (1, (1, 1, 1))], rough=.42, bump=.25, bscale=40, ao=0)
    o = obj('bild', vs, fs, p)
    a = o.data.attributes.new('farbe', 'FLOAT_COLOR', 'POINT')
    a.data.foreach_set('color', np.array(col, dtype=np.float32).ravel())
    nt = p.node_tree
    t = nt.nodes.new('ShaderNodeAttribute')
    t.attribute_name = 'farbe'
    nt.links.new(t.outputs['Color'], nt.nodes[p['p']].inputs['Base Color'])
    ob = [o]
    if kind == 4:                        # Drache flach auf die Leinwand legen
        TI.dragon()
        e = [q for q in bpy.data.objects if q.type == 'EMPTY' and q.parent is None][-1]
        k = group([], (.22, .10, .035))
        e.parent, k.scale = k, (.56, .56, .015)
        ob.append(k)
    show(ob + frame(w, h, m), -12, 6)


def heraldic_lion(k, m, z):
    """Schlichtes Wappenzeichen: Krone über Schwert"""
    ob = [prism('kr', [(x * k, y * k) for x, y in ((-.42, 0), (.42, 0), (.52, .50), (.24, .26), (0, .62), (-.24, .26), (-.52, .50))], .05, m, .012)]
    ob += [prism('s', [(x * k, y * k) for x, y in ((-.075, -.12), (-.075, -1.05), (0, -1.25), (.075, -1.05), (.075, -.12))], .05, m, .012), box('p', (0, -.22 * k, 0), (.62 * k, .11 * k, .05), m, .012)]
    for o in ob:
        o.location = Vector(o.location) + Vector((0, 0, z))
    return ob


def tapestry():
    c, d, w = cl(1), cl(2), wood('stab', (.9, .8, .7), 0)
    wav = lambda x, y: .05 * math.sin(x * 5 + .6) * sst(1.1, -.6, y) + .02 * math.sin(x * 11 + y)
    ob = [solid(grid('tuch', lambda u, v: ((u - .5) * 2.7, (v - .5) * 1.9, wav((u - .5) * 2.7, (v - .5) * 1.9)), 90, 60, c), .04), tube('stab', [(-1.55, 1.0, 0), (1.55, 1.0, 0)], .06, w)]
    ob += [N.egg((s * 1.60, 1.0, 0), (.11, .11, .11), BRASS(), n=24) for s in (-1, 1)] + [box('schl', (x, .98, 0), (.13, .16, .15), c, .03) for x in np.linspace(-1.2, 1.2, 7)]
    P = lambda k: [(-1.35 + k, -.95 + k), (1.35 - k, -.95 + k), (1.35 - k, .88 - k), (-1.35 + k, .88 - k)]
    for k, r in ((.12, .035), (.26, .018)):
        Q = P(k) + [P(k)[0]]
        L = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(Q, Q[1:]) for t in np.linspace(0, 1, 16, endpoint=False)]
        ob.append(tube('rand', [(x, y, wav(x, y) + .02) for x, y in L + [L[0]]], r, d, 6))
    ob += heraldic_lion(.62, d, .07)
    for s in (-1, 1):                    # Ranken
        L = [(s * (.55 + .16 * math.sin(t * 6)), -.55 + 1.15 * t) for t in np.linspace(0, 1, 30)]
        ob.append(tube('ranke', [(x, y, wav(x, y) + .03) for x, y in L], .022, d, 6))
        ob += [N.egg((x + s * .11 * (1 if i % 2 else -1), y, wav(x, y) + .04), (.10, .05, .02), d, (0, 0, .6 * (1 if i % 2 else -1)), 12) for i, (x, y) in enumerate(L[2::4])]
        ob += [N.egg((s * .98, y, wav(s * .98, y) + .04), (.07, .07, .02), d, n=14) for y in (-.45, 0, .45)]
    ob += [tube('q', [(x, -.95, wav(x, -.95)), (x, -1.14, wav(x, -.95) + .01)], .028, d, 6) for x in np.arange(-1.3, 1.35, .10)]
    show(ob, -14, 6)


def banner():
    c, d, w = cl(1), cl(2), wood('stab', (.9, .8, .7), 0)
    sp = lambda x: -1.15 - .45 * (1 - abs(x) / .8)
    wav = lambda x, v: .07 * math.sin(x * 6) * v
    ob = [solid(grid('tuch', lambda u, v: ((u - .5) * 1.6, 1.2 + v * (sp((u - .5) * 1.6) - 1.2), wav((u - .5) * 1.6, v)), 60, 60, c), .035), tube('stab', [(-1.0, 1.25, 0), (1.0, 1.25, 0)], .06, w)]
    ob += [N.egg((s * 1.05, 1.25, 0), (.11, .11, .11), BRASS(), n=24) for s in (-1, 1)]
    ob.append(tube('schnur', [(-.9, 1.28, 0), (-.4, 1.62, 0), (0, 1.80, 0), (.4, 1.62, 0), (.9, 1.28, 0)], .025, BRASS()))
    E_ = [(-.70, 1.1)] + [(-.70, 1.1 - t * 2.2) for t in (.3, .6, .9)] + [(0, -1.47), (.70, -.88), (.70, -.2), (.70, .5), (.70, 1.1)]
    L = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(E_, E_[1:]) for t in np.linspace(0, 1, 10, endpoint=False)]
    ob.append(tube('rand', [(x, y, wav(x, (1.2 - y) / 2.6) + .02) for x, y in L], .035, d, 6))
    ob += heraldic_lion(1.0, d, .08)
    ob += [tube('quaste', [(0, -1.60, 0), (0, -1.85, .02)], [.05, .09], d)]
    show(ob, -18, 4)


def mirror():
    f = me(1)
    gl = mat('spiegel', [(.3, (.62, .70, .76)), (.7, (.86, .92, .95))], scale=1.2, stretch=(1, .5, 1), rough=.06, metal=.75, bump=0, ao=.1)
    E_ = lambda k: [(.92 * k * math.cos(t), 1.25 * k * math.sin(t)) for t in np.linspace(0, TAU, 80, endpoint=False)]
    ob = [prism('glas', E_(.90), .06, gl, 0)]
    ob += [tube('rahmen', [(x, y, 0) for x, y in E_(k) + E_(k)[:3]], r, f) for k, r in ((.98, .12), (.86, .035))]
    for i in range(24):
        a = i * TAU / 24
        ob.append(N.egg((1.03 * math.cos(a), 1.34 * math.sin(a), .03), (.09, .07, .07), f, (0, 0, a), 14))
    ob += [N.egg((0, 1.42, .05), (.17, .20, .09), f, n=24)] + [tube('sch', [(s * .10, 1.38, .05), (s * .34, 1.56, .05), (s * .52, 1.40, .05), (s * .40, 1.30, .05)], [.06, .055, .045, .03], f) for s in (-1, 1)]
    ob += [box('glanz', (x, y, .035), (w, 1.5, .005), mat('gl', [(0, (.92, .97, 1)), (1, (.92, .97, 1))], bump=0, ao=0, rough=.3, Emission_Color=(.8, .9, 1, 1), Emission_Strength=.18), 0, (0, 0, -.6)) for x, y, w in ((-.18, .20, .14), (.06, .05, .05))]
    show(ob, -16, 4)


def trophy(kind):
    """Tierkopf auf Holzwappen"""
    w = wd(1) if kind < 2 else wood('brett', (.9, .8, .7))
    S_ = [(-.75, .75), (0, .92), (.75, .75), (.72, -.10), (.40, -.75), (0, -1.05), (-.40, -.75), (-.72, -.10)][::-1]
    b = [prism('brett', S_, .14, w, .05), prism('brett2', [(x * .84, y * .84) for x, y in S_], .20, w, .03)]
    skin = tri('haut', (.16, .10, .06), rough=.9)
    blk = tri('nase', (.02, .015, .014), rough=.3, Coat_Weight=.5)
    ob = []
    if kind == 0:
        P = lerp_chain([(0, -.45, .15, .42, .36), (0, -.05, .55, .32, .32), (0, .25, .80, .29, .30)], 5) + lerp_chain([(0, .22, .95, .25, .26), (0, .0, 1.30, .17, .20), (0, -.10, 1.46, .13, .14)], 5)
        P += [('k', (s * .20, .38, .72), (s * .78, .55, .62), .17, .45) for s in (-1, 1)]
        h = blob(P, skin)
        ob += [h, coat(h, 14000, lambda c: .06 + .10 * (c.z < .6), lambda c: Vector((c.x * .3, -.5, -1)), lambda c: mix((.34, .17, .07), (.70, .58, .42), sst(.0, -.4, c.y - .3 * (c.z - .8)) * .6 + sst(1.2, 1.4, c.z) * .4), 2)]
        ob += [N.egg((0, -.06, 1.585), (.10, .075, .05), blk, n=18)] + [eye((s * .215, .22, 1.02), .065, (.10, .045, .015), False, 0, (s * 1, .2, .55)) for s in (-1, 1)]
        ge = tone('c2_geweih', 1, scale=4, stretch=(2, 1, 2), rough=.6, bump=.6)
        for s in (-1, 1):
            ob.append(horn('g', [(s * .14, .48, .72), (s * .45, .95, .55), (s * .95, 1.35, .55), (s * 1.05, 2.0, .80)], lambda v: .075 * (1 - .75 * v), ge, 20))
            for p, q in (((s * .20, .60, .68), (s * .28, .88, 1.12)), ((s * .58, 1.08, .55), (s * .52, 1.55, .85)), ((s * .92, 1.32, .55), (s * .72, 1.95, .60)), ((s * 1.0, 1.55, .62), (s * 1.38, 1.80, .70))):
                m_ = tuple((a + c) / 2 + d for a, c, d in zip(p, q, (s * .05, -.04, .05)))
                ob.append(horn('e', [p, m_, q], lambda v: .055 * (1 - .8 * v), ge, 16))
    elif kind == 1:
        P = [('e', (0, .05, .35), (.58, .62, .50)), ('e', (0, .0, .75), (.44, .42, .42))] + lerp_chain([(0, -.10, 1.0, .30, .28), (0, -.22, 1.42, .21, .20), (0, -.24, 1.55, .20, .08)], 5)
        P += [('k', (s * .34, .42, .48), (s * .56, 1.02, .50), .20, .4) for s in (-1, 1)]
        h = blob(P, skin)
        ob += [h, coat(h, 15000, lambda c: (.10 + .16 * sst(.2, .6, c.y) if c.z < 1.25 else .03), lambda c: Vector((c.x * .5, .1, -1)), lambda c: mix((.13, .085, .055), (.36, .26, .17), noise.noise(c * 4) + .4), 2, .02)]
        ob += [N.egg((0, -.24, 1.62), (.20, .17, .05), tri('ruessel', (.30, .16, .12), rough=.5), n=26)] + [N.egg((s * .075, -.23, 1.665), (.04, .055, .02), blk, n=12) for s in (-1, 1)]
        ob += [eye((s * .33, .14, 1.06), .055, (.20, .06, .02), False, 0, (s * .7, .2, 1)) for s in (-1, 1)]
        zn = tone('c2_zahn', 1.1, scale=3, rough=.3, bump=.15)
        ob += [horn('z', [(s * .17, -.38, 1.40), (s * .36, -.34, 1.50), (s * .40, -.08, 1.52), (s * .32, .12, 1.50)], lambda v: .06 * (1 - .8 * v), zn, 18) for s in (-1, 1)]
    else:
        TI.wolf()
        e = [o for o in bpy.data.objects if o.type == 'EMPTY' and o.parent is None][-1]
        bpy.context.view_layer.update()
        e.scale, e.rotation_euler, e.location = (.72,) * 3, (0, 0, 0), (0, .15, .35)
        ob.append(e)
    show(b + ob, -30, 4)


# ---------------------------------------------------------------- Einzelstücke fürs Haus
def longclock():
    m, mx, g = wd(1), wd(1, 0), BRASS()
    ob = [box('fuss', (0, .30, 0), (1.05, .60, .70), m, .03), box('leib', (0, 1.35, 0), (.74, 1.6, .50), m, .03), box('kopf', (0, 2.62, .02), (1.02, .98, .66), m, .03), box('s', (0, .64, 0), (1.12, .10, .76), mx, .03), box('s', (0, 2.12, .01), (1.0, .10, .66), mx, .03), box('s', (0, .04, .01), (1.16, .12, .80), mx, .03)]
    gb = prism('g', [(-.58, 0), (.58, 0), (.58, .10), (.30, .22), (0, .44), (-.30, .22), (-.58, .10)], .72, mx, .03)
    gb.location = (0, 3.10, .02)
    ob += [gb, N.egg((0, 3.62, .02), (.08, .12, .08), g, n=20)]
    zf = flat(lathe('zb', [(.001, .03), (.36, .03), (.40, .0), (.40, -.03)], tri('blatt', (.85, .78, .60), .85, 1.1, rough=.4, bump=.05), 60), (0, 2.62, .36))
    ob += [zf, ring('r', .40, .035, g, (0, 2.62, .38))]
    k = INK()
    ob += [box('st', (.31 * math.sin(i * PI / 6), 2.62 + .31 * math.cos(i * PI / 6), .395), (.03, .09, .01), k, 0, (0, 0, -i * PI / 6)) for i in range(12)]
    ob += [box('z1', (.09, 2.70, .40), (.045, .24, .015), k, 0, (0, 0, -.85)), box('z2', (-.06, 2.74, .405), (.035, .32, .015), k, 0, (0, 0, .35))]
    ob += [box('fenster', (0, 1.35, .255), (.48, 1.25, .02), DARK(), 0)] + [box('r', (x, 1.35, .265), (.06, 1.36, .05), m, .015) for x in (-.27, .27)] + [box('r', (0, y, .265), (.60, .06, .05), mx, .015) for y in (.68, 2.02)]
    ob += [box('pst', (.03, 1.45, .28), (.028, .95, .02), g, 0, (0, 0, .06)), flat(lathe('pl', [(.001, .03), (.12, .02), (.15, 0), (.12, -.02), (.001, -.03)], g, 40), (.06, .96, .29))]
    ob += [tube('sl', [(s * .44, 2.18, .32), (s * .44, 3.05, .32)], .045, mx) for s in (-1, 1)]
    show(ob, -26, 10)


def knight_figure(m, base=0):
    """Steinerner Ritter, auf das Schwert gestützt"""
    P = [('e', (0, 1.30, 0), (.40, .46, .27)), ('e', (0, 1.52, 0), (.52, .22, .27)), ('e', (0, .92, 0), (.33, .26, .24)), ('e', (0, 2.10, .02), (.21, .27, .24)), ('e', (0, 1.80, 0), (.14, .16, .14))]
    for s in (-1, 1):
        P += lerp_chain([(s * .17, .85, 0, .20, .20), (s * .20, .42, .02, .15, .16), (s * .21, .08, .0, .12, .14)], 5) + [('e', (s * .22, .05, .12), (.13, .09, .24))]
        P += lerp_chain([(s * .52, 1.52, 0, .17, .18), (s * .54, 1.14, .14, .12, .13), (s * .20, 1.02, .42, .10, .10), (s * .05, 1.04, .46, .11, .10)], 5)
    P += [('e', (0, 2.12, .20), (.05, .20, .07))]
    ob = [blob(P, m, .035, 5)]
    ob += [box('visier', (0, 2.14, .235), (.30, .035, .05), DARK(), 0), box('v', (0, 2.02, .24), (.03, .14, .05), DARK(), 0)]
    ob += [tube('gr', [(0, .92, .46), (0, 1.22, .46)], .045, m), N.egg((0, 1.26, .46), (.075, .075, .075), m, n=16), box('par', (0, .92, .46), (.50, .075, .09), m, .025), box('kl', (0, .46, .46), (.13, .90, .05), m, .02)]

    def cape(u, v):
        x = (u - .5) * (1.0 + .45 * v)
        return x, 1.66 - 1.60 * v, -.20 - .10 * v + .05 * math.sin(u * 22) * v - .10 * math.cos((u - .5) * PI)
    ob.append(thick(grid('umhang', cape, 60, 40, m), .06))
    ob += [N.egg((s * .52, 1.60, 0), (.22, .13, .23), m, n=28) for s in (-1, 1)]
    return ob


def plinth(m, w=1.25, h=.5):
    return [box('so', (0, -h + .07, 0), (w, .14, w), m, .03), box('so', (0, -h / 2, 0), (w * .80, h, w * .80), m, .03), box('so', (0, -.04, 0), (w * .93, .11, w * .93), m, .03)]


def statue():
    m = st1(1)
    show(knight_figure(m) + plinth(m, 1.25, .45), -22, 10)


def monument():
    m, m2 = st1(1), st1(2, 1.05)
    ob = knight_figure(m) + plinth(m, 1.35, 1.05) + [box('st', (0, -1.16, 0), (1.9, .18, 1.9), m, .03), box('st', (0, -1.33, 0), (2.4, .18, 2.4), m, .03)]
    ob += [box('tafel', (0, -.50, .55), (.72, .46, .05), BRASS(), .02)] + [box('z', (0, -.38 - .10 * i, .58), (.50 - .1 * (i % 2), .025, .01), INK(), 0) for i in range(3)]
    show(ob, -24, 10)


def armor_stand():
    m, c, w = me(1), cl(2), wood('st', (.9, .8, .7))
    ob = [tube('st', [(0, 0, 0), (0, 2.4, 0)], .06, w), box('f', (0, .05, 0), (1.1, .10, .14), wood('f', (.9, .8, .7), 0), .03), box('f', (0, .05, 0), (.14, .10, 1.0), wood('g', (.9, .8, .7), 2), .03)]

    def torso_(u, v):
        a, y = u * TAU, .95 + v * 1.0
        w_ = float(np.interp(v, [0, .22, .60, .88, 1], [.40, .34, .50, .46, .20]))
        d = float(np.interp(v, [0, .22, .60, .88, 1], [.30, .26, .36, .28, .16]))
        return w_ * math.cos(a), y, -d * math.sin(a) + .05 * (math.sin(-a) > 0) * (1 - abs(math.cos(a))) * math.sin(v * PI)
    ob.append(thick(grid('harnisch', torso_, 80, 40, m, wrapu=True), .03))

    def skirt_(u, v):
        a = u * TAU
        r = 1 + .035 * abs(math.sin(a * 8))
        return (.40 + .17 * v) * r * math.cos(a), 1.0 - .58 * v, -(.30 + .16 * v) * r * math.sin(a)
    ob.append(thick(grid('rock', skirt_, 160, 16, c, wrapu=True), .03))
    ob += [tube('guertel', [(.405 * math.cos(t), 1.0, .31 * math.sin(t)) for t in np.linspace(0, TAU + .2, 34)], .05, leather('g', (.12, .05, .02))), box('sch', (0, 1.0, .35), (.16, .14, .05), BRASS(), .03)]
    for s in (-1, 1):
        ob += [N.egg((s * (.50 + .05 * i), 1.80 - .10 * i, 0), (.24 - .02 * i, .15, .25 - .02 * i), m, (0, 0, -s * .5), 30) for i in range(3)]
        ob += [tube('arm', [(s * .60, 1.6, 0), (s * .66, 1.25, .04), (s * .58, .92, .14)], [.12, .11, .10], m), N.egg((s * .66, 1.27, .03), (.14, .10, .14), m, n=20), N.egg((s * .56, .82, .17), (.11, .14, .11), m, n=20)]
    ob += [lathe('helm', [(.24, 2.02), (.25, 2.06), (.24, 2.30), (.25, 2.48), (.19, 2.64), (.08, 2.73), (.001, 2.75)], m), box('v', (0, 2.38, .245), (.32, .035, .04), DARK(), 0), box('g', (0, 2.30, .25), (.045, .50, .05), m, .015)] + [N.egg((s * .10 + .0, 2.18 - .05 * i, .245), (.014, .014, .01), DARK(), n=8) for s in (-1, 1) for i in range(3)]
    ob += [tube('busch', [(0, 2.72, 0), (0, 3.0, -.05), (0, 2.95, -.35), (0, 2.55, -.45)], [.05, .13, .13, .04], c)]
    show(ob, -24, 8)


def barrel():
    m, g, ob = wd(1), iron(), []
    P = spline([(.72, -1.15), (.90, -.6), (.97, 0), (.90, .6), (.72, 1.15)])
    n = 18
    for i in range(n):
        def f(u, v, i=i):
            r, y = P(v)
            a = (i + .5 + (u - .5) * .94) * TAU / n
            return r * math.cos(a), y, r * math.sin(a)
        ob.append(solid(grid('daube', f, 6, 30, m), .10))
    for y in (-1.0, -.52, .52, 1.0):
        r = P((y + 1.15) / 2.3)[0] + .13
        ob.append(lathe('reif', [(r - .02, y - .08), (r + .035, y - .08), (r + .035, y + .08), (r - .02, y + .08)], g))
        ob += [N.egg(((r + .04) * math.cos(a), y, (r + .04) * math.sin(a)), (.03, .03, .03), g, n=8) for a in (1.0, 1.25)]
    ob += [box('deckel', (x, 1.04, 0), (.235, .06, 2 * math.sqrt(max(.02, .66 ** 2 - x * x))), wd(1, 2), .01) for x in np.arange(-.48, .5, .24)]
    ob += [lathe('innen', [(.001, 1.0), (.68, 1.0)], DARK())]
    show(ob, 0, 24)


def crate_():
    m, mx, mz, ob = wd(1), wd(1, 0), wd(1, 2), []
    for s in (-1, 1):
        for i in range(4):
            y = -.72 + i * .48
            ob += [box('b', (0, y, s * .98), (1.9, .45, .08), mx, .02), box('b', (s * .98, y, 0), (.08, .45, 1.9), mz, .02)]
        ob += [box('p', (s * .86, 0, k * 1.06), (.24, 1.98, .08), m, .02) for k in (-1, 1)] + [box('p', (s * 1.06, 0, k * .86), (.08, 1.98, .24), m, .02) for k in (-1, 1)]
        ob += [box('q', (0, k * .86, s * 1.05), (1.5, .24, .07), mx, .02) for k in (-1, 1)] + [box('q', (s * 1.05, k * .86, 0), (.07, .24, 1.5), mz, .02) for k in (-1, 1)]
    ob += [box('dia', (0, 0, 1.04), (.22, 1.95, .06), m, .02, (0, 0, -.76)), box('dia', (1.04, 0, 0), (.06, 1.95, .22), m, .02, (.76, 0, 0))]
    ob += [box('d', ((i - 1.5) * .50, .99, 0), (.48, .08, 2.0), mz, .02) for i in range(4)] + [box('dl', (0, 1.05, z), (2.0, .06, .22), mx, .02) for z in (-.7, .7)]
    g = iron()
    ob += [N.egg((sx * .86, sy * .86, 1.11), (.035, .035, .02), g, n=10) for sx in (-1, 1) for sy in (-1, 1)] + [N.egg((1.11, sy * .86, sx * .86), (.02, .035, .035), g, n=10) for sx in (-1, 1) for sy in (-1, 1)]
    show(ob, -32, 24)


def spinet():
    m, mx, ob = tone('c1_lack', 1, scale=2.4, stretch=(.8, 7, 7), rough=.18, bump=.12, Coat_Weight=.8), wd(1, 0), []
    ob += [box('k', (0, 1.28, -.10), (2.7, .44, 1.0), m, .04), box('b', (0, 1.10, .44), (2.7, .14, .36), m, .03), box('pult', (0, 1.88, -.30), (1.05, .62, .05), m, .03, (-.25, 0, 0))]
    ob += [box('w', (s * 1.30, 1.26, .42), (.11, .26, .40), m, .04) for s in (-1, 1)]
    dl = box('deckel', (0, 1.92, -.62), (2.72, .92, .06), m, .02, (-.18, 0, 0))
    ob.append(dl)
    ob += legs4(1.22, .46, 1.05, wd(1), .11)
    hell, dk = tri('weiss', (.84, .79, .66), .85, 1.1, rough=.25), tri('schwarz', (.02, .016, .014), rough=.25)
    n = 28
    for i in range(n):
        x = -1.22 + (i + .5) * 2.44 / n
        ob.append(box('t', (x, 1.20, .45), (2.44 / n * .92, .07, .30), hell, .008))
        if i % 7 not in (2, 6):
            ob.append(box('s', (x + 1.22 / n, 1.255, .38), (.045, .06, .17), dk, .008))
    p = PAPER()
    ob += [box('noten', (s * .22, 1.94, -.25), (.42, .52, .02), p, 0, (-.25, s * -.1, 0)) for s in (-1, 1)] + [box('l', (s * .22, 1.78 + .09 * i, -.20 - .023 * i), (.32, .012, .01), INK(), 0, (-.25, 0, 0)) for s in (-1, 1) for i in range(5)]
    g = BRASS()
    ob += [box('zier', (0, 1.42, .405), (2.4, .02, .01), g, 0)] + [N.egg((s * .9, 1.52, .25), (.05, .02, .05), g, n=14) for s in (-1, 1)]
    show(ob, -24, 22)


def globe_():
    m, w = me(1), wood('gestell', (.9, .7, .6))
    sea = mat('c2_meer', [(.3, (.55, .60, .62)), (.7, (.85, .90, .92))], scale=3, rough=.35, bump=.1, Coat_Weight=.5)
    q = Vector((4.2, 1.1, 7.7))

    def f(a, d):
        k = noise.fractal(d * 1.35 + q, 1, 2, 5)
        l = sst(.02, .07, k)
        r = 1.0 + .018 * l
        g = max(math.exp(-((math.asin(max(-1, min(1, d.y))) * 6 / PI % 1 - .5) / .025) ** 2), math.exp(-((a * 12 / TAU % 1 - .5) / .03) ** 2)) * .5
        return d.x * r, d.y * r, d.z * r, l, l * sst(.12, .30, k), g
    s = ball('kugel', f, sea, 300, 200, attrs=('land', 'berg', 'netz'))
    attr_mix(sea, 'land', (.42, .34, .13))
    attr_mix(sea, 'berg', (.20, .12, .05))
    attr_mix(sea, 'netz', (.16, .10, .06))
    gl = group([s, tube('achse', [(0, -1.2, 0), (0, 1.2, 0)], .045, m), N.egg((0, 1.22, 0), (.08, .08, .08), m, n=16), ring('mer', 1.13, .05, m, n=80)], (0, 0, 0), (0, 0, -23), 1)
    hz = ring('hor', 1.24, .09, w, n=80, flat=.6)
    hz.rotation_euler = (PI / 2, 0, 0)
    ob = [gl, hz] + [tube('bein', [(1.24 * math.cos(a), -.02, 1.24 * math.sin(a)), (.95 * math.cos(a), -.85, .95 * math.sin(a)), (.40 * math.cos(a), -1.30, .40 * math.sin(a)), (.78 * math.cos(a), -1.80, .78 * math.sin(a))], [.07, .08, .08, .09], w) for a in (.6, .6 + TAU / 4, .6 + TAU / 2, .6 + TAU * .75)] + [N.egg((0, -1.34, 0), (.34, .12, .34), w, n=30)]
    show(ob, -10, 14)


def aquarium():
    m, ob = wd(1, 0), []
    wt = mat('wasser', [(.3, (.03, .17, .24)), (.7, (.10, .42, .52))], scale=1.4, stretch=(1, .6, 1), rough=.1, bump=0, ao=.2, Emission_Color=(.06, .30, .38, 1), Emission_Strength=.25)
    ob += [box('wa', (0, 1.0, -.44), (2.7, 1.42, .04), wt, 0), box('fuss', (0, .16, 0), (2.95, .26, 1.1), m, .04), box('rand', (0, 1.80, 0), (2.95, .14, 1.1), m, .04)]
    ob += [box('p', (x * 1.41, 1.0, z * .49), (.10, 1.6, .10), wd(1), .025) for x in (-1, 1) for z in (-1, 1)] + [box('seite', (s * 1.40, 1.0, 0), (.02, 1.42, .95), wt, 0) for s in (-1, 1)]
    q, sd = rnd(3), tri('sand', (.62, .46, .24), rough=1, bump=.6, bscale=30)
    ob += [grid('sand', lambda u, v: ((u - .5) * 2.75, .36 + .07 * noise.noise(Vector((u * 5, v * 3, 0))), (v - .5) * .95), 60, 24, sd)]
    ob += [N.egg((x, .42, z), (r, r * .7, r), stone(), (0, x, 0), 16) for x, z, r in ((-1.0, .1, .22), (-.72, .28, .12), (.95, -.1, .26))]
    gr = green('pfl', (.05, .30, .05))
    for x0, z0, k in ((-1.05, -.1, 5), (.45, -.25, 5), (1.12, .1, 4)):
        for i in range(k):
            x = x0 + .09 * (i - k / 2)
            h = q.uniform(.6, 1.05)
            ph = q.uniform(0, 6)
            ob.append(tube('p', [(x + .07 * math.sin(ph + t * 5) * t, .38 + h * t, z0) for t in np.linspace(0, 1, 7)], [.035, .055, .055, .05, .045, .03, .005], gr, 6))
    ko = tone('c2_koralle', 1.1, scale=6, rough=.7)
    ob += [tube('ko', [(-.15, .38, .1), (-.15 + dx * .5, .60, .1), (-.15 + dx, .60 + h, .1)], [.05, .045, .03], ko, 8) for dx, h in ((-.22, .22), (-.06, .38), (.10, .30), (.26, .18))]

    def fisch(x, y, z, k, c, s):
        fm = tri('fisch', c, .6, 1.4, scale=6, rough=.25, Coat_Weight=.6)
        P = [N.egg((0, 0, 0), (.24 * k, .15 * k, .07 * k), fm, n=26), prism('sw', [(-.20 * k, 0), (-.42 * k, .16 * k), (-.35 * k, 0), (-.42 * k, -.16 * k)][::-1], .02, fm, .005), prism('fl', [(-.10 * k, .12 * k), (.08 * k, .13 * k), (-.10 * k, .25 * k)], .02, fm, .005)]
        P += [N.egg((.14 * k, .03 * k, .065 * k), (.035 * k,) * 3, tri('w', (.9, .9, .85)), n=10), N.egg((.15 * k, .03 * k, .09 * k), (.02 * k,) * 3, INK(), n=8), box('str', (.02 * k, 0, 0), (.05 * k, .27 * k, .135 * k), tri('st', (.92, .88, .80)), .01)]
        e = group(P)
        e.location, e.rotation_euler = (x, y, z), (0, 0 if s > 0 else PI - .3, 0)
        return e
    ob += [fisch(-.45, 1.15, .28, 1.35, (.90, .22, .02), 1), fisch(.62, 1.35, .20, 1.1, (.90, .62, .05), -1), fisch(.70, .84, .30, .95, (.10, .25, .75), 1)]
    bl = tri('blase', (.85, .95, 1), .9, 1.05, rough=.05, Coat_Weight=1)
    ob += [N.egg((.10 + .05 * math.sin(i * 2), .95 + i * .13, .25), (.03 + .004 * i,) * 3, bl, n=12) for i in range(5)]
    show(ob, -18, 10)


def bathtub():
    m, g, ob = wd(1), BRASS(), []
    n = 26
    E_ = lambda a, k: (1.38 * k * math.cos(a), .86 * k * math.sin(a))
    for i in range(n):
        def f(u, v, i=i):
            a = (i + .5 + (u - .5) * .93) * TAU / n
            x, z = E_(a, .82 + .18 * v)
            return x, v * (1.10 + .28 * max(0, math.cos(a)) ** 3), z
        ob.append(solid(grid('daube', f, 6, 12, m), .10))
    for y in (.20, .82):
        P = [E_(t, .825 + .18 * y / 1.1 + .10) for t in np.linspace(0, TAU, 60, endpoint=False)]
        ob.append(tube('reif', [(x, y, z) for x, z in P + P[:3]], .05, g))
    wa = tone('c2_wasser', 1.1, scale=2.5, rough=.05, bump=.25, bscale=6, Coat_Weight=1)
    ob.append(grid('wasser', lambda u, v: (*(lambda p: (p[0], .92 + .01 * math.sin(p[0] * 9 + p[1] * 7), p[1]))(E_(-u * TAU, .93 * max(.001, v))),), 60, 20, wa, wrapu=True))
    q, sc = rnd(5), tri('schaum', (.93, .94, .95), .92, 1.05, rough=.4, bump=.1, Subsurface_Weight=.2)
    for i in range(80):
        a, k = q.uniform(0, TAU), q.uniform(0, 1) ** .6 * .5
        r = q.uniform(.06, .16)
        ob.append(N.egg((-.45 + k * math.cos(a) * 1.3, .95 + .20 * (1 - k * 1.6) * q.random() + .03, .05 + k * math.sin(a)), (r, r, r), sc, n=14))
    tu = linen()

    def cloth_(u, v):
        x = .20 + u * .52
        t = (v - .3) * 1.3
        z0 = .80 - .02 * u
        return (x, 1.17 - max(0, t) * 1.0 + .02 * math.sin(u * 9), z0 + (.09 if t > 0 else t * .9) + .03 * math.sin(u * 14) * max(0, t))
    ob.append(solid(grid('tuch', cloth_, 40, 30, tu), .04))
    show(ob, -22, 28)


def basket(cat_=True):
    m, ob = tone('c1_weide', 1, scale=8, stretch=(1, 1, 1), rough=.7, bump=.4), []
    n = 25
    for j in range(8):
        y = .06 + j * .085
        r = .95 + .20 * (j / 7)
        if j > 4:
            fr = lambda t: 1 if abs((t - PI / 2 + PI) % TAU - PI) > .62 else 0
        P = []
        for i in range(n * 4 + 3):
            t = i / (n * 4) * TAU
            k = r + .035 * math.cos(t * n / 2 * 1.0 * 2 / 2 + PI * j)
            dip = .10 * j / 7 * math.exp(-((t - PI / 2) / .55) ** 2)
            P.append((k * math.cos(t) * 1.18, y - dip * 1.6, k * math.sin(t) * .90))
        ob.append(tube('rute', P, .052, m, 8, res=3))
    P = [(1.18 * 1.19 * math.cos(t), .76 - .16 * math.exp(-((t - PI / 2) / .55) ** 2), 1.18 * .91 * math.sin(t)) for t in np.linspace(0, TAU, 40, endpoint=False)]
    for ph in (0, PI):
        ob.append(tube('rand', [(x * (1 + .035 * math.cos(i * 2.2 + ph)), y + .05 * math.sin(i * 2.2 + ph), z * (1 + .035 * math.cos(i * 2.2 + ph))) for i, (x, y, z) in enumerate(P + P[:3])], .055, m))
    ob.append(pil((0, .34, 0), (2.12, .42, 1.56), cl(2), 2.6, wob=.08))
    ob += [N.egg((.5, .55, .25), (.17, .17, .17), tri('wolle', (.55, .05, .05), rough=1, bump=.6), n=24)] + [ring('faden', .172 - .01 * i, .012, tri('f', (.62, .08, .07)), (.5, .55, .25)) for i in range(3)]
    for i, o in enumerate(ob[-3:]):
        o.rotation_euler = (i * .9, i * 1.1, 0)
    show(ob, -14, 34)


def harp():
    m, g = me(1), BRASS()
    st = tone('c2_saite', 1.15, scale=2, rough=.3, bump=0)
    ob = [tube('saeule', [(-.95, .20, 0), (-.98, 1.2, 0), (-.95, 2.35, 0)], [.10, .085, .10], m), tube('hals', [(-.95, 2.35, 0), (-.72, 2.62, 0), (-.30, 2.36, 0), (.20, 2.02, 0), (.62, 2.30, 0), (.86, 2.12, 0)], [.10, .13, .10, .10, .12, .09], m)]
    ob += [tube('koerper', [(-.92, .22, 0), (-.40, .55, 0), (.30, 1.30, 0), (.84, 2.10, 0)], [.17, .24, .18, .10], m), box('fuss', (-.62, .08, 0), (1.15, .16, .62), m, .05), ring('schn', .17, .055, m, (-1.02, 2.66, 0), arc=.8, start=-1.2)]
    hals = spline([(-.95, 2.35), (-.72, 2.52), (-.30, 2.30), (.20, 2.02), (.62, 2.24), (.86, 2.12)])
    for i in range(13):
        t = i / 12
        x = -.80 + t * 1.46
        y0 = float(np.interp(x, [-.92, -.40, .30, .84], [.28, .66, 1.36, 2.10]))
        k = np.interp(x, [-.95, -.72, -.30, .20, .62, .86], [2.35, 2.50, 2.30, 2.02, 2.24, 2.12])
        ob += [tube('s', [(x, y0, .0), (x, k, .0)], .013, st, 6), N.egg((x, k, .09), (.028, .028, .05), g, n=8)]
    ob += [N.egg((-.95, y, .0), (.13, .06, .13), m, n=24) for y in (.45, 2.05)]
    show(ob, -16, 6)


# ---------------------------------------------------------------- Pflanzen
def pot(m, r=.52, h=.75):
    return [lathe('topf', [(.001, 0), (r * .66, 0), (r * .70, .04), (r * .92, h * .80), (r * 1.06, h * .82), (r * 1.08, h), (r * .96, h), (r * .90, h * .86), (.001, h * .86)], m, 64), lathe('erde', [(.001, h * .90), (r * .92, h * .88)], soil(), 40)]


def frond(p, a, L, H, m, n=15, w=.30, fall=1.5):
    """Gefiederter Wedel: Mittelrippe mit Blättchen, als ein Netz"""
    vs, fs = [], []
    c, s = math.cos(a), math.sin(a)
    q = lambda t: Vector((p[0] + c * L * t, p[1] + H * (t * fall - (fall - .15) * t * t) * 1.6, p[2] + s * L * t))
    side = Vector((-s, 0, c))
    for i in range(n * 2):
        t = .10 + .88 * i / (n * 2)
        d = (q(t + .02) - q(t)).normalized()
        k = w * math.sin(PI * min(1, .18 + t * .80)) ** .8
        for e in (-1, 1):
            b0 = q(t)
            v = (side * e + d * .55 + Vector((0, -.25, 0))).normalized()
            o = len(vs)
            vs += [b0 - d * .022, b0 + v * k * .5 + d * .035, b0 + v * k, b0 + v * k * .5 - d * .03, b0 + v * k * .5 + Vector((0, .02, 0))]
            fs += [(o, o + 1, o + 4), (o + 1, o + 2, o + 4), (o + 2, o + 3, o + 4), (o + 3, o, o + 4)]
    return [obj('wedel', vs, fs, m), tube('rippe', [tuple(q(t)) for t in np.linspace(0, 1, 8)], [.022, .022, .02, .018, .015, .012, .009, .004], m, 6)]


def potplant(kind):
    q, g = rnd(4), lf(1, 1.05)
    t = N.clay() if kind != 3 else N.clay()
    ob = pot(tone('c2_topf', 1, scale=4, rough=.7, bump=.3) if kind < 3 else t)
    if kind == 0:
        for i in range(20):
            ob += frond((0, .68, 0), i * 2.4, q.uniform(.75, 1.10), q.uniform(.55, 1.25) * (1 if i < 12 else 1.25), g, 13, .24)
    elif kind == 1:
        w = wood('stamm', (.8, .65, .5))
        ob.append(tube('stamm', [(0, .6, 0), (.06, 1.2, 0), (0, 1.9, 0)], [.13, .10, .09], w))
        ob += [N.egg((.045 * math.sin((y - .6) * 2.4), y, 0), (.13, .03, .13), w, n=20) for y in np.arange(.75, 1.9, .10)]
        for i in range(15):
            ob += frond((0, 1.90, 0), i * 2.4, q.uniform(.85, 1.15), q.uniform(.25, .95), g, 16, .26)
    elif kind == 2:
        def f(H, r0):
            def k(u, v):
                a = u * TAU
                r = r0 * math.sin(PI * min(1, .30 + .70 * v)) ** .55 * (1 + .10 * math.cos(a * 10))
                return r * math.cos(a), H * v, r * math.sin(a), max(0, math.cos(a * 10)) ** 8
            return k
        c = lf(1, .95)
        b = grid('kaktus', f(1.75, .36), 160, 60, c, wrapu=True, attrs=('rippe',))
        attr_mix(c, 'rippe', (.80, .80, .72))
        b.location = (0, .60, 0)
        ob.append(b)
        for s, y, h in ((-1, 1.30, .55), (1, 1.05, .72)):
            ob.append(tube('arm', [(s * .22, y, 0), (s * .62, y + .02, 0), (s * .66, y + .30, 0), (s * .64, y + h, 0), (s * .64, y + h + .06, 0)], [.13, .16, .17, .16, .03], c))
        sp = tri('dorn', (.85, .78, .55))
        for i in range(10):
            a = i * TAU / 10
            for y in np.arange(.75, 2.2, .13):
                r = .39 * math.sin(PI * min(1, .30 + .70 * (y - .6) / 1.75)) ** .55
                for j in range(3):
                    d = Vector((math.cos(a) + q.normal() * .35, q.normal() * .45, math.sin(a) + q.normal() * .35)).normalized()
                    p = Vector((r * math.cos(a), y, r * math.sin(a)))
                    ob.append(tube('d', [tuple(p), tuple(p + d * .11)], [.009, .002], sp, 4))
        ob += [blossom((0, 2.38, .05), .24, tri('bl', (.85, .10, .28), rough=.6), 9, (0, 1, .5)), blossom((.64, 1.86, .02), .15, tri('bl', (.85, .10, .28), rough=.6), 8, (0, 1, .5))]
    else:
        w = wood('stamm', (.8, .65, .5))
        ob += [tube('stamm', [(0, .6, 0), (.03, 1.0, 0), (0, 1.5, 0)], [.085, .07, .06], w)] + foliage((0, 1.90, 0), (.78, .72, .78), g, 900, .30, 2)
        z = tone('c2_frucht', 1.1, scale=8, rough=.4, bump=.3, bscale=30)
        ob += [N.egg((.80 * math.cos(a) * k, y, .80 * math.sin(a) * k + .05), (.10, .14, .10), z, (0, 0, .3), 18) for a, y, k in ((.4, 1.75, 1), (1.1, 2.15, .92), (1.7, 1.60, .98), (2.3, 2.05, .95), (2.9, 1.70, 1), (1.45, 1.92, 1.05), (.8, 1.42, .82))]
    show(ob, -10, 16)


def bouquet_vase():
    k = tri('porzellan', (.78, .80, .82), .85, 1.15, scale=2, rough=.12, bump=.05, Coat_Weight=1)
    ob = [lathe('vase', [(.001, 0), (.30, 0), (.34, .05), (.27, .12), (.52, .42), (.56, .70), (.42, 1.0), (.22, 1.20), (.24, 1.34), (.36, 1.44), (.33, 1.45), (.19, 1.32), (.17, 1.2), (.001, 1.1)], k)]
    bl = tri('blau', (.03, .10, .38), rough=.12, Coat_Weight=1)
    ob += [lathe('b', [(r, y - .02), (r + .012, y), (r, y + .02)], bl) for r, y in ((.565, .62), (.525, .84), (.44, .32), (.235, 1.3))]
    for i in range(10):
        a = i * TAU / 10
        ob.append(N.egg((.555 * math.cos(a), .73, .555 * math.sin(a)), (.05, .07, .05), bl, n=12))
    q, m, g = rnd(6), tone('c1_bluete', 1.12, scale=5, rough=.6, bump=.15), lf(2, 1.05)
    for i in range(19):
        a, r = i * 2.4, .72 * math.sqrt(i / 19)
        p = Vector((r * math.cos(a), 2.28 - .75 * r * r + .06 * q.normal(), r * math.sin(a) * .9 + .1))
        ob += [tube('st', [(0, 1.2, 0), (p.x * .35, 1.62, p.z * .3), tuple(p)], .022, g, 6), blossom(tuple(p), .25, m, 7, (p.x * .9, .55, .75 + p.z))]
    ob += [leaf((.05 * math.cos(a), 1.38, .1), a, .75, .15, g, .1, .35) for a in (.25, .9, 1.7, 2.4, 2.95)]
    show(ob, 0, 10)


def flowerbed():
    ob, q = [box('erde', (0, .10, 0), (2.7, .26, 1.25), soil(), .06)], rnd(7)
    w = wood('rand', (.9, .8, .7), 0)
    ob += [box('r', (0, .14, s * .68), (2.95, .30, .10), w, .03) for s in (-1, 1)] + [box('r', (s * 1.42, .14, 0), (.10, .30, 1.36), wood('r2', (.9, .8, .7), 2), .03) for s in (-1, 1)]
    ob += [box('pf', (x * 1.42, .22, z * .68), (.16, .50, .16), wood('r3', (.9, .8, .7)), .03) for x in (-1, 1) for z in (-1, 1)]
    m, g = tone('c1_bluete', 1.12, scale=5, rough=.6, bump=.15), lf(2, 1.0)
    for i in range(3):
        for j in range(8):
            x, z = -1.2 + j * .345 + .08 * q.normal() * .6 + .12 * (i % 2), -.42 + i * .42
            h = q.uniform(.62, .85) + .12 * (1 - i)
            ob += [tube('st', [(x, .2, z), (x + .02, .2 + h * .6, z), (x + .03 * q.normal(), .2 + h, z + .04)], .022, g, 6), blossom((x, .2 + h, z + .04), .20, m, 7, (q.normal() * .25, .7, .8))]
            ob += foliage((x, .32, z), (.17, .16, .17), g, 26, .20, i * 9 + j, core=False)
    show(ob, -22, 26)


def hedge():
    w, q = lf(1, 1.0), rnd(2)
    ob = [box('kern', (0, .85, 0), (1.75, 1.45, .95), tri('kern', (.012, .025, .008), rough=1), .1)]
    vs, fs = [], []
    for i in range(6500):
        f = q.choice(4, p=(.42, .20, .20, .18))
        a, b = q.uniform(-1, 1, 2)
        n = [Vector((0, 0, 1)), Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((-1, 0, 0))][f]
        p = [Vector((a, b, 1)), Vector((1, b, a)), Vector((a, 1, b)), Vector((-1, b, a))][f]
        p = Vector((p.x * .96, .88 + p.y * .82, p.z * .56)) + n * q.uniform(-.06, .05)
        t = (n * .5 + Vector(q.normal(0, .6, 3)) + Vector((0, .1, 0))).normalized()
        s = t.cross(n + Vector(q.normal(0, .3, 3))).normalized()
        l = q.uniform(.10, .18)
        o = len(vs)
        up = s.cross(t) * l * .12
        vs += [p, p + t * l * .45 + s * l * .32 - up, p + t * l * .45 + up, p + t * l * .45 - s * l * .32 - up, p + t * l]
        fs += [(o, o + 1, o + 2), (o, o + 2, o + 3), (o + 1, o + 4, o + 2), (o + 2, o + 4, o + 3)]
    ob += [obj('laub', vs, fs, w), box('boden', (0, .02, 0), (1.95, .10, 1.15), soil(), .04)]
    show(ob, -30, 22)


def rose_arch():
    ob, w = [], tri('weiss', (.74, .71, .64), .75, 1.2, rough=.6, bump=.3)
    A_ = lambda t: (1.05 * math.cos(t), 1.55 + 1.05 * math.sin(t))
    for z in (-.32, .32):
        ob += [tube('bogen', [(1.05, 0, z), (1.05, .8, z)] + [(*A_(t), z) for t in np.linspace(0, PI, 14)] + [(-1.05, .8, z), (-1.05, 0, z)], .06, w)]
    S_ = [(s * 1.05, y) for s in (-1, 1) for y in (.35, .75, 1.15)] + [A_(t) for t in np.linspace(.1, PI - .1, 8)]
    ob += [box('spr', (x, y, 0), (.05, .05, .66), w, .01) for x, y in S_]
    q, m, g = rnd(9), tone('c1_bluete', 1.12, scale=5, rough=.6, bump=.15), lf(2, .95)
    path = [(1.05, .1 + .145 * i) for i in range(10)] + [A_(t) for t in np.linspace(0, PI, 24)] + [(-1.05, 1.5 - .145 * i) for i in range(10)]
    for i, (x, y) in enumerate(path):
        ob += foliage((x, y, 0), (.19, .17, .38), g, 46, .24, i, core=False)
        for j in range(2):
            z = q.uniform(.25, .45)
            ob.append(blossom((x + q.normal() * .10, y + q.normal() * .06, z), q.uniform(.11, .17), m, 8, (q.normal() * .3 + x * .3, .3, 1)))
    show(ob, -22, 8)


def planter(kind):
    m = tone('c2_topf', 1, scale=4, rough=.7, bump=.3) if kind < 2 else N.clay()
    g, w = lf(1, 1.0), wood('stamm', (.8, .65, .5))
    ob = pot(m, .62, .80)
    if kind == 0:
        ob += [tube('stamm', [(0, .7, 0), (.02, 1.1, 0), (0, 1.5, 0)], .075, w)] + foliage((0, 1.95, 0), (.72, .72, .72), g, 2600, .15, 1)
    elif kind == 1:
        n, vs = 3600, None
        q, V, F = rnd(3), [], []
        for i in range(n):
            v = q.random() ** .8
            a = q.uniform(0, TAU)
            r = .52 * math.sin(PI * min(1, .24 + .76 * v)) ** .85 * q.uniform(.88, 1.04)
            p = Vector((r * math.cos(a), .72 + 2.25 * v, r * math.sin(a)))
            t = (Vector((math.cos(a) * .45, 1.1, math.sin(a) * .45)) + Vector(q.normal(0, .28, 3))).normalized()
            s = t.cross(Vector((math.cos(a), 0, math.sin(a)))).normalized()
            l, o = q.uniform(.12, .22), len(V)
            V += [p, p + t * l * .4 + s * l * .20, p + t * l, p + t * l * .4 - s * l * .20]
            F += [(o, o + 1, o + 2), (o, o + 2, o + 3)]
        ob += [obj('nadeln', V, F, g), lathe('kern', [(.001, .75), (.36, .95), (.44, 1.6), (.28, 2.4), (.001, 2.85)], tri('kern', (.012, .025, .008), rough=1), 40)]
    else:
        ob += [tube('stamm', [(0, .7, 0), (.05, 1.1, 0), (0, 1.5, 0)], .08, w)] + foliage((0, 1.95, 0), (.80, .68, .80), g, 1000, .27, 5)
        a_ = tone('c2_apfel', 1.1, scale=4, rough=.25, bump=.05, Coat_Weight=.5)
        ob += [N.egg((.84 * math.cos(a) * k, y, .84 * math.sin(a) * k), (.115, .11, .115), a_, n=20) for a, y, k in ((.4, 1.75, 1), (1.1, 2.2, .90), (1.6, 1.66, 1), (2.2, 2.05, .98), (2.85, 1.72, 1), (1.5, 2.0, 1.03), (.75, 1.98, 1), (2.0, 1.55, .92))]
    show(ob, -10, 14)


# ---------------------------------------------------------------- Dorf-Deko
def fountain():
    m, wa, ob = st1(1), water((.07, .30, .40)), []
    ob += [lathe('becken', [(1.30, 0), (1.42, .02), (1.42, .14), (1.32, .20), (1.32, .52), (1.44, .58), (1.44, .70), (1.16, .70), (1.14, .55), (1.14, .20), (.001, .20)], m, 96), lathe('wasser', [(.001, .54), (1.15, .54)], wa, 96)]
    ob += [lathe('mitte', [(.36, .20), (.36, .60), (.20, .74), (.16, 1.05), (.24, 1.14), (.55, 1.26), (.78, 1.42), (.80, 1.50), (.66, 1.47), (.001, 1.40)], m, 72), lathe('w2', [(.001, 1.455), (.70, 1.455)], wa, 60), lathe('oben', [(.14, 1.40), (.10, 1.66), (.17, 1.74), (.36, 1.86), (.38, 1.92), (.001, 1.86)], m, 60), N.egg((0, 2.0, 0), (.13, .17, .13), m, n=30)]
    sp = mat('strahl', [(.3, (.45, .70, .82)), (.7, (.88, .96, 1))], scale=6, stretch=(3, .6, 3), rough=.1, bump=.2, ao=0, Emission_Color=(.6, .8, .9, 1), Emission_Strength=.25)
    for i in range(8):
        a = i * TAU / 8 + .2
        c, s = math.cos(a), math.sin(a)
        ob += [tube('s', [(.05 * c, 2.12, .05 * s), (.20 * c, 2.40, .20 * s), (.42 * c, 2.12, .42 * s), (.52 * c, 1.48, .52 * s)], [.028, .03, .03, .035], sp, 8), tube('s', [(.76 * c, 1.49, .76 * s), (.88 * c, 1.42, .88 * s), (.95 * c, .98, .95 * s), (.97 * c, .55, .97 * s)], [.03, .04, .04, .05], sp, 8)]
        ob += [ring('welle', .12, .012, sp, (.97 * c, .55, .97 * s))]
        ob[-1].rotation_euler = (PI / 2, 0, 0)
    show(ob, 0, 22)


def signpost_():
    m, mx = wd(1), wd(1, 0)
    ob = [tube('pf', [(0, 0, 0), (.02, 1.3, 0), (0, 2.6, 0)], [.12, .11, .10], m), lathe('hut', [(.17, 2.58), (.15, 2.64), (.001, 2.82)], m, 20)]
    ink = INK()
    for y, s, r, L in ((2.18, 1, .05, 1.35), (1.72, -1, -.05, 1.25), (1.28, 1, .02, 1.05)):
        P = [(-.35, -.17), (L - .25, -.17), (L, 0), (L - .25, .17), (-.35, .17)]
        if s < 0:
            P = [(-x, y_) for x, y_ in P][::-1]
        k = [prism('t', P, .08, mx, .02)] + [box('z', (s * (x + .02), .015 * math.sin(x * 20), .045), (w, .035, .006), ink, 0) for x, w in ((.10, .24), (.42, .28))] + [N.egg((0, 0, .06), (.03, .03, .02), iron(), n=8)]
        ob.append(group(k, (0, y, .13), (0, 0, math.degrees(r)), 1))
    q = rnd(3)
    ob += [N.egg((x, .02, z), (r, r * .7, r), stone(), n=14) for x, z, r in ((.2, .1, .15), (-.18, .16, .13), (.02, .24, .12), (-.2, -.1, .13))]
    ob += [tube('gras', [(x, 0, .2), (x + .05 * q.normal(), .22, .22), (x + .14 * q.normal(), .36, .24)], [.02, .015, .003], green(), 5) for x in np.linspace(-.4, .4, 14)]
    show(ob, -16, 8)


def small_bird(p, a, c=(.10, .22, .42)):
    b, w = tri('gefieder', c, .5, 1.5, scale=8, rough=.7, bump=.5, bscale=30), tri('bauch', (.72, .34, .12), rough=.8)
    k = [N.egg((0, 0, 0), (.20, .16, .14), b, (0, 0, .35), 24), N.egg((.05, -.03, .02), (.16, .13, .125), w, (0, 0, .35), 24), N.egg((.17, .16, 0), (.115, .11, .105), b, n=20), lathe('sn', [(.035, 0), (.001, .12)], tri('schn', (.12, .08, .04)), 10), box('sw', (-.28, -.05, 0), (.26, .03, .09), b, .01, (0, 0, .25))]
    k[3].rotation_euler, k[3].location = (0, 0, -PI / 2), (.27, .16, 0)
    k += [N.egg((.215, .185, s * .085), (.02, .02, .015), INK(), n=8) for s in (-1, 1)] + [N.egg((-.06, .01, s * .12), (.18, .09, .035), b, (0, 0, .30), 16) for s in (-1, 1)] + [tube('b', [(.0, -.14, s * .05), (.0, -.25, s * .05)], .010, tri('fuss', (.12, .07, .03)), 5) for s in (-1, 1)]
    e = group(k)
    e.location, e.rotation_euler = p, (0, a, 0)
    return e


def birdbath():
    m = st1(1)
    ob = [lathe('saeule', [(.001, 0), (.62, 0), (.62, .12), (.46, .18), (.30, .30), (.20, .50), (.17, 1.0), (.26, 1.28), (.40, 1.38), (.88, 1.55), (1.05, 1.74), (1.05, 1.80), (.95, 1.80), (.76, 1.66), (.001, 1.60)], m), lathe('w', [(.001, 1.725), (.88, 1.725)], water((.10, .34, .44)), 60)]
    ob += [small_bird((-.80, 2.04, .42), -.6), small_bird((.86, 2.04, .18), 2.6, (.26, .15, .07))]
    show(ob, -8, 18)


def draw_well():
    m, w, ob, q = st1(1), wood('balken', (.9, .8, .7)), [], rnd(5)
    for r in range(4):
        for i in range(13):
            a = (i + .5 * (r % 2)) * TAU / 13
            o = box('st', (.92 * math.cos(a), .14 + r * .25, .92 * math.sin(a)), (.30, .235, .43), m, .05, (0, -a, 0))
            ob.append(o)
    ob += [lathe('rand', [(.74, 1.02), (1.14, 1.02), (1.16, 1.12), (.74, 1.12)], m), lathe('innen', [(.78, 1.05), (.78, .3), (.001, .3)], DARK())]
    ob += [box('pf', (s * .98, 1.75, 0), (.15, 1.5, .15), w, .03) for s in (-1, 1)] + [tube('welle', [(-1.15, 1.95, 0), (1.25, 1.95, 0)], .085, wood('w', (1, .9, .8), 0)), tube('kurbel', [(1.25, 1.95, 0), (1.32, 1.95, 0), (1.34, 1.70, .05), (1.36, 1.68, .06), (1.55, 1.68, .06)], .035, iron())]
    ob += [ring('seil', .10, .03, TWINE(), (x, 1.95, 0)) for x in np.arange(-.16, .20, .06)]
    for o in ob[-6:]:
        o.rotation_euler = (0, PI / 2, 0)
    ob += [tube('seil', [(0, 1.9, .10), (0, 1.55, .10)], .025, TWINE()), lathe('eimer', [(.001, 1.12), (.17, 1.12), (.22, 1.45), (.18, 1.45), (.15, 1.18)], w, 24), lathe('reif', [(.20, 1.36), (.225, 1.36), (.23, 1.41), (.20, 1.41)], iron(), 40), ring('buegel', .20, .018, iron(), (0, 1.44, 0), arc=.5)]
    dach = tri('schindel', (.22, .075, .035), rough=.85, bump=.5)
    a = math.radians(38)
    for s in (-1, 1):
        for r in range(4):
            for k in range(8):
                t = .16 + r * .24
                ob.append(box('z', (-1.12 + k * .32 + .08 * (r % 2) - .04, 3.10 - t * math.sin(a) + .03, s * t * math.cos(a)), (.31, .05, .30), dach, .015, (s * (a - .09), 0, .01 * q.normal())))
    ob += [tube('first', [(-1.32, 3.12, 0), (1.32, 3.12, 0)], .07, dach)] + [prism('gie', [(-.62, 2.5), (.62, 2.5), (0, 3.02)], .08, w, .02) for s in (-1, 1)]
    for o, s in zip(ob[-2:], (-1, 1)):
        o.rotation_euler, o.location = (0, PI / 2, 0), (s * .98, 0, 0)
    show(ob, -22, 16)


def pavilion():
    c, d, ob = tone('c1_lack', 1.05, scale=3, stretch=(5, 1, 5), rough=.5, bump=.25), tone('c2_dach', 1.0, scale=5, rough=.75, bump=.5), []
    n = 8
    P = lambda r, i, y: (r * math.cos((i + .5) * TAU / n), y, r * math.sin((i + .5) * TAU / n))
    ob += [lathe('boden', [(.001, .16), (1.42, .16), (1.42, 0), (1.5, 0)], c, 8, 0), lathe('stufe', [(.001, .05), (1.60, .05), (1.60, -.05)], st1(9, .6), 8, 0)]
    for i in range(n):
        a, b = P(1.28, i, 0), P(1.28, i + 1, 0)
        ob += [tube('s', [(a[0], .1, a[2]), (a[0], 1.75, a[2])], .06, c), N.egg((a[0], 1.72, a[2]), (.10, .06, .10), c, n=16), tube('q', [(a[0], 1.72, a[2]), (b[0], 1.72, b[2])], .055, c)]
        m_ = ((a[0] + b[0]) / 2, (a[2] + b[2]) / 2)
        ob.append(tube('bg', [(a[0], 1.42, a[2]), (m_[0], 1.72, m_[1]), (b[0], 1.42, b[2])], .03, c))
        if i not in (1, 2):
            ob += [tube('g', [(a[0], y, a[2]), (b[0], y, b[2])], .035, c) for y in (.35, .72)] + [tube('g', [tuple(p + (q - p) * t for p, q in zip((a[0], .35, a[2]), (b[0], .35, b[2]))), tuple(p + (q - p) * t for p, q in zip((a[0], .72, a[2]), (b[0], .72, b[2])))], .02, c, 6) for t in (.2, .4, .6, .8)]
    for r in range(6):
        k0, k1 = r / 6, (r + 1) / 6 + .03
        R_ = lambda t: 1.58 * (1 - t) ** 1.0 + .10
        Y = lambda t: 1.78 + 1.05 * t + .12 * math.sin(PI * t) * -1
        ob.append(thick(lathe('dach', [(R_(k0) + .03, Y(k0) - .01), (R_(min(1, k1)), Y(min(1, k1)))], d, 8, 0), .05))
    ob += [tube('grat', [P(R_(t), i, Y(t) + .05) for t in np.linspace(0, 1, 6)], .04, c, 6) for i in range(n)]
    ob += [N.egg((0, 2.92, 0), (.13, .13, .13), gold(), n=24), tube('sp', [(0, 2.9, 0), (0, 3.28, 0)], [.03, .006], gold())]
    show(ob, 0, 14)


def flagpole():
    c, d, w, g = cl(1), cl(2), wood('mast', (.9, .8, .7)), gold()
    ob = [tube('mast', [(0, 0, 0), (0, 1.6, 0), (0, 3.2, 0)], [.085, .07, .05], w), N.egg((0, 3.28, 0), (.11, .11, .11), g, n=24), lathe('fuss', [(.001, .30), (.20, .30), (.30, .12), (.44, .10), (.46, -.05), (.001, -.05)], stone(), 40)]
    wz = lambda x: .16 * math.sin(x * 4.2) * min(1, x * 1.6)
    wy = lambda x: -.10 * x + .05 * math.sin(x * 3.5)

    def f(u, v):
        x = 1.95 * u
        e = 0 if u < .72 else (u - .72) / .28 * .30
        y = (v - .5) * 1.15
        x -= e * 1.4 * max(0, 1 - abs(y) / .575)
        return x + .05, 2.52 + y * (1 - .05 * u) + wy(x), wz(x)
    ob.append(solid(grid('tuch', f, 90, 40, c), .025))
    ob += [tube('streif', [(.06 + x, 2.52 + s * .46 + wy(x), wz(x) + .015) for x in np.linspace(0, 1.72, 26)], .04, d, 6) for s in (-1, 1)]
    k = [(x * .50 + .80, y * .42 + 2.45) for x, y in ((-.42, -.2), (.42, -.2), (.52, .42), (.24, .14), (0, .56), (-.24, .14), (-.52, .42))]
    pr = prism('kr', k, .05, d, .01)
    me_ = pr.data
    for v in me_.vertices:
        v.co.z += wz(v.co.x) + .02
        v.co.y += wy(v.co.x)
    ob += [pr, ring('oe', .085, .02, g, (0, 3.02, 0)), ring('oe', .085, .02, g, (0, 2.02, 0))]
    for o in ob[-2:]:
        o.rotation_euler = (PI / 2, 0, 0)
    show(ob, -8, 4)


def scarecrow(kind):
    st, w, r, ob, q = tone('c1_stroh', 1.05, scale=6, stretch=(6, 1, 6), rough=.9, bump=.7, bscale=30), wood('st', (.9, .8, .7)), cl(2) if kind == 0 else tri('hemd', (.30, .035, .025), rough=.95, bump=.5, bscale=40), [], rnd(2)
    ob += [tube('pf', [(0, -.3, 0), (0, 2.2, 0)], .075, w), tube('quer', [(-1.25, 1.62, 0), (1.25, 1.58, 0)], .06, wood('q', (.9, .8, .7), 0))]

    def hemd(u, v):
        a, y = u * TAU, 1.80 - v * 1.10
        k = .22 + .28 * sst(0, .22, v) + .05 * v
        k *= 1 + .06 * math.sin(a * 7) * v
        return k * math.cos(a), y + .03 * math.sin(a * 9) * (v > .97), .66 * k * math.sin(a)
    ob.append(thick(grid('hemd', hemd, 100, 40, r, wrapu=True), .03))
    for s in (-1, 1):
        def arm(u, v, s=s):
            a = u * TAU
            k = .22 - .03 * v + .015 * math.sin(v * 24)
            return s * (.28 + .80 * v), 1.62 - .10 * math.sin(v * PI) * .5 + k * math.sin(a), k * .8 * math.cos(a)
        ob.append(thick(grid('arm', arm, 50, 30, r, wrapu=True), .03))
    vs, fs = [], []

    def tuft(p, d, n, L, sp=.35):
        for i in range(n):
            e = (Vector(d) + Vector(q.normal(0, sp, 3))).normalized() * L * q.uniform(.6, 1.15)
            b = Vector(p) + Vector(q.normal(0, .06, 3))
            t = e.cross(Vector((.3, .2, 1))).normalized() * .014
            o = len(vs)
            vs.extend([b - t, b + t, b + e + t * .5 + Vector((0, -.06, 0)), b + e - t * .5 + Vector((0, -.06, 0))])
            fs.append((o, o + 1, o + 2, o + 3))
    for s in (-1, 1):
        tuft((s * 1.05, 1.60, 0), (s, -.1, .1), 110, .42)
    for a in np.linspace(0, TAU, 12):
        tuft((.42 * math.cos(a), .74, .28 * math.sin(a)), (math.cos(a) * .3, -1, math.sin(a) * .3), 26, .42, .25)
        tuft((.2 * math.cos(a), 1.84, .15 * math.sin(a)), (math.cos(a), .1, math.sin(a)), 14, .24, .3)
    ob.append(obj('halme', vs, fs, tone('c1_halm', 1.15, scale=9, rough=.7, bump=0)))
    if kind == 0:
        s_ = tri('sack', (.52, .37, .19), .6, 1.4, rough=.95, bump=.7, bscale=50)
        ob += [N.egg((0, 2.22, 0), (.36, .40, .34), s_, n=50)] + [N.egg((s * .13, 2.28, .31), (.055, .06, .03), INK(), n=14) for s in (-1, 1)]
        ob += [tube('mund', [(-.18, 2.10, .30), (-.08, 2.04, .335), (.08, 2.04, .335), (.18, 2.10, .30)], .014, INK(), 6)] + [box('n', (x, 2.06, .34), (.012, .07, .01), INK(), 0) for x in (-.12, -.04, .04, .12)] + [prism('nase', [(-.05, 2.12), (.05, 2.12), (0, 2.22)], .06, tri('fl', (.55, .15, .04)), .01)]
        ob[-1].location = (0, 0, .33)
        hy = 2.46
    else:
        k = tone('c2_kuerbis', 1.12, scale=4, rough=.4, bump=.2, Coat_Weight=.3)
        ob.append(ball('kuerbis', lambda a, d: (lambda r: (d.x * r, 2.24 + d.y * .38, d.z * r))(.46 * (1 - .10 * abs(math.cos(a * 5)) ** 3)), k))
        gl = glow('licht', (1, .50, .06), 1.6)
        ob += [prism('auge', [(s * .17 - .085, 2.26), (s * .17 + .085, 2.26), (s * .17 - s * .03, 2.40)], .20, gl, .01) for s in (-1, 1)] + [prism('mund', [(-.24, 2.12), (-.14, 2.04), (-.08, 2.08), (0, 2.02), (.08, 2.08), (.14, 2.04), (.24, 2.12), (.10, 2.13), (.05, 2.10), (-.05, 2.10), (-.10, 2.13)], .20, gl, .005)]
        for o in ob[-3:]:
            o.location = (0, 0, .34)
        hy = 2.56
    h = leather('hut', (.16, .10, .055), .85)
    ob += [thick(lathe('hut', [(.72, hy - .05), (.50, hy + .0), (.33, hy + .04), (.30, hy + .30), (.20, hy + .48), (.001, hy + .52)], h, 60), .03), lathe('band', [(.335, hy + .05), (.345, hy + .05), (.325, hy + .15), (.315, hy + .15)], tri('band', (.36, .05, .03)), 60)]
    show(ob, -12, 4)


def sundial():
    m, g, ob = st1(1), BRASS(), []
    ob += [lathe('s', [(.001, 0), (.70, 0), (.70, .14), (.52, .20), (.36, .34), (.26, .55), (.24, 1.0), (.34, 1.24), (.52, 1.34), (.001, 1.34)], m)]
    k = [lathe('platte', [(.001, -.06), (1.02, -.06), (1.08, 0), (1.02, .07), (.001, .07)], m, 80), lathe('ring', [(.86, .07), (.88, .10), (.97, .10), (.99, .07)], g, 80)]
    ink = INK()
    k += [box('st', (.76 * math.cos(a), .08, .76 * math.sin(a)), (.17, .02, .04), ink, 0, (0, -a, 0)) for a in np.linspace(0, TAU, 12, endpoint=False)]
    gn = prism('gnomon', [(-.55, 0), (.45, 0), (.45, .85)], .06, g, .012)
    gn.location, gn.rotation_euler = (0, .07, 0), (0, PI * .62, 0)
    k += [gn, box('schatten', (.16, .075, -.32), (.60, .006, .10), tri('sch', (.03, .025, .02)), 0, (0, .55, 0))]
    ob.append(group(k, (0, 1.42, 0), (0, 0, 0), 1))
    show(ob, 0, 30)


def fence(kind):
    ob = []
    if kind == 2:
        m, g = me(1), tone('c2_gold', 1.1, scale=4, rough=.25, metal=.8, bump=.1)
        ob += [box('q', (0, y, 0), (2.7, .07, .07), m, .015) for y in (.35, 1.45)]
        for i in range(9):
            x = -1.2 + i * .3
            ob += [tube('s', [(x, .1, 0), (x, 1.75, 0)], .035, m), lathe('sp', [(.001, 1.72), (.075, 1.80), (.05, 1.92), (.001, 2.12)], g, 16)]
            ob[-1].location = (x, 0, 0)
            if i < 8:
                ob.append(ring('r', .13, .022, m, (x + .15, 1.24, 0)))
        for s in (-1, 1):
            ob += [box('p', (s * 1.45, .95, 0), (.18, 1.9, .18), m, .03), N.egg((s * 1.45, 2.03, 0), (.14, .14, .14), g, n=24)]
    else:
        m, q = tone('c1_lack', 1.05, scale=3, stretch=(6, 1, 6), rough=.6, bump=.4) if kind == 0 else wd(1), rnd(3)
        ob += [box('q', (0, y, -.09), (2.9, .16, .08), wd(2, 0) if kind else tone('c1_l', 1, scale=3, stretch=(1, 6, 6), rough=.6, bump=.4), .02) for y in (.48, 1.18)]
        for i in range(8):
            x, h = -1.26 + i * .36, 1.72 + (0 if kind == 0 else .10 * q.normal())
            P = [(-.13, 0), (.13, 0), (.13, h - .18), (0, h), (-.13, h - .18)]
            o = prism('l', P, .07, m, .02)
            o.location, o.rotation_euler = (x, 0, 0), (0, 0, .02 * q.normal() * kind)
            ob.append(o)
            ob += [N.egg((x, y, .045), (.022, .022, .015), iron(), n=8) for y in (.48, 1.18)]
    r = rnd(8)
    ob += [tube('gras', [(x, -.02, .12), (x + .04 * r.normal(), .16, .14), (x + .10 * r.normal(), .28 + .06 * r.normal(), .16)], [.022, .016, .003], green(), 5) for x in np.linspace(-1.4, 1.4, 34)]
    show(ob, -24, 10)


def stonepath():
    m, ob, q = st1(1), [], rnd(12)
    ob.append(pil((0, -.10, 0), (2.9, .20, 2.4), soil(), 5))
    P = [(-.95, -.68, .46, .40), (-.02, -.78, .42, .32), (.88, -.62, .44, .42), (-.52, .06, .42, .34), (.36, -.02, .44, .36), (1.10, .22, .28, .34), (-1.18, .16, .20, .32), (-.92, .76, .42, .34), (-.02, .74, .42, .34), (.80, .84, .38, .28)]
    for x, z, a, b in P:
        ph = q.uniform(0, 9)

        def f(t, d, a=a, b=b, ph=ph):
            k = (abs(d.x) ** 4 + abs(d.y) ** 3 + abs(d.z) ** 4) ** -.26
            w = 1 + .16 * noise.noise(Vector((math.cos(t) * 1.3 + ph, math.sin(t) * 1.3, ph)))
            return d.x * k * a * w, d.y * k * .15 + .012 * fb(d.x, d.z, ph, 3), d.z * k * b * w
        o = ball('stein', f, m, 70, 40)
        o.location = (x, .05, z)
        ob.append(o)
    g = green()
    for i in range(150):
        x, z = q.uniform(-1.4, 1.4), q.uniform(-1.15, 1.15)
        if all(((x - a) / c) ** 4 + ((z - b) / d) ** 4 > 1 for a, b, c, d in P):
            ob.append(tube('gras', [(x, 0, z), (x + .04 * q.normal(), .12, z), (x + .12 * q.normal(), .24, z + .05 * q.normal())], [.022, .016, .003], g, 5))
    show(ob, -18, 42)


def pond(kind=0):
    ob, q, st = [], rnd(6), stone('stein', (.28, .27, .25))
    E_ = lambda a: 1 + .10 * math.sin(a * 2 + 1) + .05 * math.sin(a * 5)
    ob.append(grid('wasser', lambda u, v: (1.35 * v * E_(-u * TAU) * math.cos(-u * TAU), .06 + .008 * math.sin(v * 30), 1.0 * v * E_(-u * TAU) * math.sin(-u * TAU)), 80, 30, tone('c1_wasser', 1.25, scale=2.2, rough=.05, bump=.2, bscale=5, Coat_Weight=1), wrapu=True))
    for i in range(26):
        a = i * TAU / 26
        r = q.uniform(.14, .23)
        ob.append(N.egg((1.42 * E_(a) * math.cos(a), .07, 1.06 * E_(a) * math.sin(a)), (r, r * .75, r * .9), st, (0, q.uniform(0, 3), 0), 18))
    pad = green('blatt', (.05, .24, .05))
    for x, z, r in ((-.55, .10, .30), (.05, .52, .24), (.62, -.25, .28), (-.10, -.42, .22), (-.85, -.35, .18)):
        o = grid('pad', lambda u, v, r=r: (r * v * math.cos(.3 + u * (TAU - .5)), .09 + .03 * v ** 4, r * v * math.sin(.3 + u * (TAU - .5)), math.exp(-((u * 9 % 1 - .5) / .08) ** 2) * .5), 60, 10, pad, attrs=('ader',))
        o.location = (x, 0, z)
        ob.append(solid(o, .015))
    if kind == 0:
        m = tone('c2_bluete', 1.12, scale=5, rough=.5, bump=.1)
        for x, z, k in ((-.55, .10, 1), (.62, -.25, .85)):
            for n, el, L in ((10, .35, .30), (8, .85, .27), (6, 1.25, .22)):
                for i in range(n):
                    a = i * TAU / n + el
                    ob.append(N.egg((x + k * .5 * L * math.cos(a) * math.cos(el), .15 + k * .5 * L * math.sin(el), z + k * .5 * L * math.sin(a) * math.cos(el)), (k * L * .55, k * .022, k * .075), m, (0, 0, 0), 14))
                    ob[-1].rotation_mode = 'YZX'
                    ob[-1].rotation_euler = (0, -a, el)
            ob.append(N.egg((x, .24, z), (.06, .05, .06), tri('m', (.85, .50, .05)), n=12))
    else:
        m = tone('c2_fisch', 1.12, scale=5, rough=.25, bump=.1, Coat_Weight=.6)
        for x, z, a in ((-.45, .40, .5), (.35, .15, 2.4), (.0, -.10, 4.2), (.75, .42, 3.4)):
            P = [N.egg((0, 0, 0), (.24, .07, .10), m, n=24), prism('s', [(-.2, 0), (-.44, .15), (-.36, 0), (-.44, -.15)][::-1], .02, m, .005), N.egg((.05, .01, .10), (.08, .01, .06), m, n=10), N.egg((.05, .01, -.10), (.08, .01, .06), m, n=10)]
            P[1].rotation_euler = (PI / 2, 0, 0)
            e = group(P)
            e.location, e.rotation_euler = (x, .08, z), (0, a, 0)
            ob.append(e)
    g = green('schilf', (.10, .22, .04))
    for x0, z0 in ((1.25, -.62), (-1.28, -.50)):
        ob += [tube('schilf', [(x0 + .05 * i - .2, 0, z0), (x0 + .06 * i - .2, .55, z0), (x0 + .10 * i - .28, q.uniform(.8, 1.15), z0 + .05)], [.03, .025, .003], g, 5) for i in range(8)]
        ob += [tube('kolben', [(x0 + d, .85 + d, z0), (x0 + d, 1.12 + d, z0)], .055, tri('kolb', (.16, .06, .02), rough=1)) for d in (0, .14)] + [tube('h', [(x0 + d, 0, z0), (x0 + d, 1.2 + d, z0)], .014, g, 5) for d in (0, .14)]
    show(ob, -14, 36)


def wheel(r, m, p, t=.07):
    k = [ring('rad', r, t, m, n=40), ring('reif', r + t * .9, .022, iron(), n=40)] + [tube('sp', [(0, 0, 0), (r * math.cos(a), r * math.sin(a), 0)], .035, m, 8) for a in np.linspace(0, TAU, 8, endpoint=False)] + [flat(lathe('nabe', [(.001, .12), (.08, .12), (.12, .05), (.12, -.10), (.001, -.10)], m, 24))]
    return group(k, p, (0, 0, 10), 1)


def flower_cart():
    w, wx = wood('h', (1, .9, .8)), wood('x', (1, .9, .8), 0)
    ob = [box('b', (0, .78, 0), (2.2, .10, 1.0), wx, .02)] + [box('s', (0, 1.0 + .19 * i, z * .52), (2.3, .17, .07), wx, .02) for i in range(2) for z in (-1, 1)] + [box('s', (x * 1.13, 1.0 + .19 * i, 0), (.07, .17, 1.05), wood('z', (1, .9, .8), 2), .02) for i in range(2) for x in (-1, 1)] + [box('p', (x * 1.10, 1.05, z * .55), (.09, .52, .06), w, .015) for x in (-1, 1) for z in (-1, 1)]
    ob += [wheel(.52, w, (-.55, .56, .72)), wheel(.52, w, (-.55, .56, -.72)), tube('achse', [(-.55, .56, -.8), (-.55, .56, .8)], .05, iron())]
    ob += [tube('dei', [(1.0, .80, z * .42), (1.6, .92, z * .40), (1.98, 1.05, z * .38)], .05, wx) for z in (-1, 1)] + [tube('st', [(.95, .75, z * .42), (1.0, .02, z * .44)], .05, w) for z in (-1, 1)]
    q, m, g = rnd(7), tone('c1_bluete', 1.12, scale=5, rough=.6, bump=.15), lf(2, .95)
    ob += [box('erde', (0, 1.16, 0), (2.15, .10, .95), soil(), .03)]
    for i in range(3):
        for j in range(8):
            x, z = -.95 + j * .27 + .06 * q.normal(), -.34 + i * .32
            y = 1.68 + .16 * (1 - i) + .06 * q.normal()
            ob += [tube('st', [(x, 1.2, z), (x, y, z)], .018, g, 5), blossom((x, y, z + .03), .185, m, 7, (q.normal() * .3, .7, .8))] + foliage((x, 1.36, z), (.16, .17, .16), g, 24, .20, i * 9 + j, core=False)
    show(ob, -20, 16)


def haybale():
    s, q = tone('c1_stroh', 1, scale=7, stretch=(1, 7, 7), rough=.95, bump=.9, bscale=30), rnd(4)
    ob = [pil((0, .65, 0), (2.3, 1.30, 1.40), s, 9, wob=.05)]
    vs, fs = [], []
    for i in range(3800):
        f = q.choice(4, p=(.38, .30, .20, .12))
        a, b = q.uniform(-.97, .97, 2)
        p, n = [(Vector((a, b, 1)), Vector((0, 0, 1))), (Vector((a, 1, b)), Vector((0, 1, 0))), (Vector((1, a, b)), Vector((1, 0, 0))), (Vector((-1, a, b)), Vector((-1, 0, 0)))][f]
        p = Vector((p.x * 1.15, .65 + p.y * .65, p.z * .70)) + n * .005
        d = (Vector((q.normal() * (1 if f < 2 else .5), q.normal() * .35, q.normal() * (.35 if f < 2 else .7))) + n * q.uniform(.05, .45)).normalized() * q.uniform(.12, .32)
        t = d.cross(n).normalized() * .011
        o = len(vs)
        vs += [p - t, p + t, p + d + t, p + d - t]
        fs.append((o, o + 1, o + 2, o + 3))
    ob.append(obj('halme', vs, fs, tone('c1_halm', 1.15, scale=9, rough=.7, bump=0)))
    for x in (-.55, .55):
        P = [(1.33, .72), (1.33, -.72), (-.03, -.72), (-.03, .72)]
        ob += [tube('seil', [(x, y, z) for a, b in zip(P, P[1:] + P[:1]) for y, z in [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in np.linspace(0, 1, 8, endpoint=False)]] + [(x, 1.33, .72)], .035, TWINE())]
    show(ob, -30, 24)


def workbench():
    m, mx, ob = wd(1), wd(1, 0), []
    ob += [box('p', (0, 1.10, (i - 1) * .37), (2.7, .15, .36), mx, .025) for i in range(3)] + [box('b', (x * 1.12, .52, z * .42), (.17, 1.04, .17), m, .025) for x in (-1, 1) for z in (-1, 1)] + [box('q', (0, .30, z * .42), (2.1, .13, .08), mx, .02) for z in (-1, 1)] + [box('ab', (0, .38, 0), (2.1, .05, .8), mx, .01)]
    ob += [box('rw', (0, 1.72, -.52), (2.7, 1.0, .07), mx, .02)]
    sl, g = steel('st'), wood('griff', (1.2, .8, .5))
    ob += [box('hk', (-.55, 1.32, .22), (.42, .17, .17), iron(), .03, (0, .4, 0)), tube('hs', [(-.55, 1.30, .22), (-.05, 1.23, .42)], .045, g)]
    for x, L in ((-.95, .50), (-.65, .42)):
        ob += [tube('gr', [(x, 1.98, -.42), (x, 1.75, -.42)], [.05, .04], g), box('me', (x, 1.75 - L / 2, -.42), (.06, L, .03), sl, .008)]
    P = [(-.38, .02), (.38, .10), (.38, .14), (-.38, .26)][::1]
    s = prism('saege', [(-.40, 0)] + [p for i in range(14) for p in ((-.40 + i * .057, -.03), (-.37 + i * .057, .0))] + [(.42, .0), (.42, .10), (-.40, .24)], .02, sl, 0)
    s.location = (.45, 1.75, -.45)
    r = ring('sg', .14, .05, g, (-.08, 1.86, -.45), flat=.8)
    ob += [s, r]
    ob += [box('schraub', (.95, 1.02, .66), (.55, .26, .14), m, .03), tube('sp', [(.95, 1.02, .70), (.95, 1.02, .92)], .05, iron()), tube('kn', [(.72, 1.02, .90), (1.18, 1.02, .90)], .025, g)]
    ob += [box('brett', (.55, 1.22, .0), (1.05, .07, .28), wood('br', (1.5, 1.4, 1.2), 0), .015, (0, -.25, 0))]
    q, sp = rnd(3), wood('span', (1.8, 1.6, 1.3))
    ob += [ring('span', .055, .012, sp, (q.uniform(-.3, 1.1), 1.21, q.uniform(.1, .5)), arc=.8, n=14) for i in range(8)]
    show(ob, -26, 22)


def obelisk():
    m = st1(1)
    def body(u, v):
        return None
    k = lambda y: .46 - .16 * (y - .55) / 2.35
    vs = [(sx * k(y), y, sz * k(y)) for y in (.55, 2.9) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))] + [(0, 3.32, 0)]
    fs = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 8), (5, 6, 8), (6, 7, 8), (7, 4, 8), (3, 2, 1, 0)]
    ob = [smooth_mod(obj('ob', vs, fs, m), 0, .025), box('s', (0, .44, 0), (1.12, .24, 1.12), m, .04), box('s', (0, .22, 0), (1.45, .24, 1.45), m, .04), box('s', (0, .02, 0), (1.85, .20, 1.85), m, .04)]
    ru = glow('rune', (.16, .62, .85), .9)
    R_ = [[((-.1, -.13), (-.1, .13)), ((-.1, .13), (.1, .02))], [((0, -.13), (0, .13)), ((-.1, .02), (.1, .10))], [((-.1, -.13), (.1, .13)), ((-.1, .13), (.1, -.13))], [((-.08, -.13), (-.08, .13)), ((.08, -.13), (.08, .13)), ((-.08, .05), (.08, -.05))], [((0, -.13), (0, .13)), ((-.1, .13), (0, .03)), ((.1, .13), (0, .03))]]
    for i, L in enumerate(R_):
        y = .92 + i * .42
        for a, b in L:
            ob += [tube('rn', [(a[0] * 1.2, y + a[1] * 1.1, k(y + a[1]) + .004), (b[0] * 1.2, y + b[1] * 1.1, k(y + b[1]) + .004)], .022, ru, 6), tube('rn', [(k(y + a[1]) + .004, y + a[1] * 1.1, a[0] * 1.2), (k(y + b[1]) + .004, y + b[1] * 1.1, b[0] * 1.2)], .022, ru, 6)]
    show(ob, -32, 12)


def picnic():
    m, mx = wd(1), wd(1, 0)
    ob = [box('p', (0, 1.10, (i - 1.5) * .27), (2.8, .09, .255), mx, .02) for i in range(4)] + [box('s', (0, .62, s * (1.02 + .13 * k)), (2.8, .08, .24), mx, .02) for s in (-1, 1) for k in (-1, 1)]
    for x in (-.95, .95):
        ob += [box('b', (x, .55, s * .52), (.12, 1.28, .12), m, .02, (-s * .52, 0, 0)) for s in (-1, 1)] + [box('q', (x, .54, 0), (.10, .12, 2.4), wd(1, 2), .02), box('q', (x, 1.02, 0), (.10, .10, 1.0), wd(1, 2), .02)]
    r, wh = tri('rot', (.55, .03, .025), rough=.95), linen()
    for i in range(7):
        for j in range(7):
            ob.append(box('karo', (-.70 + i * .16, 1.155 + .004 * ((i + j) % 2), -.48 + j * .16), (.162, .012, .162), r if (i + j) % 2 else wh, 0))
    k = wood('korb', (1.6, 1.3, .9), 0)
    ob += [pil((.75, 1.32, 0), (.72, .36, .50), k, 6)] + [tube('rute', [(.75 + .37 * math.cos(t) * 1.0, 1.20 + .08 * i, .26 * math.sin(t)) for t in np.linspace(0, TAU + .2, 26)], .025, k, 6) for i in range(5)] + [tube('hg', [(.75, 1.42, .24), (.75, 1.85, .16), (.75, 1.85, -.16), (.75, 1.42, -.24)], .035, k)]
    ob += [N.egg((-.35, 1.26, .12), (.24, .12, .14), tri('brot', (.46, .22, .07), rough=.9, bump=.6), (0, .5, 0), 26), N.egg((-.02, 1.25, .28), (.10, .095, .10), tri('apfel', (.60, .03, .02), rough=.2, Coat_Weight=.6), n=20), N.egg((.12, 1.24, .08), (.09, .085, .09), tri('apf', (.40, .50, .05), rough=.2, Coat_Weight=.6), n=20)]
    show(ob, -24, 24)


def swing():
    m, mx = wd(1), wd(1, 0)
    ob = [tube('balken', [(-1.5, 2.45, 0), (1.5, 2.45, 0)], .10, mx)]
    for s in (-1, 1):
        ob += [tube('b', [(s * 1.25, 2.52, 0), (s * 1.38, 0, z * .75)], [.09, .10], m) for z in (-1, 1)] + [tube('q', [(s * 1.33, .85, -.52), (s * 1.33, .85, .52)], .055, wd(1, 2))]
    t = TWINE()
    ob += [tube('seil', [(x, 2.36, 0), (x, 1.4, .14), (x, .74, .24)], .035, t) for x in (-.52, .52)] + [ring('kn', .13, .03, t, (x, 2.45, 0)) for x in (-.52, .52)]
    for o in ob[-2:]:
        o.rotation_euler = (0, PI / 2, 0)
    ob += [box('sitz', (0, .72, .25), (1.35, .09, .46), mx, .025, (-.12, 0, 0))] + [N.egg((x, .66, .26), (.07, .07, .07), t, n=14) for x in (-.52, .52)]
    q, g = rnd(3), green()
    ob += [tube('gras', [(x, 0, z), (x + .05 * q.normal(), .12, z), (x + .12 * q.normal(), .24, z)], [.025, .018, .003], g, 5) for s in (-1, 1) for z0 in (-.75, .75) for x, z in zip(s * 1.38 + q.normal(0, .12, 9), z0 + q.normal(0, .08, 9))]
    show(ob, -22, 8)


MOEBEL = {
    'bed1': straw_bed, 'bed2': lambda: bed(.62), 'bed3': lambda: bed(1.05), 'bedk': lambda: bed(1.05, True), 'table1': table1, 'table2': table2, 'chair': chair, 'stool': stool, 'bench': bench, 'sofa': sofa, 'throne': throne,
    'shelf': shelf, 'bookcase': bookcase, 'wardrobe': wardrobe, 'chest': closed_chest, 'desk': desk, 'hearth': hearth, 'stove': stove, 'lampf': lampf, 'candle': candelabra, 'rug': lambda: rug(True), 'rugs': lambda: rug(False),
    'tapestry': tapestry, 'banner': banner, 'mirror': mirror, 'clock': longclock, 'statue': statue, 'armor': armor_stand, 'barrel': barrel, 'crate': crate_, 'piano': spinet, 'globe': globe_, 'aquarium': aquarium, 'bath': bathtub,
    'basket': basket, 'harp': harp, 'vase': bouquet_vase, 'fbed': flowerbed, 'hedge': hedge, 'arch': rose_arch, 'fountain': fountain, 'ostatue': monument, 'obench': lambda: bench(True), 'lantern': street_lantern, 'sign': signpost_,
    'birdbath': birdbath, 'owell': draw_well, 'pavilion': pavilion, 'flag': flagpole, 'sundial': sundial, 'campfire': firebowl, 'stonepath': stonepath, 'cart': flower_cart, 'hay': haybale, 'workbench': workbench, 'obelisk': obelisk,
    'picnic': picnic, 'swing': swing,
}
for name, fn, n in (('painting', picture, 5), ('trophy', trophy, 3), ('plant', potplant, 4), ('planter', planter, 3), ('scarecrow', scarecrow, 2), ('fence', fence, 3), ('pond', pond, 2)):
    MOEBEL.update({f'{name}_{i}': (lambda fn=fn, i=i: fn(i)) for i in range(n)})
MOEBEL = {'m_' + k: v for k, v in MOEBEL.items()}


def mask_scene():
    """Alle Materialien durch reine Farben ersetzen: rot = Hauptfarbe, grün = Akzentfarbe, schwarz = bleibt"""
    for m in bpy.data.materials:
        nt = m.node_tree
        nt.nodes.clear()
        e, o = nt.nodes.new('ShaderNodeEmission'), nt.nodes.new('ShaderNodeOutputMaterial')
        e.inputs['Color'].default_value = (float(m.name.startswith('c1_')), float(m.name.startswith('c2_')), 0, 1)
        nt.links.new(e.outputs[0], o.inputs[0])
    s = bpy.context.scene
    s.cycles.samples, s.cycles.use_denoising = 24, False
