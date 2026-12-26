"""One point on every map (point.py)."""
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import cite  # noqa: E402
import point  # noqa: E402


class Point(unittest.TestCase):
    def test_addresses(self):
        self.assertEqual(point.parse('33.312, 44.4'), (33.31, 44.4))
        for bad in ('', '91,0', '0,181', 'a,b', '33.3', '1e3,2'):
            self.assertIsNone(point.parse(bad), bad)
        self.assertEqual(point.route('/at/33.312,44.4')[::2], (301, '/at/33.31,44.40/'))
        self.assertEqual(point.route('/at/', 'p=-13.52%2C+-71.97')[::2], (302, '/at/-13.52,-71.97/'))
        self.assertEqual(point.route('/at/', 'lat=-13.52&lon=-71.97')[::2], (302, '/at/-13.52,-71.97/'))
        self.assertEqual(point.parse('48.58 7.75'), (48.58, 7.75))
        self.assertEqual(point.route('/at/x,y/')[0], 404)
        self.assertEqual(point.route('/at/', 'p=here')[0], 400)
        self.assertIsNone(point.route('/year/1500/'))

    def test_every_snapshot_is_there_once(self):
        self.assertEqual([y for y, *_ in point.look(41.01, 28.96)], sorted(cite.YEARS))

    def test_what_a_reader_sees(self):
        got = {m['year']: m['shows'] for m in json.loads(point.route('/at/28.65,77.22.json')[2])['maps']}
        self.assertEqual(got[1815], ['Company rule in India'])       # the display name, not the source map's
        self.assertEqual(got[1945], ['British Raj'])
        html = point.route('/at/28.65,77.22/')[2]
        self.assertIn('href="/place/maratha-confederacy/"', html)
        self.assertIn('2026-12-25-india-1815', html)

    def test_sea_and_land_without_a_name(self):
        self.assertTrue(all(names == () for _, names, *_ in point.look(-40.0, -120.0)))
        self.assertIn('nothing drawn here', point.page(-40.0, -120.0))
        self.assertIn(('',), [names for _, names, *_ in point.look(0.0, 25.0)])

    def test_a_city_that_the_rough_coast_puts_in_the_water(self):
        got = {y: (names, off) for y, names, _, off in point.look(41.01, 28.96)}
        self.assertEqual(got[1700][0], ('Ottoman Empire',))
        self.assertTrue(any(off for _, off in got.values()))

    def test_distance_to_the_edge(self):
        square = [point._ring([[0, 0], [0, 2], [2, 2], [2, 0], [0, 0]])]
        self.assertAlmostEqual(point._edge_km(square, 1, 0.5), 55.6, 0)


if __name__ == '__main__':
    unittest.main()
