#!/usr/bin/env python3
"""A column of the garden court, after Mau 1896, p. 31: brick under white stucco, fluted over its whole length, without a plinth;
above it a band with coloured relief and a red fillet, eight white acanthus leaves round a blue core, eight narrow volutes that
meet at the corners, and an abacus with an egg moulding between two yellow strips and a leaf in the middle of each side.
Mau gives no measurements of the capital: its proportions, the pattern of the band and the cut of the leaves are ours.

parts() returns {name: (v, f)} in metres, the axis on x = y = 0 and the foot at z = 0. The names are the surfaces.
"""
import numpy as np

FOOT, NECK, TOP = .22, 3.86, 4.55
FLUTES = 24


class Mesh:
    def __init__(self):
        self.v, self.f, self.n = [], [], 0

    def grid(self, p, wrap=False, flip=False):
        """p: rows x columns x 3."""
        r, c = p.shape[:2]
        i = np.arange((r - 1) * c).reshape(r - 1, c)
        if not wrap:
            i = i[:, :-1]
        j = i // c * c + (i + 1) % c
        q = np.stack([i, j, j + c, i + c], -1).reshape(-1, 4)
        self.v.append(p.reshape(-1, 3)); self.f.append((q[:, ::-1] if flip else q) + self.n); self.n += r * c
        return self

    def done(self):
        return np.concatenate(self.v), np.concatenate(self.f)


def around(profile, n, wave=None):
    """A turned shape. profile: (r, z) from the foot up. wave(angle, z) scales the radius."""
    a = np.arange(n) / n * 2 * np.pi
    r, z = np.array(profile, float).T
    R = r[:, None] * (wave(a[None], z[:, None]) if wave else 1)
    return np.stack([np.cos(a) * R, np.sin(a) * R, np.broadcast_to(z[:, None], (len(z), n))], -1)


def flute(a, z):
    """Hollow channels with a narrow flat between them; they round off at both ends."""
    u = (a * FLUTES / (2 * np.pi)) % 1
    hollow = np.sqrt(np.clip(1 - ((u - .5) / .40) ** 2, 0, 1))
    ends = np.clip(np.minimum(z - FOOT - .02, NECK - .05 - z) / .05, 0, 1)
    ends = np.sqrt(np.clip(1 - (1 - ends) ** 2, 0, 1))
    return 1 - .075 * hollow * ends


def leaf(high, wide, out, lobes=4, rows=26, cols=15, r0=.205):
    """One acanthus leaf, growing up the bell and rolling over at the tip. Local: x outward, y across, z up."""
    t, u = np.linspace(0, 1, rows)[:, None], np.linspace(-1, 1, cols)[None]
    env = wide * (.62 + .55 * np.sin(np.pi * np.clip(t * 1.02, 0, 1) ** .8)) * np.sqrt(np.clip(1 - t ** 5, 0, 1))
    saw = (t * lobes) % 1
    notch = .56 + .44 * np.sin(np.pi * saw ** .8) ** .7          # the edge is cut into rounded lobes
    y = u * env * (notch * np.abs(u) + 1 - np.abs(u))
    bend = np.where(t < .72, 0, (t - .72) / .28)
    x = r0 + .030 * t + out * np.clip(t, 0, 1) ** 2.6 + .018 * np.sin(np.pi * bend) * out / .1
    z = high * (t - .34 * bend ** 1.7)
    rib = .013 * np.exp(-(u / .09) ** 2) * (1 - .6 * t)
    veins = .0085 * np.cos(2 * np.pi * (t * lobes - .25 - np.abs(u) * .9)) * np.minimum(1, np.abs(u) * 3) * (1 - np.abs(u) ** 6)
    cup = -.014 * np.abs(u) ** 2 * (1 - t)
    x = x + rib + veins + cup - (.012 + .02 * bend) * (np.abs(u) > .985)
    return np.stack([np.broadcast_to(x, y.shape), y, np.broadcast_to(z, y.shape)], -1)


def turned(p, a):
    c, s = np.cos(a), np.sin(a)
    return np.stack([p[..., 0] * c - p[..., 1] * s, p[..., 0] * s + p[..., 1] * c, p[..., 2]], -1)


