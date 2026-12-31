# Ergänzt modelle/natur.* um Wüstenpflanzen, Totholz, Knochen und Riesenpilze (untere Hälfte des Bildatlas).
# Läuft nach natur.py und beliebig oft: neue Teile werden jedes Mal abgeschnitten und neu angehängt. Karten vorher mit karten.py palme|akazie|salbei|duerr.
import json, math, os, struct
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'modelle', '')
NAT = '/tmp/work/nat/'
A = 2048
DT = [('p', '<i2', 3), ('r', '<i2'), ('n', 'i1', 4), ('t', 'i1', 4), ('u', '<u2', 2), ('w', 'u1', 4)]
CARD = dict(palme=(0, 1024, 256, 1024), akazie=(1024, 1024, 512, 512), salbei=(1024, 1536, 512, 512), duerr=(1536, 1536, 512, 512), eiche=(0, 0, 512, 512), fichte=(512, 0, 512, 512), zweig=(256, 1536, 512, 512))
HALB = ('palmr', 'kaktus')                                       # Rinden mit 512 statt 1024 Bildpunkten Höhe, darunter liegt die Karte zweig
BARK = dict(palmr=(256, 1024), kaktus=(512, 1024), totholz=(768, 1024), eicher=(1024, 0))
AGAVE, KNOCHEN, HUT, STIEL = (1536, 1024, 128, 512), (1664, 1024, 128, 512), (1792, 1024, 256, 256), (1792, 1280, 256, 256)
nz = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)

b = open(OUT + 'natur.bin', 'rb').read()
hl = struct.unpack('<I', b[4:8])[0]
h = json.loads(b[8:8 + hl])
vb = np.frombuffer(b, DT, h['v'], 8 + hl).copy()
ib = np.frombuffer(b, '<u2', h['i'], 8 + hl + h['v'] * 24)
if 'n0' in h:
    vb, ib = vb[:h['n0'][0]], ib[:h['n0'][1]]
    h['r'] = {k: v for k, v in h['r'].items() if v[0] < h['n0'][1]}
else:
    vb['u'][:, 1] //= 2
h['n0'] = [len(vb), len(ib)]
f = np.zeros((A, A, 4), np.float32)
n = np.zeros((A, A, 3), np.float32)
n[...] = (.5, .5, 1)
f[:1024] = np.asarray(Image.open(OUT + 'natur_f.webp').convert('RGBA'), np.float32)[:1024] / 255
q = Image.open(OUT + 'natur_n.webp').convert('RGB')
n[:1024] = np.asarray(q.crop((0, 0, 1024, 512)).resize((2048, 1024)), np.float32) / 255
for k in ('palme', 'akazie', 'salbei', 'duerr'):
    x, y, w, hh = CARD[k]
    im = np.asarray(Image.open(NAT + k + '.png').convert('RGBA'), np.float32) / 255
    a = im[..., 3]
    i = distance_transform_edt(a < .6, return_distances=False, return_indices=True)
    f[y:y + hh, x:x + w, :3] = np.clip(im[..., :3][i[0], i[1]] * 1.12, 0, 1)
    f[y:y + hh, x:x + w, 3] = a


def pn(w, h, fx, fy, seed, oc=5):
    """Kachelbares Rauschen 0..1"""
    r = np.random.default_rng(seed)
    o, amp = np.zeros((h, w)), 1
    for k in range(oc):
        g = r.random((max(1, fy * 2 ** k), max(1, fx * 2 ** k)))
        yy, xx = np.arange(h) / h * g.shape[0], np.arange(w) / w * g.shape[1]
        y0, x0 = yy.astype(int), xx.astype(int)
        ty, tx = (yy - y0)[:, None], (xx - x0)[None]
        ty, tx = ty * ty * (3 - 2 * ty), tx * tx * (3 - 2 * tx)
        y1, x1 = (y0 + 1) % g.shape[0], (x0 + 1) % g.shape[1]
        o += amp * ((g[y0][:, x0] * (1 - tx) + g[y0][:, x1] * tx) * (1 - ty) + (g[y1][:, x0] * (1 - tx) + g[y1][:, x1] * tx) * ty)
        amp *= .5
    return (o - o.min()) / (o.max() - o.min())


def nmap(h, s):
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * s, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * s
    return nz(np.stack([-gx, gy, np.ones_like(h)], -1)) * .5 + .5


def setz(x, y, farbe, hoehe, s):
    if (x, y) in [BARK[k] for k in HALB]:
        farbe, hoehe = (farbe[::2] + farbe[1::2]) / 2, (hoehe[::2] + hoehe[1::2]) / 2
    H, W = hoehe.shape
    f[y:y + H, x:x + W, :3], f[y:y + H, x:x + W, 3], n[y:y + H, x:x + W] = np.clip(farbe, 0, 1), 1, nmap(gaussian_filter(hoehe, .8), s)


W, H = 256, 1024
U, V = np.meshgrid(np.arange(W) / W, np.arange(H) / H)
mix = lambda a, b, t: np.array(a) * (1 - t[..., None]) + np.array(b) * t[..., None]
# Palmstamm: rautenförmige Blattnarben in versetzten Reihen, ausgefranste Kanten
wob = pn(W, H, 4, 16, 21)
a_, b_ = U * 6 + V * 26 + wob * .35, -U * 6 + V * 26 + wob * .35
ra = np.minimum(np.abs(a_ % 1 - .5), np.abs(b_ % 1 - .5)) * 2
st = 1 - np.clip(ra * 3, 0, 1)
hh = (1 - st) * .6 + ((a_ % 1 + b_ % 1) / 2) * .4 + pn(W, H, 32, 24, 22) * .35
setz(*BARK['palmr'], mix((.24, .19, .14), (.64, .54, .41), np.clip(hh - st * .35, 0, 1)) * (.8 + .4 * pn(W, H, 8, 16, 23))[..., None], hh, 4)
# Kaktus: 14 Rippen, Dornenpolster auf den Graten
ri = np.abs(np.sin(U * 14 * math.pi))                          # 1 = Grat
grat = np.clip((ri - .55) / .45, 0, 1)
farb = mix((.17, .25, .11), (.42, .53, .27), ri ** 1.3) * (.86 + .28 * pn(W, H, 6, 20, 25))[..., None]
px, py = (U * 14 - .5) % 1 - .0, (V * 58 + (np.floor(U * 14) % 2) * .5) % 1
d = np.hypot((np.minimum(px, 1 - px)) * 1.0, (py - .5) * .95)
pol = np.clip(1 - d / .17, 0, 1) ** .6
r = np.random.default_rng(27)
dorn = np.zeros((H, W))
for i in range(14):
    for j in range(58):
        cx, cy = ((i + .5) / 14 * W), ((j + .5 + (i % 2) * -.5) / 58 * H)
        for k in range(7):
            an, L = r.uniform(0, TAU := math.tau), r.uniform(5, 13)
            for t in np.linspace(0, 1, 14):
                dorn[int(cy + math.sin(an) * L * t) % H, int(cx + math.cos(an) * L * t) % W] = 1
