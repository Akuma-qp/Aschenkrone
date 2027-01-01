# Baut aus den Möbelmodellen der Icons (tools/icons/moebel.py) sparsame Modelle fürs Spiel.
# Aufruf:  python3 werkzeuge/blender/moebel3d.py bau ORDNER name …     (je Möbel eine .npz mit Netz und 256er Bild)
#          python3 werkzeuge/blender/moebel3d.py pack ORDNER [hausrat] (schreibt modelle/moebel.bin und moebel_f.webp, sonst hausrat, stuben oder bergbau)
# ICONS = Pfad zu tools/icons, falls der Ordner nicht in diesem Zweig liegt.
import glob, json, math, os, struct, sys
import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
sys.path.insert(0, os.environ.get('ICONS', os.path.join(HIER, '..', '..', 'tools', 'icons')))
AUS = os.path.join(HIER, '..', '..', 'modelle')


# ---------------------------------------------------------------- Sparfassung der Bausteine
def lowpoly():
    """Ersetzt die Grundformen aus render.py durch Fassungen mit wenigen Flächen"""
    import render as R
    g0 = R.grid

    def grid(name, fn, nu, nv, m, wrapu=False, wrapv=False, attrs=(), smooth=True, raw=False):
        if not raw:
            nu, nv = min(nu, 13 if wrapu else 10), min(nv, 9)
        return g0(name, fn, nu, nv, m, wrapu, wrapv, attrs, smooth)

    def lathe(name, prof, m, seg=96, sub=1):
        r = max(p[0] for p in prof)
        n = seg if seg <= 8 else 6 if r < .08 else 10 if r < .3 else 18
        return grid(name, lambda u, v: (lambda p: (p[0] * math.cos(u * R.TAU), p[1], -p[0] * math.sin(u * R.TAU)))(prof[round(v * (len(prof) - 1))]), n, len(prof), m, wrapu=True, raw=True)

    def smooth_mod(o, sub=1, bevel=0):
        if bevel:
            d = sorted(o.dimensions) if o.dimensions[0] else sorted(np.ptp([v.co[:] for v in o.data.vertices], 0))
            if d[2] > .45 and d[1] > .09 and len(o.data.vertices) < 60:
                b = o.modifiers.new('b', 'BEVEL')
                b.width, b.segments, b.limit_method = min(bevel, d[0] * .3), 1, 'ANGLE'
        return o

    def tube(name, pts, rad, m, seg=14, caps=True, res=8):
        if name == 'd' and len(pts) == 2:             # Kaktusstacheln: nur ein Teil, als dünne Dreiecke
            zahl[0] += 1
            (x, y, z), b = pts
            w = .012 if zahl[0] % 3 == 0 else .0002
            return R.obj('dorn', [(x - w, y, z - w), (x + w, y, z + w), b], [(0, 1, 2)], m)
        r = max(rad) if isinstance(rad, (list, tuple)) else rad
        o = t0(name, pts, rad, m, 4 if r > .045 else 0, caps, 1 if len(pts) > 8 else 2)
        return o
    t0, zahl = R.tube, [0]
    r0 = R.ring
    R.grid, R.lathe, R.smooth_mod, R.tube = grid, lathe, smooth_mod, tube
    R.ring = lambda name, r, thick, m, loc=(0, 0, 0), flat=1, arc=1, start=0, n=40: r0(name, r, thick, m, loc, flat, arc, start, min(n, 14 if r > .3 else 8))
    import natur as N
    e0 = N.egg
    N.egg = lambda p, s, m, rot=(0, 0, 0), n=20: _egg(N, p, s, m, rot)

    def flame_mat():
        m = R.mat('glut_flamme', [(0, (.85, .09, .004)), (1, (.85, .09, .004))], bump=0, ao=0)
        R.attr_mix(m, 'hitze', (1, .42, .04))
        return m
    N.flame_mat = flame_mat
    import moebel as M
    # Laub und Blüten: weniger, dafür größere Blätter
    fr, fo = M.frond, M.foliage
    M.frond = lambda p, a, L, H, m, n=15, w=.30, fall=1.5: fr(p, a, L, H, m, max(5, round(n * .45)), w * 1.25, fall)
    M.foliage = lambda c, r, m, n=420, L=.17, seed=1, dens=lambda d: True, core=True: fo(c, r, m, max(8, round(n * .32)), L * 1.6, seed, dens, core)

    def blossom(p, r, m, n=6, out=(0, .4, 1), eye_m=None):
        q, p = R.Vector(out).to_track_quat('Z', 'Y'), R.Vector(p)
        vs, fs, n = [], [], min(n, 6)
        for i in range(n):
            a, w = i * math.tau / n, math.pi / n * 1.05
            P = lambda b, k, z: tuple(p + q @ R.Vector((math.cos(b) * k * r, math.sin(b) * k * r, z * r)))
            fs.append((len(vs), len(vs) + 1, len(vs) + 2, len(vs) + 3))
            vs += [P(a, .08, .04), P(a - w, .72, .22), P(a, 1.08, .30), P(a + w, .72, .22)]
        o = R.obj('bluete', vs, fs, m)
        c = [tuple(p + q @ R.Vector((math.cos(k * math.tau / 5) * r * .26, math.sin(k * math.tau / 5) * r * .26, r * .16))) for k in range(5)]
        R.obj('mitte', c + [tuple(p + q @ R.Vector((0, 0, r * .30)))], [(k, (k + 1) % 5, 5) for k in range(5)], eye_m or M.tri('mitte', (.62, .36, .04), rough=.8))
        return o
    M.blossom = blossom

    def bluehecke():                              # blühende Hecke: gleiche Hecke mit Blüten in der Akzentfarbe
        M.hedge()
        q, c = np.random.default_rng(4), M.tone('c2_bluete', 1.12, scale=5, rough=.6, bump=.15)
        for i in range(46):
            a, b = q.uniform(-.9, .9, 2)
            p, n = (((a * .96, .9 + b * .75, .66), (0, .3, 1)), ((a * .96, 1.76, b * .5), (0, 1, .3)), ((1.06, .9 + a * .75, b * .5), (1, .3, .2)), ((-1.06, .9 + a * .75, b * .5), (-1, .3, .2)))[i % 4]
            blossom(p, .13, c, 5, n)
    M.MOEBEL['m_hedge_2'] = bluehecke
    import hausrat                                # feste Einrichtung der Häuser
    M.MOEBEL.update({'m_' + k: v for k, v in hausrat.H.items()})
    import stuben, stuben2                        # Einzelstücke je Haus und Beruf
    M.MOEBEL.update({'m_' + k: v for k, v in stuben.S.items()})
    import bergbau                                # Erzbrocken und Schmelzofen
    M.MOEBEL.update(bergbau.WELT)
    M.MOEBEL.update(bergbau.ERZ3D)
    return R, N, M


