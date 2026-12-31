#!/usr/bin/env python3
"""The animals of Suwon in the 1790s, sculpted in code.

    python3 -m pip install numpy scikit-image fast-simplification embreex
    python3 tools/places/hwaseong/sculptures.py [name ...]    # writes public/places/hwaseong/sculptures.glb

The building record counts 608 oxen that hauled stone and timber: the yellow-brown cattle of Korea, here with a neck yoke of bent wood.
The dog is of the prick-eared, curl-tailed kind of the country. Ducks for the pond, hens for the yards, and the magpie, the bird of good news in
Korean folk painting. Coats and poses are ours. x is the way a figure looks, y its left, z up, in metres.
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('early', os.path.join(HERE, '..', 'stonehenge', 'sculptures.py'))
E = importlib.util.module_from_spec(_s)
_s.loader.exec_module(E)
from sculpt import Grid, chain, egg, join, mirror, moved, ridges, write  # noqa: E402

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'hwaseong', 'sculptures.glb')
YELLOW, PALE, DARK, HORN, WOOD, ROPE = (168, 112, 62), (206, 164, 112), (40, 32, 28), (150, 138, 116), (120, 84, 52), (170, 142, 92)
CREAM, WHITE, BLACK, GREEN, BROWN, BUFF, ORANGE, RED, BLUE, RUST = (214, 186, 142), (226, 222, 210), (30, 30, 34), (34, 82, 62), (110, 82, 58), (176, 148, 112), (206, 122, 44), (178, 44, 36), (38, 60, 92), (150, 78, 36)


def ox(yoke=True, down=0.):
    def f(G):
        parts = [(d, {E.RED: YELLOW, E.DARK: DARK, E.HORN: HORN}[t], w) for d, t, w in E.ox(G)]
        M = mirror(G)
        muzzle = egg(G, (1.40, 0, .885), (.066, .072, .060)) - .001
        parts.append((muzzle, PALE, .02))
        if yoke:  # a bow of wood before the hump, a rope under the throat, a ring through the nose
            bow = chain(M, [(.60, 0, 1.415, .050), (.60, .17, 1.36, .046), (.63, .31, 1.12, .036), (.66, .35, .94, .030)])
            throat = chain(M, [(.66, .345, .96, .015), (.68, .20, .74, .015), (.68, 0, .66, .015)])
            trace = chain(M, [(.655, .355, 1.02, .016), (.10, .345, .98, .016), (-.50, .355, .94, .016), (-1.02, .40, .90, .016)])
            ring = chain(M, [(1.455, .0, .855, .009), (1.440, .055, .90, .009), (1.26, .095, 1.03, .009), (1.05, .150, 1.16, .009)])
            parts += [(bow, WOOD, .004), (np.minimum(np.minimum(throat, trace), ring), ROPE, .003)]
        return parts
    return f


def dog(G):
    to = {E.TAN: CREAM, E.SAND: WHITE, E.BRISTLE: CREAM, E.DARK: DARK}
    return [(p[0], to.get(p[1], WHITE), p[2]) for p in E.dog(G)]


def bird(body, back, head, bill, legs, swim=False, tail=None, neck=.05, comb=None, collar=None):
    """A bird about 30 cm long in the body; swim: the water line is at z = 0."""
    def f(G):
        M = mirror(G)
        z = .045 if swim else .185
        feather = .0022 * ridges(G.x + .5 * np.abs(G.y) + .35 * G.z, .018)
        trunk = join(egg(G, (0, 0, z), (.150, .078, .070)), egg(G, (.06, 0, z + .010), (.090, .070, .066)), .04) - feather
        wing = egg(moved(M, (-.025, .062, z + .018), pitch=6, roll=0), (0, 0, 0), (.130, .024, .050)) - feather
        n = chain(G, [(.105, 0, z + .030, .040), (.140, 0, z + .05 + neck, .026), (.155, 0, z + .08 + neck * 1.5, .026)], .9, k=.03)
        skull = join(egg(G, (.170, 0, z + .095 + neck * 1.5), (.036, .027, .028)), egg(G, (.150, 0, z + .09 + neck * 1.5), (.026, .024, .026)), .015)
        beak = egg(G, (.218, 0, z + .087 + neck * 1.5), (.034, .013 if bill == ORANGE else .008, .0075))
        eye = egg(M, (.182, .0245, z + .103 + neck * 1.5), (.0045, .003, .0045))
        parts = [(trunk, body, .012), (wing, back, .008), (n, head, .015), (skull, head, .012), (beak, bill, .003), (eye, BLACK if head != BLACK else (120, 100, 70), .001)]
        t = {'long': [(-.12, 0, z + .02, .030), (-.24, 0, z + .025, .022), (-.36, 0, z + .03, .012)], 'cock': [(-.12, 0, z + .04, .035), (-.19, 0, z + .12, .034), (-.24, 0, z + .13, .024), (-.28, 0, z + .07, .010)]}.get(tail, [(-.12, 0, z + .015, .036), (-.175, 0, z + .04, .020), (-.20, 0, z + .052, .008)])
        parts.append((chain(G, t, .55 if tail == 'cock' else 1.), back, .01))
        if tail == 'long':  # the magpie's white belly and shoulder
            parts += [(egg(G, (.015, 0, z - .020), (.110, .074, .056)), WHITE, .003), (egg(M, (.050, .068, z + .032), (.050, .022, .028)), WHITE, .003)]
        if collar:
            parts.append((chain(G, [(.137, 0, z + .045 + neck, .0295), (.140, 0, z + .053 + neck, .0290)], .9), collar, .001))
        if comb:
            parts += [(chain(G, [(.150, 0, z + .124 + neck * 1.5, .010), (.172, 0, z + .134 + neck * 1.5, .012), (.196, 0, z + .118 + neck * 1.5, .006)], .35), comb, .002), (egg(M, (.196, .007, z + .066 + neck * 1.5), (.008, .004, .014)), comb, .001)]
        if not swim:
            leg = chain(M, [(-.005, .036, z - .04, .020), (.0, .040, z - .09, .009), (-.004, .040, .012, .0062)])
            toes = np.minimum(np.minimum(chain(M, [(-.004, .040, .010, .0065), (.050, .040, .006, .005)]), chain(M, [(-.004, .040, .010, .0065), (.038, .066, .006, .005)])), np.minimum(chain(M, [(-.004, .040, .010, .0065), (.038, .014, .006, .005)]), chain(M, [(-.004, .040, .010, .0065), (-.034, .040, .006, .005)])))
            parts.append((np.minimum(leg, toes), legs, .004))
        return parts
    return f


def slab(G, c, h, r=.01):
    """A box round c with half sizes h."""
    q = [np.abs(a - b) - k + r for a, b, k in zip((G.x, G.y, G.z), c, h)]
    return np.sqrt(np.maximum(q[0], 0) ** 2 + np.maximum(q[1], 0) ** 2 + np.maximum(q[2], 0) ** 2) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r


def cart(G):
    """The small cart of the record: two wheels cut from whole wood, a bed between two long shafts, one ox. Load: a cut stone."""
    M, grain = mirror(G), .003 * ridges(G.x * .3 + G.z * 2, .03)
    r = np.sqrt((G.x + .15) ** 2 + (G.z - .40) ** 2)
    wheel = np.maximum(r - .40, np.abs(M.y - .56) - .055 + .015 * (np.abs(r - .30) < .012)) + .5 * grain
    hub = np.maximum(r - .10, np.abs(M.y - .60) - .10)
    axle = np.maximum(r - .055, np.abs(G.y) - .72)
    shaft = chain(M, [(-1.05, .40, .52, .058), (.80, .40, .58, .056), (1.9, .37, .84, .048), (2.75, .36, .98, .040)]) + grain
    bars = np.minimum.reduce([slab(G, (x, 0, .575), (.05, .42, .035)) for x in (-.95, -.55, -.15, .25, .65)])
    stone = join(slab(G, (-.15, .0, .86), (.62, .40, .245), .05), slab(G, (-.15, 0, .86), (.60, .38, .24), .04), .02) + .007 * np.sin(G.x * 23 + 3 * np.sin(G.y * 17)) * np.sin(G.z * 31 + G.y * 19)
    tie = np.minimum(np.maximum(np.abs(stone - .012) - .013, np.abs(G.x - .12) - .016), np.maximum(np.abs(stone - .012) - .013, np.abs(G.x + .42) - .016))
    return [(wheel, WOOD, .003), (hub, DARK, .003), (axle, WOOD, .003), (shaft, WOOD, .003), (bars, WOOD, .003), (stone, (196, 186, 170), .003), (tie, ROPE, .003)]


def dragon(G):
    """A stone dragon's head for the spout above the pond: our own, in the manner of water spouts of the time. The jaw is open at x = .95."""
    M = mirror(G)
    n = .004 * np.sin(G.x * 37 + 2 * np.sin(G.y * 29)) * np.sin(G.z * 33)
    neck = chain(G, [(-.75, 0, .10, .30), (-.20, 0, .16, .30), (.20, 0, .22, .27)], 1., k=.10) - .012 * ridges(G.x + .35 * np.abs(G.y), .075)
    skull = join(egg(G, (.35, 0, .30), (.30, .25, .22)), chain(G, [(.40, 0, .27, .20), (.70, 0, .25, .155), (.92, 0, .27, .115)], 1., k=.06), .06)
    jaw = chain(G, [(.30, 0, .06, .16), (.62, 0, .015, .115), (.86, 0, .02, .080)], 1., k=.05)
    mouth = np.maximum(chain(G, [(.42, 0, .135, .055), (.70, 0, .125, .070), (1.08, 0, .13, .085)], 1.5), -1e3)
    brow = chain(M, [(.60, .10, .43, .045), (.46, .19, .46, .050), (.30, .24, .42, .035)])
    ball = egg(M, (.56, .155, .365), (.055, .045, .050))
    pupil = egg(M, (.597, .182, .372), (.016, .014, .018))
    nostril = join(egg(M, (.93, .075, .345), (.060, .050, .045)), egg(G, (.95, 0, .33), (.05, .07, .05)), .02)
    horn = chain(M, [(.30, .12, .48, .050), (.05, .17, .60, .040), (-.18, .20, .62, .026), (-.36, .18, .56, .012)])
    ear = egg(moved(M, (.16, .27, .36), pitch=25, roll=10), (0, 0, 0), (.13, .030, .060))
    fang = np.minimum(chain(M, [(.86, .085, .19, .022), (.875, .085, .11, .008)]), np.minimum(chain(M, [(.74, .105, .185, .018), (.745, .105, .13, .008)]), chain(M, [(.80, .070, .07, .018), (.81, .072, .13, .007)])))
    curl = np.minimum.reduce([chain(M, [(x, y, z, .055), (x - .12, y + .06, z + .03, .040), (x - .20, y + .03, z + .11, .018)]) for x, y, z in ((.22, .22, .16), (.12, .26, .04), (.24, .16, -.04))])
    head = np.maximum(join(join(neck, skull, .08), jaw, .05), -mouth) - n
    st, dark = (188, 180, 166), (150, 142, 128)
    return [(head, st, .01), (brow, st, .02), (ball, st, .01), (pupil, dark, .001), (nostril, st, .02), (horn, st, .01), (ear, st, .01), (fang, st, .004), (curl, st, .02)]


