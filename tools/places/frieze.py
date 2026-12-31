"""A workshop for carved walls with many figures: bodies are posed in code, dressed, looked at from the side and pressed into stone.

It was written for Angkor Wat (angkor-wat/carvings.py) and can serve any place whose walls carry rows of people and animals. No
photograph goes in: the maker says who stands where, how the body moves and what it holds. Needs numpy, scipy, embreex and
scikit-image; no Blender.

    figure(...)   one person as triangles. A person faces +x, z is up, and the visitor looks from -y, so the right hand is the near one.
    stamp(...)    that shape seen from the side, pressed to a low relief of a given height
    Wall(...)     a stretch of wall that takes stamps from the back to the front, and cuts a line round each

Bodies come from MakeHuman's base mesh (CC0), see body.py.
"""
import os
import sys

import numpy as np
from scipy import ndimage as nd
from scipy.interpolate import NearestNDInterpolator

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import Body, frame, onto, turn  # noqa: E402
from press import point_normals, press, side  # noqa: E402

SKIN = 13380  # points of the body itself; the rest are helpers
ARM = ('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal')
V = np.array


# ---------- small solid shapes ----------
def rod(a, b, ra, rb=None, n=10):
    a, b, rb = V(a, float), V(b, float), ra if rb is None else rb
    d = (b - a) / (np.linalg.norm(b - a) + 1e-9)
    u = np.cross(d, [0, 0, 1] if abs(d[2]) < .9 else [1, 0, 0])
    u /= np.linalg.norm(u)
    w, t = np.cross(d, u), np.arange(n) / n * 2 * np.pi
    c = np.cos(t)[:, None] * u + np.sin(t)[:, None] * w
    v = np.concatenate([a + c * ra, b + c * rb, [a], [b]])
    i, j = np.arange(n), (np.arange(n) + 1) % n
    return v, np.concatenate([np.stack([i, j, j + n], 1), np.stack([i, j + n, i + n], 1), np.stack([j, i, i * 0 + 2 * n], 1), np.stack([i + n, j + n, i * 0 + 2 * n + 1], 1)])


def line(pts, r, n=8):
    """A rope, stick or horn through many points; r one number or one for each point."""
    p = V(pts, float)
    r = np.broadcast_to(r, len(p)).astype(float)
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    u = np.cross(d[0], [0, 0, 1] if abs(d[0, 2]) < .9 else [1, 0, 0])
    t, rings = np.arange(n) / n * 2 * np.pi, []
    for q, e, k in zip(p, d, r):
        u = u - e * (u @ e)
        u /= np.linalg.norm(u) + 1e-9
        rings.append(q + k * (np.cos(t)[:, None] * u + np.sin(t)[:, None] * np.cross(e, u)))
    m, N = len(p), np.arange(n)
    a, b = (np.arange(m - 1)[:, None] * n + N).ravel(), (np.arange(m - 1)[:, None] * n + (N + 1) % n).ravel()
    e = (m - 1) * n
    f = [np.stack([a, b, b + n], 1), np.stack([a, b + n, a + n], 1), np.stack([(N + 1) % n, N, 0 * N + m * n], 1), np.stack([N + e, (N + 1) % n + e, 0 * N + m * n + 1], 1)]
    return np.concatenate(rings + [p[:1], p[-1:]]), np.concatenate(f)


def lathe(profile, at=(0, 0, 0), up=(0, 0, 1), n=28, wave=None):
    """Turned shape: profile lists (radius, height). wave(angle) swells it, for petals."""
    p, t = V(profile, float), np.arange(n) / n * 2 * np.pi
    k = 1 + (wave(t) if wave else 0 * t)
    v = np.stack([np.outer(p[:, 0], np.cos(t) * k), np.outer(p[:, 0], np.sin(t) * k), np.repeat(p[:, 1:2], n, 1)], 2).reshape(-1, 3)
    i = (np.arange(len(p) - 1)[:, None] * n + np.arange(n)).ravel()
    j = (np.arange(len(p) - 1)[:, None] * n + (np.arange(n) + 1) % n).ravel()
    return v @ onto(V([0, 0, 1.]), V(up, float)).T + V(at, float), np.concatenate([np.stack([i, j, j + n], 1), np.stack([i, j + n, i + n], 1)])


def sheet(P, thick=.004):
    """A cloth or leaf from a grid of points (rows, columns, 3)."""
    r, c = P.shape[:2]
    i = (np.arange(r - 1)[:, None] * c + np.arange(c - 1)).ravel()
    return P.reshape(-1, 3), np.concatenate([np.stack([i, i + 1, i + c + 1], 1), np.stack([i, i + c + 1, i + c], 1)])


def ball(c, r, n=14):
    t = np.linspace(-np.pi / 2, np.pi / 2, n)
    v, f = lathe(np.stack([np.cos(t) + 1e-4, np.sin(t)], 1), n=2 * n)
    return v * np.broadcast_to(r, 3) + V(c, float), f


