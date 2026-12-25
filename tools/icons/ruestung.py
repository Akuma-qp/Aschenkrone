# Aschenkrone – Modelle für Rüstungen und Schmuck. Wird von render.py geladen.
# Stoff und Leder sind hell und neutral: core.js färbt sie im Spiel in der Farbe des Sets ein.
import ausruestung as A
from ausruestung import *
from ausruestung import R

DARK = lambda: mat('innen', [(0, (.012, .009, .007)), (1, (.03, .022, .018))], rough=1, bump=0, ao=0)
plate = lambda n='platte': mat(n, [(.3, (.36, .37, .39)), (.55, (.62, .64, .67)), (.8, (.82, .84, .87))], scale=4, rough=.34, metal=.85, bump=.2, bscale=12, ao=.6)
hide = lambda n='leder': mat(n, [(.28, (.30, .24, .18)), (.5, (.58, .48, .37)), (.74, (.80, .70, .57))], scale=3.2, rough=.6, bump=.35, bscale=26, ao=.75)
hide_dark = lambda n='lederd': mat(n, [(.28, (.13, .10, .075)), (.5, (.26, .20, .15)), (.74, (.38, .31, .24))], scale=3.2, rough=.6, bump=.35, bscale=26)
cloth = lambda n='stoff': mat(n, [(.3, (.52, .50, .47)), (.55, (.72, .70, .66)), (.8, (.84, .82, .78))], scale=3, rough=.92, bump=.35, bscale=60, ao=.8)
interp = lambda t, *k: float(np.interp(t, [a for a, _ in k], [b for _, b in k]))
PI = math.pi


def solid(o, t=.05, off=-1):
    m = o.modifiers.new('d', 'SOLIDIFY')
    m.thickness, m.offset = t, off
    return o


def fur(o, n, L, dark, light, droop=.5, seed=1, where=None):
    """Fellbüschel als feine Spitzen auf die Oberfläche von o setzen."""
    rng = np.random.default_rng(seed)
    me = o.data
    ps = [p for p in me.polygons if where is None or where(p.center)]
    w = np.array([p.area for p in ps])
    vs, fs, tone = [], [], []
    for i in rng.choice(len(ps), n, p=w / w.sum()):
        p = ps[i]
        c = [me.vertices[k].co for k in p.vertices]
        a, b = rng.random(2)
        q = c[0].lerp(c[1], a).lerp(c[-1].lerp(c[2 % len(c)], a), b)
        no = p.normal
        d = (no + Vector((0, -droop, 0)) + Vector(rng.normal(0, .28, 3))).normalized()
        s = d.cross(Vector(rng.normal(0, 1, 3))).normalized() * .026
        l = L * rng.uniform(.6, 1.25)
        k = len(vs)
        t = rng.random()
        mid = q + d * l * .55 + Vector((0, -.03, 0))
        vs += [q - s, q + s, mid + s * .7, mid - s * .7, q + d * l + Vector((0, -droop * l * .35, 0))]
        fs += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]
        tone += [t * .3, t * .3, t * .7 + .1, t * .7 + .1, min(1, t + .25)]
    m = mat('fell', [(0, dark), (1, dark)], rough=.85, bump=0, ao=.5)
    attr_mix(m, 'ton', light)
    f = obj('fell', vs, fs, m, attrs={'ton': tone})
    f.parent, f.location, f.rotation_euler = o.parent, o.location, o.rotation_euler
    return f


WOLF = ((.13, .11, .09), (.72, .66, .58))


def torso(name, m, ws, ds, y0, y1, n=2.6, fold=None, attrs=(), nu=140, nv=90):
    """Oberkörper aus Breiten- und Tiefenverlauf (v: 0 unten, 1 oben)"""
    def f(u, v):
        a = u * TAU
        c, s = math.cos(a), math.sin(a)
        k = (abs(c) ** n + abs(s) ** n) ** (-1 / n)
        x, z = interp(v, *ws) * c * k, interp(v, *ds) * s * k
        y = y0 + (y1 - y0) * v
        r = fold(x, y, z, a, v) if fold else (0,)
        q = 1 + r[0]
        return (x * q, y, z * q) + tuple(r[1:])
    return grid(name, f, nu, nv, m, wrapu=True, attrs=attrs)


def rivet(p, r=.045, m=None, d=None):
    o = lathe('niete', [(r, 0), (r * .85, r * .6), (.001, r * .85)], m or BRASS(), 14)
    o.location, o.rotation_euler = p, Vector(d or (0, 0, 1)).to_track_quat('Y', 'Z').to_euler()
    return o


# ---------------------------------------------------------------- Helme
def greathelm():
    m, br, dk = plate(), BRASS(), DARK()

    def f(u, v):
        a = u * TAU
        c, s = math.cos(a), math.sin(a)
        y = -1.05 + 2.05 * min(1, v / .8)
        r = interp(v, (0, .86), (.35, .8), (.7, .84), (.8, .8), (.88, .62), (1, .001))
        if v > .8:
            y = 1.0 + .2 * math.sin((v - .8) / .2 * PI / 2)
        keel = 1 + .13 * max(0, s) ** 6
        return .92 * r * c, y - (.22 * max(0, s) ** 3 if v == 0 else 0), r * s * keel * 1.04
    ob = [grid('helm', f, 120, 90, m, wrapu=True)]
    zf = lambda x: .92 * math.sqrt(max(0, 1 - (x / .82) ** 2)) + .02
    # Sehschlitz und Messingkreuz folgen der Wölbung
    for s in (-1, 1):
        pts = [(s * x, .28, zf(x) - .015) for x in np.linspace(.13, .66, 10)]
        ob += [tube('schlitz', pts, .062, dk), tube('rand', [(x, y + .1, z) for x, y, z in pts], .03, br), tube('rand', [(x, y - .1, z) for x, y, z in pts], .03, br)]
        for i in range(3):
            for j in range(4):
                x = s * (.22 + i * .15)
                ob.append(rivet((x, -.25 - j * .16, zf(abs(x)) - .01), .036, dk))
    ob.append(tube('steg', [(0, y, .95 + .07 * (y > -.9)) for y in np.linspace(-1.05, .95, 12)], .075, br))
    ob += [rivet((s * x, y, zf(x) + .0), .045, br) for s in (-1, 1) for x in (.35, .62) for y in (.82, -.93)]
    o = ring('reif', .8, .045, br, (0, .98, 0))
    o.rotation_euler, o.scale = (PI / 2, 0, 0), (.92, 1.06, 1)
    ob.append(o)
    group(ob, (0, -.05, 0), (12, -28, 0), 1.0)


def feather(p, a, L, m, w=.16, bend=.35):
    def f(u, v):
        b = w * math.sin(min(1, v * 2.5 + .1) * PI / 2) * math.sqrt(max(0, 1 - max(0, (v - .55) / .45) ** 2)) * (1 + .06 * math.sin(v * 70))
        x, y = v * L, (u - .5) * 2 * b + bend * v * v
        return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), .05 * (1 - (2 * u - 1) ** 2)
    o = solid(grid('feder', f, 12, 60, m), .015)
    k = tube('kiel', [f(.5, v)[:2] + (.07,) for v in np.linspace(0, .97, 10)], [.028 - .02 * i / 9 for i in range(10)], mat('kiel', [(0, (.6, .5, .36)), (1, (.85, .76, .6))], rough=.5))
    for q in (o, k):
        q.location = p
    return [o, k]


def cap():
    m = hide()

    def f(u, v):
        a = u * TAU
        c, s = math.cos(a), math.sin(a)
        r = interp(v, (0, .92), (.3, .84), (.62, .6), (.85, .3), (1, .001))
        y = -.35 + 1.15 * v ** .85
        lean = .5 * max(0, v - .25) ** 1.4
        k = 1 + .05 * math.sin(a * 3 + v * 7) * v
        return r * c * k - lean, y - .2 * max(0, v - .7), .8 * r * s * k
    ob = [grid('kappe', f, 100, 60, m, wrapu=True)]

    def brim(u, v):
        a = u * TAU
        c, s = math.cos(a), math.sin(a)
        r = .9 + .42 * v * (1 + .55 * max(0, c) ** 2)
        return r * c, -.36 - .05 * v + .34 * v * max(0, -c) + .2 * v * v * abs(s), .82 * r * s
    ob.append(solid(grid('krempe', brim, 100, 20, hide('kr'), wrapu=True), .05))
    b = ring('band', .92, .075, hide_dark(), (0, -.27, 0))
    b.rotation_euler, b.scale = (PI / 2, 0, 0), (1, .84, 1.2)
    ob.append(b)
    fm = mat('feder', [(.35, (.50, .10, .05)), (.5, (.80, .22, .10)), (.7, (.92, .42, .22))], scale=3, stretch=(2, 9, 1), rough=.75, bump=.4)
    ob += feather((.25, -.2, .74), math.radians(128), 1.65, fm, .2, -.4)
    ob.append(rivet((.27, -.22, .8), .1, BRASS()))
    group(ob, (.0, -.12, 0), (18, -18, 4), 1.0)


