# Kopf von mensch, frau, kleid, kleid_m neu aus dem freien Grundkörper (MPFB2/MakeHuman, CC0) in voller Auflösung: saubere Lider und Lippen,
# neue Gesichtszüge, Wimpern, Haut, Lippen, Brauen. Alles andere am Modell bleibt, wie es ist.
# Aufruf: python3 gesicht2.py QUELLE ZIEL [nur Netz: 1]   (QUELLE wie bei gesicht.py: Dateien nach export.py, gurt.py, saum.py)
import os, sys, json, struct, pickle
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt, map_coordinates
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
 'm': [('eyes/*-eye-trans-in', .30), ('expression/units/caucasian/mouth-corner-puller', -.13), ('mouth/mouth-angles-up', .10), ('eyes/*-eye-scale-incr', .30), ('eyes/*-eye-bag-decr', .45), ('eyes/*-eye-push1-in', .45), ('eyes/*-eye-push2-in', .25), ('expression/units/caucasian/eye-left-closure', .05), ('expression/units/caucasian/eye-right-closure', .05), ('eyebrows/eyebrows-trans-down', .65), ('eyebrows/eyebrows-trans-forward', .40),
       ('nose/nose-scale-horiz-decr', .30), ('nose/nose-point-width-decr', .25), ('nose/nose-nostrils-width-decr', .30), ('nose/nose-hump-incr', .12), ('nose/nose-scale-depth-decr', .30), ('nose/nose-scale-vert-decr', .20), ('nose/nose-width1-decr', .45), ('nose/nose-width2-decr', .35),
       ('mouth/mouth-scale-horiz-decr', .22), ('mouth/mouth-upperlip-volume-decr', .10), ('mouth/mouth-lowerlip-volume-incr', .10), ('mouth/mouth-cupidsbow-incr', .45), ('mouth/mouth-trans-up', .1), ('mouth/mouth-philtrum-volume-incr', .3),
       ('chin/chin-prominent-incr', .30), ('chin/chin-width-incr', .10), ('chin/chin-bones-incr', .25), ('cheek/*-cheek-bones-incr', .45), ('cheek/*-cheek-volume-decr', .55), ('head/head-fat-decr', .45)],
 'f': [('eyes/*-eye-trans-in', .30), ('expression/units/caucasian/mouth-corner-puller', .02), ('mouth/mouth-angles-up', .15), ('eyes/*-eye-scale-incr', .75), ('expression/units/caucasian/eye-left-closure', .03), ('expression/units/caucasian/eye-right-closure', .03), ('eyes/*-eye-corner2-up', .35), ('eyes/*-eye-bag-decr', .7), ('eyes/*-eye-push1-in', .25), ('eyebrows/eyebrows-trans-down', .45), ('eyebrows/eyebrows-angle-up', .15),
       ('nose/nose-scale-horiz-decr', .30), ('nose/nose-hump-decr', .35), ('nose/nose-curve-concave', .15), ('nose/nose-point-up', .10), ('nose/nose-scale-depth-decr', .35), ('nose/nose-point-width-decr', .30), ('nose/nose-width1-decr', .30), ('nose/nose-nostrils-width-decr', .25),
       ('mouth/mouth-upperlip-volume-incr', .05), ('mouth/mouth-lowerlip-volume-incr', .05), ('mouth/mouth-upperlip-height-incr', -.15), ('mouth/mouth-lowerlip-height-incr', -.10), ('mouth/mouth-cupidsbow-incr', .5), ('mouth/mouth-scale-horiz-incr', .10), ('mouth/mouth-scale-vert-decr', .15), ('mouth/mouth-trans-up', .1), ('mouth/mouth-philtrum-volume-incr', .2),
       ('chin/chin-width-decr', .40), ('chin/chin-prominent-incr', .15), ('chin/chin-jaw-drop-decr', .3), ('cheek/*-cheek-bones-incr', .30), ('cheek/*-cheek-volume-incr', .05), ('head/head-fat-decr', .25), ('chin/chin-height-incr', .1)]}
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
def lippenzu(S, Q):   # Lippen schließen: die Glättung zieht sie auseinander. Je Stelle den Spalt messen und beide Seiten weich zur Mitte holen
    T3 = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]); N_ = normalen(S, T3); ids = np.unique(Q); L = ids[LIPPE[ids] > .9]; front = lambda x: np.array([S[L[np.argsort(np.abs(S[L, 0] - u))[:14]], 1].min() for u in x])
    k = L[S[L, 1] - front(S[L, 0]) > .004]; c = np.polyfit(S[k, 0] ** 2, S[k, 2], 1); mitte = lambda x: c[1] + c[0] * x ** 2; nah = ids[(np.abs(S[ids, 0]) < .034) & (np.abs(S[ids, 2] - mitte(S[ids, 0])) < .016) & (S[ids, 1] < -.11)]
    h = S[nah, 2] - mitte(S[nah, 0]); seite = np.where(h > .0016, 1, np.where(h < -.0016, -1, np.where(N_[nah, 2] < 0, 1, -1))); lip = (LIPPE[nah] > .5) & (MUND[nah] < .5); xs = np.linspace(-.026, .026, 53); R = {}
    for sg in (1, -1):
        p = S[nah[lip & (seite == sg)]]; p = p[p[:, 1] - front(p[:, 0]) < .0085]; w = np.array([(p[np.abs(p[:, 0] - u) < .0024, 2] * sg).min(initial=9) * sg for u in xs]); R[sg] = gaussian_filter(np.where(np.abs(w) > 5, np.nan_to_num(mitte(xs)), w), 1.5, mode='nearest')
    sp = R[1] - R[-1]; print('Lippenspalt mm', (sp[::8] * 1000).round(1)); T = S.copy(); q = np.maximum(sp, 0) / 2 + .00045; q = q * (1 - gl(np.abs(xs), .0215, .026))
    for sg in (1, -1): i = nah[seite == sg]; x = S[i, 0]; T[i, 2] -= sg * np.interp(x, xs, q) * np.exp(-(np.maximum(0, sg * (S[i, 2] - np.interp(x, xs, R[sg]))) / .0055) ** 2) * (1 - gl(np.abs(x), .024, .032))
    return T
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
    S = lippenzu(glatt(N, Q, NB), Q); return dict(B=B, P=S, Q=Q, W=W, D=D, X=X + D, X0=X)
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
        for (w, z), lang, zahl, br in ((OBEN, (.84 if fr else .46), 52 if fr else 40, .00034 if fr else .00026),):
            A, E = X[w], X[z]; auf = np.array([0, 1. if w is OBEN[0] else -1., 0])
            t = np.linspace(0, 1, 15); a = kurve(A, t); e = kurve(E, t); d = (e - a) / np.linalg.norm(e - a, axis=1, keepdims=True); dick = (.0012 if fr else .0008) if w is OBEN[0] else .00012; dick = dick * np.sin(np.clip(t * .8 + .18, 0, 1) * np.pi) ** .5
            b0 = len(P); 
            for q, v, k in zip(a, d, dick): P += [q - v * (.0006 if w is OBEN[0] else .0002), q + v * k]
            for i in range(len(t) - 1): q = b0 + 2 * i; T += [[q, q + 2, q + 1], [q + 1, q + 2, q + 3]]
            for i in range(zahl):
                t0 = (i + .5 + rng.uniform(-.3, .3)) / zahl; t1 = np.clip(t0 + (round(t0 * zahl / 3) * 3 / zahl - t0) * .8 + rng.uniform(-.012, .012) + (t0 - .45) * .07, 0, 1); a0 = kurve(A, np.array([t0]))[0]; v = (kurve(E, np.array([t1]))[0] - a0) * lang * rng.uniform(.8, 1.1) * (.62 + .5 * np.sin(np.clip(t0 * .9 + .1, 0, 1) * np.pi) ** .7 if w is OBEN[0] else .8)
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
        if q == 'eyes':   # dunkle Fläche im Mund, damit zwischen den Lippen nichts Helles durchscheint
            ob = np.nonzero((LIPPE > .5) & (K['B'][:, 2] > .7))[0]; L_ = yup(K['P'])[np.intersect1d(ob, np.unique(K['Q']))]; my = np.median(L_[:, 1]); xs = np.linspace(-1, 1, 9) * np.abs(L_[:, 0]).max() * .97; vz = np.array([L_[np.argsort(np.abs(L_[:, 0] - u))[:12], 2].max() for u in xs]); my = np.array([L_[np.argsort(np.abs(L_[:, 0] - u))[:12], 1].mean() for u in xs]); h_ = .0032 * (1 - .6 * np.linspace(-1, 1, 9) ** 2); mp = np.r_[np.c_[xs, my - h_, vz - .0062], np.c_[xs, my + h_, vz - .0062]]; mt = np.array([t for i in range(8) for t in ([i, i + 1, i + 9], [i + 9, i + 1, i + 10])]); Wk = np.zeros((18, 19)); Wk[:, 4] = 1; w = satz(mp, np.tile([0, 0, 1.], (18, 1)), np.tile([1., 0, 0, 1], (18, 1)), np.tile([.8125, .0625], (18, 1)), Wk, 3, s); inv = np.r_[inv.ravel(), mt.ravel() + len(b)]; b = np.r_[b, w]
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
_WN = np.random.default_rng(77).normal(size=(3, 48, 48, 48))
def rausch3(P, mm, k=0):   # weiches Rauschen im Raum, Körnung in Millimetern (überall gleich groß, auch wo die Abwicklung gedehnt ist)
    q = (P / (mm * .001)).reshape(-1, 3).T + 11.3 * (k + 1); o = map_coordinates(_WN[k % 3], q, order=1, mode='grid-wrap').reshape(P.shape[:-1]); return o / .62