farb = farb * (1 - pol[..., None] * .8) + np.array([.72, .66, .50]) * pol[..., None] * .8
dorn = gaussian_filter(dorn, .45) * 1.5
farb = farb * (1 - np.clip(dorn, 0, .95)[..., None]) + np.array([.93, .88, .74]) * np.clip(dorn, 0, .95)[..., None]
setz(*BARK['kaktus'], farb, ri * 1.1 + pol * .5 + dorn * .35, 3.2)
# Totholz: silbrig verwittert, lange Risse
fa = pn(W, H, 18, 3, 31, 4)
ris = np.clip(1 - np.abs(np.sin((U * 5 + pn(W, H, 3, 4, 32) * 1.8) * math.pi)) * 5, 0, 1) * (pn(W, H, 3, 6, 33) > .42)
hh = fa * .6 + (1 - ris) * .6
setz(*BARK['totholz'], mix((.50, .45, .39), (.84, .80, .73), fa) * (1 - .72 * ris)[..., None] * (.85 + .3 * pn(W, H, 5, 9, 34))[..., None], hh, 3.4)
# Agavenblatt: blaugrün, helle Stachelränder, dunkle Spitze (v unten = Ansatz)
x, y, w, hh_ = AGAVE
U2, V2 = np.meshgrid(np.arange(w) / w, 1 - np.arange(hh_) / hh_)
c = mix((.38, .47, .38), (.60, .68, .58), pn(w, hh_, 10, 2, 41, 4)) * (.75 + .35 * V2)[..., None]
c = c * (1 - (np.clip((np.abs(U2 - .5) - .43) * 22, 0, 1))[..., None]) + np.array([.80, .70, .46]) * np.clip((np.abs(U2 - .5) - .43) * 22, 0, 1)[..., None]
c = c * (1 - np.clip((V2 - .95) * 25, 0, 1)[..., None] * .7)
setz(x, y, c, pn(w, hh_, 16, 1, 42, 3) * .4, 1.5)
# Knochen
x, y, w, hh_ = KNOCHEN
ri = np.clip(1 - np.abs(np.sin((np.arange(w)[None] / w * 4 + pn(w, hh_, 3, 5, 43) * 2.2) * math.pi)) * 7, 0, 1) * (pn(w, hh_, 3, 5, 44) > .5)
setz(x, y, mix((.72, .65, .52), (.95, .92, .84), pn(w, hh_, 3, 8, 45)) * (1 - .5 * ri)[..., None], pn(w, hh_, 12, 30, 46) * .5 - ri * .5, 2)
f[y + 470:y + 512, x:x + w, :3] = (.10, .08, .07)                    # Augenhöhlen
n[y + 470:y + 512, x:x + w] = (.5, .5, 1)
# Pilzhut (von oben, u = Umfang, v = Mitte bis Rand) und Stiel mit Lamellen
x, y, w, hh_ = HUT
U3, V3 = np.meshgrid(np.arange(w) / w, np.arange(hh_) / hh_)
fl = pn(w, hh_, 10, 3, 51)
setz(x, y, mix((.60, .56, .52), (1, .98, .95), np.clip(fl * .8 + .35 * (1 - V3), 0, 1)) * (1.05 - .30 * V3 ** 3)[..., None], pn(w, hh_, 40, 4, 52, 3) * .4, 1.5)
x, y, w, hh_ = STIEL
c = mix((.62, .56, .45), (.95, .91, .82), pn(w, hh_, 24, 2, 53, 4))
la = np.abs(np.sin(U3 * 44 * math.pi))
c[:128] = mix((.42, .35, .27), (.90, .84, .72), la)[:128]              # oben im Bild: Lamellen
setz(x, y, c, np.where(V3 < .5, la, pn(w, hh_, 24, 2, 54, 3) * .5), 2)



# Kahler Zweig mit Schnee auf den Ästchen (v unten = Ansatz), in vierfacher Größe gemalt
def zweigbild(seed, G=512, F=3):
    from PIL import ImageDraw
    r, Z = np.random.default_rng(seed), G * F
    holz, schnee = Image.new('L', (Z, Z)), Image.new('L', (Z, Z))
    dh, ds = ImageDraw.Draw(holz), ImageDraw.Draw(schnee)

    def ast(x, y, a, L, w, tiefe):
        m = max(4, int(L / 14))
        for i in range(m):
            a += r.normal(0, .10)
            x1, y1, w1 = x + math.sin(a) * L / m, y - math.cos(a) * L / m, w * (1 - .55 * (i + 1) / m)
            if not (6 < x1 < G - 6 and 6 < y1 < G - 2):
                return
            q = [x * F, y * F, x1 * F, y1 * F]
            dh.line(q, 255, max(1, int(w1 * F)))
            dh.ellipse([(x1 - w1 / 2) * F, (y1 - w1 / 2) * F, (x1 + w1 / 2) * F, (y1 + w1 / 2) * F], fill=255)
            if r.random() < .58:                                  # Schnee liegt auf einer Seite und trägt etwas auf
                o = (w1 * .5 + .6) * (1 if math.sin(a) > 0 else -1)
                ox, oy = -math.cos(a) * o, -abs(math.sin(a)) * abs(o) - .8
                ds.line([(x + ox) * F, (y + oy) * F, (x1 + ox) * F, (y1 + oy) * F], 255, int((w1 * .60 + 1.3) * F))
            x, y = x1, y1
            if tiefe < 3 and i > 0 and r.random() < (.72, .55, .34)[tiefe]:
                ast(x, y, a + (1 if (i + tiefe) % 2 else -1) * r.uniform(.45, .95), L * r.uniform(.38, .62) * (1 - .45 * i / m), max(2.3, w1 * .62), tiefe + 1)
    ast(G / 2, G - 3, 0, G * .92, 9, 0)
    kl = lambda im: np.asarray(im.resize((G, G), Image.LANCZOS), np.float32) / 255
    return kl(holz), kl(schnee)


