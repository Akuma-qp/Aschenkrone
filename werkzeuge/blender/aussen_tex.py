# Oberflächen für Höhlen, Zelte, Felder, Ruinen und Schreine: Atlas 2048x2048 aus 16 Feldern, gleiche Machart wie bau_tex.py, alles berechnet.
# Aufruf: python aussen_tex.py <ordner> [feld ...]; danach python aussen_tex.py <ordner> pack <modelle>  -> aussen_f.webp und aussen_n.webp
import sys, os, math, numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw
import bau_tex as B
from bau_tex import N, S, xx, yy, noise, fbm, ss, mix, grau, voronoi, holz, quader
FELD = dict(fels=0, sand=1, hiero=2, leinwand=3, rinde=4, hirn=5, kohl=6, blatt=7, aehre=8, erde=9, eis=10, misc=11, quader=12, bruch=13, balken=14, bretter=15)


def fels():
    """gebrochener Fels: schräge Schichten, Risse, feines Korn; neutral grau, wird eingefärbt"""
    w = fbm(.30, 401) * .035
    lage = (yy + w + .10 * np.sin(xx * 2 * math.pi)) * 7
    k = np.floor(lage).astype(int) % 7
    f = lage - np.floor(lage)
    r = np.random.default_rng(4)
    h = fbm(.24, 402) * 5 + (f * r.uniform(1, 6, 7)[k]) + fbm(.05, 403) * 1.9 + noise(.006, seed=404) * .7
    P = B.lloyd(16, 6, 1.0, 3)
    i, e = voronoi(P, .035, 405)
    kl = ss(.014, .0, e) * ss(-.5, .8, fbm(.16, 406))
    fein = ss(.05, .0, np.abs(fbm(.12, 407, 3))) * ss(.1, 1.1, fbm(.2, 408))
    h = h - kl * 9 - fein * 3 + r.normal(0, 2.0, 16)[i]
    c = .60 + .040 * fbm(.10, 409) + .03 * fbm(.02, 410) + r.normal(0, .025, 16)[i] - .22 * kl - .08 * fein
    c = grau(c) * [1.0, .985, .955]
    fl = ss(1.0, 1.9, fbm(.06, 411)) * .5
    return mix(c, [.70, .70, .62], fl), h


def sand():
    return quader(4, 2, .007, .016, 431, [(.80, .72, .56), (.76, .67, .51), (.83, .76, .61), (.74, .66, .52)], 7)


