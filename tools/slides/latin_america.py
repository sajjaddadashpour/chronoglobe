"""Two repairs to Latin America: Marajo, and independence on the 1840, 1849 and 1857 maps.

Marajo, the island in the mouth of the Amazon, belongs to whatever the basemap calls New Granada (later Venezuela)
from 1765 to 1910. marajo() gives it to the shape on the mainland beside it, in every one of those maps.

The other three maps start from the 1815 basemap. world.py lays independence in for 1840, but 1849 and 1857 start
from 1815 again, so both went back to Spanish viceroyalties. This pass runs last and uses only shapes that the
maps already hold, so it needs no geometry library:

- 1849 and 1857 take South America from the 1840 map. All three start from the same 1815 shapes, so the pieces fit.
- Mexico is cut from Central America along the 1878 basemap's own Mexico-Guatemala border, and the five Central
  American states take their 1878 shapes. The federation that joined them was dissolved in 1839.
- The Mosquito Coast, which the 1815 basemap gives to the United Kingdom, stays as it was. Nicaragua stops there.
- What the 1840 pass left under a viceroyalty's name takes the name the 1878 basemap gives the same land.
- Eastern Hispaniola was governed by Haiti from 1822 to 1844, and is the Dominican Republic after that.

build.py calls marajo() and lay() at the end. On its own this updates the map files: python3 tools/slides/latin_america.py
Running it twice changes nothing.
"""
import json
import os

W = 'https://en.wikipedia.org/wiki/'
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'data')
YEARS = (1840, 1849, 1857)
BASE_1815 = ('Viceroyalty of New Granada', 'Viceroyalty of Peru', 'Viceroyalty of Brazil',
             'United Provinces of the Río de la Plata', 'Paraguay')
FROM_1840 = BASE_1815 + ('Empire of Brazil', 'British Guiana', 'Mapuche', 'Pampas cultures', 'Republic of New Granada',
                         'Venezuela', 'Ecuador', 'Peru', 'Bolivia', 'Argentine Confederation', 'Uruguay', 'Chile')
RENAME = {
    'Viceroyalty of New Spain': ('Mexico', 'Mexican_War_of_Independence'),
    'Viceroyalty of Brazil': ('Empire of Brazil', 'Empire_of_Brazil'),
    'Viceroyalty of New Granada': ('British Guiana', 'British_Guiana'),
    'Viceroyalty of Peru': ('Mapuche', 'Mapuche'),
    'United Provinces of the Río de la Plata': ('Pampas cultures', 'Pampas'),
}
CENTRAL = {n: n.replace(' ', '_') for n in ('Guatemala', 'El Salvador', 'Honduras', 'Nicaragua', 'Costa Rica')}
MARAJO, BESIDE_MARAJO = (-49.6, -1.0), (-50.5, -9.0)
MOSQUITO = (-83.9, 13.2)                    # a point on the Mosquito Coast
COAST_SOUTH_OF_IT = [-83.9284, 11.499]      # the next point of Nicaragua's coast
# city -> (lon, lat, what each map must say)
CITIES = {
    'Mexico City': (-99.13, 19.43, 'Mexico'), 'Tuxtla': (-93.12, 16.75, 'Mexico'), 'Merida': (-89.62, 20.97, 'Mexico'),
    'Guatemala City': (-90.51, 14.63, 'Guatemala'), 'San Salvador': (-89.19, 13.75, 'El Salvador'),
    'Tegucigalpa': (-87.21, 14.09, 'Honduras'), 'Managua': (-86.2, 12.1, 'Nicaragua'),
    'San Jose': (-84.09, 9.93, 'Costa Rica'), 'Bogota': (-74.07, 4.71, 'Republic of New Granada'),
    'Caracas': (-66.9, 10.45, 'Venezuela'), 'Quito': (-78.5, -0.2, 'Ecuador'), 'Lima': (-76.9, -12.05, 'Peru'),
    'La Paz': (-68.15, -16.5, 'Bolivia'), 'Santiago': (-70.67, -33.45, 'Chile'), 'Asuncion': (-57.4, -25.4, 'Paraguay'),
    'Cordoba': (-64.2, -31.4, 'Argentine Confederation'), 'Durazno': (-56.5, -33.4, 'Uruguay'),
    'Ouro Preto': (-43.5, -20.4, 'Empire of Brazil'), 'Havana': (-82.3, 23.0, 'Spain'),
}


