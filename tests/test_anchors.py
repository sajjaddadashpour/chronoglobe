"""Known places on every map (tools/check/anchors.py)."""
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'check'))
import anchors  # noqa: E402

DELHI = {'place': 'Delhi', 'lat': 28.65, 'lon': 77.22, 'from': 1804, 'to': 1857, 'accept': 'company', 'should_show': 'Company rule', 'sources': ['x']}


class Anchors(unittest.TestCase):
    def test_the_list_holds(self):
        with open(anchors.FILE, encoding='utf-8') as fh:
            found = json.load(fh)['anchors']
        self.assertEqual(anchors.problems(found)[0], [])
        for a in found:
            self.assertTrue(a['sources'] and all(s.startswith('https://') for s in a['sources']), a['place'])
            self.assertLessEqual(a['from'], a['to'], a['place'])

    def test_a_wrong_holder_fails_until_it_is_listed(self):
        wrong = {**DELHI, 'accept': 'maratha'}
        self.assertEqual(len(anchors.problems([wrong])[0]), 6)
        listed = {**wrong, 'known_wrong': [{'years': [1810, 1815, 1820, 1840, 1849, 1857], 'note': 'x'}]}
        self.assertEqual(anchors.problems([listed])[0], [])

    def test_a_listed_year_that_reads_right_fails(self):
        self.assertIn('Take the year off', anchors.problems([{**DELHI, 'known_wrong': [{'years': [1810], 'note': 'x'}]}])[0][0])

    def test_a_listed_year_without_a_map_fails(self):
        self.assertEqual(len(anchors.problems([{**DELHI, 'known_wrong': [{'years': [1811], 'note': 'x'}]}])[0]), 1)


if __name__ == '__main__':
    unittest.main()
