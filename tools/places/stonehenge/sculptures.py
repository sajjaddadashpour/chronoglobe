#!/usr/bin/env python3
"""The animals of Durrington Walls, sculpted in code.

    python3 -m pip install numpy scikit-image fast-simplification embreex
    python3 tools/places/stonehenge/sculptures.py [name ...] [--look]    # writes public/places/stonehenge/sculptures.glb

Pigs of the time were lean, long in the leg and the snout, and bristly, closer to a wild boar than to a pig of today; oxen were smaller
than ours; dogs were of middle size. Their bones say so much. Colour, coat and pose are ours. x is the way a figure looks, y its left, z up, in metres.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', 'persepolis')]
from sculpt import Grid, carve, chain, egg, join, mirror, moved, ridges, write  # noqa: E402
from sculptures import Shape, four  # noqa: E402  (the same way of joining parts; legs of animals)

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'stonehenge', 'sculptures.glb')
BRISTLE, DARK, PINK, HORN, RED, CREAM, GREY, TAN, ROAST, CRUST = (96, 74, 56), (38, 31, 27), (150, 108, 92), (150, 138, 116), (118, 72, 46), (196, 172, 136), (120, 108, 94), (128, 96, 66), (112, 58, 28), (56, 32, 20)


def pig(tone, k=1.):
    def f(G):
        M = mirror(G)
        rough = .007 * ridges(G.x * .8 + G.z * .5 + .2 * np.sin(G.y * 20), .026)
        trunk = join(egg(G, (.20, 0, .50), (.30, .165, .21)), egg(G, (-.20, 0, .49), (.34, .165, .205)), .10) - rough
        a, b, hoof = four(M, (.28, .42), (-.36, .44), .095, .032)
        neck = chain(G, [(.36, 0, .53, .175), (.54, 0, .52, .135)], .8, k=.08) - rough
        skull = join(chain(G, [(.56, 0, .53, .118), (.70, 0, .465, .078), (.86, 0, .40, .046)], .82, k=.05), egg(G, (.885, 0, .392), (.022, .042, .040)), .015)
        nose = np.minimum(egg(M, (.902, .016, .394), (.012, .009, .012)), 1)
        ear = egg(moved(M, (.54, .10, .645), pitch=-28, roll=-22), (0, 0, 0), (.022, .040, .072))
        eye = egg(M, (.665, .066, .515), (.013, .009, .010))
        tusk = chain(M, [(.80, .046, .37, .010), (.825, .062, .40, .005)])
        mane = chain(G, [(-.10, 0, .70, .018), (.20, 0, .72, .028), (.44, 0, .69, .024)], .5) - .012 * ridges(G.x * 1.2 + G.z, .024)
        tail = chain(G, [(-.53, 0, .56, .016), (-.60, 0, .47, .012), (-.60, 0, .36, .016)])
        return [(trunk, tone, .05), (a, tone, .05), (b, tone, .07), (hoof, DARK, .01), (neck, tone, .08), (skull, tone, .05), (nose, DARK, .002), (ear, tone, .012), (eye, DARK, .003), (tusk, CREAM, .003), (mane, DARK, .02), (tail, DARK, .01)]
    return f


def lying_pig(G):
    M = mirror(G)
    rough = .007 * ridges(G.x * .8 + G.z * .5 + .2 * np.sin(G.y * 20), .026)
    trunk = join(egg(G, (.18, 0, .19), (.30, .20, .20)), egg(G, (-.20, 0, .19), (.36, .21, .20)), .10) - rough
    fore = chain(M, [(.28, .15, .16, .06), (.46, .17, .05, .036), (.60, .16, .035, .030)])
    hind = chain(M, [(-.34, .18, .18, .09), (-.10, .24, .07, .05), (-.02, .23, .035, .032)])
    neck = chain(G, [(.36, 0, .22, .17), (.52, 0, .20, .13)], .8, k=.08) - rough
    skull = join(chain(G, [(.55, 0, .20, .115), (.70, 0, .125, .076), (.86, 0, .065, .046)], .82, k=.05), egg(G, (.885, 0, .062), (.022, .042, .040)), .015)
    ear = egg(moved(M, (.53, .10, .31), pitch=-28, roll=-22), (0, 0, 0), (.022, .040, .072))
    eye = egg(M, (.665, .066, .18), (.013, .008, .006))
    mane = chain(G, [(-.10, 0, .39, .018), (.20, 0, .40, .026), (.42, 0, .37, .022)], .5) - .012 * ridges(G.x * 1.2 + G.z, .024)
    return [(trunk, BRISTLE, .05), (fore, BRISTLE, .05), (hind, BRISTLE, .06), (neck, BRISTLE, .08), (skull, BRISTLE, .05), (ear, BRISTLE, .012), (eye, DARK, .003), (mane, DARK, .02)]


def roast(G):
    """A whole pig on the spit: the pole runs through it at z = 0."""
    M = mirror(G)
    skin = .004 * ridges(G.x + .3 * np.sin(G.y * 25), .035) + .003 * np.sin(G.x * 60) * np.sin(G.y * 70)
    trunk = join(egg(G, (.20, 0, -.03), (.30, .155, .175)), egg(G, (-.18, 0, -.03), (.32, .155, .17)), .10) - skin
    fore = chain(M, [(.32, .09, -.12, .065), (.46, .08, -.22, .036), (.60, .06, -.20, .022)])
    hind = chain(M, [(-.36, .09, -.08, .085), (-.52, .09, -.17, .042), (-.70, .06, -.14, .024)])
    skull = join(chain(G, [(.42, 0, .0, .14), (.58, 0, .01, .105), (.74, 0, -.02, .068), (.88, 0, -.05, .042)], .82, k=.05), egg(G, (.90, 0, -.052), (.02, .038, .036)), .015)
    ear = egg(moved(M, (.56, .09, .10), pitch=-40, roll=-30), (0, 0, 0), (.016, .032, .055))
    tie = np.minimum(np.maximum(np.abs(trunk) - .012, np.abs(G.x - .05) - .012), np.maximum(np.abs(trunk) - .012, np.abs(G.x + .22) - .012))
    return [(trunk, ROAST, .04), (fore, ROAST, .05), (hind, ROAST, .06), (np.minimum(chain(M, [(.59, .06, -.20, .024), (.66, .055, -.19, .022)]), chain(M, [(-.69, .06, -.14, .026), (-.76, .055, -.13, .023)])), CRUST, .01), (skull, ROAST, .06), (ear, CRUST, .01), (tie, CREAM, .003)]


def ox(G):
    M = mirror(G)
    trunk = join(join(egg(G, (.38, 0, .92), (.42, .27, .34)), egg(G, (-.36, 0, .90), (.56, .29, .33)), .16), egg(G, (.36, 0, 1.18), (.30, .13, .14)), .10) - .004 * ridges(G.x + G.z * .6, .03)
    a, b, hoof = four(M, (.50, .80), (-.72, .84), .145, .058)
    neck = chain(G, [(.62, 0, 1.02, .24), (.88, 0, 1.12, .165), (1.02, 0, 1.17, .135)], .62, k=.08)
    dewlap = chain(G, [(.60, 0, .74, .06), (.84, 0, .88, .05), (.98, 0, 1.02, .035)], .4)
    skull = join(chain(G, [(1.04, 0, 1.20, .135), (1.20, 0, 1.07, .105), (1.38, 0, .91, .070)], .82, k=.05), egg(G, (1.40, 0, .885), (.060, .068, .055)), .03)
    ear = egg(moved(M, (1.03, .19, 1.19), roll=-18), (0, 0, 0), (.022, .085, .042))
    horn = chain(M, [(1.06, .08, 1.30, .040), (1.10, .24, 1.36, .034), (1.18, .32, 1.46, .022), (1.21, .31, 1.56, .008)])
    eye = egg(M, (1.17, .098, 1.14), (.020, .012, .016))
    nose = egg(M, (1.445, .028, .905), (.012, .012, .010))
    tail = chain(G, [(-.90, 0, 1.06, .030), (-.98, 0, .80, .020), (-.97, 0, .50, .036), (-.96, 0, .38, .022)])
    return [(trunk, RED, .08), (a, RED, .08), (b, RED, .10), (hoof, DARK, .02), (neck, RED, .12), (dewlap, RED, .06), (skull, RED, .06), (ear, RED, .015), (horn, HORN, .01), (eye, DARK, .004), (nose, DARK, .003), (tail, DARK, .02)]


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
    return [(trunk, TAN, .04), (a, TAN, .04), (b, TAN, .05), (hoof, TAN, .01), (neck, TAN, .05), (skull, TAN, .03), (ear, BRISTLE, .008), (eye, DARK, .002), (nose, DARK, .003), (tail, TAN, .01)]


# name: parts, low corner, high corner, voxel, triangles (near, far)
SHAPES = {
    'pig': (pig(BRISTLE), (-.68, -.25, -.01), (.95, .25, .80), .0058, (9000, 700)),
    'pig-pale': (pig(PINK), (-.68, -.25, -.01), (.95, .25, .80), .0058, (9000, 700)),
    'pig-lie': (lying_pig, (-.62, -.34, -.01), (.95, .34, .50), .0058, (8000, 600)),
    'pig-spit': (roast, (-.82, -.22, -.30), (.96, .22, .22), .0055, (9000, 700)),
    'ox': (ox, (-1.05, -.45, -.01), (1.50, .45, 1.62), .0095, (11000, 900)),
    'dog': (dog, (-.55, -.17, -.01), (.65, .17, .80), .0046, (7000, 500)),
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
