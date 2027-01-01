"""The people of Notre-Dame, Paris, about 1258: bodies from MakeHuman (CC0), dress cut and draped in Blender. Uses the processor only.

    python3.13 -m pip install bpy numpy pillow scipy
    python3.13 tools/places/notre-dame/people.py [name ... | pack]      # writes people.glb, people-colour.webp, people-form.webp
    node tools/places/pack.mjs public/places/notre-dame/people.glb

What was worn: the cotte, a loose gown with narrow sleeves, to the calf for men at work and to the ground for women; hose and low shoes; the coif, a
white linen cap tied under the chin; veils and chin bands of linen for women; the white surplice and black cloak of a canon in choir, and the shaved
crown of clerks. So picture books and sculpture of the time show it; no figure here copies one. Colours, faces, builds and poses are guesses, and
nobody's portrait: the masters Jean de Chelles and Pierre de Montreuil are not shown.
PEOPLE_WORK: folder for unfinished work. HUMAN_PACK: a copy of the body data, if it is already on this computer.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('PEOPLE_WORK', os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-notre-dame'))
import numpy as np  # noqa: E402

_s = importlib.util.spec_from_file_location('north', os.path.join(HERE, '..', 'lanse-aux-meadows', 'people.py'))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
A = L.A
P0 = T = A.P0
P0.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'notre-dame')
P0.WORK = A.WORK = L.A.WORK = os.environ['PEOPLE_WORK']
step, noise, tris, rod = P0.step, P0.smooth_noise, P0.tris, P0.rod
LINEN, WOOD, IRON, STONE = (232, 226, 210), (146, 112, 74), (92, 92, 94), (222, 212, 188)
plain_locks, plain_head, plain_build, plain_tool = A.H.locks, A.head, L.build, L.tool


def locks(q, tonsure=False, **kw):
    """Hair in locks; with the crown shaved as clerks wore it."""
    up, hair, shade = plain_locks(q, **kw)
    if tonsure:
        bald = step(.066, .056, np.hypot(q[:, 0] + .088, q[:, 1])) * step(.03, .06, q[:, 2])
        up, hair = up * (1 - bald), hair * (1 - .93 * bald)
    return up, hair, shade


def cover(kind, col):
    """Linen on the head, in the head's own measures (eyes at 0, x forward). Returns points, triangles, colours."""
    out, col = [], np.array(col, float)

    def shell(low, top, rx, ry, turn, flare=0., fold=0., snug=0., n=200, m=70, thick=.0016):
        a, h = np.meshgrid(np.linspace(-np.pi, np.pi, n, endpoint=False), np.linspace(0, 1, m) ** .9)
        z = low(a) + (top - low(a)) * h
        up = np.clip((z - turn) / (top - turn), 0, 1)
        down = np.maximum(0, turn - .03 - z)
        r = np.sqrt(np.maximum(1 - up ** 2.3, 0)) * (1 + 0 * z)
        wave = np.sin(a * 13 + 1.7 * np.sin(a * 3) + 9 * z) * fold * step(.0, .16, down) + .0012 * np.sin(a * 7 + z * 60) * (r > .2)
        r = r * (1 - snug * step(.02, -.085, z))
        shells = []
        for off in (0., thick):
            q = r + (flare * down + wave) / .11
            shells.append(np.stack([-.070 + np.cos(a) * (rx + off) * q, np.sin(a) * (ry + off) * q * (1 + 1.1 * flare * down / .11 * .3), z + off * up], 2).reshape(-1, 3))
        i = np.arange(n * (m - 1))
        e = i // n * n + (i + 1) % n
        f = tris(np.stack([i, e, e + n, i + n], 1))
        g = f[:, ::-1]
        v = np.concatenate([shells[1], shells[0]])
        shade = .93 + .07 * np.sin(v[:, 2] * 700) * np.sin(np.arctan2(v[:, 1], v[:, 0] + .07) * 160)
        hem = np.tile((h < .03).ravel(), 2)
        out.append((v, np.concatenate([f, g + n * m]), col * (shade - .10 * hem)[:, None]))

    def strap(P, w, col=col):
        """A band of cloth along the points P, w wide."""
        P = np.array(P, float)
        s = np.linspace(0, len(P) - 1, 60)
        p = np.stack([np.interp(s, np.arange(len(P)), P[:, i]) for i in range(3)], 1)
        g = np.exp(-.5 * (np.arange(-4, 5) / 2.) ** 2)
        p = np.stack([np.convolve(np.pad(p[:, i], 4, 'edge'), g / g.sum(), 'valid') for i in range(3)], 1)
        t = np.gradient(p, axis=0)
        o = p - [-.060, 0, -.02]
        o -= t * ((o * t).sum(1) / (t * t).sum(1))[:, None]
        o /= np.linalg.norm(o, axis=1)[:, None]
        b = np.cross(t, o)
        b /= np.linalg.norm(b, axis=1)[:, None]
        rows = [p + b * w * u + o * d for u, d in ((-.5, 0), (-.45, .0022), (0, .003), (.45, .0022), (.5, 0), (.4, -.001), (-.4, -.001))]
        v, n, m = np.concatenate(rows), 60, 7
        i = (np.arange(59) + np.arange(m)[:, None] * n).ravel()
        f = tris(np.stack([i, i + 1, (i + 1 + n) % (n * m), (i + n) % (n * m)], 1))
        flip = np.einsum('ij,ij->', np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), np.tile(o, (m, 1))[f[:, 0]] * np.repeat([1, 1, 1, 1, 1, -1, -1], n)[f[:, 0]][:, None]) < 0
        out.append((v, f[:, ::-1] if flip else f, np.tile(col * .97, (len(v), 1))))
    if kind == 'coif':
        shell(lambda a: .052 - .030 * step(.45, 1.0, np.abs(a)) - .078 * step(1.0, 1.35, np.abs(a)) - .022 * step(2.2, 2.9, np.abs(a)), .128, .1165, .0950, .030, snug=.13)
        strap([(-.052, .092, -.040), (-.040, .080, -.080), (-.022, .046, -.122), (-.012, 0, -.137), (-.022, -.046, -.122), (-.040, -.080, -.080), (-.052, -.092, -.040)], .012)
        for s in (-1, 1):
            v, t = rod((-.008, s * .002, -.135), (.004, s * .022, -.158), .004, .003, 8)
            out.append((v, t, np.tile(col, (len(v), 1))))
    if kind in ('veil', 'hood'):
        shell(lambda a: .056 - .306 * step(.74, 1.04, np.abs(a)) + .085 * np.exp(-((np.abs(a) - 1.5) / .42) ** 2) - .02 * step(2.0, 3.1, np.abs(a)), .137, .1240, .1010, .030, .25, .007, 0., 260, 90)
        strap([(-.050, .094, .040), (-.030, .086, -.020), (-.022, .072, -.075), (-.012, .038, -.122), (-.006, 0, -.136), (-.012, -.038, -.122), (-.022, -.072, -.075), (-.030, -.086, -.020), (-.050, -.094, .040)], .036)
    if kind == 'hat':  # a straw hat of a worker in the sun, over the coif
        a, u = np.meshgrid(np.linspace(-np.pi, np.pi, 120, endpoint=False), np.linspace(0, 1, 40))
        for off, turn in ((.004, 1), (0, -1)):
            r = np.where(u < .5, .205 - .19 * u, .11 * np.sqrt(np.maximum(0, 1 - ((u - .5) * 2) ** 2.4)))
            z = np.where(u < .5, .062 + .030 * u, .078 + .078 * np.sin((u - .5) * np.pi)) + off
            v = np.stack([-.072 + np.cos(a) * r * 1.12, np.sin(a) * r, z + .010 * np.cos(a * 2) * (u < .5)], 2).reshape(-1, 3)
            i = np.arange(120 * 39)
            e = i // 120 * 120 + (i + 1) % 120
            f = tris(np.stack([i, e, e + 120, i + 120], 1))[:, ::turn]
            out.append((v, f, np.array((206, 176, 112), float) * (.86 + .14 * np.sin(u.ravel() * 150 + a.ravel() * 2))[:, None]))
    V, n = np.concatenate([o[0] for o in out]), np.cumsum([0] + [len(o[0]) for o in out])
    return V, np.concatenate([o[1] + j for o, j in zip(out, n)]), np.concatenate([o[2] for o in out])


