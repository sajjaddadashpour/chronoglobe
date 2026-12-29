"""Land that had fallen off the maps (tools/slides/lost_land.py)."""
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'slides'))
import lost_land as ll  # noqa: E402


def load(y):
    with open(os.path.join(ROOT, 'public', 'data', f'world_{y}.geojson'), encoding='utf-8') as fh:
        return json.load(fh)['features']


class LostLand(unittest.TestCase):
    def test_each_place_is_on_its_maps_again(self):
        for y in ll.YEARS:
            with self.subTest(year=y):
                self.assertEqual(ll.problems(y, load(y)), [])

    def test_running_it_again_changes_nothing(self):
        for y in ll.YEARS:
            with self.subTest(year=y):
                m = load(y)
                self.assertEqual(ll.repair(y, m, load), m)

    def test_a_name_goes_to_the_right_piece_only(self):
        a, b = ([[[x, 60], [x, 70], [x + 10, 70], [x + 10, 60], [x, 60]]] for x in (-25, 20))
        f = {'type': 'Feature', 'properties': {}, 'geometry': {'type': 'MultiPolygon', 'coordinates': [a, b]}}
        got = ll.named(f, 1600, ll.ICELAND, 'Denmark-Norway', 'x')
        self.assertEqual([(g['properties'].get('NAME'), g['geometry']['coordinates']) for g in got], [('Denmark-Norway', [a]), (None, [b])])


if __name__ == '__main__':
    unittest.main()