def merge(parts):
    parts = [p for p in parts if p is not None and len(p[0])]
    n = np.cumsum([0] + [len(p[0]) for p in parts])
    return np.concatenate([p[0] for p in parts]), np.concatenate([p[1] + k for p, k in zip(parts, n)])


def finer(v, q, times):
    """Quads cut into four, `times` over; every point keeps its place."""
    for _ in range(times):
        e = np.concatenate([q[:, [k, (k + 1) % 4]] for k in range(4)])
        u, i = np.unique(np.sort(e, 1), axis=0, return_inverse=True)
        i = i.reshape(-1).reshape(4, -1).T + len(v)
        c = len(v) + len(u) + np.arange(len(q))
        v = np.concatenate([v, (v[u[:, 0]] + v[u[:, 1]]) / 2, v[q].mean(1)])
        q = np.concatenate([np.stack([q[:, k], i[:, k], c, i[:, k - 1]], 1) for k in range(4)])
    return v, q


tri = lambda q: np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])


# ---------- bodies ----------
KINDS = {
    'man': ('male', .15, .35, -.15), 'strong': ('male', .25, .85, .15), 'stout': ('male', .45, .1, .8), 'thin': ('male', .8, -.4, -.6),
    'woman': ('female', .1, 0, -.05), 'demon': ('male', .3, 1., .55),
}
BIG = 1.24
_made = {}


def _under(b, k, i):
    while k >= 0 and k != i:
        k = b.parent[k]
    return k == i


def body(kind='man', kin='asian', face=()):
    if kind not in _made:
        sex, age, muscle, weight = KINDS[kind]
        b = Body({**frame(sex, age, {kin: 1}, muscle, weight, proportions=.55), 'nose/nose-width3-incr': .4, 'mouth/mouth-lowerlip-volume-incr': .8, 'mouth/mouth-upperlip-volume-incr': .7, **dict(face)})
        limb = np.array([b.names[b.bone[b.off[i]:b.off[i + 1]][b.val[b.off[i]:b.off[i + 1]].argmax()]] for i in range(SKIN)])
        b.part = limb
        b.core = b.faces[(b.faces < SKIN).all(1)]
        b.K = b.at('neck01')[2]
        ev, ef, _, _, ref, _ = b.worn('eyes_high-poly')
        # carvers make heads a good deal larger than life
        o, i = b.at('neck03') + [0, 0, .02], b.names.index('head')
        heads = [k for k in range(len(b.names)) if k == i or _under(b, k, i)]
        w = np.bincount(np.repeat(np.arange(len(b.v)), np.diff(b.off)), b.val * np.isin(b.bone, heads), len(b.v))
        b.v = b.v + (b.v - o) * (BIG - 1) * w[:, None]
        ev = o + (ev - o) * BIG
        b.head = np.array([o + (h - o) * BIG if k in heads and k != i else h for k, h in enumerate(b.head)])
        b.part = np.where(np.isin(limb, [b.names[k] for k in heads]), 'head', limb)
        b.eyes = ev, ef, ref
        _made[kind] = b
    return _made[kind]


def copy(b):
    c = Body.__new__(Body)
    c.__dict__.update(b.__dict__)
    c.R = b.R.copy()
    return c


def bend(b, root, mid, end, goal, pole):
    """Take the end of a limb to `goal`; the elbow or knee points towards `pole` (a direction)."""
    a, l1, l2 = b.at(root), np.linalg.norm(b.at(mid) - b.at(root)), np.linalg.norm(b.at(end) - b.at(mid))
    d = V(goal, float) - a
    n = np.clip(np.linalg.norm(d), abs(l1 - l2) + .02, l1 + l2 - .004)
    d /= np.linalg.norm(d) + 1e-9
    p = V(pole, float) - d * (V(pole, float) @ d)
    p /= np.linalg.norm(p) + 1e-9
    x = (l1 * l1 - l2 * l2 + n * n) / (2 * n)
    b.aim(root, mid, a + d * x + p * np.sqrt(max(l1 * l1 - x * x, 0)))
    b.aim(mid, end, a + d * n)


def fist(b, s, k):
    f, w = b.at('finger3-1.' + s) - b.at('wrist.' + s), b.at('finger2-1.' + s) - b.at('finger5-1.' + s)
    n = np.cross(f, w)
    n *= np.sign(n @ (b.at('finger1-2.' + s) - b.at('wrist.' + s))) or 1
    ax = np.cross(f, n)
    for i in range(2, 6):
        for j, a in ((1, 1.15), (2, 1.45), (3, .9)):
            b.rotate(f'finger{i}-{j}.{s}', turn(ax, a * k))
    b.rotate(f'finger1-2.{s}', turn(ax, .5 * k))
    b.rotate(f'finger1-3.{s}', turn(ax, .5 * k))