def punkte(D, dichte, wo, seed):   # zufällige Stellen auf der Haut, dichte je Quadratzentimeter, wo = Anteil je Punkt des Netzes
    P, T = D['P'], D['T']; rng = np.random.default_rng(seed); ar = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1) * .5e4 * wo[T].mean(1); n = rng.poisson(ar.sum() * dichte); t = T[rng.choice(len(T), n, p=ar / ar.sum())]; a, b = rng.random((2, n)); m = a + b > 1; a[m], b[m] = 1 - a[m], 1 - b[m]
    return P[t[:, 0]] + (P[t[:, 1]] - P[t[:, 0]]) * a[:, None] + (P[t[:, 2]] - P[t[:, 0]]) * b[:, None]
def abstand(pos, S, maske, weit):   # Abstand jedes Bildpunkts zur nächsten Stelle
    d = np.full(pos.shape[:2], 9., 'f8'); i = np.zeros(pos.shape[:2], int)
    if len(S): d[maske], i[maske] = cKDTree(S).query(pos[maske], distance_upper_bound=weit, workers=-1)
    i[i >= len(S)] = 0; return d, i
KS = 1536; KU, KV, KW = .15, .02, .70   # Kopf-Viertel in dieser Auflösung; Ausschnitt für das feine Bild (dieselben Zahlen im Shader in r3m.js)
def farbe(n, D, Q_, Z, fein=None):
    im = np.asarray(Image.open(f'{Q_}/{n}_f.webp').convert('RGB')).astype(float) / 255; N = 512; g = D['g']; f = g == 'f'; K = KS
    pos, ao, lip, lid, da = raster(D, K, D['ao'], D['lip'], D['lid']); da = da.reshape(K, K); sx = pos[..., 0]; x, y, z = np.abs(sx), pos[..., 1], pos[..., 2]; A = im[:N, :N]; alt = np.asarray(Image.fromarray((A * 255).astype('u1')).resize((K, K), Image.BICUBIC)) / 255.
    C = D['C']; ax, ay = x - C[0], y - C[1]; NA, MU, KI = D['nase'], D['mund'], D['kinn']; vorn = gl(z, .03, .08); P_ = D['P']; rng = np.random.default_rng(4)
    stirn = (x < .03) & (y > .855) & (y < .885) & (z > .09) & da; c0 = np.median(alt[stirn], 0) * [1, .992, 1.02]; hals = gl(y, .655, .695) * gl(z, -.01, .05)
    B = np.ones_like(alt) * c0; dunkel = lambda F_, m: 1 - (1 - np.array(F_)) * m[..., None]
    spalt = gs(y - D['ml'](x), .0011) * (1 - gl(x, D['mb'] * .95, D['mb'] * 1.1)) * (z > .10); li = np.clip(gaussian_filter(lip, 2.2) * 1.15, 0, 1) * (z > .09); nichtlippe = 1 - li
    # Verdeckung: rötlich im Dunkeln, um die Augen nur schwach (sonst wirkt es geschminkt)
    augen = gs(np.hypot(ax / 1.5, ay - .004), .020) * vorn; a = np.clip(gaussian_filter(ao, 1.8) / D['ao0'], 0, 1.03); tief = np.clip(1 - a, 0, 1) * (1 - .93 * np.clip(augen + gs(np.hypot(ax / 1.9, (ay - .016) / 1.1), .014) * vorn, 0, 1)); B *= np.stack([1 - .46 * tief, 1 - .66 * tief, 1 - .70 * tief], -1)
    # Farbzonen der Haut: Stirn gelblicher, Wangen, Nase, Kinn und Ohren durchbluteter, unter den Augen kühler
    B *= dunkel([.985, .982, .945], gl(y, .845, .875) * vorn)
    rot = gs(np.hypot((x - .040) / 1.5, y - (C[1] - .038)), .0165) * (1. if f else .8) + gs(np.hypot(x / 1.25, y - NA[1]), .0125) * (z > NA[2] - .03) * 1.0 + .7 * gs(np.hypot(x / 1.4, y - KI[1] - .006), .012) * vorn + .8 * gs(np.hypot((x - .079) / .5, y - .80), .03)
    fleck = .55 * rausch3(pos, 9) + .45 * rausch3(pos, 4, 1); rot = np.clip(rot * (.85 + .30 * fleck) + .10 * fleck * vorn, -.2, 1.3) * nichtlippe; B *= dunkel([.990, .905, .900], rot)
    B *= dunkel([.945, .900, .930], gs(np.hypot((ax + .002) / 1.7, ay + .0135), .0065) * vorn * (.85 if f else 1.)) * dunkel([.98, .94, .94], gs(np.hypot(ax / 1.45, ay - .007), .009) * vorn * .8)
    mel = .5 * rausch3(pos, 2.2, 2) + .5 * rausch3(pos, 1.1); B *= 1 + np.stack([.010 * mel, .017 * mel, .020 * mel], -1) * nichtlippe[..., None]; B *= (1 + .012 * rausch3(pos, .45, 1))[..., None]
    # Feine Pigmentflecken, leise (keine auffälligen Male: alle Figuren teilen sich diese Haut)
    zone = (gl(P_[:, 2], .05, .10) * gl(P_[:, 1], .70, .73)); wg = zone * (.35 + gs(P_[:, 1] - .80, .022)); S = punkte(D, 5.5, wg, 21); d, i = abstand(pos, S, z > .03, .0025); rg = rng.uniform(.00035, .0011, len(S)); st = rng.uniform(.25, 1, len(S)); pig = np.exp(-(d / rg[i]) ** 2) * st[i] * nichtlippe * (1 - .6 * gs(np.hypot(ax / 1.4, ay), .012)); B *= dunkel([.86, .74, .66], pig * (.55 if f else .40))
    H = np.zeros((K, K))   # Höhe in Millimetern
    po = np.clip(.55 + .9 * gs(np.hypot(P_[:, 0] / 1.3, P_[:, 1] - NA[1]), .016) + .6 * gs(np.hypot((np.abs(P_[:, 0]) - .03) / 1.3, P_[:, 1] - .79), .018), 0, 1.5) * gl(P_[:, 2], .0, .05); S = punkte(D, 75, po, 31); d, i = abstand(pos, S, z > -.01, .0012); gr = rng.uniform(.00022, .00038, len(S)); pore = np.exp(-(d / gr[i]) ** 2) * nichtlippe; staerke = .45 + .9 * gs(np.hypot(x / 1.3, y - NA[1]), .018) + .55 * gs(np.hypot((x - .03) / 1.3, y - .79), .016); H -= .060 * pore * staerke * (.75 if f else 1.); B *= (1 - .060 * pore * staerke)[..., None]
    H += nichtlippe * (.016 * rausch3(pos, .55, 1) + .020 * rausch3(pos, 1.3, 2)) * (1 - .4 * gs(np.hypot(ax / 1.3, ay), .014))
    # Linien: Lidfalte, unter dem Auge, Stirn und Nase zu Mund nur angedeutet
    X = D['X']; r_ = X[OBEN[0][:]]; bogen = np.polyfit(r_[:, 0] - C[0], r_[:, 1], 3); falte = np.polyval(bogen, np.clip(ax, -.0155, .0165)) + (.0044 if f else .0032) + .0012 * np.clip(ax / .015, -1, 1); lf = gs(y - falte, .00085) * (1 - gl(np.abs(ax), .012, .0175)) * vorn; H -= .32 * lf; B *= dunkel([.74, .60, .57], lf * .62)
    u_ = X[UNTEN[0][:]]; bu = np.polyfit(u_[:, 0] - C[0], u_[:, 1], 2); uf = np.polyval(bu, np.clip(ax, -.015, .015)) - .0062 - .0010 * rausch3(pos, 7, 1) * .3; tl = gs(y - uf, .0011) * (1 - gl(np.abs(ax + .002), .007, .015)) * vorn; H -= (.10 if f else .16) * tl; B *= dunkel([.93, .87, .87], tl * .5)
    rand = gs(y - np.polyval(bu, np.clip(ax, -.015, .016)), .0009) * (1 - gl(np.abs(ax), .0135, .017)) * vorn; B *= dunkel([.95, .74, .72], rand)
    if not f:   # Bartschatten: kühler, dazu einzelne Stoppeln
        bm = lambda x, y, z: gl(MU[1] + .034 - .55 * np.maximum(0, x - .02) + 1.1 * np.maximum(0, x - .055) - y, 0, .013) * gl(y, .672, .70) * gl(z, .0, .05) * (1 - gs(np.hypot(x / 1.5, y - MU[1] + .001), .0135)) * (1 - gs(np.hypot((x - .047) / 1.2, y - .775), .016)) * (1 - .8 * gs(np.hypot(x, y - NA[1] - .002), .014))
        m = bm(x, y, z) * nichtlippe; B *= dunkel([.875, .880, .905], m * .62); S = punkte(D, 95, bm(np.abs(P_[:, 0]), P_[:, 1], P_[:, 2]), 41); d, i = abstand(pos, S, m > .02, .0008); sb = np.exp(-(d / .00021) ** 2) * m ** .5; B *= dunkel([.50, .46, .45], sb * .52); H += .035 * sb
    # Lippen: weicher Rand, innen satter, feine Längsfalten
    rill = (.6 * rausch3(pos * [1, .10, .10], .75, 1) + .4 * rausch3(pos * [1, .16, .16], 1.7, 2)); innen = gs(y - MU[1], .0050); lfb = np.array([.86, .655, .640] if f else [.875, .725, .700]); B *= 1 - li[..., None] * (1 - lfb) * (.72 + .28 * innen)[..., None]; B *= (1 + .035 * rill * li)[..., None]; H += .075 * rill * li
    k = hals[..., None]; o = alt * (1 - k) + B * k
    klein = np.asarray(Image.fromarray((np.clip(o, 0, 1) * 255).round().astype('u1')).resize((N, N), Image.LANCZOS)) / 255.; im[:N, :N] = klein; auge(im); Image.fromarray(np.round(np.clip(im, 0, 1) * 255).astype('u1')).save(f'{Z}/{n}_f.webp', quality=93, method=6)
    # Relief aus der Höhe, in echten Abständen
    def relief(H, pos):
        gx, gy = np.gradient(H, axis=1), np.gradient(H, axis=0); lx = np.linalg.norm(np.gradient(pos, axis=1), axis=-1) * 1000; ly = np.linalg.norm(np.gradient(pos, axis=0), axis=-1) * 1000; sch = (lx < 1.2) & (ly < 1.2); return np.clip(np.stack([-gx / np.maximum(lx, .08), gy / np.maximum(ly, .08)], -1) * sch[..., None], -.8, .8)
    nm = np.asarray(Image.open(f'{Q_}/{n}_n.webp').convert('RGB')).astype(float); q = nm.shape[0] // 2; w = np.asarray(Image.fromarray((gl(y, .60, .66) * da).astype('f4')).resize((q, q), Image.BILINEAR))[..., None]; r_ = relief(H, pos); rk = np.stack([np.asarray(Image.fromarray(r_[..., j].astype('f4')).resize((q, q), Image.BOX)) for j in (0, 1)], -1); nm[:q, :q, :2] = nm[:q, :q, :2] * (1 - w) + (127.5 + 127.5 * rk) * w; Image.fromarray(np.round(nm).astype('u1')).save(f'{Z}/{n}_n.webp', quality=88, method=6)
    if fein is not None:   # dritte Farbe im Reliefbild: wie stark die Haut glänzt
        u0, v0, kk = int(KU * K), int(KV * K), int(KW * K); s_ = (slice(v0, v0 + kk), slice(u0, u0 + kk)); gla = .42 + .30 * gs(np.hypot(x / 1.1, y - NA[1] - .012), .022) * vorn + .16 * gs(np.hypot(x / 1.6, y - .872), .020) + .34 * li + .22 * gs(np.hypot(ax / 1.3, ay - .004), .010) - .30 * pore * staerke - .10 * (0 if f else 1) * m_(locals()) + .05 * rausch3(pos, 2.5); R = np.concatenate([r_ * .5 + .5, (np.clip(gla, 0, 1) * (1 - spalt))[..., None]], -1)
        fein.append([np.asarray(Image.fromarray((np.clip(t[s_], 0, 1) * 255).round().astype('u1')).resize((1024, 1024), Image.LANCZOS)) / 255. for t in (o, R)])
