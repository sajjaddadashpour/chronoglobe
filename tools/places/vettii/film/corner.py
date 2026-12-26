#!/usr/bin/env python3
"""One corner of the garden court with film light: the two boys with tied hands, the trough between them, two columns, and the
ground and the painted wall behind them, about 78 CE.

    python3 tools/places/vettii/film/corner.py WORK layout | bake GROUP SIZE SAMPLES | view NAME CAMERA LOOK LENS

WORK holds boy.npz (boy.py). The rest of the house comes from the built model and gives light and shade, as in bake.py; sun and
sky are those of the walk (site.json), so that the corner fits the rooms around it. Each picture stores light that leaves the
surface, over one brightest value, in sRGB steps: the walk's own exposure and tone go on top.
Plan axes: x east, y north, z up, metres.
"""
import json
import math
import os
import sys
import time

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(HERE, '..', '..')
sys.path[:0] = [HERE, TOOLS, os.path.join(TOOLS, 'film')]
import bake  # noqa: E402
import column  # noqa: E402
import stuff  # noqa: E402

WORK, DO = os.path.abspath(sys.argv[1]), sys.argv[2:]
BASE = os.path.join(bake.ROOT, 'public', 'places', 'vettii')
COLUMNS = [(-18.93, -4.47), (-18.93, -1.39)]
BOYS = [(-18.80, -3.97, 1), (-18.80, -1.89, -1)]            # beside the columns, turned to the trough and to each other: along y
TROUGH = (-18.40, -2.93)                                    # in the rain-water channel (Mau 1896, p. 37)
H = .93                                                       # the posts
SPAN = (-6.0, .14)                                           # along the wall
GONE = [[x - .37, x + .37, y - .37, y + .37, -.2, 4.585] for x, y in COLUMNS] + [[x - .25, x + .25, y - .25, y + .25, -.2, 1.75] for x, y, _ in BOYS] + [[-18.72, -18.08, -3.56, -2.30, -.2, .85]]
# the other sides of the garden: who stands where, turned which way (degrees from x), and where the water comes out (garden.mjs has the same places)
S0, N0, W0, E0 = -14.1, 4.57, -18.58, -9.25
COURT = [('bacchus', -13.01, -14.32, 90, (-13.1, -14.2, 1.2)), ('satyr-skin', -15.13, -14.32, 90, (-15.04, -14.2, 1.2)), ('boy-hare', W0, S0, 45, None), ('youth-kid', W0, N0, -45, (W0 + .1, N0 - .1, 1.28)),
         ('boy-duck', -14.84, 4.79, 0, None), ('boy-duck', -12.55, 4.79, 180, None), ('satyr-jar', E0, N0, -135, (E0 - .1, N0 - .1, 1.28)), (None, E0, S0, 0, None), (None, -9.03, -2.24, 0, None), (None, -9.03, -4.33, 0, None)]
TROUGHS = [(-14.07, -13.92, False), (-13.7, 4.39, False), (-9.43, -3.28, True)]
GONE += [[x - .26, x + .26, y - .26, y + .26, -.2, 1.75] for _, x, y, _, _ in COURT]
GONE += [[x - (.34 if t else .64), x + (.34 if t else .64), y - (.64 if t else .34), y + (.64 if t else .34), -.2, .85] for x, y, t in TROUGHS]
START = time.time()
json.dump([[round(q, 3) for q in b] for b in GONE], open(os.path.join(WORK, 'gone.json'), 'w'))


def say(*a):
    print(f'{time.time() - START:6.0f}', *a, flush=True)


# --- shapes -----------------------------------------------------------------------------------------------------------

def loop(hx, hy, r, n=5):
    """An oblong with round corners, counter-clockwise."""
    r = min(r, hx * .98, hy * .98)
    a = np.linspace(0, np.pi / 2, n)
    out = []
    for i, (sx, sy) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)]):
        b = a + i * np.pi / 2
        out.append(np.stack([sx * (hx - r) + r * np.cos(b), sy * (hy - r) + r * np.sin(b)], 1))
    return np.concatenate(out)


