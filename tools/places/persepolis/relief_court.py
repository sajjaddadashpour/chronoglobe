#!/usr/bin/env python3
"""The king and his court for the large door carvings, as full 3D figures. reliefs.py presses them flat into the stone.

    python3.13 tools/places/persepolis/relief_court.py [name ...]     # needs what people.py needs; a few minutes each

Who is there, how each stands and what each holds follows Schmidt, Persepolis I: the audience scene of the Hundred Column
Hall (pp. 132-34, pls. 96-99), the clearer one of the Treasury (pp. 162-69, pls. 119-23) and the walking king of the Council
Hall (p. 116, pls. 75-76). The figures are our own; colours and faces are ours too, but for the king's red robe, blue hem and blue shoes, which Herzfeld still saw
on the doorways of the Council Hall (p. 116). Dress and hair are made as for the
people of the walk (people.py), and the king really sits: his robe is draped over bent knees.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..')]
import people as P  # noqa: E402
from press import point_normals  # noqa: E402
from relief_people import WORK, corner_colour  # noqa: E402

P.WORK = WORK
GOLD, WOOD = (214, 168, 74), (120, 78, 46)
HAIR = (30, 42, 72)  # blue, as on the carvings that kept their paint
NOSE = dict(nose__nose_hump_incr=.8, nose__nose_scale_vert_incr=.4, head__head_rectangular=.4)
LORD = dict(P.PEOPLE['noble'], hair=HAIR, grey=0, tall=1.70, dagger=False, face=P.FACE(('cheek', 'cheek-bones-incr', .4), **NOSE))
MEDE = dict(P.PEOPLE['mede'], hair=HAIR, tall=1.70, overcoat=None, turn=.30, hat='round', step=.10, face=P.FACE(('cheek', 'cheek-bones-incr', .4), **NOSE))
KING = dict(LORD, hat='royal', turn=.12, build=(.25, .2), age=.45, weave='rosette', cloth=((160, 46, 40), (218, 172, 80), (234, 222, 194)), trim=(48, 82, 142), belt=(206, 160, 72), shoe=(52, 88, 146), strap=(206, 160, 72), gold=True, groom=dict(tip=.155, wavy=False, size=.0092, bunch=1.25), seed=21)
CAST = {
    # enthroned: the long staff in the near hand, a lotus in the far one
    'king_sits': dict(KING, sit=1.47, arms={'R': ((.10, -.10, -.22), (.42, -.12, 1.24)), 'L': ((.08, .10, -.25), (.36, .10, 1.11))}, grip={'L': .8, 'R': .8}, palm={'L': (0, 0, 1), 'R': (0, 0, 1)}, carry='king'),
    'king_walks': dict(KING, step=.13, turn=.30, arms={'R': ((.10, -.10, -.22), (.36, -.12, 1.12)), 'L': ((.08, .10, -.25), (.28, .06, 1.18))}, grip={'L': .8, 'R': .8}, palm={'L': (0, 0, 1), 'R': (0, 0, 1)}, carry='king', seed=22),
    # the attendant with fly-whisk and towel, muffled in a soft hood and without a beard
    'whisk': dict(LORD, hat='hood', turn=.30, step=.05, gold=False, weave='castle', cloth=((214, 196, 156), (92, 116, 140), (150, 96, 48)), trim=(70, 104, 128), groom=dict(bare=True, size=.0070), arms={'R': ((.14, -.10, -.16), (.36, -.10, 1.34)), 'L': ((.02, .10, -.27), (.26, -.02, 1.02))}, grip={'L': .6, 'R': .85}, palm={'L': (0, 0, 1), 'R': (0, 0, 1)}, carry='whisk', seed=23),
    'parasol': dict(LORD, hat='fluted', turn=.30, step=.11, gold=False, weave='stripe', cloth=((196, 150, 78), (232, 216, 178), (120, 62, 44)), trim=(120, 56, 48), groom=dict(tip=.035, size=.0072), arms={'R': ((.14, -.10, -.14), (.36, -.10, 1.36)), 'L': ((.05, .10, -.25), (.33, .04, 1.12))}, grip={'L': .85, 'R': .85}, palm={'L': (0, 0, 1), 'R': (0, 0, 1)}, carry='parasol', seed=24),
    'pail': dict(LORD, hat='hood', turn=.30, step=.04, gold=False, weave='rosette', cloth=((96, 112, 84), (216, 180, 100), (232, 220, 190)), trim=(150, 62, 50), groom=dict(tip=.03, size=.0070), arms={'R': ((.03, -.10, -.27), (.24, -.12, .98)), 'L': ((.03, .12, -.26), (.22, -.03, 1.06))}, grip={'L': .4, 'R': .9}, palm={'L': (0, 0, 1), 'R': (0, 0, 1)}, carry='pail', seed=25),
    # the Mede who carries the king's axe and bow case, and the one who bows before the throne, hand to his lips
    'weapons': dict(MEDE, cloth=((128, 70, 78), (206, 164, 92), (60, 44, 60)), trim=(206, 164, 84), legs=(178, 140, 80), gold=True, groom=dict(tip=.032, size=.0070), arms={'R': ((.03, -.10, -.27), (.31, -.13, 1.06)), 'L': ((.04, .10, -.26), (.28, .07, 1.20))}, grip={'L': .8, 'R': .9}, palm={'L': (0, 0, 1), 'R': (0, 0, 1)}, carry='weapons', seed=26),
    'bows': dict(MEDE, cloth=((88, 112, 126), (206, 164, 92), (60, 44, 60)), trim=(196, 152, 76), legs=(150, 62, 50), gold=True, groom=dict(tip=.032, size=.0070), bow=.16, arms={'R': ((.05, -.09, -.26), (.25, -.14, 1.00)), 'L': ((.12, .04, -.22), (.21, .035, 1.475))}, grip={'L': .15, 'R': .9}, palm={'L': (-.4, 0, 1), 'R': (0, 0, 1)}, carry='rod', seed=27),
}

plain_cap, plain_pose = P.cap, P.pose


def cap(kind, E, k):
    if kind != 'royal':
        return plain_cap(kind, E, k)
    # the king's upright tiara: smooth, a little wider at the top, with a low step at the rim
    v, f = P.shell([(.001, .206), (.100, .208), (.1165, .208), (.1190, .203), (.1185, .192), (.1145, .189), (.1100, .150), (.1055, .100), (.1025, .058), (.0995, .034), (.094, .032), (.090, .05)][::-1], 200)
    c = np.full((len(v), 3), (218, 176, 88), float)
    c[v[:, 2] > .190] = (232, 200, 120)
    return v * [1.03 * k, .97 * k, k] + [E[0] - .071 * k, 0, E[2]], P.tris(f), c


def pose(b0, who, t):
    b = plain_pose(b0, who, t)
    if who.get('sit'):  # thighs forward, shins straight down, the near foot a little ahead
        for s, q in (('L', 1), ('R', -1)):
            a, g = b.at('upperleg01.' + s), who['sit'] * t
            b.aim('upperleg01.' + s, 'lowerleg01.' + s, a + [np.sin(g), q * .04, -np.cos(g)])
            n = b.at('lowerleg01.' + s)
            b.aim('lowerleg01.' + s, 'foot.' + s, n + [.10 * t + (.05 * t if q < 0 else 0), 0, -1])
    return b


P.cap, P.pose = cap, pose


def held(end, kind):
    grip = lambda s: (end.at('finger3-2.' + s) + end.at('finger3-3.' + s) + end.at('wrist.' + s) * .6 + end.at('finger2-2.' + s) * .8 + end.at('finger1-3.' + s) * .6) / 4.0
    out = []

    def add(v, t, c):
        out.append(dict(v=v, t=t, rgb=np.tile(np.array(c, float), (len(v), 1))))

    def pole(a, b, r, c, rings=0, r1=None):
        """A straight pole; rings: how many turned beads sit on it."""
        a, b = np.array(a, float), np.array(b, float)
        add(*P.rod(a, b, r, r1 or r), c)
        for i in range(rings):
            m = a + (b - a) * (i + .5) / rings
            d = (b - a) / rings
            add(*P.rod(m - d * .34, m, r * 1.05, r * 1.55), c)
            add(*P.rod(m, m + d * .34, r * 1.55, r * 1.05), c)

    def lotus(g, d, s=1.):
        d = np.array(d, float) / np.linalg.norm(d)
        w = np.array([d[2], 0, -d[0]])
        add(*P.rod(g - d * .10, g + d * .13 * s, .007, .007), (80, 130, 90))
        for e in (-1, 1):  # two buds beside the flower
            add(*P.rod(g + d * .05, g + d * .10 * s + w * .045 * e, .005, .005), (80, 130, 90))
            add(*P.rod(g + d * .095 * s + w * .043 * e, g + d * .15 * s + w * .058 * e, .014, .004), (110, 160, 180))
        for i in range(11):
            a = (i - 5) * .115
            q = d * np.cos(a) + w * np.sin(a)
            add(*P.rod(g + d * .115 * s + w * .010 * (i - 5) * .6, g + d * .115 * s + q * .100 * s + w * .012 * (i - 5) * .5, .008, .010), (110, 160, 180) if i % 2 else (232, 224, 206))
    if kind == 'king':
        g, h = grip('R'), grip('L')
        foot = np.array([g[0] + (.38 if end.at('lowerleg01.R')[0] > .3 else .06), -.27 if end.at('lowerleg01.R')[0] > .3 else g[1], .30 if end.at('lowerleg01.R')[0] > .3 else .01])
        d = (g - foot) / np.linalg.norm(g - foot)
        pole(foot, g + d * .16, .0135, GOLD)
        add(*P.rod(g + d * .15, g + d * .19, .017, .026), GOLD)
        add(*P.rod(g + d * .19, g + d * .225, .026, .012), GOLD)
        lotus(h, (.18, 0, 1), 1.15)
    elif kind == 'whisk':
        g, h = grip('R'), grip('L')
        up = np.array([.02, 0, 1.])
        up /= np.linalg.norm(up)
        a = g - up * .10
        pole(a, g + up * .94, .0155, GOLD, 25)
        p0 = g + up * .94  # the tail of hair, bending forward over the king
        s = np.linspace(0, 1, 26)
        c = p0 + np.stack([.34 * s ** 1.15 + .02 * s, 0 * s, .15 * np.sin(np.minimum(1, s * 1.18) * np.pi * .62)], 1)
        for i in range(25):
            r = lambda q: .020 + .030 * np.sin(np.pi * min(1, q * .92 + .06)) ** .8
            add(*P.rod(c[i], c[i + 1] + (c[i + 1] - c[i]) * .15, r(s[i]), r(s[i + 1])), (236, 226, 202) if i % 2 else (222, 208, 178))
        # the towel over the other hand, folded lengthwise, with a fringe
        for i in range(5):
            x = h[0] - .032 + i * .016
            add(*P.rod((x, h[1] - .05 - .004 * (i % 2), h[2] + .05), (x - .006 + .004 * i, h[1] - .055, h[2] - .42), .0105, .0125), (238, 230, 212) if i % 2 else (222, 210, 186))
            for e in (-.004, .004):
                add(*P.rod((x - .006 + .004 * i + e, h[1] - .055, h[2] - .42), (x - .006 + .004 * i + e * 1.6, h[1] - .055, h[2] - .47), .003, .002), (206, 160, 72))
    elif kind == 'parasol':
        g = grip('R')
        top = np.array([g[0] + .10, g[1], g[2] + .92])
        pole((g[0] - .07, g[1], g[2] - .36), top, .0135, GOLD)
        v, f = P.shell([(.012, .165), (.018, .150), (.10, .135), (.24, .085), (.36, .012), (.392, -.050), (.384, -.052), (.35, .000), (.10, .11)], 220, lambda a: .016 * np.abs(np.sin(a * 11)))
        add(v + top, P.tris(f), (164, 56, 44))
        add(*P.rod(top + [0, 0, .15], top + [0, 0, .20], .024, .010), GOLD)
        for a in np.linspace(0, 2 * np.pi, 44, endpoint=False):
            b = top + [.388 * np.cos(a), .388 * np.sin(a), -.05]
            add(*P.rod(b, b - [0, 0, .045], .006, .012), GOLD if int(a * 7.01) % 2 else (70, 100, 140))
    elif kind == 'pail':
        g = grip('R')
        add(*P.rod(g - [.055, 0, .155], g - [.055, 0, .005], .0045, .0045), GOLD)
        add(*P.rod(g + [.055, 0, -.155], g + [.055, 0, -.005], .0045, .0045), GOLD)
        add(*P.rod(g - [.055, 0, .006], g + [.055, 0, -.006], .0055, .0055), GOLD)
        v, f = P.shell([(.001, 0), (.058, .001), (.064, .012), (.060, .020), (.066, .10), (.071, .115), (.071, .127), (.04, .15), (.012, .165), (.001, .167)], 90)
        add(v + g - [0, 0, .285], P.tris(f), (206, 172, 92))
        for z in (.045, .065, .085):
            add(*P.ring(g - [0, 0, .285 - z], .0650, .0022, [1, 0, 0], [0, 1, 0], 60), (176, 132, 60))
    elif kind == 'weapons':
        g, h = grip('R'), grip('L')
        pole(g - [.015, 0, .60], g + [.004, 0, .075], .0125, WOOD)  # the axe, head up beside the fist
        z = g + [.004, -.004, .085]
        for e in (-1, 1):
            v, t = P.rod(z, z + [.105 * e, 0, .012 * e], .013, .036 if e > 0 else .008)
            v[:, 1] = z[1] + (v[:, 1] - z[1]) * .4
            add(v, t, (196, 200, 200))
        # the bow case on his back, held by its strap
        b = np.array([-.20, -.02, 1.50])
        for i, (x, zt, r) in enumerate(((.010, .02, .050), (-.012, -.13, .066), (-.010, -.28, .070), (.022, -.42, .058))):
            nx = ((-.012, -.13, .066), (-.010, -.28, .070), (.022, -.42, .058), (.070, -.52, .030))[i]
            v, t = P.rod(b + [x, 0, zt], b + [nx[0], 0, nx[1]], r, nx[2], 36)
            v[:, 1] = b[1] + (v[:, 1] - b[1]) * .5
            add(v, t, (150, 92, 54))
        add(*P.rod(b + [.01, 0, .0], b + [.03, 0, .15], .020, .011), GOLD)
        q = h + [0, 0, .01]
        for i in range(8):
            a, c = (b + [.03, .03, -.02]) * (1 - i / 8) + q * i / 8, (b + [.03, .03, -.02]) * (1 - (i + 1) / 8) + q * (i + 1) / 8
            add(*P.rod(a, c, .007, .007), (96, 58, 36))
        add(*P.ring(q + [.0, -.02, -.06], .045, .005, [1, 0, 0], [0, 0, 1], 40), (96, 58, 36))
    elif kind == 'rod':
        g = grip('R')
        d = np.array([.40, 0, -1.])
        d /= np.linalg.norm(d)
        pole(g - d * .16, g + d * (g[2] - .02) / -d[2], .0125, WOOD)
        add(*P.rod(g - d * .20, g - d * .15, .021, .017), GOLD)
    return out


def finer(v, n, t, w, times=2):
    """Each triangle into four, `times` over; directions n and corner values w are carried along."""
    for _ in range(times):
        m = len(t)
        e = np.sort(t[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), 1)
        k, back = np.unique(e, axis=0, return_inverse=True)
        a = len(v) + back.reshape(m, 3)
        q = n[k].mean(1)
        v, n = np.vstack([v, v[k].mean(1)]), np.vstack([n, q / (np.linalg.norm(q, axis=1, keepdims=True) + 1e-9)])
        A, B, C = t.T
        ab, bc, ca = a.T
        h = (w + np.roll(w, -1, 1)) / 2  # corner values half way along the three edges
        t = np.stack([A, ab, ca, ab, B, bc, ca, bc, C, ab, bc, ca], 1).reshape(-1, 3)
        w = np.stack([w[:, 0], h[:, 0], h[:, 2], h[:, 0], w[:, 1], h[:, 1], h[:, 2], h[:, 1], w[:, 2], h[:, 0], h[:, 1], h[:, 2]], 1).reshape(-1, 3, w.shape[-1])
    return v, n, t, w


def hang(v):
    """Below zero where the seated king's robe is: over the thighs, then down the shins to the feet, and not behind them."""
    x, z = v[:, 0], v[:, 2]
    fall = np.clip((.80 - z) / .33, 0, 1)
    hem = .456 + .0035 * np.sin(x * 60) + .10 * np.clip(.44 - x, 0, .1)
    behind = .245 + .085 * fall ** .7 - x
    return np.maximum(hem - z, np.minimum(behind, .79 - z))