def _egg(N, p, s, m, rot):
    k = max(s)
    a, b = (4, 3) if k < .06 else (5, 4) if k < .2 else (12, 8)

    def f(u, v):
        x, y = -u * math.tau, (v - .5) * math.pi
        return math.cos(x) * math.cos(y) * s[0], math.sin(y) * s[1], math.sin(x) * math.cos(y) * s[2]
    o = N.grid('korn', f, a, b, m, wrapu=True, raw=True)
    o.location, o.rotation_euler = p, rot
    return o


# Obergrenze der Dreiecke; Stücke mit vielen kleinen Teilen brauchen mehr, flache weniger
LIM = dict(erz_0=2200, erz_1=2200, erz_2=2200, smelter=3400, h_heuwagen=3000, h_regal_buch=2200, bath=3600, stove=3400, armor=3000, hearth=3600, rug=900, rugs=800, tapestry=900, banner=700)


def leinwand(o, me):
    """Gemaltes Bild (eine Farbe je Punkt, 300 Punkte breit) als Rechteck mit Bildtextur"""
    import bpy
    n, nx = len(me.vertices), 300
    ny = n // nx
    c, co = np.empty(n * 4, np.float32), np.empty(n * 3, np.float32)
    me.attributes['farbe'].data.foreach_get('color', c)
    me.vertices.foreach_get('co', co)
    co = co.reshape(ny, nx, 3)
    im = bpy.data.images.new('leinwand', nx, ny, float_buffer=True)
    im.colorspace_settings.name = 'Linear Rec.709'
    im.pixels.foreach_set(c)
    m = me.materials[0]
    me.clear_geometry()
    me.from_pydata([tuple(co[j, i]) for j, i in ((0, 0), (0, -1), (-1, -1), (-1, 0))], [], [(0, 1, 2, 3)])
    me.uv_layers.new(name='bildUV').data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1])
    nt = m.node_tree
    u, t = nt.nodes.new('ShaderNodeUVMap'), nt.nodes.new('ShaderNodeTexImage')
    u.uv_map, t.image = 'bildUV', im
    nt.links.new(u.outputs[0], t.inputs[0])
    nt.links.new(t.outputs[0], next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Base Color'])


def ausduennen(me, je, ziel):
    """Laub mit sehr vielen Blättern (je Blatt `je` Punkte): nur einen Teil behalten, dafür größer"""
    n = len(me.vertices) // je
    k = math.ceil(n / ziel)
    if k < 2:
        return
    m = list(me.materials)
    co = np.empty(n * je * 3, np.float32)
    me.vertices.foreach_get('co', co)
    co = co.reshape(n, je, 3)[::k]
    co = co[:, :1] + (co - co[:, :1]) * k ** .5 * .72
    fs = [tuple(p.vertices) for p in me.polygons if p.vertices[0] < je]
    me.clear_geometry()
    me.from_pydata([tuple(p) for p in co.reshape(-1, 3)], [], [tuple(i * je + j for j in f) for i in range(len(co)) for f in fs])
    if not me.materials:
        me.materials.append(m[0])
    me.shade_smooth()


def bau(out, names):
    import bpy
    import bmesh
    R, N, M = lowpoly()
    os.makedirs(out, exist_ok=True)
    M.show = lambda ob, *a, **k: R.group(ob, (0, 0, 0), (0, 0, 0), 1)      # Ausgangslage behalten
    M.bpy_light = lambda *a: None
    import bergbau
    bergbau.show, bergbau.bpy_light = M.show, M.bpy_light                 # dort sind die Namen schon übernommen
    PX = int(os.environ.get('MOEBEL_PX', 256))
    for name in names:
        R.reset()
        M.MOEBEL['m_' + name]()
        S = bpy.context.scene
        dg = bpy.context.evaluated_depsgraph_get()
        neu = []
        for o in list(S.objects):
            if o.type not in ('MESH', 'CURVE'):
                continue
            ev = o.evaluated_get(dg)
            me = bpy.data.meshes.new_from_object(ev, depsgraph=dg)
            if not len(me.polygons):
                continue
            if o.name.startswith('nadeln'):
                ausduennen(me, 4, 900)
            if o.name.startswith('laub'):
                ausduennen(me, 5 if name.startswith('hedge') else 6, 700 if name.startswith('hedge') else 520)
            if o.name.startswith('bild') and 'farbe' in me.attributes:
                leinwand(o, me)
            elif 'bildUV' not in me.uv_layers:
                me.uv_layers.new(name='bildUV')
            co = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get('co', co)
            me.attributes.new('oc', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', co)
            me.transform(ev.matrix_world)
            if ev.matrix_world.determinant() < 0:
                me.flip_normals()
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)      # Pole der Kugelformen schließen
            bm.to_mesh(me)
            bm.free()
            if o.type == 'CURVE':
                me.shade_smooth()
            neu.append(bpy.data.objects.new('t', me))
        for o in list(S.objects):
            bpy.data.objects.remove(o)
        for o in neu:
            S.collection.objects.link(o)
            o.select_set(True)
        bpy.context.view_layer.objects.active = neu[0]
        bpy.ops.object.join()
        o = bpy.context.object
        n = sum(len(p.vertices) - 2 for p in o.data.polygons)
        lim = LIM.get(name, 1900)
        if n > lim and not name.startswith(('plant', 'vase', 'fbed', 'arch', 'hedge', 'cart', 'scarecrow')):
            d = o.modifiers.new('d', 'DECIMATE')
            d.ratio = lim / n
            bpy.ops.object.modifier_apply(modifier='d')
        if name.startswith('erz_'):                   # Bruchkanten bleiben scharf
            o.data.set_sharp_from_angle(angle=math.radians(24))
        o.data.uv_layers.active = o.data.uv_layers.new(name='uv')
        o.modifiers.new('w', 'WEIGHTED_NORMAL').keep_sharp = True
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.004, area_weight=0)
        bpy.ops.object.mode_set(mode='OBJECT')
        # Grundfarbe (mit Fugenschatten) als Leuchtfarbe backen
        im = bpy.data.images.new('bild', PX, PX)
        cls = []
        for sl in o.material_slots:
            m = sl.material
            nt = m.node_tree
            tc = [n for n in nt.nodes if n.type == 'TEX_COORD']
            if tc:
                a = nt.nodes.new('ShaderNodeAttribute')
                a.attribute_name = 'oc'
                for t in tc:
                    for l in list(t.outputs['Object'].links):
                        nt.links.new(a.outputs['Vector'], l.to_socket)
            p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
            leucht = p.inputs['Emission Strength'].default_value > .4 or m.name.startswith('glut')
            glanz = p.inputs['Metallic'].default_value > .4 or (not p.inputs['Metallic'].links and p.inputs['Coat Weight'].default_value > .45)
            cls.append((1 if m.name.startswith('c1_') else 2 if m.name.startswith('c2_') else 0) + (3 if glanz else 0) + (6 if leucht else 0))
            e, q = nt.nodes.new('ShaderNodeEmission'), next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None) or nt.nodes.new('ShaderNodeOutputMaterial')
            bc = p.inputs['Base Color']
            if bc.links:
                nt.links.new(bc.links[0].from_socket, e.inputs['Color'])
            else:
                e.inputs['Color'].default_value = bc.default_value
            nt.links.new(e.outputs[0], q.inputs['Surface'])
            t = nt.nodes.new('ShaderNodeTexImage')
            t.image = im
            nt.nodes.active = t
        S.cycles.samples = 24
        S.render.bake.margin = 3
        bpy.ops.object.bake(type='EMIT')
        px = np.array(im.pixels, np.float32).reshape(PX, PX, 4)[::-1, :, :3]
        # Netz auslesen, gleiche Ecken zusammenlegen
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        me.calc_loop_triangles()
        nl = len(me.loops)
        vi, uv, nr = np.empty(nl, np.int32), np.empty(nl * 2, np.float32), np.empty(nl * 3, np.float32)
        me.loops.foreach_get('vertex_index', vi)
        me.uv_layers.active.data.foreach_get('uv', uv)
        me.corner_normals.foreach_get('vector', nr)
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get('co', co)
        nt_ = len(me.loop_triangles)
        tl, tm = np.empty(nt_ * 3, np.int32), np.empty(nt_, np.int32)
        me.loop_triangles.foreach_get('loops', tl)
        me.loop_triangles.foreach_get('material_index', tm)
        lc = np.zeros(nl, np.int32)
        lc[tl.reshape(-1, 3)] = np.array(cls)[tm][:, None]
        E = np.c_[co.reshape(-1, 3)[vi], nr.reshape(-1, 3), uv.reshape(-1, 2), lc]
        Q = np.round(E * np.array([2000] * 3 + [60] * 3 + [4096] * 2 + [1]))
        _, i, inv = np.unique(Q, axis=0, return_index=True, return_inverse=True)
        V, T = E[i], inv.ravel()[tl].reshape(-1, 3)
        T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
        np.savez_compressed(os.path.join(out, name + '.npz'), v=V.astype(np.float32), t=T, px=np.round(np.clip(px, 0, 1) * 255).astype(np.uint8))
        print('fertig', name, len(V), 'Punkte', len(T), 'Dreiecke', V[:, :3].min(0).round(2), V[:, :3].max(0).round(2), flush=True)


