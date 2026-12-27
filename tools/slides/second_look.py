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
BARE = object()     # in `over`: land where the map has no shape at all. A new name of None makes it land with no name.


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

ARTA_TO_VOLOS = 39.08                          # the border of 1832, roughly a parallel
EPIRUS = land((20.17, 39.72), (20.22, 39.5), (20.45, 39.2), (20.7, 38.93), (20.96, 39.12), (21.1, 39.4), (21.2, 39.8), (20.9, 40.3), (19.9, 40.3))
MOSELLE = land((5.9, 49.6), (6.0, 49.0), (6.3, 48.85), (6.9, 48.62), (7.1, 48.4), (7.7, 48.6), (7.7, 49.2), (6.4, 49.6))   # Metz and its country
AMUR = box(114.0, 42.0, 143.0, 57.0)
PARANA = land((-57.2, -35.78), (-58.4, -35.8), (-59.8, -35.3), (-61.0, -34.6), (-62.2, -34.2), (-62.0, -31.2), (-60.4, -31.2), (-60.4, -32.8),
              (-58.6, -34.0), (-57.2, -35.0))                                    # Santa Fe to Buenos Aires, west of the river
GRANADA = land((-77.6, 8.6), (-75.6, 11.0), (-72.0, 12.4), (-71.8, 9.0), (-72.2, 6.6), (-73.2, 4.2), (-75.2, 2.0), (-76.6, 0.8), (-78.9, 1.4), (-77.4, 4.0))
ACEH = box(94.8, 2.6, 98.2, 6.2)
FLORIDA = box(-87.55, 24.3, -79.8, 30.75)
BALTIC = box(21.0, 56.0, 31.6, 59.95)           # Livonia, Estonia and Ingria, without Finland

# Drawn on 26 December 2026. OLD_GOA and NEW_GOA follow today's district lines, which the 1920 handbook's list of
# provinces matches; HALYCH follows the rivers, passes and towns in Voitovych's study and is 20 to 100 km rough;
# HARAR and MALACCA are marks, not borders: no source gives one.
OLD_GOA = land((73.89, 15.68), (73.90, 15.58), (73.94, 15.53), (73.97, 15.54), (73.93, 15.40), (74.01, 15.34), (74.08, 15.27), (74.05, 15.24),
               (74.07, 15.22), (74.05, 15.18), (73.97, 15.14), (73.6, 15.14), (73.6, 15.76), (73.76, 15.63))
NEW_GOA = land((73.87, 15.80), (73.88, 15.75), (73.95, 15.74), (74.00, 15.61), (74.17, 15.65), (74.19, 15.68), (74.26, 15.65), (74.25, 15.57),
               (74.29, 15.53), (74.26, 15.49), (74.34, 15.29), (74.26, 15.26), (74.32, 15.18), (74.28, 15.10), (74.30, 15.04), (74.21, 14.92),
               (74.10, 14.91), (74.04, 14.89), (73.6, 14.89), (73.5, 15.72), (73.68, 15.72), (73.83, 15.74))
HALYCH = land((22.65, 52.40), (23.19, 52.77), (23.82, 52.40), (24.36, 52.21), (25.30, 51.90), (26.55, 51.60), (27.16, 50.62), (27.00, 49.95),
              (26.20, 49.50), (26.20, 48.75), (25.74, 48.63), (25.20, 48.30), (24.46, 48.30), (23.60, 48.75), (22.90, 49.00), (22.00, 49.25),
              (21.70, 49.41), (21.70, 49.75), (21.95, 50.04), (22.42, 50.27), (22.90, 50.70), (23.00, 51.05), (23.30, 51.55), (22.90, 52.05))
HARAR = land((42.257, 9.385), (42.27, 9.31), (42.27, 9.22), (42.24, 9.19), (42.19, 9.22), (42.15, 9.21), (42.10, 9.23), (42.06, 9.23),
             (42.08, 9.31), (42.13, 9.38), (42.19, 9.365))
MALACCA = land((102.13, 2.27), (102.18, 2.33), (102.27, 2.33), (102.33, 2.28), (102.33, 2.17), (102.26, 2.18), (102.20, 2.21))
JAVA = land((104.9, -8.9), (104.9, -6.4), (105.75, -6.1), (106.0, -5.8), (108.0, -5.5), (114.45, -5.5), (114.45, -8.9))   # not the tip of Sumatra
MICHIGAN = box(-87.6, 41.5, -82.4, 46.2)
CAPE = box(16.0, -35.2, 27.0, -28.0)            # west of the Fish and Keiskamma rivers
CAPE_1849 = land((16.0, -35.2), (16.0, -28.0), (25.7, -28.0), (25.7, -30.8), (26.0, -31.4), (26.2, -32.3), (26.6, -32.8), (27.0, -33.4), (27.0, -35.2))   # Queenstown came in 1853
OHIO = land((-85.6, 38.7), (-84.5, 39.1), (-83.6, 38.65), (-82.2, 38.6), (-81.5, 39.3), (-80.7, 39.9), (-80.0, 40.45), (-79.3, 40.6), (-79.0, 42.2),
            (-80.5, 43.2), (-85.6, 43.2))       # north and west of the Ohio River

