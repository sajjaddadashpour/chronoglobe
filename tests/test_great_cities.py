"""The great cities (tools/check/great_cities.py) still read as they did when they were judged, and none is known wrong."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools' / 'check'))
import great_cities  # noqa: E402


class GreatCities(unittest.TestCase):
    cities = json.loads(great_cities.FILE.read_text(encoding='utf-8'))['cities']

    def test_each_verdict_is_about_the_map_as_it_is(self):
        self.assertEqual([], great_cities.problems(self.cities))

    def test_no_city_stands_under_a_name_known_to_be_wrong(self):
        wrong = [(n, y) for n, c in self.cities.items() for y, row in c['maps'].items() if row[2] == 'wrong']
        self.assertEqual([], wrong)


if __name__ == '__main__':
    unittest.main()
