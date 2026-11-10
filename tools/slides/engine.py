"""Cut and reassign polygons on a historical-basemaps snapshot.

New shapes are clipped to land already in the snapshot, so coastlines stay the
basemap's. Every new feature records SOURCE and SLIDE. Re-runnable: bases are
copied once into public/data/detail/slides_base and never overwritten.
"""
import os, json, shutil
from shapely.geometry import shape, mapping, Polygon, MultiPolygon, box, Point
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely.validation import make_valid

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DATA = os.path.join(ROOT, 'public', 'data')
BASE = os.path.join(DATA, 'detail', 'slides_base')
W = 'https://en.wikipedia.org/wiki/'

ORIG_YEARS = [1700, 1715, 1783, 1800, 1815, 1878, 1880, 1900, 1914, 1920, 1930, 1938, 1945, 1960, 1994]


def ensure_bases():
    os.makedirs(BASE, exist_ok=True)
    for y in ORIG_YEARS:
        dest = os.path.join(BASE, f'world_{y}.geojson')
        src = os.path.join(DATA, f'world_{y}.geojson')
        if not os.path.exists(dest) and os.path.exists(src):
            shutil.copy(src, dest)


def load_base(year):
    ensure_bases()
    return json.load(open(os.path.join(BASE, f'world_{year}.geojson')))


def poly(pts):
    g = Polygon(pts)
    if not g.is_valid:
        g = make_valid(g)
    if g.geom_type == 'MultiPolygon':
        g = max(g.geoms, key=lambda p: p.area)
    return g


def unite(geoms):
    geoms = [g for g in geoms if g is not None and not g.is_empty]
    if not geoms:
        return None
    return geoms[0] if len(geoms) == 1 else unary_union(geoms)


def as_polys(g, min_area=0.02):
    if g is None or getattr(g, 'is_empty', True):
        return None
    g = make_valid(g)
    parts = []
    bag = [g] if g.geom_type == 'Polygon' else list(getattr(g, 'geoms', []))
    for p in bag:
        if p.geom_type == 'MultiPolygon':
            bag.extend(p.geoms)
            continue
        if p.geom_type == 'Polygon' and p.area >= min_area and len(p.exterior.coords) >= 4:
            parts.append(orient(p, 1.0))
    return MultiPolygon(parts) if parts else None


def clean(g, tol=0.012):
    g = as_polys(g)
    if g is None:
        return None
    g = g.simplify(tol, preserve_topology=True)
    return as_polys(make_valid(g), 0.015)


def rnd(c):
    if isinstance(c, (list, tuple)):
        if c and isinstance(c[0], (int, float)) and not isinstance(c[0], bool):
            return [round(float(c[0]), 4), round(float(c[1]), 4)]
        return [rnd(x) for x in c]
    return c


def geom_of(features, *names):
    want = set(names)
    parts = []
    for f in features:
        if f.get('geometry') and (f.get('properties') or {}).get('NAME') in want:
            try:
                parts.append(make_valid(shape(f['geometry'])))
            except Exception:
                pass
    return unite(parts) if parts else None


