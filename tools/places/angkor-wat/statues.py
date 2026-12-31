"""The statues and the elephants of the Angkor Wat place.

    /path/to/python3.13 tools/places/angkor-wat/statues.py [name ...]      # bpy's numpy, scipy, scikit-image, fast-simplification, embreex

Writes public/places/angkor-wat/sculptures.glb. Bodies: MakeHuman (CC0), posed and dressed with the workshop of the carved walls
(frieze.py, herd.py). None of them is a copy of a real statue: the poses, crowns and hand signs are those of Khmer statues in general.
vishnu: the god of the middle chamber, whose real image is lost. reach: Vishnu with eight arms, after the description of Ta Reach.
seat, stand: two Buddha images as pilgrims gave them. x is the way a figure looks, y its left, z up.
"""
import os
import sys

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import fast_simplification  # noqa: E402
from body import turn  # noqa: E402
from frieze import V, BIG, SKIN, ball, crown, dressed, extra_arms, eyes, flap, jewels, lathe, leaf, line, merge, on_head, posed, sheet, skin, skirt, hand  # noqa: E402
from herd import elephant, howdah  # noqa: E402
from sculpt import compact, occlusion, write  # noqa: E402

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'angkor-wat', 'sculptures.glb')
FEET = dict(feet=((.02, .10, -.79), (.02, -.10, -.79)), knees=((1, .10, 0), (1, -.10, 0)), twist=0., look=0., toes=(0, 0))


def base(r0, r1, h, square=True):
    k = np.sqrt(2)
    L = [(.001, -h), (r1, -h), (r1, -h * .72), (r0 * .92, -h * .62), (r0 * .92, -h * .38), (r1 * .96, -h * .24), (r1 * .96, -h * .04), (r1 * .9, 0), (.001, 0)]
    v, t = lathe([(r * k, z) for r, z in L], n=4)
    return v @ turn([0, 0, 1], np.pi / 4).T, t


def disc(c, r, d=(1, 0, 0)):
    return lathe([(.001, -.012), (r * .9, -.014), (r, -.006), (r, .006), (r * .9, .014), (.001, .012)], c, d, 26)


def conch(c):
    return lathe([(.004, -.07), (.022, -.045), (.042, -.005), (.036, .025), (.020, .045), (.012, .070), (.003, .085)], c, (0, 0, 1), 18, lambda a: .10 * np.sin(a * 2))


def slab(S, d):
    """A cloth with two sides: the grid S, d metres thick towards x."""
    ring = lambda a: np.concatenate([a[:, :1], a, a[:, -1:]], 1)
    front, back = ring(S + [d / 2, 0, 0]), ring(S - [d / 2, 0, 0])
    loop = np.concatenate([front, back[:, ::-1], front[:, :1]], 1)
    return sheet(loop)


def outwards(v, t):
    """Turn every separate piece so that its faces look out."""
    n, part = connected_components(coo_matrix((np.ones(len(t) * 3), (t.ravel(), np.roll(t, 1, 1).ravel())), (len(v), len(v))), False)
    p = part[t[:, 0]]
    mid = np.stack([np.bincount(part, v[:, k], n) for k in range(3)], 1) / np.bincount(part, minlength=n)[:, None]
    a, b, c = (v[t[:, k]] - mid[p] for k in range(3))
    vol = np.bincount(p, np.einsum('ij,ij->i', a, np.cross(b, c)), n)
    return v, np.where((vol[p] < 0)[:, None], t[:, ::-1], t)


def lift(parts, z0=None):
    v, t = merge(parts)
    return v - [0, 0, v[:, 2].min() if z0 is None else z0], t


def vishnu(eight=False):
    arms = ((.30, .30, .02), (.30, -.30, .02))
    b = posed('strong', arms=arms, elbows=((-1, .5, -.4), (-1, -.5, -.4)), grip=(.9, .9), **FEET)
    G = [((.12, .52, .62), (.12, -.52, .62))] + ([((.16, .66, .34), (.16, -.66, .34)), ((.20, .56, .10), (.20, -.56, .10))] if eight else [])
    more, H = extra_arms('strong', G, [((-.4, 1, -.6), (-.4, -1, -.6))] * len(G), twist=0., look=0.)
    p = [skin(b), eyes(b), dressed(b, long=.40), flap(b, long=.42)] + crown(b, .24, 'cone') + jewels(b) + more
    h = [hand(b, 'L'), hand(b, 'R')]
    p += [disc(H[1] + [.0, 0, .11], .10), conch(H[0] + [0, 0, .06]), ball(h[1], (.050, .050, .050), 10), line([h[0] + [0, 0, .06], V([h[0][0] + .02, h[0][1], .06])], [.026, .040], 10)]
    if eight:
        p += [line([H[2] + [0, 0, -.10], H[2] + [.02, 0, .34]], [.016, .010], 8), line([H[3] + [0, 0, -.10], H[3] + [.02, 0, .34]], [.016, .010], 8), ball(H[4], (.034, .034, .05), 9), ball(H[5], (.034, .034, .05), 9)]
    v, t = lift(p)
    return merge([(v, t), base(.34, .42, .30)])


