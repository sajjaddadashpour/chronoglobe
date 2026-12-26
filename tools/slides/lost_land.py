"""Land that fell off the maps, or into the wrong hands, for a stretch of years.

Written by the traveler Lacuna on 25 December 2026, after looking for land with no name. The lost labels are from
Postliminy, who read every line of tools/check/returns-baseline.json that same day.

- Haiti: no shape at all on 1765, 1783, 1785, 1800 and 1810, between maps that have one. Those years hold the whole
  Haitian Revolution. It takes the 1815 basemap's own shape, which 1740 also has.
- Corsica and Sardinia: no shape on 1765, 1783 and 1785. They take the 1800 basemap's shapes.
- The southern Balkans: from 1871 to 1890 Greece holds Albania, Skopje and Prizren, and from 1878 Bulgaria holds
  Bitola, Edirne, the land behind Salonica, and Crete. The 1900 basemap cuts the same ground (Serbia and Montenegro have the same outlines)
  as Ottoman, Greek, Bulgarian and Romanian land, so those pieces are laid in. In 1871 the Bulgarian piece is Ottoman too.
- Corsica is Italian on 1914 only. It goes back to France.
- 1900, 1910, 1914: Chad and Ubangi-Shari are drawn as French West Africa. They were French Congo, then French
  Equatorial Africa. The shape is cut along the line that the 1920 basemap draws between the two.

- Lost labels: Iceland from 1600 to 1740, Korea in 1530, the Philippines in 1600, and the Dutch islands from 1815 to
  1857, whose shapes still carry the name in another field.

What it leaves wrong: Dobruja is Romanian in 1871 (it became so in 1878), Epirus is Greek from 1871 (it became Greek in 1913) and Thessaly too (1881), because the 1900 basemap
has no line there. Martinique, Guadeloupe and Vancouver Island are missing from 1765 to 1810 as well.

No geometry library needed: python3 tools/slides/lost_land.py. Running it twice changes nothing.
"""
import json
import os

from latin_america import DATA, at, border, feature, inside, name, near, polys
from africa_1900 import split

PAP, CORTE, NUORO = (-72.3, 18.6), (9.12, 42.24), (9.09, 40.04)
TIRANA, SOFIA, CRETE, BUCHAREST, BANGUI = (19.9, 41.3), (23.3, 42.7), (24.9, 35.2), (26.1, 44.45), (18.7, 4.6)
ICELAND, KOREA, LUZON = (-18.5, 65.0), (127.0, 37.0), (121.0, 16.0)
ISTANBUL, CHALKIDIKI = (28.4, 41.15), (23.4, 40.35)     # small pieces beside the others, now inside the Ottoman one


def piece(features, point):
    """The one polygon that covers a point."""
    return next(p for f in features for p in polys(f.get('geometry')) if inside(*point, p[0]))


LABELS = (((1600, 1650, 1700, 1715, 1720, 1740), ICELAND, 'Denmark-Norway', 'Iceland_under_Dano-Norwegian_rule'),
          ((1530,), KOREA, 'Korea', 'Joseon'), ((1600,), LUZON, 'Philippines', 'Captaincy_General_of_the_Philippines'))


def named(f, year, where, new, article):
    """Give a nameless feature its name back. If it holds other land too, only the piece at `where` takes the name."""
    ps = polys(f.get('geometry'))
    hit = [p for p in ps if inside(*where, p[0])]
    if name(f) or not hit:
        return [f]
    if new == 'Philippines':        # its eight islands are the whole feature
        hit = ps
    rest = [p for p in ps if p not in hit]
    return [feature(new, year, article, hit)] + ([{**f, 'geometry': {'type': 'MultiPolygon', 'coordinates': rest}}] if rest else [])


