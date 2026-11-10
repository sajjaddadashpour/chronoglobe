"""Changes outside South Asia, made by merging or stamping basemap polygons.

No hand-drawn hulls. A polity that grows takes the polygons the basemap already
drew for the lands it absorbed, so the coastlines and borders stay theirs.
"""
import os, json
from shapely.geometry import shape, box
from shapely.ops import unary_union
from shapely.validation import make_valid
from engine import W, BASE

_CACHE = {}


def _feats(year):
    if year not in _CACHE:
        _CACHE[year] = json.load(open(os.path.join(BASE, f'world_{year}.geojson')))['features']
    return _CACHE[year]


def donor(year, *names):
    want = set(names)
    parts = []
    for f in _feats(year):
        if f.get('geometry') and (f.get('properties') or {}).get('NAME') in want:
            try:
                parts.append(make_valid(shape(f['geometry'])))
            except Exception:
                pass
    return unary_union(parts) if parts else None


def europe_1810(slide):
    """France absorbs the polygons of the lands annexed by 1810. The German
    members of the Confederation of the Rhine keep their own outlines, united
    under one name. Italy north of Rome is Lombardy plus Venetia."""
    src = W + 'First_French_Empire'
    slide.absorb(
        ['France', 'Batavian Republic', 'Austrian Netherlands', 'Tuscany', 'Papal States'],
        'French Empire', src)
    slide.absorb(['Lombardy', 'Venetia'], 'Kingdom of Italy (Napoleonic)', W + 'Kingdom_of_Italy_(Napoleonic)')
    slide.absorb(
        ['Bavaria', 'Baden', 'Württemberg', 'Saxony', 'Swabia', 'Mecklenburg-Schwerin', 'Mecklenburg-Strelitz'],
        'Confederation of the Rhine', W + 'Confederation_of_the_Rhine')


def _us_growth():
    """Land in the 1878 United States that the 1815 map still gives to someone else.
    The new edge is those two basemaps' own borders."""
    later = donor(1878, 'United States of America', 'United States')
    early = donor(1815, 'United States', 'United States of America')
    if later is None or early is None:
        return None
    return later.difference(early.buffer(0.03))


def americas(slide, year):
    """Florida, Oregon, Texas and the Mexican cession are pieces of basemap
    polygons (1815 Spain/US, 1878 United States), not new outlines."""
    if year == 1810:
        slide.rename('Viceroyalty of the Río de la Plata', 'United Provinces of the Río de la Plata',
                     W + 'Spanish_American_wars_of_independence')
    if year == 1820:
        slide.rename('Viceroyalty of Brazil', 'Kingdom of Brazil',
                     W + 'United_Kingdom_of_Portugal,_Brazil_and_the_Algarves')
        chile = donor(1878, 'Chile')
        if chile is not None:
            slide.give(['Viceroyalty of Peru', 'Viceroyalty of New Granada', 'Viceroyalty of the Río de la Plata'],
                       chile, 'Chile', W + 'Chilean_War_of_Independence')
        gran = donor(1878, 'Colombia', 'Venezuela', 'Ecuador')
        if gran is not None:
            slide.give(['Viceroyalty of New Granada', 'Viceroyalty of Peru', 'Viceroyalty of New Spain'],
                       gran, 'Gran Colombia', W + 'Gran_Colombia')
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
            ('Chile', 'Chile', 'Chile'),
        ):
            geom = donor(1878, src_name)
            if geom is not None:
                slide.give(['Viceroyalty of Peru', 'Viceroyalty of New Granada', 'Viceroyalty of the Río de la Plata',
                            'Viceroyalty of New Spain', 'United Provinces of the Río de la Plata', 'Mexico',
                            'Gran Colombia', 'Viceroyalty of Brazil', 'Kingdom of Brazil'],
                           geom, new, W + art)
        growth = _us_growth()
        if growth is not None:
            from cut import river, part_with
            texas = part_with(growth, river('Rio Grande'), (-97.7, 30.3))
            if texas is not None:
                slide.give(['Mexico', 'Viceroyalty of New Spain'], texas, 'Republic of Texas', W + 'Republic_of_Texas')
        alg = donor(1878, 'Algeria (FR)', 'Algeria')
        if alg is not None:
            slide.give(['Algiers', 'Ottoman Empire', 'Algeria'], alg, 'French Algeria', W + 'French_conquest_of_Algeria')
    if year in (1849, 1857):
        growth = _us_growth()
        if growth is not None:
            slide.give(['Mexico', 'Viceroyalty of New Spain', 'United States', 'United States of America'],
                       growth, 'United States', W + 'Mexican%E2%80%93American_War')


