# Modelle für Trophäen und Beutestücke der Kreaturen. Federn, Felle und Stoffe sind
# hell und neutral: core.js färbt sie je nach Kreatur ein.
import natur as N
import ruestung as K
from natur import tri, leaf, ball, egg, spline, bundle_tie, green, bpy_light, rnd
from ruestung import *


# ---------------------------------------------------------------- Hilfen
def horn(name, P, rad, m, seg=70, ringe=0, rh=.05, twist=0., attrs=(), tone=None):
    """Spitz zulaufender Körper entlang einer Linie, wahlweise mit Wülsten"""
    line, n = spline(P), 150

    def f(u, v):
        p = line(v)
        d = Vector(line(min(1, v + .01)) - line(max(0, v - .01))).normalized()
        s = d.cross(Vector((0, 0, 1))).normalized()
        w = s.cross(d)
        a = u * TAU + twist * v
        r = rad(v)
        if ringe:
            r *= 1 - rh * abs(math.sin((v ** .8) * ringe * PI + .4 * math.sin(a))) ** 6 + .02 * math.sin(a * 5)
        q = Vector(p) + (s * math.cos(a) + w * math.sin(a)) * r
        return (*q, *(tone(u, v) if tone else ()))
    return grid(name, f, seg, n, m, wrapu=True, attrs=attrs)


def cut_end(p, d, r, m):
    """Runder Abschluss an der Schnittstelle"""
    o = lathe('ende', [(r, -.02), (r * .9, .03), (.001, .05)], m, 40)
    o.location, o.rotation_euler = p, Vector(d).to_track_quat('Y', 'Z').to_euler()
    return o


def cap_brass(p, d, r):
    """Messingkappe mit Öse und Lederband"""
    g = BRASS()
    q = Vector(p)
    o = lathe('kappe', [(r * 1.05, -.16), (r * 1.10, -.14), (r * 1.06, -.02), (r * 1.10, .02), (r * .9, .10), (r * .3, .16), (.001, .17)], g, 48)
    o.location, o.rotation_euler = p, Vector(d).to_track_quat('Y', 'Z').to_euler()
    e = q + Vector(d).normalized() * .25
    c = hide_dark('band')
    return [o, ring('oese', .10, .035, g, tuple(e)), tube('band', [tuple(e + Vector(k)) for k in ((0, -.05, .05), (-.16, .18, .08), (-.10, .42, 0), (.12, .44, 0), (.16, .18, -.05), (0, -.05, -.05))], .035, c)]


def glow(name, c, e):
    return mat(name, [(0, c), (1, c)], bump=0, ao=0, rough=1, Emission_Color=(*c, 1), Emission_Strength=e)


def stone(name='fels', c=(.20, .19, .18)):
    return tri(name, c, .4, 1.8, scale=4, rough=.92, bump=.9, bscale=7)


# ---------------------------------------------------------------- Zähne, Hörner, Krallen
def tusk(kind):
    b = mat('elfenbein', [(.3, (.50, .37, .19)), (.52, (.80, .69, .48)), (.78, (.93, .87, .72))], scale=3, stretch=(3, 1, 3), rough=.32, bump=.2, Coat_Weight=.4)
    attr_mix(b, 'wurzel', (.30, .17, .075))
    attr_mix(b, 'blut', (.42, .006, .006))
    P = [(-.75, -1.15, 0), (-.12, -.95, .05), (.42, -.42, .1), (.62, .35, .06), (.42, 1.25, 0)] if kind == 'hauer' else [(-.05, 1.15, 0), (-.16, .55, .06), (-.10, -.10, .08), (.10, -.72, .04), (.42, -1.35, 0)]
    R0 = .42 if kind == 'hauer' else .40
    q = lambda u, v: (max(0, min(1, (.20 - v + .05 * math.sin(u * 40) * .5) * 7)), max(0, min(1, (v - .70 + .06 * math.sin(u * TAU * 3)) * 9)) if kind == 'fangzahn' else 0)
    o = horn('zahn', P, lambda v: R0 * (1 - v) ** .72 * (1 + .12 * math.exp(-(v / .1) ** 2)) + .004, b, 60, attrs=('wurzel', 'blut'), tone=q)
    d = Vector(P[0]) - Vector(P[1])
    ob = [o, cut_end(P[0], d, R0 * 1.1, tri('mark', (.30, .16, .08), rough=.9, bump=.6))]
    if kind == 'fangzahn':
        ob.append(egg((.50, -1.52, 0), (.06, .10, .06), tri('blut', (.42, .004, .006), rough=.1, Coat_Weight=1), n=20))
    group(ob, (0, .05, 0), (0, 14, 8 if kind == 'hauer' else -8), .94)


def horns(kind):
    """Rinderhorn, Dämonenhorn, Kriegshorn"""
    if kind == 'daemonenhorn':
        m = tri('horn', (.085, .022, .020), .35, 2.2, scale=4, stretch=(1, 4, 1), rough=.35, bump=.4, Coat_Weight=.35)
        attr_mix(m, 'spitze', (.45, .03, .01))
        o = horn('horn', [(-.70, -1.05, 0), (.10, -1.02, .1), (.72, -.45, .15), (.60, .35, .05), (.02, .66, -.05), (-.30, 1.30, -.1)], lambda v: .44 * (1 - v) ** .8 + .006, m, 70, 15, .17, 3., ('spitze',), lambda u, v: (max(0, v - .55) * 2.0,))
        ob = [o, cut_end((-.70, -1.05, 0), (-1, .02, -.1), .43, tri('mark', (.25, .06, .03), rough=.9, bump=.8))]
        group(ob, (.02, 0, 0), (0, 10, 0), .96)
        return
    m = mat('horn', [(.3, (.17, .085, .030)), (.52, (.52, .35, .16)), (.78, (.82, .68, .43))], scale=2.6, stretch=(1, 3, 1), rough=.35, bump=.3, Coat_Weight=.35)
    attr_mix(m, 'spitze', (.045, .025, .015))
    P = [(1.05, .72, .1), (.62, -.10, .12), (.05, -.62, .1), (-.62, -.72, .02), (-1.10, -.22, 0), (-1.28, .48, -.05)]
    rad = lambda v: .50 * (1 - v) ** .72 + (.075 if kind == 'kriegshorn' else .006)
    ob = [horn('horn', P, rad, m, 70, 8 if kind == 'horn' else 0, .06, 0, ('spitze',), lambda u, v: (max(0, min(1, (v - .52) * 2.4)),))]
    line = spline(P)
    if kind == 'horn':
        ob.append(cut_end(P[0], (.45, .82, 0), .50, tri('mark', (.55, .40, .24), rough=.9, bump=.9)))
    else:
        g = BRASS()

        def band(v, w, r=0.):
            p, d = line(v), Vector(line(max(0, v - .01)) - line(min(1, v + .01))).normalized()
            k = rad(v) + r
            o = lathe('reif', [(k * .96, -w), (k + .03, -w * .9), (k + .045, 0), (k + .03, w * .9), (k * .96, w)], g, 64)
            o.location, o.rotation_euler = tuple(p), d.to_track_quat('Y', 'Z').to_euler()
            return o
        ob += [band(.0, .09, .02), band(.30, .06), band(.66, .055), band(.96, .10, .01)]
        dk = lathe('mund', [(.50, .02), (.001, -.1)], DARK(), 48, 0)
        dk.location, dk.rotation_euler = P[0], Vector((.45, .82, 0)).to_track_quat('Y', 'Z').to_euler()
        ob.append(dk)
        c = hide_dark('riemen')
        a, b = line(.30), line(.66)
        ob.append(tube('riemen', [tuple(a + (0, .30, .05)), (.25, .75, .1), (-.2, 1.12, 0), (-.62, .55, -.05), tuple(b + (0, .18, 0))], .055, c))
    group(ob, (.05, -.02, 0), (0, -14 if kind == 'kriegshorn' else 0, 0), .90)


