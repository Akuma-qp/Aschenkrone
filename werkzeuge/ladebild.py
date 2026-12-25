# Zerlegt das Titelbild (bilder/intro_menu.webp) in die Ebenen des Ladebildschirms:
#   laden_grund.webp  Landschaft ohne Drachen und Held (dahinter ergänzt)
#   laden_drache.webp nur der Drache, laden_vorn.webp nur Held, Büsche und Felsen
#   laden_licht.webp  nur die leuchtenden Fenster (flackern im Spiel)
# Aufruf: python3 werkzeuge/ladebild.py QUELLORDNER ZIELORDNER   (braucht numpy, Pillow, scipy)
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
q, z = sys.argv[1], sys.argv[2]
B = np.asarray(Image.open(q + '/intro_menu.webp').convert('RGB')).astype(np.float32)
H, W = B.shape[:2]
T = np.asarray(Image.open(q + '/intro_menu_t.webp').convert('L').resize((W, H), Image.BICUBIC)).astype(np.float32) / 255

def saat(m, x, y):                      # zusammenhängendes Stück, das den Punkt enthält
    l, _ = nd.label(m); return l == l[y, x]
def fuellen(I, M):                      # Loch glatt aus der Umgebung ergänzen, grob nach fein
    A = I.copy(); i = nd.distance_transform_edt(M, return_distances=False, return_indices=True); A[M] = I[i[0], i[1]][M]
    for s in (60, 30, 15, 8, 4):
        for _ in range(6):
            G = np.stack([nd.gaussian_filter(A[..., k], s) for k in range(3)], -1); A[M] = G[M]
    return A
hell = B.mean(-1)
# Drache: dunkler als der Himmel ringsum, nur in seinem Ausschnitt
bx = np.zeros((H, W), bool); bx[96:304, 150:545] = True
himmel = nd.percentile_filter(hell[::4, ::4], 80, size=45); himmel = np.asarray(Image.fromarray(himmel).resize((W, H), Image.BICUBIC))
yy, xx = np.mgrid[:H, :W]; bx &= ~((xx > 505) & (yy < 236 + (xx - 505) * 1.0)) & (xx < 536)      # rechts beginnt der Berg
d = saat(bx & (hell < himmel * np.where(xx > 515, .6, .72)), 380, 200); d = nd.binary_closing(nd.binary_opening(d, iterations=1) | (d & (xx < 505)), iterations=2) & bx
# Vordergrund: Held und Felsen, Umriss aus Tiefe und Dunkelheit
nah = nd.binary_dilation(T > .55, iterations=6)
R_ = nd.gaussian_filter(B, (1.5, 1.5, 0)); dunst = (R_[..., 0] > 58) & (R_[..., 0] - R_[..., 2] > 20) & (R_[..., 0] - R_[..., 1] > 14)
v = nah & ~dunst; v = nd.binary_fill_holes(nd.binary_closing(v, iterations=3)); l, n = nd.label(v)
v = np.isin(l, 1 + np.flatnonzero(nd.sum(v, l, range(1, n + 1)) > 1500))
def ebene(m, name, box, weich=.8, q_=82):
    a = np.clip(nd.gaussian_filter(m.astype(np.float32), weich) * 1.5 - .3, 0, 1)
    C = B.copy(); inn = nd.binary_erosion(m, iterations=2); i = nd.distance_transform_edt(~inn, return_distances=False, return_indices=True); C[~inn] = B[i[0], i[1]][~inn]  # kein heller Saum
    o = np.dstack([C, a * 255]).round().astype(np.uint8); x0, y0, x1, y1 = box
    Image.fromarray(o, 'RGBA').crop(box).save(f'{z}/{name}.webp', quality=q_, method=6); print(name, box)
def rahmen(m, p=6):
    y, x = np.where(m); return (max(0, x.min() - p), max(0, y.min() - p), min(W, x.max() + p), min(H, y.max() + p))
ebene(d, 'laden_drache', rahmen(d)); r = rahmen(v); ebene(v, 'laden_vorn', (0, r[1], r[2], H))
# Hinter Drache und Held die Landschaft ergänzen, sonst scheint beim Bewegen das Original durch. Unten am Fels bleibt sie stehen
m = nd.binary_dilation(d, iterations=7) | (nd.binary_dilation(v, iterations=9) & (np.mgrid[:H, :W][0] < 838)); e = fuellen(B, m); k = nd.gaussian_filter(m.astype(np.float32), 2)[..., None]
G = B * (1 - k) + e * k
G[m] += np.random.default_rng(1).normal(0, 1.2, (int(m.sum()), 1))
Image.fromarray(G.clip(0, 255).astype(np.uint8)).save(z + '/laden_grund.webp', quality=80, method=6)
# Fenster: hell und warm
w = np.clip((B[..., 0] - 175) / 60, 0, 1) * np.clip((B[..., 0] - B[..., 2] - 70) / 50, 0, 1); w *= np.clip((hell - nd.uniform_filter(hell, 61) - 35) / 25, 0, 1); w[:int(H * .17)] = 0; w[:, :int(W * .27)] = 0
g = nd.gaussian_filter(w, 5) * 1.6 + nd.gaussian_filter(w, 14) * 1.8 + w * .4
L = (np.clip(g, 0, 1)[..., None] * np.array([255, 170, 80])).astype(np.uint8)
Image.fromarray(L).resize((W // 2, H // 2), Image.LANCZOS).save(z + '/laden_licht.webp', quality=60, method=6)
