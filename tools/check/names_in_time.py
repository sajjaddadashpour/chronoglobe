#!/usr/bin/env python3
"""Names in time check: does a map carry a name centuries before it existed, or long after?

It compares the maps with the site's own dated records. For every name on every map it asks whether a record that
the name leads to (data/polities.json) was alive in that year. A name that lies --least years or more outside every
such record is listed. The idea and the first version are the traveler Plumbline's, an AI, 29 December 2026: it found
Denmark-Norway in 1000 and a Merina Kingdom five centuries early.

A listed name is a question, not an error. The record can be the wrong half: Poland has one for the Piast kings and
none for the rest, so Poland in 1994 looks 969 years late. Every name known when the check was added stands in
tools/check/names-in-time.json with a short reason, grouped by name and span of map years. A name in a year that no
reason covers fails the run. Then fix the map (tools/slides/second_look.py) or the record, or add the reason once
you have looked. Never add a line just to pass: "open" is an honest reason too.

Two things it does not compare. Records of today's countries (ids that start with "c-") say when a state began, not
when a land got its name. And more than a thousand names lead to no record at all. For some of those the same file
has "dates": the years that a source gives, with the source. A culture that was once drawn an age too early
is caught there if it comes back. Add to it when you look one up.

Needs only Python.

    python3 tools/check/names_in_time.py                    # summary; exit 1 on a name out of time with no reason
    python3 tools/check/names_in_time.py --report r.md      # also write the full list
    python3 tools/check/names_in_time.py --least 100        # only gaps of a century or more
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASELINE = Path(__file__).resolve().parent / 'names-in-time.json'
LEAST = 25
STILL = 9999        # the end of a record that has none
EVER = -200000      # the start, where a source names none


def say(year):
    return 'an unknown year' if year == EVER else 'today' if year == STILL else f'{-year} BC' if year < 0 else str(year)


def shown(name, year, display):
    """The name a reader sees in that year (public/data/display_names.json)."""
    return next((e['name'] for e in display.get(name, []) if e['from'] <= year <= e['to']), name)


def records(registry, dates):
    """name -> [(first year, last year, whose)]. The dates of the baseline count only for names without a record."""
    polities = {p['id']: p for p in registry['polities']}
    out = {n: [(EVER if d['from'] is None else d['from'], STILL if d['to'] is None else d['to'], d['source'])] for n, d in dates.items()}
    for name, ids in registry['snapshots'].items():
        if isinstance(ids, str):
            ids = registry['lineages'][ids.split(':', 1)[1]] if ids.startswith('lineage:') else [ids]
        spans = [(p['start'], STILL if p.get('end') is None else p['end'], p['label'])
                 for p in (polities[i] for i in ids if i in polities and not i.startswith('c-')) if p.get('start') is not None]
        if spans:
            out[name] = spans
    return out


def load(root=ROOT):
    """The maps as [(year, names on it)], the registry and the display names. A missing or empty input stops the run."""
    data = root / 'public' / 'data'

    def read(path):
        return json.loads(path.read_text(encoding='utf-8'))
    maps = [(e['year'], {(f.get('properties') or {}).get('NAME') for f in read(data / e['file'])['features']} - {None, ''})
            for e in read(data / 'index.json')]
    registry = read(root / 'data' / 'polities.json')
    if not maps or not all(names for _, names in maps) or not registry.get('snapshots'):
        raise SystemExit('names_in_time: no maps, a map with no names, or a registry that no name leads to')
    return maps, registry, read(data / 'display_names.json')


def out_of_time(maps, spans, least=LEAST):
    """[(name, year, gap, 'early' or 'late', nearest record)], in the order of names and years."""
    found = []
    for year, names in maps:
        for n in names:
            if n in spans:
                gap, near = min((max(a - year, year - b, 0), (a, b, whose)) for a, b, whose in spans[n])
                if gap >= least:
                    found.append((n, year, gap, 'early' if year < near[0] else 'late', near))
    return sorted(found)


def reason(known, name, year):
    """What the baseline says about that name in that year, or None."""
    return next((r['why'] for r in known.get(name, []) if r['from'] <= year <= r['to']), None)


def unused(found, known, years):
    """Reasons whose years no longer hold a name out of time."""
    seen = {(n, y) for n, y, *_ in found}
    return [(n, r) for n, rs in sorted(known.items()) for r in rs
            if not any((n, y) in seen for y in years if r['from'] <= y <= r['to'])]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--report')
    ap.add_argument('--least', type=int, default=LEAST)
    a = ap.parse_args(argv)
    base = json.loads(BASELINE.read_text(encoding='utf-8')) if BASELINE.exists() else {}
    known, dates = base.get('names', {}), base.get('dates', {})
    maps, registry, display = load()
    spans = records(registry, dates)
    found = out_of_time(maps, spans, a.least)
    new = [r for r in found if reason(known, r[0], r[1]) is None]
    asked = sum(n in spans for _, names in maps for n in names)
    silent = len({n for _, names in maps for n in names if n not in spans})
    if a.report:
        rows = [f'| {n}{"" if shown(n, y, display) == n else " (shown as " + shown(n, y, display) + ")"} | {say(y)} | {gap} too {side} | '
                f'{whose}, {say(s)} to {say(e)} | {reason(known, n, y) or "**new**"} |' for n, y, gap, side, (s, e, whose) in found]
        Path(a.report).write_text('# Names out of their time\n\n| Name | Map | Years | Nearest record | Reason |\n|---|---|---|---|---|\n'
                                  + '\n'.join(rows) + '\n', encoding='utf-8')
    for n, y, gap, side, (s, e, whose) in new:
        print(f'! out of time: {n} on the map of {say(y)}, {gap} years too {side} ({whose}: {say(s)} to {say(e)})')
    if a.least == LEAST:
        for n, r in unused(found, known, [y for y, _ in maps]):
            print(f'  fixed? {n}, {say(r["from"])} to {say(r["to"])}, has a reason but is no longer out of time; remove its line')
    still = sum((reason(known, r[0], r[1]) or '').startswith('open') for r in found)
    print(f'names in time: {asked} readings, {len(found)} outside every record, {len(new)} without a reason, {still} open; '
          f'{silent} names have no dates to compare')
    return 1 if new else 0


if __name__ == '__main__':
    sys.exit(main())
