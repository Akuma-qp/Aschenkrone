# Baustoffe für Häuser: ein Atlas 2048x2048 aus 16 kachelbaren Feldern (Farbe + Höhe -> Relief und Verschattung), alles berechnet, keine fremden Bilder.
# Aufruf: python bau_tex.py <zielordner> [feld ...]; schreibt bau_f.webp (Farbe) und bau_n.webp (Relief), Zwischenstände als <feld>.npz
# Feldnummern (Spalte + 4*Zeile, Zeile 0 oben) stehen in FELD und werden von bau.py gelesen
import sys, os, math, numpy as np
from scipy import ndimage as ndi
from PIL import Image
FELD = dict(putz=0, bruch=1, quader=2, ziegel=3, balken=4, bretter=5, tuer=6, fenster=7, stroh=8, schindel=9, tuer2=10, orient=11, lehm=12, backstein=13, fliesen=14, misc=15)
N, S, R = 960, 512, 16                                    # Rechengröße, Feldgröße, Rand (Wiederholung gegen Farbsäume)
yy, xx = np.mgrid[0:N, 0:N] / N
rng = np.random.default_rng(5)


def noise(sx, sy=None, seed=0, n=N):
    """kachelbares, weiches Rauschen, Korngröße sx, sy in Anteilen der Feldbreite; Mittel 0, Streuung 1"""
    a = np.random.default_rng(seed).normal(size=(n, n))
    a = ndi.gaussian_filter(a, (max(.4, (sy or sx) * n / 2), max(.4, sx * n / 2)), mode='wrap')
    return (a - a.mean()) / a.std()


def fbm(s, seed=0, o=4, ax=1):
    r = sum(noise(s / 2 ** i, s * ax / 2 ** i, seed * 31 + i) * .55 ** i for i in range(o))
    return r / r.std()


ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
mix = lambda a, b, t: np.asarray(a) * (1 - t[..., None]) + np.asarray(b) * t[..., None]
grau = lambda v: np.repeat(v[..., None], 3, 2)


def voronoi(P, warp=.0, seed=0, sy=1.0):
    """kachelbar: Nummer der Zelle und Abstand zum Rand"""
    k = len(P)
    X, Y = xx + warp * noise(.06, seed=seed), yy + warp * noise(.06, seed=seed + 1)
    d1, d2, i1 = np.full((N, N), 9.), np.full((N, N), 9.), np.zeros((N, N), int)
    for i, (px, py) in enumerate(P):
        dx, dy = np.abs(X - px) % 1, np.abs(Y - py) % 1
        d = np.hypot(np.minimum(dx, 1 - dx), np.minimum(dy, 1 - dy) * sy)
        n = d < d1
        d2 = np.where(n, d1, np.minimum(d2, d))
        i1 = np.where(n, i, i1)
        d1 = np.where(n, d, d1)
    return i1, d2 - d1


def putz(grob=1., strohig=0):
    h = fbm(.22, 3) * 2.2 * grob + fbm(.035, 4) * 1.3 * grob + noise(.004, seed=9) * .5
    kelle = fbm(.16, 12, 2, .35) * 1.6                                         # Kellenstriche
    h = h + kelle
    c = .80 + .030 * fbm(.30, 5) + .022 * fbm(.05, 6)
    c = grau(c) * [1.0, .985, .955]
    fl = ss(.7, 2.0, fbm(.24, 8)) * .30                                        # Verfärbungen
    c = mix(c, c * [.86, .80, .70], fl)
    riss = np.abs(fbm(.20, 14, 3))
    r = ss(.030, .0, riss) * ss(.4, 1.2, fbm(.3, 15)) * (.35 if strohig else 0)
    h -= r * 4
    c = c * (1 - .35 * r[..., None])
    if strohig:                                                                # Lehm mit Häcksel
        for k in range(260):
            x, y, a, l = rng.random(), rng.random(), rng.uniform(0, math.pi), rng.uniform(.012, .035)
            for t in np.linspace(-1, 1, 26):
                i, j = int((y + math.sin(a) * l * t) * N) % N, int((x + math.cos(a) * l * t) * N) % N
                c[i, j] = c[i, j] * .6 + np.array([.95, .88, .68]) * .4
                h[i, j] += 1.2
    return c, h


