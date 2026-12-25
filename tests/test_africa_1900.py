"""Africa on the 1900 and 1910 maps, and the two Somalilands in 1914 (tools/slides/africa_1900.py)."""
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'slides'))
import africa_1900 as af  # noqa: E402
from latin_america import at, name, polys  # noqa: E402


def load(y):
    with open(os.path.join(ROOT, 'public', 'data', f'world_{y}.geojson'), encoding='utf-8') as fh:
        return json.load(fh)['features']


class Africa(unittest.TestCase):
    def test_each_city_is_where_it_was(self):
        for y in af.YEARS:
            with self.subTest(year=y):
                self.assertEqual(af.problems(y, load(y)), [])

    def test_the_states_of_1880_are_gone(self):
        for y in af.YEARS:
            left = {name(f) for f in load(y)} & {'Sokoto Caliphate', 'Mirambo Unyanyembe Ukimbu', 'Tukular Caliphate'}
            self.assertEqual(left, set())

    def test_the_two_somalilands(self):
        m = load(1914)
        self.assertEqual(at(m, *af.BERBERA), ['British Somaliland'])
        self.assertEqual(at(m, *af.MOGADISHU), ['Italian Somaliland'])
        self.assertEqual(at(m, *af.KISMAYO), ['British East Africa'])

    def test_every_ring_is_closed(self):
        for y in af.YEARS:
            for f in load(y):
                for p in polys(f.get('geometry')):
                    for r in p:
                        self.assertEqual(r[0], r[-1], (y, name(f)))

    def test_running_it_again_changes_nothing(self):
        m = load(1914)
        self.assertEqual(af.somaliland(m), m)
        for y in af.YEARS:
            m = load(y)
            self.assertEqual(af.repair(y, m, load(1914), load(1920)), m)


if __name__ == '__main__':
    unittest.main()
