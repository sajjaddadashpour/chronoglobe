"""Real stones instead of pictures of stones: walls and rock as solid shapes, for the parts of a place that are looked at from close by.

A place's own script (tools/places/shushtar/corner.py) fills a block of space with single stones, bricks, mortar and plaster, each with its own
size, turn, broken corners and colour. This file turns the block into a light shape with two large pictures, colour and form, in a folder that
pieces.py packs for the viewer (docs/places.md, "Real stones"). Everything is computed: no photograph, no Blender.  (numpy, scipy, scikit-image, xatlas)
"""
import json
import os
import struct
import subprocess
import tempfile

import numpy as np
from PIL import Image
from scipy import ndimage

TILE = 160
_noise = {}


def noise(kind):
    """A cube of roughness that repeats without a seam, mean 0, spread 1. soft: swells; rough: broken stone; pits: small holes."""
    if kind in _noise:
        return _noise[kind]
    slope, low, high, seed = {'soft': (2.6, 1.5, 9, 1), 'rough': (1.9, 4, 60, 2), 'pits': (1.0, 14, 70, 3)}[kind]
    rng = np.random.default_rng(seed)
    f = np.fft.fftfreq(TILE) * TILE
    r = np.sqrt(f[:, None, None] ** 2 + f[None, :, None] ** 2 + (np.fft.rfftfreq(TILE) * TILE)[None, None] ** 2)
    a = np.where((r >= low) & (r <= high), np.maximum(r, 1) ** -(slope / 2 + 1), 0)
    n = np.fft.irfftn(np.fft.rfftn(rng.standard_normal((TILE,) * 3)) * a, s=(TILE,) * 3)
    _noise[kind] = ((n - n.mean()) / n.std()).astype(np.float32)
    return _noise[kind]


def at(kind, p, size):
    """The same roughness at any points p (n, 3); size: metres after which it repeats."""
    return ndimage.map_coordinates(noise(kind), (np.asarray(p) / size * TILE).T % TILE, order=1, mode='grid-wrap')


class Block:
    """A block of space, h metres to a step. F: distance to the nearest surface (below 0 inside); who: which stone is there."""

    def __init__(self, lo, hi, h, seed=0):
        self.lo, self.h, self.n = np.array(lo, float), h, tuple(int(np.ceil((b - a) / h)) + 1 for a, b in zip(lo, hi))
        self.F, self.who, self.stones, self.rng = np.full(self.n, .2, np.float32), np.zeros(self.n, np.int16), [None], np.random.default_rng(seed)

    def window(self, lo, hi):
        a = np.maximum(np.floor((np.asarray(lo) - self.lo) / self.h).astype(int), 0)
        b = np.minimum(np.ceil((np.asarray(hi) - self.lo) / self.h).astype(int) + 1, self.n)
        if (b <= a).any():
            return None, None
        return tuple(slice(p, q) for p, q in zip(a, b)), [(self.lo[k] + np.arange(a[k], b[k]) * self.h).astype(np.float32).reshape([-1 if j == k else 1 for j in range(3)]) for k in range(3)]

    def rub(self, where, kind, shift):
        i = [(np.arange(s.start, s.stop) + shift[k]) % TILE for k, s in enumerate(where)]
        return noise(kind)[np.ix_(*i)]

    def stone(self, c, half, turn=np.eye(3), kind='stone', round_=.25, chips=3, rough=.010, tone=None, tilt=.05, bite=.12):
        """One stone: middle c, half sizes, turn (columns: its own axes). chips: how many corners are broken off; bite: how deep at most."""
        r, half = self.rng, np.asarray(half, float)
        w = r.normal(0, tilt, 3)
        T = turn @ np.array([[1, -w[2], w[1]], [w[2], 1, -w[0]], [-w[1], w[0], 1]])
        T = np.linalg.qr(T)[0] * np.sign(np.diag(np.linalg.qr(T)[1]))
        ext = np.abs(T) @ half + .03
        where, X = self.window(c - ext, c + ext)
        if where is None:
            return
        d = [x - v for x, v in zip(X, c)]
        q = [d[0] * T[0, k] + d[1] * T[1, k] + d[2] * T[2, k] for k in range(3)]
        e = round_ * half.min()
        a = [np.abs(v) - (s - e) for v, s in zip(q, half)]
        f = np.sqrt(sum(np.maximum(v, 0) ** 2 for v in a)) + np.minimum(np.maximum(np.maximum(a[0], a[1]), a[2]), 0) - e
        for _ in range(chips):
            n = r.choice([-1, 1], 3) * (.35 + r.random(3))
            if r.random() < .5:
                n[r.integers(3)] = 0
            n /= np.linalg.norm(n)
            top = np.abs(n * half).sum()
            f = np.maximum(f, q[0] * n[0] + q[1] * n[1] + q[2] * n[2] - top + top * bite * (.35 + r.random()))
        s = r.integers(0, TILE, 3)
        f = f + rough * self.rub(where, 'rough', s) + rough * 1.1 * self.rub(where, 'soft', s[::-1])
        F, W = self.F[where], self.who[where]
        on = f < F
        F[on], W[on] = f[on], len(self.stones)
        self.stones.append((kind, *(tone if tone is not None else r.random(3)), *c, r.random()))

    def solid(self, make, kind, lo=None, hi=None, tone=(.5, .5, .5), melt=0.):
        """Anything else, from its distance: make(x, y, z, block, where). melt: how softly it runs up against the stones."""
        where, X = self.window(self.lo if lo is None else lo, self.lo + np.array(self.n) * self.h if hi is None else hi)
        f = np.broadcast_to(make(*X, self, where), [s.stop - s.start for s in where]).astype(np.float32)
        F, W = self.F[where], self.who[where]
        on = f < F
        W[on] = len(self.stones)
        if melt:
            k = np.maximum(melt - np.abs(F - f), 0) / melt
            F[...] = np.minimum(F, f) - k * k * melt / 4
        else:
            F[on] = f[on]
        self.stones.append((kind, *tone, 0, 0, 0, .5))

    def cut(self, make, lo=None, hi=None):
        where, X = self.window(self.lo if lo is None else lo, self.lo + np.array(self.n) * self.h if hi is None else hi)
        self.F[where] = np.maximum(self.F[where], -np.broadcast_to(make(*X, self, where), self.F[where].shape))

    def look(self, field, p, order=1):
        return ndimage.map_coordinates(field, ((np.asarray(p) - self.lo) / self.h).T, order=order, mode='nearest')