def ribbon(path, side, width, thick):
    """A flat band along a path: rows of a closed oblong section."""
    p = np.asarray(path, float)
    t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]
    s = np.broadcast_to(np.asarray(side, float), p.shape)
    n = np.cross(t, s); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9
    w, h = np.broadcast_to(width, len(p))[:, None], np.broadcast_to(thick, len(p))[:, None]
    ring = [(-1, -1), (-.55, -1.25), (0, -.7), (.55, -1.25), (1, -1), (1, 1), (0, 1), (-1, 1)]
    return np.stack([p + s * w * a / 2 + n * h * b / 2 for a, b in ring], 1)


def parts(fine=1.):
    P = {}
    k = lambda n: max(4, int(n * fine))
    # shaft: 24 hollow flutes, a slight swelling, a simple rounded foot of stucco
    zz = np.concatenate([[FOOT, FOOT + .01, FOOT + .02], FOOT + .025 + .055 * np.linspace(0, 1, k(6)), np.linspace(FOOT + .3, NECK - .2, k(14)), NECK - .105 + .055 * np.linspace(0, 1, k(6)), [NECK - .02, NECK]])
    s = (zz - FOOT) / (NECK - FOOT)
    rr = .262 - .046 * s ** 1.5 + .004 * np.sin(np.pi * s)
    m = Mesh().grid(around(np.stack([rr, zz], 1), FLUTES * k(9), flute), True)
    foot = [(.30, 0), (.330, .006), (.344, .026), (.345, .046), (.336, .066), (.318, .074), (.314, .080), (.296, .088), (.288, .100), (.288, .114), (.294, .126), (.306, .134), (.315, .150), (.314, .166), (.300, .180), (.282, .186), (.272, .194), (.264, .208), (.262, .222)]
    P['stucco'] = m.grid(around(foot, k(56)), True)
    # the band with relief: a running scroll between two beads
    z0 = NECK
    n = k(20) * 12
    a = np.arange(n) / n * 2 * np.pi
    b = np.linspace(0, 1, k(13))
    A, B = np.meshgrid(a, b)
    w = 12 * A
    scroll = np.exp(-((B - .5 - .24 * np.sin(w)) / .085) ** 2) + .8 * np.exp(-(((w / np.pi - .5) % 1 - .5) / .20) ** 2 - ((B - .5 + .16 * np.sign(np.sin(w))) / .13) ** 2)
    bead = np.exp(-((B - .05) / .05) ** 2) + np.exp(-((B - .95) / .05) ** 2)
    R = .219 + .015 * np.clip(scroll, 0, 1) + .010 * bead
    band = np.stack([np.cos(A) * R, np.sin(A) * R, z0 + .115 * B], -1)
    under = np.stack([np.cos(a) * .18, np.sin(a) * .18, 0 * a + z0], -1)          # closed below, or the sky shows over the flutes
    P['relief'] = Mesh().grid(np.concatenate([under[None], band]), True)
    P['red'] = Mesh().grid(around([(.219, z0 + .115), (.236, z0 + .118), (.240, z0 + .128), (.236, z0 + .138), (.205, z0 + .142)], k(56)), True)
    zc = z0 + .142
    P['blue'] = Mesh().grid(around([(.205, zc), (.208, zc + .12), (.222, zc + .26), (.250, zc + .36), (.285, zc + .425)], k(48)), True)
    # eight acanthus leaves: four broad ones to the sides, four taller to the corners
    L = Mesh()
    for i in range(8):
        big = i % 2
        p = leaf(.36 if big else .285, .092 if big else .098, .150 if big else .105, 5 if big else 4, k(26), k(15))
        for back in (0, 1):
            q = p.copy()
            q[..., 0] -= .010 * back
            L.grid(turned(q + [0, 0, zc], i * np.pi / 4), flip=bool(back))
    P['leaves'] = L
    # eight narrow volutes, two under each corner of the abacus
    V = Mesh()
    for i in range(4):
        c = i * np.pi / 2 + np.pi / 4
        for q in (-1, 1):
            t = np.linspace(0, 1, k(34))
            up = np.clip(t / .45, 0, 1); roll = np.clip((t - .45) / .55, 0, 1)
            r = .222 + .125 * up ** 1.7
            h = zc + .17 + .225 * np.sin(up * np.pi / 2)
            rad = .036 * (1 - .78 * roll)
            r = np.where(roll > 0, .347 + .012 + rad * np.sin(roll * 2.9 * np.pi), r)
            h = np.where(roll > 0, zc + .395 - .036 + rad * np.cos(roll * 2.9 * np.pi), h)
            off = q * (.075 * (1 - up) + .021)
            path = np.stack([r, off, h], 1)
            V.grid(turned(ribbon(path, [0, 1, 0], .034 - .010 * roll, .011), c), True)
    P['volutes'] = V
    # abacus: hollow sides, cut corners
    def square(r, d):          # outline at size r (half width) with hollow depth d
        out = []
        for i in range(4):
            u = np.linspace(-.90, .90, k(22))
            out.append(turned(np.stack([r - d * (1 - (u / .90) ** 2), u * r, 0 * u], -1), i * np.pi / 2))
        return np.concatenate(out)
    za = TOP - .125
    rows = lambda q: np.stack([square(r, d) + [0, 0, z] for r, d, z in q])
    P['yellow'] = Mesh().grid(rows([(.20, .0, za), (.312, .052, za), (.318, .052, za + .006), (.318, .052, za + .028), (.312, .052, za + .032)]), True) \
        .grid(rows([(.330, .052, za + .086), (.348, .052, za + .090), (.352, .052, za + .096), (.352, .052, za + .120), (.346, .052, za + .125), (.20, .0, za + .125)]), True)
    q = [(.312 + .020 * np.sin(t * np.pi / 2) + 0 * t, .052, za + .032 + .054 * t) for t in np.linspace(0, 1, k(8))]
    G = rows(q)
    n = G.shape[1]
    u = np.arange(n) / n
    side = (u * 4) % 1
    egg = (side * 9) % 1
    t = np.linspace(0, 1, len(G))[:, None]
    bulge = .013 * np.sqrt(np.clip(1 - ((egg[None] - .5) / .36) ** 2 - ((t - .55) / .62) ** 2, 0, 1)) - .006 * (np.abs(egg[None] - .5) > .40)
    way = G[..., :2] / np.linalg.norm(G[..., :2], axis=-1)[..., None]
    G[..., :2] += way * bulge[..., None]
    P['ovoli'] = Mesh().grid(G, True)
    F = Mesh()         # the leaf in the middle of each side
    for i in range(4):
        p = leaf(.120, .055, .035, 3, k(16), k(11), r0=.274)
        F.grid(turned(p + [0, 0, za - .006], i * np.pi / 2))
    P['green'] = F
    return {a: b.done() for a, b in P.items()}


