"""Something wrong on a map? A visitor says which place, which year and what kind of mistake. Python 3 stdlib only.

    POST /api/report         at=33.31,44.37 or place=<slug>, year=1500, wrong=<one of KINDS>, and until=1600 when later
                             maps have the same mistake; form fields or JSON
    /reports/                what has been reported, newest first
    /reports.json            the same as data

A report is a few choices and nothing else: no text, no name, no address, no sources. So there is nothing private to keep and
nothing to moderate, and the list can be public. It is a place to look, not a correction: that still needs two sources (starter
task C12). The server adds what the map showed that day, so the list can say when the map has changed since.
"""
import collections
import datetime
import json
import os
import threading
import urllib.parse

import cite
import point

KINDS = collections.OrderedDict([
    ('holder', 'Somebody else held this place'),
    ('early', 'The name is too early for this year'),
    ('late', 'The name is too late for this year'),
    ('word', 'The name is spelled or worded wrongly'),
    ('border', 'The border is plainly in the wrong place'),
    ('nameless', 'It has no name here, and people are known'),
])
MAX_BODY = 2000
PER_HOUR = 40           # from one address
MAX_ROWS = 20000        # about 3 MB. Then the oldest stay and new ones are refused, until somebody has gone through them
DAILY_MAX = int(os.environ.get('REPORT_DAILY_MAX', '500'))
LISTED = 200
_lock = threading.Lock()


class Refused(Exception):
    def __init__(self, code, text):
        super().__init__(text)
        self.code = code


def _file():
    return os.path.join(os.environ.get('QUEUE_DIR', os.path.join(cite.ROOT, 'queue')), 'reports.jsonl')


def rows():
    """Every report, oldest first. A line that is cut short is skipped."""
    out = []
    try:
        with open(_file(), encoding='utf-8') as fh:
            for line in fh:
                try:
                    out.append(json.loads(line))
                except ValueError:
                    continue
    except FileNotFoundError:
        pass
    return out


def shown(r):
    """What the map shows a reader there now: names, '' for land with no name, [] for nothing. For a page: its name, or []."""
    if 'place' in r:
        name = cite.PLACES.get(r['place'])
        return [cite.dn(name, r['year'])] if r['year'] in cite.NAME_YEARS.get(name, []) else []
    names = next((n for y, n, _, _ in point.look(*r['at']) if y == r['year']), ())
    return [cite.dn(n, r['year']) if n else '' for n in names]


def read(fields):
    """A checked report from what was sent, or Refused with a sentence that says what to send."""
    get = lambda k: str(fields.get(k) or '').strip()[:80]
    r = {}
    if get('at'):
        at = point.parse(get('at'))
        if not at:
            raise Refused(400, 'at must be a latitude and a longitude, such as 33.31,44.37.')
        r['at'] = list(at)
    elif get('place'):
        if get('place') not in cite.PLACES:
            raise Refused(400, 'place must be the last part of a page address here, such as mughal-empire.')
        r['place'] = get('place')
    else:
        raise Refused(400, 'Say where: at=33.31,44.37 or place=mughal-empire.')
    try:
        r['year'] = int(get('year'))
    except ValueError:
        r['year'] = None
    if r['year'] not in cite.YEARS:
        raise Refused(400, 'Pick the year of one of our maps. BC years are negative: ' + ', '.join(map(str, cite.YEARS)) + '.')
    if 'place' in r and r['year'] not in cite.NAME_YEARS.get(cite.PLACES[r['place']], []):
        raise Refused(400, 'That name is not on the map of that year.')
    if get('until'):
        try:
            last = int(get('until'))
        except ValueError:
            last = None
        if last not in cite.YEARS or last < r['year']:
            raise Refused(400, 'until is the last map with the same mistake: the year of one of our maps, not before the first.')
        if last > r['year']:
            r['until'] = last
    if get('wrong') not in KINDS:
        raise Refused(400, 'Say what is wrong: ' + ', '.join(f'{k} ({v})' for k, v in KINDS.items()) + '.')
    r['wrong'] = get('wrong')
    return r


