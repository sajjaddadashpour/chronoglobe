"""The maps mended with a second source (tools/slides/second_look.py), and the plain-Python cutter it uses (clip.py)."""
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'slides'))
import second_look as sl  # noqa: E402
from clip import area, both, join, minus, size  # noqa: E402


def load(y):
    with open(os.path.join(ROOT, 'public', 'data', f'world_{"bc%d" % -y if y < 0 else y}.geojson'), encoding='utf-8') as fh:
        return json.load(fh)['features']


def square(x, y, s):
    return [[[x, y], [x, y + s], [x + s, y + s], [x + s, y], [x, y]]]


class Clip(unittest.TestCase):
    def test_two_squares(self):
        a, b = [square(0, 0, 4)], [square(2, 2, 4)]
        self.assertEqual([round(size(f(a, b)), 6) for f in (minus, both, join)], [12, 4, 28])

    def test_a_hole_and_which_way_round(self):
        ring, hole = minus([square(0, 0, 4)], [square(1, 1, 2)])[0]
        self.assertLess(area(ring), 0)          # clockwise, as the globe wants it
        self.assertGreater(area(hole), 0)

    def test_neighbours_that_share_a_border_leave_no_sliver(self):
        a, b = [square(0, 0, 4)], [[[[4, 0], [4.00004, 2], [4, 4], [8, 4], [8, 0], [4, 0]]]]
        self.assertEqual(both(a, b, 0), [])
        self.assertEqual(len(join(a, b)), 1)

    def test_nothing_is_lost_on_a_real_border(self):
        shape = lambda y, n: [p for f in load(y) if sl.name(f) == n for p in sl.polys(f['geometry'])]
        a, b = shape(1820, 'Company rule in India'), shape(1815, 'British East India Company')
        self.assertAlmostEqual(size(minus(a, b, 0)) + size(both(a, b, 0)), size(a), 3)


class Hair(unittest.TestCase):
    """A ring that goes out and back along its own line. The Khoisan of AD 800 had one, and lost all their land in a cut."""
    def test_the_land_stays_when_a_ring_has_a_hair(self):
        square = [[[[0, 0], [0, 4], [2, 4], [2, 7], [2, 4.5], [4, 4.5], [4, 0], [0, 0]]]]
        self.assertAlmostEqual(size(minus(square, [[[[9, 9], [9, 10], [10, 10], [9, 9]]]])), size(square), places=2)
        self.assertAlmostEqual(size(minus(square, [[[[-1, -1], [-1, 2], [5, 2], [5, -1], [-1, -1]]]])), size(square) - 8, places=2)


class SecondLook(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.maps = {}

    def get(self, y):
        if y not in self.maps:
            self.maps[y] = load(y)
        return self.maps[y]

    def test_each_city_has_its_name(self):
        for y in sorted({y for c in sl.CITIES.values() for y in c[2]}):
            with self.subTest(year=y):
                self.assertEqual(sl.problems(y, self.get(y)), [])

    def test_running_it_again_changes_nothing(self):
        log = []
        sl.mend({y: self.get(y) for y in sl.YEARS}, self.get, log)
        self.assertEqual(log, [])


class BareLand(unittest.TestCase):
    """A name laid on land that has no shape or no name, and a shape that loses its name but not its land."""
    SEA = {'type': 'Feature', 'properties': {'NAME': 'Old'}, 'geometry': {'type': 'MultiPolygon', 'coordinates': [square(0, 0, 4)]}}

    def test_bare_land_gets_a_name_and_the_neighbour_keeps_its_own(self):
        out = sl.step(1900, [self.SEA], 'New', 'New', [square(2, 0, 4)], (sl.BARE,))
        self.assertEqual({sl.name(f): round(size(sl.polys(f['geometry'])), 6) for f in out}, {'Old': 16, 'New': 8})
        self.assertIs(sl.step(1900, out, 'New', 'New', [square(2, 0, 4)], (sl.BARE,)), out)     # nothing left to do

    def test_a_name_goes_and_the_land_stays(self):
        out = sl.step(1900, [self.SEA], None, None, sl.ALL, ('Old',))
        self.assertEqual([(sl.name(f), size(sl.polys(f['geometry']))) for f in out], [(None, 16)])


if __name__ == '__main__':
    unittest.main()