def m_(l): return l.get('m', 0)
def auge(im):   # einfaches Auge für die Ferne (nah rechnet es der Shader): graue Iris, Farbe kommt aus dem Spiel
    M = 128; S = 4; yy, xx = (np.mgrid[0:M * S, 0:M * S] + .5) / (M * S) - .5; rr = np.hypot(xx, yy) * .125; w = np.arctan2(yy, xx); rng = np.random.default_rng(3); fa = np.zeros_like(rr)
    for q in range(70): fa += rng.normal() * np.cos(w * rng.integers(6, 70) + rng.uniform(0, 6.3)) / 8
    ri = .0215; iris = .42 + .085 * np.clip(fa, -1.6, 1.6) * gl(rr, ri * .35, ri * .6) + .17 * gs(rr - ri * .50, ri * .17) + .16 * gl(yy, -.02, .15); iris *= 1 - .72 * gl(rr, ri * .74, ri * .99); iris *= 1 - .45 * gl(-yy, .02, .16); iris *= gl(rr, ri * .31, ri * .41); e = np.stack([iris] * 3, -1)
    sk = np.array([.77, .725, .70]) * (1 - .50 * gl(-yy, .04, .28) - .25 * gl(np.hypot(xx, yy), .22, .5))[..., None]; sk = sk * (1 - np.array([0, .12, .12]) * gl(np.abs(xx), .24, .46)[..., None]); a = gl(rr, ri * .90, ri * 1.08)[..., None]; e = e * (1 - a) + sk * a
    li = gs(np.hypot(xx + .050, yy + .050), .019)[..., None]; e = e * (1 - li) + li * .95; im[:M, 768:768 + M] = np.asarray(Image.fromarray((np.clip(e, 0, 1) * 255).astype('u1')).resize((M, M), Image.LANCZOS)) / 255
