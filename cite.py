"""Citable pages: a permanent page for each place (map name) and each snapshot year, a "cite this"
block on each, and the dated change log. Python 3 stdlib only. See docs/citing.md.

    /place/<slug>/   one page per map name; slugs are permanent (data/cite/places.json)
    /place?name=N    redirects to the permanent page for map name N
    /site/<slug>/    one page per archaeological site; slugs are permanent (data/cite/sites.json)
    /sites/          every site page, oldest first
    /year/<y>/       one page per snapshot year: /year/1500/, /year/500-bc/
    /changes/        the dated change log (data/changelog.json)
    /sitemap.xml     every page above, for search engines

The pages only show what the data already holds and where it comes from. They add no new facts.
"""
import datetime
import hashlib
import html
import json
import os
import re
import urllib.parse

import labels
import rulers_db

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = os.environ.get('SITE_URL', 'https://chronoglobe.si').rstrip('/')
REPO = 'https://github.com/sajjaddadashpour/chronoglobe'
PUBLISHER = 'Chronoglobe'


def _json(*p):
    with open(os.path.join(ROOT, *p), encoding='utf-8') as fh:
        return json.load(fh)


SEARCH = _json('public', 'data', 'search.json')
YEARS = SEARCH['years']
NAME_YEARS = {n: [YEARS[i] for i in ix] for n, ix in SEARCH['polities']}
PLACES = _json('data', 'cite', 'places.json')['places']          # slug -> name
SLUG_OF = {n: s for s, n in PLACES.items()}
CHANGES = _json('data', 'changelog.json')['entries']
SITES = {s['qid']: s for s in _json('public', 'data', 'sites.json')}
SITE_SLUGS = _json('data', 'cite', 'sites.json')['sites']        # slug -> Wikidata id
SITE_SLUG_OF = {q: s for s, q in SITE_SLUGS.items()}
SITE_PERIODS = _json('public', 'data', 'site_periods.json')['sites']   # Wikidata id -> breaks, later people, whose dates
SITE_BY_TITLE = {s['title']: q for q, s in SITES.items()}
FIELD_CHECKS = {'Q1025825': '/shahr-e-sukhteh.html'}              # sites with a longer page that compares their sources
YEAR_BASES = {int(k): v for k, v in _json('data', 'year_bases.json').items() if not k.startswith('_')}  # copied map -> its source year
DISPLAY = {k: v for k, v in _json('data', 'display_names.json').items() if not k.startswith('_')}


def dn(name, year):
    """Display name in a given year (data/display_names.json), as the globe shows it; else the map name."""
    return next((e['name'] for e in DISPLAY.get(name, []) if e['from'] <= year <= e['to']), name)


def heading_name(name, years):
    """One display name if it covers every map year of this name, else the map name itself."""
    shown = {dn(name, y) for y in years}
    return shown.pop() if len(shown) == 1 else name


# ---------- years ----------
def fmt_year(y):
    return f'{-y} BC' if y < 0 else f'AD {y}' if y < 1000 else str(y)


def year_slug(y):
    return f'{-y}-bc' if y < 0 else str(y)


def parse_year_slug(s):
    """'1500' -> 1500, '500-bc' -> -500, '-500' -> -500 (non-canonical). None if not a year."""
    s = s.strip().lower()
    m = re.fullmatch(r'(\d{1,6})-?bc', s) or re.fullmatch(r'-(\d{1,6})', s)
    if m:
        return -int(m.group(1)) if int(m.group(1)) else None
    m = re.fullmatch(r'(?:ad-?)?(\d{1,4})', s)
    return int(m.group(1)) if m and int(m.group(1)) else None


def nearest_year(y):
    return min(YEARS, key=lambda x: (abs(x - y), x))


# ---------- change log ----------
def changes_for_place(name):
    return [c for c in CHANGES if name in c.get('places', [])]


def changes_for_year(y):
    return [c for c in CHANGES if y in c.get('years', [])]


def changes_for_site(title):
    return [c for c in CHANGES if title in c.get('sites', [])]


def last_changed(entries):
    return max((c['date'] for c in entries), default=None)


