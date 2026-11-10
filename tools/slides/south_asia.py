"""South Asia partitions, 1720–1947.

Rings are approximate (BORDERPRECISION 1): they follow the frontiers described
in the cited Wikipedia articles and are clipped to the basemap coastline.
Where two claims overlap, the earlier one wins, so small states are listed first.
"""
import json, os
from shapely.ops import unary_union
from engine import W, poly, unite, geom_of, BASE

# --- rings (lon, lat). Clockwise or not does not matter; shapely closes them. ---

MYSORE_SMALL = [(75.6,13.6),(76.7,13.9),(77.7,13.5),(77.9,12.3),(77.2,11.6),(76.1,11.6),(75.5,12.2),(75.4,13.0)]
MYSORE_TIPU = [(74.5,14.8),(75.6,15.2),(77.0,14.9),(78.4,13.6),(78.5,11.8),(78.1,10.5),(77.0,10.5),(76.2,11.0),(75.2,11.5),(74.6,12.4),(74.4,13.6)]
HYDERABAD = [(74.9,19.9),(76.6,20.5),(78.8,20.1),(81.1,19.0),(81.0,16.8),(80.0,15.7),(78.0,15.6),(76.6,16.3),(75.4,17.4),(74.7,18.8)]
AWADH_FULL = [(79.5,28.2),(81.2,28.5),(83.8,27.3),(84.2,25.8),(82.6,24.9),(80.4,25.2),(79.2,26.4),(79.2,27.4)]
AWADH_LATE = [(79.8,28.2),(81.3,28.3),(83.3,27.5),(83.0,26.3),(81.6,25.9),(80.0,25.9),(79.5,26.8)]
BENGAL = [(84.0,25.5),(86.0,26.6),(88.4,26.4),(90.0,26.0),(92.2,24.6),(92.3,22.0),(90.6,21.3),(88.6,21.4),(86.8,21.5),(85.4,20.2),(84.4,21.8),(83.6,24.2)]
RAJPUT = [(69.6,28.0),(72.4,29.3),(75.4,29.0),(77.0,27.9),(77.0,26.2),(75.6,24.2),(73.2,23.5),(71.0,23.8),(69.4,24.6),(69.0,26.6)]
MARATHA_1720 = [(72.7,20.4),(74.8,20.6),(75.4,18.4),(74.8,16.0),(73.2,15.8),(73.0,17.4),(72.6,19.0)]
MARATHA_1740 = [(68.8,24.0),(72.6,24.6),(75.2,23.6),(77.4,22.4),(80.4,21.6),(79.6,19.4),(75.4,16.0),(73.2,15.6),(72.4,18.2),(70.6,20.6),(69.2,22.2)]
MARATHA_1785 = [(68.8,24.2),(73.0,24.8),(76.4,25.2),(77.6,28.8),(78.8,29.0),(79.2,27.2),(80.2,25.2),(80.8,21.4),(79.2,19.2),(75.2,16.0),(73.0,15.6),(72.2,18.6),(70.4,21.0),(69.0,22.4)]
MARATHA_1810 = [(69.0,23.6),(73.2,24.0),(76.6,23.4),(78.4,22.2),(80.6,21.2),(79.4,19.0),(75.2,16.0),(73.0,15.8),(72.4,18.4),(70.4,20.8),(69.2,22.2)]
# Sikh frontiers. The southeast edge is the Sutlej after the 1809 Treaty of Amritsar.
SIKH_MISL = [(72.2,33.2),(74.4,33.4),(75.8,32.7),(77.2,32.0),(77.5,30.5),(76.4,29.5),(74.8,29.4),(73.0,30.0),(71.8,31.0),(71.8,32.4)]
SIKH_CIS = [(74.6,30.75),(76.4,31.15),(77.6,30.5),(77.4,29.3),(75.6,29.4),(74.4,30.15)]
SIKH_1800 = [(72.4,33.0),(74.4,33.2),(75.8,32.3),(76.8,31.7),(76.4,31.12),(75.5,30.95),(74.5,30.85),(73.6,30.6),(72.6,31.2),(72.2,32.4)]
SIKH_1815 = [(72.15,33.95),(73.6,33.7),(75.4,32.7),(76.8,31.7),(76.3,31.12),(75.4,30.95),(74.4,30.75),(73.2,30.7),(71.8,31.4),(71.6,32.6),(71.9,33.5)]
SIKH_1820 = [(72.3,34.3),(73.8,34.9),(75.2,34.6),(76.2,33.6),(77.0,32.4),(76.4,31.12),(75.4,30.95),(74.4,30.6),(73.2,29.9),(71.6,29.45),(70.7,30.2),(70.8,32.0),(71.5,33.3),(72.0,33.9)]
SIKH_1840 = [(71.05,34.4),(71.8,35.4),(74.0,36.0),(76.4,35.2),(78.6,34.8),(79.2,33.8),(77.6,32.5),(76.5,31.15),(75.4,30.95),(74.2,30.4),(72.6,29.5),(70.6,29.5),(70.3,31.4),(70.6,33.2),(70.9,34.1)]
KASHMIR_VALLEY = [(73.3,34.9),(74.8,35.3),(76.0,34.6),(76.2,33.6),(75.2,32.9),(74.0,33.0),(73.2,33.8)]
KASHMIR = [(73.2,35.9),(75.6,36.1),(78.2,35.3),(79.4,34.6),(79.0,33.2),(77.2,32.5),(75.4,32.4),(73.8,32.9),(73.0,34.4)]
PESHAWAR = [(70.9,34.5),(72.3,34.5),(72.4,33.7),(71.4,33.5),(70.6,33.6),(70.7,34.1)]
MULTAN = [(70.4,30.9),(72.2,31.0),(72.6,29.7),(71.2,29.5),(70.3,29.9)]
SINDH = [(66.6,26.4),(68.6,28.3),(70.4,28.5),(70.8,26.6),(69.2,23.7),(67.0,23.6),(66.4,24.8)]
BAHAWALPUR = [(70.2,29.3),(72.2,29.55),(73.5,29.5),(73.6,28.0),(71.4,27.7),(70.0,28.2)]
# Afghanistan and Balochistan, stopping west of Peshawar. The Peshawar ring is added only while the Durranis held it.
AFGHAN = [(63.6,37.2),(71.15,36.8),(71.2,34.7),(70.85,34.2),(70.4,33.0),(69.8,31.0),(69.4,29.0),(67.2,25.0),(63.6,25.0)]
GWALIOR = [(76.6,26.7),(78.8,26.9),(79.2,25.4),(78.2,24.5),(76.8,24.8),(76.2,25.8)]
INDORE = [(74.4,23.8),(76.6,23.9),(76.9,22.2),(75.6,21.5),(74.2,21.8),(74.0,22.9)]
BARODA = [(71.8,22.8),(73.6,23.3),(74.0,21.7),(73.0,21.5),(72.2,21.7),(71.6,22.2)]
NAGPUR = [(77.4,22.3),(80.4,22.5),(80.8,20.4),(78.8,19.7),(77.2,20.4),(77.0,21.4)]
TRAVANCORE = [(76.2,10.1),(77.3,9.9),(77.6,8.6),(77.0,8.1),(76.1,8.2),(75.9,9.2)]
COCHIN = [(76.05,10.25),(76.55,10.25),(76.65,9.65),(76.15,9.55),(76.0,9.9)]
CARNATIC = [(78.4,13.7),(80.5,13.9),(80.3,11.0),(79.0,10.2),(77.9,11.4),(78.0,12.8)]
BOMBAY = [(72.5,19.45),(73.05,19.5),(73.15,18.85),(72.75,18.75),(72.45,19.05)]
KANARA = [(74.4,14.4),(75.5,14.5),(75.7,12.2),(74.9,11.6),(74.3,12.4)]
CIS = [(74.3,30.85),(76.6,31.2),(77.8,30.5),(77.5,29.2),(75.0,29.3),(74.2,30.15)]
CIRCARS = [(83.6,19.4),(85.8,19.6),(87.0,20.4),(85.4,17.0),(83.6,16.2),(81.6,16.6),(82.4,18.0)]
BENARES = [(82.2,26.2),(84.0,26.0),(84.0,24.8),(82.6,24.6),(81.6,25.2)]
DOAB = [(76.6,29.7),(78.6,29.9),(79.4,28.2),(78.6,26.8),(77.2,26.8),(76.4,28.0)]
ASSAM = [(90.2,27.4),(93.6,27.6),(94.0,25.6),(92.6,24.4),(91.2,25.0),(90.4,26.2)]
DELHI_RUMP = [(76.6,29.3),(78.4,29.5),(78.6,28.0),(77.2,27.2),(76.2,27.8),(76.2,28.6)]

