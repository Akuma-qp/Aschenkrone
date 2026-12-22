# Modelle für Essen, Pflanzen, Blumen, Fische und Gartengeräte (Hilfen kommen aus render.py)
import math, sys
import numpy as np
from mathutils import Vector, noise

R = sys.modules['__main__'] if hasattr(sys.modules['__main__'], 'crossed') else __import__('render')
for k in ('mat', 'attr_mix', 'steel', 'wood', 'leather', 'BRASS', 'TWINE', 'obj', 'grid', 'lathe', 'smooth_mod', 'tube', 'box', 'group', 'fb', 'ring', 'TAU'):
    globals()[k] = getattr(R, k)
PI = math.pi
rnd = np.random.default_rng


# ---------------------------------------------------------------- Hilfen
def tri(name, c, lo=.4, hi=1.6, **kw):
    """Material mit dunkler, mittlerer und heller Stufe derselben Farbe"""
    return mat(name, [(.3, tuple(x * lo for x in c)), (.52, c), (.76, tuple(min(1, x * hi) for x in c))], **{'scale': 3, 'rough': .5, 'bump': .25, 'bscale': 12, **kw})


def green(name='gruen', c=(.075, .22, .028), vein=(.36, .52, .18), **kw):
    m = tri(name, c, **{'scale': 3.5, 'rough': .45, 'bump': .35, 'Coat_Weight': .2, **kw})
    attr_mix(m, 'ader', vein)
    return m


def solid(o, t=.03):
    o.modifiers.new('d', 'SOLIDIFY').thickness = t
    return o


def ball(name, f, m, nu=120, nv=80, attrs=()):
    """Verformte Kugel; f bekommt Winkel a und Richtung d"""
    def g(u, v):
        a, b = -u * TAU, (v - .5) * PI          # Flächen zeigen nach außen (wichtig für Fell)
        return f(a, Vector((math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b))))
    return grid(name, g, nu, nv, m, wrapu=True, attrs=attrs)


def spline(P):
    """Glatte Linie durch Punkte (Catmull-Rom), Aufruf mit 0..1"""
    P = [np.array(p, float) for p in P]

    def f(v):
        k = min(len(P) - 1.0001, max(0, v * (len(P) - 1)))
        i, t = int(k), k % 1
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        return .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
    return f


