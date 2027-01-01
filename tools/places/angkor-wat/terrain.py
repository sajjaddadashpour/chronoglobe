#!/usr/bin/env python3
"""The hills round Angkor from the open Copernicus DEM (30 m), written to terrain.json.

    python tools/places/angkor-wat/terrain.py <Copernicus_DSM_COG_10_N13_00_E103_00_DEM.tif>     # numpy, scipy, OpenImageIO

The DEM is a modern surface model: over the plain it shows today's treetops, not the ground. So only what stands clearly above
the plain is kept, which leaves the hills (Phnom Bakheng, Phnom Bok, Phnom Krom). The plain itself is drawn level.
Heights are metres above the plain, in the plan axes of place.json, sinking with the curve of the earth.
"""
import json
import math
import os
import sys

import numpy as np
import OpenImageIO as oiio
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
FRAME = json.load(open(os.path.join(HERE, '..', '..', '..', 'public', 'places', 'angkor-wat', 'place.json'), encoding='utf-8'))['frame']
BEND = .87 / (2 * 6371000)
INNER = (900, 800)  # inside this box around.mjs draws the level ground itself


def axis(inner, fine):
    v, step, out = float(inner), 90., [float(inner)]
    while v < 13500:
        step *= 1.13
        v += step
        out.append(round(v))
    a = [-q for q in reversed(out)] + out
    lo, hi, k = fine
    a = [q for q in a if abs(q) == inner or not lo - k / 2 < q < hi + k / 2] + [q for q in range(lo, hi + 1, k) if abs(abs(q) - inner) > k / 3]
    return np.array(sorted(a), float)


def main(path):
    i = oiio.ImageInput.open(path)
    dem = i.read_image('float')[..., 0]
    i.close()
    low = ndimage.grey_opening(dem, 7)  # treetops and houses go, broad hills stay
    plain = ndimage.zoom(ndimage.median_filter(low[::20, ::20], 13), 20, order=1)
    hill = ndimage.gaussian_filter(np.maximum(0, low - plain - 9), 1.2)
    lat0, lng0, rot = FRAME['origin']['lat'], FRAME['origin']['lng'], math.radians(FRAME['plan_north_west_of_true_north_deg'])
    xs, ys = axis(INNER[0], (-1700, -600, 45)), axis(INNER[1], (860, 1750, 45))  # finer lines where Phnom Bakheng stands
    X, Y = np.meshgrid(xs, ys)
    E, N = X * math.cos(rot) - Y * math.sin(rot), X * math.sin(rot) + Y * math.cos(rot)
    r, c = (14 - lat0 - N / 110860) * 3600 - .5, (lng0 + E / (111320 * math.cos(math.radians(lat0))) - 103) * 3600 - .5
    h = ndimage.map_coordinates(hill, [r, c], order=1, mode='nearest')
    h = np.where(h < 1.5, 0, h)
    b = (np.abs(X) <= INNER[0]) & (np.abs(Y) <= INNER[1])
    h = np.where(b, 0, h - np.maximum(0, np.hypot(X, Y) - 1500) ** 2 * BEND)
    out = {'_doc': 'Made by tools/places/angkor-wat/terrain.py from Copernicus DEM GLO-30. Metres above the plain, plan axes.', 'inner': INNER,
           'xs': xs.tolist(), 'ys': ys.tolist(), 'h': [[round(float(v), 1) for v in q] for q in h]}
    with open(os.path.join(HERE, 'terrain.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(out, fh, separators=(',', ':'))
        fh.write('\n')
    near = (X > -1700) & (X < -600) & (Y > 800) & (Y < 1800)
    k = np.argmax(np.where(near, h, -1))
    print('grid', h.shape, 'highest', h.max().round(1), 'Phnom Bakheng', h.flat[k].round(1), 'at', X.flat[k], Y.flat[k])


if __name__ == '__main__':
    main(sys.argv[1])
