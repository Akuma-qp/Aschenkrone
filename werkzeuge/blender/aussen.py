# Dinge im Freien: Lagerfeuer, Zelte, Wegsteine, Stümpfe, Getreide, Kräuter, Stege, Ruinen, Grüfte, Höhlen, Schreine, Pyramide.
# Nutzt die Werkzeuge aus bau.py und den Atlas aus aussen_tex.py, gleiches Dateiformat. Aufruf: python aussen.py <ziel.bin>
# Koordinaten: 1 = eine Spielkachel, y = 0 ist der Boden, Vorderseite nach +z.
import sys, math, json, struct, numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import bpy, bmesh
import bau as B
from aussen_tex import FELD
B.FELD.clear(); B.FELD.update(FELD)
from bau import Teil, uvc, MATT, HOLZ, METALL, LICHT, STEIN, TAU, PI
B.STOFF.update(fels=STEIN, sand=STEIN, hiero=MATT, leinwand=MATT, rinde=MATT, hirn=HOLZ, kohl=MATT, blatt=MATT, aehre=MATT, erde=MATT, eis=6)
T, BODEN = {}, set()
SCHWARZ = {}


def teil(name, boden=True):
    def d(f):
        T[name] = f
        if boden:
            BODEN.add(name)
        return f
    return d


R_ = lambda: B.rng
dreieck = lambda t: np.abs((np.asarray(t) + 1) % 2 - 1)                          # gespiegelte Wiederholung 0..1..0


# ---------------------------------------------------------------- Felsen
def klotz(r, c, g, n=15, flach=0.):
    """unregelmäßiger Brocken als Schnitt von Halbräumen: Funktion Abstand(P)"""
    A = r.normal(size=(n, 3)); A /= np.linalg.norm(A, axis=1, keepdims=True)
    if flach:
        A = np.concatenate([A, [[0, 1, 0]]])
    A = np.concatenate([A, np.eye(3), -np.eye(3)])                             # damit nichts spitz ins Leere läuft
    D = np.concatenate([r.uniform(.72, 1.0, len(A) - 6), r.uniform(.95, 1.1, 6)])
    if flach:
        D[-1] = flach
    c, g = np.array(c, float), np.array(g, float)
    return lambda P: ((((P - c) / g) @ A.T) - D).max(-1) * g.min()


def rausch(r, P, s, o=3):
    v = 0
    for k in range(o):
        for _ in range(4):
            w = r.normal(size=3); w *= TAU / s * 2 ** k / np.linalg.norm(w)
            v = v + np.sin(P @ w + r.uniform(0, TAU)) * .5 ** k * .5
    return v


def netz(feldfn, lo, hi, h, ziel):
    """Fläche der Funktion im Kasten als Dreiecksnetz, auf ziel Dreiecke vereinfacht"""
    from skimage.measure import marching_cubes
    ax = [np.arange(a, b + h, h) for a, b in zip(lo, hi)]
    G = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    V = feldfn(G.reshape(-1, 3)).reshape(G.shape[:3])
    P, F, _, _ = marching_cubes(V, 0, spacing=(h, h, h))
    P = P + np.array(lo)
    me = bpy.data.meshes.new('n'); me.from_pydata(P.tolist(), [], F[:, ::-1].tolist()); me.update()
    ob = bpy.data.objects.new('n', me); bpy.context.scene.collection.objects.link(ob)
    if len(F) > ziel:
        m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = ziel / len(F)
    dg = bpy.context.evaluated_depsgraph_get(); e = ob.evaluated_get(dg).to_mesh()
    e.calc_loop_triangles()
    P = np.array([v.co for v in e.vertices]); F = np.array([t.vertices for t in e.loop_triangles])
    bpy.data.objects.remove(ob)
    fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    m = P[F].mean(1); nn = fn / np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9)
    if np.mean(feldfn(m + nn * h * .3) - feldfn(m - nn * h * .3)) < 0:
        F = F[:, ::-1]
    return P, F


def kleide(t, P, F, feld, k, stoff=None, platz=1):
    """Netz mit Textur aus drei Richtungen; k = Kacheln je Feld"""
    fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9)
    N = np.zeros_like(P)
    for q in range(3):
        np.add.at(N, F[:, q], fn)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    gl = N[F].mean(1); gl = gl * .6 + fn * .4
    a = np.argmax(np.abs(gl) * [1, .85, 1], 1)
    for ax, (i, j) in enumerate(((2, 1), (0, 2), (0, 1))):
        f = F[a == ax]
        if not len(f):
            continue
        u, iv = np.unique(f, return_inverse=True)
        Q = P[u]
        w = .13 * np.sin(Q[:, i] * 1.7 + 2) * k
        U = np.stack([dreieck((Q[:, i] + 3.1 * ax) / k), dreieck((Q[:, j] + w + 5) / k)], -1)
        t.add(Q, uvc(feld, U[:, 0], 1 - U[:, 1]), iv.reshape(-1, 3), B.STOFF[feld] if stoff is None else stoff, platz)
    return fn


def haufen(t, feldfn, lo, hi, h, fein, grob, feld='fels', k=1.6, platz=1, stoff=None):
    z = fein if B.FEIN else grob
    P, F = netz(feldfn, lo, hi, h, z)
    kleide(t, P, F, feld, k, stoff, platz)
    return P, F


def brocken(t, seed, c, g, fein=120, grob=34, feld='fels', k=1.0, platz=1, kipp=0.):
    r = np.random.default_rng(seed)
    f0 = klotz(r, c, g, 13)
    z = rausch(np.random.default_rng(seed + 1), np.zeros((1, 3)), 1)             # Zahlenfolge verbrauchen
    f = lambda P: f0(P)
    lo, hi = np.array(c) - np.array(g) * 1.5, np.array(c) + np.array(g) * 1.5
    haufen(t, f, lo, hi, min(g) / 7, fein, grob, feld, k, platz)


