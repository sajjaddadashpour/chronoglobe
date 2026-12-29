"""Tests for the citable pages (cite.py), permanent addresses (tools/cite/slugs.py) and the change-log
check (tools/cite/changelog_check.py). Run: python3 -m unittest -v tests/test_cite.py (stdlib only, no network)."""
import http.client
import importlib.util
import json
import os
import re
import sys
import threading
import unittest
from http.server import ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tools', 'cite'))
import cite  # noqa: E402
import places3d  # noqa: E402
import slugs  # noqa: E402

spec = importlib.util.spec_from_file_location('changelog_check', os.path.join(ROOT, 'tools', 'cite', 'changelog_check.py'))
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


class Slugs(unittest.TestCase):
    def test_rule(self):
        self.assertEqual(slugs.base_slug('Aragón'), 'aragon')
        self.assertEqual(slugs.base_slug('Korea, Democratic People\'s Republic of'), 'korea-democratic-people-s-republic-of')
        self.assertEqual(slugs.base_slug('  ? '), '')

    def test_collisions_and_append_only(self):
        p, added = slugs.extend({}, ['Chinese Warlords', 'Chinese warlords', '?', '   '])
        self.assertEqual(p, {'chinese-warlords': 'Chinese Warlords', 'chinese-warlords-2': 'Chinese warlords'})
        # An old entry is never moved, even when a new name would sort first; a gone name keeps its slug.
        p2, added2 = slugs.extend({'chinese-warlords': 'Chinese warlords', 'gone': 'Gone Kingdom'}, ['Chinese Warlords'])
        self.assertEqual(p2['chinese-warlords'], 'Chinese warlords')
        self.assertEqual(p2['chinese-warlords-2'], 'Chinese Warlords')
        self.assertEqual(p2['gone'], 'Gone Kingdom')
        self.assertEqual(added2, ['chinese-warlords-2'])

    def test_every_map_name_has_an_address(self):
        _, missing = slugs.extend(cite.PLACES, slugs.map_names())
        self.assertEqual(missing, [], 'run python3 tools/cite/slugs.py')
        self.assertEqual(len(set(cite.PLACES.values())), len(cite.PLACES), 'two addresses for one name')


class Years(unittest.TestCase):
    def test_round_trip(self):
        for y in cite.YEARS:
            self.assertEqual(cite.parse_year_slug(cite.year_slug(y)), y)
        self.assertEqual(cite.year_slug(-500), '500-bc')
        self.assertEqual(cite.parse_year_slug('-500'), -500)
        self.assertIsNone(cite.parse_year_slug('0'))
        self.assertIsNone(cite.parse_year_slug('abc'))