def claw():
    k = tri('kralle', (.055, .045, .040), .35, 3.0, scale=3, stretch=(3, 1, 3), rough=.25, bump=.2, Coat_Weight=.6)
    ob = [horn('kralle', [(-.28, .55, 0), (.18, .30, .08), (.45, -.25, .1), (.32, -.90, .05), (-.15, -1.45, 0)], lambda v: .34 * (1 - v) ** .7 + .004, k, 60)]
    b = ball('ballen', lambda a, d: (d.x * .58, d.y * .62, d.z * .50), tri('haut', (.13, .10, .085), rough=.9), 60, 40)
    b.location = (-.42, .72, -.05)
    ob += [b, fur(b, 5200, .42, (.055, .048, .045), (.42, .38, .34), -.35, 3)]
    group(ob, (.12, -.16, 0), (0, 0, -12), .84)


def sting(kind):
    if kind == 'stachel':
        m = tri('stachel', (.10, .045, .012), .3, 3, scale=3, stretch=(1, 4, 1), rough=.18, bump=.08, Coat_Weight=1)
        attr_mix(m, 'gelb', (.85, .50, .02))
        o = horn('stachel', [(-.80, 1.05, 0), (-.42, .60, .05), (-.05, .05, .08), (.38, -.55, .04), (.95, -1.30, 0)], lambda v: .50 * math.sin(PI * min(1, .26 + .74 * v)) ** 1.25 + .006, m, 60, 0, 0, 0, ('gelb',),
                 lambda u, v: ((1 if (v * 9) % 1 < .5 else 0) * (v < .42),))
        ob = [o, cut_end((-.80, 1.05, 0), (-.4, .5, 0), .36, tri('m', (.30, .14, .03), rough=.8))]
        ob += [egg((1.02, -1.40, 0), (.05, .075, .05), tri('gift', (.35, .70, .05), rough=.08, Coat_Weight=1), n=16)]
        group(ob, (-.02, .05, 0), (0, 12, 0), 1.05)
        return
    m = tri('panzer', (.24, .085, .022), .35, 2.2, scale=3, rough=.22, bump=.15, Coat_Weight=.8)
    P = spline([(-.70, -1.15, 0), (.10, -1.02, .05), (.68, -.48, .1), (.72, .28, .1), (.20, .78, .05), (-.30, .72, 0)])
    ob = []
    for i in range(10):
        p, d = P(i / 9), Vector(P(min(1, i / 9 + .02)) - P(max(0, i / 9 - .02))).normalized()
        s = 1 - .020 * i
        o = ball('glied', lambda a, k: (k.x * .30 * s * (1 - .15 * k.y), k.y * .34 * s, k.z * .30 * s * (1 + .06 * math.cos(a * 6))), m, 60, 40)
        o.location, o.rotation_euler = tuple(p), d.to_track_quat('Y', 'Z').to_euler()
        ob.append(o)
        ob += [egg(tuple(Vector(p) + d.cross(Vector((0, 0, 1))) * (.30 * s) + Vector((0, 0, z))), (.05, .05, .05), m, n=10) for z in (-.05, .14)]
    b = ball('blase', lambda a, k: (k.x * .36, k.y * .42, k.z * .36), m, 60, 40)
    b.location = (-.62, .55, .02)
    ob += [b, horn('dorn', [(-.72, .38, .02), (-.98, .12, .03), (-1.02, -.25, .02), (-.80, -.60, 0)], lambda v: .20 * (1 - v) ** .8 + .004, tri('dorn', (.03, .015, .01), rough=.12, Coat_Weight=1), 40),
           egg((-.76, -.72, 0), (.055, .085, .055), tri('gift', (.35, .70, .05), rough=.08, Coat_Weight=1), n=16)]
    group(ob, (.08, .10, 0), (0, 10, 0), 1.10)


def bone(kind):
    m = BONE()
    if kind == 'knochenpfeil':
        w = wood('schaft', (1.2, 1.1, .95))
        ob = [tube('schaft', [(0, -1.6, 0), (0, .95, 0)], .055, w)]
        ob.append(prism('spitze', [(0, 1.75), (-.20, 1.25), (-.30, .80), (-.12, .92), (-.08, .72), (.08, .72), (.12, .92), (.30, .80), (.20, 1.25)], .12, m, .035))
        ob.append(tube('w', [(.075 * math.cos(a), .68 + .018 * a, .075 * math.sin(a)) for a in np.linspace(0, 16, 60)], .026, TWINE()))
        f = tri('feder', (.26, .24, .22), .4, 1.8, scale=3, stretch=(1, 6, 1), rough=.8)
        for s in (-1, 1):
            ob.append(solid(grid('fd', lambda u, v, s=s: (s * (.05 + .26 * u * math.sin(PI * min(1, .15 + .8 * v)) ** .5), -1.55 + .75 * v - .20 * u, .015 * math.sin(v * 60) * u), 8, 40, f), .02))
        group(ob, (0, 0, 0), (0, 18, -45), .98)
        return

    ob = [lathe('schaft', [(.30, -1.0), (.23, -.70), (.19, -.30), (.18, .10), (.21, .60), (.29, 1.0)], m, 48)]
    for y in (-1, 1):
        for x in (-1, 1):
            o = ball('kopf', lambda a, d: ((lambda k: (d.x * .31 * k, d.y * .33 * k, d.z * .29 * k))(1 + .06 * noise.noise(d * 2 + Vector((x, y, 0))))), m, 50, 36)
            o.location = (x * .23, y * 1.12, 0)
            ob.append(o)
        ob.append(egg((0, y * .98, 0), (.36, .24, .25), m, n=36))
    q = grid('splitter', lambda u, v: ((lambda r, a: (r * math.cos(a), -.65 + 1.25 * v + .10 * math.sin(a * 3) * v, r * math.sin(a)))(.15 * (1 - v) ** .7 + .004 + .09 * math.exp(-(v / .12) ** 2), u * TAU)), 40, 60, m, wrapu=True)
    group(ob, (-.12, .10, 0), (0, 14, -42), 1.0)
    group([q], (.62, -.78, .25), (0, 0, 62), .85)


# ---------------------------------------------------------------- Fell, Pfoten, Schwänze
def pelt():
    """Fell, ausgebreitet; neutral hellgrau"""
    m = tri('haut', (.42, .37, .31), rough=.9)
    S = [(0, 1.30), (.24, 1.24), (.32, 1.02), (.50, .95), (.95, 1.18), (1.16, 1.02), (.92, .62), (.62, .35), (.56, -.10), (.66, -.45), (1.02, -.82), (.98, -1.10), (.72, -1.08), (.36, -.80), (.18, -.88), (.10, -1.50), (0, -1.58)]
    out = np.array(S + [(-x, y) for x, y in reversed(S[1:-1])])
    n = len(out)
    c = np.array((0, .1))

    def f(u, v):
        k = u * n
        i, t = int(k) % n, k % 1
        p = out[i] * (1 - t) + out[(i + 1) % n] * t
        q = c * (1 - v) + p * v if abs(p[0]) > .3 else np.array((p[0] * v, .1 + (p[1] - .1) * v))
        return q[0], q[1], .20 * (1 - v ** 2) + .06 * noise.noise(Vector((q[0] * 2, q[1] * 2, 0)))
    o = solid(grid('haut', f, 136, 30, m, wrapu=True), .04)
    o.data.flip_normals() if o.data.polygons[40].normal.z < 0 else None
    fl = fur(o, 17000, .24, (.16, .145, .13), (.86, .82, .76), .95, 2)
    group([o, fl], (0, .12, 0), (-10, 0, 8), .90)


