# Aschenkrone – Fundstücke, erstes Werkzeug aus Stock und Stein, Kleidung aus Fasern. Wird von render.py und ruestung3d.py geladen.
# Fasern behalten ihre natürliche Farbe (Materialname h8_ = im Spiel ungefärbt).
import bmesh
import ruestung as RU
from ruestung import *
from ruestung import R, A
from mathutils import Vector
rnd = np.random.default_rng

TON = {'halm': 1, 'fels': 1, 'rinde': 1, 'schnur': 1}      # im Spiel ist das Licht heller, ruestung3d.py senkt die Werte


def stoff(art, name, stufen, k, **kw):
    return mat(name, [(p, tuple(x * k * TON[art] for x in c)) for p, c in stufen], **kw)


halm = lambda n='h8_halm', k=1.0: stoff('halm', n, [(.28, (.20, .135, .045)), (.5, (.47, .36, .15)), (.74, (.70, .58, .30))], k, scale=3.2, stretch=(7, .7, 7), rough=.85, bump=.7, bscale=9, ao=.8)
halmd = lambda: halm('h8_halmd', .62)
schnur = lambda n='h8_schnur': stoff('schnur', n, [(.3, (.17, .105, .045)), (.55, (.42, .29, .13)), (.8, (.62, .47, .25))], 1, scale=16, rough=.92, bump=.6)
rinde = lambda n='h8_rinde', k=1.0: stoff('rinde', n, [(.3, (.10, .052, .026)), (.55, (.30, .175, .092)), (.78, (.48, .32, .19))], k, scale=4, stretch=(3, .6, 3), rough=.88, bump=.7, bscale=11)
fels = lambda n='h8_feuerstein', k=1.0: stoff('fels', n, [(.3, (.10, .10, .105)), (.52, (.255, .25, .245)), (.78, (.44, .43, .41))], k, scale=2.6, rough=.55, bump=.35, bscale=7, ao=.5)


def straehnen(name, L, m, seg=4, spitz=.25, ton=(.80, .70, .40)):
    """Viele Halme in einem Netz. L: (Linie(t) → Punkt, Richtung der Breite, halbe Breite, Helligkeit 0..1)"""
    vs, fs, at = [], [], []
    for f, q, b, h in L:
        k = len(vs)
        for i in range(seg + 1):
            t = i / seg
            p, w = Vector(f(t)), Vector(q) * b * (1 - (1 - spitz) * t ** 1.6)
            vs += [p - w, p + w]
            at += [h * (.25 + .75 * t)] * 2
            if i:
                j = k + 2 * i
                fs.append((j - 2, j - 1, j + 1, j))
    if 'ton' not in m:
        R.attr_mix(m, 'ton', tuple(x * TON['halm'] for x in ton))
        m['ton'] = 1
    return R.obj(name, vs, fs, m, attrs={'ton': at})


def gedreht(name, linie, r, m, n=90, litzen=3, dreh=5.0, seg=10):
    """Gedrehtes Seil entlang linie(t): mehrere Litzen winden sich umeinander"""
    P = [Vector(linie(i / (n - 1))) for i in range(n)]
    ob, up = [], Vector((.13, .31, .94)).normalized()
    F = []
    for i in range(n):
        t = (P[min(n - 1, i + 1)] - P[max(0, i - 1)]).normalized()
        up = (up - t * up.dot(t)).normalized()
        F.append((up.copy(), t.cross(up)))
    l = [0]
    for i in range(1, n):
        l.append(l[-1] + (P[i] - P[i - 1]).length)
    for k in range(litzen):
        pts = []
        for i in range(n):
            a = k * TAU / litzen + l[i] * dreh
            pts.append(tuple(P[i] + (F[i][0] * math.cos(a) + F[i][1] * math.sin(a)) * r * .55))
        ob.append(tube(name, pts, r * .58, m, seg, True, 2))
    return ob


def splitter(name, P, m, kante=.02, rau=.0, seed=1):
    """Zugeschlagener Stein: kantige Hülle um die Punkte"""
    q = rnd(seed)
    bm = bmesh.new()
    for p in P:
        bm.verts.new([c + rau * q.normal() for c in p])
    r = bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=list({v for v in r['geom_interior'] + r['geom_unused'] if isinstance(v, bmesh.types.BMVert)}), context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if kante:
        b = o.modifiers.new('b', 'BEVEL')
        b.width, b.segments, b.limit_method = kante, 1, 'NONE'
    return o