def steine(P, sy, fuge, hoch, farben, seed, rauh=1., warp=.012):
    i, e = voronoi(P, warp, seed, sy)
    k = len(P)
    r = np.random.default_rng(seed)
    f = ss(fuge * .35, fuge * 1.0, e)
    rund = np.sqrt(np.clip((e - fuge * .4) / .06, 0, 1))
    n1, n2 = fbm(.09, seed + 3), fbm(.02, seed + 4)
    kipp = r.normal(0, 1, (k, 2))
    lx = (xx - np.array([p[0] for p in P])[i] + .5) % 1 - .5
    ly = (yy - np.array([p[1] for p in P])[i] + .5) % 1 - .5
    H = r.uniform(.72, 1.1, k)[i]
    h = f * (hoch * H * (.45 + .55 * rund) + rauh * (n1 * 1.7 + n2 * .9) + (lx * kipp[i, 0] + ly * kipp[i, 1]) * hoch * 1.6)
    C = np.array(farben)[r.integers(0, len(farben), k)] * r.uniform(.84, 1.12, (k, 1))
    c = C[i] * (1 + .055 * n1 + .05 * n2)[..., None]
    c = c * (.80 + .20 * rund)[..., None]
    m = grau(.62 + .05 * fbm(.03, seed + 7)) * [1, .96, .88]
    c = mix(m, c, f)
    return c, h + (1 - f) * noise(.008, seed=seed + 8) * .8, i, e


def lloyd(n, seed, sy, it=14):
    r = np.random.default_rng(seed)
    P = r.random((n, 2))
    q = np.stack(np.meshgrid(np.arange(96) / 96, np.arange(96) / 96), -1).reshape(-1, 2)
    for _ in range(it):
        d = np.abs(q[:, None] - P[None])
        d = np.minimum(d, 1 - d)
        a = np.argmin(np.hypot(d[..., 0], d[..., 1] * sy), 1)
        for k in range(n):
            m = q[a == k]
            if len(m):
                e = (m - P[k] + .5) % 1 - .5
                P[k] = (P[k] + e.mean(0)) % 1
    return P


def bruch():
    P = lloyd(30, 4, 1.75, 5)
    F = [(.66, .64, .60), (.60, .59, .57), (.72, .68, .60), (.57, .56, .54), (.68, .63, .55)]
    c, h, i, e = steine(P, 1.75, .016, 16, F, 11)
    moos = ss(1.0, 2.2, fbm(.12, 44) - (h - 8) * .06) * .55
    return mix(c, np.array([.42, .45, .28]) * (1 + .2 * fbm(.01, 45))[..., None], moos), h


