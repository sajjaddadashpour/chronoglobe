#!/usr/bin/env python3
"""Build the 1700–1950 border slides. From the repo root:

    python3 tools/slides/build.py            # test, and write geojson if the city checks pass
    python3 tools/slides/build.py --check    # test only
    python3 tools/slides/build.py --preview  # also write PNG rasters under /tmp/slides

Bases are copied once to public/data/detail/slides_base. Delete that folder to rebuild
from the original historical-basemaps files.
"""
import os, sys, json, zlib, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import Slide, load_base, ensure_bases, upsert_index, DATA
from south_asia import apply_south_asia
from world import apply_world
import africa_1900
import around_1910
import latin_america
import lost_land
import second_look

# New years only. Each one is copied from an original basemap year, which this
# script never writes back. 'slide' is unused; every base is an original file.
ORDER = [
    (1720, 'orig', 1715),
    (1740, 'orig', 1715),
    (1765, 'orig', 1783),
    (1785, 'orig', 1783),
    (1810, 'orig', 1800),
    (1820, 'orig', 1815),
    (1840, 'orig', 1815),
    (1849, 'orig', 1815),
    (1857, 'orig', 1815),
    (1871, 'orig', 1878),
    (1890, 'orig', 1880),
    (1910, 'orig', 1900),
    (1947, 'orig', 1945),
]

