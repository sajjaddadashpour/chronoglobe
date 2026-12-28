"""Read the outlines of the eight buildings from the published plan into plan.json.

    python tools/places/lanse-aux-meadows/plan.py 41586_2021_3972_Fig4_ESM.jpg     # numpy, pillow, scipy, scikit-image, shapely

The plan is Extended Data Fig. 2 of Kuitems and others, Nature 601 (2022), CC BY 4.0, drawn after Wallace 2003. Open copy:
https://pmc-oa-opendata.s3.amazonaws.com/PMC8770119.1/41586_2021_3972_Fig4_ESM.jpg
It shows walls in black, a 20 m bar and a north arrow. Lengths agree with Wallace's (hall A 29 m, hall D 20.2 m).
x is east, y is north, in metres from the spot in the bog where the dated wood lay. The doorways are gaps in the walls; DOORS below
says between which points of the picture each gap was closed to tell the rooms apart. The plan shows no way into hut E; ours is cut on the
side of hall D. ROOFS says which rooms share a roof, which no source tells.
"""
import json
import math
import os
import sys

import numpy as np
import shapely
from PIL import Image
from scipy import ndimage as nd
from skimage import measure
from skimage.draw import line as stroke

HERE = os.path.dirname(os.path.abspath(__file__))
M, O, UP, TURN = 20 / 101, (545, 505), 6, math.radians(-2.8)  # metres a pixel; the zero point; enlargement; turn that lays shore and brook on the map
BOX = {'F': (455, 145, 570, 275), 'G': (500, 262, 545, 310), 'E': (565, 370, 620, 425), 'D': (555, 430, 640, 560), 'A': (435, 695, 590, 860), 'J': (125, 725, 180, 775)}
S = 1.2425 / 7
DOORS = {k: [[(BOX[b][0] + (x - ox) * s, BOX[b][1] + y * s) for x, y in seg] for seg in L] for k, b, ox, s, L in [
    ('F', 'F', 0, S, [((318, 146), (318, 170)), ((366, 200), (392, 217)), ((218, 372), (204, 390)), ((324, 530), (296, 552))]),
    ('Fshed', 'F', 0, S, [((316, 536), (452, 552))]),
    ('D', 'D', 648, S, [((1046, 164), (1040, 194)), ((712, 474), (714, 506)), ((812, 522), (822, 548)), ((938, 568), (932, 594))]),
    ('A', 'A', 1127.6, S, [((1553, 262), (1580, 276)), ((1546, 450), (1524, 492)), ((1262, 540), (1238, 560)), ((1284, 622), (1306, 642)), ((1392, 660), (1376, 690))]),
    ('B', 'A', 1127.6, S, [((1888, 470), (1866, 500))]), ('C', 'A', 1127.6, S, [((1556, 680), (1526, 706))]),
    ('G', 'G', 0, 1 / 7, [((236, 160), (212, 184))]), ('J', 'J', 700, 1 / 7, [((966, 106), (1004, 184))])]}

ROOFS = {'F': [[2], [0, 1], [3], [4]], 'D': [[0], [1, 2]], 'A': [[0, 1, 2, 3]]}  # numbers of the rooms under one roof; elsewhere all
CUT = {'E': [[10.0, 17.4], [10.5, 19.9], .86]}  # from, to, width

DOOR, WALLS = 1.1, {'F3': 1.75, 'A1': 1.9, 'B0': 1.4}  # width of a doorway; half the depth of the wall where it is thicker than 2.2 m


def plan(p):
    x, y = (p[0] - O[0]) * M, -(p[1] - O[1]) * M
    return [round(x * math.cos(TURN) - y * math.sin(TURN), 2), round(x * math.sin(TURN) + y * math.cos(TURN), 2)]


def rings(mask, box, least=30):
    out = []
    for c in measure.find_contours(nd.gaussian_filter(np.pad(mask, 9).astype(float), 3.2), .5):
        if len(c) < least:
            continue
        c = measure.approximate_polygon(c, .55)[:-1] - 9
        out.append([plan((box[0] + (x + .5) / UP - .5, box[1] + (y + .5) / UP - .5)) for y, x in c])
    return out


