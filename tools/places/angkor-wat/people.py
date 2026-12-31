"""The people of the Angkor Wat model: bodies from MakeHuman (CC0), cloth cut and draped in Blender. Uses the processor only.

    blender -b --factory-startup -t 5 --python people.py -- [name ... | pack]      # writes people.glb, people-colour.webp, people-form.webp

Zhou Daguan (1296) says that men and women tied their hair in a knot, went barefoot and wore a cloth round the waist.
The short hip cloth with hanging ends is also what many of the carved men on the temple wall wear.
Our choice: the women wear a cloth round the chest and over one shoulder. Zhou does not describe it.
Guesses: body heights, skin, every colour and pattern, ear rings, and what they carry. Faces are nobody's portrait.
Posing and the hip cloth were first written for the Teotihuacan model.
PEOPLE_WORK: folder for unfinished work. HUMAN_PACK: a copy of the body data, if it is already on this computer.
"""
import os
import sys

import numpy as np
from scipy.spatial import ConvexHull, cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
for p in ('..', os.path.join('..', 'persepolis')):
    sys.path.insert(0, os.path.join(HERE, p))
import body  # noqa: E402
if os.environ.get('HUMAN_PACK'):
    body.STORE = os.environ['HUMAN_PACK']
import hair as H  # noqa: E402
import people as P0  # noqa: E402  the shared cutting, draping and picture tools, written for Persepolis
from body import Body, face_image, frame, turn  # noqa: E402
from drape import fall  # noqa: E402
from people import curl, normals, refine, rod, shell, skirt, smooth_noise, step, thick, tris  # noqa: E402

T = P0  # where look.py finds the tools
P0.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'angkor-wat')
WORK = P0.WORK
P0.LOW.update(body=3400, hip=800, chest=760, sash=900, belt=420, skirt=1900, head=2600, hands=1300, knot=520, end=200)
P0.FINE.update(body=1.0, head=2.4, knot=1.6)
INNER = 13380  # points of the body itself; the rest are helpers


def make_body(who):
    b = Body({**frame(who['sex'], who['age'], {'asian': 1}, *who['build'], proportions=.3), **both(who.get('face', {}))})
    b.v *= who['tall'] / b.v[np.unique(b.faces), 2].max()
    b.head = np.array([b.v[b.meta['joints'][k['head']]].mean(0) for k in b.meta['bones']])
    return b


def both(face):
    """'cheek/bones-incr' stands for the left and the right cheek."""
    out = {}
    for k, v in face.items():
        a, n = k.split('/')
        out.update({f'{a}/{s}-{ {"eyes": "eye", "cheek": "cheek", "ears": "ear"}[a]}-{n}': v for s in 'lr'} if a in ('eyes', 'cheek', 'ears') else {k: v})
    return out


def pose(b0, who, t):
    b, k = P0.copy(b0), b0.at('neck01')[2] / 1.46
    if who.get('kneel'):  # sitting back on the heels
        for s, q in (('L', 1), ('R', -1)):
            h = b.at('upperleg01.' + s)
            b.aim('upperleg01.' + s, 'lowerleg01.' + s, h * (1 - t) + (h + np.array([.40, q * .05, -.17]) * t) + np.array([0, 0, -.4]) * (1 - t))
            n = b.at('lowerleg01.' + s)
            b.aim('lowerleg01.' + s, 'foot.' + s, n + np.array([-.42 * t, 0, -.42 * (1 - t) - .03 * t]))
            b.rotate('foot.' + s, turn([0, 1, 0], .75 * t))
        for j in ('spine05', 'spine03', 'spine01'):
            b.rotate(j, turn([0, 1, 0], who.get('lean', .10) * t))
    else:
        for s, q in (('L', 1), ('R', -1)):
            a = b.at('foot.' + s)
            b.aim('upperleg01.' + s, 'foot.' + s, [a[0] * .5 + who.get('step', 0) * q, q * .085, a[2]])
            b.rotate('foot.' + s, turn([0, 0, 1], -.08 * q))
        if who.get('lean'):
            for j in ('spine05', 'spine03', 'spine01'):
                b.rotate(j, turn([0, 1, 0], who['lean'] * t))
    for s, q in (('L', 1), ('R', -1)):
        up, hand = who['arms'][s]
        sh, k1 = b.at('upperarm01.' + s), min(1, t * 1.35)
        b.aim('upperarm01.' + s, 'lowerarm01.' + s, sh + np.array([.02, q * .30, 0]) * (1 - k1) + np.array(up, float) * k1 + np.array([0, q * .12 * np.sin(k1 * np.pi), 0]))
        el = b.at('lowerarm01.' + s)
        b.aim('lowerarm01.' + s, 'wrist.' + s, el + np.array([.02, q * .25, 0]) * (1 - t) + (np.array(hand, float) * [1, 1, k] - el) * t + np.array([.10, q * .05, 0]) * np.sin(t * np.pi))
        if t > 0:
            f = b.at('finger3-1.' + s) - b.at('wrist.' + s)
            f /= np.linalg.norm(f)
            w = b.at('finger2-1.' + s) - b.at('finger5-1.' + s)
            w -= f * (w @ f)
            g = np.array(who['palm'][s], float)
            g -= f * (g @ f)
            a = np.arctan2(np.cross(w, g) @ f, w @ g)
            b.rotate('lowerarm02.' + s, turn(f, a * .5 * t))
            b.rotate('wrist.' + s, turn(f, a * .5 * t))
            curl(b, s, who['grip'][s] * t, who['grip'][s])
    b.rotate('neck02', turn([0, 0, 1], who.get('turn', 0) * t))
    b.rotate('neck03', turn([0, 1, 0], who.get('nod', 0) * t))
    return b


def woven(ground, flower=None, band=None, coarse=76):
    """A tile of 24 x 24 cm: plain cotton, small four-petalled flowers as cut on the skirts of the carved women, or stripes."""
    n = 512
    y, x = np.mgrid[0:n, 0:n]
    c = np.tile(np.array(ground, float), (n, n, 1))
    if band:
        for at, w in ((0, 16), (26, 5)):
            c[(y % 256 >= at) & (y % 256 < at + w)] = band
    if flower:
        for cx, cy in ((0, 0), (64, 64)):
            u, v = (x + cx) % 128 - 64, (y + cy) % 128 - 64
            r, a = np.hypot(u, v), np.arctan2(v, u)
            c[(r < 7 + 17 * np.abs(np.cos(2 * a)) ** .7) & (r > 6)] = flower
    rng = np.random.default_rng(7)
    slub = np.repeat(rng.normal(0, 1, (n, 1)), n, 1) + np.repeat(rng.normal(0, 1, (1, n)), n, 0)
    return np.clip(c * (1 + .06 * np.sin(2 * np.pi * x * coarse / n) * np.sin(2 * np.pi * y * coarse / n) + .026 * slub)[..., None], 0, 255)


def soften(v, t, times):
    """Even out a surface, as cloth does where it spans a hollow."""
    e = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1), axis=0)
    n = np.bincount(e.ravel(), minlength=len(v))[:, None]
    for _ in range(times):
        s = np.stack([np.bincount(e[:, 0], v[e[:, 1], k], len(v)) + np.bincount(e[:, 1], v[e[:, 0], k], len(v)) for k in range(3)], 1)
        v = v * .4 + s / np.maximum(n, 1) * .6
    return v


class Torso:
    """The trunk without its arms and head, in the first pose. Cloth is stretched round it there and then carried into the pose."""

    def __init__(self, B, end):
        n = len(B.v)
        rows = np.repeat(np.arange(n), np.diff(B.off))
        W = np.zeros((n, len(B.names)))
        np.add.at(W, (rows, B.bone), B.val)
        limb = np.array([a.startswith(('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal', 'neck02', 'neck03', 'head', 'lowerleg', 'foot', 'toe')) for a in B.names])
        used = np.unique(B.faces[(B.faces < INNER).all(1)])
        self.at = used[(W[used][:, limb].sum(1) < .35) & (B.v[used, 2] > B.at('neck01')[2] * .5)]
        self.p, self.W, self.world, self.tree = B.v[self.at], W[self.at] / W[self.at].sum(1, keepdims=True), end.world(), cKDTree(B.v[self.at])

    def round(self, pts, c, a, off):
        """How far from c, in the directions a, a cloth lies that is drawn tight round these flat points."""
        q = ConvexHull(pts).equations
        out = q[:, :2] @ np.stack([np.cos(a), np.sin(a)])
        far = -(q[:, 2] + q[:, :2] @ c) + off
        return np.where(out > 1e-6, far[:, None] / np.maximum(out, 1e-6), 9).min(0)

    def carry(self, v):
        d, i = self.tree.query(v, 10)
        w = 1 / (d + .004) ** 2
        w = np.einsum('ij,ijk->ik', w / w.sum(1, keepdims=True), self.W[i])
        R, t = self.world
        return np.einsum('ij,jkl,il->ik', w, R, v) + w @ t