# Cities that have to fall in a particular polity. This is the accuracy check.
CITIES = {
    'Lahore': (74.36, 31.52), 'Amritsar': (74.87, 31.63), 'Delhi': (77.21, 28.61),
    'Agra': (78.01, 27.18), 'Lucknow': (80.95, 26.85), 'Patna': (85.14, 25.61),
    'Calcutta': (88.36, 22.57), 'Dhaka': (90.41, 23.81), 'Peshawar': (71.52, 34.01),
    'Kabul': (69.17, 34.53), 'Kandahar': (65.74, 31.63), 'Multan': (71.47, 30.20),
    'Srinagar': (74.80, 34.08), 'Jammu': (74.86, 32.73), 'Leh': (77.58, 34.16),
    'Attock': (72.36, 33.77), 'Ludhiana': (75.86, 30.90), 'Patiala': (76.39, 30.34),
    'Jalandhar': (75.58, 31.33), 'Bahawalpur': (71.68, 29.40), 'Karachi': (67.01, 24.86),
    'Hyderabad': (78.49, 17.39), 'Pune': (73.86, 18.52), 'Nagpur': (79.09, 21.15),
    'Indore': (75.86, 22.72), 'Gwalior': (78.18, 26.22), 'Baroda': (73.18, 22.31),
    'Ahmedabad': (72.57, 23.02), 'Mumbai': (72.95, 19.15), 'Mysore': (76.65, 12.31),
    'Bangalore': (77.59, 12.97), 'Mangalore': (75.15, 12.90), 'Madras': (80.27, 13.08),
    'Trivandrum': (76.94, 8.52), 'Jaipur': (75.79, 26.91), 'Guwahati': (91.74, 26.14),
    'Paris': (2.35, 48.86), 'Brussels': (4.35, 50.85), 'Amsterdam': (4.90, 52.37),
    'Hamburg': (9.99, 53.55), 'Cologne': (6.96, 50.94), 'Rome': (12.50, 41.90),
    'Turin': (7.69, 45.07), 'Florence': (11.25, 43.77), 'Milan': (9.19, 45.46),
    'Venice': (12.32, 45.44), 'Naples': (14.50, 41.05), 'Palermo': (13.36, 38.12),
    'Warsaw': (21.01, 52.23), 'Munich': (11.58, 48.14), 'Berlin': (13.40, 52.52),
    'Vienna': (16.37, 48.21), 'Madrid': (-3.70, 40.42), 'London': (-0.12, 51.51),
    'Helsinki': (24.94, 60.17), 'Zurich': (8.54, 47.38), 'Santiago': (-70.67, -33.45),
    'Bogota': (-74.07, 4.71), 'Austin': (-97.74, 30.27), 'SanFrancisco': (-122.42, 37.77),
    'Khartoum': (32.56, 15.50), 'Lagos': (3.38, 6.45), 'Yangon': (96.16, 16.84),
}
# year -> city -> expected NAME. Only the cities that define each slide.
EXPECT = {
    1720: {'Lahore': 'Mughal Empire', 'Delhi': 'Mughal Empire', 'Pune': 'Maratha Confederacy',
           'Calcutta': 'Nawabs of Bengal', 'Dhaka': 'Nawabs of Bengal', 'Patna': 'Nawabs of Bengal',
           'Lucknow': 'Mughal Empire', 'Hyderabad': 'Mughal Empire', 'Kabul': 'Mughal Empire',
           'Mysore': 'Kingdom of Mysore'},
    1740: {'Lahore': 'Mughal Empire', 'Delhi': 'Mughal Empire', 'Pune': 'Maratha Confederacy',
           'Ahmedabad': 'Maratha Confederacy', 'Calcutta': 'Nawabs of Bengal', 'Lucknow': 'Awadh',
           'Hyderabad': 'Hyderabad State', 'Kabul': 'Persia', 'Peshawar': 'Persia',
           'Jaipur': 'Rajput states', 'Mysore': 'Kingdom of Mysore', 'Nagpur': 'Maratha Confederacy'},
    1765: {'Lahore': 'Sikh Confederacy', 'Amritsar': 'Sikh Confederacy', 'Jalandhar': 'Sikh Confederacy',
           'Multan': 'Durrani Empire', 'Peshawar': 'Durrani Empire', 'Srinagar': 'Durrani Empire',
           'Kabul': 'Durrani Empire', 'Pune': 'Maratha Confederacy', 'Calcutta': 'Company rule in India',
           'Lucknow': 'Awadh', 'Hyderabad': 'Hyderabad State', 'Mysore': 'Kingdom of Mysore'},
    1785: {'Lahore': 'Sikh Confederacy', 'Multan': 'Durrani Empire', 'Srinagar': 'Durrani Empire',
           'Peshawar': 'Durrani Empire', 'Pune': 'Maratha Confederacy',
           'Calcutta': 'Company rule in India', 'Lucknow': 'Awadh', 'Hyderabad': 'Hyderabad State',
           'Mysore': 'Kingdom of Mysore', 'Karachi': 'Sindh', 'Trivandrum': 'Travancore'},
    1800: {'Lahore': 'Sikh Empire', 'Amritsar': 'Sikh Empire', 'Jalandhar': 'Sikh Empire',
           'Ludhiana': 'Sikh Confederacy', 'Patiala': 'Sikh Confederacy', 'Multan': 'Durrani Empire',
           'Srinagar': 'Durrani Empire', 'Peshawar': 'Durrani Empire', 'Delhi': 'Maratha Confederacy',
           'Calcutta': 'Company rule in India', 'Lucknow': 'Awadh', 'Mysore': 'Kingdom of Mysore',
           'Mangalore': 'Company rule in India', 'Karachi': 'Sindh', 'Bahawalpur': 'Bahawalpur',
           'Hyderabad': 'Hyderabad State'},
    1810: {'Paris': 'French Empire', 'Amsterdam': 'French Empire', 'Brussels': 'French Empire',
           'Rome': 'French Empire', 'Florence': 'French Empire',
           'Milan': 'Kingdom of Italy (Napoleonic)', 'Venice': 'Kingdom of Italy (Napoleonic)',
           'Munich': 'Confederation of the Rhine', 'Berlin': 'Prussia', 'Vienna': 'Austrian Empire',
           'Madrid': 'Spain', 'London': 'United Kingdom', 'Naples': 'Kingdom of the Two Sicilies'},
    1815: {'Lahore': 'Sikh Empire', 'Attock': 'Sikh Empire', 'Multan': 'Durrani Empire',
           'Srinagar': 'Durrani Empire', 'Delhi': 'Company rule in India', 'Pune': 'Maratha Confederacy',
           'Leh': None},
    1820: {'Lahore': 'Sikh Empire', 'Multan': 'Sikh Empire', 'Srinagar': 'Sikh Empire', 'Jammu': 'Sikh Empire',
           'Attock': 'Sikh Empire', 'Peshawar': 'Durrani Empire', 'Kabul': 'Durrani Empire', 'Leh': None,
           'Ludhiana': 'Company rule in India', 'Patiala': 'Company rule in India',
           'Delhi': 'Company rule in India', 'Pune': 'Company rule in India',
           'Lucknow': 'Awadh', 'Karachi': 'Sindh', 'Hyderabad': 'Hyderabad State',
           'Santiago': 'Chile', 'Bogota': 'Gran Colombia'},
    1840: {'Lahore': 'Sikh Empire', 'Peshawar': 'Sikh Empire', 'Srinagar': 'Sikh Empire', 'Leh': 'Sikh Empire',
           'Kabul': 'Emirate of Afghanistan', 'Karachi': 'Sindh', 'Lucknow': 'Awadh',
           'Delhi': 'Company rule in India', 'Austin': 'Republic of Texas'},
    1849: {'Lahore': 'Company rule in India', 'Peshawar': 'Company rule in India', 'Multan': 'Company rule in India',
           'Srinagar': 'Jammu and Kashmir', 'Leh': 'Jammu and Kashmir', 'Karachi': 'Company rule in India',
           'Lucknow': 'Awadh', 'Kabul': 'Emirate of Afghanistan'},
    1857: {'Lucknow': 'Company rule in India', 'Nagpur': 'Company rule in India', 'Lahore': 'Company rule in India',
           'Srinagar': 'Jammu and Kashmir', 'Hyderabad': 'Hyderabad State', 'Mysore': 'Kingdom of Mysore'},
    1880: {'Lahore': 'British Raj', 'Delhi': 'British Raj', 'Lucknow': 'British Raj', 'Pune': 'British Raj',
           'Hyderabad': 'Hyderabad State', 'Mysore': 'Kingdom of Mysore', 'Srinagar': 'Jammu and Kashmir',
           'Jaipur': 'Rajput states', 'Gwalior': 'Gwalior State', 'Kabul': 'Emirate of Afghanistan',
           'Yangon': 'Burma'},
    1890: {'Khartoum': 'Mahdist State', 'Lahore': 'British Raj', 'Yangon': 'British Raj'},
    1900: {'Khartoum': 'Anglo-Egyptian Sudan', 'Lahore': 'British Raj'},
    1910: {'Lahore': 'British Raj', 'Srinagar': 'Jammu and Kashmir', 'Hyderabad': 'Hyderabad State'},
    1945: {'Lahore': 'British Raj', 'Delhi': 'British Raj', 'Dhaka': 'British Raj',
           'Hyderabad': 'Hyderabad State', 'Srinagar': 'Jammu and Kashmir'},
    1947: {'Lahore': 'Pakistan', 'Karachi': 'Pakistan', 'Peshawar': 'Pakistan', 'Delhi': 'India',
           'Calcutta': 'India', 'Dhaka': 'East Bengal', 'Hyderabad': 'Hyderabad State',
           'Srinagar': 'Jammu and Kashmir', 'Mysore': 'India', 'Jaipur': 'India'},
}
# None means the city must NOT be the Sikh Empire (Ladakh before 1834).
NOT_SIKH = {1815, 1820}