def oblong(profile, hx, hy, r=.012, cap=True):
    """A box turned from a profile of (how far out, height). The corners stay a little round, as cut and handled marble does."""
    rows = [np.column_stack([loop(hx + d, hy + d, max(.002, r + d * .5)), np.full(20, z)]) for d, z in profile]
    v = np.concatenate(rows)
    n = 20
    f = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(len(rows) - 1) for j in range(n)]
    tri = []
    if cap:
        for at, z, up in ((0, profile[0][1], False), ((len(rows) - 1) * n, profile[-1][1], True)):
            c = len(v)
            v = np.concatenate([v, [[0, 0, z]]])
            tri += [[at + j, at + (j + 1) % n, c] if up else [at + (j + 1) % n, at + j, c] for j in range(n)]
    return v, np.array(f), np.array(tri).reshape(-1, 3)


def moved(part, x=0., y=0., z=0., turn=False):
    v, f, t = part
    v = np.stack([-v[:, 1], v[:, 0], v[:, 2]], 1) if turn else v
    return v + [x, y, z], f, t


def trough():
    """1.18 by 0.58 m on two feet, like the one between statues I and II (Mau 1896, p. 37). The flat tub with its sloping sides, the
    broad rim and the slabs with a moulded foot follow Brogi's photograph of about 1896 (no. 10439). Heights are read off it."""
    tub = [(-.105, .628), (-.100, .631), (-.092, .650), (-.060, .668), (-.052, .676), (-.050, .690), (-.006, .772), (-.002, .780), (-.005, .785), (0, .792), (0, .813), (-.006, .82),
           (-.034, .82), (-.042, .814), (-.046, .800), (-.085, .735), (-.110, .700), (-.135, .690)]
    slab = [(.040, -.155), (.040, -.105), (.034, -.095), (.018, -.078), (.012, -.060), (.004, -.040), (0, .02), (-.006, .30), (-.008, .560), (-.002, .580), (.008, .590), (.010, .604), (.018, .612), (.018, .631)]
    parts = [oblong(tub, .59, .29, .012)] + [moved(oblong(slab, .070, .185, .006), s * .34) for s in (-1, 1)]
    return parts


def pedestal():
    """The square post of a statue: masonry under stucco, .93 m high (Mau 1896, p. 36), rubbed round at the edges."""
    return oblong([(-.004, .015), (0, .04), (.002, .2), (0, .5), (.001, .8), (-.001, .905), (-.006, .922), (-.016, .93)], .185, .185, .016)


