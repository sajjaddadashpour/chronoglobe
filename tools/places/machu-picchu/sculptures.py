#!/usr/bin/env python3
"""The animals of Machu Picchu, sculpted in code.

    python3 -m pip install numpy scikit-image fast-simplification embreex
    python3 tools/places/machu-picchu/sculptures.py [name ...]    # writes public/places/machu-picchu/sculptures.glb

Llamas carried loads and gave wool and meat in the Inca state. Sizes are those of llamas of today: about 1.1 m at the shoulder and 1.7 m
at the head. Colour, coat, load and pose are ours. x is the way a figure looks, y its left, z up, in metres.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', 'persepolis')]
from sculpt import Grid, carve, chain, egg, join, mirror, moved, ridges, write  # noqa: E402
from sculptures import Shape, four  # noqa: E402  (the same way of joining parts; legs of animals)

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'machu-picchu', 'sculptures.glb')
WHITE, BROWN, DARK, CREAM, HOOF, SACK, ROPE, RED = (214, 202, 180), (122, 82, 54), (62, 46, 38), (190, 164, 128), (44, 38, 34), (170, 142, 100), (110, 84, 56), (150, 48, 40)


def wool(G, k=1.):
    """Locks of the fleece: short waves that hang down."""
    return k * (.010 * np.sin(G.x * 46 + 3 * np.sin(G.z * 21 + G.y * 9)) * np.sin(G.y * 41 + 2 * np.sin(G.z * 17)) + .008 * np.sin(G.z * 38 + 2.5 * np.sin(G.x * 27)) + .004 * ridges(G.x + .4 * np.sin(G.z * 9), .022))


def llama(tone, face=None, load=False):
    def f(G):
        M, w, face_ = mirror(G), wool(G), face or tone
        trunk = join(join(egg(G, (.24, 0, .92), (.30, .205, .235)), egg(G, (-.22, 0, .93), (.38, .215, .225)), .12), egg(G, (.0, 0, .86), (.40, .19, .20)), .08) - w
        a, b, hoof = four(M, (.33, .74), (-.40, .80), .115, .036)
        a, b = a - .6 * w * (G.z > .42), b - .6 * w * (G.z > .42)
        neck = chain(G, [(.40, 0, .98, .150), (.52, 0, 1.18, .112), (.575, 0, 1.38, .094), (.60, 0, 1.54, .086)], .92, k=.08) - .8 * w
        skull = join(chain(G, [(.60, 0, 1.60, .088), (.70, 0, 1.595, .070), (.83, 0, 1.555, .046)], .84, k=.05), egg(G, (.845, 0, 1.548), (.030, .036, .034)), .02)
        lip = egg(M, (.862, .013, 1.530), (.014, .014, .016))
        ear = chain(M, [(.575, .042, 1.67, .022), (.570, .058, 1.755, .024), (.592, .050, 1.835, .008)], .55)
        eye = egg(M, (.690, .058, 1.618), (.017, .011, .014))
        nose = egg(M, (.868, .016, 1.562), (.007, .006, .009))
        tail = chain(G, [(-.58, 0, 1.03, .060), (-.66, 0, .94, .056), (-.67, 0, .82, .030)]) - .6 * w
        parts = [(trunk, tone, .07), (a, tone, .07), (b, tone, .09), (hoof, HOOF, .012), (neck, tone, .10), (skull, face_, .035), (lip, face_, .008), (ear, face_, .012), (eye, DARK, .003), (nose, DARK, .003), (tail, tone, .04)]
        if load:  # two sacks tied over a blanket
            cloth = np.maximum(np.abs(trunk) - .016, np.maximum(np.abs(G.x) - .27, .86 - G.z))
            sack = join(egg(M, (.0, .215, .98), (.265, .125, .185)), egg(G, (0, 0, 1.17), (.20, .15, .06)), .05) - .006 * np.sin(G.x * 60) * np.sin(G.z * 60)
            tie = np.minimum(np.maximum(np.abs(sack) - .014, np.abs(G.x - .11) - .012), np.maximum(np.abs(sack) - .014, np.abs(G.x + .11) - .012))
            tuft = egg(M, (.575, .070, 1.70), (.012, .012, .030))
            parts += [(cloth, RED, .004), (sack, SACK, .012), (tie, ROPE, .003), (tuft, RED, .004)]
        return parts
    return f


def resting(tone):
    def f(G):
        M, w = mirror(G), wool(G)
        trunk = join(egg(G, (.20, 0, .36), (.34, .235, .27)), egg(G, (-.22, 0, .35), (.40, .255, .27)), .12) - w
        fold = join(chain(M, [(.36, .13, .16, .085), (.50, .13, .07, .050), (.24, .15, .05, .040)]), chain(M, [(-.36, .19, .20, .11), (-.06, .23, .08, .055), (-.30, .22, .05, .042)]), .02)
        neck = chain(G, [(.42, 0, .48, .150), (.54, 0, .68, .112), (.595, 0, .87, .094), (.62, 0, 1.02, .086)], .92, k=.08) - .8 * w
        skull = join(chain(G, [(.62, 0, 1.08, .088), (.72, 0, 1.075, .070), (.85, 0, 1.035, .046)], .84, k=.05), egg(G, (.865, 0, 1.028), (.030, .036, .034)), .02)
        ear = chain(M, [(.595, .042, 1.15, .022), (.590, .058, 1.235, .024), (.612, .050, 1.315, .008)], .55)
        eye = egg(M, (.710, .058, 1.098), (.017, .011, .014))
        nose = egg(M, (.888, .016, 1.042), (.007, .006, .009))
        tail = chain(G, [(-.60, 0, .44, .060), (-.68, 0, .32, .050), (-.68, 0, .20, .030)]) - .6 * w
        return [(trunk, tone, .07), (fold, tone, .05), (neck, tone, .10), (skull, tone, .035), (ear, tone, .012), (eye, DARK, .003), (nose, DARK, .003), (tail, tone, .04)]
    return f


# name: parts, low corner, high corner, voxel, triangles (near, far)
STAND = ((-.78, -.40, -.01), (.95, .40, 1.88), .0085, (10000, 800))
SHAPES = {
    'llama': (llama(WHITE), *STAND), 'llama-brown': (llama(BROWN, DARK), *STAND), 'llama-load': (llama(CREAM, BROWN, True), *STAND),
    'llama-rest': (resting(WHITE), (-.80, -.42, -.01), (.96, .42, 1.36), .0085, (8000, 700)), 'llama-dark': (resting(BROWN), (-.80, -.42, -.01), (.96, .42, 1.36), .0085, (8000, 700)),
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
