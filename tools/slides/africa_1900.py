"""Africa on the 1900 and 1910 maps.

The 1900 basemap draws Africa as it stood about 1880: the Mirambo and Utetera states, Samori's empire, Sokoto and a
strip of Portuguese coast. 1910 is a copy of it. The 1890 map between them already has the colonies, so on the globe
they came and went again. tools/check/returns.py found it.

The 1914 basemap has the shapes. Both years take them, with what was still different:

- Tripolitania and Cyrenaica stay Ottoman (Italy took them in 1911), and Morocco is whole (protectorates of 1912).
- Kamerun stops where it did before the Agadir settlement of 1911; the rest is French.
- 1900: Transvaal, the Orange Free State, the Cape Colony and Natal are separate. Their inner borders are the ones the
  1900 basemap drew. Britain was annexing the two republics that year.
- Sinai goes with Egypt, up to the line that the 1914 map draws.

1914 itself is repaired first. It had British and Italian Somaliland the wrong way round, and gave Jubaland both to
Italian Somaliland and to British East Africa, which held it until 1925.

What it does not repair: these are claims agreed in Europe, not control on the ground. Darfur, Wadai, Sokoto (until
1903) and much of the Sahara ruled themselves for part of this time, and the 1914 basemap has no shape for them.

Runs last. No geometry library needed: python3 tools/slides/africa_1900.py. Running it twice changes nothing.
"""
import json
import os

from latin_america import DATA, at, border, feature, inside, name, near, polys

YEARS = (1900, 1910)
OLD = ('Accra', 'Algeria', 'Angola', 'Asante', 'Ato trading confederacy', 'Barotse', 'Basutoland', 'Benin', 'Borgu States',
       'Buganda', 'Bunyoro', 'Burundi', 'Calabar', 'Cape Colony', 'Congo', 'Cotonou', 'Dahomey', 'Egypt', 'Ethiopia',
       'First Samori Empire', 'Futa Jalon', 'Futa Toro', 'Gabon', 'Gambia', 'Griqualand West', 'Harer (Egypt)', 'Ibadan',
       'Imerina', 'Ivory Coast', 'Kanem-Bornu', 'Kong', 'Kuba', 'Lagos', 'Liberia', 'Lozi', 'Luba', 'Lunda', 'Madagascar',
       'Mbailundu', 'Mirambo Unyanyembe Ukimbu', 'Morocco', 'Mossi States', 'Natal', 'Ndebele', 'Nguni', 'Ngwato', 'Opobo',
       'Orange Free State', 'Ovimbundu', 'Oyo', 'Portuguese East Africa', 'Portuguese Guinea', 'Rwanda',
       'Second Samori Empire', 'Senegal', 'Shona', 'Sierra Leone', 'Sokoto Caliphate', 'Spanish Guinea',
       'Sultanate of Utetera', 'Sultanate of Zanzibar', 'Swaziland', 'Teke', 'Transvaal', 'Tukular Caliphate', 'Tunisia',
       'Yaka', 'Yeke', 'Zululand')
