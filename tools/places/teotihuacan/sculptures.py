#!/usr/bin/env python3
"""Stone carvings of the Pyramid of the Sun, sculpted in code: heads of a cat and of a feathered serpent for its platforms, and the old god of fire.

    python3 tools/places/teotihuacan/sculptures.py [name ...]    # writes public/places/teotihuacan/sculptures.glb

Known: heavy stone sculptures of cats, feathered serpents and beings of fantasy stood on the platforms (Sarabia 2020). The old god of fire found in 2012 in
a pit on the top is of grey andesite, 58 cm high and about 190 kg, with some of its paint left. These shapes are ours, in the manner of the city;
they copy no single piece. x is the way a figure looks, y its left, z up, in metres.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', 'persepolis')]
from sculpt import Grid, carve, chain, egg, join, mirror, moved, ridges, write  # noqa: E402
from sculptures import Shape  # noqa: E402

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'teotihuacan', 'sculptures.glb')
STONE, RED, PALE, GREEN, DARK, OCHRE, GREY = (150, 116, 96), (150, 52, 38), (226, 214, 190), (70, 128, 104), (44, 34, 30), (206, 150, 62), (138, 134, 128)


def plumes(G, r0, r1, n, x0=.0):
    """A collar of feathers that stands flat against the wall behind a head."""
    r, a = np.hypot(G.y, G.z), np.arctan2(G.z, G.y)
    k = (a / (2 * np.pi) * n) % 1 - .5
    half = np.pi * r / n
    tip = r1 - .10 * np.abs(k * 2) ** 2.4
    d = np.maximum(np.maximum(r - tip, r0 - r), np.abs(G.x - x0 - .055 + .05 * (r - r0) / (r1 - r0)) - .055 + .030 * np.abs(k * 2) ** 3)
    rib = .008 * np.exp(-(k * half * 2 / .010) ** 2) + .004 * np.sin(r * 130 + np.abs(k) * 9)
    return d - rib


def jaguar(G):
    M = mirror(G)
    ring = plumes(G, .30, .72, 22)
    rim = np.hypot(np.hypot(G.y, G.z) - .335, G.x - .10) - .038
    skull = join(egg(G, (.18, 0, .03), (.30, .275, .26)), egg(M, (.30, .15, -.06), (.14, .12, .13)), .07)
    muzzle = join(egg(M, (.44, .070, -.045), (.125, .085, .075)), egg(G, (.44, 0, -.01), (.12, .075, .07)), .04)
    nose = join(egg(G, (.555, 0, .022), (.032, .070, .032)), chain(M, [(.535, .020, .060, .012), (.500, .075, .050, .012)]), .015)
    brow = chain(M, [(.435, .040, .120, .026), (.405, .125, .165, .032), (.320, .215, .135, .028), (.255, .255, .060, .018)], k=.02)
    eye = egg(M, (.392, .130, .088), (.044, .062, .050))
    pupil = egg(M, (.432, .128, .088), (.012, .026, .028))
    spot = np.minimum.reduce([egg(M, c, (.030, .030, .030)) for c in ((.30, .235, .02), (.37, .205, -.03), (.22, .245, .13), (.30, .10, .255), (.20, .05, .285), (.33, .03, .235), (.24, .265, -.06), (.10, .13, .29), (.44, .165, -.06))])
    ear = egg(moved(M, (.12, .205, .270), roll=-22), (0, 0, 0), (.055, .075, .088))
    inner = egg(moved(M, (.165, .208, .272), roll=-22), (0, 0, 0), (.035, .044, .055))
    ear = np.maximum(ear, -inner)
    jaw = join(egg(G, (.36, 0, -.225), (.155, .125, .045)), egg(M, (.24, .12, -.17), (.09, .06, .09)), .04)
    maw = egg(G, (.44, 0, -.150), (.18, .150, .075))
    skull = np.maximum(skull, -maw)
    fang = np.minimum(chain(M, [(.505, .088, -.080, .030), (.515, .086, -.215, .008)]), chain(M, [(.450, .100, -.215, .025), (.455, .100, -.110, .008)]))
    teeth = np.maximum(np.abs(G.z + .110) - .020, np.maximum(np.abs(np.hypot(G.x - .40, G.y * 1.15) - .115) - .016, .44 - G.x)) + .010 * (np.abs(np.sin(G.y * 95)) < .25)
    tongue = join(egg(G, (.42, 0, -.190), (.15, .060, .024)), chain(M, [(.545, .020, -.205, .034), (.570, .034, -.300, .028), (.560, .044, -.350, .012)], .8), .03)
    whisk = -.0035 * ridges(M.z + .3 * M.x, .030)
    return [(ring, GREEN, .004), (rim, OCHRE, .004), (skull, STONE, .03), (muzzle + whisk, STONE, .02), (nose, DARK, .008), (spot, DARK, .001), (brow, RED, .005), (ear, STONE, .02), (jaw, STONE, .02), (tongue, RED, .004), (fang, PALE, .003), (teeth, PALE, .003), (eye, PALE, .004), (pupil, DARK, .002)]


def serpent(G):
    M = mirror(G)
    ring = plumes(G, .30, .72, 18)
    rim = np.hypot(np.hypot(G.y, G.z) - .335, G.x - .10) - .038
    skull = join(egg(G, (.16, 0, .05), (.26, .25, .22)), chain(G, [(.24, 0, .03, .19), (.46, 0, .015, .145), (.60, 0, .055, .100)], 1.0, k=.05), .07)
    snout = egg(G, (.665, 0, .115), (.070, .085, .050))
    scale = .006 * np.cos(M.x * 62 + np.cos(M.y * 58) * .9) * np.cos(M.y * 58)
    nostril = egg(M, (.700, .046, .135), (.026, .018, .014))
    snout = np.maximum(snout, -nostril)
    t = np.arctan2(M.z - .175, M.x - .32)
    r = np.hypot(M.z - .175, M.x - .32)
    curl = np.maximum(np.abs(r - .052 - .010 * t) - .020, np.abs(M.y - .150) - .060)       # the rolled brow over the eye
    eye = egg(M, (.365, .150, .085), (.044, .040, .040))
    pupil = egg(M, (.385, .184, .085), (.020, .010, .020))
    maw = egg(G, (.52, 0, -.115), (.24, .15, .060))
    skull = np.maximum(skull, -maw)
    jaw = join(chain(G, [(.18, 0, -.160, .100), (.44, 0, -.205, .062), (.58, 0, -.190, .046)], 1.5, k=.04), egg(M, (.18, .16, -.10), (.10, .06, .11)), .05)
    fang = np.minimum.reduce([chain(M, [(x, y, -.070, .026), (x - .030, y, -.150, .018), (x - .075, y, -.185, .006)]) for x, y in ((.610, .060), (.510, .105), (.420, .130))])
    tongue = join(egg(G, (.50, 0, -.160), (.16, .055, .020)), chain(M, [(.640, .020, -.175, .030), (.680, .040, -.270, .024), (.720, .055, -.300, .010)], .9), .03)
    return [(ring, GREEN, .004), (rim, RED, .004), (skull - scale, STONE, .03), (snout, STONE, .025), (curl, GREEN, .010), (jaw, STONE, .03), (tongue, RED, .004), (fang, PALE, .003), (eye, PALE, .004), (pupil, DARK, .002)]


def huehue(G):
    """The old god sits with crossed legs, bent under the fire bowl on his head."""
    M = mirror(G)
    g = moved(M, (0, 0, 0))
    base = np.maximum(np.hypot(G.x / 1.05, G.y / 1.15) - .185, np.maximum(-G.z, G.z - .030))
    shin = chain(M, [(.055, .165, .075, .044), (.150, .080, .068, .040), (.165, -.010, .060, .032)], .95, k=.02)
    thigh = chain(M, [(-.060, .080, .085, .062), (.055, .170, .085, .046)], k=.03)
    body = join(egg(G, (-.055, 0, .165), (.082, .105, .110)), egg(G, (.000, 0, .245), (.085, .112, .062)), .05) - .0035 * ridges(G.z + .2 * np.abs(G.y), .026) * (np.abs(G.y) < .09)
    arm = chain(M, [(-.005, .120, .255, .036), (-.010, .165, .165, .030), (.095, .160, .125, .026)], k=.02)
    fist = egg(M, (.120, .158, .130), (.034, .030, .030)) - .003 * ridges(M.y, .016)
    head = join(egg(G, (.055, 0, .335), (.086, .088, .086)), egg(G, (.090, 0, .285), (.052, .052, .034)), .02)
    ear = np.maximum(egg(M, (.030, .098, .325), (.020, .022, .048)), -egg(M, (.050, .112, .312), (.030, .011, .011)))
    spool = np.maximum(np.hypot(M.x - .040, M.z - .305) - .030, np.abs(M.y - .112) - .012)
    nose = join(chain(G, [(.132, 0, .372, .012), (.162, 0, .325, .018)], k=.01), egg(M, (.150, .015, .318), (.014, .012, .011)), .008)
    brow = chain(M, [(.138, .012, .378, .010), (.128, .048, .384, .010), (.104, .076, .362, .008)], k=.008)
    eye = egg(M, (.127, .038, .352), (.012, .021, .010))
    wrinkle = np.minimum.reduce([chain(M, [(.142, .026 + .012 * i, .322 - .004 * i, .0045), (.136 - .004 * i, .040 + .014 * i, .292, .0045), (.120, .036 + .012 * i, .268, .004)], k=.004) for i in range(3)])
    mouth = np.maximum(egg(G, (.140, 0, .280), (.022, .034, .009)), .0)
    tooth = egg(M, (.142, .020, .279), (.007, .007, .009))
    neck = chain(G, [(.010, 0, .27, .060), (.045, 0, .31, .060)])
    z = G.z - .400
    R = np.hypot(G.x - .035, G.y)
    bowl = np.maximum(np.maximum(R - .160 - .012 * np.clip(z / .16, 0, 1), -z), z - .165)
    bowl = np.maximum(bowl, -np.maximum(R - .130, .055 - z))
    a = np.arctan2(G.y, G.x - .035)
    k = (a / (2 * np.pi) * 8) % 1 - .5
    u, w = k * .98 / 1.0 * .13, z - .088
    lozenge = np.abs(np.abs(u) / .040 + np.abs(w) / .042 - 1) * .026 - .0055                 # the eye of fire, between upright bars
    bars = np.abs(np.abs(u) - .054) - .0042
    band = np.maximum(np.minimum(np.minimum(lozenge, bars), np.hypot(u, w) - .012), np.maximum(np.abs(w) - .058, np.abs(R - .172) - .011))
    lip = np.minimum(np.hypot(R - .170, z - .158) - .013, np.hypot(R - .160, z - .008) - .011)
    void = head
    head = np.maximum(head, -egg(M, (.142, .038, .350), (.014, .023, .012)))
    return [(base, GREY, .002), (thigh, GREY, .02), (shin, GREY, .015), (body, GREY, .03), (arm, GREY, .02), (fist, GREY, .008), (neck, GREY, .03), (head, GREY, .02), (ear, GREY, .006), (spool, RED, .003), (brow, GREY, .006), (nose, GREY, .006), (wrinkle, GREY, .005), (eye, PALE, .002),
            (tooth, PALE, .002), (bowl, GREY, .012), (lip, RED, .004), (band, RED, .003)] + ([] if mouth is None or void is None or g is None else [])


SHAPES = {'jaguar': (jaguar, (-.02, -.76, -.76), (.62, .76, .76), .0085, (9000, 900)), 'serpent': (serpent, (-.02, -.76, -.76), (.76, .76, .76), .0085, (9000, 900)), 'huehue': (huehue, (-.22, -.24, -.004), (.24, .24, .585), .0032, (26000, 1500))}


def main(names):
    done = {}
    for name in names or SHAPES:
        fn, lo, hi, step, tris = SHAPES[name]
        s = Shape(fn)
        for m, tag in zip(carve(Grid(lo, hi, step), s.dist, s.paint, tris, far=(hi[2] - lo[2]) * .35, floor=name == 'huehue'), ('', '_far')):
            done[name + tag] = m
        print(name, [len(done[name + t]['f']) for t in ('', '_far')], flush=True)
    return done


if __name__ == '__main__':
    write(OUT, main(sys.argv[1:]), 'Chronoglobe, CC BY-SA 4.0')
    print(os.path.getsize(OUT) / 1e6, 'MB')
