# Baukasten für Häuser, Zäune, Brunnen, Marktstände: Einzelteile mit Atlasfeldern aus bau_tex.py, Verschattung je Punkt per Strahlentest.
# Aufruf: /tmp/bv/bin/python bau.py <ziel.bin>. Format AKB1: Kopf {v,i,s,r:{teil:[erster Index, Anzahl, erster Punkt, Punkte]}}, je Punkt 20 Byte, Dreiecke zählen je Teil ab 0:
#   Ort i16x3 (s = Maßstab), Stoff*4+Farbplatz u16 | Normale i8x3, Verschattung u8 (0..255 als i8 gelesen) | Tangente i8x4 | uv u16x2
# Koordinaten: x rechts, y hoch, z zum Betrachter (Vorderseite); 1 = eine Spielkachel. Farbplatz 0 fest, 1 und 2 beim Zusammenbau gewählt.
# Stoffe: 0 matt, 1 Holz, 2 Glas, 3 Metall, 4 Licht, 5 Dach (kann Moos tragen), 6 glasiert, 7 Stein (Moos)
import sys, math, json, struct, numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bau_tex import FELD, S, R as RD
SC = 8.0
PI, TAU = math.pi, math.tau
MATT, HOLZ, GLAS, METALL, LICHT, DACH, GLASUR, STEIN = range(8)
STOFF = dict(putz=MATT, lehm=MATT, bruch=STEIN, quader=STEIN, backstein=STEIN, ziegel=DACH, schindel=DACH, stroh=MATT, balken=HOLZ, bretter=HOLZ, tuer=HOLZ, tuer2=HOLZ, fenster=HOLZ, orient=HOLZ, fliesen=GLASUR, misc=MATT)
rng = np.random.default_rng(3)
WH = 2.25
FEIN = True                                                                     # False = sparsame Fassung (Teilname + '_1') für die Ferne und mittlere Qualität


def uvc(feld, u, v):
    """Feldkoordinate 0..1 (v nach unten) -> Atlas"""
    f = FELD[feld]
    k = lambda t: (RD + np.asarray(t, float) * (S - 2 * RD)) / S
    return np.stack([(f % 4 + k(u)) / 4, (f // 4 + k(v)) / 4], -1)


class Teil:
    def __init__(s):
        s.P, s.U, s.G, s.F, s.n = [], [], [], [], 0
        s.H = []                                                                # Normalen (oder None)

    def add(s, P, U, F, stoff, platz=0, N=None):
        P, U = np.asarray(P, float).reshape(-1, 3), np.asarray(U, float).reshape(-1, 2)
        F = np.asarray(F, int).reshape(-1, 3)
        s.P.append(P); s.U.append(U); s.F.append(F + s.n)
        s.G.append(np.full(len(P), stoff * 4 + platz))
        s.H.append(np.full((len(P), 3), np.nan) if N is None else np.asarray(N, float).reshape(-1, 3))
        s.n += len(P)

    def merge(s, o, M=None, t=(0, 0, 0)):
        for P, U, G, F, H in zip(o.P, o.U, o.G, o.F, o.H):
            base = F.min() if len(F) else 0
            s.P.append((P if M is None else P @ np.asarray(M).T) + t); s.U.append(U); s.G.append(G)
            s.H.append(H if M is None else H @ np.asarray(M).T)
            s.F.append(F + s.n)
        s.n += o.n
        return s

    def farben_ab_eins(s):
        """Platz 0, 1, 2 beim Bauen wird zu den drei wählbaren Farben (1, 2, 3); sonst ist Platz 0 die feste Farbe der Textur"""
        s.G = [g + 1 for g in s.G]
        return s

    # ---- Flächen
    def fl(s, f, nu, nv, feld, ur=(0, 1), vr=(0, 1), stoff=None, platz=0, glatt=True):
        """Netz f(u,v) (u rechts, v nach UNTEN 0..1), Textur ur x vr im Feld"""
        if not FEIN:
            nu, nv = (n if n < 2 else math.ceil(n / 2) if n < 7 else math.ceil(n * .4) for n in (nu, nv))
        u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1))
        P = np.array([[f(a, b) for a, b in zip(x, y)] for x, y in zip(u, v)])
        U = uvc(feld, ur[0] + (ur[1] - ur[0]) * u, vr[0] + (vr[1] - vr[0]) * v)
        F = []
        for j in range(nv):
            for i in range(nu):
                a = j * (nu + 1) + i
                F += [(a, a + nu + 1, a + nu + 2), (a, a + nu + 2, a + 1)]
        s.add(P, U, F, STOFF[feld] if stoff is None else stoff, platz)

    def wand(s, x0, x1, y0, y1, z, feld, nx=4, ny=4, bauch=0., platz=0, stoff=None, phase=(0, 0), k=1.0):
        """senkrechte Fläche nach +z, an ganzen Feldern geteilt; k = Kacheln je Feld"""
        f = (lambda x, y: z) if not callable(z) else z
        xs = sorted({x0, x1} | {q * k - phase[0] for q in range(-20, 20) if x0 + 1e-4 < q * k - phase[0] < x1 - 1e-4})
        ys = sorted({y0, y1} | {q * k - phase[1] for q in range(-20, 20) if y0 + 1e-4 < q * k - phase[1] < y1 - 1e-4})
        for a, b in zip(xs, xs[1:]):
            for c, d in zip(ys, ys[1:]):
                ua, ub = ((a + phase[0]) / k) % 1, ((a + phase[0]) / k) % 1 + (b - a) / k
                q = ((c + phase[1]) / k) % 1
                nu, nv = max(1, round(nx * (b - a))), max(1, round(ny * (d - c)))
                s.fl(lambda u, v: (a + (b - a) * u, d + (c - d) * v, f(a + (b - a) * u, d + (c - d) * v)), nu, nv, feld, (ua, ub), (1 - q - (d - c) / k, 1 - q), stoff, platz)

    def balken(s, a, b, w, h, platz=0, streif=None, feld='balken', stoff=None, up=(0, 1, 0), fase=.16, enden=True, krumm=.006, seg=None, spitz=0.):
        """Balken von a nach b, w breit, h hoch, gefaste Kanten, leicht krumm. spitz = Verjüngung am Ende"""
        if not FEIN:
            seg, krumm, enden = 1, 0, enden and w * h > .004
        a, b = Vector(a), Vector(b)
        L = (b - a).length
        d = (b - a) / L
        u = Vector(up)
        u = (u - d * u.dot(d))
        if u.length < 1e-3:
            u = Vector((0, 0, 1)) - d * d.z
        u.normalize()
        q = d.cross(u)
        n = seg or max(1, round(L / .55))
        r = .5 - fase
        prof = [(-.5, -r), (-.5, r), (-r, .5), (r, .5), (.5, r), (.5, -r), (r, -.5), (-r, -.5)]
        if not FEIN:
            return s.kante(a, b, d, q, u, L, w, h, platz, st if (st := int(rng.integers(0, 4)) if streif is None else streif) is not None else 0, feld, HOLZ if stoff is None else stoff, enden, spitz)
        st = int(rng.integers(0, 4)) if streif is None else streif
        off = rng.random()
        kr = [rng.normal(0, krumm, 2) * (0 < i < n) for i in range(n + 1)]
        k0 = lambda i, k: a + d * (L * i / n) + q * (prof[k % 8][0] * w * (1 - spitz * i / n) + kr[i][0]) + u * (prof[k % 8][1] * h * (1 - spitz * i / n) + kr[i][1])
        for k in range(8):                                                     # acht Längsflächen, die schmalen Fasen gehören zur Nachbarfläche
            br = math.dist((prof[k][0] * w, prof[k][1] * h), (prof[(k + 1) % 8][0] * w, prof[(k + 1) % 8][1] * h))
            s0 = (st + k // 2) % 4
            v0 = s0 / 4 + .02 + rng.random() * max(0, .21 - br)
            for i in range(n):
                la, lb = (off + L * i / n) % 1, (off + L * i / n) % 1 + L / n
                if lb > 1:
                    la, lb = 1 - L / n if L / n < 1 else 0, 1
                P = [k0(i, k), k0(i + 1, k), k0(i + 1, k + 1), k0(i, k + 1)]
                N = []
                for j, kk in ((i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1)):
                    x, y = prof[kk % 8]
                    m = q * (x * (2 if abs(x) == .5 else .9)) + u * (y * (2 if abs(y) == .5 else .9))
                    N.append(m.normalized())
                vv = min(br, .22)
                s.add(P, uvc(feld, [la, lb, lb, la], [v0 + vv, v0 + vv, v0, v0]), [(0, 1, 2), (0, 2, 3)], HOLZ if stoff is None else stoff, platz, N)
        if enden:
            for i, sg in ((0, -1), (n, 1)):
                P = [k0(i, k) for k in range(8)]
                U = uvc('misc', [.75 + prof[k][0] * .42 for k in range(8)], [.75 + prof[k][1] * .42 for k in range(8)])
                F = [(0, k, k + 1) if sg < 0 else (0, k + 1, k) for k in range(1, 7)]
                s.add(P, U, F, HOLZ if stoff is None else stoff, platz, [d * sg] * 8)

    def kante(s, a, b, d, q, u, L, w, h, platz, st, feld, stoff, enden, spitz):
        """einfacher Balken: vier Seiten"""
        E = [(-.5, -.5), (-.5, .5), (.5, .5), (.5, -.5)]
        p = lambda t, k: a + d * (L * t) + q * (E[k % 4][0] * w * (1 - spitz * t)) + u * (E[k % 4][1] * h * (1 - spitz * t))
        for k in range(4):
            br = min(.21, h if k % 2 == 0 else w)
            v0 = ((st + k) % 4) / 4 + .02
            m = (-q, u, q, -u)[k]
            s.add([p(0, k), p(1, k), p(1, k + 1), p(0, k + 1)], uvc(feld, [0, min(1, L), min(1, L), 0], [v0 + br, v0 + br, v0, v0]), [(0, 1, 2), (0, 2, 3)], stoff, platz, [m] * 4)
        if enden:
            for t, sg in ((0, -1), (1, 1)):
                s.add([p(t, k) for k in range(4)], uvc('misc', [.75 + e[0] * .42 for e in E], [.75 + e[1] * .42 for e in E]), [(0, 1, 2), (0, 2, 3)], stoff, platz, [d * sg] * 4)

    def quad(s, P, feld, ur=(0, 1), vr=(0, 1), stoff=None, platz=0):
        """Ecken: oben links, unten links, unten rechts, oben rechts"""
        s.add(P, uvc(feld, [ur[0], ur[0], ur[1], ur[1]], [vr[0], vr[1], vr[1], vr[0]]), [(0, 1, 2), (0, 2, 3)], STOFF[feld] if stoff is None else stoff, platz)

    def block(s, c, g, feld, platz=0, stoff=None, k=1.0, fase=.02, yaw=0., rauh=0., sicht='xXyYzZ'):
        """Quader mit Fasen; k = Kacheln je Feld"""
        c, g = np.array(c, float), np.array(g, float) / 2
        ca, sa = math.cos(yaw), math.sin(yaw)
        ph = rng.random(2)
        T = lambda p: np.array([c[0] + p[0] * ca + p[2] * sa, c[1] + p[1], c[2] - p[0] * sa + p[2] * ca])
        J = {}
        def ecke(sx, sy, sz):
            return J.setdefault((sx, sy, sz), rng.normal(0, rauh, 3) if rauh else np.zeros(3))
        for ax, sg, tag in ((0, -1, 'x'), (0, 1, 'X'), (1, -1, 'y'), (1, 1, 'Y'), (2, -1, 'z'), (2, 1, 'Z')):
            if tag not in sicht:
                continue
            u_, v_ = {0: ((0, 0, -sg), (0, 1, 0)), 1: ((1, 0, 0), (0, 0, -sg)), 2: ((sg, 0, 0), (0, 1, 0))}[ax]
            u_, v_ = np.array(u_, float), np.array(v_, float)
            n = np.zeros(3); n[ax] = sg
            gu, gv = abs(u_ @ g), abs(v_ @ g)
            fu, fv = min(fase, gu * .45), min(fase, gv * .45)
            if not FEIN or fase <= 0:
                P = [T(u_ * x + v_ * y + n * g[ax]) for x, y in ((-gu, gv), (-gu, -gv), (gu, -gv), (gu, gv))]
                W, H_ = min(1, 2 * gu / k), min(1, 2 * gv / k)
                o = [ph[0] * (1 - W), ph[1] * (1 - H_)]
                s.add(P, uvc(feld, [o[0], o[0], o[0] + W, o[0] + W], [o[1], o[1] + H_, o[1] + H_, o[1]]), [(0, 1, 2), (0, 2, 3)], STOFF[feld] if stoff is None else stoff, platz, [(n[0] * ca + n[2] * sa, n[1], -n[0] * sa + n[2] * ca)] * 4)
                continue
            P, N, U = [], [], []
            for vv in (gv, gv - fv, -gv + fv, -gv):
                for uu in (-gu, -gu + fu, gu - fu, gu):
                    rnd = (abs(uu) == gu) + (abs(vv) == gv)
                    p = u_ * uu + v_ * vv + n * (g[ax] - (fase * .5 if rnd else 0) * 1.0)
                    e = ecke(*np.sign(p).astype(int))
                    P.append(T(p + e))
                    m = n + (u_ * np.sign(uu) if abs(uu) == gu else 0) + (v_ * np.sign(vv) if abs(vv) == gv else 0)
                    m = m / np.linalg.norm(m)
                    N.append((m[0] * ca + m[2] * sa, m[1], -m[0] * sa + m[2] * ca))
                    U.append(((uu + gu) / k, (gv - vv) / k))
            U = np.array(U)
            W, H_ = 2 * gu / k, 2 * gv / k
            o = [ph[0] * max(0, 1 - W), ph[1] * max(0, 1 - H_)]
            U = uvc(feld, o[0] + U[:, 0] * min(1, 1 / max(W, 1e-6)) if W > 1 else o[0] + U[:, 0], o[1] + U[:, 1] * min(1, 1 / max(H_, 1e-6)) if H_ > 1 else o[1] + U[:, 1])
            F = []
            for j in range(3):
                for i in range(3):
                    a = j * 4 + i
                    F += [(a, a + 4, a + 5), (a, a + 5, a + 1)]
            s.add(P, U, F, STOFF[feld] if stoff is None else stoff, platz, N)

    def dreh(s, prof, feld, nu=16, k=1.0, stoff=None, platz=0, c=(0, 0, 0), bogen=(0, TAU), wdh=None, kv=None):
        """Drehkörper, prof = [(r, y)] von oben nach unten; Textur wdh-mal herum"""
        if not FEIN:
            nu = max(5, round(nu * .55))
        prof = np.array(prof, float)
        l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(prof, axis=0).T))])
        w = wdh or max(1, round(prof[:, 0].max() * TAU / k))
        nj = len(prof) - 1
        for t in range(w):
            m = max(1, round(nu / w))
            for j in range(nj):
                va, vb = l[j] / (kv or k), l[j + 1] / (kv or k)
                va, vb = va - math.floor(va + 1e-6), vb - math.floor(va + 1e-6)
                if vb > 1:
                    va, vb = max(0, 1 - (vb - va)), 1
                def f(u, v):
                    a = bogen[0] + (bogen[1] - bogen[0]) * (t + u) / w
                    r, y = prof[j] + (prof[j + 1] - prof[j]) * v
                    return (c[0] + math.sin(a) * r, c[1] + y, c[2] + math.cos(a) * r)
                s.fl(f, m, 1, feld, (0, 1), (va, vb), stoff, platz)

    def rohr(s, P, r, quad4=(0, 0), n=6, platz=0, stoff=METALL):
        """Stab entlang Punkten, Feld misc; quad4 = Viertel (0,0 Eisen, 1,0 Gold)"""
        if not FEIN:
            n = 3
            if len(P) > 5:
                P, r = list(P)[::2] + ([P[-1]] if len(P) % 2 == 0 else []), r if np.isscalar(r) else (list(r)[::2] + ([r[-1]] if len(P) % 2 == 0 else []))
        P = [Vector(p) for p in P]
        V, U, N = [], [], []
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            a = Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((1, 0, 0))
            x = d.cross(a).normalized(); y = d.cross(x)
            for k in range(n + 1):
                m = x * math.cos(k / n * TAU) + y * math.sin(k / n * TAU)
                V.append(p + m * (r if np.isscalar(r) else r[i])); N.append(m)
                U.append((quad4[0] / 2 + .05 + .4 * k / n, quad4[1] / 2 + .05 + .4 * (i % 2)))
        U = np.array(U)
        F = []
        for i in range(len(P) - 1):
            for k in range(n):
                a = i * (n + 1) + k
                F += [(a, a + n + 1, a + n + 2), (a, a + n + 2, a + 1)]
        s.add(V, uvc('misc', U[:, 0], U[:, 1]), F, stoff, platz, N)

    def fertig(s, ao=True, weit=.55, boden=None):
        P, U, G, F, H = np.concatenate(s.P), np.concatenate(s.U), np.concatenate(s.G), np.concatenate(s.F), np.concatenate(s.H)
        fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
        # Dreiecke nach der vorgegebenen Normale ausrichten
        hat = ~np.isnan(H[F[:, 0], 0])
        dreh = hat & ((fn * H[F[:, 0]]).sum(1) < 0)
        F[dreh] = F[dreh][:, [0, 2, 1]]; fn[dreh] *= -1
        N = np.zeros_like(P)
        for k in range(3):
            np.add.at(N, F[:, k], fn)
        # gleiche Orte ohne vorgegebene Normale gemeinsam glätten, wenn die Flächen ähnlich stehen
        q = np.round(P * 2000).astype(int)
        _, inv = np.unique(np.c_[q, G // 4], axis=0, return_inverse=True)
        inv = inv.ravel()
        M = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
        A = np.zeros((inv.max() + 1, 3)); np.add.at(A, inv, N)
        A = A[inv]; A /= np.maximum(np.linalg.norm(A, axis=1, keepdims=True), 1e-12)
        nah = (A * M).sum(1) > .80
        N = np.where(nah[:, None], A, M)
        N = np.where(np.isnan(H), N, H)
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
        e1, e2 = P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]
        d1, d2 = U[F[:, 1]] - U[F[:, 0]], U[F[:, 2]] - U[F[:, 0]]
        r = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]
        r = np.where(np.abs(r) < 1e-12, 1e-12, r)[:, None]
        T, B = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / r, (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / r
        ar = np.linalg.norm(fn, axis=1, keepdims=True)
        TT, BB = np.zeros_like(P), np.zeros_like(P)
        for k in range(3):
            np.add.at(TT, F[:, k], T / np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9) * ar)
            np.add.at(BB, F[:, k], B / np.maximum(np.linalg.norm(B, axis=1, keepdims=True), 1e-9) * ar)
        TT -= N * (TT * N).sum(1, keepdims=True)
        TT /= np.maximum(np.linalg.norm(TT, axis=1, keepdims=True), 1e-9)
        sg = np.where((np.cross(N, TT) * -BB).sum(1) >= 0, 1, -1)
        a = np.ones(len(P))
        if ao:
            FF = F
            PP = P
            if boden is not None:
                PP = np.concatenate([P, [[-9, boden, -9], [9, boden, -9], [9, boden, 9], [-9, boden, 9]]]); n = len(P)
                FF = np.concatenate([F, [[n, n + 2, n + 1], [n, n + 3, n + 2]]])
            t = BVHTree.FromPolygons([tuple(p) for p in PP], [tuple(map(int, f)) for f in FF])
            gi = (np.arange(40) + .5) / 40
            ph = np.arange(40) * 2.39996
            D = np.c_[np.sqrt(gi) * np.cos(ph), np.sqrt(gi) * np.sin(ph), np.sqrt(1 - gi)]
            for i in range(len(P)):
                n = Vector(N[i]); x = n.orthogonal().normalized(); y = n.cross(x); o = Vector(P[i]) + n * .012
                z = 0
                for dx, dy, dz in D:
                    h = t.ray_cast(o, x * dx + y * dy + n * dz, weit)
                    if h[0] is not None:
                        z += 1 - (h[3] / weit) ** 1.0 * .75
                a[i] = 1 - z / 40
        return P, N, np.c_[TT, sg], U, G, F, a


T = {}
OV = .28


def rh(d):
    return .8 + d * .2


