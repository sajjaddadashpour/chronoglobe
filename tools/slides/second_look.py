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

# States that had already fallen, or not yet begun, found by reading 26 great cities on every map to 1500 (27 December 2026;
# sources in data/changelog.json, 2026-12-27-dynasties-*). The lines below are drawn by hand from the towns, rivers and passes
# those sources name. They are 50 to 200 km rough, and rougher where one state only held the tribute of another.
WORLD = box(-180, -85, 180, 85)
EAST_OF_EUPHRATES = land((38.0, 41.0), (38.2, 37.2), (39.0, 36.0), (40.2, 35.3), (40.7, 34.6), (40.7, 28.0), (64.0, 24.0), (64.0, 41.0))
JUDEA = land((34.2, 31.0), (34.75, 31.75), (34.85, 32.6), (35.25, 32.75), (35.25, 33.1), (35.75, 33.1), (35.75, 31.0))    # Hasmonean: with Samaria and Galilee, without Acre
INDUS_KABUL = land((67.0, 33.6), (68.5, 35.6), (71.5, 36.0), (73.5, 35.0), (76.0, 33.0), (76.5, 31.0), (74.5, 29.8), (71.0, 29.0), (69.5, 31.0))    # Kabul, Gandhara, Punjab
BACTRIA = land((62.8, 36.0), (64.0, 34.6), (68.5, 35.6), (71.5, 36.0), (74.0, 37.5), (74.0, 41.5), (62.8, 41.5))
WEST_OF_KABUL = land((58.0, 24.0), (67.6, 24.0), (67.0, 28.0), (67.0, 33.2), (66.0, 35.5), (58.0, 35.5))
TABARISTAN = land((50.6, 36.35), (52.0, 36.0), (53.4, 36.2), (54.1, 36.6), (54.1, 37.2), (50.6, 37.2))
SYRIA_TO_HOMS = land((23.0, 20.0), (23.0, 34.0), (34.0, 34.0), (35.5, 35.0), (37.6, 35.0), (39.0, 33.0), (36.5, 30.5), (35.0, 28.0), (37.5, 22.0), (37.5, 20.0))
# 1100
SELJUK_KHURASAN = land((54.0, 40.5), (54.0, 27.5), (62.8, 27.5), (62.8, 32.6), (65.5, 34.7), (68.0, 35.6), (72.5, 36.6), (72.5, 40.5))      # Bust and Kabul stay Ghaznavid
CRUSADER_1100 = land((34.65, 31.85), (34.7, 32.15), (34.95, 32.85), (35.2, 32.8), (35.3, 33.05), (35.7, 33.05), (35.6, 31.4), (34.95, 31.35))    # Jaffa, Jerusalem, Haifa, Galilee
FATIMID_COAST = land((34.0, 31.0), (34.0, 34.0), (35.75, 34.0), (35.45, 33.3), (35.3, 33.05), (35.2, 32.8), (34.95, 32.85), (34.7, 32.15), (34.65, 31.85), (34.95, 31.35), (34.9, 30.9))
ANTIOCH = land((35.6, 35.3), (35.6, 36.6), (36.3, 36.9), (36.8, 36.4), (36.6, 35.6), (36.2, 35.3))
EDESSA = land((37.1, 36.8), (36.9, 37.5), (37.9, 38.0), (38.9, 37.8), (39.4, 37.4), (39.1, 36.95), (38.2, 36.75))
MUSLIM_SYRIA = land((34.0, 32.9), (35.4, 31.0), (37.5, 30.0), (42.5, 33.0), (42.5, 37.6), (35.6, 37.0), (35.6, 34.9), (34.0, 34.0))
RUM = land((29.4, 37.0), (29.4, 39.0), (30.3, 40.0), (32.0, 40.6), (34.6, 40.6), (34.6, 38.9), (34.4, 37.6), (32.5, 36.95), (30.8, 37.1))    # Konya and Ankara
DANISHMEND = land((34.6, 40.6), (35.5, 41.0), (37.2, 40.9), (38.6, 40.2), (38.6, 39.2), (36.6, 38.3), (34.5, 38.2), (34.6, 38.9))             # Sivas, Tokat, Kayseri
EAST_OF_RUM = land((38.6, 37.9), (38.6, 40.45), (43.6, 40.45), (43.6, 37.9))      # Erzincan and Erzurum: small emirs, no page opened for them
# 1200
RUM_1200 = land((29.2, 36.9), (29.4, 39.2), (30.3, 40.2), (32.0, 40.9), (35.0, 41.3), (36.6, 41.4), (37.6, 40.8), (39.0, 40.4), (39.4, 39.4), (38.6, 38.4), (38.4, 37.75), (37.0, 37.3), (36.6, 37.3),
                (36.0, 38.0), (34.6, 37.55), (33.4, 37.0), (31.8, 36.9), (30.8, 37.1))
CILICIA = land((33.4, 37.0), (34.6, 37.55), (36.0, 38.0), (36.6, 37.3), (36.2, 36.7), (36.0, 36.0), (33.4, 36.0))
MOSUL = land((41.0, 35.6), (41.0, 37.5), (44.6, 37.5), (44.6, 35.4), (43.3, 35.2))
SOUTH_IRAQ = land((41.0, 35.6), (43.3, 35.2), (44.6, 35.4), (45.4, 34.6), (46.2, 33.4), (48.4, 32.9), (49.6, 31.9), (50.0, 30.4), (48.6, 29.6), (46.5, 29.2), (40.0, 31.5), (40.0, 34.6))    # with Khuzestan
JAZIRA = land((36.5, 35.0), (40.0, 34.0), (41.0, 35.6), (41.0, 38.2), (38.6, 38.2), (37.0, 37.6))
FARS = land((50.0, 30.4), (50.9, 31.2), (53.0, 31.0), (54.3, 30.0), (55.2, 28.4), (55.2, 26.3), (52.0, 26.8), (49.8, 29.4))
KERMAN = land((55.2, 25.0), (55.2, 26.3), (55.2, 28.4), (54.3, 30.0), (55.4, 31.4), (57.5, 31.6), (60.0, 29.0), (61.5, 25.0))
AZERBAIJAN = land((44.6, 40.1), (44.6, 36.8), (46.4, 36.2), (48.6, 36.9), (48.9, 38.6), (48.4, 39.8), (47.0, 41.0), (45.4, 41.0))
ANI = land((41.0, 40.15), (44.6, 40.15), (45.4, 41.0), (45.9, 41.7), (41.0, 41.7))
CASPIAN_SHORE = land((48.9, 38.6), (48.6, 36.9), (50.6, 36.3), (52.0, 35.9), (53.6, 36.2), (54.2, 36.8), (54.2, 38.0), (50.0, 38.6))
JIBAL = land((44.6, 35.4), (45.4, 34.6), (46.2, 33.4), (48.4, 32.9), (49.6, 31.9), (50.0, 30.4), (50.9, 31.2), (53.0, 31.0), (54.3, 30.0), (55.4, 31.4), (55.4, 36.6), (53.6, 36.2),
             (52.0, 35.9), (50.6, 36.3), (48.6, 36.9), (46.4, 36.2), (44.6, 36.8))