def egg(p, s, m, rot=(0, 0, 0), n=20):
    o = ball('korn', lambda a, d: (d.x * s[0], d.y * s[1], d.z * s[2]), m, n, max(8, n // 2))
    o.location, o.rotation_euler = p, rot
    return o


def leaf(p, ang, L, W, m, rise=.3, droop=.3, wave=0., veins=7, shape=.8, fold=.15, teeth=0., nu=31, nv=60):
    def f(u, v):
        t = 2 * u - 1
        w = W * max(0, math.sin(PI * min(1, v ** shape))) ** .75
        w *= 1 + teeth * (((v * veins * 2.2) % 1) - .5)
        x, y = L * v, t * w
        z = rise * math.sin(v * PI * .6) - droop * v * v + fold * abs(t) * w / W + wave * t * t * math.sin(v * 21 + (1.7 if t > 0 else 0))
        k = ((v * veins - abs(t) * .7) % 1) - .5
        a = min(1, .9 * math.exp(-(y / (.03 + .02 * (1 - v))) ** 2) + .45 * math.exp(-(k / .11) ** 2) * (1 - .6 * abs(t)))
        c, s = math.cos(ang), math.sin(ang)
        return p[0] + x * c - y * s, p[1] + x * s + y * c, p[2] + z - .02 * a, a
    return solid(grid('blatt', f, nu, nv, m, attrs=('ader',)), .018)


def calyx(y0, n, L, W, m, drop=.5, up=.05, twist=0.):
    """Kelchblätter, die oben auf einer Frucht liegen"""
    out = []
    for i in range(n):
        a = i * TAU / n + .3

        def f(u, v, a=a):
            t, r = 2 * u - 1, v * L
            w = W * math.sin(PI * min(1, .12 + v * .88)) ** .8
            y = y0 + up * math.sin(v * PI) - drop * r * r + .16 * max(0, v - .75) * 2
            b = a + twist * v
            return r * math.cos(b) - t * w * math.sin(b), y, r * math.sin(b) + t * w * math.cos(b), math.exp(-(t / .2) ** 2) * .6
        out.append(solid(grid('kelch', f, 11, 26, m, attrs=('ader',)), .025))
    return out


def stem(pts, r, m=None):
    return tube('stiel', pts, r, m or tri('stiel', (.10, .20, .035), rough=.6))


# ---------------------------------------------------------------- Gemüse
def root(kind):
    """Karotte, Rübe, Rote Bete, Radieschen"""
    cfg = {'karotte': ((.80, .20, .015), 2.0, .40, (.10, .26, .04)), 'ruebe': ((.78, .68, .50), 1.5, .80, (.10, .27, .035)),
           'rbete': ((.17, .008, .035), 1.5, .84, (.07, .20, .03)), 'radies': ((.62, .012, .045), 1.55, .74, (.10, .28, .035))}[kind]
    c, L, W, gc = cfg
    m = tri(kind, c, .55, 1.35, scale=4, stretch=(1, 5, 1) if kind == 'karotte' else (1, 2.5, 1), rough=.42, bump=.3, bscale=7, Coat_Weight=.35)
    attr_mix(m, 'spitze', {'karotte': (.55, .13, .015), 'ruebe': (.42, .05, .22), 'rbete': (.24, .03, .05), 'radies': (.88, .80, .74)}[kind])
    attr_mix(m, 'rille', tuple(x * .35 for x in c))

    body = spline([(.001, .70), (.38, .74), (.70, .55), (.82, .2), (.75, -.17), (.50, -.48), (.22, -.70), (.09, -.92), (.045, -1.2), (.02, -1.45), (.002, -1.6)])

    def f(u, v):
        a = u * TAU
        if kind == 'karotte':
            r = W * (1 - v) ** .62 * min(1, (v / .06 + .12) ** .5)
            yy = .75 - v * L
        else:
            r, yy = body(v)
            r = max(.001, r) * W / .82
        g = noise.noise(Vector((math.cos(a) * 1.2, yy * 9, math.sin(a) * 1.2)))
        line = max(0, g - .28) * 1.6
        r *= 1 + .035 * noise.noise(Vector((math.cos(a), yy * 2.5, math.sin(a)))) - .06 * line
        bend = .10 * max(0, v - .5) ** 2 * 4
        nn = noise.noise(Vector((math.cos(a) * 3, 1, math.sin(a) * 3)))
        if kind == 'radies':
            sp = min(1, max(0, (-.42 - yy + .12 * nn) / .22))
        elif kind == 'ruebe':
            sp = min(1, max(0, (yy - .22 + .14 * nn) / .24))
        else:
            sp = max(0, .1 - v) * 6
        return r * math.cos(a) + bend, yy, r * math.sin(a), sp, min(1, line * (1.6 if kind == 'karotte' else .7))
    ob = [grid(kind, f, 110, 170, m, wrapu=True, attrs=('spitze', 'rille'))]
    g = green('kraut', gc, (.45, .03, .08) if kind == 'rbete' else (.42, .58, .22))
    st = tri('st', (.40, .015, .06) if kind == 'rbete' else (.20, .36, .07), rough=.5)
    q = rnd(4)
    if kind == 'karotte':
        for i in range(8):
            a = PI / 2 + (i - 3.5) * .21
            H = .85 + .2 * q.random()
            z = .16 * math.sin(i * 2.4)
            P = [(.05 * math.cos(a) * t * 3, .7 + H * t * math.sin(a) ** .5, z * t) if 0 else (H * t * math.cos(a) * (1 + .3 * t), .7 + H * t * math.sin(a), z * (.4 + t)) for t in (0, .33, .66, 1)]
            ob.append(tube('st', P, [.036, .028, .02, .01], st))
            for k in range(5, 17):
                t = k / 16
                for s in (-1, 1):
                    b = a + s * .85
                    ln = .20 * (1.25 - t) + .06
                    x, y = H * t * math.cos(a) * (1 + .3 * t), .7 + H * t * math.sin(a)
                    ob.append(leaf((x, y, z * (.4 + t)), b, ln, .032, g, .05, .08 * q.random(), nu=5, nv=9))
        group(ob, (-.16, -.24, 0), (12, 12, -38), .90)
    else:
        for i, (a, L2) in enumerate(((.62, .95), (-.60, .9), (.18, 1.1), (-.2, 1.0))):
            b = PI / 2 + a
            z = (.12, .1, -.12, .16)[i]
            e = (.36 * math.cos(b), .68 + .36 * math.sin(b), z)
            ob.append(tube('st', [(0, .62, 0), (.15 * math.cos(b), .68 + .15 * math.sin(b), z * .6), e, (e[0] + .5 * math.cos(b), e[1] + .5 * math.sin(b), z + .1)], [.06, .05, .042, .02], st))
            ob.append(leaf(e, b + a * .15, L2 * .8, .24, g, .3, .35, .035, 6, .75))
        group(ob, (.02, -.28, 0), (8, 8, -16), .86)


def onion():
    m = mat('zwiebel', [(.3, (.34, .12, .025)), (.5, (.66, .30, .07)), (.76, (.86, .52, .19))], scale=2.2, stretch=(5, .5, 5), rough=.35, bump=.3, bscale=6, Coat_Weight=.4)
    attr_mix(m, 'rand', (.26, .085, .02))
    body = spline([(.001, -.82), (.30, -.80), (.74, -.58), (.98, -.18), (.96, .20), (.70, .52), (.34, .74), (.15, .95), (.10, 1.18), (.13, 1.42)])

    def f(u, v):
        a, t = u * TAU, v
        r, y = body(v)
        w = .5 + .5 * math.sin(a * 11 + .5 * math.sin(y * 3))
        r *= 1 + .012 * math.sin(a * 11 + y) + .02 * noise.noise(Vector((math.cos(a) * 2, y, math.sin(a) * 2))) + (.16 * math.sin(a * 5 + y * 6) if t > .85 else 0)
        return r * math.cos(a) + .1 * max(0, t - .7) * 3, y, r * math.sin(a), w ** 14 * .8
    ob = [grid('zwiebel', f, 160, 120, m, wrapu=True, attrs=('rand',))]
    q, rm = rnd(2), tri('wurzel', (.55, .42, .24), rough=.9)
    for i in range(26):
        a, r = q.random() * TAU, .05 + .12 * q.random()
        x, z = r * math.cos(a), r * math.sin(a)
        ob.append(tube('w', [(x, -.80, z), (x * 1.6, -.95, z * 1.6), (x * 2.2 + .05 * q.normal(), -1.05 - .1 * q.random(), z * 2.2)], .013, rm, 6))
    group(ob, (0, -.12, 0), (14, 0, -14), 1.12)


def garlic():
    m = mat('knoblauch', [(.3, (.56, .48, .42)), (.52, (.84, .80, .72)), (.76, (.95, .93, .88))], scale=2.5, stretch=(4, .6, 4), rough=.5, bump=.25)
    attr_mix(m, 'lila', (.42, .22, .34))
    body = spline([(.001, -.74), (.40, -.72), (.80, -.48), (.97, -.12), (.86, .20), (.54, .44), (.26, .62), (.14, .86), (.11, 1.12), (.12, 1.36)])

    def f(u, v):
        a, t = u * TAU, v
        lob = abs(math.cos(a * 3.5 + .3)) ** .55
        r, y = body(v)
        k = max(0, (t - .55) / .45)
        r *= 1 - .20 * (1 - lob) * max(0, 1 - k * 1.3)
        l = .5 + .5 * math.sin(a * 21 + noise.noise(Vector((math.cos(a), y, math.sin(a)))) * 2)
        return r * math.cos(a) + .12 * k * k, y, r * math.sin(a), l ** 10 * .55 + .35 * (1 - lob) ** 2
    ob = [grid('knolle', f, 200, 120, m, wrapu=True, attrs=('lila',))]
    ob.append(lathe('boden', [(.001, -.84), (.2, -.82), (.26, -.74), (.2, -.66)], tri('b', (.45, .33, .18), rough=.9, bump=.8)))
    group(ob, (0, -.12, 0), (12, 0, 12), 1.14)


def pumpkin():
    m = tri('kuerbis', (.72, .185, .012), .5, 1.35, scale=3, stretch=(1, .6, 1), rough=.42, bump=.35, bscale=14, Coat_Weight=.3)
    attr_mix(m, 'furche', (.30, .06, .006))

    def f(a, d):
        lob = abs(math.cos(a * 5.5 + .2)) ** .5
        c = math.hypot(d.x, d.z)
        r = 1.28 * (1 - .13 * (1 - lob) * c) * (1 + .02 * fb(d.x, d.y, d.z, 2))
        y = d.y * 1.0 - .30 * math.copysign(math.exp(-(c / .36) ** 2), d.y)
        return d.x * r, y * (1 + .03 * lob), d.z * r, (1 - lob) ** 2 * .85
    ob = [ball('kuerbis', f, m, 264, 100, ('furche',))]
    sm = tri('stiel', (.20, .20, .07), .35, 1.8, scale=5, stretch=(5, .7, 5), rough=.8, bump=.8)

    def s(u, v):
        a, r = u * TAU, (.30 - .17 * min(1, v * 2.2) + .05 * max(0, v - .8) * 5)
        r *= 1 + .16 * abs(math.sin(a * 2.5 + v))
        return r * math.cos(a) + .3 * v * v, .56 + .72 * v, r * math.sin(a)
    ob.append(grid('stiel', s, 60, 30, sm, wrapu=True))
    ob.append(lathe('kappe', [(.12, 1.255), (.001, 1.27)], sm, 24, 0))
    ob[-1].location = (.27, 0, 0)
    group(ob, (0, -.22, 0), (24, 0, -6), 1.06)


def tomato():
    m = tri('tomate', (.66, .018, .010), .6, 1.25, scale=1.6, rough=.16, bump=.04, Coat_Weight=.8, Coat_Roughness=.08)

    def f(a, d):
        c = math.hypot(d.x, d.z)
        r = 1.2 * (1 + .03 * math.cos(a * 5) * c + .015 * fb(d.x, d.y, d.z, 1.3))
        return d.x * r, d.y * 1.0 - .24 * math.copysign(math.exp(-(c / .3) ** 2), d.y) * (d.y > 0), d.z * r
    g = green('kelch', (.07, .20, .025))
    ob = [ball('t', f, m)] + calyx(.80, 6, .78, .13, g, .22, .12, .4)
    ob.append(stem([(0, .75, 0), (.02, .98, 0), (.1, 1.18, .05), (.26, 1.34, .08)], [.07, .055, .06, .085]))
    group(ob, (0, -.12, 0), (30, 0, -10), 1.05)


def paprika():
    m = tri('paprika', (.78, .10, .008), .6, 1.3, scale=1.4, rough=.17, bump=.05, Coat_Weight=.8, Coat_Roughness=.08)

    def f(a, d):
        c = math.hypot(d.x, d.z)
        t = (d.y + 1) / 2
        r = (.78 + .30 * t ** .8) * (1 + .13 * abs(math.cos(a * 2 + .3)) - .06)
        y = d.y * 1.15 - .30 * math.copysign(math.exp(-(c / .38) ** 2), d.y)
        return d.x * r, y * (1 + .05 * math.cos(a * 4 + .6) * c), d.z * r
    g = green('kelch', (.08, .22, .03))
    ob = [ball('p', f, m, 160, 90)] + calyx(.84, 5, .42, .19, g, .3, .10)
    ob.append(stem([(0, .8, 0), (0, 1.05, 0), (.06, 1.25, .02), (.2, 1.42, .05)], [.11, .085, .08, .11]))
    group(ob, (0, -.12, 0), (20, 0, -16), 1.02)


def strawberry():
    m = tri('erdbeere', (.64, .010, .014), .55, 1.35, scale=2, rough=.2, bump=.1, Coat_Weight=.7, Coat_Roughness=.1)
    prof = lambda t: 1.02 * math.sin(PI * min(1, .06 + t * .94)) ** .62 * (1 - .42 * t ** 1.6)       # t: 0 oben, 1 Spitze
    q = []
    for i in range(12):
        t = .07 + i * .075
        n = max(3, round(prof(t) * 15))
        q += [(t, (k + .5 * (i % 2)) * TAU / n) for k in range(n)]
    Q = np.array([(prof(t) * math.cos(a), .85 - 2.1 * t, prof(t) * math.sin(a)) for t, a in q])

    def f(u, v):
        a, r = u * TAU, prof(v)
        p = np.array((r * math.cos(a), .85 - 2.1 * v, r * math.sin(a)))
        d = np.sqrt(((Q - p) ** 2).sum(1)).min()
        k = 1 - .085 * math.exp(-(d / .075) ** 2) / max(.3, r)
        return p[0] * k, p[1], p[2] * k
    ob = [grid('beere', f, 180, 150, m, wrapu=True)]
    sm = tri('kern', (.80, .50, .10), rough=.4)
    for (t, a), p in zip(q, Q):
        if p[2] > -.3:
            ob.append(egg(p * np.array((.965, 1, .965)), (.032, .058, .032), sm, n=10))
    g = green('kelch', (.08, .24, .025))
    ob += calyx(.88, 9, .85, .16, g, .38, .2, .25)
    ob.append(stem([(0, .85, 0), (0, 1.05, 0), (.08, 1.25, .03), (.22, 1.4, .05)], [.06, .05, .045, .06]))
    group(ob, (0, -.02, 0), (22, 0, -14), .98)


def cucumber():
    m = mat('gurke', [(.32, (.018, .070, .010)), (.52, (.055, .17, .022)), (.76, (.19, .33, .065))], scale=2.6, stretch=(5, .45, 5), rough=.35, bump=.25, Coat_Weight=.4)
    q = rnd(3)
    W = [(q.random() * TAU, q.uniform(.06, .94)) for _ in range(150)]

    def f(u, v):
        a, y = u * TAU, (v - .5) * 2.7
        r = .40 * max(0, 1 - abs(2 * v - 1) ** 5) ** .5 * (1 + .03 * math.cos(a * 5))
        for wa, wv in W:
            dv = (v - wv) * 2.7
            if abs(dv) < .1:
                da = (a - wa + PI) % TAU - PI
                r += .035 * math.exp(-((da * .4) ** 2 + dv * dv) / .0011)
        return r * math.cos(a) + .22 * math.cos(y * 1.0), y, r * math.sin(a)
    o = grid('gurke', f, 150, 260, m, wrapu=True)
    g = group([o, stem([(.05, 1.3, 0), (.0, 1.45, 0), (-.08, 1.55, 0)], [.07, .05, .06])], (-.22, .22, -.1), (0, 20, -48), .98)
    fl = mat('fleisch', [(.3, (.55, .66, .28)), (.6, (.78, .85, .50)), (.8, (.88, .92, .64))], scale=5, rough=.25, bump=.15, Coat_Weight=.5)
    attr_mix(fl, 'rand', (.045, .15, .02))
    attr_mix(fl, 'kern', (.88, .86, .60))
    for x, y, z, rx, ry in ((.15, -.88, .45, -20, 25), (.85, -.58, .25, -12, -18)):
        def s(u, v):
            a, r = u * TAU, .47 * v
            k = math.exp(-((r - .22) / .07) ** 2) * max(0, math.cos(a * 9)) ** 3
            return r * math.cos(a), r * math.sin(a), .05 + .012 * k - .05 * max(0, v - .97) * 33, max(0, min(1, (v - .90) * 14)), k
        o = grid('scheibe', s, 120, 50, fl, wrapu=True, attrs=('rand', 'kern'))
        b = R.turned(lathe('rand', [(.001, -.05), (.46, -.05), (.475, 0), (.468, .045)], m, 60)) if 0 else ring('rand', .45, .035, m)
        group([o, b], (x, y, z), (rx, ry, 0), .95)


def corn():
    m = tri('mais', (.86, .50, .035), .6, 1.25, scale=5, rough=.22, bump=.05, Coat_Weight=.6)
    attr_mix(m, 'fuge', (.32, .13, .01))
    N = 14

    def f(u, v):
        a, y = u * TAU, -1.05 + 2.35 * v
        r = .46 * min(1, (1 - v) / .30 + .05) ** .45
        row = y / .135
        cu, cv = abs(math.cos(a * N / 2)), abs(math.cos(row * PI))
        k = (max(0, 1 - (1 - cu) ** 2.5) * max(0, 1 - (1 - cv) ** 2.5))
        k = min(1, cu * 1.8) ** .6 * min(1, cv * 1.8) ** .6
        r *= .86 + .16 * k
        return r * math.cos(a), y, r * math.sin(a), max(0, 1 - k * 1.5)
    ob = [grid('kolben', f, 224, 260, m, wrapu=True, attrs=('fuge',))]
    h = green('huelle', (.17, .32, .05), (.45, .58, .22), stretch=(4, .7, 1), scale=3)
    for a, L, z, W in ((2.05, 1.9, .05, .36), (1.09, 1.9, .05, .36), (1.85, 1.5, .38, .30), (1.18, 1.35, .42, .28), (2.5, 1.35, -.1, .3), (.6, 1.3, -.1, .3)):
        ob.append(leaf((.32 * math.cos(a) * .8, -1.35, z * .4), a, L, W, h, .55 * (z > .2) + .1, .55 if z < .2 else .75, .03, 1, .62, .25))
    ob.append(stem([(0, -1.1, 0), (0, -1.4, 0), (.03, -1.62, 0)], [.24, .17, .15], tri('st', (.30, .42, .12))))
    group(ob, (.03, .10, 0), (6, 0, -26), .93)


def lettuce(kind):
    q = rnd(5)
    if kind == 'salat':
        g = green('salat', (.18, .42, .035), (.66, .78, .34), rough=.35, Subsurface_Weight=.1)
        ob = []
        for r, n, L, W, up in ((0, 9, 1.38, .52, .15), (.1, 8, 1.12, .46, .5), (.1, 7, .85, .38, .75), (.05, 5, .55, .28, .9)):
            for i in range(n):
                a = i * TAU / n + r * 5 + q.random() * .25
                ob.append(leaf((r * math.cos(a), r * math.sin(a), up * .35), a, L, W, g, up * .9, .35 * (1.2 - up), .09, 5, .95 + .35, .30, .06, nu=41, nv=70))
        group(ob, (0, .02, -.2), (-14, 6, 0), 1.05)
        return
    # Kohlkopf: Kugel mit Blattadern, außen lose Hüllblätter
    g = green('kohl', (.24, .42, .13), (.68, .78, .48), rough=.42)
    ob = []
    for i, (ax, ay, az) in enumerate(((0, 0, 0), (12, -34, 60), (-16, 38, -45), (30, 6, 170))):
        def f(u, v):
            a, b = (u - .5) * 3.5, (v - .42) * 2.6
            e = max(abs(2 * u - 1), abs(2 * v - 1)) ** 8
            r = 1.0 + .012 * i + .10 * e * (i > 0) + .035 * math.sin(a * 6 + b * 5) * abs(2 * u - 1)
            k = ((v * 6 - abs(a) * 1.0) % 1) - .5
            ad = min(1, .95 * math.exp(-(a / .055) ** 2) + .55 * math.exp(-(k / .09) ** 2) * (1 - .45 * abs(2 * u - 1)))
            r += .018 * ad
            return r * math.sin(a) * math.cos(b), r * math.sin(b), r * math.cos(a) * math.cos(b), ad
        o = solid(grid('kopf', f, 110, 90, g, attrs=('ader',)), .02)
        o.rotation_euler = [math.radians(x) for x in (ax, ay, az)]
        ob.append(o)
    for a, L in ((-.5, 1.2), (3.6, 1.2), (4.3, 1.1), (5.15, 1.1), (.25, 1.25), (2.9, 1.25)):
        ob.append(leaf((.55 * math.cos(a), .55 * math.sin(a) - .1, -.1), a, L * .85, .66, g, .1, -.35, .07, 6, 1.1, .35, nu=41))
    group(ob, (0, .06, 0), (0, 0, 8), .90)


def leek():
    m = mat('lauch', [(.3, (.70, .72, .52)), (.55, (.86, .88, .72)), (.76, (.94, .95, .86))], scale=3, stretch=(6, .4, 6), rough=.35, bump=.2, Coat_Weight=.3)
    attr_mix(m, 'gruen', (.17, .36, .06))
    ob = []
    for k, (x, z, r) in enumerate(((-.24, 0, 0), (.26, .12, .03))):
        def f(u, v):
            a, y = u * TAU, -1.35 + 1.75 * v
            w = .235 + .05 * math.exp(-(v / .06) ** 2) - .02 * v + .008 * math.sin(a * 14)
            w *= min(1, (v / .03 + .2)) ** .5
            return x + w * math.cos(a), y, z + w * math.sin(a), max(0, min(1, (v - .45) * 2.2))
        ob.append(grid('schaft', f, 80, 60, m, wrapu=True, attrs=('gruen',)))
        g = green('blatt', (.045, .165, .045), (.16, .33, .10), stretch=(1, 1, 1))
        for i, (a, L) in enumerate(((2.25, 1.35), (.95, 1.35), (1.95, 1.55), (1.2, 1.55), (1.6, 1.6))):
            ob.append(leaf((x, .22 - .04 * i, z + .06 * i - .05), a + (.12 if k == 0 else -.12), L, .17, g, .18, .15 + .1 * (i % 3), .0, 1, .45, .25))
        rm = tri('wurzel', (.62, .52, .34), rough=.9)
        q = rnd(k)
        for i in range(22):
            b, s = q.random() * TAU, .06 + .12 * q.random()
            ob.append(tube('w', [(x + s * math.cos(b), -1.33, z + s * math.sin(b)), (x + 1.4 * s * math.cos(b), -1.47, z + s * 1.4 * math.sin(b)), (x + 1.7 * s * math.cos(b) + .04 * q.normal(), -1.62, z)], .011, rm, 6))
    group(ob, (.0, -.02, 0), (0, 10, -32), .92)


def bundle_tie(y, r, d=1.0, n=4):
    t = TWINE()
    ob = [tube('schnur', [(r * math.cos(a), y + a * .009 - .1, d * r * math.sin(a)) for a in np.linspace(0, TAU * n, 24 * n)], .034, t)]
    for s in (-1, 1):
        ob.append(tube('schl', [(0, y, d * r + .03), (s * .16, y + .12, d * r + .1), (s * .30, y + .02, d * r + .08), (s * .14, y - .04, d * r + .07), (0, y, d * r + .05)], .028, t))
        ob.append(tube('ende', [(0, y, d * r + .04), (s * .1, y - .18, d * r + .08), (s * .17, y - .38, d * r + .02)], .028, t))
    return ob


def bunch(kind):
    """Spinat oder Heilkraut als Bündel mit Schnur"""
    ob, q = [], rnd(8)
    if kind == 'spinat':
        g = green('spinat', (.022, .13, .018), (.22, .42, .10), rough=.35)
        A = ((.78, 1.0), (-.78, 1.0), (.42, 1.3), (-.42, 1.3), (0, 1.45), (.24, 1.05), (-.22, 1.0), (.6, .8), (-.6, .8))
        for i, (a, L) in enumerate(A):
            b, z = PI / 2 + a, -.25 + .07 * i
            e = (.55 * math.cos(b), -.7 + .75 * math.sin(b), z)
            ob.append(stem([(-.14 * a, -1.4, z * .4), (0.05 * -a, -.75, z * .6), e], [.045, .04, .035]))
            ob.append(leaf(e, b, L * .85, .34, g, .25, .3, .05, 6, .72, .2))
        ob += bundle_tie(-.78, .2)
    else:
        g = green('kraut', (.10, .25, .055), (.45, .60, .30), rough=.55)
        st = tri('st', (.20, .24, .08))
        fl = tri('bl', (.80, .78, .60), .7, 1.2, rough=.6)
        for i, a in enumerate((.55, -.55, .28, -.28, 0)):
            b, z, H = PI / 2 + a, -.16 + .09 * i, 2.35 - abs(a) * .5
            P = lambda t: (H * t * math.cos(b) * (.3 + .7 * t) - .2 * a * (1 - t), -1.35 + H * t, z)
            ob.append(tube('st', [P(t) for t in (0, .3, .6, 1)], [.035, .03, .025, .012], st))
            for k in range(9):
                t = .40 + k * .068
                s = 1 if k % 2 else -1
                ob.append(leaf(P(t), b + s * (1.0 - .5 * (t - .4)) , .50 - .28 * (t - .4), .115, g, .12, .12, .012, 5, .85, .2, .10, 15, 28))
            if i % 2 == 0:
                p = P(1.0)
                for k in range(16):
                    ob.append(egg((p[0] + .09 * q.normal(), p[1] + .02 + .07 * q.normal(), z + .06 * q.normal()), (.05, .05, .05), fl, n=10))
        ob += bundle_tie(-.72, .17)
    group(ob, (0, .04, 0), (0, 0, -8), 1.0)


def berries():
    """Waldbeeren: rote und blaue Beeren am Zweig"""
    red = tri('rot', (.60, .008, .015), .6, 1.3, scale=2, rough=.12, bump=.02, Coat_Weight=1, Coat_Roughness=.05)
    blu = tri('blau', (.035, .045, .20), .5, 2.2, scale=4, rough=.42, bump=.12)
    dk = tri('kelch', (.02, .02, .06), rough=.8)
    st = tri('zweig', (.20, .11, .05), rough=.8, bump=.6)
    ob = []
    B = [(-.62, -.35, .1, .42, 0), (.0, -.62, .3, .46, 0), (.55, -.28, .15, .42, 0), (-.18, -.05, .42, .40, 1), (-.92, -.86, 0, .38, 1), (.62, -.98, .1, .40, 1), (-.45, -1.08, .2, .36, 0), (.95, .1, -.1, .34, 1)]
    for x, y, z, r, k in B:
        o = ball('b', lambda a, d: (r * d.x, r * (d.y * .96 + (.10 * math.exp(-((math.hypot(d.x, d.z)) / .2) ** 2) if d.y < 0 else 0)), r * d.z), blu if k else red, 48, 32)
        o.rotation_euler = (-.6, 0, .3 * x)
        o.location = (x, y, z)
        ob.append(o)
        for i in range(5 if k else 0):      # Krönchen der Blaubeere
            a = i * TAU / 5
            ob.append(egg((x + .11 * math.cos(a), y - .42 * r + .11 * math.sin(a) * .7, z + .90 * r), (.045, .045, .03), dk, n=8))
        ob.append(tube('st', [(x, y + .85 * r, z), (x * .6 + .02, y * .4 + .45, z * .6), (.05, .75, 0)], .026, st, 8))
    ob.append(tube('zweig', [(-.5, 1.2, 0), (0, .85, 0), (.4, .72, 0), (1.0, .8, -.05)], [.05, .07, .055, .035], st))
    g = green('blatt', (.06, .20, .025))
    for p, a, L in (((-.25, .98, .05), 2.75, 1.05), ((.25, .75, .1), 1.05, 1.05), ((.75, .74, 0), .15, .75), ((-.1, .86, .12), 1.95, .8)):
        ob.append(leaf(p, a, L, .32, g, .25, .3, .02, 8, .85, .2, .12))
    group(ob, (0, -.02, 0), (0, 0, 0), .90)


# ---------------------------------------------------------------- Getreide, Saat, Setzling
def wheat():
    st = mat('halm', [(.3, (.42, .25, .06)), (.55, (.74, .50, .16)), (.78, (.90, .70, .32))], scale=3, stretch=(8, .6, 8), rough=.55, bump=.25)
    gr = mat('korn', [(.3, (.48, .25, .05)), (.55, (.80, .50, .13)), (.78, (.95, .72, .30))], scale=4, rough=.45, bump=.2)
    ob = []
    A = [(-.55, -.12), (.55, -.1), (-.36, .02), (.36, .04), (-.18, .12), (.19, .14), (0, .22)]
    for i, (a, z) in enumerate(A):
        b, H = PI / 2 + a, 1.55
        P = lambda t: (-.32 * a * (1 - t) ** 2 + 1.35 * math.sin(-a) * t * t * -1 * -1, -1.45 + H * t, z)
        ob.append(tube('halm', [P(t) for t in (0, .35, .7, 1)], .032, st, 8))
        p0, p1 = Vector(P(.93)), Vector(P(1))
        d = (p1 - p0).normalized()
        n = Vector((-d.y, d.x, 0))
        for k in range(8):
            for s in (-1, 0, 1):
                c = p1 + d * (k * .125 + (.06 if s == 0 else 0)) + n * s * .085 * (1 - .045 * k)
                ang = math.atan2(d.y, d.x) - PI / 2 - s * .42
                ob.append(egg((c.x, c.y, z + (.07 if s == 0 else 0)), (.062, .125, .06), gr, (0, 0, ang), 12))
                if s or k == 7:
                    e = c + d * (.42) + n * s * .16
                    ob.append(tube('granne', [c, (c + e) / 2 + n * s * .02, e], [.011, .009, .003], st, 4))
    ob += bundle_tie(-.62, .27, .8)
    group(ob, (0, -.05, 0), (0, 0, 0), .93)


def seedbag():
    """Offener Leinenbeutel mit Körnern"""
    m = mat('leinen', [(.3, (.36, .26, .14)), (.52, (.62, .49, .30)), (.76, (.78, .66, .45))], scale=4, rough=.9, bump=.5, bscale=40)

    def f(u, v):
        a = u * TAU
        if v < .6:
            t = v / .6
            r, y = .98 * math.sin(PI * (.04 + .70 * t)) ** .6, -1.15 + 1.75 * t
        elif v < .8:
            t = (v - .6) / .2
            r, y = .87 + .16 * math.sin(t * PI / 2), .6 + .14 * math.sin(t * PI)
        else:
            t = (v - .8) / .2
            r, y = 1.03 + .03 * math.sin(t * PI), .6 - .32 * t
        fo = math.sin(a * 9 + math.sin(a * 2) * 2) * (.05 * max(0, 1 - abs(v - .5) * 1.6))
        r *= 1 + fo + .03 * fb(math.cos(a), y, math.sin(a), 1.4)
        return r * math.cos(a), y + .025 * math.sin(a * 5) * (v > .55), r * math.sin(a)
    ob = [solid(grid('beutel', f, 170, 110, m, wrapu=True), .035)]
    q = rnd(3)
    ks = [tri('k%d' % i, c, rough=.45) for i, c in enumerate(((.62, .40, .16), (.42, .22, .07), (.78, .60, .32)))]
    for i in range(260):
        a, r = q.random() * TAU, .84 * math.sqrt(q.random())
        ob.append(egg((r * math.cos(a), .52 + .26 * (1 - (r / .86) ** 2) + .03 * q.normal(), r * math.sin(a)), (.055, .09, .05), ks[i % 3], tuple(q.random(3) * PI), 8))
    for x, z in ((-.95, .95), (-.7, 1.15), (.95, .9), (1.15, .6), (-1.2, .7)):
        ob.append(egg((x, -1.08, z), (.06, .095, .055), ks[0], (1.3, .2, x * 3), 10))
    ob += [tube('band', [(.93 * math.cos(a) * (1 + .03 * math.sin(a * 9)), .18 + .02 * math.sin(a * 3), .93 * math.sin(a)) for a in np.linspace(0, TAU, 60)], .035, TWINE())]
    group(ob, (0, .02, 0), (36, 0, 0), .93)


def sapling(big):
    """Setzling mit Wurzelballen (Baum) oder Keimling im Erdhäufchen"""
    g = green('blatt', (.09, .28, .028), (.45, .62, .22))
    ob = []
    if big:
        ju = mat('jute', [(.3, (.22, .13, .055)), (.52, (.44, .29, .14)), (.76, (.60, .43, .23))], scale=5, rough=.95, bump=.8, bscale=30)

        def f(a, d):
            r = .72 * (1 + .05 * math.sin(a * 8 + d.y * 3) * max(0, d.y + .3) + .04 * fb(d.x, d.y, d.z, 2))
            return d.x * r * (1 - .55 * max(0, d.y) ** 2.2), d.y * .62 + .16 * max(0, d.y) ** 4, d.z * r * (1 - .55 * max(0, d.y) ** 2.2)
        b = ball('ballen', f, ju, 130, 80)
        b.location = (0, -.85, 0)
        ob += [b, tube('band', [(.33 * math.cos(a), -.27, .33 * math.sin(a)) for a in np.linspace(0, TAU * 2, 50)], .04, TWINE())]
        bk = tri('rinde', (.24, .14, .065), .4, 1.8, scale=4, stretch=(5, .8, 5), rough=.85, bump=.8)
        ob.append(tube('stamm', [(0, -.4, 0), (.05, .1, 0), (-.04, .6, 0), (.03, 1.25, 0)], [.085, .075, .055, .02], bk))
        for y, s, L in ((.15, 1, .6), (.38, -1, .62), (.62, 1, .5), (.85, -1, .42)):
            e = (s * L * .85, y + L * .75, .1 * s)
            ob.append(tube('ast', [(0, y, 0), (s * L * .4, y + L * .28, .04 * s), e], [.045, .034, .016], bk))
            for t, a in ((.45, .2), (.65, 1.5), (.8, .1), (1, .8), (.95, 1.7)):
                p = (e[0] * t, y + (e[1] - y) * t * (.75 + .25 * t), .1 * s + .04 * a)
                ob.append(leaf(p, a if s > 0 else PI - a, .46, .15, g, .1, .15, .015, 6, .85, .2, 0, 17, 26))
        for a in (.7, 1.57, 2.4):
            ob.append(leaf((.03, 1.2, .05), a, .45, .15, g, .1, .15, .015, 6, .85, .2, 0, 17, 26))
        group(ob, (0, .02, 0), (4, 0, 0), .96)
        return
    e = mat('erde', [(.3, (.035, .018, .009)), (.55, (.11, .060, .030)), (.78, (.20, .12, .065))], scale=6, rough=1, bump=1.0, bscale=12)

    def f(a, d):
        r = 1.15 * (1 + .10 * fb(d.x, d.y, d.z, 3))
        return d.x * r, max(-.05, d.y) * .62 * (1 + .14 * fb(d.x * 2, d.y, d.z * 2, 3)), d.z * r
    b = ball('erde', f, e, 150, 90)
    b.location = (0, -1.05, 0)
    q = rnd(5)
    ob = [b] + [egg((1.2 * math.cos(a) * r, -1.0, abs(1.1 * math.sin(a)) * r), (.09, .07, .08), e, (a, 0, 0), 10) for a, r in q.random((14, 2)) * (6, .35) + (0, .85)]
    s = tri('st', (.24, .42, .08), rough=.4, Coat_Weight=.4)
    ob.append(tube('st', [(0, -.6, 0), (.04, -.1, .05), (-.02, .35, 0), (0, .62, 0)], [.085, .075, .06, .05], s))
    ob += [leaf((0, .58, .02), .52, 1.15, .36, g, .25, .25, .02, 6, .8, .2), leaf((0, .58, .02), PI - .52, 1.15, .36, g, .25, .25, .02, 6, .8, .2),
           leaf((0, .60, .06), 1.3, .62, .16, g, .1, 0, 0, 5, .8, .3), leaf((0, .60, .08), 1.85, .55, .14, g, .1, 0, 0, 5, .8, .3)]
    group(ob, (0, .06, 0), (12, 0, 0), 1.08)


# ---------------------------------------------------------------- Blumen
def petal(a, r0, L, W, m, z0=0., lift=.2, curl=.4, shape=.8, notch=0., cup=.1, wave=0., rip=0.):
    def f(u, v):
        t = 2 * u - 1
        w = W * math.sin(PI * min(1, .10 + .90 * v ** shape)) ** .6
        l = L * v * (1 - notch * (math.exp(-(t / .35) ** 2)) * v ** 6 + rip * math.cos(t * 7.5) * v ** 8)
        x, y = r0 + l, t * w
        z = z0 + lift * math.sin(v * PI * .55) - curl * v * v + cup * t * t * math.sin(v * PI) + wave * math.sin(t * 6 + v * 9 + a * 3) * v
        c, s = math.cos(a), math.sin(a)
        ad = .55 * abs(math.sin(t * 9)) ** 12 * (1 - v) + math.exp(-(v / .22) ** 2)
        return x * c - y * s, x * s + y * c, z, min(1, ad)
    return solid(grid('bluete', f, 21, 30, m, attrs=('ader',)), .012)


def pmat(name, c, vein, **kw):
    m = tri(name, c, .62, 1.3, **{'scale': 2.5, 'rough': .5, 'bump': .18, 'bscale': 9, 'Subsurface_Weight': .12, **kw})
    attr_mix(m, 'ader', vein)
    return m


def disc(r, h, m, n, s, tip=None):
    """Blütenkorb aus Körnern in Sonnenblumen-Spirale"""
    ob = []
    for i in range(n):
        k = math.sqrt((i + .5) / n)
        a = i * 2.39996
        ob.append(egg((r * k * math.cos(a), r * k * math.sin(a), h * (1 - k * k * .8)), (s, s, s * 1.3), m if tip is None or k < .62 else tip, n=8))
    return ob


def flower(kind):
    g = green('blatt', (.06, .20, .028))
    ob, H = [], []            # ob: Stiel und Blätter, H: Blüte (Mitte 0,0,0, schaut zu +Z)
    leaves = [((.02, -1.05, 0), .35, .95, .24), ((-.02, -.85, 0), PI - .45, .9, .22)]
    c, k, tilt, sway = (.05, .42, .1), 1.0, (-14, 14, 0), .14
    if kind == 'sonnenblume':
        p = pmat('gelb', (.90, .47, .008), (.62, .20, .004))
        H += [petal(i * TAU / 18 + .17, .38, .78, .17, p, -.05, .16, .3) for i in range(18)]
        H += [petal(i * TAU / 18, .36, .70, .17, p, .06, .22, .22) for i in range(18)]
        H += disc(.50, .22, tri('kern', (.055, .024, .010), rough=.7), 210, .040, tri('kern2', (.26, .11, .018), rough=.7))
        leaves = [((.02, -1.0, 0), .3, .95, .36), ((-.02, -.8, 0), PI - .3, .9, .34)]
    elif kind == 'gaensebl':
        p = pmat('weiss', (.80, .80, .78), (.62, .62, .50))
        H += [petal(i * TAU / 21 + .1, .26, .80, .105, p, -.03, .1, .2, notch=.05) for i in range(21)]
        H += [petal(i * TAU / 19, .26, .76, .10, p, .05, .16, .14, notch=.05) for i in range(19)]
        H += disc(.36, .20, tri('gelb', (.88, .50, .015), rough=.6), 130, .036)
        leaves = [((.02, -1.2, 0), .5, .8, .2), ((-.02, -1.15, 0), PI - .5, .8, .2)]
    elif kind == 'ringelbl':
        p = pmat('orange', (.88, .24, .006), (.60, .09, .003))
        for j, (r, L, n) in enumerate(((.34, .74, 19), (.30, .64, 18), (.24, .54, 16), (.18, .42, 14), (.10, .30, 11))):
            H += [petal(i * TAU / n + j * .37, r, L, .125, p, -.04 + j * .085, .16, .24 - .03 * j, notch=.07) for i in range(n)]
        H += disc(.20, .16, tri('mitte', (.30, .07, .006), rough=.7), 50, .032)
        for o in H[-50:]:
            o.location.z += .34
    elif kind == 'kornblume':
        p = pmat('blau', (.035, .10, .78), (.16, .05, .50))
        for i in range(9):          # Randblüten: je fünf spitze Zipfel
            a = i * TAU / 9
            for s in (-2, -1, 0, 1, 2):
                H.append(petal(a + s * .15, .22, .88 - .07 * abs(s), .085, p, .02 * s, .30, .28, .9))
        q = rnd(2)
        v = tri('innen', (.16, .03, .42), rough=.5)
        for i in range(38):
            a, r = q.random() * TAU, .30 * math.sqrt(q.random())
            H.append(tube('faden', [(r * .5 * math.cos(a), r * .5 * math.sin(a), 0), (r * math.cos(a), r * math.sin(a), .22), (1.35 * r * math.cos(a), 1.35 * r * math.sin(a), .40)], [.022, .026, .012], v, 6))
        leaves = [((.02, -1.1, 0), .75, 1.0, .09), ((-.02, -.8, 0), PI - .8, .95, .085), ((0, -1.3, 0), PI - .3, .7, .08)]
    elif kind == 'mohn':
        p = pmat('mohn', (.74, .022, .006), (.10, .004, .006), rough=.4)
        for a, z, s in ((0, -.05, 1.0), (PI, -.04, 1.0), (PI / 2 + .1, .06, .96), (-PI / 2 - .05, .08, .92)):
            H.append(petal(a, .05, 1.02 * s, .76, p, z, .42, .28, 1.0, 0, .28, .035, .02))
        dk = tri('dunkel', (.015, .012, .018), rough=.6)
        for i in range(46):
            a = i * 2.39996
            r = .22 + .12 * ((i * .37) % 1)
            x, y = r * math.cos(a), r * math.sin(a)
            H += [tube('faden', [(x * .4, y * .4, .08), (x, y, .26)], .010, dk, 4), egg((x, y, .27), (.032, .024, .024), dk, n=8)]
        H += [egg((0, 0, .2), (.17, .17, .17), tri('kapsel', (.16, .25, .09), rough=.6), n=24)]
        H += [tube('strahl', [(0, 0, .37), (.15 * math.cos(i * TAU / 9), .15 * math.sin(i * TAU / 9), .32)], .012, dk, 4) for i in range(9)]
        leaves = [((.02, -1.1, 0), .5, .95, .16), ((-.02, -.95, 0), PI - .55, .9, .15)]
    elif kind == 'lilie':
        p = pmat('lilie', (.82, .79, .74), (.42, .50, .12), rough=.35)
        for i in range(6):
            H.append(petal(i * TAU / 6 + .26, .04, 1.18, .30 if i % 2 else .23, p, .0 if i % 2 else -.06, .55, .62, .85, 0, .16, .02))
        st = tri('fad', (.50, .60, .26))
        an = tri('beutel', (.50, .13, .012), rough=.8)
        for i in range(6):
            a = i * TAU / 6 + .5
            x, y = .38 * math.cos(a), .38 * math.sin(a)
            H += [tube('faden', [(0, 0, .05), (x * .5, y * .5, .4), (x, y, .62)], .016, st, 6), egg((x, y, .64), (.10, .036, .036), an, (0, 0, a + 1.2), 12)]
        H += [tube('griffel', [(0, 0, 0), (.02, 0, .4), (.06, -.04, .8)], [.03, .028, .045], st, 8)]
        leaves = [((.02, -1.1, 0), .7, 1.05, .13), ((-.02, -.85, 0), PI - .7, 1.0, .12), ((0, -1.3, 0), .25, .8, .11)]
    elif kind == 'veilchen':
        p = pmat('violett', (.17, .035, .52), (.80, .74, .86))
        for a, L, W, z in ((PI / 2 + .42, .92, .40, -.08), (PI / 2 - .42, .92, .40, -.05), (PI - .10, .86, .36, .03), (.10, .86, .36, .03), (-PI / 2, .95, .50, .09)):
            H.append(petal(a, .03, L, W, p, z, .22, .2, 1.15, 0, .1, .018))
        H += [egg((0, -.03, .20), (.075, .10, .08), tri('mitte', (.88, .42, .01), rough=.5), n=16)]
        dk = tri('strich', (.05, .008, .12))
        H += [tube('strich', [(0, -.10, .245), (.22 * s * .6, -.30, .285), (.22 * s, -.52, .275)], [.012, .012, .003], dk, 4) for s in (-1, -.5, 0, .5, 1)]
        leaves = [((.05, -1.25, 0), .55, .85, .42), ((-.05, -1.2, 0), PI - .5, .85, .42)]
        c, sway = (.05, .36, .1), .2
    if kind in ('tulpe', 'rose', 'lavendel'):
        return special(kind, g)
    ob.append(stem([(sway * -.5, -1.62, -.05), (-sway, -.9, 0), (0, -.2, -.02), (c[0], c[1], c[2] - .12)], [.055, .06, .055, .07]))
    ob += [leaf((p[0] - sway * .8, p[1], .03), a, L, W, g, .2, .2, .02, 7, .8, .2) for p, a, L, W in leaves]
    ob.append(group(H, c, tilt, k))
    group(ob, (0, 0, 0), (0, 0, -6), .95)


def special(kind, g):
    ob = []
    if kind == 'tulpe':
        p = pmat('tulpe', (.80, .07, .17), (.86, .50, .34), rough=.35)
        for i in range(6):
            a, o = i * TAU / 6 + .5, i % 2

            def f(u, v, a=a, o=o):
                t = (2 * u - 1)
                sp = .72 * math.sin(PI * min(1, .16 + .80 * v ** .95)) ** .55
                b = a + t * sp
                r = (.66 + .05 * o) * math.sin(PI * (.10 + .56 * v)) ** .7 * (1 + .05 * t * t)
                y = 1.45 * v * (1 - .10 * t * t)
                return r * math.cos(b), y + .0, r * math.sin(b), min(1, .8 * math.exp(-(v / .16) ** 2) + .35 * math.exp(-(t / .10) ** 2))
            ob.append(solid(grid('bl', f, 25, 40, p, attrs=('ader',)), .025))
        h = group(ob, (.06, .12, .05), (14, 0, -6), .98)
        ob = [h, stem([(0, -1.65, 0), (-.08, -.9, 0), (.0, -.3, 0), (.06, .16, .05)], [.07, .075, .07, .08]),
              leaf((-.02, -1.55, .1), 1.05, 1.75, .24, g, .35, .35, .02, 1, .7, .4), leaf((-.06, -1.55, .05), PI - 1.0, 1.6, .24, g, .3, .35, .02, 1, .7, .4)]
        group(ob, (0, -.02, 0), (0, 0, -8), .90)
    elif kind == 'rose':
        p = pmat('rose', (.58, .008, .022), (.30, .003, .012), rough=.42)
        H = []
        for j in range(17):
            a0, k = j * 2.39996, j / 16
            Rr, hgt, sp = .10 + .72 * k ** .9, .95 - .28 * k, 1.5 - .75 * k ** .5

            def f(u, v, a0=a0, k=k, Rr=Rr, hgt=hgt, sp=sp):
                t = 2 * u - 1
                b = a0 + t * sp * (.5 + .5 * v)
                r = Rr * (.35 + .65 * math.sin(v * PI * .5)) + .20 * k * max(0, v - .72) ** 1.2 * 5 + .03 * t
                y = hgt * v * (1 - .16 * t * t) - .45 * k * max(0, v - .8) ** 1.5 * 6 + .015 * math.sin(t * 9 + j)
                return r * math.cos(b), y - .15 * k, r * math.sin(b), max(0, .9 - v * 2)
            H.append(solid(grid('bl', f, 40, 28, p, attrs=('ader',)), .02))
        H += calyx(-.10, 5, .75, .13, g, .15, -.1)
        ob = [group(H, (.08, .28, .1), (52, 0, -8), 1.18)]
        st = tri('st', (.09, .17, .035), rough=.6)
        ob.append(tube('st', [(-.05, -1.68, -.1), (-.1, -1.0, -.1), (0, -.3, -.12), (.08, .25, -.05)], [.065, .062, .06, .075], st))
        for y, s in ((-1.35, 1), (-1.05, -1), (-.6, 1)):
            ob.append(tube('dorn', [(-.09, y, -.05), (-.09 + s * .09, y + .01, -.03), (-.09 + s * .19, y + .06, -.02)], [.06, .03, .004], st, 8))
        for p0, a, L in (((-.08, -.92, 0), .35, .72), ((-.08, -.92, 0), .95, .5), ((-.1, -1.12, 0), PI - .35, .78), ((-.1, -1.12, 0), PI - .95, .5), ((-.08, -.92, 0), -.25, .5)):
            ob.append(leaf(p0, a, L, .24, g, .15, .2, .01, 7, .85, .2, .16))
        group(ob, (0, .05, 0), (0, 0, -6), .96)
    else:
        p = tri('lavendel', (.30, .15, .66), .5, 1.6, scale=5, rough=.6)
        p2 = tri('kelch', (.16, .08, .32), .5, 1.6, scale=5, rough=.7)
        st = tri('st', (.20, .29, .12), rough=.7)
        for i, (a, z, H) in enumerate(((-.42, -.1, 1.55), (.42, -.08, 1.55), (-.2, .05, 1.85), (.22, .08, 1.75), (0, .16, 2.0))):
            P = lambda t: (H * 1.0 * math.sin(a) * t * (.35 + .65 * t) - .1 * a, -1.5 + H * t, z)
            ob.append(tube('st', [P(t) for t in (0, .4, .75, 1)], .024, st, 6))
            q = rnd(i)
            d = Vector((math.sin(a * 1.35), math.cos(a * 1.35), 0))
            n = Vector((d.y, -d.x, 0))
            top = Vector(P(.84))
            for k in range(11):
                w = .15 * math.sin(PI * (.18 + .74 * k / 10)) + .03
                for s in range(8):
                    b = s * TAU / 8 + k * .4
                    c = top + d * (.105 * k) + n * w * math.cos(b) + Vector((0, 0, w * math.sin(b)))
                    ob.append(egg(c, (.052, .085, .052), p if (s + k) % 3 else p2, (0, 0, -a * 1.35 - math.cos(b) * .6), 10))
        for a in (.55, .85, PI - .55, PI - .85, .25, PI - .25):
            ob.append(leaf((0, -1.35, .05), a, .95, .055, green('b', (.17, .27, .13), (.35, .45, .28)), .1, .2, 0, 1, .7))
        ob += bundle_tie(-1.02, .13)
        group(ob, (0, .0, 0), (0, 0, -4), .97)


# ---------------------------------------------------------------- Gerichte
def bowl(m, liq, y=.2):
    ob = [lathe('schale', [(.001, -.62), (.42, -.62), (.45, -.52), (.78, -.36), (1.05, -.02), (1.17, .36), (1.14, .43), (1.07, .38), (.96, .02), (.7, -.26), (.001, -.42)], m)]
    if liq:
        ob.append(grid('suppe', lambda u, v: (1.04 * v * math.cos(u * TAU), y + .03 * noise.noise(Vector((v * 3 * math.cos(u * TAU), 1, v * 3 * math.sin(u * TAU)))), 1.04 * v * math.sin(u * TAU)), 60, 24, liq, wrapu=True))
    return ob


def clay(name='ton', c=(.42, .16, .065)):
    return tri(name, c, .5, 1.5, scale=4, stretch=(1, 3, 1), rough=.55, bump=.3, bscale=9, Coat_Weight=.25)


def flat_leaf(p, a, L, W, m, tip=.1):
    """Blatt, das waagerecht in einer Schale liegt"""
    o = leaf((0, 0, 0), 0, L, W, m, .1, .1, .03, 6, .85, .2, 0, 17, 28)
    return group([o], p, (-90 + math.degrees(tip), 0, 0), 1) if a == 0 else group([group([o], (0, 0, 0), (0, 0, math.degrees(a)), 1)], p, (-90 + math.degrees(tip), 0, 0), 1)


def dish(kind):
    q = rnd(6)
    g = green('kraut', (.07, .24, .025))
    if kind == 'eintopf':
        ob = bowl(wood('schale', (1.6, 1.5, 1.35)), tri('bruehe', (.36, .13, .022), .6, 1.4, rough=.12, bump=.06, Coat_Weight=1))
        ms = [tri('kar', (.80, .22, .015), rough=.35, Coat_Weight=.5), tri('kart', (.82, .62, .24), rough=.45, Coat_Weight=.4), tri('fleisch', (.24, .085, .035), rough=.45, bump=.7, Coat_Weight=.4)]
        for i in range(26):
            a, r = i * 2.39996, .92 * math.sqrt((i + .5) / 26)
            p = (r * math.cos(a), .25 + .06 * q.random(), r * math.sin(a))
            if i % 3 == 0:
                o = lathe('scheibe', [(.001, -.06), (.17, -.06), (.19, 0), (.17, .06), (.001, .06)], ms[0], 24)
                o.location, o.rotation_euler = p, (q.normal() * .3, 0, q.normal() * .3)
            else:
                o = box('stk', p, (.27, .22, .27), ms[i % 3], .07, tuple(q.random(3) * 1.2))
            ob.append(o)
        ob += [flat_leaf((x, .42, z), a, .34, .10, g) for x, z, a in ((-.3, .2, 1), (.35, -.2, 2.6), (.1, .5, .2), (-.1, -.5, 4))]
    elif kind == 'suppe':
        b = tri('suppe', (.50, .012, .05), .7, 1.3, rough=.12, bump=.05, Coat_Weight=1)
        attr_mix(b, 'rahm', (.90, .80, .76))
        ob = bowl(clay(), None)

        def f(u, v):
            a, r = u * TAU, 1.04 * v
            s = ((a / TAU + 2.0 * r) % 1) - .5
            k = math.exp(-(s * r / .055) ** 2) * (1 if .10 < r < .74 else 0) * min(1, max(0, (.78 - r) * 5))
            return r * math.cos(a), .2 + .02 * k, r * math.sin(a), min(1, k * 1.2)
        ob.append(grid('suppe', f, 220, 120, b, wrapu=True, attrs=('rahm',)))
        ob += [flat_leaf((x, .26, z), a, .42, .13, g, .25) for x, z, a in ((-.05, .0, .5), (.0, .02, 2.6), (.0, 0, 1.5))]
    else:
        ob = bowl(wood('schale', (1.6, 1.5, 1.35)), None)
        s = green('salat', (.16, .40, .035), (.62, .76, .32), rough=.35)
        for i in range(22):
            a, r = i * 2.39996, .85 * math.sqrt((i + .5) / 22)
            o = leaf((-.35, 0, 0), 0, .85, .30, s, .2, .25, .08, 5, .95, .25, 0, 25, 40)
            ob.append(group([group([o], (0, 0, 0), (0, 0, math.degrees(a) + 40 * q.random()), 1)], (r * math.cos(a), .18 + .25 * (1 - r), r * math.sin(a)), (-90 + 25 * q.normal() * .5, 0, 0), 1))
        t = tri('tomate', (.66, .02, .012), .7, 1.3, rough=.15, bump=.05, Coat_Weight=.8)
        for x, z in ((-.45, .35), (.5, .2), (.05, -.45), (.1, .62)):
            ob.append(egg((x, .50, z), (.23, .20, .23), t, n=32))
        gu, ra = tri('gurke', (.70, .80, .42), rough=.3), tri('rand', (.04, .15, .02))
        for x, z, r in ((-.05, .12, .3), (-.6, -.25, -.4), (.55, -.35, .3), (.55, .62, .2)):
            o = lathe('sch', [(.001, .03), (.20, .03), (.21, 0), (.001, -.03)], gu, 32)
            k = ring('rd', .21, .03, ra)
            k.rotation_euler = (PI / 2, 0, 0)
            ob.append(group([o, k], (x, .56, z), (math.degrees(r), 0, math.degrees(r)), 1))
    group(ob, (0, .0, 0), (44, 0, -5), 1.14)


def pie(kind):
    cr = mat('teig', [(.28, (.34, .13, .025)), (.5, (.68, .36, .10)), (.75, (.86, .58, .24))], scale=3, rough=.6, bump=.4, bscale=18)
    if kind == 'fladen':
        m = mat('fladen', [(.30, (.46, .22, .05)), (.5, (.84, .58, .20)), (.75, (.93, .74, .38))], scale=2.2, rough=.75, bump=.45, bscale=12)
        attr_mix(m, 'roest', (.16, .055, .014))
        ob = []
        for j in range(3):
            def f(a, d, j=j):
                r = 1.25 * (1 + .03 * fb(d.x, j * 3, d.z, 1.5))
                n = noise.noise(Vector((d.x * r * 3.2, j * 5 + (d.y > 0), d.z * r * 3.2)))
                return d.x * r, math.copysign(abs(d.y) ** .5, d.y) * .11 + .05 * noise.noise(Vector((d.x * 2.4, j, d.z * 2.4))), d.z * r, max(0, min(1, (n - .18) * 4)) * (d.y > 0)
            o = ball('fl', f, m, 130, 90, ('roest',))
            o.location, o.rotation_euler = (.06 * (j - 1), -.32 + .24 * j, .05 * (1 - j)), (0, j, 0)
            ob.append(o)
        q = rnd(9)
        ms = [tri('rot', (.70, .03, .01), rough=.25, Coat_Weight=.6), tri('gelb', (.88, .50, .03), rough=.25, Coat_Weight=.6)]
        for i in range(24):
            a, r = i * 2.39996, .85 * math.sqrt((i + .5) / 24)
            ob.append(box('p', (r * math.cos(a), .32, r * math.sin(a)), (.20, .07, .11), ms[i % 2], .03, (0, q.random() * 3, 0)))
        g = green('kraut', (.07, .24, .025))
        ob += [flat_leaf((x, .36, z), a, .3, .09, g) for x, z, a in ((-.4, .3, 1), (.4, -.1, 2.6), (.1, .6, .2), (-.2, -.5, 4), (.6, .4, 5))]
        group(ob, (0, -.02, 0), (44, 0, -4), 1.1)
        return
    small = kind == 'toertchen'
    fill = {'kuchen': tri('kuerbis', (.70, .20, .012), .65, 1.25, rough=.3, bump=.2, Coat_Weight=.4), 'quiche': tri('ei', (.86, .60, .16), .6, 1.15, scale=5, rough=.5, bump=.4),
            'toertchen': tri('creme', (.90, .80, .58), .85, 1.08, rough=.45, bump=.15)}[kind]
    H = .55 if small else .40

    def f(u, v):            # Boden, gewellter Rand, Innenseite
        a = u * TAU
        P = [(.001, -H), (.92, -H), (1.02, -H * .6), (1.17, .10), (1.27, .20), (1.24, .30), (1.12, .27), (1.05, .10), (1.0, -.05)]
        k = v * (len(P) - 1)
        i = min(len(P) - 2, int(k))
        t = k - i
        r, y = P[i][0] * (1 - t) + P[i + 1][0] * t, P[i][1] * (1 - t) + P[i + 1][1] * t
        w = math.sin(a * 26) * max(0, min(1, (v - .25) * 3))
        return r * (1 + .03 * w) * math.cos(a), y + .035 * w * (v > .4), r * (1 + .03 * w) * math.sin(a)
    ob = [grid('boden', f, 260, 60, cr, wrapu=True)]
    ob.append(grid('fuell', lambda u, v: (1.08 * v * math.cos(u * TAU), .10 + .07 * (1 - v * v) + .02 * fb(v * math.cos(u * TAU), 0, v * math.sin(u * TAU), 3), 1.08 * v * math.sin(u * TAU)), 80, 40, fill, wrapu=True))
    if kind == 'kuchen':
        for k in range(-2, 3):
            for s in (0, 1):
                w = k * .42
                L = math.sqrt(1.13 ** 2 - w * w)
                P = [((w if s else x), .21 + .04 * math.cos((x / .42 + k + s) * PI) + .05 * (1 - (x * x + w * w) / 1.2), (x if s else w)) for x in np.linspace(-L, L, 40)]
                o = tube('gitter', P, .075, cr, 10)
                ob.append(o)
    elif kind == 'quiche':
        g = green('spinat', (.03, .15, .02))
        q = rnd(1)
        ob += [flat_leaf((r * math.cos(a), .20, r * math.sin(a)), b, .42, .13, g, .12) for r, a, b in q.random((17, 3)) * (.75, TAU, TAU)]
        t = tri('tomate', (.66, .02, .012), .7, 1.3, rough=.2, Coat_Weight=.6)
        ob += [egg((.72 * math.cos(a), .20, .72 * math.sin(a)), (.17, .09, .17), t, n=24) for a in (.5, 1.75, 3.0, 4.3, 5.5)]
    else:
        s = tri('erdb', (.64, .010, .014), .6, 1.35, scale=2, rough=.15, bump=.1, Coat_Weight=.9)
        sm = tri('kern', (.80, .50, .10), rough=.4)
        q = rnd(1)
        pos = [(0, 0, 0)] + [(.62, i * TAU / 6 + .3, 1) for i in range(6)]
        for r, a, k in pos:
            x, z = r * math.cos(a), r * math.sin(a)
            hh = .62 if not k else .5
            o = grid('eb', lambda u, v: ((lambda rr: (rr * math.cos(u * TAU), .06 + hh * 1.25 * v, rr * math.sin(u * TAU)))(.33 * (1 - v ** 1.7) ** .8 * min(1, .75 + v * 1.4))), 40, 30, s, wrapu=True)
            kk = [o]
            for i in range(26):
                v, b = .08 + .8 * ((i * .618) % 1), i * 2.39996
                rr = .335 * (1 - v ** 1.7) ** .8 * min(1, .75 + v * 1.4)
                kk.append(egg((rr * math.cos(b), .06 + hh * 1.25 * v, rr * math.sin(b)), (.014, .025, .014), sm, n=6))
            ob.append(group(kk, (x, .10, z), (0, 0, 0), 1))
        g = green('minze', (.07, .24, .025))
        ob += [flat_leaf((.0, .72, .02), a, .42, .15, g, .1) for a in (.4, 2.4, 4.3)]
    group(ob, (0, (-.12 if small else .0), 0), (44, 0, 0), 1.1)


def mug():
    """Holzkrug mit Eisenreifen und Schaum"""
    w = wood('dauben', (1.25, 1.1, .9))
    attr_mix(w, 'fuge', (.03, .012, .005))
    ir = steel('reif', .55)

    def f(u, v):
        a = u * TAU
        P = [(.001, -1.12), (.86, -1.12), (.92, -1.04), (.80, .78), (.70, .80), (.66, .5)]
        k = v * (len(P) - 1)
        i = min(len(P) - 2, int(k))
        t = k - i
        r, y = P[i][0] * (1 - t) + P[i + 1][0] * t, P[i][1] * (1 - t) + P[i + 1][1] * t
        s = abs(math.sin(a * 6)) ** .25
        return r * (.975 + .025 * s) * math.cos(a), y, r * (.975 + .025 * s) * math.sin(a), (1 - s) ** 1.5
    ob = [grid('krug', f, 240, 100, w, wrapu=True, attrs=('fuge',))]
    for y, r in ((-.86, .915), (.48, .835)):
        ob.append(lathe('reif', [(r, y - .09), (r + .035, y - .08), (r + .025, y + .08), (r - .01, y + .09)], ir, 96, 0))
        ob += [egg((r * math.sin(a) + .03 * math.sin(a), y, (r + .03) * math.cos(a)), (.045, .045, .03), ir, n=12) for a in (-.5, .7)]
    ob.append(tube('griff', [(.80, .42, 0), (1.15, .50, 0), (1.42, .25, 0), (1.38, -.35, 0), (1.12, -.72, 0), (.85, -.70, 0)], [.11, .12, .125, .12, .115, .10], wood('g', (1.1, .95, .8))))
    s = tri('schaum', (.93, .87, .74), .85, 1.06, scale=6, rough=.7, bump=.5, bscale=16, Subsurface_Weight=.3)
    q = rnd(4)
    for i in range(70):
        a, r = i * 2.39996, .70 * math.sqrt((i + .5) / 70)
        k = .13 + .08 * q.random()
        ob.append(egg((r * math.cos(a), .80 + .20 * (1 - (r / .75) ** 2), r * math.sin(a)), (k, k * .85, k), s, n=16))
    for x, L in ((-.35, .55), (.12, .28), (-.08, .16)):
        z = math.sqrt(.83 ** 2 - x * x)
        ob.append(tube('tropf', [(x, .84, z - .08), (x, .72, z + .02), (x, .78 - L, z + .05)], [.13, .11, .085], s))
        ob.append(egg((x, .76 - L, z + .05), (.095, .11, .08), s, n=16))
    group(ob, (-.20, .06, 0), (22, -14, 0), 1.0)


def jug():
    """Tonkrug für Honigmet"""
    c = clay('ton', (.36, .15, .06))
    gl = tri('honig', (.80, .34, .015), .7, 1.3, rough=.1, bump=.03, Coat_Weight=1)
    ob = [lathe('krug', [(.001, -1.25), (.55, -1.25), (.62, -1.18), (.95, -.65), (1.0, -.3), (.88, .1), (.55, .52), (.46, .72), (.50, .98), (.56, 1.06), (.50, 1.08), (.42, .98), (.38, .72)], c),
          lathe('met', [(.45, .98), (.001, .98)], gl, 40, 0)]
    ob.append(tube('griff', [(.48, .82, 0), (.85, .98, 0), (1.18, .72, 0), (1.15, .25, 0), (.86, .05, 0)], [.10, .11, .115, .11, .10], c))
    for x, L in ((-.12, .75), (.12, .42)):
        ob.append(tube('tropf', [(x, 1.04, .44), (x, 1.10, .53), (x, .98, .56), (x, .72, .48), (x, 1.0 - L, .56 + .17 * (L > .5))], [.07, .085, .08, .065, .08], gl))
    for y, r in ((-.46, .985), (-.20, .975)):
        ob.append(ring('rille', r, .022, tri('dk', (.12, .045, .02)), (0, 0, 0)))
        ob[-1].rotation_euler, ob[-1].location = (PI / 2, 0, 0), (0, y, 0)
    group(ob, (-.08, .08, 0), (20, -16, 0), 1.05)


# ---------------------------------------------------------------- Fische
def fish(kind):
    cfg = {  # Rücken, Bauch, Flossen, Höhe, Tupfen
        'forelle': ((.13, .13, .05), (.74, .62, .42), (.45, .24, .09), .46, (.05, .03, .02)), 'karpfen': ((.20, .12, .03), (.72, .50, .18), (.38, .16, .05), .62, None),
        'lachs': ((.12, .17, .23), (.80, .74, .72), (.30, .27, .28), .44, (.04, .05, .06)), 'hecht': ((.08, .13, .045), (.66, .66, .36), (.42, .22, .07), .34, (.55, .55, .20)),
        'goldfisch': ((.82, .16, .01), (.95, .55, .12), (.90, .30, .04), .64, None)}[kind]
    back, belly, fin, H, spot = cfg
    m = tri('schuppen', belly, .75, 1.15, scale=4, rough=.25, metal=.25, bump=.05, Coat_Weight=.6)
    attr_mix(m, 'ruecken', back)
    attr_mix(m, 'schuppe', tuple(x * .45 for x in back))
    if spot:
        attr_mix(m, 'tupf', spot)
    q = rnd(7)
    S = [(q.uniform(-.85, 1.15), q.uniform(-.02, .8), q.uniform(.03, .055)) for _ in range(46)]
    body = spline([(x, 0) for x in ((.03, .28, .46, .70, .92, 1, .96, .84, .62, .38, .27) if kind == 'hecht' else (.05, .50, .78, .95, 1, .95, .82, .62, .41, .26, .22))])

    def half(v):                # v 0 Maul … 1 Schwanzwurzel
        return max(.004, H * body(v)[0] * (1 if v < .985 else .3))

    def f(u, v):
        a = u * TAU
        x, h = -1.35 + 2.35 * v, half(v)
        cy, cz = math.sin(a), math.cos(a)
        y, z = h * cy, h * .55 * cz
        k = min(1, max(0, (cy + .05 + .12 * noise.noise(Vector((x * 4, cy * 3, 0)))) / .5))
        r = round(x / .085)
        yy = y / .085 + .5 * (r % 2)
        dx, dy = (x / .085 - r), (yy - round(yy))
        sc = max(0, min(1, (math.hypot(dx, dy) - .40) * 6)) * (.55 if v > .27 else 0) * min(1, h * 6)
        tu = 0
        for sx, sy, sr in S:
            if abs(x - sx) < .1:
                tu = max(tu, min(1, max(0, 1.6 - math.hypot(x - sx, y - sy * h) / sr)))
        ki = math.exp(-((x + .74 + .5 * y * y) / .022) ** 2) * (abs(cy) < .82)
        z += (.018 * (v < .27) - .02 * ki) * (1 if cz > 0 else -1)
        return x, y + .06 * math.sin(v * 3), z, k, min(1, sc + ki), tu * (v > .15)
    ob = [grid('leib', f, 200, 260, m, wrapu=True, attrs=('ruecken', 'schuppe', 'tupf'))]
    fm = tri('flosse', fin, .6, 1.5, scale=3, rough=.4, bump=.1, Coat_Weight=.4)
    attr_mix(fm, 'strahl', tuple(x * .4 for x in fin))

    def finn(p, a0, a1, L, z=0., tip=.0, zz=0.):
        def g(u, v):
            a = a0 + (a1 - a0) * u
            l = L * v * (1 - tip * math.sin(u * PI)) * (1 + .03 * math.cos(u * 60))
            return p[0] + l * math.cos(a), p[1] + l * math.sin(a), p[2] + z * v + .012 * math.cos(u * 60) * v, .7 * abs(math.sin(u * 30)) ** 6
        ob.append(solid(grid('flosse', g, 70, 16, fm, attrs=('strahl',)), .02))
    b = .06 * math.sin(3)
    e = 1.05 if kind == 'goldfisch' else .75
    finn((.86, b, 0), -.80, .80, e, 0, .42)
    top = 1.15 if kind in ('goldfisch', 'karpfen') else .85
    xs = .45 if kind == 'hecht' else -.15
    v0 = (xs + 1.1) / 2.35
    finn((xs - .25, half(v0) * .72 + .05, 0), 1.75, .45, .55 * top + .1, 0, .15)
    finn((.42, -half(.79) * .6 + .05, 0), -1.7, -.55, .45, 0, .1)
    finn((-.05, -half(.58) * .72 + .05, .08), -1.75, -.75, .42, .1, .1)
    finn((-.62, -.10, half(.32) * .47), -1.0, -.1, .50, .16, .1)
    ey = -.98 if kind != 'hecht' else -.82
    he = half((ey + 1.35) / 2.25)
    dk, go = tri('pupille', (.005, .005, .006), rough=.05, Coat_Weight=1), tri('iris', (.80, .55, .14), rough=.2, metal=.5)
    ob += [egg((ey, .10 + he * .1, he * .46), (.095, .095, .05), go, n=24), egg((ey, .10 + he * .1, he * .46 + .035), (.055, .055, .03), dk, n=20)]
    ob.append(tube('maul', [(-1.36, .0, .02), (-1.24, -.05, .11), (-1.12, -.08, .15)], .012, dk, 6))
    group(ob, (.0, -.02, 0), (0, 22 if kind != 'goldfisch' else 14, 24), .97)


# ---------------------------------------------------------------- Geräte
def rake():
    w = wood('stiel', (1.35, 1.25, 1.1))
    ir = steel('eisen', .35)
    ob = [tube('stiel', [(0, -1.9, 0), (.01, -.6, 0), (0, .85, 0)], [.085, .08, .075], w), lathe('tuelle', [(.12, .55), (.13, .60), (.10, 1.0), (.06, 1.05)], ir, 32)]
    ob.append(box('balken', (0, 1.02, .02), (1.75, .15, .16), ir, .03))
    for i in range(9):
        x = -.79 + i * .1975
        ob.append(tube('zinke', [(x, 1.02, .05), (x, .92, .26), (x, .70, .40), (x, .46, .44)], [.052, .05, .04, .012], ir, 10))
    group(ob, (.22, .22, 0), (0, 18, 32), .93)


def can():
    m = mat('kupfer', [(.3, (.20, .075, .03)), (.52, (.62, .27, .12)), (.78, (.90, .50, .28))], scale=4, rough=.32, metal=.95, bump=.2, bscale=14)
    d = mat('dunkel', [(0, (.02, .012, .01)), (1, (.05, .03, .02))], rough=.9, bump=0)
    ob = [lathe('kanne', [(.001, -.95), (.72, -.95), (.76, -.88), (.72, -.80), (.66, .35), (.70, .42), (.66, .48), (.60, .40), (.60, .2)], m), lathe('innen', [(.62, .30), (.001, .30)], tri('wasser', (.05, .16, .24), rough=.05, bump=.03, Coat_Weight=1), 40, 0)]
    for y in (-.45, .0):
        k = ring('wulst', .705 - (y + .8) * .05, .03, m, (0, y, 0))
        k.rotation_euler = (PI / 2, 0, 0)
        ob.append(k)
    ob.append(tube('tuelle', [(-.60, -.70, 0), (-.95, -.35, 0), (-1.22, .15, 0), (-1.52, .62, 0)], [.17, .13, .105, .10], m))
    br = lathe('brause', [(.09, -.10), (.30, .20), (.32, .25), (.001, .30)], m, 48)
    ob.append(group([br] + [egg((r * math.cos(a), .275, r * math.sin(a)), (.022, .015, .022), d, n=8) for r in (.09, .18, .26) for a in np.arange(0, TAU, .75 if r < .1 else .4)], (-1.55, .66, 0), (0, 0, 36), 1))
    ob.append(tube('griff', [(.66, -.55, 0), (1.10, -.45, 0), (1.25, .10, 0), (1.0, .62, 0), (.45, 1.02, 0), (-.15, .98, 0), (-.52, .45, 0)], .07, m))
    group(ob, (.15, .05, 0), (24, 16, -4), .90)


def rod():
    w = wood('rute', (1.4, 1.2, .95))
    ob = [tube('rute', [(-1.35, -1.45, 0), (-.7, -.62, 0), (.1, .42, 0), (.75, 1.12, 0), (1.12, 1.32, 0)], [.075, .062, .045, .03, .02], w)]
    c = leather('griff', (.20, .07, .03))
    ob.append(tube('griff', [(-1.38, -1.49, 0), (-1.1, -1.14, 0), (-.82, -.78, 0)], [.115, .12, .105], c))
    for i in range(3):
        t = .2 + i * .25
        ob.append(ring('oese', .065, .016, BRASS(), (-.55 + 1.25 * t * 1.1, -.42 + 1.62 * t, .06)))
    g = BRASS()
    sp = lathe('spule', [(.001, -.13), (.27, -.13), (.29, -.10), (.15, -.07), (.15, .07), (.29, .10), (.27, .13), (.001, .13)], g, 48)
    sp.rotation_euler = (PI / 2, 0, 0)
    ob += [group([sp, tube('kurbel', [(0, 0, .14), (.12, .12, .2), (.2, .2, .2)], .028, g), egg((.22, .22, .24), (.06, .06, .09), w)], (-.48, -.66, .12), (0, 12, 0), 1)]
    ln = tri('leine', (.80, .78, .70), rough=.5)
    ob.append(tube('leine', [(1.12, 1.32, 0), (1.10, .8, .05), (1.02, .1, .05), (1.02, -.25, .05)], .015, ln, 6))
    rt, wh = tri('rot', (.66, .02, .015), rough=.25, Coat_Weight=.6), tri('weiss', (.86, .84, .78), rough=.3)
    ob += [lathe('pose', [(.001, .0), (.15, .10), (.17, .20)], wh, 32), lathe('pose2', [(.17, .20), (.13, .33), (.03, .42), (.025, .58), (.001, .58)], rt, 32)]
    for o in ob[-2:]:
        o.location = (1.02, -.50, .05)
    ob.append(tube('leine2', [(1.02, -.48, .05), (1.02, -.95, .05)], .015, ln, 6))
    ob.append(tube('haken', [(1.02, -.92, .05), (1.02, -1.2, .05), (.98, -1.42, .05), (.78, -1.44, .05), (.70, -1.25, .05), (.74, -1.14, .05)], [.03, .034, .036, .034, .026, .006], steel('h', .1)))
    group(ob, (.1, .05, 0), (0, 0, 0), .98)


def flame_mat():
    """Leuchtende Flamme: innen heiß und dicht, am Rand rot und durchscheinend"""
    import bpy
    m = bpy.data.materials.new('flamme')
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    N.clear()
    lw, at = N.new('ShaderNodeLayerWeight'), N.new('ShaderNodeAttribute')
    at.attribute_name = 'hitze'
    inv = N.new('ShaderNodeMath')
    inv.operation, inv.inputs[0].default_value = 'SUBTRACT', 1
    L.new(lw.outputs['Facing'], inv.inputs[1])
    h = N.new('ShaderNodeMath')
    h.operation = 'MULTIPLY'
    L.new(inv.outputs[0], h.inputs[0])
    L.new(at.outputs['Fac'], h.inputs[1])
    r = N.new('ShaderNodeValToRGB')
    while len(r.color_ramp.elements) < 5:
        r.color_ramp.elements.new(.5)
    for e, (q, c) in zip(r.color_ramp.elements, ((0, (.35, .012, .002)), (.22, (.85, .09, .006)), (.45, (1, .28, .015)), (.70, (1, .58, .09)), (.95, (1, .88, .48)))):
        e.position, e.color = q, (*c, 1)
    L.new(h.outputs[0], r.inputs[0])
    em, tr, mx, out = N.new('ShaderNodeEmission'), N.new('ShaderNodeBsdfTransparent'), N.new('ShaderNodeMixShader'), N.new('ShaderNodeOutputMaterial')
    em.inputs['Strength'].default_value = 1.25
    L.new(r.outputs[0], em.inputs['Color'])
    al = N.new('ShaderNodeMapRange')
    al.inputs['From Max'].default_value, al.inputs['To Max'].default_value = .55, .92
    L.new(inv.outputs[0], al.inputs[0])
    L.new(al.outputs[0], mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1])
    L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs['Surface'])
    return m