bpy = R.bpy


def ast(y0, y1, r, seed, m=None, krumm=.07, trieb=True):
    """Krummer Stock als Stiel"""
    m = m or rinde()
    w = lambda t, k: krumm * noise.noise(Vector((t * 2.6, seed, k))) * math.sin(min(1, t * 1.02) * PI) ** .6
    pts = [(w(t, 0), y0 + (y1 - y0) * t, w(t, 5)) for t in np.linspace(0, 1, 10)]
    rad = [r * (1.10 - .22 * t) * (1 + .12 * noise.noise(Vector((t * 7, seed, 9)))) for t in np.linspace(0, 1, 10)]
    ob = [tube('stiel', pts, rad, m, 20)]
    hell = mat('h8_schnitt', [(.3, (.42, .27, .13)), (.7, (.68, .50, .29))], scale=8, rough=.8)
    for e, q in ((0, 1), (9, 8)):
        d = (Vector(pts[e]) - Vector(pts[q])).normalized()
        ob.append(tube('c', [tuple(Vector(pts[e]) - d * r * .3), tuple(Vector(pts[e]) + d * r * .12)], rad[e] * .8, hell))
    if trieb:
        for k, s in ((2, 1), (4, -1)):
            b = Vector(pts[k])
            ob.append(tube('trieb', [tuple(b), tuple(b + Vector((s * r * 1.2, r * .9, r * .3))), tuple(b + Vector((s * r * 1.7, r * 2.0, r * .4)))], [r * .5, r * .38, r * .28], m))
    return ob


def bindung(y, h, r, n, breit=None, kreuz=True):
    """Faserseil um Stiel und Stein: Ringe und ein Kreuz darüber. breit: halbe Breite und Tiefe des Steins"""
    m, ob = schnur(), []
    for i in range(n):
        q = y - h / 2 + h * i / (n - 1)
        ob.append(tube('ring', [(r * math.cos(a), q + h / n * .45 * math.sin(a * .5), r * math.sin(a)) for a in np.linspace(0, TAU, 13)], h / n * .56, m))
    if kreuz:
        bx, by, bz = breit
        for s in (-1, 1):
            for z in (-1, 1):
                ob.append(tube('kreuz', [(-s * bx, y - by, z * r * .5), (-s * bx * .55, y - by * .55, z * bz * .92), (0, y, z * bz * 1.12), (s * bx * .55, y + by * .55, z * bz * .92), (s * bx, y + by, z * r * .5)], h / n * .5, m))
        for s in (-1, 1):
            for e in (-1, 1):
                ob.append(tube('um', [(s * bx, y + e * by, -r * .5), (s * bx * 1.02, y + e * by * 1.06, 0), (s * bx, y + e * by, r * .5)], h / n * .5, m))
    ob.append(tube('ende', [(r * .8, y - h * .5, r * .7), (r * 1.5, y - h * .8, r * 1.1), (r * 1.3, y - h * 1.35, r)], [h / n * .5, h / n * .42, h / n * .2], m))
    return ob


# ---------------------------------------------------------------- Werkzeug (Kopf bei +Y, Stiel nach unten, Maße wie Axt und Spitzhacke aus der Schmiede)
def steinaxt():
    q = rnd(3)
    P = []
    for t in np.linspace(-1, 1, 9):                       # Schneide, leicht gebogen und schartig
        P.append((1.00 - .20 * t * t + q.uniform(-.03, .03), .90 + .56 * t, q.uniform(-.015, .015)))
    for z in (-1, 1):
        for x, y, d in ((.66, 1.30, .09), (.66, .50, .09), (.62, .92, .145), (.30, 1.20, .15), (.28, .64, .15), (-.10, 1.14, .16), (-.12, .70, .16), (-.42, 1.06, .11), (-.44, .78, .11), (-.05, .92, .20)):
            P.append((x + q.uniform(-.04, .04), y + q.uniform(-.04, .04), z * (d + q.uniform(-.02, .02))))
    P += [(-.52, .92, 0), (.05, 1.24, 0), (.05, .60, 0)]
    return ast(-1.45, 1.36, .088, 3) + [splitter('kopf', P, fels(), .012)] + bindung(.92, .30, .165, 5, (.20, .36, .215))


