#!/usr/bin/env python3
"""The animals and the royal statue of the Ugarit model, sculpted in code with the tools and parts made for Persepolis.

    python3 -m pip install numpy scikit-image fast-simplification embreex
    python3 tools/places/ugarit/sculptures.py [name ...]     # writes public/places/ugarit/sculptures.glb

The animals are those of the offering lists and of the finds: cattle, sheep, goats, donkeys, doves. The statue only
says that a stone king stood in the court: its look is our drawing after the general type of seated Syrian kings.
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
spec = importlib.util.spec_from_file_location('persian', os.path.join(HERE, '..', 'persepolis', 'sculptures.py'))
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
from sculpt import both, box, chain, egg, join, mirror, moved, ridges, turned, write  # noqa: E402

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'ugarit', 'sculptures.glb')
RED, TAN, CREAM, DARK, HORN, ASH, PALE = (140, 82, 50), (176, 130, 84), (216, 200, 168), (58, 44, 36), (150, 134, 108), (122, 114, 108), (196, 186, 172)
STONE = (255, 255, 255)


def ox(G):  # the straight-backed, humpless cattle of the Levant, long in the horn
    G = T.shorter(G, .96)
    M = mirror(G)
    trunk = join(egg(G, (.36, 0, .98), (.46, .31, .40)), egg(G, (-.20, 0, .98), (.70, .33, .38)), .14)
    trunk = join(trunk, egg(G, (-.68, 0, 1.06), (.36, .30, .32)), .12)
    back = chain(G, [(.44, 0, 1.24, .13), (-.2, 0, 1.24, .12), (-.86, 0, 1.24, .11)], .9)
    a, b, hoof = T.four(M, (.48, .86), (-.70, .94), .17, .068)
    neck = chain(G, [(.58, 0, 1.12, .26), (.86, 0, 1.25, .19), (1.0, 0, 1.33, .16)], .68, k=.08)
    lap = chain(G, [(.62, 0, .74, .12), (.84, 0, .82, .10), (1.02, 0, 1.06, .06)], .28)
    head = chain(G, [(1.0, 0, 1.38, .15), (1.16, 0, 1.22, .12), (1.33, 0, 1.03, .085)], .8, k=.05)
    muzzle = egg(G, (1.36, 0, 1.01), (.07, .08, .062))
    horn = chain(M, [(1.0, .09, 1.50, .040), (1.04, .27, 1.55, .034), (1.16, .37, 1.66, .025), (1.22, .36, 1.82, .008)])
    ear = egg(moved(M, (.97, .20, 1.42), roll=-14), (0, 0, 0), (.035, .10, .032))
    eye = egg(M, (1.13, .106, 1.33), (.024, .014, .019))
    tail = chain(G, [(-1.02, 0, 1.22, .034), (-1.09, 0, .92, .024), (-1.07, 0, .52, .05), (-1.07, 0, .38, .02)])
    rope = np.maximum(np.abs(head) - .013, np.abs((G.x - 1.22) * .75 - (G.z - 1.16) * .66) - .012)
    return [(trunk, RED, .06), (back, RED, .08), (a, RED, .08), (b, RED, .10), (hoof, DARK, .02), (neck, RED, .12), (lap, RED, .08), (head, RED, .06), (muzzle, DARK, .02), (horn, HORN, .012), (ear, RED, .02), (eye, DARK, .004), (tail, DARK, .02), (rope, CREAM, .003)]


def goat(G):
    M = mirror(G)
    trunk = join(egg(G, (.20, 0, .58), (.27, .16, .20)), egg(G, (-.18, 0, .59), (.34, .175, .20)), .1) - .0028 * ridges(G.z * .8 + .05 * np.sin(G.x * 23 + 2 * np.sin(G.z * 17)) + G.x * .35, .052) - .006 * np.sin(G.x * 31 + 3 * np.sin(G.z * 19)) * np.clip((.56 - G.z) / .16, 0, 1)
    a, b, hoof = T.four(M, (.27, .48), (-.34, .52), .09, .028)
    neck = chain(G, [(.32, 0, .66, .12), (.47, 0, .88, .075)], .8)
    head = chain(G, [(.48, 0, .96, .070), (.60, 0, .90, .058), (.70, 0, .82, .038)], .78, k=.03)
    horn = chain(M, [(.46, .035, 1.01, .022), (.42, .055, 1.12, .020), (.33, .075, 1.20, .015), (.22, .10, 1.21, .005)]) - .002 * ridges(G.x + G.z, .02)
    ear = egg(moved(M, (.45, .085, .92), roll=38), (0, 0, 0), (.022, .075, .012))
    beard = chain(G, [(.62, 0, .83, .022), (.62, 0, .74, .010)])
    tail = chain(G, [(-.50, 0, .70, .03), (-.57, 0, .78, .022)])
    eye = egg(M, (.575, .050, .930), (.012, .008, .010))
    return [(trunk, DARK, .03), (a, DARK, .04), (b, DARK, .04), (hoof, HORN, .008), (neck, DARK, .06), (head, RED, .025), (horn, HORN, .006), (ear, RED, .01), (beard, DARK, .02), (tail, DARK, .02), (eye, (20, 16, 14), .003)]


def donkey(G, load=True):
    M = mirror(G)
    trunk = join(egg(G, (.26, 0, .86), (.32, .21, .26)), egg(G, (-.18, 0, .85), (.46, .23, .25)), .1)
    trunk = join(trunk, egg(G, (-.48, 0, .90), (.26, .20, .24)), .1)
    a, b, hoof = T.four(M, (.36, .74), (-.52, .80), .115, .042)
    neck = chain(G, [(.40, 0, .94, .17), (.62, 0, 1.12, .115), (.74, 0, 1.24, .095)], .62, k=.06)
    head = chain(G, [(.74, 0, 1.26, .10), (.90, 0, 1.13, .088), (1.10, 0, .94, .058)], .76, k=.04)
    nose = egg(G, (1.12, 0, .92), (.058, .052, .056))
    ear = egg(moved(M, (.71, .055, 1.44), pitch=14, roll=-10), (0, 0, 0), (.030, .020, .135))
    mane = chain(G, [(.36, 0, 1.12, .03), (.56, 0, 1.28, .035), (.72, 0, 1.37, .03)], .5)
    tail = chain(G, [(-.72, 0, 1.0, .03), (-.80, 0, .74, .022), (-.79, 0, .48, .04), (-.79, 0, .38, .015)])
    eye = egg(M, (.885, .066, 1.195), (.018, .010, .014))
    out = [(trunk, ASH, .05), (a, ASH, .06), (b, ASH, .07), (hoof, DARK, .012), (neck, ASH, .09), (head, ASH, .04), (nose, PALE, .02), (ear, ASH, .02), (mane, DARK, .01), (tail, DARK, .02), (eye, (20, 16, 14), .003)]
    if load:  # two baskets on a pad, for wood, straw or wool
        pad = np.maximum(np.maximum(np.abs(trunk) - .022, np.abs(G.x + .06) - .27), .72 - G.z)
        q = moved(M, (-.06, .33, .62), roll=-6)
        basket = turned(q, [(0, .13), (.12, .175), (.40, .195), (.43, .20)], sx=1.25, sy=.78) - .007 * ridges(G.z, .028) * ridges(np.arctan2(q.y, q.x), .16)
        top = egg(q, (0, 0, .43), (.22, .14, .10)) - .012 * ridges(G.x + 1.3 * G.y, .045)
        rope = np.maximum(np.abs(np.maximum(np.abs(M.y) - .40, G.z - 1.13)) - .014, np.abs(np.abs(G.x + .06) - .12) - .014)
        rope = np.maximum(rope, .98 - G.z)
        out += [(pad, (150, 66, 50), .004), (basket, TAN, .004), (top, (202, 176, 112), .004), (rope, CREAM, .003)]
    return out


def bare_donkey(G):
    return donkey(G, False)


def king(G):
    """A stone king on a low-backed seat, hands on his lap: a tall rounded crown, a thick-hemmed robe."""
    M = mirror(G)
    base = box(G, (0, 0, .10), (.50, .40, .10), .01)
    seat = join(box(G, (-.16, 0, .50), (.26, .32, .32), .02), box(G, (-.38, 0, .74), (.06, .32, .30), .03), .02)
    legs = chain(M, [(-.12, .12, .90, .15), (.24, .12, .86, .125), (.27, .11, .30, .11)], k=.06)
    robe = join(legs, box(G, (.20, 0, .52), (.13, .20, .32), .05), .08)
    hem = np.maximum(np.abs(robe) - .022, np.abs(G.z - .30) - .035)
    edge = np.maximum(np.abs(robe) - .020, np.abs(G.y + .13 - .10 * (G.z - .5)) - .026)
    edge = np.maximum(edge, .18 - G.x)
    feet = egg(M, (.36, .10, .23), (.12, .055, .045))
    torso = join(egg(G, (-.13, 0, 1.12), (.17, .25, .33)), egg(G, (-.13, 0, 1.30), (.15, .29, .14)), .08)
    arm = chain(M, [(-.12, .28, 1.32, .085), (-.10, .33, 1.05, .072), (.16, .17, 1.00, .055)], k=.04)
    hand = egg(M, (.21, .13, 1.00), (.075, .045, .038))
    G = moved(G, (.02, 0, -.105))  # the head sits low on the shoulders
    M = mirror(G)
    neck = chain(G, [(-.12, 0, 1.44, .105), (-.10, 0, 1.58, .092)])
    head = join(egg(G, (-.07, 0, 1.68), (.125, .105, .145)), egg(G, (-.01, 0, 1.60), (.08, .075, .07)), .04)
    nose = chain(G, [(.052, 0, 1.71, .012), (.078, 0, 1.655, .019)])
    brow = chain(M, [(.047, .012, 1.735, .010), (.035, .055, 1.735, .010)])
    eye = egg(M, (.036, .040, 1.705), (.016, .024, .011))
    lips = egg(G, (.060, 0, 1.612), (.016, .032, .010))
    beard = egg(G, (.01, 0, 1.55), (.075, .085, .09)) - .006 * ridges(np.arctan2(G.y, G.x + .1), .16)
    ear = egg(M, (-.085, .108, 1.68), (.030, .014, .038))
    crown = turned(moved(G, (-.085, 0, 0)), [(1.755, .122), (1.83, .128), (1.92, .112), (1.98, .085), (2.02, .03)], sx=1.05, sy=.95) - .008
    band = np.maximum(np.abs(turned(moved(G, (-.085, 0, 0)), [(1.70, .132), (1.85, .132)], sx=1.05, sy=.95)) - .012, np.abs(G.z - 1.785) - .026)
    return [(base, STONE, .005), (seat, STONE, .01), (robe, STONE, .02), (hem, STONE, .01), (edge, STONE, .01), (feet, STONE, .015), (torso, STONE, .05), (arm, STONE, .02), (hand, STONE, .02), (neck, STONE, .04), (head, STONE, .02), (nose, STONE, .015), (brow, STONE, .012), (eye, STONE, .006), (lips, STONE, .008), (beard, STONE, .012), (ear, STONE, .01), (crown, STONE, .01), (band, STONE, .006)]


T.SHAPES = {
    'ox': (ox, (-1.25, -.5, -.01), (1.5, .5, 1.95), .009, (9000, 700)),
    'ram': T.SHAPES['ram'],
    'goat': (goat, (-.68, -.25, -.01), (.80, .25, 1.30), .006, (6500, 450)),
    'donkey_load': (donkey, (-.95, -.62, -.01), (1.28, .62, 1.66), .008, (10000, 800)),
    'donkey_bare': (bare_donkey, (-.95, -.32, -.01), (1.28, .32, 1.66), .008, (7500, 600)),
    'dove': T.SHAPES['dove'],
    'king': (king, (-.55, -.48, -.01), (.60, .48, 2.18), .0075, (22000, 1800)),
}

if __name__ == '__main__':
    made = T.main(sys.argv[1:])
    if not sys.argv[1:]:
        write(OUT, made, 'Chronoglobe, CC BY-SA 4.0')
        print(os.path.getsize(OUT) / 1e6, 'MB')
