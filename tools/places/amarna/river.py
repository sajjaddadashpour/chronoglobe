"""Read the Nile beside Amarna from the water mask that comes with the open Copernicus DEM (30 m) into river.json.

Run once; the result is committed, so the model build needs no network. Needs numpy and Pillow, and the mask as a file:
    https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N27_00_E030_00_DEM/AUXFILES/Copernicus_DSM_COG_10_N27_00_E030_00_WBM.tif
    python3 tools/places/amarna/river.py WBM.tif

It keeps the two banks of today's river on the plan's axes, as [y, x of the near bank in the east, x of the far bank]. The river of 1340 BCE ran
near here, but nobody has measured its banks for us: afar.mjs draws today's, and place.json says so.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
FRAME = json.load(open(os.path.join(HERE, '..', '..', '..', 'public', 'places', 'amarna', 'place.json'), encoding='utf-8'))['frame']
LAT, LNG = FRAME['origin']['lat'], FRAME['origin']['lng']
TURN = -math.radians(FRAME['plan_north_west_of_true_north_deg'])  # plan north lies this far east of true north

mask = np.array(Image.open(sys.argv[1]))
H, W = mask.shape


def wet(x, y):
    east, north = x * math.cos(TURN) + y * math.sin(TURN), -x * math.sin(TURN) + y * math.cos(TURN)
    lat, lng = LAT + north / 110800, LNG + east / (111320 * math.cos(math.radians(LAT)))
    return mask[int((28 - lat) * H), int((lng - 30) * W)] == 3  # 3: river


banks = []
for y in range(-6000, 6001, 100):
    xs = [x for x in range(-300, -7000, -10) if wet(x, y)]
    runs = []
    for x in xs:
        if runs and runs[-1][1] - x <= 40:
            runs[-1][1] = x
        else:
            runs.append([x, x])
    runs = [r for r in runs if r[0] - r[1] > 90]
    if runs:
        banks.append([y, *runs[0]])
B = np.array(banks, float)
for k in (1, 2):
    p = np.pad(B[:, k], 2, mode='edge')
    B[:, k] = (p[:-4] + 2 * p[1:-3] + 3 * p[2:-2] + 2 * p[3:-1] + p[4:]) / 9
json.dump({'_doc': 'Written by tools/places/amarna/river.py from the Copernicus water mask. Metres on the plan axes: y, x of the near (east) bank, x of the far bank.', 'banks': [[int(v) for v in r] for r in B.round()]},
          open(os.path.join(HERE, 'river.json'), 'w'), separators=(',', ':'))
print(len(B), B[::10].round().tolist())