def spout(x, y, turn, tip):
    """The lead pipe of the others: from the post behind the figure, past its side, to the mouth."""
    f = np.array([math.cos(math.radians(turn)), math.sin(math.radians(turn)), 0])
    tip = np.array(tip)
    a = np.array([x, y, H]) - f * .13
    side = tip - [x, y, 0]; side -= f * (side @ f); side[2] = 0
    side = side / (np.linalg.norm(side) + 1e-9) if np.linalg.norm(side) > .02 else np.array([-f[1], f[0], 0])
    b = np.array([x, y, tip[2] + .03]) - f * .10 + side * .11
    t = np.linspace(0, 1, 18)[:, None]
    return tubed((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t ** 2 * tip)


def pipe(x, y, way):
    """The lead pipe: up behind the statue and through between the arm and the side towards the trough. It lies on the side of the walk."""
    t = np.linspace(0, 1, 14)[:, None]
    a, b, c = np.array([x - .06, y - way * .125, H + .10]), np.array([x - .085, y - way * .115, H + .33]), np.array([x - .108, y + way * .075, H + .262])
    p = (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t ** 2 * c
    return tubed(p)


def tubed(p):
    w = np.linspace(0, 2 * np.pi, 13)[:-1]
    d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]
    u = np.cross(d, [0, 0, 1.]); u /= np.linalg.norm(u, axis=1)[:, None]
    n = np.cross(d, u)
    ring = lambda r: p[:, None] + r * (np.cos(w)[None, :, None] * u[:, None] + np.sin(w)[None, :, None] * n[:, None])
    q = np.concatenate([ring(.0085), ring(.0055)[-1:], ring(.005)[-3:-2]])
    return column.Mesh().grid(q, True).done()


def strip(profile, step=.35):
    """A band along the wall with the given section (x, z)."""
    y = np.linspace(*SPAN, int((SPAN[1] - SPAN[0]) / step) + 1)
    p = np.array(profile, float)
    return column.Mesh().grid(np.stack([np.broadcast_to(p[:, None, 0], (len(p), len(y))), np.broadcast_to(y, (len(p), len(y))), np.broadcast_to(p[:, None, 1], (len(p), len(y)))], -1), flip=True).done()


# --- Blender ----------------------------------------------------------------------------------------------------------

def mesh(name, v, faces, mat, smooth=40.):
    m = bpy.data.meshes.new(name)
    m.from_pydata(np.asarray(v, float).tolist(), [], [list(map(int, q)) for f in faces for q in f])
    m.validate()
    o = bpy.data.objects.new(name, m)
    bpy.context.scene.collection.objects.link(o)
    m.materials.append(mat)
    if smooth:
        m.polygons.foreach_set('use_smooth', np.ones(len(m.polygons), bool))
        m.set_sharp_from_angle(angle=math.radians(smooth))
    return o


def big(name, v, f, mat):
    """Many triangles or quads at once."""
    m = bpy.data.meshes.new(name)
    k = f.shape[1]
    m.vertices.add(len(v)); m.vertices.foreach_set('co', np.asarray(v, np.float32).ravel())
    m.loops.add(f.size); m.loops.foreach_set('vertex_index', f.astype(np.int32).ravel())
    m.polygons.add(len(f)); m.polygons.foreach_set('loop_start', np.arange(0, f.size, k, dtype=np.int32))
    m.update(calc_edges=True)
    m.materials.append(mat)
    m.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
    o = bpy.data.objects.new(name, m)
    bpy.context.scene.collection.objects.link(o)
    return o


def join(name, objects):
    for o in bpy.data.objects:
        o.select_set(o in objects)
    bpy.context.view_layer.objects.active = objects[0]
    if len(objects) > 1:
        bpy.ops.object.join()
    objects[0].name = name
    return objects[0]


def surroundings():
    """The rest of the house, with one colour a face, without the pieces made anew here."""
    f = os.path.join(WORK, 'house.npz')
    if not os.path.exists(f):
        P, C, _ = bake.triangles(BASE, 'complete')
        L, _ = leaves()
        np.savez(f, P=P, C=C, L=L)
    d = np.load(f)
    P, C, L = d['P'], d['C'], d['L']
    drop = np.zeros(len(P), bool)
    for b in GONE:
        a, c = np.array(b[::2]), np.array(b[1::2])
        drop |= ((P > a) & (P < c)).all((1, 2))
    P, C = P[~drop], C[~drop]
    say('house', len(P), 'triangles, taken out', int(drop.sum()), 'leaf cards', len(L))
    m = bpy.data.materials.new('house')
    t = m.node_tree; t.nodes.clear()
    a, b, o = (t.nodes.new(k) for k in ('ShaderNodeAttribute', 'ShaderNodeBsdfDiffuse', 'ShaderNodeOutputMaterial'))
    a.attribute_name = 'tone'
    t.links.new(a.outputs[0], b.inputs[0]); t.links.new(b.outputs[0], o.inputs[0])
    h = big('house', P.reshape(-1, 3), np.arange(len(P) * 3).reshape(-1, 3), m)
    h.data.polygons.foreach_set('use_smooth', np.zeros(len(P), bool))
    h.data.attributes.new('tone', 'FLOAT_COLOR', 'FACE').data.foreach_set('color', np.column_stack([C, np.ones(len(C))]).astype(np.float32).ravel())
    # leaves: cards cut into spots, so that the shade under a bush is broken
    N = stuff.Stuff('leaves')
    p = N.start()
    v = N.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 26.}).outputs[0]
    leaf = N.n('ShaderNodeBsdfDiffuse', {'Color': (.075, .125, .035, 1)}).outputs[0]
    thin = N.n('ShaderNodeBsdfTranslucent', {'Color': (.10, .19, .03, 1)}).outputs[0]
    both = N.n('ShaderNodeMixShader', {0: .35, 1: leaf, 2: thin}).outputs[0]
    N.t.links.new(N.n('ShaderNodeMixShader', {0: N.math('GREATER_THAN', v, .46), 1: both, 2: N.n('ShaderNodeBsdfTransparent').outputs[0]}).outputs[0], N.n('ShaderNodeOutputMaterial').inputs[0])
    big('leaves', L.reshape(-1, 3), np.arange(len(L) * 3).reshape(-1, 3), N.m)


