# Handhaltungen für Griff, Bogensehne, Abzug und Buch. Beugt die Finger der fertigen Figuren Gelenk für Gelenk,
# bis jedes Glied den Schaft berührt; der Daumen legt sich von der anderen Seite darüber.
# Aufruf:  KOERPER=<Ordner mit mensch.pkl, frau.pkl>  MPFB=<Ordner mpfb2>  python3 haende.py AUSGABE.bin
# Ergebnis (modelle/haende.bin): je Netz die Punkte der Hände in jeder Haltung, dazu die Lage des Schafts in der Hand.
import json, os, pickle, struct, sys
import numpy as np
from scipy.optimize import minimize
from scipy.spatial import cKDTree

HIER = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HIER, '..', '..', 'modelle')
KP, MP = os.environ['KOERPER'], os.environ['MPFB']
DT = np.dtype([('p', '<i2', 3), ('r', '<i2'), ('n', 'i1', 4), ('t', 'i1', 4), ('u', '<u2', 2), ('j', 'u1', 4), ('w', 'u1', 4)])
FI = {1: 'thumb', 2: 'index', 3: 'middle', 4: 'ring', 5: 'pinky'}
GRAD = np.pi / 180
# übliche Beugung der drei Gelenke beim Umfassen eines Stiels (Grad), je Finger
WEIT = {2: 190, 3: 195, 4: 200, 5: 200}      # so weit reicht die Fingerkuppe um den Schaft (Grad ab Handfläche)
RUHE = {2: (42, 92, 42), 3: (56, 92, 46), 4: (65, 90, 46), 5: (68, 82, 44)}
nrm = lambda v: v / np.linalg.norm(v)


def rot(ax, a):
    x, y, z = nrm(ax)
    K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


def um(p, R):
    """Drehung R um den Punkt p"""
    t = np.eye(4)
    t[:3, :3], t[:3, 3] = R, p - R @ p
    return t


mal = lambda M, X: X @ M[:3, :3].T + M[:3, 3]


class Hand:
    """Eine Hand in Ruhelage (gestreckte Finger), Blender-Achsen"""

    def __init__(s, D, FW, sd):
        s.log = []
        s.sd, s.X, s.FW = sd, D['B0'][:13380], FW
        J = D['J']
        s.f = lambda k, j: np.asarray(J['joint-%s-finger-%d-%d' % (sd, k, j)], float)
        s.w = np.asarray(J['joint-%s-hand' % sd], float)
        s.d = nrm(sum(s.f(k, 1) for k in (2, 3, 4, 5)) / 4 - s.w)
        a = s.f(2, 1) - s.f(5, 1)
        s.a = nrm(a - s.d * (a @ s.d))
        n = np.cross(s.a, s.d)
        s.n = n * np.sign(n @ (s.f(1, 4) - s.f(3, 1)))
        s.g = {k: [np.nonzero(FW['%s_0%d_%s' % (FI[k], j, sd)] > .55)[0] for j in (1, 2, 3)] for k in FI}
        s.pa = np.nonzero(FW['hand_' + sd] > .8)[0]
        # Beugeachse je Finger: in der Handfläche quer zum Finger
        s.ax = {k: nrm(np.cross(s.f(k, 4) - s.f(k, 1), s.n)) for k in (2, 3, 4, 5)}

    def finger(s, k, w, spreiz=0):
        """Matrizen der drei Glieder; w = Beugewinkel"""
        M, r = np.eye(4), []
        for j in (1, 2, 3):
            R = rot(s.ax[k], w[j - 1])
            if j == 1 and spreiz:
                R = R @ rot(s.n, spreiz)
            M = M @ um(s.f(k, j), R)
            r.append(M.copy())
        return r

    def daumen(s, x):
        """x = Drehung im Sattelgelenk (Abspreizen, Gegenüberstellen, Rollen), dann Beugung der beiden anderen Gelenke"""
        t = nrm(s.f(1, 2) - s.f(1, 1))
        b = nrm(np.cross(t, s.n))
        M = um(s.f(1, 1), rot(s.n, x[0]) @ rot(b, x[1]) @ rot(t, x[2]))
        r = [M.copy()]
        for j, w in ((2, x[3]), (3, x[4])):
            M = M @ um(s.f(1, j), rot(s.bd, w))
            r.append(M.copy())
        return r

    # Beugeachse des Daumens: senkrecht zu seiner Länge, Kuppe zeigt schräg zur Handfläche und zu den Fingern
    @property
    def bd(s):
        t = nrm(s.f(1, 4) - s.f(1, 2))
        return nrm(np.cross(t, nrm(s.n * .75 - s.a * .66)))