def flame(c, H, W, seed=0, n=5):
    """Flammenzungen, die sich nach oben winden; dazu ein paar Funken"""
    m, ob, q = flame_mat(), [], rnd(int(seed * 10) + 1)
    T = [(0, 1.0, .62, 0)] + [(math.cos(i * TAU / n + seed) * .62, q.uniform(.45, .80), q.uniform(.30, .44), math.sin(i * TAU / n + seed) * .5) for i in range(n)] + [(.10, .52, .46, .75), (-.18, .40, .34, .95)]
    T = T if W > .3 else T[:1]             # Kerze: nur eine Zunge
    for i, (x, h, w, z) in enumerate(T):
        ph = q.uniform(0, 6)

        def f(u, v, x=x, h=h, w=w, z=z, ph=ph, i=i):
            b = -u * TAU
            r = W * w * math.sin(PI * min(1, .20 + .80 * v ** .80)) ** 1.25 * (1 + .22 * noise.noise(Vector((math.cos(b) * 1.3, v * 3.2 - ph, math.sin(b) * 1.3))))
            sw = W * (.34 * v * math.sin(v * 5.2 + ph) + .10 * v * math.sin(v * 11 + ph * 2))
            return (c[0] + W * x * (1 - .45 * v) + sw + r * math.cos(b), c[1] + H * h * v, c[2] + W * z * (1 - .3 * v) + r * .7 * math.sin(b),
                    max(0, 1.12 - .85 * v ** .8) * (1.0 if i == 0 else .92))
        ob.append(grid('fl', f, 44, 70, m, wrapu=True, attrs=('hitze',)))
    sp = mat('funke', [(0, (1, .2, .01)), (1, (1, .25, .02))], bump=0, ao=0, rough=1, Emission_Color=(1, .20, .01, 1), Emission_Strength=1.2)
    for i in range(6 if W > .4 else 0):
        k = q.uniform(.018, .034) * W * 1.8
        ob.append(egg((c[0] + W * q.uniform(-1.1, 1.1), c[1] + H * q.uniform(.45, .95), c[2]), (k, k * 1.6, k), sp, n=8))
    return ob