SA_BOX = (63.5, 6.0, 92.6, 37.3)


def _protect(year):
    keys = ['tibet', 'nepal', 'bhutan', 'ceylon', 'sri lanka', 'kandy', 'sikkim',
            'pondicherry', 'goa', 'portuguese', 'khanate', 'khiva', 'bukhara', 'bokhara',
            'qing', 'manchu', 'china', 'xinjiang']
    if year < 1784:
        keys.append('arakan')
    # 1947 repartitions the Raj but must not redraw Afghanistan, which was already set.
    if year >= 1947:
        keys += ['afghanistan', 'durrani', 'emirate', 'persia', 'iran']

    def fn(f):
        n = ((f.get('properties') or {}).get('NAME') or '').lower()
        if any(k in n for k in keys):
            return True
        return False
    return fn


def _add(claims, name, rings, source, extra=None):
    g = unite([poly(r) if not hasattr(r, 'geom_type') else r for r in rings])
    if g is None:
        return
    claims.append({'name': name, 'geom': g, 'source': source, 'extra': extra or {}})


def claims_for(year):
    """Return (claims, leftover_name, leftover_source) for one snapshot year."""
    C = []
    A = lambda n, rings, art, extra=None: _add(C, n, rings if isinstance(rings, list) and rings and isinstance(rings[0], tuple) else rings, W + art, extra)
    # _add expects a list of rings. A single ring is a list of pairs, so detect that.
    def add(name, rings, article, extra=None):
        if rings and isinstance(rings[0], tuple):
            rings = [rings]
        _add(C, name, rings, W + article, extra)

    # small states first
    if 1720 <= year <= 1946:
        add('Travancore', TRAVANCORE, 'Kingdom_of_Travancore')
        add('Cochin', COCHIN, 'Kingdom_of_Cochin')
    if year < 1826:
        add('Assam', ASSAM, 'Ahom_kingdom')
    if 1765 <= year <= 1946:
        add('Bahawalpur', BAHAWALPUR, 'Bahawalpur_(princely_state)')
    if 1740 <= year <= 1842 and year != 1765:
        add('Sindh', SINDH, 'History_of_Sindh')
    if 1740 <= year <= 1946:
        add('Rajput states', RAJPUT, 'Rajputana')
    if 1740 <= year <= 1946:
        add('Hyderabad State', HYDERABAD, 'Hyderabad_State')
    # Mysore
    if year >= 1761 and year < 1799:
        add('Kingdom of Mysore', MYSORE_TIPU, 'Kingdom_of_Mysore')
    elif 1720 <= year <= 1946:
        add('Kingdom of Mysore', MYSORE_SMALL, 'Kingdom_of_Mysore')
    # Awadh until annexation, Feb 1856
    if 1740 <= year <= 1855:
        add('Awadh', AWADH_LATE if year >= 1775 else AWADH_FULL, 'Oudh_State')
    # successor states of the confederacy after 1818; before that they are inside it
    if year >= 1818:
        add('Gwalior State', GWALIOR, 'Gwalior_State')
        add('Indore State', INDORE, 'Indore_State')
        add('Baroda State', BARODA, 'Baroda_State')
    if 1818 <= year < 1854:
        add('Nagpur State', NAGPUR, 'Nagpur_kingdom')
    if year >= 1846 and year < 1947:
        add('Jammu and Kashmir', KASHMIR, 'Jammu_and_Kashmir_(princely_state)')
    # Carnatic until the Company assumed it in 1801
    if 1720 <= year <= 1800:
        add('Carnatic', CARNATIC, 'Carnatic_Sultanate')
    # Independent nawabs until the 1765 diwani
    if 1720 <= year < 1757:
        add('Nawabs of Bengal', BENGAL, 'Nawabs_of_Bengal')

    # Sikh polities. 1800 shows both: Ranjit's kingdom and the remaining cis-Sutlej misls.
    if 1765 <= year <= 1799:
        add('Sikh Confederacy', SIKH_MISL, 'Sikh_Confederacy')
    elif year == 1800:
        add('Sikh Empire', SIKH_1800, 'Sikh_Empire')
        add('Sikh Confederacy', SIKH_CIS, 'Sikh_Confederacy')
    elif year in (1810, 1815):
        add('Sikh Empire', SIKH_1815, 'Sikh_Empire')
    elif year == 1820:
        add('Sikh Empire', SIKH_1820, 'Sikh_Empire')
    elif year == 1840:
        add('Sikh Empire', SIKH_1840, 'Sikh_Empire')

    # Afghanistan / Durrani / Persia, after the Sikh claim so the Sutlej and Indus edges stick
    afghan = [AFGHAN]
    if year == 1740:
        afghan.append(PESHAWAR)
        add('Persia', afghan, 'Afsharid_dynasty')
    elif 1747 <= year <= 1820:
        if year < 1818:
            afghan.append(MULTAN)
        if year < 1819:
            afghan.append(KASHMIR_VALLEY)
        if year < 1834:
            afghan.append(PESHAWAR)
        if year == 1765:
            afghan.append(SINDH)
        add('Durrani Empire', afghan, 'Durrani_Empire')
    elif 1826 <= year < 1926:
        add('Emirate of Afghanistan', AFGHAN, 'Emirate_of_Afghanistan')
    elif year >= 1926:
        add('Afghanistan', AFGHAN, 'Kingdom_of_Afghanistan')

    # Company lands before the Maratha claim, so a coastal presidency is not swallowed.
    company = []
    if 1757 <= year < 1858:
        company.append(BENGAL)
        company.append(BOMBAY)
    if 1766 <= year < 1858:
        company.append(CIRCARS)
    if 1775 <= year < 1858:
        company.append(BENARES)
    if 1799 <= year < 1858:
        company.append(KANARA)
    if 1803 <= year < 1858:
        company.append(DOAB)
    if 1801 <= year < 1858:
        company.append(CARNATIC)
    if 1809 <= year < 1858:
        company.append(CIS)
    if company and year < 1818:
        add('Company rule in India', company, 'Company_rule_in_India')

    # Maratha Confederacy before it was broken up in 1818
    if year == 1720:
        add('Maratha Confederacy', MARATHA_1720, 'Maratha_Confederacy')
    elif year == 1740:
        add('Maratha Confederacy', MARATHA_1740, 'Maratha_Confederacy')
    elif year in (1765,):
        add('Maratha Confederacy', MARATHA_1740, 'Maratha_Confederacy')
        add('Mughal Empire', DELHI_RUMP, 'Mughal_Empire')
    elif year in (1783, 1785, 1800):
        add('Maratha Confederacy', MARATHA_1785, 'Maratha_Confederacy')
    elif year in (1810, 1815):
        add('Maratha Confederacy', MARATHA_1810, 'Maratha_Confederacy')

    if year >= 1858:
        left, art = 'British Raj', 'British_Raj'
    elif year >= 1818:
        left, art = 'Company rule in India', 'Company_rule_in_India'
    elif year in (1783, 1785, 1800, 1810, 1815):
        left, art = 'Maratha Confederacy', 'Maratha_Confederacy'
    else:
        left, art = 'Mughal Empire', 'Mughal_Empire'
    return C, left, W + art


