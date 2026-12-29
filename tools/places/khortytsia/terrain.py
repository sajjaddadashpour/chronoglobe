"""Make the land round the Sich complex on Khortytsia: terrain.json and town.json.   python terrain.py <folder>     # numpy, scipy, rasterio, shapely

Run once; the results are committed, so the model build needs no network. <folder> holds water, building, infrastructure, land_cover and
land_use as JSON lists of records from Overture Maps (release 2026-12-16; OpenStreetMap and others, ODbL) for 34.93-35.22 E, 47.78-47.94 N.
Heights: Copernicus DEM GLO-30, which knows trees and houses as hills and has one point every 30 m. The level square inside the palisade, the
bank it stands on, the ditch and the bed of the river are ours. z = 0 is the square round the church.
"""
import json
import math
import os
import sys

import numpy as np
import shapely
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
LAT, LNG, BEND = 47.85734, 35.07496, .87 / (2 * 6371000)
KX, KY = 111320 * math.cos(math.radians(LAT)), 111250
FAR = 'https://copernicus-dem-30m.s3.amazonaws.com/{0}/{0}.tif'
REACH = 15000


def ease(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def axis(a, b, step=1.75, grow=1.088):
    core, lo, hi = list(np.arange(a, b + .1, step)), [], []
    for out, v, sign in ((lo, a, -1), (hi, b, 1)):
        s = step
        while abs(v) < REACH:
            s *= grow
            v += sign * s
            out.append(round(v, 1))
    return np.array(lo[::-1] + core + hi, float)


def bumps(X, Y, size, seed):
    g = np.random.default_rng(seed).normal(size=(64, 64))
    return nd.map_coordinates(g, [(Y / size) % 63, (X / size) % 63], order=3, mode='wrap')


def main():
    os.environ['GDAL_DISABLE_READDIR_ON_OPEN'] = 'EMPTY_DIR'
    import rasterio
    folder = sys.argv[1]
    read = lambda n: json.load(open(os.path.join(folder, n + '.json'), encoding='utf-8'))  # noqa: E731
    plane = lambda g: shapely.transform(shapely.from_geojson(json.dumps(g)), lambda p: (p[:, :2] - [LNG, LAT]) * [KX, KY])  # noqa: E731
    plan = json.load(open(os.path.join(HERE, 'plan.json'), encoding='utf-8'))
    xs, ys = axis(-112, 98), axis(-104, 100)
    X, Y = np.meshgrid(xs, ys)
    D = np.hypot(X, Y)
    wide = np.maximum(*np.meshgrid(np.gradient(xs), np.gradient(ys)))
    lon, lat = LNG + X / KX, LAT + Y / KY
    name = 'Copernicus_DSM_COG_10_N{:02d}_00_E{:03d}_00_DEM'
    h = np.zeros(X.shape)
    tiles = {}
    for n in (47, 48):
        for e in (34, 35):
            with rasterio.open('/vsicurl/' + FAR.format(name.format(n, e))) as d:
                tiles[n, e] = d.read(1).astype(float)

    def height(lon, lat, soft):
        out = np.zeros(lon.shape)
        for (n, e), a in tiles.items():
            m = (np.floor(lat) == n) & (np.floor(lon) == e)
            if m.any():
                for s in np.unique(soft[m]):
                    q = m & (soft == s)
                    out[q] = nd.map_coordinates(filtered(n, e, s), [(n + 1 - lat[q]) * a.shape[0] - .5, (lon[q] - e) * a.shape[1] - .5], order=1, mode='nearest')
        return out
    kept = {}

    def filtered(n, e, s):  # the lowest nearby point first: that takes away most trees and houses
        if (n, e, s) not in kept:
            kept[n, e, s] = nd.gaussian_filter(nd.grey_opening(tiles[n, e], 3), s)
        return kept[n, e, s]
    h = height(lon, lat, np.clip(np.round(wide / 40), 1, 12))
    zero = float(np.median(h[D < 60]))
    # water: the river below the dam and the lake above it
    river, lake = [], []
    for w in read('water'):
        g = shapely.make_valid(plane(w['geometry']))
        if g.area > 15000:
            (lake if w['class'] == 'reservoir' and g.area > 5e7 else river).append(g)
    box = shapely.box(-REACH * 1.2, -REACH * 1.2, REACH * 1.2, REACH * 1.2)
    river, lake = (shapely.intersection(shapely.union_all(g), box) for g in (river, lake))
    P = shapely.points(X, Y)
    for g in (river, lake):
        shapely.prepare(g)
    far = lambda g: np.where(shapely.contains(g, P), 1, -1) * shapely.distance(P, g.boundary)  # noqa: E731
    r, u = far(river), far(lake)
    low, up = float(np.percentile(h[(r > 40) & (D < 4000)], 30)), float(np.median(h[(u > 100) & (D < 5000)]))
    print('square', zero, 'river', low, 'lake', up)
    z = np.maximum(h, np.where(u > -60, up, low) + 1.2 * (1 - np.exp(np.minimum(r, 0) / 30))) - zero
    level = low - zero, up - zero
    for d, s in ((r, level[0]), (u, level[1])):
        z = np.where(d > 0, s - np.minimum(.12 * d + .3, 5), np.where(d > -25, np.maximum(np.minimum(z, s + .15 + .55 * -d), s + .1), z))
    # the level ground inside the palisade
    ring = shapely.union_all([shapely.Polygon(plan['fort'] + plan['yard'] + plan['fort2']).buffer(0), shapely.Polygon(plan['fort'] + plan['fort2']).buffer(0), shapely.Polygon(plan['yard']).buffer(0)]).buffer(6).buffer(-6)
    out = shapely.distance(P, ring)
    z = z * ease(4, 70, out) + .05 * bumps(X, Y, 9, 5) * (1 - ease(4, 40, out)) + .22 * bumps(X, Y, 14, 6) * ease(6, 30, out) * (1 - ease(400, 900, D)) * (r < -30)
    pal = shapely.MultiLineString([plan['fort'], plan['yard'], plan['fort2']])
    d = shapely.distance(P, pal)
    gate = np.minimum.reduce([np.hypot(X - a, Y - b) for a, b in ((45.8, -58.1), (-45.2, 48), (-89.2, 58.6))])
    z += .75 * ease(4.2, .6, d) * ease(4.5, 7.5, gate)
    q = shapely.distance(P, shapely.LineString(plan['ditch']))
    z -= 1.3 * ease(3.4, .5, q)
    z -= D ** 2 * BEND
    clip = lambda a: np.clip(a, -9999, 9999).round(1)  # noqa: E731
    near = (np.abs(X) < 9000) & (np.abs(Y) < 9000)
    json.dump({'_doc': 'Made by terrain.py. Metres above the square of the church. river, lake: distance to the shore, more than 0 in the water.', 'river': round(level[0], 2), 'lake': round(level[1], 2), 'bend': BEND,
               'xs': xs.round(2).tolist(), 'ys': ys.round(2).tolist(), 'h': [[round(float(v), 2 if abs(b) < 400 else 1) for v in row] for b, row in zip(ys, z)],
               'shore': [[int(round(v)) for v in row] for row in np.clip(np.where(near | (r > 0), r, -999), -999, 999)], 'upper': [[int(round(v)) for v in row] for row in np.clip(u, -999, 999)]}, open(os.path.join(HERE, 'terrain.json'), 'w'), separators=(',', ':'))
    # the town: houses that can be seen from the island, as plain blocks; woods; the dam and the bridges
    tall = {'apartments': 15, 'industrial': 11, 'commercial': 9, 'office': 14, 'hotel': 20, 'retail': 7, 'school': 11, 'hospital': 15}
    town = []
    for b in read('building'):
        g = plane(b['geometry'])
        c = g.centroid
        dist = math.hypot(c.x, c.y)
        if dist < 260 or dist > 7000 or g.area < 90:
            continue
        H = b.get('height') or (b.get('num_floors') or 0) * 3 or tall.get(b.get('class') or '', 0) or (5 if g.area < 260 else 9 if g.area < 900 else 11)
        q = shapely.get_coordinates(shapely.minimum_rotated_rectangle(g))
        if len(q) < 4:
            continue
        e1, e2 = q[1] - q[0], q[2] - q[1]
        L, W = np.hypot(*e1), np.hypot(*e2)
        a = math.atan2(e1[1], e1[0]) if L >= W else math.atan2(e2[1], e2[0])
        town.append((max(L, W) * float(H) / dist ** 1.35, [round(c.x), round(c.y), round(max(L, W)), round(max(min(L, W), g.area / max(L, W))), round(float(H)), round(math.degrees(a)) % 180]))
    town = [t for _, t in sorted(town, reverse=True)[:3200]]
    shapes = {}
    for w in read('infrastructure'):
        n = (w.get('names') or {}).get('primary') or ''
        if w['class'] == 'bridge' and w['geometry']['type'] == 'LineString':
            p = shapely.get_coordinates(plane(w['geometry']))
            if n in ('I міст Преображенського', 'II міст Преображенського', 'Вантовий міст', 'ДніпроГЕС') or (abs(p[0][0]) > 500 and abs(p[:, 1].min() - 518) < 8):
                shapes.setdefault(n or 'dam', p.round(1).tolist())
    woods = [plane(w['geometry']) for w in read('land_cover') if w['subtype'] == 'forest']
    woods = shapely.intersection(shapely.union_all([shapely.make_valid(g) for g in woods]), shapely.box(-6000, -9000, 6000, 6000))
    wood = np.where(shapely.contains(woods, P), 1, 0)
    json.dump({'_doc': 'Made by terrain.py. houses: x, y, length, width, height, direction. lines: bridges and the dam. wood: 1 where trees grow, on the grid of terrain.json.', 'houses': town, 'lines': shapes, 'wood': [''.join(map(str, row)) for row in wood]}, open(os.path.join(HERE, 'town.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    print(z.shape, len(town), {k: (len(v), v[0], v[-1]) for k, v in shapes.items()})
    if len(sys.argv) > 2:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        f, ax = plt.subplots(1, 2, figsize=(22, 11))
        for x, k, lim in ((ax[0], 130, (-3, 2)), (ax[1], 2600, (level[0] - 5, 30))):
            p = x.pcolormesh(xs, ys, z, vmin=lim[0], vmax=lim[1], cmap='terrain', shading='gouraud')
            x.contour(xs, ys, r, [0], colors='b')
            x.contour(xs, ys, wood, [.5], colors='g', linewidths=.6)
            plt.colorbar(p)
            x.set(xlim=(-k, k), ylim=(-k, k), aspect='equal')
        t = np.array([t[:2] for t in town])
        ax[1].plot(*t.T, 'r.', ms=2)
        for v in shapes.values():
            ax[1].plot(*np.array(v).T, 'k')
        plt.tight_layout()
        plt.savefig(sys.argv[2], dpi=55)


if __name__ == '__main__':
    main()