def curls(b):
    """The head of the Buddha: small curls, the raised crown and a flame above it."""
    p = b.v[:SKIN][b.part == 'head']
    top, x = p[:, 2].max(), (p[p[:, 2] > p[:, 2].max() - .05][:, 0]).mean()
    r, z, out = .094 * BIG, top - .062 * BIG, []
    n = 150
    for i in range(n):
        u = 1 - i / n * 1.02
        a, q = i * 2.39996, np.sqrt(max(0, 1 - u * u))
        if np.cos(a) > .45 and u < .36 or u < -.05:
            continue
        out.append(ball((x - .008 + r * 1.06 * q * np.cos(a), r * 1.02 * q * np.sin(a), z + .004 + .080 * u), .0145, 5))
    out += [lathe([(r * 1.02, z - .004), (r * 1.03, z + .01)] + [(r * 1.02 * np.cos(a), z + .080 * np.sin(a)) for a in np.linspace(0, np.pi / 2, 8)], (x - .008, 0, 0)), lathe([(.058, 0), (.055, .03), (.036, .055), (.020, .062), (.026, .075), (.022, .11), (.001, .17)], (x - .012, 0, z + .070), n=20)]
    for s in (-1, 1):
        out.append(line([(x + .010, s * .080 * BIG, z - .045), (x + .012, s * .083 * BIG, z - .085), (x + .014, s * .080 * BIG, z - .120)], [.012, .010, .014], 8))
    return [(on_head(b, v), f) for v, f in out]


def robe(b, wide=.018):
    """The robe as thin as skin over the body, with its folded end laid over the left shoulder."""
    p, n = b.at('upperarm01.L'), b.at('neck01')
    s = np.linspace(0, 1, 30)
    a = n + [.055, .085, .035]
    front = np.stack([a[0] + .085 * np.sin(s * np.pi * .8) - .02 * s, a[1] - .02 * s, a[2] - .47 * s], 1)
    out = []
    for k in range(3):
        out.append(line(front + [.004 * k, -.016 * k + .016, 0], .013, 6))
    e = np.linspace(0, 1, 24)  # the edge that runs from the left shoulder under the right arm
    out.append(line(np.stack([n[0] + .09 + .055 * np.sin(e * np.pi), n[1] + .09 - .24 * e, n[2] + .01 - .24 * e], 1), .009, 6))
    return out


def seat():
    """Sitting with crossed legs, the right hand touching the earth, the left in the lap."""
    b = posed('man', feet=((.27, -.16, -.055), (.32, .15, -.075)), knees=((.55, 1, .05), (.55, -1, .05)), arms=((.24, -.02, .055), (.40, -.30, .03)), elbows=((-.5, 1, -.6), (-.5, -1, -.4)), twist=0., look=0., nod=.10, grip=(.12, .1), toes=((.2, -1, -.1), (.2, 1, -.1)))
    p = [skin(b), eyes(b)] + curls(b) + robe(b)
    low = b.posed()[:SKIN][:, 2].min()
    u, h = np.meshgrid(np.linspace(-1, 1, 25), np.linspace(0, 1, 9))  # the cloth spread before the shins
    p.append(sheet(np.stack([.30 + .16 * h - .04 * u * u, u * (.12 + .22 * h), low + .012 + .05 * (1 - h) ** 2 + .006 * np.sin(u * 22)], 2)))
    v, t = lift(p)
    L = [(.001, -.26), (.50, -.26), (.50, -.21), (.44, -.18), (.40, -.13), (.44, -.08), (.50, -.05), (.48, 0), (.001, 0)]
    lotus = lathe(L, (.10, 0, .012), n=48, wave=lambda a: .05 * np.abs(np.cos(a * 8)))
    lotus[0][:, 0] = (lotus[0][:, 0] - .1) * .86 + .1
    return merge([(v, t), lotus])