# ================================================================ Wände (z = 0 Außenkante, Höhe WH)
def fach(art):
    t = Teil()
    ph = (rng.random(), rng.random())
    beule = lambda x, y: -.030 + .010 * math.sin(x * 5 + ph[0] * 6) * math.sin(y * 3 + ph[1] * 6)
    t.wand(-.5, .5, 0, WH, beule, 'putz', 6, 5, platz=1, phase=ph)
    b = .105
    for y, h in ((.07, .15), (WH * .50, .115), (WH - .07, .14)):
        t.balken((-.5, y, -.015), (.5, y, -.015), .11, h, 2, enden=False, krumm=.003)
    u, o = .13, WH * .50 - .05
    if art in (1, 3):
        t.balken((-.46, u, -.022), (.42, o, -.022), .085, b, 2, enden=False)
    if art in (2, 3):
        t.balken((.46, u, -.026), (-.42, o, -.026), .085, b, 2, enden=False)
    if art == 4:                                                               # kurze Kopfstreben oben
        for q in (1, -1):
            t.balken((q * .44, WH * .72, -.022), (q * .12, WH - .13, -.022), .08, b * .9, 2, enden=False)
    return t


for i in range(5):
    T['fach%d' % i] = lambda i=i: fach(i)


def pfosten(w=.15):
    t = Teil()
    t.balken((0, 0, -.012), (0, WH, -.012), w, .13, 2, up=(0, 0, 1), enden=False, krumm=.004)
    for y in (WH * .5 + .02, .07, WH - .07):                                    # Holznägel
        t.block((rng.uniform(-.02, .02), y, .058), (.024, .024, .02), 'balken', 2, fase=.004, sicht='xXyYZ')
    return t


T['pfosten'] = pfosten


def ecke():
    t = Teil()
    t.balken((-.075, 0, -.075), (-.075, WH, -.075), .20, .20, 2, up=(0, 0, 1), enden=False, krumm=.004)
    return t


T['eckpfosten'] = ecke


def mauer(feld, h=WH, uneben=.014, platz=0, nx=5, ny=4, k=1.0):
    def bau():
        t = Teil()
        ph = rng.random(4) * 6
        t.wand(-.5, .5, 0, h, lambda x, y: uneben * math.sin(x * TAU + ph[0]) * math.sin(y * 2.6 + ph[1]), feld, nx, ny, platz=platz, k=k)
        return t
    return bau


T['steinwand'] = mauer('bruch', platz=1)
T['quaderwand'] = mauer('quader', platz=1)
T['lehmwand'] = mauer('lehm', uneben=.022, platz=1)
T['ziegelwand'] = mauer('backstein')
T['bretterwand'] = mauer('bretter', uneben=0, platz=1, nx=1, ny=1)


def sockel():
    """Fundament, 1 hoch, Oberkante y = 0"""
    t = Teil()
    ph = rng.random(2) * 6
    t.wand(-.5, .5, -1, 0, lambda x, y: .045 + .014 * math.sin(x * TAU + ph[0]) * math.sin(y * 5 + ph[1]), 'bruch', 5, 4)
    t.fl(lambda u, v: (-.5 + u, .0, -.10 + .15 * v), 2, 1, 'bruch', (0, 1), (.4, .55))
    return t


T['sockel'] = sockel


def boden(feld):
    t = Teil()
    t.fl(lambda u, v: (-.5 + u, 0, -.5 + v), 3, 3, feld, platz=1)
    return t


T['lehmboden'] = lambda: boden('lehm')
T['bretterboden'] = lambda: boden('bretter')


def eckstein(h=WH, platz=1, feld='quader'):
    t = Teil()
    n = round(h / .28)
    for i in range(n):
        l, k = (.42, .26) if i % 2 else (.26, .42)
        t.block((.03 - l / 2, (i + .5) * h / n, .03 - k / 2), (l, h / n - .008, k), feld, platz, fase=.022, rauh=.006, sicht='xXzZyY')
    return t


T['eckstein'] = eckstein


def tuer_h():
    t = Teil()
    b, h = .84, 1.64
    for v0, v1, f in ((0, h * .5, 'tuer2'), (h * .5, h, 'tuer')):
        t.quad([(-b / 2, v1, -.02), (-b / 2, v0, -.02), (b / 2, v0, -.02), (b / 2, v1, -.02)], f)
    for q in (1, -1):
        t.balken((q * (b / 2 + .045), 0, .01), (q * (b / 2 + .045), h + .03, .01), .13, .14, 2, up=(0, 0, 1), enden=False)
    t.balken((-b / 2 - .16, h + .07, .015), (b / 2 + .16, h + .07, .015), .15, .15, 2)
    t.block((0, .02, .09), (b + .22, .07, .30), 'quader', fase=.02, rauh=.004)
    t.rohr([(.27 + .05 * math.sin(a), .80 - .05 * math.cos(a), .012) for a in np.linspace(0, TAU, 11)], .009, n=5)
    return t


T['tuer'] = tuer_h