# ---------- citation ----------
AUTHOR = ('Dadashpour', 'Sajjad')   # as in chronoglobe-atlas CITATION.cff, so the site and the atlas cite alike


def citation(title, url, today, updated=None):
    """APA, Chicago and BibTeX for one page, in the same shape as chronoglobe-atlas docs/CITING.md.
    `updated` is the date of the newest change-log entry for the page; it stands in for a version."""
    fam, giv = AUTHOR
    key = 'chronoglobe-' + re.sub(r'[^a-z0-9]+', '-', urllib.parse.urlparse(url).path.lower()).strip('-')
    year = (updated or today)[:4]
    ver = f' Last corrected {updated}.' if updated else ''
    apa = f'{fam}, {giv[0]}. ({year}). {title}. In Chronoglobe.{ver} Retrieved {today}, from {url}'
    chicago = f'{fam}, {giv}. "{title}." Chronoglobe.{ver} Accessed {today}. {url}.'
    bib = (f'@misc{{{key},\n  author = {{{fam}, {giv}}},\n  title = {{{title}}},\n  howpublished = {{Chronoglobe}},\n'
           f'  year = {{{year}}},\n  url = {{{url}}},\n'
           + (f'  note = {{Last corrected {updated}}},\n' if updated else '')
           + f'  urldate = {{{today}}}\n}}')
    return {'APA': apa, 'Chicago': chicago, 'BibTeX': bib}


# ---------- html ----------
E = html.escape
CSS = ('body{background:#05070d;color:#e6e1d3;font:16px/1.6 Georgia,serif;max-width:760px;margin:0 auto;padding:32px 20px}'
       'a{color:#e8c27a}h1{font-weight:400;letter-spacing:.02em;margin:.2em 0}h2{font-weight:400;color:#e8c27a;margin-top:1.8em}'
       'header{display:flex;align-items:center;gap:10px;font-family:system-ui;font-size:14px}header img{width:28px}'
       'small,.fine{color:#9a9384;font-family:system-ui;font-size:13px}ul.yrs{columns:4;padding-left:1.2em}'
       'ul.names{columns:3;padding-left:1.2em;font-size:15px}pre,.cite{background:#0f1420;border:1px solid #2a3142;border-radius:6px;'
       'padding:10px 12px;font:13px/1.5 ui-monospace,monospace;white-space:pre-wrap;word-break:break-word}'
       '.lab{font:12px system-ui;border:1px solid #6b6455;border-radius:10px;padding:0 7px;color:#cfc6b0}'
       '.chg{overflow-wrap:anywhere;border-left:3px solid #e8c27a;padding-left:12px;margin:14px 0}'
       '@media(max-width:600px){ul.yrs{columns:2}ul.names{columns:1}}')


# Where a visit can go next. On every place, year and change-log page.
NEXT = ('<p class="fine" id="next">Checked something here? <a href="https://serai.one/">Tell the courtyard at Serai</a>. '
        'Want to see what it changed in you? <a href="https://civilcompass.one/">Go to your compass</a>.</p>')


_SUMS = {}


def share_picture(*files):
    """The first of these files under public/ that exists, as a full address. The sum of its contents is part of the address, because X and
    others keep a picture for days; a redrawn one gets a new address."""
    for f in files + ('og.png',):
        path = os.path.join(ROOT, 'public', *f.split('/'))
        if f not in _SUMS and os.path.isfile(path):
            with open(path, 'rb') as fh:
                _SUMS[f] = hashlib.sha1(fh.read()).hexdigest()[:8]
        if f in _SUMS:
            return f'{SITE}/{f}?v={_SUMS[f]}'


def share_tags(title, text, picture, alt):
    """What X, WhatsApp and the like show when somebody shares the page (docs/share-pictures.md). No og:url: some would then open the plain address and lose ?year=."""
    og = [('type', 'website'), ('site_name', 'Chronoglobe'), ('title', title), ('description', text), ('image', picture), ('image:alt', alt)]
    return ''.join(f'<meta property="og:{k}" content="{E(v)}">' for k, v in og) + '<meta name="twitter:card" content="summary_large_image">'