def owner(slide, lon, lat):
    hits = [h for h in slide.at(lon, lat) if h]
    return hits


OCEAN = [(64.0, 16.0), (91.0, 15.0), (73.0, 5.5), (18.0, 35.2), (-12.0, 46.0),
         (1.5, 58.5), (48.0, 14.0), (-30.0, 20.0), (8.0, 42.0)]


def geometry_audit(slides):
    """Fail on overlapping polities, on a ring wound so it covers the ocean,
    and on a polygon we drew that contains open water."""
    import math
    from shapely.geometry import shape, Point
    from shapely.strtree import STRtree
    from engine import ring_geo_area
    bad = []
    for year, slide in slides.items():
        geoms = []
        for f in slide.features:
            if not f.get('geometry'):
                continue
            props = f.get('properties') or {}
            name = props.get('NAME')
            try:
                g = shape(f['geometry'])
            except Exception:
                bad.append(('invalid', year, name))
                continue
            ours = props.get('SLIDE') == year or props.get('SOURCE')
            coords = f['geometry']['coordinates']
            polys = coords if f['geometry']['type'] == 'MultiPolygon' else [coords]
            if ours:
                for p in polys:
                    if p and ring_geo_area(p[0]) > 2 * math.pi - 0.05:
                        bad.append(('covers-ocean', year, name))
                        break
                for lon, lat in OCEAN:
                    if g.intersects(Point(lon, lat)):
                        bad.append(('ocean-point', year, name, (lon, lat)))
                        break
            geoms.append((name, g, ours))
        tree = STRtree([g for _, g, _ in geoms])
        for i, (n, g, ours) in enumerate(geoms):
            if not ours:
                continue
            for j in tree.query(g):
                if int(j) <= i:
                    continue
                m, h, _ = geoms[int(j)]
                if n == m:
                    continue
                try:
                    area = g.buffer(0).intersection(h.buffer(0)).area
                except Exception:
                    continue
                if area > 0.3:
                    bad.append(('overlap', year, n, m, round(area, 2)))
    return bad


