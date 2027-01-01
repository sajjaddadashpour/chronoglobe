#!/usr/bin/env python3
"""The animals of the hill, sculpted in code: gazelles, Mesopotamian fallow deer and a chukar partridge; for the town a donkey, goats and a dog.

    python3 -m pip install numpy scikit-image fast-simplification embreex
    python3 tools/places/one-hill/sculptures.py [name ...]    # writes public/places/one-hill/sculptures.glb

Bones of gazelle and deer are found at the Neolithic villages of the Judean hills. Size, coat and horns follow the living species; pose is ours.
x is the way a figure looks, y its left, z up, in metres.
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..', 'persepolis'), os.path.join(HERE, '..')]
from sculpt import Grid, carve, chain, egg, join, mirror, moved, near, ridges, write  # noqa: E402
from sculptures import FAR, Shape  # noqa: E402

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'one-hill', 'sculptures.glb')
FAWN, FLANK, WHITE, DARK, HORN, SAND = (150, 108, 70), (92, 62, 42), (226, 216, 198), (34, 28, 24), (62, 54, 46), (178, 138, 98)
RUST, SPOT, RIDGE, ANTLER = (148, 88, 50), (222, 200, 164), (84, 56, 38), (128, 106, 78)
GREY, BUFF, BLACK, RED = (142, 138, 138), (196, 164, 124), (28, 24, 24), (176, 40, 30)


def over(d, where, colour, lift=0.):  # paint on a surface that is already there
    return (d + FAR * (where < .5) + .0005, colour, 1e-4, -.02 - lift)


def legs(M, fore, hind, r, h):
    """Slim legs of a small runner: shoulder and hip as (x, z), foot width r, height h of the elbow line. Returns fore, hind and hooves."""
    (xs, zs), (xh, zh), y = fore, hind, r * 2.9
    a = chain(M, [(xs - .02, y * 1.1, zs, r * 3.1), (xs - .01, y, zs * .72, r * 1.9), (xs + .015, y * .92, zs * .47, r * 1.12), (xs + .010, y * .90, zs * .40, r * .86), (xs, y * .88, zs * .15, r * .72), (xs + .010, y * .88, zs * .10, r * .95), (xs + .035, y * .88, .035, r * .78)], k=.022)
    b = chain(M, [(xh + .02, y * 1.1, zh, r * 4.4), (xh + .06, y * 1.05, zh * .74, r * 3.0), (xh - .02, y, zh * .56, r * 1.6), (xh - .085, y * .94, zh * .43, r * 1.08), (xh - .070, y * .92, zh * .34, r * .86), (xh - .045, y * .9, zh * .13, r * .74), (xh - .035, y * .9, zh * .09, r * .95), (xh - .005, y * .9, .035, r * .78)], k=.024)
    hoof = np.minimum(egg(M, (xs + .045, y * .88, .018), (r * 1.7, r * .92, .026)), egg(M, (xh + .005, y * .9, .018), (r * 1.7, r * .92, .026)))
    return a, b, np.maximum(hoof, -M.z)


def head(G, M, at, pitch, k, coat, horns=None, ear=1.):
    """The head on its own axes, set at the top of the neck and tipped by pitch."""
    g, m = moved(G, at, pitch=pitch), None
    m = mirror(g)
    s = lambda *p: [tuple(v * k for v in q) for q in p]
    skull = join(chain(g, s((0, 0, 0, .048), (.075, 0, -.012, .040), (.150, 0, -.030, .026), (.192, 0, -.040, .018)), .80, k=.02 * k), egg(g, (.040 * k, 0, .012 * k), (.052 * k, .040 * k, .040 * k)), .02 * k)
    jaw = chain(g, s((.02, 0, -.036, .028), (.16, 0, -.052, .013)), .8, k=.01)
    e = chain(m, s((-.012, .034, .028, .013), (-.040, .066, .066, .021), (-.062, .088, .112, .005)), .52 if ear > .9 else .7, k=.01)
    eye = egg(m, (.058 * k, .0375 * k, .008 * k), (.0125 * k, .007 * k, .0105 * k))
    nose = egg(g, (.200 * k, 0, -.036 * k), (.010 * k, .013 * k, .010 * k))
    band = near(np.abs(g.z / k + .012 - .20 * (.10 - g.x / k)) - .0065, .008) * (g.x / k > .055) * (g.x / k < .18)
    out = [(skull, coat, .03), (jaw, WHITE if coat == FAWN else SAND, .012), (e, coat, .008), (egg(m, (-.036 * k, .070 * k, .070 * k), (.010 * k, .012 * k, .032 * k)), WHITE, .003), (eye, DARK, .002), (nose, DARK, .003)]
    if coat == FAWN:
        out += [over(skull, band, FLANK), over(skull, near(np.abs(g.z / k - .022 - .10 * (g.x / k)) - .0060, .007) * (g.x / k > .02) * (g.x / k < .15), WHITE)]
    if horns:
        out += [(chain(m, [tuple(v * k for v in q) for q in horns], k=.004), HORN if coat == FAWN else ANTLER, .004)]
    return out


BUCK = [(.004, .018, .040, .0135), (-.018, .024, .085, .0130), (-.060, .034, .150, .0115), (-.092, .042, .205, .0090), (-.096, .040, .250, .0060), (-.082, .034, .285, .0022)]


def gazelle(neck, tip, horns=None, k=1.):
    """neck: points of the neck; tip: how the head is tipped."""
    def f(G):
        M = mirror(G)
        trunk = join(join(egg(G, (.17, 0, .485), (.185, .092, .125)), egg(G, (-.10, 0, .500), (.26, .092, .108)), .07), egg(G, (-.285, 0, .525), (.125, .086, .105)), .06)
        a, b, hoof = legs(M, (.205, .44), (-.285, .49), .0145, .44)
        n = chain(G, neck, .80, k=.045)
        tail = chain(G, [(-.40, 0, .56, .016), (-.435, 0, .50, .018), (-.44, 0, .43, .008)])
        low = near(G.z - .435 - .05 * np.clip(G.x, 0, 1), .02)
        stripe = near(np.abs(G.z - .458 - .06 * G.x) - .020, .012) * (np.abs(G.x + .02) < .23)
        rump = near(np.hypot(G.x + .43, (G.z - .52) * .9) - .095, .02)
        return [(trunk, FAWN, .03), (a, FAWN, .035), (b, FAWN, .045), (hoof, DARK, .004), (n, FAWN, .05), over(trunk, low, WHITE, .001), over(trunk, stripe, FLANK, .002), over(trunk, rump, WHITE, .003), (tail, DARK, .008), *head(G, M, neck[-1][:3], tip, k, FAWN, horns)]
    return f


def gazelle_lying(G):
    M = mirror(G)
    trunk = join(join(egg(G, (.16, 0, .15), (.19, .105, .130)), egg(G, (-.10, 0, .145), (.27, .115, .125)), .07), egg(G, (-.27, 0, .15), (.14, .120, .125)), .06)
    fore = chain(M, [(.22, .075, .10, .040), (.35, .085, .035, .020), (.20, .085, .022, .014), (.12, .080, .020, .012)], k=.02)
    hind = chain(M, [(-.27, .10, .12, .066), (-.08, .145, .050, .032), (-.26, .150, .028, .016), (-.12, .160, .020, .013)], k=.02)
    n = chain(G, [(.24, 0, .20, .075), (.33, 0, .32, .050), (.375, 0, .43, .040)], .80, k=.045)
    low = near(G.z - .085, .02)
    stripe = near(np.abs(G.z - .115 - .06 * G.x) - .018, .012) * (np.abs(G.x + .02) < .23)
    return [(trunk, FAWN, .03), (np.maximum(fore, -G.z), FAWN, .02), (np.maximum(hind, -G.z), FAWN, .03), (n, FAWN, .05), over(trunk, low, WHITE, .001), over(trunk, stripe, FLANK, .002), (chain(G, [(-.40, 0, .16, .014), (-.45, .02, .08, .010)]), DARK, .008), *head(G, M, (.385, 0, .45), 4, 1., FAWN)]


# palmed antlers, a little like those of the living Mesopotamian fallow deer: broad low down, with short tines
def antler(m, k):
    beam = chain(m, [tuple(v * k for v in q) for q in [(.0, .022, .040, .016), (-.03, .060, .12, .0165), (-.075, .105, .21, .0145), (-.10, .14, .30, .0125), (-.085, .165, .39, .010), (-.05, .175, .45, .004)]], k=.006)
    brow = chain(m, [tuple(v * k for v in q) for q in [(-.004, .028, .055, .013), (.045, .045, .085, .009), (.075, .050, .125, .003)]], k=.004)
    palm = egg(moved(m, (-.070 * k, .100 * k, .205 * k), pitch=24, roll=-20), (0, 0, 0), (.036 * k, .013 * k, .075 * k))
    tine = lambda *q: chain(m, [tuple(v * k for v in p) for p in q], k=.004)
    t = np.minimum(tine((-.075, .105, .215, .012), (-.13, .115, .255, .008), (-.155, .12, .305, .003)), np.minimum(tine((-.10, .14, .30, .011), (-.15, .16, .34, .007), (-.17, .17, .385, .003)), tine((-.06, .095, .20, .012), (.0, .105, .245, .008), (.02, .11, .285, .003))))
    return np.minimum(join(np.minimum(beam, brow), palm, .02), t)


def deer(neck, tip, buck=False, k=1.25):
    def f(G):
        M = mirror(G)
        trunk = join(join(egg(G, (.25, 0, .700), (.255, .135, .180)), egg(G, (-.14, 0, .715), (.36, .135, .158)), .09), egg(G, (-.40, 0, .745), (.170, .125, .150)), .08)
        a, b, hoof = legs(M, (.30, .64), (-.40, .70), .0205, .64)
        n = chain(G, neck, .74, k=.07)
        tail = chain(G, [(-.555, 0, .80, .024), (-.60, 0, .72, .026), (-.605, 0, .62, .010)])
        low = near(G.z - .600, .035)
        line = near(np.abs(M.y) - .016, .010) * (G.z > .80)
        q, r = G.x * 1. + .35 * G.z, G.z * 1.
        row = np.floor(r / .062)
        u = q / .085 + .5 * np.mod(row, 2)
        spot = near(np.hypot((u - np.floor(u) - .5) * .085, (r / .062 - row - .5) * .062) - .0135, .006) * (G.z > .655) * (G.z < .86) * (G.x > -.52) * (G.x < .42)
        rump = near(np.hypot(G.x + .57, (G.z - .73) * .85) - .10, .02)
        H = head(G, M, neck[-1][:3], tip, k, RUST)
        if buck:
            g = mirror(moved(G, neck[-1][:3], pitch=tip))
            H.append((antler(g, k), ANTLER, .004))
        return [(trunk, RUST, .04), (a, RUST, .05), (b, RUST, .06), (hoof, DARK, .005), (n, RUST, .07), over(trunk, low, SPOT, .001), over(trunk, spot, SPOT, .002), over(trunk, line, RIDGE, .003), over(trunk, rump, WHITE, .004), (tail, RIDGE, .012), *H]
    return f


def chukar(G):
    M = mirror(G)
    body = join(egg(G, (0, 0, .135), (.105, .066, .068)), chain(G, [(-.07, 0, .135, .045), (-.17, 0, .115, .014)], .9), .04)
    neck = chain(G, [(.07, 0, .165, .042), (.105, 0, .215, .026), (.115, 0, .240, .023)], .9, k=.02)
    beak = chain(G, [(.135, 0, .243, .008), (.158, 0, .236, .003)])
    leg = chain(M, [(.005, .026, .08, .009), (.0, .026, .045, .0042), (.0, .026, .006, .0042), (.03, .028, .005, .0036)])
    bars = near(np.abs(np.mod(G.x + .3 * G.z, .026) - .013) - .0045, .004) * near(np.abs(M.y) * -1 + .036, .012) * near(np.abs(G.x) - .06, .01) * (G.z < .165)
    throat = near(np.hypot((G.x - .125) * 1.0, (G.z - .222) * .9) - .024, .004)
    rim = near(np.abs(np.hypot((G.x - .118), (G.z - .220) * .85) - .036) - .0055, .004) * (G.z < .252)
    return [(body, GREY, .02), (neck, GREY, .03), over(body, near(G.z - .115, .02), BUFF, .001), over(body, bars, BLACK, .003), over(neck, throat, WHITE, .002), over(neck, rim, BLACK, .003), (beak, RED, .002), (leg, RED, .003), (egg(M, (.127, .019, .247), (.005, .004, .005)), RED, .001)]


def fox(G):
    """A red fox, 38 cm at the shoulder: light body, thin dark legs, a fine muzzle, large ears with dark backs, a brush as long as its trunk."""
    M, red, pale, sock, tip = mirror(G), (140, 82, 46), (214, 200, 176), (52, 40, 34), (236, 228, 214)
    trunk = join(join(egg(G, (.13, 0, .295), (.135, .066, .088)), egg(G, (-.06, 0, .305), (.17, .058, .070)), .06), egg(G, (-.19, 0, .305), (.085, .062, .076)), .05)
    a = chain(M, [(.145, .046, .30, .040), (.150, .046, .20, .021), (.155, .044, .12, .0135), (.150, .044, .035, .0125), (.172, .044, .014, .0155)], k=.02)
    b = chain(M, [(-.200, .046, .31, .052), (-.165, .048, .215, .032), (-.240, .045, .145, .0155), (-.222, .045, .035, .0125), (-.200, .045, .014, .0155)], k=.02)
    neck = chain(G, [(.20, 0, .325, .066), (.275, 0, .395, .052), (.315, 0, .425, .045)], .9, k=.05)
    skull = join(egg(G, (.335, 0, .440), (.056, .050, .042)), egg(M, (.345, .034, .420), (.034, .024, .026)), .03)
    muzzle = chain(G, [(.370, 0, .428, .027), (.425, 0, .414, .0165), (.462, 0, .408, .0105)], .85, k=.02)
    ear = chain(M, [(.312, .032, .470, .022), (.306, .040, .510, .016), (.303, .046, .545, .004)], .45)
    tail = chain(G, [(-.25, 0, .325, .022), (-.34, 0, .285, .044), (-.45, 0, .215, .056), (-.555, 0, .165, .046), (-.635, 0, .150, .012)], .92, k=.03)
    low = near(G.z - .252 - .04 * np.clip(G.x, 0, 1), .02)
    return [(trunk, red, .03), over(trunk, low, pale, .002), (a, red, .04), over(a, near(G.z - .19, .03), sock, .003), (b, red, .045), over(b, near(G.z - .15, .03), sock, .003), (neck, red, .05), over(neck, near(G.z - .335 - .9 * (G.x - .20), .02), pale, .002), (skull, red, .025), (muzzle, red, .025), over(muzzle, near(G.z - .415, .008), pale, .002), over(skull, near(G.z - .418, .012), pale, .002), (ear, red, .006), (egg(M, (.296, .041, .518), (.007, .014, .030)), sock, .003), (egg(M, (.377, .030, .446), (.0065, .005, .0055)), DARK, .001), (egg(G, (.471, 0, .411), (.008, .009, .007)), DARK, .002), (tail, red, .02), over(tail, near(.535 + G.x, .02), tip, .002)]


up = [(.27, 0, .55, .085), (.355, 0, .665, .054), (.405, 0, .775, .041)]
down = [(.27, 0, .52, .082), (.385, 0, .40, .052), (.455, 0, .235, .040), (.470, 0, .135, .038)]
dup = [(.38, 0, .80, .125), (.50, 0, .965, .082), (.565, 0, 1.115, .060)]
ddown = [(.38, 0, .77, .122), (.545, 0, .60, .080), (.640, 0, .36, .060), (.665, 0, .20, .054)]


def neighbours():
    """Donkey, goat and dog of the town: the shapes made for Carthage."""
    s = importlib.util.spec_from_file_location('carthage_beasts', os.path.join(HERE, '..', 'carthage', 'sculptures.py'))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return {k: m.SHAPES[k] for k in ('donkey', 'goat', 'dog')}


# name: parts, low corner, high corner, voxel, triangles (near, far)
SHAPES = {
    'gazelle-buck': (gazelle(up, -8, BUCK), (-.48, -.15, -.01), (.66, .15, 1.10), .0044, (7920, 800)),
    'gazelle': (gazelle(up, 6), (-.48, -.15, -.01), (.66, .15, .94), .0044, (7200, 700)),
    'gazelle-graze': (gazelle(down, -52), (-.48, -.15, -.01), (.68, .15, .66), .0044, (7200, 700)),
    'gazelle-lie': (gazelle_lying, (-.50, -.20, -.01), (.62, .20, .60), .0044, (6500, 600)),
    'deer-buck': (deer(dup, -4, True), (-.66, -.36, -.01), (.86, .36, 1.74), .0066, (8640, 900)),
    'deer': (deer(dup, 4), (-.66, -.21, -.01), (.86, .21, 1.32), .0060, (7920, 800)),
    'deer-graze': (deer(ddown, -50), (-.66, -.21, -.01), (.92, .21, .96), .0060, (7920, 800)),
    'fox': (fox, (-.68, -.12, -.01), (.52, .12, .58), .0040, (7200, 600)),
    'chukar': (chukar, (-.20, -.08, -.01), (.17, .08, .28), .0024, (3600, 350)),
}
SHAPES.update(neighbours())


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