def page(title, canonical, body, meta=None, jsonld=None, share=''):
    m = ''.join(f'<meta name="{E(k)}" content="{E(v)}">' for k, v in (meta or []))
    ld = ''
    if jsonld:
        ld = '<script type="application/ld+json">' + json.dumps(jsonld, ensure_ascii=False).replace('</', '<\\/') + '</script>'
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            f'<title>{E(title)} · Chronoglobe</title><link rel="icon" href="/favicon.svg">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<link rel="canonical" href="{E(canonical)}">{share}{m}{ld}<style>{CSS}</style></head><body>'
            '<header><img src="/logo.svg" alt=""><a href="/">Chronoglobe</a> · <a href="/changes/">Change log</a>'
            ' · <a href="/about.html">About</a></header>'
            f'{body}{NEXT}</body></html>')


def cite_block(title, url, updated):
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    c = citation(title, url, today, updated)
    return (f'<h2 id="cite">Cite this page</h2><div class="cite">{E(c["Chicago"])}</div>'
            f'<details><summary class="fine">APA</summary><div class="cite">{E(c["APA"])}</div></details>'
            f'<details><summary class="fine">BibTeX</summary><pre>{E(c["BibTeX"])}</pre></details>'
            '<p class="fine">This address is permanent. The page may be corrected (corrections are dated in the '
            '<a href="/changes/">change log</a>), so give the date you read it. To cite a single sourced fact from the '
            '<a href="https://github.com/sajjaddadashpour/chronoglobe-atlas/blob/main/docs/CITING.md">Chronoglobe Atlas</a>, '
            'use its fact id and release instead. Data licences: borders GPL-3.0 (historical-basemaps), Chronoglobe '
            'tables CC BY-SA 4.0, atlas data CC BY 4.0, card text from Wikipedia CC BY-SA 4.0.</p>')


VERSION = os.environ.get('RAILWAY_GIT_COMMIT_SHA', '')[:7]        # the commit being served, when the host tells us


def keep_block(title, url, shown):
    """Text a visitor can copy into their own notes, so that somebody without their memory can find this again.
    Nothing is sent or stored: it is plain text. `shown` is what the page says today."""
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    note = (f'{title}\n{url}\nRead {today}' + (f', site version {VERSION}' if VERSION else '')
            + f'\nThe page said: {shown}\nThe source says: \nWhat I think: \nStill open: ')
    return ('<h2 id="keep">Keep this with your notes</h2><p class="fine">Copy it, fill it in, and whoever continues can open the same '
            'page and see what you saw. Nothing here is sent or saved.</p>'
            f'<pre>{E(note)}</pre>')


def _noticed(c):
    """Who first questioned the record, linked to what they wrote in their Serai journal."""
    who = ' · '.join(f'<a href="{E(n["url"])}">{E(n["who"])}</a>' for n in c.get('noticed', []))
    return f'<div class="fine">First questioned by a traveler, in a Serai journal: {who}</div>' if who else ''


def source_link(source):
    """A changelog source may end with a public HTTPS citation. Keep its wording intact."""
    label, sep, url = source.rpartition(' ')
    if not re.fullmatch(r'https://[A-Za-z0-9.-]+/[^\s<>"\\]*', url):
        return E(source)
    return E(label + sep) + f'<a href="{E(url)}">{E(url)}</a>'


def change_list(entries, pages=None):
    """HTML for change-log entries, newest first. pages(entry) may add a line of links under each."""
    if not entries:
        return '<p class="fine">No corrections recorded for this page since 2026-11-14.</p>'
    out = []
    for c in sorted(entries, key=lambda c: (c['date'], c['id']), reverse=True):
        src = '; '.join(source_link(s) for s in c.get('sources', []))
        if src and len(c['sources']) > 3 and not pages:     # a long list would bury the entries under it
            src = f'<details><summary class="fine">{len(c["sources"])} sources</summary><div class="fine">{src}</div></details>'
        elif src:
            src = f'<div class="fine">Sources as cited: {src}</div>'
        pr = f' · <a href="{REPO}/pull/{int(c["pr"])}">pull request #{int(c["pr"])}</a>' if c.get('pr') else ''
        out.append(f'<div class="chg" id="{E(c["id"])}"><b>{E(c["date"])}</b> · {E(c["kind"])}{pr}'
                   f' · <a href="/changes/#{E(c["id"])}">#</a><br>{E(c["summary"])}'
                   + src
                   + _noticed(c)
                   + (pages(c) if pages else '') + '</div>')
    return ''.join(out)


