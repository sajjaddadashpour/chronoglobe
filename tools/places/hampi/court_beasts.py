"""Shapes for the festival court, used by sculptures.py: elephants and horses in their trappings, the lions of the throne, and long carved bands for the platform.

Paes: elephants covered with velvet and gold, with fringes and rich cloths of many colours, and with bells so that the earth resounds, on their heads painted faces of
giants and other great beasts; horses with silk trappings, roses and flowers, and crests on their heads; a throne with lions of gold. The bands follow what Longhurst lists on the platform:
soldiers, horses, elephants, camels, dancing-girls and hunting. No single carving was copied; every pattern and colour is ours.
"""
from types import SimpleNamespace

import numpy as np
from sculpt import chain, egg, join, mirror, moved, ridges

SKIN, PINK, TUSK, DARK = (96, 88, 84), (168, 124, 110), (232, 220, 192), (34, 28, 26)
CRIMSON, GREEN, GOLD, WHITE, BLUE = (150, 24, 34), (28, 92, 62), (214, 160, 58), (236, 228, 208), (38, 62, 120)
STONE = (142, 130, 116)


def hung(G, z):
    """The same place, but never lower than z: a shape asked here goes straight down below it, as cloth hangs."""
    return SimpleNamespace(x=G.x, y=G.y, z=np.maximum(G.z, z), shape=getattr(G, 'shape', None))