# Größe im Spiel (1 = ein Feld): Breite, Höhe, Tiefe, Art, Unterkante. Art: m = Mitte des Felds, w = an der Wand, b = liegt am Boden
MASS = dict(
    bed1=(.94, .28, .70), bed2=(.92, .95, 1.86), bed3=(1.9, 1.0, 1.88), bedk=(1.92, 2.1, 1.92),
    table1=(.96, .84, .96), table2=(1.9, 1.11, .80), chair=(.50, 1.08, .56), stool=(.46, .46, .46), bench=(1.85, .92, .62), sofa=(1.9, .95, .85), throne=(.92, 1.75, .85),
    shelf=(.94, .60, .28, 'w', 1.0), bookcase=(1.9, 2.0, .48, 'w'), wardrobe=(.94, 1.92, .55, 'w'), chest=(.86, .54, .58), desk=(1.9, 1.42, .86), hearth=(1.9, 1.9, .94, 'w'), stove=(.88, 1.7, .76),
    lampf=(.58, 1.6, .58), candle=(.55, 1.2, .28), rug=(1.86, .03, 1.60, 'b'), rugs=(.94, .03, .74, 'b'), tapestry=(1.8, 1.15, .08, 'w', .75), banner=(.80, 1.25, .07, 'w', .70), mirror=(.74, 1.02, .08, 'w', .80),
    painting=(.94, .72, .07, 'w', 1.0), painting_1=(.68, .88, .07, 'w', .90), clock=(.52, 1.95, .38), statue=(.76, 1.75, .70), armor=(.76, 1.75, .50), barrel=(.76, .84, .76), crate=(.72, .68, .72),
    piano=(1.85, 1.35, .90), globe=(.78, 1.15, .78), aquarium=(1.9, 1.2, .72), bath=(1.9, .78, .94), basket=(.92, .34, .74), harp=(.80, 1.40, .26), vase=(.50, .76, .44), trophy=(.80, .90, .50, 'w', 1.0),
    plant_0=(.84, .76, .78), plant_1=(.95, 1.35, .90), plant_2=(.50, .95, .36), plant_3=(.90, 1.35, .90), workbench=(1.9, 1.47, .94),
    # draußen
    obench=(1.85, .95, .64), lantern=(.62, 2.5, .62), fountain=(1.9, 1.75, 1.9), fbed=(1.9, .80, .92), ostatue=(.92, 2.3, .92), hedge=(1.0, 1.0, .94), arch=(1.0, 2.25, .62), sign=(.92, 1.75, .40), birdbath=(.78, .95, .72),
    owell=(.96, 1.5, .90), pavilion=(1.96, 2.35, 1.96), flag=(1.9, 3.1, .60, 'o'), sundial=(.72, .95, .72), campfire=(.80, .95, .80), stonepath=(.98, .10, .96), cart=(1.9, 1.15, .92), hay=(.96, .66, .74), obelisk=(.86, 2.75, .86),
    picnic=(1.9, 1.05, .98), swing=(1.9, 1.75, .92), planter=(.80, 1.25, .80), planter_1=(.62, 1.6, .62), planter_2=(.92, 1.35, .92), scarecrow=(.98, 1.5, .46), fence=(1.0, .85, .16), pond=(1.96, .72, 1.80),
    # Bergbau (eigene Datei: pack ORDNER bergbau)
    erz_0=(1.16, .74, 1.04), erz_1=(1.22, .58, 1.06), erz_2=(1.06, .92, 1.0), smelter=(.98, 1.55, .98),
    # Betten im Hausrat (gleiche Modelle wie oben, niedriger)
    h_bett=(.92, .80, 1.94), h_himmel=(.97, 2.10, 1.98), h_dbett=(1.92, .84, 1.94))


