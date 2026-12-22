# Aschenkrone – Modelle für Waffen (Spitze immer oben rechts, so hält sie auch die Ego-Ansicht).
# Wird von render.py geladen.
import math
import sys

import bpy
import numpy as np
from mathutils import Vector, noise

R = sys.modules['__main__'] if hasattr(sys.modules['__main__'], 'crossed') else __import__('render')
from_r = 'TAU mat attr_mix steel wood leather BRASS TWINE obj grid lathe smooth_mod tube box group fb prism ring turned gold'.split()
globals().update({k: getattr(R, k) for k in from_r})


def iron(name='eisen', k=1.0):
    return mat(name, [(.3, (.15 * k, .15 * k, .16 * k)), (.52, (.34 * k, .345 * k, .36 * k)), (.76, (.58 * k, .59 * k, .61 * k))],
               scale=4, rough=.4, metal=.88, bump=.3, bscale=9)


def pole(L, r, m, y0=None):
    y0 = -L / 2 if y0 is None else y0
    return grid('stange', lambda u, v: (r * (1 + .05 * fb(v * 5, 1)) * math.cos(u * TAU) + .02 * math.sin(v * 6), y0 + L * v, r * math.sin(u * TAU)), 28, 60, m, wrapu=True)


def edge_blade(name, out, th, m, n=60, mid=.5):
    """Flache Klinge aus zwei Randlinien out(t) → ((x,y) Schneide, (x,y) Rücken); zur Schneide hin dünn."""
    def f(u, v):
        (ax, ay), (bx, by) = out(v)
        s = 2 * u if u < .5 else 2 - 2 * u
        w = min(1, s / mid) if s < mid else 1
        z = th * w ** .8 * (1 if s < .94 else max(0, (1 - s) / .06) ** .5)
        return ax + (bx - ax) * s, ay + (by - ay) * s, z * (1 if u < .5 else -1), max(0, 1 - s * 7)
    return grid(name, f, 72, n, m, wrapu=True, attrs=('schneide',))


def honed(m):
    attr_mix(m, 'schneide', (.9, .92, .95), .2)
    return m


def blade(L, W, th, m, fuller=.6, taper=.22, tip=.2):
    def f(u, v):
        y = v * L
        t = max(0, (y - L * (1 - tip)) / (L * tip))
        w = W * (1 - taper * v) * math.sqrt(max(0, 1 - t ** 1.6))
        cx, cz = math.cos(u * TAU), math.sin(u * TAU)
        z = math.copysign(th * (1 - abs(cx)) ** .9, cz) * (1 - t * .7)
        if fuller and abs(cx * w) < W * .27 and v < fuller:
            z *= .6
        return cx * w, y, z
    o = grid('klinge', f, 48, 110, m, wrapu=True)
    o.modifiers.new('e', 'EDGE_SPLIT').split_angle = math.radians(28)
    return o


def grip(L, r, m, y=-.1, turns=8):
    def f(u, v):
        k = r * (1 + .12 * math.sin(v * math.pi)) + r * .15 * abs(math.sin((v * turns + u) * math.pi))
        return k * math.cos(u * TAU), y - v * L, .85 * k * math.sin(u * TAU)
    return grid('griff', f, 40, 120, m, wrapu=True)


def hold(ob, c=(0, 0, 0), ry=22, s=1.0, z=-45):
    """Schwerpunkt c in die Bildmitte legen und Spitze nach oben rechts drehen"""
    g = group(ob, tuple(-k for k in c))
    e = group([], (0, 0, 0), (0, ry, z), s)
    g.parent = e
    return e


def dagger():
    g = iron('parier', 1.1)
    ob = [blade(1.35, .23, .075, steel(), .5, .3, .5), smooth_mod(box('p', (0, -.03, 0), (.85, .14, .22), g, .05), 0),
          grip(.62, .1, leather('griff', (.09, .035, .02)), turns=7)]
    ob.append(lathe('knauf', [(.001, -1.0), (.13, -.96), (.17, -.86), (.13, -.75), (.07, -.71)], g, 32))
    hold(ob, (0, .2, 0), s=1.3)


def greatsword():
    br = BRASS()
    ob = [blade(2.35, .3, .085, steel(), .75, .12, .16)]
    for s in (-1, 1):   # Parierhaken
        ob.append(obj('haken', [(s * .26, .32, 0), (s * .5, .5, 0), (s * .26, .16, 0), (s * .28, .3, .06), (s * .28, .3, -.06)],
                      [(0, 1, 3), (1, 2, 3), (0, 4, 1), (1, 4, 2)], steel(), smooth=False))
        ob.append(tube('q', [(0, -.04, 0), (s * .3, -.04, 0), (s * .62, .04, 0), (s * .8, .16, 0)], [.1, .085, .075, .1], br))
    ob.append(grip(.95, .095, leather('griff', (.15, .03, .02)), turns=11))
    ob.append(lathe('knauf', [(.001, -1.42), (.1, -1.38), (.18, -1.24), (.13, -1.1), (.08, -1.05)], br, 32))
    hold(ob, (0, .47, 0), s=.95)


