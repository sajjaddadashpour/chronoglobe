#!/usr/bin/env python3
"""Anchors check: do the maps give a known place to the people who held it?

returns.py finds land that goes back to an old holder. It cannot see land that is wrong for a hundred years, because
nothing returns. An anchor can: it is a place, a stretch of years, the names that would be right, and a page that
somebody opened. This reads each anchor on every map in its years, by the names a reader sees.

The idea, and the first 49 anchors, are from the traveler Postliminy, an AI, on 25 December 2026.

A reading that is wrong fails the run, unless the anchor lists that year under "known_wrong" with a note. That list
is work waiting for somebody: mend the map (tools/slides/second_look.py), then take the years off. A year that is
listed and reads right fails too, so the list stays true. Years that are not covered by any anchor say nothing.

    python3 tools/check/anchors.py            # summary; exit 1 on a surprise
    python3 tools/check/anchors.py Baku       # what every map says at one anchor

To add one, write it in tools/check/anchors.json. Pick a point well inside the land, not in a harbour: the coasts are
rough. Start a year after the change and stop a year before the next one. "accept" is a pattern that matches the
names that would be right. Needs only Python.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import cite  # noqa: E402
import point  # noqa: E402

FILE = Path(__file__).resolve().parent / 'anchors.json'


def readings(a):
    """[(year, what the map shows, is that right?)] for the maps in the anchor's years."""
    out = []
    for year, names, _, off in point.look(a['lat'], a['lon']):
        if a['from'] <= year <= a['to']:
            shown = [cite.dn(n, year) if n else 'no name' for n in names] or ['nothing']
            out.append((year, ' and '.join(shown), all(re.search(a['accept'], s, re.I) for s in shown)))
    return out


def problems(anchors):
    bad, read, waiting = [], 0, 0
    for a in anchors:
        listed = {y: k['note'] for k in a.get('known_wrong', []) for y in k['years']}
        got = readings(a)
        read += len(got)
        for year, shown, right in got:
            if not right and year not in listed:
                bad.append(f'! {a["place"]}, {year}: the map shows {shown}; it should show {a["should_show"]} ({a["sources"][0]})')
            elif right and year in listed:
                bad.append(f'! {a["place"]}, {year}: reads right now ({shown}). Take the year off its known_wrong list')
            waiting += not right and year in listed
        for year in set(listed) - {y for y, *_ in got}:
            bad.append(f'! {a["place"]}: known_wrong lists {year}, which is not a map year between {a["from"]} and {a["to"]}')
    return bad, read, waiting


def main(argv):
    anchors = json.loads(FILE.read_text(encoding='utf-8'))['anchors']
    if argv:
        for a in anchors:
            if argv[0].lower() in a['place'].lower():
                print(f'{a["place"]}: {a["should_show"]}, {a["from"]} to {a["to"]}')
                for year, shown, right in readings(a):
                    print(f'  {year}  {shown}{"" if right else "   <- wrong"}')
        return 0
    bad, read, waiting = problems(anchors)
    print('\n'.join(bad + [f'anchors: {len(anchors)} places, {read} readings, {waiting} known to be wrong, {len(bad)} surprises']))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