AX, AY, AW, AH = 112, 68, 288, 216; MF = 2.5   # Ausschnitt im Kopf-Viertel (512er Maß), dieselben Zahlen stehen im Shader in r3m.js; MF = Schärfe der Masken
def brauen(f, C):   # einzelne Haare, von vorn gezeichnet: innen steil nach oben, in der Mitte liegend, außen zur Schläfe
    from PIL import ImageDraw
    q = 20000; W_, H_ = int(.14 * q), int(.06 * q); im = Image.new('L', (W_ * 2, H_ * 2)); d = ImageDraw.Draw(im); rng = np.random.default_rng(12 if f else 6); y0 = C[1] - .01
    px = lambda x, y: ((x + .07) * q * 2, H_ * 2 - (y - y0) * q * 2); by = C[1] + (.0182 if f else .0150); x0, x1 = (.0125, .0480) if f else (.0115, .0495)
    for sg in (1, -1):
        for i in range(680 if f else 760):
            t = rng.random() ** .92; hb = (.0029 if f else .0034) * (.55 + .5 * gl(t, 0, .25)) * (1 - .80 * gl(t, .55, 1)); m = by + (.0034 if f else .0022) * np.sin(np.clip(t / .66, 0, 1) * np.pi / 2) - (.0062 if f else .0060) * np.clip((t - .62) / .38, 0, 1) ** 1.4; v = np.clip(rng.normal() * .55, -1.15, 1.15); px_, py = x0 + t * (x1 - x0) + rng.normal() * .0005, m + v * hb
            w = np.interp(t, [0, .12, .35, .65, 1], [1.45, 1.05, .55, .05, -.42]) + rng.normal() * .15 - v * .38 * (t > .1); l = rng.uniform(.0038, .0068) * (1 - .40 * gl(t, .7, 1)) * (.62 + .38 * gl(t, 0, .15)) * (.85 if f else 1.); k = rng.uniform(-.30, -.05); pts = []
            for j in range(6): a = w + k * j / 5; pts.append(px(sg * px_, py)); px_ += np.cos(a) * l / 5; py += np.sin(a) * l / 5
            h = int(rng.uniform(130, 255) * (.35 + .65 * gl(t, .0, .28)))
            for j in range(5): d.line([pts[j], pts[j + 1]], fill=h, width=max(1, int(round((5.2 if f else 6.2) * (1 - .13 * j)))))
    a = np.asarray(im.resize((W_, H_), Image.LANCZOS)).astype(float) / 255; fuell = gaussian_filter(a, 16); a = np.clip(a * .80 + np.clip(fuell * 1.3, 0, .55) * .62, 0, 1); return lambda x, y: map_coordinates(a, [H_ - (y - y0) * q, (x + .07) * q], order=1, mode='constant')
