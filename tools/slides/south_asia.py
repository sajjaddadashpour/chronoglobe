"""South Asia by cutting the basemap's own polygons.

A new polity is a slice of a polygon the historical basemap already drew.
Rivers (Natural Earth) and two short mountain lines do the cutting, so the
coast and the uncut borders stay as they were. Nothing here is a hand-drawn hull.
"""
import os, json
from shapely.geometry import shape
from shapely.ops import unary_union
from engine import W, BASE, as_polys, make_valid
from cut import river, part_with, part_without, CREST, HILLS, BENGAL_EDGE


def _base_geom(year, name):
    g = json.load(open(os.path.join(BASE, f'world_{year}.geojson')))
    parts = [make_valid(shape(f['geometry'])) for f in g['features']
             if f.get('geometry') and (f.get('properties') or {}).get('NAME') == name]
    return unary_union(parts) if parts else None


def _stamp(slide, donor, parents, new_name, source):
    """Lay a polygon from another basemap year onto parents. The outline is the
    donor's, clipped to land the parents actually hold."""
    if donor is None:
        return
    slide.give(parents, donor, new_name, source)


def _punjab(maratha, include_peshawar, include_ladakh):
    """North of the Sutlej and (usually) east of the Indus, from the Maratha or
    Mughal blob. The Sutlej and the Indus are the Natural Earth centerlines."""
    north = part_with(maratha, river('Sutlej'), (74.36, 31.52))  # Lahore
    if north is None:
        return None, None, None
    east = part_with(north, river('Indus'), (74.36, 31.52))
    west = part_without(north, river('Indus'), (74.36, 31.52))  # Peshawar
    if east is None:
        return None, west, None
    plains = part_without(east, CREST, (77.58, 34.16))  # drop Leh
    ladakh = part_with(east, CREST, (77.58, 34.16))
    body = east if include_ladakh else plains
    if include_peshawar and west is not None and body is not None:
        body = unary_union([body, west])
        west = None
    return body, west, ladakh


def from_1815(slide, year):
    """1820, 1840, 1849, 1857. The 1815 Maratha polygon swallowed the Punjab;
    the Sutlej and the Indus give it back."""
    src = W + 'Sikh_Empire'
    mar = slide.named('Maratha Confederacy')
    if mar is None:
        return
    include_peshawar = year == 1840
    include_ladakh = year == 1840
    body, peshawar, ladakh = _punjab(mar, include_peshawar, include_ladakh)
    kashmir = None
    if year in (1849, 1857) and body is not None:
        # 1846: the hills become Jammu and Kashmir; the plains are annexed in 1849.
        kashmir = part_with(body, HILLS, (74.8, 34.08))
        plains = part_without(body, HILLS, (74.8, 34.08))
        if kashmir is not None and ladakh is not None:
            kashmir = unary_union([kashmir, ladakh])
        elif ladakh is not None:
            kashmir = ladakh
        body = plains
    if year in (1820, 1840) and body is not None:
        slide.give(['Maratha Confederacy'], body, 'Sikh Empire', src)
    elif year in (1849, 1857) and body is not None:
        slide.give(['Maratha Confederacy'], body, 'British East India Company', W + 'Second_Anglo-Sikh_War')
    if kashmir is not None:
        slide.give(['Maratha Confederacy'], kashmir, 'Jammu and Kashmir', W + 'Jammu_and_Kashmir_(princely_state)')
    if peshawar is not None:
        who = 'Durrani Empire' if year == 1820 else 'British East India Company'
        art = 'Durrani_Empire' if year == 1820 else 'Second_Anglo-Sikh_War'
        slide.give(['Maratha Confederacy'], peshawar, who, W + art)
    if ladakh is not None and year == 1820:
        slide.give(['Maratha Confederacy'], ladakh, 'Durrani Empire', W + 'Durrani_Empire')
    # Princely shapes taken from earlier basemap years, not redrawn.
    for donor_year, donor_name, new_name, art in (
        (1800, "Nizam's Dominions", 'Hyderabad State', 'Hyderabad_State'),
        (1800, 'Rajputs', 'Rajput states', 'Rajputana'),
        (1800, 'Bahawalpur', 'Bahawalpur', 'Bahawalpur_(princely_state)'),
        (1800, 'Sindh', 'Sindh', 'History_of_Sindh'),
    ):
        if new_name == 'Sindh' and year >= 1843:
            continue  # annexed 1843
        _stamp(slide, _base_geom(donor_year, donor_name), ['Maratha Confederacy'], new_name, W + art)
    if year >= 1856:
        slide.absorb(['Oudh'], 'British East India Company', W + 'Indian_Rebellion_of_1857')
    slide.absorb(['Maratha Confederacy', 'British East India Company'], 'Company rule in India', W + 'Company_rule_in_India')
    slide.rename('Mysore (Indian princely state)', 'Kingdom of Mysore', W + 'Kingdom_of_Mysore')
    slide.rename('Oudh', 'Awadh', W + 'Oudh_State')
    if year <= 1820:
        slide.rename('Afghanistan', 'Durrani Empire', W + 'Durrani_Empire')
    else:
        slide.rename('Afghanistan', 'Emirate of Afghanistan', W + 'Emirate_of_Afghanistan')


