#!/usr/bin/env python3
"""The statues, capitals and animals of Petra, sculpted in code.

    python3 -m pip install numpy scikit-image fast-simplification embreex
    python3 tools/places/petra/sculptures.py [name ...]     # writes public/places/petra/sculptures.glb

The figures on the Treasury were broken long ago. Who they are follows Dalman (1908, pp. 145-150): Isis-Tyche with a horn of plenty,
six dancing Amazons with axes, two winged Victories, two riders beside the porch, eagles. Their faces, folds and exact poses are ours.
Nothing is scanned or copied from a photograph. x is the way a figure looks, y its left, z up, in metres.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', 'persepolis')]
from sculpt import Grid, box, carve, chain, egg, join, mirror, moved, near, ridges, turned, write  # noqa: E402
from sculptures import Shape, four  # noqa: E402  (the same way of joining parts; legs of animals)

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'petra', 'sculptures.glb')
S = (255, 255, 255)  # bare stone
FAWN, SHAG, HORN, DARK, SACK, ROPE = (196, 152, 104), (150, 106, 68), (62, 50, 42), (40, 32, 28), (206, 188, 152), (126, 92, 58)
RED, INDIGO, CREAM, GREY, BROWN, PALE = (150, 52, 42), (52, 66, 104), (226, 210, 178), (132, 124, 116), (92, 62, 44), (214, 204, 190)
folds = lambda G, k, s: k * ridges(np.arctan2(G.y, G.x + .02) * 1.0 + .10 * np.sin(G.z * 5), s, .8)


# ---------- people in stone ----------
def head(G, at, tilt=0, turn=0):
    g = moved(G, at, yaw=turn, pitch=tilt)
    m = mirror(g)
    d = join(egg(g, (.0, 0, .02), (.098, .078, .118)), egg(g, (.03, 0, -.055), (.062, .052, .062)), .03)
    d = join(d, chain(g, [(.092, 0, .035, .010), (.112, 0, -.012, .015)]), .014)
    d = join(d, egg(g, (.086, 0, -.052), (.016, .026, .010)), .010)
    d = np.maximum(d, -egg(m, (.092, .032, .028), (.014, .016, .009)) - .001)
    hair = egg(g, (-.024, 0, .045), (.108, .098, .112)) - .010 * ridges(np.arctan2(g.z - .02, g.y) + g.x * 3, .22)
    hair = np.maximum(hair, .055 - g.x * .2 - g.z * .5 - .035)
    return join(d, np.minimum(hair, egg(g, (-.115, 0, .02), (.05, .05, .045))), .01)


def limbs(G, a, b, c, r):
    """A limb with its joint: shoulder, elbow, hand."""
    return chain(G, [(*a, r), (*b, r * .80), (*c, r * .55)], k=.03)


def gown(G, z0, z1, foot, waist, lean=(0, 0), step=.0, swing=0., n=.33):
    """A long dress: wider below, in upright folds, blown to one side by swing."""
    t = np.clip((G.z - z0) / (z1 - z0), 0, 1)
    cx, cy = lean[0] * (1 - t) ** 1.4, lean[1] * (1 - t) ** 1.4 + swing * (1 - t) ** 2
    x, y = G.x - cx, G.y - cy
    r = waist + (foot - waist) * (1 - t) ** 1.25
    a = np.arctan2(y, x)
    k = .016 * (1 - t) + .006
    q = np.hypot(x / .86, y) - r - k * np.sin(a * 13 + 3 * np.sin(G.z * 3.1)) - k * .6 * np.sin(a * 29 + G.z * 4) - step * (1 - t) * np.cos(a) * .5
    return np.maximum(q * .72, np.maximum(z0 - G.z + .02 * np.sin(a * 9), G.z - z1))


def torso(G, z, wide=.17, bust=.0):
    m = mirror(G)
    d = join(egg(G, (0, 0, z), (.115, wide, .20)), egg(G, (0, 0, z - .24), (.10, wide * .80, .17)), .09)
    if bust:
        d = join(d, egg(m, (.060, .070, z + .02), (.060, .068, .070)), .06)
    d = d - .012 * ridges(G.y * 1.0 + .35 * np.abs(G.y) + .55 * (z + .2 - G.z), .052, .8) * near(G.z - z - .16, .06)  # the folds of a dress drawn over the breast
    return join(d, chain(G, [(0, 0, z + .13, .055), (.015, 0, z + .36, .048)]), .04)


def isis(G):
    body = join(torso(G, 1.30, .165, 1), gown(G, .0, 1.12, .27, .150, step=.03), .05)
    over = gown(moved(G, (.0, -.02, 0), roll=3), .42, 1.16, .245, .165, n=.4)
    right = limbs(G, (.0, -.185, 1.41), (.05, -.27, 1.16), (.26, -.24, 1.04), .050)
    left = limbs(G, (.0, .185, 1.41), (.02, .27, 1.16), (.18, .20, 1.13), .050)
    horn = chain(G, [(.17, .22, .98, .03), (.13, .27, 1.22, .055), (.08, .29, 1.46, .085), (.05, .28, 1.60, .105)])
    fruit = np.minimum(np.minimum(egg(G, (.05, .28, 1.70), (.075, .075, .07)), egg(G, (.11, .24, 1.68), (.05, .05, .05))), egg(G, (.02, .34, 1.69), (.05, .05, .055)))
    bowl = turned(moved(G, (.29, -.24, 1.03)), [(0, .03), (.02, .075), (.04, .09)])
    crown = turned(moved(G, (-.01, 0, 1.80)), [(-.02, .085), (.09, .10), (.12, .08)])
    return [(body, S, .05), (over, S, .02), (right, S, .03), (left, S, .03), (horn, S, .02), (fruit, S, .015), (bowl, S, .01), (head(G, (.02, 0, 1.68)), S, .02), (crown, S, .015)]


def amazon(sign):
    def f(G):
        G = moved(G)
        G.y = G.y * sign
        tip = moved(G, (.02, .12, 0), roll=5)
        chest = torso(tip, 1.32, .165, 1)
        skirt = gown(G, .72, 1.16, .30, .15, lean=(.03, .10), swing=.10)
        stand = chain(G, [(.0, -.09, .90, .085), (.05, -.10, .50, .062), (.0, -.12, .08, .04), (.12, -.13, .03, .035)])
        lift = chain(G, [(.02, .10, .92, .085), (.22, .24, .62, .062), (.02, .36, .30, .042), (.06, .42, .22, .035)])
        up = limbs(G, (.0, -.18, 1.44), (.06, -.34, 1.66), (.02, -.18, 1.90), .046)
        out = limbs(G, (.0, .20, 1.42), (.10, .42, 1.40), (.16, .60, 1.56), .046)
        shaft = chain(G, [(.02, -.42, 1.78, .016), (.0, .18, 2.06, .016)])
        blade = egg(moved(G, (.0, .16, 2.05), roll=25), (0, 0, 0), (.022, .10, .13))
        cloak = np.maximum(gown(moved(G, (-.13, .10, 0), roll=16), .62, 1.52, .22, .10, swing=.30) , -1)
        return [(chest, S, .05), (skirt, S, .03), (stand, S, .05), (lift, S, .05), (up, S, .03), (out, S, .03), (shaft, S, .01), (blade, S, .01), (cloak, S, .03), (head(tip, (.03, 0, 1.72), turn=18), S, .02)]
    return f


def victory(G):
    body = join(torso(G, 1.30, .16, 1), gown(G, .0, 1.12, .28, .145, step=.10, lean=(-.08, 0)), .05)
    m = mirror(G)
    wing = None
    for i in range(15):
        a = np.radians(16 + i * 7.6)
        e = chain(m, [(-.10, .10 + i * .010, 1.44 - i * .010, .06), (-.16 + .012 * (i % 2), .12 + np.sin(a) * (.60 + .012 * i), 1.40 + np.cos(a) * (1.02 - .045 * i), .062)], .9)
        wing = e if wing is None else join(wing, e, .012)
    wing = join(np.maximum(wing, np.abs(G.x + .13) - .045), chain(m, [(-.10, .10, 1.42, .07), (-.12, .26, 1.86, .075), (-.13, .40, 2.02, .05)]), .03)
    right = limbs(G, (.0, -.18, 1.41), (.10, -.30, 1.50), (.26, -.22, 1.66), .046)
    left = limbs(G, (.0, .18, 1.41), (.06, .27, 1.16), (.22, .24, 1.02), .046)
    ring = np.hypot(np.hypot(G.y + .22, G.z - 1.78) - .11, G.x - .27) - .025
    return [(body, S, .05), (wing, S, .02), (right, S, .03), (left, S, .03), (ring, S, .01), (head(G, (.03, 0, 1.68)), S, .02)]


def rider(sign):
    """A young man in a short cloak who leads his horse by the bridle. Both stand out from the wall behind."""
    def f(G):
        G = moved(G)
        G.y = G.y * sign
        h = moved(G, (-.32, -.35, 0), yaw=82)
        hm = mirror(h)
        trunk = join(egg(h, (.36, 0, 1.30), (.46, .30, .42)), egg(h, (-.34, 0, 1.30), (.72, .30, .39)), .14)
        a, b, hoof = four(hm, (.52, 1.12), (-.80, 1.18), .17, .070)
        neck = chain(h, [(.55, 0, 1.45, .27), (.84, 0, 1.84, .19), (1.0, 0, 2.10, .135)], .62, k=.08)
        face = join(chain(h, [(.99, 0, 2.16, .145), (1.17, 0, 1.98, .125), (1.36, 0, 1.70, .078)], .74, k=.05), egg(h, (1.39, 0, 1.68), (.08, .066, .075)), .03)
        ear = egg(moved(hm, (.97, .07, 2.34), pitch=20), (0, 0, 0), (.03, .024, .09))
        mane = chain(h, [(.50, 0, 1.74, .06), (.74, 0, 2.05, .065), (.93, 0, 2.29, .055)], .5) - .012 * ridges(h.x + h.z, .06)
        tail = chain(h, [(-1.02, 0, 1.56, .05), (-1.16, 0, 1.2, .08), (-1.12, 0, .7, .05)]) - .008 * ridges(h.y + h.x * .3, .035)
        p = moved(G, (.30, .62, 0))
        k = 1.16
        q = moved(p)
        q.x, q.y, q.z = p.x / k, p.y / k, p.z / k
        man = join(torso(q, 1.32, .185), gown(q, .60, 1.12, .215, .150), .04)
        legs = np.minimum(chain(q, [(.0, .09, .92, .088), (.03, .10, .50, .062), (.0, .10, .08, .042), (.12, .11, .035, .036)]), chain(q, [(.0, -.09, .92, .088), (.10, -.12, .50, .062), (-.02, -.15, .08, .042), (.09, -.17, .035, .036)]))
        arm = limbs(q, (.0, -.20, 1.44), (.06, -.42, 1.40), (.14, -.55, 1.56), .054)
        rest = limbs(q, (.0, .20, 1.44), (-.02, .27, 1.16), (.10, .28, .94), .054)
        cloak = np.maximum(gown(moved(q, (-.12, .06, 0)), .55, 1.52, .22, .15), q.x - .02)
        cap = egg(q, (-.01, 0, 1.80), (.11, .10, .12))
        return [(x[0] * (1 if i < 7 else k), S, x[1]) for i, x in enumerate([(trunk, .06), (a, .08), (b, .1), (hoof, .02), (neck, .12), (face, .05), (np.minimum(np.minimum(ear, mane), tail), .02), (man, .05), (legs, .05), (arm, .04), (rest, .04), (cloak, .03), (head(q, (.02, 0, 1.70)), .02), (cap, .015)])]
    return f


def leader(G):
    """The man who leads the camels carved in the canyon wall: a short tunic, a thick cloak, a hand on the rope."""
    body = join(torso(G, 1.30, .185), gown(G, .52, 1.12, .25, .155, step=.04), .05)
    legs = np.minimum(chain(G, [(.03, .10, .90, .088), (.20, .10, .50, .064), (.22, .10, .08, .044), (.34, .11, .035, .036)]), chain(G, [(-.02, -.10, .90, .088), (-.08, -.10, .50, .064), (-.30, -.11, .12, .044), (-.22, -.12, .04, .036)]))
    fore = limbs(G, (.0, .20, 1.42), (.16, .26, 1.18), (.38, .22, 1.24), .054)
    back = limbs(G, (.0, -.20, 1.42), (-.20, -.27, 1.20), (-.42, -.22, 1.34), .054)
    cloak = np.maximum(gown(moved(G, (-.10, .0, 0)), .62, 1.52, .30, .17), G.x - .03)
    rope = chain(G, [(-.42, -.22, 1.34, .02), (-.75, -.20, 1.30, .02), (-1.05, -.16, 1.42, .02)])
    return [(body, S, .05), (legs, S, .05), (fore, S, .04), (back, S, .04), (cloak, S, .03), (rope, S, .01), (head(G, (.03, 0, 1.70)), S, .02)]


def eagle(G):
    m = mirror(G)
    body = join(egg(moved(G, (0, 0, .62), pitch=20), (0, 0, 0), (.24, .23, .42)), egg(G, (.10, 0, 1.00), (.17, .15, .20)), .12) - .018 * ridges(G.z * 1.1 + np.abs(G.y) * .7, .10)
    wing = None
    for i in range(14):
        a = np.radians(24 + i * 8.2)
        e = chain(m, [(-.05, .15, .96 - i * .016, .085), (-.12 + .014 * (i % 2), .15 + np.sin(a) * (.86 - .012 * i), .94 + np.cos(a) * (.74 - .012 * i), .072)], .9)
        wing = e if wing is None else join(wing, e, .014)
    wing = np.maximum(wing, np.abs(G.x + .09) - .075)
    h = join(egg(G, (.16, 0, 1.22), (.13, .10, .11)), chain(G, [(.26, 0, 1.22, .045), (.35, 0, 1.19, .032), (.37, 0, 1.12, .016)]), .03)
    leg = join(chain(m, [(.02, .11, .42, .10), (.06, .12, .16, .055)]), egg(m, (.13, .12, .045), (.14, .07, .045)), .05)
    tail = np.maximum(egg(moved(G, (-.26, 0, .28), pitch=52), (0, 0, 0), (.36, .16, .055)), -G.z)
    return [(body, S, .05), (wing, S, .03), (h, S, .05), (leg, S, .05), (tail, S, .05)]


def elephants(G):
    """The top of a column in the lower court of the Great Temple: an elephant's head at each corner where others have a scroll. Radius of the column: 0.43 m."""
    a = np.arctan2(G.y, G.x)
    bell = turned(G, [(0, .43), (.10, .47), (.12, .44), (.40, .47), (.60, .58)])
    n = np.cos(a * 8 + np.pi) * .5 + .5
    leaf = bell - .035 - .05 * near(np.abs(G.z - .22) - .17, .05) * n - .06 * near(np.abs(G.z - .33) - .05, .05) * n
    slab = box(moved(G, (0, 0, .70)), (0, 0, 0), (.62, .62, .06), .012)
    parts = [(leaf, S, .02), (slab, S, .02)]
    for k in range(4):
        g = moved(G, (0, 0, 0), yaw=45 + 90 * k)
        m = mirror(g)
        skull = join(egg(g, (.60, 0, .50), (.17, .15, .18)), egg(m, (.66, .06, .60), (.09, .07, .08)), .05)
        trunk = chain(g, [(.72, 0, .48, .085), (.83, 0, .34, .068), (.84, 0, .18, .054), (.76, 0, .06, .045), (.69, 0, .07, .038), (.70, 0, .13, .032)], k=.02) - .006 * ridges(g.z, .035)
        ear = np.maximum(egg(m, (.55, .20, .46), (.055, .15, .17)), np.abs(g.x - .55 - .25 * (m.y - .2)) - .03)
        tusk = chain(m, [(.72, .08, .40, .03), (.82, .11, .33, .025), (.90, .10, .36, .012)])
        eye = egg(m, (.73, .105, .53), (.02, .014, .014))
        parts += [(skull, S, .03), (trunk, S, .03), (ear, S, .015), (tusk, S, .01), (eye, S, .004)]
    return parts