def tusker(salute=False, main=CRIMSON, edge=GREEN):
    """An elephant about 2.8 metres at the shoulder, with cloth, bells and painted brow."""
    def f(G):
        M = mirror(G)
        skin = .0022 * ridges(G.x * .5 + G.z + .02 * np.sin(G.y * 9 + G.x * 5), .070) + .003 * np.sin(G.y * 60 + 14 * np.sin(G.z * 9))
        belly = lambda G: join(join(egg(G, (-.15, 0, 1.92), (1.30, .78, .82)), egg(G, (.55, 0, 2.02), (.72, .66, .74)), .3), egg(G, (-.95, 0, 1.85), (.66, .68, .78)), .25)  # noqa: E731
        trunk, drape = belly(G), belly(hung(G, 1.80))
        fore = chain(M, [(.72, .40, 1.75, .34), (.76, .42, 1.05, .245), (.74, .42, .55, .205), (.78, .42, .14, .235)], .95, k=.10)
        hind = chain(M, [(-1.02, .38, 1.70, .42), (-.90, .42, 1.02, .28), (-1.10, .42, .58, .205), (-1.02, .42, .14, .235)], .92, k=.10)
        sole = np.minimum(egg(M, (.80, .42, .07), (.27, .245, .10)), egg(M, (-1.00, .42, .07), (.27, .245, .10)))
        nail = np.minimum.reduce([egg(M, (x + .245 * np.cos(a), .42 + .225 * np.sin(a), .075), (.045, .050, .055)) for x in (.80, -1.00) for a in (-.75, 0, .75)])
        skull = join(egg(G, (1.36, 0, 2.38), (.44, .42, .50)), egg(M, (1.33, .17, 2.72), (.28, .21, .22)), .12)
        cheek = join(skull, egg(M, (1.50, .26, 2.06), (.26, .17, .24)), .12)
        way = [(1.66, 0, 2.22, .25), (1.92, 0, 1.86, .200), (2.02, 0, 1.40, .160), (1.98, 0, .92, .125), (2.00, 0, .52, .098), (2.18, 0, .34, .080), (2.32, 0, .44, .066)]
        if salute:
            way = [(1.66, 0, 2.26, .25), (1.96, 0, 2.10, .205), (2.28, 0, 2.06, .170), (2.56, 0, 2.28, .138), (2.60, 0, 2.66, .110), (2.44, 0, 2.94, .086), (2.28, 0, 2.98, .066)]
        nose = chain(G, way, 1., k=.07) + .009 * np.sin((G.z if not salute else G.x + G.z) * 62)
        lip = chain(G, [(1.56, 0, 1.94, .12), (1.72, 0, 1.72, .07), (1.80, 0, 1.68, .03)], .8)
        flap = egg(moved(M, (1.12, .56, 2.20), yaw=-24, roll=10), (0, 0, 0), (.44, .050, .52)) + .012 * np.sin(np.hypot(G.x - 1.3, G.z - 2.5) * 30)
        tusk = chain(M, [(1.68, .205, 2.00, .072), (1.94, .27, 1.74, .062), (2.24, .29, 1.68, .050), (2.48, .25, 1.78, .018)])
        ring = np.maximum(chain(M, [(1.94, .27, 1.74, .078), (2.02, .275, 1.72, .076)]), -1)
        eye = egg(M, (1.655, .325, 2.30), (.040, .022, .030))
        lash = np.abs(egg(M, (1.65, .318, 2.30), (.072, .032, .058))) - .008
        tail = chain(G, [(-1.60, 0, 2.10, .07), (-1.76, 0, 1.60, .045), (-1.76, 0, 1.10, .035), (-1.74, 0, .84, .060), (-1.74, 0, .66, .020)])
        hang = .96 + .05 * np.abs(np.sin(G.x * 7.5))
        over = np.maximum(np.maximum(np.abs(drape - .035) - .020, np.abs(G.x + .16) - .98), hang - G.z) + .010 * np.sin(G.x * 24) * np.clip(1.9 - G.z, 0, 1)
        stripe = lambda a, b: np.maximum(over - .006, np.maximum(a - G.z, G.z - b))  # noqa: E731
        hem, line = np.maximum(over - .008, G.z - hang - .085), stripe(1.34, 1.40)
        side = np.maximum(over - .008, .80 - np.abs(G.x + .16))
        roses = np.maximum(over - .016, np.hypot(np.mod(G.x + .16, .34) - .17, np.mod(G.z - 1.49, .34) - .17) - .075) + 1e3 * ((G.z < 1.46) | (np.abs(G.x + .16) > .76))
        breast = np.maximum(np.abs(join(trunk, cheek, .1) - .030) - .022, np.abs((G.x - 1.02) * .92 + (G.z - 1.9) * .10) - .060) + 1e3 * (G.z > 2.55)
        bells = np.minimum.reduce([egg(M, (1.03 + .06 * np.cos(a), .72 * np.sin(a), 1.94 - .74 * np.cos(a)), (.060, .060, .075)) for a in (0, .42, .84, 1.26)])
        bell = np.minimum(bells, egg(M, (-.16, .86, .92), (.085, .07, .11)))
        cap = np.maximum(np.abs(cheek - .016) - .016, (2.46 - G.z) - .55 * np.clip(G.x - 1.52, 0, 1) + .30 * np.abs(G.y)) + 1e3 * (G.x < 1.12)
        trim = np.maximum(cap - .005, (G.z - 2.53) + .55 * np.clip(G.x - 1.52, 0, 1) - .30 * np.abs(G.y))
        boss = egg(G, (1.80, 0, 2.50), (.05, .085, .085))
        paint = np.maximum(np.abs(np.minimum(nose, cheek) + .002) - .006, np.abs(np.abs(G.y) - .11 - .03 * np.sin(G.z * 17)) - .018) + 1e3 * (G.x < 1.6) + 1e3 * (G.z < 1.45)
        anklet = np.maximum(np.abs(np.minimum(fore, hind) - .012) - .020, np.abs(G.z - .42) - .035)
        pad = np.maximum(np.maximum(np.abs(G.x + .2) - .62, np.abs(G.y) - .50), np.abs(G.z - 2.82) - .075) - .03
        girth = np.maximum(np.abs(drape - .062) - .012, np.minimum(np.abs(G.x + .62), np.abs(G.x - .26)) - .045) + 1e3 * ((G.z > 2.8) | (G.z < 1.02))
        return [(trunk - skin, SKIN, .2), (fore - skin, SKIN, .15), (hind - skin, SKIN, .15), (sole, SKIN, .05), (nail, (150, 136, 118), .01), (cheek - skin * .6, SKIN, .15), (nose, SKIN, .12), (lip, SKIN, .05), (flap, PINK if False else (112, 98, 92), .03), (tusk, TUSK, .01), (ring, GOLD, .004), (eye, DARK, .004), (lash, WHITE, .003), (tail, SKIN, .04),
                (over, main, .004), (hem, GOLD, .003), (line, GOLD, .003), (side, edge, .003), (roses, GOLD, .003), (breast, edge, .004), (bell, GOLD, .004), (cap, main, .004), (trim, GOLD, .003), (boss, GOLD, .004), (paint, WHITE, .002), (anklet, GOLD, .004), (pad, edge, .006), (girth, GOLD, .004)]
    return f