def steinhacke():
    ob = ast(-1.60, 1.42, .088, 8)
    q = rnd(6)
    for s, L in ((-1, 1.22), (1, .98)):
        P = [(s * L, .78 if s < 0 else .86, 0)]
        for x, y, h, d in ((.0, 1.13, .17, .16), (.34, 1.11, .18, .15), (.70, 1.00, .125, .105), (.95 * L, .90 if s < 0 else .93, .055, .05)):
            for a in np.linspace(0, TAU, 7)[:-1] + x:
                P.append((s * (x + q.uniform(-.03, .03)), y + math.cos(a) * h * q.uniform(.85, 1.1), math.sin(a) * d * q.uniform(.85, 1.1)))
        ob.append(splitter('kopf', P, fels('h8_feuerstein%d' % (s + 1), 1 if s < 0 else 1.25), .012))
    ob.append(splitter('keil', [(x * .17 + q.uniform(-.02, .02), 1.33 + y * .09, z * .11) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], fels('h8_stein3', .8), .012))
    return ob + bindung(1.10, .34, .175, 5, (.24, .30, .225))


def steinharke():
    """Flacher Stein mit Zacken, quer an den Stiel gebunden"""
    q = rnd(9)
    P = []
    for i, x in enumerate(np.linspace(-.52, .52, 6)):
        P.append((x, .58 + .05 * abs(x) + q.uniform(-.02, .02), .42))
    for z in (-1, 1):
        P += [(s * (.50 + q.uniform(-.03, .03)), .74, .34 + z * .05) for s in (-1, 1)] + [(s * .34, 1.02, .12 + z * .07) for s in (-1, 1)] + [(0, .84, .27 + z * .085), (0, 1.10, .10 + z * .07)]
    quer = tube('quer', [(-.46, 1.06, .02), (0, 1.03, .05), (.47, 1.07, .01)], [.055, .062, .05], rinde('h8_rinde2', 1.3), 16)
    return ast(-1.9, 1.22, .070, 12, krumm=.05) + [splitter('kopf', P, fels(), .010), quer] + bindung(1.00, .24, .125, 4, (.20, .16, .20))


def steinspeer():
    q = rnd(5)
    P = [(0, 1.98, 0)]
    for t, w, d in ((.12, .075, .035), (.35, .150, .060), (.58, .175, .075), (.80, .130, .065), (1, .070, .045)):
        y = 1.98 - .74 * t
        for s in (-1, 1):
            P.append((s * (w + q.uniform(-.012, .012)), y + q.uniform(-.02, .02), q.uniform(-.008, .008)))
            P += [(q.uniform(-.02, .02) + s * w * .25, y, s * d)] + [(-s * w * .3, y + .03, s * d * .9)]
    ob = ast(-1.75, 1.34, .066, 21, krumm=.05) + [splitter('kopf', P, fels(), .007)]
    return ob + bindung(1.24, .24, .088, 5, kreuz=False)


def flach(f, ry=22, z=-45, c=(0, 0, 0), s=1.0):
    return lambda: A.hold(f(), c, ry, s, z)


# ---------------------------------------------------------------- Fundstücke und Seil
def faser():
    q, L = rnd(2), []
    for i in range(230):                                  # Büschel, in der Mitte gebunden
        a, k = q.uniform(0, TAU), math.sqrt(q.random())
        r0, r1, r2 = .17 * k, .30 * k + q.uniform(0, .12), .62 * k + q.uniform(0, .22)
        c, s, l = math.cos(a), math.sin(a), q.uniform(.85, 1.12)
        for e in (-1, 1):
            h = 1.30 if e > 0 else 1.05
            f = lambda t, c=c, s=s, r0=r0, r2=r2 * (1 if e > 0 else .72), e=e, l=l, h=h, a=a: (c * (r0 + (r2 - r0) * t ** 1.5) + .05 * math.sin(t * 4 + a * 3), e * t * h * l - (.18 * t * t * r2 if e > 0 else 0), s * (r0 + (r2 - r0) * t ** 1.5))
            L.append((f, Vector((-s, 0, c)) * .8 + Vector((.5, 0, .3)), q.uniform(.016, .030), q.random()))
    g = mat('halmgr', [(.3, (.14, .15, .035)), (.55, (.36, .36, .11)), (.8, (.58, .54, .24))], scale=3, stretch=(6, .6, 6), rough=.8, bump=.3)
    ob = [straehnen('halme', L[::3], g, 8, .1, (.80, .72, .40)), straehnen('halme2', L[1::3] + L[2::3], halm('hm'), 8, .1)]
    ob += gedreht('band', lambda t: (.235 * math.cos(t * TAU * 3), -.09 + .18 * t, .235 * math.sin(t * TAU * 3)), .042, schnur(), 90)
    ob += gedreht('ende', lambda t: (.20 + .22 * t, .02 - .42 * t * t, .17 + .10 * math.sin(t * 3)), .034, schnur(), 24)
    group(ob, (0, -.06, 0), (-10, 12, -32), 1.0)