def spear():
    w = wood('schaft', (1.35, 1.25, 1.1))
    ob = [pole(2.9, .07, w, -1.75)]
    st = steel()

    def f(u, v):
        t = v
        wd = .085 + .2 * math.sin(min(1, t / .42) * math.pi / 2) if t < .42 else .285 * (1 - ((t - .42) / .58) ** 1.5)
        cx, cz = math.cos(u * TAU), math.sin(u * TAU)
        return cx * wd, 1.1 + .85 * t, math.copysign((.1 * (1 - t) + .015) * (1 - abs(cx)) ** .8, cz)
    b = grid('blatt', f, 48, 60, st, wrapu=True)
    b.modifiers.new('e', 'EDGE_SPLIT').split_angle = math.radians(28)
    ob += [b, lathe('tuelle', [(.075, .85), (.1, .86), (.1, 1.0), (.085, 1.2), (.05, 1.25)], iron(), 32)]
    tw = leather('riemen', (.3, .05, .03))
    ob += [tube('w', [(.09 * math.cos(a), .52 + a * .009, .09 * math.sin(a)) for a in np.linspace(0, 34, 110)], .026, tw)]
    for dx, k in ((-.16, 0), (.05, .1)):
        ob.append(tube('band', [(0, .55, .09), (dx * .7, .35, .13), (dx * 1.4, .1 + k, .1)], [.03, .045, .02], tw))
    hold(ob, (0, .1, 0), s=.95)


def halberd():
    m = honed(iron('blatt'))
    ob = [pole(2.75, .07, wood('schaft', (1.2, 1.1, 1)), -1.75)]
    ob.append(edge_blade('beil', lambda v: ((.72 - .28 * (2 * v - 1) ** 2 * 0 + .1 * math.cos((v - .5) * 3), .2 + 1.02 * v), (.05, .5 + .34 * v)), .06, m))
    ob.append(edge_blade('haken', lambda v: ((-.05 - .62 * v, .5 - .02 * v - .2 * v * v), (-.05 - .62 * v, .84 - .3 * v - .24 * v * v)), .055, m))
    sp = blade(1.05, .13, .07, steel(), 0, .1, .75)
    sp.location = (0, .92, 0)
    ob += [sp, lathe('tuelle', [(.08, .1), (.105, .12), (.105, .95), (.07, 1.02)], iron('t', .8), 32)]
    for y in (.3, .62, .84):
        ob.append(turned(lathe('niete', [(.05, .1), (.04, .125), (.001, .135)], BRASS(), 16), (0, y, 0)))
    hold(ob, (0, .2, 0), s=.98)


def scythe():
    m = honed(iron('sense'))
    ob = [pole(2.85, .075, wood('schaft', (.75, .65, .6)), -1.75)]

    def out(v):
        a = .15 + v * 1.45
        x, y = 1.62 * math.sin(a) - .3, 1.05 - 1.5 * (1 - math.cos(a)) * .85
        w = .33 * (1 - v ** 2.2) + .004
        return (x - .1 * w, y - w), (x, y)
    ob.append(edge_blade('blatt', out, .045, m, 80))
    ob.append(tube('wicklung', [(.1 * math.cos(a), .86 + a * .009, .1 * math.sin(a)) for a in np.linspace(0, 30, 100)], .03, TWINE()))
    ob.append(tube('griff', [(0, -.35, 0), (-.22, -.33, .1), (-.42, -.25, .14)], .06, wood('g', (1, .9, .8))))
    hold(ob, (.25, -.15, 0), 16, 1.0, -28)


def mace():
    m, br = iron('kopf', 1.1), BRASS()
    ob = [pole(2.1, .095, wood('schaft', (1.1, .9, .75)), -1.55), grip(.75, .115, leather('griff', (.14, .05, .025)), -.75, 9)]
    for i in range(7):
        a = i / 7 * TAU
        f = prism('fluegel', [(.08, .45), (.24, .5), (.5, .72), (.5, .88), (.24, 1.12), (.08, 1.16)], .075, m, .02)
        f.rotation_euler = (0, a, 0)
        ob.append(f)
    ob += [lathe('kern', [(.12, .3), (.17, .34), (.17, .44), (.2, .5), (.2, 1.1), (.16, 1.18), (.15, 1.24), (.07, 1.38), (.001, 1.46)], m, 40),
           lathe('knauf', [(.001, -1.68), (.12, -1.64), (.16, -1.55), (.1, -1.48)], br, 32), lathe('ring', [(.12, .24), (.19, .26), (.19, .34), (.12, .36)], br, 32)]
    hold(ob, (0, -.1, 0), s=1.08)


def warhammer():
    m, br = iron('kopf', 1.05), BRASS()
    ob = [pole(2.75, .1, wood('schaft', (1.05, .9, .8)), -1.7), grip(.7, .12, leather('griff', (.12, .045, .025)), -.9, 8)]
    ob += [smooth_mod(box('kopf', (0, .8, 0), (.95, .56, .56), m, .05), 0)]
    for s in (-1, 1):
        ob.append(smooth_mod(box('bahn', (s * .6, .8, 0), (.3, .7, .7), steel('b', .1), .07), 0))
        ob.append(smooth_mod(box('reif', (s * .3, .8, 0), (.09, .61, .61), br, .02), 0))
    ob.append(turned(lathe('med', [(.17, .27), (.17, .31), (.12, .33), (.001, .31)], br, 32), (0, .8, 0)))
    ob.append(lathe('dorn', [(.14, 1.06), (.13, 1.14), (.001, 1.42)], m, 24))
    ob.append(lathe('knauf', [(.001, -1.85), (.13, -1.8), (.17, -1.7), (.1, -1.62)], m, 32))
    hold(ob, (0, -.1, 0), s=.92)