def furhat():
    m = hide('l')

    def f(u, v):
        a = u * TAU
        r = .92 * math.cos(v * PI / 2) ** .55 if v < 1 else 0
        return r * math.cos(a), -.1 + .95 * math.sin(v * PI / 2), .9 * r * math.sin(a)
    top = grid('muetze', f, 70, 34, m, wrapu=True)

    def band(u, v):
        a, b = u * TAU, v * TAU
        r = .98 + .17 * math.cos(b)
        return r * math.cos(a), -.18 + .3 * math.sin(b), .92 * r * math.sin(a)
    bd = grid('rand', band, 80, 20, m, wrapu=True, wrapv=True)
    ob = [top, bd, fur(bd, 27000, .27, *WOLF, .3, 2)]
    for s in (-1, 1):   # Ohrklappen
        def flap(u, v, s=s):
            a, b = u * TAU, (v - .5) * PI
            return s * .92 + .13 * math.cos(a) * math.cos(b), -.72 + .52 * math.sin(b), .1 + .36 * math.sin(a) * math.cos(b)
        fl = grid('klappe', flap, 40, 30, m, wrapu=True)
        ob += [fl, fur(fl, 3500, .2, *WOLF, .7, 4 + s), tube('band', [(s * .95, -1.15, .1), (s * .9, -1.35, .2), (s * .98, -1.6, .16)], .035, hide_dark())]
    ob.append(tube('naht', [(0, -.1 + .97 * math.sin(t), .92 * math.cos(t) ** .55) for t in np.linspace(.35, 1.5, 12)], .022, TWINE()))
    group(ob, (0, .3, 0), (16, -20, 0), .98)


def hood():
    m = cloth()

    def f(u, v):
        # u: 0..1 von der linken über die hintere zur rechten Kante; v: unten → Scheitel
        a = PI / 2 + math.radians(40) + u * (TAU - math.radians(80))
        t = v
        r = interp(t, (0, 1.2), (.14, .86), (.3, .8), (.55, .82), (.78, .66), (.92, .34), (1, .02))
        y = interp(t, (0, -1.15), (.3, -.45), (.6, .35), (.85, .95), (1, 1.12))
        fold = .05 * math.sin(a * 9 + 2 * fb(a, t, 1)) * max(0, .45 - t) * 2.4 + .025 * fb(math.cos(a) * 2, t * 3, math.sin(a) * 2)
        o = min(u, 1 - u)
        fwd = .28 * math.exp(-o * 16) * min(1, t * 2.4)
        return r * math.cos(a) * (1 + fold), y, r * math.sin(a) * (1 + fold) * .95 + fwd
    h = grid('kapuze', f, 130, 90, m)
    ob = [solid(h, .06, 1)]
    for uu in (0, 1):
        ob.append(tube('saum', [f(uu, v) for v in np.linspace(.12, .99, 24)], .045, hide_dark('saum')))
    dk = lathe('innen', [(.001, -.7), (.6, -.65), (.66, 0), (.6, .6), (.3, .92), (.001, .96)], DARK(), 48)
    dk.location = (0, 0, -.08)
    ob += [dk, rivet((0, -.62, .82), .13, BRASS()), tube('schnur', [(-.4, -.5, .78), (0, -.63, .86), (.4, -.5, .78)], .035, hide_dark())]
    group(ob, (0, .02, 0), (6, -24, 0), 1.0)


def wizard():
    m, br = cloth(), BRASS()

    def f(u, v):
        a = u * TAU
        r = .74 * (1 - v) ** .85 + .03
        y = -.6 + 2.05 * v - .55 * max(0, v - .62) ** 1.3
        x = .75 * max(0, v - .5) ** 1.5 * 1.7
        w = 1 + .05 * math.sin(v * 26 + 2 * math.sin(a)) * min(1, v * 2) + .03 * fb(math.cos(a), v * 4, math.sin(a), 2)
        return x + r * math.cos(a) * w, y, r * math.sin(a) * w
    ob = [grid('hut', f, 90, 110, m, wrapu=True)]

    def brim(u, v):
        a = u * TAU
        r = .72 + .66 * v
        return r * math.cos(a), -.6 - .06 * v + .1 * v * math.sin(a * 2 + .6) + .03 * v * math.sin(a * 5), r * math.sin(a)
    ob.append(solid(grid('krempe', brim, 110, 20, cloth('k'), wrapu=True), .05))
    b = ring('band', .72, .08, hide_dark(), (0, -.5, 0))
    b.rotation_euler, b.scale = (PI / 2, 0, 0), (1, 1, 1.5)
    ob += [b, box('schnalle', (0, -.5, .8), (.34, .3, .07), br, .03), box('s2', (0, -.5, .83), (.19, .16, .05), hide_dark(), .02)]
    for x, y, s in ((-.26, .0, .13), (.2, .3, .1), (-.06, .66, .085)):
        st = prism('stern', [((s if i % 2 == 0 else s * .42) * math.cos(PI / 2 + i * PI / 5), (s if i % 2 == 0 else s * .42) * math.sin(PI / 2 + i * PI / 5)) for i in range(10)], .04, gold(), .006)
        v = (y + .6) / 2.05
        r = .74 * (1 - v) ** .85 + .05
        st.location, st.rotation_euler = (x, y, math.sqrt(max(.01, r * r - x * x)) + .02), (-.33, x / r, 0)
        ob.append(st)
    group(ob, (-.05, -.24, 0), (20, 0, -2), .9)


def turban():
    m = cloth()
    ob = []
    for k in range(3):       # Stofflagen über Kreuz gewickelt
        for i in range(5):
            y = -.42 + i * .22
            R0 = .82 * math.sqrt(max(.05, 1 - ((y - .0) / .95) ** 2)) + .05
            o = ring('lage', R0, .165, m, (0, y, 0), n=36)
            o.rotation_euler = (PI / 2 + .34 * (k - 1), .5 * (k - 1), 0)
            ob.append(o)
    ob.append(lathe('kuppe', [(.75, -.1), (.7, .4), (.4, .82), (.001, .95)], cloth('k')))
    ob.append(turned(lathe('fassung', [(.24, 0), (.24, .08), (.17, .1)], gold(), 32), (0, .12, .98)))
    ob.append(turned(lathe('stein', [(.17, .04), (.12, .14), (.001, .18)], mat('rubin', [(0, (.35, .002, .01)), (1, (.75, .01, .03))], rough=.08, bump=0, ao=0, Coat_Weight=1, Emission_Color=(.8, .01, .03, 1), Emission_Strength=.15), 32), (0, .12, .98)))
    fm = mat('feder', [(.35, (.55, .52, .48)), (.5, (.86, .84, .8)), (.7, (.96, .95, .92))], scale=3, stretch=(2, 9, 1), rough=.75, bump=.4)
    ob += feather((0, .25, .95), math.radians(84), 1.05, fm, .17, -.25)

    def tail(u, v):
        return .62 + .32 * (u - .5) + .12 * v, -.4 - 1.0 * v, -.3 + .06 * math.sin(u * 14) + .1 * v
    ob.append(solid(grid('tuch', tail, 30, 20, cloth('t')), .04))
    group(ob, (-.06, -.05, 0), (12, -16, 0), 1.0)


