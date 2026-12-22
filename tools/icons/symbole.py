# Modelle für Menüs, Orte, Wetter, Casino und Hinweise
import trophaeen as T
from trophaeen import *
from natur import flame, solid as thick, stem
from ausruestung import house
prism = R.prism
PAPER = lambda: mat('pergament', [(.3, (.55, .40, .20)), (.55, (.80, .66, .42)), (.78, (.90, .79, .56))], scale=2.6, rough=.85, bump=.3, bscale=14)
INK = lambda: tri('tinte', (.05, .025, .015), rough=.7)
flat = lambda o, p=(0, 0, 0): (setattr(o, 'rotation_euler', (PI / 2, 0, 0)), setattr(o, 'location', p), o)[2]     # Drehkörper zur Kamera


def circle(r, n=60, a0=0, a1=TAU):
    return [(r * math.cos(a0 + (a1 - a0) * i / n), r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n)]


def star4(r, k=.16):
    return [((r if i % 2 == 0 else r * k * 1.5) * math.cos(i * PI / 4), (r if i % 2 == 0 else r * k * 1.5) * math.sin(i * PI / 4)) for i in range(8)]


def planks(w, h, n, m, z=0, d=.10, horizontal=False):
    ob, q = [], rnd(n)
    for i in range(n):
        c = -w / 2 + (i + .5) * w / n
        ob.append(box('brett', (0, c, z) if horizontal else (c, 0, z + .01 * q.normal()), (h, w / n * .95, d) if horizontal else (w / n * .95, h * q.uniform(.985, 1), d), m, .02))
    return ob


# ---------------------------------------------------------------- Zeichen und Hinweise
def mark(kind):
    g = gold()
    if kind == 'frage':
        ob = [tube('f', [(-.62, .62, 0), (-.50, 1.18, 0), (.05, 1.38, 0), (.62, 1.05, 0), (.58, .48, 0), (.10, .12, 0), (0, -.42, 0)], [.22, .23, .24, .25, .25, .23, .17], g, 24)]
    else:
        ob = [lathe('a', [(.001, 1.42), (.24, 1.36), (.33, 1.12), (.30, .75), (.19, -.05), (.14, -.42), (.001, -.48)], g)]
    ob.append(egg((0, -1.05, 0), (.29, .29, .27), g, n=48))
    group(ob, (0, 0, 0), (0, 20, -8), 1.0)


def warning():
    w = wood('schild', (1.25, 1.1, .9))
    r = tri('rot', (.52, .025, .015), .5, 1.3, scale=5, rough=.6, bump=.4)
    P = lambda s: [(0, 1.02 * s), (-1.22 * s, -.92 * s), (1.22 * s, -.92 * s)]
    ob = [prism('rand', P(1.12), .20, r, .07), prism('holz', P(.80), .26, w, .03)]
    d = INK()
    ob += [prism('strich', [(-.075, -.20), (.075, -.20), (.13, .42), (-.13, .42)], .32, d, .02), egg((0, -.45, .13), (.11, .11, .06), d, n=24)]
    ob += [rivet((x, y, .10), .07, BRASS()) for x, y in ((0, 1.0), (-1.08, -.86), (1.08, -.86))]
    group(ob, (0, -.02, 0), (-6, 16, -4), 1.08)


def bubble():
    p = PAPER()
    pts = []
    for i in range(80):
        a = -PI / 2 + .42 + i / 79 * (TAU - .62)
        c, s = math.cos(a), math.sin(a)
        k = (abs(c) ** 3.4 + abs(s) ** 3.4) ** (-1 / 3.4)
        pts.append((1.32 * c * k + .012 * math.sin(i * 2.1), .92 * s * k + .20 + .015 * math.sin(i * 1.7)))
    pts += [(-.62, -1.38)]
    ob = [prism('blase', pts, .16, p, .045)]
    d = INK()
    ob += [egg((x, .20, .09), (.17, .17, .07), d, n=30) for x in (-.62, 0, .62)]
    ob.append(tube('rand', [(x * .90, (y - .2) * .87 + .2, .085) for x, y in pts[4:78:3]], .02, tri('l', (.45, .25, .10))))
    group(ob, (0, .02, 0), (-6, 14, 0), 1.02)


def seal_x():
    w = tri('siegel', (.50, .010, .012), .55, 1.3, scale=2, rough=.28, bump=.12, Coat_Weight=.5)
    q = Vector((3, 1, 2))

    def f(u, v):
        a = u * TAU
        r = 1.28 * (1 + .07 * noise.noise(Vector((math.cos(a) * 1.6, math.sin(a) * 1.6, 0)) + q)) * v
        z = .20 * math.sqrt(max(0, 1 - max(0, v - .80) ** 2 / .04)) - .10 * (v < .70) + .02 * math.sin(v * 9)
        return r * math.cos(a), r * math.sin(a), z
    ob = [grid('siegel', f, 120, 70, w, wrapu=True)]
    ob += [box('kreuz', (0, 0, .15), (1.18, .24, .16), w, .06, (0, 0, s * PI / 4)) for s in (-1, 1)]
    group(ob, (0, 0, 0), (-14, 18, 0), 1.08)


def sparkle():
    m = mat('glanz', [(.3, (.95, .55, .10)), (.7, (1, .82, .36))], scale=3, rough=.2, metal=.6, bump=0, ao=0, Emission_Color=(1, .60, .14, 1), Emission_Strength=.75)
    ob = []
    for x, y, r in ((-.25, -.15, 1.15), (.88, .88, .58), (.80, -.95, .42), (-1.05, 1.02, .36)):
        n = 8
        vs = [(px, py, 0) for px, py in star4(r)] + [(0, 0, .26 * r), (0, 0, -.26 * r)]
        fs = [(i, (i + 1) % n, n) for i in range(n)] + [((i + 1) % n, i, n + 1) for i in range(n)]
        o = obj('stern', vs, fs, m, smooth=False)
        o.location = (x, y, 0)
        ob.append(smooth_mod(o, 0, .012))
    group(ob, (0, 0, 0), (0, 0, 6), 1.08)


# ---------------------------------------------------------------- Himmel und Wetter
def sun():
    g = gold()
    m = mat('sonne', [(.3, (.95, .42, .04)), (.55, (1, .64, .10)), (.78, (1, .84, .34))], scale=2.5, rough=.3, metal=.55, bump=.2, Emission_Color=(1, .52, .06, 1), Emission_Strength=.45)
    ob = [egg((0, 0, 0), (.72, .72, .36), m, n=70)]
    for i in range(16):
        a = i * TAU / 16
        if i % 2 == 0:
            pts = [(.80, .17), (.80, -.17), (1.48, 0)]
            o = prism('strahl', [(x, y) for x, y in reversed(pts)], .16, g, .045)
            o.rotation_euler = (0, 0, a)
        else:
            o = tube('welle', [(r * math.cos(a) - .09 * math.sin(k) * math.sin(a), r * math.sin(a) + .09 * math.sin(k) * math.cos(a), 0) for r, k in ((.80, 0), (.95, 1.6), (1.10, 3.1), (1.26, 4.7))], [.09, .085, .06, .015], g)
        ob.append(o)
    ob.append(ring('kranz', .78, .07, g))
    group(ob, (0, 0, 0), (-10, 16, 0), 1.0)


def moon(full):
    m = mat('mond', [(.3, (.44, .45, .50)), (.55, (.76, .76, .76)), (.78, (.95, .93, .86))], scale=1.8, rough=.85, bump=.35, bscale=9, Emission_Color=(.75, .80, 1, 1), Emission_Strength=.10)
    q = rnd(4)
    C = [(Vector(q.normal(0, 1, 3)).normalized(), q.uniform(.10, .30)) for _ in range(38)]

    def crater(p, n):
        h = 0
        for c, r in C:
            d = (n - c).length / r
            if d < 1.5:
                h += r * (.22 * math.exp(-((d - 1) / .16) ** 2) - .24 * max(0, 1 - d * d))
        return h
    if full:
        o = ball('mond', lambda a, d: tuple(d * 1.36 * (1 + .55 * crater(0, d))), m, 260, 180)
        return group([o], (0, 0, 0), (12, 20, 0), 1.0)

    def f(u, v):                       # Sichel: Querschnitt entlang eines Bogens
        t = (v - .5) * 2
        a = t * 2.05 + PI
        w = .62 * max(0, 1 - abs(t) ** 2.2) ** .85 + .004
        b = u * TAU
        rr = 1.0 + .42 * w * (1 - .0) - .26
        c = Vector((math.cos(a), math.sin(a), 0))
        p = c * rr + (c * math.cos(b) * .85 + Vector((0, 0, 1)) * math.sin(b) * .75) * w
        n = (p - c * .4).normalized()
        return tuple(p * (1 + .30 * crater(0, n)) + Vector((.42, 0, 0)))
    ob = [grid('sichel', f, 100, 200, m, wrapu=True)]
    g = gold('s')
    for x, y, r in ((.72, .42, .34), (.42, -.42, .20)):
        pts = [((r if i % 2 == 0 else r * .42) * math.sin(i * PI / 5), (r if i % 2 == 0 else r * .42) * math.cos(i * PI / 5)) for i in range(9, -1, -1)]
        o = prism('stern', pts, .14, g, .035)
        o.location = (x, y, .1)
        ob.append(o)
    group(ob, (.0, 0, 0), (0, 14, -22), 1.05)


