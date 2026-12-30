"""Take the plan of Hwaseong out of OpenStreetMap, as Overture Maps publishes it, and write plan.json.

    python3 tools/places/hwaseong/plan.py FOLDER     # needs shapely

FOLDER holds building.json, infrastructure.json, water.json and segment.json: the features of the Overture release 2026-12-16 inside
127.000,37.270,127.032,37.298, as lists of records with a GeoJSON geometry. The result is committed, so the model needs no network.
Data: (c) OpenStreetMap contributors, ODbL 1.0. Plan metres: x east, y north, from the middle of the north water gate.
"""
import json
import math
import os
import sys

from shapely.geometry import LineString, Polygon, shape

LAT, LNG = 37.28765, 127.0174
KY, KX = 111132.9 - 559.8 * math.cos(2 * math.radians(LAT)), 111412.8 * math.cos(math.radians(LAT))
HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda c: ((c[0] - LNG) * KX, (c[1] - LAT) * KY)
R = lambda v: round(float(v), 1)
PALACE = {'신풍루': 'sinpungnu', '봉수당': 'bongsudang', '낙남헌': 'nangnamheon', '장락당': 'jangnakdang', '복내당': 'boknaedang', '좌익문': 'jwaikmun', '중앙문': 'jungyangmun', '외정리소': 'oejeongniso', '화령전': 'hwaryeongjeon', '서장대': 'seojangdae', '동장대': 'dongjangdae', '팔달문': 'paldalmun', '화서문': 'hwaseomun', '창룡문': 'changnyongmun',
          '서북공심돈': 'seobuk-gongsimdon', '동북공심돈': 'dongbuk-gongsimdon', '봉돈': 'bongdon', '북동포루': 'bukdong-poru', '동북포루': 'dongbuk-poru', '북포루': 'buk-poru', '북서포루': 'bukseo-poru', '서북각루': 'seobuk-gangnu', '장안문': 'janganmun'}


def box(p):
    q = p.minimum_rotated_rectangle
    r = list(q.exterior.coords)
    a, b = math.dist(r[0], r[1]), math.dist(r[1], r[2])
    d = (r[1][0] - r[0][0], r[1][1] - r[0][1]) if a >= b else (r[2][0] - r[1][0], r[2][1] - r[1][1])
    return [R(q.centroid.x), R(q.centroid.y), R(max(a, b)), R(min(a, b)), round(math.atan2(d[1], d[0]) % math.pi, 3)]


def main():
    read = lambda n: json.load(open(os.path.join(sys.argv[1], n + '.json'), encoding='utf-8'))
    walls = [[[R(x), R(y)] for x, y in LineString([P(c) for c in o['geometry']['coordinates']]).simplify(.25).coords] for o in read('infrastructure') if o.get('class') == 'city_wall']
    named, town = {}, []
    for o in read('building'):
        g = shape(o['geometry'])
        g = max(g.geoms, key=lambda q: q.area) if g.geom_type == 'MultiPolygon' else g
        p = Polygon([P(c) for c in g.exterior.coords])
        n = (o.get('names') or {}).get('primary')
        if n in PALACE:
            named[PALACE[n]] = box(p)
        elif p.area > 25 and math.hypot(p.centroid.x + 100, p.centroid.y) < 900:
            town.append(box(p) + [R(o.get('height') or (o.get('num_floors') or 0) * 3)])
    pond, stream = None, []
    for o in read('water'):
        n, g = (o.get('names') or {}).get('primary'), o['geometry']
        if n == '용연':
            pond = [[[R(x), R(y)] for x, y in map(P, r)][:-1] for r in g['coordinates']]
        if n == '수원천' and g['type'] == 'LineString':
            stream.append([[R(x), R(y)] for x, y in map(P, g['coordinates'])])
    roads = []
    for o in read('segment'):
        if o.get('subtype') == 'road' and o.get('class') in ('primary', 'secondary', 'tertiary', 'residential', 'unclassified'):
            q = [P(c) for c in o['geometry']['coordinates']]
            if any(math.hypot(x + 100, y) < 700 for x, y in q):
                roads.append([{'primary': 18, 'secondary': 14, 'tertiary': 9}.get(o['class'], 5), [[R(x), R(y)] for x, y in LineString(q).simplify(.5).coords]])
    json.dump({'_doc': 'Written by plan.py. (c) OpenStreetMap contributors, ODbL 1.0, through Overture Maps 2026-12-16. Plan metres: x east, y north, from 37.28765 N, 127.0174 E. Boxes: middle x, y, length, width, turn. town: the houses of today, with their height where it is known.',
               'walls': walls, 'named': named, 'pond': pond, 'stream': stream, 'town': town, 'roads': roads}, open(os.path.join(HERE, 'plan.json'), 'w', encoding='utf-8'), separators=(',', ':'))
    print(len(walls), 'walls', len(named), 'named', len(town), 'houses', len(stream), 'streams', len(roads), 'roads', named['janganmun'])


if __name__ == '__main__':
    main()