CRUSADER_1200 = land((34.7, 32.5), (34.7, 34.0), (35.6, 34.0), (35.5, 33.4), (35.3, 32.9), (35.1, 32.5))
TRIPOLI_ANTIOCH = land((35.2, 34.0), (35.2, 35.4), (36.1, 35.4), (36.1, 34.95), (36.1, 34.5), (35.9, 34.0))
UPPER_INDUS = land((70.4, 28.4), (70.4, 34.9), (72.4, 34.5), (74.2, 33.2), (75.5, 32.5), (77.0, 30.5), (76.4, 28.0), (73.0, 28.2))
KHWARAZM = land((53.0, 40.0), (57.0, 39.6), (62.0, 40.6), (62.6, 42.4), (60.5, 44.2), (57.5, 44.2), (53.0, 42.6))
CYRENAICA = 19.0                                # the Gulf of Sidra: Ayyubid Barqa to the east of it
JURCHEN = land((104.5, 40.5), (104.5, 34.0), (106.5, 33.9), (110.5, 33.4), (112.2, 32.6), (114.8, 32.6), (117.4, 32.95), (118.6, 33.4), (120.5, 34.2), (124.0, 34.0), (124.0, 41.5))    # north of the Huai
LATER_QIN = land((104.5, 36.8), (104.5, 33.9), (109.5, 33.4), (113.2, 33.8), (113.4, 35.0), (110.6, 35.6), (110.4, 37.5), (107.0, 38.0))
SHUNGA = land((76.6, 23.0), (76.6, 25.4), (78.8, 27.0), (79.5, 30.0), (88.0, 28.0), (88.0, 24.0), (82.0, 23.0))      # Vidisha to Pataliputra
# Europe
SICILY = box(12.0, 36.0, 15.62, 38.45)
APULIA = box(15.5, 37.8, 18.7, 42.0)
ATTICA = land((22.55, 38.75), (23.4, 38.85), (24.2, 38.2), (24.2, 37.5), (23.4, 37.8), (22.95, 38.05))      # with Boeotia, not Corinth
TOLEDO = land((-6.6, 41.6), (-6.2, 39.9), (-4.8, 39.3), (-3.0, 39.3), (-1.9, 40.2), (-1.9, 41.6))         # the Tagus valley
CITY_OF_CONSTANTINE = box(28.55, 40.9, 29.12, 41.35)
SOUTH_OF_DANUBE = land((16.0, 46.8), (16.0, 48.35), (16.4, 48.24), (17.1, 48.1), (17.7, 47.76), (18.75, 47.82), (19.08, 47.6), (18.9, 46.8))
THRACE_BC = land((22.0, 40.0), (22.0, 43.4), (24.0, 43.75), (25.8, 43.65), (27.0, 43.0), (29.5, 43.0), (29.5, 40.0))
INNER_IBERIA = land((-7.6, 37.55), (-6.3, 37.2), (-5.4, 36.65), (-3.0, 36.95), (-1.5, 37.8), (0.5, 38.8), (0.5, 41.0), (-7.6, 41.0))
INNER_MOROCCO = land((-6.6, 34.9), (-5.3, 34.95), (-2.9, 34.7), (-1.8, 34.3), (-1.8, 29.0), (-11.0, 29.0), (-11.0, 31.2), (-9.6, 31.5), (-8.2, 33.0))      # not the posts on the coast
ITALY_900 = land((6.6, 43.7), (7.0, 45.9), (8.6, 46.4), (10.5, 46.7), (12.4, 46.6), (14.7, 46.2), (14.7, 41.0), (12.9, 41.0), (10.0, 42.5))
ROME_900 = land((11.7, 42.3), (12.3, 43.0), (12.3, 44.0), (12.0, 44.8), (12.5, 45.0), (14.0, 42.9), (13.3, 42.2), (14.0, 41.3), (12.9, 41.0), (11.7, 41.7))
# India
KENT = land((0.2, 50.85), (0.2, 51.6), (1.6, 51.6), (1.6, 50.85))
MALWA_1500 = land((74.4, 21.7), (74.4, 24.6), (78.8, 24.6), (78.8, 21.7))
MALWA_1100 = land((74.5, 21.8), (74.5, 24.4), (78.6, 24.4), (78.6, 21.8))
DELHI = land((75.6, 28.0), (75.6, 29.6), (78.0, 29.6), (78.0, 28.0))
BIHAR = land((83.5, 23.6), (83.5, 27.6), (88.0, 27.6), (88.0, 23.6))
# Drawn on 29 December 2026 for 83 more cities (sources in data/changelog.json, 2026-12-29-*). By hand again, from the towns,
# rivers and passes the sources name: 50 to 200 km rough.
SOUTH_AMERICA = box(-82.0, -38.0, -34.0, 13.0)
MAYNAS = box(-78.0, -6.2, -69.0, 1.0)            # the missions there began in 1638
MAPUCHE_1600 = land((-75.0, -37.0), (-72.6, -37.3), (-71.7, -37.9), (-70.0, -38.6), (-70.0, -56.0), (-76.0, -56.0))    # south of the Biobio
ARAUCANIA = land((-74.2, -37.0), (-72.6, -37.3), (-71.7, -37.9), (-71.0, -38.6), (-71.2, -39.6), (-74.2, -39.6))      # Valdivia was Spanish again from 1645
CHARCAS = land((-69.0, -15.0), (-67.0, -16.2), (-65.6, -17.0), (-64.6, -18.2), (-64.2, -20.0), (-64.2, -22.2), (-69.0, -22.2))    # Cochabamba, Sucre, Potosi, Tarija
NORTH_OF_NATAL = box(-60.0, -5.2, -34.0, 0.0)
SOUTH_MOROCCO = box(-13.0, 27.0, 0.0, 32.6)
TUNISIA = box(8.0, 32.0, 12.5, 37.8)
IRAQ_1530 = land((44.6, 36.3), (43.3, 34.8), (41.0, 34.5), (40.5, 32.5), (44.0, 31.2), (48.0, 31.2), (49.5, 31.5), (50.5, 36.0), (46.0, 36.5))
BASRA = box(43.5, 29.0, 49.5, 31.2)
EAST_OF_KHIVA = land((62.0, 35.0), (62.0, 39.0), (61.6, 41.0), (63.5, 43.0), (63.5, 47.0), (71.5, 47.0), (71.5, 35.0))
KOKAND = land((69.0, 39.6), (68.3, 40.6), (67.5, 42.0), (65.0, 44.0), (65.0, 45.6), (78.0, 45.6), (78.0, 39.0), (73.0, 39.4))
BUKHARA = land((62.0, 35.0), (62.0, 39.0), (61.6, 41.0), (63.5, 43.0), (65.0, 44.0), (67.5, 42.0), (68.3, 40.6), (69.0, 39.6), (73.0, 39.4), (78.0, 39.0), (78.0, 35.0))
KAZAN = land((45.8, 54.3), (46.2, 56.5), (48.5, 57.8), (52.4, 58.0), (53.5, 55.5), (50.5, 53.6))
ASTRAKHAN = land((45.5, 45.0), (45.5, 48.6), (49.5, 48.6), (50.0, 45.0))
DZUNGARIA = land((74.5, 42.4), (74.5, 47.5), (79.0, 49.5), (90.0, 49.5), (94.5, 47.0), (92.0, 43.6), (86.0, 42.6), (80.0, 42.0))
MUGHAL_DELHI = land((75.8, 28.0), (75.8, 29.8), (78.4, 29.8), (78.4, 28.0))
HERAT = land((60.0, 32.6), (60.0, 35.8), (63.4, 36.0), (64.4, 34.8), (63.8, 33.0), (62.0, 32.4))
WEST_OF_103 = box(-125.0, 25.0, -103.0, 42.5)
OCCUPIED_CHINA = land((111.0, 41.5), (111.3, 36.0), (113.2, 35.2), (114.2, 34.6), (115.6, 32.4), (116.0, 30.4), (116.4, 29.6), (117.4, 29.8), (119.4, 30.0), (122.5, 30.0),
                      (123.5, 34.0), (122.8, 38.0), (118.8, 39.4), (119.8, 40.2), (117.5, 41.5))      # the cities and railways; much of the land between them was never held
D_MT = (100, 'Axum')                             # the highland of Yeha and Aksum
TIMUR_1500 = land((63.0, 37.0), (63.0, 42.0), (69.8, 42.0), (70.8, 41.2), (73.4, 41.0), (73.4, 39.4), (70.0, 37.0))      # Samarkand, Bukhara, Tashkent, Ferghana
AVA = land((93.6, 19.2), (93.6, 25.2), (97.4, 25.2), (97.4, 19.2))
HANTHAWADDY = box(93.6, 15.4, 98.4, 19.2)
BURMA_PYU = land((94.2, 18.4), (94.2, 24.2), (96.6, 24.2), (96.6, 18.4))
YUNNAN = box(97.4, 21.0, 112.0, 28.0)
SOUTH_SUMATRA = land((101.0, -1.0), (105.0, -1.0), (107.0, -2.5), (107.0, -5.8), (102.0, -6.2), (100.4, -2.4))
ALL_JAVA = land((104.9, -9.5), (104.9, -6.4), (105.75, -5.7), (110.0, -5.4), (116.0, -6.4), (116.0, -9.5))
COELE_SYRIA = land((33.6, 29.5), (33.6, 33.4), (36.0, 33.4), (37.5, 33.0), (37.5, 29.5))
NORTH_SYRIA = land((35.0, 33.4), (36.0, 33.4), (37.5, 33.0), (37.5, 29.0), (43.0, 29.0), (43.0, 42.0), (38.0, 42.0), (38.0, 38.0), (36.6, 37.2), (35.6, 36.6), (35.3, 35.0))
CILICIA_BC = land((32.4, 35.9), (32.4, 36.7), (34.6, 37.7), (36.6, 37.8), (36.6, 37.2), (35.6, 36.6), (35.6, 35.9))
SOUTH_CAUCASUS = land((40.0, 38.0), (40.0, 42.9), (43.5, 42.9), (45.5, 42.4), (47.6, 41.8), (48.7, 42.4), (51.0, 42.0), (51.0, 38.0))
TBILISI = land((43.6, 41.1), (43.6, 42.2), (45.4, 42.2), (45.8, 41.2))
IBERIA = land((42.7, 41.4), (43.2, 42.5), (45.6, 42.4), (46.3, 41.5), (45.3, 41.2), (44.4, 41.4))
RAWWADIDS = land((44.6, 39.0), (44.3, 38.0), (45.2, 36.5), (48.2, 36.8), (48.6, 38.6), (47.8, 39.3))
MISSISSIPPI = land((-92.6, 39.9), (-88.6, 40.4), (-86.4, 38.3), (-84.0, 36.6), (-82.4, 35.2), (-82.2, 32.4), (-85.4, 31.2), (-90.4, 31.4), (-92.6, 34.0))
HEJAZ = box(36.0, 18.0, 46.5, 24.0)
KABUL_GANDHARA = land((67.0, 33.2), (67.6, 35.4), (71.5, 36.0), (74.0, 34.6), (73.6, 32.6), (69.6, 32.4))
EAST_AFGHANS = land((64.6, 32.6), (62.8, 36.2), (62.8, 40.0), (72.0, 40.0), (72.0, 32.0), (68.0, 31.0))
MAURYAN_WEST = land((64.6, 30.0), (65.2, 33.0), (67.0, 35.3), (71.5, 36.0), (75.4, 34.0), (75.4, 28.0), (66.0, 27.0))
TARIM = box(73.0, 38.2, 90.0, 42.0)
TARIM_900 = box(73.0, 36.2, 106.0, 44.5)         # with Gansu and Dunhuang
GAO = land((-1.6, 15.0), (-1.9, 17.3), (0.9, 17.3), (1.8, 15.0), (0.9, 14.0))
SOUTH_NUBIA = box(29.0, 10.0, 39.5, 18.0)
AXUM_NILE = box(30.0, 10.0, 36.3, 18.3)
# What the traveler Borderstone, an AI, found the same day just across the lines above.
LAN_NA = land((97.4, 17.6), (97.4, 20.6), (100.6, 20.6), (101.0, 18.6), (100.2, 17.8), (98.8, 17.4))      # Chiang Mai, Lamphun, Chiang Rai
SUNDA = land((104.9, -8.6), (104.9, -6.4), (105.75, -5.7), (108.0, -5.7), (108.8, -6.7), (108.8, -8.6))
CUYO = land((-70.4, -30.6), (-70.0, -34.4), (-67.4, -34.0), (-67.0, -30.8))        # Mendoza and San Juan, under Chile until 1776
SANTA_CRUZ = land((-65.0, -17.2), (-62.4, -16.8), (-62.4, -18.8), (-64.6, -18.6))
TUCUMAN = box(-65.8, -27.4, -64.6, -26.2)
HUILLICHE = box(-74.5, -41.4, -71.2, -39.9)      # Osorno lay in ruins from 1604 to 1796
CHILOE = box(-74.8, -43.4, -73.2, -41.75)
MISSISSIPPI_1400 = land((-88.8, 32.0), (-88.8, 34.6), (-84.0, 35.2), (-83.6, 32.6))       # Moundville and Etowah, not Cahokia
SPIRO = land((-95.6, 34.4), (-95.6, 36.2), (-92.5, 36.2), (-92.5, 34.4))
NATCHEZ_BLUFFS = land((-91.8, 31.0), (-91.8, 34.0), (-89.9, 34.0), (-89.9, 31.0))
KANDAHAR = land((62.6, 29.4), (62.6, 33.4), (67.8, 33.4), (67.6, 29.6))
LADAKH = land((76.2, 34.9), (77.4, 32.6), (79.6, 32.6), (79.6, 35.6), (77.6, 35.6))
JETISU = land((74.5, 42.4), (74.5, 45.6), (80.5, 46.0), (80.5, 42.2))
KHORASAN_1800 = (1785, 'Afsharid Khorasan')
KATHMANDU = land((84.6, 27.3), (84.6, 28.2), (86.2, 28.0), (86.0, 27.2))
PHOENICIA = land((34.9, 33.05), (35.2, 33.9), (35.7, 33.9), (35.6, 33.05))       # Tyre and Sidon
# The Near East of 1500, 1000 and 700 BC, which had been one drawing (29 December 2026). The number is the year BC.
CANAAN_1500 = land((33.9, 31.15), (34.5, 30.9), (35.4, 30.9), (35.9, 31.0), (36.3, 32.0), (36.6, 33.0), (36.9, 33.9), (36.6, 34.35), (35.95, 34.65), (35.4, 34.6),
        (34.6, 33.0), (34.2, 31.7))
UGARIT_1500 = land((35.4, 35.25), (36.0, 35.25), (36.15, 35.6), (36.1, 35.95), (35.6, 36.0), (35.4, 35.8))
KIZZUWATNA_1500 = land((34.1, 36.2), (34.05, 36.75), (34.6, 37.3), (35.3, 37.75), (35.9, 38.4), (36.6, 38.45), (36.8, 37.7), (36.5, 37.1), (36.25, 36.5),
        (35.8, 36.25), (35.4, 36.3))
