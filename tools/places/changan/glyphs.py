"""Characters for signboards, cut into flat triangles:  python tools/places/changan/glyphs.py <folder with the font's .woff2 files>

The font is LXGW WenKai TC (SIL Open Font License 1.1, npm @fontsource/lxgw-wenkai-tc), a modern hand in regular script. Tang sign writers
used regular script too, but none of their boards survives, so every sign is ours. Needs fonttools, brotli, shapely, mapbox_earcut.
"""
import glob
import json
import os
import sys

import mapbox_earcut as cut
import numpy as np
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
from shapely.geometry import Polygon
from shapely.ops import unary_union

WORDS = '市署平準局絹帛胡餅酒藥鐵器鞍轡瓷骨梳香料筆紙安米行衣肆店竇家牡丹茶湯福門燈火樹銀花合星橋鎖開暗塵隨馬去明月逐人來上元'


def flat(rec, n=5):
    out, cur, at = [], [], (0, 0)
    for op, a in rec:
        if op == 'moveTo':
            cur = [a[0]]
        elif op == 'lineTo':
            cur.append(a[0])
        elif op == 'qCurveTo':
            pts, p = list(a), cur[-1]
            for i in range(len(pts) - 1):
                c = pts[i]
                e = pts[i + 1] if i == len(pts) - 2 else ((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2)
                cur += [((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * c[0] + t * t * e[0], (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * c[1] + t * t * e[1]) for t in np.linspace(0, 1, n)[1:]]
                p = e
        elif op == 'curveTo':
            p = cur[-1]
            b, c, e = a
            cur += [tuple((1 - t) ** 3 * p[k] + 3 * t * (1 - t) ** 2 * b[k] + 3 * t * t * (1 - t) * c[k] + t ** 3 * e[k] for k in (0, 1)) for t in np.linspace(0, 1, n + 1)[1:]]
        elif op in ('closePath', 'endPath'):
            out.append(cur)
    return out


def main(folder):
    fonts = [TTFont(f) for f in sorted(glob.glob(folder + '/*400-normal.woff2'))]
    res = {}
    for ch in dict.fromkeys(WORDS):
        f = next((f for f in fonts if ord(ch) in f.getBestCmap()), None)
        if not f:
            print('missing', ch)
            continue
        pen = DecomposingRecordingPen(f.getGlyphSet())
        f.getGlyphSet()[f.getBestCmap()[ord(ch)]].draw(pen)
        em, shape = f['head'].unitsPerEm, None
        area = lambda c: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(c, c[1:] + c[:1]))
        rings = [c for c in flat(pen.value) if len(c) > 2]
        big = max(rings, key=lambda c: abs(area(c)))
        sign = np.sign(area(big))
        solid = unary_union([Polygon(c).buffer(0) for c in rings if np.sign(area(c)) == sign])
        holes = [Polygon(c).buffer(0) for c in rings if np.sign(area(c)) != sign]
        shape = (solid.difference(unary_union(holes)) if holes else solid).simplify(em * .004)
        P, T = [], []
        for g in getattr(shape, 'geoms', [shape]):
            loops = [np.array(r.coords)[:-1] for r in [g.exterior, *g.interiors]]
            v = np.concatenate(loops)
            t = cut.triangulate_float64(v, np.cumsum([len(q) for q in loops]).astype(np.uint32)).reshape(-1, 3)
            for a, b, c in t:
                u, w = v[b] - v[a], v[c] - v[a]
                T += [int(k) + len(P) for k in ((a, b, c) if u[0] * w[1] - u[1] * w[0] > 0 else (a, c, b))]
            P += [[round(float(x) / em - .5, 3), round(float(y) / em - .38, 3)] for x, y in v]
        res[ch] = [P, T]
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump({'_doc': 'Written by glyphs.py from LXGW WenKai TC (SIL OFL 1.1). Do not edit.', **res}, open(here + '/glyphs.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print(len(res), 'characters', sum(len(v[1]) // 3 for v in res.values()), 'triangles')


if __name__ == '__main__':
    main(sys.argv[1])