def posed(kind='man', feet=None, arms=None, lean=0., twist=.5, look=0., nod=0., tilt=0., grip=(.8, .8), knees=None, elbows=None, toes=(0, 0), side_lean=0.):
    """One body in one pose. All goals are in metres for a person 1.6 m tall, with the hip joint line at (0, 0).
    feet: ankle goals L, R as (x, y, z); arms: wrist goals L, R as seen from the hips; lean: the trunk forward; twist: the chest towards
    the visitor; look: the head turned back (0 the way the body goes); nod: down. toes: how far each foot points down."""
    b = copy(body(kind))
    h = (b.at('upperleg01.L') + b.at('upperleg01.R')) / 2
    if tilt:
        b.rotate('root', turn([0, 1, 0], tilt))
    for j, w in (('spine05', .30), ('spine03', .40), ('spine01', .30)):
        b.rotate(j, turn([0, 0, 1], -twist * w) @ turn([0, 1, 0], lean * w) @ turn([1, 0, 0], side_lean * w))
    h2 = (b.at('upperleg01.L') + b.at('upperleg01.R')) / 2
    feet = feet or ((.0, .09, -.79), (.0, -.09, -.79))
    for i, (s, q) in enumerate((('L', 1), ('R', -1))):
        pole = (knees or ((1, .25, .1), (1, -.25, .1)))[i]
        bend(b, 'upperleg01.' + s, 'lowerleg01.' + s, 'foot.' + s, h2 + feet[i], pole)
        a, t = b.at('foot.' + s), b.at('toe2-1.' + s)
        ahead = V([np.cos(toes[i]), q * .12, -np.sin(toes[i]) - .10]) if not isinstance(toes[i], tuple) else V(toes[i], float)
        b.rotate('foot.' + s, onto(t - a, ahead))
    for i, (s, q) in enumerate((('L', 1), ('R', -1))):
        if arms and arms[i] is not None:
            bend(b, 'upperarm01.' + s, 'lowerarm01.' + s, 'wrist.' + s, h2 + arms[i], (elbows or ((-.5, .5, -1), (-.5, -.5, -1)))[i])
            fist(b, s, grip[i])
    # the head goes back to the profile
    b.rotate('neck01', turn([0, 0, 1], (twist - look) * .5))
    b.rotate('neck03', turn([0, 0, 1], (twist - look) * .5) @ turn([0, 1, 0], nod - lean * .8 - tilt))
    b.hip, b.moved = h2, h2 - h
    return b


def hand(b, s):
    return (b.at('finger3-2.' + s) + b.at('finger3-3.' + s) + b.at('wrist.' + s) * .6 + b.at('finger2-2.' + s) * .8 + b.at('finger1-3.' + s) * .6) / 4


def on_head(b, v):
    """Points given round the head as it stands at rest, carried with it."""
    R, t = b.world()
    i = b.names.index('head')
    return v @ R[i].T + t[i]


def on_bone(b, name, end, along, r, wide=.016, n=20):
    """A ring round a limb, at a share `along` of the way."""
    a, c = b.at(name), b.at(end)
    p, d = a + (c - a) * along, (c - a) / np.linalg.norm(c - a)
    return lathe([(r * .9, -wide), (r * 1.12, -wide), (r * 1.2, 0), (r * 1.12, wide), (r * .9, wide)], p, d, n)


def skin(b, only=None):
    p = b.posed()[:SKIN]
    f = b.core if only is None else b.core[np.isin(b.core, np.nonzero(only)[0]).all(1)]
    return p, tri(f)


def dressed(b, long=.46, high=.69, by=.013, folds=30, fine=3, edge=True):
    """A cloth wound tight round hips and thighs: the body itself, swollen and pleated between two heights of its first pose."""
    K, rest, p = b.K, b.v[:SKIN], b.posed()[:SKIN]
    arm = np.array([n.startswith(ARM) for n in b.part])
    z = rest[:, 2] / K
    m = ((z[b.core] > long - .03).all(1)) & ((z[b.core] < high + .03).all(1)) & ~arm[b.core].any(1)
    f = b.core[m]
    u, i = np.unique(f, return_inverse=True)
    f = i.reshape(-1, 4)
    n = point_normals(p, tri(b.core))[u]
    v, q = finer(np.concatenate([p[u], rest[u], n], 1), f, fine)
    p, r, n = v[:, :3], v[:, 3:6], v[:, 6:]
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    h = r[:, 2] / K
    inside = np.clip((h - long) / .006, 0, 1) * np.clip((high - h) / .006, 0, 1)
    fan = np.arctan2(high * K - r[:, 2] + .03, .16 - r[:, 0])  # folds gathered at the front of the belt, fanning over hip and thigh
    fold = np.abs(np.sin(fan * folds + 1.5 * np.sin(r[:, 2] * 9))) ** .6
    band = np.exp(-((h - high + .022) / .016) ** 2) + (.7 * np.exp(-((h - long - .012) / .008) ** 2) if edge else 0)
    return p + n * ((by + .013 * (fold - .5) + .015 * band) * inside - .02 * (1 - inside))[:, None], tri(q)