def masken(D, alt, reihe):
    N = 2048; fk = N // 512; s_ = (slice(AY * fk, (AY + AH) * fk), slice(AX * fk, (AX + AW) * fk)); pos, lip, lid, ao, da = raster(D, N, D['lip'], D['lid'], D['ao']); pos, lip, lid, ao = pos[s_], lip[s_], lid[s_], ao[s_]; x, y, z = np.abs(pos[..., 0]), pos[..., 1], pos[..., 2]; f = D['g'] == 'f'; W, H = AW * fk, AH * fk; C = D['C']; ax, ay = x - C[0], y - C[1]; P_ = D['P']
    t1, t2 = [np.asarray(alt.crop((j * AW, reihe * AH, (j + 1) * AW, (reihe + 1) * AH)).resize((W, H), Image.BICUBIC)) / 255. for j in (0, 1)]; t1 = t1.copy(); t1[..., 0] = np.clip(gaussian_filter(lip, 3) * 1.15, 0, 1) * (z > .09)
    # Sommersprossen: viele kleine, auf Wangen und Nase dicht, zu Stirn und Kinn hin weniger
    rng = np.random.default_rng(8); wo = gl(P_[:, 2], .05, .10) * np.clip(.07 + 1.1 * gs(np.hypot((np.abs(P_[:, 0]) - .022) / 1.9, P_[:, 1] - .797), .019), 0, 1) * gl(P_[:, 1], .715, .735); S = punkte(D, 11, wo, 51); d, i = abstand(pos, S, z > .03, .003); gr = rng.uniform(.0004, .0011, len(S)); st = rng.uniform(.15, .75, len(S)); t1[..., 1] = np.exp(-(d / gr[i]) ** 3) * st[i] * (1 - t1[..., 0])
    fe = brauen(f, C)(pos[..., 0], y) * (z > .06)
    ml = D['ml'](x); wm = D['mb']; sp = gs(y - ml, .0007) * (1 - gl(x, wm * .88, wm * 1.04)) * (z > .10) * .50; lidf = np.clip(gaussian_filter(lid, 3), 0, 1) * gl(ay, .000, .004) * (z > .085)
    return np.concatenate([t1, t2, np.stack([fe, sp, lidf], -1)], 1)