def from_1783(slide, year):
    """1765 and 1785. The 1783 map is already divided; trim only the Lahore polygon,
    which the basemap ran out to Peshawar and Ladakh."""
    lah = slide.named('Lahore')
    if lah is not None:
        peshawar = part_with(lah, river('Indus'), (71.52, 34.01))
        east = part_with(lah, river('Indus'), (74.36, 31.52))
        if peshawar is not None:
            slide.give(['Lahore'], peshawar, 'Durrani Empire', W + 'Durrani_Empire')
        if east is not None:
            kashmir = part_with(east, HILLS, (74.8, 34.08))
            plains = part_without(east, HILLS, (74.8, 34.08))
            if kashmir is not None:
                slide.give(['Lahore'], kashmir, 'Durrani Empire', W + 'Durrani_Empire')
            if plains is not None:
                slide.give(['Lahore'], plains, 'Sikh Confederacy', W + 'Sikh_Confederacy')
    slide.absorb(['Multan', 'Afghanistan', 'Durrani Empire'], 'Durrani Empire', W + 'Durrani_Empire')
    slide.rename('Bengal', 'Company rule in India', W + 'Company_rule_in_India')
    slide.rename('Golconda', 'Hyderabad State', W + 'Hyderabad_State')
    slide.rename('Oudh', 'Awadh', W + 'Oudh_State')
    slide.rename('Mysore', 'Kingdom of Mysore', W + 'Kingdom_of_Mysore')
    slide.rename('Mahratta states', 'Maratha Confederacy', W + 'Maratha_Confederacy')
    slide.rename('Sind', 'Sindh', W + 'History_of_Sindh')
    # year is unused beyond the shared 1783 picture; 1785 is the same decade.


def from_1715(slide, year):
    """1720 and 1740. One Mughal polygon. Bengal is cut off along the delta edge;
    1740 also returns Kabul to Persia along the Indus and stamps Awadh and Hyderabad
    from the shapes those states already have in the 1783 basemap."""
    mug = slide.named('Mughal Empire')
    if mug is None:
        return
    bengal = part_with(mug, BENGAL_EDGE, (88.36, 22.57))
    if bengal is not None:
        name = 'Nawabs of Bengal' if year < 1757 else 'Company rule in India'
        art = 'Nawabs_of_Bengal' if year < 1757 else 'Company_rule_in_India'
        slide.give(['Mughal Empire'], bengal, name, W + art)
    if year >= 1740:
        west = part_with(slide.named('Mughal Empire'), river('Indus'), (69.17, 34.53))
        if west is not None:
            slide.give(['Mughal Empire'], west, 'Persia', W + 'Afsharid_dynasty')
        # The 1783 basemap already draws these states. Lay those outlines on.
        _stamp(slide, _base_geom(1783, 'Maratha Confederacy'), ['Mughal Empire'], 'Maratha', W + 'Maratha_Confederacy')
        _stamp(slide, _base_geom(1783, 'Oudh'), ['Mughal Empire'], 'Awadh', W + 'Oudh_State')
        _stamp(slide, _base_geom(1783, 'Golconda'), ['Mughal Empire'], 'Hyderabad State', W + 'Hyderabad_State')
        _stamp(slide, _base_geom(1783, 'Mysore'), ['Mughal Empire', 'Hindu kingdoms'], 'Kingdom of Mysore', W + 'Kingdom_of_Mysore')
        _stamp(slide, _base_geom(1800, 'Rajputs'), ['Mughal Empire'], 'Rajput states', W + 'Rajputana')
    else:
        _stamp(slide, _base_geom(1783, 'Mysore'), ['Mughal Empire', 'Hindu kingdoms'], 'Kingdom of Mysore', W + 'Kingdom_of_Mysore')
    slide.rename('Maratha', 'Maratha Confederacy', W + 'Maratha_Confederacy')