MITANNI_1500 = land((36.15, 35.95), (36.15, 35.6), (36.6, 35.35), (37.5, 35.4), (38.6, 35.5), (39.8, 35.2), (40.7, 34.9), (41.6, 35.2), (42.4, 35.6), (42.75, 36.3),
        (42.4, 37.1), (41.5, 37.6), (40.0, 37.7), (38.7, 37.5), (37.6, 37.3), (36.8, 37.2), (36.5, 37.1), (36.25, 36.5), (35.8, 36.25), (35.7, 36.0))
SEALAND_1500 = land((44.7, 31.2), (44.9, 31.9), (46.0, 32.2), (47.0, 31.9), (47.6, 31.8), (48.1, 31.0), (48.8, 30.2), (48.7, 29.7), (47.6, 29.8), (46.4, 30.4),
        (45.5, 30.8))
ELAM_1500 = land((47.2, 32.6), (47.9, 33.3), (48.6, 33.5), (49.4, 32.7), (49.7, 31.5), (49.3, 30.0), (48.8, 30.2), (48.1, 31.0), (47.6, 31.8))
ARZAWA_1500 = land((26.8, 38.4), (26.8, 38.9), (28.6, 38.9), (29.6, 38.5), (29.4, 37.8), (28.4, 37.6), (27.0, 37.6))
MINOAN_1500 = land((23.2, 34.7), (23.2, 35.9), (26.5, 35.9), (26.5, 34.7))
MYCENAEAN_GREECE_1500 = land((21.0, 36.3), (21.0, 38.6), (22.3, 39.7), (23.4, 39.5), (24.3, 38.3), (24.1, 37.5), (23.2, 36.2))
NOBODY_1500 = land((38.8, 37.2), (38.8, 41.6), (41.8, 41.6), (41.8, 37.2))
NOBODY_1500_2 = land((35.0, 34.0), (35.2, 36.3), (36.2, 36.6), (36.6, 37.2), (37.4, 37.2), (37.4, 34.0))
CORE_ASSYRIA_1500 = land((42.6, 35.2), (42.75, 36.0), (43.4, 36.0), (43.75, 35.7), (43.6, 35.1), (43.0, 34.95))
NOBODY_1500_3 = land((54.5, 25.0), (54.5, 32.0), (60.5, 32.0), (60.5, 25.0))
PHILISTINES_1000 = land((34.0, 31.1), (34.45, 31.2), (34.75, 31.4), (34.9, 31.6), (34.92, 32.1), (34.7, 32.15), (34.4, 31.8))
KINGDOM_OF_ISRAEL_1000 = land((34.75, 31.4), (34.9, 31.6), (34.92, 32.1), (35.0, 32.45), (35.1, 32.65), (35.4, 32.65), (35.55, 32.45), (35.52, 31.8), (35.42, 31.2),
        (35.0, 31.15))
PHOENICIA_1000 = land((34.9, 32.85), (35.15, 32.85), (35.3, 33.15), (35.6, 33.6), (35.95, 34.1), (36.1, 34.6), (36.0, 34.95), (35.6, 34.95), (35.2, 34.2),
        (34.9, 33.4))
HAMATH_1000 = land((36.35, 34.55), (36.35, 35.05), (36.65, 35.2), (37.3, 35.2), (37.6, 34.8), (37.2, 34.4), (36.7, 34.35))
PALISTIN_1000 = land((35.7, 35.95), (35.8, 36.35), (36.2, 36.75), (36.8, 36.75), (37.4, 36.5), (37.4, 35.8), (37.0, 35.35), (36.65, 35.2), (36.35, 35.2),
        (36.2, 35.6))
CARCHEMISH_1000 = land((37.4, 36.3), (37.4, 36.9), (37.8, 37.3), (38.4, 37.3), (38.5, 36.8), (38.4, 36.2), (37.9, 36.1))
MELID_1000 = land((37.3, 38.0), (37.4, 38.7), (38.1, 39.0), (38.75, 38.85), (38.85, 38.4), (38.5, 38.1), (38.0, 37.95))
ARAMEANS_1000 = land((35.75, 33.0), (35.7, 33.6), (36.0, 34.0), (36.3, 34.4), (36.7, 34.35), (37.2, 34.4), (37.6, 34.8), (37.3, 35.2), (37.4, 35.8), (37.4, 36.3),
        (37.9, 36.1), (38.4, 36.2), (39.6, 35.2), (39.6, 34.0), (38.0, 33.4), (36.8, 32.8))
ARAMEANS_1000_2 = land((38.4, 36.2), (38.5, 36.8), (38.5, 37.3), (39.5, 37.4), (41.0, 37.3), (42.2, 37.0), (42.5, 36.2), (42.4, 35.4), (41.8, 34.0), (40.0, 34.5),
        (39.2, 35.3))
NAIRI_1000 = land((40.0, 37.6), (40.0, 38.6), (41.3, 39.3), (43.0, 39.4), (44.2, 39.0), (44.6, 38.2), (44.6, 37.4), (43.0, 37.8), (42.0, 37.6))
PHRYGIANS_1000 = land((29.8, 39.2), (29.7, 40.1), (30.8, 40.4), (32.2, 40.2), (32.7, 39.6), (32.3, 38.9), (31.0, 38.6))
NOBODY_1000 = land((34.0, 28.5), (34.0, 30.5), (36.7, 32.8), (38.0, 33.4), (41.8, 33.7), (43.9, 33.2), (44.6, 32.0), (49.0, 30.6), (48.5, 29.0))
JUDAH_700 = land((34.98, 31.3), (34.98, 31.85), (35.25, 31.9), (35.5, 31.8), (35.42, 31.2), (35.2, 31.15))
PHILISTINES_700 = land((34.0, 31.1), (34.45, 31.2), (34.98, 31.3), (34.98, 31.85), (34.9, 32.1), (34.7, 32.15), (34.4, 31.8))
PHOENICIA_700 = land((34.9, 33.0), (35.3, 33.0), (35.6, 33.6), (35.95, 34.1), (36.0, 34.45), (35.4, 34.45), (35.0, 33.6))
AMMON_700 = land((35.6, 31.8), (35.6, 32.15), (36.0, 32.2), (36.4, 32.1), (36.4, 31.7), (35.9, 31.7))
MOAB_700 = land((35.5, 31.0), (35.6, 31.8), (35.9, 31.7), (36.4, 31.7), (36.3, 31.0), (35.8, 30.9))
EDOM_700 = land((35.4, 31.0), (35.5, 31.0), (35.8, 30.9), (36.3, 31.0), (36.2, 30.0), (35.6, 29.6), (35.0, 29.4), (35.1, 30.0))
QUE_700 = land((34.1, 36.2), (34.05, 36.75), (34.6, 37.2), (35.4, 37.65), (36.2, 37.6), (36.45, 37.1), (36.25, 36.5), (35.8, 36.25), (35.4, 36.3))
TABAL_700 = land((32.7, 37.5), (33.0, 38.4), (34.0, 38.75), (35.2, 39.1), (36.2, 39.0), (36.7, 38.5), (36.4, 38.0), (35.4, 37.65), (34.6, 37.2), (33.6, 37.2))
PHRYGIA_700 = land((29.4, 38.7), (29.4, 39.9), (30.2, 40.4), (32.0, 40.5), (33.5, 40.6), (34.9, 40.4), (35.6, 39.9), (35.4, 39.3), (35.2, 39.1), (34.0, 38.75),
        (33.0, 38.4), (31.5, 38.2), (30.0, 38.2))
LYDIA_700 = land((26.8, 38.3), (26.8, 39.0), (28.4, 39.1), (29.4, 38.9), (29.4, 38.2), (28.6, 37.9), (27.3, 38.0))
ASSYRIAN_EMPIRE_700 = land((34.8, 32.1), (34.98, 31.85), (35.25, 31.9), (35.5, 31.8), (35.6, 31.8), (35.6, 32.15), (36.0, 32.2), (36.7, 32.4), (37.4, 33.2),
        (38.8, 34.0), (41.5, 33.9), (42.9, 33.3), (44.0, 33.4), (46.2, 34.7), (45.4, 37.3), (43.0, 37.8), (42.0, 38.0), (40.5, 38.2), (39.2, 37.9), (38.4, 37.9),
        (37.3, 37.9), (36.7, 37.8), (36.2, 37.6), (36.45, 37.1), (36.25, 36.5), (35.8, 36.25), (35.5, 36.0), (35.5, 34.9), (35.6, 34.45), (36.0, 34.45),
        (35.95, 34.1), (35.6, 33.6), (35.3, 33.0), (34.9, 33.0))