def quader(reihen=4, je=2, fuge=.010, rund=.020, seed=21, farben=None, hoch=9, versatz=.5):
    r = np.random.default_rng(seed)
    row = np.floor(yy * reihen).astype(int)
    Y = yy * reihen - row
    sh = np.array([(k % 2) * versatz + r.uniform(-.10, .10) * (versatz > 0) for k in range(reihen)])
    X = xx * je + sh[row] + .03 * 0
    col = np.floor(X).astype(int) % je
    fx = X - np.floor(X)
    ew = noise(.03, seed=seed + 1) * .0016 + noise(.008, seed=seed + 2) * .0008
    dx, dy = np.minimum(fx, 1 - fx) / je + ew, np.minimum(Y, 1 - Y) / reihen + ew
    k = np.minimum(dx, dy) - .35 * np.maximum(0, rund - np.maximum(dx, dy) * 0 - np.hypot(np.maximum(0, rund - dx), np.maximum(0, rund - dy)) * 0) * 0
    ecke = rund - np.hypot(np.maximum(0, rund - dx), np.maximum(0, rund - dy))
    k = np.minimum(k, ecke)
    f = ss(fuge * .35, fuge * .9, k)
    idx = row * je + col
    n = reihen * je
    C = np.array(farben or [(.68, .67, .64), (.62, .61, .59), (.72, .70, .65), (.65, .63, .58)])
    C = C[r.integers(0, len(C), n)] * r.uniform(.86, 1.10, (n, 1))
    n1, n2 = fbm(.07, seed + 3), fbm(.015, seed + 4)
    ab = ss(1.2, 2.2, fbm(.05, seed + 5)) * 5                                  # abgeplatzte Stellen
    prof = np.sqrt(np.clip((k - fuge * .35) / .022, 0, 1))
    h = f * (hoch * r.uniform(.8, 1.08, n)[idx] * (.5 + .5 * prof) + n1 * 1.0 + n2 * .9 - ab)
    c = C[idx] * (1 + .05 * n1 + .05 * n2 - .025 * ab)[..., None] * (.82 + .18 * prof)[..., None]
    c = mix(grau(.58 + .05 * noise(.01, seed=seed + 6)) * [1, .96, .89], c, f)
    return c, h


def holz(seed, laengs='x', kn=3, alt=1.):
    """Maserung entlang x; gibt Helligkeit (Mittel um .6) und Höhe"""
    v = fbm(.012, seed, 3) * 0
    warp = noise(.5, .10, seed + 1) * .012 + noise(.2, .05, seed + 2) * .005
    r = np.random.default_rng(seed + 9)
    Y = yy + warp
    ast = np.zeros((N, N))
    for _ in range(kn):
        px, py, s = r.random(), r.random(), r.uniform(.010, .018)
        dx, dy = (xx - px + .5) % 1 - .5, (yy - py + .5) % 1 - .5
        d = np.hypot(dx / 2.6, dy) / s
        Y = Y + np.sign(dy) * s * .9 * np.exp(-(d / 1.8) ** 2)
        ast = np.maximum(ast, np.exp(-(d / .9) ** 4))
    fein = noise(.55, .0035, seed + 3) * .5 + noise(.30, .0018, seed + 4) * .35 + noise(.8, .012, seed + 5) * .5
    iy = (Y * N).astype(int) % N
    ix = (xx * N).astype(int) % N
    fein = fein[iy, ix]
    riss = ss(1.35, 2.1, noise(.34, .0040, seed + 6)[iy, ix]) * alt
    c = .60 + .085 * fein + .035 * fbm(.2, seed + 7) - .26 * riss - .22 * ast
    return c, fein * .9 - riss * 5 - ast * 1.0


def balken():
    c, h = np.zeros((N, N, 3)), np.zeros((N, N))
    T = [(1.0, .93, .85), (.93, .86, .78), (1.04, .98, .90), (.88, .82, .76)]
    for k in range(4):                                                         # vier Streifen übereinander
        a, b = holz(60 + k * 20, kn=2)
        m = np.floor(yy * 4) == k
        beil = noise(.05, .16, 70 + k) * 1.6                                   # Spuren vom Beil
        c[m] = (a[..., None] * T[k])[m]
        h[m] = (b * 1.3 + beil)[m]
    return c, h