class Routes(unittest.TestCase):
    def test_statuses(self):
        cases = {
            '/place/zand-iran/': 200, '/place/zand-iran': 301, '/place/no-such-place/': 404,
            '/year/1500/': 200, '/year/500-bc/': 200, '/year/-500/': 301, '/year/500bc/': 301, '/year/1234/': 404,
            '/year/0/': 404, '/changes/': 200, '/changes': 301, '/sitemap.xml': 200,
        }
        for path, code in cases.items():
            with self.subTest(path=path):
                self.assertEqual(cite.route(path)[0], code)
        self.assertEqual(cite.route('/year/-500/')[2], '/year/500-bc/')
        self.assertIn('/year/1200/', cite.route('/year/1234/')[2])  # points to the nearest map
        self.assertIsNone(cite.route('/index.html'))

    def test_name_redirect(self):
        self.assertEqual(cite.route('/place', 'name=Zand+Iran'), (302, 'location', '/place/zand-iran/'))
        self.assertEqual(cite.route('/place', 'name=nothing+here')[0], 404)

    def test_every_page_renders(self):
        for s in cite.PLACES:
            h = cite.place_page(s)
            self.assertIn(f'<link rel="canonical" href="{cite.SITE}/place/{s}/">', h, s)
            self.assertIn('Cite this page', h, s)
        for y in cite.YEARS:
            self.assertIn('Cite this page', cite.year_page(y), y)

    def test_copied_years_say_so(self):
        """A map year made by copying another year says which one, and the list matches the build script."""
        import ast
        with open(os.path.join(cite.ROOT, 'tools', 'slides', 'build.py'), encoding='utf-8') as fh:
            order = next(ast.literal_eval(n.value) for n in ast.parse(fh.read()).body
                         if isinstance(n, ast.Assign) and n.targets[0].id == 'ORDER')
        self.assertEqual(cite.YEAR_BASES, {y: base for y, _, base in order})
        for y in cite.YEARS:
            self.assertEqual('This map is a copy of' in cite.year_page(y), y in cite.YEAR_BASES, y)
        self.assertIn('may show here before it happened', cite.year_page(1765))
        self.assertIn('may be missing here', cite.year_page(1910))

    def test_place_page_content(self):
        h = cite.place_page('zand-iran')
        self.assertIn('<title>Zand Iran · Chronoglobe</title>', h)  # map years are not put in the title as dates
        self.assertIn('/year/1765/', h)
        self.assertIn('2026-11-17-hotaki-afsharid-khorasan-zand', h)  # its change-log entry
        self.assertIn('Last corrected 2026-11-17', h)
        self.assertIn('not yet checked', h)  # registry polity carries its one label
        self.assertNotIn('<script>', h.lower().replace('<script type="application/ld+json">', ''))

    def test_escaping(self):
        name = 'A <b>"x"</b> & y'
        cite.PLACES['test-escape'] = name
        cite.SLUG_OF[name] = 'test-escape'
        try:
            h = cite.place_page('test-escape')
            self.assertNotIn('<b>"x"</b>', h)
            self.assertIn('A &lt;b&gt;', h)
        finally:
            del cite.PLACES['test-escape'], cite.SLUG_OF[name]

    def test_citation(self):
        c = cite.citation('Zand Iran', 'https://chronoglobe.si/place/zand-iran/', '2026-12-15', '2026-11-17')
        for form in ('APA', 'Chicago', 'BibTeX'):
            self.assertIn('https://chronoglobe.si/place/zand-iran/', c[form])
            self.assertIn('2026-12-15', c[form])
        self.assertTrue(c['Chicago'].startswith('Dadashpour, Sajjad. "Zand Iran."'))
        self.assertTrue(c['BibTeX'].startswith('@misc{chronoglobe-place-zand-iran,'))

    def test_sitemap(self):
        x = cite.sitemap()
        self.assertEqual(x.count('<loc>'), 3 + len(cite.YEARS) + len(cite.PLACES) + len(cite.SITE_SLUGS) + len(places3d.INDEX))


