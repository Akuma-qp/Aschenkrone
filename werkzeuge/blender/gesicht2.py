# Kopf von mensch, frau, kleid, kleid_m neu aus dem freien Grundkörper (MPFB2/MakeHuman, CC0) in voller Auflösung: saubere Lider und Lippen,
# neue Gesichtszüge, Wimpern, Haut, Lippen, Brauen. Alles andere am Modell bleibt, wie es ist.
# Aufruf: python3 gesicht2.py QUELLE ZIEL [nur Netz: 1]   (QUELLE wie bei gesicht.py: Dateien nach export.py, gurt.py, saum.py)
import os, sys, json, struct, pickle
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mh
KOERPER = os.environ.get('KOERPER', '/mnt/project-files/grafik/koerper')
TYP = np.dtype([('p', '<i2', 3), ('r', '<i2'), ('n', 'i1', 4), ('t', 'i1', 4), ('u', '<u2', 2), ('j', 'u1', 4), ('w', 'u1', 4)])
NB = 13380
gl = lambda a, lo, hi: (lambda t: t * t * (3 - 2 * t))(np.clip((a - lo) / (hi - lo), 0, 1))
gs = lambda d, s: np.exp(-(d / s) ** 2)
yup = lambda v: np.stack([v[..., 0], v[..., 2], -v[..., 1]], -1)
# Gesichtszüge als Zutaten des Grundkörpers. '*' = beide Seiten
ZUEGE = {
 'm': [('eyes/*-eye-scale-incr', .75), ('eyes/*-eye-corner2-up', .25), ('eyes/*-eye-bag-decr', .8), ('eyes/*-eye-push1-in', .2), ('expression/units/caucasian/eye-left-closure', .04), ('expression/units/caucasian/eye-right-closure', .04), ('eyebrows/eyebrows-trans-down', .6), ('eyebrows/eyebrows-trans-forward', .35),
       ('nose/nose-scale-horiz-decr', .35), ('nose/nose-hump-decr', .5), ('nose/nose-curve-concave', .15), ('nose/nose-point-up', .25), ('nose/nose-scale-depth-decr', .35), ('nose/nose-scale-vert-decr', .2),
       ('mouth/mouth-upperlip-volume-incr', .15), ('mouth/mouth-lowerlip-volume-incr', .2), ('mouth/mouth-upperlip-height-incr', .1), ('mouth/mouth-lowerlip-height-incr', .0), ('mouth/mouth-cupidsbow-incr', .4), ('mouth/mouth-trans-up', .1), ('mouth/mouth-angles-up', .35),
       ('chin/chin-prominent-incr', .3), ('chin/chin-width-incr', .15), ('cheek/*-cheek-bones-incr', .35), ('cheek/*-cheek-volume-decr', .3), ('head/head-fat-decr', .3)],
 'f': [('eyes/*-eye-scale-incr', 1.15), ('expression/units/caucasian/eye-left-closure', .06), ('expression/units/caucasian/eye-right-closure', .06), ('eyes/*-eye-corner2-up', .5), ('eyes/*-eye-bag-decr', .8), ('eyebrows/eyebrows-trans-down', .2), ('eyebrows/eyebrows-angle-up', .2),
       ('nose/nose-scale-horiz-decr', .25), ('nose/nose-hump-decr', .5), ('nose/nose-curve-concave', .3), ('nose/nose-point-up', .12), ('nose/nose-scale-depth-decr', .3), ('nose/nose-point-width-decr', .2),
       ('mouth/mouth-upperlip-volume-incr', .1), ('mouth/mouth-lowerlip-volume-incr', .05), ('mouth/mouth-upperlip-height-incr', .15), ('mouth/mouth-lowerlip-height-incr', .1), ('mouth/mouth-cupidsbow-incr', .5), ('mouth/mouth-scale-horiz-incr', .35), ('mouth/mouth-trans-up', .1), ('mouth/mouth-angles-up', .35),
       ('chin/chin-width-decr', .55), ('chin/chin-prominent-incr', .15), ('chin/chin-jaw-drop-decr', .3), ('cheek/*-cheek-bones-incr', .1), ('cheek/*-cheek-volume-incr', .2), ('head/head-fat-decr', .1), ('chin/chin-height-incr', .2)]}
ZUEGE.update(json.loads(os.environ.get('ZUEGE', '{}')))
_, VT, F, FT, G = mh.load_obj()
def maske(n):   # Bereich des Grundkörpers als Wert je Punkt
    im = np.array(Image.open(mh.D + f'textures/mpfb_{n}.jpg').convert('L')); o = np.zeros(NB)
    for a, t, g in zip(F, FT, G):
        if g == 'body':
            for i, k in zip(a, t): u, v = VT[k]; h, w = im.shape; o[i] = im[min(h - 1, int((1 - v) * (h - 1))), min(w - 1, int(u * (w - 1)))] / 255
    return o