def charger(coat=(196, 186, 170), dark=(70, 60, 56), main=CRIMSON, edge=GOLD):
    """A horse for the parade: silk from neck to tail, strings of flowers, a crest on the head."""
    def f(G):
        M = mirror(G)
        belly = lambda G: join(join(egg(G, (.36, 0, 1.06), (.36, .215, .29)), egg(G, (-.12, 0, 1.05), (.54, .225, .265)), .12), egg(G, (-.50, 0, 1.11), (.34, .235, .275)), .12)  # noqa: E731
        trunk, drape = belly(G), belly(hung(G, 1.06))
        fore = chain(M, [(.44, .125, .96, .135), (.46, .135, .66, .066), (.45, .135, .50, .060), (.45, .135, .26, .038), (.47, .135, .13, .046), (.50, .135, .07, .044)], .9, k=.04)
        hind = chain(M, [(-.56, .130, 1.02, .185), (-.50, .140, .74, .095), (-.68, .140, .53, .062), (-.66, .140, .27, .040), (-.63, .140, .13, .048), (-.60, .140, .07, .046)], .85, k=.04)
        hoof = np.minimum(np.maximum(chain(M, [(.515, .135, .075, .052), (.535, .135, .01, .064)]), -G.z), np.maximum(chain(M, [(-.585, .140, .075, .054), (-.565, .140, .01, .066)]), -G.z))
        neck = chain(G, [(.46, 0, 1.18, .215), (.68, 0, 1.44, .150), (.80, 0, 1.70, .108), (.85, 0, 1.80, .098)], .58, k=.08)
        jaw = egg(G, (.95, 0, 1.69), (.120, .062, .100))
        head = join(join(chain(G, [(.86, 0, 1.79, .098), (1.04, 0, 1.64, .078), (1.22, 0, 1.44, .052)], .72, k=.05), jaw, .04), egg(G, (1.235, 0, 1.415), (.056, .048, .050)), .03)
        ear = egg(moved(M, (.845, .050, 1.925), pitch=10, roll=-8), (0, 0, 0), (.022, .018, .070))
        eye = egg(M, (.985, .064, 1.735), (.021, .011, .016))
        nose = egg(M, (1.262, .027, 1.435), (.014, .010, .012))
        mane = chain(G, [(.40, 0, 1.38, .040), (.56, 0, 1.60, .046), (.70, 0, 1.82, .042), (.84, 0, 1.90, .030)], .5) - .010 * ridges(G.x + G.z, .04)
        tail = chain(G, [(-.80, 0, 1.28, .042), (-.94, 0, 1.12, .060), (-.98, 0, .80, .078), (-.95, 0, .44, .030)]) - .008 * ridges(G.y + G.x * .3, .028)
        low = .62 + .03 * np.abs(np.sin(G.x * 13)) + .10 * np.clip(np.abs(G.x) - .45, 0, 1)
        silk = np.maximum(np.maximum(np.abs(drape - .040) - .012, G.x - .80), low - G.z) + .006 * np.sin(G.x * 34) * np.clip(1.1 - G.z, 0, 1) + 1e3 * (G.x < -.80)
        throat = np.maximum(np.maximum(np.abs(join(neck, trunk, .08) - .016) - .010, .98 - G.z), (G.z - 1.62)) + 1e3 * (G.x < .28)
        hem = np.maximum(silk - .005, G.z - low - .055)
        band = np.maximum(silk - .005, np.abs(G.z - .86) - .016)
        rose = np.maximum(silk - .009, np.hypot(np.mod(G.x, .20) - .10, np.mod(G.z - .92, .20) - .10) - .042) + 1e3 * (G.z < .92)
        line = lambda x, z, a, b, w: np.maximum(np.abs(head - .006) - .008, np.abs((G.x - x) * a + (G.z - z) * b) - w)  # noqa: E731
        strap = np.minimum(line(1.14, 1.52, .76, -.65, .012), line(.94, 1.73, .76, -.65, .012))
        petals = np.minimum.reduce([egg(M, (.70 - .16 * np.cos(a), .185 * np.sin(a), 1.20 - .17 * np.cos(a) + .10 * np.sin(a)), (.036, .036, .036)) for a in np.linspace(0, 2.4, 9)])
        seat = np.maximum(np.abs(trunk - .048) - .026, np.abs(G.x + .06) - .26) + 1e3 * (G.z < 1.14)
        crest = np.minimum.reduce([chain(moved(G, (.86, 0, 1.90), roll=r), [(0, 0, 0, .018), (-.05, 0, .15, .034), (-.16, 0, .27, .030), (-.25, 0, .26, .010)]) for r in (-22, 0, 22)]) - .003 * ridges(G.z + G.x, .018)
        tuft = egg(G, (.90, 0, 1.90), (.040, .040, .046))
        return [(trunk, coat, .06), (fore, coat, .07), (hind, coat, .08), (hoof, (66, 56, 48), .012), (neck, coat, .10), (head, coat, .05), (ear, coat, .02), (eye, DARK, .003), (nose, DARK, .004), (mane, dark, .01), (tail, dark, .03), (silk, main, .004), (throat, main, .004), (hem, edge, .003), (band, edge, .003), (rose, edge, .002), (strap, edge, .002), (petals, (232, 148, 46), .004), (seat, GREEN, .006), (crest, WHITE, .004), (tuft, GOLD, .004)]
    return f