def nemes():
    m = mat('gold', [(.3, (.60, .33, .06)), (.6, (.90, .60, .18))], scale=4, rough=.42, metal=.35, bump=.25, bscale=40)
    attr_mix(m, 'blau', (.02, .07, .30), .6, 0)

    def f(u, v):
        t = (u - .5) * 2                               # -1..1 von Schulter zu Schulter
        w = interp(v, (0, .92), (.25, 1.08), (.5, 1.2), (.62, 1.05), (.8, .82), (1, .3))
        y = -1.25 + 2.35 * v
        x = t * w
        z = .55 * math.sqrt(max(0, 1 - t * t * .96)) * interp(v, (0, .3), (.5, .8), (.8, 1.25), (1, .5))
        st = 1 if (y * 5.4 + .9 * abs(t)) % 1 > .5 else 0
        return x, y - .1 * abs(t), z, st
    # Gesichtsöffnung: Teile links, rechts und oben
    ob = []
    for lo, hi, vlo, vhi in ((0, .27, 0, .72), (.73, 1, 0, .72), (0, 1, .72, 1)):
        ob.append(solid(grid('tuch', lambda u, v, a=lo, b=hi, c=vlo, d=vhi: f(a + (b - a) * u, c + (d - c) * v), 90, 130, m, attrs=('blau',)), .07))
    face = grid('innen', lambda u, v: (lambda p: (p[0], p[1], p[2] - .3))(f(.2 + .6 * u, .25 + .5 * v)), 20, 20, DARK())
    ob.append(face)
    g = gold()
    ob.append(tube('stirnband', [(lambda p: (p[0], p[1], p[2] + .03))(f(u, .72)) for u in np.linspace(.04, .96, 26)], .085, g))
    p = f(.5, .74)
    ob.append(tube('kobra', [(0, p[1] - .05, p[2] + .08), (0, p[1] + .2, p[2] + .12), (0, p[1] + .36, p[2] + .28), (0, p[1] + .3, p[2] + .42)], [.07, .15, .1, .045], g))
    group(ob, (0, .05, 0), (4, -18, 0), 1.0)


def beak():
    m, br = hide(), BRASS()
    dk = hide_dark()

    def head(u, v):
        a, b = u * TAU, (v - .5) * PI
        return -.35 + .78 * math.cos(a) * math.cos(b), .2 + .92 * math.sin(b), .7 * math.sin(a) * math.cos(b)
    ob = [grid('maske', head, 80, 50, m, wrapu=True)]

    def bk(u, v):
        a = u * TAU
        r = .5 * (1 - v) ** .75 + .012
        return .1 + 1.55 * v, .06 - .75 * v ** 1.9 + r * math.cos(a) * .95, r * math.sin(a) * .85
    ob.append(grid('schnabel', bk, 60, 70, m, wrapu=True))
    ob.append(tube('naht', [(lambda p: (p[0], p[1], p[2] + .01))(bk(.25, v)) for v in np.linspace(.02, .95, 20)], .022, TWINE()))
    for v in np.linspace(.08, .8, 9):
        p = bk(.25, v)
        ob.append(tube('stich', [(p[0], p[1] + .06, p[2]), (p[0], p[1], p[2] + .035), (p[0], p[1] - .06, p[2])], .016, TWINE()))
    gl = mat('glas', [(0, (.10, .02, .01)), (1, (.38, .10, .03))], rough=.05, bump=0, ao=0, Coat_Weight=1, Emission_Color=(.8, .2, .04, 1), Emission_Strength=.12)
    d = Vector((.42, .22, .88))
    e = group([turned(lathe('brille', [(.17, 0), (.32, 0), (.34, .08), (.31, .16), (.23, .16), (.21, .08)], br, 40)), turned(lathe('linse', [(.22, .07), (.14, .12), (.001, .14)], gl, 32))], (-.12, .42, .56))
    e.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    ob.append(e)
    for y0, y1 in ((.42, .62), (-.15, -.35)):
        ob.append(tube('riemen', [(-.3, y0, .72), (-.7, (y0 + y1) / 2, .62), (-1.1, y1, .25), (-1.18, y1, -.1)], .06, dk))

    def brim(u, v):
        a = u * TAU
        r = .62 + .55 * v
        return -.4 + r * math.cos(a) * 1.1, .92 + .05 * math.sin(a * 2) * v, r * math.sin(a)
    ob += [solid(grid('krempe', brim, 80, 12, dk, wrapu=True), .05), lathe('hut', [(.62, .9), (.6, 1.3), (.55, 1.42), (.001, 1.45)], dk)]
    ob[-1].location = (-.4, 0, 0)
    group(ob, (-.08, -.2, 0), (14, -14, 0), .8)


BONE = lambda: mat('knochen', [(.3, (.42, .33, .20)), (.52, (.74, .65, .49)), (.76, (.90, .84, .70))], scale=4, rough=.6, bump=.4, bscale=12)


def skull(k=1.0):
    """Schädel aus einer verformten Kugel mit dunklen Höhlen."""
    m, dk = BONE(), DARK()

    def f(u, v):
        a, b = u * TAU, (v - .5) * PI
        d = Vector((math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)))
        x, y, z = d.x * .82, d.y * .92 + .12, d.z * .92
        if y < -.05:                       # Kiefer schmaler
            t = min(1, (-.05 - y) / .7)
            x *= 1 - .34 * t
            z = z * (1 - .12 * t) + .12 * t
            y -= .28 * t
        if z > 0:
            for s in (-1, 1):              # Augenhöhlen, Wangen
                e = math.exp(-(((x - s * .33) / .21) ** 2 + ((y - .02) / .2) ** 2) * 1.6)
                z -= .42 * e
                z += .1 * math.exp(-(((x - s * .52) / .16) ** 2 + ((y + .3) / .1) ** 2))
                z += .07 * math.exp(-(((x - s * .33) / .3) ** 2 + ((y - .27) / .07) ** 2))
            z -= .3 * math.exp(-((x / .1) ** 2 + ((y + .3) / .14) ** 2))
        n = 1 + .012 * fb(d.x, d.y, d.z, 4)
        return x * n, y * n, z * n
    s = grid('schaedel', f, 200, 150, m, wrapu=True)
    ob = [s]
    for sx in (-1, 1):
        h = lathe('hoehle', [(.001, -.17), (.12, -.12), (.17, 0), (.12, .12), (.001, .17)], dk, 24)
        h.location, h.scale = (sx * .32, .02, .53), (1, .95, .7)
        ob.append(h)
    n = prism('nase', [(-.085, -.38), (0, -.33), (.085, -.38), (0, -.13)], .2, dk, .02)
    n.location = (0, 0, .67)
    ob.append(n)
    for i in range(6):
        a = (i - 2.5) * .155
        t = lathe('zahn', [(.001, -.13), (.05, -.11), (.062, .02), (.045, .1)], m, 14)
        t.location = (.62 * math.sin(a), -.79, .42 + .4 * math.cos(a) - .02)
        t.scale = (.98, 1, .7)
        ob.append(t)
    return ob


def bonecrown():
    m = BONE()
    ob = [ring('reif', .92, .13, m, (0, -.6, 0)), ring('reif2', .94, .06, hide_dark(), (0, -.42, 0))]
    for o in ob:
        o.rotation_euler = (PI / 2, 0, 0)
    for i in range(9):
        a = i / 9 * TAU + PI / 2
        c, s = math.cos(a), math.sin(a)
        h = 1.35 if i % 2 == 0 else .9
        ob.append(tube('horn', [(.92 * c, -.55, .92 * s), (1.0 * c, -.2 + .1 * h, 1.0 * s), (1.12 * c, -.55 + .7 * h, 1.12 * s), (1.0 * c, -.55 + 1.1 * h, 1.0 * s)], [.13, .115, .07, .012], m))
    g = group(skull(), (0, -.42, 1.02), (-8, 0, 0), .42)
    ob.append(g)
    group(ob, (0, .08, 0), (18, -14, 0), .92)


