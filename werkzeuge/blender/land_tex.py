# Kachelbare Felsoberfläche für land3d.js: modelle/land_fels_f.webp (Farbe, Mittelwert 0.5) und land_fels_n.webp (Relief x, y, Höhe)
# Aufruf im Repo-Ordner: python werkzeuge/blender/land_tex.py
import numpy as np, sys
from PIL import Image
from scipy.ndimage import gaussian_filter as gf0, map_coordinates
from scipy.spatial import cKDTree
N = 1024; r = np.random.default_rng(7); gf = lambda a, s: gf0(a, s, mode='wrap')
Y, X = np.mgrid[0:N, 0:N] / N


def norm(a): return (a - a.min()) / (a.max() - a.min())


def wolke(beta, seed, ax=1., ay=1.):
    """kachelbares Rauschen über die Frequenzen; beta = Glätte, ax/ay strecken"""
    q = np.random.default_rng(seed); fx = np.fft.fftfreq(N)[None] * N * ax; fy = np.fft.fftfreq(N)[:, None] * N * ay
    f = np.hypot(fx, fy); f[0, 0] = 1; s = np.fft.fft2(q.normal(size=(N, N))) * f ** -beta; s[0, 0] = 0
    a = np.fft.ifft2(s).real; return a / a.std()


def bruch(n, seed, flach, warp, neig):
    """Bruchflächen: jede Zelle ist eine eigene, leicht gekippte Ebene. flach > 1 = breite, niedrige Schollen"""
    q = np.random.default_rng(seed); c = q.random((n, 2)); C = np.concatenate([c + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)])
    x = X + warp * wolke(1.9, seed + 1) * .012; y = Y + warp * wolke(1.9, seed + 2) * .012
    d, k = cKDTree(C * [1, flach]).query(np.stack([x, y * flach], -1).reshape(-1, 2), k=2)
    e = (d[:, 1] - d[:, 0]).reshape(N, N) * np.sqrt(n); k = k[:, 0]; g = q.normal(size=(n, 2)) * neig; o = q.normal(size=n)
    v = np.stack([x.ravel(), y.ravel()], -1) - C[k]; i = k % n
    return (o[i] + (v * g[i]).sum(1) * np.sqrt(n)).reshape(N, N), e


H = np.zeros((N, N)); riss = np.zeros((N, N))
for n, fl, a, w, ng, rs in ((16, 1.7, 1.0, 2.2, 1.5, .75), (70, 2.2, .46, 1.7, 1.7, .55), (420, 1.9, .17, 1.0, 1.9, .34), (2600, 1.6, .055, .6, 2., .12)):
    b, e = bruch(n, n, fl, w, ng); H += a * b; riss = np.maximum(riss, rs * np.clip(1 - e / .10, 0, 1) * np.clip(.5 + .6 * wolke(1.6, n + 9), 0, 1))
H += .30 * wolke(1.7, 40, .5, 1.6) + .05 * wolke(1.0, 41)                                      # Schichtung und Körnung
H = gf(H, .8) - riss * .55; H = (H - gf(H, 110)) ; H /= H.std()
gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * 2.6; gy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) * 2.6
nn = np.stack([-gx, gy, np.ones_like(H)], -1); nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
ao = np.clip(1 + .55 * (H - gf(H, 5)) , .35, 1.25) * np.clip(1 + .22 * (H - gf(H, 28)), .45, 1.2)
c = np.ones((N, N, 3)) * .5 * (1 + .10 * wolke(1.5, 50) + .05 * wolke(.6, 51))[..., None]
w = wolke(1.8, 52)[..., None]; c = c * (1 + np.array([.055, .008, -.05]) * np.clip(w, -1.5, 1.5) * .8)   # wärmere und kühlere Stellen
sch = np.clip(wolke(1.7, 53, .35, 2.2) * .6, -1, 1)[..., None]; c *= 1 + .10 * sch
fl = np.clip((wolke(1.35, 54) - 1.25) * 2.2, 0, 1)[..., None] * np.clip(nn[..., 2:] * 1.6 - .5, 0, 1); c = c * (1 - .45 * fl) + np.array([.66, .66, .58]) * .45 * fl   # Flechten
c *= ao[..., None] * (1 - .55 * gf(riss, .7))[..., None]; c /= c.mean(); c *= .5
O = sys.argv[1] if len(sys.argv) > 1 else 'modelle/'
Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(O + 'land_fels_f.webp', quality=84, method=6)
Image.fromarray((np.clip(np.stack([nn[..., 0] * .5 + .5, nn[..., 1] * .5 + .5, norm(np.clip(H, -2.5, 2.5))], -1), 0, 1) * 255).astype(np.uint8)).save(O + 'land_fels_n.webp', quality=88, method=6)
