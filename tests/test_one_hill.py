"""One Hill is not on the site yet, so tests/test_places.py does not see it. This holds it to the same rules. Run:
python3 -m unittest -v tests/test_one_hill.py"""
import json
import os
import re
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_places as rules  # noqa: E402

SLUG = 'one-hill'
SAME = {'PlaceFiles': ['test_every_place_file_keeps_the_rules'],
        'Models': ['test_models_were_built_from_these_files', 'test_every_corner_has_a_place', 'test_one_phase_opens_light', 'test_lines_on_the_ground', 'test_voices',
                   'test_the_spoken_guide_says_what_the_page_shows', 'test_every_shape_names_its_element', 'test_the_guided_path_can_be_walked']}


class OneHill(unittest.TestCase):
    def test_the_rules_of_every_place(self):
        with mock.patch.object(rules.places3d, 'SLUGS', [SLUG]):
            for case, names in SAME.items():
                for name in names:
                    with self.subTest(name):
                        getattr(getattr(rules, case)(name), name)()

    def test_it_stays_off_the_site_until_it_is_ready(self):
        """Never one age alone: it goes on the map when the ages of all three faiths are in it and have been read by them."""
        self.assertNotIn(SLUG, rules.places3d.SLUGS)
        self.assertIsNone(rules.places3d.route(f'/place/{SLUG}/3d/'))

    def test_every_stop_is_spoken_of_with_the_piece_in_place(self):
        p = rules.load(SLUG)
        for phase, stops in p['path'].items():
            for s in stops:
                self.assertTrue(s['know'] and s['shows'], (phase, s['title']))

    def test_twenty_one_are_sent_away(self):
        """Letter 288 counts twenty-one young women. Whoever changes the people on the path keeps to the letter."""
        crew = next(c for c in rules.load(SLUG)['crews'] if c['name'] == 'letters')
        self.assertEqual(sum(w[0] in ('maid', 'sister', 'cousin', 'friend') for w in crew['who']), 21)

    def test_nobody_whom_a_faith_holds_holy_is_shown(self):
        """David is spoken of and never drawn: the place says so, and no figure of any company carries his name."""
        p = rules.load(SLUG)
        self.assertIn('King David', [n['name'] for n in p['not_shown']])
        self.assertFalse([w[0] for c in p['crews'] for w in c['who'] if w[0].lower() in ('david', 'dawud', 'solomon', 'sulayman', 'king')])
        self.assertTrue(any('Solomon' in n['name'] for n in p['not_shown']))

    def test_what_is_argued_about_the_time_of_david_can_be_switched(self):
        e = {x['id']: x for x in rules.load(SLUG)['elements']}
        for i in ('stepped-stones', 'great-house', 'spring-tower'):
            self.assertGreater(len(e[i]['readings']), 1, i)

    def test_the_first_temple_can_be_switched_off_whole(self):
        """Not one stone of it was found. Whoever doubts it can take it away, and then nothing of it stays behind."""
        e = {x['id']: x for x in rules.load(SLUG)['elements']}
        self.assertGreater(len(e['first-temple']['readings']), 1)
        for i in ('temple-inside', 'temple-court', 'kings-yard', 'temple-keepers'):
            self.assertEqual(e[i].get('follows'), 'first-temple', i)

    def test_the_end_of_the_first_temple_shows_no_dead_and_no_prophet(self):
        """The same streets before and after the fire. The dead are spoken of, never drawn, and so is Jeremiah."""
        p = rules.load(SLUG)
        names = ' '.join(n['name'] + ' ' + n.get('text', n.get('why', '')) for n in p['not_shown']).lower()
        self.assertIn('jeremiah', names)
        self.assertIn('dead', names)
        self.assertLessEqual({w[0] for c in p['crews'] if c['name'] == 'babylon' for w in c['who']}, {'writer', 'lady', 'steward', 'watchman', 'kushite', 'vinedresser', 'boy', 'widow'})

    def test_the_return_keeps_its_arguments_open(self):
        """Whose wall it is can be switched, both voices about the foreign wives are read at one stop, and no one named in the books is drawn."""
        p = rules.load(SLUG)
        e = {x['id']: x for x in p['elements']}
        self.assertEqual({r['id'] for r in e['mended-wall']['readings']}, {'ridge', 'open'})
        gate = p['path']['return'][1]['text']
        self.assertIn('send them away', gate)
        self.assertIn('house of prayer for all people', gate)
        self.assertLessEqual({w[0] for c in p['crews'] if c['name'] == 'return' for w in c['who']}, {'stranger', 'child', 'envoy', 'priest', 'fishwife', 'debtor', 'daughter', 'lender'})

    def test_the_feast_of_lights_tells_every_side(self):
        """The fortress can stand elsewhere, the winners' own violence is told, the oil is told as a story people keep, and Judas is not drawn."""
        p = rules.load(SLUG)
        e = {x['id']: x for x in p['elements']}
        self.assertEqual({r['id'] for r in e['acra']['readings']}, {'by-the-ditch', 'elsewhere'})
        text = [s['text'] for s in p['path']['lights']]
        for i, words in ((3, 'The winners wrote the books'), (3, 'other mothers waited'), (4, 'families tell to this day'), (4, 'written down centuries later'), (6, 'struck such people down'), (7, 'burned the holy place of their neighbours')):
            self.assertIn(words, text[i])
        self.assertIn('six times', ' '.join(e['girls-gold']['assumed']))
        self.assertTrue(any('Judas' in n['name'] for n in p['not_shown']))
        self.assertLessEqual({w[0] for c in p['crews'] if c['name'] == 'lights' for w in c['who']}, {'lampgirl', 'slinger', 'oldpriest', 'gatewoman', 'soldier', 'cityman', 'ancient', 'ancient2'})

    def test_herods_temple_is_told_fairly(self):
        """Jesus is told in the words of the texts and never drawn, Rome's governor puts him to death, the place of the house stays argued, and peace has its stops."""
        p = rules.load(SLUG)
        e = {x['id']: x for x in p['elements']}
        self.assertEqual([r['text'].split(':')[0] for r in e['herod-temple']['readings']], ['The rock under the inmost room', 'The rock under the altar', 'Further to the south-east'])
        text = [s['text'] for s in p['path']['herod']]
        for i, words in ((1, 'do not do to your neighbour'), (2, 'a sacrifice for the emperor and the people of Rome'), (3, 'Others hear anger'), (4, 'Nothing at all'), (5, 'took the images away'), (6, 'He was a Jew, among his own people'), (6, 'argued to this day'), (7, 'Pilate had Jesus nailed to a cross'), (7, 'Muslims honour him')):
            self.assertIn(words, text[i])
        self.assertTrue(any('Jesus' in n['name'] for n in p['not_shown']))
        self.assertLessEqual({w[0] for c in p['crews'] if c['name'] == 'herod' for w in c['who']}, {'widow', 'teacher', 'easterner', 'egyptian', 'galilean', 'boy', 'changer', 'priest', 'soldier'})

    def test_the_fire_of_seventy_is_told_fairly(self):
        """Who burned the house and how many died stay argued, no people is judged by a stone, the dead and the teachers are not drawn, and peace has the last word."""
        p = rules.load(SLUG)
        e = {x['id']: x for x in p['elements']}
        for i in ('fallen-stones', 'legion-camp'):
            self.assertEqual(len(e[i]['readings']), 2, i)
        text = [s['text'] for s in p['path']['ashes']]
        for i, words in ((0, 'We will show you no one dying'), (1, 'he owed Titus his life'), (2, 'Titus wanted it gone'), (2, 'Scholars still argue'), (3, 'Scholars today say perhaps twenty or thirty thousand'), (3, 'he is not Jesus of Nazareth'), (3, 'Each of them had a name'), (4, 'Those under seventeen were sold'), (5, 'an earthquake did it'), (5, 'A stone in a street says nothing of the kind'), (6, 'We have left her place empty'), (7, 'deeds of loving kindness'), (7, 'nobody is shouting')):
            self.assertIn(words, text[i])
        hidden = ' '.join(n['name'] + ' ' + n.get('text', n.get('why', '')) for n in p['not_shown'])
        for name in ('70', 'Yohanan', 'Joshua'):
            self.assertIn(name, hidden)
        self.assertLessEqual({w[0] for c in p['crews'] if c['name'] == 'ashes' for w in c['who']}, {'spearman', 'cloaked', 'digger', 'elder', 'younger', 'mother', 'girl', 'grandmother'})

    def test_aelia_keeps_its_quarrel_open(self):
        """A temple on the hill or only statues can be switched, the war is not hidden, the ban is said to be argued, and the town has people who live in peace."""
        p = rules.load(SLUG)
        e = {x['id']: x for x in p['elements']}
        self.assertEqual({r['id'] for r in e['hill-marks']['readings']}, {'statues', 'temple'})
        self.assertEqual(len(e['tenth-camp']['readings']), 2)
        text = [s['text'] for s in p['path']['aelia']]
        for i, words in ((1, 'may rest quietly'), (4, 'We do not know'), (5, 'one of the great quarrels about this hill'), (5, 'Not one agreed stone of it was ever found'), (6, 'old men and old women would sit again'), (6, 'Rome killed him, for teaching'), (7, 'How strictly that was kept, and for how long, is argued'), (7, 'That is also a way of building')):
            self.assertIn(words, text[i])
        self.assertTrue(any('Akiva' in n['name'] for n in p['not_shown']))
        self.assertLessEqual({w[0] for c in p['crews'] if c['name'] == 'aelia' for w in c['who']}, {'ionice', 'player', 'watcher', 'baker', 'mother', 'boy', 'mason', 'veteran'})

    def test_the_feast_shows_joy_and_does_not_look_away(self):
        """Beliefs are told as beliefs, the grief on the hill gets its own stop, doubts about the tomb and the chiselled line are said, and no holy figure and no mourner is shown."""
        p = rules.load(SLUG)
        text = [s['text'] for s in p['path']['feast']]
        for i, words in ((0, 'Christians, long a hunted few'), (1, 'sold curtains and silver'), (2, 'Christians hold that the Romans put Jesus to death'), (3, 'Christians believe'), (3, 'No one can prove it'), (4, 'nobody left outside'), (4, 'murder, and hatred among Christians themselves'), (5, 'He does not write it with pity. We should'), (5, 'That is love too'), (6, 'We do not know whose hand it was'), (7, 'looks down on the grief of others'), (7, 'wash their feet, and ask for nothing')):
            self.assertIn(words, text[i])
        hidden = ' '.join(n['name'] for n in p['not_shown'])
        for name in ('Jesus', 'day of mourning', 'fire of 363'):
            self.assertIn(name, hidden)
        self.assertLessEqual({w[0] for c in p['crews'] if c['name'] == 'feast' for w in c['who']}, {'egeria', 'deacon', 'singer', 'singer2', 'interpreter', 'monk', 'needy', 'pilgrim'})

    def test_when_umar_comes_every_memory_is_told(self):
        """Three memories of who knew the rock, one side's voice named as such, the price of the promise, stories called stories, and no holy figure shown."""
        p = rules.load(SLUG)
        text = [s['text'] for s in p['path']['umar']]
        for i, words in ((0, 'the people asked for an oath'), (1, 'No one can check that number'), (1, 'That is one side’s voice, in grief'), (1, 'Jews were killed, and driven out'), (2, 'How much of it is his own wording is argued'), (2, 'And it had a price'), (2, 'And a story, written down much later'), (4, 'Jews came to help'), (4, 'it was the bishop who showed it'), (4, 'an Armenian'), (4, 'Three memories, one rock'), (5, 'A story tells of an argument'), (6, 'Other books say the opposite'), (7, 'It was not a good end for everyone'), (7, 'That is what a kept promise looks like')):
            self.assertIn(words, text[i])
        hidden = ' '.join(n['name'] for n in p['not_shown'])
        for name in ('Umar', 'Sophronius', '614'):
            self.assertIn(name, hidden)
        self.assertLessEqual({w[0] for c in p['crews'] if c['name'] == 'umar' for w in c['who']}, {'keeper', 'carrier', 'tribesman', 'elder', 'mother', 'girl', 'clerk', 'carpenter'})

    def test_the_dome_is_told_with_what_is_argued(self):
        """Why it was built is told two ways, the changed name and the wall's silence on the Night Journey are said, late stories are called so, and no honoured person is shown."""
        p = rules.load(SLUG)
        text = [s['text'] for s in p['path']['dome']]
        for i, words in ((0, 'the only one that still stands'), (1, 'people still argue'), (1, 'written down centuries later'), (2, 'An old book tells how'), (3, 'forgot to change the year'), (4, 'Jews tell that the world began at this rock'), (4, 'the Prophet Muhammad rose from here to heaven'), (4, 'says nothing about that night'), (4, 'That is argued'), (5, 'For a Christian that is a hard sentence'), (5, 'to keep pilgrims from Mecca'), (5, 'feared that they would dazzle'), (6, 'Jews made the glass for the lamps'), (6, 'Christians wove the mats'), (7, 'the holiest house of his own faith was hit'), (7, 'That is why we tell you of both')):
            self.assertIn(words, text[i])
        hidden = ' '.join(n['name'] for n in p['not_shown'])
        for name in ('Abd al-Malik', 'siege of Mecca'):
            self.assertIn(name, hidden)
        self.assertLessEqual({w[0] for c in p['crews'] if c['name'] == 'dome' for w in c['who']}, {'perfumer', 'accountant', 'mosaicist', 'lampmaker', 'matweaver', 'doorkeeper', 'visitor', 'boy'})
        writing = next(e for e in p['elements'] if e['id'] == 'dome-writing')
        self.assertTrue(any('al-Mamun' in a for a in writing['assumed']))

    def test_the_age_of_falling_and_mending_is_told_fairly(self):
        """Motives are said to be argued, a false charge is named as false, the rebuilding has its place beside the order, and the traveller is never shown."""
        p = rules.load(SLUG)
        text = [s['text'] for s in p['path']['traveller']]
        for i, words in ((0, 'we know from him'), (1, 'the church and the synagogue'), (2, 'this house is our guess'), (2, 'Muslims, Christians and Jews'), (3, 'Why he did it is still argued'), (3, 'Synagogues were destroyed as well'), (3, 'It was not true, and Jews were attacked for it'), (3, 'let the Christians come back'), (4, 'Within two years'), (5, 'He had heard that'), (6, 'of each faith, side by side'), (6, 'But I heard nothing'), (7, 'He would not'), (7, 'We know it from letters')):
            self.assertIn(words, text[i])
        hidden = ' '.join(n['name'] for n in p['not_shown'])
        for name in ('Nasir Khusraw', 'al-Hakim', 'Solomon ben Judah', 'being torn down'):
            self.assertIn(name, hidden)
        self.assertLessEqual({w[0] for c in p['crews'] if c['name'] == 'traveller' for w in c['who']}, {'measurer', 'doctor', 'sister', 'mason', 'glasscleaner', 'student', 'girl', 'pilgrim'})

    def test_the_age_of_the_knights_and_saladin_is_told_fairly(self):
        """Both conquests, both prices and both mercies have their place; numbers are said to be argued; rulers and lords are never shown."""
        p = rules.load(SLUG)
        text = [s['text'] for s in p['path']['ransom']]
        for i, words in ((0, 'Some cried for joy, he says, and some for pain'), (1, 'For another, it is being taken away'), (2, 'In the morning they were killed'), (2, 'Jews died too'), (2, 'had sworn to take the city in the same way'), (3, 'writes that they were his friends'), (4, 'have become people of the East'), (5, 'Muslims and Jews were cared for here as well'), (6, 'Christians believe'), (6, 'The doors were opened again'), (7, 'would be a slave'), (7, 'eleven thousand or more were led away'), (7, 'Jews were called home')):
            self.assertIn(words, text[i])
        self.assertIn('All numbers are argued', p['path']['ransom'][2]['know'])
        hidden = ' '.join(n['name'] for n in p['not_shown'])
        for name in ('Saladin', 'Balian', 'Usama', 'July 1099'):
            self.assertIn(name, hidden)
        self.assertLessEqual({w[0] for c in p['crews'] if c['name'] == 'ransom' for w in c['who']}, {'washer', 'carver', 'cook', 'brother', 'mother', 'child', 'oldman', 'keeper'})

    def test_the_writing_in_the_dome_has_all_its_letters(self):
        """Eight sides on each face, every letter with a shape, and no side wider or emptier than its wall allows."""
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'places', SLUG, 'writing.json'), encoding='utf-8') as fh:
            w = json.load(fh)
        for face in ('inner', 'outer'):
            self.assertEqual(len(w[face]), 8)
            for side in w[face]:
                self.assertGreater(len(side['at']), 40)
                self.assertTrue(all(g in w['forms'] for g, _, _ in side['at']))
                self.assertTrue(25 < side['wide'] < 60)

    def test_the_line_of_isaiah_runs_from_right_to_left(self):
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'places', SLUG, 'feast.mjs'), encoding='utf-8') as fh:
            self.assertIn('וראיתם', fh.read().replace(' ', ''))

    def test_the_stone_of_the_trumpets_and_the_weight_are_written_as_they_were_found(self):
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'places', SLUG, 'ashes.mjs'), encoding='utf-8') as fh:
            text = fh.read()
        for line in ('לבית התקיעה להכ', 'קתרס'):
            self.assertIn(line, text)

    def test_the_warning_stone_is_written_as_it_was_found(self):
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'places', SLUG, 'herod.mjs'), encoding='utf-8') as fh:
            text = fh.read()
        for line in ('ΜΗΘΕΝΑΑΛΛΟΓΕΝΗΕΙΣΠΟ', 'ΡΕΥΕΣΘΑΙΕΝΤΟΣΤΟΥΠΕ', 'ΡΙΤΟΙΕΡΟΝΤΡΥΦΑΚΤΟΥΚΑΙ', 'ΠΕΡΙΒΟΛΟΥΟΣΔΑΝΛΗ', 'ΦΘΗΕΑΥΤΩΙΑΙΤΙΟΣΕΣ', 'ΤΑΙΔΙΑΤΟΕΞΑΚΟΛΟΥ', 'ΘΕΙΝΘΑΝΑΤΟΝ'):
            self.assertIn(line, text)

    def test_the_quiet_years_are_told_with_what_they_did_not_heal(self):
        p = rules.load(SLUG)
        text = [s['text'] for s in p['path']['mamluk']]
        self.assertIn('only Muslims may enter the sanctuary', text[1])
        self.assertIn('like so many boys here', text[2])
        for line in ('people ate grass', 'Both are true'):
            self.assertIn(line, text[3])
        for line in ('Muslims, old men', 'mocked and beaten', 'most delightful of prisons'):
            self.assertIn(line, text[4])
        for line in ('a crowd tore this house down', 'Sultan Qaytbay, a Muslim, gave the order: build it up again', 'Hear, O Israel'):
            self.assertIn(line, text[5])
        for line in ('shared Jerusalem without a battle', 'Three hundred, it is said, reached the sea'):
            self.assertIn(line, text[6])
        self.assertIn('argued', p['path']['mamluk'][6]['know'])
        self.assertIn('a pool of quiet water', text[7])
        self.assertLessEqual({w[0] for c in p['crews'] if c['name'] == 'mamluk' for w in c['who']}, {'carrier', 'mason', 'merchant', 'doorkeeper', 'pilgrim', 'widow', 'girl', 'reader', 'guide'})

    def test_the_last_walk_gives_every_faith_its_prayer_and_says_why_it_ends(self):
        p = rules.load(SLUG)
        text = [s['text'] for s in p['path']['rain']]
        for line in ('walked barefoot', 'The Jews fasted, and the Christians prayed', 'come and pray here', 'it began to rain'):
            self.assertIn(line, text[2])
        for line in ('pay three hundred pounds', 'they were refused', 'A Muslim friend came at night', 'together with the Muslims'):
            self.assertIn(line, text[3])
        self.assertIn('without regard to their religion', text[4])
        for line in ('unless they all agree', 'Two Muslim families hold the key'):
            self.assertIn(line, text[5])
        for line in ('burned the place', 'A house called Ruin, full of light'):
            self.assertIn(line, text[6])
        self.assertIn('people who remember what came next are still among us', text[7])
        self.assertIsNone(p['phases'][-1]['to'])
        self.assertLessEqual({w[0] for c in p['crews'] if c['name'] in ('rain', 'hearth') for w in c['who']}, {'sapper', 'rodman', 'photographer', 'carrier', 'keeper', 'girl', 'woman', 'oldman', 'cook', 'child', 'doorkeeper', 'reader'})

    def test_the_deep_past_says_what_is_not_known(self):
        """Three scenes before 7000 BCE. Two of them are not on the hill, and what was not found there is said as plainly as what was."""
        p = rules.load(SLUG)
        self.assertEqual([x['id'] for x in p['phases'][:4]], ['sea', 'flint', 'motza', 'hill'])
        self.assertEqual(p['opens'], 'sea')
        self.assertIsNone(p['phases'][0]['from'])
        for a, b in zip(p['phases'], p['phases'][1:]):
            self.assertEqual(a['to'] + 1, b['from'], (a['id'], b['id']))
        flint, motza = ([s['text'] for s in p['path'][i]] for i in ('flint', 'motza'))
        for line in ('four kilometres from our hill', 'give or take many thousands'):
            self.assertIn(line, flint[0])
        self.assertIn('What you see is our picture', flint[2])
        self.assertIn('No bone of a person of that time has been found in Jerusalem', flint[3])
        self.assertIn('a round guess', flint[4])
        self.assertIn('We do not show them', motza[4])
        for line in ('nothing of their time has been found', 'we may not say that it was not'):
            self.assertIn(line, motza[5])
        known = {e['id']: e for e in p['elements']}
        for i in ('flint-people', 'motza-people', 'camp-fire', 'motza-grave'):
            self.assertEqual(known[i]['evidence'], 'illustration', i)

    def test_the_guide_leads_through_every_age(self):
        p = rules.load(SLUG)
        self.assertEqual(p['story'], [x['id'] for x in p['phases']])

    def test_the_record_since_1865_uses_the_same_words_for_everyone(self):
        """After the last walk: a dated record. Every entry has a source and a label we can stand behind; no side's own word for a killing; quiet days stand among the hard ones."""
        place, rec = rules.load(SLUG, 'place.json'), rules.load(SLUG, 'record.json')
        self.assertEqual(place['record']['after'], place['phases'][-1]['id'])
        L = rec['entries']
        self.assertGreater(len(L), 30)
        years = [int(re.search(r'\d{4}', e['when'])[0]) for e in L if re.search(r'\d{4}', e['when'])]
        self.assertEqual(years, sorted(years))
        for e in L:
            self.assertTrue(e['sources'] and all(s['url'].startswith('https://') and s['says'] for s in e['sources']), e['title'])
            checked = any(rules.labels.is_checking_source(s['tier'], 'yes') for s in e['sources'])
            self.assertIn(e['label'], rules.labels.KEYS)
            self.assertFalse(e['label'] == 'confirmed' and not checked, e['title'])
            self.assertLess(len(e['text']), 560, e['title'])
        words = ' '.join(e['title'] + ' ' + e['text'] for e in L) + ' '.join(rec['intro'])
        self.assertNotRegex(words.lower(), r'terroris|massacre|martyr|liberat|slaughter|butcher|genocid|pogrom|savage|barbar|heroic')
        self.assertGreaterEqual(sum(1 for e in L if e.get('quiet')), 10)
        self.assertTrue(L[0].get('quiet') and L[-1].get('quiet'))
        by = {e['title']: e['text'] for e in L}
        for title, both in {'A quarrel at the Wall': ('133 Jews', '116 Arabs'), 'A village and a convoy': ('107 people of the Arab village', '78 Jews'), 'The city is cut in two': ('Arabs of western Jerusalem', 'all its Jews'),
                            'The second uprising': ('Palestinians', '1,000 Israelis'), 'The attack and the war': ('1,200 people', '75,000 Palestinians')}.items():
            for part in both:
                self.assertIn(part, by[title])

    def test_today_ends_on_the_question(self):
        today = rules.load(SLUG, 'record.json')['today']
        self.assertEqual(today['ask'], 'What do we want to draw?')
        self.assertIn('the brush is in our hands', today['text'][-1])
        self.assertIn('not sent or kept', today['hint'])
        with open(os.path.join(rules.PLACES, '..', 'places', 'record.mjs'), encoding='utf-8') as fh:
            self.assertNotRegex(fh.read(), r'fetch\(|localStorage|sendBeacon|XMLHttp|toDataURL')  # what is drawn goes nowhere

    def test_every_age_since_the_temple_stands_once_on_the_same_spot(self):
        p = rules.load(SLUG)
        for i in ('temple', 'city', 'fallen', 'return', 'lights', 'herod', 'ashes', 'aelia', 'feast', 'umar', 'dome', 'traveller', 'ransom', 'mamluk', 'rain'):
            self.assertIn([11, -19.5], [s['at'] for s in p['path'][i]], i)
        for a, b in zip(p['phases'][-3:], p['phases'][-2:]):
            self.assertEqual(a['to'] + 1, b['from'])

    def test_poles_and_beams_stand_right_side_out(self):
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'places', SLUG, 'site.json'), encoding='utf-8') as fh:
            self.assertTrue(json.load(fh)['solid'])


if __name__ == '__main__':
    unittest.main()
