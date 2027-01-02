"""3D places: the page at /place/<slug>/3d/ that opens a walkable model. Python 3 stdlib only. See docs/places.md.

Everything shown comes from public/places/<slug>/place.json. The page works without 3D too: the full list of
elements, labels and sources, and the "cite this" block, are plain HTML in it.
"""
import hashlib
import html
import json
import os
import re

import cite
import labels

ROOT = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(ROOT, 'public', 'places')
E = html.escape
IMPORTS = {'imports': {'three': '/vendor/three/three.module.min.js', 'three/addons/': '/vendor/three/'}}


def _read(*p):
    with open(os.path.join(DIR, *p), encoding='utf-8') as fh:
        return json.load(fh)


INDEX = _read('index.json')['places']
SLUGS = [p['slug'] for p in INDEX]


def opens(phases):
    """The time a place opens at: the one it is known for, also when its guide begins earlier. The same rule as `main` in viewer.mjs."""
    return next((x for x in phases if x['id'] == 'complete'), None) or next((x for x in phases if 'onward' in x), phases[0])


def listing():
    """What the main page shows of each place: its name, the year it is shown in and a picture if there is one (docs/main-page.md)."""
    out = []
    for p in INDEX:
        phases = _read(p['slug'], 'place.json')['phases']
        pic = f'img/places/{p["slug"]}.webp'
        out.append({'slug': p['slug'], 'site': p['site'], 'year': opens(phases)['year'],
                    'picture': '/' + pic if os.path.isfile(os.path.join(ROOT, 'public', pic)) else None})
    return out


LIST = json.dumps({'places': listing()})
STAMPS = {}


def stamp(folder):
    """A short sum of what the files in a folder hold. It is part of their address, so browsers may keep them (server.py)."""
    if folder not in STAMPS:
        h = hashlib.sha1()
        for at, inner, names in os.walk(os.path.join(DIR, folder)):
            inner.sort()
            for n in sorted(names):
                with open(os.path.join(at, n), 'rb') as fh:
                    h.update(n.encode() + hashlib.sha1(fh.read()).digest())
        STAMPS[folder] = h.hexdigest()[:10]
    return STAMPS[folder]


def link(url, text):
    return f'<a href="{E(url)}">{text}</a>' if url else text  # a source on paper only has no address


def about(p, url):
    src = {s['id']: s for s in p['sources']}
    rows = ''.join(
        f'<tr><td>{E(e["name"])}<br><span class="fine">{E(p["evidence_kinds"][e["evidence"]])}</span></td>'
        f'<td><span class="chip k-{E(e["label"])}">{E(labels.NAMES[e["label"]])}</span></td><td>'
        + '<br>'.join(f'{E(s["says"])} ' + link(src[s["id"]]["url"], f'[{list(src).index(s["id"]) + 1}]') for s in e['sources'])
        + (f'<br><span class="fine">Our estimate: {E(" ".join(e["assumed"]))}</span>' if e.get('assumed') else '') + '</td></tr>'
        for e in p['elements'])
    state = {'yes': '', 'excerpt': ' Read in part.', 'no': ' Not opened yet; nothing here rests on it.'}
    sources = ''.join(f'<li>{link(s["url"], E(s["cite"]))}.{state[s["opened"]]} <span class="fine">{E(s.get("note", ""))}</span></li>' for s in p['sources'])
    left = ''.join(f'<li>{E(x["name"])}: {E(x["why"])}</li>' for x in p['not_shown'])
    phases = ''.join(f'<li><a href="?year={x["year"]}">{E(x["date"])}</a>: {E(x["text"])}</li>' for x in p['phases'])
    record = ''
    if p.get('record'):  # the years after the last walk (docs/places.md, "A dated record")
        r = _read(p['slug'], 'record.json')
        record = f'<h2>{E(r["title"])}</h2>' + ''.join(f'<p>{E(x)}</p>' for x in r['intro'][:2]) + '<ul>' + ''.join(
            f'<li><b>{E(x["when"])}: {E(x["title"])}.</b> {E(x["text"])} <span class="chip k-{E(x["label"])}">{E(labels.NAMES[x["label"]])}</span> '
            + '; '.join(link(s['url'], E(s['cite'])) for s in x['sources']) + '</li>' for x in r['entries']) + f'</ul><p>{E(r["until"])}</p>'
    return (f'<h1>{E(p["name"])} in 3D</h1><p>{E(p["summary"])}</p><p>{E(p["frame"]["placement"]["why"])}</p>'
            f'<h2>Phases</h2><ul>{phases}</ul><h2>Every part, its label and its sources</h2>'
            f'<table><tr><th>Part</th><th>Label</th><th>What the sources say</th></tr>{rows}</table>'
            f'<h2>Left out</h2><ul>{left}</ul>{record}<h2>Sources</h2><ol>{sources}</ol>'
            + cite.cite_block(f'{p["name"]} in 3D', url, p['reviewed']))


