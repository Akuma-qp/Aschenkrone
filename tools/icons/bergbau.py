# Modelle fürs Bergwerk: Kohle, Erze, Barren, Spitzhacke, Schmelzofen und die Erzbrocken für die 3D-Welt.
# Die Erzbrocken (m_erz_…) sind neutral: Stein ist c1_ (Haupt-), Erz c2_ (Akzentfarbe) und wird im Spiel eingefärbt.
import natur as N
from moebel import *

ERZ = {  # Gestein, Erzfarbe, Glanz (metallisch), Rauheit
    'kupfererz': ((.17, .155, .145), (.62, .20, .065), .85, .34),
    'eisenerz': ((.150, .130, .120), (.25, .070, .036), .45, .50),
    'silbererz': ((.105, .110, .125), (.70, .74, .80), .95, .24),
    'golderz': ((.30, .285, .265), (.90, .52, .09), .95, .24),
}
BARREN = {'kupferbarren': (.66, .24, .095), 'eisenbarren': (.33, .335, .35), 'silberbarren': (.74, .77, .82), 'goldbarren': (.92, .58, .12)}


def fels(seed, groesse=(1.22, .98, 1.1), kanten=17, tiefe=.09):
    """Kantiger Stein: Form als Funktion der Richtung, damit das Erz genau auf der Oberfläche sitzt"""
    q = rnd(seed)
    C = [Vector(q.normal(0, 1, 3)).normalized() for _ in range(kanten)]

    def f(d):
        w = d + Vector((fb(d.x, d.y, d.z, 2.4), fb(d.y, d.z, d.x, 2.4), 0)) * .10
        s = sorted((w - k).length for k in C)
        cr = max(0, 1 - (s[1] - s[0]) / .05)
        r = (1.0 + .22 * noise.noise(d * 1.1 + Vector((seed, 0, 0))) - .30 * (s[0] - .35)) * (1 - tiefe * min(1, cr * 1.4)) * (1 + .04 * fb(d.x, d.y, d.z, 5))
        return Vector((d.x * groesse[0] * r, d.y * groesse[1] * r, d.z * groesse[2] * r))
    return f


