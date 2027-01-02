# Ausrüstung für die Figuren: gleiche Formen und Stoffe wie die Icons (tools/icons/ruestung.py), an Körper und Knochen angepasst.
# Aufruf:  python3 ruestung3d.py bau mensch|frau ORDNER set/teil …    (je Teil eine .npz)
#          python3 ruestung3d.py pack mensch|frau ORDNER [set …]     (je Set modelle/rs_<set>_m|f.bin + _f.webp + _n.webp)
# Maße wie im Körpermodell: Y oben, +Z vorn. Bereiche (Farbe im Spiel): 1 Stoff/Leder gefärbt, 2 fest, 3 Metall gefärbt, 6 Metall fest, 8 Fell, Federn und Steine ungefärbt.
# Materialnamen bestimmen den Bereich: c1_ = 1, m1_ = 3, h8_ = 8, sonst 2 oder 6.
import glob, json, math, os, struct, sys
import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import moebel3d
AUS = os.path.join(HIER, '..', '..', 'modelle')
DT = np.dtype([('p', '<i2', 3), ('r', '<i2'), ('n', 'i1', 4), ('t', 'i1', 4), ('u', '<u2', 2), ('j', 'u1', 4), ('w', 'u1', 4)])
PI, TAU = math.pi, math.tau
ip = lambda t, *k: float(np.interp(t, [a for a, _ in k], [b for _, b in k]))