# Africa south of the Sahara before 1500, drawn on 27 December 2026 from dated sites (data/changelog.json, 2026-12-27-bantu).
# Each piece holds the regions where the first villages of farmers and potters have about the same date. The lines between them
# are 100 to 300 km rough, and they follow rivers, lakes and the rain line where a source names one.
GABON = land((7.0, -4.5), (11.8, -4.5), (13.3, -2.8), (14.2, 0.0), (14.6, 5.0), (13.0, 9.0), (5.0, 9.0), (5.0, 4.0))       # and southern Cameroon
INNER_CONGO = land((7.0, -4.5), (11.8, -4.5), (13.3, -2.8), (14.2, 0.0), (14.6, 5.0), (24.0, 5.0), (24.6, 2.5), (23.6, 0.0), (24.3, -2.5), (24.0, -4.5),
                   (16.5, -4.5), (16.5, -6.0), (7.0, -6.0))
KASAI = land((16.5, -6.0), (16.5, -4.5), (25.0, -4.5), (25.0, -7.5), (22.0, -8.0))
EAST_CONGO = land((24.0, 5.0), (24.6, 2.5), (23.6, 0.0), (24.3, -2.5), (24.0, -4.5), (25.0, -4.5), (25.0, -7.5), (28.5, -7.5), (29.2, -5.0), (28.9, -0.8), (28.9, 0.5), (27.5, 3.0))
WEST_OF_VICTORIA = land((29.2, -5.0), (28.9, -0.8), (31.8, -0.8), (33.0, -2.5), (32.5, -4.2), (31.0, -5.0))
NORTH_OF_VICTORIA = land((28.9, -0.8), (28.9, 0.5), (31.0, 1.5), (34.6, 1.0), (35.0, -1.0), (33.0, -2.5), (31.8, -0.8))
SWAHILI_SOUTH = land((37.8, -5.2), (39.2, -4.7), (41.5, -5.0), (41.5, -11.0), (37.5, -11.0), (37.5, -8.0))
SWAHILI_NORTH = land((38.6, -3.0), (39.9, -1.8), (41.6, -1.8), (41.5, -5.0), (39.2, -4.7), (37.8, -5.2))
UNYAMWEZI = land((29.2, -5.0), (31.0, -5.0), (32.5, -4.2), (33.0, -2.5), (34.6, -3.2), (37.8, -5.2), (37.5, -8.0), (37.5, -11.0), (34.5, -10.0),
                 (32.8, -8.8), (30.5, -8.2), (28.5, -7.5))
RIFT = land((33.0, -2.5), (35.0, -1.0), (34.6, 1.0), (35.0, 3.5), (37.8, 3.5), (38.6, 0.0), (38.6, -3.0), (37.8, -5.2), (34.6, -3.2))
NORTH_ANGOLA = land((11.5, -6.0), (16.5, -6.0), (22.0, -8.0), (21.6, -11.0), (19.0, -11.6), (16.0, -10.6), (13.5, -11.3), (11.5, -11.0))
NORTH_OF_ZAMBEZI = land((22.0, -8.0), (25.0, -7.5), (28.5, -7.5), (30.5, -8.2), (32.8, -8.8), (34.5, -10.0), (37.5, -11.0), (41.5, -11.0), (41.5, -17.5),
                        (36.5, -17.5), (34.5, -16.8), (32.5, -15.9), (30.2, -15.7), (28.5, -16.7), (27.2, -17.8), (25.6, -18.0), (23.2, -17.7), (22.3, -14.0), (21.6, -11.0))
ZIMBABWE = land((25.6, -18.0), (27.2, -17.8), (28.5, -16.7), (30.2, -15.7), (32.5, -15.9), (34.5, -16.8), (36.5, -17.5), (41.5, -17.5), (36.5, -22.2), (29.5, -22.2),
                (25.8, -22.2), (25.2, -20.0))