def page(slug):
    p = _read(slug, 'place.json')
    url, title = f'{cite.SITE}/place/{slug}/3d/', f'{p["name"]} in 3D'
    site = next(x['site'] for x in INDEX if x['slug'] == slug)
    share = cite.share_tags(f'Walk through {site} in 3D', p['summary'], cite.share_picture(f'img/share/place-{slug}.jpg', f'img/places/{slug}.webp'),
                            f'{site}, from our own 3D reconstruction')
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            f'<title>{E(title)} · Chronoglobe</title><link rel="icon" href="/favicon.svg">'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            f'<meta name="description" content="{E(p["summary"])}"><link rel="canonical" href="{E(url)}">{share}'
            f'<meta name="citation_title" content="{E(title)}"><meta name="citation_public_url" content="{E(url)}">'
            f'<link rel="stylesheet" href="/places/viewer.css"><script type="importmap">{json.dumps(IMPORTS)}</script>'
            '<noscript><style>body{overflow:auto}#about{display:block;position:static;max-height:none;margin:24px auto}.js{display:none!important}</style></noscript></head>'
            f'<body data-place="{E(slug)}" data-files="{stamp(slug)}" data-surfaces="{stamp("surfaces")}"><canvas id="view" class="js" tabindex="0" aria-label="3D view of {E(p["name"])}. Arrow keys walk and turn."></canvas>'
            f'<header id="head" class="sheet js"><a id="back" href="/">Back to the globe</a><h1>{E(p["name"])}</h1><p id="phase"></p></header>'
            '<div id="tools" class="js"><button id="tour" class="btn" type="button">Guided path</button><button id="begin" class="btn" type="button" hidden>Start from the beginning</button>'
            '<button id="more" class="btn" type="button" aria-label="Menu" aria-expanded="false" aria-controls="menu">…</button></div>'
            '<section id="menu" class="sheet js" aria-label="Menu" hidden><button class="shut" type="button" aria-label="Close">×</button>'
            '<div class="switches"><button id="ear" class="btn" type="button" aria-pressed="false">Sound off</button>'
            '<button id="paint" class="btn" type="button" aria-pressed="true">Painted stone</button>'
            '<button id="evb" class="btn" type="button" aria-pressed="false">Evidence view</button>'
            '<button id="lines" class="btn" type="button" aria-pressed="true" hidden>Real places</button>'
            '<button id="info" class="btn" type="button">Sources and citation</button></div>'
            '<div id="span"><label for="wide">Width of view</label><output id="wideness" for="wide">100%</output>'
            '<input id="wide" type="range" min="70" max="150" step="5" value="100"><span>Closer</span><span>Wider</span></div><div id="goto"></div><button id="forget" class="plain" type="button" hidden>Forget where I was</button></section>'
            '<div id="finds" class="js"></div>'
            '<div id="years" class="sheet js" role="group" aria-label="Phase"></div>'
            '<section id="card" class="sheet js" aria-label="About this part" hidden></section><section id="evid" class="sheet js" aria-label="Evidence" hidden></section>'
            '<p id="heard" class="js" hidden></p>'
            '<section id="stop" class="sheet js" aria-label="Guided path" hidden></section><button id="unveil" class="btn js" type="button" hidden>Show the text</button>'
            f'<section id="intro" class="sheet js" hidden><h2>Walk through {E(p["name"])}</h2><p id="when"></p><p id="parts" hidden></p><button id="goon" class="btn main" type="button" hidden></button><div id="tales" hidden></div>'
            '<p id="says" class="soft" hidden></p><div class="row"><button id="guide" class="btn main" type="button">Walk with the guide</button><button id="here" class="btn" type="button" hidden>Start from the beginning</button><button id="explore" class="btn" type="button" aria-expanded="false" hidden>Explore stories</button><button id="free" class="btn" type="button">Walk freely</button><button id="hark" class="btn" type="button" aria-pressed="false">Turn sound on</button></div>'
            '<p id="thumbs">Slide your left thumb to walk and your right thumb to look. Tap a wall or a round mark to learn about it.</p>'
            '<dl><dt>Walk</dt><dd>W A S D or arrow keys, Shift to run. On a phone, slide your left thumb.</dd><dt>Look</dt><dd>Drag. On a phone, slide your right thumb.</dd>'
            '<dt>Ask</dt><dd>Tap any wall or column for its source and label. Tap a round mark for the real piece in a museum, or a text to read.</dd>'
            '<div id="key" hidden><dt>Lines</dt><dd>A glowing line on the ground: this building stood right here. No line: an educated guess.</dd></div></dl>'
            '</section>'
            '<div id="load" class="sheet js" role="status">Opening the place</div><div id="stick" class="js" hidden><i></i></div><div id="live" class="js" aria-live="polite" style="position:absolute;left:-9999px"></div>'
            f'<dialog id="about"><button class="btn close js" type="button">Close</button>{about(p, url)}</dialog>'
            '<script type="module" src="/places/viewer.mjs"></script></body></html>')


def route(path):
    """(status, content_type, body_or_location), or None if the path is not a 3D place."""
    if path == '/places/list.json':
        return 200, 'application/json', LIST
    if path in ('/places', '/places/'):  # the places are chosen on the globe
        return 301, 'location', '/'
    m = re.fullmatch(r'/place/([a-z0-9-]+)/3d(/?)', path)
    if not m or m.group(1) not in SLUGS:
        return None
    return (200, 'text/html', page(m.group(1))) if m.group(2) else (301, 'location', path + '/')
