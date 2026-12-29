"""Cut the ground of Petra from the open Copernicus DEM (30 m) into terrain.json.

Run once; the result is committed, so the model build needs no network. Needs only numpy, and the tile as a file:
    https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N30_00_E035_00_DEM/Copernicus_DSM_COG_10_N30_00_E035_00_DEM.tif
    python3 tools/places/petra/terrain.py TILE.tif

Two heights for every point, in metres above the ground in front of the Treasury. `h` is the ground one walks on: the floor of the
canyon and of the valley. A 30 m grid cannot see into a canyon 5 m wide, so along the path it follows a smooth slope of its own,
fitted to the lowest cells nearby. `top` is the land as measured: the cliffs and mountains. model.mjs joins the two with cliff walls.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'teotihuacan'))
from terrain import blur, least, tile  # noqa: E402  (the same reader of the same kind of file)

NORTH, WEST, LAT, LNG = 31, 35, 30.32215, 35.45165
STEP, CORE = 6., (-1122, 402, -126, 966)


def axis(a, b):
    core, lo, hi, step = np.arange(a, b + 1, STEP), [], [], STEP
    x, y = a, b
    while x > -14000:
        step *= 1.22
        x -= step
        lo.append(round(x))
    step = STEP
    while y < 14000:
        step *= 1.22
        y += step
        hi.append(round(y))
    return np.array(lo[::-1] + list(core) + hi, float)


def along(line, X, Y):
    """For every point: distance to a line, and how far along it the nearest spot lies."""
    best, at, run = np.full(X.shape, 1e9), np.zeros(X.shape), 0.
    for (a, b), (c, d) in zip(line, line[1:]):
        l = math.hypot(c - a, d - b)
        t = np.clip(((X - a) * (c - a) + (Y - b) * (d - b)) / l / l, 0, 1)
        q = np.hypot(X - a - t * (c - a), Y - b - t * (d - b))
        m = q < best
        best[m], at[m] = q[m], (run + t * l)[m]
        run += l
    return best, at


def main():
    dem = tile(sys.argv[1])
    lines = json.load(open(os.path.join(HERE, 'lines.json'), encoding='utf-8'))
    kx, ky = 111320 * math.cos(math.radians(LAT)), 110850
    r0, c0, k = int((NORTH - LAT) * dem.shape[0]), int((LNG - WEST) * dem.shape[1]), 90
    part = dem[r0 - k:r0 + k, c0 - k:c0 + k].copy()
    low = blur(least(part, 1), 3)
    pyramid = [dem]
    while pyramid[-1].shape[0] > 450:
        a = pyramid[-1]
        pyramid.append(a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2).mean((1, 3)))

    def pick(a, c, r):
        c, r = np.clip(c, 0, a.shape[1] - 2.001), np.clip(r, 0, a.shape[0] - 2.001)
        i, j = r.astype(int), c.astype(int)
        u, v = c - j, r - i
        return (a[i, j] * (1 - u) + a[i, j + 1] * u) * (1 - v) + (a[i + 1, j] * (1 - u) + a[i + 1, j + 1] * u) * v

    def grid(x, y, f=1):
        return ((LNG + x / kx - WEST) * dem.shape[1] / f - .5, (NORTH - LAT - y / ky) * dem.shape[0] / f - .5)

    def near(a, x, y):
        c, r = grid(x, y)
        return pick(a, c - c0 + k, r - r0 + k)

    xs, ys = axis(*CORE[:2]), axis(*CORE[2:])
    X, Y = np.meshgrid(xs, ys)
    lod = np.clip(np.log2(np.maximum(1, (np.hypot(X, Y) - 1200) * .10 / 30)), 0, len(pyramid) - 1).astype(int)
    top = np.zeros(X.shape)
    for i, a in enumerate(pyramid):
        m = lod == i
        if m.any():
            top[m] = pick(a, *grid(X[m], Y[m], 2 ** i))
    inner = (abs(X) < 2300) & (abs(Y) < 2300)
    valley = top.copy()
    valley[inner] = near(low, X[inner], Y[inner])

    # the slope of the path: the lowest cells near it, never rising on the way down to the city
    P = np.array(lines['path'], float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    s = np.arange(0, d[-1], 20.)
    px, py = np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])
    ring = [(a, b) for a in (-30, 0, 30) for b in (-30, 0, 30)]
    raw = np.min([near(part, px + a, py + b) for a, b in ring], 0)
    fall = np.minimum.accumulate(raw)
    # Inside the canyon the DEM sees only the cliff tops. There the floor rises evenly from the theatre to the dam at the entrance.
    dam, out = near(part, 1010, -50), int(np.interp(d[lines['path'].index([-422, 336])], s, range(len(s))))
    rise = (dam - fall[out]) / 1850
    fall[:out] = fall[out] + rise * (s[out] - s[:out])
    for _ in range(60):
        fall = np.r_[fall[0], (fall[:-2] + 2 * fall[1:-1] + fall[2:]) / 4, fall[-1]]
    base = float(np.interp(d[lines['path'].index([14, 8])], s, fall))
    dist, at = along(lines['path'], X, Y)
    road = np.interp(at, s, fall)
    w = np.clip((dist - 45) / 110, 0, 1)
    w = w * w * (3 - 2 * w)
    h = road * (1 - w) + valley * w
    # the bed of the stream, below the path
    q, _ = along(lines['stream'], X, Y)
    e = np.clip(1 - q / 9, 0, 1)
    side = np.clip((X + 24) / -60, 0, 1)
    h -= (e * e * (3 - 2 * e)) * 3.4 * side
    r = lambda a: [[round(float(v), 2) for v in row] for row in a - base]
    json.dump({'_doc': 'Made by tools/places/petra/terrain.py from Copernicus DEM GLO-30. Metres above the ground in front of the Treasury, plan axes.',
               'xs': xs.tolist(), 'ys': ys.tolist(), 'h': r(h), 'top': r(top)}, open(os.path.join(HERE, 'terrain.json'), 'w', encoding='utf-8'), separators=(',', ':'))
    print('rise', round(float(rise), 3), 'Treasury', round(base, 1), 'm above the sea; grid', h.shape, 'path falls', [round(float(v - base)) for v in fall[::10]], 'highest', round((top - base).max()))


if __name__ == '__main__':
    main()