MEDES_700 = land((47.7, 33.9), (47.5, 34.8), (48.3, 35.6), (49.8, 36.1), (51.5, 36.1), (52.4, 35.6), (51.8, 34.6), (50.5, 34.0), (49.0, 33.6))
SABA_700 = land((44.6, 14.7), (44.6, 16.4), (45.4, 16.4), (46.3, 16.0), (46.3, 15.0), (45.6, 14.7))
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
    # States that had fallen or not yet begun: the 26 great cities, 27 December 2026. First the lands from the Nile to the Indus.
    ((-400,), 'Egypt', 'Twenty-eighth_Dynasty_of_Egypt', land((24.0, 21.5), (24.0, 32.0), (32.6, 32.0), (32.6, 29.5), (36.0, 25.5), (36.0, 21.5)), ('Achaemenid Empire',)),
    ((-400,), 'Odrysian Kingdom', 'Odrysian_kingdom', box(22.0, 39.9, 29.12, 43.0), ('Achaemenid Empire',)),
    ((-100,), 'Parthian Empire', 'Parthian_Empire', ALL, ('Parthia',)),
    ((-100,), 'Parthian Empire', 'Parthian_Empire', EAST_OF_EUPHRATES, ('Seleucid Kingdom',)),
    ((-100,), 'Hasmonean Kingdom', 'Hasmonean_dynasty', JUDEA, ('Ptolemaic Kingdom',)),
    ((-100,), 'Seleucid Kingdom', 'Seleucid_Empire', box(34.9, 31.9, 42.0, 37.5), ('Ptolemaic Kingdom',)),
    ((-100,), 'Yuezhi', 'Yuezhi', BACTRIA, ('Kushan Empire',)),
    ((-100,), 'Indo-Greek Kingdom', 'Indo-Greek_Kingdom', INDUS_KABUL, ('Kushan Empire',)),
    ((-100,), 'Parthian Empire', 'Parthian_Empire', box(58.0, 24.0, 64.6, 37.8), ('Kushan Empire',)),
    ((-100,), 'Shunga Empire', 'Shunga_Empire', SHUNGA, ('Mauryan Empire', 'Kushan Empire')),
    ((-100,), 'Satavahanihara', 'Satavahana_dynasty', box(72.0, 15.0, 80.0, 22.3), ('Mauryan Empire', 'Kushan Empire')),
    ((-100,), None, None, ALL, ('Mauryan Empire',)),
    ((-100,), None, None, ALL, ('Kushan Empire',)),              # nothing opened says who held the rest
    ((300, 400), 'Sasanian Empire', 'Sasanian_Empire', ALL, ('Parthian Empire', 'Persia')),
    ((300, 400), 'Sasanian Empire', 'Sakastan_(Sasanian_province)', WEST_OF_KABUL, ('Suren Kingdom',)),
    ((300,), 'Kushano-Sasanian Kingdom', 'Kushano-Sasanian_Kingdom', ALL, ('Suren Kingdom',)),
    ((400,), 'Alchon Huns', 'Alchon_Huns', ALL, ('Suren Kingdom',)),
    ((700,), 'Dabuyids', 'Dabuyid_dynasty', TABARISTAN, ('Sasanian Empire',)),
    ((700,), 'Umayyad Caliphate', 'Umayyad_Caliphate', ALL, ('Sasanian Empire', 'Hejaz', 'Sasanian dependencies')),
    ((900,), 'Tulunids', 'Tulunids', SYRIA_TO_HOMS, ('Abbasid Caliphate',)),
    ((1000,), 'Habbarid Emirate', 'Habbari_Emirate', ALL, ('Buyid Emirate',)),
    ((1100,), 'Seljuk Empire', 'Seljuk_Empire', SELJUK_KHURASAN, ('Ghaznavid Emirate',)),
    ((1100,), 'Seljuk Empire', 'Seljuk_Empire', ALL, ('Armenia',)),
    ((1100,), 'County of Edessa', 'County_of_Edessa', EDESSA, ('Seljuk Empire', 'Fatimid Caliphate', 'Byzantine Empire')),
    ((1100,), 'Principality of Antioch', 'Principality_of_Antioch', ANTIOCH, ('Fatimid Caliphate', 'Byzantine Empire')),
    ((1100,), 'Kingdom of Jerusalem', 'Kingdom_of_Jerusalem', CRUSADER_1100, ('Fatimid Caliphate',)),
    ((1100,), 'Seljuk Empire', 'Seljuk_Empire', Less([MUSLIM_SYRIA, FATIMID_COAST]), ('Fatimid Caliphate', 'Byzantine Empire')),
    ((1100,), 'Zirid dynasty', 'Zirid_dynasty', box(8.4, 33.2, 11.7, 37.6), ('Fatimid Caliphate',)),
    ((1100,), 'Hammadid dynasty', 'Hammadid_dynasty', box(0.0, 33.2, 8.4, 37.6), ('Fatimid Caliphate',)),
    ((1100,), None, None, box(0.0, 19.0, 24.0, 37.6), ('Fatimid Caliphate',)),        # Arab tribes that obeyed no one in Cairo
    ((1100, ), 'Sultanate of Rum', 'Sultanate_of_Rum', RUM, ('Byzantine Empire',)),
    ((1100,), 'Danishmendids', 'Danishmendids', DANISHMEND, ('Byzantine Empire',)),
    ((1100,), None, None, EAST_OF_RUM, ('Byzantine Empire',)),
    ((1200,), 'Kingdom of Jerusalem', 'Kingdom_of_Jerusalem', CRUSADER_1200, ('Fatimid Caliphate',)),
    ((1200,), 'Antioch and Tripoli', 'Principality_of_Antioch', ANTIOCH, ('Fatimid Caliphate', 'Byzantine Empire')),
    ((1200,), 'Antioch and Tripoli', 'County_of_Tripoli', TRIPOLI_ANTIOCH, ('Fatimid Caliphate', 'Byzantine Empire')),
    ((1200,), 'Almohad Caliphate', 'Almohad_Caliphate', land((0.0, 32.0), (8.4, 33.5), (8.9, 35.6), (10.4, 36.4), (11.5, 37.6), (0.0, 37.6)), ('Fatimid Caliphate',)),
    ((1200,), 'Banu Ghaniya', 'Banu_Ghaniya', box(6.0, 30.0, CYRENAICA, 37.6), ('Fatimid Caliphate',)),
    ((1200,), None, None, box(0.0, 19.0, CYRENAICA, 34.0), ('Fatimid Caliphate',)),
    ((1200,), 'Ayyubid Sultanate', 'Ayyubid_dynasty', ALL, ('Fatimid Caliphate', 'Yemen')),
    ((1200,), 'Ayyubid Sultanate', 'Ayyubid_dynasty', JAZIRA, ('Buwayhid Emirates',)),
    ((1200,), 'Kingdom of Cilicia', 'Armenian_Kingdom_of_Cilicia', CILICIA, ('Byzantine Empire',)),
    ((1200,), 'Ayyubid Sultanate', 'Ayyubid_dynasty', box(36.0, 34.0, 41.0, 37.0), ('Byzantine Empire',)),
    ((1200,), 'Sultanate of Rum', 'Sultanate_of_Rum', RUM_1200, ('Byzantine Empire',)),
    ((1200,), None, None, EAST_OF_RUM, ('Byzantine Empire',)),
    ((1200,), 'Zengids of Mosul', 'Zengid_dynasty', MOSUL, ('Buwayhid Emirates',)),
    ((1200,), 'Abbasid Caliphate', 'Al-Nasir', SOUTH_IRAQ, ('Buwayhid Emirates',)),
    ((1200,), 'Georgia', 'Zakarid_Armenia', ANI, ('Armenia',)),
    ((1200,), 'Eldiguzids', 'Eldiguzids', AZERBAIJAN, ('Armenia', 'Buwayhid Emirates')),
    ((1200,), 'Shah-Armens', 'Shah-Armens', ALL, ('Armenia',)),
    ((1200,), 'Salghurids', 'Salghurids', FARS, ('Buwayhid Emirates',)),
    ((1200,), 'Kerman (contested)', 'Kerman', KERMAN, ('Buwayhid Emirates',)),
    ((1200,), 'Jibal (contested)', 'Jibal', JIBAL, ('Buwayhid Emirates',)),
    ((1200,), None, None, box(36.0, 20.0, 53.0, 31.5), ('Buwayhid Emirates',)),        # the Arabian shore
    ((1200,), None, None, CASPIAN_SHORE, ('Buwayhid Emirates',)),
    ((1200,), None, None, box(46.0, 38.0, 51.5, 42.6), ('Buwayhid Emirates',)),        # Shirvan
    ((1200,), 'Ayyubid Sultanate', 'Ayyubid_dynasty', box(36.0, 35.0, 44.0, 39.0), ('Buwayhid Emirates',)),
    ((1200,), 'Khwarazmian Empire', 'Khwarazmian_Empire', box(53.0, 39.5, 66.0, 44.5), ('Buwayhid Emirates',)),
    ((1200,), 'Khwarazmian Empire', 'Khwarazmian_Empire', KHWARAZM, ('Kara Khitai Khaganate', 'Cuman Khanates', 'Ghaznavid Emirate', 'Khwarazmian dynasty')),
    ((1200,), 'Ghurid Sultanate', 'Ghurid_dynasty', ALL, ('Ghaznavid Emirate', 'Buwayhid Emirates')),
    ((1200,), 'Ghurid Sultanate', 'Ghurid_dynasty', UPPER_INDUS, ('Buyid dynasty', 'Khwarazmian dynasty', 'Rajput kingdoms')),
    ((1200,), 'Kashmir', 'Lohara_dynasty', box(73.5, 33.0, 77.0, 35.6), ('Buyid dynasty',)),
    ((1200,), None, None, ALL, ('Buyid dynasty',)),
    ((1200,), 'Soomra Emirate', 'Soomra_dynasty', ALL, ('Khwarazmian dynasty',)),
    ((1200,), 'Sena dynasty', 'Sena_dynasty', box(87.0, 21.0, 95.0, 27.0), ('Sultanate of Delhi',)),
    ((1200,), 'Ghurid Sultanate', 'Ghurid_dynasty', ALL, ('Sultanate of Delhi',)),

    # China, Korea and Japan.
    ((400,), 'Later Qin', 'Later_Qin', LATER_QIN, ('Jin',)),
    ((500,), 'Southern Qi', 'Southern_Qi', ALL, ('Jin Empire',)),
    ((700,), 'Tang Empire', 'Tang_dynasty', ALL, ('Sui Empire',)),
    ((700,), 'Parhae', 'Balhae', ALL, ('Koguryo',)),
    ((-1,), 'Han', 'Lelang_Commandery', land((123.5, 37.6), (126.3, 37.7), (127.0, 38.6), (126.8, 40.0), (125.0, 40.4), (123.5, 40.0)), ('Koguryo',)),
    ((1200,), 'Jurchen Jin', 'Jin_dynasty_(1115–1234)', JURCHEN, ('Song Empire',)),
    ((1200,), 'Jurchen Jin', 'Jin_dynasty_(1115–1234)', ALL, ('Liao',)),
    ((1400,), 'Ming Empire', 'Ming_dynasty', (1492, 'Ming Empire'), ('Great Khanate',)),
    ((1400,), 'Korea', 'Joseon', box(124.0, 33.0, 131.5, 39.7), ('Great Khanate',)),        # islands
    ((1400,), 'Ming Empire', 'Ming_dynasty', box(105.0, 17.0, 124.0, 40.0), ('Great Khanate',)),
    ((1400,), 'Japan (Ashikaga)', 'Muromachi_period', ALL, ('Shogun Japan (Kamakura)',)),

    # Europe and the Maghreb.
    ((-500, -400, -323, -300), 'Mauri', 'Mauri', INNER_MOROCCO, ('Carthaginian Empire',)),
    ((-323, -300), 'Iberians', 'Iberians', INNER_IBERIA, ('Carthaginian Empire',)),
    ((-400,), 'Iberians', 'Pre-Roman_peoples_of_the_Iberian_Peninsula', box(-10.0, 35.5, 3.4, 42.6), ('Hallstatt culture',)),
    ((-100,), 'Thracians', 'Thracians', THRACE_BC, ('Dacians',)),
    ((100, 200), 'Roman Empire', 'Pannonia_(Roman_province)', SOUTH_OF_DANUBE, ('Boihaenum', None)),
    ((300,), 'Mauri', 'Mauri', INNER_MOROCCO, ('Rome (Maximian)',)),
    ((400,), 'Mauri', 'Mauri', INNER_MOROCCO, ('Western Roman Empire',)),
    ((500,), 'Ostrogoths', 'Ostrogothic_Kingdom', box(12.55, 36.0, 15.9, 38.6), ('Vandals',)),
    ((600,), 'Bavarians', 'Bavarians', box(12.0, 46.5, 14.5, 49.5), ('Ostrogoths',)),        # to the river Enns
    ((600,), 'Eastern Roman Empire', 'Byzantine_Empire', box(13.0, 44.5, 14.4, 45.7), ('Ostrogoths',)),        # Istria
    ((600,), 'Avars', 'Pannonian_Avars', ALL, ('Ostrogoths',)),
    ((700,), 'Visigothic Kingdom', 'Visigothic_Kingdom', box(-10.0, 35.95, 3.9, 44.0), ('Umayyad Caliphate',)),
    ((700,), 'Anglo-Saxon kingdoms', 'Heptarchy', Less([WORLD, KENT]), ('Cantia',)),
    ((900,), 'Danelaw', 'Danelaw', ALL, ('Essex',)),
    ((900,), 'Papal States', 'Papal_States', ROME_900, ('Carolingian Empire',)),
    ((900,), 'Kingdom of Italy', 'Kingdom_of_Italy_(Holy_Roman_Empire)', ITALY_900, ('Carolingian Empire',)),
    ((900,), 'Lotharingia', 'Lotharingia', box(3.0, 46.5, 8.6, 54.0), ('Carolingian Empire',)),
    ((900,), 'Kingdom of Italy', 'Kingdom_of_Italy_(Holy_Roman_Empire)', box(8.0, 41.0, 10.0, 43.4), ('Carolingian Empire',)),        # Corsica
    ((900,), 'Burgundy and Provence', 'Lower_Burgundy', ALL, ('Carolingian Empire',)),
    ((1100,), 'Byzantine Empire', 'Bulgaria_(theme)', box(20.3, 39.0, 30.2, 45.6), ('Bulgar Khanate',)),
    ((1100,), None, None, ALL, ('Bulgar Khanate',)),
    ((1100,), 'County of Sicily', 'County_of_Sicily', SICILY, ('Duchy of Benevento',)),
    ((1100,), 'Duchy of Apulia and Calabria', 'County_of_Apulia_and_Calabria', APULIA, ('Byzantine Empire',)),
    ((1200,), 'Kingdom of Sicily', 'Kingdom_of_Sicily', ALL, ('Duchy of Benevento',)),
    ((1200,), 'Kingdom of Sicily', 'Kingdom_of_Sicily', APULIA, ('Byzantine Empire',)),
    ((1100, 1200), 'Castilla', 'Kingdom_of_Castile', TOLEDO, ('Almoravid dynasty', 'Almohad Caliphate')),
    ((1279, 1300, 1400), 'Duchy of Athens', 'Duchy_of_Athens', ATTICA, ('Byzantine Empire',)),
    ((1400,), 'Byzantine Empire', 'Constantinople', CITY_OF_CONSTANTINE, ('Ottoman Empire',)),

    # India.
    ((200,), 'Kushan Empire', 'Kushan_Empire', box(74.0, 26.0, 79.0, 33.6), ('Magadha',)),
    ((300,), None, None, box(74.0, 20.0, 79.0, 33.6), ('Gupta Empire',)),
    ((300,), 'Magadha', 'Magadha', ALL, ('Gupta Empire',)),
    ((100, 200, 300), None, None, box(80.0, 23.0, 88.0, 27.0), ('Kalinga',)),
    ((700,), 'Later Guptas', 'Later_Gupta_dynasty', BIHAR, ('Palas',)),
    ((700,), None, None, ALL, ('Palas',)),
    ((700,), 'Pallavas', 'Pallava_dynasty', box(78.4, 10.2, 80.6, 11.6), ('Cholas',)),
    ((700,), 'Pandyas', 'Pandya_dynasty', ALL, ('Cholas',)),
    ((800, 900, 1000, 1100), 'Tomaras', 'Tomaras_of_Delhi', DELHI, ('Chauhans',)),
    ((900,), 'Cholas', 'Chola_dynasty', ALL, ('Pallava',)),
    ((1100,), None, None, ALL, ('Pratiharas',)),
    ((1100,), 'Paramas', 'Paramara_dynasty', MALWA_1100, ('Solankis', None)),
    ((1279,), 'Paramas', 'Paramara_dynasty', MALWA_1100, ('Sultanate of Delhi', 'minor Hindu kingdoms')),
    ((1400,), 'Vijayanagara', 'Vijayanagara_Empire', box(77.35, 8.0, 80.4, 15.0), ('Pandya state', 'Chola Empire')),
    ((1492, 1500), 'Malwa Sultanate', 'Malwa_Sultanate', MALWA_1500, ('Ahmadnagar', 'Berar', 'Rajastan')),
    # 29 December 2026: 83 more cities, read on every map from 500 BC to 1960. South America first: 1600 had no shape at all
    # from the Andes to the coast of Brazil.
    ((1600,), 'Viceroyalty of Peru', 'Viceroyalty_of_Peru', Less([Less([(1650, 'Viceroyalty of Peru'), MAPUCHE_1600]), MAYNAS]),
     ('Savanna hunter-gatherers', 'Amazon hunter-gatherers', 'Andean hunter-gatherers', 'Pampas cultures', 'Viceroyalty of New Spain', BARE)),
    ((1600,), 'Viceroyalty of Peru', 'New_Kingdom_of_Granada', GRANADA, ('Viceroyalty of New Spain',)),
    ((1530,), None, None, box(-77.2, 7.4, -74.9, 11.2), ('Viceroyalty of New Spain',)),        # Cartagena was founded in 1533
    ((1600, 1650, 1700, 1715, 1720, 1740), 'Viceroyalty of Peru', 'Real_Audiencia_of_Charcas', CHARCAS,
     ('Savanna hunter-gatherers', 'Amazon hunter-gatherers', 'Andean hunter-gatherers', None, BARE)),
    ((1600,), 'Portuguese Brazil', 'Colonial_Brazil', Less([(1650, 'Portuguese Brazil'), NORTH_OF_NATAL]), ('Savanna hunter-gatherers', BARE)),
    ((1600, 1650, 1700, 1715, 1720, 1740, 1765, 1783, 1785, 1800, 1810, 1815, 1820, 1840, 1849, 1857), 'Mapuche', 'Mapuche', ARAUCANIA,
     ('Viceroyalty of Peru', 'Chile', 'Andean hunter-gatherers', 'Pampas cultures')),
    ((1600,), 'Mapuche', 'Mapuche', Shared([(1650, 'Viceroyalty of Peru', 'Mapuche'), ARAUCANIA]), (BARE,)),
    ((1600,), None, None, Shared([(1530, None), SOUTH_AMERICA]), (BARE,)),
    # Africa.
    ((1600,), 'Saadi Sultanate', 'Saadi_Sultanate', ALL, ('Watassid Morocco',)),
    ((1530,), 'Saadi Sultanate', 'Saadi_Sultanate', SOUTH_MOROCCO, ('Watassid Morocco',)),
    ((1530,), 'Hafsid Caliphate', 'Hafsid_dynasty', TUNISIA, ('Ottoman Empire',)),
    ((1600,), 'Pashalik of Timbuktu', 'Pashalik_of_Timbuktu', Less([WORLD, (1650, 'Songhai')]), ('Songhai',)),        # Dendi held out down the river
    ((1945, 1947), 'French Sudan', 'French_Sudan', ALL, ('Mali',)),
    # Iran, Iraq and Central Asia.
    ((1530,), 'Safavid Empire', 'Safavid_Iran', (1715, 'Safavid Empire'), ('Ottoman Empire',)),
    ((1530,), 'Safavid Empire', 'Safavid_Iran', IRAQ_1530, ('Ottoman Empire',)),
    ((1530,), None, None, BASRA, ('Ottoman Empire',)),           # Arab emirs of its own
    ((1650, 1700), 'Safavid Empire', 'Treaty_of_Zuhab', (1715, 'Safavid Empire'), ('Ottoman Empire',)),
    ((1530, 1600, 1650, 1700, 1715, 1720, 1740), 'Khanate of Bukhara', 'Khanate_of_Bukhara', EAST_OF_KHIVA, ('Khiva Khanate',)),
    ((1530,), KHANATES, 'Yarkent_Khanate', ALL, ('Bukara Khanate',)),
    ((1815, 1820, 1840, 1849, 1857), 'Emirate of Bukhara', 'Emirate_of_Bukhara', BUKHARA, ('Turan',)),
    ((1815, 1820, 1840, 1849, 1857), 'Kokand Khanate', 'Khanate_of_Kokand', KOKAND, ('Turan',)),
    ((1815, 1820, 1840, 1849, 1857), None, None, box(45.0, 45.6, 80.0, 52.0), ('Turan',)),        # Kazakh steppe
    ((1815, 1820, 1840, 1849, 1857), 'Khiva Khanate', 'Khanate_of_Khiva', ALL, ('Turan',)),
    ((1530,), 'Kazan Khanate', 'Khanate_of_Kazan', KAZAN, ('Nogai Horde',)),
    ((1530,), 'Astrakhan Khanate', 'Astrakhan_Khanate', ASTRAKHAN, ('Nogai Horde',)),
    ((1650, 1700, 1715, 1720, 1740), 'Dzungar Khanate', 'Dzungar_Khanate', DZUNGARIA, (KHANATES,)),
    ((1840, 1849, 1857), 'Herat', 'Herat_(1793–1863)', HERAT, ('Emirate of Afghanistan',)),
    ((1765,), 'Mughal Empire', 'Mughal_Empire', MUGHAL_DELHI, ('Maratha Confederacy',)),
    # Russia, Britain and America.
    ((1740,), 'Russian Empire', 'Russian_Empire', ALL, (MUSCOVY,)),
    ((1920,), 'Soviet Russia', 'Russian_Soviet_Federative_Socialist_Republic', ALL, ('USSR',)),
    ((1930,), 'Ireland', 'Irish_Free_State', (1938, 'Ireland'), ('United Kingdom of Great Britain and Ireland',)),
    ((1700,), 'New York', 'Province_of_New_York', ALL, ('New Amsterdam',)),
    ((1530, 1600), 'Montauk', 'Montaukett', ALL, ('Montana',)),
    ((1840,), 'Mexico', 'Santa_Fe_de_Nuevo_México', WEST_OF_103, ('Republic of Texas',)),
    # Asia in the twentieth century.
    ((1930,), 'Iraq (GB)', 'Mandatory_Iraq', ALL, ('Mesopotamia (GB)',)),
    ((1938,), 'Iraq', 'Kingdom_of_Iraq', ALL, ('Mesopotamia (GB)',)),
    ((1920, 1930), 'Tonkin', 'Tonkin_(French_protectorate)', (1945, 'Tonkin'), ('Annam',)),
    ((1960,), 'North Vietnam', 'North_Vietnam', box(100.0, 17.0, 112.0, 24.0), ('Vietnam',)),
    ((1960,), 'South Vietnam', 'South_Vietnam', ALL, ('Vietnam',)),
    ((1938,), 'Japanese-occupied China', 'Second_Sino-Japanese_War', OCCUPIED_CHINA, ('Chinese warlords',)),
    ((1938,), 'China', 'Republic_of_China_(1912–1949)', ALL, ('Chinese warlords',)),
    ((1960,), 'China', 'Annexation_of_Tibet_by_the_People%27s_Republic_of_China', ALL, ('Tibet',)),

    # Before 1500. Africa.
    ((-500, -400), "D'mt", 'D%CA%BFmt', D_MT, ('West African cereal farmers',)),
    ((-323, -300, -200, -100), 'Pre-Aksumite towns', 'Kingdom_of_Aksum', D_MT, ('West African cereal farmers', 'Damot')),
    ((1200,), 'Zagwe kingdom', 'Zagwe_dynasty', ALL, ('Ifat',)),
    ((400,), 'Noba', 'Noba', ALL, ('Meroe',)),
    ((500,), 'Noba', 'Noba', AXUM_NILE, ('Axum',)),
    ((1279, 1300, 1400), 'Alwa', 'Alodia', SOUTH_NUBIA, ('Makkura',)),
    ((900, 1200), 'Gao', 'Gao_Empire', GAO, ('Tuaregs', 'Berber Tribes', 'Tuareg Nomadic Tribes')),        # 1000 and 1100 have no name there
    # From the Aegean to the Indus.
    ((-300,), 'Ptolemaic Kingdom', 'Coele-Syria', COELE_SYRIA, ('Kingdom of Antigonus',)),
    ((-300,), 'Seleucid Kingdom', 'Seleucid_Empire', NORTH_SYRIA, ('Kingdom of Antigonus',)),
    ((-300,), None, None, CILICIA_BC, ('Kingdom of Antigonus',)),       # Pleistarchus, for a few years
    ((-300,), None, None, ATTICA, ('Kingdom of Antigonus',)),           # Athens had shut Demetrius out
    ((-300,), 'Kingdom of Lysimachus', 'Lysimachus', box(26.0, 35.9, 42.0, 41.5), ('Kingdom of Antigonus',)),
    ((-300,), 'Demetrius', 'Demetrius_I_Poliorcetes', ALL, ('Kingdom of Antigonus',)),      # Cyprus and what he kept in Greece
    ((-300,), 'Mauryan Empire', 'Seleucid–Mauryan_war', MAURYAN_WEST, ('Seleucid Kingdom',)),
    ((-200, -100), 'Arabs', 'Hejaz', ALL, ('Maan',)),
    ((-1, 100, 200, 300), 'Arabs', 'Hejaz', HEJAZ, ('Himyarite Kingdom',)),
    ((-1, 100, 200, 300), 'Kingdom of Iberia', 'Kingdom_of_Iberia', IBERIA, ('Alans', None)),
    ((100, 200), 'Kushan Empire', 'Kushan_Empire', KABUL_GANDHARA, ('Suren Kingdom',)),
    ((500,), 'Hephthalites', 'Hephthalites', EAST_AFGHANS, ('Sasanian Empire',)),
    ((600,), 'Nezak Huns', 'Nezak_Huns', KABUL_GANDHARA, ('Hindu kingdoms',)),
    ((800,), 'Turk Shahis', 'Turk_Shahis', KABUL_GANDHARA, ('Abbasid Caliphate',)),
    ((800,), 'Abbasid Caliphate', 'Emirate_of_Tbilisi', SOUTH_CAUCASUS, ('Khazars',)),
    ((900,), 'Emirate of Tbilisi', 'Emirate_of_Tbilisi', TBILISI, ('Khazars',)),
    ((900,), None, None, SOUTH_CAUCASUS, ('Khazars',)),
    ((1000,), 'Rawwadids', 'Rawadid_dynasty', RAWWADIDS, ('Armenia', 'Buwayhid Emirates')),
    ((1279, 1300), 'Sultanate of Rum', 'Sultanate_of_Rum', ALL, ('Seljuk Caliphate',)),
    ((1492, 1500), 'Timurid Emirates', 'Timurid_Empire', TIMUR_1500, ('Chagatai Khanate',)),
    # Tibet, the Tarim and South-East Asia.
    ((700,), 'Tang Empire', 'Protectorate_General_to_Pacify_the_West', TARIM, ('Tufan Empire',)),
    ((900,), None, None, TARIM_900, ('Tibetan Empire',)),        # Karluks, Uyghurs and the lords of Dunhuang
    ((900,), 'Nan Chao', 'Nanzhao', YUNNAN, ('Tibetan Empire',)),
    ((900,), 'Tibet', 'Era_of_Fragmentation', ALL, ('Tibetan Empire',)),
    ((-200,), 'Pyu city-states', 'Pyu_city-states', BURMA_PYU, ('Thai',)),
    ((-200,), None, None, Less([WORLD, YUNNAN]), ('Thai',)),
    ((1100, 1200), 'Kingdom of Pagan', 'Pagan_Kingdom', ALL, ('Pyu state', 'Bagan')),
    ((1400,), 'Ava', 'Kingdom_of_Ava', AVA, ('Pagan',)),
    ((1400,), 'Pegu', 'Hanthawaddy_Kingdom', HANTHAWADDY, ('Pagan',)),
    ((1400,), None, None, ALL, ('Pagan',)),                      # Shan states and the coast of Arakan
    ((1300, 1400), 'Majapahit', 'Majapahit', ALL_JAVA, ('Kediri', 'Srivijaya Empire')),
    ((1400,), 'Majapahit', 'Majapahit', SOUTH_SUMATRA, ('Srivijaya Empire',)),
    ((1300, 1400), None, None, ALL, ('Kediri',)),
    ((1400,), None, None, ALL, ('Srivijaya Empire',)),
    # The Americas.
    ((1200,), 'Andean states and chiefdoms', 'Late_Intermediate_Period_(Andes)', ALL, ('Huari Empire', 'Tiahuanaco Empire')),
    ((-323, -300, -200), 'Cuicuilco', 'Cuicuilco', ALL, ('Teotihuacan',)),
    ((700,), 'Epiclassic city-states', 'Epiclassic', ALL, ('Teotihuacan',)),
    ((1100, 1200, 1279, 1300), 'Mississippian culture', 'Mississippian_culture', MISSISSIPPI, ('Eastern North American hunter-gatherers',)),
    # Beside those cities: what a traveler who read 61 other towns found, 29 December 2026.
    ((1100,), 'Haripunjaya', 'Hariphunchai', LAN_NA, ('Kingdom of Sukhotai',)),
    ((1100,), None, None, ALL, ('Kingdom of Sukhotai',)),        # Sukhothai began in 1238
    ((1200,), 'Haripunjaya', 'Hariphunchai', ALL, ('Harapunchai',)),
    ((1279,), 'Haripunjaya', 'Hariphunchai', LAN_NA, ('Sukhothai',)),
    ((1300, 1400), 'Lan Na', 'Lan_Na', LAN_NA, ('Sukhothai', None)),
    ((900, 1000, 1100, 1200, 1279, 1300, 1400), 'Nepal', 'Medieval_history_of_Nepal', KATHMANDU, ('Tibet', 'Sultanate of Delhi', None)),
    ((1279, 1300, 1400, 1492, 1500), 'Sunda Kingdom', 'Sunda_Kingdom', SUNDA, ('Srivijaya Empire', 'Majapahit', 'Malaysian Islamic states')),
    ((1000, 1100, 1200), 'Dali Kingdom', 'Dali_Kingdom', ALL, ('Nan Chao',)),
    ((1279, 1300, 1400), 'Lamuri and other small states', 'Lamuri_Kingdom', ALL, ('Aceh',)),
    ((1600, 1650, 1700, 1715, 1720, 1740), 'Viceroyalty of Peru', 'Corregimiento_of_Cuyo', CUYO, ('Andean hunter-gatherers', 'Pampas cultures', None)),
    ((1600, 1650, 1700, 1715, 1720, 1740), 'Viceroyalty of Peru', 'Santa_Cruz_de_la_Sierra', SANTA_CRUZ, ('Savanna hunter-gatherers', 'Amazon hunter-gatherers', None)),
    ((1700, 1715, 1720, 1740), 'Viceroyalty of Peru', 'San_Miguel_de_Tucumán', TUCUMAN, ('Savanna hunter-gatherers', 'Amazon hunter-gatherers', None)),
    ((1600, 1650, 1700, 1715, 1720, 1740, 1765, 1783, 1785), 'Mapuche', 'Huilliche', HUILLICHE, ('Viceroyalty of Peru', 'Andean hunter-gatherers')),
    ((1600, 1650, 1700, 1715, 1720, 1740, 1765, 1783, 1785, 1800, 1810, 1815, 1820), 'Viceroyalty of Peru', 'Chiloé_Archipelago', CHILOE,
     ('Patagonian shellfish and marine mammal hunters',)),
    ((1840, 1849, 1857), 'Chile', 'Chiloé_Archipelago', CHILOE, ('Patagonian shellfish and marine mammal hunters',)),
    ((1400,), 'Mississippian culture', 'Moundville_Archaeological_Site', MISSISSIPPI_1400, ('Eastern North American hunter-gatherers',)),
    ((1100, 1200, 1279, 1300, 1400), 'Mississippian culture', 'Spiro_Mounds', SPIRO, ('Eastern North American hunter-gatherers', 'Plain bison hunters')),
    ((1200, 1279, 1300, 1400), 'Mississippian culture', 'Emerald_Mound_site', NATCHEZ_BLUFFS, ('Eastern North American hunter-gatherers',)),
    ((1785, 1800, 1810), 'Emirate of Bukhara', 'Emirate_of_Bukhara', BUKHARA, (KHANATES,)),
    ((1530, 1600), 'Mughal Empire', 'Kandahar', KANDAHAR, ('Islamic and Hindu states',)),
    ((1530, 1600, 1650, 1700, 1715, 1720, 1740, 1765, 1783, 1785, 1800, 1810, 1815, 1820), 'Ladakh', 'Namgyal_dynasty_of_Ladakh', LADAKH,
     ('Mughal Empire', 'Durrani Empire', 'Sikh Empire', 'Tibet')),
    ((1700, 1715, 1720, 1740), 'Dzungar Khanate', 'Dzungar_Khanate', JETISU, ('Quazaq Khanate', KHANATES)),
    ((1492, 1500), 'Kazan Khanate', 'Khanate_of_Kazan', KAZAN, ('Golden Horde',)),
    ((-300,), 'Demetrius', 'Demetrius_I_Poliorcetes', PHOENICIA, ('Ptolemaic Kingdom', 'Seleucid Kingdom')),       # the two ports he kept
    # The Near East of 1500, 1000 and 700 BC was one drawing on three maps. What no source names is left without a name.
    ((-1500,), 'Canaan', 'Canaan', CANAAN_1500, ('Kingdom of David and Solomon', 'Hittites')),
    ((-1500,), 'Ugarit', 'Ugarit', UGARIT_1500, ('Hittites', 'Kingdom of David and Solomon')),
    ((-1500,), 'Kizzuwatna', 'Kizzuwatna', KIZZUWATNA_1500, ('Hittites',)),
    ((-1500,), 'Mitanni', 'Mitanni', MITANNI_1500, ('Hittites', 'Kingdom of David and Solomon', 'Urartu', 'Arameans', 'Assyria')),
    ((-1500,), 'Sealand', 'First_Sealand_dynasty', SEALAND_1500, ('Arameans', 'Babylonia', 'Arabian pastoral nomads')),
    ((-1500,), 'Elam', 'Elam', ELAM_1500, ('Babylonia', 'state societies and Aramaean kingdoms', 'Arameans')),
    ((-1500,), 'Arzawa', 'Arzawa', ARZAWA_1500, ('Phrygians',)),
    ((-1500,), 'Minoan', 'Minoan_civilization', MINOAN_1500, ('Greek city-states',)),
    ((-1500,), 'Mycenaean Greece', 'Mycenaean_Greece', MYCENAEAN_GREECE_1500, ('Greek city-states',)),
    ((-1500,), None, None, NOBODY_1500, ('Hittites',)),
    ((-1500,), None, None, NOBODY_1500_2, ('Hittites',)),
    ((-1500,), None, None, Less([WORLD, CORE_ASSYRIA_1500]), ('Assyria',)),
    ((-1500,), None, None, ALL, ('Kingdom of David and Solomon',)),
    ((-1500,), None, None, ALL, ('Phrygians',)),
    ((-1500,), None, None, ALL, ('Urartu',)),
    ((-1500,), None, None, ALL, ('Arameans',)),
    ((-1500,), None, None, ALL, ('state societies and Aramaean kingdoms',)),
    ((-1500,), None, None, ALL, ('Saba',)),
    ((-1500,), None, None, ALL, ('Greek city-states',)),
    ((-1500,), None, None, NOBODY_1500_3, ('Elam',)),
    ((-1000,), 'Philistines', 'Philistines', PHILISTINES_1000, ('Kingdom of David and Solomon', 'state societies and Aramaean kingdoms')),
    ((-1000,), 'Kingdom of Israel', 'Kingdom_of_Israel_(united_monarchy)', KINGDOM_OF_ISRAEL_1000, ('Kingdom of David and Solomon',)),
    ((-1000,), 'Phoenicia', 'Phoenicia', PHOENICIA_1000, ('Kingdom of David and Solomon', 'Hittites')),
    ((-1000,), 'Hamath', 'Hama', HAMATH_1000, ('Kingdom of David and Solomon', 'Hittites')),
    ((-1000,), 'Palistin', 'Palistin', PALISTIN_1000, ('Hittites', 'Kingdom of David and Solomon')),
    ((-1000,), 'Carchemish', 'Carchemish', CARCHEMISH_1000, ('Hittites', 'Kingdom of David and Solomon', 'Arameans', 'Urartu')),
    ((-1000,), 'Melid', 'Kammanu', MELID_1000, ('Hittites', 'Urartu')),
    ((-1000,), 'Arameans', 'Arameans', ARAMEANS_1000, ('Kingdom of David and Solomon', 'Hittites')),
    ((-1000,), 'Arameans', 'Arameans', ARAMEANS_1000_2, ('Urartu', 'Assyria', 'Kingdom of David and Solomon', 'Hittites')),
    ((-1000,), 'Nairi', 'Nairi', NAIRI_1000, ('Urartu',)),
    ((-1000,), 'Phrygians', 'Phrygians', PHRYGIANS_1000, ('Hittites',)),
    ((-1000,), 'Babylonia', 'Babylonia', SEALAND_1500, ('Arameans', 'Arabian pastoral nomads')),
    ((-1000,), 'Elam', 'Elam', ELAM_1500, ('Babylonia', 'state societies and Aramaean kingdoms', 'Arameans')),
    ((-1000,), None, None, NOBODY_1000, ('Arameans',)),
    ((-1000,), None, None, ALL, ('Kingdom of David and Solomon',)),
    ((-1000,), None, None, ALL, ('Hittites',)),
    ((-1000,), None, None, ALL, ('Urartu',)),
    ((-1000,), None, None, ALL, ('state societies and Aramaean kingdoms',)),
    ((-1000,), None, None, Less([WORLD, PHRYGIANS_1000]), ('Phrygians',)),
    ((-1000,), 'Greeks', 'Greek_Dark_Ages', ALL, ('Greek city-states',)),
    ((-1000,), None, None, NOBODY_1500_3, ('Elam',)),
    ((-700,), 'Judah', 'Kingdom_of_Judah', JUDAH_700, ('Kingdom of David and Solomon',)),
    ((-700,), 'Philistines', 'Philistines', PHILISTINES_700, ('Kingdom of David and Solomon', 'state societies and Aramaean kingdoms')),
    ((-700,), 'Phoenicia', 'Phoenicia', PHOENICIA_700, ('Kingdom of David and Solomon', 'Hittites')),
    ((-700,), 'Ammon', 'Ammon', AMMON_700, ('Kingdom of David and Solomon',)),
    ((-700,), 'Moab', 'Moab', MOAB_700, ('Kingdom of David and Solomon',)),
    ((-700,), 'Edom', 'Edom', EDOM_700, ('Kingdom of David and Solomon', 'Arameans')),
    ((-700,), 'Que', 'Quwê', QUE_700, ('Hittites',)),
    ((-700,), 'Tabal', 'Tabal_(region)', TABAL_700, ('Hittites',)),
    ((-700,), 'Phrygia', 'Phrygia', PHRYGIA_700, ('Phrygians', 'Hittites')),
    ((-700,), 'Lydia', 'Lydia', LYDIA_700, ('Phrygians',)),
    ((-700,), 'Assyrian Empire', 'Neo-Assyrian_Empire', ASSYRIAN_EMPIRE_700, ('Kingdom of David and Solomon', 'Hittites', 'Urartu', 'Arameans', 'Assyria')),
    ((-700,), 'Babylonia', 'Babylonia', SEALAND_1500, ('Arameans', 'Arabian pastoral nomads')),
    ((-700,), 'Elam', 'Elam', ELAM_1500, ('Babylonia', 'state societies and Aramaean kingdoms', 'Arameans')),
    ((-700,), 'Medes', 'Medes', MEDES_700, ('state societies and Aramaean kingdoms',)),
    ((-700,), 'Saba', 'Sheba', SABA_700, ('Arabian pastoral nomads',)),
    ((-700,), 'Assyrian Empire', 'Neo-Assyrian_Empire', ALL, ('Assyria',)),
    ((-700,), None, None, ALL, ('Kingdom of David and Solomon',)),
    ((-700,), None, None, ALL, ('Hittites',)),
    ((-700,), None, None, ALL, ('Phrygians',)),
    ((-700,), None, None, ALL, ('Arameans',)),
    ((-700,), None, None, ALL, ('state societies and Aramaean kingdoms',)),
    ((-700,), None, None, NOBODY_1500_3, ('Elam',)),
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
        part, left = split(near, shape) if near else ([], [])
        if not part:
            out.append(f)
            continue
        gained.append(part)
        rest = [p for p in ps if p not in near] + left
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


