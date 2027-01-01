#!/usr/bin/env python3
"""The people of the dig of 1922: a man with a hoe, a boy and a girl with baskets of earth, and the foreman with his staff.

    python3.13 tools/places/amarna/diggers.py [name ... | pack]   # writes crew-dig.glb, -colour.webp, -form.webp

What is known: the excavators of 1921 to 1936 relied on men, women and children of the two villages beside the site (University of
Cambridge, "History of Research at Amarna"). What is ours: every face, the dress, who stands where. They are nobody's portrait.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import founders as F  # noqa: E402

N, P0, T = F.N, F.P0, F.P0  # T: the name look.py asks for
P0.STEM = 'crew-dig'
P0.WORK = os.path.join(os.path.dirname(P0.WORK), 'people-dig')
make = F.build
TOPS = {}


def wrapped(end, B, P, who):
    """A cloth round the head: a turban over a felt cap, a white cap, or a headscarf that falls on the shoulders."""
    put, kind, out = F.SEEN['put'], who['hat'], []
    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 97), np.linspace(0, 1, 41))
    c, s, top = np.cos(u), np.sin(u), v * np.pi / 2
    r = np.cos(top) ** .55
    base = .040 - .030 * np.clip(-c, 0, 1) * (1 - v)
    p = np.stack([-.088 + r * c * .104, r * s * .083, base + (.090 if kind != 'scarf' else .086) * np.sin(top)], 2)
    i = (np.arange(96) + np.arange(40)[:, None] * 97).ravel()
    t = np.concatenate([np.stack([i, i + 1, i + 98], 1), np.stack([i, i + 98, i + 97], 1)])
    rgb = np.array(who['hatcloth'], float) * (.94 + .06 * np.sin(u * 40) * np.sin(v * 60))[..., None]
    out.append(dict(v=put(p.reshape(-1, 3)), t=t, rgb=rgb.reshape(-1, 3), name='cap'))
    if kind == 'turban':
        for k in range(5):
            w = np.linspace(0, 2 * np.pi, 90)
            tilt = .016 * np.sin(w + k * 1.3)
            q = np.stack([-.088 + np.cos(w) * (.118 - .004 * abs(k - 2)), np.sin(w) * (.098 - .004 * abs(k - 2)), .048 + .0145 * k + tilt - .012 * np.clip(-np.cos(w), 0, 1)], 1)
            out.append(F.tube(put(q), .0135 + .002 * np.sin(w * 5 + k), np.array((236, 230, 214)) * (.96 + .02 * (k % 3)), 'turban', 12))
    if kind == 'scarf':  # down the sides and the back
        a, h = np.meshgrid(np.linspace(-2.25, 2.25, 81), np.linspace(0, 1, 41))
        A = np.pi + a
        fold = 1 + .035 * np.sin(a * 9) * h
        q = np.stack([-.088 + np.cos(A) * (.112 + .030 * h ** 1.5) * fold - .012 * h, np.sin(A) * (.092 + .066 * h ** 1.7) * fold, .056 - .245 * h - .020 * np.cos(a * 2) * h], 2)
        i = (np.arange(80) + np.arange(40)[:, None] * 81).ravel()
        t = np.concatenate([np.stack([i, i + 1, i + 82], 1), np.stack([i, i + 82, i + 81], 1)])
        q = put(q.reshape(-1, 3))
        rgb = np.tile(np.array(who['hatcloth'], float), (len(q), 1)) * (.92 + .08 * np.cos(a * 9)).reshape(-1, 1)
        out.append(dict(v=np.concatenate([q, q]), t=np.concatenate([t, t[:, ::-1] + len(q)]), rgb=np.concatenate([rgb, rgb * .7]), name='scarf'))
    return out


plain_head = F.head_of


def head_of(end, B, P, who, skin=None):
    got, parts = plain_head(end, B, P, who, skin)
    if who.get('hat'):
        parts += wrapped(end, B, P, who)
        TOPS['top'] = F.SEEN['put']([[-.088, 0, .150]])[0]
    return got, parts


def build(name, who):
    parts = make(name, who)
    B = N.make_body(who)
    end = N.pose(B, who, 1.)
    P = end.posed()
    drop = P[np.unique(B.faces[(B.faces < N.INNER).all(1)]), 2].min()
    fist = {s: (end.at('finger3-2.' + s) + end.at('finger3-3.' + s) + end.at('wrist.' + s) * .6 + end.at('finger2-2.' + s) * .8 + end.at('finger1-3.' + s) * .6) / 4 - [0, 0, drop] for s in 'LR'}
    holds = who.get('holds')
    if holds == 'hoe':  # a broad hoe on a short handle, both hands on it
        a, b = fist['R'], fist['L']
        d = (b - a) / np.linalg.norm(b - a)
        end_ = b + d * float(np.clip((b[2] - .27) / max(-d[2], .2), .42, .85))  # down to the earth
        parts.append(F.tube([a - d * .12, a, b, end_], [.016, .017, .018, .020], (134, 96, 60), 'hoe', 14))
        side = np.array([0, 1., 0])
        down = np.cross(side, d)
        down = down if down[2] < 0 else -down
        u, v = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(-.12, 1, 13))
        q = end_ + side * (u * (.055 + .045 * np.clip(v, 0, 1)))[..., None] + (down * .9 - d * .25) * (v * .24)[..., None]
        q = q.reshape(-1, 3)
        i = (np.arange(8) + np.arange(12)[:, None] * 9).ravel()
        t = np.concatenate([np.stack([i, i + 1, i + 10], 1), np.stack([i, i + 10, i + 9], 1)])
        rgb = np.array((92, 84, 78), float) * (.9 + .2 * v.reshape(-1, 1))
        parts.append(dict(v=np.concatenate([q, q + d * .006]), t=np.concatenate([t, t[:, ::-1] + len(q)]), rgb=np.concatenate([rgb, rgb]), name='blade'))
    elif holds == 'basket':  # woven of palm leaf, full of earth, on the head
        at = TOPS['top'] - [0, 0, drop + .012]
        u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 97), np.linspace(0, 1, 33))
        prof = np.interp(v, [0, .12, .5, .88, 1], [.03, .115, .165, .190, .182])
        z = np.interp(v, [0, .12, .5, .88, 1], [0, .008, .085, .165, .158])
        weave = np.sin(u * 36 + np.round(v * 14) * np.pi) * np.sin(v * 14 * np.pi)
        r = prof + .0022 * weave
        q = np.stack([np.cos(u) * r, np.sin(u) * r, z], 2).reshape(-1, 3) + at
        i = (np.arange(96) + np.arange(32)[:, None] * 97).ravel()
        t = np.concatenate([np.stack([i, i + 1, i + 98], 1), np.stack([i, i + 98, i + 97], 1)])
        parts.append(dict(v=q, t=t, rgb=np.array((168, 132, 80), float) * (.86 + .14 * weave.reshape(-1, 1)), name='basket'))
        h = np.interp(v, [0, 1], [1, 0])
        e = np.stack([np.cos(u) * .182 * h, np.sin(u) * .182 * h, .150 + .062 * (1 - h ** 1.6)], 2).reshape(-1, 3)
        e[:, 2] += .006 * N.smooth_noise(e * 1., 45, 3)
        parts.append(dict(v=e + at, t=t, rgb=np.array((186, 152, 108), float) * (1 + .12 * N.smooth_noise(e, 60, 5))[:, None], name='earth'))
    return parts


P0.LOW.update(cap=420, turban=420, scarf=1100, hoe=160, blade=160, basket=900, earth=300)
ROBE = dict(N.PEOPLE['steward'], cut=dict(half=.36, sleeve=.52, folds=11, blouse=.004), sash=.012, low=.13, foot=(.21, .23))
UP = {'L': ((-.02, .10, -.28), (.05, .26, .86)), 'R': ((.02, -.20, .17), (.03, -.19, 1.98))}
PEOPLE = {
    'digger': dict(ROBE, tall=1.69, age=.45, build=(.45, -.15), seed=31, linen=(92, 112, 142), belt=(70, 84, 108), tan=(.74, .62, .53), hat='cap', hatcloth=(232, 226, 210), holds='hoe', stubble=.2, bow=.42, nod=.20, step=.12, low=.20,
                   arms={'L': ((.18, .03, -.22), (.62, -.02, .74)), 'R': ((.10, -.10, -.24), (.33, -.09, .98))}, palm={'L': (0, .3, -1), 'R': (0, .3, 1)}, grip={'L': .85, 'R': .85}, face={'nose/nose-hump-incr': .5, 'head/head-rectangular': .4}),
    'boy': dict(ROBE, tall=1.34, age=-.75, build=(-.1, -.3), seed=32, linen=(222, 212, 190), belt=(222, 212, 190), tan=(.76, .65, .56), hat='cap', hatcloth=(150, 92, 66), holds='basket', stubble=0, low=.22, arms=UP, palm={'L': N.FLAT['L'], 'R': (0, 1, .3)}, grip={'L': .3, 'R': .35}, step=.07, face={'head/head-round': .5}),
    'girl': dict(ROBE, sex='female', skin=N.SKIN.format('young', 'female'), tall=1.38, age=-.65, build=(-.2, -.2), seed=33, linen=(120, 62, 58), belt=(120, 62, 58), tan=(.80, .69, .60), hat='scarf', hatcloth=(58, 52, 60), holds='basket', stubble=0, low=.14, arms=UP, palm={'L': N.FLAT['L'], 'R': (0, 1, .3)}, grip={'L': .3, 'R': .35}, step=.06, face={'head/head-oval': .5}),
    'foreman': dict(ROBE, skin=N.SKIN.format('old', 'male'), tall=1.71, age=.72, build=(.0, .15), seed=34, linen=(206, 198, 178), belt=(150, 60, 48), sash=.030, tan=(.76, .65, .56), hat='turban', hatcloth=(170, 70, 56), carry='staff', stubble=.30, arms=N.LEAN, grip={'L': .3, 'R': .75}, low=.09,
                    face={'nose/nose-hump-incr': .6, 'head/head-oval': .3, **N.both('cheek/cheek-volume-decr', .4)}),
}
N.head_of = head_of
P0.PEOPLE, P0.build = PEOPLE, build

if __name__ == '__main__':
    P0.main(sys.argv[1:])
