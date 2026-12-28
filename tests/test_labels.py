"""The one confidence label system (docs/labels.md): one vocabulary, every record labelled, no guessing."""

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import labels  # noqa: E402
sys.path.insert(0, str(ROOT / 'tools' / 'labels'))
import report  # noqa: E402

SPEC = json.loads((ROOT / 'public' / 'data' / 'labels.json').read_text(encoding='utf-8'))
LEADS = json.loads((ROOT / 'public' / 'data' / 'leads.json').read_text(encoding='utf-8'))

SCHOLARLY = {'eir-x': {'tier': 'scholarly', 'consulted': 'yes'}}
WIKI = {'wp-x': {'tier': 'secondary cross-check only', 'consulted': 'yes'}}
UNOPENED = {'chi-x': {'tier': 'scholarly', 'consulted': 'no'}}


class Vocabulary(unittest.TestCase):
    def test_five_labels_in_order(self):
        self.assertEqual(labels.KEYS, ('confirmed', 'debated', 'unconfirmed-lead', 'retracted', 'unchecked'))
        for x in SPEC['labels']:
            self.assertTrue(x['meaning'].endswith('.'), x['key'])

    def test_lead_register_uses_the_same_names(self):
        # The leads register came first; its four labels are the public names here.
        names = {labels.NAMES[k] for k in ('confirmed', 'debated', 'unconfirmed-lead', 'retracted')}
        self.assertEqual(set(LEADS['labels']), names)
        for word, rule in SPEC['site']['lead'].items():
            self.assertEqual(labels.NAMES[rule['label']], word)

    def test_every_rule_points_at_a_label(self):
        for name, rule in SPEC['atlas']['rules'].items():
            self.assertIn(rule['label'], labels.KEYS, name)
        self.assertIn(SPEC['atlas']['no_checking_source']['label'], labels.KEYS)
        for kind, table in SPEC['site'].items():
            if isinstance(table, dict):
                for word, rule in table.items():
                    if not word.startswith('_'):
                        self.assertIn(rule['label'], labels.KEYS, f'{kind}/{word}')


class AtlasRules(unittest.TestCase):
    def test_contested_is_debated_whatever_the_sources(self):
        for src in (SCHOLARLY, WIKI, UNOPENED):
            self.assertEqual(labels.atlas_label('contested', list(src), src)['key'], 'debated')

    def test_legendary_is_an_unconfirmed_lead(self):
        lab = labels.atlas_label('legendary', ['eir-x'], SCHOLARLY)
        self.assertEqual(lab['key'], 'unconfirmed-lead')
        self.assertIn('tradition', lab['why'])

    def test_confirmed_needs_a_scholarly_source_we_opened(self):
        for conf in ('attested', 'scholarly-consensus', 'estimate', 'reconstructed'):
            with self.subTest(conf=conf):
                self.assertEqual(labels.atlas_label(conf, ['eir-x'], SCHOLARLY)['key'], 'confirmed')
                self.assertEqual(labels.atlas_label(conf, ['wp-x'], WIKI)['key'], 'unchecked')
                self.assertEqual(labels.atlas_label(conf, ['chi-x'], UNOPENED)['key'], 'unchecked')
                self.assertEqual(labels.atlas_label(conf, [], {})['key'], 'unchecked')
                both = {**WIKI, **SCHOLARLY}
                self.assertEqual(labels.atlas_label(conf, list(both), both)['key'], 'confirmed')

    def test_worked_out_dates_are_said_on_the_label(self):
        self.assertEqual(labels.atlas_label('estimate', ['eir-x'], SCHOLARLY)['dates'], 'estimated')
        self.assertEqual(labels.atlas_label('reconstructed', ['wp-x'], WIKI)['dates'], 'reconstructed')
        self.assertNotIn('dates', labels.atlas_label('attested', ['eir-x'], SCHOLARLY))

    def test_basis_keeps_the_atlas_label(self):
        self.assertEqual(labels.atlas_label('scholarly-consensus', ['eir-x'], SCHOLARLY)['basis'],
                         'Chronoglobe Atlas: scholarly consensus')

    def test_alternative_readings_make_a_record_debated(self):
        lab = labels.atlas_label('attested', ['eir-x'], SCHOLARLY, contested=True)
        self.assertEqual(lab['key'], 'debated')
        # Same as an atlas "contested" record: the disagreement is shown whatever the sources.
        self.assertEqual(labels.atlas_label('attested', ['wp-x'], WIKI, contested=True)['key'], 'debated')
        self.assertEqual(labels.atlas_label('legendary', ['eir-x'], SCHOLARLY, contested=True)['key'], 'unconfirmed-lead')

    def test_unknown_atlas_label_is_refused(self):
        for bad in (None, '', 'probable', 'no_checking_source', '_doc', 'checking_tiers', 'rules'):
            with self.subTest(bad=bad), self.assertRaises(labels.UnknownLabel):
                labels.atlas_label(bad, ['eir-x'], SCHOLARLY)