def even(r, k):
    """Smooth a closed row or a stack of closed rows."""
    w = np.exp(-.5 * (np.arange(-3 * k, 3 * k + 1) / k) ** 2)
    n = r.shape[-1]
    return np.apply_along_axis(lambda q: np.convolve(np.tile(q, 3), w / w.sum(), 'same')[n:2 * n], -1, r)


def tube(rows):
    """Triangles of a stack of closed rows, the first one lowest."""
    m, n = rows
    i = np.arange(n * (m - 1))
    e = i // n * n + (i + 1) % n
    return tris(np.stack([i, e, e + n, i + n], 1))


def chest_cloth(T, K, who):
    """A cloth wound three times round the chest, its turns lying one over the other."""
    n, zs = 420, np.linspace(K * .675, K * .905, 110)
    a = np.linspace(-np.pi, np.pi, n, endpoint=False)
    c, r = [], []
    for z in zs:
        q = T.p[np.abs(T.p[:, 2] - z) < .012 * K][:, :2]
        c.append([(q[:, 0].max() + q[:, 0].min()) / 2, 0])
        r.append(T.round(q, np.array(c[-1]), a, .006))
    c = np.array(c)
    c[:, 0] = np.convolve(np.pad(c[:, 0], 8, 'edge'), np.ones(17) / 17, 'valid')
    r = even(np.array(r), 3)
    r = np.apply_along_axis(lambda q: np.convolve(np.pad(q, 4, 'edge'), np.ones(9) / 9, 'valid'), 0, r)
    A, Z = np.meshgrid(a, zs)
    rng = np.random.default_rng(who['seed'])
    p1, p2 = rng.uniform(0, 6, 2)
    turnz = (Z - .012 * np.sin(A + p1) - .006 * np.sin(2 * A + p2) + .010 * A / np.pi) / .052  # the edges of the turns run a little askew
    lap = turnz - np.floor(turnz)
    over = .0030 * (1 - lap) ** .7 * step(0, .05, lap) + .0010 * np.exp(-((lap - .07) / .05) ** 2)
    q = np.stack([np.cos(A) * .15, np.sin(A) * .15, Z], 2).reshape(-1, 3)
    pull = np.sin(Z * 420 + 2.2 * np.sin(A * 1.5 + p1) + 5 * smooth_noise(q, 7, 3).reshape(A.shape)) * (.35 + .65 * step(-.2, .5, smooth_noise(q, 9, 8).reshape(A.shape)))
    r = r + over + .0009 * pull
    r[-1], r[-2] = r[-3] - .012, r[-3] + .0004
    v = np.stack([c[:, :1] + np.cos(A) * r, np.sin(A) * r, Z + .004 * np.sin(A * 2 + p2) * step(K * .85, K * .9, Z)], 2).reshape(-1, 3)
    shade = 1 - .16 * np.exp(-(lap / .05) ** 2) + .035 * pull
    T.p2 = v  # what a cloth over it has to clear
    return T.carry(v), tube(A.shape), np.array(who['wrap'], float) * shade.reshape(-1, 1)


def shoulder_cloth(T, K, who, trim, over):
    """A long cloth laid in pleats over the left shoulder, drawn across the chest and the back to the right hip."""
    n, m, half = 460, 90, who.get('wide', .070)
    a = np.linspace(-np.pi, np.pi, n, endpoint=False)
    lean = np.arctan2(.33 * K / 1.46, .20)
    up, along = np.array([0, np.cos(lean), np.sin(lean)]), np.array([0, -np.sin(lean), np.cos(lean)])
    base = np.array([0, .022, K * .845])
    p = np.concatenate([T.p, T.p2[::3]]) if hasattr(T, 'p2') else T.p
    h, u = (p - base) @ along, (p - base) @ up
    ws = np.linspace(-1, 1, m)
    r = []
    for w in ws:
        k = np.abs(h - w * half) < .014
        r.append(T.round(np.stack([p[k, 0], u[k]], 1), np.zeros(2), a, .005 + over))
    r = np.apply_along_axis(lambda q: np.convolve(np.pad(q, 7, 'edge'), np.ones(15) / 15, 'valid'), 0, even(np.array(r), 4))
    A, S = np.meshgrid(a, ws)
    rng = np.random.default_rng(who['seed'] + 30)
    p1, p2 = rng.uniform(0, 6, 2)
    ph = S * who.get('pleats', 5.5) + .35 * np.sin(A + p1) * (1 - S ** 2) + .16 * np.sin(3 * A + p2)
    fold = ph - np.floor(ph)
    pleat = .0062 * (step(0, .16, fold) * (1 - fold) ** .8) + .0012 * np.sin(ph * 2 * np.pi * 3 + 2 * np.sin(2 * A))
    narrow = 1 - .20 * np.exp(-((A - 1.35) / .5) ** 2) - .10 * np.sin(A * 1.0 + p1) ** 2  # gathered on the shoulder
    r = r + pleat
    r[0], r[-1] = r[1] - .045, r[-2] - .045
    v = base + np.cos(A)[..., None] * r[..., None] * [1, 0, 0] + np.sin(A)[..., None] * r[..., None] * up + (S * half * narrow)[..., None] * along
    v = v.reshape(-1, 3)
    v[:, :2] *= (1 - .16 * step(K * .745, K * .705, v[:, 2]))[:, None]
    edge = (step(.80, .83, np.abs(S)) * step(.97, .95, np.abs(S))).reshape(-1, 1)
    rgb = np.array(who['sash'], float) * (1 - edge) + trim * edge
    rgb = rgb * (1 - .30 * np.exp(-(fold / .10) ** 2) + .05 * np.sin(ph * 19)).reshape(-1, 1)
    t = tube(A.shape)
    t = t[v[t, 2].max(1) > K * .695]
    return T.carry(v), t, rgb


def girdle(T, z, high, out, rgb, seed):
    """A cloth folded narrow and bound round the waist."""
    n, m = 300, 40
    a = np.linspace(-np.pi, np.pi, n, endpoint=False)
    q = T.p[np.abs(T.p[:, 2] - z) < .014][:, :2]
    c = np.array([(q[:, 0].max() + q[:, 0].min()) / 2, 0])
    r = even(T.round(q, c, a, out)[None], 5)
    A, S = np.meshgrid(a, np.linspace(-1, 1, m))
    p = np.random.default_rng(seed).uniform(0, 6)
    ph = S * 1.7 + .28 * np.sin(2 * A + p) + .12 * np.sin(5 * A)
    k = ph - np.floor(ph)
    r = r + .0050 * np.sqrt(np.clip(1 - S ** 2, 0, 1)) + .0030 * np.sqrt(k * (1 - k)) * 2 - .045 * step(.93, 1, np.abs(S))
    v = np.stack([c[0] + np.cos(A) * r, np.sin(A) * r, z + S * high / 2 + .003 * np.sin(A * 2 + p)], 2).reshape(-1, 3)
    return T.carry(v), tube(A.shape), np.array(rgb, float) * (.70 + .34 * np.sqrt(np.sqrt(k * (1 - k)) * 2)).reshape(-1, 1)


