# Feste Einrichtung der Häuser (Tische, Regale, Betten, Handwerk, Wandschmuck), benutzt die Bausteine der Möbelmodelle.
# Maß: ein Feld = 2,5 Einheiten, Ursprung = Feldmitte am Boden, +Z zeigt nach vorn. moebel3d.py verkleinert beim Packen auf Spielgröße.
# c1_/c2_-Stoffe werden im Spiel eingefärbt (r3d.js, hausrat), alles andere behält seine Farbe.
import moebel as M
from moebel import *

H = {}


def show(ob):
    M.show(ob)                                    # nicht die Dreiviertelansicht der Icons


def modell(f):
    H['h_' + f.__name__] = f
    return f


def reihe(name, fn):
    """Bauteile, die nebeneinander stehen: m = Mitte, l/r = Enden, e = einzeln"""
    for k, l, r in (('m', 0, 0), ('l', 1, 0), ('r', 0, 1), ('e', 1, 1)):
        H[f'h_{name}_{k}'] = lambda l=l, r=r: fn(l, r)


hw = lambda along=1, k=1.0: wood('holz%d' % along, (.95 * k, .78 * k, .60 * k), along)
dw = lambda along=1: wood('dunkel%d' % along, (.55, .42, .32), along)
rost = lambda: tri('ruß', (.05, .05, .055), .6, 1.9, rough=.5, metal=.6)
stein = lambda n='stein', k=1.0: tri(n, (.30 * k, .285 * k, .26 * k), .55, 1.45, scale=4, rough=.9, bump=.6, bscale=14)
CLR = [(.45, .04, .03), (.06, .16, .38), (.08, .28, .10), (.50, .30, .05), (.25, .08, .30)]


def an(o, p, rot=None):
    o.location = p
    if rot:
        o.rotation_euler = rot
    return o


def krug(p, k=1.0):
    m, s = wood('krug', (1.1, .8, .5)), iron()
    return [an(lathe('k', [(.001, 0), (.15 * k, 0), (.13 * k, .30 * k), (.11 * k, .30 * k), (.10 * k, .06), (.001, .05)], m), p), ring('g', .09 * k, .022 * k, m, (p[0] + .18 * k, p[1] + .16 * k, p[2])),
            an(lathe('s', [(.001, .27 * k), (.12 * k, .27 * k), (.13 * k, .33 * k), (.06, .37 * k), (.001, .38 * k)], tri('schaum', (.85, .80, .66), rough=1)), p)] + [an(lathe('r', [(.150 * k, y), (.158 * k, y + .02), (.150 * k, y + .04)], s), p) for y in (.05, .22)]


def teller(p, zinn=False):
    m = steel('zinn') if zinn else tri('teller', (.62, .56, .45), rough=.4)
    return [an(lathe('t', [(.001, .02), (.20, .02), (.33, .06), (.34, .08), (.20, .045), (.001, .045)], m), p)]


def brot(p, r=.2, k=1.0, a=0):
    m = tri('kruste', (.42 * k, .20 * k, .06 * k), .6, 1.5, scale=5, rough=.8, bump=.5)
    s = tri('mehl', (.75, .58, .36), rough=1)
    return [N.egg(p, (r * 1.5, r * .75, r), m, (0, a, 0))] + [N.egg((p[0] + x * r, p[1] + r * .62, p[2]), (r * .10, r * .10, r * .55), s, (0, a + .5, 0)) for x in (-.7, 0, .7)]


def flasche(p, c, h=.42, r=.11):
    g = tri('glas%d' % int(c[0] * 100 + c[1] * 1000), c, .8, 1.3, rough=.1, Coat_Weight=1)
    return [an(lathe('f', [(.001, 0), (r, 0), (r * 1.05, h * .45), (r * .4, h * .66), (r * .36, h * .9), (r * .5, h * .92), (.001, h * .93)], g), p), an(lathe('k', [(.001, h * .92), (r * .34, h * .92), (r * .30, h * 1.05), (.001, h * 1.05)], tri('kork', (.45, .28, .14))), p)]


def kerze(p, h=.4):
    return [an(lathe('k', [(.001, 0), (.10, 0), (.12, .03), (.06, .05), (.06, h), (.001, h)], tri('wachs', (.85, .76, .55), rough=.5)), p)] + flame((p[0], p[1] + h, p[2]), .2, .05, 1, 0)


# ---------------------------------------------------------------- Tische, Bänke, Theken
def tisch(l, r):
    x0, x1 = (-1.13 if l else -1.26), (1.13 if r else 1.26)
    c, w = (x0 + x1) / 2, x1 - x0
    ob = [box('p', (c, 1.42, (i - 1) * .64), (w, .13, .63), hw(0), .025) for i in range(3)] + [box('z', (c, 1.27, z), (w, .16, .07), dw(0), .01) for z in (-.78, .78)]
    for on, x in ((l, -.98), (r, .98)):
        if on:
            ob += [tleg(x, z, 1.34, dw(), .10) for z in (-.74, .74)] + [box('q', (x, .36, 0), (.09, .10, 1.4), dw(2), .01)]
    show(ob)


def theke(l, r):
    x0, x1 = (-1.18 if l else -1.26), (1.18 if r else 1.26)
    c, w = (x0 + x1) / 2, x1 - x0
    ob = [box('k', (c, 1.17, 0), (w, 2.2, 1.45), hw(), .02), box('pl', (c, 2.38, 0), (w + .02, .14, 1.86), hw(0, 1.15), .04), box('so', (c, .11, .04), (w, .22, 1.56), dw(0), .02), box('g', (c, 2.22, .04), (w, .12, 1.60), dw(0), .02)]
    ob += [box('r', (c + x * w * .33, 1.2, .745), (.13, 1.85, .07), dw(), .015) for x in (-1.36, 0, 1.36)] + [box('f', (c + x * w * .335 / 2 * 1.36, 1.2, .73), (.60, 1.35, .05), hw(1, .85), .03) for x in (-1, 1)]
    show(ob)


def werkbank(l, r):
    x0, x1 = (-1.22 if l else -1.26), (1.22 if r else 1.26)
    c, w = (x0 + x1) / 2, x1 - x0
    ob = [box('p', (c, 2.0, (i - 1) * .52), (w, .22, .51), hw(0, 1.2), .03) for i in range(3)] + [box('b', (x * 1.03, .95, z * .60), (.22, 1.9, .22), dw(), .02) for x in (-1, 1) for z in (-1, 1)] + [box('ab', (c, .62, 0), (w - .1, .08, 1.3), hw(0, .9), .01), box('q', (c, 1.72, .60), (w - .2, .24, .10), dw(0), .01)]
    st, g = steel('st'), wood('griff', (1.2, .8, .5))
    ob += [box('hobel', (.35, 2.22, -.25), (.75, .20, .22), g, .03, (0, .3, 0)), box('ei', (.35, 2.36, -.25), (.10, .18, .16), iron(), .01, (0, .3, .4)), box('saege', (-.45, 2.13, .22), (.95, .02, .28), st, .01, (0, -.25, 0)), box('sg', (-1.0, 2.15, .08), (.24, .07, .22), g, .02, (0, -.25, 0)),
           box('hk', (.65, 2.18, .42), (.16, .14, .34), iron(), .02), tube('hs', [(.65, 2.18, .42), (.05, 2.15, .50)], .035, g)]
    if l:
        ob += [box('schraub', (-.75, 1.98, .92), (.55, .26, .16), dw(0), .03), tube('sp', [(-.75, 1.95, .95), (-.75, 1.95, 1.22)], .05, iron()), tube('kn', [(-1.0, 1.95, 1.2), (-.5, 1.95, 1.2)], .025, g)]
    q, sp = rnd(3), wood('span', (1.8, 1.6, 1.3))
    ob += [ring('span', .05, .015, sp, (q.uniform(-.9, .9), .02, q.uniform(-.2, 1.1)), arc=.8, n=8) for i in range(9)]
    show(ob)