MUND, LIPPE, LID = maske('inside-mouth'), maske('lips'), maske('eyelids')
def glatt(P, Q, n):   # Grenzfläche der Catmull-Clark-Unterteilung an den Punkten: nimmt die Kanten aus den großen Flächen, ohne mehr Dreiecke
    fz = P[Q].mean(1); e = np.concatenate([np.stack([Q[:, i], Q[:, (i + 1) % 4]], 1) for i in range(4)]); fi = np.tile(np.arange(len(Q)), 4); s = np.sort(e, 1); u, inv, cnt = np.unique(s, axis=0, return_inverse=True, return_counts=True); inv = inv.ravel(); rand = np.zeros(n, bool); rand[u[cnt == 1].ravel()] = True
    val = np.zeros(n); np.add.at(val, u.ravel(), 1); fs = np.zeros((n, 3)); fc = np.zeros(n)
    for i in range(4): np.add.at(fs, Q[:, i], fz); np.add.at(fc, Q[:, i], 1)
    es = np.zeros((n, 3)); np.add.at(es, u[:, 0], P[u[:, 1]]); np.add.at(es, u[:, 1], P[u[:, 0]]); v = np.maximum(val, 1)[:, None]; vi = np.maximum(fc, 1)[:, None]
    # Grenzpunkt: (n² v + 4 Σ Kantenpunkte + Σ Flächenpunkte) / (n (n + 5)), Kantenpunkte mit den Flächenpunkten gemischt
    K = (P[None, :] * 0)[0]; ep = np.zeros((len(u), 3)); np.add.at(ep, inv, fz[fi]); ep = (P[u[:, 0]] + P[u[:, 1]] + ep) / (2 + cnt[:, None]); np.add.at(K, u[:, 0], ep); np.add.at(K, u[:, 1], ep)
    v1 = (fs / vi + 2 * (es / v + P) / 2 + (v - 3) * P) / v; g = (v * v * v1 + 4 * K + fs) / (v * (v + 5)); o = np.where((rand | (fc == 0))[:, None], P, g); return o
def normalen(P, T):
    n = np.zeros_like(P); f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    for i in range(3): np.add.at(n, T[:, i], f)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
def zug(g, sc):
    V = np.zeros((19158, 3))
    for n, w in ZUEGE[g]:
        for s in ('lr' if '*' in n else 'x'): mh.target(V, n.replace('*', s), w)
    return mh.toB(V) * sc
def kopf(g):
    d = pickle.load(open(f"{KOERPER}/{'mensch' if g == 'm' else 'frau'}.pkl", 'rb')); B, W = d['B0'], d['WB']
    X = grund(g); print(g, 'Abstand zum alten Modell', np.abs(X[:NB] - B).max().round(5)); D = zug(g, 1. if g == 'm' else 1.06); hw = W[:, 3] + W[:, 4]; Q = np.array([a for a, k in zip(F, G) if k == 'body' and len(a) == 4]); c = B[Q].mean(1)
    # oben am Schädel nichts ändern, damit Haare und Helme passen
    halt = (1 - gl(B[:, 2], .868, .885))[:, None] * gl(-B[:, 1], -.02, .03)[:, None]; N = B + D[:NB] * halt
    gut = ~((hw[Q].mean(1) < .02) & ~((c[:, 2] > .60) & (np.abs(c[:, 0]) < .13))) & (c[:, 2] >= .575) & (MUND[Q].min(1) <= .75); Q = Q[gut]
    S = glatt(N, Q, NB); return dict(B=B, P=S, Q=Q, W=W, D=D, X=X + D, X0=X)