def diadem():
    g = gold()
    bl = mat('lapis', [(0, (.01, .06, .30)), (1, (.04, .2, .62))], rough=.12, bump=0, ao=0, Coat_Weight=1, Emission_Color=(.03, .15, .7, 1), Emission_Strength=.12)

    def band(u, v):
        a = math.radians(-35) + u * math.radians(250)
        h = .16 + .2 * math.exp(-((u - .5) / .14) ** 2)
        y = -.35 + (v - .5) * 2 * h + .12 * math.exp(-((u - .5) / .2) ** 2)
        return 1.02 * math.cos(a), y, .95 * math.sin(a)
    ob = [solid(grid('band', band, 120, 16, g), .06)]
    for v in (0, 1):
        ob.append(tube('rand', [band(u, v) for u in np.linspace(0, 1, 40)], .04, g))
    for u in (.2, .31, .69, .8):
        p = band(u, .5)
        ob.append(rivet((p[0] * 1.03, p[1], p[2] * 1.03), .1, bl, (p[0], 0, p[2])))
    ob.append(tube('kobra', [(0, -.5, 1.0), (0, -.15, 1.06), (0, .2, .98), (0, .55, .98), (0, .82, 1.1), (0, .82, 1.3)], [.09, .1, .12, .2, .13, .07], g))

    def hd(u, v):
        t = (u - .5) * 2
        w = .36 * math.sin(v * PI) ** .7
        return t * w, .12 + .62 * v, .98 - .08 * t * t + .04 * math.sin(v * PI)
    ob.append(solid(grid('haube', hd, 24, 24, g), .05))
    ob += [rivet((0, .45, 1.17), .085, bl), rivet((-.07, .9, 1.17), .03, mat('auge', [(0, (.6, .01, .01)), (1, (.8, .02, .02))], bump=0)), rivet((.07, .9, 1.17), .03, mat('auge', [(0, (.6, .01, .01)), (1, (.8, .02, .02))], bump=0))]
    group(ob, (0, -.05, -.3), (14, -20, 0), 1.05)


# ---------------------------------------------------------------- Oberkörper
def belt(y, w, d, m, h=.1, n=2.6, buckle=None):
    def f(u, v):
        a = u * TAU
        c, s = math.cos(a), math.sin(a)
        k = (abs(c) ** n + abs(s) ** n) ** (-1 / n)
        return w * c * k, y + (v - .5) * 2 * h, d * s * k
    ob = [solid(grid('guertel', f, 80, 6, m, wrapu=True), .05, 1)]
    if buckle:
        ob += [box('schnalle', (0, y, d + .05), (.36, h * 2.5, .07), buckle, .03), box('s', (0, y, d + .08), (.2, h * 1.4, .05), hide_dark(), .015)]
    return ob


def cuirass():
    m, br = plate(), BRASS()

    def mus(x, y, z, a, v):
        if z <= 0:
            return (0,)
        b = .13 * sum(math.exp(-(((x - s * .33) / .3) ** 2 + ((y - .42) / .28) ** 2)) for s in (-1, 1))
        b += .05 * sum(math.exp(-(((x - s * .15) / .13) ** 2 + ((y - yy) / .11) ** 2)) for s in (-1, 1) for yy in (-.08, -.36))
        b += .05 * math.exp(-(x / .05) ** 2)
        return (b,)
    ob = [torso('brust', m, [(0, .66), (.2, .62), (.45, .76), (.7, .86), (.86, .74), (1, .42)], [(0, .4), (.3, .4), (.65, .5), (.88, .4), (1, .3)], -.85, .92, fold=mus)]
    for y, w, d in ((.9, .43, .31),):
        o = ring('hals', 1, .06, br, (0, y, 0))
        o.rotation_euler, o.scale = (PI / 2, 0, 0), (w, d, 1)
        ob.append(o)
        o.scale = (w, d, 1)
    ob += belt(-.72, .66, .43, hide_dark(), .1, buckle=br)
    for i in range(5):    # Beintaschen
        a = PI / 2 + (i - 2) * .5
        c, s = math.cos(a), math.sin(a)
        t = lambda u, v, c=c, s=s: (.68 * c * (1 + .2 * v) + (u - .5) * .34 * s, -.8 - .5 * v + .08 * (2 * u - 1) ** 2 * (v > .9), .44 * s * (1 + .3 * v) - (u - .5) * .3 * c + .05 * math.sin(u * PI))
        ob.append(solid(grid('tasche', t, 12, 10, m), .045, 1))
    for s in (-1, 1):     # Schulterplatten in drei Lagen
        for k in range(3):
            def sp(u, v, s=s, k=k):
                a = (u - .5) * PI * 1.06
                b = v * 1.05
                r = .43 - .035 * k
                return s * (.72 + .17 * k + r * math.sin(b) * math.cos(a) * .95), .6 - .19 * k + r * math.cos(b) * .85, r * math.sin(max(.25, b)) * math.sin(a) * 1.15
            ob.append(solid(grid('schulter', sp, 40, 20, m), .05, 1 if s > 0 else -1))
            ob.append(tube('rand', [sp(u, 1) for u in np.linspace(0, 1, 20)], .032, br if k == 2 else m))
        k = lathe('polster', [(.001 + .33 * math.sin(a), -.33 * math.cos(a)) for a in np.linspace(0, PI, 20)], m, 40)
        k.location, k.scale = (s * .78, .5, 0), (1, 1, 1.15)
        ob.append(k)
        ob.append(rivet((s * .55, .55, .5), .055, br))
    group(ob, (0, .08, 0), (8, -20, 0), 1.0)


def sleeves(m, L=.62, w=.26, flare=1.0, ang=.55, y=.6, x=.62):
    ob = []
    for s in (-1, 1):
        def f(u, v, s=s):
            a = u * TAU
            r = w * (1 + (flare - 1) * v) * (1 + .05 * math.sin(v * 24 + 3 * math.cos(a)))
            d = Vector((s * math.sin(ang), -math.cos(ang), 0))
            n = Vector((d.y, -d.x, 0))
            p = Vector((s * x, y, 0)) + d * L * v + n * r * math.cos(a)
            return p.x, p.y, .95 * r * math.sin(a)
        ob.append(solid(grid('aermel', f, 50, 40, m, wrapu=True), .04))
        dk = [f(i / 24, .97) for i in range(24)]
        ob.append(obj('loch', dk, [tuple(range(24))], DARK()))
    return ob


def vest():
    m, dk = hide(), hide_dark()

    def fo(x, y, z, a, v):
        g = -.08 * math.exp(-(x / .05) ** 2) if z > 0 else 0
        return (g + .02 * fb(x, y, z, 3) + .015 * math.sin(y * 22) * max(0, .3 - v),)
    ob = [torso('weste', m, [(0, .76), (.3, .62), (.6, .74), (.82, .8), (.93, .66), (1, .42)], [(0, .46), (.3, .38), (.65, .46), (.9, .38), (1, .3)], -1.05, .9, fold=fo)]
    ob += sleeves(cloth('hemd'), .5, .27, .95, .42, .58, .62)
    ob += belt(-.5, .64, .42, dk, .085, buckle=BRASS())
    for i in range(6):
        y = .72 - i * .2
        z = interp((y + 1.05) / 1.95, (0, .46), (.3, .38), (.65, .46), (.9, .38), (1, .3)) + .02
        for s in (-1, 1):
            ob.append(tube('schnur', [(-s * .13, y + .05, z), (0, y - .02, z + .035), (s * .13, y - .1, z)], .024, TWINE()))
            ob.append(rivet((s * .14, y, z - .01), .034, BRASS()))
    for s in (-1, 1):
        def pad(u, v, s=s):
            a, b = (u - .5) * PI, v * 1.35
            return s * (.6 + .36 * math.sin(b) * math.cos(a)), .56 + .34 * math.cos(b), .4 * math.sin(max(.2, b)) * math.sin(a)
        ob.append(solid(grid('schulter', pad, 30, 20, dk), .05, 1 if s > 0 else -1))
        ob.append(box('tasche', (s * .42, -.78, .43), (.3, .34, .14), dk, .05))
    ob.append(tube('gurt', [(-.55, .72, .3), (-.2, .25, .5), (.25, -.2, .49), (.55, -.5, .36)], .055, dk))
    group(ob, (0, .08, 0), (8, -18, 0), 1.0)


def robe():
    m, g = cloth(), gold()

    def fo(x, y, z, a, v):
        k = max(0, .52 - v) * 1.9
        return (.085 * k * math.sin(a * 12 + 1.6 * math.sin(v * 6)) + .015 * fb(x, y, z, 3),)
    ob = [torso('robe', m, [(0, 1.02), (.3, .7), (.52, .5), (.75, .62), (.9, .56), (1, .3)], [(0, .72), (.3, .5), (.52, .36), (.75, .42), (.92, .34), (1, .26)], -1.35, 1.05, 2.2, fold=fo, nu=200, nv=110)]
    ob += sleeves(m, 1.0, .24, 1.75, .6, .72, .46)
    ob += belt(-.1, .5, .37, hide_dark(), .07, 2.2)
    ob.append(rivet((0, -.1, .42), .11, g))
    ob += [tube('schaerpe', [(.1 + .1 * s, -.16, .42), (.14 + .14 * s, -.5, .52), (.12 + .2 * s, -.9, .62)], [.06, .05, .06], hide_dark()) for s in (0, 1)]
    zf = lambda v: interp(v, (0, .72), (.3, .5), (.52, .36), (.75, .42), (.92, .34), (1, .26))
    for s in (-1, 1):   # Goldborte am Ausschnitt
        ob.append(tube('borte', [(s * .27, 1.05, .1), (s * .2, .85, .34), (s * .08, .5, .46), (0, .3, .46)], .035, g))
    group(ob, (0, .12, 0), (8, -16, 0), .98)