class SourceTiers(unittest.TestCase):
    def test_reads_the_pass_notes(self):
        self.assertEqual(labels.source_check('Tier: scholarly. Consulted: yes - full text fetched.'), ('scholarly', 'yes'))
        self.assertEqual(labels.source_check('Tier: secondary cross-check only. Consulted: yes - wikitext.'),
                         ('secondary cross-check only', 'yes'))
        self.assertEqual(labels.source_check('Tier: primary (official statement). Consulted: yes'),
                         ('primary (official statement)', 'yes'))
        self.assertEqual(labels.source_check(None), ('', ''))

    def test_a_full_stop_inside_the_tier_is_kept(self):
        note = 'Tier: scholarly (older manual, superseded by C. E. Bosworth, 1996). Consulted: yes - via scan.'
        self.assertEqual(labels.source_check(note), ('scholarly (older manual, superseded by c. e. bosworth, 1996)', 'yes'))

    def test_a_search_snippet_is_not_an_opened_source(self):
        for tail in ('- via web search result text', '- via search results', '- via a snippet', '- via the abstract',
                     '- via landing page', '— via web search result text', '(via web search snippet)',
                     ', search result snippet only', '- snippet only', '- via Google Books p. 12 snippet view'):
            note = f'Tier: primary (official statement). Consulted: yes {tail}. Partisan source.'
            self.assertEqual(labels.source_check(note)[1], 'snippet', tail)
        scan = 'Tier: scholarly. Consulted: yes - via transcription of archive.org page images.'
        self.assertEqual(labels.source_check(scan)[1], 'yes')

    def test_which_sources_count(self):
        ok = [('scholarly', 'yes'), ('primary', 'yes'), ('primary (official statement)', 'yes'), ('reference', 'yes'),
              ('translation (public domain, 1916)', 'yes'),
              ('scholarly (older manual, superseded by c. e. bosworth, 1996)', 'yes')]
        no = [('scholarly', 'no'), ('scholarly', 'landing'), ('scholarly', 'abstract'), ('primary', 'no'),
              ('secondary cross-check only', 'yes'), ('news', 'yes'), ('', 'yes'), ('scholarlyish', 'yes'),
              ('secondary web summary quoting a reference work', 'yes'), ('scholarly edition and translation', 'yes'),
              ('reference (wikipedia)', 'yes'), ('primary', 'snippet')]
        for t, c in ok:
            self.assertTrue(labels.is_checking_source(t, c), (t, c))
        for t, c in no:
            self.assertFalse(labels.is_checking_source(t, c), (t, c))


class SiteRules(unittest.TestCase):
    def test_wikipedia_and_wikidata_records_are_not_yet_checked(self):
        cases = [('ruler', 'structured'), ('ruler', 'parsed-list'), ('ruler', 'curated-verified'), ('ruler', 'wikidata-live'),
                 ('capital', 'parsed-infobox'), ('capital', 'curated-verified'), ('capital', 'wikidata-live'), ('polity', 'registry'),
                 ('polity', 'wikipedia-live'), ('site', 'approximate'), ('invention', 'high'), ('invention', 'medium'),
                 ('culture', 'approximate-zone'), ('homeland', 'approximate')]
        for kind, word in cases:
            with self.subTest(kind=kind, word=word):
                lab = labels.site_label(kind, word)
                self.assertEqual(lab['key'], 'unchecked')
                self.assertTrue(lab['basis'] and lab['why'])

    def test_unknown_site_value_is_refused(self):
        for kind, word in (('ruler', 'guess'), ('ruler', None), ('nope', 'structured'), ('_doc', 'x'), ('lead', 'likely'),
                           ('ruler', ['structured']), ('ruler', {'a': 1})):
            with self.subTest(kind=kind, word=word), self.assertRaises(labels.UnknownLabel):
                labels.site_label(kind, word)