def apply_south_asia(slide, year):
    if year == 1947:
        return apply_partition(slide)
    if year < 1720 or (year > 1946 and year != 1947):
        return 0
    claims, left, src = claims_for(year)
    return slide.repool(SA_BOX, claims, left, src, _protect(year))


def apply_partition(slide):
    """15 August 1947: India, Pakistan and East Bengal, with Hyderabad still separate
    and Jammu and Kashmir disputed. Coastlines come from the 1960 basemap, which at
    this scale matches the Radcliffe line."""
    path = os.path.join(BASE, 'world_1960.geojson')
    feats = json.load(open(path))['features']
    india = geom_of(feats, 'India')
    pak = geom_of(feats, 'Pakistan')
    bang = geom_of(feats, 'Bangladesh', 'East Pakistan')
    if pak is not None and bang is None:
        from shapely.geometry import box as sbox
        east_box = sbox(87.5, 20.4, 93.2, 27.0)
        bang = pak.intersection(east_box)
        pak = pak.difference(east_box)
    claims = []
    def add(name, geom, article, extra=None):
        if geom is None:
            return
        claims.append({'name': name, 'geom': geom, 'source': W + article, 'extra': extra or {'BORDERPRECISION': 2}})
    add('Hyderabad State', poly(HYDERABAD), 'Hyderabad_State')
    add('Jammu and Kashmir', poly(KASHMIR), 'Jammu_and_Kashmir_(princely_state)',
        {'DISPUTED': 'India / Pakistan (accession, 1947)', 'BORDERPRECISION': 1})
    # The Khyber fringe sits between the protected Afghanistan shape and the 1960 Pakistan outline.
    add('Pakistan', poly([(70.4,35.0),(72.4,35.1),(72.2,33.6),(70.5,33.7),(70.2,34.3)]), 'Dominion_of_Pakistan')
    add('East Bengal', bang, 'East_Bengal')
    add('Pakistan', pak, 'Dominion_of_Pakistan')
    add('India', india, 'Dominion_of_India')
    return slide.repool(SA_BOX, claims, 'India', W + 'Dominion_of_India', _protect(1947))