def torch():
    w = wood('stiel', (1.0, .9, .8))
    ob = [tube('stiel', [(0, -1.7, 0), (.02, -.9, 0), (0, .25, 0)], [.12, .125, .15], w)]
    c = mat('lappen', [(.3, (.05, .028, .014)), (.55, (.20, .12, .06)), (.78, (.36, .24, .13))], scale=4, rough=.95, bump=.8, bscale=26)

    def f(u, v):
        a, y = u * TAU, -.12 + .62 * v
        r = .27 * math.sin(PI * (.12 + .74 * v)) ** .5 + .025 * math.sin(v * 26 + a)
        return r * math.cos(a), y, r * math.sin(a)
    ob.append(grid('lappen', f, 70, 70, c, wrapu=True))
    ob += [lathe('ring', [(.17, -.24), (.20, -.22), (.20, -.10), (.17, -.08)], steel('r', .55), 40, 0)]
    ob += flame((0, .30, 0), 1.45, .50, .6)
    group(ob, (.18, -.05, 0), (0, 0, -24), .96)
    bpy_light((.35, .8, 1.6), 40, (1, .45, .12))


def bpy_light(p, e, col):
    R.light('glut', p, e, .5, col)


def lantern():
    ir = steel('eisen', .72)
    gl = mat('glas', [(0, (1, .9, .7)), (1, (1, .95, .8))], rough=.06, bump=0, ao=0, Transmission_Weight=1, IOR=1.15)
    ob = [lathe('fuss', [(.001, -1.35), (.78, -1.35), (.82, -1.26), (.74, -1.16), (.62, -1.10), (.001, -1.08)], ir), lathe('dach', [(.80, .50), (.84, .56), (.70, .68), (.40, .92), (.22, 1.0), (.24, 1.10), (.10, 1.18), (.001, 1.18)], ir),
          lathe('unter', [(.80, .50), (.001, .50)], ir, 48, 0), lathe('glas', [(.60, -1.08), (.63, -.3), (.60, .50)], gl, 64, 0)]
    for i in range(6):
        a = i * TAU / 6 + .26
        ob.append(tube('stab', [(.70 * math.cos(a), -1.14, .70 * math.sin(a)), (.71 * math.cos(a), .52, .71 * math.sin(a))], .045, ir))
    for y in (-.72, .12):
        k = ring('reif', .71, .03, ir, (0, y, 0))
        k.rotation_euler = (PI / 2, 0, 0)
        ob.append(k)
    h = ring('henkel', .40, .045, ir, (0, 1.36, 0))
    wx = tri('wachs', (.88, .76, .52), .8, 1.1, rough=.5, Subsurface_Weight=.3)
    ob += [h, lathe('kerze', [(.24, -1.08), (.24, -.52), (.20, -.47), (.001, -.50)], wx, 32), tube('docht', [(0, -.5, 0), (.01, -.36, 0)], .02, ir)] + flame((0, -.44, 0), .75, .19, .3, 2)
    group(ob, (0, -.10, 0), (10, 14, 0), .94)
    bpy_light((0, .1, 1.7), 26, (1, .55, .2))


