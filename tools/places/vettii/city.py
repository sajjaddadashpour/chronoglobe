"""Draw the town round the house, simplified, from the city map of the Pompeii Bibliography and Mapping Project:
    python tools/places/vettii/city.py FOLDER      (needs numpy and shapely, and the network the first time)
Writes city.json, which town.mjs and afar.mjs build from. FOLDER keeps what was read from the map; it stays out of the repository.

What we take from the map: where the streets run, how far each house reaches, and which of its rooms were open to the sky.
What we draw ourselves: every house becomes a few rectangles on a grid of a metre and a half, set square to its block. So this is
our own coarse drawing, good for a look from above, and no copy of the map. Where the town is not excavated, blocks between the
streets the map projects are filled with invented houses (last number 1).
Near the house the streets are set straight, as in plan.mjs; that moves things by up to six metres, and it fades out by 280 m.
"""
import collections, json, math, os, random, sys, urllib.parse, urllib.request
import numpy as np
from shapely import affinity, set_precision
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union
from shapely.prepared import prep

HERE = os.path.dirname(os.path.abspath(__file__)); BASE = 'https://services.arcgis.com/2gdL2gxYNFY2TOUb/arcgis/rest/services/'
LAT, LNG, TURN = 40.752081, 14.484639, math.radians(26.94)  # as in place.json
CELL = 1.5
OPEN = {'garden', 'peristyle'}
# Buildings that afar.mjs draws by hand
OWN = ('VII.8.1', 'VII.7.31', 'VII.7.32', 'VIII.1.1', 'VIII.1.2', 'VIII.1.3', 'VII.4.1', 'VIII.7.30', 'VIII.7.16', 'VIII.7.20', 'VIII.7.19', 'VIII.7.28', 'II.6.1', 'II.7.1')


def layer(folder, name, path, page):
    f = os.path.join(folder, name + '.json')
    if not os.path.exists(f):
        got = []
        while True:
            q = dict(where='1=1', outFields='*', outSR=4326, returnGeometry='true', resultOffset=len(got), resultRecordCount=page, geometryPrecision=7, f='json')
            d = json.load(urllib.request.urlopen(BASE + path + '/query?' + urllib.parse.urlencode(q), timeout=90)); got += d['features']
            if not d['features'] or not d.get('exceededTransferLimit'):
                break
        json.dump(got, open(f, 'w'))
    return json.load(open(f))


def plan(p):  # degrees to metres on the axes of the house, then the streets near the house set straight
    e, n = (p[0] - LNG) * 111320 * math.cos(math.radians(LAT)) * 1.0013, (p[1] - LAT) * 111050
    x, y = e * math.cos(TURN) + n * math.sin(TURN), -e * math.sin(TURN) + n * math.cos(TURN)
    return straight(x, y)


def straight(x, y):
    k = min(1, max(0, (280 - math.hypot(x, y)) / 165)); k = k * k * (3 - 2 * k)
    return x - .038 * (y + 1) * k, y - .057 * (x - 12) * k


def shape(f):
    g = f.get('geometry') or {}
    out = [Polygon([plan(p) for p in r]).buffer(0) for r in g.get('rings', []) if len(r) > 3]
    if not out:
        return Polygon()
    a = out[0]
    for b in out[1:]:
        a = a.difference(b) if a.contains(b.representative_point()) else a.union(b)
    return a


def parts(g):
    return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and not q.is_empty]


def angle(g):  # the direction of the walls of a block: the strongest one, a quarter turn either way
    s = c = 0.
    for q in parts(g):
        P = list(q.exterior.coords)
        for a, b in zip(P, P[1:]):
            l, t = math.dist(a, b), math.atan2(b[1] - a[1], b[0] - a[0]) * 4
            s += l * math.sin(t); c += l * math.cos(t)
    return math.atan2(s, c) / 4


def rectangles(mask, most=(6, 14)):  # cover the filled cells with few rectangles, the largest first
    m, out = mask.copy(), []
    while m.any():
        h, best = np.zeros(m.shape[1], int), (0,)
        for r in range(m.shape[0]):
            h = np.where(m[r], h + 1, 0)
            for c in range(m.shape[1]):
                low = 99
                for d in range(c, m.shape[1]):
                    low = min(low, h[d])
                    if not low:
                        break
                    w = d - c + 1; a, b = min(low, most[1]), min(w, most[1])
                    if min(a, b) > most[0]:
                        a, b = (most[0], b) if a < b else (a, most[0])
                    v = a * b * (1.25 if min(a, b) > 2 else 1)
                    if v > best[0]:
                        best = (v, r - a + 1, c, a, b)
        _, r, c, a, b = best; m[r:r + a, c:c + b] = False
        out.append((r, c, a, b))
    return out


