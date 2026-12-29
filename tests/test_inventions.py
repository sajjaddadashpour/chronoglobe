"""Places of an invention (public/data/inventions.json): each has its own year and a source for it."""
import json
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(*p):
    with open(os.path.join(ROOT, *p), encoding='utf-8') as fh:
        return json.load(fh)


class Inventions(unittest.TestCase):
    def setUp(self):
        self.items = read('public', 'data', 'inventions.json')['items']

    def test_both_copies_are_the_same(self):
        self.assertEqual(self.items, read('data', 'inventions.json')['items'])

    def test_every_other_place_has_a_year_with_a_source_or_no_year(self):
        for v in self.items:
            origins = v.get('origins')
            if origins is None:
                continue
            self.assertGreater(len(origins), 1, v['title'])
            self.assertEqual([bool(o.get('primary')) for o in origins], [True] + [False] * (len(origins) - 1), v['title'])
            for o in origins[1:]:
                if 'year' in o:
                    self.assertIsInstance(o['year'], int, o['place'])
                    self.assertTrue(o.get('source', '').startswith('https://'), o['place'])

    def test_what_was_neither_independent_nor_at_the_same_time_is_told_in_words(self):
        by = {v['title']: v for v in self.items}
        self.assertNotIn('origins', by['Telescope'])
        self.assertIn('Galileo', by['Telescope']['summary'])
        self.assertNotIn('origins', by['Steam engine (Watt)'])
        self.assertIn('Newcomen', by['Steam engine (Watt)']['summary'])


if __name__ == '__main__':
    unittest.main()