def leaves():
    """The near leaf cards of the planting round the corner."""
    j, read = bake.glb(f'{BASE}/model-complete.glb')
    out = []
    for n in j['nodes']:
        e, prim = n['extras'], j['meshes'][n['mesh']]['primitives'][0]
        i = n.get('extensions', {}).get('EXT_mesh_gpu_instancing')
        if not i or not j['materials'][prim['material']]['extras'].get('leaf') or e['element'] != 'planting' or n['name'].endswith('far'):
            continue
        p, f, a = read(prim['attributes']['POSITION']).astype(np.float32), read(prim['indices']).astype(np.int64).reshape(-1, 3), i['attributes']
        t, r, s = read(a['TRANSLATION']), bake.spin(read(a['ROTATION'])), read(a['SCALE'])
        k = (t[:, 0] < -14.5) & (t[:, 0] > -20) & (-t[:, 2] > -8) & (-t[:, 2] < 2)
        q = np.einsum('nij,vj->nvi', r[k], p) * s[k][:, None] + t[k][:, None]
        q = q[:, f].reshape(-1, 3, 3)
        out.append(np.stack([q[..., 0], -q[..., 2], q[..., 1]], -1))
    return np.concatenate(out), None


def light():
    """Sun and sky of the walk. Its light on a surface is colour times brightness; a lamp of pi gives the same in Cycles."""
    bake.settings('vettii', 'complete')
    S = bpy.context.scene
    from mathutils import Vector
    L = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    S.collection.objects.link(L)
    way = np.array(bake.LIGHT['sun']); way /= np.linalg.norm(way)
    L.rotation_euler = (-Vector(way)).to_track_quat('-Z', 'Y').to_euler()
    c = np.array(bake.LIGHT['sun_colour'])
    L.data.angle = math.radians(.6); L.data.energy = math.pi * c.max(); L.data.color = c / c.max()
    w, h = 1024, 512
    u, v = np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h)
    az, el = (1 - u) * 2 * np.pi, (v - .5) * np.pi             # Blender's way round: the left edge looks along x, the middle along -x
    d = np.stack([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)], -1)
    im = bpy.data.images.new('sky', w, h, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'
    im.pixels.foreach_set(np.concatenate([bake.sky(d), np.ones((h, w, 1))], -1).astype(np.float32).ravel()); im.update()
    W = bpy.data.worlds.new('sky'); S.world = W
    T = W.node_tree; T.nodes.clear()
    e, b, o = (T.nodes.new('ShaderNode' + k) for k in ('TexEnvironment', 'Background', 'OutputWorld'))
    e.image = im
    T.links.new(e.outputs[0], b.inputs[0]); T.links.new(b.outputs[0], o.inputs[0])


def panels():
    """The triangles of the painted wall behind the corner, with their places in the sheet of photographs."""
    j, read = bake.glb(f'{BASE}/model-complete.glb')
    prim = j['meshes'][next(n for n in j['nodes'] if n['name'] == 'peristyle-paintings|fresco|')['mesh']]['primitives'][0]
    p, u = read(prim['attributes']['POSITION']), read(prim['attributes']['TEXCOORD_0'])
    f = read(prim['indices']).reshape(-1, 3).astype(int)
    P, U = np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1)[f], u[f]
    c = P.mean(1)
    k = (c[:, 0] < -22.3) & (c[:, 1] > SPAN[0] - .2) & (c[:, 1] < SPAN[1] + .36)
    return P[k], U[k]