def repair(year, features, get):
    fs = features
    for years, where, new, article in LABELS:
        if year in years and not at(fs, *where):
            fs = [named(f, year, where, new, article) for f in fs]
            fs = [f for part in fs for f in part]
    if 1815 <= year <= 1857:
        fs = [{**f, 'properties': {**f['properties'], 'NAME': 'Dutch East Indies'}}
              if not name(f) and (f.get('properties') or {}).get('SUBJECTO') == 'Dutch East Indies' else f for f in fs]
    if year in (1765, 1783, 1785, 1800, 1810) and not at(fs, *PAP):
        fs = fs + [feature('Haiti', year, 'Saint-Domingue' if year < 1804 else 'Haiti', [piece(get(1815), PAP)])]
    if year in (1765, 1783, 1785) and not at(fs, *CORTE):
        who = ('Corsican Republic', 'Corsican_Republic') if year < 1768 else ('France', 'French_conquest_of_Corsica')
        fs = fs + [feature(who[0], year, who[1], [piece(get(1800), CORTE)]),
                   feature('Kingdom of Sardinia', year, 'Kingdom_of_Sardinia', [piece(get(1800), NUORO)])]
    if year in (1871, 1878, 1880, 1890) and at(fs, *TIRANA) != ['Ottoman Empire']:
        src = get(1900)
        # Out go exactly the pieces that cover these six places, whatever they are called.
        gone = [piece(fs, q) for q in (TIRANA, SOFIA, CRETE, BUCHAREST, ISTANBUL, CHALKIDIKI)]
        kept = []
        for f in fs:
            keep = [p for p in polys(f.get('geometry')) if not any(p is g for g in gone)]
            if len(keep) == len(polys(f.get('geometry'))):
                kept.append(f)
            elif keep:
                kept.append({**f, 'geometry': {'type': 'MultiPolygon', 'coordinates': keep}})
        fs = kept
        ottoman = [piece(src, TIRANA), piece(src, CRETE)] + ([piece(src, SOFIA)] if year == 1871 else [])
        fs = fs + [feature('Ottoman Empire', year, 'Ottoman_Empire', ottoman),
                   feature('Greece', year, 'Kingdom_of_Greece', [piece(src, (22.4, 39.6))]),
                   feature('Romania', year, 'United_Principalities_of_Moldavia_and_Wallachia' if year < 1878 else 'Principality_of_Romania'
                           if year < 1881 else 'Kingdom_of_Romania', [piece(src, BUCHAREST)])]
        if year > 1871:
            fs = fs + [feature('Bulgaria', year, 'Principality_of_Bulgaria', [piece(src, SOFIA)])]
    if year == 1914 and at(fs, *CORTE) != ['France']:
        corsica = piece(fs, CORTE)
        fs = [({**f, 'geometry': {'type': 'MultiPolygon', 'coordinates': [p for p in polys(f['geometry']) if p is not corsica]}}
               if any(p is corsica for p in polys(f.get('geometry'))) else f) for f in fs]
        fs = fs + [feature('France', year, 'French_conquest_of_Corsica', [corsica])]
    if year in (1900, 1910, 1914) and at(fs, *BANGUI) == ['French West Africa']:
        whole = piece(fs, BANGUI)
        line = border(piece(get(1920), (0.0, 14.0))[0], piece(get(1920), BANGUI)[0])
        # The two ends must sit on the older outline, so use its nearest corners.
        ends = [min(whole[0], key=lambda q: near(q, e)) for e in (line[0], line[-1])]
        line = [ends[0]] + line[1:-1] + [ends[1]]
        east, west = split(whole[0], line, BANGUI)
        fs = [({**f, 'geometry': {'type': 'MultiPolygon', 'coordinates': [[west] if p is whole else p for p in polys(f['geometry'])]}}
               if any(p is whole for p in polys(f.get('geometry'))) else f) for f in fs]
        fs = fs + [feature('French Congo' if year == 1900 else 'French Equatorial Africa', year, 'French_Equatorial_Africa', [[east]])]
    return fs


YEARS = (1530, 1600, 1650, 1700, 1715, 1720, 1740, 1765, 1783, 1785, 1800, 1810, 1815, 1820, 1840, 1849, 1857,
         1871, 1878, 1880, 1890, 1900, 1910, 1914)
WANT = [((1600, 1650, 1700, 1715, 1720, 1740), ICELAND, 'Denmark-Norway'), ((1530,), KOREA, 'Korea'), ((1600,), LUZON, 'Philippines'),
        ((1765, 1783, 1785, 1800, 1810, 1815), PAP, 'Haiti'), ((1783, 1785, 1800, 1914), CORTE, 'France'),
        ((1765,), CORTE, 'Corsican Republic'), ((1765, 1783, 1785, 1800), NUORO, 'Kingdom of Sardinia'),
        ((1871, 1878, 1880, 1890, 1900), TIRANA, 'Ottoman Empire'), ((1871,), SOFIA, 'Ottoman Empire'),
        ((1878, 1880, 1890), SOFIA, 'Bulgaria'), ((1871, 1878, 1880, 1890), CRETE, 'Ottoman Empire'),
        ((1871, 1878, 1880, 1890), (23.0, 40.75), 'Ottoman Empire'), ((1871, 1878, 1880, 1890), (22.0, 37.5), 'Greece'),
        ((1871, 1878, 1880, 1890), BUCHAREST, 'Romania'), ((1910, 1914), BANGUI, 'French Equatorial Africa'),
        ((1900,), BANGUI, 'French Congo'), ((1900, 1910, 1914), (-8.0, 12.6), 'French West Africa'),
        ((1815, 1820, 1840, 1849, 1857), (115.1, -8.4), 'Dutch East Indies')]


def problems(year, features):
    return [(year, q, at(features, *q), n) for years, q, n in WANT if year in years and at(features, *q) != [n]]


def main():
    def load(p):
        with open(p, encoding='utf-8') as fh:
            return json.load(fh)
    get = lambda y: load(os.path.join(DATA, f'world_{y}.geojson'))['features']
    bad, todo = [], []
    for y in YEARS:
        for p in (os.path.join(DATA, f'world_{y}.geojson'), os.path.join(DATA, 'detail', f'world_{y}.orig.geojson')):
            if os.path.exists(p):
                m = load(p)
                new = repair(y, m['features'], get)
                bad += problems(y, new)
                if new != m['features']:
                    todo.append((p, {**m, 'features': new}))
    for b in bad:
        print('FAIL', b)
    if bad:
        return 1
    for p, m in todo:
        with open(p, 'w', encoding='utf-8') as fh:
            json.dump(m, fh, separators=(',', ':'), ensure_ascii=False)
        print('wrote', os.path.relpath(p, DATA))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
