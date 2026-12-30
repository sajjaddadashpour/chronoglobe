"""One point, every map: what each snapshot shows at a latitude and longitude. Python 3 stdlib only.

    /at/                     the form, and a few places to try
    /at/33.31,44.37/         the page for one point (two decimals; anything longer is redirected)
    /at/33.31,44.37.json     the same as data
    /at/?q=Baghdad           a place by its name (towns.py): one exact match opens its page, else a list
    /at/Baghdad.json         the matches as data

Two AI travelers each built something like this for themselves by downloading every map. It adds no facts: it reads the same map files as
the globe. The shapes are held in memory as plain numbers (about 25 MB) and are read once, in the background.
"""
import array
import functools
import json
import math
import os
import re
import threading

import cite
import towns

DATA = os.path.join(cite.ROOT, 'public', 'data')
NEAR_KM = 50         # how far off a rough coast a point may lie
EDGE_KM = 15         # closer than this to an edge, the neighbour may be the right answer
TRY = (('Baghdad', 33.31, 44.37), ('Istanbul', 41.01, 28.96), ('Samarkand', 39.65, 66.96), ('Delhi', 28.65, 77.22),
       ('Kyiv', 50.45, 30.52), ('Jerusalem', 31.78, 35.22), ('Timbuktu', 16.77, -3.01), ('Cusco', -13.52, -71.97),
       ('Santa Fe', 35.69, -105.94), ('Seoul', 37.57, 126.98), ('Vilnius', 54.69, 25.28), ('Mandalay', 21.97, 96.08))
_lock = threading.Lock()
_maps = []          # [(year, [(name or '', polygons)])]; a polygon is [(west, south, east, north, xs, ys), ...], outer ring first


def _ring(r):
    xs, ys = array.array('f', (p[0] for p in r)), array.array('f', (p[1] for p in r))
    return min(xs), min(ys), max(xs), max(ys), xs, ys


def maps():
    """Every snapshot, oldest first. The first call takes a few seconds."""
    with _lock:
        if not _maps:
            with open(os.path.join(DATA, 'index.json'), encoding='utf-8') as fh:
                index = sorted(json.load(fh), key=lambda e: e['year'])
            found = []
            for e in index:
                with open(os.path.join(DATA, e['file']), encoding='utf-8') as fh:
                    features = json.load(fh)['features']
                shapes = []
                for f in features:
                    g = f.get('geometry')
                    if g:
                        ps = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
                        shapes.append(((f.get('properties') or {}).get('NAME') or '', [[_ring(r) for r in p if len(r) > 3] for p in ps]))
                found.append((e['year'], shapes))
            _maps.extend(found)
    return _maps


def warm():
    threading.Thread(target=maps, daemon=True).start()


def _inside(ring, x, y):
    w, s, e, n, xs, ys = ring
    if not (w <= x <= e and s <= y <= n):
        return False
    c, x1, y1 = False, xs[-1], ys[-1]
    for x2, y2 in zip(xs, ys):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
        x1, y1 = x2, y2
    return c


def _edge_km(polygon, x, y):
    """How far the point is from the nearest edge of the polygon that holds it, in kilometres, roughly."""
    k, best = math.cos(math.radians(y)), 1e9
    for *_, xs, ys in polygon:
        x1, y1 = (xs[-1] - x) * k, ys[-1] - y
        for a, b in zip(xs, ys):
            x2, y2 = (a - x) * k, b - y
            dx, dy = x2 - x1, y2 - y1
            n = dx * dx + dy * dy
            t = max(0.0, min(1.0, -(x1 * dx + y1 * dy) / n)) if n else 0.0
            d = (x1 + t * dx) ** 2 + (y1 + t * dy) ** 2
            if d < best:
                best = d
            x1, y1 = x2, y2
    return math.sqrt(best) * 111.2


