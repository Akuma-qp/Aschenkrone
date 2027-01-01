# Einzelstücke für die übrigen Häuser in Eichenhain (Maße und Regeln wie in stuben.py; Plan je Haus: einrichtung.js).
from stuben import *

ruß = lambda: tri('russ', (.02, .014, .010), rough=1)
ziegel = lambda: tri('ziegel', (.34, .16, .10), .6, 1.4, scale=4, rough=.9, bump=.5)
mehl = lambda: tri('mehlweiss', (.66, .60, .48), .8, 1.15, rough=1)
glut = lambda p, r=.4, n=7, s=1: [N.egg((p[0] + r * .8 * math.cos(i * 2.4) * (i / n) ** .5, p[1], p[2] + r * .8 * math.sin(i * 2.4) * (i / n) ** .5), (.13, .09, .12), tri('kohle%d' % (i % 2), [(.03, .028, .028), (.34, .07, .015)][i % 2], .5, 1.8, rough=.9)) for i in range(n)]
rahmen = lambda w, h, t, m, y=0, z=0: [box('ra', (s * w / 2, y, z), (t, h + t, t), m, .01) for s in (-1, 1)] + [box('ra', (0, y + s * h / 2, z), (w, t, t), m, .01) for s in (-1, 1)]


def laib(p, r=.2, n=0, a=0):
    """Brote: 0 rund mit Kreuzschnitt, 1 länglich, 2 flacher Fladen"""
    m, s = tri('laib%d' % n, [(.36, .17, .05), (.44, .23, .08), (.50, .30, .12)][n], .55, 1.5, scale=5, rough=.85, bump=.5), mehl()
    if n == 1:
        return [N.egg(p, (r * 1.7, r * .7, r * .75), m, (0, a, 0))] + [N.egg((p[0] + k * r * .8 * math.cos(a), p[1] + r * .58, p[2] - k * r * .8 * math.sin(a)), (r * .12, r * .1, r * .45), s, (0, a + .5, 0)) for k in (-1, 0, 1)]
    k = (.75, 0, .32)[n]
    return [N.egg(p, (r * 1.1, r * k, r * 1.1), m, (0, a, 0))] + [box('sc', (p[0], p[1] + r * k * .93, p[2]), (r * 1.1, r * .08, r * .12), s, 0, (0, a + b, 0)) for b in (.4, 1.97)]


def schild(p, r=.55, c=(.30, .06, .05), rot=(0, 0, 0), k=1):
    """Runder Holzschild mit Eisenrand, Vorderseite nach +Z"""
    m = tri('schild%d' % int(c[0] * 100 + c[2] * 1000), c, .6, 1.4, scale=5, stretch=(1, 6, 1), rough=.8, bump=.5)
    o = [turned(lathe('sb', [(.001, .05), (r * .6, .035), (r, 0), (r, -.05), (.001, -.03)], m)), turned(lathe('sr', [(r * .94, .035), (r * 1.03, .02), (r * 1.03, -.05)], iron())), N.egg((0, 0, .05), (r * .24, r * .24, r * .2), steel('bu'))]
    o += [box('sp', (0, 0, .03), (r * .12, r * 1.9, .03), iron(), 0)]
    return [group(o, p, rot, k)]


def schwert(p, l=1.5, rot=(0, 0, 0), k=1):
    """Schwert, Spitze nach unten, Ursprung an der Parierstange"""
    s = steel('klinge2')
    o = [prism('kl', [(-.07, 0), (.07, 0), (.05, -l * .88), (0, -l), (-.05, -l * .88)], .03, s, .005), box('pa', (0, .03, 0), (.42, .07, .08), BRASS(), .01), tube('gr', [(0, .06, 0), (0, .36, 0)], .04, leather('griffl', (.13, .05, .03))), N.egg((0, .41, 0), (.07, .07, .06), BRASS())]
    return [group(o, p, rot, k)]


def laterne(p, k=1.0):
    e = iron()
    o = [box('f', (0, .03, 0), (.34, .06, .34), e, .01), box('d', (0, .50, 0), (.36, .05, .36), e, .01), an(lathe('h', [(.17, .52), (.05, .64), (.001, .64)], e, 6), (0, 0, 0)), ring('b', .10, .014, e, (0, .72, 0))] + [box('s', (x * .14, .27, z * .14), (.03, .44, .03), e, 0) for x in (-1, 1) for z in (-1, 1)] + [an(lathe('w', [(.001, .06), (.06, .06), (.06, .22), (.001, .22)], wachs()), (0, 0, 0))] + flame((0, .22, 0), .18, .05, 1, 0)
    return [group(o, p, (0, 0, 0), k)]


