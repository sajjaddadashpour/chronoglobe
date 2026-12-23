#!/usr/bin/env python3
"""Cut the ground around the Persepolis terrace from the open Copernicus DEM (30 m) into terrain.json.

Run once; the result is committed, so the model build needs no network:
    python3 -m pip install rasterio numpy
    python3 tools/places/persepolis/terrain.py

Heights are metres above the terrace court (the plain is about -12). Two surfaces are written:
  cut   the ground with the terrace footprint lowered, so the terrace model stands in it
  bare  the footprint filled smoothly from the ground around it: a guess at the slope before 518 BCE
The DEM is a modern surface model, so trees and buildings on the plain are smoothed away.
"""
import json
import math
import os

import numpy as np
import rasterio
from rasterio.windows import from_bounds

HERE = os.path.dirname(os.path.abspath(__file__))
PLACE = json.load(open(os.path.join(HERE, '..', '..', '..', 'public', 'places', 'persepolis', 'place.json'), encoding='utf-8'))
URL = ('/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N29_00_E052_00_DEM/'
       'Copernicus_DSM_COG_10_N29_00_E052_00_DEM.tif')
COURT = 1625.0  # DEM height of the terrace court, metres


def axis():
    near = np.arange(-360, 361, 12.0)
    far = [420, 500, 600, 720, 860, 1020, 1200, 1400, 1650, 1950]
    return np.array([-v for v in reversed(far)] + list(near) + far)


def inside(poly, x, y):
    c = False
    j = len(poly) - 1
    for i in range(len(poly)):
        (xi, yi), (xj, yj) = poly[i], poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            c = not c
        j = i
    return c


def blur(a, n):
    for _ in range(n):
        p = np.pad(a, 1, mode='edge')
        a = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 4 * a) / 8
    return a


def main():
    fr = PLACE['frame']
    lat0, lng0 = fr['origin']['lat'], fr['origin']['lng']
    rot = math.radians(fr['plan_north_west_of_true_north_deg'])
    kx, ky = 111320 * math.cos(math.radians(lat0)), 110860
    xs = ys = axis()
    with rasterio.open(URL) as d:
        w = from_bounds(lng0 - .035, lat0 - .03, lng0 + .035, lat0 + .03, d.transform)
        dem, t = d.read(1, window=w).astype(float), d.window_transform(w)
    flat = blur(dem, 40)
    dem = np.where(dem < COURT - 6, np.minimum(flat, COURT - 6), dem)

    def sample(x, y):  # plan metres -> DEM height
        e, n = x * math.cos(rot) - y * math.sin(rot), x * math.sin(rot) + y * math.cos(rot)
        c, r = ~t * (lng0 + e / kx, lat0 + n / ky)
        c, r = min(max(c - .5, 0), dem.shape[1] - 2), min(max(r - .5, 0), dem.shape[0] - 2)
        i, j = int(r), int(c)
        u, v = c - j, r - i
        return ((dem[i, j] * (1 - u) + dem[i, j + 1] * u) * (1 - v) + (dem[i + 1, j] * (1 - u) + dem[i + 1, j + 1] * u) * v) - COURT

    h = np.array([[sample(x, y) for x in xs] for y in ys])
    poly = PLACE['terrace_outline']
    foot = np.array([[inside(poly, x, y) for x in xs] for y in ys])
    ring = np.array([[any(inside(poly, x + a, y + b) for a in (-30, 0, 30) for b in (-30, 0, 30)) for x in xs] for y in ys])
    X, Y = np.meshgrid(xs, ys)
    east = X > 200
    # 30 m cells smear the terrace over the plain beside it, so the ground near the west and south walls is level.
    skirt = (X < 60) & (X > -190) & (Y < 330) & (Y > -330) | (X < 150) & (Y < -200) & (Y > -330) & (X > -190)
    bare = np.where(ring, 0, h)
    for _ in range(4000):
        p = np.pad(bare, 1, mode='edge')
        bare = np.where(ring, (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4, h)
    cut = np.where((ring & ~east) | skirt, np.minimum(h, -12.0), h)
    cut = np.where(ring & east & ~foot, np.maximum(np.minimum(h, 4), 0), cut)
    cut = np.where(foot, -13.0, cut)
    out = {'_doc': 'Made by tools/places/persepolis/terrain.py from Copernicus DEM GLO-30. Metres above the terrace court, plan axes.',
           'xs': xs.tolist(), 'ys': ys.tolist(),
           'cut': [[round(float(v), 1) for v in r] for r in cut], 'bare': [[round(float(v), 1) for v in r] for r in bare]}
    with open(os.path.join(HERE, 'terrain.json'), 'w', encoding='utf-8') as fh:
        json.dump(out, fh, separators=(',', ':'))
        fh.write('\n')
    print('grid', cut.shape, 'plain', round(float(np.median(cut[:, 10:20])), 1), 'peak', round(float(cut.max())))


if __name__ == '__main__':
    main()