def head(b, B, P, who):
    parts, E, k = plain_head(b, B, P, who)
    for kind, col in who.get('cover', ()):
        v, t, rgb = cover(kind, col)
        parts.append(dict(v=P0.follow_head(b, B, v * k + E), t=t, rgb=rgb, name='cap'))
    return parts, E, k


def tool(kind, end, zb):
    """What a hand holds, besides what the model from L'Anse aux Meadows has."""
    def grip(s):
        return (end.at('finger3-2.' + s) + end.at('finger3-3.' + s) + end.at('wrist.' + s) * .6 + end.at('finger2-2.' + s) * .8 + end.at('finger1-3.' + s) * .6) / 4.
    out = []

    def stick(a, b, ra, rb, col):
        v, t = rod(tuple(a), tuple(b), ra, rb)
        out.append(dict(v=v, t=t, rgb=np.full((len(v), 3), col, float) * (.94 + .06 * np.sin(v[:, 2:3] * 260)), name='tool'))

    def block(c, ex, ey, ez, col, name='tool'):
        q = np.array([[a, b, c_] for a in (-1, 1) for b in (-1, 1) for c_ in (-1, 1)], float)
        v = c + q[:, :1] * ex + q[:, 1:2] * ey + q[:, 2:] * ez
        f = np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
        v, f = np.concatenate([v[i] for i in f]), np.arange(24).reshape(-1, 4)
        out.append(dict(v=v, t=tris(f), rgb=np.tile(np.array(col, float), (24, 1)), name=name))
    if kind == 'chisel':  # a mallet in the right hand, an iron chisel in the left
        out += plain_tool('mallet', end, zb)
        g = grip('L')
        stick(g + [-.03, 0, .10], g + [.05, -.02, -.12], .009, .008, IRON)
    elif kind in ('basket', 'loaves'):
        c = (end.at('finger3-2.L') + end.at('finger3-2.R')) / 2 + [.02, 0, .0]
        v, t = P0.shell([(.001, -.10), (.150, -.10), (.185, .0), (.200, .085), (.192, .09), (.176, .0), (.145, -.085), (.001, -.085)], 72, lambda a: .003 * np.sin(a * 36))
        weave = .80 + .20 * np.sign(np.sin(np.arctan2(v[:, 1], v[:, 0]) * 18) * np.sin(v[:, 2] * 300))
        out.append(dict(v=v * [.86, 1.1, 1] + c, t=tris(t), rgb=np.array((172, 132, 82), float) * weave[:, None], name='carried'))
        r = np.random.default_rng(5)
        for i in range(11 if kind == 'loaves' else 22):
            a, q = i * 2.4, .036 * np.sqrt(i) * (1 if kind == 'loaves' else .8)
            s = .062 if kind == 'loaves' else .045
            v, t = P0.shell([(.001, -.6), (.8, -.45), (1., 0), (.75, .45), (.001, .62)], 14)
            v = v * s * (.85 + .3 * r.random()) * [1.15, .95, .8] + c + [np.cos(a) * q * .8, np.sin(a) * q, .055 + .02 * r.random()]
            out.append(dict(v=v, t=tris(t), rgb=np.tile(np.array((186, 132, 74) if kind == 'loaves' else STONE, float) * (.85 + .2 * r.random()), (len(v), 1)), name='carried'))
    elif kind == 'book':
        c = (end.at('finger3-2.L') + end.at('finger3-2.R')) / 2 + [.01, 0, .045]
        for s in (-1, 1):
            up, out_ = np.array([.62, 0, .78]), np.array([-.10, s * 1., .08])
            ey, ez = out_ / np.linalg.norm(out_), up
            ex = np.cross(ey, ez) * s
            block(c + ey * .075 + ex * .0, ex * .004, ey * .078, ez * .112, (112, 58, 40))
            block(c + ey * .073 - ex * -.012, ex * .009, ey * .071, ez * .104, (236, 226, 200))
            for j in range(9):
                block(c + ey * .073 + ex * .0215 + ez * (.082 - j * .020), ex * .0004, ey * .052, ez * .0032, (150, 60, 46) if j % 3 == 0 else (88, 74, 64))
    elif kind == 'staff':
        g = grip('R')
        knots = np.linspace(.02, 1.38, 9)  # a cut hazel stick: not quite straight, with a knob on top
        bend = lambda z: np.array([g[0] + .007 * np.sin(z * 5.1), g[1] + .006 * np.sin(z * 3.7 + 1), z]) - [.007 * np.sin(g[2] * 5.1), .006 * np.sin(g[2] * 3.7 + 1), 0]
        for i in range(8):
            stick(bend(knots[i]), bend(knots[i + 1] + .004), .0125 + .0006 * i, .0131 + .0006 * i, np.array(WOOD) * (.62 + .05 * (i % 3)))
        v, t = P0.shell([(.001, -.022), (.018, -.014), (.023, .0), (.017, .016), (.001, .022)], 14)
        out.append(dict(v=v + bend(1.392), t=tris(t), rgb=np.full((len(v), 3), np.array(WOOD) * .6, float), name='tool'))
    elif kind == 'rope':
        a, b = grip('L'), grip('R')
        d = (a - b) / np.linalg.norm(a - b)
        stick(b - d * .35, a + d * .55, .012, .012, (186, 158, 108))
    else:
        return plain_tool(kind, end, zb)
    return out




