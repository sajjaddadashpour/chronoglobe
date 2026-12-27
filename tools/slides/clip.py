"""Cut one shape with another, in plain Python.

The maps are mended with shapes that other years already hold. Until now that needed shapely, or two shapes that
happened to share a border. This does the four operations on any two shapes:

    from clip import minus, both, join
    left = minus(a, b)      # a without b
    same = both(a, b)       # what a and b share
    one  = join(a, b)       # a and b together

A shape is a list of polygons as GeoJSON has them: [[outer ring, hole, ...], ...]. How it works: every edge is split
where it meets another; a piece stays when the answer differs between its left and its right side; the pieces that
stay are walked into rings. Points closer than SNAP to each other, or to an edge, count as the same place, so two
drawings of one border do not leave slivers. Crumbs under `crumb` square degrees are dropped.

It is for a handful of shapes at a time, not for the whole world: two shapes of 700 points take well under a second.
"""
import math

SNAP = 1e-4         # degrees; about 11 metres
CRUMB = 0.02        # square degrees
SIDE = 1e-7


def area(ring):
    return sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(ring, ring[1:])) / 2


def size(shape):
    return sum(abs(area(p[0])) - sum(abs(area(h)) for h in p[1:]) for p in shape)


class _Index:
    """Even-odd test against many edges, by latitude band."""
    def __init__(self, edges):
        self.bands = {}
        for a, b in edges:
            for k in range(math.floor(min(a[1], b[1])), math.floor(max(a[1], b[1])) + 1):
                self.bands.setdefault(k, []).append((a, b))

    def has(self, x, y):
        c = False
        for a, b in self.bands.get(math.floor(y), ()):
            if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]:
                c = not c
        return c


def _snapper():
    seen = {}

    def snap(p):
        k = (round(p[0] / SNAP), round(p[1] / SNAP))
        for i in (0, -1, 1):
            for j in (0, -1, 1):
                q = seen.get((k[0] + i, k[1] + j))
                if q and math.hypot(p[0] - q[0], p[1] - q[1]) <= SNAP:
                    return q
        seen[k] = q = (p[0], p[1])
        return q
    return snap


def _edges(shape, snap):
    out = []
    for poly in shape:
        for ring in poly:
            r = _no_hairs([snap(p) for p in ring])
            out += [(a, b) for a, b in zip(r, r[1:] + r[:1]) if a != b]
    return out


def _no_hairs(r):
    """Without the points where a ring goes out and comes back along its own line. Such a hair has no width, so neither of its
    sides reads as land, the ring breaks there, and all the land in it would be dropped."""
    r = [p for p, q in zip(r, r[1:] + r[:1]) if p != q]
    i = 0
    while len(r) > 3 and i < len(r):
        a, tip, b = r[i - 1], r[i], r[(i + 1) % len(r)]
        if a == b or tip in (a, b) or _on(a, tip, b) or _on(b, a, tip):
            del r[i]
            i = max(0, i - 2)
        else:
            i += 1
    return r


def _cells(a, b, size=0.5):
    for i in range(math.floor((min(a[0], b[0]) - SNAP) / size), math.floor((max(a[0], b[0]) + SNAP) / size) + 1):
        for j in range(math.floor((min(a[1], b[1]) - SNAP) / size), math.floor((max(a[1], b[1]) + SNAP) / size) + 1):
            yield i, j