def anpassen(n, v):
    """Modell auf Spielgröße bringen; Ursprung = Feldmitte (bei Wandstücken Mitte der Wandkante)"""
    if n.startswith(('h_', 'e_')) and n not in MASS:   # Hausrat ist schon in Feldmaß gebaut (1 Feld = 2,5)
        v = v.copy()
        v[:, :3] *= .4
        return v
    g = MASS.get(n) or MASS[n.split('_')[0]]
    w, h, d, art, y0 = g + ('m', 0)[len(g) - 3:]
    v = v.copy()
    if art == 'b':
        v[:, :6] = np.c_[v[:, 0], v[:, 2], -v[:, 1], v[:, 3], v[:, 5], -v[:, 4]]
    lo, hi = v[:, :3].min(0), v[:, :3].max(0)
    if n.startswith(('arch', 'hedge', 'fbed', 'hay', 'scarecrow', 'pond', 'stonepath', 'plant', 'cart')):
        lo[1] = 0                                      # Halme und Blätter dürfen in den Boden ragen
    k = np.array([w, h, d]) / (hi - lo)
    p = (v[:, :3] - lo) * k - np.array([w / 2, -y0 if art != 'b' else -.004, 0 if art == 'w' else d / 2])
    if art == 'o':                                     # Mast genau in die Feldmitte
        p[:, 0] = v[:, 0] * k[0]
    q = v[:, 3:6] / k
    v[:, :3], v[:, 3:6] = p, q / np.linalg.norm(q, axis=1, keepdims=True).clip(1e-6)
    return v