def zeichen(d, k, x, y, s):
    """einfache Bildzeichen; s = Größe in Pixel"""
    L = max(3, int(s * .085))
    e = lambda a, b, c, e_, **q: d.ellipse([x + a * s, y + b * s, x + c * s, y + e_ * s], **q)
    l = lambda *p, w=L: d.line([(x + a * s, y + b * s) for a, b in p], fill=255, width=w, joint='curve')
    v = lambda *p: d.polygon([(x + a * s, y + b * s) for a, b in p], fill=255)
    if k == 0:                                                                 # Auge
        d.arc([x + .05 * s, y + .22 * s, x + .95 * s, y + .82 * s], 190, 350, fill=255, width=L); d.arc([x + .05 * s, y + .12 * s, x + .95 * s, y + .70 * s], 10, 170, fill=255, width=L); e(.38, .30, .62, .56, fill=255); l((.45, .66), (.40, .95)); l((.55, .66), (.75, .92), (.88, .84))
    elif k == 1:                                                               # Henkelkreuz
        e(.32, .02, .68, .46, outline=255, width=L); l((.5, .44), (.5, .98), w=int(L * 1.5)); l((.18, .54), (.82, .54), w=int(L * 1.5))
    elif k == 2:                                                               # Wellen
        for q in (.25, .5, .75):
            l(*[(i / 8, q + (.07 if i % 2 else -.07)) for i in range(9)])
    elif k == 3:                                                               # Vogel
        v((.10, .30), (.30, .18), (.42, .28), (.70, .52), (.98, .80), (.62, .74), (.40, .70), (.26, .48)); e(.18, .08, .42, .32, fill=255); l((.48, .70), (.46, .96), (.60, .96)); l((.58, .72), (.60, .92))
    elif k == 4:                                                               # Sonne
        e(.2, .2, .8, .8, outline=255, width=L); e(.42, .42, .58, .58, fill=255)
    elif k == 5:                                                               # Schilfblatt
        v((.40, .98), (.46, .98), (.50, .55), (.72, .30), (.60, .04), (.36, .22), (.34, .52))
    elif k == 6:                                                               # Käfer
        e(.24, .30, .76, .88, fill=255); e(.34, .12, .66, .38, fill=255)
        for a in (.4, .58, .76):
            l((.26, a), (.04, a - .10)); l((.74, a), (.96, a - .10))
    elif k == 7:                                                               # Schlange
        l((.06, .80), (.26, .62), (.46, .80), (.66, .62), (.76, .30), (.92, .26))
    elif k == 8:                                                               # Haus
        l((.14, .9), (.14, .16), (.86, .16), (.86, .9), (.62, .9), w=int(L * 1.3))
    else:                                                                      # schreitende Figur
        e(.38, .02, .60, .24, fill=255); v((.30, .28), (.70, .28), (.60, .64), (.40, .64)); l((.44, .62), (.24, .98), (.36, .98)); l((.56, .62), (.72, .98), (.84, .98)); l((.68, .32), (.94, .52)); l((.32, .32), (.12, .56))


def hiero():
    """Sandstein mit eingemeißelten Bildzeichen in Spalten"""
    q = Image.new('L', (N, N))
    d = ImageDraw.Draw(q)
    r = np.random.default_rng(12)
    sp, ze = 5, 6
    for i in range(sp):
        d.line([(i * N / sp, 0), (i * N / sp, N)], fill=200, width=9)
        for j in range(ze):
            s = N / sp * .66
            zeichen(d, int(r.integers(0, 10)), (i + .5) * N / sp - s / 2, (j + .5) * N / ze - s / 2, s)
    m = ndi.gaussian_filter(np.asarray(q, float) / 255, 2.2, mode='wrap')
    ab = ss(1.0, 1.9, fbm(.09, 441))                                           # verwitterte Stellen
    m = m * (1 - ab)
    n1, n2 = fbm(.10, 442), fbm(.018, 443)
    c = grau(.78 + .03 * n1 + .028 * n2) * [1.0, .90, .70]
    c = c * (1 - .42 * m)[..., None]
    return c, n1 * 1.6 + n2 * 1.0 - m * 9 - ab * 4


def leinwand():
    """grober Zeltstoff: Webung, senkrechte Bahnen mit Naht, Falten, Flicken, unten schmutzig (v unten)"""
    f = 90
    web = np.sin(xx * f * 2 * math.pi) * .5 + np.sin(yy * f * 2 * math.pi) * .5
    falte = noise(.05, .55, 451) * 1.8 + noise(.14, .9, 452) * 3.0
    b = np.abs((xx * 3) % 1 - .5)
    naht = ss(.030, .018, .5 - b) * 1.0
    stich = naht * (np.sin(yy * 2 * math.pi * 44) > 0)
    c = .76 + .022 * web + .030 * fbm(.16, 453) + .02 * falte - .12 * naht + .13 * stich
    c = grau(c) * [1.0, .955, .86]
    h = web * .8 + falte * 1.6 + naht * 3 + stich * 2
    for x, y, w_, hh, t in ((.20, .52, .10, .12, .90), (.72, .30, .085, .075, .82)):  # Flicken
        dx, dy = np.abs(xx - x), np.abs(yy - y)
        m = ss(.004, 0, np.maximum(dx - w_, dy - hh))
        ra = ss(.010, .004, np.abs(np.maximum(dx - w_ + .012, dy - hh + .012))) * m * (np.sin((xx + yy) * 2 * math.pi * 48) > 0)
        c = mix(c, c * t, m); c = mix(c, [.30, .24, .18], ra); h += m * 4 + ra * 2
    sch = ss(.55, 1.05, yy + .10 * fbm(.10, 455)) * .55
    fl = ss(1.2, 2.1, fbm(.11, 456)) * .30
    return mix(mix(c, [.42, .34, .24], sch), [.50, .42, .32], fl), h


