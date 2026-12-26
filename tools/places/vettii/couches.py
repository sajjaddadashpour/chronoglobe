#!/usr/bin/env python3
"""The covers of the dining couches: a woven spread that falls over the mattress, and stuffed cushions for the left arm.

    python3 tools/places/vettii/couches.py WORK      # writes WORK/couch.npz and couch-short.npz; sculptures.py packs them

The spread is laid by Blender's cloth solver (pip install bpy). The wooden frame below is built in model.mjs. No cloth
survived in this house: the bands and colours follow the striped covers and cushions in Pompeian paintings of dinners.
The couch lies along x, its table side at -y; the mattress stands on the frame at z .50.
"""
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import drape  # noqa: E402

LINEN, WINE, SEA, OCHRE, ROSE, NIGHT = (255, 255, 255), (118, 30, 40), (58, 104, 110), (196, 140, 52), (176, 84, 76), (44, 46, 74)
TOP = .67


def sheet(nx, ny):
    k = np.arange((nx + 1) * (ny + 1)).reshape(ny + 1, nx + 1)
    return np.stack([k[:-1, :-1], k[:-1, 1:], k[1:, 1:], k[1:, :-1]], -1).reshape(-1, 4)


def settle(v, f, frames, gap=.004, floor=(), mass=.3, bend=.4, stiff=14):
    """Let one piece fall on what lies below it."""
    drape.wipe()
    s = bpy.context.scene
    for a, b in floor:
        o = drape.thing('below', a, b)
        o.modifiers.new('hit', 'COLLISION')
        o.collision.thickness_outer, o.collision.cloth_friction = gap, 30
    g = drape.thing('cloth', v, f)
    m = g.modifiers.new('cloth', 'CLOTH')
    c, h = m.settings, m.collision_settings
    c.quality, c.mass, c.air_damping = 7, mass, 3
    c.tension_stiffness = c.compression_stiffness = stiff
    c.shear_stiffness, c.bending_stiffness = stiff * .4, bend
    c.tension_damping = c.compression_damping = 8
    h.use_collision, h.collision_quality, h.distance_min = True, 4, gap
    h.use_self_collision, h.self_distance_min = True, gap
    m.point_cache.frame_end = frames
    s.frame_end = frames
    for t in range(1, frames + 1):
        s.frame_set(t)
    return drape.points(g)


def mattress(L, D, n=(60, 26)):
    """Stuffed wool: round at the edges, a little hollow where people lie."""
    nx, ny = n
    v, f, k = [], [], 0
    U, V = np.meshgrid(np.linspace(-1, 1, nx + 1), np.linspace(-1, 1, ny + 1))
    x, y = U * L / 2, V * D / 2
    e = 1 - np.minimum(1, np.maximum(0, np.hypot(np.maximum(0, np.abs(x) - L / 2 + .07), np.maximum(0, np.abs(y) - D / 2 + .07)) / .07)) ** 2
    z = .56 + (TOP - .56) * np.sqrt(np.clip(e, 0, 1)) - .012 * (np.cos(U * np.pi * 3) * .5 + .5) * (1 - V ** 2)
    top = np.stack([x, y, z], -1).reshape(-1, 3)
    v.append(top); f.append(sheet(nx, ny)); k = len(top)
    ring = np.concatenate([np.arange(nx + 1), (np.arange(1, ny + 1)) * (nx + 1) + nx, ny * (nx + 1) + np.arange(nx - 1, -1, -1), np.arange(ny - 1, 0, -1) * (nx + 1)])
    low = top[ring] * [1, 1, 0] + [0, 0, .50]
    v.append(low)
    a, b = np.arange(len(ring)), np.roll(np.arange(len(ring)), -1)
    f.append(np.stack([ring[b], ring[a], k + a, k + b], 1))
    return np.concatenate(v), np.concatenate(f)


def cushion(w=.58, d=.38, nx=28, ny=18, press=2.6):
    """Two cloths sewn round the edge and stuffed: thick in the middle, thin at the seam."""
    U, V = np.meshgrid(np.linspace(-.5, .5, nx + 1), np.linspace(-.5, .5, ny + 1))
    x, y = (U * w).ravel(), (V * d).ravel()
    a, b = np.abs(2 * U).ravel(), np.abs(2 * V).ravel()
    t = .088 * np.sqrt(np.maximum(0, (1 - a ** 2.4) * (1 - b ** 2.4)))
    t += .0035 * np.sin(np.arctan2(V.ravel(), U.ravel()) * 22 + press * 5) * np.maximum(a, b) ** 3 * (1 - np.maximum(a, b)) * 6    # puckers at the seam
    t *= 1 - .22 * np.exp(-((U.ravel() - .06) ** 2 / .012 + (V.ravel() + .05) ** 2 / .03))                                       # where an elbow lay
    x, y = x * (1 - .10 * (1 - b ** 2) * a ** 6), y * (1 - .13 * (1 - a ** 2) * b ** 6)                                          # the sides draw in, the corners stay
    edge = (np.abs(U.ravel()) > .4999) | (np.abs(V.ravel()) > .4999)
    n = len(x)
    under = np.where(edge, np.arange(n), n + np.cumsum(~edge) - 1)
    v = np.concatenate([np.column_stack([x, y, t]), np.column_stack([x, y, -t])[~edge]])
    f = sheet(nx, ny)
    f = np.concatenate([f, under[f][:, ::-1]])
    p = v * np.where(v[:, 2:] < 0, [1, 1, .45], [1, 1, 1.05])
    uv = np.column_stack([np.concatenate([x, x[~edge]]) / w, np.concatenate([y, y[~edge]]) / d])
    return p, f, uv


