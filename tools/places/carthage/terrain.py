#!/usr/bin/env python3
"""Cut the ground round the harbours of Carthage from the open Copernicus DEM (30 m) into terrain.json.

    python3 -m pip install numpy scipy rasterio
    python3 tools/places/carthage/terrain.py TILE.tif      # run once; the result is committed

The tile: https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N36_00_E010_00_DEM/Copernicus_DSM_COG_10_N36_00_E010_00_DEM.tif
x runs to true east and y to true north from the centre of the round harbour; z = 0 is the sea of the second century BCE, taken
half a metre below the sea of today (Hurst 1979: the Punic quay's top lies .36 to .55 m under today's water).
The radar saw roofs and trees of the modern town. These are smoothed away, so the hills are right to a few metres and no better.
The shore, the basins and the level ground beside them are cut in land.mjs. The world's roundness is taken off far away.
"""
import json
import math
import os
import sys

import numpy as np
import rasterio
from scipy.ndimage import gaussian_filter, map_coordinates, minimum_filter

HERE = os.path.dirname(os.path.abspath(__file__))
LAT, LNG = 36.84504, 10.32556
BEND = .87 / (2 * 6371000)
SEA = .5


def axis(lo, hi, step, reach, grow=1.15):
    mid = list(np.arange(lo, hi + 1, step, float))
    out, d, v = [], step, hi
    while v < reach:
        d *= grow
        v += d
        out.append(v)
    left, d, v = [], step, lo
    while v > -reach:
        d *= grow
        v -= d
        left.append(v)
    return np.array(left[::-1] + mid + out)


def main(path):
    with rasterio.open(path) as d:
        a, t = d.read(1).astype(float), d.transform
    ky, kx = 111132.9 - 559.8 * math.cos(2 * math.radians(LAT)), 111412.8 * math.cos(math.radians(LAT))
    water = a < .4
    low = gaussian_filter(minimum_filter(a, 5), 2.2)  # the town's roofs are taken off, then the steps are smoothed
    far = gaussian_filter(minimum_filter(a, 3), .8)
    xs, ys = axis(-480, 420, 12, 42000), axis(-700, 1070, 12, 42000)
    X, Y = np.meshgrid(xs, ys)
    c, r = (LNG + X / kx - t.c) / t.a - .5, (LAT + Y / ky - t.f) / t.e - .5
    q = lambda z, o=1: map_coordinates(z, [r, c], order=o, mode='nearest')
    d = np.hypot(X, Y)
    k = np.clip((d - 3500) / 3000, 0, 1)
    h = q(low) * (1 - k) + q(far) * k + SEA
    wet = q(water.astype(float))
    h = np.where(wet > .5, -3., np.maximum(h, .7))
    out = (c < 0) | (c > a.shape[1] - 1) | (r < 0) | (r > a.shape[0] - 1)
    h[out & (X > 0)] = -3.
    h -= BEND * d ** 2 * (h > -2.9)
    with open(os.path.join(HERE, 'terrain.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'_doc': 'Written by terrain.py from Copernicus DEM GLO-30. Do not edit.', 'xs': [round(v, 1) for v in xs], 'ys': [round(v, 1) for v in ys],
                   'h': [[round(v, 1 if abs(v) > 60 else 2) for v in row] for row in h.tolist()]}, f, separators=(',', ':'))
        f.write('\n')
    print(len(xs), len(ys), 'highest', h.max(), 'Byrsa', h[np.argmin(abs(ys - 905)), np.argmin(abs(xs + 190))])


if __name__ == '__main__':
    main(sys.argv[1])