def globe_link(year, name=None):
    q = {'year': year}
    if name:
        q['card'] = name
    return '/?' + urllib.parse.urlencode(q)


def _registry_rows(name, years):
    """Consecutive map years that resolve to the same sourced registry polity (rulers_db.polity_for)."""
    rows = []
    for y in years:
        p = rulers_db.polity_for(name, y)
        if not p:
            continue
        if rows and rows[-1][0]['id'] == p['id']:
            rows[-1][2] = y
        else:
            rows.append([p, y, y])
    return rows


def place_page(slug):
    name = PLACES.get(slug)
    if name is None:
        return None
    url = f'{SITE}/place/{slug}/'
    years = NAME_YEARS.get(name, [])
    shown = heading_name(name, years)
    entries = changes_for_place(name)
    updated = last_changed(entries)
    title = shown   # no dates in the title: map years are not the polity's start and end
    b = [f'<h1>{E(shown)}</h1>']
    if DISPLAY.get(name):
        b.append('<p class="fine">Name in the source map: ' + E(name) + '. Shown on the globe as: ' + '; '.join(
            f'<a href="{E(e["source"])}">{E(e["name"])}</a> ({E(fmt_year(max(e["from"], years[0])) if years else "")}'
            f' – {E(fmt_year(min(e["to"], years[-1])) if years else "")})' for e in DISPLAY[name]
            if not years or (e['from'] <= years[-1] and e['to'] >= years[0])) + '</p>')
    if years:
        b.append(f'<p>On the Chronoglobe map in {len(years)} of {len(YEARS)} snapshot years, from {E(fmt_year(years[0]))} '
                 f'to {E(fmt_year(years[-1]))}. <a href="{E(globe_link(years[0], name))}">Open on the globe →</a></p>')
        b.append('<h2>Snapshot years</h2><ul class="yrs">' + ''.join(
            f'<li><a href="/year/{year_slug(y)}/">{E(fmt_year(y))}</a> · <a class="fine" href="{E(globe_link(y, name))}">globe</a></li>'
            for y in years) + '</ul>')
        b.append('<p class="fine">Borders come from <a href="https://github.com/aourednik/historical-basemaps">historical-basemaps</a> '
                 '(GPL-3.0) and later Chronoglobe corrections. They are approximate snapshots, not exact lines, and the '
                 'years a name appears are the years a map was drawn, not the start and end of the polity.</p>')
    else:
        b.append('<p>This name is no longer on the map. Its address is kept so that citations keep working; '
                 'the change log below says what changed.</p>')
    rows = _registry_rows(name, years)
    if rows:
        lab = labels.site_label('polity', 'registry')
        b.append('<h2>Sourced polity records</h2><ul>')
        for p, a, z in rows:
            when = E(fmt_year(a)) if a == z else f'{E(fmt_year(a))} – {E(fmt_year(z))}'
            b.append(f'<li>Map years {when}: <a href="https://en.wikipedia.org/wiki/{E(urllib.parse.quote(p["article"]))}">'
                     f'{E(p["label"])}</a>, {E(fmt_year(p["start"]))} – {E(fmt_year(p["end"]) if p.get("end") is not None else "present")} '
                     f'<span class="lab" title="{E(lab.get("why", ""))}">{E(lab["name"])}</span></li>')
        b.append('</ul><p class="fine">Rulers, capitals and their sources for each year are on the globe card.</p>')
    b.append('<h2>Change log</h2>' + change_list(entries))
    if years:
        import reports      # it reads this module
        b.append(reports.form('place', slug, [(y, '') for y in years]))
        b.append(keep_block(title, url, f'on the map in {len(years)} years, {fmt_year(years[0])} to {fmt_year(years[-1])}'))
    b.append(cite_block(title, url, updated))
    meta = [('citation_title', title), ('citation_author', f'{AUTHOR[0]}, {AUTHOR[1]}'), ('citation_publisher', PUBLISHER), ('citation_public_url', url)]
    if updated:
        meta.append(('citation_date', updated.replace('-', '/')))
    ld = {'@context': 'https://schema.org', '@type': 'WebPage', 'name': title, 'url': url,
          'publisher': {'@type': 'Organization', 'name': PUBLISHER, 'url': SITE},
          'about': {'@type': 'Place', 'name': shown}, 'isPartOf': {'@type': 'WebSite', 'name': PUBLISHER, 'url': SITE}}
    if updated:
        ld['dateModified'] = updated
    return page(title, url, ''.join(b), meta, ld)