x, y, w, hh_ = CARD['zweig']
ho, sn = zweigbild(77)
c = mix((.30, .235, .19), (.46, .39, .33), pn(w, hh_, 20, 20, 61)) * (1 - sn[..., None]) + np.array([.84, .88, .94]) * sn[..., None]
a = np.clip(np.maximum(ho, sn), 0, 1)
i = distance_transform_edt(a < .5, return_distances=False, return_indices=True)
f[y:y + hh_, x:x + w, :3], f[y:y + hh_, x:x + w, 3], n[y:y + hh_, x:x + w] = c[i[0], i[1]], a, (.5, .5, 1)

# ---------------------------------------------------------------- Netze: (Punkt, Normale, Tangente, u, v, Bereich, AO)
PARTS, WIND = {}, {}


class Mb:
    def __init__(s):
        s.v, s.t = [], []

    def rohr(s, P, R, k, bk, rep=1., ao=None, zu=True, reg=1, u=1, rippen=0):
        """Rohr entlang P; R je Punkt; rippen: Halbmesser an jeder zweiten Kante kleiner"""
        P = np.array(P, float)
        x0, y0 = BARK[bk][:2] if isinstance(bk, str) else bk[:2]
        bw, bh = (256, 512 if bk in HALB else 1024) if isinstance(bk, str) else bk[2:]
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        ref, prev = np.array([.31, .0, .95]) if abs(nz(P[1] - P[0])[2]) < .8 else np.array([1., .1, 0]), None
        for i in range(len(P)):
            d = nz(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)])
            sx = nz(np.cross(ref, d))
            sy = np.cross(d, sx)
            b = len(s.v)
            v = .01 + .975 * ((L[i] * rep) if L[-1] * rep < 1 else L[i] / L[-1])
            dr = (R[min(i + 1, len(P) - 1)] - R[max(i - 1, 0)]) / (L[min(i + 1, len(P) - 1)] - L[max(i - 1, 0)] + 1e-9)
            for j in range(k + 1):
                a = j / k * math.tau
                nn = sx * math.cos(a) + sy * math.sin(a)
                r = R[i] * (1 - rippen * (j % 2))
                no = nz(nn - d * np.clip(dr, -4, 4))
                p = P[i] + nn * r
                s.v.append((*p, *no, *(-sx * math.sin(a) + sy * math.cos(a)), (x0 + 3 + j / k * u * (bw - 6)) / A, (y0 + 2 + (1 - v) * (bh - 4)) / A, reg, ao(p) if ao else 1.))
            if prev is not None:
                for j in range(k):
                    s.t += [(prev + j, prev + j + 1, b + j), (prev + j + 1, b + j + 1, b + j)]
            prev = b

    def streif(s, P, S, N, B, uv, reg, ao, falte=0, spalten=2):
        """Band entlang P, Breitenrichtung S, Normale N, Breite B je Punkt; falte hebt die Ränder"""
        x0, y0, w, hh = uv
        b, m = len(s.v), len(P)
        for i in range(m):
            for q in range(spalten + 1):
                t = q / spalten - .5
                p = P[i] + S[i] * t * B[i] + N[i] * abs(t) * 2 * falte * B[i]
                no = nz(N[i] - S[i] * np.sign(t) * falte * 1.6)
                s.v.append((*p, *no, *S[i], (x0 + 3 + (t + .5) * (w - 6)) / A, (y0 + 3 + (1 - i / (m - 1)) * (hh - 6)) / A, reg, ao(p, i / (m - 1))))
        c = spalten + 1
        for i in range(m - 1):
            for q in range(spalten):
                k = b + i * c + q
                s.t += [(k, k + 1, k + c + 1), (k, k + c + 1, k + c)]

    def karte(s, p, up, side, w, hh, kind, nf, ao, reg=0, crop=(0, 1), biegen=0):
        x0, y0, cw, ch = CARD[kind]
        up = nz(up)
        side = nz(side - up * (side @ up))
        fn = np.cross(side, up)
        b, z = len(s.v), 3 if biegen else 2
        for i in range(z):
            t = i / (z - 1)
            for q in (0, 1):
                P = p + up * hh * t + side * (q - .5) * w + np.array([0, 0, -1.]) * biegen * hh * t * t
                s.v.append((*P, *nf(P, fn), *side, (x0 + 3 + (crop[0] + (crop[1] - crop[0]) * q) * (cw - 6)) / A, (y0 + 3 + (1 - t) * (ch - 6)) / A, reg, ao(P, t)))
        for i in range(z - 1):
            s.t += [(b + i * 2, b + i * 2 + 1, b + i * 2 + 3), (b + i * 2, b + i * 2 + 3, b + i * 2 + 2)]

    def fertig(s, name, wind=1.):
        PARTS[name], WIND[name] = (np.array(s.v, float), np.array(s.t)), wind
        print(name, len(s.v), 'Punkte', len(s.t), 'Dreiecke')


def bogen(p, d, L, fall, m):
    """Wedel: startet in Richtung d und biegt sich nach unten"""
    P, d = [np.array(p, float)], nz(np.array(d, float))
    for i in range(m - 1):
        d = nz(d + np.array([0, 0, -fall / (m - 1)]))
        P.append(P[-1] + d * L / (m - 1))
    P = np.array(P)
    T = nz(np.gradient(P, axis=0))
    S = nz(np.cross(T, [0, 0, 1.]))
    return P, S, nz(np.cross(S, T))


def palme(name, seed, lod):
    r = np.random.default_rng(seed)
    s, Hh, an, K = Mb(), 3.0 + r.uniform(0, .5), r.uniform(0, 6.28), 9 if lod == 0 else 5
    lean = r.uniform(.25, .6)
    q = np.array([math.cos(an), math.sin(an), 0])
    P = [q * lean * (i / K) ** 1.7 + [0, 0, -.12 + (Hh + .12) * i / K] for i in range(K + 1)]
    R = [.165 * (1.45 if i == 0 else 1.12 if i == 1 else 1 - .32 * i / K) for i in range(K + 1)]
    s.rohr(P, R, 10 if lod == 0 else 5, 'palmr', .42)
    C = P[-1]
    # Kopf: alte Blattansätze
    s.rohr([C - [0, 0, .10], C + [0, 0, .06], C + [0, 0, .24]], [.125, .19, .03], 8 if lod == 0 else 5, 'palmr', .9, lambda p: .6)
    n_, m = (22, 7) if lod == 0 else (13, 4)
    for i in range(n_):
        t = (i + .5) / n_
        a = i * 2.39996 + r.uniform(-.15, .15)
        el = 1.25 - 1.75 * t + r.uniform(-.1, .1)               # innen steil, außen hängend
        d = np.array([math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)])
        L = 1.62 * r.uniform(.86, 1.12) * (1 - .22 * max(0, .25 - t) * 4)
        Q, S, N = bogen(C + [0, 0, .10] + d * .06, d, L, 1.15 + .5 * r.random(), m)
        s.streif(Q, S, N, [.62 if lod == 0 else .74] * m, CARD['palme'], 0, lambda p, v: float(np.clip(.42 + .6 * v, .4, 1)), .16)
    if lod == 0:                                                  # Dattelrispen
        for i in range(3):
            a = i * 2.1 + seed
            d = np.array([math.cos(a), math.sin(a), -.1])
            for k in range(7):
                p = C + d * .20 + r.normal(0, .045, 3) + [0, 0, -.12 - .05 * k]
                s.rohr([p + [0, 0, .035], p, p - [0, 0, .035]], [.004, .030, .004], 5, 'palmr', .3, lambda p: .55)
    s.fertig(name + '_%d' % lod, .55)