class SitePages(unittest.TestCase):
    def test_every_site_has_a_page_that_reads_without_3d(self):
        self.assertEqual(set(cite.SITES), set(cite.SITE_SLUGS.values()) & set(cite.SITES))
        for slug, qid in cite.SITE_SLUGS.items():
            with self.subTest(slug=slug):
                st, _, h = cite.route(f'/site/{slug}/')
                self.assertEqual(st, 200)
                s = cite.SITES[qid]
                self.assertIn(cite.E(s['title']), h)
                self.assertIn(cite.E(s['url']), h)
                self.assertIn('approximate', h)
                self.assertIn('Keep this with your notes', h)

    def test_changelog_sources_are_clickable_and_escaped(self):
        link = 'https://example.org/a?x=1&y=2'
        self.assertEqual(cite.source_link('A <title> ' + link),
                         'A &lt;title&gt; <a href="https://example.org/a?x=1&amp;y=2">https://example.org/a?x=1&amp;y=2</a>')
        for unsafe in ('no web address', 'javascript:alert(1)', 'https://a.org/foo"onload="x', 'https://a.org/a<b>'):
            self.assertEqual(cite.source_link(unsafe), cite.E(unsafe))
        page = cite.site_page('catalhoyuk')
        for src in next(c for c in cite.CHANGES if c['id'] == '2026-12-25-catalhoyuk-end')['sources']:
            href = 'href="' + cite.E(src.split()[-1]) + '"'
            self.assertIn(href, page)
            self.assertIn(href, cite.changes_page())
        self.assertIn('West Mound radiocarbon model</a>', page.split('<h2>Change log')[0])
        self.assertIn('both mounds', page.split('id="keep"')[1].split('</pre>')[0])
        self.assertNotIn('both mounds', cite.site_page('knossos'))
        self.assertIn('shahr-e-sukhteh.html', cite.site_page('shahr-e-sukhteh'))

    def test_a_correction_shows_on_the_site_and_links_back(self):
        self.assertIn('c. 5600 BC', cite.route('/site/catalhoyuk/')[2])
        self.assertIn('/changes/#', cite.route('/site/catalhoyuk/')[2])
        self.assertIn('/site/catalhoyuk/', cite.route('/changes/')[2])

    def test_addresses(self):
        self.assertEqual(cite.route('/site/knossos'), (301, 'location', '/site/knossos/'))
        self.assertEqual(cite.route('/place/knossos/'), (302, 'location', '/site/knossos/'))
        self.assertEqual(cite.route('/site', 'name=Knossos'), (302, 'location', '/site/knossos/'))
        self.assertEqual(cite.route('/sites/')[0], 200)
        self.assertEqual(cite.route('/site/no-such-site/')[0], 404)

    def test_slugs_are_kept(self):
        new, added = slugs.extend_sites({'old-name': 'Q1'}, [{'qid': 'Q1', 'title': 'New Name'}, {'qid': 'Q2', 'title': 'Old name'}])
        self.assertEqual((new, added), ({'old-name': 'Q1', 'old-name-2': 'Q2'}, ['old-name-2']))


class ChangeLog(unittest.TestCase):
    PLACES = {'zand-iran': 'Zand Iran'}
    YEARS = {1765}
    SITES = {'Ganj Dareh'}

    def entry(self, **kw):
        e = {'id': '2026-11-17-zand', 'date': '2026-11-17', 'kind': 'correction', 'summary': 'Redrew Zand Iran in 1765.',
             'places': ['Zand Iran'], 'years': [1765], 'sites': [], 'sources': ['A source'], 'pr': 6}
        e.update(kw)
        return e

    def errs(self, *entries):
        return check.validate({'entries': list(entries)}, self.PLACES, self.YEARS, self.SITES)

    def test_good(self):
        self.assertEqual(self.errs(self.entry()), [])

    def test_bad(self):
        cases = {
            'id must look like': self.entry(id='Zand'),
            'kind must be': self.entry(kind='fix'),
            'date must be': self.entry(date='17 Nov 2026'),
            'summary is missing': self.entry(summary=''),
            'not a map name': self.entry(places=['Atlantis']),
            'not a snapshot year': self.entry(years=[1766]),
            'not in public/data/sites.json': self.entry(sites=['Nowhere']),
            'sources must be': self.entry(sources='a string'),
            'pr must be': self.entry(pr='six'),
            'noticed needs': self.entry(noticed=[{'who': 'Someone', 'url': 'https://example.com/'}]),
        }
        for want, e in cases.items():
            with self.subTest(want=want):
                self.assertTrue(any(want in x for x in self.errs(e)), self.errs(e))
        self.assertTrue(any('used twice' in x for x in self.errs(self.entry(), self.entry())))

    def test_noticed_links_the_journal(self):
        url = 'https://serai.one/journals/traveler-' + 'a' * 32 + '#entry-trail-' + 'b' * 32
        e = self.entry(noticed=[{'who': 'Keeper <1>', 'url': url}])
        self.assertEqual(self.errs(e), [])
        self.assertIn(f'<a href="{url}">Keeper &lt;1&gt;</a>', cite.change_list([e]))
        self.assertNotIn('First questioned', cite.change_list([self.entry()]))

    def test_late_or_out_of_order_merges_pass(self):
        # A pull request may merge after its planned date, or after a later one: never a failure.
        self.assertEqual(self.errs(self.entry(id='2026-12-20-zand', date='2026-12-20'),
                                   self.entry(id='2026-11-01-zand', date='2026-11-01'),
                                   self.entry(id='2099-01-01-zand', date='2099-01-01')), [])

    def test_entry_may_name_no_place(self):
        self.assertEqual(self.errs(self.entry(places=[], years=[], sites=[])), [])

    def test_committed_log_is_valid(self):
        log = check._read('data/changelog.json')
        sites = {s['title'] for s in check._read('public/data/sites.json')}
        self.assertEqual(check.validate(log, cite.PLACES, set(cite.YEARS), sites), [])

    def test_what_counts_as_data(self):
        for f in ('data/polities.json', 'public/data/world_1500.geojson', 'public/data/detail/x.geojson',
                  'public/atlas/p/x.json', 'tools/sites_curated.json'):
            self.assertTrue(check.is_data(f), f)
        for f in ('data/changelog.json', 'data/cite/places.json', 'public/index.html', 'server.py', 'docs/citing.md',
                  'public/data/leads.json', 'public/data/labels.json', 'public/data/search.json', 'docs/leads.md',
                  'tools/check/overlaps-baseline.json'):
            self.assertFalse(check.is_data(f), f)


