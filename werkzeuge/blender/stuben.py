# Einzelstücke für die Stuben der Bewohner: jedes Haus bekommt eigene Möbel, passend zum Beruf (Plan je Haus: einrichtung.js).
# Maß wie in hausrat.py: ein Feld = 2,5 Einheiten, Ursprung = Feldmitte am Boden, +Z zeigt nach vorn. Tischplatte 1,49, Theke 2,45.
# Stücke auf Tischen (auf_…) haben ihren Ursprung auf der Platte. Breite Stücke reichen über zwei Felder (x von -2,5 bis 2,5).
import os
import hausrat as HR
from hausrat import *
from moebel import *

S = {}
_gruppe = group
group = lambda o, p=(0, 0, 0), rot=(0, 0, 0), k=1: _gruppe(o, p, [math.degrees(a) for a in rot], k)     # hier im Bogenmaß


def show(ob):
    M.show(ob)


def modell(f):
    S['e_' + f.__name__] = f
    return f


alt = lambda along=1, k=1.0: wood('altholz%d%d' % (along, int(k * 100)), (.66 * k, .54 * k, .42 * k), along)
grau = lambda along=1, k=1.0: wood('grauholz%d%d' % (along, int(k * 100)), (.58 * k, .53 * k, .46 * k), along)
ton = lambda n=0: tri('ton%d' % n, [(.40, .17, .08), (.50, .38, .24), (.20, .15, .11), (.30, .32, .27)][n], .65, 1.3, rough=.75, bump=.4)
glas = lambda n=0: tri('altglas%d' % n, [(.07, .13, .08), (.16, .08, .02), (.06, .10, .13), (.17, .17, .11)][n], .7, 1.5, rough=.1, Coat_Weight=1)
kupfer = lambda: tri('kupfer', (.50, .20, .08), .5, 1.6, rough=.3, metal=.85)
wachs = lambda: tri('wachs', (.78, .66, .42), rough=.5)
KRAUT = [(.13, .20, .06), (.22, .22, .09), (.24, .15, .20), (.30, .24, .10)]


def topf(p, k=1.0, n=0, tuch=None):
    """Tongefäß, auf Wunsch mit zugebundenem Tuch"""
    ob = [an(lathe('tp', [(.001, 0), (.13 * k, 0), (.19 * k, .14 * k), (.17 * k, .29 * k), (.12 * k, .34 * k), (.145 * k, .38 * k), (.11 * k, .38 * k), (.001, .33 * k)], ton(n)), p)]
    if tuch is not None:
        ob += [an(lathe('tu', [(.18 * k, .31 * k), (.135 * k, .36 * k), (.15 * k, .40 * k), (.001, .44 * k)], tri('tuch%d' % tuch, [(.62, .56, .44), (.42, .20, .14), (.30, .33, .22)][tuch], rough=1)), p)]
    return ob


def phiole(p, n=0, k=1.0, art=0):
    """Mundgeblasenes Glas: bauchig, schlank oder kugelig, mit Korken"""
    pr = [[(.001, 0), (.12, 0), (.14, .12), (.06, .26), (.05, .40), (.07, .42), (.001, .42)], [(.001, 0), (.08, 0), (.085, .34), (.04, .42), (.04, .50), (.055, .52), (.001, .52)], [(.001, .01), (.10, .03), (.155, .15), (.10, .26), (.045, .30), (.045, .44), (.065, .46), (.001, .46)]][art]
    h = pr[-1][1]
    return [an(lathe('ph', [(r * k, y * k) for r, y in pr], glas(n)), p), an(lathe('ko', [(.001, h * k), (.042 * k, h * k), (.036 * k, (h + .08) * k), (.001, (h + .08) * k)], tri('kork', (.38, .25, .14))), p)]


def buendel(p, h=.6, r=.17, n=0, seed=1, z=24, steh=False):
    """Kräuterbund: hängt von p herab (steh: wächst aus p nach oben)"""
    q, vs, fs, s = rnd(seed), [], [], 1 if steh else -1
    for _ in range(z):
        a, b = q.uniform(0, TAU), q.uniform(.25, 1) * r
        o, e = Vector(p), Vector((p[0] + b * math.cos(a), p[1] + s * h * q.uniform(.6, 1), p[2] + b * math.sin(a)))
        w = Vector((math.cos(a + 1.5), 0, math.sin(a + 1.5))) * r * .30
        c = o.lerp(e, .68)
        vs += [o, c - w, e, c + w]
        fs.append((len(vs) - 4, len(vs) - 3, len(vs) - 2, len(vs) - 1))
    return [obj('bund', vs, fs, tri('kraut%d' % n, KRAUT[n], .6, 1.5, rough=.9))]


def korb(p, r=.45, h=.5, k=1.0):
    m = tri('weide', (.36, .22, .10), .5, 1.5, scale=9, stretch=(1, 7, 1), rough=.9, bump=1, bscale=34)
    return [an(lathe('kb', [(.001, .03), (r * .80, .03), (r * .82, 0), (r * .96, h * .5), (r, h), (r * 1.07, h * 1.04), (r * 1.02, h * 1.1), (r * .92, h), (r * .78, h * .55), (.001, h * .5)], m), p)]


def rolle(p, l=.9, r=.07, rot=(0, 0, 0), band=0):
    """Gerollte Karte: liegt entlang Z (rot dreht um die Mitte)"""
    o = [turned(lathe('ro', [(r * .55, -l / 2 + .03), (r, -l / 2), (r, l / 2), (r * .55, l / 2 - .03)], PAPER())), turned(lathe('bd', [(r * 1.08, -.03), (r * 1.08, .03)], tri('band%d' % band, [(.42, .05, .04), (.08, .12, .26), (.34, .24, .10)][band], rough=.8)))]
    return [group(o, p, rot, 1)]


def schaedel(p, k=1.0, a=0):
    m, d = tri('bein', (.62, .54, .38), .7, 1.2, rough=.7), tri('hoehle', (.03, .02, .015), rough=1)
    o = [N.egg((0, .20, -.03), (.17, .16, .20), m), box('ki', (0, .07, .10), (.18, .12, .14), m, .03)] + [N.egg((s * .065, .17, .145), (.045, .05, .03), d) for s in (-1, 1)] + [box('na', (0, .11, .165), (.03, .05, .02), d, 0)]
    return [group(o, p, (0, a, 0), k)]


def foliant(p, w=1.0, d=.72, a=0, zauber=False):
    """Aufgeschlagenes Buch mit gewölbten Seiten"""
    t = INK()
    o = [box('ei', (0, .03, 0), (w * 1.05, .05, d * 1.06), leather('ein', (.16, .05, .03)), .01)]
    o += [solid(grid('se', lambda u, v, s=s: (s * u * w * .49, .06 + .085 * math.sin(min(1, u * 1.25) * PI) ** .7 * (1 - .3 * u), (v - .5) * d), 6, 2, PAPER()), .02) for s in (-1, 1)]
    o += [box('z', (s * w * .25, .152 - .01 * (i % 2), -d * .36 + i * d * .115), (w * (.34 if i % 3 else .25), .006, .018), t, 0) for s in (-1, 1) for i in range(7) if not (zauber and s > 0 and 1 < i < 6)]
    if zauber:
        o += [ring('kr', .15, .010, tri('rottinte', (.45, .04, .03)), (0, 0, 0))] + [box('st', (0, 0, 0), (.27, .012, .012), tri('rottinte', (.45, .04, .03)), 0, (0, 0, r)) for r in (.3, 1.35, 2.4)]
        for q in o[-4:]:
            q.rotation_euler = (PI / 2, 0, q.rotation_euler[2])
            q.location = (w * .25, .155, .04)
    return [group(o, p, (0, a, 0), 1)]


