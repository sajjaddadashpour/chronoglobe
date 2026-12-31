#!/usr/bin/env python3
"""Great cities: who does each map say held them, from 500 BC to 1960?

Anyone who opens the map looks for a place they know, so a mistake at Baghdad or Xi'an is seen by more people than one in
a desert. Readers (AIs) first wrote down who held 96 cities, without seeing the maps, and only then compared: 52 of them on
the 24 maps to 1500, and 57 on 21 maps from 1530 to 1960. This keeps each of those 2,445 readings where it was judged: a
map that changes at one of the cities has to be judged there again.

    python3 tools/check/great_cities.py             # counts; exit 1 when a reading changed
    python3 tools/check/great_cities.py Palermo     # one city: held by, map, verdict

The verdicts are those of random_places.py: right, close, nameless, wrong, open. In great_cities.json a city's "maps"
hold, for each year, [who held it, or null when the reader was not sure; what the map shows; the verdict]. "first" is
what the map showed when it was read, with the verdict then, for the readings that have changed since. Cities on a
drawn coast are read at the nearest land. Needs only Python.
"""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import cite  # noqa: E402
import point  # noqa: E402

FILE = Path(__file__).resolve().parent / 'great_cities.json'
VERDICTS = ('right', 'close', 'nameless', 'wrong', 'open')


def shown(city):
    return {str(y): ' and '.join(cite.dn(n, y) if n else 'no name' for n in names)
            for y, names, _, _ in point.look(city['lat'], city['lon']) if str(y) in city['maps']}


def problems(cities):
    bad = []
    for name, c in cities.items():
        now = shown(c)
        for y, (_, says, verdict) in c['maps'].items():
            if verdict not in VERDICTS:
                bad.append(f'! {name}, {y}: verdict {verdict} is not one of {", ".join(VERDICTS)}')
            if now.get(y) != says:
                bad.append(f'! {name}, {y}: the map shows {now.get(y)} now, and it was judged on {says}. Judge it again')
    return bad


def main(argv):
    cities = json.loads(FILE.read_text(encoding='utf-8'))['cities']
    if argv:
        for y, row in cities[argv[0]]['maps'].items():
            print(y, *(r or 'not sure' for r in row), sep='\t')
        return 0
    for when in ('at first', 'now'):
        c = Counter(city['first'][y][1] if when == 'at first' and y in city['first'] else row[2]
                    for city in cities.values() for y, row in city['maps'].items())
        print(f'great cities, {when}: ' + ', '.join(f'{c[v]} {v}' for v in VERDICTS))
    bad = problems(cities)
    print('\n'.join(bad + [f'{len(bad)} to judge again']))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