# Zutaten aus human.py (ältere Züge), darauf bauen Haare, Bärte und Helme auf
ALT = {'m': [('head/head-age-incr', .25), ('chin/chin-bones-incr', .35), ('cheek/l-cheek-bones-incr', .4), ('cheek/r-cheek-bones-incr', .4), ('nose/nose-curve-convex', .25), ('expression/units/caucasian/mouth-corner-puller', .42), ('mouth/mouth-lowerlip-volume-incr', .3), ('mouth/mouth-upperlip-volume-incr', .3), ('expression/units/caucasian/eye-left-opened-up', .25), ('expression/units/caucasian/eye-right-opened-up', .25), ('expression/units/caucasian/eyebrows-left-up', .25), ('expression/units/caucasian/eyebrows-right-up', .25)],
       'f': [('expression/units/caucasian/mouth-corner-puller', .32), ('mouth/mouth-lowerlip-volume-incr', .45), ('mouth/mouth-upperlip-volume-incr', .45), ('mouth/mouth-scale-horiz-decr', .25), ('chin/chin-width-decr', .45), ('chin/chin-jaw-drop-decr', .3), ('nose/nose-scale-horiz-decr', .45), ('nose/nose-scale-vert-decr', .25), ('nose/nose-hump-decr', .4), ('expression/units/caucasian/eye-left-closure', .13), ('expression/units/caucasian/eye-right-closure', .13), ('cheek/l-cheek-volume-decr', .5), ('cheek/r-cheek-volume-decr', .5), ('cheek/l-cheek-bones-incr', .3), ('cheek/r-cheek-bones-incr', .3), ('head/head-scale-horiz-decr', .3), ('head/head-age-decr', .3), ('head/head-oval', .4)]}
def grund(g):
    L = [(n, w) for n, w in ALT[g] if os.path.exists(mh.D + 'targets/' + n + '.target.gz')]; V = (mh._male if g == 'm' else mh.frau)(L)[0]; return mh.toB(V)
def uv(B, Q):   # dieselbe Abwicklung wie in human.py (aus der alten Form gerechnet: Masken, Tattoos und Falten bleiben an ihrer Stelle)
    a = np.arctan2(B[:, 0], -(B[:, 1] + .03)); T = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]); A = a[T]; um = (A.max(1) - A.min(1) > np.pi)[:, None] & (A < 0)
    k = T + um * NB; ids, inv = np.unique(k, return_inverse=True); inv = inv.reshape(T.shape); o = ids % NB; q = a[o] + (ids >= NB) * 2 * np.pi
    s = np.sign(q) * (np.abs(q) / np.pi) ** .72; u = np.clip(.5 + s * .5, 0, 1); v = np.clip((B[o, 2] - .575) / (.93 - .575), 0, 1); pad = .004; return o, inv, np.stack([pad + u * (.5 - 2 * pad), 1 - (.5 + pad + v * (.5 - 2 * pad))], -1)
def tangenten(P, N, U, T):
    e1, e2 = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]; d1, d2 = U[T[:, 1]] - U[T[:, 0]], U[T[:, 2]] - U[T[:, 0]]; d1, d2 = d1 * [1, -1], d2 * [1, -1]; r = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; r = np.where(np.abs(r) < 1e-12, 1e-12, r)[:, None]
    t = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) / r; b = (e2 * d1[:, :1] - e1 * d2[:, :1]) / r; A, Bt = np.zeros_like(P), np.zeros_like(P); ar = np.linalg.norm(np.cross(e1, e2), axis=1, keepdims=True); t = t / (np.linalg.norm(t, axis=1, keepdims=True) + 1e-9) * ar; b = b / (np.linalg.norm(b, axis=1, keepdims=True) + 1e-9) * ar
    for i in range(3): np.add.at(A, T[:, i], t); np.add.at(Bt, T[:, i], b)
    A -= N * (A * N).sum(1, keepdims=True); A /= np.linalg.norm(A, axis=1, keepdims=True) + 1e-9; return np.c_[A, np.where((np.cross(N, A) * Bt).sum(1) < 0, -1., 1.)]
def gewichte(W):
    j = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, j, 1); w = np.round(w / w.sum(1, keepdims=True) * 255).astype(int); w[np.arange(len(w)), w.argmax(1)] += 255 - w.sum(1); return j, w
def satz(P, N, Tg, U, W, r, s):
    a = np.zeros(len(P), TYP); a['p'] = np.round(P / s * 32767); a['r'] = r; a['n'][:, :3] = np.round(N * 127); a['t'] = np.round(Tg * 127); a['u'] = np.round(np.clip(U, 0, 1) * 65535); a['j'], a['w'] = gewichte(W); return a
