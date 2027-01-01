#!/usr/bin/env python3
"""Cut the outlines round the meeting of the rivers at Ayutthaya from Overture Maps (release 2026-12-16) into plan.json.

    python3 -m pip install numpy shapely pyarrow
    python3 tools/places/ayutthaya/plan.py FOLDER       # FOLDER holds water.json and building.json, one list of features each

Lines: © OpenStreetMap contributors, Open Database License; building outlines also from Overture's other sources. x runs to true east and y to true north from the fort
Pom Phet, in metres. These are the banks and houses of today; what the rivers looked like in 1685 is worked out in land.mjs after the plan that La Loubère printed in 1691.
"""
import json
import math
import os
import sys

import numpy as np
from shapely import transform
from shapely.geometry import box, shape
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
LAT, LNG = 14.3462, 100.5765
KX, KY = 111412.8 * math.cos(math.radians(LAT)) - 93.5 * math.cos(3 * math.radians(LAT)), 111132.9 - 559.8 * math.cos(2 * math.radians(LAT))


def main(folder):
    here = lambda r: transform(shape(r['geometry']), lambda a: (a - np.array([LNG, LAT])) * np.array([KX, KY]))
    read = lambda n: [(here(r), r) for r in json.load(open(os.path.join(folder, n + '.json'), encoding='utf-8'))]
    frame, W = box(-2600, -2300, 2300, 2700), read('water')
    wide = unary_union([g for g, r in W if g.geom_type.endswith('Polygon') and (r.get('class') == 'river' or r.get('subtype') == 'river' or g.area > 60000)]).intersection(frame).simplify(2.5)
    river = max(getattr(wide, 'geoms', [wide]), key=lambda g: g.area)
    pt = lambda c: [[round(x, 1), round(y, 1)] for x, y in c]
    house = [(g, r) for g, r in read('building') if g.geom_type == 'Polygon' and abs(g.centroid.x - 100) < 1000 and abs(g.centroid.y) < 900 and g.area > 30]
    out = []
    for g, r in house:
        q = np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]
        a, b = q[1] - q[0], q[2] - q[1]
        if np.hypot(*a) < np.hypot(*b):
            a, b = b, a
        out.append([round(g.centroid.x, 1), round(g.centroid.y, 1), round(float(np.hypot(*a)), 1), round(float(np.hypot(*b)), 1), round(math.atan2(a[1], a[0]) % math.pi, 2), 1 if r.get('class') == 'temple' else 0])
    with open(os.path.join(HERE, 'plan.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'_doc': 'Written by plan.py from Overture Maps and OpenStreetMap (ODbL). Do not edit. river: the banks of today; isles: land in it; houses: x, y, length, width, direction, 1 for a temple building.',
                   'river': pt(river.exterior.coords)[:-1], 'isles': [pt(i.coords)[:-1] for i in river.interiors if abs(i.length) > 60], 'houses': out}, f, separators=(',', ':'))
        f.write('\n')
    print('river', len(river.exterior.coords), 'islands', [round(i.length) for i in river.interiors], 'houses', len(out))


if __name__ == '__main__':
    main(sys.argv[1])