def simplify(V, T, most, off=.012):
    with tempfile.TemporaryDirectory() as d:
        V.astype('<f4').tofile(f'{d}/p')
        T.astype('<u4').tofile(f'{d}/t')
        subprocess.run(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'thin.mjs'), f'{d}/p', f'{d}/t', str(most), f'{d}/o', str(off)], check=True)
        used, i = np.unique(np.fromfile(f'{d}/o', '<u4'), return_inverse=True)
    return V[used], i.reshape(-1, 3)


def shape(b, most, keep=None, off=.012):
    """The surface of a block as triangles. keep(middles of triangles): which can ever be seen."""
    from skimage.measure import marching_cubes
    V, T, _, _ = marching_cubes(b.F, 0., spacing=(b.h,) * 3, allow_degenerate=False)
    V = V + b.lo
    q = V[T]
    n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
    m = q.mean(1)
    if (n * grad(b, m)).sum(1).mean() < 0:
        T = T[:, ::-1]
    # loose crumbs go
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    k, lab = connected_components(coo_matrix((np.ones(len(T) * 2), (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), shape=(len(V),) * 2), directed=False)
    q = V[T] - V.mean(0)  # a hollow shut inside the wall counts below nothing: nobody ever sees it
    full = np.bincount(lab[T[:, 0]], (q[:, 0] * np.cross(q[:, 1], q[:, 2])).sum(1), k)
    big = (np.bincount(lab[T[:, 0]], minlength=k) > 400) & (full > 0)
    big[np.bincount(lab[T[:, 0]], minlength=k).argmax()] = True
    ok = big[lab[T[:, 0]]] & (keep(m) if keep else True)
    T = T[ok]
    print(f'{len(T)} triangles at first', flush=True)
    return simplify(V, T, most, off)


def grad(b, p, e=None):
    e = e or b.h
    g = np.stack([b.look(b.F, p + np.eye(3)[k] * e) - b.look(b.F, p - np.eye(3)[k] * e) for k in range(3)], 1)
    return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)


def unwrap(V, T, size, fold=2.0):
    import xatlas
    a = xatlas.Atlas()
    a.add_mesh(V.astype(np.float32), T.astype(np.uint32))
    c, p = xatlas.ChartOptions(), xatlas.PackOptions()
    c.max_iterations, c.normal_deviation_weight, c.roundness_weight, c.straightness_weight, c.max_cost = 1, fold * .35, .01, 1., 8.
    p.resolution, p.padding, p.bilinear, p.bruteForce = size, 2, True, False
    a.generate(c, p)
    m, i, uv = a[0]
    print(f'{a.chart_count} parts, picture {a.width} x {a.height}, {a.utilization:.0%} used', flush=True)
    return m, i.astype(int), uv * np.array([a.width, a.height]) / max(a.width, a.height)