OBEN = ([14785, 14773, 14774, 14775, 14794, 14795, 14791, 14790, 14789, 14788, 14787, 14786], [14805, 14807, 14806, 14809, 14816, 14817, 14815, 14814, 14813, 14812, 14811, 14810])
UNTEN = ([14776, 14777, 14778, 14779, 14780, 14781, 14782, 14783, 14784], [14833, 14834, 14835, 14836, 14837, 14838, 14839, 14840, 14841])
def wimpern(K, g):   # einzelne schmale Haare am Lidrand, oben lang und geschwungen, unten kurz; dazu ein feiner dunkler Rand
    X = yup(K['X']); P, T = [], []; rng = np.random.default_rng(5); fr = g == 'f'
    kurve = lambda A, t: np.stack([np.interp(t, np.linspace(0, 1, len(A)), A[:, k]) for k in range(3)], -1)
    for sg in (1, -1):
        for (w, z), lang, zahl, br in ((OBEN, 1.0 if fr else .55, 30 if fr else 26, .00040 if fr else .00030), (UNTEN, .34 if fr else .20, 16 if fr else 12, .00016)):
            A, E = X[w], X[z]; auf = np.array([0, 1. if w is OBEN[0] else -1., 0])
            t = np.linspace(0, 1, 15); a = kurve(A, t); e = kurve(E, t); d = (e - a) / np.linalg.norm(e - a, axis=1, keepdims=True); dick = (.0010 if fr else .0006) if w is OBEN[0] else .0001; dick = dick * np.sin(np.clip(t * .8 + .18, 0, 1) * np.pi) ** .5
            b0 = len(P); 
            for q, v, k in zip(a, d, dick): P += [q - v * (.0006 if w is OBEN[0] else .0002), q + v * k]
            for i in range(len(t) - 1): q = b0 + 2 * i; T += [[q, q + 2, q + 1], [q + 1, q + 2, q + 3]]
            for i in range(zahl):
                t0 = (i + .5 + rng.uniform(-.3, .3)) / zahl; t1 = np.clip(t0 + rng.uniform(-.018, .018) + (t0 - .45) * .07, 0, 1); a0 = kurve(A, np.array([t0]))[0]; v = (kurve(E, np.array([t1]))[0] - a0) * lang * rng.uniform(.8, 1.1) * (.62 + .5 * np.sin(np.clip(t0 * .9 + .1, 0, 1) * np.pi) ** .7 if w is OBEN[0] else .8)
                s = kurve(A, np.array([min(1, t0 + .02)]))[0] - kurve(A, np.array([max(0, t0 - .02)]))[0]; s /= np.linalg.norm(s); l = np.linalg.norm(v); m = a0 + v * .55 - auf * l * .06; en = a0 + v + auf * l * .16; b0 = len(P); P += [a0 - s * br, a0 + s * br, m - s * br * .7, m + s * br * .7, en]; T += [[b0, b0 + 1, b0 + 2], [b0 + 2, b0 + 1, b0 + 3], [b0 + 2, b0 + 3, b0 + 4]]
        if sg == 1: n1, t1n = len(P), len(T)
    P, T = np.array(P[:n1]), np.array(T[:t1n]); P = np.r_[P, P * [-1, 1, 1]]; T = np.r_[T, T[:, ::-1] + n1]; N = np.tile([0, .5, .86], (len(P), 1)); return P, N, T