def tail():
    """Fuchsschwanz"""
    P = spline([(-.85, 1.05, 0), (-.55, .45, .05), (.05, -.05, .1), (.55, -.60, .08), (.42, -1.25, 0)])
    rd = lambda v: .10 + .30 * math.sin(PI * min(1, v ** .8 * .92)) ** .9 * (1 if v < .97 else .5)
    hu = tri('haut', (.40, .14, .03), rough=.9)
    ob = cap_brass((-.88, 1.10, 0), (-.45, .85, 0), .14)

    def f(u, v):
        p, d = P(v), Vector(P(min(1, v + .01)) - P(max(0, v - .01))).normalized()
        s = d.cross(Vector((0, 0, 1))).normalized()
        q = Vector(p) + (s * math.cos(u * TAU) + s.cross(d) * math.sin(u * TAU)) * rd(v)
        return tuple(q)
    o = grid('kern', f, 60, 90, hu, wrapu=True)
    if o.data.polygons[60].normal.dot(o.data.polygons[60].center - Vector((0, 0, 0))) is None:
        pass
    ob.append(o)
    # eigenes Fell: Haare liegen zur Spitze hin
    q = rnd(4)
    vs, fs, ton, wei = [], [], [], []
    for i in range(15000):
        u, v = q.random() * TAU, q.random() ** .85 * .99
        p, d = Vector(P(v)), Vector(P(min(1, v + .01)) - P(max(0, v - .01))).normalized()
        s = d.cross(Vector((0, 0, 1))).normalized()
        n = s * math.cos(u) + s.cross(d) * math.sin(u)
        b = p + n * rd(v) * .97
        h = (d * 1.0 + n * .55 + Vector(q.normal(0, .16, 3))).normalized()
        w = h.cross(Vector(q.normal(0, 1, 3))).normalized() * .020
        L = .34 * q.uniform(.6, 1.2)
        k = len(vs)
        e = b + h * L - n * .08
        vs += [b - w, b + w, b + h * L * .55 + w * .7, b + h * L * .55 - w * .7, e]
        fs += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]
        t = q.random()
        ton += [t * .3, t * .3, t * .6 + .1, t * .6 + .1, min(1, t + .2)]
        wei += [min(1, max(0, (v - .70 + .06 * q.normal()) * 9))] * 5
    m = mat('fell', [(0, (.26, .055, .008)), (1, (.26, .055, .008))], rough=.8, bump=0, ao=.5)
    attr_mix(m, 'ton', (.90, .33, .06))
    attr_mix(m, 'weiss', (.90, .84, .74))
    ob.append(obj('fell', vs, fs, m, attrs={'ton': ton, 'weiss': wei}))
    group(ob, (.10, -.02, 0), (0, 0, 8), 1.02)


def foot():
    """Hasenpfote als Glücksbringer"""
    b = ball('pfote', lambda a, d: (d.x * (.46 + .10 * max(0, -d.y)), d.y * .92, d.z * .42 + .10 * max(0, -d.y) ** 2), tri('haut', (.50, .38, .26), rough=.9), 80, 60)
    b.location = (0, -.42, 0)
    ob = [b, fur(b, 12000, .14, (.34, .22, .12), (.94, .84, .68), .55, 6)]
    k = tri('kralle', (.12, .08, .05), rough=.3)
    for x in (-.30, -.10, .11, .31):
        ob.append(horn('kr', [(x, -1.24, .30), (x * 1.05, -1.42, .38), (x * 1.08, -1.56, .34)], lambda v: .05 * (1 - v) + .004, k, 14))
    ob += cap_brass((0, .52, 0), (0, 1, 0), .36)
    group(ob, (.02, .12, 0), (8, 0, -14), 1.0)


def rattail():
    m = tri('schwanz', (.56, .26, .20), .55, 1.4, scale=5, rough=.5, bump=.2, Coat_Weight=.15)
    o = horn('schwanz', [(-1.05, .85, 0), (-.35, 1.05, .08), (.45, .72, .1), (.62, .02, .1), (.05, -.38, .15), (-.62, -.62, .1), (-.55, -1.18, .1), (.20, -1.32, .05), (1.12, -.95, 0)],
             lambda v: .20 * (1 - v) ** .75 + .012, m, 40, 46, .16)
    b = ball('b', lambda a, d: (d.x * .26, d.y * .24, d.z * .24), tri('h', (.12, .10, .08), rough=.9), 40, 24)
    b.location = (-1.08, .82, 0)
    group([o, b, fur(b, 1700, .26, (.07, .055, .045), (.38, .31, .25), .1, 3)], (.05, .08, 0), (0, 0, 0), .90)


def hoof():
    m = tri('huf', (.13, .085, .055), .35, 2.4, scale=3, stretch=(4, .8, 4), rough=.4, bump=.4, Coat_Weight=.25)

    def f(u, v):
        a = u * TAU
        r = (.80 - .30 * v) * (1 + .10 * math.sin(a) * (1 - v)) + .004 * math.sin(v * 40)
        return r * math.cos(a) * .94, -.95 + 1.15 * v, r * math.sin(a) + .22 * (1 - v)
    ob = [grid('huf', f, 90, 60, m, wrapu=True)]
    b = ball('fessel', lambda a, d: (d.x * .50, d.y * .66, d.z * .48), tri('haut', (.20, .12, .07), rough=.9), 60, 40)
    b.location = (0, .52, 0)
    ob += [b, fur(b, 8500, .42, (.10, .055, .028), (.62, .42, .26), 1.3, 5)]
    ir = steel('eisen', .25)
    A = np.linspace(-.45, PI + .45, 30)
    ob.append(tube('eisen', [(.82 * math.cos(a) * .95, -1.02, .86 * math.sin(a) + .20) for a in A], .095, ir))
    ob += [egg((.80 * math.cos(a), -.93, .92 * math.sin(a) + .24), (.045, .06, .045), ir, n=10) for a in (.4, .85, 1.3, 1.85, 2.3, 2.75)]
    group(ob, (0, -.02, 0), (10, -18, 0), 1.08)


# ---------------------------------------------------------------- Federn, Haut, Stoff
def plume():
    """Große Feder, hell und neutral"""
    m = mat('fahne', [(.32, (.40, .37, .34)), (.5, (.72, .69, .65)), (.68, (.93, .91, .87))], scale=2.2, stretch=(1.5, 1.5, 1), rough=.7, bump=.1)
    attr_mix(m, 'strahl', (.26, .24, .22))
    q = rnd(3)
    cuts = [(-1, .33, .05), (1, .50, .06), (-1, .66, .045), (1, .24, .035), (1, .78, .04)]
    line = spline([(-.95, -1.45, 0), (-.62, -.85, .05), (-.12, -.10, .12), (.45, .68, .10), (1.02, 1.42, 0)])
    ob = []
    for s in (-1, 1):
        def f(u, v, s=s):
            t = .10 + .90 * v
            p, d = line(t), Vector(line(min(1, t + .01)) - line(t - .01)).normalized()
            n = Vector((-d.y, d.x, 0)) * s
            w = (.40 if s > 0 else .33) * math.sin(PI * min(1, .08 + .92 * v ** .85)) ** .62
            for c, cv, cw in cuts:
                if c == s:
                    w *= 1 - .62 * math.exp(-((v - cv) / cw * 2) ** 4) * 1
            b = Vector(p) + n * w * u + d * .34 * u * w * 1.6
            st = (v * 60 + u * 0) % 1
            return b.x, b.y, b.z + .10 * math.sin(u * PI * .6) - .012 * math.cos(v * 60 * TAU) * u, .55 * (st < .22) * min(1, u * 3) + .5 * max(0, v - .85) * 4 * u
        ob.append(solid(grid('fahne', f, 22, 420, m, attrs=('strahl',)), .015))
    ob.append(tube('kiel', [tuple(line(t) + (0, 0, .03)) for t in np.linspace(0, .98, 14)], [.05 - .043 * i / 13 for i in range(14)], tri('kiel', (.72, .60, .42), rough=.4)))
    dn = tri('flaum', (.80, .78, .74), rough=.9)
    for i in range(50):
        t, s = .10 + .10 * q.random(), 1 if i % 2 else -1
        p = line(t)
        a = .95 + s * q.uniform(.5, 1.5)
        L = q.uniform(.12, .26)
        ob.append(tube('fl', [tuple(p), tuple(p + (L * .6 * math.cos(a), L * .6 * math.sin(a), .04)), tuple(p + (L * math.cos(a + .5 * s), L * math.sin(a + .5 * s), .02))], [.012, .009, .002], dn, 4))
    group(ob, (0, 0, 0), (0, 10, 0), 1.02)


