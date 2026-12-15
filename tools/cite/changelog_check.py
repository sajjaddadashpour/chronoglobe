#!/usr/bin/env python3
"""Check the dated change log and the permanent page addresses.

Always:
  - data/changelog.json is well formed: unique ids, real dates (not in the future), a known kind,
    a summary, places that have a page, snapshot years, site titles that exist, sources as strings.
  - every map name has a permanent address in data/cite/places.json (tools/cite/slugs.py).

With --base <git ref> (CI passes the pull request's base branch):
  - a change to any data file needs at least one new change-log entry in the same pull request;
  - no change-log entry may be removed, and no permanent address may be removed or pointed elsewhere.

Usage: python3 tools/cite/changelog_check.py [--base origin/main]
Exit 1 with a list of problems, else 0. See docs/citing.md.
"""
import datetime
import fnmatch
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import slugs  # noqa: E402

LOG = 'data/changelog.json'
PLACES = 'data/cite/places.json'
KINDS = ('correction', 'addition', 'removal')
ID = re.compile(r'^\d{4}-\d{2}-\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*$')
# Files whose change alters what the site shows as history. The change log and the address
# registry themselves are not data.
DATA = ('data/*', 'public/data/*', 'public/atlas/*', 'tools/sites_curated.json', 'tools/nations.json')
NOT_DATA = (LOG, PLACES)


def _read(path):
    with open(os.path.join(ROOT, path), encoding='utf-8') as fh:
        return json.load(fh)


def validate(log, places, years, sites, today=None):
    today = today or datetime.datetime.now(datetime.timezone.utc).date()
    names = set(places.values())
    errs, seen, prev = [], set(), ''
    entries = log.get('entries')
    if not isinstance(entries, list):
        return ['changelog: "entries" must be a list']
    for i, e in enumerate(entries):
        where = f'changelog entry {i} ({e.get("id", "no id")})'
        if not isinstance(e.get('id'), str) or not ID.match(e['id']):
            errs.append(f'{where}: id must look like YYYY-MM-DD-short-name')
        elif e['id'] in seen:
            errs.append(f'{where}: id is used twice')
        else:
            seen.add(e['id'])
        try:
            d = datetime.date.fromisoformat(e.get('date', ''))
            if d > today:
                errs.append(f'{where}: date {d} is in the future')
            if isinstance(e.get('id'), str) and not e['id'].startswith(e['date']):
                errs.append(f'{where}: id must start with its date')
            if e['date'] < prev:
                errs.append(f'{where}: entries must be in date order, oldest first')
            prev = e['date']
        except (TypeError, ValueError):
            errs.append(f'{where}: date must be YYYY-MM-DD')
        if e.get('kind') not in KINDS:
            errs.append(f'{where}: kind must be one of {", ".join(KINDS)}')
        if not isinstance(e.get('summary'), str) or len(e['summary'].strip()) < 10:
            errs.append(f'{where}: summary is missing')
        for n in e.get('places', []):
            if n not in names:
                errs.append(f'{where}: place {n!r} is not a map name with a page')
        for y in e.get('years', []):
            if y not in years:
                errs.append(f'{where}: {y} is not a snapshot year')
        for s in e.get('sites', []):
            if s not in sites:
                errs.append(f'{where}: site {s!r} is not in public/data/sites.json')
        src = e.get('sources')
        if not isinstance(src, list) or not all(isinstance(x, str) and x.strip() for x in src):
            errs.append(f'{where}: sources must be a list of the sources the pull request cited')
        if 'pr' in e and e['pr'] is not None and not (isinstance(e['pr'], int) and e['pr'] > 0):
            errs.append(f'{where}: pr must be a pull request number')
        if not (e.get('places') or e.get('years') or e.get('sites')):
            errs.append(f'{where}: name at least one place, year or site it changed')
    return errs


def is_data(path):
    return path not in NOT_DATA and any(fnmatch.fnmatch(path, p) for p in DATA)


def _git(*a):
    return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def against_base(base, log, places):
    errs = []
    changed = [f for f in _git('diff', '--name-only', f'{base}...HEAD').splitlines() if f]
    try:
        old_log = json.loads(_git('show', f'{base}:{LOG}'))
    except subprocess.CalledProcessError:
        old_log = {'entries': []}
    try:
        old_places = json.loads(_git('show', f'{base}:{PLACES}'))['places']
    except subprocess.CalledProcessError:
        old_places = {}
    old_ids = {e['id'] for e in old_log.get('entries', [])}
    new_ids = {e.get('id') for e in log.get('entries', [])}
    data = [f for f in changed if is_data(f)]
    if data and not (new_ids - old_ids):
        errs.append('this pull request changes data (' + ', '.join(data[:5]) + (' ...' if len(data) > 5 else '')
                    + f') but adds no entry to {LOG}; add a dated entry saying what changed and its sources')
    for i in sorted(old_ids - new_ids):
        errs.append(f'change-log entry {i} was removed; entries are permanent (add a new entry instead)')
    for s, n in old_places.items():
        if places.get(s) != n:
            errs.append(f'permanent address /place/{s}/ was removed or changed (was {n!r}); addresses are permanent')
    return errs


def main(argv):
    base = argv[argv.index('--base') + 1] if '--base' in argv else None
    log, places = _read(LOG), _read(PLACES)['places']
    years = set(_read('public/data/search.json')['years'])
    sites = {s['title'] for s in _read('public/data/sites.json')}
    errs = validate(log, places, years, sites)
    _, missing = slugs.extend(places, slugs.map_names())
    if missing:
        errs.append(f'{len(missing)} map names have no permanent address; run python3 tools/cite/slugs.py')
    if base:
        errs += against_base(base, log, places)
    for e in errs:
        print('!', e)
    print(f'{len(log["entries"])} change-log entries, {len(places)} place addresses: '
          + ('OK' if not errs else f'{len(errs)} problem(s)'))
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