LIMPOPO = land((29.5, -22.2), (36.5, -22.2), (36.5, -27.3), (31.0, -27.3), (30.2, -26.3), (29.9, -25.2), (29.5, -24.0))
BUSHVELD = land((25.8, -22.2), (29.5, -22.2), (29.5, -24.0), (29.9, -25.2), (30.2, -26.3), (28.6, -26.1), (27.0, -26.0), (25.7, -25.6), (25.4, -24.0))
NATAL = land((31.0, -27.3), (33.2, -27.3), (33.2, -29.0), (31.0, -31.1), (30.1, -31.1), (29.6, -30.2), (29.3, -29.4), (29.6, -28.4), (30.3, -27.8))
TRANSKEI = land((29.6, -30.2), (30.1, -31.1), (31.0, -31.1), (31.0, -32.2), (28.4, -33.0), (28.2, -32.2), (28.4, -31.5))     # as far as the Kei
CENTRAL_AFRICA = land((5.0, 4.0), (5.0, 9.0), (31.0, 9.0), (31.0, 1.5), (28.9, 0.5), (28.9, -0.8), (29.2, -5.0), (28.5, -7.5), (25.0, -7.5), (22.0, -8.0),
                      (21.6, -11.0), (19.0, -11.6), (16.0, -10.6), (13.5, -11.3), (7.0, -11.0))
EAST_AFRICA = land((31.0, 5.0), (31.0, 1.5), (28.9, 0.5), (28.9, -0.8), (29.2, -5.0), (28.5, -7.5), (30.5, -8.2), (32.8, -8.8), (34.5, -10.0), (37.5, -11.0),
                   (41.6, -11.0), (41.6, 5.0))
OLD = ('Khoisan', 'Bantu')
SNAPS = [-10000, -8000, -5000, -4000, -3000, -2000, -1500, -1000, -700, -500, -400, -323, -300, -200, -100, -1, 100, 200, 300, 400, 500, 600, 700,
         800, 900, 1000, 1100, 1200, 1279, 1300, 1400, 1492, 1500]