def akazie(name, seed, lod):
    r = np.random.default_rng(seed)
    s, Hh, W_ = Mb(), 2.25, 1.55
    gab = np.array([r.uniform(-.1, .1), r.uniform(-.1, .1), Hh * .34])
    s.rohr([[0, 0, -.12], [0, 0, .06], gab * [.5, .5, .5], gab], [.21, .145, .115, .11], 8 if lod == 0 else 5, 'eicher', .45)
    enden = []
    for i in range(4):
        a = i * 1.57 + r.uniform(-.35, .35)
        q = np.array([math.cos(a), math.sin(a), 0])
        e = gab + q * W_ * r.uniform(.38, .52) + [0, 0, Hh * r.uniform(.42, .52)]
        m_ = (gab + e) / 2 + q * .10 + r.normal(0, .05, 3) - [0, 0, .06]
        s.rohr([gab, m_, e], [.085, .058, .034], 6 if lod == 0 else 4, 'eicher', .45)
        for k in range(3):
            a2 = a + (k - 1) * .75 + r.uniform(-.2, .2)
            e2 = e + np.array([math.cos(a2), math.sin(a2), 0]) * r.uniform(.45, .72) + [0, 0, r.uniform(.10, .22)]
            s.rohr([e, (e + e2) / 2 - [0, 0, .03], e2], [.034, .022, .008], 4 if lod == 0 else 3, 'eicher', .45)
            enden.append(e2)
    C, E = np.array([0, 0, Hh * .93]), np.array([W_, W_, .30])
    nf = lambda P, fn: nz(nz((P - C) / E) * .55 + np.array([0, 0, .75]) + fn * np.sign(fn[2] + 1e-6) * .3)
    ao = lambda P, t: float(np.clip(.52 + .45 * (P[2] - C[2] + .28) / .5, .34, 1))
    m = (120, 60)[lod]
    for i in range(m):                                            # flacher Schirm in zwei Lagen
        a, q = i * 2.39996, math.sqrt((i + .5) / m)
        p = np.array([math.cos(a) * q * W_ * .92, math.sin(a) * q * W_ * .92, Hh * .90 + .17 * (1 - q * q) + r.uniform(-.09, .09)])
        up = nz(np.array([math.cos(a) * (.4 + q), math.sin(a) * (.4 + q), r.uniform(-.10, .42)]) + r.normal(0, .25, 3) * [1, 1, .4])
        z = (.62, .84)[lod] * r.uniform(.8, 1.2)
        s.karte(p - up * z * .5, up, np.cross(up, [0, 0, 1.]) + r.normal(0, .35, 3), z, z, 'akazie', nf, ao, biegen=.08)
    s.fertig(name + '_%d' % lod, .7)


def saeule(s, P, R, lod):
    """Rippenstamm mit gewölbter Kuppe"""
    P = [np.array(p, float) for p in P]
    d = nz(P[-1] - P[-2])
    R = list(R)
    P0, R0 = P[-1], R[-1]
    for a in ((.35, .7, 1.05, 1.4) if lod == 0 else (.7, 1.35)):
        P.append(P0 + d * R0 * math.sin(a) * 1.05)
        R.append(R0 * math.cos(a) + .002)
    s.rohr(P, R, 28 if lod == 0 else 10, 'kaktus', .55, None, rippen=.13 if lod == 0 else 0)


def kaktus(name, seed, lod, arme):
    r = np.random.default_rng(seed)
    s, Hh = Mb(), r.uniform(1.75, 2.15)
    saeule(s, [[0, 0, -.1], [0, 0, .25], [.01, 0, .7], [.02, .01, 1.15], [.02, 0, Hh]], [.125, .150, .172, .172, .145], lod)
    for i in range(arme):
        a = i * math.pi + r.uniform(-.5, .5)
        q = np.array([math.cos(a), math.sin(a), 0])
        z, w, u = r.uniform(.62, 1.02) + i * .12, r.uniform(.30, .38), r.uniform(.42, .80)
        P = [q * .10 + [0, 0, z], q * (w * .72) + [0, 0, z + .015], q * (w * .95) + [0, 0, z + .07], q * w + [0, 0, z + .18], q * w * 1.01 + [0, 0, z + u]]
        saeule(s, P, [.075, .092, .100, .104, .092], lod)
    s.fertig(name + '_%d' % lod, 0)


def kugelkaktus(lod):
    s, r = Mb(), np.random.default_rng(3)
    for x, y, R in ((0, 0, .24), (.36, .10, .17), (.10, -.32, .13)):
        th = np.linspace(-.9, 1.5, 9 if lod == 0 else 5)
        s.rohr([[x, y, R * .72 + R * math.sin(t)] for t in th], [R * math.cos(t) + .002 for t in th], 28 if lod == 0 else 10, 'kaktus', 1.0, None, rippen=.16 if lod == 0 else 0)
    s.fertig('kugelkaktus_%d' % lod, 0)


def agave(lod):
    s, r, m = Mb(), np.random.default_rng(5), (30, 14)[lod]
    for i in range(m):
        t = i / m
        a, el = i * 2.39996, 1.35 - 1.05 * t + r.uniform(-.06, .06)
        d = np.array([math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)])
        k = 6 if lod == 0 else 4
        Q, S, N = bogen(d * .03, d, .50 * r.uniform(.85, 1.1), -.25 + .35 * t, k)
        B = [.105 * (.62 + .9 * v) * (1 - v ** 2.6) + .004 for v in np.linspace(0, 1, k)]
        s.streif(Q, S, N, B, AGAVE, 0, lambda p, v: .42 + .58 * v, .22)
    s.fertig('agave_%d' % lod, 0)


