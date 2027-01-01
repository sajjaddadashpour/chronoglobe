#!/usr/bin/env python3
"""The animals of the founding day: a harnessed horse, a long-horned ox, a short-horned ox and a goose. founders.py packs them with the people.

What is known: the king's chariot (boundary stelae K, M and X), long- and short-horned cattle and fowl among the offerings (the same).
The harness, plumes and hanging cloth follow horses as Egyptians drew them in these years; coats, colours and sizes are ours.
All face +x, stand on z = 0 and are sculpted in code (sculpt.py): nothing is scanned or copied from a photograph.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..')]
from sculpt import Grid, chain, egg, join, marching_cubes, mirror, moved, ridges, Points, fast_simplification  # noqa: E402

BAY, BLACK, HOOF, GOLD, RED, BLUE, LINEN = (122, 76, 50), (40, 32, 30), (74, 62, 52), (216, 168, 72), (156, 48, 38), (40, 74, 142), (232, 222, 198)
CREAM, BROWN, HORN, PINK = (222, 208, 182), (112, 70, 46), (178, 160, 128), (190, 142, 122)


def legs(M, fore, hind, y, r, hock=.12):
    """Two pairs of jointed legs. fore, hind: (x, height of the joint with the body)."""
    x, z = fore
    f = chain(M, [(x, y, z, r * 2.0), (x + .01, y, z * .74, r * 1.45), (x + .015, y, z * .47, r * 1.0), (x + .005, y, z * .30, r * .62), (x, y, z * .13, r * .66), (x + .03, y, .055, r * .74)], k=.035)
    x, z = hind
    h = chain(M, [(x, y, z, r * 2.7), (x + .06, y, z * .72, r * 1.9), (x - hock * .4, y, z * .50, r * 1.05), (x - hock, y, z * .44, r * .92), (x - hock * .85, y, z * .24, r * .64), (x - hock * .8, y, z * .11, r * .70), (x - hock * .55, y, .055, r * .76)], k=.035)
    def hoof(x):
        return np.maximum(np.hypot((M.x - x - .012 + (M.z - .03) * .35) * .92, M.y - y) - r * 1.02 + (M.z - .03) * .28, np.maximum(-M.z, M.z - .066))
    return f, h, np.minimum(hoof(fore[0] + .03), hoof(hind[0] - hock * .55))


def horse(G):
    M = mirror(G)
    trunk = join(egg(G, (.36, 0, 1.03), (.36, .225, .30)), egg(G, (-.10, 0, 1.01), (.55, .245, .27)), .12)
    trunk = join(trunk, egg(G, (-.50, 0, 1.08), (.34, .245, .28)), .12)
    trunk = join(trunk, egg(M, (-.52, .12, 1.00), (.22, .13, .25)), .06)  # the muscle of the hind quarter
    trunk = join(trunk, egg(M, (.42, .11, .98), (.17, .12, .26)), .05)  # the shoulder
    a, b, hoof = legs(M, (.42, .88), (-.54, .96), .135, .047)
    neck = chain(G, [(.46, 0, 1.13, .22), (.66, 0, 1.40, .155), (.78, 0, 1.62, .118), (.83, 0, 1.72, .105)], .58, k=.08)  # carried high, as the drawings have it
    head = chain(G, [(.84, 0, 1.75, .118), (.98, 0, 1.655, .108), (1.14, 0, 1.50, .070), (1.25, 0, 1.40, .056)], .70, k=.045)
    head = join(head, egg(M, (.96, .035, 1.615), (.085, .045, .085)), .03)  # cheek
    head = join(head, egg(G, (1.265, 0, 1.385), (.055, .050, .052)), .03)
    nostril = egg(M, (1.302, .032, 1.402), (.016, .010, .013))
    head = np.maximum(head, -(nostril + .001))
    mouth = np.maximum(np.abs((G.z - 1.352) - (G.x - 1.26) * -.25) - .0035, 1.20 - G.x)
    head = np.maximum(head, -mouth)
    ear = egg(moved(M, (.815, .052, 1.895), pitch=14), (0, 0, 0), (.022, .018, .068))
    eye = egg(M, (1.005, .076, 1.695), (.020, .012, .016))
    lid = egg(M, (1.003, .074, 1.706), (.028, .012, .016))
    mane = chain(G, [(.36, 0, 1.345, .035), (.55, 0, 1.56, .045), (.69, 0, 1.755, .045), (.80, 0, 1.855, .036), (.90, 0, 1.79, .022)], .42) - .010 * ridges(G.x + G.z * .9, .034)
    tail = chain(G, [(-.80, 0, 1.24, .040), (-.93, 0, 1.12, .055), (-.98, 0, .84, .072), (-.965, 0, .50, .055), (-.95, 0, .36, .015)]) - .003 * ridges(G.y + G.x * .3, .05)
    band = lambda d, c, n, w, t=.009: np.maximum(np.abs(d) - t, np.abs((G.x - c[0]) * n[0] + (G.z - c[1]) * n[1]) - w)
    body = join(trunk, neck, .1)
    straps = np.minimum.reduce([band(head, (1.175, 1.465), (.74, -.67), .011), band(head, (.985, 1.655), (.62, -.78), .012), np.maximum(np.maximum(np.abs(head) - .008, np.abs((G.z - 1.60) + (G.x - 1.06) * .92 - .012) - .010), np.maximum(.95 - G.x, G.x - 1.19))])
    blinker = np.maximum(np.maximum(np.abs(M.y - .088 - (M.x - 1.0) * .05) - .0045, np.hypot((M.x - 1.025) * .9, M.z - 1.688) - .042), 0 * M.x - 1)
    plate = egg(G, (.905, 0, 1.845), (.026, .030, .030))
    plume = [chain(G, [(.905, 0, 1.87, .014), (.90 - .02 * i, .012 * i, 2.02, .042), (.865 - .05 * i, .020 * i, 2.17, .050), (.79 - .06 * i, .028 * i, 2.235, .026)], .5) - .007 * ridges(G.z * 1.2 + G.x + i, .021) for i in (-1, 0, 1)]
    neckband = band(body, (.555, 1.235), (.86, -.50), .040, .012)
    girth = np.maximum(band(trunk, (.20, 1.0), (.995, -.05), .030, .010), G.z - 1.30)
    yoke = np.minimum(chain(M, [(.245, .01, 1.435, .022), (.24, .13, 1.385, .024), (.235, .235, 1.22, .022), (.235, .262, 1.10, .020)]), egg(G, (.245, 0, 1.485), (.034, .034, .045)))
    pad = np.maximum(np.abs(trunk) - .018, np.maximum(np.abs(G.x - .235) - .085, 1.18 - G.z))
    cloth = np.maximum(np.maximum(np.abs(trunk - .006) - .010, np.abs(G.x + .235) - .335), .86 + .02 * np.sin(G.x * 60) * 0 - G.z)
    fringe = np.maximum(cloth - .004 * ridges(G.x, .018), G.z - .915)
    k = np.floor((G.z - .915) / .075)
    stripe = np.where(np.abs(((G.z - .915) / .075) % 1 - .5) > .36, 1., 0.)
    edge = np.maximum(np.abs(np.abs(G.x + .235) - .315) - .020, .915 - G.z)
    cloth_red, cloth_gold = cloth, np.where((stripe > 0) & (k % 2 == 0), cloth - .0015, 9.)
    cloth_blue = np.where(edge < 0, cloth - .002, 9.)
    return [(trunk, BAY, .06), (a, BAY, .06), (b, BAY, .08), (hoof, HOOF, .008), (neck, BAY, .12), (head, BAY, .05), (ear, BAY, .012), (lid, BAY, .008), (eye, BLACK, .002), (mane, BLACK, .008), (tail, BLACK, .025), (straps, RED, .002), (blinker, GOLD, .001),
            (plate, GOLD, .004), *[(p, c, .003) for p, c in zip(plume, (BLUE, LINEN, RED))], (neckband, GOLD, .003), (girth, RED, .003), (pad, LINEN, .004), (yoke, GOLD, .003), (cloth_red, RED, .003), (cloth_gold, GOLD, .001), (cloth_blue, BLUE, .001), (fringe, GOLD, .002)]


def cattle(G, long):
    M = mirror(G)
    trunk = join(egg(G, (.36, 0, .97), (.42, .26, .33)), egg(G, (-.30, 0, .95), (.58, .285, .32)), .16)
    trunk = join(trunk, egg(G, (-.66, 0, 1.03), (.30, .25, .27)), .12)
    trunk = join(trunk, egg(G, (.34, 0, 1.22), (.28, .10, .10)), .10)
    trunk = join(trunk, egg(M, (-.76, .13, 1.17), (.075, .055, .055)), .06)  # hip bones
    trunk = trunk - .004 * ridges(G.x * 1.0 + G.z * .22, .085) * np.exp(-((G.x + .02) / .32) ** 2 - ((G.z - .98) / .22) ** 2)
    a, b, hoof = legs(M, (.48, .80), (-.72, .88), .150, .050, .13)
    neck = chain(G, [(.60, 0, 1.06, .24), (.86, 0, 1.17, .165), (1.00, 0, 1.24, .135)], .60, k=.08)
    dewlap = chain(G, [(.62, 0, .74, .060), (.84, 0, .86, .055), (1.00, 0, 1.05, .035)], .34) - .006 * ridges(G.x + G.z, .05)
    skull = join(chain(G, [(1.02, 0, 1.27, .130), (1.18, 0, 1.13, .104), (1.36, 0, .955, .068)], .80, k=.05), egg(G, (1.385, 0, .93), (.060, .066, .054)), .03)
    skull = join(skull, egg(M, (1.12, .05, 1.12), (.10, .05, .09)), .04)
    skull = np.maximum(skull, -np.maximum(np.abs(G.z - .905 + (G.x - 1.38) * .5) - .003, 1.30 - G.x))
    muzzle = egg(G, (1.402, 0, .932), (.050, .058, .046))
    nose = egg(M, (1.438, .028, .952), (.013, .010, .010))
    ear = egg(moved(M, (1.00, .185, 1.245), roll=-14), (0, 0, 0), (.020, .085, .040))
    eye = egg(M, (1.15, .092, 1.205), (.020, .012, .016))
    if long:  # the lyre of the old drawings
        horn = chain(M, [(1.00, .075, 1.365, .040), (1.00, .20, 1.44, .038), (1.00, .34, 1.60, .033), (.985, .39, 1.80, .026), (.96, .345, 1.99, .018), (.94, .31, 2.10, .006)])
    else:
        horn = chain(M, [(1.02, .080, 1.365, .036), (1.05, .175, 1.415, .030), (1.09, .215, 1.49, .020), (1.10, .205, 1.55, .006)])
    tail = chain(G, [(-.93, 0, 1.18, .028), (-1.01, 0, .94, .020), (-1.00, 0, .58, .030), (-.99, 0, .40, .034), (-.99, 0, .32, .010)])
    rope = np.minimum(np.maximum(np.abs(skull) - .010, np.abs((G.x - 1.24) * .72 - (G.z - 1.08) * .69) - .012), np.maximum(np.abs(neck) - .012, np.abs((G.x - .84) * .92 - (G.z - 1.16) * .39) - .016))
    c = CREAM if long else BROWN
    out = [(trunk, c, .08), (a, c, .08), (b, c, .10), (hoof, HOOF, .010), (neck, c, .12), (dewlap, c, .05), (skull, c, .06), (muzzle, PINK, .02), (nose, BLACK, .002), (ear, c, .015), (horn, HORN, .010), (eye, BLACK, .002), (tail, c, .02), (rope, (196, 172, 126), .003)]
    if long:  # dressed for the feast: a garland, and a feather between the horns
        t = np.arctan2(G.y, G.z - 1.12)
        garland = np.maximum(np.abs(neck) - .026 - .008 * np.sin(t * 26), np.abs((G.x - .70) * .90 - (G.z - 1.12) * .43) - .030)
        out += [(garland, (92, 128, 60), .004), *[(chain(G, [(1.0, 0, 1.40, .010), (.985, s * .03, 1.56, .030), (.93, s * .06, 1.70, .012)], .4), q, .002) for s, q in ((-1, RED), (0, LINEN), (1, BLUE))]]
    return out


def goose(G):
    M = mirror(G)
    body = join(egg(G, (0, 0, .30), (.215, .115, .115)), egg(G, (.12, 0, .33), (.11, .095, .10)), .04)
    wing = egg(moved(M, (-.05, .085, .335), pitch=-7), (0, 0, 0), (.20, .036, .080)) - .0035 * ridges(G.x * .9 + G.z * .7, .028)
    tail = egg(moved(G, (-.25, 0, .325), pitch=-14), (0, 0, 0), (.085, .055, .016))
    neck = chain(G, [(.18, 0, .37, .062), (.235, 0, .47, .040), (.225, 0, .58, .032), (.245, 0, .66, .034)], k=.03)
    head = egg(G, (.268, 0, .685), (.050, .034, .034))
    bill = chain(G, [(.30, 0, .685, .019), (.345, 0, .670, .014), (.375, 0, .662, .008)], .8)
    eye = egg(M, (.283, .030, .695), (.007, .005, .007))
    leg = chain(M, [(.02, .050, .23, .020), (.025, .052, .12, .010), (.02, .052, .012, .011)])
    foot = np.maximum(np.maximum(np.abs(M.z - .010) - .007, np.abs(M.y - .052) - .008 - (M.x - .01) * .42), np.maximum(-(M.x + .005), M.x - .095))
    grey, dark = (150, 138, 122), (92, 78, 66)
    return [(body, grey, .02), (wing, dark, .01), (tail, LINEN, .012), (neck, grey, .03), (head, grey, .015), (bill, (206, 128, 84), .004), (eye, BLACK, .001), (leg, (206, 128, 84), .006), (foot, (206, 128, 84), .006)]


SHAPES = {
    'horse': (horse, (-1.08, -.32, -.004), (1.36, .32, 2.32), .0088, 260000),
    'longhorn': (lambda G: cattle(G, True), (-1.08, -.46, -.004), (1.50, .46, 2.16), .0098, 240000),
    'shorthorn': (lambda G: cattle(G, False), (-1.08, -.42, -.004), (1.50, .42, 1.62), .0092, 240000),
    'goose': (goose, (-.36, -.17, -.004), (.40, .17, .75), .0042, 40000),
}


def noise(p, f, seed):
    q, out = p * f, 0
    for i in range(5):
        a = np.random.default_rng(seed * 10 + i).normal(size=3)
        out = out + np.sin(q @ (a / np.linalg.norm(a)) * (1 + .37 * i) + i * 1.7)
    return out / 3.2


def sculpted(name):
    """One animal as a part for people.py: points, faces and a colour at each point."""
    fn, lo, hi, step, keep = SHAPES[name]
    G = Grid(lo, hi, step)
    D = None
    for p in fn(G):
        D = p[0] if D is None else join(D, p[0], p[2])
    D = np.broadcast_to(D, G.shape).astype(np.float32)
    v, f, _, _ = marching_cubes(D, 0., spacing=(step,) * 3)
    v = (v + G.lo).astype(np.float32)
    f = f.astype(np.int32)
    if len(f) > keep:
        v, f = fast_simplification.simplify(v, f, target_count=keep, agg=4)
    v, f = np.asarray(v, float), np.asarray(f, int)
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    if (np.einsum('ij,ij->i', a - v.mean(0), np.cross(b - a, c - a))).sum() < 0:
        f = f[:, ::-1]
    P = fn(Points(v.astype(np.float32)))
    near = np.stack([np.broadcast_to(np.asarray(p[0]).reshape(-1), len(v)) for p in P])
    rgb = np.array([p[1] for p in P], float)[near.argmin(0)]
    x, y, z = v.T
    coat = {'horse': BAY, 'longhorn': CREAM, 'shorthorn': BROWN}.get(name)
    if coat:
        on = (rgb == np.array(coat, float)).all(1)
        n = noise(v, 5., 3)
        fine = noise(v * [1, 1, .35], 160., 5)
        shade = 1 + .05 * n + .045 * fine - .10 * np.clip((.75 - z) / .3, 0, 1) * (np.abs(x) < .5)
        rgb[on] *= shade[on, None]
        if name == 'horse':  # black points: legs below the joint, and the muzzle
            low = np.clip((.52 - z) / .16, 0, 1)
            m = np.clip((x - 1.16) / .10, 0, 1)
            k = np.maximum(low, m * .8)[:, None]
            rgb[on] = (rgb * (1 - k) + np.array(BLACK, float) * 1.15 * k)[on]
        if name == 'longhorn':  # large red patches on a cream coat
            s = np.clip((noise(v * [1, .8, .9], 3.4, 11) - .10) * 9, 0, 1)[:, None]
            rgb[on] = (rgb * (1 - s) + np.array((112, 66, 44), float) * shade[:, None] * s)[on]
        if name == 'shorthorn':
            s = np.clip((noise(v, 3.0, 8) - .55) * 9, 0, 1)[:, None]
            rgb[on] = (rgb * (1 - s) + np.array(CREAM, float) * s)[on]
    if name in ('longhorn', 'shorthorn'):  # horns darken to the tip
        h = (rgb == np.array(HORN, float)).all(1)
        k = np.clip((z - 1.42) / (.6 if name == 'longhorn' else .16), 0, 1)[:, None]
        rgb[h] = (rgb * (1 - k * .62))[h]
    if name == 'goose':
        rgb *= (1 + .14 * np.abs(np.sin(x * 95 + z * 60)) * (z < .45))[:, None] * .95
    return [dict(v=v, t=f, rgb=np.clip(rgb, 0, 255), name=name)]