def moved(shape, push):
    return [[[[x + push, y + push] for x, y in ring] for ring in poly] for poly in shape]


def split(near, shape):
    """What a shape takes from some polygons, and what it leaves. A cut that runs into a corner of a very large outline can
    drop a ring; then the shape is moved by a few metres and tried again."""
    for push in (0, 0.0007, -0.0007, 0.0019):
        cut = moved(shape, push) if push else shape
        part, left = both(near, cut), minus(near, cut)
        if abs(size(part) + size(left) - size(near)) < 0.02 + size(near) / 1e5:
            break
    return part, left


def glue(a, b):
    """a and b together. Where two hand-drawn lines nearly run along each other, join can drop a ring. Then b is moved by a
    few metres and joined again, and if that fails too the two stay apart, with a line between them."""
    for push in (0, 0.0007, -0.0007, 0.0019):
        c = moved(b, push) if push else b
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
    """Do they share a stretch of border? Two corners in common, or two corners of one on the other's edge."""
    ends = {(round(x[0], 3), round(x[1], 3)) for x in p[0]}
    if sum((round(x[0], 3), round(x[1], 3)) in ends for q in shape for x in q[0]) > 1:
        return True

    def on(x, ring):
        for a, b in zip(ring, ring[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]
            long = dx * dx + dy * dy
            t = ((x[0] - a[0]) * dx + (x[1] - a[1]) * dy) / long if long else 0
            if 0 <= t <= 1 and abs(a[0] + t * dx - x[0]) + abs(a[1] + t * dy - x[1]) < 1e-3:
                return True
        return False
    return any(sum(on(x, p[0]) for x in q[0][:-1]) > 1 or sum(on(x, q[0]) for x in p[0][:-1]) > 1 for q in shape)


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
    'Pskov': (28.4, 57.8, {1600: MUSCOVY, 1650: MUSCOVY, 1715: MUSCOVY, 1740: 'Russian Empire'}),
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
    'Riga (from 1721)': (24.5, 56.8, {1740: 'Russian Empire', 1765: 'Russian Empire', 1785: 'Russian Empire'}),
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
    'Baghdad': (44.4, 33.3, {-100: 'Parthian Empire', 300: 'Sasanian Empire', 400: 'Sasanian Empire', 700: 'Umayyad Caliphate', 1100: 'Seljuk Empire', 1200: 'Abbasid Caliphate'}),
    'Isfahan': (51.67, 32.65, {-100: 'Parthian Empire', 300: 'Sasanian Empire', 700: 'Umayyad Caliphate', 1200: 'Jibal (contested)'}),
    'Shiraz': (52.5, 29.6, {300: 'Sasanian Empire', 700: 'Umayyad Caliphate', 1200: 'Salghurids'}),
    'Tabriz': (46.3, 38.07, {700: 'Umayyad Caliphate', 1100: 'Seljuk Empire', 1200: 'Eldiguzids'}),
    'Nishapur': (58.8, 36.2, {300: 'Sasanian Empire', 700: 'Umayyad Caliphate', 1100: 'Seljuk Empire', 1200: 'Ghurid Sultanate'}),
    'Mosul': (43.1, 36.35, {-100: 'Parthian Empire', 700: 'Umayyad Caliphate', 1200: 'Zengids of Mosul'}),
    'Cairo': (31.25, 30.05, {-400: 'Egypt', 900: 'Tulunids', 1100: 'Fatimid Caliphate', 1200: 'Ayyubid Sultanate'}),
    'Damascus': (36.3, 33.5, {-100: 'Seleucid Kingdom', 900: 'Tulunids', 1100: 'Seljuk Empire', 1200: 'Ayyubid Sultanate'}),
    'Jerusalem (to 1200)': (35.2, 31.8, {-100: 'Hasmonean Kingdom', 1100: 'Kingdom of Jerusalem', 1200: 'Ayyubid Sultanate'}),
    'Mecca': (39.8, 21.4, {700: 'Umayyad Caliphate', 1200: 'Ayyubid Sultanate'}),
    'Konya': (32.5, 37.87, {1100: 'Sultanate of Rum', 1200: 'Sultanate of Rum'}), 'Sivas': (37.0, 39.75, {1100: 'Danishmendids', 1200: 'Sultanate of Rum'}),
    'Ani': (43.57, 40.5, {1100: 'Seljuk Empire', 1200: 'Georgia'}), 'Gurganj': (59.15, 42.3, {1200: 'Khwarazmian Empire'}),
    'Kabul': (69.2, 34.5, {-100: 'Indo-Greek Kingdom', 1100: 'Ghaznavid Emirate', 1200: 'Ghurid Sultanate'}), 'Multan (1200)': (71.4, 30.1, {1200: 'Ghurid Sultanate'}),
    'Bari': (16.6, 41.0, {1100: 'Duchy of Apulia and Calabria', 1200: 'Kingdom of Sicily'}), 'Milan': (9.2, 45.5, {900: 'Kingdom of Italy'}), 'Aachen': (6.1, 50.8, {900: 'Lotharingia'}),
    'Preslav': (26.8, 43.15, {1100: 'Byzantine Empire', 1200: 'Bulgar Khanate'}), 'Beijing': (116.4, 39.9, {700: 'Tang Empire', 1200: 'Jurchen Jin', 1400: 'Ming Empire'}),
    'Benin City': (5.6, 6.3, {1715: 'Benin', 1880: 'Benin', 1765: 'Benin', 1857: 'Benin'}),
})
# 29 December 2026: one line for each reading that was mended that day.
CITIES.update({
    'Santiago (1600)': (-70.65, -33.45, {1600: 'Viceroyalty of Peru'}),
    'Asuncion': (-57.63, -25.28, {1600: 'Viceroyalty of Peru'}),
    'Potosi': (-65.75, -19.58, {1600: 'Viceroyalty of Peru', 1650: 'Viceroyalty of Peru', 1700: 'Viceroyalty of Peru', 1715: 'Viceroyalty of Peru', 1740: 'Viceroyalty of Peru'}),
    'Sucre': (-65.26, -19.04, {1600: 'Viceroyalty of Peru', 1700: 'Viceroyalty of Peru', 1740: 'Viceroyalty of Peru'}),
    'Cartagena': (-75.45, 10.3, {1600: 'Viceroyalty of Peru'}),
    'Recife': (-35.1, -8.05, {1600: 'Portuguese Brazil', 1650: 'Portuguese Brazil'}),
    'Salvador': (-38.45, -12.8, {1600: 'Portuguese Brazil'}),
    'Temuco': (-72.6, -38.7, {1600: 'Mapuche', 1700: 'Mapuche', 1800: 'Mapuche', 1857: 'Mapuche', 1880: 'Chile'}),
    'Marrakesh': (-7.99, 31.63, {1530: 'Saadi Sultanate', 1600: 'Saadi Sultanate'}),
    'Fez': (-5.0, 34.03, {1530: 'Watassid Morocco', 1600: 'Saadi Sultanate'}),
    'Tunis': (10.1, 36.75, {1530: 'Hafsid Caliphate', 1600: 'Ottoman Empire'}),
    'Timbuktu': (-3.0, 16.77, {1530: 'Songhai', 1600: 'Pashalik of Timbuktu', 1945: 'French Sudan', 1960: 'Mali'}),
    'Tabriz': (46.29, 38.07, {1000: 'Rawwadids', 1530: 'Safavid Empire', 1650: 'Safavid Empire', 1700: 'Safavid Empire'}),
    'Baghdad (1530)': (44.37, 33.31, {1530: 'Safavid Empire', 1600: 'Ottoman Empire', 1930: 'Iraq (GB)', 1938: 'Iraq'}),
    'Samarkand': (66.98, 39.65, {1492: 'Timurid Emirates', 1500: 'Timurid Emirates', 1530: 'Khanate of Bukhara', 1600: 'Khanate of Bukhara', 1700: 'Khanate of Bukhara', 1740: 'Khanate of Bukhara', 1815: 'Emirate of Bukhara', 1857: 'Emirate of Bukhara', 1871: 'Russian Empire', 1920: 'Soviet Russia'}),
    'Khiva': (60.36, 41.38, {1530: 'Khiva Khanate', 1740: 'Khiva Khanate', 1840: 'Khiva Khanate'}),
    'Kokand': (70.94, 40.53, {1815: 'Kokand Khanate', 1857: 'Kokand Khanate'}),
    'Kazan': (49.12, 55.79, {1530: 'Kazan Khanate', 1600: 'Tsardom of Muscovy', 1740: 'Russian Empire', 1920: 'Soviet Russia'}),
    'Astrakhan': (48.03, 46.35, {1530: 'Astrakhan Khanate'}),
    'Urumqi': (87.6, 43.8, {1650: 'Dzungar Khanate', 1740: 'Dzungar Khanate', 1765: 'Qing Empire'}),
    'Herat': (62.2, 34.35, {1840: 'Herat', 1857: 'Herat', 1871: 'Afghanistan'}),
    'Delhi (1765)': (77.21, 28.61, {1765: 'Mughal Empire'}),
    'Dublin': (-6.4, 53.35, {1920: 'United Kingdom of Great Britain and Ireland', 1930: 'Ireland', 1938: 'Ireland'}),
    'Belfast': (-6.0, 54.6, {1930: 'United Kingdom of Great Britain and Ireland'}),
    'Albany': (-73.76, 42.65, {1650: 'New Amsterdam', 1700: 'New York'}),
    'Santa Fe': (-105.94, 35.69, {1840: 'Mexico'}),
    'Austin': (-97.74, 30.27, {1840: 'Republic of Texas'}),
    'Hanoi': (105.85, 21.03, {1920: 'Tonkin', 1930: 'Tonkin', 1960: 'North Vietnam'}),
    'Hue': (107.55, 16.4, {1920: 'Annam', 1960: 'South Vietnam'}),
    'Beijing (1938)': (116.4, 39.9, {1938: 'Japanese-occupied China', 1945: 'China'}),
    'Chongqing': (106.55, 29.56, {1938: 'China'}),
    'Lhasa': (91.13, 29.65, {900: 'Tibet', 1938: 'Tibet', 1960: 'China'}),
    'Aksum': (38.72, 14.13, {-500: "D'mt", -300: 'Pre-Aksumite towns', -1: 'Axum', 1200: 'Zagwe kingdom'}),
    'Meroe': (33.75, 16.94, {300: 'Meroe', 400: 'Noba', 500: 'Noba', 1300: 'Alwa'}),
    'Gao': (-0.04, 16.27, {900: 'Gao', 1200: 'Gao'}),
    'Jerusalem (300 BC)': (35.22, 31.78, {-300: 'Ptolemaic Kingdom'}),
    'Antioch': (36.16, 36.2, {-300: 'Seleucid Kingdom'}),
    'Ephesus': (27.5, 37.94, {-300: 'Kingdom of Lysimachus'}),
    'Kabul (more years)': (69.17, 34.53, {-300: 'Mauryan Empire', 100: 'Kushan Empire', 200: 'Kushan Empire', 500: 'Hephthalites', 600: 'Nezak Huns', 800: 'Turk Shahis'}),
    'Mecca (before Islam)': (39.83, 21.42, {-200: 'Arabs', -1: 'Arabs', 300: 'Arabs'}),
    'Tbilisi': (44.8, 41.75, {800: 'Abbasid Caliphate', 900: 'Emirate of Tbilisi', 1000: 'Kingdom of Georgia'}),
    'Mtskheta': (44.72, 41.85, {-1: 'Kingdom of Iberia', 300: 'Kingdom of Iberia'}),
    'Konya (1300)': (32.48, 37.87, {1279: 'Sultanate of Rum', 1300: 'Sultanate of Rum'}),
    'Bagan': (94.9, 21.17, {-200: 'Pyu city-states', 1000: 'Kingdom of Pagan', 1100: 'Kingdom of Pagan', 1200: 'Kingdom of Pagan', 1279: 'Pagan'}),
    'Ava': (95.98, 21.85, {1400: 'Ava'}),
    'Pegu': (96.48, 17.33, {1400: 'Pegu', 1492: 'Pegu'}),
    'Trowulan': (112.38, -7.55, {1300: 'Majapahit', 1400: 'Majapahit'}),
    'Palembang': (104.6, -2.99, {1300: 'Srivijaya Empire', 1400: 'Majapahit'}),
    'Cusco': (-71.97, -13.52, {1100: 'Huari Empire', 1200: 'Andean states and chiefdoms'}),
    'Teotihuacan': (-98.84, 19.69, {-300: 'Cuicuilco', -100: 'Teotihuacan', 600: 'Teotihuacan', 700: 'Epiclassic city-states'}),
    'Cahokia': (-90.06, 38.66, {1100: 'Mississippian culture', 1200: 'Mississippian culture', 1279: 'Mississippian culture', 1300: 'Mississippian culture'}),
    'Kashgar (700)': (75.99, 39.47, {700: 'Tang Empire'}),
})

