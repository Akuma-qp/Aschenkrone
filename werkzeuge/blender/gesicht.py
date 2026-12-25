# Schöneres Grundgesicht für mensch, frau, kleid, kleid_m: Form (sanfte Verschiebungen), geschlossene Lippen, Hautbild, Augen,
# dazu die Masken modelle/gesicht.webp neu (3 Spalten: Lippen/Sommersprossen/Fleck, Narbe/Rand/Bemalung, Brauen/Linien/Lidschatten; Mann oben).
# Aufruf: python3 gesicht.py QUELLE ZIEL   (QUELLE = Ordner mit den Dateien vor diesem Schritt, also nach export.py, gurt.py, saum.py)
import json, struct, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt
Q, Z = sys.argv[1:3]
TYP = np.dtype([('p', '<i2', 3), ('r', '<i2'), ('n', 'i1', 4), ('t', 'i1', 4), ('u', '<u2', 2), ('j', 'u1', 4), ('w', 'u1', 4)])
gl = lambda a, lo, hi: (lambda t: t * t * (3 - 2 * t))(np.clip((a - lo) / (hi - lo), 0, 1))
gs = lambda d, s: np.exp(-(d / s) ** 2)
# (Mitte, Reichweite, Verschiebung(a) -> xyz, flach) wie GESICHT in aussehen3d.js; x zählt nach außen
AU = (.0315, .8216, .135); k0 = lambda a: 0 * a[0]
ZUG = {
 'augg': (AU, (.021, .017, .04), lambda a: (a[0] * .20, a[1] * .26, a[2] * .10), 1), 'auga': (AU, (.024, .020, .04), lambda a: (k0(a) + .0045, k0(a), k0(a)), 1),
 'augn': (AU, (.024, .020, .04), lambda a: (k0(a), a[0] * .24, k0(a)), 1), 'brauv': ((.028, .845, .155), (.040, .013, .03), lambda a: (k0(a), k0(a), k0(a) + .005), 0),
 'nasg': ((0, .787, .155), (.022, .024, .030), lambda a: (a[0] * .28, a[1] * .22, a[2] * .40), 0), 'nasl': ((0, .783, .172), (.017, .017, .022), lambda a: (k0(a), k0(a) - .008, k0(a)), 0),
 'nasb': ((0, .783, .160), (.022, .020, .028), lambda a: (a[0] * .45, k0(a), k0(a)), 0), 'nasr': ((0, .805, .166), (.011, .013, .022), lambda a: (k0(a), k0(a), k0(a) + .0045), 0),
 'mundb': ((0, .752, .155), (.036, .012, .035), lambda a: (a[0] * .32, k0(a), k0(a)), 0), 'lippen': ((0, .752, .158), (.026, .012, .025), lambda a: (k0(a), a[1] * .40, k0(a) + .0030), 0),
 'mundw': ((.025, .752, .148), (.016, .013, .035), lambda a: (k0(a) + .0008, k0(a) + .0042, k0(a)), 0),
 'kinnl': ((0, .706, .125), (.038, .022, .055), lambda a: (k0(a), k0(a) - .010, k0(a)), 0), 'kinnv': ((0, .714, .145), (.030, .019, .045), lambda a: (k0(a), k0(a), k0(a) + .009), 0),
 'kinnb': ((0, .714, .130), (.042, .019, .050), lambda a: (a[0] * .38, k0(a), k0(a)), 0), 'kiefer': ((.052, .740, .060), (.032, .026, .055), lambda a: (k0(a) + .0085, k0(a), k0(a)), 0),
 'wange': ((.046, .763, .112), (.024, .022, .034), lambda a: (k0(a) + .0055, k0(a), k0(a) + .004), 0), 'wangenk': ((.052, .797, .112), (.024, .013, .034), lambda a: (k0(a) + .0045, k0(a), k0(a) + .004), 0)}
GRUND = {'m': dict(augg=.24, augn=.12, mundw=.18, brauv=-.15, nasg=-.28, nasb=-.40, wange=.32, wangenk=.30, lippen=.35, mundb=-.15, kinnv=.35, kinnb=.15, kiefer=.35),
         'f': dict(augg=.48, mundw=.95, augn=.22, brauv=-.35, nasg=-.22, nasb=-.18, wange=.85, wangenk=.15, lippen=-.35, mundb=-.05, kiefer=-.75, kinnb=-.35, kinnl=.10, kinnv=.05)}