def hare(G):
    """The hare of the legend: it has stopped, turned and risen on its hind legs."""
    M = mirror(G)
    fur = .0016 * np.sin(G.z * 160 + 5 * np.sin(G.x * 60) + 4 * np.sin(G.y * 70))
    body = join(chain(G, [(-.07, 0, .085, .078), (-.035, 0, .16, .072), (.02, 0, .245, .052)], 1., k=.05), egg(M, (-.07, .055, .075), (.075, .036, .062)), .03)
    head = join(egg(G, (.052, 0, .315), (.052, .032, .036)), egg(G, (.092, 0, .300), (.026, .020, .020)), .02)
    ears = chain(M, [(.028, .014, .345, .012), (-.004, .024, .405, .015), (-.030, .030, .455, .006)], .5, k=.01)
    legs = join(chain(M, [(.035, .030, .225, .018), (.085, .032, .185, .012), (.105, .030, .205, .011)], 1., k=.012), chain(M, [(-.07, .058, .030, .020), (.045, .056, .016, .013)], 1., k=.012), .01)
    tail = egg(G, (-.150, 0, .075), (.024, .020, .024))
    eye = egg(M, (.060, .029, .324), (.0075, .005, .0075))
    chest = egg(G, (.052, 0, .205), (.030, .034, .050))
    return [(join(join(body, head, .03), ears, .012) + fur, (150, 112, 74), .02), (legs + fur, (162, 124, 84), .02), (chest, (222, 206, 178), .03), (tail, (232, 220, 196), .01), (eye, DARK, .002)]


