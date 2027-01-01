"""Animals for carved walls (frieze.py), sculpted from distance functions in one pose each: elephant, horse, buffalo, many-headed snake, turtle, bird.

They face +x and stand on z = 0, in metres of life. Shapes are ours, after the general build of the real animals; nothing is scanned.
"""
import numpy as np

from sculpt import Grid, bone, chain, egg, join, marching_cubes, mirror, moved
from frieze import ball, lathe, leaf, line, merge, sheet

V = np.array


def mesh(f, lo, hi, step):
    G = Grid(lo, hi, step)
    d = np.broadcast_to(f(G), G.shape)
    v, t, _, _ = marching_cubes(np.array(d, np.float32), 0)
    return v * step + G.lo, t[:, ::-1]


def smooth(pts, n=6):
    """Points (x, y, z, r) joined by a soft curve."""
    from scipy.interpolate import PchipInterpolator, CubicSpline
    p = V(pts, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p[:, :3], axis=0), axis=1))])
    t = np.linspace(0, s[-1], (len(p) - 1) * n + 1)
    return np.concatenate([CubicSpline(s, p[:, :3])(t), PchipInterpolator(s, p[:, 3])(t)[:, None]], 1)


TRUNKS = {
    'up': [(1.62, 0, 1.92, .25), (1.98, 0, 1.74, .19), (2.26, 0, 1.92, .150), (2.34, 0, 2.30, .120), (2.24, 0, 2.66, .095), (2.34, 0, 2.95, .075), (2.52, 0, 3.02, .062)],
    'curl': [(1.62, 0, 1.90, .25), (1.94, 0, 1.58, .19), (2.06, 0, 1.15, .155), (1.92, 0, .80, .125), (1.64, 0, .76, .105), (1.52, 0, .98, .085), (1.66, 0, 1.14, .070)],
    'low': [(1.62, 0, 1.90, .25), (1.90, 0, 1.55, .19), (2.05, 0, 1.10, .155), (2.24, 0, .74, .120), (2.52, 0, .66, .095), (2.72, 0, .82, .070)],
    'grab': [(1.62, 0, 1.92, .25), (1.98, 0, 1.78, .19), (2.36, 0, 1.76, .150), (2.72, 0, 1.90, .115), (2.94, 0, 2.14, .085), (2.86, 0, 2.36, .070)],
}


