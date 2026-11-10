"""Cut a basemap polygon along a real river or a short mountain line.

The piece we keep is a slice of the original polygon, so the coast and every
border we did not cut stay exactly as the basemap drew them. Natural Earth
rivers are public domain (ne_10m, v5.1.2).
"""
import json, os
from shapely.geometry import shape, Point, LineString
from shapely.ops import split, linemerge, unary_union
from shapely.validation import make_valid

HERE = os.path.dirname(os.path.abspath(__file__))
_RIVERS = None


def rivers():
    global _RIVERS
    if _RIVERS is None:
        g = json.load(open(os.path.join(HERE, 'ne_rivers.geojson')))
        _RIVERS = {}
        for f in g['features']:
            _RIVERS[f['properties']['name']] = shape(f['geometry'])
    return _RIVERS


def as_line(geom):
    if geom.geom_type == 'LineString':
        return geom
    merged = linemerge(geom)
    if merged.geom_type == 'LineString':
        return merged
    return max(getattr(merged, 'geoms', [merged]), key=lambda g: g.length)


def extend(line, dist=30):
    """Push both ends outward so the line crosses the whole polygon."""
    c = list(line.coords)
    def step(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = (dx * dx + dy * dy) ** 0.5 or 1
        return (b[0] + dx / L * dist, b[1] + dy / L * dist)
    return LineString([step(c[1], c[0])] + c + [step(c[-2], c[-1])])


def river(name):
    return extend(as_line(rivers()[name]))


def blade(coords, dist=25):
    return extend(LineString(coords), dist)


# Crest between the Kashmir valley and Ladakh, and the foot of the Pir Panjal
# south of Jammu. These are short ranges, extended so they sever the polygon.
CREST = blade([(75.4, 36.6), (76.2, 34.7), (77.0, 33.5), (78.3, 32.3), (80.8, 31.4)])
HILLS = blade([(71.6, 33.9), (73.0, 33.4), (74.2, 32.85), (75.2, 32.45), (76.4, 32.25), (77.6, 32.35), (79.0, 32.7)])
# West of Patna and Calcutta, down to the Bay of Bengal: the edge of the Bengal delta.
BENGAL_EDGE = blade([(88.6, 28.6), (87.3, 26.3), (86.0, 25.5), (84.2, 25.85), (83.7, 24.3), (85.0, 22.7), (86.6, 21.55), (87.5, 19.8)])


def _polygonal(geom):
    geom = make_valid(geom)
    if geom is None or geom.is_empty:
        return None
    if geom.geom_type == 'GeometryCollection':
        bits = [g for g in geom.geoms if g.geom_type in ('Polygon', 'MultiPolygon')]
        geom = unary_union(bits) if bits else None
    return geom


def part_with(geom, line, xy):
    """The slice of geom on the same side of line as xy. None if the line misses."""
    from shapely.ops import unary_union
    geom = _polygonal(geom)
    if geom is None or geom.is_empty:
        return None
    parts = split(geom, line)
    geoms = list(parts.geoms) if hasattr(parts, 'geoms') else [parts]
    hit = [g for g in geoms if g.area > 0.02 and g.intersects(Point(*xy))]
    if not hit:
        return None
    # A line that fails to cross returns the original as the only part.
    if len(geoms) == 1 and abs(geoms[0].area - geom.area) < 0.01:
        return None
    from shapely.ops import unary_union
    return unary_union(hit)


def part_without(geom, line, xy):
    """geom with the slice containing xy removed."""
    bit = part_with(geom, line, xy)
    if bit is None:
        return geom
    return make_valid(geom.difference(bit))