def snowflake():
    m = mat('eis', [(.3, (.30, .58, .88)), (.55, (.62, .84, .98)), (.78, (.93, .98, 1))], scale=3, rough=.08, bump=.05, ao=.3, Coat_Weight=1, Emission_Color=(.35, .68, 1, 1), Emission_Strength=.22)
    ob = [prism('mitte', circle(.24, 6), .24, m, .05)]
    for i in range(6):
        k = [box('arm', (.78, 0, 0), (1.36, .13, .15), m, .045)]
        for x, L in ((.62, .42), (.98, .34), (1.26, .20)):
            for s in (-1, 1):
                k.append(box('ast', (x + L * .30, s * L * .42, 0), (L, .095, .12), m, .035, (0, 0, s * PI / 3.3)))
        e = prism('spitze', [(1.58, 0), (1.44, .09), (1.34, 0), (1.44, -.09)], .16, m, .03)
        ob.append(group(k + [e], (0, 0, 0), (0, 0, i * 60 + 30), .94))
    group(ob, (0, 0, 0), (-14, 20, 0), 1.0)


def cloud():
    m = mat('nebel', [(.3, (.50, .54, .60)), (.55, (.74, .77, .82)), (.78, (.92, .94, .97))], scale=1.6, rough=1, bump=.25, bscale=5, ao=.45, Subsurface_Weight=.3)
    ob, q = [], rnd(8)
    for x, y, r in ((-.75, .10, .52), (-.15, .38, .66), (.55, .20, .56), (1.02, -.08, .36), (-1.15, -.12, .34), (.15, -.10, .50)):
        ob.append(ball('w', lambda a, d, r=r: tuple(d * r * (1 + .12 * noise.noise(d * 2.5 + Vector((r * 9, 0, 0))) + .05 * noise.noise(d * 7))), m, 70, 50))
        ob[-1].location = (x, y, .1 * q.normal())
    for y, x0, x1, r in ((-.52, -1.35, 1.1, .13), (-.82, -.85, 1.42, .11), (-1.12, -1.2, .7, .09)):
        ob.append(tube('schwade', [(x0 + (x1 - x0) * t, y + .06 * math.sin(t * 9), .15) for t in np.linspace(0, 1, 9)], [.01] + [r * (1 + .2 * math.sin(i * 2)) for i in range(7)] + [.01], m, 16))
    group(ob, (0, .20, 0), (0, 0, 0), 1.0)


# ---------------------------------------------------------------- Zeit, Werkzeuge der Erkundung
def hourglass():
    w = wood('gestell', (1.3, 1.1, .9))
    gl = mat('glas', [(0, (.88, .95, .95)), (1, (.92, .98, .98))], rough=.03, bump=0, ao=0, Transmission_Weight=1, IOR=1.25)
    sa = tri('sand', (.80, .52, .20), .7, 1.25, scale=14, rough=.95, bump=.5, bscale=60)
    ob = [lathe('glas', [(.52, -1.05), (.60, -.85), (.55, -.50), (.28, -.18), (.075, 0), (.28, .18), (.55, .50), (.60, .85), (.52, 1.05)], gl, 80)]
    ob += [lathe('sand', [(.001, -1.04), (.50, -1.04), (.56, -.85), (.545, -.74), (.30, -.52), (.001, -.34)], sa, 60), lathe('sand2', [(.001, .10), (.24, .20), (.50, .48), (.52, .58), (.25, .50), (.001, .44)], sa, 60), tube('fall', [(0, .12, 0), (0, -.38, 0)], .022, sa)]
    for s in (-1, 1):
        ob.append(lathe('platte', [(.001, s * 1.05), (.86, s * 1.05), (.90, s * 1.12), (.84, s * 1.20), (.90, s * 1.28), (.80, s * 1.36), (.001, s * 1.36)], w))
    g = BRASS()
    for i in range(4):
        a = i * PI / 2 + .55
        ob.append(lathe('saeule', [(.075, -1.06), (.09, -.8), (.05, -.62), (.095, -.1), (.095, .1), (.05, .62), (.09, .8), (.075, 1.06)], g, 24))
        ob[-1].location = (.74 * math.cos(a), 0, .74 * math.sin(a))
    group(ob, (0, 0, 0), (12, 0, -10), 1.04)


def clock():
    w = wood('gehaeuse', (1.2, 1.0, .85))
    g = BRASS()
    z = tri('blatt', (.86, .80, .64), .85, 1.1, rough=.5, bump=.05)
    d = INK()
    ob = [flat(lathe('rand', [(.001, -.30), (1.20, -.30), (1.36, -.18), (1.38, .05), (1.28, .22), (1.12, .24), (1.06, .10), (.001, .10)], w)), flat(lathe('blatt', [(1.08, .12), (.001, .12)], z, 80, 0)), ring('reif', 1.09, .05, g, (0, 0, .15))]
    for i in range(12):
        a = i * TAU / 12
        ob.append(box('strich', (.88 * math.sin(a), .88 * math.cos(a), .13), (.085 if i % 3 == 0 else .05, .24 if i % 3 == 0 else .15, .03), d, .008, (0, 0, -a)))
    for a, L, k in ((-.95, .52, .10), (.62, .80, .075)):
        o = prism('zeiger', [(-k, 0), (0, -.16), (k, 0), (k * 1.5, L * .66), (0, L), (-k * 1.5, L * .66)], .04, steel('zeiger', .75), .008)
        o.location, o.rotation_euler = (0, 0, .19), (0, 0, -a)
        ob.append(o)
    ob += [egg((0, 0, .22), (.09, .09, .05), g, n=24), lathe('krone', [(.001, 1.32), (.14, 1.34), (.12, 1.44), (.17, 1.50), (.12, 1.58), (.001, 1.60)], g, 30)]
    group(ob, (0, -.08, 0), (-10, 18, 0), 1.0)


def spyglass():
    g, l = BRASS(), leather('leder', (.20, .065, .028))
    ob = [lathe('r1', [(.30, -1.55), (.46, -1.52), (.48, -1.42), (.44, -1.36), (.43, -.45), (.46, -.42), (.46, -.30), (.34, -.28)], g), lathe('l1', [(.445, -1.28), (.455, -1.26), (.445, -.52), (.435, -.50)], l), lathe('r2', [(.34, -.30), (.34, .50), (.38, .52), (.38, .62), (.26, .64)], g), lathe('r3', [(.26, .62), (.26, 1.35), (.33, 1.38), (.33, 1.50), (.18, 1.54), (.001, 1.50)], g)]
    k = lathe('linse', [(.40, -1.49), (.001, -1.56)], tri('linse', (.05, .16, .24), rough=.03, bump=0, Coat_Weight=1), 48, 0)
    group(ob + [k], (0, 0, 0), (20, 0, -48), .98)


def lens():
    g, w = BRASS(), wood('griff', (1.1, .9, .8))
    gl = mat('glas', [(.3, (.38, .60, .70)), (.7, (.66, .84, .90))], scale=.8, rough=.02, bump=0, ao=0, Coat_Weight=1, Emission_Color=(.5, .8, .9, 1), Emission_Strength=.12)
    ob = [flat(lathe('fass', [(.78, -.12), (.98, -.14), (1.03, 0), (.98, .14), (.78, .12), (.76, 0), (.78, -.12)], g), (0, .55, 0)), flat(lathe('linse', [(.001, -.10), (.45, -.08), (.80, -.02), (.80, .02), (.45, .08), (.001, .10)], gl), (0, .55, 0))]
    ob += [lathe('huelse', [(.10, -.45), (.15, -.50), (.14, -.72), (.19, -.76), (.17, -.86)], g, 40), lathe('griff', [(.12, -.82), (.17, -1.0), (.13, -1.25), (.18, -1.70), (.12, -1.85), (.001, -1.88)], w, 40)]
    group(ob, (.30, .30, 0), (-6, 14, 40), .88)


# ---------------------------------------------------------------- Papier, Schreiben, Brett
def board():
    w, p = wood('brett', (1.15, 1.0, .85), 0), PAPER()
    dk = wood('rahmen', (.75, .65, .55))
    ob = planks(2.0, 2.35, 4, w, 0, .14, True)
    ob += [box('pf', (s * 1.10, -.15, 0), (.20, 2.75, .24), dk, .04) for s in (-1, 1)] + [box('dach', (s * .68, 1.22, .05), (1.55, .16, .50), dk, .04, (0, 0, -s * .30)) for s in (-1, 1)]
    q = rnd(3)
    for x, y, r, a, b in ((-.48, .35, .08, .72, .88), (.46, .42, -.10, .66, .72), (-.40, -.55, -.05, .66, .62), (.45, -.45, .12, .74, .80)):
        k = [box('zettel', (0, 0, 0), (a, b, .025), p, .005)]
        k += [box('zeile', (-.04 * (i % 2), b * .30 - i * .13, .02), (a * (.72 - .12 * (i % 3)), .035, .012), INK(), 0) for i in range(4)]
        k.append(egg((0, b / 2 - .08, .04), (.055, .055, .045), tri('nagel', (.55, .03, .02), rough=.3), n=14))
        ob.append(group(k, (x, y, .10), (0, 0, math.degrees(r)), 1))
    group(ob, (0, .02, 0), (-4, 18, 0), .98)


