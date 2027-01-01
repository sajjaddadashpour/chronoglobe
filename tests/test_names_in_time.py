"""Names on a map centuries before or after their time (tools/check/names_in_time.py)."""
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools' / 'check'))
import names_in_time as nit  # noqa: E402

REGISTRY = {
    'polities': [{'id': 'old', 'label': 'Old Mali', 'start': 1235, 'end': 1645}, {'id': 'late', 'label': 'Late Mali', 'start': 1700, 'end': None},
                 {'id': 'c-mali', 'label': 'Mali', 'start': 1960, 'end': None}],
    'snapshots': {'Mali': ['old', 'c-mali'], 'Line': 'lineage:both', 'Today': ['c-mali']},
    'lineages': {'both': ['old', 'late']},
}


class NamesInTime(unittest.TestCase):
    def setUp(self):
        self.spans = nit.records(REGISTRY, {'Beaker': {'from': -2800, 'to': None, 'source': 'a book'}})

    def test_records_of_todays_countries_are_left_out(self):
        self.assertEqual(self.spans['Mali'], [(1235, 1645, 'Old Mali')])
        self.assertNotIn('Today', self.spans)
        self.assertEqual(self.spans['Line'], [(1235, 1645, 'Old Mali'), (1700, nit.STILL, 'Late Mali')])
        self.assertEqual(self.spans['Beaker'], [(-2800, nit.STILL, 'a book')])

    def test_early_late_and_near_enough(self):
        maps = [(-3000, {'Beaker'}), (1000, {'Mali'}), (1220, {'Mali'}), (1672, {'Line'}), (1700, {'Mali', 'Unknown'})]
        self.assertEqual([r[:4] for r in nit.out_of_time(maps, self.spans)],
                         [('Beaker', -3000, 200, 'early'), ('Line', 1672, 27, 'late'), ('Mali', 1000, 235, 'early'), ('Mali', 1700, 55, 'late')])

    def test_a_reason_holds_only_for_its_years(self):
        known = {'Mali': [{'from': 1700, 'to': 1740, 'why': 'open'}, {'from': 1900, 'to': 1950, 'why': 'open'}]}
        self.assertEqual(nit.reason(known, 'Mali', 1720), 'open')
        self.assertIsNone(nit.reason(known, 'Mali', 1000))
        found = nit.out_of_time([(1720, {'Mali'})], self.spans)
        self.assertEqual([r['from'] for _, r in nit.unused(found, known, [1720, 1900])], [1900])

    def test_every_name_out_of_time_has_a_reason(self):
        base = json.loads(nit.BASELINE.read_text(encoding='utf-8'))
        maps, registry, _ = nit.load()
        found = nit.out_of_time(maps, nit.records(registry, base['dates']))
        self.assertEqual([r[:3] for r in found if nit.reason(base['names'], r[0], r[1]) is None], [])
        self.assertFalse([r for r in found if r[0] in ('Denmark-Norway', 'Merina Kingdom')])


if __name__ == '__main__':
    unittest.main()
