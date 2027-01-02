# Körper in schlichter Unterwäsche für die Ansicht im Editor: modelle/haut_m, haut_f (.bin, _f.webp, _n.webp).
# Kopf und Hände kommen weiter aus mensch/frau, hier sind Rumpf, Arme, Beine, Füße und die Wäsche: Boxershorts beim Mann, Slip bei der Frau (beides 'hose'), BH für beide ('top', beim Mann nur mit Oberweite).
# Unter dem Stoff gibt es keine Haut. Teile: haut, brusthaut (nur beim Mann, wenn kein Oberteil), hose, top
# Aufruf: python3 unterwaesche.py MODELLORDNER ZIEL   (nach JEDEM Lauf von gesicht2.py: hellt auch den Kragen- und Ärmelschatten auf der Haut von Kopf und Händen auf)
import sys, json, struct, pickle
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt
from scipy.spatial import cKDTree
import gesicht2 as g2
from gesicht2 import maske, F, FT, G, VT, NB, KOERPER, MUND, TYP, glatt, normalen, tangenten, satz, yup, gl, gs
VT = np.array(VT)
def rauschen(N, k, rng):
    q = gaussian_filter(rng.normal(size=(N, N)), k, mode='wrap'); return q / q.std()
def lies(p):
    r = open(p, 'rb').read(); k = struct.unpack_from('<I', r, 4)[0]; h = json.loads(r[8:8 + k]); a = np.frombuffer(r, TYP, h['v'], 8 + k); return h, a, np.frombuffer(r, '<u2', h['i'], 8 + k + 28 * h['v']).astype(int)
def schnitt(A, T, f):   # Dreiecke an f = 0 abschneiden, f > 0 bleibt. A = alle Werte je Punkt
    neu, X, mi = [], list(A), {}
    def ecke(a, b):
        k = (min(a, b), max(a, b))
        if k not in mi: t = f[a] / (f[a] - f[b]); mi[k] = len(X); X.append(A[a] * (1 - t) + A[b] * t)
        return mi[k]
    for t in T:
        i = [v for v in t if f[v] > 0]
        if len(i) == 3: neu.append(list(t))
        elif i:
            while not (f[t[0]] > 0 and f[t[2]] <= 0): t = np.roll(t, 1)
            if len(i) == 1: neu.append([t[0], ecke(t[0], t[1]), ecke(t[0], t[2])])
            else: p, q = ecke(t[1], t[2]), ecke(t[0], t[2]); neu += [[t[0], t[1], p], [t[0], p, q]]
    X = np.array(X); T = np.array(neu); ids, inv = np.unique(T, return_inverse=True); return X[ids], inv.reshape(-1, 3)
def boxer(p): return np.minimum(.160 - p[:, 1], p[:, 1] + .112) * (np.abs(p[:, 0]) < .30) - (np.abs(p[:, 0]) >= .30)
def slip(p):   # normaler Slip: Bund auf der Hüfte, Beinausschnitt steigt nach außen an, hinten tiefer als vorn
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; h = 1 - gl(z, -.01, .09); q = np.maximum(x - .030, 0)
    bein = y + .085 - np.minimum(q * (1.30 - .42 * h), .190 - .02 * h); return np.minimum.reduce([(.152 - y), bein * .72, .215 - x])
def bh(p):   # BH: zwei Körbchen, Unterbrustband rundum, Träger über die Schultern
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; v = gl(z, .035, .075); h = 1 - v
    band = np.minimum(y - (.374 + .008 * h), (.397 + .016 * h) - y); korb = np.minimum((1 - np.sqrt(((x - .078) / .080) ** 2 + ((y - .446) / np.where(y > .446, .088, .073)) ** 2)) * .08, z - .045)
    m = .098 - .020 * h * gl(y, .40, .55); t = np.minimum(np.minimum(.0085 - np.abs(x - m), y - .395), .70 - y); return np.minimum(np.maximum.reduce([band, korb, t, np.minimum.reduce([.045 - x, y - .376, .428 - y, z - .045])]), .215 - x)