def flat(V, T, n, front, size, wide, gap=.03):
    """For a long wall: the face laid out in rows of `wide` metres, the rest (soffits, jambs, tops) beside it. front: the axis it looks along (0 or 1).
    Returns corners (numbers of V), triangles, uv, the way unwrap() does; quick where unwrap() needs many minutes."""
    q = V[T]
    m, N = q.mean(1), n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    u = 1 - front
    base = np.median(m[:, front])
    away = (np.abs(m[:, front] - base) > .22) & (np.abs(N[:, front]) < .6)
    row = np.floor((m[:, u] - V[:, u].min()) / wide).astype(int)
    lab = np.where(away, np.where(np.abs(N[:, 2]) > np.abs(N[:, u]), 100 + (N[:, 2] > 0), 102 + (N[:, u] > 0)) + 10 * row, row)
    back = ~away & (np.abs(m[:, front] - base) > .3) & (N[:, front] * np.sign(np.median(N[~away, front])) < 0)  # the other side of a parapet
    lab[back] = 50 + row[back]
    out, tri, uv, y, boxes = [], np.zeros_like(T), [], 0., []
    for l in np.unique(lab):
        i = np.nonzero(lab == l)[0]
        c, t = np.unique(T[i], return_inverse=True)
        p = V[c]
        P = p[:, [u, 2]] if l < 100 else p[:, [u, front]] if (l - 100) % 10 < 2 else p[:, [2, front]]
        lo, hi = P.min(0), P.max(0)
        tri[i] = t.reshape(-1, 3) + sum(map(len, out))
        out.append(c)
        uv.append(P - lo + [0, y + gap])
        boxes.append(hi - lo)
        y += hi[1] - lo[1] + 2 * gap
    uv = np.concatenate(uv)
    side = max(uv.max(0))
    print(f'{len(out)} parts, {size / side:.0f} points to a metre', flush=True)
    return np.concatenate(out), tri, (uv + gap / 2) / (side + gap)


