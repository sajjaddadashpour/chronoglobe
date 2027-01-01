"""3D places: the rules for a place file, that the models match it, and the pages. Run:
python3 -m unittest -v tests/test_places.py (stdlib only; the walking check needs Node and is skipped without it)."""
import gzip
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tools', 'places'))
import cite  # noqa: E402
import guide  # noqa: E402
import labels  # noqa: E402
import places3d  # noqa: E402
import speech  # noqa: E402

PLACES = os.path.join(ROOT, 'public', 'places')
ALLOWED = {'survives': {'confirmed', 'debated', 'unchecked'}, 'excavated': {'confirmed', 'debated', 'unchecked'},
           'reconstructed': {'debated', 'unchecked'}, 'disagree': {'debated'}, 'illustration': {'unconfirmed-lead'}}
STATES = {'absent', 'started', 'standing', 'ruin'}


def problems(p):
    """Everything wrong with a place file, as a list of sentences."""
    out, src = [], {s['id']: s for s in p['sources']}
    phases = [x['id'] for x in p['phases']]
    for a, b in zip(p['phases'], p['phases'][1:]):
        if b['from'] != (a['to'] + 1 or 1):
            out.append(f'phases {a["id"]} and {b["id"]} leave a gap or overlap')
    if p['phases'][0]['from'] is not None or p['phases'][-1]['to'] is not None:
        out.append('the phases do not cover every year')
    for x in p['phases']:
        a, points = x['start'].get('above'), lambda v: isinstance(v, list) and len(v) == 3 and all(isinstance(q, (int, float)) for q in v)
        if a is not None and not (points(a.get('from')) and points(a.get('look')) and points(a.get('over', a['look'])) and a['from'][2] > a['look'][2] and 4 <= a.get('secs', 11) <= 20):
            out.append(f'phase {x["id"]}: the opening flight needs from, look (x, y, z; from the higher one) and 4 to 20 secs')
    for ph, stops in p['path'].items():
        for x in stops:
            way = x.get('by')
            if way is not None and not (x.get('above') and way and all(isinstance(v, list) and len(v) == 3 and all(isinstance(q, (int, float)) for q in v) for v in way) and 4 <= x.get('secs', 9) <= 20):
                out.append(f'path {ph}, {x["title"]}: a way through the air (by) needs above, points x, y, z and 4 to 20 secs')
    if 'opens' in p and not p['path'].get(p['opens']):
        out.append('opens must name a time with a guided path')
    ids = [e['id'] for e in p['elements']]
    if len(ids) != len(set(ids)):
        out.append('two elements share an id')
    for e in p['elements']:
        i = e['id']
        if not e.get('sources'):
            out.append(f'{i}: no source')
        if e.get('label') not in labels.KEYS:
            out.append(f'{i}: no known label')
        elif e['label'] not in ALLOWED.get(e.get('evidence'), ()):
            out.append(f'{i}: {e["label"]} is not allowed for evidence {e.get("evidence")}')
        cited = [src.get(s['id']) for s in e.get('sources', [])]
        if None in cited or any(not s.get('says') for s in e.get('sources', [])):
            out.append(f'{i}: a source is unknown or says nothing')
        if any(s and s['opened'] == 'no' for s in cited):
            out.append(f'{i}: rests on a source nobody opened')
        if e.get('label') == 'confirmed' and not any(s and labels.is_checking_source(s['tier'], s['opened']) for s in cited):
            out.append(f'{i}: confirmed without an opened scholarly, primary or reference source')
        if e.get('evidence') == 'reconstructed' and e.get('dates') != 'reconstructed':
            out.append(f'{i}: reconstructed but does not say so in dates')
        r = e.get('readings', [])
        if (e.get('evidence') == 'disagree' and len(r) < 2) or any(not x.get('sources') or set(x['sources']) - set(src) for x in r):
            out.append(f'{i}: readings missing or unsourced')
        if set(e['phases']) != set(phases) or set(e['phases'].values()) - STATES:
            out.append(f'{i}: a phase has no state')
    for ph, stops in p['path'].items():
        for s in stops:
            for x in s['elements']:
                if x not in ids or next(e for e in p['elements'] if e['id'] == x)['phases'][ph] == 'absent':
                    out.append(f'path {ph}: {s["title"]} names {x}, which is not there')
    for r in p.get('roads', []):
        walk = r['lead'] + [r['hub']] + [s for w in r['ways'] for s in w['stops']]
        for x in walk + r['hub']['asks'] + [{**q, 'sources': q.get('sources') or r['peoples_sources']} for q in r.get('peoples', [])]:
            name, cited = x.get('title') or x.get('ask') or x['name'], [src.get(s['id']) for s in x.get('sources', [])]
            if not cited or None in cited or any(s['opened'] == 'no' for s in cited):
                out.append(f'road {r["id"]}: {name} has no opened source')
            elif x.get('label') not in labels.KEYS or (x['label'] == 'confirmed' and not any(labels.is_checking_source(s['tier'], s['opened']) for s in cited)):
                out.append(f'road {r["id"]}: {name} has no label its sources can carry')
        for s in walk:
            for x in s['elements']:
                if x not in ids or next(e for e in p['elements'] if e['id'] == x)['phases'][s.get('phase') or r['phase']] == 'absent':
                    out.append(f'road {r["id"]}: {s["title"]} names {x}, which is not there')
    for f in p.get('finds', []):
        m = f.get('museum')
        if not f.get('sources') or any(x['id'] not in src or src[x['id']]['opened'] == 'no' for x in f['sources']):
            out.append(f'find {f["id"]}: no opened source')
        elif 'label' in f and (f['label'] not in labels.KEYS or (f['label'] == 'confirmed' and not any(labels.is_checking_source(src[x['id']]['tier'], 'yes') for x in f['sources']))):
            out.append(f'find {f["id"]}: no label its sources can carry')
        if not (f.get('lines') or m) or set(f['phases']) - set(phases):
            out.append(f'find {f["id"]}: nothing to show, or an unknown phase')
        if m and (set(m) - {'number'} != {'what', 'date', 'holder', 'credit', 'rights', 'url', 'image', 'alt'} or not all(m.values()) or not re.search(r'public domain|CC0|CC BY(-SA)? \d', m['rights'])):
            out.append(f'find {f["id"]}: say whose it is, and show only free pictures')
    return out


