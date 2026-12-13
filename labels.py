"""Chronoglobe's one confidence label system.

Every record the site shows gets exactly one public label from public/data/labels.json:
confirmed, debated, unconfirmed lead, retracted claim, or not yet checked. This module turns
each data source's own vocabulary into that label and refuses anything it does not know.
See docs/labels.md.

A label is a small dict: {"key", "name", "basis", "why"} and, for an atlas date that is worked
out rather than read off a source, "dates": "estimated" or "reconstructed".
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(ROOT, 'public', 'data', 'labels.json')


def _load(path=PATH):
    with open(path, encoding='utf-8') as fh:
        return json.load(fh)


SPEC = _load()
NAMES = {x['key']: x['name'] for x in SPEC['labels']}
KEYS = tuple(NAMES)

# Atlas source notes start "Tier: <tier>. Consulted: <yes|no|landing|abstract>".
_TIER = re.compile(r'Tier:\s*([^.]+)\.')
_CONSULTED = re.compile(r'Consulted:\s*([A-Za-z]+)')


class UnknownLabel(ValueError):
    """A data source used a confidence value this system has no rule for."""


def _make(key, basis=None, why=None, dates=None):
    if key not in NAMES:
        raise UnknownLabel(f'labels.json has no label {key!r}')
    out = {'key': key, 'name': NAMES[key]}
    if basis:
        out['basis'] = basis
    if why:
        out['why'] = why
    if dates:
        out['dates'] = dates
    return out


def source_check(note):
    """(tier, consulted) read from an atlas source note; empty strings when absent."""
    note = note or ''
    t = _TIER.search(note)
    c = _CONSULTED.search(note)
    return (t.group(1).strip().lower() if t else '', c.group(1).strip().lower() if c else '')


def is_checking_source(tier, consulted):
    """True when a source we opened is scholarly or primary enough to stand behind a label.

    Fails closed: an unknown tier, a source we did not open, or one we saw only as a landing
    page or an abstract does not count.
    """
    if consulted != 'yes':
        return False
    tier = (tier or '').lower()
    return any(tier == t or tier.startswith(t + ' ') or tier.startswith(t + '(')
               for t in SPEC['atlas']['checking_tiers'])


def atlas_label(confidence, source_ids, sources):
    """Public label for one Chronoglobe Atlas record.

    confidence: the record's atlas label (attested, scholarly-consensus, estimate,
    reconstructed, contested, legendary). source_ids: the ids it cites. sources: id ->
    {"tier", "consulted"} as carried in the built chunk.
    """
    rules = SPEC['atlas']
    rule = rules['rules'].get(confidence) if isinstance(confidence, str) else None
    if not isinstance(rule, dict) or 'label' not in rule:
        raise UnknownLabel(f'atlas label {confidence!r} has no rule in labels.json')
    basis = 'Chronoglobe Atlas: ' + confidence.replace('-', ' ')
    if rule.get('needs_checking_source'):
        ok = any(is_checking_source((sources.get(s) or {}).get('tier'), (sources.get(s) or {}).get('consulted'))
                 for s in source_ids or ())
        if not ok:
            miss = rules['no_checking_source']
            return _make(miss['label'], basis, miss.get('why'), rule.get('dates'))
    return _make(rule['label'], basis, rule.get('why'), rule.get('dates'))


def site_label(kind, value):
    """Public label for a record from the site's own data layer.

    kind: ruler, capital, polity, site, invention, culture or lead. value: that record's own
    confidence word (for a lead, its register label).
    """
    table = SPEC['site'].get(kind)
    if not isinstance(table, dict) or kind.startswith('_'):
        raise UnknownLabel(f'no site record kind {kind!r} in labels.json')
    rule = table.get(value)
    if not isinstance(rule, dict):
        raise UnknownLabel(f'{kind} confidence {value!r} has no rule in labels.json')
    return _make(rule['label'], rule.get('basis'), rule.get('why'))