def cloak(furry):
    m = hide() if furry else cloth()

    def f(u, v):
        a = PI / 2 + math.radians(12) + u * (TAU - math.radians(24))
        c, s = math.cos(a), math.sin(a)
        w, d = interp(v, (0, 1.05), (.4, .86), (.72, .74), (.88, .52), (1, .3)), interp(v, (0, .72), (.4, .6), (.72, .5), (.9, .36), (1, .26))
        fo = 1 + .075 * math.sin(a * 11 + 1.4 * math.sin(v * 5)) * (1 - v) + .015 * fb(c, v * 3, s, 3)
        return w * c * fo, -1.35 + 2.3 * v, d * s * fo + .04
    k = solid(grid('mantel', f, 180, 90, m), .06)
    dk = lathe('innen', [(.75, -1.3), (.62, -.4), (.5, .4), (.2, .85)], DARK(), 48, 0)
    dk.scale, dk.location = (1, 1, .62), (0, 0, -.03)
    ob = [k, dk]
    for uu in (0, 1):
        ob.append(tube('saum', [(lambda p: (p[0], p[1], p[2] + .02))(f(uu, v)) for v in np.linspace(0, .97, 30)], .04, hide_dark()))
    if furry:
        def col(u, v):
            a, b = u * TAU, v * TAU
            r = .52 + .2 * math.cos(b)
            return 1.12 * r * math.cos(a), .74 + .2 * math.sin(b) - .22 * r * abs(math.cos(a)), .78 * r * math.sin(a) + .02
        c = grid('kragen', col, 80, 24, m, wrapu=True, wrapv=True)
        ob += [c, fur(c, 26000, .27, *WOLF, .5, 3)]
        h = grid('saumfell', lambda u, v: (lambda p: (p[0] * (1 + .05 * math.cos(v * TAU)), p[1] + .1 * math.sin(v * TAU), p[2] * (1 + .07 * math.cos(v * TAU))))(f(u, .03)), 100, 10, m, wrapv=True)
        ob += [h, fur(h, 7000, .17, *WOLF, .4, 5)]
    else:
        def hd(u, v):
            a = PI / 2 + math.radians(50) + u * (TAU - math.radians(100))
            r = .46 + .16 * math.sin(v * PI)
            return r * math.cos(a) * 1.05, .74 + .42 * v - .1 * math.sin(a), .78 * r * math.sin(a) - .06
        ob.append(solid(grid('kapuze', hd, 90, 26, m), .07, 1))
    ob += [rivet((s * .16, .62, .54), .1, BRASS()) for s in (-1, 1)] + [tube('kette', [(-.16, .62, .6), (0, .54, .64), (.16, .62, .6)], .035, BRASS())]
    group(ob, (0, .15, 0), (10, -18, 0), 1.0)


def collar():
    """Breiter ägyptischer Brustkragen."""
    g = gold()
    ob = []
    cols = [g, 'b', g, 't', 'r', g, 'b', g]
    ms = {'b': (.015, .06, .36), 't': (.02, .38, .36), 'r': (.55, .04, .02)}
    ms = {k: mat('email' + k, [(0, tuple(x * .6 for x in v)), (1, v)], rough=.2, bump=.1, ao=.4, Coat_Weight=.8) for k, v in ms.items()}
    z = lambda x, y: .5 - .32 * x * x - .12 * (y - .2) ** 2
    for i, c in enumerate(cols):
        r, m = .52 + i * .115, c if not isinstance(c, str) else ms[c]
        if isinstance(c, str):
            n = int(20 + i * 7)
            for k in range(n):
                a = math.radians(158) + (k + .5) / n * math.radians(224)
                x, y = r * math.cos(a), r * math.sin(a) * 1.08 + .45
                b = lathe('perle', [(.001, -.062), (.04, -.05), (.05, 0), (.04, .05), (.001, .062)], m, 10, 0)
                b.location, b.rotation_euler = (x, y, z(x, y)), (0, 0, a - PI / 2)
                ob.append(b)
        else:
            ob.append(tube('gold', [(r * math.cos(a), r * math.sin(a) * 1.08 + .45, z(r * math.cos(a), r * math.sin(a) * 1.08 + .45)) for a in np.linspace(math.radians(158), math.radians(382), 40)], .05, g))
    for k in range(17):
        a = math.radians(166) + k / 16 * math.radians(208)
        r = 1.45
        x, y = r * math.cos(a), r * math.sin(a) * 1.08 + .45
        d = lathe('tropfen', [(.001, -.1), (.055, -.07), (.045, .0), (.001, .1)], [g, ms['b'], ms['r']][k % 3], 12)
        d.location, d.rotation_euler = (x, y, z(x, y) - .03), (0, 0, a + PI / 2)
        ob.append(d)
    ob += [rivet((0, -.42, .55), .15, ms['r'])]
    group(ob, (0, .25, 0), (-12, -16, 0), .95)


# ---------------------------------------------------------------- Beine
def legs(kind):
    metal = kind == 'metall'
    m, dk, br = (plate() if metal else cloth()), hide_dark(), BRASS()
    base = dk if metal else m

    def leg(s):
        def f(u, v):
            a = u * TAU
            r = interp(v, (0, .27 if not metal else .2), (.4, .25), (.55, .28), (1, .4))
            c = Vector((s * interp(v, (0, .42), (.6, .34), (1, .29)), -1.3 + 2.0 * v, 0))
            w = 1 + (.03 * math.sin(v * 34 + 2 * math.cos(a)) + .03 * fb(math.cos(a), v * 5, s, 2)) * (0 if metal else 1)
            return c.x + r * math.cos(a) * w, c.y, .95 * r * math.sin(a) * w
        return grid('bein', f, 60, 80, base, wrapu=True)
    ob = [leg(-1), leg(1), torso('huefte', base, [(0, .62), (.4, .68), (1, .58)], [(0, .38), (.4, .42), (1, .36)], .4, .95, 2.4)]
    ob += belt(.88, .59, .38, dk if not metal else hide('g'), .1, 2.4, br)
    for s in (-1, 1):
        if metal:
            def pl(y0, y1, r0, r1, x0, x1, bulge=.0):
                def f(u, v):
                    a = u * PI
                    r = r0 + (r1 - r0) * v + bulge * math.sin(v * PI)
                    x = x0 + (x1 - x0) * v
                    return s * x + r * math.cos(a), y0 + (y1 - y0) * v, r * math.sin(a) * (1 + .16 * math.sin(a) ** 8) + .03
                return solid(grid('schiene', f, 40, 30, m), .05, 1)
            ob += [pl(.42, -.18, .43, .33, .32, .36), pl(-.52, -1.25, .3, .25, .38, .42, .04), pl(-.12, -.58, .33, .33, .36, .38, .09)]
            ob += [rivet((s * .37, -.35, .5), .085, br)] + [tube('rand', [(s * x + r * math.cos(a), y, r * math.sin(a) + .08) for a in np.linspace(0, PI, 16)], .032, br) for x, y, r in ((.32, .42, .45), (.42, -1.25, .28))]
        else:
            ob += [tube('naht', [(s * (interp(v, (0, .42), (.6, .34), (1, .29)) + .98 * interp(v, (0, .27), (.4, .25), (.55, .28), (1, .4)) * .82), -1.3 + 2 * v, .55 * interp(v, (0, .27), (.4, .25), (.55, .28), (1, .4))) for v in np.linspace(.03, .97, 16)], .02, TWINE())]
            for y in (-1.22, -1.12, -1.02):
                o = ring('wickel', .275, .04, dk, (s * .42, y, 0))
                o.rotation_euler, o.scale = (PI / 2, 0, 0), (1, .95, 1.2)
                ob.append(o)

            def kn(u, v, s=s):
                a = (u - .5) * 1.9 + PI / 2
                return s * .355 + .285 * math.cos(a), -.52 + .4 * v, .285 * math.sin(a)
            ob.append(solid(grid('knie', kn, 20, 14, hide_dark('kn')), .03, 1))
    if not metal:
        ob.append(tube('latz', [(0, .8, .42), (0, .6, .44), (0, .42, .4)], .022, TWINE()))
    group(ob, (0, .16, 0), (8, -18, 0), 1.05)


