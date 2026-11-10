"""Border changes outside South Asia, 1700–1950.

Each edit is a carve: land moves from whoever holds it to the new polity, and
everything outside the carved shape is left as the basemap drew it. Sources are
the Wikipedia articles that describe the change.
"""
import os, json
from shapely.geometry import box
from shapely.ops import unary_union
from engine import W, poly, as_polys, BASE, geom_of

_CACHE = {}


def feats(year):
    if year not in _CACHE:
        _CACHE[year] = json.load(open(os.path.join(BASE, f'world_{year}.geojson')))['features']
    return _CACHE[year]


def g(year, *names):
    return geom_of(feats(year), *names)


def _find(features, pred):
    for f in features:
        n = (f.get('properties') or {}).get('NAME') or ''
        if pred(n):
            return n
    return None


# --- Europe, 1810: First French Empire at its greatest extent before Russia ---
FRANCE = [
    (-5.4,48.7),(-1.8,43.35),(2.6,42.35),(7.6,47.55),(7.9,49.1),(8.3,50.6),
    (9.4,52.1),(10.7,53.95),(6.2,53.9),(3.4,52.4),(1.6,51.05),(-2.2,49.7),(-5.2,48.4),
]
# Two simple rings. A single outline of French Italy was self-crossing and collapsed.
FRANCE_PIEDMONT = [(6.5,45.25),(8.35,45.25),(8.7,43.9),(7.4,43.7),(6.6,44.2)]
FRANCE_TUSCANY = [(9.5,44.2),(11.7,44.2),(12.7,43.2),(12.9,41.45),(11.6,41.55),(10.6,42.7),(9.7,43.3)]
ILLYRIA = [
    (13.3,46.55),(16.3,46.5),(16.5,45.0),(18.3,42.65),(17.2,42.45),(14.2,44.3),(13.5,45.6),
]
ITALY_NAP = [
    (8.35,45.2),(8.8,46.5),(12.8,46.7),(13.6,45.4),(12.7,43.7),(11.6,44.15),(10.0,44.15),(8.8,44.7),
]
NAPLES = [(13.9,42.15),(15.7,41.9),(16.9,41.0),(18.5,40.0),(15.6,39.9),(14.6,40.2),(13.7,41.2)]
SICILY = [(12.35,38.35),(15.7,38.35),(15.7,36.6),(12.35,36.6)]
WARSAW = [(16.4,54.35),(23.2,54.3),(23.6,51.6),(22.2,50.15),(18.8,49.85),(16.9,51.5),(16.0,52.6)]
RHINE = [(7.7,47.7),(8.4,49.4),(9.6,51.6),(12.2,52.25),(13.6,51.7),(14.0,50.2),(13.8,48.2),(12.6,47.4),(9.6,47.35),(8.2,47.6)]
FINLAND = [(20.6,60.0),(22.5,60.4),(25.5,65.2),(29.5,65.6),(31.2,62.8),(29.8,60.3),(26.0,59.9),(22.8,60.0)]
# Outer Manchuria, ceded by Qing China in 1858–60. Carved only out of Russia, so a
# generous ring cannot eat land the basemap already gives to China.
MANCHURIA = [(121.0,53.2),(126.5,55.2),(135.5,54.8),(140.8,48.2),(137.5,45.0),(134.2,42.6),(130.6,42.7),(130.2,45.0),(127.0,47.8),(123.5,47.6),(121.2,50.2)]
FLORIDA = [(-87.7,31.05),(-80.0,31.05),(-80.0,24.5),(-83.0,24.5),(-87.7,29.6)]
OREGON = [(-124.8,49.0),(-111.0,49.0),(-111.0,42.0),(-124.8,42.0)]
TEXAS = [(-106.6,36.5),(-93.9,36.5),(-93.9,25.8),(-99.2,25.8),(-106.6,29.5)]
GADSDEN = [(-111.1,32.6),(-108.2,32.6),(-108.2,31.2),(-111.1,31.2)]


def _us_name(slide):
    for n in ('United States', 'United States of America'):
        if any((f.get('properties') or {}).get('NAME') == n for f in slide.features):
            return n
    return 'United States'


def _qing_name(slide):
    for n in ('Qing Empire', 'Manchu Empire', 'China'):
        if any((f.get('properties') or {}).get('NAME') == n for f in slide.features):
            return n
    return 'Qing Empire'


def europe_1810(slide):
    src = W + 'First_French_Empire'
    france = unary_union([poly(FRANCE), poly(FRANCE_PIEDMONT), poly(FRANCE_TUSCANY), poly(ILLYRIA)])
    slide.carve(france, 'French Empire', src)
    slide.carve(poly(ITALY_NAP), 'Kingdom of Italy (Napoleonic)', W + 'Kingdom_of_Italy_(Napoleonic)')
    slide.carve(poly(NAPLES), 'Kingdom of Naples', W + 'Kingdom_of_Naples_(Napoleonic)')
    slide.carve(poly(SICILY), 'Kingdom of Sicily', W + 'Kingdom_of_Sicily')
    slide.carve(poly(WARSAW), 'Grand Duchy of Warsaw', W + 'Grand_Duchy_of_Warsaw')
    slide.carve(poly(RHINE), 'Confederation of the Rhine', W + 'Confederation_of_the_Rhine')
    slide.carve(poly(FINLAND), 'Russian Empire', W + 'Finnish_War', only_from={'Sweden', 'Sweden–Norway'})
    slide.rename('Helvetic Republic', 'Swiss Confederation', W + 'Act_of_Mediation')
    slide.rename('Batavian Republic', 'French Empire', src)