def throne_lion(G):
    """One of the golden lions that carry the throne: seated, mane in rows, paw raised."""
    M = mirror(G)
    mane = .012 * ridges(np.hypot(G.y, G.z - .62) + .02 * np.sin(np.arctan2(G.y, G.z - .62) * 11), .042)
    trunk = join(egg(G, (-.10, 0, .26), (.24, .17, .24)), egg(G, (.08, 0, .44), (.16, .145, .24)), .1)
    ruff = egg(G, (.10, 0, .62), (.17, .20, .22)) - mane
    head = join(egg(G, (.20, 0, .68), (.13, .115, .12)), egg(G, (.315, 0, .635), (.075, .070, .055)), .03)
    jaw = egg(G, (.30, 0, .575), (.065, .055, .020))
    eye = egg(M, (.292, .052, .712), (.022, .022, .018))
    brow = egg(M, (.285, .055, .745), (.030, .035, .014))
    ear = egg(M, (.14, .105, .79), (.030, .032, .046))
    legs = chain(M, [(.14, .095, .42, .075), (.20, .100, .22, .050), (.19, .100, .06, .046), (.27, .100, .04, .044)], 1., k=.03)
    back = chain(M, [(-.14, .14, .24, .135), (.02, .17, .12, .085), (-.06, .17, .04, .048), (.08, .17, .04, .042)], 1., k=.04)
    tail = chain(G, [(-.32, 0, .14, .030), (-.42, 0, .32, .026), (-.34, 0, .52, .026), (-.40, 0, .66, .044), (-.38, 0, .76, .014)])
    chest = np.maximum(np.abs(trunk - .008) - .010, np.abs(G.z - .46 - .5 * np.abs(G.y)) - .014)
    return [(np.minimum.reduce([join(join(join(trunk, np.minimum(legs, back), .03), ruff, .02), head, .02), jaw, eye, brow, ear, tail, chest]), GOLD, .004)]


# ---------- carved bands: about two metres long and a unit of .42 high, the stone behind them at x = 0, they run along y ----------
def man(G, y, step=0., arms=None, tall=.37, hat=.02):
    """A small man or woman of a band, seen from the side or front. arms: two lists of three points from the hip, in units of height."""
    at = lambda p, q, z: (p, y + q * tall, z * tall)  # noqa: E731
    d = join(chain(G, [(*at(.018, 0, .50), .026), (*at(.022, .01, .74), .030)], 1., k=.01), egg(G, at(.028, .02, .91), (.022, .020, .026)), .006)
    d = np.minimum(d, egg(G, at(.022, .0, .985), (.017, .020, .012 + hat)))
    for s in (-1, 1):
        d = join(d, chain(G, [(*at(.018 + .006 * s, .02 * s, .48), .020), (*at(.026, (.09 + step) * s + .03, .26), .014), (*at(.020, (.08 + step) * s, .04), .011), (*at(.024, (.08 + step) * s + .07, .03), .010)], 1., k=.008), .008)
    for a in arms or [[(.10, .60), (.17, .52)], [(-.09, .60), (-.12, .48)]]:
        d = join(d, chain(G, [(*at(.026, a[0][0] * .5, .76), .012), *[(*at(.032, q, z), .0095) for q, z in a]], 1., k=.006), .006)
    return np.minimum(d, np.maximum(np.abs(G.z - .49 * tall) - .012, np.hypot((G.x - .01) / .034, (G.y - y) / .036) - 1) * .5)


STEADY = lambda G: np.maximum(np.maximum(np.abs(G.y) - .995, np.abs(G.x + .008) - .014), np.abs(G.z - .210) - .206)  # noqa: E731