def calendar():
    p, r = PAPER(), tri('kopf', (.46, .025, .018), .6, 1.3, rough=.6)
    ob = [box('blatt', (0, -.12, -.03 * i - .02), (2.1, 2.35, .03), p, .01, (0, 0, .012 * i)) for i in range(4)] + [box('kopf', (0, .86, .02), (2.1, .42, .05), r, .01)]
    d = INK()
    for i in range(4):
        for j in range(5):
            m = tri('m', (.60, .03, .02)) if (i, j) == (1, 3) else d
            ob.append(box('tag', (-.76 + j * .38, .38 - i * .38, .01), (.22, .22, .02), m if (i, j) == (1, 3) else tri('f', (.52, .36, .18)), .01))
    g = BRASS()
    ob.append(tube('stab', [(-1.22, 1.12, .02), (1.22, 1.12, .02)], .075, wood('stab', (.8, .7, .6), 0)))
    ob += [egg((s * 1.27, 1.12, .02), (.11, .11, .11), g, n=20) for s in (-1, 1)]
    ob.append(tube('schnur', [(-1.05, 1.15, 0), (0, 1.55, 0), (1.05, 1.15, 0)], .028, TWINE()))
    group(ob, (0, -.08, 0), (-6, 18, -4), 1.0)


def quill():
    """Tintenfass mit Schreibfeder"""
    gl = tri('glas', (.03, .05, .11), .5, 2.4, rough=.08, bump=.03, Coat_Weight=1)
    ob = [lathe('fass', [(.001, -1.35), (.70, -1.35), (.80, -1.22), (.80, -.70), (.62, -.48), (.34, -.40), (.32, -.22), (.42, -.18), (.42, -.08), (.28, -.06), (.26, -.30)], gl), lathe('tinte', [(.27, -.16), (.001, -.16)], INK(), 30, 0)]
    ob.append(lathe('ring', [(.33, -.38), (.38, -.36), (.38, -.26), (.33, -.24)], BRASS()))
    f = mat('fahne', [(.32, (.45, .42, .38)), (.5, (.78, .75, .70)), (.68, (.95, .93, .90))], scale=2.2, rough=.7, bump=.1)
    attr_mix(f, 'strahl', (.38, .35, .32))
    L = spline([(.02, -.40, 0), (.18, .10, .05), (.45, .70, .08), (.95, 1.50, 0)])
    for s in (-1, 1):
        def g(u, v, s=s):
            t = .30 + .70 * v
            p, d = L(t), Vector(L(min(1, t + .01)) - L(t - .01)).normalized()
            n = Vector((-d.y, d.x, 0)) * s
            w = .34 * math.sin(PI * min(1, .10 + .90 * v ** .8)) ** .6 * (1 - .5 * math.exp(-((v - (.42 if s > 0 else .62)) / .02) ** 2))
            b = Vector(p) + n * w * u + d * .5 * u * w
            return b.x, b.y, b.z + .06 * math.sin(u * 2) - .01 * math.cos(v * 40 * TAU) * u, .5 * ((v * 40) % 1 < .22)
        ob.append(thick(grid('fahne', g, 16, 280, f, attrs=('strahl',)), .015))
    ob.append(tube('kiel', [tuple(L(t) + (0, 0, .03)) for t in np.linspace(0, .98, 12)], [.045 - .036 * i / 11 for i in range(12)], tri('kiel', (.75, .62, .42), rough=.4)))
    group(ob, (-.22, -.05, 0), (12, 0, 4), 1.0)


def folder():
    l, p = leather('mappe', (.24, .10, .04)), PAPER()
    ob = [box('hinten', (0, .02, -.10), (2.35, 1.80, .08), l, .05), box('lasche', (-.62, .98, -.10), (.85, .30, .08), l, .05)]
    ob += [box('papier', (.04 * i - .05, .10 + .035 * i, -.03 + .03 * i), (2.1, 1.65, .02), p, .005, (0, 0, .02 * (i - 1))) for i in range(3)]
    ob.append(box('vorn', (0, -.16, .12), (2.40, 1.50, .09), l, .05, (-.13, 0, 0)))
    b = hide_dark('band')
    ob += [box('band', (0, -.16, .18), (.16, 1.54, .04), b, .015, (-.13, 0, 0)), box('schn', (0, .02, .22), (.34, .30, .05), BRASS(), .03, (-.13, 0, 0)), box('loch', (0, .02, .245), (.18, .15, .03), b, .01, (-.13, 0, 0))]
    group(ob, (0, -.05, 0), (-8, 18, -4), 1.06)


def books():
    ob, p = [], PAPER()
    for i, (c, w, h, r) in enumerate((((.30, .035, .025), 2.3, .46, .05), ((.03, .12, .20), 2.0, .40, -.10), ((.06, .17, .06), 2.1, .36, .08))):
        l = leather('l%d' % i, c)
        y = -.92 + (0, .44, .83)[i]
        k = [box('seiten', (.06, 0, 0), (w - .16, h * .74, 1.36), p, .02), box('o', (0, h / 2 - .03, 0), (w, .07, 1.5), l, .02), box('u', (0, -h / 2 + .03, 0), (w, .07, 1.5), l, .02), box('r', (-w / 2 + .03, 0, 0), (.08, h, 1.5), l, .03)]
        k += [box('b', (x, 0, .752), (.07, h * 1.02, .03), BRASS(), .01) for x in (-w * .34,)] if 0 else []
        ob.append(group(k, (0, y, 0), (0, math.degrees(r) * 3, 0), 1))
    l = leather('l', (.36, .20, .04))
    k = [box('s', (.03, 0, 0), (.36, 1.45, 1.0), p, .02), box('a', (-.21, 0, 0), (.07, 1.6, 1.12), l, .02), box('b', (.21, 0, 0), (.07, 1.6, 1.12), l, .02), box('c', (0, 0, .56), (.48, 1.6, .08), l, .03)]
    k += [box('g', (0, y, .60), (.50, .06, .04), gold(), .01) for y in (-.5, .5)]
    ob.append(group(k, (.22, .72, .0), (0, 0, -66), .92))
    group(ob, (0, -.02, 0), (20, -24, 0), 1.06)


# ---------------------------------------------------------------- Orte und Handel
def scales():
    g = BRASS()
    ob = [lathe('fuss', [(.001, -1.42), (.72, -1.42), (.74, -1.32), (.45, -1.22), (.16, -1.10), (.10, -.8), (.13, -.6), (.075, -.4), (.075, .80), (.14, .92), (.10, 1.05), (.16, 1.18), (.10, 1.34), (.001, 1.40)], g)]
    a = .10
    ob.append(tube('balken', [(-1.18, .86 - a, 0), (-.7, 1.02 - a * .6, 0), (0, .95, .0), (.7, 1.02 + a * .6, 0), (1.18, .86 + a, 0)], [.05, .065, .10, .065, .05], g))
    for s in (-1, 1):
        x, y = s * 1.18, .84 + a * s
        for k in range(3):
            b = k * TAU / 3 + .5
            ob.append(tube('kette', [(x, y, 0), (x + .50 * math.cos(b), y - 1.12, .50 * math.sin(b))], .018, g, 6))
        ob += [lathe('schale', [(.001, -.20), (.30, -.16), (.50, -.04), (.55, .04), (.52, .05), (.28, -.10), (.001, -.14)], g, 60)]
        ob[-1].location = (x, y - 1.14, 0)
        for i in range(5 if s < 0 else 3):
            c = flat(lathe('m', [(.001, -.03), (.16, -.03), (.17, 0), (.16, .03), (.001, .03)], gold('m'), 24, 0))
            c.rotation_euler, c.location = (.1 * i, 0, .1), (x + .16 * math.cos(i * 2.4), y - 1.18 + .055 * i, .16 * math.sin(i * 2.4))
            ob.append(c)
    group(ob, (0, .02, 0), (14, 16, 0), .88)


def anvil():
    m = tri('amboss', (.10, .105, .115), .4, 2.6, scale=4, rough=.38, metal=.9, bump=.3, bscale=12)
    prof = [(-.55, -.95), (.55, -.95), (.55, -.75), (.32, -.60), (.26, -.30), (.42, -.10), (.80, -.02), (.80, .32), (-.62, .32), (-.62, .10), (-.36, -.08), (-.26, -.30), (-.32, -.60), (-.55, -.75)]
    ob = [prism('amboss', prof, .85, m, .05), horn('horn', [(-.55, .16, 0), (-.95, .18, 0), (-1.45, .28, 0)], lambda v: .24 * (1 - v) ** .7 + .01, m, 40)]
    w = wood('klotz', (1.0, .9, .8))
    ob.append(lathe('klotz', [(.001, -1.55), (.86, -1.55), (.88, -1.0), (.84, -.95), (.001, -.95)], w))
    ob.append(lathe('reif', [(.885, -1.36), (.92, -1.34), (.92, -1.20), (.885, -1.18)], steel('r', .5), 80, 0))
    st, h = steel('kopf', .25), wood('stiel', (1.4, 1.2, 1))
    k = [box('kopf', (0, .62, 0), (.88, .38, .38), st, .06), tube('stiel', [(0, -.75, 0), (0, .85, 0)], .085, h)]
    ob.append(group(k, (.38, 1.02, .30), (10, 0, 58), 1.0))
    group(ob, (.05, -.02, 0), (12, -20, 0), .82)