class Koerper:
    """Liest das fertige Körpermodell und misst daran Umfang und Knochengewichte"""

    def __init__(s, name):
        b = open(os.path.join(AUS, name + '.bin'), 'rb').read()
        l = struct.unpack('<I', b[4:8])[0]
        s.h = h = json.loads(b[8:8 + l])
        v = np.frombuffer(b, DT, h['v'], 8 + l)
        s.T = np.frombuffer(b, '<u2', h['i'], 8 + l + h['v'] * 28).reshape(-1, 3).astype(int)
        s.P, s.N, s.J, s.B = v['p'] / 32767 * h['s'], v['n'][:, :3] / 127, h['j'], h['b']
        s.W = np.zeros((len(v), 19))
        for k in range(4):
            np.add.at(s.W, (np.arange(len(v)), v['j'][:, k]), v['w'][:, k] / 255)
        s.fem = name != 'mensch'

    def teil(s, *namen):
        """Netz einzelner Körperteile (Punkte, Dreiecke), Nähte verschweißt"""
        t = np.concatenate([s.T[a // 3:(a + n) // 3] for a, n in (s.h['r'][k] for k in namen)])
        i, t = np.unique(t, return_inverse=True)
        q, f, inv = np.unique(np.round(s.P[i], 5), axis=0, return_index=True, return_inverse=True)
        t = inv.ravel()[t.reshape(-1, 3)]
        n = np.zeros((len(q), 3))
        np.add.at(n, inv.ravel(), s.N[i])
        return q, t, n / np.linalg.norm(n, axis=1, keepdims=True).clip(1e-6), s.W[i][f]

    def baum(s, maske, *namen):
        from mathutils.bvhtree import BVHTree
        P, T, N, W = s.teil(*namen)
        g = maske(P, W)
        return BVHTree.FromPolygons([tuple(p) for p in P], [tuple(t) for t in T if g[t].all()])


def modelle(R, N, M, K):
    import bpy
    import ruestung as RU
    import ausruestung as A
    from mathutils import Vector
    grid, tube, box, lathe, ring, solid, rivet = R.grid, R.tube, R.box, R.lathe, R.ring, RU.solid, RU.rivet
    J, B = K.J, K.B
    ix = B.index
    blech = lambda n='m1_platte': R.mat(n, [(.3, (.50, .51, .53)), (.52, (.62, .635, .66)), (.8, (.70, .715, .74))], scale=5, rough=.34, metal=.85, bump=.12, bscale=16, ao=.7)
    pl, br, dk = blech, lambda: RU.BRASS(), lambda: RU.DARK()
    led, ledd, stoff = lambda: RU.hide('c1_leder'), lambda: RU.hide_dark('lederd'), lambda: RU.cloth('c1_stoff')
    V = Vector
    seite = {'l': 1, 'r': -1}

    def kn(o, b, **k):
        """Knochen: Name = starr, dict = feste Mischung, 'haut' = wie der Körper darunter"""
        for q in (o if isinstance(o, (list, tuple)) else [o]):
            q['kn'] = json.dumps(b)
        return o if isinstance(o, list) else [o]

    # ---- Maßnehmen: äußerster Punkt des Körpers um eine Knochenachse
    arm = lambda W: W[:, [ix(x) for x in ('uarm_l', 'uarm_r', 'larm_l', 'larm_r', 'hand_l', 'hand_r')]].sum(1)
    rumpf = K.baum(lambda P, W: arm(W) < .45, 'tunika')
    glied = {}
    for s in 'lr':
        glied['arm' + s] = K.baum(lambda P, W, s=s: (P[:, 0] * seite[s] > .1), 'tunika', 'hands')
        glied['bein' + s] = K.baum(lambda P, W, s=s: (P[:, 0] * seite[s] > .005), 'hose', 'stiefel')

    def strahl(b, c, d, R0=.35, ersatz=.06):
        c, d = V(c), V(d).normalized()
        h = b.ray_cast(c + d * R0, -d, R0)
        return R0 - h[3] if h[0] is not None else ersatz

    def ringmass(b, c, e1, e2, n=20, R0=.35, ersatz=.06):
        r = np.array([strahl(b, c, V(e1) * math.cos(a) + V(e2) * math.sin(a), R0, 0) for a in np.arange(n) * TAU / n])
        r[r <= 0] = r[r > 0].mean() if (r > 0).any() else ersatz
        r = np.maximum(r, np.maximum(np.roll(r, 1), np.roll(r, -1)) * .97)      # Falten überbrücken
        return (r + np.roll(r, 1) + np.roll(r, -1)) / 3

    def rohr(name, b, A0, A1, t0, t1, m, ab=.012, nu=16, nv=5, form=lambda a, v: 0, a0=0, a1=TAU, dick=0, R0=.16, vorn=(0, 0, 1)):
        """Schale um ein Glied: von A0 nach A1 (Anteile t0..t1), Abstand ab, form(a, v) verändert den Halbmesser"""
        A0, A1 = V(A0), V(A1)
        ax = (A1 - A0).normalized()
        e2 = (V(vorn) - ax * V(vorn).dot(ax)).normalized()
        e1 = e2.cross(ax)
        ms = [ringmass(b, A0 + (A1 - A0) * (t0 + (t1 - t0) * j / (nv - 1)), e1, e2, 20, R0) for j in range(nv)]
        voll = abs(a1 - a0 - TAU) < 1e-3

        def f(u, v):
            a = a0 + (a1 - a0) * u
            q = ms[round(v * (nv - 1))]
            r = np.interp(a % TAU, np.arange(21) * TAU / 20, np.r_[q, q[0]]) + ab + form(a, v)
            p = A0 + (A1 - A0) * (t0 + (t1 - t0) * v) + e1 * r * math.cos(a) + e2 * r * math.sin(a)
            return tuple(p)
        o = grid(name, f, nu, nv, m, wrapu=voll, raw=True)
        o['schale'] = 1
        return (solid(o, dick, 1) if dick else o), f

    def huelle(name, m, ab, maske, *namen, ziel=700, glatt=0, unten=None, seiten=None):
        """Kopie eines Körperteils, um ab (Zahl oder Funktion der Punkte) nach außen versetzt: sitzt wie Kleidung"""
        P, T, n, W = K.teil(*namen)
        T = T[maske(P, W)[T].all(1)]
        i, T = np.unique(T, return_inverse=True)
        T = T.reshape(-1, 3)
        o = R.obj(name, P[i] + n[i] * (ab(P[i])[:, None] if callable(ab) else ab), [tuple(t) for t in T], m)
        if unten is not None or seiten:
            import bmesh
            bm = bmesh.new()
            bm.from_mesh(o.data)
            def schnitt(co, no, nur=lambda f: True):
                g = [f for f in bm.faces if nur(f.calc_center_median())]
                g += list({e for f in g for e in f.edges}) + list({v for f in g for v in f.verts})
                bmesh.ops.bisect_plane(bm, geom=g, dist=1e-6, plane_co=co, plane_no=no, clear_outer=True)
            if unten is not None:
                schnitt((0, unten, 0), (0, -1, 0))
            for q in (1, -1) if seiten else ():
                schnitt((q * seiten[0], 0, 0), (q, 0, 0), lambda c, q=q: c.y > seiten[1] and c.x * q > .05)
            bm.to_mesh(o.data)
            bm.free()
            o.data.shade_smooth()
        if glatt:
            q = o.modifiers.new('g', 'SMOOTH')
            q.iterations, q.factor = glatt, .5
        if len(T) > ziel:
            o.modifiers.new('d', 'DECIMATE').ratio = ziel / len(T)
        return o

    # Rumpfquerschnitt: Breite, Tiefe vorn und hinten je Höhe
    def quer(y):
        c = (0, y, .02)
        return [strahl(rumpf, c, d, .35, 0) for d in ((1, 0, 0), (0, 0, 1), (0, 0, -1), (-1, 0, 0))]
    YS = np.linspace(-.10, .62, 25)
    QU = np.array([quer(y) for y in YS])
    QU[:, 0] = np.minimum(np.maximum(QU[:, 0], QU[:, 3]), .205)
    for i, y in enumerate(YS):               # über der Achsel ist der Rumpf seitlich offen
        if y > .34:
            QU[i, 0] = ip(y, (.34, .168), (.46, .176), (.53, .172), (.57, .150), (.62, .105))
        for k in (1, 2):
            if QU[i, k] <= 0:
                QU[i, k] = QU[i - 1, k] * .93

    def schale(name, m, ys, ab, nu=28, n=2.5, form=lambda a, v, x, y, z: 0, w=lambda y: 1, a0=0, a1=TAU, dick=.007, breit=None, messen=True):
        voll = abs(a1 - a0 - TAU) < 1e-3

        def f(u, v):
            y = ys[round(v * (len(ys) - 1))]
            a = a0 + (a1 - a0) * u
            c, s = math.cos(a), math.sin(a)
            W, F, H = (np.interp(y, YS, QU[:, k]) for k in (0, 1, 2))
            if breit:
                W = min(W, breit(y))
            d = F if s > 0 else H
            k = (abs(c) ** n + abs(s) ** n) ** (-1 / n)
            x, z = (W + ab) * c * k * w(y), (d + ab) * s * k * w(y)
            l = math.hypot(x, z)
            h = strahl(rumpf, (0, y, .02), (x, 0, z), .35, 0) if messen else 0
            q = max(1, (h + ab * .8) / l if y < .52 or abs(c) < .75 else 0) + form(a, v, x, y, z)
            return x * q, y, .02 + z * q
        o = grid(name, f, nu, len(ys), m, wrapu=voll, raw=True)
        o['schale'] = 1
        return (solid(o, dick, 1) if dick else o), f

    def saum(f, v, r, m, n=17, u0=0, u1=1):
        return tube('saum', [f(u, v) for u in np.linspace(u0, u1, n)], r, m)

    # ---- Icon-Modell unverändert übernehmen und auf die Figur setzen
    def icon(fn, kn_, loc, s, mod=RU, rot=(0, 0, 0), natur=(), weg=(), fell=()):
        """natur: Materialien ohne Einfärbung, weg: Objekte weglassen, fell: Objekte als Fellgrund"""
        alt = mod.group
        gr = R.group
        mod.group = lambda ob, l=(0, 0, 0), r=(0, 0, 0), g=1: gr(ob, l, r, g) if g < .6 else gr(ob, (0, 0, 0), (0, 0, 0), 1)   # kleine Gruppen sind Einzelteile
        vor = set(bpy.data.objects)
        fn()
        mod.group = alt
        neu = [o for o in bpy.data.objects if o not in vor]
        for o in neu:
            if o.type == 'EMPTY' and o.parent is None:
                o.rotation_euler = [math.radians(x) for x in rot]
                o.location, o.scale = loc, s if isinstance(s, tuple) else (s,) * 3
        hat = lambda o, namen: any(o.name.startswith(n) for n in namen)
        for o in [o for o in neu if hat(o, weg)]:
            neu.remove(o)
            bpy.data.objects.remove(o)
        for o in neu:
            if hat(o, fell):
                o.data.materials[0] = R.mat('h8_grund', [(0, (.16, .13, .10)), (1, (.40, .35, .29))], scale=14, rough=.9, bump=.6)
            for q in o.material_slots if o.type != 'EMPTY' else ():
                if q.material and any(q.material.name.startswith(n) for n in natur):
                    q.material.name = 'h8_' + q.material.name
        kn([o for o in neu if o.type != 'EMPTY'], kn_)
        return neu

    def fell(o, n, L, dark, light, droop=.5, seed=1, where=None, breite=.042, kurz=1):
        """Fellbüschel wie beim Icon, aber wenige und breite"""
        z = np.random.default_rng(seed)
        o.data.calc_loop_triangles()
        ps = list(o.data.polygons)
        w = np.array([q.area for q in ps])
        mi, no = (np.array([getattr(q, a)[:] for q in ps]) for a in ('center', 'normal'))
        aus = 1 if ((mi - mi.mean(0)) * no * w[:, None]).sum() > 0 else -1      # Fell wächst nach außen
        vs, fs, ton = [], [], []
        for i in z.choice(len(ps), max(40, n // 32), p=w / w.sum()):
            q = ps[i]
            c = [o.data.vertices[k].co for k in q.vertices]
            a, b = z.random(2)
            p0 = c[0].lerp(c[1], a).lerp(c[-1].lerp(c[2 % len(c)], a), b)
            d = (q.normal * aus + V((0, -droop, 0)) + V(z.normal(0, .22, 3))).normalized()
            t = d.cross(V(z.normal(0, 1, 3))).normalized() * breite
            l, k, h = L * kurz * z.uniform(.7, 1.3), len(vs), z.random()
            vs += [p0 - t, p0 + t, p0 + d * l + V((0, -droop * l * .4, 0))]
            fs.append((k, k + 1, k + 2))
            ton += [h * .35, h * .35, min(1, h + .3)]
        m = R.mat('h8_fell', [(0, dark), (1, dark)], rough=.85, bump=0, ao=.3)
        R.attr_mix(m, 'ton', light)
        f = R.obj('fell', vs, fs, m, attrs={'ton': ton})
        f.parent, f.location, f.rotation_euler = o.parent, o.location, o.rotation_euler
        return f
    KOPF = (J['head'][0], .822, .040)
    T = {}

    # ================================================================ Ritter
    def ritter_helm():
        RU.plate, alt = (lambda n='platte': R.mat('m1_helm', [(.3, (.64, .65, .68)), (.52, (.78, .80, .83)), (.8, (.88, .90, .93))], scale=5, rough=.34, metal=.85, bump=.12, bscale=16, ao=.7)), RU.plate
        icon(RU.greathelm, 'head', (0, KOPF[1] - .006, KOPF[2] + .002), (.146, .128, .146))
        RU.plate = alt
        # Halsberge
        o = grid('hals', lambda u, v: ((.182 - .092 * v ** .55) * math.cos(u * TAU), .578 + .115 * v - .030 * (1 - v) * abs(math.sin(u * TAU)), .006 + (.138 - .046 * v ** .7) * math.sin(u * TAU)), 20, 5, pl(), wrapu=True, raw=True)
        kn(solid(o, .006, 1), {'neck': .5, 'chest': .5})

    def ritter_chest():
        m, b = pl(), br()

        def mus(a, v, x, y, z):          # Brustmuskeln und Mittelgrat wie beim Icon
            if math.sin(a) <= 0:
                return 0
            g = .13 * sum(math.exp(-(((x - s * .075) / .062) ** 2 + ((y - .455) / .060) ** 2)) for s in (-1, 1))
            return g + .045 * math.exp(-(x / .012) ** 2) - .05 * math.exp(-((y - .335) / .022) ** 2)
        ys = [.135, .165, .20, .26, .31, .36, .41, .46, .505, .545, .575, .597]
        breit = lambda y: ip(y, (.40, .30), (.46, .172), (.52, .160), (.56, .150), (.60, .118))
        o, f = schale('brust', m, ys, .024 if K.fem else .016, 32, 2.5, mus, dick=0, breit=breit, w=lambda y: ip(y, (.1, 1), (.545, 1), (.575, .92), (.6, .80)))
        kn(o, 'rumpf')
        kn([saum(f, 1, .010, b, 21)], 'rumpf')
        # Gürtel mit Schnalle
        o, g = schale('guertel', ledd(), [.128, .148, .168], .036 if K.fem else .026, 28)
        kn(o, 'rumpf')
        z = g(.25, .5)[2]
        kn([box('schnalle', (0, .148, z + .006), (.062, .050, .012), b, .004), box('s', (0, .148, z + .012), (.034, .026, .008), ledd(), .003)], {'pelvis': .5, 'spine': .5})
        # Bauchreifen: überlappende Schürze
        for k in range(4):
            y1 = .118 - .046 * k
            for a0 in (0, PI):
                o, g = schale('schurz', m, [y1 - .056, y1 - .028, y1], (.032 if K.fem else .026) + .012 * k, 15, 2.3, lambda a, v, x, y, z: .05 * (1 - v), a0=a0 + .04, a1=a0 + PI - .04, dick=0, messen=False)
                kn(o, 'becken')
                kn([tube('rand', [g(u, 0) for u in np.linspace(0, 1, 9)], .0045, b if k == 3 else m)], 'becken')
        for s, q in seite.items():
            S, E, H = V(J['uarm'][s]), V(J['larm'][s]), V(J['hand'][s])
            d = (E - S).normalized()
            # Schulterplatten in vier Lagen
            for k in range(4):
                c = S + d * (.012 + .038 * k) + V((q * .004, .012 - .004 * k, 0))
                e1 = V((0, 0, 1))
                e2 = d.cross(e1) * -q
                r = .098 - .006 * k

                def sp(u, v, c=c, e1=e1, e2=e2, r=r, k=k):
                    a = (u - .5) * PI * 1.25
                    b_ = (.35 if k else -.55) + (1.25 - (.35 if k else -.55)) * v
                    rr = r * math.cos(b_ - 1.05)
                    return tuple(c + d * (r * math.sin(b_ - 1.05) * .95 + .055) + (e2 * math.cos(a) * 1.02 + e1 * math.sin(a) * 1.08) * rr)
                o = grid('schulter', sp, 13, 5, m, raw=True)
                o['schale'] = 1
                kk = {'clav_' + s: .45 - .12 * k, 'uarm_' + s: .55 + .12 * k}
                kn([o, tube('rand', [sp(u, 1) for u in np.linspace(0, 1, 11)], .0048, b if k == 3 else m)], kk)
            kn([rivet(tuple(S + V((q * .042, .037, .0575))), .010, b, (q * .3, .5, .8))], {'clav_' + s: .45, 'uarm_' + s: .55})     # wie die oberste Platte, auf der sie sitzt
            # Oberarm, Ellbogen, Unterarm
            o, g = rohr('oberarm', glied['arm' + s], S, E, .50, .86, m, .010, 14, 4)
            kn([o, tube('rand', [g(u, 1) for u in np.linspace(0, 1, 13)], .004, b)], 'uarm_' + s)
            o = N.egg(tuple(E + V((q * .004, .000, -.006))), (.058, .060, .060), m)
            p2 = R.prism('fluegel', [(0, -.045), (.05, 0), (0, .045), (-.05, 0)], .008, m, .002)
            p2.location, p2.rotation_euler = tuple(E + V((q * .060, .008, .0))), (0, PI / 2, 0)
            kn([o, p2, rivet(tuple(E + V((q * .066, .008, 0))), .011, b, (1 * q, 0, 0))], {'uarm_' + s: .5, 'larm_' + s: .5})
            o, g = rohr('unterarm', glied['arm' + s], E, H, .26, .98, m, .009, 14, 5, lambda a, v: .006 * (1 - v) + (.012 if v == 1 else 0))
            kn([o] + [tube('rand', [g(u, v) for u in np.linspace(0, 1, 13)], .004, b) for v in (0, 1)], 'larm_' + s)
        ke = R.mat('m6_kette', [(.35, (.05, .052, .058)), (.55, (.20, .205, .22)), (.75, (.42, .43, .45))], scale=26, detail=2, rough=.4, metal=.8, bump=.9, bscale=30, ao=.6)
        kn(huelle('kettenhemd', ke, .002, lambda P, W: (arm(W) > .3) | (P[:, 1] > .53) | (P[:, 1] < .06), 'tunika', ziel=1100, unten=-.115), 'haut')
        o = huelle('handschuh', m, .0045, lambda P, W: np.ones(len(P), bool), 'hands', ziel=760)
        kn(o, 'haut')

    def ritter_legs():
        m, b = pl(), br()
        for s, q in seite.items():
            A0, K0, F0 = V(J['thigh'][s]), V(J['calf'][s]), V(J['foot'][s])
            o, g = rohr('schenkel', glied['bein' + s], A0, K0, .36, .90, m, .010, 16, 5, lambda a, v: .005 * max(0, math.sin(a)) ** 6, R0=.2)
            kn([o, tube('rand', [g(u, 0) for u in np.linspace(0, 1, 11)], .0045, b)], 'thigh_' + s)
            c = K0 + V((0, .004, .012))
            rk = max(strahl(glied['bein' + s], c, (math.cos(a), 0, math.sin(a)), .2) for a in np.linspace(0, PI, 7))
            for k, (y, r) in enumerate(((.050, rk + .017), (-.050, rk + .017), (0, rk + .025))):
                def kp(u, v, y=y, r=r, c=c):
                    a, t = -.15 + (PI + .3) * u, (v - .5) * 2
                    rr = r * math.sqrt(1 - .22 * t * t)
                    return c.x + rr * math.cos(a) * .98, c.y + y + t * .045, c.z + rr * math.sin(a) * 1.02 + .006 * max(0, math.sin(a)) ** 10
                kn([solid(grid('knie', kp, 13, 5, m, raw=True), .006, 1)], {'thigh_' + s: .5, 'calf_' + s: .5} if k == 2 else ('calf_' if k else 'thigh_') + s)
            kn([rivet((c.x, c.y, c.z + rk + .031), .013, b)], {'thigh_' + s: .5, 'calf_' + s: .5})
            o, g = rohr('schiene', glied['bein' + s], K0, F0, .13, .88, m, .010, 16, 6, lambda a, v: .010 * max(0, math.sin(a)) ** 14 + .012 * max(0, -math.sin(a)) * (1 - v), R0=.2)
            kn([o] + [tube('rand', [g(u, 1) for u in np.linspace(0, 1, 15)], .0045, b)], 'calf_' + s)

    def ritter_boots():
        m, b = pl(), br()
        hoch = -.66
        o = huelle('schuh', m, .007, lambda P, W: P[:, 1] < hoch, 'stiefel', ziel=900)
        kn(o, 'haut')
        P, T_, n, W = K.teil('stiefel')
        for s, q in seite.items():
            # Folgen: Blechstreifen quer über den Spann
            F0 = V(J['foot'][s])
            zs = P[(P[:, 0] * q > 0) & (P[:, 1] < -.76)][:, 2]
            for i in range(2 if K.fem else 1, 5):
                z = F0.z + .045 + (zs.max() - .03 - F0.z - .045) * i / 4
                g = P[(P[:, 0] * q > 0) & (np.abs(P[:, 2] - z) < .012)]
                if len(g) < 4:
                    continue
                x0, x1, yt = g[:, 0].min(), g[:, 0].max(), min(g[:, 1].max(), -.70)
                cx, w = (x0 + x1) / 2, (x1 - x0) / 2 + .005
                y0 = K.h['boden'] + .012
                kn([tube('folge', [(cx + w * math.cos(a), y0 + (yt + .010 - y0) * math.sin(a) ** .7, z - .012 * math.sin(a)) for a in np.linspace(0, PI, 9)], .0055, m)], 'foot_' + s)
            o, g = rohr('stulpe', glied['bein' + s], J['calf'][s], J['foot'][s], .72, .90, m, .017, 14, 3, lambda a, v: .008 * (1 - v), R0=.2)
            kn([o, tube('rand', [g(u, 0) for u in np.linspace(0, 1, 13)], .0050, b)], 'calf_' + s)
    T.update({'ritter/helm': ritter_helm, 'ritter/chest': ritter_chest, 'ritter/legs': ritter_legs, 'ritter/boots': ritter_boots})

    # ================================================================ Waldläufer
    def wald_helm():
        alt = RU.hide
        RU.hide = lambda n='leder': alt('c1_' + n)
        icon(RU.cap, 'head', (0, KOPF[1] + .062, KOPF[2] + .014), (.118, .122, .148))   # Krempe: siehe HUT in ruestung3d.js
        RU.hide = alt

    def wald_chest():
        m, d, b = led(), ledd(), br()
        o = huelle('weste', m, .011, lambda P, W: arm(W) < .92, 'tunika', ziel=2600, glatt=2, unten=-.085, seiten=(.195, .26))
        solid(o, .008, 1)
        kn(o, 'haut')
        o, g = schale('guertel', d, [.125, .147, .169], .030, 28)
        kn(o, 'rumpf')
        z = g(.25, .5)[2]
        kn([box('schnalle', (0, .147, z + .007), (.056, .056, .012), b, .004), box('s', (0, .147, z + .013), (.030, .030, .008), d, .003)], {'pelvis': .5, 'spine': .5})
        vz = lambda x, y: .02 + strahl(rumpf, (x, y, .02), (0, 0, 1)) + .022
        sch = []
        for i in range(6):               # Schnürung wie beim Icon
            y = .555 - i * .058
            for s in (-1, 1):
                sch += [tube('schnur', [(-s * .026, y + .012, vz(-s * .026, y + .012)), (0, y - .006, vz(0, y) + .005), (s * .026, y - .024, vz(s * .026, y - .024))], .0045, RU.TWINE()), rivet((s * .030, y, vz(s * .03, y) - .002), .0065, b)]
        for s in (-1, 1):
            sch.append(tube('kante', [(s * .040, y, vz(s * .04, y) - .001) for y in np.linspace(.575, .185, 9)], .0055, d))
        # Köchergurt quer über die Brust und Köcher auf dem Rücken
        gu = [(-.115 + .25 * t, .570 - .36 * t) for t in np.linspace(0, 1, 9)]
        sch.append(solid(grid('gurt', lambda u, v: (lambda p: (p[0] + (v - .5) * .022, p[1] + (v - .5) * .030, vz(p[0], p[1]) + .004))((-.115 + .25 * u, .570 - .36 * u)), 9, 2, d, raw=True), .006, 1))
        sch.append(box('gs', (.010, .39, vz(.01, .39) + .010), (.034, .034, .008), b, .003, (0, 0, .96)))
        kn(sch, 'rumpf')
        for s, q in seite.items():
            S, E, H = V(J['uarm'][s]), V(J['larm'][s]), V(J['hand'][s])
            dr = (E - S).normalized()
            e1_ = V((0, 0, 1))
            e2_ = dr.cross(e1_) * -q

            def sp(u, v, c=S + V((0, .010, 0)), e1=e1_, e2=e2_, dr=dr):
                a, b_ = (u - .5) * PI * 1.1, -.5 + 1.7 * v
                r = .088
                return tuple(c + dr * (r * math.sin(b_ - 1.05) + .062) + (e2 * math.cos(a) + e1 * math.sin(a) * 1.05) * r * math.cos(b_ - 1.05))
            kn([solid(grid('schulter', sp, 13, 6, d, raw=True), .006, 1 if q > 0 else -1), tube('naht', [sp(u, .93) for u in np.linspace(0, 1, 11)], .0035, RU.TWINE())], {'clav_' + s: .4, 'uarm_' + s: .6})
            o, g = rohr('armschutz', glied['arm' + s], E, H, .30, .95, d, .007, 14, 5)
            kn([o] + [tube('riemen', [g(u, v) for u in np.linspace(0, 1, 13)], .0045, m) for v in (0, .5, 1)], 'larm_' + s)
            x = q * .098
            kn([box('tasche', (x, .080, vz(x, .09) + .012), (.062, .070, .030), d, .010), rivet((x, .072, vz(x, .09) + .028), .006, b)], {'pelvis': .8, 'spine': .2})

    def wald_koecher():
        m, d, b, sch = led(), ledd(), br(), []
        hz = lambda x, y: .02 - strahl(rumpf, (x, y, .02), (0, 0, -1)) - .022
        A0, A1 = V((-.115, .610, hz(-.09, .54) - .050)), V((.085, .235, hz(.08, .24) - .045))
        ax = (A0 - A1).normalized()
        e1 = ax.cross(V((0, 0, 1))).normalized()
        e2 = ax.cross(e1)
        sch.append(solid(grid('koecher', lambda u, v: tuple(A1 + (A0 - A1) * v + (e1 * math.cos(u * TAU) + e2 * math.sin(u * TAU)) * (.034 + .010 * v)), 12, 4, d, wrapu=True, raw=True), .005, 1))
        for v in (.06, .5, .97):
            sch.append(tube('kr', [tuple(A1 + (A0 - A1) * v + (e1 * math.cos(u) + e2 * math.sin(u)) * (.040 + .010 * v)) for u in np.linspace(0, TAU, 13)], .0055, m if v != .5 else b))
        q = np.random.default_rng(4)
        for i in range(7):               # Pfeile
            a = i * 2.4
            p = A0 + (e1 * math.cos(a) + e2 * math.sin(a)) * .022 * (i > 0) - ax * .04
            t = p + ax * (.125 + q.uniform(-.012, .02))
            sch.append(tube('pf', [tuple(p), tuple(t)], .0032, R.wood('pfeil', (1.3, 1, .7))))
            fm = R.mat('feder%d' % (i % 2), [(0, ((.62, .10, .04), (.78, .74, .64))[i % 2]), (1, ((.78, .18, .08), (.9, .86, .78))[i % 2])], bump=0, ao=0)
            for k in range(2):
                w = (e1 * math.cos(a + k * PI / 2) + e2 * math.sin(a + k * PI / 2)) * .012
                sch.append(R.obj('bef', [tuple(t - ax * .055 - w), tuple(t - ax * .055 + w), tuple(t - ax * .004 + w), tuple(t - ax * .004 - w)], [(0, 1, 2, 3), (3, 2, 1, 0)], fm, smooth=False))
        kn(sch, 'chest')

    def wald_legs():
        d, m = ledd(), led()
        # unter dem Hemd liegt die Hose enger an und bewegt sich mit dem Stoff, sonst blitzt sie beim Laufen durch
        o = huelle('hose', RU.cloth('c1_hose'), lambda P: .006 - .009 * unterm_saum(K, P[:, 1]), lambda P, W: P[:, 1] > -.60, 'hose', ziel=900)
        kn(o, 'hose')
        for s, q in seite.items():
            A0, K0, F0 = J['thigh'][s], J['calf'][s], J['foot'][s]
            o, g = rohr('knie', glied['bein' + s], A0, K0, .84, 1.0, d, .014, 11, 3, lambda a, v: .006 * math.sin(v * PI), a0=.25, a1=PI - .25, R0=.2)
            kn(o, {'thigh_' + s: .6, 'calf_' + s: .4})
            o, g = rohr('knie2', glied['bein' + s], K0, F0, 0, .14, d, .014, 11, 3, lambda a, v: .006 * math.sin((1 - v) * PI / 2), a0=.25, a1=PI - .25, R0=.2)
            kn(o, {'thigh_' + s: .3, 'calf_' + s: .7})
            o, g = rohr('naht', glied['bein' + s], A0, K0, .30, .82, m, .008, 3, 5, a0=-.10, a1=.10, R0=.2)
            kn(o, 'thigh_' + s)

    def wald_boots():
        m, d, b = led(), ledd(), br()
        o = huelle('schuh', m, .006, lambda P, W: np.ones(len(P), bool), 'stiefel', ziel=1300)
        kn(o, 'haut')
        o = huelle('sohle', d, .010, lambda P, W: P[:, 1] < K.h['boden'] + .030, 'stiefel', ziel=300)
        kn(o, 'haut')
        P = K.teil('stiefel')[0]
        yo = P[:, 1].max()
        for s, q in seite.items():
            K0, F0 = V(J['calf'][s]), V(J['foot'][s])
            t0 = (K0.y - yo) / (K0.y - F0.y)
            o, g = rohr('stulpe', glied['bein' + s], K0, F0, t0 - .01, t0 + .17, m, .014, 16, 4, lambda a, v: .008 * math.sin(v * PI) + .004, R0=.2)
            kn([o, tube('rand', [g(u, 1) for u in np.linspace(0, 1, 15)], .0045, d)], 'calf_' + s)
            sch = []
            fz = lambda t: (lambda c: V((c.x, c.y, c.z + strahl(glied['bein' + s], c, (0, 0, 1), .2) + .010)))(K0 + (F0 - K0) * t)
            for i in range(5):
                c = fz(t0 + .23 + i * .095)
                for e in (-1, 1):
                    sch.append(tube('schnur', [tuple(c + V((-e * .026, .012, -.012))), tuple(c + V((0, 0, .004))), tuple(c + V((e * .026, -.012, -.012)))], .0042, RU.TWINE()))
            kn(sch, 'calf_' + s)
            o, g = rohr('riemen', glied['bein' + s], K0, F0, .93, .985, d, .011, 16, 2, R0=.2)
            kn([o], 'calf_' + s)
            c = V(g(.0 if q > 0 else .5, .5))
            kn([box('schnalle', tuple(c + V((q * .006, 0, 0))), (.010, .030, .030), b, .003)], 'calf_' + s)
    T.update({'waldlaeufer/helm': wald_helm, 'waldlaeufer/chest': wald_chest, 'waldlaeufer/koecher': wald_koecher, 'waldlaeufer/legs': wald_legs, 'waldlaeufer/boots': wald_boots})

    # ================================================================ Wächter: Ritterrüstung, dazu Stoßkragen und zweite Bauchplatte
    def waechter_chest():
        m, b = pl(), br()
        o, f = schale('bauch', m, [.176, .21, .245, .28, .32, .345], .040 if K.fem else .032, 21, 2.5, lambda a, v, x, y, z: .05 * math.exp(-(x / .02) ** 2) * (1 - v), a0=.10, a1=PI - .10, dick=0)
        kn([o, saum(f, 1, .0055, b, 15), rivet(tuple(V(f(.5, .93)) + V((0, 0, .003))), .012, b)], 'rumpf')
        for s, q in seite.items():
            S = V(J['uarm'][s])

            def kr(u, v, S=S, q=q):         # steht neben dem Hals nach oben
                a = (u - .5) * 2.3
                return S.x - q * (.030 - .016 * math.cos(a) + .012 * v), S.y + .056 + .058 * v * math.cos(a) ** .6, S.z + .012 + .088 * math.sin(a)
            kn([solid(grid('kragen', kr, 11, 4, m, raw=True), .006, 0), tube('rand', [kr(u, 1) for u in np.linspace(0, 1, 11)], .005, b)], {'clav_' + s: .6, 'uarm_' + s: .4})
    T['waechter/chest'] = waechter_chest

    # ================================================================ Robe (Heiler, Magier, Wüstenschutz): Oberteil, Glockenärmel, langer Rock
    vorn = lambda x, y: .02 + strahl(rumpf, (x, y, .02), (0, 0, 1))

    def rock(name, m, y1, y0, W0, F0, H0, falten=12, tief=.055, nu=49, nv=9, spalt=None):
        """Rock von der Taille y1 bis y0; W0, F0, H0 = Weite seitlich, vorn, hinten am Saum; spalt(v) = halber Öffnungswinkel vorn"""
        W1, F1, H1 = (np.interp(y1, YS, QU[:, k]) + .026 for k in (0, 1, 2))

        def f(u, v):
            g = spalt(v) if spalt else 0
            a = PI / 2 + g + u * (TAU - 2 * g)
            c, s, w = math.cos(a), math.sin(a), v ** .75
            y = y1 + (y0 - y1) * v
            k = (abs(c) ** 2.3 + abs(s) ** 2.3) ** (-1 / 2.3)
            q = 1 + tief * min(1, v * 1.6) * math.sin(a * falten + .7 * math.sin(v * 5))
            d = F1 + (F0 - F1) * w if s > 0 else H1 + (H0 - H1) * w
            return (W1 + (W0 - W1) * w) * c * k * q, y, .02 + d * s * k * q
        return kn(grid(name, f, nu, nv, m, wrapu=not spalt, raw=True), 'rock')[0], f

    def robe():
        m, d, g = stoff(), ledd(), R.gold()
        ob = R.mat('c1_glatt', [(.3, (.52, .50, .47)), (.55, (.72, .70, .66)), (.8, (.84, .82, .78))], scale=3, rough=.92, bump=.35, bscale=60, ao=0)   # Ärmel: ohne Schatten, weil sie sich gegeneinander bewegen
        o = huelle('robe', ob, .013, lambda P, W: P[:, 1] > .08, 'tunika', ziel=2300, glatt=1, unten=.135)
        kn(o, 'haut')
        o, f = rock('rock', m, .165, -.715, .320, .262, .205)
        kn(tube('saum', [f(u, 1) for u in np.linspace(0, 1, 37)], .007, m), 'rock')
        o, h = schale('guertel', d, [.132, .150, .168], .046 if K.fem else .034, 28, 2.3)
        kn(o, 'rumpf')
        z = h(.25, .5)[2]
        kn(rivet((0, .150, z + .004), .022, g), 'rumpf')
        for s in (0, 1):                    # Enden der Schärpe
            def band(u, v, s=s):
                x, y = .012 + (.018 + .045 * s) * v + (u - .5) * (.026 + .012 * v), .145 - (.20 + .04 * s) * v
                return x, y, z + .008 + .100 * v + .004 * s + .006 * math.sin(v * 7 + s)
            kn(solid(grid('schaerpe', band, 3, 8, d, raw=True), .005, 1), {'pelvis': .1, 'thigh_l': .45, 'thigh_r': .45})
        for s, q in seite.items():
            kn(tube('borte', [(q * x, y, vorn(q * x, y) + .021 + .10 * x) for x, y in ((.080, .575), (.066, .540), (.040, .485), (0, .420))], .0065, g), 'chest')
            E, H = V(J['larm'][s]), V(J['hand'][s])
            o, h = rohr('aermel', glied['arm' + s], E, H, -.02, .96, ob, .016, 17, 6, lambda a, v: .060 * v ** 1.8 * (1 + .10 * math.sin(a * 7)))
            kn([o, tube('borte', [h(u, 1) for u in np.linspace(0, 1, 17)], .0055, g)], 'larm_' + s)
    T['robe/chest'] = robe

    # ================================================================ Kopfbedeckungen aus Stoff
    def haube():
        m = stoff()

        def f(u, v):                       # u: linke Kante, hinten herum, rechte Kante; v: Schulter bis Scheitel
            g = ip(v, (0, .30), (.18, .50), (.45, .86), (.8, .80), (1, .6))
            a = PI / 2 + g + u * (TAU - 2 * g)
            r = ip(v, (0, 1.42), (.10, 1.18), (.28, .92), (.5, .98), (.72, .90), (.88, .60), (1, .02))
            y = ip(v, (0, .575), (.10, .628), (.28, .705), (.5, .800), (.72, .892), (.88, .948), (1, .965))
            fa = .045 * math.sin(a * 8) * max(0, .4 - v) * 2.2
            vo = .034 * math.exp(-min(u, 1 - u) * 14) * min(1, v * 3) * (v < .99)
            return .128 * r * math.cos(a) * (1 + fa), y, ip(v, (0, .010), (.3, .030), (1, .046)) + .140 * r * math.sin(a) * (1 + fa) + vo
        kn([solid(grid('kapuze', f, 33, 17, m, raw=True), .007, 1)] + [tube('saum', [f(uu, v) for v in np.linspace(.06, .97, 17)], .0065, ledd()) for uu in (0, 1)], 'kapuze')
        z = max(vorn(0, .575), f(0, .1)[2]) + .012
        kn([rivet((0, .600, z), .017, br()), tube('schnur', [f(0, .10), (0, .600, z), f(1, .10)], .005, ledd())], {'chest': .6, 'neck': .4})
    T['hut/haube'] = haube

    def mit_stoff(fn, *a, **k):
        alt = RU.cloth, RU.fur, RU.hide
        RU.cloth, RU.fur, RU.hide = lambda n='stoff': R.mat('c1_' + n, [(.3, (.52, .50, .47)), (.55, (.72, .70, .66)), (.8, (.84, .82, .78))], scale=3, rough=.92, bump=.35, bscale=60, ao=.35), lambda *a, **k: fell(*a, **k, kurz=.62), lambda n='leder': alt[2]('c1_' + n)
        icon(fn, *a, natur=('feder', 'rubin'), **k)
        RU.cloth, RU.fur, RU.hide = alt
    T['hut/spitz'] = lambda: mit_stoff(RU.wizard, 'head', (0, KOPF[1] + .128, KOPF[2] + .012), (.150, .150, .168))

    def turban():
        mit_stoff(RU.turban, 'head', (0, KOPF[1] + .108, KOPF[2] + .016), (.128, .110, .142))
        o = N.egg((0, KOPF[1] + .095, KOPF[2] + .016), (.113, .088, .128), stoff())     # füllt die Lücken zwischen den Lagen
        kn(o, 'head')
    T['hut/turban'] = turban

    # ================================================================ Pelz: Mütze mit Ohrklappen, langer Mantel, Fellstiefel
    FELL = ((.12, .095, .07), (.33, .28, .22))
    RU.WOLF = FELL

    def pelz_mantel():
        m, d, b = led(), ledd(), br()
        o = huelle('mantel', m, .020, lambda P, W: P[:, 1] > .08, 'tunika', ziel=2300, glatt=2, unten=.135)
        kn(o, 'haut')
        sp = lambda v: ip(v, (0, .02), (.3, .05), (1, .30))
        o, f = rock('schoss', m, .160, -.40, .300, .245, .200, 9, .030, 41, 7, sp)
        # Fellkanten: Saum, vordere Kanten, Kragen, Ärmel
        def wulst(pts, r):
            pts = [V(p) for p in pts]

            def g(u, v):
                i = u * (len(pts) - 1)
                k = min(int(i), len(pts) - 2)
                p, t = pts[k].lerp(pts[k + 1], i - k), (pts[min(k + 2, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
                e = t.cross(V((0, 1, 0)) if abs(t.y) < .8 else V((0, 0, 1))).normalized()
                h = t.cross(e)
                return tuple(p + (e * math.cos(v * TAU) + h * math.sin(v * TAU)) * r)
            return g
        grund = lambda: R.mat('h8_grund', [(0, (.16, .13, .10)), (1, (.40, .35, .29))], scale=40, rough=.9, bump=.6)
        kante = [f(0, v) for v in np.linspace(0, 1, 6)] + [f(u, 1) for u in np.linspace(.03, .97, 25)] + [f(1, v) for v in np.linspace(1, 0, 6)]
        o = grid('fellsaum', wulst(kante, .022), 37, 6, grund(), wrapv=True, raw=True)
        kn([o, fell(o, 34000, .030, *FELL, .4, 5, breite=.0075)], 'rock')
        kr = [(.132 * math.cos(a), .628 - .030 * math.sin(a) + .010 * abs(math.cos(a)), .014 + .122 * math.sin(a)) for a in np.linspace(PI / 2 + .12, PI / 2 + TAU - .12, 17)]
        o = grid('fellkragen', wulst(kr, .050), 25, 8, grund(), wrapv=True, raw=True)
        kn([o, fell(o, 34000, .036, *FELL, .4, 3, breite=.009)], {'chest': .8, 'neck': .2})
        for s, q in seite.items():
            E, H = V(J['larm'][s]), V(J['hand'][s])
            _, h = rohr('x', glied['arm' + s], E, H, .74, .92, d, .018, 13, 2)
            bpy.data.objects.remove(_)
            o = grid('fellaermel', wulst([V(h(u, .5)) for u in np.linspace(0, 1, 13)], .024), 13, 6, grund(), wrapv=True, raw=True)
            kn([o, fell(o, 9000, .026, *FELL, .3, 7, breite=.007)], 'larm_' + s)
        o, h = schale('guertel', d, [.126, .148, .170], .054 if K.fem else .040, 28)
        kn(o, 'rumpf')
        z = h(.25, .5)[2]
        kn([box('schnalle', (0, .148, z + .007), (.060, .056, .012), b, .004), box('s', (0, .148, z + .013), (.034, .030, .008), d, .003)], {'pelvis': .5, 'spine': .5})
        z = max(p[2] for p in kr) + .046
        kn([rivet((s * .050, .580, z), .016, b) for s in (-1, 1)] + [tube('kette', [(-.05, .580, z + .010), (0, .562, z + .016), (.05, .580, z + .010)], .0055, b)] + [tube('naht', [(0, y, vorn(0, y) + .023) for y in np.linspace(.53, .17, 7)], .005, d)] + [rivet((.022, y, vorn(.022, y) + .021), .009, b) for y in (.46, .37, .28)], 'chest')
    T['pelz/chest'] = pelz_mantel
    T['pelz/helm'] = lambda: mit_stoff(RU.furhat, 'head', (0, KOPF[1] + .066, KOPF[2] + .016), (.124, .115, .142), weg=('band',), fell=('rand', 'klappe'))

    def pelz_boots():
        m, d = led(), ledd()
        kn(huelle('schuh', m, .008, lambda P, W: np.ones(len(P), bool), 'stiefel', ziel=1200), 'haut')
        kn(huelle('sohle', d, .012, lambda P, W: P[:, 1] < K.h['boden'] + .030, 'stiefel', ziel=300), 'haut')
        yo = K.teil('stiefel')[0][:, 1].max()
        for s, q in seite.items():
            K0, F0 = V(J['calf'][s]), V(J['foot'][s])
            t0 = (K0.y - yo) / (K0.y - F0.y)
            o, g = rohr('pelz', glied['bein' + s], K0, F0, t0 - .02, t0 + .22, R.mat('h8_grund', [(0, (.16, .13, .10)), (1, (.40, .35, .29))], scale=40, rough=.9, bump=.6), .012, 16, 5, lambda a, v: .024 * math.sin(v * PI) ** .6, R0=.2)
            kn([o, fell(o, 17000, .026, *FELL, .5, 6, breite=.008)], 'calf_' + s)
            sch = []
            for t in (.42, .58, .74):       # über Kreuz geschnürt
                o1, h1 = rohr('x', glied['bein' + s], K0, F0, t0 + (1 - t0) * (t - .06), t0 + (1 - t0) * (t + .06), d, .013, 13, 2, R0=.2)
                bpy.data.objects.remove(o1)
                for e in (0, 1):
                    sch.append(tube('riemen', [h1(u, .5 + (.5 if e else -.5) * math.cos(u * TAU * 1)) for u in np.linspace(0, 1, 13)], .0055, d))
            kn(sch, 'calf_' + s)
    T['pelz/boots'] = pelz_boots

    # ================================================================ Gemeinsame Hilfen für Schuppen, Federn und Dornen
    def schuppen(f, nu, nv, m, lang, raus=.007, spitz=.5, schmal=1.06, zu=True):
        """Reihen überlappender Plättchen auf der Fläche f(u, v), v = 0 oben; lang = Länge nach unten"""
        vs, fs = [], []
        for j in range(nv):
            for i in range(nu if zu else nu - 1):
                u, h = (i + .5 * (j % 2)) / nu, .5 * schmal / nu
                if not zu and u + .5 / nu > 1:
                    continue
                v = j / max(1, nv - 1)
                a, b, c = V(f((u - h) % 1 if zu else max(0, u - h), v)), V(f((u + h) % 1 if zu else min(1, u + h), v)), V(f(u % 1, v))
                v2 = min(1, v + .5 / max(1, nv - 1))
                d = V(f(u % 1, v2)) - V(f(u % 1, v2 - .5 / max(1, nv - 1)))
                d = d.normalized() if d.length > 1e-5 else V((0, -1, 0))
                q = (b - a).cross(d).normalized()
                if q.dot(V((c.x - mitte[0], 0, c.z - .02))) < 0:
                    q = -q
                k = len(vs)
                vs += [tuple(x) for x in (a + q * .002, b + q * .002, b + d * lang * spitz + q * raus, c + d * lang + q * raus * 1.15, a + d * lang * spitz + q * raus)]
                fs += [(k, k + 1, k + 2, k + 4), (k + 4, k + 2, k + 3)]
        return R.obj('schuppen', vs, fs, m, smooth=False)
    mitte = [0]
    dorn = lambda p, d, l, r, m: tube('dorn', [tuple(V(p)), tuple(V(p) + V(d).normalized() * l * .5), tuple(V(p) + V(d).normalized() * l)], [r, r * .62, .0008], m)
    weg = lambda o: bpy.data.objects.remove(o)

    # ================================================================ Saharim: Nemes-Kopftuch, Brustkragen, Diadem, Sandalen, Rock
    blau = lambda: R.mat('h8_lapis', [(0, (.012, .05, .24)), (1, (.03, .11, .42))], scale=6, rough=.4, bump=.1, ao=.3)

    def nemes():
        g, b = R.gold(), blau()

        def kopf(u, v):                    # Haube: Stirnband bis Scheitel
            a = u * TAU
            r = math.cos(v * PI / 2) ** .6
            return .116 * r * math.cos(a), .862 + .098 * math.sin(v * PI / 2) - .012 * math.sin(a) * (1 - v), .052 + .132 * r * math.sin(a)

        def tuch(u, v):                    # seitlich und hinten: weit ausgestellt bis auf die Schultern
            a = PI / 2 + .98 + u * (TAU - 1.96)
            w = ip(v, (0, .116), (.45, .168), (1, .150))
            return w * math.cos(a), .866 - .235 * v, ip(v, (0, .052), (1, .030)) + ip(v, (0, .132), (.5, .118), (1, .112)) * math.sin(a)

        def lappen(u, v, q):               # Streifen, die vorn auf der Brust liegen
            x = q * (.062 + (.066 - .012 * v) * u + .006 * (1 - v))
            y = .700 - .205 * v
            return x, y, max(vorn(min(max(x, -.13), .13), min(y, .60)) + .022, .098 - .03 * v)
        for f, n, nu, zu, w in ((kopf, 7, 25, True, 'head'), (tuch, 12, 25, False, 'kapuze'), (lambda u, v: lappen(u, v, 1), 11, 4, False, 'chest'), (lambda u, v: lappen(u, v, -1), 11, 4, False, 'chest')):
            for k in range(n):
                kn(grid('tuch', lambda u, v, k=k, f=f, n=n: f(u, (k + v) / n), nu, 3, b if k % 2 else g, wrapu=zu, raw=True), w)
        kn(tube('stirnband', [tuple(V(kopf(u, 0)) + V((0, 0, .004))) for u in np.linspace(-.02, .52, 17)], .010, g), 'head')
        z = kopf(.25, 0)[2]
        kn(tube('kobra', [(0, .852, z + .008), (0, .885, z + .014), (0, .910, z + .030), (0, .900, z + .050)], [.009, .018, .013, .005], g), 'head')
    T['sah/nemes'] = nemes
    T['sah/diadem'] = lambda: icon(RU.diadem, 'head', (0, KOPF[1] + .086, KOPF[2] + .012), (.128, .112, .146), natur=('lapis', 'auge'))

    def kragen():
        g = R.gold()
        em = lambda n, c: R.mat('h8_' + n, [(0, tuple(x * .55 for x in c)), (1, c)], scale=40, rough=.3, bump=.4, ao=.3)
        farben = [g, blau(), g, em('tuerkis', (.02, .30, .28)), em('rot', (.42, .03, .015)), g, blau(), g]

        def f(u, t):
            a = u * TAU
            c, s_ = math.cos(a), math.sin(a)
            p = V(((.082 + .118 * t) * c, .640 - t * (.050 + (.135 * s_ ** 2 if s_ > 0 else .075 * s_ ** 2)), .015 + (.080 + .070 * t) * s_))
            o, n, _, _ = rumpf.find_nearest(p)
            n = n if n.dot(o - V((0, o.y - .10, .02))) > 0 else -n
            return tuple(o + n * (.016 + .003 * math.sin(t * PI)))
        for k, m in enumerate(farben):
            kn(grid('ring', lambda u, v, k=k: f(u, (k + v) / 8), 41, 2, m, wrapu=True, raw=True), 'haut')
        for k in range(29):                # Tropfen am Rand
            u = (k + .5) / 29
            p, q = V(f(u, 1)), V(f(u, .9))
            kn(N.egg(tuple(p + (p - q).normalized() * .012), (.007, .013, .007), farben[(0, 1, 4)[k % 3]]), 'haut')
        kn(rivet(tuple(V(f(.25, .93)) + V((0, 0, .004))), .020, farben[4]), 'chest')
    T['sah/kragen'] = kragen

    def sandalen():
        g, d = R.gold(), ledd()
        haut = R.mat('c1_haut', [(0, (.80, .78, .76)), (1, (.92, .90, .88))], scale=3, rough=.6, bump=.05, ao=.6)
        kn(huelle('fuss', haut, -.004, lambda P, W: np.ones(len(P), bool), 'stiefel', ziel=1000, glatt=3), 'haut')
        kn(huelle('sohle', d, .010, lambda P, W: P[:, 1] < K.h['boden'] + .026, 'stiefel', ziel=300), 'haut')
        P = K.teil('stiefel')[0]
        for s, q in seite.items():
            F0 = V(J['foot'][s])
            for z in (F0.z + .055, F0.z + .100, F0.z + .150):       # Riemen über den Spann
                h = P[(P[:, 0] * q > 0) & (np.abs(P[:, 2] - z) < .013) & (P[:, 1] < -.70)]
                if len(h) < 4:
                    continue
                x0, x1, yt = h[:, 0].min(), h[:, 0].max(), h[:, 1].max()
                y0 = K.h['boden'] + .014
                kn(tube('riemen', [((x0 + x1) / 2 + ((x1 - x0) / 2 + .002) * math.cos(a), y0 + (yt + .004 - y0) * math.sin(a) ** .7, z - .012 * math.sin(a)) for a in np.linspace(0, PI, 9)], .0065, g), 'foot_' + s)
            for t in (.86, .66):                                    # um Knöchel und Wade
                _, h = rohr('x', glied['bein' + s], J['calf'][s], J['foot'][s], t, t + .04, d, .004, 13, 2, R0=.2)
                weg(_)
                kn(tube('fessel', [h(u, .0) for u in np.linspace(0, 1, 13)], .006, g), 'calf_' + s)
            kn(rivet((F0.x, F0.y + .012, F0.z + .072), .012, blau()), 'foot_' + s)
    T['sah/sandalen'] = sandalen

    def rock_kurz():
        m, d, g = stoff(), ledd(), R.gold()
        o, f = rock('rock', m, .160, -.46, .285, .235, .190, 22, .030, 67, 6)
        kn(tube('saum', [f(u, 1) for u in np.linspace(0, 1, 34)], .006, g), 'rock')
        o, h = schale('guertel', g, [.128, .165, .205], .050 if K.fem else .038, 28, 2.3)
        kn(o, 'rumpf')
        z = h(.25, .5)[2]
        kn(rivet((0, .150, z + .004), .026, g), 'rumpf')

        def sch(u, v):
            w = .042 + .030 * v
            y = .140 - .44 * v
            return (u - .5) * 2 * w, y, V(f(0, (.160 - y) / .62)).z + .018 + .014 * v + .006 * (1 - (2 * u - 1) ** 2)
        kn([solid(grid('schurz', sch, 5, 8, d, raw=True), .005, 1), tube('borte', [sch(0, t) for t in np.linspace(0, 1, 8)] + [sch(t, 1) for t in (.25, .5, .75)] + [sch(1, t) for t in np.linspace(1, 0, 8)], .0055, g)] + [rivet(tuple(V(sch(.5, t)) + V((0, 0, .004))), .011, g) for t in (.25, .5, .75)], {'pelvis': .1, 'thigh_l': .45, 'thigh_r': .45})
    T['rock/legs'] = rock_kurz

    # ================================================================ Unsterbliche: Schuppenpanzer und Schuppenhaube
    def schuppen_chest():
        m, d, b = pl(), ledd(), br()
        kn(huelle('polster', d, .006, lambda P, W: np.ones(len(P), bool), 'tunika', ziel=1500, unten=.10), 'haut')
        ys = list(np.linspace(.165, .585, 13))
        breit = lambda y: ip(y, (.40, .30), (.46, .172), (.52, .160), (.56, .150), (.60, .118))
        o, f = schale('x', m, ys, .026 if K.fem else .019, 30, 2.5, breit=breit, w=lambda y: ip(y, (.1, 1), (.545, 1), (.575, .94), (.6, .84)), dick=0)
        weg(o)
        kn(schuppen(lambda u, v: f(u, 1 - v), 30, 13, m, .052), 'rumpf')
        o, h = rock('schoss', d, .150, -.17, .280, .240, .196, 0, 0, 33, 5)
        kn(schuppen(h, 34, 9, m, .052, .009), 'rock')
        kn(tube('kragen', [f(u, 1) for u in np.linspace(0, 1, 21)], .010, b), 'rumpf')
        o, g = schale('guertel', d, [.122, .147, .172], .050 if K.fem else .040, 28)
        kn(o, 'rumpf')
        z = g(.25, .5)[2]
        kn([rivet((0, .147, z + .004), .026, b)] + [rivet(tuple(V(g(u, .5))), .009, b, (math.cos(u * TAU), 0, math.sin(u * TAU))) for u in np.arange(16) / 16 if abs(u - .25) > .04], 'rumpf')
        for s, q in seite.items():
            S, E, H = V(J['uarm'][s]), V(J['larm'][s]), V(J['hand'][s])
            mitte[0] = (S.x + E.x) / 2
            o, h = rohr('x', glied['arm' + s], S, E, .20, .86, m, .014, 14, 6)
            weg(o)
            kn(schuppen(h, 13, 6, m, .048, .006), 'uarm_' + s)
            mitte[0] = 0
            dr = (E - S).normalized()
            e1 = V((0, 0, 1))
            e2 = dr.cross(e1) * -q

            def sp(u, v, c=S + V((0, .010, 0)), e1=e1, e2=e2, dr=dr):
                a, b_ = (u - .5) * PI * 1.15, -.6 + 1.8 * v
                return tuple(c + dr * (.096 * math.sin(b_ - 1.05) + .062) + (e2 * math.cos(a) + e1 * math.sin(a) * 1.05) * .096 * math.cos(b_ - 1.05))
            o = grid('schulter', sp, 13, 6, m, raw=True)
            o['schale'] = 1
            kn([o, tube('rand', [sp(u, 1) for u in np.linspace(0, 1, 11)], .006, b)], {'clav_' + s: .4, 'uarm_' + s: .6})
            o, g = rohr('armschutz', glied['arm' + s], E, H, .24, .95, m, .017, 14, 4)
            kn([o] + [tube('rand', [g(u, v) for u in np.linspace(0, 1, 13)], .005, b) for v in (0, 1)], 'larm_' + s)
    T['schuppen/chest'] = schuppen_chest

    def schuppen_helm():
        m, d, b = pl(), ledd(), br()
        prof = [(1, .846), (1.0, .880), (.94, .915), (.74, .955), (.42, .990), (.12, 1.020), (.05, 1.045), (.004, 1.085)]
        o = grid('glocke', lambda u, v: (lambda p: (.114 * p[0] * math.cos(u * TAU), p[1], .054 + .134 * p[0] * math.sin(u * TAU)))(prof[round(v * 7)]), 21, 8, m, wrapu=True, raw=True)
        o['schale'] = 1
        kn([o] + [tube('reif', [(.117 * math.cos(a), y, .054 + .137 * math.sin(a)) for a in np.linspace(0, TAU, 21)], r, b) for y, r in ((.850, .010), (.884, .006))], 'head')

        def f(u, v):
            a = PI / 2 + .80 + u * (TAU - 1.60)
            w = ip(v, (0, .114), (.4, .124), (1, .168))
            return w * math.cos(a), .848 - .215 * v, ip(v, (0, .054), (1, .022)) + ip(v, (0, .134), (.4, .132), (1, .140)) * math.sin(a)
        kn([grid('futter', lambda u, v: tuple(V(f(u, v)) * 1), 25, 6, d, raw=True), schuppen(f, 24, 7, m, .046, .008, zu=False)], 'kapuze')
    T['schuppen/helm'] = schuppen_helm

    # ================================================================ Dornenritter: Dornen zur Ritterrüstung
    def dorn_helm():
        m = pl()
        for i in range(8):
            a = PI / 2 + i * TAU / 8
            c, s_ = math.cos(a), math.sin(a)
            kn(dorn((.092 * c, .935, KOPF[2] + .100 * s_), (c * .75, 1, s_ * .75), .115 if i % 2 == 0 else .080, .013, m), 'head')
    T['dorn/helm'] = dorn_helm

    def dorn_chest():
        m = pl()
        for s, q in seite.items():
            S, E, H = V(J['uarm'][s]), V(J['larm'][s]), V(J['hand'][s])
            d = (E - S).normalized()
            hoch = V((q * .55, 1, 0)).normalized()
            for t, z, l in ((.01, 0, .115), (.05, .055, .085), (.05, -.055, .085), (.115, .02, .080), (.115, -.035, .070)):
                r_ = V((hoch.x, hoch.y, z * 14)).normalized()
                kn(dorn(tuple(S + d * t + r_ * .078), tuple(r_), l, .015, m), {'clav_' + s: .35, 'uarm_' + s: .65})
            kn(dorn(tuple(E + V((q * .035, 0, -.035))), (q * .5, .1, -1), .085, .014, m), {'uarm_' + s: .5, 'larm_' + s: .5})
            for t in (.35, .55, .75):
                kn(dorn(tuple(E + (H - E) * t + V((q * .046, 0, 0))), (q, .35, 0), .050, .010, m), 'larm_' + s)
    T['dorn/chest'] = dorn_chest

    # ================================================================ Langer Mantel (Nomade, Rabenjäger, Pestarzt)
    def mantel():
        m, d, b = led(), ledd(), br()
        kn(huelle('mantel', m, .017, lambda P, W: P[:, 1] > .08, 'tunika', ziel=2300, glatt=1, unten=.135), 'haut')
        sp = lambda v: ip(v, (0, .02), (.3, .06), (1, .26))
        o, f = rock('schoss', m, .160, -.60, .315, .255, .215, 9, .045, 45, 8, sp)
        kn(tube('kante', [f(0, v) for v in np.linspace(0, 1, 7)] + [f(u, 1) for u in np.linspace(.04, .96, 25)] + [f(1, v) for v in np.linspace(1, 0, 7)], .0075, d), 'rock')

        def kr(u, v):                        # hochgeschlagener Kragen
            a = PI / 2 + .42 + u * (TAU - .84)
            r_ = 1 + .38 * v ** 1.5
            return .108 * r_ * math.cos(a), .606 + .085 * math.sin(min(1, v * 1.35) * PI * .62) - .030 * v * v - .020 * max(0, math.sin(a)), .010 + .104 * r_ * math.sin(a)
        kn([solid(grid('kragen', kr, 25, 6, m, raw=True), .007, 1), tube('rand', [kr(u, 1) for u in np.linspace(0, 1, 21)], .006, d)], {'chest': .7, 'neck': .3})
        o, h = schale('guertel', d, [.126, .148, .170], .052 if K.fem else .036, 28)
        kn(o, 'rumpf')
        z = h(.25, .5)[2]
        kn([box('schnalle', (0, .148, z + .007), (.060, .056, .012), b, .004), box('s', (0, .148, z + .013), (.034, .030, .008), d, .003)], {'pelvis': .5, 'spine': .5})
        z = lambda x, y: vorn(x, y) + .024
        kn([tube('naht', [(0, y, z(0, y)) for y in np.linspace(.56, .18, 8)], .0055, d)] + [rivet((s * .050, .560, z(.05, .55) + .004), .015, b) for s in (-1, 1)] + [tube('kette', [(-.05, .560, z(.05, .55) + .014), (0, .540, z(0, .54) + .014), (.05, .560, z(.05, .55) + .014)], .0055, b)] + [rivet((.024, y, z(.024, y)), .009, b) for y in (.47, .39, .31, .23)], 'chest')
        for s, q in seite.items():
            o, h = rohr('stulpe', glied['arm' + s], J['larm'][s], J['hand'][s], .62, .94, d, .021, 15, 3, lambda a, v: .008 * (1 - v))
            kn([o, tube('rand', [h(u, 0) for u in np.linspace(0, 1, 13)], .005, m)], 'larm_' + s)
    T['mantel/chest'] = mantel

    # ================================================================ Morhaven: Schnabelmaske mit Hut, Knochenkrone, Federn
    def maske():
        alt = RU.hide, RU.hide_dark
        RU.hide, RU.hide_dark = lambda n='leder': alt[0]('c1_' + n), lambda n='lederd': alt[1]('c1_' + n)
        L, S_ = (0, .806, .108), (.150, .160, .150)
        icon(RU.beak, 'head', L, S_, rot=(0, -90, 0), weg=('brille', 'linse', 'riemen'))
        RU.hide, RU.hide_dark = alt
        b = br()
        gl = R.mat('h8_glas', [(0, (.10, .02, .01)), (1, (.38, .10, .03))], rough=.05, bump=0, ao=0)
        for q in (-1, 1):                    # zwei Augengläser
            p, n = V((q * .060, .872, .148)), V((q * .62, .18, .78)).normalized()
            t1 = n.cross(V((0, 1, 0))).normalized()
            t2 = n.cross(t1)
            kn([tube('brille', [tuple(p + n * .006 + (t1 * math.cos(a) + t2 * math.sin(a)) * .031) for a in np.linspace(0, TAU, 13)], .0075, b), N.egg(tuple(p - n * .004), (.028, .028, .028), gl)], 'head')
    T['mor/maske'] = maske
    T['mor/knochen'] = lambda: icon(RU.bonecrown, 'head', (0, KOPF[1] + .128, KOPF[2] + .014), (.134, .118, .150), natur=('knochen',))

    def federn():
        sw = R.mat('h8_rabe', [(.3, (.010, .010, .012)), (.6, (.024, .025, .031)), (.8, (.050, .053, .066))], scale=9, stretch=(1, 6, 1), rough=.4, bump=.5, ao=.3)

        ganz = K.baum(lambda P, W: np.ones(len(P), bool), 'tunika')

        def f(u, v):
            a = PI / 2 + .30 + u * (TAU - .60)
            p = V((ip(v, (0, .105), (.5, .215), (1, .270)) * math.cos(a), ip(v, (0, .650), (.5, .600), (1, .480)), .008 + ip(v, (0, .105), (.5, .150), (1, .170)) * math.sin(a)))
            o, n, _, _ = ganz.find_nearest(p)
            n = n if n.dot(o - V((0, .42, .02))) > 0 else -n
            return tuple(o + n * (.036 + .010 * v))
        kn([schuppen(f, 30, 6, sw, .105, .014, .55, 1.25, False)], 'haut')
    T['mor/federn'] = federn

    # ================================================================ Waffen: Griff im Ursprung, Klinge nach unten (-Y), Bogen wölbt nach vorn (+Z)
    def schwert():
        alt = R.steel
        R.steel = lambda n, *a: blech('m1_klinge')
        icon(lambda: R.sword(False), 'chest', (0, -.115, 0), (.30, .30, .30), R, (180, 0, 0))
        R.steel = alt
    T['waffe/sword'] = schwert
    T['waffe/bow'] = lambda: icon(lambda: A.bow_icon(False), 'chest', (0, 0, -.72 * .29), .29, A, (0, -90, 0))
    T['waffe/longbow'] = lambda: icon(lambda: A.bow_icon(True), 'chest', (0, 0, -.42 * .33), .33, A, (0, -90, 0))

    def waffe(name, fn, loc, s, dreh=180, flach=False, **k):
        """Waffe aus dem Icon: kleine Dateien je Art, damit nur das Nötige geladen wird; Stahl und Eisen einfärbbar, Griff an den Ursprung, Spitze nach unten"""
        class Lose:                              # echte Gruppen behalten, nur die Icon-Drehung (hold) weglassen
            group = staticmethod(R.group)

        def bau():
            alt = A.steel, A.iron, A.hold
            A.steel = A.iron = lambda n='stahl', *a: blech('m1_' + n)
            A.hold = lambda ob, *a, **q: R.group(ob, (0, 0, 0), (0, 0, 0), 1)
            try:
                icon(fn, 'chest', loc, s, Lose, (0, 0, dreh) if flach else (180, 0, dreh - 180), **k)
            finally:
                A.steel, A.iron, A.hold = alt
        T[name] = bau
    waffe('waffe/dagger', A.dagger, (0, -.116, 0), .24)
    waffe('gross/greatsword', A.greatsword, (0, -.25, 0), .38)
    waffe('stange/spear', A.spear, (0, -.42, 0), .45)
    waffe('stange/halberd', A.halberd, (0, -.42, 0), .45)
    waffe('stange/scythe', A.scythe, (0, -.75, 0), .50)
    waffe('wucht/mace', A.mace, (0, -.32, 0), .28)
    waffe('wucht/warhammer', A.warhammer, (0, -.48, 0), .40)
    waffe('stange/axe', A.battleaxe, (0, -.40, 0), .34)
    waffe('gross/crossbow', A.crossbow, (0, -.30, 0), .31, flach=True)
    kette = ('glied', 'kugel', 'dorn')           # Kugel und Kette sind ein eigenes Teil, damit sie pendeln
    waffe('wucht/flail', A.flail, (0, -.45, 0), .32, weg=kette)
    waffe('wucht/kugel', A.flail, (0, -.45, 0), .32, 180 - 41.3, weg=('schaft', 'griff', 'kappe', 'stange', 'pole'))
    for k in ('feuer', 'frost', 'sturm', 'licht'):
        waffe('buch/tome' + {'feuer': 'fire', 'frost': 'frost', 'sturm': 'storm', 'licht': 'light'}[k], lambda k=k: A.tome(k), (0, -.05, 0), .19, natur=('stein',))

    # ================================================================ Geräte: Zauberstab, Harke, Angel, Fackel, Laute (eigene Datei rs_geraet)
    import natur as NA
    import symbole as SY

    def lose(ob, *a, **k):
        return R.group(ob, (0, 0, 0), (0, 0, 0), 1)

    def geraet(name, fn, loc, s, rot=(180, 0, 0), **k):
        def bau():
            alt = NA.group, SY.group, NA.flame, NA.bpy_light
            NA.group = SY.group = lose
            NA.flame, NA.bpy_light = (lambda *a, **q: []), (lambda *a, **q: None)      # Feuer malt das Spiel
            try:
                icon(fn, 'chest', loc, s, type('Lose', (), {'group': staticmethod(R.group)}), rot, **k)
            finally:
                NA.group, SY.group, NA.flame, NA.bpy_light = alt
        T['geraet/' + name] = bau

    def stab():
        """Knorriger Stab, oben halten vier Wurzeln eine Kugel (die Kugel leuchtet, sie kommt aus r3d.js)"""
        w = R.wood('stab', (.95, .80, .66))
        ry = lambda v: .054 + .012 * abs(math.sin(v * 9.5 + .6)) ** 3 + .020 * max(0, v - .75) / .25

        def f(u, v):
            a, y = u * TAU, -1.02 + 2.12 * v
            r = ry(v) * (1 + .10 * math.sin(3 * a + v * 16))
            k = .030 * math.sin(v * 7) * min(1, abs(v - .45) * 4)
            return r * math.cos(a) + k, y, r * math.sin(a) + k * .6
        ob = [grid('stab', f, 24, 80, w, wrapu=True), lathe('fuss', [(.001, -1.06), (.058, -1.05), (.074, -1.0), (.072, -.90), (.058, -.88)], br(), 24)]
        for i in range(4):
            a = i * TAU / 4 + .4
            q = lambda r, y, d=0, a=a: (r * math.cos(a + d), y, r * math.sin(a + d))
            ob.append(tube('wurzel', [q(.05, .92), q(.11, 1.10, .15), q(.205, 1.27, .35), q(.225, 1.45, .55), q(.16, 1.62, .75), q(.085, 1.70, 1.0)], [.050, .052, .046, .038, .028, .010], w))
        ob += [lathe('manschette', [(.076, .80), (.092, .82), (.092, .93), (.076, .95)], br(), 28)]
        ob.append(tube('wickel', [(.060 * math.cos(t), -.20 + t * .0135, .060 * math.sin(t)) for t in np.linspace(0, 34, 130)], .021, R.leather('riemen', (.17, .075, .035))))
        lose(ob)
    geraet('staff', stab, (0, 0, 0), .42, (0, 0, 0))

    def angel():
        w = R.wood('rute', (1.4, 1.2, .95))
        bogen = lambda y: .055 * max(0, (y - .2) / 2.6) ** 2 * 2.6     # Spitze leicht gebogen
        ob = [tube('rute', [(0, y, bogen(y)) for y in np.linspace(-.35, 2.85, 14)], list(np.linspace(.050, .012, 14)), w)]
        ob += [lathe('griff', [(.001, -.62), (.062, -.60), (.066, -.40), (.058, .0), (.064, .32), (.048, .40)], R.leather('kork', (.42, .27, .15), .8), 24), lathe('kappe', [(.001, -.65), (.060, -.64), (.070, -.58), (.066, -.54)], br(), 24)]
        for y in (.75, 1.25, 1.75, 2.25, 2.80):
            k = ring('oese', .030, .007, br(), (0, y, bogen(y) + .045))
            k.rotation_euler = (0, 0, 0)
            ob.append(k)
        sp = lathe('spule', [(.001, -.075), (.135, -.075), (.145, -.06), (.080, -.04), (.080, .04), (.145, .06), (.135, .075), (.001, .075)], br(), 32)
        sp.rotation_euler = (0, 0, PI / 2)
        ob += [R.group([sp, tube('kurbel', [(.075, 0, 0), (.12, 0, 0), (.13, .08, 0)], .014, br()), N.egg((.155, .085, 0), (.035, .022, .022), w)], (0, .52, .19), (0, 0, 0), .59), box('fuss', (0, .52, .075), (.05, .16, .10), br(), .01)]
        ob.append(tube('schnur', [(0, .55, .13)] + [(0, y, bogen(y) + .045) for y in (.75, 1.25, 1.75, 2.25, 2.80)], .0045, NA.tri('schnur', (.80, .78, .70), rough=.5), 5))
        lose(ob)
    geraet('rod', angel, (0, 0, 0), .42, (180, 0, 0))
    geraet('hoe', NA.rake, (0, -.54, 0), (.27, .50, .36))
    geraet('torch', NA.torch, (0, -.30, 0), (.23, .30, .23), weg=('ring',))
    geraet('lute', SY.lute, (0, .55 * .19, -.24 * .19), .19, (0, 0, 0))
    # ================================================================ Werkzeuge zum Abbauen, eigene Datei rs_werkzeug
    def werkzeug(name, fn, eisen, loc, s):
        def bau():
            icon(fn, 'chest', loc, s, type('Lose', (), {'group': staticmethod(R.group)}), (180, 0, 0))
            for m in bpy.data.materials:
                if m.name.startswith(eisen):
                    m.name = 'm1_' + m.name
        T['werkzeug/' + name] = bau

    def mit(fn):                                 # Drehung des Icons weglassen
        def f():
            alt = R.group
            R.group = lambda ob, *a, **k: alt(ob, (0, 0, 0), (0, 0, 0), 1)
            try:
                fn()
            finally:
                R.group = alt
        return f
    import bergbau as BB
    werkzeug('axt', mit(R.axe), 'axteisen', (0, -.20, 0), .27)
    werkzeug('spitzhacke', lambda: R.group(BB.spitzhacke(), (0, 0, 0), (0, 0, 0), 1), 'hackeneisen', (0, -.26, 0), .30)

    # ================================================================ Erstes Werkzeug aus Stock und Stein (rs_steinzeug), Kleidung aus Fasern (rs_faser)
    import faser as FA
    FA.TON.update(halm=.50, fels=.50, rinde=.50, schnur=.52)

    def steinzeug(name, fn, loc, s):
        T['steinzeug/' + name] = lambda: icon(lambda: R.group(fn()), 'chest', loc, s, type('Lose', (), {'group': staticmethod(R.group)}), (180, 0, 0))
    steinzeug('axt', FA.steinaxt, (0, -.20, 0), .27)
    steinzeug('spitzhacke', FA.steinhacke, (0, -.26, 0), .30)
    steinzeug('hoe', FA.steinharke, (0, -.54, 0), (.33, .50, .36))
    steinzeug('spear', FA.steinspeer, (0, -.42, 0), .45)

    def franse(f, L, n, m, breite, seed, seg=3, aus=.10, lage=.004, u0=0, u1=1, art='rumpf', streu=.3):
        """Halme hängen an der Linie f(u) → Punkt nach unten, vom Körper weg"""
        q, S = np.random.default_rng(seed), []
        for i in range(n):
            u = u0 + (u1 - u0) * (i + .5 + q.uniform(-.3, .3)) / n
            p = V(f(u))
            d = V((p.x, 0, p.z - .02)).normalized()
            t_ = V((-d.z, 0, d.x))
            l, w, ab = L * q.uniform(.84, 1.12), q.normal(0, streu) * .12, lage * q.uniform(.5, 1.7)
            S.append((lambda t, p=p, d=d, t_=t_, l=l, w=w, ab=ab: p + d * (ab + aus * l * t ** 1.4) + t_ * l * w * t + V((0, -l * t, 0)), -t_ + d * q.uniform(-.2, .2), breite * q.uniform(.75, 1.25), q.random()))
        return kn(FA.straehnen('franse', S, m, seg, .35), art)[0]

    def faser_chest():
        o = huelle('weste', FA.halmd(), .010, lambda P, W: arm(W) < .92, 'tunika', ziel=1500, glatt=2, unten=-.02, seiten=(.190, .30))
        solid(o, .007, 1)
        kn(o, 'haut')
        ab = .034 if K.fem else .024
        vz = lambda x, y: .02 + strahl(rumpf, (x, y, .02), (0, 0, 1)) + ab
        hz = lambda x, y: .02 - strahl(rumpf, (x, y, .02), (0, 0, -1)) - ab
        for k, fz in enumerate((vz, hz)):                               # Brust und Schulterblätter
            for j, (y, b) in enumerate(((.565, .118), (.520, .150))):
                franse(lambda u, fz=fz, y=y, b=b: (b * (2 * u - 1), y + (.030 if j == 0 else 0) * abs(2 * u - 1) ** 2, fz(b * (2 * u - 1) * .9, y) + (.006 if k else -.006)), .105, 20 if j else 16, FA.halm('h8_brust%d' % j, .95 + .1 * j), .0125, 40 + k * 2 + j, 3, .05, .004)
        for i, y in enumerate((.455, .365, .275, .185, .105)):          # Lagen wie ein Strohdach
            _, g = schale('x', FA.schnur(), [y, y + .01], .026 if K.fem else .015, 24)
            weg(_)
            franse(lambda u, g=g: g(u, 0), .125 if i < 4 else .15, 46, FA.halm('h8_halm%d' % i, .84 + .07 * (i % 3)), .0125, i, lage=.005)
        for y, r in ((.462, .0075), (.118, .0095)):
            _, g = schale('x', FA.schnur(), [y, y + .01], .034 if K.fem else .024 if y > .3 else .030, 24)
            weg(_)
            kn(FA.gedreht('kordel', lambda t, g=g: g(t, 0), r, FA.schnur(), 46, 2, 95), 'rumpf')
        sch = []
        for i in range(5):
            y = .440 - i * .058
            for s in (-1, 1):
                sch.append(tube('schnur', [(-s * .026, y + .012, vz(-s * .026, y + .012)), (0, y - .006, vz(0, y) + .006), (s * .026, y - .024, vz(s * .026, y - .024))], .0048, FA.schnur()))
        for s in (-1, 1):
            sch.append(tube('ende', [(s * .006, .118, vz(0, .12) + .014), (s * .020, .070, vz(0, .08) + .020), (s * .026, .010, vz(0, .02) + .022)], [.007, .006, .004], FA.schnur()))
        kn(sch, 'rumpf')
        for s, q in seite.items():                                       # Fransen an der Schulter
            S = V(J['uarm'][s])
            li = lambda u, S=S, q=q: tuple(S + V((q * (.004 + .022 * math.sin(u * PI)), .066 - .030 * abs(2 * u - 1) ** 2, .066 - .132 * u)))
            kn(FA.gedreht('traeger', li, .0085, FA.schnur(), 14, 2, 95), {'clav_' + s: .5, 'uarm_' + s: .5})
            z, L = np.random.default_rng(30 + q), []
            for i in range(20):
                p, a = V(li((i + .5) / 20)), ((i + .5) / 20 - .5) * 2.0
                d = V((q * math.cos(a), 0, -math.sin(a)))
                L.append((lambda t, p=p, d=d, l=z.uniform(.085, .115): p + d * (.006 + .062 * math.sin(min(1, t * 1.1) * PI / 2)) + V((0, .006 - l * t ** 1.5, 0)), V((d.z, 0, -d.x)), .0115 * z.uniform(.8, 1.2), z.random()))
            kn(FA.straehnen('schulter', L, FA.halm('h8_schulter', 1.05), 4, .35), {'clav_' + s: .35, 'uarm_' + s: .65})

    def faser_legs():
        o, f = rock('rock', FA.halmd(), .135, -.33, .245, .190, .170, 12, .020, 33, 5)
        kn(franse(lambda u: f(u, .42), .300, 60, FA.halm('h8_halm0', .84), .0150, 3, 4, .10, .004), 'rock')
        kn(franse(lambda u: f(u, .04), .420, 64, FA.halm('h8_halm1', 1.0), .0150, 4, 6, .24, .010), 'rock')
        for y, r in ((.140, .0115), (.118, .0095)):
            _, g = schale('x', FA.schnur(), [y, y + .01], .050 if K.fem else .042, 24, 2.3)
            weg(_)
            kn(FA.gedreht('bund', lambda t, g=g: g(t, 0), r, FA.schnur(), 50, 2, 80), 'rumpf')
        z = g(.22, 0)
        kn([tube('ende', [(z[0] + s * .004, .128, z[2] + .008), (z[0] + s * .020, .060, z[2] + .030), (z[0] + s * .026, -.020, z[2] + .046)], [.008, .007, .004], FA.schnur()) for s in (-1, 1)], {'pelvis': .7, 'spine': .3})

    def faser_helm():
        C, S_ = (KOPF[0], KOPF[1] + .020, KOPF[2]), (.116, .108, .142)

        def f(u, v):
            a = u * TAU
            r = ip(v, (0, .96), (.3, .93), (.6, .76), (.85, .42), (1, .001))
            return r * math.cos(a), -.10 + 1.02 * math.sin(v * PI / 2) ** .9, r * math.sin(a)
        w = lambda p, k=1.0: (C[0] + S_[0] * p[0] * k, C[1] + S_[1] * p[1] + (k - 1) * .05, C[2] + .010 + S_[2] * p[2] * k)
        ob = [grid('haube', lambda u, v: w(f(u, v)), 20, 8, FA.halmd(), wrapu=True, raw=True)]
        ob[0]['schale'] = 1
        q, L = np.random.default_rng(7), []
        for i in range(58):
            a = (i + q.uniform(-.3, .3)) / 58
            L.append((lambda t, a=a, l=q.uniform(.97, 1.04), k=1.03 + .03 * (i % 2): w(f(a, 1 - .985 * min(1, t * l)), k), (math.sin(a * TAU), 0, -math.cos(a * TAU)), .0085, q.random()))
        ob.append(FA.straehnen('halme', L, FA.halm('h8_halm0'), 7, 1.25))
        for v, r in ((.10, .0070), (.42, .0055), (.74, .0045)):
            ob += FA.gedreht('kordel', lambda t, v=v: w(f(t, v), 1.075), r, FA.schnur(), 34, 2, 110)
        kn(ob, 'head')
        q, L = np.random.default_rng(8), []
        for i in range(46):                                              # kurze Fransen am Rand, über dem Gesicht kürzer
            a = (i + q.uniform(-.3, .3)) / 46 * TAU
            p, d = V(w(f(a / TAU, .06), 1.05)), V((math.cos(a), 0, math.sin(a)))
            l = q.uniform(.85, 1.15) * (.008 if d.z > .35 else .030 if d.z > .0 else .062)
            L.append((lambda t, p=p, d=d, l=l: p + d * (.003 + .10 * l * t) + V((0, -l * t, 0)), (d.z, 0, -d.x), .0095, q.random()))
        kn(FA.straehnen('franse', L, FA.halm('h8_halm1', 1.05), 2, .4), 'head')

    def faser_boots():
        d = FA.schnur
        haut = R.mat('c1_haut', [(0, (.80, .78, .76)), (1, (.92, .90, .88))], scale=3, rough=.6, bump=.05, ao=.6)
        kn(huelle('fuss', haut, -.004, lambda P, W: np.ones(len(P), bool), 'stiefel', ziel=1000, glatt=3), 'haut')
        kn(huelle('sohle', FA.halmd(), .011, lambda P, W: P[:, 1] < K.h['boden'] + .028, 'stiefel', ziel=300), 'haut')
        P = K.teil('stiefel')[0]
        for s, q in seite.items():
            F0 = V(J['foot'][s])
            for z in (F0.z + .050, F0.z + .078, F0.z + .120, F0.z + .148):
                h = P[(P[:, 0] * q > 0) & (np.abs(P[:, 2] - z) < .013) & (P[:, 1] < -.70)]
                if len(h) < 4:
                    continue
                x0, x1, yt = h[:, 0].min(), h[:, 0].max(), h[:, 1].max()
                y0 = K.h['boden'] + .014
                kn(tube('riemen', [((x0 + x1) / 2 + ((x1 - x0) / 2 + .003) * math.cos(a), y0 + (yt + .005 - y0) * math.sin(a) ** .7, z - .012 * math.sin(a)) for a in np.linspace(0, PI, 9)], .0068, d()), 'foot_' + s)
            for t in (.90, .84, .62, .56):
                _, h = rohr('x', glied['bein' + s], J['calf'][s], J['foot'][s], t, t + .04, d(), .004, 13, 2, R0=.2)
                weg(_)
                kn(FA.gedreht('fessel', lambda u, h=h: h(u, .0), .0062, d(), 16, 2, 110), 'calf_' + s)
            for e in (-1, 1):                                            # kreuzen sich auf dem Schienbein
                _, h = rohr('x', glied['bein' + s], J['calf'][s], J['foot'][s], .60, .88, d(), .005, 13, 4, R0=.2)
                weg(_)
                kn(tube('kreuz', [h((e * .22 * (1 - 2 * t)) % 1, t) for t in (0, 1 / 3, 2 / 3, 1)], .0055, d()), 'calf_' + s)
    T.update({'faser/helm': faser_helm, 'faser/chest': faser_chest, 'faser/legs': faser_legs, 'faser/boots': faser_boots})

    # ================================================================ Krone
    def krone():
        L, S_ = (0, KOPF[1] + .100, KOPF[2] + .010), (.112, .098, .134)
        icon(R.crown, 'head', L, S_, R, natur=('rubin', 'saphir'), weg=('reif',))

        def band(u, v):                      # Reif mit genau einem Punkt je Zacke und Tal, damit die Kugeln aufsitzen
            k = abs((u * 8) % 1 - .5) * 2
            y = -.62 + v * (.62 + .12 + .72 * k ** 1.7)
            q = .92 + .16 * (y + .62)
            return tuple(L[n] + S_[n] * c for n, c in enumerate((q * math.cos(u * TAU), y, q * math.sin(u * TAU))))
        kn(solid(grid('zacken', band, 65, 5, R.gold(), raw=True), .004, 1), 'head')
    T['hut/krone'] = krone

    # ================================================================ Umhang: Schultern bis Waden, hinten in Falten
    def umhang():
        m, b = stoff(), br()

        def f(u, v):                      # v 0 = Schulter, 1 = Saum
            a = -PI / 2 + (u - .5) * ip(v, (0, 4.3), (.10, 3.9), (.25, 3.0), (1, 2.7))
            y = ip(v, (0, .628), (.08, .612), (.16, .545), (1, -.60))
            W = ip(v, (0, .088), (.08, .170), (.16, .258), (.4, .262), (1, .345))
            D = ip(v, (0, .085), (.08, .115), (.16, .158), (.4, .170), (1, .260))
            fal = .085 * ip(v, (0, 0), (.15, .25), (1, 1)) * math.cos((u - .5) * TAU * 5.5 + math.sin(v * 3) * .8)
            q = 1 + fal + .012 * math.sin(v * 9 + u * 7) * v
            return W * math.cos(a) * q, y + .012 * math.cos((u - .5) * TAU * 5.5) * (v > .95), .006 + D * math.sin(a) * q - .035 * ip(v, (0, 0), (.3, 1), (1, 1))
        o = solid(grid('umhang', f, 45, 15, m, raw=True), .008, 1)
        kn(o, 'umhang')
        kn([tube('saum', [f(u, .985) for u in np.linspace(0, 1, 45)], .006, ledd())] + [tube('kante', [f(u, v) for v in np.linspace(.0, .985, 14)], .006, ledd()) for u in (0, 1)], 'umhang')
        z = lambda x, y: .02 + strahl(rumpf, (x, y, .02), (0, 0, 1)) + .020
        kn([rivet((s * .070, .575, z(s * .07, .56) + .006), .018, b) for s in (-1, 1)] + [tube('kette', [(-.07, .575, z(.07, .56) + .016), (0, .552, z(0, .55) + .022), (.07, .575, z(.07, .56) + .016)], .006, b)], 'chest')
        k = grid('kragen', lambda u, v: (.098 * math.cos(-PI / 2 + (u - .5) * 4.6) * (1 + .16 * math.sin(v * PI)), .612 + .066 * v, .006 + .095 * math.sin(-PI / 2 + (u - .5) * 4.6) * (1 + .22 * math.sin(v * PI))), 20, 5, m, raw=True)
        kn(solid(k, .008, 1), {'chest': .6, 'neck': .4})
    T['umhang/cape'] = umhang
    import dorf3d
    dorf3d.teile(T, dict(R=R, RU=RU, K=K, kn=kn, V=V, fell=fell, grid=grid, tube=tube, solid=solid, rivet=rivet, ip=ip, box=box, huelle=huelle, schale=schale, arm=arm))
    return T


def unterm_saum(K, y):
    """1 = vom Hemd verdeckt, 0 = deutlich unterhalb des Hemdsaums"""
    s = K.teil('tunika')[0][:, 1].min()
    return np.clip((y - s + .09) / .08, 0, 1)


def gewicht(K, art, P):
    """Knochengewichte (19 Spalten) für die Punkte P"""
    from scipy.spatial import cKDTree
    W = np.zeros((len(P), 19))
    ix = K.B.index
    if isinstance(art, str) and art in K.B:
        art = {art: 1}
    if isinstance(art, dict):
        for k, v in art.items():
            W[:, ix(k)] = v
        return W
    if art == 'umhang':                       # oben fest an der Brust, unten schwingt er mit Becken und Beinen
        y = P[:, 1]
        c, p = np.clip((y - .15) / .30, 0, 1), np.clip((.05 - y) / .55, 0, 1)
        W[:, ix('chest')] = c
        W[:, ix('pelvis')] = (1 - c) * (1 - .55 * p)
        r = np.clip(.5 - P[:, 0] / .30, 0, 1)
        W[:, ix('thigh_l')], W[:, ix('thigh_r')] = (1 - c) * .55 * p * (1 - r), (1 - c) * .55 * p * r
        return W / W.sum(1, keepdims=True)
    if art == 'hose':
        d, i = cKDTree((A := K.teil('tunika'))[0]).query(P, k=6)
        g = 1 / (d + .004)
        t = (A[3][i] * g[..., None]).sum(1) / g.sum(1)[:, None]
        f = unterm_saum(K, P[:, 1])[:, None]
        return t * f + gewicht(K, 'haut', P) * (1 - f)
    if art == 'kapuze':                       # oben mit dem Kopf, unten auf den Schultern
        f = np.clip((P[:, 1] - .635) / .09, 0, 1)
        W[:, ix('head')], W[:, ix('neck')], W[:, ix('chest')] = f, (1 - f) * .4, (1 - f) * .6
        return W
    if art == 'rock':                         # lange Röcke schwingen wie das Kleid der Frau
        A = Koerper('kleid').teil('tunika')
        g = (A[3][:, :3].sum(1) + A[3][:, 13:].sum(1)) > .9
        d, i = cKDTree(A[0][g] * (1, 1.0, 1)).query(P, k=16)
        g_ = 1 / (d + .02)
        W = (A[3][g][i] * g_[..., None]).sum(1)
        return W / W.sum(1, keepdims=True)
    A, _, _, w = K.teil('hands', 'tunika', 'hose', 'stiefel') if art == 'haut' else K.teil('tunika')
    if art in ('rumpf', 'becken'):            # Blech am Rumpf: Arme zählen nicht mit
        w = w.copy()
        sp = ['pelvis', 'spine', 'chest'] + (['thigh_l', 'thigh_r'] if art == 'becken' else [])
        w[:, [i for i, n in enumerate(K.B) if n not in sp]] = 0
        g = w.sum(1) > .2
        A, w = A[g], w[g]
    d, i = cKDTree(A).query(P, k=6 if art == 'haut' else 12)
    g = 1 / (d + .004)
    W = (w[i] * g[..., None]).sum(1)
    return W / W.sum(1, keepdims=True)


def bau(wer, out, namen):
    import bpy
    import bmesh
    R, N, M = moebel3d.lowpoly()
    K = Koerper(wer)
    os.makedirs(out, exist_ok=True)
    PX = int(os.environ.get('RPX', 512))
    T = modelle(R, N, M, K)
    for name in namen or list(T):
        R.reset()
        T[name]()
        S = bpy.context.scene
        dg = bpy.context.evaluated_depsgraph_get()
        neu, arten = [], []
        for o in list(S.objects):
            if o.type not in ('MESH', 'CURVE'):
                continue
            ev = o.evaluated_get(dg)
            me = bpy.data.meshes.new_from_object(ev, depsgraph=dg)
            if not len(me.polygons):
                continue
            co = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get('co', co)
            sk = np.abs(np.array(ev.matrix_world.to_scale()))
            me.transform(ev.matrix_world)
            # Muster der Stoffe wie beim Icon: dort ist die Figur rund 7-mal so groß
            me.attributes.new('oc', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', (co.reshape(-1, 3) * sk * 7).ravel())
            if ev.matrix_world.determinant() < 0:
                me.flip_normals()
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
            bm.to_mesh(me)
            bm.free()
            if o.get('schale'):                   # Vorderseite muss nach außen zeigen
                a, b = np.empty(len(me.polygons) * 3, np.float32), np.empty(len(me.polygons) * 3, np.float32)
                me.polygons.foreach_get('center', a)
                me.polygons.foreach_get('normal', b)
                a = a.reshape(-1, 3)
                if ((a - (a.max(0) + a.min(0)) / 2) * b.reshape(-1, 3)).sum() < 0:
                    me.flip_normals()
            if o.type == 'CURVE':
                me.shade_smooth()
            art = o.get('kn', '"chest"')
            if art not in arten:
                arten.append(art)
            me.attributes.new('kn', 'INT', 'POINT').data.foreach_set('value', np.full(len(me.vertices), arten.index(art), np.int32))
            neu.append(bpy.data.objects.new('t', me))
        for o in list(S.objects):
            bpy.data.objects.remove(o)
        for o in neu:
            S.collection.objects.link(o)
            o.select_set(True)
        bpy.context.view_layer.objects.active = neu[0]
        bpy.ops.object.join()
        o = bpy.context.object
        o.data.uv_layers.active = o.data.uv_layers.new(name='uv')
        w = o.modifiers.new('w', 'WEIGHTED_NORMAL')
        w.keep_sharp = True
        bpy.ops.object.modifier_apply(modifier='w')
        t3 = o.modifiers.new('t', 'TRIANGULATE')
        t3.keep_custom_normals = True
        bpy.ops.object.modifier_apply(modifier='t')
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.004, area_weight=0)
        bpy.ops.object.mode_set(mode='OBJECT')
        cls, ziel = [], []
        for sl in o.material_slots:
            m = sl.material
            nt = m.node_tree
            a = nt.nodes.new('ShaderNodeAttribute')
            a.attribute_name = 'oc'
            for t in [n for n in nt.nodes if n.type == 'TEX_COORD']:
                for l in list(t.outputs['Object'].links):
                    nt.links.new(a.outputs['Vector'], l.to_socket)
            for q in nt.nodes:
                if q.type == 'AMBIENT_OCCLUSION':
                    q.inputs['Distance'].default_value = .035
                if q.type == 'BUMP':
                    q.inputs['Distance'].default_value = .006
            p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
            metall = p.inputs['Metallic'].default_value > .4
            cls.append(8 if m.name.startswith('h8_') else 3 if m.name.startswith('m1_') else 1 if m.name.startswith('c1_') else 6 if metall else 2)
            t = nt.nodes.new('ShaderNodeTexImage')
            nt.nodes.active = t
            if metall:
                bc = p.inputs['Base Color']
                ge, xyz, mr, rp, mu = (nt.nodes.new('ShaderNode' + x) for x in ('NewGeometry', 'SeparateXYZ', 'MapRange', 'ValToRGB', 'Mix'))
                nt.links.new(ge.outputs['Normal'], xyz.inputs[0])
                nt.links.new(xyz.outputs['Y'], mr.inputs[0])
                mr.inputs['From Min'].default_value = -1
                e = rp.color_ramp.elements
                for pos, v in ((.38, .52), (.49, .55), (.58, .70), (.74, .88)):
                    e.new(pos).color = (v, v, v * 1.03, 1)
                e[0].color, e[-1].color = (.40, .39, .38, 1), (1, 1, 1, 1)
                nt.links.new(mr.outputs[0], rp.inputs[0])
                mu.data_type, mu.blend_type, mu.inputs[0].default_value = 'RGBA', 'MULTIPLY', 1
                if bc.links:
                    nt.links.new(bc.links[0].from_socket, mu.inputs[6])
                else:
                    mu.inputs[6].default_value = bc.default_value
                nt.links.new(rp.outputs[0], mu.inputs[7])
                nt.links.new(mu.outputs[2], bc)
            ziel.append((nt, p, t))
        S.render.engine = 'CYCLES'
        S.render.bake.margin = 4
        bilder = {}
        for art in ('NORMAL', 'EMIT'):
            im = bpy.data.images.new(art, PX, PX)
            if art == 'NORMAL':
                im.colorspace_settings.name = 'Non-Color'
            for nt, p, t in ziel:
                t.image = im
                nt.nodes.active = t
                if art == 'EMIT':
                    e, q = nt.nodes.new('ShaderNodeEmission'), next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
                    bc = p.inputs['Base Color']
                    if bc.links:
                        nt.links.new(bc.links[0].from_socket, e.inputs['Color'])
                    else:
                        e.inputs['Color'].default_value = bc.default_value
                    nt.links.new(e.outputs[0], q.inputs['Surface'])
            S.cycles.samples = 8 if art == 'NORMAL' else 16
            bpy.ops.object.bake(type=art)
            bilder[art] = (np.clip(np.array(im.pixels, np.float32).reshape(PX, PX, 4)[::-1, :, :3], 0, 1) * 255).round().astype(np.uint8)
        me = o.data
        me.calc_loop_triangles()
        me.calc_tangents(uvmap='uv')
        nl = len(me.loops)
        g = lambda c, a, n, d=np.float32: (lambda b: (c.foreach_get(a, b), b)[1].reshape(-1, n) if n > 1 else (c.foreach_get(a, b), b)[1])(np.empty(len(c) * n, d))
        vi, uv, nr, tg, bs = g(me.loops, 'vertex_index', 1, np.int32), g(me.uv_layers['uv'].data, 'uv', 2), g(me.loops, 'normal', 3), g(me.loops, 'tangent', 3), g(me.loops, 'bitangent_sign', 1)
        co, ka = g(me.vertices, 'co', 3), g(me.attributes['kn'].data, 'value', 1, np.int32)
        tl, tm = g(me.loop_triangles, 'loops', 3, np.int32), g(me.loop_triangles, 'material_index', 1, np.int32)
        lc = np.zeros(nl)
        lc[tl] = np.array(cls)[tm][:, None]
        E = np.c_[co[vi], nr, tg, bs, uv[:, 0], 1 - uv[:, 1], lc, vi]
        _, i, inv = np.unique(np.round(E[:, :13] * np.array([20000] * 3 + [40] * 3 + [12] * 3 + [1] + [4096] * 2 + [1])), axis=0, return_index=True, return_inverse=True)
        E, tri = E[i], inv.ravel()[tl]
        W = np.zeros((len(E), 19))
        k = ka[E[:, 13].astype(int)]
        for j, a in enumerate(arten):
            if (k == j).any():
                W[k == j] = gewicht(K, json.loads(a), E[k == j, :3])
        np.savez_compressed(os.path.join(out, name.replace('/', '_') + '.npz'), v=E[:, :13], t=tri, w=W, f=bilder['EMIT'], n=bilder['NORMAL'])
        print('fertig', wer, name, len(E), 'Punkte', len(tri), 'Dreiecke', E[:, :3].min(0).round(2), E[:, :3].max(0).round(2), flush=True)


# Griffstärke der Waffen: (von, bis, Radius) entlang des Schafts. So dick, dass eine Hand ihn wirklich umschließt (siehe haende.py)
GRIFF = {'waffe_sword': (-.075, .115, .0165), 'waffe_dagger': (-.065, .075, .0155), 'waffe_bow': (-.06, .06, .0165), 'waffe_longbow': (-.06, .06, .0165),
         'gross_greatsword': (-.23, .17, .0175), 'gross_crossbow': (-.09, .05, .022), 'stange_axe': (-.50, .20, .0175), 'stange_halberd': (-.80, .37, .0170),
         'stange_spear': (-.88, .37, .0170), 'stange_scythe': (-1.05, .11, .0170), 'wucht_mace': (-.42, .11, .0170), 'wucht_warhammer': (-.62, .17, .0185), 'wucht_flail': (-.36, .11, .0170),
         'geraet_staff': (-.14, .17, .0170), 'geraet_rod': (-.12, .22, .0165), 'geraet_hoe': (-.72, .36, .0165), 'geraet_torch': (-.24, .18, .0165),
         'steinzeug_axt': (-.34, .19, .0165), 'steinzeug_spitzhacke': (-.48, .22, .0165), 'steinzeug_hoe': (-.84, .40, .0165), 'steinzeug_spear': (-.86, .37, .0165)}


def schlank(P, T, y0, y1, r1, rand=.05, rmax=.066):
    """Schaft zwischen y0 und y1 auf Radius r1 bringen, zum Rand hin weich auslaufend"""
    ys = np.linspace(y0 - rand, y1 + rand, 41)
    q, mitte, f = P[T], [], []
    for y in ys:
        t = q[(q[..., 1].min(1) <= y) & (q[..., 1].max(1) >= y)]
        s = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            A, B = t[:, a], t[:, b]
            m = (A[:, 1] - y) * (B[:, 1] - y) < 0
            w = ((y - A[m, 1]) / (B[m, 1] - A[m, 1]))[:, None]
            s.append((A[m] + (B[m] - A[m]) * w)[:, [0, 2]])
        s = np.concatenate(s) if s else np.zeros((0, 2))
        s = s[np.hypot(*s.T) < rmax]
        if len(s) < 4:
            mitte.append((0, 0)), f.append(1)
            continue
        c = (s.min(0) + s.max(0)) / 2
        mitte.append(c), f.append(min(1, r1 / np.hypot(*(s - c).T).max()))
    f, mitte = np.array(f), np.array(mitte)
    k = np.clip(np.minimum(ys - y0, y1 - ys) / rand + 1, 0, 1)
    f = 1 - (1 - f) * k * k * (3 - 2 * k)
    m = (P[:, 1] > ys[0]) & (P[:, 1] < ys[-1])
    c = np.stack([np.interp(P[m, 1], ys, mitte[:, i]) for i in (0, 1)], 1)
    d = P[m][:, [0, 2]] - c
    # was weit außen liegt (Klinge, Parierstange, Sehne), bleibt wie es ist
    a = np.clip((rmax + .02 - np.hypot(*d.T)) / .02, 0, 1)
    g = 1 - (1 - np.interp(P[m, 1], ys, f)) * a
    P = P.copy()
    P[np.nonzero(m)[0][:, None], [0, 2]] = c + d * g[:, None]
    return P


def pack(wer, d, satz):
    """Ein Set (helm, chest, legs, boots oder cape) in eine Datei; Kantenlängen sind Zweierpotenzen"""
    from PIL import Image
    K, k = Koerper(wer), 'm' if wer == 'mensch' else 'f'
    fs = sorted(glob.glob(os.path.join(d, satz + '_*.npz')))
    sp = 2 ** math.ceil(math.log2(math.sqrt(len(fs))))
    P = max(np.load(f)['f'].shape[0] for f in fs)
    H = P * 2 ** math.ceil(math.log2(math.ceil(len(fs) / sp)))      # nur so viele Reihen wie nötig
    F, Nn = np.zeros((H, P * sp, 3), np.uint8), np.full((H, P * sp, 3), 128, np.uint8)
    vb, ib, rg, base = [], [], {}, 0
    for i, f in enumerate(fs):
        z = np.load(f)
        x, y = i % sp * P, i // sp * P
        F[y:y + P, x:x + P] = np.array(Image.fromarray(z['f']).resize((P, P), Image.LANCZOS))
        Nn[y:y + P, x:x + P] = np.array(Image.fromarray(z['n']).resize((P, P), Image.LANCZOS))
        v, W = z['v'].copy(), z['w']
        if os.path.basename(f)[:-4] in GRIFF:
            v[:, :3] = schlank(v[:, :3], z['t'].reshape(-1, 3), *GRIFF[os.path.basename(f)[:-4]])
        if f.endswith('stange_spear.npz'):       # Speerblatt des Icons ist an der Figur zu groß: schmaler und kürzer
            y = v[:, 1].copy()
            q = np.clip((-.84 - y) / .09, 0, 1)
            v[:, [0, 2]] *= (1 - .58 * q * q * (3 - 2 * q))[:, None]
            v[:, 1] = np.where(y < -.92, -.92 + (y + .92) * .66, y)
        a = np.zeros(len(v), DT)
        a['p'], a['r'] = np.round(v[:, :3] / 2 * 32767), v[:, 12]
        a['n'][:, :3], a['t'][:, :3], a['t'][:, 3] = np.round(v[:, 3:6] * 127), np.round(v[:, 6:9] * 127), np.sign(v[:, 9]) * 127
        a['u'][:, 0], a['u'][:, 1] = np.round((x + v[:, 10] * P) / F.shape[1] * 65535), np.round((y + v[:, 11] * P) / F.shape[0] * 65535)
        j = np.argsort(-W, 1)[:, :4]
        w = np.take_along_axis(W, j, 1)
        w = np.round(w / w.sum(1, keepdims=True) * 255).astype(int)
        w[:, 0] += 255 - w.sum(1)
        a['j'], a['w'] = j, w
        rg[os.path.basename(f)[:-4].split('_')[1]] = [sum(len(q) for q in ib), z['t'].size]
        vb.append(a)
        ib.append(z['t'].ravel() + base)
        base += len(v)
    assert base < 65536
    vb, ib = np.concatenate(vb), np.concatenate(ib)
    h = json.dumps(dict(v=base, i=len(ib), s=2.0, r=rg), separators=(',', ':')).encode()
    h += b' ' * ((4 - len(h) % 4) % 4)
    n = os.path.join(AUS, 'rs_' + satz + '_' + k)
    open(n + '.bin', 'wb').write(b'AKM1' + struct.pack('<I', len(h)) + h + vb.tobytes() + ib.astype('<u2').tobytes())
    Image.fromarray(F).save(n + '_f.webp', quality=86, method=5)
    Nn[..., 2] = 255
    Image.fromarray(Nn).save(n + '_n.webp', quality=88, method=5)
    print(satz, k, len(fs), 'Teile', base, 'Punkte', len(ib) // 3, 'Dreiecke', F.shape, [os.path.getsize(n + e) // 1024 for e in ('.bin', '_f.webp', '_n.webp')], 'KB')


if __name__ == '__main__':
    bau(sys.argv[2], sys.argv[3], sys.argv[4:]) if sys.argv[1] == 'bau' else [pack(*sys.argv[2:4], q) for q in sys.argv[4:] or sorted({os.path.basename(f).split('_')[0] for f in glob.glob(os.path.join(sys.argv[3], '*.npz'))})]