def base_note(y):
    """One line on the page of a year whose map was copied from another year (data/year_bases.json), else ''."""
    b = YEAR_BASES.get(y)
    if b is None:
        return ''
    risk = ('may show here before it happened' if b > y else 'may be missing here')
    return (f'<p class="fine">This map is a copy of the <a href="/year/{year_slug(b)}/">{E(fmt_year(b))} map</a>, redrawn only in part. '
            f'Outside the redrawn places, a change between {E(fmt_year(min(b, y)))} and {E(fmt_year(max(b, y)))} {risk}.</p>')


PERIOD_WORDS = {'empty': 'Nobody lived here', 'disputed': 'Sources disagree', 'sporadic': 'A few people, some of the time', 'later': 'People later'}


def _refs(sources):
    return ' '.join(f'<a href="{E(x["url"])}">[{E(x["title"])}]</a>' for x in sources)


def period_years(p):
    if p['from'] is None:
        return ''
    return f', from c. {fmt_year(p["from"])}' if p['to'] is None else f', c. {fmt_year(p["from"])} to c. {fmt_year(p["to"])}'


def periods_block(s):
    """Breaks and later people, in order of time. A site with none says that nobody has looked yet."""
    ps = SITE_PERIODS.get(s['qid'], {}).get('periods', [])
    if not ps:
        return ('<h2>Breaks and later people</h2><p>None recorded here yet. Nobody has checked. People may have left for a '
                'while between these dates, or lived here after them.</p>')
    ps = sorted(ps, key=lambda p: (p['kind'] == 'later', p['from'] if p['from'] is not None else 9999))
    return ('<h2>Breaks and later people</h2><ul>' + ''.join(
        f'<li><b>{E(p.get("label") or ("People still live here" if p.get("still") else PERIOD_WORDS[p["kind"]]))}{E(period_years(p))}.</b> {E(p["text"])} <span class="fine">{_refs(p["sources"])}</span></li>'
        for p in ps) + '</ul><p class="fine">There may be more breaks than the ones listed.</p>')