# ---------- animals ----------
def dromedary(G, load=True, stone=False):
    M = mirror(G)
    trunk = join(egg(G, (.40, 0, 1.40), (.52, .33, .40)), egg(G, (-.42, 0, 1.45), (.60, .33, .36)), .16)
    hump = egg(G, (-.10, 0, 1.86), (.40, .19, .30)) - .010 * ridges(G.x + G.y, .05)
    a, b, hoof = four(M, (.62, 1.28), (-.80, 1.34), .16, .066)
    neck = chain(G, [(.74, 0, 1.44, .22), (1.06, 0, 1.24, .145), (1.36, 0, 1.42, .108), (1.50, 0, 1.80, .092), (1.56, 0, 2.08, .085)], .8, k=.08)
    skull = join(chain(G, [(1.54, 0, 2.16, .10), (1.72, 0, 2.15, .088), (1.94, 0, 2.05, .064)], .8, k=.05), egg(G, (1.965, 0, 2.02), (.05, .05, .055)), .03)
    ear = egg(M, (1.50, .085, 2.25), (.028, .02, .045))
    eye = egg(M, (1.70, .072, 2.19), (.024, .014, .018))
    tail = chain(G, [(-1.0, 0, 1.5, .04), (-1.08, 0, 1.2, .028), (-1.06, 0, .92, .045)])
    c = (lambda q: S) if stone else (lambda q: q)
    P = [(trunk, c(FAWN), .06), (hump, c(SHAG), .10), (a, c(FAWN), .08), (b, c(FAWN), .10), (hoof, c(HORN), .02), (neck, c(FAWN), .12), (skull, c(FAWN), .05), (ear, c(FAWN), .02), (eye, c(DARK), .004), (tail, c(SHAG), .03)]
    band = lambda d, x, z, nx, nz, w: np.maximum(np.abs(d) - .010, np.abs((G.x - x) * nx + (G.z - z) * nz) - w)
    P += [(np.minimum(band(skull, 1.80, 2.12, .95, -.3, .013), band(skull, 1.57, 2.16, .95, -.3, .012)), c(RED), .003)]
    if load:
        cloth = np.maximum(np.maximum(np.abs(join(trunk, hump, .08)) - .024, np.abs(G.x + .08) - .50), 1.22 - G.z)
        stripe = np.maximum(cloth - .003, np.abs(np.mod(G.x + .08, .16) - .08) - .022)
        frame = chain(M, [(.18, .10, 2.10, .028), (.22, .44, 1.50, .026)]), chain(M, [(-.36, .10, 2.10, .028), (-.40, .44, 1.50, .026)])
        s = moved(M, (-.09, .52, 1.42))
        sack = np.minimum(egg(moved(s, (.21, 0, .02)), (0, 0, 0), (.20, .19, .36)), egg(moved(s, (-.21, 0, 0)), (0, 0, 0), (.20, .19, .37))) - .010 * ridges(s.z + .4 * s.x, .09)
        tie = np.minimum(np.maximum(np.abs(sack) - .012, np.abs(s.z - .16) - .014), np.maximum(np.abs(sack) - .012, np.abs(s.z + .14) - .014))
        P += [(cloth, c(RED), .006), (stripe, c(CREAM), .002, -.001), (np.minimum(*frame), c(BROWN), .01), (sack, c(SACK), .02), (tie, c(ROPE), .003, -.002)]
    return P


