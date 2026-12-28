"""Shape the ground of Machu Picchu and write terrain.json.

    python3 tools/places/machu-picchu/terrain.py dem.tif segment.json      # needs numpy, scipy, rasterio, shapely

dem.tif is the tile S14 W073 of Copernicus DEM GLO-30 ((c) DLR e.V. 2010-2014 and (c) Airbus Defence and Space GmbH 2014-2018,
provided under COPERNICUS by the European Union and ESA; all rights reserved). segment.json holds the ways of the Overture release
2026-12-16 ((c) OpenStreetMap contributors, ODbL). The result is committed, so the model needs no network.

A 30 m height grid knows nothing of terraces. Where their walls run is mapped (plan.json), so the ground is worked out again: as level
as it can be between two walls, free to jump at a wall, and on the whole no higher or lower than what was measured. So the place and
the direction of each wall are mapped, and its height follows from the slope and from how far the walls stand apart.
"""
import json
import math
import os
import sys

import numpy as np
import rasterio
from scipy import sparse
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.sparse.linalg import spsolve
from shapely import contains_xy
from shapely.geometry import LineString, MultiLineString, Polygon
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
LAT, LNG, KX, KY, ZERO = -13.1637, -72.5455, 108395., 110640., 2433.
BOX, STEP = (-140, 262, -214, 252), 1.25
WAYS = {11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 24, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 46, 48, 51, 52, 53, 54, 55, 56, 60, 61, 62, 63, 64}
# Level places that the map does not have as buildings: outline, and the height above the measured ground's mean (or, with a third entry, above zero).
SQUARES = {'sacred': ([(4, 12), (17, 24), (36, 7), (38, -8), (27, -15), (19, -6), (15, 0)], 0.), 'tower': ([(82.5, -34.6), (88.5, -33.8), (92.6, -43.8), (87, -46)], 4.75), 'cave': ([(90.6, -33.3), (94.0, -42.6), (97.4, -41.4), (94.2, -32.6)], -1.35, True)}
# Short stairs that the map lacks, though a visitor needs them: points with heights. Ours.
STAIRS = [[(82.6, -31.7, .35), (82.3, -34.6, 1.0), (82.0, -39.4, 2.1)], [(109.0, 44.2, -14.2), (109.0, 42.2, -14.5), (109.0, 38.4, -15.55)]]
HILLS = [(-20, 69, 34, 7.0)]  # the 30 m grid rounds off the hill of the Intihuatana