for n_, f_ in (('tisch', tisch), ('theke', theke), ('werkbank', werkbank)):
    reihe(n_, f_)


@modell
def kirchbank():
    ob = [box('s', (0, 1.05, .05), (2.5, .12, 1.0), hw(0), .02), box('l', (0, 1.85, -.50), (2.5, .85, .10), hw(0), .02, (-.10, 0, 0)), box('k', (0, 2.32, -.55), (2.5, .12, .20), dw(0), .03)]
    ob += [box('w', (x * 1.12, .95, -.05), (.12, 1.9, 1.05), dw(), .04) for x in (-1, 1)]
    show(ob)


@modell
def pult():
    ob = [box('pl', (0, 1.83, -.12), (2.35, .12, 1.5), hw(0), .03), box('auf', (0, 2.2, -.76), (2.35, .62, .22), dw(0), .03), pil((.25, 1.90, .0), (1.2, .03, .85), leather('auflage', (.05, .13, .07)), 9, wob=0)]
    for s in (-1, 1):
        ob += [box('k', (s * .86, .95, -.12), (.58, 1.7, 1.3), hw(), .03)] + [o for y in (1.5, 1.0, .5) for o in (box('sch', (s * .86, y, .55), (.46, .42, .05), dw(0), .02), N.egg((s * .86, y, .60), (.05, .05, .05), BRASS()))]
    p = PAPER()
    ob += [box('bl', (.25, 1.93, .05), (.55, .012, .65), p, 0, (0, .2, 0)), box('bl', (.42, 1.925, -.05), (.55, .012, .65), p, 0, (0, -.2, 0))] + [box('z', (.25 + .02 * i, 1.94, -.15 + i * .1), (.36, .006, .02), INK(), 0, (0, .2, 0)) for i in range(5)]
    ob += bookrow(-1.1, -.35, 1.90, -.38, .50, 8) + kerze((.95, 1.90, -.35), .35) + [an(lathe('t', [(.001, 0), (.10, 0), (.11, .10), (.05, .15), (.001, .15)], tri('glas', (.02, .03, .07), rough=.06, Coat_Weight=1)), (.80, 1.90, .10))]
    f, k = K.feather((.80, 2.0, .10), .75, .9, linen(), .08, .3)
    show(ob + [f, k])


# ---------------------------------------------------------------- Betten
# Größe steht in MASS in moebel3d.py
H['h_bett'] = lambda: M.bed(.62)
H['h_dbett'] = lambda: M.bed(1.05)
H['h_himmel'] = lambda: M.bed(.62, True)


@modell
def stockbett():
    ob = [box('p', (x * 1.10, 2.15, z * 2.35), (.18, 4.3, .18), dw(), .02) for x in (-1, 1) for z in (-1, 1)]
    for y in (.75, 3.0):
        ob += [box('s', (x * 1.10, y, 0), (.10, .28, 4.6), hw(2), .02) for x in (-1, 1)] + [box('e', (0, y + .05, z * 2.35), (2.1, .38, .10), hw(0), .02) for z in (-1, 1)]
        ob += [pil((0, y + .18, 0), (2.02, .34, 4.5), linen(), 7), pil((0, y + .30, .55), (2.10, .26, 3.4), cl(1), 8), pil((0, y + .42, -1.75), (1.4, .28, .75), linen(), 2.8)]
    ob += [tube('l', [(1.24, 0, z), (1.24, 4.2, z)], .05, dw()) for z in (1.35, 1.95)] + [tube('sp', [(1.24, y, 1.35), (1.24, y, 1.95)], .04, hw()) for y in np.arange(.5, 4, .55)]
    show(ob)


@modell
def krankenbett():
    m = tri('lack', (.50, .50, .46), rough=.4)
    ob = [tube('b', [(x * 1.0, 0, z * 2.3), (x * 1.0, 1.75 if z < 0 else 1.35, z * 2.3)], .055, m) for x in (-1, 1) for z in (-1, 1)]
    for z, h in ((-2.3, 1.75), (2.3, 1.35)):
        ob += [tube('q', [(-1.0, h, z), (1.0, h, z)], .055, m), tube('q', [(-1.0, .8, z), (1.0, .8, z)], .04, m)] + [tube('st', [(x, .8, z), (x, h, z)], .025, m) for x in (-.6, -.2, .2, .6)]
    ob += [box('r', (x * 1.0, .85, 0), (.08, .14, 4.6), m, 0) for x in (-1, 1)] + [pil((0, 1.05, 0), (1.95, .36, 4.45), linen(), 7), pil((0, 1.17, .65), (2.05, .26, 3.1), tri('tuch', (.70, .72, .70), .85, 1.1, rough=.95), 8), pil((0, 1.30, -1.75), (1.35, .28, .72), linen(), 2.8), pil((0, 1.24, .1), (2.08, .20, .35), cl(1), 8)]
    show(ob)


