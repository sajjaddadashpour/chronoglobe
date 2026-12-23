#!/usr/bin/env python3
"""The statues and animal capitals of the Persepolis model, sculpted in code.

    python3 -m pip install numpy scikit-image fast-simplification embreex
    python3 tools/places/persepolis/sculptures.py [name ...]     # writes public/places/persepolis/sculptures.glb

Overall sizes follow Schmidt, Persepolis I (1953): guardians 5.05 m high on their pedestals, capitals 3.75 m long
and 2.05 m high. Poses, curls, and crowns follow the surviving carvings as described there. Every
surface is our own drawing: nothing is scanned or copied from a photograph.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from sculpt import Grid, both, bone, box, carve, chain, curls, cut, egg, join, mirror, moved, near, ridges, turned, write  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'places', 'persepolis', 'sculptures.glb')
STONE, BLUE, RED, GOLD, WHITE, BLACK, GREEN = (255, 255, 255), (58, 98, 158), (176, 58, 42), (214, 160, 62), (240, 234, 220), (46, 42, 44), (74, 132, 98)


class Shape:
    """Parts are (distance, colour, softness), joined in order; paint takes the colour of the nearest part."""
    def __init__(self, parts):
        self.parts = parts

    def dist(self, G):
        d = None
        for p in self.parts(G):
            d = p[0] if d is None else join(d, p[0], p[2])
        return d

    def paint(self, G, n):
        P = self.parts(G)
        shape = np.broadcast_shapes(*[np.shape(p[0]) for p in P])
        D = np.stack([np.broadcast_to(p[0], shape) + (p[3] if len(p) > 3 else 0) for p in P])
        return np.array([p[1] for p in P], float)[D.argmin(0)]


def side(G):  # sideways angle around the animal, for curls that wrap over the body
    return np.arctan2(G.y, .9)


# ---------- the guardians of the gate ----------
def bull_body(G, M):
    """Body, legs and tail of a standing colossal bull; M is the same grid folded at the middle plane."""
    trunk = join(egg(G, (-.2, 0, 2.72), (1.02, .86, 1.14)), egg(G, (-1.6, 0, 2.66), (1.85, .80, .98)), .3)
    trunk = join(trunk, egg(G, (-2.72, 0, 2.86), (.95, .80, 1.0)), .3)
    trunk = join(trunk, bone(G, (-2.9, 0, 3.55), (-.2, 0, 3.52), .3, .36, 1.1), .3)  # the line of the back
    ribs = .010 * near(np.abs(G.x + 1.6) - .55, .3) * near(np.abs(G.z - 2.75) - .35, .3) * np.abs(np.cos((G.x + .32 * G.z) * 11))
    flank = .035 * near(np.abs(np.hypot(G.x + 2.35, G.z - 2.35) - .95) - .02, .07) * near(G.x + 1.7, .15)  # fold in front of the thigh
    shoulder = .03 * near(np.abs(np.hypot(G.x - .0, G.z - 2.5) - .92) - .02, .06) * near(G.x - .1, .2)
    trunk = trunk - ribs - flank - shoulder
    fore = chain(M, [(-.1, .42, 2.75, .52), (.05, .43, 2.1, .40), (.12, .43, 1.62, .285), (.17, .43, 1.3, .255), (.12, .43, 1.05, .20), (.1, .43, .55, .185), (.16, .43, .36, .22)], k=.08)
    fore = join(fore, box(moved(M, (.17, .43, .15), pitch=-6), (0, 0, 0), (.27, .24, .17), .08), .05)
    fore = join(fore, egg(M, (.29, .43, 1.33), (.14, .19, .18)), .06)  # knee cap
    hind = chain(M, [(-2.75, .36, 2.75, .70), (-2.62, .4, 2.05, .49), (-3.05, .42, 1.5, .29), (-3.22, .42, 1.22, .24), (-3.1, .42, .9, .19), (-2.98, .42, .5, .185), (-2.9, .42, .34, .22)], k=.1)
    hind = join(hind, box(moved(M, (-2.86, .43, .15), pitch=-6), (0, 0, 0), (.27, .24, .17), .08), .05)
    sinew = .02 * near(np.abs(M.y - .5) - .12, .1) * near(np.abs(G.z - 1.9) - .5, .3) * np.cos(G.x * 34 + G.z * 7)
    tail = chain(G, [(-3.4, .3, 3.35, .15), (-3.68, .34, 2.8, .11), (-3.72, .36, 1.9, .1), (-3.66, .38, 1.35, .13), (-3.6, .38, .85, .2), (-3.6, .38, .42, .12)], k=.05)
    tail = tail - .035 * near(np.abs(G.z - .85) - .45, .1) * curls(np.arctan2(G.y - .38, G.x + 3.62) * .2, G.z, .13)
    legs = join(fore, hind, .02) - sinew
    cleft = near(np.abs(M.y - .43) - .012, .012) * near(G.z - .27, .02) * near(-(np.abs(G.x - .3) - .3) * 0 + np.minimum(np.abs(G.x - .42), np.abs(G.x + 2.62)) - .14, .04)
    veins = .014 * near(np.abs(np.mod(M.y * 7 + .5 * np.sin(G.z * 5), 1) - .5) - .06, .05) * near(np.abs(G.z - .78) - .28, .08)
    return trunk, legs + .03 * cleft - veins, tail


def body_curls(G, d):
    """Bands of curls: chest and shoulders, along the back, under the belly and behind the thigh."""
    s = .15
    top = near(3.32 - G.z, .1) * near(G.x - .35, .1) * near(np.abs(G.y) - .3, .05)
    belly = near(G.z - 2.13, .08) * near(np.abs(G.x + 1.45) - 1.0, .1) * near(1.7 - G.z, .1)
    chest = near(.32 - G.x, .12) * near(np.abs(G.z - 2.75) - .8, .1) * near(np.abs(G.y) - .42, .1)
    a = .05 * curls(G.x, G.y, s) * top + .05 * curls(G.x, np.abs(G.y) * .9, s) * belly + .06 * curls(G.y, G.z, s) * chest
    return d - a


def guardian_bull(G):
    M = mirror(G)
    trunk, legs, tail = bull_body(G, M)
    neck = join(bone(G, (-.05, 0, 3.05), (.42, 0, 4.0), .8, .56, .86), egg(G, (.4, 0, 3.35), (.46, .5, .8)), .2)
    trunk = body_curls(G, join(trunk, neck, .22))
    mane = near(np.abs(G.z - 3.75) - .62, .1) * near(np.abs(G.y) - .56, .08)
    trunk = trunk - .055 * mane * curls(np.arctan2(G.y, G.x + .4) * .75, G.z, .15)
    H = moved(M, (.62, 0, 4.36), pitch=-46)
    head = join(egg(H, (0, 0, 0), (.44, .40, .40)), bone(H, (.1, 0, 0), (.58, 0, -.02), .35, .255, .95), .1)
    head = join(head, egg(H, (.0, .24, -.14), (.24, .15, .22)), .08)  # jaw muscle
    head = join(head, egg(H, (.64, 0, -.03), (.20, .27, .215)), .06)
    head = join(head, bone(H, (.0, .24, .21), (.25, .30, .12), .085, .06), .04)  # brow
    head = join(head, bone(H, (.28, .24, .02), (.52, .2, .07), .035, .03), .04)  # cheek line
    head = head + .016 * near(np.abs(np.mod(H.x * 11 + 1.2 * H.y, 1) - .5) - .12, .08) * near(np.abs(H.x - .42) - .10, .03) * near(.12 - H.z, .04)  # folds over the muzzle
    head = cut(head, egg(H, (.79, .125, .055), (.055, .055, .042)), .02)
    head = cut(head, box(H, (.72, 0, -.12), (.2, .4, .013)), .02)
    fore = near(np.abs(G.z - 4.66) - .24, .06) * near(.55 - G.x, .1) * near(np.abs(G.y) - .27, .05)
    head = head - .045 * fore * curls(G.y, G.z, .11)
    eye = egg(H, (.17, .335, .085), (.10, .055, .062))
    ear = cut(egg(moved(M, (.5, .56, 4.58), yaw=78, pitch=-8), (0, 0, 0), (.25, .07, .11)), egg(moved(M, (.56, .57, 4.58), yaw=78, pitch=-8), (.03, .0, 0), (.18, .05, .06)), .02)
    horn = chain(M, [(.46, .24, 4.70, .125), (.50, .46, 4.74, .11), (.66, .58, 4.84, .082), (.82, .52, 4.98, .03)], k=.02)
    return [(trunk, STONE, .1), (legs, STONE, .1), (tail, (70, 78, 96), .05), (head, STONE, .08), (ear, STONE, .04), (horn, GOLD, .03), (eye, WHITE, .015)]


def man_head(G, M, at, s, crown=.8):
    """Bearded, crowned head looking along x. at: centre of the skull, s: scale (1 = 0.36 m from chin to brow)."""
    g, m = moved(G, at), moved(M, at)
    for q in (g, m):
        q.x, q.y, q.z = q.x / s, q.y / s, q.z / s
    skull = egg(g, (0, 0, .02), (.29, .25, .32))
    face = join(skull, egg(g, (.12, 0, -.08), (.19, .19, .25)), .06)
    face = join(face, chain(g, [(.29, 0, .08, .03), (.345, 0, -.05, .045), (.3, 0, -.075, .05)]), .03)  # nose
    face = join(face, egg(m, (.2, .115, -.07), (.09, .07, .07)), .04)  # cheek
    face = cut(face, egg(m, (.285, .105, .035), (.06, .062, .035)), .025)
    brow = chain(m, [(.285, .02, .085, .022), (.275, .11, .115, .024), (.2, .21, .085, .018)], k=.01)
    eye = egg(m, (.25, .105, .035), (.04, .058, .03))
    lip = join(egg(g, (.285, 0, -.155), (.04, .07, .016)), egg(g, (.28, 0, -.18), (.04, .055, .017)), .008)
    ear = egg(m, (-.02, .262, -.01), (.05, .03, .08))
    beard = box(g, (.17, 0, -.47), (.135, .2, .31), .09)
    beard = join(beard, egg(m, (.15, .16, -.17), (.15, .075, .14)), .06)
    beard = join(beard, chain(m, [(.31, .02, -.125, .028), (.29, .1, -.14, .028), (.24, .17, -.2, .03)]), .015)
    beard = beard - .02 * curls(np.arctan2(g.y, g.x + .05) * .3, g.z, .075) * near(g.z + .2, .02)
    hair = egg(m, (-.13, .25, -.23), (.17, .13, .19))
    hair = join(hair, egg(g, (-.17, 0, -.05), (.21, .28, .3)), .05)
    hair = hair - .022 * curls(np.arctan2(g.y, g.x) * .3, g.z, .08)
    parts = [(face, (222, 178, 142), .02), (brow, BLACK, .008), (eye, WHITE, .006), (lip, (170, 84, 70), .006), (ear, (222, 178, 142), .01), (hair, BLUE, .015), (beard, BLUE, .015)]
    if crown:
        a = np.arctan2(g.y, g.x)
        hat = turned(g, [(.16, .3), (.24, .315), (.27, .3), (.27 + crown * .7, .345), (.29 + crown * .72, .375), (.16 + crown, .385)], sx=1.02, sy=.94)
        flute = .014 * np.cos(a * 22) * near(np.abs(g.z - (.2 + crown * .55)) - crown * .38, .03)
        hat = hat - flute
        horn = chain(m, [(-.1, .36, .3, .022), (.12, .345, .3, .035), (.3, .18, .33, .035), (.345, .045, .42, .018)], k=.01)
        horn = join(horn, chain(m, [(-.1, .37, .42, .02), (.12, .35, .42, .033), (.3, .185, .45, .033), (.35, .045, .54, .016)], k=.01), .005)
        parts += [(hat, WHITE, .01)] + ([(horn, GOLD, .01)] if crown > .7 else [])
    return [(p[0] * s, p[1], p[2] * s) for p in parts]


def along(x, z, pts, n=60):
    """Nearest place on a smooth curve through pts: how far along (0..1) and how far to the side."""
    p = np.array(pts, float)
    t = np.linspace(0, len(p) - 1, n)
    ext = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    i = np.minimum(t.astype(int), len(p) - 2)
    u = (t - i)[:, None]
    a, b, c, d = (ext[i + k] for k in range(4))
    q = .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)
    best = np.full(np.broadcast_shapes(x.shape, z.shape), 1e9, np.float32)
    T, S = np.zeros_like(best), np.zeros_like(best)
    for k in range(n - 1):
        e = q[k + 1] - q[k]
        L = np.hypot(*e)
        h = np.clip(((x - q[k, 0]) * e[0] + (z - q[k, 1]) * e[1]) / L ** 2, 0, 1)
        dx, dz = x - q[k, 0] - h * e[0], z - q[k, 1] - h * e[1]
        dd = np.hypot(dx, dz)
        m = dd < best
        best = np.where(m, dd, best)
        T = np.where(m, (k + h) / (n - 1), T)
        S = np.where(m, (dz * e[0] - dx * e[1]) / L, S)
    return T, S


def wing(G, M, y0):
    """Upswept wing against the wall: small scale feathers at the shoulder, then two rows of long ones."""
    t, s = along(G.x, G.z, [(.1, 2.75), (-.75, 3.2), (-1.45, 3.95), (-1.72, 4.85), (-1.5, 5.6)])
    lo, hi = -.62 + .3 * t ** 3, .42 - .02 * t
    w = (s - lo) / (hi - lo)
    edge = np.maximum(np.maximum(lo - s, s - hi), np.maximum((.02 - t) * 3, (t - .985 + .05 * np.abs(np.sin(w * np.pi * 7))) * 3))
    scale = .5 + .5 * np.cos((t * 34 + .5 * np.floor(w * 9)) * 2 * np.pi)
    row1, row2 = near(t - .3, .02), near(.3 - t, .02) * near(t - .6, .02)
    vane = ridges(w, 1 / 7, .5)
    h = row1 * (.05 + .03 * scale * ridges(w, 1 / 9)) + row2 * (.035 + .05 * vane) + near(.6 - t, .02) * (.01 + .055 * vane)
    h = h + .008 * np.cos((t * 90 - np.abs(((w * 7) % 1) - .5) * 9)) * near(.3 - t, .02)
    return both(edge * .7, np.abs(M.y - y0) - .06 - h), t


def guardian_man(G):
    M = mirror(G)
    trunk, legs, tail = bull_body(G, M)
    neck = bone(G, (-.05, 0, 3.05), (.3, 0, 4.1), .8, .46, .9)
    trunk = body_curls(G, join(trunk, neck, .2))
    w, t = wing(G, M, .76)
    head = man_head(G, M, (.52, 0, 4.42), 1.24, .84)
    return [(trunk, STONE, .1), (legs, STONE, .1), (tail, (70, 78, 96), .05), (w, (120, 150, 176), .03)] + head


# ---------- capitals: two foreparts back to back ----------
def cap_body(G, M, paws=False):
    trunk = box(G, (0, 0, .64), (1.05, .5, .62), .2)
    trunk = join(trunk, egg(G, (1.05, 0, .72), (.5, .52, .66)), .12)
    if paws:
        leg = chain(M, [(1.0, .36, .62, .25), (1.28, .37, .3, .16), (1.7, .37, .16, .13)], k=.05)
        leg = join(leg, egg(M, (1.8, .37, .12), (.2, .16, .13)), .04) - .02 * near(1.72 - M.x, .04) * np.cos((M.y - .37) * 42)
    else:
        leg = chain(M, [(1.0, .36, .66, .27), (1.45, .37, .42, .18), (1.72, .37, .3, .145)], k=.05)
        leg = join(leg, chain(M, [(1.72, .37, .28, .14), (1.45, .37, .13, .1), (1.12, .37, .12, .1)], k=.03), .02)
        leg = join(leg, box(M, (1.02, .37, .12), (.13, .11, .1), .05), .03)
    return trunk, leg


def twin(fn):
    def parts(G):
        g = Points_like(np.abs(G.x), G.y, G.z)
        return fn(g, mirror(g))
    return parts


class Points_like:
    def __init__(self, x, y, z):
        self.x, self.y, self.z = x, y, z


@twin
def cap_bull(G, M):
    trunk, leg = cap_body(G, M)
    neck = join(bone(G, (.9, 0, .85), (1.12, 0, 1.55), .5, .29, .82), egg(G, (1.2, 0, 1.0), (.33, .33, .48)), .12)
    trunk = join(trunk, neck, .1)
    ruff = near(np.abs(G.z - .98) - .34, .05) * near(1.12 - G.x, .06) * near(np.abs(G.y) - .33, .05)
    trunk = trunk - .035 * ruff * curls(np.arctan2(G.y, G.x - .8) * .42, G.z, .095) - .03 * near(1.05 - G.z, .05) * near(G.x - .95, .05) * near(np.abs(G.y) - .3, .04) * curls(G.x, G.y, .1)
    band = np.abs(np.hypot(G.x - .72, G.z - .1) - .98)
    trunk = trunk - .02 * near(band - .06, .02) * ridges(np.arctan2(G.z, G.x - .72), .09)
    H = moved(M, (1.3, 0, 1.63), pitch=-40)
    head = join(egg(H, (0, 0, 0), (.27, .22, .23)), bone(H, (.05, 0, 0), (.44, 0, -.01), .185, .125, .95), .06)
    head = join(head, egg(H, (.48, 0, -.01), (.11, .135, .115)), .04)
    head = join(head, bone(H, (0, .13, .12), (.17, .16, .08), .05, .03), .03)
    head = cut(head, egg(H, (.555, .06, .035), (.035, .03, .022)), .01)
    head = cut(head, box(H, (.53, 0, -.065), (.1, .2, .008)), .01)
    head = head - .028 * near(1.72 - G.z, .03) * near(np.abs(G.y) - .15, .03) * near(1.2 - G.x, .05) * curls(G.y, G.z, .075)
    eye = egg(H, (.11, .185, .065), (.055, .04, .042))
    ear = egg(moved(M, (1.14, .34, 1.72), yaw=80, pitch=-5), (0, 0, 0), (.19, .045, .08))
    horn = chain(M, [(1.18, .14, 1.82, .07), (1.2, .28, 1.86, .06), (1.28, .35, 1.94, .042), (1.38, .32, 2.05, .018)], k=.01)
    return [(trunk, STONE, .06), (leg, STONE, .06), (head, STONE, .05), (ear, STONE, .03), (horn, GOLD, .02), (eye, WHITE, .008)]


@twin
def cap_man(G, M):
    trunk, leg = cap_body(G, M)
    trunk = join(trunk, bone(G, (.95, 0, .85), (1.05, 0, 1.35), .5, .3, .85), .1)
    trunk = trunk - .03 * near(np.abs(G.z - .85) - .4, .05) * near(1.2 - G.x, .06) * near(np.abs(G.y) - .32, .05) * curls(G.y, G.z, .095)
    return [(trunk, STONE, .06), (leg, STONE, .06)] + man_head(G, M, (1.24, 0, 1.5), .8, .5)


@twin
def cap_lion(G, M):  # the horned lion of the east portico
    trunk, leg = cap_body(G, M, True)
    neck = join(bone(G, (.92, 0, .85), (1.14, 0, 1.48), .52, .4, .9), egg(G, (1.2, 0, 1.0), (.36, .38, .5)), .12)
    trunk = join(trunk, neck, .1)
    q = G.z * 7
    lock = near(np.abs(G.z - 1.15) - .5, .05) * near(.85 - G.x, .08)
    trunk = trunk - .04 * lock * np.clip(1 - np.hypot((np.arctan2(G.y, G.x - .75) * 4.2 + .5 * np.mod(np.floor(q), 2)) % 1 - .5, (q % 1 - .3) * .9) * 1.8, 0, 1)
    H = moved(M, (1.2, 0, 1.62), pitch=-8)
    head = join(egg(H, (0, 0, 0), (.3, .27, .25)), box(H, (.3, 0, .02), (.17, .14, .1), .06), .07)
    jaw = box(moved(H, (.12, 0, -.12), pitch=-26), (.14, 0, -.03), (.2, .125, .045), .035)
    head = join(head, jaw, .05)
    head = cut(head, box(H, (.33, 0, -.1), (.16, .1, .035), .02), .02)
    head = join(head, egg(H, (.46, 0, .09), (.05, .06, .045)), .02)
    head = join(head, bone(H, (.08, .13, .17), (.26, .17, .12), .05, .035), .02)
    fang = chain(M, [(1.62, .09, 1.6, .02), (1.63, .09, 1.51, .008)])
    eye = egg(H, (.19, .175, .09), (.05, .045, .045))
    tongue = box(moved(H, (.14, 0, -.13), pitch=-14), (.15, 0, .0), (.16, .06, .014), .01)
    ear = egg(moved(M, (1.06, .27, 1.86), roll=-20), (0, 0, 0), (.05, .07, .13))
    horn = chain(M, [(1.2, .13, 1.85, .06), (1.05, .16, 1.98, .055), (.86, .18, 2.02, .048), (.76, .19, 1.9, .036), (.84, .19, 1.83, .02)], k=.01)
    horn = horn - .008 * np.cos(np.arctan2(G.z - 1.8, G.x - 1.0) * 34)
    return [(trunk, STONE, .06), (leg, STONE, .06), (head, STONE, .05), (ear, STONE, .02), (horn, GOLD, .015), (fang, WHITE, .006), (tongue, RED, .004), (eye, WHITE, .008)]


# ---------- seated animals of the Apadana towers ----------
def mastiff(G):
    M = mirror(G)
    trunk = chain(G, [(-.34, 0, .3, .27), (-.05, 0, .62, .25), (.12, 0, .88, .19)], .85, k=.08)
    leg = chain(M, [(.1, .14, .72, .13), (.2, .15, .4, .075), (.2, .15, .1, .06), (.28, .15, .05, .065)], k=.03)
    hind = join(egg(M, (-.3, .2, .27), (.27, .12, .24)), chain(M, [(-.25, .22, .08, .07), (.05, .22, .055, .06)]), .04)
    neck = bone(G, (.08, 0, .85), (.2, 0, 1.12), .19, .15, .9)
    head = join(egg(G, (.24, 0, 1.2), (.18, .15, .15)), box(G, (.42, 0, 1.15), (.12, .085, .075), .05), .05)
    head = cut(head, box(G, (.45, 0, 1.11), (.12, .12, .006)), .01)
    ear = egg(moved(M, (.17, .14, 1.23), roll=24), (0, 0, 0), (.06, .025, .1))
    collar = np.maximum(np.abs(neck) - .02, np.abs((G.x - .15) * .4 + (G.z - .99) * .92) - .035)
    tail = chain(G, [(-.55, 0, .12, .05), (-.7, .12, .06, .04), (-.62, .3, .05, .03)])
    return [(trunk, STONE, .05), (leg, STONE, .04), (hind, STONE, .04), (neck, STONE, .05), (head, STONE, .03), (ear, STONE, .015), (tail, STONE, .02), (collar, GOLD, .005)]


# name: parts, low corner, high corner, voxel, triangles (near, far)
SHAPES = {
    'guardian_bull': (guardian_bull, (-4.0, -1.05, -.05), (1.6, 1.05, 5.2), .017, (78000, 6500)),
    'guardian_man': (guardian_man, (-4.0, -1.05, -.05), (1.35, 1.05, 5.75), .017, (88000, 7500)),
    'cap_bull': (cap_bull, (-1.95, -.75, -.03), (1.95, .75, 2.12), .015, (15000, 1500)),
    'cap_man': (cap_man, (-1.95, -.75, -.03), (1.95, .75, 2.2), .015, (18000, 1700)),
    'cap_lion': (cap_lion, (-2.05, -.75, -.03), (2.05, .75, 2.12), .015, (15000, 1500)),
    'mastiff': (mastiff, (-.85, -.4, -.02), (.65, .4, 1.42), .01, (12000, 900)),
}


def main(names):
    done = {}
    for name in names or SHAPES:
        fn, lo, hi, step, tris = SHAPES[name]
        s = Shape(fn)
        big = hi[2] - lo[2]
        for m, tag in zip(carve(Grid(lo, hi, step), s.dist, s.paint, tris, far=big * .35), ('', '_far')):
            done[name + tag] = m
        print(name, [len(done[name + t]['f']) for t in ('', '_far')], flush=True)
    return done


if __name__ == '__main__':
    made = main(sys.argv[1:])
    if not sys.argv[1:]:
        write(OUT, made, 'Chronoglobe, CC BY-SA 4.0')
        print(os.path.getsize(OUT) / 1e6, 'MB')