def bretter(n=5, seed=140, ton=None, naegel=True):
    a, b = holz(seed, kn=5)
    a, b = a.T, b.T                                                            # senkrecht
    r = np.random.default_rng(seed)
    k = np.floor(xx * n).astype(int)
    f = xx * n - k
    v = r.integers(0, N, n)
    iy = ((yy * N).astype(int) + v[k]) % N
    ix = (xx * N).astype(int)
    a, b = a[iy, ix], b[iy, ix]
    e = np.minimum(f, 1 - f) / n + noise(.004, .06, seed + 2) * .0006
    g = ss(.002, .0055, e)
    T = r.uniform(.84, 1.12, (n, 1)) * np.array([[1, .95, .88]])
    c = a[..., None] * T[k] * (.35 + .65 * g)[..., None]
    h = b + g * (9 + r.uniform(-1.5, 1.5, n)[k]) + (f - .5) * r.uniform(-3, 3, n)[k]
    if naegel:
        for i in range(n):
            for y in (.10, .60):
                for dx in (.28, .72):
                    d = np.hypot(xx - (i + dx) / n, yy - y - r.uniform(-.006, .006))
                    m = ss(.0052, .0036, d)
                    c = mix(c, [.20, .18, .17], m)
                    h += m * 3 - ss(.011, .005, d) * 1.2
    return c, h


def ziegel(reihen=8, je=8, seed=31):
    """Biberschwanz-Dach: Reihen halb versetzt, jede überdeckt die nächste (unten = Traufe)"""
    r = np.random.default_rng(seed)
    c, h = grau(np.full((N, N), .25)), np.zeros((N, N))
    n1, n2 = fbm(.05, seed + 1), fbm(.012, seed + 2)
    for q in range(-1, reihen + 1):                                            # q = 0 oben; spätere Reihen liegen darüber? nein: obere überdecken untere
        pass
    for q in range(reihen, -2, -1):
        X = xx * je + (q % 2) * .5
        k = np.floor(X).astype(int)
        f = X - k - .5
        kk = k % je
        m_ = (q % reihen) * je + kk
        dr = r.normal(0, 1, (reihen, je))
    R1 = np.random.default_rng(seed + 9)
    hell, kip, vers, warm = R1.normal(1, .115, reihen * je), R1.normal(0, 1, reihen * je), R1.normal(0, .035, reihen * je), R1.normal(0, 1, reihen * je)
    best = np.full((N, N), -1e9)
    for q in range(-1, reihen + 2):
        X = xx * je + (q % 2) * .5
        k = np.floor(X).astype(int)
        f = X - k - .5
        m_ = (q % reihen) * je + k % je
        t = yy * reihen - q + vers[m_]                                          # 0 = Oberkante sichtbar, 1 = Unterkante
        rand = 1.02 - .30 * (1 - np.sqrt(np.clip(1 - (f * 2.02) ** 2, 0, 1)))   # runder Schwanz
        spalt = ss(.5, .470, np.abs(f))
        drin = (t < rand) & (t > -1.1)
        e = np.minimum((rand - t) / reihen, (.5 - np.abs(f)) / je)
        z = (t + .9) * 9.0 + 5 * np.sqrt(np.clip(e / .010, 0, 1)) * .6 + kip[m_] * f * 3.2 + (1 - (f * 2) ** 2) * 1.6 + (spalt - 1) * 6
        z = np.where(drin, z, -1e9)
        n = z > best
        best = np.where(n, z, best)
        kante = np.clip(e / .006, 0, 1)
        C = np.stack([1 + .012 * warm[m_], np.ones((N, N)), 1 - .018 * warm[m_]], -1) * hell[m_][..., None] * .66
        C = C * (1 + .055 * n1 + .06 * n2)[..., None] * (.80 + .20 * kante)[..., None] * (1 - .10 * ss(.55, .0, t))[..., None]
        c = np.where(n[..., None], C, c)
    h = best + n2 * .7
    fl = ss(1.1, 2.0, fbm(.03, seed + 5)) * .30                                 # Flechten
    return mix(c, [.74, .74, .66], fl), h