def wall():
    """The painted wall as one sheet: the panels first and the small pictures on them, each a piece of the photographs."""
    from PIL import Image
    P, U = panels()
    (Y0, Y1), top, W = SPAN, 4.9, 3072
    a = np.asarray(Image.open(f'{BASE}/relief-colour.webp').convert('RGB'))
    pic = np.zeros((W, W, 3), np.uint8)
    y, z = np.meshgrid(Y0 + (np.arange(W) + .5) / W * (Y1 - Y0), (np.arange(W) + .5) / W * top)
    for k in np.argsort(P[..., 0].max(1), kind='stable'):
        p, u = P[k][:, 1:], U[k]
        lo, hi = p.min(0), p.max(0)
        i0, i1 = (np.clip((q - Y0) / (Y1 - Y0) * W, 0, W).astype(int) for q in (lo[0] - .004, hi[0] + .004))
        j0, j1 = (np.clip(q / top * W, 0, W).astype(int) for q in (lo[1] - .004, hi[1] + .004))
        if i1 <= i0 or j1 <= j0:
            continue
        q = np.stack([y[j0:j1, i0:i1], z[j0:j1, i0:i1]], -1)
        M = np.linalg.inv(np.column_stack([p, np.ones(3)]))
        b = np.concatenate([q, np.ones((*q.shape[:2], 1))], -1) @ M                    # weights of the three corners
        s = (b @ u) * a.shape[1::-1] - .5
        s = np.clip(s, 0, np.array(a.shape[1::-1]) - 1.001)
        o = s.astype(int); f = (s - o)[..., None, :]
        g = lambda dx, dy: a[o[..., 1] + dy, o[..., 0] + dx].astype(np.float32)
        c = (g(0, 0) * (1 - f[..., 0]) + g(1, 0) * f[..., 0]) * (1 - f[..., 1]) + (g(0, 1) * (1 - f[..., 0]) + g(1, 1) * f[..., 0]) * f[..., 1]
        inside = (b > -.003).all(-1)
        pic[j0:j1, i0:i1][inside] = c[inside].round().astype(np.uint8)
    im = bpy.data.images.new('panels', W, W); im.colorspace_settings.name = 'sRGB'
    im.pixels.foreach_set((np.concatenate([pic, np.full((W, W, 1), 255, np.uint8)], -1) / 255).astype(np.float32).ravel()); im.update()
    x = P[..., 0].min() + .013
    v = np.array([[x, Y0, 0], [x, Y1, 0], [x, Y1, top], [x, Y0, top]])
    o = big('wall', v, np.array([[0, 1, 2, 3]]), stuff.fresco(im))
    for n in ('UVMap', 'film'):
        o.data.uv_layers.new(name=n).data.foreach_set('uv', np.array([0, 0, 1, 0, 1, 1, 0, 1], np.float32))
    return o


def boy(k, fine):
    d = np.load(os.path.join(WORK, 'boy.npz'))
    v, f = d['v'].copy(), d['f']
    x, y, way = BOYS[k]
    if k:                 # the twin: the other hand, the other hip
        v[:, 1] *= -1; f = f[:, ::-1]
    a = way * (math.pi / 2 + .06)
    c, s = math.cos(a), math.sin(a)
    v = np.stack([v[:, 0] * c - v[:, 1] * s, v[:, 0] * s + v[:, 1] * c, v[:, 2]], 1) + [x, y, H - .002]
    o = big('boy%d%s' % (k, 'f' if fine else ''), v, f, MARBLE[0])
    if not fine:
        m = o.modifiers.new('d', 'DECIMATE'); m.ratio = 15000 / (len(f) * (f.shape[1] - 2))
        bpy.context.view_layer.objects.active = o; o.select_set(True)
        bpy.ops.object.modifier_apply(modifier='d')
    return o


def statue(k, name, x, y, turn, fine):
    d = np.load(os.path.join(WORK, name + '.npz'))
    v, f = d['v'].copy(), d['f']
    if name == 'boy-duck' and turn == 180:                      # the two bronze boys mirror each other: each carries the duck on the side of the walk (Mau 1896, p. 38)
        v[:, 1] *= -1; f = f[:, ::-1]
    a = math.radians(turn)
    v = np.stack([v[:, 0] * math.cos(a) - v[:, 1] * math.sin(a), v[:, 0] * math.sin(a) + v[:, 1] * math.cos(a), v[:, 2]], 1) + [x, y, H - .002]
    o = big('statue%d%s' % (k, 'f' if fine else ''), v, f, MARBLE[2 if name == 'boy-duck' else 0])
    if not fine:
        m = o.modifiers.new('d', 'DECIMATE'); m.ratio = 11000 / (len(f) * (f.shape[1] - 2))
        bpy.context.view_layer.objects.active = o; o.select_set(True)
        bpy.ops.object.modifier_apply(modifier='d')
    return o


