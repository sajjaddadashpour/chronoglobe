#!/usr/bin/env python3
"""The other statuettes of the garden, after the descriptions in Mau 1896, pp. 36 to 38 (his numbers I to III and VI to IX).

    python3 tools/places/vettii/film/statues.py WORK [name ...]     # writes WORK/<name>.npz: v (metres, plinth on z = 0), f

The text gives pose, size and what each one holds. The body comes from MakeHuman (CC0); faces, hair, folds and the stumps are ours.
Every figure is dressed here, though the real ones wear a fawn skin at most. boy.py makes the two boys with bound hands (IV, V).
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
import boy  # noqa: E402
from boy import T, Body, turn  # noqa: E402
from carved import fold, locks, merge, sheet, tube, wrap  # noqa: E402

AVG = 'male-young-averagemuscle-averageweight'
X, Y, Z = np.eye(3)


# ---------- small solids ----------
def egg(at, r, R=np.eye(3), n=24, m=14):
    a, b = np.arange(n) / n * 2 * np.pi, np.linspace(-np.pi / 2, np.pi / 2, m)
    v = np.stack([np.cos(b)[:, None] * np.cos(a), np.cos(b)[:, None] * np.sin(a), np.broadcast_to(np.sin(b)[:, None], (m, n))], -1).reshape(-1, 3)
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]
    return v * r @ np.asarray(R).T + at, f, 0


def rod(path, r, n=12, flat=1., up=(0, 0, 1)):
    return (*tube(np.asarray(path, float), r, n, flat, up), 0)


def curve(*p, n=16):
    """A smooth line through a few points."""
    from scipy.interpolate import CubicSpline
    p = np.asarray(p, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    return CubicSpline(s, p)(np.linspace(0, s[-1], n))


def lathe(profile, at, R=np.eye(3), n=40, wave=None):
    p = np.asarray(profile, float)
    a = np.arange(n) / n * 2 * np.pi
    r = p[:, 0][:, None] * (1 + (wave(a) if wave else 0 * a))
    v = np.stack([r * np.cos(a), r * np.sin(a), np.broadcast_to(p[:, 1][:, None], r.shape)], -1).reshape(-1, 3)
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(p) - 1) for j in range(n)]
    return v @ np.asarray(R).T + at, f, 0


def axes(x, z=Z):
    """A frame whose first axis looks along x and whose third stays near z."""
    x = np.asarray(x, float) / np.linalg.norm(x)
    y = np.cross(z, x); y /= np.linalg.norm(y)
    return np.stack([x, y, np.cross(x, y)], 1)


# ---------- what they hold. Sizes for a figure one metre high ----------
def hare(ears, k=1.):
    """Held up by the ears: it hangs, the forelegs drawn in."""
    e = np.asarray(ears, float)
    q = lambda *p: e + np.array(p) * k
    out = [egg(q(.012, 0, -.115), np.array([.034, .026, .028]) * k), egg(q(.036, 0, -.120), np.array([.020, .016, .016]) * k), egg(q(-.005, 0, -.215), np.array([.042, .040, .085]) * k), egg(q(-.010, 0, -.275), np.array([.050, .050, .050]) * k), egg(q(-.055, 0, -.300), np.array([.016, .014, .016]) * k)]
    for s in (-1, 1):
        out += [rod(curve(q(-.002, .010 * s, 0), q(-.004, .017 * s, -.05), q(.0, .012 * s, -.10), n=9), np.array([.006, .009, .012, .013, .013, .012, .011, .010, .008]) * k, 10, .6, X),
                rod(curve(q(.020, .026 * s, -.175), q(.052, .024 * s, -.205), q(.062, .018 * s, -.170), n=8), .0095 * k),
                rod(curve(q(.010, .040 * s, -.27), q(.055, .042 * s, -.285), q(.045, .040 * s, -.345), q(.070, .040 * s, -.352), n=10), np.linspace(.020, .010, 10) * k)]
    return out


def kid(feet, k=1.):
    """Carried by the hind legs, the head hanging."""
    e = np.asarray(feet, float)
    q = lambda *p: e + np.array(p) * k
    out = [egg(q(.0, 0, -.165), np.array([.045, .040, .060]) * k), egg(q(.004, 0, -.245), np.array([.050, .042, .085]) * k), egg(q(.012, 0, -.315), np.array([.044, .036, .045]) * k),
           rod(curve(q(.020, 0, -.32), q(.048, 0, -.36), q(.055, 0, -.395), n=8), np.linspace(.030, .022, 8) * k),
           rod(curve(q(.050, 0, -.385), q(.058, 0, -.425), q(.066, 0, -.462), n=8), np.array([.024, .027, .026, .023, .020, .017, .014, .010]) * k)]
    for s in (-1, 1):
        out += [rod(curve(q(.0, .012 * s, .030), q(-.004, .014 * s, -.03), q(-.022, .020 * s, -.085), q(.0, .024 * s, -.150), n=12), np.array([.011, .010, .009, .009, .009, .010, .011, .013, .017, .021, .024, .025]) * k),
                rod(curve(q(.030, .024 * s, -.31), q(.075, .026 * s, -.335), q(.070, .022 * s, -.39), q(.090, .020 * s, -.43), n=12), np.linspace(.015, .008, 12) * k),
                rod(curve(q(.040, .018 * s, -.395), q(.022, .045 * s, -.410), q(.012, .060 * s, -.435), n=7), np.array([.007, .010, .012, .012, .010, .007, .004]) * k, 10, .5, X),
                rod(curve(q(.036, .010 * s, -.405), q(.010, .012 * s, -.420), q(-.008, .016 * s, -.412), n=6), np.linspace(.007, .003, 6) * k)]
    return out


def duck(at, way, k=1.):
    """Under the arm: the breast forward, the neck up, a short reed in the beak."""
    R = axes(way)
    q = lambda *p: np.asarray(at, float) + R @ (np.array(p) * k)
    out = [egg(q(0, 0, 0), np.array([.105, .052, .050]) * k, R), egg(q(.055, 0, .004), np.array([.056, .048, .048]) * k, R),
           rod(curve(q(.075, 0, .015), q(.112, 0, .052), q(.104, 0, .098), q(.122, 0, .122), n=14), np.interp(np.linspace(0, 1, 14), [0, .4, .8, 1], [.034, .022, .019, .022]) * k),
           egg(q(.126, 0, .124), np.array([.032, .023, .023]) * k, R), rod([q(.145, 0, .120), q(.165, 0, .115), q(.186, 0, .112)], np.array([.014, .012, .010]) * k, 12, .5), rod([q(.170, 0, .112), q(.250, 0, .104)], .0050 * k)]
    for i in range(5):                                      # tail and wings: long feathers side by side
        out.append(rod(curve(q(-.080, (i - 2) * .010, .012), q(-.125, (i - 2) * .013, .022), q(-.165 + .006 * abs(i - 2), (i - 2) * .012, .034), n=7), np.array([.012, .012, .011, .010, .009, .007, .004]) * k, 8, .5))
    for s in (-1, 1):
        for i in range(4):
            out.append(rod(curve(q(.050 - .012 * i, .045 * s, .026 - .013 * i), q(-.02, .054 * s, .024 - .015 * i), q(-.100 + .012 * i, .034 * s, .020 - .011 * i), n=9), np.array([.010, .013, .014, .014, .013, .012, .010, .008, .004]) * k, 8, .45, R @ [0, s, 0]))
    return out


def grapes(at, k=1.):
    rng = np.random.default_rng(5)
    out = [rod([np.asarray(at) + [0, 0, .02 * k], np.asarray(at) + [0, 0, -.03 * k]], .005 * k)]
    for i in range(60):
        t = (i + .5) / 60
        a, r = i * 2.4, .036 * (1 - t) ** .55 * k
        out.append(egg(np.asarray(at) + [np.cos(a) * r, np.sin(a) * r, (-.016 - .125 * t) * k + rng.uniform(-.003, .003)], np.full(3, .0125 * k), n=10, m=7))
    return out


def wineskin(at, way, k=1.):
    """A whole goat skin, full, its legs tied off."""
    R = axes(way)
    q = lambda *p: np.asarray(at, float) + R @ (np.array(p) * k)
    n, m = 64, 40
    a, t = np.meshgrid(np.arange(n) / n * 2 * np.pi, np.linspace(0, 1, m))
    x = -.165 + .33 * t
    r = .072 * np.sin(np.pi * t).clip(0) ** .5 * (1 + .10 * np.sin(2.2 * np.pi * t)) * (1 + .035 * np.sin(5 * a + 9 * t) * np.sin(np.pi * t) + .10 * fold(a / (2 * np.pi) * 12) * (np.abs(t - .5) * 2) ** 5)
    v = np.stack([x, np.cos(a) * r, np.sin(a) * r * .86 - .034 * np.cos(np.pi * (t - .5)) + .02], -1).reshape(-1, 3)
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]
    out = [(np.asarray(at) + (v * k) @ R.T, f, 0)]
    out += [rod(curve(q(.150, 0, .015), q(.185, 0, .024), q(.215, 0, .010), n=9), np.array([.030, .022, .015, .012, .016, .019, .020, .021, .020]) * k), rod(curve(q(-.150, 0, .012), q(-.180, 0, .0), q(-.205, 0, -.02), n=8), np.array([.028, .020, .013, .012, .015, .015, .013, .008]) * k)]
    for s in (-1, 1):
        for e in (-1, 1):
            out.append(rod(curve(q(.095 * e, .055 * s, -.01), q(.118 * e, .084 * s, -.025), q(.122 * e, .090 * s, -.062), n=9), np.array([.022, .018, .014, .010, .012, .014, .013, .011, .007]) * k))
    return out


def kantharos(at, k=1.):
    """The wine cup of Bacchus, its mouth tipped forward."""
    R = turn(Y, 1.15)
    p = [(.0, -.060), (.030, -.060), (.031, -.054), (.012, -.047), (.008, -.034), (.010, -.024), (.026, -.014), (.037, .002), (.040, .018), (.038, .030), (.044, .052), (.047, .060), (.042, .060), (.036, .034), (.034, .012), (.0, .0)]
    out = [lathe(np.array(p) * k, at, R)]
    for s in (-1, 1):
        out.append(rod(np.asarray(at) + curve((0, .040 * s, .012), (0, .066 * s, .020), (0, .073 * s, .062), (0, .056 * s, .080), (0, .046 * s, .056), n=16) * k @ R.T, .0055 * k, 8))
    return out


def amphora(at, way, k=1.):
    R = axes(way) @ turn(Y, np.pi / 2)         # its mouth looks along `way`
    p = [(.0, -.165), (.010, -.160), (.013, -.140), (.030, -.115), (.058, -.065), (.070, -.015), (.067, .025), (.048, .060), (.026, .080), (.022, .105), (.024, .125), (.034, .134), (.036, .146), (.027, .148), (.018, .130), (.0, .120)]
    out = [lathe(np.array(p) * k, at, R)]
    for s in (-1, 1):
        out.append(rod(np.asarray(at) + curve((0, .058 * s, .040), (0, .074 * s, .085), (0, .056 * s, .126), (0, .024 * s, .122), n=14) * k @ R.T, .0085 * k, 9, .7))
    return out


def shell_horn(at, way, k=1.):
    """The sea trumpet: a conch, its tip in the hand."""
    R = axes(way)
    t = np.linspace(0, 1, 70)
    a = t * 2 * np.pi * 4.2
    r = .032 * t ** 1.5
    p = np.stack([.155 * t ** .9 - .02, np.cos(a) * r, np.sin(a) * r], 1) * k
    return [rod(np.asarray(at) + p @ R.T, (.006 + .034 * t ** 1.5) * k, 14, 1., R @ X), lathe(np.array([(.0, .100), (.018, .110), (.040, .140), (.058, .172), (.066, .186), (.062, .192), (.052, .188), (.030, .166), (.0, .160)]) * k, at, R @ turn(Y, np.pi / 2), 28, lambda a: .10 * np.cos(a - .6))]


def syrinx(at, across, k=1.):
    c = np.asarray(across, float) / np.linalg.norm(across)
    at = np.asarray(at, float)
    out = [rod([at + c * (i - 3) * .0165 * k + Z * .055 * k, at + c * (i - 3) * .0165 * k - Z * (.105 - .012 * i) * k], .0092 * k) for i in range(7)]
    f = np.cross(c, Z)
    for z in (.022, -.004):
        for s in (-1, 1):
            out.append(rod([at - c * .060 * k + f * s * .010 * k + Z * z * k, at + c * .060 * k + f * s * .010 * k + Z * z * k], .0065 * k, 8))
    return out


def dove(at, k=1.):
    """Hung by the feet, the wings half open."""
    q = lambda *p: np.asarray(at, float) + np.array(p) * k
    out = [rod([q(0, 0, 0), q(0, 0, -.04)], .005 * k), egg(q(0, 0, -.075), np.array([.028, .026, .048]) * k), egg(q(.010, 0, -.130), np.array([.017, .016, .019]) * k), rod([q(.018, 0, -.142), q(.026, 0, -.158)], np.array([.006, .003]) * k)]
    for s in (-1, 1):
        for i in range(3):
            out.append(rod(curve(q(.004, .022 * s, -.098), q(.0, (.040 + .006 * i) * s, -.078 + .010 * i), q(-.004, (.046 - .008 * i) * s, -.022 + .010 * i), n=7), np.array([.009, .010, .010, .009, .008, .007, .004]) * k, 8, .45, X))
    return out


# ---------- the figures ----------
def body(kind):
    if kind == 'child':
        return boy.make_body()
    b = Body({f'macrodetails/caucasian-male-young': .85, 'macrodetails/caucasian-male-child': .2, f'macrodetails/universal-{AVG}': 1., f'macrodetails/proportions/{AVG}-idealproportions': .7,
              'head/head-scale-horiz-incr': .25, 'head/head-scale-vert-incr': .2, 'head/head-scale-depth-incr': .25, 'head/head-oval': .5, 'cheek/l-cheek-volume-incr': .3, 'cheek/r-cheek-volume-incr': .3, 'chin/chin-width-incr': .1})
    b.v *= 1. / b.v[np.unique(b.faces), 2].max()
    b.head = np.array([b.v[b.meta['joints'][k['head']]].mean(0) for k in b.meta['bones']])
    return b


# arms: direction of the upper arm, of the forearm; legs: of the thigh, of the shin (x forward, y to the figure's left, z up); toes: how far the heel lifts
WHO = {
    'bacchus': dict(kind='youth', high=.60, legs={'L': [(.22, .05, -1), (-.06, .02, -1)], 'R': [(-.04, -.05, -1), (-.06, 0, -1)]}, arms={'L': [(.15, 1, .25), (.25, .25, 1)], 'R': [(.05, -.35, -1), (.42, -.12, -1)]},
                    head=(.22, .10), grip={'L': .75, 'R': .7}, crown='vine', skin=True, hair=.026),
    'satyr-skin': dict(kind='youth', high=.58, legs={'L': [(.38, .03, -1), (.02, 0, -1)], 'R': [(-.16, -.03, -1), (-.42, 0, -1)]}, heel={'L': .35, 'R': .75}, arms={'R': [(.75, -.55, .10), (-.35, .10, 1)], 'L': [(-.12, .30, -1), (.22, .10, -1)]},
                       head=(.85, -.10), grip={'L': .7, 'R': .6}, crown='pine', skin=True, ears=True, hair=.024),
    'boy-hare': dict(kind='child', high=.28, legs={'L': [(1, .42, .20), (-.38, .02, -1)], 'R': [(1, -.42, .14), (-.40, -.02, -1)]}, arms={'L': [(.30, .70, -.80), (.85, .12, -.38)], 'R': [(.66, -.55, .02), (.62, .12, .62)]},
                     head=(-.16, .02), grip={'L': .25, 'R': .9}, crown='ivy', crouch=True, hair=.034),
    'youth-kid': dict(kind='youth', high=.68, legs={'L': [(.10, .05, -1), (-.10, .02, -1)], 'R': [(0, -.05, -1), (-.03, 0, -1)]}, arms={'L': [(.12, .42, -1), (.75, -.20, .80)], 'R': [(.02, -.40, -1), (.22, -.10, -1)]},
                      head=(-.30, .28), tilt=-.22, grip={'L': .85, 'R': .9}, cap=True, hair=.024),
    'boy-duck': dict(kind='child', high=.57, legs={'L': [(.06, .02, -1), (-.03, .01, -1)], 'R': [(0, -.02, -1), (-.02, 0, -1)]}, arms={'L': [(-.12, .52, -1), (.92, -.10, .10)], 'R': [(.10, -.35, -1), (.80, -.12, .10)]},
                     head=(0, 0), grip={'L': .5, 'R': .8}, hair=.034, bronze=True),
    'satyr-jar': dict(kind='youth', high=.66, legs={'L': [(.12, .04, -1), (-.16, .02, -1)], 'R': [(0, -.05, -1), (-.03, 0, -1)]}, arms={'L': [(.42, .80, .20), (.10, -.45, 1)], 'R': [(.0, -.35, -1), (.30, -.08, -1)]},
                      head=(.32, .30), grip={'L': .5, 'R': .8}, crown='pine', skin=False, ears=True, hair=.024),
}


def pose(b0, w, t):
    b = T.copy(b0)
    n = lambda a: np.asarray(a, float) / np.linalg.norm(a)
    for s, q in (('L', 1), ('R', -1)):
        for i, (j, e) in enumerate((('upperleg01.', 'lowerleg01.'), ('lowerleg01.', 'foot.'))):
            a = b.at(j + s); d0 = n(b.at(e + s) - a)
            b.aim(j + s, e + s, a + n(d0 * (1 - t) + n(w['legs'][s][i]) * t))
        flat = b.R[b.names.index('foot.' + s)]
        up = b.world()[0][b.names.index('foot.' + s)]                    # the sole stays level, whatever the shin does
        b.rotate('foot.' + s, turn([0, 0, 1], .18 * q) @ turn(Y, w.get('heel', {}).get(s, 0) * t) @ np.linalg.inv(up))
        for i, (j, e) in enumerate((('upperarm01.', 'lowerarm01.'), ('lowerarm01.', 'wrist.'))):
            a = b.at(j + s); d0 = n(b.at(e + s) - a)
            b.aim(j + s, e + s, a + n(d0 * (1 - t) + n(w['arms'][s][i]) * t))
        T.curl(b, s, w['grip'][s] * t, w['grip'][s])
    yaw, nod = w['head']
    b.rotate('neck02', turn(Z, yaw * .5 * t))
    b.rotate('neck03', turn(Z, yaw * .5 * t) @ turn(Y, nod * t) @ turn(X, -w.get('tilt', 0) * t))
    return b


def wreath(P, head, R, top, kind, seed=1):
    """Leaves laid round the head over the hair."""
    rng = np.random.default_rng(seed)
    out, loc = [], (P - head) @ R
    zc = top * .70
    ring = loc[abs(loc[:, 2] - zc) < .02]
    a = np.arctan2(ring[:, 1], ring[:, 0] - ring[:, 0].mean()); r = np.hypot(ring[:, 0] - ring[:, 0].mean(), ring[:, 1])
    cx = ring[:, 0].mean()
    A = np.linspace(-np.pi, np.pi, 41)[:-1]
    rad = np.array([r[np.abs(np.angle(np.exp(1j * (a - q)))) < .25].max() for q in A]) + .018
    line = np.stack([cx + np.cos(A) * rad, np.sin(A) * rad, zc + .018 * np.cos(A)], 1)
    put = lambda p: p @ R.T + head
    out.append((*tube(put(line), .010, 8, close=True), 0))
    m = {'vine': 13, 'ivy': 15, 'pine': 46}[kind]
    for i in range(m):
        q = -np.pi + (i + .5) / m * 2 * np.pi
        c = np.array([np.interp(q, A, line[:, k]) for k in range(3)])
        o = np.array([np.cos(q), np.sin(q), .25]); o /= np.linalg.norm(o)
        side = np.array([-np.sin(q), np.cos(q), 0])
        if kind == 'pine':                                          # bundles of needles
            for k in range(3):
                d = side * rng.choice([-1, 1]) * rng.uniform(.4, 1) + o * rng.uniform(.2, .6) + Z * rng.uniform(-.7, .9)
                out.append(rod(put(np.array([c, c + d * .022, c + d * .040])), [.0052, .0050, .0028], 7))
        else:
            d = side * (1 if i % 2 else -1) * .35 + Z * (.75 if i % 2 else -.35)
            d /= np.linalg.norm(d); e = np.cross(o, d)
            for s, l in ((0, 1.), (-.75, .72), (.75, .72)):                      # three lobes
                g = d * np.cos(s) + e * np.sin(s)
                L = (.036 if kind == 'vine' else .030) * l
                out.append(rod(put(np.array([c + o * .006, c + g * L * .5 + o * .011, c + g * L + o * .004])), [.010 * l, .012 * l, .003], 9, .45, R @ o))
    return out


def lap(legs, c, ground, high, d=.003):
    """The tunic of one who squats: cloth over thighs and knees that falls to the ground, cut as one mass."""
    from scipy import ndimage
    lo, hi = legs[:, :2].min(0) - .16, legs[:, :2].max(0) + .16
    n = np.ceil((hi - lo) / d).astype(int) + 1
    H = np.zeros(n)
    i = np.round((legs[:, :2] - lo) / d).astype(int)
    np.maximum.at(H, (i[:, 0], i[:, 1]), np.minimum(legs[:, 2], high + .06) - ground)
    ball = np.hypot(*np.mgrid[-14:15, -14:15]) < 14.5
    H = ndimage.grey_closing(ndimage.maximum_filter(H, footprint=ball[8:21, 8:21]), footprint=np.hypot(*np.mgrid[-24:25, -24:25]) < 24.5)
    H = ndimage.gaussian_filter(H, 4)
    x, y = np.meshgrid(lo[0] + np.arange(n[0]) * d, lo[1] + np.arange(n[1]) * d, indexing='ij')
    a, r = np.arctan2(y - c[1], x - c[0]), np.hypot(x - c[0], y - c[1])
    f = fold(a / (2 * np.pi) * 26 + .25 * np.sin(r * 40 + 2 * a), 1.4)
    out = np.clip(r / .16, 0, 1)
    edge = ndimage.distance_transform_edt(H > .03) * d
    H = np.where(H > .012, H + .010 * f * out, 0)
    fall = np.clip((edge - .016 * f * out) / .055, 0, 1)
    H = H * (1 - (1 - fall) ** 2.6)                          # the folds also cut into the outline
    m, k = n
    q = np.arange(m * k).reshape(m, k)
    g = np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:], q[:-1, 1:]], -1).reshape(-1, 4)
    g = g[(H.ravel()[g] > 0).any(1)]
    e = np.stack([g, np.roll(g, -1, 1)], -1).reshape(-1, 2)
    lone = e[~np.isin(e[:, 0] * m * k + e[:, 1], e[:, 1] * m * k + e[:, 0])]
    v = np.concatenate([np.stack([x, y, ground - .004 + H], -1).reshape(-1, 3), np.stack([x, y, np.full_like(x, ground - .010)], -1).reshape(-1, 3)])
    return v, np.concatenate([g, g[:, ::-1] + m * k, np.stack([lone[:, 1], lone[:, 0], lone[:, 0] + m * k, lone[:, 1] + m * k], 1)]), 0


def figure(name, work):
    w = WHO[name]
    B = body(w['kind'])
    child = w['kind'] == 'child'
    steps = [pose(B, w, i / 8) for i in range(9)]
    pts, F = [s.posed() for s in steps], B.faces
    end, P = steps[-1], pts[-1]
    use = F[(F < 13380).all(1)]
    skin_pts = np.arange(len(P)) < 13380
    parts = [(P, use, 0)]
    ev, ef, *_, ref, _ = B.worn('eyes_high-poly')
    k = 1. / (B.raw[np.unique(F), 1].max() - B.low) / .1
    eyes = end.follow(ev * k, ref)
    left = B.worn('eyes_high-poly')[0][:, 1] > 0
    for m in (left, ~left):
        c = (eyes[m].min(0) + eyes[m].max(0)) / 2
        parts.append(egg(c, np.full(3, np.linalg.norm(eyes[m] - c, axis=1).max() * .97)))
    hip, neck, sho = end.at('upperleg01.L')[2] * .5 + end.at('upperleg01.R')[2] * .5, end.at('neck01'), abs(B.at('upperarm01.L')[1])
    belt = hip + (.003 if child else .22 * (neck[2] - hip))
    arm = skin_pts & (abs(B.v[:, 1]) > sho * (1.14 if child else 1.02)) & (B.v[:, 2] > B.at('upperleg01.L')[2] * .72) & (B.v[:, 2] < neck[2] + .02)
    trunk, torso = P[skin_pts & ~arm], P[skin_pts & ~arm & (B.v[:, 2] > B.at('upperleg01.L')[2] - .01)]
    ring = torso[abs(torso[:, 2] - belt) < .02]
    ring = ring[np.hypot(*(ring[:, :2] - end.at('spine05')[:2]).T) < .15]
    waist = (np.ptp(ring[:, 0]) / 2 + .008, np.ptp(ring[:, 1]) / 2 + .008)
    c = np.array([(ring[:, 0].min() + ring[:, 0].max()) / 2, (ring[:, 1].min() + ring[:, 1].max()) / 2])
    n = 480
    A = np.arange(n) / n * 2 * np.pi
    sd = len(name) * 1.7
    warp = A / (2 * np.pi) + .030 * np.sin(2 * A + sd) + .013 * np.sin(5 * A + 2.2 * sd) + .008 * np.sin(9 * A)
    # the upper part of the tunic falls by itself; it takes the pose of the arms
    s, t = sho / .101, (neck[2] - belt) / .32
    f_ = os.path.join(work, f'{name}-top.npy')
    v, f, sew, pin, _, m = T.poncho(neck[2] + .035, .195 * s, .090 * t, .165 * s, .36 * t, .335 * t, belt + .01, waist, d=.011, neck=(.062 * s ** .5, .066 * s ** .5, .008), drop=.05)
    v[:, 0] = v[:, 0] * .78 + c[0] - .005
    if not os.path.exists(f_):
        np.save(f_, T.fall(pts, F, v, f, sew, pins=pin, frames=130, move=60, pull=7, bend=.006, mass=.9, stiff=9, friction=6, log=name)[:m])
    top, f = np.load(f_), np.asarray(f)
    f = f[(top[f][..., 2] > belt + .055 * t).all(1)]
    raw = top
    top, f, _ = T.thick(raw, f, np.zeros((len(raw), 2)), 0)                       # finer, so that it can carry folds
    U = T.normals(top, f)
    U *= np.sign((U * (top - [*c, belt + .16 * t])).sum(1))[:, None]
    dy = abs(top[:, 1] - neck[1])
    lay = fold((top[:, 2] + 1.05 * dy) / (.050 * t) + .22 * np.sin(top[:, 1] * 26 + sd), 1.5)                  # folds hanging from both shoulders, deepest over the breast
    top = top + U * (.011 * lay * np.exp(-(dy / (sho * .98)) ** 6))[:, None]
    parts.append((top, np.c_[f, f[:, 2]], .007))
    # the skirt: carved folds, narrow under the belt and open at the hem
    knee = min(end.at('lowerleg01.L')[2], end.at('lowerleg01.R')[2])
    low = P[skin_pts][:, 2].min()
    hem = low + .030 if w.get('crouch') else knee + (.007 if child else .055)
    if w.get('crouch'):
        parts.append(lap(P[skin_pts & ~arm & (B.v[:, 2] < belt + .03) & (B.v[:, 2] > B.at('foot.L')[2] + .06)], c, low, belt + .02))
    else:
        z = np.linspace(belt + .03, hem, 80)
        t_ = np.linspace(0, 1, 80)[:, None]
        legs = trunk[trunk[:, 2] < belt + .06]
        R = wrap(legs, c, z, n, soft=(2.5, 7), hang=1.002) + .008
        a = .55 * fold(warp * 13 + .10 * np.sin(6 * t_ + A * 2)) + .45 * fold(warp * 22 + .3 + .15 * np.sin(4 * t_ + A * 3))
        b = fold(warp * 13 + .10 * np.sin(6 * t_ + A * 2), 1.3)
        g = np.clip((t_ - .12) / .5, 0, 1)
        R = R + (.004 + .010 * t_) * (a * (1 - g) + b * g) * 1.4 + .008 * t_ ** 2
        Zs = z[:, None] - .007 * t_ ** 3 * b + .005 * t_ ** 4 * np.sin(3 * A + sd)
        parts.append((*sheet(R, Zs, c, .010), 0))
    z = np.concatenate([np.linspace(belt + .145 * t, belt + .03, 26), np.linspace(belt + .025, belt - .003, 8)])
    out = np.interp(-z, [-(belt + .145 * t), -(belt + .105 * t), -(belt + .055), -(belt + .02), -(belt + .005), -(belt - .003)], [.004, .009, .017, .024, .021, .008])[:, None]
    q = np.linspace(0, 1, len(z))[:, None]
    near = torso[torso[:, 2] > belt - .01]
    R = np.maximum(wrap(near, c, z, n, hang=.985), wrap(near, c, np.full(2, belt + .03), n)[0]) + out * (.55 + .75 * fold(warp * 17 + .12 * np.sin(5 * q + 2 * A), 1.4) * np.clip(q * 1.5, .15, 1))
    parts.append((*sheet(R, z[:, None] - .010 * np.clip((q - .5) * 2, 0, 1) * (np.sin(3 * A + 1) * .5 + fold(warp * 17) * .5), c, .012), 0))
    # the fawn skin: from both shoulders down the back, its legs tied on the breast
    if w.get('skin'):
        under = np.concatenate([trunk, parts[-1][0], parts[-2][0], top[abs(top[:, 1] - neck[1]) < sho * 1.05]])
        m = 120
        u = np.linspace(-1, 1, m)
        zt, zb = neck[2] - .012, hem + .03
        zz = np.linspace(zt, zb - .12, 100)
        E = wrap(under, c, zz, n, soft=(3, 6), hang=.96)
        rows, h = [], 110
        for i in range(h):
            tt = i / (h - 1)
            half = 1.12 + .10 * np.sin(tt * 7 + sd) - .22 * tt + .05 * np.sin(tt * 23)
            ang = np.pi + u * half
            sag = np.abs(u) ** 1.5
            zr = zt - .055 * (1 - sag) * (1 - tt) ** 2 + (zb - zt) * tt - .050 * tt ** 5 * np.cos(u * 3 * np.pi) - .016 * tt ** 3 * np.sin(u * 11 + sd)
            rr = np.array([np.interp(-zq, -zz, E[:, int(aa / (2 * np.pi) * n) % n]) for zq, aa in zip(zr, ang)])
            swag = fold((zr - zt) / .060 + 1.1 * u ** 2, 1.5)                    # it sags between the shoulders, then hangs in long folds
            down = fold(u * 3.6 + .5 * np.sin(3 * tt + sd) + .12 * np.sin(9 * u), 1.3)
            rr = rr + .006 + .016 * swag * np.clip(1 - tt * 2.2, 0, 1) + .024 * down * np.clip(tt * 1.6, .1, 1)
            rows.append(np.stack([c[0] + np.cos(ang) * rr, c[1] + np.sin(ang) * rr, zr], 1))
        V = np.concatenate(rows)
        parts.append((V, [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(h - 1) for j in range(m - 1)], .009))
        parts.append(rod(rows[0][::4] + [0, 0, .002], .0085, 9))                 # its rolled upper edge
        chest = under[(abs(under[:, 1] - neck[1]) < .02) & (abs(under[:, 2] - (neck[2] - .10)) < .02)]
        knot = np.array([chest[:, 0].max() + .010, neck[1], neck[2] - .10])
        for s_ in ('L', 'R'):
            sh = end.at('upperarm01.' + s_) * .62 + neck * .38
            sh = np.array([sh[0], sh[1], under[(np.hypot(under[:, 0] - sh[0], under[:, 1] - sh[1]) < .018) & (under[:, 2] < neck[2] - .004)][:, 2].max() + .004])
            q_ = np.sign(sh[1] - neck[1])
            mid = (sh + knot) / 2; mid[0] = under[np.hypot(under[:, 1] - mid[1], under[:, 2] - mid[2]) < .015][:, 0].max() + .008
            parts += [rod(curve(sh + [-.06, 0, -.02], sh, mid, knot, n=16), np.linspace(.030, .013, 16), 12, .38, X), rod(curve(knot, knot + [.010, -q_ * .018, -.035], knot + [.0, -q_ * .024, -.080], n=8), np.array([.011, .009, .008, .0075, .007, .007, .009, .006]), 9)]
        parts.append(egg(knot, np.array([.014, .017, .015])))
    # hair
    tri = np.concatenate([F[:, :3], F[:, [0, 2, 3]]])
    N = T.normals(P, tri)
    head, Rh = end.at('head'), end.world()[0][end.names.index('head')]
    loc = (P - head) @ Rh
    used = np.unique(use)
    used = used[B.v[used, 2] > B.at('head')[2] - .02]                          # decided in the first pose, where no arm is near
    tp = loc[used, 2].max()
    crown = P[used[loc[used, 2].argmax()]] + Rh @ [-.025, 0, -.004]
    sc = used[loc[used, 2] > tp * .16]
    x, y, zz = loc[sc].T
    face = loc[used, 0].max()
    line = np.where(x > .15 * face, tp * .74 - .9 * np.maximum(0, abs(y) - .045 * tp / .15), np.where(x > -.24 * face, tp * .55, tp * (.24 if child else .18)))
    wide = abs(loc[used, 1]).max()
    ear = (abs(y) > .80 * wide) & (zz < tp * .62) & (x > -.30 * face) & (x < .25 * face)
    sc = sc[(zz > line) & ~ear]
    has = np.isin(tri, sc).all(1)                                       # more places than the body has points
    rng = np.random.default_rng(3)
    w3 = rng.dirichlet([1, 1, 1], (has.sum(), 24))
    on, onn = (np.einsum('tkc,tcx->tkx', w3, q[tri[has]]).reshape(-1, 3) for q in (P, N))
    onn /= np.linalg.norm(onn, axis=1)[:, None]
    print(name, 'head', tp.round(3), 'face', face.round(3), 'wide', wide.round(3), 'scalp', len(sc), 'belt', belt.round(3), 'hem', hem.round(3), flush=True)
    parts += [(p, q, 0) for p, q in locks(on, onn, crown, None, w['hair'], seed=len(name), count=520)]
    if w.get('crown'):
        parts += wreath(P[used], head, Rh, tp, w['crown'])
    if w.get('ears'):
        for s_ in (-1, 1):                                              # the pointed ears of a satyr
            at = np.array([-.02 * tp / .12, s_ * (wide - .002), tp * .48])
            parts.append(rod(curve(*(p @ Rh.T + head for p in (at + [0, 0, -.018], at + [-.004, .008 * s_, .010], at + [-.014, .018 * s_, .046])), n=8), np.array([.008, .012, .014, .014, .012, .009, .006, .002]), 9, .5, Rh @ Y))
    if w.get('cap'):                                                     # the Phrygian cap, its peak falling forward
        rx, ry, mx = np.ptp(loc[used, 0]) / 2 + .010, wide + .010, (loc[used, 0].max() + loc[used, 0].min()) / 2
        put = lambda p: np.asarray(p) @ Rh.T + head
        crown_ = egg(put([mx - .004, 0, tp * .60]), np.array([rx, ry, tp * .66]), Rh, 60, 40)
        q = (crown_[0] - head) @ Rh
        q[:, 2] = np.maximum(q[:, 2], tp * (.60 - .12 * np.clip((mx - q[:, 0]) / rx, -1, 1)))                # cut off along the brim
        a_ = np.arctan2(q[:, 1], q[:, 0] - mx)
        q[:, :2] = [mx, 0] + (q[:, :2] - [mx, 0]) * (1 + .035 * fold(a_ / (2 * np.pi) * 9 + 6 * q[:, 2]) * (q[:, 2] > tp * .66))[:, None]
        parts.append((put(q), crown_[1], 0))
        parts.append(rod(put(curve([mx - .012, 0, tp * 1.02], [mx - .006, 0, tp * 1.36], [mx + .030, 0, tp * 1.60], [mx + .066, 0, tp * 1.56], [mx + .080, 0, tp * 1.40], n=18)), np.interp(np.linspace(0, 1, 18), [0, .3, .7, .92, 1], [.050, .038, .029, .024, .014]), 18, 1., Rh @ Y))
        q_ = np.linspace(0, 2 * np.pi, 49)[:-1]
        parts.append((*tube(put(np.stack([mx - .004 + np.cos(q_) * (rx + .001), np.sin(q_) * (ry + .001), tp * (.62 + .12 * np.cos(q_))], 1)), .0075, 9, close=True), 0))
        for s_ in (-1, 1):                                               # its two lappets
            parts.append(rod(curve(*(p @ Rh.T + head for p in ([-.03, s_ * (wide + .010), tp * .60], [-.02, s_ * (wide + .014), tp * .25], [.0, s_ * wide * .85, -.01])), n=9), np.array([.020, .021, .021, .020, .019, .018, .016, .013, .008]), 10, .4, Rh @ Y))
    hold = {s_: (end.at('finger2-1.' + s_) + end.at('finger4-1.' + s_) + end.at('finger3-2.' + s_)) / 3 for s_ in 'LR'}
    ground = low
    feet = (end.at('foot.L') + end.at('foot.R')) / 2
    parts += HELD[name](end, hold, P, ground)
    if not w.get('bronze') and not w.get('crouch'):                       # the tree stump that marble needs behind one leg
        a = end.at('foot.R'); k_ = end.at('lowerleg01.R')
        st = curve([a[0] - .050, a[1] - .034, ground - .01], [a[0] - .052, a[1] - .036, ground + .10], [k_[0] - .058, k_[1] - .026, knee - .03], [k_[0] - .046, k_[1] - .012, knee + .045], n=40)
        r_ = np.interp(np.linspace(0, 1, 40), [0, .12, .8, 1], [.050, .037, .029, .024])
        bark = tube(st, r_, 40)
        q_ = np.arange(len(bark[0]) - 2)
        g_ = np.sin(2 * np.pi * (q_ % 40) / 40 * 9 + .22 * (q_ // 40)) * .0022 + .0012 * np.sin((q_ // 40) * 1.3 + (q_ % 40) * .5)
        mid_ = np.repeat(st, 40, 0)
        bark[0][:-2] += (bark[0][:-2] - mid_) / np.linalg.norm(bark[0][:-2] - mid_, axis=1)[:, None] * g_[:, None]
        parts += [(*bark, 0), rod(curve(st[20], st[20] + [-.012, -.034, .022], n=5), [.017, .016, .015, .014, .013])]
    v, f = merge(parts, float(os.environ.get('VOXEL', .0022)))
    ends = P[skin_pts & (P[:, 2] < ground + .05)]
    mid = np.array([(ends[:, 0].min() + ends[:, 0].max()) / 2, (ends[:, 1].min() + ends[:, 1].max()) / 2])
    hx, hy = np.ptp(ends[:, 0]) / 2 + .035, np.ptp(ends[:, 1]) / 2 + .035
    if name == 'boy-hare':
        hx, hy, mid = .215, .200, np.array([c[0] + .09, 0])
    # The size in the text: from the feet, or the ground, to the top of the head
    whole = P[skin_pts][:, 2].max() - ground
    if w.get('bronze'):
        r = max(hx, hy) + .015
        base = lathe([(0, -.050), (r + .008, -.050), (r + .010, -.044), (r, -.034), (r - .010, -.020), (r - .004, -.008), (r - .004, 0), (r - .012, .004), (0, .004)], [*mid, ground], n=64)
    else:
        from corner import oblong
        pv, pf, pt = oblong([(-.004, -.075), (0, -.070), (.002, -.02), (0, .002), (-.006, .007)], hx, hy, .010)
        base = (pv + [*mid, ground], [list(q) for q in pf] + [list(q) for q in pt], 0)
    bv, bf = merge([base], .003, 1)
    nv = len(v)
    v, f = np.concatenate([v, bv]), np.concatenate([f, bf + nv])
    move = np.array([*mid, v[:, 2].min()])
    v = (v - move) * w['high'] / whole
    more = {'spout': (SPOUT[name] - move) * w['high'] / whole} if name in SPOUT else {}          # where the water leaves the animal's mouth
    np.savez(os.path.join(work, name + '.npz'), v=v.astype(np.float32), f=f, **more)
    print(more)
    print(name, len(v), 'points, high with plinth', np.ptp(v[:, 2]).round(3), 'wide', np.ptp(v[:, 0]).round(3), np.ptp(v[:, 1]).round(3), flush=True)


SPOUT = {}


def bacchus(b, H, P, g):
    return kantharos(H['R'] + [.018, 0, -.012], 1.15)               # the metal staff in the left hand was missing when found


def satyr_skin(b, H, P, g):
    s = b.at('upperarm01.R')
    top = P[np.hypot(P[:, 0] - s[0], P[:, 1] - s[1]) < .05][:, 2].max()
    return wineskin([s[0] - .055, s[1] - .020, top + .040], (.80, -.42, .30), .95) + syrinx(H['L'] + [.0, 0, -.015], (1, .1, 0), 1.0)


def boy_hare(b, H, P, g):
    box = np.array([H['L'][0] - .02, H['L'][1] + .012])
    r, h = .082, max(.05, H['L'][2] - .022 - g)
    p = [(0, 0), (r + .004, 0), (r + .004, .012), (r, .016), (r, h - .040), (r + .006, h - .036), (r + .006, h - .008), (r, h), (0, h)]
    SPOUT['boy-hare'] = H['R'] + [.004, 0, .010] + np.array([.056, 0, -.120]) * .92
    return [lathe(p, [*box, g], n=48)] + hare(H['R'] + [.004, 0, .010], .92)


def youth_kid(b, H, P, g):
    s = b.at('upperarm01.L')
    a = H['L']
    d = np.array([s[0] - .02, s[1] + .02, s[2] + .06]) - a
    p = curve(a - d * .30, a, a + d * .75, a + d * 1.45, a + d * 1.75 + [.0, .02, .015], a + d * 1.80 + [.030, .035, -.030], n=30)
    e = a + d * 1.45
    return [rod(p, np.interp(np.linspace(0, 1, 30), [0, .3, .8, 1], [.009, .010, .014, .012]))] + dove(e + [-.012, .022, 0], 1.05) + dove(e + [.012, -.018, 0], .98) + kid(H['R'] + [0, 0, -.006], .92)


def boy_duck(b, H, P, g):
    e, h = b.at('lowerarm01.L'), H['L']
    at = np.array([(e[0] + h[0]) / 2 + .005, e[1] - .050, (e[2] + h[2]) / 2 + .055])
    SPOUT['boy-duck'] = at + axes((1, .10, .10)) @ [.250, 0, .104]
    return duck(at, (1, .10, .10), 1.0) + grapes(H['R'] + [.010, 0, -.020], 1.0)


def satyr_jar(b, H, P, g):
    s = b.at('upperarm01.L')
    top = P[np.hypot(P[:, 0] - s[0], P[:, 1] - s[1]) < .05][:, 2].max()
    return amphora([s[0] + .03, s[1] + .005, top + .078], (1, .06, -.42), 1.05) + shell_horn(H['R'] + [-.01, 0, -.0], (.30, -.05, -1), .95)


HELD = {'bacchus': bacchus, 'satyr-skin': satyr_skin, 'boy-hare': boy_hare, 'youth-kid': youth_kid, 'boy-duck': boy_duck, 'satyr-jar': satyr_jar}

if __name__ == '__main__':
    for n in sys.argv[2:] or list(WHO):
        figure(n, sys.argv[1])