B, S = ((-.40, -.12, -.01), (.28, .12, .42)), ((-.26, -.12, -.03), (.28, .12, .30))
SHAPES = E.SHAPES = {
    'ox': (ox(), (-1.12, -.48, -.01), (1.52, .48, 1.62), .0095, (11000, 900)),
    'ox-free': (ox(False), (-1.05, -.45, -.01), (1.50, .45, 1.62), .0095, (10000, 800)),
    'cart': (cart, (-1.20, -.78, -.01), (2.85, .78, 1.18), .0115, (9000, 900)),
    'dragon': (dragon, (-1.10, -.50, -.30), (1.10, .50, .72), .0085, (16000, 1200)),
    'dog': (dog, (-.55, -.17, -.01), (.65, .17, .80), .0046, (7000, 500)),
    'drake': (bird((170, 166, 158), BROWN, GREEN, ORANGE, ORANGE, True, collar=WHITE), *S, .0030, (3600, 300)),
    'duck': (bird(BUFF, BROWN, BUFF, ORANGE, ORANGE, True), *S, .0030, (3600, 300)),
    'magpie': (bird(BLACK, BLUE, BLACK, BLACK, BLACK, tail='long', neck=.0), *B, .0032, (3600, 300)),
    'hen': (bird(RUST, BROWN, RUST, HORN, ORANGE, neck=.045, comb=RED), *B, .0032, (3800, 300)),
    'cock': (bird(BLACK, GREEN, ORANGE, HORN, ORANGE, tail='cock', neck=.075, comb=RED), *B, .0032, (4200, 300)),
}

if __name__ == '__main__':
    write(OUT, E.main(sys.argv[1:]), 'Chronoglobe, CC BY-SA 4.0')
    print(os.path.getsize(OUT) / 1e6, 'MB')