def lighter(path):
    """The same capital with fewer points, for the other columns of the court: model.mjs reads it."""
    import json
    as_ = {'leaves': 'stucco', 'volutes': 'stucco', 'ovoli': 'stucco', 'green': 'stucco', 'relief': 'red', 'red': 'red', 'blue': 'blue', 'yellow': 'yellow'}
    out = {}
    for k, (v, f) in parts(.42).items():
        if k in as_:
            o = out.setdefault(as_[k], {'p': [], 'n': [], 'i': []})
            a = v[f]                                                    # smooth corners, from the faces round each point
            n = np.cross(a[:, 2] - a[:, 0], a[:, 3] - a[:, 1])
            N = np.zeros_like(v)
            for c in range(4):
                np.add.at(N, f[:, c], n)
            N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12
            at = len(o['p']) // 3
            o['p'] += np.round(v, 3).ravel().tolist(); o['n'] += np.round(N, 2).ravel().tolist()
            o['i'] += (np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]) + at).ravel().tolist()
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump({'_doc': 'Written by tools/places/vettii/film/column.py. Do not edit.', **out}, fh, separators=(',', ':'))
    print({k: len(o['i']) // 3 for k, o in out.items()}, 'triangles')


if __name__ == '__main__':
    import sys
    lighter(sys.argv[1])