def lap_cloth(P, faces, waist, floor, feet):
    """A cloth drawn round folded legs, from the waist to the floor: tight over hips and knees, sunk a little between the thighs."""
    pts = P[np.setdiff1d(np.unique(faces), feet)]
    pts = np.concatenate([pts[pts[:, 2] < waist[:, 2].mean() + .01], waist])
    hull = ConvexHull(pts).equations
    n, m = len(waist), 100
    low = pts[pts[:, 2] < floor + .16]
    back, front = low[:, 0].min(), low[:, 0].max()
    o = np.array([(front + back) / 2 * .6 + waist[:, 0].mean() * .4, 0, floor + .20])
    a = np.arctan2(waist[:, 1] - waist[:, 1].mean(), waist[:, 0] - waist[:, 0].mean())
    foot = np.stack([np.cos(a) * .5, np.sin(a) * .42, np.full(n, -.19)], 1)
    rows = [waist]
    for j in range(1, m + 1):
        t = j / m
        d = (waist - o) * (1 - t) ** 1.3 + foot * t
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        den = d @ hull[:, :3].T
        r = np.where(den > 1e-6, (-(hull[:, 3] + hull[:, :3] @ o) + .014) / np.maximum(den, 1e-6), 9).min(1)
        rows.append(o + d * np.minimum(r, .62)[:, None])
    v = np.array(rows)
    w = np.exp(-.5 * (np.arange(-9, 10) / 3.2) ** 2)
    w /= w.sum()
    for k in range(3):  # cloth turns no sharp corners
        v[..., k] = np.apply_along_axis(lambda q: np.convolve(np.tile(q, 3), w, 'same')[n:2 * n], 1, v[..., k])
        v[1:, :, k] = np.apply_along_axis(lambda q: np.convolve(np.pad(q, 9, 'edge'), w, 'valid'), 0, v[..., k])[1:]
    t = np.linspace(0, 1, m + 1)[:, None]
    x, y = v[..., 0], v[..., 1]
    lap = step(waist[:, 0].max() - .01, waist[:, 0].max() + .10, x) * step(front + .03, front - .12, x)
    v[..., 2] -= .050 * np.exp(-(y / .062) ** 2) * lap  # between the thighs
    out = v - o
    out /= np.linalg.norm(out, axis=2, keepdims=True)
    A = a[None] + .10 * np.sin(t * 5 + 2 * a[None])
    soft = .5 + .5 * np.sin(3 * a[None] + 2 * t + 1)
    fold = (.0060 * np.sin(17 * A + 1.4 * np.sin(2 * A)) + .0032 * np.sin(31 * A + 2 + 3 * t)) * step(0, .22, t) * (.35 + .65 * soft)
    fold = fold + .0045 * np.sin(38 * t + 2.4 * np.cos(a[None])) * step(.05, .2, t) * step(.65, .4, t) * (1 - soft)  # short creases across the hips
    v = v + out * fold[..., None]
    spread = step(.86, 1, t)[..., None] * .022 * (1 + .8 * np.sin(9 * a[None] + 1))[..., None]
    v[..., :2] += out[..., :2] * spread  # the hem lies out on the floor
    v[..., 2] = np.maximum(v[..., 2], floor + .009 + .004 * np.sin(17 * A) ** 2)
    run = np.concatenate([np.zeros((1, n)), np.cumsum(np.linalg.norm(np.diff(v, axis=0), axis=2), 0)])
    flat = np.stack([np.broadcast_to(a[None] * .30, run.shape), run], 2).reshape(-1, 2)
    i = np.arange(n * m)
    e = i // n * n + (i + 1) % n
    return v.reshape(-1, 3), np.stack([i, i + n, e + n, e], 1), flat


def combed_up(q, at, recede=0., tight=1., seed=1):
    """Long hair drawn from all sides to a knot at the crown. Returns height above the skin, cover, shade, as in hair.py."""
    c = (at - H.SKULL) / H.RADII
    c /= np.linalg.norm(c)
    d = (q - H.SKULL) / H.RADII
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    b = np.cross(c, [0, 1, 0])
    b /= np.linalg.norm(b)
    e = np.cross(c, b)
    th, ph = np.arccos(np.clip(d @ c, -1, 1)), np.arctan2(d @ e, d @ b)
    ph = ph + .020 * np.sin(th * 5 + 3 * ph + seed) + .008 * np.sin(th * 11 - 5 * ph)
    lock = .5 + .5 * np.sin(ph * 23 + 1.6 * np.sin(ph * 5 + seed) + .5 * np.sin(th * 4))
    strand = .5 + .22 * np.sin(ph * 71 + 2 * np.sin(th * 6)) + .16 * np.sin(ph * 137 + 1.3 + 3 * np.sin(th * 4)) + .12 * np.sin(ph * 263 + th * 9)
    ragged = q - np.array([0, 0, 1]) * (.0010 * np.sin(ph * 61 + seed) + .0009 * np.sin(ph * 141) + .0006 * np.sin(ph * 263 + 1))[:, None]
    ragged[:, 2] -= .010 * np.exp(-(q[:, 1] / .022) ** 2) * step(-.09, -.11, q[:, 0])  # the hair on the nape ends in a point
    edge = np.mean([H.scalp(ragged, recede, nape=-.052, up=u) for u in (-.003, .001, .005, .009, .014, .020, .027)], 0)  # how deep in the hair
    edge *= 1 - step(-.014, -.030, q[:, 2]) * step(-.100, -.086, q[:, 0])  # the skin round the ear stays bare
    cover = step(0, .55, edge * (1.25 - .5 * strand) + .10 * (strand - .5) * step(0, .1, edge))  # thin at the hairline, then full
    high = edge ** 1.3 * (.0046 / tight + .0016 * lock + .0009 * strand)
    shade = (.62 + .30 * strand + .18 * lock) * (.80 + .20 * edge) * (.82 + .30 * np.exp(-((th - .75) / .30) ** 2))
    return high, np.clip(cover, 0, 1), shade