class Laid(np.ndarray):
    """Flat places of cloth by point, which also know the place of every corner of every face (`apart`), as P0.thick asks for them."""
    def __new__(cls, flat, apart):
        o = np.asarray(flat).view(cls)
        o.corners = apart.reshape(-1, 2)
        return o

    def __array_finalize__(self, o):
        self.corners = None

    def __getitem__(self, i):
        if self.corners is not None and isinstance(i, np.ndarray) and i.dtype.kind == 'i' and len(i) == len(self.corners):
            return self.corners.copy()
        return np.asarray(self)[i]


def cotte(b0, p0, zb, z0, who, d=.0145):
    """A cotte as it was sewn: body, sleeves and skirt in one, wider than the wearer, in the first pose with the arms out. A loose shape is laid round
    the body, turned into even squares, and opened at neck, wrists and hem. Returns points, faces, points held by the girdle, flat places, and which points belong to a sleeve."""
    ease, wide, deep, folds = who.get('ease', .030), who.get('wide', .040), who.get('fold', .020), who['folds']
    body = p0[np.unique(b0.faces[(b0.faces < A.INNER).all(1)])]
    K, J = b0.at('neck01')[2], b0.at
    sh = {s: J('upperarm01.' + s) for s in 'LR'}
    P0.wipe()
    made = []

    def solid(v, f):
        made.append(P0.thing('part', v, f))

    def blown(q, by, lift=0.):
        """The hull of some points of the body, let out by so many metres."""
        c = q.mean(0)
        v, f = P0.hull(q)
        n = P0.normals(v, f)
        n *= np.sign(((v - c) * n).sum(1))[:, None]
        solid(v + n * by + [0, 0, lift], f)
    trunk = body[(np.abs(body[:, 1]) < abs(sh['L'][1]) * .98) & (body[:, 2] > zb + .05) & (body[:, 2] < K * 1.0)]
    for lo, hi in ((zb + .05, K * .80), (K * .76, K * .93), (K * .88, K * 1.0)):  # in three pieces, so that the chest does not stretch the waist
        blown(trunk[(trunk[:, 2] >= lo) & (trunk[:, 2] <= hi)], ease * (.45 if hi > K * .95 else 1.))
    arms = {}
    for s in 'LR':
        a, e, w = sh[s], J('lowerarm01.' + s), J('wrist.' + s)
        u = np.array([0, 1. if s == 'L' else -1., 0])
        axis = [a - u * .03, a * .35 + e * .65, e, e * .35 + w * .65, w + (w - e) / np.linalg.norm(w - e) * .06]
        rad = np.interp([0, .33, .55, .8, 1], [0, .33, 1], [.098 + ease * .4, .072 + ease * .5, wide])
        ring, n = [], 26
        for i, (c, r) in enumerate(zip(axis, rad)):
            t = axis[min(i + 1, 4)] - axis[max(i - 1, 0)]
            t /= np.linalg.norm(t)
            x = np.cross(t, [0, 0, 1.])
            x /= np.linalg.norm(x)
            z = np.cross(x, t)
            q = np.linspace(0, 2 * np.pi, n, endpoint=False)
            drop = who.get('bell', 0.) * np.clip((i - 2) / 2., 0, 1)  # a wide sleeve hangs down below the wrist
            ring.append(c + np.outer(np.cos(q), x) * r + np.outer(np.sin(q), z) * (r + drop / 2) - np.outer(np.ones(n), z) * drop / 2)
        v = np.concatenate(ring + [[axis[0]], [axis[-1]]])
        i = np.arange(n * 4)
        j = i // n * n + (i + 1) % n
        f = [tuple(q) for q in np.stack([i, j, j + n, i + n], 1)] + [(k, 5 * n, (k + 1) % n) for k in range(n)] + [(4 * n + k, 4 * n + (k + 1) % n, 5 * n + 1) for k in range(n)]
        solid(v, f)
        arms[s] = (a, e, w)
    q = body[(np.abs(body[:, 1]) < .24) & (np.abs(body[:, 2] - zb) < .03)]  # the skirt, laid in folds from the start
    hip = body[(np.abs(body[:, 1]) < .26) & (body[:, 2] < zb) & (body[:, 2] > zb - .24)]
    mid = (q[:, 0].max() + q[:, 0].min()) / 2
    tied = who.get('belt') is not None
    top = np.array([np.ptp(q[:, 0]) / 2, np.ptp(q[:, 1]) / 2]) + (.012 if tied else ease * .9)
    hips = np.array([np.abs(hip[:, 0] - mid).max(), np.abs(hip[:, 1]).max()]) + ease * .9
    n, m = 240, 40
    a, rng = np.linspace(-np.pi, np.pi, n, endpoint=False), np.random.default_rng(who['seed'])
    wave = np.sin(folds * a + .7 * np.sin(2 * a + 1) + .5 * np.sin(3 * a + rng.uniform(0, 6))) * (.75 + .25 * np.sin(4 * a + 2))
    rows = []
    for t in np.linspace(0, 1, m) ** 1.25:
        z = zb + .16 - (zb + .16 - z0 + .02) * t
        r = np.maximum(top + (hips - top) * min(1, max(0, zb - z) / .20), top + (np.array(who['foot']) + ease - top) * np.clip((zb - z) / (zb - z0), 0, 1) ** .85)
        if tied and z > zb:  # above the girdle there is more cloth than body: it falls over
            r = top + who.get('blouse', .050) * np.sin(np.pi * min(1, (z - zb) / .16) ** .7)
        k = deep * step(zb + .01, zb - .30, z) * (.8 + .5 * t)
        rows.append(np.stack([mid + np.cos(a) * (r[0] + k * wave), np.sin(a) * (r[1] + k * wave), np.full(n, z)], 1))
    v = np.concatenate(rows + [[[mid, 0, zb + .16]], [[mid, 0, z0 - .02]]])
    i = np.arange(n * (m - 1))
    j = i // n * n + (i + 1) % n
    solid(v, [tuple(q) for q in np.stack([i, i + n, j + n, j], 1)] + [(k, (k + 1) % n, n * m) for k in range(n)] + [(n * (m - 1) + (k + 1) % n, n * (m - 1) + k, n * m + 1) for k in range(n)])
    import bpy
    bpy.ops.object.select_all(action='DESELECT')
    for o in made:
        o.select_set(True)
    o = bpy.context.view_layer.objects.active = made[0]
    bpy.ops.object.join()
    g = o.modifiers.new('g', 'REMESH')
    g.mode, g.voxel_size = 'VOXEL', d
    g = o.modifiers.new('y', 'SMOOTH')
    g.factor, g.iterations = .5, 6
    m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    v = np.empty(len(m.vertices) * 3)
    m.vertices.foreach_get('co', v)
    v, f = v.reshape(-1, 3), np.array([tuple(p.vertices) for p in m.polygons if len(p.vertices) == 4])
    c = v[f].mean(1)
    # openings
    neck = np.hypot((c[:, 0] - J('neck01')[0] - .012) / who.get('neck', .086), c[:, 1] / .080)
    cut = (c[:, 2] < z0) | ((neck < 1) & (c[:, 2] > K * .90))
    along = np.zeros(len(v))
    on = np.zeros(len(v), int)
    for s, (a, e, w) in arms.items():
        t = (w - e) / np.linalg.norm(w - e)
        cut |= ((c - w) @ t > who.get('cuff', .022)) & (np.sign(c[:, 1]) == np.sign(w[1])) & (np.abs(c[:, 1]) > .30)
        ya, L = abs(a[1]), np.linalg.norm(w - a)
        far = (np.abs(v[:, 1]) > ya + .05) & (np.sign(v[:, 1]) == np.sign(w[1])) & (v[:, 2] > zb + .1)
        t = (w - a) / L
        along[far] = ((v - a) @ t)[far]
        on[far] = 1 if s == 'L' else 2
    f = f[~cut]
    tag = np.arange(len(v))  # one piece only
    while True:
        low = tag[f].min(1)
        new = tag.copy()
        for k in range(4):
            np.minimum.at(new, f[:, k], low)
        new = new[new]
        if (new == tag).all():
            break
        tag = new
    f = f[tag[f[:, 0]] == np.bincount(tag[f[:, 0]]).argmax()]
    use, f = np.unique(f, return_inverse=True)
    v, f, along, on = v[use], f.reshape(-1, 4), along[use], on[use]
    e = np.concatenate([f[:, [i, (i + 1) % 4]] for i in range(4)])  # the cut edges are drawn smooth
    u, c = np.unique(np.sort(e, 1), axis=0, return_counts=True)
    rim = u[c == 1]
    rim = np.concatenate([rim, rim[:, ::-1]])
    many = np.maximum(np.bincount(rim[:, 0], minlength=len(v)), 1)[:, None]
    edge = np.bincount(rim[:, 0], minlength=len(v)) > 0
    for _ in range(12):
        near = np.stack([np.bincount(rim[:, 0], v[rim[:, 1], i], len(v)) for i in range(3)], 1) / many
        v[edge] += (near[edge] - v[edge]) * .5
    ang = np.arctan2(v[:, 1], v[:, 0] - mid)
    flat = np.stack([ang * .42, K + .1 - v[:, 2]], 1)
    apart = flat[f]  # corner by corner: a face belongs to the body or to one sleeve, never to both, and each sleeve has its own place
    for i, s in ((1, 'L'), (2, 'R')):
        k = on == i
        a, e, w = arms[s]
        far = (v - a) @ (w - a) / np.linalg.norm(w - a)
        o_ = v - (a + np.outer(far, (w - a) / np.linalg.norm(w - a)))
        own = np.stack([np.arctan2(o_[:, 2], o_[:, 0]) * .09 + 4 * i, far + .15], 1)
        flat[k] = own[k]
        q = own[f]
        q[..., 0] += np.where((np.ptp(q[..., 0], axis=1) > .09 * np.pi)[:, None] & (q[..., 0] < 4 * i), .09 * 2 * np.pi, 0)
        mine = k[f].sum(1) >= 2
        apart[mine] = q[mine]
    flat = Laid(flat, apart)
    pins = np.flatnonzero((np.abs(v[:, 2] - zb) < d * .8) & (on == 0) & (np.abs(v[:, 1]) < .30)) if tied else np.arange(0)
    return v, f, pins, flat, on


