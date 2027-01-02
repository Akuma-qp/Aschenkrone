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


# ---------------------------------------------------------------- Taverne
def humpen(p, r=.11, a=0, voll=1):
    """Holzhumpen mit Eisenreifen und Schaum"""
    m = wood('humpen', (.42, .26, .13), 0)
    o = [an(lathe('hu', [(.001, 0), (r, 0), (r * .92, .30), (r * .78, .30), (.001, .24)], m, 12), (0, 0, 0)), ring('re', r * .99, .012, iron(), (0, .05, 0)), ring('re', r * .95, .012, iron(), (0, .24, 0)),
         tube('he', [(r * .9, .24, 0), (r * 1.75, .22, 0), (r * 1.75, .09, 0), (r * .95, .07, 0)], .018, m)]
    if voll:
        o += [N.egg((r * .3 * math.cos(i * 2.1), .30, r * .3 * math.sin(i * 2.1)), (r * .55, .05, r * .55), mehl()) for i in range(3)]
    return [group(o, p, (0, a, 0), 1)]


def fass(p, r=.5, l=1.3, rot=(0, 0, 0), zapf=1, k=1):
    """Liegendes Fass, Boden mit Zapfhahn nach +Z"""
    m, o = wood('fassholz', (.34, .21, .11), 1), []
    o.append(group([an(lathe('fa', [(.001, 0), (r * .84, 0), (r * .86, .03), (r, l * .5), (r * .86, l - .03), (r * .84, l), (.001, l)], m, 20), (0, 0, 0))] + [an(lathe('rf', [(q * r + .012, y - .05), (q * r + .024, y + .05)], iron(), 20), (0, 0, 0)) for q, y in ((.90, l * .1), (.965, l * .3), (.965, l * .7), (.90, l * .9))], (0, 0, -l / 2), (PI / 2, 0, 0), 1))
    if zapf:
        o += [tube('za', [(0, -r * .5, l / 2 - .02), (0, -r * .5, l / 2 + .20)], .045, BRASS()), tube('zh', [(0, -r * .5, l / 2 + .15), (0, -r * .5 + .16, l / 2 + .15)], .025, BRASS()), tube('zn', [(0, -r * .5, l / 2 + .19), (0, -r * .5 - .12, l / 2 + .20)], .032, BRASS())]
    return [group(o, p, rot, k)]


@modell
def fasslager():
    """Zwei Reihen Fässer auf einem Balkengestell, drei Felder breit"""
    m, ob = alt(0, .7), []
    for y in (.28, 1.72):
        ob += [box('ba', (0, y, z), (7.2, .20, .22), m, .03) for z in (-.75, .30)]
        for i in range(5):
            ob += fass((-2.8 + i * 1.4, y + .72, -.25), .60, 1.55, (0, 0, .2 * ((i * 7) % 3 - 1)), 1)
            ob += [prism('ke', [(-.14, 0), (.14, 0), (0, .2)], .2, m, .01) for _ in ()]
    ob += [box('st', (x, 1.55, z), (.24, 3.1, .24), m, .03) for x in (-3.55, 0 - .7, .7, 3.55) for z in (-.85, .42) if abs(x) > 1 or z < 0]
    ob += [box('ob', (0, 3.16, -.25), (7.4, .14, 1.6), alt(1, .8), .03)]
    for i, x in enumerate((-3.1, -2.6, -2.2, -.6, .2, 1.9, 2.5, 3.0)):
        ob += humpen((x, 3.23, -.1 + .15 * (i % 3)), .12, i, 0) if i % 3 else [an(lathe('kr', [(.001, 0), (.16, 0), (.24, .2), (.13, .42), (.15, .48), (.001, .48)], N.clay()), (x, 3.23, -.2))]
    ob += [an(lathe('ei', [(.001, 0), (.26, 0), (.32, .42), (.28, .42), (.001, .06)], wood('eimer', (.4, .27, .15), 0)), (-2.1, 0, .55))]
    show(ob)


@modell
def ausschank():
    """Schanktisch, drei Felder breit: dicke Platte, Zapffass, Humpen, Lappen und Münzen"""
    m, ob = alt(0, .85), []
    ob += [box('kp', (0, 1.1, -.10), (7.0, 2.1, 1.0), alt(1, .6), .03), box('pl', (0, 2.33, .02), (7.4, .20, 1.55), m, .05), box('fu', (0, .22, .55), (7.0, .10, .16), BRASS(), .03)]
    for i in range(7):
        x = -3.0 + i * 1.0
        ob += [box('pa', (x, 1.18, .42), (.80, 1.45, .06), alt(i % 3, .75), .03), box('le', (x + .5, 1.15, .45), (.14, 2.05, .10), m, .02)]
    ob += fass((-2.6, 2.98, -.05), .46, 1.0, (0, .15, 0)) + [box('bk', (-2.6 + x, 2.50, -.05), (.16, .18, .9), m, .02) for x in (-.25, .25)]
    for i, (x, z, v) in enumerate(((-1.75, .25, 1), (-1.35, .42, 1), (-1.5, -.2, 0), (-.2, .35, 1), (1.3, .3, 1), (1.6, .05, 0), (1.9, .3, 0))):
        ob += humpen((x, 2.43, z), .13, i * 1.3, v)
    ob += teller((.55, 2.43, .2)) + laib((.55, 2.60, .2), .20, 0) + muenzen((2.5, 2.43, .35), 6, 4) + kerze((3.1, 2.43, -.1), .5)
    ob += [box('bu', (2.55, 2.47, -.15), (.62, .07, .48), PAPER(), .01, (0, .3, 0)), box('tu', (-.75, 2.46, -.1), (.55, .05, .42), linen(), .02, (0, -.4, 0)), box('tu2', (-.72, 2.25, .80), (.50, .42, .04), linen(), .02)]
    show(ob)


@modell
def bratkamin():
    """Breiter Kamin der Gaststube, zwei Felder, mit Spanferkel am Spieß"""
    s, s2, q, ob = stein('bruch', .9), stein('platte', .75), rnd(21), []
    for r in range(7):
        y = .22 + r * .40
        for x in (-2.15, 2.15) if y < 2.2 else np.arange(-2.15, 2.3, .72):
            ob.append(box('st', (x + .04 * q.normal(), y, -.45), (.74 if y < 2.2 else .70, .38, 1.55 + .08 * q.random()), s, .07))
    ob += [box('h', (0, .07, .1), (5.0, .14, 2.3), s2, .05), box('rw', (0, 1.2, -1.1), (3.9, 2.3, .1), ruß(), 0), box('bs', (0, 2.98, -.28), (5.1, .26, 2.0), alt(0, .5), .06)]
    for r in range(5):
        w = 3.4 - r * .36
        ob += [box('ab', (w * (i - 1) / 3, 3.30 + r * .36, -.66), (w / 3, .35, 1.0 - r * .03), s, .06) for i in range(3)]
    ob += [group(feuer(.25, .05, 1.1), (x, 0, 0), (0, x, 0), 1) for x in (-.55, .55)]
    sch = tri('ferkel', (.40, .17, .06), .55, 1.4, scale=4, rough=.35)
    e = iron()
    ob += [tube('sp', [(-1.75, 1.45, .25), (1.95, 1.45, .25)], .035, e), tube('ku', [(1.95, 1.45, .25), (1.95, 1.2, .25), (2.2, 1.2, .25)], .03, e)] + [tube('ga', [(x, .1, .25), (x, 1.40, .25)], .05, e) for x in (-1.5, 1.5)]
    ob += [N.egg((0, 1.45, .25), (.72, .33, .33), sch), N.egg((-.78, 1.47, .25), (.26, .22, .21), sch), tube('rs', [(-1.0, 1.44, .25), (-1.12, 1.43, .25)], .09, sch), N.egg((-1.12, 1.30, .25), (.08, .08, .08), tri('apfel', (.45, .04, .02), rough=.3))]
    ob += [tube('be', [(x, 1.25, .25 + z), (x + .18 * (1 if x > 0 else -1), .98, .25 + z)], .065, sch) for x in (-.45, .45) for z in (-.14, .14)] + [N.egg((-.72, 1.68, .25 + z), (.05, .10, .07), sch) for z in (-.14, .14)]
    ob += schild((0, 3.95, -.10), .42, (.30, .06, .05)) + kerze((-2.1, 3.11, .1), .45) + kerze((-1.8, 3.11, .3), .3) + humpen((1.7, 3.11, .2), .14, 1, 0) + [an(lathe('kr', [(.001, 0), (.18, 0), (.28, .25), (.15, .5), (.17, .56), (.001, .56)], N.clay()), (2.15, 3.11, 0))]
    show(ob)


@modell
def wirtstisch():
    """Runder Stammtisch, zwei mal zwei Felder, mit Braten, Brot und Bier"""
    m, ob = alt(1, .85), []
    for i in range(6):
        z = -1.35 + i * .54
        w = 2 * math.sqrt(max(.1, 1.65 ** 2 - z * z)) * (.98 if abs(z) < 1.3 else .92)
        ob.append(box('br', (0, 1.44, z), (w, .14, .525), alt(i % 3, .85), .03))
    ob += [an(lathe('fu', [(.001, 0), (.55, 0), (.55, .12), (.22, .25), (.20, 1.0), (.5, 1.36), (.001, 1.36)], m, 14), (0, 0, 0))]
    ob += [an(lathe('pl', [(.001, 0), (.52, .02), (.58, .07), (.001, .05)], wood('pl', (.5, .33, .18), 0)), (0, 1.51, 0)), N.egg((0, 1.72, 0), (.36, .20, .25), tri('ferkel', (.40, .17, .06), .55, 1.4, scale=4, rough=.35)), tube('kn', [(.33, 1.75, 0), (.55, 1.82, .05)], .035, tri('kn', (.7, .64, .5)))]
    for i in range(5):
        a = i * TAU / 5 + .4
        x, z = 1.12 * math.cos(a), 1.12 * math.sin(a)
        ob += humpen((x * 1.03 + .24, 1.51, z * 1.03), .12, a, i != 2) + (teller((x, 1.51, z)) if i % 2 else [])
    ob += laib((-.62, 1.65, .42), .2, 1, .6) + kerze((.45, 1.51, -.55), .45)
    show(ob)


@modell
def fasstisch():
    """Aufgestelltes Fass als Stehtisch mit Krügen und Nüssen"""
    m = wood('fassholz', (.34, .21, .11), 1)
    ob = [an(lathe('fa', [(.001, 0), (.58, 0), (.72, .85), (.58, 1.7), (.001, 1.7)], m, 20), (0, 0, 0))] + [an(lathe('rf', [(r, y - .05), (r + .015, y + .05)], iron(), 20), (0, 0, 0)) for r, y in ((.625, .2), (.70, .58), (.715, 1.12), (.63, 1.5))]
    ob += [an(lathe('pl', [(.001, 1.70), (.95, 1.70), (.97, 1.74), (.95, 1.80), (.001, 1.80)], alt(0, .9), 22), (0, 0, 0))]
    ob += humpen((-.42, 1.80, .25), .13, 2.5) + humpen((.45, 1.80, -.2), .13, .5) + humpen((.1, 1.88, .55), .12, 1, 0) + kerze((0, 1.80, -.35), .35)
    ob += [an(lathe('sc', [(.001, 0), (.14, .0), (.24, .12), (.20, .12), (.001, .05)], N.clay()), (.05, 1.80, .12))] + [N.egg((.05 + .1 * math.cos(i * 2), 1.91, .12 + .1 * math.sin(i * 2)), (.05, .05, .05), tri('nuss', (.32, .18, .07))) for i in range(5)]
    show(ob)


@modell
def auf_gelage():
    """Schmaus für die lange Tafel, gut zwei Felder breit"""
    ob = []
    for i, x in enumerate((-2.4, -1.3, .9, 2.1)):
        for s in (-1, 1):
            ob += teller((x + .1 * s, 0, s * .52)) + humpen((x + .42, 0, s * .40), .11, i + s, (i + s) % 3)
    ob += [an(lathe('sb', [(.001, 0), (.22, 0), (.42, .25), (.38, .27), (.001, .18)], wood('sb', (.42, .28, .15), 0)), (-.2, 0, 0)), an(lathe('su', [(.001, .22), (.36, .22)], tri('suppe', (.34, .16, .05), rough=.3)), (-.2, 0, 0)), tube('ke', [(-.1, .15, .05), (.3, .55, .2)], .025, wood('ke', (.4, .27, .15), 0))]
    ob += laib((-1.9, .18, 0), .22, 0) + laib((1.45, .12, 0), .18, 1, .5) + [N.egg((.45 + i * .12, .12, .05 * (i % 2)), (.10, .10, .10), tri('apfel%d' % (i % 2), ((.45, .04, .02), (.30, .35, .04))[i % 2], rough=.3)) for i in range(3)] + kerze((-.85, 0, 0), .4) + kerze((2.75, 0, 0), .3)
    show(ob)


@modell
def zuber():
    """Badezuber mit Wasser, Handtuch, Seife und Schemelchen"""
    m = wood('zuber', (.42, .29, .17), 1)
    ob = [an(lathe('zu', [(.001, .05), (.88, .05), (1.02, 1.05), (.94, 1.05), (.82, .15), (.001, .15)], m, 24), (0, 0, 0), (0, 0, 0))] + [an(lathe('rf', [(r, y - .05), (r + .02, y + .05)], iron(), 24), (0, 0, 0)) for r, y in ((.92, .25), (1.005, .82))]
    ob += [an(lathe('wa', [(.001, .86), (.965, .86)], tri('badewasser', (.20, .34, .36), rough=.08), 24), (0, 0, 0))] + [N.egg((.35 * math.cos(i * 1.9), .88, .4 * math.sin(i * 1.9)), (.16, .07, .14), mehl()) for i in range(7)]
    ob += [box('tu', (.0, 1.02, .96), (.62, .06, .22), cl(1), .03), box('tu', (.0, .74, 1.03), (.62, .58, .04), cl(1), .02), box('sch', (-.95, .33, .75), (.5, .07, .4), alt(0, .9), .02)] + [box('sb', (-.95 + x, .15, .75), (.06, .3, .34), alt(1, .8), .01) for x in (-.18, .18)] + [box('se', (-.95, .41, .75), (.2, .09, .13), tri('seife', (.66, .58, .38)), .03)]
    show(ob)


@modell
def notenpult():
    """Pult des Barden mit Noten, daran gelehnt die Laute"""
    m = wood('laute', (.45, .25, .11), 0)
    ob = [tube('st', [(0, .1, 0), (0, 2.1, 0)], .05, alt(0, .8))] + [tube('fb', [(0, .35, 0), (.5 * math.cos(a), 0, .5 * math.sin(a))], .04, alt(0, .8)) for a in (.5, 2.6, 4.7)]
    ob += [box('pu', (0, 2.25, .05), (1.0, .05, .75), alt(1, .9), .02, (.95, 0, 0)), box('pl', (0, 1.94, .28), (1.0, .07, .12), alt(1, .8), .01)] + [box('no', (x, 2.28, .09), (.42, .015, .58), PAPER(), 0, (.95, 0, a)) for x, a in ((-.22, .05), (.23, -.04))]
    l = [N.egg((0, .42, 0), (.36, .48, .18), m), box('ha', (0, 1.18, .02), (.13, .85, .07), alt(0, .5), .02), box('kp', (0, 1.66, -.06), (.17, .28, .06), alt(0, .5), .02, (-.4, 0, 0)), an(lathe('lo', [(.001, .0), (.10, .0)], ruß()), (0, .55, .185), (PI / 2, 0, 0))] + [tube('sa', [(x, .25, .20), (x, 1.55, .07)], .005, BRASS()) for x in (-.04, 0, .04)]
    ob += [group(l, (.75, .05, .15), (-.18, -.3, .12), 1)]
    show(ob)


@modell
def reisegepaeck():
    """Rucksack mit Deckenrolle, Wanderstab, Hut und Trinkflasche"""
    l, l2 = leather('ruck', (.22, .12, .06)), leather('ruck2', (.13, .07, .035))
    ob = [box('rs', (0, .62, 0), (.95, 1.15, .62), l, .22), box('kl', (0, 1.08, .12), (.88, .28, .60), l2, .12, (.15, 0, 0)), box('ta', (0, .45, .36), (.62, .48, .18), l2, .07)] + [box('ri', (x, .75, .40), (.07, .75, .05), l2, .01) for x in (-.26, .26)]
    ob += [tube('ro', [(-.62, 1.42, 0), (.62, 1.42, 0)], .21, cl(1))] + [ring('rr', .215, .022, l2, (x, 1.42, 0), (0, 0, PI / 2)) if False else box('rr', (x, 1.42, 0), (.07, .46, .46), l2, .15) for x in (-.35, .35)]
    ob += [tube('ws', [(.72, 0, .1), (.80, 1.6, -.25), (.74, 2.7, -.5)], .05, wood('stab', (.36, .24, .13), 1))]
    ob += [an(lathe('hu', [(.001, .36), (.20, .34), (.25, .05), (.55, .0), (.55, .03), (.27, .09), (.001, .38)], leather('hut', (.17, .13, .07))), (-.75, .02, .45)), an(lathe('fl', [(.001, 0), (.16, 0), (.22, .2), (.15, .4), (.06, .48), (.06, .58), (.001, .58)], l), (.62, 0, .55))]
    show(ob)


@modell
def nachttisch():
    """Nachtkästchen mit Waschschüssel, Krug und Kerze"""
    m = alt(1, .9)
    ob = [box('k', (0, .62, 0), (1.15, 1.15, .95), m, .03), box('p', (0, 1.24, 0), (1.35, .09, 1.1), alt(0, .85), .03), box('s', (0, .92, .49), (.92, .34, .05), alt(0, .95), .02), box('t', (0, .42, .49), (.92, .52, .05), alt(2, .95), .02)] + [N.egg((0, y, .54), (.05, .05, .05), BRASS()) for y in (.92, .5)]
    ob += [an(lathe('sch', [(.001, 0), (.20, 0), (.38, .18), (.34, .18), (.001, .06)], N.clay()), (-.22, 1.29, .05)), an(lathe('kg', [(.001, 0), (.12, 0), (.18, .18), (.09, .42), (.12, .5), (.001, .5)], N.clay()), (.25, 1.29, -.25))] + kerze((.45, 1.29, .25), .32)
    show(ob)


@modell
def zielscheibe():
    """Wurfscheibe aus Kork mit drei Messern"""
    ob = [turned(lathe('z%d' % i, [(.001, .06 + i * .012), (r, .06 + i * .012), (r + .01, .0)], tri('zs%d' % i, c, .6, 1.2, rough=1))) for i, (r, c) in enumerate(((.95, (.34, .22, .11)), (.72, (.50, .40, .24)), (.48, (.34, .07, .05)), (.22, (.50, .40, .24))))]
    for x, y, a in ((.1, .12, .2), (-.35, -.2, -.3), (.45, -.45, .5)):
        ob.append(group([box('kl', (0, 0, .22), (.05, .012, .28), steel('kl'), 0), tube('gr', [(0, 0, .35), (0, 0, .62)], .035, leather('g', (.12, .05, .03)))], (x, y, 0), (-.15, a * .6, 0), 1))
    ob = [group(ob, (0, 3.0, .03), (0, 0, 0), 1)] + [box('br', (0, 3.0, .0), (2.2, 2.2, .06), alt(0, .7), .02)]
    show(ob)


@modell
def speisetafel():
    """Aushang der Wirtschaft: Holztafel mit Kreideschrift, Krug als Zeichen"""
    k, t = mehl(), tri('tafel', (.035, .045, .038), .8, 1.2, rough=1)
    q = rnd(31)
    ob = [box('ta', (0, 3.0, .05), (1.5, 2.0, .06), t, 0)] + rahmen(1.55, 2.05, .13, alt(0, .8), 3.0, .07)
    ob += [box('ti', (x, 3.72, .09), (.14, .03 + .1 * (i % 2), .01), k, 0) for i, x in enumerate((-.42, -.22, -.02, .18, .38))]
    for r in range(5):
        y = 3.40 - r * .24
        x = -.60
        while x < .2:
            w = .08 + .12 * q.random()
            ob.append(box('z', (x + w / 2, y, .09), (w, .035, .01), k, 0))
            x += w + .05
        ob.append(box('pr', (.52, y, .09), (.10, .05, .01), k, 0))
    ob += [an(lathe('kd', [(.001, 0), (.05, 0), (.05, .2), (.001, .2)], k, 8), (.55, 1.98, .12), (0, 0, PI / 2))]
    show(ob)


@modell
def kellerluke():
    """Bodenluke zum Bierkeller mit Eisenring"""
    ob = [box('lu', (-.72 + i * .36, .05, 0), (.345, .08, 1.5), alt(i % 3, .7), .02) for i in range(5)] + [box('ba', (0, .10, z), (1.75, .05, .17), iron(), .01) for z in (-.5, .5)] + [ring('ri', .15, .025, iron(), (.0, .12, .15))]
    ob += [box('ra', (0, .03, s * .82), (1.98, .09, .13), alt(0, .5), .02) for s in (-1, 1)] + [box('ra', (s * .95, .03, 0), (.13, .09, 1.6), alt(0, .5), .02) for s in (-1, 1)]
    show(ob)


# ---------------------------------------------------------------- Kirche
marmor = lambda k=1.0: tri('marmor', (.50, .47, .42), .8, 1.15, scale=3, rough=.5, bump=.2)
GLAS = ((.42, .05, .05), (.05, .12, .42), (.50, .34, .05), (.05, .28, .12), (.28, .07, .30))


def spitzbogen(w, h, y0=0):
    """Umriss eines Spitzbogens, Breite w, Höhe h"""
    hw, yk = w / 2, h - w * .8
    P = [(-hw, y0), (hw, y0), (hw, y0 + yk)]
    P += [(hw - hw * (i / 6) ** 1.7 * 1.0, y0 + yk + (h - yk) * (i / 6) ** .8) for i in range(1, 7)]
    return P + [(-x, y) for x, y in P[-2:1:-1]]


@modell
def hochaltar():
    """Hochaltar, zwei Felder breit: Altartisch mit Tuch, goldener Flügelaltar, Leuchter"""
    s, g, h = marmor(), BRASS(), alt(0, .55)
    ob = [box('st', (0, .10, .1), (6.0, .20, 2.6), stein('platte', .9), .04), box('ti', (0, .95, .15), (4.4, 1.5, 1.2), s, .04), box('pl', (0, 1.78, .15), (4.9, .18, 1.5), s, .05)]
    ob += [box('tu', (0, 1.89, .15), (3.0, .04, 1.56), linen(), .01), box('tv', (0, 1.42, .92), (3.0, .95, .04), linen(), .01), box('ts', (0, 1.55, .945), (.55, 1.25, .03), cl(1), .01), box('tk', (0, 1.42, .965), (.08, .55, .02), g, 0), box('tk', (0, 1.52, .965), (.32, .08, .02), g, 0)]
    a = prism('mi', spitzbogen(2.0, 3.0), .22, h, .03); a.location = (0, 1.95, -.75)
    b = prism('mg', spitzbogen(1.7, 2.65), .06, tri('gold', (.58, .38, .09), .8, 1.25, scale=6, rough=.35), 0); b.location = (0, 2.08, -.62)
    ob += [a, b]
    for q in (-1, 1):
        f = prism('fl', spitzbogen(1.0, 2.5), .16, h, .03)
        f2 = prism('fg', spitzbogen(.82, 2.2), .05, tri('bild%d' % (q + 1), ((.10, .17, .34), 0, (.32, .07, .06))[q + 1], .7, 1.3, scale=5), 0)
        f2.location = (0, .10, .10)
        ob.append(group([f, f2, N.egg((0, 1.35, .14), (.14, .17, .05), tri('haut', (.52, .34, .22))), prism('gw', [(-.25, .25), (.25, .25), (.13, 1.22), (-.13, 1.22)], .06, tri('gew%d' % q, ((.34, .07, .06), 0, (.10, .20, .38))[q + 1]), .01), ring('hs', .20, .018, g, (0, 1.36, .15))], (q * 1.52, 1.95, -.58), (0, -q * .45, 0), 1))
    ob += [ring('so', .52, .035, g, (0, 3.55, -.55))] + [box('sr', (.72 * math.cos(t), 3.55 + .72 * math.sin(t), -.57), (.34, .035, .03), g, 0, (0, 0, t)) for t in np.arange(0, TAU, TAU / 12)] + [box('kr', (0, 3.50, -.53), (.10, 1.45, .07), g, .01), box('kq', (0, 3.78, -.53), (.72, .10, .07), g, .01)]
    for x in (-2.05, -1.55, 1.55, 2.05):
        ob += [an(lathe('le', [(.001, 0), (.17, 0), (.05, .07), (.04, .42), (.11, .47), (.001, .47)], g, 12), (x, 1.88, .15))] + kerze((x, 2.33, .15), .5 if abs(x) > 2 else .38)
    ob += [an(lathe('ke', [(.001, 0), (.13, 0), (.035, .06), (.035, .2), (.14, .30), (.15, .45), (.12, .45), (.001, .30)], g, 14), (.55, 1.91, .25)), box('bu', (-.55, 2.02, .2), (.75, .08, .55), leather('lb', (.22, .06, .04)), .01, (.25, 0, 0)), box('bs', (-.55, 2.07, .2), (.68, .05, .48), PAPER(), 0, (.25, 0, 0))]
    show(ob)


@modell
def kirchenbank():
    """Lange Kirchenbank, drei Felder breit, Front (Sitz) nach hinten gerichtet zum Altar"""
    m, ob = alt(1, .7), []
    ob += [box('si', (0, 1.05, -.12), (7.1, .13, .95), alt(0, .8), .03), box('le', (0, 1.85, .42), (7.1, 1.2, .10), m, .02), box('lo', (0, 2.48, .44), (7.2, .14, .26), alt(0, .65), .03), box('bb', (0, 1.72, .68), (7.0, .08, .36), alt(0, .8), .02, (.15, 0, 0)), box('kn', (0, .34, .95), (7.0, .10, .28), alt(2, .8), .03)]
    for x in (-3.55, 0, 3.55):
        w = prism('wa', [(-.62, 0), (.62, 0), (.60, 2.3), (.45, 2.72), (.28, 2.55), (.20, 1.55), (-.50, 1.35), (-.62, 1.1)], .16, alt(0, .6), .03)
        ob.append(group([w], (x, 0, 0), (0, -PI / 2, 0), 1))
    ob += [box('gb', (x, 1.80, .70), (.34, .09, .25), tri('gb%d' % i, CLR[i % 3], .5, 1.0, rough=.7), .01, (.15, .2 * i, 0)) for i, x in enumerate((-2.2, 1.1, 2.6))] + [pil((-1.2, 1.18, -.15), (.75, .14, .65), cl(1), 3)]
    show(ob)


@modell
def kanzel():
    """Runde Holzkanzel mit Treppchen, Buch und rotem Behang"""
    m, g, ob = alt(0, .7), BRASS(), []
    ob += [an(lathe('fu', [(.001, 0), (.45, 0), (.25, .2), (.22, .95), (.85, 1.35), (.001, 1.35)], alt(1, .6), 8), (0, 0, 0))]
    for i in range(8):
        a = i * TAU / 8 + PI / 8
        if i in (5, 6):
            continue
        ob += [box('fe', (.86 * math.cos(a), 2.05, .86 * math.sin(a)), (.68, 1.35, .08), m, .02, (0, PI / 2 - a, 0)), box('fu', (.91 * math.cos(a), 2.05, .91 * math.sin(a)), (.42, .95, .04), alt(2, .95), .02, (0, PI / 2 - a, 0))]
    ob += [an(lathe('bo', [(.001, 1.33), (.92, 1.33), (.92, 1.43), (.001, 1.43)], m, 8), (0, 0, 0))] + [box('ho', (.90 * math.cos(a), 2.78, .90 * math.sin(a)), (.80, .12, .24), alt(1, .55), .03, (0, PI / 2 - a, 0)) for i in range(8) if i not in (5, 6) for a in (i * TAU / 8 + PI / 8,)]
    ob += [box('pu', (0, 2.98, .86), (.85, .07, .60), m, .02, (.45, 0, 0)), box('bu', (0, 3.04, .87), (.72, .07, .46), PAPER(), .01, (.45, 0, 0)), box('tu', (0, 2.45, 1.04), (.62, .85, .03), cl(1), .01), ring('kr', .15, .02, g, (0, 2.45, 1.07))] + [box('s', (.0, .22 + i * .28, -1.75 + i * .24), (.75, .10, .34), m, .02) for i in range(5)] + [box('sw', (x * .40, .75, -1.25), (.08, .22, 1.75), alt(1, .6), .02, (-.85, 0, 0)) for x in (-1, 1)]
    ob += kerze((.72, 2.84, .5), .4)
    show(ob)


@modell
def taufstein():
    """Achteckiger Taufstein mit Wasser, Krug und Tuch"""
    s = marmor()
    ob = [box('st', (0, .08, 0), (2.1, .16, 2.1), stein('platte', .9), .03), an(lathe('tf', [(.001, .15), (.62, .15), (.60, .32), (.30, .50), (.28, .98), (.72, 1.30), (.82, 1.42), (.82, 1.78), (.66, 1.78), (.55, 1.5), (.001, 1.45)], s, 8), (0, 0, 0)), an(lathe('wa', [(.001, 1.68), (.64, 1.68)], tri('weihwasser', (.16, .30, .38), rough=.05), 8), (0, 0, 0))]
    ob += [box('re', (.79 * math.cos(a), 1.6, .79 * math.sin(a)), (.16, .16, .05), BRASS(), .02, (0, PI / 2 - a, .78)) for a in np.arange(PI / 8, TAU, TAU / 8)] + [box('tu', (.45, 1.55, .78), (.45, .55, .04), linen(), .02, (0, .35, 0)), an(lathe('kg', [(.001, 0), (.13, 0), (.19, .2), (.08, .42), (.11, .5), (.001, .5)], BRASS(), 14), (.60, .16, .85))]
    show(ob)


@modell
def beichtstuhl():
    """Beichtstuhl mit geschnitztem Giebel und Vorhängen, zwei Felder breit"""
    m, d, ob = alt(0, .62), alt(1, .45), []
    ob += [box('rw', (0, 2.1, -.75), (4.4, 4.0, .12), d, .02), box('bo', (0, .12, 0), (4.5, .24, 1.7), m, .03), box('da', (0, 4.08, 0), (4.7, .22, 1.9), m, .05)] + [box('wa', (x, 2.1, 0), (.14, 3.8, 1.5), m, .02) for x in (-2.15, -.72, .72, 2.15)]
    g = prism('gi', [(-2.3, 0), (2.3, 0), (1.3, .35), (.6, .75), (0, 1.25), (-.6, .75), (-1.3, .35)], .16, m, .04); g.location = (0, 4.18, .75)
    ob += [g, box('kr', (0, 5.55, .75), (.09, .62, .07), BRASS(), .01), box('kq', (0, 5.65, .75), (.38, .09, .07), BRASS(), .01), box('tr', (0, 1.05, .70), (1.30, 1.75, .10), d, .02), box('tf', (0, 1.05, .76), (.95, 1.3, .05), alt(2, .8), .02)]
    for x in (-1.43, 1.43):
        ob.append(grid('vh', lambda u, v, x=x: (x + (u - .5) * 1.28, 3.9 - v * 3.35, .55 + .07 * math.sin(u * 26) * (.5 + .5 * v)), 40, 8, cl(1)))
    ob += [box('git', (0, 2.95 + i * .17, .68), (1.25, .03, .04), d, 0) for i in range(5)] + [box('gis', (-.5 + i * .2, 3.3, .68), (.03, .8, .04), d, 0) for i in range(6)]
    show(ob)


@modell
def orgel():
    """Orgel mit goldenen Pfeifen, zwei Tastenreihen und Bank, drei Felder breit"""
    m, z, ob = alt(0, .58), tri('zinnpfeife', (.50, .47, .40), .75, 1.25, scale=3, rough=.28), []
    ob += [box('ka', (0, 1.25, -.55), (5.6, 2.5, 1.2), m, .04), box('si', (0, 2.56, -.5), (5.9, .16, 1.4), alt(1, .5), .04)] + [box('fe', (x, 1.25, .07), (1.15, 1.75, .06), alt(2, .8), .02) for x in (-2.05, 2.05)]
    for (x0, n, h, k) in ((-2.0, 7, 3.3, 1), (0, 9, 2.6, -1), (2.0, 7, 3.3, 1)):
        for i in range(n):
            t = (i - (n - 1) / 2) / ((n - 1) / 2)
            H = h * (1 - .33 * abs(t)) if k > 0 else h * (.72 + .28 * abs(t))
            x, r = x0 + t * .85, .105
            ob += [an(lathe('pf', [(.001, 0), (.05, 0), (r, .35), (r, H), (.001, H)], z, 9), (x, 2.62, -.45 + .18 * (1 - t * t))), box('lu', (x, 3.05, -.45 + .18 * (1 - t * t) + r), (.09, .07, .02), ruß(), 0)]
        ob += [box('kz', (x0, 2.62 + h * .36, -.10), (2.0, .12, .12), BRASS(), .03)]
    ob += [box('tw', (x, 4.1, -.55), (.16, 3.1, .9), m, .03) for x in (-2.95 + .1, -1.0, 1.0, 2.85)] + [box('kb', (x, 5.72 if abs(x) > .5 else 5.3, -.5), (2.05, .20, 1.05), alt(1, .5), .05) for x in (-1.95, 0, 1.95)]
    ob += [box('sp', (0, 1.55, .38), (2.0, .12, .85), alt(1, .6), .03)] + [box('tt', (0, 1.66 + j * .17, .55 - j * .28), (1.7, .07, .25), tri('elfenbein', (.66, .62, .50), rough=.4), .01) for j in (0, 1)] + [box('ts', (-.78 + i * .13, 1.71 + j * .17, .50 - j * .28), (.05, .05, .15), ruß(), 0) for j in (0, 1) for i in range(13) if i % 7 not in (2, 6)]
    ob += [box('no', (0, 2.25, .12), (.85, .55, .03), PAPER(), 0, (-.25, 0, 0)), box('ba', (0, .95, 1.25), (1.7, .12, .55), alt(0, .8), .03)] + [box('bf', (x, .47, 1.25), (.10, .94, .45), alt(1, .6), .02) for x in (-.7, .7)] + kerze((-.9, 1.62, .55), .35) + kerze((.9, 1.62, .55), .35)
    show(ob)


@modell
def opferkerzen():
    """Gestell mit gespendeten Kerzen in drei Reihen und Opferstock"""
    e, q, ob = iron(), rnd(17), []
    for j in range(3):
        y, z = .95 + j * .38, .42 - j * .42
        ob += [box('ta', (0, y, z), (1.9, .05, .36), e, .01), box('ra', (0, y + .05, z + .18), (1.9, .08, .03), BRASS(), 0)]
        for i in range(6):
            if (i * 5 + j * 3) % 7 == 0:
                continue
            ob += kerze((-.78 + i * .31, y + .03, z), .14 + .22 * q.random())
    ob += [tube('be', [(x, 0, z), (x, y, z)], .04, e) for x in (-.9, .9) for z, y in ((.5, .95), (-.5, 1.72))] + [box('qu', (0, .3, 0), (1.8, .04, .04), e, 0), box('op', (0, .32, .25), (.55, .62, .42), alt(0, .6), .03), box('sl', (0, .645, .25), (.24, .02, .05), ruß(), 0)]
    show(ob)


@modell
def glasfenster():
    """Buntes Kirchenfenster mit Steinrahmen für die Wand"""
    q, ob = rnd(9), []
    r = prism('ra', spitzbogen(1.9, 3.9), .18, stein('sims', 1.1), .03); r.location = (0, 1.1, .05)
    d = prism('du', spitzbogen(1.55, 3.45), .06, ruß(), 0); d.location = (0, 1.28, .14)
    ob += [r, d]
    def halb(y):
        t = (y - 2.3) / 1.1
        return .74 if t < 0 else .74 * max(0, 1 - max(0, t) ** 1.7)
    for j in range(12):
        y = .12 + j * .275
        for i in range(5):
            x = -.60 + i * .30
            if abs(x) + .10 > halb(y + .12):
                continue
            c = GLAS[(i * 2 + j * 3 + int(q.integers(0, 2))) % 5]
            if math.hypot(x, y - 2.0) < .42:
                c = (.62, .46, .10)
            ob.append(box('gl', (x, 1.28 + y + .12, .185), (.26, .235, .025), tri('glas%d' % int(c[0] * 100 + c[2] * 1000), tuple(v * 1.5 for v in c), .8, 1.3, scale=4, rough=.15), .01))
    ob += [box('kv', (0, 3.4, .215), (.10, 1.1, .03), BRASS(), 0), box('kq', (0, 3.55, .215), (.62, .10, .03), BRASS(), 0)]
    show(ob)


@modell
def heiligenfigur():
    """Steinerne Heilige mit Kerzen und Blumen zu Füßen"""
    s, ob = marmor(), []
    ob += [box('so', (0, .55, 0), (1.15, 1.1, 1.0), stein('platte', 1), .05), box('sp', (0, 1.14, 0), (1.3, .12, 1.15), s, .03)]
    ob += [an(lathe('ge', [(.001, 1.2), (.46, 1.2), (.40, 1.5), (.30, 2.3), (.34, 2.75), (.20, 3.05), (.10, 3.12), (.001, 3.15)], s, 18), (0, 0, 0)), N.egg((0, 3.34, .02), (.17, .22, .18), s), N.ball('sl', lambda a, d: (d.x * .25, 3.33 + d.y * .30 - .05, d.z * .24 - .06), s)]
    ob += [tube('ar', [(q * .30, 2.80, .02), (q * .36, 2.40, .22), (q * .05, 2.55, .42)], .09, s) for q in (-1, 1)] + [N.egg((0, 2.62, .44), (.09, .15, .08), s), ring('hs', .34, .025, BRASS(), (0, 3.42, -.14))]
    ob += kerze((-.50, 1.20, .40), .28) + kerze((.52, 1.20, .38), .18) + [N.egg((-.2 + i * .13, 1.24 + .04 * (i % 2), .45), (.07, .06, .07), tri('bl%d' % (i % 3), ((.5, .1, .15), (.6, .5, .15), (.35, .15, .4))[i % 3])) for i in range(4)]
    show(ob)


# ---------------------------------------------------------------- Casino und Villa
def flaschen(x0, x1, y, z, n, seed=1, k=1):
    q, ob = rnd(seed), []
    for i in range(n):
        c = ((.05, .20, .06), (.30, .05, .04), (.45, .28, .05), (.05, .10, .25), (.25, .12, .04))[int(q.integers(0, 5))]
        h = (.42 + .22 * q.random()) * k
        ob.append(an(lathe('fl', [(.001, 0), (.075 * k, 0), (.08 * k, h * .55), (.03 * k, h * .72), (.03 * k, h), (.001, h)], tri('fl%d' % int(c[0] * 100 + c[2] * 1000), c, .8, 1.3, rough=.1), 9), (x0 + (x1 - x0) * (i + .5) / n + .02 * q.normal(), y, z + .03 * q.normal())))
    return ob


@modell
def barschrank():
    """Rückwand der Bar, drei Felder breit: Spiegel, Goldrahmen, viele Flaschen und Gläser"""
    m, g, ob = alt(0, .5), BRASS(), []
    ob += [box('un', (0, .80, -.35), (7.1, 1.6, 1.2), m, .04), box('pl', (0, 1.66, -.30), (7.3, .12, 1.4), alt(1, .45), .03), box('rw', (0, 3.0, -.88), (7.1, 2.7, .12), m, .02), box('sp', (0, 2.95, -.80), (2.2, 2.0, .04), tri('spiegel', (.42, .46, .48), rough=.04), 0), box('kr', (0, 4.42, -.62), (7.4, .22, .9), alt(1, .45), .05)] + [group(rahmen(2.25, 2.05, .12, g, 0, 0), (0, 2.95, -.75), (0, 0, 0), 1)]
    ob += [box('sr', (x, 3.0, -.55), (.16, 2.6, .75), m, .03) for x in (-3.5, -1.3, 1.3, 3.5)] + [box('tu', (x, .80, .27), (1.55, 1.25, .05), alt(2, .7), .03) for x in (-2.65, -.88, .88, 2.65)] + [N.egg((x + .6, .85, .32), (.06, .06, .06), g) for x in (-2.65, -.88, .88, 2.65)]
    for s in (-1, 1):
        for j, y in enumerate((2.45, 3.30)):
            ob += [box('br', (s * 2.4, y, -.58), (2.1, .08, .55), alt(1, .6), .01)] + flaschen(s * 2.4 - 1, s * 2.4 + 1, y + .04, -.55, 9, 5 + j + s)
        ob += flaschen(s * 2.4 - 1, s * 2.4 + 1, 1.72, -.45, 8, 20 + s, 1.05)
    ob += [an(lathe('gl', [(.001, 0), (.08, 0), (.015, .03), (.015, .14), (.09, .2), (.08, .34), (.001, .2)], tri('glas', (.55, .60, .62), rough=.05), 9), (-.8 + i * .32, 1.72, -.3)) for i in range(6)] + schild((0, 4.55, -.15), .34, (.42, .30, .05))
    show(ob)


@modell
def bartresen():
    """Geschwungener Tresen mit Polster und Messing, vier Felder breit, mit Gläsern und Karten"""
    m, g, ob = alt(0, .45), BRASS(), []
    ob += [box('kp', (0, 1.1, -.1), (9.6, 2.1, 1.0), m, .04), box('pl', (0, 2.30, 0), (9.95, .18, 1.55), tri('marmorg', (.10, .13, .11), .6, 1.6, scale=3, rough=.15), .06), box('gl', (0, 2.16, .62), (9.8, .07, .10), g, .02), box('fs', (0, .24, .60), (9.5, .09, .09), g, .03)]
    for i in range(8):
        x = -4.2 + i * 1.2
        ob += [pil((x, 1.18, .42), (1.08, 1.35, .16), cl(1), 2.5), box('st', (x + .6, 1.15, .45), (.09, 1.9, .09), g, .02)] + [N.egg((x + a * .27, 1.18 + b * .32, .50), (.035, .035, .03), g) for a in (-1, 1) for b in (-1, 1)]
    ob += flaschen(-4.3, -3.5, 2.39, -.1, 3, 41) + kerze((-2.6, 2.39, -.1), .45) + kerze((3.9, 2.39, -.1), .45) + muenzen((.7, 2.39, .3), 6, 5) + [an(lathe('kl', [(.001, 0), (.10, 0), (.02, .04), (.02, .18), (.12, .28), (.10, .42), (.001, .25)], tri('rotwein%d' % (i % 2), ((.28, .03, .05), (.5, .36, .08))[i % 2], rough=.05), 10), (x, 2.39, .25)) for i, x in enumerate((-1.9, -1.2, 1.7, 2.3, 3.2))]
    ob += [box('ka', (-.25 + i * .14, 2.40 + .006 * i, .25), (.20, .012, .30), PAPER(), 0, (0, .3 - .2 * i, 0)) for i in range(4)]
    show(ob)


@modell
def gluecksrad():
    """Großes Glücksrad mit bunten Feldern auf einem Ständer"""
    g, ob = BRASS(), []
    F = ((.36, .05, .06), (.55, .42, .10), (.05, .13, .30), (.06, .24, .11))
    for i in range(16):
        a, b = i * TAU / 16, (i + 1) * TAU / 16
        f = prism('fe', [(0, 0), (1.35 * math.cos(a), 1.35 * math.sin(a)), (1.35 * math.cos(b), 1.35 * math.sin(b))], .10, tri('rad%d' % (i % 4), F[i % 4], .8, 1.2), 0)
        f.location = (0, 2.75, .12)
        ob += [f, N.egg((1.42 * math.cos(a), 2.75 + 1.42 * math.sin(a), .20), (.045, .045, .07), g), box('mu', (1.0 * math.cos((a + b) / 2), 2.75 + 1.0 * math.sin((a + b) / 2), .18), (.16, .16, .02), mehl() if i % 2 else g, .01, (0, 0, a + .8))]
    ob += [ring('ra', 1.42, .08, alt(0, .5), (0, 2.75, .12)), N.egg((0, 2.75, .2), (.24, .24, .12), g), box('st', (0, 1.5, -.15), (.30, 3.0, .22), alt(0, .55), .03), box('fu', (0, .12, 0), (1.9, .24, 1.0), alt(0, .5), .05), prism('ze', [(-.14, 0), (.14, 0), (0, -.38)], .08, tri('zeiger', (.45, .05, .04)), .01)]
    ob[-1].location = (0, 4.45, .25)
    ob += [box('zs', (0, 4.35, .02), (.12, .5, .3), alt(0, .5), .02), box('zb', (0, 3.0, -.1), (.2, 3.0, .12), alt(0, .5), .02)]
    show(ob)


@modell
def tresor():
    """Schwerer Eisenschrank mit Rad, Riegeln und offenem Münzsack daneben"""
    e, g, ob = iron(), BRASS(), []
    ob += [box('k', (0, 1.45, -.15), (1.95, 2.7, 1.5), e, .08), box('t', (0, 1.45, .62), (1.62, 2.3, .12), steel('tuer'), .05)] + [box('fu', (x, .08, z), (.3, .16, .3), e, .02) for x in (-.7, .7) for z in (-.6, .3)] + [N.egg((x * .9, .35 + i * .55, .64), (.05, .05, .05), g) for x in (-1, 1) for i in range(5)]
    ob += [ring('ra', .30, .04, g, (0, 1.5, .80)), N.egg((0, 1.5, .78), (.10, .10, .08), g)] + [tube('sp', [(0, 1.5, .80), (.42 * math.cos(a), 1.5 + .42 * math.sin(a), .82)], .025, g) for a in np.arange(.3, TAU, TAU / 5)] + [box('sc', (.55, 1.0, .70), (.16, .26, .03), g, .01), box('kr', (0, 2.35, .70), (.5, .3, .03), g, .01)]
    ob += [pil((.72, .30, 1.05), (.7, .62, .6), leather('sack', (.30, .21, .11)), 2.2)] + muenzen((.58, .58, .95), 7, 8, .07) + muenzen((.1, .02, 1.15), 5, 9, .07) + [box('ba', (-.5 + i * .22, 2.86, -.1), (.19, .11, .44), tri('goldb', (.60, .42, .12), rough=.3), .02) for i in range(4)]
    show(ob)


@modell
def prunkschreibtisch():
    """Großer Schreibtisch des Inhabers, zwei Felder breit, mit Büchern, Waage und Goldstapeln"""
    m, g, ob = alt(0, .5), BRASS(), []
    ob += [box('kl', (s * 1.55, .75, 0), (1.35, 1.45, 1.4), m, .04) for s in (-1, 1)] + [box('rw', (0, .9, -.45), (2.0, 1.1, .1), alt(1, .6), .02), box('pl', (0, 1.55, 0), (4.8, .16, 1.85), m, .05), box('fi', (0, 1.64, .05), (3.0, .02, 1.3), tri('filz', (.05, .17, .09)), 0)]
    ob += [box('sl', (s * 1.55, .32 + i * .44, .72), (1.12, .37, .05), alt(2, .7), .02) for s in (-1, 1) for i in range(3)] + [N.egg((s * 1.55, .32 + i * .44, .77), (.05, .05, .04), g) for s in (-1, 1) for i in range(3)]
    ob += [box('bu', (-.25, 1.69, .15), (1.05, .08, .72), PAPER(), .01, (0, .1, 0)), box('bz', (-.25, 1.735, .15), (.02, .01, .7), INK(), 0, (0, .1, 0))] + [box('zl', (-.25 + s * .25, 1.735, -.08 + i * .09), (.36, .006, .018), INK(), 0, (0, .1, 0)) for s in (-1, 1) for i in range(5)]
    ob += muenzen((.75, 1.64, .2), 9, 12, .06) + kerze((-1.9, 1.63, -.4), .5) + kerze((1.95, 1.63, -.4), .5) + [box('bs', (1.6, 1.69 + i * .10, .25), (.55, .09, .42), tri('bu%d' % i, CLR[i % 3], .5, 1, rough=.7), .01, (0, .2 * i, 0)) for i in range(3)] + [tube('fe', [(-1.15, 1.80, -.35), (-1.0, 2.25, -.5)], .018, PAPER()), an(lathe('ti', [(.001, 0), (.10, 0), (.12, .10), (.05, .16), (.001, .16)], tri('tinte', (.02, .03, .07), rough=.06)), (-1.15, 1.63, -.35))]
    show(ob)


@modell
def vitrine():
    """Gläserne Vitrine mit Pokalen, Krone und Juwelen"""
    m, g, ob = alt(0, .5), BRASS(), []
    ob += [box('u', (0, .45, -.3), (2.3, .9, 1.1), m, .04), box('d', (0, 4.0, -.3), (2.5, .2, 1.25), m, .05), box('rw', (0, 2.4, -.80), (2.2, 3.0, .08), tri('samt', (.16, .04, .07)), .01)] + [box('p', (x, 2.4, z), (.11, 3.0, .11), m, .02) for x in (-1.1, 1.1) for z in (-.78, .2)] + [box('b', (0, y, -.3), (2.15, .06, .95), alt(1, .6), .01) for y in (1.75, 2.85)]
    pk = lambda x, y, k: [an(lathe('pk', [(.001, 0), (.16 * k, 0), (.05 * k, .07), (.04 * k, .25 * k), (.19 * k, .45 * k), (.21 * k, .72 * k), (.17 * k, .72 * k), (.001, .45 * k)], g, 14), (x, y, -.3))] + [tube('hk', [(x + s * .19 * k, y + .65 * k, -.3), (x + s * .34 * k, y + .58 * k, -.3), (x + s * .15 * k, y + .42 * k, -.3)], .022, g) for s in (-1, 1)]
    ob += pk(-.55, .92, .95) + pk(.55, .92, .8) + pk(0, 2.89, 1.15)
    ob += [pil((0, 1.86, -.3), (.8, .18, .6), tri('kissen', (.30, .05, .08)), 3), ring('kr', .22, .04, g, (0, 2.02, -.3))] + [N.egg((.22 * math.cos(a), 2.14, -.3 + .22 * math.sin(a)), (.035, .13, .035), g) for a in np.arange(0, TAU, TAU / 7)] + [N.egg((x, 1.85, -.1), (.09, .07, .09), tri('jw%d' % i, c, rough=.08)) for i, (x, c) in enumerate(((-.75, (.05, .35, .15)), (.72, (.40, .03, .06)), (.85, (.06, .12, .45))))]
    ob += [box('gs', (-.8, 3.05, -.3), (.35, .32, .30), g, .04), an(lathe('va', [(.001, 0), (.10, 0), (.18, .22), (.07, .45), (.10, .52), (.001, .52)], tri('porz', (.55, .57, .60), rough=.2)), (.75, 2.88, -.3))]
    show(ob)


@modell
def bueste():
    """Marmorbüste des Hausherrn mit Zylinder auf einer Säule"""
    s, ob = marmor(), []
    ob += [an(lathe('sa', [(.001, 0), (.58, 0), (.58, .15), (.42, .25), (.36, .4), (.33, 1.9), (.42, 2.0), (.55, 2.1), (.55, 2.22), (.001, 2.22)], s, 20), (0, 0, 0)), box('so', (0, 2.30, 0), (.7, .16, .5), ruß(), .03)]
    ob += [N.egg((0, 2.72, 0), (.44, .32, .24), s), tube('ha', [(0, 2.9, 0), (0, 3.15, .02)], .13, s), N.egg((0, 3.35, .03), (.20, .26, .22), s), N.egg((0, 3.33, .25), (.045, .07, .06), s), N.egg((-.09, 3.24, .23), (.10, .035, .05), s, (0, 0, .35)), N.egg((.09, 3.24, .23), (.10, .035, .05), s, (0, 0, -.35)), an(lathe('hu', [(.001, 3.95), (.22, 3.95), (.21, 3.52), (.36, 3.50), (.36, 3.46), (.001, 3.46)], ruß(), 18), (0, 0, 0)), box('sl', (0, .6 + 1.2, .36), (.45, .18, .04), BRASS(), .01)]
    show(ob)


@modell
def auf_bankett():
    """Silberleuchter, Obstschale, Kuchen und feines Gedeck, gut zwei Felder breit"""
    s, g, ob = steel('silber'), BRASS(), []
    ob += [box('lf', (0, .012, 0), (6.6, .02, .62), cl(1), 0)]
    for x in (-2.0, 2.0):
        ob += [an(lathe('le', [(.001, 0), (.2, 0), (.05, .08), (.04, .6), (.001, .62)], s, 12), (x, .02, 0))] + [o for d in (-.3, 0, .3) for o in [tube('ar', [(x, .45, 0), (x + d, .42, 0), (x + d, .60, 0)], .025, s)] + kerze((x + d, .60, 0), .3)]
    ob += [an(lathe('os', [(.001, 0), (.18, 0), (.06, .08), (.06, .2), (.42, .34), (.40, .38), (.001, .28)], g, 16), (-.5, .02, 0))] + [N.egg((-.5 + .2 * math.cos(i * 1.3) * (i > 0), .42 + .12 * (i == 0), .2 * math.sin(i * 1.3) * (i > 0)), (.11, .11, .11), tri('ob%d' % (i % 3), ((.45, .04, .02), (.55, .33, .04), (.30, .35, .04))[i % 3], rough=.3)) for i in range(6)]
    ob += [an(lathe('kt', [(.001, .02), (.36, .02), (.36, .30), (.001, .30)], tri('torte', (.58, .44, .36)), 20), (.65, 0, 0)), an(lathe('kg', [(.001, .30), (.37, .30), (.34, .36), (.001, .37)], mehl(), 20), (.65, 0, 0))] + [N.egg((.65 + .26 * math.cos(a), .39, .26 * math.sin(a)), (.045, .045, .045), tri('kirsche', (.45, .02, .03), rough=.2)) for a in np.arange(0, TAU, TAU / 7)]
    for i, x in enumerate((-2.6, -.9, .9, 2.6)):
        for z in (-.58, .58):
            ob += [an(lathe('te', [(.001, .015), (.26, .03), (.28, .05), (.001, .03)], tri('porz', (.58, .58, .56), rough=.2), 18), (x, 0, z)), box('ms', (x + .36, .02, z), (.03, .015, .38), s, 0), box('gb', (x - .36, .02, z), (.04, .015, .36), s, 0)]
    show(ob)


# ---------------------------------------------------------------- Handwerkshof
@modell
def drechselbank():
    """Wippdrehbank mit halb gedrechseltem Stuhlbein, Pedal und Spänen, zwei Felder breit"""
    m, h, q, ob = alt(0, .9), wood('hell', (.55, .38, .20), 0), rnd(6), []
    ob += [box('bt', (0, 1.55, z), (4.4, .22, .26), m, .03) for z in (-.26, .26)] + [box('be', (x, .75, z), (.24, 1.5, .24), m, .03, (.12 * (1 if z < 0 else -1), 0, 0)) for x in (-1.8, 1.8) for z in (-.42, .42)] + [box('qs', (x, .5, 0), (.14, .16, 1.1), m, .02) for x in (-1.8, 1.8)]
    ob += [box('do', (x, 2.05, 0), (.34, 1.0, .5), alt(1, .85), .04) for x in (-1.5, 1.2)] + [turned(lathe('bn', [(.001, 0), (.10, 0), (.14, .2), (.07, .35), (.13, .6), (.15, .9), (.08, 1.1), (.14, 1.3), (.14, 2.3), (.001, 2.3)], h, 14), (0, 0, 0))]
    b = ob.pop(); ob += [group([b], (-1.25, 2.3, 0), (0, PI / 2, 0), 1), box('au', (0, 2.05, .42), (1.8, .10, .14), m, .02), tube('me', [(.1, 2.16, .35), (.3, 2.3, 1.05)], .03, steel('me')), tube('mg', [(.3, 2.3, 1.05), (.42, 2.38, 1.4)], .05, h)]
    ob += [tube('wi', [(-1.9, 4.3, -.9), (-.9, 4.55, -.45), (.2, 4.35, 0)], .05, alt(0, .8)), tube('wp', [(-1.9, 0, -.9), (-1.9, 4.3, -.9)], .07, alt(0, .8)), tube('sn', [(.2, 4.35, 0), (.2, 2.3, 0), (.2, .25, .3)], .015, linen()), box('pe', (.2, .16, .2), (.3, .08, 1.9), m, .02, (.08, 0, 0))]
    ob += [ring('sp', .07 + .04 * q.random(), .018, h, (q.uniform(-1.6, 1.6), .03 + .03 * q.random(), q.uniform(-.3, 1.0)), .4) for i in range(22)] + [box('fb', (1.75 + i * .14, 1.95, .05), (.10, .9, .10), h, .02, (0, 0, .12 * i)) for i in range(2)]
    show(ob)


@modell
def schrank_roh():
    """Halb fertiger Schrank: eine Tür lehnt noch daneben, Hammer und Leimtopf darauf"""
    h, h2_, ob = wood('hell', (.55, .38, .20), 0), wood('hell2', (.48, .32, .16), 1), []
    ob += [box('s', (x, 2.0, -.2), (.12, 3.8, 1.2), h, .02) for x in (-1.05, 1.05)] + [box('b', (0, y, -.2), (2.1, .10, 1.15), h2_, .02) for y in (.25, 1.5, 2.6, 3.85)] + [box('r', (0, 2.0, -.78), (2.1, 3.7, .06), h2_, .01), box('so', (0, .10, -.2), (2.3, .2, 1.3), h, .03), box('kr', (0, 3.97, -.18), (2.4, .14, 1.4), h, .04)]
    t = [box('t', (0, 0, 0), (1.02, 3.3, .08), h, .02), box('f', (0, .75, .05), (.72, 1.35, .04), h2_, .03), box('f', (0, -.75, .05), (.72, 1.35, .04), h2_, .03)]
    ob += [group(t, (-.53, 2.05, .46), (0, 0, 0), 1), group([o.copy() if False else o for o in [box('t', (0, 0, 0), (1.02, 3.3, .08), h, .02), box('f', (0, .75, .05), (.72, 1.35, .04), h2_, .03), box('f', (0, -.75, .05), (.72, 1.35, .04), h2_, .03)]], (1.45, 1.62, .35), (-.16, -.5, .05), 1), N.egg((-.12, 2.05, .54), (.05, .05, .05), BRASS())]
    ob += [box('hk', (.45, 4.12, -.1), (.42, .15, .15), iron(), .02, (0, .5, 0)), tube('hs', [(.45, 4.12, -.1), (.05, 4.09, .15)], .03, alt(0, .9)), an(lathe('lt', [(.001, 0), (.16, 0), (.19, .26), (.16, .26), (.001, .2)], iron(), 12), (-.55, 4.04, -.1)), tube('pi', [(-.55, 4.2, -.1), (-.40, 4.62, 0)], .025, h)] + [box('sd', (.35 + .18 * i, 1.67, -.15), (.14, .24, .5), h, .01, (0, .1 * i, 0)) for i in range(3)]
    show(ob)


@modell
def formgehoelz():
    """Zu einem Fuchs und Kugeln geschnittener Buchs in der Holzkiste, Schere davor"""
    l, l2, q, ob = tri('buchs', (.07, .19, .05), .6, 1.6, scale=14, rough=1, bump=.8), tri('buchs2', (.10, .25, .07), .6, 1.5, scale=14, rough=1, bump=.8), rnd(4), []
    ob += [box('ki', (0, .45, 0), (1.5, .85, 1.2), alt(1, .9), .04), box('er', (0, .88, 0), (1.36, .05, 1.06), tri('erde', (.10, .06, .035), rough=1), 0)] + [box('ra', (0, y, .61), (1.56, .10, .05), iron(), .01) for y in (.2, .72)] + [tube('st', [(0, .85, 0), (0, 1.3, 0)], .06, alt(0, .7))]
    for (p, r) in (((0, 1.75, 0), (.62, .50, .42)), ((-.45, 2.35, 0), (.33, .32, .30)), ((-.80, 2.28, 0), (.20, .13, .14)), ((.62, 2.05, 0), (.22, .52, .20))):
        ob.append(N.egg(p, r, l, (0, 0, -.5 if p[0] > .5 else 0)))
    ob += [prism('oh', [(-.10, 0), (.10, 0), (0, .30)], .10, l2, .02) for _ in (0, 1)]
    ob[-1].location, ob[-2].location = (-.36, 2.60, .14), (-.36, 2.60, -.14)
    for i in range(90):
        c, r = (((0, 1.75, 0), (.62, .50, .42)), ((-.45, 2.35, 0), (.33, .32, .30)), ((.62, 2.05, 0), (.25, .50, .20)))[i % 3]
        d = Vector((q.normal(), q.normal(), q.normal())).normalized()
        ob.append(N.egg((c[0] + d.x * r[0], c[1] + d.y * r[1], c[2] + d.z * r[2]), (.07, .05, .07), (l, l2)[i % 2], tuple(q.uniform(-1, 1, 3))))
    ob += [tube('sc', [(.4 + s * .12, .06, 1.15), (.1 - s * .10, .05, .75)], .03, steel('sc')) for s in (-1, 1)] + [tube('sg', [(.4 + s * .12, .06, 1.15), (.5 + s * .2, .06, 1.4)], .05, alt(0, .9)) for s in (-1, 1)]
    show(ob)


@modell
def springbrunnen():
    """Runder Steinbrunnen mit zwei Schalen und Wasserstrahlen, zwei mal zwei Felder"""
    s, w, ob = marmor(.95), tri('brunnenwasser', (.18, .36, .42), .8, 1.3, rough=.05), []
    ob += [an(lathe('be', [(.001, 0), (2.1, 0), (2.1, .15), (1.95, .25), (1.95, .75), (2.12, .85), (2.12, 1.0), (1.78, 1.0), (1.72, .3), (.001, .3)], s, 12), (0, 0, 0)), an(lathe('wa', [(.001, .78), (1.76, .78)], w, 12), (0, 0, 0)), an(lathe('sa', [(.001, .3), (.45, .3), (.25, .6), (.20, 1.5), (.30, 1.7), (1.0, 1.95), (1.05, 2.05), (.92, 2.05), (.3, 1.85), (.14, 2.0), (.12, 2.7), (.45, 2.88), (.48, 2.95), (.40, 2.95), (.001, 2.85)], s, 20), (0, 0, 0)), an(lathe('w2', [(.14, 2.0), (.94, 2.0)], w, 16), (0, 0, 0)), N.egg((0, 3.1, 0), (.12, .2, .12), BRASS())]
    for i in range(8):
        a = i * TAU / 8
        ob.append(tube('st', [(r * math.cos(a), y, r * math.sin(a)) for r, y in ((.95, 2.05), (1.12, 1.98), (1.24, 1.6), (1.30, .80))], .035, w))
        if i % 2:
            ob.append(tube('s2', [(r * math.cos(a), y, r * math.sin(a)) for r, y in ((.42, 2.95), (.55, 2.85), (.62, 2.02))], .025, w))
    ob += [N.egg((1.2 * math.cos(a), .80, 1.2 * math.sin(a)), (.22, .02, .20), tri('blatt', (.08, .24, .08))) for a in (.3, 1.7, 3.9)] + [N.egg((1.2 * math.cos(a), .86, 1.2 * math.sin(a)), (.10, .08, .10), tri('rosebl', (.55, .25, .32))) for a in (.3, 3.9)]
    show(ob)


@modell
def mauerprobe():
    """Musterwand des Baumeisters: Bruchstein, Ziegel und Fachwerk mit Kelle, Mörtel und Lot, zwei Felder breit"""
    s, z, m, q, ob = stein('bruch', .9), ziegel(), alt(0, .6), rnd(14), []
    for r in range(6):
        x = -2.3 + (.15 if r % 2 else 0)
        while x < -.75:
            w = .38 + .25 * q.random()
            ob.append(box('st', (x + w / 2, .22 + r * .36, -.2), (w - .03, .34, .75), s, .07))
            x += w
    for r in range(11 if True else 0):
        for i in range(4):
            if r > 7 and i > 10 - r:
                continue
            ob.append(box('zi', (-.52 + i * .38 + (.10 if r % 2 else 0), .14 + r * .205, -.2), (.35, .18, .65), z, .02))
    ob += [box('bk', (x, 1.35, -.2), (.20, 2.7, .5), m, .03) for x in (1.15, 2.35)] + [box('bq', (1.75, y, -.2), (1.4, .20, .5), m, .03) for y in (.1, 2.7)] + [box('bs', (1.75, 1.4, -.17), (.18, 2.7, .48), m, .02, (0, 0, .42)), box('pu', (1.75, 1.4, -.25), (1.1, 2.5, .38), tri('lehmputz', (.55, .46, .34), .75, 1.15, scale=3, rough=1), .01)]
    ob += [an(lathe('ei', [(.001, 0), (.26, 0), (.34, .42), (.29, .42), (.001, .34)], wood('eimer', (.4, .27, .15), 0)), (-1.7, 0, .75)), an(lathe('mo', [(.001, .38), (.30, .37)], stein('mo', 1.1)), (-1.7, 0, .75)), tube('kg', [(-1.55, .45, .8), (-1.35, .75, .9)], .04, alt(0, .9)), box('kl', (-.15, .05, .75), (.3, .03, .4), steel('ke'), .01, (0, .4, 0)), tube('lo', [(.9, 2.75, .18), (.9, 1.0, .18)], .01, linen()), an(lathe('lg', [(.001, -.25), (.08, 0), (.001, .06)], BRASS()), (.9, .95, .18))] + [box('zs', (.55 + .2 * (i % 2), .11 + .19 * (i // 2), .70), (.19, .17, .42), z, .02) for i in range(5)]
    show(ob)


@modell
def kranmodell():
    """Kleiner Baukran aus Holz mit Tretrad auf einem Arbeitstisch"""
    m, h, ob = alt(0, .85), wood('hell', (.55, .38, .20), 0), []
    ob += [box('pl', (0, 1.42, 0), (2.1, .14, 1.6), m, .03)] + [box('be', (x, .7, z), (.16, 1.4, .16), m, .02) for x in (-.9, .9) for z in (-.65, .65)]
    ob += [box('gr', (0, 1.54, 0), (1.5, .08, 1.1), h, .01), box('ma', (0, 2.5, -.1), (.12, 1.9, .12), h, .01), box('au', (.35, 3.45, -.1), (1.7, .11, .11), h, .01, (0, 0, .28)), box('st', (.25, 3.0, -.1), (.08, 1.0, .08), h, .01, (0, 0, -.75)), tube('se', [(1.12, 3.65, -.1), (1.12, 2.1, -.1)], .012, linen()), box('la', (1.12, 1.95, -.1), (.28, .2, .22), stein('bruch'), .03)]
    ob += [ring('ra', .46, .035, h, (-.3, 2.1, z)) for z in (.12, .38)] + [box('sp', (-.3 + .46 * math.cos(a), 2.1 + .46 * math.sin(a), .25), (.06, .03, .28), h, 0, (0, 0, a)) for a in np.arange(0, TAU, TAU / 14)] + [box('rs', (-.3, 2.1, .25), (.9, .05, .05), h, 0, (0, 0, a)) for a in (0, 1.05, 2.1)]
    ob += [box('pa', (.55, 1.51, .5), (.8, .015, .45), PAPER(), 0, (0, -.2, 0))] + [box('zi', (-.7 + i * .12, 1.63, -.4), (.10, .09, .2), ziegel(), .01) for i in range(4)]
    show(ob)


# ---------------------------------------------------------------- Scheune und Ställe
@modell
def pflug():
    """Räderpflug mit Eisenschar, zwei Felder breit"""
    m, e, ob = alt(0, .9), iron(), []
    ob += [tube('ba', [(-2.0, .85, 0), (-.2, .95, 0), (1.0, .55, 0)], .10, m)] + [tube('st', [(.7, .45, s * .1), (1.4, 1.0, s * .28), (2.1, 1.65, s * .42)], .065, m) for s in (-1, 1)] + [tube('qs', [(1.5, 1.08, -.3), (1.5, 1.08, .3)], .045, m)]
    ob += [prism('sc', [(-.35, 0), (1.0, 0), (.9, .6), (.3, .62)], .08, steel('schar'), .02), box('se', (-.75, .5, 0), (.10, 1.1, .05), steel('sech'), .01, (0, 0, .2))]
    ob[-2].location = (-.1, .05, .1)
    for s in (-1, 1):
        ob += [ring('ra', .50, .06, m, (-1.9, .52, s * .55)), N.egg((-1.9, .52, s * .55), (.11, .11, .10), e)] + [box('sp', (-1.9, .52, s * .55), (.95, .05, .05), m, .01, (0, 0, a)) for a in (.2, 1.25, 2.3)]
    ob += [tube('ac', [(-1.9, .52, -.65), (-1.9, .52, .65)], .05, e), tube('ke', [(-2.05, .8, 0), (-2.5, .35, .1), (-2.7, .05, .3)], .035, e)]
    show(ob)


@modell
def huehnernest():
    """Legekiste mit Stroh, drei Eiern und zwei Hennen"""
    m, q, ob = alt(1, .95), rnd(5), []
    st = tri('stroh', (.52, .39, .14), .7, 1.3, scale=8, rough=1)
    ob += [box('k', (0, .15, 0), (2.1, .3, 1.3), m, .03), box('r', (0, .9, -.62), (2.1, 1.6, .08), m, .02), box('d', (0, 1.75, -.1), (2.3, .09, 1.5), alt(0, .8), .02, (.18, 0, 0)), box('v', (0, .42, .62), (2.1, .3, .08), m, .02)] + [box('s', (x, .9, 0), (.08, 1.55, 1.25), m, .02) for x in (-1.02, 0, 1.02)]
    for i in range(70):
        ob.append(tube('h', [(q.uniform(-.95, .95), .38 + .14 * q.random(), q.uniform(-.5, .6)) for _ in (0, 1)], .014, st))
    ob += [N.egg((-.6 + i * .16, .50, .25 + .1 * (i % 2)), (.075, .095, .075), tri('ei', (.62, .50, .38)), (.5, 0, .4)) for i in range(3)]
    for x, z, c, a in ((.5, .05, (.34, .16, .06), .3), (1.45, .9, (.55, .50, .42), -.8)):
        y = .55 if z < .5 else .34
        f = tri('henne%d' % int(c[0] * 100), c, .6, 1.3, scale=8, rough=1, bump=.6)
        o = [N.egg((0, 0, 0), (.24, .25, .36), f), N.egg((0, .28, .26), (.12, .17, .12), f), N.egg((0, .44, .32), (.10, .10, .11), f), N.egg((0, .55, .31), (.025, .07, .08), tri('kamm', (.5, .04, .03))), N.egg((0, .36, .41), (.025, .05, .03), tri('kamm', (.5, .04, .03))), prism('sb', [(-.03, 0), (.03, 0), (0, .09)], .03, BRASS(), 0), N.egg((0, .2, -.36), (.08, .22, .14), f, (-.6, 0, 0))] + [N.egg((s * .22, .02, -.03), (.06, .17, .26), f) for s in (-1, 1)]
        o[5].location, o[5].rotation_euler = (0, .43, .41), (PI / 2, 0, 0)
        if z > .5:
            o += [tube('be', [(s * .09, -.2, 0), (s * .09, -.34, .02)], .02, BRASS()) for s in (-1, 1)]
        ob.append(group(o, (x, y + .05, z), (0, a, 0), 1))
    show(ob)


@modell
def putzplatz():
    """Putzkiste, Striegel, Hufeisen, Halfter und Decke für die Pferde"""
    m, e, ob = alt(0, .9), iron(), []
    ob += [box('ki', (-.3, .32, .1), (1.1, .6, .75), m, .03), tube('he', [(-.8, .6, .1), (-.7, 1.0, .1), (.1, 1.0, .1), (.2, .6, .1)], .035, e), box('bu', (-.5, .70, .1), (.34, .16, .2), alt(1, 1), .03), box('bo', (-.5, .61, .1), (.32, .08, .18), tri('borste', (.30, .22, .12), rough=1), 0), box('bu', (-.05, .68, .2), (.28, .14, .2), alt(2, 1), .03, (0, .6, 0))]
    ob += [box('br', (0, 2.9, -.95), (2.1, .34, .10), m, .02)] + [tube('ha', [(x, 2.88, -.9), (x, 2.85, -.65), (x, 3.0, -.6)], .03, e) for x in (-.8, 0, .8)]
    for x in (-.8, 0):
        ob += [ring('hl', .26, .03, leather('hl', (.20, .10, .05)), (x, 2.5, -.68)), tube('zu', [(x - .2, 2.35, -.68), (x - .1, 1.6, -.7), (x + .12, 1.5, -.7), (x + .2, 2.35, -.68)], .022, leather('hl', (.20, .10, .05)))]
    ob += [box('de', (.8, 2.25, -.72), (.72, 1.25, .12), cl(1), .05), box('ds', (.8, 1.75, -.655), (.72, .14, .02), cl(2), 0)] + [ring('hu', .17, .035, e, (.75 + .3 * (i % 2), .05 + .05 * i, .35), .7, .8) for i in range(3)]
    show([o if o.name[:2] != 'hu' else an(o, (.0, .0, .0)) for o in ob])


@modell
def sattelbock():
    """Sattel auf einem Holzbock mit Decke, Zaumzeug und Steigbügeln"""
    l, l2, m, ob = leather('sattel', (.26, .12, .05)), leather('sattel2', (.15, .07, .03)), alt(0, .9), []
    ob += [box('bb', (0, 1.55, 0), (.32, .22, 2.0), m, .05)] + [box('bn', (s * .35, .75, z), (.12, 1.55, .14), m, .02, (0, 0, s * .28)) for s in (-1, 1) for z in (-.75, .75)]
    ob += [grid('dk', lambda u, v: (.62 * math.sin((u - .5) * 2.7), 1.70 - .95 * (1 - math.cos((u - .5) * 2.7)) * .75, -.72 + v * 1.44), 20, 6, cl(1)), grid('sa', lambda u, v: ((.58 + .03) * math.sin((u - .5) * 2.1) * (1 + .0 * v), 1.79 - .80 * (1 - math.cos((u - .5) * 2.1)) + .22 * abs(v * 2 - 1) ** 3, -.55 + v * 1.1), 20, 10, l), N.egg((0, 2.02, .55), (.09, .18, .08), l2), N.egg((0, 1.97, -.56), (.34, .16, .09), l2)]
    for s in (-1, 1):
        ob += [box('ri', (s * .60, 1.15, .1), (.03, .7, .09), l2, .01), ring('bg', .14, .025, steel('bg'), (s * .62, .68, .1), 1)]
    ob += [tube('za', [(.1, 2.0, .6), (.4, 1.5, 1.05), (.1, 1.1, 1.08), (-.3, 1.6, 1.05), (-.05, 2.0, .62)], .022, l2)]
    show(ob)


# ---------------------------------------------------------------- Schloss
@modell
def fuerstenthron():
    """Thron unter einem Baldachin auf zwei Stufen, gut zwei Felder breit"""
    g, m, t, ob = BRASS(), alt(0, .5), cl(1), []
    s = stein('platte', .95)
    ob += [box('s1', (0, .12, .35), (6.6, .24, 3.9), s, .04), box('s2', (0, .36, .05), (4.8, .24, 2.9), s, .04), box('lf', (0, .495, .9), (1.5, .03, 1.3), t, 0), box('l2', (0, .255, 2.0), (1.5, .03, 1.0), t, 0)]
    ob += [box('si', (0, 1.25, .1), (1.5, .28, 1.35), m, .04), pil((0, 1.42, .12), (1.3, .26, 1.15), t, 4), box('rl', (0, 2.55, -.55), (1.55, 2.9, .22), m, .04), pil((0, 2.45, -.42), (1.15, 2.1, .18), t, 4)]
    ob += [box('bn', (x * .68, .82, z), (.2, .72, .2), g, .03) for x in (-1, 1) for z in (-.45, .65)] + [box('al', (x * .80, 1.95, .1), (.24, .18, 1.35), g, .05) for x in (-1, 1)] + [box('as', (x * .80, 1.6, .62), (.16, .55, .16), g, .03) for x in (-1, 1)] + [N.egg((x * .80, 2.0, .78), (.17, .17, .14), g) for x in (-1, 1)]
    k = prism('kr', [(-.78, 0), (.78, 0), (.9, .62), (.45, .35), (0, .85), (-.45, .35), (-.9, .62)], .2, g, .03); k.location = (0, 3.95, -.55)
    ob += [k] + [N.egg((x, y, -.50), (.09, .09, .09), tri('rubin', (.42, .03, .05), rough=.08)) for x, y in ((0, 4.82), (-.9, 4.60), (.9, 4.60), (0, 4.2))]
    ob += [grid('vh', lambda u, v: ((u - .5) * 4.4, 6.0 - v * 5.5, -1.02 + .08 * math.sin(u * 44)), 60, 4, t), box('hs', (0, 6.05, -.55), (4.7, .22, 1.35), m, .05), box('gl', (0, 5.92, .10), (4.7, .10, .06), g, .01)]
    ob += [prism('za', [(-.28, 0), (.28, 0), (0, -.45)], .05, t if i % 2 else linen(), 0) for i in range(8)]
    for i in range(8):
        ob[-8 + i].location = (-1.96 + i * .56, 5.88, .10)
    ob += [box('ws', (0, 5.15, -.88), (.9, 1.0, .05), g, .05), prism('bw', [(-.3, -.1), (.3, -.1), (.36, .32), (.16, .12), (0, .42), (-.16, .12), (-.36, .32)], .05, tri('wappen', (.10, .13, .26)), .01)]
    ob[-1].location = (0, 5.05, -.84)
    ob += [an(lathe('fl', [(.001, 0), (.28, 0), (.07, .12), (.05, 1.5), (.30, 1.7), (.26, 1.78), (.001, 1.7)], g, 12), (x * 1.95, .48, .55)) for x in (-1, 1)]
    for x in (-1.95, 1.95):
        ob += flame((x, 2.2, .55), .55, .2, 3 if x > 0 else 4, 2)
    show(ob)


@modell
def kuechenherd():
    """Gemauerter Schlossherd mit Rauchfang, drei Felder breit: Töpfe, Pfannen, Glut"""
    s, p, c, ob = stein('bruch', .9), stein('platte', .8), tri('kupfer', (.46, .20, .09), .8, 1.3, rough=.25), []
    for r in range(4):
        for i in range(9):
            x = -3.15 + i * .79
            if r < 3 and i in (2, 3, 5, 6):
                continue
            ob.append(box('st', (x, .2 + r * .36, -.1), (.77, .34, 1.95), s, .06))
    ob += [box('pl', (0, 1.62, 0), (7.3, .16, 2.2), p, .05), box('rw', (0, .7, -.9), (6.8, 1.4, .1), ruß(), 0)] + [o for x in (-1.2, 1.2) for o in glut((x, .18, .3), .5, 12)] + [group(feuer(0, 0, .55), (x, .2, .2), (0, x, 0), 1) for x in (-1.2, 1.2)]
    ob += [prism('hb', [(-3.7, 0), (3.7, 0), (2.0, 1.9), (-2.0, 1.9)], 1.5, tri('lehmputz', (.55, .46, .34), .75, 1.15, scale=3, rough=1), .04)]
    ob[-1].location = (0, 3.7, -.35)
    ob += [box('hk', (0, 3.68, -.3), (7.5, .24, 1.75), alt(0, .5), .05)]
    for i, x in enumerate((-3.0, -2.3, -1.6, 1.5, 2.2, 2.9)):
        r = .22 + .05 * (i % 3)
        ob += [turned(lathe('pf', [(.001, .0), (r, .02), (r + .03, .12), (r, .12), (.001, .04)], c, 16)), box('st', (0, r + .35, .05), (.05, .6, .03), iron(), .01)]
        a, b = ob.pop(), ob.pop()
        ob.append(group([a, b], (x, 2.75, .60), (0, 0, 0), 1))
    for x, r, h in ((-2.5, .42, .6), (-1.2, .55, .75), (0, .32, .4), (1.2, .48, .55), (2.5, .36, .7)):
        ob += [an(lathe('tp', [(.001, 0), (r * .9, 0), (r, .1), (r, h), (r * 1.08, h + .03), (r * .9, h), (.001, h - .1)], c if r < .5 else iron(), 18), (x, 1.70, .15))] + [tube('hg', [(x + q * r, 1.7 + h * .7, .15), (x + q * (r + .14), 1.7 + h * .8, .15), (x + q * r, 1.7 + h * .95, .15)], .025, iron()) for q in (-1, 1)]
    ob += [N.egg((-1.2 + .2 * math.cos(i * 2), 2.38, .15 + .2 * math.sin(i * 2)), (.14, .07, .12), tri('moehre%d' % (i % 2), ((.55, .24, .05), (.25, .33, .08))[i % 2])) for i in range(5)] + [tube('kl', [(1.2, 2.1, .15), (1.55, 2.9, .3)], .03, alt(0, 1))]
    show(ob)


@modell
def kuecheninsel():
    """Schwerer Hackblock, zwei Felder breit: Gemüse, Geflügel, Messer, darunter Körbe"""
    m, h, ob = alt(0, .8), wood('hell', (.55, .38, .20), 0), []
    ob += [box('pl', (0, 1.50, 0), (4.6, .30, 1.9), h, .05), box('ub', (0, .45, 0), (4.1, .12, 1.5), m, .02)] + [box('be', (x, .72, z), (.28, 1.44, .28), m, .04) for x in (-2.0, 2.0) for z in (-.7, .7)]
    gr, or_ = tri('kohl', (.20, .34, .09), .6, 1.4, scale=7), tri('moehre0', (.55, .24, .05))
    ob += [N.egg((-1.75, 1.88, -.3), (.30, .26, .30), gr), N.egg((-1.2, 1.84, -.45), (.25, .21, .25), gr)] + [tube('mo', [(-1.9 + i * .13, 1.69, .25 + .05 * i), (-1.75 + i * .13, 1.69, .75 + .03 * i)], .05, or_) for i in range(4)] + [N.egg((-1.15 + .15 * i, 1.71, .55 - .1 * (i % 2)), (.10, .08, .10), tri('zwiebel', (.42, .22, .10), rough=.35)) for i in range(3)]
    gef = tri('gerupft', (.60, .42, .28), .85, 1.15, rough=.5)
    ob += [box('bt', (.25, 1.68, .05), (1.35, .07, .95), m, .02), N.egg((.2, 1.92, .05), (.42, .24, .28), gef), N.egg((-.05, 2.06, .05), (.24, .14, .2), gef)] + [tube('sk', [(.45, 1.92, .05 + q * .18), (.75, 1.85, .05 + q * .22), (.9, 1.98, .05 + q * .22)], .05, gef) for q in (-1, 1)]
    ob += [box('ms', (1.1, 1.67, .45), (.62, .02, .13), steel('ms'), 0, (0, .3, 0)), tube('mg', [(1.38, 1.68, .36), (1.68, 1.68, .27)], .035, alt(0, .4)), an(lathe('sb', [(.001, 0), (.22, 0), (.42, .28), (.37, .28), (.001, .1)], N.clay()), (1.75, 1.65, -.35)), an(lathe('me', [(.001, .2), (.34, .22), (.001, .32)], mehl()), (1.75, 1.65, -.35))] + [tube('nh', [(.9, 1.74, -.55), (1.35, 1.74, -.65)], .08, h)]
    for x, c in ((-1.2, or_), (.0, tri('ruebe', (.34, .10, .18))), (1.2, tri('kartoffel', (.38, .26, .13)))):
        ob += [an(lathe('ko', [(.001, 0), (.36, 0), (.46, .36), (.42, .36), (.001, .1)], tri('weide', (.36, .24, .11), scale=10, rough=1), 14), (x, .51, 0))] + [N.egg((x + .2 * math.cos(i * 2.3), .86, .2 * math.sin(i * 2.3)), (.13, .11, .13), c) for i in range(6)]
    show(ob)


@modell
def wildhaken():
    """Wandbrett der Küche mit Fasan, Hase, Zöpfen aus Knoblauch und Zwiebeln"""
    ob = [box('br', (0, 3.6, .06), (3.4, .24, .12), alt(0, .6), .02)]
    for i, x in enumerate((-1.35, -.7, .05, .75, 1.35)):
        ob += [tube('hk', [(x, 3.6, .12), (x, 3.55, .26), (x, 3.68, .30)], .03, iron())]
    fa, ha = tri('fasan', (.34, .16, .06), .6, 1.4, scale=9, rough=1, bump=.6), tri('hase', (.40, .30, .20), .7, 1.3, scale=10, rough=1, bump=.6)
    ob += [N.egg((-1.35, 2.45, .28), (.22, .42, .2), fa), tube('fh', [(-1.35, 2.15, .28), (-1.33, 1.8, .30)], .07, tri('fasanh', (.05, .20, .13))), N.egg((-1.33, 1.72, .32), (.09, .11, .1), tri('fasanh', (.05, .20, .13)))] + [tube('fs', [(-1.35 + q * .05, 2.8, .25), (-1.35 + q * .18, 3.5, .2)], .025, fa) for q in (-1, 0, 1)]
    ob += [N.egg((.05, 2.5, .26), (.19, .55, .17), ha), N.egg((.05, 1.88, .30), (.13, .17, .15), ha)] + [tube('oh', [(.05 + q * .06, 1.78, .30), (.05 + q * .1, 1.42, .33)], .035, ha) for q in (-1, 1)] + [tube('hb', [(.05 + q * .08, 2.95, .25), (.05 + q * .03, 3.5, .24)], .045, ha) for q in (-1, 1)]
    for x, c, n in ((-.7, (.62, .57, .46), 11), (.75, (.44, .20, .08), 9), (1.35, (.50, .06, .03), 13)):
        m = tri('zopf%d' % n, c, .8, 1.2, rough=.4)
        ob += [tube('zo', [(x, 3.55, .24), (x, 3.45 - n * .13, .2)], .03, linen())] + [N.egg((x + .10 * (-1) ** i, 3.35 - i * .13, .24 + .05 * (i % 3)), (.10, .09, .10) if n < 13 else (.05, .13, .05), m) for i in range(n)]
    show(ob)


@modell
def geschirrschrank():
    """Breite Anrichte mit Zinntellern, Krügen und Tuch, zwei Felder"""
    m, z, ob = alt(0, .7), steel('zinn'), []
    ob += [box('u', (0, .8, -.25), (4.6, 1.6, 1.2), m, .04), box('p', (0, 1.66, -.2), (4.8, .12, 1.4), alt(1, .6), .03), box('rw', (0, 3.0, -.80), (4.6, 2.7, .1), alt(2, .7), .02), box('kr', (0, 4.38, -.6), (4.85, .2, .75), m, .05)] + [box('sw', (x, 3.0, -.6), (.12, 2.6, .5), m, .02) for x in (-2.25, 2.25)] + [box('b', (0, y, -.62), (4.4, .08, .5), m, .01) for y in (2.55, 3.45)]
    ob += [box('tu', (x, .8, .37), (1.35, 1.25, .05), alt(1, .9), .03) for x in (-1.5, 0, 1.5)] + [N.egg((x + .5, .85, .42), (.05, .05, .05), BRASS()) for x in (-1.5, 0, 1.5)]
    for y, n, c in ((2.59, 6, z), (3.49, 5, tri('teller', (.52, .50, .44), rough=.3))):
        for i in range(n):
            ob.append(group([turned(lathe('te', [(.001, .03), (.24, .02), (.35, .06), (.33, .08), (.001, .05)], c, 18))], (-1.85 + i * 3.7 / (n - 1), y + .35, -.66), (-.18, 0, 0), 1))
    ob += [an(lathe('kr%d' % i, [(.001, 0), (.15, 0), (.22, .2), (.12, .44), (.15, .52), (.001, .5)], (N.clay(), z, tri('porz', (.55, .57, .60), rough=.2))[i % 3]), (x, 1.72, -.3)) for i, x in enumerate((-1.9, -1.45, -.95, 1.2, 1.75))] + [box('tl', (.2, 1.74, .0), (.9, .03, .9), cl(1), .01), box('th', (.2, 1.45, .51), (.9, .55, .03), cl(1), .01)] + laib((.2, 1.92, -.1), .24, 0)
    show(ob)


@modell
def turnierlanzen():
    """Bunte Turnierlanzen mit Wimpeln im Ständer, davor zwei Schilde und ein Topfhelm"""
    m, ob = alt(0, .6), []
    ob += [box('fu', (0, .15, -.3), (2.4, .3, .8), m, .04), box('ob', (0, 2.5, -.5), (2.4, .18, .35), m, .03)] + [box('st', (x, 1.3, -.5), (.16, 2.4, .2), m, .02) for x in (-1.1, 1.1)]
    F = (((.38, .05, .05), (.62, .56, .44)), ((.06, .14, .34), (.60, .44, .12)), ((.08, .26, .12), (.62, .56, .44)), ((.48, .33, .08), (.30, .05, .06)))
    for i, (a, b) in enumerate(F):
        x = -.8 + i * .54
        for k in range(9):
            ob.append(an(lathe('la', [(.001, 0), (.075 - k * .004, 0), (.072 - k * .004, .56), (.001, .56)], tri('lz%d%d' % (i, k % 2), (a, b)[k % 2], .8, 1.2), 8), (x, .28 + k * .56, -.45)))
        ob += [an(lathe('gl', [(.08, 1.55), (.24, 1.35), (.22, 1.33), (.07, 1.5)], steel('gl'), 12), (x, 0, -.45)), an(lathe('sp', [(.045, 5.3), (.07, 5.42), (.001, 5.75)], steel('gl'), 8), (x, 0, -.45)), prism('wi', [(0, 0), (.48, -.18), (0, -.42)], .02, tri('wi%d' % i, a), 0)]
        ob[-1].location = (x + .04, 4.95, -.42)
    ob += schild((-.62, .72, .35), .5, (.06, .13, .33), (-.3, .1, 0)) + schild((.55, .68, .38), .46, (.42, .06, .05), (-.3, -.15, .2))
    ob += [an(lathe('he', [(.24, 0), (.26, .12), (.27, .42), (.20, .58), (.001, .62)], steel('helm'), 12), (0, 2.59, -.45)), box('sl', (0, 2.95, -.21), (.34, .04, .05), ruß(), 0)]
    show(ob)


@modell
def ahnenbild():
    """Großes Bild eines Fürsten im Goldrahmen"""
    g, ob = BRASS(), []
    ob += [box('lw', (0, 3.15, .04), (1.9, 2.5, .05), tri('bildgrund', (.10, .085, .06), .5, 1.6, scale=2, rough=.7), 0)] + rahmen(1.95, 2.55, .20, g, 3.15, .06) + [N.egg((x * 1.02, 3.15 + y * 1.32, .12), (.17, .17, .06), g) for x in (-1, 1) for y in (-1, 1)]
    ob += [prism('ma', [(-.75, 0), (.75, 0), (.55, .75), (.22, 1.05), (-.22, 1.05), (-.55, .75)], .03, cl(1), .01), prism('pe', [(-.5, 0), (.5, 0), (.42, .22), (-.42, .22)], .03, linen(), .02)]
    ob[-2].location, ob[-1].location = (0, 1.95, .08), (0, 2.80, .10)
    ob += [N.egg((0, 3.42, .09), (.24, .32, .04), tri('hautb', (.48, .30, .19))), N.egg((0, 3.24, .115), (.20, .20, .03), tri('bart', (.30, .24, .18))), N.egg((0, 3.64, .10), (.27, .16, .035), tri('bart', (.30, .24, .18)))] + [N.egg((x, 3.48, .135), (.03, .022, .01), ruß()) for x in (-.09, .09)] + [N.egg((0, 3.38, .135), (.035, .07, .015), tri('hautb', (.48, .30, .19)))]
    k = prism('kr', [(-.28, 0), (.28, 0), (.32, .25), (.15, .12), (0, .3), (-.15, .12), (-.32, .25)], .03, g, .01); k.location = (0, 3.74, .12)
    ob += [k, box('ke', (0, 2.62, .115), (.5, .05, .02), g, 0), N.egg((0, 2.55, .12), (.08, .08, .02), g)]
    show(ob)


@modell
def gobelin():
    """Wandteppich, gut zwei Felder breit: Ritter vor dem Drachen"""
    t, f, d, r, g, ob = tri('gobgrund', (.20, .24, .16), .8, 1.2, scale=14, rough=1), cl(1), tri('gobdrache', (.34, .08, .05), .8, 1.2, scale=14, rough=1), tri('gobritter', (.50, .48, .42), .8, 1.2, scale=14, rough=1), tri('gobgold', (.52, .37, .12), .8, 1.2, scale=14, rough=1), []
    P = lambda pts, m, x=0, y=0, k=1.0, z=.08: an(prism('p', [(a * k, b * k) for a, b in pts], .025, m, 0), (x, y, z))
    ob += [box('st', (0, 4.55, .08), (5.9, .11, .11), alt(0, .5), .03), box('bo', (0, 3.0, .035), (5.5, 2.9, .03), f, 0), box('gr', (0, 3.0, .055), (5.0, 2.4, .02), t, 0)] + [N.egg((x * 3.0, 4.55, .08), (.12, .12, .12), BRASS()) for x in (-1, 1)]
    ob += [P([(-2.5, 0), (2.5, 0), (2.5, .45), (1.4, .75), (.3, .5), (-1.0, .8), (-2.5, .5)], tri('gobhuegel', (.13, .17, .08), .8, 1.2, scale=14, rough=1), 0, 1.8, 1, .068)]
    ob += [P([(-.9, 0), (-.3, .1), (.5, 0), (.9, .35), (1.45, .2), (1.0, .75), (.5, .8), (.35, 1.2), (.55, 1.55), (.2, 1.75), (-.05, 1.55), (.05, 1.1), (-.1, .8), (-.6, .6)], d, 1.1, 2.1), P([(0, 0), (.5, 1.05), (.9, .8), (1.0, 1.15), (1.35, .5), (.9, .3), (.7, .05)], d, 1.05, 2.75, .9, .09), P([(0, 0), (-.45, .1), (-.95, -.05), (-.55, -.12), (-.8, -.3), (-.35, -.2)], g, 1.05, 3.68, .85, .09)]
    ob += [P([(-.55, 0), (-.4, 0), (-.35, .45), (.3, .45), (.35, 0), (.5, 0), (.5, .7), (.8, 1.1), (.62, 1.3), (.35, 1.0), (-.5, .95), (-.75, .6), (-.6, .55)], r, -1.3, 2.05, 1.05), P([(-.2, 0), (.2, 0), (.25, .6), (-.25, .6)], f, -1.35, 2.95, 1, .095), an(N.egg((0, 0, 0), (.16, .19, .03), r), (-1.35, 3.72, .1)), box('la', (-.55, 3.25, .10), (1.9, .05, .02), g, 0, (0, 0, .2)), P([(0, 0), (.22, .08), (.1, .35)], f, -1.45, 3.85, 1.2, .095)]
    ob += [N.egg((x, 3.75, .07), (.13, .13, .01), g) for x in (-2.1, 2.15)] + [box('fr', (-2.6 + i * .2, 1.42, .05), (.05, .28, .03), g, 0) for i in range(27)]
    show(ob)


@modell
def fuerstenbett():
    """Breites Himmelbett mit Vorhängen und Goldknäufen, zwei mal zwei Felder"""
    m, g, t, ob = alt(0, .45), BRASS(), cl(1), []
    ob += [box('po', (x * 2.2, 2.6, z * 2.2), (.24, 5.2, .24), m, .04) for x in (-1, 1) for z in (-1, 1)] + [N.egg((x * 2.2, 5.35, z * 2.2), (.18, .22, .18), g) for x in (-1, 1) for z in (-1, 1)]
    ob += [box('ra', (0, .75, 0), (4.5, .5, 4.5), m, .05), box('kt', (0, 2.0, -2.15), (4.3, 2.4, .2), m, .05), box('kp', (0, 2.1, -2.03), (3.6, 1.7, .08), alt(2, .7), .04), box('ft', (0, 1.1, 2.15), (4.3, .9, .2), m, .05)]
    ob += [pil((0, 1.15, 0), (4.1, .55, 4.1), linen(), 7), pil((0, 1.36, .55), (4.25, .45, 3.1), t, 8), box('bo', (0, 1.58, .55), (1.0, .05, 3.0), g, .02)] + [pil((x, 1.55, -1.45), (1.6, .42, .9), linen(), 3) for x in (-.95, .95)] + [pil((0, 1.75, -1.05), (.9, .35, .55), g, 3)]
    ob += [box('hi', (0, 5.0, 0), (4.7, .14, 4.7), t, .03)] + [box('bl', (0, 4.72, z * 2.32), (4.7, .55, .06), t, .02) for z in (-1, 1)] + [box('bl', (x * 2.32, 4.72, 0), (.06, .55, 4.7), t, .02) for x in (-1, 1)] + [box('bg', (0, 4.45, 2.34), (4.7, .07, .06), g, 0)]
    for x in (-1, 1):
        for z, l in ((2.2, .55), (-2.2, .9)):
            ob.append(grid('vh', lambda u, v, x=x, z=z, l=l: (x * (2.2 - .0) + .07 * math.cos(u * 30), 4.5 - v * 4.1, z - (u * l * (1 - .55 * math.exp(-((v - .55) / .14) ** 2))) * (1 if z > 0 else -1)), 16, 14, t))
        ob.append(box('kd', (x * 2.25, 2.25, 1.98), (.18, .10, .35), g, .03))
    show(ob)


def _buecherwand(zahl, zwei):
    m, q, ob = alt(0, .5), rnd(zahl), []
    ob += [box('rw', (0, 2.9, -.80), (7.2, 5.5, .1), alt(1, .4), .02), box('so', (0, .2, -.35), (7.4, .4, 1.1), m, .04), box('kr', (0, 5.72, -.35), (7.6, .28, 1.15), m, .06)] + [box('sw', (x, 2.95, -.38), (.2, 5.3, .92), m, .03) for x in (-3.6, -1.2, 1.2, 3.6)]
    hoe = (.42, 1.35, 2.25, 3.10, 3.90, 4.70)
    for s in range(3):
        x0 = -3.5 + s * 2.4
        if zwei:  # unten Schranktüren statt Büchern
            ob += [box('tu', (x0 + .55 + d * 1.1, .87, .06), (1.04, .82, .08), alt(1, .8), .03) for d in (0, 1)] + [N.egg((x0 + 1.1 + d * .14, .9, .13), (.05, .05, .05), BRASS()) for d in (-1, 1)]
        for j, y in enumerate(hoe):
            if zwei and j == 0:
                continue
            ob.append(box('b', (x0 + 1.1, y, -.38), (2.2, .08, .85), m, .01))
            x, E = x0 + .05, x0 + 2.15
            if (s, j) in (((1, 5),) if zwei else ((0, 5), (2, 4))):
                ob += [N.egg((x0 + 1.1, y + .38, -.3), (.16, .2, .17), marmor()), an(lathe('sb', [(.001, .03), (.2, .03), (.1, .18), (.001, .2)], marmor()), (x0 + 1.1, y, -.3))]
                E = x0 + .75
            elif (s, j) == ((0, 3) if zwei else (1, 2)):
                ob += [tube('ro', [(x0 + .2 + i * .22, y + .14 + .16 * (i % 2), -.75), (x0 + .2 + i * .22, y + .14 + .16 * (i % 2), .0)], .08, PAPER()) for i in range(9)]
                continue
            while x < E - .12:
                w, h = .09 + .09 * q.random(), .48 + .2 * q.random()
                k = int(q.integers(0, 7))
                if k == 6:
                    x += .16
                    continue
                c = ((.20, .05, .04), (.06, .10, .17), (.08, .15, .07), (.27, .18, .08), (.15, .09, .05), (.28, .22, .14))[k]
                ob.append(box('bu', (x + w / 2, y + .04 + h / 2, -.30 + .04 * q.normal()), (w, h, .5), tri('buch%d' % k, c, .6, 1.3, rough=.7), .012, (0, 0, .12 if q.random() < .08 else 0)))
                x += w + .008
    if not zwei:
        ob += [tube('le', [(1.9 + d, 0, 1.0), (1.9 + d, 5.2, .15)], .06, alt(1, .9)) for d in (-.32, .32)] + [tube('sp', [(1.58, .5 + i * .6, 1.0 - .85 * (.5 + i * .6) / 5.2), (2.22, .5 + i * .6, 1.0 - .85 * (.5 + i * .6) / 5.2)], .045, alt(1, .9)) for i in range(8)]
    show(ob)


@modell
def buecherwand():
    """Hohe Bücherwand, drei Felder breit, mit Leiter, Büsten und Schriftrollen"""
    _buecherwand(77, 0)


@modell
def buecherschrank():
    """Zweite Bücherwand: unten Schranktüren, andere Bücher, Schriftrollen links"""
    _buecherwand(31, 1)


@modell
def lesetisch():
    """Langer Lesetisch, zwei Felder breit, mit aufgeschlagenen Folianten, Lampe und Lupe"""
    m, g, ob = alt(0, .6), BRASS(), []
    ob += [box('pl', (0, 1.48, 0), (4.7, .14, 1.9), m, .04)] + [an(lathe('be', [(.001, 0), (.14, 0), (.09, .2), (.16, .5), (.08, .9), (.14, 1.42), (.001, 1.42)], alt(1, .6), 10), (x, 0, z)) for x in (-2.05, 2.05) for z in (-.7, .7)] + [box('st', (0, .3, 0), (4.0, .1, .14), m, .02)]
    for x, a, k in ((-1.3, .12, 1.0), (1.2, -.15, .85)):
        o = [box('bu', (0, .04, 0), (1.35, .08, .95), leather('fol', (.20, .08, .04)), .02)]
        for s in (-1, 1):
            o += [box('se', (s * .32, .11, 0), (.62, .08, .86), PAPER(), .02, (0, 0, s * .10))] + [box('zl', (s * .32, .165 + .0 * i, -.3 + i * .1), (.46, .006, .022), INK(), 0, (0, 0, s * .10)) for i in range(7)]
        o.append(box('in', (-.5, .16, -.28), (.14, .008, .14), tri('ini', (.42, .05, .05)), 0, (0, 0, -.1)))
        ob.append(group(o, (x, 1.55, .1), (0, a, 0), k))
    ob += [an(lathe('lp', [(.001, 0), (.24, 0), (.06, .08), (.05, .55), (.001, .55)], g, 14), (0, 1.55, -.4)), an(lathe('ls', [(.34, .55), (.14, .9), (.12, .9), (.32, .55)], tri('lampe', (.08, .25, .13), rough=.2), 16), (0, 1.55, -.4))] + flame((0, 2.12, -.4), .25, .08, 1, 1)
    ob += [box('bs', (-2.0 + .03 * i, 1.60 + i * .12, -.55), (.6, .11, .45), tri('bu%d' % i, CLR[i % 3], .5, 1, rough=.7), .01, (0, .25 * i, 0)) for i in range(4)] + [ring('lu', .15, .02, g, (.25, 1.58, .45), .5, 1), tube('lg', [(.38, 1.58, .55), (.62, 1.58, .72)], .025, alt(0, .5)), tube('fe', [(2.05, 1.72, -.4), (2.25, 2.15, -.55)], .018, PAPER()), an(lathe('ti', [(.001, 0), (.10, 0), (.12, .10), (.05, .16), (.001, .16)], tri('tinte', (.02, .03, .07), rough=.06)), (2.05, 1.55, -.4))]
    show(ob)


@modell
def ritterstatue():
    """Steinerner Ritter auf Sockel, Hände auf dem Schwert"""
    s, ob = stein('platte', 1.15), []
    ob += [box('so', (0, .5, 0), (1.5, 1.0, 1.4), stein('bruch', .9), .05), box('sp', (0, 1.05, 0), (1.7, .14, 1.6), s, .03), box('ta', (0, .55, .72), (.8, .4, .04), BRASS(), .02)]
    ob += [box('fs', (q * .2, 1.2, .1), (.24, .16, .5), s, .05) for q in (-1, 1)] + [tube('be', [(q * .2, 1.2, 0), (q * .21, 2.0, .02), (q * .2, 2.65, 0)], .15, s) for q in (-1, 1)] + [N.egg((q * .21, 1.98, .08), (.16, .16, .14), s) for q in (-1, 1)]
    ob += [an(lathe('rk', [(.44, 2.25), (.34, 2.75), (.30, 2.95), (.40, 3.35), (.42, 3.65), (.20, 3.82), (.001, 3.84)], s, 14), (0, 0, 0))] + [N.egg((q * .46, 3.60, 0), (.22, .20, .22), s) for q in (-1, 1)] + [tube('ar', [(q * .50, 3.5, 0), (q * .52, 3.0, .15), (q * .06, 2.85, .48)], .11, s) for q in (-1, 1)]
    ob += [an(lathe('he', [(.19, 3.80), (.25, 3.90), (.26, 4.20), (.18, 4.42), (.001, 4.48)], s, 12), (0, 0, 0)), box('vi', (0, 4.14, .22), (.34, .05, .10), ruß(), 0), box('kl', (0, 2.0, .50), (.16, 1.65, .06), s, .01), box('pa', (0, 2.78, .50), (.62, .10, .10), s, .02), N.egg((0, 3.05, .50), (.09, .09, .09), s)]
    ob += [grid('um', lambda u, v: ((u - .5) * (.95 + .35 * v), 3.62 - v * 2.4, -.28 - .18 * v + .05 * math.sin(u * 20)), 20, 6, s)]
    show(ob)


@modell
def gobelin_burg():
    """Zweiter Wandteppich: Burg auf dem Hügel, davor ein Hirsch unter der Eiche"""
    w = lambda n, c: tri(n, c, .8, 1.2, scale=14, rough=1)
    t, f, g, ob = w('gobhimmel', (.30, .33, .30)), cl(1), w('gobgold', (.52, .37, .12)), []
    P = lambda pts, m, x=0, y=0, k=1.0, z=.08: an(prism('p', [(a * k, b * k) for a, b in pts], .025, m, 0), (x, y, z))
    st, hi, hu, ei, da = w('gobstein', (.48, .44, .36)), w('gobhirsch', (.38, .19, .07)), w('gobhuegel', (.13, .17, .08)), w('gobeiche', (.10, .20, .07)), w('gobdach', (.30, .08, .06))
    ob += [box('st', (0, 4.55, .08), (5.9, .11, .11), alt(0, .5), .03), box('bo', (0, 3.0, .035), (5.5, 2.9, .03), f, 0), box('gr', (0, 3.0, .055), (5.0, 2.4, .02), t, 0)] + [N.egg((x * 3.0, 4.55, .08), (.12, .12, .12), BRASS()) for x in (-1, 1)]
    ob += [P([(-2.5, 0), (2.5, 0), (2.5, .9), (1.2, 1.15), (.2, .7), (-1.0, .45), (-2.5, .6)], hu, 0, 1.8, 1, .068), N.egg((.1, 3.85, .068), (.20, .20, .01), g)]
    for x, h, b in ((.75, 1.0, .28), (1.25, .7, .55), (1.75, 1.15, .30), (2.1, .6, .25)):
        ob += [box('tu', (x, 2.8 + h / 2, .078), (b, h, .02), st, 0), P([(-b * .62, 0), (b * .62, 0), (0, .38)], da, x, 2.8 + h, 1, .085), box('fe', (x, 2.8 + h * .65, .095), (.06, .16, .01), ruß(), 0)]
    ob += [P([(-.10, 0), (.12, 0), (.06, 1.0), (-.06, 1.0)], hi, -1.75, 2.2, 1, .08)] + [N.egg((-1.75 + a, 3.35 + b, .085), (.42, .32, .012), ei) for a, b in ((0, .2), (-.35, -.05), (.38, -.02))]
    ob += [P([(-.55, 0), (-.45, 0), (-.40, .42), (.25, .40), (.30, 0), (.40, 0), (.42, .55), (.62, 1.0), (.88, .95), (.85, 1.1), (.60, 1.28), (.45, 1.15), (.30, .78), (-.50, .80), (-.62, .55)], hi, -.55, 1.98, 1.0, .09)]
    ob += [tube('gw', [(-.02 + a, 3.22, .1), (-.02 + a * 2.2, 3.5, .1), (-.02 + a * 2, 3.72, .1)], .025, g) for a in (-.09, .09)] + [tube('ge', [(-.02 + a * 2.2, 3.5, .1), (-.02 + a * 4, 3.62, .1)], .02, g) for a in (-.09, .09)]
    ob += [box('fr', (-2.6 + i * .2, 1.42, .05), (.05, .28, .03), g, 0) for i in range(27)]
    show(ob)


# ---------------------------------------------------------------- Roffelheim: gewachsenes Holz, Felle, Pilze
def rinde(k=1.0):
    return tri('rinde', (.17 * k, .105 * k, .06 * k), .5, 1.5, scale=7, rough=1, bump=.8)


def reif(y, r, d, m, x=0, z=0):
    """Waagerechter Ring, etwa ein Seil um einen Pfosten"""
    return tube('rf', [(x + r * math.cos(i * math.pi / 5), y, z + r * math.sin(i * math.pi / 5)) for i in range(11)], d, m)


def kern():
    return tri('kernholz', (.46, .30, .15), .75, 1.2, scale=4, rough=.8)


def pelz(c=(.34, .17, .07), n='pelz'):
    return tri(n + str(int(c[0] * 100)), c, .6, 1.4, scale=10, rough=1, bump=.7)


def moos():
    return tri('moos', (.13, .20, .05), .6, 1.4, scale=10, rough=1, bump=.6)


def pilz(p, k=1.0, c=(.46, .10, .05), n='pilzhut'):
    hut = tri(n + str(int(c[0] * 100)), c, .8, 1.2, rough=.4)
    st = tri('pilzstiel', (.58, .50, .38), .85, 1.1)
    x, y, z = p
    return [an(lathe('ps', [(.001, 0), (.07 * k, 0), (.05 * k, .22 * k), (.001, .22 * k)], st, 8), p), an(lathe('ph', [(.001, .18 * k), (.17 * k, .18 * k), (.15 * k, .28 * k), (.07 * k, .36 * k), (.001, .38 * k)], hut, 12), p)]


def scheibe(r, h, y, seed=1, n=18):
    """Baumscheibe: unrunder Rand aus Rinde, helles Kernholz mit Jahresringen"""
    q = rnd(seed); f = [1 + .07 * q.normal() for _ in range(n)]
    P = lambda k: [(r * k * f[i] * math.cos(i * 2 * math.pi / n), r * k * f[i] * math.sin(i * 2 * math.pi / n)) for i in range(n)]
    o = []
    for pts, m, d, yy in ((P(1), rinde(), h, y), (P(.93), kern(), h + .02, y + .01)):
        b = prism('sch', pts, d, m, .02); b.rotation_euler = (math.pi / 2, 0, 0)
        o.append(an(turned(b), (0, yy, 0)))
    return o


def wurzel(p0, p1, r=.12, seed=1, m=None):
    """Krumme Wurzel von p0 nach p1, unten dünner"""
    q = rnd(seed); a = []
    for i in range(6):
        t = i / 5; s = math.sin(t * math.pi) * .18
        a.append(tuple(p0[j] + (p1[j] - p0[j]) * t + s * q.normal() * (.3 if j == 1 else 1) for j in range(3)))
    return [tube('wz', a, r, m or rinde())]


def pfote(p, k=1.0, m=None, a=0, flach=False):
    """Pfotenabdruck, senkrecht vor einer Wand"""
    m = m or tri('pfote', (.10, .05, .03), rough=1)
    o = [(0, 0, .15, .12)] + [(x, y, .055, .075) for x, y in ((-.17, .12), (-.06, .22), (.06, .22), (.17, .12))]
    ca, sa = math.cos(a), math.sin(a)
    return [N.egg((p[0] + k * (x * ca - y * sa), p[1] + k * (x * sa + y * ca), p[2]), (w * k, h * k, .012), m) for x, y, w, h in o]


@modell
def nestbett():
    """Schlafnest des Fellvolks: geflochtener Wurzelring, Moos und viele Felle, zwei Felder lang"""
    q, ob = rnd(5), []
    for j, (r, y) in enumerate(((1.0, .25), (1.05, .5), (1.04, .75), (1.0, .98))):
        n = 20
        ob.append(tube('rg', [(r * 1.0 * math.cos(i * 2 * math.pi / n) * (1 + .03 * q.normal()), y + .05 * math.sin(i * 2.4 + j * 2), r * 1.95 * math.sin(i * 2 * math.pi / n)) for i in range(n + 1)], .13, rinde(1 + .2 * (j % 2))))
    for i in range(16):
        a = i * math.pi / 8
        ob.append(tube('sp', [(1.10 * math.cos(a), 0, 2.12 * math.sin(a)), (1.0 * math.cos(a), .6, 1.96 * math.sin(a)), (1.06 * math.cos(a + .1), 1.15 + .15 * q.random(), 2.06 * math.sin(a + .1))], .06, rinde(.8)))
    ob += [N.egg((0, .55, 0), (.95, .42, 1.85), moos()), N.egg((0, .78, .35), (.90, .34, 1.45), cl(1)), N.egg((.1, .92, .9), (.72, .22, .8), pelz((.30, .15, .06))), N.egg((-.1, 1.0, -1.2), (.62, .24, .38), linen())]
    show(ob)


@modell
def haengematte():
    """Hängematte für Gäste zwischen zwei Astgabeln"""
    ob = []
    for s in (-1, 1):
        ob += [tube('as', [(0, 0, s * 2.2), (.04, 1.2, s * 2.15), (0, 2.1, s * 2.2)], .11, rinde()), tube('a2', [(0, 1.9, s * 2.2), (.25, 2.35, s * 2.25)], .06, rinde()), tube('a3', [(-.55, 0, s * 2.35), (0, 1.1, s * 2.17)], .07, rinde()), tube('a4', [(.55, 0, s * 2.35), (0, 1.1, s * 2.17)], .07, rinde())]
        ob += [tube('se', [(0, 1.9, s * 2.2), (x, 1.35, s * 1.6)], .02, linen()) for x in (-.6, -.2, .2, .6)]
    ob += [grid('tu', lambda u, v: ((u - .5) * 1.7, .78 + 1.4 * (u - .5) ** 2 + .62 * (2 * v - 1) ** 2, (v - .5) * 3.25), 12, 16, cl(1)), pil((0, 1.12, -1.15), (1.0, .28, .55), linen(), 4), N.egg((0, 1.0, .5), (.6, .14, .8), pelz((.34, .30, .24)))]
    show(ob)


@modell
def wurzelthron():
    """Thron der Häuptlingin, aus lebenden Wurzeln gewachsen, mit Geweih, Moos und Fellen"""
    q, ob = rnd(8), []
    ob += [an(o, (0, 0, .2)) for o in scheibe(1.9, .32, .16, 3, 22)]
    for i in range(7):
        x = -.9 + i * .3
        ob += wurzel((x * 1.5, .2, -.75), (x * (1.15 + .1 * abs(i - 3)), 3.3 + .9 * math.cos(x * 1.5) + .2 * q.random(), -.62), .14, 20 + i)
    ob += [box('sz', (0, 1.25, .05), (1.45, .25, 1.25), kern(), .08), N.egg((0, 1.42, .12), (.72, .16, .62), pelz((.42, .17, .06)))]
    for s in (-1, 1):
        ob += wurzel((s * .95, .2, .75), (s * .82, 2.0, .65), .13, 40 + s) + [tube('al', [(s * .82, 2.0, .7), (s * .88, 2.05, .2), (s * .8, 2.3, -.55)], .12, rinde(1.2)), N.egg((s * .82, 2.05, .78), (.15, .14, .15), tri('bernstein', (.55, .26, .04), rough=.15))]
        g = [(s * .25, 4.25, -.55), (s * .75, 4.7, -.45), (s * 1.05, 5.3, -.35)]
        ob += [tube('gw', g, .075, tri('geweih', (.50, .42, .28), rough=.6))] + [tube('gz', [(s * a, b, -.48), (s * (a + c), b + .5, -.3)], .05, tri('geweih', (.50, .42, .28), rough=.6)) for a, b, c in ((.5, 4.48, .05), (.8, 4.8, .35), (.95, 5.1, -.15))]
    ob += [grid('fe', lambda u, v: ((u - .5) * (1.15 + .15 * math.sin(v * 9)), 3.5 - v * 2.1, -.50 + .06 * math.sin(u * 9) + .25 * v * v), 12, 12, pelz((.42, .17, .06)))]
    ob += [N.egg((x, y, z), (.28, .09, .2), moos()) for x, y, z in ((-1.3, .36, .7), (1.25, .36, .3), (-.9, 3.4, -.55), (.95, 3.1, -.55))] + pilz((-1.45, .36, .2), 1.3) + pilz((-1.2, .36, -.05), .9) + pilz((1.4, .36, .85), 1.1)
    show(ob)


@modell
def baumtisch():
    """Tisch aus einer großen Baumscheibe auf Wurzelbeinen, ein Feld"""
    ob = scheibe(1.15, .16, 1.42, 7, 20)
    for i in range(5):
        a = i * 2 * math.pi / 5 + .3
        ob += wurzel((.35 * math.cos(a), 1.36, .35 * math.sin(a)), (.95 * math.cos(a), 0, .95 * math.sin(a)), .10, 60 + i)
    ob += humpen((.62, 1.5, .42)) + humpen((.72, 1.5, .05), .11, 2) + laib((.1, 1.62, -.5), .2, 1) + [an(lathe('sl', [(.001, 0), (.2, 0), (.33, .16), (.28, .16), (.001, .06)], kern(), 14), (-.5, 1.5, .15))] + [N.egg((-.5 + .12 * math.cos(i * 2.1), 1.66, .15 + .12 * math.sin(i * 2.1)), (.07, .06, .07), tri('beere', (.10, .07, .25), rough=.3)) for i in range(5)]
    show(ob)


@modell
def kratzbaum():
    """Kratzbaum der Katzenleute: umwickelter Stamm, zwei Podeste, eine Federkugel"""
    s, ob = tri('seil', (.48, .36, .19), .7, 1.3, scale=12, rough=1), []
    ob += scheibe(.85, .18, .09, 4) + [tube('st', [(0, .1, 0), (.05, 1.6, 0), (0, 3.4, 0)], .20, rinde())]
    ob += [reif(.35 + i * .095, .23, .055, s, .03) for i in range(17)]
    ob += [an(o, (.35, 0, .05)) for o in scheibe(.62, .12, 2.15, 9, 14)] + [an(o, (-.15, 0, 0)) for o in scheibe(.58, .12, 3.42, 11, 14)] + [N.egg((-.15, 3.54, 0), (.5, .09, .5), cl(1)), N.egg((.38, 2.26, .05), (.46, .08, .46), pelz((.34, .30, .24)))]
    ob += [tube('sn', [(.75, 2.1, .3), (.78, 1.35, .32)], .015, linen()), N.egg((.78, 1.27, .32), (.10, .10, .10), cl(1))] + [tube('fd', [(.78, 1.2, .32), (.78 + a, .95, .34)], .025, tri('feder%d' % i, c)) for i, (a, c) in enumerate(((-.1, (.10, .22, .28)), (.02, (.45, .12, .05)), (.12, (.50, .44, .32))))]
    show(ob)


@modell
def spurentafel():
    """Aufgespannte Haut mit gemalten Spuren und Wegen, das Archiv des Fährtenlesers, zwei Felder breit"""
    h, t, r, ob = tri('haut', (.72, .56, .36), .8, 1.15, scale=3, rough=.9), tri('tintebraun', (.13, .06, .03), rough=1), tri('ocker', (.45, .12, .04), rough=1), []
    ob += wurzel((-2.3, 4.5, .1), (2.3, 4.55, .1), .09, 3) + wurzel((-2.2, 1.7, .1), (2.2, 1.65, .1), .07, 4)
    ob += [prism('hau', [(-1.9, -1.15), (-2.1, -.3), (-1.75, .2), (-2.05, 1.2), (-.9, 1.05), (0, 1.25), (1.0, 1.05), (2.05, 1.2), (1.8, .1), (2.1, -.4), (1.85, -1.2), (.6, -1.0), (-.6, -1.15)], .03, h, 0)]
    ob[-1].location = (0, 3.1, .08)
    ob += [tube('sn', [(x, 4.25, .09), (x * 1.03, 4.5, .1)], .02, linen()) for x in (-1.9, -1, 0, 1, 1.9)] + [tube('s2', [(x, 1.98, .09), (x * 1.05, 1.68, .1)], .02, linen()) for x in (-1.7, -.6, .6, 1.7)]
    for i in range(6):
        ob += pfote((-1.6 + i * .42, 2.55 + .18 * (i % 2) + .12 * i, .105), .62, t, -1.0)
    ob += [tube('we', [(-1.7, 2.4, .10), (-.6, 2.5, .10), (.3, 3.0, .10), (1.5, 3.1, .10), (1.75, 3.9, .10)], .018, r)] + [tube('kr', [(1.4 + a, 2.45 - b, .105), (1.4 - a, 2.45 + b, .105)], .025, r) for a, b in ((.13, .13), (.13, -.13))]
    for x, y in ((-1.5, 3.75), (-1.2, 3.85), (-1.35, 3.6), (.9, 3.75), (1.15, 3.65)):
        ob += [prism('ba', [(-.10, 0), (.10, 0), (0, .28)], .015, t, 0)]; ob[-1].location = (x, y, .105)
    ob += [box('hu', (.4 + .3 * (i % 2), 3.55 + .18 * i, .105), (.06, .14, .012), t, 0) for i in range(3)]
    show(ob)


@modell
def gerbrahmen():
    """Gespanntes Fell im Astrahmen, daneben Schaber und Fettopf"""
    ob = wurzel((-.95, 0, -.25), (-.85, 3.2, -.45), .09, 2) + wurzel((.95, 0, -.25), (.85, 3.2, -.45), .09, 3) + wurzel((-1.0, 3.0, -.42), (1.0, 3.05, -.42), .08, 4) + wurzel((-1.0, .5, -.28), (1.0, .5, -.28), .08, 5) + [tube('sb', [(0, 2.9, -.45), (0, 0, -1.0)], .07, rinde())]
    p = [(-.35, 1.25), (0, 1.05), (.35, 1.25), (.55, .75), (.72, .95), (.60, .2), (.68, -.75), (.35, -.55), (0, -1.05), (-.35, -.55), (-.68, -.75), (-.60, .2), (-.72, .95), (-.55, .75)]
    f = prism('fe', p, .05, cl(1), .01); f.location = (0, 1.8, -.34); ob.append(f)
    ob += [tube('sn', [(x, 1.8 + y, -.33), (x * 1.3, 1.8 + y * 1.08, -.36)], .014, linen()) for x, y in ((.72, .95), (-.72, .95), (.68, -.75), (-.68, -.75), (.60, .2), (-.60, .2))]
    ob += [an(lathe('tf', [(.001, 0), (.2, 0), (.25, .2), (.2, .3), (.001, .22)], N.clay(), 12), (.45, 0, .35)), tube('sg', [(-.6, .05, .4), (-.15, .06, .5)], .04, kern()), box('sk', (-.05, .06, .52), (.22, .04, .16), iron(), .01, (0, -.2, 0))]
    show(ob)


@modell
def gewichtswebstuhl():
    """Aufrechter Webstuhl mit Tongewichten, daran ein halbfertiger Umhang aus Wolfshaar, zwei Felder breit"""
    w, ob = tri('wolfshaar', (.30, .29, .29), .7, 1.3, scale=12, rough=1), []
    for s in (-1, 1):
        ob += wurzel((s * 1.95, 0, .25), (s * 1.8, 4.0, -.55), .12, 8 + s) + [tube('ga', [(s * 1.8, 3.9, -.55), (s * 1.95, 4.3, -.3)], .07, rinde()), tube('st', [(s * 1.85, 2.9, -.35), (s * 1.9, 0, -.85)], .07, rinde())]
    ob += [tube('ba', [(-2.1, 3.95, -.45), (2.1, 3.95, -.45)], .12, kern()), tube('tr', [(-2.0, 1.25, .1), (2.0, 1.25, .1)], .07, kern())]
    for i in range(30):
        x = -1.5 + i * 3.0 / 29
        ob.append(tube('fa', [(x, 3.85, -.38), (x, .55, .02)], .012, linen()))
    for i in range(10):
        x = -1.45 + i * 2.9 / 9
        ob.append(an(lathe('gt', [(.001, 0), (.10, .02), (.12, .14), (.05, .28), (.001, .28)], N.clay(), 8), (x, .32, .02)))
    B = ((w, 1.0), (cl(1), .30), (w, .25), (cl(2), .18), (w, .20)); y = 3.85
    for m, h in B:
        z = -.37 + (3.85 - y + h / 2) * .12
        ob.append(box('tu', (0, y - h / 2, z), (3.05, h, .05), m, 0, (-.12, 0, 0))); y -= h
    ob += [box('sf', (.5, 1.78, -.02), (1.1, .07, .05), kern(), .02, (0, 0, .1)), tube('kn', [(.9, 1.8, .02), (1.35, 1.35, .15), (1.45, .1, .5)], .015, cl(1)), N.egg((1.5, .12, .55), (.15, .14, .15), cl(1))]
    show(ob)


@modell
def wollkoerbe():
    """Drei Körbe voller Wollknäuel, eines ist davongerollt"""
    F = [(.42, .10, .07), (.10, .20, .34), (.50, .36, .12), (.16, .28, .13), (.34, .33, .33), (.52, .46, .36)]
    K = lambda p, r, i: [N.egg(p, (r, r * .95, r), tri('wolle%d' % (i % 6), F[i % 6], .75, 1.25, scale=14, rough=1, bump=.7))] + [ring('fa', r * .99, .012, tri('wolle%d' % (i % 6), F[i % 6], .75, 1.25, scale=14, rough=1, bump=.7), p, a, a * 2) for a in (.4, 1.2)]
    ob = []
    for j, (x, z, r) in enumerate(((-.45, -.3, .5), (.55, -.25, .42), (.05, .45, .36))):
        ob += korb((x, 0, z), r, .55)
        for i in range(5):
            ob += K((x + r * .5 * math.cos(i * 1.4 + j), .55 + .07 * (i % 2), z + r * .5 * math.sin(i * 1.4 + j)), .18, i + j)
    ob += K((.95, .14, .75), .14, 0) + [tube('fd', [(.25, .6, .5), (.5, .05, .8), (.7, .03, .55), (.9, .04, .75)], .014, tri('wolle0', F[0], .75, 1.25, scale=14, rough=1, bump=.7))]
    show(ob)


@modell
def faerbeplatz():
    """Kessel mit blauer Farbe über der Glut, darüber trocknen bunte Strähnen"""
    ob = glut((0, .08, 0), .45, 10) + [an(lathe('ke', [(.001, .3), (.45, .32), (.62, .6), (.58, 1.0), (.64, 1.06), (.52, 1.04), (.50, .9), (.001, .88)], iron(), 18), (0, 0, 0)), an(lathe('fa', [(.001, .95), (.52, .95)], tri('indigo', (.03, .07, .22), rough=.1), 18), (0, 0, 0))] + [tube('fu', [(.5 * math.cos(a), 0, .5 * math.sin(a)), (.45 * math.cos(a), .4, .45 * math.sin(a))], .05, iron()) for a in (.5, 2.6, 4.7)]
    ob += wurzel((-1.0, 0, -.7), (-.95, 3.1, -.7), .09, 1) + wurzel((1.0, 0, -.7), (.95, 3.1, -.7), .09, 2) + [tube('qu', [(-1.1, 2.95, -.7), (1.1, 2.95, -.7)], .05, rinde())]
    for i, c in enumerate(((.42, .10, .07), (.50, .36, .12), (.06, .14, .32), (.16, .28, .13), (.34, .12, .28))):
        x = -.8 + i * .4; m = tri('straehne%d' % i, c, .7, 1.3, scale=14, rough=1, bump=.6)
        ob += [tube('sr', [(x + d, 2.98, -.66), (x + d * 1.4, 2.3, -.62), (x + d * .6, 1.75 - .1 * (i % 2), -.62)], .05, m) for d in (-.07, 0, .07)]
    ob += [tube('ru', [(.2, .8, .1), (.55, 1.75, .35)], .035, kern())] + korb((.85, 0, .45), .26, .3) + [N.egg((.85, .3, .45), (.2, .08, .2), tri('waid', (.12, .22, .16), scale=12))]
    show(ob)


@modell
def pilzstaemme():
    """Pilzzucht: drei aufgestapelte Stämme voller Austernseitlinge und Rotkappen"""
    q, ob = rnd(12), []
    for x, y, r in ((-.5, .38, .38), (.5, .36, .36), (0, .98, .34)):
        ob += [tube('st', [(x, y, -.95), (x + .02, y + .01, 0), (x, y, .95)], r, rinde(1.1)), an(turned(lathe('sf', [(.001, 0), (r * .92, 0), (r * .92, .03), (.001, .03)], kern(), 14)), (x, y, .96))]
        for i in range(6):
            a = .5 + q.random() * 2.1; z = -.8 + i * .32
            p = (x + r * math.cos(a), y + r * math.sin(a) * .95, z)
            ob += pilz(p, .75 + .5 * q.random(), ((.46, .10, .05), (.50, .40, .26), (.34, .20, .09))[i % 3])
    ob += [N.egg((-.05, 1.3, -.5), (.25, .07, .3), moos()), N.egg((-.8, .65, .2), (.14, .08, .3), moos())] + korb((1.0, 0, .6), .25, .28) + pilz((1.0, .2, .6), 1, (.50, .40, .26)) + pilz((1.12, .2, .5), .8, (.50, .40, .26))
    show(ob)


@modell
def ruebenkiste():
    """Krumme Astkiste voller Rüben mit Grün, zwei sind herausgefallen"""
    ob = [box('bo', (0, .12, 0), (1.9, .1, 1.3), kern(), .02)]
    for j in range(4):
        y = .2 + j * .2
        ob += [tube('la', [(-1.0, y, z), (0, y + .03, z * 1.03), (1.0, y, z)], .08, rinde(1 + .2 * (j % 2))) for z in (-.68, .68)] + [tube('sa', [(x, y + .08, -.72), (x, y + .08, .72)], .08, rinde()) for x in (-.95, .95)]
    R = lambda p, a, k: [group([an(lathe('ru', [(.001, -.30), (.03, -.18), (.17, 0), (.15, .12), (.001, .17)], tri('ruebe%d' % k, ((.40, .10, .20), (.52, .40, .16))[k], rough=.6), 12), (0, 0, 0))] + [tube('bl', [(0, .15, 0), (.10 * math.cos(b), .4, .10 * math.sin(b)), (.24 * math.cos(b), .5, .24 * math.sin(b))], .03, tri('kraut', (.14, .27, .07), rough=.8)) for b in (0, 2, 4)], p, (a, a * 2, .8 * a), 1)]
    for i in range(14):
        ob += R((-.72 + (i % 5) * .36, .85 + .12 * (i // 5), -.4 + (i // 5) * .38), -.5 + (i * .37) % 1.1, i % 2)
    ob += R((1.2, .14, .75), 1.5, 0) + R((.75, .14, 1.0), 1.4, 1)
    show(ob)


@modell
def ritterecke():
    """Tikos Übungsplatz: Strohritter mit Topf auf dem Kopf, Holzschwert und bemaltem Deckelschild"""
    st, m, ob = tri('stroh', (.56, .42, .16), .6, 1.4, scale=12, rough=1, bump=.7), kern(), []
    ob += [tube('pf', [(0, 0, 0), (0, 2.5, 0)], .09, rinde()), tube('ar', [(-.85, 1.75, 0), (.85, 1.8, 0)], .07, rinde()), N.egg((0, 1.45, .02), (.36, .55, .28), st), N.egg((0, 2.25, 0), (.24, .27, .24), st)] + [reif(y, .33, .035, linen(), 0, .02) for y in (1.2, 1.65)]
    ob += [an(lathe('to', [(.28, 0), (.31, .02), (.31, .36), (.001, .38)], iron(), 16), (0, 2.32, 0)), tube('gr', [(.3, 2.5, 0), (.5, 2.52, 0), (.62, 2.5, 0)], .035, iron())] + [N.egg((x, 2.2, .22), (.035, .04, .02), ruß()) for x in (-.09, .09)] + [tube('mu', [(-.1, 2.08, .21), (0, 2.04, .23), (.1, 2.09, .21)], .015, ruß())]
    ob += [an(turned(lathe('sc', [(.001, .05), (.38, .05), (.42, 0), (.001, 0)], m, 18)), (-.62, 1.55, .12))] + pfote((-.62, 1.52, .19), 1.0, tri('rotfarbe', (.45, .05, .04)))
    ob += [group([box('ho', (0, .95, 0), (.15, 1.3, .05), m, .02), box('hp', (0, .28, 0), (.5, .10, .09), m, .02), tube('hg', [(0, .25, 0), (0, -.05, 0)], .05, leather('hg', (.20, .09, .04)))], (.95, 1.62, .1), (math.pi * .94, 0, .22), 1)]
    ob += [N.egg((-.5 + .25 * i, .03, .6 + .15 * (i % 2)), (.12, .02, .04), st) for i in range(4)] + [box('kr', (0, .0, 0), (.9, .12, .14), rinde(), .02), box('k2', (0, .0, 0), (.14, .12, .9), rinde(), .02)]
    show(ob)


@modell
def schnitzstamm():
    """Halb fertiger Wolf, der aus einem Stamm herausgeschnitzt wird, mit Beitel, Klöpfel und Spänen"""
    k, q, ob = kern(), rnd(4), []
    ob += [tube('st', [(0, 0, 0), (0, .55, 0), (0, 1.1, 0)], .58, rinde())] + [an(o, (0, 0, 0)) for o in scheibe(.6, .08, 1.1, 5, 16)]
    ob += [N.egg((0, 1.75, -.05), (.42, .68, .40), k), N.egg((0, 2.55, .12), (.30, .30, .30), k), N.egg((0, 2.45, .42), (.14, .12, .24), k), N.egg((0, 2.50, .64), (.05, .045, .04), ruß())] + [an(lathe('oh', [(.11, 0), (.07, .2), (.001, .36)], k, 6), (x * .17, 2.75, .02)) for x in (-1, 1)] + [tube('be', [(x * .2, 2.0, .25), (x * .22, 1.18, .36)], .11, k) for x in (-1, 1)] + [N.egg((x * .12, 2.62, .37), (.035, .03, .02), ruß()) for x in (-1, 1)]
    ob += [tube('sw', [(-.35, 1.25, -.3), (-.6, 1.35, -.1), (-.62, 1.6, .05)], .1, k)]
    ob += [tube('bt', [(.28, 2.15, .30), (.55, 2.4, .5)], .03, iron()), tube('bg', [(.55, 2.4, .5), (.75, 2.58, .65)], .055, alt(1, .8)), tube('kl', [(.75, .12, .6), (1.05, .12, .35)], .04, alt(1, .8)), N.egg((.72, .13, .63), (.14, .13, .17), alt(1, .6))]
    for i in range(22):
        a, r = q.random() * 6.28, .65 + .4 * q.random()
        ob.append(ring('sp', .05 + .03 * q.random(), .014, k, (r * math.cos(a), .03, r * math.sin(a)), q.random(), 0))
    show(ob)


@modell
def regal_tiere():
    """Gewachsenes Regal mit geschnitzten Tieren, Löffeln und Schalen"""
    k, ob = kern(), []
    for s in (-1, 1):
        ob += wurzel((s * 1.05, 0, -.75), (s * 1.0, 3.9, -.85), .10, 30 + s)
    Y = (.45, 1.35, 2.25, 3.15)
    ob += [box('b', (0, y, -.78), (2.2, .09, .7), k, .03) for y in Y] + wurzel((-1.05, 3.85, -.8), (1.05, 3.9, -.8), .09, 34)
    def tier(x, y, a, kk):
        K = 1.25; h = tri('tierholz%d' % (kk % 3), ((.46, .30, .15), (.26, .14, .07), (.56, .44, .28))[kk % 3], rough=.7)
        o = [N.egg((0, .26, 0), (.20, .11, .10), h), N.egg((.20, .40, 0), (.10, .09, .08), h), N.egg((.30, .38, 0), (.07, .04, .04), h)] + [tube('b', [(u, .24, v), (u, 0, v)], .03, h) for u in (-.12, .12) for v in (-.05, .05)]
        o += [an(lathe('oh', [(.035, 0), (.001, .12 if kk % 4 else .2)], h, 5), (.17, .46, v)) for v in (-.045, .045)]
        o += [tube('s', [(-.18, .3, 0), (-.30, .36 + .12 * (kk % 2), 0), (-.34, .5 + .1 * (kk % 3), 0)], .055 if kk % 2 else .025, h)]
        if kk == 3:
            o += [tube('g', [(.18, .46, v), (.12, .62, v * 3), (.2, .74, v * 4)], .016, h) for v in (-.045, .045)]
        return [group(o, (x, y, -.68), (0, a, 0), K)]
    for i, (x, y, a) in enumerate(((-.65, Y[1], .3), (.05, Y[1], -.4), (.72, Y[1], .2), (-.6, Y[2], 2.8), (.55, Y[2], .1), (-.1, Y[3], .5))):
        ob += tier(x, y + .045, a, i)
    ob += [an(lathe('sa', [(.001, 0), (.15, 0), (.30, .18), (.26, .18), (.001, .07)], k, 14), (x, Y[0] + .05 + d, -.7)) for x, d in ((-.6, 0), (-.6, .09), (-.6, .18), (.1, 0), (.1, .09))] + [an(lathe('be', [(.001, 0), (.13, 0), (.15, .36), (.12, .36), (.001, .1)], rinde(1.3), 12), (.1, Y[2] + .05, -.68))] + [tube('lo', [(.1, Y[2] + .2, -.68), (.1 + d, Y[2] + .62, -.66)], .025, k) for d in (-.1, 0, .1)] + [N.egg((.75, Y[0] + .14, -.68), (.22, .1, .2), alt(1, .7)), N.egg((.75, Y[3] + .15, -.7), (.16, .14, .1), k), N.egg((-.7, Y[3] + .18, -.7), (.12, .18, .1), rinde(1.4))]
    show(ob)


@modell
def wurzeltresen():
    """Tresen aus einem liegenden Stamm, drei Felder lang: Trinkhörner, Zapfhahn, Honigtopf und Pilzspieße"""
    k, ob = kern(), []
    ob += [tube('st', [(-3.5, .85, 0), (-1, .88, .03), (1.5, .84, -.02), (3.5, .87, 0)], .78, rinde()), box('pl', (0, 1.68 + .71, 0), (7.1, .14, 1.55), k, .06), box('ma', (0, 1.95, 0), (6.9, .75, 1.1), rinde(1.15), .1)] + [N.egg((x, .86, 0), (.05, .70, .70), k) for x in (-3.5, 3.5)]
    ob += [N.egg((x, y, .72), (.35, .16, .1), moos()) for x, y in ((-2.4, 1.2), (.4, 1.3), (2.6, 1.0))] + pilz((-1.5, 1.35, .68), 1.2) + pilz((-1.25, 1.2, .74), .9) + pilz((1.9, 1.3, .68), 1.1, (.50, .40, .26))
    Y = 2.46
    ob += fass((-2.6, Y + .48, -.15), .42, .95) + [o for i, x in enumerate((-1.6, -1.2)) for o in humpen((x, Y, .25), .12, i)]
    ob += [an(lathe('ht', [(.001, 0), (.2, 0), (.27, .2), (.2, .38), (.23, .42), (.001, .40)], N.clay(), 14), (-.4, Y, -.1)), N.egg((-.4, Y + .41, -.1), (.17, .03, .17), tri('honig', (.55, .28, .03), rough=.08)), tube('hl', [(-.4, Y + .4, -.1), (-.15, Y + .8, 0)], .03, k)]
    ob += [box('br', (.85, Y + .04, .1), (1.3, .07, .7), alt(1, .8), .02)]
    for i in range(3):
        z = -.12 + i * .22
        ob += [tube('sp', [(.3, Y + .16, z), (1.4, Y + .16, z)], .015, k)] + [N.egg((.45 + j * .2, Y + .16, z), (.08, .08, .08), tri(('pilzhut50', 'moehre0', 'gerupft')[(i + j) % 3], ((.50, .40, .26), (.55, .24, .05), (.50, .28, .14))[(i + j) % 3], rough=.5)) for j in range(5)]
    ob += [tube('ho', [(x, Y + .35, -.35), (x + .2, Y + .18, -.15), (x + .5, Y + .1, 0)], .10, tri('horn', (.42, .32, .18), rough=.35)) for x in (1.9, 2.3)] + [an(lathe('ke', [(.001, 0), (.10, 0), (.09, .3), (.001, .3)], tri('wachs', (.62, .55, .40), .9, 1.05, rough=.5), 10), (3.1, Y, 0))] + flame((3.1, Y + .34, 0), .22, .07, 3, 1)
    show(ob)


@modell
def feuergrube():
    """Große offene Feuerstelle der Halle, zwei mal zwei Felder: Steinring, Kessel am Dreibein, Bratspieß"""
    q, s, ob = rnd(6), stein('bruch', .9), []
    for i in range(16):
        a = i * math.pi / 8
        ob.append(box('st', (1.75 * math.cos(a), .26, 1.75 * math.sin(a)), (.62, .5 + .1 * q.random(), .52), s, .1, (0, -a + math.pi / 2 + .1 * q.normal(), 0)))
    ob += [an(lathe('as', [(.001, .1), (1.5, .08), (1.55, 0)], ruß(), 20), (0, 0, 0))] + glut((0, .12, 0), 1.1, 22) + [tube('sc', [(1.1 * math.cos(a), .15, 1.1 * math.sin(a)), (.1 * math.cos(a), .55, .1 * math.sin(a))], .11, rinde(.7)) for a in (.3, 1.5, 2.8, 4.0, 5.2)]
    ob += flame((0, .45, 0), 1.3, .45, 1, 2) + flame((.45, .3, .3), .8, .28, 2, 2) + flame((-.4, .3, -.25), .9, .3, 3, 2)
    for a in (.6, 2.7, 4.8):
        ob += wurzel((1.55 * math.cos(a), .3, 1.55 * math.sin(a)), (.05 * math.cos(a), 3.9, .05 * math.sin(a)), .08, int(a * 10))
    ob += [tube('kt', [(0, 3.8, 0), (0, 2.6, 0)], .03, iron()), an(lathe('ke', [(.001, 1.55), (.35, 1.58), (.52, 1.85), (.48, 2.2), (.54, 2.25), (.44, 2.24), (.001, 2.12)], iron(), 18), (0, 0, 0)), tube('bu', [(-.5, 2.2, 0), (-.3, 2.55, 0), (0, 2.65, 0), (.3, 2.55, 0), (.5, 2.2, 0)], .03, iron())]
    show(ob)


@modell
def ahnenpfahl():
    """Ahnenpfahl der vier Sippen: Fuchs, Wolf, Katze und Hund übereinander"""
    ob = [an(o, (0, 0, 0)) for o in scheibe(.8, .2, .1, 6, 16)] + [tube('pf', [(0, .1, -.05), (0, 2.5, -.05), (0, 5.0, -.05)], .40, rinde(1.3))]
    w, d = tri('weissfarbe', (.58, .54, .46), rough=.9), ruß()
    for j, (c, sch, oh) in enumerate((((.42, .17, .06), .34, .42), ((.30, .30, .32), .36, .36), ((.50, .36, .18), .16, .30), ((.24, .14, .08), .28, .0))):
        y, m = 4.45 - j * 1.08, tri('ahne%d' % j, c, .75, 1.2, scale=5, rough=.8)
        ob += [N.egg((0, y, .08), (.50, .46, .46), m), N.egg((0, y - .12, .48), (.19, .15, sch), m), N.egg((0, y - .17, .5), (.15, .09, sch * .95), w), N.egg((0, y - .05, .46 + sch), (.07, .055, .05), d)]
        ob += [N.egg((x * .2, y + .1, .47), (.085, .06, .04), w) for x in (-1, 1)] + [N.egg((x * .2, y + .1, .505), (.04, .045, .02), d) for x in (-1, 1)]
        ob += [an(lathe('oh', [(.16, 0), (.10, oh * .6), (.001, oh)], m, 6), (x * .32, y + .32, .0)) for x in (-1, 1)] if oh else [N.egg((x * .50, y + .05, .05), (.10, .32, .18), m) for x in (-1, 1)]
        ob += [tube('st', [(x * .28, y - .12, .48), (x * .46, y - .08 + .05 * k, .36)], .018, w) for x in (-1, 1) for k in (-1, 1)]
    show(ob)


@modell
def sippenbanner():
    """Banner des Fellvolks: Pfote auf gewebtem Stoff, an einem Ast mit Federn"""
    ob = wurzel((-.85, 4.4, .1), (.85, 4.45, .1), .07, 2) + [prism('tu', [(-.65, 0), (.65, 0), (.65, -2.0), (.3, -1.75), (0, -2.35), (-.3, -1.75), (-.65, -2.0)], .03, cl(1), 0)]
    ob[-1].location = (0, 4.38, .09)
    ob += pfote((0, 3.25, .12), 1.9, tri('goldfarbe', (.56, .42, .18), rough=.8)) + [box('bo', (0, 4.15, .11), (1.28, .07, .012), tri('goldfarbe', (.56, .42, .18), rough=.8), 0), box('b2', (0, 2.62, .11), (1.28, .05, .012), tri('goldfarbe', (.56, .42, .18), rough=.8), 0)]
    for s in (-1, 1):
        ob += [tube('sn', [(s * .8, 4.4, .12), (s * .82, 3.9, .14)], .012, linen()), N.egg((s * .82, 3.68, .14), (.06, .22, .015), tri('feder%d' % (s > 0), ((.10, .22, .28), (.45, .12, .05))[s > 0]))]
    show(ob)


@modell
def fellkissen():
    """Sitzkissen aus Fell auf einer kleinen Baumscheibe"""
    show(scheibe(.5, .5, .25, 8, 14) + [N.egg((0, .58, 0), (.46, .16, .46), cl(1)), N.egg((.02, .70, .02), (.07, .04, .07), linen())])


@modell
def buerstenbrett():
    """Bürsten und Kämme für Fell und Schweif, dazu Haarbänder und ein kleiner Spiegel"""
    k, ob = kern(), [box('br', (0, 3.0, .05), (2.0, .2, .1), kern(), .03)]
    bo = tri('borste', (.10, .07, .05), rough=1)
    for x, l, w in ((-.8, .5, .17), (-.42, .7, .13)):
        ob += [tube('gr', [(x, 2.95, .14), (x, 2.95 - l, .14)], .035, k), N.egg((x, 2.95 - l - .22, .13), (w, .28, .04), k)] + [tube('bo', [(x + a, 2.95 - l - .22 + b, .15), (x + a, 2.95 - l - .22 + b, .27)], .03, bo) for a in (-.06, .06) for b in (-.14, 0, .14)]
    ob += [box('ka', (.0, 2.55, .14), (.42, .12, .04), tri('horn', (.42, .32, .18), rough=.35), .01)] + [box('zi', (-.18 + i * .052, 2.38, .14), (.022, .26, .025), tri('horn', (.42, .32, .18), rough=.35), 0) for i in range(8)] + [tube('sk', [(0, 2.98, .12), (0, 2.6, .14)], .012, linen())]
    ob += [an(turned(lathe('sp', [(.001, .03), (.24, .03)], tri('spiegel', (.42, .48, .50), rough=.05), 18)), (.52, 2.45, .10)), ring('sr', .25, .04, rinde(1.3), (.52, 2.45, .13), math.pi / 2, 0), tube('sh', [(.52, 2.98, .12), (.52, 2.68, .12)], .015, linen())]
    ob += [tube('ba', [(.86, 2.98, .14), (.84 + .05 * i, 2.5, .15), (.9 - .05 * i, 2.1 + .1 * i, .14)], .025, tri('band%d' % i, c)) for i, c in enumerate(((.42, .08, .06), (.10, .22, .34), (.50, .36, .12)))]
    show(ob)


@modell
def haescherkaefig():
    """Zerbrochener Käfig der Häscher, von Ranken überwachsen: Mahnmal der Rotfellhalle"""
    e, ob = iron(), []
    ob += [box('bo', (0, .1, 0), (2.0, .14, 1.7), alt(0, .5), .03)]
    for i in range(7):
        x = -.9 + i * .3
        ob.append(tube('st', [(x, .15, -.75), (x, 2.0, -.75)], .035, e))
        if i in (0, 1, 6):
            ob.append(tube('sv', [(x, .15, .75), (x, 2.0, .75)], .035, e))
        elif i != 3:
            ob.append(tube('sb', [(x, .15, .75), (x + .05, .9, .8), (x + (.35 if i > 3 else -.3), 1.35, 1.05)], .035, e))
    ob += [tube('ss', [(x, .15, z), (x, 2.0, z)], .035, e) for x in (-.92, .92) for z in (-.4, 0, .4)] + [tube('ra', [(-.95, 2.0, z), (.95, 2.0, z)], .06, e) for z in (-.77, .77)] + [tube('rb', [(x, 2.0, -.77), (x, 2.0, .77)], .06, e) for x in (-.95, .95)]
    gr = tri('ranke', (.14, .25, .07), rough=.8)
    ob += [tube('rk', [(-1.0, 0, .8), (-.85, .8, .82), (-.95, 1.5, .7), (-.6, 2.1, .6), (.1, 2.1, .2), (.6, 2.08, -.5)], .035, gr)] + [N.egg((x, y, z), (.10, .03, .07), gr) for x, y, z in ((-.9, .5, .88), (-.8, 1.1, .85), (-.9, 1.6, .7), (-.5, 2.18, .6), (-.1, 2.18, .35), (.3, 2.17, .05), (.55, 2.15, -.35))]
    bl = tri('bluete', (.58, .50, .56), rough=.6)
    ob += [N.egg((x, y, z), (.06, .05, .06), bl) for x, y, z in ((-.7, 2.22, .7), (.1, 2.22, .25), (-.95, 1.25, .88), (.45, 2.2, -.2))] + [ring('sl', .11, .03, e, (.1, .22, .95), 0, 0), an(lathe('ke', [(.001, 0), (.08, 0), (.07, .25), (.001, .25)], tri('wachs', (.62, .55, .40), .9, 1.05, rough=.5), 10), (.35, .17, 0))] + flame((.35, .46, 0), .2, .07, 2, 1)
    show(ob)


@modell
def geweihleuchter():
    """Standleuchter aus Abwurfstangen mit fünf Kerzen"""
    g, ob = tri('geweih', (.50, .42, .28), .8, 1.15, rough=.6), []
    for i in range(3):
        a = i * 2.094
        ob.append(tube('fu', [(.7 * math.cos(a), 0, .7 * math.sin(a)), (.3 * math.cos(a), .25, .3 * math.sin(a)), (0, .7, 0)], .06, g))
    ob += [tube('st', [(0, .6, 0), (.06, 1.5, .03), (0, 2.4, 0)], .085, g)]
    for i in range(5):
        a = i * 1.2566; p = (.62 * math.cos(a), 2.75 + .12 * (i % 2), .62 * math.sin(a))
        ob += [tube('ar', [(0, 1.9 + .1 * i, 0), (.45 * math.cos(a), 2.25, .45 * math.sin(a)), p], .05, g), an(lathe('ke', [(.001, 0), (.07, 0), (.06, .26), (.001, .26)], tri('wachs', (.62, .55, .40), .9, 1.05, rough=.5), 8), p)] + flame((p[0], p[1] + .3, p[2]), .18, .06, i, 1)
    show(ob)


@modell
def wurzelsaeule():
    """Lebender Baumstamm als Pfeiler: Wurzeln im Boden, Äste unter dem Dach, eine Laterne"""
    q, ob = rnd(15), [tube('st', [(0, 0, 0), (.06, 1.8, .03), (-.03, 3.6, 0), (.02, 5.3, .02)], .42, rinde())]
    for i in range(7):
        a = i * .9
        ob += [tube('wz', [(.25 * math.cos(a), 1.1 + .4 * q.random(), .25 * math.sin(a)), (.5 * math.cos(a), .4, .5 * math.sin(a)), (1.0 * math.cos(a + .2), .05, 1.0 * math.sin(a + .2))], .15, rinde(1.15))]
    for i in range(5):
        a = i * 1.26 + .4
        ob += [tube('as', [(.1 * math.cos(a), 4.2 + .1 * i, .1 * math.sin(a)), (.6 * math.cos(a), 4.9, .6 * math.sin(a)), (1.15 * math.cos(a), 5.35, 1.15 * math.sin(a))], .12, rinde(1.1))]
    ob += [N.egg((.9 * math.cos(a), 5.2, .9 * math.sin(a)), (.32, .16, .28), moos()) for a in (.5, 2.9, 4.4)] + [N.egg((.35, .35, .45), (.3, .1, .22), moos())] + pilz((.38, 1.6, .18), 1.1) + pilz((.36, 1.35, .26), .8)
    ob += [tube('ha', [(-.1, 3.4, .35), (-.15, 3.5, .75)], .04, rinde())] + laterne((-.15, 2.75, .75), .8)
    show(ob)


# ---------------------------------------------------------------- Sandfeste: Lehm, Messing, Teppiche, Kacheln
BUNT = ((.46, .08, .05), (.06, .22, .30), (.56, .34, .06), (.08, .13, .30), (.30, .07, .18), (.12, .28, .16))


def lehm(k=1.0):
    return tri('sandlehm', (.52 * k, .36 * k, .21 * k), .8, 1.15, scale=3, rough=1, bump=.4)


def tuch(i, k=1.0):
    return tri('tuch%d' % (i % 6), tuple(c * k for c in BUNT[i % 6]), .8, 1.2, scale=12, rough=1, bump=.3)


def messing():
    return tri('messing', (.58, .38, .11), .8, 1.25, rough=.22)


def kachel(i=0):
    return tri('fliese%d' % i, ((.05, .24, .34), (.60, .56, .46), (.07, .12, .30), (.50, .30, .07))[i], .85, 1.15, rough=.2)


def krug(p, k=1.0, m=None, henkel=2):
    m = m or N.clay()
    o = [an(lathe('kg', [(.001, 0), (.16 * k, 0), (.34 * k, .35 * k), (.30 * k, .62 * k), (.13 * k, .82 * k), (.12 * k, .98 * k), (.17 * k, 1.05 * k), (.10 * k, 1.03 * k), (.001, .90 * k)], m, 14), p)]
    for s in (-1, 1)[:henkel]:
        o.append(tube('hk', [(p[0] + s * .13 * k, p[1] + .95 * k, p[2]), (p[0] + s * .32 * k, p[1] + .88 * k, p[2]), (p[0] + s * .30 * k, p[1] + .62 * k, p[2])], .03 * k, m))
    return o


def rolle_k(p, l, r, i, rot=0):
    """Kissenrolle quer"""
    return [tube('kr', [(p[0] - l / 2, p[1], p[2]), (p[0], p[1] + .01, p[2]), (p[0] + l / 2, p[1], p[2])], r, tuch(i))] + [N.egg((p[0] + s * l / 2, p[1], p[2]), (.05, r * .9, r * .9), messing()) for s in (-1, 1)]


def teppichfeld(w, h, z, a, b, c, m0=(0, 0)):
    """Muster eines geknüpften Teppichs, aufrecht, w breit und h hoch"""
    X, Y = m0; o = [box('tf', (X, Y, z), (w, h, .04), tuch(a), 0), box('tr', (X, Y, z + .012), (w * .88, h * .88, .04), tuch(b), 0), box('ti', (X, Y, z + .024), (w * .76, h * .76, .04), tuch(a), 0)]
    n = max(1, round(h / w * 1.3))
    for i in range(n):
        y = Y + (i - (n - 1) / 2) * h * .70 / n
        for r, m in ((.30, c), (.20, b), (.10, c)):
            q = prism('ra', [(-w * r, 0), (0, -w * r * .8), (w * r, 0), (0, w * r * .8)], .03, tuch(m), 0); q.location = (X, y, z + .04 + .006 * (3 - r * 10)); o.append(q)
    k = int(h / .3)
    for s in (-1, 1):
        o += [box('zk', (X + s * w * .41, Y - h * .41 + i * h * .82 / max(1, k - 1), z + .026), (w * .05, h * .3 / k, .03), tuch(c), 0) for i in range(k)]
    return o


@modell
def sonnenthron():
    """Diwan-Thron der Fürstin auf gekachelten Stufen, dahinter eine goldene Sonne"""
    g, ob = messing(), []
    ob += [box('s1', (0, .15, .3), (6.4, .30, 3.6), lehm(1.1), .04), box('s2', (0, .42, 0), (5.0, .26, 2.7), lehm(1.15), .04)] + [box('k1', (-3.0 + i * .5, .15, 2.11), (.44, .22, .03), kachel(i % 2), .01) for i in range(13)] + [box('k2', (-2.25 + i * .5, .42, 1.36), (.44, .18, .03), kachel((i + 1) % 2 * 2), .01) for i in range(10)]
    ob += [box('di', (0, .88, -.1), (3.4, .62, 1.7), alt(0, .5), .06), pil((0, 1.30, -.05), (3.3, .38, 1.6), cl(1), 5), box('rl', (0, 1.9, -.95), (3.4, 1.5, .2), alt(0, .5), .08), pil((0, 1.95, -.78), (3.0, 1.15, .25), cl(1), 6)] + [o for x in (-1.45, 1.45) for o in rolle_k((x * .0 + x, 1.62, -.05), .01, .26, 2)]
    ob += [tube('ar', [(x, 1.65, -.75), (x, 1.68, 0), (x, 1.65, .65)], .24, tuch(2)) for x in (-1.45, 1.45)] + [N.egg((x, 1.65, .70), (.20, .20, .06), g) for x in (-1.45, 1.45)] + [pil((x, 1.75, -.45), (.75, .7, .3), tuch(i), 4) for x, i in ((-.65, 1), (.6, 4))]
    ob += [an(turned(lathe('so', [(.001, .10), (.9, .08), (1.0, 0), (.001, 0)], g, 24)), (0, 4.0, -1.0)), an(turned(lathe('sg', [(.001, .14), (.55, .10), (.6, .06)], tri('bernstein', (.55, .26, .04), rough=.15), 18)), (0, 4.0, -.98))]
    for i in range(16):
        a = i * math.pi / 8; l = 1.9 if i % 2 == 0 else 1.5
        q = prism('st', [(-.15, 0), (.15, 0), (0, l - 1.0)], .05, g, 0); q.location = (1.02 * math.sin(a), 4.0 + 1.02 * math.cos(a), -1.0); q.rotation_euler = (0, 0, -a); ob.append(q)
    ob += [tube('tr', [(x, .5, -1.0), (x * .8, 2.6, -1.05), (x * .45, 3.4, -1.05)], .07, g) for x in (-1.5, 1.5)]
    show(ob)


@modell
def diwan():
    """Niedriger Diwan mit vielen Kissen, zwei Felder breit"""
    ob = [box('so', (0, .28, -.15), (4.7, .56, 1.6), lehm(), .06), pil((0, .70, -.1), (4.6, .34, 1.55), cl(1), 7)] + [box('bo', (0, .5, .68), (4.5, .10, .03), tuch(2), 0)] + [box('tz', (-2.1 + i * .3, .38, .68), (.05, .18, .03), tuch(2), 0) for i in range(15)]
    for i, (x, r) in enumerate(((-1.9, .1), (-1.15, -.08), (-.4, .12), (.4, -.1), (1.15, .06), (1.9, -.12))):
        q = pil((0, 0, 0), (.74, .70, .28), tuch(i), 4); ob.append(group([q], (x, 1.18, -.68), (-.25, 0, r), 1))
    ob += rolle_k((1.7, .98, .15), .9, .18, 2) + [pil((-1.6, .96, .2), (.7, .22, .6), tuch(3), 4)]
    show(ob)


@modell
def teetisch():
    """Niedriger Messingtisch mit Teekanne, Gläsern und Datteln"""
    g, ob = messing(), []
    ob += [an(lathe('pl', [(.001, .98), (1.0, .98), (1.08, 1.06), (1.10, 1.02), (1.0, .92), (.001, .92)], g, 28), (0, 0, 0))] + [tube('be', [(.75 * math.cos(a), 0, .75 * math.sin(a)), (.35 * math.cos(a + .5), .5, .35 * math.sin(a + .5)), (.7 * math.cos(a + 1), .94, .7 * math.sin(a + 1))], .06, alt(0, .6)) for a in [i * math.pi / 3 for i in range(6)]]
    ob += [an(lathe('ka', [(.001, 0), (.15, 0), (.26, .18), (.20, .36), (.08, .46), (.10, .5), (.001, .62)], tri('silber', (.50, .50, .48), rough=.18), 16), (0, 1.0, -.15)), tube('tu', [(.22, 1.12, -.15), (.42, 1.25, -.15), (.5, 1.5, -.15)], .035, tri('silber', (.50, .50, .48), rough=.18)), tube('hg', [(-.18, 1.4, -.15), (-.42, 1.38, -.15), (-.22, 1.14, -.15)], .03, tri('silber', (.50, .50, .48), rough=.18))]
    for i, (x, z) in enumerate(((.55, .35), (.2, .6), (-.35, .55), (-.68, .2))):
        ob.append(an(lathe('gl', [(.001, .02), (.07, 0), (.06, .10), (.09, .2), (.001, .16)], tri('teeglas%d' % (i % 2), ((.50, .22, .03), (.40, .12, .03))[i % 2], rough=.05), 10), (x, 1.0, z)))
    ob += [an(lathe('sc', [(.001, 0), (.14, 0), (.28, .12), (.24, .12), (.001, .05)], kachel(0), 14), (-.5, 1.0, -.45))] + [N.egg((-.5 + .12 * math.cos(i * 2), 1.13 + .03 * (i % 2), -.45 + .12 * math.sin(i * 2)), (.08, .05, .05), tri('dattel', (.20, .07, .02), rough=.3)) for i in range(6)]
    show(ob)


@modell
def schleierbett():
    """Bett mit Sternschleier: schlanke Messingpfosten, blauer Himmel, zwei Felder lang"""
    g, ob = messing(), []
    ob += [box('ra', (0, .5, 0), (2.2, .6, 4.5), alt(0, .6), .05), pil((0, .95, 0), (2.1, .40, 4.3), linen(), 6), pil((0, 1.10, .7), (2.2, .32, 2.9), cl(1), 7)] + [pil((x, 1.25, -1.75), (.95, .32, .7), tuch(i), 3) for x, i in ((-.5, 2), (.5, 1))] + [box('bo', (0, 1.28, .2), (2.0, .04, .22), tuch(2), 0)]
    ob += [tube('po', [(x * 1.05, 0, z * 2.2), (x * 1.05, 4.2, z * 2.2)], .055, g) for x in (-1, 1) for z in (-1, 1)] + [N.egg((x * 1.05, 4.28, z * 2.2), (.10, .13, .10), g) for x in (-1, 1) for z in (-1, 1)]
    ob += [grid('hi', lambda u, v: ((u - .5) * 2.15, 4.1 - .35 * math.sin(u * math.pi) * (1 - .3 * math.sin(v * 9)), (v - .5) * 4.45), 8, 14, cl(1))]
    for x in (-1, 1):
        for z in (-1, 1):
            ob.append(grid('sv', lambda u, v, x=x, z=z: (x * 1.06 + .05 * math.cos(u * 25), 4.1 - v * 3.6, z * (2.2 - u * .75 * (1 - .7 * math.exp(-((v - .6) / .15) ** 2)))), 10, 12, cl(1)))
    show(ob)


@modell
def schlafmatte():
    """Schlafplatz auf Matten und Teppichen mit bunter Decke, zwei Felder lang"""
    ob = [box('ma', (0, .14, 0), (2.3, .28, 4.5), tri('weide', (.36, .24, .11), scale=10, rough=1), .05), pil((0, .48, 0), (2.1, .42, 4.2), linen(), 6), pil((0, .66, .75), (2.2, .34, 2.7), cl(1), 7)]
    ob += [box('st', (0, .84 - .02 * abs(i - 2), -.2 + i * .45), (2.0, .03, .10), tuch(i + 1), 0) for i in range(5)] + [pil((-.3, .82, -1.6), (1.2, .34, .7), tuch(2), 4), pil((.55, .88, -1.45), (.7, .28, .6), tuch(1), 4)]
    show(ob)


@modell
def kruggestell():
    """Gestell mit großen Wasserkrügen und Schöpfkelle, zwei Felder breit"""
    m, ob = alt(0, .8), []
    ob += [box('b', (0, .55, z), (4.6, .14, .16), m, .03) for z in (-.45, .35)] + [box('f', (x, .3, z), (.16, .6, .16), m, .03) for x in (-2.1, 0, 2.1) for z in (-.45, .35)]
    F = (None, lehm(.8), None, lehm(1.1))
    for i, x in enumerate((-1.65, -.55, .55, 1.65)):
        ob += krug((x, .32, -.05), 1.25 - .08 * (i % 2), F[i])
        ob += [reif(1.0, .415, .025, tuch(1 + i), x, -.05)] if i % 2 == 0 else []
    ob += [an(lathe('de', [(.24, 0), (.22, .05), (.001, .07)], m, 14), (-1.65, 1.62, -.05)), tube('ke', [(.62, 1.5, .0), (.8, 2.1, .2)], .03, m), an(lathe('sc', [(.001, 0), (.16, .02), (.22, .14), (.18, .13), (.001, .05)], messing(), 12), (1.65, 1.58, -.05))] + [box('pf', (.1, .012, .5), (.9, .02, .5), tri('nass', (.10, .08, .06), rough=.08), 0)]
    show(ob)


@modell
def tragjoch():
    """Joch des Wasserträgers mit zwei Lederschläuchen und Eimern"""
    l, m, ob = leather('schlauch', (.26, .13, .06)), alt(0, .8), []
    ob += [tube('pf', [(0, 0, -.3), (0, 2.3, -.3)], .10, m), box('fu', (0, .07, -.3), (1.1, .14, .8), m, .04), tube('jo', [(-1.05, 2.1, -.2), (-.4, 2.42, -.2), (.4, 2.42, -.2), (1.05, 2.1, -.2)], .09, alt(1, .9))]
    for s in (-1, 1):
        ob += [tube('se', [(s * .95, 2.12, -.2), (s * .95, 1.35, -.15)], .02, linen()), N.egg((s * .95, .95, -.12), (.30, .46, .26), l), tube('ha', [(s * .95, 1.3, -.12), (s * .95, 1.5, -.1)], .09, l)]
    ob += [an(lathe('ei', [(.001, 0), (.27, 0), (.33, .5), (.29, .5), (.001, .4)], m, 14), (.1, 0, .55)), an(lathe('wa', [(.001, .42), (.29, .42)], tri('wasser', (.05, .17, .20), rough=.04), 14), (.1, 0, .55)), reif(.12, .30, .025, iron(), .1, .55), reif(.38, .33, .025, iron(), .1, .55)]
    show(ob)


@modell
def toepferscheibe():
    """Töpferscheibe mit halb gezogenem Krug, Wasserschale und Tonklumpen"""
    m, n, ob = alt(0, .8), tri('nasston', (.34, .14, .07), .8, 1.15, rough=.35), []
    ob += [an(lathe('un', [(.001, .12), (.85, .12), (.88, .2), (.85, .30), (.001, .30)], m, 24), (0, 0, 0)), tube('ac', [(0, 0, 0), (0, 1.35, 0)], .09, m), an(lathe('ob', [(.001, 1.30), (.52, 1.30), (.54, 1.40), (.001, 1.40)], m, 22), (0, 0, 0))]
    ob += [box('bb', (x, .8, -.62), (.14, 1.6, .14), m, .02) for x in (-.95, .95)] + [box('br', (0, 1.15, -.62), (2.1, .12, .3), m, .02), box('si', (0, 1.0, .95), (1.1, .12, .5), m, .03)] + [box('sb', (x, .5, .95), (.12, 1.0, .3), m, .02) for x in (-.42, .42)]
    ob += [an(lathe('kr', [(.001, 0), (.22, 0), (.36, .25), (.33, .48), (.20, .62), (.23, .75), (.19, .74), (.15, .6), (.001, .2)], n, 18), (0, 1.40, 0))] + [reif(1.40 + y, r + .005, .012, n) for y, r in ((.2, .335), (.4, .345), (.66, .205))]
    ob += [an(lathe('ws', [(.001, 0), (.15, 0), (.24, .14), (.20, .14), (.001, .1)], N.clay(), 12), (-.7, 1.21, -.62)), N.egg((.6, 1.34, -.6), (.24, .18, .2), n), N.egg((.85, .16, .6), (.26, .2, .24), n), N.egg((.62, .1, .9), (.13, .1, .12), n)]
    show(ob)


@modell
def brennofen():
    """Kuppelofen aus Lehm, in der Glut stehen Krüge"""
    l, ob = lehm(), []
    ob += [box('so', (0, .3, -.1), (2.4, .6, 2.1), stein('bruch', .9), .08), an(lathe('ku', [(1.12, .55), (1.10, 1.1), (.85, 1.75), (.45, 2.2), (.28, 2.35), (.26, 2.75), (.18, 2.75), (.001, 2.6)], l, 18), (0, 0, -.1))]
    ob += [prism('tu', spitzbogen(.9, 1.05), .30, ruß(), 0), prism('gl', spitzbogen(.72, .85), .33, tri('glutwand', (.80, .16, .02), rough=1), 0)]
    ob[-2].location, ob[-1].location = (0, .62, .92), (0, .64, .92)
    for i in range(9):
        a = math.pi * i / 8
        ob.append(box('zi', (.56 * math.cos(a), 1.08 + .56 * math.sin(a), 1.0), (.17, .24, .3), tri('ziegel', (.40, .15, .07), .7, 1.3, rough=1), .03, (0, 0, a - math.pi / 2)))
    ob += krug((-.17, .64, 1.02), .42) + krug((.18, .64, 1.02), .36) + glut((0, .60, 1.0), .35, 8) + krug((1.05, 0, .8), .7) + krug((-1.0, 0, .85), .55, lehm(.8)) + [box('hz', (-.9 + .05 * i, .1 + .12 * (i // 3), 1.15 + .13 * (i % 3)), (.9, .1, .1), rinde(), .03, (0, .1 * i, 0)) for i in range(5)]
    show(ob)


@modell
def regal_krug():
    """Gemauertes Nischenregal mit Töpferware in vielen Formen"""
    l, q, ob = lehm(1.1), rnd(14), []
    ob += [box('rw', (0, 1.9, -1.0), (2.4, 3.8, .2), l, .03)] + [box('sw', (x, 1.9, -.62), (.2, 3.8, .75), l, .05) for x in (-1.1, 0, 1.1)] + [box('b', (0, y, -.62), (2.35, .16, .78), l, .04) for y in (.12, 1.28, 2.44, 3.7)]
    F = (N.clay(), lehm(.7), kachel(0), lehm(1.2), kachel(2), N.clay(), kachel(3), lehm(.8))
    for j, y in enumerate((.2, 1.36, 2.52)):
        for s in (-1, 1):
            k = j * 2 + (s > 0)
            if k == 2:
                ob += [an(lathe('te', [(.001, 0), (.18, 0), (.34, .07), (.30, .08), (.001, .03)], F[(i + 1) % 4], 14), (s * .55, y + i * .075, -.58)) for i in range(7)]
            elif k == 5:
                ob += [o for i in range(3) for o in krug((s * (.28 + i * .27), y, -.55), .42, F[i + 2], 1)]
            else:
                ob += krug((s * .38, y, -.58), .78 - .08 * (k % 3), F[k]) + krug((s * .82, y, -.5), .5, F[(k + 3) % 8], k % 3)
    ob += krug((.35, 3.78, -.6), .6, F[3]) + [an(lathe('sa', [(.001, 0), (.2, 0), (.42, .22), (.37, .22), (.001, .08)], kachel(0), 16), (-.5, 3.78, -.6))]
    show(ob)


@modell
def teppichstuhl():
    """Knüpfstuhl mit halb fertigem Teppich, Wollspulen und Kamm, zwei Felder breit"""
    m, ob = alt(0, .8), []
    ob += [box('pf', (x, 2.1, -.45), (.24, 4.2, .28), m, .03) for x in (-2.1, 2.1)] + [box('fu', (x, .1, -.2), (.3, .2, 1.4), m, .03) for x in (-2.1, 2.1)] + [tube('ba', [(-2.3, y, -.45), (2.3, y, -.45)], .15, alt(1, .9)) for y in (4.0, .5)]
    ob += [tube('ke', [(-1.75 + i * .125, 3.9, -.32), (-1.75 + i * .125, 2.2, -.30)], .012, linen()) for i in range(29)]
    ob += teppichfeld(3.6, 1.8, -.30, 0, 3, 2, (0, 1.45)) + [box('ka', (.9, 2.38, -.22), (.5, .12, .08), m, .01)] + [box('kz', (.72 + i * .06, 2.28, -.22), (.02, .14, .03), m, 0) for i in range(7)]
    for i in range(6):
        x = -1.5 + i * .6
        ob += [tube('fd', [(x, 3.95, -.28), (x, 3.25 - .1 * (i % 2), -.2)], .012, tuch(i)), N.egg((x, 3.12 - .1 * (i % 2), -.18), (.13, .17, .13), tuch(i))]
    ob += [box('bk', (0, .62, .62), (2.6, .12, .5), alt(1, .9), .03)] + [box('bf', (x, .3, .62), (.14, .6, .4), m, .02) for x in (-1.1, 1.1)] + [pil((-.5, .76, .62), (.8, .2, .5), tuch(4), 3)]
    show(ob)


@modell
def teppichrollen():
    """Zusammengerollte Teppiche in einem Korbgestell, einer hängt auf"""
    ob, m = [], alt(0, .8)
    ob += [box('bo', (0, .1, -.3), (2.2, .2, 1.3), m, .03)] + [box('st', (x, .7, z), (.12, 1.2, .12), m, .02) for x in (-1.0, 1.0) for z in (-.85, .25)] + [box('ra', (0, 1.25, z), (2.1, .10, .10), m, .02) for z in (-.85, .25)]
    for i, (x, z, l) in enumerate(((-.7, -.55, 3.1), (-.2, -.6, 3.5), (.3, -.5, 2.9), (.75, -.6, 3.3), (-.45, -.05, 2.5), (.1, -.05, 2.8), (.62, -.05, 2.3))):
        d = .1 * (-1) ** i
        ob += [tube('ro', [(x, .2, z), (x + d * .5, l / 2, z - .03), (x + d, l, z - .06)], .21, tuch(i)), N.egg((x + d, l, z - .06), (.19, .02, .19), tuch(i + 2))] + [reif(h, .215, .02, linen(), x + d * h / l, z - .03) for h in (l * .45, l * .8)]
    ob += [N.egg((x, .25, .5), (.16, .15, .16), tuch(i)) for i, x in enumerate((-.6, -.25, .15))]
    show(ob)


@modell
def gewuerzsaecke():
    """Offene Säcke mit leuchtenden Gewürzbergen und kleinen Schaufeln"""
    s, ob = tri('jute', (.44, .33, .19), .8, 1.2, scale=10, rough=1, bump=.5), []
    G = ((.58, .30, .03), (.50, .09, .02), (.34, .16, .06), (.30, .32, .07), (.62, .44, .08), (.16, .08, .05))
    for i, (x, z, r) in enumerate(((-.72, -.45, .42), (.1, -.55, .46), (.82, -.4, .38), (-.5, .4, .38), (.35, .35, .42), (.98, .42, .28))):
        ob += [an(lathe('sa', [(.001, 0), (r * .9, .02), (r * 1.08, .3), (r, .62), (r * 1.12, .70), (r * 1.1, .78), (r * .92, .72), (r * .9, .6)], s, 14), (x, 0, z)), an(lathe('gw', [(r * .95, .62), (r * .5, .88), (.001, 1.02 + .1 * (i % 2))], tri('gewuerz%d' % i, G[i], .85, 1.15, rough=1), 14), (x, 0, z))]
    ob += [tube('sg', [(.1, 1.02, -.5), (.3, 1.3, -.35)], .03, alt(0, .8)), N.egg((.06, 1.0, -.53), (.10, .04, .13), messing()), tube('s2', [(.35, .95, .4), (.55, 1.2, .55)], .03, alt(0, .8))]
    show(ob)


@modell
def gewuerzschrank():
    """Apothekerschrank mit vielen kleinen Schubladen, Waage und Gläsern"""
    m, g, ob = alt(0, .7), messing(), [box('ko', (0, 1.35, -.62), (2.35, 2.7, .9), alt(0, .7), .04), box('pl', (0, 2.74, -.6), (2.5, .12, 1.05), alt(1, .7), .03)]
    for j in range(6):
        for i in range(5):
            x, y = -.92 + i * .46, .38 + j * .42; a = .12 if (i, j) in ((1, 3), (3, 1)) else 0
            ob += [box('la', (x, y, -.15 + a), (.41, .36, .08 + a), alt(2 if (i + j) % 3 else 1, .8), .02), N.egg((x, y, -.09 + a * 1.5), (.04, .04, .04), g)]
    for i in range(6):
        x = -.95 + i * .25
        ob += [an(lathe('gl', [(.001, 0), (.09, 0), (.10, .28), (.06, .33), (.06, .38), (.001, .38)], tri('gewuerz%d' % i, ((.58, .30, .03), (.50, .09, .02), (.34, .16, .06), (.30, .32, .07), (.62, .44, .08), (.16, .08, .05))[i], .85, 1.15, rough=.15), 10), (x, 2.8, -.75)), N.egg((x, 3.2, -.75), (.06, .04, .06), alt(0, 1))]
    ob += [tube('ws', [(.8, 2.8, -.6), (.8, 3.5, -.6)], .03, g), tube('wb', [(.45, 3.42, -.6), (.8, 3.48, -.6), (1.15, 3.42, -.6)], .02, g)] + [o for x in (.45, 1.15) for o in [tube('wf', [(x, 3.42, -.6), (x, 3.1, -.6)], .008, g), an(lathe('wsch', [(.001, 0), (.14, .05), (.13, .05)], g, 10), (x, 3.05, -.6))]]
    show(ob)


@modell
def basarstand():
    """Verkaufsstand mit gestreiftem Dach, drei Felder breit: Obst, Lampen, Stoffe, Messing"""
    m, g, ob = alt(0, .8), messing(), []
    ob += [box('ti', (0, 1.1, .1), (7.0, .16, 1.7), m, .03), box('fr', (0, .55, .85), (6.9, 1.0, .08), tuch(3), 0)] + [box('fs', (-3.1 + i * .9, .55, .90), (.42, 1.0, .03), tuch(2), 0) for i in range(8)] + [box('po', (x, 2.4, z), (.15, 4.8 - .5 * (z > 0), .15), m, .02) for x in (-3.4, 3.4) for z in (-.75, .85)]
    for i in range(12):
        x = -3.3 + i * .6
        ob.append(grid('da', lambda u, v, x=x: (x + (u - .5) * .6, 4.75 - v * .75 - .12 * math.sin(v * math.pi), -.9 + v * 2.2), 2, 6, tuch(0) if i % 2 else linen()))
        ob.append(prism('zi', [(-.3, 0), (.3, 0), (.3, -.2), (0, -.4), (-.3, -.2)], .03, tuch(0) if i % 2 else linen(), 0)); ob[-1].location = (x, 4.02, 1.3)
    Y = 1.18
    OB = (('orange', (.62, .24, .02)), ('granatapfel', (.45, .05, .05)), ('feige', (.16, .06, .14)))
    for i, x in enumerate((-2.95, -2.15, -1.35)):
        ob += [an(lathe('ko', [(.001, 0), (.28, 0), (.38, .22), (.34, .22), (.001, .05)], tri('weide', (.36, .24, .11), scale=10, rough=1), 14), (x, Y, .15))] + [N.egg((x + .2 * math.cos(k * 1.26) * (k < 5), Y + .24 + .14 * (k > 4), .15 + .2 * math.sin(k * 1.26) * (k < 5)), (.13, .125, .13), tri(OB[i][0], OB[i][1], .85, 1.15, rough=.4)) for k in range(6)]
    ob += [box('st', (-.25, Y + .07 + i * .13, .1), (.95, .12, .75), tuch(i + 1), .02) for i in range(5)] + krug((.75, Y, .2), .55, kachel(0)) + krug((1.15, Y, -.15), .7, g) + [an(lathe('la', [(.001, 0), (.18, 0), (.30, .10), (.14, .20), (.05, .30), (.001, .32)], g, 12), (1.65, Y, .3)), tube('lt', [(1.85, Y + .1, .3), (2.1, Y + .16, .3)], .05, g)]
    for i, x in enumerate((-2.6, -1.2, .4, 1.9)):
        ob += [tube('hk', [(x, 4.3, .7), (x, 3.55, .7)], .012, iron()), an(lathe('ml', [(.001, 0), (.10, .05), (.22, .28), (.12, .48), (.04, .56), (.001, .58)], tri('lampenglas%d' % i, ((.62, .22, .04), (.08, .30, .42), (.55, .07, .06), (.18, .42, .18))[i], .8, 1.3, scale=8, rough=.1), 12), (x, 3.0, .7)), reif(3.3, .2, .02, g, x, .7)]
    ob += krug((2.55, Y, 0), .62, lehm(.8)) + krug((3.0, Y, .3), .48) + [N.egg((2.4 + .17 * i, Y + .06, .6), (.07, .05, .05), tri('dattel', (.20, .07, .02), rough=.3)) for i in range(5)]
    show(ob)


@modell
def dattelpalme():
    """Kleine Dattelpalme im gekachelten Kübel"""
    q, ob = rnd(21), [an(lathe('kb', [(.001, 0), (.5, 0), (.62, .7), (.55, .72), (.52, .6), (.001, .58)], kachel(0), 16), (0, 0, 0)), reif(.25, .55, .035, kachel(3)), reif(.5, .60, .035, kachel(3))]
    st = tri('palmstamm', (.26, .16, .08), .6, 1.4, rough=1)
    ob += [an(lathe('ps', [(.15, 0), (.19, .15), (.12, .2)], st, 8), (.02 * i, .55 + i * .17, 0)) for i in range(11)]
    gr = tri('palmblatt', (.12, .24, .06), .7, 1.3, rough=.7)
    for i in range(11):
        a, h = i * 2.399, .5 + .5 * q.random()
        ca, sa = math.cos(a), math.sin(a)
        ob.append(grid('bl', lambda u, v, ca=ca, sa=sa, h=h: (.22 + ca * v * 1.25 - sa * (u - .5) * .42 * math.sin(math.pi * min(1, v + .12)), 2.5 + h * math.sin(v * 2.4) * .9 - v * v * .75 - .25 * abs(u - .5), sa * v * 1.25 + ca * (u - .5) * .42 * math.sin(math.pi * min(1, v + .12))), 2, 7, gr))
    ob += [N.egg((.22 + .22 * math.cos(i * 2.4), 2.25 - .07 * (i % 5), .22 * math.sin(i * 2.4)), (.055, .075, .055), tri('dattel', (.20, .07, .02), rough=.3)) for i in range(14)]
    show(ob)


@modell
def dattelkoerbe():
    """Erntekörbe voller Datteln, Leiter und Sichel des Dattelbauern"""
    q, d, ob = rnd(5), tri('dattel', (.20, .07, .02), rough=.3), []
    for x, z, r in ((-.5, .1, .48), (.5, -.15, .44), (.2, .65, .32)):
        ob += korb((x, 0, z), r, .55) + [N.egg((x, .48, z), (r * .85, .18, r * .85), d)] + [N.egg((x + r * .8 * q.random() * math.cos(i * 2.4), .64 + .03 * (i % 2), z + r * .8 * q.random() * math.sin(i * 2.4)), (.09, .055, .055), d) for i in range(10)]
    ob += [tube('le', [(-.9 + s * .2, 0, -.4), (-.9 + s * .16, 3.3, -1.0)], .05, alt(0, .9)) for s in (-1, 1)] + [tube('sp', [(-1.1, .4 + i * .5, -.47 - .09 * i), (-.7, .4 + i * .5, -.47 - .09 * i)], .035, alt(0, .9)) for i in range(6)]
    ob += [tube('si', [(.95, .05, .5), (1.15, .06, .75), (1.0, .05, 1.0), (.75, .05, 1.0)], .035, steel('sichel')), tube('sg', [(.95, .05, .5), (.8, .05, .25)], .05, alt(1, .8))]
    show(ob)


@modell
def wasserbecken():
    """Gekacheltes Becken mit Seerosen und Messinghähnen, zwei mal zwei Felder"""
    ob = [box('bo', (0, .06, 0), (4.4, .12, 4.4), kachel(2), .02)]
    for s in (-1, 1):
        ob += [box('ra', (0, .38, s * 2.1), (4.7, .72, .5), lehm(1.15), .05), box('rb', (s * 2.1, .38, 0), (.5, .72, 4.2), lehm(1.15), .05)]
        ob += [box('fk', (-2.05 + i * .455, .42, s * 2.36), (.40, .44, .03), kachel((i * 2 + 1) % 4 if i % 3 else 0), .01) for i in range(10)] + [box('fl', (s * 2.36, .42, -2.05 + i * .455), (.03, .44, .40), kachel((i * 2 + 1) % 4 if i % 3 else 0), .01) for i in range(10)]
        ob += [box('ok', (-1.9 + i * .633, .755, s * 2.1), (.56, .03, .42), kachel(1 - i % 2), .01) for i in range(7)] + [box('ol', (s * 2.1, .755, -1.55 + i * .62), (.42, .03, .55), kachel(i % 2), .01) for i in range(6)]
    ob += [box('wa', (0, .5, 0), (3.75, .05, 3.75), tri('beckenwasser', (.03, .26, .30), .85, 1.2, scale=2, rough=.03), 0)]
    for x, z, b in ((-1.0, .8, 1), (.9, -.7, 1), (.3, 1.1, 0), (-.7, -1.1, 0), (1.3, .6, 0)):
        ob.append(an(lathe('sb', [(.001, .54), (.32, .55), (.34, .53)], tri('seerose', (.10, .26, .10), rough=.4), 12), (x, 0, z)))
        if b:
            ob += [N.egg((x + .14 * math.cos(i * 1.05), .66, z + .14 * math.sin(i * 1.05)), (.10, .10, .05), tri('lotus', (.60, .28, .36), rough=.6), (0, -i * 1.05, .4)) for i in range(6)] + [N.egg((x, .68, z), (.06, .06, .06), tri('lotusmitte', (.60, .42, .06)))]
    ob += [an(lathe('sf', [(.001, .1), (.3, .1), (.14, .4), (.10, 1.1), (.45, 1.25), (.48, 1.32), (.40, 1.30), (.001, 1.22)], messing(), 18), (0, 0, 0))] + [tube('sp', [(0, 1.3, 0), (.2 * math.cos(a), 1.85, .2 * math.sin(a)), (.55 * math.cos(a), 1.5, .55 * math.sin(a)), (.8 * math.cos(a), .55, .8 * math.sin(a))], .025, tri('strahl', (.42, .58, .60), rough=.05)) for a in (.4, 1.97, 3.54, 5.11)]
    show(ob)


@modell
def gitterfenster():
    """Hufeisenfenster mit Holzgitter, warmes Licht dahinter"""
    l, m, ob = lehm(1.2), alt(0, .6), []
    ob += [prism('li', spitzbogen(1.5, 2.1), .03, tri('abendlicht', (.85, .52, .18), .9, 1.1, rough=1), 0)]; ob[-1].location = (0, 2.0, .02)
    for i in range(-4, 9):
        for s in (-1, 1):
            x0 = -.75 + i * .25; pts = [(x0 + s * 0 + t * (1 if s > 0 else -1) * .9 + (0 if s > 0 else .9), 2.05 + t * 1.5, .06) for t in (0, .33, .66, 1)]
            pts = [p for p in pts if abs(p[0]) < .72 and p[1] < 3.35 + .55 * (1 - abs(p[0]) / .75)]
            if len(pts) > 1:
                ob.append(tube('gi', pts, .025, m))
    ob += [box('ba', (0, 1.94, .08), (1.9, .14, .2), l, .03)] + [box('sr', (x, 2.7, .07), (.18, 1.45, .12), kachel(0), .02) for x in (-.84, .84)]
    for i in range(9):
        a = math.pi * i / 8
        ob.append(box('bg', (.84 * math.cos(a), 3.42 + .84 * math.sin(a), .07), (.20, .30, .12), kachel((i % 2) * 3), .02, (0, 0, a - math.pi / 2)))
    show(ob)


@modell
def mosaiklampen():
    """Drei Stehlaternen aus buntem Glas und Messing in verschiedenen Größen"""
    g, ob = messing(), []
    for i, (x, z, k) in enumerate(((-.35, -.3, 1.5), (.45, -.05, 1.1), (-.05, .5, .75))):
        ob += [an(lathe('fu', [(.001, 0), (.26 * k, 0), (.30 * k, .06 * k), (.20 * k, .12 * k)], g, 8), (x, 0, z)), an(lathe('gl', [(.20 * k, .12 * k), (.27 * k, .5 * k), (.20 * k, .92 * k)], tri('leuchtglas%d' % i, ((.85, .34, .06), (.14, .46, .60), (.80, .12, .09))[i], .7, 1.4, scale=9, rough=.1), 8), (x, 0, z)), an(lathe('da', [(.24 * k, .9 * k), (.22 * k, 1.0 * k), (.10 * k, 1.2 * k), (.04 * k, 1.35 * k), (.001, 1.4 * k)], g, 8), (x, 0, z))]
        ob += [tube('st', [(x + .21 * k * math.cos(a), .12 * k, z + .21 * k * math.sin(a)), (x + .285 * k * math.cos(a), .5 * k, z + .285 * k * math.sin(a)), (x + .21 * k * math.cos(a), .92 * k, z + .21 * k * math.sin(a))], .018 * k, g) for a in [j * math.pi / 4 for j in range(8)]] + [ring('ri', .10 * k, .015, g, (x, 1.48 * k, z), 1, 1)]
    show(ob)


@modell
def sattelplatz():
    """Kamelsattel mit Quasten auf einem Bock, Satteltaschen und Wasserschlauch"""
    m, ob = alt(0, .8), []
    ob += [tube('ba', [(-.8, 1.3, 0), (.8, 1.3, 0)], .16, m)] + [tube('be', [(s * .65, 1.3, 0), (s * .8, 0, t * .55)], .07, m) for s in (-1, 1) for t in (-1, 1)]
    ob += [grid('de', lambda u, v: ((u - .5) * 1.5, 1.52 - 1.0 * abs(2 * v - 1) ** 1.4, (v - .5) * 1.7), 3, 12, tuch(0)), grid('d2', lambda u, v: ((u - .5) * 1.1, 1.56 - .8 * abs(2 * v - 1) ** 1.4, (v - .5) * 1.5), 3, 12, tuch(2)), pil((0, 1.68, 0), (.9, .34, .75), leather('kamelsattel', (.24, .10, .05)), 4)]
    ob += [tube('kn', [(s * .5, 1.55, 0), (s * .62, 2.0, 0), (s * .55, 2.3, 0)], .08, m) for s in (-1, 1)] + [N.egg((s * .55, 2.36, 0), (.10, .10, .10), messing()) for s in (-1, 1)]
    for i in range(6):
        ob += [tube('qs', [(-.62 + i * .25, .55, .84), (-.62 + i * .25, .32, .86)], .05, tuch(i))]
    ob += [box('ta', (.0, .8, .86), (.85, .6, .16), leather('tasche', (.30, .15, .07)), .06), N.egg((0, .78, .96), (.05, .05, .03), messing())]
    show(ob)


@modell
def lehmherd():
    """Lehmofen mit Fladenbrot an der Wand, daneben ein Blech und Teigkugeln"""
    l, br, ob = lehm(.95), tri('fladen', (.62, .42, .20), .7, 1.2, scale=5, rough=1), []
    ob += [an(lathe('of', [(.95, 0), (1.0, .5), (.85, 1.15), (.58, 1.45), (.48, 1.48), (.50, 1.35), (.72, 1.0), (.75, .5), (.001, .35)], l, 20), (-.15, 0, -.2)), an(lathe('gl', [(.001, .6), (.72, .55)], tri('glutwand', (.80, .16, .02), rough=1), 16), (-.15, 0, -.2))] + flame((-.15, .9, -.2), .8, .22, 2, 2)
    ob += [N.egg((.45, 1.52, -.05), (.34, .05, .28), br, (0, 0, -.35)), N.egg((-.6, 1.5, .15), (.32, .05, .26), br, (.3, 0, .4))] + [N.egg((.82, .58 + i * .07, .55), (.34, .05, .34), br) for i in range(4)] + [box('ti', (.82, .28, .55), (.85, .5, .8), stein('bruch', .9), .05), tube('ha', [(.9, 0, -.8), (1.0, 2.3, -.95)], .03, iron()), tube('h2', [(1.0, 2.3, -.95), (1.08, 2.4, -.85), (1.04, 2.45, -.75)], .03, iron())]
    ob += [box('ka', (-.15 + .0 * i, .16, .78), (1.2, .28, .03), kachel(0), .01) for i in range(1)] + [box('kk', (-.6 + i * .3, .16, .80), (.22, .2, .03), kachel(1 if i % 2 else 3), .01) for i in range(4)]
    show(ob)


@modell
def knuepfteppich():
    """Wandteppich aus Sandfeste mit Rauten und Fransen, zwei Felder breit"""
    ob = [tube('st', [(-2.5, 4.5, .1), (2.5, 4.5, .1)], .06, messing())] + [N.egg((x, 4.5, .1), (.12, .12, .12), messing()) for x in (-2.55, 2.55)]
    t = group(teppichfeld(2.4, 4.6, 0, 0, 3, 2), (0, 3.25, .05), (0, 0, math.pi / 2), 1)
    ob += [t] + [tube('fr', [(s * 2.3, 2.1 + i * .16, .07), (s * 2.5, 2.09 + i * .16, .08)], .018, linen()) for s in (-1, 1) for i in range(15)]
    show(ob)


@modell
def lederhocker():
    """Runder Lederhocker mit Stern, zum Sitzen auf dem Boden"""
    a = [an(lathe('ho', [(.001, 0), (.5, 0), (.62, .22), (.58, .45), (.3, .54), (.001, .55)], cl(1), 16), (0, 0, 0))]
    a += [N.egg((.28 * math.cos(i * math.pi / 4), .545, .28 * math.sin(i * math.pi / 4)), (.20, .015, .05), messing(), (0, -i * math.pi / 4, 0)) for i in range(8)] + [reif(.24, .62, .02, linen())]
    show(a)


@modell
def palmsaeule():
    """Bemalte Säule des Palastes mit Palmblättern als Kapitell"""
    l, ob = lehm(1.25), []
    ob += [an(lathe('sa', [(.001, 0), (.85, 0), (.85, .25), (.62, .4), (.52, .55), (.46, 2.5), (.42, 4.2), (.48, 4.3)], l, 20), (0, 0, 0))] + [reif(y, r, .06, kachel(c)) for y, r, c in ((.62, .53, 0), (.80, .525, 3), (.98, .52, 0), (3.9, .44, 0), (4.05, .44, 3), (4.2, .45, 0))]
    ob += [grid('pb', lambda u, v, a=i * math.pi / 5: (math.cos(a) * (.42 + .62 * v * v) - math.sin(a) * (u - .5) * .42 * math.sin(math.pi * (v * .8 + .2)), 4.25 + 1.05 * math.sin(v * 1.7), math.sin(a) * (.42 + .62 * v * v) + math.cos(a) * (u - .5) * .42 * math.sin(math.pi * (v * .8 + .2))), 2, 6, messing() if i % 2 else kachel(0)) for i in range(10)]
    ob += [box('de', (0, 5.38, 0), (1.7, .2, 1.7), l, .04)]
    show(ob)


@modell
def auf_mezze():
    """Gedeckter Tisch mit Fladenbrot, Datteln, Schalen und Tee, ein Feld"""
    ob = [an(lathe('pl', [(.001, .02), (.5, .02), (.54, .05), (.001, .03)], messing(), 20), (0, 0, 0)), N.egg((-.5, .08, -.45), (.28, .04, .26), tri('fladen', (.62, .42, .20), .7, 1.2, scale=5, rough=1)), N.egg((-.45, .14, -.42), (.26, .04, .25), tri('fladen', (.62, .42, .20), .7, 1.2, scale=5, rough=1))]
    for i, (x, z, c) in enumerate(((.0, .25, (.60, .48, .28)), (.25, -.12, (.45, .10, .03)), (-.25, -.08, (.20, .30, .08)), (.62, .42, (.20, .07, .02)))):
        ob += [an(lathe('sc', [(.001, 0), (.10, 0), (.18, .10), (.15, .10), (.001, .06)], kachel(i % 4), 12), (x, .04, z)), N.egg((x, .12, z), (.14, .04, .14), tri('mus%d' % i, c, rough=.5))]
    ob += [an(lathe('tg', [(.001, .02), (.06, 0), (.05, .08), (.08, .17), (.001, .14)], tri('teeglas0', (.50, .22, .03), rough=.05), 10), (x, .03, z)) for x, z in ((.6, -.35), (-.65, .3))]
    show(ob)


@modell
def schlangenglas():
    """Zahras Terrarien: eine Sandschlange und ein Skorpion hinter Glas, Giftfläschchen obenauf"""
    g, ob = messing(), [box('ti', (0, .55, 0), (2.1, 1.1, 1.1), alt(0, .6), .04)]
    for x, w in ((-.48, 1.05), (.58, .85)):
        ob += [box('sa', (x, 1.18, 0), (w * .96, .14, .92), tri('sand', (.58, .42, .22), .85, 1.15, scale=6, rough=1), 0)] + [tube('ka', [(x + a * w / 2, 1.1, b * .48), (x + a * w / 2, 2.0, b * .48)], .03, g) for a in (-1, 1) for b in (-1, 1)] + [tube('kb', [(x + a * w / 2, 2.0, -.48), (x + a * w / 2, 2.0, .48)], .03, g) for a in (-1, 1)] + [tube('kc', [(x - w / 2, 2.0, b * .48), (x + w / 2, 2.0, b * .48)], .03, g) for b in (-1, 1)]
    s = tri('sandschlange', (.50, .30, .10), .5, 1.5, scale=8, rough=.4)
    ob += [tube('sl', [(-.85, 1.30, -.2), (-.6, 1.31, .15), (-.35, 1.30, -.15), (-.15, 1.32, .15), (-.25, 1.5, .25), (-.35, 1.62, .3)], .055, s), N.egg((-.38, 1.66, .34), (.07, .055, .10), s), N.egg((-.75, 1.32, .3), (.14, .10, .12), stein('bruch', .9))]
    d = tri('skorpion', (.07, .04, .03), rough=.25)
    ob += [N.egg((.55, 1.32, .05), (.16, .06, .09), d), tube('sw', [(.40, 1.33, .05), (.28, 1.45, .05), (.33, 1.62, .05), (.45, 1.62, .05)], .03, d)] + [tube('sb', [(.55 + .07 * i, 1.33, 0), (.55 + .09 * i, 1.38, .05 + k * .15), (.55 + .1 * i, 1.26, .05 + k * .24)], .012, d) for i in (-1, 0, 1) for k in (-1, 1)] + [o for k in (-1, 1) for o in [tube('ar', [(.68, 1.33, .05), (.8, 1.33, .05 + k * .14)], .018, d), N.egg((.86, 1.33, .05 + k * .15), (.06, .035, .04), d)]]
    ob += phiole((-.55, 2.03, 0), 1, .8) + phiole((.55, 2.03, .1), 2, .7)
    show(ob)


@modell
def lehmtresen():
    """Gemauerter Tresen mit Kacheln und Bögen, drei Felder lang, Platte leer"""
    ob = [box('ko', (0, 1.1, 0), (7.0, 2.2, 1.3), lehm(1.1), .08), box('pl', (0, 2.33, 0), (7.3, .22, 1.6), lehm(1.25), .06)]
    for i in range(5):
        x = -2.7 + i * 1.35
        b = prism('bo', spitzbogen(.85, .95), .06, lehm(.55), 0); b.location = (x, .25, .66); ob.append(b)
        ob += krug((x, .28, .62), .5 + .08 * (i % 2), (None, kachel(0), lehm(.85), kachel(3), None)[i])
    ob += [box('ka', (-3.25 + i * .433, 1.88, .67), (.38, .36, .04), kachel((0, 1, 3, 1)[i % 4]), .01) for i in range(16)] + [box('ks', (s * 3.52, 1.88, -.45 + i * .43), (.04, .36, .38), kachel((0, 1, 3)[i]), .01) for s in (-1, 1) for i in range(3)]
    show(ob)


def _dattel():
    return tri('dattel', (.20, .07, .02), rough=.3)


def _fladen():
    return tri('fladen', (.62, .42, .20), .7, 1.2, scale=5, rough=1)


@modell
def spielstein():
    """Steintisch der Wachen mit eingelassenem Brettspiel, Würfeln und zwei Bechern"""
    ob = [box('fu', (0, .4, 0), (.9, .8, .9), stein('bruch', .9), .08), box('pl', (0, .9, 0), (2.0, .2, 2.0), lehm(1.1), .06)]
    ob += [box('fe', (-.56 + i * .16, 1.005, -.56 + j * .16), (.15, .02, .15), alt(0, .5) if (i + j) % 2 else lehm(1.5), 0) for i in range(8) for j in range(8)]
    ob += [an(lathe('fi', [(.001, 0), (.055, 0), (.03, .08), (.05, .14), (.001, .17)], kachel(0) if k else tuch(0), 8), (-.56 + i * .16, 1.01, -.56 + j * .16)) for i, j, k in ((0, 1, 1), (2, 0, 1), (4, 2, 1), (5, 1, 1), (7, 3, 1), (1, 6, 0), (3, 7, 0), (4, 5, 0), (6, 6, 0), (2, 4, 0))]
    ob += [box('wu', (.80, 1.05, .1 + i * .17), (.10, .10, .10), linen(), .015, (0, i * .7, 0)) for i in range(2)] + [an(lathe('be', [(.001, .02), (.10, 0), (.12, .22), (.10, .22), (.001, .05)], messing(), 12), p) for p in ((-.8, 1.0, .6), (.78, 1.0, -.6))] + muenzen((-.80, 1.0, -.2), 4)
    show(ob)


@modell
def essmatte():
    """Runde Ledermatte am Boden mit Fladenbrot, Feigen, Milchkrug und Schale"""
    ob = [an(lathe('ma', [(.001, .05), (1.25, .05), (1.32, .02), (1.32, 0)], leather('matte', (.30, .15, .06)), 28), (0, 0, 0))] + [N.egg((1.22 * math.cos(i * math.pi / 9), .07, 1.22 * math.sin(i * math.pi / 9)), (.045, .03, .045), messing()) for i in range(18)]
    ob += [N.egg((-.35 + i * .05, .12 + i * .06, -.3), (.42, .045, .40), _fladen()) for i in range(3)] + krug((.55, .05, -.45), .62, kachel(2), 1) + [an(lathe('sc', [(.001, 0), (.2, 0), (.42, .2), (.37, .2), (.001, .08)], kachel(0), 18), (.40, .05, .45)), an(lathe('ho', [(.001, 0), (.18, 0), (.34, .16), (.29, .16), (.001, .10)], N.clay(), 16), (-.5, .05, .5))]
    ob += [N.egg((.40 + .2 * math.cos(i * 2.4), .24, .45 + .2 * math.sin(i * 2.4)), (.10, .12, .10), tri('feige', (.16, .05, .13), rough=.5)) for i in range(6)] + [N.egg((-.5, .18, .5), (.28, .04, .28), linen())] + [an(lathe('be', [(.001, .02), (.09, 0), (.11, .2), (.09, .2), (.001, .05)], N.clay(), 10), p) for p in ((.95, .05, 0), (-.95, .05, .1))]
    show(ob)


@modell
def tontisch():
    """Werktisch des Töpfers: Tonklumpen, Drahtschlinge, rohe Schalen und bemalte Krüge (zwei Felder breit)"""
    m, t, ob = alt(0, .8), tri('nasston', (.34, .16, .09), .75, 1.15, rough=.55), []
    ob += [box('pl', (0, 1.5, 0), (4.5, .16, 1.5), m, .04), box('ab', (0, .5, 0), (4.1, .10, 1.2), m, .03)] + [box('be', (x, .72, z), (.18, 1.44, .18), m, .03) for x in (-2.05, 2.05) for z in (-.55, .55)]
    ob += [N.egg((-1.6, 1.82, -.1), (.42, .30, .38), t), N.egg((-.95, 1.68, .35), (.16, .12, .15), t), N.egg((-.75, 1.66, .1), (.13, .10, .12), t), tube('dr', [(-1.2, 1.62, .55), (-.9, 1.66, .62), (-.6, 1.62, .55)], .012, iron())]
    ob += [o for i, x in enumerate((-.15, .35)) for o in [an(lathe('sh', [(.001, 0), (.14, 0), (.28, .2), (.24, .2), (.001, .06)], t, 16), (x, 1.58, -.25 + i * .5))]] + krug((.95, 1.58, -.2), .75, t) + krug((1.65, 1.58, -.1), .85, lehm(1.2)) + [reif(1.58 + .40, .30, .03, kachel(0), 1.65, -.1), reif(1.58 + .55, .28, .03, kachel(3), 1.65, -.1)]
    ob += [an(lathe('fa', [(.001, .05), (.10, .05), (.11, .16), (.13, .16), (.12, 0), (.001, 0)], kachel(i), 10), (.95 + i * .3, 1.58, .5)) for i in (0, 2, 3)] + [tube('pi', [(1.05, 1.70, .5), (1.2, 2.0, .42)], .018, m)]
    ob += [o for i, x in enumerate((-1.6, -.9, -.2, .5, 1.2, 1.75)) for o in krug((x, .55, .05 * (i % 2)), .58 + .06 * (i % 3), (None, lehm(.85), kachel(0), None, lehm(1.2), kachel(2))[i], 1 + i % 2)]
    show(ob)


@modell
def mustertisch():
    """Nadias Zeichentisch: Musterblatt für den nächsten Teppich, Wollknäuel, Kreide und Schere"""
    m, ob = alt(0, .7), []
    ob += [box('pl', (0, 1.5, 0), (2.2, .14, 1.5), m, .04)] + [tube('be', [(x * .9, 0, z * .55), (-x * .9, 1.45, z * .55)], .07, m) for x in (-1, 1) for z in (-1, 1)]
    t = group(teppichfeld(1.3, .95, 0, 3, 0, 1), (-.2, 1.58, 0), (-math.pi / 2, 0, .1), 1)
    ob += [box('pa', (-.2, 1.575, 0), (1.55, .015, 1.2), linen(), 0, (0, .1, 0)), t]
    ob += [N.egg((.78 + .05 * (i % 2), 1.70 + .2 * (i == 2), -.45 + .28 * i * (i < 2) + .12 * (i == 2)), (.15, .14, .15), tuch((0, 2, 4)[i])) for i in range(3)] + [tube('fa', [(.75, 1.62, -.1), (.55, 1.6, .2), (.8, 1.6, .5), (.95, 1.6, .2)], .018, tuch(2))] + [tube('sc', [(.5, 1.60, .55 + s * .05), (.85, 1.60, .5 - s * .06)], .02, iron()) for s in (-1, 1)] + [reif(1.60, .05, .015, iron(), .45, .55 + s * .07) for s in (-1, 1)]
    ob += korb((0, 0, 0), .5, .5) + [N.egg((.22 * math.cos(i * 1.26), .5, .22 * math.sin(i * 1.26)), (.2, .19, .2), tuch(i)) for i in range(5)]
    show(ob)


@modell
def falke():
    """Jagdfalke der Fürstin auf einer Messingstange mit Lederhaube und Glöckchen"""
    g, b, ob = messing(), tri('falke', (.20, .12, .06), .6, 1.4, scale=6, rough=.8), []
    w = tri('falkebrust', (.56, .44, .28), .5, 1.2, scale=8, rough=.9)
    ob += [an(lathe('fu', [(.001, 0), (.6, 0), (.5, .12), (.12, .2), (.07, .5), (.07, 2.3), (.001, 2.3)], g, 16), (0, 0, 0)), tube('st', [(-.65, 2.35, 0), (.65, 2.35, 0)], .07, leather('riemen', (.20, .09, .04))), N.egg((-.68, 2.35, 0), (.11, .11, .11), g), N.egg((.68, 2.35, 0), (.11, .11, .11), g)]
    ob += [N.egg((0, 2.88, -.02), (.25, .42, .24), b, (.2, 0, 0)), N.egg((0, 2.84, .08), (.20, .34, .19), w, (.2, 0, 0)), N.egg((0, 3.34, .10), (.17, .17, .18), leather('haube', (.34, .05, .05))), N.egg((0, 3.55, .07), (.04, .08, .04), tuch(2)), tube('sn', [(0, 3.33, .26), (0, 3.31, .34), (0, 3.25, .36)], .03, tri('schnabel', (.10, .09, .07), rough=.3))]
    ob += [N.egg((s * .22, 2.84, -.06), (.07, .40, .19), b, (.28, 0, s * .08)) for s in (-1, 1)] + [N.egg((x, 2.35, -.28), (.05, .36, .03), b, (.45, 0, 0)) for x in (-.08, 0, .08)] + [o for s in (-1, 1) for o in (tube('be', [(s * .1, 2.58, .05), (s * .1, 2.42, .06)], .035, tri('gelb', (.56, .34, .05))), N.egg((s * .1, 2.42, .08), (.05, .05, .09), tri('gelb', (.56, .34, .05))), N.egg((s * .15, 2.50, .1), (.035, .035, .035), g))] + [tube('ri', [(.1, 2.45, .1), (.3, 2.0, .15), (.5, 2.3, .05)], .014, leather('riemen', (.20, .09, .04)))]
    show(ob)


@modell
def geschenke():
    """Gaben der Karawanen: offene Truhe mit Gold und Ketten, Seidenballen, Elfenbeinhorn und Prunkvase (zwei Felder breit)"""
    g, ob = messing(), []
    ob += [box('tu', (-.9, .45, 0), (1.9, .9, 1.2), alt(0, .5), .04), box('in', (-.9, .88, 0), (1.7, .08, 1.0), g, 0), box('de', (-.9, 1.45, -.68), (1.9, 1.1, .18), alt(0, .5), .06, (-.2, 0, 0))] + [box('be', (-.9 + s * .7, .46, .61), (.12, .9, .04), g, .01) for s in (-1, 1)]
    q = rnd(8)
    ob += [o for i in range(16) for o in [an(lathe('mu', [(.001, 0), (.10, 0), (.10, .025), (.001, .025)], g, 9), (-1.55 + 1.3 * q.random(), .92 + .12 * q.random(), -.35 + .75 * q.random()))]] + [N.egg((-1.3 + i * .25, 1.02, .2 - .1 * (i % 2)), (.08, .08, .08), (tri('rubin', (.45, .02, .04), rough=.1), kachel(0), tri('smaragd', (.03, .30, .12), rough=.1))[i % 3]) for i in range(5)] + [N.egg((-.35 + .03 * i, .96 - .09 * i, .55 + .02 * i * (i < 4)), (.045, .045, .045), linen()) for i in range(7)]
    ob += [tube('ba', [(.45, .22 + i * .30, .1 + (i % 2) * .1), (1.45, .22 + i * .30, .1 - (i % 2) * .1)], .2, tuch((3, 1, 4)[i])) for i in range(3)]
    ob += [an(lathe('va', [(.001, 0), (.26, 0), (.20, .12), (.46, .75), (.36, 1.2), (.15, 1.5), (.24, 1.75), (.18, 1.72), (.001, 1.4)], kachel(2), 20), (1.95, 0, -.1)), reif(.75, .465, .04, g, 1.95, -.1), reif(1.22, .36, .035, g, 1.95, -.1), tube('zw', [(1.95, 1.5, -.1), (2.0, 2.5, -.1)], .02, g)] + [N.egg((1.97 + .22 * math.cos(i * 1.57), 2.4, -.1 + .22 * math.sin(i * 1.57)), (.08, .28, .03), tuch(0), (0, i * 1.57, .4)) for i in range(4)]
    show(ob)


@modell
def kaktustopf():
    """Blühender Säulenkaktus und Kugelkaktus in Tonschalen"""
    k, r, ob = tri('kaktus', (.10, .22, .09), .6, 1.3, rough=.7), tri('bluete', (.60, .08, .22), rough=.7), []
    def rip(x, z, y, rr, h):
        o = [N.egg((x + rr * .55 * math.cos(i * math.pi / 4), y + h / 2, z + rr * .55 * math.sin(i * math.pi / 4)), (rr * .5, h / 2, rr * .5), k) for i in range(8)]
        return o + [N.egg((x, y + h / 2, z), (rr * .8, h / 2, rr * .8), k)]
    ob += [an(lathe('t1', [(.001, 0), (.38, 0), (.55, .6), (.48, .6), (.001, .52)], N.clay(), 16), (-.2, 0, -.2)), an(lathe('t2', [(.001, 0), (.28, 0), (.40, .34), (.34, .34), (.001, .28)], kachel(3), 16), (.6, 0, .45))]
    ob += rip(-.2, -.2, .5, .28, 2.1) + [tube('ar', [(-.2, 1.2, -.2), (.35, 1.25, -.2), (.42, 1.9, -.2)], .14, k), tube('a2', [(-.2, 1.5, -.2), (-.7, 1.55, -.2), (-.75, 2.0, -.2)], .12, k), N.egg((.42, 1.95, -.2), (.14, .16, .14), k), N.egg((-.75, 2.05, -.2), (.12, .15, .12), k)] + rip(.6, .45, .28, .32, .5)
    ob += [N.egg((x + .07 * math.cos(a), y, z + .07 * math.sin(a)), (.07, .04, .05), r, (0, -a, .5)) for x, y, z in ((-.2, 2.62, -.2), (.42, 2.13, -.2), (.6, .80, .45)) for a in [i * 1.256 for i in range(5)]]
    show(ob)


@modell
def raeucherwerk():
    """Hohes Räuchergefäß aus Messing mit durchbrochener Kuppel und feinem Rauch"""
    g, ob = messing(), []
    ob += [tube('be', [(.5 * math.cos(a), 0, .5 * math.sin(a)), (.22 * math.cos(a), .8, .22 * math.sin(a)), (.34 * math.cos(a), 1.5, .34 * math.sin(a))], .04, g) for a in (0, 2.094, 4.189)] + [reif(.8, .24, .03, g), an(lathe('sc', [(.001, 1.40), (.25, 1.42), (.48, 1.75), (.42, 1.75), (.001, 1.58)], g, 20), (0, 0, 0)), an(lathe('gl', [(.001, 1.70), (.40, 1.66)], tri('glutwand', (.80, .16, .02), rough=1), 14), (0, 0, 0))]
    ob += [tube('ku', [(.42 * math.cos(a), 1.76, .42 * math.sin(a)), (.34 * math.cos(a), 2.05, .34 * math.sin(a)), (0, 2.3, 0)], .03, g) for a in [i * math.pi / 5 for i in range(10)]] + [reif(2.0, .355, .025, g), N.egg((0, 2.38, 0), (.07, .12, .07), g)]
    ob += [tube('ra', [(x, 2.4, 0), (x + .10, 2.75, .05), (x - .06, 3.1, 0), (x + .08, 3.45, -.04)], .022, tri('rauch', (.52, .50, .46), rough=1)) for x in (0, .12)]
    show(ob)


@modell
def filterkrug():
    """Amirs Wasserfilter: ein großer Tropfkrug im Holzgestell, darunter die Auffangschale"""
    m, ob = alt(0, .8), []
    ob += [box('p', (x, 1.35, z), (.13, 2.7, .13), m, .03) for x in (-.62, .62) for z in (-.5, .5)] + [box('q', (0, 1.45, z), (1.4, .12, .12), m, .02) for z in (-.5, .5)] + [box('r', (x, 1.45, 0), (.12, .12, 1.1), m, .02) for x in (-.42, .42)]
    ob += [an(lathe('kr', [(.001, 0), (.12, .08), (.46, .75), (.50, 1.1), (.40, 1.45), (.42, 1.55), (.36, 1.55), (.001, 1.3)], lehm(1.15), 20), (0, 1.15, 0)), N.egg((0, 2.70, 0), (.44, .06, .44), linen()), reif(2.25, .50, .025, tuch(1)), tube('tr', [(0, 1.15, 0), (0, .5, 0)], .016, tri('wasser', (.05, .17, .20), rough=.04)), N.egg((0, .80, 0), (.03, .05, .03), tri('wasser', (.05, .17, .20), rough=.04))]
    ob += [an(lathe('sa', [(.001, 0), (.3, 0), (.5, .42), (.44, .42), (.001, .1)], kachel(0), 20), (0, 0, 0)), an(lathe('wa', [(.001, .34), (.43, .34)], tri('wasser', (.05, .17, .20), rough=.04), 18), (0, 0, 0)), an(lathe('be', [(.001, .02), (.11, 0), (.13, .22), (.11, .22), (.001, .05)], messing(), 12), (.62, 0, .78))]
    show(ob)


@modell
def sternfenster():
    """Rundes Fenster mit achtzackigem Stern aus Holzstäben und blauem Kachelring"""
    m, ob = alt(0, .6), [an(turned(lathe('li', [(.001, 0), (.95, 0), (.95, -.03), (.001, -.03)], tri('abendlicht', (.85, .52, .18), .9, 1.1, rough=1), 28)), (0, 3.2, .04))]
    for d in (0, math.pi / 4):
        p = [(.90 * math.cos(d + i * math.pi / 2), 3.2 + .90 * math.sin(d + i * math.pi / 2), .07) for i in range(5)]
        ob += [tube('st', [p[i], p[i + 1]], .035, m) for i in range(4)]
    ob += [tube('sp', [(0, 3.2, .07), (.92 * math.cos(i * math.pi / 4 + .39), 3.2 + .92 * math.sin(i * math.pi / 4 + .39), .07)], .025, m) for i in range(8)] + [an(turned(lathe('mi', [(.001, .05), (.16, .03), (.18, 0)], messing(), 14)), (0, 3.2, .08))]
    ob += [box('ri', (1.02 * math.cos(a), 3.2 + 1.02 * math.sin(a), .07), (.34, .22, .13), kachel((0, 2)[i % 2]), .02, (0, 0, a - math.pi / 2)) for i, a in enumerate(j * math.pi / 9 for j in range(18))]
    show(ob)


@modell
def suppenfeuer():
    """Kochstelle aus drei Steinen und Lehmrand mit Schmortopf und Spitzhaube, daneben Löffel und Reisig"""
    ob = [an(lathe('ra', [(.95, 0), (1.0, .25), (.80, .32), (.72, .1), (.001, .06)], lehm(.9), 20), (0, 0, 0))] + [N.egg((.5 * math.cos(a), .35, .5 * math.sin(a)), (.20, .28, .20), stein('bruch', .8)) for a in (.5, 2.6, 4.7)] + flame((0, .15, 0), .7, .25, 3, 3)
    ob += [an(lathe('to', [(.001, 0), (.45, 0), (.66, .22), (.62, .24), (.001, .1)], N.clay(), 20), (0, .62, 0)), an(lathe('hu', [(.60, .0), (.50, .14), (.16, .75), (.10, .85), (.15, .98), (.001, 1.02)], N.clay(), 20), (0, .84, 0)), reif(1.02, .49, .03, kachel(0)), reif(1.25, .36, .025, kachel(3))]
    ob += [tube('re', [(.75 + .05 * i, .06 + .07 * (i % 3), .55 + .08 * i), (1.0 + .06 * i, .08 + .05 * (i % 2), -.15 + .1 * i)], .035, alt(0, .9)) for i in range(5)] + [tube('lo', [(-1.0, .03, .75), (-.5, .05, 1.05)], .03, alt(1, .8)), N.egg((-.45, .05, 1.08), (.12, .03, .09), alt(1, .8))]
    show(ob)


@modell
def gewuerztheke():
    """Leylas Theke: vorn offene Kästchen mit bunten Gewürzhügeln, Platte leer (zwei Felder breit)"""
    m, F, ob = alt(0, .7), ((.62, .34, .03), (.50, .07, .03), (.30, .15, .06), (.28, .30, .07), (.60, .46, .16), (.38, .05, .12), (.12, .10, .08), (.55, .20, .04)), []
    ob += [box('ko', (0, 1.1, -.25), (4.5, 2.2, .9), m, .04), box('pl', (0, 2.33, 0), (4.8, .22, 1.6), lehm(1.2), .06), box('so', (0, .10, .1), (4.6, .20, 1.3), m, .03)] + [box('sw', (s * 2.25, 1.15, .2), (.12, 2.1, 1.0), m, .03) for s in (-1, 1)]
    for r in range(2):
        for i in range(4):
            x, y, c = -1.65 + i * 1.1, .42 + r * .85, F[r * 4 + i]
            ob += [box('kb', (x, y, .42), (1.0, .08, .62), m, .01, (.25, 0, 0)), box('kv', (x, y + .08, .72), (1.0, .26, .06), alt(1, .9), .02)] + [box('ks', (x + s * .5, y + .12, .44), (.05, .30, .6), m, .01) for s in (-1, 1)] + [N.egg((x, y + .14, .42), (.44, .24, .27), tri('gw%d%d' % (r, i), c, .75, 1.25, scale=14, rough=1))]
    ob += [box('ka', (-2.1 + i * .467, 2.12, .22), (.40, .16, .04), kachel((3, 1)[i % 2]), .01) for i in range(10)]
    show(ob)


# ---------------------------------------------------------------- Frosthafen: Kiefer, Runen, Felle, Schiffe und Met
def kiefer(k=1.0):
    return wood('kiefer%d' % int(k * 100), (1.12 * k, .98 * k, .80 * k), 0)


def schnee():
    return tri('schafwolle', (.56, .54, .48), .7, 1.15, scale=14, rough=1, bump=.6)


def rune(p, k=1.0, i=0, m=None, rot=0):
    """Eine eingeritzte Rune, aufrecht, k hoch"""
    m = m or tri('runenrot', (.60, .06, .03), rough=.8)
    S = (((0, 0, 0, 1), (0, 1, .35, .75), (0, .7, .35, .45)), ((0, 0, 0, 1), (0, .9, .3, .6), (.3, .6, 0, .35)), ((-.2, 0, -.2, 1), (.2, 0, .2, 1), (-.2, .65, .2, .35)), ((0, 0, 0, 1), (-.3, .7, 0, 1), (.3, .7, 0, 1)), ((-.2, 0, .2, 1), (-.2, 1, .2, 0)), ((0, 0, 0, 1), (-.25, .35, .25, .65)))[i % 6]
    x, y, z = p
    return [tube('ru', [(x + a * k, y + b * k, z), (x + c * k, y + d * k, z)], .035 * k ** .5, m) for a, b, c, d in S]


def drachenkopf(p, k=1.0, s=1, m=None):
    """Geschnitzter Drachenkopf auf geschwungenem Hals, blickt nach s (x-Richtung)"""
    m = m or kiefer(.8); x, y, z = p
    P = lambda a, b: (x + s * a * k, y + b * k, z)
    return [tube('dh', [P(0, 0), P(-.12, .45), P(.02, .9), P(.28, 1.05)], .13 * k, m), N.egg(P(.42, 1.06), (.27 * k, .15 * k, .14 * k), m), tube('do', [P(.45, 1.12), P(.72, 1.14), P(.86, 1.24)], .06 * k, m), tube('du', [P(.40, .98), P(.64, .92), P(.72, .86)], .045 * k, m), tube('dz', [P(.28, 1.18), P(.08, 1.36), P(.02, 1.55)], .04 * k, m)] + [N.egg((x + s * .46 * k, y + 1.14 * k, z + q * .11 * k), (.04 * k, .04 * k, .03 * k), messing()) for q in (-1, 1)] + [tube('dm', [P(-.10 + .03 * i, .25 + .2 * i), P(-.32 + .03 * i, .36 + .2 * i)], .035 * k, m) for i in range(4)]


def fellstueck(w, l, seed=1, m=None):
    """Liegendes Fell mit ausgefranstem Rand, Mitte im Ursprung"""
    m = m or pelz(); q = rnd(seed); ph = 6.28 * q.random()
    def f(u, v):
        a, r = u * 2 * math.pi, v * (1 + .10 * math.sin(7 * u * 2 * math.pi + ph) + .06 * math.sin(13 * u * 2 * math.pi))
        return (w / 2 * r * math.cos(a), .06 * (1 - v ** 3) + .02, l / 2 * r * math.sin(a))
    return grid('fs', f, 30, 5, m)


@modell
def hochsitz():
    """Hochsitz der Jarl: breiter Stuhl mit Drachenköpfen, Runen und Bärenfell auf einem Podest"""
    m, ob = kiefer(.9), []
    ob += [box('po', (0, .17, .3), (4.2, .34, 3.2), kiefer(.7), .05), box('si', (0, 1.05, 0), (2.3, .24, 1.5), m, .05), box('le', (0, 2.5, -.72), (2.3, 2.9, .18), m, .05)] + [box('be', (s * 1.12, 1.3, z), (.26, 2.0 if z > 0 else 2.6, .26), kiefer(.7), .05) for s in (-1, 1) for z in (.62, -.68)]
    ob += [box('ar', (s * 1.12, 2.0, -.02), (.28, .2, 1.5), m, .05) for s in (-1, 1)] + [o for s in (-1, 1) for o in drachenkopf((s * 1.05, 3.7, -.72), 1.15, s)] + [o for i in range(5) for o in rune((-.8 + i * .4, 3.15, -.61), .42, i)]
    ob += [box('kn', (0, 2.95, -.62), (1.9, .05, .04), messing(), 0), an(fellstueck(2.2, 1.7, 3, pelz((.12, .07, .04))), (0, 1.17, .05)), group([fellstueck(1.9, 2.0, 4, pelz((.12, .07, .04)))], (0, 2.0, -.58), (math.pi / 2 - .05, 0, 0), 1), an(fellstueck(2.6, 1.5, 5, pelz((.30, .29, .28))), (0, .35, 1.1))]
    ob += schild((-1.55, 1.05, .95), .62, (.10, .16, .30), (-.25, .2, 0))
    show(ob)


@modell
def langfeuer():
    """Langes Hallenfeuer in einer Steinrinne, drei Felder lang, mit Kessel und Brotspießen"""
    q, ob = rnd(6), [box('bo', (0, .06, 0), (6.6, .12, 1.3), ruß(), .02)]
    ob += [box('st', (-3.2 + i * .58, .22, s * .78), (.54, .40 + .12 * q.random(), .36), stein('bruch', .9), .08, (0, .1 * q.normal(), 0)) for i in range(12) for s in (-1, 1)] + [box('se', (s * 3.45, .22, -.4 + i * .8), (.34, .44, .74), stein('bruch', .9), .08) for s in (-1, 1) for i in range(2)]
    for i, x in enumerate((-2.3, -.9, .7, 2.2)):
        ob += glut((x, .12, 0), .55, 9) + [tube('sc', [(x - .55, .2, -.25 + .2 * (i % 2)), (x + .55, .28, .2 - .2 * (i % 2))], .10, rinde(.7)), tube('s2', [(x - .5, .25, .3), (x + .45, .38, -.25)], .09, rinde(.6))] + flame((x, .32, 0), 1.0 + .25 * (i % 2), .36, i + 1, 2)
    ob += [tube('ga', [(x, 0, z), (x, 2.5, 0)], .05, iron()) for x in (-.6, 2.0) for z in (-.95, .95)] + [tube('qu', [(-.8, 2.5, 0), (2.2, 2.5, 0)], .05, iron()), tube('kt', [(.7, 2.5, 0), (.7, 1.95, 0)], .025, iron()), an(lathe('ke', [(.001, 1.05), (.35, 1.08), (.52, 1.35), (.48, 1.7), (.54, 1.75), (.44, 1.74), (.001, 1.62)], iron(), 18), (.7, .1, 0)), tube('bu', [(.2, 1.82, 0), (.7, 2.1, 0), (1.2, 1.82, 0)], .025, iron())]
    ob += [o for i, x in enumerate((-2.9, -1.6)) for o in (tube('sp', [(x, .35, .95), (x + .1, 1.1, .3)], .025, kern()), N.egg((x + .09, 1.02, .36), (.13, .2, .11), tri('fladen', (.62, .42, .20), .7, 1.2, scale=5, rough=1)))]
    show(ob)


@modell
def mettafel():
    """Lange Hallentafel, drei Felder: halber Keiler, Trinkhörner, Brot und Kerze"""
    m, ob = kiefer(), [box('pl', (0, 1.5, 0), (7.0, .2, 1.9), kiefer(1.1), .05)]
    ob += [box('bo', (x, .75, 0), (.22, 1.4, 1.3), m, .05) for x in (-2.9, 0, 2.9)] + [box('ri', (0, .55, 0), (6.0, .16, .2), m, .03)]
    br = tri('braten', (.34, .13, .04), .7, 1.3, scale=5, rough=.45)
    ob += [box('br', (0, 1.64, 0), (1.9, .08, 1.0), kern(), .03), N.egg((0, 1.95, 0), (.72, .34, .38), br), N.egg((.78, 1.95, 0), (.28, .24, .24), br), N.egg((1.03, 1.90, 0), (.12, .10, .11), br)] + [tube('ha', [(.98, 1.86, s * .1), (1.1, 1.92, s * .17), (1.08, 2.06, s * .17)], .025, linen()) for s in (-1, 1)] + [N.egg((x, 1.76, s * .3), (.13, .14, .12), br) for x in (-.5, .45) for s in (-1, 1)]
    for x, z, s in ((-2.7, .45, 1), (-1.6, -.45, -1), (1.9, .5, 1), (2.9, -.4, -1)):
        ob += [tube('ho', [(x, 2.02, z), (x + .05 * s, 1.78, z), (x + .25 * s, 1.68, z), (x + .5 * s, 1.72, z)], .09, tri('horn', (.42, .32, .20), .6, 1.3, rough=.4)), an(lathe('hr', [(.11, 0), (.12, .06), (.10, .07), (.001, .03)], messing(), 12), (x, 2.0, z)), reif(1.64, .12, .025, iron(), x + .12 * s, z)]
    ob += [N.egg((-2.1, 1.74, .1), (.32, .18, .22), tri('brot', (.40, .22, .08), .7, 1.2, scale=5)), N.egg((2.35, 1.66, .1), (.30, .06, .24), linen())] + [N.egg((2.2 + .15 * i, 1.74, .05 + .1 * (i % 2)), (.08, .08, .08), tri('preisel', (.38, .03, .03), rough=.3)) for i in range(3)]
    ob += [an(lathe('ke', [(.001, 0), (.16, 0), (.13, .08), (.07, .1), (.07, .45), (.001, .45)], tri('wachs', (.62, .54, .36), rough=.5), 10), (-3.2, 1.6, -.3))] + flame((-3.2, 2.05, -.3), .22, .05, 1, 1)
    show(ob)


@modell
def metlager():
    """Zwei liegende Metfässer auf einem Bock, Trinkhörner am Haken, Schöpfeimer (zwei Felder breit)"""
    ob = [box('bk', (0, .3, z), (4.2, .22, .22), kiefer(.8), .04) for z in (-.5, .4)] + [box('kl', (x, .5, z), (.3, .28, .22), kiefer(.8), .04, (0, 0, .5 * s)) for x, s in ((-1.9, -1), (-.15, 1), (.15, -1), (1.9, 1)) for z in (-.5, .4)]
    ob += fass((-1.02, 1.25, -.05), .82, 1.5, (0, 0, 0)) + fass((1.02, 1.25, -.05), .82, 1.5, (0, 0, 0))
    ob += [box('ho', (0, 3.0, -.85), (3.6, .28, .12), kiefer(), .03)] + [o for i, x in enumerate((-1.4, -.5, .45, 1.35)) for o in (tube('ri', [(x, 3.0, -.76), (x, 2.75, -.72)], .02, leather('riemen', (.20, .09, .04))), tube('hr', [(x - .2, 2.72, -.70), (x + .05, 2.58, -.68), (x + .28, 2.68, -.66)], .085, tri('horn', (.42, .32, .20), .6, 1.3, rough=.4)), N.egg((x - .22, 2.73, -.70), (.05, .11, .11), messing()))]
    ob += [an(lathe('ei', [(.001, 0), (.27, 0), (.33, .5), (.29, .5), (.001, .4)], kiefer(), 14), (0, 0, .95)), reif(.15, .30, .03, iron(), 0, .95), reif(.4, .33, .03, iron(), 0, .95)] + [o for s in (-1, 1) for o in rune((s * 1.02, 1.1, .80), .4, 1 + s)]
    show(ob)


@modell
def schildwand():
    """Sechs bemalte Rundschilde in zwei Reihen mit gekreuzten Äxten, für die Wand (zwei Felder breit)"""
    ob = [box('la', (0, y, .05), (4.6, .14, .1), kiefer(.7), .02) for y in (2.4, 3.6)]
    for i, c in enumerate(((.30, .06, .05), (.10, .16, .30), (.42, .30, .08), (.12, .24, .12), (.36, .34, .30), (.26, .10, .05))):
        ob += schild((-1.45 + 1.45 * (i % 3), 2.45 + 1.2 * (i // 3), .16), .56, c)
    for s in (-1, 1):
        ob += [tube('st', [(s * -2.15, 2.0, .2), (s * -1.0 - s * 1.0, 4.1, .2)], .045, kern()), prism('bl', [(0, -.18), (.35, -.34), (.42, 0), (.35, .30), (0, .12)], .05, iron(), .01)]; ob[-1].location = (s * -2.0, 3.85, .18)
    show(ob)


@modell
def schiffsmodell():
    """Geschnitztes Langschiff mit gestreiftem Segel und Schilden auf einem Ständer"""
    m, ob = kiefer(), [box('ti', (0, .6, 0), (2.0, 1.2, .9), kiefer(.7), .05)] + [o for i in range(4) for o in rune((-.7 + i * .46, .4, .47), .45, i + 1)] + [box('bo', (x, 1.35, 0), (.12, .4, .5), kiefer(.8), .03) for x in (-.5, .5)]
    def f(u, v):
        x = (u - .5) * 2.4; b = .32 * (1 - (abs(x) / 1.2) ** 2.5) + .01; a = (v - .5) * math.pi
        return (x, 1.78 - .30 * math.cos(a) * (1 - (abs(x) / 1.2) ** 3) + .55 * (abs(x) / 1.2) ** 4, b * math.sin(a))
    ob += [grid('ru', f, 22, 10, m), box('de', (0, 1.74, 0), (1.7, .03, .5), kern(), .0)] + drachenkopf((1.15, 2.25, 0), .55, 1, m) + [tube('he', [(-1.15, 2.2, 0), (-1.28, 2.6, 0), (-1.12, 2.85, 0), (-1.0, 2.72, 0)], .05, m), tube('ma', [(0, 1.7, 0), (0, 3.7, 0)], .04, kern()), tube('ra', [(0, 3.5, -.75), (0, 3.5, .75)], .03, kern())]
    for i in range(6):
        ob.append(grid('se', lambda u, v, i=i: (.05 + .28 * math.sin(v * math.pi) + .02, 3.48 - v * 1.25, -.72 + (i + u) * .24), 2, 8, linen() if i % 2 else tri('segelrot', (.36, .05, .04), rough=.9)))
    ob += [an(turned(lathe('sc', [(.001, .03), (.11, .02), (.12, 0)], tuch(i % 4), 10)), (-.75 + i * .25, 1.80, .30 - .1 * (abs(i - 3) / 3) ** 2)) for i in range(7)] + [tube('ta', [(0, 3.68, 0), (s * 1.1, 2.2, 0)], .01, linen()) for s in (-1, 1)]
    show(ob)


@modell
def runenstein():
    """Aufrechter Runenstein mit Schlangenband, Kerzen und Opfergaben davor"""
    ob = [box('st', (0, 1.5, 0), (1.5, 3.0, .55), stein('bruch', 1.0), .25), N.egg((0, 2.9, 0), (.72, .55, .27), stein('bruch', 1.0)), box('so', (0, .12, .1), (2.1, .25, 1.3), stein('bruch', .8), .08)]
    r = tri('runenrot', (.60, .06, .03), rough=.8)
    ob += [tube('sl', [(.58 * math.cos(a) * (1 - .0 * i), 1.75 + 1.15 * math.sin(a), .29) for i, a in enumerate(-1.3 + j * .30 for j in range(19))], .05, r), N.egg((.35, .62, .30), (.14, .09, .04), r)] + [o for i in range(5) for o in rune((-.12 + .18 * (i % 2), 1.0 + i * .36, .29), .30, i, r)]
    ob += [o for x, h in ((-.75, .35), (.72, .28), (-.5, .2)) for o in [an(lathe('ke', [(.001, 0), (.09, 0), (.08, h), (.001, h)], tri('wachs', (.62, .54, .36), rough=.5), 10), (x, .24, .55))] + flame((x, .24 + h, .55), .2, .045, 1, 1)]
    ob += [an(lathe('sc', [(.001, 0), (.15, 0), (.28, .12), (.24, .12), (.001, .05)], iron(), 14), (.15, .24, .55))] + [N.egg((.05 + .1 * i, .37, .5 + .08 * (i % 2)), (.07, .06, .06), tri('bernstein', (.55, .26, .04), rough=.15)) for i in range(3)]
    show(ob)


@modell
def drachenbett():
    """Bett wie ein kleines Langschiff: geschwungene Borde, Drachenköpfe, dicke Felle (zwei Felder lang)"""
    m, ob = kiefer(), [box('ra', (0, .5, 0), (2.0, .5, 4.3), kiefer(.8), .05), pil((0, .9, 0), (1.95, .4, 4.2), linen(), 6), pil((0, 1.25, -1.6), (1.6, .36, .8), linen(), 4)]
    for s in (-1, 1):
        ob += [grid('bo', lambda u, v, s=s: (s * (1.06 + .05 * v), .25 + v * (.75 + .55 * abs(2 * u - 1) ** 3), (u - .5) * 4.6), 18, 3, m), box('bd', (s * 1.05, .6, 0), (.08, .8, 4.4), m, .03)]
    ob += [box('kt', (0, 1.25, -2.2), (2.2, 2.3, .16), m, .06), box('ft', (0, .8, 2.2), (2.2, 1.1, .16), m, .06)] + [o for s in (-1, 1) for o in drachenkopf((s * .95, 2.25, -2.2), .9, s, m)] + [o for i in range(4) for o in rune((-.6 + i * .4, 1.75, -2.1), .4, i + 2)]
    ob += [pil((0, 1.16, .55), (2.1, .34, 2.9), cl(1), 7), an(fellstueck(2.5, 2.0, 7, pelz((.30, .29, .28))), (0, 1.34, 1.0))]
    show(ob)


@modell
def kojenbett():
    """Schlafkoje mit Bretterwand, Dach und Vorhang gegen die Kälte (zwei Felder lang)"""
    m, ob = kiefer(.95), [box('ra', (0, .5, 0), (2.2, .7, 4.5), kiefer(.8), .05), pil((0, .98, 0), (2.0, .36, 4.2), schnee(), 6), pil((0, 1.28, -1.6), (1.6, .34, .8), linen(), 4), pil((0, 1.2, .5), (2.1, .32, 3.0), cl(1), 7)]
    ob += [box('pf', (x * 1.05, 1.9, z * 2.2), (.16, 3.8, .16), kiefer(.8), .04) for x in (-1, 1) for z in (-1, 1)] + [box('wb', (1.08, 1.0 + i * .33, 0), (.07, .30, 4.3), m, .02) for i in range(9)] + [box('wk', (0, 1.0 + i * .33, -2.22), (2.0, .30, .07), m, .02) for i in range(9)] + [box('da', (0, 3.85, 0), (2.5, .14, 4.8), kiefer(.8), .04)]
    ob += [grid('vo', lambda u, v: (-1.08 + .06 * math.sin(u * 30), 3.75 - v * 2.7, -2.1 + u * 1.3), 20, 4, cl(2)), tube('st', [(-1.08, 3.72, -2.2), (-1.08, 3.72, 2.2)], .03, iron()), an(fellstueck(2.2, 1.5, 9, pelz((.36, .22, .11))), (0, 1.34, 1.2)), box('bo', (.9, 2.9, -.9), (.35, .06, 1.2), kiefer(), .02)] + [an(lathe('kr', [(.001, 0), (.12, 0), (.15, .25), (.08, .35), (.001, .35)], N.clay(), 10), (.9, 2.93, -1.2))]
    show(ob)


@modell
def fischgestell():
    """Trockengestell mit aufgehängtem Stockfisch, zwei Felder breit"""
    f, ob = tri('stockfisch', (.48, .42, .32), .5, 1.2, scale=6, rough=.6), []
    ob += [tube('be', [(x + s * .1, 0, s * .6), (x - s * .05, 3.9, -s * .1)], .07, kiefer()) for x in (-2.0, 2.0) for s in (-1, 1)] + [tube('st', [(-2.2, y, z), (2.2, y, z)], .05, kiefer(.8)) for y, z in ((3.6, 0), (2.1, .25))]
    for r, (y, z, n) in enumerate(((3.55, 0, 7), (2.05, .25, 6))):
        for i in range(n):
            x = -1.7 + i * 3.4 / (n - 1)
            ob += [tube('fd', [(x, y + .08, z), (x, y - .15, z)], .012, linen()), N.egg((x, y - .62, z), (.16, .48, .07), f, (0, .25 * (-1) ** i, .05 * (-1) ** i)), prism('fl', [(-.16, 0), (.16, 0), (.03, .22), (-.03, .22)], .03, f, 0), N.egg((x + .05, y - .92, z + .06), (.02, .02, .02), ruß())]; ob[-2].location = (x, y - .30, z)
    ob += korb((0, 0, .2), .5, .4) + [N.egg((-.2 + .13 * i, .42 + .04 * (i % 2), .15 + .1 * (i % 2)), (.28, .08, .09), tri('hering', (.26, .32, .36), .6, 1.3, rough=.25), (0, .7 * i, 0)) for i in range(4)]
    show(ob)


@modell
def netzwand():
    """Fischernetz an der Wand mit Korkschwimmern, Seestern und Ruder (zwei Felder breit)"""
    l, ob = tri('netz', (.30, .25, .16), rough=1), [tube('st', [(-2.2, 4.1, .12), (2.2, 4.1, .12)], .05, kiefer())]
    Y = lambda x, t: 4.05 - t * (1.7 + .45 * math.cos(x * .8))
    ob += [tube('n1', [(x + t * d * .9, Y(x, t), .12 + .08 * math.sin(3 * t + x)) for t in (0, .25, .5, .75, 1)], .014, l) for x in [-2 + .28 * i for i in range(15)] for d in (-1, 1)]
    ob += [N.egg((-2 + .5 * i, Y(-2 + .5 * i, 1), .18), (.12, .09, .09), tri('kork', (.44, .26, .12), rough=1)) for i in range(9)] + [tube('ru', [(-1.9, 1.3, .25), (1.3, 3.7, .25)], .05, kern())]
    b = group([box('bl', (0, 0, 0), (.95, .32, .06), kern(), .05)], (1.65, 3.96, .25), (0, 0, math.atan2(2.4, 3.2)), 1); ob.append(b)
    ob += [tube('se', [(-.8, 2.8, .26), (-.8 + .24 * math.cos(a), 2.8 + .24 * math.sin(a), .24)], .05, tri('seestern', (.50, .18, .07), rough=.9)) for a in [i * 1.256 + .3 for i in range(5)]]
    show(ob)


@modell
def bootsbau():
    """Halb geflicktes Ruderboot auf Böcken mit Teertopf und Pinsel (drei Felder lang)"""
    m, ob = kiefer(), [box('bq', (x, .55, 0), (.2, .16, 1.7), kiefer(.8), .03) for x in (-1.9, 1.9)] + [tube('bb', [(x, .5, s * .6), (x + d * .25, 0, s * .8)], .06, kiefer(.8)) for x in (-1.9, 1.9) for s in (-1, 1) for d in (-1, 1)]
    for r in range(4):
        for s in (-1, 1):
            a0, a1 = r * .36, (r + 1) * .36 + .05
            def f(u, v, s=s, a0=a0, a1=a1):
                x = (u - .5) * 6.2; e = (abs(x) / 3.1); b = .95 * (1 - e ** 2.6) + .02; a = a0 + (a1 - a0) * v
                return (x, .68 + 1.0 * (1 - math.cos(a)) * (1 - .0 * e) + .75 * e ** 3.5 * (1 if 1 else 0), s * b * math.sin(a) * 1.05)
            if not (r == 2 and s == 1):
                ob.append(grid('pl', f, 20, 2, kiefer(1.1 if r % 2 else .9)))
    ob += [box('ba', (x, 1.28, 0), (.35, .07, 1.5), kern(), .02) for x in (-1.1, .9)] + [box('ne', (.3, .05 + .07 * i, 1.35), (2.6, .06, .28), kern(), .01, (0, .04 * i, 0)) for i in range(2)]
    ob += [an(lathe('te', [(.001, 0), (.22, 0), (.26, .36), (.22, .36), (.001, .3)], iron(), 12), (-1.5, 0, 1.3)), tube('pi', [(-1.45, .3, 1.3), (-1.2, .8, 1.25)], .03, kern()), tube('hk', [(1.1, 1.36, .1), (1.5, 1.36, .25)], .03, kern()), box('hm', (1.1, 1.38, .1), (.12, .12, .3), iron(), .02)]
    show(ob)


@modell
def harpunen():
    """Ständer mit Harpunen, Angelruten und einer Eisaxt, daneben ein Eimer mit Köderfisch"""
    ob = [box('br', (0, y, -.35), (2.0, .16, .2), kiefer(), .03) for y in (1.0, 2.6)] + [box('pf', (s * .95, 1.5, -.4), (.16, 3.0, .16), kiefer(.8), .03) for s in (-1, 1)] + [box('bo', (0, .08, -.25), (2.1, .16, .7), kiefer(.8), .03)]
    for i, x in enumerate((-.7, -.35)):
        ob += [tube('sp', [(x, .15, -.1), (x, 3.7, -.3)], .035, kern()), prism('sz', [(-.10, 0), (0, .08), (.10, 0), (0, .48)], .03, iron(), 0), tube('se', [(x, 3.4, -.25), (x + .15, 2.4, -.1), (x, 1.5, -.15)], .015, linen())]; ob[-2].location = (x, 3.65, -.3)
    ob += [tube('an', [(x, .15, -.1), (x + .1, 2.8, -.25), (x + .35, 4.2, -.05)], .025, rinde()) for x in (.05, .25)] + [tube('ax', [(.65, .15, -.1), (.65, 2.3, -.25)], .04, kern()), prism('bl', [(-.38, .05), (-.1, -.12), (.3, -.02), (-.1, .14)], .07, iron(), .01)]; ob[-1].location = (.65, 2.25, -.25)
    ob += [an(lathe('ei', [(.001, 0), (.27, 0), (.33, .5), (.29, .5), (.001, .4)], kiefer(), 14), (.45, 0, .6)), reif(.38, .33, .025, iron(), .45, .6)] + [N.egg((.35 + .1 * i, .52, .55 + .1 * (i % 2)), (.05, .18, .06), tri('hering', (.26, .32, .36), .6, 1.3, rough=.25), (.3 * i, 0, .3)) for i in range(3)]
    show(ob)


@modell
def pelzstaender():
    """Svens Pelzständer: Fuchs, Bär, Schneehase und Wolf über einer Stange, darunter Pelzmützen (zwei Felder breit)"""
    ob = [tube('pf', [(s * 2.05, 0, 0), (s * 2.05, 2.9, 0)], .08, kiefer(.8)) for s in (-1, 1)] + [box('fu', (s * 2.05, .07, 0), (.3, .14, 1.3), kiefer(.8), .04) for s in (-1, 1)] + [tube('st', [(-2.2, 2.8, 0), (2.2, 2.8, 0)], .06, kiefer())]
    for i, (c, l) in enumerate((((.42, .17, .05), 1.5), ((.12, .07, .04), 2.0), ((.56, .54, .50), 1.3), ((.28, .27, .27), 1.8))):
        x = -1.5 + i
        ob.append(grid('fe', lambda u, v, x=x, l=l, i=i: (x + (u - .5) * (.85 + .12 * math.sin(v * 9 + i)) * (1 - .25 * abs(2 * v - 1) ** 6), 2.88 - abs(2 * v - 1) * l + .04 * math.sin(u * 9), (2 * v - 1) * .22 + .05 * math.sin(u * 6 + i)), 8, 16, pelz(c)))
        if i in (0, 3):
            ob += [tube('sw', [(x, 2.88 - l, .25), (x + .05, 2.5 - l, .32), (x + .15, 2.2 - l + .1, .30)], .09, pelz(c)), N.egg((x + .16, 2.22 - l + .05, .30), (.09, .14, .09), schnee() if i == 0 else pelz(c))]
    ob += [box('br', (0, .25, .1), (3.9, .1, .9), kiefer(), .03)] + [o for i, x in enumerate((-1.1, -.1, 1.0)) for o in (an(lathe('mu', [(.33, .0), (.36, .1), (.30, .22)], pelz(((.42, .17, .05), (.56, .54, .50), (.12, .07, .04))[i]), 14), (x, .30, .15)), N.egg((x, .50, .15), (.28, .20, .28), leather('muetze', (.24, .12, .06))))]
    show(ob)


@modell
def pinguin():
    """Svens ganzer Stolz: ein ausgestopfter Pinguin mit Schal auf einer Eisscholle"""
    s, w, g, ob = tri('pingu', (.05, .06, .08), .7, 1.3, rough=.5), tri('pinguw', (.60, .58, .52), .85, 1.1, rough=.9), tri('gelb', (.56, .34, .05)), []
    ob += [box('so', (0, .2, 0), (1.5, .4, 1.3), kiefer(.7), .05), an(lathe('ei', [(.001, .2), (.55, .18), (.66, 0), (.001, 0)], tri('eis', (.44, .56, .62), .8, 1.1, rough=.15), 9), (0, .4, 0))]
    ob += [N.egg((0, 1.42, 0), (.44, .84, .40), s), N.egg((0, 1.34, .10), (.36, .72, .34), w), N.egg((0, 2.32, .02), (.27, .29, .27), s), N.egg((0, 2.28, .31), (.05, .05, .17), tri('schnabel', (.10, .09, .07), rough=.3))] + [N.egg((q * .22, 2.26, .10), (.08, .14, .11), g) for q in (-1, 1)] + [N.egg((q * .11, 2.38, .24), (.035, .035, .03), linen()) for q in (-1, 1)] + [N.egg((q * .47, 1.45, .0), (.07, .52, .19), s, (0, 0, q * .22)) for q in (-1, 1)] + [N.egg((q * .18, .63, .22), (.14, .05, .22), g) for q in (-1, 1)]
    ob += [reif(1.98, .25, .09, tuch(0), 0, .03), box('sc', (.18, 1.65, .40), (.17, .65, .05), tuch(0), .02, (-.1, 0, .1))]
    show(ob)


@modell
def handelstisch():
    """Ladentisch aus Kisten und einer Schiffsplanke: Felle, Heiltränke, Silberwaage, Walrosszahn (drei Felder breit)"""
    ob = [box('pl', (0, 2.25, 0), (7.1, .2, 1.6), kiefer(1.1), .05)] + [box('ki', (x, 1.07, 0), (1.7, 2.14, 1.3), kiefer(.85), .04) for x in (-2.4, 0, 2.4)] + [box('le', (x, y, .66), (1.7, .16, .05), kiefer(.6), .01) for x in (-2.4, 0, 2.4) for y in (.2, 1.95)] + [o for i, x in enumerate((-2.4, 0, 2.4)) for o in rune((x, .7, .68), .75, i, tri('russrune', (.06, .04, .03)))]
    ob += [an(fellstueck(1.5, 1.2, 3 + i, pelz(c)), (-2.6, 2.35 + .07 * i, 0)) for i, c in enumerate(((.12, .07, .04), (.42, .17, .05), (.56, .54, .50)))]
    ob += [o for i in range(5) for o in phiole((-.9 + .32 * i, 2.35, -.35 + .15 * (i % 2)), i % 3, 1.15)]
    si = tri('silber', (.50, .50, .48), rough=.18)
    ob += [tube('ws', [(1.3, 2.35, 0), (1.3, 3.3, 0)], .03, si), tube('wb', [(.85, 3.2, 0), (1.75, 3.25, 0)], .025, si)] + [o for x, y in ((.85, 2.65), (1.75, 2.72)) for o in [an(lathe('ws', [(.001, 0), (.18, .03), (.22, .08), (.001, .04)], si, 12), (x, y, 0))] + [tube('wf', [(x, 3.22, 0), (x + d * .18, y + .07, 0)], .008, si) for d in (-1, 1)]]
    ob += [tube('wz', [(2.4, 2.42, .2), (2.9, 2.46, .1), (3.3, 2.62, .15)], .08, linen()), box('bu', (2.7, 2.38, -.35), (.7, .07, .5), leather('buch', (.20, .07, .04)), .01, (0, .2, 0))] + muenzen((1.9, 2.35, .45), 6)
    show(ob)


@modell
def schlitten():
    """Bepackter Transportschlitten mit Kufen, Fellen, Fass und Seil (zwei Felder lang)"""
    ob = [tube('ku', [(s * .65, .08, -2.1), (s * .65, .08, 1.5), (s * .65, .35, 2.1), (s * .65, .85, 2.3)], .07, kiefer(.8)) for s in (-1, 1)] + [box('st', (s * .65, .35, z), (.12, .5, .14), kiefer(), .02) for s in (-1, 1) for z in (-1.6, -.3, 1.1)] + [box('br', (-.55 + i * .275, .64, -.2), (.25, .08, 3.7), kiefer(1.0 if i % 2 else 1.15), .02) for i in range(5)] + [tube('qu', [(-.65, .85, 2.3), (.65, .85, 2.3)], .05, kiefer())]
    ob += fass((0, 1.22, -1.1), .5, 1.1, (0, 0, math.pi / 2)) + [box('ki', (0, 1.0, .3), (1.1, .65, .9), kiefer(.85), .03), an(fellstueck(1.5, 1.4, 4, pelz((.28, .27, .27))), (0, 1.33, .3)), tube('ro', [(-.4, .82, 1.2), (.4, .82, 1.2)], .17, tuch(3)), tube('se', [(-.72, .7, .3), (-.6, 1.36, .3), (.6, 1.36, .3), (.72, .7, .3)], .03, linen()), tube('zs', [(.5, .85, 2.3), (.9, .2, 2.5), (.3, .04, 2.4), (-.4, .04, 2.5)], .03, linen())]
    show(ob)


@modell
def schneeschuhe():
    """Schneeschuhe und Skier an der Wand, dazu ein Eisbärenschädel"""
    l, ob = leather('riemen', (.20, .09, .04)), []
    for s in (-1, 1):
        ob += [tube('ra', [(s * .5 + .30 * math.sin(a), 3.1 + .75 * math.cos(a) * (1 if math.cos(a) > 0 else 1.25), .1) for a in [i * math.pi / 8 for i in range(17)]], .035, kiefer())] + [tube('ge', [(s * .5 - .27, 2.7 + i * .18, .1), (s * .5 + .27, 2.85 + i * .18, .1)], .012, l) for i in range(5)] + [tube('g2', [(s * .5 + .27, 2.7 + i * .18, .1), (s * .5 - .27, 2.85 + i * .18, .1)], .012, l) for i in range(5)]
        ob += [tube('sk', [(s * 1.05, .9, .12), (s * 1.1, 3.9, .1), (s * 1.1, 4.25, .2)], .055, kiefer(.9))]
    b = tri('knochen', (.56, .50, .38), .8, 1.1, rough=.7)
    ob += [N.egg((0, 4.25, .2), (.25, .22, .22), b), N.egg((0, 4.1, .42), (.15, .12, .2), b)] + [N.egg((s * .11, 4.27, .38), (.05, .055, .04), ruß()) for s in (-1, 1)] + [tube('za', [(s * .07, 4.05, .58), (s * .07, 3.92, .60)], .018, b) for s in (-1, 1)]
    show(ob)


@modell
def bogenbank():
    """Werkbank des Jägers: halb fertiger Bogen im Spanner, Pfeile, Federn und Messer (zwei Felder breit)"""
    ob = [box('pl', (0, 1.5, 0), (4.5, .2, 1.4), kiefer(), .04)] + [box('be', (x, .7, z), (.24, 1.4, .24), kiefer(.8), .04) for x in (-2.0, 2.0) for z in (-.5, .5)] + [box('ab', (0, .45, 0), (4.0, .1, 1.1), kiefer(.9), .03)]
    ob += [box('bl', (-.7, 1.72, -.2), (.35, .25, .35), kiefer(.7), .04), tube('bo', [(-2.0, 2.35, -.2), (-1.5, 2.0, -.2), (-.7, 1.88, -.2), (.1, 2.0, -.2), (.6, 2.35, -.2)], .06, kern()), tube('sn', [(-2.0, 2.35, -.2), (.6, 2.35, -.2)], .010, linen())]
    for i in range(5):
        z = .05 + .1 * i
        ob += [tube('pf', [(.5, 1.64, z), (1.75, 1.64, z + .05)], .018, kern()), box('fe', (.62, 1.68, z), (.22, .09, .01), tuch(i % 3), 0), N.egg((1.8, 1.64, z + .05), (.07, .03, .03), iron())]
    ob += [box('me', (-.6, 1.62, .4), (.45, .03, .08), iron(), .01), box('mg', (-.95, 1.63, .4), (.25, .06, .08), kiefer(.6), .02)] + [N.egg((-1.6 + .12 * i, 1.63, .35 + .07 * (i % 2)), (.03, .012, .16), linen(), (0, .4 * i, 0)) for i in range(4)] + [N.egg((x, 1.61, .1), (.05, .012, .03), kern()) for x in (-.3, -.1, .1, .25)]
    ob += korb((-1.3, .5, 0), .4, .45) + [tube('ro', [(-1.3 + .06 * i, .6, .05 * (i % 3)), (-1.35 + .1 * i, 1.35, .08 * (i % 3))], .025, rinde()) for i in range(-2, 3)] + [an(fellstueck(1.5, 1.0, 8, pelz((.42, .17, .05))), (1.0, .5, 0))]
    show(ob)


@modell
def leier():
    """Ylvas große Harfe mit Rabenkopf, daneben Hocker mit Fell"""
    m, ob = kiefer(.9), []
    ob += [box('fu', (-.1, .1, 0), (1.5, .2, .7), kiefer(.7), .05), tube('kl', [(-.6, .2, 0), (-.35, 1.3, 0), (.1, 2.9, 0)], .16, m), tube('ha', [(.1, 2.9, 0), (-.25, 3.35, 0), (-.8, 3.1, 0), (-1.2, 3.35, 0)], .11, m), tube('sa', [(-.6, .25, 0), (-1.15, 1.6, 0), (-1.2, 3.3, 0)], .08, m), N.egg((-1.3, 3.5, 0), (.20, .16, .13), ruß()), tube('sn', [(-1.42, 3.5, 0), (-1.68, 3.44, 0)], .045, ruß()), N.egg((-1.38, 3.55, .11), (.03, .03, .02), messing())]
    ob += [tube('st', [(-.52 + i * .068, .55 + i * .27, 0), (-1.02 + i * .11 , (2.95 + .05 * i) if i < 6 else 3.15, 0)], .010, messing()) for i in range(9)] + [o for i in range(3) for o in rune((-.42 + .18 * i, .75 + i * .65, .17), .3, i)]
    ob += [box('ho', (.75, .75, .55), (.75, .12, .7), m, .04)] + [tube('hb', [(.75 + x * .26, .7, .55 + z * .24), (.75 + x * .34, 0, .55 + z * .3)], .05, m) for x in (-1, 1) for z in (-1, 1)] + [an(fellstueck(.95, .9, 6, schnee()), (.75, .81, .55))]
    show(ob)


@modell
def runenpult():
    """Schreibpult der Skaldin: Runenhölzer, Birkenrinde, Tintenhorn und Rabenfedern (zwei Felder breit)"""
    b, ob = tri('birke', (.56, .46, .32), .8, 1.1, scale=7, rough=.9), [box('pl', (0, 1.6, .05), (4.3, .14, 1.4), kiefer(), .04, (.12, 0, 0))] + [box('wa', (x, .78, 0), (.18, 1.56, 1.1), kiefer(.8), .05) for x in (-1.9, 1.9)] + [box('fa', (0, .6, 0), (3.7, .1, 1.0), kiefer(.9), .03)]
    for i, (x, z) in enumerate(((-1.6, .1), (-1.15, .25), (1.2, .0), (1.6, .2))):
        g = group([box('ho', (0, 0, 0), (.34, .06, .95), b, .03)] + [o for j in range(3) for o in []], (x, 1.74 - .11 * z, z), (.12, .1 * (-1) ** i, 0), 1); ob.append(g)
        ob.append(group(rune((0, -.35, .04), .7, i), (x, 1.74 - .11 * z, z), (-math.pi / 2 + .12, 0, .1 * (-1) ** i), 1))
    ob += [box('bi', (0, 1.72, .1), (1.5, .025, .95), b, 0, (.12, .05, 0))] + [box('ze', (-.05 + .03 * (i % 2), 1.76 - .1 * (-.2 + .13 * i), -.2 + .13 * i), (1.1 - .15 * (i % 3), .012, .03), ruß(), 0, (.12, .05, 0)) for i in range(5)] + [tube('ho', [(.95, 1.74, -.4), (1.0, 2.0, -.4)], .08, tri('horn', (.42, .32, .20), .6, 1.3, rough=.4)), N.egg((1.05, 2.35, -.42), (.03, .36, .09), ruß(), (0, .4, -.2))]
    ob += [tube('ro', [(-1.5 + .3 * i, .78 + .17 * (i % 2), -.3), (-1.5 + .3 * i, .78 + .17 * (i % 2), .35)], .12, b) for i in range(6)] + [box('ki', (1.1, .88, 0), (.8, .45, .7), kiefer(.6), .03)]
    ob += [an(lathe('ke', [(.001, 0), (.09, 0), (.08, .35), (.001, .35)], tri('wachs', (.62, .54, .36), rough=.5), 10), (-.95, 1.72, -.42))] + flame((-.95, 2.07, -.42), .2, .045, 1, 1)
    show(ob)


@modell
def sagatuch():
    """Langer Wandbehang mit der Sage vom Drachen: Schiffe, Krieger, Sonne und Wolf (drei Felder breit)"""
    ob = [box('tu', (0, 3.2, .03), (6.8, 1.5, .03), linen(), 0), tube('st', [(-3.6, 3.98, .06), (3.6, 3.98, .06)], .05, kiefer())] + [box('ra', (0, y, .05), (6.8, .14, .02), cl(1), 0) for y in (2.52, 3.88)] + [box('zk', (-3.3 + i * .3, y, .065), (.12, .08, .01), messing(), 0) for i in range(23) for y in (2.52, 3.88)]
    f = [tuch(i) for i in range(5)]
    def fl(pts, x, y, m):
        q = prism('fi', pts, .015, m, 0); q.location = (x, y, .06); ob.append(q)
    for x in (-2.7, -1.5):
        fl([(-.45, .22), (-.3, 0), (.3, 0), (.45, .22), (.5, .42), (.38, .26), (-.38, .26), (-.5, .42)], x, 2.75, kiefer(.7)); fl([(-.28, 0), (.28, 0), (.22, .42), (-.22, .42)], x, 3.1, f[0]); ob.append(box('ma', (x, 3.2, .055), (.03, .55, .01), ruß(), 0))
    for i, x in enumerate((-.6, -.2, .2)):
        fl([(-.10, 0), (.10, 0), (.07, .42), (-.07, .42)], x, 2.75, f[(i + 1) % 5]); ob += [N.egg((x, 3.26, .07), (.065, .08, .02), linen(), (0, 0, 0)), N.egg((x, 3.31, .075), (.075, .05, .02), iron()), box('sp', (x + .14, 3.15, .065), (.02, .85, .01), ruß(), 0)]; ob.append(N.egg((x - .08, 2.98, .08), (.10, .10, .015), messing()))
    ob += [tube('dr', [(.85 + .22 * i, 2.95 + .22 * math.sin(i * 1.15), .08) for i in range(11)], .07, f[4]), N.egg((3.12, 3.05, .09), (.17, .10, .04), f[4])] + [tube('fe', [(.75, 3.0, .08), (.5, 3.1 + .1 * i, .08)], .025, f[2]) for i in range(-1, 2)]
    fl([(0, 0), (.5, .55), (.55, .2), (.9, .45), (.8, 0)], 1.35, 3.1, f[4])
    ob += [an(turned(lathe('so', [(.001, .03), (.2, .02), (.21, 0)], messing(), 14)), (-2.1, 3.62, .05))] + [tube('fr', [(-3.35 + i * .2, 2.46, .04), (-3.35 + i * .2, 2.28, .05)], .015, linen()) for i in range(34)]
    show(ob)


@modell
def hackklotz():
    """Hackklotz mit steckender Axt, gespaltenen Scheiten und Spänen"""
    q, ob = rnd(4), [group(scheibe(.55, .9, 0, 3), (-.2, 0, 0), (0, 0, 0), 1)]
    ob += [tube('st', [(-.17, 1.06, .0), (.75, 1.62, .25)], .05, kern())]
    a = prism('bl', [(-.12, .16), (.12, .16), (.22, -.28), (-.22, -.28)], .10, iron(), .02); a.location = (-.17, 1.02, 0); a.rotation_euler = (0, 1.2, .1); ob.append(a)
    for i in range(7):
        x, z, r = ((.75, -.5, .3), (1.0, -.25, .9), (.7, .55, 2.0), (-.9, .7, .2), (-.5, .95, 1.2), (.85, -.4, .6), (.2, .95, 2.6))[i]
        s = prism('sc', [(-.16, 0), (.16, 0), (0, .24)], .85, kern() if i % 2 else rinde(), .01); s.location = (x, .01 + (.24 if i == 5 else 0), z); s.rotation_euler = (0, r, 0); ob.append(s)
    ob += [box('sp', (1.3 * q.random() - .6, .02, 1.5 * q.random() - .6), (.12, .02, .06), kern(), 0, (0, 3 * q.random(), 0)) for i in range(14)]
    show(ob)


@modell
def stammbank():
    """Sitzbank aus einem halben Baumstamm mit Schaffell, zwei Felder breit"""
    ob = [tube('st', [(-2.1, .62, 0), (0, .60, 0), (2.1, .62, 0)], .42, rinde()), box('si', (0, .93, 0), (4.1, .16, .78), kern(), .04)] + [tube('be', [(x, .5, z * .25), (x * 1.06, 0, z * .5)], .09, rinde(.8)) for x in (-1.5, 1.5) for z in (-1, 1)] + [an(fellstueck(1.5, 1.1, 5, schnee()), (-.8, 1.0, .05))] + humpen((1.3, 1.01, .05))
    show(ob)


@modell
def segelnaehen():
    """Freyas Traum: ein rot-weißes Segel auf dem Nährahmen mit Garnrollen und einer kleinen Seekarte (drei Felder breit)"""
    r, ob = tri('segelrot', (.36, .05, .04), rough=.9), [box('pf', (s * 3.1, 1.9, -.3), (.18, 3.8, .18), kiefer(.8), .04) for s in (-1, 1)] + [box('fu', (s * 3.1, .08, -.1), (.3, .16, 1.5), kiefer(.8), .04) for s in (-1, 1)] + [tube('st', [(-3.3, 3.7, -.3), (3.3, 3.7, -.3)], .07, kiefer())]
    for i in range(7):
        h = 3.0 if i < 5 else 2.1
        ob.append(grid('se', lambda u, v, i=i, h=h: (-2.8 + (i + u) * .8, 3.65 - v * h, -.28 + .12 * math.sin((i + u) * 2.1) * v + .5 * max(0, v - .8) * 5 * .2), 4, 8, r if i % 2 else linen()))
    ob += [tube('fa', [(1.3, 1.1, -.1), (1.6, .8, .3), (1.9, .9, .6)], .012, linen()), N.egg((1.3, 1.12, -.1), (.02, .12, .02), iron(), (0, 0, .5))] + [N.egg((-.35 + .4 * i, .16, .75), (.14, .15, .14), (linen(), r, tuch(1))[i]) for i in range(3)]
    ob += korb((1.9, 0, .6), .45, .5) + [N.egg((1.9, .48, .6), (.38, .12, .38), linen()), box('ka', (-1.9, .03, .8), (1.0, .03, .7), tri('pergament', (.52, .42, .26), .8, 1.1), 0, (0, .3, 0))] + [tube('kl', [(-2.2, .06, .7), (-1.95, .06, .9), (-1.7, .06, .75), (-1.6, .06, .95)], .012, tuch(1))]
    show(ob)


@modell
def kardierbank():
    """Wollkämme, gewaschene Vliese und Spindeln auf einer niedrigen Bank"""
    ob = [box('pl', (0, .95, 0), (2.2, .14, 1.0), kiefer(), .04)] + [box('be', (x, .45, 0), (.16, .9, .85), kiefer(.8), .04) for x in (-.85, .85)]
    ob += [N.egg((-.6, 1.2, -.05), (.42, .24, .38), schnee()), N.egg((-.5, .28, .1), (.5, .26, .42), schnee()), N.egg((.35, .24, .15), (.38, .22, .36), tri('graue', (.24, .23, .22), .7, 1.2, scale=14, rough=1))]
    for i, x in enumerate((.25, .75)):
        ob += [box('ko', (x, 1.10, -.1), (.36, .07, .26), kern(), .01), tube('gr', [(x, 1.1, .02), (x + .05, 1.1, .45)], .03, kern())] + [tube('zi', [(x - .14 + .07 * k, 1.13, -.18 + .1 * j), (x - .14 + .07 * k, 1.27, -.2 + .1 * j)], .007, iron()) for k in range(5) for j in range(3)]
    ob += [o for i in range(2) for o in (tube('sp', [(.85, 1.1 + .1 * i, .3 - .2 * i), (1.0, 1.55, .32 - .2 * i)], .02, kern()), N.egg((.92, 1.3, .31 - .2 * i), (.09, .14, .09), tuch(1 + i)))]
    show(ob)


@modell
def garben():
    """Gerstengarben, Dreschflegel und ein Korb voller Rüben"""
    g, q, ob = tri('gerste', (.52, .36, .12), .7, 1.25, scale=12, rough=1), rnd(9), []
    for x, z, k in ((-.6, -.3, 1.0), (.15, -.45, 1.1), (-.35, .35, .85)):
        ob += [an(lathe('ga', [(.001, 0), (.34 * k, 0), (.16 * k, .85 * k), (.30 * k, 1.4 * k), (.001, 1.55 * k)], g, 14), (x, 0, z)), reif(.85 * k, .18 * k, .035, linen(), x, z)] + [tube('ae', [(x + .1 * k * math.cos(a), 1.2 * k, z + .1 * k * math.sin(a)), (x + .34 * k * math.cos(a), 1.75 * k, z + .34 * k * math.sin(a))], .028, g) for a in [i * .57 for i in range(11)]]
    ob += korb((.7, 0, .45), .46, .45) + [o for i in range(6) for o in (N.egg((.7 + .24 * math.cos(i * 1.05), .55, .45 + .24 * math.sin(i * 1.05)), (.15, .14, .15), tri('ruebe', (.40, .12, .22), .8, 1.3, rough=.6)), N.egg((.7 + .26 * math.cos(i * 1.05), .72, .45 + .26 * math.sin(i * 1.05)), (.04, .13, .04), moos()))] + [tube('fl', [(.9, 0, -.6), (.75, 2.4, -.9)], .035, kern()), tube('f2', [(.75, 2.4, -.9), (.55, 1.6, -.78)], .05, kern())]
    show(ob)


@modell
def kaeseregal():
    """Nordisches Vorratsregal: Käseräder, Skyrtöpfe, Räucherlamm und Beerenkrug"""
    k, ob = tri('kaese', (.58, .40, .13), .85, 1.1, rough=.6), [box('se', (s * 1.05, 1.9, -.2), (.12, 3.8, .8), kiefer(.8), .03) for s in (-1, 1)] + [box('bo', (0, y, -.2), (2.1, .1, .8), kiefer(), .02) for y in (.25, 1.3, 2.35, 3.4)] + [box('gi', (0, 3.95, -.2), (2.5, .12, .95), kiefer(.8), .04)] + [o for i in range(3) for o in rune((-.5 + .5 * i, 3.45, .24), .34, i + 3)]
    ob += [an(lathe('kr', [(.001, 0), (.34, 0), (.36, .1), (.34, .22), (.001, .22)], k, 18), p) for p in ((-.55, .31, -.2), (-.55, .54, -.2), (.35, .31, -.15), (-.5, 1.36, -.2))] + [prism('ec', [(0, 0), (.4, -.14), (.4, .14)], .22, k, 0)]
    ob[-1].location = (.25, 1.36, -.1); ob[-1].rotation_euler = (math.pi / 2, 0, .4)
    ob += [o for i, x in enumerate((-.7, -.2, .3, .75)) for o in (an(lathe('to', [(.001, 0), (.17, 0), (.20, .2), (.15, .36), (.001, .36)], N.clay() if i % 2 else stein('bruch', 1.2), 12), (x, 2.41, -.2)), N.egg((x, 2.79, -.2), (.16, .05, .16), linen()))]
    ob += [N.egg((.7, 1.65, -.2), (.17, .28, .14), tri('lamm', (.32, .10, .06), .7, 1.2, rough=.5)), tube('kn', [(.7, 1.9, -.2), (.72, 2.15, -.2)], .03, linen()), box('wi', (0, .0 + .1, -.2), (1.9, .1, .6), kiefer(.7), .02)]
    show(ob)


@modell
def lammpferch():
    """Kleine Ecke mit Stroh und Flechtzaun, darin schläft ein Lamm (zwei Felder breit)"""
    w, d, ob = schnee(), tri('lammkopf', (.10, .08, .07), rough=.8), [an(fellstueck(4.0, 1.9, 4, tri('stroh', (.50, .36, .13), .7, 1.3, scale=14, rough=1)), (0, 0, 0))]
    ob += [tube('pf', [(-2.0 + i * .8, 0, .85), (-2.0 + i * .8, .95, .85)], .05, rinde()) for i in range(6)] + [tube('fl', [(-2.05 + .4 * j, .15 + .14 * r, .85 + .07 * (-1) ** (j + r)) for j in range(11)], .045, rinde(.9)) for r in range(6)]
    ob += [N.egg((.1, .38, -.1), (.58, .34, .38), w), N.egg((-.48, .50, .05), (.20, .17, .17), w), N.egg((-.62, .44, .12), (.17, .12, .11), d)] + [N.egg((-.5, .50, .05 + s * .2), (.05, .05, .12), d) for s in (-1, 1)] + [tube('be', [(-.1 + .5 * i, .14, .2), (-.35 + .5 * i, .10, .35)], .05, d) for i in (0, 1)] + [N.egg((.68, .40, -.1), (.13, .10, .09), w)]
    ob += [an(lathe('ei', [(.001, 0), (.24, 0), (.29, .34), (.25, .34), (.001, .26)], kiefer(), 12), (1.5, .05, -.2)), an(lathe('mi', [(.001, .28), (.25, .28)], linen(), 12), (1.5, .05, -.2))]
    show(ob)


@modell
def specksteinofen():
    """Runder Specksteinofen mit Runenband, Klappe und Holzvorrat"""
    s, ob = tri('speckstein', (.26, .29, .29), .75, 1.2, scale=5, rough=.6), []
    ob += [box('so', (0, .12, .1), (2.0, .24, 2.0), stein('bruch', .9), .06), an(lathe('of', [(.85, 0), (.85, 1.9), (.92, 1.95), (.92, 2.15), (.78, 2.3), (.3, 2.6), (.22, 2.7), (.22, 4.3), (.001, 4.3)], s, 22), (0, .24, -.1)), box('tu', (0, .95, .74), (.72, .75, .1), iron(), .04), box('gl', (0, .95, .80), (.46, .42, .03), tri('glutwand', (.80, .16, .02), rough=1), .02)] + [box('gi', (-.16 + .16 * i, .95, .83), (.04, .46, .03), iron(), 0) for i in range(3)]
    for i in range(9):
        a = -1.25 + i * .3125
        ob.append(group(rune((0, 0, 0), .36, i, tri('runenhell', (.50, .54, .52))), (.87 * math.sin(a), 1.62, -.1 + .87 * math.cos(a)), (0, a, 0), 1))
    ob += [tube('ho', [(1.15, .15 + .2 * (i // 3), -.5 + .24 * (i % 3) + .1 * (i // 3)), (1.95 if 0 else 1.6, .15 + .2 * (i // 3), -.45 + .24 * (i % 3) + .1 * (i // 3))], .11, rinde() if i % 2 else kern()) for i in range(7)] + [an(lathe('ke', [(.001, 0), (.2, 0), (.24, .14), (.12, .3), (.001, .34)], iron(), 14), (.4, 2.48, .2))]
    show(ob)


@modell
def frostfenster():
    """Kleines Fenster mit Bleifeldern, Eisblumen und Schnee auf der Bank, Drachen im Giebel"""
    ob = [box('li', (0, 3.0, .03), (1.5, 1.5, .03), tri('eislicht', (.42, .54, .62), .8, 1.15, scale=6, rough=.3), 0)] + [box('ra', (s * .82, 3.0, .08), (.16, 1.8, .16), kiefer(.8), .03) for s in (-1, 1)] + [box('rq', (0, y, .08), (1.9, .16, .18), kiefer(.8), .03) for y in (2.18, 3.82)] + [box('sp', (x, 3.0, .07), (.05, 1.5, .05), kiefer(.7), 0) for x in (-.25, .25)] + [box('sq', (0, 3.0, .07), (1.5, .05, .05), kiefer(.7), 0)]
    ob += [N.egg((-.6 + .3 * i, 2.29, .12), (.24, .06 + .02 * (i % 2), .10), tri('schneeweiss', (.62, .64, .66), .9, 1.05, rough=.9)) for i in range(5)]
    for s in (-1, 1):
        ob += [tube('gi', [(s * .95, 3.9, .1), (0, 4.45, .1)], .06, kiefer())] + drachenkopf((s * .95, 3.72, .1), .42, s)
    e = tri('eisblume', (.60, .66, .70), rough=.4)
    ob += [tube('eb', [(s * .72, 2.35 + .0 * i, .055), (s * (.72 - .16 * i), 2.55 + .22 * (3 - i), .055)], .014, e) for s in (-1, 1) for i in range(4)]
    show(ob)


@modell
def tranlampe():
    """Stehende Tranlampe aus Eisen mit vier Flammen und geflochtenem Schaft"""
    ob = [tube('fu', [(0, .3, 0), (.5 * math.cos(a), .04, .5 * math.sin(a))], .05, iron()) for a in (.5, 2.6, 4.7)] + [tube('sa', [(.05 * math.cos(i * .8 + p), .3 + i * .18, .05 * math.sin(i * .8 + p)) for i in range(14)], .03, iron()) for p in (0, math.pi)] + [an(lathe('sc', [(.001, 2.6), (.3, 2.62), (.46, 2.8), (.40, 2.8), (.001, 2.7)], iron(), 16), (0, 0, 0)), an(lathe('oe', [(.001, 2.76), (.40, 2.76)], tri('tran', (.36, .22, .05), rough=.1), 14), (0, 0, 0))]
    ob += [o for i in range(4) for o in flame((.36 * math.cos(i * 1.57 + .4), 2.82, .36 * math.sin(i * 1.57 + .4)), .32, .07, 1, 1)]
    show(ob)


@modell
def bernsteinkasten():
    """Sigruns Auslage: Bernstein, Silberreifen, Kämme und Perlen auf blauem Tuch (zwei Felder breit)"""
    b, si, ob = tri('bernstein', (.55, .26, .04), rough=.15), tri('silber', (.50, .50, .48), rough=.18), [box('ti', (0, 1.1, 0), (4.4, 2.2, 1.2), kiefer(.85), .05), box('pl', (0, 2.28, 0), (4.7, .16, 1.5), kiefer(1.1), .04), box('tu', (0, 2.37, .02), (4.2, .03, 1.25), cl(1), .0), box('tf', (0, 2.05, .765), (3.6, .6, .03), cl(1), 0)] + [o for i in range(4) for o in rune((-1.5 + i, .5, .62), .8, i + 2, messing())]
    ob += [N.egg((-1.7 + .22 * (i % 4), 2.47, -.3 + .25 * (i // 4)), (.09, .07, .08), b) for i in range(10)] + [reif(2.42, .16, .028, si, -.5 + .38 * (i % 3), -.25 + .42 * (i // 3)) for i in range(5)] + [N.egg((.85 + .5 * math.cos(a), 2.41, .1 + .36 * math.sin(a)), (.045, .045, .045), (b, tuch(1), si)[i % 3]) for i, a in enumerate(j * .37 for j in range(15))]
    for x in (1.55, 1.85):
        ob += [box('ka', (x, 2.41, -.2), (.22, .04, .14), linen(), .01)] + [box('kz', (x - .09 + .045 * k, 2.41, -.02), (.02, .03, .24), linen(), 0) for k in range(5)]
    ob += [box('sk', (1.65, 2.5, .35), (.6, .25, .35), kiefer(.6), .03), reif(2.63, .07, .02, messing(), 1.65, .35)]
    show(ob)


# ---------------------------------------------------------------- Waldheim: Birke, Moos, Geweih, Honig und Federn
def birke():
    return tri('birkenrinde', (.54, .50, .43), .35, 1.1, scale=9, rough=.9, bump=.4)


def honig():
    return tri('honig', (.62, .30, .03), .85, 1.2, rough=.08)


def strohr():
    return tri('strohring', (.52, .36, .13), .6, 1.25, scale=12, rough=1)


def geweih(p, k=1.0, s=1, m=None):
    """Eine Geweihstange, wächst nach oben und nach s (x)"""
    m = m or tri('geweih', (.42, .30, .18), .6, 1.3, scale=5, rough=.6); x, y, z = p
    P = lambda a, b, c=0: (x + s * a * k, y + b * k, z + c * k)
    return [tube('g0', [P(0, 0), P(.25, .25), P(.5, .65), P(.45, 1.15), P(.3, 1.5)], .05 * k, m)] + [tube('g1', [P(*a), P(*b), P(*c)], .035 * k, m) for a, b, c in (((.15, .15), (.15, .35, .2), (.25, .6, .25)), ((.5, .65), (.75, .8, .1), (.85, 1.1, .1)), ((.47, 1.0), (.68, 1.15, .05), (.75, 1.4, .05)))]


def blatt(p, k=1.0, a=0, n=0):
    m = tri('laub%d' % n, ((.10, .22, .05), (.16, .28, .06), (.42, .20, .04))[n], .8, 1.25, rough=.8)
    return N.egg(p, (.13 * k, .03 * k, .08 * k), m, (.5 * math.sin(a * 3), a, .4))


@modell
def geweihsessel():
    """Lehnstuhl der Försterin mit Geweih an der Lehne und grünem Fell"""
    m, ob = kiefer(.75), []
    ob += [box('si', (0, .95, 0), (1.6, .18, 1.3), m, .05), box('le', (0, 2.0, -.6), (1.6, 2.1, .16), m, .08), pil((0, 1.15, .02), (1.45, .26, 1.15), cl(1), 5), pil((0, 2.0, -.48), (1.3, 1.5, .22), cl(1), 6)] + [tube('be', [(x * .72, 1.0, z * .55), (x * .8, 0, z * .65)], .08, rinde()) for x in (-1, 1) for z in (-1, 1)]
    ob += [tube('ar', [(s * .8, 1.0, .5), (s * .85, 1.55, .55), (s * .82, 1.6, -.1), (s * .78, 1.65, -.6)], .08, rinde()) for s in (-1, 1)] + [o for s in (-1, 1) for o in geweih((s * .25, 3.0, -.6), .95, s)] + [blatt((-.6 + .3 * i, 3.02, -.5), 1.2, i, i % 2) for i in range(5)]
    show(ob)


@modell
def bienenkoerbe():
    """Drei geflochtene Bienenkörbe auf einer Bank mit Lavendel und ein paar Bienen (zwei Felder breit)"""
    s, ob = strohr(), [box('ba', (0, .85, 0), (4.3, .14, 1.2), kiefer(), .04)] + [box('be', (x, .4, 0), (.16, .8, 1.0), kiefer(.8), .03) for x in (-1.8, 0, 1.8)]
    for x, k in ((-1.4, 1.0), (0, 1.12), (1.4, .95)):
        ob += [reif(.95 + i * .15 * k, (.58 * math.sqrt(max(.03, 1 - (i / 8.2) ** 2.4))) * k, .09 * k, s, x, 0) for i in range(8)] + [an(lathe('ko', [(.56 * k, 0), (.55 * k, .5 * k), (.40 * k, .95 * k), (.001, 1.2 * k)], s, 16), (x, .92, 0)), N.egg((x, 1.12, .58 * k), (.13, .10, .06), ruß()), N.egg((x, .93 + 1.2 * k, 0), (.1, .1, .1), s)]
    b = tri('biene', (.56, .32, .03), .2, 1.3, scale=14, rough=.7)
    for p in ((-.7, 1.9, .6), (.7, 1.6, .7), (.25, 2.55, .4), (-1.9, 1.7, .5), (1.95, 2.1, .3)):
        ob += [N.egg(p, (.07, .05, .05), b)] + [N.egg((p[0], p[1] + .06, p[2] + q * .05), (.04, .012, .05), linen()) for q in (-1, 1)]
    ob += [o for i in range(7) for o in (tube('la', [(-1.9 + .6 * i, 0, .5), (-1.95 + .62 * i, .6, .62)], .015, moos()), N.egg((-1.95 + .62 * i, .68, .63), (.04, .14, .04), tri('lavendel', (.22, .14, .42), rough=1)))]
    show(ob)


@modell
def honigschleuder():
    """Honigschleuder aus Holz mit Kurbel, Hahn und Topf, daneben gefüllte Gläser und eine Wabe"""
    m, h, ob = kiefer(), honig(), []
    ob += [an(lathe('fa', [(.001, 0), (.62, 0), (.68, .8), (.62, 1.5), (.56, 1.5), (.56, 1.3), (.001, 1.3)], m, 18), (-.35, .5, -.2)), reif(.65, .655, .04, messing(), -.35, -.2), reif(1.75, .655, .04, messing(), -.35, -.2)] + [tube('be', [(-.35 + .45 * math.cos(a), .55, -.2 + .45 * math.sin(a)), (-.35 + .6 * math.cos(a), 0, -.2 + .6 * math.sin(a))], .07, m) for a in (.5, 2.6, 4.7)]
    ob += [box('qu', (-.35, 2.05, -.2), (1.4, .12, .18), m, .03), tube('ku', [(-.35, 1.8, -.2), (-.35, 2.4, -.2), (.15, 2.4, -.2), (.15, 2.65, -.2)], .035, iron()), N.egg((.15, 2.72, -.2), (.06, .12, .06), m), tube('ha', [(-.35, .68, .4), (-.35, .68, .62), (-.35, .6, .66)], .05, messing()), tube('ho', [(-.35, .58, .66), (-.35, .3, .66)], .025, h)]
    ob += [an(lathe('to', [(.001, 0), (.2, 0), (.26, .2), (.2, .32), (.16, .32), (.16, .26), (.001, .26)], N.clay(), 14), (-.35, 0, .66)), N.egg((-.35, .27, .66), (.15, .03, .15), h), box('st', (.75, .3, .1), (.8, .6, .8), m, .04)]
    for x, z in ((.55, -.05), (.85, .05), (.6, .32), (.95, .35)):
        ob += [an(lathe('gl', [(.001, 0), (.12, 0), (.13, .22), (.10, .26), (.001, .26)], h, 12), (x, .6, z)), an(lathe('de', [(.11, 0), (.11, .06), (.001, .06)], linen(), 12), (x, .86, z))]
    w = tri('wabe', (.56, .34, .06), .6, 1.2, scale=16, rough=.5)
    ob += [box('wr', (.75, .42, .9), (.85, .6, .07), m, .01, (-.35, 0, 0)), box('wa', (.75, .42, .93), (.72, .48, .07), w, 0, (-.35, 0, 0))]
    show(ob)


@modell
def imkerkleid():
    """Ständer mit Imkerhut und Schleier, heller Jacke, Rauchgerät und Gänsefeder"""
    l, ob = tri('schleier', (.44, .42, .36), .8, 1.1, rough=1), [tube('st', [(0, 0, 0), (0, 3.2, 0)], .05, kiefer(.8)), an(lathe('fu', [(.001, .1), (.45, .08), (.48, 0)], kiefer(.8), 14), (0, 0, 0)), tube('qu', [(-.55, 2.45, 0), (.55, 2.45, 0)], .04, kiefer(.8))]
    ob += [grid('ja', lambda u, v: ((.34 + .22 * v + .03 * math.sin(u * 50)) * math.cos(u * 6.283) * (1.35 if v < .15 else 1.15), 2.55 - v * 1.35, (.24 + .16 * v) * math.sin(u * 6.283)), 24, 6, linen())] + [tube('ae', [(s * .48, 2.42, 0), (s * .66, 1.9, .05), (s * .62, 1.35, .15)], .13, linen()) for s in (-1, 1)] + [N.egg((s * .62, 1.2, .17), (.11, .16, .09), leather('handschuh', (.34, .18, .07))) for s in (-1, 1)]
    ob += [an(lathe('hu', [(.62, 3.12), (.60, 3.17), (.28, 3.20), (.26, 3.48), (.001, 3.55)], strohr(), 20), (0, 0, 0)), reif(3.24, .285, .04, cl(1)), grid('sc', lambda u, v: ((.55 - .10 * v + .02 * math.sin(u * 40)) * math.cos(u * 6.283), 3.12 - v * .62, (.55 - .10 * v) * math.sin(u * 6.283)), 20, 4, l)]
    ob += [an(lathe('ra', [(.001, 0), (.17, 0), (.17, .42), (.08, .6), (.05, .7)], messing(), 14), (.6, 0, .45)), box('bl', (.6, .25, .2), (.3, .45, .12), leather('balg', (.26, .12, .05)), .03), tube('fe', [(-.5, .03, .55), (-.1, .05, .7)], .03, linen())]
    show(ob)


@modell
def kuerbisse():
    """Kürbishaufen mit Ranken, einem Strohballen und einer geschnitzten Laterne"""
    k = [tri('kuerbis%d' % i, c, .75, 1.25, rough=.5) for i, c in enumerate(((.60, .24, .03), (.50, .34, .06), (.22, .28, .10)))]
    ob = [box('ba', (-.35, .4, -.4), (1.6, .8, .9), tri('stroh', (.50, .36, .13), .7, 1.3, scale=14, rough=1), .08)] + [box('sn', (-.35 + s * .4, .4, -.4), (.04, .83, .93), linen(), 0) for s in (-1, 1)]
    for x, y, z, r, c in ((.75, 0, -.2, .52, 0), (.05, 0, .55, .42, 1), (-.8, 0, .5, .36, 0), (-.5, .8, -.35, .34, 2), (.05, .8, -.45, .25, 1), (.85, 0, .7, .24, 2)):
        ob += [N.egg((x + r * .42 * math.cos(a), y + r * .72, z + r * .42 * math.sin(a)), (r * .62, r * .74, r * .62), k[c]) for a in [i * math.pi / 3.5 for i in range(7)]] + [tube('st', [(x, y + r * 1.35, z), (x + .04, y + r * 1.65, z), (x + .13, y + r * 1.75, z)], .05 * (r / .4), moos())]
    l = tri('lichtloch', (.90, .52, .08), rough=1)
    ob += [prism('au', [(-.09, 0), (.09, 0), (0, .15)], .04, l, 0) for s in (-1, 1)]
    ob[-1].location, ob[-2].location = (.17, .36, .98), (-.07, .36, .98)
    ob += [box('mu', (.05, .22, .99), (.32, .06, .04), l, 0), tube('ra', [(1.0, .05, .1), (1.2, .08, .5), (.9, .05, 1.0), (.5, .06, 1.1)], .025, moos())] + [blatt((1.15, .1, .5), 2, 1, 1), blatt((.7, .1, 1.08), 1.8, 2, 0)]
    show(ob)


@modell
def bogenwand():
    """Langbögen, Kurzbögen und Köcher an Haken, für die Wand (zwei Felder breit)"""
    ob = [box('le', (0, y, .05), (4.5, .16, .1), kiefer(.8), .03) for y in (2.0, 3.7)]
    for i, (x, h) in enumerate(((-1.9, 1.5), (-1.35, 1.35), (-.8, 1.5), (.9, 1.1), (1.4, 1.1))):
        m = (kern(), rinde(1.4), kiefer(1.1), kiefer(.7), kern())[i]
        ob += [tube('bo', [(x, 2.85 - h, .16), (x + .28, 2.85 - h * .6, .16), (x + .38, 2.85, .16), (x + .28, 2.85 + h * .6, .16), (x, 2.85 + h, .16)], .045, m), tube('sn', [(x, 2.85 - h, .16), (x, 2.85 + h, .16)], .008, linen()), tube('gr', [(x + .37, 2.65, .16), (x + .37, 3.05, .16)], .065, leather('riemen', (.20, .09, .04)))]
    for x, c in ((.1, 0), (2.0, 3)):
        ob += [an(lathe('ko', [(.001, 0), (.15, 0), (.19, 1.1), (.15, 1.1), (.001, .9)], leather('koecher', (.16, .08, .035)), 12), (x, 2.0, .28)), reif(2.95, .19, .03, tuch(c), x, .28)] + [o for j in range(5) for o in (tube('pf', [(x - .08 + .04 * j, 2.9, .25 + .03 * (j % 3)), (x - .12 + .06 * j, 3.45, .25 + .03 * (j % 3))], .012, kern()), box('fe', (x - .12 + .06 * j, 3.45, .25 + .03 * (j % 3)), (.02, .2, .08), tuch(j % 4), 0))]
    show(ob)


@modell
def biegebock():
    """Finns Biegebock: Bogenholz wird über Dampf gebogen, daneben Schaftbündel und Ziehmesser (zwei Felder breit)"""
    ob = [box('bl', (-.5, .95, 0), (2.6, .35, .7), kiefer(.8), .06)] + [tube('be', [(x, .9, z * .2), (x * 1.1 - .05, 0, z * .55)], .09, rinde()) for x in (-1.5, .5) for z in (-1, 1)] + [tube('zp', [(x, 1.1, 0), (x, 1.5, 0)], .05, kern()) for x in (-1.5, -1.0, -.5, 0, .5)]
    ob += [tube('ho', [(-1.9, 1.75, .12), (-1.2, 1.45, .12), (-.5, 1.35, .12), (.2, 1.45, .12), (.9, 1.75, .12)], .055, kern()), an(lathe('ke', [(.001, 0), (.4, .02), (.48, .35), (.40, .6), (.45, .65), (.35, .64), (.001, .5)], iron(), 16), (1.6, .35, 0))] + glut((1.6, .05, 0), .35, 8) + flame((1.6, .1, 0), .35, .18, 1, 2) + [tube('dr', [(1.6 + .55 * math.cos(a), 0, .55 * math.sin(a)), (1.6 + .42 * math.cos(a), .5, .42 * math.sin(a))], .035, iron()) for a in (.4, 2.5, 4.6)]
    ob += [tube('da', [(1.5 + .15 * i, 1.0, 0), (1.42 + .2 * i, 1.35, .05), (1.55 + .15 * i, 1.7, 0)], .03, tri('rauch', (.52, .50, .46), rough=1)) for i in (0, 1)] + [tube('bu', [(-2.0 + .07 * (i % 4), .05 + .07 * (i // 4), .6 - .02 * i), (-.3 + .07 * (i % 4), .05 + .07 * (i // 4), .75 - .02 * i)], .035, kern()) for i in range(10)] + [tube('se', [(-1.2, .03, .45), (-1.2, .24, .6), (-1.1, .03, .85)], .025, linen())]
    show(ob)


@modell
def eule():
    """Waldkauz auf einem Baumstumpf mit Pilzen und Moos"""
    b, w, ob = tri('eule', (.26, .17, .09), .5, 1.5, scale=9, rough=1), tri('eulenbrust', (.46, .36, .22), .4, 1.2, scale=10, rough=1), [an(lathe('stu', [(.62, 0), (.48, .3), (.42, 1.2), (.001, 1.22)], rinde(), 12), (0, 0, 0)), an(lathe('sf', [(.40, 1.21), (.38, 1.24), (.001, 1.24)], kern(), 12), (0, 0, 0))]
    ob += [N.egg((0, 1.72, 0), (.30, .48, .27), b), N.egg((0, 1.68, .09), (.23, .40, .21), w), N.egg((0, 2.25, .02), (.29, .25, .25), b)] + [N.egg((s * .12, 2.27, .19), (.13, .14, .05), w) for s in (-1, 1)] + [N.egg((s * .11, 2.28, .235), (.055, .055, .03), ruß()) for s in (-1, 1)] + [N.egg((0, 2.19, .25), (.03, .06, .04), tri('gelb', (.56, .34, .05)))] + [N.egg((s * .29, 1.70, -.03), (.08, .42, .20), b, (.1, 0, s * .12)) for s in (-1, 1)] + [N.egg((s * .1, 1.26, .12), (.06, .04, .1), tri('gelb', (.56, .34, .05))) for s in (-1, 1)]
    ob += pilz((.52, .1, .3), 1.0) + pilz((.42, .05, .52), .7) + [N.egg((-.4, .12, .35), (.3, .12, .2), moos()), N.egg((-.38, .75, .2), (.12, .2, .12), moos())]
    show(ob)


@modell
def fuchskorb():
    """Zahmer Fuchs, schläft eingerollt in einem Weidenkorb"""
    f, w = pelz((.46, .18, .04), 'fuchs'), schnee()
    ob = korb((0, 0, 0), .85, .32) + [pil((0, .24, 0), (1.4, .2, 1.4), cl(1), 5)]
    ob += [tube('ko', [(.42 * math.cos(a), .46, .42 * math.sin(a)) for a in (-.6, .2, 1.0, 1.8, 2.6, 3.3)], .21, f), N.egg((.42, .52, -.28), (.22, .17, .19), f), N.egg((.24, .48, -.44), (.17, .08, .09), w, (0, .8, 0)), N.egg((.12, .48, -.52), (.035, .035, .035), ruß())] + [prism('oh', [(-.07, 0), (.07, 0), (0, .2)], .05, f, 0) for s in (-1, 1)]
    ob[-1].location, ob[-2].location = (.50, .64, -.18), (.36, .64, -.34)
    ob += [tube('sw', [(-.42, .42, -.1), (-.25, .46, -.42), (.05, .44, -.60)], .15, f), N.egg((.14, .42, -.64), (.15, .12, .11), w)]
    show(ob)


@modell
def naturschrank():
    """Rikas Sammlung: Pfotenabdrücke, Federn, Eier, Schneckenhäuser und gepresste Blätter"""
    g, ob = tri('gips', (.54, .50, .44), .9, 1.05, rough=.9), [box('se', (s * 1.1, 1.9, -.2), (.12, 3.8, .7), kiefer(.85), .03) for s in (-1, 1)] + [box('rw', (0, 1.9, -.5), (2.1, 3.7, .06), kiefer(.6), 0)] + [box('bo', (0, y, -.2), (2.2, .1, .7), kiefer(.85), .02) for y in (.15, 1.05, 2.0, 2.95, 3.75)]
    ob += [box('sl', (x, .6, .16), (1.0, .78, .06), kiefer(1.05), .03) for x in (-.53, .53)] + [N.egg((x, .6, .21), (.06, .06, .04), messing()) for x in (-.53, .53)]
    for i, x in enumerate((-.7, 0, .7)):
        ob += [an(turned(lathe('ab', [(.001, .05), (.28, .05), (.30, 0), (.001, 0)], g, 14)), (x, 1.42, -.05))] + [N.egg((x, 1.36, .0), (.09, .08, .02), ruß())] + [N.egg((x - .12 + .08 * j, 1.50 + .03 * (j in (1, 2)), .0), (.032, .045, .02), ruß()) for j in range(4)]
    ob += [tube('ne', [(-.65 + (.26 + .02 * (i % 2)) * math.cos(a), 2.12 + .05 * i, -.1 + .24 * math.sin(a)) for a in [j * .7 for j in range(10)]], .035, rinde()) for i in range(3)] + [N.egg((-.72 + .13 * i, 2.22, -.1 + .05 * (i % 2)), (.07, .09, .07), tri('ei', (.34, .50, .48), .8, 1.1, rough=.5)) for i in range(3)]
    ob += [N.egg((.1 + .2 * i, 2.45, -.1), (.055, .36, .02), (b, linen(), tuch(1), ruß())[i % 4], (0, 0, -.25 + .15 * i)) for i, b in enumerate([pelz((.34, .20, .10))] * 4)] + [an(lathe('gs', [(.001, 0), (.2, 0), (.2, .12), (.001, .12)], kern(), 12), (.4, 2.05, -.1))]
    ob += [box('bi', (-.55, 3.33, -.38), (.8, .62, .05), linen(), 0), N.egg((-.55, 3.33, -.33), (.16, .24, .02), tri('laub2', (.42, .20, .04), .8, 1.25, rough=.8)), tube('bs', [(-.55, 3.05, -.33), (-.55, 3.5, -.32)], .012, ruß())] + [N.egg((.15 + .28 * i, 3.1, -.1), (.12, .1, .12), tri('schnecke', (.44, .30, .16), .5, 1.3, scale=6, rough=.4)) for i in range(3)]
    show(ob)


@modell
def fellballen():
    """Gestapelte, verschnürte Fellballen mit Preisschildern (zwei Felder breit)"""
    q, ob = rnd(3), [box('pa', (0, .08, 0), (4.3, .16, 1.5), kiefer(.8), .03)]
    C = ((.34, .17, .07), (.46, .18, .04), (.28, .27, .27), (.12, .07, .04), (.50, .44, .34))
    for i, (x, y) in enumerate(((-1.4, 0), (0, 0), (1.4, 0), (-.7, 1), (.7, 1))):
        for j in range(4):
            ob.append(box('fe', (x + .03 * q.normal(), .28 + y * .95 + j * .22, .02 * q.normal()), (1.25, .25, 1.15), pelz(C[(i + (j % 2) * 2) % 5]), .09))
        ob += [box('sb', (x + d, .62 + y * .95, 0), (.05, .96, 1.22), linen(), .01) for d in (-.35, .35)] + [box('ps', (x, .55 + y * .95, .64), (.28, .18, .02), linen(), 0, (0, 0, .15 * (-1) ** i))]
    ob += [tube('sw', [(.9, 2.15, .1), (1.3, 2.2, .35), (1.45, 1.9, .62), (1.4, 1.6, .68)], .1, pelz((.46, .18, .04)))]
    show(ob)


@modell
def fellwaage():
    """Hängende Balkenwaage am Dreibein mit Fellbündel und Eisengewichten"""
    ob = [tube('be', [(.95 * math.cos(a), 0, .75 * math.sin(a)), (0, 3.5, 0)], .06, kiefer(.85)) for a in (.5, 2.6, 4.7)] + [tube('ha', [(0, 3.4, 0), (0, 2.9, 0)], .02, iron()), tube('ba', [(-.95, 2.75, 0), (.95, 2.95, 0)], .045, messing())]
    ob += [tube('se', [(-.9, 2.76, 0), (-.9 + d, 1.9, e)], .012, linen()) for d, e in ((-.3, .2), (.3, .2), (0, -.3))] + [an(lathe('sc', [(.001, 0), (.3, .03), (.42, .12), (.38, .12), (.001, .05)], messing(), 16), (-.9, 1.78, 0)), pil((-.9, 2.02, 0), (.7, .36, .6), pelz((.46, .18, .04)), 5)]
    ob += [tube('s2', [(.9, 2.94, 0), (.9, 2.3, 0)], .012, linen()), an(lathe('gw', [(.001, 0), (.18, 0), (.2, .12), (.13, .32), (.05, .36), (.001, .4)], iron(), 12), (.9, 1.95, 0))] + [an(lathe('g2', [(.001, 0), (.18 * k, 0), (.2 * k, .12 * k), (.13 * k, .32 * k), (.001, .4 * k)], iron(), 12), (.25 + .35 * i, 0, .7)) for i, k in enumerate((1.1, .85, .6))]
    show(ob)


@modell
def kraeuterdarre():
    """Trockengestell mit Sieben voller Blüten und Blätter, oben hängende Sträuße"""
    ob = [tube('be', [(x, 0, z), (x, 3.4, z)], .055, birke()) for x in (-.95, .95) for z in (-.45, .45)] + [tube('qu', [(-1.0, 3.35, z), (1.0, 3.35, z)], .045, birke()) for z in (-.45, .45)]
    F = ((.42, .30, .05), (.26, .12, .36), (.14, .24, .07))
    for i, y in enumerate((.55, 1.2, 1.85)):
        ob += [box('ra', (0, y, s * .48), (2.0, .16, .06), kiefer(), .02) for s in (-1, 1)] + [box('rb', (s * .98, y, 0), (.06, .16, .95), kiefer(), .02) for s in (-1, 1)] + [box('si', (0, y - .03, 0), (1.9, .03, .9), linen(), 0), N.egg((0, y + .0, 0), (.88, .10, .40), tri('kraut%d' % i, F[i], .5, 1.5, scale=22, rough=1, bump=.8))]
    for i in range(5):
        x = -.72 + .36 * i
        ob += [tube('fa', [(x, 3.35, .45), (x, 3.1, .45)], .012, linen())] + [tube('st', [(x, 3.12, .45), (x + .09 * math.cos(j * 1.3), 2.65, .45 + .09 * math.sin(j * 1.3))], .02, moos()) for j in range(5)] + [N.egg((x, 2.58, .45), (.15, .16, .13), tri('kraut%d' % (i % 3), F[i % 3], .5, 1.5, scale=22, rough=1, bump=.8))]
    show(ob)


@modell
def pilzregal():
    """Regal aus Birkenstämmen: Pilzkörbe, Beerengläser, Nüsse und getrocknete Pilzketten"""
    ob = [tube('be', [(x, 0, z), (x, 3.9, z)], .09, birke()) for x in (-1.05, 1.05) for z in (-.55, .1)] + [box('bo', (0, y, -.22), (2.3, .12, .85), kern(), .03) for y in (.4, 1.45, 2.5, 3.55)]
    ob += korb((-.5, .46, -.2), .4, .35) + [o for i in range(5) for o in pilz((-.5 + .22 * math.cos(i * 1.26), .72, -.2 + .2 * math.sin(i * 1.26)), .9, (.34, .17, .07))] + korb((.5, .46, -.2), .36, .35) + [N.egg((.5 + .2 * math.cos(i * 1.05), .80, -.2 + .2 * math.sin(i * 1.05)), (.1, .09, .1), tri('walnuss', (.34, .20, .09), .6, 1.3, scale=12, rough=.9)) for i in range(7)]
    for i in range(6):
        x = -.8 + .32 * i
        ob += [an(lathe('gl', [(.001, 0), (.13, 0), (.14, .36), (.1, .42), (.001, .42)], tri('beeren%d' % (i % 3), ((.34, .03, .06), (.10, .08, .26), (.40, .16, .03))[i % 3], .6, 1.4, scale=10, rough=.15), 12), (x, 1.51, -.2)), an(lathe('de', [(.13, 0), (.12, .07), (.001, .08)], linen(), 12), (x, 1.91, -.2))]
    ob += [o for x, k, c in ((-.6, 1.9, (.46, .10, .05)), (-.15, 1.3, (.34, .17, .07)), (.35, 1.7, (.44, .32, .16))) for o in pilz((x, 2.56, -.2), k, c)] + [an(lathe('kr', [(.001, 0), (.16, 0), (.2, .25), (.1, .42), (.001, .44)], N.clay(), 12), (.8, 2.56, -.2))]
    ob += [tube('ke', [(-1.0, 3.45, .25), (-.4, 3.0, .28), (.3, 2.98, .28), (1.0, 3.45, .25)], .012, linen())] + [N.egg((-.85 + .19 * i, 3.33 - .38 * math.sin((i + .6) / 9.6 * math.pi), .28), (.07, .05, .06), tri('trockenpilz', (.40, .28, .16), rough=1)) for i in range(10)]
    show(ob)


@modell
def astbett():
    """Bett aus knorrigen Ästen mit Blätterdach und Moosdecke (zwei Felder lang)"""
    q, ob = rnd(5), [box('ra', (0, .55, 0), (1.95, .25, 4.3), kiefer(.8), .05), pil((0, .85, 0), (1.9, .42, 4.1), linen(), 6), pil((0, 1.2, -1.55), (1.5, .36, .8), linen(), 4), pil((0, 1.08, .6), (2.05, .34, 2.8), cl(1), 7)]
    for s in (-1, 1):
        ob += wurzel((s * 1.02, 0, -2.15), (s * .8, 4.1, -2.1), .11, 3 + s) + wurzel((s * 1.02, 0, 2.15), (s * .98, 1.7, 2.15), .10, 6 + s) + [tube('as', [(s * .88, 3.2, -2.1), (s * .7, 3.9, -1.2), (s * .2, 4.2, -.3)], .06, rinde())]
    ob += [tube('kq', [(-1.0, y, -2.15), (0, y + .08, -2.15), (1.0, y, -2.15)], .06, rinde()) for y in (1.2, 1.7, 2.2)] + [tube('fq', [(-1.0, y, 2.15), (1.0, y, 2.15)], .055, rinde()) for y in (.9, 1.4)]
    for i in range(46):
        u, t = q.random(), q.random()
        ob.append(blatt((-.95 + 1.9 * u, 3.75 + .55 * math.sin(u * math.pi) + .2 * q.random() - .1 * t, -2.1 + 2.0 * t), 2.1, 6.28 * q.random(), int(3 * q.random() * .9)))
    show(ob)


@modell
def birkenbett():
    """Schlichtes Bett aus Birkenstämmen mit gestrickter Decke (zwei Felder lang)"""
    b, ob = birke(), [pil((0, .88, 0), (1.85, .42, 4.1), linen(), 6), pil((0, 1.22, -1.5), (1.45, .36, .8), linen(), 4), pil((0, 1.1, .55), (2.0, .34, 2.9), cl(1), 7)] + [box('st', (0, 1.28 - .02 * i, -.4 + .55 * i), (2.02, .03, .18), cl(2), 0) for i in range(4)]
    ob += [tube('pf', [(x * 1.0, 0, z), (x * 1.0, h, z)], .12, b) for x in (-1, 1) for z, h in ((-2.15, 2.3), (2.15, 1.5))] + [tube('sl', [(x * 1.0, .6, -2.15), (x * 1.0, .6, 2.15)], .10, b) for x in (-1, 1)] + [tube('qh', [(-1, y, -2.15), (1, y, -2.15)], .08, b) for y in (1.1, 1.55, 2.0)] + [tube('qf', [(-1, y, 2.15), (1, y, 2.15)], .08, b) for y in (.8, 1.25)]
    show(ob)


@modell
def bachkamin():
    """Kamin aus runden Bachsteinen mit Moos, Balkensims, Tannenzapfen und Kupferkessel"""
    q, s, ob = rnd(11), stein('bach', 1.0), [box('ke', (0, .9, -.75), (1.3, 1.7, .1), ruß(), 0), box('so', (0, .1, .05), (2.5, .2, 1.9), stein('platte', .8), .06)]
    for r in range(11):
        y = .32 + r * .36
        for x in (-.95, -.62, .62, .95) if y < 1.75 else np.linspace(-.95 + .02 * r, .95 - .02 * r, 6):
            ob.append(N.egg((x + .05 * q.normal(), y, -.45 + .08 * q.random()), (.24 + .04 * q.random(), .2, .42), s))
    ob += [box('si', (0, 2.02, -.1), (2.6, .24, 1.1), kiefer(.7), .05)] + [tube('ho', [(-.45, .3, -.25), (.45, .34, -.1)], .1, rinde()), tube('h2', [(-.4, .32, -.05), (.4, .42, -.35)], .09, rinde(.7))] + glut((0, .2, -.2), .4, 8) + flame((0, .42, -.2), .9, .3, 2, 3)
    ob += [N.egg((x, y, -.1), (.22, .1, .12), moos()) for x, y in ((-.9, 1.5), (.85, .75), (.5, 2.75), (-.7, 3.4))] + [N.egg((-.8 + .22 * i, 2.26, .1), (.08, .13, .08), tri('zapfen', (.24, .13, .06), .5, 1.5, scale=18, rough=1)) for i in range(3)]
    ob += [an(lathe('ku', [(.001, 0), (.2, 0), (.25, .16), (.14, .32), (.001, .36)], tri('kupfer', (.50, .20, .09), rough=.25), 16), (.7, 2.14, .1)), tube('kh', [(.5, 2.32, .1), (.7, 2.62, .1), (.9, 2.32, .1)], .02, iron())]
    show(ob)


@modell
def spinnentrophaee():
    """Kopf und Beine einer Finsterwaldspinne auf einem Wappenschild, für die Wand"""
    d, ob = tri('spinne', (.07, .05, .05), .6, 1.4, rough=.45), []
    p = prism('sb', [(-.7, 1.0), (.7, 1.0), (.7, .1), (0, -.8), (-.7, .1)], .12, kiefer(.8), .03); p.location = (0, 3.0, .08); ob.append(p)
    ob += [N.egg((0, 3.1, .42), (.38, .34, .34), d), N.egg((0, 3.02, .72), (.24, .2, .16), d)] + [N.egg((x, 3.2 + y, .68), (r, r, r * .7), tri('spinnenauge', (.55, .05, .03), rough=.05)) for x, y, r in ((-.16, .05, .07), (.16, .05, .07), (-.06, .12, .055), (.06, .12, .055), (-.24, .15, .04), (.24, .15, .04))] + [tube('za', [(s * .1, 2.9, .82), (s * .12, 2.72, .9), (s * .05, 2.58, .88)], .045, d) for s in (-1, 1)]
    ob += [tube('bn', [(s * .3, 3.1 + .12 * i, .35), (s * (.9 + .1 * i), 3.5 + .28 * i, .45), (s * (1.25 - .05 * i), 2.6 + .45 * i, .3)], .045, d) for s in (-1, 1) for i in range(4)] + [box('pl', (0, 2.35, .17), (.5, .14, .03), messing(), .01)]
    show(ob)


@modell
def waldbanner():
    """Grünes Banner von Waldheim mit Eiche und goldener Borte"""
    ob = [tube('st', [(-.75, 4.3, .1), (.75, 4.3, .1)], .045, kiefer(.8))] + [N.egg((s * .8, 4.3, .1), (.08, .08, .08), messing()) for s in (-1, 1)]
    p = prism('tu', [(-.62, 0), (.62, 0), (.62, -2.1), (0, -2.6), (-.62, -2.1)], .03, cl(1), 0); p.location = (0, 4.25, .06); ob.append(p)
    ob += [tube('bo', [(-.58, 4.2, .09), (-.58, 2.18, .09), (0, 1.72, .09), (.58, 2.18, .09), (.58, 4.2, .09)], .025, messing()), tube('sm', [(0, 2.45, .09), (0, 3.1, .09)], .06, messing())] + [tube('wu', [(0, 2.5, .09), (s * .3, 2.3, .09)], .03, messing()) for s in (-1, 1)] + [N.egg((x, y, .09), (r, r * .8, .03), messing()) for x, y, r in ((0, 3.45, .3), (-.26, 3.2, .2), (.26, 3.2, .2), (-.18, 3.6, .18), (.18, 3.6, .18))]
    show(ob)


@modell
def stammtresen():
    """Tresen aus einem halben Riesenstamm mit Ästen als Füßen, drei Felder lang, Platte leer"""
    ob = [grid('st', lambda u, v: ((u - .5) * 7.0, 1.25 + .95 * math.sin(v * math.pi * 2) * (1 + .05 * math.sin(u * 23)), .55 * math.cos(v * math.pi * 2) * (1 + .05 * math.sin(u * 17))), 24, 16, rinde())] + [box('en', (s * 3.48, 1.25, 0), (.06, 1.75, .9), kern(), .25) for s in (-1, 1)] + [box('pl', (0, 2.33, 0), (7.3, .2, 1.6), kern(), .06)]
    ob += [tube('fu', [(x, .6, z * .3), (x * 1.03, 0, z * .55)], .13, rinde(.8)) for x in (-2.8, 0, 2.8) for z in (-1, 1)] + [o for x, y in ((-2.2, 1.0), (-1.7, .8), (1.2, 1.1), (2.4, .85)) for o in pilz((x, y, .58), 1.0, (.44, .24, .08))] + [N.egg((x, 1.85, .42), (.45, .12, .16), moos()) for x in (-2.6, .2, 2.0)] + [tube('as', [(2.9, 1.5, .4), (3.2, 1.9, .75), (3.15, 2.15, .9)], .06, rinde())] + humpen((3.15, 1.75, .95), .1)
    show(ob)


@modell
def waldfenster():
    """Spitzbogenfenster aus Ästen mit Efeu und einem Vogel auf dem Sims"""
    m, ob = rinde(1.1), []
    l = prism('li', spitzbogen(1.5, 1.9), .03, tri('waldlicht', (.56, .62, .28), .8, 1.15, scale=3, rough=1), 0); l.location = (0, 2.1, .02); ob.append(l)
    ob += [tube('ra', [(s * .8, 2.0, .08), (s * .82, 3.0, .08), (s * .55, 3.85, .08), (0, 4.45, .08)], .08, m) for s in (-1, 1)] + [tube('sp', [(0, 2.1, .07), (0, 4.3, .07)], .035, m), tube('sq', [(-.75, 3.0, .07), (.75, 3.0, .07)], .035, m), box('ba', (0, 2.0, .15), (2.0, .14, .35), kiefer(.8), .04)]
    ob += [blatt((.85 - .05 * (i % 3) + .02 * i * (i % 2), 2.1 + .24 * i, .17), 1.7, i * 1.3, i % 2) for i in range(9)] + [blatt((.5 - .12 * i, 4.05 + .09 * i, .17), 1.6, i, (i + 1) % 2) for i in range(5)]
    v = tri('meise', (.14, .24, .40), .8, 1.2, rough=.9)
    ob += [N.egg((-.5, 2.22, .2), (.15, .11, .10), v), N.egg((-.38, 2.33, .2), (.08, .08, .075), v), N.egg((-.47, 2.19, .24), (.11, .08, .08), tri('gelb', (.56, .34, .05))), N.egg((-.29, 2.33, .2), (.035, .015, .015), ruß()), box('sw', (-.70, 2.25, .2), (.2, .03, .07), v, 0, (0, 0, -.2))]
    show(ob)


@modell
def efeu():
    """Efeugirlande mit getrockneten Blüten, hängt an der Wand (zwei Felder breit)"""
    q, ob = rnd(14), []
    Y = lambda x: 3.9 - .45 * math.sin(abs(x) / 2.2 * math.pi) - .05
    ob += [tube('ra', [(x, Y(x), .1) for x in [-2.2 + .27 * i for i in range(17)]], .03, rinde())] + [blatt((x + .08 * q.normal(), Y(x) - .1 * q.random(), .15 + .05 * q.random()), 1.7, 6.28 * q.random(), int(q.random() * 2)) for x in [-2.2 + .1 * i for i in range(45)]]
    ob += [N.egg((x, Y(x), .2), (.1, .1, .06), tri('bluete%d' % (i % 2), ((.54, .44, .30), (.44, .10, .14))[i % 2], rough=.9)) for i, x in enumerate((-2.1, -1.5, -.6, 0, .6, 1.5, 2.1))] + [tube('ha', [(s * 2.2, Y(2.2), .12), (s * 2.25, 3.2, .12), (s * 2.18, 2.8, .12)], .02, rinde()) for s in (-1, 1)] + [blatt((s * 2.22 + .08 * (-1) ** i, 3.75 - .16 * i, .15), 1.5, i * 1.7, i % 2) for s in (-1, 1) for i in range(6)]
    show(ob)


@modell
def vogelstube():
    """Bodos Pflegeplatz für verletzte Vögel: Nisthäuser, Nest mit Küken, Körner und Verband (zwei Felder breit)"""
    m = kiefer()
    ob = [box('pl', (0, 1.5, 0), (4.4, .16, 1.3), m, .04)] + [tube('be', [(x, 1.45, z * .45), (x * 1.06, 0, z * .55)], .09, rinde()) for x in (-1.9, 1.9) for z in (-1, 1)]
    for x, c in ((-1.6, 0), (-.7, 2)):
        ob += [box('ha', (x, 2.0, -.2), (.6, .8, .6), kiefer(1.15), .03)] + [box('da', (x + s * .2, 2.52, -.2), (.55, .06, .8), tuch(c), .01, (0, 0, -s * .65)) for s in (-1, 1)] + [N.egg((x, 2.1, .1), (.13, .13, .03), ruß()), tube('sg', [(x, 1.85, .1), (x, 1.85, .3)], .025, kern())]
    def vogel(p, c, k=1.0, s=1):
        v = tri('vogel%d' % c, ((.14, .24, .40), (.42, .12, .06), (.28, .20, .12))[c], .8, 1.2, rough=.9); x, y, z = p
        return [N.egg((x, y + .1 * k, z), (.15 * k, .11 * k, .1 * k), v), N.egg((x + s * .12 * k, y + .22 * k, z), (.08 * k, .08 * k, .075 * k), v), N.egg((x + s * .21 * k, y + .22 * k, z), (.035 * k, .015, .015), ruß()), box('sw', (x - s * .2 * k, y + .12 * k, z), (.2 * k, .03, .07 * k), v, 0, (0, 0, -s * .2))]
    ob += vogel((-1.6, 2.72, -.2), 0) + vogel((1.75, 1.58, .2), 1, 1.1, -1) + [reif(1.69, .12, .025, linen(), 1.78, .2)]
    ob += [tube('ne', [(.5 + (.34 + .02 * (i % 2)) * math.cos(a), 1.62 + .06 * i, .05 + .32 * math.sin(a)) for a in [j * .66 for j in range(11)]], .045, rinde()) for i in range(4)] + [o for i in range(3) for o in (N.egg((.38 + .13 * i, 1.84, .02 + .08 * (i % 2)), (.09, .1, .09), tri('kueken', (.52, .42, .22), rough=1)), N.egg((.38 + .13 * i, 1.92, .11 + .08 * (i % 2)), (.035, .035, .05), tri('gelb', (.56, .34, .05))))]
    ob += [an(lathe('sc', [(.001, 0), (.15, 0), (.27, .13), (.23, .13), (.001, .08)], N.clay(), 14), (1.15, 1.58, .3)), N.egg((1.15, 1.67, .3), (.21, .05, .21), strohr()), tube('ve', [(1.15, 1.66, -.3), (1.55, 1.66, -.3)], .09, linen()), box('kf', (0, .35, 0), (1.3, .6, .9), kiefer(.85), .03), N.egg((0, .66, 0), (.55, .12, .36), strohr())]
    show(ob)


@modell
def baumschule():
    """Junge Bäumchen in Töpfen, Gießkanne und ein Schild, Bodos Ersatz für gefällte Bäume"""
    ob = [box('ki', (0, .22, -.3), (2.1, .4, .8), kiefer(.85), .03)]
    for i, (x, z, h) in enumerate(((-.72, -.3, 1.5), (0, -.3, 1.9), (.72, -.3, 1.3), (-.45, .55, .9), (.3, .6, 1.1))):
        y = .42 if z < 0 else 0
        ob += [an(lathe('to', [(.001, 0), (.18, 0), (.25, .34), (.21, .34), (.001, .28)], N.clay(), 12), (x, y, z)), tube('st', [(x, y + .28, z), (x + .03, y + h, z)], .025, rinde())]
        if i % 2 == 0:
            ob += [an(lathe('ta', [(.30 * (1 - j / 4.5), 0), (.02, .32)], tri('tanne', (.05, .15, .05), .6, 1.4, scale=16, rough=1), 9), (x + .01, y + h * .42 + j * .2 * h / 1.5, z)) for j in range(4)]
        else:
            ob += [blatt((x + .22 * math.cos(j * 2.4), y + h * .55 + .06 * j * h, z + .22 * math.sin(j * 2.4)), 1.6, j * 2.4, j % 2) for j in range(10)]
    ob += [an(lathe('ka', [(.001, 0), (.2, 0), (.2, .36), (.17, .36), (.001, .3)], tri('kupfer', (.50, .20, .09), rough=.25), 14), (.9, 0, .6)), tube('tu', [(1.08, .1, .6), (1.3, .4, .62), (1.36, .46, .62)], .035, tri('kupfer', (.50, .20, .09), rough=.25)), tube('he', [(.72, .3, .6), (.9, .58, .6), (1.05, .33, .6)], .02, iron())]
    show(ob)


@modell
def beerenpresse():
    """Spindelpresse für Beerenwein mit Holzkorb, Bottich und vollen Flaschen"""
    m = kiefer(.9)
    ob = [box('fu', (-.2, .14, 0), (1.9, .28, 1.3), m, .05)] + [box('pf', (-.2 + s * .82, 1.6, -.1), (.2, 2.9, .24), m, .04) for s in (-1, 1)] + [box('qu', (-.2, 2.95, -.1), (2.1, .34, .38), m, .05)]
    ob += [box('st', (-.2 + .52 * math.cos(a), .92, -.1 + .52 * math.sin(a)), (.12, 1.0, .05), kiefer(1.1), .01, (0, -a + math.pi / 2, 0)) for a in [i * math.pi / 8 for i in range(16)]] + [reif(y, .56, .03, iron(), -.2, -.1) for y in (.6, 1.25)] + [an(lathe('be', [(.48, 1.2), (.001, 1.28)], tri('beerenbrei', (.26, .03, .10), .5, 1.4, scale=14, rough=.3), 16), (-.2, 0, -.1)), box('dr', (-.2, 1.45, -.1), (.85, .12, .85), m, .03), tube('sp', [(-.2, 1.45, -.1), (-.2, 3.5, -.1)], .09, iron()), tube('ku', [(-.75, 3.45, -.1), (.35, 3.45, -.1)], .045, kern())]
    sa = tri('beerensaft', (.30, .02, .08), rough=.06)
    ob += [tube('ri', [(-.2, .36, .5), (-.2, .32, .8)], .05, m), tube('sf', [(-.2, .32, .82), (-.2, .15, .86)], .025, sa), an(lathe('bo', [(.001, 0), (.3, 0), (.34, .26), (.3, .26), (.001, .2)], m, 14), (-.2, 0, .95)), an(lathe('bs', [(.001, .2), (.3, .2)], sa, 14), (-.2, 0, .95))] + [an(lathe('fl', [(.001, 0), (.1, 0), (.11, .32), (.04, .46), (.04, .6), (.001, .6)], sa, 10), (.95, 0, -.3 + .3 * i)) for i in range(4)]
    show(ob)


@modell
def plankentisch():
    """Langer Tisch aus einer Baumplanke mit krummer Kante, Kürbissuppe, Brot und Beerenkrug (zwei Felder breit)"""
    ob = [grid('pl', lambda u, v: ((u - .5) * 4.6, 1.5 + (.1 if .25 < v < .75 else -.06 if v in (0, 1) else .1), (abs(2 * v - 1) * 2 - 1) * (.75 + .07 * math.sin(u * 11) + .05 * math.sin(u * 23 + 1)) * (1)), 20, 4, kern()), box('pk', (0, 1.5, 0), (4.5, .18, 1.35), kern(), .05)] + [o for x in (-1.6, 1.6) for z in (-1, 1) for o in wurzel((x * 1.12, 0, z * .55), (x * .9, 1.45, z * .25), .09, int(5 + x + z))]
    for x, z in ((-1.3, .3), (.2, -.3), (1.4, .3)):
        ob += [an(lathe('sc', [(.001, 0), (.14, 0), (.28, .16), (.24, .16), (.001, .1)], N.clay(), 14), (x, 1.6, z)), N.egg((x, 1.71, z), (.23, .03, .23), tri('kuerbissuppe', (.60, .28, .04), rough=.3)), tube('lo', [(x + .1, 1.74, z), (x + .36, 1.88, z + .06)], .02, kern())]
    ob += [N.egg((-.5, 1.74, .15), (.34, .17, .22), tri('brot', (.40, .22, .08), .7, 1.2, scale=5)), an(lathe('kr', [(.001, 0), (.17, 0), (.22, .25), (.12, .48), (.15, .55), (.001, .5)], N.clay(), 14), (.85, 1.6, -.15)), N.egg((-1.9, 1.7, -.2), (.15, .11, .13), tri('walnuss', (.34, .20, .09), .6, 1.3, scale=12, rough=.9))] + laterne((1.95, 1.6, -.2), .7)
    show(ob)


@modell
def horntafel():
    """Jagdhörner, Ferngläser und Meldebrett der Waldwache an der Wand"""
    ob = [box('br', (0, 3.0, .05), (2.2, 1.7, .08), kiefer(.85), .03), box('ra', (0, 3.88, .08), (2.3, .1, .14), kiefer(.65), .02)]
    h = tri('horn', (.42, .32, .20), .6, 1.3, rough=.4)
    for x, y in ((-.65, 3.35), (-.65, 2.7)):
        ob += [tube('ho', [(x - .4, y + .1, .18), (x - .1, y - .15, .2), (x + .25, y - .05, .2), (x + .42, y + .2, .18)], .085, h), reif(0, .1, .02, messing()), tube('rb', [(x - .3, y, .2), (x, y + .42, .14), (x + .3, y + .05, .2)], .015, leather('riemen', (.20, .09, .04)))]; ob[-2].location = (x + .42, y + .22, .18)
    ob += [box('ze', (.45 + .25 * (i % 2), 3.45 - .42 * i, .11), (.55, .4, .015), linen(), 0, (0, 0, .08 * (-1) ** i)) for i in range(3)] + [box('zs', (.45 + .25 * (i % 2), 3.53 - .42 * i - .07 * j, .125), (.38, .02, .01), ruß(), 0) for i in range(3) for j in range(3)] + [N.egg((.45 + .25 * (i % 2), 3.6 - .42 * i, .14), (.03, .03, .03), tuch(0)) for i in range(3)]
    show(ob)


@modell
def auf_pfeile():
    """Auf Finns Tresen: Pfeilbündel, Holzkasten mit Spitzen, Sehnenrollen und Gänsefedern (zwei Felder breit)"""
    def buendel(x, z, r, c, n=9):
        o = [reif(.11, .1, .02, linen(), 0, 0)]; o = []
        for i in range(n):
            a = i * 2.4; d = .035 * math.sqrt(i); y = .1 + d * math.sin(a); q = d * math.cos(a); P = lambda l: (x + l * math.cos(r) - q * math.sin(r), y, z + l * math.sin(r) + q * math.cos(r))
            o += [tube('sf', [P(-.65), P(.6)], .013, kern()), box('fe', P(-.55), (.2, .09, .012), tuch(c), 0, (0, -r, 0)), tube('sp', [P(.6), P(.7)], .02, iron())]
        return o + [tube('bd', [(x - .04 * math.sin(r) + .12 * math.cos(a) * -math.sin(r), .1 + .12 * math.sin(a), z + .12 * math.cos(a) * math.cos(r)) for a in [k * .7 for k in range(10)]], .018, linen())]
    ob = buendel(-1.25, .2, .15, 0) + buendel(-1.1, -.3, -.1, 3) + [box('kb', (.3, .07, .05), (.95, .14, .65), kiefer(.8), .02)] + [box('kt', (.3 + d, .15, .05), (.03, .06, .62), kiefer(.6), 0) for d in (-.16, .16)]
    ob += [N.egg((.0 + .3 * (i % 3) + .03 * (i // 3 % 2), .16, -.12 + .09 * (i // 3)), (.05, .03, .03), iron()) for i in range(12)] + [reif(.05 + .06 * k, .13 - .015 * k, .035, linen(), 1.15, -.2) for k in range(3)] + [reif(.05 + .06 * k, .11, .035, tri('sehne', (.34, .20, .09)), 1.5, -.12) for k in range(2)]
    ob += [N.egg((1.1 + .14 * i, .04 + .015 * i, .28), (.05, .018, .27), schnee(), (0, .5 - .25 * i, 0)) for i in range(4)]
    show(ob)


# ---------------------------------------------------------------- Glutwacht: Zeltstoff, Eisen, Basalt und Asche
def basalt(k=1.0):
    return tri('basalt%d' % int(k * 10), (.12 * k, .105 * k, .10 * k), .5, 1.5, scale=5, rough=.9, bump=.7)


def zelt(k=1.0):
    return tri('zeltstoff%d' % int(k * 10), (.40 * k, .34 * k, .22 * k), .75, 1.15, scale=10, rough=1)


def schuppe(k=1.0):
    return tri('schuppe%d' % int(k * 10), (.34 * k, .07 * k, .03 * k), .5, 1.5, scale=7, rough=.4, bump=.6)


def gluttuch():
    return tri('gluttuch', (.40, .07, .03), .75, 1.2, scale=6, rough=1)


def striche(x, y, z, n, k=1.0, m=None):
    """Strichliste: je vier Striche und ein Querstrich"""
    m = m or linen(); o = []
    for i in range(n):
        g, j = divmod(i, 5); q = x + g * .34 * k
        o.append(box('sr', (q + .055 * k * j, y, z), (.018 * k, .2 * k, .01), m, 0) if j < 4 else box('sq', (q + .085 * k, y, z + .005), (.27 * k, .018 * k, .01), m, 0, (0, 0, .5)))
    return o


@modell
def feldbett():
    """Klappbares Feldbett aus Zeltstoff mit Wolldecke und Soldatenkiste am Fußende (zwei Felder lang)"""
    ob = [grid('li', lambda u, v: ((u - .5) * 1.7, .92 - .12 * math.sin(u * math.pi), (v - .5) * 3.5 - .35), 8, 6, zelt()), pil((0, 1.02, -1.75), (1.3, .3, .6), linen(), 4), pil((0, .97, .15), (1.72, .22, 2.3), cl(1), 7)] + [tube('ho', [(s * .87, .92, -2.15), (s * .87, .92, 1.45)], .06, kiefer()) for s in (-1, 1)]
    ob += [tube('kr', [(s * .85, .92, z), (-s * .7, 0, z + .03 * s)], .05, kiefer(.8)) for s in (-1, 1) for z in (-1.9, -.35, 1.2)] + [box('bo', (0, .99 + .0, .9), (1.74, .05, .12), cl(2), 0)]
    ob += [box('ki', (0, .34, 1.85), (1.35, .6, .62), kiefer(.9), .04), box('kd', (0, .68, 1.85), (1.42, .1, .68), kiefer(.75), .03), box('ks', (0, .52, 2.17), (.16, .2, .04), iron(), .01)] + [box('kb', (x, .36, 1.85), (.07, .66, .66), iron(), 0) for x in (-.45, .45)] + [pil((-.3, .8, 1.85), (.5, .14, .42), zelt(1.2), 4)]
    show(ob)


@modell
def lagetisch():
    """Lagetisch der Feste: Aschenberge aus Sand, Burgen und Fähnchen, ein kleiner roter Drache (zwei Felder breit)"""
    m, ob = kiefer(.75), []
    sand = tri('aschesand', (.30, .26, .22), .6, 1.3, scale=6, rough=1)
    ob += [box('bo', (0, 1.35, 0), (4.4, .14, 1.9), m, .03)] + [box('rx', (0, 1.52, s * .92), (4.4, .26, .1), m, .03) for s in (-1, 1)] + [box('rz', (s * 2.16, 1.52, 0), (.1, .26, 1.9), m, .03) for s in (-1, 1)] + [box('be', (x, .66, z), (.18, 1.32, .18), m, .03) for x in (-1.95, 1.95) for z in (-.75, .75)] + [box('st', (0, .35, 0), (3.8, .1, .12), m, .02)]
    ob += [grid('sa', lambda u, v: ((u - .5) * 4.2, 1.50 + .07 * math.sin(u * 9) * math.cos(v * 6) + .55 * math.exp(-((u - .8) ** 2 * 60 + (v - .3) ** 2 * 14)) + .36 * math.exp(-((u - .62) ** 2 * 90 + (v - .55) ** 2 * 20)), (v - .5) * 1.75), 26, 12, sand)]
    ob += glut((1.26, 1.98, -.35), .09, 5)
    for x, z, k in ((-1.5, -.3, 1), (-.3, .45, .8)):
        ob += [box('bg', (x, 1.68, z), (.36 * k, .26 * k, .3 * k), stein('bruch', .9), .01)] + [an(lathe('tu', [(.075 * k, 0), (.075 * k, .42 * k), (.10 * k, .42 * k), (.001, .6 * k)], stein('bruch', .9), 8), (x + a * .18 * k, 1.56, z + b * .15 * k)) for a in (-1, 1) for b in (-1, 1)]
    for i, (x, z, c) in enumerate(((-1.0, .3, 3), (-.75, -.5, 3), (.2, -.3, 0), (.5, .55, 0), (1.75, .5, 0), (-1.85, .55, 3))):
        ob += [tube('fs', [(x, 1.5, z), (x, 1.95, z)], .014, iron()), box('ff', (x + .11, 1.88, z), (.2, .13, .01), tuch(c), 0)]
    d = schuppe(1.2)
    ob += [tube('dk', [(.95, 1.86, .35), (1.12, 1.90, .28), (1.3, 1.95, .2), (1.42, 2.12, .2)], .055, d), N.egg((1.48, 2.16, .2), (.1, .055, .055), d)] + [prism('fl', [(0, 0), (.32, .22), (.24, 0), (.14, .03)], .015, d, 0) for _ in (0, 1)]
    ob[-1].location, ob[-2].location = (1.1, 1.96, .36), (1.12, 1.96, .18)
    ob += laterne((-1.95, 1.64, -.7), .6)
    show(ob)


@modell
def glutbecken():
    """Eiserner Feuerkorb auf drei Beinen mit glühenden Kohlen"""
    i, ob = iron(), []
    ob += [tube('be', [(.55 * math.cos(a), 0, .55 * math.sin(a)), (.30 * math.cos(a), .9, .30 * math.sin(a)), (.52 * math.cos(a), 1.75, .52 * math.sin(a))], .04, i) for a in (.5, 2.6, 4.7)] + [an(lathe('sc', [(.001, 1.0), (.3, 1.02), (.42, 1.2), (.38, 1.2), (.001, 1.08)], i, 14), (0, 0, 0)), reif(1.45, .47, .03, i), reif(1.72, .52, .035, i), reif(.45, .42, .022, i)] + [tube('st', [(.42 * math.cos(a), 1.15, .42 * math.sin(a)), (.52 * math.cos(a), 1.75, .52 * math.sin(a))], .018, i) for a in [k * .628 for k in range(10)]]
    ob += glut((0, 1.25, 0), .36, 14) + glut((0, 1.42, 0), .25, 8) + flame((0, 1.5, 0), .75, .26, 2, 3)
    show(ob)


@modell
def aschekamin():
    """Kamin aus schwarzem Basalt, glühende Fugen und ein Drachenschädel als Sims"""
    q, b, g, ob = rnd(21), basalt(), tri('lavafuge', (.95, .22, .02), .7, 1.3, rough=1), []
    ob += [box('ke', (0, 1.0, -.75), (1.5, 1.9, .1), ruß(), 0), box('so', (0, .1, .05), (2.5, .2, 1.9), basalt(1.3), .05), box('gl', (0, 2.0, -.66), (1.9, 3.6, .2), g, 0)]
    for r in range(8):
        y = .42 + r * .47
        for x in ((-.93, .93) if y < 1.8 else (-.85, -.28, .28, .85) if r % 2 else (-.95, -.48, 0, .48, .95)):
            w = (.56 if y < 1.8 else .54 if r % 2 else .44)
            ob.append(box('bl', (x + .01 * q.normal(), y, -.42 + .05 * q.normal()), (w, .435, .8), b, .06, (0, .04 * q.normal(), .02 * q.normal())))
    k = tri('drachenbein', (.44, .36, .24), .55, 1.25, scale=5, rough=.7)
    ob += [box('si', (0, 1.93, -.1), (2.5, .16, 1.05), basalt(1.3), .04), N.egg((0, 2.3, .05), (.36, .27, .38), k), N.egg((0, 2.2, .46), (.22, .15, .32), k)] + [N.egg((s * .17, 2.36, .36), (.09, .08, .07), g) for s in (-1, 1)] + [tube('ho', [(s * .24, 2.48, -.05), (s * .52, 2.72, -.2), (s * .62, 3.02, -.2)], .07, k) for s in (-1, 1)] + [tube('za', [(s * (.08 + .05 * j), 2.12, .74 - .12 * j), (s * (.08 + .05 * j), 2.02, .76 - .12 * j)], .025, linen()) for s in (-1, 1) for j in range(3)]
    ob += glut((0, .24, -.25), .5, 16) + flame((0, .36, -.25), 1.0, .32, 2, 5)
    show(ob)


@modell
def glutbanner():
    """Banner der Glutwacht: goldene Flamme über gekreuzten Schwertern, unten angesengt"""
    ob = [tube('st', [(-.8, 4.3, .1), (.8, 4.3, .1)], .045, iron())] + [N.egg((s * .84, 4.3, .1), (.05, .1, .05), iron()) for s in (-1, 1)]
    p = prism('tu', [(-.66, 0), (.66, 0), (.66, -2.3), (.45, -2.1), (.28, -2.42), (.05, -2.2), (-.15, -2.5), (-.36, -2.15), (-.52, -2.38), (-.66, -2.2)], .03, gluttuch(), 0); p.location = (0, 4.25, .06); ob.append(p)
    f = prism('fl', [(-.28, 0), (-.36, .34), (-.2, .62), (-.16, .44), (0, .98), (.12, .6), (.2, .72), (.34, .3), (.26, 0), (0, -.12)], .02, messing(), 0); f.location = (0, 3.0, .09); ob.append(f)
    g = prism('fi', [(-.12, 0), (-.15, .2), (0, .5), (.14, .18), (.1, 0)], .02, gluttuch(), 0); g.location = (0, 3.02, .11); ob.append(g)
    ob += [tube('sw', [(-s * .42, 2.25, .09), (s * .42, 2.92, .09)], .025, iron()) for s in (-1, 1)] + [tube('pa', [(-s * .38, 2.44, .1), (-s * .26, 2.26, .1)], .022, messing()) for s in (-1, 1)] + [box('kr', (0, 4.17, .085), (1.3, .05, .01), messing(), 0)]
    show(ob)


@modell
def schuppenwand():
    """Trophäe der Feste: abgeworfene Drachenschuppen und eine Kralle auf einer Eisentafel"""
    q, ob = rnd(4), [box('ta', (0, 3.0, .05), (1.7, 1.9, .07), kiefer(.6), .03)] + [box('eb', (0, 3.0 + s * .92, .08), (1.8, .12, .08), iron(), .01) for s in (-1, 1)]
    for r in range(4):
        for c in range(4 - r % 2):
            p = prism('sc', [(0, -.32), (.2, -.12), (.22, .12), (0, .2), (-.22, .12), (-.2, -.12)], .05, schuppe(.7 + .25 * (c + r) % .8), .015); p.location = (-.54 + .36 * c + .18 * (r % 2), 3.62 - .30 * r, .12 + .03 * (3 - r)); ob.append(p)
    ob += [tube('kr', [(-.35, 2.42, .15), (0, 2.5, .28), (.3, 2.4, .3), (.45, 2.2, .26)], .085, tri('kralle', (.07, .06, .05), rough=.25)), box('pl', (0, 2.18, .1), (.5, .12, .03), messing(), 0)]
    show(ob)


@modell
def feldkueche():
    """Ruriks Gulaschkanone: eiserner Kessel auf Rädern mit Schornstein, Töpfen und Kellen (zwei Felder breit)"""
    i = iron()
    ob = [box('ka', (0, .95, -.05), (2.6, .9, 1.2), i, .05), box('ob', (0, 1.44, -.05), (2.8, .1, 1.35), iron(), .03)]
    ob += [tube('ac', [(-1.0, .5, -.75), (-1.0, .5, .78)], .06, i)] + [o for z in (-.78, .8) for o in [tube('ra', [(-1.0 + .5 * math.cos(a), .5 + .5 * math.sin(a), z) for a in [k * .393 for k in range(17)]], .055, kiefer(.7))] + [tube('sp', [(-1.0, .5, z), (-1.0 + .48 * math.cos(a), .5 + .48 * math.sin(a), z)], .03, kiefer(.8)) for a in [k * .785 for k in range(8)]]] + [tube('fu', [(1.1, .6, z), (1.15, 0, z)], .05, i) for z in (-.5, .5)] + [tube('de', [(1.3, .75, 0), (2.1, .9, 0)], .05, kiefer(.8))]
    ob += [an(lathe('ke', [(.001, .1), (.52, .1), (.56, .5), (.5, .62), (.44, .6), (.001, .44)], tri('kupfer', (.50, .20, .09), rough=.25), 18), (-.45, 1.42, -.05)), an(lathe('su', [(.001, 1.99), (.43, 1.97)], tri('eintopf', (.36, .17, .05), .5, 1.5, scale=16, rough=.35), 16), (-.45, 0, -.05)), tube('kl', [(-.6, 1.95, .1), (-.1, 2.75, .25)], .03, kern())] + [N.egg((-.45 + .25 * math.cos(a), 2.0, -.05 + .22 * math.sin(a)), (.06, .035, .06), tri('ruebe', (.55, .22, .03))) for a in (.3, 1.7, 3.0, 4.6)]
    ob += [an(lathe('t2', [(.001, 0), (.26, 0), (.28, .34), (.24, .34), (.001, .2)], i, 14), (.5, 1.5, .2)), an(lathe('de', [(.27, .36), (.1, .46), (.001, .46)], i, 14), (.5, 1.5, .2)), N.egg((.5, 2.0, .2), (.05, .05, .05), messing()), tube('sr', [(.95, 1.45, -.35), (.95, 3.2, -.35)], .14, i), an(lathe('hu', [(.24, 3.3), (.001, 3.5)], i, 12), (.95, 0, -.35))]
    ob += [box('kt', (.55, .95, .57), (.75, .5, .06), iron(), .02)] + [box('gs', (.55, .85 + .1 * j, .61), (.5, .035, .02), tri('lavafuge', (.95, .22, .02), rough=1), 0) for j in range(3)] + [tube('ga', [(-1.3, 1.36, .66), (.2, 1.36, .66)], .02, i)] + [o for x in (-1.1, -.8, -.5) for o in (tube('lo', [(x, 1.36, .68), (x, .95, .7)], .018, i), N.egg((x, .9, .71), (.08, .09, .04), i))]
    show(ob)


@modell
def aschenroggen():
    """Graue Roggengarben aus Aschenerde, eine Handmühle und eine Schale Mehl"""
    q, h, ob = rnd(8), tri('aschenhalm', (.34, .29, .20), .6, 1.3, scale=14, rough=1), []
    for gx, gz, n in ((-.55, -.35, 20), (.1, -.5, 18)):
        for j in range(n):
            a = q.random() * 6.28; r = .05 + .2 * q.random(); ob += [tube('ha', [(gx + 1.3 * r * math.cos(a), 0, gz + 1.3 * r * math.sin(a)), (gx + .45 * r * math.cos(a), .95, gz + .45 * r * math.sin(a)), (gx + 1.8 * r * math.cos(a), 1.9 + .2 * q.random(), gz + 1.8 * r * math.sin(a))], .018, h)]; e = ob[-1]; ob.append(N.egg((gx + 1.95 * r * math.cos(a), 2.05 + .1 * q.random(), gz + 1.95 * r * math.sin(a)), (.045, .16, .045), h))
        ob.append(reif(.95, .17, .04, linen(), gx, gz))
    s = basalt(2.2)
    ob += [an(lathe('m1', [(.001, 0), (.5, 0), (.52, .25), (.001, .25)], s, 18), (.5, 0, .5)), an(lathe('m2', [(.001, 0), (.44, 0), (.43, .2), (.12, .24), (.001, .2)], basalt(2.8), 18), (.5, .27, .5)), tube('gr', [(.78, .45, .55), (.78, .85, .55)], .035, kern()), N.egg((.5, .30, .5), (.56, .045, .56), linen())]
    ob += [an(lathe('sa', [(.001, 0), (.22, 0), (.34, .2), (.3, .2), (.001, .12)], kern(), 14), (-.5, 0, .6)), N.egg((-.5, .17, .6), (.27, .09, .27), linen())]
    show(ob)


@modell
def feldschertisch():
    """Behandlungstisch des Feldschers: Lederriemen, sauberes Tuch, Werkzeug und eine Waschschale (zwei Felder breit)"""
    m, l, ob = kiefer(.85), leather('riemen', (.20, .09, .04)), []
    ob += [box('pl', (0, 1.5, 0), (4.3, .18, 1.5), m, .05), box('tu', (-.35, 1.6, 0), (2.6, .03, 1.56), linen(), 0), pil((-1.35, 1.72, 0), (.6, .24, 1.0), linen(), 4)] + [box('bx', (-.35, 1.28, s * .785), (2.6, .6, .015), linen(), 0) for s in (-1, 1)] + [box('be', (x, .7, z), (.17, 1.4, .17), m, .03) for x in (-1.9, 1.9) for z in (-.55, .55)] + [box('ri', (x, 1.63, 0), (.13, .03, 1.58), l, 0) for x in (-.7, .5)] + [box('sn', (x, 1.65, .35), (.18, .03, .14), messing(), 0) for x in (-.7, .5)]
    ob += [box('rl', (1.55, 1.61, .25), (.85, .03, .75), l, .01)] + [tube('wz', [(1.25 + .15 * j, 1.65, .0), (1.25 + .15 * j, 1.65, .5 - .06 * (j % 2))], .022, (iron(), messing())[j % 2]) for j in range(5)] + [an(lathe('sc', [(.001, 0), (.15, 0), (.3, .16), (.26, .16), (.001, .07)], messing(), 16), (1.6, 1.6, -.42)), an(lathe('wa', [(.001, .12), (.23, .12)], tri('wasser', (.20, .34, .38), rough=.05), 14), (1.6, 1.6, -.42))]
    ob += [box('rb', (0, .4, 0), (3.8, .1, 1.1), m, .02)] + [rolle_k((-1.2 + .33 * j, .58, .1), .7, .13, 4, 1.57) if False else tube('vb', [(-1.3 + .33 * j, .58, -.3), (-1.3 + .33 * j, .58, .35)], .13, linen()) for j in range(5)] + [an(lathe('ei', [(.001, 0), (.27, 0), (.33, .5), (.29, .5), (.001, .1)], kiefer(), 14), (1.1, .45, 0))]
    show(ob)


@modell
def arzneischrank():
    """Arzneischrank mit grünem Blatt auf der Tür, Glasfläschchen, Salbentiegeln und Brandwundentüchern"""
    m, ob = tri('weissholz', (.46, .42, .33), .75, 1.1, scale=6, rough=.8), []
    ob += [box('se', (s * 1.0, 1.9, -.3), (.1, 3.7, .75), m, .03) for s in (-1, 1)] + [box('rw', (0, 1.9, -.65), (2.0, 3.7, .06), m, 0)] + [box('bo', (0, y, -.3), (2.0, .08, .75), m, .01) for y in (.1, 1.5, 2.25, 3.0, 3.72)] + [box('tu', (x, .8, .1), (.96, 1.3, .06), m, .03) for x in (-.49, .49)] + [N.egg((x, .85, .15), (.05, .05, .04), messing()) for x in (-.1, .1)]
    ob += [N.egg((-.49, .95, .14), (.17, .28, .02), tri('blattgruen', (.10, .28, .08), rough=.9)), N.egg((.49, .95, .14), (.17, .28, .02), tri('blattgruen', (.10, .28, .08), rough=.9))] + [tube('st', [(x, .55, .16), (x, 1.15, .165)], .016, linen()) for x in (-.49, .49)]
    for j in range(5):
        ob += phiole((-.72 + .35 * j, 1.55, -.2), j % 3, 1.0)
        ob += [an(lathe('ti', [(.001, 0), (.13, 0), (.14, .2), (.15, .2), (.15, .26), (.001, .28)], (N.clay(), linen(), kachel(1))[j % 3], 12), (-.72 + .35 * j, 2.29, -.2))]
    ob += [box('tk', (-.55, 3.1 + .11 * j, -.25), (.7, .1, .5), (linen(), zelt(1.3))[j % 2], .03) for j in range(4)] + [tube('vr', [(.1 + .28 * j, 3.17, -.4), (.1 + .28 * j, 3.17, -.05)], .125, linen()) for j in range(3)] + [tube('v2', [(.24, 3.39, -.4), (.24, 3.39, -.05)], .125, linen())]
    show(ob)


@modell
def kruecken():
    """Krücken, Beinschienen und eine aufgestellte Trage, an die Wand gelehnt"""
    m, ob = kern(), []
    ob += [tube('tr', [(x, 0, .25), (x, 3.9, -.45)], .055, kiefer()) for x in (-.95, -.05)] + [grid('ts', lambda u, v: (-.95 + .9 * u, .5 + 2.9 * v, .17 - .52 * v - .08 * math.sin(u * math.pi)), 6, 4, zelt(1.15))]
    for x, h in ((.35, 2.5), (.8, 2.35)):
        ob += [tube('k1', [(x, 0, .4), (x, .9, .2), (x - .13, h * .6, .05), (x - .13, h, -.1)], .035, m), tube('k2', [(x, .9, .2), (x + .13, h * .6, .05), (x + .13, h, -.1)], .035, m), tube('kg', [(x - .13, h * .62, .04), (x + .13, h * .62, .04)], .035, m), tube('ka', [(x - .24, h, -.1), (x + .24, h, -.1)], .075, leather('polster', (.24, .12, .05)))]
    ob += [box('sc', (.45 + .2 * j, .05 + .05 * (j % 2), .8), (.13, .05, 1.1), kiefer(1.15), .01, (0, .15 * j, 0)) for j in range(3)] + [tube('bi', [(.35, .15, .65), (.65, .2, .7), (.95, .13, .75)], .05, linen())]
    show(ob)


@modell
def strichwand():
    """Dieters Kalender: Strichliste bis zur Ablösung, ein Bild von zu Hause und ein Brief"""
    k = tri('kreide', (.56, .54, .48), rough=1)
    ob = [box('ta', (-.25, 3.0, .05), (1.7, 1.5, .07), tri('schiefer', (.10, .11, .11), .7, 1.3, rough=.9), .01)] + [box('rx', (-.25, 3.0 + s * .78, .07), (1.86, .1, .1), kiefer(.8), .02) for s in (-1, 1)] + [box('rz', (-.25 + s * .88, 3.0, .07), (.1, 1.5, .1), kiefer(.8), .02) for s in (-1, 1)]
    ob += [o for r, n in enumerate((20, 20, 20, 13)) for o in striche(-.95, 3.5 - .32 * r, .1, n, 1.0, k)] + [tube('kr', [(.45, 2.22, .12), (.6, 2.22, .12)], .02, k)]
    ob += [box('bi', (1.05, 3.4, .06), (.6, .7, .03), linen(), 0, (0, 0, -.06)), box('hi', (1.05, 3.45, .08), (.48, .45, .01), tri('himmelbild', (.28, .40, .46)), 0, (0, 0, -.06)), box('ha', (1.02, 3.35, .09), (.24, .18, .01), tri('hausbild', (.48, .32, .16)), 0), box('wi', (1.04, 3.24, .09), (.48, .08, .01), moos(), 0, (0, 0, -.06)), box('bf', (1.1, 2.65, .06), (.5, .6, .015), linen(), 0, (0, 0, .1))] + [box('zl', (1.1, 2.82 - .09 * j, .07), (.36 - .1 * (j == 4), .02, .01), ruß(), 0, (0, 0, .1)) for j in range(5)]
    d = prism('da', [(-.17, 0), (.17, 0), (0, .13)], .01, gluttuch(), 0); d.location = (1.02, 3.44, .095); ob.append(d)
    show(ob)


@modell
def inventarregal():
    """Gerds Regal: jedes Fach nummeriert, gleich große Kästen, Gläser mit Schrauben nach Größe sortiert"""
    m, ob = kiefer(.95), [box('se', (s * 1.12, 1.95, -.3), (.1, 3.9, .8), kiefer(.8), .02) for s in (-1, 1)] + [box('rw', (0, 1.95, -.68), (2.2, 3.9, .05), kiefer(.6), 0)]
    ob += [box('bo', (0, y, -.3), (2.2, .08, .8), m, .01) for y in (.12, 1.02, 1.92, 2.82, 3.85)] + [box('tr', (x, 1.02, -.3), (.05, 1.8, .78), m, 0) for x in (-.37, .37)]
    for r in range(2):
        for c in range(3):
            x, y = -.74 + .74 * c, .55 + .9 * r
            ob += [box('ka', (x, y, -.22), (.62, .7, .75), kiefer(1.2), .03), box('sc', (x, y + .12, .165), (.34, .2, .015), linen(), 0), N.egg((x, y - .15, .17), (.05, .05, .04), iron())] + [box('nr', (x - .1 + .08 * j, y + .12, .177), (.025, .12, .005), ruß(), 0) for j in range(c + 1)]
    ob += [o for j in range(5) for o in (an(lathe('gl', [(.001, 0), (.14, 0), (.15, .4), (.11, .46), (.001, .46)], tri('schrauben%d' % (j % 2), ((.22, .21, .20), (.34, .26, .12))[j % 2], .4, 1.7, scale=16 - 2 * j, rough=.3), 12), (-.84 + .42 * j, 1.97, -.2)), an(lathe('de', [(.13, 0), (.13, .08), (.001, .09)], kern(), 12), (-.84 + .42 * j, 2.43, -.2)))]
    ob += [box('bk', (-.9 + .17 * j, 3.22, -.25), (.14, .72, .5), leather('einband', (.24, .09, .05)), .01) for j in range(6)] + [box('rs', (-.9 + .17 * j, 3.3, .01), (.1, .12, .01), linen(), 0) for j in range(6)] + [an(lathe('he', [(.34, 0), (.33, .16), (.22, .34), (.001, .42)], iron(), 14), (.6, 2.87, -.2))]
    show(ob)


@modell
def zaehltisch():
    """Gerds Zähltisch: Rechenrahmen, aufgereihte Nägel, Inventarbuch und Federkiel (zwei Felder breit)"""
    m, ob = kiefer(.9), [box('pl', (0, 1.52, 0), (4.3, .16, 1.45), kiefer(.9), .04), box('bl', (0, 1.15, -.55), (3.7, .6, .1), kiefer(.8), .02)] + [box('be', (x, .72, z), (.17, 1.44, .17), kiefer(.8), .02) for x in (-1.9, 1.9) for z in (-.52, .52)]
    ob += [box('ra', (-1.35 + s * .5, 2.0, -.3), (.07, .8, .1), m, .01) for s in (-1, 1)] + [box('rq', (-1.35, y, -.3), (1.07, .07, .1), m, .01) for y in (1.63, 2.38)]
    for r in range(4):
        y = 1.78 + .16 * r; ob += [tube('dr', [(-1.83, y, -.3), (-.87, y, -.3)], .01, iron())] + [N.egg((-1.78 + .095 * j + (.3 if j > 3 + r % 3 else 0), y, -.3), (.042, .07, .07), (gluttuch(), messing(), tuch(3), kern())[r]) for j in range(8 - r % 2)]
    ob += [box('bu', (.1 + s * .33, 1.63, .15), (.64, .07, .9), linen(), .02, (0, 0, -s * .06)) for s in (-1, 1)] + [box('bz', (.1 + s * .33, 1.69, -.15 + .1 * j), (.44, .006, .02), ruß(), 0, (0, 0, -s * .06)) for s in (-1, 1) for j in range(7)] + [tube('na', [(1.05 + .1 * i, 1.63, -.35 + .28 * r), (1.05 + .1 * i, 1.63, -.16 + .28 * r)], .016 + .003 * r, iron()) for r in range(3) for i in range(9)]
    ob += [an(lathe('ti', [(.001, 0), (.1, 0), (.11, .1), (.05, .16), (.001, .14)], ruß(), 12), (.85, 1.6, -.5)), tube('fe', [(.85, 1.72, -.5), (1.0, 2.2, -.55)], .018, linen()), N.egg((1.0, 2.12, -.55), (.05, .2, .02), linen(), (0, 0, -.3))] + laterne((-1.95, 1.6, .4), .6)
    show(ob)


@modell
def kistenstapel():
    """Haargenau gestapelte Proviantkisten mit Strichen und Siegel, obenauf eine Laterne (zwei Felder breit)"""
    ob = [box('pa', (0, .06, 0), (4.0, .12, 1.4), kiefer(.7), .02)]
    for i, (x, y) in enumerate(((-1.28, 0), (0, 0), (1.28, 0), (-1.28, 1), (0, 1), (-1.28, 2))):
        m = kiefer((.95, 1.1, 1.0)[i % 3]); Y = .6 + .97 * y
        ob += [box('ki', (x, Y, 0), (1.18, .9, 1.2), m, .03)] + [box('lx', (x, Y + s * .38, .62), (1.2, .13, .05), kiefer(.75), .01) for s in (-1, 1)] + [box('lz', (x + s * .52, Y, .62), (.13, .9, .06), kiefer(.75), .01) for s in (-1, 1)] + striche(x - .28, Y, .635, 3 + 2 * i % 7, 1.1, ruß())
    ob += laterne((0, 2.05, 0), .9) + [pil((1.28, 1.2, 0), (1.05, .35, 1.0), zelt(), 4), tube('se', [(1.0, 1.2, .5), (1.0, 1.42, 0), (1.0, 1.2, -.5)], .025, linen())]
    show(ob)


@modell
def strohdrache():
    """Ilses Übungsgegner: ein Drachenwelpe aus Stroh und Sackleinen mit Holzhörnern und einem Pfeil im Po"""
    s, h, r, ob = tri('stroh', (.50, .36, .13), .7, 1.3, scale=14, rough=1), kiefer(), gluttuch(), []
    ob += [tube('pf', [(0, 0, 0), (0, 1.2, 0)], .09, h), box('kr', (0, .06, 0), (1.3, .12, .2), h, .02), box('k2', (0, .06, 0), (.2, .12, 1.3), h, .02), N.egg((0, 1.35, 0), (.45, .46, .62), s), tube('ha', [(0, 1.5, .4), (0, 1.95, .65), (0, 2.35, .68)], .2, s), N.egg((0, 2.45, .78), (.28, .25, .32), s), N.egg((0, 2.36, 1.08), (.18, .12, .2), s), tube('sw', [(0, 1.3, -.5), (.2, 1.0, -.95), (.55, .95, -1.1)], .12, s)]
    ob += [reif(y, .0, .0, linen()) for y in ()] + [tube('bi', [(.46 * math.cos(a), 1.35 + .46 * math.sin(a), z) for a in [k * .5 for k in range(14)]], .025, linen()) for z in (-.2, .2)] + [N.egg((q * .17, 2.55, 1.0), (.07, .08, .04), linen()) for q in (-1, 1)] + [N.egg((q * .17, 2.55, 1.04), (.035, .04, .02), ruß()) for q in (-1, 1)] + [tube('ho', [(q * .14, 2.66, .65), (q * .28, 2.95, .5)], .045, h) for q in (-1, 1)]
    for q in (-1, 1):
        ob += [grid('fl', lambda u, v: (q * (.35 + .85 * u), 1.65 + .75 * u - v * (.55 + .2 * math.sin(u * 9)), -.05 - .2 * u), 8, 3, r), tube('fa', [(q * .32, 1.65, -.05), (q * 1.2, 2.42, -.25)], .03, h)]
    for j in range(5):
        z = prism('za', [(-.09, 0), (.09, 0), (0, .2)], .03, r, 0); z.location = (0, 1.72 - .03 * j * j, .25 - .2 * j); z.rotation_euler = (0, 0, 1.57); ob.append(z)
    ob += [tube('pl', [(-.25, 1.5, -.4), (-.5, 1.85, -1.0)], .018, kern()), box('fe', (-.48, 1.82, -.95), (.02, .12, .2), tuch(3), 0, (-.5, .3, 0))]
    show(ob)


@modell
def drachenplan():
    """Ilses Plan an der Wand: Welpe von der Seite, Pfeile, Kringel und große Ausrufezeichen"""
    r, k, ob = tri('rotkreide', (.48, .08, .04), rough=1), ruß(), [box('pa', (0, 3.0, .04), (2.0, 1.6, .03), tri('packpapier', (.46, .36, .22), .8, 1.1, rough=1), 0, (0, 0, .03))]
    L = lambda P, m=k, d=.018: tube('li', [(x, y, .065) for x, y in P], d, m)
    ob += [L([(-.7, 2.7), (-.4, 2.85), (-.1, 3.05), (.2, 3.0), (.4, 3.2), (.5, 3.4), (.7, 3.38), (.72, 3.28), (.55, 3.25), (.48, 3.0), (.3, 2.75), (-.1, 2.72), (-.4, 2.72), (-.7, 2.7)]), L([(-.05, 3.05), (-.35, 3.5), (-.25, 3.3), (-.1, 3.4), (.02, 3.25), (.15, 3.35), (.15, 3.02)]), L([(.25, 2.76), (.28, 2.5), (.38, 2.48)]), L([(-.15, 2.74), (-.15, 2.5), (-.05, 2.48)]), L([(.52, 3.42), (.45, 3.58)]), N.egg((.6, 3.34, .07), (.025, .025, .01), k)]
    ob += [L([(.1 + .16 * math.cos(a), 2.87 + .13 * math.sin(a)) for a in [j * .6 for j in range(12)]], r, .016), L([(-.55, 2.38), (-.02, 2.8)], r), L([(-.12, 2.82), (-.02, 2.8), (-.05, 2.68)], r)] + [o for j in range(3) for o in (L([(-.85 + .13 * j, 3.6), (-.85 + .13 * j, 3.4)], r, .022), N.egg((-.85 + .13 * j, 3.33, .07), (.022, .022, .01), r))] + [N.egg((s * .93, 3.73 + s * .03, .07), (.05, .05, .03), iron()) for s in (-1, 1)] + [tube('do', [(.75, 2.5, .05), (.62, 2.62, .25)], .03, iron()), tube('dg', [(.62, 2.62, .25), (.5, 2.72, .42)], .045, leather('griff', (.2, .09, .04)))]
    show(ob)


@modell
def marketenderkarren():
    """Hannes Verkaufswagen mit gestreifter Plane, Würsten, Bändern, Töpfen und Seife (drei Felder breit)"""
    m, ob = kiefer(), [box('wa', (0, 1.05, 0), (5.8, .5, 1.5), kiefer(.95), .04), box('pl', (0, 1.34, 0), (6.1, .1, 1.75), kiefer(1.15), .03)]
    for z in (-.85, .87):
        for x in (-1.9, 1.9):
            ob += [tube('ra', [(x + .58 * math.cos(a), .6 + .58 * math.sin(a), z) for a in [k * .393 for k in range(17)]], .06, kiefer(.7))] + [tube('sp', [(x, .6, z), (x + .55 * math.cos(a), .6 + .55 * math.sin(a), z)], .035, m) for a in [k * .785 for k in range(8)]] + [N.egg((x, .6, z), (.1, .1, .08), iron())]
    ob += [tube('pf', [(x, 1.3, z), (x, 3.3 + (.35 if z < 0 else 0), z)], .055, m) for x in (-2.85, 2.85) for z in (-.75, .75)] + [grid('pn', lambda u, v, i=i: (-3.0 + (i + u) * .75, 3.7 - .4 * v - .12 * math.sin(v * math.pi), -.9 + 1.95 * v), 2, 6, gluttuch() if i % 2 else linen()) for i in range(8)]
    for i in range(8):
        p = prism('za', [(0, 0), (.75, 0), (.375, -.3)], .02, gluttuch() if i % 2 else linen(), 0); p.location = (-3.0 + .75 * i, 3.3, 1.05); ob.append(p)
    w = tri('wurst', (.34, .11, .06), .7, 1.3, rough=.4)
    ob += [tube('st', [(-2.85, 3.2, .7), (2.85, 3.2, .7)], .03, m)] + [tube('wu', [(-2.5 + .3 * j, 3.18, .72), (-2.56 + .3 * j, 2.85, .76), (-2.44 + .3 * j, 2.62, .74)], .06, w) for j in range(5)] + [tube('bd', [(-.6 + .2 * j, 3.2, .72), (-.62 + .2 * j, 2.75, .76), (-.55 + .2 * j, 2.3 - .08 * (j % 3), .74)], .03, (gluttuch(), tuch(3), messing(), moos(), linen())[j % 5]) for j in range(7)] + [o for j in range(3) for o in (tube('tg', [(1.4 + .5 * j, 3.2, .72), (1.4 + .5 * j, 2.95, .72)], .018, iron()), an(lathe('to', [(.001, 0), (.18, .02), (.2, .24), (.17, .24), (.001, .06)], (iron(), tri('kupfer', (.50, .20, .09), rough=.25))[j % 2], 12), (1.4 + .5 * j, 2.7, .72)))]
    ob += [box('se', (-2.4 + .22 * (j % 4), 1.47 + .14 * (j // 4), .3), (.19, .13, .28), (linen(), tri('seife', (.44, .38, .20), rough=.6))[j % 2], .03) for j in range(8)] + korb((-1.1, 1.38, .15), .38, .32) + [N.egg((-1.1 + .22 * math.cos(j), 1.74, .15 + .2 * math.sin(j)), (.1, .1, .1), tri('apfel', (.46, .07, .04), .8, 1.2, rough=.3)) for j in range(6)] + [o for j in range(4) for o in humpen((.0 + .32 * j, 1.39, .35 - .3 * (j % 2)), .1)] + [box('kk', (1.7, 1.58, .1), (.9, .4, .7), kiefer(.8), .03)] + [tube('ke', [(1.4 + .1 * j, 1.78, .1 + .06 * (j % 3)), (1.4 + .1 * j, 2.05, .1 + .06 * (j % 3))], .035, linen()) for j in range(7)] + muenzen((2.45, 1.4, .45), 5)
    show(ob)


@modell
def sockenleine():
    """Wäscheleine der Soldaten mit Hemden, Unterhose und lauter einzelnen Socken (zwei Felder breit)"""
    Y = lambda x: 3.75 - .22 * math.cos(x / 2.2 * 1.57)
    ob = [tube('le', [(x, Y(x), .22) for x in [-2.2 + .44 * i for i in range(11)]], .016, linen())] + [tube('ha', [(s * 2.2, 3.75, 0), (s * 2.2, 3.75, .24)], .035, iron()) for s in (-1, 1)]
    def sock(x, m, s=1):
        y = Y(x); return [tube('so', [(x, y, .23), (x, y - .42, .23), (x + .04 * s, y - .52, .23), (x + .2 * s, y - .56, .23)], .075, m), box('kl', (x, y + .02, .25), (.04, .16, .06), kern(), 0)]
    for j, (x, m) in enumerate(((-2.0, tuch(0)), (-1.7, linen()), (-.5, tuch(3)), (-.22, zelt()), (.95, messing() if 0 else tri('senf', (.50, .32, .06), rough=1)), (1.22, tuch(0)), (2.0, linen()))):
        ob += sock(x, m, (-1) ** j)
    for x, m in ((-1.1, linen()), (1.6, zelt(1.1))):
        p = prism('he', [(-.25, 0), (.25, 0), (.42, -.3), (.3, -.38), (.22, -.28), (.24, -.95), (-.24, -.95), (-.22, -.28), (-.3, -.38), (-.42, -.3)], .05, m, .01); p.location = (x, Y(x), .22); ob.append(p)
    p = prism('uh', [(-.27, 0), (.27, 0), (.3, -.75), (.06, -.75), (0, -.35), (-.06, -.75), (-.3, -.75)], .05, linen(), .01); p.location = (.38, Y(.38), .22); ob.append(p)
    ob += [N.egg((.38 + .1 * s * (1 + j), Y(.38) - .25 - .16 * j, .26), (.035, .035, .01), gluttuch()) for s in (-1, 1) for j in range(2)]
    show(ob)


@modell
def feldesse():
    """Fahrbare Feldesse mit Kurbelgebläse, Haube und glühender Kohle (zwei Felder breit)"""
    i, ob = iron(), [box('wa', (-.2, 1.0, -.1), (2.6, .3, 1.5), basalt(1.6), .05)]
    ob += [box('rx', (-.2, 1.2, -.1 + s * .76), (2.7, .24, .08), i, .01) for s in (-1, 1)] + [box('rz', (-.2 + s * 1.32, 1.2, -.1), (.08, .24, 1.6), i, .01) for s in (-1, 1)] + [tube('be', [(-.2 + x, .9, -.1 + z), (-.2 + x * 1.12, 0, -.1 + z * 1.15)], .06, i) for x in (-1.15, 1.15) for z in (-.6, .6)]
    ob += glut((-.5, 1.2, -.15), .55, 22) + glut((-.5, 1.34, -.2), .3, 9) + flame((-.5, 1.4, -.25), .6, .25, 2, 4) + [box('kl', (.15, 1.35, .15), (1.6, .05, .14), tri('glutstahl', (.95, .30, .05), .8, 1.3, rough=.6), 0, (0, .4, 0)), box('kg', (.75, 1.35, .42), (.5, .07, .07), i, 0, (0, .4, 0))]
    ob += [an(lathe('hb', [(1.0, 0), (.75, .5), (.2, 1.0), (.18, 2.0)], i, 4), (-.4, 2.2, -.35)), tube('hs', [(-1.3, 1.2, -.8), (-1.15, 2.25, -.8)], .05, i), tube('ht', [(.5, 1.2, -.8), (.35, 2.25, -.8)], .05, i)]
    ob += [an(turned(lathe('ge', [(.001, -.2), (.5, -.16), (.55, 0), (.5, .16), (.001, .2)], iron(), 18)), (1.75, 1.05, -.1)), tube('ku', [(1.75, 1.05, .1), (1.75, 1.05, .32), (1.98, 1.32, .32), (1.98, 1.32, .55)], .035, i), tube('ro', [(1.6, 1.4, -.1), (1.35, 1.2, -.1), (1.1, 1.05, -.1)], .09, i)] + [tube('gb', [(1.75, .6, -.1), (1.5 + .5 * s, 0, -.1 + .4 * s)], .05, i) for s in (-1, 1)]
    ob += [N.egg((-1.0 + .22 * j, .1, .75 + .1 * (j % 2)), (.13, .1, .12), ruß()) for j in range(5)]
    show(ob)


@modell
def plattnerei():
    """Arbeitsplatz des Plattners: Brustpanzer auf dem Amboss, Hämmer, Beinschienen und Nieten (zwei Felder breit)"""
    i, ob = tri('blankstahl', (.38, .38, .38), .8, 1.25, scale=5, rough=.22), [box('pl', (.5, 1.5, -.1), (3.2, .2, 1.3), kiefer(.75), .04)] + [box('be', (x, .7, z), (.2, 1.4, .2), kiefer(.7), .03) for x in (-.9, 1.9) for z in (-.55, .35)]
    ob += [an(lathe('kl', [(.001, .9), (.42, .9), (.45, .5), (.48, 0)], rinde(), 12), (-1.55, 0, .05)), tube('st', [(-1.55, .9, .05), (-1.55, 1.55, .05)], .09, iron()), grid('br', lambda u, v: (-1.55 + (.52 - .16 * v * v + .05 * math.sin(v * 9)) * math.sin((u - .5) * 3.3), 1.05 + 1.2 * v, -.25 + (.5 + .12 * math.sin(v * 2.6)) * math.cos((u - .5) * 3.3)), 14, 8, i), tube('gr', [(-1.55, 1.15, .32), (-1.55, 1.7, .44), (-1.55, 2.2, .28)], .022, messing())] + [N.egg((-1.55 + s * .33, 1.25 + .3 * j, .14), (.03, .03, .03), messing()) for s in (-1, 1) for j in range(4)]
    ob += [tube('hs', [(-.55 + .42 * j, 1.64, .3), (-.55 + .42 * j, 1.64, -.4)], .035, kern()) for j in range(3)] + [box('hk', (-.55 + .42 * j, 1.69, -.42), (.3, .16, .14), iron(), .03) for j in range(3)] + [an(lathe('hm', [(.33, 0), (.34, .2), (.26, .42), (.001, .54)], i, 16), (1.0, 1.6, -.15)), box('sl', (1.0, 1.72, .18), (.4, .05, .06), ruß(), 0)] + [grid('bs', lambda u, v, x=x: (x + .15 * math.sin((u - .5) * 3), 1.63 + .12 * math.cos((u - .5) * 3), -.5 + .85 * v), 8, 2, i) for x in (1.5, 1.85)]
    ob += [an(lathe('na', [(.001, 0), (.14, 0), (.18, .12), (.15, .12), (.001, .06)], N.clay(), 12), (.45, 1.6, .25)), box('rg', (.5, .45, -.1), (2.6, .1, .9), kiefer(.8), .02)] + [box('ps', (.1 + .35 * j, .56 + .05 * j, -.1), (.75, .04, .7), i, .01, (0, .2 * j, 0)) for j in range(3)]
    show(ob)


@modell
def glutfenster():
    """Schießscharte mit Eisengitter, dahinter glüht der Himmel über den Aschenbergen"""
    b, ob = basalt(1.5), [box('li', (0, 3.1, .02), (1.3, 1.5, .03), tri('gluthimmel', (.80, .30, .07), .7, 1.25, scale=2, rough=1), 0)]
    p = prism('be', [(-.65, 0), (.65, 0), (.65, .2), (.3, .55), (.05, .3), (-.25, .7), (-.45, .35), (-.65, .4)], .02, ruß(), 0); p.location = (0, 2.36, .045); ob.append(p)
    ob += [box('rs', (s * .77, 3.1, .1), (.28, 1.9, .26), b, .05) for s in (-1, 1)] + [box('ro', (0, 3.98, .1), (1.9, .3, .28), b, .05), box('ru', (0, 2.25, .16), (2.0, .26, .42), b, .05)] + [tube('gi', [(x, 2.35, .12), (x, 3.9, .12)], .035, iron()) for x in (-.33, 0, .33)] + [tube('gq', [(-.65, y, .12), (.65, y, .12)], .03, iron()) for y in (2.85, 3.4)] + [N.egg((.55, 2.42, .2), (.25, .05, .12), tri('asche', (.34, .32, .30), rough=1))]
    show(ob)


@modell
def schildtresen():
    """Heddas Tresen aus Wagenbrettern, vorn mit verbeulten Schilden beschlagen, drei Felder lang, Platte leer"""
    ob = [box('ko', (0, 1.15, -.1), (7.0, 2.1, 1.1), kiefer(.7), .03), box('pl', (0, 2.33, 0), (7.4, .2, 1.6), kiefer(1.05), .05)] + [box('br', (-3.1 + .69 * j, 1.15, .47), (.64, 2.05, .07), kiefer((.85, 1.0, .75)[j % 3]), .02) for j in range(10)] + [box('ei', (0, y, .52), (7.05, .1, .04), iron(), 0) for y in (.25, 2.1)]
    for j, c in enumerate(((.34, .05, .03), (.10, .10, .11), (.44, .30, .07), (.34, .05, .03), (.14, .20, .26))):
        ob += schild((-2.6 + 1.3 * j, 1.2, .58), .52, c, (0, 0, .4 * j), 1)
    show(ob)


@modell
def lavagrill():
    """Steingrill über glühender Schlacke mit Spießen, Rippchen und einer Pfanne (zwei Felder breit)"""
    q, b, ob = rnd(6), basalt(1.3), []
    for r in range(3):
        for x in [-1.8 + .72 * j + .18 * (r % 2) for j in range(6)]:
            ob.append(box('fr', (min(1.9, x), .22 + .38 * r, .62), (.68, .36, .34), b, .07, (0, .04 * q.normal(), 0)))
        for z in (-.55, 0):
            ob += [box('se', (s * 2.0, .22 + .38 * r, z), (.34, .36, .56), b, .07) for s in (-1, 1)]
    ob += [box('bo', (0, .45, -.1), (3.8, .9, 1.3), ruß(), 0)] + glut((-.95, .92, -.1), .7, 20) + glut((.8, .92, -.1), .7, 20) + flame((.1, .95, -.2), .35, .2, 2, 1) + [tube('ro', [(-2.0 + .25 * j, 1.28, -.75), (-2.0 + .25 * j, 1.28, .72)], .022, iron()) for j in range(17)]
    f = tri('braten', (.34, .13, .05), .6, 1.4, scale=7, rough=.35)
    for j in range(4):
        x = -1.75 + .33 * j; ob += [tube('sp', [(x, 1.36, -.7), (x, 1.36, .95)], .016, kern())] + [N.egg((x, 1.38, -.45 + .2 * k), (.11, .1, .1), (f, tri('paprika', (.50, .10, .03), rough=.4), f, tri('zwiebel', (.48, .38, .22), rough=.5), f)[k]) for k in range(5)]
    ob += [tube('rp', [(-.2 + .13 * j, 1.35, -.5), (-.2 + .13 * j, 1.46, 0), (-.2 + .13 * j, 1.36, .4)], .05, f) for j in range(6)] + [an(lathe('pf', [(.001, 1.32), (.42, 1.32), (.48, 1.44), (.44, 1.44), (.001, 1.36)], iron(), 16), (1.25, 0, -.1)), tube('ps', [(1.6, 1.42, .15), (2.05, 1.6, .7)], .035, iron())] + [N.egg((1.25 + .2 * math.cos(a), 1.38, -.1 + .2 * math.sin(a)), (.14, .03, .13), linen()) for a in (0, 2.1, 4.2)] + [N.egg((1.25 + .2 * math.cos(a), 1.41, -.1 + .2 * math.sin(a)), (.055, .03, .055), tri('dotter', (.64, .34, .03), rough=.2)) for a in (0, 2.1, 4.2)]
    show(ob)


@modell
def kommandostuhl():
    """Faltstuhl des Kommandanten aus Eisen und rotem Leder mit Drachenköpfen an den Lehnen"""
    l, i, ob = leather('rotleder', (.32, .05, .03)), iron(), []
    for z in (-.5, .5):
        ob += [tube('x1', [(s * .8, 0, z), (s * .3, .55, z), (-s * .55, .85, z), (-s * .78, 1.25, z)], .06, i) for s in (-1, 1)]
    ob += [grid('si', lambda u, v: ((u - .5) * 1.6, 1.22 - .2 * math.sin(u * math.pi), (v - .5) * 1.15), 8, 3, l)] + [tube('qu', [(s * .78, 1.25, -.6), (s * .78, 1.25, .6)], .06, i) for s in (-1, 1)] + [tube('ar', [(s * .8, 1.2, -.55), (s * .82, 1.9, -.5), (s * .82, 1.95, .5)], .06, i) for s in (-1, 1)] + [tube('av', [(s * .8, 1.2, .5), (s * .82, 1.95, .5)], .05, i) for s in (-1, 1)]
    ob += [o for s in (-1, 1) for o in [N.egg((s * .82, 2.02, .66), (.11, .11, .2), messing()), N.egg((s * .82, 1.97, .86), (.07, .06, .12), messing())] + [tube('hr', [(s * .82 + q * .06, 2.1, .6), (s * .82 + q * .12, 2.25, .42)], .025, messing()) for q in (-1, 1)]]
    ob += [tube('lp', [(s * .78, 1.25, -.58), (s * .7, 3.0, -.75)], .06, i) for s in (-1, 1)] + [grid('le', lambda u, v: ((u - .5) * 1.46, 1.55 + 1.3 * v, -.62 - .1 * v - .1 * math.sin(u * math.pi)), 8, 4, l), tube('lq', [(-.72, 3.0, -.75), (.72, 3.0, -.75)], .05, i)] + [N.egg((s * .7, 3.08, -.75), (.08, .1, .08), messing()) for s in (-1, 1)]
    show(ob)