def steinbogen(t, b, h, feld, platz, z=.03, w=.15, tief=.16, n=9):
    """Gewände aus einzelnen Steinen: b lichte Breite, h Kämpferhöhe"""
    for q in (1, -1):
        m = max(2, round(h / .30))
        for i in range(m):
            t.block((q * (b / 2 + w / 2 + (.02 if i % 2 else 0)), (i + .5) * h / m, z), (w + (.04 if i % 2 else 0), h / m - .008, tief), feld, platz, fase=.016, rauh=.004)
    for i in range(n):
        a = PI * (i + .5) / n
        r = b / 2 + w / 2
        t2 = Teil()
        t2.block((0, 0, 0), (w * (1.12 if i == n // 2 else 1), PI * (b / 2 + w / 2) / n - .006, tief * (1.2 if i == n // 2 else 1)), feld, platz, fase=.014, rauh=.003)
        c, s = math.cos(a), math.sin(a)
        t.merge(t2, [[c, -s, 0], [s, c, 0], [0, 0, 1]], (c * r, h + s * r, z))


def bogenblatt(t, b, h, z, felder, stoff=None, platz=0):
    """Türblatt mit Rundbogen; felder = [(feld, ur, v oben, v unten, y unten, y oben)]"""
    for feld, ur, y0, y1, v0, v1 in felder:
        n = 1 if y1 <= h else 8
        def f(u, v):
            y = y1 + (y0 - y1) * v
            x = (u - .5) * b
            if y > h:
                x = (u - .5) * 2 * math.sqrt(max(0, (b / 2) ** 2 - (y - h) ** 2))
            return (x, y, z)
        t.fl(f, 1 if n == 1 else 6, n, feld, ur, (v0, v1), stoff, platz)


def tuer_bogen():
    t = Teil()
    b, h = .86, 1.22
    top = h + b / 2
    bogenblatt(t, b, h, -.03, [('tuer2', (.0, 1), 0, top / 2, 0, 1), ('tuer', (0, 1), top / 2, top, 0, 1)])
    steinbogen(t, b, h, 'quader', 0)
    t.block((0, .02, .10), (b + .40, .07, .34), 'quader', fase=.02)
    t.rohr([(.27 + .05 * math.sin(a), .80 - .05 * math.cos(a), .008) for a in np.linspace(0, TAU, 11)], .009, n=5)
    return t


T['tuerbogen'] = tuer_bogen


def fenster(laden=True, stein=False):
    """Mitte im Ursprung, 0,46 x 0,62"""
    t = Teil()
    b, h = .46, .62
    t.quad([(-b / 2, h / 2, -.005), (-b / 2, -h / 2, -.005), (b / 2, -h / 2, -.005), (b / 2, h / 2, -.005)], 'fenster', (.028, .472), (.004, .996), GLAS)
    if stein:
        for q in (1, -1):
            t.block((q * (b / 2 + .05), 0, .02), (.11, h + .02, .12), 'quader', 0, fase=.016)
        t.block((0, h / 2 + .06, .025), (b + .30, .13, .14), 'quader', 0, fase=.018)
    else:
        for q in (1, -1):
            t.balken((q * (b / 2 + .025), -h / 2, .012), (q * (b / 2 + .025), h / 2, .012), .07, .09, 2, up=(0, 0, 1), enden=False, krumm=0)
        t.balken((-b / 2 - .09, h / 2 + .035, .018), (b / 2 + .09, h / 2 + .035, .018), .10, .08, 2, krumm=0)
    t.block((0, -h / 2 - .035, .055), (b + .20, .06, .19), 'quader' if stein else 'balken', 0 if stein else 2, fase=.014)
    if laden:
        for q in (1, -1):
            w = .27
            a = .22
            c, s = math.cos(a), math.sin(a)
            x0 = q * (b / 2 + .055)
            u = Teil()
            ur = (.53, .97) if q > 0 else (.97, .53)
            u.quad([(0, h / 2, .020), (0, -h / 2, .020), (w, -h / 2, .020), (w, h / 2, .020)], 'fenster', ur, (.03, .97), HOLZ, 1)
            u.quad([(w, h / 2, -.004), (w, -h / 2, -.004), (0, -h / 2, -.004), (0, h / 2, -.004)], 'fenster', ur, (.03, .97), HOLZ, 1)
            u.quad([(w, h / 2, .020), (w, -h / 2, .020), (w, -h / 2, -.004), (w, h / 2, -.004)], 'bretter', (.1, .14), (0, .6), HOLZ, 1)
            u.quad([(0, h / 2, -.004), (0, h / 2, .020), (w, h / 2, .020), (w, h / 2, -.004)], 'balken', (.1, .5), (.05, .09), HOLZ, 1)
            for y in (-.21, .21):
                u.rohr([(-.01, y, .026), (.16, y, .026)], .010, n=4)
            if q > 0:
                t.merge(u, [[c, 0, 0], [0, 1, 0], [s, 0, 1]], (x0, 0, .02))
            else:
                M = np.array([[-c, 0, 0], [0, 1, 0], [s, 0, 1]])
                k0 = len(t.F)
                t.merge(u, M, (x0, 0, .02))
                for k in range(k0, len(t.F)):
                    t.F[k] = t.F[k][:, [0, 2, 1]]
    return t


T['fenster'] = fenster
T['fensterstein'] = lambda: fenster(True, True)
T['fensterklein'] = lambda: fenster(False, False)
T['fensterklstein'] = lambda: fenster(False, True)


def kasten():
    t = Teil()
    for z in (.02, .15):
        t.balken((-.28, 0, z), (.28, 0, z), .022, .11, 2, krumm=0)
    for x in (-.27, .27):
        t.balken((x, 0, .02), (x, 0, .15), .022, .11, 2, krumm=0, enden=False)
    t.quad([(-.27, .035, .02), (-.27, .035, .15), (.27, .035, .15), (.27, .035, .02)], 'lehm', (0, .5), (0, .2), MATT)
    return t


T['blumenkasten'] = kasten


# ================================================================ Dach: Abschnitt 1 breit, First bei z = 0, y = 0 (Oberkante), fällt nach +z
def dach(d, feld, reihen, dick=.06, hub=.020):
    """Neigung wie im Spiel: halbe Tiefe d/2 + OV, über der Wand genau rh(d) tief"""
    t = Teil()
    Lz = d / 2 + OV; Ly = rh(d) * Lz / (d / 2)
    s = math.hypot(Lz, Ly)
    e, n = np.array([0, -Ly / s, Lz / s]), np.array([0, Lz / s, Ly / s])
    k = max(1, round(s * reihen))
    durch = lambda q: .016 * math.sin(PI * q)                                    # leichtes Durchhängen
    for i in range(k):
        a, b = i / k, (i + 1) / k
        r = (i + reihen * 100 - k) % reihen
        hh = hub * (1.5 if feld == 'stroh' else 1)
        f = lambda u, v: np.array([u - .5, 0, 0]) + e * s * (a + (b - a) * v) + n * (dick + hh * (v - .5) - durch(a + (b - a) * v))
        t.fl(f, 2, 1, feld, (0, 1), (r / reihen, (r + 1) / reihen), None, 1)
        if True:                                                               # Stirnkante jeder Reihe
            g = lambda u, v: f(u, 1) - n * hh * 1.3 * v * (1 if i < k - 1 else 0) - n * (dick * .95 * v if i == k - 1 else 0)
            t.fl(g, 2, 1, feld, (0, 1), ((r + .7) / reihen, (r + 1) / reihen), None, 1)
    if feld == 'ziegel' and FEIN:                                                    # Traufe: einzelne runde Ziegelenden
        for j in range(8):
            m = np.array([-.5 + (j + .5) / 8 + (0 if (k % 2) else 1 / 16), 0, 0]) + e * (s - .02) + n * (dick + hub * .55)
            if j == 7 and not k % 2:
                continue
            P, U = [m - e * .03], [(.5, .5)]
            for q in range(7):
                w = PI * q / 6
                P.append(m + np.array([math.cos(w) * .058, 0, 0]) + e * math.sin(w) * .058); U.append((.5 + math.cos(w) * .4, .5 + math.sin(w) * .4))
            U = np.array(U)
            for off, dr in ((0, 1), (-.016, -1)):
                t.add([p + n * off for p in P], uvc('ziegel', (j + U[:, 0]) / 8, (3 + U[:, 1]) / 8), [(0, q, q + 1) if dr < 0 else (0, q + 1, q) for q in range(1, 7)], DACH, 1, [n * dr] * 8)
    # Unterseite: Schalbretter und Sparrenköpfe
    u = lambda x, q, y: np.array([x, 0, 0]) + e * s * q + n * y
    z0 = max(0, 1 - (OV + .25) / Lz)
    t.quad([u(.5, z0, 0), u(.5, 1, 0), u(-.5, 1, 0), u(-.5, z0, 0)], 'bretter', (0, 1), (0, .55), None, 2)
    for x in (-.25, .25):
        t.balken(u(x, z0, -.045), u(x, .985, -.045), .075, .09, 2, up=n, krumm=0)
    t.balken(u(-.5, .992, -.0), u(.5, .992, -.0), .10, .022, 2, up=e, enden=False, krumm=0)
    return t


for d_ in (2, 3, 4, 5):
    T['ziegeldach%d' % d_] = lambda d=d_: dach(d, 'ziegel', 8)
    T['schindeldach%d' % d_] = lambda d=d_: dach(d, 'schindel', 7, hub=.026)
    T['strohdach%d' % d_] = lambda d=d_: dach(d, 'stroh', 3, dick=.13, hub=.045)


def first(feld='ziegel'):
    t = Teil()
    if feld == 'ziegel':
        for i in range(3):
            x0 = -.5 + i / 3
            f = lambda u, v: (x0 + (1 / 3 + .025) * v, .055 - .04 + (.085 + .014 * v) * math.sin(PI * u) + .012 * v, -(.115 + .012 * v) * math.cos(PI * u))
            t.fl(f, 8, 1, 'lehm', (0, 1), (i / 3, i / 3 + .3), DACH, 1)
            g = lambda u, v: (x0 + 1 / 3 + .025, .055 - .04 + (.099 - .02 * v) * math.sin(PI * u) + .012, -(.127 - .02 * v) * math.cos(PI * u))
            t.fl(g, 8, 1, 'lehm', (0, 1), (0, .05), DACH, 1)
    elif feld == 'stroh':
        f = lambda u, v: (-.5 + v, .03 + .16 * math.sin(PI * u) - .06, -.26 * math.cos(PI * u))
        t.fl(f, 8, 2, 'stroh', (0, 1), (.05, .30), None, 1)
        for x in (-.4, -.15, .1, .35):
            t.balken((x, .05, -.24), (x + .12, .125, .0), .022, .022, 2, krumm=0)
            t.balken((x + .12, .125, .0), (x, .05, .24), .022, .022, 2, krumm=0)
    else:
        for q in (1, -1):
            t.fl(lambda u, v: (-.5 + (u if q > 0 else 1 - u), .070 - .12 * v, q * .145 * v), 1, 1, 'bretter', (0, .2), (0, .9), DACH, 1)
            t.fl(lambda u, v: (-.5 + (u if q > 0 else 1 - u), -.05 - .02 * v, q * .145), 1, 1, 'bretter', (0, .03), (0, .9), DACH, 1)
    return t


T['firstziegel'] = first
T['firstschindel'] = lambda: first('schindel')
T['firststroh'] = lambda: first('stroh')


def giebel(d, fachw=True):
    """Dreieck unter dem Dach, Unterkante y = -rh, Spitze y = 0; Fläche nach +z, x = -d/2..d/2"""
    t = Teil()
    h = rh(d)
    f = lambda x: h * (1 - abs(x) / (d / 2))
    n = d * 2
    feld = 'putz' if fachw is True else fachw
    for i in range(n):
        xa, xb = -d / 2 + i / 2, -d / 2 + (i + 1) / 2
        ph = (xa % 1)
        ys = 4
        g = lambda u, v: (xa + .5 * u, -h + f(xa + .5 * u) * (1 - v), -.03 if fachw is True else 0)
        U = lambda x, y: (ph + (x - xa), 1 - (y + h) % 1.0001)
        u, v = np.meshgrid(np.linspace(0, 1, 3), np.linspace(0, 1, 6))
        P = np.array([[g(a, b) for a, b in zip(q, w)] for q, w in zip(u, v)])
        uu = uvc(feld, np.clip(ph + u * .5, 0, 1), np.clip(1 - (P[..., 1] + h) / max(1, h), 0, 1))
        F = []
        for j in range(5):
            for i2 in range(2):
                a = j * 3 + i2
                F += [(a, a + 3, a + 4), (a, a + 4, a + 1)]
        t.add(P, uu, F, STOFF[feld], 1)
    if fachw is True:
        z = -.018
        t.balken((-d / 2, -h + .05, z), (d / 2, -h + .05, z), .10, .13, 2, enden=False, krumm=.003)
        t.balken((0, -h + .1, z), (0, -.12, z), .12, .10, 2, up=(0, 0, 1), enden=False)
        y = -h * .48
        w = d / 2 * .48 - .06
        t.balken((-w - .05, y, z), (w + .05, y, z), .09, .11, 2, enden=False)
        for q in (1, -1):
            t.balken((q * d * .30, -h + .1, z), (q * .05, y - .04, z), .08, .10, 2, enden=False)
            if d > 3:
                t.balken((q * d * .27, -h + .1, z), (q * d * .27, -h + f(d * .27) - .1, z), .09, .10, 2, up=(0, 0, 1), enden=False)
    elif fachw == 'bretter':
        t.balken((-d / 2, -h + .05, 0), (d / 2, -h + .05, 0), .09, .13, 2, enden=False, krumm=.003)
    return t


for d_ in (2, 3, 4, 5):
    T['giebelfach%d' % d_] = lambda d=d_: giebel(d)
    T['giebelstein%d' % d_] = lambda d=d_: giebel(d, 'bruch')
    T['giebelholz%d' % d_] = lambda d=d_: giebel(d, 'bretter')


def ortgang(d, dick=.06):
    """Windbretter am Dachrand, Ebene z = 0, nach +z; x = Tiefe"""
    t = Teil()
    Lz = d / 2 + OV; Ly = rh(d) * Lz / (d / 2)
    s = math.hypot(Lz, Ly)
    for q in (1, -1):
        e, n = Vector((q * Lz / s, -Ly / s, 0)), Vector((q * Ly / s, Lz / s, 0))
        a = e * -.10 + n * (dick - .055)
        b = e * (s + .03) + n * (dick - .055)
        t.balken(a, b, .05, .19, 2, up=n, krumm=0, seg=4)
        t.balken(a + n * .105, b + n * .105, .09, .03, 2, up=n, krumm=0, seg=4)
    return t


for d_ in (2, 3, 4, 5):
    T['ortgang%d' % d_] = lambda d=d_: ortgang(d)
    T['ortgangstroh%d' % d_] = lambda d=d_: ortgang(d, .10)


def schnee(d):
    """Schneedecke auf dem Dach: lässt unten einen Streifen frei, wulstige Kante"""
    t = Teil()
    Lz = d / 2 + OV; Ly = rh(d) * Lz / (d / 2)
    s = math.hypot(Lz, Ly)
    e, n = np.array([0, -Ly / s, Lz / s]), np.array([0, Lz / s, Ly / s])
    def f(u, v):
        ra = .985 - .05 * (math.sin(u * TAU) + .5 * math.sin(u * TAU * 2 + 1)) * .5 - .03
        q = v * ra
        dick = .085 + .02 * math.sin(u * TAU + 4 * v) * math.sin(PI * v)
        h = dick * min(1, math.sqrt(max(0, (1 - v) / .10)))
        return np.array([u - .5, 0, 0]) + e * s * q + n * (.055 + h)
    vs = lambda v: 1 - (1 - v) ** 2
    t.fl(lambda u, v: f(u, vs(v)), 6, 9, 'putz', (0, 1), (0, 1), MATT, 1)
    return t


for d_ in (2, 3, 4, 5):
    T['schnee%d' % d_] = lambda d=d_: schnee(d)


# ================================================================ Anbauten
def schornstein():
    t = Teil()
    for a in range(4):
        u = Teil()
        u.wand(-.22, .22, -.9, .72, .22, 'bruch' if 1 else 'backstein', 2, 3, phase=(a * .3 + .25, 0))
        c, s = math.cos(a * PI / 2), math.sin(a * PI / 2)
        t.merge(u, [[c, 0, s], [0, 1, 0], [-s, 0, c]])
    t.block((0, .76, 0), (.56, .09, .56), 'quader', fase=.02, rauh=.004)
    t.block((0, .84, 0), (.46, .08, .46), 'quader', fase=.02, rauh=.004)
    t.dreh([(.105, .03), (.12, 1.0 - .84), (.12, 0)][::-1][0:0] or [(.075, .28), (.105, .28), (.125, 0)], 'lehm', 10, stoff=MATT, platz=2, c=(0, .87, 0), wdh=1)
    t.dreh([(.075, -.1), (.075, .28)], 'misc', 8, c=(0, .87, 0), wdh=1, stoff=MATT)
    return t


T['schornstein'] = schornstein


def laterne_w():
    """Wandlaterne: Arm und Gehäuse, Wand bei z = 0, Aufhängung y = 0"""
    t = Teil()
    t.rohr([(0, -.10, .01), (0, .06, .01)], .018, n=5)
    t.rohr([(0, .03, 0), (0, .05, .10), (0, .02, .20)], .010, n=5)
    t.rohr([(0, -.08, .01), (0, -.02, .10), (0, .035, .13)], .007, n=4)
    gehaeuse(t, (0, -.14, .20))
    return t


def gehaeuse(t, c, g=1.):
    x, y, z = c
    w, h = .055 * g, .085 * g
    for a in range(4):
        q = a * PI / 2 + PI / 4
        t.rohr([(x + math.sin(q) * w * 1.42, y - h, z + math.cos(q) * w * 1.42), (x + math.sin(q) * w * 1.42, y + h, z + math.cos(q) * w * 1.42)], .007 * g, n=4)
    t.dreh([(w * 1.28, h), (w * 1.28, -h)], 'putz', 4, c=c, wdh=1, stoff=LICHT)
    t.dreh([(.004, h + .075 * g), (w * 1.0, h + .035 * g), (w * 1.75, h)], 'misc', 8, c=c, wdh=1, stoff=METALL, kv=9)
    t.dreh([(w * 1.6, -h), (w * 1.6, -h - .018 * g), (0, -h - .018 * g)], 'misc', 8, c=c, wdh=1, stoff=METALL, kv=9)
    t.rohr([(x + math.sin(a) * .018 * g, y + h + .092 * g - math.cos(a) * .018 * g, z) for a in np.linspace(0, TAU, 7)], .004 * g, n=4)


T['wandlaterne'] = laterne_w


def schild():
    """Aushängeschild, ragt nach +z aus der Wand"""
    t = Teil()
    t.rohr([(0, 0, 0), (0, .0, .56)], .013, n=5)
    t.rohr([(0, -.24, .01), (0, -.20, .10), (0, -.03, .24)], .009, n=5)
    t.rohr([(0, .0 + .035 * math.sin(a), .56 - .035 + .035 * math.cos(a)) for a in np.linspace(PI / 2 * -1, PI, 8)], .008, n=4)
    for z in (.16, .46):
        t.rohr([(0, 0, z), (0, -.10, z)], .005, n=4)
    P = [(z, y) for z, y in ((.10, -.10), (.52, -.10), (.52, -.38), (.31, -.48), (.10, -.38))]
    for q in (1, -1):
        U = uvc('bretter', [.1 + (z - .1) * 1.6 for z, y in P], [.1 - (y + .1) * 1.6 for z, y in P])
        t.add([(q * .016, y, z) for z, y in P], U, [(0, 1, 2), (0, 2, 3), (0, 3, 4)], HOLZ, 1, [(q, 0, 0)] * 5)
    for a, b in zip(P, P[1:] + P[:1]):
        t.balken((0, a[1], a[0]), (0, b[1], b[0]), .050, .030, 2, krumm=0, up=(0, 0, 1) if a[0] == b[0] else (0, 1, 0))
    return t


T['schild'] = schild


def stufe():
    """Blockstufe 1,1 breit, Oberkante y = 0"""
    t = Teil()
    x = -.55
    for w in (.40, .34, .36):
        t.block((x + w / 2, -.21, 0), (w - .008, .42, .32), 'lehm', 1, STEIN, fase=.022, rauh=.005, sicht='xXYZ')
        x += w
    return t


T['stufe'] = stufe


def vordach():
    """Vordach 1,6 breit, 0,8 tief; y = 0 Türschwelle"""
    t = Teil()
    for q in (1, -1):
        t.balken((q * .66, 0, .66), (q * .66, 1.98, .66), .11, .11, 2, up=(0, 0, 1), enden=False)
        t.balken((q * .66, 2.02, 0), (q * .66, 2.02, .80), .09, .11, 2)
        t.balken((q * .66, 1.60, .64), (q * .66, 1.99, .28), .07, .08, 2, enden=False)
        t.block((q * .66, .03, .66), (.20, .14, .20), 'quader', fase=.02)
    t.balken((-.86, 2.10, .66), (.86, 2.10, .66), .10, .11, 2)
    a, b = np.array([0, 2.52, -.04]), np.array([0, 2.10, .86])
    e = (b - a)
    n = np.array([0, .9, .42]) / math.hypot(.9, .42)
    for i in range(7):
        for x0, w in ((-.85, .85), (0, .85)):
            f = lambda u, v: np.array([x0 + w * u, 0, 0]) + a + e * (i + v) / 7 + n * (.05 + .022 * v)
            t.fl(f, 1, 1, 'schindel', (.1, .95), (i / 7, (i + 1) / 7), None, 1)
    t.quad([a + (.85, 0, 0), b + (.85, 0, 0), b - (.85, 0, 0), a - (.85, 0, 0)], 'bretter', (0, 1), (0, .8), None, 2)
    for q in (1, -1):
        t.balken(a + (q * .85, .03, 0), b + (q * .85, .03, 0), .04, .12, 2, krumm=0)
    t.balken(b + (-.86, .02, 0), b + (.86, .02, 0), .03, .09, 2, krumm=0)
    return t


T['vordach'] = vordach


def gaube():
    """Dachgaube: Vorderseite z = 0, 0,9 breit; Höhe y 0 bis 0,62, First bei 1,0"""
    t = Teil()
    b, h, g = .42, .60, .36
    t.quad([(-b, h, 0), (-b, 0, 0), (b, 0, 0), (b, h, 0)], 'putz', (.1, .94), (.1, .7), None, 1)
    t.add([(-b, h, 0), (b, h, 0), (0, h + g, 0)], uvc('putz', [.1, .94, .5], [.5, .5, .1]), [(0, 1, 2)], MATT, 1)
    for q in (1, -1):
        P = [(q * b, h, -1.1), (q * b, 0, -1.1), (q * b, 0, 0), (q * b, h, 0)]
        t.quad(P if q < 0 else P[::-1], 'putz', (0, 1), (.1, .7), None, 1) if q < 0 else t.quad([(b, h, 0), (b, 0, 0), (b, 0, -1.1), (b, h, -1.1)], 'putz', (0, 1), (.1, .7), None, 1)
        t.balken((q * b, 0, -.01), (q * b, h, -.01), .10, .09, 2, up=(0, 0, 1), enden=False)
        s = math.hypot(b + .10, g * 1.24)
        e, n = np.array([q * (b + .10), -g * 1.24, 0]) / s, np.array([q * g * 1.24, b + .10, 0]) / s
        for i in range(5):
            f = lambda u, v: np.array([0, h + g + .02, .12 - 1.25 * (u if q > 0 else 1 - u)]) + e * s * (i + v) / 5 + n * (.045 + .018 * v)
            t.fl(f, 1, 1, 'ziegel', (0, 1), (i / 8, (i + 1) / 8), None, 3)
        a = Vector((0, h + g + .02, .12)); e, n = Vector(e), Vector(n)
        t.balken(a, a + e * (s + .02), .04, .11, 2, up=n, krumm=0)
        t.balken(a + e * s + n * .02, a + e * s + n * .02 + Vector((0, 0, -1.2)), .03, .06, 2, krumm=0)
    t.balken((-b, .02, -.01), (b, .02, -.01), .10, .09, 2, enden=False)
    t.balken((-b, h, -.01), (b, h, -.01), .09, .08, 2, enden=False)
    t.balken((0, h + g + .075, .13), (0, h + g + .075, -1.1), .11, .06, 3, krumm=0, stoff=DACH)
    t.merge(fenster(False), np.eye(3) * .72, (0, h * .5, .022))
    return t


T['gaube'] = gaube


def gaubenschnee():
    """Schneehaube auf der Gaube: eine dicke Decke über beide Seiten, vorn und an den Traufen rund"""
    t = Teil()
    b, g, y0 = .56, .36 * 1.24, .99
    def f(u, v):
        w = 1 - 2 * v                                            # quer: 1 rechts, -1 links
        w = math.copysign(1 - (1 - abs(w)) ** 1.5, w)
        z = .19 - 1.30 * u ** 1.4
        rand = max(0, 1 - abs(w) ** 7) ** .5 * max(0, 1 - max(0, 1 - u / .16) ** 2.5) ** .5
        dick = (.105 + .018 * math.sin(z * 7 + 2 * w) + .012 * math.sin(w * 9 + z * 4)) * rand
        return np.array([w * b * (1.04 + .02 * math.sin(z * 11)), y0 + .035 - g * math.sqrt(w * w * .985 + .015 * (1 - abs(w))) + dick * 1.15 - .03 * (1 - rand) + .07 * math.exp(-(w / .24) ** 2) * rand, z])
    t.fl(f, 7, 12, 'putz', (0, 1), (0, 1), MATT, 1)
    return t


T['gaubenschnee'] = gaubenschnee


def erker():
    """Erker 1 breit, 0,4 tief, y = 0 Mitte"""
    t = Teil()
    b, h, z = .46, .56, .36
    for q, (p, r) in enumerate((((-b, 0), (-b + .16, z)), ((-b + .16, z), (b - .16, z)), ((b - .16, z), (b, 0)))):
        L = math.dist(p, r)
        t.quad([(p[0], h, p[1]), (p[0], -h, p[1]), (r[0], -h, r[1]), (r[0], h, r[1])], 'putz', (.1, .1 + L), (0, 1), None, 1)
    for x, zz in ((-b, .02), (-b + .16, z), (b - .16, z), (b, .02)):
        t.balken((x, -h, zz), (x, h, zz), .09, .09, 2, up=(0, 0, 1), enden=False)
    for y in (-h, h, -h * .42):
        t.balken((-b + .16, y, z), (b - .16, y, z), .09, .09, 2, enden=False)
        for q in (1, -1):
            t.balken((q * b, y, 0), (q * (b - .16), y, z), .08, .09, 2, enden=False)
    t.merge(fenster(False), np.diag([.86, .86, 1]), (0, .12, z))
    for q in (1, -1):                                                          # Kragbalken
        t.balken((q * (b - .14), -h - .30, .02), (q * (b - .14), -h - .04, .32), .09, .10, 2)
    t.quad([(-b, -h - .04, 0), (b, -h - .04, 0), (b - .16, -h - .04, z), (-b + .16, -h - .04, z)][::1], 'bretter', (0, 1), (0, .4), None, 2)
    for i in range(4):
        for (p, r) in (((-b - .06, 0), (-b + .10, z + .10)), ((-b + .10, z + .10), (b - .10, z + .10)), ((b - .10, z + .10), (b + .06, 0))):
            f = lambda u, v: (lambda k: ((p[0] + (r[0] - p[0]) * u) * k, h + .36 - (i + v) * .085 + .012 * v, (p[1] + (r[1] - p[1]) * u) * k + .012 * v))(.25 + .75 * (i + v) / 4)
            t.fl(f, 1, 1, 'schindel', (.1, .1 + min(.85, math.dist(p, r))), (i / 7, (i + 1) / 7), None, 3)
    return t


T['erker'] = erker


def balkon():
    """Brüstung mit Boden, 1 breit, 0,55 tief, Boden y = 0"""
    t = Teil()
    t.block((0, -.03, .27), (1, .06, .54), 'bretter', 2, fase=.01)
    for x in (-.35, .35):
        t.balken((x, -.11, 0), (x, -.11, .54), .09, .10, 2)
    t.balken((-.5, .50, .50), (.5, .50, .50), .10, .07, 2, enden=False, krumm=0)
    t.balken((-.5, .10, .50), (.5, .10, .50), .07, .05, 2, enden=False, krumm=0)
    for i in range(6):
        x = -.5 + (i + .5) / 6
        t.dreh([(.018, .48), (.030, .40), (.018, .33), (.034, .22), (.018, .12)], 'bretter', 6, c=(x, 0, .50), wdh=1, platz=2, stoff=HOLZ, kv=3)
    return t


T['balkon'] = balkon


def balkonseite():
    t = Teil()
    t.balken((0, .50, 0), (0, .50, .52), .10, .07, 2, krumm=0)
    t.balken((0, .10, 0), (0, .10, .52), .07, .05, 2, krumm=0)
    t.balken((0, -.05, .50), (0, .60, .50), .09, .09, 2, up=(0, 0, 1))
    for z in (.13, .30):
        t.dreh([(.018, .48), (.030, .40), (.018, .33), (.034, .22), (.018, .12)], 'bretter', 6, c=(0, 0, z), wdh=1, platz=2, stoff=HOLZ, kv=3)
    return t


T['balkonseite'] = balkonseite


# ================================================================ Saharim
def sah_tuer():
    t = Teil()
    b, h = .80, 1.16
    top = h + b / 2
    bogenblatt(t, b, h, -.05, [('orient', (.53, .97), 0, top / 2, 0, 1), ('orient', (.53, .97), top / 2, top, 0, 1)])
    n = 12
    # geputztes Gewände, außen ein Fliesenrahmen
    for r0, r1, z, feld, platz, st in ((b / 2, b / 2 + .07, .045, 'lehm', 1, MATT), (b / 2 + .07, b / 2 + .19, .03, 'fliesen', 2, GLASUR)):
        for q in (1, -1):
            x0, x1 = (r0, r1) if q > 0 else (-r1, -r0)
            for y0, y1 in ((0, .58), (.58, h)):
                t.quad([(x0, y1, z), (x0, y0, z), (x1, y0, z), (x1, y1, z)], feld, (0, .25), (0, 1) if y1 - y0 > .57 else (0, 1), st, platz)
        for i in range(n):
            a, c = PI - PI * i / n, PI - PI * (i + 1) / n
            t.quad([(math.cos(a) * r1, h + math.sin(a) * r1, z), (math.cos(a) * r0, h + math.sin(a) * r0, z), (math.cos(c) * r0, h + math.sin(c) * r0, z), (math.cos(c) * r1, h + math.sin(c) * r1, z)], feld, (i % 4 / 4, i % 4 / 4 + .25), (0, .25), st, platz)
    r = b / 2
    L = [(-r, 0)] + [(-r, h)] + [(math.cos(a) * r, h + math.sin(a) * r) for a in np.linspace(PI, 0, 13)[1:-1]] + [(r, h), (r, 0)]
    for a, c in zip(L, L[1:]):                                                 # Leibung
        t.quad([(a[0], a[1], .045), (a[0], a[1], -.05), (c[0], c[1], -.05), (c[0], c[1], .045)], 'lehm', (.2, .3), (.2, .6), MATT, 1)
    R1 = b / 2 + .19
    L = [(-R1, 0), (-R1, h)] + [(math.cos(a) * R1, h + math.sin(a) * R1) for a in np.linspace(PI, 0, 13)[1:-1]] + [(R1, h), (R1, 0)]
    for a, c in zip(L, L[1:]):
        t.quad([(a[0], a[1], -.02), (a[0], a[1], .03), (c[0], c[1], .03), (c[0], c[1], -.02)], 'lehm', (.2, .3), (.2, .6), MATT, 1)
    t.block((0, .01, .10), (b + .36, .06, .30), 'quader', 1, fase=.02)
    return t


T['bogentuer'] = sah_tuer


def sah_fenster():
    """Gitterfenster mit Kielbogen und Fliesenrand, Mitte im Ursprung"""
    t = Teil()
    b, h = .40, .62
    t.quad([(-b / 2, h / 2, -.01), (-b / 2, -h / 2, -.01), (b / 2, -h / 2, -.01), (b / 2, h / 2, -.01)], 'orient', (.03, .47), (0, 1))
    for x, y, w, g in ((-b / 2 - .04, 0, .08, h + .16), (b / 2 + .04, 0, .08, h + .16)):
        t.block((x, y, .015), (w, g, .08), 'fliesen', 2, fase=.008, k=1)
    for y in (h / 2 + .04, -h / 2 - .04):
        t.block((0, y, .015), (b, .08, .08), 'fliesen', 2, fase=.008)
    t.block((0, -h / 2 - .10, .05), (b + .26, .05, .16), 'lehm', 1, fase=.015)
    return t


T['gitterfenster'] = sah_fenster


def brust():
    """Brüstung auf dem Flachdach, 1 breit, y = 0 Dachkante, abgerundet"""
    t = Teil()
    p = [(.025, -.06), (.03, .0), (.02, .24), (0, .29), (-.05, .31), (-.10, .29), (-.12, .24), (-.12, 0)]
    for (a, b), (c, d) in zip(p, p[1:]):
        t.fl(lambda u, v: (-.5 + (1 - u), a if 0 else (b + (d - b) * v), a + (c - a) * v), 4, 1, 'lehm', (0, 1), (.2 + abs(b) * .5, .2 + abs(d) * .5 + .02), MATT, 1)
    return t


T['brustwehr'] = brust


def zinne():
    t = Teil()
    b = [(-.13, 0), (-.13, .12), (-.085, .12), (-.085, .20), (-.04, .20), (-.04, .28), (.04, .28), (.04, .20), (.085, .20), (.085, .12), (.13, .12), (.13, 0)]
    for y0, y1, w in ((0, .12, .26), (.12, .20, .17), (.20, .28, .08)):
        t.block((0, (y0 + y1) / 2, -.05), (w, y1 - y0 + .01, .13), 'lehm', 1, fase=.018, sicht='xXYzZ')
    return t


T['zinne'] = zinne


def sparren():
    """Reihe Dachbalken, die aus der Lehmwand ragen, 1 breit"""
    t = Teil()
    for x in (-.25, .25):
        t.balken((x + rng.uniform(-.02, .02), 0, -.02), (x, -.01, .24 + rng.uniform(-.02, .03)), .085, .085, 2, fase=.29)
    return t


T['sparren'] = sparren


def kuppel():
    """Kuppel Radius 1 mit Fliesenband und Goldspitze; y = 0 Dach"""
    t = Teil()
    t.dreh([(.96, .26), (.96, 0)], 'fliesen', 24, stoff=GLASUR, platz=2, wdh=12, kv=.25 * 4 / 4)
    t.dreh([(1.0, .32), (1.02, .29), (1.0, .26), (.96, .26)], 'lehm', 24, stoff=MATT, platz=1, wdh=4)
    P = []
    for i in range(15):
        a = i / 14 * PI / 2
        r = math.cos(a) ** .82
        P.append((r * 1.0, .32 + math.sin(a) * 1.02 + .16 * (i / 14) ** 5))
    P = P[::-1]
    n = 48                                                                     # Rippen
    l = np.array(P)
    def f(u, v):
        j = v * (len(P) - 1); i = min(int(j), len(P) - 2); r, y = l[i] + (l[i + 1] - l[i]) * (j - i)
        a = u * TAU
        rr = r * (1 + .022 * abs(math.sin(a * 12)) * min(1, r * 1.6))
        return (math.sin(a) * rr, y, math.cos(a) * rr)
    for q in range(8):
        for w in range(2):
            t.fl(lambda u, v: f((q + u) / 8, (w + v) / 2), 9, 7, 'lehm', (0, 1), (0, 1), GLASUR, 3)
    y = P[0][1] - .03
    t.dreh([(.012, .62), (.02, .50), (.075, .42), (.02, .34), (.02, .28), (.12, .16), (.05, .04), (.10, 0), (.16, -.06)], 'misc', 10, c=(0, y, 0), wdh=1, stoff=METALL, kv=9)
    # Halbmond
    t.rohr([(.075 * math.sin(a), y + .72 - .075 * math.cos(a), 0) for a in np.linspace(-2.4, 2.4, 13)], [.003 + .013 * math.cos(a / 2.4 * PI / 2) for a in np.linspace(-2.4, 2.4, 13)], (1, 0), 6)
    return t


T['kuppel'] = kuppel


def markise():
    """Sonnensegel 1 breit, 0,7 tief, an der Wand y = 0, fällt 0,4; gewellt"""
    t = Teil()
    f = lambda u, v: (-.5 + u, -.40 * v - .05 * math.sin(PI * v) - .012 * math.sin(u * TAU * 2) * v, .72 * v)
    t.fl(f, 8, 4, 'misc', (.02, .48), (.52, .98), MATT, 1)
    g = lambda u, v: (-.5 + u, -.40 - .012 * math.sin(u * TAU * 2) - (.07 + .05 * abs(math.sin(u * PI * 4))) * v, .72 + .01 * v)
    t.fl(g, 16, 1, 'misc', (.02, .48), (.70, .80), MATT, 2)
    return t


T['markise'] = markise


def saeule():
    """Säule 2,6 hoch mit Fuß und Kapitell"""
    t = Teil()
    t.block((0, .07, 0), (.44, .14, .44), 'quader', 1, fase=.02)
    t.dreh([(.21, 2.42), (.17, 2.32), (.135, 2.24), (.125, 2.20), (.14, 1.2), (.15, .30), (.19, .24), (.20, .18), (.19, .14)], 'lehm', 14, platz=1, stoff=MATT, wdh=1)
    t.block((0, 2.50, 0), (.46, .16, .46), 'quader', 1, fase=.02)
    return t


T['saeule'] = saeule


# ================================================================ Dorfplatz und Hof
def zaunpfahl():
    t = Teil()
    t.balken((0, -.35, 0), (.01, .92, .008), .12, .12, 2, fase=.29, up=(0, 0, 1), spitz=.12)
    t.dreh([(0, .985), (.05, .93), (.052, .90)], 'misc', 7, wdh=1, stoff=HOLZ, platz=2, kv=9)
    return t


def zaunriegel():
    """zwei Stangen von x = 0 bis 1 (Höhe folgt über die Scherung)"""
    t = Teil()
    for y in (.38, .72):
        t.balken((-.04, y + rng.uniform(-.02, .02), .05), (1.04, y + rng.uniform(-.02, .02), .05), .055, .085, 2, fase=.27, krumm=.014, seg=4)
    return t


T['zaunpfahl'] = zaunpfahl
T['zaunriegel'] = zaunriegel


def latten():
    """Gartenzaun, x = 0 bis 1, 0,6 hoch"""
    t = Teil()
    for y in (.16, .42):
        t.balken((0, y, 0), (1, y, 0), .03, .055, 2, krumm=.003, enden=False)
    for i in range(7):
        x = (i + .5) / 7
        h = .56 + rng.uniform(-.03, .03)
        w = .075
        z = .028
        P = [(x - w / 2, h, z), (x, h + .06, z), (x + w / 2, h, z), (x + w / 2, -.08, z), (x - w / 2, -.08, z)]
        U = uvc('bretter', [.02, .1, .18, .18, .02], [.06, 0, .06, .7, .7])
        t.add(P, U, [(0, 3, 2), (0, 2, 1), (0, 4, 3)], HOLZ, 1, [(0, 0, 1)] * 5)
        t.add([(a, b, z - .022) for a, b, _ in P], U, [(0, 2, 3), (0, 1, 2), (0, 3, 4)], HOLZ, 1, [(0, 0, -1)] * 5)
        for a, b in ((4, 0), (0, 1), (1, 2), (2, 3)):
            A, B = P[a], P[b]
            t.quad([(B[0], B[1], z - .022), (A[0], A[1], z - .022), A, B], 'bretter', (.05, .08), (0, .6), HOLZ, 1)
    return t


T['lattenzaun'] = latten


def brunnen():
    t = Teil()
    n = 11
    for r in range(3):
        for i in range(n):
            a = (i + r * .5) / n * TAU
            h = .20
            t.block((math.sin(a) * .47, -.02 + r * h, math.cos(a) * .47), (.262 + rng.uniform(-.01, .0), h - .008, .20), 'bruch', fase=.026, rauh=.008, yaw=a, sicht='xXYZz' if r == 2 else 'xXZz')
    for i in range(9):
        a = (i + .3) / 9 * TAU
        t.block((math.sin(a) * .46, .525, math.cos(a) * .46), (.335, .08, .28), 'quader', fase=.022, rauh=.005, yaw=a)
    wasser(t, .36, .30)
    t.dreh([(.36, .50), (.36, .05)], 'bruch', 12, wdh=2)
    t.F[-1] = t.F[-1][:, [0, 2, 1]]; t.F[-2] = t.F[-2][:, [0, 2, 1]]
    for q in (1, -1):
        t.balken((q * .47, .40, 0), (q * .47, 1.52, 0), .11, .11, 2, up=(0, 0, 1))
        for z in (1, -1):
            t.balken((q * .47, 1.25, 0), (q * .47, 1.48, z * .30), .06, .07, 2, enden=False)
        t.balken((q * .47, 1.50, -.46), (q * .47, 1.50, .46), .08, .08, 2)
    t.balken((-.62, 1.16, 0), (.60, 1.16, 0), .13, .13, 2, fase=.29, krumm=0)
    t.rohr([(.60, 1.16, 0), (.68, 1.16, 0), (.68, 1.0, .10), (.80, 1.0, .10)], .014, n=5)
    for i in range(6):                                                          # Seil
        t.dreh([(.075, .02), (.085, 0), (.075, -.02)], 'stroh', 8, wdh=1, kv=4)
        P = t.P[-1], t.P[-2]
        for j in (1, 2):
            p = t.P[-j]; x = p[:, 1].copy(); y = p[:, 0].copy(); p[:, 0] = x - .10 + i * .038; p[:, 1] = y + 1.16
    t.rohr([(.10, 1.10, .07), (.10, .86, .07)], .010, (0, 1), 5, 0, MATT)
    c = (.10, .60, .07)
    t.dreh([(.105, .20), (.115, .20), (.085, 0), (0, 0)], 'bretter', 10, c=c, wdh=2, platz=2, stoff=HOLZ)
    wasser(t, .093, .15, 10, c)
    for y in (.05, .15):
        t.dreh([(.112 - (.2 - y) * .13 + .004, y + .012), (.112 - (.2 - y) * .13 + .004, y - .012)], 'misc', 10, c=c, wdh=1, stoff=METALL, kv=9)
    t.rohr([(c[0] + .11 * math.cos(a), c[1] + .20 + .11 * math.sin(a), c[2]) for a in np.linspace(0, PI, 7)], .006, n=4)
    # Dächlein
    h, l = .42, .56
    s = math.hypot(h, l)
    for q in (1, -1):
        e, n_ = np.array([0, -h, q * l]) / s, np.array([0, l, q * h]) / s
        for i in range(5):
            f = lambda u, v: np.array([(-.72 + 1.44 * u) * q, 1.94, 0]) + e * s * (i + v) / 5 + n_ * (.04 + .022 * v)
            t.fl(f, 2, 1, 'schindel', (0, 1), (i / 7, (i + 1) / 7), None, 1)
        a = np.array([0, 1.94, 0])
        t.quad([a + (.72 * q, 0, 0), a + e * s + (.72 * q, 0, 0), a + e * s - (.72 * q, 0, 0), a - (.72 * q, 0, 0)], 'bretter', (0, 1), (0, .7), None, 2)
        for x in (-.72, .72):
            t.balken(a + (x, .01, 0), a + e * s + (x, .01, 0), .035, .10, 2, krumm=0, up=n_)
        for x in (-.47, .47):
            t.balken(a + (x, -.05, 0), a + e * s * .92 + (x, -.05, 0), .06, .07, 2, krumm=0, up=n_)
    t.balken((-.74, 2.00, 0), (.74, 2.00, 0), .10, .07, 2, krumm=0)
    return t


T['brunnen'] = brunnen


def fass(h=.62, offen=False):
    t = Teil()
    pr = lambda y: .205 + .055 * math.sin(PI * y)
    t.dreh([(pr(y), y * h) for y in np.linspace(1, 0, 6)], 'bretter', 18, wdh=3, stoff=HOLZ, platz=2, kv=1)
    y = h - .035
    t.dreh([(pr(1), h), (pr(1) - .022, h), (pr(1) - .022, y)], 'bretter', 18, wdh=3, stoff=HOLZ, platz=2, kv=4)
    if offen:
        wasser(t, .19, y - .05, 14)
    else:
        P = [(0, y, 0)] + [(math.sin(a) * .19, y, math.cos(a) * .19) for a in np.linspace(0, TAU, 15)]
        t.add(P, uvc('bretter', [.4 + p[0] * 1.8 for p in P], [.4 + p[2] * 1.8 for p in P]), [(0, i, i + 1) for i in range(1, 15)], HOLZ, 2, [(0, 1, 0)] * 16)
    for q in (.10, .30, .72, .92):
        r = pr(q) + .006
        t.dreh([(pr(q + .035) + .005, (q + .035) * h), (pr(q - .035) + .005, (q - .035) * h)], 'misc', 18, wdh=1, stoff=METALL, kv=9)
    return t


T['fass'] = fass
T['fasswasser'] = lambda: fass(.62, True)


def kiste():
    t = Teil()
    g = .50
    for a in range(4):
        u = Teil()
        u.quad([(-g / 2 + .02, g - .02, g / 2 - .02), (-g / 2 + .02, .02, g / 2 - .02), (g / 2 - .02, .02, g / 2 - .02), (g / 2 - .02, g - .02, g / 2 - .02)], 'bretter', (0, .8), (.1, .75), None, 2)
        for y in (.045, g - .045):
            u.balken((-g / 2, y, g / 2 - .012), (g / 2, y, g / 2 - .012), .03, .075, 2, krumm=0)
        u.balken((-g / 2 + .035, 0, g / 2 - .012), (-g / 2 + .035, g, g / 2 - .012), .03, .07, 2, up=(1, 0, 0), krumm=0)
        u.balken((g / 2 - .035, 0, g / 2 - .012), (g / 2 - .035, g, g / 2 - .012), .03, .07, 2, up=(1, 0, 0), krumm=0)
        u.balken((-g / 2 + .07, .08, g / 2 - .016), (g / 2 - .07, g - .08, g / 2 - .016), .024, .065, 2, krumm=0, enden=False)
        c, s = math.cos(a * PI / 2), math.sin(a * PI / 2)
        t.merge(u, [[c, 0, s], [0, 1, 0], [-s, 0, c]])
    t.quad([(-g / 2, g, -g / 2), (-g / 2, g, g / 2), (g / 2, g, g / 2), (g / 2, g, -g / 2)], 'bretter', (0, .8), (.1, .8), None, 2)
    return t


T['kiste'] = kiste


def bandeisen(t, P, q, d=.012, platz=1):
    """flaches Eisenband entlang der Punkte P = (y, z) an der Stelle q = (x0, x1), steht d über"""
    P = np.array(P, float); n = np.gradient(P, axis=0); n = np.stack([n[:, 1], -n[:, 0]], -1); n /= np.linalg.norm(n, axis=1, keepdims=True); A = P + n * d
    x0, x1 = q
    for i in range(len(P) - 1):
        (y0, z0), (y1, z1), (b0, c0), (b1, c1) = A[i], A[i + 1], P[i], P[i + 1]
        t.quad([(x0, y0, z0), (x0, y1, z1), (x1, y1, z1), (x1, y0, z0)], 'misc', (.1, .4), (.1, .4), METALL, platz)
        t.quad([(x0, b0, c0), (x0, b1, c1), (x0, y1, z1), (x0, y0, z0)], 'misc', (.1, .2), (.1, .2), METALL, platz)
        t.quad([(x1, y0, z0), (x1, y1, z1), (x1, b1, c1), (x1, b0, c0)], 'misc', (.1, .2), (.1, .2), METALL, platz)


TB, TH, TD = .70, .34, .46                                                      # Truhe: Breite, Höhe, Tiefe


def truhe():
    """offener Kasten mit Eisenbändern und Schloss, Front nach +z. 1 Holz, 2 Eisen, 3 Schloss"""
    t = Teil(); w, h, d = TB / 2, TH, TD / 2
    for a, (b, e) in enumerate(((w, d), (d, w), (w, d), (d, w))):
        u = Teil()
        u.fl(lambda p, v: ((p * 2 - 1) * b, h * (1 - v) + .02 * v, e - .012 * v), 6, 3, 'bretter', (.05, .05 + b * 1.7), (.1, .1 + h * 1.6), platz=0)
        u.fl(lambda p, v: ((1 - p * 2) * (b - .035), h * (1 - v) + .05 * v, e - .035), 1, 1, 'bretter', (.05, .5), (.2, .6), platz=0)
        u.quad([(-b, h, e - .035), (-b, h, e), (b, h, e), (b, h, e - .035)], 'balken', (.1, .2), (.1, .8), None, 0)
        u.balken((-b, .035, e), (b, .035, e), .035, .07, 0, krumm=0)
        for q in (-1, 1):
            bandeisen(u, [(h, e), (h * .5, e - .006), (0, e + .008)], (q * b - (.05 if q > 0 else 0), q * b + (0 if q > 0 else .05)))
        if a % 2 == 0:
            for q in (-.17, .17):
                bandeisen(u, [(h, e), (h * .5, e - .006), (0, e + .010)], (q - .025, q + .025))
        else:
            u.rohr([(-.07, h * .66, e), (-.065, h * .60, e + .035), (0, h * .56, e + .045), (.065, h * .60, e + .035), (.07, h * .66, e)], .011, n=5, platz=1)
        c, si = math.cos(a * PI / 2), math.sin(a * PI / 2)
        t.merge(u, [[c, 0, si], [0, 1, 0], [-si, 0, c]])
    bandeisen(t, [(h * .95, d + .012), (h * .70, d + .012), (h * .45, d + .012)], (-.075, .075), .012, 2)
    t.quad([(-.075, h * .95, d), (-.075, h * .95, d + .024), (.075, h * .95, d + .024), (.075, h * .95, d)], 'misc', (.1, .4), (.1, .2), METALL, 2)
    t.block((0, h * .66, d + .031), (.022, .05, .008), 'misc', 1, GLAS, fase=.002)
    t.quad([(-w + .03, .05, -d + .03), (-w + .03, .05, d - .03), (w - .03, .05, d - .03), (w - .03, .05, -d + .03)], 'bretter', (.1, .8), (.1, .6), None, 0)
    return t


def truhendeckel():
    """gewölbter Deckel, Scharnier im Ursprung, reicht nach +z. Farben wie truhe"""
    t = Teil(); w, D, H = TB / 2 + .012, TD + .024, .17
    P = lambda v: (.05 * min(1, v * 9, (1 - v) * 9) + (H - .05) * math.sin(PI * v) ** .8, D / 2 - D / 2 * math.cos(PI * v) ** 1 if 0 < v < 1 else (0. if v <= 0 else D))
    t.fl(lambda u, v: ((u * 2 - 1) * w,) + P(v), 8, 14, 'bretter', (.05, 1.2), (.05, 1.1), platz=0)
    t.fl(lambda u, v: ((1 - u * 2) * (w - .03),) + tuple(np.array(P(v)) * [.80, .90] + [0, D * .05]), 2, 8, 'bretter', (.05, .9), (.1, .8), platz=0)
    for q in (-1, 1):
        for i in range(10):
            a, b = P(i / 10), P((i + 1) / 10); m = (0, D / 2)
            K = [(q * w,) + a, (q * w,) + m, (q * w,) + m, (q * w,) + b]; K = K if q < 0 else K[::-1]
            t.quad(K, 'bretter', (.1 + a[1] * 1.5, .1 + b[1] * 1.5), (.2, .5), None, 0)
        bandeisen(t, [P(v) for v in np.linspace(0, 1, 13)], (q * w - (.05 if q > 0 else 0), q * w + (0 if q > 0 else .05)))
        bandeisen(t, [P(v) for v in np.linspace(0, 1, 13)], (q * .17 - .025, q * .17 + .025))
    bandeisen(t, [(.075, D - .004), (0, D + .012), (-.055, D + .034)], (-.035, .035), .010, 2)
    return t


T['truhe'], T['truhendeckel'] = lambda: truhe().farben_ab_eins(), lambda: truhendeckel().farben_ab_eins()


def briefkasten():
    """Holzkasten mit Schindeldach auf einem Pfosten, Einwurf vorn (+z). 1 Kasten, 2 Holz, 3 Eisen"""
    t = Teil(); b, d, y0, y1 = .17, .12, .74, .98
    t.balken((0, -.25, 0), (0, y0, 0), .085, .085, 1, up=(1, 0, 0))
    t.balken((0, .50, .02), (0, .72, .12), .045, .05, 1, up=(1, 0, 0), krumm=0)
    t.block((0, y0 - .012, .01), (.42, .03, .32), 'bretter', 1, fase=.008)
    for a, (p, e) in enumerate(((b, d), (d, b), (b, d), (d, b))):
        u = Teil(); u.fl(lambda q, v: ((q * 2 - 1) * p, y1 * (1 - v) + y0 * v, e), 3, 3, 'bretter', (.1, .1 + p * 2.4), (.1, .6), platz=0)
        for q in (-1, 1):
            u.balken((q * p, y0, e), (q * p, y1, e), .028, .028, 1, up=(1, 0, 0), krumm=0, enden=False, seg=1)
        if a % 2:
            u.add([(-p, y1, e), (p, y1, e), (0, y1 + .10, e)], uvc('bretter', [.1, .5, .3], [.5, .5, .2]), [(0, 1, 2)], HOLZ, 0)
        c, s = math.cos(a * PI / 2), math.sin(a * PI / 2); t.merge(u, [[c, 0, s], [0, 1, 0], [-s, 0, c]])
    for q in (1, -1):
        for i in range(2):
            z0, z1 = (.005 + i * .085, .11 + i * .085); f = lambda z: y1 + .125 - z * .74 + .012 * (1 - i)
            K = [(-.225, f(z0), q * z0), (-.225, f(z1), q * z1), (.225, f(z1), q * z1), (.225, f(z0), q * z0)]
            K2 = [(-.225, f(z1), q * z1), (-.225, f(z1) - .02, q * z1), (.225, f(z1) - .02, q * z1), (.225, f(z1), q * z1)]
            for Q in (K, K2):
                t.quad(Q if q > 0 else Q[::-1], 'schindel', (.05, .5), (.1 + .3 * i, .38 + .3 * i), HOLZ, 1)
            t.quad(([(x, y - .02, z) for x, y, z in K])[::-1] if q > 0 else [(x, y - .02, z) for x, y, z in K], 'bretter', (.1, .6), (.1, .3), HOLZ, 1)
    t.block((0, y1 - .055, d + .004), (.19, .022, .014), 'misc', 2, GLAS, fase=.003)
    t.block((0, y1 - .030, d + .012), (.23, .035, .012), 'misc', 2, METALL, fase=.004)
    t.dreh([(0, .022), (.016, .014), (.018, 0)], 'misc', 8, wdh=1, stoff=METALL, platz=2, c=(.10, y0 + .09, d + .006))
    return t


T['briefkasten'] = lambda: briefkasten().farben_ab_eins()


def holzstoss():
    """Scheitholz 1,2 breit, 0,7 hoch, Stirnseiten nach +z"""
    t = Teil()
    for x in (-.62, .62):
        t.balken((x, -.05, .02), (x, .85, .02), .07, .07, 2, up=(0, 0, 1))
        t.balken((x, -.05, -.30), (x, .85, -.30), .07, .07, 2, up=(0, 0, 1))
    y = .02
    for r in range(6):
        x = -.54 + (r % 2) * .05
        while x < .52:
            w = rng.uniform(.115, .165)
            t.balken((x + w / 2, y + .055, -.34 + rng.uniform(-.02, .02)), (x + w / 2 + rng.uniform(-.01, .01), y + .055, .07 + rng.uniform(-.03, .03)), w, .125 + rng.uniform(-.01, .015), 2, fase=float(rng.choice([.10, .29])), krumm=0, seg=1)
            x += w
        y += .118
    return t


T['holzstoss'] = holzstoss


def heuballen():
    t = Teil()
    t.block((0, .22, 0), (.62, .44, .44), 'stroh', fase=.05, rauh=.012)
    for x in (-.16, .16):
        t.rohr([(x, .03, .222), (x, .41, .222), (x, .442, .18), (x, .442, -.18), (x, .41, -.222), (x, .03, -.222)], .007, (0, 1), 4, 0, MATT)
    return t


T['heuballen'] = heuballen


def stand():
    """Marktstand 3 x 2, Mitte im Ursprung, Kunden stehen bei +z. Farbplatz 1 und 3 = Streifen der Plane"""
    t = Teil()
    for x in (-1.36, 1.36):
        t.balken((x, 0, -.80), (x, 1.80, -.80), .10, .10, 2, up=(0, 0, 1))
        t.balken((x, 0, .82), (x, 1.58, .82), .10, .10, 2, up=(0, 0, 1))
        t.balken((x, 1.77, -.92), (x, 1.49, 1.0), .06, .07, 2)
        t.balken((x, 1.30, .80), (x * .82, 1.56, .82), .05, .06, 2, enden=False)
    for z, y in ((-.80, 1.82), (.82, 1.60)):
        t.balken((-1.5, y, z), (1.5, y, z), .07, .08, 2)
    # Tresen
    for i in range(3):
        t.quad([(-1.30 + i * .8667, .72, .74), (-1.30 + i * .8667, .02, .74), (-1.30 + (i + 1) * .8667, .02, .74), (-1.30 + (i + 1) * .8667, .72, .74)], 'bretter', (0, .87), (.2, .9), None, 2)
    t.block((-.70, .755, .52), (1.40, .055, .62), 'bretter', 2, fase=.012)
    t.block((.70, .755, .52), (1.40, .055, .62), 'bretter', 2, fase=.012)
    for x in (-1.32, 1.32):
        t.quad([(x, .72, .24), (x, .02, .24), (x, .02, .74), (x, .72, .74)] if x > 0 else [(x, .72, .74), (x, .02, .74), (x, .02, .24), (x, .72, .24)], 'bretter', (0, .5), (.2, .9), None, 2)
    # Plane: acht Bahnen
    for i in range(8):
        x0, w = -1.56 + i * .39, .39
        pl = 1 if i % 2 else 3
        f = lambda u, v: (x0 + w * u, 1.90 - .30 * v - .05 * math.sin(PI * v) * (1 + .3 * math.sin((x0 + w * u) * 3)), -.96 + 2.04 * v)
        t.fl(f, 3, 7, 'misc', (.02, .48), (.52, .98), MATT, pl)
        g = lambda u, v: (x0 + w * u, 1.60 - (.10 + .07 * math.sin(PI * u)) * v, 1.08 + .012 * v)
        t.fl(g, 5, 1, 'misc', (.02, .48), (.60, .72), MATT, pl)
    # Ware: Kisten mit Obst, Brot, Krüge
    for k, x in enumerate((-1.02, -.52, -.02, .48)):
        for z in (.30, .68):
            t.balken((x - .22, .83, z), (x + .22, .83, z), .022, .10, 2, krumm=0)
        for q in (-.22, .22):
            t.balken((x + q, .83, .30), (x + q, .83, .68), .022, .10, 2, krumm=0, enden=False)
    for x, y, z in ((1.02, .78, .42), (1.14, .78, .64), (.86, .78, .62)):
        t.dreh([(.045, .24), (.055, .24), (.040, .19), (.085, .11), (.075, .02), (.05, 0)], 'lehm', 10, c=(x, y, z), wdh=1, stoff=GLASUR, platz=0, kv=2)
    return t


T['marktstand'] = stand


def obst(r=.052, n=9, seed=4):
    """Haufen runder Früchte in einer Kiste 0,42 x 0,36"""
    t = Teil()
    q = np.random.default_rng(seed)
    for i in range(17 if FEIN else 12):
        x, z = ((i % 4) - 1.5) * .105 + q.uniform(-.01, .01), ((i // 4) - 1.5) * .092 + q.uniform(-.01, .01)
        y = .03 + q.uniform(0, .02) + (.045 if i % 3 == 0 else 0)
        P = [(math.sin(a) * r, math.cos(a) * r * .94) for a in np.linspace(0, 2.2, 5)]
        t.dreh([(max(a, .001), b) for a, b in P], 'putz', 7, c=(x, y, z), wdh=1, stoff=GLASUR, platz=1, kv=1)
    return t


T['obst'] = obst


def backofen():
    t = Teil()
    n = 14
    def f(u, v):
        a, b = u * TAU, v * PI / 2
        r = math.sin(b) ** .8
        return (math.sin(a) * r * .70, .32 + math.cos(b) * .62 + .0 * u, math.cos(a) * r * .70)
    for q in range(4):
        t.fl(lambda u, v: f((q + u) / 4, v), 5, 7, 'lehm', (0, 1), (0, 1), MATT, 1)
    for i in range(12):
        a = i / 12 * TAU
        for y in (.08, .24):
            t.block((math.sin(a + y) * .68, y, math.cos(a + y) * .68), (.36, .155, .20), 'bruch', fase=.025, rauh=.006, yaw=a + y, sicht='xXYZ')
    u = Teil()
    steinbogen(u, .34, .14, 'backstein', 0, z=0, w=.10, tief=.22, n=7)
    bogenblatt(u, .34, .14, .02, [('misc', (.05, .45), 0, .31, .05, .45)], LICHT, 0)
    t.merge(u, None, (0, .34, .60))
    t.dreh([(.09, .55), (.12, .55), (.12, .50), (.10, .50), (.12, 0)], 'backstein', 10, c=(-.12, .80, -.22), wdh=2, k=.5)
    return t


T['backofen'] = backofen


def esse():
    """Schmiede-Esse 0,9 breit mit Rauchfang, Glut, Blasebalg"""
    t = Teil()
    for r in range(4):
        for i in range(3):
            for z, sg in ((.33, 'Z'), (-.33, 'z')):
                t.block((-.30 + i * .30 + (.0 if r % 2 else .0), .10 + r * .20, z - .10 * (1 if z > 0 else -1)), (.292, .19, .20), 'bruch', fase=.022, rauh=.006, sicht='xXY' + sg)
        for x in (-.45, .45):
            t.block((x * .80, .10 + r * .20, 0), (.18, .19, .46), 'bruch', fase=.022, rauh=.006, sicht='xXYzZ')
    t.quad([(-.30, .80, -.22), (-.30, .80, .22), (.30, .80, .22), (.30, .80, -.22)], 'misc', (.55, .95), (.05, .45), LICHT)
    for i in range(16):
        t.block((rng.uniform(-.26, .26), .815, rng.uniform(-.18, .18)), (.09, .06, .07), 'misc', fase=.02, yaw=rng.uniform(0, 3), rauh=.008, stoff=MATT, k=9)
    def f(u, v):
        a = v
        k = lambda q: q[0] + (q[1] - q[0]) * a
        P = [(-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)]
        j = min(3, int(u * 4)); w = u * 4 - j
        x, z = P[j][0] + (P[j + 1][0] - P[j][0]) * w, P[j][1] + (P[j + 1][1] - P[j][1]) * w
        return (-x * k((.17, .44)) * -1, 2.05 - .75 * a ** 1.3, z * k((.15, .34)) * 1)
    t.fl(f, 4, 4, 'backstein', (0, 1), (0, 1))
    t.F[-1] = t.F[-1][:, [0, 2, 1]]
    for a in range(4):
        u = Teil()
        u.wand(-.17, .17, 2.04, 3.0, .15, 'backstein', 1, 1, phase=(.5, 0))
        c, s = math.cos(a * PI / 2), math.sin(a * PI / 2)
        t.merge(u, [[c, 0, s], [0, 1, 0], [-s, 0, c]])
    for x in (-.40, .40):
        t.balken((x, .80, -.28), (x, 1.32, -.28), .08, .08, 2, up=(0, 0, 1))
        t.balken((x, .80, .28), (x, 1.32, .28), .08, .08, 2, up=(0, 0, 1))
    return t


T['esse'] = esse


def amboss():
    t = Teil()
    t.dreh([(0, .42), (.19, .42), (.205, .40), (.21, 0)], 'misc', 14, wdh=1, stoff=HOLZ, platz=2, kv=.45)
    P = [(0, .42, 0)] + [(math.sin(a) * .19, .42, math.cos(a) * .19) for a in np.linspace(0, TAU, 13)]
    t.add(P, uvc('misc', [.75 + p[0] for p in P], [.75 + p[2] for p in P]), [(0, i, i + 1) for i in range(1, 13)], HOLZ, 2, [(0, 1, 0)] * 14)
    e = lambda c, g, f=.012: t.block(c, g, 'misc', fase=f, stoff=METALL, k=5, rauh=0)
    e((0, .45, 0), (.26, .06, .20)); e((0, .52, 0), (.13, .10, .12)); e((0, .60, 0), (.34, .10, .14))
    t.rohr([(.16, .60, 0), (.24, .61, 0), (.33, .635, 0)], [.050, .036, .008], n=8)
    return t


T['amboss'] = amboss


def karren():
    """Handkarren, 1,7 lang entlang x"""
    t = Teil()
    for z in (-.40, .40):
        t.balken((-.85, .62, z), (1.55, .56, z), .08, .09, 2)
    for i in range(6):
        t.block((-.72 + i * .29, .68, 0), (.28, .035, .86), 'bretter', 2, fase=.008)
    for z in (-.45, .45):
        for y in (.80, .96):
            t.balken((-.86, y, z), (.90, y, z), .035, .12, 2, krumm=.002)
        for x in (-.80, .02, .84):
            t.balken((x, .60, z * 1.05), (x, 1.05, z * 1.05), .05, .06, 2, up=(0, 0, 1))
    for y in (.80, .96):
        t.balken((-.85, y, -.45), (-.85, y, .45), .035, .12, 2, krumm=.002)
    t.balken((0, .42, -.62), (0, .42, .62), .09, .09, 2)
    for z in (-.56, .56):
        n = 12
        for i in range(n):
            a, b = i / n * TAU, (i + 1) / n * TAU
            t.balken((math.cos(a) * .38, .42 + math.sin(a) * .38, z), (math.cos(b) * .38, .42 + math.sin(b) * .38, z), .07, .075, 2, up=(math.cos((a + b) / 2), math.sin((a + b) / 2), 0), krumm=0, enden=False, seg=1)
        t.rohr([(math.cos(a) * .42, .42 + math.sin(a) * .42, z) for a in np.linspace(0, TAU, 19)], .014, n=4)
        for i in range(8):
            a = i / 8 * TAU
            t.balken((math.cos(a) * .06, .42 + math.sin(a) * .06, z), (math.cos(a) * .36, .42 + math.sin(a) * .36, z), .04, .04, 2, up=(0, 0, 1), krumm=0, enden=False, seg=1)
        t.dreh([(0, .10), (.05, .10), (.075, .02), (.075, -.10)], 'misc', 10, wdh=1, stoff=HOLZ, platz=2, kv=2)
        for j in (1, 2, 3):
            p = t.P[-j]; y, zz = p[:, 1].copy(), p[:, 2].copy(); p[:, 1] = -zz * 1 + .42; p[:, 2] = y * (1 if z > 0 else -1) + z
            if z < 0:
                t.F[-j] = t.F[-j][:, [0, 2, 1]]
            t.F[-j] = t.F[-j][:, [0, 2, 1]]
    t.balken((1.30, .54, .30), (1.30, .02, .32), .06, .06, 2, up=(1, 0, 0))
    return t


T['karren'] = karren


def pfahllaterne():
    """Laternenpfahl 2,1 hoch"""
    t = Teil()
    t.balken((0, -.2, 0), (0, 2.1, 0), .12, .12, 2, up=(0, 0, 1))
    t.balken((-.04, 1.98, 0), (.52, 1.98, 0), .07, .08, 2)
    t.balken((0, 1.62, 0), (.32, 1.95, 0), .05, .06, 2, enden=False)
    t.rohr([(.44, 1.94, 0), (.44, 1.84, 0)], .006, n=4)
    gehaeuse(t, (.44, 1.60, 0), 1.7)
    t.block((0, .06, 0), (.26, .18, .26), 'quader', fase=.03)
    return t


T['laternenpfahl'] = pfahllaterne


def zeltdach():
    """vierseitiges Turmdach, Grundfläche 1 x 1 (Halbmaß .5 + Überstand), Höhe 1; Reihen"""
    t = Teil()
    n = 14
    for a in range(4):
        u = Teil()
        for i in range(n):
            r0, r1 = i / n, (i + 1) / n
            f = lambda x, v: (lambda r: ((x - .5) * 2 * .5 * r, 1 - r - (.03 * r ** 6) + .0, .5 * r + .012 * v + .02 * r ** 8))(r0 + (r1 - r0) * v)
            u.fl(f, 2, 1, 'ziegel', (.5 - .5 * r1, .5 + .5 * r1), (i % 8 / 8, i % 8 / 8 + .125), None, 1)
        u.balken((0, 1, 0), (.5, -.02, .51), .035, .03, 1, stoff=DACH, krumm=0)
        c, s = math.cos(a * PI / 2), math.sin(a * PI / 2)
        t.merge(u, [[c, 0, s], [0, 1, 0], [-s, 0, c]])
    t.quad([(-.5, -.03, .5), (-.5, -.03, -.5), (.5, -.03, -.5), (.5, -.03, .5)], 'bretter', platz=2)
    return t


T['zeltdach'] = zeltdach


def kegeldach():
    """rundes Turmdach, Radius 1, Höhe 1"""
    t = Teil()
    n = 14
    for i in range(n):
        a, b = i / n, (i + 1) / n
        g = lambda r: r * (1 + .06 * r ** 5)
        t.dreh([(max(.002, g(a)), 1 - a), (g(b) + .012, 1 - b + .006)], 'ziegel', 20, wdh=5 if i > 3 else 2, stoff=DACH, platz=1, kv=8 * math.hypot(1 / n, 1 / n) * .999)
        for q in range(5 if i > 3 else 2):                                      # Ziegelreihe wählen
            U = t.U[-1 - q]
            f = FELD['ziegel']
            v = (U[:, 1] * 4 - f // 4) * S / (S - 2 * RD) - RD / (S - 2 * RD)
            v = (i % 8 + (v > v.mean())) / 8
            t.U[-1 - q] = np.c_[U[:, 0], uvc('ziegel', np.zeros(len(U)), v)[:, 1]]
    t.dreh([(.0, .0), (1.05, .0)][::-1], 'bretter', 20, wdh=5, platz=2, stoff=HOLZ)
    return t


T['kegeldach'] = kegeldach


def rosette():
    t = Teil()
    n = 14
    for i in range(n):
        a = i / n * TAU
        u = Teil(); u.block((0, 0, 0), (.09, TAU * .33 / n - .005, .13), 'quader', 0, fase=.012)
        c, s = math.cos(a), math.sin(a)
        t.merge(u, [[c, -s, 0], [s, c, 0], [0, 0, 1]], (c * .33, s * .33, .02))
    P = [(0, 0, 0)] + [(math.sin(-a) * .29, math.cos(a) * .29, 0) for a in np.linspace(0, TAU, 21)]
    for i in range(24):                                                        # buntes Glas
        a, b = i / 24 * TAU, (i + 1) / 24 * TAU
        for r0, r1, pl in ((0, .12, 3), (.12, .20, 2 if i % 3 == 1 else 1), (.20, .30, 1 if (i // 3) % 2 else 2)):
            t.quad([(math.cos(a) * r1, math.sin(a) * r1, 0), (math.cos(a) * r0, math.sin(a) * r0, 0), (math.cos(b) * r0, math.sin(b) * r0, 0), (math.cos(b) * r1, math.sin(b) * r1, 0)], 'putz', (.1, .2), (.1, .2), GLASUR, pl)
    for i in range(4):
        a = i / 4 * PI
        t.rohr([(math.cos(a) * -.30, math.sin(a) * -.30, .012), (math.cos(a) * .30, math.sin(a) * .30, .012)], .012, n=4)
    t.rohr([(math.cos(a) * .12, math.sin(a) * .12, .014) for a in np.linspace(0, TAU, 13)], .012, n=4)
    return t


T['rosette'] = rosette


def schallluke():
    """Schallfenster im Turm mit Lamellen, 0,46 x 0,9, Unterkante y = 0"""
    t = Teil()
    bogenblatt(t, .40, .55, -.03, [('misc', (.05, .15), 0, .75, .05, .2)], MATT)
    steinbogen(t, .40, .55, 'quader', 0, w=.10, tief=.13, n=7)
    for i in range(5):
        y = .08 + i * .125
        t.block((0, y, .0), (.38, .018, .10), 'bretter', 2, fase=.004)
    return t


T['schallluke'] = schallluke


def kreuz():
    t = Teil()
    t.rohr([(0, 0, 0), (0, .72, 0)], .024, (1, 0), 6)
    t.rohr([(-.20, .50, 0), (.20, .50, 0)], .022, (1, 0), 6)
    t.dreh([(0, .10), (.06, .05), (.06, 0), (0, -.05)], 'misc', 10, wdh=1, stoff=METALL, kv=9)
    for p in ((0, .74, 0), (-.215, .5, 0), (.215, .5, 0)):
        t.dreh([(0, .04), (.036, 0), (0, -.04)], 'misc', 8, c=p, wdh=1, stoff=METALL, kv=9)
    return t


T['turmkreuz'] = kreuz


def scheunentor():
    t = Teil()
    for q in (0, 1):
        x0, x1 = (-.80, -.01) if q == 0 else (.01, .80)
        for y0, y1 in ((0, .85), (.85, 1.70)):
            t.quad([(x0, y1, 0), (x0, y0, 0), (x1, y0, 0), (x1, y1, 0)], 'bretter', (0, .79), (0, .85), None, 1)
        for y in (.10, .85, 1.60):
            t.balken((x0, y, .02), (x1, y, .02), .035, .12, 2, krumm=0)
        a, b = ((x0 + .05, x1 - .05) if q == 0 else (x1 - .05, x0 + .05))
        t.balken((a, .14, .018), (b, .82, .018), .03, .10, 2, krumm=0, enden=False)
        t.balken((a, .89, .018), (b, 1.57, .018), .03, .10, 2, krumm=0, enden=False)
        for y in (.10, 1.60):
            t.rohr([((x0 if q == 0 else x1), y, .042), ((x0 + .5 if q == 0 else x1 - .5), y, .042)], .014, n=4)
    for x in (-.87, .87):
        t.balken((x, 0, .01), (x, 1.78, .01), .13, .13, 2, up=(0, 0, 1), enden=False)
    t.balken((-.98, 1.80, .02), (.98, 1.80, .02), .13, .16, 2)
    return t


T['scheunentor'] = scheunentor



def muehlturm():
    """runder Mühlturm, Radius unten 1,0, oben 0,7, Höhe 3; Tür nach +z"""
    t = Teil()
    t.dreh([(1.06, .55), (1.09, .28), (1.10, -.6)], 'bruch', 24, wdh=6)
    t.dreh([(1.12, .60), (1.06, .55)], 'quader', 24, wdh=6, kv=2)
    t.dreh([(.70, 3.0), (.78, 2.2), (.88, 1.4), (1.0, .60)], 'putz', 24, wdh=5, platz=1)
    t.dreh([(.78, 3.06), (.80, 2.98), (.70, 2.92)], 'bretter', 24, wdh=4, platz=2, kv=3)
    t.merge(tuer_bogen(), np.diag([.72, .82, 1]), (0, .02, 1.02))
    for a, y, r in ((.0, 1.95, .80), (2.2, 1.2, .90), (-2.0, 1.6, .85)):
        c, s = math.cos(a), math.sin(a)
        t.merge(fenster(False, True), np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]) * .62, (s * (r + .03), y, c * (r + .03)))
    return t


T['muehlturm'] = muehlturm


def fluegel():
    """Mühlenflügel, Kreuz in der Ebene z = 0, Achse nach -z"""
    t = Teil()
    for i in range(4):
        u = Teil()
        u.balken((0, .02, 0), (0, 1.52, 0), .075, .06, 2, up=(0, 0, 1), krumm=0, spitz=.35)
        for j in range(8):
            y = .36 + j * .155
            u.balken((-.04, y, .01), (.34, y, .012), .022, .025, 2, krumm=0, enden=False, seg=1)
        for x in (.17, .34):
            u.balken((x, .34, .012), (x, 1.46, .012), .022, .025, 2, krumm=0, enden=False, up=(0, 0, 1), seg=1)
        f = lambda a, v: (.02 + .31 * a, 1.44 - 1.08 * v, .030 + .02 * math.sin(PI * a) * math.sin(PI * v))
        u.fl(f, 3, 5, 'misc', (.05, .45), (.55, .95), MATT, 1)
        c, s = math.cos(i * PI / 2), math.sin(i * PI / 2)
        t.merge(u, [[c, -s, 0], [s, c, 0], [0, 0, 1]])
    t.block((0, 0, .02), (.20, .20, .16), 'balken', 2, fase=.03)
    t.rohr([(0, 0, .08), (0, 0, .16)], [.05, .03], n=8)
    t.balken((0, 0, 0), (0, 0, -.55), .13, .13, 2, fase=.29)
    return t


T['fluegel'] = fluegel


def krug():
    t = Teil()
    t.dreh([(.085, .60), (.115, .60), (.075, .54), (.085, .48), (.19, .38), (.22, .28), (.18, .12), (.10, .0)], 'lehm', 16, wdh=2, platz=1, kv=1, stoff=MATT)
    wasser(t, .08, .50, 10)
    for q in (1, -1):
        t.rohr([(q * .085, .56, 0), (q * .16, .57, 0), (q * .20, .50, 0), (q * .17, .41, 0)], .018, (0, 1), 5, 0, MATT)
    return t


T['krug'] = krug


def waffenstaender():
    t = Teil()
    for x in (-.42, .42):
        t.balken((x, 0, 0), (x, 1.0, 0), .08, .08, 2, up=(0, 0, 1))
        t.balken((x, .03, -.22), (x, .03, .22), .08, .07, 2)
    for y in (.30, .82):
        t.balken((-.50, y, 0), (.50, y, 0), .07, .07, 2)
    for i, x in enumerate((-.24, 0, .24)):
        n = Vector((0, 0, 1))
        t.balken((x, .06, .10), (x, .72, .07), .045, .012, 0, up=(0, 0, 1), krumm=0, stoff=METALL, feld='lehm', enden=False, seg=1)
        t.balken((x - .10, .73, .07), (x + .10, .73, .07), .03, .03, 0, krumm=0, stoff=METALL, feld='lehm', seg=1)
        t.balken((x, .74, .07), (x, .90, .06), .03, .03, 2, up=(0, 0, 1), krumm=0, seg=1)
        t.dreh([(0, .03), (.028, 0), (0, -.03)], 'misc', 8, c=(x, .92, .06), wdh=1, stoff=METALL, kv=9)
    return t


T['waffenstaender'] = waffenstaender


# ================================================================ Burg und Befestigung
def stamm(t, x, z, r, h, wdh=1, y0=-.35):
    """Palisadenstamm mit behauener Spitze"""
    k = rng.uniform(.94, 1.06)
    t.dreh([(.012, h), (r * .55, h - .15), (r * .97, h - .30)], 'bretter', 7, c=(x, 0, z), wdh=wdh, stoff=HOLZ, platz=1, kv=.5)
    t.dreh([(r * .97, h - .30), (r * k, h * .4), (r * 1.06, y0)], 'bretter', 7, c=(x, 0, z), wdh=wdh, stoff=HOLZ, platz=2, kv=2.0)


def palisade(x0=-.6, x1=.6, n=5):
    t = Teil()
    w = (x1 - x0) / n
    for i in range(n):
        stamm(t, x0 + (i + .5) * w + rng.uniform(-.012, .012), rng.uniform(-.02, .02), w * .52, 1.52 + rng.uniform(-.10, .12))
    for y in (.45, 1.0):
        for z in (.145, -.145):
            t.balken((x0, y, z), (x1, y, z), .065, .10, 2, fase=.27, enden=False, seg=1)
    return t


T['palisade'] = palisade
T['palisadehalb'] = lambda: palisade(0, .5, 2)


def palpfosten():
    t = Teil()
    stamm(t, 0, 0, .165, 1.78)
    return t


T['palpfosten'] = palpfosten
MH = 2.4


def mauerwand():
    """Burgmauer, 1 breit, von -0,5 bis 2,4; unten Anlauf"""
    t = Teil()
    ph = rng.random(2) * 6
    t.wand(-.5, .5, -.6, MH, lambda x, y: .10 * max(0, 1 - (y + .1) / .8) ** 1.5 + .010 * math.sin(x * TAU + ph[0]) * math.sin(y * 3 + ph[1]), 'quader', 4, 5, platz=1)
    return t


def mauerkrone():
    """Brüstung über der Mauer: Kragsteine, Gesims, eine Zinne; y = 0 Mauerkante"""
    t = Teil()
    for x in (-.375, -.125, .125, .375):
        t.block((x, -.10, .06), (.11, .17, .16), 'quader', 1, fase=0, sicht='xXyZ', k=2)
    t.block((0, .02, .045), (1.0, .09, .24), 'quader', 1, fase=.018, sicht='yYZ')
    t.block((0, .19, .02), (1.0, .26, .20), 'quader', 1, fase=.012, sicht='YzZ')
    t.block((0, .49, .02), (.52, .36, .20), 'quader', 1, fase=.018, sicht='xXzZ')
    t.block((0, .70, .02), (.58, .07, .27), 'quader', 1, fase=.022, k=2)
    return t


def mauergang():
    t = Teil()
    t.fl(lambda u, v: (-.5 + u, 0, -.5 + v), 1, 1, 'quader', platz=1)
    return t


T['mauerwand'], T['mauerkrone'], T['mauergang'] = mauerwand, mauerkrone, mauergang


def scharte():
    t = Teil()
    t.quad([(-.045, .30, .012), (-.045, -.30, .012), (.045, -.30, .012), (.045, .30, .012)], 'misc', (.05, .15), (.05, .2), MATT)
    t.quad([(-.13, .05, .012), (-.13, -.04, .012), (.13, -.04, .012), (.13, .05, .012)], 'misc', (.05, .15), (.05, .2), MATT)
    for q in (1, -1):
        for y in (.20, -.20):
            t.block((q * .115, y, .02), (.14, .28, .06), 'quader', 1, fase=0, k=2, sicht='xXyYZ')
    for y in (.36, -.36):
        t.block((0, y, .025), (.38, .10, .08), 'quader', 1, fase=.016, k=2, sicht='xXyYZ')
    return t


T['schiessscharte'] = scharte


def turmrund():
    """runder Turm, Radius 1 oben, Höhe 4, unten Anlauf"""
    t = Teil()
    t.dreh([(1.0, 4), (1.0, 3.2), (1.0, 2.4), (1.0, 1.6), (1.01, .8), (1.06, .25), (1.14, -.6)], 'quader', 24, wdh=6, platz=1)
    return t


def turmkranz():
    """Wehrgang für Radius 1: Kragsteine, Ring, 8 Zinnen; y = 0 Turmkante"""
    t = Teil()
    for i in range(20):
        a = i / 20 * TAU
        t.block((math.sin(a) * 1.06, -.12, math.cos(a) * 1.06), (.13, .20, .20), 'quader', 1, fase=0, yaw=a, sicht='xXyZ', k=2)
    t.dreh([(1.0, .30), (1.17, .30), (1.19, .27), (1.19, .05), (1.21, .02), (1.21, -.03), (1.0, -.03)], 'quader', 24, wdh=7, platz=1)
    t.dreh([(0, .06), (1.0, .06)], 'quader', 16, wdh=2, platz=1)
    t.dreh([(1.0, .06), (1.0, .30)], 'quader', 24, wdh=6, platz=1)
    for i in range(9):
        a = i / 9 * TAU
        t.block((math.sin(a) * 1.09, .46, math.cos(a) * 1.09), (.46, .36, .20), 'quader', 1, fase=.018, yaw=a, sicht='xXzZ')
        t.block((math.sin(a) * 1.09, .665, math.cos(a) * 1.09), (.52, .07, .27), 'quader', 1, fase=.022, yaw=a, k=2)
    return t


T['turmrund'], T['turmkranz'] = turmrund, turmkranz


def fahne():
    """Fahnenstange 1,3 hoch mit wehendem Tuch"""
    t = Teil()
    t.rohr([(0, -.1, 0), (0, 1.30, 0)], [.022, .016], n=5)
    t.dreh([(0, .05), (.038, .0), (0, -.05)], 'misc', 8, c=(0, 1.33, 0), wdh=1, stoff=METALL, kv=9, platz=0)
    f = lambda u, v: (.02 + .72 * u, 1.24 - .40 * v - .08 * u + (.06 * u if v > .5 else 0) * (v - .5), .07 * math.sin(u * 7 + v) * u ** .6)
    t.fl(f, 9, 4, 'misc', (.03, .47), (.55, .95), MATT, 1)
    return t


T['fahne'] = fahne


def banner():
    """Wandbanner 0,8 x 2, Oberkante y = 0; Farbplatz 1 Tuch, 3 Wappen"""
    t = Teil()
    t.rohr([(-.50, .02, .07), (.50, .02, .07)], .022, (1, 0), 6)
    for q in (1, -1):
        t.rohr([(q * .34, .02, .07), (q * .34, .03, -.02)], .012, n=4)
        t.dreh([(0, .05), (.036, 0), (0, -.05)], 'misc', 8, c=(q * .52, .02, .07), wdh=1, stoff=METALL, kv=9)
    z = lambda x, v: .06 + .018 * math.sin(x * 16) * v
    def f(u, v):
        x = -.40 + .80 * u
        return (x, -1.72 * v - (.30 * (1 - abs(2 * u - 1)) * v ** 6), z(x, v))
    t.fl(f, 10, 8, 'misc', (.02, .48), (.52, .98), MATT, 1)
    # Wappen: Schild mit Krone
    P = [(-.20, -.42), (-.20, -.72), (-.13, -.88), (0, -.99), (.13, -.88), (.20, -.72), (.20, -.42)]
    t.add([(0, -.65, .085)] + [(x, y, .083) for x, y in P], uvc('misc', [.75] + [.75 + x for x, y in P], [.25] + [.25 + (y + .65) * .4 for x, y in P]), [(0, i, i % 7 + 1) for i in range(1, 8)], METALL, 3, [(0, 0, 1)] * 8)
    P = [(-.17, -.36), (-.20, -.17), (-.10, -.26), (0, -.13), (.10, -.26), (.20, -.17), (.17, -.36)]
    t.add([(0, -.32, .085)] + [(x, y, .083) for x, y in P], uvc('misc', [.75] + [.75 + x for x, y in P], [.25] + [.25 + (y + .3) * .4 for x, y in P]), [(0, i, i % 7 + 1) for i in range(1, 8)], METALL, 3, [(0, 0, 1)] * 8)
    for a in ((-.40, .40),):
        t.quad([(a[0], -.04, .083), (a[0], -.09, .083), (a[1], -.09, .083), (a[1], -.04, .083)], 'misc', (.55, .95), (.1, .2), METALL, 3)
    return t


T['banner'] = banner


def burgfenster():
    """hohes Spitzbogenfenster 0,5 x 1,1, Unterkante y = 0"""
    t = Teil()
    b, h = .44, .72
    bogenblatt(t, b, h, -.01, [('fenster', (.03, .47), 0, h + b / 2, .02, .98)], GLAS)
    t.F[-1] = t.F[-1]
    steinbogen(t, b, h, 'quader', 1, w=.12, tief=.14, n=7)
    t.block((0, -.05, .05), (b + .36, .10, .22), 'quader', 1, fase=.02)
    return t


T['burgfenster'] = burgfenster


def burgtor():
    """zweiflügeliges Tor mit Fallgatter, lichte Breite 1,6, Höhe 2,1"""
    t = Teil()
    b, h = 1.60, 1.25
    top = h + b / 2
    for q in (0, 1):
        x0, x1 = (-b / 2, 0) if q == 0 else (0, b / 2)
        for y0, y1, feld in ((0, top / 2, 'tuer2'), (top / 2, top, 'tuer')):
            def f(u, v):
                y = y1 + (y0 - y1) * v
                x = x0 + (x1 - x0) * u
                g = math.sqrt(max(0, (b / 2) ** 2 - max(0, y - h) ** 2))
                return (max(-g, min(g, x)), y, -.06)
            t.fl(f, 4, 1 if y1 <= h else 9, feld, (0, 1) if q == 0 else (1, 0), (0, 1))
    steinbogen(t, b, h, 'quader', 1, w=.26, tief=.30, n=13)
    for i in range(7):                                                          # hochgezogenes Fallgatter
        x = -.66 + i * .22
        y = h + math.sqrt((b / 2) ** 2 - x * x) - .02
        t.balken((x, y, .02), (x, y - .34 - .08 * (1 - abs(x)), .02), .05, .05, 0, stoff=METALL, feld='lehm', krumm=0, enden=False, seg=1, up=(0, 0, 1), spitz=.3)
    t.block((0, .02, .16), (b + .5, .08, .5), 'quader', 1, fase=.02)
    return t


T['burgtor'] = burgtor


def lehmturm():
    """Lehmturm für Saharim: Radius 1 oben, Höhe 4, Balkenköpfe"""
    t = Teil()
    t.dreh([(1.0, 4), (1.02, 2.6), (1.08, 1.2), (1.16, -.6)], 'lehm', 18, wdh=5, platz=1)
    for y in (1.3, 2.7):
        for i in range(9):
            a = (i + y) / 9 * TAU
            t.balken((math.sin(a) * .95, y, math.cos(a) * .95), (math.sin(a) * 1.28, y, math.cos(a) * 1.28), .10, .10, 2, fase=.29, seg=1)
    return t


def lehmkranz():
    t = Teil()
    t.dreh([(1.06, .20), (1.06, .0)], 'fliesen', 24, stoff=GLASUR, platz=3, wdh=16, kv=.40)
    t.dreh([(0, .22), (1.0, .22), (1.09, .22), (1.10, .20), (1.06, .20)], 'lehm', 18, wdh=5, platz=1)
    t.dreh([(1.06, 0), (1.10, .0), (1.0, -.06)], 'lehm', 18, wdh=5, platz=1)
    for i in range(10):
        a = i / 10 * TAU
        u = zinne()
        c, s = math.cos(a), math.sin(a)
        t.merge(u, [[c, 0, s], [0, 1.1, 0], [-s, 0, c]], (s * 1.04, .22, c * 1.04))
    return t


T['lehmturm'], T['lehmkranz'] = lehmturm, lehmkranz


def torbogen():
    """Torbau zwischen den Tortürmen: 5 breit, 1,3 tief, Oberkante 4,1; y = 0 Boden"""
    t = Teil()
    a = lambda x: 1.95 + .85 * math.sqrt(max(0, 1 - (x / 2.45) ** 2))
    n = 6 if FEIN else 3
    for q in (1, -1):
        for i in range(5):
            X = [-2.5 + i + j / n for j in range(n + 1)]
            for y1, y0 in ((4.1, 3.1), (3.1, None)):
                P, U, V, F = [], [], [], []
                for j, x in enumerate(X):
                    lo = a(x) if y0 is None else y0
                    for y in (y1, lo):
                        P.append((x * q, y, .65 * q)); U.append(j / n); V.append(y1 - y)
                    if j:
                        k = 2 * j
                        F += [(k - 2, k - 1, k + 1), (k - 2, k + 1, k)]
                t.add(P, uvc('quader', U, [min(.999, v) for v in V]), F, STEIN, 1, [(0, 0, q)] * len(P))
    m = 20 if FEIN else 10
    for i in range(m):                                                          # Laibung und Bogensteine
        x0, x1 = -2.45 + 4.9 * i / m, -2.45 + 4.9 * (i + 1) / m
        y0, y1 = a(x0), a(x1)
        t.quad([(x0, y0, -.65), (x0, y0, .65), (x1, y1, .65), (x1, y1, -.65)], 'quader', (0, .999), (i % 4 / 4, i % 4 / 4 + .249), STEIN, 1)
    w = 15
    B = np.array([(-math.cos(PI * u) * 2.45, a(-math.cos(PI * u) * 2.45)) for u in np.linspace(.0, 1, w + 1)])
    for q in (1, -1):
        for i in range(w):
            c, d = (B[i] + B[i + 1]) / 2, B[i + 1] - B[i]
            l = math.hypot(*d); d = d / l
            u = Teil(); mitte = i == w // 2
            u.block((0, .16, 0), (l - .008, .46 if mitte else .34, .22 if mitte else .15), 'quader', 1, fase=.02, sicht='xXyYZ' if q > 0 else 'xXyYz')
            t.merge(u, [[d[0], -d[1], 0], [d[1], d[0], 0], [0, 0, 1]], (c[0], c[1], .65 * q))
    for i in range(11):                                                         # Fallgatter, hochgezogen
        x = -2.1 + i * .42
        t.balken((x, a(x) + .02, 0), (x, a(x) - .42, 0), .06, .06, 0, stoff=METALL, feld='lehm', krumm=0, enden=False, seg=1, up=(0, 0, 1), spitz=.25)
    for i in range(10):
        x0, x1 = -2.1 + i * .42, -2.1 + (i + 1) * .42
        t.balken((x0, a(x0) - .17, 0), (x1, a(x1) - .17, 0), .05, .05, 0, stoff=METALL, feld='lehm', krumm=0, enden=False, seg=1, up=(0, 0, 1))
    return t


T['torbogen'] = torbogen


# ================================================================ Wasser
def seerose(bl):
    def f():
        t = Teil()
        n = 11 if FEIN else 7
        for i in range(5):
            w, r = i * 2.4 + rng.uniform(-.3, .3), .10 + .055 * i
            x, z, g = math.cos(w) * r * 1.2, math.sin(w) * r * 1.2, rng.uniform(.10, .17)
            d = rng.random() * TAU
            P = [(x, .008, z)] + [(x + math.cos(d + .16 + k / n * (TAU - .32)) * g, .012 + (.014 * (k % 2)) + (.03 if k in (3, 4) and i % 2 else 0), z + math.sin(d + .16 + k / n * (TAU - .32)) * g) for k in range(n + 1)]
            t.add(P, uvc('misc', [.25 + (q[0] - x) for q in P], [.75 + (q[2] - z) for q in P]), [(0, k + 2, k + 1) for k in range(n)], MATT, 1, [(0, 1, 0)] * len(P))
        if bl:
            x, z = .02, .03
            for ring, (m, l, h) in enumerate(((8, .115, .045), (7, .085, .085), (5, .05, .10))):
                for k in range(m):
                    a = (k + ring * .5) / m * TAU
                    c, s = math.cos(a), math.sin(a)
                    b = l * .30
                    A, E, L, R = (x + c * .015, .02, z + s * .015), (x + c * l, h + .02, z + s * l), (x + c * l * .6 - s * b, h * .45 + .02, z + s * l * .6 + c * b), (x + c * l * .6 + s * b, h * .45 + .02, z + s * l * .6 - c * b)
                    t.add([A, L, E, R], uvc('misc', [.6, .6, .7, .7], [.6, .7, .7, .6]), [(0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0)], MATT, 3, [(c * .3, .9, s * .3)] * 4)
            t.dreh([(0, .075), (.022, .06), (.022, .03)], 'misc', 7, c=(x, 0, z), wdh=1, stoff=METALL, platz=0)
        return t
    return f


T['seerose'], T['seeblatt'] = seerose(True), seerose(False)


def koralle():
    """verzweigte Koralle, etwa 0,5 hoch"""
    t = Teil()
    def ast(p, w, h, l, r, tiefe):
        q = (p[0] + math.cos(w) * l * .55, p[1] + h, p[2] + math.sin(w) * l * .55)
        m = tuple((p[i] + q[i]) / 2 + rng.uniform(-.012, .012) for i in range(3))
        t.rohr([p, m, q], [r, r * .85, r * (.7 if tiefe else .55)], quad4=(0, 1), n=5, stoff=MATT, platz=1)
        if tiefe:
            for k in (-1, 1):
                ast(q, w + k * rng.uniform(.4, .9), h * .8, l * .85, r * .68, tiefe - 1)
    for i in range(5):
        ast((0, 0, 0), i * TAU / 5 + rng.uniform(-.3, .3), .19, .20, .034, 2 if FEIN else 1)
    return t


T['koralle'] = koralle


def hirnkoralle():
    t = Teil()
    f = lambda u, v: (lambda a, b, r: (math.cos(a) * math.sin(b) * r, math.cos(b) * r * .75, -math.sin(a) * math.sin(b) * r))(u * TAU, v * PI * .6, .24 * (1 + .07 * math.sin(u * TAU * 9 + 3 * math.sin(v * 9)) * math.sin(v * PI)))
    t.fl(f, 30 if FEIN else 10, 8 if FEIN else 4, 'lehm', stoff=MATT, platz=1)
    return t


T['hirnkoralle'] = hirnkoralle


# ================================================================ Fische: Kopf nach +z, Farbplatz 1 Rücken, 2 Bauch, 3 Flossen
def leib(t, prof, nz=16, nu=14, glatt=False):
    """prof = [(z, halbe Breite, oben, unten)] vom Schwanz zum Kopf"""
    P = np.array(prof, float)
    ur, vr = ((.20, .23), (.70, .73)) if glatt else ((.03, .47), (.53, .97))
    if not FEIN:
        nz, nu = 8, 6
    def form(u, v, seite):
        z = P[0, 0] + (P[-1, 0] - P[0, 0]) * (.5 - .5 * math.cos(PI * v))
        w, o, b = (float(np.interp(z, P[:, 0], P[:, i])) for i in (1, 2, 3))
        m = o * .35 + b * .65
        a = PI * u
        return (math.cos(a) * w * seite, m + math.sin(a) * ((o - m) if seite > 0 else (b - m)), z)
    t.fl(lambda u, v: form(u, 1 - v, 1), nu, nz, 'misc', ur, vr, MATT, 1)
    t.fl(lambda u, v: form(u, 1 - v, -1), nu, nz, 'misc', ur, vr, MATT, 2)


def flosse(t, P, platz=3, dick=(0, 0, 0)):
    """flache Flosse, beidseitig"""
    P = np.array(P, float)
    n = np.cross(P[1] - P[0], P[2] - P[0]); n = n / np.linalg.norm(n)
    m = P - P.min(0)
    i, j = np.argsort(-m.max(0))[:2]
    u, v = m[:, i] / max(1e-6, m[:, i].max()) * .4 + .04, m[:, j] / max(1e-6, m[:, j].max()) * .4 + .54
    F = [(0, k, k + 1) for k in range(1, len(P) - 1)]
    for q in (1, -1):
        t.add([tuple(p + n * .002 * q) for p in P], uvc('misc', list(u), list(v)), F if q > 0 else [f[::-1] for f in F], MATT, platz, [tuple(n * q)] * len(P))


def auge(t, x, y, z, r):
    for q in (1, -1):
        t.dreh([(0, r), (r * .8, r * .5), (r, 0), (r * .7, -r * .6)], 'misc', 7, c=(q * x, y, z), wdh=1, stoff=METALL, platz=0)


def fisch(hoch=1.0, breit=1.0, bart=False):
    def f():
        t = Teil()
        h, b = hoch, breit
        leib(t, [(-.15, .006, .018 * h, -.016 * h), (-.10, .018 * b, .034 * h, -.032 * h), (-.02, .036 * b, .066 * h, -.056 * h), (.06, .042 * b, .066 * h, -.056 * h), (.12, .032 * b, .042 * h, -.040 * h), (.155, .014 * b, .016 * h, -.018 * h), (.165, .002, .002, -.004)])
        flosse(t, [(0, .05 * h, .06), (0, .055 * h, -.07), (0, .085 * h, -.075), (0, .115 * h, -.01), (0, .10 * h, .03)])
        flosse(t, [(0, -.045 * h, -.02), (0, -.025 * h, -.10), (0, -.075 * h, -.085)])
        for q in (1, -1):
            flosse(t, [(q * .036 * b, -.012, .075), (q * .075 * b, -.040, .005), (q * .040 * b, -.032, .03)])
            if bart:
                t.rohr([(q * .018, -.02, .15), (q * .07, -.05, .17), (q * .11, -.045, .12)], [.004, .001, .001][:3], n=3)
        auge(t, .030 * b, .014 * h, .115, .010)
        return t
    return f


def schwanz(h=1.0):
    """Schwanzflosse, Gelenk im Ursprung"""
    def f():
        t = Teil()
        flosse(t, [(0, 0, .012), (0, .012 * h, 0), (0, .075 * h, -.085), (0, .030 * h, -.062), (0, 0, -.048), (0, -.030 * h, -.062), (0, -.070 * h, -.085), (0, -.012 * h, 0)])
        return t
    return f


T['fisch'], T['fischhoch'], T['wels'] = fisch(), fisch(1.55, .8), fisch(.8, 1.5, True)
T['schwanz'] = schwanz()


def hai():
    t = Teil()
    leib(t, [(-.95, .02, -.24, -.30), (-.70, .06, -.20, -.33), (-.25, .17, -.12, -.42), (.20, .22, -.09, -.46), (.55, .19, -.12, -.44), (.80, .11, -.19, -.37), (.95, .03, -.25, -.31), (.98, .002, -.275, -.285)], 22, 16, True)
    flosse(t, [(0, -.12, .24), (0, -.13, -.10), (0, .10, -.14), (0, .19, -.10), (0, .10, .02)], 1)
    flosse(t, [(0, -.20, -.58), (0, -.22, -.70), (0, -.13, -.72)], 1)
    for q in (1, -1):
        flosse(t, [(q * .17, -.36, .36), (q * .62, -.50, -.02), (q * .50, -.46, .02), (q * .19, -.37, .14)], 1)
        flosse(t, [(q * .07, -.32, -.40), (q * .20, -.40, -.56), (q * .06, -.32, -.52)], 1)
        for i in range(5):                                                       # Kiemen
            flosse(t, [(q * (.20 - i * .003), -.20, .50 - i * .035), (q * (.205 - i * .003), -.32, .49 - i * .035), (q * (.20 - i * .003), -.20, .492 - i * .035)], 0)
    auge(t, .135, -.21, .72, .020)
    return t


def haischwanz():
    t = Teil()
    flosse(t, [(0, 0, .05), (0, .03, 0), (0, .34, -.30), (0, .28, -.30), (0, .02, -.13), (0, -.17, -.17), (0, -.03, 0)], 1)
    return t


def wal():
    t = Teil()
    leib(t, [(-2.35, .10, .12, -.10), (-1.7, .26, .22, -.22), (-.8, .62, .50, -.55), (.2, .92, .68, -.85), (1.1, .94, .66, -.86), (1.8, .72, .50, -.66), (2.3, .34, .26, -.34), (2.48, .02, .02, -.06)], 26, 20, True)
    flosse(t, [(0, .54, -.85), (0, .38, -1.25), (0, .70, -1.28), (0, .66, -1.12)], 1)
    for q in (1, -1):
        flosse(t, [(q * .80, -.35, 1.15), (q * 1.45, -.72, .75), (q * 1.95, -.95, .10), (q * 1.75, -.88, .10), (q * 1.15, -.60, .45), (q * .82, -.42, .65)], 1)
        t.rohr([(q * .10, -.08, 2.47), (q * .45, -.16, 2.18), (q * .76, -.10, 1.75), (q * .90, -.22, 1.35)], [.02, .03, .03, .01], (0, 1), n=5, stoff=MATT, platz=2)
        for i in range(7 if FEIN else 3):                                          # Kehlfurchen
            k = i * (1 if FEIN else 2)
            t.rohr([(q * (.05 + k * .10), -.40 - .05 * (6 - k) / 6, 2.12 - k * .05), (q * (.06 + k * .125), -.87 + k * k * .010, 1.2), (q * (.05 + k * .12), -.86 + k * k * .012, .1)], [.012, .022, .006], (0, 0), n=4, stoff=MATT, platz=0)
    auge(t, .86, -.10, 1.40, .045)
    return t


def fluke():
    t = Teil()
    for q in (1, -1):
        flosse(t, [(0, 0, .10), (q * .12, .02, .05), (q * .75, .05, -.35), (q * 1.05, .03, -.72), (q * .60, .02, -.62), (q * .15, .0, -.52), (0, 0, -.42)], 1)
    return t


T['hai'], T['haischwanz'], T['wal'], T['fluke'] = hai, haischwanz, wal, fluke


def ortstor(art='holz'):
    """Tor im Ortsring, lichte Weite 2,9, läuft entlang x; Platz 1 Holz/Stein, 2 Balken, 3 Dach"""
    t = Teil()
    if art == 'holz':
        for q in (1, -1):
            t.balken((q * 1.62, -.4, 0), (q * 1.62, 3.0, 0), .30, .30, 2, up=(0, 0, 1), enden=False, krumm=.008)
            for z in (.50, -.50):                                                 # Streben nach vorn und hinten
                t.balken((q * 1.62, -.2, z * 1.5), (q * 1.62, 1.55, z * .22), .15, .15, 2, up=(1, 0, 0), enden=False)
            t.balken((q * 1.62, 1.75, 0), (q * .95, 2.52, 0), .14, .14, 2, up=(0, 0, 1), enden=False)
            for y in (.55, 1.9):                                                   # Eisenbänder
                t.block((q * 1.62, y, 0), (.325, .07, .325), 'misc', 0, stoff=METALL, fase=.01, k=8, sicht='xXzZ')
        for z in (.17, -.17):
            t.balken((-2.05, 2.62, z), (2.05, 2.62, z), .13, .24, 2, up=(0, 1, 0))
        t.balken((-1.9, 3.02, 0), (1.9, 3.02, 0), .16, .16, 2)
    else:
        feld = 'quader' if art == 'stein' else 'lehm'
        for q in (1, -1):
            t.block((q * 1.72, 1.505, 0), (.62, 2.28, .92), feld, 1, fase=.03, k=1.6 if art == 'stein' else 3.2, sicht='xXzZ')
            t.block((q * 1.72, -.05, 0), (.74, .8, 1.04), feld, 1, fase=.03)
            t.block((q * 1.72, 2.72, 0), (.76, .12, 1.06), feld, 1, fase=.03)
        for z in (.26, -.26):
            t.balken((-1.5, 2.55, z), (1.5, 2.55, z), .16, .22, 2, enden=False)
    # Schindeldach entlang x
    nx, r = (12, 5) if FEIN else (4, 2)
    L, B, y0, y1 = 2.2, .78, 2.86, 3.36
    n = np.array([0, B, y1 - y0]) / math.hypot(B, y1 - y0)
    for q in (1, -1):
        for i in range(r):
            a, b = i / r, (i + 1) / r + .04
            h = .03
            for j in range(4 if FEIN else 2):
                m = 4 if FEIN else 2
                x0, x1 = -L + 2 * L * j / m, -L + 2 * L * (j + 1) / m
                P = lambda x, k, d: (x, y1 + (y0 - y1) * k + n[1] * d, q * (B * k + n[2] * d))
                E = [P(x0 if q > 0 else x1, a, .01), P(x0 if q > 0 else x1, b, h), P(x1 if q > 0 else x0, b, h), P(x1 if q > 0 else x0, a, .01)]
                t.quad(E, 'schindel', (0, .999), (i / 7, (i + 1) / 7), None, 3)
        E = [(-L, y1 - .03, 0), (-L, y0 - .03, q * B), (L, y0 - .03, q * B), (L, y1 - .03, 0)]
        t.quad(E[::-1] if q > 0 else E, 'bretter', (0, .99), (0, .5), HOLZ, 2)
        for x in (-L, L):
            t.balken((x, y1 + .0, 0), (x, y0 - .02, q * (B + .02)), .05, .12, 2, up=(0, 1, 0), enden=False)
        t.balken((-L, y0 + .0, q * B), (L, y0 + .0, q * B), .05, .07, 2)
    t.balken((-L - .04, y1 + .045, 0), (L + .04, y1 + .045, 0), .15, .09, 2)
    # Ortsschild an Ketten
    for q in (1, -1):
        t.rohr([(q * .42, 2.52, 0), (q * .42, 2.22, 0)], .012, n=4)
    t.block((0, 2.03, 0), (1.12, .275, .06), 'bretter', 0, stoff=HOLZ, fase=.012)
    for y in (1.86, 2.20):
        t.block((0, y, 0), (1.18, .05, .085), 'balken', 2, fase=.01)
    # Fackeln in Eisenhaltern
    for q in (1, -1):
        for z in (1, -1):
            zf = z * (.16 if art == 'holz' else .47)
            t.rohr([(q * 1.62, 1.72, zf), (q * 1.62, 1.66, zf + z * .16), (q * 1.62, 1.78, zf + z * .20)], .014, n=4)
            t.balken((q * 1.62, 1.55, zf + z * .16), (q * 1.62, 2.02, zf + z * .24), .055, .055, 2, up=(1, 0, 0), enden=False, seg=1)
            t.dreh([(.05, 2.09), (.062, 2.04), (.045, 1.96)], 'misc', 8, c=(q * 1.62, 0, zf + z * .24), wdh=1, stoff=METALL, platz=0)
    return t


T['tor_holz'], T['tor_stein'], T['tor_lehm'] = (lambda: ortstor('holz')), (lambda: ortstor('stein')), (lambda: ortstor('lehm'))


# ---------------------------------------------------------------- Innenräume: Böden, Wände, Türrahmen
IH = 2.12                                                                       # Wandhöhe innen


def dielen(art):
    """Holzdielen in x-Richtung, eine Kachel. Jede zweite Reihe stößt in der Mitte der Kachel, so läuft der Boden über Kacheln weiter. 1, 2, 3 drei Holztöne"""
    t = Teil(); n = 5; b = 1 / n
    for i in range(n):
        z0 = -.5 + i * b; halb = (i + art) % 2
        for x0, x1 in ((-.5, 0), (0, .5)) if halb else ((-.5, .5),):
            r = np.random.default_rng(i * 17 + (0 if halb else art * 5)); v0 = r.uniform(0, .72); u0 = 0 if not halb else (.5 if x0 < 0 else 0)
            pl = 1 + (i * 2 + art + (1 if halb and x0 >= 0 else 0)) % 3
            f = .008 if FEIN else 0; h = r.uniform(-.0035, .0015) if FEIN else 0
            e0, e1 = (0 if halb and x0 < 0 else f), (0 if halb and x0 >= 0 else f)
            a, c, p, q = x0 + e0, x1 - e1, z0 + f, z0 + b - f
            U = lambda x, z: (u0 + (x - x0), v0 + (z - z0) * 1.15)
            E = [(a, h, p), (a, h, q), (c, h, q), (c, h, p)]
            t.add(E, uvc('balken', [U(x, z)[0] for x, _, z in E], [U(x, z)[1] for x, _, z in E]), [(0, 1, 2), (0, 2, 3)], HOLZ, pl)
            if FEIN:                                                            # Fugen
                for A, B_ in (((a, q), (c, q)), ((c, p), (a, p))):
                    s = 1 if A[1] > p + .01 else -1
                    G = [(A[0], h, A[1]), (A[0], -.022, A[1] + s * f), (B_[0], -.022, B_[1] + s * f), (B_[0], h, B_[1])]
                    t.add(G, uvc('balken', [.1, .1, .6, .6], [v0, v0 + .02, v0 + .02, v0]), [(0, 1, 2), (0, 2, 3)], HOLZ, pl)
                for x, s in ((a, -1), (c, 1)):
                    if (s < 0 and e0) or (s > 0 and e1):
                        G = [(x, h, p), (x + s * f, -.022, p), (x + s * f, -.022, q), (x, h, q)]
                        t.add(G if s < 0 else G[::-1], uvc('balken', [.1, .12, .12, .1], [v0, v0, v0 + .2, v0 + .2]), [(0, 1, 2), (0, 2, 3)], HOLZ, pl)
    return t


for _i in range(2):
    T['dielen%d' % _i] = lambda i=_i: dielen(i)


def altdielen(i, j):
    """Alte Dielen in x-Richtung: drei ungleich breite, drei Kacheln lange Bretter je Kachel, leicht verzogen, mit Fugen und Nägeln.
    Das Muster wiederholt sich nach 6 Kacheln in x und 2 in z, i und j sind die Kachel darin. 1, 2, 3 drei Holztöne, abgetreten und dunkler im Wechsel"""
    t = Teil(); br = ((.37, .29, .34), (.31, .38, .31))[j]; z = -.5; n = 4 if FEIN else 1
    for b, w in enumerate(br):
        off = (0, 2, 1)[(b + j) % 3]; L = (i + off) % 3; seg = ((i + off) // 3) % 2; r = np.random.default_rng(100 * j + 10 * b + seg)
        pl, v0, h0 = 1 + (b + 2 * j + 2 * seg + (b * seg)) % 3, r.uniform(0, .58), r.uniform(-.012, .004) if FEIN else 0
        ph, am = r.uniform(0, 6), .009 if FEIN else 0
        rand = lambda x, q: am * math.sin((x + i) * TAU / 3 * (2 + q) + ph + q * 2)     # wellige Kanten, laufen über die Kacheln weiter
        x0, x1 = -.5 + (.012 if L == 0 and FEIN else 0), .5 - (.012 if L == 2 and FEIN else 0); X = np.linspace(x0, x1, n + 1); f = .011 if FEIN else 0
        h = lambda x: h0 + (.006 * math.sin((x + .5 + L) / 3 * PI + ph) if FEIN else 0)
        va = [(x, h(x), z + f + rand(x, 0)) for x in X]; vb = [(x, h(x), z + w - f + rand(x, 1)) for x in X]
        uv = lambda P: uvc('balken', [(x + .5) for x, _, _ in P], [v0 + (c - z) * 1.0 for _, _, c in P])
        for k in range(n):
            E = [va[k], vb[k], vb[k + 1], va[k + 1]]; t.add(E, uv(E), [(0, 1, 2), (0, 2, 3)], HOLZ, pl)
            if FEIN:
                for A, B_, s in ((vb[k], vb[k + 1], 1), (va[k + 1], va[k], -1)):
                    G = [A, (A[0], -.035, A[2] + s * f), (B_[0], -.035, B_[2] + s * f), B_]; t.add(G, uvc('balken', [.1, .1, .6, .6], [v0, v0 + .02, v0 + .02, v0]), [(0, 1, 2), (0, 2, 3)], HOLZ, pl)
        if FEIN:
            for x, s, an in ((x0, -1, L == 0), (x1, 1, L == 2)):
                if an:
                    for q in (.28, .72):                                        # zwei Nägel je Brettende
                        t.block((x - s * .07, h(x) + .001, z + w * q), (.022, .006, .022), 'misc', 0, sicht='Y')
        z += w
    return t


for _i in range(6):
    for _j in range(2):
        T['altdielen%d%d' % (_i, _j)] = lambda i=_i, j=_j: altdielen(i, j)


def platte(feld, n=1):
    def bau():
        t = Teil(); t.fl(lambda u, v: (-.5 + u, 0, -.5 + v), n, n, feld, platz=1)
        return t
    return bau


T['steinboden'], T['bruchboden'], T['fliesenboden'], T['kappe'] = platte('quader'), platte('bruch'), platte('fliesen'), platte('lehm')


def innenwand(art):
    """Wand eines Zimmers, eine Kachel breit, Vorderseite nach +z. 1 Fläche, 2 Holzleisten"""
    t = Teil(); o = (0, 1)
    if art == 'holz':                                                           # Täfelung: unten gerahmte Felder, oben Bretter
        t.quad([(-.5, IH, .0), (-.5, .92, .0), (.5, .92, .0), (.5, IH, .0)], 'bretter', o, (0, 1), None, 1)
        t.quad([(-.5, .92, .012), (-.5, .12, .012), (.5, .12, .012), (.5, .92, .012)], 'bretter', o, (.1, .8), None, 1)
        if FEIN:
            for x in (-.5, 0, .5):
                b = .05 if abs(x) > .4 else .09
                t.block((x - math.copysign(.025, x) * (abs(x) > .4), .52, .026), (b, .78, .03), 'balken', 2, fase=.007, sicht='xXZ')
            for y in (.17, .87):
                t.block((0, y, .024), (1, .10, .028), 'balken', 2, fase=.007, sicht='yYZ')
    else:                                                                       # Putz zwischen Balken
        t.wand(-.5, .5, 0, IH, lambda x, y: .007 * math.sin(x * TAU) * math.sin(y * 3), 'putz', 4 if FEIN else 1, 5 if FEIN else 1, platz=1)
        if art == 'balken':
            t.balken((0, .10, .02), (0, IH - .08, .02), .13, .07, 2, up=(1, 0, 0), enden=False, krumm=.008)
        elif art == 'strebe':
            t.balken((-.42, .14, .016), (.42, IH - .12, .016), .11, .05, 2, up=(0, 0, 1), enden=False, krumm=.012)
    t.block((0, .07, .03), (1, .14, .055), 'balken', 2, fase=.012, sicht='YZ')   # Fußleiste
    if art == 'holz':
        t.block((0, .94, .035), (1, .055, .075), 'balken', 2, fase=.012, sicht='yYZ')
    t.block((0, IH - .06, .04), (1, .13, .09), 'balken', 2, fase=.018, sicht='yYZ')
    return t


T['taefelwand'], T['putzwand0'], T['putzwand1'], T['putzwand2'] = (lambda: innenwand('holz')), (lambda: innenwand('glatt')), (lambda: innenwand('balken')), (lambda: innenwand('strebe'))


def eckholz():
    """Pfosten an vorspringenden Ecken"""
    t = Teil(); t.balken((0, 0, 0), (0, IH, 0), .13, .13, 1, up=(1, 0, 0), enden=False, krumm=.004)
    return t


def deckenbalken():
    """Balken unter der Zimmerdecke, eine Kachel lang in z, Mitte im Ursprung"""
    t = Teil(); t.balken((0, 0, -.5), (0, 0, .5), .17, .21, 1, enden=False, krumm=0)
    return t


T['deckenbalken'] = deckenbalken


# ---------- Beute, Beet und Fallen ----------
EIS = dict(ur=(.06, .44), vr=(.06, .44), stoff=METALL)


def beutel():
    """zugebundener Lederbeutel. 1 Leder, 2 Band und Siegel"""
    t = Teil(); prof = [(.075, .335), (.055, .30), (.040, .265), (.060, .235), (.125, .19), (.165, .12), (.150, .045), (.10, 0), (0, 0)]
    def f(u, v):
        x = v * (len(prof) - 1); i = min(int(x), len(prof) - 2); k = x - i
        r, y = [prof[i][j] * (1 - k) + prof[i + 1][j] * k for j in (0, 1)]
        a = u * TAU; r *= 1 + (.16 if y > .2 else .045) * math.sin(a * 7 + y * 5) * min(1, y * 8)
        return (math.sin(a) * r, y, math.cos(a) * r * .92)
    t.fl(f, 28, 16, 'lehm', (0, 1), (0, .8), MATT, 1)
    t.rohr([(math.sin(i * TAU / 10) * .048, .265, math.cos(i * TAU / 10) * .046) for i in range(11)], .012, n=5, platz=2, stoff=MATT)
    t.rohr([(.02, .265, .045), (.045, .20, .115), (.05, .13, .165)], .008, n=4, platz=2, stoff=MATT)
    t.rohr([(.05, .125, .160), (.052, .125, .178)], [.030, .028], n=9, platz=2, stoff=MATT)
    return t


def muenze(t, p, n, r=.038, k=9, platz=1, rs=None):
    """Münze: gewölbte Scheibe mit Rand, Mitte p, Richtung n"""
    n = Vector(n).normalized(); a = n.cross(Vector((1, 0, 0))).normalized(); b = n.cross(a); p = Vector(p); K = [a * math.cos(i * TAU / k) + b * math.sin(i * TAU / k) for i in range(k)]
    P = [tuple(p + n * .006)] + [tuple(p + d * r * .86 + n * .008) for d in K] + [tuple(p + d * r - n * .004) for d in K]
    U = [.75] + [.75 + .1 * math.cos(i * TAU / k) for i in range(k)] * 2; V = [.25] + [.25 + .1 * math.sin(i * TAU / k) for i in range(k)] * 2
    F = [(0, 1 + i, 1 + (i + 1) % k) for i in range(k)] + [q for i in range(k) for q in ((1 + i, 1 + k + i, 1 + (i + 1) % k), (1 + (i + 1) % k, 1 + k + i, 1 + k + (i + 1) % k))]
    t.add(P, uvc('misc', U, V), F, METALL, platz)


def muenzen():
    """kleiner Haufen Münzen"""
    t = Teil(); r = np.random.default_rng(4)
    for i in range(17):
        a, d = r.uniform(0, TAU), .17 * math.sqrt(i / 17); y = .012 + max(0, .055 - d * .35) * r.uniform(.3, 1.2); k = r.uniform(-.35, .35, 2) * (d > .05)
        n = Vector((k[0], 1, k[1])).normalized() * .007; p = Vector((math.cos(a) * d, y, math.sin(a) * d))
        muenze(t, p, n, .042)
    return t


def beet():
    """frisch gehacktes Beet mit drei Furchen, eine Kachel. 1 Erde"""
    t = Teil(); r = np.random.default_rng(6); W = r.uniform(-1, 1, (15, 19))
    def f(u, v):
        i, j = min(14, int(round(v * 14))), min(18, int(round(u * 18))); rand = min(1, min(u, 1 - u, v, 1 - v) * 9)
        return (-.49 + u * .98, -.03 + rand * (.055 + .035 * math.cos(v * 3 * TAU + PI) + .014 * W[i][j]), -.49 + v * .98)
    t.fl(f, 18, 14, 'lehm', (0, 1), (0, 1), MATT, 1)
    return t


def moehre():
    """Möhre im Boden: Laub und orangefarbener Kopf. 1 Laub, 2 Möhre"""
    t = Teil(); r = np.random.default_rng(3)
    t.dreh([(0, .055), (.022, .052), (.036, .030), (.034, -.03)], 'lehm', 9, stoff=MATT, platz=2)
    for i in range(9 if FEIN else 5):
        a = i * 2.4; h, w = r.uniform(.17, .27), r.uniform(.06, .13); P = [(0, .045, 0), (math.cos(a) * w * .4, .045 + h * .6, math.sin(a) * w * .4), (math.cos(a) * w, .045 + h, math.sin(a) * w)]
        t.rohr(P, [.006, .005, .002], n=3, platz=1, stoff=MATT)
        for k in range(5 if FEIN else 2):
            q = .45 + .14 * k; c = np.array(P[1]) * (1 - q) + np.array(P[2]) * q; s = .030 * (1.2 - q * .5)
            for m in (-1, 1):
                b = a + m * 1.3; e = c + np.array([math.cos(b) * s, .012, math.sin(b) * s]); z = np.array([-math.sin(b), .4, math.cos(b)]) * .011
                t.quad([tuple(c - z), tuple(e - z), tuple(e + z), tuple(c + z)], 'lehm', (.2, .3), (.2, .3), MATT, 1)
    return t


def lochplatte(n, r0, w):
    """Steinplatte mit n x n Löchern, aus denen etwas kommt. 1 Stein"""
    def bau():
        t = Teil(); t.block((0, .012, 0), (w, .05, w), 'quader', 1, STEIN, k=1.6, fase=.02, sicht='xXYzZ')
        for i in range(n):
            for j in range(n):
                q = w * .32; x, z = ((i / (n - 1) - .5) * 2 * q, (j / (n - 1) - .5) * 2 * q)
                t.rohr([(x, .037, z), (x, .041, z)], [r0, r0 * .9], n=8, platz=0)
        return t
    return bau


def stacheln():
    """neun geschmiedete Spitzen, Höhe 1, zum Strecken. 1 Eisen"""
    t = Teil(); r = np.random.default_rng(8)
    for i in range(3):
        for j in range(3):
            x, z = (i - 1) * .27, (j - 1) * .27
            t.rohr([(x, 0, z), (x, .62, z), (x + r.uniform(-.01, .01), r.uniform(.88, 1.), z)], [.036, .030, .002], n=6, platz=1)
    return t


def rost():
    """rundes Eisengitter über einem Schacht. 1 Eisen"""
    t = Teil()
    t.rohr([(0, .006, 0), (0, .010, 0)], [.30, .29], n=16, platz=2)
    t.rohr([(math.sin(i * TAU / 16) * .31, .022, math.cos(i * TAU / 16) * .31) for i in range(17)], .028, n=5, platz=1)
    for i in range(-2, 3):
        L = math.sqrt(.31 ** 2 - (i * .11) ** 2)
        t.rohr([(i * .11, .028, -L), (i * .11, .028, L)], .014, n=5, platz=1); t.rohr([(-L, .020, i * .11), (L, .020, i * .11)], .010, n=4, platz=1)
    return t


def druckplatte():
    """lose Steinplatte in einem Rahmen. 1 Platte, 2 Fuge"""
    t = Teil(); t.quad([(-.36, .006, -.36), (-.36, .006, .36), (.36, .006, .36), (.36, .006, -.36)], 'lehm', (0, .5), (0, .5), MATT, 2)
    t.block((0, .03, 0), (.62, .06, .62), 'quader', 1, STEIN, k=2., fase=.03, sicht='xXYzZ')
    return t


def bruchplatte():
    """rissige Platte über einer Grube. 1 Platte, 2 Risse"""
    t = Teil(); t.quad([(-.46, .004, -.46), (-.46, .004, .46), (.46, .004, .46), (.46, .004, -.46)], 'lehm', (0, .5), (0, .5), MATT, 2)
    r = np.random.default_rng(12); K = [(-.45, -.45), (-.05, -.45), (.45, -.45), (.45, .02), (.45, .45), (.08, .45), (-.45, .45), (-.45, -.06)]; m = np.array([.04, -.05])
    for i in range(8):
        D = np.array([m, K[(i + 1) % 8], K[i]]); c = D.mean(0); D = c + (D - c) * .90; y = .018 + r.uniform(0, .014)
        P = [(x, y, z) for x, z in D]; N = [(x, -.01, z) for x, z in c + (D - c) * 1.03]
        t.add(P + N, uvc('quader', [p[0] * .5 + .5 for p in P + N], [p[2] * .5 + .5 for p in P + N]), [(0, 1, 2), (0, 3, 4), (0, 4, 1), (1, 4, 5), (1, 5, 2), (2, 5, 3), (2, 3, 0)], STEIN, 1)
    return t


def pendelklinge():
    """Axtklinge am Balken, Aufhängung im Ursprung, hängt 2.3 nach unten, schwingt in x. 1 Stange, 2 Klinge"""
    t = Teil(); t.balken((0, 0, 0), (0, -1.75, 0), .07, .07, 1, up=(1, 0, 0), krumm=0)
    for y in (-1.70, -1.45):
        t.block((0, y, 0), (.11, .05, .11), 'misc', 2, METALL, k=.3, fase=.01)
    def f(q):
        def g(u, v):
            a = (u - .5) * 2.1; r = .16 + v * .42 * (1 - .25 * abs(u - .5) * 2); d = .030 * (1 - v) ** .8
            return (math.sin(a) * r * (1 if q > 0 else 1), -1.62 - math.cos(a) * r, q * d)
        return g
    t.fl(f(1), 16, 5, 'misc', platz=2, **EIS)
    h = f(-1); t.fl(lambda u, v: h(1 - u, v), 16, 5, 'misc', platz=2, **EIS)
    return t


def fangeisen(zu):
    """Bärenfalle offen oder zugeschnappt. 1 Eisen"""
    def bau():
        t = Teil(); R = .34
        t.rohr([(-R - .16, .02, 0), (R + .16, .02, 0)], .022, n=5, platz=1); t.rohr([(0, .025, 0), (0, .035, 0)], [.11, .10], n=10, platz=1)
        for q in (-1, 1):
            w = 1.25 if zu else .10; B_ = lambda a: (math.cos(a) * R, .03 + math.sin(a) * R * math.sin(w), q * (.02 + math.sin(a) * R * math.cos(w)))
            t.rohr([B_(PI * i / 12) for i in range(13)], .017, n=5, platz=1)
            for i in range(1, 10):
                p = np.array(B_(PI * i / 10)); d = np.array([0, .01, -q * .085]) if zu else np.array([0, .095, -q * .02])
                t.rohr([tuple(p), tuple(p + d)], [.017, .002], n=4, platz=1)
        for q in (-1, 1):
            t.rohr([(q * .50 + .035 * math.sin(i * TAU / 8), .025, .06 * math.cos(i * TAU / 8)) for i in range(9)], .012, n=4, platz=1)
        return t
    return bau


def pfeil():
    """Pfeil, Mitte im Ursprung, Spitze nach +z, 0.62 lang. 1 Schaft, 2 Spitze, 3 Federn"""
    t = Teil(); t.balken((0, 0, -.30), (0, 0, .24), .016, .016, 1, krumm=0)
    t.rohr([(0, 0, .235), (0, 0, .25), (0, 0, .33)], [.010, .026, .001], n=4, platz=2)
    for i in range(3):
        a = i * TAU / 3; c, s = math.cos(a), math.sin(a)
        for P in ([(c * .006, s * .006, -.28), (c * .045, s * .045, -.30), (c * .040, s * .040, -.19), (c * .006, s * .006, -.14)],):
            t.quad(P, 'lehm', (.1, .3), (.1, .3), MATT, 3); t.quad(P[::-1], 'lehm', (.1, .3), (.1, .3), MATT, 3)
    return t


def dornen():
    """Dornengestrüpp über zwei mal zwei Kacheln. 1 Ranke, 2 Dorn"""
    t = Teil(); r = np.random.default_rng(21)
    for i in range(15 if FEIN else 8):
        a, d = r.uniform(0, TAU), .85 * math.sqrt(r.random()); x, z = math.cos(a) * d, math.sin(a) * d; b, L, h = r.uniform(0, TAU), r.uniform(.45, .85), r.uniform(.14, .42)
        P = [(x + math.cos(b + .5 * q) * L * (q - .5), h * math.sin(PI * q) + .01, z + math.sin(b + .5 * q) * L * (q - .5)) for q in np.linspace(0, 1, 8)]
        t.rohr(P, .022, n=5, platz=1, stoff=HOLZ)
        for p in P[1:-1]:
            for _ in range(2 if FEIN else 1):
                e = r.uniform(-1, 1, 3) * .085; e[1] = abs(e[1]) + .02
                t.rohr([p, tuple(np.array(p) + e)], [.013, .001], n=3, platz=2, stoff=HOLZ)
    return t


def steinbrocken():
    """einzelner Felsbrocken, Halbmesser etwa 0.3, Mitte im Ursprung. 1 Stein"""
    t = Teil(); r = np.random.default_rng(5); E = [Vector(v).normalized() for v in r.normal(size=(16, 3))]; D = r.uniform(.21, .30, 16)
    def f(u, v):
        n = Vector((math.sin(PI * v) * math.sin(u * TAU), math.cos(PI * v), math.sin(PI * v) * math.cos(u * TAU)))
        return tuple(n * min([d / max(.05, n.dot(e)) for e, d in zip(E, D) if n.dot(e) > .05] + [.34]))
    t.fl(f, 24, 14, 'bruch', (.1, .5), (.1, .4), STEIN, 1)
    return t


def schwimmer():
    """Angelschwimmer. 1 rot, 2 hell"""
    t = Teil(); t.dreh([(0, .13), (.012, .13), (.012, .07), (.045, .045), (.055, .01)], 'lehm', 10, stoff=GLASUR, platz=1); t.dreh([(.055, .01), (.040, -.03), (0, -.06)], 'lehm', 10, stoff=GLASUR, platz=2)
    return t


def goldhaufen(seed):
    """eine Kachel Goldschatz: Münzen, Barren, ein Kelch. 1 Gold"""
    def bau():
        t = Teil(); r = np.random.default_rng(seed); n = 95 if FEIN else 34; W = r.uniform(0, 1, (9, 9))
        H = lambda x, z: .21 * (1 - (x * x + z * z) * 4.6)
        t.fl(lambda u, v: (u * 1.08 - .54, H(u * 1.08 - .54, v * 1.08 - .54) - .012 + .012 * W[int(v * 8)][int(u * 8)], v * 1.08 - .54), 8, 8, 'misc', (.56, .94), (.06, .44), MATT, 2)
        for i in range(n):
            w, d = r.uniform(0, TAU), .47 * math.sqrt(r.random()); x, z = math.cos(w) * d, math.sin(w) * d; q = Vector((r.uniform(-.5, .5) + x, 1, r.uniform(-.5, .5) + z)).normalized() * .007; p = Vector((x, H(x, z) + .012, z))
            muenze(t, p, q, .040, 7 if FEIN else 5)
        for i in range(2):
            x, z = r.uniform(-.35, .35, 2); t.block((x, H(x, z) + .03, z), (.17, .05, .075), 'misc', 1, METALL, k=.2, fase=.012, yaw=r.uniform(0, 3))
        x, z = r.uniform(-.25, .25, 2); y = H(x, z)
        t.rohr([(x, y - .01, z), (x, y + .01, z), (x, y + .03, z), (x, y + .09, z), (x, y + .12, z), (x, y + .20, z)], [.055, .05, .014, .012, .05, .062], quad4=(1, 0), n=10, platz=1)
        return t
    return bau


def wasser(t, r, y, n=16, c=(0, 0, 0)):
    """runde Wasserfläche: nur das Eisen-Viertel von misc, das spiegelt grau und blau (quer übers Feld wäre die halbe Fläche golden)"""
    if not FEIN:
        n = max(6, n // 2)
    P = [(c[0], c[1] + y, c[2])] + [(c[0] + math.sin(i * TAU / n) * r, c[1] + y, c[2] + math.cos(i * TAU / n) * r) for i in range(n)]
    t.add(P, uvc('misc', [.25] + [.25 + .18 * math.sin(i * TAU / n) for i in range(n)], [.25] + [.25 + .18 * math.cos(i * TAU / n) for i in range(n)]), [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], GLAS)


def springbrunnen():
    """zweistöckiger Zierbrunnen, 1.7 hoch. 1 Stein"""
    t = Teil()
    t.dreh([(.16, 1.02), (.10, .98), (.09, .50), (.17, .40), (.30, .30), (.34, -.30)], 'quader', 16, wdh=2, platz=1, stoff=STEIN)
    for R, y in ((.62, .62), (.36, 1.12)):
        t.dreh([(R * .86, y - .02), (R * .92, y + .05), (R, y + .05), (R, y), (R * .72, y - .11), (.10, y - .17)], 'quader', 22 if FEIN else 12, wdh=3, platz=1, stoff=STEIN)
        wasser(t, R * .88, y)
    t.dreh([(0, 1.52), (.05, 1.49), (.09, 1.42), (.05, 1.34), (.045, 1.22), (.09, 1.10)], 'quader', 12, wdh=1, platz=1, stoff=STEIN)
    return t


T.update(goldhaufen0=goldhaufen(31), goldhaufen1=goldhaufen(32), springbrunnen=springbrunnen)
T.update(dornen=dornen, steinbrocken=steinbrocken, schwimmer=schwimmer)
T.update(beutel=beutel, muenzen=muenzen, beet=beet, moehre=moehre, stachelplatte=lochplatte(3, .05, .88), stacheln=stacheln, rost=rost, druckplatte=druckplatte, bruchplatte=bruchplatte, pendelklinge=pendelklinge, falle_auf=fangeisen(0), falle_zu=fangeisen(1), pfeil=pfeil)


def tuerrahmen():
    """offener Türrahmen, 1 breit, Mitte im Ursprung, Durchgang in z. 1 Holz, 2 Schwelle"""
    t = Teil()
    for q in (-1, 1):
        t.balken((q * .44, 0, 0), (q * .44, 1.78, 0), .13, .20, 1, up=(1, 0, 0), enden=False, krumm=.004)
        t.block((q * .44, .09, 0), (.17, .18, .25), 'balken', 1, fase=.014)
    t.balken((-.56, 1.84, 0), (.56, 1.84, 0), .15, .24, 1, krumm=.006)
    t.block((0, .012, 0), (.78, .05, .34), 'quader', 2, fase=.012, sicht='zZY')
    return t


def fussmatte():
    """geflochtene Strohmatte mit Fransen"""
    t = Teil(); w, d = .33, .23
    t.fl(lambda u, v: (-w + 2 * w * u, .012 + .004 * math.sin(u * 40) * math.sin(v * 30), -d + 2 * d * v), 6, 4, 'stroh', (.05, .9), (.40, .60), platz=1)
    if FEIN:
        for q in (-1, 1):
            for i in range(14):
                z = -d + (i + .5) / 14 * 2 * d + rng.uniform(-.006, .006); L = rng.uniform(.04, .07)
                t.quad([(q * w, .012, z - .006), (q * (w + L), .004, z - .004), (q * (w + L), .004, z + .004), (q * w, .012, z + .006)][::-q], 'stroh', (.1, .2), (.45, .5), None, 1)
    return t


T['eckholz'], T['tuerrahmen'], T['fussmatte'] = eckholz, tuerrahmen, fussmatte

if __name__ == '__main__':
    ziel = sys.argv[1]
    nur = sys.argv[2:]
    vb, ib, rg, nv, ni = [], [], {}, 0, 0
    for k, f in [(k + e, f) for k, f in T.items() for e in ('', '_1')]:
        if nur and k not in nur:
            continue
        FEIN = k[-2:] != '_1'
        rng = np.random.default_rng(sum(map(ord, k.replace('_1', ''))))
        P, N, TT, U, G, F, a = f().fertig(boden=0 if k.replace('_1', '') in ('brunnen', 'fass', 'fasswasser', 'kiste', 'marktstand', 'backofen', 'esse', 'amboss', 'karren', 'heuballen', 'holzstoss', 'zaunpfahl', 'krug', 'waffenstaender', 'truhe', 'briefkasten') else None)
        assert np.abs(P).max() < SC, k
        A = np.zeros(len(P), dtype=[('p', '<i2', 3), ('g', '<u2'), ('n', 'i1', 3), ('a', 'u1'), ('t', 'i1', 4), ('u', '<u2', 2)])
        A['p'], A['g'], A['n'], A['a'], A['t'], A['u'] = np.round(P / SC * 32767), G, np.round(N * 127), np.round(np.clip(a, 0, 1) * 255), np.round(np.c_[TT[:, :3], TT[:, 3]] * 127), np.round(np.clip(U, 0, 1) * 65535)
        rg[k] = [ni, len(F) * 3, nv, len(P)]
        vb.append(A); ib.append(F.ravel()); nv += len(P); ni += len(F) * 3
        print(k, len(P), len(F), 'AO %.2f' % a.mean(), flush=True)
    h = json.dumps(dict(v=nv, i=ni, s=SC, r=rg), separators=(',', ':')).encode()
    h += b' ' * ((4 - len(h) % 4) % 4)
    open(ziel, 'wb').write(b'AKB1' + struct.pack('<I', len(h)) + h + np.concatenate(vb).tobytes() + np.concatenate(ib).astype('<u2').tobytes())
    print('fertig', nv, 'Punkte', ni // 3, 'Dreiecke')