# The same day, from the traveler's list.
CITIES.update({
    'Chiang Mai': (98.98, 18.79, {1100: 'Haripunjaya', 1200: 'Haripunjaya', 1279: 'Haripunjaya', 1300: 'Lan Na', 1400: 'Lan Na'}),
    'Kathmandu': (85.32, 27.7, {1000: 'Nepal', 1300: 'Nepal', 1400: 'Nepal'}),
    'Bandung': (107.6, -6.9, {1200: 'Srivijaya Empire', 1300: 'Sunda Kingdom', 1400: 'Sunda Kingdom', 1500: 'Sunda Kingdom'}),
    'Castro': (-73.85, -42.55, {1600: 'Viceroyalty of Peru', 1820: 'Viceroyalty of Peru', 1840: 'Chile'}),
    'Mendoza': (-68.84, -32.89, {1600: 'Viceroyalty of Peru', 1740: 'Viceroyalty of Peru'}),
    'Santa Cruz de la Sierra': (-63.18, -17.78, {1600: 'Viceroyalty of Peru', 1740: 'Viceroyalty of Peru'}),
    'Tucuman': (-65.2, -26.82, {1700: 'Viceroyalty of Peru', 1740: 'Viceroyalty of Peru'}),
    'Osorno': (-73.13, -40.57, {1600: 'Mapuche', 1650: 'Mapuche', 1785: 'Mapuche', 1800: 'Viceroyalty of Peru'}),
    'Moundville': (-87.63, 33.0, {1200: 'Mississippian culture', 1400: 'Mississippian culture'}),
    'Spiro': (-94.57, 35.31, {1200: 'Mississippian culture', 1400: 'Mississippian culture'}),
    'Emerald Mound': (-91.25, 31.63, {1300: 'Mississippian culture', 1400: 'Mississippian culture'}),
    'Bukhara': (64.42, 39.77, {1740: 'Khanate of Bukhara', 1785: 'Emirate of Bukhara', 1810: 'Emirate of Bukhara', 1857: 'Emirate of Bukhara'}),
    'Kandahar': (65.7, 31.61, {1530: 'Mughal Empire', 1600: 'Mughal Empire', 1650: 'Safavid Empire'}),
    'Leh': (77.58, 34.16, {1530: 'Ladakh', 1700: 'Ladakh', 1820: 'Ladakh', 1849: 'Jammu and Kashmir'}),
    'Almaty': (76.9, 43.24, {1700: 'Dzungar Khanate', 1740: 'Dzungar Khanate'}),
    'Dali': (100.27, 25.6, {900: 'Nan Chao', 1000: 'Dali Kingdom', 1200: 'Dali Kingdom'}),
    'Kazan (1500)': (49.12, 55.79, {1492: 'Kazan Khanate', 1500: 'Kazan Khanate'}),
    'Wuhan': (114.3, 30.59, {1938: 'China'}), 'Nanjing': (118.8, 32.06, {1938: 'Japanese-occupied China'}),
    'Tyre (300 BC)': (35.24, 33.27, {-300: 'Demetrius'}),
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