def abstand(X, c, u):
    q = X - c
    return np.linalg.norm(q - np.outer(q @ u, u), axis=1)


def greife(H, r, neig=20, vor=-.030, grenz=((100, 112, 80),) * 4, fest={}, daumen=True, tief=.006):
    """Finger um einen Schaft mit Radius r schließen. neig = Schräglage des Schafts in der Hand"""
    u = nrm(H.a + np.tan(neig * GRAD) * H.d)                 # Schaft, zeigt zur Zeigefingerseite
    m = sum(H.f(k, 1) for k in (2, 3, 4, 5)) / 4 + H.d * vor
    # Schaft liegt auf der Handfläche unter den Knöcheln auf; der Daumenballen gibt nach und zählt nicht
    q = H.X[H.pa] - H.w
    pa = H.X[H.pa][(q @ H.d > .55 * np.linalg.norm(H.f(3, 1) - H.w)) & (np.abs((H.X[H.pa] - m) @ H.a) < .032)]
    h = .08
    while abstand(pa, m + H.n * h, u).min() > r - tief:
        h -= .0005
    c = m + H.n * h
    H.log.append(('Tiefe', round(h, 4)))
    M = {}
    for i, k in enumerate((2, 3, 4, 5)):
        if k in fest:
            M[k] = H.finger(k, [x * GRAD for x in fest[k]])
            continue
        v = [H.g[k][j][::2] for j in (0, 1, 2)]

        def g(w):
            """Jedes Glied soll den Schaft gerade berühren, das Endglied beugt sich etwa zu zwei Dritteln wie das Mittelglied"""
            Q = H.finger(k, w)
            e = 0
            q = mal(Q[2], H.X[v[2]]).mean(0) - c                # Fingerkuppe muss auf die Gegenseite des Schafts
            lage = np.arctan2(q @ H.d, -(q @ H.n)) % (2 * np.pi)
            e += 60 * (max(0, WEIT[k] * GRAD - lage) ** 2 + max(0, lage - 265 * GRAD) ** 2) + (200 if lage < 1 else 0)
            for j in (0, 1, 2):
                t = abstand(mal(Q[j], H.X[v[j]]), c, u).min() - r + .0010
                e += (t * 1000) ** 2 * ((.02, .25, 1)[j] if t > 0 else 3)
            return e + sum(((x - o * GRAD) / .45) ** 2 for x, o in zip(w, RUHE[k])) + 3000 * sum(max(0, x - o * GRAD, -x) ** 2 for x, o in zip(w, grenz[i]))
        # erst grob alle Beugungen durchprobieren, dann die drei besten verfeinern
        start = sorted(((g((x, y, z)), (x, y, z)) for x in np.arange(.3, 1.75, .13) for y in np.arange(.35, 1.9, .15) for z in (.2, .5, .8, 1.1)))
        best = min((minimize(g, x0, method='Nelder-Mead', options=dict(maxiter=160, xatol=.004, fatol=.01)) for _, x0 in start[:3]), key=lambda o: o.fun)
        M[k] = H.finger(k, best.x)
        H.log += [(k, (best.x / GRAD).round().tolist(), round(best.fun, 2))]
    if daumen:
        andere = np.concatenate([mal(M[k][j], H.X[H.g[k][j]]) for k in (2, 3, 4, 5) for j in (0, 1, 2)])
        tr = cKDTree(andere)
        tv = [H.g[1][j][::2] for j in (0, 1, 2)]
        # Ziel: Daumenkuppe liegt außen auf dem Mittelfinger (Mittel- und Endglied), knapp unter dem Zeigefinger
        zi = mal(M[3][1], H.X[H.g[3][1]]).mean(0) * .45 + mal(M[3][2], H.X[H.g[3][2]]).mean(0) * .55 + u * .006
        q = zi - c
        q -= u * (q @ u)
        ziel = c + nrm(q) * (np.linalg.norm(q) + .0165) + u * ((zi - c) @ u)

        def f(x):
            Q = H.daumen(x)
            P = [mal(Q[j], H.X[tv[j]]) for j in (0, 1, 2)]
            sp = P[2].mean(0)
            e = 900 * ((sp - ziel) ** 2).sum()
            for p in P:
                e += 60 * (np.clip(r - .001 - abstand(p, c, u), 0, 1) ** 2).sum() + 40 * (np.clip(.0045 - tr.query(p)[0], 0, 1) ** 2).sum()
            return e + .006 * (x[0] ** 2 + .5 * x[1] ** 2 + 2 * x[2] ** 2) + .003 * (np.clip(-np.array(x[3:]), 0, 9) ** 2 * 40).sum() + .0012 * (x[3] ** 2 + x[4] ** 2)
        best = min((minimize(f, x0, method='L-BFGS-B', bounds=[(-1.0, 1.0), (-1.2, 1.2), (-.7, .7), (-.05, 1.0), (-.05, 1.1)]) for x0 in ((0, .5, 0, .4, .4), (0, -.5, 0, .4, .4), (.4, 0, 0, .3, .5), (-.4, 0, 0, .3, .5))), key=lambda o: o.fun)
        H.log += [('daumen', best.x.round(2).tolist(), float(best.fun), float(np.linalg.norm(mal(H.daumen(best.x)[2], H.X[tv[2]]).mean(0) - ziel)))]
        M[1] = H.daumen(best.x)
    return M, c, u