def check(slides):
    bad = []
    for year, want in EXPECT.items():
        if year not in slides:
            continue
        s = slides[year]
        for city, exp in want.items():
            lon, lat = CITIES[city]
            hits = owner(s, lon, lat)
            got = hits[0] if hits else None
            if exp is None:
                if got == 'Sikh Empire':
                    bad.append((year, city, got, 'not Sikh Empire'))
            elif got != exp:
                bad.append((year, city, got, exp))
            if len(set(hits)) > 1:
                bad.append((year, city, hits, 'overlap'))
    return bad


def write_png(path, w, h, rgb):
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
    raw = b''.join(b'\x00' + rgb[y * w * 3:(y + 1) * w * 3] for y in range(h))
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')
    open(path, 'wb').write(png)


def preview(slide, bounds, path, cities=()):
    minx, miny, maxx, maxy = bounds
    w = 480
    h = max(80, int(w * (maxy - miny) / (maxx - minx)))
    # paint land white-ish, water dark, cities marked
    buf = bytearray([8, 12, 28] * w * h)
    prepared = []
    for f in slide.features:
        if not f.get('geometry'):
            continue
        try:
            from shapely.geometry import shape, box as sbox, Point
            g = shape(f['geometry'])
        except Exception:
            continue
        if not g.intersects(sbox(minx, miny, maxx, maxy)):
            continue
        name = (f.get('properties') or {}).get('NAME') or ''
        col = (40 + hash(name) % 180, 50 + hash(name[::-1]) % 160, 70 + hash(name[::2] or 'x') % 140)
        prepared.append((g, col, name))
    for y in range(h):
        lat = maxy - (y + 0.5) * (maxy - miny) / h
        for x in range(w):
            lon = minx + (x + 0.5) * (maxx - minx) / w
            p = Point(lon, lat)
            for g, col, name in prepared:
                if g.intersects(p):
                    i = (y * w + x) * 3
                    buf[i:i + 3] = bytes(col)
                    break
    for city in cities:
        lon, lat = CITIES[city]
        if not (minx <= lon <= maxx and miny <= lat <= maxy):
            continue
        x = int((lon - minx) / (maxx - minx) * w)
        y = int((maxy - lat) / (maxy - miny) * h)
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                xx, yy = x + dx, y + dy
                if 0 <= xx < w and 0 <= yy < h:
                    i = (yy * w + xx) * 3
                    buf[i:i + 3] = b'\xff\xff\xff'
    os.makedirs(os.path.dirname(path), exist_ok=True)
    write_png(path, w, h, bytes(buf))