def flap(b, long=.34, wide=.075, front=True, blow=0., seed=0):
    """The end of the cloth, hanging and forked like a fish tail."""
    s = 1 if front else -1
    u, h = np.meshgrid(np.linspace(-1, 1, 41), np.linspace(0, 1, 30))
    ph = u * 8 + .6 * np.sin(h * 3 + seed)
    at = b.at('spine05') + V([s * (.10 if front else .115), 0, .115])
    y = u * wide * (.5 + 1.1 * h ** 1.4) - .02
    P = np.stack([at[0] + s * (.03 * np.sin(np.minimum(h * 3, 1) * np.pi / 2) + .10 * blow * h ** 1.5) + .010 * np.sin(ph) + s * .35 * y * (.4 + h), at[1] + y - .06 * h, at[2] - h * long - .06 * h ** 3 * np.abs(u)], 2)
    return sheet(P)


def skirt(b, low=.07, high=.70, folds=26, flare=.05):
    """A long cloth to the ankles, for someone who stands."""
    p = b.posed()[:SKIN]
    arm = np.array([n.startswith(ARM + ('head', 'neck')) for n in b.part])
    q = p[~arm]
    foot = q[:, 2].min()
    top, a = b.at('spine05')[2] + .10, np.linspace(-np.pi, np.pi, 180, endpoint=False)
    rows = []
    for t in np.linspace(0, 1, 44):
        z = top + (foot + low - top) * t
        s = q[np.abs(q[:, 2] - z) < .03][:, :2]
        c = (s.max(0) + s.min(0)) / 2
        r = np.stack([np.cos(a), np.sin(a)], 1)
        R = (s @ r.T).max(0) - r @ c + .012 + flare * t ** 6
        R = nd.gaussian_filter1d(R, 5, mode='wrap')
        pleat = .005 * np.abs(np.sin(a * folds / 2 + 1.4 * np.sin(t * 2))) + .010 * np.exp(-((t - .03) / .025) ** 2) + .006 * np.exp(-((t - .95) / .02) ** 2)
        rows.append(np.concatenate([c + r * (R + pleat)[:, None], np.full((len(a), 1), z)], 1))
    P = np.stack(rows)
    return sheet(np.concatenate([P, P[:, :1]], 1))


def jewels(b, collar=True, arms=True, legs=True):
    """Broad collar, belt chains, arm rings and ankle rings."""
    out = []
    if collar:
        c = b.at('neck01')
        d = b.at('neck02') - c
        for r, dz, w in ((.082, -.020, .012), (.105, -.040, .012), (.126, -.062, .010)):
            t = np.linspace(0, 2 * np.pi, 30)
            fwd = b.at('jaw') - b.at('neck02')
            tw = np.arctan2(*(b.at('upperarm01.L') - b.at('upperarm01.R'))[[0, 1]] * [-1, 1])
            ring = np.stack([np.cos(t) * r * .95, np.sin(t) * r * 1.12, dz - .035 * np.cos(t) - .012 * np.cos(2 * t)], 1) @ turn([0, 0, 1], tw).T
            out.append(line(c + ring, w, 6))
    for s in 'LR':
        if arms:
            out += [on_bone(b, 'upperarm01.' + s, 'lowerarm01.' + s, .42, .050, .015), on_bone(b, 'lowerarm01.' + s, 'wrist.' + s, .90, .031, .014)]
        if legs:
            out.append(on_bone(b, 'lowerleg01.' + s, 'foot.' + s, .95, .040, .013))
    return out