def fest(H, w, daumen, punkt, neig=0):
    """Haltung mit vorgegebenen Winkeln. punkt(M) liefert die Stelle, an der Sehne oder Buch liegt"""
    M = {k: H.finger(k, [x * GRAD for x in w[k][:3]], (w[k][3] if len(w[k]) > 3 else 0) * GRAD) for k in (2, 3, 4, 5)}
    M[1] = H.daumen(daumen)
    return M, punkt(M), nrm(H.a + np.tan(neig * GRAD) * H.d)


HALT = {
    # Schwert, Axt, Stange, Bogen
    'faust': lambda H: greife(H, .0145),
    # Abzug der Armbrust: Zeigefinger lang nach vorn, die übrigen Finger halten den Schaft
    'abzug': lambda H: greife(H, .0165, fest={2: (38, 40, 18)}),
    # Bogensehne: drei Finger haken sich mit dem letzten Gelenk ein, kleiner Finger und Daumen bleiben weg
    'sehne': lambda H: fest(H, {2: (18, 66, 44), 3: (22, 72, 46), 4: (26, 68, 44), 5: (48, 78, 40)}, (-.25, .15, 0, .5, .45),
                            lambda M: (mal(M[3][1], H.f(3, 3)[None])[0] + mal(M[3][0], H.f(3, 2)[None])[0]) / 2 + H.n * .004 - H.d * .017),
    # Buch: liegt auf der flachen Hand, der Daumen hält die Seite
    'buch': lambda H: fest(H, {2: (14, 16, 8, -5), 3: (10, 14, 8), 4: (12, 16, 8, 4), 5: (16, 20, 10, 9)}, (-.30, -.35, 0, .25, .25),
                           lambda M: H.w + H.d * .085 + H.n * .030),
}


def laden(n):
    b = open(os.path.join(MOD, n + '.bin'), 'rb').read()
    l = struct.unpack('<I', b[4:8])[0]
    h = json.loads(b[8:8 + l])
    return h, np.frombuffer(b, DT, h['v'], 8 + l), np.frombuffer(b, '<u2', h['i'], 8 + l + h['v'] * 28)


def gewichte():
    FW = {}
    for k, l in json.load(open(MP + '/rigs/standard/weights.game_engine.json'))['weights'].items():
        a = np.zeros(13380)
        for i, w in l:
            if i < 13380:
                a[i] = w
        FW[k] = a
    return FW


def locker(D, sd):
    """Fingerhaltung, mit der die Figuren gebaut sind (siehe human.py)"""
    J = D['J']
    f = lambda k, j: np.asarray(J['joint-%s-finger-%d-%d' % (sd, k, j)], float)
    pn = nrm(np.cross(f(2, 1) - f(5, 1), f(3, 1) - J['joint-%s-hand' % sd]))
    pn *= np.sign(pn @ (f(1, 4) - f(3, 1))) or 1
    r = {}
    for k in FI:
        M = np.eye(4)
        r[k] = []
        for j in (1, 2, 3):
            M = M @ um(f(k, j), rot(np.cross(f(k, j + 1) - f(k, j), pn), ((.75, 1., .7) if k > 1 else (.15, .35, .35))[j - 1]))
            r[k].append(M.copy())
    return r