def waterskin():
    m = leather('haut', (.27, .125, .05), .5)
    dk = leather('naht', (.10, .042, .018))

    def f(a, d):
        k = max(0, d.y)
        r = 1 - .62 * k ** 2.2
        x, y, z = d.x * .98 * r, d.y * 1.02 + .28 * k ** 5, d.z * .52 * r
        s = 1 + .03 * fb(d.x, d.y, d.z, 1.6) + .03 * math.sin(a * 10) * k ** 2
        return x * s, y * s - .32, z * s
    ob = [ball('schlauch', f, m, 150, 100)]
    P = [(1.0 * (1 - .62 * max(0, math.sin(b)) ** 2.2) * math.cos(b), 1.03 * math.sin(b) + .28 * max(0, math.sin(b)) ** 5 - .32) for b in np.linspace(-PI / 2 - 1.95, -PI / 2 + 1.95, 60)]
    ob.append(tube('saum', [(x, y, 0) for x, y in P], .065, dk))
    ob += [tube('stich', [(x * .93, y * .94 - .02, .10), (x * 1.04, y * 1.03, .06)], .020, TWINE(), 6) for x, y in P[2:-2:3]]
    ob.append(tube('schnur', [(.30 * math.cos(a), .82 + .008 * a, .26 * math.sin(a)) for a in np.linspace(0, TAU * 3, 60)], .04, TWINE()))
    ob += [lathe('hals', [(.24, .72), (.20, .95), (.24, 1.12), (.25, 1.18), (.16, 1.19)], wood('hals', (1.1, 1, .9)), 40), lathe('kork', [(.001, 1.10), (.15, 1.12), (.17, 1.36), (.14, 1.41), (.001, 1.41)], tri('kork', (.55, .34, .16), scale=9, rough=.9, bump=.6), 32)]
    ob.append(tube('gurt', [(-.28, .86, .02), (-.95, 1.05, -.1), (-1.38, .45, -.15), (-1.22, -.5, -.2), (-.88, -.72, -.1)], .055, dk))
    ob.append(tube('gurt2', [(.28, .86, .02), (.85, 1.12, -.1), (1.30, .6, -.15), (1.20, -.4, -.2), (.90, -.70, -.1)], .055, dk))
    group(ob, (0, .0, 0), (6, 14, -8), .98)