def kneeling(G):
    M = mirror(G)
    z = .62
    trunk = join(egg(G, (.40, 0, .74), (.52, .36, .38)), egg(G, (-.42, 0, .74), (.62, .36, .36)), .16)
    hump = egg(G, (-.10, 0, 1.18), (.40, .19, .30)) - .010 * ridges(G.x + G.y, .05)
    fore = chain(M, [(.62, .22, z, .13), (.95, .24, .16, .075), (.45, .26, .10, .055), (.36, .26, .07, .06)])
    hind = chain(M, [(-.78, .22, .60, .17), (-.30, .34, .22, .10), (-1.0, .34, .12, .055), (-.72, .33, .07, .06)])
    neck = chain(G, [(.74, 0, .80, .22), (1.08, 0, .66, .145), (1.36, 0, .84, .108), (1.48, 0, 1.22, .092), (1.52, 0, 1.50, .085)], .8, k=.08)
    skull = join(chain(G, [(1.50, 0, 1.58, .10), (1.68, 0, 1.57, .088), (1.90, 0, 1.47, .064)], .8, k=.05), egg(G, (1.925, 0, 1.44), (.05, .05, .055)), .03)
    ear = egg(M, (1.46, .085, 1.67), (.028, .02, .045))
    eye = egg(M, (1.66, .072, 1.61), (.024, .014, .018))
    cloth = np.maximum(np.maximum(np.abs(join(trunk, hump, .08)) - .024, np.abs(G.x + .08) - .46), .66 - G.z)
    stripe = np.maximum(cloth - .003, np.abs(np.mod(G.x + .08, .16) - .08) - .022)
    return [(trunk, FAWN, .06), (hump, SHAG, .1), (fore, FAWN, .08), (hind, FAWN, .1), (neck, FAWN, .12), (skull, FAWN, .05), (ear, FAWN, .02), (eye, DARK, .004), (cloth, INDIGO, .006), (stripe, CREAM, .002, -.001)]