def flail():
    m = iron('kugel', 1.05)
    ob = [pole(1.75, .095, wood('schaft', (1.15, .95, .8)), -1.85), grip(.6, .115, leather('griff', (.14, .05, .025)), -1.15, 7),
          lathe('kappe', [(.1, -.3), (.13, -.28), (.13, -.1), (.08, -.04), (.001, -.03)], m, 32)]
    c = Vector((.72, .82, 0))
    pts = [Vector((0, .02, 0)), Vector((.03, .2, 0)), Vector((.12, .37, 0)), Vector((.25, .51, 0)), Vector((.38, .6, 0))]
    st = steel('kette', .25)
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, 4)] - pts[max(i - 1, 0)]).normalized()
        o = ring('glied', .085, .03, st, tuple(p), n=16)
        o.scale = (.8, 1.35, 1)
        o.rotation_euler = (0, math.pi / 2 * (i % 2), 0)
        e = group([o], tuple(p), (0, 0, math.degrees(math.atan2(d.y, d.x)) - 90))
        o.location = (0, 0, 0)
        ob.append(e)
    ball = lathe('kugel', [(.001 + .42 * math.sin(a), -.42 * math.cos(a)) for a in np.linspace(0, math.pi, 30)], m, 48)
    ball.location = c
    ob.append(ball)
    sp = steel('dorn')
    for i in range(18):   # gleichmäßig verteilte Dornen
        y = 1 - 2 * (i + .5) / 18
        a = i * 2.39996
        d = Vector((math.sqrt(1 - y * y) * math.cos(a), y, math.sqrt(1 - y * y) * math.sin(a)))
        s = lathe('dorn', [(.095, .38), (.07, .46), (.001, .68)], sp, 16, 0)
        s.location, s.rotation_euler = c, d.to_track_quat('Y', 'Z').to_euler()
        ob.append(s)
    hold(ob, (.25, -.2, 0), 12, 1.05, -32)


def battleaxe():
    m = honed(iron('blatt', 1.05))
    ob = [pole(2.8, .095, wood('schaft', (1.05, .85, .7)), -1.65), grip(.7, .115, leather('griff', (.13, .045, .025)), -.85, 8)]
    ob.append(edge_blade('blatt', lambda v: ((.86 + .16 * math.cos((v - .5) * 3.1) - .06, .08 + 1.35 * v), (.05, .58 + .36 * v)), .1, m, 80, .8))
    ob.append(edge_blade('dorn', lambda v: ((-.05 - .5 * v, .62 + .13 * v), (-.05 - .5 * v, .92 - .15 * v)), .09, m))
    ob += [smooth_mod(box('haus', (0, .77, 0), (.26, .46, .3), m, .05), 0), lathe('spitze', [(.1, 1.1), (.09, 1.18), (.001, 1.42)], m, 24),
           lathe('knauf', [(.001, -1.78), (.12, -1.74), (.15, -1.65), (.1, -1.58)], BRASS(), 32)]
    for y in (.36, .42):
        ob.append(lathe('ring', [(.1, y - .025), (.125, y), (.1, y + .025)], BRASS(), 32))
    hold(ob, (.12, -.12, 0), s=.95)


def bow_icon(long):
    w = wood('bogenholz', (.95, .6, .42) if long else (1.4, 1.15, .95))
    H, d = (1.62, .42) if long else (1.3, .72)
    pts, rad = [], []
    for i in range(29):
        t = i / 14 - 1
        rec = 0 if long else .5 * max(0, abs(t) - .72) * 2
        pts.append((d - (d + .2) * abs(t) ** 1.8 + rec, H * t, 0))
        rad.append((.1 - .055 * abs(t)) * (1.05 if long else 1.2))
    ob = [tube('bogen', pts, rad, w), tube('griff', pts[12:17], rad[14] * 1.28, leather('gl', (.10, .035, .02) if long else (.28, .11, .045)))]
    ends = [pts[1], pts[-2]]
    ob.append(tube('sehne', [ends[0], (ends[0][0], 0, 0), ends[1]], .018, mat('sehne', [(0, (.8, .74, .6)), (1, (.95, .9, .78))], rough=.8)))
    horn = mat('horn', [(.3, (.5, .4, .25)), (.7, (.85, .75, .55))], rough=.35)
    for i, j in ((0, 2), (-1, -3)):
        ob.append(tube('horn', [pts[i], tuple((Vector(pts[i]) + Vector(pts[j])) / 2), pts[j]], [.045, .07, .075], horn))
    tw = TWINE()
    for k in (7, 21) if long else (6, 10, 18, 22):
        p, q = Vector(pts[k]), Vector(pts[k + 1])
        dr = (q - p).normalized()
        for j in range(4):
            o = ring('w', rad[k] * 1.02, .02, tw, tuple(p + dr * j * .035), n=16)
            o.rotation_euler = dr.to_track_quat('Z', 'Y').to_euler()
            ob.append(o)
    group(ob, (-.12, -.0, 0), (6, 22, 40), 1.02)