def batwing():
    m = tri('haut', (.10, .055, .060), .4, 2.6, scale=3, rough=.5, bump=.3, bscale=14, Subsurface_Weight=.15)
    attr_mix(m, 'ader', (.30, .10, .09))
    b = tri('finger', (.085, .055, .050), .4, 2.4, rough=.55, bump=.3)
    W = Vector((-.05, .95, .12))                 # Handgelenk
    T = [Vector((1.42, -.10, 0)), Vector((.85, -.98, .05)), Vector((.05, -1.18, .05)), Vector((-.72, -.85, 0)), Vector((-1.20, -.15, 0))]
    ob = []
    for i in range(4):
        a, c = T[i], T[i + 1]
        org = W if i < 3 else W

        def f(u, v, a=a, c=c):
            e = a.lerp(c, u) + (W - (a + c) / 2).normalized() * .30 * math.sin(PI * u)
            p = W.lerp(e, v)
            k = .5 * math.exp(-((u * 5 + .6 * math.sin(v * 5)) % 1 - .5) ** 2 / .004) * v
            return p.x, p.y, p.z - .16 * math.sin(PI * u) * math.sin(PI * v * .8), min(1, k)
        ob.append(solid(grid('haut', f, 40, 40, m, attrs=('ader',)), .02))
        if i < 4:
            mid = W.lerp(a, .5) + Vector((.10, .10, .06)) * (1 if i < 2 else .3)
            ob.append(tube('finger', [tuple(W), tuple(mid), tuple(a + Vector((0, 0, .02)))], [.065, .045, .012], b))
    ob.append(tube('arm', [tuple(W), (-.55, .42, .12), (-1.20, -.15, .04)], [.085, .10, .12], b))
    ob.append(egg(tuple(W), (.11, .11, .10), b))
    ob.append(horn('kralle', [tuple(W), (-.10, 1.20, .15), (.02, 1.42, .15), (.20, 1.46, .1)], lambda v: .07 * (1 - v) + .004, tri('kr', (.60, .50, .36), rough=.3), 20))
    group(ob, (-.08, -.08, 0), (0, 0, -8), 1.04)


def rag():
    """Zerfetztes Tuch, neutral"""
    m = cloth('tuch')

    def f(u, v):
        x = (u - .5) * (1.0 + 1.0 * v ** .7)
        cut = .55 * abs(noise.noise(Vector((u * 7, 3.1, 0)))) + .22 * abs(noise.noise(Vector((u * 23, 1, 0)))) + .22 * abs(math.sin(u * 11))
        y = 1.15 - (2.55 - cut * 1.6) * v + .10 * math.sin(u * PI)
        k = .30 * v + .10
        return x * 1.05 + .10 * math.sin(v * 4), y, k * math.sin(u * 15 + math.sin(v * 3)) * .8
    o = solid(grid('tuch', f, 200, 120, m), .02)
    kn = [ball('knoten', lambda a, d: (d.x * .30, d.y * .20 * (1 + .15 * math.sin(a * 5)), d.z * .24), m, 60, 30)]
    kn[0].location = (0, 1.16, .02)
    kn.append(solid(grid('zipfel', lambda u, v: ((u - .5) * (.18 + .5 * v) - .28 * v, 1.2 + .34 * v, .08 * math.sin(u * 9) * v + .05), 24, 20, m), .02))
    kn.append(solid(grid('zipfel', lambda u, v: ((u - .5) * (.18 + .45 * v) + .30 * v, 1.2 + .28 * v, .08 * math.sin(u * 9 + 1) * v), 24, 20, m), .02))
    group([o] + kn, (0, -.05, 0), (-6, 14, -6), 1.0)


def bandage():
    m = mat('binde', [(.3, (.50, .42, .28)), (.55, (.78, .70, .54)), (.78, (.90, .84, .70))], scale=4, rough=.95, bump=.8, bscale=45)
    attr_mix(m, 'schmutz', (.30, .20, .10))
    fl = lambda x, y, z: max(0, min(1, noise.noise(Vector((x * 1.4, y * 1.4, z))) * 2.4 - .35))

    def f(u, v):                      # Spirale
        a = u * TAU * 5.25
        r = .16 + .148 * u * 5.25 + .012 * math.sin(a * 7)
        return r * math.cos(a), r * math.sin(a), (v - .5) * .95 + .02 * math.sin(a * 3), fl(r * math.cos(a), r * math.sin(a), v)
    ob = [solid(grid('rolle', f, 420, 16, m, attrs=('schmutz',)), .055)]
    a1 = TAU * 5.25
    r1 = .16 + .148 * 5.25
    x1, y1 = r1 * math.cos(a1), r1 * math.sin(a1)
    ob.append(solid(grid('ende', lambda u, v: (x1 - 1.0 * u - .55 * u * u, y1 + .10 * math.sin(u * 5) - .55 * u * u, (v - .5) * .95 + .04 * math.sin(u * 9), fl(u * 2, 3, v)), 60, 16, m, attrs=('schmutz',)), .05))
    group(ob, (.30, -.12, 0), (0, 38, 0), 1.12)


def silk():
    """Knäuel Spinnenseide"""
    m = mat('seide', [(.3, (.55, .56, .58)), (.55, (.80, .81, .83)), (.78, (.95, .95, .96))], scale=8, rough=.35, bump=.1, Coat_Weight=.4)
    q = rnd(2)
    ob = [egg((0, 0, 0), (.86, .80, .80), m, n=60)]
    for i in range(46):
        n = Vector(q.normal(0, 1, 3)).normalized()
        a = n.cross(Vector((0, 0, 1))).normalized()
        b = n.cross(a)
        r = .88 + .06 * q.random()
        ob.append(tube('faden', [tuple((a * math.cos(t) + b * math.sin(t)) * r * (1 + .015 * math.sin(3 * t + i)) * 1.0) for t in np.linspace(0, TAU * 1.02, 26)], q.uniform(.016, .036), m, 8))
    ob.append(tube('ende', [(.60, -.60, .35), (.95, -.90, .3), (1.30, -.72, .2), (1.15, -.35, .15), (.92, -.62, .2), (1.10, -1.15, .1), (1.42, -1.30, 0)], .028, m))
    group(ob, (-.10, .08, 0), (0, 0, 0), 1.18)


def rope():
    m = mat('hanf', [(.3, (.22, .13, .05)), (.52, (.52, .36, .17)), (.78, (.74, .57, .32))], scale=9, rough=.95, bump=.6, bscale=30)

    def strand(P, r, n, turns):
        line = spline(P)
        for k in range(3):
            pts = []
            for i in range(n):
                t = i / (n - 1)
                p, d = line(t), Vector(line(min(1, t + .004)) - line(max(0, t - .004))).normalized()
                s = d.cross(Vector((0, 0, 1)))
                s = s.normalized() if s.length > .01 else Vector((1, 0, 0))
                a = turns * TAU * t + k * TAU / 3
                pts.append(tuple(Vector(p) + (s * math.cos(a) + s.cross(d) * math.sin(a)) * r * .55))
            ob.append(tube('litze', pts, r * .62, m, 8, res=3))
    ob = []
    P = []
    for i in range(int(4.4 * 12) + 1):
        a = i / 12 * TAU
        r = .92 + .07 * math.sin(a * .37 + 1)
        P.append((r * math.cos(a), r * math.sin(a) * .98, -.30 + .135 * a / TAU + .05 * math.sin(a * .7)))
    e = P[-1]
    P += [(e[0] - .5, e[1] - .55, .40), (-.20, -.95, .55), (.25, -1.45, .4)]
    strand(P, .115, 760, 62)
    strand([(.05, 1.28, .1), (.18, 1.02, .52), (.12, .72, .55), (-.05, .60, .1), (-.16, .72, -.35), (-.14, 1.12, -.35), (.0, 1.26, .1), (.16, 1.05, .55), (.35, .60, .62), (.55, .28, .60)], .10, 130, 11)
    group(ob, (0, .06, 0), (-24, 10, 0), 1.06)