def donkey(G):
    M = mirror(G)
    trunk = join(egg(G, (.26, 0, .84), (.32, .20, .27)), egg(G, (-.20, 0, .86), (.44, .21, .25)), .1)
    a, b, hoof = four(M, (.34, .74), (-.48, .80), .12, .045)
    neck = chain(G, [(.40, 0, .94, .17), (.62, 0, 1.12, .12), (.74, 0, 1.24, .095)], .62, k=.06)
    skull = join(chain(G, [(.74, 0, 1.28, .10), (.90, 0, 1.16, .085), (1.04, 0, 1.00, .055)], .76, k=.04), egg(G, (1.06, 0, .985), (.05, .045, .05)), .02)
    ear = egg(moved(M, (.70, .07, 1.45), pitch=18, roll=-12), (0, 0, 0), (.026, .028, .13))
    eye = egg(M, (.85, .066, 1.235), (.018, .012, .015))
    mane = chain(G, [(.40, 0, 1.12, .035), (.58, 0, 1.27, .04), (.70, 0, 1.38, .03)], .5)
    tail = chain(G, [(-.66, 0, .98, .03), (-.74, 0, .70, .025), (-.73, 0, .45, .04)])
    basket = moved(M, (-.04, .30, .82))
    pan = np.maximum(egg(basket, (0, 0, 0), (.24, .15, .24)), basket.z - .13) - .008 * ridges(basket.z, .045) - .004 * ridges(basket.x, .05)
    cloth = np.maximum(np.maximum(np.abs(trunk) - .02, np.abs(G.x + .04) - .28), .80 - G.z)
    return [(trunk, GREY, .05), (a, GREY, .06), (b, GREY, .07), (hoof, DARK, .01), (neck, GREY, .08), (skull, GREY, .04), (ear, GREY, .015), (eye, DARK, .003), (mane, BROWN, .01), (tail, BROWN, .02), (cloth, RED, .004), (pan, SACK, .01)]