def strauch(lod):
    s, r = Mb(), np.random.default_rng(6)
    C, E = np.array([0, 0, .12]), np.array([.5, .5, .5])
    nf = lambda P, fn: nz((P - C) / E * .8 + [0, 0, .5])
    for i in range((14, 7)[lod]):
        a = i * 2.4
        up = nz(np.array([math.cos(a) * .55, math.sin(a) * .55, 1.]) * [r.uniform(.2, 1.2), r.uniform(.2, 1.2), 1])
        s.karte(np.array([math.cos(a) * .05, math.sin(a) * .05, -.03]), up, np.array([-math.sin(a), math.cos(a), 0]) + r.normal(0, .4, 3), .74, .66 * r.uniform(.8, 1.1), 'salbei', nf, lambda P, t: .5 + .5 * t)
    s.fertig('salbei_%d' % lod)


def duerr(lod):
    s, r = Mb(), np.random.default_rng(7)
    for k in range((4, 2)[lod]):
        a = k / (4, 2)[lod] * math.pi + r.uniform(-.2, .2)
        sd = np.array([math.cos(a), math.sin(a), 0.])
        s.karte(np.array([0, 0, -.02]), np.array([-sd[1] * r.uniform(-.3, .3), sd[0] * r.uniform(-.3, .3), 1.]), sd, .62, .52, 'duerr', lambda P, fn: nz(np.array([P[0] * .6, P[1] * .6, 1.])), lambda P, t: .5 + .5 * t)
    s.fertig('duerr_%d' % lod)


def totbaum(name, seed, Hh, lod):
    """Abgestorbener Baum: Stamm und Äste mit Knicken, Spitzen abgebrochen"""
    r, s = np.random.default_rng(seed), Mb()
    kr = 1 if lod == 0 else 2

    def ast(p, d, L, R, tiefe):
        m = max(3, int(L / (.16 * kr)))
        P, Rr, dd = [np.array(p, float)], [R], nz(np.array(d, float))
        for i in range(m):
            dd = nz(dd + r.normal(0, .17, 3) * [1, 1, .7] + [0, 0, .035 if tiefe else .02])
            P.append(P[-1] + dd * L / m)
            Rr.append(R * (1 - (i + 1) / m * (.80 if tiefe else .62)))
        if tiefe == 0:
            Rr[0] *= 1.75
            Rr[1] *= 1.12
        s.rohr(P, Rr, (9, 6, 4)[tiefe] if lod == 0 else (5, 3, 3)[tiefe], 'totholz', .45)
        if tiefe < 2:
            for i in range(2 if tiefe == 0 else 1, m + 1):
                if tiefe == 0 and i / m < .32 or r.random() > (.85 if tiefe == 0 else .60):
                    continue
                a, q = r.uniform(0, 6.28), P[i] - P[i - 1]
                n1 = nz(np.cross(nz(q), [math.cos(a), math.sin(a), .3]))
                if lod and tiefe:
                    continue
                ast(P[i], nz(q) * .45 + n1 * .9, L * r.uniform(.34, .55) * (1 - .35 * i / m), Rr[i] * r.uniform(.5, .7), tiefe + 1)
    ast([0, 0, -.12], [r.uniform(-.12, .12), r.uniform(-.12, .12), 1], Hh, .062 * Hh + .03, 0)
    for i in range(5):                                            # Wurzeln
        a = i * 1.257 + r.uniform(-.3, .3)
        q = np.array([math.cos(a), math.sin(a), 0])
        s.rohr([q * .05 + [0, 0, .14], q * .20 + [0, 0, .035], q * .42 + [0, 0, -.05]], [.075, .050, .014], 5 if lod == 0 else 3, 'totholz', .6)
    s.fertig(name + '_%d' % lod, 0)


def gerippe(lod):
    """Halb verwehtes Tiergerippe mit Hörnerschädel"""
    s, r, k = Mb(), np.random.default_rng(9), 6 if lod == 0 else 4
    kn = (*KNOCHEN[:2], 128, 460)
    sp = [np.array([x, .02 * math.sin(x * 5), .30 + .05 * math.cos(x * 2.4)]) for x in np.linspace(-.62, .48, 12)]
    for i, p in enumerate(sp):
        s.rohr([p - [.044, 0, 0], p - [.012, 0, 0], p + [.030, 0, 0], p + [.046, 0, 0]], [.018, .034, .030, .018], k, kn, 1.5)
        s.rohr([p, p + [-.03, 0, .10]], [.014, .005], 4, kn, 1.5)
    for i in range(7):
        for q in (1, -1):
            if (i, q) in ((5, 1), (6, -1)):                       # abgebrochen
                continue
            x, w = -.42 + i * .125, .30 - .022 * abs(i - 2.5)
            P = [[x + .03 * t, q * w * math.sin(t * 2.5) ** .8 * 1.0, .30 - .36 * t ** 1.4 + .03 * math.sin(t * 3)] for t in np.linspace(.02, 1, 8 if lod == 0 else 5)]
            s.rohr(P, [.017, *([.019] * (len(P) - 2)), .010], k - 1, kn, 1.2)
    # Schädel nach vorn unten geneigt
    o, ax = np.array([.74, .10, .20]), nz(np.array([1, .25, -.38]))
    prof = [(-.10, .02), (-.08, .070), (-.01, .098), (.07, .088), (.15, .062), (.25, .050), (.32, .046), (.35, .012)]
    s.rohr([o + ax * a for a, _ in prof], [b_ for _, b_ in prof], 10 if lod == 0 else 6, kn, 1.0)
    se = nz(np.cross([0, 0, 1.], ax))
    for q in (1, -1):
        e = o + ax * .055 + se * q * .070 + np.array([0, 0, .035])
        aus = nz(se * q + np.array([0, 0, .55]))
        s.rohr([e + aus * .004, e + aus * .018, e + aus * .012], [.034, .026, .002], 8, kn, 1.0)
        b0 = len(s.v)
        s.rohr([e + aus * .012, e + aus * .019, e + aus * .020], [.025, .021, .001], 8, (KNOCHEN[0], KNOCHEN[1] + 474, 128, 36), .1, lambda p: .15)
        P = [o - ax * .03 + se * q * (.06 + .30 * t) + np.array([0, 0, .06 + .30 * t * t]) - ax * .06 * math.sin(t * 3) for t in np.linspace(0, 1, 7)]
        s.rohr(P, [.030, .029, .025, .021, .016, .010, .002], k, 'totholz', .8)
    s.fertig('gerippe_%d' % lod, 0)


