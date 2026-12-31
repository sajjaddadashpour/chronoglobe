"""What the spoken guide of a place says: every piece of text that has a clip of its own, by the name of that clip."""
import hashlib
import json


def pieces(p):
    """{clip: (what the page shows, the last sentence before how we know, or None)}. Viewer.mjs gives the clips the same names."""
    def said(x, *before):
        return ' '.join([*before, *([x['text']] if isinstance(x['text'], str) else x['text'])])
    out = {f'{ph}-{i}': (s['text'], s['know']) for ph, stops in p['path'].items() for i, s in enumerate(stops)}
    for r in p.get('roads', []):
        name, hub = r['id'], r['hub']
        out.update({f'{name}-lead-{i}': (said(s), '') for i, s in enumerate(r['lead'])})
        out[f'{name}-hub'] = (said(hub), '')
        out.update({f'{name}-ask-{i}': (said(q, q['ask']), '') for i, q in enumerate(hub['asks'])})
        out.update({f'{name}-people-{q["d"]}': (said(q, q['name'] + ('' if q['name'].endswith('?') else '.')), '') for q in r.get('peoples', [])})
        out.update({f'{name}-{w["id"]}-{i}': (said(s), '') for w in r['ways'] for i, s in enumerate(w['stops'])})
    return out


def words(piece):
    return ' '.join(t for t in piece if t)


def stamp(piece, guide):
    """Changes when the words change, or the way they are spoken."""
    return hashlib.sha1(json.dumps([words(piece), guide['voice'], guide['pace'], guide['respell'], *([guide['reader']] if 'reader' in guide else [])]).encode()).hexdigest()[:12]
