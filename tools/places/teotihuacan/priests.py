#!/usr/bin/env python3
"""Two people who serve the old god of fire on top of the Pyramid of the Sun, about 500 CE.

    python3.13 tools/places/teotihuacan/priests.py [name ... | pack]   # writes crew-priests.glb, -colour.webp, -form.webp; then node tools/places/pack.mjs on the .glb

What is known: the sowing priests on the wall of Room 2 in Tepantitla wear great headdresses of feathers, rich cloth and jewels, carry a bag in one hand and
scatter with the other. Green stone was the precious stone of the city. What is ours: that such people stood here, their faces, the cut and the colours
of the cloth, and every measure. They are nobody's portrait.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..')]
os.environ.setdefault('PEOPLE_WORK', os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-priests'))
import settlers as S  # noqa: E402

N, P0, tube, rough = S.N, S.P0, S.tube, S.rough
T = P0
P0.STEM = 'crew-priests'
GREEN, DEEP, RED, OCHRE, PALE, BLUE, STONE = (44, 112, 74), (22, 70, 56), (156, 46, 34), (208, 152, 60), (232, 222, 198), (58, 116, 128), (96, 150, 122)


def joined(list_, name):
    v, t, c, n = [], [], [], 0
    for p in list_:
        v.append(p['v']), t.append(p['t'] + n), c.append(p['rgb'])
        n += len(p['v'])
    return dict(v=np.concatenate(v), t=np.concatenate(t), rgb=np.concatenate(c), name=name)


def feather(foot, way, out, long, wide, rgb, tip, droop=.25, seed=0):
    """One plume: a thin leaf with a quill, whose end bends over. way: where it grows, out: the side it shows."""
    nu, nv = 13, 40
    q = np.random.default_rng(seed)
    way, out = np.array(way, float) / np.linalg.norm(way), np.array(out, float) / np.linalg.norm(out)
    side = np.cross(out, way)
    side /= np.linalg.norm(side)
    out = np.cross(way, side)
    h, u = np.meshgrid(np.linspace(0, 1, nv), np.linspace(-1, 1, nu), indexing='ij')
    half = wide * np.clip(h / .12, .16, 1) ** .7 * np.sqrt(np.clip(1 - np.clip((h - .80) / .20, 0, 1) ** 2, .0, 1)) + .0006
    lean = q.normal() * .02
    barb = .0014 * np.sin((h * long - np.abs(u) * half * .8) / .0052 * np.pi)
    mid = foot + way * (h * long)[..., None] * (1 - .10 * h[..., None]) + out * (droop * long * h ** 2.4)[..., None] - np.array([0, 0, 1.]) * (droop * .55 * long * h ** 3)[..., None]
    top = mid + side * (u * half + lean * h)[..., None] + out * (.0022 + .10 * half * (1 - u ** 2) + barb + .0030 * np.exp(-(u / .10) ** 2))[..., None]
    low = mid + side * (u * half + lean * h)[..., None] - out * .0016 * np.ones_like(h)[..., None]
    v = np.concatenate([top.reshape(-1, 3), low.reshape(-1, 3)])
    i = (np.arange(nu - 1) + np.arange(nv - 1)[:, None] * nu).ravel()
    m = nu * nv
    a = np.concatenate([np.stack([i, i + 1, i + nu + 1], 1), np.stack([i, i + nu + 1, i + nu], 1)])
    edge = np.concatenate([np.arange(nu), np.arange(1, nv) * nu + nu - 1, (nv - 1) * nu + np.arange(nu - 2, -1, -1), np.arange(nv - 2, 0, -1) * nu])
    j = np.roll(edge, -1)
    t = np.concatenate([a, a[:, ::-1] + m, np.stack([edge, edge + m, j + m], 1), np.stack([edge, j + m, j], 1)])
    A, B, C = v[t[0, 0]], v[t[0, 1]], v[t[0, 2]]
    if np.cross(B - A, C - A) @ out < 0:
        t = t[:, ::-1]
    c = np.array(rgb, float) * (.80 + .28 * (.5 + .5 * np.sin((h * long - np.abs(u) * half * .8) / .0052 * np.pi)))[..., None] * q.uniform(.86, 1.1)
    k = np.clip((h - .80) / .05, 0, 1)[..., None]
    c = c * (1 - k) + np.array(tip, float) * k
    c = np.where((np.abs(u) < .09)[..., None], np.array(PALE, float) * .8, c)
    return dict(v=v, t=t, rgb=np.concatenate([c.reshape(-1, 3), c.reshape(-1, 3) * .8]), name='feather')


def beads(line, r, rgb, name, every=None):
    """Beads strung along a closed line."""
    p = np.concatenate([line, line[:1]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    n = int(s[-1] / (r * 2.05))
    out = []
    for k in range(n):
        at = [np.interp(s[-1] * k / n, s, p[:, i]) for i in range(3)]
        big = every and k % every == 0
        out.append(rough(at, (r * (1.25 if big else 1),) * 3, PALE if big else rgb, k, name))
    return joined(out, name)


def crown(top, turn, spec):
    """A headdress: a stiff band round the brow with discs of green stone, a mask of red cloth, and a fan of plumes that stands up behind it."""
    out, (cx, cy, cz) = [], top
    a = np.linspace(0, 2 * np.pi, 121)
    nv = 26
    h = np.linspace(0, 1, nv)
    A, H = np.meshgrid(a, h)
    rx, ry = .108, .092
    roll = .010 * np.exp(-((H - .06) / .07) ** 2) + .010 * np.exp(-((H - .94) / .07) ** 2) + .0014 * np.sin(A * 60) * (np.abs(H - .5) < .34)
    q = np.stack([cx + np.cos(A) * (rx + roll + .012 * H), cy + np.sin(A) * (ry + roll + .012 * H), cz + H * .085 + .018 * np.cos(A) * H], 2)
    c = np.where(((H < .13) | (H > .87))[..., None], np.array(spec['edge'], float), np.array(spec['band'], float))
    step_ = (np.abs(((A * 9 / np.pi) % 1) - .5) * 2 < np.floor(H * 6) / 6) & (H > .16) & (H < .84)
    c = np.where(step_[..., None], np.array(spec['step'], float), c)
    n = 121
    i = (np.arange(n - 1) + np.arange(nv - 1)[:, None] * n).ravel()
    t = np.concatenate([np.stack([i, i + 1, i + n + 1], 1), np.stack([i, i + n + 1, i + n], 1)])
    inner = q - np.stack([np.cos(A), np.sin(A), 0 * A], 2) * .016
    v = np.concatenate([q.reshape(-1, 3), inner.reshape(-1, 3)])
    m = n * nv
    e = (nv - 1) * n + np.arange(n - 1)
    f = np.arange(n - 1)
    t = np.concatenate([t, t[:, ::-1] + m, np.stack([e, e + 1, e + 1 + m], 1), np.stack([e, e + 1 + m, e + m], 1), np.stack([f + 1, f, f + m], 1), np.stack([f + 1, f + m, f + 1 + m], 1)])
    out.append(dict(v=v, t=t, rgb=np.concatenate([c.reshape(-1, 3), c.reshape(-1, 3) * .7]), name='band'))
    # plumes: long green ones, and before them two short rows
    F = []
    for row, (count, reach, long, wide, rgb, tip, back, up, droop) in enumerate(spec['rows']):
        for k in range(count):
            w = np.radians(np.linspace(-reach, reach, count)[k])
            way = np.array([-back, np.sin(w), np.cos(w)])
            foot = np.array([cx - .045 + .020 * row, cy + np.sin(w) * .074, cz + .045 + up + np.cos(w) * .030])
            F.append(feather(foot, way, (1, 0, .12), long * (1 - .12 * (w / 1.9) ** 2), wide, rgb[k % len(rgb)], tip, droop, seed=k + 60 * row))
    out.append(joined(F, 'plumes'))
    # three discs of green stone at the front
    for w in (-.62, 0, .62):
        r = np.linspace(0, 1, 9)
        g = np.linspace(0, 2 * np.pi, 41)
        R, G = np.meshgrid(r, g, indexing='ij')
        rad, high = .026 * R, np.where(R < .42, .012, np.where(R < .5, .006, .010)) * np.sqrt(np.clip(1.02 - R ** 6, 0, 1))
        d, s_ = np.array([np.cos(w), np.sin(w), 0]), np.array([-np.sin(w), np.cos(w), 0])
        base = np.array([cx + np.cos(w) * (rx + .010), cy + np.sin(w) * (ry + .010), cz + .050])
        v = base + d * high[..., None] + s_ * (rad * np.cos(G))[..., None] + np.array([0, 0, 1.]) * (rad * np.sin(G))[..., None]
        i = (np.arange(40) + np.arange(8)[:, None] * 41).ravel()
        t = np.concatenate([np.stack([i, i + 41, i + 42], 1), np.stack([i, i + 42, i + 1], 1)])
        col = np.where((R < .42)[..., None], np.array(RED, float), np.array(STONE, float))
        out.append(dict(v=v.reshape(-1, 3), t=t, rgb=col.reshape(-1, 3), name='disc'))
    return out


def build(name, who):
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    parts, B = S.make(name, who), N.make_body(who)
    end = N.pose(B, who, 1.)
    P, inner = end.posed(), (B.faces < N.INNER).all(1)
    drop = np.array([0, 0, P[np.unique(B.faces[inner]), 2].min()])
    P = P - drop
    head = P[np.unique(B.faces[inner])]
    neck = end.at('neck01') - drop
    skull = head[(head[:, 2] > head[:, 2].max() - .10)]
    high = head[:, 2].max()
    cx, cy = (skull[:, 0].max() + skull[:, 0].min()) / 2, (skull[:, 1].max() + skull[:, 1].min()) / 2
    parts += crown((cx, cy, high - .078), 0, who['crown'])
    fist = {s: (end.at('finger3-2.' + s) + end.at('finger3-3.' + s) + end.at('wrist.' + s) * .6 + end.at('finger2-2.' + s) * .8 + end.at('finger1-3.' + s) * .6) / 4 - drop for s in 'LR'}
    print(name, 'fists', {s: q.round(2) for s, q in fist.items()}, 'neck', neck.round(2), 'top', round(high, 2), flush=True)
    # strings of green stone over the cloth
    tops = [p['surf'][:2] if p.get('kind') == 'cloth' else (p['v'], p['t']) for p in parts if p.get('name') in ('top', 'tunic', 'shawl')]
    skin = [(P, np.concatenate([B.faces[inner][:, [0, 1, 2]], B.faces[inner][:, [0, 2, 3]]]))]
    trees = [BVHTree.FromPolygons([tuple(q) for q in v], [tuple(int(i) for i in f) for f in t]) for v, t in tops + skin]
    c = neck + [.0, 0, -.02]
    for k, (deep, r) in enumerate(who['strings']):
        line = []
        for a in np.linspace(0, 2 * np.pi, 160, endpoint=False):
            fall = .02 + deep * (.5 + .5 * np.cos(a)) ** 1.3
            d = np.array([np.cos(a), np.sin(a), 0])
            wide = .085 + .035 * k + .03 * abs(np.sin(a))
            want = c + d * wide
            best = -1
            for tr in trees:  # from above, down on the shoulders and the breast
                hit = tr.ray_cast(Vector((c[0] + d[0] * (wide + fall * .55 * max(np.cos(a), 0)), c[1] + d[1] * wide * (1 - .25 * max(np.cos(a), 0)), c[2] + .035)), Vector((0, 0, -1)), .6)
                if hit[0] is not None and hit[0][2] > best:
                    best, want = hit[0][2], np.array(hit[0]) + np.array(hit[1]) * r * (.9 if hit[1][2] > 0 else -.9)
            line.append(want)
        from scipy.ndimage import gaussian_filter1d
        line = gaussian_filter1d(np.array(line), 2.5, axis=0, mode='wrap')
        parts.append(beads(line, r, STONE if k % 2 == 0 else (52, 112, 92), 'beads', 9))
    if who.get('bag'):  # a small bag for resin, with a red band and a fringe
        at = fist['L'] + [.0, .0, -.17]
        g = np.linspace(0, 2 * np.pi, 61)
        h = np.linspace(0, 1, 40)
        G, H = np.meshgrid(g, h)
        w = np.sin(np.clip(H * 1.06, 0, 1) * np.pi * .5) ** .5 * (1 - .22 * np.clip((H - .7) / .3, 0, 1))
        pl = 1 + .035 * np.sin(G * 11) * H
        v = np.stack([at[0] + np.cos(G) * .024 * w * pl, at[1] + np.sin(G) * .062 * w * pl, at[2] + (H - .62) * .15], 2)
        col = np.where(((H > .62) & (H < .80))[..., None], np.array(RED, float), np.array(PALE, float))
        col = np.where((((H > .35) & (H < .50)) & (np.abs(((G * 5 / np.pi) % 1) - .5) < .25))[..., None], np.array(BLUE, float), col)
        i = (np.arange(60) + np.arange(39)[:, None] * 61).ravel()
        t = np.concatenate([np.stack([i, i + 1, i + 62], 1), np.stack([i, i + 62, i + 61], 1)])
        parts.append(dict(v=v.reshape(-1, 3), t=t, rgb=col.reshape(-1, 3), name='bag'))
        for s in (-1, 1):
            parts.append(tube([fist['L'] + [.0, s * .006, .012], fist['L'] + [.004, s * .030, -.04], at + [0, s * .048, .055]], .0042, RED, 'strap', 8))
        parts.append(joined([tube([at + [.0, y, -.082], at + [.004, y * 1.06, -.105], at + [0, y * 1.1, -.135]], [.004, .004, .0055], OCHRE if k % 2 else RED, 'fringe', 6) for k, y in enumerate(np.linspace(-.040, .040, 9))], 'fringe'))
    return parts


P0.LOW.update(band=700, plumes=5200, disc=120, beads=1500, bag=420, strap=90, fringe=300)
P0.FINE.update(plumes=1.15, band=1.4)
A = dict(N.BASE, spools=True)
TALL = [(17, 104, .56, .026, [GREEN, DEEP], (30, 92, 104), .34, .0, .30), (15, 100, .27, .021, [RED, OCHRE], PALE, .22, .0, .16), (15, 98, .15, .015, [PALE, BLUE], RED, .10, .0, .08)]
LOWER = [(13, 92, .36, .024, [OCHRE, RED], DEEP, .30, .0, .26), (13, 90, .18, .017, [GREEN, PALE], RED, .14, .0, .10)]
PEOPLE = {
    'priest': dict(A, sex='male', age=.86, build=(-.25, -.2), skin='skin_old_asian_male.jpg', tall=1.62, dress='tunic', long=1.12, wide=.42, tunic=(232, 222, 198), tstripe=RED, trim=RED, arms={'L': ((.10, .09, -.25), (.27, .24, 1.02)), 'R': ((.22, -.07, -.10), (.55, -.15, 1.16))}, palm={'L': (0, -1, 0), 'R': (.2, .1, -1)}, grip={'L': .9, 'R': .22}, bag=True, seed=41, nod=.05,
                   hair=(120, 114, 108), tan=(.62, .47, .38), locks=dict(long=.040, curl=.2, trim=.044, nape=-.076), strings=[(.05, .0105), (.12, .0125)], crown=dict(band=RED, edge=OCHRE, step=PALE, rows=TALL),
                   face=N.face(head__age_incr=.5, head__rectangular=.4, nose__hump_incr=.8, cheek__volume_decr=.5, cheek__bones_incr=.7)),
    'keeper': dict(A, sex='female', age=.42, build=(-.05, .1), skin='skin_middleage_asian_female.jpg', tall=1.53, dress='tunic', long=1.06, wide=.40, tunic=(160, 62, 46), tstripe=OCHRE, trim=PALE, arms=N.HOLD, palm=N.CUP, grip={'L': .3, 'R': .3}, carry='bowl', seed=42, nod=.08, comb=dict(wave=.03), knot=.0,
                   tan=(.68, .53, .43), strings=[(.05, .0095), (.10, .0105)], crown=dict(band=BLUE, edge=PALE, step=OCHRE, rows=LOWER), face=N.face(head__oval=.5, nose__hump_incr=.5, cheek__bones_incr=.5)),
}
P0.PEOPLE, P0.build = PEOPLE, build

if __name__ == '__main__':
    P0.main(sys.argv[1:])