def skirt():
    m, g = cloth(), gold()

    def fo(x, y, z, a, v):
        return (.05 * (1.15 - v) * (abs((a * 7) % 2 - 1) * 2 - 1),)
    ob = [torso('rock', m, [(0, 1.08), (.5, .84), (.85, .62), (1, .56)], [(0, .72), (.5, .56), (.85, .42), (1, .38)], -1.15, .8, 2.2, fold=fo, nu=320)]
    ob += belt(.74, .57, .39, g, .09, 2.2)

    def ap(u, v):
        w = .2 + .12 * v
        return (u - .5) * 2 * w, .7 - 1.45 * v, .46 + .33 * v - .1 * (2 * u - 1) ** 2
    ob.append(solid(grid('schurz', ap, 20, 40, hide_dark()), .05))
    ob += [tube('borte', [(lambda p: (p[0], p[1], p[2] + .03))(ap(u, v)) for u, v in [(0, t) for t in np.linspace(0, 1, 12)] + [(t, 1) for t in np.linspace(.1, .9, 6)] + [(1, 1 - t) for t in np.linspace(0, 1, 12)]], .035, g)]
    ob += [rivet((0, .74, .43), .13, g)] + [rivet((0, y, .52 + .33 * (.7 - y) / 1.45), .06, g) for y in (.3, -.05, -.4)]
    group(ob, (0, .15, 0), (10, -16, 0), 1.05)


# ---------------------------------------------------------------- Schuhe
def shoes(kind):
    br, dk = BRASS(), hide_dark()
    if kind == 'metall':
        m = plate()
        ob = A.shoe('schuh', m, dk)
        for i in range(5):    # Folgen auf dem Fuß
            x = -.02 + i * .19
            r = .37 - .035 * i
            ob.append(tube('folge', [(x + .03, -.7, r + .08), (x, -.62 + r * .55, r * .92), (x - .04, -.42 + r * .28 - i * .035, 0), (x, -.62 + r * .55, -r * .92)], .04, m))
        for y, w in ((.92, .4), (.1, .37)):
            o = ring('rand', w, .055, br, (-.42, y, 0))
            o.rotation_euler, o.scale = (PI / 2, 0, 0), (1, .92, 1)
            ob.append(o)
        ob += [rivet((-.42 + .1 * s, y, .37), .045, br) for s in (-1, 1) for y in (.72, .3)]
        ob.append(tube('grat', [(-.06, .85, 0), (-.05, .4, 0), (-.07, .0, 0)], .05, m))
    elif kind == 'fell':
        m = hide()
        ob = A.shoe('schuh', m, dk)

        def cuff(u, v):
            a, b = u * TAU, v * TAU
            r = .42 + .1 * math.cos(b)
            return -.42 + r * math.cos(a), .72 + .27 * math.sin(b), .92 * r * math.sin(a)
        c = grid('pelz', cuff, 60, 20, m, wrapu=True, wrapv=True)
        ob += [c, fur(c, 9000, .2, *WOLF, .5, 6)]
        for y in (.28, .02, -.24):
            for s in (-1, 1):
                ob.append(tube('riemen', [(-.8, y + .1 * s, .1), (-.5, y + .04 * s, .37), (-.2, y - .06 * s, .31), (-.03, y - .1 * s, 0)], .035, dk))
    elif kind == 'sandale':
        g = gold()
        pts = [(-.62, -.24), (-.6, .24), (-.2, .27), (.3, .33), (.75, .33), (1.02, .15), (1.02, -.1), (.8, -.3), (.3, -.3), (-.2, -.24)]
        ob = []
        for x0, z0, rot in ((0, .42, 6), (.12, -.5, -6)):
            s1 = prism('sohle', [(x * 1.25, z * 1.2) for x, z in pts][::-1], .13, hide('sohle'), .04)
            s2 = prism('bett', [(x * 1.18, z * 1.08) for x, z in pts][::-1], .05, hide_dark(), .02)
            for q, y in ((s1, 0), (s2, .08)):
                q.rotation_euler, q.location = (PI / 2, 0, 0), (0, y, 0)
            fr = [s1, s2]
            for x, h, w in ((.62, .3, .38), (.2, .44, .37)):
                fr.append(tube('riemen', [(x, .05, w), (x - .03, h * .85, w * .8), (x - .06, h * 1.15, 0), (x - .03, h * .85, -w * .8), (x, .05, -w)], .06, g))
            fr.append(tube('steg', [(.95, .1, .02), (.8, .3, 0), (.5, .42, 0), (.1, .54, 0), (-.25, .72, 0)], .05, g))
            fr.append(tube('fessel', [(-.7, .7, 0), (-.5, .7, .3), (-.2, .74, .22), (-.12, .75, 0), (-.2, .74, -.22), (-.5, .7, -.3), (-.7, .7, 0)], .05, g))
            fr.append(tube('ferse', [(-.7, .05, .0), (-.74, .4, 0), (-.7, .7, 0)], .06, g))
            fr.append(rivet((.42, .5, .06), .1, mat('lapis', [(0, (.01, .06, .3)), (1, (.04, .2, .62))], rough=.12, bump=0, ao=0, Coat_Weight=1), (0, 1, .4)))
            ob.append(group(fr, (x0 - .12, -.25, z0), (0, rot, 0)))
        group(ob, (0, .05, 0), (42, -26, 0), 1.0)
        return
    else:                     # heller Lederstiefel, wird eingefärbt
        m = hide()
        ob = A.shoe('schuh', m, dk)

        def cuff(u, v):
            r = 1.1 + .06 * math.sin(v * PI) + .03 * fb(u * 4, v, 0)
            return -.42 + .38 * r * math.cos(u * TAU), .98 - .36 * v, .34 * r * math.sin(u * TAU)
        ob.append(solid(grid('stulpe', cuff, 60, 16, hide('st'), wrapu=True), .05))
        for i in range(5):
            y = .5 - i * .15
            ob.append(tube('schnur', [(-.2, y + .05, .3), (-.03, y, .1), (-.05, y - .04, -.05)], .026, TWINE()))
        o = ring('riemen', .4, .05, dk, (-.4, -.18, 0))
        o.rotation_euler, o.scale = (PI / 2, .12, 0), (1, .95, 1.5)
        ob += [o, box('schnalle', (-.32, -.18, .4), (.2, .2, .05), br, .02)]
    group(ob, (-.05, .02, 0), (12, -14, 0), 1.0)


# ---------------------------------------------------------------- Schmuck: Steinfarbe = Seltenheit
GEMS = [('grau', (.30, .32, .35)), ('gruen', (.02, .42, .06)), ('blau', (.02, .13, .72)), ('lila', (.30, .03, .70)), ('gold', (.95, .45, .01)), ('rot', (.75, .005, .05))]


def gem_mat(c):
    return mat('stein', [(.3, tuple(k * .4 for k in c)), (.7, c)], scale=2, rough=.05, bump=0, ao=0, Coat_Weight=1, Coat_Roughness=.01, Emission_Color=(*c, 1), Emission_Strength=.2)


def cut_gem(c, r):
    """Facettierter Stein mit Blick entlang Z"""
    vs, n = [], 8
    for rr, z in ((.001, -.5), (1, 0), (1, .12), (.58, .42)):
        vs += [(r * rr * math.cos((i + .5) / n * TAU), r * rr * math.sin((i + .5) / n * TAU), r * z) for i in range(n)]
    fs = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(3) for i in range(n)] + [tuple(range(3 * n, 4 * n))]
    return smooth_mod(obj('stein', vs, fs, gem_mat(c), smooth=False), 0, r * .035)


