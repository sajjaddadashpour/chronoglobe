#!/usr/bin/env python3
"""Cut the land round Tang Chang'an from the open Copernicus DEM (30 m) into terrain.json.

    python3 -m pip install numpy scipy rasterio
    python3 tools/places/changan/terrain.py FOLDER      # FOLDER holds the four tiles; run once; the result is committed

The tiles: Copernicus_DSM_COG_10_N33_00_E108_00_DEM.tif and N34 E108, N33 E109, N34 E109, from https://copernicus-dem-30m.s3.amazonaws.com/
x runs to true east and y to true north from the north-east crossroads of the West Market; z = 0 is the street there.
A modern city of many millions stands on the plain, so the radar shows its towers. Within 16 km each spot therefore takes the height of the lowest ground
round it (the 8th part in a hundred of a square of about 450 m), smoothed: that brings back the ridges and tablelands, but not single banks and gullies.
The market and the ward beside it are laid level. The Qinling mountains to the south are as measured. The world's roundness is taken off.
"""
import json
import math
import os
import sys

import numpy as np
import rasterio
from scipy.ndimage import gaussian_filter, map_coordinates, percentile_filter

HERE = os.path.dirname(os.path.abspath(__file__))
LAT, LNG, BEND = 34.2475, 108.9100, .87 / (2 * 6371000)


def axis(near, step, city, wide, reach, grow):
    out, v, d = [0.], 0., step
    while v < reach:
        if v >= city:
            d *= grow
        elif v >= near:
            d = wide
        v += d
        out.append(v)
    return np.array([-v for v in out[:0:-1]] + out)


def main(folder):
    tile = {}
    for a in (33, 34):
        for b in (108, 109):
            with rasterio.open(os.path.join(folder, f'Copernicus_DSM_COG_10_N{a}_00_E{b}_00_DEM.tif')) as d:
                tile[a, b] = (d.read(1).astype(float), d.transform)
    a = np.block([[tile[34, 108][0], tile[34, 109][0]], [tile[33, 108][0], tile[33, 109][0]]])
    t = tile[34, 108][1]
    ky, kx = 111132.9 - 559.8 * math.cos(2 * math.radians(LAT)), 111412.8 * math.cos(math.radians(LAT))
    low, far = gaussian_filter(a, 5), gaussian_filter(a, .7)
    r0, r1, c0, c1 = [int(v) for v in ((LAT + 20000 / ky - t.f) / t.e, (LAT - 20000 / ky - t.f) / t.e, (LNG - 20000 / kx - t.c) / t.a, (LNG + 20000 / kx - t.c) / t.a)]
    low[r0:r1, c0:c1] = gaussian_filter(percentile_filter(a[r0:r1, c0:c1], 8, size=(15, 17)), 5)
    xs = axis(900, 60, 10000, 160, 62000, 1.09)
    ys = axis(900, 60, 10000, 160, 62000, 1.09)
    X, Y = np.meshgrid(xs, ys)
    c, r = (LNG + X / kx - t.c) / t.a - .5, (LAT + Y / ky - t.f) / t.e - .5
    q = lambda z: map_coordinates(z, [r, c], order=1, mode='nearest')
    d = np.hypot(X, Y)
    base = q(low)[np.argmin(abs(ys)), np.argmin(abs(xs))]
    k = np.clip((d - 13000) / 4000, 0, 1)
    h = q(low) * (1 - k) + q(far) * k - base
    s = np.clip(np.maximum(np.maximum(-800 - X, X - 480), np.maximum(-820 - Y, Y - 1400)) / 700, 0, 1)
    h = h * s * s * (3 - 2 * s) - BEND * d ** 2 * (d > 3000)
    with open(os.path.join(HERE, 'terrain.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'_doc': 'Written by terrain.py from Copernicus DEM GLO-30. Do not edit.', 'xs': [round(v, 1) for v in xs], 'ys': [round(v, 1) for v in ys],
                   'h': [[round(v, 1) for v in row] for row in h.tolist()]}, f, separators=(',', ':'))
        f.write('\n')
    print(len(xs), len(ys), 'street above the sea', base, 'highest', h.max(), 'at', X.ravel()[h.argmax()], Y.ravel()[h.argmax()])


if __name__ == '__main__':
    main(sys.argv[1])