# 1914 name -> (name in 1900, name in 1910, article)
NEW = {
    'Abyssinia': ('Ethiopia', 'Ethiopia', 'Ethiopian_Empire'),
    'Algeria': ('French Algeria', 'French Algeria', 'French_Algeria'),
    'Anglo-Egyptian Sudan': ('Anglo-Egyptian Sudan', 'Anglo-Egyptian Sudan', 'Anglo-Egyptian_Sudan'),
    'Angola': ('Portuguese Angola', 'Portuguese Angola', 'Portuguese_Angola'),
    'Belgian Congo': ('Congo Free State', 'Belgian Congo', 'Belgian_Congo'),
    'Botswana': ('Bechuanaland Protectorate', 'Bechuanaland Protectorate', 'Bechuanaland_Protectorate'),
    'British East Africa': ('British East Africa', 'British East Africa', 'East_Africa_Protectorate'),
    'British Somaliland': ('British Somaliland', 'British Somaliland', 'British_Somaliland'),
    'Djibouti': ('French Somaliland', 'French Somaliland', 'French_Somaliland'),
    'Egypt': ('Egypt', 'Egypt', 'Khedivate_of_Egypt'),
    'Equatorial Guinea': ('Spanish Guinea', 'Spanish Guinea', 'Spanish_Guinea'),
    'Eritrea': ('Italian Eritrea', 'Italian Eritrea', 'Italian_Eritrea'),
    'French Equatorial Africa': ('French Congo', 'French Equatorial Africa', 'French_Equatorial_Africa'),
    'French West Africa': ('French West Africa', 'French West Africa', 'French_West_Africa'),
    'Gambia, The': ('Gambia', 'Gambia', 'Gambia_Colony_and_Protectorate'),
    'German E. Africa (Tanganyika)': ('German East Africa', 'German East Africa', 'German_East_Africa'),
    'German South-West Africa': ('German South-West Africa', 'German South-West Africa', 'German_South_West_Africa'),
    'Gold Coast': ('Gold Coast', 'Gold Coast', 'Gold_Coast_(British_colony)'),
    'Italian Somaliland': ('Italian Somaliland', 'Italian Somaliland', 'Italian_Somaliland'),
    'Kamerun': ('German Kamerun', 'German Kamerun', 'Kamerun'),
    'Lesotho': ('Basutoland', 'Basutoland', 'Basutoland'),
    'Liberia': ('Liberia', 'Liberia', 'Liberia'),
    'Madagascar (France)': ('Madagascar (France)', 'Madagascar (France)', 'French_Madagascar'),
    'Malawi': ('British Central Africa Protectorate', 'Nyasaland', 'Nyasaland'),
    'Morocco': ('Morocco', 'Morocco', 'Morocco'),
    'Mozambique': ('Portuguese Mozambique', 'Portuguese Mozambique', 'Portuguese_Mozambique'),
    'Nigeria': ('Northern and Southern Nigeria', 'Northern and Southern Nigeria', 'Colonial_Nigeria'),
    'Portuguese Guinea': ('Portuguese Guinea', 'Portuguese Guinea', 'Portuguese_Guinea'),
    'Rhodesia': ('Rhodesia', 'Rhodesia', 'Company_rule_in_Rhodesia'),
    'Rio De Oro': ('Spanish Sahara', 'Spanish Sahara', 'Spanish_Sahara'),
    'Sierra Leone': ('Sierra Leone', 'Sierra Leone', 'Sierra_Leone_Colony_and_Protectorate'),
    'South Africa': (None, 'Union of South Africa', 'Union_of_South_Africa'),
    'Spanish Morocco': ('Morocco', 'Morocco', 'Morocco'),
    'Spanish Sahara': ('Spanish Sahara', 'Spanish Sahara', 'Spanish_Sahara'),
    'Swaziland': ('Swaziland', 'Swaziland', 'Eswatini'),
    'Togoland': ('German Togoland', 'German Togoland', 'Togoland'),
    'Tunisia': ('French Tunisia', 'French Tunisia', 'French_protectorate_of_Tunisia'),
    'Uganda': ('Uganda', 'Uganda', 'Uganda_Protectorate'),
}
SINAI, NEW_KAMERUN = (33.8, 29.5), (16.0, 1.6)
BERBERA, MOGADISHU, KISMAYO = (45.0, 10.2), (45.2, 2.2), (42.4, 0.0)
# The 1900 basemap leaves the rest of Africa as nameless land. A point in each piece; the colonies cover all of it.
NAMELESS = ((31.9, -27.5), (29.6, -27.8), (15.3, -6.5), (8.7, 3.5), (20.0, 10.0))
WANT = {
    'Tripoli': (13.1, 32.5, 'Ottoman Empire'), 'Murzuk': (14, 26, 'Ottoman Empire'), 'Benghazi': (20.3, 32, 'Ottoman Empire'),
    'Damascus': (36.3, 33.5, 'Ottoman Empire'), 'Jerusalem': (35.2, 31.8, 'Ottoman Empire'), 'Sinai': SINAI + ('Egypt',),
    'Cairo': (31, 30, 'Egypt'), 'Khartoum': (32.5, 15.5, 'Anglo-Egyptian Sudan'), 'Fez': (-5, 34, 'Morocco'),
    'Tetuan': (-5, 35.2, 'Morocco'), 'Addis Ababa': (38.7, 9, 'Ethiopia'), 'Edea': (10.3, 3.9, 'German Kamerun'),
    'Luanda': (13.6, -8.9, 'Portuguese Angola'), 'Tabora': (32.8, -5, 'German East Africa'), 'Bamako': (-8, 12.6, 'French West Africa'),
    'Kano': (8.5, 12, 'Northern and Southern Nigeria'), 'Kumasi': (-1.6, 6.7, 'Gold Coast'), 'Bulawayo': (28.6, -20.1, 'Rhodesia'),
    'Antananarivo': (47.5, -18.9, 'Madagascar (France)'), 'Maseru': (28.2, -29.5, 'Basutoland'), 'Berbera': BERBERA + ('British Somaliland',),
    'Mogadishu': MOGADISHU + ('Italian Somaliland',), 'Kismayo': KISMAYO + ('British East Africa',),
}
SOUTH = {'Pretoria': (28.2, -25.7), 'Johannesburg': (28.05, -26.2), 'Bloemfontein': (26.2, -29.1), 'Harrismith': (29.0, -28.2),
         'Cape Town': (18.6, -33.9), 'Kimberley': (24.77, -28.74), 'Mafeking': (24.9, -25.95), 'East London': (27.7, -32.9),
         'Pietermaritzburg': (30.4, -29.6), 'Newcastle': (29.9, -27.8), 'Ulundi': (31.4, -28.3)}
