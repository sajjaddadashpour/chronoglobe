#!/usr/bin/env python3
"""Cut the ground of Paris from the open Copernicus DEM (30 m) and the course of the Seine from OpenStreetMap into terrain.json and plan.json.

    python3 -m pip install numpy scipy rasterio shapely
    python3 tools/places/notre-dame/terrain.py N48_E002.tif water.json      # run once; the results are committed

The tile: https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N48_00_E002_00_DEM/... ; water.json: the water features of Overture Maps
(release 2026-12-16; (c) OpenStreetMap contributors, ODbL) as a list of records with a GeoJSON geometry.
x runs along the church from west to east, y to its left hand, north; the middle of the crossing is 0, 0. The axis of the church points 115.1 degrees
from true north, measured on the towers and the spire in OpenStreetMap. z = 0 is the parvis, taken as 33 m above the sea.
The radar saw the roofs of today's city: they are smoothed away, so the ground is right to a few metres and no better.
"""
import json
import math
import os
import sys

import numpy as np
import rasterio
from scipy.ndimage import gaussian_filter, map_coordinates, minimum_filter
from shapely.affinity import affine_transform
from shapely.geometry import box, shape
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
LAT, LNG, TURN, ZERO, BEND = 48.85299, 2.34996, math.radians(25.12), 33., .87 / (2 * 6371000)
KY, KX = 111132.9 - 559.8 * math.cos(2 * math.radians(LAT)), 111412.8 * math.cos(math.radians(LAT))
C, S = math.cos(TURN), math.sin(TURN)


def axis(parts, reach, grow):
    """Coordinates: parts is [(from, to, step)...] side by side; beyond them the steps grow."""
    v = [p for a, b, s in parts for p in np.arange(a, b - 1e-6, s)] + [parts[-1][1]]
    s, w = parts[-1][2], v[-1]
    while w < reach:
        s *= grow
        w += s
        v.append(w)
    s, w = parts[0][2], v[0]
    while w > -reach:
        s *= grow
        w -= s
        v.insert(0, w)
    return np.array(v)


def main(tile, water):
    with rasterio.open(tile) as f:
        a, t = f.read(1).astype(float), f.transform
    low, far = gaussian_filter(minimum_filter(gaussian_filter(a, .6), 7), 5), gaussian_filter(minimum_filter(a, 5), 3)
    xs = axis([(-700, -130, 9), (-130, 90, 2.5), (90, 260, 7)], 26000, 1.10)
    ys = axis([(-300, -96, 9), (-96, 60, 2.5), (60, 260, 7)], 26000, 1.10)
    X, Y = np.meshgrid(xs, ys)
    E, N = X * C + Y * S, -X * S + Y * C  # to true east and north
    c, r = (LNG + E / KX - t.c) / t.a - .5, (LAT + N / KY - t.f) / t.e - .5
    q = lambda z: map_coordinates(z, [np.clip(r, 0, a.shape[0] - 1), np.clip(c, 0, a.shape[1] - 1)], order=1, mode='nearest')
    d = np.hypot(X, Y)
    k = np.clip((d - 2500) / 2500, 0, 1)
    h = q(low) * (1 - k) + q(far) * k - ZERO - BEND * d ** 2
    json.dump({'_doc': 'Written by terrain.py from Copernicus DEM GLO-30. Do not edit.', 'xs': [round(v, 1) for v in xs], 'ys': [round(v, 1) for v in ys], 'h': [[round(v, 1) for v in row] for row in h.tolist()]},
              open(os.path.join(HERE, 'terrain.json'), 'w'), separators=(',', ':'))
    T = lambda g: affine_transform(g, [KX * C, -KY * S, KX * S, KY * C, -(LNG * KX * C - LAT * KY * S), -(LNG * KX * S + LAT * KY * C)])
    w = [T(shape(o['geometry'])).buffer(0) for o in json.load(open(water, encoding='utf-8')) if (o['names'] or '').startswith('La Seine') and 'Polygon' in o['geometry']['type']]
    w = unary_union(w).intersection(box(-7500, -9000, 9500, 1500)).buffer(0)
    near = box(-1500, -900, 1300, 900)
    w = unary_union([w.intersection(near).simplify(1.5), w.difference(near).simplify(15).buffer(.5)]).buffer(0)
    w = max(w.geoms, key=lambda g: g.area) if w.geom_type == 'MultiPolygon' else w
    R = lambda ring: [[round(x, 1), round(y, 1)] for x, y in ring.coords[:-1]]
    json.dump({'_doc': 'Written by terrain.py. (c) OpenStreetMap contributors, ODbL 1.0, through Overture Maps 2026-12-16: the banks of today. land.mjs gives the islands their shape of about 1258.',
               'river': R(w.exterior), 'islands': [R(i) for i in w.interiors if i.length > 150]}, open(os.path.join(HERE, 'plan.json'), 'w'), separators=(',', ':'))
    print(len(xs), len(ys), 'heights', h[(d < 100)].mean().round(1), h.max().round(), h.min().round(), 'river', len(w.exterior.coords), [len(i.coords) for i in w.interiors])
    for n, (x, y) in {'Ste-Genevieve': (0, 0)}.items():
        pass
    i = np.unravel_index(np.argmax(np.where(d < 5000, h, -99)), h.shape)
    print('highest near', xs[i[1]], ys[i[0]], h[i])


if __name__ == '__main__':
    main(*sys.argv[1:3])