def add(fields):
    """Keep one report and give it back with what the map shows. The same report on the same day is kept once."""
    r = read(fields)
    today = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d')
    r.update(shown=shown(r), day=today)
    with _lock:
        have = rows()
        if r in have:
            return r
        if len(have) >= MAX_ROWS or sum(x.get('day') == today for x in have) >= DAILY_MAX:
            raise Refused(503, 'The list of reports is full for now. Please try again another day.')
        os.makedirs(os.path.dirname(_file()), exist_ok=True)
        with open(_file(), 'a', encoding='utf-8') as fh:
            fh.write(json.dumps(r, ensure_ascii=False) + '\n')
    return r


def grouped():
    """Reports of the same thing joined, the newest first: {at or place, year, wrong, was, now, changed, times, last, page}."""
    out = collections.OrderedDict()
    for r in rows():
        try:
            key = (tuple(r['at']) if 'at' in r else r['place'], r['year'], r.get('until'), r['wrong'])
            g = out.pop(key, None) or {**{k: r[k] for k in ('at', 'place', 'year', 'until', 'wrong') if k in r}, 'times': 0}
            g.update(was=r['shown'], last=r['day'], times=g['times'] + 1)
            out[key] = g
        except (KeyError, TypeError):
            continue
    return list(out.values())[::-1]


def _finish(g):
    now = shown(g)
    path = point.address(*g['at']) if 'at' in g else f'/place/{g["place"]}/'
    return {**g, 'now': now, 'changed': now != g['was'], 'page': cite.SITE + path}


def when(r):
    return f'map of {cite.fmt_year(r["year"])}' if 'until' not in r else f'maps of {cite.fmt_year(r["year"])} to {cite.fmt_year(r["until"])}'


def words(names):
    return ' and '.join(n or 'land with no name' for n in names) or 'nothing'


def form(where, value, years):
    """The form for one page. where is 'at' or 'place'; years are the maps to choose from, as (year, what it shows)."""
    E = cite.E
    opts = ''.join(f'<option value="{y}">{E(cite.fmt_year(y))}{E(": " + s) if s else ""}</option>' for y, s in years)
    kinds = ''.join(f'<option value="{k}">{E(v)}</option>' for k, v in KINDS.items() if k != 'nameless' or where == 'at')
    style = 'style="font:15px system-ui;max-width:100%;padding:6px;margin:4px 0;background:#0f1420;color:#e6e1d3;border:1px solid #2a3142"'
    return ('<details id="report"><summary>Something wrong here? Tell us</summary>'
            f'<form method="post" action="/api/report"><input type="hidden" name="{where}" value="{E(value)}">'
            f'<p><label>On the map of<br><select name="year" required {style}><option value="">choose a map</option>{opts}</select></label></p>'
            f'<p><label>The same on later maps, up to<br><select name="until" {style}><option value="">only on that one</option>{opts}</select></label></p>'
            f'<p><label>What is wrong<br><select name="wrong" required {style}><option value="">choose</option>{kinds}</select></label></p><p><button {style}>Report it</button></p>'
            '<p class="fine">These choices are all we keep: no name, no address and no text. Your report joins '
            '<a href="/reports/">the public list</a> of places to look at again.</p></form></details>')


def thanks(r):
    E, g = cite.E, _finish({**r, 'was': r['shown']})
    back = g['page'][len(cite.SITE):]
    return cite.page('Reported', f'{cite.SITE}/reports/',
                     f'<h1>Thank you</h1><p>Noted: the map of {E(cite.fmt_year(r["year"]))} shows {E(words(r["shown"]))} there, and you said of the {E(when(r))}: '
                     f'{E(KINDS[r["wrong"]].lower())}.</p><p>It is on <a href="/reports/">the list</a> now. Nobody can promise when it is looked at, and a map changes '
                     f'only when two sources agree. If you have them, <a href="{cite.REPO}/blob/main/STARTER-TASKS.md">starter task C12</a> says how to mend it '
                     f'yourself.</p><p><a href="{E(back)}">Back to where you were</a></p>', [('robots', 'noindex')])