def coil(at, size, turns, tone, lean, seed):
    """The knot: the hair twisted to a rope and wound upon itself."""
    n, m = 420, 34
    s = np.linspace(0, 1, n)
    w = s * turns * 2 * np.pi + seed
    R = size * (.029 * (1 - s) ** .55 + .002)
    c = np.stack([np.cos(w) * R * 1.04, np.sin(w) * R, size * (.004 + .040 * s ** .8)], 1)
    d = np.gradient(c, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    e1 = np.cross(d, [0, 0, 1.])
    e1 /= np.linalg.norm(e1, axis=1, keepdims=True)
    e2 = np.cross(e1, d)
    g = np.linspace(0, 2 * np.pi, m, endpoint=False)
    S, G = np.meshgrid(s, g, indexing='ij')
    twist = G * 1 + S * turns * 9
    line = .5 + .27 * np.sin(twist * 5 + .8 * np.sin(S * 40)) + .23 * np.sin(twist * 12 + 1)
    r = size * .0155 * (.35 + .65 * step(0, .06, S)) * (1 - .45 * S) * (1 + .06 * np.sin(twist * 2)) + .0009 * line
    v = c[:, None] + e1[:, None] * (np.cos(G) * r)[..., None] + e2[:, None] * (np.sin(G) * r)[..., None]
    v = v.reshape(-1, 3) @ turn([0, 1, 0], lean).T + at
    i = np.arange((n - 1) * m)
    e = i // m * m + (i + 1) % m
    return v, tris(np.stack([i, i + m, e + m, e], 1)), tone * (.52 + .62 * line).reshape(-1, 1)


def head(b, B, P, who):
    """Skin of the head, the hair combed up from the scalp, and the knot it is tied in."""
    f, fuv, v0 = b.faces, b.fuv, B.v
    k, man = who['tall'] / 1.7356, who['sex'] == 'male'
    E = (B.head[B.names.index('eye.L')] + B.head[B.names.index('eye.R')]) / 2
    keep = (v0[f, 2].min(1) > E[2] - .26 * k) & (np.abs(v0[f, 1]).max(1) < .17) & (f < INNER).all(1)
    hv, ht, huv = refine(P, f[keep], b.uv[fuv[keep]], 3)
    rv, _, _ = refine(v0, f[keep], b.uv[fuv[keep]], 3)
    q = (rv - E) / k  # from between the eyes: x forward, z up
    x, y, z = q[:, 0], np.abs(q[:, 1]), q[:, 2]
    N = normals(hv, ht)
    toward = np.array(who.get('knot_at', (-.030, 0, .100)), float)  # from the middle of the skull: high at the back
    toward /= np.linalg.norm(toward)
    rim = q[np.argmax((q - H.SKULL) @ toward - 2 * np.linalg.norm(np.cross(q - H.SKULL, toward), axis=1))]
    at = H.SKULL + toward * ((rim - H.SKULL) @ toward + .001)
    lean = np.arctan2(toward[0], toward[2])
    ear = np.exp(-(((x + .073) / .024) ** 2 + ((z + .016) / .032) ** 2) ** 3) * step(.060, .067, y)
    up, hair, shade = combed_up(q, at, who.get('recede', .010), who.get('tight', 1.), who['seed'])
    hair, up = hair * (1 - ear), up * (1 - ear)
    crop = who.get('crop')  # 1: cut to a finger's width; 0: shaven, with only a shadow left
    if crop is not None:
        speck = .5 + .5 * smooth_noise(q, 420, 9)
        up, hair = up * (.18 + .75 * crop), hair * (.16 + .80 * crop) * (.75 + .25 * speck)
        shade = .62 + .5 * speck
    fine = smooth_noise(q * [.4, 1, .4], 150, 5)
    arch = .0155 + .0065 * np.sin(np.clip((y - .008) / .046, 0, 1) * np.pi) - .10 * np.maximum(0, y - .036)
    brow = np.exp(-((z - arch) / (.0036 if man else .0026)) ** 2) * step(.007, .013, y) * step(.054, .046, y) * step(-.02, .0, x)
    tuft = .5 + .5 * np.sin((y * .9 + z * .6) * 1900 + 2 * fine)
    hv = hv + N * (up * k + brow * .0008 * tuft)[:, None]
    tone = np.array(who['hair'], float)
    col = tone * shade[:, None]
    if man:  # shaven, but a beard still shows as a shadow
        cheek = -.030 - .034 * step(-.055, .012, x)
        lips = np.exp(-((z + .0645) / .0100) ** 4 - (y / .0265) ** 4) * step(-.005, .005, x)
        beard = np.maximum(step(.010, -.012, z - cheek) * step(-.150, -.115, z) * step(-.080, -.060, x), step(-.040, -.046, z) * step(.034, .026, y) * step(-.01, .01, x)) * (1 - lips) * (1 - ear)
        beard = beard * who.get('stubble', .07) * (.75 + .25 * np.clip(fine, -1, 1))
        col = np.where((beard > hair)[:, None], tone * 1.25, col)
        hair = np.maximum(hair, beard)
    col = np.where((brow > hair)[:, None], tone * .8, col)
    parts = [dict(v=hv, t=ht, uv=huv, img=None, over=(np.maximum(hair, brow * (.45 + .35 * tuft)), col), name='head', kind=.5)]
    s = who.get('knot', 1.0)
    if crop is None:
        v, t, rgb = coil(at, s, who.get('turns', 2.6), tone, lean, who['seed'])
        parts.append(dict(v=P0.follow_head(b, B, v * k + E), t=t, rgb=rgb, name='knot'))
    if who.get('hat'):
        kind_, tint = who['hat']
        L = {'helmet': [(.001, .098), (.050, .092), (.088, .068), (.106, .030), (.110, .004), (.132, -.004), (.133, -.009), (.106, -.004), (.100, .028), (.001, .08)],
             'straw': [(.001, .118), (.045, .114), (.084, .100), (.096, .060), (.102, .026), (.128, .012), (.178, -.006), (.180, -.010), (.128, .006), (.098, .016), (.001, .10)]}[kind_]
        v, f = shell(L, 90)
        v = v * [1.10, .92, 1] @ turn([0, 1, 0], -.10).T + H.SKULL + [0, 0, .022]
        weave = 1 + (.10 * np.sin(np.arctan2(v[:, 1], v[:, 0]) * 60) * np.sin(v[:, 2] * 900) if kind_ == 'straw' else 0 * v[:, 0])
        parts.append(dict(v=P0.follow_head(b, B, v * k + E), t=tris(f), rgb=np.array(tint, float) * weave[:, None], name='hat'))
    if who.get('pin'):  # a pin or a band of gold thread round the foot of the knot
        a = np.linspace(0, 2 * np.pi, 70, endpoint=False)
        ring = [np.stack([np.cos(a) * (.033 * s + o) * 1.06, np.sin(a) * (.033 * s + o), np.full(70, h)], 1) for h, o in ((-.008, .001), (-.007, .006), (.004, .006), (.005, .001))]
        v = np.concatenate(ring) @ turn([0, 1, 0], lean).T + at
        i = np.arange(70 * 3)
        e = i // 70 * 70 + (i + 1) % 70
        parts.append(dict(v=P0.follow_head(b, B, v * k + E), t=tris(np.stack([i, e, e + 70, i + 70], 1)), rgb=np.tile(np.array(who['pin'], float), (280, 1)), name='pin'))
    if who.get('rings'):
        for q1 in (1, -1):
            a, g = np.meshgrid(np.linspace(0, 2 * np.pi, 30, endpoint=False), np.linspace(0, 2 * np.pi, 10, endpoint=False), indexing='ij')
            r = .0115 + .0032 * np.cos(g)
            v = np.stack([np.cos(a) * r, .0032 * np.sin(g), np.sin(a) * r], 2).reshape(-1, 3) + [-.066, q1 * .0755, -.052]
            i = np.arange(300)
            u = i // 10 * 10 + (i + 1) % 10
            t = np.stack([i, (i + 10) % 300, (u + 10) % 300, u], 1)
            parts.append(dict(v=P0.follow_head(b, B, v * k + E), t=tris(t), rgb=np.tile(np.array(who['rings'], float), (300, 1)), name='ring'))
    return parts, E, k


def turned(profile, at, rgb, ripple=.05):
    v, f = shell(profile, 60)
    return dict(v=v + at, t=tris(f), rgb=np.array(rgb, float) * (1 + ripple * np.sin(v[:, 2] * 260))[:, None] * [1, 1, 1], name='carried')


def basket(at):
    """A plaited basket: flat strips of rattan over and under upright ribs, with a bound rim."""
    pr = np.array(BASKET)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(pr, axis=0).T))]
    n, s = 540, np.linspace(0, d[-1], 170)
    r, h = np.interp(s, d, pr[:, 0]), np.interp(s, d, pr[:, 1])
    dr, dh = np.gradient(r, s), np.gradient(h, s)
    k = np.hypot(dr, dh) + 1e-9
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    A, S = np.meshgrid(a, s)
    row = S / .0095
    rib = np.cos(A * 27 + np.pi * np.floor(row))
    strip = np.sqrt(np.clip(1 - (2 * (row - np.floor(row)) - 1) ** 2, 0, 1))
    bump = .0024 * rib * strip + .0012 * strip
    bump = bump * step(0, .03, S)
    shade = .62 + .30 * strip + .16 * rib * strip + .06 * np.sin(np.floor(row) * 12.9 + A * 2)
    R = np.maximum(r[:, None] + bump * (dh / k)[:, None], .0005)
    v = np.stack([np.cos(A) * R, np.sin(A) * R, h[:, None] - bump * (dr / k)[:, None]], 2).reshape(-1, 3)
    return dict(v=v + at, t=tube(A.shape), rgb=np.array((182, 146, 92), float) * shade.reshape(-1, 1), name='carried')


BASKET = [(.001, .004), (.11, .0), (.15, .06), (.168, .12), (.172, .16), (.180, .165), (.172, .172), (.158, .16), (.13, .10), (.001, .10)]


def head_of(end, B, P, who):
    """The head alone, for tools/places/look.py."""
    parts, E, k = head(end, B, P, who)
    parts[0]['img'] = np.clip(np.asarray(face_image(who['skin']).convert('RGB')).astype(float) * np.array(who['tan']), 0, 255)
    return (E, k), parts + [eyes(end, B, who)]


def eyes(end, B, who):
    ev, ef, efu, euv, ref, _ = B.worn('eyes_high-poly')
    ball = ~((euv[efu][..., 0].mean(1) > .86) & (euv[efu][..., 1].mean(1) < .14))
    ef, efu = ef[ball], efu[ball]
    ev = end.follow(ev * who['tall'] / (B.raw[np.unique(B.faces), 1].max() - B.low) / .1, ref)
    return dict(v=ev, t=tris(ef), uv=np.concatenate([euv[efu][:, [0, 1, 2]], euv[efu][:, [0, 2, 3]]]), img=np.asarray(face_image('eyes_darkbrown.png').convert('RGB')).astype(float), name='eyes', kind=1.)