def muenzen(p, n=3, seed=1, r=.055):
    q, g = rnd(seed), tri('muenze', (.60, .42, .12), rough=.3)
    return [an(lathe('mz', [(.001, 0), (r, 0), (r, h), (.001, h)], g, 8), (p[0] + .14 * (i % 3) + .02 * q.normal(), p[1], p[2] + .14 * (i // 3))) for i in range(n) for h in (.03 + .05 * int(q.integers(0, 5)),)]


# ---------------------------------------------------------------- Bäcker
@modell
def steinofen():
    """Großer gemauerter Backofen, zwei Felder breit, darunter Brennholz"""
    z, s, q = ziegel(), stein('bruch', .85), rnd(3)
    ob = [box('so', (x * 1.85, .72, -.1), (1.1, 1.44, 2.2), s, .06) for x in (-1, 1)] + [box('pl', (0, 1.52, -.05), (4.8, .20, 2.35), stein('platte', .7), .05), box('rw', (0, .7, -1.0), (2.8, 1.4, .2), ruß(), 0)]
    ob += [N.ball('ku', lambda a, d: (d.x * 2.15, 1.60 + max(0, d.y) * 1.75, -.25 + d.z * (1.0 if d.z > 0 else .92)), tri('lehm', (.46, .33, .21), .7, 1.25, scale=4, rough=1, bump=.6))]
    ob += [box('zb', (.74 * math.cos(t), 1.64 + .74 * math.sin(t), .74), (.28, .20, .30), z, .03, (0, 0, t)) for t in np.linspace(.08, PI - .08, 10)]
    l = prism('lo', [(-.62, 1.6), (.62, 1.6)] + [(.62 * math.cos(t), 1.62 + .62 * math.sin(t)) for t in np.linspace(0, PI, 9)], .06, ruß(), 0)
    l.location = (0, 0, .74)
    ob += [l] + flame((-.15, 1.62, .78), .42, .34, 3, 3) + [box('sh', (.95, 2.95, -.85), (.95, 1.9, .65), z, .04), box('sr', (.95, 3.95, -.85), (1.1, .16, .8), s, .03)]
    lg = wood('scheit', (.6, .5, .4), 2)
    for r in range(4):
        for i in range(9 - r % 2):
            ob.append(tube('sc', [(-1.1 + i * .27 + (r % 2) * .13, .14 + r * .23, -.85), (-1.1 + i * .27 + (r % 2) * .13, .14 + r * .23, .55 + .15 * q.random())], .125, lg))
    ob += laib((-1.55, 1.78, .55), .25, 0) + laib((-1.05, 1.74, .80), .17, 1, .3) + laib((1.6, 1.78, .5), .25, 0, .5) + laib((1.25, 1.72, .85), .17, 1, -.4)
    show(ob)


@modell
def regal_brot():
    """Schräges Auslageregal mit verschiedenen Broten, Körben und einem Brett Brezeln"""
    m, ob = alt(1, 1.05), []
    ob += gestell(3.6, m) + [box('d', (0, 3.64, -.78), (2.46, .10, .96), alt(0, .9), .03)]
    for i, y in enumerate((.55, 1.55, 2.55)):
        ob += [box('b', (0, y, -.76), (2.1, .08, .95), alt(0), .01, (.16, 0, 0)), box('le', (0, y, -.28), (2.1, .16, .05), alt(0, .9), .01)]
        for k in range((4, 5, 4)[i]):
            x = -.78 + k * (1.56 / (3, 4, 3)[i])
            for j in range(2):
                ob += laib((x, y + .24 - .14 * j, -1.0 + .40 * j), (.21, .15, .20)[i], (0, 1, 2)[i], .9 * i + .3 * k) if i != 1 else laib((x, y + .22 - .14 * j, -1.0 + .40 * j), .15, 1, PI / 2)
    b = tri('brezel', (.34, .13, .035), .6, 1.4, rough=.35)
    ob += korb((-.55, 3.69, -.7), .40, .35) + [o for k in range(3) for o in laib((-.72 + .17 * k, 4.05, -.72 + .1 * (k % 2)), .15, 1, .5 * k)]
    show(ob + [ring('bz', .15, .045, b, (.35 + .27 * k, 3.86, -.55 - .1 * k)) for k in range(3)])


@modell
def backtrog():
    """Knettrog mit Teig, bemehlter Platte, Nudelholz und Mehlschaufel (zwei Felder breit)"""
    m, t = alt(0, 1.15), tri('teig', (.70, .58, .40), .85, 1.12, scale=3, rough=.8, bump=.2)
    ob = alttisch(1.15)
    w = [(-1, .0), (-1.2, .52), (1.2, .52), (1, 0)]
    ob += [box('tb', (-1.05, 1.56, -.05), (1.75, .08, .85), m, .01)] + [box('ts', (-1.05, 1.76, -.05 + s * .50), (2.0, .46, .08), m, .01, (s * .25, 0, 0)) for s in (-1, 1)] + [box('te', (-1.05 + s * .95, 1.76, -.05), (.08, .46, 1.0), m, .01, (0, 0, -s * .2)) for s in (-1, 1)]
    ob += [N.ball('tg', lambda a, d: (-1.05 + d.x * .78 * (1 + .06 * math.sin(a * 3)), 1.72 + d.y * .30, -.05 + d.z * .42), t)]
    ob += [an(lathe('me', [(.72, 0), (.5, .012), (.001, .016)], mehl()), (.95, 1.487, .1))] + [N.egg((.55 + .42 * (i % 3), 1.56, -.22 + .42 * (i // 3)), (.17, .10, .16), t) for i in range(5)]
    ob += [tube('nh', [(1.35, 1.58, .62), (1.95, 1.58, .05)], .085, alt(0, 1.3)), tube('ng', [(1.25, 1.58, .715), (2.05, 1.58, -.045)], .035, alt())]
    show(ob + korb((1.1, .43, 0), .45, .5) + [box('sa', (-.5, .72, 0), (.9, .55, .7), tri('sack', (.42, .32, .19), .7, 1.25, scale=6, rough=1, bump=.8, bscale=50), .15)])


@modell
def mehlsaecke():
    """Liegende Mehlsäcke übereinander, der vorderste offen mit Schaufel, dazu ein Sieb"""
    s, ob = tri('leinsack', (.52, .43, .29), .75, 1.2, scale=6, rough=1, bump=.7, bscale=50), []
    for x, y, z, a in ((-.55, .25, -.62, .06), (.55, .25, -.62, -.08), (-.02, .66, -.62, .1)):
        ob += [pil((x, y, z), (1.05, .46, .95), s, int(5 + x * 3), (0, a, 0), wob=.04)]
    ob += [an(lathe('of', [(.001, 0), (.44, .02), (.50, .35), (.44, .78), (.50, .90), (.54, .84), (.50, .92), (.40, .80)], s), (-.45, 0, .38)), an(lathe('mh', [(.42, .74), (.2, .86), (.001, .92)], mehl()), (-.45, 0, .38))]
    ob += [box('sf', (-.38, .96, .42), (.24, .04, .32), alt(0, 1.2), .02, (-.6, .3, 0)), tube('sg', [(-.34, 1.0, .34), (-.16, 1.30, .05)], .035, alt())]
    ob += [an(lathe('si', [(.46, 0), (.46, .20), (.43, .20), (.43, .03), (.001, .03)], alt(0, 1.2), 14), (.55, .30, .42), (1.15, 0, -.2))]
    show(ob)


@modell
def schiesser():
    """Brotschieber und Ofenhaken, an die Wand gelehnt"""
    ob = []
    for x, h, w in ((-.5, 4.1, .55), (.05, 3.7, .42)):
        ob += [tube('st', [(x, .05, .55), (x + .05, h - .6, .10)], .045, alt()), box('bl', (x + .06, h - .25, .07), (w, .85, .05), alt(1, 1.15), .06, (-.12, 0, 0))]
    show(ob + [tube('ha', [(.5, .05, .45), (.55, 3.3, .1), (.68, 3.4, .1), (.70, 3.2, .1)], .03, rost())] + [tube('bs', [(.85, .05, .3), (.82, 2.6, .08)], .035, alt()), an(lathe('bo', [(.10, .9), (.20, .2), (.22, 0), (.001, 0)], tri('reisig', (.28, .18, .08), .5, 1.6, scale=10, stretch=(6, 1, 6), rough=1, bump=1)), (.845, .0, .30))])


@modell
def auf_backwaren():
    """Auslage: Brotkorb, Küchlein auf einem Brett, kleine Waage und Leinentuch"""
    ob = korb((-.72, 0, 0), .46, .30) + laib((-.86, .38, .02), .22, 0) + laib((-.55, .36, .12), .18, 0, 1) + laib((-.68, .38, -.22), .15, 1, .4)
    ob += [solid(grid('tu', lambda u, v: (-.05 + u * 1.15, .015 + .02 * math.sin(u * 9) * math.sin(v * 8), -.48 + v * .95), 8, 7, linen()), .012), box('br', (.5, .06, 0), (.85, .06, .60), alt(0, 1.25), .01)]
    k = tri('kuchen', (.46, .24, .09), .6, 1.4, rough=.6)
    b = tri('beere', (.28, .03, .06), .6, 1.6, rough=.15)
    ob += [o for i in range(6) for o in (an(lathe('kk', [(.001, 0), (.09, 0), (.13, .10), (.09, .15), (.001, .15)], k, 9), (.24 + .26 * (i % 3), .09, -.14 + .28 * (i // 3))), N.egg((.24 + .26 * (i % 3), .25, -.14 + .28 * (i // 3)), (.05, .035, .05), b))]
    show(ob)


# ---------------------------------------------------------------- Schmiedin
@modell
def esse():
    """Gemauerte Esse mit Rauchfang, glühender Kohle und großem Blasebalg (zwei Felder breit)"""
    s, q, ob = stein('bruch', .8), rnd(5), []
    for r in range(4):
        for i in range(5):
            x = -2.0 + i * .68 + (r % 2) * .15
            ob.append(box('st', (x, .20 + r * .385, .0), (.66, .375, 2.1 + .07 * q.random()), s, .06))
    ob += [box('ra', (-.62, 1.70, z), (3.5, .22, .22), stein('platte', .65), .04) for z in (-.95, .95)] + [box('ra', (x, 1.70, 0), (.24, .22, 1.9), stein('platte', .65), .04) for x in (-2.25, 1.0)]
    ob += [box('bt', (-.62, 1.62, 0), (3.1, .08, 1.8), ruß(), 0)] + glut((-.7, 1.72, 0), .95, 22) + flame((-.7, 1.74, -.05), .75, .38, 4, 6)
    h = lambda u, v: (lambda w, d: (-.62 + w * (-1, 1, 1, -1, -1)[int(round(u * 4))], 2.75 + v * 1.45, -.25 + d * (1, 1, -1, -1, 1)[int(round(u * 4))] - .30 * v))(1.65 - .95 * v, .95 - .55 * v)
    ob += [grid('fa', h, 5, 2, tri('blechruss', (.06, .055, .055), .5, 1.8, scale=3, rough=.6, metal=.4), raw=True), box('sr', (-.62, 4.45, -.55), (1.45, .6, .85), s, .05), box('fr', (-.62, 2.75, .70), (3.4, .14, .08), iron(), .01)]
    ob += [tube('ha', [(-2.1, 1.75, .85), (-2.1, 2.8, .68)], .05, iron()), tube('ha', [(.85, 1.75, .85), (.85, 2.8, .68)], .05, iron())]
    l = leather('balg', (.17, .07, .035))
    ob += [an(prism('bb', [(0, -.1), (.5, -.55), (1.25, -.50), (1.35, 0), (1.25, .50), (.5, .55), (0, .1)], .07, alt(0), .01), (1.05, y, 0), (PI / 2, 0, t)) for y, t in ((1.45, 0), (1.62, .36))]
    ob += [N.ball('bl', lambda a, d: (1.85 + d.x * .62, 1.68 + d.x * .17 + d.y * (.16 + .15 * (d.x + 1) / 2) * (1 + .10 * math.sin(a * 9)), d.z * .52), l), tube('du', [(1.15, 1.55, 0), (.65, 1.68, 0)], [.10, .05], rost()), tube('he', [(2.2, 1.95, 0), (2.25, 2.55, .2), (2.1, 2.7, .9)], .04, alt()), box('bo', (1.85, .7, 0), (.16, 1.4, .8), alt(), .03), box('bo', (1.85, .06, 0), (1.0, .12, 1.0), alt(0), .03)]
    show(ob)


@modell
def loeschtrog():
    """Eichenzuber mit Wasser zum Abschrecken, darin ein Schwert und eine Zange"""
    m = alt(1, .8)
    ob = [box('da', (.72 * math.cos(a), .62, .72 * math.sin(a)), (.10, 1.24, .30), m, .02, (0, -a, 0)) for a in np.linspace(0, TAU, 16, endpoint=False)] + [an(lathe('re', [(.79, y), (.81, y + .06), (.79, y + .12)], rost()), (0, 0, 0)) for y in (.20, .90)]
    ob += [an(lathe('wa', [(.70, 1.08), (.001, 1.08)], water((.05, .08, .08))), (0, 0, 0))] + schwert((.18, 1.85, .05), 1.4, (0, .5, .22)) + [tube('za', [(-.35, .95, .2), (-.42, 1.5, .28), (-.62, 2.1, .45)], .03, iron()), tube('za', [(-.35, .95, .2), (-.50, 1.5, .24), (-.46, 2.1, .30)], .03, iron())]
    show(ob)


@modell
def kohlekiste():
    """Bretterkiste voll Kohle mit Schaufel"""
    m, q = alt(0, .7), rnd(4)
    k = tri('kohlen', (.030, .028, .030), .5, 2.2, scale=7, rough=.5, bump=.8)
    ob = [box('b', (0, .22 + i * .27, s * .85), (2.1, .25, .08), m, .02) for i in range(3) for s in (-1, 1)] + [box('b', (s * 1.02, .22 + i * .27, 0), (.08, .25, 1.65), alt(2, .7), .02) for i in range(3) for s in (-1, 1)] + [box('e', (x * 1.02, .48, z * .85), (.16, .95, .16), iron(), .01) for x in (-1, 1) for z in (-1, 1)]
    ob += [box('bo', (0, .5, 0), (1.95, .3, 1.6), k, .05)] + [box('ko', (q.uniform(-.85, .85), .74 + .16 * q.random(), q.uniform(-.62, .62)), tuple(q.uniform(.18, .36, 3)), k, .05, tuple(q.uniform(0, 3, 3))) for _ in range(20)]
    show(ob + [tube('sg', [(.25, .95, .2), (.95, 2.2, -.45)], .045, alt()), box('sb', (.10, .86, .32), (.50, .05, .55), rost(), .02, (.5, .6, 0))])


@modell
def waffenregal():
    """Ständer mit fertigen Klingen, zwei Äxten und einem Schild"""
    m = alt(0, .85)
    ob = [box('p', (x * 1.05, 1.5, -.85), (.14, 3.0, .16), alt(1, .85), .02) for x in (-1, 1)] + [box('q', (0, y, -.85), (2.2, .16, .14), m, .02) for y in (1.25, 2.55)] + [box('f', (0, .10, -.65), (2.3, .20, .9), m, .03)]
    ob += [o for i, x in enumerate((-.78, -.42, -.06)) for o in schwert((x, 2.52, -.70), 1.75 + .1 * (i % 2), (.06, 0, .02 * i))]
    for x in (.36, .74):
        ob += [tube('as', [(x, .2, -.55), (x, 3.0, -.78)], .045, alt()), prism('ab', [(.02, .22), (.34, .34), (.42, 0), (.34, -.30), (.02, -.14)], .05, steel('axt'), .01)]
        ob[-1].location = (x, 2.72, -.75)
    show(ob + schild((.0, .78, -.28), .56, (.10, .14, .20), (-.22, 0, 0)))


@modell
def auf_schmied():
    """Werkbank der Schmiedin: Hufeisen, Zange, Hämmer und eine halb fertige Klinge"""
    e, s = rost(), steel('roh')
    ob = []
    for i in range(3):
        ob += [tube('hu', [(-.80 + .1 * i + .17 * math.sin(t), .05 + .07 * i, .15 - .1 * i - .20 * math.cos(t)) for t in np.linspace(-2.6, 2.6, 11)], .035, e)]
    ob += [box('hk', (.05, .10, -.25), (.20, .18, .44), iron(), .03, (0, .4, 0)), tube('hs', [(.05, .10, -.25), (.75, .07, -.55)], .04, alt()), prism('kl', [(0, -.07), (1.15, -.05), (1.35, 0), (1.15, .05), (0, .07)], .03, s, .005)]
    ob[-1].location, ob[-1].rotation_euler = (-.35, .04, .42), (PI / 2, 0, .06)
    show(ob + [box('wl', (.95, .08, .05), (.42, .16, .30), stein('wetz', .8), .03, (0, .3, 0)), tube('fl', [(-.62, .04, .55), (.15, .04, .62)], [.045, .03], s)])


# ---------------------------------------------------------------- Wache
@modell
def zelle():
    """Arrestzelle in der Ecke, zwei mal zwei Felder (Ursprung in der Mitte): Gitter vorn und links, Strohlager, Eimer, Ketten"""
    e, q = rost(), rnd(7)
    ob = [box('sw', (0, .16, 2.3), (4.7, .32, .3), stein('bruch', .8), .05), box('sw', (-2.3, .16, 0), (.3, .32, 4.7), stein('bruch', .8), .05)]
    ob += [tube('gi', [(x, .3, 2.3), (x, 3.3, 2.3)], .055, e) for x in np.linspace(-2.1, 2.25, 11)] + [tube('gi', [(-2.3, .3, z), (-2.3, 3.3, z)], .055, e) for z in np.linspace(-2.2, 1.9, 10)]
    ob += [o for y in (.45, 1.75, 3.25) for o in (box('qu', (0, y, 2.3), (4.7, .12, .09), e, .01), box('qu', (-2.3, y, 0), (.09, .12, 4.7), e, .01))] + [box('pf', (-2.3, 1.75, 2.3), (.24, 3.5, .24), alt(1, .7), .03)]
    ob += rahmen(1.45, 2.85, .13, iron(), 1.8, 2.34) + [box('sl', (.62, 1.7, 2.45), (.34, .46, .16), iron(), .03), box('sh', (.62, 1.68, 2.535), (.05, .12, .02), ruß(), 0)]
    ob += [tube('wk', [(1.0, 2.3, -2.38), (.95, 1.6, -2.28), (.85, 1.3, -2.25)], .035, e), ring('ks', .12, .03, e, (.85, 1.15, -2.24)), tube('wk', [(1.7, 2.3, -2.38), (1.72, 1.7, -2.28), (1.78, 1.3, -2.25)], .035, e), ring('ks', .12, .03, e, (1.78, 1.15, -2.24))]
    st = tri('stroh', (.46, .34, .13), .6, 1.4, scale=10, stretch=(1, 6, 1), rough=1, bump=1)
    ob += [N.ball('sl', lambda a, d: (-.6 + d.x * 1.35 * (1 + .08 * math.sin(a * 7)), .03 + max(0, d.y) * .34, -1.2 + d.z * .85), st)] + [tube('ha', [(x, .08, z), (x + .5 * math.cos(a), .10, z + .5 * math.sin(a))], .018, st) for x, z, a in q.uniform((-1.9, -1.9, 0), (1.9, 1.8, 6), (22, 3))]
    ob += [solid(grid('de', lambda u, v: (-1.3 + u * 1.2, .36 + .05 * math.sin(u * 8 + v * 5) - .25 * abs(v - .5) ** 2, -1.7 + v * 1.0), 7, 6, tri('graudecke', (.20, .18, .15), .7, 1.3, rough=1)), .03)]
    ob += [an(lathe('ei', [(.001, .04), (.24, .04), (.32, .56), (.28, .56), (.22, .1), (.001, .1)], alt(1, .8), 12), (1.5, 0, .2)), an(lathe('kr', [(.001, 0), (.15, 0), (.20, .18), (.11, .38), (.13, .46), (.001, .3)], ton(1)), (.5, .0, -.5))]
    show(ob)


@modell
def speere():
    """Ständer mit Hellebarden und zwei Schilden der Stadtwache"""
    m = alt(0, .8)
    ob = [box('f', (0, .12, -.78), (2.2, .24, .75), m, .03), box('q', (0, 2.15, -.95), (2.2, .16, .30), m, .02)] + [box('p', (x * 1.0, 1.1, -.95), (.15, 2.2, .18), alt(1, .8), .02) for x in (-1, 1)]
    for i, x in enumerate((-.75, -.30, .18, .66)):
        h = 4.1 + .12 * (i % 2)
        ob += [tube('sc', [(x, .2, -.72), (x, h - .5, -.90)], .045, alt()), prism('sp', [(-.02, 0), (-.09, .12), (0, .62), (.09, .12), (.02, 0)], .03, steel('sp'), .005)]
        ob[-1].location = (x, h - .55, -.90)
        if i % 2:
            ob += [prism('be', [(.03, .10), (.34, .26), (.40, -.05), (.30, -.26), (.03, -.10)], .035, steel('sp'), .005)]
            ob[-1].location = (x, h - .72, -.90)
    show(ob + schild((-.52, .80, -.28), .56, (.11, .15, .26), (-.2, 0, 0)) + schild((.58, .80, -.30), .56, (.11, .15, .26), (-.2, 0, 0)))


@modell
def auf_wache():
    """Würfelspiel, Laterne, Schlüsselbund, Brotzeit und Wachbuch"""
    w = tri('wuerfel', (.66, .58, .42), rough=.5)
    ob = laterne((-.85, 0, -.35), 1.15) + [box('wu', (.02 + .2 * i, .06, .30 - .15 * i), (.12, .12, .12), w, .02, (0, .5 * i + .2, 0)) for i in range(3)] + [an(lathe('be', [(.13, 0), (.16, .26), (.13, .26), (.11, .03), (.001, .03)], leather('becher', (.17, .08, .04))), (-.30, .14, .35), (0, 0, 1.45))]
    ob += krug((.35, 0, -.35), .95) + foliant((.85, 0, .15), .78, .58, -.25) + [an(ring('sb', .13, .014, iron()), (-.75, .02, .45), (PI / 2, 0, 0))] + [box('sl', (-.62 + .07 * i, .03, .58 - .1 * i), (.30, .02, .045), rost(), 0, (0, .5 - .5 * i, 0)) for i in range(3)]
    show(ob + laib((-.35, .09, -.35), .14, 0))


@modell
def sturmglocke():
    """Alarmglocke am Wandarm mit Zugseil"""
    b = tri('glocke', (.38, .23, .08), .6, 1.5, rough=.35, metal=.7)
    ob = [box('br', (0, 3.5, .06), (.26, .95, .12), alt(1, .8), .02), box('ar', (0, 3.8, .55), (.14, .16, 1.0), alt(2, .8), .02), tube('st', [(0, 3.15, .12), (0, 3.72, .65)], .05, alt())]
    ob += [an(lathe('gl', [(.34, 0), (.30, .10), (.22, .32), (.17, .48), (.08, .56), (.001, .58)], b), (0, 3.05, .8)), N.egg((0, 3.04, .8), (.08, .09, .08), iron()), tube('se', [(0, 3.0, .8), (.03, 2.0, .78), (0, 1.45, .8)], .022, TWINE()), N.egg((0, 1.42, .8), (.05, .08, .05), TWINE()), tube('ha', [(0, 3.62, .8), (0, 3.75, .8)], .04, iron())]
    show(ob)


# ---------------------------------------------------------------- Abenteurergilde
def horn(p, k=1.0, s=1, c=(.50, .42, .28)):
    return [tube('ho', [(p[0], p[1], p[2]), (p[0] + s * .35 * k, p[1] + .15 * k, p[2] + .05), (p[0] + s * .55 * k, p[1] + .55 * k, p[2] + .15 * k), (p[0] + s * .45 * k, p[1] + .95 * k, p[2] + .30 * k)], [.13 * k, .11 * k, .07 * k, .012], tri('horn', c, .5, 1.6, scale=6, rough=.5, bump=.5))]


@modell
def trophaee():
    """Drachenschädel auf einer Eichentafel, darunter gekreuzte Klingen (hängt an der Wand)"""
    b, d = tri('drachenbein', (.56, .48, .33), .6, 1.35, scale=5, rough=.7, bump=.5), ruß()
    ob = [an(prism('ta', [(-.85, .75), (.85, .75), (.95, .2), (.6, -.75), (0, -1.05), (-.6, -.75), (-.95, .2)], .12, dw(), .03), (0, 3.2, .06))]
    ob += [N.egg((0, 3.35, .38), (.44, .34, .42), b), N.egg((0, 3.15, .88), (.30, .22, .52), b), N.egg((0, 2.86, .70), (.24, .09, .55), b), N.egg((0, 3.2, 1.36), (.20, .13, .12), b)]
    ob += [N.egg((s * .24, 3.42, .62), (.12, .10, .10), d) for s in (-1, 1)] + [N.egg((s * .09, 3.27, 1.42), (.04, .04, .05), d) for s in (-1, 1)]
    ob += [an(lathe('zh', [(.045, 0), (.02, -.14), (.001, -.20)], tri('zahn', (.66, .60, .46), rough=.4), 5), (s * (.20 - .03 * i), 3.02, .72 + .18 * i)) for s in (-1, 1) for i in range(4)]
    ob += horn((.30, 3.55, .30), 1.0, 1) + horn((-.30, 3.55, .30), 1.0, -1)
    show(ob + schwert((.85, 2.72, .12), 1.7, (0, 0, -1.05)) + schwert((-.85, 2.72, .17), 1.7, (0, 0, 1.05)))


@modell
def gildentheke():
    """Theke der Gilde, zwei Felder breit: Auftragsbuch, Siegel, Münzsäckel, Kopfgeld und Wappen mit Greifenkralle"""
    d = dw()
    ob = [box('b', (-2.05 + i * .585, 1.15, .62), (.57, 2.15, .09), alt(1, .80 + .05 * (i % 2)), .02) for i in range(8)] + [box('se', (x * 2.3, 1.15, -.02), (.10, 2.15, 1.25), d, .02) for x in (-1, 1)]
    ob += [box('pl', (0, 2.37, 0), (4.85, .16, 1.9), alt(0, .85), .04), box('so', (0, .10, .64), (4.7, .20, .16), d, .02), box('le', (0, 2.18, .68), (4.7, .15, .08), d, .01)] + [box('ei', (x, 1.15, .68), (.14, 2.0, .03), rost(), .01) for x in (-1.5, 1.5)]
    ob += schild((0, 1.25, .76), .62, (.30, .06, .05)) + [o for s in (-1, 1) for o in schwert((s * .75, 1.75, .74), 1.2, (0, 0, -s * .8))]
    ob += foliant((-.35, 2.46, .1), 1.05, .72, .1) + [tube('fe', [(.10, 2.55, .05), (.35, 3.10, -.15)], [.008, .05], linen()), an(lathe('ti', [(.001, 0), (.10, 0), (.11, .11), (.05, .15), (.001, .15)], tri('tintglas', (.02, .03, .06), rough=.06, Coat_Weight=1)), (.45, 2.46, -.2))]
    ob += [N.egg((1.05 + .32 * i, 2.62, -.25 + .1 * i), (.20, .18, .18), leather('beutel%d' % i, [(.20, .10, .04), (.12, .07, .04)][i])) for i in range(2)] + [an(lathe('bz', [(.05, 0), (.10, .10), (.001, .06)], leather('beutel0', (.20, .10, .04))), (1.05 + .32 * i, 2.78, -.25 + .1 * i)) for i in range(2)] + muenzen((1.1, 2.46, .25), 6, 3)
    ob += [box('zt', (-1.5 + .2 * i, 2.465 + .01 * i, .2 - .15 * i), (.5, .01, .68), PAPER(), 0, (0, .3 * i - .2, 0)) for i in range(3)] + [an(lathe('sg', [(.001, 0), (.07, 0), (.05, .06), (.035, .16), (.06, .24), (.001, .27)], BRASS()), (-1.95, 2.46, -.3))] + kerze((-2.1, 2.46, .25), .3)
    show(ob)


@modell
def regal_reise():
    """Regal für Abenteurer: Rucksäcke, Seile, Laternen, Schlafrollen, Kletterhaken"""
    m = alt(1, .9)
    ob = gestell(3.7, m) + [brett(y) for y in (.40, 1.50, 2.60)] + [box('d', (0, 3.74, -.78), (2.46, .10, .96), alt(0, .85), .03)]
    l, l2, w = leather('ruck', (.20, .10, .045)), leather('ruck2', (.12, .09, .05)), tri('rollwolle', (.24, .20, .14), .7, 1.3, scale=6, rough=1)
    for x, c in ((-.52, l), (.48, l2)):
        ob += [pil((x, 1.98, -.68), (.78, .80, .50), c, 3, wob=.03), box('kl', (x, 2.20, -.42), (.68, .34, .05), c, .03, (-.15, 0, 0)), box('sc', (x, 2.02, -.38), (.09, .12, .04), BRASS(), .01)] + [tube('ro', [(x - .42, 2.50, -.68), (x + .42, 2.50, -.68)], .13, w)]
    ob += laterne((-.72, 2.65, -.62), 1.1) + laterne((-.25, 2.65, -.70), .95) + [an(ring('se', .22, .05, TWINE(), (0, 0, 0)), (.45, 2.72 + .09 * i, -.62), (PI / 2, 0, .3 * i)) for i in range(4)]
    ob += [tube('rl', [(-.75 + .42 * (i % 4) + .2 * (i // 4), .64 + .33 * (i // 4), -1.05), (-.75 + .42 * (i % 4) + .2 * (i // 4), .64 + .33 * (i // 4), -.38)], .19, [w, tri('rollrot', (.28, .08, .06), rough=1), tri('rollgruen', (.13, .18, .09), rough=1)][i % 3]) for i in range(7)]
    show(ob + [tube('kh', [(1.28, 3.3, -.45), (1.28, 2.3, -.45)], .035, alt()), tube('kp', [(1.28, 3.28, -.75), (1.28, 3.36, -.45), (1.28, 3.24, -.1)], [.015, .05, .015], iron())])


@modell
def gildentafel():
    """Große runde Tafel, zwei mal zwei Felder (Ursprung in der Mitte): Lagekarte, Dolch, Krüge, Kerzen"""
    o = alt(0, .95)
    ob = [an(lathe('pl', [(.001, 1.50), (1.95, 1.50), (2.0, 1.44), (1.95, 1.34), (.001, 1.34)], o, 24), (0, 0, 0)), an(lathe('re', [(2.0, 1.36), (2.03, 1.42), (2.0, 1.48)], iron(), 24), (0, 0, 0)), an(lathe('fu', [(.55, 1.34), (.30, 1.1), (.34, .5), (.55, .22)], alt(1, .8), 10), (0, 0, 0))] + [box('kr', (0, .12, 0), (2.9, .24, .32), alt(0, .8), .05, (0, a, 0)) for a in (.78, 2.36)]
    k = landkarte(1.9, 1.25, False, (.62, .35), .45)
    ob += [an(k, (-.15, 1.52, .1), (-PI / 2, 0, .2)), group(schwert((0, 0, 0), .55), (.28, 1.98, .15), (0, .4, .12), 1)] + krug((-1.35, 1.5, .55), 1) + krug((1.3, 1.5, -.7), 1) + krug((.9, 1.5, 1.2), .9)
    ob += kerze((-.4, 1.5, -1.25), .34) + kerze((-.15, 1.5, -1.35), .2) + teller((1.35, 1.5, .35), True) + laib((1.35, 1.66, .35), .17, 0) + muenzen((-1.1, 1.5, -.75), 5, 9) + [an(lathe('fi', [(.001, 0), (.06, 0), (.03, .08), (.05, .15), (.001, .19)], tri('figur%d' % (i % 2), [(.30, .05, .04), (.08, .12, .24)][i % 2], rough=.5), 7), (x, 1.53, z)) for i, (x, z) in enumerate(((-.6, .2), (-.3, -.1), (.05, .35), (-.75, -.15)))]
    show(ob)


@modell
def ohrensessel():
    """Abgewetzter Lehnstuhl mit Strickzeug und Wolldecke"""
    s, m = tri('bezug', (.19, .15, .24), .7, 1.35, scale=5, rough=1, bump=.4), dw()
    ob = [pil((0, .80, .08), (1.20, .42, 1.15), s, 4), pil((0, 1.75, -.55), (1.32, 1.75, .42), s, 6, (-.12, 0, 0))] + [pil((x * .74, 1.10, .0), (.32, .72, 1.25), s, 5) for x in (-1, 1)] + [pil((x * .72, 2.05, -.35), (.26, .95, .62), s, 5, (0, x * -.3, 0)) for x in (-1, 1)]
    ob += [box('ra', (0, .50, .0), (1.5, .22, 1.3), m, .03)] + [tube('be', [(x * .62, .45, z * .52), (x * .70, 0, z * .60)], [.08, .05], m) for x in (-1, 1) for z in (-1, 1)]
    w = tri('strick', (.42, .12, .09), .6, 1.4, scale=14, rough=1, bump=.8)
    ob += [solid(grid('st', lambda u, v: (-.42 + u * .55, 1.04 + .03 * math.sin(v * 9) - .55 * max(0, v - .55), .05 + v * .85), 6, 8, w), .035), N.egg((.38, 1.13, .32), (.16, .15, .16), w)] + [tube('na', [(-.45, 1.12, .0), (.30, 1.22, .12)], .012, steel('nadel')), tube('na', [(-.35, 1.13, .15), (.35, 1.18, -.05)], .012, steel('nadel'))]
    show(ob)


# ---------------------------------------------------------------- Händlerin Greta
@modell
def regal_stoff():
    """Regal voller Stoffballen in gedeckten Farben"""
    m, q, ob = alt(1, 1), rnd(8), []
    ob += gestell(3.6, m) + [brett(y) for y in (.35, 1.40, 2.45)] + [box('d', (0, 3.64, -.78), (2.46, .10, .96), alt(0, .85), .03)]
    C = [(.33, .08, .07), (.10, .15, .26), (.38, .26, .08), (.14, .20, .11), (.24, .11, .22), (.44, .36, .24), (.09, .20, .20)]
    for r, y in enumerate((.35, 1.40, 2.45)):
        for i in range(7):
            x, yy = -.72 + (i % 4) * .48 + .24 * (i // 4), y + .25 + .36 * (i // 4)
            c = int(q.integers(0, 7))
            ob += [turned(lathe('ba', [(.001, -.36), (.05, -.36), (.06, -.34), (.215, -.34), (.215, .34), (.06, .34), (.001, .30)], tri('stoff%d' % c, C[c], .75, 1.25, scale=8, stretch=(1, 1, 5), rough=.95)))]
            an(ob[-1], (x, yy, -.68))
    show(ob + [solid(grid('ha', lambda u, v: (.35 + u * .75, 3.72 - max(0, v - .4) * 1.9 + .0, -1.0 + min(v, .4) * 1.9 + .04 * math.sin(u * 14) * v), 9, 9, tri('stoff0', C[0], rough=.95)), .03)])


@modell
def regal_ton():
    """Geschirrregal: Krüge, Schüsseln, Teller und Gewürzdosen zum Verkauf"""
    m, ob = alt(1, 1.08), []
    ob += gestell(3.5, m) + [brett(y) for y in (.40, 1.35, 2.20, 2.95)] + [box('d', (0, 3.54, -.78), (2.46, .10, .96), alt(0, .9), .03)]
    for i, (x, n) in enumerate(((-.72, 0), (-.20, 3), (.30, 1), (.80, 0))):
        ob += [an(lathe('kr', [(.001, 0), (.15, 0), (.22, .22), (.13, .50), (.17, .60), (.13, .58), (.001, .4)], ton(n)), (x, .45, -.64)), ring('he', .13, .03, ton(n), (x + .20, .75, -.64), arc=.5, start=.75)]
    for i, x in enumerate((-.66, .02, .70)):
        ob += [an(lathe('sc', [(.001, .01), (.14, .01), (.30, .18), (.27, .18), (.001, .05)], ton((i + k) % 3)), (x, 1.40 + .09 * k, -.64)) for k in range(3)]
    for i in range(4):
        t = turned(lathe('te', [(.001, .05), (.20, .04), (.30, .0), (.29, -.03), (.001, .0)], tri('fayence%d' % (i % 2), [(.56, .50, .38), (.14, .20, .28)][i % 2], .7, 1.3, rough=.3)))
        ob += [group([t], (-.75 + .5 * i, 2.56, -.92), (-.18, 0, 0), 1)]
    ob += [o for i in range(5) for o in topf((-.82 + .41 * i, 3.0, -.64), .95, i % 4, (i * 2) % 3)]
    show(ob)


@modell
def auf_handel():
    """Waage mit Gewichten, Münzstapel, Rechenbrett und Warenproben"""
    b, m = BRASS(), alt(0)
    ob = [an(lathe('fu', [(.001, 0), (.24, 0), (.20, .06), (.04, .10), (.035, .95), (.06, 1.0), (.001, 1.05)], b), (-.62, 0, -.1)), tube('ba', [(-1.05, .88, -.1), (-.62, .95, -.1), (-.19, .98, -.1)], .025, b)]
    for x, y in ((-1.05, .25), (-.19, .36)):
        ob += [an(lathe('sa', [(.001, 0), (.16, .02), (.22, .08), (.20, .08), (.001, .04)], b), (x, y, -.1))] + [tube('ke', [(x + .20 * math.cos(a), y + .08, -.1 + .20 * math.sin(a)), (x, y + .62, -.1)], .008, b) for a in (.5, 2.6, 4.7)]
    ob += [an(lathe('gw', [(.001, 0), (r, 0), (r, r * 1.4), (r * .4, r * 1.6), (r * .5, r * 2.1), (.001, r * 2.2)], b), (-.95 + .2 * i, 0, .40)) for i, r in enumerate((.10, .08, .06))]
    ob += muenzen((.15, 0, .30), 6, 5) + [box('re', (.72, .03, .05), (.72, .05, .55), m, .01)] + [tube('dr', [(.40, .09, -.14 + .13 * i), (1.04, .09, -.14 + .13 * i)], .008, iron()) for i in range(4)] + [N.egg((.46 + .075 * k + (.12 if k > (i * 3) % 5 else 0), .10, -.14 + .13 * i), (.032, .045, .045), tri('perle%d' % (i % 2), [(.30, .07, .05), (.10, .12, .08)][i % 2], rough=.4)) for i in range(4) for k in range(6)]
    show(ob + [box('pr', (.35 + .33 * i, .05, -.52), (.30, .10, .24), tri('stoff%d' % (i * 2), [(.33, .08, .07), (.38, .26, .08), (.24, .11, .22)][i], rough=.95), .02, (0, .2 * i, 0)) for i in range(3)])


@modell
def warenstapel():
    """Gepackte Reiseware: Kiste mit Äpfeln, verschnürter Ballen, Deckelkorb und Fässchen"""
    m, q = alt(0, 1.05), rnd(4)
    ob = [box('k', (-.45, .20 + i * .28, z), (1.35, .26, .07), m, .02) for i in range(3) for z in (-.85, .15)] + [box('k', (-.45 + s * .68, .20 + i * .28, -.35), (.07, .26, 1.0), m, .02) for i in range(3) for s in (-1, 1)] + [box('kb', (-.45, .5, -.35), (1.25, .7, .9), dw(), 0)]
    a = tri('apfel', (.36, .07, .04), .5, 1.7, scale=3, rough=.3)
    ob += [N.egg((q.uniform(-.95, .05), .93 + .07 * (i % 3), q.uniform(-.72, .05)), (.13, .12, .13), a) for i in range(15)]
    s = tri('ballen', (.44, .35, .22), .7, 1.25, scale=6, rough=1, bump=.6, bscale=50)
    ob += [pil((.72, .50, -.55), (.85, .98, .95), s, 6, wob=.03)] + [tube('sn', [(.72 + .44 * x, 1.0, -.55 + .05), (.72 + .44 * x, .05, -.08)], .02, TWINE()) for x in (-.4, .4)] + [tube('sq', [(.28, .6, -.07), (1.16, .6, -.07)], .02, TWINE())]
    f = [(.001, 0), (.22, 0), (.29, .28), (.22, .56), (.001, .56)]
    ob += [an(lathe('fa', f, alt(1, .9)), (.55, 0, .50)), an(lathe('fr', [(.27, .12), (.285, .15), (.285, .19)], iron()), (.55, 0, .50)), an(lathe('fr', [(.285, .38), (.285, .41), (.265, .45)], iron()), (.55, 0, .50))]
    show(ob + korb((-.25, 0, .62), .36, .38) + [an(lathe('kd', [(.40, .40), (.25, .50), (.001, .53)], korb_stoff()), (-.25, 0, .62)), pil((.70, 1.10, -.55), (.60, .22, .60), tri('stoff1', (.10, .15, .26), rough=.95), 3)])


# ---------------------------------------------------------------- Schreiner Holger
@modell
def hobelbank():
    """Hobelbank mit Zange, eingespanntem Brett, Hobel und Spänen (zwei Felder breit)"""
    h, q = alt(0, 1.2), rnd(3)
    ob = [box('p', (-.05, 1.95, (i - .5) * .62), (4.3, .24, .60), h, .03) for i in range(2)] + [box('b', (x * 1.7, .95, z * .48), (.26, 1.9, .24), alt(1, 1), .03) for x in (-1, 1) for z in (-1, 1)] + [box('q', (0, .55, z * .48), (3.4, .22, .12), alt(0), .02) for z in (-1, 1)] + [box('ab', (0, .66, 0), (3.3, .07, 1.0), alt(0, .9), .01)]
    ob += [box('vz', (-1.55, 1.78, .86), (1.1, .55, .22), alt(0, 1.05), .03), tube('vs', [(-1.55, 1.72, .70), (-1.55, 1.72, 1.15)], .07, iron()), tube('vg', [(-1.85, 1.72, 1.10), (-1.25, 1.72, 1.10)], .035, alt()), box('hz', (2.25, 1.95, .30), (.30, .40, .62), alt(0, 1.05), .03), tube('hg', [(2.5, 1.7, .30), (2.5, 2.2, .30)], .03, alt())]
    ob += [box('we', (-.1, 2.12, .22), (3.0, .09, .42), wood('fichte', (.95, .75, .48), 0), .01), box('ho', (.55, 2.30, .22), (.80, .24, .24), wood('buche', (.80, .50, .28), 0), .04), box('hi', (.55, 2.48, .22), (.06, .30, .18), iron(), .01, (0, 0, .5)), tube('hn', [(.25, 2.40, .22), (.20, 2.60, .22)], .05, wood('buche', (.80, .50, .28), 0))]
    sp = wood('span', (1.0, .78, .50), 0)
    for i in range(16):
        r, x, z, y = q.uniform(.05, .11), q.uniform(-1.9, 1.9), q.uniform(-.55, 1.0), 2.13
        if z > .62 or i > 8:
            y, z = .03, q.uniform(.1, 1.15)
        elif -1.6 < x < 1.4 and 0 < z < .44:
            z -= .5
        ob += [grid('sp', lambda u, v, r=r, x=x, y=y, z=z: (x + (v - .5) * .12 + u * .08, y + r + r * (1 - u * .35) * math.cos(u * 8), z + r * (1 - u * .35) * math.sin(u * 8)), 9, 2, sp, raw=True)]
    ob += [tube('st', [(-1.6 + .18 * i, 2.1, -.52), (-1.6 + .18 * i, 2.45, -.52)], .03, alt()) for i in range(4)] + [box('se', (-1.6 + .18 * i, 2.56, -.52), (.05, .28, .02), steel('beitel'), 0) for i in range(4)] + [box('wi', (1.35, 2.09, -.35), (.60, .03, .10), dw(0), 0), box('wi', (1.62, 2.09, -.10), (.10, .03, .55), dw(2), 0)]
    show(ob + [box('ki', (.9, .92, 0), (1.1, .45, .75), grau(0), .02)] + [box('kb', (-.7, .76 + i * .09, .03 * i), (1.5, .08, .7), wood('fichte', (.95, .75, .48), 0), .01) for i in range(4)])


@modell
def saegebock():
    """Sägebock mit angesägtem Stamm und Bügelsäge"""
    m = alt()
    ob = [tube('x', [(x, .0, s * .65), (x, 1.75, -s * .45)], .075, m) for x in (-.72, .72) for s in (-1, 1)] + [tube('q', [(-.78, .55, 0), (.78, .55, 0)], .06, m)]
    r = tri('rinde', (.17, .11, .07), .5, 1.6, scale=5, stretch=(1, 5, 5), rough=1, bump=1)
    st = lathe('sm', [(.001, -1.15), (.30, -1.15), (.33, 0), (.31, 1.15), (.001, 1.15)], r, 12)
    ob += [an(st, (0, 1.45, 0), (0, 0, PI / 2))] + [an(lathe('sf', [(.001, 0), (.28, 0)], wood('hirn', (.9, .68, .42), 0), 12), (s * 1.16, 1.45, 0), (0, 0, -s * PI / 2)) for s in (-1, 1)]
    ob += [box('sb', (.30, 1.62, 0), (.02, .14, 1.7), steel('saege'), 0), tube('sg', [(.30, 1.62, -.85), (.30, 2.25, -.78), (.30, 2.35, 0), (.30, 2.25, .78), (.30, 1.62, .85)], .04, alt(0))]
    show(ob + [an(lathe('sh', [(.42, 0), (.2, .07), (.001, .10)], wood('span', (1.0, .78, .50), 0)), (.30, 0, .1))])


@modell
def holzlager():
    """Bretter und Kanthölzer, aufrecht an die Wand gelehnt, unten ein Korb mit Resten"""
    q, ob = rnd(6), [box('ba', (0, 2.1, -1.0), (2.35, .16, .14), alt(0, .8), .02)] + [box('bp', (x * 1.12, 1.1, -.95), (.13, 2.2, .3), alt(1, .8), .02) for x in (-1, 1)]
    F = [wood('fichte1', (.95, .75, .48), 1), wood('eiche1', (.62, .46, .28), 1), wood('buche1', (.80, .50, .28), 1), alt(1, 1.1)]
    x = -.95
    for i in range(9):
        w, h = q.uniform(.14, .34), q.uniform(2.7, 4.2)
        ob += [box('br', (x + w / 2, h / 2, -.72 + .02 * i % .1), (w * .95, h, .09 + .08 * (i % 3 == 0)), F[i % 4], .01, (-.10, 0, .01 * q.normal()))]
        x += w + .01
        if x > .85:
            break
    ob += korb((.55, 0, .25), .40, .48) + [box('re', (.55 + .2 * q.normal() * .6, .55, .25 + .1 * q.normal()), (.16, .62, .09), F[i % 4], .01, (.2 * q.normal(), i, .25 * q.normal())) for i in range(6)]
    show(ob)


@modell
def wiege():
    """Halb fertige Wiege: geschnitzte Seiten, ein Brett fehlt noch, daneben Hammer und Nägel"""
    h = wood('linde', (.95, .78, .55), 0)
    k = [(-.70, .25), (.70, .25), (.88, 1.35), (.45, 1.62), (0, 1.75), (-.45, 1.62), (-.88, 1.35)]
    ob = []
    for z, y in ((-1.0, 0), (1.0, -.25)):
        o = prism('gi', [(x, v + (y if v > 1 else 0)) for x, v in k], .09, h, .02)
        o.location = (0, 0, z)
        ob += [o, tube('ku', [(-.85, .25, z), (-.45, .08, z), (0, .03, z), (.45, .08, z), (.85, .25, z)], .06, alt(0, 1.2))]
    ob += [box('bo', (0, .35, 0), (1.3, .08, 2.0), h, .01)] + [box('se', (-.80, .55 + .27 * i, 0), (.07, .25, 2.0), wood('linde2', (.95, .78, .55), 2), .01, (0, 0, .16)) for i in range(3)] + [box('se', (.75, .55, 0), (.07, .25, 2.0), wood('linde2', (.95, .78, .55), 2), .01, (0, 0, -.16))]
    ob += [turned(an(lathe('ro', [(.001, .0), (.13, .0), (.07, .04), (.16, .03), (.18, 0)], alt(0, 1.1), 8), (0, 0, 0)))]
    ob[-1].location = (0, 1.12, 1.06)
    show(ob + [box('br', (1.05, .06, .2), (.28, .07, 2.0), wood('linde2', (.95, .78, .55), 2), .01, (0, .15, 0)), box('hk', (-.1, .47, .2), (.30, .14, .13), iron(), .02, (0, .6, 0)), tube('hs', [(-.1, .47, .2), (.35, .42, .55)], .035, alt())])


# ---------------------------------------------------------------- Bauer Jorg
@modell
def butterfass():
    """Stoßbutterfass mit Stampfer, daneben Milchkanne und Schemelchen mit Butter"""
    m = alt(1, 1.05)
    ob = [an(lathe('fa', [(.001, .05), (.42, .05), (.32, 1.35), (.36, 1.42), (.10, 1.46), (.001, 1.46)], m, 14), (-.35, 0, -.35))] + [an(lathe('re', [(r, y), (r + .02, y + .05), (r - .01, y + .10)], rost(), 14), (-.35, 0, -.35)) for r, y in ((.42, .15), (.375, .70), (.335, 1.18))] + [tube('st', [(-.35, 1.3, -.35), (-.33, 2.7, -.33)], .04, alt()), N.egg((-.33, 2.72, -.33), (.07, .07, .07), alt())]
    z = tri('zinnalt', (.28, .28, .27), .7, 1.3, rough=.4, metal=.7)
    ob += [an(lathe('ka', [(.001, 0), (.26, 0), (.28, .55), (.16, .78), (.16, .95), (.20, 1.0), (.14, 1.0), (.001, .85)], z), (.55, 0, -.45)), ring('kh', .15, .025, z, (.72, .85, -.45), arc=.5, start=.75)]
    ob += [box('sc', (.35, .42, .45), (.85, .09, .60), alt(0), .02)] + [tube('sb', [(.35 + x * .32, .40, .45 + z_ * .2), (.35 + x * .38, 0, .45 + z_ * .25)], .045, alt()) for x in (-1, 1) for z_ in (-1, 1)]
    show(ob + [box('bu', (.25, .58, .45), (.42, .22, .28), tri('butter', (.72, .56, .22), .9, 1.1, rough=.4), .04, (0, .2, 0)), box('tu', (.62, .49, .40), (.30, .05, .35), linen(), .02)])


@modell
def regal_vorrat():
    """Vorratsregal: Käselaibe, Eier, Rüben, Honig und eingelegtes Gemüse"""
    m = alt(1, .98)
    ob = gestell(3.5, m) + [brett(y) for y in (.40, 1.40, 2.35)] + [box('d', (0, 3.54, -.78), (2.46, .10, .96), alt(0, .85), .03)]
    K = [tri('kaese%d' % i, c, .75, 1.2, scale=4, rough=.6, bump=.2) for i, c in enumerate(((.60, .42, .13), (.46, .30, .12)))]
    ob += [an(lathe('kl', [(.001, 0), (.33, 0), (.36, .05), (.36, .19), (.33, .24), (.001, .24)], K[i % 2], 16), (x, y, -.68)) for i, (x, y) in enumerate(((-.68, 1.45), (-.66, 1.70), (.08, 1.45)))]
    ob += [prism('kk', [(0, 0), (.36, .12), (.36, -.12)], .24, K[0], .01)]
    ob[-1].location, ob[-1].rotation_euler = (.05, 1.82, -.68), (PI / 2, 0, .6)
    ob += [o for i in range(2) for o in topf((.62 + .34 * i, 1.45, -.62 - .08 * i), 1.1, i, i)]
    ob += korb((-.60, 2.40, -.66), .36, .26) + [N.egg((-.60 + .17 * math.cos(a) * (a > 0), 2.68, -.66 + .17 * math.sin(a)), (.075, .09, .075), tri('ei', (.60, .44, .30), .8, 1.15, rough=.5)) for a in (0, 1.05, 2.1, 3.15, 4.2, 5.25)]
    ob += [o for i, c in enumerate(((.30, .17, .03), (.20, .25, .06), (.34, .07, .05))) for o in (an(lathe('eg', [(.001, 0), (.13, 0), (.14, .32), (.10, .38), (.10, .42), (.001, .42)], tri('einmach%d' % i, c, .6, 1.5, scale=8, rough=.12, Coat_Weight=1)), (.10 + .33 * i, 2.40, -.64)), an(lathe('ed', [(.16, .40), (.11, .47), (.001, .48)], linen()), (.10 + .33 * i, 2.40, -.64)))]
    r = [tri('ruebe%d' % i, c, .6, 1.4, rough=.8) for i, c in enumerate(((.46, .18, .04), (.30, .08, .16), (.52, .44, .30)))]
    ob += [box('ki', (0, .62, -.34), (2.0, .36, .06), alt(0), .01)] + [N.egg((-.85 + .19 * (i % 10), .70 + .16 * (i // 10), -.72 + .12 * (i % 3)), (.13, .11, .15), r[i % 3]) for i in range(18)]
    show(ob)


@modell
def schinken():
    """Stange an der Wand mit Schinken, Würsten, Zwiebelzopf und Knoblauch"""
    f, w, z = tri('schinken', (.26, .07, .035), .5, 1.6, scale=4, rough=.45, bump=.4), tri('wurst', (.24, .06, .035), .6, 1.5, rough=.35), tri('zwiebel', (.46, .22, .08), .6, 1.5, scale=5, stretch=(4, 1, 4), rough=.4)
    ob = [tube('st', [(-1.3, 3.75, .35), (1.3, 3.75, .35)], .05, alt(0))] + [tube('ha', [(x, 3.95, .03), (x, 3.75, .35)], .04, iron()) for x in (-1.15, 1.15)]
    for x, k in ((-.90, 1.0), (-.35, .85)):
        ob += [tube('sn', [(x, 3.75, .35), (x, 3.45, .35)], .018, TWINE()), an(lathe('sk', [(.001, 0), (.20 * k, .10 * k), (.28 * k, .42 * k), (.20 * k, .80 * k), (.08 * k, 1.05 * k), (.07 * k, 1.2 * k), (.001, 1.22 * k)], f), (x, 3.50 - 1.2 * k, .35))]
    for x in (.08, .30):
        ob += [tube('wu', [(x, 3.75, .35), (x - .07, 3.3, .40), (x, 2.95, .42), (x + .07, 3.3, .40), (x + .01, 3.75, .36)], .05, w)]
    ob += [N.egg((.68 + .09 * (i % 2) - .045, 3.55 - .135 * i, .38 + .03 * (i % 3)), (.12, .105, .12), z) for i in range(9)] + [N.egg((1.02 + .06 * (i % 2), 3.55 - .12 * i, .36), (.085, .08, .085), tri('knobi', (.62, .55, .44), rough=.6)) for i in range(6)]
    show(ob)


@modell
def kornkiste():
    """Kornkasten mit offenem Deckel, Holzscheffel und Huhn darauf"""
    m, q = alt(0, .95), rnd(4)
    ob = [box('k', (0, .30 + .40 * i, z), (2.15, .38, .09), m, .02) for i in range(2) for z in (-.85, .55)] + [box('k', (s * 1.05, .30 + .40 * i, -.15), (.09, .38, 1.35), alt(2, .95), .02) for i in range(2) for s in (-1, 1)] + [box('de', (0, 1.55, -1.0), (2.25, 1.35, .09), alt(0, .85), .02, (-.10, 0, 0))]
    ob += [N.ball('ko', lambda a, d: (d.x * 1.0, .62 + max(0, d.y) * .30, -.15 + d.z * .66), tri('korn', (.48, .33, .11), .5, 1.6, scale=22, rough=.9, bump=1, bscale=60))]
    ob += [an(lathe('sf', [(.24, 0), (.24, .34), (.21, .34), (.20, .03), (.001, .03)], alt(1, 1.15), 12), (.45, .85, .0), (.3, 0, -.5))]
    g, r = tri('huhn', (.42, .20, .07), .5, 1.6, scale=7, rough=.8, bump=.4), tri('kamm', (.42, .03, .02), rough=.5)
    h = [N.egg((0, .30, 0), (.20, .22, .30), g, (-.15, 0, 0)), N.egg((0, .58, .22), (.10, .13, .10), g), N.egg((0, .44, -.34), (.05, .20, .14), tri('huhns', (.08, .05, .03), rough=.6), (-.6, 0, 0)), N.egg((0, .72, .22), (.02, .06, .09), r), N.egg((0, .50, .33), (.03, .05, .03), r), an(lathe('sn', [(.035, 0), (.001, .10)], tri('hsn', (.55, .36, .10)), 5), (0, .58, .31), (PI / 2, 0, 0))] + [N.egg((s * .17, .32, -.03), (.05, .15, .22), g) for s in (-1, 1)]
    show(ob + [group(h, (-.45, .84, -.1), (0, .8, 0), 1)])


@modell
def auf_brotzeit():
    """Brotzeit auf dem Hof: Laib, Käse, Speck, Messer und Milchkrug"""
    ob = [box('br', (-.25, .05, .05), (1.15, .07, .68), alt(0, 1.2), .02)] + laib((-.50, .26, .0), .27, 0) + [N.egg((-.05, .11, .22), (.20, .03, .16), tri('scheibe', (.62, .46, .26), rough=1))]
    ob += [prism('ka', [(0, 0), (.42, .15), (.42, -.15)], .20, tri('kaese0', (.60, .42, .13), .75, 1.2, scale=4, rough=.6, bump=.2), .01), box('sp', (.14, .14, -.15), (.32, .10, .16), tri('speck', (.40, .12, .08), .5, 1.8, scale=3, stretch=(1, 8, 1), rough=.4), .02, (0, .3, 0)), box('me', (.05, .10, .38), (.55, .012, .07), steel('klinge'), 0, (0, .15, 0))]
    ob[-3].location, ob[-3].rotation_euler = (.25, .18, .12), (PI / 2, 0, .2)
    show(ob + [an(lathe('mk', [(.001, 0), (.17, 0), (.22, .22), (.13, .46), (.16, .55), (.12, .54), (.001, .44)], ton(1)), (.82, 0, -.25))] + krug((.75, 0, .35), .8) + teller((-.95, 0, -.48)))


# ---------------------------------------------------------------- Alchemist
@modell
def athanor():
    """Turmofen des Alchemisten: gemauert, drei glühende Luken, obenauf ein Glaskolben im Sandbad"""
    z, s = ziegel(), stein('platte', .65)
    ob = [an(lathe('tu', [(1.08, 0), (1.08, .25), (.95, .30), (.92, 1.5), (.98, 1.55), (.80, 1.65), (.76, 2.6), (.84, 2.66), (.84, 2.76), (.001, 2.76)], z, 16), (0, 0, -.1))] + [an(lathe('ri', [(.94, y), (.985, y + .04), (.94, y + .1)], iron(), 16), (0, 0, -.1)) for y in (.75, 1.25)]
    for y, w in ((.55, .5), (1.05, .36), (2.1, .34)):
        r = .93 if y < 1.5 else .78
        ob += [box('lo', (0, y, -.1 + r), (w, .32, .06), tri('glutloch', (.55, .13, .02), .4, 2.2, scale=6, rough=1), .02)] + [box('lr', (0, y + d, -.1 + r + .02), (w + .2, .07, .10), iron(), .01) for d in (-.2, .2)] + [box('lg', (k * w / 4, y, -.1 + r + .05), (.03, .36, .03), iron(), 0) for k in (-1, 0, 1)]
    ob += flame((0, .46, .88), .28, .18, 2, 3) + [an(lathe('sb', [(.55, 0), (.62, .22), (.56, .22), (.50, .12), (.001, .12)], iron(), 14), (0, 2.76, -.1)), an(lathe('kb', [(.001, .05), (.20, .10), (.34, .32), (.28, .52), (.10, .70), (.085, 1.05), (.11, 1.08), (.001, 1.08)], tri('gruenglas', (.12, .30, .16), .6, 1.6, rough=.06, Coat_Weight=1), 14), (0, 2.80, -.1))]
    show(ob + [tube('ro', [(.60, 2.2, -.5), (1.0, 2.6, -.85), (1.0, 4.2, -.95)], .16, rost()), box('bb', (-.95, .18, .55), (.55, .36, .5), dw(0), .03)] + [tube('za', [(-.9 + d, .3, .6), (-.85 + d * 3, 1.2, .35)], .025, iron()) for d in (-.03, .03)])


@modell
def destille_gross():
    """Mannshohe Kupferdestille mit Schwanenhals und Kühlfass"""
    k, b = kupfer(), BRASS()
    ob = [box('so', (-.35, .22, -.2), (1.45, .44, 1.45), ziegel(), .05), box('lo', (-.35, .22, .53), (.55, .28, .04), ruß(), 0)] + flame((-.35, .12, .56), .26, .2, 3, 3)
    ob += [an(lathe('ke', [(.50, .44), (.66, .60), (.70, 1.15), (.55, 1.55), (.28, 1.75), (.24, 1.95), (.38, 2.15), (.42, 2.45), (.26, 2.75), (.14, 2.85), (.001, 2.9)], k, 18), (-.35, 0, -.2))] + [an(lathe('ri', [(r, y), (r + .04, y + .03), (r, y + .06)], b, 18), (-.35, 0, -.2)) for r, y in ((.70, 1.0), (.26, 1.84))] + [N.egg((-.35 + .70 * math.cos(a), 1.03, -.2 + .70 * math.sin(a)), (.035, .035, .035), b) for a in np.linspace(0, TAU, 10, endpoint=False)]
    ob += [tube('ha', [(-.35, 2.85, -.2), (-.10, 3.15, -.15), (.45, 2.9, .0), (.68, 2.1, .05), (.70, 1.1, .05)], [.14, .12, .10, .08, .06], k)]
    ob += [an(lathe('fa', [(.001, 0), (.42, 0), (.48, .6), (.44, 1.15), (.40, 1.15), (.40, 1.0), (.001, 1.0)], alt(1, .85), 14), (.70, 0, .05))] + [an(lathe('fr', [(r, y), (r + .02, y + .05), (r, y + .1)], iron(), 14), (.70, 0, .05)) for r, y in ((.45, .2), (.465, .82))] + [tube('ab', [(.95, .35, .35), (1.08, .32, .55), (1.08, .22, .6)], .035, b), an(lathe('vg', [(.001, 0), (.12, .0), (.14, .14), (.06, .24), (.06, .30), (.001, .3)], tri('gruenglas', (.12, .30, .16), .6, 1.6, rough=.06, Coat_Weight=1)), (1.08, 0, .72))]
    show(ob + [an(lathe('uh', [(.001, .0), (.13, .02), (.13, .05), (.001, .05)], tri('teller', (.62, .56, .45), rough=.4)), (-.35, 1.35, .46), (PI / 2 - .25, 0, 0)), box('ze', (-.35, 1.38, .52), (.015, .15, .01), ruß(), 0, (0, 0, -.6))])


@modell
def regal_mineral():
    """Schaukasten mit Erzen, Kristallen, Muscheln, Gläsern mit Präparaten und Schubladen voller Pulver"""
    m, q = dw(), rnd(12)
    ob = gestell(3.75, m) + [brett(y, m=dw(0)) for y in (1.35, 2.15, 2.95)] + [box('d', (0, 3.79, -.78), (2.5, .12, .98), dw(0), .03)]
    for r in range(3):
        for c in range(4):
            x, y = -.81 + .54 * c, .28 + .40 * r
            ob += [box('sl', (x, y, -.36), (.50, .36, .06), alt(0, .75), .02), N.egg((x, y, -.31), (.035, .035, .035), BRASS()), box('et', (x, y + .11, -.325), (.22, .07, .01), PAPER(), 0)]
    F = [(.30, .12, .42), (.10, .34, .30), (.50, .10, .08), (.14, .22, .46), (.56, .40, .08), (.40, .42, .44)]
    for i in range(7):
        x, c = -.86 + .285 * i, tri('erz%d' % (i % 6), F[i % 6], .55, 1.7, scale=3, rough=.15, Coat_Weight=1)
        ob += [box('sk', (x, 1.43, -.58), (.22, .08, .24), alt(0, .8), .01)] + [an(prism('kr', [(-.05, 0), (.05, 0), (.06, h * .7), (0, h), (-.06, h * .7)], .09, c, .01), (x + d, 1.45, -.58), (0, a, d * 3)) for d, h, a in ((0, .40, .3), (.07, .26, 1.1), (-.07, .30, -.5))]
    for i in range(4):
        x = -.75 + .5 * i
        ob += [an(lathe('gl', [(.001, 0), (.17, 0), (.18, .40), (.12, .46), (.12, .50), (.001, .50)], tri('praep%d' % (i % 2), [(.34, .38, .16), (.40, .30, .14)][i % 2], .7, 1.4, rough=.06, Coat_Weight=1), 14), (x, 2.20, -.60)), an(lathe('gd', [(.14, .50), (.14, .57), (.001, .57)], tri('kork', (.38, .25, .14)), 10), (x, 2.20, -.60)), N.egg((x, 2.42, -.44), (.07, .10, .03), tri('wesen', (.14, .10, .06), rough=.3), (0, 0, i)), box('et', (x, 2.28, -.42), (.18, .09, .01), PAPER(), 0)]
    ob += schaedel((-.7, 3.0, -.62), 1.0, .3) + [N.egg((-.15 + .35 * i, 3.16, -.62), (.16, .15, .15), stein('erzb%d' % i, [1.3, .7][i])) for i in range(2)] + bookrow(.45, 1.0, 3.0, -.72, .55, 6)
    show(ob)


@modell
def sterntafel():
    """Wandtafel mit Kreidezeichnung: Kreise, Dreiecke, Mondphasen (hängt an der Wand)"""
    t, k = tri('schiefer', (.040, .050, .048), .7, 1.4, scale=3, rough=.9), tri('kreide', (.62, .62, .56), rough=1)
    ob = [box('ta', (0, 3.05, .06), (3.3, 2.1, .06), t, 0)] + rahmen(3.35, 2.15, .12, dw(), 3.05, .07)
    K = lambda x, y, r: an(ring('kr', r, .016, k, n=28), (x, y, .10))
    L = lambda a, b: tube('li', [(a[0], a[1], .10), (b[0], b[1], .10)], .014, k)
    c, D = (-.55, 3.1), []
    D += [K(*c, .80), K(*c, .66), K(*c, .22)]
    for o in (PI / 2, -PI / 2):
        p = [(c[0] + .66 * math.cos(o + i * TAU / 3), c[1] + .66 * math.sin(o + i * TAU / 3)) for i in range(3)]
        D += [L(p[i], p[(i + 1) % 3]) for i in range(3)]
    D += [K(.62 + .28 * i, 3.72, .10) for i in range(4)] + [an(lathe('mo', [(.001, .0), (.09 * f, .0)], k, 14), (.62 + .28 * i, 3.72, .10), (PI / 2, 0, 0)) for i, f in enumerate((.3, .7, 1, .5))]
    D += [L((.5, 3.35 - .17 * i), (.5 + (.95, .7, .85, .5)[i], 3.35 - .17 * i)) for i in range(4)] + [L((.6, 2.4), (1.3, 2.4)), L((.95, 2.2), (.95, 2.62)), K(.95, 2.4, .13)]
    show(ob + D + [box('ab', (0, 1.96, .18), (3.2, .07, .22), dw(0), .01), box('ks', (.4, 2.02, .2), (.24, .05, .05), k, 0), pil((-.7, 2.06, .2), (.4, .12, .18), linen(), 3)])


@modell
def armillar():
    """Himmelskugel aus Messingringen auf gedrechseltem Fuß"""
    b = BRASS()
    ob = [an(lathe('fu', [(.001, 0), (.62, 0), (.58, .12), (.16, .22), (.10, .6), (.18, .85), (.09, 1.15), (.14, 1.45), (.001, 1.5)], dw(), 14), (0, 0, 0)), tube('ga', [(-.80, 2.3, 0), (-.62, 1.75, 0), (0, 1.48, 0), (.62, 1.75, 0), (.80, 2.3, 0)], .04, b)]
    ob += [an(ring('ri', r, t, b, n=30), (0, 2.3, 0), w) for r, t, w in ((.80, .035, (PI / 2, 0, 0)), (.76, .03, (0, 0, 0)), (.72, .025, (0, PI / 2, 0)), (.68, .03, (.9, .4, 0)), (.66, .02, (-.9, .5, 0)))]
    show(ob + [N.egg((0, 2.3, 0), (.19, .19, .19), tri('erdkugel', (.07, .17, .24), .5, 1.8, scale=4, rough=.3)), tube('ac', [(-.42, 1.68, 0), (.42, 2.92, 0)], .016, b), N.egg((.45, 2.45, .2), (.06, .06, .06), tri('sonne', (.62, .40, .08), rough=.2)), N.egg((-.35, 2.2, .32), (.045, .045, .045), steel('mond'))])


# ---------------------------------------------------------------- Gärtnerin Linde und Witwe Berta
def pflanze(p, k=1.0, n=0, bl=None, seed=1):
    """Topfpflanze: Blattschopf aus dem Topf, auf Wunsch mit Blüten"""
    q = rnd(seed)
    o = [an(lathe('tp', [(.001, 0), (.17 * k, 0), (.23 * k, .30 * k), (.26 * k, .30 * k), (.26 * k, .37 * k), (.21 * k, .37 * k), (.001, .31 * k)], ton((0, 1, 0, 3)[n % 4]), 12), p)] + buendel((p[0], p[1] + .32 * k, p[2]), .75 * k, .42 * k, n % 2, seed, 20, True)
    if bl:
        m = tri('bl%d' % int(bl[0] * 90 + bl[1] * 900 + bl[2] * 9000), bl, .7, 1.4, rough=.7)
        o += [N.egg((p[0] + .34 * k * math.cos(a) * r, p[1] + (.72 + .35 * (1 - r)) * k, p[2] + .34 * k * math.sin(a) * r), (.085 * k, .06 * k, .085 * k), m) for a, r in ((q.uniform(0, TAU), q.uniform(.2, 1)) for _ in range(7))]
    return o


@modell
def pflanztisch():
    """Pflanztisch: Setzlinge in Kistchen, Erdhaufen, Handschaufel, Tontöpfe (zwei Felder breit)"""
    e = tri('blumenerde', (.055, .032, .020), .5, 1.8, scale=12, rough=1, bump=1)
    ob = alttisch(.98) + [box('rw', (0, 1.75, -.86), (4.3, .55, .08), alt(0, .9), .02)]
    for i, x in enumerate((-1.6, -.75)):
        ob += [box('ks', (x, 1.60, s * .36 - .2), (.74, .22, .05), alt(0, 1.1), .01) for s in (-1, 1)] + [box('ks', (x + s * .36, 1.60, -.2), (.05, .22, .72), alt(2, 1.1), .01) for s in (-1, 1)] + [box('er', (x, 1.60, -.2), (.68, .16, .68), e, 0)]
        ob += [b for j in range(6) for b in buendel((x - .2 + .2 * (j % 3), 1.66, -.38 + .34 * (j // 3)), .26 + .07 * (i), .10, i, j + 9 * i, 5, True)]
    ob += [N.ball('eh', lambda a, d: (.35 + d.x * .48 * (1 + .1 * math.sin(a * 5)), 1.49 + max(0, d.y) * .28, .1 + d.z * .40), e), box('hs', (.55, 1.72, .25), (.20, .03, .34), steel('schaufel'), .02, (-.5, .5, 0)), tube('hg', [(.47, 1.80, .10), (.35, 1.98, -.1)], .035, alt())]
    ob += [an(lathe('tt', [(.16 - .005 * i, .0), (.24, .30), (.26, .30), (.26, .36), (.21, .36)], ton(0), 12), (1.1 + .02 * i, 1.49 + .09 * i, -.35)) for i in range(4)] + pflanze((1.65, 1.49, -.2), 1.05, 0, (.50, .10, .14), 3)
    ob += [pil((-1.1, .75, .0), (1.1, .65, .75), tri('sack', (.42, .32, .19), .7, 1.25, scale=6, rough=1, bump=.8, bscale=50), 4)] + [an(lathe('gk', [(.001, 0), (.30, 0), (.27, .62), (.22, .66), (.001, .6)], tri('zinnalt', (.28, .28, .27), .7, 1.3, rough=.4, metal=.7), 14), (.9, .43, 0)), tube('gt', [(1.12, .55, 0), (1.5, 1.05, 0)], [.06, .035], tri('zinnalt', (.28, .28, .27), rough=.4, metal=.7)), an(lathe('gb', [(.03, 0), (.12, .08), (.001, .09)], tri('zinnalt', (.28, .28, .27), rough=.4, metal=.7)), (1.5, 1.05, 0), (0, 0, -.9)), tube('gh', [(.66, .95, 0), (.50, 1.2, 0), (.85, 1.22, 0)], .03, tri('zinnalt', (.28, .28, .27), rough=.4, metal=.7))]
    show(ob)


@modell
def blumentreppe():
    """Dreistufige Blumenbank an der Wand, jede Pflanze anders"""
    m = alt(0, 1.05)
    ob = []
    for i, (y, z) in enumerate(((.55, .45), (1.25, -.12), (1.95, -.70))):
        ob += [box('st', (0, y, z), (2.25, .09, .58), m, .02)] + [box('b', (s * 1.0, y / 2, z), (.10, y, .10), alt(1, .95), .01) for s in (-1, 1)]
    B = [(.50, .08, .10), (.52, .36, .05), (.24, .12, .40), (.58, .50, .44), (.46, .20, .30), (.15, .20, .46)]
    for i, (x, r) in enumerate(((-.78, 0), (.0, 0), (.76, 0), (-.72, 1), (.05, 1), (.78, 1), (-.60, 2), (.45, 2))):
        y, z = ((.60, .45), (1.30, -.12), (2.0, -.70))[r]
        ob += pflanze((x, y, z), .82 + .28 * (i % 3 == 0) + .2 * (r == 2), i, B[i % 6] if i != 4 else None, 20 + i)
    show(ob + [tube('ra', [(.45, 2.5, -.70), (.85, 2.6, -.5), (1.1, 2.1, -.3), (1.05, 1.5, -.1)], .025, tri('kraut0', KRAUT[0], rough=.9))])


@modell
def gartengeraet():
    """Wandleiste mit Spaten, Harke, Sense und Strohhut, darunter Gießkanne"""
    m = alt(0)
    ob = [box('le', (0, 3.2, -1.15), (2.3, .22, .10), m, .02)] + [tube('na', [(x, 3.2, -1.1), (x, 3.25, -.9)], .03, iron()) for x in (-.9, -.35, .25, .85)]
    s = steel('spaten')
    ob += [tube('sp', [(-.9, 3.5, -.95), (-.9, 1.1, -.85)], .045, alt()), tube('sg', [(-1.08, 3.52, -.95), (-.72, 3.52, -.95)], .05, alt(0)), prism('sb', [(-.24, .9), (-.24, .25), (0, 0), (.24, .25), (.24, .9)], .05, s, .01)]
    ob[-1].location = (-.9, .25, -.85)
    ob += [tube('ha', [(-.35, .15, -.75), (-.35, 3.6, -.95)], .04, alt()), box('hb', (-.35, 3.6, -.92), (.75, .10, .10), alt(0), .01)] + [tube('hz', [(-.65 + .15 * i, 3.6, -.9), (-.65 + .15 * i, 3.38, -.82)], .018, iron()) for i in range(5)]
    ob += [tube('se', [(.25, .2, -.80), (.35, 1.8, -.9), (.25, 3.3, -.95)], .045, alt()), grid('sk', lambda u, v: (.25 + u * 1.0, 3.35 + .40 * math.sin(u * 2.2) - v * .16 * (1 - u), -.93), 9, 2, s, raw=True)]
    h = tri('stroh', (.46, .34, .13), .6, 1.4, scale=10, stretch=(1, 6, 1), rough=1, bump=1)
    ob += [an(lathe('hu', [(.55, 0), (.30, .05), (.27, .25), (.15, .33), (.001, .34)], h, 16), (.85, 2.55, -1.02), (PI / 2 - .1, 0, 0)), an(lathe('hd', [(.305, .04), (.30, .12), (.285, .12)], tri('band0', (.42, .05, .04), rough=.8), 16), (.85, 2.55, -1.02), (PI / 2 - .1, 0, 0))]
    z = tri('zinnalt', (.28, .28, .27), .7, 1.3, rough=.4, metal=.7)
    show(ob + [an(lathe('gk', [(.001, 0), (.36, 0), (.33, .70), (.27, .75), (.001, .7)], z, 14), (.55, 0, -.1)), tube('gt', [(.25, .15, .05), (-.30, .85, .32)], [.07, .04], z), an(lathe('gb', [(.03, 0), (.15, .10), (.001, .11)], z), (-.30, .85, .32), (0, -.5, .9)), tube('gh', [(.85, .15, -.25), (1.1, .6, -.35), (.60, 1.05, -.12), (.35, .75, 0)], .035, z)])


@modell
def zitronenbaum():
    """Zitronenbäumchen im Holzkübel"""
    q, g, z = rnd(5), tri('zitlaub', (.10, .19, .06), .5, 1.6, scale=7, rough=.55), tri('zitrone', (.62, .46, .05), .8, 1.2, rough=.4)
    ob = [box('ku', (s * .52 if a else 0, .45, 0 if a else s * .52), (.08 if a else 1.1, .9, 1.1 if a else .08), alt(1, 1.1), .02) for s in (-1, 1) for a in (0, 1)] + [box('ke', (x * .54, .5, z_ * .54), (.14, 1.0, .14), alt(1, .9), .02) for x in (-1, 1) for z_ in (-1, 1)] + [box('er', (0, .80, 0), (1.0, .06, 1.0), tri('blumenerde', (.055, .032, .020), rough=1), 0)]
    ob += [tube('st', [(0, .8, 0), (.05, 1.4, .03), (0, 2.1, 0)], [.08, .06, .05], tri('rinde2', (.19, .14, .09), rough=1))]
    vs, fs = [], []
    for _ in range(110):
        d = Vector(q.normal(size=3)).normalized()
        c, r = Vector((d.x * .78, 2.65 + d.y * .72, d.z * .78)) * 1, q.uniform(.15, .24)
        t = d.cross(Vector(q.normal(size=3))).normalized()
        b = (d * .35 + d.cross(t)).normalized()
        fs.append(tuple(range(len(vs), len(vs) + 4)))
        vs += [c - t * r, c + b * r * .5, c + t * r, c - b * r * .5]
    ob += [obj('laub', vs, fs, g), N.egg((0, 2.65, 0), (.62, .56, .62), tri('zitkern', (.045, .09, .03), .5, 1.6, rough=1))]
    show(ob + [N.egg((.78 * math.cos(a), 2.3 + .75 * h, .78 * math.sin(a)), (.10, .13, .10), z) for a, h in q.uniform((0, 0), (TAU, 1), (9, 2))])


@modell
def schaukelstuhl():
    """Schaukelstuhl mit Wolldecke und Wollkorb daneben"""
    m = dw()
    ob = [tube('ku', [(x, .30, -1.1), (x, .06, -.5), (x, .03, .1), (x, .10, .7), (x, .25, 1.05)], .055, m) for x in (-.55, .55)] + [tube('be', [(x, .05, z), (x * .95, 1.0, z * .9)], .05, m) for x in (-.55, .55) for z in (-.45, .5)]
    ob += [box('si', (0, 1.0, .02), (1.25, .10, 1.15), dw(0), .03, (-.06, 0, 0))] + [tube('hs', [(x, 1.0, -.50), (x * 1.05, 2.75, -.95)], .055, m) for x in (-.55, .55)] + [box('hl', (0, 2.65, -.93), (1.2, .28, .08), dw(0), .04, (-.25, 0, 0))] + [tube('sp', [(x, 1.05, -.52), (x, 2.55, -.90)], .03, m) for x in (-.3, -.1, .1, .3)]
    ob += [tube('al', [(x, 1.6, -.68), (x * 1.1, 1.62, .45)], .05, m) for x in (-.58, .58)] + [tube('as', [(x * 1.08, 1.0, .40), (x * 1.1, 1.62, .40)], .035, m) for x in (-.58, .58)]
    w = tri('plaid', (.17, .22, .26), .7, 1.4, scale=6, stretch=(5, 1, 1), rough=1)
    ob += [solid(grid('de', lambda u, v: (-.48 + u * .9, (1.10 + .03 * math.sin(u * 9) if v < .5 else 1.10 - (v - .5) * 1.3), -.40 + min(v, .5) * 2.0 + .03 * math.sin(u * 12)), 8, 9, w), .04), solid(grid('dl', lambda u, v: (-.48 + u * .9, 1.12 + v * 1.15, -.42 - v * .28), 7, 5, w), .04)]
    ob += korb((.95, 0, .2), .26, .28) + [N.egg((.95 + .1 * math.cos(a), .33, .2 + .1 * math.sin(a)), (.13, .13, .13), tri('woll%d' % i, [(.40, .12, .09), (.50, .42, .28), (.17, .22, .26)][i], .6, 1.4, scale=14, rough=1, bump=.8)) for i, a in enumerate((0, 2.1, 4.2))]
    show(ob)


@modell
def gedenktisch():
    """Kleines Wandtischchen der Witwe: gemaltes Bild ihres Mannes, Kerze, getrocknete Rosen, leeres Ringkästchen"""
    m = dw()
    ob = [box('pl', (0, 1.75, -.85), (1.5, .09, .75), dw(0), .03)] + [tube('b', [(x * .6, 1.7, -.85 + z * .25), (x * .68, 0, -.85 + z * .30)], [.07, .05], m) for x in (-1, 1) for z in (-1, 1)] + [solid(grid('sp', lambda u, v: (-.45 + u * .9, 1.81 - max(0, v - .7) * 1.1, -1.15 + min(v, .7) * 1.05), 7, 7, linen()), .015)]
    h, b = tri('hautbild', (.46, .30, .19), rough=.8), tri('bartbild', (.13, .08, .045), rough=1)
    ob += [box('hi', (0, 2.62, -1.14), (.95, 1.2, .04), tri('bildgrund', (.10, .085, .05), .5, 1.7, scale=3, rough=.6), 0)] + rahmen(.98, 1.24, .11, BRASS(), 2.62, -1.12) + [N.egg((0, 2.30, -1.10), (.34, .24, .03), tri('rockbild', (.07, .09, .13), rough=.8)), N.egg((0, 2.74, -1.09), (.17, .23, .03), h), N.egg((0, 2.62, -1.07), (.15, .15, .025), b), N.egg((0, 2.92, -1.075), (.18, .09, .025), b)] + [N.egg((s * .065, 2.78, -1.055), (.022, .016, .01), ruß()) for s in (-1, 1)]
    r = tri('trockenrose', (.26, .05, .06), .6, 1.5, rough=1)
    ob += [an(lathe('va', [(.001, 0), (.09, 0), (.13, .14), (.05, .34), (.07, .38), (.001, .3)], ton(3)), (.52, 1.80, -.85))] + [o for i in range(4) for o in (tube('ro', [(.52, 2.1, -.85), (.45 + .12 * i, 2.48 + .05 * (i % 2), -.95 + .1 * (i % 2))], .012, tri('kraut1', KRAUT[1], rough=.9)), N.egg((.45 + .12 * i, 2.52 + .05 * (i % 2), -.95 + .1 * (i % 2)), (.06, .07, .06), r))]
    show(ob + kerze((-.52, 1.80, -.85), .30) + kerze((-.34, 1.80, -.70), .16) + [box('rk', (.1, 1.85, -.72), (.24, .09, .18), leather('ringk', (.16, .05, .03)), .01), box('rd', (.1, 1.96, -.83), (.24, .18, .04), leather('ringk', (.16, .05, .03)), .01, (-.2, 0, 0)), box('rs', (.1, 1.90, -.72), (.18, .02, .12), tri('samt2', (.20, .03, .05), rough=1), 0)])


# ---------------------------------------------------------------- Mia
@modell
def steckenpferd():
    """Steckenpferd mit Einhornhorn, Holzschwert und Topfhelm, an eine Kiste gelehnt"""
    w, k = tri('filz', (.56, .50, .42), .75, 1.25, scale=6, rough=1), alt(0, 1.1)
    ob = [box('ki', (.15, .42, -.55), (1.7, .84, 1.0), k, .03), box('kd', (.15, .88, -.55), (1.8, .09, 1.08), alt(0, .9), .02)] + [N.egg((.15 + x, .45, -.03), (.10, .10, .02), tri('farbstern', (.50, .36, .07), rough=.8)) for x in (-.5, 0, .5)]
    ob += [tube('sk', [(-1.0, .05, .55), (-.85, 2.1, -.35)], .05, alt()), N.egg((-.80, 2.45, -.40), (.18, .38, .22), w, (.3, 0, 0)), N.egg((-.80, 2.60, -.10), (.15, .15, .34), w, (.45, 0, 0)), an(lathe('ho', [(.05, 0), (.001, .45)], tri('hornw', (.64, .52, .20), rough=.5), 7), (-.80, 2.80, -.15), (.5, 0, 0))] + [N.egg((-.80 + s * .09, 2.85, -.42), (.04, .11, .04), w) for s in (-1, 1)] + [N.egg((-.80 + s * .145, 2.64, -.12), (.02, .035, .035), ruß()) for s in (-1, 1)]
    m = tri('maehne', (.46, .15, .24), .6, 1.5, scale=9, rough=1)
    ob += [N.egg((-.80, 2.78 - .14 * i, -.56 - .03 * i), (.06, .11, .10), m, (.3, 0, 0)) for i in range(5)]
    h = wood('linde', (.95, .78, .55), 1)
    ob += [box('hs', (.95, 1.0, .15), (.13, 1.5, .05), h, .01, (-.35, 0, .1)), box('hp', (.90, 1.55, -.05), (.42, .09, .08), h, .01, (-.35, 0, .1)), box('hg', (.88, 1.75, -.12), (.09, .35, .07), h, .01, (-.35, 0, .1))]
    show(ob + [an(lathe('tf', [(.34, 0), (.33, .38), (.25, .46), (.001, .47)], tri('zinnalt', (.28, .28, .27), .7, 1.3, rough=.4, metal=.7), 14), (.30, .93, -.55)), box('fs', (.30, 1.18, -.20), (.34, .06, .02), ruß(), 0), tube('fg', [(.63, 1.25, -.55), (.85, 1.22, -.5), (.84, 1.0, -.5), (.63, 1.02, -.55)], .025, iron())])


@modell
def spielburg():
    """Selbst gebaute Burg aus Holzklötzen mit Rittern und einem Stoffdrachen"""
    q, ob = rnd(9), []
    C = [wood('linde', (.95, .78, .55), 0), wood('buche', (.80, .50, .28), 0), tri('klotzrot', (.34, .08, .05), .8, 1.2, rough=.8), tri('klotzblau', (.10, .16, .28), .8, 1.2, rough=.8)]
    for x, z, h in ((-.7, -.6, 4), (.7, -.6, 5), (-.7, .35, 3), (.7, .35, 3)):
        ob += [box('kl', (x + .01 * q.normal(), .13 + .26 * i, z), (.38, .25, .38), C[(i + int(x > 0)) % 4], .02, (0, .06 * q.normal(), 0)) for i in range(h)] + [an(lathe('da', [(.30, 0), (.001, .42)], C[2], 4), (x, .26 * h, z), (0, .78, 0))]
    ob += [box('ma', (x, .13 + .26 * i, z), (w, .25, d), C[i % 2], .02) for i in range(2) for x, z, w, d in ((0, -.6, 1.0, .25), (-.7, -.12, .25, .58), (.7, -.12, .25, .58))] + [box('to', (s * .36, .25, .35), (.28, .50, .25), C[1], .02) for s in (-1, 1)] + [box('ts', (0, .58, .35), (1.0, .16, .26), C[0], .02)]
    ob += [o for x, z, c in ((-.15, .85, 3), (.3, .95, 2), (.0, -.1, 2)) for o in (an(lathe('rk', [(.001, 0), (.08, 0), (.05, .14), (.08, .22), (.001, .24)], C[c], 8), (x, 0, z)), N.egg((x, .29, z), (.06, .07, .06), C[0]))]
    g = tri('stoffdrache', (.13, .24, .12), .7, 1.4, scale=7, rough=1)
    ob += [tube('dr', [(1.05, .12, .2), (1.0, .15, .6), (.70, .18, .85), (.62, .30, 1.0)], [.03, .11, .13, .09], g), N.egg((.58, .36, 1.08), (.10, .09, .14), g)] + [box('fl', (.85 + s * .15, .32, .75), (.30, .02, .22), C[2], 0, (.2, .4, s * .5)) for s in (-1, 1)]
    show(ob + [box('kl', (-.95 + .2 * i, .07, 1.0 - .1 * i), (.22, .14, .14), C[i], .02, (0, i, 0)) for i in range(4)])


@modell
def kinderbilder():
    """Mias Zeichnungen an der Wand: Einhorn, Ritterin, Drache, Sonne"""
    P = [(-.75, 2.75, .08), (.10, 2.95, -.06), (.85, 2.65, .05)]
    ob, F = [], lambda n, c: tri('wachsm' + n, c, .8, 1.2, rough=1)
    for x, y, a in P:
        ob += [box('bl', (x, y, .03), (.72, .92, .012), PAPER(), 0, (0, 0, a)), N.egg((x, y + .42, .05), (.03, .03, .03), iron())]
    L = lambda p, c, r=.018: tube('st', [(a, b, .05) for a, b in p], r, c)
    b, r, g, s = F('b', (.08, .14, .38)), F('r', (.42, .06, .05)), F('g', (.10, .28, .08)), F('s', (.58, .40, .05))
    ob += [L([(-.98, 2.72), (-.80, 2.80), (-.60, 2.74)], b, .05), L([(-.60, 2.74), (-.52, 2.95)], b, .035), L([(-.50, 2.97), (-.42, 3.10)], s)] + [L([(x, 2.72), (x - .01, 2.50)], b) for x in (-.96, -.84, -.70, -.60)]
    ob += [an(ring('ko', .09, .016, r, n=14), (.10, 3.15, .05)), L([(.10, 3.05), (.10, 2.78)], r), L([(-.08, 2.95), (.10, 2.98), (.32, 3.10)], r), L([(.32, 2.98), (.34, 3.32)], F('k', (.10, .09, .08))), L([(.10, 2.78), (.0, 2.58)], r), L([(.10, 2.78), (.2, 2.58)], r)]
    ob += [L([(.60, 2.45), (.78, 2.60), (.95, 2.52), (1.08, 2.72)], g, .045), L([(.80, 2.60), (.72, 2.88), (.95, 2.66)], g), L([(1.10, 2.74), (1.16, 2.62)], r, .03), an(ring('so', .08, .02, s, n=12), (.68, 2.98, .05))]
    show(ob)


# ---------------------------------------------------------------- Leeres Haus
@modell
def verhuellt_tisch():
    """Tisch mit Stuhl darauf unter einem verstaubten Laken (zwei Felder breit)"""
    l = tri('staublaken', (.50, .46, .38), .7, 1.2, scale=2.5, rough=1, bump=.3)
    def f(u, v):
        x, z = (u - .5) * 6.2, (v - .5) * 4.0
        ex, ez = max(0, abs(x) - 2.1), max(0, abs(z) - .95)
        s = lambda a, b: (1 if a > 0 else -1) * min(abs(a), b + .10 * min(1, max(0, abs(a) - b)))
        y = 1.56 - 1.05 * max(ex, ez) + .9 * math.exp(-((x - .6) ** 2 * 1.6 + (z + .1) ** 2 * 3.2)) + .04 * math.sin(x * 2.6) * math.sin(z * 3)
        k = .07 * math.sin(x * 7 if ez > ex else z * 7) * min(1, max(ex, ez) * 1.5)
        return s(x, 2.1) + (k if ex >= ez and ex > 0 else 0), max(.03, y), s(z, .95) + (k if ez > ex else 0)
    show([solid(grid('la', f, 34, 24, l), .03)] + [tleg(x * 1.85, z * .7, 1.2, dw(), .10) for x in (-1, 1) for z in (-1, 1)])


@modell
def verhuellt_sessel():
    """Sessel unter einem Laken"""
    l = tri('staublaken', (.50, .46, .38), .7, 1.2, scale=2.5, rough=1, bump=.3)
    def f(u, v):
        x, z = (u - .5) * 4.6, (v - .5) * 4.6
        ex, ez = max(0, abs(x) - .88), max(0, abs(z) - .80)
        g = lambda a, b: 1 / (1 + math.exp(-(a - b) * 9))
        h = 1.02 + .55 * g(abs(x), .55) + 1.35 * g(-z, .42) * (1 - .25 * abs(x) ** 3) + .03 * math.sin(x * 5 + z * 3)
        k = .07 * math.sin((x if ez > ex else z) * 8) * min(1, max(ex, ez) * 2)
        s = lambda a, b: (1 if a > 0 else -1) * min(abs(a), b + .16 * min(1, max(0, abs(a) - b)))
        m = max(ex, ez)
        return s(x, .88) + (k if ex >= ez and ex > 0 else 0), max(.03, h - m * (2.0 if z < -.4 else 1.45)), s(z, .80) + (k if ez > ex else 0)
    show([solid(grid('se', f, 26, 26, l), .03)])


@modell
def umzugskram():
    """Zurückgelassenes: gerollter Teppich, leerer Bilderrahmen, Kiste mit Stroh, zerbrochener Krug, Besen"""
    t = tri('teppichalt', (.26, .10, .07), .6, 1.5, scale=5, stretch=(1, 5, 1), rough=1)
    ob = [tube('te', [(-.95, .05, -.1), (-.80, 3.0, -.95)], .22, t), tube('sn', [(-.905, 1.0, -.37), (-.90, 1.06, -.39)], .235, TWINE()), tube('sn', [(-.845, 2.2, -.72), (-.84, 2.26, -.74)], .235, TWINE())]
    ob += [box('k', (.35, .34, z), (1.2, .68, .07), alt(0, .9), .02) for z in (-.95, -.05)] + [box('k', (.35 + s * .6, .34, -.5), (.07, .68, .9), alt(2, .9), .02) for s in (-1, 1)] + [N.ball('st', lambda a, d: (.35 + d.x * .56, .50 + max(0, d.y) * .28, -.5 + d.z * .42), tri('stroh', (.46, .34, .13), .6, 1.4, scale=10, stretch=(1, 6, 1), rough=1, bump=1)), N.egg((.35, .80, -.45), (.17, .13, .17), ton(1))]
    ob += [group(rahmen(1.0, 1.3, .10, BRASS()), (.85, .70, -.95), (-.18, .0, .06), 1)] + [box('sc', (.1 + .25 * i, .05, .45 + .15 * (i % 2)), (.20, .03, .16), ton(0), 0, (.5 * i, i, .3)) for i in range(4)] + [an(lathe('kr', [(.001, 0), (.15, 0), (.24, .2), (.20, .32)], ton(0), 10), (.65, .1, .55), (1.2, 0, .5))]
    show(ob + [tube('bs', [(-.35, .55, .15), (-.25, 3.2, -.95)], .035, alt()), an(lathe('bo', [(.06, .55), (.20, .05), (.22, 0), (.001, 0)], tri('reisig', (.28, .18, .08), .5, 1.6, scale=10, stretch=(6, 1, 6), rough=1, bump=1)), (-.37, .0, .30), (-.25, 0, 0))])


@modell
def spinnweben():
    """Spinnweben in der Wandecke, rechts oben (Ursprung an der Wand)"""
    f = tri('spinnfaden', (.42, .41, .38), rough=1)
    A = [(-.05 - 1.25 * math.sin(a), 3.95 - 1.25 * math.cos(a) * 1.0) for a in np.linspace(.0, 1.55, 6)]
    ob = [tube('fa', [(0, 3.95, .05), (x, y, .05 + .05 * i % .12)], .007, f, 5) for i, (x, y) in enumerate(A)]
    for k in (.3, .5, .7, .9):
        ob += [tube('fr', [(-.0 + x * k, 3.95 + (y - 3.95) * k + .03 * (i % 2), .06) for i, (x, y) in enumerate(A)], .006, f, 5)]
    show(ob + [N.egg((-.45, 3.45, .08), (.045, .055, .03), ruß())])


# ---------------------------------------------------------------- Bruder Anselm
@modell
def skriptorium():
    """Schreibpult des Mönchs: schräge Platte mit bemalter Handschrift, Tintenhörner, Federn, Bücher unter der Platte (zwei Felder breit)"""
    m = dw()
    ob = [box('se', (x * 2.1, 1.05, 0), (.14, 2.1, 1.4), m, .03) for x in (-1, 1)] + [box('bo', (0, .55, 0), (4.1, .09, 1.2), dw(0), .02), box('so', (0, .10, 0), (4.3, .20, 1.5), m, .03), box('rw', (0, 1.1, -.60), (4.1, 1.9, .06), m, 0), box('ob', (0, 2.45, -.52), (4.4, .10, .55), dw(0), .03)]
    t, r, b, g = INK(), tri('zinnober', (.42, .05, .03), rough=.7), tri('lapis', (.06, .12, .36), rough=.7), BRASS()
    p = [box('pl', (0, 0, 0), (4.35, .10, 1.35), dw(0), .03), box('le', (0, .09, .64), (4.35, .12, .07), dw(0), .01)] + foliant((-.55, .05, 0), 1.55, 1.05, 0)
    p += [box('in', (-.55 - .55, .195, -.33), (.26, .012, .26), b, 0), box('in', (-.55 - .55, .205, -.33), (.16, .012, .16), g, 0), box('ra', (-.55 + .68, .165, 0), (.05, .012, .85), r, 0), box('mi', (-.55 + .38, .19, .18), (.42, .012, .34), b, 0), N.egg((-.55 + .38, .20, .18), (.10, .012, .12), g)]
    p += [box('pe', (1.15, .07, -.05), (.72, .015, .92), PAPER(), 0, (0, -.15, 0))] + [box('ze', (1.13, .085, -.35 + .1 * i), (.46, .006, .018), t, 0, (0, -.15, 0)) for i in range(5)]
    ob += [group(p, (0, 2.18, .22), (.34, 0, 0), 1)] + bookrow(-1.9, -.4, .60, -.1, .62, 9) + rolle((.5, .68, .1), 1.0, .08, (0, .1, 0), 0) + rolle((.75, .68, .1), 1.0, .08, (0, -.1, 0), 2) + [box('ka', (1.5, .82, 0), (.8, .45, .7), leather('kasse', (.14, .06, .03)), .03)]
    ob += [o for x, c in ((.3, t), (.55, r), (.8, b)) for o in (an(lathe('ti', [(.001, 0), (.09, 0), (.10, .12), (.06, .16), (.001, .14)], c), (x, 2.50, -.5)),)] + [tube('fe', [(.3, 2.6, -.5), (.18, 3.15, -.62)], [.008, .05], linen()), tube('fe', [(.55, 2.6, -.5), (.62, 3.12, -.66)], [.008, .05], linen())]
    show(ob + kerze((-1.7, 2.5, -.5), .45) + kerze((1.7, 2.5, -.5), .32) + kerze((1.92, 2.5, -.45), .2))


@modell
def betbank():
    """Gebetsbank mit Kniepolster, Andachtsbuch und Kerzen vor einem kleinen Wandbrett"""
    m = dw()
    ob = [box('kn', (0, .32, .35), (1.5, .14, .75), dw(0), .03), pil((0, .46, .35), (1.35, .18, .62), tri('samt2', (.20, .03, .05), .6, 1.4, rough=1), 3)] + [box('se', (x * .72, .95, -.35), (.10, 1.9, .55), m, .03) for x in (-1, 1)] + [box('pu', (0, 1.95, -.30), (1.6, .09, .75), dw(0), .02, (.25, 0, 0)), box('fu', (0, .10, 0), (1.6, .18, 1.5), m, .03)]
    ob += [group(foliant((0, 0, 0), .85, .55, 0), (0, 2.0, -.28), (.25, 0, 0), 1), box('wb', (0, 2.75, -1.10), (1.5, .09, .32), dw(0), .02)] + kerze((-.55, 2.80, -1.08), .36) + kerze((.55, 2.80, -1.08), .28)
    b = BRASS()
    ob += [an(ring('so', .24, .035, b, n=20), (0, 3.25, -1.08))] + [tube('st', [(.24 * math.cos(a), 3.25 + .24 * math.sin(a), -1.08), (.42 * math.cos(a), 3.25 + .42 * math.sin(a), -1.08)], [.03, .006], b) for a in np.linspace(0, TAU, 12, endpoint=False)]
    show(ob + [tube('gk', [(.55, 2.25, -.1), (.62, 1.7, .1), (.52, 1.45, .12), (.45, 1.7, .08), (.52, 2.2, -.1)], .022, alt(1, .7))])


@modell
def kerzenbaum():
    """Schmiedeeiserner Standleuchter mit sieben Kerzen und Wachstropfen"""
    e = iron()
    ob = [tube('st', [(0, .1, 0), (0, 2.6, 0)], .045, e)] + [tube('fu', [(0, .4, 0), (.42 * math.cos(a), .25, .42 * math.sin(a)), (.55 * math.cos(a), 0, .55 * math.sin(a))], .035, e) for a in (.5, 2.6, 4.7)] + [an(ring('ri', .62, .035, e, n=24), (0, 2.3, 0), (PI / 2, 0, 0))] + [tube('ar', [(0, 2.05, 0), (.62 * math.cos(a), 2.3, .62 * math.sin(a))], .022, e) for a in np.linspace(0, TAU, 6, endpoint=False)]
    for i, a in enumerate(np.linspace(0, TAU, 6, endpoint=False)):
        ob += kerze((.62 * math.cos(a), 2.33, .62 * math.sin(a)), .22 + .07 * (i * 2 % 5))
    show(ob + kerze((0, 2.6, 0), .45))


# ---------------------------------------------------------------- Gartenkünstlerin Flora
@modell
def statue():
    """Halb behauene Steinfigur auf dem Drehbock: der Kopf ist fertig, unten noch roher Block, Meißel und Splitter"""
    s, q = stein('marmor', 1.75), rnd(8)
    ob = [an(lathe('db', [(.001, .75), (.75, .75), (.78, .82), (.75, .90), (.001, .90)], alt(0), 16), (0, 0, 0)), tube('sp', [(0, .3, 0), (0, .8, 0)], .12, iron())] + [tube('be', [(.3 * math.cos(a), .75, .3 * math.sin(a)), (.75 * math.cos(a), 0, .75 * math.sin(a))], .07, alt()) for a in (.3, 1.87, 3.44, 5.0)]
    ob += [box('bl', (0, 1.35, 0), (.95, .90, .80), s, .08, (0, .15, 0)), box('bl', (.05, 1.75, 0), (.80, .45, .70), s, .12, (.05, .4, .05)), N.egg((0, 2.20, 0), (.34, .42, .26), s), N.egg((0, 2.45, .02), (.42, .18, .22), s), N.egg((0, 2.72, .02), (.11, .16, .11), s), N.egg((0, 2.98, .05), (.19, .24, .20), s), N.egg((0, 3.03, -.05), (.23, .24, .22), s), N.egg((0, 2.95, -.25), (.13, .13, .12), s), N.egg((0, 2.95, .25), (.03, .05, .04), s)]
    ob += [tube('ar', [(.38, 2.48, .02), (.52, 2.15, .15), (.20, 2.0, .36)], [.10, .085, .06], s), tube('ar', [(-.38, 2.48, .02), (-.50, 2.15, .12), (-.15, 1.98, .36)], [.10, .085, .06], s)] + [N.egg((.02 + .09 * math.cos(a), 2.06 + .05 * math.sin(a), .42), (.06, .05, .05), s) for a in (0, 1.3, 2.5, 3.8, 5)]
    ob += [box('sl', (q.uniform(-.95, .95), .05, q.uniform(-.95, .95)), tuple(q.uniform(.06, .17, 3)), s, .01, tuple(q.uniform(0, 3, 3))) for _ in range(14)]
    show(ob + [tube('me', [(.50, .94, .35), (.80, .96, .10)], .025, steel('meissel')), box('kl', (-.55, 1.0, .35), (.20, .20, .30), alt(0, 1.1), .04, (0, .5, 0)), tube('ks', [(-.55, 1.0, .35), (-.75, .96, -.05)], .03, alt())])


@modell
def rosenstock():
    """Rosenbogen im Kübel an der Wand, voller Blüten"""
    q, g = rnd(3), tri('rosenlaub', (.09, .17, .06), .5, 1.6, scale=7, rough=.8)
    R_ = [tri('rose%d' % i, c, .6, 1.5, scale=6, rough=.8) for i, c in enumerate(((.46, .04, .06), (.55, .24, .24), (.60, .50, .36)))]
    ob = [an(lathe('ku', [(.001, 0), (.42, 0), (.55, .62), (.62, .66), (.60, .76), (.50, .72), (.001, .62)], ton(0), 16), (0, 0, -.45)), box('sp', (-.55, 2.0, -1.05), (.07, 3.2, .06), alt(1, 1.1), .01), box('sp', (.55, 2.0, -1.05), (.07, 3.2, .06), alt(1, 1.1), .01)] + [box('sq', (0, 1.3 + .6 * i, -1.0), (1.5, .06, .05), alt(0, 1.1), .01) for i in range(4)]
    P = [[(0, .65, -.45), (-.35, 1.3, -.85), (-.50, 2.2, -.95), (-.25, 3.1, -.92), (.1, 3.55, -.9)], [(.05, .65, -.45), (.35, 1.4, -.85), (.55, 2.3, -.92), (.45, 3.2, -.9)], [(0, .65, -.4), (.05, 1.5, -.85), (-.05, 2.5, -.92)]]
    ob += [tube('ra', p, [.05, .04, .03, .02, .015][:len(p)], tri('rinde2', (.19, .14, .09), rough=1)) for p in P]
    vs, fs, B = [], [], []
    for p in P:
        for k in range(len(p) - 1):
            for _ in range(15):
                c = Vector(p[k]).lerp(Vector(p[k + 1]), q.random()) + Vector((q.normal() * .15, q.normal() * .08, abs(q.normal()) * .14))
                t, b, r = Vector(q.normal(size=3)).normalized(), Vector(q.normal(size=3)).normalized(), q.uniform(.08, .14)
                if k == 0 and c.y < 1.0:
                    continue
                fs.append(tuple(range(len(vs), len(vs) + 4)))
                vs += [c - t * r, c + b * r * .6, c + t * r, c - b * r * .6]
                if q.random() < .24:
                    B.append(c)
    ob += [obj('rl', vs, fs, g)] + [o for i, c in enumerate(B) for o in (N.egg((c.x, c.y, c.z + .10), (.10, .085, .08), R_[i % 3]), N.egg((c.x + .02, c.y + .02, c.z + .15), (.06, .05, .05), R_[i % 3]))]
    show(ob)


@modell
def staffelei():
    """Staffelei mit dem Gemälde eines Rosengartens, Farbpalette und Pinseln"""
    m, q = alt(1, 1.05), rnd(6)
    ob = [tube('b', [(x * .18, 3.6, -.35), (x * .75, 0, .35)], .05, m) for x in (-1, 1)] + [tube('b', [(0, 3.5, -.35), (0, 0, -1.0)], .05, m), box('le', (0, 1.35, .16), (1.7, .09, .20), alt(0), .02)]
    nx, ny = 300, 225
    I = np.zeros((ny, nx, 3))
    for j in range(ny):
        v = j / ny
        for i in range(nx):
            u = i / nx
            n = noise.noise(Vector((u * 7, v * 7, 3))) + .5 * noise.noise(Vector((u * 24, v * 24, 1)))
            h = .58 + .05 * math.sin(u * 6) + .03 * n
            c = (.38 + .2 * v, .46 + .1 * v + .05 * n, .50) if v > h else (.10 + .05 * n, .18 + .07 * n, .05)
            if v < h and abs(u - .5 - .12 * math.sin(v * 6)) < .13 * (1 - v * 1.3):
                c = (.44 + .06 * n, .34 + .05 * n, .20)
            I[j, i] = c
    for _ in range(330):
        x, y = q.random(), q.random() ** 1.3 * .56
        if abs(x - .5 - .12 * math.sin(y * 6)) < .15 * (1 - y * 1.3):
            continue
        r, c = 2 + int((1 - y / .6) * 5), ((.52, .05, .08), (.60, .30, .30), (.64, .55, .40), (.44, .10, .26))[int(q.integers(0, 4))]
        a, b = int(x * nx), int(y * ny)
        Y, X = np.ogrid[:ny, :nx]
        I[(X - a) ** 2 + (Y - b) ** 2 < r * r] = np.array(c) * q.uniform(.75, 1.15)
    w, h = 1.75, 1.31
    vs = [((i / (nx - 1) - .5) * w, (j / (ny - 1) - .5) * h, 0) for j in range(ny) for i in range(nx)]
    fs = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    o = obj('bild', vs, fs, mat('gartenbild', [(0, (1, 1, 1)), (1, (1, 1, 1))], rough=.7, bump=0, ao=0))
    o.data.attributes.new('farbe', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.c_[I.reshape(-1, 3).clip(0, 1), np.ones(nx * ny)].astype(np.float32).ravel())
    b = [an(o, (0, 0, .045)), box('ra', (0, 0, 0), (w + .06, h + .06, .07), alt(0, 1.2), .01)]
    ob += [group(b, (0, 2.06, .06), (-.13, 0, 0), 1)]
    p = [an(lathe('pa', [(.001, 0), (.34, 0), (.34, .03), (.001, .03)], alt(0, 1.2), 14), (0, 0, 0))] + [N.egg((.22 * math.cos(a), .05, .22 * math.sin(a)), (.05, .03, .05), tri('klecks%d' % i, c, rough=.3)) for i, (a, c) in enumerate(((.3, (.5, .04, .05)), (1.1, (.6, .42, .05)), (1.9, (.1, .25, .07)), (2.7, (.07, .13, .4)), (3.5, (.6, .56, .48))))]
    show(ob + [group(p, (.72, 1.46, .42), (.2, .4, 0), 1)] + [tube('pi', [(.55 + .07 * i, 1.47, .30), (.35 + .1 * i, 1.50, .62)], .012, alt(0)) for i in range(3)])


@modell
def auf_garten():
    """Gartenmodell auf dem Tisch: Beete, Hecken, Brunnen und Wege im Kleinen"""
    g, e, w, k = tri('moosgruen', (.13, .20, .07), .6, 1.4, scale=12, rough=1, bump=.6), tri('heckgruen', (.07, .13, .04), .5, 1.6, scale=12, rough=1), stein('kies', 1.9), rnd(4)
    ob = [box('pl', (0, .04, 0), (2.0, .08, 1.3), alt(0, 1.2), .01), box('ra', (0, .09, 0), (1.9, .04, 1.2), g, 0), box('we', (0, .12, 0), (1.9, .02, .16), w, 0), box('we', (0, .121, 0), (.16, .02, 1.2), w, 0)] + [box('he', (x * .95, .17, 0), (.08, .18, 1.2), e, .02) for x in (-1, 1)] + [box('he', (x * .5, .17, z * .60), (.84, .18, .08), e, .02) for x in (-1, 1) for z in (-1, 1)]
    ob += [an(lathe('br', [(.24, .1), (.25, .22), (.20, .22), (.19, .16), (.05, .16), (.04, .34), (.12, .38), (.001, .36)], stein('marmor', 1.75), 14), (0, .03, 0))]
    B = [(.48, .05, .07), (.56, .40, .06), (.26, .12, .42), (.60, .52, .42)]
    for i, (x, z) in enumerate(((-.5, -.32), (.5, -.32), (-.5, .32), (.5, .32))):
        ob += [N.egg((x + k.uniform(-.28, .28), .16, z + k.uniform(-.18, .18)), (.05, .05, .05), tri('bb%d' % i, B[i], rough=.8)) for _ in range(9)]
    show(ob + [an(lathe('ba', [(.12, 0), (.001, .34)], e, 7), (x * .78, .20, z * .46)) for x in (-1, 1) for z in (-1, 1)])


# ---------------------------------------------------------------- Baumeister Baldur
@modell
def hausmodell():
    """Großes Fachwerkmodell auf dem Tisch, das Dach halb offen, dazu Maßstab und Pläne (zwei Felder breit)"""
    p, f, d = tri('modellputz', (.56, .49, .36), .8, 1.15, scale=4, rough=1), dw(), tri('schindel', (.26, .10, .06), .5, 1.6, scale=9, stretch=(1, 4, 1), rough=.9, bump=.8)
    ob = alttisch(1.08) + [box('gr', (-.35, 1.54, 0), (2.5, .10, 1.45), tri('moosgruen', (.13, .20, .07), .6, 1.4, scale=12, rough=1, bump=.6), .01)]
    X, Y = -.35, 1.59
    ob += [box('eg', (X, Y + .32, 0), (1.7, .64, .95), stein('bruch', .85), .01), box('og', (X, Y + .97, 0), (1.85, .66, 1.05), p, .01)]
    for z in (-.53, .53):
        ob += [box('ba', (X + x, Y + .97, z), (.07, .66, .05), f, 0) for x in np.linspace(-.9, .9, 6)] + [box('ba', (X, Y + y, z), (1.87, .07, .06), f, 0) for y in (.65, .97, 1.29)] + [box('ba', (X + x, Y + .81, z), (.06, .46, .045), f, 0, (0, 0, x)) for x in (-.72, .72)] + [box('fe', (X + x, Y + 1.12, z * 1.01), (.2, .2, .03), ruß(), 0) for x in (-.36, .36)]
    ob += [box('ba', (X + x, Y + .97, z), (.05, .66, .07), f, 0) for x in (-.93, .93) for z in (-.5, 0, .5)] + [box('tu', (X + .1, Y + .25, .485), (.28, .48, .03), alt(1, .8), .01)] + [box('fe', (X + x, Y + .36, .485), (.22, .2, .03), ruß(), 0) for x in (-.5, .6)]
    for s in (-1, 1):
        if s < 0:
            ob += [box('da', (X, Y + 1.68, s * .33), (2.05, .07, 1.05), d, .01, (-s * -.88, 0, 0))]
        else:
            ob += [box('da', (X - .58, Y + 1.68, s * .33), (.90, .07, 1.05), d, .01, (.88, 0, 0))]
    ob += [box('sp', (X + x, Y + 1.66, .32), (.05, .05, 1.0), alt(2, 1.1), 0, (.88, 0, 0)) for x in (.05, .3, .55, .8, .98)] + [box('fi', (X, Y + 2.05, 0), (2.0, .07, .07), f, 0), box('sc', (X - .6, Y + 2.05, -.2), (.22, .55, .22), ziegel(), .01)]
    ob += rolle((1.35, 1.57, -.3), .95, .08, (0, .5, 0), 1) + rolle((1.55, 1.57, .1), .95, .07, (0, .2, 0), 0) + [box('wi', (1.3, 1.51, .55), (.8, .03, .10), BRASS(), 0, (0, .2, 0)), box('wi', (1.65, 1.51, .35), (.10, .03, .5), BRASS(), 0, (0, .2, 0))]
    show(ob + [box('zi', (-1.3 + .32 * i, .52 + .17 * (i // 3), .05 * i - .1), (.50, .16, .26), ziegel(), .02, (0, .1 * i, 0)) for i in range(5)] + [box('ki', (1.1, .70, 0), (.9, .5, .7), grau(0), .02)])


@modell
def bauplan():
    """Großer Bauplan an der Wand: Grundriss und Giebel mit Maßlinien, blau auf Pergament"""
    t, b = INK(), tri('plantinte', (.05, .10, .26), rough=.9)
    ob = [box('pa', (0, 3.05, .04), (3.1, 2.15, .012), PAPER(), 0)] + [tube('st', [(-1.65, y, .05), (1.65, y, .05)], .055, dw(0)) for y in (1.96, 4.14)]
    L = lambda p, r=.014, m=b: tube('li', [(x, y, .055) for x, y in p], r, m, 5, True, 1)
    S = lambda *p, **k: [L(p[i:i + 2], **k) for i in range(len(p) - 1)]
    ob += S((-1.35, 2.25), (-.05, 2.25), (-.05, 3.35), (-1.35, 3.35), (-1.35, 2.25), r=.022) + S((-.75, 2.25), (-.75, 2.9)) + S((-1.35, 2.9), (-.45, 2.9)) + S((-1.35, 2.12), (-.05, 2.12), r=.008, m=t) + S((-1.35, 2.07), (-1.35, 2.17), r=.008, m=t) + S((-.05, 2.07), (-.05, 2.17), r=.008, m=t)
    ob += S((.30, 2.25), (1.30, 2.25), (1.30, 3.05), (.80, 3.75), (.30, 3.05), (.30, 2.25), r=.022) + S((.30, 3.05), (1.30, 3.05)) + S((.30, 2.65), (1.30, 2.65)) + S((.65, 2.25), (.65, 2.55), (.90, 2.55), (.90, 2.25)) + S((.30, 2.65), (.55, 3.05)) + S((1.30, 2.65), (1.05, 3.05)) + S((1.42, 2.25), (1.42, 3.75), r=.008, m=t)
    show(ob + [box('ti', (-.9 + .05 * i, 3.85 - .13 * i, .05), (.9 - .2 * i, .035, .005), t, 0) for i in range(3)])


@modell
def messzeug():
    """Messlatten, Setzwaage, Senklot, Kelle und Mörteleimer"""
    r, w = tri('klotzrot', (.34, .08, .05), .8, 1.2, rough=.8), tri('lattenweiss', (.56, .52, .44), .8, 1.2, rough=.8)
    ob = [box('la', (-.85 + .02 * i, .28 + .5 * i, .15 - .16 * i), (.14, .5, .06), (r, w)[i % 2], .005, (-.31, 0, .04)) for i in range(7)] + [box('la', (-.45, 1.6, -.45), (.10, 3.2, .06), alt(1, 1.2), .005, (-.30, 0, -.02))]
    k = [box('sw', (s * .42, 0, 0), (.09, 1.3, .07), alt(1, 1.1), .01, (0, 0, s * .62)) for s in (-1, 1)] + [box('sq', (0, -.25, 0), (.75, .09, .07), alt(0, 1.1), .01), tube('sl', [(0, .45, .05), (0, -.35, .05)], .008, TWINE()), an(lathe('lo', [(.001, -.16), (.05, 0), (.03, .05), (.001, .06)], BRASS(), 8), (0, -.38, .05))]
    ob += [group(k, (.45, 2.05, -1.05), (-.10, 0, .0), 1)]
    ob += [an(lathe('ei', [(.001, .04), (.34, .04), (.42, .70), (.38, .70), (.30, .1)], alt(1, .9), 14), (.45, 0, -.1)), an(lathe('mo', [(.37, .55), (.15, .62), (.001, .66)], tri('moertel', (.34, .32, .28), .7, 1.3, scale=8, rough=1, bump=.8), 14), (.45, 0, -.1)), an(lathe('re', [(.40, .5), (.42, .55), (.41, .6)], iron(), 14), (.45, 0, -.1)), tube('kg', [(.40, .8, -.05), (.20, 1.15, .1)], .035, alt()), prism('ke', [(-.14, 0), (.14, 0), (0, -.36)], .02, steel('kelle'), 0)]
    ob[-1].location, ob[-1].rotation_euler = (.45, .78, -.07), (.4, 0, .4)
    show(ob + [box('zi', (-.55 + .5 * (i % 2) + .2 * (i // 2 % 2), .09 + .17 * (i // 2), .72 - .05 * (i // 2)), (.46, .16, .26), ziegel(), .02, (0, .05 * i, 0)) for i in range(5)])


# ---------------------------------------------------------------- Croupier Kasimir
@modell
def kartenspiel():
    """Achteckiges Spieltischchen mit grünem Tuch, Karten, Münzen und Weinglas"""
    t, r = tri('spieltuch', (.045, .13, .07), .7, 1.3, scale=8, rough=1), tri('kartenrot', (.40, .04, .04), rough=.6)
    ob = [an(lathe('pl', [(.001, 1.50), (.95, 1.50), (1.02, 1.46), (1.0, 1.34), (.001, 1.34)], dw(), 8), (0, 0, 0)), an(lathe('tu', [(.84, 1.505), (.001, 1.508)], t, 8), (0, 0, 0)), an(lathe('fu', [(.14, 1.34), (.10, 1.0), (.20, .7), (.10, .45), (.16, .3)], dw(), 10), (0, 0, 0))] + [tube('be', [(0, .38, 0), (.45 * math.cos(a), .22, .45 * math.sin(a)), (.66 * math.cos(a), 0, .66 * math.sin(a))], .07, dw()) for a in (.5, 2.6, 4.7)]
    K = lambda x, z, a, y, c: [box('ka', (x, 1.515 + y, z), (.20, .008, .30), PAPER(), 0, (0, a, 0))] + [box('kb', (x, 1.521 + y, z), (.10, .006, .14), c, 0, (0, a, 0))]
    ob += [o for i in range(5) for o in K(-.25 + .15 * i, .42 + .03 * abs(i - 2), .3 - .15 * i, .004 * i, r if i % 2 else INK())] + [box('st', (-.15, 1.56, -.15), (.21, .09, .31), r, .005, (0, .2, 0))] + [o for i in range(3) for o in K(.22 + .24 * i - .1, -.15, 0, 0, r if i % 2 else INK())]
    w = tri('weinglas', (.20, .02, .04), .7, 1.5, rough=.05, Coat_Weight=1)
    show(ob + muenzen((-.68, 1.51, -.25), 5, 4) + muenzen((.48, 1.51, .22), 4, 8) + [an(lathe('wg', [(.001, 0), (.09, 0), (.02, .03), (.02, .16), (.10, .26), (.09, .38), (.001, .34)], w, 12), (.55, 1.51, -.50))] + kerze((-.35, 1.51, -.60), .28))


@modell
def regal_wein():
    """Weinregal mit liegenden Flaschen in Rauten, oben Karaffe und Zinnbecher"""
    m = dw()
    ob = gestell(2.9, m) + [box('d', (0, 2.94, -.72), (2.5, .12, 1.1), dw(0), .03), brett(.25, m=dw(0))]
    ob += [box('di', (0, 1.55, -.78), (.07, 3.25, .78), dw(), 0, (0, 0, s * .70)) for s in (-1, 1)] + [box('di', (x, y, -.78), (.07, 1.55, .78), dw(), 0, (0, 0, s * .70)) for x, y, s in ((-.55, .85, 1), (.55, .85, -1), (-.55, 2.25, -1), (.55, 2.25, 1))]
    for i, (x, y) in enumerate(((0, .55), (-.16, .72), (.16, .72), (0, .92), (-.85, 1.35), (-.72, 1.55), (-.88, 1.72), (.85, 1.35), (.72, 1.55), (.88, 1.72), (0, 2.2), (-.17, 2.4), (.17, 2.4), (0, 2.58), (-.42, 1.5), (.42, 1.55), (-.05, 1.1))):
        g = tri('weinfl%d' % (i % 3), [(.03, .07, .03), (.09, .035, .02), (.03, .05, .06)][i % 3], .7, 1.5, rough=.08, Coat_Weight=1)
        ob += [turned(lathe('fl', [(.001, -.45), (.105, -.45), (.11, .05), (.045, .22), (.042, .42), (.055, .44), (.001, .44)], g, 10))]
        an(ob[-1], (x, y, -.78))
    b = BRASS()
    ob += [an(lathe('ka', [(.001, 0), (.20, .01), (.24, .16), (.07, .40), (.06, .58), (.10, .64), (.001, .6)], tri('weinglas', (.20, .02, .04), .7, 1.5, rough=.05, Coat_Weight=1), 14), (-.5, 3.0, -.7))] + [an(lathe('be', [(.001, 0), (.10, 0), (.05, .05), (.05, .12), (.12, .2), (.12, .34), (.10, .34), (.001, .2)], steel('zinn'), 12), (x, 3.0, z)) for x, z in ((.05, -.6), (.35, -.85))]
    show(ob + kerze((.85, 3.0, -.7), .34))


@modell
def garderobe():
    """Kleiderständer mit dunklem Gehrock, Hut, Gehstock und polierten Schuhen"""
    m, t = dw(), tri('gehrock', (.045, .045, .07), .6, 1.6, scale=5, rough=.9)
    ob = [tube('st', [(0, .1, -.5), (0, 3.6, -.5)], .06, m), an(lathe('ku', [(.08, 3.55), (.10, 3.68), (.001, 3.78)], m, 10), (0, 0, -.5))] + [tube('fu', [(0, .35, -.5), (.48 * math.cos(a), .15, -.5 + .48 * math.sin(a)), (.6 * math.cos(a), 0, -.5 + .6 * math.sin(a))], .05, m) for a in (.3, 1.87, 3.44, 5.0)] + [tube('ha', [(0, 3.1, -.5), (.35 * math.cos(a), 3.2, -.5 + .35 * math.sin(a)), (.40 * math.cos(a), 3.42, -.5 + .40 * math.sin(a))], .03, m) for a in (.2, 1.6, 3.2, 4.7)]
    def f(u, v):
        a = u * TAU
        w = .34 + .30 * v ** .6 + .05 * math.sin(a * 6) * v
        return .05 + w * math.cos(a) * (1.25 if v < .3 else 1.05), 3.05 - 1.95 * v, -.30 + w * .62 * math.sin(a)
    ob += [grid('ro', f, 22, 8, t, wrapu=True, raw=True), N.egg((.05, 3.05, -.30), (.42, .14, .22), t), tube('rv', [(-.02, 3.05, -.05), (.08, 2.3, .10), (.07, 1.2, .16)], .025, tri('samt2', (.20, .03, .05), rough=1))] + [N.egg((.17, 2.5 - .25 * i, .12 + .01 * i), (.03, .03, .02), BRASS()) for i in range(4)] + [tube('ae', [(s * .42 + .05, 3.0, -.28), (s * .62 + .05, 2.4, -.15), (s * .60 + .05, 1.85, -.1)], [.14, .13, .11], t) for s in (-1, 1)]
    ob += [an(lathe('hu', [(.42, 0), (.44, .03), (.24, .05), (.22, .36), (.001, .38)], tri('hut', (.03, .028, .03), rough=.7), 16), (-.38, 3.40, -.50), (0, 0, .15)), an(lathe('hb', [(.25, .06), (.245, .12)], tri('samt2', (.20, .03, .05), rough=1), 16), (-.38, 3.40, -.50), (0, 0, .15))]
    show(ob + [tube('gs', [(.72, 0, .1), (.62, 2.0, -.35)], .03, m), N.egg((.62, 2.05, -.36), (.07, .07, .07), BRASS())] + [o for x in (-.55, -.25) for o in (N.egg((x, .11, .45), (.11, .10, .27), leather('lack', (.035, .02, .018))), box('so', (x, .025, .45), (.20, .05, .52), ruß(), .01))])


# ---------------------------------------------------------------- Croupière Bella
@modell
def schminktisch():
    """Frisiertisch mit ovalem Spiegel, Flakons, Puderquaste und Schmuckkästchen"""
    m = tri('lackweiss', (.52, .44, .34), .8, 1.15, scale=3, rough=.5)
    ob = [box('pl', (0, 1.60, -.55), (2.2, .10, 1.05), m, .03), box('ko', (0, 1.38, -.55), (2.0, .34, .90), m, .02)] + [tube('b', [(x * .92, 1.3, -.55 + z * .38), (x * .98, .6, -.55 + z * .42), (x * .90, 0, -.55 + z * .40)], [.07, .05, .035], m) for x in (-1, 1) for z in (-1, 1)] + [o for x in (-.5, .5) for o in (box('sl', (x, 1.38, -.09), (.85, .24, .03), m, .01), N.egg((x, 1.38, -.05), (.04, .04, .04), BRASS()))]
    sp, b = tri('spiegelglas', (.40, .46, .48), .85, 1.25, scale=1.5, rough=.05, metal=.3), BRASS()
    ob += [N.egg((0, 2.65, -.98), (.58, .80, .04), sp)] + [tube('sr', [(.62 * math.cos(a), 2.65 + .84 * math.sin(a), -.97) for a in np.linspace(0, TAU, 25)], .05, b)] + [tube('sh', [(x, 1.6, -.97), (x * 1.05, 2.5, -.97)], .04, b) for x in (-.66, .66)] + [N.egg((0, 3.55, -.97), (.14, .10, .05), b)]
    F = [(.36, .10, .18), (.14, .24, .34), (.48, .34, .08)]
    for i, (x, z) in enumerate(((-.85, -.75), (-.62, -.60), (-.80, -.42))):
        ob += [an(lathe('fl', [(.001, 0), (.10, .01), (.13, .12), (.04, .22), (.04, .27), (.001, .27)], tri('flakon%d' % i, F[i], .7, 1.5, rough=.06, Coat_Weight=1), 10), (x, 1.65, z)), N.egg((x, 1.96, z), (.05, .06, .05), b)]
    ob += [an(lathe('pu', [(.001, 0), (.17, 0), (.18, .10), (.15, .10), (.001, .08)], tri('porzellan', (.60, .54, .48), rough=.3), 14), (.25, 1.65, -.40)), N.egg((.25, 1.80, -.40), (.12, .08, .12), tri('quaste', (.58, .40, .38), .8, 1.2, scale=12, rough=1)), box('sk', (.78, 1.77, -.65), (.42, .24, .32), leather('ringk', (.16, .05, .03)), .02), box('sd', (.78, 1.98, -.80), (.42, .26, .05), leather('ringk', (.16, .05, .03)), .01, (-.25, 0, 0))]
    ob += [N.egg((.62 + .055 * i, 1.91 - .02 * abs(i - 3), -.50 + .012 * i * i), (.028, .028, .028), tri('perlen', (.62, .58, .50), rough=.15)) for i in range(7)] + [an(box('bu', (0, 0, 0), (.34, .04, .11), dw(0), .02), (-.15, 1.68, -.25), (0, .4, 0))]
    show(ob + kerze((.55, 1.65, -.9), .30) + kerze((-.45, 1.65, -.9), .36))


@modell
def kleiderpuppe():
    """Schneiderpuppe mit dem roten Abendkleid der Croupière"""
    r, m = tri('abendkleid', (.30, .035, .055), .55, 1.6, scale=4, rough=.55), dw()
    def f(u, v):
        a = u * TAU
        w = (.34 - .10 * math.sin(v / .32 * PI / 2) if v < .32 else .24 + .62 * ((v - .32) / .68) ** 1.25) + .07 * math.sin(a * 8) * max(0, v - .35)
        b = .06 * math.exp(-((v - .12) / .08) ** 2) * max(0, math.sin(a))
        return w * math.cos(a), 2.95 - 2.55 * v, (w * .78 + b) * math.sin(a)
    ob = [grid('kl', f, 30, 14, r, wrapu=True, raw=True), N.egg((0, 2.95, 0), (.34, .13, .24), linen()), an(lathe('ha', [(.10, 0), (.09, .22), (.12, .25), (.001, .32)], linen(), 12), (0, 3.02, 0)), tube('st', [(0, .1, 0), (0, .6, 0)], .05, m)] + [tube('fu', [(0, .25, 0), (.5 * math.cos(a), 0, .5 * math.sin(a))], .045, m) for a in (.5, 2.6, 4.7)]
    ob += [an(lathe('gu', [(.255, 0), (.262, .05), (.255, .10)], BRASS(), 20), (0, 2.05, 0), (0, 0, 0))] + [N.egg((.16 * math.sin(a), 2.95 - .12 * math.cos(a) ** 2, .17 + .06 * math.cos(a)), (.03, .03, .03), tri('perlen', (.62, .58, .50), rough=.15)) for a in np.linspace(-1.4, 1.4, 9)]
    show(ob + [grid('sa', lambda u, v: ((lambda a: (.86 + .05 * v) * math.cos(a) + .07 * math.sin(a * 8) * math.cos(a))(u * TAU), .42 - .10 * v, (lambda a: (.68 + .05 * v) * math.sin(a))(u * TAU)), 30, 2, BRASS(), wrapu=True, raw=True)])


@modell
def polstertruhe():
    """Gepolsterte Sitztruhe mit Kissen und einem Fächer"""
    m, s = dw(), tri('rosenstoff', (.34, .13, .15), .6, 1.4, scale=6, rough=1)
    ob = [box('ko', (0, .42, 0), (2.1, .70, 1.0), m, .03), box('so', (0, .06, 0), (2.2, .12, 1.1), dw(0), .02), pil((0, .92, 0), (2.15, .32, 1.05), s, 5)] + [N.egg((x, .90, .53), (.03, .03, .02), BRASS()) for x in np.linspace(-.95, .95, 9)] + [box('fu', (x, .44, .51), (.55, .45, .03), dw(0), .02) for x in (-.68, 0, .68)]
    ob += [pil((-.70, 1.25, -.15), (.62, .55, .28), tri('goldstoff', (.44, .31, .11), .6, 1.4, scale=6, rough=.9), 3, (-.5, .3, 0)), pil((-.25, 1.18, .05), (.52, .46, .26), tri('creme', (.52, .44, .34), rough=1), 3, (-.7, -.2, 0))]
    show(ob + [box('fa', (.55 + .22 * math.cos(a), 1.10 + .004 * i, .1 - .22 * math.sin(a)), (.46, .012, .06), (tri('faecher', (.10, .05, .07), rough=.8), BRASS())[i % 2], 0, (0, a, 0)) for i, a in enumerate(np.linspace(.4, 2.7, 10))])


# ---------------------------------------------------------------- Kaserne
@modell
def regal_helm():
    """Offenes Regal der Burgwache: Helme, gefaltete Waffenröcke, Stiefelpaare, Köcher"""
    m, s, b = alt(1, .8), steel('helm'), tri('waffenrock', (.09, .13, .25), .7, 1.3, scale=6, rough=1)
    ob = gestell(3.4, m) + [brett(y, m=alt(0, .8)) for y in (.30, 1.35, 2.30)] + [box('d', (0, 3.44, -.78), (2.46, .10, .96), alt(0, .75), .03)]
    for x in (-.70, .0, .70):
        ob += [an(lathe('he', [(.25, 0), (.26, .18), (.22, .38), (.10, .50), (.001, .54)], s, 14), (x, 2.36, -.66)), box('na', (x, 2.38, -.40), (.06, .26, .03), s, .005), an(lathe('hr', [(.262, .0), (.275, .03), (.262, .07)], BRASS(), 14), (x, 2.38, -.66))]
    ob += [box('wr', (x, 1.47 + .11 * i, -.66), (.62, .10, .56), b if (i + k) % 2 else linen(), .03, (0, .05 * i, 0)) for k, x in enumerate((-.68, .02)) for i in range(4 - k)] + [an(lathe('ko', [(.001, 0), (.15, 0), (.18, .72), (.14, .72), (.001, .3)], leather('koecher', (.16, .08, .035)), 10), (.68, 1.40, -.66), (0, 0, -.12))] + [tube('pf', [(.72 + .04 * i, 1.8, -.72 + .04 * i), (.78 + .05 * i, 2.22, -.72 + .04 * i)], [.012, .035], linen()) for i in range(4)]
    l = leather('stiefel', (.10, .05, .025))
    show(ob + [o for x in (-.82, -.52, -.05, .25, .65, .92) for o in (an(lathe('sc', [(.001, .05), (.11, .05), (.10, .25), (.14, .62), (.11, .60), (.001, .4)], l, 9), (x, .34, -.78)), N.egg((x, .43, -.60), (.11, .09, .24), l))])


@modell
def trommel():
    """Marschtrommel mit Schlägeln und Signalhorn auf einem Tischchen"""
    b, r = tri('trommelblau', (.08, .13, .26), .7, 1.3, scale=4, rough=.7), tri('klotzrot', (.34, .08, .05), .8, 1.2, rough=.8)
    ob = [an(lathe('tr', [(.62, .05), (.62, 1.05)], b, 20), (-.2, 0, 0)), an(lathe('fe', [(.60, 1.08), (.3, 1.09), (.001, 1.09)], tri('fellhaut', (.60, .52, .38), rough=.8), 20), (-.2, 0, 0))] + [an(lathe('re', [(.62, y), (.67, y), (.67, y + .12), (.62, y + .12)], r, 20), (-.2, 0, 0)) for y in (.0, .98)]
    ob += [tube('sc', [(-.2 + .65 * math.cos(a), .12, .65 * math.sin(a)), (-.2 + .65 * math.cos(a + .2), .98, .65 * math.sin(a + .2))], .015, linen()) for a in np.linspace(0, TAU, 12, endpoint=False)] + [tube('sc', [(-.2 + .65 * math.cos(a), .12, .65 * math.sin(a)), (-.2 + .65 * math.cos(a - .2), .98, .65 * math.sin(a - .2))], .015, linen()) for a in np.linspace(0, TAU, 12, endpoint=False)]
    show(ob + [tube('sl', [(-.55, 1.14, .2 + .15 * i), (.25, 1.14, -.1 + .2 * i)], [.045, .025], alt(0, 1.2)) for i in range(2)] + [tube('ho', [(.62, .10, .5), (.85, .12, .1), (.75, .15, -.35), (.55, .22, -.55)], [.16, .09, .05, .025], BRASS())])


@modell
def umzugsregal():
    """Leeres Regal im verlassenen Haus: ein Brett hängt herunter, ein paar vergessene Dinge"""
    m = grau()
    ob = gestell(3.5, m, .02) + [brett(y, m=grau(0)) for y in (.40, 1.40)] + [box('b', (.05, 2.32, -.78), (2.1, .09, .82), grau(0), .015, (0, 0, -.22)), box('d', (0, 3.54, -.78), (2.46, .10, .96), grau(0, .9), .03)]
    ob += topf((-.6, 1.45, -.66), 1.2, 1) + phiole((.72, 2.14, -.66), 0, 1.1) + [box('bu', (.45, 1.50, -.64), (.62, .12, .46), leather('st0', (.20, .06, .04)), .02, (0, .3, 0))] + [an(lathe('sc', [(.001, .01), (.14, .01), (.30, .18), (.27, .18), (.001, .05)], ton(1)), (.3, .45, -.62))]
    show(ob + [tube('fa', [(-1.0, 3.45, -.4), (-.6, 3.30, -.38), (-.2, 3.47, -.4)], .006, tri('spinnfaden', (.42, .41, .38), rough=1), 5)])


# ---------------------------------------------------------------- Feuerstellen und Teppiche, damit nicht in jedem Haus dasselbe Stück steht
def feuer(y=.28, z=.1, k=1):
    lg = wood('scheit', (.7, .6, .5), 0)
    return [tube('sch', [(-.5 * k, y, z - .1), (.5 * k, y + .03, z + .1)], .11, lg), tube('sch', [(-.45 * k, y + .05, z + .25), (.45 * k, y, z - .15)], .10, lg)] + flame((0, y + .06, z + .05), 1.0 * k, .40 * k, .7, 4) + glut((0, y - .1, z), .5 * k, 9)


@modell
def kamin_ziegel():
    """Backsteinkamin mit Rundbogen und dunklem Holzsims"""
    z, s, q, ob = ziegel(), stein('platte', .7), rnd(8), []
    for r in range(11):
        y = .22 + r * .235
        for i in range(6):
            x = -1.02 + i * .41 + (.0 if r % 2 else .10) - .05
            if abs(x) < .78 and y < 1.25 or (x / .80) ** 2 + ((y - 1.2) / .72) ** 2 < 1 and y >= 1.2:
                continue
            ob.append(box('z', (x, y, -.42 + .02 * q.normal()), (.385, .21, 1.5), z, .025))
    ob += [box('bo', (.76 * math.cos(t), 1.18 + .76 * math.sin(t), .36), (.30, .16, .22), z, .02, (0, 0, t)) for t in np.linspace(.05, PI - .05, 11)]
    ob += [box('h', (0, .06, .05), (2.45, .13, 2.3), s, .04), box('rw', (0, 1.0, -1.05), (1.8, 2.0, .1), ruß(), 0), box('si', (0, 2.84, -.25), (2.55, .20, 1.95), alt(0, .55), .05)]
    ob += [box('ko', (x * .95, 2.62, .42), (.22, .28, .42), alt(0, .5), .03) for x in (-1, 1)]
    for r in range(8):
        w = .98 - r * .045
        ob += [box('ab', (x * w * .5 + (.05 if r % 2 else -.05), 3.06 + r * .235, -.62), (w, .215, .95 - .03 * r), z, .025) for x in (-.5, .5)]
    ob += feuer() + kerze((-.95, 2.94, .2), .4) + kerze((-.70, 2.94, .05), .25) + [box('bu', (.62 + i * .13, 3.14, .05), (.11, .40 - .04 * (i % 2), .30), tri('bu%d' % i, CLR[i % 3], .5, 1.1, rough=.7), .01, (0, 0, .03 * i)) for i in range(4)]
    show(ob)


@modell
def kamin_lehm():
    """Rund verputzter Lehmkamin wie in alten Bauernhäusern, mit Nische und Holzbalken"""
    l, ob = tri('lehmputz', (.55, .46, .34), .75, 1.15, scale=3, rough=1, bump=.35), []
    def f(u, v):
        y = .05 + v * 4.7
        k = 1.12 - .10 * v if v < .5 else 1.07 - .62 * ((v - .5) / .5) ** .8
        a = u * PI
        c, s = math.cos(a), math.sin(a)
        w = .02 * noise.noise(Vector((c * 2, y * 1.5, s * 2)))
        return (k + w) * abs(c) ** .55 * (1 if c > 0 else -1), y, -1.2 + (k * 1.55 + w) * abs(s) ** .6 if v < .5 else -1.2 + (k * 1.55) * abs(s) ** .6
    ob += [grid('putz', f, 40, 34, l, raw=True), box('ab', (0, 4.62, -.72), (.80, .06, .84), ruß(), 0)]
    o = prism('loch', [(-.66, .15), (.66, .15)] + [(.66 * math.cos(t), 1.05 + .58 * math.sin(t)) for t in np.linspace(0, PI, 11)], .05, ruß(), 0)
    o.location = (0, 0, .56)
    ob += [o, box('h', (0, .07, .35), (2.4, .14, 1.9), stein('bruch', .8), .06)]
    ob += [box('st', (.76 * math.cos(t), 1.05 + .68 * math.sin(t), .58), (.26, .18, .20), stein('bruch'), .05, (0, 0, t)) for t in np.linspace(.0, PI, 10)] + [box('st', (x * .77, .3 + i * .25, .58), (.20, .23, .20), stein('bruch'), .05) for x in (-1, 1) for i in range(3)]
    ob += [box('ba', (0, 2.25, .55), (2.35, .22, .40), alt(0, .6), .05)] + [group(feuer(.26, .78, .85), (0, 0, 0), (0, 0, 0), 1)]
    ob += [an(lathe('kr', [(.001, 0), (.13, 0), (.19, .15), (.10, .32), (.12, .36), (.001, .36)], N.clay()), (-.75, 2.36, .55)), an(lathe('te', [(.001, .0), (.20, .02), (.22, .05), (.001, .04)], N.clay()), (.60, 2.58, .48), (1.35, 0, 0))] + kerze((.05, 2.36, .6), .3)
    show(ob)


@modell
def kachelofen():
    """Grüner Kachelofen auf Steinfuß mit Ofenbank"""
    k, k2, s, ob = tri('kachel', (.030, .085, .055), .7, 1.3, scale=3, rough=.25), tri('kachel2', (.045, .12, .075), .7, 1.3, scale=3, rough=.22), stein('bruch', .8), []
    ob += [box('fu', (0, .30, -.35), (2.35, .60, 1.75), s, .06), box('u', (0, 1.45, -.38), (2.10, 1.75, 1.55), k, .03), box('s1', (0, 2.38, -.38), (2.30, .14, 1.72), k2, .04), box('o', (0, 3.15, -.45), (1.72, 1.42, 1.25), k, .03), box('s2', (0, 3.92, -.45), (1.92, .15, 1.42), k2, .04), box('kr', (0, 4.06, -.45), (1.5, .16, 1.05), k, .05)]
    for w, y0, n, m, zz in ((2.1, .84, 4, 3, .40), (1.72, 2.72, 3, 2, .18)):
        b = w / n
        for i in range(n):
            for j in range(m):
                x, y = -w / 2 + b * (i + .5), y0 + j * .56
                if m == 3 and i in (1, 2) and j < 2:
                    continue
                ob += [box('ka', (x, y, zz), (b * .90, .50, .06), k2, .025), N.egg((x, y, zz + .03), (b * .24, .13, .04), k)]
    ob += [box('t', (0, 1.10, .40), (.98, 1.02, .08), iron(), .02), box('gl', (0, 1.02, .435), (.72, .62, .03), ruß(), 0)] + [box('gi', (x * .18, 1.02, .46), (.04, .62, .03), iron(), 0) for x in (-2, -1, 0, 1, 2)] + [group(feuer(0, 0, .8), (0, .76, .28), (0, 0, 0), .55)]
    ob += [box('bk', (0, .68, .78), (2.2, .10, .62), alt(0, .9), .03)] + [box('bf', (x * .95, .32, .85), (.14, .64, .42), alt(0, .8), .02) for x in (-1, 1)]
    ob += [pil((-.62, .80, .78), (.66, .18, .50), cl(1), 3), box('sch', (.55, .17, .9), (.55, .22, .2), wood('scheit', (.7, .6, .5), 0), .05)]
    show(ob)


@modell
def teppich_rund():
    """Rund geflochtener Teppich aus Stoffresten"""
    ob = []
    for i in range(9):
        r = .12 + i * .125
        n = max(8, int(r * 30))
        for s in (0, 1):
            ob.append(tube('z%d' % i, [((r + .028 * math.sin(a * n / 2 + s * PI)) * math.cos(a), .035 + .018 * math.cos(a * n / 2 + s * PI), (r + .028 * math.sin(a * n / 2 + s * PI)) * math.sin(a)) for a in np.linspace(0, TAU, n * 3 + 1)], .048, cl(1) if (i // 2) % 2 == 0 else cl(2)))
    ob.append(box('mi', (0, .012, 0), (.9, .02, .9), cl(1), 0))
    show(ob)


@modell
def flickenteppich():
    """Gewebter Streifenteppich mit Knotenfransen, leicht verrutscht"""
    q, ob, c = rnd(11), [], [cl(1), cl(2), cl(1), linen()]
    for i in range(22):
        z = -1.05 + i * .10
        d = .04 * math.sin(i * .5)
        ob.append(box('st', (d, .028 + .006 * math.sin(i * .9), z), (1.55 + .03 * q.normal(), .035, .102), c[[0, 0, 1, 0, 3, 1, 1, 0, 2, 3, 0][i % 11]], .012))
    for s in (-1, 1):
        ob += [tube('fr', [(-.74 + i * .10, .03, s * 1.08), (-.74 + i * .10 + .03 * q.normal(), .015, s * (1.24 + .03 * q.random()))], .014, linen()) for i in range(16)]
    show(ob)


@modell
def binsenmatte():
    """Aus Binsen geflochtene Matte"""
    a, b, ob = tri('binse', (.46, .36, .17), .7, 1.25, scale=6, rough=1), tri('binse2', (.36, .29, .13), .7, 1.25, scale=6, rough=1), []
    for i in range(10):
        for j in range(7):
            ob.append(box('fl', (-.99 + i * .22, .025 + .008 * ((i + j) % 2), -.66 + j * .22), (.235, .03, .20) if (i + j) % 2 else (.20, .03, .235), a if (i + j) % 2 else b, .012))
    ob += [box('ra', (0, .03, s * .80), (2.3, .045, .07), b, .02) for s in (-1, 1)] + [box('ra', (s * 1.12, .03, 0), (.07, .045, 1.6), b, .02) for s in (-1, 1)]
    show(ob)