def seil():
    m, ob = schnur(), []

    def rolle(t):                                         # locker aufgewickelt
        n = 4.4
        a, k = t * n * TAU, t * n
        r = .80 + .10 * math.sin(k * 2.3) + .05 * (k % 1)
        return r * math.cos(a), .62 * r * math.sin(a) * 1.25, -.24 + .125 * k + .05 * math.sin(a * 2 + k)
    ob += gedreht('seil', rolle, .105, m, 420, 3, 7.5)
    b = lambda t: (.80 + .25 * math.cos(t * TAU * 3) * .95, .0 + (t - .5) * .34, .07 + .44 * math.sin(t * TAU * 3))
    ob += gedreht('wickel', b, .075, m, 120, 3, 9)
    ob += gedreht('ende', lambda t: (-.52 - .12 * math.sin(t * 3), -.55 - .62 * t, .36 + .05 * math.sin(t * 5)), .100, m, 40, 3, 7.5)
    q, L = rnd(3), []
    for i in range(40):
        a = q.uniform(0, TAU)
        L.append((lambda t, a=a, l=q.uniform(.12, .24): (-.535 + .05 * math.cos(a) * (1 + t * 1.4), -1.16 - l * t, .31 + .05 * math.sin(a) * (1 + t * 1.4)), (1, 0, .3), .012, q.random()))
    ob.append(straehnen('franse', L, halm('fr'), 4, .2))
    group(ob, (0, .12, 0), (-24, 14, 8), 1.05)


# ---------------------------------------------------------------- Kleidung aus Fasern (Icons)
def reihe(fn, L, n, m, breite, seed, lage=.02, seg=6, streu=.35, sp=.3, aus=.10):
    """Franse: n Halme hängen an der Linie fn(u) → (Punkt, Richtung nach außen), Länge L"""
    q, S = rnd(seed), []
    for i in range(n):
        u = (i + q.uniform(-.4, .4)) / n
        p, d = (Vector(x) for x in fn(u))
        d.normalize()
        t_ = Vector((-d.z, 0, d.x))
        l, w, ab = L * q.uniform(.82, 1.12), q.normal(0, streu) * .12, lage * q.uniform(.4, 1.6)
        S.append((lambda t, p=p, d=d, t_=t_, l=l, w=w, ab=ab: p + d * (ab + aus * l * t ** 1.5) + t_ * l * w * t + Vector((0, -l * t, 0)), t_ + d * q.uniform(-.25, .25), breite * q.uniform(.7, 1.3), q.random()))
    return straehnen('franse', S, m, seg, sp)


def _rand(ws, ds, y0, y1, v, n=2.6, ab=1.02):
    def f(u):
        a = -u * TAU
        c, s = math.cos(a), math.sin(a)
        k = (abs(c) ** n + abs(s) ** n) ** (-1 / n)
        w, d = interp(v, *ws), interp(v, *ds)
        return (w * c * k * ab, y0 + (y1 - y0) * v, d * s * k * ab), (c, 0, s)
    return f