def spread(pts, mid, n=180):
    """How far a tight band laid round some points stands off the middle, in n directions."""
    from scipy.spatial import ConvexHull
    q = pts[:, :2] - mid
    q = q[ConvexHull(q).vertices]
    a = np.linspace(-np.pi, np.pi, n, endpoint=False)
    d = np.stack([np.cos(a), np.sin(a)], 1)
    p, e = q, np.roll(q, -1, 0) - q
    den = d[:, None, 0] * e[None, :, 1] - d[:, None, 1] * e[None, :, 0]
    with np.errstate(divide='ignore', invalid='ignore'):
        far = (p[None, :, 0] * e[None, :, 1] - p[None, :, 1] * e[None, :, 0]) / den
        on = (p[None, :, 0] * d[:, None, 1] - p[None, :, 1] * d[:, None, 0]) / den
    far = np.where((np.abs(den) > 1e-12) & (on >= -1e-6) & (on <= 1 + 1e-6) & (far > 0), far, 0)
    return far.max(1)


def ringed(r, by=3.):
    """Even out a row of distances that runs round in a circle."""
    g = np.exp(-.5 * (np.arange(-12, 13) / by) ** 2)
    return np.convolve(np.pad(r, 12, 'wrap'), g / g.sum(), 'valid')


def pleats(a, z, folds, seed):
    """Cloth that hangs: round outside, narrow inside, no two folds alike. a: direction, z: way down in metres. About -1 to 1."""
    rng = np.random.default_rng(seed)
    q = rng.uniform(0, 6.3, 6)
    w = folds * a + .9 * np.sin(2 * a + q[0]) + .6 * np.sin(3 * a + q[1]) + .5 * np.sin(5 * a + q[2]) + .35 * np.sin(2.1 * z + 2 * a + q[3])
    high = .68 + .32 * np.sin(4 * a + q[4]) * np.sin(3 * a + q[5])
    return (1.9 * np.sqrt(np.sin(w / 2) ** 2 + .015) - 1.1) * high