def _split(ea, eb, snap):
    """The edges, cut wherever two of them meet: {edge: which shapes have it there an odd number of times}.

    A cut can bend an edge by up to SNAP. Both shapes bend with it, because the sides are tested on these edges."""
    edges = {}
    for es, bit in ((ea, 1), (eb, 2)):
        for e in es:
            e = tuple(sorted(e))
            edges[e] = edges.get(e, 0) ^ bit
    frame = _common(ea, eb)
    for _ in range(12):
        grid, cuts = {}, {}
        for e in edges:
            if not _within(e, frame):       # an edge that cannot reach the other shape stays as it is
                continue
            for c in _cells(*e):
                grid.setdefault(c, []).append(e)
        done = set()
        for es in grid.values():
            for i, e in enumerate(es):
                for f in es[i + 1:]:
                    pair = (e, f) if e < f else (f, e)
                    if pair in done:
                        continue
                    done.add(pair)
                    (a, b), (c, d) = e, f
                    for p, (s, t) in ((a, f), (b, f), (c, e), (d, e)):       # an end that lies on the other edge
                        if p != s and p != t and _on(p, s, t):
                            cuts.setdefault((s, t), set()).add(p)
                    if len({a, b, c, d}) < 4:
                        continue
                    ux, uy, vx, vy = b[0] - a[0], b[1] - a[1], d[0] - c[0], d[1] - c[1]
                    det = ux * vy - uy * vx
                    if abs(det) < 1e-18:
                        continue
                    s = ((c[0] - a[0]) * vy - (c[1] - a[1]) * vx) / det
                    t = ((c[0] - a[0]) * uy - (c[1] - a[1]) * ux) / det
                    if 0 < s < 1 and 0 < t < 1:
                        p = snap((a[0] + s * ux, a[1] + s * uy))
                        if p not in (a, b):
                            cuts.setdefault(e, set()).add(p)
                        if p not in (c, d):
                            cuts.setdefault(f, set()).add(p)
        if not cuts:
            return edges
        for (a, b), ps in cuts.items():
            owner = edges.pop((a, b))
            line = [a] + sorted(ps, key=lambda p: (p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) + [b]
            for e in zip(line, line[1:]):
                if e[0] != e[1]:
                    e = tuple(sorted(e))
                    edges[e] = edges.get(e, 0) ^ owner
    return edges


def _common(ea, eb):
    """The frame that both shapes share, a little wider: only there can they meet."""
    f = [[g(q[i] for e in es for q in e) for g in (min, max) for i in (0, 1)] if es else [0, 0, 0, 0] for es in (ea, eb)]
    return [max(f[0][i], f[1][i]) - 0.01 for i in (0, 1)] + [min(f[0][i], f[1][i]) + 0.01 for i in (2, 3)]


def _within(e, frame):
    (ax, ay), (bx, by) = e
    return max(ax, bx) >= frame[0] and min(ax, bx) <= frame[2] and max(ay, by) >= frame[1] and min(ay, by) <= frame[3]


def _on(p, a, b):
    ux, uy = b[0] - a[0], b[1] - a[1]
    n = ux * ux + uy * uy
    t = ((p[0] - a[0]) * ux + (p[1] - a[1]) * uy) / n
    return 0 < t < 1 and math.hypot(p[0] - a[0] - t * ux, p[1] - a[1] - t * uy) <= SNAP


def _rings(kept):
    """Walk directed edges, land on the left, into closed rings. At a crossing take the sharpest left turn, so rings only touch."""
    out = {}
    for a, b in kept:
        out.setdefault(a, []).append(b)
    rings = []
    while out:
        start = next(iter(out))
        path, seen = [start], {start: 0}
        while True:
            here = path[-1]
            ways = out.get(here)
            if not ways:                    # a dead end: a hair thinner than SNAP. Leave it.
                break
            if len(ways) > 1 and len(path) > 1:
                back = math.atan2(path[-2][1] - here[1], path[-2][0] - here[0])
                ways.sort(key=lambda q: (back - math.atan2(q[1] - here[1], q[0] - here[0])) % (2 * math.pi) or 9)
            nxt = ways.pop(0)
            if not ways:
                del out[here]
            if nxt in seen:
                i = seen[nxt]
                rings.append(path[i:] + [nxt])
                for q in path[i + 1:]:
                    del seen[q]
                path = path[:i + 1]
                if len(path) == 1 and path[0] not in out:
                    break
            else:
                seen[nxt] = len(path)
                path.append(nxt)
    return rings


def _tidy(ring):
    """Rounded and turned round: the globe wants outer rings clockwise and holes the other way."""
    return [[round(p[0], 6), round(p[1], 6)] for p in ring[::-1]]


def overlay(a, b, keep, crumb=CRUMB):
    snap = _snapper()
    pieces = _split(_edges(a, snap), _edges(b, snap), snap)
    ia, ib = (_Index([e for e, owner in pieces.items() if owner & bit]) for bit in (1, 2))
    kept = []
    for (p, q), owner in pieces.items():
        if not owner:
            continue
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        n = math.hypot(q[0] - p[0], q[1] - p[1])
        nx, ny = -(q[1] - p[1]) / n * SIDE, (q[0] - p[0]) / n * SIDE
        left = keep(ia.has(mx + nx, my + ny), ib.has(mx + nx, my + ny))
        right = keep(ia.has(mx - nx, my - ny), ib.has(mx - nx, my - ny))
        if left != right:
            kept.append((p, q) if left else (q, p))
    rings = [r for r in _rings(kept) if len(r) > 3]
    outer = [[_tidy(r)] for r in rings if area(r) >= crumb]
    for h in rings:
        if area(h) <= -crumb:
            x, y = _inner(h)
            holders = [p for p in outer if _Index(list(zip(p[0], p[0][1:]))).has(x, y)]
            if holders:
                min(holders, key=lambda p: -area(p[0])).append(_tidy(h))
    return outer


def _inner(ring):
    """A point just inside a ring."""
    i = _Index(list(zip(ring, ring[1:])))
    for a, b in sorted(zip(ring, ring[1:]), key=lambda e: -math.dist(*e)):
        n = math.dist(a, b)
        for s in (1, -1):
            q = ((a[0] + b[0]) / 2 - s * (b[1] - a[1]) / n * SNAP / 10, (a[1] + b[1]) / 2 + s * (b[0] - a[0]) / n * SNAP / 10)
            if i.has(*q):
                return q
    return ring[0]


def minus(a, b, crumb=CRUMB):
    return overlay(a, b, lambda x, y: x and not y, crumb)


def both(a, b, crumb=CRUMB):
    return overlay(a, b, lambda x, y: x and y, crumb)


def join(a, b, crumb=CRUMB):
    return overlay(a, b, lambda x, y: x or y, crumb)
