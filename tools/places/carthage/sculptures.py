#!/usr/bin/env python3
"""The animals of Carthage and two stone lions, sculpted in code.

    python3 -m pip install numpy scikit-image fast-simplification embreex
    python3 tools/places/carthage/sculptures.py [name ...]    # writes public/places/carthage/sculptures.glb

Donkeys, goats and dogs lived in every town of this coast. The lions beside the stair to the temple are ours: lions stand on many Punic
stones, but none was found here. x is the way a figure looks, y its left, z up, in metres.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', 'persepolis')]
from sculpt import Grid, carve, chain, egg, join, mirror, moved, ridges, write  # noqa: E402
from sculptures import Shape, four  # noqa: E402  (the same way of joining parts; legs of animals)

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'carthage', 'sculptures.glb')
DARK, DARK2, ASS, GREY, HORN, FAWN, PALE, CREAM, STONE, DEEP, RED, SACK = (40, 33, 28), (84, 66, 52), (128, 118, 106), (120, 108, 94), (96, 86, 72), (168, 132, 92), (196, 176, 146), (206, 188, 152), (214, 190, 146), (150, 126, 90), (150, 52, 42), (206, 188, 152)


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
    return [(trunk, ASS, .05), (a, ASS, .06), (b, ASS, .07), (hoof, DARK, .01), (neck, ASS, .08), (skull, ASS, .04), (ear, ASS, .015), (eye, DARK, .003), (mane, DARK2, .01), (tail, DARK2, .02), (cloth, RED, .004), (pan, SACK, .01)]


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


def dog(G):
    M = mirror(G)
    trunk = join(egg(G, (.14, 0, .40), (.19, .10, .135)), egg(G, (-.13, 0, .42), (.24, .088, .105)), .06) - .005 * ridges(G.x + G.z * .4, .02)
    a, b, hoof = four(M, (.20, .34), (-.28, .38), .062, .021)
    neck = chain(G, [(.26, 0, .47, .080), (.37, 0, .58, .062)], .8, k=.05)
    skull = chain(G, [(.40, 0, .62, .068), (.48, 0, .605, .045), (.575, 0, .585, .027)], .85, k=.03)
    ear = egg(moved(M, (.375, .045, .70), pitch=-8, roll=-8), (0, 0, 0), (.012, .022, .040))
    eye = egg(M, (.452, .036, .628), (.008, .006, .007))
    nose = egg(G, (.600, 0, .592), (.011, .012, .010))
    tail = chain(G, [(-.35, 0, .47, .022), (-.46, 0, .54, .024), (-.50, 0, .65, .020), (-.44, 0, .71, .010)])
    return [(trunk, FAWN, .04), (a, FAWN, .04), (b, FAWN, .05), (hoof, FAWN, .01), (neck, FAWN, .05), (skull, FAWN, .03), (ear, DARK, .008), (eye, DARK, .002), (nose, DARK, .003), (tail, FAWN, .01)]


def lion(G):
    """A lion that sits upright on a low base, with a mane in rows of locks, as Punic and Greek masons cut them."""
    M = mirror(G)
    base = np.maximum(np.maximum(np.abs(G.x + .02) - .62, np.abs(G.y) - .30), np.abs(G.z - .07) - .075)
    rump = egg(G, (-.30, 0, .42), (.30, .235, .27))
    chest = chain(G, [(-.18, 0, .58, .22), (.06, 0, .82, .215), (.18, 0, 1.02, .20)], .9, k=.10)
    thigh = egg(M, (-.18, .17, .36), (.27, .105, .21))
    foot = chain(M, [(-.12, .205, .195, .065), (.10, .215, .185, .060)])
    toes = chain(M, [(.12, .215, .185, .070), (.17, .215, .180, .060)]) - .006 * np.cos((G.y - .215) * 95)
    fore = chain(M, [(.18, .125, .78, .095), (.25, .130, .48, .068), (.27, .130, .20, .060)])
    paw = chain(M, [(.29, .130, .185, .078), (.38, .130, .175, .062)]) - .007 * np.cos((G.y - .130) * 95)
    lock = .020 * ridges(np.abs(G.y) * .7 + G.z * .9 + .03 * np.sin(G.x * 22), .075)
    mane = join(egg(G, (.17, 0, 1.18), (.245, .245, .30)), egg(G, (.14, 0, .94), (.21, .215, .24)), .06) - lock
    skull = join(egg(G, (.33, 0, 1.27), (.155, .135, .135)), chain(G, [(.40, 0, 1.22, .095), (.50, 0, 1.205, .072)], .9, k=.03), .03)
    nose = egg(G, (.560, 0, 1.235), (.022, .036, .022))
    brow = chain(M, [(.44, .035, 1.335, .020), (.41, .095, 1.325, .018)])
    cheek = egg(M, (.505, .045, 1.185), (.052, .042, .036)) - .0025 * np.cos(G.z * 260)
    jaw = egg(G, (.475, 0, 1.125), (.062, .058, .030))
    mouth = np.maximum(np.abs(G.z - 1.152 - .25 * np.abs(G.y)) - .007, np.maximum(.46 - G.x, np.abs(G.y) - .075))
    skull = np.maximum(skull, -mouth)
    eye = egg(M, (.452, .066, 1.292), (.020, .020, .016))
    ear = egg(moved(M, (.235, .135, 1.42), pitch=-20, roll=-25), (0, 0, 0), (.030, .050, .055))
    tail = chain(G, [(-.56, .02, .26, .036), (-.54, .20, .19, .032), (-.34, .33, .19, .030), (-.08, .315, .19, .030), (.02, .30, .20, .048)])
    return [(base, STONE, .002), (rump, STONE, .08), (chest, STONE, .10), (thigh, STONE, .04), (foot, STONE, .03), (toes, STONE, .02), (fore, STONE, .05), (paw, STONE, .02), (mane, DEEP, .04), (skull, STONE, .025), (nose, DEEP, .008), (brow, STONE, .015), (cheek, STONE, .015), (jaw, STONE, .02), (eye, DEEP, .003), (ear, STONE, .012), (tail, STONE, .015)]


# name: parts, low corner, high corner, voxel, triangles (near, far)
SHAPES = {
    'donkey': (donkey, (-.95, -.50, -.01), (1.2, .50, 1.65), .0075, (8000, 700)),
    'goat': (goat, (-.62, -.25, -.01), (.75, .25, 1.08), .0052, (6000, 450)),
    'dog': (dog, (-.55, -.17, -.01), (.65, .17, .80), .0046, (6000, 450)),
    'lion': (lion, (-.68, -.42, -.01), (.66, .42, 1.55), .0072, (16000, 1200)),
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


if __name__ == '__main__':
    write(OUT, main(sys.argv[1:]), 'Chronoglobe, CC BY-SA 4.0')
    print(os.path.getsize(OUT) / 1e6, 'MB')
