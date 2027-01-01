#!/usr/bin/env python3
"""Orchids of the cloud forest, petal by petal: waqanki (Masdevallia veitchiana), its leaves, and a pink reed orchid (Epidendrum secundum, which guides at Machu Picchu call winay wayna).

    python3.13 tools/places/machu-picchu/forest_flowers.py [name ... | pack]   # writes crew-bloom.glb, -colour.webp, -form.webp; then node tools/places/pack.mjs on the .glb

What is known: both grow in the sanctuary today. The waqanki shows three broad flaming sepals joined at their feet, each drawn out into a tail, with a
bloom of tiny purple hairs over one half of the lower two; its true petals and lip are small and hide in the throat. It stands alone on a stem of 30 to
45 cm over narrow leathery leaves. Winay wayna carries a ball of small pink flowers with a fringed lip at the end of a cane. Ours: that they flowered
together on this spot about 1400, and how each single petal curls.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..')]
os.environ.setdefault('PEOPLE_WORK', os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-bloom'))
import importlib.util  # noqa: E402

_s = importlib.util.spec_from_file_location('mp_people', os.path.join(HERE, 'people.py'))
N = importlib.util.module_from_spec(_s)
_s.loader.exec_module(N)
P0 = T = getattr(N, 'P0', N)
P0.STEM = 'crew-bloom'


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def sheet(P, C, thin):
    """A closed thin body round a surface P[i, j]; C: its colours."""
    n = unit(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)))
    a, b = P.shape[:2]
    edge = np.minimum(1, np.minimum(np.arange(b), np.arange(b)[::-1]) / 1.5)[None, :, None]
    v = np.concatenate([(P + n * thin * edge).reshape(-1, 3), (P - n * thin * edge).reshape(-1, 3)])
    i, j = np.mgrid[:a - 1, :b - 1]
    q = (i * b + j).ravel()
    f = np.concatenate([np.stack([q, q + b, q + b + 1], 1), np.stack([q, q + b + 1, q + 1], 1)])
    f = np.concatenate([f, f[:, ::-1] + a * b])
    rim = np.concatenate([np.arange(b), np.arange(1, a) * b + b - 1, (a - 1) * b + np.arange(b - 2, -1, -1), np.arange(a - 2, -1, -1) * b])
    r2 = rim + a * b
    f = np.concatenate([f, np.stack([rim[:-1], rim[1:], r2[1:]], 1), np.stack([rim[:-1], r2[1:], r2[:-1]], 1)])
    c = np.concatenate([C.reshape(-1, 3), (C * .86).reshape(-1, 3)])
    e1, e2 = v[f[:len(f) // 4, 1]] - v[f[:len(f) // 4, 0]], v[f[:len(f) // 4, 2]] - v[f[:len(f) // 4, 0]]
    if (np.cross(e1, e2) * np.concatenate([n, n]).reshape(-1, 3)[f[:len(f) // 4, 0]]).sum() < 0:
        f = f[:, ::-1]
    return v, f, c


def gather(parts, name):
    v, t, c, o = [], [], [], 0
    for a, b, d in parts:
        v.append(a), t.append(b + o), c.append(d)
        o += len(a)
    return [dict(v=np.concatenate(v), t=np.concatenate(t).astype(np.int32), rgb=np.clip(np.concatenate(c), 0, 255), name=name)]


def stalk(pts, colour, n=9, m=40):
    """A round stem through points (x, y, z, r)."""
    p = np.array(pts, float)
    s = np.linspace(0, len(p) - 1, m)
    q = np.stack([np.interp(s, np.arange(len(p)), p[:, k]) for k in range(4)], 1)
    for _ in range(4):
        q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    d = unit(np.gradient(q[:, :3], axis=0))
    u = unit(np.cross(d, [.3, 1, .1]))
    w = np.cross(d, u)
    a = np.linspace(0, 2 * np.pi, n + 1)
    P = q[:, None, :3] + q[:, None, 3:] * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * w[:, None])
    C = np.broadcast_to(np.array(colour, float), P.shape) * (.9 + .15 * np.sin(s * 9))[:, None, None]
    i, j = np.mgrid[:m - 1, :n]
    k = (i * (n + 1) + j).ravel()
    f = np.concatenate([np.stack([k, k + 1, k + n + 2], 1), np.stack([k, k + n + 2, k + n + 1], 1)])
    v = P.reshape(-1, 3)
    if (np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]) * (v[f[:, 0]] - np.repeat(q[:-1, :3], n, 0).repeat(1, 0)[np.r_[:len(f)] % ((m - 1) * n)])).sum() < 0:
        f = f[:, ::-1]
    return v, f, C.reshape(-1, 3)


def sepal(a, length, wide, tail, bend, purple, seed):
    """One of the three flaming leaves of the flower. a: its direction in the face of the flower, seen from the front (x is towards the viewer)."""
    r = np.random.default_rng(seed)
    t = np.linspace(0, 1, 46)[:, None]
    u = np.linspace(-1, 1, 23)[None, :]
    long_ = np.where(t < .74, t / .74 * length, length + (t - .74) / .26 * tail)
    k = np.clip(t / .74, 0, 1)
    w = wide * (np.interp(k, [0, .12, .35, .6, .8, .92, 1], [.42, .62, .96, 1., .74, .36, .10])) * np.where(t > .74, np.interp(t, [.74, .82, 1], [1, .55, .28]), 1)
    for _ in range(3):
        w[1:-1] = (w[:-2] + 2 * w[1:-1] + w[2:]) / 4
    wave = .0011 * np.sin(7 * k * 2 + 3 * u + r.uniform(0, 6)) * np.abs(u) ** 2 * (k < 1)
    fold = .30 * wide * (np.abs(u) ** 1.7) * (1 - .55 * k) - .10 * wide * np.exp(-(u / .16) ** 2) * (k < .98)
    out = .010 * (1 - np.clip(k * 3.2, 0, 1)) ** 2 * -1 + bend * (k ** 2) + wave + fold + np.where(t > .74, (t - .74) / .26 * tail * r.uniform(-.25, .35), 0)
    side = w * u + np.where(t > .74, ((t - .74) / .26) ** 2 * tail * r.uniform(-.3, .3), 0)
    c, s = np.cos(a), np.sin(a)
    long_ = long_ + .0035
    P = np.stack([out + 0 * u, c * long_ - s * side, s * long_ + c * side], 2)
    vein = np.maximum(0, 1 - np.abs(np.mod(u * 4.5 + .5, 1) - .5) * 5) * (1 - .6 * k)
    glow = np.clip(1 - k * 1.1, 0, 1)
    C = np.array((244, 104, 14.)) * (1 - .35 * glow)[..., None] + np.array((255, 184, 48.)) * (.35 * glow)[..., None]
    C = np.broadcast_to(C, P.shape).copy()
    C += vein[..., None] * np.array((-34, -26, 2.))
    C += (np.abs(u) ** 6 * .5)[..., None] * np.array((16, 60, 10.))
    if purple:  # tiny crystalline hairs, thick on the half that lies outward
        h = np.clip((u * purple + .25) * 1.6, 0, 1) * np.clip(k * 3, 0, 1) * np.clip((1.02 - k) * 4, 0, 1) * (t < .76)
        grain = .55 + .45 * r.random(P.shape[:2])
        C = C * (1 - .62 * h * grain)[..., None] + np.array((172, 22, 104.)) * (.62 * h * grain)[..., None]
    C = np.where((t > .78)[..., None], np.array((224, 96, 26.)), C)
    return sheet(P, C, .00055)


def waqanki(seed):
    parts = [sepal(np.pi / 2, .036, .0175, .050, .010, 0, seed), sepal(-2.18, .042, .0215, .026, .004, 1, seed + 1), sepal(-.96, .042, .0215, .026, .004, -1, seed + 2)]
    a = np.linspace(0, 2 * np.pi, 19)[None, :]  # the tube behind the face
    t = np.linspace(0, 1, 9)[:, None]
    r = .0040 + .0052 * t ** 1.6
    C = np.array((226, 104, 24.)) * (1 - t)[..., None] + np.array((246, 150, 40.)) * t[..., None]
    parts.append(sheet(np.stack([-.022 + .020 * t + 0 * a, r * np.cos(a), r * np.sin(a) * 1.05], 2), np.broadcast_to(C, (9, 19, 3)).copy(), .0005))
    for y, z, l in ((-.0024, .0008, .0075), (.0024, .0008, .0075), (0, -.0022, .0085)):  # two petals, a lip
        parts.append(stalk([(-.012, y * .5, z * .5, .0010), (-.004, y, z, .0014), (-.012 + l + .004, y * 1.3, z * 1.4, .0007)], (244, 226, 200) if z > 0 else (150, 30, 50), 7, 12))
    parts.append(stalk([(-.012, 0, .001, .0016), (-.004, 0, .0022, .0014), (.000, 0, .0024, .0010)], (250, 240, 214), 8, 10))
    parts.append(stalk([(-.020, 0, 0, .0038), (-.027, 0, -.002, .0027), (-.031, 0, -.010, .0019), (-.030, 0, -.040, .0019), (-.026, 0, -.090, .0020), (-.022, 0, -.20, .0021)], (112, 124, 48), 9, 30))
    parts.append(stalk([(-.0312, 0, -.022, .0012), (-.0318, 0, -.016, .0032), (-.0312, 0, -.004, .0010)], (150, 140, 84), 9, 12))
    return gather(parts, 'waqanki')


def leaves(seed):
    """A tuft of narrow, leathery leaves with a groove down the middle."""
    r = np.random.default_rng(seed)
    parts = []
    for i in range(11):
        a, l, w, lean = i * 2.4 + r.uniform(-.3, .3), r.uniform(.13, .22), r.uniform(.010, .0145), r.uniform(.16, .62)
        t, u = np.linspace(0, 1, 26)[:, None], np.linspace(-1, 1, 11)[None, :]
        W = w * np.interp(t, [0, .25, .5, .75, .92, 1], [.20, .32, .78, 1, .62, .06])
        x = .012 + r.uniform(0, .03) + l * lean * t ** 1.7
        z = l * t * (1 - .30 * lean * t) - .02
        bow = W * .55 * np.abs(u) ** 1.4
        tw = r.uniform(-.5, .5) * t
        c, s = np.cos(a), np.sin(a)
        X, Y = x - bow * .8, W * u * np.cos(tw)
        P = np.stack([X * c - Y * s, X * s + Y * c, z + bow * .55 + W * u * np.sin(tw)], 2)
        old = r.random() < .2
        C = np.array((92, 122, 40.) if not old else (140, 126, 52.)) * (.75 + .35 * t)[..., None]
        C = np.broadcast_to(C, P.shape) * (1 - .28 * np.exp(-(u / .10) ** 2) + .05 * np.sin(u * 22))[..., None] * r.uniform(.85, 1.12)
        C = C + (np.clip(t - .93, 0, 1) * 6)[..., None] * np.array((50, 10, -10.))
        parts.append(sheet(P, C, .0010))
    return gather(parts, 'leaves')


def winay(seed):
    """The flower ball of winay wayna: small pink stars, each with a fringed lip."""
    r = np.random.default_rng(seed)
    parts = []
    for i in range(19):
        h = 1 - 1.25 * (i + .5) / 19
        a = i * 2.39996
        d = np.array([np.sqrt(1 - h * h) * np.cos(a), np.sqrt(1 - h * h) * np.sin(a), h])
        u = unit(np.cross(d, [0, 0, 1.] if abs(h) < .95 else [1., 0, 0]))
        w = np.cross(u, d)
        size, bud = .0125 * r.uniform(.85, 1.1), h > .86
        at = d * (.026 + .004 * r.random())
        tone = np.array((214, 62, 134.)) * r.uniform(.9, 1.1) + r.uniform(-10, 10, 3)
        parts.append(stalk([(0, 0, -.012, .0011), tuple(at * .5) + (.0010,), tuple(at) + (.0012,)], (176, 96, 110), 4, 5))
        n = 5
        for k in range(n + 1):
            lip = k == n
            q = 2 * np.pi * k / n + .63 if not lip else -np.pi / 2
            t, s = np.linspace(0, 1, 6)[:, None], np.linspace(-1, 1, 5)[None, :]
            W = size * (.30 if not lip else .46) * np.interp(t, [0, .3, .65, .9, 1], [.35, .8, 1, .6, .12] if not lip else [.3, .35, .9, 1, .8])
            L = size * t * (1 if not lip else .72)
            if lip:
                L = L * (1 + .10 * np.sin(s * 14) * t)
            up = (size * (.55 * t - .55 * t * t) if not bud else size * 1.1 * t) + size * .18 * np.abs(s) ** 2 * t + (.0022 if lip else 0)
            L = L * (.35 if bud else 1)
            p = at[None, None] + d[None, None] * up[..., None] + (np.cos(q) * u + np.sin(q) * w)[None, None] * L[..., None] + (-np.sin(q) * u + np.cos(q) * w)[None, None] * (W * s)[..., None]
            C = tone * (.82 + .3 * t)[..., None] * (1 - .12 * np.exp(-(s / .2) ** 2))[..., None]
            if lip:
                C = C * (1 - np.clip(1 - t * 2.2, 0, 1))[..., None] + np.array((250, 214, 96.)) * np.clip(1 - t * 2.2, 0, 1)[..., None]
            parts.append(sheet(p, np.broadcast_to(C, p.shape).copy(), .00035))
        parts.append(stalk([tuple(at) + (.0016,), tuple(at + d * .0035) + (.0018,), tuple(at + d * .0052) + (.0010,)], (240, 170, 200), 5, 5))
    return gather(parts, 'winay')


BLOOMS = {'waqanki': lambda: waqanki(3), 'waqanki2': lambda: waqanki(11), 'leaves': lambda: leaves(5), 'winay': lambda: winay(7)}
P0.LOW.update(waqanki=2600, leaves=1300, winay=4200)
PEOPLE = {n: dict(beast=True) for n in BLOOMS}
P0.PEOPLE, P0.build = PEOPLE, lambda name, who: BLOOMS[name]()

if __name__ == '__main__':
    P0.main(sys.argv[1:])
