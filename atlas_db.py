"""Resolve a map name and year to a pinned Chronoglobe Atlas polity, if one covers it.

public/atlas/index.json is built by tools/atlas/build.py. This module only reads it.
A name the basemap already uses keeps the site's year routing (data/polities.json);
the atlas id comes from the old chronoglobe id (docs/<region>/POLITIES.md) and from
draft ids in docs/<region>/ID_MAP.md. See docs/atlas.md.
"""
import json, os

ROOT = os.path.dirname(os.path.abspath(__file__))
INDEX_PATH = os.path.join(ROOT, 'public', 'atlas', 'index.json')

def _load():
    if not os.path.isfile(INDEX_PATH):
        return {}
    with open(INDEX_PATH, encoding='utf-8') as fh:
        return json.load(fh)

INDEX = _load()
OLD = INDEX.get('old_ids') or {}
POL = INDEX.get('polities') or {}

def reload():
    global INDEX, OLD, POL
    INDEX = _load()
    OLD = INDEX.get('old_ids') or {}
    POL = INDEX.get('polities') or {}

def chunk_url(atlas_id):
    meta = POL.get(atlas_id) or {}
    rel = meta.get('file')
    if not rel:
        return None
    fp = os.path.join(ROOT, 'public', 'atlas', rel)
    if not os.path.isfile(fp):
        return None
    return '/atlas/' + rel

def resolve(name, year):
    """Atlas polity id for this map name and year, or None to keep the old card."""
    if not OLD:
        return None
    import rulers_db
    polity = rulers_db.polity_for(name, year)
    if polity and polity['id'] in OLD:
        aid = OLD[polity['id']]
        return aid if chunk_url(aid) else None
    # A snapshot label that missed every span stays on the old card.
    # Draft ids (polity/safavid) and old ids passed by name resolve directly.
    if name in rulers_db.REG.get('snapshots', {}):
        return None
    aid = OLD.get(name)
    if aid and chunk_url(aid):
        return aid
    return None