# ---------------------------------------------------------------- Lager
def stamm(t, P, r, feld='rinde', platz=1, n=9, k=.7, stoff=None, kappe=(1, 1), kfeld='hirn', kplatz=0, uneben=.05, a0=None):
    """runder Stamm entlang Punkten; kappe = Schnittflächen vorn/hinten"""
    if not B.FEIN:
        n = 6
        if len(P) > 3:
            P, r = [P[0], P[len(P) // 2], P[-1]], r if np.isscalar(r) else [r[0], r[len(P) // 2], r[-1]]
    P = np.array(P, float); rr = np.full(len(P), r) if np.isscalar(r) else np.array(r, float)
    d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
    if a0 is None:
        a0 = np.array([0, 1, 0]) if abs(d[0][1]) < .9 else np.array([1, 0, 0])
    x = np.cross(d, a0); x /= np.linalg.norm(x, axis=1, keepdims=True); y = np.cross(d, x)
    w = np.linspace(0, TAU, n + 1)
    un = 1 + uneben * B.rng.normal(size=(len(P), n)); un = np.c_[un, un[:, :1]]
    V = P[:, None] + (x[:, None] * np.cos(w)[None, :, None] + y[:, None] * np.sin(w)[None, :, None]) * (rr[:, None] * un)[..., None]
    l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) + B.rng.random()
    um = max(.25, min(1, rr.max() * TAU / k)); u0 = B.rng.random() * (1 - um)
    U = np.stack(np.broadcast_arrays(u0 + um * np.linspace(0, 1, n + 1)[None], dreieck(l / k)[:, None]), -1)
    F = []
    for i in range(len(P) - 1):
        for q in range(n):
            a = i * (n + 1) + q
            F += [(a, a + n + 1, a + n + 2), (a, a + n + 2, a + 1)]
    N = (V - P[:, None]) / np.maximum(rr, 1e-6)[:, None, None]
    st = B.STOFF[feld] if stoff is None else stoff
    t.add(V, uvc(feld, U[..., 0].ravel(), U[..., 1].ravel()), F, st, platz, N.reshape(-1, 3))
    for i, sg, an in ((0, -1, kappe[0]), (-1, 1, kappe[1])):
        if an:
            Q = np.concatenate([V[i, :-1], [P[i] + d[i] * sg * rr[i] * .05]])
            e = np.stack([.5 + np.cos(w[:-1]) * .455, .5 + np.sin(w[:-1]) * .455], -1); e = np.concatenate([e, [[.5, .5]]])
            t.add(Q, uvc(kfeld, e[:, 0], e[:, 1]), [(q, (q + 1) % n, n) for q in range(n)], B.STOFF[kfeld], kplatz, [d[i] * sg] * (n + 1))


def feuerholz(t, n=6, r=.045, hoch=.34, weit=.27, platz=1):
    for i in range(n):
        a = i / n * TAU + B.rng.uniform(-.2, .2); b = a + PI + B.rng.uniform(-.5, .5)
        A = np.array([math.cos(a) * weit, .035, math.sin(a) * weit]); E = np.array([math.cos(b) * .05, hoch * B.rng.uniform(.8, 1.1), math.sin(b) * .05])
        M = (A + E) / 2 + B.rng.normal(0, .012, 3)
        stamm(t, [A, M, E], [r * B.rng.uniform(.85, 1.2), r, r * .7], platz=platz, n=7, kfeld='hirn', kplatz=platz)


@teil('feuerstelle')
def feuerstelle():
    """Farben: 1 Steine, 2 verkohltes Holz, 3 Asche"""
    t = Teil(); n = 10
    for i in range(n):
        a = i / n * TAU + B.rng.uniform(-.08, .08); g = B.rng.uniform(.075, .115)
        brocken(t, 50 + i, (math.cos(a) * .40, g * .55, math.sin(a) * .40), (g * 1.25, g, g * 1.1), 90, 20)
    t.fl(lambda u, v: (math.sin(u * TAU) * .36 * v, .055 * (1 - v ** 2) + .008, math.cos(u * TAU) * .36 * v), 14, 3, 'erde', platz=3)
    feuerholz(t, 7, platz=2)
    for i in range(4):
        a = B.rng.uniform(0, TAU); p = np.array([math.cos(a) * .2, .05, math.sin(a) * .2]); q = B.rng.uniform(0, TAU)
        stamm(t, [p, p + [math.cos(q) * .16, .02, math.sin(q) * .16]], .026, platz=2, n=6)
    return t


@teil('kochtopf')
def kochtopf():
    """Dreibein mit Kessel. 1 Holz"""
    t = Teil()
    for i in range(3):
        a = i / 3 * TAU + .5; A = np.array([math.cos(a) * .52, -.03, math.sin(a) * .52]); E = np.array([-math.cos(a) * .06, 1.10 + .03 * i, -math.sin(a) * .06])
        stamm(t, [A, (A + E) / 2 + [.012, 0, .01], E], [.030, .027, .021], platz=1, n=7)
    t.dreh([(.045, 1.06), (.050, 1.03), (.045, 1.0)], 'leinwand', 8, wdh=1, platz=0, kv=4)
    t.rohr([(0, 1.02, 0), (0, .86, 0), (0, .72, 0)], .010, n=5)
    t.rohr([(-.135 * math.cos(a), .56 + .16 * math.sin(a), 0) for a in np.linspace(0, PI, 9)], .008, n=5)
    t.dreh([(.10, .555), (.132, .56), (.140, .545), (.128, .53), (.160, .46), (.165, .39), (.130, .32), (.05, .29), (0, .285)], 'misc', 14, k=3, stoff=METALL)
    t.dreh([(0, .52), (.125, .52)], 'erde', 12, wdh=1, platz=0)
    return t


@teil('zelt')
def zelt():
    """Giebelzelt aus Leinwand, Eingang vorn, ein Flügel zurückgeschlagen. 1 Stoff, 2 Holz"""
    t = Teil(); L, H, W = .88, 1.22, .80
    durch = lambda v, z: .045 * math.sin(v * PI) * (1 - .3 * abs(z))
    def seite(q):
        def f(u, v):
            z = (1 - u * 2) * L * q
            x = W * v + .05 * v * v
            y = H * (1 - v) - .05 * math.sin(u * PI) * (1 - v) * 1.0
            s = durch(v, u * 2 - 1); fa = .012 * math.sin(u * 17 + v * 3) * v
            return (q * (x - s * .75 + fa), y - s * .5 + .02, z)
        return f
    for q in (1, -1):
        g = seite(q)
        t.fl(g, 12, 9, 'leinwand', platz=1)
        t.fl(lambda u, v: tuple(np.array(g(1 - u, v)) - [q * .018, .014, 0]), 6, 4, 'leinwand', platz=1)
    def rueck(u, v):                                                           # Rückwand
        x = (u * 2 - 1) * (W * v + .05 * v * v) * -1
        return (x, H * (1 - v) + .01, -L + .03 - .03 * math.sin(v * PI))
    t.fl(rueck, 6, 6, 'leinwand', platz=1)
    t.fl(lambda u, v: tuple(np.array(rueck(1 - u, v)) + [0, 0, .02]), 4, 3, 'leinwand', platz=1)
    # Vorderseite: links geschlossen, rechts zur Seite gerafft
    def links(u, v):
        x0, x1 = -(W * v + .05 * v * v), .10 * v
        return (x0 + (x1 - x0) * u, H * (1 - v) + .01, L - .02 + .035 * math.sin(u * 9 + v * 2) * v + .02 * math.sin(v * PI))
    t.fl(links, 9, 8, 'leinwand', (0, .6), platz=1)
    t.fl(lambda u, v: tuple(np.array(links(1 - u, v)) - [0, 0, .015]), 5, 4, 'leinwand', platz=1)
    def rechts(u, v):
        x1 = W * v + .05 * v * v; b = .30 * v * (1 - .55 * math.sin(min(1, v * 1.25) * PI))
        return (x1 - b * (1 - u), H * (1 - v) + .01, L - .02 + .05 * math.sin(u * 14) * v + .05 * v)
    t.fl(rechts, 10, 8, 'leinwand', (.6, 1), platz=1)
    t.fl(lambda u, v: tuple(np.array(rechts(1 - u, v)) - [0, 0, .02]), 5, 4, 'leinwand', (.6, 1), platz=1)
    for z in (L + .02, -L - .02):                                               # gekreuzte Stangen
        for q in (1, -1):
            stamm(t, [(q * (W + .05), -.05, z), (q * .4, .62, z), (-q * .16, H + .24, z)], [.030, .028, .022], platz=2, n=7)
    stamm(t, [(0, H + .035, -L - .14), (.01, H + .02, 0), (0, H + .035, L + .14)], .026, platz=2, n=7)
    for q in (1, -1):                                                          # Abspannseile mit Pflöcken
        for z in (-.6, .0, .6):
            a, b = (q * W * .62, H * .40, z), (q * (W + .36), .03, z * 1.12)
            t.rohr([a, tuple((np.array(a) + b) / 2 - [0, .02, 0]), b], .007, (0, .5), 4, 0, MATT)
            stamm(t, [(q * (W + .33), -.06, z * 1.12), (q * (W + .40), .10, z * 1.12)], .016, platz=2, n=5)
    # Lager im Zelt
    t.fl(lambda u, v: (-.5 + 1.0 * u, .02, -.8 + 1.5 * v), 2, 3, 'erde', platz=0)
    t.fl(lambda u, v: (-.58 + .46 * u, .06 + .07 * math.sin(u * PI), -.7 + 1.25 * v), 6, 4, 'leinwand', platz=3)
    return t


@teil('tipi')
def tipi():
    """Kegelzelt aus Häuten mit herausragenden Stangen. 1 Haut, 2 Holz"""
    t = Teil(); H, R = 1.42, .82; n = 9
    o = .55                                                                     # halbe Öffnung unten (Winkel)
    def f(u, v):
        a = o * (.15 + .85 * v) + u * (TAU - 2 * o * (.15 + .85 * v))
        r = (.07 + (R - .07) * v) * (1 - .035 * (.5 - .5 * math.cos(a * n)) * math.sin(v * PI * .9 + .2)) + .012 * math.sin(a * 23) * v
        return (math.sin(a) * r, H * (1 - v), math.cos(a) * r)
    for i in range(3):
        t.fl(lambda u, v, i=i: f((i + u) / 3, v), 12, 8, 'leinwand', platz=1)
    t.fl(lambda u, v: tuple(np.array(f(1 - u, v)) * [.965, .985, .965]), 14, 5, 'leinwand', platz=1)
    def klappe(u, v):                                                          # zurückgeschlagene Türhaut
        a = -o * (.15 + .85 * v) - u * .42 * v
        r = (.07 + (R - .07) * v) + .035 + .03 * math.sin(u * 9)
        return (math.sin(a) * r, H * (1 - v) + .01, math.cos(a) * r)
    t.fl(lambda u, v: klappe(1 - u, v), 6, 7, 'leinwand', platz=1)
    for i in range(n):
        a = (i + .5) / n * TAU
        if abs((a + PI) % TAU - PI) < o * .8:
            a = o * (1 if a < PI else -1)
        s, c = math.sin(a), math.cos(a); q = B.rng.uniform(.28, .46)
        stamm(t, [(s * R * .985, -.04, c * R * .985), (s * R * .5, H * .5, c * R * .5), (-s * q * .33, H + q, -c * q * .33)], [.028, .026, .016], platz=2, n=6)
    t.dreh([(.075, H + .02), (.092, H - .03), (.105, H - .08)], 'leinwand', 9, wdh=1, platz=2, kv=5)
    for i in range(7):                                                         # Steine am Saum
        a = .8 + i / 7 * (TAU - 1.3); g = B.rng.uniform(.05, .085)
        brocken(t, 80 + i, (math.sin(a) * (R + .05), g * .5, math.cos(a) * (R + .05)), (g * 1.2, g, g), 60, 14, platz=0)
    t.fl(lambda u, v: (math.sin(u * TAU) * R * .95 * v, .018, math.cos(u * TAU) * R * .95 * v), 12, 1, 'erde', platz=0)
    t.fl(lambda u, v: (-.42 + .4 * u, .05 + .06 * math.sin(u * PI), -.5 + .95 * v), 6, 4, 'leinwand', platz=3)
    return t


# ---------------------------------------------------------------- Stümpfe, Wegstein
def stumpf(seed, bruch):
    t = Teil(); r = np.random.default_rng(seed)
    n = 26 if B.FEIN else 11; m = 6 if B.FEIN else 3
    k = 5; ph = r.uniform(0, TAU, 3); wz = r.uniform(.6, 1.3, k)
    def rad(a, y):
        w = sum(max(0, math.cos((a - ph[0] - i * TAU / k - .3 * math.sin(i * 7)) * 1.0)) ** 14 * wz[i] for i in range(k))
        return .245 * (1 + .05 * math.sin(a * 3 + ph[1]) + .03 * math.sin(a * 7 + ph[2])) + (.05 + .30 * w) * max(0, 1 - y / .22) ** 2.2
    top = lambda a: .36 + (.05 * math.sin(a + 1) if not bruch else .10 * math.sin(a + 2) + .07 * abs(math.sin(a * 6.5 + ph[1])) + .05 * math.sin(a * 15))
    w_ = 2
    for s in range(w_):
        def f(u, v):
            a = (s + u) / w_ * TAU; y = top(a) * (1 - v) - .05 * v
            q = rad(a, max(0, y)); return (math.sin(a) * q, y, math.cos(a) * q)
        t.fl(f, n // w_, m, 'rinde', platz=1)
    w = np.linspace(0, TAU, n + 1)[:-1]
    P = [(math.sin(a) * rad(a, top(a)), top(a), math.cos(a) * rad(a, top(a))) for a in w]
    mi = [(math.sin(a) * .12, .30 if bruch else top(a) * .6 + .144 - .002, math.cos(a) * .12) for a in w]
    P = np.array(P + mi + [(0, .27 if bruch else .358, 0)])
    U = np.array([(.5 + math.sin(a) * .47, .5 + math.cos(a) * .47) for a in w] + [(.5 + math.sin(a) * .23, .5 + math.cos(a) * .23) for a in w] + [(.5, .5)])
    F = [q for i in range(n) for q in ((i, n + i, n + (i + 1) % n), (i, n + (i + 1) % n, (i + 1) % n), (n + i, 2 * n, n + (i + 1) % n))]
    F = [(a, c, b) for a, b, c in F]
    t.add(P, uvc('hirn', U[:, 0], U[:, 1]), F, HOLZ, 2)
    # Baumpilze und Moospolster
    for i in range(4 if B.FEIN else 2):
        a = ph[0] + .5 + i * .16; y = .10 + .055 * i
        q = rad(a, y) - .01; g = .055 - .006 * i
        cx, cz = math.sin(a), math.cos(a)
        t.fl(lambda u, v: (cx * q + (cx * math.cos((u - .5) * PI) + cz * math.sin((u - .5) * PI)) * g * v, y + .018 * (1 - v), cz * q + (cz * math.cos((u - .5) * PI) - cx * math.sin((u - .5) * PI)) * g * v), 6, 2, 'hirn', (.3, .7), (.3, .6), stoff=MATT, platz=3)
        t.fl(lambda u, v: (cx * q + (cx * math.cos((.5 - u) * PI) + cz * math.sin((.5 - u) * PI)) * g * v, y - .012 * (1 - v), cz * q + (cz * math.cos((.5 - u) * PI) - cx * math.sin((.5 - u) * PI)) * g * v), 4, 1, 'hirn', (.3, .7), (.3, .6), stoff=MATT, platz=3)
    return t


T['stumpf0'] = lambda: stumpf(3, 0)
T['stumpf1'] = lambda: stumpf(8, 1)
BODEN |= {'stumpf0', 'stumpf1'}


def achteck(t, r0, r1, y0, y1, feld, platz=1, k=1.2, n=8, fase=.025):
    """gefaste Platte mit n Ecken"""
    for i in range(n):
        a0, a1 = (i - .5) / n * TAU, (i + .5) / n * TAU
        p = lambda r, a, y: (math.sin(a) * r, y, math.cos(a) * r)
        L = 2 * r0 * math.sin(PI / n); o = B.rng.random() * max(0, 1 - L / k)
        mi = lambda u, A, E: tuple(np.array(A) * (1 - u) + np.array(E) * u)
        t.fl(lambda u, v: mi(u, p(r0 + (r1 - r0) * (1 - v), a0, y0 + (y1 - fase - y0) * (1 - v)), p(r0 + (r1 - r0) * (1 - v), a1, y0 + (y1 - fase - y0) * (1 - v))), 2, 1, feld, (o, o + min(1, L / k)), (.1, .1 + min(.9, (y1 - y0) / k)), platz=platz)
        t.fl(lambda u, v: mi(u, p(r1 - fase * (1 - v), a0, y1 - fase * v), p(r1 - fase * (1 - v), a1, y1 - fase * v)), 2, 1, feld, (o, o + min(1, L / k)), (.05, .1), platz=platz)
        t.fl(lambda u, v: mi(u, p((r1 - fase) * v, a0, y1), p((r1 - fase) * v, a1, y1)), 1, 1, feld, (o, o + min(1, L / k)), (.1, .1 + min(.9, r1 / k)), platz=platz)


@teil('wegstein')
def wegstein():
    """Sockelstufen, behauener Stein mit Runenfurchen (Leuchten kommt aus dem Spiel). 1 Stein, 2 heller Stein"""
    t = Teil()
    achteck(t, .84, .80, -.25, .11, 'quader', 1)
    achteck(t, .61, .575, .11, .24, 'quader', 2)
    achteck(t, .41, .38, .24, .32, 'quader', 1)
    r = np.random.default_rng(77)
    h = lambda y: .177 - .0707 * (y - .32) / 1.45                               # halbe Kantenlänge wie die alten Runen
    m = 9
    for s in range(4):
        c, q = math.cos(s * PI / 2), math.sin(s * PI / 2)
        def f(u, v):
            y = 1.80 * (1 - v) + .30 * v
            b = h(y); x = (u * 2 - 1); rand = abs(x)
            z = b - .016 * max(0, (rand - .82) / .18) ** 1.5 - .004 * math.sin(y * 9 + s) * (rand > .5)
            x = x * (b - .010 * (rand > .99))
            if rand > .99:
                k = .010 * math.sin(y * 23 + s * 2) + .008 * math.sin(y * 41); x -= math.copysign(max(0, k), x)
            return (c * x + q * z, y, -q * x + c * z)
        t.fl(f, 8, 16, 'fels', (.05 + .2 * s, .30 + .2 * s), (.02, .98), platz=2)
        a, b, y0, y1 = h(1.8), 0, 1.80, 2.04
        t.fl(lambda u, v: tuple(np.array([c * (u * 2 - 1) * a * v + q * a * v, y1 - (y1 - y0) * v, -q * (u * 2 - 1) * a * v + c * a * v])), 2, 2, 'fels', (.3, .5), (.1, .4), platz=2)
    for i in range(4):
        a = PI / 4 + i * PI / 2
        x, z = math.cos(a) * .6, math.sin(a) * .6
        t.dreh([(.0, .425), (.085, .425), (.095, .41), (.092, .385), (.068, .37), (.062, .30), (.066, .20), (.085, .17), (.09, .10)], 'quader', 9, wdh=1, platz=2, c=(x, 0, z), kv=1.2)
    for i in range(6):
        a = r.uniform(0, TAU); g = r.uniform(.04, .08)
        brocken(t, 300 + i, (math.cos(a) * .9, g * .3, math.sin(a) * .9), (g * 1.4, g, g * 1.1), 50, 12, platz=1)
    return t


@teil('runenstein')
def runenstein():
    """aufgerichteter Findling mit glatter Vorder- und Rückseite für die Runen, dazu Keilsteine am Fuß. Leuchten kommt aus dem Spiel. 1 Stein"""
    t = Teil(); r = np.random.default_rng(1212)
    ebenen = [(1, .10, 0, .335), (-1, .07, 0, .345), (.55, .86, .05, 1.86), (-.75, .62, 0, 1.50), (.05, 1, 0, 2.17), (0, .035, 1, .205), (.02, .03, -1, .205), (.8, 0, .6, .37), (-.8, 0, .6, .37), (.8, .05, -.6, .38), (-.75, 0, -.66, .36), (0, -1, 0, .45)]
    A = np.array([e[:3] for e in ebenen], float); L = np.linalg.norm(A, axis=1); A /= L[:, None]; D = np.array([e[3] for e in ebenen]) / L
    n = rausch(np.random.default_rng(5), np.zeros((1, 3)), 1)
    def f(P):
        q = np.random.default_rng(9); flach = np.clip((np.abs(P[:, 0]) - .13) / .12, 0, 1)
        return (P @ A.T - D).max(-1) + rausch(q, P, .55, 3) * (.006 + .020 * flach)
    haufen(t, f, (-.5, -.4, -.35), (.5, 2.4, .35), .035, 620, 150, 'fels', 1.1)
    for i in range(8):
        a = i * TAU / 8 + r.uniform(-.25, .25); g = r.uniform(.07, .14)
        brocken(t, 500 + i, (math.cos(a) * .47, g * .35, math.sin(a) * .34), (g * 1.5, g, g * 1.2), 70, 16)
    return t


def riesenpilz(H, R, hut, rand, seed, warzen):
    """mannshoher Pilz: gewellter Hut, Lamellen, Ring am Stiel. 1 Hut, 2 Stiel und Lamellen, 3 Warzen"""
    t = Teil(); r = np.random.default_rng(seed); w = r.uniform(0, TAU, 6); lx, lz = r.uniform(-.10, .10, 2)
    mx = lambda y: lx * (y / H) ** 2; mz = lambda y: lz * (y / H) ** 2
    welle = lambda a: 1 + .05 * np.sin(3 * a + w[0]) + .03 * np.sin(5 * a + w[1]); haeng = lambda a: .045 * np.sin(4 * a + w[2]) + .03 * np.sin(7 * a + w[3])
    def oben(a, v):                                                             # v 0 Mitte .. 1 Rand, danach eingerollt
        q = v * PI * .5 * (1 + rand); x = R * np.sin(q) * (1 + (welle(a) - 1) * v ** 2); y = H + hut * np.cos(q) * (1 - .12 * np.sin(q * 2)) + haeng(a) * v ** 3
        return np.stack([lx + np.sin(a) * x, y, lz + np.cos(a) * x], -1)
    nu, nv = (26, 9) if B.FEIN else (12, 4)
    A, V = np.meshgrid(np.linspace(0, TAU, nu + 1), np.linspace(0, 1, nv + 1)); P = oben(A, V); P += (np.sin(P[..., :1] * 19 + w[4]) * np.sin(P[..., 2:] * 17 + w[5])) * [0, .012, 0]; P[:, -1] = P[:, 0]
    i = np.arange(nv)[:, None] * (nu + 1) + np.arange(nu); F = np.concatenate([np.stack([i, i + nu + 1, i + nu + 2], -1).reshape(-1, 3), np.stack([i, i + nu + 2, i + 1], -1).reshape(-1, 3)])
    kleide(t, P.reshape(-1, 3), F, 'fels', .75, MATT, 0)
    L = 16 if B.FEIN else 8; y0 = H - .02
    for k in range(L):                                                          # Lamellen: Unterseite strahlenförmig gestreift
        a0, a1 = k / L * TAU, (k + 1) / L * TAU
        def g(u, v):
            a = a1 + (a0 - a1) * u; e = oben(np.array(a), np.array(1.)); m = np.array([lx + math.sin(a) * .09, y0 + hut * .30, lz + math.cos(a) * .09]); b = (e - [lx, 0, lz]) * [.985, 1, .985] + [lx, 0, lz]
            q = b * (1 - v) + m * v; q[1] += .06 * math.sin(PI * v); return tuple(q)
        t.fl(g, 2, 3, 'aehre', (.55, .95), (.05, .9), MATT, 1)
    n = 7; st = lambda y: .085 + .055 * math.exp(-y * 5) + .012 * math.sin(y * 7 + w[0])
    for k in range(2):
        t.fl(lambda u, v: (lambda a, y: (mx(y) + math.sin(a) * st(y), y, mz(y) + math.cos(a) * st(y)))((k + u) * PI, (y0 + hut * .30) * (1 - v) - .12 * v), 6 if B.FEIN else 3, n if B.FEIN else 3, 'aehre', (.55, .95), (.02, .98), MATT, 1)
    yr = H * .70
    if B.FEIN:                                                                  # Ring
        for k in range(3):
            t.fl(lambda u, v: (lambda a, q: (mx(yr) + math.sin(a) * q, yr - .10 * v - .015 * math.sin(a * 6) * v, mz(yr) + math.cos(a) * q))((k + u) * TAU / 3, st(yr) + .09 * v ** .7), 6, 2, 'aehre', (.55, .95), (.1, .5), MATT, 1)
    for k in range(warzen if B.FEIN else warzen // 3):
        a, v = r.uniform(0, TAU), r.uniform(.05, .92) ** .6; c = oben(np.array(a), np.array(v)); g = r.uniform(.030, .060) * (1.15 - .5 * v)
        brocken(t, seed * 50 + k, tuple(c - [0, g * .15, 0]), (g, g * .55, g), 26, 10, 'fels', .4, 2)
    return t


T['riesenpilz0'] = lambda: riesenpilz(.80, .52, .42, .16, 11, 26).farben_ab_eins(); T['riesenpilz1'] = lambda: riesenpilz(.92, .60, .20, .10, 23, 0).farben_ab_eins()


# ---------------------------------------------------------------- Feld und Garten
def halmblatt(t, p, a, L, w, neig, feld='aehre', ur=(.55, .95), platz=1, n=3):
    """schmales gebogenes Blatt; p Ansatz, a Richtung"""
    n = n if B.FEIN else 1
    P, U = [], []
    s = np.array([math.cos(a), 0, math.sin(a)]); q = np.array([-s[2], 0, s[0]])
    for i in range(n + 1):
        k = i / n; b = w * (1 - k) ** .7 * (1 if i < n else 0)
        c = np.array(p) + s * L * (math.sin(neig * k) / neig * 1.0 if neig else 0) * .9 + np.array([0, 1, 0]) * L * (k * math.cos(neig * k * .95))
        P += [c - q * b, c + q * b]; U += [(ur[0], 1 - k), (ur[1], 1 - k)]
    F = [f for i in range(n) for f in ((2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2))]
    U = np.array(U)
    t.add(P, uvc(feld, U[:, 0], U[:, 1]), F, B.STOFF[feld], platz, [np.array([0, .8, 0]) + s * .3 + q * (.5 if j % 2 else -.5) for j in range(len(P))])


def getreide(seed):
    """eine Kachel Getreide in drei Saatreihen. 1 Halme, 2 Ähren"""
    t = Teil(); r = np.random.default_rng(seed); nr = 24 if B.FEIN else 13
    for i in range(3):
        z0 = -.33 + i * .33
        t.fl(lambda u, v: (-.5 + u, .055 * math.sin(v * PI) - .012, z0 - .165 + .33 * v), 5, 4, 'erde', vr=(i / 3, (i + 1) / 3), platz=0)
        for j in range(nr):
            x = -.5 + (j + r.uniform(.1, .9)) / nr; z = z0 + r.normal(0, .035); H = r.uniform(.50, .70); a = r.uniform(0, TAU); l = r.uniform(.02, .11)
            d = np.array([math.cos(a), 0, math.sin(a)])
            A, M, E = np.array([x, .02, z]), np.array([x, H * .6, z]) + d * l * .35, np.array([x, H, z]) + d * l
            w = .0055 if B.FEIN else .009
            for q in ((1, 0, 0), (0, 0, 1)) if B.FEIN else ((1, 0, 0),):
                q = np.array(q) * w
                t.add([A - q, A + q, M - q, M + q, E - q * .7, E + q * .7], uvc('aehre', [.6, .7] * 3, [1, 1, .5, .5, 0, 0]), [(0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4)], MATT, 1, [(d[0] * .3, .7, d[2] * .3 + .5)] * 6)
            tip = E + d * .055 + [0, .095, 0]; m = (E + tip) / 2; g = r.uniform(.017, .023) * (1 if B.FEIN else 1.35)
            e = np.cross(tip - E, [0, 1, .3]); e /= np.linalg.norm(e); f = np.cross(e, tip - E); f /= np.linalg.norm(f)
            ek = 4 if B.FEIN else 3
            Q = [E - (tip - E) * .08] + [m + (e * math.cos(k / ek * TAU) + f * math.sin(k / ek * TAU)) * g for k in range(ek + 1)] + [tip]
            U = [(.25, 1)] + [(.03 + .44 * k / ek, .5) for k in range(ek + 1)] + [(.25, 0)]
            t.add(Q, uvc('aehre', *np.array(U).T), [q for k in range(ek) for q in ((0, 1 + k, 2 + k), (2 + ek, 2 + k, 1 + k))], MATT, 2, [np.array(p) - m + [0, .02, 0] for p in Q])
            if B.FEIN:                                                         # Grannen und ein Blatt
                for k in range(2):
                    o = tip + d * r.uniform(-.02, .05) + [r.normal(0, .02), .075, r.normal(0, .02)]
                    t.add([tip - e * .003, tip + e * .003, o], uvc('aehre', [.6, .65, .62], [1, 1, 0]), [(0, 1, 2)], MATT, 2, [(0, 1, 0)] * 3)
                if j % 2:
                    halmblatt(t, A + (M - A) * r.uniform(.3, .8), r.uniform(0, TAU), r.uniform(.14, .24), .009, r.uniform(1.0, 2.0), n=2)
    return t


T['getreide0'] = lambda: getreide(1)
T['getreide1'] = lambda: getreide(2)


def laub(t, p, a, L, w, neig, platz=1, feld='blatt', n=3, rinne=.25):
    """breites Blatt mit Mittelrinne"""
    n = n if B.FEIN else 2
    s = np.array([math.cos(a), 0, math.sin(a)]); q = np.array([-s[2], 0, s[0]]); c = np.array(p, float); st = L / n
    P, U, NN = [], [], []
    form = [.10, .85, 1.0, .72, 0] if n == 4 else [.12, 1.0, .82, 0] if n == 3 else [.2, 1.0, 0]
    for i in range(n + 1):
        ang = neig[0] + (neig[1] - neig[0]) * i / n
        rt = s * math.cos(ang) + np.array([0, math.sin(ang), 0]); no = -s * math.sin(ang) + np.array([0, math.cos(ang), 0])
        b = w * form[i]
        for x in (-1, 0, 1):
            P.append(c + q * x * b + no * abs(x) * b * rinne); U.append((.5 + .46 * x * (.25 + .75 * form[i]), 1 - i / n)); NN.append(no - q * x * rinne * 1.2 + [0, .35, 0])
        c = c + rt * st
    F = [f for i in range(n) for j in (0, 1) for f in ((3 * i + j, 3 * i + j + 1, 3 * i + j + 4), (3 * i + j, 3 * i + j + 4, 3 * i + j + 3))]
    U = np.array(U)
    t.add(P, uvc(feld, U[:, 0], U[:, 1]), F, MATT, platz, NN)


@teil('kohlkopf')
def kohlkopf():
    t = Teil()
    def f(u, v):
        a, b = u * TAU, v * PI * .8; q = .095 * (1 + .04 * math.sin(a * 5 + v * 6))
        return (math.sin(a) * math.sin(b) * q, .11 + math.cos(b) * q * .9, math.cos(a) * math.sin(b) * q)
    t.fl(f, 12, 6, 'kohl', platz=2)
    for k, (n, L, w, a0, a1) in enumerate(((5, .17, .085, .75, 1.45), (6, .22, .11, .35, 1.0), (7, .24, .12, .05, .45))):
        for i in range(n):
            laub(t, (0, .04, 0), i / n * TAU + k * .5 + B.rng.uniform(-.15, .15), L * B.rng.uniform(.9, 1.1), w, (a0, a1), 1, 'kohl', 4, .35)
    return t


@teil('kraut0')
def kraut0():
    """Salbei: dichter Busch. 1 Blatt, 2 Blüte"""
    t = Teil(); r = B.rng
    for i in range(46 if B.FEIN else 15):
        a = r.uniform(0, TAU); h = r.uniform(.02, .17); q = r.uniform(.01, .10)
        laub(t, (math.cos(a) * q, h, math.sin(a) * q), a + r.normal(0, .4), r.uniform(.07, .11), .022 if B.FEIN else .037, (r.uniform(.2, 1.2), r.uniform(-.4, .5)), 1, n=3 if B.FEIN else 2)
    for i in range(6):
        a = r.uniform(0, TAU); q = r.uniform(.01, .07); aufrecht(t, (math.cos(a) * q, .12, math.sin(a) * q), a, r.uniform(.12, .17), 5)
    return t


def aufrecht(t, p, a, H, n):
    """Blütenrispe: Stiel mit kleinen Quirlen"""
    p = np.array(p, float); d = np.array([math.cos(a) * .18, 1, math.sin(a) * .18]) * H
    halmblatt(t, p, a, H * 1.05, .004, .2, platz=1, n=1)
    for i in range(n):
        c = p + d * (.35 + .65 * i / n); g = .020 * (1 - .5 * i / n)
        m = 4 if B.FEIN else 3
        Q = [c + [0, -g * .5, 0]] + [c + [math.cos(k / m * TAU + i) * g, g * .25, math.sin(k / m * TAU + i) * g] for k in range(m)] + [c + [0, g * 1.1, 0]]
        F = [f for k in range(m) for f in ((0, 1 + k, 1 + (k + 1) % m), (m + 1, 1 + (k + 1) % m, 1 + k))]
        t.add(Q, uvc('blatt', [.3 + .1 * (j % 3) for j in range(m + 2)], [.2 + .1 * (j % 2) for j in range(m + 2)]), F, MATT, 2, [np.array(x) - c + [0, .01, 0] for x in Q])


@teil('kraut1')
def kraut1():
    """Lavendel. 1 Blatt, 2 Blüte"""
    t = Teil(); r = B.rng
    for i in range(60 if B.FEIN else 20):
        a = r.uniform(0, TAU); q = r.uniform(0, .05)
        halmblatt(t, (math.cos(a) * q, .0, math.sin(a) * q), a, r.uniform(.10, .19), .007 if B.FEIN else .015, r.uniform(.3, 1.1), 'blatt', (.2, .8), 1, 2)
    for i in range(17 if B.FEIN else 8):
        a = r.uniform(0, TAU); q = r.uniform(.0, .05); aufrecht(t, (math.cos(a) * q, .06, math.sin(a) * q), a, r.uniform(.17, .27), 5)
    return t


@teil('kraut2')
def kraut2():
    """Kamille/Heilkraut mit offenen Blüten. 1 Blatt, 2 Blütenblätter"""
    t = Teil(); r = B.rng
    for i in range(34 if B.FEIN else 15):
        a = r.uniform(0, TAU)
        laub(t, (math.cos(a) * .02, r.uniform(0, .05), math.sin(a) * .02), a, r.uniform(.11, .19), .030, (r.uniform(.5, 1.2), r.uniform(-.5, .2)), 1)
    for i in range(9):
        a = r.uniform(0, TAU); q = r.uniform(.03, .13); H = r.uniform(.17, .26); c = np.array([math.cos(a) * q, H, math.sin(a) * q])
        t.add([(c[0] * .3 - .004, .02, c[2] * .3), (c[0] * .3 + .004, .02, c[2] * .3), c], uvc('blatt', [.4, .6, .5], [1, 1, 0]), [(0, 1, 2)], MATT, 1, [(0, 1, 0)] * 3)
        n = 8 if B.FEIN else 5; g = r.uniform(.028, .036)
        for k in range(n):
            b = k / n * TAU; e = np.array([math.cos(b), -.12, math.sin(b)]); f = np.array([-e[2], 0, e[0]])
            t.add([c, c + e * g * .7 - f * g * .26, c + e * g, c + e * g * .7 + f * g * .26], uvc('blatt', [.5, .3, .5, .7], [.9, .4, .1, .4]), [(0, 1, 2), (0, 2, 3)], MATT, 2, [(0, 1, 0)] * 4)
        t.dreh([(0, .013), (.009, .009), (.012, .0)], 'misc', 6, wdh=1, stoff=MATT, c=tuple(c), kv=9, platz=3)
    return t


# ---------------------------------------------------------------- Steg
def steg(i):
    """Bohlen quer zur Laufrichtung x, eine Kachel lang. 1 Holz"""
    t = Teil(); n = 5
    for q in (-.36, .36):
        stamm(t, [(-.5, -.10, q), (0, -.105, q), (.5, -.10, q)], .062, platz=1, n=7, kappe=(0, 0))
    for k in range(n):
        x = -.5 + (k + .5) / n; w = 1 / n - .014; L = .53 + B.rng.uniform(-.03, .035); y = B.rng.uniform(-.008, .008); a = B.rng.uniform(-.018, .018)
        t.balken((x - a, y, -L), (x + a, y + B.rng.uniform(-.006, .006), L), w, .058, 1, fase=.12, up=(0, 1, 0), krumm=.003, seg=2)
        if B.FEIN:
            for q in (-.36, .36):
                for dx in (-.045, .045):
                    t.dreh([(0, .036), (.009, .034), (.011, .029)], 'misc', 5, wdh=1, stoff=METALL, c=(x + dx, y, q + B.rng.uniform(-.01, .01)), kv=9)
    return t


for i in range(3):
    T['steg%d' % i] = lambda i=i: steg(i)


@teil('stegpfahl', 0)
def stegpfahl():
    """Pfahl im Wasser mit Tauwicklung. 1 Holz"""
    t = Teil()
    stamm(t, [(0, -1.4, 0), (.008, -.4, .004), (0, .40, 0)], [.075, .072, .066], platz=1, n=9, kappe=(0, 1), kplatz=1)
    for i in range(3):
        t.rohr([(math.sin(a) * .080, .20 + .026 * i + a * .004, math.cos(a) * .080) for a in np.linspace(0, TAU, 9)], .014, (0, .5), 4, 0, MATT)
    return t


# ---------------------------------------------------------------- Ruinen, Gruft
def bruchkante(r, n, h, st):
    """Höhen einer eingestürzten Mauerkrone in Steinstufen"""
    y = np.cumsum(r.normal(0, st, n)); y = h + y - y.mean()
    return y


def ruinwand(seed, H):
    """1 Kachel Mauer entlang x, 0.46 dick, Krone abgebrochen. 1 Stein"""
    t = Teil(); r = np.random.default_rng(seed); B.rng = r
    hr = .26; n = 6
    hoch = H * (.62 + .5 * np.interp(np.linspace(0, 1, 9), np.linspace(0, 1, 4), r.random(4)))
    y = -.30
    while y < H * 1.15:
        x = -.5 - (r.random() * .25 if round(y / hr) % 2 else 0)
        while x < .5:
            L = r.uniform(.24, .46); a, b = max(x, -.5), min(x + L, .5); m = (a + b) / 2
            k = np.interp(m + .5, np.linspace(0, 1, 9), hoch)
            if b - a > .05 and y + hr * .6 < k:
                rand = y + hr * 1.6 > k
                hh = hr * (r.uniform(.75, 1) if rand else 1)
                if B.FEIN:
                    t.block((m, y + hh / 2 - .01, r.normal(0, .012)), (b - a - .012, hh - .012, .46 + r.uniform(-.03, .04)), 'fels', 1, None, .75, .028, r.normal(0, .06) if rand else r.normal(0, .015), .012)
                else:
                    t.block((m, y + hh / 2, 0), (b - a, hh, .46), 'bruch', 1, None, .9, sicht='xXYzZ')   # Fugen stecken hier im Bild
            x += L
        y += hr
    if B.FEIN:                                                                 # Kern, damit durch die Fugen nichts durchscheint
        for i in range(8):
            h = np.interp((i + .5) / 8, np.linspace(0, 1, 9), hoch) - .30
            if h > .1:
                t.block((-.5 + (i + .5) / 8, h / 2 - .1, 0), (.125, h + .2, .38), 'erde', 0, sicht='YzZ')
    for i in range(5):
        g = r.uniform(.05, .12)
        brocken(t, seed * 9 + i, (r.uniform(-.45, .45), g * .4, r.choice([-1, 1]) * r.uniform(.30, .46)), (g * 1.3, g, g), 60, 14)
    return t


for i, h in enumerate((.95, 1.45, 1.95)):
    T['ruinwand%d' % i] = lambda i=i, h=h: ruinwand(21 + i, h)
    BODEN.add('ruinwand%d' % i)


def ruinsaeule(seed, H, kapitell):
    t = Teil(); r = np.random.default_rng(seed); B.rng = r
    t.block((0, .02, 0), (.80, .34, .80), 'fels', 1, None, .9, .03, 0, .01)
    t.dreh([(.33, .30), (.36, .27), (.36, .22), (.33, .19)], 'fels', 20, wdh=2, platz=1, kv=1.2)
    n = 40 if B.FEIN else 14; y = .28; tr = 3 if H > 1 else 2
    for k in range(tr):
        h = (H - .28) / tr; ox, oz, dr = r.normal(0, .010, 2).tolist() + [r.uniform(0, 1)]
        letzt = k == tr - 1 and not kapitell
        rad = lambda a, yy_: (.262 - .030 * (yy_ / 2.2)) * (1 - .055 * abs(math.cos((a + dr) * 8)) ** .7)
        def f(u, v, s):
            a = (s + u) / 2 * TAU; o = h - .006 + (.16 * math.sin(a + 1) - .10 + .04 * math.sin(a * 5) if letzt else 0)
            q = rad(a, y + o * (1 - v)) - .012 * (v < .02 or v > .98)
            return (ox + math.sin(a) * q, y + o * (1 - v), oz + math.cos(a) * q)
        for s in range(2):
            t.fl(lambda u, v: f(u, v, s), n // 2, 4 if B.FEIN else 1, 'fels', (0, 1), (.2 * k, .2 * k + h / 1.2 if h < .9 else 1), platz=1)
        t.fl(lambda u, v: (lambda p: (ox + (p[0] - ox) * v, p[1] - .03 * (1 - v) * letzt, oz + (p[2] - oz) * v))(f((u * 2) % 1.00001, 0, int(u * 2 - 1e-9))), n // 2, 2, 'fels', (0, .8), (0, .4), platz=1)
        y += h
    if kapitell:
        t.dreh([(.33, H + .13), (.31, H + .10), (.27, H + .03), (.255, H)], 'fels', 20, wdh=2, platz=1, kv=1.2)
        t.block((.0, H + .20, 0), (.70, .15, .70), 'fels', 1, None, .9, .03, .06, .012)
    for i in range(4):
        g = r.uniform(.06, .15); a = r.uniform(0, TAU)
        brocken(t, seed * 7 + i, (math.cos(a) * .46, g * .45, math.sin(a) * .46), (g * 1.3, g, g * 1.1), 70, 16)
    return t


T['ruinsaeule0'] = lambda: ruinsaeule(31, .95, 0)
T['ruinsaeule1'] = lambda: ruinsaeule(32, 1.55, 0)
T['ruinsaeule2'] = lambda: ruinsaeule(33, 1.70, 1)
BODEN |= {'ruinsaeule0', 'ruinsaeule1', 'ruinsaeule2'}


def totenkopf(t, c, g, platz=0):
    f = lambda P: np.minimum(np.linalg.norm((P - [0, .55, 0]) / [.46, .45, .42], axis=1) - 1, np.linalg.norm((P - [0, .16, .10]) / [.27, .26, .30], axis=1) - 1) * .4
    au = lambda P: np.minimum.reduce([np.linalg.norm(P - [.19, .47, .40], axis=1) - .135, np.linalg.norm(P - [-.19, .47, .40], axis=1) - .135, np.linalg.norm((P - [0, .27, .42]) / [.6, 1, 1], axis=1) * .8 - .075])
    P, F = netz(lambda P: np.maximum(f(P), -au(P)), (-.6, -.2, -.6), (.6, 1.1, .6), .045, 420 if B.FEIN else 90)
    kleide(t, P * g + c, F, 'fels', .6, MATT, platz)


@teil('gruft')
def gruft():
    """Grabhaus: Sockel, Quaderwände, Steindach, Bronzetür. 1 Stein, 2 Dach"""
    t = Teil(); W, D, H = 1.50, 1.05, 1.42
    t.block((0, -.10, .02), (W + .30, .44, D + .34), 'fels', 1, None, 1.2, .03)
    t.block((0, .02, D / 2 + .30), (.80, .16, .26), 'fels', 1, None, 1.0, .03)
    for q in (1, -1):
        for m, (a, b) in enumerate(((D / 2, 1), (W / 2, 0))):
            c, s = [(1, 0), (0, 1)][m]
            L = W if m == 0 else D
            t2 = Teil(); t2.wand(-L / 2, L / 2, .10, .10 + H, a, 'quader', 5, 4, platz=1, k=1.25)
            M = np.array([[c * q, 0, s * q], [0, 1, 0], [-s * q, 0, c * q]])
            t.merge(t2, M)
    for x in (-1, 1):
        for z in (-1, 1):
            t.block((x * W / 2 * .97, .10 + H / 2, z * D / 2 * .97), (.20, H, .20), 'fels', 1, None, .9, .022)
    t.block((0, H + .15, 0), (W + .26, .14, D + .26), 'fels', 1, None, 1.2, .03)
    # Steindach aus Platten, Giebel nach vorn
    y0, y1, X, Z = H + .20, H + .72, W / 2 + .16, D / 2 + .16
    for q in (1, -1):
        for k in range(4):
            a, b = k / 4, (k + 1) / 4
            xa, xb = X * (1 - a) + .0, X * (1 - b)
            t.fl(lambda u, v: (q * (xb + (xa - xb) * v + .02 * v), y0 + (y1 - y0) * (1 - (xb + (xa - xb) * v) / X) + .045 * v + .01, (Z if q > 0 else -Z) * (1 - 2 * u)), 6, 1, 'fels', (0, 1), (a, b), platz=2)
            t.fl(lambda u, v: (q * (xa + .02), y0 + (y1 - y0) * a + .055 - .055 * v, (Z if q > 0 else -Z) * (1 - 2 * u)), 6, 1, 'fels', (0, 1), (b, b + .03), platz=2)
    t.block((0, y1 + .03, 0), (.20, .12, 2 * Z + .06), 'fels', 1, None, 1.2, .03)
    for q in (1, -1):
        t.add([(-X * q, y0 - .02, q * (Z - .06)), (X * q, y0 - .02, q * (Z - .06)), (0, y1, q * (Z - .06))], uvc('quader', [.02, .98, .5], [.7, .7, .2]), [(0, 1, 2)], STEIN, 1)
    totenkopf(t, (0, y0 + .06, Z - .10), .30, 3)
    # Tür
    zf = D / 2
    t.block((-.40, .62, zf + .02), (.16, 1.04, .16), 'fels', 1, None, .8, .02); t.block((.40, .62, zf + .02), (.16, 1.04, .16), 'fels', 1, None, .8, .02)
    t.block((0, 1.20, zf + .03), (1.04, .18, .20), 'fels', 1, None, .9, .025)
    t.fl(lambda u, v: (-.33 + .66 * u, 1.12 - 1.0 * v, zf + .012), 1, 1, 'misc', (.02, .48), (.02, .48), stoff=METALL)
    for x in (-.17, .17):
        for y in (.36, .84):
            t.block((x, y, zf + .025), (.24, .38, .03), 'misc', 0, METALL, 3, .012)
        t.rohr([(x * .28 + math.sin(a) * .035, .60 + math.cos(a) * .035, zf + .06) for a in np.linspace(0, TAU, 8)], .008, (1, 0), 4)
    return t


# ---------------------------------------------------------------- Höhlen
def hoehle(seed, B_, H, mw, mh, glatt=.0, geduckt=0):
    """Felshaufen mit Schlund. Mitte = Gebäudemitte (4 x 3 Kacheln), Schlund vorn bei z = 1.5. 1 Fels, Rückgabe auch Netz"""
    r = np.random.default_rng(seed)
    K = []
    for i in range(9):                                                         # großer Kern
        a = (i + r.uniform(-.2, .2)) / 9 * TAU
        q = r.uniform(.55, .8)
        K.append(klotz(r, (math.cos(a) * B_ * q * .75, H * r.uniform(.05, .28), -.25 + math.sin(a) * 1.05 * q), (r.uniform(.8, 1.2), H * r.uniform(.45, .75), r.uniform(.75, 1.05)), 12))
    K.append(klotz(r, (r.uniform(-.3, .3), H * .42, -.35), (B_ * .62, H * .62, 1.15), 15))
    K.append(klotz(r, (r.uniform(-.2, .2), H * .60, .55), (mw * 1.35, H * .40, .95), 13))       # Sturz über dem Eingang
    for q in (-1, 1):                                                          # Wangen
        K.append(klotz(r, (q * (mw + .52), mh * .45, 1.05), (.62, mh * .95, .72), 12))
        K.append(klotz(r, (q * (mw + .95), .20, 1.40), (.48, .52, .45), 12))
    for i in range(9):                                                         # Brocken am Fuß
        a = r.uniform(.15, TAU - .15) + PI / 2; g = r.uniform(.22, .42)
        x, z = math.cos(a) * (B_ + .25), -.2 + math.sin(a) * 1.65
        if abs(x) < mw + .45 and z > .6:
            x = math.copysign(mw + .75, x)
        K.append(klotz(r, (x, g * .4, z), (g * 1.2, g, g), 11))
    def f(P):
        d = np.full(len(P), 9.)
        for k in K:
            d = np.minimum(d, k(P))
        q = np.random.default_rng(seed + 5)
        d = d + rausch(q, P, 1.7, 2) * .07 + rausch(q, P * [.5, 1.6, .5], .55, 2) * .030
        s = np.maximum(0, (1.75 - P[:, 2]) / 1.9)                                # Gang wird nach hinten enger
        en = np.sqrt((P[:, 0] / (mw * (1 - .30 * s) + .05 * np.sin(P[:, 1] * 5))) ** 2 + (np.maximum(0, P[:, 1] + .1) / (mh * (1 - .22 * s) + .10 + .06 * np.sin(P[:, 0] * 6 + 1))) ** 2) - 1
        gang = np.maximum(en * min(mw, mh) * .9, -(P[:, 2] + .55))
        return np.maximum(np.maximum(d, -gang), -(P[:, 1] + .55))
    return f


HOEHLEN = dict(hoehle0=(101, 2.05, 2.35, .86, 1.18), hoehle1=(117, 2.10, 2.55, .82, 1.22), hoehle2=(133, 2.0, 1.75, .92, .98))
NETZE = {}


def hoehlenteil(k):
    t = Teil(); s, B_, H, mw, mh = HOEHLEN[k]; f = hoehle(s, B_, H, mw, mh)
    P, F = haufen(t, f, (-3.3, -.6, -2.6), (3.3, H * 1.35, 2.6), .085, 5200, 1100, k=1.9)
    NETZE[k + ('' if B.FEIN else '_1')] = (P, F)
    t.fl(lambda u, v: (-mw + 2 * mw * u, mh * 1.05 * (1 - v), .30), 1, 1, 'erde', platz=2)     # Dunkel am Ende des Gangs
    t.fl(lambda u, v: (-mw * 1.05 + 2.1 * mw * u, .11 + .02 * math.sin(u * 7 + v * 5) - .16 * max(0, v - .8) / .2, .25 + 1.55 * v), 5, 6, 'erde', platz=3)
    return t


def decke(k):
    """Schneedecke: weiches Tuch über dem Fels, nur wo es flach genug ist"""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from scipy.ndimage import gaussian_filter
    t = Teil(); P, F = NETZE[k]; h = .11 if B.FEIN else .24
    bv = BVHTree.FromPolygons(P.tolist(), F.tolist()); X, Z = np.arange(-3.2, 3.21, h), np.arange(-2.6, 2.41, h)
    H = np.full((len(Z), len(X)), -.6)
    for j, z in enumerate(Z):
        for i, x in enumerate(X):
            q = bv.ray_cast(Vector((x, 9, z)), Vector((0, -1, 0)))
            if q[0] is not None: H[j, i] = q[0].y
    W = gaussian_filter(H, .13 / h); gz, gx = np.gradient(W, h); st = np.hypot(gx, gz)
    da = (st < 1.25) & (W > .30) & (H > .2)
    tief = gaussian_filter(da.astype(float), .10 / h)
    Y = np.maximum(W, H - .05) + np.clip(tief * 1.7 - .75, -.35, 1) * .17
    f = []
    n = len(X)
    for j in range(len(Z) - 1):
        for i in range(n - 1):
            if da[j:j + 2, i:i + 2].sum() >= 3:
                a = j * n + i; f += [(a, a + n, a + n + 1), (a, a + n + 1, a + 1)]
    f = np.array(f); XX, ZZ = np.meshgrid(X, Z); Q = np.stack([XX, Y, ZZ], -1).reshape(-1, 3)
    N = np.stack([-np.gradient(Y, h, axis=1), np.ones_like(Y), -np.gradient(Y, h, axis=0)], -1).reshape(-1, 3)
    u, iv = np.unique(f, return_inverse=True)
    t.add(Q[u], uvc('leinwand', dreieck(Q[u][:, 0] / 3) * .02 + .36, dreieck(Q[u][:, 2] / 3) * .02 + .10), iv.reshape(-1, 3), MATT, 1, N[u] / np.linalg.norm(N[u], axis=1, keepdims=True))
    return t


for k in HOEHLEN:
    T[k] = lambda k=k: hoehlenteil(k)
    BODEN.add(k)
for k in ('hoehle0', 'hoehle1'):
    T[k + 'schnee'] = lambda k=k: decke(k)


@teil('eiszapfen', 0)
def eiszapfen():
    """Reihe Zapfen, hängt von y = 0"""
    t = Teil()
    for i in range(9):
        x = -.75 + i * .1875 + B.rng.uniform(-.05, .05); L = B.rng.uniform(.16, .52) * (1 - .3 * abs(x)); q = B.rng.uniform(.03, .05); y = .30 * (1 - (x / .85) ** 2) - .28
        t.dreh([(q, y + .06), (q * .85, y - L * .2), (q * .5, y - L * .6), (0, y - L)], 'eis', 7, wdh=1, c=(x, 0, B.rng.uniform(-.04, .04)), kv=1)
    return t


@teil('eiskristall')
def eiskristall():
    """1 Farbe"""
    t = Teil()
    for i, (x, z, H, q, nx, nz) in enumerate(((0, 0, .95, .13, .05, 0), (.17, .05, .60, .09, .38, .1), (-.16, .06, .68, .10, -.34, .12), (.05, .17, .42, .07, .1, .5), (-.05, -.15, .55, .08, -.1, -.4))):
        A = np.array([x, -.08, z]); d = np.array([nx, 1, nz]); d /= np.linalg.norm(d); a = np.cross(d, [0, 0, 1]); a /= np.linalg.norm(a); b = np.cross(d, a)
        ri = lambda h, s: [A + d * h + (a * math.cos(k / 6 * TAU + i) + b * math.sin(k / 6 * TAU + i)) * q * s for k in range(7)]
        r0, r1 = ri(0, .8), ri(H * .78, 1); S = A + d * H + a * q * .2
        for k in range(6):
            t.add([r1[k], r0[k], r0[k + 1], r1[k + 1]], uvc('eis', [.1 * k, .1 * k, .1 * k + .15, .1 * k + .15], [.1, .9, .9, .1]), [(0, 1, 2), (0, 2, 3)], 6, 1)
            t.add([S, r1[k], r1[k + 1]], uvc('eis', [.5, .4, .6], [0, .2, .2]), [(0, 1, 2)], 6, 1)
    return t


@teil('stollen')
def stollen():
    """Türstock einer Mine mit Grubenlampe und Gleis, Ursprung Schlundmitte. 1 Holz"""
    t = Teil()
    for z in (.0, -.75):
        for q in (-1, 1):
            stamm(t, [(q * .92, -.2, z), (q * .86, .8, z + .01), (q * .80, 1.62, z)], [.105, .10, .095], platz=1, n=9)
        stamm(t, [(-1.12, 1.66, z), (0, 1.70, z + .01), (1.12, 1.65, z)], [.105, .11, .10], platz=1, n=9)
    for i in range(6):
        t.balken((-1.0 + i * .36, 1.80 + B.rng.uniform(-.01, .015), -.95), (-1.0 + i * .36 + B.rng.uniform(-.03, .03), 1.80, .22), .30, .045, 1, fase=.12)
    t.balken((-.80, 1.18, .07), (-.42, 1.58, .07), .07, .09, 1); t.balken((.80, 1.18, .07), (.42, 1.58, .07), .07, .09, 1)
    for i in range(5):
        t.balken((-.45, .02, -.7 + i * .42), (.45, .02, -.7 + i * .42 + B.rng.uniform(-.03, .03)), .13, .07, 1)
    for q in (-.27, .27):
        t.block((q, .085, .15), (.045, .07, 1.95), 'misc', 0, METALL, 2.1, .010)
    t.rohr([(.5, 1.56, .10), (.5, 1.40, .10)], .008, n=4)
    lampe(t, (.5, 1.26, .10))
    return t


def lampe(t, c, g=1.):
    x, y, z = c
    t.dreh([(0, y + .14 * g), (.05 * g, y + .10 * g), (.07 * g, y + .08 * g)], 'misc', 8, wdh=1, stoff=METALL, c=(x, 0, z), kv=9)
    t.dreh([(.05 * g, y + .08 * g), (.055 * g, y), (.05 * g, y - .08 * g)], 'eis', 8, wdh=1, stoff=LICHT, c=(x, 0, z), kv=3)
    t.dreh([(.065 * g, y - .075 * g), (.07 * g, y - .10 * g), (0, y - .10 * g)], 'misc', 8, wdh=1, stoff=METALL, c=(x, 0, z), kv=9)
    for i in range(4):
        a = i / 4 * TAU; p = (x + math.sin(a) * .06 * g, z + math.cos(a) * .06 * g)
        t.rohr([(p[0], y - .08 * g, p[1]), (p[0], y + .09 * g, p[1])], .006 * g, n=4)


@teil('zwergentor')
def zwergentor():
    """Steintor der Zwerge mit Goldzeichen. 1 Stein"""
    t = Teil()
    for q in (-1, 1):
        t.block((q * .98, .10, .05), (.52, .40, .56), 'fels', 1, None, .9, .035)
        t.block((q * .98, .88, .03), (.38, 1.20, .40), 'quader', 1, None, 1.0, .03)
        t.block((q * .98, 1.55, .05), (.50, .18, .52), 'fels', 1, None, .9, .03)
        for y in (.55, .95, 1.30):
            t.block((q * .98, y, .235), (.18, .18, .03), 'misc', 0, METALL, 9, .01, 0); 
    t.block((0, 1.80, .04), (2.55, .34, .48), 'quader', 1, None, 1.0, .035)
    t.block((0, 2.10, .04), (1.75, .28, .42), 'fels', 1, None, 1.0, .035)
    t.block((0, 2.33, .04), (.95, .20, .36), 'fels', 1, None, 1.0, .035)
    for q in (-1, 1):                                                          # Hammer und Amboss als Zeichen
        t.block((q * .11, 1.86, .30), (.17, .10, .05), 'misc', 0, METALL, 9, .012)
    gold = Teil(); gold.block((0, 1.79, .30), (.05, .26, .04), 'misc', 0, METALL, 9, .01)
    t.merge(gold)
    t.dreh([(0, 0), (.11, 0), (.13, -.02), (.13, -.05)], 'misc', 8, wdh=1, stoff=METALL, c=(0, 0, 0), kv=9) if 0 else None
    return t


@teil('fackel')
def fackel():
    """Standfackel, Flamme bei y = 1.45. 1 Holz"""
    t = Teil()
    stamm(t, [(0, -.2, 0), (.012, .7, .005), (0, 1.26, 0)], [.045, .040, .036], platz=1, n=8)
    t.dreh([(.030, 1.42), (.070, 1.38), (.074, 1.30), (.052, 1.18), (.040, 1.14)], 'leinwand', 9, wdh=1, platz=2, kv=.8)
    for y, q in ((1.36, .079), (1.22, .062)):
        t.rohr([(math.sin(a) * q, y, math.cos(a) * q) for a in np.linspace(0, TAU, 9)], .010, n=4)
    for i in range(4):
        a = i / 4 * TAU + .4
        t.rohr([(math.sin(a) * .045, 1.12, math.cos(a) * .045), (math.sin(a) * .088, 1.30, math.cos(a) * .088), (math.sin(a) * .082, 1.47, math.cos(a) * .082)], .008, n=4)
    for i in range(4):
        g = .07; a = i / 4 * TAU
        brocken(t, 400 + i, (math.sin(a) * .09, .02, math.cos(a) * .09), (g * 1.2, g, g), 40, 10, platz=0)
    return t


@teil('raeuberbanner')
def raeuberbanner():
    """1 Holz, 2 Tuch"""
    t = Teil()
    stamm(t, [(0, -.2, 0), (.01, 1, 0), (0, 2.12, 0)], [.045, .04, .032], platz=1, n=8)
    stamm(t, [(-.08, 1.98, .04), (.72, 2.02, .04)], .022, platz=1, n=6)
    for s in (1, -1):
        t.fl(lambda u, v: ((.05 + .62 * u) if s > 0 else (.67 - .62 * u), 1.96 - .92 * v * (1 - .10 * abs(math.sin((u if s > 0 else 1 - u) * 9)) * (v > .9)), .06 + .035 * math.sin((u if s > 0 else 1 - u) * 5 + v * 4) * (.3 + v) - .004 * (s < 0)), 9, 10, 'leinwand', platz=2)
    totenkopf(t, (.36, 1.42, .06), .27, 0)
    return t


@teil('knochen')
def knochen():
    """Knochenreste vor dem Bau"""
    t = Teil(); r = B.rng
    for i in range(8):
        a = r.uniform(0, TAU); q = r.uniform(.15, .75); b = r.uniform(0, TAU); L = r.uniform(.16, .30)
        A = np.array([math.cos(a) * q * 1.4, .035, math.sin(a) * q * .7]); d = np.array([math.cos(b), 0, math.sin(b)]) * L
        stamm(t, [A, A + d * .12, A + d * .5 + [0, .012, 0], A + d * .88, A + d], [.034, .020, .016, .020, .036], 'fels', 1, 7, .8, MATT, kfeld='fels', kplatz=1)
    totenkopf(t, (.75, -.01, .25), .24, 1); totenkopf(t, (-.8, -.02, .05), .19, 1)
    for i in range(6):                                                         # Rippen
        for q in (1, -1):
            x = -.15 + i * .07
            stamm(t, [(x, .14, -.30), (x, .20, -.30 + q * .11), (x, .10, -.30 + q * .17), (x, .01, -.30 + q * .13)], [.013, .012, .010, .006], 'fels', 1, 5, .8, MATT, (0, 0))
    stamm(t, [(-.25, .13, -.30), (.05, .16, -.30), (.32, .12, -.30)], .020, 'fels', 1, 6, .8, MATT, kfeld='fels', kplatz=1)
    return t


# ---------------------------------------------------------------- Schrein und Pyramide
@teil('schrein')
def schrein():
    """Tempel 5 x 3 Kacheln, Tür vorn, y = 0 Boden. 1 Stein, 2 heller Stein, 3 Dach"""
    t = Teil(); W, D = 5, 3
    for i, (e, y) in enumerate(((.45, 0), (.22, .16), (0, .32))):
        t.block((0, y - .12 - .1 * (i == 0), 0), (W + e, .24 + .2 * (i == 0), D + e), 'fels', 1, None, 1.6, .03)
    y0 = .44
    for i in range(5):                                                         # Innenraum (Cella)
        for q in (1, -1):
            pass
    for q, L, a, dr in ((1, 4.2, .55, 0), (-1, 4.2, 1.15, 0), (1, 1.70, 2.1, 1), (-1, 1.70, 2.1, 1)):
        t2 = Teil(); t2.wand(-L / 2, L / 2, y0, y0 + 2.2, a, 'quader', 3, 3, platz=1, k=1.3)
        c, s = (q, 0) if not dr else (0, q)
        t.merge(t2, np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]), (0, 0, 0 if not dr else -.30))
    n = 40 if B.FEIN else 14
    for x in (-2.05, -1.02, 1.02, 2.05):                                          # geriefelte Säulen
        z = 1.12
        t.block((x, y0 + .06, z), (.52, .13, .52), 'fels', 2, None, 1.2, .02)
        t.dreh([(.21, y0 + .24), (.245, y0 + .20), (.245, y0 + .15), (.22, y0 + .12)], 'fels', 18, wdh=1, platz=2, c=(x, 0, z), kv=1)
        for s in range(2):
            t.fl(lambda u, v: (lambda a, y: (x + math.sin(a) * (.205 - .025 * (1 - v)) * (1 - .07 * abs(math.cos(a * 8)) ** .7), y, z + math.cos(a) * (.205 - .025 * (1 - v)) * (1 - .07 * abs(math.cos(a * 8)) ** .7)))((s + u) / 2 * TAU, y0 + .24 + 1.72 * (1 - v)), n // 2, 4, 'fels', platz=2)
        t.dreh([(.27, y0 + 2.08), (.255, y0 + 2.04), (.19, y0 + 1.96)], 'fels', 18, wdh=1, platz=2, c=(x, 0, z), kv=1)
        t.block((x, y0 + 2.13, z), (.54, .11, .54), 'fels', 2, None, 1.2, .02)
    y1 = y0 + 2.19
    t.block((0, y1 + .13, .05), (W + .02, .26, D - .10), 'fels', 1, None, 1.7, .025)
    t.block((0, y1 + .33, .05), (W + .30, .15, D + .16), 'fels', 2, None, 1.7, .03)
    for i in range(13):                                                        # Zahnschnitt
        t.block((-2.34 + i * .39, y1 + .22, D / 2 + .045), (.17, .09, .07), 'fels', 2, None, .8, .012, sicht='xXyZ')
    X, Z, ya, yb = W / 2 + .20, D / 2 + .16, y1 + .40, y1 + 1.28
    for q in (1, -1):
        for k in range(6):
            a, b = k / 6, (k + 1) / 6; xa, xb = X * (1 - a), X * (1 - b)
            t.fl(lambda u, v: (q * (xb + (xa - xb) * v + .02 * v), ya + (yb - ya) * (1 - (xb + (xa - xb) * v) / X) + .06 * v + .01, .05 + (Z if q > 0 else -Z) * (1 - 2 * u)), 8, 1, 'fels', (0, 1), (a, b), platz=3)
            t.fl(lambda u, v: (q * (xa + .02), ya + (yb - ya) * a + .07 - .07 * v, .05 + (Z if q > 0 else -Z) * (1 - 2 * u)), 8, 1, 'fels', (0, 1), (b - .04, b), platz=3)
    t.block((0, yb + .04, .05), (.26, .16, 2 * Z + .05), 'fels', 2, None, 1.7, .03)
    for q in (1, -1):
        g = .05 + q * (Z - .20)
        t.add([(-X * q * .97, ya, g), (X * q * .97, ya, g), (0, yb, g)], uvc('quader', [.02, .98, .5], [.75, .75, .15]), [(0, 1, 2)], STEIN, 1)
        for s in (1, -1):
            t.balken((s * X, ya + .02, .05 + q * (Z - .08)), (0, yb + .06, .05 + q * (Z - .08)), .20, .13, 2, None, 'fels', STEIN, enden=False, krumm=0)
        for s in (1, -1):
            t.block((s * (X - .10), ya + .16, .05 + q * (Z - .12)), (.26, .30, .26), 'fels', 2, None, .8, .04)
    t.dreh([(0, .06), (.18, .05), (.27, .02), (.31, 0)], 'fels', 20, wdh=2, platz=2, c=(0, 0, 0), kv=1) if 0 else None
    # Zeichen im Giebel: Sonnenscheibe
    s2 = Teil(); s2.dreh([(0, .05), (.15, .045), (.22, .02), (.24, 0)], 'misc', 18, wdh=1, stoff=METALL, platz=0, kv=9)
    t.merge(s2, np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]]), (0, ya + .30, .05 + Z - .20))
    # Tür und Stufen
    zt = .55
    t.fl(lambda u, v: (-.50 + u, y0 + 1.62 * (1 - v), zt + .012), 1, 1, 'erde', stoff=MATT, platz=0)
    SCHWARZ.setdefault('schrein', []).append(((-.52, y0 - .01, zt + .005), (.52, y0 + 1.64, zt + .02)))
    for q in (1, -1):
        t.block((q * .60, y0 + .83, zt + .06), (.22, 1.68, .16), 'fels', 2, None, .9, .02)
    t.block((0, y0 + 1.76, zt + .07), (1.62, .22, .20), 'fels', 2, None, .9, .025)
    for i in range(3):
        t.block((0, .30 - i * .15, D / 2 + .14 + i * .22), (1.9, .16 + .1 * i, .26), 'fels', 2, None, 1.3, .025, sicht='xXYZ')
    return t


@teil('feuerschale')
def feuerschale():
    """Steinpfeiler mit Eisenschale, Flamme bei y = .78. 1 Stein"""
    t = Teil()
    t.block((0, -.02, 0), (.56, .28, .56), 'fels', 1, None, 1.0, .03)
    t.block((0, .28, 0), (.34, .36, .34), 'fels', 1, None, 1.0, .03)
    t.block((0, .49, 0), (.48, .09, .48), 'fels', 1, None, 1.0, .02)
    t.dreh([(.26, .74), (.33, .76), (.34, .735), (.30, .64), (.18, .56), (.12, .53)], 'misc', 16, k=2, stoff=METALL)
    t.dreh([(0, .74), (.29, .70)], 'erde', 12, wdh=1, platz=2)
    feuerh = Teil(); feuerholz(feuerh, 4, .03, .16, .2, 2); t.merge(feuerh, None, (0, .70, 0))
    return t


# ---------------------------------------------------------------- Ignaroks Drachenhöhle
def drachenkopf():
    """Kopf und Kiefer aus dem Drachenmodell (Ruhehaltung) als verschweißte Netze: {Region: (P, F, Kieferpunkt?)}"""
    b = open(__file__.rsplit('/', 1)[0] + '/../../modelle/drache.bin', 'rb').read()
    n = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8 + n]); o = 8 + n
    D = np.dtype([('p', '<i2', 3), ('r', '<i2'), ('n', 'i1', 4), ('t', 'i1', 4), ('u', '<u2', 2), ('j', 'u1', 4), ('w', 'u1', 4)])
    v = np.frombuffer(b, D, h['v'], o); I = np.frombuffer(b, '<u2', h['i'], o + D.itemsize * h['v']).reshape(-1, 3).astype(int)
    P = v['p'] / 32767 * h['s']; w = lambda *q: sum(np.where(v['j'] == k, v['w'].astype(int), 0).sum(1) for k in q)
    kopf, kiefer = w(4, 5), w(6)
    aus = {}
    for r in ('leib', 'kiefer', 'horn', 'augel', 'auger'):
        a, c = h['r'][r]; f = I[a // 3:(a + c) // 3]
        for nm, g in (('oben', kopf), ('unten', kiefer)):
            m = f[g[f].min(1) > 128]
            if not len(m): continue
            Q, iv = np.unique(np.round(P[m.ravel()], 4), axis=0, return_inverse=True); F = iv.reshape(-1, 3)
            F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
            aus[r, nm] = (Q, F)
    return aus


def ausduennen(P, F, ziel):
    me = bpy.data.meshes.new('n'); me.from_pydata(P.tolist(), [], F.tolist()); me.update()
    ob = bpy.data.objects.new('n', me); bpy.context.scene.collection.objects.link(ob)
    if len(F) > ziel:
        ob.modifiers.new('d', 'DECIMATE').ratio = ziel / len(F)
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles()
    P = np.array([v.co for v in e.vertices]); F = np.array([t.vertices for t in e.loop_triangles]); bpy.data.objects.remove(ob)
    return P, F


@teil('drachentor', False)
def drachentor():
    """Drachenkopf aus Fels über dem Höhlenmaul. z = 0 ist die Türschwelle, der Held läuft über den Unterkiefer hinein. 1 Fels, 2 Augen, 3 Hörner und Zähne"""
    t = Teil(); r = np.random.default_rng(77); k = 12.6; kipp = -.20
    c, s_ = math.cos(kipp), math.sin(kipp)
    for (reg, nm), (P, F) in drachenkopf().items():
        Q = (P - [0, 1.66, 1.12]) * [k * 1.38, k, k]
        if nm == 'oben':
            Q = np.stack([Q[:, 0], Q[:, 1] * c - Q[:, 2] * s_, Q[:, 1] * s_ + Q[:, 2] * c], -1) + [0, 2.15, -3.1]
        else:
            Q = Q * [1.08, .75, .62] + [0, -.02 * k, -1.7]
        fein = 1.0 if B.FEIN else .22
        ziel = dict(leib=5200, kiefer=1200, horn=2600, augel=160, auger=160)[reg] * fein
        Q, F = ausduennen(Q, F, int(ziel))
        if reg == 'leib' or reg == 'kiefer':                                  # verwittert: Kanten und Risse
            Q = Q + (np.stack([rausch(np.random.default_rng(q), Q, 1.3) for q in (5, 6, 7)], -1)) * .055
        auge = reg.startswith('auge')
        kleide(t, Q, F, 'fels' if reg != 'horn' else 'hirn', 1.7 if reg != 'horn' else 1.2, LICHT if auge else STEIN, 2 if auge else 3 if reg == 'horn' else 1)
    K = [klotz(r, (q * x, y, z), (g * 1.15, g * 1.3, g), 13) for q in (-1, 1) for x, y, z, g in ((4.1, .7, -.2, 1.2), (4.7, .3, 1.1, .7), (4.2, 2.6, -2.2, 1.6), (5.2, 1.8, -1.6, 1.6), (3.7, .2, 1.0, .5))]
    K += [klotz(r, (0, 4.2, -6.6), (4.2, 3.6, 1.6), 15)]
    haufen(t, lambda P: np.minimum.reduce([q(P) for q in K]) - .06 + .07 * rausch(np.random.default_rng(3), P, 1.4), (-7.2, -.7, -8.4), (7.2, 8.4, 2.6), .22, 4600, 900, k=1.9)
    return Teil().merge(t, np.eye(3) * .5)                                   # halbe Größe wegen des Zahlenbereichs, im Spiel mit s = 2


@teil('schlund', False)
def schlund():
    """Schwarzer Hintergrund im Drachenmaul. 1 Farbe"""
    t = Teil()
    t.fl(lambda u, v: (-2.6 + 5.2 * u, 3.6 * (1 - v), -.55), 1, 1, 'erde', platz=1)
    return t


@teil('felssaeule')
def felssaeule():
    """gewachsene Säule in der Drachenhalle, 2 x 2 Felder am Fuß, 3.6 hoch. 1 Fels"""
    t = Teil(); r = np.random.default_rng(41)
    K = [klotz(r, (0, .35, 0), (1.05, .62, 1.0), 15), klotz(r, (.05, 1.2, 0), (.74, .9, .72), 14), klotz(r, (-.04, 2.2, .04), (.62, .9, .64), 14), klotz(r, (.04, 3.1, -.02), (.70, .72, .70), 14)]
    for i in range(8):
        a = i / 8 * TAU + r.uniform(-.2, .2); g = r.uniform(.2, .36); K.append(klotz(r, (math.cos(a) * .92, g * .4, math.sin(a) * .92), (g, g * 1.2, g), 11))
    haufen(t, lambda P: np.minimum.reduce([q(P) for q in K]) - .05 + .05 * rausch(np.random.default_rng(4), P, .8), (-1.5, -.4, -1.5), (1.5, 4.1, 1.5), .085, 2600, 520, k=1.5)
    return t


@teil('drachenei')
def drachenei():
    """Nest aus Geröll mit drei geschuppten Eiern. 1 Ei, 2 Geröll"""
    t = Teil(); r = np.random.default_rng(9)
    for x, z, g, kx, kz in ((-.17, .08, .30, .16, .1), (.20, .12, .26, -.2, .12), (.02, -.20, .33, .02, -.18)):
        nu, nv = (18, 14) if B.FEIN else (9, 7)
        def f(u, v, x=x, z=z, g=g, kx=kx, kz=kz):
            a, b_ = u * TAU, v * PI; q = math.sin(b_) * (1 - .16 * math.cos(b_)); s = 1 + .035 * abs(math.sin(a * 5 + v * 9) * math.sin(v * 22))
            y = math.cos(b_) * 1.38 * g * s
            return (x + math.sin(a) * q * g * s + y * kx, g * 1.05 + y, z + math.cos(a) * q * g * s + y * kz)
        t.fl(f, nu, nv, 'fels', (0, 2 / 3), (0, 1), 6, 1)
    for i in range(13 if B.FEIN else 7):
        a = i / (13 if B.FEIN else 7) * TAU; g = r.uniform(.07, .13)
        P, F = netz(klotz(r, (math.cos(a) * .50, g * .5, math.sin(a) * .50), (g * 1.4, g, g), 10), (math.cos(a) * .5 - .25, -.1, math.sin(a) * .5 - .25), (math.cos(a) * .5 + .25, .3, math.sin(a) * .5 + .25), .045, 40 if B.FEIN else 16)
        kleide(t, P, F, 'fels', 1.2, None, 2)
    return t


def feder(t, w, a, b, br, dick, ziel=(.5, 1.)):
    """Schmales Federblatt von a nach b, Breite br in Richtung w"""
    a, b, w = (np.asarray(q, float) for q in (a, b, w))
    for s in (1, -1):
        def f(u, v, s=s):
            q = (.42 + .58 * math.sin(min(1, v * 1.5) * PI / 2)) * (1 - max(0, v - .72) / .28 * .72)
            p = a + (b - a) * v + w * ((u - .5) * -s * br * q)
            return (p[0], p[1] + s * dick * (1 - abs(u - .5) * 1.8) * (1 - v * .7), p[2])
        t.fl(f, 2, 5 if B.FEIN else 3, 'leinwand', (0, .2), (0, .5), None, 1)


@teil('rabe', boden=False)
def rabe():
    """Rumpf eines Raben im Flug, Schnabel nach +z, Flügel sind eigene Teile. 1 Gefieder, 2 Schnabel"""
    t = Teil(); nu, nv = (12, 16) if B.FEIN else (8, 9)
    X = [0, .07, .16, .26, .36, .46, .58, .72, .86, 1]; Rr = [0, .030, .042, .046, .050, .066, .076, .064, .036, .012]; Y = [.028, .030, .030, .024, .012, 0, -.004, 0, .006, .008]
    def f(u, v):
        a = -u * TAU; r = np.interp(v, X, Rr) * (1 + .05 * math.sin(a * 6 + v * 31) * (v > .3)); return (math.sin(a) * r, np.interp(v, X, Y) + math.cos(a) * r * .92, .205 - v * .40)
    t.fl(f, nu, nv, 'leinwand', (0, .5), (0, .8), None, 1)
    def s(u, v):                                                               # kräftiger, leicht gebogener Schnabel
        a = u * TAU; r = .019 * (1 - v) ** .7; return (math.sin(a) * r * .75, .026 - .016 * v * v + math.cos(a) * r, .185 + v * .088)
    t.fl(s, 7, 5 if B.FEIN else 3, 'misc', (0, .1), (0, .1), METALL, 2)
    for i in range(7 if B.FEIN else 5):                                        # keilförmiger Schwanz
        q = (i / (6 if B.FEIN else 4) - .5) * 2; feder(t, (1, 0, 0), (q * .014, .010 - abs(q) * .004, -.165), (q * .085, .006 - abs(q) * .010, -.36 + abs(q) * .055), .050, .004)
    return t


@teil('rabenfluegel', boden=False)
def rabenfluegel():
    """Linker Flügel (+x), Schulter im Ursprung. 1 Gefieder"""
    t = Teil(); n = 5 if B.FEIN else 3
    def arm(u, v):
        a = -u * TAU; x = v * .30; r = .020 * (1 - v * .55); return (x, math.cos(a) * r * .8, .022 * math.sin(v * PI) + .035 + math.sin(a) * r * 1.5 - v * .01)
    t.fl(arm, 7, 7 if B.FEIN else 4, 'leinwand', (0, .2), (0, .6), None, 1)
    for i in range(9 if B.FEIN else 6):                                        # Armschwingen
        q = i / (8 if B.FEIN else 5); x = .01 + q * .20; feder(t, (1, 0, 0), (x, .004, .045 + .012 * math.sin(q * PI)), (x + .015 + q * .02, -.004, -.115 - .02 * q), .052 if B.FEIN else .07, .003)
    for i in range(7 if B.FEIN else 5):                                        # Handschwingen, gefingert
        q = i / (6 if B.FEIN else 4); a = .20 + q * 1.15; L = .205 + .045 * math.sin(q * PI); x = .215 + q * .075
        feder(t, (math.cos(a), 0, math.sin(a)), (x, .003, .045), (x + math.sin(a) * L, .012 * q, .045 - math.cos(a) * L), .040, .003)
    return t


@teil('rabenfeder', boden=False)
def rabenfeder():
    """Einzelne Feder, liegt am Boden. 1 Gefieder, 2 Kiel"""
    t = Teil(); feder(t, (1, 0, 0), (0, .006, .07), (.02, .012, -.13), .046, .003)
    def k(u, v):
        a = u * TAU; return (math.sin(a) * .0025, .008 + math.cos(a) * .0025, .13 - v * .10)
    t.fl(k, 4, 2, 'misc', (0, .1), (0, .1), METALL, 2)
    return t


@teil('feuerkorb')
def feuerkorb():
    """Eisenkorb auf drei Beinen, Flamme bei y = .62. 1 Eisen, 2 Kohle"""
    t = Teil()
    t.dreh([(.30, .66), (.34, .67), (.335, .64), (.29, .50), (.18, .40), (0, .37)], 'misc', 18, wdh=2, platz=1, stoff=METALL)
    for i in range(10 if B.FEIN else 6):
        a = i * TAU / (10 if B.FEIN else 6); t.rohr([(math.sin(a) * .33, .60, math.cos(a) * .33), (math.sin(a) * .36, .74, math.cos(a) * .36), (math.sin(a) * .33, .82, math.cos(a) * .33)], [.018, .016, .006], n=5, platz=1)
    for i in range(3):
        a = i * TAU / 3 + .5; t.rohr([(math.sin(a) * .20, .46, math.cos(a) * .20), (math.sin(a) * .27, .22, math.cos(a) * .27), (math.sin(a) * .36, 0, math.cos(a) * .36)], [.026, .024, .03], n=6, platz=1)
    feuerh = Teil(); feuerholz(feuerh, 5, .04, .15, .19, 2); t.merge(feuerh, None, (0, .52, 0))
    return t


@teil('pyramide')
def pyramide():
    """Stufenpyramide 10 x 8 Kacheln aus Sandsteinblöcken, Tor vorn, Spitze vergoldet. 1 Sandstein mit Fugen, 2 glatter Stein"""
    t = Teil(); r = B.rng; W, D, n, H = 10., 8., 9, 4.62
    hs = H / n; zm = -.4
    for k in range(n):
        s = 1 - k / (n + .15); w, d = W * s, D * s; y = k * hs
        for sd, (L, a, dr) in enumerate(((w, d / 2, 0), (d, w / 2, 1), (w, d / 2, 2), (d, w / 2, 3))):
            c, q = math.cos(dr * PI / 2), math.sin(dr * PI / 2)
            m = max(2, round(L / .92)); xs = np.linspace(-L / 2, L / 2, m + 1); xs[1:-1] += r.normal(0, .07, m - 1)
            if sd == 2 and not B.FEIN:
                m = 1; xs = np.array([-L / 2, L / 2])
            for i in range(m):
                x0, x1 = xs[i], xs[i + 1]; tief = .62; ein = max(0, r.normal(0, .025)); fehlt = r.random() < .05 and 0 < i < m - 1 and k > 0
                if sd == 0 and y < 1.8 and x1 > -.60 and x0 < .60:                 # Platz für das Tor
                    if x0 < -.75: x1 = -.60
                    elif x1 > .75: x0 = .60
                    else: continue
                hh = hs * (.55 if fehlt else 1) + r.normal(0, .010)
                p = np.array([(x0 + x1) / 2, y + hh / 2 - .15 * (k == 0), a - tief / 2 - ein])
                t.block((c * p[0] + q * p[2], p[1], -q * p[0] + c * p[2] + zm), (x1 - x0 - .012, hh + .3 * (k == 0), tief), *(('fels', 2) if r.random() < .55 and B.FEIN else ('sand', 1)), STEIN, 1.5 if B.FEIN else 1.5, .035, dr * PI / 2 + r.normal(0, .010), .016, 'xXYZ' if not B.FEIN or fehlt else 'xXYZ')
        s2 = 1 - (k + 1) / (n + .15)
        t.fl(lambda u, v: ((u - .5) * (w - .7), y + hs * .93, zm + (v - .5) * (d - .7)), max(1, int(w / 2)), max(1, int(d / 2)), 'erde', platz=3)
    # Spitze
    y = H - .02
    t.block((0, y + .10, zm), (1.02, .20, .86), 'fels', 2, None, 1.2, .03)
    for i in range(4):
        a = i * PI / 2; c, q = math.cos(a), math.sin(a); X = (.42, .36)[i % 2]; Zt = (.36, .42)[i % 2]
        t.add([(c * p[0] + q * p[2], p[1], -q * p[0] + c * p[2] + zm) for p in ((-X, y + .20, Zt), (X, y + .20, Zt), (0, y + .92, 0))], uvc('misc', [.55, .95, .75], [.45, .45, .05]), [(0, 1, 2)], METALL, 0)
    # Torbau
    zt = 3.22
    for q in (1, -1):
        t.block((q * .86, 1.12, zt - .10), (.62, 2.44, 1.5), 'hiero', 1, STEIN, 1.25, .035)
        t.block((q * .86, 2.38, zt - .10), (.76, .14, 1.62), 'fels', 2, None, 1.3, .03)
    t.block((0, 2.02, zt - .14), (1.20, .60, 1.36), 'hiero', 1, STEIN, 1.25, .025)
    t.block((0, 2.46, zt - .10), (2.62, .20, 1.72), 'fels', 2, None, 1.5, .04)
    t.fl(lambda u, v: (-.56 + 1.12 * u, 1.75 * (1 - v), zt - .05), 1, 1, 'erde', platz=0)
    SCHWARZ.setdefault('pyramide', []).append(((-.60, -.1, zt - .06), (.60, 1.8, zt - .04)))
    for i in range(3):
        t.block((0, .02 - i * .10, zt + .55 + i * .30), (1.9 + i * .3, .24, .34), 'fels', 2, None, 1.4, .03, sicht='xXYZ')
    # geflügelte Sonne über dem Tor
    s2 = Teil(); s2.dreh([(0, .06), (.10, .055), (.15, .03), (.165, 0)], 'misc', 16, wdh=1, stoff=METALL, kv=9)
    M = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]]); t.merge(s2, M, (0, 2.06, zt + .545))
    for q in (1, -1):
        for k in range(3):
            y = 2.13 - k * .065; L = .62 - k * .15
            P = [(q * .13, y + .03, zt + .565), (q * .13, y - .035, zt + .565), (q * L, y + .015, zt + .565), (q * (L + .03), y + .06, zt + .565)]
            t.add(P, uvc('misc', [.55, .55, .9, .9], [.1, .3, .3, .1]), [(0, 1, 2), (0, 2, 3)], METALL, 0, [(0, 0, 1)] * 4)
    # Obelisken und Schakale
    for q in (1, -1):
        x, z = q * 2.0, zt + .55
        t.block((x, .06, z), (.62, .34, .62), 'fels', 2, None, 1.1, .03)
        for i in range(4):
            a = i * PI / 2; c, s = math.cos(a), math.sin(a)
            t.fl(lambda u, v: (lambda b, y_: (x + c * (u * 2 - 1) * b + s * b, y_, z - s * (u * 2 - 1) * b + c * b))(.15 + .07 * v, .22 + 2.15 * (1 - v)), 2, 5, 'hiero', (.02 + .2 * i, .20 + .2 * i), (.0, 1), STEIN, 1)
            t.add([(x + c * -.15 + s * .15, 2.37, z + s * .15 + c * .15), (x + c * .15 + s * .15, 2.37, z - s * .15 + c * .15), (x, 2.66, z)], uvc('misc', [.55, .95, .75], [.45, .45, .05]), [(0, 1, 2)], METALL, 0)
    return t