def tunes(p):
    m = p.get('music') or []
    return m if isinstance(m, list) else [m]


def load(slug, name='place.json'):
    with open(os.path.join(PLACES, slug, name), encoding='utf-8') as fh:
        return json.load(fh)


class PlaceFiles(unittest.TestCase):
    def test_every_place_file_keeps_the_rules(self):
        for s in places3d.SLUGS:
            self.assertEqual(problems(load(s)), [], s)

    def test_the_rules_catch_mistakes(self):
        def broken(change):
            p = load('persepolis')
            change({e['id']: e for e in p['elements']}, p)
            return ' '.join(problems(p))
        self.assertIn('no source', broken(lambda e, p: e['terrace'].update(sources=[])))
        self.assertIn('no known label', broken(lambda e, p: e['terrace'].pop('label')))
        self.assertIn('not allowed', broken(lambda e, p: e['apadana-roof'].update(label='confirmed')))
        self.assertIn('nobody opened', broken(lambda e, p: e['terrace']['sources'].append({'id': 'unread', 'says': 'x'}) or p['sources'].append({'id': 'unread', 'tier': 'scholarly', 'opened': 'no'})))
        self.assertIn('confirmed without', broken(lambda e, p: e['terrace'].update(sources=[{'id': 'livius', 'says': 'x'}])))
        self.assertIn('no opened source', broken(lambda e, p: p['finds'][0].update(sources=[])))
        self.assertIn('free pictures', broken(lambda e, p: p['finds'][2]['museum'].update(rights='')))
        self.assertIn('opens must name', broken(lambda e, p: p.update(opens='nowhere')))
        self.assertIn('opening flight', broken(lambda e, p: p['phases'][1]['start'].update(above={'from': [0, 0, 300], 'look': [0, 0]})))
        self.assertIn('through the air', broken(lambda e, p: next(iter(p['path'].values()))[1].update(above=70, by=[[0, 0]])))
        self.assertIn('gap', broken(lambda e, p: p['phases'][1].update(to=-480)))

    def test_site_card_exists(self):
        with open(os.path.join(ROOT, 'public', 'data', 'sites.json'), encoding='utf-8') as fh:
            titles = {s['title'] for s in json.load(fh)}
        for p in places3d.INDEX:
            self.assertIn(p['site'], titles)