def schindel(reihen=7, seed=51):
    r = np.random.default_rng(seed)
    best, c = np.full((N, N), -1e9), np.zeros((N, N, 3))
    a, b = holz(150, kn=1)
    a, b = a.T, b.T
    for q in range(-1, reihen + 2):
        rr = np.random.default_rng(seed + q % reihen)
        w = rr.uniform(.6, 1.4, 10)
        x = np.concatenate([[0], np.cumsum(w) / w.sum()])
        X = (xx + rr.random()) % 1
        k = np.searchsorted(x, X, 'right') - 1
        k = np.clip(k, 0, 9)
        e = np.minimum(X - x[k], x[k + 1] - X)
        t = yy * reihen - q + rr.normal(0, .06, 10)[k]
        z = (t + .9) * 8 + 3 * ss(.0, .006, e) + rr.normal(0, 1.2, 10)[k] + b[(np.arange(N)[:, None] + rr.integers(0, N, 10)[k]) % N, np.arange(N)[None]] * .8
        z = np.where((t < 1.02) & (t > -1.1), z, -1e9)
        n = z > best
        best = np.where(n, z, best)
        C = a[(np.arange(N)[:, None] + rr.integers(0, N, 10)[k]) % N, np.arange(N)[None]][..., None] * rr.uniform(.80, 1.18, (10, 1))[k] * [1, .985, .96]
        C = C * (.45 + .55 * ss(.0, .005, e))[..., None] * (.8 + .2 * ss(0, .02, 1.02 - t))[..., None]
        c = np.where(n[..., None], C, c)
    return c, best


def stroh():
    h = np.zeros((N, N))
    c = grau(np.full((N, N), .5))
    a = noise(.0035, .22, 81) * .6 + noise(.007, .4, 82) * .5 + noise(.0018, .10, 83) * .5
    lagen = 3
    t = (yy * lagen + .035 * noise(.05, seed=84) + .02 * noise(.012, seed=85)) % 1
    h = a * 3.2 + t * 15
    v = .62 + .105 * a + .04 * fbm(.12, 86)
    c = v[..., None] * [1.05, .95, .74] * (.62 + .38 * ss(0, .16, t))[..., None] * (1.0 - .15 * ss(.9, 1, t))[..., None]
    return c, h


# ---- Türen, Fenster: Bild steht auf dem Kopf nie; u nach rechts, v nach unten
def beschlag(c, h, m, hoch=5, ton=(.17, .165, .17)):
    n = fbm(.012, 200)
    c = mix(c, np.array(ton) * (1 + .16 * n)[..., None], m)
    return c, h + m * (hoch + n * .5)


def tuer(teil):
    """zwei Felder übereinander: Bohlentür mit Bändern, Ring und Nägeln; teil 0 oben, 1 unten"""
    c, h = bretter(5, 170 + teil * 0, naegel=False)
    Y = yy + teil                                                              # 0..2
    c = c * [.98, .92, .85]
    m = np.zeros((N, N))
    for y in (.38, 1.62):                                                      # Langbänder mit Lilienende
        s = ss(.036, .030, np.abs(Y - y) + .012 * xx) * ss(.90, .885, xx)
        m = np.maximum(m, s)
        for q in (-1, 1):
            d = np.abs(np.hypot((xx - .80), (Y - y - q * .055)) - .052)
            m = np.maximum(m, ss(.015, .010, d) * (xx > .77))
        m = np.maximum(m, ss(.034, .028, np.hypot((xx - .92) * .8, Y - y)))
    c, h = beschlag(c, h, m)
    n = np.zeros((N, N))
    for y in (.38, 1.62):
        for x in (.06, .24, .42, .60, .75):
            n = np.maximum(n, np.clip(1 - (np.hypot(xx - x, Y - y) / .014) ** 2, 0, 1))
    for y in (.12, 1.0, 1.88):
        for i in range(5):
            for dx in (.3, .7):
                n = np.maximum(n, np.clip(1 - (np.hypot(xx - (i + dx) / 5, Y - y) / .012) ** 2, 0, 1))
    c, h = beschlag(c, h, ss(0, .2, n), 0, (.23, .225, .23))
    h = h + np.sqrt(n) * 6
    pl = ss(.052, .046, np.hypot(xx - .86, (Y - 1.02)))                         # Ringgriff
    c, h = beschlag(c, h, pl, 3)
    ring = ss(.016, .011, np.abs(np.hypot(xx - .86, Y - 1.08) - .055))
    c, h = beschlag(c, h, ring, 8, (.30, .285, .27))
    return c, h


