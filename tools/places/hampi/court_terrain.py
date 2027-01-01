#!/usr/bin/env python3
"""Cut the land round the king's court at Hampi into court.json.

    python3 -m pip install numpy scipy rasterio
    python3 tools/places/hampi/court_terrain.py     # reads the heights from the open AWS store

Plan: x to the east, y to the north, metres, zero in the middle of the great platform, z = 0 the ground of the court, 437 m above the sea in the survey.
Heights are Copernicus DEM GLO-30. Where exactly the platform stands was not found in a source we could open: its place is ours to within about a hundred metres.
The river is the level sheet of water that the survey shows; here it lies at one height.
"""
import json
import os

import numpy as np
import rasterio
from scipy.ndimage import binary_opening, gaussian_filter, map_coordinates

HERE = os.path.dirname(os.path.abspath(__file__))
KX, KY, ZERO = 107370., 110650., 437.
LAT, LNG, RIVER = 15.3186, 76.4713, -33.
URL = '/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_{0}_00_{1}_00_DEM/Copernicus_DSM_COG_10_{0}_00_{1}_00_DEM.tif'


def main():
    a = np.vstack([np.hstack([rasterio.open(URL.format(n, e)).read(1).astype(float) for e in ('E075', 'E076')]) for n in ('N15', 'N14')])
    r0, c0 = (16 - LAT) * 3600 - .5, (LNG - 75) * 3600 - .5
    wet = (np.hypot(*np.gradient(a)) < .03) & (a < 425)
    wet = gaussian_filter(binary_opening(wet, iterations=1).astype(float), .8)
    out = {'_doc': __doc__.split('\n')[0] + ' Produced using Copernicus WorldDEM-30, DLR e.V. 2010-2014 and Airbus Defence and Space 2014-2018, provided under COPERNICUS by the European Union and ESA; all rights reserved. Metres above the ground of the court. Rows run from south to north.', 'river': RIVER, 'rings': []}

    def at(q, x, y):
        return map_coordinates(q, [r0 - y / KY * 3600, c0 + x / KX * 3600], order=1, mode='nearest')
    for reach, step, blur in ((1500, 20, .7), (6000, 75, .8), (36000, 1200, 12.)):
        s = np.linspace(-reach, reach, int(2 * reach / step) + 1)
        X, Y = np.meshgrid(s, s)
        h = at(gaussian_filter(a, blur), X, Y) - ZERO
        h = np.maximum(h, RIVER + 2.5)
        if reach < 9000:
            w = np.clip(at(wet, X, Y) * 2.2 - .35, 0, 1)
            h = h * (1 - w) + (RIVER - 2) * w
        h -= (X ** 2 + Y ** 2) * .87 / (2 * 6371000) * (reach > 9000)
        out['rings'].append({'r': reach, 'step': step, 'h': [[round(float(v), 1) for v in row] for row in h]})
        print(reach, h.shape, h.min().round(1), h.max().round(1))
        if reach == 6000:
            np.save('/tmp/h/c/h6.npy', h)
    with open(os.path.join(HERE, 'court.json'), 'w', encoding='utf-8') as fh:
        json.dump(out, fh, separators=(',', ':'))
        fh.write('\n')


if __name__ == '__main__':
    main()