def feiner(X, T, wo, mal):   # Dreiecke im Bereich wo vierteln, damit schmale Träger und runde Kanten sauber werden. Nachbarn werden passend mitgeteilt
    X = list(X); T = [tuple(t) for t in T]
    for _ in range(mal):
        teil = wo(np.array(X)); mi = {}; neu = []
        def m(a, b):
            if not (teil[a] and teil[b]): return None
            k = (min(a, b), max(a, b))
            if k not in mi: mi[k] = len(X); X.append((X[a] + X[b]) / 2)
            return mi[k]
        for a, b, c in T:
            x, y, z = m(a, b), m(b, c), m(c, a); n = sum(q is not None for q in (x, y, z))
            if n == 3: neu += [(a, x, z), (x, b, y), (z, y, c), (x, y, z)]
            elif n == 1:
                if x is not None: neu += [(a, x, c), (x, b, c)]
                elif y is not None: neu += [(b, y, a), (y, c, a)]
                else: neu += [(c, z, b), (z, a, b)]
            else: neu.append((a, b, c))
        T = neu
    return np.array(X), np.array(T)
def locker(P, N, Q, W):   # lockere kurze Hose: Raumgitter um die Hüfte, Vertiefungen bis 5 cm werden überspannt (schließen), dann weiche Oberfläche
    from skimage.measure import marching_cubes
    from scipy.ndimage import distance_transform_edt as edt
    i = np.unique(Q); i = i[(P[i, 1] > -.26) & (P[i, 1] < .30) & (W[i][:, 7:13].sum(1) < .3)]; T = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]); T = T[np.isin(T, i).all(1)]
    rng = np.random.default_rng(1); w = rng.dirichlet([1, 1, 1], (len(T), 24)); S = np.einsum('tkj,tjc->tkc', w, P[T]).reshape(-1, 3); Sn = np.einsum('tkj,tjc->tkc', w, N[T]).reshape(-1, 3); v = .005; lo = np.array([-.30, -.24, -.22]); g = np.stack(np.meshgrid(*[lo[k] + v * np.arange(n) for k, n in enumerate((121, 105, 105))], indexing='ij'), -1)
    d, j = cKDTree(S).query(g.reshape(-1, 3), k=6, workers=-1); sd = np.median(((g.reshape(-1, 3)[:, None] - S[j]) * Sn[j]).sum(2), 1).reshape(g.shape[:3]); nah = d[:, 0].reshape(sd.shape); drin = sd < 0; aus = edt(~drin) * v; zu = aus <= .026; tief = edt(np.pad(zu, 1, mode='edge'))[1:-1, 1:-1, 1:-1] * v; f = gaussian_filter(tief - .026, 1.8)
    p, t, n, _ = marching_cubes(f, -.0045, spacing=(v * 1,) * 3, step_size=3); p = p + lo; f = normalen(p, t); c = np.sign((f * (p - p.mean(0)))[:, [0, 2]].sum()); t = t if c > 0 else t[:, ::-1]; n = normalen(p, t); return p, n, t
def huelle(p, w, breite=.014):   # Stoff überspannt Vertiefungen: waagerechte Schnitte auf ihre konvexe Hülle bringen, w = Stärke je Punkt
    from scipy.spatial import ConvexHull
    o = p.copy()
    for i in np.nonzero(w > .01)[0]:
        n = p[np.abs(p[:, 1] - p[i, 1]) < breite][:, [0, 2]]
        if len(n) < 12: continue
        c = np.array([0, (n[:, 1].min() + n[:, 1].max()) / 2]); d = p[i, [0, 2]] - c; r = np.hypot(*d); d = d / (r + 1e-9); q = ConvexHull(n).equations; k = q[:, :2] @ d; m = k > 1e-6; R = (-(q[m, 2] + q[m, :2] @ c) / k[m]).min(); o[i, [0, 2]] = c + d * (r + (max(R, r) - r) * w[i])
    return o
