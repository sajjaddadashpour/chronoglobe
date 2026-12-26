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

HERE = os.path.dirname(os.path.abspath(__file__))
PLACE = json.load(open(os.path.join(HERE, '..', '..', '..', 'public', 'places', 'persepolis', 'place.json'), encoding='utf-8'))
URL = '/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/{0}/{0}.tif'
TILES = [(n, e) for n in (29, 30) for e in (52, 53)]
COURT = 1625.0  # DEM height of the terrace court, metres


def axis():
    """Every 12 m near the terrace, then ever wider steps out to the mountains round the plain."""
    near, far, step = list(np.arange(-360, 361, 12.0)), [], 14.0
    v = 360.0
    while v < 26000:
        step *= 1.16
        v += step
        far.append(round(v))
    return np.array([-v for v in reversed(far)] + near + far, float)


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
    dem = np.zeros((7200, 7200))  # the four 1 degree tiles, 1 arc second, north at the top
    for n, e in TILES:
        name = f'Copernicus_DSM_COG_10_N{n:02d}_00_E{e:03d}_00_DEM'
        with rasterio.open(URL.format(name)) as d:
            dem[(30 - n) * 3600:(31 - n) * 3600, (e - 52) * 3600:(e - 51) * 3600] = d.read(1)
    low = [dem]  # the same ground, averaged over ever larger squares, for the distant steps
    while low[-1].shape[0] > 450:
        a = low[-1]
        low.append(a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2).mean((1, 3)))
    r0, c0 = int((31 - lat0) * 3600) - 110, int((lng0 - 52) * 3600) - 110
    part = dem[r0:r0 + 220, c0:c0 + 220]
    dem[r0:r0 + 220, c0:c0 + 220] = np.where(part < COURT - 6, np.minimum(blur(part, 40), COURT - 6), part)

    def sample(x, y):  # plan metres -> DEM height
        e, n = x * math.cos(rot) - y * math.sin(rot), x * math.sin(rot) + y * math.cos(rot)
        k = int(max(0, min(len(low) - 1, math.log2(max(1, math.hypot(x, y) * .16 / 60)))))
        a, f = low[k], 2 ** k
        c, r = (lng0 + e / kx - 52) * 3600 / f - .5, (31 - lat0 - n / ky) * 3600 / f - .5
        c, r = min(max(c, 0), a.shape[1] - 2), min(max(r, 0), a.shape[0] - 2)
        i, j = int(r), int(c)
        u, v = c - j, r - i
        return ((a[i, j] * (1 - u) + a[i, j + 1] * u) * (1 - v) + (a[i + 1, j] * (1 - u) + a[i + 1, j + 1] * u) * v) - COURT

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