def baue(n, K, Q_, Z):
    roh = open(f'{Q_}/{n}.bin', 'rb').read(); k = struct.unpack_from('<I', roh, 4)[0]; h = json.loads(roh[8:8 + k]); a = np.frombuffer(roh, TYP, h['v'], 8 + k); I = np.frombuffer(roh, '<u2', h['i'], 8 + k + 28 * h['v']).astype(int); s = h['s']
    P = yup(K['P']); o, T, U = uv(K['B'], K['Q']); inn = np.nonzero((MUND[o] > .12) & (np.abs(P[o, 0]) < .05))[0]; aus = np.nonzero((LIPPE[o] > .85) & (MUND[o] <= .12))[0]; U[inn] = U[aus][cKDTree(P[o[aus]]).query(P[o[inn]])[1]];   # Innenseite der Lippen bekommt Lippenfarbe
    Tq = np.concatenate([K['Q'][:, [0, 1, 2]], K['Q'][:, [0, 2, 3]]]); N = normalen(P, Tq); p, nn = P[o], N[o]; teile = [('head', satz(p, nn, tangenten(p, nn, U, T), U, K['W'][o], 0, s), T)]
    for q, r in h['r'].items():
        if q == 'head': continue
        i = I[r[0]:r[0] + r[1]]; ids, inv = np.unique(i, return_inverse=True); b = a[ids].copy()
        if q == 'eyes':   # Augapfel folgt den Zügen
            x = b['p'] * (s / 32767); e = sorted({i for f, k in zip(F, G) if k in ('helper-l-eye', 'helper-r-eye') for i in f}); alt, neu = yup(K['X0'][e]), yup(K['X'][e])
            for sg in (1, -1):
                m = x[:, 0] * sg > 0; c = alt[:, 0] * sg > 0; ca, cn = alt[c].mean(0), neu[c].mean(0); f = np.std(neu[c] - cn) / np.std(alt[c] - ca); x[m] = (x[m] - ca) * f + cn; K['C'] = np.abs(cn); K['R'] = np.linalg.norm(x[m] - cn, axis=1).max()
            ball = (x.copy(), inv.reshape(-1, 3)); b['p'] = np.round(x / s * 32767); wp, wn, wt = wimpern(K, K['g']); Wk = np.zeros((len(wp), 19)); Wk[:, 4] = 1; w = satz(wp, wn, np.tile([1., 0, 0, 1], (len(wp), 1)), np.tile([.8125, .0625], (len(wp), 1)), Wk, 3, s); inv = np.r_[inv.ravel(), wt.ravel() + len(b)]; b = np.r_[b, w]
        teile.append((q, b, inv.reshape(-1, 3)))
    R = {}; VB, IB = [], []; bv = bi = 0
    for q, b, t in teile: R[q] = [bi, t.size]; VB.append(b); IB.append(t.ravel() + bv); bv += len(b); bi += t.size
    h.update(v=bv, i=bi, r=R, ges=2); assert bv < 65536; j = json.dumps(h, separators=(',', ':')).encode(); j += b' ' * ((4 - len(j) % 4) % 4)
    open(f'{Z}/{n}.bin', 'wb').write(b'AKM1' + struct.pack('<I', len(j)) + j + np.concatenate(VB).tobytes() + np.concatenate(IB).astype('<u2').tobytes()); print(n, bv, 'Punkte', bi // 3, 'Dreiecke, Kopf', len(T)); return dict(P=p, N=nn, UV=U, T=T, ball=ball, lip=LIPPE[o], lid=LID[o])
# ---------------------------------------------------------------- Bilder
def raster(D, N, *W):   # Werte der Punkte auf das Kopf-Viertel der Textur (N x N) übertragen
    da = np.zeros((N, N), bool); X = np.concatenate([D['P']] + [np.asarray(w, float).reshape(len(D['P']), -1) for w in W], 1); o = np.zeros((N, N, X.shape[1])); tief = np.full((N, N), -9.)
    for t in D['T']:
        a, b, c = q = D['UV'][t] * 2 * N - .5; lo = np.floor(q.min(0)).astype(int).clip(0, N - 1); hi = np.ceil(q.max(0)).astype(int).clip(0, N - 1); d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9: continue
        gx, gy = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1)); w1 = ((gx - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (gy - a[1])) / d; w2 = ((b[0] - a[0]) * (gy - a[1]) - (gx - a[0]) * (b[1] - a[1])) / d
        z = D['P'][t, 2].mean(); m = (w1 > -.02) & (w2 > -.02) & (w1 + w2 < 1.02) & (tief[gy, gx] < z); w1, w2 = w1[m][:, None], w2[m][:, None]   # wo die Haut sich nach innen faltet, gilt die vordere Lage
        o[gy[m], gx[m]] = X[t[0]] * (1 - w1 - w2) + X[t[1]] * w1 + X[t[2]] * w2; da[gy[m], gx[m]] = True; tief[gy[m], gx[m]] = z
    i = distance_transform_edt(~da, return_distances=False, return_indices=True); o = o[tuple(i)]; k = 3; R = [o[..., :3]]
    for w in W: n = np.asarray(w).reshape(len(D['P']), -1).shape[1]; R.append(o[..., k:k + n].squeeze()); k += n
    return R + [da]
def schatten(D, augen_, weit=.05, zahl=96):   # wie offen liegt jeder Punkt (1 = ganz frei)
    import bpy
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    V = np.r_[D['P'], augen_[0]]; T = np.r_[D['T'], augen_[1] + len(D['P'])]; b = BVHTree.FromPolygons(V.tolist(), T.tolist()); rng = np.random.default_rng(1); k = np.arange(zahl) + .5; z = np.sqrt(1 - k / zahl); w = k * 2.39996; H = np.stack([np.sqrt(1 - z * z) * np.cos(w), np.sqrt(1 - z * z) * np.sin(w), z], -1); o = np.zeros(len(D['P']))
    for i, (p, n) in enumerate(zip(D['P'], D['N'])):
        t = np.cross(n, [0, 1, 0] if abs(n[1]) < .9 else [1, 0, 0]); t /= np.linalg.norm(t); R = H @ np.stack([t, np.cross(n, t), n]); q = Vector(p + n * .0006); s = 0
        for r in R:
            h = b.ray_cast(q, Vector(r), weit)[3]; s += 1 if h is None else (h / weit) ** .7
        o[i] = s / zahl
    return o
def rauschen(N, k, rng):
    q = gaussian_filter(rng.normal(size=(N, N)), k, mode='wrap'); return q / q.std()
HAUT = {'m': np.array([.843, .735, .660]), 'f': np.array([.862, .755, .690])}
def farbe(n, D, Q_, Z):
    im = np.asarray(Image.open(f'{Q_}/{n}_f.webp').convert('RGB')).astype(float) / 255; N = 512; S = 2; g = D['g']; f = g == 'f'
    pos, ao, lip, lid, nr, da = raster(D, N * S, D['ao'], D['lip'], D['lid'], D['N']); da = da.reshape(N * S, N * S); x, y, z = np.abs(pos[..., 0]), pos[..., 1], pos[..., 2]; A = im[:N, :N]; alt = np.asarray(Image.fromarray((A * 255).astype('u1')).resize((N * S, N * S), Image.BICUBIC)) / 255.
    C = D['C']; ax, ay = x - C[0], y - C[1]; NA, MU, KI = D['nase'], D['mund'], D['kinn']; rng = np.random.default_rng(4)
    stirn = (np.abs(pos[..., 0]) < .03) & (y > .855) & (y < .885) & (z > .09) & da; c0 = np.median(alt[stirn], 0) * [1, .988, 1.02]
    hals = gl(y, .655, .695) * gl(z, -.01, .05)   # hier gilt die neue Haut, dahinter läuft sie in die alte über
    B = np.ones_like(alt) * c0; dunkel = lambda F_, m: 1 - (1 - np.array(F_)) * m[..., None]
    # Verdeckung: rötlich im Dunkeln
    a = np.clip(gaussian_filter(ao, 1.2) / D['ao0'], 0, 1.03); tief = np.clip(1 - a, 0, 1); B *= np.stack([1 - .42 * tief, 1 - .66 * tief, 1 - .70 * tief], -1)
    fl = rauschen(N * S, 14, rng) * .5 + rauschen(N * S, 5, rng) * .5; B *= 1 + np.stack([.004 * fl, -.012 * fl, -.012 * fl], -1)
    kr = rauschen(N * S, .9, rng); B *= (1 + .010 * kr)[..., None]
    B *= dunkel([1, .90, .905], gs(np.hypot((x - .040) / 1.5, y - (C[1] - .040)), .0165) * gl(z, .05, .09) * (1. if f else .6)) * dunkel([1, .90, .90], gs(np.hypot(x / 1.1, y - NA[1]), .0125) * (z > NA[2] - .025) * (.6 if f else .8)) * dunkel([1, .93, .93], gs(np.hypot(x / 1.4, y - KI[1] - .008), .012) * (z > .10))
    B *= dunkel([.965, .90, .905], gs(np.hypot(ax / 1.5, ay - .009), .013) * (z > .085) * (1. if f else .75)) * dunkel([.985, .955, .97], gs(np.hypot((ax + .003) / 1.6, ay + .016), .007) * (z > .085))
    if not f:   # Bartschatten: kühler und körnig
        m = np.maximum(gl(MU[1] + .034 - .55 * np.maximum(0, x - .02) + 1.1 * np.maximum(0, x - .055) - y, 0, .013), 0) * gl(y, .672, .70) * gl(z, .0, .05) * (1 - gs(np.hypot(x / 1.5, y - MU[1] + .001), .0135)) * (1 - gs(np.hypot((x - .047) / 1.2, y - .775), .016)); B *= dunkel([.86, .885, .925], m * .62) * (1 - .035 * m * np.clip(rauschen(N * S, .7, rng), 0, 3))[..., None]
    if f: B *= dunkel([.80, .72, .72], np.clip(gaussian_filter(lid, 1.0), 0, 1) * gl(ay, .001, .006) * (z > .09) * .30)
    # Lippen: aus den Lippenflächen des Grundkörpers, innen satter, mit feinen Längsfalten
    li = np.clip(gaussian_filter(lip, 1.6) * 1.15, 0, 1) * (z > .09); rill = gaussian_filter(rng.normal(size=(1, N * S)), (0, 1.6)); rill = rill / rill.std(); innen = gs(y - MU[1], .0052)
    lf = np.array([.83, .60, .60] if f else [.88, .735, .715]); B = B * (1 - li[..., None] * (1 - lf) * (.80 + .20 * innen)[..., None]); B *= (1 + .022 * rill * li)[..., None]; B *= 1 + (.07 * li * gs(np.hypot(x / 2.2, y - MU[1] + .0072), .0036))[..., None]
    fein = np.clip(alt / np.maximum(np.stack([gaussian_filter(alt[..., k], 10) for k in range(3)], -1), .05), .95, 1.05); k = hals[..., None]; o = alt * (1 - k) + B * (1 + (fein - 1) * .5) * k
    o = np.asarray(Image.fromarray((np.clip(o, 0, 1) * 255).round().astype('u1')).resize((N, N), Image.LANCZOS)) / 255.; im[:N, :N] = o; auge(im); Image.fromarray(np.round(np.clip(im, 0, 1) * 255).astype('u1')).save(f'{Z}/{n}_f.webp', quality=93, method=6)
    # Relief: das alte war für ein gröberes Netz gerechnet. Neu: Poren und feine Lippenfalten, hinten und am Hals bleibt das alte
    nm = np.asarray(Image.open(f'{Q_}/{n}_n.webp').convert('RGB')).astype(float); q = nm.shape[0] // 2; rs = lambda m: np.asarray(Image.fromarray(m.astype('f4')).resize((q, q), Image.BILINEAR)); h_ = rauschen(q, .85, rng) * .5 + rauschen(q, 1.7, rng) * .5; h_ = h_ * rs(1 - .7 * li) * (1 - .6 * rs(gs(np.hypot(ax / 1.3, ay), .016))) * .10 + rs(rill * li) * .10
    gy, gx = np.gradient(h_); K = nm[:q, :q]; w = np.maximum(rs(gl(y, .60, .66) * da), 0)[..., None]; neu = 127.5 + np.stack([-gx, gy], -1) * 127.5 * .55; K[..., :2] = K[..., :2] * (1 - w) + np.clip(neu, 70, 185) * w; nm[:q, :q] = K; Image.fromarray(np.round(nm).astype('u1')).save(f'{Z}/{n}_n.webp', quality=88, method=6)
def auge(im):   # graue Iris (Farbe kommt aus dem Spiel), heller Augapfel, oben im Schatten des Lids
    M = 128; S = 4; yy, xx = (np.mgrid[0:M * S, 0:M * S] + .5) / (M * S) - .5; rr = np.hypot(xx, yy) * .125; w = np.arctan2(yy, xx); rng = np.random.default_rng(3); fa = np.zeros_like(rr)
    for q in range(70): fa += rng.normal() * np.cos(w * rng.integers(6, 70) + rng.uniform(0, 6.3)) / 8
    ri = .0225; iris = .42 + .085 * np.clip(fa, -1.6, 1.6) * gl(rr, ri * .35, ri * .6) + .17 * gs(rr - ri * .50, ri * .17) + .16 * gl(yy, -.02, .15); iris *= 1 - .72 * gl(rr, ri * .74, ri * .99); iris *= 1 - .45 * gl(-yy, .02, .16); iris *= gl(rr, ri * .33, ri * .43); e = np.stack([iris] * 3, -1)
    sk = np.array([.83, .795, .775]) * (1 - .42 * gl(-yy, .06, .30) - .20 * gl(np.hypot(xx, yy), .24, .5))[..., None]; sk = sk * (1 - np.array([0, .10, .10]) * gl(np.abs(xx), .26, .48)[..., None]); a = gl(rr, ri * .93, ri * 1.07)[..., None]; e = e * (1 - a) + sk * a
    li = gs(np.hypot(xx + .050, yy + .050), .021)[..., None]; e = e * (1 - li) + li * .97; li = gs(np.hypot(xx - .06, yy - .065), .016)[..., None] * .35; e = e * (1 - li) + li * .84; im[:M, 768:768 + M] = np.asarray(Image.fromarray((np.clip(e, 0, 1) * 255).astype('u1')).resize((M, M), Image.LANCZOS)) / 255
AX, AY, AW, AH = 112, 68, 288, 216; MF = 1.5   # Ausschnitt im Kopf-Viertel (512er Maß), dieselben Zahlen stehen im Shader in r3m.js; MF = Schärfe der Masken
def masken(D, alt, reihe):
    N = 1024; s_ = (slice(AY * 2, (AY + AH) * 2), slice(AX * 2, (AX + AW) * 2)); pos, lip, lid, ao, da = raster(D, N, D['lip'], D['lid'], D['ao']); pos, lip, lid, ao = pos[s_], lip[s_], lid[s_], ao[s_]; x, y, z = np.abs(pos[..., 0]), pos[..., 1], pos[..., 2]; f = D['g'] == 'f'; W, H = AW * 2, AH * 2
    t1, t2 = [np.asarray(alt.crop((j * AW, reihe * AH, (j + 1) * AW, (reihe + 1) * AH)).resize((W, H), Image.BICUBIC)) / 255. for j in (0, 1)]; t1 = t1.copy(); t1[..., 0] = np.clip(gaussian_filter(lip, 1.6) * 1.15, 0, 1) * (z > .09)
    C = D['C']; rng = np.random.default_rng(8); by = C[1] + (.0205 if f else .0160); s = (x - (.0140 if f else .0125)) / (.0440 if f else .0450); q = np.clip(s, 0, 1)
    mitte = by + (0.0058 if f else .0030) * np.sin(np.clip(q / .66, 0, 1) * np.pi / 2) - (.0085 if f else .0070) * np.clip((q - .60) / .40, 0, 1) ** 1.5; hb = (.0025 if f else .0034) * (.70 + .42 * gl(q, 0, .35)) * (1 - .78 * gl(q, .50, 1))
    # Feld (1 in der Mitte, 0 außen), dazu einzelne Haarstriche: innen steil nach oben, außen flach zur Schläfe
    fe = 1 - np.abs(y - mitte) / (hb * 2.2); fe *= gl(s, -.08, .26) * (1 - gl(s, .90, 1.05)); u = (x * (.35 + .65 * q) - (y - mitte) * (.95 - .75 * q)) / .00062; st = np.sin(u * 2.1 + gaussian_filter(rng.normal(size=(H, W)), 4) * 26); no = rauschen(max(H, W), .7, rng)[:H, :W]; fe = np.clip(fe + (st * .22 + no * .08) * (fe > .03), 0, 1) * (z > .06)
    # dunkle Linie im Lippenspalt
    ml = D['ml'](x); wm = D['mb']; sp = gs(y - ml, .0008) * (1 - gl(x, wm * .95, wm * 1.10)) * (z > .10) * .50
    ax, ay = x - C[0], y - C[1]; lidf = np.clip(gaussian_filter(lid, 1.5), 0, 1) * gl(ay, .000, .004) * (z > .085)
    return np.concatenate([t1, t2, np.stack([fe, sp, lidf], -1)], 1)
def merkmale(K, D):   # Nase, Mund, Kinn am neuen Netz messen
    P = D['P']; m = np.abs(P[:, 0]) < .004; v = P[m]; na = v[(v[:, 1] > .76) & (v[:, 1] < .81)]; D['nase'] = na[na[:, 2].argmax()]; ki = v[(v[:, 1] > .69) & (v[:, 1] < .73)]; D['kinn'] = ki[ki[:, 2].argmax()]
    Tq = K['Q']; e = np.sort(np.concatenate([np.stack([Tq[:, i], Tq[:, (i + 1) % 4]], 1) for i in range(4)]), 1); u, c = np.unique(e, axis=0, return_counts=True); r = np.unique(u[c == 1]); p = yup(K['P'])[r]; r = p[(np.abs(p[:, 0]) < .045) & (p[:, 1] > .72) & (p[:, 1] < .785) & (p[:, 2] > .08)]
    k = D['lip'] > .5; L = P[k]; D['mb'] = np.abs(L[:, 0]).max(); D['mund'] = np.array([0, np.median(r[np.abs(r[:, 0]) < .012, 1]), L[:, 2].max()]); c = np.polyfit(r[:, 0] ** 2, r[:, 1], 1); D['ml'] = lambda x: c[1] + c[0] * x ** 2; print(D['g'], 'Nase', D['nase'].round(4), 'Mund', D['mund'].round(4), 'halbe Breite', D['mb'].round(4), 'Kinn', D['kinn'].round(4), 'Auge', K['C'].round(4))
if __name__ == '__main__':
    Q_, Z = sys.argv[1:3]; alt = Image.open(f'{Q_}/gesicht.webp').convert('RGB'); M = []
    for g, L in (('m', ('mensch', 'kleid_m')), ('f', ('frau', 'kleid'))):
        K = kopf(g); K['g'] = g; ao = None
        for n in L:
            D = baue(n, K, Q_, Z); D.update(g=g, C=K['C'])
            if len(sys.argv) > 3: continue
            merkmale(K, D); ao = schatten(D, D['ball']) if ao is None else ao; D['ao'] = ao; D['ao0'] = np.percentile(ao[(D['P'][:, 1] > .84) & (D['P'][:, 1] < .88) & (D['P'][:, 2] > .08)], 60); farbe(n, D, Q_, Z)
            if n == L[0]: M.append(masken(D, alt, len(M)))
    if M: b = Image.fromarray(np.round(np.clip(np.concatenate(M, 0), 0, 1) * 255).astype('u1')); b.resize((int(AW * 3 * MF), int(AH * 2 * MF)), Image.LANCZOS).save(f'{Z}/gesicht.webp', quality=90, method=6)