def sichtbar(P, F, je=5, n=64, erlaubt=4):
    """Dreiecke, die man von nirgendwo sieht (Steinfugen, Rückseiten, Unterseiten), fallen weg.
    Von je 5 Stellen, beidseits, Strahlen in alle Richtungen außer steil nach unten; höchstens 4 dürfen ins Freie kommen."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    baum = BVHTree.FromPolygons(P.tolist(), F.tolist()); strahl = baum.ray_cast; r = np.random.default_rng(5)
    y = 1 - (np.arange(n) + .5) / n * 1.4; w = np.arange(n) * 2.39996; q = np.sqrt(1 - y * y)
    R = r.permutation(np.c_[np.cos(w) * q, y, np.sin(w) * q]); dirs = [Vector(d) for d in R]; unten = P[:, 1].min() + .004
    bary = np.array([[1, 1, 1], [8, 1, 1], [1, 8, 1], [1, 1, 8], [4, 4, 1]][:je], float); bary /= bary.sum(1, keepdims=True)
    gut = np.zeros(len(F), bool)
    for i, f in enumerate(F):
        T_ = P[f]; m = np.cross(T_[1] - T_[0], T_[2] - T_[0]); L = np.linalg.norm(m)
        if L < 1e-12:
            continue
        m /= L; frei = 0
        for p in bary @ T_:
            for sg in (1, -1):
                o = p + m * sg * .0015
                if o[1] < unten:
                    continue
                o = Vector(o); s_ = R @ m * sg
                for k in np.flatnonzero(s_ > .02):
                    if strahl(o, dirs[k])[0] is None:
                        frei += 1
                        if frei > erlaubt:
                            break
                if frei > erlaubt:
                    break
            if frei > erlaubt:
                break
        gut[i] = frei > erlaubt
    return gut



# ---------------------------------------------------------------- Höhlen von innen und altes Mauerwerk
def felswand(seed, feld='fels', k=1.5):
    """Höhlenwand, 1 breit, 2,15 hoch, Vorderseite +z. Ränder aller Fassungen passen aneinander. 1 Fels"""
    t = Teil(); r = np.random.default_rng(seed); nx, ny = (8, 11) if B.FEIN else (4, 5)
    X, V = np.meshgrid(np.linspace(-.5, .5, nx + 1), np.linspace(0, 1, ny + 1)); Y = 2.2 * V - .04
    q = np.stack([X, Y, 0 * X], -1).reshape(-1, 3)
    gem = .07 + .13 * (1 - V) ** 2 + .05 * np.sin(V * 9 + 1)                    # gemeinsames Profil: unten breiter
    fen = np.cos(X * PI) ** .7                                                  # am Rand 0
    a, b, c = r.uniform(0, 6, 3); n = .10 * np.sin(X * 5 + a) * np.sin(Y * 2.7 + b) + .07 * np.sin(X * 11 + Y * 5 + c) * np.cos(Y * 6 + a)
    n += .10 * np.maximum(0, 1 - np.hypot((X - r.uniform(-.2, .2)) / .28, (Y - r.uniform(.4, 1.5)) / .45)) + r.normal(0, .016, X.shape)
    Z = gem + fen * n; Z[-1] = -.10; Yv = Y + fen * r.normal(0, .02, X.shape); Yv[-1] = 2.17; Yv[-2] = 2.12
    P = np.stack([X, Yv, Z], -1).reshape(-1, 3); i = np.arange(ny)[:, None] * (nx + 1) + np.arange(nx)
    F = np.concatenate([np.stack([i, i + 1, i + nx + 2], -1).reshape(-1, 3), np.stack([i, i + nx + 2, i + nx + 1], -1).reshape(-1, 3)])
    kleide(t, P, F, feld, k)
    if B.FEIN:
        for j in range(r.integers(1, 4)):
            g = r.uniform(.05, .13); brocken(t, seed * 9 + j, (r.uniform(-.4, .4), g * .25, .24 + r.uniform(0, .14)), (g * 1.3, g, g), 44, 14, feld)
    return t


def felsecke(feld='fels'):
    """Pfeiler für vorspringende Ecken"""
    t = Teil(); r = np.random.default_rng(4); n, m = (10, 8) if B.FEIN else (6, 4)
    A, V = np.meshgrid(np.linspace(0, TAU, n + 1), np.linspace(0, 1, m + 1)); R = .15 + .13 * (1 - V) ** 2 + .05 * np.sin(V * 9 + 1) + .03 * np.sin(A * 3 + V * 5); R[-1] = .02
    P = np.stack([np.sin(A) * R, 2.2 * V - .04 - .02 * (V == 1), np.cos(A) * R], -1); P[:, -1] = P[:, 0]; P = P.reshape(-1, 3); i = np.arange(m)[:, None] * (n + 1) + np.arange(n)
    kleide(t, P, np.concatenate([np.stack([i, i + 1, i + n + 2], -1).reshape(-1, 3), np.stack([i, i + n + 2, i + n + 1], -1).reshape(-1, 3)]), feld, 1.5)
    return t


def grundplatte(feld, seed, h=.03, steine=0, k=1.0):
    """Boden einer Höhle, 1 x 1, Rand auf Höhe 0. 1 Farbe"""
    t = Teil(); r = np.random.default_rng(seed); n = 6 if B.FEIN else 2
    X, Z = np.meshgrid(np.linspace(-.5, .5, n + 1), np.linspace(-.5, .5, n + 1)); fen = np.cos(X * PI) * np.cos(Z * PI); Y = fen * (h * np.sin(X * 7 + seed) * np.cos(Z * 6 + seed * 2) + r.normal(0, h * .35, X.shape))
    P = np.stack([X, Y, Z], -1).reshape(-1, 3); i = np.arange(n)[:, None] * (n + 1) + np.arange(n)
    t.add(P, uvc(feld, (P[:, 0] + .5) * k, (P[:, 2] + .5) * k), np.concatenate([np.stack([i, i + n + 1, i + n + 2], -1).reshape(-1, 3), np.stack([i, i + n + 2, i + 1], -1).reshape(-1, 3)]), B.STOFF[feld], 1)
    if B.FEIN:
        for j in range(steine):
            g = r.uniform(.018, .05); brocken(t, seed * 31 + j, (r.uniform(-.45, .45), g * .2, r.uniform(-.45, .45)), (g * 1.4, g * .8, g), 20, 10)
    return t


def reliefwand():
    """Tempelwand: Quader, in Augenhöhe ein Bildband. 1 Stein, 2 Relief"""
    t = Teil(); t.quad([(-.5, 2.15, 0), (-.5, 0, 0), (.5, 0, 0), (.5, 2.15, 0)], 'quader', (0, 1), (0, 1), None, 1)
    t.quad([(-.5, 1.72, .018), (-.5, .92, .018), (.5, .92, .018), (.5, 1.72, .018)], 'hiero', (0, 1), (.1, .9), None, 2)
    for y in (.88, 1.76):
        t.block((0, y, .025), (1, .08, .05), 'quader', 1, fase=.012, sicht='yYZ')
    t.block((0, .09, .03), (1, .18, .06), 'quader', 1, fase=.014, sicht='YZ')
    return t


def quaderwand2():
    """Gruftmauer: Quader mit Sockel und Gesims. 1 Stein"""
    t = Teil(); n = (4, 6) if B.FEIN else (1, 1)
    t.fl(lambda u, v: (-.5 + u, 2.15 * (1 - v), .012 * math.sin(u * TAU) * math.sin(v * 9)), n[0], n[1], 'quader', (0, 1), (0, 1), platz=1)
    t.block((0, .10, .035), (1, .20, .07), 'quader', 1, fase=.018, sicht='YZ')
    t.block((0, 2.08, .035), (1, .12, .07), 'quader', 1, fase=.018, sicht='yYZ')
    return t


for _i in range(3):
    T['felswand%d' % _i] = lambda i=_i: felswand(601 + i)
    T['felsgrund%d' % _i] = lambda i=_i: grundplatte('erde', 5 + i, .035, (3, 1, 5)[i])
T['eiswand0'], T['eiswand1'] = (lambda: felswand(633, 'eis', 1.2)), (lambda: felswand(634, 'eis', 1.2))
T['felsecke'], T['eisecke'] = felsecke, lambda: felsecke('eis')
T['sandgrund'], T['eisgrund'] = (lambda: grundplatte('sand', 21, .02, 0)), (lambda: grundplatte('eis', 22, .02, 0))
T['reliefwand'], T['gruftwand'] = reliefwand, quaderwand2


# ---------------------------------------------------------------- Roffelheim: Wurzelwall, Tor und Riesenbaum
def strang(t, P, r, n=7, platz=1, feld='rinde', uneben=.07, a0=None):
    """Wurzel entlang vieler Punkte, sparsame Fassung mit halb so vielen Punkten statt nur dreien"""
    P = np.array(P, float); r = np.full(len(P), r) if np.isscalar(r) else np.array(r, float); f = B.FEIN
    if not f:
        q = np.r_[0:len(P) - 1:2, len(P) - 1]; P, r, n = P[q], r[q], 5
    B.FEIN = True
    stamm(t, P, r, feld=feld, platz=platz, n=n, k=1.1, kappe=(0, 0), uneben=uneben, a0=a0)
    B.FEIN = f


def dorn(t, p, d, l, w):
    """krumme Dornenspitze, drei Seiten"""
    d = np.array(d, float) / np.linalg.norm(d); h = np.cross(d, [0, 1, .2]); h /= np.linalg.norm(h); g = np.cross(d, h); p = np.array(p, float)
    Q = [p + w * (h * math.cos(a) + g * math.sin(a)) for a in (0, 2.1, 4.2)] + [p + d * l + np.array([0, l * .25, 0])]
    t.add(Q, uvc('rinde', [0, .1, .2, .1], [.2, .2, .2, .4]), [(0, 1, 3), (1, 2, 3), (2, 0, 3)], MATT, 2)


def wurzelwall(sa):
    """Stück Wall, 4 lang entlang x, 3,2 hoch, Enden passen aneinander. 1 Rinde, 2 Dornen"""
    def f():
        t = Teil(); r = np.random.default_rng(sa); x = np.linspace(-2.06, 2.06, 17)
        for i, (h, z, R, ah, az, ph) in enumerate([(.28, .62, .50, .08, .12, 0), (.30, -.62, .50, .10, .12, 2), (.98, .30, .48, .20, .30, 1), (1.05, -.32, .46, .20, .28, 4), (1.72, .16, .42, .26, .26, 2.6), (1.80, -.22, .38, .24, .24, .4), (2.42, .05, .34, .26, .22, 5.2), (2.95, 0, .22, .24, .20, .8)]):
            q = x * TAU / 4 * (1 if i % 3 else -1) + ph; e = np.clip((2.06 - abs(x)) / .9, 0, 1); w = e * (r.uniform(-.15, .15) * np.sin(x * 2.3 + i))
            strang(t, np.stack([x, h + ah * np.sin(q) + w, z + az * np.cos(q)], 1), R * (1 + .16 * np.sin(x * TAU / 4 + i)), 8 if R > .36 else 6)
        for i in range(3):                                                      # Wurzeln, die aufsteigen und wieder in den Boden tauchen
            a = -1.3 + i * 1.25 + r.uniform(-.2, .2); b = a + r.uniform(.7, 1.2) * (1 if i % 2 else -1); s = 1 if (i + sa) % 2 else -1; u = np.linspace(0, 1, 9); h = r.uniform(2.3, 3.2)
            strang(t, np.stack([a + (b - a) * u, -.2 + h * np.sin(u * PI) ** .7, s * (1.05 - .55 * np.sin(u * PI))], 1), .17 - .06 * u, 6, a0=(0, .01, 1))
        for i in range(16):
            a = r.uniform(-1.9, 1.9); s = r.choice([-1, 1]); h = r.uniform(.8, 2.9); dorn(t, (a, h, s * (.62 - .12 * h)), (r.uniform(-.5, .5), r.uniform(.1, .7), s), r.uniform(.28, .5), .05)
        return t
    return f


def wurzeltor():
    """Tor: zwei verdrehte Wurzelstämme wachsen oben zusammen, 7,6 breit, 6,4 hoch. 1 Rinde, 2 Dornen"""
    t = Teil(); u = np.linspace(0, 1, 25); w = (1 - 2 * u) * 4.15
    for i in range(6):
        ph = i / 6 * TAU; d = .46; q = u * TAU * 2.2 + ph; n = np.stack([np.cos(u * PI), np.sin(u * PI)], 1)
        X = np.sign(w) * np.minimum(np.abs(w), 3.75) * 1.0; Y = -.3 + 6.0 * np.sin(u * PI) ** .62
        strang(t, np.stack([X + n[:, 0] * d * np.cos(q), Y + n[:, 1] * d * np.cos(q), d * np.sin(q)], 1), (.34 if i < 3 else .24) * (1.25 - .5 * np.sin(u * PI)), 7, a0=(0, .01, 1))
    for s in (-1, 1):
        for i in range(5):
            a = -.9 + i * .45; v = np.linspace(0, 1, 6); strang(t, np.stack([s * (3.8 + 1.5 * v * math.cos(a)), .9 * (1 - v) ** 1.6 - .12 * v, 1.9 * v * math.sin(a) * 1.3], 1), .30 - .22 * v, 6)
    r = np.random.default_rng(5)
    for i in range(26):
        a = r.uniform(.12, .88); x = (1 - 2 * a) * 4.15; x = max(-3.75, min(3.75, x)); y = -.3 + 6.0 * math.sin(a * PI) ** .62; s = r.choice([-1, 1])
        dorn(t, (x, y + .1, s * .7), (r.uniform(-.6, .6), r.uniform(.2, .8), s), r.uniform(.3, .6), .06)
    return t


def riesenstamm():
    """Riesenbaum ohne Laub: Radius 1, 7 hoch (wird beim Setzen gestreckt), Brettwurzeln bis 2,3, oben fünf Äste bis 2,6. 1 Rinde"""
    t = Teil(); nu, nv = (36, 14) if B.FEIN else (18, 7)
    def R(a, y):
        k = 5; z = math.exp(-y * 1.5); l = .5 + .5 * math.cos(a * k + .5 * math.sin(a * 2)); return (1.0 - .075 * y + .22 * z + .05 * math.sin(a * 9 + y * 1.3) + .06 * math.sin(a * 3 - y * .8)) * (1 + .85 * z * l ** 2)
    def f(u, v):
        y = 6.2 * (1 - v) ** 1.25 - .25; a = u * TAU + .10 * y; q = R(a, max(0, y)); return (math.sin(a) * q + .10 * math.sin(y * .7), y, math.cos(a) * q + .12 * math.sin(y * .5 + 1))
    G = B.FEIN; B.FEIN = True
    for i in range(4):
        t.fl(lambda u, v, i=i: f((i + u) / 4, v), nu // 4, nv, 'rinde', (0, 1), (0, 1), platz=1)
    B.FEIN = G
    for i in range(6):                                                          # lange Wurzeln im Boden
        a = i / 6 * TAU + .4; v = np.linspace(0, 1, 7); b = a + .35 * np.sin(v * 3 + i)
        strang(t, np.stack([np.sin(b) * (1.0 + 1.5 * v), .42 * (1 - v) ** 1.5 - .07, np.cos(b) * (1.0 + 1.5 * v)], 1), .24 - .19 * v, 6)
    for i, (a, h, l) in enumerate(RIESENAST):
        v = np.linspace(0, 1, 7); strang(t, np.stack([np.sin(a + .2 * v) * l * v, 5.0 + (h - 5.0) * v ** .8, np.cos(a + .2 * v) * l * v], 1), .52 - .36 * v, 7)
    return t


RIESENAST = [(.3, 6.6, 1.9), (1.6, 6.3, 2.3), (2.9, 6.7, 1.8), (4.1, 6.2, 2.4), (5.3, 6.6, 2.0)]   # Richtung, Höhe, Länge: dort sitzt im Spiel das Laub (r3d.js)
T['wurzelwall0'], T['wurzelwall1'], T['wurzeltor'], T['riesenstamm'] = wurzelwall(1), wurzelwall(2), wurzeltor, riesenstamm


if __name__ == '__main__':
    ziel, nur = sys.argv[1], sys.argv[2:]
    vb, ib, rg, nv, ni = [], [], {}, 0, 0
    for fein in (True, False):
        for k, f in T.items():
            if nur and k not in nur and not any(q.startswith(k) for q in nur):
                continue
            B.FEIN = fein; name = k + ('' if fein else '_1')
            B.rng = np.random.default_rng(sum(map(ord, k)))
            P, N, TT, U, G, F, a = f().fertig(boden=0 if k in BODEN else None, weit=1.1 if k.startswith('hoehle') or k in ('schrein', 'pyramide') else .55)
            assert np.abs(P).max() < B.SC, k
            for lo, hi in SCHWARZ.get(k, []):
                m = np.all((P > np.array(lo)) & (P < np.array(hi)), 1) & (G // 4 == MATT); a[m] = -9
            if k in HOEHLEN:                                                    # nach hinten im Gang dunkler
                _, _, _, mw, mh = HOEHLEN[k]; m = (np.abs(P[:, 0]) < mw * 1.04) & (P[:, 1] < mh * 1.04) & (P[:, 2] < 1.6) & (P[:, 2] > -.7); a[m] *= np.clip((P[m, 2] - .35) / 1.25, 0, 1) ** 1.5
            alt = len(F); gut = sichtbar(P, F)
            if k == 'pyramide':                                                 # Torbau ganz lassen, man schaut hinein, wenn das Spiel den Held freistellt
                m = P[F].mean(1); gut |= (np.abs(m[:, 0]) < 1.4) & (m[:, 1] < 2.65) & (m[:, 2] > 2.3)
            if 'grund' in k or k.startswith(('felswand', 'eiswand', 'gruftwand', 'reliefwand')):
                gut[:] = True
            F = F[gut]; b, F = np.unique(F, return_inverse=True); F = F.reshape(-1, 3)
            P, N, TT, U, G, a = P[b], N[b], TT[b], U[b], G[b], a[b]
            A = np.zeros(len(P), dtype=[('p', '<i2', 3), ('g', '<u2'), ('n', 'i1', 3), ('a', 'u1'), ('t', 'i1', 4), ('u', '<u2', 2)])
            A['p'], A['g'], A['n'], A['a'], A['t'], A['u'] = np.round(P / B.SC * 32767), G, np.round(N * 127), np.round(np.clip(a, 0, 1) * 255), np.round(np.c_[TT[:, :3], TT[:, 3]] * 127), np.round(np.clip(U, 0, 1) * 65535)
            rg[name] = [ni, len(F) * 3, nv, len(P)]
            vb.append(A); ib.append(F.ravel()); nv += len(P); ni += len(F) * 3
            print(name, len(P), alt, '->', len(F), 'AO %.2f' % a.mean(), flush=True)
    h = json.dumps(dict(v=nv, i=ni, s=B.SC, r=rg), separators=(',', ':')).encode()
    h += b' ' * ((4 - len(h) % 4) % 4)
    open(ziel, 'wb').write(b'AKB1' + struct.pack('<I', len(h)) + h + np.concatenate(vb).tobytes() + np.concatenate(ib).astype('<u2').tobytes())
    print('fertig', nv, 'Punkte', ni // 3, 'Dreiecke')
