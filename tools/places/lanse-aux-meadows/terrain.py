"""Make the land round the camp: terrain.json.   python terrain.py <folder with water.json>      # numpy, scipy, rasterio, pyproj, shapely

Run once; the result is committed, so the model build needs no network. Heights: near, the medium resolution terrain model of
Canada (MRDEM-30, bare ground, Open Government Licence - Canada); far, Copernicus DEM GLO-30. Shore and brook: OpenStreetMap
through Overture Maps (ODbL), and the published plan for the brook beside the houses (plan.json).
A 30 m grid knows nothing of a terrace, a bog or a brook a few metres wide. Their shapes near the houses are ours, held between
the measured heights and what the diggers describe: houses along a narrow old beach, wet peat on its seaward side, a brook that
breaks through, the floor of the furnace hut dug more than a metre into its bank, and hut E half a metre into the terrace.
z = 0 is the terrace the halls stand on. The sea is 4.2 m below, as today; where it stood in 1021 is not settled.
"""
import json
import math
import os
import sys

import numpy as np
import shapely
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
LAT, LNG, ZERO, BEND = 51.59515, -55.53274, 4.2, .87 / (2 * 6371000)
KX, KY = 111320 * math.cos(math.radians(LAT)), 111250
NEAR = 'https://canelevation-dem.s3.ca-central-1.amazonaws.com/mrdem-30/mrdem-30-dtm.tif'
FAR = 'https://copernicus-dem-30m.s3.amazonaws.com/{0}/{0}.tif'


