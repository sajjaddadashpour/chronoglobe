#!/usr/bin/env python3
"""Cut the ground round a place from the open Copernicus DEM (30 m) into tools/places/<slug>/terrain.json.

Run once; the result is committed, so the model build needs no network:
    python3 -m pip install rasterio numpy
    python3 tools/places/terrain.py ugarit

Settings are under "terrain" in tools/places/<slug>/site.json:
  zero    height above sea level of z = 0 in the plan
  rings   [how far out, step in metres]; the last step is a factor by which the steps grow
  refine  extra lines where a far mountain needs a finer shape: {"x": [from, to, step], "y": [...]}
  blur    rounds of smoothing (the DEM shows today's trees and buildings)
  sea     true: cells of open sea are listed apart, so that the model can draw water there and no ground under it
  level   places known to have been level: box [x0, x1, y0, y1], its height z, and the distance over which it fades
Far ground sinks with the curve of the earth, as an eye standing there sees it (with the usual bending of light).
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
URL = '/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/{0}/{0}.tif'
BEND = .87 / (2 * 6371000)


def axis(rings, more=None):
    out, v = [0.0], 0.0
    for reach, step in rings[:-1]:
        while v < reach:
            v += step
            out.append(v)
    reach, grow = rings[-1]
    step = rings[-2][1]
    while v < reach:
        step *= grow
        v += step
        out.append(round(v))
    a = [-q for q in reversed(out[1:])] + out
    if more:
        near = rings[-2][0]  # the fine ground round the visitor stays as it is
        a = sorted([q for q in a if abs(q) <= near + 1 or not more[0] - more[2] / 2 < q < more[1] + more[2] / 2] + [q for q in np.arange(more[0], more[1] + 1, more[2]) if abs(q) > near + more[2] / 4])
    return np.array(a, float)


def tiles(lat0, lng0, reach):
    import rasterio
    dy, dx = reach / 110860, reach / (111320 * math.cos(math.radians(lat0)))
    ns, es = range(math.floor(lat0 - dy), math.floor(lat0 + dy) + 1), range(math.floor(lng0 - dx), math.floor(lng0 + dx) + 1)
    dem = np.zeros((len(ns) * 3600, len(es) * 3600), np.float32)
    for n in ns:
        for e in es:
            name = f'Copernicus_DSM_COG_10_N{n:02d}_00_E{e:03d}_00_DEM'
            try:
                with rasterio.open(URL.format(name)) as d:
                    dem[(ns[-1] - n) * 3600:(ns[-1] - n + 1) * 3600, (e - es[0]) * 3600:(e - es[0] + 1) * 3600] = d.read(1)
            except rasterio.errors.RasterioIOError:
                print(name, 'does not exist: open sea')
    return dem, ns[-1] + 1, es[0]


def blur(a, n):
    for _ in range(n):
        p = np.pad(a, 1, mode='edge')
        a = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 4 * a) / 8
    return a


def main(slug):
    fr = json.load(open(os.path.join(HERE, '..', '..', 'public', 'places', slug, 'place.json'), encoding='utf-8'))['frame']
    s = json.load(open(os.path.join(HERE, slug, 'site.json'), encoding='utf-8'))['terrain']
    lat0, lng0, rot = fr['origin']['lat'], fr['origin']['lng'], math.radians(fr['plan_north_west_of_true_north_deg'])
    kx, ky = 111320 * math.cos(math.radians(lat0)), 110860
    a, b = (axis(s['rings'], s.get('refine', {}).get(k)) for k in 'xy')
    dem, top, left = tiles(lat0, lng0, max(a[-1], b[-1]) * 1.02)
    wet = (dem <= .05).astype(np.float32)
    low, seas = [blur(dem, s.get('blur', 0))], [wet]  # the same ground, averaged over ever larger squares, for the distant steps
    while low[-1].shape[0] > 450 and not (low[-1].shape[0] % 2 or low[-1].shape[1] % 2):
        for k in (low, seas):
            q = k[-1]
            k.append(q.reshape(q.shape[0] // 2, 2, q.shape[1] // 2, 2).mean((1, 3)))
    X, Y = np.meshgrid(a, b)
    wide = np.maximum(*np.meshgrid(np.gradient(a), np.gradient(b)))  # distance between neighbours
    E, N, D = X * math.cos(rot) - Y * math.sin(rot), X * math.sin(rot) + Y * math.cos(rot), np.hypot(X, Y)
    level = np.clip(np.log2(np.maximum(1, wide / 60)), 0, len(low) - 1).astype(int)

    def sample(stack):
        out = np.zeros_like(X)
        for k, q in enumerate(stack):
            c, r = np.clip((lng0 + E / kx - left) * 3600 / 2 ** k - .5, 0, q.shape[1] - 1.001), np.clip((top - lat0 - N / ky) * 3600 / 2 ** k - .5, 0, q.shape[0] - 1.001)
            i, j = r.astype(int), c.astype(int)
            u, v = c - j, r - i
            out = np.where(level == k, (q[i, j] * (1 - u) + q[i, j + 1] * u) * (1 - v) + (q[i + 1, j] * (1 - u) + q[i + 1, j + 1] * u) * v, out)
        return out
    h, sea = sample(low) - s['zero'], (sample(seas) > .5) & bool(s.get('sea'))
    was = h.copy()
    for L in s.get('level', []):
        x0, x1, y0, y1 = L['box']
        d = np.hypot(np.maximum(np.maximum(x0 - X, X - x1), 0), np.maximum(np.maximum(y0 - Y, Y - y1), 0))
        t = np.clip(1 - d / L['fade'], 0, 1)
        t = t * t * (3 - 2 * t)
        h = h * (1 - t) + L['z'] * t
    h = np.where(sea, -s['zero'], np.maximum(h, -s['zero'] + .3 if s.get('sea') else -1e9)) - D ** 2 * BEND
    was = np.where(sea, -s['zero'], np.maximum(was, -s['zero'] + .3 if s.get('sea') else -1e9)) - D ** 2 * BEND
    out = {'_doc': f'Made by tools/places/terrain.py from Copernicus DEM GLO-30. Metres above z = 0 of the plan, plan axes. sea: rows of cells that are open water. bare: row, column and height before anything was levelled.',
           'xs': a.tolist(), 'ys': b.tolist(), 'h': [[round(float(v), 2 if abs(y) < 400 else 1) for v in r] for y, r in zip(b, h)], 'sea': [''.join('1' if v else '0' for v in r) for r in sea],
           'bare': [[int(j), int(i), round(float(was[j, i]), 2)] for j, i in np.argwhere(np.abs(h - was) > .01)]}
    with open(os.path.join(HERE, slug, 'terrain.json'), 'w', encoding='utf-8') as fh:
        json.dump(out, fh, separators=(',', ':'))
        fh.write('\n')
    print('grid', h.shape, 'highest', round(float(h.max())), 'sea', f'{sea.mean():.0%}')


if __name__ == '__main__':
    main(sys.argv[1])