naht = {}
def baue(g, Q_, Z):
    n = 'mensch' if g == 'm' else 'frau'; d = pickle.load(open(f'{KOERPER}/{n}.pkl', 'rb')); B, B0, W = d['B'], d['B0'], d['WB']; hw = W[:, 3] + W[:, 4]
    k = [i for i, a in enumerate(G) if a == 'body' and len(F[i]) == 4]; Q = np.array([F[i] for i in k]); QT = np.array([FT[i] for i in k]); c = B0[Q].mean(1)
    kopf = ~((hw[Q].mean(1) < .02) & ~((c[:, 2] > .60) & (np.abs(c[:, 0]) < .13))) & (c[:, 2] >= .575); hand = W[Q][:, :, [11, 12]].sum(2).mean(1) > .25
    voll = MUND[Q].min(1) <= .75; N0 = normalen(glatt(B, Q[voll], NB), np.concatenate([Q[voll][:, [0, 1, 2]], Q[voll][:, [0, 2, 3]]]))
    Qs = Q[~hand & voll]; QTs = QT[~hand & voll]; m = ~kopf & ~hand & voll; m &= ~(hw[Q].mean(1) > .5); Q, QT = Q[m], QT[m]; P = yup(glatt(B, Q, NB)); N = yup(N0); Ps = yup(glatt(B, Qs, NB))
    # Brustkorb ohne Einzelheiten: betroffene Punkte aus ihrer Umgebung neu ausgleichen
    sp = maske('aureolae') > .02; e_ = np.unique(np.sort(np.concatenate([Qs[:, [i, (i + 1) % 4]] for i in range(4)]), 1), axis=0); 
    for _ in range(2): sp[e_[sp[e_].any(1)].ravel()] = True
    gr = np.bincount(e_.ravel(), minlength=NB)[:, None]; lap = lambda X: (lambda q: (np.add.at(q, e_[:, 0], X[e_[:, 1]]), np.add.at(q, e_[:, 1], X[e_[:, 0]]), q / np.maximum(gr, 1) - X)[2])(np.zeros_like(X)); feld = sp | False
    for X in (P, Ps):
        for _ in range(400): X[feld] += .5 * lap(X)[feld]
        weit = feld.copy()
        for _ in range(2): weit[e_[weit[e_].any(1)].ravel()] = True
        for _ in range(6): X[weit] += .4 * lap(X)[weit]
    Tn = np.concatenate([Qs[:, [0, 1, 2]], Qs[:, [0, 2, 3]]]); Ns = normalen(Ps, Tn); N[weit] = Ns[weit]
    h, a, I = lies(f'{Q_}/{n}.bin'); s = h['s']; bild = np.asarray(Image.open(f'{Q_}/{n}_f.webp').convert('RGB')).astype(float) / 255
    # Nahtpunkte zu Kopf und Händen: gleiche Richtung und Farbe wie dort
    ids = np.unique(np.r_[I[slice(*np.cumsum(h['r']['head']))], I[slice(*np.cumsum(h['r']['hands']))]]); kp = a['p'][ids] * s / 32767.; e = np.sort(np.concatenate([Q[:, [i, (i + 1) % 4]] for i in range(4)]), 1); u, z = np.unique(e, axis=0, return_counts=True); r = np.unique(u[z == 1])
    ab, j = cKDTree(kp).query(P[r]); print(g, len(Q), 'Vierecke, Naht', len(r), 'größter Abstand', ab.max().round(4)); ok = ab < .012; r, j = r[ok], ids[j[ok]]; P[r] = a['p'][j] * s / 32767.; nn = a['n'][j][:, :3] / 127.; N[r] = nn
    uvk = a['u'][j] / 65535 * [bild.shape[1], bild.shape[0]] ; fb = gaussian_filter(bild, (2, 2, 0))[np.clip(uvk[:, 1], 0, bild.shape[0] - 1).astype(int), np.clip(uvk[:, 0], 0, bild.shape[1] - 1).astype(int)]; ha = slice(*np.cumsum(h['r']['head'])); hi_ = np.unique(I[ha]); hp = a['p'][hi_] * s / 32767.; st_ = hi_[(np.abs(hp[:, 0]) < .03) & (hp[:, 1] > .855) & (hp[:, 1] < .885) & (hp[:, 2] > .09)]; us = a['u'][st_] / 65535 * [bild.shape[1], bild.shape[0]]
    mitte = np.median(bild[us[:, 1].astype(int), us[:, 0].astype(int)], 0) * [.97, .95, .95]; print('Hautton', mitte.round(3), fb.min(0).round(2), fb.max(0).round(2))
    di = cKDTree(P[r]).query(P[:NB], k=1)[0][:, None]; ton = np.tile(mitte, (NB, 1)); naht[g] = (P[r], mitte)
    T = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]); TT = np.concatenate([QT[:, [0, 1, 2]], QT[:, [0, 2, 3]]]); key, inv = np.unique(np.stack([T.ravel(), TT.ravel()], 1), axis=0, return_inverse=True); T = inv.reshape(-1, 3); o = key[:, 0]; U = VT[key[:, 1]] * [1, -1] + [0, 1]; Ts = np.concatenate([Qs[:, [0, 1, 2]], Qs[:, [0, 2, 3]]]); TTs = np.concatenate([QTs[:, [0, 1, 2]], QTs[:, [0, 2, 3]]]); key, inv = np.unique(np.stack([Ts.ravel(), TTs.ravel()], 1), axis=0, return_inverse=True); Ts = inv.reshape(-1, 3); os_ = key[:, 0]; Us = VT[key[:, 1]] * [1, -1] + [0, 1]; As = np.c_[Ps[os_], Ns[os_], Us, W[os_]]
    # Verdeckung und kleine Farbunterschiede je Punkt
    import bpy
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    b = BVHTree.FromPolygons(P.tolist(), Q.tolist()); q = np.arange(48) + .5; zz = np.sqrt(1 - q / 48); H = np.stack([np.sqrt(1 - zz * zz) * np.cos(q * 2.39996), np.sqrt(1 - zz * zz) * np.sin(q * 2.39996), zz], -1); ao = np.ones(NB)
    for i in np.unique(Q):
        t = np.cross(N[i], [0, 1, 0] if abs(N[i][1]) < .9 else [1, 0, 0]); t /= np.linalg.norm(t); R = H @ np.stack([t, np.cross(N[i], t), N[i]]); y = Vector(P[i] + N[i] * .002); ao[i] = np.mean([1 if (l := b.ray_cast(y, Vector(v), .12)[3]) is None else (l / .12) ** .7 for v in R])
    ao = np.clip(ao / np.percentile(ao[np.unique(Q)], 60), 0, 1); tief = (1 - ao) * (1 - np.exp(-(di[:, 0] / .03) ** 2)); f_ = ton * np.stack([1 - .34 * tief, 1 - .52 * tief, 1 - .56 * tief], -1); J = {k: np.array([v[0], v[2], -v[1]]) for k, v in d['J'].items() if len(np.shape(v)) == 1}
    for nme, r_, st in (('knee', .055, .6), ('elbow', .045, .6), ('ankle', .06, .4)):
        for sd in 'lr':
            if f'joint-{sd}-{nme}' in J: g_ = gs(np.linalg.norm(P - J[f'joint-{sd}-{nme}'], axis=1), r_) * st; f_ = f_ * (1 - g_[:, None] * np.array([.02, .09, .09]))
    fu = gl(-P[:, 1], .74, .80)[:, None]; f_ = f_ * (1 - fu * np.array([.02, .08, .08]))
    # Textur: Farbe der Punkte in die Abwicklung malen
    M = 512; Fb = np.zeros((M, M, 3)); da = np.zeros((M, M), bool); Fo = f_[o]
    for t in T:
        A, Bq, C = q = U[t] * M - .5; lo = np.floor(q.min(0)).astype(int).clip(0, M - 1); hi = np.ceil(q.max(0)).astype(int).clip(0, M - 1); dd = (Bq[0] - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (Bq[1] - A[1])
        if abs(dd) < 1e-9: continue
        gx, gy = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1)); w1 = ((gx - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (gy - A[1])) / dd; w2 = ((Bq[0] - A[0]) * (gy - A[1]) - (gx - A[0]) * (Bq[1] - A[1])) / dd; mm = (w1 > -.05) & (w2 > -.05) & (w1 + w2 < 1.05); w1, w2 = w1[mm][:, None], w2[mm][:, None]; Fb[gy[mm], gx[mm]] = Fo[t[0]] * (1 - w1 - w2) + Fo[t[1]] * w1 + Fo[t[2]] * w2; da[gy[mm], gx[mm]] = True
    i = distance_transform_edt(~da, return_distances=False, return_indices=True); Fb = Fb[tuple(i)]; rng = np.random.default_rng(4); fl = rauschen(M, 7, rng) * .5 + rauschen(M, 2.5, rng) * .5; Fb *= 1 + np.stack([.005 * fl, -.012 * fl, -.012 * fl], -1)
    # untere Hälfte: Stoff, nur Helligkeit und Gewebe
    L_ = gaussian_filter(Fb.mean(2), 9); L_ = np.clip(L_ / np.percentile(L_[da], 70), .72, 1.05); web = np.sin(np.arange(M) * 1.9); St = (L_ * (.90 + .018 * web[:, None] * web[None] + .012 * rauschen(M, 1.2, rng)))[..., None] * np.ones(3); Fb = np.concatenate([Fb, St]); k_ = slice(int(.60 * M), int(.835 * M)); z_ = int(.662 * M)   # freie Ecke: Stoffstück für die Hose mit Bund und Saum, liegt nach Höhe (y) und Breite (x + z)
    hoehe = np.arange(M) / M - .805; naht_ = 1 - .16 * sum(np.exp(-((hoehe - y) / .0022) ** 2) for y in (.134, -.102)) ; naht_ = naht_ * np.where(hoehe > .136, 1.08, .90) * (1 - .10 * np.exp(-((hoehe - .148) / .0016) ** 2)); Fb[M + z_:, k_] = ((.90 + .018 * web[:, None] * web[None] + .014 * rauschen(M, 1.2, rng) + .012 * rauschen(M, 9, rng)) * naht_[:, None])[z_:, k_, None]
    Image.fromarray(np.round(Fb.clip(0, 1) * 255).astype('u1')).save(f'{Z}/haut_{g}_f.webp', quality=90, method=6)
    hh = rauschen(256, .8, rng) * .06; gy, gx = np.gradient(hh); nm = np.full((256, 256, 3), 255.); nm[..., :2] = 127.5 + np.stack([-gx, gy], -1) * 127.5 * .5; Image.fromarray(np.round(nm.clip(0, 255)).astype('u1')).save(f'{Z}/haut_{g}_n.webp', quality=88, method=6)
    # Teile
    A = np.c_[P[o], N[o], U, W[o]]; teile = []; unterhose = boxer if g == 'm' else slip; hos = unterhose(A[:, :3]); innen = .010 if g == 'm' else .012; eng = .014
    def dazu(name, X, t, r_):
        p, nq, uq, wq = X[:, :3], X[:, 3:6], X[:, 6:8], X[:, 8:]; nq = nq / (np.linalg.norm(nq, axis=1, keepdims=True) + 1e-9); teile.append((name, satz(p, nq, tangenten(p, nq, uq, t), uq * [1, .5], wq, r_, s), t))
    X, t = schnitt(A, T, innen - hos); tp = bh(X[:, :3]); Y, tt = schnitt(X, t, eng - tp); dazu('haut', Y, tt, 0)
    if g == 'm': Y, tt = schnitt(X, t, tp - eng); dazu('brusthaut', Y, tt, 0)
    for name, fn, dick in (('hose', unterhose, .0065 if g == 'm' else .0045), ('top', bh, .0050)):
        if name == 'hose' and g == 'm':
            p, nn, t = locker(Ps, Ns, Qs, W); hat = np.unique(Qs); hat = hat[W[hat][:, 7:13].sum(1) < .3]; dj, j = cKDTree(Ps[hat]).query(p, k=6); wj = 1 / (dj + .01) ** 2; Wn = (W[hat][j] * wj[..., None]).sum(1); Wn /= Wn.sum(1, keepdims=True); w0 = np.arctan2(p[:, 0], p[:, 2]) / (2 * np.pi)
            X, t = schnitt(np.c_[p, nn, .30 + .25 * np.abs(p[:, 0]) / .3, 1.5 + p[:, 1], Wn], t, fn(p)); X[:, 6:8] = np.c_[.71 + .45 * X[:, 0] + .25 * X[:, 2], 1.805 + X[:, 1]]; dazu(name, X, t, 1); continue
        X, t = feiner(As, Ts, (lambda X: (X[:, 1] > -.14) & (X[:, 1] < .18) & (np.abs(X[:, 0]) < .23)) if name == 'hose' else (lambda X: (X[:, 1] > .33) & (X[:, 1] < .68) & (np.abs(X[:, 0]) < .19)), 2); X, t = schnitt(X, t, fn(X[:, :3])); ort, inv = np.unique(np.round(X[:, :3] * 2e4).astype(int), axis=0, return_inverse=True); inv = inv.ravel(); nw = len(ort); p = np.zeros((nw, 3)); p[inv] = X[:, :3]; tw = inv[t]; e = np.concatenate([tw[:, [0, 1]], tw[:, [1, 2]], tw[:, [2, 0]]]); es = np.sort(e, 1); u, z = np.unique(es, axis=0, return_counts=True); rand = np.zeros(nw, bool); rand[u[z == 1].ravel()] = True; grad = np.bincount(u.ravel(), minlength=nw)[:, None]
        n0 = normalen(p, tw); start = p.copy(); stark = lambda p: 0 * p[:, 1]
        def eben(p, zahl):
            for it in range(zahl): q = np.zeros_like(p); np.add.at(q, u[:, 0], p[u[:, 1]]); np.add.at(q, u[:, 1], p[u[:, 0]]); q = p + (q / np.maximum(grad, 1) - p) * (.45 if it % 2 == 0 else -.46); q[rand] = p[rand]; p = q
            return p
        p = eben(p, 40 if name == 'hose' else 24)   # Stoff liegt glatt an
        n0 = normalen(p, tw); tiefe = ((p - start) * n0).sum(1); p = p + n0 * (np.maximum(0, -tiefe) + dick)[:, None]; nn = normalen(p, tw)
        # Saum: schmaler umgelegter Rand
        X[:, :3], X[:, 3:6] = p[inv], nn[inv]; X[:, 7] += 1; dazu(name, X, t, 1)
    R, VB, IB, bv, bi = {}, [], [], 0, 0
    for q, b_, t in teile: R[q] = [bi, t.size]; VB.append(b_); IB.append(t.ravel() + bv); bv += len(b_); bi += t.size
    hd = dict(v=bv, i=bi, s=s, r=R, b=h['b'], j=h['j'], boden=h['boden']); j = json.dumps(hd, separators=(',', ':')).encode(); j += b' ' * ((4 - len(j) % 4) % 4)
    open(f'{Z}/haut_{g}.bin', 'wb').write(b'AKM1' + struct.pack('<I', len(j)) + j + np.concatenate(VB).tobytes() + np.concatenate(IB).astype('<u2').tobytes()); print({q: r[1] // 3 for q, r in R.items()}, bv, 'Punkte')
if __name__ == '__main__':
    for g in 'mf': baue(g, *sys.argv[1:3])
    # Der Schatten des Kragens und der Ärmel war fest in die Haut gemalt. Am Übergang zum Körper gilt jetzt der freie Hautton
    for n, g in (('mensch', 'm'), ('kleid_m', 'm'), ('frau', 'f'), ('kleid', 'f')):
        Q_, Z = sys.argv[1:3]; h, a, I = lies(f'{Q_}/{n}.bin'); bild = np.asarray(Image.open(f'{Q_}/{n}_f.webp').convert('RGB')).astype(float) / 255; M = bild.shape[0]; P, mitte = naht[g]; baum = cKDTree(P); w_ = np.zeros((M, M))
        for teil, weit in (('head', .050), ('hands', .040)):
            t = I[slice(*np.cumsum(h['r'][teil]))].reshape(-1, 3); p = a['p'] * h['s'] / 32767.; d = baum.query(p)[0]; hoch = p[:, 1] if teil == 'head' else p[:, 1] * 0; w = np.exp(-(np.maximum(0, d - .02) / weit) ** 2) * (1 - gl(hoch, .655, .70)); U = a['u'] / 65535 * M - .5
            for q in t:
                if w[q].max() < .01: continue
                A, B, C = U[q]; lo = np.floor(U[q].min(0)).astype(int).clip(0, M - 1); hi = np.ceil(U[q].max(0)).astype(int).clip(0, M - 1); dd = (B[0] - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (B[1] - A[1])
                if abs(dd) < 1e-9: continue
                gx, gy = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1)); w1 = ((gx - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (gy - A[1])) / dd; w2 = ((B[0] - A[0]) * (gy - A[1]) - (gx - A[0]) * (B[1] - A[1])) / dd; m = (w1 > -.6) & (w2 > -.6) & (w1 + w2 < 1.6); w_[gy[m], gx[m]] = np.maximum(w_[gy[m], gx[m]], (w[q[0]] * (1 - w1 - w2) + w[q[1]] * w1 + w[q[2]] * w2)[m].clip(0, 1))
        w_ = gaussian_filter(w_, 1.5)[..., None]; bild = bild * (1 - w_) + mitte * w_
        # Leere Stellen neben der Haut mit der nächsten Hautfarbe füllen: sonst zieht das Schwarz von Weitem als dunkler Strich in Hals und Handgelenke
        from PIL import ImageDraw
        def deckt(teile): k = Image.new('L', (M, M)); z = ImageDraw.Draw(k); [z.polygon([tuple(v) for v in a['u'][q] / 65535 * M - .5], fill=1) for r in teile for q in I[slice(*np.cumsum(h['r'][r]))].reshape(-1, 3)]; return np.asarray(k) > 0
        haut = deckt(('head', 'hands')); rest = deckt([r for r in h['r'] if r not in ('head', 'hands')]); leer = ~haut & ~rest; d, i = distance_transform_edt(~haut, return_indices=True); m = leer & (d < 40) & (d < distance_transform_edt(~rest))   # nur wo Haut näher liegt als Stoff oder Leder
        bild[m] = bild[tuple(i)][m]
        Image.fromarray(np.round(bild * 255).astype('u1')).save(f'{Z}/{n}_f.webp', quality=93, method=6)