def ease(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def axis(a, b, reach, fine, step=1.75, grow=1.105):
    core, lo, hi = list(np.arange(a, b + .1, step)), [], []
    core = [v for u in core for v in ([u, u + step / 3, u + 2 * step / 3] if any(p <= u <= q for p, q in fine) else [u])]  # finer where a hut is dug in
    for out, v, sign in ((lo, a, -1), (hi, b, 1)):
        s = step
        while abs(v) < reach:
            s *= grow
            v += sign * s
            out.append(round(v))
    return np.array(lo[::-1] + core + hi, float)


def along(line, X, Y):
    best, at, run = np.full(X.shape, 1e9), np.zeros(X.shape), 0.
    for (a, b), (c, d) in zip(line, line[1:]):
        l = max(math.hypot(c - a, d - b), 1e-6)
        t = np.clip(((X - a) * (c - a) + (Y - b) * (d - b)) / l / l, 0, 1)
        q = np.hypot(X - a - t * (c - a), Y - b - t * (d - b))
        m = q < best
        best[m], at[m] = q[m], (run + t * l)[m]
        run += l
    return best, at, run


def bumps(X, Y, size, seed):
    rng = np.random.default_rng(seed)
    g = nd.zoom(rng.normal(size=(64, 64)), 1)
    return nd.map_coordinates(g, [(Y / size) % 63, (X / size) % 63], order=3, mode='wrap')


def main():
    os.environ['GDAL_DISABLE_READDIR_ON_OPEN'] = 'EMPTY_DIR'
    import rasterio
    from pyproj import Transformer
    from rasterio.windows import from_bounds
    plan = json.load(open(os.path.join(HERE, 'plan.json'), encoding='utf-8'))
    xs, ys = axis(-112, 44, 62000, [(-86, -72), (6, 13)]), axis(-104, 92, 62000, [(-50, -39), (15, 24)])
    X, Y = np.meshgrid(xs, ys)
    D = np.hypot(X, Y)
    wide = np.maximum(*np.meshgrid(np.gradient(xs), np.gradient(ys)))
    # far heights
    h = np.zeros(X.shape)
    lon, lat = LNG + X / KX, LAT + Y / KY
    for n in range(math.floor(lat.min()), math.floor(lat.max()) + 1):
        for e in range(math.floor(lon.min()), math.floor(lon.max()) + 1):
            m = (np.floor(lat) == n) & (np.floor(lon) == e)
            if not m.any():
                continue
            name = f'Copernicus_DSM_COG_10_N{n:02d}_00_W{-e:03d}_00_DEM'
            try:
                with rasterio.open('/vsicurl/' + FAR.format(name)) as d:
                    for k, f in enumerate((1, 4, 16)):  # coarser squares for the wide steps far away
                        q = m & (np.clip(np.floor(np.log(np.maximum(wide / 40, 1)) / np.log(4)), 0, 2) == k)
                        if not q.any():
                            continue
                        a = d.read(1, out_shape=(d.height // f, d.width // f), resampling=rasterio.enums.Resampling.average if f > 1 else rasterio.enums.Resampling.nearest)
                        h[q] = nd.map_coordinates(a, [(n + 1 - lat[q]) * a.shape[0] - .5, (lon[q] - e) * a.shape[1] - .5], order=1, mode='nearest')
            except rasterio.errors.RasterioIOError:
                print(name, 'open sea')
    # near heights
    T = Transformer.from_crs(4326, 3979, always_xy=True)
    cx, cy = T.transform(LNG, LAT)
    with rasterio.open('/vsicurl/' + NEAR) as d:
        w = from_bounds(cx - 3200, cy - 3200, cx + 3200, cy + 3200, d.transform).round_offsets().round_lengths()
        a, t = d.read(1, window=w).astype(float), d.window_transform(w)
    a[a < -100] = 0
    a = nd.gaussian_filter(a, .8)
    px, py = T.transform(lon, lat)
    c, r = ~t * (px, py)
    k = 1 - ease(1800, 2600, D)
    h = h * (1 - k) + nd.map_coordinates(a, [r - .5, c - .5], order=1, mode='nearest') * k
    h = np.nan_to_num(h)
    # the sea
    seas = []
    for q in json.load(open(os.path.join(sys.argv[1], 'water.json'), encoding='utf-8')):
        if q['class'] in ('ocean', 'bay', 'strait', 'sea'):
            g = shapely.transform(shapely.from_geojson(q['g']), lambda p: (p - [LNG, LAT]) * [KX, KY])
            seas.append(shapely.intersection(shapely.make_valid(g), shapely.box(-20000, -14000, 20000, 20000)))
    sea = shapely.union_all([p for g in seas for p in shapely.get_parts(g) if p.geom_type in ('Polygon', 'MultiPolygon')])
    shapely.prepare(sea)
    box = (np.abs(X) < 19000) & (Y > -13000) & (Y < 19000)
    wet = np.where(box, shapely.contains_xy(sea, X, Y), h <= .05)
    edge = np.full(X.shape, 400.)
    m = D < 700
    edge[m] = shapely.distance(shapely.points(X[m], Y[m]), sea.boundary)
    z = np.maximum(h, .35) - ZERO
    # ---------- beside the houses ----------
    houses = [[14, 210], [2, 130], [-3, 90], [-4, 74], [-3, 57], [-1, 43], [9, 20], [10, 2], [6, -14], [-2, -34], [-8, -50], [-11, -62], [-14, -70]]
    off, _, _ = along(houses, X, Y)
    near = 1 - ease(120, 210, np.hypot(X + 25, Y + 5))
    shore = np.where(wet, 0, edge)
    bog = -ZERO + .45 + 2.45 * ease(2, 60, shore) + .10 * bumps(X, Y, 7, 3) + .06 * bumps(X, Y, 2.7, 4)  # wet peat, hummocks and hollows
    aside = X - np.interp(Y, [p[1] for p in houses[::-1]], [p[0] for p in houses[::-1]])
    east = aside > 0
    raised = .35 + .10 * bumps(X, Y, 9, 5) + ease(14, 70, off) * .9
    k = ease(-7, 7, aside)
    land = raised * k + bog * (1 - k)
    # the terrace: level where the houses stand, a low step down to the bog
    t = 1 - np.where(east, ease(11, 20, off), ease(9.5, 14.5, off + .5 * bumps(X, Y, 6, 6)))
    land = land * (1 - t) + (.03 * bumps(X, Y, 5, 7)) * t
    z = z * (1 - near) + land * near
    # J's bank and the brook
    brook = [[-86.5, 46.2]] + plan['brook'][1:]
    inland = json.load(open(os.path.join(sys.argv[1], 'brook.json'), encoding='utf-8'))
    brook = brook + inland
    q, at, run = along(brook, X, Y)
    s0 = np.array([0, 40, 100, 160, 230, 300, 420, 960])
    top = np.array([-4.2, -3.75, -3.35, -3.05, -2.7, -2.3, -1.5, 1.2])
    water = np.interp(at, s0, top)
    half = 1.5 + .5 * np.sin(at / 9.) + 1.6 * (1 - ease(0, 45, at))
    bank = water - .45 + .55 * ease(half - .8, half + .5, q) + 1.25 * ease(half + .3, half + 3.6, q)
    k = 1 - ease(half + 2.4, half + 8, q)
    z = np.where(at < run - 1, np.minimum(z, bank * k + z * (1 - k)), z)
    def dig(z, ring, way, floor, rim, wide, climb):
        g, p = shapely.Polygon(ring), shapely.points(X, Y)
        r = shapely.distance(p, g)
        z = z + (rim - z) * (1 - ease(1.5, 6, r)) if rim is not None else z  # level ground round it
        z = floor + (z - floor) * ease(.25, 1.0, r)
        path = shapely.LineString(way)
        k = shapely.line_locate_point(path, p, normalized=True)
        d = shapely.distance(p, path)
        return np.where(d < wide + 1.2, np.minimum(z, floor + (z - floor) * np.clip(k * climb + ease(wide, wide + 1.1, d), 0, 1)), z)
    jz = -1.0
    z = np.where(q > half + .4, dig(z, plan['buildings']['J']['rooms'][0]['ring'], [[-78.3, -44.1], [-74.4, -45.4]], jz - 1.15, jz, 1.3, .25), z)
    z = dig(z, plan['buildings']['E']['rooms'][0]['ring'], [[10.5, 19.9], [10.0, 17.2]], -.5, None, .5, 1)
    # under the sea and on the beach
    beach = -ZERO + .12 + .075 * edge
    z = np.where(~wet & (edge < 14), np.minimum(z, np.maximum(beach, z * ease(5, 14, edge) + beach * (1 - ease(5, 14, edge)))), z)
    z = np.where(wet, -ZERO - np.minimum(.045 * np.where(D < 700, edge, 400), 2.2), z)
    z -= D ** 2 * BEND
    line = []
    for s in np.arange(0, run - 1, 1.6):
        acc = 0
        for (a, b), (c, d) in zip(brook, brook[1:]):
            l = math.hypot(c - a, d - b)
            if acc + l >= s:
                f = (s - acc) / l
                line.append([round(a + (c - a) * f, 2), round(b + (d - b) * f, 2), round(float(np.interp(s, s0, top)), 2), round(1.75 + .5 * math.sin(s / 9.) + 1.6 * (1 - float(ease(0, 45, s))), 2)])
                break
            acc += l
    out = {'_doc': 'Made by terrain.py. Metres above the terrace of the halls, plan axes. brook: x, y, height of the water, half its width.', 'sea': -ZERO, 'bend': BEND, 'furnace': round(jz - 1.15, 2),
           'xs': xs.round(3).tolist(), 'ys': ys.round(3).tolist(), 'h': [[round(float(v), 2 if abs(y) < 900 else 1) for v in row] for y, row in zip(ys, z)], 'brook': line}
    with open(os.path.join(HERE, 'terrain.json'), 'w', encoding='utf-8') as fh:
        json.dump(out, fh, separators=(',', ':'))
        fh.write('\n')
    print('grid', z.shape, 'highest', round(float(z.max())), 'furnace hut', jz - 1.15, 'brook', round(run))
    if len(sys.argv) > 2:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        f, ax = plt.subplots(1, 2, figsize=(22, 11))
        p = ax[0].pcolormesh(xs, ys, z, vmin=-5, vmax=3, cmap='terrain', shading='gouraud')
        ax[0].contour(xs, ys, z, [-4.2, -3, -2, -1, -.3, 0, .5, 1, 2], colors='k', linewidths=.5)
        plt.colorbar(p)
        for b in plan['buildings'].values():
            ax[0].plot(*zip(*b['outline']), 'r')
        ax[0].plot(*np.array(line)[:, :2].T, 'b', lw=1)
        ax[0].set(xlim=(-150, 90), ylim=(-140, 130), aspect='equal')
        ax[1].pcolormesh(xs, ys, np.where(z < -4.1 - D ** 2 * BEND, np.nan, z + D ** 2 * BEND), vmin=0, vmax=300, cmap='terrain')
        ax[1].set(xlim=(-62000, 62000), ylim=(-62000, 62000), aspect='equal')
        plt.savefig(sys.argv[2], dpi=55)


if __name__ == '__main__':
    main()