def from_raj(slide, year):
    """1871, 1890, 1910. The Raj is one polygon. Princely states are the shapes
    the basemap already drew for them in 1800, cut back out of the Raj."""
    parent = 'British Raj'
    if slide.named(parent) is None:
        return
    for donor_year, donor_name, new_name, art in (
        (1800, "Nizam's Dominions", 'Hyderabad State', 'Hyderabad_State'),
        (1800, 'Mysore', 'Kingdom of Mysore', 'Kingdom_of_Mysore'),
        (1800, 'Rajputs', 'Rajput states', 'Rajputana'),
    ):
        _stamp(slide, _base_geom(donor_year, donor_name), [parent], new_name, W + art)
    hills = part_with(slide.named(parent), HILLS, (74.8, 34.08))
    if hills is not None:
        slide.give([parent], hills, 'Jammu and Kashmir', W + 'Jammu_and_Kashmir_(princely_state)')


def from_1947(slide):
    """Use the 1960 country outlines (the same basemap family) and cut Hyderabad
    back out with its 1800 shape. East Bengal is the part of Pakistan east of 87°E."""
    from shapely.geometry import box as sbox
    india = _base_geom(1960, 'India')
    pak = _base_geom(1960, 'Pakistan')
    bang = _base_geom(1960, 'Bangladesh')
    if pak is not None and bang is None:
        bang = pak.intersection(sbox(87.5, 20.5, 93.5, 27.2))
        pak = pak.difference(sbox(87.5, 20.5, 93.5, 27.2))
    # Replace the 1945 subcontinent polygons with these outlines.
    parents = ['India', 'Pakistan', 'Bangladesh', 'British Raj', 'Hyderabad State']
    land = slide.named(*[n for n in parents if slide.named(n) is not None]) if False else None
    # Subtract nothing from outside: give() clips each outline to whatever of
    # these names is actually on this map.
    present = [n for n in ('India', 'Pakistan', 'Bangladesh', 'British Raj') if slide.named(n) is not None]
    if india is not None:
        slide.give(present, india, 'India', W + 'Dominion_of_India')
    if pak is not None:
        slide.give(present, pak, 'Pakistan', W + 'Dominion_of_Pakistan')
    if bang is not None:
        slide.give(present, bang, 'East Bengal', W + 'East_Bengal')
    niz = _base_geom(1800, "Nizam's Dominions")
    if niz is not None:
        slide.give(['India'], niz, 'Hyderabad State', W + 'Hyderabad_State')
    hills = part_with(slide.named('India'), HILLS, (74.8, 34.08)) if slide.named('India') is not None else None
    if hills is not None:
        slide.give(['India', 'Pakistan'], hills, 'Jammu and Kashmir', W + 'Jammu_and_Kashmir_(princely_state)',
                   {'DISPUTED': 'India / Pakistan (accession, 1947)'})


def apply_south_asia(slide, year):
    if year in (1720, 1740):
        from_1715(slide, year)
    elif year in (1765, 1785):
        from_1783(slide, year)
    elif year in (1820, 1840, 1849, 1857):
        from_1815(slide, year)
    elif year in (1871, 1890, 1910):
        from_raj(slide, year)
    elif year == 1947:
        from_1947(slide)
    elif year == 1810:
        # Keep the 1800 basemap shapes. Only the name changes, and only where
        # the Sikhs' own polygon is the one the basemap drew.
        slide.rename('Sikhs', 'Sikh Empire', W + 'Sikh_Empire')
        slide.rename("Nizam's Dominions", 'Hyderabad State', W + 'Hyderabad_State')
        slide.rename('Mysore', 'Kingdom of Mysore', W + 'Kingdom_of_Mysore')
        slide.rename('Oudh', 'Awadh', W + 'Oudh_State')