def vine():
    g = tri('ranke', (.075, .13, .035), .35, 2.2, scale=4, stretch=(1, 3, 1), rough=.55, bump=.5)
    th = tri('dorn', (.42, .16, .06), .6, 1.7, rough=.35)
    L = spline([(-1.15, -1.25, 0), (-.35, -1.05, .1), (.55, -.70, .2), (.72, .05, .1), (.05, .28, -.15), (-.52, -.12, -.1), (-.30, -.62, .25), (.35, -.30, .35), (.42, .55, .15), (.10, 1.05, 0), (.52, 1.42, 0)])
    q = rnd(6)
    ob = [horn('ranke', [tuple(L(t)) for t in np.linspace(0, 1, 26)], lambda v: .125 * (1 - .75 * v), g, 24)]
    for i in range(30):
        t = .03 + i * .031
        p, d = Vector(L(t)), Vector(L(t + .01) - L(t - .01)).normalized()
        s = d.cross(Vector((0, 0, 1))).normalized()
        a = i * 2.4
        n = s * math.cos(a) + s.cross(d) * math.sin(a) * .8 + Vector((0, 0, .25))
        n.normalize()
        r = .115 * (1 - .75 * t)
        ob.append(horn('dorn', [tuple(p + n * r * .7), tuple(p + n * (r + .13) + d * .03), tuple(p + n * (r + .28) + d * .11)], lambda v: .062 * (1 - v) + .002, th, 10))
    lf = green('blatt', (.05, .15, .03), (.28, .40, .14))
    for t, a, k in ((.30, .1, .62), (.62, 2.9, .55), (.80, .2, .52), (.93, 2.6, .45), (.12, 1.9, .5)):
        ob.append(leaf(tuple(L(t) + (0, 0, .08)), a, k, .19, lf, .15, .2, .01, 6, .8, .25, .15, 21, 34))
    group(ob, (.08, -.05, 0), (0, 0, 0), 1.0)


def hair():
    """Locke aus Einhornhaar"""
    m = mat('haar', [(.32, (.52, .50, .62)), (.52, (.82, .80, .88)), (.72, (.97, .96, 1))], scale=3, stretch=(5, .5, 5), rough=.25, bump=.1, Coat_Weight=.4)
    q = rnd(3)
    ob = []
    for i in range(110):
        a, r = q.random() * TAU, math.sqrt(q.random())
        x, z = r * math.cos(a), r * math.sin(a)
        P = [(-.62 + .10 * x, 1.32 + .05 * z, .1 * z), (-.40 + .13 * x, .86, .13 * z), (.02 + .30 * x, .30, .26 * z), (.26 + .34 * x, -.35, .30 * z), (-.10 + .30 * x, -.95 - .05 * r, .26 * z), (-.05 + .12 * x + .1 * q.normal(), -1.38 - .10 * q.random(), .15 * z), (.35 + .08 * x, -1.38 + .16 * q.normal(), .1 * z)]
        ob.append(tube('h', P, [.022, .030, .034, .034, .030, .018, .003], m, 6))
    b = tri('band', (.36, .08, .46), rough=.35, Coat_Weight=.3)
    k = [tube('band', [(.17 * math.cos(t), .012 * t - .04, .17 * math.sin(t)) for t in np.linspace(0, TAU * 4, 80)], .034, b)]
    for s in (-1, 1):
        k += [solid(grid('schl', lambda u, v, s=s: (s * .42 * math.sin(PI * v) ** .8 * (1 if v < .5 else 1), (.18 - .36 * v) * math.sin(PI * v) + .02, .18 + (u - .5) * .20), 6, 40, b), .02),
              solid(grid('ende', lambda u, v, s=s: (s * (.05 + .32 * v) + (u - .5) * .13, -.05 - .55 * v, .18 + .04 * math.sin(v * 6)), 6, 20, b), .02)]
    ob.append(group(k, (-.40, .90, 0), (0, 0, 32), 1))
    group(ob, (.10, .04, 0), (0, 0, 0), .93)


# ---------------------------------------------------------------- Steine, Panzer, Schleim
def slime(kind):
    c = {'schleim': (.09, .46, .035), 'moorschlamm': (.13, .075, .030)}[kind]
    mud = kind != 'schleim'
    m = tri('schleim', c, .45, 1.7, scale=1.8, rough=.35 if mud else .07, bump=.7 if mud else .04, bscale=8, Coat_Weight=1, Coat_Roughness=.05, **({} if mud else {'Transmission_Weight': .35, 'IOR': 1.35, 'Emission_Color': (*c, 1), 'Emission_Strength': .22}))

    def f(a, d):
        r = 1 + .16 * noise.noise(d * 1.5) + (.10 * fb(d.x, d.y, d.z, 3) if mud else 0)
        fl = .30 * max(0, -d.y) * (1 + .5 * math.sin(a * 5 + .6) + .3 * math.sin(a * 3))
        return d.x * (1.02 * r + fl), max(-.42, d.y * .92 * r) - .30, d.z * (.95 * r + fl)
    ob = [ball('klumpen', f, m, 150, 90)]
    q = rnd(3)
    for i in range(12):
        a, b = q.random() * PI, q.uniform(.1, 1.2)
        k = q.uniform(.05, .13)
        d = Vector((math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)))
        ob.append(egg((d.x * .98, d.y * .90 - .30, d.z * .93), (k, k, k), m, n=20))
    ob += [egg(p, s, m, n=24) for p, s in (((-1.28, -.68, .3), (.15, .10, .13)), ((1.25, -.66, .5), (.19, .12, .16)), ((.95, -.70, 1.05), (.11, .08, .10)))]
    group(ob, (0, .18, 0), (20, 0, 0), 1.0)


def shell(kind):
    """Käferpanzer: Rücken mit Flügeldecken"""
    c = {'chitin': (.030, .13, .15), 'zeckenpanzer': (.22, .055, .030)}[kind]
    m = tri('chitin', c, .3, 2.6, scale=2, stretch=(1, 2, 1), rough=.20, metal=.35, bump=.12, bscale=20, Coat_Weight=1, Coat_Roughness=.05)
    attr_mix(m, 'naht', tuple(x * .12 for x in c))
    ob = []

    def f(u, v):
        x, y = (2 * u - 1), 2 * v - 1
        w = (1.0 - .20 * max(0, y)) * math.sqrt(max(0, 1 - abs(y) ** 2.6))
        s = math.exp(-(x / .030) ** 2) if y < .40 else 0
        s = max(s, math.exp(-((y - .42 - .10 * x * x) / .035) ** 2))
        r = .5 + .5 * math.cos(x * 9 * PI / 2) if y < .4 else .5
        z = .78 * math.sqrt(max(0, 1 - x * x * .98)) * max(0, 1 - y * y) ** .42 - .14 * s + .025 * r * (y < .4)
        return x * w * .98, y * 1.35, z, s
    ob.append(solid(grid('panzer', f, 180, 180, m, attrs=('naht',)), .05))
    dk = tri('innen', (.05, .03, .02), rough=.7)
    for s in (-1, 1):
        for y, L in ((.62, .42), (.10, .50), (-.45, .44)):
            ob.append(horn('dorn', [(s * .84, y, .02), (s * (1.0 + .3 * L), y - .02, .06), (s * (1.0 + L), y - .20, .02)], lambda v: .10 * (1 - v) + .006, m, 16))
        ob.append(horn('zange', [(s * .28, 1.22, .10), (s * .40, 1.48, .12), (s * .16, 1.66, .10)], lambda v: .085 * (1 - v) + .006, dk, 16))
    if kind == 'zeckenpanzer':
        l = tri('fleck', (.72, .52, .28), rough=.3, Coat_Weight=.6)
        ob += [egg((x, y, .80 * math.sqrt(1 - x * x) * (1 - (y / 1.35) ** 2) ** .42 - .02), (.10, .13, .04), l, n=20) for x, y in ((-.38, -.05), (.38, -.05), (-.30, -.62), (.30, -.62), (0, .82))]
    group(ob, (0, -.10, -.2), (-24, 16, -8), .92)


def scale_plate(kind):
    """Drachen- und Salamanderschuppe"""
    c = {'drachenschuppe': (.30, .022, .016), 'salamanderschuppe': (.70, .20, .010)}[kind]
    m = tri('schuppe', c, .28, 2.4, scale=2.6, stretch=(3, .8, 1), rough=.25, metal=.35, bump=.3, bscale=9, Coat_Weight=.8, Coat_Roughness=.08)
    attr_mix(m, 'rand', (.75, .42, .10) if kind == 'drachenschuppe' else (.10, .025, .012))

    def pl(s, seed):
        def f(u, v):
            t, y = 2 * u - 1, v
            w = 1.0 * math.sin(PI * min(1, .17 + .83 * y ** .80)) ** .72
            z = .42 * (1 - t * t) * math.sin(PI * (.25 + .62 * y)) + .16 * math.exp(-(t / .10) ** 2) * (1 - y * .3) + .020 * math.sin(y * 34 - 5 * t * t)
            e = max(0, (abs(t) - .84) * 6, (y - .93) * 14)
            return t * w * s, (1.25 - 2.6 * y) * s, z * s, min(1, e)
        return solid(grid('schuppe', f, 110, 130, m, attrs=('rand',)), .07)
    a = group([pl(1.0, 0)], (.10, -.05, .15), (0, 10, 12), 1)
    b = group([pl(.62, 1)], (-.72, .62, -.35), (0, 0, 52), 1)
    e = group([pl(.55, 2)], (.95, -.60, -.35), (0, 0, -36), 1)
    group([a, b, e], (-.02, .06, 0), (-6, 0, 0), .96)


