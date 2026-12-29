"""Take the plan of Machu Picchu out of OpenStreetMap, as Overture Maps publishes it, and write plan.json.

    python3 tools/places/machu-picchu/plan.py FOLDER     # needs shapely

FOLDER holds building.json, infrastructure.json and water.json: the features of the Overture release 2026-12-16 inside
-72.556,-13.176,-72.532,-13.150, as lists of records with a GeoJSON geometry. The result is committed, so the model needs no network.
Data: (c) OpenStreetMap contributors, ODbL 1.0. Plan metres: x east, y north, from 13.1637 S, 72.5455 W.
"""
import json
import math
import os
import sys

from shapely.geometry import Polygon, shape

LAT, LNG, KX, KY = -13.1637, -72.5455, 108395., 110640.
HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda c: ((c[0] - LNG) * KX, (c[1] - LAT) * KY)
R = lambda v: round(float(v), 2)


def main():
    read = lambda n: json.load(open(os.path.join(sys.argv[1], n + '.json'), encoding='utf-8'))
    box = lambda x, y: -140 < x < 250 and -215 < y < 252
    houses, walls, water = [], [], []
    for i, o in enumerate(read('building')):
        g = shape(o['geometry'])
        g = max(g.geoms, key=lambda q: q.area) if g.geom_type == 'MultiPolygon' else g
        p = Polygon([P(c) for c in g.exterior.coords])
        c = p.centroid
        if not box(c.x, c.y) or i == 116:  # 116 is the modern gate
            continue
        r = list(p.minimum_rotated_rectangle.exterior.coords)
        a, b = math.dist(r[0], r[1]), math.dist(r[1], r[2])
        d = (r[1][0] - r[0][0], r[1][1] - r[0][1]) if a >= b else (r[2][0] - r[1][0], r[2][1] - r[1][1])
        m = p.minimum_rotated_rectangle.centroid
        houses.append({'n': i, 'x': R(m.x), 'y': R(m.y), 'long': R(max(a, b)), 'wide': R(min(a, b)), 'rot': round(math.atan2(d[1], d[0]) % math.pi, 4), 'outline': [[R(x), R(y)] for x, y in p.exterior.coords[:-1]]})
    for o in read('infrastructure'):
        g = o['geometry']
        if o.get('class') not in ('retaining_wall', 'wall'):
            continue
        for l in [g['coordinates']] if g['type'] == 'LineString' else g['coordinates'] if g['type'] in ('Polygon', 'MultiLineString') else []:
            q = [P(c) for c in l]
            if any(box(*c) for c in q):
                walls.append([[R(x), R(y)] for x, y in q])
    for o in read('water'):
        if o.get('class') == 'ditch':
            water = [[R(x), R(y)] for x, y in map(P, o['geometry']['coordinates'])]
    json.dump({'_doc': 'Written by plan.py. (c) OpenStreetMap contributors, ODbL 1.0, through Overture Maps 2026-12-16. Plan metres: x east, y north, from 13.1637 S, 72.5455 W.', 'houses': houses, 'walls': walls, 'fountains': water}, open(os.path.join(HERE, 'plan.json'), 'w', encoding='utf-8'), separators=(',', ':'))
    print(len(houses), 'houses', len(walls), 'walls', round(sum(math.dist(a, b) for w in walls for a, b in zip(w, w[1:]))), 'm', water)


if __name__ == '__main__':
    main()