def crossbow():
    w, m = wood('schaft', (1.05, .8, .62)), iron('eisen', 1.05)

    def stock(u, v):
        y = -1.55 + 2.55 * v
        h = .12 + .09 * max(0, 1 - v * 3.2) ** .8
        c, s = math.cos(u * TAU), math.sin(u * TAU)
        k = (abs(c) ** 4 + abs(s) ** 4) ** -.25
        return h * c * k, y, (.13 + .06 * max(0, 1 - v * 3)) * s * k
    ob = [grid('schaft', stock, 48, 70, w, wrapu=True), lathe('ende', [(.001, -1.58), (.16, -1.57), (.2, -1.54)], w, 32)]
    pts = [(1.18 * t, .78 - .52 * abs(t) ** 1.9, .07) for t in np.linspace(-1, 1, 21)]
    ob.append(tube('bogen', pts, [.115 - .055 * abs(t) for t in np.linspace(-1, 1, 21)], steel('buegel', .2)))
    s = mat('sehne', [(0, (.75, .68, .52)), (1, (.92, .86, .72))], rough=.8)
    for k in (-1, 1):
        ob.append(tube('sehne', [(k * 1.15, .3, .1), (k * .55, .0, .17), (0, -.3, .21)], .025, s))
        ob.append(box('band', (0, .78 + k * .07, .1), (.36, .06, .34), m, .02))
    ob += [box('rinne', (0, .2, .15), (.07, 1.5, .04), m, .01), turned(lathe('nuss', [(.11, 0), (.11, .06), (.001, .07)], BRASS(), 24), (0, -.33, .14)),
           box('platte', (0, -.62, .15), (.13, .4, .04), BRASS(), .015),
           tube('abzug', [(0, -.45, -.1), (0, -.75, -.32), (0, -1.05, -.3)], .035, m)]
    a = [(-.2, 1.0), (-.2, 1.28), (.2, 1.28), (.2, 1.0)]
    ob.append(tube('steigbuegel', [(x, y, 0) for x, y in a], .035, m))
    b = group(R.arrow_parts(1.1, False, 1.35), (0, .32, .22))
    ob.append(b)
    hold(ob, (0, -.12, 0), 18, 1.0)


def tome(kind):
    lc, gem, glow = {'feuer': ((.30, .035, .012), (1, .16, .01), 1.6), 'frost': ((.03, .12, .24), (.2, .75, 1), 1.0),
                     'sturm': ((.11, .045, .24), (.5, .2, 1), 1.6), 'licht': ((.62, .50, .30), (1, .78, .25), 1.2)}[kind]
    lt = leather('einband', lc)
    fr = iron('beschlag', .9) if kind in ('feuer', 'sturm') else (steel('silber') if kind == 'frost' else gold())
    pg = mat('seiten', [(.35, (.45, .33, .18)), (.6, (.85, .72, .50))], scale=2, stretch=(.6, .6, 45), rough=.9, bump=.5)
    gm = mat('stein', [(.3, tuple(c * .4 for c in gem)), (.7, gem)], scale=2, rough=.08, bump=0, ao=0, Coat_Weight=1, Emission_Color=(*gem, 1), Emission_Strength=glow * .45)
    ob = [box('deckel', (0, 0, s * .25), (1.62, 2.1, .08), lt, .03) for s in (-1, 1)] + [box('seiten', (0, 0, 0), (1.5, 1.98, .44), pg, .02)]
    r = tube('ruecken', [(-.8, -1.04, 0), (-.8, 0, 0), (-.8, 1.04, 0)], .29, lt)
    r.scale, r.location = (.5, 1, 1), (-.4, 0, 0)
    ob.append(r)
    for y in (-.62, 0, .62):
        o = ring('bund', .3, .035, fr, (-.8, y, 0))
        o.rotation_euler, o.scale = (math.pi / 2, 0, 0), (.52, 1, 1)
        ob.append(o)
    fz = .3
    ob.append(tube('rahmen', [(-.55, -.9, fz), (.68, -.9, fz), (.68, -.9, fz), (.68, .9, fz), (.68, .9, fz), (-.55, .9, fz), (-.55, .9, fz), (-.55, -.9, fz), (-.55, -.9, fz)], .035, fr))
    cx = .065
    if kind == 'feuer':
        fl = [(0, -.62), (.3, -.5), (.44, -.2), (.36, .1), (.24, .28), (.26, .02), (.14, .3), (.02, .7), (-.1, .36), (-.2, .1), (-.28, .22), (-.42, -.12), (-.34, -.46)]
        ob.append(prism('flamme', [(x * 1.05 + cx, y) for x, y in fl], .09, fr, .025))
        ob[-1].location = (0, 0, .31)
        ob.append(prism('kern', [(x * .62 + cx, y * .62 - .1) for x, y in fl], .12, gm, .03))
        ob[-1].location = (0, 0, .35)
    elif kind == 'frost':
        for i in range(6):
            a = i / 6 * TAU + math.pi / 6
            d, n = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
            c = Vector((cx, 0, .32))
            ob.append(tube('eis', [tuple(c), tuple(c + d * .3), tuple(c + d * .58)], .045, gm))
            for s in (-1, 1):
                ob.append(tube('eis2', [tuple(c + d * .32), tuple(c + d * .42 + n * s * .09), tuple(c + d * .5 + n * s * .17)], .033, gm))
    elif kind == 'sturm':
        ob.append(prism('blitz', [(cx + x, y) for x, y in [(-.05, -.72), (.36, .12), (.06, .12), (.24, .72), (-.32, -.1), (.0, -.1)]], .13, gm, .03))
        ob[-1].location = (0, 0, .33)
        ob.append(ring('reif', .62, .035, fr, (cx, 0, .3)))
    else:
        for i in range(12):
            a = i / 12 * TAU
            r2 = .66 if i % 2 == 0 else .5
            ob.append(prism('strahl', [(cx + .27 * math.cos(a - .2), .27 * math.sin(a - .2)), (cx + r2 * math.cos(a), r2 * math.sin(a)), (cx + .27 * math.cos(a + .2), .27 * math.sin(a + .2))], .06, fr, .01))
            ob[-1].location = (0, 0, .31)
        ob.append(turned(lathe('sonne', [(.26, 0), (.22, .1), (.001, .15)], gm, 40), (cx, 0, .29)))
    for y in (-.5, .5):
        ob.append(box('schliesse', (.79, y, 0), (.12, .17, .62), fr, .02))
    group(ob, (.05, 0, 0), (-24, 28, -10), 1.0)


