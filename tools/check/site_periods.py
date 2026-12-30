"""Check public/data/site_periods.json: breaks, later people and whose dates, for the sites on the globe.

    python3 tools/check/site_periods.py

Fields and rules are in data/SCHEMA.md. Exit 1 on a problem.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KINDS = ('empty', 'disputed', 'sporadic', 'later')
DAY = re.compile(r'^\d{4}-\d{2}-\d{2}$')


def _sources(where, srcs):
    if not isinstance(srcs, list) or not srcs:
        return [f'{where}: needs at least one source']
    errs = []
    for x in srcs:
        if not (isinstance(x, dict) and x.get('title') and re.match(r'^(https://|/)[^\s"<>]+$', x.get('url') or '')
                and DAY.match(x.get('opened') or '')):
            errs.append(f'{where}: a source needs a title, an https address and the day it was opened')
    return errs


def validate(data, sites):
    """Every problem in the file, as plain sentences. `sites` is public/data/sites.json."""
    by, errs = {s['qid']: s for s in sites}, []
    for qid, rec in data.get('sites', {}).items():
        s = by.get(qid)
        if s is None:
            errs.append(f'{qid}: not a site on the globe')
            continue
        w = s['title']
        if rec.get('title') != w:
            errs.append(f'{w}: the title here is {rec.get("title")!r}')
        if not rec.get('periods') and not rec.get('dates_from'):
            errs.append(f'{w}: says nothing')
        if 'dates_from' in rec:
            if not rec['dates_from'].get('text'):
                errs.append(f'{w}: dates_from has no text')
            errs += _sources(f'{w}, dates_from', rec['dates_from'].get('sources'))
        if 'position_from' in rec:
            if not rec['position_from'].get('text'):
                errs.append(f'{w}: position_from has no text')
            errs += _sources(f'{w}, position_from', rec['position_from'].get('sources'))
        away = []
        for p in rec.get('periods', []):
            k, a, b = p.get('kind'), p.get('from'), p.get('to')
            where = f'{w}, {k} {a} to {b}'
            if k not in KINDS:
                errs.append(f'{where}: kind must be one of {", ".join(KINDS)}')
                continue
            if set(p) - {'kind', 'from', 'to', 'text', 'sources', 'label', 'still'}:
                errs.append(f'{where}: unknown field')
            if p.get('still') and (k != 'later' or b is not None):
                errs.append(f'{where}: still is for later people with no end year')
            if not p.get('text'):
                errs.append(f'{where}: needs a sentence')
            errs += _sources(where, p.get('sources'))
            if any(y is not None and not isinstance(y, int) for y in (a, b)) or (a is None and b is not None):
                errs.append(f'{where}: years are whole numbers, or null when the source gives none')
                continue
            if a is not None and b is not None and a >= b:
                errs.append(f'{where}: ends before it starts')
            if k != 'later' and (a is None or b is None):
                errs.append(f'{where}: needs both years')
            elif k in ('empty', 'disputed') and not (s['start'] <= a and b <= s['end']):
                errs.append(f'{where}: outside the main dates {s["start"]} to {s["end"]}')
            elif k == 'later' and a is not None and a < s['end']:
                errs.append(f'{where}: starts before the main dates end in {s["end"]}')
            elif k == 'sporadic' and a < s['end']:
                errs.append(f'{where}: sporadic is for years after the main dates')
            if k in ('empty', 'disputed') and a is not None and b is not None:
                errs += [f'{where}: overlaps {c} to {d}' for c, d in away if a < d and c < b]
                away.append((a, b))
    return errs


def main():
    def read(name):
        with open(os.path.join(ROOT, 'public', 'data', name), encoding='utf-8') as fh:
            return json.load(fh)
    data = read('site_periods.json')
    errs = validate(data, read('sites.json'))
    print('\n'.join(errs) or f'{len(data["sites"])} sites with periods or sources for their dates: no problems')
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main())
