"""A visitor's report of a wrong name (reports.py). Run: python3 -m unittest -v tests/test_reports.py (stdlib only, no network)."""
import http.client
import json
import os
import sys
import tempfile
import threading
import unittest
import urllib.parse
from http.server import ThreadingHTTPServer
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import reports  # noqa: E402

BAGHDAD = {'at': '33.31,44.37', 'year': '1500', 'wrong': 'holder'}


class Reports(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        global server
        import server       # here and not above: test_submit.py sets the environment that server.py reads when it is first imported
        cls.srv = ThreadingHTTPServer(('127.0.0.1', 0), server.H)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def setUp(self):
        server.RL.clear()
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = mock.patch.dict(os.environ, QUEUE_DIR=self.tmp.name)
        p.start()
        self.addCleanup(p.stop)

    def ask(self, method, path, fields=None, data=False):
        c = http.client.HTTPConnection('127.0.0.1', self.srv.server_address[1])
        body = None if fields is None else json.dumps(fields) if data else urllib.parse.urlencode(fields)
        c.request(method, path, body, {'Content-Type': 'application/json' if data else 'application/x-www-form-urlencoded'} if body else {})
        r = c.getresponse()
        out = r.status, r.read().decode()
        c.close()
        return out

    def test_a_report_is_kept_and_listed(self):
        code, text = self.ask('POST', '/api/report', BAGHDAD)
        self.assertEqual(code, 200)
        self.assertIn('Thank you', text)
        code, text = self.ask('GET', '/reports.json')
        got = json.loads(text)['reports']
        self.assertEqual((len(got), got[0]['year'], got[0]['wrong'], got[0]['changed']), (1, 1500, 'holder', False))
        self.assertTrue(got[0]['was'][0])
        self.assertIn('Somebody else held this place', self.ask('GET', '/reports/')[1])

    def test_nothing_but_the_choices_is_kept(self):
        self.ask('POST', '/api/report', {**BAGHDAD, 'name': 'Ada', 'email': 'ada@example.com', 'text': '<script>alert(1)</script>'})
        with open(os.path.join(self.tmp.name, 'reports.jsonl'), encoding='utf-8') as fh:
            self.assertEqual(set(json.loads(fh.read())), {'at', 'year', 'wrong', 'shown', 'day'})

    def test_the_same_report_counts_once_a_day(self):
        for _ in range(3):
            self.assertEqual(self.ask('POST', '/api/report', BAGHDAD, data=True)[0], 200)
        self.assertEqual(len(reports.rows()), 1)

    def test_a_place_page_can_be_reported(self):
        self.assertIn('id="report"', self.ask('GET', '/place/mughal-empire/')[1])
        self.assertEqual(self.ask('POST', '/api/report', {'place': 'mughal-empire', 'year': 1600, 'wrong': 'border'}, data=True)[0], 200)
        self.assertIn('/place/mughal-empire/', self.ask('GET', '/reports/')[1])

    def test_what_is_refused_says_what_to_send(self):
        for bad in ({**BAGHDAD, 'year': '1501'}, {**BAGHDAD, 'wrong': 'all'}, {**BAGHDAD, 'at': 'here'}, {'year': '1500', 'wrong': 'late'},
                    {'place': 'nowhere', 'year': 1500, 'wrong': 'late'}, {'place': 'mughal-empire', 'year': -500, 'wrong': 'late'}):
            code, text = self.ask('POST', '/api/report', bad, data=True)
            self.assertEqual(code, 400, bad)
            self.assertGreater(len(json.loads(text)['error']), 20)
        self.assertEqual(self.ask('POST', '/api/report', ['x'], data=True)[0], 400)
        self.assertEqual(reports.rows(), [])

    def test_limits(self):
        self.assertEqual(self.ask('POST', '/api/report', {**BAGHDAD, 'x': 'y' * 3000})[0], 413)
        codes = [self.ask('POST', '/api/report', BAGHDAD)[0] for _ in range(reports.PER_HOUR + 1)]
        self.assertEqual((codes[0], codes[-1]), (200, 429))
        with mock.patch.object(reports, 'DAILY_MAX', 1), self.assertRaises(reports.Refused):
            reports.add({**BAGHDAD, 'wrong': 'late'})

    def test_one_report_can_cover_several_maps(self):
        self.assertEqual(self.ask('POST', '/api/report', {**BAGHDAD, 'until': '1600'}, data=True)[0], 200)
        self.assertIn('maps of 1500 to 1600', self.ask('GET', '/reports/')[1])
        self.assertEqual(self.ask('POST', '/api/report', {**BAGHDAD, 'until': '1400'}, data=True)[0], 400)
        self.assertEqual(self.ask('POST', '/api/report', {**BAGHDAD, 'until': ''})[0], 200)
        self.assertEqual([r.get('until') for r in reports.rows()], [1600, None])

    def test_the_list_says_when_the_map_has_changed(self):
        with open(os.path.join(self.tmp.name, 'reports.jsonl'), 'w', encoding='utf-8') as fh:
            fh.write('{"cut short\n' + json.dumps({'at': [33.31, 44.37], 'year': 1500, 'wrong': 'late', 'shown': ['Atlantis'], 'day': '2026-12-01'}) + '\n')
        self.assertIn('the map has changed since', self.ask('GET', '/reports/')[1])

    def test_the_form_is_on_a_point_page_and_the_image_holds_the_module(self):
        self.assertIn('action="/api/report"', self.ask('GET', '/at/33.31,44.37/')[1])
        with open(os.path.join(ROOT, 'Dockerfile'), encoding='utf-8') as fh:
            self.assertIn('reports.py', fh.read())


if __name__ == '__main__':
    unittest.main()
