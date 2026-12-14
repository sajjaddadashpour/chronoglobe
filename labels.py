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

# Atlas source notes start "Tier: <tier>. Consulted: <yes|no|landing|abstract>[ - via <how>]".
# The tier may itself contain full stops ("superseded by C. E. Bosworth"), so read up to ". Consulted:".
_TIER = re.compile(r'Tier:\s*(.+?)\.\s*Consulted:', re.S)
_TIER_ALONE = re.compile(r'Tier:\s*([^.]+)\.')
_CONSULTED = re.compile(r'Consulted:\s*([A-Za-z]+)([^\n]{0,120})')
# "yes - via web search result text" (or any note after "yes" naming a snippet, search result,
# abstract or landing page) means only that was seen: not an opened source. Fails closed.
_WEAK_VIA = re.compile(r'web search|search result|snippet|abstract|landing', re.I)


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
    t = _TIER.search(note) or _TIER_ALONE.search(note)
    c = _CONSULTED.search(note)
    tier = ' '.join(t.group(1).split()).lower() if t else ''
    consulted = c.group(1).strip().lower() if c else ''
    if consulted == 'yes' and _WEAK_VIA.search(c.group(2)):
        consulted = 'snippet'
    return tier, consulted


def is_checking_source(tier, consulted):
    """True when a source we opened is scholarly or primary enough to stand behind a label.

    Fails closed: an unknown tier, a source we did not open, or one we saw only as a landing
    page, an abstract or a search snippet does not count. A tier counts when it is a checking
    tier exactly, or that tier with a note in brackets that does not point at Wikipedia.
    """
    if consulted != 'yes':
        return False
    tier = (tier or '').lower()
    if 'wikipedia' in tier:
        return False
    return any(tier == t or tier.startswith(t + ' (') for t in SPEC['atlas']['checking_tiers'])


def atlas_label(confidence, source_ids, sources, contested=False):
    """Public label for one Chronoglobe Atlas record.

    confidence: the record's atlas label (attested, scholarly-consensus, estimate,
    reconstructed, contested, legendary). source_ids: the ids it cites. sources: id ->
    {"tier", "consulted"} as carried in the built chunk. contested: the build marks a record
    contested when it carries alternative readings even if its atlas label is not "contested".
    """
    rules = SPEC['atlas']
    rule = rules['rules'].get(confidence) if isinstance(confidence, str) else None
    if not isinstance(rule, dict) or 'label' not in rule:
        raise UnknownLabel(f'atlas label {confidence!r} has no rule in labels.json')
    basis = 'Chronoglobe Atlas: ' + confidence.replace('-', ' ')
    if contested and rule['label'] == 'confirmed':
        alt = rules['with_alternatives']
        return _make(alt['label'], basis, alt.get('why'), rule.get('dates'))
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
    rule = table.get(value) if isinstance(value, str) else None
    if not isinstance(rule, dict):
        raise UnknownLabel(f'{kind} confidence {value!r} has no rule in labels.json')
    return _make(rule['label'], rule.get('basis'), rule.get('why'))