def since(year, last=1500):
    return tuple(y for y in SNAPS if year <= y <= last)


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
    ((1650, 1700, 1715, 1720, 1740, 1765, 1783, 1785, 1800, 1810, 1815, 1820, 1840, 1849, 1857), 'Yemen', 'Yemeni_Zaidi_State', (1492, 'Yemen'), (None,)),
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

    # The second round: places that Postliminy pinned with a page each (tools/check/anchors.json), and what traveler 18 found
    # reading eight towns. Much of it is wrong for so long that returns.py cannot see it.
    ((1914,), 'Russian Empire', 'Russian_Empire', ALL, ('Azerbaijan', 'Armenia', 'Georgia', 'Finland')),
    ((1815, 1820), 'Russian Empire', 'Treaty_of_Gulistan', Less([(1920, 'Georgia', 'Azerbaijan'), box(43.0, 38.6, 45.9, 40.9)]), ('Persia',)),
    ((1840, 1849, 1857, 1871, 1878, 1880, 1890, 1900, 1910), 'Russian Empire', 'Treaty_of_Turkmenchay', (2010, 'Georgia', 'Azerbaijan', 'Armenia'), ('Persia',)),
    ((1890, 1900, 1910), 'Russian Empire', 'Transcaspian_Oblast', (2010, 'Turkmenistan'), (KHANATES, 'Bokhara Khanate')),
    ((1815, 1820, 1840, 1849, 1857), 'Manchu Empire', 'Treaty_of_Nerchinsk', Shared([(1810, 'Qing Empire'), AMUR]), ('Russian Empire',)),
    ((1765, 1783, 1785, 1800, 1810), 'Qing Empire', 'Xinjiang_under_Qing_rule', Shared([(1815, 'Manchu Empire'), box(73.0, 35.0, 82.0, 42.6)]), (KHANATES,)),
    ((1815, 1820, 1840, 1849, 1857, 1871, 1878, 1880, 1890, 1900, 1910, 1914), 'Russian Empire', 'Bessarabia_Governorate', (2010, 'Moldova'),
     ('Ottoman Empire', 'Romania')),
    ((1740,), 'Tsardom of Muscovy', 'Treaty_of_Nystad', BALTIC, ('Sweden',)),
    ((1765, 1783, 1785), 'Russian Empire', 'Livonia_Governorate', Shared([(1715, 'Sweden'), BALTIC]), ('Poland',)),
    ((1765,), 'Poland', 'Polish–Lithuanian_Commonwealth', (1740, 'Polish–Lithuanian Commonwealth'), ('Austrian Empire', 'Prussia', 'Russian Empire')),
    ((1871, 1878, 1880, 1890, 1900, 1910), 'Germany', 'Alsace–Lorraine', Shared([(1914, 'German Empire'), box(6.7, 47.3, 8.4, 49.2)]), ('France',)),
    ((1871, 1878, 1880, 1890, 1900, 1910), 'Germany', 'Alsace–Lorraine', MOSELLE, ('France',)),
    ((1914,), 'German Empire', 'Alsace–Lorraine', MOSELLE, ('France',)),
    ((1815, 1820), 'Netherlands', 'United_Kingdom_of_the_Netherlands', (1871, 'Belgium'), ('Austrian Empire',)),
    ((1840, 1849, 1857), 'Belgium', 'Belgium', (1871, 'Belgium'), ('Austrian Empire',)),
    ((1815, 1820, 1840, 1849, 1857), 'Netherlands', 'Netherlands', ALL, ('       ',)),
    ((1840, 1849, 1857), 'Greece', 'Kingdom_of_Greece', Shared([(1890, 'Greece'), box(20.4, 34.0, 28.0, ARTA_TO_VOLOS)]), ('Ottoman Empire',)),
    ((1871, 1878, 1880), 'Ottoman Empire', 'Ottoman_Greece', box(20.17, ARTA_TO_VOLOS, 24.0, 41.0), ('Greece',)),
    ((1890, 1900, 1910), 'Ottoman Empire', 'Janina_Vilayet', EPIRUS, ('Greece',)),
    ((1914,), 'Ottoman Empire', 'Treaty_of_Constantinople_(1913)', (1945, 'Turkey'), ('Bulgaria',)),
    ((1930,), 'Republic of Turkey', 'Treaty_of_Lausanne', (1945, 'Turkey'), ('Armenia', 'Syria (France)', 'Greece', 'Georgia', 'Azerbaijan')),
    ((1938,), 'Turkey', 'Treaty_of_Lausanne', (1945, 'Turkey'), ('Armenia', 'Syria (France)', 'Greece', 'Georgia', 'Azerbaijan')),
    ((1930,), 'USSR', 'Transcaucasian_Socialist_Federative_Soviet_Republic', ALL, ('Armenia', 'Azerbaijan', 'Georgia')),
    ((1938,), 'USSR', 'Armenian_Soviet_Socialist_Republic', ALL, ('Armenia',)),
    ((1930, 1938), 'Jordan', 'Emirate_of_Transjordan', (1945, 'Jordan'), ('Mesopotamia (GB)',)),
    ((1938,), 'Mandatory Palestine (GB)', 'Mandatory_Palestine', ALL, ('Israel',)),
    ((1920, 1930, 1938), 'Yemen', 'Kingdom_of_Yemen', (1945, 'Yemen'), ('Hejaz', 'Saudi Arabia', 'Hejaz/Saudi Arabia')),
    ((1871, 1878, 1880, 1890, 1900, 1910, 1914), 'Portuguese Timor', 'Portuguese_Timor', (2026, 'East Timor'), ('Netherlands Indies',)),
    ((1920, 1930, 1938, 1945, 1947, 1960), 'Portuguese Timor', 'Portuguese_Timor', (2026, 'East Timor'), ('Dutch East Indies', 'Indonesia')),
    ((2010,), 'East Timor', 'East_Timor', (2026, 'East Timor'), ('Indonesia',)),
    ((1650, 1700, 1715, 1720, 1740, 1765, 1783, 1785, 1800, 1810, 1815, 1820, 1840, 1849, 1857), 'Aceh', 'Aceh_Sultanate', ACEH, ('Dutch East Indies',)),
    ((1871,), 'Aceh', 'Aceh_Sultanate', ACEH, ('Netherlands Indies',)),
    ((1849, 1857, 1871, 1878, 1880, 1890, 1900, 1910), 'New Zealand', 'Colony_of_New_Zealand', ALL, ('Maori', 'Māori', 'M?ori')),
    ((1900, 1910), 'United States of America', 'Territory_of_Hawaii', ALL, ('Kingdom of Hawaii',)),
    ((1871, 1878, 1880, 1890, 1900, 1910), 'Tasmania (UK)', 'Colony_of_Tasmania', Shared([(1914, 'Australia'), box(144.0, -44.0, 149.0, -39.5)]), (None,)),
    ((1910,), 'Australia', 'Federation_of_Australia', ALL,
     ('New South Wales (UK)', 'Queensland (UK)', 'South Australia (UK)', 'Victoria (UK)', 'Western Australia (UK)', 'Tasmania (UK)')),
    ((1783, 1785, 1800, 1810, 1815, 1820), 'Florida (Spain)', 'Spanish_Florida', FLORIDA, ('United States of America', 'United States')),
    ((1815, 1820, 1840, 1849, 1857), "Rupert's Land", 'Rupert%27s_Land', (1810, "Rupert's Land"), ('Canada',)),
    ((1600,), 'Viceroyalty of Peru', 'Viceroyalty_of_Peru', ALL, ('Inca Empire',)),
    ((1600, 1650, 1700, 1715, 1720, 1740), 'Viceroyalty of Peru', 'Governorate_of_the_Río_de_la_Plata', PARANA, ('Pampas cultures',)),
    ((1600, 1650, 1700, 1715), 'Viceroyalty of Peru', 'New_Kingdom_of_Granada', GRANADA, (None, 'Amazon hunter-gatherers')),
    ((1720, 1740), 'Viceroyalty of New Granada', 'Viceroyalty_of_New_Granada', GRANADA, (None, 'Amazon hunter-gatherers', 'Viceroyalty of Peru')),
    ((1765,), 'Viceroyalty of Peru', 'Viceroyalty_of_Peru', ALL, ('Paraguay',)),
    ((1783, 1785, 1800), 'Viceroyalty of the Río de la Plata', 'Upper_Peru', (1840, 'Bolivia'), ('Viceroyalty of Peru',)),
    ((1783, 1785, 1800), 'Viceroyalty of the Río de la Plata', 'Intendency_of_Paraguay', ALL, ('Paraguay',)),
    ((1910,), 'Brazil', 'Treaty_of_Petrópolis', (1914, 'Brazil'), ('Bolivia', 'Peru')),
    ((1765, 1783, 1785, 1800), 'French Guiana', 'French_Guiana', (1871, 'French Guiana'), ('Viceroyalty of Brazil',)),
    ((1820, 1840, 1849, 1857), 'French Guiana', 'French_Guiana', (1871, 'French Guiana'), ('Kingdom of Brazil', 'Empire of Brazil', 'Viceroyalty of Brazil')),
    ((1765, 1783, 1785, 1800, 1810, 1815, 1820, 1840, 1849, 1857), 'Benin', 'Kingdom_of_Benin', ALL, ('Sotho',)),
    ((1715, 1720, 1740), 'Benin', 'Kingdom_of_Benin', (1650, 'Benin'), ('Oyo',)),
    ((1871, 1878, 1880, 1890), 'Benin', 'Kingdom_of_Benin', (1857, 'Benin'), (None,)),
    # 26 December 2026.
    ((1765, 1783, 1785, 1800, 1810, 1815), 'Maratha Confederacy', 'Maratha_Confederacy', ALL, ('Goa',)),    # it sat 80 km too far south
    ((1820, 1840, 1849, 1857), COMPANY, 'Company_rule_in_India', ALL, ('Goa',)),
    ((1600, 1650, 1700, 1715, 1720, 1740, 1765), 'Portuguese Goa', 'Portuguese_India', OLD_GOA,
     ('Vijayanagara', 'Mughal Empire', 'Maratha', 'Maratha Confederacy')),
    ((1783, 1785, 1800, 1810, 1815, 1820, 1840, 1849, 1857, 1871, 1878, 1880, 1890, 1900, 1910, 1914, 1920, 1930, 1938, 1945, 1947, 1960),
     'Portuguese Goa', 'Portuguese_India', NEW_GOA, ('Maratha Confederacy', COMPANY, RAJ, 'India')),
    ((1815,), 'Java (UK)', 'British_interregnum_in_Java', JAVA, ('Dutch East Indies',)),
    ((1279, 1300), 'Galicia-Volhynia', 'Kingdom_of_Galicia–Volhynia', HALYCH, ('Ryazan',)),
    ((1279, 1300), 'Rus principalities', 'Appanage_Russia', ALL, ('Ryazan',)),
    ((1715, 1720, 1740), 'Odawa, Potawatomi and Wyandot', 'Odawa', MICHIGAN, ('Erie',)),       # around the French fort
    ((1700,), None, None, MICHIGAN, ('Erie',)),
    ((1700, 1715, 1720, 1740), 'Ohio Country', 'Ohio_Country', OHIO, ('Erie',)),
    ((1700, 1715, 1720, 1740), None, None, ALL, ('Erie',)),       # Virginia and Pennsylvania east of it
    ((1530, 1600), 'Portuguese Malacca', 'Portuguese_Malacca', MALACCA, ('Malacca',)),
    ((1890,), 'Ethiopia', 'Harar', (1900, 'Ethiopia'), ('Harer (Egypt)',)),
    ((1890,), 'British Somaliland', 'British_Somaliland', (1900, 'British Somaliland'), ('Harer (Egypt)',)),
    ((1871, 1890), 'Somalia', 'Majeerteen_Sultanate', (1857, 'Somalia'), ('Harer (Egypt)',)),
    ((1871, 1890), None, None, ALL, ('Harer (Egypt)',)),
    ((1650, 1700, 1715, 1720, 1740, 1765, 1783, 1785, 1800, 1810, 1815, 1820, 1840, 1849, 1857, 1871), 'Emirate of Harar', 'Emirate_of_Harar', HARAR, (BARE, None)),
    ((1810,), 'Cape Colony', 'Cape_Colony', ALL, ('Dutch settlements',)),
    ((1815, 1820, 1840, 1849, 1857), 'Cape Colony', 'Cape_Colony', CAPE, ('Dutch East Indies',)),
    ((1849,), 'Cape Colony', 'Cape_Colony', Shared([(1871, 'Cape Colony'), CAPE_1849]), (BARE, None)),
    ((1857,), 'Cape Colony', 'Cape_Colony', Shared([(1871, 'Cape Colony'), CAPE]), (BARE, None)),
    ((1650, 1700), 'Viceroyalty of New Spain', 'New_Mexico', Shared([(1715, 'Viceroyalty of New Spain'), box(-109.0, 31.4, -103.0, 37.2)]), (None,)),
    ((1765, 1783, 1785, 1800, 1810), None, None, box(13.0, 6.0, 22.0, 9.6), ('Bagirmi',)),        # Sara country, which Bagirmi raided and did not hold
    # 27 December 2026. Four of 48 places picked at random stood under a wrong Khoisan: two in the Congo forest, two among farmers further south.
    *[(since(first), 'Bantu peoples', 'Bantu_expansion', where, OLD) for first, where in (
        (-700, GABON), (-500, WEST_OF_VICTORIA), (-400, INNER_CONGO), (-300, KASAI), (-200, EAST_CONGO), (100, SWAHILI_SOUTH), (200, NORTH_ANGOLA),
        (300, SWAHILI_NORTH), (300, LIMPOPO), (400, NORTH_OF_VICTORIA), (400, NORTH_OF_ZAMBEZI), (400, BUSHVELD), (500, UNYAMWEZI), (500, ZIMBABWE),
        (500, NATAL), (800, TRANSKEI))],
    (since(-1000, 700), 'Pastoral Neolithic herders', 'Savanna_Pastoral_Neolithic', RIFT, OLD),
    (since(-10000, 700), 'Central African hunter-gatherers', 'African_Pygmies', CENTRAL_AFRICA, OLD),
    (since(-10000, 700), 'Eastern African hunter-gatherers', 'Later_Stone_Age', EAST_AFRICA, OLD),
    (since(-10000, 700), 'South-central African hunter-gatherers', 'Later_Stone_Age', NORTH_OF_ZAMBEZI, OLD),
    (since(-8000, -2000), None, None, ALL, ('Bantu',)),          # West Africa and the Sahara: nobody spoke Bantu there
    (since(-1500, 700), None, None, box(33.0, -1.9, 52.0, 10.0), ('Khoisan',)),       # the Horn
    (since(-1500, 600), None, None, box(42.5, -26.5, 51.5, -11.5), ('Khoisan',)),     # Madagascar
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
    if BARE in over:
        free = shape
        for f in features:
            near = [p for p in polys(f.get('geometry')) if meets(p, free)] if free else []
            if near:
                free = minus(free, near)
        free = [p for p in free if size([p]) > 0.001]
        if free:
            gained.append(free)
    if not gained:
        return features
    if log is not None:
        log.append((year, new or 'no name', round(sum(size(g) for g in gained), 1)))
    if new is None:         # left apart: the nameless land around it can be half a continent, too rough to join
        return out + [{**feature('', year, '', [p for g in gained for p in g]), 'properties': {'NAME': None}}]
    # Join it to what already has that name, so that no border runs through one country.
    whole = gained[0]
    for g in gained[1:]:
        whole = glue(whole, g)
    first = None
    for i, f in enumerate(out):
        if name(f) == new and any(meets(p, whole) and (touches(p, whole) or both([p], whole, 0)) for p in polys(f['geometry'])):
            ps = polys(f['geometry'])
            near = [p for p in ps if meets(p, whole)]
            whole = [p for p in ps if p not in near] + glue(near, whole)
            first, out[i] = first or f, None
    out = [f for f in out if f]
    return out + [{**first, 'geometry': {'type': 'MultiPolygon', 'coordinates': whole}} if first else feature(new, year, article, whole)]


