#!/usr/bin/env python3
"""Cut the land round Shushtar into land.json: heights, and where rivers, canals and roads run.

    python3 -m pip install numpy scipy rasterio
    python3 tools/places/shushtar/terrain.py <folder with the four Copernicus tiles>

Plan: x to true east, y to true north, zero over the mill gorge (32.0455 N, 48.8585 E). z = 0 is the water below the mills.
Heights are Copernicus DEM GLO-30. Its radar sees the roofs of today's town and the crowns of trees, and it cannot look down into a gorge forty metres
wide, so the town is lowered and smoothed here, and rivers, canals and the gorge are cut in land.mjs. The rivers are traced from OpenStreetMap (ODbL).
"""
import json
import os
import sys

import numpy as np
import rasterio
from scipy.ndimage import gaussian_filter, map_coordinates

HERE = os.path.dirname(os.path.abspath(__file__))
LAT, LNG, KX, KY, ZERO = 32.0455, 48.8585, 94420., 110900., 29.5
TILES = {(31, 48): 'N31_00_E048', (31, 49): 'N31_00_E049', (32, 48): 'N32_00_E048', (32, 49): 'N32_00_E049'}


def main():
    big = {}
    for key, name in TILES.items():
        f = os.path.join(sys.argv[1], name + '.tif')
        big[key] = rasterio.open(f if os.path.exists(f) else os.path.join(sys.argv[1], 'dem.tif')).read(1).astype(float)
    a = np.vstack([np.hstack([big[32, 48], big[32, 49]]), np.hstack([big[31, 48], big[31, 49]])])  # 1 arc second, north at the top
    r0, c0 = (33 - LAT) * 3600, (LNG - 48) * 3600
    mx, my = KX / 3600, KY / 3600
    at = lambda q, x, y: map_coordinates(q, [r0 - y / my, c0 + x / mx], order=1, mode='nearest')
    town = gaussian_filter(np.minimum(a, gaussian_filter(a, 1.6)), 1.6)
    out = {'_doc': 'Made by terrain.py from Copernicus DEM GLO-30 (free, credit: produced using Copernicus WorldDEM-30, DLR e.V. 2010-2014 and Airbus Defence and Space 2014-2018, provided under COPERNICUS by the European Union and ESA). Metres above the water below the mills. Rows run south to north.', 'rings': []}
    for reach, step, blur in ((2400, 30, None), (12000, 200, 3.), (45000, 1500, 14.)):
        n = int(2 * reach / step) + 1
        s = np.linspace(-reach, reach, n)
        X, Y = np.meshgrid(s, s)
        h = at(town if blur is None else gaussian_filter(a, blur), X, Y) - ZERO
        if blur is None:  # roofs and trees of the town of today, about four metres
            k = np.clip((X + 1150) / 250, 0, 1) * np.clip((1000 - X) / 200, 0, 1) * np.clip((520 - Y) / 80, 0, 1) * np.clip((Y + 1700) / 200, 0, 1)
            h -= 4 * k
        h -= (X ** 2 + Y ** 2) * .87 / (2 * 6371000)
        out['rings'].append({'r': reach, 'step': step, 'h': [[round(float(v), 1) for v in row] for row in h]})
        print(reach, h.shape, h.min().round(1), h.max().round(1))
    with open(os.path.join(HERE, 'land.json'), 'w', encoding='utf-8') as fh:
        json.dump(out, fh, separators=(',', ':'))
        fh.write('\n')


if __name__ == '__main__':
    main()