def build():
    ensure_bases()
    mem = {}
    slides = {}
    for year, kind, src in ORDER:
        fc = load_base(src) if kind == 'orig' else json.loads(json.dumps(mem[src]))
        slide = Slide(year, fc)
        apply_south_asia(slide, year)
        apply_world(slide, year)
        mem[year] = slide.fc
        slides[year] = slide
        left = [x for x in slide.log if isinstance(x[0], str) and str(x[0]).startswith('leftover')]
        if left:
            print(year, 'SA', left)
    for year, slide in slides.items():
        if 1765 <= year <= 1910:
            latin_america.marajo(slide.features)
    of_1840, of_1878 = slides[1840].features, latin_america.marajo(load_base(1878)['features'])
    for year in latin_america.YEARS:
        slides[year].features = latin_america.lay(year, slides[year].features, of_1840, of_1878)
        slides[year].fc['features'] = slides[year].features
    slides[1910].features = around_1910.repair(1910, slides[1910].features, load_base(1914)['features'])
    slides[1910].features = africa_1900.repair(1910, slides[1910].features, africa_1900.somaliland(load_base(1914)['features']),
                                               load_base(1920)['features'])
    for year, slide in slides.items():
        slide.features = slide.fc['features'] = lost_land.repair(year, slide.features, lambda y: load_base(y)['features'])
    now = {year: slide.features for year, slide in slides.items()}
    second_look.mend(now, lambda y: now[y] if y in now else load_base(y)['features'])
    for year, slide in slides.items():
        slide.features = slide.fc['features'] = now[year]
    return slides


def main():
    check_only = '--check' in sys.argv
    do_preview = '--preview' in sys.argv or '--check' in sys.argv
    slides = build()
    bad = check(slides) + geometry_audit(slides)
    bad += [p for y in latin_america.YEARS for p in latin_america.problems(y, slides[y].features)]
    bad += around_1910.problems(1910, slides[1910].features) + africa_1900.problems(1910, slides[1910].features)
    bad += [p for y in slides for p in lost_land.problems(y, slides[y].features) + second_look.problems(y, slides[y].features)]
    for row in bad:
        print('FAIL', row)
    print('checks', sum(len(v) for v in EXPECT.values()), 'fail', len(bad))
    if do_preview:
        out = '/tmp/slides'
        sa = (67, 6, 92, 37)
        cities = ['Lahore', 'Delhi', 'Pune', 'Calcutta', 'Kabul', 'Srinagar', 'Multan', 'Hyderabad', 'Mysore']
        for y in (1720, 1740, 1765, 1785, 1810, 1820, 1840, 1849, 1857, 1890, 1947):
            preview(slides[y], sa, f'{out}/sa_{y}.png', cities)
        preview(slides[1810], (-12, 35, 32, 62), f'{out}/eu_1810.png',
                ['Paris', 'Berlin', 'Vienna', 'Warsaw', 'Rome', 'Madrid', 'London', 'Amsterdam'])
        preview(slides[1890], (-18, -35, 52, 38), f'{out}/af_1890.png', ['Khartoum', 'Lagos'])
        print('previews in', out)
    if bad or check_only:
        return 1 if bad else 0
    for year, slide in slides.items():
        slide.write()
        print('wrote', year, os.path.getsize(os.path.join(DATA, f'world_{year}.geojson')) // 1024, 'KB')
    years = upsert_index(sorted(slides))
    # gap report, 1700–1950
    span = [y for y in years if 1700 <= y <= 1950]
    gaps = [(a, b, b - a) for a, b in zip(span, span[1:]) if b - a > 25]
    print('snapshots', len(years), 'gaps>25y in 1700–1950:', gaps or 'none')
    return 0


if __name__ == '__main__':
    sys.exit(main())