def stand():
    """Standing with both palms raised, the robe falling wide on both sides."""
    b = posed('man', arms=((.32, .20, .34), (.32, -.20, .34)), elbows=((-.4, .6, -1), (-.4, -.6, -1)), grip=(.0, .0), feet=((.02, .075, -.79), (.02, -.075, -.79)), knees=((1, .1, 0), (1, -.1, 0)), twist=0., look=0., nod=.06)
    for s, q in (('L', 1), ('R', -1)):
        b.rotate('wrist.' + s, turn([0, 1, 0], -1.0))
    p = [skin(b), eyes(b), skirt(b, low=.05, high=.74, folds=8, flare=.03)] + curls(b) + robe(b)
    foot = b.posed()[:SKIN][:, 2].min()
    for s, q in (('L', 1), ('R', -1)):  # the outer cloth hangs from the wrist to the shins
        w, e = b.at('wrist.' + s), b.at('lowerarm01.' + s)
        u, h = np.meshgrid(np.linspace(0, 1, 16), np.linspace(0, 1, 26))
        x = w[0] * (1 - u) * (1 - h) + (e[0] - .02) * u * (1 - h) + (.10 * (1 - u) - .04 * u) * h
        y = (w[1] * (1 - u) + e[1] * u) * (1 - h) + q * (.26 * (1 - u) + .13 * u) * h
        z = (w[2] * (1 - u) + e[2] * u) * (1 - h) + (foot + .20 + .10 * u) * h
        S = np.stack([x + .010 * np.sin(u * 15 + 2 * h), y, z], 2)
        p.append(slab(S, .030))
    v, t = lift(p)
    return merge([(v, t), base(.24, .30, .16)])


def reach_cloth():
    """The gold cloth that people tie round the statue: a skirt and a sash from the left shoulder."""
    b = posed('strong', arms=((.30, .30, .02), (.30, -.30, .02)), elbows=((-1, .5, -.4), (-1, -.5, -.4)), grip=(.9, .9), **FEET)
    foot, low = b.posed()[:SKIN][:, 2].min(), .05
    v, t = skirt(b, low=low, high=.80, folds=15, flare=.10)
    return v * [1.30, 1.14, 1] - [0, 0, foot], t


GREY, PINK = V((112, 102, 94)), V((176, 140, 126))


def beast(trunk, stride, load=False):
    p = elephant(trunk, stride, cloth=False, harness=False)
    return merge((p + howdah()) if load else p)


SHAPES = {'vishnu': (vishnu, 26000, None), 'reach': (lambda: vishnu(True), 34000, None), 'reach-cloth': (reach_cloth, 5000, None), 'seat': (seat, 15000, None), 'stand': (stand, 17000, None),
          'elephant': (lambda: beast('low', .38), 15000, 'skin'), 'elephant-pull': (lambda: beast('grab', .62), 15000, 'skin')}


def made(name):
    f, most, paint = SHAPES[name]
    v, t = outwards(*f())
    v, t = v.astype(np.float32), t.astype(np.int32)
    out = []
    for goal in (most, most // 9):
        q, g = fast_simplification.simplify(v, t, target_count=goal, agg=4 if goal == most else 7) if len(t) > goal else (v, t)
        q, g = compact(np.asarray(q, np.float32), np.asarray(g, np.int32))
        a, b, c = q[g[:, 0]], q[g[:, 1]], q[g[:, 2]]
        n, fn = np.zeros_like(q), np.cross(b - a, c - a)
        for k in range(3):
            np.add.at(n, g[:, k], fn)
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        ao = occlusion(v, t, q, n, .9)
        if paint:
            s = np.sin(q[:, 0] * 19 + 3 * np.sin(q[:, 2] * 13)) * np.sin(q[:, 2] * 23 + 2 * np.sin(q[:, 0] * 11))
            pink = np.exp(-((q[:, 0] - 1.7) / .45) ** 2 - ((q[:, 2] - 1.7) / .5) ** 2)[:, None] * .55
            rgb = (GREY * (1 - pink) + PINK * pink) * (1 + .07 * s)[:, None] * (.80 + .22 * np.clip(q[:, 2:] / 1.6, 0, 1))
            tusk = (np.abs(q[:, 1]) > .19) & (q[:, 0] > 1.68) & (q[:, 2] < 1.72) & (q[:, 2] > 1.42)
            rgb[tusk] = (222, 210, 186)
        else:
            rgb = np.full((len(q), 3), 255.)
        out.append({'v': q, 'n': n, 'f': g, 'ao': ao, 'rgb': np.clip(rgb, 0, 255).astype(np.uint8)})
    print(name, [len(o['f']) for o in out], (v.max(0) - v.min(0)).round(2), flush=True)
    return out


if __name__ == '__main__':
    M = {}
    for n in sys.argv[1:] or SHAPES:
        near, far = made(n)
        M[n], M[n + '_far'] = near, far
    if sys.argv[1:]:
        np.save('/tmp/statues.npy', M, allow_pickle=True)
    else:
        write(OUT, M, 'Chronoglobe, CC BY-SA 4.0. Bodies: MakeHuman, CC0.')
        print(os.path.getsize(OUT) / 1e6, 'MB')
