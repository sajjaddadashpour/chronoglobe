#!/usr/bin/env python3
"""The land of the two oldest dates with people: early-flint.json and early-motza.json.

    python3 tools/places/one-hill/early.py      # needs the network once (see terrain.py); the results are committed

Both lie a little way from the hill, each on a plan of its own with the same axes as the hill (y runs 8.5 degrees west of true north). `hill` in each file is
where the top of the rock lies on that plan. Heights are today's (Copernicus DEM), smoothed, because they still hold houses and roads. z = 0 is the ground at the plan's middle.
"""
import json
import math
import os

import numpy as np
from scipy.ndimage import gaussian_filter

from terrain import BEND, KX, KY, LAT, LNG, TURN, axis, modern, today

HERE = os.path.dirname(os.path.abspath(__file__))
PLACES = {'flint': (31.7427, 35.2203, 7.0, 46000), 'motza': (31.7936, 35.1642, 2.6, 24000)}  # where (about), how much is smoothed, how far the land reaches


def plan(la, lo):
    e, n = (lo - LNG) * KX, (la - LAT) * KY
    return e * math.cos(TURN) + n * math.sin(TURN), -e * math.sin(TURN) + n * math.cos(TURN)


def main():
    D = today()
    for name, (la, lo, blur, reach) in PLACES.items():
        ox, oy = plan(la, lo)
        xs = axis(-120, 120, 4., reach)
        ys = axis(-120, 120, 4., reach)
        if name == 'flint':
            ys = np.unique(np.round(np.concatenate([ys[ys <= 120], np.arange(132, 1200, 12.), ys[ys > 1230]]), 1))
        X, Y = np.meshgrid(xs, ys)
        near = np.hypot(X, Y)
        k = np.clip((near - 1500) / 2500, 0, 1)
        h = modern(D, X + ox, Y + oy, blur) * (1 - k) + modern(D, X + ox, Y + oy, 2.6) * k
        zero = float(modern(D, np.array([ox]), np.array([oy]), blur)[0])
        rock = float(modern(D, np.array([0.]), np.array([0.]), 2.6)[0])
        h = h - zero - (X ** 2 + Y ** 2) * BEND
        out = {'_doc': f'Made by early.py from Copernicus DEM. Metres above {zero:.1f} m. x plan east, y plan north.', 'hill': [round(-ox, 1), round(-oy, 1), round(743.7 - zero, 1)],
               'xs': [round(float(v), 1) for v in xs], 'ys': [round(float(v), 1) for v in ys], 'h': [[round(float(v), 2 if d < 900 else 1) for v, d in zip(r, q)] for r, q in zip(h, near)]}
        with open(os.path.join(HERE, f'early-{name}.json'), 'w', encoding='utf-8') as fh:
            json.dump(out, fh, separators=(',', ':'))
            fh.write('\n')
        print(name, h.shape, 'zero', round(zero), 'hill at', out['hill'], 'rock today', round(rock))
        if name == 'flint':  # from where is the hill in sight?
            G = gaussian_filter(D, blur)
            look = lambda x, y: modern(G, np.asarray(x, float) + ox, np.asarray(y, float) + oy, 0)
            best = []
            for x in range(-500, 901, 50):
                for y in range(0, 1101, 50):
                    a, t = float(look([x], [y])[0]) + 1.6, np.linspace(.01, .97, 260)
                    b = 743.7
                    w = (a + (b - a) * t - look(x + (-ox - x) * t, y + (-oy - y) * t)).min()
                    best.append((round(float(w), 1), x, y, round(a)))
            print(sorted(best)[-14:])


if __name__ == '__main__':
    main()