def ringicon(c, noble):
    g = gold() if noble else steel('silber')

    def band(u, v):
        a, b = u * TAU, v * TAU
        t = max(0, math.sin(a)) ** 3
        r = .86 + (.1 + .05 * t) * math.cos(b)
        return r * math.cos(a), -.35 + r * math.sin(a), (.17 + .13 * t) * math.sin(b)
    ob = [grid('reif', band, 100, 24, g, wrapu=True, wrapv=True)]
    s = [cut_gem(c, .46)]
    for i in range(4):
        a = i * PI / 2 + PI / 4
        s.append(tube('kralle', [(.3 * math.cos(a), .3 * math.sin(a), -.32), (.5 * math.cos(a), .5 * math.sin(a), -.05), (.42 * math.cos(a), .42 * math.sin(a), .16)], [.07, .065, .05], g))
    s.append(turned(lathe('fassung', [(.2, -.34), (.4, -.2), (.44, -.08), (.38, -.06)], g, 40)))
    for k in (-1, 1):
        ob.append(rivet((k * .47, .4, .14), .1, gem_mat(c), (k * .4, .6, .7)))
    e = group(s, (0, .78, .08), (-58, 0, 0))
    ob.append(e)
    group(ob, (0, 0, 0), (26, -26, 8), 1.02)


def amulet(c, noble):
    g = gold() if noble else steel('silber')
    ob = chain(g)
    ob += [turned(lathe('fassung', [(.001, -.1), (.52, -.1), (.6, -.04), (.6, .06), (.52, .12), (.46, .1), (.44, .04)], g, 56), (0, -.52, 0))]
    s = cut_gem(c, .42)
    s.location = (0, -.52, .06)
    ob.append(s)
    for i in range(12):
        a = i / 12 * TAU
        ob.append(rivet((.6 * math.cos(a), -.52 + .6 * math.sin(a), .03), .07, g))
    ob += [ring('oese', .12, .045, g, (0, .2, 0)), lathe('tropfen', [(.001, -1.5), (.09, -1.38), (.07, -1.25), (.02, -1.14)], gem_mat(c), 20)]
    group(ob, (0, .02, 0), (-10, 18, 0), 1.0)


def chain(g, y=.22, n=23):
    ob = []
    for i in range(n):
        t = i / (n - 1) * 2 - 1
        x, yy = .92 * math.sin(t * PI / 2 * 1.02) * 1.0, y + 1.12 * (1 - math.cos(t * 1.45))
        o = ring('glied', .075, .025, g, n=14)
        o.scale = (1.35, .85, 1)
        d = math.atan2(1.12 * 1.45 * math.sin(t * 1.45), .92 * PI / 2 * math.cos(t * PI / 2 * 1.02) + .02)
        e = group([o], (x, yy, 0), (0, 0, math.degrees(d)))
        o.rotation_euler = (PI / 2 * (i % 2) + .5, 0, 0)
        ob.append(e)
    return ob


def charm(kind):
    """Lederband mit Zähnen oder Federn"""
    dk, br = hide_dark(), BRASS()
    band = lambda t: (1.0 * math.sin(t * PI / 2), .1 + 1.15 * (1 - math.cos(t * 1.45)), 0)
    ob = [tube('band', [band(t) for t in np.linspace(-1, 1, 25)], .045, hide_dark('b'))]
    bn = BONE()
    if kind == 'zahn':
        for t, L in ((-.62, .5), (-.32, .72), (0, 1.15), (.32, .72), (.62, .5)):
            p = band(t)
            w = .1 + .07 * L
            ob.append(tube('zahn', [(p[0], p[1] - .03, .03), (p[0] + .03, p[1] - L * .45, .06), (p[0] + .13 * L, p[1] - L, .03)], [w * .95, w * .85, .012], bn))
            ob.append(tube('w', [(p[0] + w * math.cos(a), p[1] - .04 - a * .012, .03 + w * math.sin(a)) for a in np.linspace(0, 12, 40)], .026, TWINE()))
        for t in (-.47, -.16, .16, .47):
            b = lathe('perle', [(.001, -.09), (.08, -.05), (.09, 0), (.08, .05), (.001, .09)], br, 20)
            b.location = band(t)
            ob.append(b)
    else:
        for t, L, a, k in ((-.2, 1.25, -108, 0), (.2, 1.25, -72, 1), (0, 1.6, -90, 2)):
            p = band(t)
            fm = mat('feder%d' % k, [(.35, (.10, .055, .03)), (.5, (.42, .26, .13)), (.66, (.86, .76, .60))], scale=2.4, stretch=(1.2, 5, 1), rough=.75, bump=.4)
            ob += feather((p[0], p[1] - .12, .02 + .07 * k), math.radians(a), L, fm, .2, .12 * (1 - k))
            b = lathe('huelse', [(.001, -.16), (.07, -.13), (.08, .04), (.05, .1), (.001, .1)], br, 20)
            b.location = (p[0], p[1] - .06, .05 + .07 * k)
            ob.append(b)
        for t in (-.42, .42):
            b = lathe('perle', [(.001, -.1), (.09, -.05), (.1, 0), (.09, .05), (.001, .1)], gem_mat((.03, .35, .38)), 20)
            b.location = band(t)
            ob.append(b)
    group(ob, (0, .08, 0), (-8, 16, 0), .9)


def plaettchen(fn, reihen, n, m, L, zu=True):
    """Überlappende Schuppen auf fn(u, v), v = 1 oben; L = Länge einer Schuppe"""
    vs, fs = [], []
    for j in range(reihen):
        for i in range(n):
            u, h, v = (i + .5 + .5 * (j % 2)) / n, .53 / n, (j + 1) / reihen
            if not zu and u + h > 1.02:
                continue
            a, b, c, k = (Vector(fn(x % 1 if zu else min(1, max(0, x)), y)) for x, y in ((u - h, v), (u + h, v), (u, v), (u, v - .5 / reihen)))
            d = (k - c).normalized()
            q = (b - a).cross(d).normalized()
            if q.dot(Vector((c.x, 0, c.z))) < 0:
                q = -q
            e = len(vs)
            for t, w in ((0, 1), (.55, 1), (.85, .62), (1, .02)):
                for g in (-1, 0, 1):
                    vs.append(tuple(c + (b - a) * .5 * g * w + d * L * t + q * (.012 + .055 * t + .02 * (g == 0))))
            fs += [(e + 3 * r + g, e + 3 * r + g + 1, e + 3 * r + g + 4, e + 3 * r + g + 3) for r in range(3) for g in (0, 1)]
    return solid(obj('schuppen', vs, fs, m), .018, 0)


def dorn(p, d, L, r, m):
    p, d = Vector(p), Vector(d).normalized()
    return tube('dorn', [tuple(p), tuple(p + d * L * .45), tuple(p + d * L)], [r, r * .6, .004], m)


def schuppenhelm():
    m, br, dk = plate(), BRASS(), hide_dark()
    ob = [lathe('glocke', [(.80, 0), (.80, .16), (.74, .42), (.58, .70), (.34, .92), (.12, 1.08), (.05, 1.25), (.001, 1.55)], m)]
    for y, r in ((.02, .07), (.22, .04)):
        o = ring('reif', .81, r, br, (0, y, 0))
        o.rotation_euler = (PI / 2, 0, 0)
        ob.append(o)

    def f(u, v):
        a = PI / 2 + .72 + u * (TAU - 1.44)
        w = interp(v, (0, 1.08), (.6, .82), (1, .78))
        return w * math.cos(a), -1.25 + 1.25 * v, w * .96 * math.sin(a)
    ob += [solid(grid('futter', lambda u, v: tuple(c * k for c, k in zip(f(u, v), (.96, 1, .96))), 60, 20, dk), .03), plaettchen(f, 8, 21, m, .27, False)]
    group(ob, (0, -.12, 0), (8, -30, 0), .84)