def brett(y, w=2.12, d=.82, m=None, z=-.78):
    return box('b', (0, y, z), (w, .09, d), m or alt(0), .015)


def gestell(h, m, krumm=0., d=.85, w=2.2, rueck=True):
    """Seiten und Rückwand eines schmalen Regals"""
    ob = [box('s', (x * w / 2, h / 2, -.78), (.12, h, d), m, .02, (0, 0, krumm * (1 if x > 0 else .4))) for x in (-1, 1)]
    return ob + ([box('rw', (-w / 2 + w * (i + .5) / 4, h / 2, -1.17 - .01 * (i % 2)), (w / 4 + .02, h - .1, .05), m, 0) for i in range(4)] if rueck else [])


# ---------------------------------------------------------------- Heilerin
@modell
def regal_kraut():
    m, q = alt(), rnd(3)
    ob = gestell(3.7, m, .01) + [brett(y) for y in (.45, 1.35, 2.25, 3.10)] + [box('d', (0, 3.74, -.78), (2.5, .10, .98), alt(0, .85), .03)]
    ob += topf((-.78, 1.40, -.62), 1.25, 1, 0) + topf((-.28, 1.40, -.66), 1.05, 0, 2) + topf((.15, 1.40, -.62), 1.2, 1, 0) + topf((.72, 1.40, -.64), 1.6, 2)
    ob += korb((-.55, 2.30, -.68), .38, .34) + buendel((-.55, 2.44, -.68), .42, .30, 0, 4, 22, True) + phiole((.05, 2.30, -.60), 0, 1.1) + phiole((.32, 2.30, -.70), 1, 1.2, 1) + phiole((.55, 2.30, -.58), 3, 1, 2) + phiole((.85, 2.30, -.66), 0, 1.15, 1)
    ob += topf((-.80, 3.15, -.66), 1.0, 0, 1) + topf((-.42, 3.15, -.62), .9, 3, 0) + box_reihe(.02, 3.15) + korb((.05, .50, -.70), .55, .5) + [N.egg((.05 + .2 * math.cos(a), 1.0, -.66 + .2 * math.sin(a)), (.17, .13, .15), tri('wurzel', (.34, .22, .11))) for a in (0, 1.6, 3.1, 4.6)]
    ob += topf((-.82, .50, -.60), 1.6, 1) + buendel((.95, 2.20, -.40), .7, .15, 1, 7, 16) + buendel((-.98, 3.05, -.38), .75, .15, 2, 8, 16)
    show(ob)


def box_reihe(x, y):
    """Kleine Holzschachteln, leicht schief gestapelt"""
    return [box('sc', (x + .22, y + .12, -.64), (.46, .24, .40), grau(0), .02, (0, .1, 0)), box('sc', (x + .20, y + .33, -.64), (.38, .18, .34), alt(0, 1.1), .02, (0, -.15, 0)), box('sc', (x + .72, y + .10, -.66), (.36, .20, .36), alt(0), .02, (0, .2, 0))]