def hang(v0, out, on, P, first, zb, z0, who):
    """The skirt as it hangs: from the girdle (or the hips) it falls straight, off the widest place above it, in long folds down to the hem."""
    tied = who.get('belt') is not None
    k = step(zb - .004, zb - .07, v0[:, 2]) if tied else step(zb + .10, zb - .16, v0[:, 2])
    k = k * (on == 0)
    ring = out[(on == 0) & (np.abs(out[:, 2] - zb) < .03)]
    mid = np.array([(ring[:, 0].max() + ring[:, 0].min()) / 2, (ring[:, 1].max() + ring[:, 1].min()) / 2])
    legs = P[(np.abs(first[:, 1]) < .27) & (P[:, 2] < zb)]  # with the arms held out, whatever is near the middle is a leg
    legs = legs[np.hypot(legs[:, 0] - mid[0], legs[:, 1] - mid[1]) < .34]
    if not tied:
        ring = out[(on == 0) & (np.abs(out[:, 2] - zb - .02) < .06)]
    n, rows, far = 180, np.linspace(zb, z0 - .05, 60), []
    r = spread(ring, mid)
    ease = who.get('ease', .030) * .6
    for z in rows:
        near = legs[np.abs(legs[:, 2] - z) < .03]
        if len(near) > 3:
            r = np.maximum(r, spread(near, mid) + ease)
        far.append(ringed(r))
        r = np.maximum(ringed(r, 1.5) - .0002, 0)
    far = np.array(far)
    foot = np.array(who['foot'])
    a = np.arctan2(v0[:, 1], v0[:, 0] - mid[0])
    from scipy.ndimage import map_coordinates
    z = np.clip(v0[:, 2], z0 - .05, zb)
    R = map_coordinates(np.concatenate([far, far[:, :1]], 1), [(zb - z) / (zb - z0 + .05) * 59, (a + np.pi) / (2 * np.pi) * n], order=1)
    down = np.clip((zb - v0[:, 2]) / (zb - z0), 0, 1.05)
    oval = 1 / np.sqrt((np.cos(a) / foot[0]) ** 2 + (np.sin(a) / foot[1]) ** 2)
    R = np.maximum(R, R * (1 - down) + down * oval) + who.get('flare', .024) * down
    deep = who.get('fold', .046)
    w = pleats(a, zb - v0[:, 2], who['folds'], who['seed'])
    R = R + deep * (.16 + .84 * down ** .7) * w + .006 * np.sin(who['folds'] * 3 * a + 2 * np.sin(4 * a)) * np.exp(-((down - .06) / .10) ** 2) * tied
    new = np.stack([mid[0] + np.cos(a) * R, mid[1] + np.sin(a) * R, v0[:, 2] + .010 * np.sin(2 * a + who['seed']) * down], 1)
    return out + (new - out) * k[:, None]