NATUR = {
    **{k: (lambda k=k: root(k)) for k in ('karotte', 'ruebe', 'rbete', 'radies')},
    'zwiebel': onion, 'knoblauch': garlic, 'kuerbis': pumpkin, 'tomate': tomato, 'paprika': paprika, 'erdbeere': strawberry, 'gurke': cucumber, 'mais': corn,
    'salat': lambda: lettuce('salat'), 'kohl': lambda: lettuce('kohl'), 'lauch': leek, 'spinat': lambda: bunch('spinat'), 'heilkraut': lambda: bunch('kraut'), 'beeren': berries,
    'weizen': wheat, 'saatbeutel': seedbag, 'setzling': lambda: sapling(True), 'keimling': lambda: sapling(False),
    **{k: (lambda k=k: flower(k)) for k in ('sonnenblume', 'rose', 'kornblume', 'mohn', 'lavendel', 'tulpe', 'gaensebl', 'veilchen', 'ringelbl', 'lilie')},
    **{k: (lambda k=k: dish(k)) for k in ('eintopf', 'suppe', 'gartensalat')}, **{k: (lambda k=k: pie(k)) for k in ('kuchen', 'quiche', 'toertchen', 'fladen')},
    'bier': mug, 'met': jug, **{k: (lambda k=k: fish(k)) for k in ('forelle', 'karpfen', 'lachs', 'hecht', 'goldfisch')},
    'harke': rake, 'giesskanne': can, 'angel': rod, 'fackel': torch, 'laterne': lantern, 'wasserschlauch': waterskin,
}