HF = lambda n: 0 if n[:3] in ('aug', 'bra') else .001 if n[:3] in ('mun', 'lip') else .005   # so viel höher liegt die Stelle bei der Frau
def schub(P, g):
    x = np.abs(P[:, 0]); r = np.zeros_like(P)
    for n, w in GRUND[g].items():
        m, R, f, fl = ZUG[n]; a = [x - m[0], P[:, 1] - m[1] - (HF(n) if g == 'f' else 0), P[:, 2] - m[2]]; d = sum((q / s) ** 2 for q, s in zip(a, R)); k = w * np.exp(-d * d * .7 if fl else -d); v = f(a)
        r[:, 0] += k * v[0] * (np.minimum(1, x / .012) if m[0] else 1); r[:, 1] += k * v[1]; r[:, 2] += k * v[2]
    r[:, 0] *= np.sign(P[:, 0]); r[P[:, 1] < .65] = 0; r[x > .13] = 0; return r
def netz(n, g):
    roh = bytearray(open(f'{Q}/{n}.bin', 'rb').read()); k = struct.unpack_from('<I', roh, 4)[0]; h = json.loads(bytes(roh[8:8 + k])); a = np.frombuffer(roh, TYP, h['v'], 8 + k); I = np.frombuffer(roh, '<u2', h['i'], 8 + k + 28 * h['v']).astype(int); s = h['s'] / 32767; P = a['p'] * s
    T = I[h['r']['head'][0]:sum(h['r']['head'])].reshape(-1, 3)
    # Lippenspalt: offene Kanten am Mund suchen, daraus die Mundlinie
    _, w = np.unique(a['p'][:, :3], axis=0, return_inverse=True); w = w.ravel(); E = {}
    for t in T:
        for i in range(3): E.setdefault(tuple(sorted((w[t[i]], w[t[(i + 1) % 3]]))), []).append((t[i], t[(i + 1) % 3], t[(i + 2) % 3]))
    ob, un = set(), set()
    for e, l in E.items():
        if len(l) == 1:
            i, j, m = l[0]
            if all(abs(P[q, 0]) < .034 and .735 < P[q, 1] < .772 and P[q, 2] > .11 for q in (i, j)): (ob if P[m, 1] > (P[i, 1] + P[j, 1]) / 2 else un).update((w[i], w[j]))
    beide = np.array([i for i in range(len(P)) if w[i] in ob or w[i] in un]); xm = np.abs(P[beide, 0]).max(); yy = np.polyfit(P[beide, 0] ** 2, P[beide, 1], 1); linie = lambda x: yy[1] + yy[0] * x ** 2
    zz = np.polyfit(P[beide, 0] ** 2, P[beide, 2], 2); print(n, 'Spalt', len(ob), len(un), 'halbe Breite', xm.round(4), 'Mitte', linie(0).round(4))
    unten = np.array([w[i] in un and w[i] not in ob for i in range(len(P))]); P = P.copy(); P[unten] += [0, .0026, -.0006]; P[np.array([w[i] in ob and w[i] not in un for i in range(len(P))])] += [0, -.0010, -.0004]   # Lippen schließen
    r = schub(P, g); h_ = .0015; J = [(schub(P + np.eye(3)[c] * h_ * np.where(P[:, :1] < 0, -1, 1) ** (c == 0), g) - r) / h_ for c in range(3)]
    nn = a['n'][:, :3].astype(float); sg = np.where(P[:, 0] < 0, -1, 1); J[0] = J[0] * sg[:, None]; m = np.abs(r).sum(1) > 2e-5; o = nn - np.stack([(j * nn).sum(1) for j in J], 1); o /= np.linalg.norm(o, axis=1, keepdims=True) + 1e-9; a['n'][m, :3] = np.round(o[m] * 127); P = P + r
    # Lider etwas weiter öffnen (nur die Haut, nicht der Augapfel)
    kn = np.zeros(len(P), bool); kn[np.unique(T)] = True; c = np.array(AU) - [0, .001 if g == 'f' else 0, 0]; ay = P[:, 1] - c[1]; q = gs(np.abs(P[:, 0]) - c[0], .017) * np.exp(-(ay / .0105) ** 4) * (P[:, 2] > .12) * kn; P[:, 1] += q * ay * (.30 if g == 'f' else .14)
    kopf = np.unique(T); aend = (np.abs(P - a['p'] * s).sum(1) > 1e-6); a['p'][aend] = np.round(P[aend] / s); h['ges'] = 1; kk = json.dumps(h, separators=(',', ':')).encode(); kk += b' ' * ((4 - len(kk) % 4) % 4); open(f'{Z}/{n}.bin', 'wb').write(b'AKM1' + struct.pack('<I', len(kk)) + kk + roh[8 + k:])
    e = np.unique(I[h['r']['eyes'][0]:sum(h['r']['eyes'])]); e = P[e]; e = e[e[:, 0] > 0]; q = np.linalg.lstsq(np.c_[2 * e, np.ones(len(e))], (e ** 2).sum(1), rcond=None)[0]
    ml = lambda x: linie(x) + schub(np.stack([x.ravel(), linie(x.ravel()), np.polyval(zz, x.ravel() ** 2)], 1), g)[:, 1].reshape(x.shape)
    return dict(P=P, UV=a['u'] / 65535, T=T, C=q[:3], R=(q[3] + q[:3] @ q[:3]) ** .5, xm=xm * (1 + .32 * GRUND[g].get('mundb', 0)), ml=ml)