LAID = {}


def mantle(P, out, on, K, zb, who):
    """A cloak pinned at the neck: at each height it hangs off whatever stands out furthest above it, and falls in folds. Points, faces, flat places."""
    W = np.concatenate([out, P[P[:, 2] < K * 1.02]])
    c = np.array([P[np.abs(P[:, 2] - K) < .03][:, 0].mean() - .01, 0.])
    W = W[W[:, 0] < c[0] + .17]
    n, neck, low = 180, who.get('collar', .092), K * who.get('mantle', .24)
    zs, r, far = np.concatenate([np.linspace(K + .006, K - .20, 42), np.linspace(K - .21, low, 60)]), np.full(180, neck), []
    for z in zs:
        near = W[(W[:, 2] > z - .02) & (W[:, 2] < z + .03)]
        if len(near) > 3 and z < K - .01:
            r = np.maximum(r, spread(near, c) + .022)
        far.append(r)
    far = np.array(far)
    from scipy.ndimage import gaussian_filter, map_coordinates
    far = gaussian_filter(np.concatenate([far[:1]] * 6 + [far] + [far[-1:]] * 6), (1.6, 4), mode=('nearest', 'wrap'))[6:-6]
    LAID.update(c=c, zs=zs, far=far)
    N, d = 150, .0165
    line = np.concatenate([[0], np.cumsum(np.hypot(np.diff(zs), np.diff(far.mean(1))))])
    s = np.arange(0, line[-1], d)
    M, U = len(s), np.linspace(-1, 1, N)
    row = np.interp(s, line, np.arange(len(zs)))
    drop = np.interp(s, line, zs)
    gap = np.interp(s, [0, .10, .45, 1.2], [.30, .42, .80, .95])  # pinned under the chin, open below
    a = np.pi + U[None] * (np.pi - gap[:, None])
    R = map_coordinates(np.concatenate([far, far[:, :1]], 1), [np.tile(row[:, None], (1, N)), ((a + np.pi) % (2 * np.pi)) / (2 * np.pi) * n], order=1)
    down = np.clip((s - .16) / (s[-1] - .16), 0, 1)[:, None]
    w = pleats(a, s[:, None], who.get('mfolds', 9), who['seed'] + 5)
    R = R + .012 + (.004 + .056 * down ** .7) * w + .030 * down
    v = np.stack([c[0] + np.cos(a) * R, c[1] + np.sin(a) * R, np.tile(drop[:, None], (1, N))], 2).reshape(-1, 3)
    i = (np.arange(M - 1)[:, None] * N + np.arange(N - 1)).ravel()
    return v, np.stack([i, i + 1, i + N + 1, i + N], 1), np.stack([np.tile(U * 1.0, (M, 1)), np.tile(s[:, None], (1, N))], 2).reshape(-1, 2)


def dressed(name, who, B, P, cloth, img, trim, K, zb):
    """The cotte, let fall in the cloth solver while the arms come down into their pose; hose, shoes and cloak as at L'Anse aux Meadows."""
    body = B.faces
    if who.get('low'):
        zb -= who['low']
    z0 = K * who['hem']
    steps = [pose(B, who, i / 8) for i in range(9)]
    pts = [s.posed() for s in steps]
    v, f, pins, flat, on = cotte(steps[0], pts[0], zb, z0, who)
    out = cloth('cotte', pts, body, v, f, pins=pins if len(pins) else None, frames=115, move=50, wait=10, bend=who.get('bend', .16), mass=.5, stiff=12, friction=6, gap=.005)
    out = hang(v, out, on, P, pts[0], zb, z0, who)
    parts = plain_dressed(name, dict(who, belt=who.get('belt') or (0, 0, 0), cloak=None), B, P, lambda key, *a, **kw: a[2], img, trim, K, zb)
    parts = [p for p in parts if p.get('name') not in ('tunic', 'skirt', 'girdle')]
    far, cuff = flat[on == 0, 1].max(), flat[on > 0, 1].max()
    edge = who.get('edge', .022)
    parts.append(dict(kind='cloth', surf=P0.thick(out, f, flat), sheet=P0.thick(out, f, flat, 0), img=img, name='tunic', trim=trim, hem=lambda q: np.where(q[..., 0] > 2.5, step(cuff - edge * 1.5 - .004, cuff - edge * 1.5, q[..., 1]), step(far - edge - .004, far - edge, q[..., 1]))))
    if who.get('belt') is not None:
        bv, bt, bs = A.D.girdle(out[on == 0], zb, .024, proud=.004)
        parts.append(dict(v=bv, t=bt, rgb=np.array(who['belt'], float) * np.array(bs)[:, None], name='girdle'))
    if who.get('cloak'):
        cv, cf, flat2 = mantle(P, out, on, K, zb, who)
        LAID['low'] = cv[:, 2].min()
        far2, (c1, c2) = flat2[:, 1].max(), who['cloak']
        parts.append(dict(kind='cloth', surf=P0.thick(cv, cf, flat2, .005), sheet=P0.thick(cv, cf, flat2, 0), img=P0.pattern('plain', c1, c1, c1), name='overcoat', hem=lambda q: np.maximum(step(far2 - .032, far2 - .028, q[..., 1]), step(.965, .970, np.abs(q[..., 0]))), trim=np.array(c2, float)))
    return parts


plain_dressed, L.dressed = L.dressed, dressed
P0.LOW.update(tunic=6200)

