# Zutaten für aussehen3d.js: weiche Verformung der Brust unter Stoff und Masken für das Gesicht.
# Aufruf: SEX=m|f WK=/tmp/work/<m|f>/ python aussehen.py ZIELORDNER   (vorher cloth.py und human.py laufen lassen)
# Schreibt <ziel>/feld_<m|f>.json (Tiefe je Stufe als Raster, x gespiegelt) und <ziel>/gesicht_<m|f>.png
import os, sys, json, gzip, struct, pickle, base64
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
import numpy as np, mh
from scipy.interpolate import LinearNDInterpolator
from scipy.ndimage import gaussian_filter
FR = os.environ.get('SEX') == 'f'; WK = os.environ['WK']; ZIEL = sys.argv[1]; G_ = 'f' if FR else 'm'
MOD = os.path.join(HIER, '..', '..', 'modelle')
DT = np.dtype([('p', '<i2', 3), ('r', '<i2'), ('n', 'i1', 4), ('t', 'i1', 4), ('u', '<u2', 2), ('j', 'u1', 4), ('w', 'u1', 4)])
b = open(os.path.join(MOD, 'frau.bin' if FR else 'mensch.bin'), 'rb').read(); hl = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8 + hl])
v = np.frombuffer(b, DT, h['v'], 8 + hl); I = np.frombuffer(b, '<u2', h['i'], 8 + hl + h['v'] * 28).astype(int)
P = v['p'] / 32767 * h['s']; UV = v['u'] / 65535; teil = lambda n: I[h['r'][n][0]:sum(h['r'][n])].reshape(-1, 3)
yup = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1)

# ---- Oberweite: Körper mit verschiedenen Größen, darüber Stoff als gespannte Haut (Hindernisaufgabe)
ST = .005; xs = np.arange(-.26, .2601, ST); ys = np.arange(.16, .6401, ST); XX, YY = np.meshgrid(xs, ys)
B = 'breast/female-young-averagemuscle-averageweight-'
def koerper(ziele):
    V = mh.toB(mh.male([(B + n, w) for n, w in ziele])[0])[:13380]; return yup(V)
W0 = mh.weights(); arm = np.zeros(13380)
for k, l in W0.items():
    if any(x in k for x in ('upperarm', 'lowerarm', 'hand', 'index', 'middle', 'ring', 'pinky', 'thumb')):
        for i, w in l:
            if i < 13380: arm[i] += w
F = [f for f, g in zip(*[mh.load_obj()[k] for k in (2, 4)]) if g == 'body']; T = np.array([t for f in F for t in ((f[0], f[1], f[2]), (f[0], f[2], f[-1]))])
def tiefe(Q, tri, frei):
    n = np.zeros_like(Q); c = np.cross(Q[tri[:, 1]] - Q[tri[:, 0]], Q[tri[:, 2]] - Q[tri[:, 0]])
    for k in range(3): np.add.at(n, tri[:, k], c)
    k = frei & (n[:, 2] > 0) & (np.abs(Q[:, 0]) < .30) & (Q[:, 1] > .10) & (Q[:, 1] < .70) & (Q[:, 2] > -.03); z = LinearNDInterpolator(Q[k][:, :2], Q[k][:, 2])(XX, YY); return np.where(np.isnan(z), 0, z)
def stoff(z, zug=.62):
    o = gaussian_filter(z, .017 / ST) + .012; s = o.copy()
    for _ in range(900):
        m = s.copy(); m[1:-1, 1:-1] = .25 * (s[:-2, 1:-1] + s[2:, 1:-1] + s[1:-1, :-2] + s[1:-1, 2:]); s = np.maximum(m, o); s[0], s[-1], s[:, 0], s[:, -1] = o[0], o[-1], o[:, 0], o[:, -1]
    return gaussian_filter(s * zug + o * (1 - zug), .015 / ST)
