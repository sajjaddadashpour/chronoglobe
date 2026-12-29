#!/usr/bin/env python3
"""Measure the city plan once into city.json: the edge of the hill, and which way the excavated walls run.

    python3 -m pip install numpy pillow
    python3 tools/places/ugarit/city.py <folder of the DigitalReligion-Ugarit repository>

The plan is "sacred_places_map.png" by František Válek (CC0), drawn after Yon 2006, Callot 1994 and 2011 and others.
We take from it the outline, the palace, and the direction of the walls every 12 m. No house is copied: city.mjs lays
out blocks and houses of the sizes in Gilibert 2021 and turns them the way the real walls near them run.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SCALE, X0, Y0, TURN = 2.43, 903, 314, math.radians(9)  # pixels to the metre in the plan at 1500 wide, the temple porch in it, plan north west of true north
EDGE = [(66, 545), (120, 545), (160, 455), (225, 408), (320, 378), (430, 348), (465, 320), (500, 295), (575, 283), (600, 240), (700, 165), (800, 118), (900, 80), (975, 40), (1040, 30), (1120, 35), (1200, 60), (1260, 110), (1295, 190), (1310, 300), (1345, 345), (1352, 390), (1335, 440), (1335, 560), (1345, 640), (1345, 760), (1355, 900), (1395, 1010), (1430, 1130), (1455, 1250), (1440, 1310), (1400, 1335), (1250, 1350), (1070, 1345), (990, 1300), (880, 1280), (820, 1240), (600, 1200), (400, 1145), (285, 1180), (215, 1160), (180, 1100), (160, 1000), (148, 900), (145, 815), (115, 795), (118, 700), (110, 620)]
PALACE = [(165, 632), (345, 640), (347, 676), (404, 690), (400, 760), (362, 825), (330, 805), (200, 805), (140, 700), (140, 678), (175, 676)]


def plan(p):
    e, n = (p[0] - X0) / SCALE, (Y0 - p[1]) / SCALE
    return [round(e * math.cos(TURN) + n * math.sin(TURN), 1), round(-e * math.sin(TURN) + n * math.cos(TURN), 1)]


def main(repo):
    im = Image.open(os.path.join(repo, '3DTempleOfBaal', 'images', 'sacred_places_map.png')).convert('L')
    k = im.width / 1500
    a = 1 - np.asarray(im, float) / 255
    gy, gx = np.gradient(a)
    cell, out = 12 * SCALE * k, []
    for j in range(int(a.shape[0] / cell)):
        for i in range(int(a.shape[1] / cell)):
            s = np.s_[int(j * cell):int((j + 1) * cell), int(i * cell):int((i + 1) * cell)]
            x, y = gx[s].ravel(), -gy[s].ravel()
            w = np.hypot(x, y)
            if (w > .2).mean() < .06:
                continue
            q = (w * np.exp(4j * np.arctan2(y, x))).sum() / w.sum()  # walls and cross walls count as one direction
            if abs(q) > .22:
                p = plan(((i + .5) * cell / k, (j + .5) * cell / k))
                out.append(p + [round((np.angle(q) / 4 - TURN) % (math.pi / 2), 3), round(abs(q), 2)])
    with open(os.path.join(HERE, 'city.json'), 'w', encoding='utf-8') as fh:
        json.dump({'_doc': 'Measured by city.py from the plan by F. Valek (CC0). turn: x, y, direction of the walls (radians, 0 to a quarter turn), and how clear it is.', 'edge': [plan(p) for p in EDGE], 'palace': [plan(p) for p in PALACE], 'turn': out}, fh, separators=(',', ':'))
        fh.write('\n')
    print(len(out), 'places with a direction')


if __name__ == '__main__':
    main(sys.argv[1])