def misch(G, M):
    """Matrizen je Punkt: G[k][j] = Gewicht des Glieds, Rest bleibt in Ruhe"""
    n = len(G[1][0])
    A = np.tile(np.eye(4), (n, 1, 1))
    for k in FI:
        for j in (0, 1, 2):
            A += G[k][j][:, None, None] * (M[k][j] - np.eye(4))
    return A


def main(aus):
    FW, kopf, daten, pos = gewichte(), dict(k=list(HALT), n={}, g={}), [], 0
    for koerper, netze in (('mensch', ('mensch', 'kleid_m', 'rs_ritter_m')), ('frau', ('frau', 'rs_ritter_f'))):
        D = pickle.load(open(os.path.join(KP, koerper + '.pkl'), 'rb'))
        B = D['B'][:13380]
        H = {s: Hand(D, FW, s) for s in 'lr'}
        P = {s: {k: f(H[s]) for k, f in HALT.items()} for s in 'lr'}
        L = {s: locker(D, s) for s in 'lr'}
        for s in 'lr':
            kopf['g'].setdefault(koerper, {})[s] = {k: [[round(float(x), 5) for x in (v[0], v[2], -v[1])] for v in (c, u, H[s].d, H[s].n)] for k, (_, c, u) in P[s].items()}
        nah = np.nonzero(sum(FW[b + '_' + s] for b in ['hand', 'lowerarm'] + ['%s_0%d' % (f, j) for f in FI.values() for j in (1, 2, 3)] for s in 'lr') > .2)[0]
        tr = cKDTree(B[nah])
        for n in netze:
            h, v, ix = laden(n)
            a, z = h['r']['chest' if n.startswith('rs_') else 'hands']
            i = np.unique(ix[a:a + z])
            i = i[np.where((v['j'][i] == 11) | (v['j'][i] == 12), v['w'][i], 0).sum(1) > 12]
            p = v['p'][i] / 32767 * h['s']
            p = np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1)
            zb = lambda x: np.stack([x[:, 0], -x[:, 2], x[:, 1]], 1)
            nn, tt = zb(v['n'][i][:, :3] / 127.), zb(v['t'][i][:, :3] / 127.)
            d, q = tr.query(p, k=3)
            w = 1 / (d + .0015) ** 2
            w /= w.sum(1, keepdims=True)
            erg = {k: [p.copy(), nn.copy(), tt.copy()] for k in HALT}
            for s, sg in (('l', 1), ('r', -1)):
                m = p[:, 0] * sg > 0
                G = {k: [(FW['%s_0%d_%s' % (FI[k], j, s)][nah][q[m]] * w[m]).sum(1) for j in (1, 2, 3)] for k in FI}
                A0 = np.linalg.inv(misch(G, L[s]))
                for k in HALT:
                    A = misch(G, P[s][k][0]) @ A0
                    e = erg[k]
                    e[0][m] = np.einsum('nij,nj->ni', A[:, :3, :3], p[m]) + A[:, :3, 3]
                    N = np.linalg.inv(A[:, :3, :3]).transpose(0, 2, 1)
                    e[1][m] = np.einsum('nij,nj->ni', N, nn[m])
                    e[2][m] = np.einsum('nij,nj->ni', A[:, :3, :3], tt[m])
            yu = lambda x: np.stack([x[:, 0], x[:, 2], -x[:, 1]], 1)
            ein = lambda x: np.round(x / np.linalg.norm(x, axis=1, keepdims=True).clip(1e-6) * 127).astype('i1')
            kopf['n'][n] = [pos, len(i)]
            teil = [i.astype('<u2').tobytes()]
            for k in HALT:
                teil += [np.round(yu(erg[k][0]) / h['s'] * 32767).astype('<i2').tobytes()]
            for k in HALT:
                teil += [ein(yu(erg[k][1])).tobytes(), ein(yu(erg[k][2])).tobytes()]
            b = b''.join(teil)
            b += bytes(-len(b) % 4)
            daten.append(b)
            pos += len(b)
        for s in 'l':
            print(koerper, *H[s].log, sep='\n  ')
    k = json.dumps(kopf, separators=(',', ':')).encode()
    k += b' ' * (-len(k) % 4)
    open(aus, 'wb').write(b'AKF1' + struct.pack('<I', len(k)) + k + b''.join(daten))


if __name__ == '__main__':
    main(sys.argv[1])