def klumpen(p, r, m, seed, n=26, eckig=.34):
    """Unregelmäßiges Stück Erz mit flachen Bruchkanten"""
    q = rnd(seed)
    E_ = [(Vector(q.normal(0, 1, 3)).normalized(), q.uniform(.62, .92)) for _ in range(11)]
    s = q.uniform(.8, 1.25, 3)

    def f(a, d):
        k = min([1.0] + [h / max(.05, d.dot(e)) for e, h in E_ if d.dot(e) > .2])
        k *= 1 + eckig * .2 * noise.noise(d * 2.5 + Vector((seed, 1, 0)))
        return d.x * k * r * s[0], d.y * k * r * s[1], d.z * k * r * s[2]
    o = ball('erz', f, m, n, max(8, n * 2 // 3))
    o.location = p
    return o


def adern(f, m, seed, nester=4, je=5, r=.17, sicht=(.15, .35, 1), n=26, streu=.30):
    """Erz in Nestern: ein großes Stück, darum kleinere, alle halb im Stein"""
    q, ob = rnd(seed), []
    S = Vector(sicht).normalized()
    N_ = []
    while len(N_) < nester:
        d = Vector(q.normal(0, 1, 3)).normalized()
        if d.dot(S) > .15 and all((d - e).length > .62 for e in N_):
            N_.append(d)
        elif q.random() < .02:
            N_.append(d)
    for i, d in enumerate(N_):
        for k in range(je):
            e = (d + Vector(q.normal(0, 1, 3)) * (streu if k else 0)).normalized()
            g = r * (1.15 if not k else q.uniform(.38, .75))
            ob.append(klumpen(tuple(f(e) * (1 - .25 * g)), g, m, seed * 100 + i * 10 + k, n))
    return ob


def erz(kind):
    st, c, gl, ro = ERZ[kind]
    m = tri('fels', st, .4, 2.0, scale=4, rough=.92, bump=.9, bscale=6)
    e = mat('erz', [(.28, tuple(x * .34 for x in c)), (.5, c), (.75, tuple(min(1, x * 1.45 + .03) for x in c))], scale=5, rough=ro, metal=gl, bump=.45, bscale=9)
    sd = {'kupfererz': 21, 'eisenerz': 24, 'silbererz': 27, 'golderz': 31}[kind]
    f = fels(sd)
    ob = [ball('fels', lambda a, d: tuple(f(d)), m, 220, 150)] + adern(f, e, sd + 1, 5, 6, .23 if kind != 'golderz' else .19, n=34)
    if kind == 'kupfererz':                      # Grünspan, daran erkennt man Kupfer
        ob += adern(f, tri('gruenspan', (.05, .30, .20), .5, 1.6, scale=6, rough=.8, bump=.6), sd + 9, 3, 4, .12, n=22)
    group(ob, (0, 0, 0), (-8, 14, 6), 1.04)


def kohle():
    m = mat('kohle', [(.3, (.006, .006, .008)), (.55, (.016, .016, .019)), (.8, (.050, .050, .058))], scale=4, stretch=(1, 3, 1), rough=.34, bump=.7, bscale=7, Coat_Weight=.35, Coat_Roughness=.2)
    ob = [klumpen((-.52, -.42, .10), .86, m, 3, 120, .5), klumpen((.66, -.55, -.05), .72, m, 8, 120, .5), klumpen((.06, .50, -.10), .80, m, 13, 120, .5), klumpen((.35, -.90, .75), .34, m, 17, 70, .5), klumpen((-1.12, -.92, .55), .24, m, 19, 60, .5)]
    group(ob, (0, .08, 0), (6, -10, 0), 1.0)


def barren(kind):
    c = BARREN[kind]
    m = mat('barren', [(.28, tuple(x * .62 for x in c)), (.52, c), (.78, tuple(min(1, x * 1.22 + .02) for x in c))], scale=2.2, rough=.30, metal=.95, bump=.22, bscale=5, ao=.6)

    def block(p, ry):
        L, H, B, k = 1.05, .52, .52, .16
        vs = [(s * (L - k * h), h * H, z * (B - k * h)) for h in (0, 1) for s, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        o = smooth_mod(obj('barren', vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], m), 0, .075)
        o.location, o.rotation_euler = p, (0, ry, 0)
        t = smooth_mod(box('praegung', (0, H - .005, 0), (1.05, .05, .42), m, .02), 0, .02)
        t.parent = o
        return o
    ob = [block((0, 0, -.62), .05), block((-.02, 0, .62), -.06), block((.04, .54, .02), .22)]
    show(ob, -32, 26)


def spitzhacke(kopf=None):
    """Kopf bei +Y, Stiel nach unten; dieselbe Form liegt der Figur in der Hand"""
    w = wood('hackenstiel', (1.30, 1.16, 1.0))

    def stiel(u, v):
        y = -1.60 + v * 3.0
        r = .10 + .035 * max(0, 1 - v * 8) + .02 * v
        return 1.15 * r * math.cos(u * TAU), y, .85 * r * math.sin(u * TAU)
    ob = [grid('stiel', stiel, 32, 60, w, wrapu=True)]
    ir = kopf or mat('hackeneisen', [(.3, (.13, .13, .14)), (.52, (.30, .305, .32)), (.76, (.54, .55, .57))], scale=4, rough=.4, metal=.9, bump=.3, bscale=9)
    attr_mix(ir, 'schneide', (.86, .88, .91), .22)

    def blatt(u, v):                             # v: linke Spitze … rechtes flaches Ende
        t = 2 * v - 1
        a = abs(t)
        x, y = 1.34 * t, 1.16 - .46 * a ** 2.1
        spitz = t < 0
        h = (.17 * (1 - a ** 3) + .012) if spitz else .17 - .125 * a ** 1.3
        b = (.15 * (1 - a ** 2.2) + .012) if spitz else .13 + .09 * a ** 2.5
        c, s = math.cos(-u * TAU), math.sin(-u * TAU)
        k = (abs(c) ** 3.2 + abs(s) ** 3.2) ** (-1 / 3.2)
        n = Vector((.46 * 2.1 * a ** 1.1 * (1 if t > 0 else -1) / 1.34, 1, 0)).normalized()
        return x + n.x * c * k * h, y + n.y * c * k * h, s * k * b, max(0, min(1, (a - .82) * 9))
    ob.append(grid('kopf', blatt, 40, 90, ir, wrapu=True, attrs=('schneide',)))
    ob += [box('haus', (0, 1.14, 0), (.36, .46, .36), ir, .05), box('keil', (0, 1.42, 0), (.09, .05, .16), wood('keil', (1.7, 1.5, 1.2)), .01)]
    ob += [lathe('wicklung', [(.128, -1.42 + i * .05) if i % 2 else (.140, -1.42 + i * .05) for i in range(12)], leather('griffband', (.16, .075, .035)), 36, 0)]
    return ob


def spitzhacke_icon():
    group(spitzhacke(), (.02, -.02, 0), (-10, 20, -34), .92)


# ---------------------------------------------------------------- Modelle für die Welt
def erzbrocken(k):
    """Großer Brocken am Boden: Stein in Haupt-, Erz in Akzentfarbe"""
    G = [((1.30, 1.05, 1.18), 41), ((1.55, .80, 1.25), 44), ((1.08, 1.42, 1.02), 47)][k]
    f = fels(G[1], G[0], 15, .07)
    e = mat('c2_erz', [(.28, (.34, .33, .32)), (.52, (.74, .73, .72)), (.78, (1, 1, 1))], scale=5, rough=.3, metal=.85, bump=.4, bscale=9)
    s = st1(1)
    ob = [ball('fels', lambda a, d: tuple(f(d) + Vector((0, .45, 0))), s, 60, 40)]
    for o in adern(f, e, G[1] + 2, 6, 4, .25, (0, .9, .35), 11, .26):
        o.location.y += .45
        ob.append(o)
    q = rnd(G[1])
    for i in range(3):
        a = i * 2.2 + q.uniform(0, 1)
        ob.append(klumpen((1.42 * math.cos(a), .10, 1.30 * math.sin(a)), q.uniform(.20, .32), s, 60 + i, 12))
    show(ob)


def schmelzofen():
    """Gemauerter Schachtofen: Feuerloch vorn, Schornstein, Blasebalg und Kohle daneben"""
    s, d = st1(1), st1(1, .72)
    rs = tri('russ', (.018, .013, .010), rough=1)
    ob, q = [ball('kern', lambda a, k: (k.x * .80, .95 + k.y * .95, k.z * .80), rs, 24, 16)], rnd(5)
    for r in range(8):                           # Steinlagen, nach oben enger
        y, R0 = .14 + r * .235, 1.02 - .048 * r - (.10 * max(0, r - 5))
        n = 11 if r < 6 else 9
        for i in range(n):
            a = (i + .5 * (r % 2)) * TAU / n
            if r in (1, 2, 3) and abs(math.atan2(math.sin(a - PI / 2), math.cos(a - PI / 2))) < .36:
                continue                         # Öffnung zeigt nach vorn (+Z)
            b = TAU * R0 / n * .94
            o = box('stein', (R0 * math.cos(a), y, R0 * math.sin(a)), (b * q.uniform(.94, 1.02), .222, .34 * q.uniform(.9, 1.12)), d if q.random() < .28 else s, .045, (0, PI / 2 - a, 0))
            ob.append(o)
    ob += [box('sturz', (0, 1.11, .98), (.98, .22, .34), d, .05), box('sockel', (0, .04, 0), (2.36, .10, 2.30), d, .04)]
    ob.append(lathe('schlot', [(.62, 1.95), (.50, 2.15), (.46, 2.75), (.56, 2.80), (.56, 2.95), (.40, 2.95), (.36, 2.4), (.001, 2.35)], s, 20, 0))
    # Glut im Feuerloch
    g = mat('glut_kohle', [(.3, (.9, .10, .008)), (.7, (1, .42, .05))], scale=5, bump=0, ao=0, rough=1, Emission_Color=(1, .28, .03, 1), Emission_Strength=1.5)
    ob += [klumpen((x, .30 + .05 * (i % 2), .70 + z), .13, g if i % 3 else rs, 80 + i, 12) for i, (x, z) in enumerate(((-.24, .1), (-.02, .2), (.22, .08), (-.12, -.05), (.12, -.03), (.02, .32)))]
    ob += flame((0, .34, .72), .62, .30, .4, 3)
    # Blasebalg rechts
    h, l = wood('balg', (.95, .8, .62), 0), leather('leder', (.17, .08, .04))
    ob += [box('b1', (1.18, .34, .30), (.10, .66, .72), h, .03, (0, 0, .28)), box('b2', (1.44, .36, .30), (.10, .66, .72), h, .03, (0, 0, -.22)), box('b3', (1.31, .34, .30), (.20, .52, .60), l, .06), tube('rohr', [(1.20, .10, .1), (.92, .20, -.05)], .055, iron())]
    k = tri('kohle', (.020, .020, .023), .4, 2.4, rough=.35, bump=.6)
    ob += [klumpen((-1.02 + q.uniform(-.22, .22), .13 + .12 * (i > 5), .92 + q.uniform(-.24, .20)), q.uniform(.11, .17), k, 90 + i, 12) for i in range(9)]
    bpy_light((0, .6, 2.0), 18, (1, .45, .12))
    show(ob, -24, 16)


BERGBAU = {
    'kohle': kohle, 'spitzhacke': spitzhacke_icon, **{k: (lambda k=k: erz(k)) for k in ERZ}, **{k: (lambda k=k: barren(k)) for k in BARREN},
}
WELT = {'m_smelter': schmelzofen}                # auch als Icon (Farbmaske wie bei den Möbeln)
ERZ3D = {f'm_erz_{i}': (lambda i=i: erzbrocken(i)) for i in range(3)}