class Models(unittest.TestCase):
    def test_skies(self):
        """One sky is fetched with a place: every kind has all heights of the sun, small enough to come on top of the place's own files."""
        folder = os.path.join(PLACES, 'surfaces', 'skies')
        with open(os.path.join(PLACES, 'sky.mjs'), encoding='utf-8') as fh:
            suns = re.search(r'SUNS = \[([^\]]+)\]', fh.read()).group(1).replace(' ', '').split(',')
        kinds = {'fair'}
        for s in places3d.SLUGS:
            L = load(s, 'light.json')
            for view in [L.get('view') or {}] + [(ph.get('hour') or {}).get('view') or {} for ph in (L.get('phases') or {}).values()]:
                kinds.add((view.get('sky') or {}).get('kind', 'fair'))
        for kind in kinds:
            for sun in suns:
                self.assertLess(os.path.getsize(os.path.join(folder, f'{kind}-{sun}.webp')), 270e3, 'run python3 tools/places/skies.py')
                self.assertLess(os.path.getsize(os.path.join(folder, 'small', f'{kind}-{sun}.webp')), 100e3)

    def test_models_were_built_from_these_files(self):
        for s in places3d.SLUGS:
            b, p = load(s, 'build.json'), load(s)
            files = dict(b['inputs'])
            for ph in b['phases'].values():
                files.update({f'public/places/{s}/{f}': h for f, h in ph['files'].items()})
            for f, h in files.items():
                with open(os.path.join(ROOT, f), 'rb') as fh:
                    self.assertEqual(hashlib.sha256(fh.read()).hexdigest(), h, f'{f} changed: run node tools/places/build.mjs {s}')
            self.assertEqual(set(b['phases']), {x['id'] for x in p['phases']})
            baked = load(s, 'light.json')['made_from']
            for ph, r in b['phases'].items():
                self.assertEqual(baked[ph], r['shape'], f'light-{ph} is old: run python3 tools/places/bake.py {s} {ph}')
            for ph, h in load(s, 'light.json').get('fine', {}).items():
                self.assertEqual(h, b['phases'][ph]['shape'], f'fine-{ph} is old: run python3 tools/places/fine.py {s} {ph}')

    def test_every_corner_has_a_place(self):
        for s in places3d.SLUGS:
            for ph in load(s)['phases']:
                with open(os.path.join(PLACES, s, f'model-{ph["id"]}.glb'), 'rb') as fh:
                    b = fh.read()
                m = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]])
                lost = [n['name'] for n in m['nodes'] if 'mesh' in n for q in m['meshes'][n['mesh']]['primitives'] if None in m['accessors'][q['attributes']['POSITION']].get('min', [])]
                self.assertEqual(lost, [], f'{s} {ph["id"]}: these shapes hold a corner that is not a number, so they are not drawn')

    def test_one_phase_opens_light(self):
        for s in places3d.SLUGS:
            def size(f):  # as server.py sends it: models and lists travel compressed
                with open(f, 'rb') as fh:
                    b = fh.read()
                return len(gzip.compress(b, 6)) if f.endswith(('.glb', '.json')) else len(b)

            def folder(d):
                return {f: size(os.path.join(PLACES, d, f)) for f in os.listdir(os.path.join(PLACES, d)) if os.path.isfile(os.path.join(PLACES, d, f))}
            stones = f'{s}/surfaces' if load(s, 'light.json').get('view', {}).get('surfaces') else 'surfaces'  # a place may bring its own
            large, small = {**folder(stones), **folder(s)}, {**folder(f'{stones}/small'), **folder(f'{s}/small')}
            self.assertEqual({f for f in small if not f.endswith('.glb')}, {f for f in large if f.endswith('.webp') and f != 'stones.webp'}, 'run python3 tools/places/phones.py')
            shared = {f: n for f, n in large.items() if not f.startswith(('model-', 'afar-', 'light-', 'nature-', 'fine-', 'piece-', 'crew-', 'walk-', 'build')) and not f.endswith('.mp3')}  # voices come later, with the sound
            small_own = {k: small.pop(k) for k in list(small) if k.startswith(('fine-', 'piece-', 'crew-'))}
            for ph in load(s)['phases']:
                fine = f'fine-{ph["id"]}.webp'
                own = sum(large[f] for f in (f'model-{ph["id"]}.glb', f'light-{ph["id"]}.bin.gz', f'walk-{ph["id"]}.json')) + large.get(f'nature-{ph["id"]}.bin.gz', 0) + large.get(f'afar-{ph["id"]}.glb', 0)
                full, phone = own + sum(shared.values()), own + small_own.get(fine, 0) + sum({**shared, **small}.values())
                self.assertLess(full, 19e6, ph['id'])
                self.assertLess(large.get(fine, 0), 2e6, ph['id'])  # the light for every spot follows once the visitor is inside
                self.assertLess(phone, 11e6, ph['id'])
                if ph['id'] == 'complete':
                    print(f'{s}: {full / 1e6:.1f} MB, on a phone {phone / 1e6:.1f} MB')
            self.assertLess(sum(n for f, n in large.items() if f.endswith('.mp3')), 1.5e6)
            near = {f: n for f, n in large.items() if f.startswith('piece-')}  # showpieces come when a visitor walks up to them
            self.assertLess(sum(near.values()), 11e6)
            self.assertLess(sum({**near, **small_own}.get(f, 0) for f in near), 4.2e6)
            for c in load(s).get('crews', []):  # a company of figures, fetched near its building
                crew = {f: n for f, n in large.items() if f.startswith(f'crew-{c["name"]}')}
                self.assertEqual(len(crew), 3, c['name'])
                self.assertLess(sum(crew.values()), 3.5e6)
                self.assertLess(sum({**crew, **small_own}.get(f, 0) for f in crew), 1.8e6)
                self.assertIn(c['element'], {e['id'] for e in load(s)['elements']})

    def test_lines_on_the_ground(self):
        for s in places3d.SLUGS:
            p = load(s)
            state = {e['id']: e['phases'] for e in p['elements']}
            marks = p.get('marks', [])
            for m in marks:
                self.assertGreater(len(m['outline']), 2, m['name'])
                self.assertIsInstance(m['found'], bool)
                for ph in m['phases']:
                    self.assertTrue(any(state[e][ph] != 'absent' for e in m['elements']), (m['name'], ph))
            self.assertFalse({e for m in marks for e in m['elements']} & set(p.get('guessed', [])))
            self.assertLessEqual(set(p.get('guessed', [])), set(state))

    def test_voices(self):
        for s in places3d.SLUGS:
            p = load(s)
            state = {e['id']: e for e in p['elements']}
            for v in [*p.get('voices', []), *tunes(p)]:
                self.assertTrue(os.path.isfile(os.path.join(PLACES, s, v['file'])), v['file'])
                e = state[v['element']]
                self.assertTrue(any('computer' in a for a in e['assumed']), 'say that a computer made it')
                for ph in v.get('phases') or [q['id'] for q in p['phases']]:
                    self.assertNotEqual(e['phases'][ph], 'absent', (v['file'], ph))

    def test_the_spoken_guide_says_what_the_page_shows(self):
        for slug in places3d.SLUGS:
            p = load(slug)
            if 'guide' not in p:
                continue
            here, clips, said = os.path.join(PLACES, slug, 'guide'), load(slug, 'guide/guide.json'), guide.pieces(p)
            self.assertIn('computer voice', p['guide']['credit'])
            self.assertEqual(sorted(clips), sorted(said))
            self.assertEqual(sorted(os.listdir(here)), sorted([f'{k}.mp3' for k in said] + ['guide.json']))
            for k, piece in said.items():
                self.assertEqual(clips[k]['words'], guide.stamp(piece, p['guide']), f'{slug} {k}: run tools/places/narrate.py again')
                self.assertEqual(' '.join(line for _, line in clips[k]['at']), guide.words(piece))
                self.assertLess(os.path.getsize(os.path.join(here, f'{k}.mp3')), 260e3, k)  # fetched one at a time
            finds = {f['id']: f['phases'] for f in p['finds']}
            for ph, stops in p['path'].items():
                for i, s in enumerate(stops):
                    for q in s.get('shows', []):  # each begins with one sentence of its stop
                        self.assertEqual(sum(line.startswith(q['on']) for _, line in clips[f'{ph}-{i}']['at']), 1, (s['title'], q['on']))
                        self.assertIn(ph, finds.get(q.get('find'), [ph]), (s['title'], q))

    def test_every_shape_names_its_element(self):
        for s in places3d.SLUGS:
            p = load(s)
            for ph in p['phases']:
                with open(os.path.join(PLACES, s, f'model-{ph["id"]}.glb'), 'rb') as fh:
                    b = fh.read()
                self.assertEqual((b[:4], struct.unpack_from('<I', b, 8)[0]), (b'glTF', len(b)))
                g = json.loads(b[20:20 + struct.unpack_from('<I', b, 12)[0]])
                there = {e['id'] for e in p['elements'] if e['phases'][ph['id']] != 'absent'} - {v['element'] for v in [*p.get('voices', []), *tunes(p)]}  # a sound has a record but no shape
                apart = {c['element'] for c in p.get('crews', [])}  # a crew has its own files, fetched when a visitor comes near; the model may hold more of the same, such as leaves round a flower
                for e in p['elements']:  # one file that every date shares, such as the mountains round a place
                    if e.get('shared'):
                        apart.add(e['id'])
                        for half in ('', 'small'):
                            self.assertTrue(os.path.exists(os.path.join(PLACES, s, half, e['shared'])), e['shared'])
                seen = {n['extras']['element'] for n in g['nodes']} | {q['element'] for q in g['scenes'][0]['extras']['props']}
                afar = {e['id'] for e in p['elements'] if e.get('afar') and e['id'] in there}  # drawn only on the flight from above, in a file of its own
                self.assertEqual(seen - apart, there - afar - apart, ph['id'])
                self.assertLessEqual(seen, there, ph['id'])
                f = os.path.join(PLACES, s, f'afar-{ph["id"]}.glb')
                self.assertEqual(os.path.exists(f), ph['id'] in ((load(s, 'light.json')['view'].get('aloft') or {}).get('more') or []), ph['id'])
                if os.path.exists(f):
                    with open(f, 'rb') as fh:
                        b = fh.read()
                    g = json.loads(b[20:20 + struct.unpack_from('<I', b, 12)[0]])
                    self.assertLessEqual(afar, {n['extras']['element'] for n in g['nodes'] if n.get('extras')}, ph['id'])
                else:
                    self.assertEqual(afar, set(), ph['id'])

    def test_every_time_opens_from_above(self):
        for s in places3d.SLUGS:
            for ph in load(s)['phases']:
                a = ph['start'].get('above')
                self.assertTrue(a, f'{s}, {ph["id"]}: no flight from above (start.above, docs/places.md)')
                self.assertGreater(a['from'][2], a['look'][2] + 20, (s, ph['id']))
                self.assertTrue(4 <= a.get('secs', 11) <= 20, (s, ph['id']))
            with open(os.path.join(ROOT, 'tools', 'places', s, 'site.json'), encoding='utf-8') as fh:
                site = json.load(fh)
            self.assertEqual(load(s, 'light.json')['view'].get('aloft'), site.get('view', {}).get('aloft'), s)

    def test_every_phrase_for_the_voice_marks_one_word(self):
        letters = set('AIOWYbdfhijklmnpstuvwzæðŋɑɔəɛɜɡɪɹʃʊʌʒʤʧθᵊᵻTˈˌ')
        for phrase, word, sounds in speech.phrases():
            self.assertTrue(word and word[1] in phrase, phrase)
            self.assertLessEqual(set(sounds), letters, phrase)

    @unittest.skipUnless(shutil.which('node'), 'needs Node')
    def test_teotihuacan_settlers_stand_where_the_model_puts_them(self):
        code = ("import{Scene}from'./tools/places/lib.mjs';import{build,materials,added}from'./tools/places/teotihuacan/model.mjs';import{readFileSync as r}from'node:fs';"
                "const P=JSON.parse(r('public/places/teotihuacan/place.json')),S=new Scene(P,'before',{...materials,...added.before});build(S,P);console.log(JSON.stringify(Object.values(S.rows)))")
        rows = json.loads(subprocess.run(['node', '--input-type=module', '-e', code], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
        who = [c['who'] for c in load('teotihuacan')['crews'] if c['name'] == 'settlers']
        self.assertEqual(sorted(map(json.dumps, rows)), sorted(map(json.dumps, who)))

    @unittest.skipUnless(shutil.which('node'), 'needs Node')
    def test_animals_stand_where_the_model_puts_them(self):
        for slug in ('lanse-aux-meadows', 'machu-picchu'):
            code = (f"import{{Scene}}from'./tools/places/lib.mjs';import{{build,materials,added}}from'./tools/places/{slug}/model.mjs';import{{readFileSync as r}}from'node:fs';"
                    f"const P=JSON.parse(r('public/places/{slug}/place.json')),S=new Scene(P,'before',{{...materials,...added.before}});build(S,P);console.log(JSON.stringify(Object.values(S.rows)))")
            rows = json.loads(subprocess.run(['node', '--input-type=module', '-e', code], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
            who = [c['who'] for c in load(slug)['crews'] if c['phases'] == ['before']]
            self.assertEqual(sorted(map(json.dumps, rows)), sorted(map(json.dumps, who)), slug)

    @unittest.skipUnless(shutil.which('node'), 'needs Node')
    def test_the_guided_path_can_be_walked(self):
        for s in places3d.SLUGS:
            r = subprocess.run(['node', os.path.join(ROOT, 'tools', 'places', 'check.mjs'), s], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)

    @unittest.skipUnless(shutil.which('node'), 'needs Node')
    def test_walls_and_edges_stop_a_visitor(self):
        code = ("import{readFileSync as r}from'node:fs';import{Walk}from'./public/places/walk.mjs';"
                "const w=new Walk(JSON.parse(r('public/places/persepolis/walk-complete.json')));"
                "const go=(x,y,dx,dy,n)=>{let p=w.start(x,y);for(let i=0;i<n;i++)p=w.move(p,dx,dy);return p};"
                "console.log(JSON.stringify([go(82,30,0,.1,300),go(57,1.9,.1,0,400),go(-120,0,.1,0,1200),go(6.5,1.8,.1,.1,600)]))")
        out = subprocess.run(['node', '--input-type=module', '-e', code], cwd=ROOT, capture_output=True, text=True, check=True).stdout
        court, podium, plain, column = json.loads(out)
        self.assertGreater(court['y'], 59)                    # walks 30 m along the open court
        self.assertAlmostEqual(podium['z'], 2.7, 1)           # stays on the stair landing, never drops off its edge
        self.assertLess(plain['x'], -62)                      # the terrace wall cannot be walked through
        self.assertLess(column['x'], 11)                      # stopped by the first column


class Pages(unittest.TestCase):
    @unittest.skipUnless(shutil.which('node'), 'needs Node')
    def test_every_date_begins_where_one_can_walk_and_a_year_change_stays_near(self):
        code = ("import{readFileSync as r}from'node:fs';import{Walk,crews}from'./public/places/walk.mjs';const bad=[];"
                "for(const s of process.argv.slice(1)){const d='public/places/'+s+'/',p=JSON.parse(r(d+'place.json')),W={},at=q=>[q.start.at,...(p.path[q.id]||[]).map(t=>t.at)];"
                "for(const q of p.phases){const n=JSON.parse(r(d+'walk-'+q.id+'.json'));crews(p,q.id,n);const w=W[q.id]=new Walk(n);w.home=q.start.at;const a=w.start(...q.start.at);"
                "if(![0,1,2,3,4,5,6,7].some(k=>w.move(a,Math.cos(k*.785)*.1,Math.sin(k*.785)*.1)!==a))bad.push(s+' '+q.id+': no way to walk from the start')}"
                "for(const a of p.phases)for(const b of p.phases)if(a!==b)for(const t of at(a)){const k=W[b.id].kept(W[a.id].start(...t),at(b));"
                "if(k&&(W[b.id].ground(k.x,k.y)>k.z+2.65||!at(b).some(([x,y])=>Math.hypot(x-k.x,y-k.y)<150)))bad.push(s+' '+a.id+' to '+b.id+' at '+t)}"
                "if(s==='shushtar'&&W.city.kept(W.bridge.start(-1125,860),at(p.phases[1])))bad.push('shushtar: the bridge spot is kept in the city')}"
                "console.log(JSON.stringify(bad))")
        out = subprocess.run(['node', '--input-type=module', '-e', code, *places3d.SLUGS], cwd=ROOT, capture_output=True, text=True, check=True).stdout
        self.assertEqual(json.loads(out), [])

    def test_a_road_names_the_carved_groups(self):
        for s in places3d.SLUGS:
            p = load(s)
            for phase in {r['phase'] for r in p.get('roads', [])}:
                carved = load(s, f'walk-{phase}.json').get('groups', [])
                asked = [q['d'] for r in p['roads'] if r['phase'] == phase for q in r.get('peoples', [])]
                self.assertEqual(sorted({g['d'] for g in carved}), sorted(asked), 'every carved group can be asked about on one road, and no other')

    def test_routes(self):
        self.assertEqual(places3d.route('/place/persepolis/3d'), (301, 'location', '/place/persepolis/3d/'))
        self.assertEqual(places3d.route('/place/persepolis/3d/')[0], 200)
        for p in ('/place/persepolis/', '/place/nowhere/3d/', '/place/../3d/'):
            self.assertIsNone(places3d.route(p), p)

    def test_the_page_has_every_part_the_viewer_asks_for(self):
        with open(os.path.join(PLACES, 'viewer.mjs'), encoding='utf-8') as fh:
            js = fh.read()
        html, made = places3d.page('persepolis'), {'line', 'piece', 'ring'}  # these the viewer makes itself
        for name in set(re.findall(r"\$\('([a-z]+)'\)", js)) - made:
            self.assertIn(f'id="{name}"', html)

    def test_the_main_page_lists_the_published_places(self):
        code, kind, body = places3d.route('/places/list.json')
        self.assertEqual((code, kind), (200, 'application/json'))
        shown = json.loads(body)['places']
        self.assertEqual([p['slug'] for p in shown], places3d.SLUGS)
        for p in shown:
            phases = load(p['slug'])['phases']
            self.assertIn(p['year'], [x['year'] for x in phases])
            for x in phases:  # a place shows itself whole first, also when its guide begins earlier (Chang'an: 809, not 582)
                if x['id'] == 'complete':
                    self.assertEqual(p['year'], x['year'], p['slug'])
        self.assertEqual({p['slug']: p['year'] for p in shown}['changan'], 809)

    def test_a_place_without_a_complete_time_opens_where_its_story_starts(self):
        a, b, c = {'id': 'bridge'}, {'id': 'city', 'onward': {}}, {'id': 'complete'}
        self.assertEqual([places3d.opens(x) for x in ([a, b], [a], [b, c])], [b, a, c])

    def test_every_page_can_start_from_the_beginning(self):
        for s in places3d.SLUGS:
            for button in ('begin', 'here'):  # during the visit, and on the start card
                self.assertRegex(places3d.page(s), f'<button id="{button}"[^>]*>Start from the beginning</button>')

    def test_the_guide_leads_through_every_time(self):
        for s in places3d.SLUGS:
            p = load(s)
            ids = [x['id'] for x in p['phases']]
            years = [x['year'] for x in p['phases']]
            self.assertEqual(years, sorted(years), f'{s}: "Start from the beginning" tells the times in the order they stand in')
            if 'story' in p:
                self.assertEqual(sorted(p['story']), sorted(ids), f'{s}: the story names every time once')
            for x in p['phases']:
                self.assertLessEqual(len(x.get('invite', '')), 45, f'{s} {x["id"]}: the invitation stands on a button')
                for stop in p['path'].get(x['id'], [])[-1:]:
                    self.assertNotRegex(stop['text'], r'(?i)next date|another date', f'{s} {x["id"]}: the button names the date that follows, which is not the same in both orders')

    def test_every_place_brings_its_picture(self):
        for p in places3d.listing():
            f = f'public/img/places/{p["slug"]}.webp'
            self.assertTrue(p['picture'], f'{p["site"]} has no picture for the main page: add {f}, 480 by 300 (docs/places.md, "The picture on the main page")')
            with open(os.path.join(ROOT, f), 'rb') as fh:
                b = fh.read(64)
            self.assertEqual((b[:4], b[8:16]), (b'RIFF', b'WEBPVP8 '), f'{f} is no plain WebP picture')
            self.assertEqual(tuple(n & 0x3fff for n in struct.unpack_from('<HH', b, 26)), (480, 300), f)
            self.assertLess(os.path.getsize(os.path.join(ROOT, f)), 60_000, f'{f} is too heavy for the first page')

    def test_the_page_lists_every_part_and_can_be_cited(self):
        for s in places3d.SLUGS:
            h, p = places3d.page(s), load(s)
            self.assertIn('Cite this page', h)
            self.assertIn(f'<link rel="canonical" href="{cite.SITE}/place/{s}/3d/">', h)
            self.assertIn(f'/place/{s}/3d/', cite.sitemap())
            for e in p['elements']:
                self.assertIn(places3d.E(e['name']), h)
            for f in re.findall(r'(?:src|href)="(/(?:places|vendor)/[^"]+)"', h):
                self.assertTrue(os.path.isfile(os.path.join(ROOT, 'public', f.lstrip('/'))), f)

    def test_every_label_has_a_style(self):
        with open(os.path.join(PLACES, 'viewer.css'), encoding='utf-8') as fh:
            css = fh.read()
        for k in labels.KEYS:
            self.assertIn(f'.k-{k}', css)


if __name__ == '__main__':
    unittest.main()
