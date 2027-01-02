#!/usr/bin/env python3
"""Make the hill as it was before anyone built on it: terrain.json.

    python3 -m pip install numpy scipy rasterio
    python3 tools/places/one-hill/terrain.py      # needs the network once; the result is committed

Near the hill the heights are those of the living rock, mapped by Charles Warren in 1867 to 1870 from shafts, tunnels and open rock (contours.json,
traced from his plates by rockmap.py). A smooth surface is laid through his lines. Thin soil is put back on it, deeper in the valleys: that is ours.
Beyond his map the ground is today's, from Copernicus DEM, lowered a little where the city has raised it, and smoothed, because it still holds houses and roads.
x and y are the plan's axes: plan north lies 8.5 degrees west of true north. z = 0 is the top of the rock under the Dome of the Rock.
"""
import json
import math
import os

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from scipy.sparse import coo_matrix, diags, identity, kron, vstack
from scipy.sparse.linalg import spsolve

HERE = os.path.dirname(os.path.abspath(__file__))
STORE = os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'copernicus-n31e035.npy')
URL = '/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N31_00_E035_00_DEM/Copernicus_DSM_COG_10_N31_00_E035_00_DEM.tif'
LAT, LNG, TURN = 31.77804, 35.23536, math.radians(8.5)
KX, KY, FT = 111320 * math.cos(math.radians(LAT)), 110860, .3048
ZERO = 2440 * FT
BEND = .87 / (2 * 6371000)
KIDRON = np.array([[330, 60], [318, -60], [296, -180], [258, -293], [205, -370], [138, -428], [92, -500], [45, -585], [18, -680], [0, -760]], float)
TYROPOEON = np.array([[-150, 60], [-110, -100], [-92, -200], [-85, -330], [-80, -480], [-60, -600], [-40, -720]], float)


def today():
    if not os.path.exists(STORE):
        import rasterio
        os.makedirs(os.path.dirname(STORE), exist_ok=True)
        np.save(STORE, rasterio.open(URL).read(1))
    return np.load(STORE)


def modern(D, x, y, blur):
    e, n = x * math.cos(TURN) - y * math.sin(TURN), x * math.sin(TURN) + y * math.cos(TURN)
    la, lo = LAT + n / KY, LNG + e / KX
    return map_coordinates(gaussian_filter(D, blur) if blur else D, [(32 - la) * 3600 - .5, (lo - 35) * 3600 - .5], order=1, mode='nearest')


def rock(D, x0=-1040, x1=500, y0=-1240, y1=1300, r=6):
    """The smoothest surface that keeps to Warren's lines, on a grid of r metres; and how far each spot is from a line."""
    C = json.load(open(os.path.join(HERE, 'contours.json'), encoding='utf-8'))
    gx, gy = np.arange(x0, x1 + 1, r), np.arange(y0, y1 + 1, r)
    W, H = len(gx), len(gy)
    pts = [(x, y, lev * FT, 1 if n in ('VI', 'VII') else .6) for n, lev, p in C['lines'] for x, y in p] + [(x, y, lev * FT, 2) for lev, n, x, y in C['points']]
    P = np.array([p for p in pts if x0 <= p[0] < x1 - r and y0 <= p[1] < y1 - r])
    have = np.zeros((H, W), bool)
    have[((P[:, 1] - y0) / r + .5).astype(int), ((P[:, 0] - x0) / r + .5).astype(int)] = True
    dist = distance_transform_edt(~have) * r
    off = float(np.median(modern(D, P[:, 0], P[:, 1], .01) - P[:, 2]))
    GX, GY = np.meshgrid(gx, gy)
    far = np.zeros((H, W), bool)
    far[::4, ::4] = dist[::4, ::4] > 110
    P = np.vstack([P, np.c_[GX[far], GY[far], modern(D, GX[far], GY[far], 1.4) - .7 * off, np.full(far.sum(), .3)]])
    fx, fy = (P[:, 0] - x0) / r, (P[:, 1] - y0) / r
    i, j = np.minimum(fx.astype(int), W - 2), np.minimum(fy.astype(int), H - 2)
    a, b, k = fx - i, fy - j, np.arange(len(P))
    A = sum(coo_matrix((w * P[:, 3], (k, (j + dj) * W + i + di)), (len(P), W * H)) for di, dj, w in ((0, 0, (1 - a) * (1 - b)), (1, 0, a * (1 - b)), (0, 1, (1 - a) * b), (1, 1, a * b))).tocsr()
    d1, d2 = (lambda n: diags([1, -1], [0, 1], (n - 1, n))), (lambda n: diags([1, -2, 1], [0, 1, 2], (n - 2, n)))
    R = vstack([kron(identity(H), d2(W)), kron(d2(H), identity(W)), 1.4 * kron(d1(H), d1(W))]).tocsr() * .35
    Z = spsolve((A.T @ A + R.T @ R + 1e-9 * identity(W * H)).tocsc(), A.T @ (P[:, 2] * P[:, 3])).reshape(H, W)
    print('rock fits the lines within', np.percentile(abs(A @ Z.ravel() / P[:, 3] - P[:, 2]), [50, 90, 99]).round(2), 'm; today stands', round(off, 1), 'm higher')
    return gx, gy, gaussian_filter(Z, 1.0), dist, off