def spread(T, uv, R):
    """For every point of the picture: which triangle, and where in it."""
    who, bary = np.full((R, R), -1, np.int32), np.zeros((R, R, 2), np.float32)
    Q = uv[T] * R
    lo, hi = np.maximum(np.floor(Q.min(1) - .5), 0).astype(int), np.minimum(np.ceil(Q.max(1) + .5), R).astype(int)
    a, b = Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]
    det = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
    wide = hi - lo
    good = np.abs(det) > 1e-9
    size = np.maximum(wide[:, 0], wide[:, 1])
    for s in np.unique(np.ceil(np.log2(np.maximum(size, 1))).astype(int)):  # triangles of one size at a time
        i = np.nonzero(good & (np.ceil(np.log2(np.maximum(size, 1))).astype(int) == s))[0]
        g = 2 ** s
        for k in range(0, len(i), max(1, 4_000_000 // (g * g))):
            j = i[k:k + max(1, 4_000_000 // (g * g))]
            X, Y = lo[j, 0, None, None] + np.arange(g)[None, None], lo[j, 1, None, None] + np.arange(g)[None, :, None]
            x, y = X + .5 - Q[j, 0, 0, None, None], Y + .5 - Q[j, 0, 1, None, None]
            u, v = (x * b[j, 1, None, None] - y * b[j, 0, None, None]) / det[j, None, None], (y * a[j, 0, None, None] - x * a[j, 1, None, None]) / det[j, None, None]
            on = (u >= -1e-4) & (v >= -1e-4) & (u + v <= 1.0001) & (X < R) & (Y < R)
            t, yy, xx = np.nonzero(on)
            Yo, Xo = lo[j[t], 1] + yy, lo[j[t], 0] + xx
            who[Yo, Xo], bary[Yo, Xo, 0], bary[Yo, Xo, 1] = j[t], u[on], v[on]
    return who, bary


def picture(b, V, T, uv, R, paint, micro, out, name, move=lambda p, n: (p, n)):
    """Colour, form and wetness for every point: from the block itself, which is finer than the shape. paint(points, normals, stones, openness) gives
    colour (0 to 1, as seen) and wet (0 to 1); micro(points, stones) a last fine unevenness in metres."""
    who, bary = spread(T, uv, R)
    ys, xs = np.nonzero(who >= 0)
    t, u, v = who[ys, xs], bary[ys, xs, 0:1], bary[ys, xs, 1:2]
    q = V[T]
    n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
    corner = np.zeros_like(V)
    for k in range(3):
        np.add.at(corner, T[:, k], n)
    corner /= np.maximum(np.linalg.norm(corner, axis=1, keepdims=True), 1e-9)
    stones = np.array([(0,) * 7 if s is None else s[1:] for s in b.stones], np.float32)
    kinds = np.array(['mortar' if s is None else s[0] for s in b.stones])
    solid = (b.F < 0).astype(np.float32)
    dark = [(d, ndimage.gaussian_filter(solid, d / b.h, truncate=2.5)) for d in (.022, .07)]
    C, M, W = (np.zeros((R, R, c), np.uint8) for c in (3, 3, 1))
    for k in range(0, len(t), 1_500_000):
        s = slice(k, k + 1_500_000)
        A = lambda f: f[T[t[s], 0]] * (1 - u[s] - v[s]) + f[T[t[s], 1]] * u[s] + f[T[t[s], 2]] * v[s]
        p, m = A(V), A(corner)
        m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9)
        for _ in range(3):  # from the light shape to the true surface
            p = p - m * np.clip(b.look(b.F, p), -.012, .012)[:, None]
        g = grad(b, p, b.h * .8)
        w = b.look(b.who, p - g * b.h * .6, 0)
        e = .004
        h0 = micro(p, stones[w], kinds[w])
        lean = np.stack([micro(p + np.eye(3)[j] * e, stones[w], kinds[w]) - h0 for j in range(3)], 1) / e
        f = g - np.clip(lean - (lean * g).sum(1, keepdims=True) * g, -.9, .9)
        f /= np.linalg.norm(f, axis=1, keepdims=True)
        f = f + np.maximum(.05 - (f * m).sum(1, keepdims=True), 0) * m
        shut = [np.clip((b.look(o, p + g * d * .8) - .22) / .5, 0, 1) for d, o in dark]
        c, wet = paint(p, g, stones[w], kinds[w], shut, w)
        _, f = move(p, f)
        f = np.stack([f[:, 0], f[:, 2], -f[:, 1]], 1)
        C[ys[s], xs[s]] = np.round(np.clip(c, 0, 1) * 255)
        M[ys[s], xs[s]] = np.round(np.clip(f / np.linalg.norm(f, axis=1, keepdims=True) * .5 + .5, 0, 1) * 255)
        W[ys[s], xs[s], 0] = np.round(np.clip(wet, 0, 1) * 255)
    near = ndimage.distance_transform_edt(who < 0, return_distances=False, return_indices=True)
    C, M, W = (x[tuple(near)] for x in (C, M, W))
    Image.fromarray(C).save(f'{out}/{name}-colour.webp', lossless=True, method=1)
    Image.fromarray(M).save(f'{out}/{name}-normal.png', compress_level=1)
    Image.fromarray(W[..., 0]).save(f'{out}/{name}-wet.png', compress_level=1)
    return corner


def model(path, parts):
    """parts: name, V, normals, uv, T in plan axes. Written the way pieces.py reads it."""
    chunks, views, acc, nodes, ms, off = [], [], [], [], [], 0
    for name, V, N, uv, T in parts:
        ids = []
        for k, d in (('POSITION', np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1).astype('<f4')), ('NORMAL', np.stack([N[:, 0], N[:, 2], -N[:, 1]], 1).astype('<f4')), ('TEXCOORD_0', uv.astype('<f4')), ('index', T.reshape(-1, 1).astype('<u4'))):
            raw = d.tobytes()
            views.append({'buffer': 0, 'byteOffset': off, 'byteLength': len(raw)})
            chunks.append(raw)
            off += len(raw)
            acc.append({'bufferView': len(views) - 1, 'componentType': 5125 if k == 'index' else 5126, 'count': len(d), 'type': {1: 'SCALAR', 2: 'VEC2', 3: 'VEC3'}[d.shape[1]], **({'min': d.min(0).tolist(), 'max': d.max(0).tolist()} if k == 'POSITION' else {})})
            ids.append(len(acc) - 1)
        ms.append({'name': name, 'primitives': [{'attributes': {'POSITION': ids[0], 'NORMAL': ids[1], 'TEXCOORD_0': ids[2]}, 'indices': ids[3]}]})
        nodes.append({'name': name, 'mesh': len(ms) - 1})
    J = json.dumps({'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': list(range(len(nodes)))}], 'nodes': nodes, 'meshes': ms, 'accessors': acc, 'bufferViews': views, 'buffers': [{'byteLength': off}]}).encode()
    J += b' ' * (-len(J) % 4)
    B = b''.join(chunks)
    with open(path, 'wb') as f:
        f.write(struct.pack('<4sIIII', b'glTF', 2, 28 + len(J) + len(B), len(J), 0x4E4F534A) + J + struct.pack('<II', len(B), 0x004E4942) + B)