def rinde():
    v = noise(.030, .30, 461) + .6 * noise(.012, .16, 462)
    gr = np.abs(fbm(.055, 463, 3, 5.0))
    fu = ss(.55, .0, gr)
    q = ss(.45, .0, np.abs(fbm(.05, 464, 2, .8))) * ss(.0, 1, fbm(.1, 465)) * .5
    h = (1 - fu) * 11 + v * 2 + fbm(.02, 466) * 1.6 - q * 4
    c = .50 + .06 * v + .05 * fbm(.02, 467) - .25 * fu - .08 * q
    return grau(c) * [1.02, .92, .80], h


def hirn():
    """Schnittfläche: Jahresringe um die Mitte, Trockenrisse, Rindenrand"""
    x, y = xx - .5, yy - .5
    r = np.hypot(x * 1.04, y) + .012 * noise(.22, seed=471)
    an = np.arctan2(y, x)
    ring = np.sin(r * 2 * math.pi * 30 + 1.6 * noise(.3, seed=472)) * .5 + .3 * np.sin(r * 2 * math.pi * 11)
    ri = np.zeros((N, N))
    for a, w, l in ((.4, .03, .42), (2.3, .022, .36), (3.9, .026, .44), (5.3, .018, .30)):
        d = np.abs((an - a - .15 * noise(.1, seed=473) * r + math.pi) % (2 * math.pi) - math.pi)
        ri = np.maximum(ri, ss(w * 1.3, w * .5, d) * ss(l, l - .1, r))
    c = .64 + .055 * ring + .02 * fbm(.02, 474) - .32 * ri - .10 * ss(.25, .0, r)
    c = grau(c) * [1.05, .90, .68]
    rd = ss(.455, .470, r)
    saege = np.sin((x * .8 + y * .6) * 2 * math.pi * 60) * .5
    return mix(c, [.30, .23, .17], rd), ring * 1.5 + saege * .8 - ri * 9 + rd * 4


def adern(U, V, n, dick):
    """Seitenadern eines Blatts, U 0..1 quer, V 0 = Stiel .. 1 = Spitze"""
    a = np.abs(U - .5) * 2
    t = (V * n - a * 1.5 * n / 7) % 1
    s = ss(dick * 1.4, dick * .4, np.minimum(t, 1 - t)) * (1 - .5 * a)
    return np.maximum(s, ss(.050, .022, a * (.45 + .9 * V)))


def kohl():
    """großes, blasiges Kohlblatt; v oben = Spitze"""
    V = 1 - yy
    ad = adern(xx, V, 6, .10)
    i, e = voronoi(B.lloyd(60, 9, 1, 3), .02, 481)
    bl = np.sqrt(np.clip(e / .05, 0, 1))
    c = mix((.30, .45, .20), (.50, .66, .34), np.clip(.45 + .22 * fbm(.12, 482) + .35 * V, 0, 1)) * (.80 + .20 * bl)[..., None]
    c = mix(c, [.74, .82, .60], ad * .8)
    return c, bl * 5 + ad * 6 + fbm(.06, 483)