def pilz(name, seed, lod):
    r, s = np.random.default_rng(seed), Mb()
    k = 20 if lod == 0 else 9
    ph = r.uniform(0, 6.28, 4)
    lei = r.uniform(-.08, .08, 2)
    st = (*STIEL[:2], 256, 256)
    s.rohr([[0, 0, -.08], [lei[0] * .2, 0, .06], [lei[0] * .5, lei[1] * .5, .42], [*lei, .95]], [.135, .150, .098, .088], 10 if lod == 0 else 6, (STIEL[0], STIEL[1] + 130, 256, 124), .9)
    ri = 5 if lod == 0 else 3
    def ring(prof, uv, reg, n_unten, v0, v1, ao):
        x0, y0, w, hh = uv
        prev = None
        for i, (q, z) in enumerate(prof):
            b_ = len(s.v)
            for j in range(k + 1):
                a = j / k * math.tau
                we = 1 + (.045 * math.sin(a * 2 + ph[0]) + .03 * math.sin(a * 5 + ph[1])) * q / .6
                zz = z + (.028 * math.sin(a * 2 + ph[2]) + .015 * math.sin(a * 3 + ph[3])) * (q / .6) ** 2
                p = np.array([lei[0] + math.cos(a) * q * we, lei[1] + math.sin(a) * q * we, zz])
                e = np.array(prof[min(i + 1, len(prof) - 1)]) - np.array(prof[max(i - 1, 0)])
                no = nz(np.array([math.cos(a) * -e[1], math.sin(a) * -e[1], e[0]])) * (1 if n_unten else 1)
                if (no[2] < 0) != n_unten:
                    no = -no if abs(no[2]) > .25 or n_unten else no
                v = v0 + (v1 - v0) * i / (len(prof) - 1)
                s.v.append((*p, *no, -math.sin(a), math.cos(a), 0, (x0 + 3 + j / k * (w - 6)) / A, (y0 + 3 + v * (hh - 6)) / A, reg, ao(i / (len(prof) - 1))))
            if prev is not None:
                for j in range(k):
                    s.t += [(prev + j, b_ + j, prev + j + 1), (prev + j + 1, b_ + j, b_ + j + 1)]
            prev = b_
    kup = [(.004, 1.27), (.13, 1.262), (.27, 1.225), (.40, 1.155), (.51, 1.055), (.575, .955), (.585, .900), (.560, .885)]
    ring(kup if lod == 0 else kup[::2] + [kup[-1]], HUT, 0, False, 0, 1, lambda t: 1.)
    ring([(.560, .885), (.35, .915), (.085, .945)], (STIEL[0], STIEL[1], 256, 124), 1, True, 1, 0, lambda t: .62 - .30 * t)
    s.rohr([[lei[0] * .9, lei[1] * .9, .80], [lei[0] * .85, lei[1] * .85, .72], [lei[0] * .82, lei[1] * .82, .665]], [.092, .135, .175], 12 if lod == 0 else 6, (STIEL[0], STIEL[1] + 130, 256, 124), .9)
    if lod == 0:                                                  # Hautreste auf dem Hut
        for i in range(34):
            q = math.sqrt((i + .5) / 34) * .53
            a = i * 2.39996 + r.uniform(-.2, .2)
            z = float(np.interp(q, [x for x, _ in kup[:6]], [y_ for _, y_ in kup[:6]]))
            dz = (np.interp(q + .02, [x for x, _ in kup[:6]], [y_ for _, y_ in kup[:6]]) - z) / .02
            no = nz(np.array([-dz * math.cos(a), -dz * math.sin(a), 1.]))
            p, g = np.array([lei[0] + math.cos(a) * q, lei[1] + math.sin(a) * q, z]), r.uniform(.016, .042)
            s.rohr([p - no * .012, p + no * .012, p + no * .020], [g * 1.15, g * .85, .002], 6, (STIEL[0], STIEL[1] + 130, 256, 124), 1.)
    s.fertig(name + '_%d' % lod, 0)

# ---------------------------------------------------------------- Winterwald
def lauf(r, p, d, L, m, knick, hoch):
    """Gewundener Ast: Punkte, die Richtung wandert zufällig und strebt nach oben (hoch) oder hängt (negativ)"""
    P, d = [np.array(p, float)], nz(np.array(d, float))
    for _ in range(m):
        d = nz(d + r.normal(0, knick, 3) + [0, 0, hoch])
        P.append(P[-1] + d * L / m)
    return np.array(P)


def stamm(s, r, H, R, bk, lod, neig, knick, wurzel=1.6):
    a, m = r.uniform(0, 6.28), 9 if lod == 0 else 5
    P = lauf(r, [0, 0, 0], [math.cos(a) * neig, math.sin(a) * neig, 1], H, m, knick, .06)
    Rr = [R * (1 - .86 * (i / m) ** 1.15) for i in range(m + 1)]
    s.rohr(np.vstack([[0, 0, -.14], P[0] + [0, 0, .02], P[0] * .7 + P[1] * .3, P[1:]]), [R * wurzel * 1.25, R * wurzel, R * 1.08] + Rr[1:], 8 if lod == 0 else 5, bk, .30, lambda p: .62 + .38 * min(1, max(0, p[2]) / .5))
    return P, Rr


def an(P, Rr, t):
    x = t * (len(P) - 1)
    i = min(int(x), len(P) - 2)
    return P[i] + (P[i + 1] - P[i]) * (x - i), Rr[i] + (Rr[i + 1] - Rr[i]) * (x - i)