class Town:
    def __init__(self, streets):
        self.streets, self.out, self.courts = prep(streets.buffer(.2)), [], []

    def house(self, body, yards, atria, t, h, guess):
        """body: the ground of one house; yards: [shape, planted]; atria: the halls with a hole in their roof."""
        cx, cy = body.centroid.coords[0]; turn = lambda g: affinity.rotate(affinity.translate(g, -cx, -cy), -t, (0, 0), use_radians=True)
        B = turn(body); x0, y0, x1, y1 = B.bounds; nx, ny = max(1, round((x1 - x0) / CELL)), max(1, round((y1 - y0) / CELL)); sx, sy = (x1 - x0) / nx, (y1 - y0) / ny
        at = lambda u, v: (round(cx + u * math.cos(t) - v * math.sin(t), 1), round(cy + u * math.sin(t) + v * math.cos(t), 1))
        full, yard = np.zeros((ny, nx), bool), np.zeros((ny, nx), bool); PB = prep(B.buffer(.3)); Y = prep(turn(unary_union([y for y, _ in yards])).buffer(-.4)) if yards else None
        for j in range(ny):
            for i in range(nx):
                p = Point(x0 + (i + .5) * sx, y0 + (j + .5) * sy); full[j, i] = PB.contains(p); yard[j, i] = bool(Y) and Y.contains(p)
        roofed = full & ~yard
        for a in atria:
            A = turn(a); u0, v0, u1, v1 = A.bounds
            if A.area < 34 or min(u1 - u0, v1 - v0) < 5 or A.area < .6 * (u1 - u0) * (v1 - v0):
                continue
            i0, i1, j0, j1 = [round(v) for v in ((u0 - x0) / sx, (u1 - x0) / sx, (v0 - y0) / sy, (v1 - y0) / sy)]
            if i1 - i0 < 3 or j1 - j0 < 3 or not roofed[j0:j1, i0:i1].size or roofed[j0:j1, i0:i1].mean() < .9:
                continue
            roofed[j0:j1, i0:i1] = False
            self.out.append([*at(x0 + (i0 + i1) / 2 * sx, y0 + (j0 + j1) / 2 * sy), round((i1 - i0) * sx, 1), round((j1 - j0) * sy, 1), round(t, 3), round(h + .5, 1), 2, 0, 0, guess])
        for r, c, a, b in rectangles(roofed):
            if a * b < 3:
                continue
            u, v, w, d = x0 + (c + b / 2) * sx, y0 + (r + a / 2) * sy, b * sx, a * sy
            road = court = 0
            for k, (p, q, du, dv, n) in enumerate([(u + w / 2, v, .9, 0, d), (u, v + d / 2, 0, .9, w), (u - w / 2, v, -.9, 0, d), (u, v - d / 2, 0, -.9, w)]):  # sides: east, north, west, south, as the block lies
                if self.streets.contains(Point(at(p + du, q + dv))):
                    road |= 1 << k
                i, j = int((p + du - x0) // sx), int((q + dv - y0) // sy)
                if 0 <= i < nx and 0 <= j < ny and yard[j, i]:
                    court |= 1 << k
            up = h + self.r.choice([-.5, 0, 0, .3]) + (2.7 if min(w, d) > 4 and self.r.random() < (.16 if road else .07) else 0) - (1.1 if min(w, d) < 3.2 else 0)
            self.out.append([*at(u, v), round(w, 1), round(d, 1), round(t, 3), round(max(2.8, up), 1), 1, road, court, guess])
        if yards:
            for r, c, a, b in rectangles(yard & full, (12, 40)):
                if a * b >= 4:
                    u, v = x0 + (c + b / 2) * sx, y0 + (r + a / 2) * sy; self.courts.append([*at(u, v), round(b * sx, 1), round(a * sy, 1), round(t, 3), int(any(p and turn(y).contains(Point(u, v)) for y, p in yards))])


def pieces(G):  # streets cut into squares, so that they can lie on the land
    G = G.simplify(.8).buffer(0); x0, y0, x1, y1 = G.bounds; out = []
    for i in range(int((x1 - x0) // 24) + 1):
        for j in range(int((y1 - y0) // 24) + 1):
            for q in parts(set_precision(G.intersection(box(x0 + i * 24, y0 + j * 24, x0 + i * 24 + 24, y0 + j * 24 + 24)), .1)):
                if q.area <= 1:
                    continue
                q = [q]
                if q[0].interiors:
                    c, b = q[0].interiors[0].centroid.x, q[0].bounds; q = [w for s in (box(b[0], b[1], c, b[3]), box(c, b[1], b[2], b[3])) for w in parts(q[0].intersection(s))]
                out += [[[round(u, 1), round(v, 1)] for u, v in w.exterior.coords[:-1]] for w in q if w.area > 1]
    return out


def main(folder):
    S, R = layer(folder, 'str', 'PBMP_NavMap2_STR/FeatureServer/0', 500), layer(folder, 'rooms', 'PBMP_ROOM_City_Poly_007/FeatureServer/9', 2000)
    roads = unary_union([shape(s).buffer(.05) for s in S if 'amphitheater' not in str(s['attributes'].get('NAME_1'))]); town = Town(roads); rnd = town.r = random.Random(79)
    H = collections.defaultdict(list)
    for r in R:
        n = r['attributes'].get('Human_read'); g = shape(r)
        if n and not g.is_empty and n.count('.') >= 3:
            H['.'.join(n.split('.')[:3])].append((r['attributes'].get('Type'), g))
    blocks, taken = collections.defaultdict(list), []
    for k, v in H.items():
        blocks['.'.join(k.split('.')[:2])] += [g for _, g in v]; taken += [g for _, g in v]
    turns = {k: angle(MultiPolygon([q for g in v for q in parts(g)])) for k, v in blocks.items()}
    for k, v in sorted(H.items()):
        if k in OWN or k == 'VI.15.1' or not k[0] in 'IV':
            continue
        body = unary_union([g.buffer(.55, join_style=2) for _, g in v]).buffer(.4, join_style=2).buffer(-.4, join_style=2)
        yards = [(g, t in OPEN) for t, g in v if t in OPEN or g.area > 260]; atria = [g for t, g in v if t == 'atrium']; h = rnd.choice([4.2, 4.6, 5, 5.4, 5.8, 6.2])
        for q in parts(body):
            if q.area > 14:
                town.house(q, [y for y in yards if y[0].intersects(q)], [a for a in atria if a.intersects(q)], turns['.'.join(k.split('.')[:2])], h, 0)
    # the town that is still under the ground: what lies between the streets and inside the wall, and holds no known room
    edge = roads.buffer(75).buffer(-75); walls = [straight(*p) for p in json.load(open(os.path.join(HERE, 'wall.json')))['line']]; inside = Polygon(walls).buffer(-9)
    known = unary_union([g.buffer(1.4) for g in taken])
    left = inside.difference(roads.buffer(.6)).difference(known).buffer(-3).buffer(3)
    for q in parts(left):
        if q.area < 160:
            continue
        t = angle(q.simplify(2)); c = q.centroid; L = affinity.rotate(q, -t, c, use_radians=True); x0, y0, x1, y1 = L.bounds; back = lambda g: affinity.rotate(g, t, c, use_radians=True); long = y1 - y0 > x1 - x0
        a0, a1, b0, b1 = (y0, y1, x0, x1) if long else (x0, x1, y0, y1); rows = max(1, round((b1 - b0) / 19)); mk = lambda a, b, c_, d: box(c_, a, d, b) if long else box(a, c_, b, d)
        east = c.x > 380 and c.y < -190  # the south-east of the town had many gardens and vineyards
        for i in range(rows):
            lo, hi = b0 + (b1 - b0) * i / rows, b0 + (b1 - b0) * (i + 1) / rows; a = a0
            while a < a1 - 5:
                w = rnd.uniform(9, 19); e = min(a1, a + w); e = a1 if a1 - e < 6 else e; lot = back(mk(a, e, lo, hi)).intersection(q).buffer(-.05); a = e
                for g in parts(lot):
                    if g.area < 25:
                        continue
                    if rnd.random() < (.45 if east else .1):
                        town.house(g, [(g.buffer(-1.6), True)], [], t, 3, 1); continue
                    w = min(w, 19); m = e - w / 2; d = hi - lo; f = i % 2
                    s0, s1 = (lo + d * .58, lo + d * .9) if not f else (lo + d * .1, lo + d * .42); g0, g1 = (lo + d * .14, lo + d * .4) if not f else (lo + d * .6, lo + d * .86)
                    town.house(g, [(back(mk(m - w * .3, m + w * .3, s0, s1)), rnd.random() < .6)] if w > 10 and rnd.random() < .85 else [], [back(mk(m - 4, m + 4, g0 - 1, g1 + 1))] if w > 12 else [], t, rnd.choice([4.2, 4.8, 5.2, 5.8]), 1)
    frame = Polygon(walls).buffer(14)
    dug = unary_union([shape(s).buffer(.05) for s in S if s['attributes'].get('FCLASS_ALIAS') != 'Projected Streets' and 'amphitheater' not in str(s['attributes'].get('NAME_1'))])
    wall = [[round(v, 1) for v in p] for p in walls]
    tiles, more = pieces(dug.intersection(frame)), pieces(roads.difference(dug.buffer(.05)).intersection(frame))
    doc = 'Written by city.py: our own coarse drawing of the town, measured on the city map of the Pompeii Bibliography and Mapping Project. houses: [x, y, size across, size up, turn, height of the eaves, 1 roof or 2 hall with an open roof, sides on a street, sides on a court (bits: 1, 2, 4, 8), 1 if invented]. courts: [x, y, size across, size up, turn, 1 if planted]. streets: corners of pieces. under: the same for streets that the map only projects. wall: the line of wall.json, moved like the rest.'
    with open(os.path.join(HERE, 'city.json'), 'w') as f:
        f.write(json.dumps(dict(_doc=doc, houses=town.out, courts=town.courts, streets=tiles, under=more, wall=wall), separators=(',', ':')).replace('],[[', '],\n[[') + '\n')
    print(len(town.out), 'roofs,', sum(h[-1] for h in town.out), 'of them invented,', len(town.courts), 'courts,', len(tiles), 'pieces of street')


if __name__ == '__main__':
    main(sys.argv[1])