def elephant(trunk='up', stride=.5, nod=0., cloth=True, seed=0, harness=True):
    """A war elephant with its net cap, rug, ropes and bells."""
    T = smooth(TRUNKS[trunk])

    def f(G):
        M = mirror(G)
        d = chain(M, [(-.82, 0, 1.52, .60), (-.35, 0, 1.52, .70), (.25, 0, 1.50, .70), (.78, 0, 1.62, .58)], .74, k=.25)
        d = join(d, egg(M, (-.75, .20, 1.40), (.48, .34, .55)), .18)
        d = join(d, egg(M, (.72, .20, 1.50), (.40, .32, .60)), .18)
        for s, a in ((1, stride), (-1, -stride)):
            S = moved(G, (0, 0, 0))
            y = s * .34
            d = join(d, chain(S, [(.70, y, 1.30, .27), (.72 + .32 * a, y, .72, .205), (.70 + .62 * a, y, .22, .17), (.70 + .66 * a, y, .08 + .10 * max(a, 0), .20)], k=.10), .12)
            d = join(d, chain(S, [(-.80, y, 1.25, .33), (-.72 - .30 * a, y, .72, .215), (-.86 - .62 * a, y, .24, .165), (-.84 - .66 * a, y, .08, .195)], k=.10), .12)
        h = join(egg(M, (1.28, 0, 2.02), (.44, .34, .44)), egg(M, (1.20, .15, 2.32), (.26, .19, .22)), .10)
        h = join(h, egg(M, (1.45, .10, 1.72), (.30, .20, .26)), .12)
        d = join(d, h, .16)
        t = chain(G, [tuple(p) for p in T], .92, k=.05)
        along = np.arctan2(G.z - 1.9, G.x - 1.5) * 1.2 + np.hypot(G.x - 1.5, G.z - 1.9) * 4
        d = join(d, t + .012 * np.sin(along * 12), .10)
        d = join(d, egg(M, (1.60, .20, 1.70), (.16, .11, .15)), .06)
        e = np.maximum(egg(M, (1.02, .37, 1.95), (.38, .10, .50)), -(M.y - .28))
        e = e + .016 * np.sin(np.hypot(G.x - 1.35, G.z - 2.15) * 46) * (G.x < 1.1)
        d = np.minimum(d, e)
        tail = chain(G, [tuple(p) for p in smooth([(-1.35, 0, 1.85, .06), (-1.62, 0, 1.60, .05), (-1.70, 0, 1.15, .04), (-1.86, 0, .92, .055), (-2.0, 0, .86, .01)])], k=.02)
        d = join(d, tail, .05)
        if cloth:
            r = np.maximum(np.abs(G.x + .02) - .60, np.abs(G.z - 1.72) - .52)
            w = np.clip(-r / .02, 0, 1)
            u, z = G.x / .15, G.z / .15
            a, b = u - np.round(u), z - np.round(z)  # a rose with eight petals in every square
            q = np.hypot(a, b)
            rose = np.clip((.44 - q) / .05, 0, 1) * (.55 + .45 * np.abs(np.cos(4 * np.arctan2(b, a)))) * np.clip(np.abs(q - .15) / .04, .3, 1)
            rose = np.maximum(rose, .8 * np.clip((np.maximum(np.abs(a), np.abs(b)) - .465) / .02, 0, 1))
            edge = np.exp(-((r + .05) / .022) ** 2) + np.exp(-((r + .105) / .012) ** 2)
            d = d - w * (.030 + .020 * rose * (r < -.12) + .022 * edge)
            net = np.maximum(np.abs(np.sin((G.x + G.z) * 21)), np.abs(np.sin((G.x - G.z) * 21))) ** 14
            d = d - .020 * net * np.clip((G.z + .55 * (G.x - 1.3) - 2.02) / .04, 0, 1) * np.clip((G.x - .98) / .05, 0, 1) * (G.x < 1.75)
        return d
    out = [mesh(f, (-2.1, -.75, -.14), (T[:, 0].max() + .2, .75, max(2.70, T[:, 2].max() + .15)), .026)]
    for s, a in ((1, stride), (-1, -stride)):
        for x, z in ((.70 + .66 * a, .08 + .10 * max(a, 0)), (-.84 - .66 * a, .08)):
            out += [ball((x + .17 * np.cos(q), s * .34 - .19 * np.sin(q), z - .10), (.045, .03, .055), 7) for q in (.1, .55, 1.0, 1.5)]
    for s in (-1, 1):
        out.append(line([(1.62, s * .22, 1.64), (1.76, s * .265, 1.55), (1.90, s * .295, 1.50), (2.04, s * .305, 1.495), (2.16, s * .30, 1.52), (2.27, s * .28, 1.59), (2.36, s * .25, 1.68)], [.075, .072, .068, .060, .050, .032, .008], 10))
        out += [ball((1.52, s * .315, 2.02), (.040, .02, .030), 8), line([(1.45, s * .325, 2.02), (1.50, s * .335, 2.062), (1.56, s * .325, 2.045), (1.60, s * .31, 2.01)], .012, 6), line([(1.45, s * .325, 2.02), (1.51, s * .333, 1.985), (1.60, s * .31, 2.01)], .010, 6)]
        if not harness:
            continue
        # breast rope and girth with bells
        a = np.linspace(0, 1, 15)
        rope = np.stack([.62 + .52 * a, 0 * a + s * .72, 1.95 - .85 * np.sin(a * np.pi * .62)], 1)
        out += [line(rope, .026, 6)] + [ball(p - [0, 0, .06], (.045, .03, .055), 7) for p in rope[2::2]]
        out.append(line(np.stack([-.62 - .62 * a, 0 * a + s * .72, 1.95 - .22 * np.sin(a * np.pi)], 1), .024, 6))
    return out