def _at(shapes, lat, lon):
    """(names, km, off) on one map."""
    names, km = [], None
    for name, polygons in shapes:
        for p in polygons:
            if p and _inside(p[0], lon, lat) and not any(_inside(h, lon, lat) for h in p[1:]):
                d = _edge_km(p, lon, lat)
                km = d if km is None else min(km, d)
                if name not in names:
                    names.append(name)
    if len(names) > 1 and '' in names:
        names.remove('')
    off = False
    if not names:
        reach, best = NEAR_KM / 111.2, None
        wide = reach / max(0.05, math.cos(math.radians(lat)))
        for name, polygons in shapes:
            for p in polygons:
                if p and p[0][0] - wide <= lon <= p[0][2] + wide and p[0][1] - reach <= lat <= p[0][3] + reach:
                    d = _edge_km(p[:1], lon, lat)
                    if d < NEAR_KM and (best is None or (not best[1], best[0]) > (not name, d)):
                        best = d, name
        if best:
            km, names, off = best[0], [best[1]], True
    return tuple(names), km, off


@functools.lru_cache(maxsize=256)
def look(lat, lon):
    """[(year, names as the maps write them, km to the nearest edge or None, off)]. A name of '' is land with no name.

    The maps draw coasts roughly, so Istanbul lies in the water on some. When nothing covers the point, the nearest
    shape within NEAR_KM is given, and `off` is True."""
    return [(year, *_at(shapes, lat, lon)) for year, shapes in maps()]


def spans(lat, lon):
    """Neighbouring maps that show the same thing, joined: {names, shown, years, near}."""
    out = []
    for year, names, km, off in look(lat, lon):
        shown = tuple(dict.fromkeys(cite.dn(n, year) if n else '' for n in names))
        if not out or out[-1]['shown'] != shown:
            out.append({'names': names, 'shown': shown, 'years': [], 'near': [], 'off': []})
        out[-1]['years'].append(year)
        if off:
            out[-1]['off'].append(round(km))
        elif km is not None and km < EDGE_KM:
            out[-1]['near'].append((year, max(1, round(km))))
    seen = {}
    for s in out:
        s['back'] = {n: seen[n] for n in s['shown'] if n and n in seen}
        seen.update({n: s['years'][-1] for n in s['shown']})
    return out


def country(lat, lon):
    """The name that the newest map shows at a point, or ''."""
    year, shapes = maps()[-1]
    names = _at(shapes, lat, lon)[0]
    return cite.dn(names[0], year) if names else ''


def label(lat, lon):
    return (f'{abs(lat):.2f}° {"N" if lat >= 0 else "S"}, {abs(lon):.2f}° {"E" if lon >= 0 else "W"}')


def parse(text):
    """'33.312, 44.4' or '33.312 44.4' -> (33.31, 44.4), or None."""
    m = re.fullmatch(r'\s*([+-]?\d{1,3}(?:\.\d{1,12})?)(?:\s*[,;]\s*|\s+)([+-]?\d{1,3}(?:\.\d{1,12})?)\s*', text)
    if not m:
        return None
    lat, lon = round(float(m.group(1)), 2) + 0.0, round(float(m.group(2)), 2) + 0.0
    return (lat, lon) if -90 <= lat <= 90 and -180 <= lon <= 180 else None


def address(lat, lon):
    return f'/at/{lat:.2f},{lon:.2f}/'


def as_json(lat, lon):
    return json.dumps({
        'lat': lat, 'lon': lon, 'page': cite.SITE + address(lat, lon),
        'note': 'What the map snapshots show, not proof of who ruled. Borders are approximate. An empty shows list is sea, or land the map leaves out. '
                'off means that nothing covers the point and the nearest shape within 50 km is given, because coasts are drawn roughly. '
                'An empty name is land the map leaves without a name. edge_km is the distance to the nearest edge of the shape.',
        'maps': [{'year': y, 'shows': [cite.dn(n, y) if n else '' for n in names], 'map_names': list(names),
                  'edge_km': None if km is None else round(km), 'off': off} for y, names, km, off in look(lat, lon)]}, ensure_ascii=False)