def kahl(name, seed, H, krone, breit, R, bk, neig, steil, nast, lod):
    """Laubbaum ohne Blätter: Stamm, Äste, Nebenäste, an den Enden verschneite Zweige"""
    r, s = np.random.default_rng(seed), Mb()
    P, Rr = stamm(s, r, H, R, bk, 0 if lod == 0 else 1, neig, .055)
    r = np.random.default_rng(seed + 100)
    nf = lambda p, fn: nz(np.array([p[0] * .5, p[1] * .5, .85]) + fn * np.sign(fn[2] + 1e-6) * .5)
    ao = lambda p, t: .72 + .28 * t

    def zweig(p, d, z):
        s.karte(p - nz(d) * z * .08, d, r.normal(0, 1, 3), z, z, 'zweig', nf, ao, 6, (0, 1), .10 if lod == 0 else 0)
    for i in range(nast):
        t = krone + (.97 - krone) * (i + r.uniform(0, .7)) / nast
        a, (p, rr) = i * 2.4 + r.uniform(-.5, .5), an(P, Rr, t)
        L = breit * (1 - .62 * ((t - krone) / (1 - krone)) ** 1.3) * r.uniform(.70, 1.2)
        Q = lauf(r, p, [math.cos(a), math.sin(a), steil + .7 * t], L, 5 if lod == 0 else 3, .15, .07)
        q0 = min(rr * .62, .012 + L * .034)
        Rq = [q0 * (1 - .80 * j / (len(Q) - 1)) for j in range(len(Q))]
        s.rohr(Q, Rq, 5 if lod == 0 else 3, bk, .45)
        zweig(Q[-1], Q[-1] - Q[-2], L * r.uniform(.62, .8))
        for k in range(4 if lod == 0 else 2):
            u, (p2, r2) = .28 + .66 * (k + r.uniform(.1, .8)) / (4 if lod == 0 else 2), (0, 0)
            p2, r2 = an(Q, Rq, min(u, .97))
            d = nz(nz(Q[-1] - Q[0]) * .7 + r.normal(0, .55, 3) + [0, 0, .28])
            l = L * r.uniform(.40, .62) * (1.25 - .5 * u)
            if lod == 0:
                S = lauf(r, p2, d, l * .6, 3, .16, .05)
                s.rohr(S, [r2 * .66, r2 * .50, r2 * .36, r2 * .16], 3, bk, .45)
                zweig(S[1], S[2] - S[1] + r.normal(0, .3, 3) * l * .2, l * .95), zweig(S[-1], S[-1] - S[-2], l * 1.05)
            else:
                zweig(p2, d, l * 1.6)
    s.fertig('%s_%d' % (name, lod))


def nadelast(s, r, p, d, L, lod, nf, ao, fall=.16):
    sd = np.cross(d, [0, 0, 1.]) + [0, 0, r.uniform(-.22, .22)]
    s.karte(p, d, sd, L * 1.02 * (1.12 if lod == 0 else 1.45), L, 'fichte', nf, ao, 0, (0, 1), fall)
    if lod == 0:
        s.karte(p + nz(d) * L * .16, d, np.cross(d, nz(sd)) + nz(sd) * .35, L * .55, L * .74, 'fichte', nf, ao, 0, (0, 1), fall * 1.2)


def kiefer(name, seed, H, lod):
    """Waldkiefer: langer astarmer Stamm, abgestorbene Aststummel, lockere Krone nur oben"""
    r, s = np.random.default_rng(seed), Mb()
    P, Rr = stamm(s, r, H, .108, 'eicher', lod, .07, .035, 1.45)
    r = np.random.default_rng(seed + 100)
    nf = lambda p, fn: nz(np.array([p[0] * 1.1, p[1] * 1.1, .8]) + fn * np.sign(fn[2] + 1e-6) * .4)
    for i in range(9 if lod == 0 else 3):
        t, a = r.uniform(.22, .60), r.uniform(0, 6.28)
        p, rr = an(P, Rr, t)
        d = np.array([math.cos(a), math.sin(a), r.uniform(-.25, .2)])
        l = r.uniform(.22, .62)
        s.rohr(lauf(r, p, d, l, 2, .15, -.03), [.020, .013, .005], 3, 'eicher', .5)
        if i % 3 == 0:
            s.karte(p + nz(d) * l * .4, d, r.normal(0, 1, 3), l * 1.1, l * 1.1, 'zweig', nf, lambda q, t: .8, 6)
    m = 17 if lod == 0 else 11
    for i in range(m):
        t = .58 + .41 * (i + r.uniform(0, .6)) / m
        a, (p, rr) = i * 2.4 + r.uniform(-.4, .4), an(P, Rr, min(t, .995))
        g = (t - .58) / .42
        L = (.62 + .55 * math.sin(math.pi * min(1, g * .8 + .22))) * r.uniform(.6, 1.15) * (1 - .45 * g)
        Q = lauf(r, p, [math.cos(a), math.sin(a), .10 + .7 * g], L * .8, 3, .16, .08)
        s.rohr(Q, [.030 * (1 - .5 * g), .022, .015, .007], 4 if lod == 0 else 3, 'eicher', .5)
        ao = lambda q, tt: float(np.clip(.50 + .5 * np.hypot(q[0], q[1]) / 1.0, .45, 1))
        for k in range(3 if lod == 0 else 1):
            q, d = Q[min(3, k + 1)], nz(Q[-1] - Q[0] + r.normal(0, .32, 3) * L + [0, 0, .12 * L])
            nadelast(s, r, q, d, L * r.uniform(.55, .8) * (1 if lod == 0 else 1.45), lod, nf, ao, .06)
    nadelast(s, r, P[-1] - [0, 0, .25], np.array([.05, .0, 1.]), .55, lod, nf, lambda q, t: 1., 0)
    s.fertig('%s_%d' % (name, lod))


def fichte(name, seed, H, wd, unten, luecke, lod, R=.066):
    """Fichte mit hängenden Ästen, Lücken im Kleid und dürren Zweigen unter der Krone"""
    r, s = np.random.default_rng(seed), Mb()
    P, Rr = stamm(s, r, H, R * H / 2.6, 'eicher', lod, .03, .018, 1.4)
    r = np.random.default_rng(seed + 100)
    nf = lambda p, fn: nz(np.array([p[0] * 1.5 / wd, p[1] * 1.5 / wd, .75]) + fn * np.sign(fn[2] + 1e-6) * .4)
    lv = max(6, int((5.4 if lod == 0 else 3.4) * H * (1 - unten)))
    lue = [(r.uniform(0, 6.28), r.uniform(unten, .8)) for _ in range(luecke)]
    for i in range(lv):
        g = i / (lv - 1)
        t = unten + (.98 - unten) * g
        L0 = wd * ((1 - g) ** .78 * (.72 + .28 * min(1, g * 5)) * (1 + .22 * math.sin(i * 2.1 + seed))) + .08
        m = max(4, round((8 if lod == 0 else 5) * (1 - g * .5)))
        for k in range(m):
            a = (k + .5 * (i % 2) + r.uniform(-.32, .32)) / m * math.tau
            if any(abs((a - la + math.pi) % math.tau - math.pi) < .75 and abs(t - lt) < .10 for la, lt in lue):
                continue
            l = L0 * r.uniform(.68, 1.22)
            d = nz(np.array([math.cos(a), math.sin(a), -.42 + .85 * g + r.uniform(-.10, .10)]))
            p, _ = an(P, Rr, min(t, .995))
            nadelast(s, r, p, d, l, lod, nf, lambda q, tt: float(np.clip(.38 + .62 * np.hypot(q[0], q[1]) / L0, .36, 1)) * (.8 + .2 * g), .20)
    for i in range(int((10 if lod == 0 else 4) * min(1, unten * 4)) if unten > .15 else 0):
        a, (p, rr) = i * 2.4 + r.uniform(-.4, .4), an(P, Rr, r.uniform(unten * .45, unten * 1.05))
        d, l = np.array([math.cos(a), math.sin(a), r.uniform(-.35, .05)]), r.uniform(.30, .60)
        s.karte(p, d, r.normal(0, 1, 3), l, l, 'zweig', nf, lambda q, t: .8, 6)
    nadelast(s, r, P[-1] - [0, 0, .22], np.array([0, .0, 1.]), .34, lod, nf, lambda q, t: 1., 0)
    s.fertig('%s_%d' % (name, lod))


