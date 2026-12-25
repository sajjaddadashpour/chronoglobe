"""Latin America is independent on the 1840, 1849 and 1857 maps (tools/slides/latin_america.py)."""
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'slides'))
import around_1910  # noqa: E402
import latin_america as la  # noqa: E402


def load(y):
    with open(os.path.join(ROOT, 'public', 'data', f'world_{y}.geojson'), encoding='utf-8') as fh:
        return json.load(fh)['features']


class LatinAmerica(unittest.TestCase):
    def test_each_capital_is_in_its_own_country(self):
        for y in la.YEARS:
            with self.subTest(year=y):
                self.assertEqual(la.problems(y, load(y)), [])

    def test_running_it_again_changes_nothing(self):
        f = load(1849)
        self.assertEqual(la.lay(1849, f, load(1840), load(1878)), f)

    def test_the_mosquito_coast_stays_out_of_nicaragua(self):
        self.assertEqual(la.at(load(1849), *la.MOSQUITO), ['United Kingdom'])

    def test_marajo_goes_with_the_mainland_beside_it(self):
        for y in (1765, 1783, 1815, 1820, 1857, 1878, 1900, 1910):
            with self.subTest(year=y):
                self.assertEqual(la.at(load(y), *la.MARAJO), la.at(load(y), *la.BESIDE_MARAJO))

    def test_what_changed_between_1898_and_1905(self):
        for y in around_1910.YEARS:
            with self.subTest(year=y):
                self.assertEqual(around_1910.problems(y, load(y)), [])


if __name__ == '__main__':
    unittest.main()