class Deploy(unittest.TestCase):
    def test_image_carries_every_local_module_the_server_imports(self):
        import ast
        local = {p.stem for p in ROOT.glob('*.py')}
        copied = set()
        for line in (ROOT / 'Dockerfile').read_text(encoding='utf-8').splitlines():
            parts = line.split()
            if parts[:1] == ['COPY']:
                copied.update(Path(x).stem for x in parts[1:-1] if x.endswith('.py'))
        todo, seen = ['server'], set()
        while todo:
            mod = todo.pop()
            if mod in seen:
                continue
            seen.add(mod)
            tree = ast.parse((ROOT / f'{mod}.py').read_text(encoding='utf-8'))
            for node in ast.walk(tree):
                names = [a.name for a in node.names] if isinstance(node, ast.Import) else \
                    [node.module] if isinstance(node, ast.ImportFrom) and node.module else []
                todo += [n.split('.')[0] for n in names if n.split('.')[0] in local]
        self.assertFalse(seen - copied, f'Dockerfile does not copy {sorted(seen - copied)}')


class EveryRecord(unittest.TestCase):
    def test_every_record_has_exactly_one_known_label(self):
        rows = list(report.records())  # raises on any value without a rule, or a stale atlas label
        self.assertGreater(len(rows), 10000)
        kinds = {kind for kind, _, _ in rows}
        self.assertEqual(kinds, {'ruler', 'capital', 'polity', 'site', 'invention', 'culture', 'homeland', 'lead',
                                 'atlas polity', 'atlas ruler', 'atlas capital', 'atlas governance'})
        for kind, rid, lab in rows:
            self.assertIn(lab['key'], labels.KEYS, (kind, rid))
            self.assertEqual(lab['name'], labels.NAMES[lab['key']])

    def test_atlas_chunks_carry_source_tiers(self):
        for path in sorted((ROOT / 'public' / 'atlas' / 'p').glob('*.json')):
            chunk = json.loads(path.read_text(encoding='utf-8'))
            for sid, src in chunk['sources'].items():
                self.assertIn('tier', src, f'{path.name}: {sid}')
                self.assertIn('consulted', src, f'{path.name}: {sid}')

    def test_server_cards_carry_labels(self):
        import rulers_db
        db = rulers_db.lookup('Safavid Empire', 1600)
        self.assertIsNotNone(db)
        self.assertEqual(db['label']['key'], 'unchecked')
        self.assertTrue(db['rulers'])
        for r in db['rulers'] + db['capital_records'] + db['dynasty_list']:
            self.assertIn(r['label']['key'], labels.KEYS)


class Display(unittest.TestCase):
    """The site shows the label, from the same vocabulary, with its own legend section."""

    INDEX = (ROOT / 'public' / 'index.html').read_text(encoding='utf-8')
    ABOUT = (ROOT / 'public' / 'about.html').read_text(encoding='utf-8')
    ATLAS_CARD = (ROOT / 'public' / 'atlas-card.js').read_text(encoding='utf-8')

    def test_vocabulary_loaded_from_one_file(self):
        self.assertIn("fetch('data/labels.json')", self.INDEX)

    def test_every_label_has_a_style_and_a_legend_entry(self):
        legend = self.ABOUT[self.ABOUT.index('id="labels"'):]
        legend = legend[:legend.index('</ul>')]
        for entry in SPEC['labels']:
            self.assertIn('.clab-%s{' % entry['key'], self.INDEX, entry['key'])
            self.assertIn('.clab-%s{' % entry['key'], self.ABOUT, entry['key'])
            self.assertIn('clab-%s">%s</span> %s' % (entry['key'], entry['name'], entry['meaning']), legend, entry['key'])

    def test_chip_class_does_not_clash_with_the_map_labels(self):
        # .lbl styles the country names on the globe; the confidence chip must not reuse it.
        self.assertEqual(self.INDEX.count('.lbl{'), 1)
        self.assertNotIn('class="lbl ', self.INDEX)
        self.assertNotIn('lbl lbl-', self.ATLAS_CARD)

    def test_legend_is_its_own_section(self):
        self.assertIn('id="marks"', self.ABOUT)
        self.assertIn('href="about.html"', self.INDEX)

    def test_cards_use_the_label(self):
        for needle in ("lab(r.label)", "lab(c.label)", "siteLab('site'", "siteLab('invention'",
                       "siteLab('lead'", "siteLab('homeland'", "siteLab('capital','wikidata-live')"):
            self.assertIn(needle, self.INDEX, needle)
        self.assertIn('rec.label', self.ATLAS_CARD)
        self.assertNotIn('chip(r.confidence)', self.ATLAS_CARD)

    def test_site_kinds_shown_on_cards_exist_in_the_spec(self):
        for kind in ('site', 'invention', 'lead'):
            self.assertIn(kind, SPEC['site'])


if __name__ == '__main__':
    unittest.main()
