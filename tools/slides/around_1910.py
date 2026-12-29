"""Three repairs around 1910 and one at the end of the century.

The 1910 map is a copy of 1900, so it missed what happened in between. The 1914 basemap already has the shapes:

- 1910: Panama is separate from Colombia (1903), and Norway from Sweden (1905).
- 1900 and 1910: Cuba and Puerto Rico are no longer Spain's (1898).
- 1994, 2000 and 2010: Switzerland's shape had no name; the name sat on a speck on its southern border.

build.py calls repair() at the end. On its own it updates the map files: python3 tools/slides/around_1910.py
Running it twice changes nothing. No geometry library needed.
"""
import json
import os

from latin_america import DATA, at, border, cut, feature, inside, name, polys

YEARS = (1900, 1910, 1994, 2000, 2010)
CUBA, PUERTO_RICO, PANAMA, OSLO, BERN = (-82.3, 23.0), (-66.4, 18.2), (-80.2, 8.6), (10.4, 60.4), (7.6, 46.8)
WANT = {
    1900: {CUBA: 'Cuba', PUERTO_RICO: 'Puerto Rico', PANAMA: 'Colombia', OSLO: 'Sweden–Norway', BERN: 'Switzerland'},
    1910: {CUBA: 'Cuba', PUERTO_RICO: 'Puerto Rico', PANAMA: 'Panama', OSLO: 'Norway', BERN: 'Switzerland',
           (17.3, 59.6): 'Sweden', (-74.07, 4.71): 'Colombia', (-3.7, 40.4): 'Spain'},
    1994: {BERN: 'Switzerland'}, 2000: {BERN: 'Switzerland'}, 2010: {BERN: 'Switzerland'},
}


def shapes(features, wanted):
    return [[[[round(p[0], 4), round(p[1], 4)] for p in r] for r in poly]
            for f in features if name(f) == wanted for poly in polys(f['geometry'])]


def repair(year, features, of_1914):
    out = []
    for f in features:
        n, ps = name(f), polys(f.get('geometry'))
        if year in (1900, 1910) and n == 'Spain':
            for new, where, article in (('Cuba', CUBA, 'United_States_Military_Government_in_Cuba' if year == 1900
                                         else 'Republic_of_Cuba_(1902–1959)'),
                                        ('Puerto Rico', PUERTO_RICO, 'Foraker_Act')):
                island = [p for p in ps if inside(*where, p[0])]
                if island:
                    ps = [p for p in ps if p not in island]
                    out.append(feature(new, year, article, island))
            if not ps:
                continue
            f = {**f, 'geometry': {'type': 'MultiPolygon', 'coordinates': ps}}
        if year == 1910 and n == 'Colombia' and at([f], *PANAMA):
            panama = shapes(of_1914, 'Panama')
            line = border(panama[0][0], shapes(of_1914, 'Colombia')[0][0])
            f = feature('Colombia', year, 'Separation_of_Panama_from_Colombia', [[cut(ps[0][0], line, PANAMA)]])
            out.append(feature('Panama', year, 'Separation_of_Panama_from_Colombia', panama))
        if year == 1910 and n == 'Sweden–Norway':
            out += [feature(s, year, 'Dissolution_of_the_union_between_Norway_and_Sweden', shapes(of_1914, s))
                    for s in ('Norway', 'Sweden')]
            continue
        if year >= 1994 and not n and at([{**f, 'properties': {'NAME': '?'}}], *BERN):
            f = {**f, 'properties': {**f['properties'], **{k: 'Switzerland' for k in ('NAME', 'ABBREVN', 'SUBJECTO', 'PARTOF')}}}
        out.append(f)
    return out


def problems(year, features):
    return [(year, where, at(features, *where), n) for where, n in WANT[year].items() if at(features, *where) != [n]]


def main():
    def load(p):
        with open(p, encoding='utf-8') as fh:
            return json.load(fh)
    of_1914, bad, todo = load(os.path.join(DATA, 'world_1914.geojson'))['features'], [], []
    for y in YEARS:
        for p in (os.path.join(DATA, f'world_{y}.geojson'), os.path.join(DATA, 'detail', f'world_{y}.orig.geojson')):
            if os.path.exists(p):
                m = load(p)
                new = repair(y, m['features'], of_1914)
                bad += problems(y, new)
                if new != m['features']:
                    todo.append((p, {**m, 'features': new}))
    for b in bad:
        print('FAIL', b)
    if bad:
        return 1
    for p, m in todo:
        with open(p, 'w', encoding='utf-8') as fh:
            json.dump(m, fh, separators=(',', ':'), ensure_ascii=False)
        print('wrote', os.path.basename(p))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