def merkmale(K, D):   # Nase, Mund, Kinn am neuen Netz messen
    P = D['P']; m = np.abs(P[:, 0]) < .004; v = P[m]; na = v[(v[:, 1] > .76) & (v[:, 1] < .81)]; D['nase'] = na[na[:, 2].argmax()]; ki = v[(v[:, 1] > .69) & (v[:, 1] < .73)]; D['kinn'] = ki[ki[:, 2].argmax()]
    Tq = K['Q']; e = np.sort(np.concatenate([np.stack([Tq[:, i], Tq[:, (i + 1) % 4]], 1) for i in range(4)]), 1); u, c = np.unique(e, axis=0, return_counts=True); r = np.unique(u[c == 1]); p = yup(K['P'])[r]; r = p[(np.abs(p[:, 0]) < .045) & (p[:, 1] > .72) & (p[:, 1] < .785) & (p[:, 2] > .08)]
    k = D['lip'] > .5; L = P[k]; D['mb'] = np.abs(L[:, 0]).max(); D['mund'] = np.array([0, np.median(r[np.abs(r[:, 0]) < .012, 1]), L[:, 2].max()]); c = np.polyfit(r[:, 0] ** 2, r[:, 1], 1); D['ml'] = lambda x: c[1] + c[0] * x ** 2; print(D['g'], 'Nase', D['nase'].round(4), 'Mund', D['mund'].round(4), 'halbe Breite', D['mb'].round(4), 'Kinn', D['kinn'].round(4), 'Auge', K['C'].round(4))