IN_1900 = {'Pretoria': 'Transvaal', 'Johannesburg': 'Transvaal', 'Bloemfontein': 'Orange Free State', 'Harrismith': 'Orange Free State',
           'Pietermaritzburg': 'Natal', 'Newcastle': 'Natal', 'Ulundi': 'Natal'}
# Inner borders of the south. The points are the 1900 basemap's, except (24.9, -28.95), which puts Kimberley in the Cape.
VAAL = [[25.0451, -26.1034], [25.1292, -27.5402], [25.61, -27.22], [27.21, -26.98], [27.13, -26.66], [28.42, -26.5], [29.3, -26.98]]
TO_SWAZILAND = [[29.94, -26.98], [30.24, -27.55]]
ORANGE = [[24.9, -28.95], [24.17, -29.55], [25.75, -30.55], [26.38, -30.42]]
DRAKENSBERG = [[29.38, -27.54]]
CAPE_NATAL = [[29.16, -30.85], [29.76, -31.05]]


def shapes(features, wanted):
    return [[[[round(p[0], 4), round(p[1], 4)] for p in r] for r in poly]
            for f in features if name(f) == wanted for poly in polys(f['geometry'])]


def walk(ring, a, b):
    """The ring's own vertices from the one nearest `a` to the one nearest `b`, in ring order."""
    r = ring[:-1] if ring[0] == ring[-1] else ring
    i, j = (min(range(len(r)), key=lambda k: near(r[k], e)) for e in (a, b))
    return r[i:j + 1] if i <= j else r[i:] + r[:j + 1]


def split(ring, line, point):
    """Cut a ring along `line`: (the side with `point`, the other side)."""
    a = walk(ring, line[-1], line[0]) + line[1:-1]
    b = walk(ring, line[0], line[-1]) + line[-2:0:-1]
    a, b = a + a[:1], b + b[:1]
    if inside(*point, a) == inside(*point, b):
        raise ValueError('the line does not cut the shape in two')
    return (a, b) if inside(*point, a) else (b, a)


def somaliland(features):
    """1914: swap the two Somaliland names back, and leave Jubaland to British East Africa."""
    if at(features, *BERBERA) == ['British Somaliland']:
        return features
    out = json.loads(json.dumps(features))
    by = {name(f): f for f in out}
    british, italian, kenya = (by[n] for n in ('Italian Somaliland', 'British Somaliland', 'British East Africa'))
    for k in ('NAME', 'ABBREVN', 'SUBJECTO', 'PARTOF'):
        british['properties'][k], italian['properties'][k] = italian['properties'].get(k), british['properties'].get(k)
    ring, juba = polys(italian['geometry'])[0][0], polys(kenya['geometry'])[0][0]
    line = walk(juba, [42.65, 4.14], [42.94, 0.01])      # both ends are on the two shapes; between them runs the Juba
    italian['geometry'] = {'type': 'MultiPolygon', 'coordinates': [[split(ring, line, MOGADISHU)[0]]]}
    return out


def south_1900(of_1914):
    """The four parts of 1914's South Africa, as they were in 1900."""
    parts = shapes(of_1914, 'South Africa')
    main = max(parts, key=lambda p: len(p[0]))
    outer, lesotho = main[0], shapes(of_1914, 'Lesotho')[0][0]
    west, swazi, sea = [25.11, -25.89], [31.12, -27.26], [29.83, -31.43]
    north_east, south_east, south_west = [28.81, -28.84], [28.99, -30.14], [27.39, -30.37]
    if sum((q[0] - p[0]) * (q[1] + p[1]) for p, q in zip(lesotho, lesotho[1:])) < 0:   # make it run clockwise
        lesotho = lesotho[::-1]
    east_side, south_side, west_side = (walk(lesotho, *e) for e in
                                        ((north_east, south_east), (south_east, south_west), (south_west, north_east)))
    close = lambda r: r + r[:1]
    transvaal = close(walk(outer, west, swazi) + (VAAL + TO_SWAZILAND)[::-1])
    natal = close(walk(outer, swazi, sea) + CAPE_NATAL[::-1] + east_side[::-1] + DRAKENSBERG[::-1] + VAAL[-1:] + TO_SWAZILAND)
    free_state = close(VAAL[1:] + DRAKENSBERG + west_side[::-1] + ORANGE[::-1])
    cape = close(walk(outer, sea, west) + VAAL[:2] + ORANGE + south_side[::-1] + CAPE_NATAL)
    return {'Transvaal': ([[transvaal]], 'South_African_Republic'), 'Orange Free State': ([[free_state]], 'Orange_Free_State'),
            'Natal': ([[natal]], 'Colony_of_Natal'),
            'Cape Colony': ([[cape]] + [p for p in parts if p is not main], 'Cape_Colony')}


