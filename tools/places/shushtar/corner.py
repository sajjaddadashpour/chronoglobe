"""The corner of the mill gorge beside the first waterfall, stone by stone:  python tools/places/shushtar/corner.py mill-west <folder>

The parts are mill-west, mill-east, ledge, dam-west and dam-east. Each takes some minutes and can run beside the others, each in a folder of its own. Then
python tools/places/shushtar/corner.py join <folder> <folders...>, and python tools/places/pieces.py shushtar <folder>.  What each building is and how sure we are stands in place.json; here is only how it is made.
Measures are those of gorge.mjs (MILLS, wallWith), so that the light stand-in, seen from afar, and this one lie on the same spot.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import masonry as M  # noqa: E402

LN = 3.4  # the northern ledge


def ease(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * t


def srgb(*c):
    return np.array(c, np.float32) / 255


# ---------- laying stones ----------
class Wall:
    """An upright wall face: o one end, u along it, n outwards (plan). hold: openings { u, w, spring, rise, point, sill }."""

    def __init__(self, o, u, n, long, holes=()):
        self.o, self.u, self.n, self.long, self.holes = np.array([*o, 0.]), np.array([*u, 0.]), np.array([*n, 0.]), long, holes

    def __call__(self, u, d, z):  # d: outwards from the face
        return self.o + self.u * u + self.n * d + np.array([0, 0, z])

    @property
    def axes(self):
        return np.stack([self.u, self.n, np.array([0, 0, 1.])], 1)


def outline(o, n=24):
    """The arch of an opening from left to right: u, z."""
    t = np.linspace(-1, 1, n + 1)
    p = o.get('point', .7)
    return np.stack([o['u'] + t * o['w'] / 2, o['spring'] + o['rise'] * mix(np.sqrt(np.maximum(0, 1 - t * t)), 1 - np.abs(t) ** 1.55, p)], 1)


def arch_top(o, u):
    t = np.clip(np.abs(u - o['u']) / (o['w'] / 2), 0, 1)
    p = o.get('point', .7)
    return o['spring'] + o['rise'] * mix(np.sqrt(np.maximum(0, 1 - t * t)), 1 - t ** 1.55, p)


def lay(b, w, z0, courses, deep=.27, ends=(0, 0), skip=None, proud=0., bond=None, small=1., **how):
    """Rubble in rough courses on one face of a wall. courses: heights. ends: how much of the wall's end belongs to the wall round the corner, in every
    other course. skip(u, z): no stone here."""
    r, z = b.rng, z0
    for k, h in enumerate(courses):
        own = (k + (bond or 0)) % 2
        a, e = (0 if own else ends[0]), w.long - (ends[1] if own else 0)
        gaps = []
        for o in w.holes:
            lo, top = o.get('sill', -9), o['spring'] + o['rise'] + .2
            if z + h > lo + .02 and z < top:
                half = o['w'] / 2
                if z + h / 2 > o['spring'] - .05:  # beside the ring of bricks
                    half = max(half * (1 if z + h / 2 < o['spring'] + .1 else np.sqrt(max(0, 1 - ((z + h / 2 - o['spring']) / (o['rise'] + .2)) ** 2)) * 1.15), .0) + .14
                gaps.append((o['u'] - half, o['u'] + half))
        spans, at = [], a
        for g in sorted(gaps):
            spans.append((at, g[0]))
            at = max(at, g[1])
        spans.append((at, e))
        for a0, a1 in spans:
            u = a0
            while a1 - u > .05:
                corner = (u == 0 and a0 == 0) or a1 - u < .75 and a1 == w.long
                l = (r.uniform(.34, .56) if u == 0 and own else r.choice([r.uniform(.14, .24), r.uniform(.2, .36), r.uniform(.32, .52)], p=[.3, .45, .25]) * small)
                if a1 - u - l < .12:
                    l = a1 - u
                if l > .62:
                    l /= 2
                fill = r.uniform(.72, 1.) if not corner else r.uniform(.9, 1.)
                if skip is None or not skip(u + l / 2, z + h / 2):
                    hh = h * fill
                    gap = r.uniform(.006, .018)
                    out = r.normal(0, .012) + proud
                    if h > .2 and r.random() < .22 and not corner:  # two flat stones in place of one
                        s = r.uniform(.4, .6)
                        for zz, q in ((z + h * s / 2, h * s), (z + h * (s + 1) / 2, h * (1 - s))):
                            b.stone(w(u + l / 2, out - deep / 2 + r.normal(0, .008), zz), (l / 2 - gap, deep / 2, q / 2 - gap * .7), w.axes, **how)
                    else:
                        b.stone(w(u + l / 2, out - deep / 2, z + hh / 2), (l / 2 - gap, deep / 2, hh / 2 - gap * .6), w.axes, **how)
                        t = h - hh
                        if t > .035:  # little stones level the bed
                            v = u + .02
                            while v < u + l - .03:
                                s = r.uniform(.05, .13)
                                b.stone(w(v + s / 2, -deep * .35 + r.normal(-.006, .012), z + hh + t / 2), (s / 2, deep * .3, t / 2), w.axes, round_=.5, chips=2, tilt=.15, rough=.006)
                                v += s + r.uniform(.0, .05)
                    if r.random() < .5:  # and wedge the joint
                        zz = z + r.uniform(0, h * .5)
                        for _ in range(r.integers(1, 4)):
                            s = r.uniform(.03, .07)
                            b.stone(w(u + l + r.normal(0, .008), -.05 + r.normal(-.008, .012), zz), (s * .55, .05, s * r.uniform(.35, .7)), w.axes, round_=.6, chips=2, tilt=.3, rough=.005)
                            zz += s
                u += l
        z += h


def ring(b, w, o, deep, thick=.21, brick=.062):
    """A ring of bricks over an opening, set on edge."""
    r, P = b.rng, outline(o, 80)
    P = P[::-1]
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    n = int(s[-1] / brick)
    for i in range(n):
        q = (i + .5) / n * s[-1]
        p = np.array([np.interp(q, s, P[:, k]) for k in (0, 1)])
        t = np.array([np.interp(min(q + .04, s[-1]), s, P[:, k]) - np.interp(max(q - .04, 0), s, P[:, k]) for k in (0, 1)])
        t /= np.linalg.norm(t)
        out = np.array([t[1], -t[0]]) if t[1] * (p[0] - o['u']) - t[0] * (p[1] - o['spring'] + .3) > 0 else np.array([-t[1], t[0]])
        th = thick * r.uniform(.94, 1.04)
        c = p + out * (th / 2 + .004)
        A = np.stack([w.u * t[0] + np.array([0, 0, t[1]]), w.n, w.u * out[0] + np.array([0, 0, out[1]])], 1)
        for d0, d1 in ((0, deep / 2), (deep / 2, deep)):
            b.stone(w(c[0], -(d0 + d1) / 2 + r.normal(.004, .007), c[1]), (brick / 2 - .005, (d1 - d0) / 2 - .004, th / 2), A, 'brick', round_=.3, chips=1, rough=.0045, tilt=.02)


def through(w, o, deep, grow=0.):
    """The empty space of an opening, as a distance."""
    def f(x, y, z, b, where):
        u = (x - w.o[0]) * w.u[0] + (y - w.o[1]) * w.u[1]
        d = (x - w.o[0]) * w.n[0] + (y - w.o[1]) * w.n[1]
        side = np.abs(u - o['u']) - o['w'] / 2 + grow
        top = (z - arch_top(o, u)) * .75 + grow
        return np.maximum(np.maximum(np.maximum(side, top), o.get('sill', -9) - z + grow), np.maximum(d - .4, -deep - .4 - d))
    return f


# ---------- a mill ----------
MILLS = {'mill-west': dict(at=(-7.6, -76, .10), w=6.0, d=5.4, h=3.1, seed=11, clay=1.), 'mill-east': dict(at=(6, -76.6, -.08), w=6.0, d=5.2, h=3.2, seed=23, clay=0.)}


def mill(name, h=.0135):
    m = MILLS[name]
    w, d, H, t, r0 = m['w'], m['d'], m['h'] + .35, .7, np.random.default_rng(m['seed'])
    b = M.Block((-w / 2 - .22, -d / 2 - .22, -.55), (w / 2 + .22, d / 2 + 2.25, H + .3), h, m['seed'])
    door = dict(u=w / 2, w=1.15, spring=1.45, rise=.62)
    win = [dict(u=w * k, w=.62, spring=1.95, rise=.3, sill=1.2) for k in (.2, .8)]
    back, sides = [dict(u=w * .6, w=.55, spring=1.8, rise=.3, sill=1.4)], lambda flip: [dict(u=(d - (t + d * .0) - (d - 2 * t) * 0 - (.35 * d)) if flip else t + d * .35, w=.5, spring=1.7, rise=.3, sill=1.3)]
    a, e = w / 2, d / 2
    walls = [Wall((-a, -e), (1, 0), (0, -1), w, [door, *win]), Wall((a, -e), (0, 1), (1, 0), d, sides(False)), Wall((a, e), (-1, 0), (0, 1), w, back), Wall((-a, e), (0, -1), (-1, 0), d, sides(True))]
    # the east and west windows lie at the same distance from the front
    walls[3].holes = [dict(q, u=d - walls[1].holes[0]['u']) for q in walls[1].holes]
    z, courses = -.5, []
    while z < H - .08:
        q = r0.uniform(.24, .34) if z < .25 else r0.uniform(.14, .27)
        q = min(q, H - z)
        courses.append(q)
        z += q
    broken = lambda x, y: H - (.0 + .30 * np.clip(M.at('soft', np.stack(np.broadcast_arrays(x, y, np.float32(m['seed'])), -1).reshape(-1, 3), 9.).reshape(np.broadcast(x, y).shape) - .55, 0, 1.3) if m['clay'] else .16 * np.clip(M.at('soft', np.stack(np.broadcast_arrays(x, y, np.float32(m['seed'])), -1).reshape(-1, 3), 7.).reshape(np.broadcast(x, y).shape) - .9, 0, 1.3))
    n = max(4, int(t / .28))
    for k, q in enumerate(walls):
        skip = lambda u, z, q=q: z > broken(*(q(u, -.2, 0)[:2])).item() - .02
        lay(b, q, -.5, courses, ends=(.27, .27), skip=skip, bond=k % 2)
    a2, e2 = a - t, e - t  # the inner faces
    inner = [Wall((a2, -e2), (-1, 0), (0, 1), w - 2 * t, [dict(o, u=w - t - o['u']) for o in walls[0].holes]), Wall((a2, e2), (0, -1), (-1, 0), d - 2 * t, [dict(o, u=d - t - o['u']) for o in walls[1].holes]),
             Wall((-a2, e2), (1, 0), (0, -1), w - 2 * t, [dict(o, u=w - t - o['u']) for o in walls[2].holes]), Wall((-a2, -e2), (0, 1), (1, 0), d - 2 * t, [dict(o, u=d - t - o['u']) for o in walls[3].holes])]
    for k, q in enumerate(inner):
        lay(b, q, -.5, [c for c in courses], deep=.24, skip=lambda u, z: z > m['h'] + .05)
    for q in walls:
        for o in q.holes:
            ring(b, q, o, t + .01)
            if 'sill' in o:  # a flat stone under a window
                for dd in (.17, .52):
                    b.stone(q(o['u'], -dd + (.03 if dd < .3 else 0), o['sill'] - .045), (o['w'] / 2 + .1, .19, .045), q.axes, round_=.3, chips=2, rough=.007, tilt=.015)
    b.stone(walls[0](w / 2, -.33, .0), (.66, .42, .09), walls[0].axes, round_=.35, chips=2, rough=.007, tilt=.01)  # the threshold, trodden hollow
    b.cut(lambda x, y, z, *_: ((x / .5) ** 2 + (z - .56) ** 2 / .25 - 1) * .2 + np.abs(y + e - .3) * .02, (-.7, -e - .3, -.2), (.7, -e + 1, .3))
    # mortar between and behind, washed out in some places and smeared flush in others; clay daub over part of the older mill
    def core(x, y, z, B, where):
        P = lambda q, s: B.rub(where, q, s)
        outer = np.maximum(np.abs(x) - a, np.abs(y) - e)
        room = np.maximum(np.abs(x) - a2, np.abs(y) - e2)
        f = np.maximum(outer + np.clip(.040 + .017 * P('soft', (5, 9, 1)), .008, .075), -room + np.clip(.036 + .016 * P('soft', (35, 19, 71)), .004, .05))
        f = np.maximum(f, z - broken(x, y) + .05)
        f = f + .004 * P('rough', (3, 5, 80))
        for q in walls:
            for o in q.holes:
                f = np.maximum(f, -through(q, o, t, -.03)(x, y, z, B, where))
        return f
    b.solid(core, 'mortar', tone=(.5, .5, .5), melt=.012)
    # the tower the water falls through
    c0, cy, R = w * .22, e + .9, lambda z: 1.13 - .045 * np.clip(z, -1, 9)
    z = -.5
    for q in courses:
        zz, rr = z + q / 2, R(z + q / 2)
        g = r0.uniform(0, 6.28)
        end = g + 2 * np.pi
        while g < end - .06:
            l = min(r0.uniform(.16, .42), (end - g) * rr)
            if (end - g) * rr - l < .1:
                l = (end - g) * rr
            m_ = g + l / rr / 2
            o = np.array([np.cos(m_), np.sin(m_), 0])
            p = np.array([c0, cy, 0]) + o * (rr - .13 + r0.normal(0, .012))
            if p[1] > e - .1 and zz < H - .1 - .12 * r0.random():
                k = q * r0.uniform(.78, 1)
                b.stone(p + [0, 0, z + k / 2], (l / 2 - .01, .14, k / 2 - .008), np.stack([[-o[1], o[0], 0], o, [0, 0, 1]], 1).astype(float))
                if q - k > .03:
                    for j in range(3):
                        s = r0.uniform(.05, .11)
                        aa = g + (j + .5) * l / 3 / rr
                        b.stone(np.array([c0 + np.cos(aa) * (rr - .06), cy + np.sin(aa) * (rr - .06), z + (k + q) / 2]), (s / 2, .05, (q - k) / 2), np.stack([[-np.sin(aa), np.cos(aa), 0], [np.cos(aa), np.sin(aa), 0], [0, 0, 1]], 1), round_=.5, chips=2, tilt=.2, rough=.006)
            g += l / rr
        z += q
    b.solid(lambda x, y, z, B, where: np.maximum(np.maximum(np.maximum(np.hypot(x - c0, y - cy) - R(z) + np.clip(.045 + .015 * B.rub(where, 'soft', (50, 9, 14)), .01, .08), .60 - np.hypot(x - c0, y - cy)), z - H + .12 + .03 * B.rub(where, 'soft', (1, 9, 14))), e - .1 - y), 'mortar', tone=(.4, .5, .5), melt=.012)
    if m['clay']:  # daub of clay and straw, fallen away in places
        def daub(x, y, z, B, where):
            s = M.at('soft', np.stack(np.broadcast_arrays(x, y, z * 1.2), -1).reshape(-1, 3), 5.5).reshape([v.stop - v.start for v in where]).astype(np.float32)
            keep = s + .25 - .9 * ease(.9, .1, z) - .7 * ease(H - .5, H, z) + .10 * B.rub(where, 'rough', (4, 40, 4))  # rain and splash take it from the top and the foot
            f = np.maximum(np.abs(x) - a, np.abs(y) - e) - .020 - .006 * B.rub(where, 'soft', (90, 3, 11)) + .055 * ease(.35, -.12, keep)
            f = np.maximum(f, z - H + .1)
            for q in walls:
                for o in q.holes:
                    f = np.maximum(f, -through(q, o, t, -.015)(x, y, z, B, where))
            return np.maximum(f, y - e - .1)
        b.solid(daub, 'clay', tone=(.5, .5, .5))
    c, s = np.cos(m['at'][2]), np.sin(m['at'][2])
    turn = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    move = lambda p, n: (p @ turn.T + [m['at'][0], m['at'][1], LN + .06], n @ turn.T)
    seen = lambda p: ~((p[:, 2] < -.42) | (np.abs(p[:, 0]) < a2 + .3) & (np.abs(p[:, 1]) < e2 + .3) & ((p[:, 2] > m['h'] + .02) & (np.abs(p[:, 0]) < a2 - .02) & (np.abs(p[:, 1]) < e2 - .02) | (p[:, 2] < -.1)))
    return b, seen, move, dict(a2=a2, e2=e2, a=a, e=e, H=H, door=door, wet=(c0, cy))


# ---------- colours ----------
STONE = np.stack([srgb(186, 160, 124), srgb(158, 146, 126), srgb(150, 120, 90), srgb(184, 166, 134), srgb(136, 122, 104), srgb(176, 140, 104)])
BRICK = np.stack([srgb(178, 128, 86), srgb(196, 154, 108), srgb(150, 98, 68), srgb(188, 160, 118)])


def blend(table, x):
    x = np.clip(x, 0, .9999) * len(table)
    i = x.astype(int)
    return mix(table[i], table[(i + 1) % len(table)], (x - i)[:, None] * .5)


def base(p, n, st, kind, shut):
    """Dry colour of every kind of matter, with its own veins, pits and crumbs."""
    f1, f2, f3 = M.at('soft', p, 1.7), M.at('rough', p, .9), M.at('pits', p, .55)
    bed = M.at('soft', p * [1, 1, 5.5] + st[:, 6:7] * 7, 1.3)
    c = blend(STONE, st[:, 0] * .999) * (.80 + .36 * st[:, 1:2])
    c = c * (1 + .09 * bed[:, None] + .055 * f2[:, None] + .05 * f3[:, None])
    c = mix(c, c * srgb(255, 214, 165) * 1.06, (np.clip(bed - .7, 0, 1) * .7 * (st[:, 2] > .55))[:, None])  # rust along the beds
    k = kind == 'mortar'
    c[k] = srgb(182, 164, 134) * (1 + .10 * f1[k] + .07 * f2[k] + .06 * f3[k])[:, None]
    k = kind == 'clay'
    c[k] = srgb(172, 138, 98) * (1 + .07 * f1[k] + .04 * f2[k] + .03 * f3[k])[:, None]
    k = kind == 'brick'
    c[k] = blend(BRICK, st[k, 0]) * (.84 + .3 * st[k, 1:2]) * (1 + .06 * f2[k] + .06 * f3[k])[:, None]
    return c, (f1, f2, f3)


def grown(c, n, p, shut, damp, moss, shade):
    """Water, moss, lichen, soot and dust laid over the dry colour. All 0 to 1."""
    f1, f2 = M.at('soft', p, .9), M.at('rough', p, .5)
    deep, wide = shut
    wet = np.clip(damp + .22 * f1 * (damp > .02), 0, 1) * ease(.05, .4, damp + .1 * f2)
    grey = c.mean(1, keepdims=True)
    c = mix(c, (c * .75 + grey * .25) * srgb(120, 116, 104), wet[:, None] * .92)
    g = np.clip(moss * (.55 + .8 * wide + .45 * n[:, 2]) + .30 * f1 * (moss > .02) - .30, 0, 1)
    g = ease(.05, .42, g + .10 * f2 * (g > 0))
    green = mix(srgb(74, 84, 36), srgb(112, 116, 52), np.clip(.5 + .35 * f2, 0, 1)[:, None]) * (.85 + .2 * f1[:, None])
    c = mix(c, green, g[:, None] * .88)
    l = ease(1.05, 1.5, M.at('soft', p + 3, .75) + .35 * f2) * shade * (1 - g) * (1 - wet)  # pale lichen where the sun does not dry the stone
    c = mix(c, srgb(196, 194, 172), l[:, None] * .6)
    c = c * (1 - .50 * deep - .16 * wide)[:, None]
    return c, np.clip(wet * .9 - g * .5, 0, 1)


def paint_mill(q, name):
    old = MILLS[name]['clay']

    def paint(p, n, st, kind, shut, who):
        x, y, z = p.T
        c, (f1, f2, f3) = base(p, n, st, kind, shut)
        room = np.maximum(np.abs(x) - q['a2'], np.abs(y) - q['e2']) < .06
        north = np.clip(n[:, 1], 0, 1)
        # the foot drinks from the ground, the tower leaks, the north side never dries
        tower = ease(1.5, 1.0, np.hypot(x - q['wet'][0], y - q['wet'][1])) * (y > q['e'] - .1)
        damp = ease(.55 + .25 * f1, .0, z) * .8 * ~room + tower * ease(.35, 1.25, M.at('soft', p * [1, 1, .16], 1.1) + .5 * ease(2.4, 0, z)) + .4 * tower * ease(1.4, .2, z)
        moss = (ease(.9, .05, z) * (.35 + .65 * north) + .75 * tower * (.4 + .6 * ease(3, .5, z)) + .30 * north * ease(3, .2, z) + .35 * ease(q['H'] - .5, q['H'], z) * north) * ~room
        # rain runs down from the top and from under the sills in dark lines
        run = ease(.55, 1.5, M.at('soft', p * [1, 1, .10] + 7, 1.5) + .35 * M.at('rough', p * [1, 1, .12], .8)) * ease(q['H'] - 2.3, q['H'] - .1, z) * (np.abs(n[:, 2]) < .8) * ~room
        c = c * (1 - .42 * run)[:, None]
        c, wet = grown(c, n, p, shut, damp, moss, .3 + .7 * north)
        # splashed earth at the foot, flour dust and lamp soot inside
        mud = ease(.42 + .14 * f1, .03, z) * ~room
        c = mix(c, srgb(140, 112, 80) * (.9 + .12 * f2[:, None]), (mud * .55)[:, None])
        soot = ease(1.7, 3.2, z + .25 * f1) * room
        flour = ease(1.3, .2, z + .3 * f1) * room * ease(-.2, .6, n[:, 2] + .4 + .3 * f2)
        c = mix(c, c * srgb(92, 82, 74), (soot * .75)[:, None])
        c = mix(c, srgb(214, 202, 180), (flour * .45)[:, None])
        # smoke and hands above and beside the door
        dx, over = np.abs(x), (np.abs(y + q['e']) < .25)
        c = c * (1 - .30 * over * ease(.95, .45, dx) * ease(1.9, 2.2, z) * ease(3.1, 2.4, z))[:, None]
        rubbed = over * ease(.18, .02, np.abs(dx - .64)) * ease(.5, .9, z) * ease(1.6, 1.2, z)
        c = mix(c, c * srgb(190, 160, 130), (rubbed * .5)[:, None])
        # new earth blown onto everything that lies flat
        c = mix(c, srgb(178, 146, 106), (ease(.55, .95, n[:, 2]) * .35 * ~room)[:, None])
        return c, wet
    return paint


def fine(p, st, kind):
    """The last unevenness, too small for the block: metres."""
    f, g = M.at('rough', p, .42), M.at('pits', p, .30)
    h = .0011 * f + .0013 * np.minimum(g + .4, 0) + .0016 * M.at('soft', p * [1, 1, 5] + st[:, 6:7] * 7, .8) * (kind == 'stone')
    k = kind == 'clay'
    if k.any():  # chopped straw and drying cracks
        q = p[k]
        h[k] = .0007 * f[k] + .0010 * np.maximum(M.at('rough', q * [1, 1, 3.5], .33) - 1.1, 0) - .0035 * (np.abs(M.at('soft', q, 1.15)) < .035)
    return h


# ---------- the rock ledge ----------
def ledge(h=.036):
    """The front of the northern ledge: beds of harder and softer stone, split into blocks, undercut by the pool, with lime left by the falling water."""
    import subprocess
    g = json.loads(subprocess.run(['node', os.path.join(HERE, 'ledge.mjs')], capture_output=True, check=True, text=True).stdout)
    b = M.Block((-24.6, -90.6, -1.5), (18.6, -77.6, 4.3), h, 5)
    grid = lambda k: np.array(g[k], np.float32).reshape(g['ny'], g['nx'])
    from scipy import ndimage
    up = lambda k: ndimage.map_coordinates(grid(k), np.stack(np.meshgrid((b.lo[1] + np.arange(b.n[1]) * h - g['y0']) / g['step'], (b.lo[0] + np.arange(b.n[0]) * h - g['x0']) / g['step'], indexing='ij')), order=1, mode='nearest').T.astype(np.float32)
    inside, top, water = up('inside'), up('top'), up('canal')  # metres behind the edge; height of the ground; metres from the middle of the nearest canal
    r = np.random.default_rng(9)
    # beds, from the bottom up: how thick, how far they stand out
    zs, z = [], -2.
    while z < 5:
        z += r.choice([r.uniform(.12, .25), r.uniform(.25, .6)])
        zs.append(z)
    zs = np.array(zs)
    hard = r.normal(0, .15, len(zs) + 2)
    joints = [np.cumsum(r.uniform(.4, 1.9, 60) ** 1.4 * 1.3) - 27 for _ in range(len(zs) + 2)]
    push = [r.normal(0, .085, 62) for _ in range(len(zs) + 2)]
    X = (b.lo[0] + np.arange(b.n[0]) * h)[:, None]
    P = lambda k, q, s: M.noise(k)[np.ix_((np.arange(b.n[0]) + s[0]) % M.TILE, (np.arange(b.n[1]) + s[1]) % M.TILE)][:, :, (q + s[2]) % M.TILE]
    swell = M.at('soft', np.stack(np.broadcast_arrays(X, (b.lo[1] + np.arange(b.n[1]) * h)[None], 0.), -1).reshape(-1, 3), 14.).reshape(b.n[:2])
    wander = M.at('soft', np.stack(np.broadcast_arrays(X, (b.lo[1] + np.arange(b.n[1]) * h)[None], 5.), -1).reshape(-1, 3), 9.).reshape(b.n[:2])
    small = M.at('soft', np.stack(np.broadcast_arrays(X, (b.lo[1] + np.arange(b.n[1]) * h)[None], 9.), -1).reshape(-1, 3), 3.).reshape(b.n[:2])
    spill = [(-11, 1.9), (0, 1.8), (10.5, 2.6)]
    lime = sum(np.exp(-((X + .0 * inside - x0) / w0) ** 4) for x0, w0 in spill)
    b.stones += [('rock', .5, .5, .5, 0, 0, 0, 0.)] + [('rock', *r.random(3), 0, 0, 0, r.random()) for _ in range(400)] + [('lime', .5, .5, .5, 0, 0, 0, 0.)]
    for k in range(b.n[2]):
        z = b.lo[2] + k * h
        q = z + .20 * wander + .025 * small  # the beds dip and roll
        i = np.searchsorted(zs, q)
        lo, hi = np.r_[-9, zs, 9][i], np.r_[-9, zs, 9][i + 1]
        near = np.minimum(q - lo, hi - q)
        out, side, cell = np.zeros_like(q), np.full_like(q, 9), np.zeros(q.shape, int)
        for bed in np.unique(i):
            m = i == bed
            x = (X + .10 * small + .12 * wander)[m]
            j = np.searchsorted(joints[bed], x)
            J = np.r_[-99, joints[bed], 99]
            side[m] = np.minimum(x - J[j], J[j + 1] - x)
            out[m] = hard[bed] + push[bed][j]
            cell[m] = 2 + (bed * 37 + j * 11) % 400
        edge = np.minimum(near * 1.1, side)
        out = out - (.055 + .04 * np.clip(swell, -1, 1)) * (1 - ease(0, .10, edge)) - .11 * np.exp(-(side / .022) ** 2) * (hard[i] > -.12)
        foot = -.42 * ease(1.0, .1, z) * ease(-1.4, -.2, z) * (.7 + .4 * small)  # the pool has eaten the foot away
        rough = .034 * P('rough', k, (3, 50, 7)) + .03 * P('soft', k, (30, 5, 70))
        over = .12 * max(0, 3.2 - z) * (.6 + .3 * swell)  # leaning back a little
        f = -inside - (.28 * swell + out * (1 - .8 * lime) + foot + .0 + over) - rough * (1 - .6 * lime)
        fold = np.abs(M.at('soft', np.stack(np.broadcast_arrays(X * 3.2, 7. + inside * .4, z * .22), -1).reshape(-1, 3), 9.).reshape(f.shape))  # lime left by falling water hangs in folds
        curtain = -inside - (.46 * lime * ease(-1.2, 2.0, z) + .20 * lime * np.exp(-fold * 2.2) - .75 * (1 - lime)) + .030 * P('soft', k, (9, 9, 9)) + .02 * P('rough', k, (9, 9, 9)) if z < 3.0 else np.full_like(f, 9)
        lid = z - (top + .05 * ease(.0, .5, inside) - .14 * ease(2.3, 3.0, inside) - .10 * (1 - ease(-.1, .35, inside)) + .022 * P('soft', k, (77, 2, 4)) + .010 * P('rough', k, (7, 20, 4)))
        for x0, y0, z0, w0, h0 in ((-7, -83.2, 1.0, 1.4, 1.4), (5, -82.1, .9, 1.4, 1.4)):  # where the mills let their water go
            u = np.abs(X - x0) / (w0 / 2 * (1.05 + .10 * small))
            arch_ = np.maximum(u - np.sqrt(max(0, 1 - max(0, (z - z0 - h0 * .45) / (h0 * .55)) ** 2)), (z0 - .1 - z) / .4) * w0 / 2
            hole = np.maximum(arch_ + .02 * P('soft', k, (1, 60, 3)), inside - 2.4)
            f, curtain = np.maximum(f, -hole), np.maximum(curtain, -hole)
        F = np.maximum(f, lid)
        c = np.maximum(curtain, lid)
        lim = c < F
        b.F[:, :, k] = np.where(lim, c, F)
        b.who[:, :, k] = np.where(lim, 402, cell)
    b.F[:, inside[0] * 0 + inside.max(0) > 99] = 1
    # blocks that have broken off and lie at the foot
    front = np.array(g['line'])
    for _ in range(46):
        p = front[r.integers(4, len(front) - 4)]
        s = r.uniform(.18, .75) * r.uniform(.5, 1)
        b.stone((p[0] + r.normal(0, .3), p[1] - r.uniform(.2, 1.5) - s * .5, -.55 + s * .35 + r.uniform(-.2, .15)), (s, s * r.uniform(.6, .9), s * r.uniform(.4, .75)), kind='rock', round_=.3, chips=5, rough=.03, tilt=.5, bite=.25)
    # and loose stones along the top
    from scipy.interpolate import RegularGridInterpolator
    lie, ins = RegularGridInterpolator((X[:, 0], b.lo[1] + np.arange(b.n[1]) * h), top), RegularGridInterpolator((X[:, 0], b.lo[1] + np.arange(b.n[1]) * h), inside)
    can = RegularGridInterpolator((X[:, 0], b.lo[1] + np.arange(b.n[1]) * h), water)
    for _ in range(900):
        q = np.array([r.uniform(-24, 18), r.uniform(-88, -78.5)])
        e, w0 = ins(q)[0], can(q)[0]
        if not .15 < e < 2.6 or r.random() > np.exp(-e / .7) + .10 + .7 * np.exp(-((w0 - .25) / .35) ** 2):
            continue
        s = .03 + .16 * r.random() ** 3
        b.stone((*q, lie(q)[0] + s * .25), (s, s * r.uniform(.6, 1), s * r.uniform(.45, .8)), kind='rock', round_=.5, chips=3, rough=.008, tilt=.6, bite=.2)
    field = lambda a: RegularGridInterpolator((X[:, 0], b.lo[1] + np.arange(b.n[1]) * h), a, bounds_error=False, fill_value=None)
    q = dict(inside=field(inside), water=field(water), top=field(top), spill=spill)
    seen = lambda p: (p[:, 2] > -.75) & (q['inside'](p[:, :2]) < 2.95) & (p[:, 0] > -24.4) & (p[:, 0] < 18.4) & (p[:, 1] > -90.4)
    return b, seen, lambda p, n: (p, n), q


ROCK = np.stack([srgb(172, 136, 98), srgb(152, 118, 84), srgb(184, 154, 114), srgb(140, 112, 86), srgb(164, 124, 88)])


def paint_ledge(q):
    def paint(p, n, st, kind, shut, who):
        x, y, z = p.T
        c, (f1, f2, f3) = base(p, n, st, kind, shut)
        bed = M.at('soft', p * [1, 1, 6], 2.2)
        c = blend(ROCK, st[:, 0] * .999) * (.86 + .24 * st[:, 1:2]) * (1 + .13 * bed[:, None] + .06 * f2[:, None] + .02 * f3[:, None])
        e, w = q['inside'](p[:, :2]), q['water'](p[:, :2])
        lime = kind == 'lime'
        c[lime] = mix(srgb(176, 160, 128), srgb(134, 122, 92), np.clip(.5 + .4 * M.at('soft', p[lime] * [1, 1, .2], .9), 0, 1)[:, None])
        spray = np.clip(sum(np.exp(-((x - x0) / (w0 * 1.35)) ** 2) for x0, w0 in q['spill']), 0, 1)
        flat, front = ease(.55, .85, n[:, 2]), ease(.9, .3, n[:, 2])
        damp = np.maximum(ease(.75 + .25 * f1, .15, z), spray * front * (.75 + .3 * f1)) + .8 * ease(.75, .0, w) * ease(-.6, .5, e)
        damp = np.maximum(damp, .55 * front * ease(.75, 1.5, M.at('soft', p * [1, 1, .12] + 11, 3.)))
        moss = .95 * spray * front * (.6 + .5 * f1) + .6 * ease(1.5, .3, z) * ease(-.1, .4, z) + .75 * np.exp(-((w - .2) / .3) ** 2) * (e > .2) + .35 * front * ease(.4, 1.2, M.at('soft', p + 20, 4.))
        # trodden earth between the bare humps on top
        earth = flat * ease(.25, .9, e + .35 * f1) * ease(.0, .5, w - .15 + .15 * f1)
        c = mix(c, srgb(150, 116, 80) * (1 + .07 * f1 + .05 * f2 + .05 * f3)[:, None], (earth * .85)[:, None])
        c, wet = grown(c, n, p, shut, np.clip(damp, 0, 1), np.clip(moss, 0, 1.2), .5)
        line = np.exp(-((z - .14 - .05 * f1) / .06) ** 2) * front  # the pale line the pool leaves
        c = mix(c, srgb(196, 186, 160), (line * .45)[:, None])
        return c, wet
    return paint


# ---------- the face of the dam ----------
def dam(name, h=.029):
    x0, x1 = (-43, 0) if name == 'dam-west' else (0, 43)
    b = M.Block((x0 - (.3 if x0 else 0.), -59.42, 2.7), (x1 + (.3 if x1 else 0.), -57.95, 14.75), h, 31 if x0 else 37)
    r = np.random.default_rng(41)  # the same courses on both halves
    arches = [dict(u=15.5, w=3.4, spring=3.6, rise=1.5, point=.6), dict(u=28.5, w=3.0, spring=3.5, rise=1.4, point=.6), dict(u=36.5, w=3.0, spring=3.4, rise=1.4, point=.6)]
    W = Wall((-43, -59), (1, 0), (0, -1), 86, arches)
    z, courses = 2.6, []
    while z < 13.2:
        q = r.uniform(.42, .72)
        q = min(q, 13.3 - z) if 13.3 - z - q > .3 else 13.3 - z
        courses.append(q)
        z += q
    r = np.random.default_rng(43)
    patch = lambda u, z: M.at('soft', [[u * .8, 3., z]], 19.)[0] > 1.12  # mended with small stones after a flood
    eaten = lambda u, z: M.at('soft', [[u, 8., z * 1.4]], 13.)[0]
    z = 2.6
    for k, q in enumerate(courses):
        u = -r.uniform(0, .8)
        while u < 86:
            l = r.uniform(.55, 1.35)
            c = u + l / 2
            draw = [r.uniform(0, 1, 6), r.normal(0, 1, 3)]
            if x0 - .8 < c - 43 < x1 + .8 and not any(abs(c - o['u']) < o['w'] / 2 + .28 and z + q / 2 < o['spring'] + o['rise'] + .25 for o in arches):
                bad = eaten(c, z)
                if patch(c, z):
                    zz = z
                    while zz < z + q - .05:
                        hh = min(draw[0][0] * .06 + .13, z + q - zz)
                        uu = u
                        while uu < u + l - .04:
                            s = min(b.rng.uniform(.12, .34), u + l - uu)
                            b.stone(W(uu + s / 2, -.15 + b.rng.normal(0, .015), zz + hh / 2), (s / 2 - .01, .16, hh / 2 - .009), W.axes, rough=.009)
                            uu += s
                        zz += hh
                elif not (bad > .9 and draw[0][1] < .22):  # some blocks have fallen out
                    back = max(0, bad - .2) * .05 * draw[0][2] + (.10 * draw[0][3] if draw[0][4] > .9 else 0)
                    b.stone(W(c, -.26 - back + .012 * draw[1][0], z + q / 2), (l / 2 - .007 - .012 * max(0, bad), .27, q / 2 - .006 - .010 * max(0, bad)), W.axes, round_=.10 + .12 * np.clip(bad, 0, 1.5), chips=2 + int(bad > .4) * 2, rough=.010 + .006 * np.clip(bad, 0, 2), tilt=.010, bite=.05 + .07 * np.clip(bad, 0, 1.5))
            u += l
        z += q
    for o in arches:  # wedge-shaped stones
        P = outline(o, 80)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        n = 11
        for i in range(n):
            qv = (i + .5) / n * s[-1]
            p = np.array([np.interp(qv, s, P[:, k]) for k in (0, 1)])
            t = np.array([np.interp(min(qv + .1, s[-1]), s, P[:, k]) - np.interp(max(qv - .1, 0), s, P[:, k]) for k in (0, 1)])
            t /= np.linalg.norm(t)
            nn = np.array([-t[1], t[0]])
            c = p + nn * .24
            A = np.stack([W.u * t[0] + np.array([0, 0, t[1]]), W.n, W.u * nn[0] + np.array([0, 0, nn[1]])], 1)
            for d0 in (0, .5):
                b.stone(W(c[0], -d0 - .25 + b.rng.normal(.01, .02), c[1]), (s[-1] / n / 2 - .008, .26, .25 * b.rng.uniform(.92, 1.08)), A, round_=.14, chips=3, rough=.011, tilt=.015, bite=.08)
        for sd in (-1, 1):
            for zz in np.arange(2.7, o['spring'] - .1, .4):
                b.stone(W(o['u'] + sd * (o['w'] / 2 + .3), -.5, zz + .2), (.3, .52, .19), W.axes, round_=.14, rough=.011, tilt=.01)
    low = Wall((-33, -59), (1, 0), (0, -1), 76)
    full = [.2, .24, .21, .23, .22]
    if x0:
        lay(b, Wall((-33, -59), (1, 0), (0, -1), 33.3), 13.3, full, deep=.24, skip=lambda u, z: z > 14.1 and M.at('soft', [[u, 1, 1]], 8.)[0] > 1.)
    else:
        lay(b, Wall((-.3, -59), (1, 0), (0, -1), 43.3), 13.3, full, deep=.24, skip=lambda u, z: z > 14.1 and M.at('soft', [[u, 5, 1]], 8.)[0] > 1.)

    def core(x, y, z, B, where):
        f = -59 + .055 + .022 * B.rub(where, 'soft', (4, 9, 14)) + .006 * B.rub(where, 'rough', (4, 9, 14)) - y
        f = np.maximum(f, np.maximum(z - 14.33 - .03 * B.rub(where, 'soft', (14, 9, 4)), np.where(x < -33, z - 13.3, -9)))
        f = np.maximum(f, np.maximum(-(y + 58.42), 0) * 0 + np.where(z > 13.4, y + 58.43, -9))
        for o in arches:
            f = np.maximum(f, -through(W, o, 2., -.03)(x, y, z, B, where))
        return f
    b.solid(core, 'mortar', melt=.015)
    seen = lambda p: (p[:, 1] < -58.02) & (p[:, 2] > 2.8) & (p[:, 0] > x0 - .02) & (p[:, 0] < x1 + .02) & ((p[:, 1] < -58.75) | (p[:, 2] < 5.4) | (p[:, 2] > 13.25))
    return b, seen, lambda p, n: (p, n), dict(arches=arches)


def paint_dam(q):
    def paint(p, n, st, kind, shut, who):
        x, y, z = p.T
        c, (f1, f2, f3) = base(p, n, st, kind, shut)
        c = mix(c, c.mean(1, keepdims=True) * srgb(300, 262, 205), .35)
        big = M.at('soft', p * [1, 0, 1], 24.)
        c = c * (1 + .07 * big)[:, None]
        # the river stands behind this wall almost to its top, and finds its way through
        leak = ease(.55, 1.35, M.at('soft', p * [1, 0, .07] + [0, 4, 3], 11.) + .30 * M.at('soft', p * [1, 0, .15], 3.)) * ease(11.5, 8.5, z + 1.2 * M.at('soft', p * [1, 0, 0], 5.))
        soak = ease(5.0 + .5 * big, 3.4, z)
        damp = np.clip(.85 * leak + .7 * soak + .2 * f1 * (leak + soak > .05), 0, 1)
        moss = .95 * leak * (.55 + .5 * f1) + .55 * soak + .35 * ease(12.4, 13.3, z) * ease(13.7, 13.3, z)
        run = ease(.35, 1.2, M.at('soft', p * [1, 0, .05] + 9, 7.) + .4 * M.at('rough', p * [1, 0, .06], 3.)) * ease(6.5, 13.0, z) * (np.abs(n[:, 2]) < .8)  # rain from the street above
        c = c * (1 - .52 * run)[:, None]
        white = ease(1.0, 1.7, M.at('soft', p * [1, 0, .09] + 30, 9.) + .3 * f2) * ease(12.5, 9, z)  # lime washed out of the joints
        c = mix(c, srgb(206, 198, 178), (white * .5)[:, None])
        c, wet = grown(c, n, p, shut, damp, np.clip(moss, 0, 1.2), .8)
        return c, wet
    return paint


def join(out, *folders):
    """The parts brought together, each counted from the spot that pieces.json gives."""
    import shutil
    import bake
    os.makedirs(out, exist_ok=True)
    at, parts = {n: q['at'] for q in json.load(open(f'{HERE}/pieces.json', encoding='utf-8'))['pieces'] for n in q['groups']}, []
    for f in folders:
        j, read = bake.glb(f'{f}/model.glb')
        for n in j['nodes']:
            q = j['meshes'][n['mesh']]['primitives'][0]
            p, d = (read(q['attributes'][k]) for k in ('POSITION', 'NORMAL'))
            up = lambda v: np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)
            parts.append((n['name'], up(p) - at[n['name']], up(d), read(q['attributes']['TEXCOORD_0']), read(q['indices']).reshape(-1, 3)))
            for e in ('colour.webp', 'normal.png', 'wet.png'):
                shutil.copy(f"{f}/{n['name']}-{e}", out)
    M.model(f'{out}/model.glb', parts)


def main(what, out):
    os.makedirs(out, exist_ok=True)
    parts, R = [], int(os.environ.get('PIXELS', 2048))
    for name in [what]:
        if name in MILLS:
            b, seen, move, q = mill(name)
            paint, most, off = paint_mill(q, name), 80000, .014
        elif name == 'ledge':
            b, seen, move, q = ledge()
            paint, most, off = paint_ledge(q), 90000, .022
        else:
            b, seen, move, q = dam(name)
            paint, most, off = paint_dam(q), 60000, .016
        print(name, b.n, len(b.stones), 'stones', flush=True)
        V, T = M.shape(b, most, seen, off)
        if name.startswith('dam'):
            q3 = V[T]
            m, T, uv = M.flat(V, T, np.cross(q3[:, 1] - q3[:, 0], q3[:, 2] - q3[:, 0]), 1, R, 22)
        else:
            m, T, uv = M.unwrap(V, T, R)
        V = V[m]
        N = M.picture(b, V, T, uv, R, paint, fine, out, name, move)
        V, N = move(V, N)
        parts.append((name, V, N, uv, T))
    M.model(f'{out}/model.glb', parts)


if __name__ == '__main__':
    join(*sys.argv[2:]) if sys.argv[1] == 'join' else main(*sys.argv[1:3])