def crown(b, tall=.23, kind='king', seed=0):
    """What sits on the head, given round the head at rest."""
    p = b.v[:SKIN][b.part == 'head']
    top, x = p[:, 2].max(), (p[p[:, 2] > p[:, 2].max() - .05][:, 0]).mean()
    r, z = .094 * BIG, top - .062 * BIG
    out = []
    if kind == 'crop':  # short hair with a hard edge
        t = np.linspace(0, 1, 8)
        out.append(lathe([(r * 1.04, z - .015), (r * 1.10, z)] + [(r * 1.08 * np.cos(a), z + .085 * np.sin(a)) for a in t * np.pi / 2], (x - .008, 0, 0)))
    elif kind == 'knot':
        out.append(lathe([(r * 1.04, z - .01), (r * 1.08, z + .01), (r * .96, z + .05), (r * .55, z + .083), (.03, z + .092), (.030, z + .10), (.045, z + .12), (.047, z + .15), (.030, z + .175), (.001, z + .18)], (x - .01, 0, 0)))
    elif kind == 'helmet':  # soldiers and demons: a cap with a crest of leaves
        out.append(lathe([(r * 1.04, z - .02), (r * 1.18, z - .01), (r * 1.18, z + .015), (r * 1.06, z + .02), (r * .98, z + .06), (r * .6, z + .095), (.02, z + .11)], (x - .005, 0, 0)))
        for k in range(7):
            a = -.9 + k * .42
            c = V([x - .005 + .075 * np.sin(a), 0, z + .035 + .07 * np.cos(a)])
            out.append(leaf(c, V([np.sin(a) * .9 - .25, 0, np.cos(a)]), .085, .028))
    elif kind == 'cone':  # tiers and a point
        out.append(lathe([(r * 1.05, z - .025), (r * 1.20, z - .018), (r * 1.20, z + .012), (r * 1.08, z + .018)], (x, 0, 0)))
        L, n = [(r * 1.0, z + .015)], 5
        for k in range(n):
            q, q1, h0 = r * (1 - k / n) ** .8, r * (1 - (k + 1) / n) ** .8, z + .02 + tall * k / n
            L += [(q * .98 + .006, h0), (q * 1.02 + .008, h0 + tall / n * .35), (q1 + .006, h0 + tall / n * .8)]
        out.append(lathe(L + [(.012, z + tall + .02), (.016, z + tall + .035), (.001, z + tall + .07)], (x - .01, 0, 0), n=32))
        for k in range(9):  # leaves that stand on the band
            a = -np.pi / 2 + (k - 4) * .38
            c = V([x + r * 1.17 * np.cos(a), r * 1.17 * np.sin(a), z + .008])
            out.append(leaf(c, V([.18 * np.cos(a), .18 * np.sin(a), 1]), .055, .020, V([np.cos(a), np.sin(a), 0])))
    elif kind == 'three':  # the threefold crown of the heavenly women
        out += crown(b, .16, 'cone_')
        for s in (-1, 0, 1):
            c = V([x - .01 + s * .055, -.03, z + .07])
            out.append(line([c, c + V([s * .045, 0, .09]), c + V([s * .060, 0, .17]), c + V([s * .064, 0, .25])], [.026, .024, .014, .002]))
        out.append(lathe([(r * 1.04, z - .02), (r * 1.18, z - .012), (r * 1.18, z + .015), (r, z + .02), (r * .8, z + .08), (.02, z + .10)], (x, 0, 0)))
    elif kind in ('plume', 'plume3'):  # feathers in rows (the Syam Kuk), or three tall sprays
        out.append(lathe([(r * 1.05, z - .02), (r * 1.16, z - .005), (r * 1.08, z + .02), (r * .9, z + .06), (.02, z + .10)], (x, 0, 0)))
        for q in range(4 if kind == 'plume' else 1):
            for a in np.linspace(-.85, .85, 7 if kind == 'plume' else 5):
                c = V([x + .035 * np.sin(a), -.03 - .01 * q, z + .05 + .055 * q])
                out.append(leaf(c, (np.sin(a) * (1 - .12 * q), -.2, np.cos(a)), .12 if kind == 'plume' else .26, .020))
    if kind != 'cone_':
        for s in (-1, 1):  # long ears with a drop
            e = V([x + .012, s * .078 * BIG, z - .068 * BIG])
            out.append(ball(e - [0, 0, .035], (.013, .010, .022), 7))
            out.append(ball(e, (.018, .010, .030), 7))
    return [(on_head(b, v), f) for v, f in out]


def leaf(c, d, long, wide, out=(0, -1, 0)):
    d, out = V(d, float) / np.linalg.norm(d), V(out, float)
    w = np.cross(d, out)
    w /= np.linalg.norm(w) + 1e-9
    u, h = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(0, 1, 9))
    k = np.sin(np.pi * np.clip(h, 0, 1) ** .7) ** .8 * (1 - .15 * h)
    return sheet(V(c) + d * (h * long)[..., None] + w * (u * k * wide)[..., None] + out * ((1 - u * u) * k * wide * .5)[..., None])


def eyes(b, wild=False):
    """The eyes, with the long carved lids and brows and the outlined lips of stone faces."""
    v, f, ref = b.eyes
    p = b.v[:SKIN][b.part == 'head']
    p = p[p[:, 0] > np.median(p[:, 0]) + .02]
    front = NearestNDInterpolator(p[:, 1:], p[:, 0])
    out = []
    for s in (-1, 1):
        q = v[np.sign(v[:, 1]) == s]
        c, k = q.mean(0), BIG * (1.25 if wild else 1)
        t = np.linspace(-1, 1, 15)
        for side_, h in ((1, .0085), (-1, .0070)):
            y, z = c[1] + t * .0195 * k + s * .001, c[2] + side_ * h * k * (1 - t * t) ** .75 + .0015 * k * t * s
            x = nd.gaussian_filter1d(front(y, z), 2) + .0005
            out.append(line(np.stack([x, y, z], 1), .0021 * k, 6))
        y, z = c[1] + t * .026 * k + s * .003, c[2] + (.0215 - (.006 if wild else .004) * t * t + (.006 * s * t if wild else 0)) * k
        out.append(line(np.stack([nd.gaussian_filter1d(front(y, z), 2), y, z], 1), .0024 * k * (1.15 - .6 * t * t), 6))
        out.append(ball([front(c[1], c[2]) - .001, c[1], c[2]], (.004, .0055 * k, .0055 * k), 8))
    return merge([(b.follow(v, ref), tri(f))] + [(on_head(b, a), g) for a, g in out])