# ---------------------------------------------------------------- Symbole im Menü und in der Anzeige
def stats():
    """Holztafel mit drei steigenden Balken."""
    ob = [box('tafel', (0, 0, -.12), (2.2, 2.0, .14), wood('tafel', (1.5, 1.35, 1.15), 0), .04)]
    fr = wood('rahmen', (.75, .65, .55))
    for s in (-1, 1):
        ob += [box('rx', (0, s * .98, 0), (2.36, .2, .3), wood('rw', (.8, .7, .6), 0), .04), box('ry', (s * 1.1, 0, 0), (.2, 1.9, .3), fr, .04)]
    for i, (h, c) in enumerate(((.62, (.05, .17, .5)), (1.02, (.06, .33, .08)), (1.45, (.58, .035, .025)))):
        m = mat('lack%d' % i, [(.35, tuple(k * .55 for k in c)), (.55, c), (.75, tuple(min(1, k * 1.5 + .03) for k in c))], scale=3, stretch=(6, .8, 1), rough=.4, bump=.3)
        ob.append(box('balken', (-.6 + i * .6, -.8 + h / 2, .13), (.42, h, .36), m, .045))
    for x in (-1.1, 1.1):
        for y in (-.98, .98):
            ob.append(turned(lathe('nagel', [(.09, 0), (.08, .05), (.001, .08)], BRASS(), 20), (x, y, .14)))
    group(ob, (0, 0, 0), (-16, 24, -3), 1.0)


def bolt():
    g = gold()
    ob = [prism('blitz', [(-.2, -1.4), (.72, .22), (.14, .22), (.52, 1.35), (-.62, -.22), (.02, -.22)], .34, g, .07)]
    group(ob, (0, 0, 0), (-12, 24, -4), 1.0)


def shoe(name, m, sole, top=.95, w=.36):
    """Stiefel von der Seite: Schaft nach oben, Spitze nach rechts."""
    def f(u, v):
        # Leitlinie vom Schaftrand über die Ferse zur Spitze
        t = v
        if t < .5:
            k = t / .5
            c = Vector((-.42 + .03 * k, top - (top + .42) * k, 0))
            ax, rx, rz = Vector((1, 0, 0)), .37 - .05 * math.sin(k * 3), w * .92
        else:
            k = (t - .5) / .5
            a = min(1, k / .32) * math.pi / 2
            c = Vector((-.39 + 1.35 * max(0, k - .1) ** 1.0, -.42 - .16 * min(1, k * 2.2), 0))
            ax = Vector((math.cos(a), math.sin(a), 0))
            e = math.sqrt(max(0, 1 - max(0, (k - .55) / .45) ** 2.4))
            rx, rz = (.42 - .17 * k) * e, w * (1 + .1 * math.sin(k * 4)) * e
        co, si = math.cos(u * TAU), math.sin(u * TAU)
        p = c + ax * co * rx
        n = 1 + .035 * fb(p.x, p.y, si, 2.2) + (.03 * math.sin(t * 60) * max(0, 1 - abs(t - .5) * 7))
        return c.x + (p.x - c.x) * n, max(-.74, c.y + (p.y - c.y) * n), si * rz * n
    o = [grid(name, f, 60, 120, m, wrapu=True)]
    pts = [(-.8, -.3), (-.78, .3), (-.35, .36), (.1, .3), (.62, .36), (.98, .2), (1.04, 0), (.98, -.2), (.62, -.36), (.1, -.3), (-.35, -.36), (-.78, -.3)]
    s = prism('sohle', pts[::-1], .11, sole, .03)
    s.rotation_euler, s.location = (math.pi / 2, 0, 0), (.0, -.77, 0)
    s.scale = (.93, .93, 1)
    h = box('absatz', (-.46, -.88, 0), (.52, .14, .6), sole, .03)
    return o + [s, h]