def africa(slide, year):
    """1890 and 1900. Colonial shapes are the 1914 basemap polygons, clipped to
    land held in this year. Sudan in 1890 is the Mahdist State, not yet British."""
    if year not in (1890, 1900):
        return
    def take(src_names, new, article, clip=None):
        geom = donor(1914, *src_names)
        if geom is None:
            slide.log.append(('missing', new))
            return
        if clip is not None:
            geom = geom.intersection(clip)
        # Any land polygon may hold this ground; the stamp keeps only the overlap.
        slide.give(None if False else _all_names(slide), geom, new, W + article)

    def _all_names(slide):
        return list({(f.get('properties') or {}).get('NAME') for f in slide.features
                     if (f.get('properties') or {}).get('NAME') and not (f.get('properties') or {}).get('GULF_ISLAND')})

    take(['Algeria'], 'French Algeria', 'French_Algeria')
    take(['Tunisia', 'Tunis'], 'French Tunisia', 'French_protectorate_of_Tunisia')
    take(['Belgian Congo'], 'Congo Free State' if year < 1908 else 'Belgian Congo',
         'Congo_Free_State' if year < 1908 else 'Belgian_Congo')
    take(['German South-West Africa'], 'German South-West Africa', 'German_South-West_Africa')
    take(['German E. Africa (Tanganyika)', 'German East Africa'], 'German East Africa', 'German_East_Africa')
    take(['Kamerun'], 'German Kamerun', 'Kamerun')
    take(['Togoland', 'Togo'], 'German Togoland', 'Togoland')
    take(['Angola'], 'Portuguese Angola', 'Portuguese_Angola')
    take(['Mozambique'], 'Portuguese Mozambique', 'Portuguese_Mozambique')
    fwa = box(-18, 4, -2, 26) if year == 1890 else box(-18, 2, 16, 26)
    take(['French West Africa'], 'French West Africa', 'French_West_Africa', fwa)
    take(['Gold Coast'], 'Gold Coast', 'Gold_Coast_(British_colony)')
    take(['Sierra Leone'], 'Sierra Leone', 'Sierra_Leone_Colony_and_Protectorate')
    nig_clip = box(2.6, 5.9, 4.8, 6.9) if year == 1890 else box(2.4, 4.2, 14.6, 8.6)
    take(['Nigeria'], 'Lagos Colony' if year == 1890 else 'Southern Nigeria Protectorate', 'Lagos_Colony', nig_clip)
    if year >= 1896:
        take(['Madagascar (France)', 'Madagascar'], 'French Madagascar', 'French_Madagascar')
    sudan_name = 'Mahdist State' if year < 1899 else 'Anglo-Egyptian Sudan'
    sudan_art = 'Mahdist_State' if year < 1899 else 'Anglo-Egyptian_Sudan'
    take(['Anglo-Egyptian Sudan', 'Sudan'], sudan_name, sudan_art)


def east_asia(slide, year):
    if year >= 1910 and year < 1945:
        slide.rename('Korea', 'Korea under Japanese rule', W + 'Japan%E2%80%93Korea_Treaty_of_1910')
    if 1860 <= year < 1878:
        # 1871 is the 1878 map with the Congress of Berlin still in the future.
        for n in ('Bulgaria', 'Bosnia-Herzegovina', 'Eastern Rumelia', 'Bosnia and Herzegovina'):
            slide.rename(n, 'Ottoman Empire', W + 'Congress_of_Berlin')
    if year < 1885:
        burma = donor(1815, 'Burma') or donor(1783, 'Burma')
        if burma is not None:
            slide.give(['British Raj', 'Company rule in India', 'India'], burma, 'Burma', W + 'Konbaung_dynasty')


def apply_world(slide, year):
    if year == 1810:
        europe_1810(slide)
    americas(slide, year)
    africa(slide, year)
    east_asia(slide, year)
