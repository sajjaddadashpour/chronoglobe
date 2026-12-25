#!/usr/bin/env python3
"""The boy whose hands are tied behind him in a heavy cloak: the marble statuettes IV and V of the garden (Mau 1896, p. 37).

    python3.13 tools/places/vettii/film/boy.py WORK     # writes WORK/boy.npz: v (metres, feet on z = 0 of the plinth), f

Mau: two boys, 0.56 m high, standing, the hands bound on the back by a heavy garment; the look is dull, a little smiling.
The text gives the pose, the size and the look. The body comes from MakeHuman (CC0), the cloth from Blender's cloth solver; the
folds, the locks of hair and the stump behind the leg are ours.
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PLACES = os.path.join(HERE, '..', '..')
sys.path[:0] = [PLACES, HERE]
from body import turn  # noqa: E402
from carved import fold, locks, merge, sheet, tube, twisted, wrap  # noqa: E402

spec = importlib.util.spec_from_file_location('people', os.path.join(PLACES, 'persepolis', 'people.py'))
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
Body = T.Body
KIND = 'male-child-averagemuscle-maxweight'
TALL, HIGH = 1.0, .56      # the height we shape at, and the statue's own


def make_body():
    b = Body({'macrodetails/caucasian-male-child': 1.25, f'macrodetails/universal-{KIND}': .8, 'macrodetails/universal-male-child-averagemuscle-averageweight': .3,
              f'macrodetails/proportions/{KIND}-uncommonproportions': .3, 'head/head-scale-horiz-incr': .5, 'head/head-scale-vert-incr': .4, 'head/head-scale-depth-incr': .5,
              'head/head-round': .7, 'head/head-fat-incr': .5, 'cheek/l-cheek-volume-incr': .7, 'cheek/r-cheek-volume-incr': .7, 'chin/chin-width-incr': .2,
              'expression/units/caucasian/mouth-corner-puller': .55, 'stomach/stomach-tone-decr': .3})
    b.v *= TALL / b.v[np.unique(b.faces), 2].max()
    b.head = np.array([b.v[b.meta['joints'][k['head']]].mean(0) for k in b.meta['bones']])
    return b


def pose(b0, t):
    """Weight on the right leg, the left knee a little forward, both hands behind the back, the head turned aside."""
    b = T.copy(b0)
    for s, q in (('L', 1), ('R', -1)):
        a = b.at('foot.' + s)
        b.aim('upperleg01.' + s, 'lowerleg01.' + s, b.at('lowerleg01.' + s) + [.05 * t if q > 0 else 0, -.012 * q, 0])
        b.aim('lowerleg01.' + s, 'foot.' + s, [a[0] + (-.02 if q > 0 else 0), q * .052, a[2]])
        b.rotate('foot.' + s, turn([0, 0, 1], .22 * q))
        sh = b.at('upperarm01.' + s)
        b.aim('upperarm01.' + s, 'lowerarm01.' + s, sh + np.array([.0, q * .30, 0]) * (1 - t) + np.array([-.085, q * .045, -.17]) * t)
        el = b.at('lowerarm01.' + s)
        b.aim('lowerarm01.' + s, 'wrist.' + s, el + np.array([0, q * .25, 0]) * (1 - t) + (np.array([-.125, q * .012, el[2] - .055]) - [el[0], el[1], el[2]] + np.array([0, 0, 0])) * t * [1, 1, 1])
        T.curl(b, s, .45 * t, .4)
    b.rotate('spine03', turn([1, 0, 0], .05 * t))
    b.rotate('neck02', turn([0, 0, 1], .30 * t))
    b.rotate('neck03', turn([0, 1, 0], .16 * t) @ turn([1, 0, 0], -.10 * t))
    return b


def main(work):
    B = make_body()
    steps = [pose(B, i / 8) for i in range(9)]
    pts = [s.posed() for s in steps]
    end, P, F = steps[-1], pts[-1], B.faces
    at = {j: end.at(j).round(3).tolist() for j in ('head', 'neck01', 'spine03', 'upperarm01.L', 'lowerarm01.L', 'wrist.L', 'wrist.R', 'upperleg01.L', 'lowerleg01.L', 'foot.L')}
    print(at, flush=True)

    def cloth(key, *a, **kw):
        p = os.path.join(work, f'boy-{key}.npy')
        if not os.path.exists(p):
            np.save(p, T.fall(*a, log=key, **kw))
        return np.load(p)
    parts, dressed = [], True
    use = F[(F < 13380).all(1)]
    parts.append((P, use, 0))
    ev, ef, *_, ref, _ = B.worn('eyes_high-poly')
    k = TALL / (B.raw[np.unique(F), 1].max() - B.low) / .1
    eyes = end.follow(ev * k, ref)
    ball = np.array([[np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)] for b in np.linspace(-np.pi / 2, np.pi / 2, 14) for a in np.arange(20) / 20 * 2 * np.pi])
    bf = np.array([[i * 20 + j, i * 20 + (j + 1) % 20, (i + 1) * 20 + (j + 1) % 20, (i + 1) * 20 + j] for i in range(13) for j in range(20)])
    mid = eyes[:, 1].mean()
    for s in (eyes[eyes[:, 1] < mid], eyes[eyes[:, 1] > mid]):          # solid eyeballs, without a pupil: that was painted on
        c = (s.min(0) + s.max(0)) / 2
        parts.append((c + ball * np.ptp(s[:, 1]) / 2 * 1.0, bf, 0))
    if dressed:
        waist_z = .515
        ring = P[(abs(P[:, 2] - waist_z) < .02) & (np.arange(len(P)) < 13380) & (np.hypot(P[:, 0], P[:, 1]) < .13)]
        w = (np.ptp(ring[:, 0]) / 2 + .008, np.ptp(ring[:, 1]) / 2 + .008)
        print('waist', w)
        c = np.array([ring[:, 0].mean(), ring[:, 1].mean()])
        n = 480
        A = np.arange(n) / n * 2 * np.pi
        warp = A / (2 * np.pi) + .030 * np.sin(2 * A + 1.0) + .013 * np.sin(5 * A + 2.2) + .008 * np.sin(9 * A)         # folds of unequal width
        K = end.at('neck01')[2]
        v, f, sew, pin, _, m = T.poncho(K + .035, .245, .090, .175, .36, .335, waist_z + .01, w, d=.011, neck=(.062, .066, .008), drop=.05)
        v[:, 0] = v[:, 0] * .72 - .005
        top = cloth('top', pts, F, v, f, sew, pins=pin, frames=130, move=60, pull=7, bend=.012, mass=.7, stiff=9, friction=6)[:m]
        f = np.asarray(f)
        parts.append((top, f[(top[f][..., 2] > .575).all(1)], .007))
        body = P[np.arange(len(P)) < 13380]
        arms = (abs(body[:, 1]) > .115) & (body[:, 2] > .40)
        trunk = body[~arms]
        # the skirt of the tunic, to the knee: carved folds that start narrow under the belt and open towards the hem
        z = np.linspace(.545, .292, 70)
        t = np.linspace(0, 1, 70)[:, None]
        R = wrap(trunk, c, z, n, hang=1.004) + .008
        a = .55 * fold(warp * 13 + .10 * np.sin(6 * t + A * 2)) + .45 * fold(warp * 22 + .3 + .15 * np.sin(4 * t + A * 3))
        b = fold(warp * 13 + .10 * np.sin(6 * t + A * 2), 1.3)
        k = np.clip((t - .12) / .5, 0, 1)
        R = R + (.004 + .010 * t) * (a * (1 - k) + b * k) * 1.5 + .010 * t ** 2
        Z = z[:, None] - .007 * t ** 3 * b + .004 * t ** 4 * np.sin(3 * A)
        parts.append((*sheet(R, Z, c, .010), 0))
        # the tunic pulled up a little over the belt
        z = np.concatenate([np.linspace(.660, .545, 26), np.linspace(.540, .512, 8)])
        out = np.interp(-z, [-.660, -.62, -.57, -.535, -.520, -.512], [.004, .010, .020, .027, .024, .008])[:, None]
        t = np.linspace(0, 1, len(z))[:, None]
        R = np.maximum(wrap(trunk, c, z, n, hang=.985), wrap(trunk, c, np.full(2, .545), n)[0]) + out * (.55 + .75 * fold(warp * 17 + .12 * np.sin(5 * t + 2 * A), 1.4) * np.clip(t * 1.5, .15, 1))
        Z = z[:, None] - .010 * np.clip((t - .5) * 2, 0, 1) * (np.sin(3 * A + 1) * .5 + fold(warp * 17) * .5)
        parts.append((*sheet(R, Z, c, .012), 0))
        # the heavy cloak, wound round body and arms and hanging down behind: it binds the hands
        under = np.concatenate([body, parts[-1][0], parts[-2][0]])
        far = lambda: np.cos(A - np.pi)                                     # 1 behind, -1 in front
        back = np.clip(.5 + .62 * far(), 0, 1) ** 1.2
        rim = .655 + .050 * np.sin(A + .2)
        tail = np.exp(-np.abs((A - np.pi - .10) / .62) ** 3)                      # the end that falls from the hands to the ground
        hem = np.maximum(rim - .055 - .25 * back - .015 * np.sin(2 * A) - .40 * tail, .002)
        zz = np.linspace(.72, -.01, 150)
        E = wrap(under, c, zz, n, soft=(4, 9), hang=.97)
        t = np.linspace(0, 1, 130)[:, None]
        Z = rim + (hem - rim) * t
        R = np.stack([np.interp(-Z[:, i], -zz, E[:, i]) for i in range(n)], 1)
        swag = fold((Z + .11 * np.cos((A - np.pi) * 1.0) * back - .02 * np.sin(3 * A)) / .062 + .35 * np.sin(2 * A), 1.5)       # sagging folds across the back
        down = fold(warp * 15 + .18 * np.sin(5 * t + A), 1.4)
        mixed = swag * (1 - t ** 1.5 * .75) + down * t ** 1.5 * .75
        R = R + .007 + .015 * mixed * np.clip(t * 5, .2, 1) + .012 * back * t
        parts.append((*sheet(R, Z - .008 * t ** 3 * down, c, .012), 0))
        at_rim = np.interp(np.arange(160) * n / 160, np.arange(n), R[0])
        a = np.arange(160) / 160 * 2 * np.pi
        roll = np.stack([c[0] + np.cos(a) * (at_rim + .002), c[1] + np.sin(a) * (at_rim + .002), .655 + .050 * np.sin(a + .2) + .004], 1)
        parts += [(p, q, 0) for p, q in twisted(roll, .021, 2, seed=3)]
    # hair: locks laid over the scalp
    n = T.normals(P, np.concatenate([F[:, :3], F[:, [0, 2, 3]]]))
    head, neck = end.at('head'), end.at('neck01')
    used = np.unique(use)
    crown = P[used[P[used, 2].argmax()]] + [-.025, 0, -.004]
    R = end.world()[0][end.names.index('head')]
    local = (P - head) @ R                                  # upright again, whatever the pose
    top = local[used, 2].max()
    sc = used[(local[used, 2] > top * .30)]
    x, y, z = local[sc].T
    hairline = np.where(x > .02, top * .74 - .9 * np.maximum(0, abs(y) - .045), np.where(x > -.030, top * .55, top * .24))
    ear = (abs(y) > .070) & (z < top * .62) & (x > -.035) & (x < .03)
    sc = sc[(z > hairline) & ~ear]
    print('scalp', len(sc), 'top', top)
    parts += [(p, q, 0) for p, q in locks(P[sc], n[sc], crown, None, .034)]
    # the square plinth, cut from the same block
    from corner import oblong
    v, f, t = oblong([(-.004, -.075), (0, -.070), (.002, -.02), (0, .004), (-.006, .009)], .165, .150, .006)
    parts.append((v + [-.030, 0, 0], [list(q) for q in f] + [list(q) for q in t], 0))
    v, f = merge(parts, float(os.environ.get('VOXEL', .0022)))
    v = (v + [.0, 0, .075]) * HIGH / TALL
    np.savez(os.path.join(work, 'boy.npz'), v=v.astype(np.float32), f=f)
    print('boy', len(v), 'points, high', np.ptp(v[:, 2]).round(3))


if __name__ == '__main__':
    main(sys.argv[1])