def garment(P, B, faces, field, off, rgb, seed, loose=26, crease=.004):
    """A sewn garment: the skin where `field` (metres inside its edge, for every point of the body at rest) is above zero, moved outwards and made smooth."""
    m = (field[faces].max(1) > -.03)
    uv = B.uv[B.fuv[m]]
    hv, ht, _ = refine(P, faces[m], uv, 2)
    rest = refine(B.v, faces[m], uv, 2)[0]
    F = refine(np.stack([field, field, field], 1), faces[m], uv, 2)[0][:, 0]
    on = step(.0, .005, F)
    hv = hv + (soften(hv, ht, loose) - hv) * (.85 * step(0, .05, F))[:, None]
    n = smooth_noise(rest, 6, seed)
    ph = rest[:, 2] * 42 + 7 * n + 9 * np.abs(rest[:, 1])
    fold = (np.abs(np.sin(ph)) ** .7 * 1.5 - .9) * step(-.4, .4, smooth_noise(rest, 9, seed + 3)) + .6 * np.sin(np.arctan2(rest[:, 1], rest[:, 0]) * 9 + 3 * n)
    v = hv + normals(hv, ht) * (((off(rest) if callable(off) else off) + crease * fold) * on - .012 * (1 - on))[:, None]
    seam = np.exp(-((F - .022) / .0018) ** 2)
    c = rgb(rest) if callable(rgb) else np.tile(np.array(rgb, float), (len(v), 1))
    return dict(v=v, t=ht, rgb=c * (.93 + .07 * fold - .22 * seam)[:, None])


def checked(rgb, n=300):
    """The small checks of a krama, the cotton scarf of the Khmer countryside, on a band made of rows of n points."""
    i = np.arange(len(rgb))
    a, b = (i % n) // 5 % 2, (i // n) // 5 % 2
    return np.where((a + b)[:, None] == 0, np.array((236, 230, 220.)), rgb * np.where((a + b)[:, None] == 2, .8, 1.12))