def schuppenpanzer():
    m, br, dk = plate(), BRASS(), hide_dark()
    w = lambda y: (interp(y, (-1.2, .86), (-.55, .62), (-.1, .66), (.35, .76), (.7, .66), (.85, .45)), interp(y, (-1.2, .60), (-.55, .42), (.3, .47), (.7, .37), (.85, .30)))

    def f(u, v, k=1.0):
        a, y = u * TAU, -1.2 + 2.0 * v
        c, s = math.cos(a), math.sin(a)
        r = (abs(c) ** 2.6 + abs(s) ** 2.6) ** (-1 / 2.6)
        return w(y)[0] * r * c * k, y, w(y)[1] * r * s * k
    ob = [grid('futter', lambda u, v: f(u, v, .97), 90, 40, dk, wrapu=True), plaettchen(f, 13, 26, m, .26)]
    o = ring('hals', 1, .06, br, (0, .82, 0))
    o.rotation_euler, o.scale = (PI / 2, 0, 0), (.46, .31, 1)
    ob.append(o)
    ob += belt(-.5, .76, .55, dk, .1, buckle=br)
    for s in (-1, 1):
        d = Vector((s * .42, -.9, 0)).normalized()
        n = Vector((d.y, -d.x, 0))

        def h(u, v, s=s, d=d, n=n):
            a = u * TAU
            p = Vector((s * .74, .58, 0)) + d * .72 * (1 - v) + n * .27 * math.cos(a)
            return p.x, p.y, .30 * math.sin(a)
        ae = plaettchen(lambda u, v: tuple(Vector(h(u, v)) - Vector((s * .85, 0, 0))), 5, 11, m, .24)
        ae.location = (s * .85, 0, 0)
        ob += [grid('aermel', h, 40, 12, dk, wrapu=True), ae]

        def sp(u, v, s=s):
            a, b = (u - .5) * PI * 1.1, v * 1.25
            return s * (.72 + .40 * math.sin(b) * math.cos(a)), .52 + .36 * math.cos(b), .40 * math.sin(max(.2, b)) * math.sin(a)
        ob += [solid(grid('schulter', sp, 36, 18, m), .05, 1 if s > 0 else -1), tube('rand', [sp(u, 1) for u in np.linspace(0, 1, 18)], .035, br)]
    group(ob, (0, .12, 0), (8, -18, 0), 1.0)


def dornenhelm():
    greathelm()
    m = plate('dornen')
    ob = []
    for i in range(8):
        a = PI / 2 + i * TAU / 8
        c, s = math.cos(a), math.sin(a)
        ob.append(dorn((.66 * c, .92, .76 * s), (c * .7, 1, s * .7), .78 if i % 2 == 0 else .55, .10, m))
    group(ob, (0, -.05, 0), (12, -28, 0), 1.0)


def dornenharnisch():
    cuirass()
    m = plate('dornen')
    ob = []
    for s in (-1, 1):
        for x, y, z, L in ((.78, .92, 0, .62), (.98, .80, .22, .48), (.98, .80, -.22, .48), (1.12, .60, .10, .46), (1.24, .36, .08, .40), (.80, .84, .30, .42)):
            ob.append(dorn((s * x, y, z), (s * (x - .45), .62, z * 1.3), L, .085, m))
    group(ob, (0, .08, 0), (8, -20, 0), 1.0)


def langmantel(raben=False):
    m, dk, br = hide(), hide_dark(), BRASS()

    def fo(x, y, z, a, v):
        k = max(0, .55 - v) * 1.5
        return (.06 * k * math.sin(a * 9) - (.09 * math.exp(-(x / .05) ** 2) if z > 0 else 0) + .015 * fb(x, y, z, 3),)
    ws, ds = [(0, .98), (.3, .74), (.5, .58), (.75, .74), (.9, .66), (1, .36)], [(0, .66), (.3, .50), (.5, .39), (.75, .44), (.92, .36), (1, .28)]
    ob = [torso('mantel', m, ws, ds, -1.45, .95, 2.4, fold=fo, nu=180, nv=110)]
    ob.append(obj('spalt', [(-.16, -1.47, .69), (.16, -1.47, .69), (0, -.35, .46)], [(0, 1, 2)], DARK()))
    ob += [tube('kante', [(s * .165, -1.46, .69), (s * .08, -.9, .59), (0, -.36, .46)], .035, dk) for s in (-1, 1)]
    ob += sleeves(m, 1.15, .24, 1.05, .42, .66, .60)
    for s in (-1, 1):
        k = lathe('achsel', [(.001 + .27 * math.sin(a), -.27 * math.cos(a)) for a in np.linspace(0, PI, 20)], m, 40)
        k.location, k.scale = (s * .575, .64, 0), (1, .92, .92)
        ob.append(k)
        d = Vector((s * math.sin(.42), -math.cos(.42), 0))
        n = Vector((d.y, -d.x, 0))

        def st(u, v, s=s, d=d, n=n):
            p = Vector((s * .60, .66, 0)) + d * (.82 + .30 * v) + n * (.32 - .03 * v) * math.cos(u * TAU)
            return p.x, p.y, .31 * math.sin(u * TAU)
        ob.append(solid(grid('stulpe', st, 40, 8, dk, wrapu=True), .05, 1))

    def kr(u, v):
        a = PI / 2 + .42 + u * (TAU - .84)
        r = .40 * (1 + .55 * v ** 1.5)
        return r * math.cos(a) * 1.08, .80 + .40 * math.sin(min(1, v * 1.3) * PI * .6) - .12 * v * v - .08 * math.sin(a), .86 * r * math.sin(a)
    ob += [solid(grid('kragen', kr, 70, 16, m), .05, 1)]
    ob += belt(-.28, .60, .42, dk, .1, buckle=br)
    ob += [tube('naht', [(.0, y, .46) for y in np.linspace(.62, -.15, 8)], .024, dk)] + [rivet((.11, y, .47), .045, br) for y in (.42, .2, -.02)]
    ob += [rivet((s * .17, .66, .43), .07, br) for s in (-1, 1)] + [tube('kette', [(-.17, .66, .49), (0, .58, .52), (.17, .66, .49)], .03, br)]
    if raben:
        fm = mat('rabe', [(.3, (.012, .012, .015)), (.55, (.035, .037, .05)), (.8, (.10, .105, .14))], scale=2.4, stretch=(1.2, 6, 1), rough=.42, bump=.4)
        rng = np.random.default_rng(4)

        def fl(u, v):
            a = PI / 2 + .34 + u * (TAU - .68)
            return interp(v, (0, 1.12), (.5, .92), (1, .42)) * math.cos(a), interp(v, (0, .18), (.5, .62), (1, .90)) - .05 * math.sin(a), interp(v, (0, .62), (.5, .52), (1, .34)) * math.sin(a)
        for j in range(5):
            for i in range(24):
                u, v = (i + .5 * (j % 2) + rng.uniform(.1, .4)) / 25, .28 + .72 * j / 4
                p, q, t = Vector(fl(u, v)), Vector(fl(u, max(0, v - .12))), Vector(fl(min(1, u + .02), v))
                d = (q - p).normalized()
                e = (t - p).normalized() * .115
                nn = e.cross(d).normalized()
                if nn.dot(Vector((p.x, 0, p.z))) < 0:
                    nn = -nn
                L = rng.uniform(.46, .60)
                ob.append(solid(grid('feder', lambda a, b, p=p, d=d, e=e, nn=nn, L=L: tuple(p + d * L * b + e * 2 * (a - .5) * math.sin(min(1, b * 3 + .3) * PI / 2) * math.sqrt(max(0, 1 - max(0, (b - .45) / .55) ** 2)) + nn * (.05 + .10 * b + .04 * (1 - (2 * a - 1) ** 2))), 7, 14, fm), .012))
    group(ob, (0, .18, 0), (8, -18, 0), .95)


RUEST = {
    'schuppenhelm': schuppenhelm, 'schuppenpanzer': schuppenpanzer, 'dornenhelm': dornenhelm, 'dornenharnisch': dornenharnisch, 'langmantel': langmantel, 'rabenmantel': lambda: langmantel(True),
    'helm_metall': greathelm, 'helm_leder': cap, 'helm_pelz': furhat, 'helm_stoff': hood, 'magierhut': wizard, 'turban': turban, 'nemes': nemes,
    'schnabelmaske': beak, 'knochenkrone': bonecrown, 'diadem': diadem, 'totenkopf': lambda: group(skull(), (0, .1, 0), (4, -24, 0), 1.15),
    'harnisch': cuirass, 'weste': vest, 'robe': robe, 'mantel': lambda: cloak(False), 'pelzmantel': lambda: cloak(True), 'brustkragen': collar,
    'beine_metall': lambda: legs('metall'), 'hose': lambda: legs('stoff'), 'rock': skirt,
    'schuhe_metall': lambda: shoes('metall'), 'schuhe_leder': lambda: shoes('leder'), 'schuhe_fell': lambda: shoes('fell'), 'sandalen': lambda: shoes('sandale'),
    'amulett_zahn': lambda: charm('zahn'), 'amulett_feder': lambda: charm('feder'),
    **{'ring_%d' % i: (lambda c=c, i=i: ringicon(c, i > 1)) for i, (_, c) in enumerate(GEMS)},
    **{'amulett_%d' % i: (lambda c=c, i=i: amulet(c, i > 1)) for i, (_, c) in enumerate(GEMS)},
}