MARBLE = []


def build(which, fine):
    """The pieces of one group. fine: what the light sees; otherwise the lighter shape that travels."""
    out = []
    if which == 'boys':
        for k, (x, y, turn) in enumerate(BOYS):
            out.append(boy(k, fine))
            v, f, t = pedestal()
            out.append(mesh('post', v + [x, y, 0], [f, t], STUCCO['base'], 32.))
            v, f = pipe(x, y, turn)
            out.append(big('pipe', v, f, STUCCO['lead']))
    elif which == 'posts':
        for _, x, y, _, _ in COURT:
            v, f, t = pedestal()
            out.append(mesh('post', v + [x, y, 0], [f, t], STUCCO['base'], 32.))
        for x, y, t in TROUGHS:
            for p in trough():
                v, f, c = moved(p, x, y, turn=t)
                out.append(mesh('trough', v, [f, c], MARBLE[1], 32.))
    elif which == 'statues':
        for k, (name, x, y, turn, tip) in enumerate(COURT):
            if name:
                out.append(statue(k, name, x, y, turn, fine))
            else:                                                       # the statue was missing when the house was dug out; its plinth was there
                v, f, t = oblong([(0, -.004), (.002, .004), (.002, .044), (-.004, .050)], .125, .115, .006)
                out.append(mesh('plinth', v + [x, y, H], [f, t], MARBLE[0], 32.))
            if tip:
                v, f = spout(x, y, turn, tip)
                out.append(big('pipe', v, f, STUCCO['lead']))
    elif which == 'columns':
        for x, y in COLUMNS:
            for n, (v, f) in column.parts(2. if fine else .8).items():
                a = COLUMNS.index((x, y)) * .13                       # not the same side of the same drum twice
                out.append(big('column-' + n, v + [x, y, .02], f, STUCCO[n]))
    elif which == 'ground':
        for v, f, t in (moved(p, *TROUGH, turn=True) for p in trough()):
            out.append(mesh('trough', v, [f, t], MARBLE[1], 32.))
        e = .004
        out.append(big('floor', *strip([(-22.385, e), (-20.8, e), (-19.25 - e, e)]), STUCCO['floor']))
        out.append(big('step', *strip([(-19.25 - e, e), (-19.25 - e, .018), (-19.25 + .004, .02 + e), (-18.62 - .004, .02 + e), (-18.62 + e, .016), (-18.62 + e, -.04 + e)]), STUCCO['step']))
        out.append(big('gutter', *strip([(-18.62 + e, -.04 + e), (-18.5, -.04 + e), (-18.5 + e, -.05), (-18.5 + e, -.14 + e), (-18.3 - e, -.14 + e), (-18.3 - e, -.04), (-18.3, -.03 + e), (-18.22, -.03 + e), (-18.22 + e, -.06 + e)]), STUCCO['gutter']))
        out.append(big('path', *strip([(-18.22 + e, -.06 + e), (-17.9, -.06 + e), (-17.36, -.06 + e)]), STUCCO['soil']))
        for o in out[-4:]:
            o.data.polygons.foreach_set('use_smooth', np.zeros(len(o.data.polygons), bool))
    else:
        out.append(wall())
    return out


STUCCO = {}
GROUPS = ['boys', 'columns', 'ground', 'wall', 'statues', 'posts']
SHARP = ['boys', 'columns', 'statues']                       # finer than the shape that travels: its light is carried over