def howdah(at=(-.05, 0, 2.18), long=.72, wide=.46):
    """The seat of a commander: a curved rail on small pillars, its ends rising as snakes."""
    x, y, z = at
    t = np.linspace(-1, 1, 25)
    out = []
    for s in (-1, 1):
        for h, r in ((.02, .040), (.075, .024), (.27, .030)):
            out.append(line(np.stack([x + t * long * (1 + .10 * (h > .2)), 0 * t + y + s * wide, z + h + .20 * np.abs(t) ** 3.2], 1), r, 8))
        for u in np.linspace(-.82, .82, 9):
            c = (x + u * long, y + s * wide, z + .085 + .20 * abs(u) ** 3.2)
            out.append(lathe([(.032, 0), (.050, .02), (.026, .05), (.046, .09), (.024, .13), (.040, .17), (.03, .18)], c, n=12))
        for e in (-1, 1):
            c = V([x + e * long * 1.10, y + s * wide, z + .47])
            for i in range(5):
                a = np.pi / 2 - e * (.15 + (i - 2) * .32)
                out.append(leaf(c - [0, 0, .06], (np.cos(a), 0, np.sin(a)), .26 - .03 * abs(i - 2), .045))
    g = np.linspace(-1, 1, 9)
    U, W = np.meshgrid(t, g)
    out.append(sheet(np.stack([x + U * long, y + W * wide, z + .03 + .20 * np.abs(U) ** 3.2], 2)))
    return out


GAITS = {  # four feet, near fore, far fore, near hind, far hind: knee and foot
    'rear': [((.70, 1.02), (.62, .72)), ((.86, 1.12), (.92, .80)), ((-.50, .58), (-.42, .05)), ((-.30, .60), (-.16, .05))],
    'run': [((.78, .86), (.70, .52)), ((.88, .92), (1.10, .58)), ((-.62, .60), (-.92, .22)), ((-.36, .56), (-.52, .12))],
    'walk': [((.52, .56), (.66, .06)), ((.38, .56), (.22, .08)), ((-.60, .52), (-.46, .05)), ((-.62, .54), (-.86, .10))],
}