frei = arm < .35
if FR: weg = [('averagecup-maxfirmness', -.5)]; ST_ = [weg + [('mincup-averagefirmness', .95)], weg + [('maxcup-averagefirmness', .12)], weg + [('maxcup-averagefirmness', .42)], weg + [('maxcup-averagefirmness', .76)]]
else: ST_ = [[], [('maxcup-averagefirmness', .33)], [('maxcup-averagefirmness', .62)], [('maxcup-averagefirmness', .90)]]
S = [stoff(tiefe(koerper(z), T, frei)) for z in ST_]
grund = stoff(tiefe(koerper([]), T, frei))   # Körper, über dem die vorhandene Kleidung genäht ist
apex = np.unravel_index(np.argmax((S[3] - S[0]) * (XX > 0)), XX.shape); ax, ay = xs[apex[1]], ys[apex[0]]; print(G_, 'Scheitel', round(ax, 3), round(ay, 3), 'Tiefe', [round(float((s - grund)[apex]), 4) for s in S])
gl = lambda a, lo, hi: (lambda t: t * t * (3 - 2 * t))(np.clip((a - lo) / (hi - lo), 0, 1))
if os.environ.get('BILD'): np.save(f'{ZIEL}/s_{G_}.npy', np.array(S + [grund]))
maske = gl(YY, ay - .19, ay - .09) * (1 - gl(YY, ay + .10, ay + .17)) * (1 - gl(np.abs(XX), ax + .07, ax + .135))
if FR:   # Falten über der Spitze glätten, sonst wirkt sie bei großer Oberweite spitz
    la = sum(np.where((v['j'][:, k] >= 7) & (v['j'][:, k] <= 12), v['w'][:, k] / 255, 0) for k in range(4)); rest = gaussian_filter(grund - tiefe(P, teil('tunika'), la < .2), .008 / ST)
    nah = 1 - gl(np.abs(XX), .10, .155); rest -= np.median(rest[(nah > .9) & (YY > ay - .02) & (YY < ay + .06)]); rest = np.clip(rest, -.03, .012) * nah * gl(YY, ay - .12, ay - .05) * (1 - gl(YY, ay + .06, ay + .12)); print('Glättung', rest.min().round(4), rest.max().round(4))
else: rest = 0
D = [(lambda d: (d + d[:, ::-1]) / 2)((s - grund + rest * min(1, k)) * maske) for k, s in enumerate(S)]
hx = np.arange(0, .2401, .01); hy = np.arange(.17, .6301, .01); jx = [int(round((x + .26) / ST)) for x in hx]; jy = [int(round((y - .16) / ST)) for y in hy]
feld = [base64.b64encode(np.clip(np.round(d[np.ix_(jy, jx)] / .0008), -127, 127).astype('i1').tobytes()).decode() for d in D]
print('Bereich', [(round(float(d.min()), 4), round(float(d.max()), 4)) for d in D])
json.dump(dict(nx=len(hx), ny=len(hy), y0=.17, s=.01, k=.0008, d=feld), open(f'{ZIEL}/feld_{G_}.json', 'w'))

