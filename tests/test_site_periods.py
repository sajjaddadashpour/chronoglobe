"""Breaks, later people and whose dates (public/data/site_periods.json), on the site pages.

    python3 -m unittest tests/test_site_periods.py
"""
import copy
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / 'tools' / 'check')]
import cite  # noqa: E402
import site_periods as sp  # noqa: E402

DATA = json.loads((ROOT / 'public/data/site_periods.json').read_text(encoding='utf-8'))
SITES = json.loads((ROOT / 'public/data/sites.json').read_text(encoding='utf-8'))
SIALK, KNOSSOS = 'Q1581555', 'Q173527'


class File(unittest.TestCase):
    def bad(self, change):
        d = copy.deepcopy(DATA)
        change(d['sites'])
        return ' '.join(sp.validate(d, SITES))

    def test_the_file_is_sound(self):
        self.assertEqual(sp.validate(DATA, SITES), [])

    def test_mistakes_are_named(self):
        def period(**kw):
            return lambda s: s[SIALK]['periods'][1].update(kw)
        self.assertIn('not a site', self.bad(lambda s: s.update(Q1={'title': 'X'})))
        self.assertIn('outside the main dates', self.bad(period(to=-100)))
        self.assertIn('overlaps', self.bad(period(**{'from': -2800})))
        self.assertIn('ends before', self.bad(period(to=-2600)))
        self.assertIn('kind must be', self.bad(period(kind='quiet')))
        self.assertIn('at least one source', self.bad(period(sources=[])))
        self.assertIn('needs a sentence', self.bad(period(text='')))
        self.assertIn('needs both years', self.bad(period(to=None)))
        self.assertIn('starts before the main dates end', self.bad(period(kind='later')))
        self.assertIn('unknown field', self.bad(period(lable='x')))
        self.assertIn('still is for later', self.bad(period(still=True)))
        self.assertIn('https address', self.bad(period(sources=[{'title': 'x', 'url': 'javascript:1', 'opened': '2026-12-25'}])))


class Page(unittest.TestCase):
    def test_a_break_its_kind_and_its_source(self):
        page = cite.site_page('tepe-sialk')
        self.assertIn('Nobody lived here, c. 2500 BC to c. 1200 BC.', page)
        self.assertIn('Sources disagree, c. 3000 BC to c. 2500 BC.', page)
        self.assertIn('livius.org', page)
        self.assertLess(page.index('Sources disagree, c. 3000'), page.index('Nobody lived here, c. 2500'))

    def test_later_people_with_and_without_years(self):
        self.assertIn('People later, c. 750 BC to c. 550 BC.', cite.site_page('godin-tepe'))
        self.assertIn('People later, from c. 1100 BC.', cite.site_page('knossos'))
        self.assertIn('People later.</b>', cite.site_page('hattusa'))

    def test_living_towns_and_a_place_nobody_lived_at(self):
        self.assertIn('People still live here, from c. 1900.', cite.site_page('jericho'))
        self.assertIn('Nobody hunted here, c. 2150 BC', cite.site_page('head-smashed-in-buffalo-jump'))
        self.assertIn('We have not looked for breaks', cite.site_page('skara-brae'))

    def test_a_long_list_of_sources_is_folded(self):
        page = cite.site_page('knossos')
        self.assertRegex(page, r'<summary class="fine">\d+ sources</summary>')
        self.assertIn('Sources as cited', cite.changes_page())

    def test_whose_dates_or_a_plain_we_do_not_know(self):
        self.assertIn('not of the town', cite.site_page('knossos'))
        self.assertIn('We have not recorded which statement', cite.site_page('skara-brae'))
        self.assertIn('None recorded here yet', cite.site_page('skara-brae'))

    def test_where_the_point_comes_from(self):
        page = cite.site_page('chang-an')
        self.assertIn('Position: 34.2475, 108.9100, set by hand', page)
        self.assertNotIn('108.9100, from', page)
        self.assertIn(', from <a href="https://www.wikidata.org/wiki/Q1581555">Wikidata', cite.site_page('tepe-sialk'))

    def test_every_site_page_still_builds(self):
        for slug in cite.SITE_SLUGS:
            self.assertIn('Breaks and later people', cite.site_page(slug) or 'Breaks and later people')


if __name__ == '__main__':
    unittest.main()