def _span_html(s):
    E, years = cite.E, s['years']
    when = cite.fmt_year(years[0]) + (f' to {cite.fmt_year(years[-1])}' if len(years) > 1 else '')
    if not s['names']:
        what = '<span class="fine">nothing drawn here: sea, or land the map leaves out</span>'
    else:
        parts = []
        for n in s['names']:
            shown = cite.dn(n, years[0])
            slug = cite.SLUG_OF.get(n)
            parts.append('<span class="fine">land with no name on the map</span>' if not n else
                         f'<a href="/place/{slug}/">{E(shown)}</a>' if slug else E(shown))
        what = ' and '.join(dict.fromkeys(parts))
        if len(parts) > 1:
            what += ' <span class="fine">(both are drawn here)</span>'
    notes = []
    for n, last in s['back'].items():
        notes.append(f'also shown here on earlier maps, last in {cite.fmt_year(last)}')
    if s['off']:
        notes.append(f'the point lies just off the shape, up to {max(s["off"] + [1])} km' + ('' if len(s['off']) == len(years) else ' on some of these maps'))
    if s['near']:
        km = sorted({k for _, k in s['near']})
        notes.append(f'only {km[0]}' + (f' to {km[-1]}' if len(km) > 1 else '') + ' km from the edge of this shape'
                     + ('' if len(s['near']) == len(years) else ' in ' + ', '.join(cite.fmt_year(y) for y, _ in s['near'])) + ', so the neighbour may be right')
    globe = E(cite.globe_link(years[0], s['names'][0] if s['names'] and s['names'][0] else None))
    maps_ = '1 map' if len(years) == 1 else f'{len(years)} maps'
    return (f'<li><b>{when}</b> · {what}<br><span class="fine">{maps_} · <a href="{globe}">globe</a>'
            + (' · ' + '; '.join(notes) if notes else '') + '</span></li>')


def page(lat, lon):
    E, where, url = cite.E, label(lat, lon), cite.SITE + address(lat, lon)
    rows = spans(lat, lon)
    held = {(n, y) for s in rows for n in s['names'] for y in s['years']}
    entries = [c for c in cite.CHANGES if any((n, y) in held for n in c.get('places', []) for y in c.get('years', []))]
    entries = sorted(entries, key=lambda c: (c['date'], c['id']), reverse=True)
    title = f'One place, every map: {where}'
    total = sum(len(s['years']) for s in rows)
    b = [f'<h1>{E(where)}</h1><p>What each of the {total} maps shows at this point, oldest first. Neighbouring maps that show the same are joined.</p>',
         '<p class="fine">This is what the maps draw, not proof of who ruled. Borders and coasts are approximate, and a map stands for one year: a change can have come '
         'at any time between two of them.</p>',
         '<ul class="pt">' + ''.join(_span_html(s) for s in rows) + '</ul>',
         '<p class="fine">Some maps were made by copying another year\'s and redrawing part of it, so they can carry its mistakes: '
         + ', '.join(f'{cite.fmt_year(y)} from {cite.fmt_year(b)}' for y, b in sorted(cite.YEAR_BASES.items())) + '.</p>',
         f'<p class="fine"><a href="{address(lat, lon)[:-1]}.json">The same as data</a> · <a href="/at/">Another point</a></p>']
    if entries:
        b.append(f'<details><summary>Corrections that touch these places in these years ({len(entries)})</summary>{cite.change_list(entries)}</details>')
    import reports      # it reads this module
    b.append(reports.form('at', address(lat, lon)[4:-1], [(y, reports.words(s['shown'])) for s in rows for y in s['years']])
             + '<p class="fine">Do you have two sources? <a href="https://github.com/sajjaddadashpour/chronoglobe/blob/main/STARTER-TASKS.md">Starter task C12</a> '
             'says how to mend a map yourself.</p>')
    b.append(cite.keep_block(title, url, '; '.join(f'{cite.fmt_year(s["years"][0])}: {" and ".join(n or "no name" for n in s["shown"]) or "nothing"}' for s in rows)))
    b.append(cite.cite_block(title, url, cite.last_changed(entries)))
    return cite.page(title, url, ''.join(b), [('robots', 'noindex')])


HOW = 'You can always give a latitude and a longitude instead, such as 33.31, 44.37.'


