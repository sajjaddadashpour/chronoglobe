"""Mend the lines that say "map is wrong" in tools/check/returns-baseline.json.

The traveler Postliminy, an AI, read every place where land goes back to an earlier holder and said which maps were
wrong. It had opened Wikipedia only, so each line below rests on a second source that somebody opened on 25 December
2026. The sources stand in the change log entries of that date.

One step reads: on these maps, give this name to the land inside these shapes, but only where it now has one of
these other names (None is land with no name). The shapes come from other years of the same maps, so the lines are
as approximate as those. Where no map has the line, it is drawn here by hand and says so.

Runs last. No geometry library needed (clip.py): python3 tools/slides/second_look.py. Running it twice changes nothing.
"""
import json
import os

from clip import both, join, minus, size
from latin_america import DATA, at, feature, name, polys

ALL = object()      # the whole of the shapes named in `over`


class Shared(list):
    """Two shapes: the land that both hold."""


class Less(list):
    """Two shapes: the first without the second."""


def land(*points):
    return [[[list(p) for p in points + points[:1]]]]


def box(west, south, east, north):
    return land((west, south), (east, south), (east, north), (west, north))


# Lines that no map has, drawn by hand from the text of a source.
CHAMBAL = land((77.95, 27.0), (77.2, 26.35), (76.4, 25.8), (75.6, 24.9), (75.2, 24.2), (74.3, 23.2), (73.4, 22.0),
               (81.0, 22.0), (81.0, 26.6), (79.2, 26.6), (78.4, 26.9))        # Sindhia's side of the river
DOAB = land((77.6, 28.6), (80.4, 28.6), (80.4, 26.3), (79.2, 26.6), (78.4, 26.9), (77.6, 27.15))     # Agra and Etawah
CIS_SUTLEJ = box(72.5, 27.6, 81.0, 33.5)        # what is left there once Punjab and Rajputana are laid in
LOWER_BURMA = box(92, 9, 100, 19.48)            # the parallel that Dalhousie drew in 1853, near Myede
TENASSERIM = land((97.5, 16.4), (97.75, 17.2), (97.6, 18.0), (97.5, 18.9), (100.5, 18.9), (100.5, 9.0), (97.0, 9.0))   # east of the Salween
SOUTH_OF_SALADO = land((-56.0, -35.8), (-57.4, -35.78), (-58.4, -35.8), (-59.8, -35.3), (-61.0, -34.6), (-62.2, -34.2),
                       (-64.5, -34.2), (-66.2, -34.0), (-68.4, -34.9), (-73.0, -35.2), (-73.0, -56.0), (-56.0, -56.0))
NEW_GUINEA = box(130.8, -9.5, 141.1, 0.6)
PSKOV = box(27.2, 56.0, 33.2, 58.75)
SOUTH_OF_24 = box(-72, -30, -66, -24)

RAJ, COMPANY = 'British Raj', 'Company rule in India'
MUSCOVY, KHANATES = 'Tsardom of Muscovy', 'central Asian khanates'

