#!/usr/bin/env python3
"""Cut the land round the lake works near Hospet into land.json.

    python3 -m pip install numpy scipy rasterio
    python3 tools/places/hampi/terrain.py [folder with the four Copernicus tiles]     # without a folder it reads them from the open AWS store

Plan: x along the bank, from the south-western hill to the north-eastern one; y across it, to the side where the water was to be let out; zero in the
middle of the gap that is shown as broken. z = 0 is the ground below the bank, 494 m above the sea in the survey.
Heights are Copernicus DEM GLO-30. The survey shows the land of today, so three things are taken off here: the bank itself (model.mjs puts it back as it
may have stood), the silt that has gathered behind it (ours: nine metres at the bank, nothing 1.5 km further up), and the Tungabhadra reservoir of 1953 in the west, whose
water hides the old valley (ours: the ground falls gently from its shore to the river).
"""
import json
import math
import os
import sys

import numpy as np
import rasterio
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates

HERE = os.path.dirname(os.path.abspath(__file__))
KX, KY, ZERO, TURN = 107400., 110650., 494., math.radians(36.3)
LAT0, LNG0 = 15.2465, 76.3605
C0, S0 = math.cos(math.radians(33.69)), math.sin(math.radians(33.69))
E0, N0 = 620 * C0 + 84 * S0, 620 * S0 - 84 * C0  # the middle of the gap, in metres from the survey's first point
LAT, LNG = LAT0 + N0 / KY, LNG0 + E0 / KX
URL = '/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_{0}_00_{1}_00_DEM/Copernicus_DSM_COG_10_{0}_00_{1}_00_DEM.tif'


def ease(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def main():
    big = {}
    for a in ('N15', 'N14'):
        for b in ('E075', 'E076'):
            p = os.path.join(sys.argv[1], f'{a}_{b}.tif') if len(sys.argv) > 1 else URL.format(a, b)
            big[a, b] = rasterio.open(p).read(1).astype(float)
    a = np.vstack([np.hstack([big[n, 'E075'], big[n, 'E076']]) for n in ('N15', 'N14')])
    r0, c0 = (16 - LAT) * 3600 - .5, (LNG - 75) * 3600 - .5
    lake = (np.abs(a - gaussian_filter(a, 2)) < .02) & (a > 485) & (a < 512)
    lake = gaussian_filter(lake.astype(float), 3) > .6
    d = distance_transform_edt(lake) * 30
    a = a - np.minimum(26, .012 * d)
    print('lake', lake.sum() * 9e-4, 'km2', 'origin', LAT, LNG)
    out = {'_doc': __doc__.split('\n')[0] + ' Produced using Copernicus WorldDEM-30, DLR e.V. 2010-2014 and Airbus Defence and Space 2014-2018, provided under COPERNICUS by the European Union and ESA; all rights reserved. Metres above the ground below the bank. Rows run from low y to high y.', 'rings': []}

    def at(q, x, y):
        e, n = x * math.cos(TURN) - y * math.sin(TURN), x * math.sin(TURN) + y * math.cos(TURN)
        return map_coordinates(q, [r0 - n / KY * 3600, c0 + e / KX * 3600], order=1, mode='nearest') - ZERO
    for reach, step, blur in ((1300, 20, .6), (6000, 100, 1.2), (36000, 1200, 12.)):
        s = np.linspace(-reach, reach, int(2 * reach / step) + 1)
        X, Y = np.meshgrid(s, s)
        q = gaussian_filter(a, blur)
        h = at(q, X, Y)
        if reach < 9000:
            silt = 9 * np.exp(-np.clip(-Y - 60, 0, None) / 620) * ease(-30, -90, Y) * ease(34, 22, h) * ease(700, 560, np.abs(X - 10))
            lo, hi = at(q, X, np.full_like(Y, -125.)), at(q, X, np.full_like(Y, 105.))
            lo = lo - 8 * ease(34, 22, lo)
            t = (Y + 125) / 230
            flat = lo * (1 - t) + hi * t
            on = ease(-135, -115, Y) * ease(115, 95, Y) * ease(-640, -560, X) * ease(640, 570, X)
            h = (h - silt) * (1 - on) + np.minimum(flat, h) * on
        h -= (X ** 2 + Y ** 2) * .87 / (2 * 6371000)
        out['rings'].append({'r': reach, 'step': step, 'h': [[round(float(v), 1) for v in row] for row in h]})
        print(reach, h.shape, h.min().round(1), h.max().round(1))
        if reach == 1300:
            for y in range(-300, 301, 50):
                print(y, [round(float(h[int((y + reach) / step), int((x + reach) / step)]), 1) for x in range(-700, 701, 100)])
    with open(os.path.join(HERE, 'land.json'), 'w', encoding='utf-8') as fh:
        json.dump(out, fh, separators=(',', ':'))
        fh.write('\n')


if __name__ == '__main__':
    main()
