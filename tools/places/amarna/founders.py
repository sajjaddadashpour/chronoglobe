#!/usr/bin/env python3
"""The people of the day the city was founded, about 1347 BCE: the king with his reins, two courtiers, a scribe, a stone carver and a
man with a measuring cord.

    python3.13 tools/places/amarna/founders.py [name ... | pack]   # writes crew-founding.glb, -colour.webp, -form.webp

What is known: the king came on a chariot of electrum, made a great offering and spoke to his courtiers (boundary stelae K, M and X).
What is ours: every face, the dress, the blue crown on this day, who stands where, and the carver and the measurer, whom no text names.
Bodies, linen and hair are those of the household (people.py). The faces are nobody's portrait, the king's included.
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault('PEOPLE_WORK', os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-founding'))
_s = importlib.util.spec_from_file_location('household', os.path.join(HERE, 'people.py'))
N = importlib.util.module_from_spec(_s)
_s.loader.exec_module(N)
from body import turn  # noqa: E402
import stela  # noqa: E402
from beasts import sculpted  # noqa: E402

P0, T = N.P0, N.P0
P0.STEM, P0.WORK = 'crew-founding', os.environ['PEOPLE_WORK']
plain, plain_pose, plain_head = N.build, N.pose, N.head_of
CORD, WOOD, GOLD, BLUE = (206, 184, 140), (128, 88, 54), (222, 176, 78), (38, 66, 140)
SEEN, CARVED = {}, {}


def pose(b0, who, t):
    b = plain_pose(b0, who, t)
    if who.get('bow'):  # from the hips, over three joints of the back
        for j in ('spine04', 'spine03', 'spine02'):
            b.rotate(j, turn([0, 1, 0], who['bow'] * t / 3))
    return b


def crown(who):
    """The blue crown, round the point between the eyes: a tall cap that swells backwards, with a raised edge on each side and gold discs."""
    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 121), np.linspace(0, 1, 61))
    top = v * np.pi / 2
    c, s = np.cos(u), np.sin(u)
    r = np.cos(top) ** .46
    x = -.088 + r * c * (.105 + .020 * np.sin(np.pi * v)) - .080 * np.sin(top) ** 1.5
    y = r * s * (.085 + .022 * np.sin(np.pi * np.clip(v * 1.15, 0, 1)))
    z = .034 + .186 * np.sin(top) ** .95 - .092 * np.clip(-c, 0, 1) * (1 - v) + .010 * np.clip(c, 0, 1) * (1 - v)
    side = np.exp(-((np.abs(s) - .93) / .16) ** 2) * np.exp(-((v - .42) / .20) ** 2)  # the ridge from the temple to the back
    y = y + np.sign(s) * side * .020
    p = np.stack([x, y, z], 2).reshape(-1, 3)
    i = (np.arange(120) + np.arange(60)[:, None] * 121).ravel()
    t = np.concatenate([np.stack([i, i + 1, i + 122], 1), np.stack([i, i + 122, i + 121], 1)])
    a, h = np.round(u * 18 / (2 * np.pi) + .5 * (np.round(v * 11) % 2)), np.round(v * 11)
    du, dv = (u * 18 / (2 * np.pi) + .5 * (h % 2) - a) * .034 * np.maximum(r, .2), (v * 11 - h) * .020
    disc = (np.hypot(du, dv) < .0042) & (v > .07) & (v < .93)
    rgb = np.where(disc[..., None], np.array(GOLD, float), np.array(BLUE, float))
    rgb = np.where(((v < .055))[..., None], np.array(GOLD, float) * .95, rgb)
    return p, t, rgb.reshape(-1, 3)


def head_of(end, B, P, who, skin=None):
    got, parts = plain_head(end, B, P, who, skin)
    E, k = got
    SEEN['put'] = lambda q: P0.follow_head(end, B, np.asarray(q, float) * k + E)
    if who.get('crown'):
        p, t, rgb = crown(who)
        parts.append(dict(v=SEEN['put'](p), t=t, rgb=rgb, name='crown'))
        s = np.linspace(0, 1, 40)  # the cobra at the brow
        line = np.stack([.012 + .030 * np.sin(s * np.pi) * (1 - s * .4), .004 * np.sin(s * 9), .040 + .062 * s], 1)
        parts.append(tube(SEEN['put'](line), .0055 + .0045 * np.sin(np.clip((s - .45) / .55, 0, 1) * np.pi), GOLD, 'cobra'))
    return got, parts


def tube(line, r, rgb, name, n=10):
    line, r = np.asarray(line, float), np.broadcast_to(r, len(line))
    d = np.gradient(line, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    up = np.where(np.abs(d[:, 2:]) > .9, [[1., 0, 0]], [[0, 0, 1.]])
    a = np.cross(d, up)
    a /= np.linalg.norm(a, axis=1)[:, None]
    b = np.cross(d, a)
    w = np.linspace(0, 2 * np.pi, n, endpoint=False)
    v = (line[:, None] + (a[:, None] * np.cos(w)[:, None] + b[:, None] * np.sin(w)[:, None]) * r[:, None, None]).reshape(-1, 3)
    i = np.arange((len(line) - 1) * n)
    j = i // n * n + (i + 1) % n
    t = np.concatenate([np.stack([i, j, j + n], 1), np.stack([i, j + n, i + n], 1)])
    m = N.normals(v, t)
    if (m * (v - np.repeat(line, n, 0))).sum() < 0:
        t = t[:, ::-1]
    return dict(v=v, t=t, rgb=np.array(rgb, float) * (1 + .10 * np.sin(v @ [700, 500, 900]))[:, None], name=name)


def collar(B, P):
    """A broad collar: rows of glazed beads, laid on the skin."""
    f = B.faces[(B.faces < N.INNER).all(1)]
    v, t, _ = N.refine(P, f, np.zeros((len(f), f.shape[1], 2)), 2)
    r0, _, _ = N.refine(B.v, f, np.zeros((len(f), f.shape[1], 2)), 2)
    c = B.at('neck01')
    d = np.hypot((r0[:, 0] - c[0]) * .92, r0[:, 1])
    high = r0[:, 2] - c[2]
    far = np.hypot(d, np.minimum(0, high) * .9)
    on = (far > .070) & (far < .172) & (high > -.17) & (high < .020) & ~((high > -.045) & (r0[:, 0] > c[0] + .062))
    keep = on[t].all(1)
    n = N.normals(v, t)
    k = ((far - .070) / .102 * 7)
    rows = np.array([(38, 92, 128), (196, 154, 70), (150, 52, 40), (60, 118, 104), (196, 154, 70), (38, 92, 128), (222, 206, 170), (196, 154, 70)], float)
    rgb = rows[np.clip(k.astype(int), 0, 7)] * (.80 + .20 * np.abs(np.sin(k * np.pi)))[:, None]
    ids = np.unique(t[keep])
    new = -np.ones(len(v), int)
    new[ids] = np.arange(len(ids))
    return dict(v=v[ids] + n[ids] * .006, t=new[t[keep]], rgb=rgb[ids], name='collar')


def build(name, who):
    if who.get('beast'):
        return sculpted(name)
    if who.get('stela'):
        if not CARVED:
            CARVED.update(zip('hc', stela.face(*(stela.pressed(build(n, w), high) for n, w, high in (('praying', PRESSED['praying'], 1.30), ('queen', PRESSED['queen'], 1.14))))))
        return stela.half(who['stela'], CARVED['h'], CARVED['c'])
    parts = plain(name, who)
    B = N.make_body(who)
    end = N.pose(B, who, 1.)
    P = end.posed()
    drop = P[np.unique(B.faces[(B.faces < N.INNER).all(1)]), 2].min()
    fist = {s: (end.at('finger3-2.' + s) + end.at('finger3-3.' + s) + end.at('wrist.' + s) * .6 + end.at('finger2-2.' + s) * .8 + end.at('finger1-3.' + s) * .6) / 4 - [0, 0, drop] for s in 'LR'}
    print(name, {s: q.round(3).tolist() for s, q in fist.items()}, flush=True)
    if who.get('collar'):
        q = collar(B, P)
        q['v'] = q['v'] - [0, 0, drop]
        parts.append(q)
    holds, a, b = who.get('holds'), fist['L'], fist['R']
    if holds == 'cord':
        parts.append(tube([a - (b - a) * .25, a, (a + b) / 2, b, b + (b - a) * .30], .0045, CORD, 'cord'))
        s = np.linspace(0, 5 * 2 * np.pi, 150)
        c = a - (b - a) * .25
        parts.append(tube(np.stack([c[0] + .012 * np.sin(s * .2) - .01, c[1] + .075 * np.sin(s) * (1 + .05 * np.sin(s * .37)), c[2] - .125 + .125 * np.cos(s) * (1 + .06 * np.sin(s * .23))], 1), .0045, CORD, 'coil', 6))
    elif holds == 'chisel':  # a bronze chisel in the left fist, a round wooden mallet in the right
        d = np.array([1., 0, .05])
        parts.append(tube([a - d * .09, a, a + d * .10, a + d * .125], [.008, .008, .007, .003], (150, 104, 58), 'chisel'))
        d = np.array([.35, .10, .93])
        d /= np.linalg.norm(d)
        s = np.linspace(0, 1, 14)
        parts.append(tube(b + d * (s[:, None] * .34 - .10), np.interp(s, [0, .38, .48, .75, .97, 1], [.012, .012, .034, .044, .040, .004]), WOOD, 'mallet', 20))
    elif holds == 'palette':  # a sheet of papyrus on a board, and a reed pen
        c = a + [.055, -.035, .014]
        for z, rgb, w in ((0, WOOD, 1.), (.006, (222, 204, 160), .94)):
            v = np.array([[x * .115 * w, y * .080 * w, z + h * .005 + x * .02] for h in (0, 1) for x in (-1, 1) for y in (-1, 1)]) + c
            t = np.array([(0, 1, 3), (0, 3, 2), (4, 7, 5), (4, 6, 7), (0, 5, 1), (0, 4, 5), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 7, 3), (1, 5, 7)])
            m = N.normals(v, t)
            t = t if (m * (v - v.mean(0))).sum() > 0 else t[:, ::-1]
            parts.append(dict(v=v, t=t, rgb=np.tile(np.array(rgb, float), (8, 1)), name='board'))
        parts.append(tube([b + [-.03, 0, .07], b, b + [.045, .02, -.055]], .003, (96, 66, 38), 'pen', 6))
    return parts


P0.LOW.update(crown=1400, cobra=120, collar=900, cord=90, coil=900, chisel=80, mallet=560, board=12, pen=30)
BOTH = {'L': ((.10, .11, -.23), (.36, .13, 1.17)), 'R': ((.10, -.11, -.23), (.36, -.13, 1.17))}
PRAISE = {'L': ((.17, .11, -.15), (.40, .14, 1.52)), 'R': ((.17, -.11, -.15), (.40, -.14, 1.52))}
LOW = {'L': ((.10, .09, -.25), (.24, .10, .70)), 'R': ((.10, -.09, -.25), (.24, -.10, .70))}
SKIN, kin, both = N.SKIN, N.kin, N.both
BASE = N.BASE
PEOPLE = {
    'king': dict(BASE, sex='male', skin=SKIN.format('young', 'male'), tall=1.68, age=.38, build=(-.15, .15), kin=kin(.40), tan=(.80, .69, .60), dress='kilt', low=.30, foot=(.20, .225), folds=17, linen=(244, 239, 226), style='shaved', stubble=.04, crown=True, collar=True,
                 arms=BOTH, grip={'L': .85, 'R': .85}, palm={'L': (0, -1, 0), 'R': (0, 1, 0)}, step=.05, seed=21,
                 face={'head/head-oval': .8, 'chin/chin-height-incr': .4, 'nose/nose-scale-vert-incr': .3, 'mouth/mouth-lowerlip-volume-incr': .4, **both('cheek/cheek-volume-decr', .4)}),
    'courtier': dict(N.PEOPLE['master'], tall=1.63, age=.62, build=(-.1, .75), seed=22, arms=PRAISE, palm={'L': (1, 0, .2), 'R': (1, 0, .2)}, grip={'L': .08, 'R': .08}, turn=0, collar=False, tan=(.78, .67, .58)),
    'bowing': dict(N.PEOPLE['steward'], tall=1.61, age=.45, build=(.1, .2), seed=23, arms=LOW, palm={'L': (-.4, 0, -1), 'R': (-.4, 0, -1)}, grip={'L': .1, 'R': .1}, bow=.62, nod=.25, low=.12, linen=(238, 231, 214)),
    'scribe': dict(N.PEOPLE['steward'], tall=1.59, age=.30, build=(-.2, -.2), seed=24, arms={'L': ((.03, .10, -.26), (.25, .08, 1.02)), 'R': ((.05, -.12, -.25), (.31, -.03, 1.13))}, palm={'L': (0, 0, 1), 'R': (0, .6, -1)}, grip={'L': .25, 'R': .6}, holds='palette', nod=.22, low=.30,
                   style='short', locks=dict(long=.016, wide=.0065, lift=.0030, body=.0034, trim=.055, nape=-.070, curl=1.2), face={'head/head-oval': .5, 'nose/nose-hump-incr': .3}),
    'carver': dict(N.PEOPLE['gardener'], tall=1.62, age=.40, build=(.75, -.25), seed=25, carry=None, holds='chisel', arms={'L': ((.17, .08, -.16), (.40, .05, 1.42)), 'R': ((.10, -.18, -.12), (.30, -.18, 1.47))}, palm={'L': (0, -1, 0), 'R': (0, .6, 1)}, grip={'L': .85, 'R': .85}, nod=-.04, linen=(206, 190, 156),
                   face={'head/head-square': .4, 'nose/nose-width3-incr': .3, 'chin/chin-width-incr': .4}),
    'measurer': dict(N.PEOPLE['gardener'], tall=1.64, age=.12, build=(.45, -.45), seed=26, carry=None, holds='cord', arms={'L': ((.00, .085, -.27), (.170, .060, 1.00)), 'R': ((.05, -.07, -.26), (.340, -.030, 1.055))}, palm={'L': (1, 0, .2), 'R': (1, 0, .2)}, grip={'L': .85, 'R': .85}, nod=.10, step=.06,
                     face={'head/head-oval': .5, 'nose/nose-width3-incr': .2}),
}
PRESSED = {  # the two figures on the stela
    'praying': dict(PEOPLE['king'], arms=PRAISE, palm={'L': (1, 0, .2), 'R': (1, 0, .2)}, grip={'L': .08, 'R': .08}, step=.10, collar=False),
    'queen': dict(N.PEOPLE['lady'], arms=PRAISE, palm={'L': (1, 0, .2), 'R': (1, 0, .2)}, grip={'L': .08, 'R': .08}, turn=0),
}
PEOPLE.update({n: dict(stela=n) for n in ('upper', 'lower')})
PEOPLE.update({n: dict(beast=True) for n in ('horse', 'longhorn', 'shorthorn', 'goose')})
P0.LOW.update(horse=9000, longhorn=8000, shorthorn=7000, goose=2200)
N.pose, N.head_of = pose, head_of
P0.PEOPLE, P0.build = PEOPLE, build

if __name__ == '__main__':
    P0.main(sys.argv[1:])