def unwrap(o, how):
    if o.name == 'wall':
        return say('wall', f'{1000 * (SPAN[1] - SPAN[0]) / 2048:.1f} by {4900 / 2048:.1f} mm a pixel at 2048')
    o.data.uv_layers.new(name='film') if 'film' not in o.data.uv_layers else None
    o.data.uv_layers.active = o.data.uv_layers['film']
    bpy.context.view_layer.objects.active = o
    for q in bpy.data.objects:
        q.select_set(q is o)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    if 'statues' in o.name:         # folds and curls: Blender cuts them into thousands of scraps, xatlas follows them and gets twice as much out of the picture
        bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.object.mode_set(mode='OBJECT')
        import xatlas
        co, vi = np.empty(len(o.data.vertices) * 3, np.float32), np.empty(len(o.data.loops), np.int32)
        o.data.vertices.foreach_get('co', co); o.data.loops.foreach_get('vertex_index', vi)
        a, p = xatlas.Atlas(), xatlas.PackOptions()
        p.padding, p.resolution, p.bilinear = 3, 2048, True
        a.add_mesh(co.reshape(-1, 3), vi.reshape(-1, 3).astype(np.uint32)); a.generate(xatlas.ChartOptions(), p)
        _, ix, uv = a[0]
        o.data.uv_layers['film'].data.foreach_set('uv', (uv[ix.reshape(-1)] * [a.width, a.height] / max(a.width, a.height)).astype(np.float32).ravel())
    else:
        bpy.ops.uv.smart_project(angle_limit=math.radians(how), island_margin=.0012, area_weight=.3)
        bpy.ops.object.mode_set(mode='OBJECT')
    if 'column' in o.name:          # the shafts are rolled out in one piece
        m = o.data
        n = len(m.loops)
        vi, co = np.empty(n, np.int32), np.empty(len(m.vertices) * 3, np.float32)
        m.loops.foreach_get('vertex_index', vi); m.vertices.foreach_get('co', co); p = co.reshape(-1, 3)[vi]
        uv = np.empty(n * 2, np.float32); m.uv_layers['film'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
        fi = np.repeat(np.arange(len(m.polygons)), [q.loop_total for q in m.polygons])
        own = np.array(['stucco' == m.materials[q.material_index].name.split('.')[0] for q in m.polygons])
        for x, y in COLUMNS:
            at = own[fi] & (abs(p[:, 1] - y) < .5)
            a = np.arctan2(p[at, 1] - y, p[at, 0] - x) - math.pi         # the seam looks at the wall
            a = np.where(a < 0, a + 2 * np.pi, a)
            f = fi[at]
            hi = np.zeros(len(m.polygons)); np.maximum.at(hi, f, a)
            a = np.where(hi[f] - a > math.pi, a + 2 * np.pi, a)
            uv[at] = np.column_stack([a * .29 + (5 if y > -3 else 2), p[at, 2]])
        m.uv_layers['film'].data.foreach_set('uv', uv.ravel())
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
        bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.0015, rotate=True, scale=True)
        bpy.ops.object.mode_set(mode='OBJECT')
    o.data.calc_loop_triangles()
    uv = np.empty(len(o.data.loops) * 2, np.float32); o.data.uv_layers['film'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
    t = np.empty(len(o.data.loop_triangles) * 3, np.int32); o.data.loop_triangles.foreach_get('loops', t)
    a, b, c = uv[t.reshape(-1, 3)].transpose(1, 0, 2)
    used = float(np.abs((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])).sum() / 2)
    area = sum(p.area for p in o.data.polygons)
    say(o.name, len(o.data.loop_triangles), 'triangles', f'{area:.1f} m2, {used:.0%} used, {1000 * math.sqrt(area / used) / 2048:.1f} mm a pixel at 2048')