def pack(d, datei='moebel'):
    """Alle Netze eines Ordners in eine Datei: moebel (Katalog, Dorf) oder hausrat (nur Namen mit h_)"""
    from PIL import Image
    nm = lambda f: os.path.basename(f)[:-4]
    # e_-Modelle: stuben.txt (aus werkzeuge/stuben_teilen.mjs) nennt die aus Eichenhain, alle anderen kommen in orte
    hier = set(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stuben.txt')).read().split())
    fs = [f for f in sorted(glob.glob(os.path.join(d, '*.npz'))) if ('hausrat' if nm(f)[:2] == 'h_' else ('stuben' if nm(f) in hier else 'orte') if nm(f)[:2] == 'e_' else '') == (datei if datei in ('hausrat', 'stuben', 'orte') else '')]
    D = [(os.path.basename(f)[:-4], np.load(f)) for f in fs]
    sp = math.ceil(math.sqrt(len(D)))
    B = 2048 if len(D) > 16 else 1024                  # alle Bilder in einem Blatt
    P = B // sp
    A = np.zeros((B, B, 3), np.uint8)
    vb, ib, rg, base = [], [], {}, 0
    for k, (n, z) in enumerate(D):
        x, y = k % sp * P, k // sp * P
        A[y:y + P, x:x + P] = np.array(Image.fromarray(z['px']).resize((P, P), Image.LANCZOS))
        v = anpassen(n, z['v'])
        a = np.zeros(len(v), dtype=[('p', '<i2', 3), ('r', '<i2'), ('n', 'i1', 4), ('u', '<u2', 2)])
        s = float(np.abs(v[:, :3]).max())
        a['p'], a['r'] = np.round(v[:, :3] / s * 32767), v[:, 8]
        a['n'][:, :3] = np.round(v[:, 3:6] * 127)
        a['u'][:, 0] = np.round((x + v[:, 6] * P) / A.shape[1] * 65535)
        a['u'][:, 1] = np.round((y + (1 - v[:, 7]) * P) / A.shape[0] * 65535)
        o = sum(len(i) for i in ib)
        # Jedes Möbel zählt seine Punkte ab 0: so reichen 16-Bit-Nummern für alle zusammen
        rg[n] = [o, z['t'].size, base, round(s, 4), int('w' in (MASS.get(n) or MASS.get(n.split('_')[0]) or ()))]
        vb.append(a)
        ib.append(z['t'].ravel())
        base += len(v)
    vb, ib = np.concatenate(vb), np.concatenate(ib)
    h = json.dumps(dict(v=base, i=len(ib), r=rg), separators=(',', ':')).encode()
    h += b' ' * ((4 - len(h) % 4) % 4)
    open(os.path.join(AUS, datei + '.bin'), 'wb').write(b'AKF1' + struct.pack('<I', len(h)) + h + vb.tobytes() + ib.astype('<u2').tobytes())
    Image.fromarray(A).save(os.path.join(AUS, datei + '_f.webp'), quality=84, method=5)
    print(len(D), 'Möbel', base, 'Punkte', len(ib) // 3, 'Dreiecke', A.shape, [os.path.getsize(os.path.join(AUS, f)) // 1024 for f in (datei + '.bin', datei + '_f.webp')], 'KB')


if __name__ == '__main__':
    bau(sys.argv[2], sys.argv[3:]) if sys.argv[1] == 'bau' else pack(*sys.argv[2:4])