def shard():
    """Schwarzer Panzersplitter"""
    m = tri('schwarz', (.045, .047, .055), .3, 3.4, scale=4, rough=.30, metal=.9, bump=.25, bscale=10)
    ed = steel('bruch', .15)
    O = [(-.95, .55), (-.62, .10), (-.80, -.38), (-.25, -.55), (-.08, -1.25), (.22, -.72), (.62, -.88), (.70, -.20), (1.05, .20), (.72, .62), (.40, 1.12), (.05, .82), (-.42, 1.02)]
    ob = [prism('kern', O, .10, ed, .02)]
    a = prism('platte', [(x * .95, y * .95) for x, y in O], .22, m, .06)
    a.location = (0, 0, .05)
    ob.append(a)
    ob += [rivet((x, y, .17), .085, gold('n')) for x, y in ((-.30, .66), (-.42, .22), (-.50, -.20))]
    ob += [tube('zier', P, .032, gold('z')) for P in ([(-.10, .72, .17), (-.18, .10, .17), (-.24, -.45, .17)], [(.02, .70, .17), (-.06, .10, .17), (-.12, -.50, .17)])]
    ob.append(tube('riss', [(.36, 1.0, .165), (.42, .55, .17), (.30, .25, .17), (.48, -.15, .165)], [.02, .03, .025, .004], DARK()))
    group(ob, (0, .02, 0), (-22, 24, 6), 1.2)


def ember(kind):
    """Glutstein, Lavaperle, Golemkern: Fels mit glühenden Rissen"""
    c = {'glutstein': (1, .20, .01), 'lavaperle': (1, .16, .01), 'golemkern': (.10, .62, 1), 'stein': None}[kind]
    m = tri('fels', (.055, .045, .042) if kind in ('glutstein', 'lavaperle') else (.24, .23, .215), .4, 2.0, scale=4, rough=.9, bump=.9, bscale=6)
    if c:
        nt = m.node_tree
        p = nt.nodes[m['p']]
        a = nt.nodes.new('ShaderNodeAttribute')
        a.attribute_name = 'glut'
        p.inputs['Emission Color'].default_value = (*c, 1)
        k = nt.nodes.new('ShaderNodeMath')
        k.operation = 'MULTIPLY'
        k.inputs[1].default_value = 5.5 if kind != 'golemkern' else 3.2
        nt.links.new(a.outputs['Fac'], k.inputs[0])
        nt.links.new(k.outputs[0], p.inputs['Emission Strength'])
    q = rnd({'glutstein': 3, 'lavaperle': 5, 'golemkern': 8, 'stein': 11}[kind])
    C = [Vector(q.normal(0, 1, 3)).normalized() for _ in range(17 if kind != 'lavaperle' else 26)]
    run = kind == 'lavaperle'

    def f(a, d):
        w = d + Vector((fb(d.x, d.y, d.z, 2.4), fb(d.y, d.z, d.x, 2.4), 0)) * .10
        s = sorted((w - k).length for k in C)
        e = s[1] - s[0]
        cr = max(0, 1 - e / (.075 if c else .05))
        r = (1.0 if run else 1.0 + .22 * noise.noise(d * 1.1) - .30 * (s[0] - .35)) * (1 - .09 * min(1, cr * 1.4)) * (1 + (.015 if run else .04) * fb(d.x, d.y, d.z, 5))
        return d.x * 1.22 * r * (.9 if run else 1), d.y * (1.1 if run else .98) * r, d.z * 1.1 * r * (.95 if run else 1), min(1, cr * 1.5) if c else 0
    ob = [ball('fels', f, m, 260, 180, ('glut',))]
    if kind == 'golemkern':
        ob += [ball('kern', lambda a, d: (d.x * .40, d.y * .40, d.z * .24), mat('kern', [(.3, (.03, .30, .70)), (.7, (.25, .85, 1))], scale=3, rough=.1, bump=0, ao=0, Coat_Weight=1, Emission_Color=(.08, .6, 1, 1), Emission_Strength=1.6), 60, 40)]
        ob[-1].location = (0, .02, 1.02)
        ob.append(ring('fassung', .43, .075, stone('f', (.16, .155, .15)), (0, .02, 1.06)))
    group(ob, (0, 0, 0), (-8, 14, 6), 1.08)
    if c:
        bpy_light((.4, -.6, 2.4), 16, c)


def medal():
    g = gold()
    r = tri('band', (.30, .015, .02), .5, 1.5, scale=6, rough=.7, bump=.3, bscale=50)
    attr_mix(r, 'streif', (.80, .62, .26))
    ob = [solid(grid('band', lambda u, v, s=s: (s * (.12 + .42 * v) + (u - .5) * .50, .10 + 1.35 * v, .02 * s + .05 * math.sin(v * 4), (abs(u - .5) > .33) * (abs(u - .5) < .43) * 1.), 40, 40, r, attrs=('streif',)), .03) for s in (-1, 1)]
    ob.append(box('spange', (0, 1.46, .05), (1.55, .17, .14), g, .04))
    ob += [ring('oese', .13, .04, g, (0, .16, .08))]
    pts = []
    for i in range(32):
        a = i * TAU / 32
        pts.append(((.92 if i % 2 == 0 else .80) * math.cos(a), (.92 if i % 2 == 0 else .80) * math.sin(a) - .66))
    ob.append(prism('stern', pts, .12, g, .03))
    d = lathe('scheibe', [(.001, .10), (.60, .10), (.64, .17), (.72, .17), (.74, .05)], g, 72, 0)
    d.rotation_euler, d.location = (PI / 2, 0, 0), (0, -.66, .03)
    ob.append(d)
    e = tri('email', (.012, .035, .20), rough=.12, bump=.02, Coat_Weight=1)
    s = lathe('email', [(.001, .115), (.60, .115)], e, 60, 0)
    s.rotation_euler, s.location = (PI / 2, 0, 0), (0, -.66, .03)
    ob.append(s)
    z = [((.44 if i % 2 == 0 else .18) * math.sin(i * PI / 5), (.44 if i % 2 == 0 else .18) * math.cos(i * PI / 5)) for i in range(9, -1, -1)]
    k = prism('sternchen', z, .10, g, .025)
    k.location = (0, -.66, .19)
    ob.append(k)
    group(ob, (0, .02, 0), (-8, 16, -4), .98)


