#!/usr/bin/env python3
"""Border returns check: does land go back to a holder it had already left?

It reads the map snapshots in order and asks, for every point of a one-degree grid, which name covers it.
When a name goes away and later comes back over the same land, that is a return. Some returns are history:
Poland, or a province that changed hands twice. Others are a mistake with one cause. Several maps here were
made by copying another year's map (data/year_bases.json), so an old border can come back with the copy. That
is how Latin America went back to Spanish viceroyalties in 1849 (found by the travelers Lacuna and Tidings), and
Africa to the states of 1880 in 1900 (found by this check).

The check knows no history, so it only asks. Every return known when it was added is in
tools/check/returns-baseline.json, with a note where somebody has looked. A return that is not listed fails the
run. Fix the map, or add the line with a note that says why it is true. Never add a line just to pass.

Names are compared as a reader sees them (data/display_names.json), so a spelling that changes back and forth
shows up too. Points inside two shapes count for both names. A return needs at least --min-cells grid points.
Needs only Python.

    python3 tools/check/returns.py                    # summary; exit 1 on a return not in the baseline
    python3 tools/check/returns.py --report r.md      # also write the full list
    python3 tools/check/returns.py --write-baseline   # rewrite the list, keeping its notes
"""
import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASELINE = Path(__file__).resolve().parent / 'returns-baseline.json'
START = 1492        # earlier maps are centuries apart, so a return says little
MIN_CELLS = 5
W, H = 360, 180     # one-degree cells, read at their middle


def _rows(polygon):
    """For each grid row, the longitudes where the polygon's edges cross it."""
    rows = {}
    for ring in polygon:
        for (x1, y1, *_), (x2, y2, *_) in zip(ring, ring[1:]):
            if y1 == y2:
                continue
            lo, hi = (y1, y2) if y1 < y2 else (y2, y1)
            for r in range(max(0, math.ceil(lo + 89.5)), min(H - 1, math.ceil(hi + 89.5) - 1) + 1):
                rows.setdefault(r, []).append(x1 + (r - 89.5 - y1) * (x2 - x1) / (y2 - y1))
    return rows


def cells(geometry):
    """Grid cells whose middle lies in the shape. Holes stay out."""
    if not geometry:
        return set()
    polys = geometry['coordinates'] if geometry['type'] == 'MultiPolygon' else [geometry['coordinates']]
    out = set()
    for p in polys:
        for r, xs in _rows(p).items():
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                for c in range(math.ceil(a + 179.5), math.ceil(b + 179.5)):
                    if 0 <= c < W:
                        out.add(r * W + c)
    return out


def shown(name, year, display):
    """The name a reader sees in that year (data/display_names.json)."""
    return next((e['name'] for e in display.get(name, []) if e['from'] <= year <= e['to']), name)


def snapshot(path, year=0, display=None):
    """shown name -> its cells"""
    held = {}
    for f in json.loads(path.read_text(encoding='utf-8'))['features']:
        n = (f.get('properties') or {}).get('NAME')
        if n and f.get('geometry'):
            held.setdefault(shown(n, year, display or {}), set()).update(cells(f['geometry']))
    return held


def load(root=ROOT, start=START):
    data = root / 'public' / 'data'
    index = json.loads((data / 'index.json').read_text(encoding='utf-8'))
    names = root / 'data' / 'display_names.json'
    display = {k: v for k, v in json.loads(names.read_text(encoding='utf-8')).items() if k[0] != '_'} if names.exists() else {}
    maps = [(e['year'], snapshot(data / e['file'], e['year'], display)) for e in index if e['year'] >= start]
    if len(maps) < 3 or not all(m for _, m in maps):
        raise SystemExit('returns: fewer than three maps, or a map with no named shape')
    return maps


def returns(maps, min_cells=MIN_CELLS):
    """[(name, last year held, year it is back, who held it between, cells)], largest first."""
    last, found = {}, {}            # (name, cell) -> last year held
    by_cell = []                    # year -> cell -> names, for who held it in between
    for i, (year, held) in enumerate(maps):
        here = {}
        for n, cs in held.items():
            for c in cs:
                here.setdefault(c, []).append(n)
                was = last.get((n, c))
                if was is not None and was < i - 1:
                    key = (n, maps[was][0], year)
                    rec = found.setdefault(key, [0, Counter()])
                    rec[0] += 1
                    rec[1].update(by_cell[i - 1].get(c, ['no named shape']))
                last[n, c] = i
        by_cell.append(here)
    out = [(n, a, b, [x for x, _ in c.most_common(3)], k) for (n, a, b), (k, c) in found.items() if k >= min_cells]
    return sorted(out, key=lambda r: (-r[4], r[0], r[2]))


def key(r):
    return f'{r[0]}|{r[1]}|{r[2]}'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--report')
    ap.add_argument('--min-cells', type=int, default=MIN_CELLS)
    ap.add_argument('--write-baseline', action='store_true')
    a = ap.parse_args(argv)
    known = json.loads(BASELINE.read_text(encoding='utf-8'))['returns'] if BASELINE.exists() else {}
    found = returns(load(), a.min_cells)
    if a.write_baseline:
        out = {'_doc': 'Returns known to tools/check/returns.py: "name|last year held|year it is back": note. An empty note '
                       'means nobody has looked yet.', 'returns': {key(r): known.get(key(r), '') for r in found}}
        BASELINE.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        known = out['returns']
    new = [r for r in found if key(r) not in known]
    gone = sorted(set(known) - {key(r) for r in found})
    if a.report:
        rows = [f'| {n} | {y} | {z} | {", ".join(who)} | {k} | {"**new**" if key((n, y, z)) not in known else known[key((n, y, z))] or "not looked at"} |'
                for n, y, z, who, k in found]
        Path(a.report).write_text('# Land that goes back to an earlier name\n\n| Name | Last held | Back in | Held between by | Cells | Note |\n'
                                  '|---|---|---|---|---|---|\n' + '\n'.join(rows) + '\n', encoding='utf-8')
    for n, y, z, who, k in new:
        print(f'! new return: {n} holds land in {z} that it left after {y} ({k} cells; in between: {", ".join(who)})')
    for g in gone:
        print(f'  fixed? {g} is in the baseline but no longer returns; remove its line')
    print(f'returns: {len(found)} known or new, {len(new)} new, {sum(not v for v in known.values())} not looked at yet')
    return 1 if new else 0


if __name__ == '__main__':
    sys.exit(main())