def blatt():
    """schlankes Blatt, neutral grüngrau, wird eingefärbt; v oben = Spitze"""
    V = 1 - yy
    ad = adern(xx, V, 9, .09)
    c = grau(.62 + .05 * fbm(.08, 491) + .10 * V + .02 * noise(.01, seed=492)) * [.94, 1.0, .82]
    c = mix(c, [.80, .86, .66], ad * .55)
    return c, ad * -4 + fbm(.03, 493) * 1.2


def aehre():
    """linke Hälfte Getreideähre (Körner im Zopf), rechte Hälfte Halm"""
    U, V = (xx * 2) % 1, yy
    n = 9
    c, h = grau(np.full((N, N), .40)) * [1, .86, .55], np.zeros((N, N))
    for sp in range(4):
        cx = (sp + .5) / 4
        t = V * n - (sp % 2) * .5
        f, k = t - np.floor(t) - .5, np.floor(t)
        d = np.hypot((U - cx) * 4 * .95, f * 1.05 + .25 * np.abs(U - cx) * 4) * 2
        z = np.sqrt(np.clip(1 - d ** 2, 0, 1))
        m = z > .02
        c = np.where(m[..., None], (.50 + .28 * z)[..., None] * [1, .88, .58] * (1 + .05 * np.sin(k * 7 + sp * 3))[..., None], c)
        h = np.where(m, z * 12, h)
    a = noise(.004, .3, 501) * .6 + noise(.012, .5, 502) * .5
    st = grau(.66 + .06 * a) * [1.0, .94, .66]
    g = xx >= .5
    return np.where(g[..., None], st, c), np.where(g, a * 2, h)


def erde():
    i, e = voronoi(B.lloyd(70, 13, 1, 1), .03, 511)
    r = np.random.default_rng(5)
    kl = np.sqrt(np.clip(e / .045, 0, 1))
    h = kl * r.uniform(2, 9, 70)[i] + fbm(.05, 512) * 2 + noise(.006, seed=513) * 1.2
    c = grau(.36 + .035 * fbm(.06, 514) + .03 * noise(.008, seed=515) + .06 * kl) * [1.05, .84, .64]
    st = ss(1.9, 2.4, noise(.012, seed=516))
    return mix(c, [.58, .54, .48], st * .8), h + st * 5


def eis():
    a = np.abs(fbm(.16, 521, 3))
    sp = ss(.045, .0, a)
    v = noise(.05, .5, 522)
    c = mix((.62, .78, .88), (.86, .93, .97), np.clip(.5 + .28 * fbm(.2, 523) + .1 * v, 0, 1))
    return mix(c, [.97, .99, 1.0], sp * .7), v * 3 + sp * 2 + fbm(.08, 524) * 2


NEU = dict(fels=fels, sand=sand, hiero=hiero, leinwand=leinwand, rinde=rinde, hirn=hirn, kohl=kohl, blatt=blatt, aehre=aehre, erde=erde, eis=eis,
           **{k: B.BAU[k] for k in ('misc', 'quader', 'bruch', 'balken', 'bretter')})
if __name__ == '__main__':
    d = sys.argv[1]
    os.makedirs(d, exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[2] == 'pack':
        C, Nn = np.zeros((4 * S, 4 * S, 3), np.uint8), np.zeros((4 * S, 4 * S, 3), np.uint8)
        for k, i in FELD.items():
            z = np.load(os.path.join(d, k + '.npz'))
            C[i // 4 * S:i // 4 * S + S, i % 4 * S:i % 4 * S + S], Nn[i // 4 * S:i // 4 * S + S, i % 4 * S:i % 4 * S + S] = z['c'], z['n']
        for a, n, q in ((C, 'aussen_f', 82), (Nn, 'aussen_n', 78)):
            Image.fromarray(a).save(os.path.join(sys.argv[3], n + '.webp'), quality=q, method=5)
    else:
        B.BAU.update(NEU)
        B.AO.update(leinwand=.5, kohl=.5, blatt=.4, eis=.5, hirn=.7)
        for k in sys.argv[2:] or list(NEU):
            B.feld(k, d)