def boot(wing):
    lt, dk = leather('stiefel', (.30, .13, .05)), leather('sohle', (.07, .03, .015))
    ob = shoe('stiefel', lt, dk)

    def cuff(u, v):
        r = 1.1 + .06 * math.sin(v * math.pi) + .03 * fb(u * 4, v, 0)
        return -.42 + .38 * r * math.cos(u * TAU), .98 - .32 * v, .34 * r * math.sin(u * TAU)
    c = grid('stulpe', cuff, 60, 16, leather('stulpe', (.42, .21, .09)), wrapu=True)
    c.modifiers.new('d', 'SOLIDIFY').thickness = .05
    ob.append(c)
    for y in (-.12,):
        o = ring('riemen', .4, .05, dk, (-.4, y, 0))
        o.rotation_euler, o.scale = (math.pi / 2, .12, 0), (1, .95, 1.5)
        ob.append(o)
        ob += [box('schnalle', (-.32, y, .4), (.2, .2, .05), BRASS(), .02), box('d', (-.32, y, .425), (.1, .1, .05), dk, .01)]
    if wing:
        fm = mat('feder', [(.35, (.55, .52, .48)), (.5, (.88, .86, .82)), (.7, (.97, .96, .94))], scale=3, stretch=(9, 2, 1), rough=.75, bump=.4)
        for i in range(9):     # Schwungfedern, von unten nach oben länger
            a, L, w = math.radians(172 - i * 9.5), .55 + .1 * i, .13 + .004 * i

            def quill(u, v, a=a, L=L, w=w, i=i):
                b = w * math.sin(min(1, v * 3 + .15) * math.pi / 2) * math.sqrt(max(0, 1 - max(0, (v - .7) / .3) ** 2))
                q = (u - .5) * 2 * b
                x, y = v * L, q + .16 * v * v
                return -.5 + x * math.cos(a) - y * math.sin(a), -.18 + i * .045 + x * math.sin(a) + y * math.cos(a), .42 + .022 * i + .05 * (1 - (2 * u - 1) ** 2) + .1 * v
            q = grid('feder', quill, 10, 30, fm)
            q.modifiers.new('d', 'SOLIDIFY').thickness = .02
            ob.append(q)
    group(ob, (.22 if wing else -.05, .02, 0), (12, -14, 0), 1.0)


def clover():
    lf = mat('klee', [(.3, (.012, .10, .015)), (.55, (.04, .26, .04)), (.78, (.12, .42, .08))], scale=3, rough=.45, bump=.35, bscale=9, Coat_Weight=.25)
    attr_mix(lf, 'hell', (.34, .60, .24))
    ob = []
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4

        def leaf(u, v, a=a):
            t = (u - .5) * 2 * 1.02            # Winkel im Blatt
            r = 1.12 * (abs(math.cos(t * 1.5)) ** .5) * (1 - .24 * math.exp(-(t / .16) ** 2)) * v
            x, y = r * math.cos(t * .84), r * math.sin(t * .84)
            z = .17 * math.sin(v * 2.6) + .1 * abs(y) + .012 * math.sin(abs(t) * 26 + v * 12)
            h = math.exp(-((v - .56 + .12 * abs(t)) / .06) ** 2) * .75 + .5 * math.exp(-(y / .018) ** 2)
            return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z, min(1, h)
        o = grid('blatt', leaf, 70, 40, lf, attrs=('hell',))
        o.modifiers.new('d', 'SOLIDIFY').thickness = .03
        ob.append(o)
    ob.append(tube('stiel', [(0, 0, 0), (.06, -.5, -.05), (.2, -1.0, 0), (.42, -1.45, .06)], [.06, .055, .05, .065], lf))
    group(ob, (-.02, .16, 0), (-14, 20, -4), 1.0)


def orb():
    m = mat('kugel', [(.32, (.05, .008, .16)), (.5, (.24, .05, .55)), (.68, (.75, .40, 1))], scale=1.5, distort=1.8, rough=.05, bump=0, ao=0,
            Coat_Weight=1, Coat_Roughness=.01, Emission_Color=(.35, .06, .9, 1), Emission_Strength=.22)
    br = gold()
    b = lathe('kugel', [(.001 + .82 * math.sin(a), -.82 * math.cos(a)) for a in np.linspace(0, math.pi, 40)], m)
    b.location = (0, .32, 0)
    ob = [b, lathe('fuss', [(.001, -1.12), (.72, -1.12), (.76, -1.04), (.66, -.95), (.42, -.86), (.34, -.74), (.42, -.6), (.6, -.48), (.66, -.38), (.6, -.36), (.3, -.5), (.001, -.5)], br)]
    for i in range(6):
        a = i / 6 * TAU + .5
        c, s = math.cos(a), math.sin(a)
        ob.append(tube('kralle', [(.5 * c, -.55, .5 * s), (.78 * c, -.3, .78 * s), (.9 * c, .08, .9 * s), (.84 * c, .28, .84 * s)], [.08, .07, .055, .02], br))
    group(ob, (0, .1, 0), (14, 0, 0), 1.0)