def extra_arms(kind, goals, elbows=None, grip=.8, **kw):
    """Further arms for a god: the same body with its arms elsewhere, and only those arms kept."""
    out, hands = [], []
    for (l, r), e in zip(goals, elbows or [None] * len(goals)):
        b = posed(kind, arms=(l, r), elbows=e, grip=(grip, grip), **kw)
        out += [skin(b, np.array([n.startswith(ARM) for n in b.part]))] + jewels(b, False, True, False)
        hands += [hand(b, 'L'), hand(b, 'R')]
    return out, hands


# ---------- from shape to stone ----------
class Stamp:
    """A pressed shape: height, where it is, and the place of its foot point in the picture."""
    def __init__(self, z, m, ox, oz):
        self.z, self.m, self.ox, self.oz = z, m, ox, oz

    def fade(self, z0, z1, low=.3):
        """Flatter towards the foot, for animals that others walk in front of. z0, z1: pixels above the foot point."""
        y = self.oz - np.arange(self.z.shape[0])
        t = np.clip((y - z0) / (z1 - z0), 0, 1)
        return Stamp(self.z * (low + (1 - low) * t * t * (3 - 2 * t))[:, None], self.m, self.ox, self.oz)

    def flip(self):
        return Stamp(self.z[:, ::-1], self.m[:, ::-1], self.m.shape[1] - self.ox, self.oz)


