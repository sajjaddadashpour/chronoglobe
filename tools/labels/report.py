#!/usr/bin/env python3
"""Count every record the site shows by its public confidence label (docs/labels.md).

Reads the site's own data layer and the built atlas chunks, gives each record its label through
labels.py, and prints one table per kind. Exits 1 if any record has a confidence value that the
label system has no rule for, so a new vocabulary cannot reach the site unlabelled.

    python3 tools/labels/report.py [--markdown FILE]
"""
from __future__ import annotations

import argparse
import collections
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import labels  # noqa: E402


def _json(*parts):
    with open(os.path.join(ROOT, *parts), encoding='utf-8') as fh:
        return json.load(fh)


def records():
    """Yield (kind, record id, label dict) for every record the site can show."""
    for path in sorted(glob.glob(os.path.join(ROOT, 'data', 'rulers', '*.json'))):
        doc = _json(path)
        for i, r in enumerate(doc.get('records', [])):
            yield 'ruler', f"{doc['polity_id']}#{i}", labels.site_label('ruler', r.get('confidence'))
    for path in sorted(glob.glob(os.path.join(ROOT, 'data', 'capitals', '*.json'))):
        doc = _json(path)
        for i, r in enumerate(doc.get('records', [])):
            yield 'capital', f"{doc['polity_id']}#{i}", labels.site_label('capital', r.get('confidence'))
    for p in _json('data', 'polities.json')['polities']:
        yield 'polity', p['id'], labels.site_label('polity', 'registry')
    for s in _json('public', 'data', 'sites.json'):
        # Every site in sites.json is dated approximately; the file has no other confidence field.
        yield 'site', s['title'], labels.site_label('site', 'approximate' if s.get('approx') else None)
    for v in _json('public', 'data', 'inventions.json')['items']:
        yield 'invention', v['title'], labels.site_label('invention', v.get('confidence'))
    for f in _json('public', 'data', 'cultures.json')['features']:
        props = f.get('properties') or {}
        yield 'culture', props.get('NAME'), labels.site_label('culture', props.get('confidence'))
    for n in _json('public', 'data', 'nations.json')['nations']:
        yield 'homeland', n['title'], labels.site_label('homeland', 'approximate')
    seen = set()
    for year, points in sorted(_json('public', 'data', 'au_peoples.json')['years'].items()):
        for n in points:
            if n['name'] not in seen:
                seen.add(n['name'])
                yield 'homeland', n['name'], labels.site_label('homeland', 'approximate')
    for e in _json('public', 'data', 'leads.json')['items']:
        yield 'lead', e['id'], labels.site_label('lead', e.get('label'))
    for path in sorted(glob.glob(os.path.join(ROOT, 'public', 'atlas', 'p', '*.json'))):
        chunk = _json(path)
        pid = chunk['polity']['id']
        rows = [('atlas polity', chunk['polity'])]
        rows += [(f'atlas {k[:-1] if k != "governance" else k}', r) for k in ('rulers', 'capitals', 'governance') for r in chunk[k]]
        for kind, r in rows:
            want = labels.atlas_label(r.get('confidence'), r.get('sources'), chunk['sources'], r.get('contested'))
            if r.get('label') != want:
                raise labels.UnknownLabel(f'{pid}: {r.get("id")} carries {r.get("label")!r}, labels.json gives {want!r}; rerun tools/atlas/build.py')
            yield kind, r.get('id'), r['label']


def table(rows):
    counts = collections.Counter((kind, lab['key']) for kind, _, lab in rows)
    kinds = list(dict.fromkeys(kind for kind, _, _ in rows))
    head = '| Kind | ' + ' | '.join(labels.NAMES[k] for k in labels.KEYS) + ' | All |'
    out = [head, '|' + '---|' * (len(labels.KEYS) + 2)]
    for kind in kinds:
        cells = [counts.get((kind, k), 0) for k in labels.KEYS]
        out.append(f'| {kind} | ' + ' | '.join(str(c) for c in cells) + f' | {sum(cells)} |')
    total = [sum(counts.get((kind, k), 0) for kind in kinds) for k in labels.KEYS]
    out.append('| **all** | ' + ' | '.join(str(c) for c in total) + f' | {sum(total)} |')
    return '\n'.join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--markdown', help='also write the table to this file')
    args = ap.parse_args(argv)
    try:
        rows = list(records())
    except labels.UnknownLabel as err:
        print(f'labels: {err}', file=sys.stderr)
        return 1
    text = '## Confidence labels\n\nEvery record the site can show, by its one public label (docs/labels.md).\n\n' + table(rows) + '\n'
    print(text)
    if args.markdown:
        with open(args.markdown, 'w', encoding='utf-8') as fh:
            fh.write(text)
    return 0


if __name__ == '__main__':
    sys.exit(main())