def vial(kind):
    """Glasröhrchen mit Essenz"""
    c = {'phiole_blut': (.42, .003, .006), 'phiole_geist': (.10, .62, .58), 'phiole_frost': (.12, .45, .95), 'phiole_licht': (.95, .72, .22), 'phiole_gift': (.22, .55, .03)}[kind]
    gl = {'phiole_blut': .10, 'phiole_geist': 1.0, 'phiole_frost': .5, 'phiole_licht': 1.6, 'phiole_gift': .3}[kind]
    liq = mat('essenz', [(.36, tuple(x * .45 for x in c)), (.5, c), (.64, tuple(min(1, x * 1.6 + .10) for x in c))], scale=2.2, distort=2.5, rough=.1, bump=0, ao=0, Coat_Weight=1, Emission_Color=(*c, 1), Emission_Strength=gl)
    glass = mat('glas', [(0, (.88, .95, .95)), (1, (.92, .98, .98))], rough=.03, bump=0, ao=0, Transmission_Weight=1, IOR=1.3)
    P = [(.001, -1.15), (.30, -1.12), (.52, -.95), (.58, -.70), (.56, .10), (.44, .40), (.27, .55), (.25, .80)]
    ob = [lathe('essenz', [(max(.001, r - .05), y + .02) for r, y in P[:5]] + [(.505, .14), (.001, .15)], liq, 64), lathe('glas', P + [(max(.001, r - .04), y + .03) for r, y in reversed(P)], glass, 64), lathe('lippe', [(.23, .74), (.33, .75), (.36, .81), (.33, .87), (.23, .88)], glass, 48)]
    ob.append(lathe('kork', [(.001, .66), (.20, .68), (.22, .86), (.25, .92), (.25, 1.16), (.20, 1.20), (.001, 1.20)], tri('kork', (.50, .30, .15), scale=9, rough=.9, bump=.6), 40))
    g = steel('fass', .35)
    for y, r in ((-.86, .575), (.12, .585)):
        ob.append(lathe('reif', [(r - .02, y - .06), (r + .03, y - .05), (r + .03, y + .05), (r - .02, y + .06)], g, 64, 0))
    ob += [tube('steg', [(.61 * math.cos(a), -.86, .61 * math.sin(a)), (.61 * math.cos(a), .12, .61 * math.sin(a))], .03, g) for a in (.55, 2.6, 4.7)]
    ob.append(tube('schnur', [(.27 * math.cos(t), .58 + .012 * t, .27 * math.sin(t)) for t in np.linspace(0, TAU * 3, 60)], .032, TWINE()))
    q = rnd(1)
    b = mat('blase', [(0, tuple(min(1, x + .35) for x in c)), (1, tuple(min(1, x + .45) for x in c))], rough=.1, bump=0, ao=0, Emission_Color=(*c, 1), Emission_Strength=gl + .3)
    for i in range(9):
        a = q.uniform(.3, 2.8)
        s = q.uniform(.025, .055)
        ob.append(egg((.53 * math.cos(a), q.uniform(-.75, .0), .53 * math.sin(a)), (s, s, s), b, n=12))
    group(ob, (0, -.04, 0), (12, 0, -16), 1.12)


def sac():
    """Drüse: prall, geädert"""
    m = tri('druese', (.46, .10, .16), .45, 1.7, scale=2, rough=.16, bump=.12, Coat_Weight=.9, Subsurface_Weight=.2)
    attr_mix(m, 'ader', (.22, .02, .16))
    ob = []
    for p, r in (((-.08, -.12, 0), .92), ((.74, -.66, .25), .46), ((-.62, .58, -.1), .44)):
        def f(a, d, r=r):
            n = abs(noise.noise(d * 2.6 + Vector((r * 9, 0, 0))))
            v = max(0, 1 - n / .055)
            k = r * (1 + .05 * noise.noise(d * 1.6) + .03 * v)
            return d.x * k, d.y * k, d.z * k, v * .85
        o = ball('sack', f, m, 130, 80, ('ader',))
        o.location = p
        ob.append(o)
    t = tri('strang', (.36, .10, .12), rough=.35, bump=.3)
    ob += [tube('strang', [(.0, .7, .1), (.10, 1.05, 0), (-.05, 1.32, 0), (.18, 1.52, 0)], [.24, .13, .11, .07], t), tube('st', [(-.6, .6, .1), (-.3, .95, 0), (.05, 1.1, 0)], [.16, .10, .08], t)]
    group(ob, (0, -.05, 0), (0, 0, -6), .98)


# ---------------------------------------------------------------- Kleinkram
def mushroom():
    c = tri('hut', (.55, .025, .012), .6, 1.4, scale=2.5, rough=.28, bump=.12, Coat_Weight=.5)
    w = tri('stiel', (.80, .72, .56), .7, 1.15, scale=4, stretch=(4, .8, 4), rough=.75, bump=.35)
    ob = []

    def one(s, seed):
        o = [lathe('hut', [(.001, 1.05), (.35, 1.0), (.75, .80), (1.02, .45), (1.10, .18), (1.05, .08), (.92, .10)], c), lathe('lam', [(1.0, .10), (.5, .18), (.18, .22)], tri('lamellen', (.72, .60, .42), rough=.9, bump=.9, stretch=(9, 1, 9)), 96, 0),
             lathe('stiel', [(.20, .22), (.20, -.35), (.26, -.85), (.36, -1.10), (.24, -1.24), (.001, -1.26)], w), lathe('kragen', [(.20, -.02), (.34, -.16), (.40, -.30), (.36, -.29), (.21, -.10)], w)]
        q = rnd(seed)
        for i in range(24):
            t, a = q.uniform(.04, .92), i * 2.39996
            r, y = [np.interp(t, [0, .3, .62, .85, 1], v) for v in ((0, .55, .90, 1.05, 1.10), (1.05, .92, .64, .36, .18))]
            n = Vector((math.cos(a) * (.3 + t), 1.05 - t, math.sin(a) * (.3 + t))).normalized()
            k = egg((r * math.cos(a), y, r * math.sin(a)), (.10 * q.uniform(.6, 1.2), .04, .10 * q.uniform(.6, 1.2)), w, tuple(n.to_track_quat('Y', 'Z').to_euler()), 14)
            o.append(k)
        return group(o, (0, 0, 0), (0, 0, 0), s)
    a, b = one(1.0, 2), one(.52, 5)
    b.location, b.rotation_euler = (.92, -.62, .45), (0, 0, -.22)
    group([a, b], (-.20, .08, 0), (12, 0, 5), 1.02)


def moss():
    e = stone('fels', (.16, .14, .12))
    ob = [ball('stein', lambda a, d: ((lambda r: (d.x * 1.15 * r, d.y * .55 * r - .55, d.z * .95 * r))(1 + .14 * noise.noise(d * 2))), e, 90, 60)]
    m = ball('moos', lambda a, d: ((lambda r: (d.x * 1.10 * r, max(-.1, d.y) * .82 * r - .42, d.z * .95 * r))(1 + .22 * noise.noise(d * 2.2) + .06 * noise.noise(d * 6))), tri('moos', (.06, .13, .02), rough=1), 90, 60)
    ob += [m, fur(m, 16000, .13, (.045, .10, .012), (.36, .50, .10), -.4, 4, lambda c: c.y > -.45)]
    st = tri('sporn', (.40, .20, .07), rough=.6)
    q = rnd(2)
    for i in range(15):
        a, r = q.random() * TAU, .7 * math.sqrt(q.random())
        x, z, h = r * math.cos(a), r * math.sin(a), q.uniform(.75, 1.15)
        ob += [tube('sp', [(x, .1, z), (x * 1.1, h * .7, z), (x * 1.2 + .04, h, z)], .014, st, 5), egg((x * 1.2 + .05, h + .04, z), (.035, .07, .035), st, (0, 0, -.4), 10)]
    group(ob, (0, .02, 0), (18, 0, 0), 1.14)


def sling():
    w = wood('gabel', (1.25, 1.1, .95))
    ob = [tube('g1', [(0, -1.55, 0), (0, -.7, 0), (.02, -.10, 0), (.40, .45, 0), (.66, 1.12, 0)], [.17, .15, .16, .13, .12], w), tube('g2', [(0, -.35, 0), (-.05, .0, 0), (-.42, .50, 0), (-.66, 1.12, 0)], [.13, .15, .125, .12], w)]
    b = hide_dark('band')
    for s in (-1, 1):
        ob.append(tube('band', [(s * .66, .98, .08), (s * .52, .55, .40), (s * .22, .20, .62)], .05, b))
        ob.append(tube('w', [(s * .65 + .135 * math.cos(t), .90 + .016 * t, .135 * math.sin(t)) for t in np.linspace(0, TAU * 3, 50)], .032, TWINE()))
    ob.append(solid(grid('tasche', lambda u, v: ((u - .5) * .56, .18 + (v - .5) * .34 * math.sin(PI * (.2 + .6 * u)), .64 + .10 * math.sin(PI * u)), 24, 14, b), .04))
    ob.append(egg((0, .20, .84), (.17, .165, .16), stone('kiesel', (.30, .29, .27)), n=30))
    ob += [tube('wickel', [(.17 * math.cos(t), -1.30 + .0125 * t, .17 * math.sin(t)) for t in np.linspace(0, TAU * 9, 150)], .038, hide('w'))]
    group(ob, (0, .10, 0), (0, 14, -10), 1.0)