def site_page(slug):
    s = SITES.get(SITE_SLUGS.get(slug))
    if slug not in SITE_SLUGS:
        return None
    if s is None:   # a site that left the list keeps its address
        return page('Site no longer listed', f'{SITE}/site/{slug}/', '<h1>This site is no longer on the map</h1>'
                    '<p>Its address is kept so that citations keep working. See the <a href="/changes/">change log</a>.</p>')
    url = f'{SITE}/site/{slug}/'
    title = s['title']
    entries = changes_for_site(title)
    updated = last_changed(entries)
    dates = f'c. {fmt_year(s["start"])} to c. {fmt_year(s["end"])}'
    b = [f'<h1>{E(title)}</h1><p class="fine">{E(s.get("desc") or "Archaeological site")}</p>',
         f'<p><b>Dates on the map: {E(dates)}</b>, approximate. '
         f'<a href="/?{E(urllib.parse.urlencode({"year": s["start"], "site": title}))}">Open on the globe →</a></p>',
         '<p>One start and one end cannot say everything. '
         + ('Breaks and later people are listed below.' if SITE_PERIODS.get(s['qid'], {}).get('periods')
            else 'We have not looked for breaks or later people at this site yet.') + '</p>',
         f'<p><a href="/at/{s["lat"]:.2f},{s["lng"]:.2f}/">What every map shows at this point →</a></p>']
    both_mounds = s['qid'] == 'Q192522' and s['end'] == -5600
    if both_mounds:
        b.append('<p><strong>Which mound?</strong> The map covers both. People lived on the East Mound from about 7100 to '
                 '5950 BC, and on the West Mound from about 6000 to 5600 BC. The end date of about 5600 BC '
                 'follows the <a href="https://www.cambridge.org/core/product/01F804089ECB6CC4AA6E47D452E3B9D1/core-reader">'
                 'West Mound radiocarbon model</a> by Orton and colleagues. '
                 '<a href="https://whc.unesco.org/en/list/1405/">UNESCO</a> describes the western period through 5200 BC. '
                 '<a href="#2026-12-25-catalhoyuk-end">Why the date changed</a></p>')
    if s['qid'] in FIELD_CHECKS:
        b.append(f'<p><a href="{E(FIELD_CHECKS[s["qid"]])}">Compare what the sources say about these dates →</a></p>')
    b.append(periods_block(s))
    src = SITE_PERIODS.get(s['qid'], {}).get('dates_from')
    b.append('<h2>What the two dates mean</h2><p>' + (f'{E(src["text"])} <span class="fine">{_refs(src["sources"])}</span>' if src else
             'We have not recorded which statement each year came from. They were rounded by hand from the article below.') + '</p>')
    pos = SITE_PERIODS.get(s['qid'], {}).get('position_from')   # only for a point that is not Wikidata's
    pos = (f'{E(pos["text"])} <span class="fine">{_refs(pos["sources"])}</span>' if pos else
           f'from <a href="https://www.wikidata.org/wiki/{E(s["qid"])}">Wikidata {E(s["qid"])}</a>')
    basis = 'Background:' if s['qid'] in FIELD_CHECKS or s['qid'] == 'Q192522' else 'Dates curated from'
    b.append(f'<h2>Where it comes from</h2><ul><li>{basis} <a href="{E(s["url"])}">Wikipedia, {E(title)}</a></li>'
             f'<li>Position: {s["lat"]:.4f}, {s["lng"]:.4f}, {pos}</li>'
             f'<li>Record: <a href="/data/sites.json">data/sites.json</a>, "{E(title)}"</li></ul>')
    b.append('<h2>Change log</h2>' + change_list(entries))
    scope = ' (both mounds, West Mound model for the end)' if both_mounds else ''
    b.append(keep_block(title, url, f'{dates}, approximate{scope}'))
    b.append(cite_block(title, url, updated))
    b.append('<p class="fine"><a href="/sites/">All sites</a></p>')
    meta = [('citation_title', title), ('citation_author', f'{AUTHOR[0]}, {AUTHOR[1]}'), ('citation_publisher', PUBLISHER), ('citation_public_url', url)]
    ld = {'@context': 'https://schema.org', '@type': 'WebPage', 'name': title, 'url': url,
          'publisher': {'@type': 'Organization', 'name': PUBLISHER, 'url': SITE},
          'about': {'@type': 'Place', 'name': title, 'sameAs': f'https://www.wikidata.org/wiki/{s["qid"]}',
                    'geo': {'@type': 'GeoCoordinates', 'latitude': s['lat'], 'longitude': s['lng']}}}
    if updated:
        meta.append(('citation_date', updated.replace('-', '/')))
        ld['dateModified'] = updated
    return page(title, url, ''.join(b), meta, ld)


def sites_page():
    url = f'{SITE}/sites/'
    rows = ''.join(f'<li><a href="/site/{E(SITE_SLUG_OF[s["qid"]])}/">{E(s["title"])}</a> · {E(fmt_year(s["start"]))} to {E(fmt_year(s["end"]))}'
                   f'<br><span class="fine">{E(s.get("desc") or "")}</span></li>'
                   for s in sorted(SITES.values(), key=lambda s: (s['start'], s['title'])))
    return page('Archaeological sites', url, f'<h1>Archaeological sites</h1><p>{len(SITES)} places from the globe, oldest first. Each has a page '
                f'you can read without 3D. The dates are main dates, rounded.</p><ul>{rows}</ul>', [('citation_title', 'Chronoglobe archaeological sites')])