def steed(G, y, s=1., rider=True):
    g = moved(G, (0, y, 0))
    d = join(egg(g, (.020, -.055, .190), (.036, .075, .048)), egg(g, (.022, .050, .195), (.036, .060, .050)), .03)
    for a, b, c in ((-.10, -.13, -.11), (-.07, -.05, -.06), (.07, .10, .06), (.09, .15, .13)):
        d = join(d, chain(g, [(.020, a, .17, .022), (.022, b, .10, .013), (.020, c, .025, .011), (.022, c + .02, .018, .011)], 1., k=.008), .010)
    d = join(d, chain(g, [(.022, .085, .215, .034), (.024, .130, .285, .024), (.026, .140, .300, .022)], 1., k=.02), .015)
    d = join(d, chain(g, [(.026, .140, .302, .021), (.028, .185, .262, .013), (.028, .192, .252, .012)], 1., k=.008), .008)
    d = np.minimum(d, chain(g, [(.018, -.120, .215, .012), (.018, -.158, .170, .015), (.018, -.155, .095, .006)]))
    d = np.minimum(d, np.maximum(np.abs(egg(g, (.022, -.01, .195), (.040, .055, .052))) - .006, np.abs(g.y) - .045))
    if rider:
        d = np.minimum(d, join(chain(g, [(.026, -.005, .245, .020), (.028, 0, .315, .022)]), egg(g, (.032, .004, .362), (.019, .018, .022)), .006))
        d = np.minimum(d, np.minimum(chain(g, [(.036, .0, .235, .015), (.046, .022, .17, .010)]), chain(g, [(.036, .01, .318, .010), (.044, .055, .290, .008), (.044, .080, .262, .007)])))
        d = np.minimum(d, chain(g, [(.036, -.05, .28, .004), (.036, .06, .405, .004)]))
    return d


def tusks(G, y):
    g = moved(G, (0, y, 0))
    d = join(egg(g, (.022, -.03, .215), (.050, .125, .088)), egg(g, (.022, -.11, .205), (.046, .065, .080)), .03)
    for a, b in ((-.145, .02), (-.095, 0), (.035, .02), (.080, 0)):
        d = join(d, chain(g, [(.022, a, .17, .034), (.024, a + b, .09, .027), (.022, a, .022, .030)], 1., k=.01), .012)
    d = join(d, egg(g, (.032, .115, .270), (.044, .055, .062)), .02)
    d = join(d, chain(g, [(.034, .155, .265, .030), (.036, .190, .190, .024), (.036, .190, .110, .018), (.036, .215, .070, .014), (.036, .235, .090, .010)], 1., k=.01), .012)
    d = np.minimum(d, np.minimum(egg(g, (.064, .075, .255), (.014, .035, .052)), chain(g, [(.060, .145, .225, .009), (.066, .195, .215, .004)])))
    d = np.minimum(d, np.maximum(np.abs(g.y + .03) - .058, np.abs(egg(g, (.022, -.03, .215), (.058, .133, .096))) - .008) + 1e3 * (g.z < .17))
    return np.minimum(d, join(chain(g, [(.026, .045, .315, .018), (.028, .05, .360, .019)]), egg(g, (.030, .055, .392), (.015, .014, .017)), .005))