# ---- Gesicht: Lage jedes Bildpunkts im Kopf-Viertel der Textur, daraus Masken
N = 512; pos = np.zeros((N, N, 3)); da = np.zeros((N, N), bool)
for t in teil('head'):
    q = UV[t] * 2 * N - .5; a, b2, c = q; lo = np.floor(q.min(0)).astype(int).clip(0, N - 1); hi = np.ceil(q.max(0)).astype(int).clip(0, N - 1); d = (b2[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b2[1] - a[1])
    if abs(d) < 1e-9: continue
    gx, gy = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1)); w1 = ((gx - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (gy - a[1])) / d; w2 = ((b2[0] - a[0]) * (gy - a[1]) - (gx - a[0]) * (b2[1] - a[1])) / d; m = (w1 > -.02) & (w2 > -.02) & (w1 + w2 < 1.02)
    pos[gy[m], gx[m]] = (P[t[0]] + np.stack([w1, w2], -1)[..., :1] * (P[t[1]] - P[t[0]]) + np.stack([w1, w2], -1)[..., 1:] * (P[t[2]] - P[t[0]]))[m]; da[gy[m], gx[m]] = True
X, Z, Y = pos[..., 0], pos[..., 1], -pos[..., 2]   # wie in bake.py: Z hoch, Y nach hinten
D_ = pickle.load(open(WK + 'hum.pkl', 'rb')); e = D_['ey']; xa = np.abs(X); front = (Y < -.05) & da
sm = D_['seam']; o_ = np.argsort(np.abs(sm[:, 0])); sx = np.abs(sm[o_, 0]); wm = sx.max(); bx = np.linspace(0, wm, 9); sz = np.interp(xa, (bx[1:] + bx[:-1]) / 2, [sm[o_, 2][(sx >= p - .001) & (sx <= q + .001)].mean() for p, q in zip(bx, bx[1:])]); t = np.clip(xa / (wm * 1.03), 0, 1)
hu = .0088 * (1 - t ** 2.4) ** .8 * (1 - .20 * np.exp(-(xa / .0035) ** 2)); hd = .0100 * (1 - t ** 2.2) ** .9; dz = Z - sz; hh = np.where(dz > 0, hu, hd) + 1e-5
lippe = (1 / (1 + np.exp(((np.abs(dz) - hh) / .0008).clip(-50, 50)))) * (Y < -.09) * (xa < wm * 1.03) * (1 - .8 * np.exp(-(dz / .0011) ** 2))
rng = np.random.default_rng(4); mund = float(sm[:, 2].mean()); az, nz = e[2], .5 * (e[2] + mund)
som = np.zeros((N, N))
for _ in range(120):   # Sommersprossen: Wangen und Nasenrücken, unregelmäßig groß und stark
    x = rng.normal(0, .036); z = nz + .006 + rng.normal(0, .0105); r = rng.uniform(.0007, .0017); som = np.maximum(som, np.exp(-(np.hypot(X - x, (Z - z)) / r) ** 2.5) * rng.uniform(.35, .95))
som *= front
fleck = np.exp(-(np.hypot(X - .026, Z - (mund + .010)) / .0019) ** 4) * front
# Narbe: schräg über Braue und Wange (rechte Seite der Figur), Kante heller, Mitte dunkler
s0, s1 = np.array([-.045, az + .040]), np.array([-.030, nz - .006]); r_ = s1 - s0; q = np.clip(((X - s0[0]) * r_[0] + (Z - s0[1]) * r_[1]) / (r_ @ r_), 0, 1); wx = s0[0] + q * r_[0] + .0016 * np.sin(q * 9); d = np.hypot(X - wx, Z - s0[1] - q * r_[1]); wb = .0030 * (.45 + np.sin(np.pi * q)) ; lid = 1 - np.exp(-((Z - az) / .010) ** 4)
narbe = np.exp(-(d / wb) ** 2) * front * lid; rand = np.exp(-((d - wb * 1.9) / (wb * .8)) ** 2) * front * lid * .5
# Kriegsbemalung: zwei breite Fingerstriche je Wange und einer über die Stirn, mit rauem Rand
rau = gaussian_filter(rng.normal(0, 1, (N, N)), 1.3); rau /= rau.std(); mal = np.zeros((N, N))
for k, (z, x0, x1) in enumerate(((nz + .010, .026, .066), (nz - .004, .028, .062))):
    s = Z - (z - (xa - .03) * .28); mal = np.maximum(mal, (1 / (1 + np.exp(((np.abs(s) - .0040) / .0006 + rau * .5).clip(-50, 50)))) * gl(xa, x0, x0 + .004) * (1 - gl(xa, x1 - .012, x1)))
s = Z - (az + .054 - xa * .10); mal = np.maximum(mal, (1 / (1 + np.exp(((np.abs(s) - .0036) / .0006 + rau * .5).clip(-50, 50)))) * (1 - gl(xa, .020, .040))); mal *= front * np.clip(.86 + .10 * rau, .5, 1)
AX, AY, AW, AH = 112, 68, 288, 216   # Ausschnitt mit dem Gesicht, dieselben Zahlen stehen im Shader in r3m.js
from PIL import Image
bild = np.concatenate([np.stack([lippe, som, fleck], -1), np.stack([narbe, rand, mal], -1)], 1); Image.fromarray(np.round(np.clip(bild, 0, 1) * 255).astype('u1')).save(f'{ZIEL}/gesicht_{G_}.png')
if all(os.path.exists(f'{ZIEL}/gesicht_{g}.png') for g in 'mf'):   # beide fertig: ein Bild (Mann oben) und eine Datei für die Verformung
    a = Image.new('RGB', (AW * 2, AH * 2))
    for k, g in enumerate('mf'):
        q = Image.open(f'{ZIEL}/gesicht_{g}.png')
        for j in (0, 1): a.paste(q.crop((AX + j * N, AY, AX + AW + j * N, AY + AH)), (j * AW, k * AH))
    a.save(f'{ZIEL}/gesicht.webp', quality=92, method=6); json.dump({g: json.load(open(f'{ZIEL}/feld_{g}.json')) for g in 'mf'}, open(f'{ZIEL}/brust.json', 'w'), separators=(',', ':'))
ys_, xs_ = np.where(bild[:, :N].max(-1) + bild[:, N:].max(-1) > .02); print('Ausschnitt', xs_.min(), xs_.max(), ys_.min(), ys_.max(), 'von', N)