def horse(gait='run', up=10, seed=0, dressed=True, mane=True):
    c, s = np.cos(np.radians(up)), np.sin(np.radians(up))
    o = V([-.45, 1.08])
    R = lambda x, z: (o[0] + (x - o[0]) * c - (z - o[1]) * s, o[1] + (x - o[0]) * s + (z - o[1]) * c)
    P = lambda x, z, r, y=0.: (*R(x, z)[:1], y, R(x, z)[1], r)
    neck = [P(.40, 1.20, .24), P(.60, 1.42, .185), P(.70, 1.66, .145), P(.84, 1.80, .115)]
    H = [P(.84, 1.80, .125), P(.98, 1.70, .110), P(1.12, 1.52, .074), P(1.17, 1.42, .072)]

    def f(G):
        M = mirror(G)
        d = chain(M, [P(-.48, 1.14, .27), P(-.10, 1.10, .27), P(.34, 1.13, .27)], .80, k=.15)
        d = join(d, egg(M, (*R(-.50, 1.12)[:1], .10, R(-.50, 1.12)[1]), (.28, .19, .28)), .10)
        d = join(d, chain(M, neck, .62, k=.10), .12)
        for i, (k, g) in enumerate(GAITS[gait]):
            y = (-1 if i % 2 == 0 else 1) * .14
            if i < 2:
                a = P(.40, 1.02, .135, y)
                q = [a, (k[0], y, k[1], .060)]
            else:
                a = P(-.52, 1.02, .19, y)
                q = [a, (k[0] + .10 * (gait != 'rear'), y, k[1] + .16, .085), (k[0], y, k[1], .055)]
            m = V([k[0], k[1]]) * .25 + V(g) * .75
            q += [(m[0], y, m[1], .034), (*V(g)[:1], y, g[1] + .02, .045), (g[0] + .055, y, g[1] - .035, .055)]
            d = join(d, chain(G, q, k=.035), .07)
        h = join(chain(M, H, .72, k=.05), egg(M, (H[0][0] + .06, .03, H[0][2] - .07), (.13, .075, .12)), .05)
        d = join(d, h, .05)
        d = -join(-d, chain(M, [(H[2][0] + .05, .02, H[2][2] - .11, .010), (H[3][0] - .055, .02, H[3][2] - .045, .008)], k=.01), .01)
        tail = chain(G, [tuple(p) for p in smooth([P(-.70, 1.28, .05), P(-.95, 1.38, .075), P(-1.16, 1.18, .085), P(-1.24, .85, .06), P(-1.36, .70, .01)])], k=.03)
        d = join(d, tail + .012 * np.sin(np.hypot(G.x + .7, G.z - 1.2) * 0 + np.arctan2(G.z - 1.0, G.x + .8) * 0 + (G.x * .6 + G.z) * 90 * 0 + (G.x - G.z * .5) * 100), .03)
        return d
    out = [mesh(f, (-1.6, -.42, -.05), (1.5, .42, 2.15 + .012 * up), .017)]
    n = smooth([P(.16, 1.42, .03), P(.36, 1.62, .03), P(.50, 1.80, .03), P(.68, 1.96, .03), P(.86, 1.99, .02)], 5)
    if mane:  # upright plaits
        for i, p in enumerate(n):
            d = V([-.72, 0, .70]) if i < len(n) - 1 else V([-.3, 0, 1])
            for y in (-.05, .05):
                out.append(leaf(p[:3] + [0, y, -.03], d + V([.35 * i / len(n), 0, .3 * i / len(n)]), .15, .032))
    head = V([H[0][0], 0, H[0][2]])
    down = V([H[2][0] - H[0][0], 0, H[2][2] - H[0][2]])
    down /= np.linalg.norm(down)
    fwd = V([-down[2], 0, down[0]]) * (1 if -down[2] > 0 else -1)
    for y in (-1, 1):
        e = head + down * .15 + fwd * .035 + [0, y * .092, 0]
        out += [ball(e, (.026, .012, .020), 8), line([e + down * t * .042 + fwd * (.022 * (1 - t * t)) for t in np.linspace(-1, 1, 7)], .007, 6), line([e + down * t * .042 - fwd * (.018 * (1 - t * t)) for t in np.linspace(-1, 1, 7)], .006, 6)]
        out += [leaf(head + [-.01, y * .055, .09], (.05, y * .15, 1), .15, .036), ball(head + down * .37 + fwd * .025 + [0, y * .045, 0], (.016, .010, .012), 6)]
        if dressed:
            for q in (.10, .30):
                out.append(line([head + down * q + fwd * t + [0, y * .098 * (1 - 3 * t * t), 0] for t in np.linspace(-.10, .085, 8)], .011, 6))
            b = head + down * .30 - fwd * .02 + [0, y * .085, 0]
            w = V([*R(.10, 1.50)[:1], y * .16, R(.10, 1.50)[1]])
            out.append(line([b + (w - b) * t + [0, y * .05 * np.sin(np.pi * t), -.10 * np.sin(np.pi * t)] for t in np.linspace(0, 1, 9)], .011, 6))
            for r0, r1 in ((.30, .012), (.33, .006)):
                a = np.linspace(0, 1, 13)
                q = [R(.12 + .56 * t, 1.36 - r0 * np.sin(np.pi * .55 * t)) for t in a]
                L = V([[p[0], y * .40, p[1]] for p, t in zip(q, a)])
                out.append(line(L, r1 * 1.5, 6))
                if r1 > .01:
                    out += [ball(p - [0, 0, .035], (.024, .016, .032), 6) for p in L[1::2]]
            a = np.linspace(0, 1, 9)
            q = [R(-.40 - .32 * t, 1.36 - .14 * np.sin(np.pi * t)) for t in a]
            out.append(line(V([[p[0], y * .40, p[1]] for p, t in zip(q, a)]), .013, 6))
    if dressed:  # saddle cloth
        u, h = np.meshgrid(np.linspace(-1, 1, 25), np.linspace(-1, 1, 25))
        a = h * 1.25
        x, z = R(-.12 + .24 * u, 1.10)
        k = 1 + .02 * (np.maximum(np.abs(u), np.abs(h)) > .82) + .015 * (np.cos(u * 9) * np.cos(h * 14) > .3)
        out.append(sheet(np.stack([x + s * .0 * a, (.36 + .02 * k) * np.sin(a) * k, z + .30 * np.cos(a) * k], 2)))
        out.append(ball((*R(.86, 2.0)[:1], 0, R(.86, 2.0)[1] + .02), (.035, .035, .045), 8))
        t = np.linspace(0, 1, 6)
        p = V([*R(.86, 2.0)[:1], 0, R(.86, 2.0)[1] + .05])
        out += [leaf(p, (.25 * j - .1, 0, 1), .20, .035) for j in (-1, 0, 1)]
    return out


def seat_of(up=10):  # where a rider's hips go
    c, s = np.cos(np.radians(up)), np.sin(np.radians(up))
    return V([-.45 + .33 * c - .36 * s, 0, 1.08 + .33 * s + .36 * c])