def i_weste():
    ws, ds = [(0, .74), (.3, .64), (.6, .74), (.82, .80), (.93, .66), (1, .42)], [(0, .46), (.3, .38), (.65, .46), (.9, .38), (1, .3)]
    y0, y1 = -.72, .92
    ob = [torso('weste', halmd(), ws, ds, y0, y1)]
    for i, v in enumerate((.94, .74, .54, .34, .14)):     # überlappende Lagen wie ein Strohdach
        ob.append(reihe(_rand(ws, ds, y0, y1, v), .50 if i < 4 else .58, 330, halm(f'h8_halm{i}', .86 + .06 * (i % 3)), .020, i, .03))
    for v in (.94, .20):
        f = _rand(ws, ds, y0, y1, v, ab=1.07)
        ob += gedreht('kordel', lambda t, f=f: f(t)[0], .055, schnur(), 160, 2, 10)
    for s in (-1, 1):                                     # Träger und Fransen an der Schulter
        ob += gedreht('traeger', lambda t, s=s: (s * (.42 + .10 * math.sin(t * PI)), .74 + .38 * math.sin(t * PI), .42 - .84 * t), .085, schnur(), 50, 3, 9)
        q = lambda u, s=s: ((s * (.74 + .10 * math.sin(u * PI)), .70 + .14 * math.sin(u * PI), .34 - .68 * u), (s, 0, (.5 - u) * 1.2))
        ob.append(reihe(q, .36, 70, halm(f'h8_schulter{s}', 1.05), .020, 20 + s, .02))
    vz = lambda x, y: interp((y - y0) / (y1 - y0), *ds) + .12
    for i in range(4):                                    # Schnürung
        y = .62 - i * .22
        for s in (-1, 1):
            ob.append(tube('schnur', [(-s * .13, y + .06, vz(0, y)), (0, y - .02, vz(0, y) + .05), (s * .13, y - .10, vz(0, y))], .026, schnur()))
    ob += gedreht('gurt', lambda t: _rand(ws, ds, y0, y1, .22, ab=1.10)(t)[0], .06, schnur(), 160, 3, 8)
    for s in (-1, 1):
        ob += gedreht('knoten', lambda t, s=s: (s * .10 * math.sin(t * 2.4), -.36 - .48 * t, .56 + .04 * math.sin(t * 3)), .045, schnur(), 24, 2, 10)
    group(ob, (0, .05, 0), (8, -18, 0), 1.0)


def i_rock():
    ws, ds = [(0, .94), (.5, .80), (.85, .64), (1, .58)], [(0, .62), (.5, .54), (.85, .43), (1, .39)]
    y0, y1 = -.95, .72
    ob = [torso('rock', halmd(), ws, ds, y0, y1, 2.2)]
    ob.append(reihe(_rand(ws, ds, y0, y1, .52, 2.2), 1.00, 420, halm('h8_halm0', .85), .024, 3, .02, 8, aus=.16))
    ob.append(reihe(_rand(ws, ds, y0, y1, .96, 2.2), 1.22, 420, halm('h8_halm1', 1.0), .026, 4, .05, 8, streu=.25, aus=.30))
    for v, r in ((.99, .060), (.92, .052)):
        ob += gedreht('bund', lambda t, v=v: _rand(ws, ds, y0, y1, v, 2.2, 1.09)(t)[0], r, schnur(), 160, 3, 8)
    for s in (-1, 1):
        ob += gedreht('knoten', lambda t, s=s: (.22 + s * .12 * math.sin(t * 2.2), .64 - .62 * t, .47 + .12 * t), .045, schnur(), 24, 2, 10)
    ob.append(smooth_mod(box('k', (.22, .66, .48), (.17, .15, .13), schnur(), .05), 1))
    group(ob, (0, .12, 0), (10, -16, 0), 1.05)


def i_haube():
    def f(u, v):
        a = u * TAU
        r = interp(v, (0, .86), (.3, .83), (.6, .66), (.85, .36), (1, .001))
        return r * math.cos(a), -.35 + 1.05 * math.sin(v * PI / 2) ** .9, .88 * r * math.sin(a)
    ob = [grid('haube', f, 80, 40, halmd(), wrapu=True)]
    oben = lambda u: ((.05 * math.cos(-u * TAU), .74, .05 * math.sin(-u * TAU)), (math.cos(-u * TAU), 0, math.sin(-u * TAU)))
    q, S = rnd(7), []
    for i in range(420):                                  # Halme laufen vom Scheitel nach unten
        a = -(i + q.uniform(-.4, .4)) / 420 * TAU * 1.0
        l, dr = q.uniform(.98, 1.10), q.normal(0, .03)
        S.append((lambda t, a=a, l=l, dr=dr: (lambda p: (p[0] * 1.03 + 0, p[1] + .025, p[2] * 1.03))(f(-(a + dr * t) / TAU * -1, 1 - min(1, t * l) * .999)), (-math.sin(a), 0, math.cos(a)), .030, q.random()))
    ob.append(straehnen('halme', S, halm('h8_halm0'), 10, 1.9))
    for v, r in ((.10, .055), (.34, .040), (.60, .034), (.82, .028)):
        ob += gedreht('kordel', lambda t, v=v: tuple(c * 1.07 if k != 1 else c + .02 for k, c in enumerate(f(t, v))), r, schnur(), 130, 2, 11)
    ob.append(reihe(lambda u: (lambda p: ((p[0] * 1.03, p[1], p[2] * 1.03), (p[0], 0, p[2])))(f(-u, .08)), .30, 260, halm('h8_halm1', 1.05), .020, 8, .03, 5))
    ob += gedreht('zopf', lambda t: (.10 * math.sin(t * 5), .72 + .22 * math.sin(t * PI), .10 * math.cos(t * 5)), .05, schnur(), 24, 2, 10)
    group(ob, (0, -.06, 0), (16, -18, 4), 1.08)