def goat(G):
    M = mirror(G)
    trunk = join(egg(G, (.18, 0, .52), (.24, .15, .19)), egg(G, (-.16, 0, .54), (.32, .15, .18)), .06) - .012 * ridges(G.x * .6 + G.y + G.z * .3, .05)
    a, b, hoof = four(M, (.24, .46), (-.32, .50), .085, .030)
    neck = chain(G, [(.30, 0, .60, .11), (.44, 0, .74, .08)], .7, k=.05)
    skull = chain(G, [(.46, 0, .80, .07), (.60, 0, .72, .045)], .8, k=.03)
    horn = chain(M, [(.44, .03, .86, .02), (.38, .05, .98, .015), (.28, .08, 1.02, .007)])
    ear = egg(moved(M, (.44, .09, .78), roll=-30), (0, 0, 0), (.02, .055, .025))
    beard = chain(G, [(.54, 0, .67, .02), (.54, 0, .58, .008)])
    eye = egg(M, (.52, .046, .79), (.011, .007, .009))
    return [(trunk, DARK, .03), (a, DARK, .04), (b, DARK, .05), (hoof, HORN, .01), (neck, DARK, .05), (skull, DARK, .03), (horn, GREY, .008), (ear, PALE, .008), (beard, DARK, .01), (eye, FAWN, .002)]