def about(p):
    """A few words that tell one match from another."""
    what = p['what']
    if not what:
        land = country(p['lat'], p['lon'])
        what = f'{land} on our newest map' if land else ''
    also = f'also {", ".join(p["other"])}' if p['other'] else ''
    rough = 'only a rough point' if p['rough'] else ''
    return ' · '.join(x for x in (what, also, rough) if x)


def form(problem='', asked='', found=()):
    E = cite.E
    tries = ' · '.join(f'<a href="{address(a, o)}">{E(n)}</a>' for n, a, o in TRY)
    rows = ''.join(f'<li><a href="{address(p["lat"], p["lon"])}">{E(p["name"])}</a> <span class="fine">{E(about(p))} · {label(p["lat"], p["lon"])}</span></li>'
                   for p in found[:towns.LIMIT])
    more = f'<p class="fine">{len(found) - towns.LIMIT} more. Type more of the name to see fewer.</p>' if len(found) > towns.LIMIT else ''
    return cite.page('One place, every map', f'{cite.SITE}/at/',
                     '<h1>One place, every map</h1><p>Give a place and see what every map on Chronoglobe shows there, from the oldest to today.</p>'
                     + (f'<p><b>{E(problem)}</b></p>' if problem else '') + (f'<ul>{rows}</ul>{more}' if rows else '')
                     + '<form action="/at/"><label>A town, or latitude and longitude <input name="q" placeholder="Baghdad" maxlength="80" required size="22" '
                     f'value="{E(asked)}"></label> <button>Show</button></form>'
                     f'<p class="fine">We know only {len(towns.places())} places by name: ancient sites, finds, and towns that other pages here use. Every other place needs numbers.</p>'
                     '<p class="fine">Numbers are in degrees, north and east. South and west take a minus: Cusco is -13.52, -71.97. On the globe, click a place and follow '
                     '“every map at this point” on its card.</p>'
                     f'<h2>Try one</h2><p>{tries}</p>', [('robots', 'noindex')] if asked else None)


def by_name(text, data=False):
    """The answer to a name, as route() gives it."""
    found, one = towns.find(text)
    if data:
        return 200 if found else 404, 'application/json', json.dumps({
            'asked': text, 'note': 'Only names that this site already has a point for. ' + HOW, 'found': len(found),
            'places': [{'name': p['name'], 'other_names': p['other'], 'about': about(p), 'lat': p['lat'], 'lon': p['lon'], 'rough': p['rough'],
                        'page': cite.SITE + address(p['lat'], p['lon'])} for p in found[:towns.LIMIT]]}, ensure_ascii=False)
    if one:
        return 302, 'location', address(one['lat'], one['lon'])
    if not found:
        return 404, 'text/html', form(f'We have no place called “{text}”. {HOW}', text)
    return 200, 'text/html', form(f'{len(found)} places fit “{text}”.' if len(found) > 1 else f'One place fits “{text}”.', text, found)


def route(path, query=''):
    """(status, content type, body or location), or None if the path is not one of these pages."""
    if path == '/at':
        return 301, 'location', '/at/' + ('?' + query if query else '')
    if path == '/at/':
        q = cite.urllib.parse.parse_qs(query)
        lon = q.get('lon') or q.get('lng')
        name = ' '.join((q.get('q') or [''])[0][:80].split())
        asked = name or (q.get('p') or ([f'{q["lat"][0]}, {lon[0]}'] if q.get('lat') and lon else ['']))[0][:80]
        if not asked:
            return 200, 'text/html', form()
        at = parse(asked)
        if at:
            return 302, 'location', address(*at)
        return by_name(name) if name else (400, 'text/html', form('That is not a latitude and a longitude.'))
    m = re.fullmatch(r'/at/([^/]{1,80}?)(\.json|/)?', path)
    if not m:
        return None
    text = cite.urllib.parse.unquote(m.group(1))
    at = parse(text)
    if not at:
        return by_name(' '.join(text.split()), m.group(2) == '.json')
    if m.group(2) == '.json':
        return 200, 'application/json', as_json(*at)
    if path != address(*at):
        return 301, 'location', address(*at)
    return 200, 'text/html', page(*at)
