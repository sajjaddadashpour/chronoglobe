#!/usr/bin/env python3
"""Checks for the atlas bridge. Run from the repo root after a build:

    python3 tools/atlas/test_bridge.py
"""
from __future__ import annotations

import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tools', 'atlas'))

import build  # noqa: E402
import atlas_db  # noqa: E402

ISLAMIC = (
    "Start: 1 Apr 1979 (proclaimed after the 30-31 March referendum) "
    "[attested; bounds 1979 CE]. End: present [attested; bounds ongoing]. "
    "Ongoing. latest is 2026, the year of this data pass, not an end date."
)
MOJTABA = (
    "Reign as given: 8 Mar 2026 - present. Start 2026 CE; end ongoing. "
    "Ongoing. latest is 2026, the year of this data pass, not an end date."
)
ALI = "Reign as given: 4 Jun 1989 - 28 Feb 2026 (killed). Start 1989 CE; end 2026 CE."
COUNCIL = "Reign as given: Feb/Mar 2026 - 8 Mar 2026. Start 2026 CE; end 2026 CE."
TEHRAN = (
    "Role: capital. Dates as given: 1979–present. Start 1979 CE; end ongoing. "
    "Ongoing. latest is 2026, the year of this data pass, not an end date."
)
AH = "Start: 749/750 CE (132 AH) [scholarly-consensus; bounds 749 CE to 750 CE]. End: 1258 CE [attested]."


class PresentRule(unittest.TestCase):
    def test_notes_flag_ongoing_and_real_2026_ends_stay(self):
        ongoing = {'note': ISLAMIC, 'earliest': 1979, 'latest': 2026}
        self.assertTrue(build.is_ongoing(ongoing))
        self.assertIn('present', build.display_for(ongoing, True))
        self.assertNotIn('2026', build.display_for(ongoing, True))

        moj = {'note': MOJTABA, 'earliest': 2026, 'latest': 2026}
        self.assertTrue(build.is_ongoing(moj))
        self.assertTrue(build.display_for(moj, True).rstrip().endswith('present'))

        ali = {'note': ALI, 'earliest': 1989, 'latest': 2026}
        self.assertFalse(build.is_ongoing(ali))
        self.assertIn('2026', build.display_for(ali, False))
        self.assertNotIn('present', build.display_for(ali, False))

        council = {'note': COUNCIL, 'earliest': 2026, 'latest': 2026}
        self.assertFalse(build.is_ongoing(council))
        self.assertIn('2026', build.display_for(council, False))

        capital = {'note': TEHRAN, 'earliest': 1979, 'latest': 2026}
        self.assertTrue(build.is_ongoing(capital))
        self.assertIn('present', build.display_for(capital, True))

    def test_ah_and_uncertain_dates_stay_as_written(self):
        doc = {'note': AH, 'earliest': 749, 'latest': 1258}
        text = build.display_for(doc, False)
        self.assertIn('132 AH', text)
        self.assertIn('749/750', text)

    def test_schema_flag_wins(self):
        self.assertTrue(build.is_ongoing({'ongoing': True, 'note': '', 'latest': 2026}))


class Crosswalk(unittest.TestCase):
    def test_id_map_and_old_site_ids(self):
        id_map = build.parse_id_map(
            '| `polity/safavid` | `safavid` |\n'
            '| `polity/achaemenid` | `achaemenid` |\n'
            '| `polity/elam#governance/1` | `elam-governance-01` |\n'
            '| `ruler/elam/003` | dropped: ruler Siruk-tuh |\n'
            '| `ruler/safavid/001` | `safavid-ismail-i` |\n'
        )
        self.assertEqual(id_map, {'polity/safavid': 'safavid', 'polity/achaemenid': 'achaemenid'})
        rows = build.parse_polities_table(
            '| id | English name | Persian | Wikidata | old chronoglobe id | predecessors | successors |\n'
            '|---|---|---|---|---|---|---|\n'
            '| `safavid` | Safavid Iran | ایران صفوی | Q18234383 | safavid-iran | `aq-qoyunlu` | `hotaki` |\n'
            '| `argead` | Argead |  |  | alexander |  |  |\n'
            '| `elam` | Elam | ایلام | Q1 |  |  |  |\n'
        )
        self.assertEqual(rows, [('safavid', 'safavid-iran'), ('argead', 'alexander'), ('elam', '')])