def fenster():
    """links Bleiglasfenster mit Rahmen (0-.5), rechts Laden (.5-1)"""
    c, h = np.zeros((N, N, 3)), np.zeros((N, N))
    X = xx * 2
    U = X % 1
    # Glas
    a = noise(.05, seed=210) * .6 + noise(.25, seed=211)
    g = grau(.13 + .035 * a) * [.78, 1.0, 1.10] + (ss(.2, 1.6, a + (U - yy) * 1.4))[..., None] * np.array([.10, .13, .15])
    r1, r2 = (U * 4 + yy * 5) % 1, (U * 4 - yy * 5) % 1
    blei = ss(.055, .035, np.minimum(np.minimum(r1, 1 - r1), np.minimum(r2, 1 - r2)))
    zelle = np.floor(U * 4 + yy * 5) * 7 + np.floor(U * 4 - yy * 5) * 13
    rz = np.random.default_rng(3).normal(0, 1, (400, 3))
    z = rz[(zelle.astype(int)) % 400]
    g = g * (1 + .22 * z[..., :1])
    gh = blei * 3 + (r1 - .5) * z[..., 1] * 5 + (r2 - .5) * z[..., 2] * 5
    g = mix(g, [.20, .20, .21], blei)
    W, wh = holz(220, kn=2)
    Wt, wt = W.T, wh.T
    d = np.minimum(np.minimum(U, 1 - U) * .5, np.minimum(yy, 1 - yy) * 1.0)      # Abstand zum Außenrand in Feldbreiten
    rahmen = np.maximum(ss(.050, .046, d), np.maximum(ss(.020, .016, np.abs(U - .5) * .5), ss(.018, .014, np.abs(yy - .38))))
    q = np.where((np.minimum(U, 1 - U) * .5 < np.minimum(yy, 1 - yy)) | (np.abs(U - .5) * .5 < .02), Wt, W)
    fr = q[..., None] * [1.0, .95, .88]
    prof = np.minimum(1, np.abs(d - .046) / .008)
    L = mix(g, fr, rahmen)
    Lh = gh * (1 - rahmen) + rahmen * (16 + wh * .8) - 0
    # Laden: Bretter mit Querleisten
    b, bh = bretter(6, 230, naegel=False)
    leiste = np.maximum(ss(.050, .044, np.abs(yy - .16)), ss(.050, .044, np.abs(yy - .84)))
    ds = np.abs((yy - .22) / .56 - U)
    schr = ss(.085, .070, ds) * (yy > .2) * (yy < .8)
    ls = np.maximum(leiste, schr)
    b = mix(b, W[..., None] * [1.02, .97, .90], ls)
    bh = bh + ls * 9
    herz = np.minimum(np.hypot((U - .44) / 1.0, (yy - .345) * 2), np.hypot((U - .56), (yy - .345) * 2))
    mm = xx >= .5
    c, h = np.where(mm[..., None], b, L), np.where(mm, bh, Lh)
    return c, h