def main():
    im = Image.open(sys.argv[1]).convert('L')
    out = {'_doc': 'Made by plan.py from Extended Data Fig. 2 of Kuitems and others 2022 (CC BY 4.0). Metres, x east, y north.', 'buildings': {}}
    for name, box in {**BOX, 'B': BOX['A'], 'C': BOX['A']}.items():
        dark = np.asarray(im.crop(box).resize(((box[2] - box[0]) * UP, (box[3] - box[1]) * UP), 3)) < 110
        lab, n = nd.label(dark)
        size = nd.sum(dark, lab, range(1, n + 1))
        parts = []
        for i in range(n):
            if size[i] < 90 * UP * UP * .8:
                continue
            cy, cx = nd.center_of_mass(lab == i + 1)
            x, y = box[0] + cx / UP, box[1] + cy / UP
            who = 'B' if name in 'ABC' and x > 535 and y < 800 else 'C' if name in 'ABC' and x > 495 and y > 805 else 'A' if name in 'ABC' else name
            if name in 'DEFGJ' and y > {'F': 268, 'G': 999, 'E': 999, 'D': 999, 'J': 999}[name]:
                continue
            if who == name:
                parts.append(i + 1)
        wall = np.isin(lab, parts)
        shut = wall.copy()
        for seg in DOORS.get(name, []) + DOORS.get(name + 'shed', []):
            (x0, y0), (x1, y1) = [((x - box[0] + .5) * UP, (y - box[1] + .5) * UP) for x, y in seg]
            r, c = stroke(int(y0), int(x0), int(y1), int(x1))
            t = np.zeros_like(shut)
            t[r.clip(0, t.shape[0] - 1), c.clip(0, t.shape[1] - 1)] = 1
            shut |= nd.binary_dilation(t, iterations=5)
        hole, n = nd.label(~shut)
        outside = set(np.r_[hole[0], hole[-1], hole[:, 0], hole[:, -1]])
        rooms = [i for i in range(1, n + 1) if i not in outside and (hole == i).sum() > 25 * UP * UP]
        full = nd.binary_fill_holes(shut)
        res = {'walls': rings(wall, box), 'outline': max(rings(full, box), key=len), 'rooms': []}
        for i in rooms:
            m = nd.binary_dilation(hole == i, iterations=2)
            res['rooms'].append({'area': round(float(m.sum()) * (M / UP) ** 2, 1), 'at': plan((box[0] + nd.center_of_mass(m)[1] / UP, box[1] + nd.center_of_mass(m)[0] / UP)), 'ring': max(rings(m, box, 8), key=len)})
        res['doors'] = [[plan(q) for q in seg] for seg in DOORS.get(name, [])]
        out['buildings'][name] = res
        print(name, 'rooms', [(r['area'], r['at']) for r in res['rooms']], 'walls', [len(r) for r in res['walls']])
    for name, b in out['buildings'].items():
        def ring(g):
            g = max(g.geoms, key=lambda q: q.area) if hasattr(g, 'geoms') else g
            return [[round(float(v), 2) for v in p] for p in list(shapely.simplify(g, .03).exterior.coords)[:-1]]
        R = [shapely.make_valid(shapely.Polygon(r['ring'])) for r in b['rooms']]
        solid = shapely.Polygon()
        for r in b['walls']:
            solid = solid.symmetric_difference(shapely.make_valid(shapely.Polygon(r)))
        cuts = [CUT[name]] if name in CUT else []
        for k, (p, q) in enumerate(b['doors']):  # the drawn gaps are as thin as a pen line: open each to a width that a person can use
            u, m = np.subtract(q, p) / math.dist(p, q), np.add(p, q) / 2
            half = WALLS.get(name + str(k), 1.1)
            v = np.array([-u[1], u[0]]) * half
            if math.dist(p, q) < 2:
                cuts.append([m - v, m + v, DOOR])
                b['doors'][k] = [(m - u * DOOR / 2).round(2).tolist(), (m + u * DOOR / 2).round(2).tolist()]
        for p, q, w in cuts:
            solid = solid.difference(shapely.LineString([p, q]).buffer(w / 2, cap_style='flat'))
        solid = [g for g in getattr(solid, 'geoms', [solid]) if g.area > .3]
        b['walls'] = [ring(g) for g in solid] + [ring(shapely.Polygon(i)) for g in solid for i in g.interiors if shapely.Polygon(i).area > .3]
        if name in CUT:
            p, q, w = CUT[name]
            u = np.array(q) - p
            n = np.array([-u[1], u[0]]) / np.hypot(*u) * w / 2
            m = np.array(p) + u * .22
            b['doors'] = [[(m + n).round(2).tolist(), (m - n).round(2).tolist()]]
        for r, g in zip(b['rooms'], R):  # the room's own axes: middle, turn, half length, half width
            c = np.array(shapely.minimum_rotated_rectangle(g).exterior.coords)[:-1]
            e, f = c[1] - c[0], c[2] - c[1]
            e, f = (e, f) if np.hypot(*e) >= np.hypot(*f) else (f, e)
            r['box'] = [*c.mean(0).round(2).tolist(), round(math.atan2(e[1], e[0]) % math.pi, 3), round(float(np.hypot(*e)) / 2, 2), round(float(np.hypot(*f)) / 2, 2)]
        b['roofs'] = [ring(shapely.unary_union([R[i] for i in L]).buffer(1.1).buffer(-1.1)) for L in ROOFS.get(name, [list(range(len(R)))])]
    out['wood'] = {k: plan(p) for k, p in {'4A 59 E3-1': (524, 498), '4A 68 E2-2': (552, 500), '4A 68 J4-6': (548, 518), '4A 70 B5-14': (535, 320)}.items()}
    out['brook'] = [plan(p) for p in [(112, 275), (160, 268), (195, 300), (225, 350), (255, 430), (300, 480), (325, 520), (338, 580), (320, 608), (250, 615), (215, 640), (180, 690), (192, 760), (205, 830), (230, 880), (275, 885), (305, 935), (345, 945), (365, 915), (350, 840), (365, 815), (400, 820), (440, 885), (520, 900), (610, 895), (640, 930), (650, 962)]]
    with open(os.path.join(HERE, 'plan.json'), 'w', encoding='utf-8') as fh:
        json.dump(out, fh, separators=(',', ':'))
        fh.write('\n')


if __name__ == '__main__':
    main()