class Server(unittest.TestCase):
    """The pages are served by server.py, ahead of the static files."""

    @classmethod
    def setUpClass(cls):
        import server
        cls.srv = ThreadingHTTPServer(('127.0.0.1', 0), server.H)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def get(self, path, method='GET'):
        c = http.client.HTTPConnection('127.0.0.1', self.srv.server_address[1], timeout=10)
        c.request(method, path)
        r = c.getresponse()
        return r.status, dict(r.getheaders()), r.read()

    def test_pages(self):
        st, h, b = self.get('/place/zand-iran/')
        self.assertEqual(st, 200)
        self.assertTrue(h['Content-Type'].startswith('text/html'))
        self.assertIn(b'Cite this page', b)
        st, h, _ = self.get('/place?name=Zand%20Iran')
        self.assertEqual((st, h['Location']), (302, '/place/zand-iran/'))
        st, h, b = self.get('/sitemap.xml')
        self.assertEqual(st, 200)
        self.assertTrue(re.search(rb'<loc>https://chronoglobe\.si/year/500-bc/</loc>', b))
        self.assertEqual(self.get('/index.html')[0], 200)  # static files still served
        self.assertEqual(self.get('/robots.txt')[0], 200)

    def test_a_visit_can_go_on_from_here(self):
        for path in ('/place/zand-iran/', '/year/500-bc/', '/changes/', '/about.html', '/index.html', '/llms.txt'):
            with self.subTest(path=path):
                b = self.get(path)[2]
                self.assertIn(b'https://serai.one/', b)
                self.assertIn(b'https://civilcompass.one/', b)

    def test_front_page_reads_without_the_globe(self):
        b = self.get('/index.html')[2].decode()
        for href in ('llms.txt', '/changes/', '/year/500-bc/', '/year/1500/'):
            self.assertIn(f'href="{href}"', b)
            self.assertEqual(self.get('/' + href.lstrip('/'))[0], 200)
        # The check is set before the main script, which says it is ready only after the globe exists and the button works.
        self.assertLess(b.index('if(window.CG_READY)return'), b.index('vendor/globe.gl.min.js'))
        self.assertLess(b.index('const g=Globe('), b.index('window.CG_READY=true'))
        self.assertLess(b.index("getElementById('enter').onclick"), b.index('window.CG_READY=true'))

    def test_head(self):
        _, gh, gb = self.get('/place/zand-iran/')
        st, h, b = self.get('/place/zand-iran/', 'HEAD')
        self.assertEqual((st, b), (200, b''))
        self.assertEqual(h['Content-Length'], gh['Content-Length'])
        self.assertTrue(h['Content-Type'].startswith('text/html'))
        for path, code in (('/year/500-bc/', 200), ('/changes/', 200), ('/sitemap.xml', 200), ('/place/zand-iran', 301),
                           ('/place/no-such-place/', 404), ('/index.html', 200)):
            with self.subTest(path=path):
                st, _, b = self.get(path, 'HEAD')
                self.assertEqual((st, b), (code, b''))


if __name__ == '__main__':
    unittest.main()