def i_sandalen():
    pts = [(-.62, -.24), (-.6, .24), (-.2, .27), (.3, .33), (.75, .33), (1.02, .15), (1.02, -.1), (.8, -.3), (.3, -.3), (-.2, -.24)]
    ob = []
    for x0, z0, rot in ((0, .42, 6), (.12, -.5, -6)):
        fr = []
        bett = R.prism('sohle', [(x * 1.16, z * 1.08) for x, z in pts][::-1], .10, halmd(), .04)
        bett.rotation_euler = (PI / 2, 0, 0)
        fr.append(bett)
        zw = lambda z_, s: max([x for x, z in [(pts[i][0] * 1.14 + (pts[(i + 1) % 10][0] - pts[i][0]) * 1.14 * k, pts[i][1] * 1.1 + (pts[(i + 1) % 10][1] - pts[i][1]) * 1.1 * k) for i in range(10) for k in np.linspace(0, 1, 12)] if abs(z - z_) < .035] or [0], key=lambda x: s * x)
        for i in range(9):                                # geflochtene Sohle: Kordeln nebeneinander
            z = -.30 + i * .077
            a, b = zw(z, -1), zw(z, 1)
            fr += gedreht('kord', lambda t, z=z, a=a, b=b: (a + (b - a) * t, .075, z), .046, schnur('h8_sohle') if i % 2 else halm('h8_sohle2'), 26, 2, 12)
        n = len(pts)
        fr += gedreht('rand', lambda t: (lambda i, k: (pts[i % n][0] * 1.20 + (pts[(i + 1) % n][0] - pts[i % n][0]) * 1.20 * k, .05, pts[i % n][1] * 1.16 + (pts[(i + 1) % n][1] - pts[i % n][1]) * 1.16 * k))(int(t * n), t * n % 1), .060, schnur(), 120, 2, 10)
        for x, h, w in ((.66, .26, .36), (.46, .34, .36)):
            fr += gedreht('riemen', lambda t, x=x, h=h, w=w: (x - .05 * math.sin(t * PI), .08 + h * 1.15 * math.sin(t * PI) ** .8, w * math.cos(t * PI)), .050, schnur(), 40, 2, 11)
        fr += gedreht('steg', lambda t: (.74 - 1.05 * t, .34 + .42 * t ** 1.3, 0), .045, schnur(), 36, 2, 11)
        for k in (0, .11):
            fr += gedreht('fessel', lambda t, k=k: (-.42 + .32 * math.cos(t * TAU), .70 + k + .05 * math.cos(t * TAU), .27 * math.sin(t * TAU)), .045, schnur(), 60, 2, 11)
        for s in (-1, 1):
            fr += gedreht('ferse', lambda t, s=s: (-.52 - .12 * t, .08 + .62 * t, s * (.27 - .06 * t)), .042, schnur(), 24, 2, 11)
        ob.append(group(fr, (x0 - .12, -.25, z0), (0, rot, 0)))
    group(ob, (0, .0, 0), (40, -26, 0), 1.0)


FASER = {'faser': faser, 'faserseil': seil, 'steinaxt': flach(steinaxt, 18, -34, (.15, .0, 0), 1.0), 'steinhacke': flach(steinhacke, 20, -34, (0, 0, 0), .94),
         'steinharke': lambda: group(steinharke(), (.20, .20, 0), (0, 24, 32), .92), 'steinspeer': flach(steinspeer, 22, -45, (0, .1, 0), .95),
         'faser_helm': i_haube, 'faser_chest': i_weste, 'faser_legs': i_rock, 'faser_boots': i_sandalen}
