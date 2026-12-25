# Neue Rinde für alle Bäume: ersetzt die beiden Rindenstreifen (Eiche, Birke) im Bildatlas modelle/natur_f.webp und natur_n.webp.
# Aufruf im Repo-Ordner, nach natur.py: python werkzeuge/blender/rinde_tex.py
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf0
from scipy.spatial import cKDTree
W, H = 256, 1024; Y, X = np.mgrid[0:H, 0:W]; X = X / W; Y = Y / W          # Einheit: Umfang des Stamms, Höhe also 0 bis 4
gf = lambda a, s: gf0(a, s, mode='wrap')


def wolke(beta, seed, ax=1., ay=1.):
    q = np.random.default_rng(seed); f = np.hypot(np.fft.fftfreq(W)[None] * W * ax, np.fft.fftfreq(H)[:, None] * W * ay); f[0, 0] = 1
    s = np.fft.fft2(q.normal(size=(H, W))) * np.maximum(f, .4) ** -beta; s[0, 0] = 0; a = np.fft.ifft2(s).real; return a / a.std()


def platten(nx, ny, seed, warp):
    """längliche Rindenplatten: Abstand zum Rand der Platte und eine Zufallszahl je Platte"""
    q = np.random.default_rng(seed); n = nx * ny; c = np.stack([q.random(n), q.random(n) * 4], -1)
    C = np.concatenate([c + [i, j * 4] for i in (-1, 0, 1) for j in (-1, 0, 1)]); st = np.array([1, ny / (4 * nx)])
    x = X + warp * .035 * wolke(1.6, seed + 1, .7, 1.6); y = Y + warp * .09 * wolke(1.4, seed + 2, 1.5, .6)
    d, k = cKDTree(C * st).query(np.stack([x, y], -1).reshape(-1, 2) * st, k=2); return ((d[:, 1] - d[:, 0]) * nx).reshape(H, W), q.random(n)[k[:, 0] % n].reshape(H, W)


def relief(h, s):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * s; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * s
    v = np.stack([-gx, gy, np.ones_like(h)], -1); return v / np.linalg.norm(v, axis=-1, keepdims=True)


# Eiche: tiefe Längsfurchen, dazwischen gewölbte, quer gerissene Leisten
e1, r1 = platten(8, 9, 3, 1.); e2, r2 = platten(18, 60, 5, .5)
h = np.clip(e1 / .55, 0, 1) ** .55 * (.72 + .28 * r1) + .22 * np.clip(e2 / .5, 0, 1) ** .6 + .07 * wolke(1.1, 9, 1, .35) + .05 * wolke(.7, 10, 1, .3)
h = gf(h, .7); f = np.clip((h - .15) / .95, 0, 1); ao = np.clip(1 + 1.1 * (h - gf(h, 6)), .35, 1.3)
c = np.array([.17, .125, .095]) * (1 - f[..., None]) + np.array([.60, .52, .43]) * f[..., None]; c *= (.86 + .28 * r1)[..., None] * (1 + .07 * wolke(1.4, 11)[..., None]) * ao[..., None]
grau = np.clip(.35 + .35 * wolke(1.6, 12), 0, 1)[..., None] * f[..., None]; c = c * (1 - .45 * grau) + np.array([.56, .55, .50]) * .45 * grau * ao[..., None]
moos = np.clip((wolke(1.7, 13) - 1.3) * 1.3, 0, 1)[..., None]; c = c * (1 - .55 * moos) + np.array([.34, .37, .22]) * (.5 + .6 * f[..., None]) * .55 * moos
eiche = c * 1.12, relief(h, 4.2)
# Birke: helle, dünne Haut mit Querstrichen, alte Stellen schwarz aufgerissen
rng = np.random.default_rng(4); l = np.zeros((H, W))
for i in range(150):
    y, x, w, t = rng.integers(0, H), rng.integers(0, W), rng.integers(8, 60), rng.integers(1, 4)
    for d in range(-t, t + 1): b = w * (1 - (d / (t + 1)) ** 2) / 2; l[(y + d) % H, np.arange(int(x - b), int(x + b) + 1) % W] = rng.uniform(.6, 1)
l = gf(l, .8); e3, r3 = platten(6, 34, 21, .8); alt = np.clip((wolke(1.9, 22, 1, .8) - 1.15) * 2.4, 0, 1) * np.clip(1.25 - e3 / .5, 0, 1)
k = np.maximum(l * .85, alt); hell = np.array([.83, .80, .75]) * (1 + .055 * wolke(1.5, 23, .5, 2)[..., None]); rosa = np.clip(wolke(1.8, 24), 0, 1.5)[..., None] * .10
c = hell * (1 - rosa) + np.array([.80, .62, .50]) * rosa; c = c * (1 - k[..., None]) + np.array([.13, .11, .10]) * k[..., None]; hb = -.45 * k + .05 * wolke(1.2, 25, .4, 2)
birke = c, relief(gf(hb, .8), 2.6)
O = 'modelle/'; a = np.asarray(Image.open(O + 'natur_f.webp').convert('RGBA')).copy(); n = Image.open(O + 'natur_n.webp').convert('RGB'); klein = n.size; n = np.asarray(n.resize((a.shape[1], a.shape[0]), Image.LANCZOS)).copy()
for x, (f, m) in ((1024, eiche), (1280, birke)):
    a[:H, x:x + W, :3] = np.clip(f, 0, 1) * 255; a[:H, x:x + W, 3] = 255; n[:H, x:x + W] = (m * .5 + .5) * 255
Image.fromarray(a, 'RGBA').save(O + 'natur_f.webp', quality=90, alpha_quality=85, method=6, exact=True); Image.fromarray(n).resize(klein, Image.LANCZOS).save(O + 'natur_n.webp', quality=86, method=6)