def band(what):
    def f(G):
        rim = np.maximum(np.maximum(np.abs(G.y) - .995, np.abs(G.x - .008) - .020), np.minimum(np.abs(G.z - .018), np.abs(G.z - .402)) - .012)
        d = np.minimum(STEADY(G), rim)
        if what == 'elephants':
            d = np.minimum.reduce([d, tusks(G, -.72), tusks(G, -.14), tusks(G, .46), man(G, .84, .04, [[(.16, .70), (.18, .95)], [(-.10, .60), (-.12, .46)]])])
        if what == 'horses':
            d = np.minimum.reduce([d, steed(G, -.74), man(G, -.44, .05), steed(G, -.14), steed(G, .36, rider=False), man(G, .68, .05, [[(.14, .74), (.24, .80)], [(-.12, .62), (-.02, .55)]]), man(G, .88, .03)])
        if what == 'dancers':  # the dance with sticks
            for i in range(8):
                up = [[(.14, .92), (.20, 1.06)], [(-.13, .66), (-.22, .74)]] if i % 2 else [[(.14, .66), (.24, .74)], [(-.13, .90), (-.19, 1.06)]]
                y = -.875 + .25 * i
                d = np.minimum.reduce([d, man(G, y, .05 if i % 2 else .02, up, .355, .0), chain(G, [(.036, y + .05, .30 + .03 * (i % 2), .005), (.036, y + .15, .36 - .03 * (i % 2), .005)]), egg(G, (.024, y - .022, .345), (.016, .016, .016))])
        if what == 'hunt':
            d = np.minimum.reduce([d, man(G, -.80, .07, [[(.22, .74), (.36, .76)], [(-.06, .74), (.04, .80)]]), np.maximum(np.abs(np.hypot(G.y + .80 - .02, G.z - .285) - .130) - .005, np.abs(G.x - .032) - .006) + 1e3 * (G.y < -.72), man(G, -.50, .06, [[(.20, .80), (.30, .92)], [(-.12, .66), (-.20, .74)]])])
            for y in (-.10, .30, .72):  # deer that leap away
                g = moved(G, (0, y, 0), roll=0)
                b = join(egg(g, (.020, 0, .205), (.030, .095, .036)), chain(g, [(.022, .07, .215, .026), (.026, .115, .290, .015), (.028, .118, .305, .016), (.028, .155, .298, .009)], 1., k=.01), .015)
                for p in ([(-.075, .195, .024), (-.13, .13, .012), (-.175, .085, .007)], [(-.06, .19, .022), (-.10, .11, .012), (-.16, .055, .007)], [(.07, .19, .018), (.13, .155, .010), (.125, .105, .007)], [(.06, .19, .018), (.11, .13, .010), (.155, .11, .007)]):
                    b = join(b, chain(g, [(.022, a, z, r) for a, z, r in p], 1., k=.005), .008)
                b = np.minimum(b, np.minimum(chain(g, [(.030, .112, .315, .006), (.030, .085, .355, .005), (.030, .100, .395, .004)]), chain(g, [(.022, .122, .315, .006), (.022, .125, .365, .005), (.022, .150, .390, .004)])))
                d = np.minimum(d, b)
        if what == 'soldiers':
            for i in range(7):
                y = -.86 + .285 * i
                d = np.minimum.reduce([d, man(G, y, .055, [[(.17, .68), (.20, .72)], [(-.10, .66), (-.02, .60)]]), chain(G, [(.040, y + .070, .02, .005), (.040, y + .085, .405, .005)]), egg(G, (.046, y - .012, .215), (.014, .052, .056)), egg(G, (.058, y - .012, .215), (.010, .014, .014))])
        return [(d, STONE, .004)]
    return f


TALL = {
    'tusker': (tusker(), (-1.95, -1.15, -.01), (2.60, 1.15, 3.10), .0165, (30000, 1500)),
    'tusker-salute': (tusker(True, GREEN, CRIMSON), (-1.95, -1.15, -.01), (2.80, 1.15, 3.20), .0165, (30000, 1500)),
    'tusker-blue': (tusker(False, BLUE, CRIMSON), (-1.95, -1.15, -.01), (2.60, 1.15, 3.10), .0165, (24000, 1200)),
    'charger': (charger(), (-1.15, -.36, -.01), (1.36, .36, 2.25), .0092, (16000, 900)),
    'charger-bay': (charger((112, 66, 42), (36, 28, 26), GREEN), (-1.15, -.36, -.01), (1.36, .36, 2.25), .0092, (16000, 900)),
    'hare': (hare, (-.19, -.11, -.005), (.14, .11, .475), .0028, (5000, 500)),
    'throne-lion': (throne_lion, (-.50, -.32, -.01), (.44, .32, .88), .0058, (11000, 900)),
    **{'band-' + k: (band(k), (-.035, -1.02, -.02), (.12, 1.02, .45), .0050, (8000, 1100)) for k in ('elephants', 'horses', 'dancers', 'hunt', 'soldiers')},
}