def house():
    pl = mat('putz', [(.3, (.55, .46, .33)), (.6, (.80, .72, .56)), (.8, (.90, .84, .70))], scale=3, rough=.95, bump=.4)
    bm = wood('balken', (.45, .4, .38))
    st = mat('stein', [(.3, (.16, .15, .14)), (.55, (.36, .34, .32)), (.8, (.55, .53, .50))], scale=5, rough=.9, bump=.9)
    ob = [box('wand', (0, -.42, 0), (1.7, 1.0, 1.4), pl, .02), box('sockel', (0, -.98, 0), (1.8, .22, 1.5), st, .04)]
    ob.append(prism('giebel', [(-.85, .08), (.85, .08), (0, .98)], 1.38, pl, 0))
    for z in (.71, -.71):
        for x in (-.82, 0, .82):
            ob.append(box('b', (x, -.4, z), (.12, 1.0, .1), bm, .015)) if x else ob.append(box('b', (0, .4, z), (.11, .75, .08), bm, .015))
        ob += [box('q', (0, .08, z), (1.76, .12, .1), bm, .015)]
    for z in (-.45, 0, .45):
        ob.append(box('s', (.86, -.4, z), (.06, 1.0, .1), bm, .01))
    dach = mat('ziegel', [(.3, (.17, .035, .018)), (.52, (.40, .10, .045)), (.76, (.58, .20, .10))], scale=5, rough=.8, bump=.5)
    a = math.atan2(.9, .85)
    for s in (-1, 1):
        for r in range(6):
            for k in range(7):
                t = .1 + r * .215
                j = .02 * noise.noise(Vector((r * 3.3, k * 2.7, s)))
                o = box('z', (s * (t * math.cos(a) + .03), 1.03 - t * math.sin(a) + .03, -.78 + k * .26 + .13 * (r % 2) - .06), (.3, .055, .25), dach, .02, (0, 0, -s * (a - .1) + j * 3))
                ob.append(o)
    ob.append(tube('first', [(0, 1.07, -.9), (0, 1.07, 0), (0, 1.07, .9)], .075, dach))
    ob += [box('tuer', (.32, -.55, .71), (.44, .78, .08), wood('tuer', (.9, .7, .5)), .02), box('fb', (-.38, -.32, .7), (.46, .42, .09), bm, .02)]
    gl = mat('fenster', [(0, (.9, .55, .15)), (1, (1, .75, .3))], rough=.3, bump=0, ao=0, Emission_Color=(1, .6, .18, 1), Emission_Strength=.8)
    ob += [box('f', (-.38, -.32, .73), (.36, .32, .07), gl, .005), box('k1', (-.38, -.32, .77), (.035, .34, .03), bm, 0), box('k2', (-.38, -.32, .77), (.38, .035, .03), bm, 0)]
    ob.append(box('kamin', (-.45, .95, -.3), (.26, .75, .28), st, .03))
    group(ob, (0, .02, 0), (24, -34, 0), 1.0)


def saw():
    m = steel('blatt')
    n = 26
    top = [(-1.5, .0), (-1.45, .26), (.62, .46)]
    teeth = []
    for i in range(n):
        x = .62 - 2.1 * i / n
        teeth += [(x, -.34 + .34 * (i / n)), (x - .05, -.44 + .34 * (i / n))]
    ob = [prism('blatt', (top + teeth)[::-1], .05, m, .006)]
    w = wood('griff', (1.35, 1.1, .9), 0)
    ob.append(tube('griff', [(.6, .3, 0), (.95, .5, 0), (1.3, .42, 0), (1.32, .05, 0), (1.28, -.35, 0), (.95, -.42, 0), (.62, -.25, 0)], [.16, .15, .16, .15, .16, .15, .15], w))
    ob.append(box('backe', (.62, .03, 0), (.3, .78, .22), w, .06))
    for y in (-.16, .22):
        ob.append(turned(lathe('niete', [(.07, .1), (.06, .13), (.001, .14)], BRASS(), 20), (.6, y, 0)))
    group(ob, (.08, 0, 0), (-14, 18, 32), 1.0)


def eye():
    white = mat('weiss', [(.3, (.80, .72, .64)), (.7, (.95, .92, .88))], scale=2, rough=.12, bump=0, ao=.5, Coat_Weight=1)
    attr_mix(white, 'iris', (.03, .20, .42))
    attr_mix(white, 'hell', (.16, .48, .70))
    attr_mix(white, 'pupille', (.002, .002, .003))
    g = gold()

    def ball(u, v):
        a, b = u * TAU, v * math.pi / 2 * .99
        r = .86 * math.sin(b)
        ray = max(0, noise.noise(Vector((math.cos(a) * 9, math.sin(a) * 9, r * 2)))) * 1.3
        return .86 * math.cos(a) * math.sin(b), .86 * math.sin(a) * math.sin(b), .86 * math.cos(b) - .28, 1 if r < .43 else 0, ray if .2 < r < .39 else 0, 1 if r < .2 else 0
    ob = [grid('auge', ball, 160, 90, white, wrapu=True, attrs=('iris', 'hell', 'pupille'))]

    def lid(u, v, s):
        x = (u - .5) * 2.7
        k = max(0, 1 - (x / 1.35) ** 2)
        y0, y1 = .62 * k ** .85, .98 * k ** .6
        y = y0 + (y1 - y0) * v
        return x, s * y, .2 + .42 * k * (1 - .55 * v) - .1 * v + .05 * math.sin(v * math.pi)
    for s in (-1, 1):
        o = grid('lid', lambda u, v, s=s: lid(u, v, s), 80, 16, g)
        o.modifiers.new('d', 'SOLIDIFY').thickness = .07
        ob.append(o)
        ob.append(tube('rand', [lid(u, 0, s) for u in np.linspace(0, 1, 24)], .055, g))
        ob.append(tube('rand2', [lid(u, 1, s) for u in np.linspace(0, 1, 24)], .06, g))
    group(ob, (0, 0, 0), (-8, 14, 0), 1.0)