# (years, new name, article, shapes, over). Shapes: ALL, a drawn shape, or (year, name, ...) of another map,
# or Shared or Less of two of those.
STEPS = [
    # India. 1815 had the Marathas from Hyderabad to Kashmir.
    ((1800, 1810, 1815), 'Durrani Empire', 'Durrani_Empire', ALL, ('Afghanistan',)),
    ((1815,), 'Durrani Empire', 'Durrani_Empire', (1820, 'Durrani Empire'), ('Maratha Confederacy',)),
    ((1815,), 'Durrani Empire', 'Durrani_Empire', (1849, 'Jammu and Kashmir'), ('Maratha Confederacy',)),
    ((1815,), 'Bahawalpur', 'Bahawalpur_(princely_state)', (1820, 'Bahawalpur'), ('Maratha Confederacy',)),
    ((1815,), 'Durrani Empire', 'Durrani_Empire', (1783, 'Multan'), ('Maratha Confederacy',)),
    ((1815,), 'Sikh Empire', 'Sikh_Empire', (1820, 'Sikh Empire'), ('Maratha Confederacy',)),
    ((1815,), 'Hyderabad State', 'Hyderabad_State', (1820, 'Hyderabad State'), ('Maratha Confederacy',)),
    ((1815,), 'Rajput states', 'Rajputana', Less([(1820, 'Rajput states'), CHAMBAL]), ('Maratha Confederacy',)),
    ((1815,), 'Sindh', 'Talpur_dynasty', (1820, 'Sindh'), ('Maratha Confederacy',)),
    ((1800, 1810), 'Maratha Confederacy', 'Maratha_Confederacy', CHAMBAL, ('Rajputs',)),
    ((1815,), 'British East India Company', 'Cis-Sutlej_states', CIS_SUTLEJ, ('Maratha Confederacy',)),
    ((1815,), 'Sindh', 'Talpur_dynasty', box(67.0, 27.0, 71.0, 29.5), ('Maratha Confederacy',)),
    ((1810,), COMPANY, 'Company_rule_in_India', (1815, 'British East India Company'), ('Bundelkhand', 'Maratha Confederacy')),
    ((1810,), 'Awadh', 'Oudh_State', (1815, 'Oudh'), ('Bundelkhand',)),
    ((1810,), COMPANY, 'Company_rule_in_India', DOAB, ('Rajputs', 'Maratha Confederacy', 'Bundelkhand')),
    ((1815,), 'British East India Company', 'Company_rule_in_India', DOAB, ('Rajput states', 'Maratha Confederacy')),
    ((1820, 1840, 1849, 1857), COMPANY, 'Company_rule_in_India', DOAB, ('Rajput states',)),
    ((1820, 1840, 1849, 1857), COMPANY, 'Central_India_Agency', CHAMBAL, ('Rajput states',)),
    ((1871, 1890, 1910), RAJ, 'British_Raj', DOAB, ('Rajput states',)),
    ((1871, 1890, 1910), RAJ, 'Central_India_Agency', CHAMBAL, ('Rajput states',)),
    ((1800,), COMPANY, 'Company_rule_in_India', (1785, COMPANY), ('Bundelkhand',)),
    ((1800,), 'Oudh', 'Oudh_State', (1785, 'Awadh'), ('Bundelkhand',)),
    ((1800,), 'Maratha Confederacy', 'Maratha_Confederacy', (1785, 'Maratha Confederacy'), ('Bundelkhand',)),
    ((1783,), 'Durrani Empire', 'Durrani_Empire', (1785, 'Durrani Empire'), ('Lahore',)),
    ((1800,), 'Durrani Empire', 'Durrani_Empire', (1785, 'Durrani Empire'), ('Sikhs',)),
    ((1810,), 'Durrani Empire', 'Durrani_Empire', (1785, 'Durrani Empire'), ('Sikh Empire',)),
    ((1945,), RAJ, 'British_Raj', ALL, ('India', 'Pakistan', 'Bangladesh')),
    ((1600,), 'Mughal Empire', 'Mughal_Empire', ALL, ('Bengal',)),
    ((1783,), COMPANY, 'Company_rule_in_India', ALL, ('Bengal',)),
    ((1765, 1783, 1785), COMPANY, 'Northern_Circars', ALL, ('India',)),
    ((1800, 1810), COMPANY, 'Northern_Circars', ALL, ('Circars', 'Madras')),
    # Burma, a war at a time.
    ((1840, 1849, 1857), COMPANY, 'Arakan_Division', ALL, ('Arakan',)),
    ((1840, 1849), COMPANY, 'Tenasserim_Division', TENASSERIM, ('Burma',)),
    ((1857,), COMPANY, 'British_rule_in_Burma', LOWER_BURMA, ('Burma',)),
    ((1871,), RAJ, 'British_rule_in_Burma', LOWER_BURMA, ('Burma',)),
    ((1878, 1880), 'Burma', 'Konbaung_dynasty', (1871, 'Burma'), (RAJ,)),
    ((1938,), 'Burma', 'British_rule_in_Burma', (1945, 'Burma'), (RAJ,)),
    # The hills of Nepal were never Mughal.
    ((1500, 1530, 1600, 1650, 1700, 1715, 1720, 1740), 'Nepal', 'Baise_Rajya', (1820, 'Nepal'),
     ('Mughal Empire', 'Sultanate of Delhi', 'Tibet', 'Islamic and Hindu states')),
    # Siam and its neighbours in 1765.
    ((1765,), 'Laotian states', 'Lan_Xang', (1740, 'Laotian states'), ('Rattanakosin Kingdom',)),
    ((1765,), 'Lan Na', 'Lan_Na', (1740, 'Lan Na'), ('Rattanakosin Kingdom',)),
    ((1765,), 'Ayutthaya', 'Ayutthaya_Kingdom', ALL, ('Rattanakosin Kingdom',)),
    # Mongolia and Tuva were not Russian.
    ((1650, 1700), KHANATES, 'Khalkha_Mongols', (1715, KHANATES), (MUSCOVY,)),
    # New Guinea before the Dutch claim of 1828.
    ((1650, 1700, 1715, 1720, 1740, 1765, 1783, 1785, 1800, 1810), 'Papuans', 'Western_New_Guinea', NEW_GUINEA, ('Dutch East Indies',)),
    # The Ottomans: out of Yemen by 1636, back in Libya from 1835, and in Moldavia throughout.
    ((1650, 1700), 'Yemen', 'Yemeni_Zaidi_State', (1715, 'Yemen'), ('Ottoman Empire',)),
    ((1840, 1849, 1857), 'Ottoman Empire', 'Ottoman_Tripolitania', ALL, ('Tripolitania', 'Cyrenaica')),
    ((1700,), 'Ottoman Empire', 'Moldavia', (1715, 'Ottoman Empire'), ('Austrian Empire',)),
    ((1700,), 'Ottoman Empire', 'Moldavia', box(26.1, 47.0, 33.0, 49.5), ('Austrian Empire',)),
    # Africa: states that the maps lost for a while.
    ((1530, 1600, 1650, 1700, 1715, 1720, 1740), 'Funj', 'Funj_Sultanate', (1765, 'Funj'), ('Ottoman Empire', 'Ethiopia')),
    ((1815, 1820), 'Funj', 'Funj_Sultanate', (1810, 'Funj'), (None,)),
    ((1815, 1820, 1840, 1849, 1857), 'Kanem-Bornu', 'Bornu_Empire', (1810, 'Kanem-Bornu'), (None,)),
    ((1815, 1820, 1840, 1849, 1857), 'Kong Empire', 'Kong_Empire', (1810, 'Kong Empire'), (None,)),
    ((1815, 1820, 1840, 1849, 1857), 'Ethiopia', 'Ethiopian_Empire', (1810, 'Ethiopia'), (None,)),
    # The Americas.
    ((1765, 1783, 1785, 1800), 'Pampas cultures', 'Pampas', SOUTH_OF_SALADO, ('Viceroyalty of the Río de la Plata',)),
    ((1810, 1815, 1820), 'Pampas cultures', 'Pampas', SOUTH_OF_SALADO, ('United Provinces of the Río de la Plata',)),
    ((1765,), 'Viceroyalty of Peru', 'Viceroyalty_of_Peru', ALL, ('Viceroyalty of the Río de la Plata',)),
    ((1715, 1720, 1740), 'Viceroyalty of Peru', 'Viceroyalty_of_Peru', Shared([(1700, 'Viceroyalty of Peru'), (1783, 'Viceroyalty of Peru')]),
     ('Amazon hunter-gatherers',)),
    ((1765, 1783, 1785, 1800, 1810), 'Viceroyalty of New Spain', 'New_Mexico', (1740, 'Viceroyalty of New Spain'), ('Luisiana',)),
    ((1878,), 'Chile', 'Boundary_Treaty_of_1874_between_Chile_and_Bolivia', Shared([(1914, 'Chile'), SOUTH_OF_24]), ('Bolivia',)),
    ((1880, 1890, 1900, 1910), 'Chile', 'War_of_the_Pacific', (1914, 'Chile'), ('Bolivia', 'Peru')),
    # Europe.
    ((1600,), MUSCOVY, 'Pskov', Shared([(1700, MUSCOVY), PSKOV]), ('Poland-Lithuania',)),
    ((1650, 1715, 1720, 1740), MUSCOVY, 'Pskov', Shared([(1700, MUSCOVY), PSKOV]), ('Sweden', 'Polish–Lithuanian Commonwealth')),
    ((1920, 1930), 'Finland', 'Finland', (1938, 'Finland'), ('USSR',)),
]
YEARS = sorted({y for s in STEPS for y in s[0]})


