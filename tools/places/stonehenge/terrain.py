#!/usr/bin/env python3
"""Cut the ground round Durrington Walls and round Stonehenge into terrain.json.

    python3 -m pip install numpy scipy pillow
    python3 tools/places/stonehenge/terrain.py      # needs the network once; the result is committed

The two places lie 2.8 km apart, so each has a plan of its own: x to true east, y to true north, z = 0 at its centre.
Heights come from the open Terrain Tiles on AWS (Mapzen), which hold laser heights of the Environment Agency here. The laser sees
what was built later as well: roads, the great bank and ditch of the henge at Durrington, burial mounds. These are smoothed away.
The ditch and bank of Stonehenge itself are made anew in land.mjs, as they were and as they are.
"""
import json
import math
import os
import urllib.request

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import spsolve

HERE = os.path.dirname(os.path.abspath(__file__))
STORE = os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'terrarium')
URL = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{}/{}/{}.png'
BEND = .87 / (2 * 6371000)
SITES = {
    # the centre of the Southern Circle, read by eye: where the avenue's published direction and length meet the river and the road of 1967
    'village': dict(lat=51.19220, lng=-1.78455, fine=(-60, 201, -189, 72, 3.0), clear=[(-128, 67, 172, 268)]),
    'circle': dict(lat=51.17888, lng=-1.82617, fine=(-66, 66, -66, 66, 1.0), clear=[]),
}
LEVELS = [(15, 850), (13, 4200), (11, 16000)]  # zoom, and how far out it is used


def tile(z, x, y):
    f = os.path.join(STORE, f'{z}-{x}-{y}.png')
    if not os.path.exists(f):
        os.makedirs(STORE, exist_ok=True)
        for turn in range(5):
            try:
                with urllib.request.urlopen(URL.format(z, x, y)) as r:
                    data = r.read()
                break
            except OSError:
                if turn == 4:
                    raise
        with open(f, 'wb') as fh:
            fh.write(data)
    a = np.asarray(Image.open(f).convert('RGB')).astype(float)
    return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768


def mercator(lat, lng, z):
    n = 2 ** z * 256
    return (lng + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


def patch(s, z, reach):
    """The heights round a site as a picture, its pixel size in metres, and the pixel of the centre."""
    X, Y = mercator(s['lat'], s['lng'], z)
    m = 2 * math.pi * 6378137 * math.cos(math.radians(s['lat'])) / 2 ** z / 256
    R = reach * 1.15 / m
    x0, x1, y0, y1 = (int(v // 256) for v in (X - R, X + R, Y - R, Y + R))
    a = np.vstack([np.hstack([tile(z, x, y) for x in range(x0, x1 + 1)]) for y in range(y0, y1 + 1)])
    return a, m, X - x0 * 256, Y - y0 * 256


def cleared(a, m, cx, cy, s):
    """Without what later times built: where the henge's ring and the road lie, the ground is stretched across from both sides."""
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    x, y = (x - cx) * m, (cy - y) * m
    gone = np.zeros(a.shape, bool)
    for px, py, r0, r1 in s['clear']:
        r = np.hypot(x - px, y - py)
        gone |= (r > r0) & (r < r1)
        gone |= (abs(x - np.interp(-y, [-350, 170, 330, 500], [6, 16, 52, 86])) < 27) & (y < 330) & (y > -600)
    if gone.any():
        k = np.full(a.shape, -1)
        k[gone] = np.arange(gone.sum())
        j, i = np.nonzero(gone)
        A, B = lil_matrix((len(j), len(j))), np.zeros(len(j))
        for n, (p, q) in enumerate(zip(j, i)):
            A[n, n] = 4
            for u, v in ((p - 1, q), (p + 1, q), (p, q - 1), (p, q + 1)):
                if gone[u, v]:
                    A[n, k[u, v]] = -1
                else:
                    B[n] += a[u, v]
        a = a.copy()
        a[gone] = spsolve(A.tocsc(), B)
    return gaussian_filter(a, 16 / m)


def axis(lo, hi, step, reach):
    a, up, down, d = list(np.arange(lo, hi + step / 2, step)), hi, lo, step
    while up < reach or -down < reach:
        d = min(d * 1.13, 900)
        up, down = up + d, down - d
        a = [down] + a + [up]
    return np.array(a)


def main():
    out = {'_doc': 'Made by terrain.py from Terrain Tiles on AWS. Metres above z = 0 of each plan. x east, y north.'}
    for name, s in SITES.items():
        x0, x1, y0, y1, step = s['fine']
        xs, ys = axis(x0, x1, step, 14000), axis(y0, y1, step, 14000)
        X, Y = np.meshgrid(xs, ys)
        D = np.maximum(abs(X), abs(Y))
        h, was = None, None
        for z, reach in LEVELS[::-1]:
            a, m, cx, cy = patch(s, z, reach)
            a = cleared(a, m, cx, cy, s) if z == 15 else gaussian_filter(a, 45 / m if z == 13 else 1.2)
            v = map_coordinates(a, [cy - Y / m, cx + X / m], order=1, mode='nearest')
            if h is None:
                h = v
            else:
                k = np.clip((reach - D) / (reach * .3), 0, 1)
                h = h * (1 - k) + v * k
            if z == 15:
                zero = float(map_coordinates(a, [[cy], [cx]], order=1)[0])
        h = h - zero - (X ** 2 + Y ** 2) * BEND
        out[name] = {'lat': s['lat'], 'lng': s['lng'], 'zero': round(zero, 2), 'xs': [round(float(v), 1) for v in xs], 'ys': [round(float(v), 1) for v in ys],
                     'h': [[round(float(v), 2 if d < 900 else 1) for v, d in zip(r, q)] for r, q in zip(h, D)]}
        print(name, h.shape, 'zero', round(zero, 1), 'near', h[D < 200].min().round(1), h[D < 200].max().round(1), 'all', h.min().round(), h.max().round())
    with open(os.path.join(HERE, 'terrain.json'), 'w', encoding='utf-8') as fh:
        json.dump(out, fh, separators=(',', ':'))
        fh.write('\n')


if __name__ == '__main__':
    main()