def naga(c, heads=7, r=.42, thick=.10, lean=0.):
    """The raised hood of a many-headed snake, seen from the side it is painted on: heads in a fan, the middle one highest."""
    out, c = [], V(c, float)
    for i in range(heads):
        k = i - (heads - 1) / 2
        a = np.pi / 2 - k * .30 + lean
        l = r * (1 - .035 * k * k)
        d = V([np.cos(a), 0, np.sin(a)])
        n = V([-d[2], 0, d[0]]) * (np.sign(k) or 1)
        p = [c + d * l * t - n * .10 * l * t * t for t in np.linspace(0, 1, 7)]
        out.append(line([q + [0, -.02 * abs(k), 0] for q in p], np.linspace(thick, thick * .62, 7), 10))
        out.append(leaf(p[4] - d * .05, d, l * .42, thick * .95))
        e, f = p[-1], d * .8 - n * .6
        f /= np.linalg.norm(f)
        out += [line([e, e + f * thick * 1.2], [thick * .75, thick * .40], 10), line([e - f * .01 + d * -.03, e + f * thick * .9 - d * thick * .7], [thick * .5, thick * .25], 8)]
        out.append(ball(e + d * thick * .15 + [0, -thick * .62, 0], thick * .17, 6))
        out.append(leaf(e, d - f * .25, thick * 1.5, thick * .32))
    return out


def turtle():
    f = lambda G: join(join(np.maximum(egg(G, (0, 0, .42), (1.0, .72, .48)), .16 - G.z) - .012 * np.maximum(np.abs(np.sin(G.x * 9)), np.abs(np.sin(G.z * 12 + G.x * 4 * np.sign(G.y)))) ** 8, chain(G, [(.85, 0, .40, .16), (1.15, 0, .52, .14), (1.38, 0, .60, .15), (1.52, 0, .56, .09)], k=.05), .06),
                       join(chain(mirror(G), [(.6, .45, .25, .13), (.85, .55, .10, .10), (1.05, .58, .04, .06)], k=.04), chain(mirror(G), [(-.6, .45, .25, .13), (-.85, .55, .08, .09), (-1.0, .58, .03, .06)], k=.04), .02), .05)
    return [mesh(f, (-1.15, -.85, -.05), (1.7, .85, .95), .02), ball((1.42, -.14, .65), .03, 7)]


def buffalo(stride=.4):
    def f(G):
        M = mirror(G)
        d = chain(M, [(-.70, 0, 1.05, .36), (-.1, 0, 1.0, .42), (.55, 0, 1.08, .40)], .72, k=.2)
        for s, a in ((1, stride), (-1, -stride)):
            y = s * .20
            d = join(d, chain(G, [(.50, y, .90, .19), (.52 + .3 * a, y, .50, .095), (.50 + .5 * a, y, .10, .065), (.55 + .5 * a, y, .04, .085)], k=.06), .08)
            d = join(d, chain(G, [(-.68, y, .92, .24), (-.60 - .25 * a, y, .52, .11), (-.74 - .5 * a, y, .12, .068), (-.68 - .5 * a, y, .04, .085)], k=.06), .08)
        d = join(d, chain(M, [(.75, 0, 1.25, .27), (1.05, 0, 1.36, .21), (1.28, 0, 1.22, .15), (1.46, 0, 1.02, .115)], .70, k=.08), .12)
        return join(d, chain(G, [tuple(p) for p in smooth([(-1.02, 0, 1.2, .04), (-1.16, 0, .9, .035), (-1.1, 0, .5, .05), (-1.14, 0, .36, .01)])], k=.02), .04)
    out = [mesh(f, (-1.35, -.55, -.05), (1.75, .55, 1.75), .02)]
    for s in (-1, 1):
        out += [line([(1.02, s * .12, 1.52), (.84, s * .30, 1.72), (.58, s * .38, 1.80), (.30, s * .34, 1.76)], [.065, .055, .04, .008], 10), ball((1.20, s * .15, 1.32), (.03, .02, .025), 7), leaf((.98, s * .16, 1.42), (-.6, s * .3, -.25), .22, .06)]
        out.append(line([(1.10, s * .165, 1.42), (1.12, s * .17, 1.25), (1.22, s * .14, 1.08)], .014, 6))
    out += [ball((.62 + .06 * i, -.32 + .01 * i, 1.0 - .09 * abs(i - 1)), .045, 6) for i in range(3)]
    return out