def americas(slide, year):
    """Each snapshot is based on the previous one, so only the change at that year is applied."""
    src_ind = W + 'Spanish_American_wars_of_independence'
    if year in (1783, 1800, 1815):
        # Back to Spain, 1783–1821. The basemap paints Florida as already American.
        slide.carve(poly(FLORIDA), 'Spanish Florida', W + 'Spanish_Florida',
                    only_from={'United States', 'United States of America'})
    if year in (1815, 1820, 1840):
        slide.carve(poly(OREGON), 'Oregon Country', W + 'Oregon_Country',
                    {'DISPUTED': 'United States / United Kingdom (joint occupation, 1818–1846; overlapping claims before that)'},
                    only_from={'United States', 'United States of America'})
    if year == 1810:
        slide.rename('Viceroyalty of the Río de la Plata', 'United Provinces of the Río de la Plata', src_ind)
    if year == 1820:
        slide.rename('Viceroyalty of Brazil', 'Kingdom of Brazil', W + 'United_Kingdom_of_Portugal,_Brazil_and_the_Algarves')
        slide.rename('Spanish Florida', 'United States', W + 'Adams%E2%80%93On%C3%ADs_Treaty')
        chile = g(1878, 'Chile')
        if chile is not None:
            slide.carve(chile, 'Chile', W + 'Chilean_War_of_Independence')
        parts = [p for p in (g(1878, n) for n in ('Colombia', 'Venezuela', 'Ecuador')) if p is not None]
        if parts:
            slide.carve(unary_union(parts), 'Gran Colombia', W + 'Gran_Colombia')
    if year == 1840:
        slide.rename('Kingdom of Brazil', 'Empire of Brazil', W + 'Empire_of_Brazil')
        slide.rename('Viceroyalty of New Spain', 'Mexico', W + 'Mexican_War_of_Independence')
        for src_name, new, art in (
            ('Colombia', 'Republic of New Granada', 'Republic_of_New_Granada'),
            ('Venezuela', 'Venezuela', 'Venezuela'),
            ('Ecuador', 'Ecuador', 'Ecuador'),
            ('Peru', 'Peru', 'Independence_of_Peru'),
            ('Bolivia', 'Bolivia', 'Bolivian_War_of_Independence'),
            ('Argentina', 'Argentine Confederation', 'Argentine_Confederation'),
            ('Uruguay', 'Uruguay', 'Uruguay'),
            ('Paraguay', 'Paraguay', 'Paraguay'),
        ):
            geom = g(1878, src_name)
            if geom is not None:
                slide.carve(geom, new, W + art)
        slide.carve(poly(TEXAS), 'Republic of Texas', W + 'Republic_of_Texas',
                    only_from={'Mexico', 'Viceroyalty of New Spain'})
        alg = g(1878, 'Algeria (FR)', 'Algeria')
        if alg is not None:
            slide.carve(alg, 'French Algeria', W + 'French_conquest_of_Algeria')
    if year in (1849, 1857):
        us = g(1878, 'United States of America', 'United States')
        if us is not None:
            cur = geom_of(slide.features, 'United States', 'United States of America')
            add = us.difference(cur) if cur is not None else us
            add = as_polys(add.intersection(box(-130, 24, -66, 49.5)))
            if year < 1853 and add is not None:
                add = as_polys(add.difference(poly(GADSDEN)))
            if add is not None:
                slide.carve(add, _us_name(slide), W + 'Mexican%E2%80%93American_War')