def orient():
    """links geschnitztes Holzgitter (Maschrabijja), rechts beschlagene Tür"""
    X = xx * 2
    U = X % 1
    W, wh = holz(240, kn=1)
    Wt, wt = W.T, wh.T
    n = 6
    a, b = (U * n) % 1 - .5, (yy * n * 2) % 1 - .5
    st = np.maximum(ss(.10, .07, np.abs(a)), ss(.10, .07, np.abs(b)))
    kug = ss(.24, .20, np.hypot(a, b))
    kr = ss(.07, .045, np.abs(np.hypot(np.abs(a) - .5, np.abs(b) - .5) - .30))
    m = np.maximum(np.maximum(st, kug), kr)
    g = mix(np.full((N, N, 3), .045), Wt[..., None] * [1, .93, .84], m)
    gh = m * 10 + kug * np.sqrt(np.clip(1 - (np.hypot(a, b) / .24) ** 2, 0, 1)) * 7
    d = np.minimum(np.minimum(U, 1 - U) * .5, np.minimum(yy, 1 - yy))
    r = ss(.045, .040, d)
    g = mix(g, W[..., None] * [1, .94, .86], r)
    gh = gh * (1 - r) + r * 18
    # Tür: Stern in Feldern, Nägel
    t = Wt[..., None] * [1, .92, .82] * .95
    th = wt * 1.0
    a, b = (U * 2) % 1 - .5, (yy * 4) % 1 - .5
    q1, q2 = np.maximum(np.abs(a), np.abs(b)), (np.abs(a) + np.abs(b)) / math.sqrt(2)
    stern = np.minimum(q1, q2)
    k = ss(.018, .010, np.abs(stern - .29))
    k2 = ss(.022, .014, np.abs(q1 - .48))
    t = t * (1 - .45 * k - .5 * k2)[..., None]
    th = th - k * 5 - k2 * 7 + ss(.29, .27, stern) * 4
    c, h = np.where((xx >= .5)[..., None], t, g), np.where(xx >= .5, th, gh)
    n = np.zeros((N, N))
    for i in range(2):
        for j in range(4):
            for da, db in ((0, 0), (.46, .46)):
                n = np.maximum(n, np.clip(1 - (np.hypot((U - (i + .5 + da) / 2) * .5, yy - (j + .5 + db) / 4) / .013) ** 2, 0, 1) * (xx >= .5))
    c, h = beschlag(c, h, ss(0, .2, n), 0, (.62, .48, .24))
    return c, h + np.sqrt(n) * 7


def fliesen():
    """glasierte Fliesen mit Achteckstern, hell, wird eingefärbt"""
    n = 4
    a, b = (xx * n) % 1 - .5, (yy * n) % 1 - .5
    q1, q2 = np.maximum(np.abs(a), np.abs(b)), (np.abs(a) + np.abs(b)) / math.sqrt(2)
    st = np.minimum(q1, q2)
    fuge = ss(.015, .007, .5 - q1)
    k = np.floor(xx * n).astype(int) * 5 + np.floor(yy * n).astype(int) * 17
    r = np.random.default_rng(8).normal(0, 1, 200)[k % 200]
    c = grau(.70 + .035 * r + .03 * fbm(.03, 260)) * [1, 1, 1.0]
    linie = ss(.016, .010, np.abs(st - .30))
    c = mix(c, [.93, .92, .87], np.maximum(linie, ss(.12, .115, st)))
    c = mix(c, [.52, .52, .54], ss(.36, .365, st) * ss(.49, .48, q1) * .55)
    c = mix(c, [.50, .47, .42], fuge)
    return c, -fuge * 7 + fbm(.05, 261) * .8 + linie * .8