def line(P, X, Y):
    d = np.full(X.shape, 1e9)
    for a, b in zip(P, P[1:]):
        u = b - a
        t = np.clip(((X - a[0]) * u[0] + (Y - a[1]) * u[1]) / (u @ u), 0, 1)
        d = np.minimum(d, np.hypot(X - a[0] - u[0] * t, Y - a[1] - u[1] * t))
    return d


def axis(lo, hi, step, reach):
    a, up, down, d = list(np.arange(lo, hi + step / 2, step)), hi, lo, step
    while up < reach or -down < reach:
        d = min(d * 1.09, 900)
        up, down = up + d, down - d
        a = [down] + a + [up]
    return np.array(a, float)


def main():
    D = today()
    gx, gy, Z, dist, off = rock(D)
    xs, ys = axis(-120, 440, 4., 22000), axis(-620, 120, 4., 22000)
    X, Y = np.meshgrid(xs, ys)
    R = np.hypot(X - 100, Y + 200)
    at = lambda q: map_coordinates(q, [(Y - gy[0]) / 6, (X - gx[0]) / 6], order=1, mode='nearest')
    edge = np.minimum(np.minimum(X - gx[0], gx[-1] - X), np.minimum(Y - gy[0], gy[-1] - Y))
    k = np.clip(edge / 180, 0, 1)
    k = k * k * (3 - 2 * k)
    wide = modern(D, X, Y, 1.6) * np.clip((3500 - R) / 2500, 0, 1) + modern(D, X, Y, 2.6) * (1 - np.clip((3500 - R) / 2500, 0, 1))
    wide -= .7 * off * np.clip((2600 - R) / 1600, 0, 1)
    h = at(Z) * k + wide * (1 - k)
    # soil: a hand deep on the slopes, up to two metres where it washed down into the valleys
    h += .15 + 1.8 * np.exp(-(line(KIDRON, X, Y) / 16) ** 2) + 1.6 * np.exp(-(line(TYROPOEON, X, Y) / 16) ** 2)
    h = h - ZERO - (X ** 2 + Y ** 2) * BEND
    near = np.maximum(abs(X), abs(Y))
    out = {'_doc': 'Made by terrain.py from the rock contours of Warren (1884) and Copernicus DEM. Metres above the top of the rock, 743.7 m above the sea. x plan east, y plan north.',
           'xs': [round(float(v), 1) for v in xs], 'ys': [round(float(v), 1) for v in ys], 'h': [[round(float(v), 2 if d < 900 else 1) for v, d in zip(r, q)] for r, q in zip(h, near)]}
    with open(os.path.join(HERE, 'terrain.json'), 'w', encoding='utf-8') as fh:
        json.dump(out, fh, separators=(',', ':'))
        fh.write('\n')
    print(h.shape, 'low', h[near < 700].min().round(1), 'high', h[near < 700].max().round(1), 'all', h.min().round(), h.max().round())


if __name__ == '__main__':
    main()