def shape_of(what, get):
    if isinstance(what, (Shared, Less)):
        first, second = (shape_of(w, get) for w in what)
        return both(first, second) if isinstance(what, Shared) else minus(first, second)
    if isinstance(what, tuple):
        return [p for f in get(what[0]) if name(f) in what[1:] for p in polys(f.get('geometry'))]
    return what


def step(year, features, new, article, shape, over, log=None):
    """The features with one step done. The same list comes back when there is nothing left to do."""
    gained, out = [], []
    for f in features:
        ps = polys(f.get('geometry'))
        if name(f) not in over or not ps:
            out.append(f)
            continue
        if shape is ALL:
            gained.append(ps)
            continue
        near = [p for p in ps if meets(p, shape)]
        part = both(near, shape) if near else []
        if not part:
            out.append(f)
            continue
        gained.append(part)
        rest = [p for p in ps if p not in near] + minus(near, shape)
        if rest:
            out.append({**f, 'geometry': {'type': 'MultiPolygon', 'coordinates': rest}})
    if not gained:
        return features
    if log is not None:
        log.append((year, new, round(sum(size(g) for g in gained), 1)))
    # Join it to what already has that name, so that no border runs through one country.
    whole = gained[0]
    for g in gained[1:]:
        whole = join(whole, g)
    for i, f in enumerate(out):
        if name(f) == new and any(both([p], whole, 0) or touches(p, whole) for p in polys(f['geometry'])):
            out[i] = {**f, 'geometry': {'type': 'MultiPolygon', 'coordinates': join(polys(f['geometry']), whole)}}
            return out
    return out + [feature(new, year, article, whole)]