def glue(a, b):
    """a and b together. Where two hand-drawn lines nearly run along each other, join can drop a ring. Then b is moved by a
    few metres and joined again, and if that fails too the two stay apart, with a line between them."""
    for push in (0, 0.0007, -0.0007, 0.0019):
        c = [[[[x + push, y + push] for x, y in ring] for ring in poly] for poly in b] if push else b
        one = join(a, c)
        if abs(size(one) - (size(a) + size(c) - size(both(a, c, 0)))) < 0.02:
            return one
    return a + b


def meets(p, shape):
    """Do the frames of a polygon and a shape overlap?"""
    def frame(r):
        return [f(q[i] for q in r) for f in (min, max) for i in (0, 1)]
    a = frame(p[0])
    return any(a[0] <= b[2] and b[0] <= a[2] and a[1] <= b[3] and b[1] <= a[3] for b in (frame(q[0]) for q in shape))


def touches(p, shape):
    ends = {(round(x[0], 3), round(x[1], 3)) for x in p[0]}
    return sum((round(x[0], 3), round(x[1], 3)) in ends for q in shape for x in q[0]) > 1


def land_in(features):
    return sum(size(polys(f.get('geometry'))) for f in features)


def mend(maps, get, log=None):
    """maps: {year: features}. get(year) gives the features that shapes are taken from."""
    for years, new, article, what, over in STEPS:
        for y in years:
            if y in maps:
                was = land_in(maps[y])
                maps[y] = step(y, maps[y], new, article, ALL if what is ALL else shape_of(what, get), over, log)
                gone = was - land_in(maps[y])
                assert gone < 0.02 + was / 2e5, f'{y}, {new}: {gone:.2f} square degrees of land got lost on the way'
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