@modell
def regal_salbe():
    """Schrank für Verbände: unten zwei Türen, oben offene Fächer mit Leinen, Schalen und Salben"""
    m, l = grau(1, 1.05), linen()
    ob = gestell(3.5, m) + [brett(y, m=grau(0)) for y in (1.55, 2.45)] + [box('d', (0, 3.54, -.78), (2.45, .10, .95), grau(0, .85), .03), box('pl', (0, 1.62, -.66), (2.45, .09, 1.15), grau(0, .9), .02)]
    ob += [o for s in (-1, 1) for o in (box('tu', (s * .54, .80, -.34), (1.02, 1.36, .07), grau(1, .95), .02), box('qu', (s * .54, 1.20, -.29), (.95, .12, .04), grau(0, .8), .01), box('qu', (s * .54, .42, -.29), (.95, .12, .04), grau(0, .8), .01), N.egg((s * .12, .85, -.27), (.05, .05, .05), iron()))]
    ob += [an(turned(lathe('vb', [(.001, -.22), (.13, -.22), (.13, .22), (.05, .22), (.001, .18)], l)), (-.82 + .28 * (i % 3) + .14 * (i // 3), 2.63 + .24 * (i // 3), -.66)) for i in range(5)]
    ob += [box('tu', (.55, 2.56 + i * .09, -.68), (.78, .08, .60), l, .02, (0, .04 * (i % 2), 0)) for i in range(4)]
    ob += [an(lathe('sa', [(.001, 0), (.20, .01), (.30, .14), (.27, .14), (.001, .05)], ton(1)), (-.70, 1.67, -.55)), an(lathe('sb', [(.001, 0), (.15, .01), (.24, .12), (.21, .12), (.001, .04)], ton(3)), (-.70, 1.74, -.55))]
    ob += topf((-.15, 1.67, -.60), .95, 1, 0) + topf((.20, 1.67, -.66), 1.05, 1, 0) + topf((.52, 1.67, -.58), .9, 0, 2) + phiole((.85, 1.67, -.62), 3, 1.2, 1)
    show(ob)


def herdstelle(kessel_farbe, ofen=False):
    """Gemauerte Feuerstelle an der Wand mit Kessel am Schwenkarm"""
    s, s2, ob, q = stein('bruch', .85), stein('platte', .7), [], rnd(12)
    for r in range(9):
        y = .20 + r * .40
        for i, x in enumerate((-1.05, -.52, 0, .52, 1.05)):
            if 0 < i < 4 and y < 2.4:
                continue
            w = (.42 if i in (0, 4) else .56) + .05 * q.random()
            ob.append(box('st', (x * (1 - .02 * r), y, -.55), (w, .385, 1.35 + .08 * q.random()), s, .06, (0, 0, .02 * q.normal())))
    ob += [box('bk', (0, 2.55, .04), (2.5, .20, .34), alt(0, .8), .03), box('he', (0, .14, -.05), (2.45, .30, 2.15), s2, .06), box('lo', (0, 1.3, -1.12), (1.9, 2.4, .1), tri('russ', (.02, .014, .010), rough=1), 0)]
    m, lg = rost(), wood('scheit', (.6, .5, .4), 0)
    ob += [tube('s', [(-.5 * math.cos(a), .38, -.2 - .4 * math.sin(a)), (.5 * math.cos(a), .46, -.2 + .4 * math.sin(a))], .085, lg) for a in (.2, 1.3, 2.3)] + flame((0, .40, -.2), .85, .38, 3, 4)
    ob += [tube('ar', [(-.80, .3, -.75), (-.80, 2.15, -.75), (.05, 2.15, -.2)], .045, m), tube('kt', [(0, 2.15, -.2), (0, 1.95, -.2)], .03, m), tube('bu', [(.44 * math.cos(t), 1.42 + .52 * math.sin(t), -.2) for t in np.linspace(0, PI, 8)], .025, m)]
    ob += [an(lathe('k', [(.001, 0), (.26, .04), (.46, .22), (.50, .42), (.41, .60), (.47, .66), (.40, .66), (.38, .58), (.001, .56)], m), (0, .88, -.2)), an(lathe('br', [(.39, 0), (.001, .02)], tone('c1_brei', 1.1, scale=5, rough=.15)), (0, 1.45, -.2))]
    return ob


@modell
def kochstelle():
    ob = herdstelle(0) + topf((-.85, 2.66, .02), .8, 0) + buendel((.55, 2.45, .24), .6, .13, 0, 5, 14) + buendel((.85, 2.45, .24), .5, .12, 1, 6, 14)
    ob += [tube('ha', [(.90, .3, .62), (.98, 2.0, .15)], .035, alt()), an(lathe('sk', [(.001, 0), (.15, .04), (.17, .12), (.13, .12), (.001, .06)], rost()), (.88, .30, .66))]
    show(ob)


@modell
def waschtisch():
    """Dreibein mit Schüssel, Krug und Leinentuch"""
    m, l = alt(), linen()
    ob = [box('pl', (0, 1.55, -.45), (1.45, .10, 1.15), alt(0), .03), box('ab', (0, .55, -.45), (1.2, .08, .95), alt(0, .9), .02)] + [box('b', (x * .60, .80, -.45 + z * .45), (.12, 1.6, .12), m, .01, (0, 0, x * .03)) for x in (-1, 1) for z in (-1, 1)]
    ob += [an(lathe('ss', [(.001, .02), (.22, .02), (.46, .24), (.50, .27), (.44, .26), (.20, .09), (.001, .08)], tri('kupferalt', (.40, .19, .09), .6, 1.4, rough=.4, metal=.7)), (-.12, 1.60, -.38)), an(lathe('wa', [(.38, .20), (.001, .20)], water((.10, .17, .18))), (-.12, 1.60, -.38))]
    ob += [an(lathe('kr', [(.001, 0), (.19, 0), (.27, .25), (.20, .52), (.13, .66), (.17, .76), (.13, .76), (.001, .6)], ton(1)), (.15, .59, -.45)), ring('he', .14, .03, ton(1), (.42, 1.05, -.45), arc=.5, start=.75)]
    ob += [tube('st', [(-.72, 1.5, -1.0), (-.72, 2.75, -1.0), (.72, 2.75, -1.0), (.72, 1.5, -1.0)], .04, m), solid(grid('tuch', lambda u, v: (-.50 + u * .62 + .02 * math.sin(v * 7), 2.79 - abs(v - .35) * 1.35, -1.0 + (.10 if v > .35 else -.07) + .05 * math.sin(u * 13) * abs(v - .35)), 9, 7, l), .025)]
    ob += [box('se', (.50, 1.65, -.15), (.22, .10, .15), tri('seife', (.60, .52, .34), rough=.6), .03)]
    show(ob)


@modell
def paravent():
    """Dreiteiliger Stellschirm aus Holzrahmen und Leinen"""
    m, l, ob = alt(), tri('leinenwand', (.56, .50, .38), .75, 1.2, scale=5, rough=1, bump=.5, bscale=50), []
    for i, (x, a) in enumerate(((-.79, .30), (0, -.30), (.79, .30))):
        o = [box('r', (s * .38, 1.55, 0), (.08, 3.1, .08), m, .01) for s in (-1, 1)] + [box('r', (0, y, 0), (.74, .09, .07), alt(0), .01) for y in (.25, 1.65, 3.02)]
        o += [solid(grid('t', lambda u, v, y0=y0: ((u - .5) * .70, y0 + v * 1.28, .018 * math.sin(u * 15) * math.sin(v * PI)), 6, 3, l), .015) for y0 in (.31, 1.70)]
        ob.append(group(o, (x, 0, 0), (0, a, 0), 1))
    show(ob)


@modell
def bank():
    m = alt(0, 1.05)
    ob = [box('si', (0, .95, 0), (2.30, .12, .72), m, .03)] + [tube('f', [(x * .88, .92, z * .2), (x * 1.0, .0, z * .32)], .07, alt()) for x in (-1, 1) for z in (-1, 1)] + [box('st', (0, .45, 0), (1.9, .08, .08), alt(0, .8), .01)]
    show(ob + [solid(grid('de', lambda u, v: (.35 + u * .72, 1.03 - .55 * max(0, abs(v - .5) - .33) * 3, (v - .5) * 1.0), 4, 8, tri('decke', (.30, .12, .09), .7, 1.3, scale=7, stretch=(1, 1, 5), rough=1)), .03)])


@modell
def schemel():
    """Dreibeiniger Hocker, von Hand behauen"""
    ob = [an(lathe('si', [(.001, .90), (.47, .90), (.50, .97), (.47, 1.03), (.001, 1.0)], alt(0, 1.1)), (0, 0, 0))] + [tube('b', [(.28 * math.cos(a), .92, .28 * math.sin(a)), (.46 * math.cos(a), 0, .46 * math.sin(a))], .06, alt()) for a in (.4, 2.5, 4.6)]
    show(ob)


@modell
def korb_kraut():
    ob = korb((0, 0, 0), .62, .62) + buendel((-.15, .45, .1), .65, .42, 0, 2, 30, True) + buendel((.22, .45, -.1), .60, .34, 2, 5, 22, True)
    show(ob + [tube('hk', [(.62 * math.cos(t), .60 + .75 * math.sin(t), 0) for t in np.linspace(0, PI, 9)], .04, tri('weide2', (.30, .18, .08), rough=.9))])


@modell
def auf_moerser():
    """Arbeitsplatz der Heilerin: Mörser, Schneidbrett mit Kräutern, Messer, Töpfe"""
    s = stein('moerser', 1.1)
    ob = [an(lathe('mo', [(.001, 0), (.20, 0), (.17, .06), (.28, .34), (.30, .38), (.24, .38), (.001, .16)], s), (-.62, 0, -.1)), tube('st', [(-.58, .2, -.1), (-.32, .66, -.25)], [.06, .045], s)]
    ob += [box('br', (.32, .035, .18), (.95, .06, .60), alt(0, 1.25), .02, (0, .12, 0)), box('kl', (.62, .085, .30), (.42, .015, .09), steel('klinge'), 0, (0, .5, 0)), tube('gr', [(.44, .09, .40), (.25, .09, .52)], .035, alt())]
    ob += [group(buendel((0, 0, 0), .5, .16, n, 9 + n, 16), (x, .12, z), (PI / 2, 0, r), 1) for n, x, z, r in ((0, .15, .0, .6), (1, .40, .05, -.2))] + topf((.78, 0, -.42), .95, 1, 0) + topf((.42, 0, -.50), .75, 0) + kerze((-.95, 0, -.52), .30)
    show(ob)


@modell
def auf_verband():
    """Schale, Leinenstreifen, Salbentopf und Fläschchen"""
    l = linen()
    ob = [an(lathe('sa', [(.001, .01), (.20, .01), (.40, .16), (.36, .16), (.001, .05)], ton(1)), (-.45, 0, .05)), an(lathe('wa', [(.30, .12), (.001, .12)], water((.16, .13, .10))), (-.45, 0, .05))]
    ob += [an(turned(lathe('vb', [(.001, -.2), (.12, -.2), (.12, .2), (.001, .2)], l)), (.15 + i * .25, .12, .28 - .1 * i)) for i in range(2)] + [solid(grid('str', lambda u, v: (.30 + u * .95, .02 + .03 * math.sin(u * 9), .42 + .17 * v + .1 * u), 9, 2, l), .01)]
    show(ob + phiole((.50, 0, -.42), 1, 1.1) + phiole((.80, 0, -.30), 3, 1, 1) + topf((.10, 0, -.45), .8, 3, 1))


# ---------------------------------------------------------------- Trankmischerin
@modell
def regal_hexe():
    """Krummes dunkles Regal: Schädel, Bücher, Gläser, Kristall"""
    m, d = dw(), dw(0)
    ob = gestell(3.9, m, .025) + [brett(y, m=d) for y in (.35, 1.30, 2.20, 3.05)] + [box('d', (0, 3.95, -.78), (2.6, .12, 1.0), d, .04, (0, 0, .02))]
    ob += bookrow(-1.0, -.25, 2.25, -.72, .68, 5, .5) + schaedel((.15, 2.25, -.60), 1.35, .3) + phiole((.60, 2.25, -.62), 2, 1.35, 2) + phiole((.90, 2.25, -.70), 1, 1.3, 1)
    ob += [o for i, (x, k) in enumerate(((-.82, 1.5), (-.38, 1.25), (.02, 1.45))) for o in phiole((x, 1.35, -.62), (1, 0, 2)[i], k, (2, 0, 1)[i])] + [box('bu', (.62, 1.41 + i * .13, -.66), (.66, .12, .50), leather('l%d' % i, CLR[(i * 2) % 5]), .02, (0, .2 * i - .2, 0)) for i in range(3)] + kerze((.62, 1.74, -.62), .22)
    kr = tri('kristall', (.28, .16, .42), .7, 1.7, scale=3, rough=.08, Coat_Weight=1)
    ob += [an(prism('kr', [(-.09, 0), (.09, 0), (.10, h * .7), (0, h), (-.10, h * .7)], .14, kr, .02), (-.66 + dx, 3.10, -.62), (0, r, dx * .9)) for dx, h, r in ((0, .62, .3), (.17, .44, -.5), (-.16, .38, .9))]
    ob += topf((.15, 3.10, -.66), 1.3, 2, 1) + topf((.66, 3.10, -.62), 1.1, 3, 2) + topf((-.62, .40, -.62), 2.0, 2, 1) + topf((.15, .40, -.66), 1.7, 3) + topf((.72, .40, -.60), 1.5, 0, 1)
    show(ob + buendel((1.05, 2.9, -.38), .8, .15, 2, 3, 16))


@modell
def hexenkessel():
    """Feuerstelle mit Kessel, Talgkerzen und Knochen auf dem Balken"""
    ob = herdstelle(0) + schaedel((.72, 2.66, .02), .95, -.3) + kerze((-.95, 2.66, .02), .26) + kerze((-.72, 2.66, .06), .14) + kerze((-.52, 2.66, .0), .20)
    ob += [tube('kn', [(-.15 + i * .12, 2.45, .24), (-.13 + i * .12, 2.05 - .1 * (i % 2), .24)], .025, tri('bein', (.62, .54, .38), rough=.7)) for i in range(3)] + [tube('loe', [(.15, 1.4, -.1), (.70, 2.2, .25)], .04, alt())]
    show(ob)


@modell
def lesepult():
    """Stehpult mit aufgeschlagenem Zauberbuch und Kerze"""
    m = dw()
    ob = [box('fu', (0, .08, -.25), (1.1, .16, 1.1), m, .03), box('fu', (0, .22, -.25), (.75, .14, .75), dw(0), .03), an(lathe('sa', [(.10, .28), (.16, .5), (.09, .8), (.13, 1.3), (.08, 1.7), (.16, 2.15), (.001, 2.15)], m), (0, 0, -.25))]
    p = [box('pl', (0, 0, 0), (1.45, .09, 1.05), dw(0), .02), box('le', (0, .08, .50), (1.45, .14, .07), dw(0), .01)] + foliant((0, .05, 0), 1.25, .85, 0, True)
    ob += [group(p, (0, 2.38, -.20), (.42, 0, 0), 1), box('ab', (.85, 2.48, -.60), (.34, .05, .34), m, .01)] + kerze((.85, 2.50, -.60), .38)
    show(ob)


@modell
def auf_destille():
    """Brennkolben aus Kupfer mit Kühlrohr, Vorlage aus Glas und kleinem Ofen"""
    k, z = kupfer(), tri('ziegel', (.34, .15, .09), .6, 1.4, scale=5, rough=.9, bump=.4)
    ob = [box('of', (-.52, .20, 0), (.72, .40, .72), z, .04), box('lo', (-.52, .17, .36), (.30, .22, .03), tri('russ', (.02, .014, .01), rough=1), 0)] + flame((-.52, .10, .38), .20, .12, 2, 3)
    ob += [an(lathe('ko', [(.001, .0), (.26, .03), (.34, .24), (.22, .44), (.13, .52), (.13, .60), (.22, .70), (.16, .86), (.001, .94)], k), (-.52, .40, 0)), an(lathe('ri', [(.15, .50), (.17, .54), (.15, .58)], BRASS()), (-.52, .40, 0))]
    ob += [tube('ro', [(-.40, 1.12, 0), (-.05, 1.16, .02), (.30, .72, .05), (.50, .50, .06)], [.07, .055, .04, .03], k)] + [an(lathe('vo', [(.001, 0), (.10, .02), (.24, .18), (.20, .34), (.07, .42), (.06, .56), (.08, .58), (.001, .58)], tri('hell', (.16, .24, .20), .7, 1.5, rough=.06, Coat_Weight=1)), (.56, 0, .06)), an(lathe('tr', [(.245, .17), (.14, .06)], tone('c1_trank', 1.1, rough=.1)), (.56, 0, .06))]
    show(ob + phiole((.95, 0, -.45), 1, 1.1, 1) + phiole((.68, 0, -.55), 0, 1, 0) + topf((.20, 0, -.58), .8, 2, 1))


@modell
def auf_hexe():
    """Schädel mit Kerze, Karten, Kräuter und aufgeschlagenes Buch"""
    ob = foliant((-.35, 0, .15), 1.05, .72, .18, True) + schaedel((.62, 0, -.25), 1.15, -.4) + kerze((.62, .42, -.28), .16) + kerze((.95, 0, .12), .22)
    ob += [box('ka', (.48 + i * .13, .01 + i * .006, .42 - .03 * i), (.18, .01, .30), PAPER(), 0, (0, .3 - i * .25, 0)) for i in range(4)] + [group(buendel((0, 0, 0), .55, .15, 2, 4, 16), (-.65, .07, -.62), (PI / 2, 0, 1.3), 1)]
    show(ob + [tube('fe', [(.15, .05, .45), (.02, .42, .30)], [.008, .035], linen())])


@modell
def kugeltisch():
    """Rundes Tischchen mit dunklem Tuch und Kristallkugel"""
    def t(u, v):
        a = u * TAU
        r, y = (v / .42 * .92, 1.50) if v < .42 else (.92 + .10 * (v - .42) + .07 * math.sin(a * 8) * (v - .42) / .58, 1.50 - (v - .42) / .58 * (1.05 + .12 * math.cos(a * 4)))
        return r * math.cos(a), y, -r * math.sin(a)
    ob = [grid('tuch', t, 25, 7, tri('samt', (.10, .045, .15), .55, 1.6, scale=3, rough=.95, bump=.4), wrapu=True, raw=True), an(lathe('bo', [(.90, .46), (.97, .50), (.98, .60)], BRASS()), (0, 0, 0)), an(lathe('fu', [(.001, 0), (.5, 0), (.12, .15), (.10, .8), (.001, .8)], dw()), (0, 0, 0))]
    ob += [an(lathe('st', [(.001, 0), (.26, 0), (.16, .08), (.20, .16), (.14, .14), (.001, .10)], BRASS()), (0, 1.50, 0)), N.ball('ku', lambda a, d: (d.x * .31, 1.92 + d.y * .31, d.z * .31), tri('kugel', (.30, .42, .50), .6, 1.9, scale=3, rough=.04, Coat_Weight=1))]
    show(ob + kerze((-.60, 1.50, .32), .16) + kerze((.55, 1.50, -.38), .28))


@modell
def rabe():
    """Rabe auf seiner Stange"""
    f = tri('raben', (.030, .030, .042), .5, 2.2, scale=8, rough=.4, bump=.5)
    v = [N.egg((0, 0, 0), (.36, .24, .23), f, (0, 0, .55)), N.egg((.27, .34, 0), (.17, .16, .155), f), box('sw', (-.42, -.26, 0), (.50, .05, .18), f, .01, (0, 0, .65)), N.egg((.42, .46, .10) if False else (.36, .38, .12), (.025, .025, .02), tri('auge', (.5, .35, .1), rough=.1))]
    v += [an(lathe('sn', [(.055, 0), (.03, .16), (.001, .24)], tri('schnabel', (.05, .045, .045), rough=.3)), (.40, .33, 0), (0, 0, -1.75))] + [N.egg((-.08, .02, s * .17), (.34, .17, .06), f, (0, 0, .62)) for s in (-1, 1)] + [tube('be', [(.02, -.20, s * .08), (.04, -.40, s * .08)], .020, tri('fuss', (.06, .05, .05))) for s in (-1, 1)]
    ob = [group(v, (0, 3.02, 0), (0, -.7, 0), 1), tube('qs', [(-.55, 2.60, 0), (.55, 2.60, 0)], .05, alt(0)), tube('ma', [(0, .1, 0), (.03, 1.3, .02), (0, 2.6, 0)], .06, alt())] + [box('fu', (0, .06, 0), (1.0 if r else .14, .12, .14 if r else 1.0), alt(0), .02) for r in (0, 1)]
    show(ob + [an(lathe('na', [(.001, 0), (.12, .01), (.16, .09), (.13, .09), (.001, .04)], iron()), (.52, 2.62, 0))])


@modell
def auf_ware():
    """Auslage auf der Theke: Holzständer mit Fläschchen, Preistafel, Münzschale"""
    m = alt(0, 1.1)
    ob = [box('st', (-.35, .05, -.1), (1.25, .10, .62), m, .02), box('st', (-.35, .24, -.28), (1.25, .28, .26), m, .02)]
    ob += [o for i in range(4) for o in phiole((-.80 + i * .30, .10, .05), (1, 3, 0, 2)[i], .78, i % 3)] + [o for i in range(3) for o in phiole((-.72 + i * .37, .38, -.28), (0, 1, 3)[i], .85, (i + 1) % 3)]
    ob += [an(lathe('sc', [(.001, .01), (.16, .01), (.26, .10), (.23, .10), (.001, .04)], BRASS()), (.72, 0, .25))] + [N.egg((.72 + .08 * math.cos(a), .09, .25 + .08 * math.sin(a)), (.05, .015, .05), N.tri('muenze', (.60, .42, .12), rough=.3)) for a in (0, 1.5, 3, 4.5)]
    show(ob + [box('ta', (.62, .26, -.35), (.62, .48, .04), tri('tafel', (.045, .05, .045), rough=.9), .01, (-.25, -.15, 0))] + [box('kr', (.62, .36 - i * .11, -.33 + i * .03), (.40 - .1 * i, .025, .01), tri('kreide', (.7, .7, .65)), 0, (-.25, -.15, 0)) for i in range(3)])


# ---------------------------------------------------------------- Kartograf
def landkarte(w, h, voll=True, mitte=(.5, .5), zoom=1., offen=False):
    """Handgemalte Karte des echten Reichs Aldmark (Feldarten aus stuben_karte.txt): Küsten, Berge, Wälder, Wege, Windrose"""
    z = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stuben_karte.txt')).read().split('\n')
    KX, KY = map(int, z[0].split())
    K0 = np.array([int(c) for c in z[1]]).reshape(KY, KX)
    nx = 300
    ny = max(2, int(nx * h / w))
    q = rnd(8)
    fl = np.array([[.5 + .5 * noise.noise(Vector((i * .016, j * .016, 2))) + .25 * noise.noise(Vector((i * .09, j * .09, 5))) for i in range(nx)] for j in range(ny)])
    I = (np.array((.50, .33, .15))[None, None] * (1 - fl[..., None]) + np.array((.80, .64, .38))[None, None] * fl[..., None])
    u, v = np.meshgrid((np.arange(nx) + .5) / nx, (np.arange(ny) + .5) / ny)                       # v = 0 unten
    kx, ky = mitte[0] + (u - .5) / .90 * zoom, mitte[1] + (.5 - v) / .88 * zoom * (h / w) / (KY / KX)
    drin = (abs(u - .5) < .45) & (abs(v - .5) < .44) & (kx > 0) & (kx < 1) & (ky > 0) & (ky < 1)
    F = np.where(drin, K0[np.clip((ky * KY).astype(int), 0, KY - 1), np.clip((kx * KX).astype(int), 0, KX - 1)], 0)
    if offen:                                     # halb fertig gezeichnet
        F = np.where(u + .15 * np.sin(v * 9) < .62, F, 0)
    wa = F == 1
    rand = wa ^ (np.roll(wa, 1, 0) & np.roll(wa, -1, 0) & np.roll(wa, 1, 1) & np.roll(wa, -1, 1))
    I[wa] = I[wa] * .15 + np.array((.09, .20, .24)) * .85
    I[F == 4] = I[F == 4] * .4 + np.array((.34, .08, .04)) * .6
    t = np.array((.10, .045, .02))

    def punkt(x, y, c, a=.85):
        if 0 <= x < nx and 0 <= y < ny:
            I[y, x] = I[y, x] * (1 - a) + np.array(c) * a
    for _ in range(int(nx * ny * .09)):           # kleine Berge und Bäume mit der Feder
        x, y = int(q.integers(8, nx - 8)), int(q.integers(8, ny - 8))
        if F[y, x] == 2 and q.random() < .09:
            for k in range(-6, 7):
                for d_, a_ in ((0, .95), (1, .8), (2, .35)):
                    punkt(x + k, y + 8 - int(1.3 * abs(k)) - d_, t, a_)
                if k > 0:
                    for d_ in range(3, 7):
                        if 8 - int(1.3 * k) - d_ > 0:
                            punkt(x + k, y + 8 - int(1.3 * k) - d_, (.24, .15, .07), .6)
        if F[y, x] == 3 and q.random() < .12:
            for dy, br in ((0, 0), (1, 0), (2, 2), (3, 2), (4, 1), (5, 1), (6, 0)):
                for dx in range(-br, br + 1):
                    punkt(x + dx, y + dy, (.10, .16, .05) if dy > 1 else t, .85)
    I[rand & drin] = t
    d = np.maximum(abs(u - .5) / .46, abs(v - .5) / .455)
    I[((d > .99) & (d < 1.0)) | ((d > 1.02) & (d < 1.045))] = t
    if voll:                                      # Windrose unten links
        cx, cy, R = nx * .13, ny * .17, ny * .10
        X, Y = np.arange(nx)[None] - cx, np.arange(ny)[:, None] - cy
        a, r = np.arctan2(Y, X), np.hypot(X, Y)
        I[(r < R * (.38 + .62 * abs(np.cos(2 * a)) ** 5))] = t
        I[abs(r - R * .72) < .8] = (.42, .06, .04)
    vs = [((i / (nx - 1) - .5) * w, (j / (ny - 1) - .5) * h, 0) for j in range(ny) for i in range(nx)]
    fs = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    o = obj('bild', vs, fs, mat('kartenbild', [(0, (1, 1, 1)), (1, (1, 1, 1))], rough=.9, bump=0, ao=0))
    o.data.attributes.new('farbe', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.c_[I.reshape(-1, 3).clip(0, 1), np.ones(nx * ny)].astype(np.float32).ravel())
    return o


@modell
def wandkarte():
    """Große Karte des Reichs an zwei Holzstäben, 1,7 Felder breit"""
    ob = [an(landkarte(4.0, 2.75), (0, 3.15, .09)), tube('o', [(-2.15, 4.56, .09), (2.15, 4.56, .09)], .07, dw(0)), tube('u', [(-2.15, 1.75, .09), (2.15, 1.75, .09)], .08, dw(0))]
    ob += [N.egg((s * 2.2, y, .09), (.10, .11, .11), BRASS()) for s in (-1, 1) for y in (1.75, 4.56)] + [tube('s', [(-1.2, 4.6, .07), (0, 4.95, .03), (1.2, 4.6, .07)], .018, TWINE()), N.egg((0, 4.96, .05), (.06, .06, .06), iron())]
    show(ob)


@modell
def kartentisch():
    """Breiter Tisch mit ausgebreiteter Karte, Zirkel, Lineal, Tinte und Kerze (zwei Felder breit)"""
    h, ob = alt(0, 1.05), []
    ob += [box('p', (0, 1.42, (i - 1.5) * .50), (4.5, .13, .49), h, .025) for i in range(4)] + [box('z', (0, 1.24, z), (4.1, .20, .08), alt(0, .8), .01) for z in (-.82, .82)]
    ob += [o for x in (-1.85, 1.85) for o in (box('bo', (x, .07, 0), (.24, .14, 1.7), alt(2), .02), box('pf', (x, .68, .48), (.18, 1.2, .18), alt(), .02, (.10, 0, 0)), box('pf', (x, .68, -.48), (.18, 1.2, .18), alt(), .02, (-.10, 0, 0)))] + [box('st', (0, .42, 0), (3.6, .16, .10), alt(0, .9), .01)]
    k = landkarte(2.75, 1.62, False, (.42, .46), .62)
    ob += [an(k, (-.35, 1.512, .04), (-PI / 2, 0, .05)), tube('ro', [(1.02, 1.55, -.84), (1.10, 1.55, .78)], .055, PAPER())]
    b = BRASS()
    ob += [tube('zi', [(-.30, 1.53, .30), (-.05, 1.98, .05)], [.008, .03], b), tube('zi', [(.25, 1.53, .18), (-.05, 1.98, .05)], [.008, .03], b), N.egg((-.05, 2.02, .05), (.05, .06, .05), b)]
    ob += [box('li', (-.95, 1.53, -.45), (1.2, .025, .10), dw(0), 0, (0, .35, 0)), an(lathe('ti', [(.001, 0), (.10, 0), (.11, .11), (.05, .15), (.001, .15)], tri('tintglas', (.02, .03, .06), rough=.06, Coat_Weight=1)), (1.45, 1.49, .25)), tube('fe', [(1.46, 1.58, .25), (1.62, 2.10, .10)], [.01, .045], linen())]
    ob += kerze((1.75, 1.49, -.45), .32) + foliant((1.55, 1.49, .62), .62, .42, -.3) + [box('bu', (-2.0, 1.55, -.55), (.38, .12, .52), leather('b1', CLR[0]), .02, (0, .2, 0)), box('bu', (-1.99, 1.66, -.55), (.34, .10, .46), leather('b2', CLR[2]), .02, (0, -.15, 0))]
    show(ob + [an(N.egg((0, 0, 0), (.13, .10, .11), stein('beschwerer', 1.2)), (-1.62, 1.56, .72))] + rolle((1.45, 1.57, -.05), .8, .06, (0, 1.2, 0), 1))


@modell
def regal_rollen():
    """Fächerregal voller Kartenrollen, oben ein paar Bücher"""
    m, ob, q = alt(1, .92), [], rnd(6)
    ob += gestell(3.55, m) + [box('d', (0, 3.58, -.78), (2.46, .10, .96), alt(0, .85), .03)] + [brett(y, m=alt(0, .92)) for y in (.30, 1.05, 1.80, 2.55)] + [box('t', (x, 1.43, -.78), (.07, 2.25, .80), m, 0) for x in (-.36, .36)]
    for r in range(3):
        for c in range(3):
            n = int(q.integers(2, 6))
            for i in range(n):
                ob += rolle((-.73 + c * .73 - .18 + (i % 3) * .18 + .04 * (i // 3), .43 + r * .75 + (i // 3) * .17, -.66 + .12 * q.random()), .78, q.uniform(.065, .09), (.0, .08 * q.normal(), 0), int(q.integers(0, 3)))
    ob += bookrow(-1.0, .05, 2.60, -.72, .72, 9, .5) + rolle((.55, 2.69, -.50), .85, .08, (0, PI / 2 - .1, 0), 0) + rolle((.60, 2.69, -.74), .85, .09, (0, PI / 2, 0), 1) + rolle((.52, 2.85, -.62), .80, .08, (0, PI / 2 + .12, 0), 2)
    show(ob)


@modell
def regal_mess():
    """Regal mit Instrumenten: Sanduhr, Fernrohr, Armillarsphäre, Kästen, Bücher"""
    m, b = alt(1, .92), BRASS()
    ob = gestell(3.3, m) + [box('d', (0, 3.33, -.78), (2.46, .10, .96), alt(0, .85), .03)] + [brett(y, m=alt(0, .92)) for y in (.30, 1.30, 2.30)]
    ob += bookrow(-1.0, .10, 1.35, -.72, .78, 21, .5) + [box('ks', (.58, 1.52, -.66), (.74, .34, .55), dw(0), .02), box('sl', (.58, 1.55, -.37), (.10, .10, .03), b, 0)]
    ob += [ring('ar', .33, .018, b, (-.60, 2.78, -.66)), ring('ar', .31, .030, b, (-.60, 2.78, -.66), flat=.5), N.egg((-.60, 2.78, -.66), (.10, .10, .10), b), tube('ac', [(-.78, 2.50, -.66), (-.42, 3.06, -.66)], .014, iron()), an(lathe('fu', [(.001, 0), (.18, 0), (.04, .06), (.03, .14), (.001, .14)], b), (-.60, 2.34, -.66))]
    ob[-4].rotation_euler = (1.3, .4, 0)
    ob += [o for y in (0, .44) for o in (an(lathe('pl', [(.001, 0), (.15, 0), (.15, .04), (.001, .04)], dw()), (.10, 2.35 + y, -.62)),)] + [an(lathe('uh', [(.10, .04), (.11, .14), (.02, .24), (.11, .34), (.10, .44)], tri('uhrglas', (.42, .40, .30), rough=.06, Coat_Weight=1)), (.10, 2.35, -.62))] + [tube('sa', [(.10 + .125 * math.cos(a), 2.39, -.62 + .125 * math.sin(a)), (.10 + .125 * math.cos(a), 2.80, -.62 + .125 * math.sin(a))], .014, dw()) for a in (.5, 2.6, 4.7)]
    ob += [tube('fr', [(.42, 2.44, -.60), (.72, 2.45, -.62)], .085, leather('rohr', (.16, .06, .03))), tube('fr', [(.72, 2.45, -.62), (1.0, 2.46, -.64)], .060, b)] + korb((-.50, .35, -.66), .44, .45) + rolle((-.55, .78, -.66), .9, .07, (1.2, .3, 0), 0) + rolle((-.38, .78, -.60), .9, .07, (1.25, -.3, 0), 2)
    show(ob + [box('ki', (.50, .62, -.66), (.85, .55, .62), grau(0), .02), box('kd', (.50, .92, -.66), (.90, .07, .67), grau(0, .85), .01)])


@modell
def korb_rollen():
    """Hoher Korb mit aufrecht stehenden Kartenrollen"""
    q, ob = rnd(2), korb((0, 0, -.35), .48, 1.0)
    for i in range(8):
        a, r = i * .8, .10 + .20 * (i % 3) / 2
        ob += rolle((r * 1.3 * math.cos(a), 1.05 + .15 * (i % 3), -.35 + r * 1.3 * math.sin(a)), 1.5 + .2 * (i % 2), .075, (PI / 2 + .13 * math.sin(a), .13 * math.cos(a), 0), i % 3)
    show(ob)


@modell
def zeichenpult():
    """Schräges Zeichenbrett mit angefangener Karte, Feder und Kerzenarm"""
    m = alt()
    ob = [box('be', (x * .98, .85, -.1 + z * .5), (.13, 1.75, .13), m, .01, (z * .08, 0, 0)) for x in (-1, 1) for z in (-1, 1)] + [box('qu', (0, .38, -.1), (1.95, .10, .10), alt(0), .01), box('rb', (0, 1.68, -.62), (2.1, .14, .12), alt(0), .01)]
    p = [box('pl', (0, 0, 0), (2.35, .09, 1.65), alt(0, 1.1), .02), box('le', (0, .07, .80), (2.35, .12, .06), dw(0), .01), an(landkarte(1.95, 1.35, True, (.5, .5), 1., True), (-.02, .052, -.03), (-PI / 2, 0, 0)), box('wi', (.72, .07, .28), (.62, .02, .08), BRASS(), 0, (0, .8, 0)), tube('fe', [(.25, .07, .05), (.52, .30, -.35)], [.008, .05], linen())]
    ob += [group(p, (0, 1.98, 0), (.40, 0, 0), 1), tube('ar', [(-1.1, 1.9, -.7), (-1.15, 2.75, -.72), (-.95, 2.85, -.5)], .03, iron()), an(lathe('te', [(.001, 0), (.15, .01), (.17, .06), (.001, .03)], iron()), (-.95, 2.85, -.5))] + kerze((-.95, 2.88, -.5), .28)
    show(ob)


# ---------------------------------------------------------------- Noch mehr Eigenes
@modell
def pritsche():
    """Krankenlager: Holzpritsche mit Strohsack, Leinen und grober Wolldecke (Ursprung in der Mitte, zwei Felder lang)"""
    m, l, s = alt(), linen(), rnd(5)
    ob = [box('ho', (x * .95, .62, 0), (.13, .16, 4.5), alt(2), .02) for x in (-1, 1)] + [box('pf', (x * .95, .45 if z > 0 else .75, z * 2.2), (.17, .9 if z > 0 else 1.5, .17), m, .02) for x in (-1, 1) for z in (-1, 1)]
    ob += [box('kb', (0, 1.15, -2.2), (1.8, .50, .09), alt(0), .02), box('fb', (0, .62, 2.2), (1.8, .22, .09), alt(0), .02)]
    ob += [pil((0, .86, .02), (1.86, .36, 4.25), tri('strohsack', (.50, .40, .22), .7, 1.25, scale=6, rough=1, bump=.6, bscale=50), 5, wob=.03), pil((0, 1.10, -1.62), (1.35, .26, .72), l, 3, (.10, .06, 0))]
    ob += [solid(grid('la', lambda u, v: ((u - .5) * 1.96, 1.05 - .55 * max(0, abs(u - .5) - .44) * 9 + .018 * math.sin(v * 9 + u * 5), -1.15 + v * .75), 9, 4, l), .03), solid(grid('de', lambda u, v: ((u - .5) * 2.02, 1.09 - .55 * max(0, abs(u - .5) - .43) * 9 + .025 * math.sin(v * 11 + u * 4), -.55 + v * 2.6), 10, 8, cl(1)), .05)]
    ob += [tube('hs', [(.97, .95, 1.5 + k * .09), (.97, .52 - .05 * (k % 2), 1.5 + k * .09)], .016, TWINE()) for k in range(4)]
    show(ob)


def alttisch(k, steine=False):
    """Zwei Felder breiter Arbeitstisch aus alten Bohlen, abgewetzt und fleckig"""
    q, h = rnd(int(k * 100)), alt(0, k)
    ob = [box('p', (.02 * q.normal(), 1.42 + .012 * q.normal(), (i - 1) * .58), (4.35 + .10 * q.normal(), .13, .56), h, .03) for i in range(3)] + [box('z', (0, 1.25, z), (3.9, .17, .08), alt(0, k * .8), .01) for z in (-.72, .72)]
    ob += [box('bf', (x * 1.88, .68, z * .66), (.19, 1.34, .19), alt(1, k * .9), .03, (z * .05, 0, -x * .03)) for x in (-1, 1) for z in (-1, 1)] + [box('bo', (0, .38, 0), (3.9, .08, 1.1), alt(0, k * .85), .02)]
    return ob


@modell
def kraeutertisch():
    """Arbeitstisch der Heilerin: unten Kiste, Topf und Leinen"""
    show(alttisch(1.02) + [box('ki', (-1.1, .68, 0), (.95, .50, .75), grau(0), .02), box('wa', (1.15, .55, 0), (.85, .22, .65), linen(), .05), box('wb', (1.12, .72, .02), (.75, .14, .58), linen(), .05)] + topf((.15, .43, .05), 1.9, 1, 0))


@modell
def brautisch():
    """Arbeitstisch der Trankmischerin: dunkel, mit Brandflecken, darunter Bauchflasche und Bücher"""
    ru = tri('brand', (.035, .022, .015), .5, 1.8, rough=1)
    ob = alttisch(.66) + [an(lathe('bf', [(.001, 0), (.19, 0), (.001, .004)], ru), (x, 1.487, z)) for x, z in ((.35, .3), (1.5, -.2))]
    ob += [an(lathe('ba', [(.001, 0), (.24, .02), (.33, .26), (.25, .48), (.08, .58), (.08, .70), (.11, .72), (.001, .72)], glas(0)), (1.1, .43, 0)), an(lathe('ko', [(.10, .0), (.13, .03), (.35, .25), (.36, .30), (.12, .03)], korb_stoff()), (1.1, .42, 0))]
    show(ob + [box('bu', (-1.15, .49 + i * .15, .02 * i), (.78 - .06 * i, .14, .58), leather('h%d' % i, CLR[(i + 2) % 5]), .02, (0, .22 * i, 0)) for i in range(4)] + topf((0, .43, 0), 1.7, 2, 1))


korb_stoff = lambda: tri('weide', (.36, .22, .10), .5, 1.5, scale=9, stretch=(1, 7, 1), rough=.9, bump=1, bscale=34)


@modell
def hexentheke():
    """Ladentheke der Trankmischerin, drei Felder breit: dunkle Bohlen, geschnitzter Mond, Kräuterbündel"""
    d, e, g = dw(), alt(0, .72), tri('mond', (.50, .38, .16), .7, 1.3, rough=.5)
    ob = [box('b', (-3.18 + i * .578, 1.15, .62), (.565, 2.15, .09), alt(1, .70 + .05 * (i % 3)), .02) for i in range(12)] + [box('se', (x * 3.45, 1.15, -.02), (.10, 2.15, 1.25), d, .02) for x in (-1, 1)]
    ob += [box('pl', (0, 2.37, z), (7.3, .16, .62), e, .03, (0, 0, .002)) for z in (-.56, .07, .70)] + [box('so', (0, .10, .64), (7.1, .20, .16), d, .02), box('le', (0, 2.18, .68), (7.1, .15, .08), d, .01), box('fa', (0, 1.25, -.15), (6.8, .08, 1.0), e, .01)]
    a0, mo = [k * .2 - 2.0 for k in range(21)], []
    mo = [(.50 * math.cos(a), .50 * math.sin(a)) for a in np.linspace(.9, TAU - .9, 14)] + [(.16 + .36 * math.cos(a), .36 * math.sin(a)) for a in np.linspace(TAU - 1.35, 1.35, 12)]
    o = prism('mo', mo, .05, g, .01)
    o.location = (-.1, 1.18, .69)
    ob += [o] + [an(prism('st', [(.15 * (1 if k % 2 == 0 else .42) * math.cos(k * PI / 5 + PI / 2), .15 * (1 if k % 2 == 0 else .42) * math.sin(k * PI / 5 + PI / 2)) for k in range(10)], .05, g, 0), (x, y, .69)) for x, y in ((.55, 1.55), (.75, .95), (-1.05, 1.5), (-1.3, .9))]
    for i, x in enumerate((-2.9, -2.45, 2.35, 2.85)):
        ob += buendel((x, 2.10, .80), .72, .16, i, 30 + i, 16) + [tube('sn', [(x, 2.12, .80), (x, 2.20, .72)], .02, TWINE())]
    show(ob)


@modell
def auf_krautware():
    """Holzschalen mit Blüten und Wurzeln, in Papier gewickelte Päckchen"""
    ob = []
    for i, (x, z, c) in enumerate(((-.62, .15, (.30, .24, .10)), (-.08, -.15, (.24, .13, .20)), (.45, .20, (.16, .20, .08)))):
        ob += [an(lathe('sa', [(.001, .02), (.15, .02), (.27, .17), (.24, .17), (.001, .08)], alt(0, 1.1)), (x, 0, z)), an(lathe('ge', [(.235, .14), (.14, .20), (.001, .24)], tri('kw%d' % i, c, .5, 1.6, scale=16, rough=1, bump=1)), (x, 0, z))]
    ob += [box('pa', (.85 - .1 * i, .08 + .15 * i, -.35 + .05 * i), (.36, .14, .28), PAPER(), .02, (0, .4 * i, 0)) for i in range(2)] + [tube('sn', [(.66, .155, -.35), (1.04, .155, -.35)], .012, TWINE())]
    show(ob + [an(lathe('lo', [(.001, 0), (.07, .02), (.09, .06), (.07, .07), (.001, .03)], alt()), (.12, .0, .48)), tube('ls', [(.17, .05, .48), (.50, .05, .58)], .02, alt(0))])


@modell
def papierknaeuel():
    """Verworfene Entwürfe auf dem Boden"""
    q, p, ob = rnd(4), PAPER(), []
    for x, z, r in ((-.5, .2, .13), (.05, -.3, .11), (.55, .25, .15)):
        vs, fs = [], []
        o = N.ball('kn', lambda a, d, x=x, z=z, r=r: (x + d.x * r * (1 + .5 * noise.noise(d * 3 + Vector((x, z, 0)) * 9)), r * .9 + d.y * r * (1 + .5 * noise.noise(d * 3.3 + Vector((z, x, 4)) * 9)), z + d.z * r), p)
        ob.append(o)
    show(ob + [box('bl', (.1, .012, .45), (.55, .012, .70), p, 0, (0, .6, .02))] + [box('zi', (.1 + .05 * i, .022, .30 + .09 * i), (.30, .006, .02), INK(), 0, (0, .6, 0)) for i in range(3)])


@modell
def buecherstapel():
    """Schiefer Bücherstapel mit Brille und Kerzenstummel"""
    q, y, ob = rnd(11), 0, []
    for i in range(6):
        h, w = q.uniform(.11, .19), q.uniform(.62, .85)
        a = q.normal() * .22
        ob += [box('bu', (.03 * q.normal(), y + h / 2, .03 * q.normal()), (w, h * .96, w * .74), leather('st%d' % i, [(.20, .06, .04), (.07, .10, .16), (.10, .13, .06), (.26, .17, .07), (.13, .06, .12), (.22, .19, .13)][i]), .02, (0, a, 0))]
        y += h
    show(ob + kerze((.12, y, -.08), .15) + [ring('bi', .07, .010, iron(), (x, y + .01, .15)) for x in (-.16, .01)])


@modell
def stiefel():
    """Abgestellte Reitstiefel, einer umgefallen"""
    l = leather('stiefel', (.10, .05, .025))
    def st():
        return [an(lathe('sc', [(.001, .05), (.13, .05), (.12, .30), (.17, .78), (.19, .92), (.15, .90), (.001, .6)], l), (0, 0, 0)), N.egg((0, .11, .17), (.13, .12, .30), l), box('so', (0, .025, .12), (.24, .05, .58), dw(0), .02)]
    show([group(st(), (-.28, 0, 0), (0, .2, 0), 1), group(st(), (.35, .14, .1), (0, .5, 1.45), 1)])


@modell
def katze():
    """Schwarze Katze, zusammengerollt auf einem Kissen"""
    f, k = tri('katzenfell', (.035, .030, .030), .5, 2.0, scale=9, stretch=(1, 1, 3), rough=.7, bump=.5), tri('kissen', (.30, .24, .15), .7, 1.3, scale=5, rough=1)
    ob = [pil((0, .11, 0), (1.25, .24, 1.05), k, 3)] + [grid('le', lambda u, v: (lambda a, r: ((.30 + r * math.cos(v * TAU)) * math.cos(a) * 1.08, .33 + r * .95 * math.sin(v * TAU), (.30 + r * math.cos(v * TAU)) * math.sin(a) * .92))(-.5 + u * 4.9, .17 * math.sin(min(1, .18 + u * 1.15) * PI * .86) ** .5 + .03), 14, 8, f, wrapv=True)]
    ob += [N.egg((.30, .40, .20), (.15, .13, .15), f, (0, .5, 0)), N.egg((.36, .36, .32), (.07, .055, .06), f)] + [an(lathe('oh', [(.055, 0), (.03, .07), (.001, .12)], f, 6), (.30 + x, .50, .19 - x * .3)) for x in (-.09, .08)]
    show(ob + [tube('sw', [(.36 * math.cos(a), .27, .42 * math.sin(a)) for a in np.linspace(-.9, 1.1, 7)], [.05, .05, .05, .045, .04, .035, .02], f)])