def reisig(lod):
    """Kahler Strauch aus verschneiten Zweigen"""
    r, s = np.random.default_rng(31), Mb()
    for i in range((11, 6)[lod]):
        a = i * 2.4
        z = r.uniform(.50, .85)
        s.karte(np.array([math.cos(a) * .06, math.sin(a) * .06, -.04]), [math.cos(a) * r.uniform(.2, .9), math.sin(a) * r.uniform(.2, .9), 1.], np.array([-math.sin(a), math.cos(a), r.uniform(-.3, .3)]), z * .9, z, 'zweig', lambda p, fn: nz(np.array([p[0], p[1], .8])), lambda p, t: .6 + .4 * t, 6, (0, 1), .12)
    s.fertig('reisig_%d' % lod)


def liegend(lod):
    """Umgestürzter Stamm mit Bruchstelle und Aststümpfen, liegt entlang x"""
    r, s = np.random.default_rng(43), Mb()
    P = np.array([[-1.05 + 2.1 * i / 6, .05 * math.sin(i * 1.4), .11 + .03 * math.sin(i * .9)] for i in range(7)])
    s.rohr(np.vstack([P[0] + [.05, 0, 0], P]), [.01, .165, .15, .145, .13, .115, .10, .03], 8 if lod == 0 else 5, 'eicher', .45, lambda p: .5 + .5 * min(1, max(0, p[2]) / .2))
    for i in range(6 if lod == 0 else 2):
        q, a = P[1 + i % 5], r.uniform(.3, 2.8)
        d = np.array([.4, math.cos(a), abs(math.sin(a))])
        l = r.uniform(.18, .55)
        s.rohr(lauf(r, q, d, l, 2, .12, 0), [.04, .026, .010], 4 if lod == 0 else 3, 'eicher', .5)
        s.karte(q + nz(d) * l * .5, d, r.normal(0, 1, 3), .5, .5, 'zweig', lambda p, fn: nz(np.array([0, p[1], 1.])), lambda p, t: .85, 6)
    s.fertig('liegend_%d' % lod, 0)


for l in (0, 1):
    # Namen beginnen mit laub oder nadel, damit Durchsicht, Fällen und Fernbild wie bei den anderen Bäumen greifen
    kahl('laub2', 7, 3.15, .40, 1.05, .085, 'totholz', .05, .75, 11, l), kahl('laub3', 19, 2.7, .30, 1.35, .125, 'eicher', .12, .30, 12, l)
    kiefer('nadel2', 23, 3.4, l), fichte('nadel3', 37, 3.45, .84, .27, 4, l), fichte('nadel4', 41, 1.55, .52, .05, 1, l, .05), reisig(l), liegend(l)

for l in (0, 1):
    palme('palme0', 3, l), palme('palme1', 12, l), akazie('akazie', 4, l)
    kaktus('kaktus0', 1, l, 2), kaktus('kaktus1', 8, l, 1), kaktus('kaktus2', 15, l, 0), kugelkaktus(l)
    agave(l), strauch(l), duerr(l), totbaum('tot0', 5, 2.1, l), totbaum('tot1', 11, 1.6, l), gerippe(l), pilz('pilz0', 2, l), pilz('pilz1', 6, l)
SC, base, io = h['s'], len(vb), len(ib)
VB, IB = [vb], [ib.astype(np.int64)]
for k, (v, t) in PARTS.items():
    a = np.zeros(len(v), DT)
    yup = lambda q: np.stack([q[:, 0], q[:, 2], -q[:, 1]], -1)
    p = yup(v[:, :3]) * (.7 if k.startswith('palme') else 1)          # Palmen ragen sonst über den Zahlenbereich (SC) hinaus, r3d.js gleicht es aus
    assert np.abs(p).max() < SC, k
    a['p'], a['r'] = np.round(p / SC * 32767), v[:, 11]
    a['n'][:, :3], a['n'][:, 3] = np.round(nz(yup(v[:, 3:6])) * 127), np.round(np.clip(v[:, 12], 0, 1) * 127)
    a['t'][:, :3], a['t'][:, 3] = np.round(nz(yup(v[:, 6:9])) * 127), 127
    a['u'] = np.round(np.clip(v[:, 9:11], 0, 1) * 65535)
    a['w'][:, 0] = np.round(255 * WIND[k] * np.clip(p[:, 1] / p[:, 1].max(), 0, 1) ** 1.5)
    a['w'][:, 1] = 255 * (v[:, 11] == 0) * (WIND[k] > 0)
    VB.append(a), IB.append(t.ravel() + base)
    h['r'][k] = [io, int(t.size), base, len(v)]
    base += len(v)
    io += t.size
vb, ib = np.concatenate(VB), np.concatenate(IB)
assert base < 65536, base
h.update(v=base, i=int(io))
hb = json.dumps(h, separators=(',', ':')).encode()
hb += b' ' * ((4 - len(hb) % 4) % 4)
open(OUT + 'natur.bin', 'wb').write(b'AKN1' + struct.pack('<I', len(hb)) + hb + vb.tobytes() + ib.astype('<u2').tobytes())
Image.fromarray(np.round(np.clip(f, 0, 1) * 255).astype(np.uint8), 'RGBA').save(OUT + 'natur_f.webp', quality=84, alpha_quality=80, method=5, exact=True)
Image.fromarray(np.round(np.clip(n, 0, 1) * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(OUT + 'natur_n.webp', quality=86, method=5)
Image.fromarray(np.round(np.clip(f[1024:, :, :3], 0, 1) * 255).astype(np.uint8)).resize((1400, 700)).save('/tmp/work/m2.jpg')
print(base, 'Punkte', io // 3, 'Dreiecke', [os.path.getsize(OUT + 'natur' + e) // 1024 for e in ('.bin', '_f.webp', '_n.webp')], 'KB')