def bowstring():
    m = TWINE()
    ob = [tube('sehne', [((.92 + .05 * math.sin(a * .7)) * math.cos(a), (.92 + .05 * math.cos(a * .9)) * math.sin(a), -.1 + .020 * a) for a in np.linspace(0, TAU * 5.3, 170)], .042, m)]
    for a in (.8, 2.9, 5.0):
        c = (.93 * math.cos(a), .93 * math.sin(a), .20)
        ob.append(group([tube('w', [(.20 * math.cos(t), .035 * (t / TAU - 2), .24 * math.sin(t) - .02) for t in np.linspace(0, TAU * 4, 80)], .034, hide_dark('l'))], c, (0, 0, math.degrees(a)), 1))
    ob += [tube('ende', [(.90, -.2, .3), (1.15, -.70, .2), (1.32, -1.15, .1)], .042, m), ring('schlaufe', .13, .042, m, (1.36, -1.30, .1))]
    group(ob, (-.12, .08, 0), (-16, 12, 0), 1.08)


def arrowhead():
    st = steel('spitze', .25)
    w = wood('schaft', (1.2, 1.1, .95))
    ob = [prism('spitze', [(0, 1.60), (-.42, .55), (-.40, .20), (-.14, .42), (-.12, -.02), (.12, -.02), (.14, .42), (.40, .20), (.42, .55)], .07, st, .03), tube('grat', [(0, 1.50, .03), (0, .3, .06), (0, -.15, 0)], [.02, .09, .10], st), tube('schaft', [(0, -.05, 0), (0, -.95, 0)], .08, w)]
    ob.append(tube('w', [(.105 * math.cos(a), -.32 + .014 * a, .105 * math.sin(a)) for a in np.linspace(0, 24, 90)], .03, TWINE()))
    fm = mat('feder', [(.35, (.30, .05, .02)), (.5, (.62, .13, .04)), (.66, (.85, .40, .16))], scale=2.4, stretch=(1.2, 5, 1), rough=.75, bump=.4)
    for s, L in ((-1, 1.25), (1, 1.1)):
        ob += K.feather((s * .08, -.28, .10), -PI / 2 + s * .55, L, fm, .20, .10 * s)
    group(ob, (.02, .06, 0), (0, 16, -28), 1.0)


def blade_shard():
    """Klinge aus Chitin oder Sensensplitter"""
    m = steel('klinge', .30)
    O = [(-.98, -.95), (-.55, -.60), (-.05, -.02), (.42, .62), (.72, 1.38), (.10, .92), (-.48, .30), (-.88, -.30)]
    ob = [prism('klinge', [(x, y) for x, y in O], .16, m, .07)]
    ob.append(tube('grat', [(-.90, -.62, .08), (-.40, .10, .10), (.15, .75, .09), (.62, 1.22, .06)], .035, steel('g', .55)))
    ob += [prism('splitter', p, .12, m, .03) for p in ([(.42, -.72), (.92, -.42), (.74, -.10)], [(-.12, -1.18), (.22, -1.02), (.05, -.72)])]
    group(ob, (.05, .02, 0), (-14, 22, 0), 1.08)


def kelp():
    m = green('tang', (.085, .16, .028), (.26, .34, .08), rough=.22, Coat_Weight=.8)
    ob = []
    for i, (x, a, L, z) in enumerate(((-.12, .42, 2.5, -.1), (.10, -.40, 2.5, -.05), (0, .05, 2.8, .08), (-.05, .75, 1.7, .12), (.05, -.72, 1.8, .16))):
        def f(u, v, x=x, a=a, L=L, z=z, i=i):
            t = 2 * u - 1
            b = PI / 2 + a * (1.3 - .5 * v) + .28 * math.sin(v * 6 + i)
            w = .19 * math.sin(PI * min(1, .08 + .92 * v ** .8)) ** .6 * (1 + .12 * math.sin(v * 40 + 3 * (t > 0)))
            cx, cy = x + L * v * math.cos(PI / 2 + a) + .16 * math.sin(v * 6 + i), -1.35 + L * v * math.sin(PI / 2 + a)
            return cx + t * w * math.sin(b), cy - t * w * math.cos(b), z + .09 * math.sin(v * 30 + 2 * t) * abs(t) + .1 * math.sin(v * 5 + i), math.exp(-(t / .12) ** 2) * .8
        ob.append(solid(grid('tang', f, 21, 130, m, attrs=('ader',)), .025))
        for k in range(4):
            v = .28 + k * .17
            ob.append(egg((x + L * v * math.cos(PI / 2 + a) + .16 * math.sin(v * 6 + i) + .17 * (1 if k % 2 else -1), -1.35 + L * v * math.sin(PI / 2 + a), z + .08), (.07, .09, .07), m, n=14))
    ob.append(egg((0, -1.38, 0), (.24, .14, .2), tri('haft', (.14, .12, .04), rough=.7, bump=.8), n=24))
    group(ob, (0, .0, 0), (0, 0, 0), .98)


def fire():
    """Lodernde Flammen über glühenden Scheiten"""
    m = tri('kohle', (.05, .025, .015), .4, 3, scale=4, stretch=(5, 1, 5), rough=.9, bump=.9)
    ob = []
    for p, r, L in (((-.05, -1.10, .35), 72, 1.7), ((.05, -1.05, .10), -68, 1.7), ((0, -1.18, .62), 92, 1.5)):
        o = lathe('scheit', [(.001, -L / 2), (.17, -L / 2), (.20, -L / 2 + .06), (.19, 0), (.18, L / 2 - .05), (.15, L / 2), (.001, L / 2)], m, 24)
        o.location, o.rotation_euler = p, (0, 0, math.radians(r))
        ob.append(o)
    ob += N.flame((0, -1.08, .1), 2.35, .66, .4, 6)
    group(ob, (0, .05, 0), (0, 0, 0), .98)
    bpy_light((0, -.6, 1.8), 40, (1, .42, .1))


def drop():
    m = mat('wasser', [(.3, (.01, .12, .42)), (.55, (.04, .34, .78)), (.78, (.22, .62, .95))], scale=1.2, rough=.04, bump=0, ao=0, Coat_Weight=1, Coat_Roughness=.02, Transmission_Weight=.35, IOR=1.33, Emission_Color=(.04, .36, .85, 1), Emission_Strength=.18)
    P = spline([(.001, 1.45), (.10, 1.12), (.32, .62), (.62, .10), (.86, -.42), (.82, -.92), (.46, -1.26), (.001, -1.36)])
    o = lathe('tropfen', [(max(.001, float(P(v)[0])), float(P(v)[1])) for v in np.linspace(0, 1, 60)], m, 96)
    group([o, egg((.95, -1.05, .2), (.16, .20, .16), m, n=40)], (-.04, -.02, 0), (0, 0, -10), 1.0)


TROPHAEEN = {
    'feuer': fire, 'tropfen': drop,
    'hauer': lambda: tusk('hauer'), 'fangzahn': lambda: tusk('fangzahn'), 'horn': lambda: horns('horn'), 'daemonenhorn': lambda: horns('daemonenhorn'), 'kriegshorn': lambda: horns('kriegshorn'),
    'kralle': claw, 'stachel': lambda: sting('stachel'), 'skorpionstachel': lambda: sting('skorpion'), 'knochen': lambda: bone('knochen'), 'knochenpfeil': lambda: bone('knochenpfeil'),
    'fell': pelt, 'fuchsschwanz': tail, 'hasenpfote': foot, 'rattenschwanz': rattail, 'huf': hoof, 'feder': plume, 'fledermausfluegel': batwing, 'tuchfetzen': rag, 'binde': bandage, 'seide': silk,
    'seil': rope, 'ranke': vine, 'einhornhaar': hair, **{k: (lambda k=k: slime(k)) for k in ('schleim', 'moorschlamm')}, **{k: (lambda k=k: shell(k)) for k in ('chitin', 'zeckenpanzer')},
    **{k: (lambda k=k: scale_plate(k)) for k in ('drachenschuppe', 'salamanderschuppe')}, 'panzersplitter': shard, **{k: (lambda k=k: ember(k)) for k in ('glutstein', 'lavaperle', 'golemkern', 'stein')},
    'abzeichen': medal, **{k: (lambda k=k: vial(k)) for k in ('phiole_blut', 'phiole_geist', 'phiole_frost', 'phiole_licht', 'phiole_gift')}, 'druese': sac,
    'pilz': mushroom, 'moos': moss, 'schleuder': sling, 'bogensehne': bowstring, 'pfeilspitze': arrowhead, 'klingensplitter': blade_shard, 'seetang': kelp,
}