class BuiltIndex(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        atlas_db.reload()
        path = os.path.join(ROOT, 'public', 'atlas', 'p', 'islamic-republic.json')
        if not os.path.isfile(path):
            raise unittest.SkipTest('public/atlas is not built')
        cls.islamic = json.load(open(path, encoding='utf-8'))
        cls.achaemenid = json.load(open(os.path.join(ROOT, 'public', 'atlas', 'p', 'achaemenid.json'), encoding='utf-8'))
        cls.abbasid = json.load(open(os.path.join(ROOT, 'public', 'atlas', 'p', 'abbasid.json'), encoding='utf-8'))
        korea = ('goguryeo', 'joseon', 'south-korea', 'balhae', 'unified-silla')
        for pid in korea:
            path = os.path.join(ROOT, 'public', 'atlas', 'p', f'{pid}.json')
            if not os.path.isfile(path):
                raise unittest.SkipTest(f'public/atlas is missing {pid}')
            setattr(cls, pid.replace('-', '_'), json.load(open(path, encoding='utf-8')))

    def test_ongoing_records_display_present_and_deaths_keep_2026(self):
        polity = self.islamic['polity']
        self.assertTrue(polity['ongoing'])
        self.assertEqual(polity['end_display'], 'present')
        self.assertIn('present', polity['display'])
        by_id = {r['id']: r for r in self.islamic['rulers']}
        self.assertEqual(by_id['islamic-republic-mojtaba-khamenei']['end_display'], 'present')
        self.assertTrue(by_id['islamic-republic-mojtaba-khamenei']['display'].endswith('present'))
        self.assertEqual(by_id['islamic-republic-ali-khamenei']['end_display'], '2026')
        self.assertFalse(by_id['islamic-republic-ali-khamenei']['ongoing'])
        self.assertIn('2026', by_id['islamic-republic-ali-khamenei']['display'])
        self.assertFalse(by_id['islamic-republic-leadership-council']['ongoing'])
        tehran = next(c for c in self.islamic['capitals'] if c['id'] == 'islamic-republic-capital-tehran')
        self.assertEqual(tehran['end_display'], 'present')
        gov = {g['id']: g for g in self.islamic['governance']}
        self.assertEqual(gov['islamic-republic-governance-03']['end_display'], 'present')
        self.assertEqual(gov['islamic-republic-governance-04']['end_display'], '2026')
        self.assertFalse(gov['islamic-republic-governance-04']['ongoing'])

    def test_sources_are_clickable_and_confidence_is_kept(self):
        ruler = next(r for r in self.achaemenid['rulers'] if r['id'] == 'achaemenid-cyrus-ii-the-great')
        self.assertEqual(ruler['confidence'], 'scholarly-consensus')
        self.assertTrue(ruler['sources'])
        for sid in ruler['sources']:
            self.assertTrue(self.achaemenid['sources'][sid]['url'].startswith('http'))
        self.assertIn('559', ruler['display'])

    def test_ah_survives_in_the_chunk(self):
        self.assertIn('132 AH', self.abbasid['polity']['display'])

    def test_map_names_open_the_atlas_polity(self):
        self.assertEqual(atlas_db.resolve('Achaemenid Empire', -500), 'achaemenid')
        self.assertEqual(atlas_db.resolve('Sasanian Empire', 400), 'sasanian')
        self.assertEqual(atlas_db.resolve('Safavid Empire', 1600), 'safavid')
        self.assertEqual(atlas_db.resolve('Persia', 1900), 'qajar')
        self.assertEqual(atlas_db.resolve('Persia', 2026), 'islamic-republic')
        self.assertEqual(atlas_db.resolve('Ghaznavid Emirate', 1000), 'ghaznavid')
        self.assertEqual(atlas_db.resolve('polity/safavid', 1600), 'safavid')
        self.assertEqual(atlas_db.resolve('safavid-iran', 1600), 'safavid')
        self.assertIsNone(atlas_db.resolve('France', 1800))
        # A different basemap shape keeps its own card.
        self.assertIsNone(atlas_db.resolve('Empire of Alexander', -330))
        # Korea pass: old site ids and snapshot names, including typo variants.
        self.assertEqual(atlas_db.resolve('Goguryeo', 400), 'goguryeo')
        self.assertEqual(atlas_db.resolve('Koguryo', 400), 'goguryeo')
        self.assertEqual(atlas_db.resolve('Joseon', 1600), 'joseon')
        self.assertEqual(atlas_db.resolve('Korea', 1600), 'joseon')
        self.assertEqual(atlas_db.resolve('South Korea', 2020), 'south-korea')
        self.assertEqual(atlas_db.resolve('Korea, Republic of', 2000), 'south-korea')
        self.assertEqual(atlas_db.resolve('Balhae', 900), 'balhae')
        self.assertEqual(atlas_db.resolve('Parhae', 800), 'balhae')
        self.assertEqual(atlas_db.resolve('Unified Silla', 800), 'unified-silla')
        self.assertEqual(atlas_db.resolve('Silia', 800), 'unified-silla')
        self.assertEqual(atlas_db.resolve('Silla', 800), 'unified-silla')
        self.assertEqual(atlas_db.resolve('Silla', 400), 'silla')
        self.assertEqual(atlas_db.resolve('Gaya', 200), 'gaya')
        self.assertEqual(atlas_db.resolve('Gojoseon', -300), 'gojoseon')
        self.assertEqual(atlas_db.resolve('kr-joseon', 1600), 'joseon')
        self.assertEqual(atlas_db.resolve('c-south-korea', 2020), 'south-korea')
        self.assertEqual(atlas_db.resolve('polity/joseon', 1600), 'joseon')
        self.assertEqual(atlas_db.resolve('polity/goguryeo', 400), 'goguryeo')
        # Culture labels and Chinese Jin stay on the old card.
        self.assertIsNone(atlas_db.resolve('Paleo-Koreans', -1000))
        self.assertIsNone(atlas_db.resolve('Koreans', -2000))
        self.assertIsNone(atlas_db.resolve('Jin', 300))

    def test_korea_chunks_have_rulers_and_sources(self):
        self.assertGreaterEqual(len(self.goguryeo['rulers']), 28)
        self.assertGreaterEqual(len(self.joseon['rulers']), 26)
        self.assertTrue(self.south_korea['rulers'])
        self.assertGreaterEqual(len(self.balhae['rulers']), 15)
        self.assertGreaterEqual(len(self.unified_silla['rulers']), 27)
        self.assertEqual(self.south_korea['polity']['end_display'], 'present')
        self.assertTrue(self.south_korea['polity']['ongoing'])
        for chunk in (self.goguryeo, self.joseon, self.south_korea, self.balhae, self.unified_silla):
            self.assertTrue(chunk['rulers'])
            self.assertTrue(chunk['sources'])
            for ruler in chunk['rulers']:
                for sid in ruler['sources']:
                    self.assertIn(sid, chunk['sources'])
                    self.assertTrue(chunk['sources'][sid]['url'].startswith('http'))

    def test_credit_is_on_the_chunk(self):
        credit = self.achaemenid['attribution']
        self.assertEqual(credit['license'], 'CC BY 4.0')
        self.assertIn('creativecommons.org', credit['license_url'])
        self.assertTrue(credit['contested_url'].endswith('CONTESTED.md'))
        self.assertTrue(credit['open_questions_url'].endswith('OPEN_QUESTIONS.md'))


if __name__ == '__main__':
    unittest.main()