def scene(only=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene
    S.render.engine = 'CYCLES'; y = S.cycles
    y.device = 'CPU'; y.max_bounces = 6; y.diffuse_bounces = 4; y.glossy_bounces = 2; y.transparent_max_bounces = 12; y.sample_clamp_indirect = 6; y.use_adaptive_sampling = False
    y.caustics_reflective = y.caustics_refractive = False
    MARBLE[:] = [stuff.marble('luna'), stuff.marble('trough', .79), stuff.bronze()]
    white = (.735, .69, .60)
    STUCCO.update(stucco=stuff.stucco('stucco', white), base=stuff.stucco('base', (.68, .63, .54), low=.45), leaves=stuff.stucco('leaves', (.76, .72, .64)), volutes=stuff.stucco('volutes', (.76, .72, .64)),
                  relief=stuff.stucco('relief', (.62, .36, .26), .55), red=stuff.stucco('red', (.36, .060, .040), .45), blue=stuff.stucco('blue', (.045, .105, .245), .40),
                  yellow=stuff.stucco('yellow', (.66, .385, .100), .45), ovoli=stuff.stucco('ovoli', (.80, .76, .68)), green=stuff.stucco('green', (.17, .24, .115), .45),
                  lead=stuff.flat((.16, .165, .17)), floor=stuff.floor(), step=stuff.signinum(), gutter=stuff.signinum(False), soil=stuff.soil())
    surroundings()
    light()
    G = {}
    for g in GROUPS:
        G[g] = join(g + '-fine', build(g, True)) if g in SHARP else join(g, build(g, True))
    say('scene ready')
    return G


def store(img, size, path):
    px = np.empty(size * size * 4, np.float32); img.pixels.foreach_get(px)
    np.save(path + '.npy', px.reshape(size, size, 4)[::-1, :, :3].astype(np.float16))


if __name__ == '__main__':
    G = scene()
    S = bpy.context.scene
    if DO[0] == 'view':
        name, cam, look, lens = DO[1:5]
        from mathutils import Vector
        a, b = (Vector([float(q) for q in w.split(',')]) for w in (cam, look))
        C = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(C); S.camera = C
        C.location = a; C.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); C.data.lens = float(lens)
        w, h, n = (int(q) for q in (DO[5] if len(DO) > 5 else '960x720x24').split('x'))
        S.render.resolution_x, S.render.resolution_y, S.cycles.samples = w, h, n
        S.cycles.use_denoising = True
        S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = -.55
        S.render.image_settings.file_format = 'JPEG'; S.render.filepath = os.path.join(WORK, name + '.jpg')
        bpy.ops.render.render(write_still=True)
        say('drawn', name)
        sys.exit()
    for g in GROUPS:           # the shape that travels, with its places on the picture
        if DO[0] == 'bake' and g != DO[1]:
            continue
        if g in SHARP:
            o = join(g, build(g, False))
        else:
            o = G[g]
        unwrap(o, 60 if g in ('boys', 'statues') else 66)
        m = o.data; m.calc_loop_triangles()
        n = len(m.loops)
        vi = np.empty(n, np.int32); m.loops.foreach_get('vertex_index', vi)
        co = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', co)
        uv = np.empty(n * 2, np.float32); m.uv_layers['film'].data.foreach_get('uv', uv)
        t = np.empty(len(m.loop_triangles) * 3, np.int32); m.loop_triangles.foreach_get('loops', t)
        mats = np.empty(len(m.loop_triangles), np.int32); m.loop_triangles.foreach_get('material_index', mats)
        np.savez(os.path.join(WORK, 'low-' + g), p=co.reshape(-1, 3)[vi], uv=uv.reshape(-1, 2), t=t.reshape(-1, 3), m=mats, names=[q.name for q in m.materials])
        if DO[0] != 'bake':
            continue
        size, n = int(DO[2]), int(DO[3])
        img = bpy.data.images.new('film', size, size, float_buffer=True); img.colorspace_settings.name = 'Linear Rec.709'
        targets = {s.material for s in o.material_slots}
        for q in targets:
            x = q.node_tree.nodes.new('ShaderNodeTexImage'); x.image = img; q.node_tree.nodes.active = x
        B = S.render.bake
        B.margin = 10; B.margin_type = 'EXTEND'
        B.use_pass_direct = B.use_pass_indirect = B.use_pass_diffuse = B.use_pass_emit = True
        B.use_pass_glossy = g == 'statues'; B.use_pass_transmission = False        # a little shine for the bronze
        hi = g in SHARP
        B.use_selected_to_active = hi; B.cage_extrusion = .006 if g != 'columns' else .010; B.max_ray_distance = .02 if g != 'columns' else .03
        for q in bpy.data.objects:
            q.select_set(q is o or (hi and q is G[g]))
        bpy.context.view_layer.objects.active = o
        S.cycles.samples = n
        bpy.ops.object.bake(type='COMBINED', use_clear=True)
        store(img, size, os.path.join(WORK, 'raw-' + g))
        say('BAKED', g, size, n)