def crate():
    w, d = wood('kiste', (1.35, 1.2, 1.0), 0), wood('leiste', (.95, .85, .72))
    st = steel('nagel', .5)
    ob = []

    def side():
        k = planks(1.8, 1.9, 5, w, .90, .10, True)
        k += [box('l', (s * .84, 0, .98), (.24, 1.92, .10), d, .02) for s in (-1, 1)] + [box('q', (0, s * .84, .985), (1.5, .24, .09), d, .02) for s in (-1, 1)]
        k += [box('schraeg', (0, 0, .975), (1.98, .22, .07), d, .02, (0, 0, .78))]
        k += [egg((a * .84, b * .84, 1.05), (.04, .04, .03), st, n=10) for a in (-1, 1) for b in (-1, 1)]
        return group(k, (0, 0, 0), (0, 0, 0), 1)
    for r in ((0, 0, 0), (0, 90, 0), (0, -90, 0), (-90, 0, 0)):
        e = side()
        ob.append(group([e], (0, 0, 0), r, 1))
    group(ob, (0, -.04, 0), (28, -36, 0), .84)


def chest(open_=True):
    w = wood('truhe', (1.0, .85, .72), 0)
    g = BRASS()
    dk = DARK()
    ob = [box('boden', (0, -.62, 0), (2.3, 1.0, 1.4), w, .04), box('innen', (0, -.13, 0), (2.08, .05, 1.2), dk, 0)]
    ob += [box('band', (x, -.62, 0), (.20, 1.04, 1.46), g, .03) for x in (-.98, 0, .98)] + [box('rand', (0, -.17, .70), (2.36, .13, .08), g, .02)]

    def lid(u, v):
        a = PI * u
        return (v - .5) * 2.3, .62 * math.sin(a), .70 * math.cos(a)
    L = [thick(grid('deckel', lid, 40, 20, w), .09)]
    for x in (-.98, 0, .98):
        L.append(thick(grid('band', lambda u, v, x=x: (x + (v - .5) * .20, .655 * math.sin(PI * u), .74 * math.cos(PI * u)), 40, 6, g), .04))
    L += [thick(grid('s', lambda u, v, s=s: (s * 1.13, .62 * v * math.sin(PI * u), .70 * (2 * u - 1) * (1 - 0 * v) * -1 if v > .5 else .70 * math.cos(PI * u)), 30, 2, w), .06) for s in ()]
    ob.append(group([group(L, (0, 0, .70), (0, 0, 0), 1)], (0, -.12, -.70), (-62, 0, 0), 1))
    q = rnd(5)
    c = gold('m')
    for i in range(70):
        x, z = q.uniform(-.92, .92), q.uniform(-.48, .56)
        o = lathe('m', [(.001, -.025), (.15, -.025), (.165, 0), (.15, .025), (.001, .025)], c, 20, 0)
        o.location, o.rotation_euler = (x, -.06 + .20 * (1 - (x / 1.0) ** 2) * (1 - (z / .8) ** 2) + .05 * q.random(), z), (q.normal() * .4, 0, q.normal() * .4)
        ob.append(o)
    ob += [egg((-.35, .18, .30), (.13, .11, .13), tri('rubin', (.60, .01, .03), rough=.06, Coat_Weight=1), n=10), egg((.42, .17, .28), (.12, .10, .12), tri('smaragd', (.02, .42, .08), rough=.06, Coat_Weight=1), n=10)]
    ob += [box('schloss', (0, -.30, .76), (.36, .42, .08), g, .05), egg((0, -.28, .81), (.06, .06, .02), dk, n=16)]
    group(ob, (0, -.12, 0), (24, -22, 0), 1.02)


def castle():
    s = stone('mauer', (.34, .32, .29))
    s2 = stone('mauer2', (.26, .245, .225))
    d = DARK()
    r = tri('dach', (.32, .045, .030), .5, 1.6, scale=8, rough=.8, bump=.6, bscale=20)
    ob = [box('front', (0, -.72, .2), (2.0, 1.0, .4), s, .03)]
    ob += [box('zinne', (x, -.12, .32), (.22, .22, .18), s, .02) for x in np.linspace(-.84, .84, 5)]

    def tower(x, z, h, w, roof):
        k = [lathe('turm', [(w * 1.10, -1.22), (w, -1.05), (w, h - .20), (w * 1.18, h - .10), (w * 1.18, h + .06), (.001, h + .06)], s2, 40, 0)]
        if roof:
            k.append(lathe('dach', [(w * 1.32, h + .02), (w * .75, h + .42), (.03, h + 1.0), (.001, h + 1.02)], r, 40, 0))
        else:
            k += [box('z', (w * 1.05 * math.cos(a), h + .14, w * 1.05 * math.sin(a)), (.16, .20, .16), s2, .02, (0, -a, 0)) for a in np.arange(0, TAU, TAU / 8)]
        k += [box('fenster', (.0, h - .52, w * .99), (.10, .26, .05), d, .03)]
        for o in k:
            o.location = (o.location.x + x, o.location.y, o.location.z + z)
        return k
    ob += tower(-1.02, .25, .10, .36, True) + tower(1.02, .25, .10, .36, True) + tower(0, -.55, .55, .50, False) + tower(-.52, -.75, .35, .30, True) + tower(.56, -.80, .20, .30, True)
    ob += [prism('tor', [(-.26, -1.22), (.26, -1.22), (.26, -.75)] + [(.26 * math.cos(a), -.75 + .26 * math.sin(a)) for a in np.linspace(.2, PI - .2, 10)] + [(-.26, -.75)], .06, d, .01)]
    ob[-1].location = (0, 0, .41)
    ob += [tube('gitter', [(x, -1.2, .45), (x, -.58, .45)], .018, steel('g', .6), 6) for x in (-.14, 0, .14)]
    ob += [tube('mast', [(0, .6, -.55), (0, 1.55, -.55)], .025, s2), thick(grid('fahne', lambda u, v: (.62 * u, 1.50 - .38 * v + .05 * math.sin(u * 7), -.55 + .06 * math.sin(u * 7)), 24, 8, tri('fahne', (.55, .03, .025), rough=.8)), .02)]
    group(ob, (0, -.12, 0), (14, -20, 0), 1.0)


def chapel():
    s, r, d = stone('wand', (.52, .47, .39)), tri('dach', (.12, .14, .19), .5, 1.8, scale=8, rough=.7, bump=.6, bscale=20), DARK()
    g = gold()
    ob = [box('schiff', (.25, -.70, -.35), (1.30, 1.15, 1.9), s, .02), prism('giebel', [(-.40, -.13), (.90, -.13), (.25, .55)], 1.9, s, .01)]
    ob[-1].location = (0, 0, -.35)
    for k in (-1, 1):
        ob.append(box('dach', (.25 + k * .40, .22, -.33), (1.10, .08, 2.08), r, .02, (0, 0, -k * .808)))
    ob += [box('turm', (-.62, -.30, .35), (.72, 1.95, .72), s, .02), lathe('helm', [(.62, .66), (.40, .95), (.05, 1.62), (.001, 1.66)], r, 4, 0)]
    ob[-1].location, ob[-1].rotation_euler = (-.62, 0, .35), (0, PI / 4, 0)
    ob += [box('kreuz', (-.62, 1.72, .35), (.055, .42, .055), g, .01), box('kreuz2', (-.62, 1.78, .35), (.26, .055, .055), g, .01)]
    arch = lambda w, h: [(-w, 0), (w, 0), (w, h)] + [(w * math.cos(a), h + w * 1.5 * math.sin(a)) for a in np.linspace(.2, PI - .2, 9)] + [(-w, h)]
    gl = mat('fenster', [(0, (.95, .55, .14)), (1, (1, .7, .25))], rough=.3, bump=0, ao=0, Emission_Color=(1, .5, .12, 1), Emission_Strength=.9)
    for p, w, h, m in (((.42, -1.27, .61), .20, .42, d), ((.42, -.08, .61), .11, .12, gl), ((-.62, .10, .72), .12, .24, d), ((-.62, -.70, .72), .09, .25, gl)):
        o = prism('oeffnung', arch(w, h), .05, m, .008)
        o.location = p
        ob.append(o)
    ob.append(egg((-.62, .28, .74), (.09, .10, .05), g, n=16))
    group(ob, (0, -.12, 0), (12, -24, 0), .92)