# name: parts, low corner, high corner, voxel, triangles (near, far)
SHAPES = {
    'isis': (isis, (-.42, -.45, -.02), (.5, .50, 1.98), .0085, (15000, 1200)),
    'amazon-a': (amazon(1), (-.55, -.65, -.02), (.55, .80, 2.25), .0085, (15000, 1200)),
    'amazon-b': (amazon(-1), (-.55, -.80, -.02), (.55, .65, 2.25), .0085, (15000, 1200)),
    'victory': (victory, (-.55, -1.05, -.02), (.55, 1.05, 2.50), .010, (15000, 1200)),
    'rider-left': (rider(1), (-.85, -1.75, -.02), (.85, 1.35, 2.75), .0125, (24000, 1700)),
    'rider-right': (rider(-1), (-.85, -1.35, -.02), (.85, 1.75, 2.75), .0125, (24000, 1700)),
    'leader': (leader, (-1.12, -.45, -.02), (.55, .45, 1.95), .0085, (9000, 900)),
    'eagle': (eagle, (-.65, -1.15, -.02), (.5, 1.15, 1.75), .010, (9000, 800)),
    'elephants': (elephants, (-1.0, -1.0, 0), (1.0, 1.0, .77), .010, (16000, 1500)),
    'camel': (lambda G: dromedary(G), (-1.25, -.85, -.01), (2.1, .85, 2.40), .011, (11000, 900)),
    'camel-stone': (lambda G: dromedary(G, True, True), (-1.25, -.85, -.01), (2.1, .85, 2.40), .012, (9000, 900)),
    'camel-rest': (kneeling, (-1.25, -.60, -.01), (2.1, .60, 1.80), .010, (9000, 800)),
    'donkey': (donkey, (-.95, -.50, -.01), (1.2, .50, 1.65), .0075, (8000, 700)),
    'goat': (goat, (-.62, -.25, -.01), (.75, .25, 1.08), .0052, (6000, 450)),
}


