#!/usr/bin/env python3
"""Random places: how often is a map right where nobody chose to look?

Nearly every place in anchors.json was picked because it looked wrong, so that list says nothing about how good the
maps are. This draws places by chance instead: any point on the globe, any map in the range, kept when the map draws
land there. A sea of ice says little, so places south of 60 degrees south are left out.

    python3 tools/check/random_places.py draw 48 SEED     # place, year; no names, so the reader can't be led
    python3 tools/check/random_places.py read             # the drawn places in random_places.json against the maps

Whoever looks a place up gets the draw without the names on the map, writes down who held the land and one source,
and only then compares. `verdict` is one of:

    right     the map names who held the land, or leaves it nameless where nobody is recorded
    nameless  the map gives no name, though the people there are known
    close     the name is defensible, but the year, the border or the wording is off
    wrong     a source gives the land to somebody else
    open      no source found that settles it

Needs only Python.
"""
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import cite  # noqa: E402
import point  # noqa: E402

FILE = Path(__file__).resolve().parent / 'random_places.json'
VERDICTS = ('right', 'close', 'nameless', 'wrong', 'open')
FIRST, LAST = -500, 1960


def shown(lat, lon, year):
    """The names the map of that year shows there, or None for sea."""
    for y, names, _, off in point.look(lat, lon):
        if y == year:
            return None if not names or off else ' and '.join(cite.dn(n, y) if n else 'no name' for n in names)
    return None


def draw(n, seed):
    rnd, out = random.Random(seed), []
    years = [y for y in cite.YEARS if FIRST <= y <= LAST]
    while len(out) < n:
        lat = math.degrees(math.asin(rnd.uniform(math.sin(math.radians(-60)), 1)))
        lat, lon, year = round(lat, 2), round(rnd.uniform(-180, 180), 2), rnd.choice(years)
        if shown(lat, lon, year):
            out.append((lat, lon, year))
    return out


def problems(entries):
    bad = []
    for e in entries:
        at = f'{e["lat"]}, {e["lon"]} in {e["year"]}'
        now = shown(e['lat'], e['lon'], e['year'])
        if e['verdict'] not in VERDICTS:
            bad.append(f'! {at}: verdict {e["verdict"]} is not one of {", ".join(VERDICTS)}')
        if e['verdict'] != 'open' and not e['sources']:
            bad.append(f'! {at}: no source')
        if now != e['map_shows']:
            bad.append(f'! {at}: the map shows {now} now, and the entry was judged on {e["map_shows"]}. Judge it again')
    return bad


def main(argv):
    if argv[:1] == ['draw']:
        for lat, lon, year in draw(int(argv[1]), argv[2]):
            print(f'{lat}\t{lon}\t{year}')
        return 0
    entries = json.loads(FILE.read_text(encoding='utf-8'))['places']
    bad = problems(entries)
    for when in ('first', 'now'):
        c = Counter(e.get('first_verdict', e['verdict']) if when == 'first' else e['verdict'] for e in entries)
        print(f'random places, {"when drawn" if when == "first" else "now"}: ' + ', '.join(f'{c[v]} {v}' for v in VERDICTS))
    print('\n'.join(bad + [f'{len(bad)} to judge again']))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