def repair(year, features, of_1914, of_1920):
    if any(name(f) == 'Anglo-Egyptian Sudan' for f in features):
        return features
    out = []
    for f in features:
        if name(f) in OLD:
            continue
        if not name(f):
            keep = [p for p in polys(f['geometry']) if not any(inside(*q, p[0]) for q in NAMELESS)]
            if not keep:
                continue
            if len(keep) < len(polys(f['geometry'])):
                f = {**f, 'geometry': {'type': 'MultiPolygon', 'coordinates': keep}}
        if name(f) == 'Ottoman Empire':
            egypt, turkey = shapes(of_1914, 'Egypt')[0][0], shapes(of_1914, 'Ottoman Empire')[0][0]
            line, keep = border(egypt, turkey), []
            for p in polys(f['geometry']):
                if at([{**f, 'geometry': {'type': 'Polygon', 'coordinates': p}}], 13.1, 32.5):
                    continue                    # Libya comes from the 1914 map, so that it meets its neighbours
                keep.append([split(p[0], line, SINAI)[1]] if inside(*SINAI, p[0]) else p)
            f = {**f, 'geometry': {'type': 'MultiPolygon', 'coordinates': keep + shapes(of_1914, 'Libya')}}
        out.append(f)
    new = {}
    for was, (a, b, article) in NEW.items():
        n = a if year == 1900 else b
        if n:
            new.setdefault(n, (article, []))[1].extend(shapes(of_1914, was))
    french = new['French Congo' if year == 1900 else 'French Equatorial Africa'][1]
    line = border(shapes(of_1920, 'French Cameroons')[0][0], shapes(of_1920, 'French Equatorial Africa')[0][0])
    gained, before = split(new['German Kamerun'][1][0][0], line, NEW_KAMERUN)
    new['German Kamerun'][1][:] = [[before]]
    french.append([gained])
    if year == 1900:
        new.update({n: (article, ps) for n, (ps, article) in south_1900(of_1914).items()})
    return out + [feature(n, year, article, ps) for n, (article, ps) in new.items()]


def problems(year, features):
    want = dict(WANT)
    want.update({c: p + ('Union of South Africa' if year == 1910 else IN_1900.get(c, 'Cape Colony'),) for c, p in SOUTH.items()})
    want['Ouesso'] = NEW_KAMERUN + ('French Congo' if year == 1900 else 'French Equatorial Africa',)
    want['Leopoldville'] = (15.6, -4.6, 'Congo Free State' if year == 1900 else 'Belgian Congo')
    return [(year, c, at(features, x, y), n) for c, (x, y, n) in want.items() if at(features, x, y) != [n]]


def main():
    def load(p):
        with open(p, encoding='utf-8') as fh:
            return json.load(fh)
    of_1914 = somaliland(load(os.path.join(DATA, 'world_1914.geojson'))['features'])
    of_1920 = load(os.path.join(DATA, 'world_1920.geojson'))['features']
    bad, todo = [], []
    for y in YEARS + (1914,):
        for p in (os.path.join(DATA, f'world_{y}.geojson'), os.path.join(DATA, 'detail', f'world_{y}.orig.geojson')):
            if os.path.exists(p):
                m = load(p)
                new = somaliland(m['features']) if y == 1914 else repair(y, m['features'], of_1914, of_1920)
                bad += problems(y, new) if y != 1914 else []
                if new != m['features']:
                    todo.append((p, {**m, 'features': new}))
    for b in bad:
        print('FAIL', b)
    if bad:
        return 1
    for p, m in todo:
        with open(p, 'w', encoding='utf-8') as fh:
            json.dump(m, fh, separators=(',', ':'), ensure_ascii=False)
        print('wrote', os.path.basename(p))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