def cut(v, n, t, w):
    """Cut the robe off along hang(), and give the new edge its gold border."""
    f = hang(v)
    F = f[t]
    keep = (F < 0).any(1)
    t, F, w = t[keep], F[keep], w[keep].copy()
    v, n, new = v.copy(), n.copy(), {}
    for i in np.nonzero((F >= 0).any(1))[0]:  # corners past the line slide back onto it
        o = [j for j in range(3) if F[i, j] < 0]
        for j in range(3):
            if F[i, j] >= 0:
                a, b = t[i, j], t[i, min(o, key=lambda q: t[i, q])]
                if a not in new:
                    r = f[a] / (f[a] - f[b])
                    new[a] = v[a] + (v[b] - v[a]) * r
    for a, q in new.items():
        v[a] = q
    return v, n, t, w


def main(names):
    os.makedirs(WORK, exist_ok=True)
    for name in names or CAST:
        who = CAST[name]
        parts = P.build(name, dict(who, carry=None))
        end = P.pose(P.make_body(who), who, 1)
        parts += held(end, who['carry'])
        for i in 'LR' if name in ('weapons', 'bows') else '':  # the thighs, where the coat swings open
            v, t = P.rod(end.at('upperleg01.' + i), end.at('lowerleg01.' + i) + [0, 0, .02], .078, .064, 48)
            parts.append(dict(v=v, t=t, rgb=np.tile(np.array(who['legs'], float), (len(v), 1))))
        for i in 'LR' if who['hat'] == 'royal' else '':
            a, b = end.at('wrist.' + i), end.at('lowerarm01.' + i)
            d = (b - a) / np.linalg.norm(b - a)
            u = np.cross(d, [0, 0, 1])
            u /= np.linalg.norm(u)
            for q in (.012, .024):
                v, t = P.ring(a + d * q, .0335, .0052, u, np.cross(d, u), 60)
                parts.append(dict(v=v, t=t, rgb=np.tile(np.array(GOLD, float), (len(v), 1))))
        V, N, T, C, n = [], [], [], [], 0
        for p in parts:
            if p.get('name') == 'torque' and who['hat'] == 'royal':  # hidden under curls and beard
                continue
            if p.get('name') == 'hood':  # the plain muffling cap of the court, without the knobs of the delegations
                p = dict(p, t=p['t'][(p['t'] < 36000).all(1)])
            if 'surf' in p:  # woven cloth: fine enough for the pattern to be read
                v, t, uv = p['surf']
                v, d, t, uv = finer(np.asarray(v, float), point_normals(v, t), np.asarray(t), np.asarray(uv, float))
                if who.get('sit') and v[:, 2].min() < .5:
                    v, d, t, uv = cut(v, d, t, uv)
                _, _, c = corner_colour(dict(p, surf=(v, t, uv)))
                if who.get('sit') and v[:, 2].min() < .5:
                    e = np.clip((.456 + .10 * np.clip(.44 - v[:, 0], 0, .1) + .034 - v[:, 2])[t] / .004, 0, 1)[..., None]
                    c = c * (1 - e) + np.array(p['trim'], float) * e
            else:
                v, t, c = corner_colour(p)
                d = point_normals(v, t)
            V.append(v)
            N.append(d)
            T.append(t + n)
            C.append(c)
            n += len(v)
        V = np.concatenate(V)
        if who.get('bow'):  # he bends from the hips; the rod in his hand still reaches the ground
            hip, z = end.at('upperleg01.R')[2] + .06, V[:, 2]
            a = who['bow'] * P.step(hip - .06, hip + .22, z)
            x, h = V[:, 0], z - hip
            V = np.stack([x * np.cos(a) + h * np.sin(a), V[:, 1], hip + h * np.cos(a) - x * np.sin(a)], 1)
        np.savez(os.path.join(WORK, name + '.npz'), v=V.astype(np.float32), n=np.concatenate(N).astype(np.float32), t=np.concatenate(T).astype(np.int32), c=np.clip(np.concatenate(C), 0, 255).astype(np.uint8), foot=end.at('foot.L'))
        print(name, n, V.min(0).round(2), V.max(0).round(2), flush=True)


if __name__ == '__main__':
    main(sys.argv[1:])
