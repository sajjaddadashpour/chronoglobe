#!/usr/bin/env python3
"""The people of the carved reliefs, as full 3D figures. reliefs.py presses them flat into the stone.

    python3.13 tools/places/persepolis/relief_people.py [name ...]     # needs what people.py needs; about 2 minutes each

They stand as on the Apadana stairs: the chest half turned to the viewer, the head in profile. Written to a cache
folder outside the repository; reliefs.py reads them there.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import people as P  # noqa: E402

WORK = P.WORK = os.path.join(os.path.dirname(P.WORK), 'relief-people')
FLAT = ((214, 172, 88),) * 3
HUMP = {'nose/nose-hump-incr': .6, 'nose/nose-scale-vert-incr': .3, 'head/head-rectangular': .4}
A = dict(P.BASE, age=.4, face=HUMP, turn=.42, beard=.075, tall=1.70, hair=(40, 58, 96))
ROBE, TUNIC = dict(A, dress='robe', weave='rosette', hat='fluted'), dict(A, dress='tunic', hat='dome', curls=False, beard=.05, step=.07)
LEAD = {'L': ((.10, .06, -.26), (.43, .06, 1.12)), 'R': ((-.10, -.12, -.24), (-.26, -.24, .98))}
LOTUS = {'L': P.FOLDED['L'], 'R': ((.06, -.12, -.24), (.30, -.10, 1.32))}
STAFF = {'L': P.FOLDED['L'], 'R': ((.06, -.12, -.24), (.33, -.12, 1.20))}
UP = {'L': ((.02, .27, .02), (.04, .33, 1.74)), 'R': ((.02, -.27, .02), (.04, -.33, 1.74))}
STAB = {'L': ((.20, .08, .10), (.56, .06, 1.62)), 'R': ((.12, -.10, -.22), (.42, -.08, 1.14))}
YOKE = {'L': P.FOLDED['L'], 'R': ((.10, -.16, -.10), (.26, -.10, 1.42))}
CAST = {
    'persian': dict(ROBE, arms=P.SPEAR, carry='spear', cloth=((206, 160, 84), (236, 224, 190), (112, 62, 40)), trim=(98, 52, 88), seed=3),
    'mede': dict(TUNIC, arms=P.SPEAR, carry='spear', cloth=((122, 74, 84), (196, 150, 90), (60, 44, 60)), trim=(200, 160, 84), legs=(176, 136, 72), seed=4),
    'susian': dict(ROBE, arms=P.SPEAR, carry='spear', hat='fillet', weave='castle', cloth=((226, 206, 160), (150, 96, 48), (70, 134, 98)), trim=(70, 120, 90), seed=8),
    'lord': dict(ROBE, arms=LOTUS, carry='lotus', cloth=((166, 58, 46), (214, 170, 90), (232, 220, 190)), trim=(56, 84, 140), grip={'L': .3, 'R': .7}, seed=5),
    'lord2': dict(TUNIC, arms=LOTUS, carry='lotus', cloth=((80, 114, 122), (170, 70, 50), (214, 186, 120)), trim=(190, 150, 80), legs=(166, 66, 50), grip={'L': .3, 'R': .7}, seed=6),
    'usher': dict(TUNIC, arms=LEAD, carry='wand', cloth=((132, 90, 60), (214, 186, 120), (90, 60, 40)), trim=(196, 156, 84), legs=(96, 114, 130), grip={'L': .8, 'R': .2}, palm={'L': (0, 0, 1), 'R': (1, 0, 0)}, step=.10, seed=7),
    'usher2': dict(ROBE, arms=STAFF, carry='rod', cloth=((146, 66, 92), (214, 170, 90), (232, 220, 190)), trim=(206, 160, 72), grip={'L': .3, 'R': .8}, seed=9),
    'bowls': dict(TUNIC, arms=P.HOLD, carry='bowl', hat='fillet', cloth=((190, 150, 96), (120, 70, 46), (226, 206, 158)), trim=(80, 130, 100), legs=(150, 100, 60), grip={'L': .35, 'R': .35}, palm=P.UPTURNED, seed=10),
    'vase': dict(TUNIC, arms=P.HOLD, carry='vase', cloth=((170, 78, 58), (226, 200, 140), (90, 40, 36)), trim=(214, 176, 100), legs=(200, 180, 140), grip={'L': .35, 'R': .35}, palm=P.UPTURNED, seed=11),
    'cloth': dict(TUNIC, arms=P.HOLD, carry='cloth', cloth=((96, 126, 106), (214, 186, 120), (60, 80, 70)), trim=(196, 156, 84), legs=(150, 104, 64), grip={'L': .1, 'R': .1}, palm=P.UPTURNED, seed=12),
    'rings': dict(TUNIC, arms=P.HOLD, carry='rings', cloth=((196, 170, 112), (150, 80, 50), (110, 80, 60)), trim=(140, 60, 50), legs=(124, 66, 54), grip={'L': .7, 'R': .7}, palm={'L': (0, 0, 1), 'R': (0, 0, 1)}, seed=13),
    'saka': dict(TUNIC, arms=P.HOLD, carry='rings', hat='pointed', cloth=((150, 96, 62), (222, 196, 140), (70, 60, 84)), trim=(176, 60, 46), legs=(96, 104, 130), grip={'L': .7, 'R': .7}, palm={'L': (0, 0, 1), 'R': (0, 0, 1)}, seed=14),
    'baskets': dict(TUNIC, arms=YOKE, carry='yoke', hat='fillet', cloth=((206, 194, 170), (186, 160, 116), (150, 116, 84)), trim=(168, 70, 50), legs=(168, 116, 84), grip={'L': .3, 'R': .8}, tan=(.62, .50, .42), seed=17),
    'hero': dict(ROBE, arms=STAB, hat='fillet', carry='dagger', cloth=((116, 56, 92), (206, 164, 84), (220, 200, 170)), trim=(56, 84, 140), step=.05, seed=15),
    'atlas': dict(TUNIC, arms=UP, turn=0, cloth=((190, 150, 96), (120, 70, 46), (226, 206, 158)), trim=(80, 130, 100), legs=(150, 100, 60), grip={'L': .1, 'R': .1}, palm={'L': (1, 0, 0), 'R': (1, 0, 0)}, seed=16),
}


def held(end, kind):
    """What people.py cannot carry yet."""
    at = lambda s: (end.at('finger3-2.' + s) + end.at('finger3-3.' + s) + end.at('wrist.' + s) * .6 + end.at('finger2-2.' + s) * .8 + end.at('finger1-3.' + s) * .6) / 4.0
    gold, wood, out = (214, 168, 74), (120, 78, 46), []
    add = lambda v, t, c: out.append(dict(v=v, t=t, rgb=np.full((len(v), 3), c, float)))
    if kind == 'lotus':
        g = at('R')
        add(*P.rod(g - [0, 0, .10], g + [.02, 0, .16], .006, .006), (80, 130, 90))
        for k in range(9):
            a = (k - 4) * .20
            add(*P.rod(g + [.02, .004 * (k % 2), .15], g + [.02 + .085 * np.sin(a), .004 * (k % 2), .15 + .095 * np.cos(a)], .012, .004), (110, 160, 180) if k % 2 else (226, 216, 200))
    elif kind in ('wand', 'rod'):
        g = at('L' if kind == 'wand' else 'R')
        add(*P.rod((g[0], g[1], .01), (g[0], g[1], 1.42), .013, .013), wood)
        add(*P.rod((g[0], g[1], 1.41), (g[0], g[1], 1.47), .024, .022), gold)
    elif kind == 'rings':
        for s in 'LR':
            g = at(s) + [.05, 0, .02]
            for r in range(26):
                a, b = r / 26 * 5.4 + .45, (r + 1) / 26 * 5.4 + .45
                add(*P.rod(g + [.062 * np.cos(a), 0, .062 * np.sin(a)], g + [.062 * np.cos(b), 0, .062 * np.sin(b)], .012, .012), gold)
    elif kind == 'yoke':  # a stick across the shoulder with a basket at each end, two jars in each
        g = at('R')
        turn = np.array([np.cos(.42), np.sin(.42), 0])  # along the wall, for a figure that is half turned
        y = g + [0, 0, .02]
        add(*P.rod(y - turn * .62, y + turn * .30, .013, .013), wood)
        for q in (y - turn * .58, y + turn * .27):
            low = q - [0, 0, .46]
            for e in (-.085, .085):
                add(*P.rod(q, low + turn * e + [0, 0, .10], .004, .004), wood)
            add(*P.rod(low - [0, 0, .02], low + [0, 0, .08], .085, .11), (186, 140, 78))
            for e in (-.045, .045):
                add(*P.rod(low + turn * e + [0, 0, .06], low + turn * e + [0, 0, .17], .036, .022), gold)
    elif kind == 'dagger':
        g = at('R')
        add(*P.rod(g, g + [.42, 0, .05], .022, .006), (200, 202, 200))
    return out


def corner_colour(p):
    """Colour at every corner of every triangle."""
    if 'surf' in p:
        v, t, uv = p['surf']
        h = p['hem'](uv)[..., None]
        s = (uv / .24) % 1
        im = p['img']
        c = im[((1 - s[..., 1]) * (im.shape[0] - 1)).astype(int), (s[..., 0] * (im.shape[1] - 1)).astype(int)]
        return v, t, c * (1 - h) + np.array(p['trim'], float) * h
    v, t = p['v'], p['t']
    if p.get('img') is not None:
        im, s = p['img'], np.clip(np.asarray(p['uv'], float).reshape(-1, 3, 2), 0, 1)
        c = im[((1 - s[..., 1]) * (im.shape[0] - 1)).astype(int), (s[..., 0] * (im.shape[1] - 1)).astype(int)].astype(float)
        if p.get('over') is not None:
            a, rgb = p['over']
            c = c * (1 - np.clip(a, 0, 1)[t][..., None]) + rgb[t] * np.clip(a, 0, 1)[t][..., None]
        return v, t, c
    return v, t, np.asarray(p['rgb'], float)[t]


def main(names):
    os.makedirs(WORK, exist_ok=True)
    for name in names or CAST:
        who = CAST[name]
        parts = P.build(name, who)
        end = P.pose(P.make_body(who), who, 1)
        own = {'spear', 'bowl', 'cloth', 'staff', 'vase'}
        parts += held(end, who.get('carry')) if who.get('carry') not in own else []
        V, T, C, n = [], [], [], 0
        for p in parts:
            v, t, c = corner_colour(p)
            V.append(v)
            T.append(t + n)
            C.append(c)
            n += len(v)
        np.savez(os.path.join(WORK, name + '.npz'), v=np.concatenate(V).astype(np.float32), t=np.concatenate(T).astype(np.int32), c=np.clip(np.concatenate(C), 0, 255).astype(np.uint8), foot=end.at('foot.L'))
        print(name, n, flush=True)


if __name__ == '__main__':
    main(sys.argv[1:])