# ---------------------------------------------------------------- Regale
def regal(art):
    m, mx = dw(), hw(0)
    ob = [box('s', (x * 1.10, 1.9, -.78), (.12, 3.8, .85), m, .02) for x in (-1, 1)] + [box('d', (0, 3.82, -.78), (2.42, .12, .95), mx, .03), box('rw', (0, 1.9, -1.16), (2.2, 3.7, .05), m, 0)]
    Y = (.25, 1.42, 2.60)
    ob += [box('b', (0, y, -.78), (2.12, .09, .82), mx, .01) for y in Y]
    q = rnd(len(art) * 7 + 3)
    for l, y0 in enumerate(Y):
        y = y0 + .045
        if art == 'buch':
            ob += bookrow(-1.0, .98 if l != 1 else .3, y, -.72, .82, 3 + l, .5)
            if l == 1:
                ob += [box('b', (.65, y + .08 + i * .13, -.72), (.55, .12, .42), leather('l%d' % i, CLR[i]), .02, (0, .3 * i - .2, 0)) for i in range(3)]
            continue
        for i in range(5):
            x = -.84 + i * .42
            if art == 'trank':
                ob += flasche((x, y, -.70), [(.30, .02, .02), (.03, .12, .35), (.04, .30, .08), (.45, .25, .03), (.22, .05, .30)][(i + l) % 5], q.uniform(.45, .72), .15)
            elif art == 'wein':
                ob += flasche((x, y, -.70), [(.03, .10, .03), (.10, .04, .01)][(i * 3 + l) % 2], .75, .14) if (i + l) % 4 else krug((x, y, -.70), 1.2)[:1]
            elif art == 'brot':
                ob += brot((x, y + .15, -.70), .17, .8 + .4 * q.random(), 1.2)
            elif art == 'waren':
                if i % 2:
                    ob += [box('ki', (x, y + .24, -.70), (.38, .46, .55), hw(0, 1.1), .02)]
                else:
                    ob += [an(lathe('to', [(.001, 0), (.14, 0), (.21, .22), (.17, .42), (.20, .48), (.14, .48), (.001, .40)], tri('to%d' % ((i + l) % 3), [(.42, .16, .065), (.12, .22, .30), (.45, .38, .26)][(i + l) % 3], rough=.5)), (x, y, -.70))]
            elif art == 'eisen':
                if i % 2 == 0:
                    ob += [box('ba', (x, y + .08 + k * .14, -.70), (.40, .13, .60), [steel('stahl'), iron(), tri('kupfer', (.42, .16, .06), rough=.35, metal=.8)][l], .03) for k in range(3 - i // 2)]
                elif l == 1:
                    ob += [an(o, (x, y + .25, -.6)) for o in (ring('ri', .20, .05, iron()),)]
            elif art == 'zeug' and l < 2 and i % 2 == 0:
                ob += [an(lathe('ei', [(.001, 0), (.18, 0), (.24, .42), (.21, .42), (.16, .05), (.001, .05)], hw()), (x, y, -.70)), ring('hb', .22, .018, iron(), (x, y + .42, -.70), arc=.5, start=0)]
    if art == 'zeug':
        g = hw()
        ob += [tube('gs', [(-.75, .1, -.18), (-.75, 3.9, -.32)], .045, g)] + [tube('z', [(-.75, 3.9, -.32), (-.75 + k * .14, 4.05, -.32), (-.75 + k * .15, 4.6, -.30)], .022, iron()) for k in (-1, 0, 1)]
        ob += [tube('rs', [(.0, .1, -.18), (.0, 3.9, -.32)], .045, g), box('rk', (0, 3.95, -.32), (.85, .09, .09), g, 0)] + [tube('rz', [(-.35 + k * .14, 3.95, -.30), (-.35 + k * .14, 3.72, -.20)], .02, g) for k in range(6)]
        ob += [tube('ss', [(.75, .1, -.18), (.75, 3.0, -.32)], .045, g), box('sb', (.75, 3.35, -.32), (.45, .62, .04), steel('st'), .02)]
    show(ob)


for a_ in ('buch', 'trank', 'wein', 'brot', 'waren', 'eisen', 'zeug'):
    H['h_regal_' + a_] = lambda a_=a_: regal(a_)


# ---------------------------------------------------------------- Feuer und Küche
@modell
def kamin():
    s, s2, ob, q = stein(), stein('sims', .8), [], rnd(4)
    for r in range(8):
        y = .18 + r * .36
        for i, x in enumerate((-1.0, -.62, 0, .62, 1.0)):
            if abs(x) < .7 and y < 1.75 and i in (1, 2, 3):
                continue
            w = .46 if abs(x) > .9 else .60
            ob.append(box('st', (x * (1 if r % 2 else .97), y, -.40), (w, .345, 1.6 + .06 * q.random()), s, .05, (0, 0, .012 * q.normal())))
    ob += [box('sims', (0, 3.02, -.28), (2.5, .18, 1.95), s2, .05), box('herd', (0, .06, .05), (2.45, .13, 2.3), s2, .04), box('loch', (0, .95, -1.1), (1.7, 1.8, .1), tri('russ', (.02, .014, .010), rough=1), 0)]
    ob += [box('ab', (x * .36, 3.32 + r * .42, -.62), (.70 if r % 2 else .72, .40, 1.05 - .08 * r), s, .05) for r in range(4) for x in (-1, 1)]
    lg = wood('scheit', (.7, .6, .5), 0)
    ob += [tube('sch', [(-.55, .25, z), (.55, .27 + z * .1, z + d)], .11, lg) for z, d in ((.0, .15), (.35, -.12))] + flame((0, .30, .15), 1.15, .42, .7, 4)
    ob += [an(lathe('to', [(.001, 0), (.14, 0), (.19, .15), (.13, .30), (.001, .30)], N.clay()), (-.85, 3.11, .1))] + kerze((.85, 3.11, .1), .35)
    show(ob)


@modell
def backofen():
    z = tri('ziegel', (.36, .15, .09), .6, 1.4, scale=4, rough=.9, bump=.5)
    ob = [box('so', (0, .72, -.20), (2.42, 1.44, 2.1), stein(), .06), N.ball('kuppel', lambda a, d: (d.x * 1.18, 1.40 + max(0, d.y) * 1.25, -.22 + d.z * 1.02), z)]
    ob += [box('zb', (.62 * math.cos(t), 1.50 + .62 * math.sin(t), .80), (.26, .22, .26), z, .03, (0, 0, t)) for t in np.linspace(.12, PI - .12, 8)]
    ob += [prism('loch', [(-.5, 1.44), (.5, 1.44)] + [(.5 * math.cos(t), 1.50 + .5 * math.sin(t)) for t in np.linspace(0, PI, 9)], .06, tri('russ', (.02, .014, .010), rough=1), 0)]
    ob[-1].location = (0, 0, .82)
    ob += flame((0, 1.46, .86), .38, .28, 2, 3) + [an(lathe('sch', [(.26, 0), (.24, 1.5), (.30, 1.55), (.30, 1.68), (.001, 1.68)], z), (.45, 2.4, -.75)), box('ab', (0, 1.46, 1.0), (1.5, .10, .42), stein('pl', .8), .03)]
    ob += [tube('st', [(-1.12, .05, 1.1), (-1.0, 3.1, .85)], .04, hw()), box('sb', (-.98, 3.35, .83), (.42, .55, .04), hw(1, 1.2), .02)] + brot((.55, 1.62, 1.0), .15, 1.1, .3) + brot((.95, 1.55, .92), .13, .9, 1)
    show(ob)


@modell
def kessel():
    m, ob, q = rost(), [], rnd(5)
    ob += [N.egg((.95 * math.cos(a), .14, .95 * math.sin(a)), (.26, .20, .22), stein(), (0, a, 0)) for a in np.linspace(0, TAU, 9, endpoint=False)]
    lg = wood('scheit', (.6, .5, .4), 0)
    ob += [tube('s', [(-.6 * math.cos(a), .12, -.6 * math.sin(a)), (.6 * math.cos(a), .2, .6 * math.sin(a))], .08, lg) for a in (.3, 1.4, 2.4)] + flame((0, .15, 0), .55, .40, 3, 4)
    ob += [an(lathe('k', [(.001, .0), (.40, .05), (.70, .32), (.76, .62), (.62, .92), (.68, .98), (.72, 1.02), (.60, 1.02), (.58, .90), (.001, .86)], m), (0, .55, 0)), an(lathe('br', [(.60, .0), (.001, .02)], tone('c1_brei', 1.1, scale=5, rough=.15)), (0, 1.43, 0))]
    ob += [N.egg((.22 * math.cos(a), 1.45, .25 * math.sin(a)), (.09, .06, .09), tone('c1_blase', 1.25)) for a in (0, 2, 4)]
    ob += [tube('d', [(1.05 * math.cos(a), 0, 1.05 * math.sin(a)), (0, 3.0, 0)], .05, m) for a in (.5, 2.6, 4.7)] + [tube('ke', [(0, 3.0, 0), (0, 2.1, 0)], .03, m), tube('bg', [(.68 * math.cos(t), 1.5 + .62 * math.sin(t), 0) for t in np.linspace(0, PI, 9)], .03, m), tube('loe', [(.2, 1.4, .1), (.75, 2.5, .4)], .04, hw())]
    show(ob)


# ---------------------------------------------------------------- Lager, Stall
@modell
def saecke():
    s, q, ob = tri('sack', (.42, .32, .19), .7, 1.25, scale=6, rough=1, bump=.8, bscale=50), rnd(2), []
    for x, y, z, r, k in ((-.52, 0, .32, 0, 1), (.50, 0, .38, .5, 1.05), (0, 0, -.48, .2, 1.1), (.02, .95, .02, .8, .82)):
        ob += [N.ball('sk', lambda a, d, k=k: (d.x * .56 * k * (1 + .06 * math.sin(a * 5)), (.55 + d.y * (.55 if d.y < 0 else .62)) * k, d.z * .50 * k * (1 + .06 * math.cos(a * 4))), s)]
        an(ob[-1], (x, y, z), (0, r, .06 * q.normal()))
        ob += [an(lathe('zi', [(.10 * k, 1.08 * k), (.09 * k, 1.18 * k), (.20 * k, 1.36 * k), (.001, 1.26 * k)], s), (x, y, z)), an(lathe('sn', [(.11 * k, 1.12 * k), (.13 * k, 1.15 * k), (.11 * k, 1.19 * k)], TWINE()), (x, y, z))]
    show(ob)


def ballen(p, rot, s, h, t, seed):
    ob, q, vs, fs = [box('ba', p, (2.2, 1.12, 1.35), s, .10, (0, rot, 0))], rnd(seed), [], []
    c, d = math.cos(rot), math.sin(rot)
    w = lambda x, y, z: Vector((p[0] + x * c + z * d, p[1] + y, p[2] - x * d + z * c))
    for i in range(150):
        f, a, b = i % 5, *q.uniform(-1, 1, 2)
        x, y, z, n = [(a * 1.1, b * .55, .68, (0, 0, 1)), (a * 1.1, .57, b * .66, (0, 1, 0)), (1.11, a * .55, b * .66, (1, 0, 0)), (-1.11, a * .55, b * .66, (-1, 0, 0)), (a * 1.1, .57, b * .66, (0, 1, 0))][f]
        o0, n = w(x, y, z), w(*n) - Vector(p)
        l = (Vector(q.normal(0, 1, 3)) * .7 + n * .5).normalized() * q.uniform(.14, .34)
        k = l.cross(n).normalized() * .02
        vs += [o0 - k, o0 + k, o0 + l]
        fs.append((len(vs) - 3, len(vs) - 2, len(vs) - 1))
    ob.append(obj('halme', vs, fs, h))
    return ob + [tube('sl', [tuple(w(x, y, z)) for y, z in ((.58, .69), (.58, -.69), (-.56, -.69), (-.56, .69), (.58, .69))], .03, t) for x in (-.6, .6)]


def heu(n):
    s = tri('stroh', (.46, .33, .12), .55, 1.5, scale=7, rough=1, bump=.9, bscale=30)
    h, t = tri('halm', (.60, .45, .18), .7, 1.4, rough=.9), TWINE()
    ob = ballen((0, .57, 0), 0, s, h, t, 1)
    if n > 1:
        ob += ballen((.05, 1.70, .02), PI / 2, s, h, t, 2)
    if n > 2:
        ob += ballen((0, 2.83, .0), .1, s, h, t, 3)
    show(ob)


H.update({'h_heu_%d' % i: (lambda i=i: heu(i)) for i in (1, 2, 3)})


def haufen(p, r, n, seed, m):
    """Loser Heuhaufen: Halme auf einer Kuppe"""
    q, vs, fs = rnd(seed), [], []
    for i in range(n):
        d = Vector(q.normal(0, 1, 3)).normalized()
        d.y = abs(d.y)
        o = Vector((p[0] + d.x * r[0], p[1] + d.y * r[1], p[2] + d.z * r[2]))
        l = (Vector(q.normal(0, 1, 3)) + d * .5).normalized() * q.uniform(.2, .45)
        k = l.cross(d + Vector((.01, 0, 0))).normalized() * .022
        vs += [o - k, o + k, o + l]
        fs.append((len(vs) - 3, len(vs) - 2, len(vs) - 1))
    return [obj('halme', vs, fs, m), N.egg(p, r, tri('heukern', (.36, .26, .09), .6, 1.4, scale=8, rough=1))]


@modell
def raufe():
    ob, h = [], tri('halm', (.60, .45, .18), .7, 1.4, rough=.9)
    ob += [box('o', (0, 2.65, -.95), (2.3, .14, .14), dw(0), .02), box('u', (0, 1.5, -.62), (2.3, .14, .14), dw(0), .02)] + [tube('s', [(-1.0 + i * .4, 1.5, -.62), (-1.0 + i * .4, 2.65, -.88)], .045, hw()) for i in range(6)]
    show(ob + haufen((0, 2.05, -.85), (1.0, .62, .28), 160, 2, h) + haufen((0, 0, -.2), (.9, .28, .7), 120, 3, h))


@modell
def trog():
    ob = [box('b', (0, .62, -.30), (2.25, .12, 1.35), hw(0), .02)]
    ob += [box('w', (0, 1.02, -.30 + s * .68), (2.4, .78, .12), hw(0), .03, (s * .12, 0, 0)) for s in (-1, 1)] + [box('e', (s * 1.10, 1.02, -.30), (.12, .78, 1.3), hw(2), .03) for s in (-1, 1)] + [box('f', (s * .92, .30, -.30), (.24, .60, 1.25), dw(), .03) for s in (-1, 1)]
    ob += [box('wa', (0, 1.28, -.30), (2.1, .03, 1.25), water((.015, .035, .042)), 0)] + [box('ei', (s * .55, 1.02, .42), (.10, .82, .04), iron(), 0, (.12, 0, 0)) for s in (-1, 1)]
    show(ob)


def boxwand(ende):
    ob = [box('br', (0, .42 + i * .64, 0), (.18, .62, 2.5), hw(2), .02) for i in range(4)] + [box('h', (0, 2.82, 0), (.36, .16, 2.52), dw(2), .03), box('o', (0, 4.45, 0), (.12, .12, 2.5), iron(), 0)] + [tube('g', [(0, 2.9, -1.07 + i * .36), (0, 4.42, -1.07 + i * .36)], .035, iron()) for i in range(7)]
    if ende:
        ob += [box('pf', (0, 2.3, 1.12), (.36, 4.6, .36), dw(), .04), N.egg((0, 4.68, 1.12), (.22, .18, .22), dw()), ring('ri', .16, .03, iron(), (.24, 2.5, 1.12))]
    show(ob)


H['h_boxwand_m'], H['h_boxwand_l'] = lambda: boxwand(0), lambda: boxwand(1)


@modell
def heuwagen():
    ob = [box('bo', (1.25, 1.80, 0), (4.3, .16, 2.35), hw(0), .02)] + [box('s', (1.25, 2.05 + i * .36, s * 1.16), (4.3, .32, .09), hw(0), .02) for i in range(2) for s in (-1, 1)] + [box('e', (1.25 + s * 2.1, 2.25, 0), (.09, .8, 2.3), hw(2), .02) for s in (-1, 1)]
    for s in (-1, 1):
        w = M.wheel(1.06, dw(), (.75, 1.06, s * 1.38), .11)
        ob += w if isinstance(w, list) else [w]
    ob += [tube('ac', [(.75, 1.06, -1.5), (.75, 1.06, 1.5)], .08, iron())] + [tube('de', [(3.3, 1.75, s * .65), (5.1, .15, s * .45)], .08, dw()) for s in (-1, 1)]
    ob += haufen((1.25, 2.05, 0), (2.0, 1.25, 1.05), 420, 5, tri('halm', (.60, .45, .18), .7, 1.4, rough=.9))
    ob += [tube('gs', [(2.2, 2.1, -.7), (3.1, 4.7, -.95)], .05, hw())] + [tube('z', [(3.1, 4.7, -.95), (3.12 + k * .13, 4.85, -.95), (3.28 + k * .14, 5.3, -.98)], .022, iron()) for k in (-1, 0, 1)]
    show(ob)


# ---------------------------------------------------------------- Handwerk und Waffen
@modell
def amboss():
    m = tri('amb', (.15, .155, .17), .6, 1.7, rough=.4, metal=.7)
    ob = [an(lathe('kl', [(.62, 0), (.56, .15), (.54, .90), (.001, .92)], wood('klotz', (.75, .6, .45))), (0, 0, 0)), an(lathe('ri', [(.56, 0), (.60, .03), (.60, .13), (.555, .16)], iron()), (0, .62, 0))]
    ob += [box('f', (0, 1.0, 0), (.85, .16, .62), m, .04), box('t', (0, 1.18, 0), (.46, .32, .40), m, .05), box('k', (.05, 1.46, 0), (1.25, .30, .56), m, .04)]
    h = tube('ho', [(-.55, 1.50, 0), (-.90, 1.53, 0), (-1.22, 1.60, 0)], [.20, .15, .02], m)
    ob += [h, box('hk', (.30, 1.72, .02), (.42, .20, .20), iron(), .03, (0, .5, 0)), tube('hs', [(.30, 1.72, .02), (1.0, 1.70, .5)], .045, hw())]
    show(ob)


@modell
def schleifstein():
    s = stein('schleif', .95)
    r = an(lathe('st', [(.001, -.17), (.72, -.17), (.76, -.12), (.76, .12), (.72, .17), (.001, .17)], s, 48), (0, 1.40, 0), (0, 0, PI / 2))
    ob = [r] + [box('g', (x * .42, .72, z * .42), (.16, 1.6, .16), dw(), .02, (z * .28, 0, 0)) for x in (-1, 1) for z in (-1, 1)] + [box('l', (x * .42, 1.40, 0), (.18, .22, .50), dw(2), .03) for x in (-1, 1)]
    ob += [tube('a', [(-.62, 1.40, 0), (.85, 1.40, 0), (.85, 1.0, .25), (1.12, 1.0, .25)], .05, iron()), box('tr', (0, .42, 0), (.62, .42, 1.35), hw(2), .03), box('wa', (0, .63, 0), (.52, .02, 1.2), water((.015, .035, .042)), 0)]
    show(ob)


@modell
def webstuhl():
    ob = [box('p', (x * 1.08, 1.95, -.50), (.17, 3.9, .17), dw(), .02) for x in (-1, 1)] + [box('v', (x * 1.08, 1.0, .55), (.17, 2.0, .17), dw(), .02) for x in (-1, 1)] + [box('q', (x * 1.08, y, 0), (.13, .15, 1.2), hw(2), .02) for x in (-1, 1) for y in (.45, 1.85)]
    ob += [tube('w', [(-1.15, 3.65, -.5), (1.15, 3.65, -.5)], .11, hw(0)), tube('w', [(-1.15, 2.02, .55), (1.15, 2.02, .55)], .11, hw(0)), box('sch', (0, 2.85, -.05), (2.05, .14, .12), hw(0), .02)]
    ob += [tube('f', [(-.88 + i * .11, 3.62, -.42), (-.88 + i * .11, 2.12, .52)], .010, linen()) for i in range(17)] + [box('st', (0, 1.72, .66), (1.85, .85, .03), cl(1), 0)] + [box('mu', (0, 1.72 + k * .22, .68), (1.85, .06, .02), cl(2), 0) for k in (-1, 0, 1)]
    ob += [box('bk', (0, 1.05, 1.0), (1.9, .12, .45), hw(0), .03)] + [box('bb', (x * .8, .5, 1.0), (.12, 1.0, .35), dw(), .02) for x in (-1, 1)] + [N.egg((x, 1.22, 1.0), (.13, .12, .13), tri('wo%d' % i, CLR[i])) for i, x in enumerate((-.6, -.3, .55))]
    show(ob)


@modell
def spinnrad():
    r, ob = dw(), []
    ob += [box('b', (.1, 1.0, 0), (1.9, .14, .55), hw(0), .03, (0, 0, .10))] + [tube('b', [(x, 1.0, z * .5), (x * 1.25, 0, z)], .05, r) for x, z in ((-.6, -.4), (-.6, .4), (.85, 0))]
    c = (-.45, 1.95)
    ob += [ring('rad', .82, .07, r, (c[0], c[1], 0)), an(lathe('na', [(.001, -.12), (.12, -.12), (.12, .12), (.001, .12)], hw()), (c[0], c[1], 0), (PI / 2, 0, 0))] + [tube('sp', [(c[0], c[1], 0), (c[0] + .8 * math.cos(a), c[1] + .8 * math.sin(a), 0)], .028, hw()) for a in np.linspace(0, TAU, 10, endpoint=False)]
    ob += [box('st', (c[0], 1.45, z * .18), (.12, 1.1, .08), r, .01) for z in (-1, 1)] + [tube('ro', [(.75, 1.05, 0), (.80, 2.9, 0)], .04, r), N.egg((.80, 2.72, 0), (.20, .40, .20), tri('wolle', (.72, .66, .54), rough=1, bump=.8)), tube('spu', [(.35, 1.45, 0), (.75, 1.5, 0)], .08, linen()), tube('fa', [(.8, 2.5, .05), (.5, 1.5, .03)], .010, linen())]
    show(ob)


def staender(boegen):
    ob = [box('s', (x * 1.05, 1.9, -.78), (.17, 3.8, .17), dw(), .02) for x in (-1, 1)] + [box('q', (0, y, -.78), (2.3, .16, .18), hw(0), .03) for y in (1.75, 3.55)] + [box('f', (0, .14, -.62), (2.3, .28, .75), dw(0), .03)]
    st, g = steel('kl'), BRASS()
    for i in range(4):
        x = -.75 + i * .5
        if boegen:
            P = [(x - .16 * math.cos(t) * 1.6 + .2, 1.95 + 1.55 * math.sin(t), -.55) for t in np.linspace(-1.2, 1.2, 9)]
            ob += [tube('bo', P, [.02, .035, .05, .055, .06, .055, .05, .035, .02], hw()), tube('se', [P[0], P[-1]], .010, linen())]
        elif i % 2:
            ob += [tube('sp', [(x, .28, -.50), (x, 3.9, -.62)], .045, hw()), prism('bl', [(-.13, 0), (.13, 0), (.10, .16), (0, .66), (-.10, .16)], .05, st, .01)]
            an(ob[-1], (x, 3.88, -.62))
        else:
            ob += [an(prism('kl', [(-.085, .9), (.085, .9), (.075, 2.75), (0, 3.0), (-.075, 2.75)], .05, st, .02), (x, .32, -.52)), box('pa', (x, 1.16, -.52), (.50, .09, .11), g, .02), tube('gr', [(x, 1.12, -.52), (x, .62, -.52)], .05, leather('gr', (.12, .05, .02))), N.egg((x, .55, -.52), (.09, .09, .09), g)]
    if not boegen:
        ob += [an(lathe('sch', [(.001, .20), (.18, .17), (.62, .06), (.66, 0), (.60, 0), (.001, .08)], tone('c1_schild', 1.0, scale=4, rough=.5)), (.62, .88, .02), (PI / 2 - .25, 0, 0)), an(lathe('sb', [(.60, .03), (.70, .06), (.70, -.03), (.60, -.03)], iron()), (.62, .88, .02), (PI / 2 - .25, 0, 0)), N.egg((.62, .93, .22), (.15, .15, .10), iron())]
    show(ob)


H['h_waffen'], H['h_boegen'] = lambda: staender(0), lambda: staender(1)


@modell
def uebungspuppe():
    s, t = tri('jute', (.44, .32, .16), .6, 1.4, scale=6, rough=1, bump=.8, bscale=40), TWINE()
    ob = [box('f', (0, .10, 0), (1.5, .16, .22), dw(0), .02), box('f', (0, .10, 0), (.22, .16, 1.5), dw(2), .02), tube('p', [(0, 0, 0), (0, 3.4, 0)], .10, dw())]
    ob += [N.ball('r', lambda a, d: (d.x * .55, 2.1 + d.y * .80, d.z * .42), s), N.egg((0, 3.32, 0), (.32, .38, .32), s), tube('ar', [(-1.05, 2.55, 0), (1.05, 2.55, 0)], .17, s)] + [an(lathe('sl', [(.48, 0), (.56, .04), (.48, .08)], t), (0, y, 0), None) for y in (1.6, 2.1)]
    ob += [an(lathe('z%d' % i, [(r, 0), (.001, .02)], tri('zi%d' % i, c)), (0, 2.12, .40 + i * .02), (PI / 2, 0, 0)) for i, (r, c) in enumerate(((.36, (.45, .03, .02)), (.24, (.75, .68, .5)), (.12, (.45, .03, .02))))]
    show(ob)


# ---------------------------------------------------------------- Halle, Kirche, Casino
@modell
def saeule():
    s = stein('saeule', 1.1)
    ob = [box('b', (0, .20, 0), (1.95, .40, 1.95), s, .06), box('k', (0, 6.30, 0), (1.95, .40, 1.95), s, .06), grid('sch', lambda u, v: ((.72 - .06 * v + .025 * math.cos(u * TAU * 9)) * math.cos(u * TAU), .72 + 5.1 * v, -(.72 - .06 * v + .025 * math.cos(u * TAU * 9)) * math.sin(u * TAU)), 18, 2, s, wrapu=True)]
    ob += [lathe('w', [(.90, .38), (.95, .50), (.90, .62), (.76, .68), (.74, .78)], s), lathe('w', [(.66, 5.8), (.74, 5.86), (.72, 5.95), (.92, 6.12), (.001, 6.12)], s)]
    show(ob)


@modell
def altar():
    s, g = tri('marmor', (.68, .65, .60), .8, 1.15, scale=2, rough=.35), BRASS()
    ob = [box('st', (0, .10, 0), (2.45, .20, 2.2), s, .03), box('k', (0, 1.25, 0), (2.1, 2.2, 1.65), s, .04), box('pl', (0, 2.45, 0), (2.42, .20, 2.0), s, .05), box('tu', (0, 2.57, 0), (1.1, .03, 2.05), linen(), 0), box('tv', (0, 2.05, 1.03), (1.1, 1.05, .03), linen(), 0), box('kr', (0, 2.0, 1.06), (.12, .62, .02), g, 0), box('kr', (0, 2.12, 1.06), (.42, .12, .02), g, 0)]
    ob += kerze((-.85, 2.55, 0), .6) + kerze((.85, 2.55, 0), .6) + [an(lathe('ke', [(.001, 0), (.18, 0), (.05, .08), (.05, .26), (.18, .42), (.19, .62), (.16, .62), (.001, .46)], g), (0, 2.58, .1)), box('bu', (.1, 2.62, .62), (.65, .10, .48), leather('b', (.30, .03, .03)), .02)]
    show(ob)


@modell
def spieltisch():
    f = tri('filz', (.02, .20, .07), .8, 1.2, rough=1, bump=.3, bscale=60)
    ob = [box('k', (0, .95, 0), (2.5, 1.8, 2.5), dw(), 0), box('fi', (0, 1.90, 0), (2.5, .10, 2.5), f, 0)]
    show(ob)


@modell
def spielsachen():
    ob = [box('ka', (x, .01 + i * .006, z), (.34, .012, .50), PAPER(), 0, (0, a, 0)) for i, (x, z, a) in enumerate(((.25, 0, .1), (.5, .05, -.15), (-.35, .25, .4)))] + [box('he', (.25, .022, 0), (.10, .006, .12), tri('rot', (.5, .02, .02)), 0, (0, .8, 0))]
    ob += [an(lathe('ch', [(.001, .05), (.11, .05), (.11, 0), (.001, 0)], tri('ch%d' % c, CLR[c])), (-.75 + c * .26, j * .05, -.7 + .1 * (c % 2))) for c in range(3) for j in range(2 + c)]
    show(ob)


@modell
def automat():
    r, g = tri('lack', (.30, .02, .06), rough=.2, Coat_Weight=1), BRASS()
    ob = [box('k', (0, 1.75, -.25), (1.75, 3.5, 1.35), r, .08), box('o', (0, 3.62, -.25), (1.9, .26, 1.5), g, .06), box('so', (0, .12, -.22), (1.9, .24, 1.5), g, .04), box('fr', (0, 2.5, .44), (1.4, .95, .06), g, .02), box('fe', (0, 2.5, .47), (1.2, .75, .04), PAPER(), 0), box('sc', (0, 1.3, .50), (1.3, .16, .42), g, .04)]
    ob += [N.egg((-.38, 2.5, .50), (.13, .13, .03), tri('ki', (.55, .02, .02), rough=.2)), box('b', (0, 2.5, .50), (.24, .24, .03), g, 0, (0, 0, .78)), N.egg((.38, 2.5, .50), (.12, .16, .03), tri('tr', (.05, .35, .08), rough=.2))]
    ob += [tube('h', [(.92, 1.9, -.1), (1.05, 2.1, -.1), (1.05, 2.95, .1)], .05, steel('h')), N.egg((1.05, 3.05, .1), (.14, .14, .14), tri('ku', (.55, .02, .02), rough=.15, Coat_Weight=1))] + [N.egg((x, 3.62, .52), (.07, .07, .05), N.flame_mat()) for x in (-.7, -.35, 0, .35, .7)]
    show(ob)


@modell
def fell():
    n = noise.noise

    def f(u, v):
        a = u * TAU
        r = .95 + .22 * math.cos(4 * a + PI) + .10 * math.cos(2 * a) + .05 * n(Vector((math.cos(a) * 4, math.sin(a) * 4, 1)))
        r += .20 * max(0, math.cos(a - PI / 2 * 3)) ** 12
        return r * v * math.cos(a) * 1.1, .05 * (1 - v ** 4) + .012 * n(Vector((a * 3, v * 9, 0))), r * v * math.sin(a)
    ob = [grid('fell', f, 36, 6, tone('c1_fell', 1.0, scale=8, stretch=(1, 1, 5), rough=1, bump=.9, bscale=40), wrapu=True, raw=True)]
    q, vs, fs = rnd(3), [], []
    for i in range(330):
        a, v = q.uniform(0, 1), q.random() ** .5
        p, p2 = Vector(f(a, v)), Vector(f(a, min(1.1, v + .13)))
        d = (p2 - p).normalized() * .17 + Vector((0, .05, 0))
        k = d.cross(Vector((0, 1, 0))).normalized() * .045
        vs += [p - k, p + k, p + d]
        fs.append((len(vs) - 3, len(vs) - 2, len(vs) - 1))
    show(ob + [obj('haar', vs, fs, tone('c1_haar', 1.1, scale=9, rough=1))])


# ---------------------------------------------------------------- Kleinteile: auf Tischen (Ursprung = Tischplatte) und an Wänden (Ursprung = Wand, Boden)
H['h_auf_krug'] = lambda: show(krug((-.5, 0, 0)) + teller((.42, 0, .2)))
H['h_auf_essen'] = lambda: show(krug((-.5, 0, 0)) + teller((.42, 0, .2)) + brot((.42, .13, .2), .13))
H['h_auf_brote'] = lambda: show(brot((0, .18, 0), .24, 1, .2) + brot((.62, .13, -.28), .18, 1.5, 1) + brot((-.65, .13, .28), .18, .9, -.4))
H['h_auf_traenke'] = lambda: show([o for i, c in enumerate(((.05, .40, .12), (.45, .04, .04), (.05, .14, .45))) for o in flasche((-.6 + i * .52, 0, .1 * (i % 2)), c, .55, .14)] + [an(lathe('mo', [(.001, 0), (.14, 0), (.22, .24), (.18, .24), (.001, .08)], stein('mo', 1.3)), (.35, 0, .45)), tube('st', [(.35, .1, .45), (.52, .42, .42)], .04, stein('mo', 1.3))])
H['h_auf_plan'] = lambda: show([box('ka', (.05, .012, 0), (1.35, .02, 1.0), PAPER(), 0, (0, .1, 0))] + [box('li', (.05 + x, .026, z), (.5, .006, .02), INK(), 0, (0, a, 0)) for x, z, a in ((-.3, .1, .5), (.2, -.1, -.4), (.1, .25, .1))] + [box('kl', (-.35, .06, -.35), (1.0, .04, .12), steel('k'), .01, (0, .3, 0)), box('pa', (.17, .06, -.51), (.08, .05, .34), BRASS(), .01, (0, .3, 0)), tube('gr', [(.2, .06, -.52), (.45, .06, -.60)], .04, leather('g', (.1, .04, .02)))] + [an(lathe('fi', [(.001, 0), (.07, 0), (.03, .06), (.05, .15), (.001, .18)], tri('f%d' % i, CLR[i % 2])), (-.4 + i * .3, .02, .3 - .2 * (i % 2))) for i in range(4)])
H['h_auf_papier'] = lambda: show([box('bl', (-.45 + i * .4, .01 + i * .008, (i - 1) * .16), (.46, .012, .62), PAPER(), 0, (0, i * .35 - .2, 0)) for i in range(3)] + [box('z', (-.45, .02, -.30 + i * .09), (.30, .006, .02), INK(), 0, (0, -.2, 0)) for i in range(4)] + [an(lathe('t', [(.001, 0), (.09, 0), (.10, .10), (.05, .14), (.001, .14)], tri('glas', (.02, .03, .07), rough=.06)), (.72, 0, -.35))])
H['h_auf_kerze'] = lambda: show(teller((-.1, 0, .15)) + brot((-.1, .13, .15), .13) + kerze((.62, 0, -.2), .5))
H['h_auf_teller'] = lambda: show(teller((0, 0, .1)) + [N.egg((-.05, .12, .08), (.10, .10, .10), tri('apfel', (.45, .04, .02), rough=.3)), N.egg((.12, .11, .16), (.09, .10, .09), tri('apfel2', (.30, .35, .04), rough=.3))])
H['h_auf_zinn'] = lambda: show(teller((-.55, 0, 0), True) + [an(lathe('b', [(.001, 0), (.12, 0), (.13, .32), (.11, .32), (.001, .06)], steel('zinn')), (.45, 0, .1))])
H['h_auf_pokal'] = lambda: show([an(lathe('p', [(.001, 0), (.16, 0), (.05, .07), (.04, .22), (.14, .32), (.16, .50), (.13, .50), (.001, .34)], BRASS()), (-.3, 0, 0)), an(lathe('sch', [(.001, .02), (.24, .02), (.38, .12), (.34, .12), (.001, .06)], BRASS()), (.5, 0, 0))] + [N.egg((.5 + .13 * math.cos(a), .18, .13 * math.sin(a)), (.11, .11, .11), tri('o%d' % i, c, rough=.3)) for i, (a, c) in enumerate(((0, (.45, .04, .03)), (2.1, (.5, .25, .02)), (4.2, (.28, .33, .04))))])
H['h_auf_waage'] = lambda: show([an(lathe('f', [(.001, 0), (.22, 0), (.05, .08), (.035, .75), (.001, .80)], BRASS()), (0, 0, 0)), box('b', (0, .72, 0), (1.1, .05, .05), BRASS(), .01)] + [o for s in (-1, 1) for o in (an(lathe('s', [(.001, 0), (.18, .02), (.25, .09), (.23, .09), (.001, .03)], BRASS()), (s * .52, .22, 0)), tube('k', [(s * .52, .72, 0), (s * .52 + .2, .30, 0)], .010, BRASS()), tube('k', [(s * .52, .72, 0), (s * .52 - .2, .30, 0)], .010, BRASS()))])
H['h_auf_gewuerz'] = lambda: show([o for i, c in enumerate(((.50, .20, .02), (.40, .04, .02), (.52, .38, .05))) for o in (an(lathe('sa', [(.001, 0), (.24, 0), (.27, .18), (.22, .24), (.001, .18)], linen()), (-.75 + i * .75, 0, .45)), an(lathe('ge', [(.21, .18), (.10, .28), (.001, .36)], tri('gw%d' % i, c, rough=1)), (-.75 + i * .75, 0, .45)))])


@modell
def wandlicht():
    m = rost()
    ob = [box('pl', (0, 3.25, .03), (.20, .62, .06), m, .02), tube('ar', [(0, 3.05, .04), (0, 2.98, .30), (0, 3.22, .36)], .035, m), an(lathe('ko', [(.001, 0), (.10, .02), (.19, .34), (.15, .34), (.001, .12)], m), (0, 3.18, .36))]
    show(ob + flame((0, 3.42, .36), .62, .19, 2, 3))


@modell
def wandschwerter():
    st, g = steel('kl'), BRASS()
    ob = [an(lathe('sch', [(.001, .22), (.18, .19), (.72, .07), (.78, 0), (.001, 0)], tone('c1_schild', 1, scale=4, rough=.5)), (0, 3.3, .08), (PI / 2, 0, 0)), an(lathe('ra', [(.70, .05), (.82, .10), (.82, 0), (.70, 0)], g), (0, 3.3, .08), (PI / 2, 0, 0)), N.egg((0, 3.3, .32), (.17, .17, .09), g)]
    for s in (-1, 1):
        o = [prism('k', [(-.07, -.6), (.07, -.6), (.06, 1.25), (0, 1.45), (-.06, 1.25)], .04, st, .01), box('pa', (0, -.62, 0), (.46, .08, .09), g, .02), tube('g', [(0, -.65, 0), (0, -1.0, 0)], .045, leather('g', (.10, .04, .02))), N.egg((0, -1.05, 0), (.08, .08, .08), g)]
        ob.append(group(o, (0, 3.2, .07 + .02 * s), (0, 0, s * .80), 1))
    show(ob)


@modell
def wandkraeuter():
    ob, q = [tube('st', [(-1.1, 4.3, .30), (1.1, 4.3, .30)], .04, hw(0))] + [tube('ha', [(x, 4.3, 0), (x, 4.3, .32)], .03, iron()) for x in (-.95, .95)], rnd(7)
    for i in range(5):
        x, m = -.84 + i * .42, tri('kr%d' % (i % 3), [(.10, .20, .04), (.22, .18, .06), (.20, .10, .22)][i % 3], rough=.8)
        ob += [tube('sn', [(x, 4.3, .30), (x, 4.0, .30)], .014, TWINE())]
        vs, fs = [], []
        for k in range(34):
            a, r = q.uniform(0, TAU), q.uniform(.05, .20)
            p, e = Vector((x, 4.02, .30)), Vector((x + r * math.cos(a), 4.0 - q.uniform(.45, .95), .30 + r * math.sin(a)))
            w = Vector((math.cos(a + 1.5), 0, math.sin(a + 1.5))) * .05
            c = p.lerp(e, .7)
            vs += [p, c - w, e, c + w]
            fs.append((len(vs) - 4, len(vs) - 3, len(vs) - 2, len(vs) - 1))
        ob.append(obj('bund', vs, fs, m))
    show(ob)


@modell
def wandnetz():
    t, ob = TWINE(), []
    f = lambda x, y: (x * 1.45, 3.4 + y * 1.0 - .22 * (1 - x * x) * (y < 2), .08 + .05 * math.sin(x * 5 + y * 3))
    ob += [tube('n', [f(-1 + i * .25 + k * .125 * (1 if j % 2 else -1), -1 + k * .25) for k in range(9)], .014, t) for i in range(9) for j in (0, 1)]
    ob += [tube('s', [f(-1 + k * .25, 1) for k in range(9)], .035, t)] + [N.egg(f(-1 + k * .5, 1), (.12, .09, .09), tri('kork', (.45, .26, .12))) for k in range(5)]
    c = tri('schuppe', (.36, .40, .42), rough=.25)
    ob += [o for x in (-.4, .3) for o in (N.egg((x, 2.5, .2), (.14, .42, .09), c), prism('sw', [(0, 0), (.16, -.24), (-.16, -.24)], .03, c, 0))]
    an(ob[-3], (-.4, 2.15, .2)), an(ob[-1], (.3, 2.15, .2))
    show(ob)


@modell
def wandlaute():
    ob = [N.ball('ko', lambda a, d: (d.x * (.46 - .10 * d.y), 2.95 + d.y * .62, .10 + max(0, d.z) * .14 + .02), wood('laute', (1.3, .8, .4))), box('ha', (0, 4.05, .16), (.13, 1.15, .08), dw(), .02), box('wi', (0, 4.70, .13), (.22, .35, .07), dw(), .02), an(lathe('lo', [(.15, 0), (.001, .01)], tri('russ', (.02, .014, .010))), (0, 3.12, .265), (PI / 2, 0, 0)), box('st', (0, 2.62, .26), (.36, .05, .05), dw(0), 0)]
    show(ob + [tube('sa', [(x, 2.62, .29), (x * .6, 4.6, .22)], .008, linen()) for x in (-.10, -.035, .035, .10)])


@modell
def wandwerkzeug():
    st, g, ob = steel('st'), hw(), [box('br', (0, 3.35, .06), (2.2, .16, .10), dw(0), .02)]
    for i, x in enumerate((-.8, -.28, .28, .8)):
        ob += [tube('gr', [(x, 3.35, .14), (x, 2.35, .14)], .045, g)]
        ob += [[box('ko', (x, 2.32, .16), (.45, .20, .18), iron(), .03)], [an(prism('ax', [(-.05, -.15), (.36, -.24), (.42, 0), (.36, .24), (-.05, .15)], .06, st, .02), (x, 2.42, .15))], [box('sg', (x, 2.55, .15), (.24, .95, .02), st, 0)], [tube('za', [(x - .1, 2.4, .15), (x, 2.05, .15), (x + .1, 2.4, .15)], .035, iron())]][i]
    show(ob)


@modell
def stalllaterne():
    m = rost()
    ob = [tube('h', [(0, .95, 0), (0, .55, 0)], .02, m), an(lathe('d', [(.001, .62), (.10, .56), (.28, .42), (.28, .38), (.001, .38)], m), (0, 0, 0)), an(lathe('b', [(.001, -.10), (.26, -.10), (.26, -.04), (.001, -.02)], m), (0, 0, 0))] + [tube('g', [(.22 * math.cos(a), -.05, .22 * math.sin(a)), (.22 * math.cos(a), .40, .22 * math.sin(a))], .02, m) for a in np.linspace(0, TAU, 4, endpoint=False)]
    show(ob + kerze((0, -.04, 0), .15) + [an(lathe('gl', [(.15, 0), (.18, .2), (.15, .38)], N.flame_mat()), (0, -.02, 0))])


@modell
def sattel():
    l = leather('sattel', (.16, .06, .02))
    ob = [tube('ba', [(0, 2.9, .0), (0, 2.9, .95)], .10, hw(2)), solid(grid('sa', lambda u, v: ((u - .5) * 1.7 * (.75 + .25 * math.cos(v * TAU)), 3.05 - 1.5 * (u - .5) ** 2 * 1.9 + .20 * abs(v * 2 - 1) ** 3, .05 + v * 1.0), 9, 7, l), .06), N.egg((0, 3.28, .98), (.13, .16, .09), l)]
    ob += [o for s in (-1, 1) for o in (tube('r', [(s * .68, 2.35, .5), (s * .68, 1.7, .5)], .025, l), ring('b', .13, .025, iron(), (s * .68, 1.58, .5)))]
    show(ob)


@modell
def brettstapel():
    show([box('br', ((i % 2) * .06, .10 + j * .17, -.48 + i * .48), (2.3, .15, .46), wood('neu%d' % (j % 2), (1.5, 1.3, 1.0), 0), .02, (0, .03 * ((i + j) % 3 - 1), 0)) for j in range(3) for i in range(3)])


@modell
def sessel():
    m, c, k = dw(), cl(1), cl(2)
    ob = [box('r', (0, .50, 0), (2.2, .30, 1.7), m, .05), pil((0, .82, .10), (1.75, .50, 1.55), c, 5), pil((0, 1.45, -.72), (2.1, 1.35, .48), c, 4, (-.12, 0, 0))] + [pil((s * .98, 1.0, .05), (.42, .85, 1.75), c, 4) for s in (-1, 1)]
    ob += [tleg(x * .95, z * .68, .38, m, .09) for x in (-1, 1) for z in (-1, 1)] + [pil((x, 1.25, -.38), (.72, .62, .30), k, 2.8, (-.25, 0, x * .3)) for x in (-.38, .38)]
    show(ob)


# Läufer: ein Feld gewebter Teppich; Borte und Fransen nur an den Rändern (im Spiel je nach Nachbarfeld)
@modell
def laeufer():
    c, k = tone('c1_web', 1, scale=8, stretch=(1, 1, 4), rough=1, bump=.6, bscale=60), tone('c2_web', 1, scale=8, rough=1, bump=.6, bscale=60)
    ob = [box('t', (0, .02, 0), (2.5, .04, 2.5), c, 0)]
    for x, z, r in ((0, 0, .52), (-1.25, -1.25, .0), (1.25, -1.25, 0), (-1.25, 1.25, 0), (1.25, 1.25, 0)):
        if r:
            ob += [prism('ra', [(0, r * 1.5), (r * 1.1, 0), (0, -r * 1.5), (-r * 1.1, 0)], .006, k, 0), prism('ri', [(0, r * 1.1), (r * .75, 0), (0, -r * 1.1), (-r * .75, 0)], .010, c, 0), prism('rk', [(0, r * .55), (r * .38, 0), (0, -r * .55), (-r * .38, 0)], .014, k, 0)]
            for o in ob[-3:]:
                an(o, (x, .043, z), (-PI / 2, 0, 0))
    ob += [an(prism('e', [(0, 0), (.42 * sx, 0), (0, .55 * sz)] if sx * sz > 0 else [(0, 0), (0, .55 * sz), (.42 * sx, 0)], .006, k, 0), (-1.249 * sx, .043, 1.249 * sz), (-PI / 2, 0, 0)) for sx in (-1, 1) for sz in (-1, 1)]
    show(ob)


def borte(quer):
    c, k = tone('c2_web', 1, scale=8, rough=1, bump=.6, bscale=60), tone('c1_web', .6, scale=8, rough=1)
    f = (lambda a, b: (b, a)) if quer else (lambda a, b: (a, b))
    b = lambda n, u, w, m, y: box(n, (f(0, w)[0], y, f(0, w)[1]), (f(2.5, u)[0], .02, f(2.5, u)[1]), m, 0)
    ob = [b('b', .30, 1.06, c, .045), b('l', .05, .98, k, .052), b('l', .05, 1.14, k, .052)]
    if not quer:                                  # Fransen vorn und hinten
        ob += [box('f', (-1.2 + i * .104, .02, 1.28), (.045, .02, .16), linen(), 0) for i in range(24)]
    show(ob)


H['h_borte_z'], H['h_borte_x'] = lambda: borte(0), lambda: borte(1)
