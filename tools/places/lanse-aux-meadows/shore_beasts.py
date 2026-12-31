#!/usr/bin/env python3
"""Animals of the shore before the Norse came: harbour seals, eiders and caribou.

    python3.13 tools/places/lanse-aux-meadows/shore_beasts.py [name ... | pack]   # writes crew-shore.glb, -colour.webp, -form.webp; then node tools/places/pack.mjs on the .glb

What is known: the bones found in the camp were of seal and whale (Birgitta Wallace, 2003); one of the two great eider colonies of Newfoundland
is here (Parks Canada, 2019); spores that grow on the dung of grazing animals, on this island caribou, were found in the peat (Paul Ledger and
others, 2019). Sizes and colours follow the living animals. Which stood where is ours.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..')]
os.environ.setdefault('PEOPLE_WORK', os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-shore'))
import importlib.util  # noqa: E402

_s = importlib.util.spec_from_file_location('lam_people', os.path.join(HERE, 'people.py'))
N = importlib.util.module_from_spec(_s)
_s.loader.exec_module(N)
P0 = T = getattr(N, 'P0', N)  # T: the name look.py asks for
P0.STEM = 'crew-shore'
GREY, FUR, DARK = (128, 124, 114), (124, 104, 84), (20, 17, 16)


def seal(G, line, neck, head, nose, flip):
    """A harbour seal at rest: one thick body along a line of points, short fore flippers, hind flippers together."""
    from sculpt import chain, egg, join, mirror, moved, ridges
    M = mirror(G)
    trunk = chain(G, line, .92, k=.10)
    trunk = join(trunk, chain(G, neck, .95, k=.05), .07)
    h = join(egg(G, head, (.105, .088, .088)), egg(G, nose, (.062, .058, .046)), .05)
    hx, hz = head[0], head[2]
    nx, nz = nose[0], nose[2]
    eye = egg(M, (hx + .062, .050, hz + .030), (.016, .014, .016))
    snout = egg(M, (nx + .056, .012, nz + .012), (.008, .007, .008))
    pads = egg(M, (nx + .034, .026, nz - .010), (.030, .026, .024))
    fore = egg(moved(M, (line[2][0] + .10, .235, .055), yaw=28, roll=14), (0, 0, 0), (.125, .062, .020)) - .004 * ridges(G.y, .022)
    x, z = flip
    hind = egg(moved(M, (x - .13, .050, z), yaw=-14, pitch=16), (0, 0, 0), (.155, .022, .072)) - .004 * ridges(G.z, .024)
    return [(trunk, GREY, .06), (h, GREY, .05), (pads, (150, 144, 132), .02), (fore, (96, 92, 86), .03), (hind, (90, 86, 80), .04), (eye, (12, 10, 10), .001), (snout, (14, 12, 12), .002)]


def rest(G):  # head and tail up, as they lie on a rock
    return seal(G, [(-.62, 0, .20, .075), (-.38, 0, .16, .150), (-.02, 0, .205, .205), (.26, 0, .225, .195)], [(.26, 0, .24, .175), (.46, 0, .345, .110)], (.555, 0, .415), (.635, 0, .395), (-.68, .26))


def asleep(G):  # flat on the shingle, chin on the ground
    return seal(G, [(-.66, 0, .085, .070), (-.40, 0, .135, .135), (-.04, 0, .19, .190), (.24, 0, .185, .180)], [(.24, 0, .175, .165), (.48, 0, .125, .110)], (.585, 0, .115), (.665, 0, .090), (-.72, .085))


def eider(G):
    from sculpt import chain, egg, join, mirror, moved, ridges
    M = mirror(G)
    body = join(egg(moved(G, (0, 0, .135), pitch=4), (0, 0, 0), (.235, .118, .098)), egg(G, (.115, 0, .150), (.115, .100, .098)), .05) - .0025 * ridges(G.x + G.z * .6, .030)
    wing = egg(moved(M, (-.045, .092, .165), pitch=6), (0, 0, 0), (.180, .032, .062)) - .003 * ridges(G.x * .8 - G.z, .026)
    tail = egg(moved(G, (-.245, 0, .165), pitch=-12), (0, 0, 0), (.070, .042, .012))
    neck = chain(G, [(.165, 0, .19, .062), (.190, 0, .275, .042), (.205, 0, .325, .040)], k=.03)
    head = join(egg(G, (.225, 0, .350), (.058, .038, .040)), chain(G, [(.255, 0, .348, .024), (.315, 0, .322, .014), (.338, 0, .315, .010)], .85, k=.015), .02)
    eye = egg(M, (.236, .033, .360), (.005, .004, .005))
    b = (112, 82, 56)
    return [(body, b, .02), (wing, (92, 66, 46), .012), (tail, (74, 54, 40), .01), (neck, b, .03), (head, (122, 92, 64), .012), (eye, DARK, .001)]


def caribou(G, stag):
    from sculpt import chain, egg, join, mirror, moved
    M = mirror(G)
    k = 1. if stag else .90
    trunk = join(join(egg(G, (.34, 0, .87), (.29, .175, .235)), egg(G, (-.36, 0, .895), (.30, .175, .215)), .16), egg(G, (.02, 0, .81), (.44, .195, .225)), .12) + .006 * np.sin(G.x * 21 + G.z * 9) * np.sin(G.z * 17)
    fore = chain(M, [(.40, .100, .78, .095), (.38, .105, .55, .046), (.385, .105, .42, .036), (.375, .105, .16, .024), (.385, .105, .085, .027), (.415, .107, .030, .036)], k=.03)
    hind = chain(M, [(-.46, .095, .84, .145), (-.40, .110, .60, .078), (-.555, .110, .440, .036), (-.525, .110, .16, .025), (-.510, .110, .085, .028), (-.480, .112, .030, .036)], k=.035)
    up = 0 if stag else -.02
    neck = chain(G, [(.50, 0, .94, .165), (.68, 0, 1.03 + up, .120), (.80, 0, 1.13 + up, .088)], .80, k=.06)
    beard = chain(G, [(.52, 0, .74, .085), (.64, 0, .80 + up, .080), (.76, 0, .95 + up, .058)], .6, k=.05)
    head = join(egg(G, (.87, 0, 1.17 + up), (.105, .072, .080)), chain(G, [(.92, 0, 1.145 + up, .060), (1.055, 0, 1.055 + up, .046), (1.095, 0, 1.030 + up, .042)], .88, k=.02), .04)
    ear = egg(moved(M, (.795, .100, 1.215 + up), yaw=60, roll=-20), (0, 0, 0), (.062, .014, .030))
    eye, nose = egg(M, (.905, .062, 1.185 + up), (.013, .010, .012)), egg(M, (1.125, .020, 1.040 + up), (.010, .008, .010))
    tail = chain(G, [(-.665, 0, .95, .030), (-.715, 0, .87, .028)], k=.02)
    h = .62 * k if stag else .34
    beam = chain(M, [(.82, .045, 1.23 + up, .020), (.74, .15, 1.23 + h * .35, .017), (.70, .24, 1.23 + h * .68, .015), (.80, .27, 1.23 + h, .012), (.93, .23, 1.23 + h * 1.16, .007)], k=.012)
    tines = chain(M, [(.80, .075, 1.245 + up, .013), (.93, .095, 1.29 + up, .011), (1.01, .08, 1.36 + up, .008)], k=.01)
    for a, b in (((.72, .19, 1.23 + h * .5), (.60, .22, 1.23 + h * .72)), ((.76, .26, 1.23 + h * .88), (.70, .25, 1.23 + h * 1.14)), ((.86, .255, 1.23 + h * 1.07), (.85, .235, 1.23 + h * 1.28))):
        tines = np.minimum(tines, chain(M, [(*a, .012), (*b, .006)], k=.01))
    if stag:  # the flat brow tine over the face
        tines = np.minimum(tines, egg(moved(M, (1.00, .040, 1.33), pitch=-30), (0, 0, 0), (.085, .010, .050)))
    horn = (126, 96, 66)
    return [(trunk, FUR, .10), (fore, (92, 76, 62), .05), (hind, (98, 80, 64), .06), (neck, (190, 180, 164), .09), (beard, (214, 208, 196), .05), (head, (112, 92, 74), .04), (ear, (130, 112, 94), .012), (eye, DARK, .001), (nose, DARK, .003), (tail, (222, 216, 204), .02), (beam, horn, .012), (tines, horn, .010)]


BEASTS = {'seal': (rest, (-.92, -.36, -.004), (.74, .36, .56), .0072, 60000), 'sleeper': (asleep, (-.96, -.36, -.004), (.78, .36, .42), .0072, 60000),
          'eider': (eider, (-.34, -.17, -.004), (.38, .17, .42), .0040, 50000), 'stag': (lambda G: caribou(G, True), (-.78, -.40, -.004), (1.18, .40, 2.08), .0098, 70000), 'cow': (lambda G: caribou(G, False), (-.78, -.40, -.004), (1.18, .40, 1.72), .0098, 70000)}


def sculpted(name):
    from sculpt import Grid, Points, fast_simplification, join, marching_cubes
    fn, lo, hi, step, keep = BEASTS[name]
    G, D = Grid(lo, hi, step), None
    for p in fn(G):
        D = p[0] if D is None else join(D, p[0], p[2])
    v, f, _, _ = marching_cubes(np.broadcast_to(D, G.shape).astype(np.float32), 0., spacing=(step,) * 3)
    v, f = (v + G.lo).astype(np.float32), f.astype(np.int32)
    if len(f) > keep:
        v, f = fast_simplification.simplify(v, f, target_count=keep, agg=4)
    v, f = np.asarray(v, float), np.asarray(f, int)
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    if np.einsum('ij,ij->i', a - v.mean(0), np.cross(b - a, c - a)).sum() < 0:
        f = f[:, ::-1]
    P = fn(Points(v.astype(np.float32)))
    far = np.stack([np.broadcast_to(np.asarray(p[0]).reshape(-1), len(v)) for p in P])
    paints, own = np.array([p[1] for p in P], float), far.argmin(0)
    soft = np.array([paints[i].max() > 40 and i < len(P) - (4 if name in ('stag', 'cow') else 0) for i in range(len(P))])  # coats run into each other; eyes, noses and horn do not
    w = np.exp(-np.clip(far - far.min(0), 0, None) / (.045 if name in ('stag', 'cow') else .015)) * soft[:, None]
    rgb = np.where(soft[own][:, None], (w.T @ paints) / np.maximum(w.sum(0), 1e-9)[:, None], paints[own])
    x, y, z = v.T
    q = np.sin(x * 41 + np.sin(y * 37) * 1.3 + z * 23) * np.sin(y * 47 + np.sin(z * 31) * 1.2 - x * 19) * np.sin(z * 43 + x * 29)
    if name in ('seal', 'sleeper'):  # dark spots with paler rings, a pale belly
        belly = np.clip((.16 - z) / .10, 0, 1)[:, None]
        coat = (rgb.max(1) > 70)[:, None]
        rgb = np.where(coat, rgb * (1 - .42 * np.clip(q * 5 - .5, 0, 1)[:, None] + .22 * np.clip(-q * 5 - .4, 0, 1)[:, None]) * (1 + .28 * belly), rgb)
    elif name == 'eider':  # fine dark bars across brown feathers
        coat = (rgb.max(1) > 60)[:, None]
        rgb = np.where(coat, rgb * (1 - .38 * np.clip(np.sin((x * .9 - z * .55) * 330 + np.sin(y * 70)) * 1.5, 0, 1))[:, None], rgb)
        bill = ((x > .272) & (z > .295))[:, None]
        rgb = np.where(bill, np.array((96, 100, 92.)), rgb)
    else:  # white socks, a dark flank stripe, a pale belly and rump
        flank = np.clip(1 - np.abs(z - .79 - .02 * np.sin(x * 9)) / .09, 0, 1) * np.clip((.55 - np.abs(x)) / .2, 0, 1)
        pale = np.clip((.76 - z) / .14, 0, 1) * np.clip((z - .56) / .06, 0, 1) * np.clip((.62 - np.abs(x)) / .2, 0, 1)
        rump = np.clip((-.56 - x) / .09, 0, 1) * np.clip((z - .66) / .1, 0, 1)
        sock = np.clip((.17 - z) / .08, 0, 1) * (z > .055)
        hoof = (z < .055)
        rgb = rgb * (1 - .35 * flank)[:, None]
        for w in (pale, rump, sock):
            rgb = rgb * (1 - .75 * w)[:, None] + np.array((214, 206, 192.)) * (.75 * w)[:, None]
        rgb = np.where(hoof[:, None], np.array((40, 34, 30.)), rgb) * (1 + .09 * np.sin(x * 90 + z * 130 + np.sin(y * 60) * 2) + .07 * np.sin(x * 17 + np.sin(z * 13) * 2) * np.sin(z * 19 + y * 11))[:, None]
    return [dict(v=v, t=f, rgb=np.clip(rgb, 0, 255), name=name)]


def build(name, who):
    return sculpted(name)


P0.LOW.update(seal=3600, sleeper=3600, eider=2600, stag=6500, cow=5600)
PEOPLE = {n: dict(beast=True) for n in BEASTS}
P0.PEOPLE, P0.build = PEOPLE, build

if __name__ == '__main__':
    P0.main(sys.argv[1:])
