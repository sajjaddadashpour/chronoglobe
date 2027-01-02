"""One-humped camels, standing and lying down, for the age of Umar (about 638 CE). Puts them into sculptures.glb beside the other animals.

    PYTHONPATH=... python3 tools/places/one-hill/dromedaries.py

The body is the camel of Persepolis with one hump instead of two, longer neck wool left off, and a plain saddle cloth of goat hair. Size and coat follow the living animal; pose is ours.
"""
import os
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'persepolis'), os.path.join(HERE, '..')]
from sculpt import Grid, carve, chain, egg, join, mirror, moved, ridges, write  # noqa: E402
import importlib.util as U  # noqa: E402

spec = U.spec_from_file_location('sculptures', os.path.join(HERE, '..', 'persepolis', 'sculptures.py'))
P = sys.modules['sculptures'] = U.module_from_spec(spec)
spec.loader.exec_module(P)

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'one-hill', 'sculptures.glb')
COAT, DEEP, CLOTH, BAND = (186, 148, 104), (150, 112, 76), (62, 50, 42), (150, 60, 44)


def standing(G, legs=True):
    parts = P.camel(G)
    trunk, _, a, b, hoof, neck, head, ear, eye, _, tail, rope, _ = [p[0] for p in parts]
    hump = join(egg(moved(G, (-.10, 0, 1.92)), (0, 0, 0), (.34, .17, .36)), egg(G, (-.10, 0, 1.74), (.56, .24, .22)), .10) - .008 * ridges(G.x + G.y, .05)
    cloth = np.maximum(np.maximum(np.abs(join(trunk, hump, .08)) - .022, np.abs(G.x + .10) - .42 + .05 * np.abs(G.y)), 1.34 - G.z)
    band = np.maximum(np.maximum(np.abs(join(trunk, hump, .08)) - .028, np.minimum(np.abs(np.abs(G.x + .10) - .30), np.abs(np.abs(G.x + .10) - .22)) - .016), 1.35 - G.z)
    out = [(trunk, COAT, .06), (hump, DEEP, .12), (neck, COAT, .12), (head, COAT, .05), (ear, DEEP, .02), (eye, P.BLACK, .004), (tail, DEEP, .03), (rope, BAND, .003), (cloth, CLOTH, .004), (band, BAND, .003)]
    return out + ([(a, COAT, .08), (b, COAT, .10), (hoof, P.HOOF, .02)] if legs else [])


def resting(G):
    M = mirror(G)
    fore = chain(M, [(.58, .20, .46, .15), (.86, .22, .20, .085), (.50, .24, .09, .065), (.40, .24, .08, .07)], k=.05)
    hind = chain(M, [(-.70, .22, .46, .20), (-.30, .30, .26, .12), (-.86, .30, .10, .07), (-.62, .31, .07, .07)], k=.05)
    return standing(moved(G, (0, 0, -.86)), False) + [(fore, COAT, .08), (hind, COAT, .10)]


SHAPES = {'dromedary': (standing, (-1.3, -.55, -.01), (2.1, .55, 2.42), .0105, (9000, 700)), 'dromedary-rest': (resting, (-1.3, -.55, -.01), (2.1, .55, 1.58), .010, (8000, 600))}

if __name__ == '__main__':
    done = {}
    for name, (fn, lo, hi, step, tris) in SHAPES.items():
        s = P.Shape(fn)
        for m, tag in zip(carve(Grid(lo, hi, step), s.dist, s.paint, tris, far=(hi[2] - lo[2]) * .35), ('', '_far')):
            done[name + tag] = m
        print(name, flush=True)
    s = U.spec_from_file_location('emperors', os.path.join(HERE, 'emperors.py'))
    E = U.module_from_spec(s)
    s.loader.exec_module(E)
    with tempfile.TemporaryDirectory() as d:
        write(d + '/new.glb', done, 'Chronoglobe, CC BY-SA 4.0')
        E.join(OUT, d + '/new.glb')
    print(os.path.getsize(OUT) / 1e6, 'MB')