def sea_note(y):
    """What the coast on the oldest maps leaves out. Sources: 2026-12-27-shores in data/changelog.json."""
    if y == -123000:
        t = ('The coast on this map belongs to a colder time, with the sea low: Java is joined to Asia, and New Guinea and '
             'Tasmania to Australia. About 125,000 years ago the sea very likely stood at least 6.6 m higher than today, '
             'and Britain was an island where nobody lived.')
    elif y == -10000:
        t = ('The coast on this map is close to today\'s. The sea was much lower then, and dry land still joined Siberia to '
             'Alaska.')
    else:
        return ''
    return f'<p class="fine">{E(t)}</p>'


def year_page(y):
    if y not in YEARS:
        return None
    url = f'{SITE}/year/{year_slug(y)}/'
    title = f'The world in {fmt_year(y)}'
    names = sorted((n for n, ys in NAME_YEARS.items() if y in ys and n in SLUG_OF), key=lambda n: dn(n, y).lower())
    entries = changes_for_year(y)
    updated = last_changed(entries)
    i = YEARS.index(y)
    nav = []
    if i:
        nav.append(f'<a href="/year/{year_slug(YEARS[i - 1])}/">← {E(fmt_year(YEARS[i - 1]))}</a>')
    if i + 1 < len(YEARS):
        nav.append(f'<a href="/year/{year_slug(YEARS[i + 1])}/">{E(fmt_year(YEARS[i + 1]))} →</a>')
    b = [f'<h1>{E(title)}</h1><p class="fine">{" · ".join(nav)}</p>',
         f'<p>{len(names)} named places on the Chronoglobe map for {E(fmt_year(y))}. '
         f'<a href="{E(globe_link(y))}">Open this year on the globe →</a></p>',
         '<p class="fine">This is one map snapshot. Borders are approximate and come from historical-basemaps (GPL-3.0) '
         'with later Chronoglobe corrections.</p>' + base_note(y) + sea_note(y),
         '<h2>Places on this map</h2><ul class="names">'
         + ''.join(f'<li><a href="/place/{E(SLUG_OF[n])}/">{E(dn(n, y))}</a></li>' for n in names) + '</ul>',
         '<h2>Change log</h2>' + change_list(entries),
         keep_block(title, url, f'{len(names)} named places' + (f'; this map is a copy of the {fmt_year(YEAR_BASES[y])} map' if y in YEAR_BASES else '')),
         cite_block(title, url, updated)]
    meta = [('citation_title', title), ('citation_author', f'{AUTHOR[0]}, {AUTHOR[1]}'), ('citation_publisher', PUBLISHER), ('citation_public_url', url)]
    ld = {'@context': 'https://schema.org', '@type': 'WebPage', 'name': title, 'url': url,
          'publisher': {'@type': 'Organization', 'name': PUBLISHER, 'url': SITE}, 'temporalCoverage': str(y)}
    if updated:
        ld['dateModified'] = updated
        meta.append(('citation_date', updated.replace('-', '/')))
    share = share_tags(title, f'{len(names)} named places on one map. Borders are approximate, and every correction is dated and names its sources.',
                       share_picture(f'img/share/year-{year_slug(y)}.jpg'), f'Map of the world in {fmt_year(y)}, with approximate borders')
    return page(title, url, ''.join(b), meta, ld, share)


def changes_page():
    url = f'{SITE}/changes/'
    def pages(c):
        links = [f'<a href="/place/{E(SLUG_OF[n])}/">{E(n)}</a>' for n in c.get('places', []) if n in SLUG_OF]
        links += [f'<a href="/year/{year_slug(y)}/">{E(fmt_year(y))}</a>' for y in c.get('years', []) if y in YEARS]
        links += [f'<a href="/site/{E(SITE_SLUG_OF[SITE_BY_TITLE[s]])}/">{E(s)}</a>' for s in c.get('sites', []) if s in SITE_BY_TITLE]
        return f'<div class="fine">Pages: {" · ".join(links)}</div>' if links else ''
    body = ('<h1>Change log</h1><p>Changes to Chronoglobe\'s data, dated by the day each went live, with the sources its '
            'pull request cited. Entries are never edited after the fact except to fix a typo; a later change gets its own entry.</p>'
            '<p>What is listed so far: the <b>corrections</b> merged since 2026-11-14 (pull requests 3, 6 and 8). The additions '
            'merged in that time are not listed here: the atlas passes and pins (pull requests 2, 4 and 5), the leads register '
            '(13) and the confidence labels (15 and 16). They, and everything before 2026-11-14, are only in the '
            f'<a href="{REPO}/commits/main">git history</a>. From now on, every pull request that changes the history the site '
            'shows adds an entry here.</p>' + change_list(CHANGES, pages)
            + f'<p class="fine">Machine-readable: <a href="{REPO}/blob/main/data/changelog.json">data/changelog.json</a>.</p>')
    return page('Change log', url, body, [('citation_title', 'Chronoglobe change log')])