def bands(q, marks, base):
    """marks: (from, to, colour) along one direction of a cloth."""
    c = np.tile(np.array(base, float), (len(q), 1))
    for a, b, col in marks:
        c[(q >= a) & (q < b)] = col
    return c


def couch(L, D, cushions, seed):
    M = mattress(L - .06, D - .06)
    # The spread: finer across the bands than along them, so that their edges are straight.
    front, back, end = .30, .06, .16
    W, H = L + 2 * end, D + front + back
    marks = [(.030, .075, WINE), (.090, .102, OCHRE), (.114, .160, WINE), (.300, .325, SEA), (.340, .352, LINEN), (.365, .390, SEA), (H - .16, H - .115, WINE), (H - .10, H - .088, OCHRE)]
    cuts = sorted({0., H, *[q for a, b, _ in marks for q in (a, b)]})
    rows = [0.]
    for a, b in zip(cuts, cuts[1:]):
        n = max(1, round((b - a) / .030))
        rows += list(a + (b - a) * np.arange(1, n + 1) / n)
    rows = np.array(rows)
    nx = round(W / .034)
    X, Y = np.meshgrid(np.linspace(-W / 2, W / 2, nx + 1), rows)
    r = np.random.default_rng(seed)
    wave = .010 * np.sin(X * 9 + r.uniform(0, 6)) * np.sin(Y * 5 + 1) + .008 * np.sin(X * 21 + Y * 4)
    v = np.column_stack([X.ravel(), (Y - front - D / 2).ravel() + .012 * np.sin(X.ravel() * 3.1 + seed), (TOP + .05 + wave).ravel()])
    f = sheet(nx, len(rows) - 1)
    frame = (np.array([[sx * (L / 2), sy * (D / 2), z] for z in (.40, .505) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), np.array([[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]))
    p = settle(v, f, 70, floor=[M, frame], bend=.25, mass=.35)
    low = np.clip((TOP - .05 - p[:, 2]) / .22, 0, 1) * (p[:, 1] < -D / 2 + .02)          # the free edge hangs in folds
    p[:, 1] -= low * (.012 + .016 * np.sin(p[:, 0] * 24 + 1.3 * np.sin(p[:, 0] * 5 + seed)))
    mid = (Y[:-1, :-1] + Y[1:, 1:]).ravel() / 2
    # every row between two bands exists twice, once in each colour
    cols = bands(mid, marks, LINEN)
    P, F, C = [], [], []
    for col in np.unique(cols, axis=0):
        q = f[(cols == col).all(1)]
        used, back_ = np.unique(q, return_inverse=True)
        P.append(p[used]); F.append(back_.reshape(-1, 4)); C.append(np.tile(col, (len(used), 1)))
    parts = [(np.concatenate(P), np.concatenate([g + sum(len(x) for x in P[:i]) for i, g in enumerate(F)]), np.concatenate(C), p, f)]
    look = [((58, 104, 110), OCHRE, WINE), (ROSE, LINEN, NIGHT), (OCHRE, WINE, SEA)]
    for i, (x, turn, lift, kind) in enumerate(cushions):
        cv, cf, uv = cushion(press=2.3 + .5 * (i % 2))
        ground_, one, two = look[kind]
        u = np.abs(uv[cf][:, :, 0].mean(1))
        cc = bands(u, [(.27, .30, one), (.33, .39, two), (.42, .44, one)], ground_)
        a, t = np.radians(turn), np.radians(lift)
        R = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, np.cos(t), -np.sin(t)], [0, np.sin(t), np.cos(t)]])
        w = cv @ R.T
        near = p[(np.abs(p[:, 0] - x) < .25) & (np.abs(p[:, 1] + D / 2 - .30) < .18)][:, 2].max()
        w = w + [x, -D / 2 + .30, near - w[:, 2].min() - .030]
        P, F, C = [], [], []
        for col in np.unique(cc, axis=0):
            q = cf[(cc == col).all(1)]
            used, back_ = np.unique(q, return_inverse=True)
            P.append(w[used]); F.append(back_.reshape(-1, 4)); C.append(np.tile(col, (len(used), 1)))
        parts.append((np.concatenate(P), np.concatenate([g + sum(len(x_) for x_ in P[:j]) for j, g in enumerate(F)]), np.concatenate(C), w, cf))
    return parts


def smooth(v, f, v0, f0):
    """Normals of the cloth before it was cut into its colours."""
    t = np.concatenate([f0[:, [0, 1, 2]], f0[:, [0, 2, 3]]])
    n = np.zeros_like(v0)
    c = np.cross(v0[t[:, 1]] - v0[t[:, 0]], v0[t[:, 2]] - v0[t[:, 0]])
    for i in range(3):
        np.add.at(n, t[:, i], c)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    from scipy.spatial import cKDTree
    return n[cKDTree(v0).query(v)[1]]


def main(work, only=''):
    for name, L, D, cs in (('couch', 2.6, 1.05, [(-.86, 8, 5, 0), (-.02, -5, 3, 1), (.84, 4, 5, 2)]), ('couch-short', 1.9, .95, [(-.50, 7, 5, 2), (.42, -6, 4, 0)])):
        if only not in ('', name):
            continue
        V, F, C, N, k = [], [], [], [], 0
        for v, f, c, v0, f0 in couch(L, D, cs, len(cs)):
            V.append(v); C.append(c); N.append(smooth(v, f, v0, f0)); F.append(np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]) + k); k += len(v)
        np.savez(os.path.join(work, name + '.npz'), v=np.concatenate(V).astype(np.float32), f=np.concatenate(F).astype(np.int32), n=np.concatenate(N).astype(np.float32), rgb=np.concatenate(C).astype(np.uint8))
        print(name, k, 'points', sum(map(len, F)), 'triangles', flush=True)


if __name__ == '__main__':
    main(*sys.argv[1:3])