def africa(slide, year):
    """Scramble-era colonies. 1890 is mid-scramble; 1900 has the reconquest of Sudan
    and Madagascar, and still not the 1912 Moroccan protectorate."""
    if year not in (1890, 1900):
        return
    def take(src_names, new, article, clip=None):
        geom = g(1914, *src_names)
        if geom is None:
            slide.log.append(('missing', new, src_names))
            return
        if clip is not None:
            geom = as_polys(geom.intersection(clip))
        if geom is None:
            return
        slide.carve(geom, new, W + article)

    take(['Algeria', 'Algeria (FR)'], 'French Algeria', 'French_Algeria')
    take(['Tunisia', 'Tunis', 'Tunisia (FR)'], 'French Tunisia', 'French_protectorate_of_Tunisia')
    take(['Belgian Congo', 'Zaire', 'Congo Free State'], 'Congo Free State' if year < 1908 else 'Belgian Congo',
         'Congo_Free_State' if year < 1908 else 'Belgian_Congo')
    take(['German South-West Africa', 'South-West Africa'], 'German South-West Africa', 'German_South-West_Africa')
    take(['German E. Africa (Tanganyika)', 'German East Africa', 'Tanzania, United Republic of'],
         'German East Africa', 'German_East_Africa')
    take(['Kamerun', 'Cameroon', 'German Cameroon'], 'German Kamerun', 'Kamerun')
    take(['Togo', 'Togoland', 'German Togoland'], 'German Togoland', 'Togoland')
    take(['Angola', 'Angola (Portugal)'], 'Portuguese Angola', 'Portuguese_Angola')
    take(['Mozambique', 'Portuguese East Africa'], 'Portuguese Mozambique', 'Portuguese_Mozambique')
    # French West Africa in 1914 reaches the Sahara. In 1890 France held the Senegal
    # coast and was pushing inland; clip to the west so the Sokoto interior stays.
    fwa_clip = box(-20, 4, -2, 25) if year == 1890 else box(-20, 2, 16, 25)
    take(['French West Africa'], 'French West Africa', 'French_West_Africa', fwa_clip)
    take(['Gold Coast', 'Ghana'], 'Gold Coast', 'Gold_Coast_(British_colony)')
    take(['Sierra Leone'], 'Sierra Leone', 'Sierra_Leone_Colony_and_Protectorate')
    # 1914 Nigeria is the whole protectorate. Clip to the coast Britain actually held.
    nig = g(1914, 'Nigeria', 'Lagos')
    if nig is not None:
        clip = box(2.6, 5.9, 4.6, 6.8) if year == 1890 else box(2.5, 4.2, 14.5, 8.5)
        piece = as_polys(nig.intersection(clip))
        if piece is not None:
            slide.carve(piece, 'Lagos Colony' if year == 1890 else 'Southern Nigeria Protectorate', W + 'Lagos_Colony')
    if year >= 1896:
        take(['Madagascar', 'Madagascar (France)'], 'French Madagascar', 'French_Madagascar')
    if year >= 1899:
        take(['Anglo-Egyptian Sudan', 'Sudan'], 'Anglo-Egyptian Sudan', 'Anglo-Egyptian_Sudan')
    else:
        take(['Anglo-Egyptian Sudan', 'Sudan'], 'Mahdist State', 'Mahdist_State')
    # Egypt itself stays; Libya stays Ottoman (Italy arrives in 1911). Morocco stays independent.


def east_asia(slide, year):
    if year < 1860:
        qing = _qing_name(slide)
        slide.carve(poly(MANCHURIA), qing, W + 'Convention_of_Peking', only_from={'Russian Empire', 'Russia', 'USSR'})
    if year < 1868:
        slide.rename('Japan', 'Tokugawa shogunate', W + 'Tokugawa_shogunate')
        slide.rename('Imperial Japan', 'Tokugawa shogunate', W + 'Tokugawa_shogunate')
    if 1868 <= year < 1885:
        # 1871 is based on the 1878 map, which already says Imperial Japan. Leave it.
        pass
    if year >= 1867:
        us = _us_name(slide)
        slide.carve(box(-170, 51, -129, 72), us, W + 'Alaska_Purchase',
                    only_from={'Russian Empire', 'Russia'})
    if 1885 <= year:
        # Burma annexed 1885. If a separate Burma feature survives, fold it into the Raj
        # only on slides whose South Asia remainder is already the Raj. Independent
        # Burma on earlier slides is left alone.
        pass
    if year < 1885:
        burma = g(1815, 'Burma') or g(1783, 'Burma')
        if burma is not None:
            slide.carve(burma, 'Burma', W + 'Konbaung_dynasty',
                        only_from={'British Raj', 'Company rule in India', 'British East India Company', 'India'})
    elif year < 1948:
        # Third Anglo-Burmese War, 1885. Also folds Burma back in if a rebuild
        # started from an already-patched 1880 map that had drawn it separately.
        slide.rename('Burma', 'British Raj', W + 'Third_Anglo-Burmese_War')
    if year >= 1910 and year < 1945:
        slide.rename('Korea', 'Korea under Japanese rule', W + 'Japan%E2%80%93Korea_Treaty_of_1910')
    # 1871: Congress of Berlin has not happened. Bulgaria and Bosnia are still Ottoman.
    if year < 1878 and year >= 1860:
        for n in ('Bulgaria', 'Bosnia-Herzegovina', 'Eastern Rumelia', 'Bosnia and Herzegovina'):
            slide.rename(n, 'Ottoman Empire', W + 'Congress_of_Berlin')


def apply_world(slide, year):
    if year == 1765:
        slide.rename('United States of America', 'British North America', W + 'British_America')
        slide.rename('United States', 'British North America', W + 'British_America')
        plc = g(1715, 'Polish–Lithuanian Commonwealth')
        if plc is not None:
            slide.carve(plc, 'Polish–Lithuanian Commonwealth', W + 'Polish%E2%80%93Lithuanian_Commonwealth')
    if year == 1810:
        europe_1810(slide)
    americas(slide, year)
    africa(slide, year)
    east_asia(slide, year)