def polys(g):
    return [] if not g else g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]


def name(f):
    return (f.get('properties') or {}).get('NAME')


def inside(x, y, ring):
    c, j = False, len(ring) - 1
    for i, a in enumerate(ring):
        b = ring[j]
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]:
            c = not c
        j = i
    return c


def at(features, x, y):
    return sorted({name(f) for f in features for p in polys(f.get('geometry'))
                   if inside(x, y, p[0]) and not any(inside(x, y, h) for h in p[1:])} - {None})


def near(p, q):
    return (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2


def feature(new, year, article, polygons):
    return {'type': 'Feature',
            'properties': {'NAME': new, 'ABBREVN': new, 'SUBJECTO': new, 'PARTOF': new, 'BORDERPRECISION': 1,
                           'SOURCE': W + article, 'SLIDE': year},
            'geometry': {'type': 'MultiPolygon', 'coordinates': polygons}}


def border(ring, other):
    """The longest run of vertices that `ring` shares with `other`, in order."""
    ring = ring[:-1]
    shared = [min(near(p, q) for q in other) < 1e-6 for p in ring]
    n, best = len(ring), []
    for s in range(n):
        if shared[s] and not shared[s - 1]:
            run = []
            while shared[(s + len(run)) % n] and len(run) < n:
                run.append(ring[(s + len(run)) % n])
            best = max(best, run, key=len)
    return best


def cut(ring, line, drop):
    """Cut a closed ring along `line` and keep the side that does not contain the point `drop`."""
    r = ring[:-1]
    i, j = (min(range(len(r)), key=lambda k: near(r[k], e)) for e in (line[0], line[-1]))
    walk = lambda a, b: r[a:b + 1] if a <= b else r[a:] + r[:b + 1]
    sides = [walk(j, i) + line[1:-1], walk(i, j) + line[-2:0:-1]]
    keep = [s for s in sides if not inside(*drop, s)]
    if len(keep) != 1:
        raise ValueError('the line does not cut the shape in two')
    return keep[0] + keep[0][:1]


def marajo(features):
    """Move the island of Marajo to the shape that holds the mainland beside it. Changes `features` in place."""
    owner = next(f for f in features if at([f], *BESIDE_MARAJO))
    for f in features:
        if f is owner or not at([f], *MARAJO):
            continue
        ps = polys(f['geometry'])
        island = [p for p in ps if inside(*MARAJO, p[0])]
        assert all(max(q[0] for q in p[0]) - min(q[0] for q in p[0]) < 4 for p in island), 'not an island'
        f['geometry'] = {'type': 'MultiPolygon', 'coordinates': [p for p in ps if p not in island]}
        owner['geometry'] = {'type': 'MultiPolygon', 'coordinates': polys(owner['geometry']) + island}
    return features


def lay(year, features, of_1840, of_1878):
    """Return the feature list for `year`. `of_1840` is the 1840 map, before or after this pass."""
    later = {}
    for f in of_1878:
        if name(f) in CENTRAL or name(f) == 'Mexico':
            later[name(f)] = [[[[round(p[0], 4), round(p[1], 4)] for p in r] for r in poly] for poly in polys(f['geometry'])]
    if year != 1840 and any(name(f) == 'Viceroyalty of New Granada' for f in features):
        features = [f for f in features if name(f) not in BASE_1815]
        for f in of_1840:
            if name(f) in FROM_1840 and not (name(f) == 'Pampas cultures' and 'SLIDE' not in f['properties']):
                f = json.loads(json.dumps(f))
                if 'SLIDE' in f['properties']:
                    f['properties']['SLIDE'] = year
                features.append(f)
    out = []
    for f in features:
        if name(f) in RENAME:
            new, article = RENAME[name(f)]
            f = feature(new, year, article, polys(f['geometry']))
        if name(f) == 'Mexico' and at([f], *CITIES['Guatemala City'][:2]):
            whole = f['geometry']
            line = border(later['Guatemala'][0][0], later['Mexico'][0][0])
            f = feature('Mexico', year, 'Mexican_War_of_Independence',
                        [[cut(p[0], line, CITIES['Guatemala City'][:2])] + p[1:] if inside(*CITIES['Guatemala City'][:2], p[0]) else p
                         for p in polys(f['geometry'])])
            states = {n: later[n] for n in CENTRAL}
            main = next(p[0] for p in polys(whole) if inside(*CITIES['Guatemala City'][:2], p[0]))
            for uk in (p[0] for g in features if name(g) == 'United Kingdom' for p in polys(g['geometry']) if inside(*MOSQUITO, p[0])):
                line = [COAST_SOUTH_OF_IT] + border(uk, main)
                states['Nicaragua'] = [[cut(states['Nicaragua'][0][0], line, MOSQUITO)]]
            out += [feature(n, year, a, states[n]) for n, a in CENTRAL.items()]
        if name(f) == 'Spain':
            east = [p for p in polys(f['geometry']) if inside(-70.2, 18.7, p[0])]
            if east:
                f = json.loads(json.dumps(f))
                f['geometry'] = {'type': 'MultiPolygon', 'coordinates': [p for p in polys(f['geometry']) if p not in east]}
                out.append(feature('Haiti', year, 'Haitian_occupation_of_Santo_Domingo', east) if year == 1840
                           else feature('Dominican Republic', year, 'Dominican_War_of_Independence', east))
        out.append(f)
    return out


def problems(year, features):
    want = {**CITIES, 'Santo Domingo': (-70.2, 18.7, 'Haiti' if year == 1840 else 'Dominican Republic'),
            'Marajo': MARAJO + ('Empire of Brazil',), 'Temuco': (-72.2, -38.7, 'Mapuche'), 'Port-au-Prince': (-72.2, 18.6, 'Haiti')}
    bad = [(year, c, at(features, x, y), n) for c, (x, y, n) in want.items() if at(features, x, y) != [n]]
    return bad + [(year, 'still named', name(f)) for f in features if (name(f) or '').startswith('Viceroyalty of')]


def main():
    def load(path):
        with open(path, encoding='utf-8') as fh:
            return json.load(fh)
    index = load(os.path.join(DATA, 'index.json'))
    files = {e['year']: [os.path.join(DATA, e['file'])] for e in index if 1765 <= e['year'] <= 1910}
    for y in files:
        detail = os.path.join(DATA, 'detail', f'world_{y}.orig.geojson')
        files[y] += [detail] if os.path.exists(detail) else []
    maps = {p: load(p) for ps in files.values() for p in ps}
    before = {p: json.dumps(m) for p, m in maps.items()}
    for m in maps.values():
        marajo(m['features'])
    of_1840, of_1878 = maps[files[1840][0]]['features'], maps[files[1878][0]]['features']
    bad = []
    for y in YEARS:
        m = maps[files[y][0]]
        m['features'] = lay(y, m['features'], of_1840, of_1878)
        bad += problems(y, m['features'])
    for p in bad:
        print('FAIL', p)
    if bad:
        return 1
    for p, m in maps.items():
        if json.dumps(m) != before[p]:
            with open(p, 'w', encoding='utf-8') as fh:
                json.dump(m, fh, separators=(',', ':'), ensure_ascii=False)
            print('wrote', os.path.basename(p))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