A.H.locks, A.head, L.tool = locks, head, tool
SKIN = L.SKIN
YM, MM, OM = (SKIN.format(a, 'male') for a in ('young', 'middleage', 'old'))
YW, MW = (SKIN.format(a, 'female') for a in ('young', 'middleage'))
plain, face, BASE, FIST, WOMAN = L.plain, L.face, L.BASE, L.FIST, L.WOMAN
BLACK, RUSSET, BLUE, GREEN, MADDER, GREYW, OCHRE, UNDYED, WHITE = (46, 42, 46), (132, 78, 54), (58, 74, 104), (88, 108, 72), (156, 54, 44), (128, 124, 118), (184, 146, 84), (178, 162, 132), (232, 226, 212)
MAN = dict(BASE, sex='male', wraps=False, hem=.31, foot=(.170, .200), flare=.006, fold=.032, legs=(92, 84, 74), shoe=(70, 50, 38))
LADY = dict(WOMAN, knot=.25, comb=dict(wave=.02))
VEIL, COIF = (('veil', LINEN),), (('coif', LINEN),)
CHIP = {'L': ((.10, .07, -.25), (.33, .05, .96)), 'R': ((.04, -.12, -.24), (.27, -.13, 1.10))}
BOOK = {'L': ((.06, .10, -.26), (.30, .06, 1.12)), 'R': ((.06, -.10, -.26), (.30, -.06, 1.12))}
PULL = {'L': ((.12, .06, -.22), (.42, .02, 1.10)), 'R': ((.02, -.10, -.27), (.20, -.10, 1.02))}
BALD = dict(long=.022, curl=.3, trim=.03, nape=-.060, tonsure=True)
PEOPLE = {
    'mason': dict(MAN, age=.42, build=(.6, .05), skin=MM, tall=1.71, cloth=plain(*UNDYED), trim=(120, 100, 78), carry='chisel', arms=CHIP, palm=FIST, grip={'L': .9, 'R': .92}, nod=.26, step=.05, seed=2, beard=.35, cover=COIF, hem=.31, face=face(nose__hump_incr=.4, head__square=.4)),
    'apprentice': dict(MAN, age=.02, build=(.1, -.45), skin=YM, tall=1.63, cloth=plain(*GREEN), trim=(150, 130, 90), carry='mallet', arms={'L': A.DOWN['L'], 'R': ((-.02, -.10, -.27), (.20, -.24, .92))}, palm={'L': (1, 0, .1), 'R': (0, 1, .2)}, grip={'L': .3, 'R': .92}, seed=11, hair=L.RED, hem=.31, locks=dict(L.LOCKS, long=.05), face=face(head__oval=.5)),
    'carrier': dict(MAN, age=.30, build=(.75, -.2), skin=YM, tall=1.69, cloth=plain(*RUSSET), trim=(96, 58, 42), carry='basket', arms=A.HOLD, palm=A.CUP, grip={'L': .4, 'R': .4}, step=.07, seed=6, beard=.3, cover=COIF, hem=.33, tan=(.93, .80, .72), face=face(nose__scale_vert_incr=.3, chin__prominent_incr=.3)),
    'mortarman': dict(MAN, age=.60, build=(.4, -.1), skin=MM, tall=1.67, cloth=plain(*GREYW), trim=(100, 96, 90), carry='pail', arms={'L': A.DOWN['L'], 'R': ((-.02, -.09, -.28), (.06, -.27, .87))}, palm={'L': (1, 0, .1), 'R': (0, 1, 0)}, grip={'L': .3, 'R': .92}, step=.05, seed=13, cover=(('coif', LINEN), ('hat', LINEN)), hem=.31, face=face(nose__volume_incr=.4)),
    'warden': dict(MAN, age=.62, build=(.1, .2), skin=MM, tall=1.75, cloth=plain(*BLUE), trim=(196, 170, 116), hem=.16, foot=(.25, .28), flare=.018, fold=.042, folds=12, carry='staff', arms={'L': A.TALK['L'], 'R': ((.04, -.12, -.26), (.27, -.22, 1.10))}, palm={'L': (1, 0, .1), 'R': (0, 1, 0)}, grip={'L': .3, 'R': .92}, seed=9, beard=.9, hair=L.GREY, cover=COIF, face=face(head__rectangular=.4)),
    'puller': dict(MAN, age=.35, build=(.65, .0), skin=MM, tall=1.72, cloth=plain(108, 92, 74), trim=(78, 64, 52), carry='rope', arms=PULL, palm=FIST, grip={'L': .9, 'R': .9}, step=.09, seed=17, beard=.6, hem=.33, tan=(.92, .78, .70), locks=L.LOCKS, face=face(head__square=.5, nose__width3_incr=.3)),
    'canon': dict(MAN, age=.66, build=(.0, .45), skin=MM, tall=1.70, cloth=plain(*WHITE), trim=WHITE, belt=None, ease=.045, wide=.075, bell=.16, cuff=-.03, edge=0, flare=.022, fold=.046, hem=.07, foot=(.27, .29), folds=14, arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, seed=4, hair=L.GREY, locks=BALD, cloak=(BLACK, BLACK), face=face(cheek__volume_incr=.5, head__round=.4)),
    'singer': dict(MAN, age=.28, build=(-.1, -.2), skin=YM, tall=1.73, cloth=plain(*WHITE), trim=WHITE, belt=None, ease=.045, wide=.075, bell=.16, cuff=-.03, edge=0, flare=.022, fold=.046, hem=.07, foot=(.27, .29), folds=14, carry='book', arms=BOOK, palm=A.CUP, grip={'L': .4, 'R': .4}, seed=8, hair=L.BROWN, locks=BALD, nod=.08, face=face(head__oval=.5, nose__hump_incr=.4)),
    'choirboy': dict(MAN, age=.0, build=(-.3, -.5), skin=YM, tall=1.42, cloth=plain(*WHITE), trim=MADDER, belt=None, ease=.045, wide=.075, bell=.16, cuff=-.03, edge=0, flare=.02, fold=.044, hem=.08, foot=(.24, .26), folds=12, arms=A.HOLD, palm=A.CUP, grip={'L': .3, 'R': .3}, carry='bowl', seed=14, hair=L.FAIR, locks=dict(BALD, tonsure=False), face=face(head__round=.5, nose__scale_vert_decr=.3)),
    'student': dict(MAN, age=.12, build=(-.1, -.3), skin=YM, tall=1.70, cloth=plain(72, 62, 60), trim=(60, 52, 50), hem=.12, foot=(.25, .27), flare=.018, fold=.042, folds=11, carry='book', arms=BOOK, palm=A.CUP, grip={'L': .4, 'R': .4}, nod=.18, seed=21, hair=L.DARK, locks=BALD, face=face(head__oval=.4, nose__scale_vert_incr=.3)),
    'bookseller': dict(MAN, age=.58, build=(-.1, .4), skin=MM, tall=1.66, cloth=plain(*MADDER), trim=(92, 40, 36), hem=.14, foot=(.25, .28), flare=.018, fold=.042, folds=12, arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, turn=.12, seed=23, beard=.8, cover=COIF, face=face(nose__hump_incr=.6)),
    'baker': dict(LADY, age=.40, build=(.2, .35), skin=MW, tall=1.59, cloth=plain(*OCHRE), trim=(140, 100, 60), carry='loaves', arms=A.HOLD, palm=A.CUP, grip={'L': .4, 'R': .4}, seed=7, cover=VEIL, step=.04, face=face(head__round=.4, cheek__volume_incr=.4)),
    'eggwife': dict(LADY, age=.68, build=(.0, .5), skin=MW, tall=1.55, cloth=plain(*GREEN), trim=(70, 82, 58), arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, turn=-.12, seed=27, cover=VEIL, face=face(head__age_incr=.4, nose__volume_incr=.3)),
    'townswoman': dict(LADY, age=.25, build=(-.1, -.05), skin=YW, tall=1.63, cloth=plain(*BLUE), trim=(200, 164, 96), arms=A.DOWN, seed=29, cover=VEIL, cloak=(MADDER, (206, 176, 120)), collar=.125, step=.05, face=face(head__oval=.5, eyes__scale_incr=.2)),
    'sister': dict(LADY, age=.50, build=(.0, .1), skin=MW, tall=1.60, cloth=plain(*BLACK), trim=BLACK, carry='bowl', arms=A.HOLD, palm=A.CUP, seed=31, cover=(('veil', WHITE),), face=face(head__oval=.2)),
    'oldman': dict(MAN, age=.95, build=(-.2, -.35), skin=OM, tall=1.64, cloth=plain(118, 104, 88), trim=(96, 84, 72), hem=.18, foot=(.24, .26), flare=.018, fold=.042, carry='staff', arms={'L': A.DOWN['L'], 'R': ((.04, -.12, -.26), (.27, -.22, 1.06))}, palm={'L': (1, 0, .1), 'R': (0, 1, 0)}, grip={'L': .3, 'R': .92}, nod=.12, seed=33, hair=L.GREY, beard=1.6, locks=L.LOCKS, face=face(head__age_incr=.6, cheek__volume_decr=.5)),
}
A.PEOPLE = P0.PEOPLE = L.PEOPLE = PEOPLE
pose, head_of, make_body = A.pose, A.head_of, A.make_body