class Slide:
    def __init__(self, year, fc):
        self.year = year
        self.fc = fc
        self.features = fc['features']
        self.assigned = set()
        self.log = []

    def _add(self, geom, name, source, extra=None):
        geom = clean(geom)
        if geom is None:
            return 0
        props = {
            'NAME': name, 'ABBREVN': name, 'SUBJECTO': name, 'PARTOF': name,
            'BORDERPRECISION': 1, 'SOURCE': source, 'SLIDE': self.year,
        }
        if extra:
            props.update(extra)
        gi = geom.__geo_interface__
        self.features.append({
            'type': 'Feature', 'properties': props,
            'geometry': {'type': gi['type'], 'coordinates': rnd(gi['coordinates'])},
        })
        self.assigned.add(name)
        self.log.append((name, round(geom.area, 1)))
        return geom.area

    def rename(self, old, new, source=None):
        n = 0
        for f in self.features:
            p = f.get('properties') or {}
            if p.get('NAME') != old:
                continue
            p['NAME'] = p['ABBREVN'] = new
            if p.get('SUBJECTO') == old:
                p['SUBJECTO'] = new
            if p.get('PARTOF') == old:
                p['PARTOF'] = new
            if source:
                p['SOURCE'] = source
                p['SLIDE'] = self.year
                p['BORDERPRECISION'] = min(p.get('BORDERPRECISION') or 1, 2)
            n += 1
        if n:
            self.assigned.add(new)
        return n

    def carve(self, geom, name, source, extra=None, only_from=None, min_area=0.05):
        """Cut geom out of existing features and give it `name`. Locked names are skipped."""
        geom = as_polys(make_valid(geom)) if geom is not None else None
        if geom is None:
            return 0
        taken = None
        kept = []
        for f in self.features:
            p = f.get('properties') or {}
            nm = p.get('NAME')
            if not f.get('geometry') or p.get('GULF_ISLAND'):
                kept.append(f)
                continue
            # A named donor list is explicit. Otherwise leave shapes this slide already assigned.
            if only_from is None and nm in self.assigned:
                kept.append(f)
                continue
            if only_from is not None and nm not in only_from:
                kept.append(f)
                continue
            try:
                g = make_valid(shape(f['geometry']))
            except Exception:
                kept.append(f)
                continue
            if g.is_empty or not g.intersects(geom):
                kept.append(f)
                continue
            inter = as_polys(g.intersection(geom), min_area)
            if inter is None:
                kept.append(f)
                continue
            rest = as_polys(g.difference(geom), 0.02)
            if rest is not None:
                f = json.loads(json.dumps(f))
                gi = rest.__geo_interface__
                f['geometry'] = {'type': gi['type'], 'coordinates': rnd(gi['coordinates'])}
                kept.append(f)
            taken = inter if taken is None else unary_union([taken, inter])
        self.features = kept
        self.fc['features'] = kept
        return self._add(taken, name, source, extra)

    def repool(self, bounds, claims, leftover, leftover_source, protect, min_area=0.08):
        """Dissolve every unprotected feature inside bounds, then hand the pieces to claims.
        The first claim that covers a spot wins. Whatever is left becomes `leftover`."""
        boxg = box(*bounds)
        pool = None
        kept = []
        for f in self.features:
            p = f.get('properties') or {}
            if not f.get('geometry') or p.get('GULF_ISLAND') or protect(f):
                kept.append(f)
                continue
            try:
                g = make_valid(shape(f['geometry']))
            except Exception:
                kept.append(f)
                continue
            if g.is_empty or g.area > 8000 or not g.intersects(boxg):
                kept.append(f)
                continue
            cut = as_polys(g.intersection(boxg), 0.02)
            rest = as_polys(g.difference(boxg), 0.02)
            if rest is not None:
                f = json.loads(json.dumps(f))
                gi = rest.__geo_interface__
                f['geometry'] = {'type': gi['type'], 'coordinates': rnd(gi['coordinates'])}
                kept.append(f)
            if cut is not None:
                pool = cut if pool is None else unary_union([pool, cut])
        self.features = kept
        self.fc['features'] = kept
        if pool is None:
            return 0
        pool = as_polys(make_valid(pool), 0.02)
        # merge same-name claims, preserving first-seen order
        merged, seen = [], {}
        for c in claims:
            if c['name'] in seen:
                seen[c['name']]['geom'] = unite([seen[c['name']]['geom'], c['geom']])
            else:
                seen[c['name']] = dict(c)
                merged.append(seen[c['name']])
        for c in merged:
            piece = as_polys(make_valid(c['geom']).intersection(pool), min_area)
            if piece is None:
                continue
            pool = as_polys(make_valid(pool.difference(piece)), 0.02)
            self._add(piece, c['name'], c['source'], c.get('extra'))
            if pool is None:
                break
        left = 0
        if pool is not None and pool.area >= min_area:
            left = pool.area
            self._add(pool, leftover, leftover_source)
            rp = pool.representative_point()
            self.log.append((f'leftover:{leftover}', round(left, 1), round(rp.x, 2), round(rp.y, 2)))
        return left

    def at(self, lon, lat):
        pt = Point(lon, lat)
        hits = []
        for f in self.features:
            if not f.get('geometry'):
                continue
            try:
                g = shape(f['geometry'])
            except Exception:
                continue
            if g.intersects(pt):
                hits.append((f.get('properties') or {}).get('NAME'))
        return hits

    def write(self):
        # drop empties
        out = []
        for f in self.features:
            if not f.get('geometry'):
                continue
            coords = f['geometry'].get('coordinates')
            if not coords:
                continue
            out.append(f)
        self.features = out
        self.fc['features'] = out
        self.fc['name'] = f'world_{self.year}'
        path = os.path.join(DATA, f'world_{self.year}.geojson')
        json.dump(self.fc, open(path, 'w'), ensure_ascii=False, separators=(',', ':'))
        return path


def upsert_index(years):
    path = os.path.join(DATA, 'index.json')
    idx = json.load(open(path))
    have = {e['year'] for e in idx}
    for y in years:
        if y not in have:
            idx.append({'year': y, 'file': f'world_{y}.geojson'})
    idx.sort(key=lambda e: e['year'])
    json.dump(idx, open(path, 'w'), indent=0, ensure_ascii=False)
    return [e['year'] for e in idx]