def main(names):
    done = {}
    for name in names or SHAPES:
        fn, lo, hi, step, tris = SHAPES[name]
        s = Shape(fn)
        for m, tag in zip(carve(Grid(lo, hi, step), s.dist, s.paint, tris, far=(hi[2] - lo[2]) * .35), ('', '_far')):
            done[name + tag] = m
        print(name, [len(done[name + t]['f']) for t in ('', '_far')], flush=True)
    return done


def look(made, out):
    """A quick picture of the shapes, to judge them by."""
    from PIL import Image
    from embreex import rtcore_scene as rtcs
    from embreex.mesh_construction import TriangleMesh
    pics = []
    for k, m in made.items():
        if k.endswith('_far'):
            continue
        v, n = m['v'], 360
        mid, half = (v.max(0) + v.min(0)) / 2, float((v.max(0) - v.min(0)).max()) * .54
        for a in ((35, 100) if k[:3] in ('cam', 'don', 'goa') else (0, 40)):
            a = np.radians(a)
            f, r = np.array([-np.cos(a), -np.sin(a), 0]), np.array([-np.sin(a), np.cos(a), 0])
            u, w = np.meshgrid(np.linspace(-half, half, n), np.linspace(half, -half, n))
            o = (mid - f * 9 + u.reshape(-1, 1) * r + w.reshape(-1, 1) * np.array([0, 0, 1])).astype(np.float32)
            sc = rtcs.EmbreeScene()
            TriangleMesh(sc, v[m['f']].astype(np.float32))
            h = sc.run(o, np.repeat(f[None].astype(np.float32), len(o), 0), output=1)
            t = h['primID']
            hit = t >= 0
            c = np.full((n * n, 3), 236.)
            b = np.stack([1 - h['u'] - h['v'], h['u'], h['v']], 1)[hit]
            F = m['f'][t[hit]]
            N = (m['n'][F] * b[..., None]).sum(1)
            C, A = (m['rgb'][F] * b[..., None]).sum(1), (m['ao'][F] * b).sum(1)
            L = np.clip(N @ np.array([.45 * np.cos(a) + .5 * np.sin(a), .45 * np.sin(a) - .5 * np.cos(a), .74]), 0, 1)
            c[hit] = C * (.30 * A + .75 * L)[:, None] * .95
            pics.append(np.clip(c, 0, 255).astype(np.uint8).reshape(n, n, 3))
    w = 8
    while len(pics) % w:
        pics.append(np.full((n, n, 3), 236, np.uint8))
    Image.fromarray(np.concatenate([np.concatenate(pics[i:i + w], 1) for i in range(0, len(pics), w)])).save(out)


if __name__ == '__main__':
    pick = [a for a in sys.argv[1:] if not a.startswith('--')]
    made = main(pick)
    if '--look' in sys.argv:
        look(made, '/tmp/petra-shapes.jpg')
    if not pick:
        write(OUT, made, 'Chronoglobe, CC BY-SA 4.0')
        print(os.path.getsize(OUT) / 1e6, 'MB')