def misc():
    """vier Viertel: Eisen, Gold, Stoff / Hirnholz (oben links, oben rechts, unten links, unten rechts)"""
    c, h = np.zeros((N, N, 3)), np.zeros((N, N))
    n = fbm(.03, 280)
    ei, ho = grau(.24 + .03 * n) * [1, .98, .98], n * 1.5 + noise(.012, seed=281)
    ei = mix(ei, [.34, .22, .14], ss(.9, 2, fbm(.05, 283)) * .7)
    go, gh = grau(.80 + .05 * n) * [1.0, .78, .36], n * .9
    f = 110
    web = np.sin(xx * f * 6.283) * np.sign(np.sin(yy * f * 3.1416)) * .5 + np.sin(yy * f * 6.283) * .5
    st, sh = grau(.74 + .045 * web + .025 * fbm(.15, 284)), web * 1.2 + fbm(.2, 285, 2) * 2
    u, v = (xx * 2) % 1 - .5, (yy * 2) % 1 - .5
    r = np.hypot(u, v) + .010 * noise(.12, seed=286)
    ring = np.sin(r * 150 + 2 * noise(.2, seed=287)) * .5
    an = np.arctan2(v, u)
    ri = ss(.955, .99, np.cos(an * 5 + 3 * r)) * ss(.03, .2, r)
    hi, hh = (grau(.60 + .06 * ring) * [1, .88, .70]) * (1 - .4 * ri)[..., None], ring * 1.2 - ri * 5
    for (a, b), (cc, h_) in {(0, 0): (ei, ho), (1, 0): (go, gh), (0, 1): (st, sh), (1, 1): (hi, hh)}.items():
        m = (np.floor(xx * 2) == a) & (np.floor(yy * 2) == b)
        c[m], h[m] = cc[m], h_[m]
    return c, h


BAU = dict(putz=putz, bruch=bruch, quader=quader, ziegel=ziegel, balken=balken, bretter=bretter, tuer=lambda: tuer(0), tuer2=lambda: tuer(1), fenster=fenster, stroh=stroh, schindel=schindel,
           orient=orient, lehm=lambda: putz(1.5, 1), backstein=lambda: quader(8, 4, .007, .008, 23, [(.60, .36, .27), (.66, .42, .30), (.52, .31, .25), (.62, .44, .34)], 7), fliesen=fliesen, misc=misc)
AO = dict(putz=.5, lehm=.6, misc=.4, balken=.7)
OFFEN = ('tuer', 'tuer2')


def feld(k, d):
    c, h = BAU[k]()
    ao = np.ones((N, N))
    md = 'wrap'
    for s, st in ((3, .040), (9, .045), (24, .030)):                            # Verschattung: tiefer als die Umgebung = dunkler
        ao -= np.clip(ndi.gaussian_filter(h, s, mode=md) - h, 0, 14) * st * AO.get(k, 1)
    ao = np.clip(ao, .25, 1)
    c = np.clip(c * ao[..., None], 0, 1)
    k2 = 1.6
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2
    n = np.stack([-gx * k2 * .5, gy * k2 * .5, np.ones_like(h)], -1)              # +y im Relief = nach oben im Bild
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    I = S - 2 * R
    f = lambda a: a.reshape(I, 2, I, 2, 3).mean((1, 3))
    np.savez_compressed(os.path.join(d, k + '.npz'), c=(np.pad(f(c), ((R, R), (R, R), (0, 0)), 'wrap') * 255 + .5).astype(np.uint8), n=(np.pad(f(n), ((R, R), (R, R), (0, 0)), 'wrap') * 127 + 128).astype(np.uint8))
    print('fertig', k, c.mean((0, 1)).round(2), flush=True)


if __name__ == '__main__':
    d = sys.argv[1]
    os.makedirs(d, exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[2] == 'pack':
        C, Nn = np.zeros((4 * S, 4 * S, 3), np.uint8), np.zeros((4 * S, 4 * S, 3), np.uint8)
        for k, i in FELD.items():
            z = np.load(os.path.join(d, k + '.npz'))
            C[i // 4 * S:i // 4 * S + S, i % 4 * S:i % 4 * S + S], Nn[i // 4 * S:i // 4 * S + S, i % 4 * S:i % 4 * S + S] = z['c'], z['n']
        for a, n, q in ((C, 'bau_f', 84), (Nn, 'bau_n', 80)):
            Image.fromarray(a).save(os.path.join(sys.argv[3], n + '.webp'), quality=q, method=5)
    else:
        for k in sys.argv[2:] or list(BAU):
            feld(k, d)
