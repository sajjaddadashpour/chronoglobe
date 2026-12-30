#!/usr/bin/env python3
"""The animals of the West Market, sculpted in code.

    python3 -m pip install numpy scikit-image fast-simplification embreex
    python3 tools/places/changan/sculptures.py [name ...]    # writes public/places/changan/sculptures.glb

Two-humped camel, horse, cattle, donkey and dog: bones of the first four lay among the waste of the market's bone workshop. The figures are plain
animals of ours, not copies of any tomb figure. x is the way a figure looks, y its left, z up, in metres.
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', 'persepolis')]
from sculpt import Grid, carve, chain, egg, join, mirror, moved, ridges, write  # noqa: E402
import sculptures as P  # noqa: E402  (those of Persepolis: camel, horse, bull)
_s = importlib.util.spec_from_file_location('carthage_sculptures', os.path.join(HERE, '..', 'carthage', 'sculptures.py'))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'changan', 'sculptures.glb')
SACK, ROPE, OX, OXD, PALE = (196, 172, 128), (120, 92, 62), (150, 102, 62), (96, 62, 40), (206, 178, 136)


def camel(G):
    """With a frame of poles and two bales, the load for a long road."""
    M = mirror(G)
    q = moved(M, (-.09, .50, 1.40))
    body = np.abs(q.x / .52) ** 4 + np.abs(q.y / .21) ** 4 + np.abs(q.z / .33) ** 4
    bale = (body ** .25 - 1) * .2 - .006 * ridges(q.x + .4 * q.z, .16)
    cord = np.maximum(np.abs(bale) - .012, np.minimum(np.abs(np.abs(q.x) - .26), np.abs(q.z)) - .013)
    pole = chain(M, [(-.80, .30, 1.70, .028), (.62, .30, 1.74, .026)])
    mat = np.maximum(egg(moved(G, (-.09, 0, 1.86)), (0, 0, 0), (.62, .40, .17)), 1.70 - G.z)
    return P.camel(G)[:-1] + [(mat, (128, 56, 44), .01), (bale, SACK, .004), (cord, ROPE, .002), (pole, ROPE, .004)]


def camel_rest(G):
    """Lying down, its legs folded under it, the load taken off."""
    M = mirror(G)
    up = moved(G, (0, 0, -.86))
    parts = P.camel(up)
    keep = [p for i, p in enumerate(parts) if i not in (2, 3, 4, 10)]
    fore = chain(M, [(.58, .20, .46, .15), (.86, .22, .20, .085), (.50, .24, .09, .065), (.40, .24, .08, .07)], k=.05)
    hind = chain(M, [(-.70, .22, .46, .20), (-.30, .30, .26, .12), (-.86, .30, .10, .07), (-.62, .31, .07, .07)], k=.05)
    return keep + [(fore, P.SAND, .08), (hind, P.SAND, .10)]


def ox(G):
    parts = P.humped_bull(G)
    m = {P.GREY: OX, P.HOOF: OXD, P.RED: ROPE}
    return [(p[0], m.get(p[1], p[1]), *p[2:]) for i, p in enumerate(parts) if i != 1]


SHAPES = {
    'camel': (camel, (-1.3, -.80, -.01), (2.05, .80, 2.35), .0105, (13000, 900)),
    'camel-rest': (camel_rest, (-1.3, -.50, -.01), (2.05, .50, 1.55), .010, (10000, 700)),
    'horse': (P.horse, (-1.25, -.4, -.01), (1.55, .4, 2.15), .009, (9000, 700)),
    'ox': (ox, (-1.2, -.45, -.01), (1.5, .45, 1.95), .009, (9000, 700)),
    'donkey': (C.donkey, (-.95, -.50, -.01), (1.2, .50, 1.65), .0075, (8000, 700)),
    'dog': (C.dog, (-.55, -.17, -.01), (.65, .17, .80), .0046, (6000, 450)),
}


def main(names):
    done = {}
    for name in names or SHAPES:
        fn, lo, hi, step, tris = SHAPES[name]
        s = P.Shape(fn)
        for m, tag in zip(carve(Grid(lo, hi, step), s.dist, s.paint, tris, far=(hi[2] - lo[2]) * .35), ('', '_far')):
            done[name + tag] = m
        print(name, [len(done[name + t]['f']) for t in ('', '_far')], flush=True)
    return done


if __name__ == '__main__':
    write(OUT, main(sys.argv[1:]), 'Chronoglobe, CC BY-SA 4.0')
    print(os.path.getsize(OUT) / 1e6, 'MB')
