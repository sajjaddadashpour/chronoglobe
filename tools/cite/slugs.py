#!/usr/bin/env python3
"""Keep data/cite/places.json: the permanent address (slug) of every place page.

A place page lives at /place/<slug>/. Once a slug is given to a map name it is never changed or
reused, so a citation keeps working. This script only adds: a new map name gets a new slug, a name
that leaves the map keeps its slug (its page then says so). It never renames or drops an entry.

Slug rule for a new name: lower-case ASCII (accents folded, e.g. "Aragón" -> "aragon"), runs of
anything else become "-". If that slug is taken, "-2", "-3"... are added. Names with no letter or
digit (blank or "?" in the source map) get no page.

An archaeological site page lives at /site/<slug>/ under the same rule (data/cite/sites.json). It is
keyed by Wikidata id, so a site keeps its address when Wikipedia renames its article.

Usage: python3 tools/cite/slugs.py [--check]   (--check fails if a map name has no slug yet)
"""
import json
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REG = os.path.join(ROOT, 'data', 'cite', 'places.json')
SITE_REG = os.path.join(ROOT, 'data', 'cite', 'sites.json')
SITES = os.path.join(ROOT, 'public', 'data', 'sites.json')
SEARCH = os.path.join(ROOT, 'public', 'data', 'search.json')
DOC = ('Permanent addresses of place pages (/place/<slug>/), one per map name. Append-only: a slug is '
       'never changed, removed or given to another name. Written by tools/cite/slugs.py; see docs/citing.md.')


SITE_DOC = ('Permanent addresses of archaeological site pages (/site/<slug>/): slug to Wikidata id. Append-only, like '
            'places.json. Written by tools/cite/slugs.py; see docs/citing.md.')


def base_slug(name):
    s = unicodedata.normalize('NFKD', name).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')[:80]


def map_names(search_path=SEARCH):
    with open(search_path, encoding='utf-8') as fh:
        return [n for n, _ in json.load(fh)['polities']]


def load(path=REG):
    if not os.path.exists(path):
        return {}
    with open(path, encoding='utf-8') as fh:
        return json.load(fh)['places']


def extend(places, names):
    """Return (places with a slug for every name, list of new slugs). Never changes an old entry."""
    out = dict(places)
    have = set(out.values())
    added = []
    for n in sorted(names):
        if n in have:
            continue
        b = base_slug(n)
        if not b:
            continue
        s, i = b, 2
        while s in out:
            s, i = f'{b}-{i}', i + 1
        out[s] = n
        have.add(n)
        added.append(s)
    return out, added


def load_sites(path=SITE_REG):
    if not os.path.exists(path):
        return {}
    with open(path, encoding='utf-8') as fh:
        return json.load(fh)['sites']


def extend_sites(slugs, sites):
    """Return (slug -> Wikidata id for every site, list of new slugs). Never changes an old entry."""
    out, have, added = dict(slugs), set(slugs.values()), []
    for s in sorted(sites, key=lambda s: s['title']):
        if s['qid'] in have:
            continue
        b = base_slug(s['title']) or s['qid'].lower()
        slug, i = b, 2
        while slug in out:
            slug, i = f'{b}-{i}', i + 1
        out[slug] = s['qid']
        have.add(s['qid'])
        added.append(slug)
    return out, added


def site_records(path=SITES):
    with open(path, encoding='utf-8') as fh:
        return json.load(fh)


def save_sites(sites, path=SITE_REG):
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump({'_doc': SITE_DOC, 'sites': dict(sorted(sites.items()))}, fh, ensure_ascii=False, indent=0)
        fh.write('\n')


def save(places, path=REG):
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump({'_doc': DOC, 'places': dict(sorted(places.items()))}, fh, ensure_ascii=False, indent=0)
        fh.write('\n')


def main(argv):
    old = load()
    new, added = extend(old, map_names())
    sites, site_added = extend_sites(load_sites(), site_records())
    if '--check' in argv:
        if added:
            print('map names without a permanent page address:', ', '.join(new[s] for s in added[:10]),
                  '- run python3 tools/cite/slugs.py')
            return 1
        if site_added:
            print('sites without a permanent page address:', ', '.join(site_added[:10]), '- run python3 tools/cite/slugs.py')
            return 1
        return 0
    save(new)
    save_sites(sites)
    print(len(sites), 'site slugs,', len(site_added), 'new')
    print(len(new), 'place slugs,', len(added), 'new')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
