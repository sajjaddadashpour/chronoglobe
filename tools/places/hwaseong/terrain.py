#!/usr/bin/env python3
"""Cut the ground round Hwaseong from the open Copernicus DEM (30 m) into terrain.json.

    python3 -m pip install numpy scipy rasterio
    python3 tools/places/hwaseong/terrain.py E127.tif E126.tif      # run once; the result is committed

The tiles: https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N37_00_E127_00_DEM/... and ..._E126_00_DEM/...
x runs to true east and y to true north from the middle of the north water gate; z = 0 is 55.5 m above the sea, about the street beside the gate.
The radar saw the roofs and trees of today's city. They are smoothed away, so heights near the walk are right to a few metres and no better.
The bed of the stream, the pond, the rock under the pavilion and the banks behind the wall are shaped in land.mjs, after the building record.
"""
import json
import os
import sys

import numpy as np
import rasterio
from scipy.ndimage import gaussian_filter, map_coordinates, minimum_filter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
LAT, LNG, KX, KY = 37.28765, 127.0174, None, None
ZERO, BEND = 55.5, .87 / (2 * 6371000)


def axis(lo, hi, step, reach, grow=1.13):
    side = lambda v, s: [v := v + s * (d := step * grow ** k) for k in range(1, 200) if abs(v) < reach]
    return np.array(side(lo, -1)[::-1] + list(np.arange(lo, hi + 1, step, float)) + side(hi, 1))


def main(east, west):
    import math
    ky, kx = 111132.9 - 559.8 * math.cos(2 * math.radians(LAT)), 111412.8 * math.cos(math.radians(LAT))
    with rasterio.open(west) as w, rasterio.open(east) as e:
        a = np.hstack([w.read(1), e.read(1)]).astype(float)
        t = w.transform
    low, far = gaussian_filter(minimum_filter(a, 3), 1.0), gaussian_filter(a, .5)
    xs, ys = axis(-375, 261, 3, 30000), axis(-126, 240, 3, 30000)
    X, Y = np.meshgrid(xs, ys)
    c, r = (LNG + X / kx - t.c) / t.a - .5, (LAT + Y / ky - t.f) / t.e - .5
    q = lambda z: map_coordinates(z, [r, c], order=1, mode='nearest')
    d = np.hypot(X, Y)
    k = np.clip((d - 1700) / 1500, 0, 1)
    h = q(low) * (1 - k) + q(far) * k - ZERO - BEND * d ** 2
    with open(os.path.join(HERE, 'terrain.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'_doc': 'Written by terrain.py from Copernicus DEM GLO-30. Do not edit.', 'xs': [round(v, 1) for v in xs], 'ys': [round(v, 1) for v in ys],
                   'h': [[round(v, 1) for v in row] for row in h.tolist()]}, f, separators=(',', ':'))
        f.write('\n')
    print(len(xs), len(ys), 'highest', h.max(), 'lowest', h.min())


if __name__ == '__main__':
    main(*sys.argv[1:3])