def lage(D, N):   # Ort im Raum je Bildpunkt im Kopf-Viertel
    pos = np.zeros((N, N, 3)); da = np.zeros((N, N), bool); P, UV = D['P'], D['UV']
    for t in D['T']:
        q = UV[t] * 2 * N - .5; a, b, c = q; lo = np.floor(q.min(0)).astype(int).clip(0, N - 1); hi = np.ceil(q.max(0)).astype(int).clip(0, N - 1); d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9: continue
        gx, gy = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1)); w1 = ((gx - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (gy - a[1])) / d; w2 = ((b[0] - a[0]) * (gy - a[1]) - (gx - a[0]) * (b[1] - a[1])) / d; m = (w1 > -.02) & (w2 > -.02) & (w1 + w2 < 1.02)
        pos[gy[m], gx[m]] = (P[t[0]] + w1[..., None] * (P[t[1]] - P[t[0]]) + w2[..., None] * (P[t[2]] - P[t[0]]))[m]; da[gy[m], gx[m]] = True
    i = distance_transform_edt(~da, return_distances=False, return_indices=True); return pos[tuple(i)], da
def lippen(D, pos, weich):
    x, y, z = np.abs(pos[..., 0]), pos[..., 1], pos[..., 2]; wm = D['xm'] * .97; t1 = x / wm; t = np.clip(t1, 0, 1); dz = y - D['ml'](x); f = D['f']
    hu = (.0072 if f else .0056) * (1 - t ** 2.3) ** .85 * (1 - .22 * gs(x, .0032)) * (1 + .10 * gs(x - .0065, .004)); hd = (.0088 if f else .0074) * (1 - t ** 2.1) ** .85; hh = np.where(dz > 0, hu, hd) + 1e-5
    return 1 / (1 + np.exp(((np.abs(dz) - hh) / weich).clip(-50, 50))) * (z > .10) * (x < wm * 1.02), dz, t1
def spalt(N, dick, f=0):   # dunkle Linie zwischen den Lippen, glatt im Bildraum (Kopf-Viertel mit N Punkten)
    k = N / 512; v, u = np.mgrid[0:N, 0:N] / k; t = np.abs(u - 255.5) / (37 if f else 40); dick = dick * (1 - .55 * np.clip(t, 0, 1) ** 2); vc = 256.6 - 1.6 * np.clip(t, 0, 1) ** 2; return gs(v - vc, dick) * (1 - gl(t, .80, 1.06))
def haut(n, D):   # Hautbild: eingebackene Schatten im Gesicht aufhellen, Lippen und Lider sauber
    im = np.asarray(Image.open(f'{Q}/{n}_f.webp').convert('RGB')).astype(float) / 255; N = 512; pos, da = lage(D, N); A = im[:N, :N].copy(); x, y, z = np.abs(pos[..., 0]), pos[..., 1], pos[..., 2]; f = D['f']
    vorn = gl(z, .03, .07) * gl(y, .665, .70) * (1 - gl(y, .885, .91)); L = A.mean(-1); stirn = (x < .03) & (y > .855) & (y < .885) & (z > .1) & da; c0 = np.median(A[stirn], 0); print(n, 'Haut', c0.round(3))
    naslo = gs(np.hypot((x - .007) / 1.3, y - D['nl']), .0045) * (z > .13)
    # grobe Farbe durch gleichmäßige Haut ersetzen, feine Struktur behalten
    grob = np.stack([gaussian_filter(np.where(da, A[..., k], c0[k]), 5) for k in range(3)], -1); fein = np.clip(A / np.maximum(grob, .05), .93, 1.07); fein = 1 + (fein - 1) * .8
    B = c0 * np.ones_like(A)
    B *= 1 - np.array([.0, .13, .11]) * (gs(np.hypot((x - .046) / 1.25, y - .782), .019) * (z > .06) * (.9 if f else .55))[..., None]      # Wangenröte
    B *= 1 - np.array([.0, .09, .08]) * (gs(np.hypot(x, y - .786), .011) * (z > .14))[..., None]                                          # Nasenspitze
    if not f: B *= 1 - np.array([.10, .075, .05]) * (gl(y, .69, .71) * (1 - gl(y, .757, .775 - .0)) * gl(z, .03, .08))[..., None]            # Bartschatten
    C, R = D['C'], D['R']; d = np.linalg.norm(np.stack([x, y, z], -1) - C, axis=-1); ax, ay = x - C[0], y - C[1]
    falte = gs(ay - (.0125 - ax ** 2 * 16), .0016) * (1 - gl(np.abs(ax), .014, .021)) * (z > .10); falte = gaussian_filter(falte, 2.5); B *= 1 - np.array([.08, .13, .13]) * falte[..., None]                     # Lidfalte
    B *= 1 - np.array([.02, .05, .04]) * (gs(np.hypot(ax / 1.4, ay - .006), .011) * (z > .10))[..., None]                                      # Lid etwas wärmer
    li, dz, t = lippen(D, pos, .0011); li = gaussian_filter(np.maximum(li, spalt(N, 5.0, f)), 1.6); lf = np.array([.86, .62, .62] if f else [.88, .72, .69]); B = B * (1 - li[..., None] * (1 - lf)); B *= 1 - np.array([.50, .60, .58]) * (spalt(N, 3.4, f) * .62)[..., None]
    B *= 1 - np.array([.07, .09, .09]) * (gs(dz + (.0118 if f else .0105), .0028) * gs(x, .013) * (z > .1))[..., None]                          # Schatten unter der Lippe
    B *= 1 - np.array([.34, .42, .42]) * (.7 if f else 1) * naslo[..., None]
    k = vorn[..., None]; A = A * (1 - k) + B * fein * k; im[:N, :N] = np.where(da[..., None], A, A)
    # Reliefbild: um Augen und Mund stecken Backfehler, dort glatt; sonst im Gesicht leicht beruhigt
    nm = np.asarray(Image.open(f'{Q}/{n}_n.webp').convert('RGB')).astype(float); q = nm.shape[0] // 2; g1 = lambda m: np.asarray(Image.fromarray((np.clip(m, 0, 1) * 255).astype('u1')).resize((q, q), Image.BILINEAR))[..., None] / 255.
    glatt = np.maximum(gl(-np.hypot(ax / 1.25, ay), -.030, -.020) * (z > .06), gl(-np.hypot(x / 1.25, dz / .62), -.036, -.026) * (z > .09)); glatt = np.maximum(gaussian_filter(glatt, 2), .45 * vorn); K = nm[:q, :q]; w_ = g1(glatt); K[..., :2] = (K * (1 - w_) + 127.5 * w_)[..., :2]; nm[:q, :q] = K
    Image.fromarray(np.round(nm).astype('u1')).save(f'{Z}/{n}_n.webp', quality=90, method=6)
    # Auge: graue Iris (Farbe kommt aus dem Spiel), heller weicher Augapfel, oben im Schatten des Lids
    M = 128; S = 4; yy, xx = np.mgrid[0:M * S, 0:M * S] / (M * S) - .5; rr = np.hypot(xx, yy) * .125; w = np.arctan2(yy, xx); rng = np.random.default_rng(3); fa = np.zeros_like(rr)
    for q in range(60): fa += rng.normal() * np.cos((w * rng.integers(5, 60)) + rng.uniform(0, 6.3)) / 8
    ri = .0225; iris = .50 + .10 * np.clip(fa, -1.6, 1.6) + .20 * gs(rr - ri * .52, ri * .20) + .10 * gl(yy, 0, .16); iris *= 1 - .62 * gl(rr, ri * .80, ri); iris *= gl(rr, ri * .36, ri * .45); e = np.stack([iris] * 3, -1)
    sk = np.array([.86, .835, .81]) * (1 - .40 * gl(-yy, .10, .34) - .22 * gl(np.abs(xx), .20, .42))[..., None]; a = gl(rr, ri * .96, ri * 1.05)[..., None]; e = e * (1 - a) + sk * a
    li_ = gs(np.hypot(xx + .055, yy + .062), .024)[..., None]; e = e * (1 - li_) + li_ * .97; e = np.asarray(Image.fromarray((np.clip(e, 0, 1) * 255).astype('u1')).resize((M, M), Image.LANCZOS)) / 255; im[:M, 768:768 + M] = e
    Image.fromarray(np.round(np.clip(im, 0, 1) * 255).astype('u1')).save(f'{Z}/{n}_f.webp', quality=92, method=6)
AX, AY, AW, AH = 112, 68, 288, 216   # Ausschnitt im Kopf-Viertel (512er Maß), dieselben Zahlen stehen im Shader in r3m.js
def masken(D, alt, reihe):
    N = 1024; pos, da = lage(D, N); pos = pos[AY * 2:(AY + AH) * 2, AX * 2:(AX + AW) * 2]; x, y, z = np.abs(pos[..., 0]), pos[..., 1], pos[..., 2]; f = D['f']; W, H = AW * 2, AH * 2
    t1, t2 = [np.asarray(alt.crop((j * AW, reihe * AH, (j + 1) * AW, (reihe + 1) * AH)).resize((W, H), Image.BICUBIC)) / 255. for j in (0, 1)]; t1 = t1.copy(); li, dz, t = lippen(D, pos, .0007); t1[..., 0] = gaussian_filter(np.maximum(li, spalt(N, 5.0, f)[AY * 2:(AY + AH) * 2, AX * 2:(AX + AW) * 2]), 2.2)
    # Brauen: Feld (1 in der Mitte, 0 außen) mit Haarstrichen, die Breite wählt der Shader über die Schwelle
    C, R = D['C'], D['R']; by = C[1] + (.0235 if f else .0188); s = (x - (.0135 if f else .0125)) / (.0445 if f else .0465); q = np.clip(s, 0, 1); mitte = by + ((.0075 if f else .0055) * np.sin(np.clip(q / .68, 0, 1) * np.pi / 2) - .0090 * np.clip((q - .62) / .38, 0, 1) ** 1.5) ; hb = (.0032 if f else .0044) * (1 - .10 * q) * (1 - .75 * gl(q, .55, 1))
    fe = 1 - np.abs(y - mitte) / (hb * 2.2); fe *= gl(s, -.05, .10) * (1 - gl(s, .92, 1.04)); rng = np.random.default_rng(8); no = gaussian_filter(rng.normal(size=(H, W)), .6); u = (x * .55 + (y - mitte) * (1.0 - 1.3 * q)) / .00075
    st = .5 + .5 * np.sin(u * 1.9 + gaussian_filter(rng.normal(size=(H, W)), 3) * 18); fe = np.clip(fe + (st - .5) * .15 * (fe > .05) + no * .06 * (fe > .05), 0, 1) * (z > .08)
    # Linien: Wimpernkranz (oben kräftig, unten zart) und Lippenspalt
    d = np.linalg.norm(np.stack([x, y, z], -1) - C, axis=-1) - R; ax, ay = x - C[0], y - C[1]; nah = (z > .10) & (np.hypot(ax / 1.25, ay) < .019); kante = gs(d - .0004, .0011) * nah; wi = kante * np.where(ay > -.0005, 1.0 if f else .80, .10) * gl(z, C[2] + .003, C[2] + .008) * (1 - gl(ay, .0065, .0090))
    sp = spalt(N, 1.7, f)[AY * 2:(AY + AH) * 2, AX * 2:(AX + AW) * 2] * .55; li2 = np.maximum(np.clip(gaussian_filter(wi, 1.3) * 1.7, 0, 1), sp)
    # Lidschatten
    lid = gl(ay, -.001, .003) * (1 - gl(ay, .010, .019)) * (1 - gl(np.abs(ax - .001), .013, .024)) * (z > .09)
    return np.concatenate([t1, t2, np.stack([fe, li2, lid], -1)], 1)
if __name__ == '__main__':
    alt = Image.open(f'{Q}/gesicht.webp').convert('RGB'); R = {}
    for n in ('mensch', 'frau', 'kleid', 'kleid_m'):
        g = 'f' if n in ('frau', 'kleid') else 'm'; D = netz(n, g); D['f'] = g == 'f'; D['nl'] = .7755 if g == 'm' else .7815; haut(n, D); R.setdefault(g, D)
    b = np.concatenate([masken(R['m'], alt, 0), masken(R['f'], alt, 1)], 0); Image.fromarray(np.round(np.clip(b, 0, 1) * 255).astype('u1')).save(f'{Z}/gesicht.webp', quality=90, method=6); Image.fromarray(np.round(np.clip(b, 0, 1) * 255).astype('u1')).save('/tmp/w/ge.png')