def meets(p, shape):
    """Do the frames of a polygon and a shape overlap?"""
    def frame(r):
        return [f(q[i] for q in r) for f in (min, max) for i in (0, 1)]
    a = frame(p[0])
    return any(a[0] <= b[2] and b[0] <= a[2] and a[1] <= b[3] and b[1] <= a[3] for b in (frame(q[0]) for q in shape))


def touches(p, shape):
    ends = {(round(x[0], 3), round(x[1], 3)) for x in p[0]}
    return sum((round(x[0], 3), round(x[1], 3)) in ends for q in shape for x in q[0]) > 1


def mend(maps, get, log=None):
    """maps: {year: features}. get(year) gives the features that shapes are taken from."""
    for years, new, article, what, over in STEPS:
        for y in years:
            if y in maps:
                maps[y] = step(y, maps[y], new, article, ALL if what is ALL else shape_of(what, get), over, log)
    return maps


# place -> (lon, lat, {year: the name it must have})
CITIES = {
    'Lahore': (74.3, 31.5, {1800: 'Sikhs', 1810: 'Sikh Empire', 1815: 'Sikh Empire', 1945: RAJ}),
    'Srinagar': (74.8, 34.1, {1783: 'Durrani Empire', 1800: 'Durrani Empire', 1810: 'Durrani Empire', 1815: 'Durrani Empire', 1820: 'Sikh Empire'}),
    'Peshawar': (71.6, 34.0, {1783: 'Durrani Empire', 1800: 'Durrani Empire', 1815: 'Durrani Empire', 1820: 'Durrani Empire', 1840: 'Sikh Empire'}),
    'Multan': (71.5, 30.2, {1783: 'Multan', 1810: 'Durrani Empire', 1815: 'Durrani Empire', 1820: 'Sikh Empire'}),
    'Hyderabad': (78.5, 17.4, {1810: 'Hyderabad State', 1815: 'Hyderabad State', 1820: 'Hyderabad State'}),
    'Sukkur': (68.6, 27.4, {1810: 'Sindh', 1815: 'Sindh', 1820: 'Sindh'}),
    'Jodhpur': (73.0, 26.3, {1810: 'Rajputs', 1815: 'Rajput states', 1820: 'Rajput states'}),
    'Gwalior': (78.2, 26.2, {1800: 'Maratha Confederacy', 1810: 'Maratha Confederacy', 1815: 'Maratha Confederacy', 1820: COMPANY, 1890: RAJ}),
    'Delhi': (77.2, 28.6, {1800: 'Maratha Confederacy', 1810: COMPANY, 1815: 'British East India Company', 1820: COMPANY, 1945: RAJ}),
    'Agra': (78.0, 27.2, {1810: COMPANY, 1815: 'British East India Company', 1820: COMPANY, 1857: COMPANY, 1871: RAJ, 1890: RAJ}),
    'Cuttack': (85.8, 20.5, {1800: 'Maratha Confederacy', 1810: COMPANY, 1815: 'British East India Company'}),
    'Calcutta': (88.3, 22.7, {1800: COMPANY, 1810: COMPANY, 1945: RAJ}),
    'Midnapore': (87.3, 22.4, {1600: 'Mughal Empire'}),
    'Dhaka': (90.4, 23.8, {1800: COMPANY, 1810: COMPANY, 1945: RAJ}),
    'Yangon': (96.2, 17.0, {1849: 'Burma', 1857: COMPANY, 1871: RAJ, 1878: RAJ, 1880: RAJ, 1890: RAJ, 1938: 'Burma'}),
    'Mandalay': (96.1, 21.9, {1857: 'Burma', 1871: 'Burma', 1878: 'Burma', 1880: 'Burma', 1890: RAJ, 1938: 'Burma'}),
    'Mergui': (98.9, 12.4, {1820: 'Burma', 1840: COMPANY, 1849: COMPANY, 1857: COMPANY, 1871: RAJ}),
    'Sittwe': (93.3, 20.5, {1820: 'Arakan', 1840: COMPANY, 1857: COMPANY}),
    'Jumla': (82.0, 29.2, {1500: 'Nepal', 1600: 'Nepal', 1700: 'Nepal', 1740: 'Nepal'}),
    'Ayutthaya': (100.5, 14.4, {1740: 'Ayutthaya', 1765: 'Ayutthaya', 1783: 'Rattanakosin Kingdom'}),
    'Vientiane': (102.6, 18.2, {1765: 'Laotian states'}),
    'Kyzyl': (94.5, 51.7, {1650: KHANATES, 1700: KHANATES}),
    'Merauke': (140.0, -7.5, {1650: 'Papuans', 1740: 'Papuans', 1810: 'Papuans', 1857: 'Papuans'}),
    'Tripoli': (13.1, 32.5, {1820: 'Tripolitania', 1840: 'Ottoman Empire', 1857: 'Ottoman Empire'}),
    'Iasi': (27.6, 47.2, {1650: 'Ottoman Empire', 1700: 'Ottoman Empire', 1715: 'Ottoman Empire'}),
    'Sennar': (33.6, 13.5, {1530: 'Funj', 1700: 'Funj', 1740: 'Funj', 1815: 'Funj', 1820: 'Funj'}),
    'Kong': (-4.6, 9.15, {1815: 'Kong Empire', 1857: 'Kong Empire'}),
    'Mekele': (39.5, 13.5, {1815: 'Ethiopia', 1857: 'Ethiopia'}),
    'Santa Rosa': (-64.3, -36.6, {1765: 'Pampas cultures', 1810: 'Pampas cultures', 1820: 'Pampas cultures'}),
    'Buenos Aires': (-59.0, -34.8, {1765: 'Viceroyalty of Peru', 1783: 'Viceroyalty of the Río de la Plata'}),
    'Cusco': (-72.0, -13.5, {1715: 'Viceroyalty of Peru', 1740: 'Viceroyalty of Peru'}),
    'Santa Fe': (-105.9, 35.7, {1765: 'Viceroyalty of New Spain', 1810: 'Viceroyalty of New Spain'}),
    'Taltal': (-70.2, -25.4, {1878: 'Chile', 1880: 'Chile', 1910: 'Chile'}),
    'Antofagasta': (-70.1, -23.4, {1878: 'Bolivia', 1880: 'Chile', 1910: 'Chile'}),
    'Lima': (-76.5, -12.05, {1880: 'Peru', 1910: 'Peru'}), 'La Paz': (-68.0, -16.6, {1880: 'Bolivia', 1910: 'Bolivia'}),
    'Pskov': (28.4, 57.8, {1600: MUSCOVY, 1650: MUSCOVY, 1715: MUSCOVY, 1740: MUSCOVY}),
    'Riga': (24.5, 56.8, {1715: 'Sweden'}),
    'Sortavala': (30.7, 61.7, {1920: 'Finland', 1930: 'Finland', 1938: 'Finland', 1945: 'USSR'}),
}