def build(name, who):
    B = make_body(who)
    K = B.at('neck01')[2]
    steps = [pose(B, who, i / 8) for i in range(9)]
    pts, faces = [s.posed() for s in steps], B.faces
    end, P = steps[-1], pts[-1]
    core = (faces < INNER).all(1)
    z0, parts, kneel = B.v[:, 2], [], who.get('kneel')
    woman = who['sex'] == 'female'

    def cloth(key, *a, **kw):
        path = os.path.join(WORK, f'{name}-{key}.npy')
        if os.path.exists(path) and not os.environ.get('PEOPLE_FRESH'):
            return np.load(path)
        os.makedirs(WORK, exist_ok=True)
        r = fall(*a, log=f'{name} {key}', **kw)
        np.save(path, r)
        return r

    # ---------- dress ----------
    zb, trim = K * .70, np.array(who['trim'], float)
    trunk = Torso(B, end)
    ring = B.v[np.unique(faces[core])]  # the waist as this body has it
    ring = ring[(np.abs(ring[:, 2] - zb) < .035) & (np.abs(ring[:, 1]) < .24)]
    w = (max(ring[:, 0].max() - .008, .008 - ring[:, 0].min()) + .004, ring[:, 1].max() + .004)
    ring = P[(np.abs(z0 - zb) < .020) & (np.abs(B.v[:, 1]) < .24) & (np.arange(len(z0)) < INNER)]  # the same, in the pose
    mid_ = np.array([(ring[:, 0].max() + ring[:, 0].min()) / 2, (ring[:, 1].max() + ring[:, 1].min()) / 2])
    ra, rr = np.arctan2(*(ring[:, :2] - mid_).T[::-1]), np.hypot(*(ring[:, :2] - mid_).T)
    aa = np.linspace(-np.pi, np.pi, 73)
    near = [np.sort(rr[np.abs((ra - a + np.pi) % (2 * np.pi) - np.pi) < .2])[-4:] for a in aa]
    prof = np.array([q.mean() if len(q) else np.nan for q in near])
    prof = np.interp(aa, aa[~np.isnan(prof)], prof[~np.isnan(prof)])

    def round_waist(p, off, depth=None):
        """Take points that stand round an oval waist to the real waist, `off` outside the skin."""
        d = p[:, :2] - [.008, 0]
        a = np.arctan2(d[:, 1], d[:, 0])
        k = 1 if depth is None else step(depth, 0, zb - p[:, 2])[:, None]
        q = mid_ + np.stack([np.cos(a), np.sin(a)], 1) * (np.interp(a, aa, prof) + off)[:, None]
        return np.concatenate([p[:, :2] * (1 - k) + q * k, p[:, 2:]], 1)
    up, side = z0[faces], np.abs(B.v[faces, 1])
    modern = who['dress'] == 'sewn'
    if modern:  # shirt and trousers of today, or a skirt cloth under a blouse
        limb = np.array([B.names[B.bone[B.off[i]:B.off[i + 1]][B.val[B.off[i]:B.off[i + 1]].argmax()]] if i < INNER else 'x' for i in range(len(P))])
        arm_ = np.array([a.startswith(('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal')) for a in limb])
        along = np.zeros(len(P))
        for s in 'LR':
            a, b = B.at('upperarm01.' + s), B.at('wrist.' + s)
            m = arm_ & (B.v[:, 1] * (1 if s == 'L' else -1) > 0)
            along[m] = np.linalg.norm(B.v[m] - a, axis=1) / np.linalg.norm(b - a)
        reach_ = np.linalg.norm(B.at('wrist.L') - B.at('upperarm01.L'))
        neck = K * 1.005 - z0 - .30 * np.maximum(0, B.v[:, 0])
        top_ = np.minimum(np.minimum(z0 - (zb - .02 if kneel and who.get('sarong') else K * who.get('shirt', .60)), neck), np.where(arm_, (who.get('sleeve', .40) - along) * reach_, 1))
        top_[INNER:] = -1
        parts.append(dict(garment(P, B, faces[core], top_, .020, who['top'], who['seed']), name='shirt'))
        if not who.get('sarong'):
            low_ = np.where(arm_, -1, np.minimum(z0 - who.get('leg', .075), K * .70 - z0))
            low_[INNER:] = -1
            parts.append(dict(garment(P, B, faces[core], low_, lambda q: .015 - .012 * step(K * .55, K * .60, q[:, 2]), who['cloth'], who['seed'] + 5, 14, .0035), name='trousers'))
        if who.get('shoes'):
            sole = np.where(arm_ | (z0 > .3), -1, .072 - z0)
            sole[INNER:] = -1
            parts.append(dict(garment(P, B, faces[core], sole, lambda q: .006 + .004 * (q[:, 2] < .018), who['shoes'], who['seed'] + 9, 10, .0004), name='shoes'))
    if who['dress'] == 'hips':  # a strip of cloth round the waist and between the legs
        img = np.array(who['cloth'], float)
        m = (up.max(1) < K * .705) & (up.min(1) > K * .485) & core & (side.max(1) < .26)
        hv, ht, _ = refine(P, faces[m], B.uv[B.fuv[m]], 2)
        low = refine(B.v, faces[m], B.uv[B.fuv[m]], 2)[0][:, 2]
        on = step(K * .522, K * .527, low)  # below its edge the cloth goes under the skin, which gives a clean line
        hv = hv + (soften(hv, ht, 14) - hv) * (.65 * step(K * .52, K * .55, low))[:, None]
        rest = refine(B.v, faces[m], B.uv[B.fuv[m]], 2)[0]
        fan = np.arctan2(zb - rest[:, 2] + .015, np.abs(rest[:, 1]) + .012)  # drawn tight from the knot in front, and from the one behind
        way = np.hypot(zb - rest[:, 2], rest[:, 1])
        ph = fan * 7.5 + 1.1 * smooth_noise(rest, 5, 2) + 4 * way
        crease = (np.abs(np.sin(ph)) ** .6 * 1.6 - 1) * step(.02, .06, way) * (.45 + .55 * step(-.3, .5, smooth_noise(rest, 8, 6)))
        parts.append(dict(v=hv + normals(hv, ht) * ((.011 + .0032 * crease) * on - .010 * (1 - on))[:, None], t=ht, rgb=img * (.90 + .10 * crease)[:, None], name='hip'))
        ends = () if kneel else ((1, .36, .075), (-1, .25, .07))
    else:
        ends = ((1, who['end'], .085),) if 'end' in who else ()
    if ends:
        img = np.array(who['cloth'] if who['dress'] == 'hips' else who['sash'], float)
        for sd, long, wide in ends:  # its ends, hanging in front and behind
            u, h = np.meshgrid(np.linspace(-1, 1, 97), np.linspace(0, 1, 60))
            ph = u * 9.5 + .9 * np.sin(h * 3 + sd) + .5 * np.sin(u * 3)
            fold = (.012 * np.sin(ph) + .003 * np.sin(2 * ph + 1)) * (.45 + .75 * h)
            reach = np.interp(0 if sd > 0 else np.pi, aa, prof) + (.018 if who['dress'] == 'hips' else .026) + (.016 if sd > 0 else .045) * np.sin(np.minimum(h * 3, 1) * np.pi / 2)
            flare = .62 + .75 * h ** 1.3  # wider and forked below, as carved on the wall
            v = np.stack([mid_[0] + sd * (reach + fold), u * wide * flare, zb - .012 - h * long - .035 * h ** 3 * np.abs(u)], 2).reshape(-1, 3)
            i = (np.arange(96) + np.arange(59)[:, None] * 97).ravel()
            f = np.stack([i, i + 1, i + 98, i + 97], 1)
            f = f[:, ::-1] if sd > 0 else f
            hh, uu = h.ravel(), u.ravel()
            rgb = np.where(((hh > .86) & (hh < .94))[:, None], trim, img) * (.92 + .08 * np.sin(ph.ravel()))[:, None]
            parts.append(dict(v=np.concatenate([v, v - [sd * .004, 0, 0]]), t=np.concatenate([tris(f), tris(f[:, ::-1]) + len(v)]), rgb=np.concatenate([rgb, rgb]), name='end'))
    if who['dress'] == 'hips' or modern and not who.get('sarong'):
        covered = np.zeros(len(faces), bool)
    else:  # a wide cloth wrapped round the hips, to the knee or the ankle
        limb = np.array([a.startswith(('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal', 'neck', 'head')) for a in B.names])
        arm = np.array([limb[B.bone[B.off[i]:B.off[i + 1]][B.val[B.off[i]:B.off[i + 1]].argmax()]] if i < INNER else True for i in range(len(P))])
        lower = faces[~arm[faces].any(1)]
        low = who['low'] * K
        if kneel:
            ground = P[np.unique(faces[core]), 2].min()
            a = np.linspace(-np.pi, np.pi, 320, endpoint=False)
            q = trunk.p[np.abs(trunk.p[:, 2] - zb) < .014][:, :2]
            c = np.array([(q[:, 0].max() + q[:, 0].min()) / 2, 0])
            r = even(trunk.round(q, c, a, .010)[None], 3)[0]
            waist = trunk.carry(np.stack([c[0] + np.cos(a) * r, np.sin(a) * r, np.full(320, zb + .008)], 1))
            feet = [i for i in range(INNER) if B.names[B.bone[B.off[i]:B.off[i + 1]][B.val[B.off[i]:B.off[i + 1]].argmax()]].startswith(('foot', 'toe'))]
            out, f, flat = lap_cloth(P, lower, waist, ground, feet)
        else:
            v, f, pin, flat = skirt(zb + .015, low, (w[0] + .005, w[1] + .005), who.get('foot', (.165, .195)), who.get('folds', 5), .012, (.30, 30, .8), seed=who['seed'])
            v = round_waist(v, np.full(len(v), .007), .12)
            out = cloth('skirt', [P, P], lower, v, f, pins=pin, frames=80, move=2, bend=.18, mass=.5, stiff=12, friction=6)
        t = flat[-len(flat) // 40:, 1].mean() if kneel else zb + .015 - low
        parts.append(dict(kind='cloth', surf=thick(out, f, flat), sheet=thick(out, f, flat, 0), img=woven(who['cloth'], who.get('flower'), who.get('band')), name='skirt', trim=trim, hem=(lambda q: 0 * q[..., 1]) if kneel else lambda q, t=t: np.maximum(step(t - .075, t - .072, q[..., 1]) * step(t - .022, t - .025, q[..., 1]), step(t - .092, t - .090, q[..., 1]) * step(t - .083, t - .085, q[..., 1]))))
        covered = (up.max(1) < zb - .03) & (up.min(1) > (.16 if kneel else low + .06))
        if kneel:
            covered = (up.max(1) < zb - .03) & (up.min(1) > .14)
    if modern:
        covered = covered | ((top_[faces].min(1) > .02) | (0 if who.get('sarong') else low_[faces].min(1) > .02))
        if who.get('krama'):  # wound round the waist or laid round the neck
            v, t, rgb = girdle(trunk, zb + .03, .085, .040, who['krama'], who['seed'])
            parts.append(dict(v=v, t=t, rgb=checked(rgb), name='belt'))
    v, t, rgb = girdle(trunk, zb + .003, .050, .032 if who['dress'] == 'wrap' and kneel else .023 if who['dress'] == 'wrap' else .015, trim, who['seed'])
    if not modern:
        parts.append(dict(v=v, t=t, rgb=rgb, name='belt'))
    woman = woman and not modern and not who.get('robe')
    if woman:
        v, t, rgb = chest_cloth(trunk, K, who)
        parts.append(dict(v=v, t=t, rgb=rgb, name='chest'))
    if woman or who.get('shoulder'):
        v, t, rgb = shoulder_cloth(trunk, K, who, trim, .005 if woman else who.get('over', 0))
        parts.append(dict(v=v, t=t, rgb=rgb, name='sash'))
    if woman:
        covered |= (up.min(1) > K * .715) & (up.max(1) < K * .850) & (side.max(1) < .140)

    # ---------- skin ----------
    skin = np.clip(np.asarray(face_image(who['skin']).convert('RGB')).astype(float) * np.array(who['tan']), 0, 255)
    wrist = np.minimum(*(np.linalg.norm(B.v - B.head[B.names.index('wrist.' + s)], axis=1) for s in 'LR'))
    ez = (B.head[B.names.index('eye.L')][2] + B.head[B.names.index('eye.R')][2]) / 2
    m = core & ~covered & ~((up.min(1) >= ez - .256 * who['tall'] / 1.7356) & (side.max(1) < .168))
    m &= ~((side.min(1) > .305) & (wrist[faces].max(1) < .264))
    bv, bt, buv = refine(P, faces[m], B.uv[B.fuv[m]], 2)
    parts.append(dict(v=bv, t=bt, uv=buv, img=skin, name='body', kind=.5))
    m = (side.min(1) > .30) & (wrist[faces].max(1) < .27) & core
    hv, ht, huv = refine(P, faces[m], B.uv[B.fuv[m]], 1)
    parts.append(dict(v=hv, t=ht, uv=huv, img=skin, name='hands', kind=.5))
    top, E, k = head(end, B, P, who)
    top[0]['img'] = skin
    parts += top
    parts.append(eyes(end, B, who))

    # ---------- what is carried ----------
    grip = lambda s: (end.at('finger3-2.' + s) + end.at('finger3-3.' + s) + end.at('wrist.' + s) * .6 + end.at('finger2-2.' + s) * .8 + end.at('finger1-3.' + s) * .6) / 4.0
    mid = (end.at('finger3-2.L') + end.at('finger3-2.R')) / 2

    def stick(a, b, ra, rb, rgb):
        v, t = rod(a, b, ra, rb)
        parts.append(dict(v=v, t=t, rgb=np.tile(np.array(rgb, float), (len(v), 1)), name='carried'))

    if who.get('carry') == 'pestle':
        x, y = ((grip('L') + grip('R')) / 2)[:2]
        L = [(.42, .036), (.62, .045), (.90, .040), (1.0, .021), (1.32, .021), (1.42, .040), (1.76, .045), (1.80, .030)]
        for (a, ra), (b, rb) in zip(L, L[1:]):
            stick((x, y, a), (x, y, b), ra, rb, (134, 100, 70))
    elif who.get('carry') == 'basket':
        parts.append(basket(mid + [.075, 0, -.055]))
        rng = np.random.default_rng(3)
        for i in range(9):  # citrus from the garden
            a, r = rng.uniform(0, 6.3), .105 * np.sqrt(rng.uniform())
            v, f = shell([(.001, -.031), (.018, -.026), (.030, -.010), (.031, .006), (.021, .024), (.001, .030)], 24)
            parts.append(dict(v=v + mid + [.075 + np.cos(a) * r, np.sin(a) * r, .070 + .02 * (i % 3)], t=tris(f), rgb=np.tile(np.array((126 + 9 * i, 140, 52), float), (len(v), 1)), name='carried'))
    elif who.get('carry') == 'tools':  # an iron chisel and a wooden mallet
        a, b = grip('L'), grip('R')
        stick(a + [-.075, 0, .012], a + [.095, 0, -.004], .0085, .0085, (96, 92, 92))
        stick(a + [.095, 0, -.004], a + [.130, 0, -.007], .0085, .0050, (150, 148, 146))
        d = np.array([.25, .0, .97])
        stick(b - d * .07, b + d * .13, .012, .013, (140, 104, 70))
        stick(b + d * .13 - [.0, 0, 0], b + d * .255, .036, .040, (122, 86, 56))
    elif who.get('carry') == 'lotus':
        g = (grip('L') + grip('R')) / 2
        for y, lean, h in ((-.018, -.10, .30), (.0, .02, .36), (.018, .13, .28)):
            tip = g + [.06, y + lean, h]
            stick(g + [-.02, y, -.16], tip, .0040, .0034, (104, 122, 72))
            v, f = shell([(.001, -.004), (.014, .004), (.022, .022), (.020, .044), (.010, .064), (.001, .074)], 40, lambda a: .07 * np.abs(np.cos(a * 4)))
            tone = np.array((232, 190, 196), float) * (1 - .25 * step(.05, .0, v[:, 2]))[:, None] + np.array((-20, 20, -20)) * step(.02, .0, v[:, 2])[:, None]
            parts.append(dict(v=v + tip, t=tris(f), rgb=tone, name='carried'))
    elif who.get('carry') == 'pole':  # through both hands, on past them by so much at each end
        a, b = grip('L'), grip('R')
        d = (a - b) / np.linalg.norm(a - b)
        more = who['reach']
        stick(b - d * more[0], a + d * more[1], who.get('thick', .024), who.get('thick', .024) * .82, who.get('stick', (176, 152, 98)))
        if who.get('broom'):
            e = a + d * more[1]
            rng = np.random.default_rng(4)
            for i in range(46):
                o = rng.normal(0, 1, 3) * [.10, .07, .02]
                stick(e, e + d * .42 + o, .0035, .0018, (150, 118, 70))
    elif who.get('carry') == 'yoke':  # a pole on the shoulder with a basket at each end
        sh = end.at('upperarm01.R') * .5 + end.at('neck01') * .5 + [0, 0, .062]
        g = grip('R')
        d = np.array([1., (g[1] - sh[1]) * .5, 0])
        for q in (-1, 1):
            m = [sh + d * q * a + [0, 0, -.10 * a * a] for a in (0, .4, .8)]
            stick(m[0], m[1], .021, .019, (178, 152, 98))
            stick(m[1], m[2], .019, .015, (178, 152, 98))
            foot = m[2] + [0, 0, -.88]
            parts.append(basket(foot))
            v, f = shell([(.001, .10), (.125, .105), (.140, .125), (.09, .175), (.04, .200), (.001, .205)], 40, lambda a: .05 * np.sin(a * 5))
            parts.append(dict(v=v + foot, t=tris(f), rgb=np.array((168, 104, 66), float) * (1 + .12 * smooth_noise(v, 40, 3))[:, None], name='carried'))
            for a in np.arange(4) * np.pi / 2 + .4:
                stick(foot + [np.cos(a) * .172, np.sin(a) * .172, .16], m[2] - [0, 0, .01], .005, .005, (150, 122, 82))
    elif who.get('carry') == 'brush':  # a brush in one hand, a cup of lacquer in the other
        a, b, d = grip('L'), grip('R'), np.array([.93, .0, .36])
        stick(b - d * .09, b + d * .10, .0045, .0035, (150, 116, 74))
        stick(b + d * .10, b + d * .135, .0060, .0015, (30, 22, 20))
        v, f = shell([(.001, -.03), (.028, -.028), (.040, .0), (.042, .026), (.038, .026), (.034, .004), (.001, .008)], 40)
        parts.append(dict(v=v + a + [.02, 0, .02], t=tris(f), rgb=np.tile(np.array((108, 40, 30), float), (len(v), 1)), name='carried'))
    elif who.get('carry') == 'incense':
        g = (grip('L') + grip('R')) / 2
        for y in (-.012, 0, .012):
            stick(g + [0, y, -.08], g + [.05, y * 2.2, .22], .0042, .0040, (150, 60, 44))
    elif who.get('carry') == 'bowl':  # an alms bowl
        v, f = shell([(.001, -.085), (.05, -.080), (.092, -.045), (.102, 0), (.094, .045), (.078, .064), (.074, .060), (.09, .04), (.001, .03)], 60)
        parts.append(dict(v=v + mid + [.05, 0, .02], t=tris(f), rgb=np.tile(np.array((46, 42, 42), float), (len(v), 1)), name='carried'))
    elif who.get('carry') == 'casket':  # a small lidded box of gold on an open palm
        v, f = shell([(.001, 0), (.040, .0), (.046, .012), (.050, .034), (.052, .036), (.046, .052), (.022, .066), (.008, .070), (.010, .082), (.001, .092)], 60, lambda a: .03 * np.abs(np.cos(a * 6)))
        parts.append(dict(v=v + mid + [.02, 0, .028], t=tris(f), rgb=np.array((214, 168, 82), float) * (1 + .08 * np.sin(v[:, 2] * 700))[:, None], name='carried'))
    elif who.get('carry') == 'ladle':  # half a coconut shell on a stick
        g = grip('R')
        d = np.array([.62, .05, -.78])
        stick(g - d * .10, g + d * .30, .0075, .0065, (150, 118, 80))
        v, f = shell([(.001, -.030), (.026, -.024), (.042, -.006), (.046, .012), (.043, .012), (.038, -.004), (.022, -.020), (.001, -.025)], 40)
        parts.append(dict(v=v + g + d * .315 + [.012, 0, .004], t=tris(f), rgb=np.tile(np.array((92, 66, 48), float), (len(v), 1)), name='carried'))
    for s in who.get('bracelets', ()):  # a plain ring at the wrist
        a, c = end.at('wrist.' + s), end.at('lowerarm02.' + s)
        d = (c - a) / np.linalg.norm(c - a)
        v, t = rod(a + d * .030, a + d * .044, .031, .032, 40)
        parts.append(dict(v=v, t=t, rgb=np.tile(np.array((206, 164, 84), float), (len(v), 1)), name='ring'))

    parts = [p for p in parts if 'v' not in p or np.ptp(p['v'], 0).max() > .008]  # a body wholly under its clothes leaves only a speck
    drop = P[np.unique(faces[core]), 2].min()
    for p in parts:  # stand on the ground
        for key in ('surf', 'sheet'):
            if key in p:
                p[key] = (p[key][0] - [0, 0, drop], *p[key][1:])
        if 'v' in p:
            p['v'] = p['v'] - [0, 0, drop]
    print(name, 'hands', (grip('L') - [0, 0, drop]).round(3), (grip('R') - [0, 0, drop]).round(3), flush=True)
    return parts


DOWN = {'L': ((-.02, .07, -.28), (.09, .225, .86)), 'R': ((-.02, -.07, -.28), (.09, -.225, .86))}
HOLD = {'L': ((.02, .085, -.27), (.255, .110, 1.08)), 'R': ((.02, -.085, -.27), (.255, -.110, 1.08))}
POUND = {'L': ((.13, .10, -.20), (.345, .055, 1.30)), 'R': ((.10, -.10, -.24), (.340, -.055, 1.09))}
CARVE = {'L': ((.16, .06, -.19), (.40, .05, 1.36)), 'R': ((.12, -.15, -.12), (.25, -.17, 1.44))}
CARVE2 = {'L': ((.16, .06, -.20), (.41, .04, 1.18)), 'R': ((.12, -.15, -.14), (.26, -.17, 1.27))}
WEAVE = {'L': ((.13, .10, -.24), (.40, .150, .93)), 'R': ((.13, -.10, -.24), (.40, -.150, .93))}
STIR = {'L': ((.05, .10, -.26), (.30, .100, .86)), 'R': ((.15, -.07, -.21), (.42, -.060, 1.04))}
OFFER = {'L': ((.05, .10, -.26), (.265, .030, 1.17)), 'R': ((.05, -.10, -.26), (.265, -.030, 1.12))}
TALK = {'L': DOWN['L'], 'R': ((.05, -.10, -.25), (.30, -.16, 1.16))}
CUP, FLAT, UPR = {'L': (0, 1, .5), 'R': (0, -1, .5)}, {'L': (1, 0, .1), 'R': (1, 0, .1)}, {'L': (0, 0, 1), 'R': (0, 0, 1)}
BASE = dict(hair=(33, 28, 27), grip={'L': .3, 'R': .3}, palm=FLAT, seed=1, tan=(.70, .55, .44), age=.3, trim=(150, 62, 44))
SKIN = 'skin_{}_asian_{}.jpg'
YM, MM, OM, YF, OF = SKIN.format('young', 'male'), SKIN.format('middleage', 'male'), SKIN.format('old', 'male'), SKIN.format('young', 'female'), SKIN.format('old', 'female')
PEOPLE = {
    # a strong young woman with a round, broad face
    'pounder': dict(BASE, sex='female', skin=YF, tall=1.52, age=.10, build=(.45, .10), dress='wrap', low=.12, cloth=(112, 58, 52), flower=(196, 158, 104), trim=(206, 176, 120), wrap=(196, 172, 128), sash=(150, 122, 84), arms=POUND, palm=UPR, grip={'L': .8, 'R': .8}, carry='pestle', nod=.18, step=.03, seed=7, tan=(.70, .54, .43), knot=1.0,
        face={'head/head-round': .7, 'cheek/volume-incr': .4, 'nose/nose-width3-incr': .5, 'mouth/mouth-scale-horiz-incr': .3, 'mouth/mouth-lowerlip-volume-incr': .4}),
    # her mother, lean and past fifty, hair turning grey
    'weaver': dict(BASE, sex='female', skin=OF, tall=1.49, age=.70, build=(-.2, -.45), hair=(92, 86, 84), dress='wrap', kneel=True, lean=.10, low=.10, cloth=(62, 78, 92), band=(178, 158, 118), trim=(178, 158, 118), wrap=(216, 204, 178), sash=(150, 74, 56), arms=WEAVE, grip={'L': .35, 'R': .35}, nod=.22, seed=12, tan=(.74, .60, .50), knot=.82, tight=1.25, recede=.016,
        face={'head/head-oval': .5, 'cheek/bones-incr': .6, 'cheek/volume-decr': .5, 'mouth/mouth-angles-down': .2, 'eyes/bag-incr': .4, 'nose/nose-width2-incr': .3}),
    # a sinewy young farmer with a long face
    'farmer': dict(BASE, sex='male', skin=YM, tall=1.64, age=.15, build=(.55, -.45), dress='hips', cloth=(206, 190, 156), trim=(142, 58, 44), arms=HOLD, palm=CUP, grip={'L': .35, 'R': .35}, carry='basket', step=.05, tan=(.60, .45, .35), knot=.95, seed=2,
        face={'head/head-rectangular': .5, 'chin/chin-prominent-incr': .3, 'nose/nose-width3-incr': .5, 'mouth/mouth-lowerlip-volume-incr': .5, 'mouth/mouth-upperlip-volume-incr': .4, 'eyebrows/eyebrows-trans-down': .3}),
    # the grandfather, thin, white-haired
    'cook': dict(BASE, sex='male', skin=OM, tall=1.57, age=.95, build=(-.45, -.55), hair=(176, 170, 162), dress='hips', kneel=True, lean=.13, cloth=(150, 120, 88), trim=(112, 84, 62), arms=STIR, palm={'L': (1, 0, .1), 'R': (.3, .5, .8)}, grip={'L': .25, 'R': .8}, carry='ladle', nod=.22, seed=5, tan=(.64, .52, .43), knot=.70, tight=1.4, recede=.026, stubble=.05,
        face={'head/head-invertedtriangular': .4, 'head/head-age-incr': .5, 'cheek/volume-decr': .7, 'ears/scale-incr': .5, 'nose/nose-scale-vert-incr': .3, 'eyes/bag-incr': .5}),
    # the master carver, broad and heavy, about forty-five
    'carver': dict(BASE, sex='male', skin=MM, tall=1.62, age=.50, build=(.50, .45), hair=(48, 42, 40), dress='hips', cloth=(176, 160, 132), trim=(96, 78, 66), arms=CARVE, palm=UPR, grip={'L': .85, 'R': .85}, carry='tools', nod=-.02, step=.06, seed=3, tan=(.60, .46, .36), knot=.90, recede=.020, stubble=.12,
        face={'head/head-square': .6, 'head/head-fat-incr': .3, 'nose/nose-width3-incr': .7, 'nose/nose-volume-incr': .3, 'chin/chin-width-incr': .4, 'mouth/mouth-laugh-lines-in': .3, 'neck/neck-scale-horiz-incr': .3}),
    # his helper, slight and hardly grown
    'carver2': dict(BASE, sex='male', skin=YM, tall=1.58, age=.0, build=(-.15, -.35), dress='hips', kneel=True, lean=.03, cloth=(128, 66, 50), trim=(206, 178, 126), arms=CARVE2, palm=UPR, grip={'L': .85, 'R': .85}, carry='tools', nod=.03, seed=9, tan=(.66, .51, .41), knot=1.05, stubble=0,
        face={'head/head-oval': .7, 'nose/nose-curve-concave': .3, 'nose/nose-width2-incr': .4, 'eyes/scale-incr': .25, 'mouth/mouth-cupidsbow-incr': .3}),
    # a man of rank, well fed
    'noble': dict(BASE, sex='male', skin=MM, tall=1.66, age=.40, build=(.0, .60), dress='wrap', low=.24, folds=6, cloth=(134, 46, 44), flower=(214, 172, 94), trim=(212, 170, 92), shoulder=True, end=.50, sash=(220, 206, 176), wide=.075, arms=dict(TALK, L=((-.02, .10, -.28), (.06, .30, .90))), palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, rings=(214, 172, 88), pin=(214, 172, 88), bracelets='LR', knot=1.12, turn=.15, seed=4, tan=(.76, .60, .49), stubble=.05,
        face={'head/head-round': .4, 'head/head-fat-incr': .5, 'neck/neck-double-incr': .4, 'cheek/volume-incr': .4, 'mouth/mouth-scale-horiz-incr': .4, 'mouth/mouth-lowerlip-volume-incr': .5, 'mouth/mouth-angles-up': .25, 'nose/nose-width3-incr': .6}),
    # a lady of his house, slender
    'lady': dict(BASE, sex='female', skin=YF, tall=1.55, age=.25, build=(-.25, -.25), dress='wrap', low=.05, folds=6, end=.62, cloth=(84, 96, 76), flower=(222, 198, 138), trim=(214, 176, 104), wrap=(226, 210, 180), sash=(172, 86, 70), arms=OFFER, palm=UPR, grip={'L': .75, 'R': .75}, carry='lotus', rings=(214, 172, 88), pin=(214, 172, 88), bracelets='LR', knot=1.15, nod=.06, seed=8, tan=(.80, .65, .54),
        face={'head/head-oval': .8, 'cheek/bones-incr': .4, 'eyes/scale-incr': .2, 'mouth/mouth-upperlip-volume-incr': .4, 'mouth/mouth-angles-up': .2, 'chin/chin-width-decr': .3}),
}
P0.PEOPLE, P0.build, P0.pose = PEOPLE, build, pose  # look.py asks the tools for the pose

if __name__ == '__main__':
    P0.main(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