def stamp(parts, size, k, deep=.016, yaw=0, soft=1.6, edge=.006, reach=.045, over=2, crisp=1.2, fine=.008):
    """parts: triangles, in metres of life; size: metres on the wall for one metre of life; k: pixels to the metre of wall."""
    v, t = merge(parts) if isinstance(parts, list) else parts
    if yaw:
        v = v @ turn([0, 0, 1], np.radians(yaw)).T
    v = v * size
    n = point_normals(v, t)
    pad, K = 5 / k, k * over
    x0, z0, x1, z1 = v[:, 0].min() - pad, v[:, 2].min() - pad, v[:, 0].max() + pad, v[:, 2].max() + pad
    w, h = np.ceil((x1 - x0) * k) / k, np.ceil((z1 - z0) * k) / k
    d, gx, gy, _, m = side(v, t, np.zeros((len(t), 3, 3), np.float32), n, K, (x0, z0, w, h))
    w = nd.gaussian_filter(m.astype(float), fine * K) + 1e-3
    gx, gy = (g + crisp * (g - nd.gaussian_filter(g * m, fine * K) / w) * m for g in (gx, gy))  # faces, folds and jewels cut deeper than life
    z = press(d, gx, gy, m, K, deep=deep, soft=soft, edge=edge, reach=reach, step=.02 * size)
    if over > 1:
        s = lambda a: a[:a.shape[0] // over * over, :a.shape[1] // over * over].reshape(a.shape[0] // over, over, a.shape[1] // over, over).mean((1, 3))
        q = s(m.astype(float))
        z, m = np.where(q > 0, s(z * m) / np.maximum(q, 1e-6), 0), q > .5
    return Stamp(z, m, -x0 * k, (z0 + h) * k)


class Wall:
    def __init__(self, wide, high, k, floor=.004):
        self.k, self.wide, self.high = k, wide, high
        self.w, self.h = round(wide * k), round(high * k)
        self.z = np.full((self.h, self.w), floor, np.float32)
        self.busy = np.zeros((self.h, self.w), bool)

    def put(self, s, x, z, base=.004, cut=.005, reach=.007, wrap=False):
        """Lay a stamp with its foot point at (x, z) metres from the left and from the foot of the wall."""
        k = self.k
        c, r = round(x * k - s.ox), round(self.h - z * k - s.oz)
        for c in (c, c - self.w, c + self.w) if wrap else (c,):
            g = 9
            a, b, e, f = max(0, r - g), min(self.h, r + s.z.shape[0] + g), max(0, c - g), min(self.w, c + s.z.shape[1] + g)
            if a >= b or e >= f:
                continue
            m, q = np.pad(s.m, g), np.pad(s.z, g)
            cutm = (slice(a - r + g, b - r + g), slice(e - c + g, f - c + g))
            far = nd.distance_transform_edt(~m) / k
            m, q, far = m[cutm], q[cutm], far[cutm]
            here = self.z[a:b, e:f]
            here -= cut * np.exp(-(far / reach) ** 2) * ~m
            here[m] = np.maximum(base + q[m], .55 * here[m] + .45 * base)
            self.busy[a:b, e:f] |= m
        return self

    def leaves(self, z0, z1, size=.045, high=.005, seed=0, only=None):
        """Ground of small curling leaves, cut deep between, as carvers fill the air behind a crowd."""
        rng, k = np.random.default_rng(seed), self.k
        Y, X = np.mgrid[0:self.h, 0:self.w] / k
        Y = self.high - Y
        shape = np.full(Y.shape, -.6, np.float32)
        # pointed leaves in overlapping rows, each a little turned, with a rib and a curled edge
        for lay in range(3):
            q = Y / (size * .62) + lay / 3
            row = np.floor(q)
            u = X / (size * .78) + .5 * (row % 2) + lay * .37
            col = np.floor(u)
            t = .55 * np.sin(row * 2.1 + col * 1.7 + lay) + .25 * np.sin(col * 3.3)
            a, b = (u - col - .5) * .78, (q - row - .42) * .62
            a, b = a * np.cos(t) - b * np.sin(t), a * np.sin(t) + b * np.cos(t)
            h = np.clip((b + .38) / .80, 0, 1)
            w = .30 * np.sin(np.pi * h ** .62) ** .9 + 1e-3
            e = np.abs(a) / w
            leaf_ = np.where((e < 1) & (h > 0) & (h < 1), .35 + .5 * np.sqrt(np.clip(1 - e ** 3, 0, 1)) - .35 * np.exp(-(a / .022) ** 2) * (h < .85) + .10 * np.cos((h * 9 - e * 3) * np.pi) + lay * .05, -.6)
            shape = np.maximum(shape, leaf_)
        shape = nd.gaussian_filter(np.maximum(shape, .0), .8)
        m = (Y > z0) & (Y < z1) if only is None else only(X, Y)
        self.z += np.where(m, high * shape, 0).astype(np.float32)
        return self

    def band(self, z, high=.02, up=.008):
        """A flat rail along the wall, with a groove at each side."""
        Y = self.high - (np.arange(self.h) + .5) / self.k
        t = np.clip(1 - np.abs(Y - z) / (high / 2), 0, 1)
        g = np.exp(-((np.abs(Y - z) - high / 2 - .004) / .004) ** 2)
        self.z = np.where((t > 0)[:, None], np.maximum(self.z, up), self.z) - (.004 * g)[:, None].astype(np.float32)
        return self


# ---------- the picture sheet the viewer reads ----------
SLOPE, LOW, SPAN = 1.5, -.03, .2  # steepest slope and the range of heights that the pictures can hold
STONE = np.array([206, 198, 180])  # what the viewer takes for bare stone; any other colour counts as paint
SHADE, HARD, BRIGHT = .22, 1.25, 1.42  # less light on the ground between the figures; stronger shade; the brightest spot against the flat wall


# The soft light on a carved wall of a pillared gallery (Angkor Wat), measured by rays in the finished model with bake.py's light, the direct sun left out. SIDES: how much
# comes from the right, right-up, up, and so on round, 1 on average. AHEAD: what share of it lies within 0, 20, ... 100 % of the half
# sphere before the wall, counted from straight ahead. Most is thrown up by the sunlit floor or comes in between the pillars.
SIDES, AHEAD = [1.40, .28, .17, .30, 1.03, 1.49, 1.44, 1.90], [0, .39, .67, .85, .955, 1]


def shade(z, k):
    """How much of that light each point of the carving gets, 1 being the flat wall: by the way it faces, by what stands in front of
    it, and with the light the stone throws about. The viewer knows the light's direction only a metre apart; here it counts for every point."""
    z = z.astype(np.float32)
    h, w = z.shape
    got = np.zeros_like(z)
    gy, gx = np.gradient(z, 1 / k)
    long = np.sqrt(1 + gx ** 2 + gy ** 2)
    ring = np.diff(AHEAD)
    for i in range(16):
        a = i * np.pi / 8
        weight = (SIDES[i // 2] if i % 2 == 0 else (SIDES[i // 2] + SIDES[(i // 2 + 1) % 8]) / 2) / 16
        steep = np.zeros_like(z)  # the steepest rise seen that way
        far, last = 1.0, None
        while far / k < .09:
            dx, dy = int(round(far * np.cos(a))), int(round(-far * np.sin(a)))
            far *= 1.22
            if (dx, dy) == last:
                continue
            last = (dx, dy)
            to = (slice(max(0, -dy), min(h, h - dy)), slice(max(0, -dx), min(w, w - dx)))
            at = (slice(max(0, dy), min(h, h + dy)), slice(max(0, dx), min(w, w + dx)))
            steep[to] = np.maximum(steep[to], (z[at] - z[to]) / (np.hypot(dx, dy) / k))
        side, open_ = -gx * np.cos(a) + gy * np.sin(a), 1 / (1 + steep ** 2)  # leaning towards that side; how far down it is open
        for b in range(5):
            u = (b + .5) / 5
            got += weight * ring[b] * np.clip((open_ - b / 5) * 5, 0, 1) * np.maximum(0, 1 + side * np.sqrt(u / (1 - u))) / long
    got /= sum(SIDES) / 8
    return np.where(got < 1, got / (1 - .4 * (1 - got)), got)  # the stone throws back about 40 %


def ground(z, k, close=False):
    """Where the ground between the figures lies: 1 there, 0 on the figures, judged against the highest and lowest within a hand's reach."""
    step = 4
    s = nd.zoom(nd.gaussian_filter(z, .006 * k), 1 / step, order=1)
    n = int(.22 * k / step) | 1
    lo, hi = (nd.gaussian_filter(f(s, n), n / 3) for f in (nd.minimum_filter, nd.maximum_filter))
    u = np.clip((s - lo) / np.maximum(hi - lo, .024), 0, 1)
    # A figure has a cut edge near by. A gentle swelling without one is the depth model's guess about bare ground.
    gy, gx = np.gradient(s, step / k)
    edge = nd.gaussian_filter(nd.percentile_filter(np.hypot(gx, gy), 92, int(.12 * k / step) | 1), .03 * k / step)
    if not close:  # the two panels photographed from close by need no such help
        u = u * (.15 + .85 * np.clip((edge - .14) / .22, 0, 1))
    u = nd.zoom(u, (z.shape[0] / u.shape[0], z.shape[1] / u.shape[1]), order=1)[:z.shape[0], :z.shape[1]]
    t = np.clip((u - .2) / .4, 0, 1)
    return 1 - t * t * (3 - 2 * t)


def rake(gx, gy, k, much=.95):
    """The form of bodies, folds and faces drawn into the soft light as if a lamp stood at the right, a little above. In the open shade of
    a gallery such gentle slopes hardly show; carvers' work was seen with lamps as well. Our choice, so that a visitor can read the carving."""
    s = -(gx * .90 - gy * .42)
    s = s - nd.gaussian_filter(s, .05 * k)
    return 1 + much * np.tanh(s * 1.5) * .62


def write(panels, out, quality=76, small=None, size=4096, paint=None, form_quality=None):
    """panels: (name, heights in metres, pixels to the metre). Writes <out>-colour.webp (alpha: soft light) and <out>-form.webp (slope
    across, slope up and height, one below the other), and tells where each panel lies. small: the same at half size, for phones."""
    from PIL import Image
    W = H = size
    form, col, info = np.full((3 * H, W), 128, np.uint8), np.zeros((H, W, 4), np.uint8), {}
    form[2 * H:] = round(-LOW / SPAN * 255)
    col[..., :3], col[..., 3] = STONE, 255
    x = y = bottom = 0
    pad, last = 10, None
    for n, z, k, *under in panels:  # a fourth value sets a panel under the one before it
        h, w = z.shape
        keep = x, y
        gy, gx = np.gradient(z.astype(float), 1 / k)
        if under:
            x, y = last
        elif x + w + 2 * pad > W:
            x, y = 0, bottom
        last = x, y + h + 2 * pad
        bottom = max(bottom, y + h + 2 * pad)
        if y + h + 2 * pad > H:
            raise SystemExit(f'the sheet is full at {n}')
        r = (slice(y, y + h + 2 * pad), slice(x, x + w + 2 * pad))
        for i, a in enumerate((gx / SLOPE * 127.5 + 127.5, -gy / SLOPE * 127.5 + 127.5, (z - LOW) / SPAN * 255)):
            form[slice(r[0].start + i * H, r[0].stop + i * H), r[1]] = np.pad(np.clip(a + .5, 0, 255), pad, mode='edge')
        light = shade(z, k) ** HARD * (1 - SHADE * ground(z, k, True)) * rake(gx, gy, k)
        col[r[0], r[1], 3] = np.pad(255 * np.clip((light / BRIGHT - .05) / .95, 0, 1), pad, mode='edge')  # the viewer dims by .05 + .95 x this
        info[n] = {'uv': [round(v, 6) for v in ((x + pad) / W, (y + pad) / H, (x + pad + w) / W, (y + pad + h) / H)], 'm': [round(w / k, 3), round(h / k, 3)]}
        print(n, info[n]['m'], f'light mean {light.mean():.2f}', flush=True)
        x, y = keep if under else (x + w + 2 * pad, y)
    print('used', bottom, 'of', H)
    for name, a in (('colour', col), ('form', form)):
        im = Image.fromarray(a)
        im.save(f'{out}-{name}.webp', quality=quality if name == 'colour' else form_quality or quality, alpha_quality=quality - 6, method=4, exact=True)
        if small:
            im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(f'{small}-{name}.webp', quality=36, alpha_quality=30, method=5, exact=True)
        print(name, os.path.getsize(f'{out}-{name}.webp') // 1024, 'KB', os.path.getsize(f'{small}-{name}.webp') // 1024 if small else '')
    return info
