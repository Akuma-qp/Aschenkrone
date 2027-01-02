# Kleidung und Merkmale der Dorfbewohner: Hüte, Helme der Wachen, Brille, Tierohren, Schwänze, Flügel.
# Wird von ruestung3d.py geladen (Teile dorf/… und tier/…), Maße und Bereiche wie dort.
import json, math
import numpy as np
from types import SimpleNamespace

PI, TAU = math.pi, math.tau


def teile(T, g):
    """T: Tabelle der Teile, g: Werkzeuge aus ruestung3d.modelle (R, RU, K, J, kn, fell, …)"""
    g = SimpleNamespace(**g)
    R, RU, kn, V, fell = g.R, g.RU, g.kn, g.V, g.fell
    grid, tube, solid, rivet, ip = g.grid, g.tube, g.solid, g.rivet, g.ip
    CX, CZ = 0, .040                                  # Mitte des Kopfes
    AU = g.K.h['auge']
    fest = lambda o, m='schale': (o.__setitem__(m, 1), o)[1]

    def muster(m, fn, dunkel, bump=.6):
        """Flechtwerk, Ketten und Nähte: fn baut aus x, y, z (Meter, Kopfmitte) einen Wert 0..1, dunkel = Farbe der Fugen"""
        nt = m.node_tree
        N, L = nt.nodes, nt.links
        p = N[m['p']]

        def mo(op, a, b=None):
            n = N.new('ShaderNodeMath')
            n.operation = op
            for i, q in enumerate((a, b)):
                if q is not None:
                    if isinstance(q, (int, float)):
                        n.inputs[i].default_value = q
                    else:
                        L.new(q, n.inputs[i])
            return n.outputs[0]
        tc, xyz = N.new('ShaderNodeTexCoord'), N.new('ShaderNodeSeparateXYZ')
        L.new(tc.outputs['Object'], xyz.inputs[0])
        x, y, z = (mo('DIVIDE', o, 7) for o in xyz.outputs)
        w = fn(mo, x, y, mo('SUBTRACT', z, CZ))
        mx = N.new('ShaderNodeMix')
        mx.data_type, mx.blend_type, mx.inputs[0].default_value = 'RGBA', 'MULTIPLY', 1
        L.new(p.inputs['Base Color'].links[0].from_socket, mx.inputs[6])
        rp = N.new('ShaderNodeValToRGB')
        rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (*dunkel, 1), (1, 1, 1, 1)
        rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = .12, .62
        L.new(w, rp.inputs[0])
        L.new(rp.outputs[0], mx.inputs[7])
        L.new(mx.outputs[2], p.inputs['Base Color'])
        b = N.new('ShaderNodeBump')
        b.inputs['Strength'].default_value = bump
        L.new(w, b.inputs['Height'])
        if p.inputs['Normal'].links:
            L.new(p.inputs['Normal'].links[0].from_socket, b.inputs['Normal'])
        L.new(b.outputs[0], p.inputs['Normal'])
        return m

    def ringe(je, faeden):
        """Geflochtene Ringe um die Hochachse: je = Breite einer Reihe in Metern, faeden = Halme je Umfang"""
        def f(mo, x, y, z):
            r = mo('SQRT', mo('ADD', mo('MULTIPLY', x, x), mo('MULTIPLY', z, z)))
            s = mo('DIVIDE', mo('SUBTRACT', r, y), je)
            reihe = mo('ABSOLUTE', mo('SINE', mo('MULTIPLY', s, PI)))
            a = mo('ARCTAN2', z, x)
            halm = mo('ABSOLUTE', mo('SINE', mo('ADD', mo('MULTIPLY', a, faeden), mo('MULTIPLY', s, PI * .8))))
            return mo('MULTIPLY', reihe, mo('ADD', .45, mo('MULTIPLY', halm, .55)))
        return f

    def maschen(mo, x, y, z):
        """Kettenglieder auf beliebigen Flächen"""
        q = lambda a, b: mo('ABSOLUTE', mo('SINE', mo('MULTIPLY', mo('ADD', a, b), PI / .014)))
        return mo('MULTIPLY', q(mo('ADD', x, z), y), q(mo('SUBTRACT', x, z), y))

    filz = lambda n='c1_filz', h=1: R.mat(n, [(.3, (.50 * h, .49 * h, .47 * h)), (.55, (.66 * h, .65 * h, .63 * h)), (.8, (.80 * h, .79 * h, .77 * h))], scale=9, rough=.95, bump=.4, bscale=70, ao=.5)
    stroh = lambda: muster(R.mat('c1_stroh', [(.25, (.58, .53, .44)), (.5, (.86, .82, .74)), (.75, (1, .97, .90))], scale=16, stretch=(1, 3, 1), rough=.8, bump=.2, ao=.45), ringe(.0075, 62), (.30, .23, .15))
    kette = lambda: muster(R.mat('m6_kette', [(.3, (.30, .305, .32)), (.7, (.60, .61, .63))], scale=20, rough=.42, metal=.8, bump=0, ao=.5), ringe(.0062, 58), (.05, .05, .055), 1)

    def hut(profil, m, a=.099, b=.119, y0=.872, cz=CZ + .008, kipp=.10, nu=32, form=lambda w, v, r, y: (r, y), dick=.004):
        """Drehform auf ovalem Kopf. profil: (Halbmesser, Höhe) mit 1 = Kopfumfang; kipp: vorn höher als hinten"""
        def f(u, v):
            w = u * TAU
            r, y = profil[round(v * (len(profil) - 1))]
            r, y = form(w, v, r, y)
            ax, bz = (a * r, b * r) if r <= 1 else (a + .108 * (r - 1), b + .108 * (r - 1))
            x, z = ax * math.cos(w), bz * math.sin(w)
            return x, y0 + y + z * kipp, cz + z
        o = grid('hut', f, nu, len(profil), m, wrapu=True, raw=True)
        return (solid(o, dick, 1) if dick else o), f

    def band(f, v, h, m, raus=.003):
        """Hutband: schmaler Streifen über der Krempe"""
        def q(u, w):
            x, y, z = f(u, v)
            k = 1 + raus / math.hypot(x, z - CZ)
            return x * k * (1 - .03 * w), y + (w - .15) * h, CZ + (z - CZ) * k * (1 - .03 * w)
        return fest(grid('band', q, 28, 3, m, wrapu=True, raw=True))

    # ================================================================ Hüte
    def strohhut():
        P = [(.02, .108), (.30, .107), (.58, .101), (.80, .087), (.93, .062), (.98, .030), (1.0, .002), (1.25, -.004), (1.55, -.006), (1.85, -.010), (2.10, -.017)]

        def form(w, v, r, y):                         # Krempe leicht gewellt und ausgefranst
            k = max(0, r - 1)
            return r * (1 + .012 * math.sin(w * 11) * k), y + k * (.014 * math.sin(w * 2 + .8) + .006 * math.sin(w * 5 + 2))
        o, f = hut(P, stroh(), form=form, nu=36)
        kn([o, band(f, .54, .020, RU.hide_dark())], 'head')
        z = np.random.default_rng(4)
        m, vs, fs = stroh(), [], []
        for i in range(46):                           # lose Halme am Rand
            u = i / 46 + z.normal(0, .006)
            p, q = V(f(u % 1, 1)), V(f((u + z.normal(0, .02)) % 1, .9))
            d = (p - q).normalized()
            t = V((-d.z, 0, d.x)) * .0016
            k = len(vs)
            vs += [p - t - d * .004, p + t - d * .004, p + d * z.uniform(.006, .020) + V((0, z.normal(0, .003), 0))]
            fs.append((k, k + 1, k + 2))
        kn(R.obj('halme', vs, fs, m), 'head')
    T['dorf/stroh'] = strohhut

    def filzhut():
        P = [(.02, .098), (.28, .100), (.55, .108), (.74, .104), (.88, .080), (.96, .040), (1.0, .002), (1.22, -.003), (1.45, -.004), (1.62, -.002)]

        def form(w, v, r, y):                         # Kniff oben, Delle vorn, seitlich aufgebogene Krempe
            if r < 1:
                y -= .030 * math.exp(-(r * math.cos(w) / .26) ** 2) * (r < .8)
                r *= 1 - .10 * math.exp(-((y - .085) / .03) ** 2) * max(0, math.sin(w)) ** 2
            k = max(0, r - 1)
            return r, y + k * (.050 * math.cos(w) ** 2 - .022 * max(0, math.sin(w)) - .010)
        o, f = hut(P, filz(), form=form, nu=36)
        kn([o, band(f, .62, .022, RU.hide_dark())], 'head')
        # Feder im Hutband
        fm = R.mat('h8_feder', [(.35, (.30, .22, .15)), (.5, (.52, .42, .30)), (.7, (.74, .66, .52))], scale=3, stretch=(2, 9, 1), rough=.75, bump=.4)
        c = V(f(.02, .6))

        def fe(u, v):
            b = .011 * math.sin(min(1, v * 2.5 + .1) * PI / 2) * math.sqrt(max(0, 1 - max(0, (v - .55) / .45) ** 2))
            return c.x + .006 + .030 * v * v, c.y + .012 + .088 * v + (u - .5) * .008, c.z - .020 - .070 * v + (u - .5) * 2 * b
        kn(solid(grid('feder', fe, 5, 9, fm, raw=True), .0012), 'head')
    T['dorf/filz'] = filzhut

    def baecker():
        m = R.mat('c1_leinen', [(.3, (.78, .77, .74)), (.55, (.90, .89, .87)), (.8, (.98, .97, .95))], scale=5, rough=.9, bump=.3, bscale=60, ao=.55)
        P = [(.02, .128), (.40, .130), (.78, .124), (1.10, .106), (1.24, .080), (1.22, .058), (1.08, .042), (1.0, .036), (1.01, .018), (1.01, -.006)]

        def form(w, v, r, y):                         # Bausch mit Falten, weich nach einer Seite gesunken
            k = math.exp(-((y - .085) / .045) ** 2) * min(1, r * 1.4)
            return r * (1 + .050 * k * math.sin(w * 13) + .03 * k * math.sin(w * 5 + 1)), y - .020 * max(0, r - .3) * max(0, math.cos(w - .5)) * (y > .05)
        kn(hut(P, m, form=form, nu=52, a=.098, b=.118, dick=0)[0], 'head')
    T['dorf/baecker'] = baecker

    def barett():
        m = filz('c1_samt')
        P = [(.02, .066), (.45, .068), (.85, .062), (1.18, .046), (1.32, .026), (1.24, .010), (1.06, .002), (1.0, -.002), (1.0, -.016)]

        def form(w, v, r, y):
            k = min(1, r) * (y > .004)
            return r * (1 + .018 * k * math.sin(w * 9)), y + k * (.036 * math.cos(w + .5) * r - .004)
        o, f = hut(P, m, form=form, nu=40, dick=0)
        kn([fest(o)], 'head')
        fm = R.mat('h8_feder', [(.35, (.62, .58, .52)), (.5, (.88, .85, .80)), (.7, (.97, .95, .92))], scale=3, stretch=(2, 9, 1), rough=.75, bump=.4)
        c = V(f(.09, .86))
        for i in range(3):
            def fe(u, v, i=i):
                b = (.019 - .003 * i) * math.sin(min(1, v * 2.5 + .1) * PI / 2) * math.sqrt(max(0, 1 - max(0, (v - .55) / .45) ** 2)) * (1 + .10 * math.sin(v * 40))
                a = .5 + .28 * i
                return c.x + .004 + .045 * v - .035 * v * v * i, c.y + math.sin(a + .9 * v) * .105 * v + (u - .5) * b, c.z - .010 - .150 * v * (1 - .15 * i) + (u - .5) * b
            kn(solid(grid('feder', fe, 5, 10, fm, raw=True), .0012), 'head')
        kn(rivet(tuple(c + V((.004, 0, .002))), .011, RU.BRASS(), (.8, .1, .5)), 'head')
    T['dorf/barett'] = barett

    # ================================================================ Helme der Wachen
    def blech():
        return R.mat('m1_helm', [(.3, (.60, .61, .64)), (.52, (.74, .76, .79)), (.8, (.86, .88, .91))], scale=5, rough=.36, metal=.85, bump=.14, bscale=16, ao=.6)

    def bruenne():
        """Kettengeflecht vom Helmrand über Wangen und Nacken auf die Schultern, Gesicht frei"""
        def f(u, v):
            y = ip(v, (0, .600), (.18, .640), (.45, .710), (.7, .780), (1, .880))
            g_ = ip(v, (0, .02), (.18, .10), (.38, .46), (.6, .82), (1, .92))
            w = PI / 2 + g_ + u * (TAU - 2 * g_)
            r = ip(v, (0, 1.62), (.18, 1.18), (.45, .95), (.7, .97), (1, 1.0))
            fa = 1 + .035 * math.sin(w * 9) * (1 - v) ** 2
            return .098 * r * fa * math.cos(w), y, ip(v, (0, .010), (.4, .030), (1, .046)) + .118 * r * fa * math.sin(w) * (1 if v > .3 else .92)
        kn(fest(grid('bruenne', f, 33, 13, kette(), raw=True)), 'kapuze')

    def eisenhut():
        m = blech()
        P = [(.02, .112), (.32, .108), (.60, .094), (.83, .068), (.97, .034), (1.02, .006), (1.10, -.002), (1.36, -.014), (1.62, -.032), (1.66, -.031)]
        form = lambda w, v, r, y: (r, y + .010 * math.exp(-(r * math.cos(w) / .10) ** 2) * (r < 1.02) * r)   # Grat von vorn nach hinten
        o, f = hut(P, m, form=form, a=.104, b=.124, y0=.876, kipp=.06, nu=36, dick=.003)
        kn([o, tube('rand', [f(u, 1) for u in np.linspace(0, 1, 33)], .0042, m)], 'head')
        kn([rivet(f(i / 14, .52), .0052, RU.BRASS(), (math.cos(i / 14 * TAU), .1, math.sin(i / 14 * TAU))) for i in range(14)], 'head')
        bruenne()
    T['dorf/eisenhut'] = eisenhut

    def feder_(c, d, n, L, b, m, name='feder', nv=6, biegen=.0):
        """Eine Feder von c in Richtung d, Fläche quer zu n"""
        d = V(d).normalized()
        s = d.cross(V(n)).normalized()
        n = s.cross(d).normalized()

        def f(u, v):
            w = b * math.sin(min(1, v * 3 + .15) * PI / 2) * math.sqrt(max(0, 1 - max(0, (v - .62) / .38) ** 2))
            p = V(c) + d * (L * v) + s * ((u - .5) * 2 * w) + n * (.18 * w * (1 - (2 * u - 1) ** 2) + biegen * L * v * v)
            return p.x, p.y, p.z, abs(2 * u - 1) ** .5, v
        return grid(name, f, 3, nv, m, attrs=('kante', 'laenge'), raw=True)

    def federn(n, hell=(.98, .98, .97), rand=(.62, .60, .58)):
        """Federstoff: heller Kiel, feine Strahlen und dunklerer Ansatz"""
        m = R.mat(n, [(.3, tuple(v * .88 for v in hell)), (.7, hell)], scale=4, stretch=(1, 7, 1), rough=.75, bump=.5, bscale=40, ao=.75)
        return m

    def walkhelm():
        m = blech()
        P = [(.02, .118), (.30, .111), (.58, .095), (.82, .068), (.97, .032), (1.03, .000), (1.04, -.016)]
        form = lambda w, v, r, y: (r, y + .008 * math.exp(-(r * math.cos(w) / .09) ** 2) * r)
        o, f = hut(P, m, form=form, a=.103, b=.123, y0=.874, kipp=.05, nu=32, dick=.003)
        gd = RU.BRASS()
        kn([o, tube('reif', [f(u, .94) for u in np.linspace(0, 1, 33)], .0065, gd)], 'head')
        kn([tube('grat', [f(.25, v) for v in np.linspace(1, 0, 7)] + [f(.75, v) for v in np.linspace(.1, 1, 7)], .0050, gd)], 'head')
        z0 = f(.25, 1)
        kn(solid(grid('nase', lambda u, v: ((u - .5) * (.022 + .010 * math.sin(v * PI)), z0[1] + .006 - .058 * v, z0[2] + .004 + .010 * v - .10 * (u - .5) ** 2), 4, 5, m, raw=True), .003, 1), 'head')
        fm = federn('h8_feder')
        for q in (1, -1):                             # Schwingen am Helm
            c = V((q * .106, .888, CZ + .030))
            kn(rivet(tuple(c), .017, gd, (q, .05, .15)), 'head')
            for i in range(9):
                a = 1.38 - i * .155
                L = .150 - .009 * i
                kn(feder_(c + V((q * (.004 + .002 * (i % 2)), -.004 * i * .6, -.004 * i)), (q * .16, math.sin(a), -math.cos(a)), (q, 0, .1), L, .0135, fm, biegen=.10 * -q), 'head')
    T['dorf/walkuere'] = walkhelm

    # ================================================================ Waffenrock der Wachen über dem Kettenhemd
    def waffenrock():
        arm, K = g.arm, g.K
        ke = muster(R.mat('m6_kette', [(.3, (.30, .305, .32)), (.7, (.60, .61, .63))], scale=20, rough=.42, metal=.8, bump=0, ao=.5), maschen, (.05, .05, .055), 1)
        kn(g.huelle('kettenhemd', ke, .004, lambda P, W: (arm(W) > .25) | (P[:, 1] > .50) | (P[:, 1] < .02), 'tunika', ziel=1700), 'haut')
        m = filz('c1_waffenrock')
        o = g.huelle('rock', m, .013, lambda P, W: arm(W) < .80, 'tunika', ziel=2400, glatt=2, unten=-.12, seiten=(.178, .26))
        solid(o, .004, 1)
        kn(o, 'haut')
        o, f = g.schale('guertel', RU.hide_dark(), [.128, .148, .168], .038 if K.fem else .028, 28)
        kn(o, 'rumpf')
        z = f(.25, .5)[2]
        kn([g.box('schnalle', (0, .148, z + .005), (.054, .046, .010), RU.BRASS(), .004), g.box('s', (0, .148, z + .010), (.030, .024, .008), RU.hide_dark(), .003)], {'pelvis': .5, 'spine': .5})
    T['dorf/waffenrock'] = waffenrock

    # ================================================================ Brille
    def brille():
        m, x0, y0 = R.mat('m6_brille', [(.3, (.30, .22, .10)), (.7, (.62, .48, .24))], scale=8, rough=.3, metal=.9, bump=.05, ao=.2), AU[0] + .0035, AU[1] - .002
        z0 = AU[2] + .0165
        for q in (1, -1):
            ri = [(q * x0 + .0195 * math.cos(a), y0 + .0180 * math.sin(a), z0 - .10 * abs(.0195 * math.cos(a) * q + .004)) for a in np.linspace(0, TAU, 19)]
            kn(tube('rand', ri, .0015, m), 'head')
            kn(tube('buegel', [(q * (x0 + .0195), y0 + .004, z0 - .003), (q * (x0 + .030), y0 + .006, z0 - .016), (q * .076, y0 + .008, z0 - .050), (q * .080, y0 + .004, z0 - .100)], .0014, m), 'head')
        kn(tube('steg', [(-x0 + .0190, y0 + .004, z0 - .001), (-.004, y0 + .009, z0 + .004), (.004, y0 + .009, z0 + .004), (x0 - .0190, y0 + .004, z0 - .001)], .0016, m), 'head')
    T['brille/helm'] = brille

    # ================================================================ Tierohren und Schwänze
    def pelz(n='c1_fell'):
        m = R.mat(n, [(.3, (.46, .44, .42)), (.55, (.72, .70, .68)), (.8, (.92, .90, .88))], scale=16, stretch=(1, .28, 1), rough=.95, bump=.8, bscale=44, ao=.6)
        return m

    def haare(o, n, L, m, breite, droop, seed, wohin=None):
        """Haarbüschel auf einer Fläche, in Farbe des Stoffs m"""
        z = np.random.default_rng(seed)
        ps = [p for p in o.data.polygons]
        w = np.array([p.area for p in ps])
        vs, fs = [], []
        for i in z.choice(len(ps), n, p=w / w.sum()):
            q = ps[i]
            c = [o.data.vertices[k].co for k in q.vertices]
            a, b = z.random(2)
            p0 = c[0].lerp(c[1], a).lerp(c[-1].lerp(c[2 % len(c)], a), b)
            d = q.normal.copy()
            if wohin:
                d = d * .45 + V(wohin(p0))
            d = (d + V((0, -droop, 0)) + V(z.normal(0, .16, 3))).normalized()
            t = d.cross(q.normal + V(z.normal(0, .3, 3))).normalized() * breite
            l, k = L * z.uniform(.7, 1.3), len(vs)
            vs += [p0 - t, p0 + t, p0 + d * l]
            fs.append((k, k + 1, k + 2))
        return R.obj('haare', vs, fs, m)

    NORM = {}

    def busch(name, vs, fs, m):
        # Büschel bekommen die Normale der Haut darunter, sonst blitzen einzelne Haare weiß auf
        o = R.obj(name, vs, fs, m)
        for f in o.data.polygons:
            f.use_smooth = True
        o.data.normals_split_custom_set_from_vertices(NORM.pop(id(vs)))
        return o

    def strich(vs, fs, P, N, dirs, L, br, z):
        for p, n, d, l in zip(P, N, dirs, L):
            d = V(d).normalized()
            t = d.cross(V(n) + V(z.normal(0, .25, 3)))
            if t.length < 1e-4:
                continue
            t = t.normalized() * br
            if t.cross(d).dot(V(n)) < 0:                     # Vorderseite nach außen
                t = -t
            k = len(vs)
            m = V(p) + d * l * .55 + V(n) * l * .10
            vs += [tuple(V(p) - t), tuple(V(p) + t), tuple(m + t * .7), tuple(m - t * .7), tuple(V(p) + d * l)]
            fs += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]
            nv = (V(n).normalized() + d * .25).normalized()
            NORM.setdefault(id(vs), []).extend([tuple(nv)] * 5)

    def ohr_(c, hx, n, hoch, breit, m, inn, hell, z, spitz=1.25, knick=0):
        hx, n = V(hx).normalized(), V(n).normalized()
        s = hx.cross(n).normalized()
        n = s.cross(hx).normalized()

        def scha(u, v, t=0):
            a = (u - .5) * PI * 1.30
            w = breit * (1 - v ** spitz) ** .78 * (1 + .30 * math.sin(v * PI))
            return V(c) + hx * (hoch * v - .014) + s * (w * math.sin(a)) - n * ((w * .62 - t) * math.cos(a) - .014 * v) + n * (knick * max(0, v - .45) ** 2)
        o = grid('ohr', lambda u, v: tuple(scha(u, v)), 11, 9, m, raw=True)
        o2 = grid('innen', lambda u, v: tuple(scha(1 - u, v * .97, .0035)), 9, 7, inn, raw=True)
        for t, soll in ((o, -1), (o2, 1)):
            if sum(f.normal.dot(n) * f.area for f in t.data.polygons) * soll < 0:
                t.data.flip_normals()
        vs, fs, hv, hf = [], [], [], []
        for i in range(60):                                    # Fellrand außen
            u, v = z.random(), z.random() * .8
            p = scha(u, v)
            strich(vs, fs, [p], [p - V(c)], [hx + n * z.normal(0, .15) + s * (u - .5) * .5], [.014 * z.uniform(.7, 1.3)], .0022, z)
        for i in range(20):                                    # helle Büschel innen
            p = scha(.12 + .76 * z.random(), .02 + .30 * z.random(), .004)
            strich(hv, hf, [p], [n], [hx * .9 + n * .5 + s * z.normal(0, .35)], [hoch * z.uniform(.18, .34)], .0019, z)
        kn([o, o2, busch('rand', vs, fs, m), busch('tuft', hv, hf, hell)], 'head')

    # Große, aufrechte Ohren oben auf dem Kopf, sie stehen aus dem Haar heraus
    def gross(q_, hx, n, hoch, breit, spitz, knick=0):
        def bau():
            m = pelz()
            hell = R.mat('h8_hell', [(.3, (.60, .55, .48)), (.7, (.84, .80, .73))], scale=12, stretch=(1, .3, 1), rough=.95, bump=.5, ao=.4)
            inn = R.mat('innen', [(.3, (.66, .60, .56)), (.7, (.88, .83, .78))], scale=6, rough=.85, bump=.3, ao=.2)
            z = np.random.default_rng(11)
            for q in (1, -1):
                ohr_((q * q_[0], q_[1], q_[2]), (q * hx[0], hx[1], hx[2]), (q * n[0], n[1], n[2]), hoch, breit, m, inn, hell, z, spitz, knick)
        return bau
    T['tier/ohrfuchs'] = gross((.050, .915, .056), (.32, 1, -.04), (.30, .06, .94), .126, .041, 1.35)
    T['tier/ohrwolf'] = gross((.050, .915, .056), (.36, 1, -.05), (.30, .06, .94), .116, .043, 1.5)
    T['tier/ohrkatze'] = gross((.051, .917, .060), (.44, 1, -.02), (.28, .06, .95), .102, .043, 1.3)
    def schlappohr():
        m = pelz()
        for q in (1, -1):
            def f(u, v):                              # sitzt oben im Haar, steigt kurz an, knickt und hängt spitz zulaufend nach außen
                a = (u - .5) * 2
                w = .039 * (.70 + .48 * math.sin(v * PI * .85)) * max(0, 1 - v ** 2.6) ** .60
                X = lambda t: ip(t, (0, .046), (.18, .058), (.36, .078), (.54, .096), (.75, .108), (1, .114))
                Y = lambda t: ip(t, (0, .898), (.18, .932), (.36, .949), (.54, .937), (.75, .900), (1, .852))
                x, y, tx, ty = X(v), Y(v), X(min(1, v + .12)) - X(max(0, v - .12)), Y(min(1, v + .12)) - Y(max(0, v - .12))
                l = math.hypot(tx, ty)                # schräg gestellt, damit man die Fläche auch von vorn sieht
                b = (1 - a * a) * .013
                return q * (x + ty / l * a * w * .66 - ty / l * b), y - tx / l * a * w * .66 + tx / l * b, .048 + a * w * .75 + .022 * v
            o = grid('ohr', f, 7, 11, m, raw=True)
            if q < 0:
                o.data.flip_normals()
            kn([haare(o, 120, .013, m, .0026, 1.1, 4)], 'head')
            kn(solid(o, .007, 0), 'head')
    T['tier/ohrhund'] = schlappohr

    # Nasenspitze und Schnurrhaare liegen auf dem Menschengesicht, das sonst unverändert bleibt
    kopfnetz = lambda: g.K.baum(lambda P, W: P[:, 2] > .09, 'head')
    NY = .791 if g.K.fem else .784                    # Höhe der Nasenspitze

    def haut_z(b, x, y):
        q = b.ray_cast(V((x, y, .3)), V((0, 0, -1)))[0]
        return q.z if q else .12

    def nase(oben, unten, breit, spitz, wulst):
        """Kleine Tiernase über der Nasenspitze: oben breit, unten schmal"""
        def bau():
            b = kopfnetz()
            m = R.mat('c1_nase', [(.3, (.70, .69, .68)), (.7, (.90, .89, .88))], scale=40, rough=.38, bump=.25, bscale=90, ao=.25)

            def f(u, v):
                a = u * TAU
                si, co, r = math.sin(a), math.cos(a), v
                y = si * (oben if si > 0 else unten) * r
                x = co * breit * r * (1 - spitz * max(0, -si) ** 1.2) * (1 + .10 * max(0, si))
                return x, NY + y, haut_z(b, x, NY + y) + .0016 - .0020 * r ** 6 + wulst * (1 - r * r)
            o = grid('nase', f, 20, 7, m, wrapu=True, raw=True)
            if sum(q.normal.z * q.area for q in o.data.polygons) < 0:
                o.data.flip_normals()
            kn(fest(o), 'head')
        return bau
    T['tier/nasefuchs'] = nase(.0070, .0075, .0105, .55, .0018)
    T['tier/nasekatze'] = nase(.0055, .0070, .0090, .70, .0010)

    def schnurr():
        b, z = kopfnetz(), np.random.default_rng(3)
        m = R.mat('c1_schnurr', [(.3, (.90, .89, .87)), (.7, (.97, .96, .95))], scale=9, rough=.6, bump=0, ao=0)
        vs, fs = [], []
        for q in (1, -1):
            for i, (x, y, hoch, L) in enumerate([(.0225, -.0125, .20, .066), (.0265, -.0150, .07, .078), (.0240, -.0185, -.07, .080), (.0275, -.0210, -.20, .068)]):
                c = V((q * x, NY + y, haut_z(b, q * x, NY + y) - .001))
                P = [c + V((q * L * t * (1 - .06 * t), L * (hoch * t + .10 * t - .26 * t * t), L * (.34 * t - .42 * t * t))) for t in np.linspace(0, 1, 6)]
                for e in (V((0, 1, 0)), V((0, 0, 1))):       # zwei gekreuzte Bänder, damit sie aus jeder Richtung sichtbar bleiben
                    k = len(vs)
                    for j, p_ in enumerate(P):
                        w = .00075 * (1 - .75 * j / 5)
                        vs += [p_ - e * w, p_ + e * w]
                    fs += [(k + 2 * j, k + 2 * j + 2, k + 2 * j + 3, k + 2 * j + 1) for j in range(5)]
        kn(fest(R.obj('schnurr', [tuple(v) for v in vs], fs, m)), 'head')
    T['tier/schnurr'] = schnurr

    def schwanz(pts, rad, art, weiss=0, n=520, L=.045):
        def bau():
            m = pelz()
            P = [V(p) for p in pts]

            def linie(v):
                k = min(len(P) - 1.001, v * (len(P) - 1))
                i = int(k)
                t = k - i
                a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
                return .5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)

            def f(u, v):
                p, q = linie(v), linie(min(1, v + .02)) - linie(max(0, v - .02))
                q.normalize()
                e1 = q.cross(V((1, 0, 0))).normalized()
                e2 = q.cross(e1)
                r = np.interp(v, np.linspace(0, 1, len(rad)), rad)
                return tuple(p + (e1 * math.cos(u * TAU) + e2 * math.sin(u * TAU)) * r)
            nv = 17
            kw = {'pelvis': .72, 'thigh_l': .14, 'thigh_r': .14}
            def lauf(p):                              # Haare liegen zur Spitze hin
                v = min(np.linspace(0, 1, 40), key=lambda t: (linie(t) - p).length)
                return tuple((linie(min(1, v + .03)) - linie(max(0, v - .03))).normalized() * 1.1)
            g_ = 1 - weiss
            o = grid('schwanz', lambda u, v: f(u, v * g_), 11, nv, m, wrapu=True, raw=True)
            kn([fest(o), haare(o, round(n * g_), L, m, L * .13, .12, 6, lauf)], kw)
            if weiss:
                h = R.mat('h8_spitze', [(.3, (.74, .71, .66)), (.7, (.95, .93, .89))], scale=16, stretch=(1, .3, 1), rough=.95, bump=.7, ao=.5)
                o = grid('spitze', lambda u, v: f(u, g_ + v * weiss), 11, 7, h, wrapu=True, raw=True)
                kn([fest(o), haare(o, round(n * weiss * 1.5), L, h, L * .13, .1, 7, lauf)], kw)
        return bau
    BUSCH = [(0, .100, -.110), (.004, .020, -.215), (.012, -.110, -.300), (.020, -.260, -.330), (.026, -.390, -.300), (.030, -.480, -.265)]
    T['tier/schwfuchs'] = schwanz(BUSCH, [.020, .038, .060, .070, .056, .006], 'fuchs', .24)
    T['tier/schwwolf'] = schwanz(BUSCH, [.022, .040, .056, .060, .044, .005], 'wolf')
    T['tier/schwkatze'] = schwanz([(0, .100, -.110), (.004, .000, -.190), (.016, -.130, -.265), (.040, -.250, -.330), (.075, -.290, -.430), (.110, -.215, -.505), (.125, -.110, -.500)], [.018, .021, .021, .020, .020, .019, .008], 'katze', n=560, L=.020)
    T['tier/schwhund'] = schwanz([(0, .100, -.110), (0, .090, -.215), (.006, .130, -.320), (.012, .215, -.385), (.016, .310, -.380)], [.020, .026, .027, .022, .004], 'hund', n=460, L=.036)

    # ================================================================ Flügel der Walküren: angelegt, Schwungfedern bis zu den Waden
    def fluegel():
        m = federn('c1_feder')
        z = np.random.default_rng(8)
        for q in (1, -1):
            # Arm: vom Schulterblatt nach oben außen, am Handgelenk Knick, dann abwärts
            arm = [V(p) for p in ((q * .050, .520, -.150), (q * .130, .640, -.200), (q * .225, .735, -.225), (q * .300, .700, -.235), (q * .335, .600, -.235))]
            li = lambda t: (lambda k, i: arm[i].lerp(arm[i + 1], k - i))(t * 3.999, int(t * 3.999))
            o = tube('arm', [tuple(p) for p in arm], [.030, .036, .036, .030, .016], m)
            stuecke = [o]
            aus = V((q * .15, 0, -1)).normalized()
            for reihe, (n, L0, L1, b, tief, t0, t1) in enumerate(((13, .46, .98, .034, .018, .04, 1), (12, .30, .50, .032, .032, .02, .97), (12, .17, .26, .027, .044, .0, .95), (12, .10, .13, .022, .052, .0, .95))):
                for i in range(n):
                    t = t0 + (t1 - t0) * i / (n - 1)
                    c = li(min(t, .9999)) + aus * (tief - .016 + .002 * (i % 2))
                    a = -.16 + .30 * t                        # innen nach innen unten, außen leicht nach außen
                    d = (q * a, -1, -.10 + .05 * reihe)
                    stuecke.append(feder_(c + V((0, .012 * reihe, 0)), d, aus, (L0 + (L1 - L0) * t ** 1.2) * z.uniform(.96, 1.04), b, m, nv=7 if reihe < 2 else 4, biegen=.05 * (1 if reihe else .6)))
            kn(stuecke, {'chest': 1})
    T['tier/fluegel'] = fluegel

    # ================================================================ Sattel und Rossharnisch, gemessen am fertigen Tier (Maße wie im Tiermodell)
    def reittier(name):
        from mathutils.bvhtree import BVHTree
        import ruestung3d
        try:
            P, F, N, W = (Q := ruestung3d.Koerper(name)).teil(*[k for k in Q.h['r'] if k != 'augen'])
        except FileNotFoundError:
            return None
        ix = [Q.B.index(k) for k in ('body', 'hips')]
        g_ = W[:, ix].sum(1) > .35
        return BVHTree.FromPolygons([tuple(p) for p in P], [tuple(t) for t in F if g_[t].any()])

    def sattelzeug(name, hoch, z0, tief, mitte, harnisch):
        b = reittier(name)
        if b is None:
            return
        c0 = lambda z: V((0, mitte, z))

        def haut(w, z, ab):                               # w: 0 = Rücken, +-PI/2 = Flanke
            d = V((math.sin(w), math.cos(w), 0))
            h = b.ray_cast(c0(z) + d * 1.2, -d, 1.2)
            r = 1.2 - h[3] if h[0] is not None else .2
            return c0(z) + d * (r + ab + (.030 if name == 'kamel' and not harnisch else 0))    # über dem Fell

        def glatt(w, z, ab):                              # über Unebenheiten gemittelt
            return sum((haut(w + dw, z + dz, ab) for dw in (-.09, 0, .09) for dz in (-.04, 0, .04)), V((0, 0, 0))) / 9

        def feld(n_, m, wm, za, ze, ab, nu, nv, saum_=None, form=lambda u, v: 0):
            f = lambda u, v: tuple(glatt((u - .5) * 2 * wm, za + (ze - za) * v, ab + form(u, v)))
            o = fest(grid(n_, f, nu, nv, m, raw=True))
            t = [o]
            if saum_:
                rand = [f(0, v) for v in np.linspace(0, 1, 9)] + [f(u, 1) for u in np.linspace(0, 1, 17)[1:]] + [f(1, v) for v in np.linspace(1, 0, 9)[1:]] + [f(u, 0) for u in np.linspace(1, 0, 17)[1:]]
                t.append(tube('saum', rand, .009, saum_))
            return t

        if harnisch:
            m = R.mat('m1_platte', [(.3, (.60, .61, .64)), (.52, (.74, .76, .79)), (.8, (.86, .88, .91))], scale=5, rough=.36, metal=.85, bump=.14, bscale=16, ao=.6)
            for k in range(3):                            # Flankenplatten in drei Lagen, vorn und hinten
                for za, ze in ((z0 + .16, z0 + .50), (z0 - .72, z0 - .30)):
                    for q in (1, -1):
                        wa, we = .42 + .42 * k, .92 + .42 * k
                        f = lambda u, v, q=q, wa=wa, we=we, za=za, ze=ze, k=k: tuple(glatt(q * (wa + (we - wa) * v), za + (ze - za) * u, .034 + .010 * k + .012 * v))
                        o = fest(grid('platte', f, 8, 5, m, raw=True))
                        kn([o, tube('rand', [f(u, 1) for u in np.linspace(0, 1, 9)], .008, RU.BRASS())] + [rivet(f(u, .85), .011, RU.BRASS(), (q, .2, 0)) for u in (.12, .5, .88)], 'chest')
            return
        dk, le, br = RU.hide_dark(), RU.hide('leder'), RU.BRASS()
        decke = R.mat('c1_decke', [(.3, (.62, .60, .57)), (.6, (.86, .84, .80))], scale=7, rough=.95, bump=.5, bscale=55, ao=.4)
        kn(feld('decke', decke, 1.18, z0 - .40, z0 + .34, .016, 25, 11, RU.cloth('borte')), 'chest')
        kn(feld('blatt', le, .98, z0 - .24, z0 + .20, .032, 19, 8, dk), 'chest')
        # Sitz: vorn Knauf, hinten hoher Zwiesel
        def sitz(u, v):
            w, z = (u - .5) * 1.24, z0 - .27 + .50 * v
            h = .050 + hoch * (.80 * math.exp(-((v - .02) / .13) ** 2) * math.cos(w * 1.1) ** 2 + .62 * math.exp(-((v - .98) / .10) ** 2) * math.exp(-(w / .34) ** 2)) - .012 * math.sin(v * PI)
            return tuple(glatt(w, z, h * (1 - (abs(u - .5) * 2) ** 5 * .6)))
        kn([fest(grid('sitz', sitz, 15, 15, le, raw=True)), tube('naht', [sitz(u, .985) for u in np.linspace(.1, .9, 11)], .012, dk), tube('naht', [sitz(u, .015) for u in np.linspace(.06, .94, 13)], .012, dk)], 'chest')
        k = V(sitz(.5, .99))
        kn([rivet(tuple(k + V((0, .012, .010))), .034, br, (0, 1, .4))], 'chest')
        for z in (z0 + .10, z0 - .16):                    # Bauchgurte
            kn(fest(grid('gurt', lambda u, v: tuple(glatt((.90 + u * (TAU - 1.80)), z + (v - .5) * .055, .010)), 25, 3, dk, raw=True)), 'chest')
        for q in (1, -1):                                 # Bügelriemen und Steigbügel
            oben, zb = glatt(q * .80, z0 - .02, .050), z0 + .02
            unten = V((q * (abs(glatt(q * 1.45, zb, 0).x) + .070), mitte - tief, zb))
            kn(solid(grid('riemen', lambda u, v: tuple(oben.lerp(unten + V((0, .13, 0)), v) + V((q * .045 * math.sin(v * PI), 0, (u - .5) * .042))), 3, 8, dk, raw=True), .008, 0), 'chest')
            kn(g.box('schnalle', tuple(oben.lerp(unten, .45) + V((q * .050, 0, 0))), (.014, .050, .058), br, .004), 'chest')
            ei = R.mat('m6_buegel', [(.3, (.36, .36, .38)), (.7, (.66, .67, .70))], scale=9, rough=.4, metal=.85, bump=.2, ao=.4)
            kn([tube('buegel', [tuple(unten + V((q * -.052 * math.cos(a) * 1.0, .125 * math.sin(a) ** .8, 0))) for a in np.linspace(0, PI, 11)], .0095, ei), g.box('tritt', tuple(unten + V((0, -.004, 0))), (.112, .016, .070), ei, .004)], 'chest')
    if g.K.fem:
        return
    T['sattel/pferd'] = lambda: sattelzeug('pferd', .13, -.02, .42, 1.18, False)
    T['sattel/panzerpferd'] = lambda: sattelzeug('pferd', 0, -.02, 0, 1.18, True)
    T['sattel/kamel'] = lambda: sattelzeug('kamel', .13, -.02, .25, 1.24, False)
    T['sattel/panzerkamel'] = lambda: sattelzeug('kamel', 0, -.02, 0, 1.24, True)