def problems(year, features):
    return [(year, c, at(features, x, y), want[year]) for c, (x, y, want) in CITIES.items()
            if year in want and at(features, x, y) != [want[year]]]


def main():
    def load(p):
        with open(p, encoding='utf-8') as fh:
            return json.load(fh)
    path = lambda y: os.path.join(DATA, f'world_{y}.geojson')
    close = lambda y: os.path.join(DATA, 'detail', f'world_{y}.orig.geojson')
    seen = {}

    def get(y):
        if y not in seen:
            seen[y] = load(path(y))['features']
        return seen[y]
    before = {y: get(y) for y in YEARS}
    log = []
    mend(seen, get, log)
    bad = [b for y in seen for b in problems(y, seen[y])]
    detail = {y: load(close(y))['features'] for y in YEARS if os.path.exists(close(y))}
    after = mend(dict(detail), get, log)
    bad += [('detail',) + b for y in after for b in problems(y, after[y])]
    for b in bad:
        print('FAIL', b)
    if bad:
        return 1
    for paths, old, new in ((path, before, seen), (close, detail, after)):
        for y in YEARS:
            if y in old and new[y] is not old[y]:
                m = load(paths(y))
                with open(paths(y), 'w', encoding='utf-8') as fh:
                    json.dump({**m, 'features': new[y]}, fh, separators=(',', ':'), ensure_ascii=False)
                print('wrote', os.path.relpath(paths(y), DATA))
    print(len(log), 'pieces of land changed name')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