def stall():
    w = wood('holz', (1.2, 1.05, .9))
    r, c = tri('rot', (.50, .025, .020), .6, 1.4, scale=7, rough=.9, bump=.3, bscale=50), tri('hell', (.80, .72, .56), .7, 1.15, scale=7, rough=.9, bump=.3, bscale=50)
    ob = [box('theke', (0, -.72, .30), (2.3, .75, .70), w, .03), box('platte', (0, -.32, .32), (2.5, .10, .90), w, .03)]
    ob += [tube('pf', [(s * 1.12, -1.25, z), (s * 1.12, .75, z)], .07, w) for s in (-1, 1) for z in (.62, -.55)]
    n = 8
    for i in range(n):
        x0, x1 = -1.38 + i * 2.76 / n, -1.38 + (i + 1) * 2.76 / n
        ob.append(thick(grid('plane', lambda u, v, x0=x0, x1=x1: (x0 + (x1 - x0) * u, 1.32 - .72 * v ** 1.2 if v < .82 else 1.32 - .72 * .82 ** 1.2 - (v - .82) * 1.5 * (1 + .55 * math.sin(PI * u)), -.62 + 1.75 * min(v, .84)), 12, 30, r if i % 2 else c), .04))
    ob += [egg((x, -.18 + .06 * (i % 2), z), (.13, .125, .13), m, n=20) for i, (x, z, m) in enumerate([(-.95 + .22 * (k % 4), .62 - .20 * (k // 4), tri('a', (.60, .02, .015), rough=.25)) for k in range(8)] + [(.05 + .2 * (k % 3), .60 - .2 * (k // 3), tri('b', (.75, .42, .03), rough=.4)) for k in range(6)])]
    ob += [lathe('krug', [(.001, -.27), (.16, -.27), (.22, -.10), (.13, .10), (.16, .18)], N.clay(), 30)]
    ob[-1].location = (.92, 0, .45)
    group(ob, (0, -.02, 0), (16, -20, 0), .92)


def door():
    w, s = wood('tuer', (1.05, .9, .78)), stone('stein', (.36, .34, .31))
    ir = steel('band', .65)
    A = [(.92 * math.cos(a), .45 + .92 * math.sin(a)) for a in np.linspace(0, PI, 26)]
    ob = [prism('blatt', [(-.92, -1.40), (.92, -1.40)] + A, .16, w, .02)]
    ob += [box('fuge', (x, -.1, .085), (.022, 2.5 - 1.2 * abs(x) ** 2, .012), DARK(), 0) for x in (-.55, -.18, .18, .55)]
    q = rnd(2)
    for i in range(9):
        a = (i + .5) * PI / 9
        ob.append(box('bogen', (1.10 * math.cos(a), .45 + 1.10 * math.sin(a), .02), (.36, .375, .42), s, .05, (0, 0, a)))
    ob += [box('st', (k * 1.10, .22 - i * .46, .02), (.36 * q.uniform(.95, 1.05), .43, .42), s, .05) for k in (-1, 1) for i in range(4)]
    for y in (.35, -.85):
        ob += [box('b', (-.12, y, .11), (1.50, .15, .05), ir, .02), egg((.62, y, .11), (.12, .12, .04), ir, n=16)] + [egg((x, y, .15), (.045, .045, .035), ir, n=10) for x in (-.7, -.35, 0, .35)]
    ob += [ring('griff', .17, .035, BRASS(), (.60, -.36, .16)), egg((.60, -.18, .13), (.07, .07, .06), BRASS(), n=16)]
    group(ob, (0, -.02, 0), (-6, 20, 0), .88)


def window():
    w = wood('rahmen', (1.1, .95, .8))
    gl = mat('scheibe', [(.3, (.95, .52, .12)), (.7, (1, .74, .30))], scale=1.5, rough=.2, bump=.1, ao=0, Coat_Weight=1, Emission_Color=(1, .50, .12, 1), Emission_Strength=.55)
    ld = steel('blei', .6)
    ob = [box('glas', (0, 0, -.02), (1.9, 2.3, .04), gl, 0)] + [box('r', (s * 1.02, 0, 0), (.24, 2.6, .26), w, .04) for s in (-1, 1)] + [box('q', (0, s * 1.22, 0), (2.3, .24, .28), wood('q', (1.1, .95, .8), 0), .04) for s in (-1, 1)] + [box('m', (0, 0, .03), (.12, 2.3, .16), w, .03), box('bank', (0, -1.40, .14), (2.6, .15, .55), wood('b', (1, .85, .7), 0), .04)]
    for k in range(-7, 8):
        for s in (-1, 1):
            c = k * .42
            P = [(x, s * x * 1.15 + c) for x in np.linspace(-.92, .92, 60) if abs(s * x * 1.15 + c) < 1.12]
            if len(P) > 3:
                ob.append(tube('blei', [(P[0][0], P[0][1], .02), (P[-1][0], P[-1][1], .02)], .022, ld, 6))
    group(ob, (0, .06, 0), (-4, 20, 0), 1.0)


def signpost():
    w = wood('pfosten', (1.1, .95, .8))
    b = wood('schild', (1.35, 1.2, 1.0), 0)
    ob = [box('pf', (0, -.1, 0), (.22, 2.9, .22), w, .04), lathe('kappe', [(.17, 1.33), (.17, 1.40), (.001, 1.58)], w, 4, 0)]
    d = INK()
    for y, s, L, r in ((.85, 1, 1.35, .05), (.25, -1, 1.25, -.06), (-.35, 1, 1.05, -.04)):
        pts = [(-.35, -.20), (L - .25, -.20), (L, 0), (L - .25, .20), (-.35, .20)]
        pts = pts if s > 0 else [(-x, y_) for x, y_ in reversed(pts)]
        k = [prism('schild', pts, .12, b, .025)] + [box('schrift', (s * (.02 + .23 * i), .0 + .03 * (i % 2), .07), (.13, .10 + .05 * (i % 2), .015), d, 0) for i in range(4)] + [egg((s * -.05 - .0, .10, .07), (.04, .04, .03), steel('n', .5), n=10)]
        ob.append(group(k, (0, y, .15), (0, 0, math.degrees(r)), 1))
    ob.append(ball('erde', lambda a, k: ((lambda t: (k.x * .62 * t, max(-.2, k.y) * .24 * t - 1.52, k.z * .5 * t))(1 + .2 * noise.noise(k * 3))), stone('e', (.20, .16, .11)), 60, 40))
    group(ob, (-.02, .08, 0), (4, 12, 0), .92)


def flag():
    p = tri('stange', (.30, .17, .08), scale=4, stretch=(5, .6, 5), rough=.7, bump=.4)
    c = tri('tuch', (.52, .022, .025), .55, 1.45, scale=4, rough=.85, bump=.3, bscale=60)
    attr_mix(c, 'gold', (.85, .55, .14))

    def f(u, v):
        w = 1.0 if u < .72 else 1
        y = 1.18 - 1.35 * v
        cut = .35 * (1 - abs(2 * v - 1))
        x = -.72 + (2.05 - cut) * u
        e = 1 if (v < .07 or v > .93 or (x + .72) > 2.05 - cut - .10) else 0
        d = math.hypot((u - .42) * 2.1, (v - .5) * 1.35)
        e = max(e, 1 if .24 < d < .31 else 0)
        return x, y + .09 * math.sin(u * 6) * u, .16 * math.sin(u * 7 + v * .8) * (.3 + u), e
    ob = [thick(grid('tuch', f, 110, 70, c, attrs=('gold',)), .025), tube('stange', [(-.78, -1.62, 0), (-.78, 1.36, 0)], .07, p), lathe('spitze', [(.09, 1.32), (.12, 1.38), (.05, 1.44), (.10, 1.52), (.001, 1.78)], gold(), 30)]
    ob[-1].location = (-.78, 0, 0)
    group(ob, (.06, -.10, 0), (0, -12, -8), .88)


def tomb():
    s = stone('grab', (.40, .39, .37))
    A = [(.80 * math.cos(a), .42 + .80 * math.sin(a)) for a in np.linspace(0, PI, 26)]
    ob = [prism('stein', [(-.80, -1.15), (.80, -1.15)] + A, .42, s, .05)]
    d = tri('gravur', (.09, .085, .08), rough=1)
    ob += [box('k1', (0, .50, .21), (.15, .95, .03), d, .01), box('k2', (0, .68, .21), (.62, .15, .03), d, .01)] + [box('z', (0, -.25 - .22 * i, .21), (.85 - .2 * i, .07, .03), d, .01) for i in range(2)]
    ob.append(ball('erde', lambda a, k: ((lambda t: (k.x * 1.30 * t, max(-.15, k.y) * .32 * t - 1.18, k.z * .75 * t + .15))(1 + .15 * noise.noise(k * 3))), tri('moos', (.10, .13, .03), rough=1, bump=1), 90, 50))
    b = ob[-1]
    ob.append(fur(b, 3500, .20, (.05, .10, .015), (.32, .44, .10), -.9, 2, lambda c: c.y > -1.15))
    group(ob, (0, -.04, 0), (6, -18, 0), 1.06)


def chainlink():
    ir = steel('eisen', .45)
    ob = []

    def link(p, rz, tilt, L=.42, r=.24, t=.085):
        P = [(L * .55 * k + r * math.cos(a), r * math.sin(a), 0) for k, a0, a1 in ((1, -PI / 2, PI / 2), (-1, PI / 2, 1.5 * PI)) for a in np.linspace(a0, a1, 9)]
        o = tube('glied', P + P[:2], t, ir)
        o.rotation_euler = (tilt, 0, 0)
        return group([o], p, (0, 0, rz), 1)
    L = spline([(-1.12, .30, 0), (-.55, .95, 0), (.15, 1.02, .05), (.70, .62, .05), (.98, .05, 0)])
    for i in range(6):
        t = .06 + i * .175
        p, d = L(t), L(min(1, t + .02)) - L(max(0, t - .02))
        ob.append(link(tuple(p), math.degrees(math.atan2(d[1], d[0])), (.45 if i % 2 else PI / 2 + .35), .34, .19, .07))
    for x, y in ((-1.02, -.48), (.88, -.72)):       # Handschellen
        k = lathe('schelle', [(.50, -.20), (.60, -.18), (.62, 0), (.60, .18), (.50, .20), (.48, 0), (.50, -.20)], ir, 60)
        k2 = [box('steg', (.62, 0, 0), (.20, .30, .18), ir, .04), rivet((.74, 0, 0), .06, ir, (1, 0, 0)), box('st2', (-.62, 0, 0), (.16, .30, .14), ir, .04)]
        ob.append(group([k] + k2, (x, y, 0), (32, 20, 0), 1.0))
    group(ob, (.05, .02, 0), (0, 0, 0), .96)


def bell():
    g = BRASS()
    ob = [lathe('glocke', [(.001, .95), (.30, .92), (.48, .72), (.56, .20), (.68, -.35), (.95, -.82), (1.06, -.98), (1.02, -1.08), (.90, -1.02), (.60, -.45)], g, 96), egg((.12, -1.12, .12), (.22, .24, .22), steel('kloeppel', .4), n=30), tube('st', [(0, -.3, 0), (.10, -1.0, .1)], .06, steel('k', .4))]
    for y, r in ((-.42, .705), (.55, .515), (-.70, .865)):
        k = ring('zier', r, .032, g, (0, y, 0))
        k.rotation_euler = (PI / 2, 0, 0)
        ob.append(k)
    ob += [ring('oese', .19, .07, g, (0, 1.10, 0)), box('joch', (0, 1.36, 0), (1.5, .24, .30), wood('joch', (1, .85, .7), 0), .06)]
    group(ob, (0, -.12, 0), (8, 14, -10), .98)


def cup():
    g = gold()
    ob = [lathe('pokal', [(.001, -1.40), (.62, -1.40), (.66, -1.30), (.44, -1.16), (.18, -1.02), (.12, -.72), (.22, -.60), (.12, -.48), (.24, -.34), (.62, -.10), (.82, .35), (.86, .95), (.92, 1.05), (.88, 1.10), (.80, 1.02), (.74, .40), (.001, -.10)], g), lathe('wein', [(.79, .78), (.001, .78)], tri('wein', (.28, .006, .03), rough=.08, Coat_Weight=1), 40, 0)]
    for s in (-1, 1):
        ob.append(tube('henkel', [(s * .84, .82, 0), (s * 1.30, .90, 0), (s * 1.34, .40, 0), (s * .98, .05, 0), (s * .66, .02, 0)], [.06, .075, .08, .07, .05], g))
    for i in range(10):
        a = i * TAU / 10
        ob.append(egg((.855 * math.cos(a), .60, .855 * math.sin(a)), (.085, .11, .05) if abs(math.cos(a)) < .5 else (.05, .11, .085), gem_mat(((.75, .005, .05), (.02, .13, .72))[i % 2]), n=14))
    group(ob, (0, .12, 0), (14, 10, -4), 1.04)


def trident():
    g = gold()
    ob = [tube('stab', [(0, -1.75, 0), (0, .35, 0)], .075, g), lathe('knauf', [(.075, .15), (.17, .22), (.17, .34), (.075, .42)], g, 30), egg((0, -1.78, 0), (.13, .13, .13), g, n=20)]
    tip = lambda x, y: prism('spitze', [(x, y + .42), (x - .16, y), (x - .06, y + .03), (x - .06, y - .1), (x + .06, y - .1), (x + .06, y + .03), (x + .16, y)], .10, g, .025)
    ob += [tube('m', [(0, .3, 0), (0, 1.25, 0)], .07, g), tip(0, 1.30)]
    for s in (-1, 1):
        ob += [tube('z', [(0, .42, 0), (s * .35, .45, 0), (s * .56, .72, 0), (s * .56, 1.10, 0)], .068, g), tip(s * .56, 1.12)]
    ob.append(egg((0, .28, .15), (.12, .12, .08), gem_mat((.02, .25, .70)), n=20))
    group(ob, (0, -.0, 0), (0, 20, -32), .92)


def sigil():
    """Siegelstein: leuchtender Kristall in Steinfassung"""
    s = stone('fassung', (.22, .22, .24))
    c = mat('siegel', [(.3, (.02, .20, .60)), (.55, (.06, .50, .95)), (.78, (.45, .85, 1))], scale=1.6, rough=.06, bump=0, ao=0, Coat_Weight=1, Emission_Color=(.05, .45, 1, 1), Emission_Strength=.55)
    ob = [smooth_mod(prism('stein', [(x * (1 + .04 * math.sin(i * 5)), y * (1 + .04 * math.cos(i * 3))) for i, (x, y) in enumerate(circle(1.42, 8, PI / 8, PI / 8 + TAU))], .42, s, .09), 0)]
    vs = [(.66 * math.cos(i * PI / 4), .66 * math.sin(i * PI / 4), .20) for i in range(8)] + [(.40 * math.cos(i * PI / 4 + PI / 8), .40 * math.sin(i * PI / 4 + PI / 8), .46) for i in range(8)]
    fs = [tuple(range(8, 16))] + [(i, (i + 1) % 8, i + 8) for i in range(8)] + [((i + 1) % 8, (i + 1) % 8 + 8, i + 8) for i in range(8)]
    ob += [obj('kristall', vs, fs, c, smooth=False), ring('reif', .72, .08, steel('r', .35), (0, 0, .21))]
    gl = T.glow('rune', (.10, .55, 1), 2.0)
    for i in range(8):
        a = i * PI / 4 + PI / 8
        x, y = 1.05 * math.cos(a), 1.05 * math.sin(a)
        ob += [box('rune', (x, y, .215), (.05, .30, .02), gl, .005, (0, 0, a - PI / 2)), box('rune', (x + .06 * math.cos(a), y + .06 * math.sin(a), .215), (.17, .045, .02), gl, .005, (0, 0, a - PI / 2 + (.6 if i % 2 else -.6)))]
    group(ob, (0, 0, 0), (-14, 20, 0), 1.02)


def diamond():
    m = mat('diamant', [(.3, (.30, .70, .92)), (.55, (.62, .90, 1)), (.78, (.95, 1, 1))], scale=1.2, rough=.03, bump=0, ao=0, Coat_Weight=1, Emission_Color=(.30, .75, 1, 1), Emission_Strength=.22)
    n = 8
    rg = lambda r, y, o: [(r * math.cos((i + o) * TAU / n), y, r * math.sin((i + o) * TAU / n)) for i in range(n)]
    vs = rg(.72, .85, .5) + rg(1.28, .38, 0) + rg(1.30, .28, 0) + [(0, -1.28, 0)]
    fs = [tuple(reversed(range(n)))] + [(i, (i + 1) % n, (i + 1) % n + n) for i in range(n)] + [(i, (i + 1) % n + n, i + n) for i in range(n)] + [(i + n, (i + 1) % n + n, (i + 1) % n + 2 * n, i + 2 * n) for i in range(n)] + [(i + 2 * n, (i + 1) % n + 2 * n, 3 * n) for i in range(n)]
    o = smooth_mod(obj('stein', vs, fs, m, smooth=False), 0, .012)
    group([o], (0, .10, 0), (24, 12, -8), 1.08)


def candle():
    g = BRASS()
    wx = tri('wachs', (.88, .78, .56), .8, 1.1, rough=.45, Subsurface_Weight=.3)
    ob = [lathe('teller', [(.001, -1.35), (.70, -1.35), (.98, -1.20), (1.06, -1.05), (1.02, -1.02), (.90, -1.14), (.30, -1.22), (.32, -.98), (.38, -.92), (.32, -.88)], g), ring('griff', .24, .06, g, (1.22, -1.08, 0)), lathe('kerze', [(.29, -1.2), (.29, .10), (.25, .18), (.12, .12), (.001, .12)], wx, 48)]
    for a, L in ((.9, .75), (1.9, .42), (2.7, .60)):
        x, z = .28 * math.cos(a), .28 * math.sin(a)
        ob += [tube('tropf', [(x * .8, .16, z * .8), (x, .05, z), (x * 1.03, .1 - L, z * 1.03)], [.07, .075, .06], wx), egg((x * 1.04, .08 - L, z * 1.04), (.07, .09, .07), wx, n=14)]
    ob.append(tube('docht', [(0, .1, 0), (.01, .30, 0)], .025, INK()))
    ob += flame((0, .20, 0), 1.25, .29, .3, 0)
    group(ob, (-.10, .02, 0), (14, 0, 0), 1.0)
    bpy_light((0, .9, 1.4), 22, (1, .55, .2))


# ---------------------------------------------------------------- Casino, Musik, Kunst
def cards(kind):
    p = tri('karte', (.86, .80, .66), .85, 1.08, scale=3, rough=.5, bump=.08)
    red, blk = tri('rot', (.60, .015, .015), rough=.5), INK()

    def pip(k, x, y, s, m, r=0):
        o = {'herz': lambda: [((.62 * math.sin(t) ** 3) * s * 1.1, (.52 * math.cos(t) - .20 * math.cos(2 * t) - .08 * math.cos(3 * t)) * s) for t in np.linspace(TAU, 0, 40, endpoint=False)],
             'pik': lambda: [((.62 * math.sin(t) ** 3) * s * 1.1, -(.52 * math.cos(t) - .20 * math.cos(2 * t) - .08 * math.cos(3 * t)) * s + .1 * s) for t in np.linspace(0, TAU, 40, endpoint=False)],
             'karo': lambda: [(0, -.62 * s), (.42 * s, 0), (0, .62 * s), (-.42 * s, 0)]}[k]()
        q = [prism('pip', o, .02, m, 0)]
        if k == 'pik':
            q.append(prism('st', [(-.16 * s, -.62 * s), (.16 * s, -.62 * s), (0, -.1 * s)], .02, m, 0))
        return group(q, (x, y, .025), (0, 0, r), 1)
    ob = []
    C = [('herz', red, 24, -.55, -.10), ('karo', red, 4, -.02, .06), ('pik', blk, -18, .55, .0)] if kind == 'karten' else [('rueck', None, 14, -.35, 0), ('pik', blk, -10, .30, .04)]
    for i, (k, m, r, x, y) in enumerate(C):
        z = -.14 + .09 * i
        c = [box('karte', (0, 0, 0), (1.42, 2.05, .035), p, .012)]
        if k == 'rueck':
            c.append(box('r', (0, 0, .02), (1.22, 1.85, .02), red, .01))
            c += [prism('m', star4(.24, .35), .02, gold(), 0) for _ in range(6)]
            for j, o in enumerate(c[2:]):
                o.location = (-.32 + .64 * (j % 2), -.55 + .55 * (j // 2), .035)
        else:
            c += [pip(k, 0, 0, .85, m), pip(k, -.52, .78, .22, m), pip(k, .52, -.78, .22, m, 180)]
        ob.append(group(c, (x, y, z), (0, 0, r), 1))
    group(ob, (0, 0, 0), (-8, 16, 0), 1.0)


def dice():
    b, d = tri('elfenbein', (.86, .78, .60), .8, 1.1, scale=3, rough=.3, bump=.05, Coat_Weight=.5), INK()
    ob = []
    for p, r, s, F in (((-.42, -.32, 0), (24, 32, 6), .74, (5, 3, 6)), ((.68, .52, -.35), (30, -28, -14), .60, (2, 4, 1))):
        k = [smooth_mod(box('w', (0, 0, 0), (2, 2, 2), b, .26), 0)]
        P = {1: [(0, 0)], 2: [(-1, 1), (1, -1)], 3: [(-1, 1), (0, 0), (1, -1)], 4: [(-1, 1), (1, 1), (-1, -1), (1, -1)], 5: [(-1, 1), (1, 1), (-1, -1), (1, -1), (0, 0)], 6: [(-1, 1), (-1, 0), (-1, -1), (1, 1), (1, 0), (1, -1)]}
        for n, f in zip(F, (lambda a, c: ((a, c, .99), (1, 1, .25)), lambda a, c: ((.99, c, a), (.25, 1, 1)), lambda a, c: ((a, .99, c), (1, .25, 1)))):
            for a, c in P[n]:
                q, e = f(a * .5, c * .5)
                k.append(egg(q, tuple(.17 * x for x in e), d, n=20))
            for a, c in P[n if F[1] != n else 6]:
                if f(0, 0)[0][0] > .5:
                    q, e = f(a * .5, c * .5)
                    k.append(egg((-q[0], q[1], q[2]), tuple(.17 * x for x in e), d, n=20))
        ob.append(group(k, p, r, s))
    group(ob, (0, 0, 0), (0, 0, 0), 1.0)


def roulette():
    w, g = wood('kessel', (.95, .75, .62), 0), gold()
    red, blk, gr = tri('rot', (.52, .012, .012), rough=.3, Coat_Weight=.4), tri('schwarz', (.018, .018, .022), rough=.3, Coat_Weight=.4), tri('gruen', (.01, .30, .05), rough=.3)
    ob = [lathe('kessel', [(.001, -.30), (1.20, -.30), (1.46, -.05), (1.48, .12), (1.36, .16), (1.18, .02), (1.05, -.04)], w)]
    n = 24
    for i in range(n):
        a0, a1 = i * TAU / n, (i + 1) * TAU / n
        m = gr if i == 0 else (red if i % 2 else blk)
        ob.append(grid('fach', lambda u, v, a0=a0, a1=a1: ((.62 + .48 * v) * math.cos(a0 + (a1 - a0) * u), -.12 + .10 * v, (.62 + .48 * v) * math.sin(a0 + (a1 - a0) * u)), 5, 5, m, smooth=False))
        ob.append(tube('steg', [(.64 * math.cos(a0), -.08, .64 * math.sin(a0)), (1.10 * math.cos(a0), .02, 1.10 * math.sin(a0))], .016, g, 6))
    ob.append(lathe('mitte', [(.64, -.12), (.50, -.02), (.22, .10), (.16, .22), (.20, .34), (.10, .46), (.001, .50)], g))
    ob += [tube('kreuz', [(-.42 * math.cos(a), .30, -.42 * math.sin(a)), (.42 * math.cos(a), .30, .42 * math.sin(a))], .035, g) for a in (.5, .5 + PI / 2)]
    ob += [egg((.42 * math.cos(a), .30, .42 * math.sin(a)), (.07, .07, .07), g, n=14) for a in (.5, .5 + PI / 2, .5 + PI, .5 - PI / 2)]
    ob.append(egg((.80 * math.cos(1.1), .02, .80 * math.sin(1.1)), (.085, .085, .085), tri('kugel', (.90, .88, .82), rough=.1, Coat_Weight=1), n=20))
    group(ob, (0, .0, 0), (52, 0, 0), 1.0)


def slots():
    w, g = wood('kasten', (.95, .65, .5)), gold()
    p = tri('walze', (.86, .80, .66), .85, 1.08, rough=.4)
    ob = [box('kasten', (0, -.12, 0), (2.0, 2.3, .8), w, .08), prism('krone', [(-1.0, 1.0), (1.0, 1.0)] + [(1.0 * math.cos(a), 1.0 + .48 * math.sin(a)) for a in np.linspace(.1, PI - .1, 16)], .6, w, .05), box('rahmen', (0, .10, .38), (1.80, .92, .12), g, .05)]
    ob += [box('spalt', (0, .10, .43), (1.60, .74, .05), DARK(), .01)]
    for i, x in enumerate((-.52, 0, .52)):
        ob.append(grid('walze', lambda u, v, x=x: (x + (v - .5) * .47, .10 + .36 * math.sin((u - .5) * 2.4), .28 + .22 * math.cos((u - .5) * 2.4)), 20, 4, p))
        k = [N.egg((-.06, -.03, 0), (.085, .085, .06), tri('k', (.60, .01, .015), rough=.15, Coat_Weight=1), n=16), N.egg((.08, -.08, 0), (.085, .085, .06), tri('k', (.60, .01, .015), rough=.15, Coat_Weight=1), n=16), stem([(-.06, .04, 0), (.03, .20, 0)], .016), stem([(.08, 0, 0), (.03, .20, 0)], .016)]
        ob.append(group(k, (x, .10, .52), (0, 0, 0), 1.15))
    ob += [box('fach', (0, -.98, .42), (1.30, .30, .22), g, .05), box('f2', (0, -.96, .50), (1.10, .16, .12), DARK(), .02)]
    ob += [flat(lathe('m', [(.001, -.03), (.13, -.03), (.14, 0), (.13, .03), (.001, .03)], gold('m'), 20, 0), (x, -.90, .56)) for x in (-.32, -.05, .28)]
    ob += [tube('hebel', [(1.02, -.10, .1), (1.28, -.05, .1), (1.34, .35, .15), (1.34, .82, .2)], .06, steel('h', .2)), egg((1.34, .95, .2), (.17, .17, .17), tri('kugel', (.60, .012, .015), rough=.12, Coat_Weight=1), n=30), egg((0, 1.20, .30), (.18, .18, .08), gem_mat((.75, .005, .05)), n=20)]
    group(ob, (-.12, -.05, 0), (6, -18, 0), .96)


def lute():
    w, d = wood('laute', (1.7, 1.3, .9)), wood('hals', (.75, .6, .5))
    O = [(0, .55), (-.18, .45), (-.50, .05), (-.76, -.45), (-.72, -.95), (-.40, -1.28), (0, -1.38)]
    pts = O + [(-x, y) for x, y in reversed(O[1:-1])]
    L = spline(pts + [pts[0]])
    out = [tuple(L(t)[:2]) for t in np.linspace(0, 1, 60, endpoint=False)]
    ob = [prism('decke', out, .34, w, .10), tube('rand', [(x * .97, y * .97 - .01, .16) for x, y in out + out[:2]], .035, d)]
    ob += [flat(lathe('loch', [(.001, .0), (.24, .0)], DARK(), 40, 0), (0, -.42, .185)), ring('ros', .26, .035, d, (0, -.42, .18)), box('steg', (0, -1.0, .20), (.62, .09, .07), d, .02), box('hals', (0, 1.00, .06), (.24, 1.35, .16), d, .03)]
    ob.append(group([box('kopf', (0, .26, 0), (.32, .56, .14), d, .03)] + [tube('wirbel', [(-.30, y, .0), (.30, y, 0)], .035, BONE()) for y in (.12, .28, .44)], (0, 1.62, .0), (-38, 0, 0), 1))
    s = tri('saite', (.86, .78, .60), rough=.3)
    ob += [tube('s', [(x * 1.5, -1.0, .245), (x, 1.62, .165)], .009, s, 5) for x in (-.09, -.045, 0, .045, .09)] + [box('bund', (0, .55 + .2 * i, .15), (.25, .022, .02), BRASS(), 0) for i in range(5)]
    group(ob, (.06, -.10, 0), (0, 18, -36), .88)


def palette():
    w = wood('palette', (1.7, 1.4, 1.1), 0)
    pts = []
    for i in range(70):
        a = i * TAU / 70
        r = 1.32 * (1 - .28 * math.exp(-((a - 5.3) / .32) ** 2))
        pts.append((r * math.cos(a), .92 * r * math.sin(a)))
    ob = [prism('brett', pts, .13, w, .04), flat(lathe('loch', [(.001, 0), (.17, 0)], DARK(), 30, 0), (.42, -.42, .07))]
    for i, c in enumerate(((.62, .015, .012), (.85, .30, .01), (.88, .66, .04), (.04, .34, .05), (.02, .12, .55), (.30, .03, .42))):
        a = .55 + i * .56
        ob.append(ball('farbe', lambda k, d, i=i: tuple(Vector((d.x * .23, d.y * .20, d.z * .12)) * (1 + .22 * noise.noise(d * 2 + Vector((i * 5, 0, 0))))), tri('f%d' % i, c, .8, 1.2, rough=.12, bump=0, Coat_Weight=1), 40, 26))
        ob[-1].location = (.92 * math.cos(a), .60 * math.sin(a) + .02, .09)
    h, f = wood('stiel', (1.1, .5, .4)), tri('borste', (.10, .055, .03), .5, 2, scale=8, rough=.9, bump=.6)
    k = [lathe('stiel', [(.001, -1.35), (.05, -1.30), (.085, -.7), (.075, .30)], h, 24), lathe('zwinge', [(.08, .28), (.11, .34), (.12, .66), (.11, .70)], steel('z', .1), 24), lathe('borste', [(.11, .68), (.17, .92), (.12, 1.20), (.001, 1.42)], f, 30), lathe('spitze', [(.158, 1.02), (.125, 1.22), (.001, 1.45)], tri('b', (.02, .12, .60), rough=.12, Coat_Weight=1), 30)]
    ob.append(group(k, (.25, -.10, .34), (12, 0, -42), 1.05))
    group(ob, (0, 0, 0), (-10, 14, 0), 1.0)


def painting():
    g = gold()
    ob = [box('r', (s * 1.18, 0, 0), (.30, 2.2, .24), g, .07) for s in (-1, 1)] + [box('q', (0, s * .95, 0), (2.66, .30, .24), g, .07) for s in (-1, 1)]
    ob += [egg((a * 1.18, b * .95, .12), (.20, .20, .10), g, n=20) for a in (-1, 1) for b in (-1, 1)]
    P = lambda n, c, **k: tri(n, c, .75, 1.3, scale=6, rough=.55, bump=.35, bscale=16, **k)
    ob.append(grid('himmel', lambda u, v: (-1.05 + 2.1 * u, -.82 + 1.64 * v, 0), 4, 4, P('h', (.36, .52, .68))))
    hill = lambda f, z, m: grid('huegel', lambda u, v: (-1.05 + 2.1 * u, -.82 + (f(u) + .82) * v, z), 60, 4, m)
    ob += [hill(lambda u: .12 + .42 * abs(math.sin(u * 5.2 + .5)) ** 1.4 * (1 - .3 * u), .012, P('b', (.30, .34, .42))), hill(lambda u: -.12 + .14 * math.sin(u * 5), .024, P('g', (.13, .28, .06))), hill(lambda u: -.45 + .10 * math.sin(u * 4 + 2), .036, P('g2', (.24, .34, .06)))]
    ob.append(flat(lathe('sonne', [(.001, 0), (.17, 0)], P('s', (.95, .62, .16)), 30, 0), (.55, .52, .01)))
    ob += [ball('baum', lambda a, d: (d.x * .20, d.y * .26, d.z * .03), P('t', (.05, .16, .03)), 24, 16), box('st', (-.60, -.42, .045), (.05, .26, .01), P('s2', (.14, .07, .03)), 0)]
    ob[-2].location = (-.60, -.14, .05)
    group(ob, (0, 0, 0), (-6, 20, 0), 1.0)


def lemon():
    m = tri('zitrone', (.90, .62, .03), .75, 1.12, scale=3, rough=.35, bump=.25, bscale=26, Coat_Weight=.5)

    def f(a, d):
        t = abs(d.y)
        return d.x * .92, d.y * 1.05 + math.copysign(.30 * t ** 9, d.y), d.z * .92
    g = green('blatt', (.05, .20, .02))
    ob = [ball('z', f, m, 90, 90), leaf((0, 1.22, .05), .25, 1.05, .30, g, .2, .3), stem([(0, 1.2, 0), (.03, 1.42, 0)], .06)]
    group(ob, (-.14, -.12, 0), (14, 0, -38), .95)


def snail():
    b = tri('schnecke', (.42, .30, .17), .5, 1.6, scale=4, rough=.35, bump=.5, bscale=16, Coat_Weight=.5)
    s = tri('haus', (.46, .19, .06), .4, 1.9, scale=3, rough=.3, bump=.15, Coat_Weight=.7)
    attr_mix(s, 'band', (.13, .045, .015))

    def body(u, v):
        x = -1.45 + 2.75 * v
        up = max(0, v - .72) / .28
        r = .28 * math.sin(PI * min(1, .05 + .90 * v ** .55)) ** .6 * (1 - .25 * up) + .03
        a = u * TAU
        cy = -.92 + .95 * up ** 1.3
        return x - .16 * up, cy + r * (math.sin(a) if up > .1 else max(-.55, math.sin(a))), r * 1.15 * math.cos(a)

    def shell(u, v):
        t = v * 3.1
        k = .86 * math.exp(-.46 * t)
        a = -t * TAU / 1.0 * .72 + 3.9
        c = Vector((math.cos(a), math.sin(a), 0)) * k * .92
        r = k * .62
        b_ = u * TAU
        n = c.normalized()
        p = c + n * r * math.cos(b_) + Vector((0, 0, r * 1.02 * math.sin(b_) + .42 * (1 - math.exp(-.46 * t))))
        return p.x - .22, p.y + .02, p.z, 1 if abs(math.sin(b_ * 1.0)) > .93 or abs(math.cos(b_)) > .97 else 0
    ob = [grid('leib', body, 50, 100, b, wrapu=True), grid('haus', shell, 60, 260, s, wrapu=True, attrs=('band',))]
    for z, k in ((.13, 1), (-.13, .9)):
        ob += [tube('f', [(1.12, .12, z), (1.22, .45, z * 1.4), (1.34, .70 * k, z * 1.9)], [.055, .04, .035], b), egg((1.35, .74 * k, z * 1.9), (.07, .07, .07), INK(), n=14)]
    group(ob, (.02, .16, 0), (8, 16, 0), 1.0)


SYMBOLE = {
    'ausrufezeichen': lambda: mark('ausruf'), 'fragezeichen': lambda: mark('frage'), 'warnung': warning, 'sprechblase': bubble, 'verboten': seal_x, 'glanz': sparkle,
    'sonne': sun, 'mond': lambda: moon(False), 'vollmond': lambda: moon(True), 'schneeflocke': snowflake, 'nebel': cloud, 'sanduhr': hourglass, 'uhr': clock, 'fernrohr': spyglass, 'lupe': lens,
    'auftragsbrett': board, 'kalender': calendar, 'tintenfass': quill, 'mappe': folder, 'buecher': books, 'waage': scales, 'amboss': anvil, 'kiste': crate, 'truhe': chest,
    'burg': castle, 'kapelle': chapel, 'marktstand': stall, 'tuer': door, 'fenster': window, 'wegweiser': signpost, 'fahne': flag, 'grabstein': tomb, 'ketten': chainlink, 'glocke': bell, 'pokal': cup,
    'dreizack': trident, 'siegelstein': sigil, 'diamant': diamond, 'kerze': candle, 'karten': lambda: cards('karten'), 'karte_verdeckt': lambda: cards('verdeckt'), 'wuerfel': dice, 'roulette': roulette, 'spielautomat': slots,
    'laute': lute, 'farbpalette': palette, 'gemaelde': painting, 'zitrone': lemon, 'schnecke': snail,
}
