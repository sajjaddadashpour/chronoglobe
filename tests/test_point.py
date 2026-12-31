"""One point on every map (point.py)."""
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import cite  # noqa: E402
import point  # noqa: E402
import towns  # noqa: E402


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
        self.assertIn('href="/place/mahratta-states/"', html)         # the address keeps the source map's name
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


class ByName(unittest.TestCase):
    def test_one_exact_match_opens_its_page(self):
        for q in ('Baghdad', 'baghdad', '++BAGHDAD+'):
            self.assertEqual(point.route('/at/', 'q=' + q)[::2], (302, '/at/33.31,44.37/'), q)
        self.assertEqual(point.route('/at/Baghdad/')[::2], (302, '/at/33.31,44.37/'))
        self.assertEqual(point.route('/at/', 'q=33.312,44.4')[::2], (302, '/at/33.31,44.40/'))

    def test_accents_and_old_names(self):
        for q, name in (('catalhoyuk', 'Çatalhöyük'), ('GOBEKLI TEPE', 'Göbekli Tepe'), ("Sana'a", 'Sanaa'), ('constantinople', 'Istanbul'),
                        ('Keijo', 'Seoul'), ('Aksum', 'Axum')):
            self.assertEqual(towns.find(q)[1]['name'], name)

    def test_a_list_when_it_is_not_sure(self):
        code, _, html = point.route('/at/', 'q=tepe')
        self.assertEqual(code, 200)
        self.assertIn('Neolithic archaeological site in Turkey', html)
        self.assertIn('noindex', html)
        code, _, html = point.route('/at/', 'q=Tripoli')       # the one here is not the one in Libya
        self.assertEqual(code, 200)
        self.assertIn('Tripoli, Peloponnese</a> <span class="fine">Greece on our newest map', html)
        self.assertIn('only a rough point', point.route('/at/', 'q=Sydney')[2])

    def test_no_more_than_twelve(self):
        html = point.route('/at/', 'q=a')[2]
        self.assertEqual(html.count('<li>'), 12)
        self.assertIn('Type more of the name', html)

    def test_no_match_says_so_and_how_to_give_numbers(self):
        code, _, html = point.route('/at/', 'q=Atlantis')
        self.assertEqual(code, 404)
        self.assertIn('no place called “Atlantis”', html)
        self.assertIn('33.31, 44.37', html)
        for q in ('...', '%27', '%00', 'x' * 500):
            self.assertEqual(point.route('/at/', 'q=' + q)[0], 404, q)

    def test_what_was_asked_is_escaped(self):
        for html in (point.route('/at/', 'q=%22%3E%3Cscript%3E')[2], point.route('/at/%22%3E%3Cscript%3E/')[2]):
            self.assertNotIn('<script', html)
            self.assertIn('&quot;&gt;&lt;script&gt;', html)

    def test_as_data(self):
        code, kind, body = point.route('/at/Baghdad.json')
        got = json.loads(body)
        self.assertEqual((code, kind, got['found']), (200, 'application/json', 1))
        self.assertEqual((got['places'][0]['lat'], got['places'][0]['lon'], got['places'][0]['about']), (33.31, 44.37, 'Iraq on our newest map'))
        code, _, body = point.route('/at/Atlantis.json')
        self.assertEqual((code, json.loads(body)['places']), (404, []))

    def test_every_name_in_the_lists_is_still_in_its_file(self):
        inventions = {o['place'] for v in cite._json('public', 'data', 'inventions.json')['items'] for o in [v, *v.get('origins', [])[1:]]}
        self.assertEqual(set(towns.INVENTIONS) - inventions, set())
        anchors = {a['place'] for a in cite._json('tools', 'check', 'anchors.json')['anchors']}
        self.assertEqual(set(towns.ANCHORS) - anchors, set())
        names = {p['name'] for p in towns.places()}
        self.assertEqual((towns.ROUGH | set(towns.OTHER)) - names, set())
        keys = [k for p in towns.places() for k in p['keys']]
        self.assertEqual(len(keys), len(set(keys)))

    def test_the_server_image_has_the_files(self):
        with open(os.path.join(ROOT, 'Dockerfile'), encoding='utf-8') as fh:
            text = fh.read()
        self.assertIn('towns.py', text)
        self.assertIn('COPY tools/check/anchors.json ./tools/check/anchors.json', text)


if __name__ == '__main__':
    unittest.main()