def surface(path):
    d = rasterio.open(path)
    a, T = gaussian_filter(d.read(1).astype(float), .35), ~d.transform

    def at(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        c, r = T * (LNG + x / KX, LAT + y / KY)
        z = map_coordinates(a, [r - .5, c - .5], order=3, mode='nearest') - ZERO
        for hx, hy, r0, up in HILLS:
            z = z + up * np.exp(-(((x - hx) / r0) ** 2 + ((y - hy) / (r0 * 1.25)) ** 2) * 1.6)
        return z
    return at


def crossed(xs, ys, lines):
    """Which edges of the grid a wall crosses: one table for edges along x, one for edges along y."""
    ax, ay = np.zeros((len(ys), len(xs) - 1), bool), np.zeros((len(ys) - 1, len(xs)), bool)
    x0, y0 = xs[0], ys[0]
    for l in lines:
        for (a, b), (c, d) in zip(l, l[1:]):
            if a != c:
                i = np.arange(max(0, math.ceil((min(a, c) - x0) / STEP)), min(len(xs) - 1, math.floor((max(a, c) - x0) / STEP)) + 1)
                j = np.floor((b + (d - b) * (xs[i] - a) / (c - a) - y0) / STEP).astype(int) if len(i) else i
                ok = (j >= 0) & (j < len(ys) - 1)
                ay[j[ok], i[ok]] = True
            if b != d:
                j = np.arange(max(0, math.ceil((min(b, d) - y0) / STEP)), min(len(ys) - 1, math.floor((max(b, d) - y0) / STEP)) + 1)
                i = np.floor((a + (c - a) * (ys[j] - b) / (d - b) - x0) / STEP).astype(int) if len(j) else j
                ok = (i >= 0) & (i < len(xs) - 1)
                ax[j[ok], i[ok]] = True
    return ax, ay


def main():
    dem, seg = surface(sys.argv[1]), json.load(open(sys.argv[2], encoding='utf-8'))
    plan = json.load(open(os.path.join(HERE, 'plan.json'), encoding='utf-8'))
    xs, ys = np.arange(BOX[0], BOX[1] + .01, STEP), np.arange(BOX[2], BOX[3] + .01, STEP)
    nx, ny = len(xs), len(ys)
    X, Y = np.meshgrid(xs, ys)
    base = dem(X, Y)
    want, pull = base.copy(), np.full(base.shape, .012)
    pad = np.full(base.shape, -1)
    squares = {k: (Polygon(p), float((0. if fixed else dem(*np.array(p).T).mean()) + up)) for k, (p, up, *fixed) in SQUARES.items()}

    # the ways: their heights follow the ground, smoothed
    ways = []
    for k, o in enumerate(seg):
        if k not in WAYS:
            continue
        l = LineString([((c[0] - LNG) * KX, (c[1] - LAT) * KY) for c in o['geometry']['coordinates']])
        n = max(2, round(l.length / .6))
        p = np.array([l.interpolate(i / n, normalized=True).coords[0] for i in range(n + 1)])
        if k == 33:  # it passes the mouth of the cave, not over its roof
            p = p + np.exp(-((p[:, 1] + 38) / 4) ** 2)[:, None] * [1.7, .5]
        z = dem(*p.T)
        for poly, level in squares.values():
            d = np.array([poly.distance(LineString([q, q + 1e-6])) for q in p])
            z = np.where(d < 7, level + (z - level) * np.clip(d / 7, 0, 1), z)
        ways.append({'steps': o.get('class') == 'steps', 'p': p, 'z': z, 'n': k})
    for k, s in enumerate(STAIRS):
        s = np.array(s, float)
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(s[:, :2], axis=0).T))])
        t = np.linspace(0, d[-1], max(3, round(d[-1] / .6) + 1))
        ways.append({'steps': True, 'p': np.stack([np.interp(t, d, s[:, 0]), np.interp(t, d, s[:, 1])], 1), 'z': np.interp(t, d, s[:, 2]), 'n': 100 + k})
    allp, allz = np.concatenate([w['p'] for w in ways]), np.concatenate([w['z'] for w in ways])

    # the floors of the houses
    rooms = []
    for h in plan['houses']:
        q = Polygon(h['outline'])
        c = q.centroid
        level = next((v for p, v in squares.values() if p.buffer(3 if v > 5 else 1.2).contains(c)), None)
        if level is None:
            d = np.array([q.distance(LineString([a, a + 1e-6])) for a in allp[::2]])
            level = float(allz[::2][d.argmin()]) if d.min() < 2.2 else float(dem(np.array([c.x]), np.array([c.y]))[0])
        rooms.append([q, level])
    for a in range(len(rooms)):  # houses that touch share a floor where the slope lets them
        for b in range(a):
            if rooms[a][0].distance(rooms[b][0]) < 1. and abs(rooms[a][1] - rooms[b][1]) < 1.1:
                rooms[a][1] = rooms[b][1]
    for k, (q, level) in enumerate(rooms + [list(v) for v in squares.values()]):
        m = contains_xy(q.buffer(.8 if k < len(rooms) else 0, join_style=2), X, Y)
        pad[m], want[m], pull[m] = k, level, 60.
    for h, (q, level) in zip(plan['houses'], rooms):
        h['z'] = round(level, 2)

    way = np.zeros(base.shape, bool)
    for p, z in zip(allp, allz):
        i, j = (p[0] - xs[0]) / STEP, (p[1] - ys[0]) / STEP
        for a in range(max(0, int(i) - 1), min(nx, int(i) + 3)):
            for b in range(max(0, int(j) - 1), min(ny, int(j) + 3)):
                if math.hypot(a - i, b - j) * STEP < 1.15 and pad[b, a] < 0:
                    want[b, a] = z if not way[b, a] else (want[b, a] + z) / 2
                    pull[b, a], way[b, a] = 40., True

    ax, ay = crossed(xs, ys, plan['walls'])
    gx, gy = np.where(ax, .002, 1.), np.where(ay, .002, 1.)
    both = lambda m: (m[:, 1:] != m[:, :-1], m[1:] != m[:-1])
    for m in (pad,):
        cx, cy = both(m)
        gx[cx], gy[cy] = np.minimum(gx[cx], .02), np.minimum(gy[cy], .02)
    steep = np.hypot(*np.gradient(base, STEP)) > .2
    cx, cy = both(way)
    gx[cx & steep[:, 1:]], gy[cy & steep[1:]] = .05, .05
    idx = np.arange(nx * ny).reshape(ny, nx)
    I, J, V = [], [], []
    for a, b, w in ((idx[:, 1:], idx[:, :-1], gx), (idx[1:], idx[:-1], gy)):
        a, b, w = a.ravel(), b.ravel(), w.ravel()
        I += [a, b, a, b]
        J += [a, b, b, a]
        V += [w, w, -w, -w]
    I.append(idx.ravel()), J.append(idx.ravel()), V.append(pull.ravel())
    A = sparse.csc_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))), shape=(nx * ny,) * 2)
    h = spsolve(A, (pull * want).ravel()).reshape(ny, nx)
    edge = np.minimum.reduce([X - BOX[0], BOX[1] - X, Y - BOX[2], BOX[3] - Y])  # the rim joins the measured land
    t = np.clip(edge / 14, 0, 1)
    h = base + (h - base) * t * t * (3 - 2 * t)

    # Where the ground jumps: along the mapped walls, round the floors of the houses, and beside the ways.
    pads = unary_union([q.buffer(.8, join_style=2) for q, _ in rooms] + [p for p, _ in squares.values()])
    lanes = unary_union([LineString(w['p']).buffer(1.15, cap_style=2, join_style=2) for w in ways]).difference(pads)
    parts = lambda g: [[[round(a, 2), round(b, 2)] for a, b in l.coords] for l in (g.geoms if hasattr(g, 'geoms') else [g]) if l.length > .5]
    cuts = {'walls': parts(MultiLineString([LineString(l) for l in plan['walls']]).difference(unary_union([pads, lanes]))),
            'floors': [c for q, _ in rooms for c in parts(q.buffer(.8, join_style=2).boundary)] + [c for p, _ in squares.values() for c in parts(p.boundary)], 'lanes': parts(lanes.simplify(.08).boundary.difference(pads.buffer(.02)))}

    line = lambda l: [[round(float(a), 2), round(float(b), 2), round(float(c), 2)] for a, b, c in l]
    wide = lambda r, s: (lambda g: {'xs': g.tolist(), 'ys': g.tolist(), 'h': np.round(dem(*np.meshgrid(g, g)), 1).tolist()})(np.arange(-r, r + 1, s).astype(int))
    out = {'_doc': __doc__.split('\n')[0], 'zero': ZERO, 'xs': np.round(xs, 2).tolist(), 'ys': np.round(ys, 2).tolist(), 'h': np.round(h, 2).tolist(), 'cuts': cuts,
           'rooms': {str(q['n']): q['z'] for q in plan['houses']}, 'squares': {k: round(v, 2) for k, (_, v) in squares.items()},
           'ways': [{'n': w['n'], 'steps': w['steps'], 'p': line(np.column_stack([w['p'], w['z']])[::2])} for w in ways], 'mid': wide(1800, 24), 'far': wide(15000, 250)}
    json.dump(out, open(os.path.join(HERE, 'terrain.json'), 'w', encoding='utf-8'), separators=(',', ':'))
    if len(sys.argv) > 3:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        from matplotlib.colors import LightSource
        f, a = plt.subplots(figsize=(14, 16))
        a.imshow(LightSource(315, 35).shade(h, plt.cm.terrain, blend_mode='soft', dx=STEP, dy=STEP), origin='lower', extent=BOX)
        for q in plan['houses']:
            a.plot(*zip(*q['outline'], q['outline'][0]), 'k', lw=.5)
        plt.tight_layout()
        plt.savefig(sys.argv[3], dpi=80)
    print(nx, ny, {k: round(v[1], 1) for k, v in squares.items()}, 'wall heights', np.percentile(np.abs(np.diff(h, axis=1))[ax], [10, 50, 75, 90, 99]).round(1), os.path.getsize(os.path.join(HERE, 'terrain.json')))


if __name__ == '__main__':
    main()