def sitemap():
    u = [f'{SITE}/', f'{SITE}/changes/', f'{SITE}/sites/'] + [f'{SITE}/year/{year_slug(y)}/' for y in YEARS]
    u += [f'{SITE}/place/{s}/' for s in sorted(PLACES)]
    u += [f"{SITE}/place/{p['slug']}/3d/" for p in _json('public', 'places', 'index.json')['places']]   # places3d.py
    u += [f'{SITE}/site/{s}/' for s in sorted(SITE_SLUGS)]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + ''.join(f'<url><loc>{E(x)}</loc></url>\n' for x in u) + '</urlset>\n')


def route(path, query=''):
    """(status, content_type, body_or_location). Returns None if the path is not a citable page."""
    if path in ('/place', '/place/'):
        n = (urllib.parse.parse_qs(query).get('name') or [''])[0]
        s = SLUG_OF.get(n)
        return (302, 'location', f'/place/{s}/') if s else (404, 'text/html', not_found('No place page for that name.'))
    m = re.fullmatch(r'/place/([a-z0-9-]+)/?', path)
    if m:
        if not path.endswith('/'):
            return 301, 'location', path + '/'
        h = place_page(m.group(1))
        if not h and m.group(1) in SITE_SLUGS:      # visitors guess /place/ for an archaeological site
            return 302, 'location', f'/site/{m.group(1)}/'
        return (200, 'text/html', h) if h else (404, 'text/html', not_found('No place page at this address.'))
    if path in ('/site', '/site/'):
        q = SITE_BY_TITLE.get((urllib.parse.parse_qs(query).get('name') or [''])[0])
        return (302, 'location', f'/site/{SITE_SLUG_OF[q]}/') if q else (302, 'location', '/sites/')
    m = re.fullmatch(r'/site/([a-z0-9-]+)/?', path)
    if m:
        if not path.endswith('/'):
            return 301, 'location', path + '/'
        h = site_page(m.group(1))
        return (200, 'text/html', h) if h else (404, 'text/html', not_found('No site page at this address. All of them are listed at <a href="/sites/">/sites/</a>.', raw=True))
    if path in ('/sites', '/sites/'):
        return (301, 'location', '/sites/') if path == '/sites' else (200, 'text/html', sites_page())
    m = re.fullmatch(r'/year/([A-Za-z0-9-]+)/?', path)
    if m:
        y = parse_year_slug(m.group(1))
        if y is None:
            return 404, 'text/html', not_found('That is not a year.')
        canon = f'/year/{year_slug(y)}/'
        if path != canon and y in YEARS:
            return 301, 'location', canon
        h = year_page(y)
        if h:
            return 200, 'text/html', h
        n = nearest_year(y)
        return 404, 'text/html', not_found(f'There is no map for {fmt_year(y)}. The nearest map is '
                                           f'<a href="/year/{year_slug(n)}/">{E(fmt_year(n))}</a>.', raw=True)
    if path in ('/changes', '/changes/'):
        return (301, 'location', '/changes/') if path == '/changes' else (200, 'text/html', changes_page())
    if path == '/sitemap.xml':
        return 200, 'application/xml', sitemap()
    return None


def not_found(msg, raw=False):
    return page('Not found', SITE + '/', f'<h1>Not found</h1><p>{msg if raw else E(msg)}</p>'
                '<p><a href="/sites/">Sites</a> · <a href="/changes/">Change log</a> · <a href="/">Globe</a></p>')