def check():
    """Lackiertes Holztäfelchen mit Haken."""
    c = (.05, .30, .07)
    m = mat('gruen', [(.35, tuple(k * .5 for k in c)), (.55, c), (.75, (.12, .46, .13))], scale=3, stretch=(6, .8, 1), rough=.45, bump=.4)
    cr = mat('haken', [(.3, (.72, .62, .42)), (.7, (.95, .88, .70))], scale=4, rough=.5, bump=.3)
    ob = [box('t', (0, 0, 0), (2.0, 2.0, .3), m, .09), prism('h', [(-.68, .06), (-.24, -.62), (.74, .5), (.52, .7), (-.22, -.2), (-.48, .22)], .16, cr, .03)]
    ob[-1].location = (0, 0, .2)
    fr = iron('rand')
    k = 1.0
    ob.append(tube('rand', [(-k, -k, .02), (-k, -k, .02), (k, -k, .02), (k, -k, .02), (k, -k, .02), (k, k, .02), (k, k, .02), (k, k, .02), (-k, k, .02), (-k, k, .02), (-k, k, .02), (-k, -k, .02), (-k, -k, .02)], .1, fr))
    group(ob, (0, 0, 0), (-14, 20, 0), 1.0)


def ward():
    """Silberkreuz mit grünem Stein: Schutz vor Gift und Magie."""
    s = steel('silber')
    arm = [(-.2, -1.25), (.2, -1.25), (.3, -1.05), (.17, -.2)]
    pts = [(-.17, .17), (-.95, .3), (-1.05, .2), (-1.05, -.2), (-.95, -.3), (-.17, -.17), (-.3, -1.2), (-.2, -1.32), (.2, -1.32), (.3, -1.2), (.17, -.17), (.95, -.3), (1.05, -.2), (1.05, .2), (.95, .3), (.17, .17), (.3, .95), (.2, 1.05), (-.2, 1.05), (-.3, .95)]
    ob = [prism('kreuz', pts, .22, s, .05), turned(lathe('fassung', [(.36, .08), (.36, .17), (.27, .2), (.24, .15)], gold(), 40))]
    gm = mat('stein', [(0, (.005, .20, .06)), (1, (.03, .55, .2))], scale=2, rough=.07, bump=0, ao=0, Coat_Weight=1, Emission_Color=(.02, .6, .2, 1), Emission_Strength=.2)
    ob += [turned(lathe('stein', [(.25, .14), (.2, .24), (.1, .29), (.001, .3)], gm, 40)), ring('oese', .15, .045, s, (0, 1.2, 0))]
    for x, y in ((-.8, 0), (.8, 0), (0, .78), (0, -1.02)):
        ob.append(turned(lathe('perle', [(.1, .1), (.08, .16), (.001, .19)], gold(), 20), (x, y, 0)))
    group(ob, (0, .06, 0), (-12, 24, 5), 1.0)


def glove():
    """Lederhandschuh, offene Hand."""
    lt, dk = leather('handschuh', (.36, .17, .07)), leather('stulpe', (.20, .085, .035))
    mb = bpy.data.metaballs.new('hand')
    mb.resolution = mb.render_resolution = .04
    mb.threshold = .3

    def cap(a, b, ra, rb, n=9):
        for i in range(n):
            t = i / (n - 1)
            e = mb.elements.new()
            e.co, e.radius = Vector(a).lerp(Vector(b), t), (ra + (rb - ra) * t) * 1.75
    for x, y, tx, ty, r in ((-.42, .28, -.62, .98, .115), (-.15, .36, -.2, 1.22, .125), (.12, .36, .18, 1.2, .125), (.36, .28, .52, 1.02, .12)):
        cap((x, y, 0), (tx, ty, .04), r, r * .82)
    cap((.42, -.42, .05), (.92, .2, .16), .15, .115)
    for x in (-.3, -.05, .2):
        cap((x, -.55, 0), (x * 1.15, .22, 0), .2, .17, 6)
    o = bpy.data.objects.new('hand', mb)
    bpy.context.scene.collection.objects.link(o)
    mb.materials.append(lt)

    def cuff(u, v):
        r = .47 + .2 * v
        return -.04 + r * math.cos(u * TAU), -.62 - .62 * v, .6 * r * math.sin(u * TAU)
    c = grid('stulpe', cuff, 60, 24, dk, wrapu=True)
    c.modifiers.new('d', 'SOLIDIFY').thickness = .06
    ob = [o, c]
    for y, r in ((-.66, .5), (-1.22, .68)):
        k = ring('naht', r, .035, BRASS() if y < -1 else TWINE(), (-.04, y, 0))
        k.rotation_euler, k.scale = (math.pi / 2, 0, 0), (1, .6, 1)
        ob.append(k)
    group(ob, (0, 0, 0), (-8, 14, 0), 1.0)


EQUIP = {
    'statistik': stats, 'blitz': bolt, 'stiefel_flug': lambda: boot(True), 'stiefel': lambda: boot(False), 'klee': clover, 'kugel': orb, 'haus': house,
    'saege': saw, 'auge': eye, 'haken': check, 'schutzkreuz': ward, 'handschuh': glove,
    'dolch': dagger, 'zweihaender': greatsword, 'speer': spear, 'hellebarde': halberd, 'sense': scythe, 'streitkolben': mace, 'kriegshammer': warhammer,
    'morgenstern': flail, 'streitaxt': battleaxe, 'kurzbogen': lambda: bow_icon(False), 'langbogen': lambda: bow_icon(True), 'armbrust': crossbow,
    **{'buch_' + k: (lambda k=k: tome(k)) for k in ('feuer', 'frost', 'sturm', 'licht')},
}