def built(name, who):
    """The whole person; a veil worn with a cloak falls over it, not through it."""
    LAID.clear()
    parts = plain_build(name, who)
    if LAID:
        low = LAID['low'] - min(p['surf'][0][:, 2].min() for p in parts if p.get('name') == 'overcoat')
        c, zs, far = LAID['c'], LAID['zs'] - low, LAID['far']
        for p in parts:
            if p.get('name') == 'cap':
                v = p['v'].copy()
                d = v[:, :2] - c
                q = np.maximum(np.hypot(*d.T), 1e-6)
                k = ((np.arctan2(d[:, 1], d[:, 0]) + np.pi) / (2 * np.pi) * 180).astype(int) % 180
                R = far[np.clip(np.searchsorted(-zs, -v[:, 2]), 0, len(zs) - 1), k] + .020 + .003 * (np.arange(len(v)) < 23400)
                on = (v[:, 2] < zs[0]) & (q > .085) & (np.abs(np.arctan2(d[:, 1], d[:, 0])) > .45)
                v[on, :2] = c + d[on] * (1 + (np.maximum(1, R[on] / q[on]) - 1) * step(zs[0], zs[0] - .035, v[on, 2]))[:, None]
                p['v'] = v
    return parts


P0.build, P0.pose = built, pose



def snug(name):
    """A coif sits close to the skull: draws the cap of a finished figure in by about a centimetre. Runs once for each figure, before `pack`."""
    file, mark = (os.path.join(P0.WORK, name + e) for e in ('.npz', '.snug'))
    if os.path.exists(mark) or not any(c[0] == 'coif' for c in PEOPLE[name].get('cover', ())):
        return
    d = {k: v for k, v in np.load(file).items()}
    v = d[name + '|v']
    top = v[v[:, 2] > v[:, 2].max() - .004].mean(0)  # the crown of the cap; its middle lies 128 mm lower
    mid, size = top - [0, 0, .126], np.array([.1165, .095, .128])
    for tag in ('', '_far'):
        v = d[name + tag + '|v']
        o = v - mid
        r = np.linalg.norm(o / size, axis=1)
        k = step(-.075, -.02, o[:, 2]) * (r < 1.35)
        new = np.where(r > .82, .82 + (r - .82) * .50, r)
        d[name + tag + '|v'] = mid + o * (1 + k * (new / np.maximum(r, 1e-6) - 1))[:, None]
    np.savez(file, **d)
    open(mark, 'w').close()


if __name__ == '__main__':
    if 'pack' in sys.argv:
        for who in PEOPLE:
            snug(who)
    P0.main([a for a in sys.argv[1:] if a != '--'])
