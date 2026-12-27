"""Names of places for /at/ (point.py). Python 3 stdlib only.

Every point comes from a file that is already here: the towns in point.TRY, public/data/sites.json, inventions.json and leads.json,
and tools/check/anchors.json. Nothing is looked up elsewhere, so most towns of the world are missing. Read once, at the first search.
"""
import functools
import math
import re
import unicodedata

import cite

LIMIT = 12
SAME_KM = 60          # two files with one name this close mean one place; the first file wins
# Places in inventions.json that are a town or a site: the name there -> the name to find it by.
INVENTIONS = {
    'Wonderwerk Cave, South Africa': 'Wonderwerk Cave', 'Xianrendong Cave, China': 'Xianrendong Cave', 'Belovode, Serbia': 'Belovode',
    'Mainz': 'Mainz', 'Middelburg, Dutch Republic': 'Middelburg', 'Glasgow / Birmingham': 'Glasgow', 'Pavia / Como': 'Pavia', 'Boston': 'Boston',
    'Kitty Hawk, North Carolina': 'Kitty Hawk', 'London': 'London', 'Philadelphia': 'Philadelphia', 'Baikonur': 'Baikonur', 'CERN, Geneva': 'Geneva',
    'Kuk Swamp, New Guinea': 'Kuk Swamp', 'Tal-i Iblis, Iran': 'Tal-i Iblis', 'Bronocice, Poland (pot depiction)': 'Bronocice',
    'Abydos, Egypt': 'Abydos, Egypt', 'Anyang, Shang China': 'Anyang', 'New York (Meucci)': 'New York', 'Berlin (Z3)': 'Berlin',
    'Bletchley Park (Colossus)': 'Bletchley Park'}
# Names in anchors.json that say more than the town. None: the same town again, or no town.
ANCHORS = {
    'Akron, south of Lake Erie': 'Akron', 'Bogota, 1715 to 1764': None, 'Brussels after 1830': None, 'Christchurch plains': 'Christchurch',
    'Corlu, Eastern Thrace': 'Corlu', 'East Timor (Dili hills)': 'Dili', 'East Timor after independence': None, 'Goa (Margao)': 'Margao, Goa',
    'Goa inland (Valpoi)': 'Valpoi, Goa', 'Helsinki inland': 'Helsinki', 'India before partition': None, 'Java (Bandung)': 'Bandung, Java',
    'Karwar, south of Goa': 'Karwar', 'Kyiv under the Horde': None, 'Lviv before Poland': None, 'Sanaa under the imams': None,
    'Santa Fe, New Mexico': None, 'Sucre (Charcas)': 'Sucre', 'Yerevan, Soviet': None}
# The point in the file is not the town: a region, or land well behind the coast. Shown, but never opened unasked.
ROUGH = {'Aceh', 'Antofagasta', 'Cayenne', 'Christchurch', 'Hawaii', 'Helsinki', 'Hobart', 'Karoo', 'Malaya', 'Paraguay', 'St Augustine',
         'Sydney', 'Taltal'}
# Other names that this site's own files use for the same town.
OTHER = {'Istanbul': ('Constantinople',), 'Seoul': ('Hanseong', 'Keijō'), 'Delhi': ('Shahjahanabad',), 'Kyiv': ('Kiev',), 'Tbilisi': ('Tiflis',),
         'Yerevan': ('Iravan',), 'Ashgabat': ('Eshgh Abad',), 'Sucre': ('Charcas',)}


def fold(s):
    """Lower case, no accents, no punctuation: "L'Anse aux Meadows" -> 'lanse aux meadows'."""
    s = unicodedata.normalize('NFKD', s.casefold().replace('ı', 'i').replace('ø', 'o').replace('ł', 'l').replace('đ', 'd'))
    s = re.sub(r"['’‘`ʻʼ]", '', ''.join(c for c in s if not unicodedata.combining(c)))
    return ' '.join(re.findall(r'\w+', s))


def _km(a, b):
    k = math.cos(math.radians((a['lat'] + b['lat']) / 2))
    return 111.2 * math.hypot(a['lat'] - b['lat'], (a['lon'] - b['lon'] + 180) % 360 * k - 180 * k)


def _all(tries):
    for name, lat, lon in tries:
        yield name, lat, lon, '', False
    for s in cite.SITES.values():
        yield s['title'], s['lat'], s['lng'], s['desc'], False
    for v in cite._json('public', 'data', 'inventions.json')['items']:
        for o in [v, *v.get('origins', [])[1:]]:
            if o['place'] in INVENTIONS:
                yield INVENTIONS[o['place']], o['lat'], o['lng'], '', False
    for a in cite._json('tools', 'check', 'anchors.json')['anchors']:
        name = ANCHORS.get(a['place'], a['place'])
        if name:
            yield name, a['lat'], a['lon'], '', name in ROUGH
    for x in cite._json('public', 'data', 'leads.json')['items']:
        yield x['title'], x['lat'], x['lng'], f'a find in {x["country"].replace("; ", " and ")}', True


@functools.lru_cache(maxsize=1)
def places():
    """[{name, lat, lon, what, rough, keys}]; `keys` are the folded names it answers to. `what` is '' for a plain town."""
    from point import TRY
    curated = {s['title']: s['curated'] for s in cite.SITES.values()}
    out = []
    for name, lat, lon, what, rough in _all(TRY):
        names = [name, *OTHER.get(name, ()), *([curated[name]] if curated.get(name, name) != name else [])]
        p = {'name': name, 'lat': round(lat, 2) + 0.0, 'lon': round(lon, 2) + 0.0, 'what': what, 'rough': rough,
             'other': names[1:], 'keys': list(dict.fromkeys(map(fold, names)))}
        if not any(p['keys'][0] in q['keys'] and _km(p, q) < SAME_KM for q in out):
            out.append(p)
    return out


def find(text):
    """(places whose name holds a word that starts with each word asked, best first; the one to open at once, or None)."""
    asked = fold(text)
    if not asked:
        return [], None
    words, found = asked.split(), []
    for p in places():
        ranks = [0 if k == asked else 1 if k.startswith(asked) else 2 for k in p['keys']
                 if all(any(w.startswith(a) for w in k.split()) for a in words)]
        if ranks:
            found.append((min(ranks), p['keys'][0], p))
    found.sort(key=lambda f: f[:2])
    exact = [p for rank, _, p in found if rank == 0]
    return [p for *_, p in found], exact[0] if len(exact) == 1 and not exact[0]['rough'] else None