def einer(a):   # ein Geschlecht: beide Modelle, Masken und feine Bilder
    Q_, Z, g, L, reihe, netz = a; alt = Image.open(f'{Q_}/gesicht.webp').convert('RGB'); K = kopf(g); K['g'] = g; ao = None; M, FEIN = None, []
    for n in L:
        D = baue(n, K, Q_, Z); D.update(g=g, C=K['C'])
        if netz: continue
        merkmale(K, D); D['X'] = yup(K['X']); ao = schatten(D, D['ball']) if ao is None else ao; D['ao'] = ao; D['ao0'] = np.percentile(ao[(D['P'][:, 1] > .84) & (D['P'][:, 1] < .88) & (D['P'][:, 2] > .08)], 60); farbe(n, D, Q_, Z, FEIN if n == L[0] else None)
        if n == L[0]: M = masken(D, alt, reihe)
    return M, FEIN
if __name__ == '__main__':   # PROBE=1: nur mensch und frau (zum schnellen Ansehen)
    from multiprocessing import get_context
    Q_, Z = sys.argv[1:3]; pr = bool(os.environ.get('PROBE')); J = [(Q_, Z, 'm', ('mensch', 'kleid_m')[:1 if pr else 2], 0, len(sys.argv) > 3), (Q_, Z, 'f', ('frau', 'kleid')[:1 if pr else 2], 1, len(sys.argv) > 3)]
    with get_context('fork').Pool(2) as p: E = p.map(einer, J)
    if E[0][0] is not None:
        bild = lambda a: Image.fromarray(np.round(np.clip(a, 0, 1) * 255).astype('u1')); bild(np.concatenate([e[0] for e in E], 0)).resize((int(AW * 3 * MF), int(AH * 2 * MF)), Image.LANCZOS).save(f'{Z}/gesicht.webp', quality=90, method=6)
        for k, nn_, q in ((0, 'gesichtf', 84), (1, 'gesichtr', 80)): bild(np.concatenate([e[1][0][k] for e in E], 1)).save(f'{Z}/{nn_}.webp', quality=q, method=6)
