#!/usr/bin/env python3
"""Animals of the cloud forest: cocks-of-the-rock and a trainbearer.

    python3.13 tools/places/machu-picchu/forest_beasts.py [name ... | pack]   # writes crew-forest.glb, -colour.webp, -form.webp; then node tools/places/pack.mjs on the .glb

What is known: Andean bears live all over the sanctuary today (WCS, 2017) and eat bromeliads, plants of the pineapple family (Mongabay, 2022); the
Andean cock-of-the-rock and the black-tailed trainbearer are recorded there. Sizes and colours follow the living animals. That they were here about
1400, and where each one is, is ours.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..')]
os.environ.setdefault('PEOPLE_WORK', os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-forest'))
import importlib.util  # noqa: E402

_s = importlib.util.spec_from_file_location('mp_people', os.path.join(HERE, 'people.py'))
N = importlib.util.module_from_spec(_s)
_s.loader.exec_module(N)
P0 = T = getattr(N, 'P0', N)  # T: the name look.py asks for
P0.STEM = 'crew-forest'
COAT, CREAM, DARK = (34, 30, 29), (214, 190, 148), (12, 10, 10)
RED, CINNAMON = (226, 58, 20), (128, 66, 38)


def rockbird(G, male):
    """A cock-of-the-rock on a branch, 32 cm from bill to tail; the crest of the male hides the bill."""
    from sculpt import chain, egg, join, mirror, moved, ridges
    M, b = mirror(G), RED if male else CINNAMON
    body = join(egg(moved(G, (0, 0, .125), pitch=38), (0, 0, 0), (.105, .062, .066)), egg(G, (.055, 0, .185), (.050, .048, .052)), .04) - .0005 * ridges(G.x + G.z * .7, .009)
    head = egg(G, (.088, 0, .238), (.040, .034, .036))
    crest = egg(moved(G, (.098, 0, .262), pitch=12), (0, 0, 0), (.058, .013, .046)) if male else egg(moved(G, (.105, 0, .262), pitch=20), (0, 0, 0), (.028, .010, .022))
    bill = chain(G, [(.115, 0, .232, .012), (.146, 0, .222, .004)], k=.004)
    wing = egg(moved(M, (-.028, .052, .122), pitch=46), (0, 0, 0), (.098, .016, .040)) - .0009 * ridges(G.y + G.z * .7 - G.x * .5, .012)
    back = egg(moved(M, (-.050, .040, .118), pitch=46), (0, 0, 0), (.056, .024, .030)) - .0012 * ridges(G.x + G.z * .5, .012)
    tail = egg(moved(G, (-.108, 0, .040), pitch=44), (0, 0, 0), (.075, .030, .010)) - .001 * ridges(G.y, .010)
    leg = chain(M, [(.012, .022, .075, .012), (.022, .024, .030, .006), (.020, .024, .004, .006)], k=.006)
    toe = np.minimum.reduce([chain(M, [(.018, .024, .006, .005), (.018 + .030 * np.cos(a), .024 + .012 * np.sin(a), .002, .003)], k=.003) for a in (-.6, 0, .6, 3.14)])
    eye = egg(M, (.104, .031, .243), (.006, .004, .006))
    return [(body, b, .02), (head, b, .015), (crest, b, .008), (wing, (22, 20, 22) if male else (96, 52, 32), .003), (tail, (22, 20, 22) if male else (90, 50, 32), .004), (back, (168, 172, 178) if male else (112, 62, 38), .003), (bill, (224, 160, 60) if male else (60, 44, 34), .001), (leg, (214, 160, 60), .002), (toe, (200, 146, 56), .001), (eye, (236, 226, 200), .001), (egg(M, (.1055, .0345, .2435), (.0032, .0024, .0032)), DARK, .0005)]


def trainbearer(G):
    """A hummingbird in the air before a flower: green, with a long forked tail."""
    from sculpt import chain, egg, join, mirror, moved, ridges
    M, g = mirror(G), (58, 122, 58)
    body = join(egg(moved(G, (0, 0, 0), pitch=48), (0, 0, 0), (.034, .0135, .015)), egg(G, (.020, 0, .036), (.0125, .0115, .0115)), .010)
    bill = chain(G, [(.030, 0, .037, .0026), (.050, 0, .0385, .0012)], k=.002)
    tail = chain(M, [(-.020, .004, -.022, .0050), (-.050, .013, -.066, .0042), (-.070, .026, -.130, .0024)], k=.004)
    wing = egg(moved(M, (-.004, .046, .024), yaw=72, roll=24), (0, 0, 0), (.040, .0105, .0020)) - .0004 * ridges(G.y, .006)
    eye = egg(M, (.026, .0095, .039), (.0022, .0020, .0022))
    return [(body, g, .006), (tail, (26, 30, 34), .003), (wing, (72, 66, 70), .002), (bill, (20, 18, 18), .001), (eye, DARK, .0005)]


BEASTS = {'cock': (lambda G: rockbird(G, True), (-.17, -.09, -.006), (.19, .09, .33), .0030, 50000), 'hen': (lambda G: rockbird(G, False), (-.17, -.09, -.006), (.19, .09, .33), .0030, 50000),
          'trainbearer': (trainbearer, (-.085, -.10, -.14), (.06, .10, .07), .0016, 40000)}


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
    soft = np.array([paints[i].max() > 40 and i < 3 for i in range(len(P))])  # coats run into each other; eyes, noses and horn do not
    w = np.exp(-np.clip(far - far.min(0), 0, None) / .004) * soft[:, None]
    rgb = np.where(soft[own][:, None], (w.T @ paints) / np.maximum(w.sum(0), 1e-9)[:, None], paints[own])
    x, y, z = v.T
    if name in ('cock', 'hen'):
        rgb = rgb * (1 + .07 * np.sin((x * .8 + z) * 420 + np.sin(y * 200)))[:, None]
    else:
        throat = (np.hypot(x - .026, z - .026) < .010) & (rgb[:, 1] > 100)
        rgb = np.where(throat[:, None], np.array((70, 190, 96.)), rgb)
    return [dict(v=v, t=f, rgb=np.clip(rgb, 0, 255), name=name)]


def build(name, who):
    return sculpted(name)


P0.LOW.update(cock=3000, hen=3000, trainbearer=1800)
PEOPLE = {n: dict(beast=True) for n in BEASTS}
P0.PEOPLE, P0.build = PEOPLE, build

if __name__ == '__main__':
    P0.main(sys.argv[1:])