CITIES.update({
    'Baku': (49.6, 40.4, {1810: KHANATES, 1815: 'Russian Empire', 1910: 'Russian Empire', 1914: 'Russian Empire', 1930: 'USSR'}),
    'Yerevan': (44.5, 40.2, {1820: 'Persia', 1840: 'Russian Empire', 1914: 'Russian Empire', 1930: 'USSR', 1938: 'USSR'}),
    'Ashgabat': (58.4, 38.2, {1890: 'Russian Empire', 1910: 'Russian Empire'}),
    'Blagoveshchensk': (127.5, 50.9, {1815: 'Manchu Empire', 1857: 'Manchu Empire', 1871: 'Russian Empire'}),
    'Kashgar': (75.99, 39.47, {1740: KHANATES, 1765: 'Qing Empire', 1810: 'Qing Empire'}),
    'Chisinau': (28.8, 47.0, {1810: 'Ottoman Empire', 1815: 'Russian Empire', 1914: 'Russian Empire', 1920: 'Romania'}),
    'Riga (from 1721)': (24.5, 56.8, {1740: MUSCOVY, 1765: 'Russian Empire', 1785: 'Russian Empire'}),
    'Lviv': (24.0, 49.8, {1765: 'Poland', 1783: 'Austrian Empire'}),
    'Colmar': (7.36, 48.08, {1857: 'France', 1871: 'Germany', 1910: 'Germany', 1914: 'German Empire', 1920: 'France'}),
    'Metz': (6.2, 49.1, {1857: 'France', 1871: 'Germany', 1914: 'German Empire', 1920: 'France'}),
    'Nancy': (6.1, 48.65, {1871: 'France', 1914: 'France'}),
    'Brussels': (4.4, 50.8, {1815: 'Netherlands', 1820: 'Netherlands', 1840: 'Belgium', 1857: 'Belgium'}),
    'Utrecht': (5.2, 52.1, {1815: 'Netherlands', 1857: 'Netherlands'}),
    'Athens': (23.6, 38.1, {1820: 'Ottoman Empire', 1840: 'Greece', 1857: 'Greece', 1871: 'Greece'}),
    'Larissa': (22.4, 39.6, {1840: 'Ottoman Empire', 1880: 'Ottoman Empire', 1890: 'Greece'}),
    'Ioannina': (20.85, 39.66, {1871: 'Ottoman Empire', 1910: 'Ottoman Empire', 1914: 'Greece'}),
    'Corlu': (27.8, 41.2, {1910: 'Ottoman Empire', 1914: 'Ottoman Empire'}),
    'Diyarbakir': (40.2, 37.9, {1930: 'Republic of Turkey', 1938: 'Turkey'}),
    'Amman': (36.3, 31.9, {1930: 'Jordan', 1938: 'Jordan'}),
    'Jerusalem': (35.1, 31.8, {1938: 'Mandatory Palestine (GB)'}),
    'Dili': (125.6, -8.75, {1871: 'Portuguese Timor', 1960: 'Portuguese Timor', 2010: 'East Timor'}),
    'Banda Aceh': (95.6, 5.3, {1650: 'Aceh', 1871: 'Aceh', 1878: 'Netherlands Indies'}),
    'Hamilton': (175.3, -37.8, {1840: 'Maori', 1849: 'New Zealand', 1910: 'New Zealand'}),
    'Hobart': (146.6, -42.2, {1871: 'Tasmania (UK)', 1910: 'Australia'}), 'Sydney': (150.6, -33.8, {1900: 'New South Wales (UK)', 1910: 'Australia'}),
    'Tallahassee': (-84.2, 30.4, {1785: 'Florida (Spain)', 1820: 'Florida (Spain)', 1840: 'United States'}),
    'Winnipeg': (-97.2, 49.9, {1815: "Rupert's Land", 1857: "Rupert's Land"}),
    'Lima (1600)': (-76.5, -12.05, {1530: 'Inca Empire', 1600: 'Viceroyalty of Peru'}),
    'Buenos Aires (from 1650)': (-59.0, -34.8, {1650: 'Viceroyalty of Peru', 1740: 'Viceroyalty of Peru'}),
    'Bogota': (-74.0, 4.8, {1650: 'Viceroyalty of Peru', 1720: 'Viceroyalty of New Granada', 1740: 'Viceroyalty of New Granada'}),
    'Sucre': (-65.3, -19.0, {1765: 'Viceroyalty of Peru', 1783: 'Viceroyalty of the Río de la Plata'}),
    'Asuncion': (-57.4, -25.4, {1765: 'Viceroyalty of Peru', 1783: 'Viceroyalty of the Río de la Plata', 1810: 'Paraguay'}),
    'Rio Branco': (-67.8, -10.0, {1900: 'Bolivia', 1910: 'Brazil'}), 'Cayenne': (-52.6, 4.5, {1765: 'French Guiana', 1810: 'Viceroyalty of Brazil', 1820: 'French Guiana'}),
    'Margao': (74.0, 15.27, {1530: 'Vijayanagara', 1600: 'Portuguese Goa', 1765: 'Portuguese Goa', 1857: 'Portuguese Goa', 1960: 'Portuguese Goa', 1994: 'India'}),
    'Valpoi': (74.14, 15.53, {1765: 'Maratha Confederacy', 1785: 'Portuguese Goa', 1910: 'Portuguese Goa'}),
    'Karwar': (74.3, 14.7, {1800: 'Maratha Confederacy', 1857: COMPANY, 1910: RAJ}),
    'Bandung': (107.6, -6.9, {1810: 'Dutch East Indies', 1815: 'Java (UK)', 1820: 'Dutch East Indies'}),
    'Lviv (before Poland)': (24.03, 49.84, {1279: 'Galicia-Volhynia', 1300: 'Galicia-Volhynia'}),
    'Volodymyr': (24.32, 50.85, {1279: 'Galicia-Volhynia', 1300: 'Galicia-Volhynia'}),
    'Kyiv': (30.5, 50.4, {1279: 'Rus principalities', 1300: 'Rus principalities'}),
    'Detroit': (-83.3, 42.4, {1715: 'Odawa, Potawatomi and Wyandot', 1740: 'Odawa, Potawatomi and Wyandot', 1650: 'Erie'}),
    'Akron': (-81.5, 41.2, {1650: 'Erie', 1700: 'Ohio Country', 1740: 'Ohio Country'}),
    'Malacca': (102.25, 2.25, {1530: 'Portuguese Malacca', 1600: 'Portuguese Malacca'}),
    'Harar': (42.13, 9.31, {1650: 'Emirate of Harar', 1871: 'Emirate of Harar', 1878: 'Harer (Egypt)', 1890: 'Ethiopia'}),
    'Berbera': (45.0, 10.3, {1880: 'Harer (Egypt)', 1890: 'British Somaliland', 1900: 'British Somaliland'}),
    'Karoo': (22.0, -32.0, {1810: 'Cape Colony', 1815: 'Cape Colony', 1857: 'Cape Colony', 1871: 'Cape Colony'}),
    'Graaff-Reinet': (24.5, -32.2, {1849: 'Cape Colony', 1857: 'Cape Colony'}),
    'Queenstown': (26.9, -31.9, {1857: 'Cape Colony'}),
    'Kisangani': (25.2, 0.5, {-2000: 'Central African hunter-gatherers', -300: 'Central African hunter-gatherers', -200: 'Bantu peoples', 1500: 'Bantu peoples'}),
    'Lusaka': (28.3, -15.4, {-10000: 'South-central African hunter-gatherers', 300: 'South-central African hunter-gatherers', 400: 'Bantu peoples'}),
    'Kigali': (30.0, -2.0, {-700: 'Eastern African hunter-gatherers', -500: 'Bantu peoples'}),
    'Nakuru': (36.1, -0.3, {-1500: 'Eastern African hunter-gatherers', -1000: 'Pastoral Neolithic herders', 700: 'Pastoral Neolithic herders', 800: 'Bantu peoples'}),
    'Manzini': (31.3, -26.4, {200: 'Khoisan', 300: 'Bantu peoples', 1500: 'Bantu peoples'}),
    'Cape Town': (19.0, -33.7, {-10000: 'Khoisan', 1500: 'Khoisan'}), 'Windhoek': (17.0, -22.5, {-10000: 'Khoisan', 1500: 'Khoisan'}),
    'Benin City': (5.6, 6.3, {1715: 'Benin', 1880: 'Benin', 1765: 'Benin', 1857: 'Benin'}),
})


def problems(year, features):
    return [(year, c, at(features, x, y), want[year]) for c, (x, y, want) in CITIES.items()
            if year in want and at(features, x, y) != [want[year]]]


def main():
    def load(p):
        with open(p, encoding='utf-8') as fh:
            return json.load(fh)
    tag = lambda y: f'bc{-y}' if y < 0 else y
    path = lambda y: os.path.join(DATA, f'world_{tag(y)}.geojson')
    close = lambda y: os.path.join(DATA, 'detail', f'world_{tag(y)}.orig.geojson')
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
