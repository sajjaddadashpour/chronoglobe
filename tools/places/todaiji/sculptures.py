#!/usr/bin/env python3
"""Simple shapes for the walk of Todaiji: the Great Buddha as he stands there until the finely worked piece has loaded, a small Buddha of the halo, and the deer.

    python3 tools/places/todaiji/sculptures.py [name ...]    # writes public/places/todaiji/sculptures.glb

x is the way a figure looks, y its left, z up, in metres. The deer are plain animals of ours.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..'), os.path.join(HERE, '..', 'persepolis')]
import buddha as B  # noqa: E402
import sculptures as P  # noqa: E402  (Persepolis: Shape, four)
from sculpt import Grid, carve, chain, egg, join, mirror, moved, write  # noqa: E402

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'todaiji', 'sculptures.glb')
if P.__file__.startswith(HERE):  # both files are called sculptures.py
    import importlib.util
    _s = importlib.util.spec_from_file_location('persepolis_sculptures', os.path.join(HERE, '..', 'persepolis', 'sculptures.py'))
    P = importlib.util.module_from_spec(_s)
    _s.loader.exec_module(P)
COAT, BELLY, DARK, HORN = (150, 98, 56), (206, 178, 140), (44, 32, 26), (128, 104, 78)
SPOT = (226, 204, 166)


def deer(antlers=False, graze=False):
    """A sika deer in its summer coat, with rows of white spots."""
    def parts(G):
        M = mirror(G)
        trunk = join(egg(G, (.24, 0, .72), (.27, .145, .20)), egg(G, (-.16, 0, .73), (.36, .15, .18)), .09)
        fore = chain(M, [(.32, .075, .66, .070), (.30, .080, .40, .030), (.31, .080, .37, .032), (.30, .080, .08, .021)], k=.02)
        hind = chain(M, [(-.36, .08, .72, .105), (-.30, .095, .50, .055), (-.44, .09, .38, .032), (-.41, .09, .08, .022)], k=.03)
        hoof = join(chain(M, [(.30, .080, .06, .024), (.335, .080, .018, .026)]), chain(M, [(-.41, .09, .06, .025), (-.375, .09, .018, .027)]), .01)
        if graze:
            neck, H = chain(G, [(.36, 0, .78, .115), (.56, 0, .58, .075), (.68, 0, .34, .060)], .75, k=.05), moved(G, (.72, 0, .25), pitch=52)
        else:
            neck, H = chain(G, [(.36, 0, .80, .115), (.50, 0, 1.00, .075), (.56, 0, 1.17, .060)], .78, k=.05), moved(G, (.60, 0, 1.22))
        N = mirror(H)
        skull = join(egg(H, (.01, 0, 0), (.095, .056, .066)), chain(H, [(.04, 0, -.01, .050), (.17, 0, -.055, .030)], .85, k=.03), .03)
        ear = egg(moved(N, (-.055, .085, .055), yaw=-15, roll=-48), (0, 0, 0), (.022, .018, .080))
        eye = egg(N, (.045, .049, .016), (.013, .008, .012))
        nose = egg(H, (.200, 0, -.056), (.014, .020, .016))
        scut = egg(G, (-.545, 0, .77), (.035, .04, .085))
        out = [(trunk, COAT, .05), (fore, COAT, .05), (hind, COAT, .06), (hoof, DARK, .008), (neck, COAT, .07), (skull, COAT, .03), (ear, COAT, .008), (scut, BELLY, .01), (eye, DARK, .002), (nose, DARK, .003)]
        out.append((np.where(G.z < .60, trunk + .001, trunk + 9), BELLY, .0001, -.02))
        for x in np.arange(-.40, .36, .095):
            for k, z in enumerate((.86, .79, .72)):
                out.append((egg(M, (x + .045 * (k % 2), .137 + .010 * k - .10 * max(0, .2 - abs(x)) * 0, z - .02), (.020, .035, .014)) + .004, SPOT, .0005, -.004))
        if antlers:
            a = [(-.03, .035, .06, .014), (-.09, .13, .22, .012), (-.05, .20, .40, .009), (-.01, .19, .50, .004)]
            out.append((chain(N, a, k=.01), HORN, .004))
            out.append((chain(N, [(-.045, .065, .10, .011), (.04, .09, .18, .008), (.07, .09, .25, .003)], k=.01), HORN, .004))
            out.append((chain(N, [(-.075, .16, .29, .009), (-.01, .20, .35, .006), (.02, .20, .41, .003)], k=.01), HORN, .004))
        return out
    return parts


def deer_rest(G):
    """Lying down with its legs folded under it."""
    M = mirror(G)
    trunk = join(egg(G, (.22, 0, .25), (.27, .16, .19)), egg(G, (-.16, 0, .24), (.36, .19, .19)), .09)
    fore = chain(M, [(.36, .10, .20, .055), (.52, .12, .06, .028), (.34, .12, .035, .022)], k=.02)
    hind = chain(M, [(-.32, .15, .22, .095), (-.12, .21, .08, .045), (-.40, .20, .04, .025)], k=.03)
    neck, H = chain(G, [(.36, 0, .32, .110), (.47, 0, .54, .072), (.52, 0, .70, .058)], .78, k=.05), moved(G, (.56, 0, .75))
    N = mirror(H)
    skull = join(egg(H, (.01, 0, 0), (.095, .056, .066)), chain(H, [(.04, 0, -.01, .050), (.17, 0, -.055, .030)], .85, k=.03), .03)
    ear = egg(moved(N, (-.055, .085, .055), yaw=-15, roll=-48), (0, 0, 0), (.022, .018, .080))
    return [(trunk, COAT, .05), (fore, COAT, .04), (hind, COAT, .05), (neck, COAT, .07), (skull, COAT, .03), (ear, COAT, .008), (egg(N, (.045, .049, .016), (.013, .008, .012)), DARK, .002), (egg(H, (.200, 0, -.056), (.014, .020, .016)), DARK, .003)]


class Figure:
    """The Great Buddha, whole, in the plain colour of its metal."""
    def __init__(self, state, rgb, face=None, k=1.):
        self.state, self.rgb, self.face, self.k = state, rgb, face, k

    def dist(self, G):
        q = B.Points.__new__(B.Points)
        q.x, q.y, q.z = G.x / self.k, G.y / self.k, G.z / self.k
        return B.whole(q, self.state) * self.k

    def paint(self, G, n):
        c = np.tile(np.array(self.rgb, float), (len(n), 1))
        if self.face:
            q = np.stack([G.x, G.y, G.z], 1) / self.k
            c[(q[:, 2] > 10.6) & (q[:, 0] > -.6) & (q[:, 2] < 14.2)] = self.face
        return c


SHAPES = {
    'greatbuddha': (Figure('new', (176, 112, 70), (236, 182, 88)), (-5, -7.4, -.1), (7.6, 7.4, 16.2), .10, (9000, 2600)),
    'greatbuddha-now': (Figure('now', (92, 88, 74)), (-5, -7.4, -.1), (7.6, 7.4, 16.2), .10, (9000, 2600)),
    'smallbuddha': (Figure('now', (255, 255, 255), None, .135), (-.7, -1.02, -.02), (1.05, 1.02, 2.2), .016, (3000, 600)),
    'deer': (deer(), (-.65, -.32, -.01), (.86, .32, 1.42), .0062, (6000, 450)),
    'stag': (deer(antlers=True), (-.65, -.32, -.01), (.86, .32, 1.78), .0062, (6800, 520)),
    'deer-graze': (deer(graze=True), (-.65, -.32, -.01), (.98, .32, 1.0), .0062, (6000, 450)),
    'deer-rest': (deer_rest, (-.62, -.36, -.01), (.82, .36, .98), .0060, (5000, 400)),
}


def main(names):
    done = {}
    for name in names or SHAPES:
        fn, lo, hi, step, tris = SHAPES[name]
        s = fn if isinstance(fn, Figure) else P.Shape(fn)
        for m, tag in zip(carve(Grid(lo, hi, step), s.dist, s.paint, tris, far=(hi[2] - lo[2]) * .35), ('', '_far')):
            done[name + tag] = m
        print(name, [len(done[name + t]['f']) for t in ('', '_far')], flush=True)
    return done


if __name__ == '__main__':
    write(OUT, main(sys.argv[1:]), 'Chronoglobe, CC BY-SA 4.0')
    print(os.path.getsize(OUT) / 1e6, 'MB')