def problem(text):
    return cite.page('Not reported', f'{cite.SITE}/reports/', f'<h1>That did not work</h1><p>{cite.E(text)}</p>', [('robots', 'noindex')])


def as_json():
    return json.dumps({
        'note': 'Places where a visitor said that a map looks wrong. A place to look, not a correction and not evidence. was is what the map showed when it was '
                'reported, now is what it shows today; an empty string is land with no name. Send one with POST /api/report: at or place, year, wrong, and until if later maps have it too.',
        'wrong': KINDS, 'reports': [_finish(g) for g in grouped()[:LISTED]]}, ensure_ascii=False)


def listing():
    E, all_ = cite.E, grouped()
    out = []
    for g in map(_finish, all_[:LISTED]):
        where = point.label(*g['at']) if 'at' in g else cite.PLACES[g['place']]
        out.append(f'<li><a href="{E(g["page"][len(cite.SITE):])}">{E(where)}</a>, {E(when(g))}: {E(words(g["was"]))}. '
                   f'<b>{E(KINDS[g["wrong"]])}.</b> <span class="fine">{E(g["last"])}' + (f' · {g["times"]} times' if g['times'] > 1 else '')
                   + (f' · the map has changed since, and shows {E(words(g["now"]))}' if g['changed'] else '') + '</span></li>')
    more = f'<p class="fine">The newest {LISTED} of {len(all_)}.</p>' if len(all_) > LISTED else ''
    return cite.page('Reported by visitors', f'{cite.SITE}/reports/',
                     '<h1>Reported by visitors</h1><p>Places where somebody said that a map looks wrong. This is a list of places to look at again. It proves '
                     'nothing, and a map changes only when two sources agree.</p>' + (f'<ul>{"".join(out)}</ul>{more}' if out else '<p>Nothing yet.</p>')
                     + f'<p>To report something, open <a href="/at/">a point on every map</a> or the page of a place, and look for “Something wrong here?”. It takes ' + str(PER_HOUR) + ' reports an hour from one visitor. To mend one, see '
                     f'<a href="{cite.REPO}/blob/main/STARTER-TASKS.md">starter task C12</a>. <a href="/reports.json">The same as data</a>.</p>',
                     [('robots', 'noindex')])


def route(path):
    if path == '/reports':
        return 301, 'location', '/reports/'
    if path == '/reports/':
        return 200, 'text/html', listing()
    if path == '/reports.json':
        return 200, 'application/json', as_json()
    return None


def too_many(ctype):
    text = f'We take {PER_HOUR} reports an hour from one visitor, and you have sent that many. Please go on in an hour. What you sent before is on the list.'
    return (429, 'application/json', json.dumps({'error': text}, ensure_ascii=False)) if 'json' in (ctype or '') else (429, 'text/html', problem(text))


def post(body, ctype):
    """(status, content type, body) for POST /api/report. Data is answered with data, a form with a page."""
    data = 'json' in (ctype or '')
    try:
        try:
            text = body.decode('utf-8')
            fields = json.loads(text) if data else {k: v[0] for k, v in urllib.parse.parse_qs(text).items()}
        except ValueError:
            raise Refused(400, 'That could not be read.') from None
        if not isinstance(fields, dict):
            raise Refused(400, 'Send fields: at or place, year, wrong.')
        r = add(fields)
    except Refused as e:
        return (e.code, 'application/json', json.dumps({'error': str(e)}, ensure_ascii=False)) if data else (e.code, 'text/html', problem(str(e)))
    if data:
        return 200, 'application/json', json.dumps({'reported': r, 'list': cite.SITE + '/reports/'}, ensure_ascii=False)
    return 200, 'text/html', thanks(r)
