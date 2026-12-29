#!/usr/bin/env python3
"""The statues, animal capitals and animals of the Persepolis model, sculpted in code.

    python3 -m pip install numpy scikit-image fast-simplification embreex
    python3 tools/places/persepolis/sculptures.py [name ...]     # writes public/places/persepolis/sculptures.glb

Overall sizes follow Schmidt, Persepolis I (1953): guardians 5.05 m high on their pedestals, capitals 3.75 m long
and 2.05 m high. Poses, curls, and crowns follow the surviving carvings as described and shown there (the man-bulls: plates 9 and 11). Every
surface is our own drawing: nothing is scanned or copied from a photograph.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from sculpt import Grid, both, bone, box, carve, chain, curls, cut, egg, join, mirror, moved, near, ridges, turned, write  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'places', 'persepolis', 'sculptures.glb')
LAPIS = (40, 64, 114)  # hair and beards
STONE, BLUE, RED, GOLD, WHITE, BLACK, GREEN = (255, 255, 255), (58, 98, 158), (176, 58, 42), (214, 160, 62), (240, 234, 220), (46, 42, 44), (74, 132, 98)
NIGHT = (36, 45, 64)  # hair and beard of the man-bulls
AZURE, DEEP, TAWNY = (104, 142, 178), (46, 72, 122), (214, 158, 88)  # the painted bulls: a blue body and darker locks
FAR = 9.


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


def over(d, where, colour, lift=.0):
    """Colour for a part of a surface that is already there: no new shape, only paint. where: 0 to 1."""
    return (d + FAR * (where < .5) + .0005, colour, 1e-4, -.02 - lift)


def side(G):  # sideways angle around the animal, for curls that wrap over the body
    return np.arctan2(G.y, .9)


# ---------- the guardians of the gate ----------
def bull_body(G, M):
    """Body, legs and tail of a standing colossal bull; M is the same grid folded at the middle plane."""
    trunk = join(egg(G, (-.22, 0, 2.78), (.92, .80, 1.10)), egg(G, (-1.6, 0, 2.74), (1.9, .73, .84)), .28)
    trunk = join(trunk, egg(G, (-2.72, 0, 2.90), (.90, .77, .92)), .28)
    trunk = join(trunk, bone(G, (-2.95, 0, 3.52), (-.35, 0, 3.58), .24, .32, 1.1), .3)  # the line of the back
    rib = np.mod(G.x + .22 * (G.z - 2.7) ** 2 * 2, .27) - .135
    ribs = .032 * near(np.abs(rib) - .035, .06) * near(np.abs(G.x + 1.42) - .56, .16) * near(np.abs(G.z - 2.72) - .42, .22)
    ring = lambda x, z, r, w: near(np.abs(np.hypot(G.x - x, (G.z - z) * .8) - r) - w, .05)
    flank = .045 * ring(-2.55, 2.35, .92, .035) * near(-1.95 - G.x, .12) + .045 * ring(-2.55, 2.35, .78, .02) * near(-2.0 - G.x, .12)  # fold in front of the thigh
    shoulder = .045 * ring(-.05, 2.62, .74, .035) * near(G.x + .15, .2) + .035 * ring(-.05, 2.62, .60, .02) * near(G.x + .2, .2)
    trunk = trunk - ribs - flank - shoulder

    def hoof(x, z=0.0):
        """Two broad toes, a split between them, and the band of the foot above."""
        h = moved(M, (x, .43, 0), pitch=0)
        toe = lambda y, a: join(box(moved(h, (.07, y, .17), yaw=a, pitch=9), (0, 0, 0), (.30, .145, .15), .075), egg(moved(h, (.07, y, .17)), (.13, 0, -.02), (.21, .13, .15)), .08)
        d = np.minimum(toe(.15, 5), toe(-.15, -5))
        d = np.maximum(d, -G.z)
        band = egg(h, (-.05, 0, .40), (.255, .285, .13))
        claw = join(egg(h, (-.27, .11, .44), (.10, .075, .10)), egg(h, (-.27, -.11, .44), (.10, .075, .10)), .01)
        return join(join(d, band, .03), claw, .03)
    fore = chain(M, [(-.12, .42, 2.85, .56), (-.03, .43, 2.5, .52), (.04, .43, 2.15, .445), (.12, .43, 1.72, .335), (.16, .43, 1.42, .30), (.12, .43, 1.12, .245), (.11, .43, .62, .215), (.14, .43, .40, .25)], k=.16)
    fore = join(fore, box(M, (.24, .43, 1.42), (.19, .23, .23), .13), .05)  # the square knee
    fore = join(fore, hoof(.18), .03)
    hind = chain(M, [(-2.72, .32, 2.85, .68), (-2.66, .36, 2.45, .63), (-2.68, .4, 2.08, .52), (-2.92, .42, 1.72, .375), (-3.20, .42, 1.32, .285), (-3.10, .42, .98, .235), (-3.0, .42, .56, .215), (-2.95, .42, .40, .25)], k=.2)
    hind = join(hind, chain(M, [(-3.14, .42, 1.95, .16), (-3.36, .42, 1.55, .13), (-3.48, .42, 1.36, .12)], k=.05), .06)  # the point of the hock
    hind = join(hind, hoof(-2.9), .03)
    legs = join(fore, hind, .02)
    a = np.arctan2(M.y - .43, G.x - np.where(G.x > -1.5, .12, -3.08))
    shin = near(np.abs(G.z - .82) - .24, .16)  # tendons run down the shin in ridges
    fold = near(np.abs(np.abs(G.z - 1.42) - .24) - .025, .04) * near(.24 - G.x, .12)  # folds over and under the knee
    muscle = near(np.abs(G.z - 2.05) - .34, .25) * near(1.5 - G.z, .1)
    legs = legs - .034 * shin * np.abs(np.cos(a * 3)) ** 2.2 - .03 * fold - .028 * muscle * np.abs(np.cos((G.x - .28 * (G.z - 2)) * 8.5)) ** 3
    tail = chain(G, [(-3.4, .3, 3.35, .15), (-3.70, .34, 2.8, .115), (-3.76, .36, 1.9, .105), (-3.72, .38, 1.35, .14), (-3.68, .38, .85, .21), (-3.66, .38, .42, .12)], k=.05)
    tail = tail - .045 * near(np.abs(G.z - .85) - .45, .06) * curls(np.arctan2(G.y - .38, G.x + 3.68) * .2, G.z, .10)
    return trunk, legs, tail


def body_curls(G, d):
    """Fields of curls with clean edges: the breast, along the back, along the belly and down the back of the thigh."""
    s, w = .125, .025
    y = np.abs(G.y)
    a = np.arctan2(y, G.z - 2.75)
    along_body = near(np.abs(G.x + 1.9) - 1.12, w)
    top, belly = near(a - .56, w) * along_body, near(2.42 - a, w) * near(np.abs(G.x + 1.35) - .72, w)
    r = np.arctan2(G.y, G.x + .55)
    chest = near(np.abs(r) - (.62 + .10 * np.clip(G.z - 2.5, 0, 1)), w) * near(1.98 - G.z, w) * near(G.z - 3.55, .1)
    back = -3.36 + .16 * (G.z - 2.7) ** 2
    haunch = near(np.abs(G.x - back) - .17, w) * near(np.abs(G.z - 2.55) - .62, w)
    lift = np.maximum(np.maximum(top, belly), np.maximum(chest, haunch))
    G.locks = lift
    q = top * curls(G.x, a * .82, s) + belly * curls(G.x, a * .8, s) + chest * curls(r * .98, G.z, s) + haunch * curls(G.z, G.x, s) * (1 - top)
    return d - .022 * lift - .055 * np.clip(q, 0, 1)


def neck_curls(G, d, top=4.6):
    r = np.arctan2(G.y, G.x + .30 - .55 * np.clip(G.z - 3.5, 0, 1.2))
    m = near(3.52 - G.z, .03) * near(G.z - top, .05) * near(np.abs(r) - 1.72, .03)
    G.locks = np.maximum(getattr(G, 'locks', 0), m)
    return d - .022 * m - .055 * m * curls(r * .66, G.z, .125)


def guardian_bull(G):
    """The heads of the bulls are lost or broken; this one follows the bull heads that survive on capitals and at other doors."""
    M = mirror(G)
    trunk, legs, tail = bull_body(G, M)
    neck = bone(G, (-.42, 0, 3.22), (.22, 0, 4.36), .80, .47, .80)
    neck = join(neck, egg(G, (.30, 0, 2.95), (.44, .52, .86)), .2)
    trunk = neck_curls(G, body_curls(G, join(trunk, neck, .2)), 4.52)
    H = moved(M, (.50, 0, 4.50), pitch=-47)
    skull = join(egg(H, (0, 0, .0), (.38, .345, .37)), box(H, (.06, 0, .19), (.36, .25, .13), .10), .1)
    jaw = bone(H, (-.02, 0, -.16), (.72, 0, -.10), .30, .17, .92)
    head = join(skull, jaw, .1)
    head = join(head, box(moved(H, (.46, 0, .15), pitch=-5), (0, 0, 0), (.46, .145, .125), .08), .10)  # the long flat nose
    head = join(head, egg(H, (.06, .22, -.20), (.27, .13, .24)), .06)  # jaw muscle
    muzzle = join(box(H, (.90, 0, .02), (.17, .225, .185), .125), egg(H, (.84, 0, -.17), (.17, .15, .10)), .05)
    muzzle = join(muzzle, egg(H, (.98, .115, .09), (.10, .10, .085)), .04)
    head = join(head, muzzle, .07)
    head = join(head, chain(H, [(-.02, .27, .20, .06), (.16, .325, .245, .075), (.33, .26, .19, .05)], k=.05), .06)  # brow
    head = join(head, chain(H, [(.32, .26, .02, .035), (.52, .20, .05, .03), (.72, .17, .10, .02)], k=.02), .09)  # cheek bone
    for x, r in ((.40, .02), (.47, .018), (.54, .016)):  # folds across the nose
        head = join(head, chain(H, [(x + .05, 0, .275 - .1 * (x - .4), r), (x, .10, .262 - .1 * (x - .4), r), (x - .07, .19, .16, r)], k=.01), .018)
    head = cut(head, egg(moved(H, (1.055, .125, .075), yaw=-30, pitch=30), (0, 0, 0), (.075, .05, .036)), .015)
    head = cut(head, box(moved(H, (.90, 0, -.085), pitch=7), (0, 0, 0), (.26, .5, .011), 0), .02)  # the mouth is straight
    head = cut(head, egg(H, (.17, .345, .115), (.135, .07, .085)), .02)
    lid = np.maximum(egg(H, (.17, .315, .115), (.135, .075, .092)), -egg(H, (.17, .345, .110), (.112, .09, .062)))
    head = join(head, lid, .006)
    fore = near(np.abs(H.x + .06) - .27, .03) * near(np.abs(G.y) - .20, .03) * near(.1 - H.z, .03)
    head = head - .02 * fore - .045 * fore * curls(G.y, H.x, .105)
    cheek = near(np.abs(H.x + .20) - .13, .03) * near(H.z - .06, .03)
    head = head - .04 * cheek * curls(H.z, H.x, .11)
    eye = egg(H, (.17, .310, .110), (.110, .062, .062))
    pupil = egg(H, (.185, .350, .108), (.040, .032, .040))
    e = moved(M, (.36, .52, 4.52), yaw=74, pitch=-14)
    ear = join(cut(egg(e, (0, 0, 0), (.30, .085, .13)), egg(e, (.05, .055, 0), (.22, .05, .075)), .015), bone(M, (.34, .28, 4.56), (.36, .42, 4.54), .08, .07), .04)
    horn = chain(M, [(.30, .20, 4.80, .135), (.34, .42, 4.84, .125), (.50, .60, 4.90, .10), (.74, .62, 5.02, .07), (.90, .54, 5.14, .025)], k=.03)
    locks = over(trunk, G.locks, DEEP)
    hooves = over(legs, G.z < .30, GOLD)
    front = over(head, np.maximum(fore, cheek), DEEP)
    nose = over(head, near(.86 - H.x, .01), (96, 78, 74))
    inner = over(ear, (e.y > .02) * (np.abs(e.z) < .085) * (np.abs(e.x) < .24), RED, .01)
    band = np.abs(np.hypot(G.x + .32, G.z - 4.86) - 1.34)
    belt = over(trunk, (band < .075) * (G.x > -.7) * (G.z > 3.2), RED, .01)
    studs = over(trunk, (np.hypot(band, (np.mod(np.arctan2(G.y, G.x + .3) * .95, .13) - .065)) < .042) * (G.x > -.7) * (G.z > 3.2), GOLD, .02)
    return [(trunk, (222, 206, 180), .1), (legs, (222, 206, 180), .1), (tail, DEEP, .05), (head, (222, 206, 180), .05), (ear, (222, 206, 180), .04), (horn, GOLD, .03), (eye, WHITE, .008), (pupil, BLACK, .003), locks, hooves, front, nose, inner, belt, studs]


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
    eye = egg(m, (.248, .105, .035), (.045, .058, .034))
    pupil = egg(m, (.288, .100, .034), (.016, .021, .023))
    for z, up in ((.066, 1), (.006, -1)):  # heavy lids, as on every Achaemenid face
        face = join(face, chain(m, [(.285, .045, .035 + .012 * up, .010), (.293, .10, z, .013), (.262, .165, .035 + .010 * up, .010)], k=.008), .006)
    face = join(face, egg(m, (.315, .036, -.052), (.03, .026, .026)), .015)  # nostrils
    lip = join(egg(g, (.285, 0, -.155), (.04, .07, .016)), egg(g, (.28, 0, -.18), (.04, .055, .017)), .008)
    ear = egg(m, (-.02, .262, -.01), (.05, .03, .08))
    beard = box(g, (.17, 0, -.47), (.135, .2, .31), .09)
    beard = join(beard, egg(m, (.15, .16, -.17), (.15, .075, .14)), .06)
    beard = join(beard, chain(m, [(.31, .02, -.125, .028), (.29, .1, -.14, .028), (.24, .17, -.2, .03)]), .015)
    beard = beard - .02 * curls(np.arctan2(g.y, g.x + .05) * .3, g.z, .075) * near(g.z + .2, .02)
    hair = egg(m, (-.13, .25, -.23), (.17, .13, .19))
    hair = join(hair, egg(g, (-.17, 0, -.05), (.21, .28, .3)), .05)
    hair = hair - .022 * curls(np.arctan2(g.y, g.x) * .3, g.z, .08)
    parts = [(face, (222, 178, 142), .02), (brow, BLACK, .008), (eye, WHITE, .004), (pupil, BLACK, .002), (lip, (170, 84, 70), .006), (ear, (222, 178, 142), .01), (hair, LAPIS, .015), (beard, LAPIS, .015)]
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


def squat(G, k):  # the same shape, k times as high
    g = moved(G)
    g.z = g.z / k
    return g


def great_wing(G, M, y0):
    """The wide wing on the passage wall. It leaves the shoulder, runs back and sweeps up to a tip level with the crown; the feathers fan out behind."""
    t, s = along(G.x, G.z, [(-.34, 3.60), (-.80, 3.66), (-1.26, 3.98), (-1.52, 4.56), (-1.40, 5.22)], 90)
    W = np.interp(t, [0, .25, .5, .75, .92, 1], [1.42, 1.40, 1.34, 1.10, .74, .42]).astype(np.float32)
    w = s / W
    u = t * 23 - 3.4 * np.clip(w, 0, 1) ** 1.4 * (1 - .45 * t)  # each feather leans toward the tip
    c = np.abs(np.mod(u, 1) - .5)  # 0 on the quill, .5 between two feathers
    end = 1.0 - .075 * (2 * c) ** 2
    edge = np.maximum(np.maximum(-s, (w - end) * W), np.maximum((.004 - t) * 3, (t - .992 + .05 * (2 * np.abs(np.mod(w * 5, 1) - .5)) ** 2) * 2.4))
    vane = np.clip(1 - (2 * c) ** 3, 0, 1)
    quill = near(c - .035, .03)
    rows = [near(w - .30, .012), near(.30 - w, .012) * near(w - .60, .012), near(.60 - w, .012)]
    q = w / .062
    scale = np.clip(1 - np.hypot(np.mod(t * 30 + .5 * np.mod(np.floor(q), 2), 1) - .5, (np.mod(q, 1) - .35) * .8) * 1.7, 0, 1)
    h = rows[0] * (.085 + .035 * scale) + rows[1] * (.055 + .034 * vane) + rows[2] * (.018 + .042 * vane) + .012 * quill * (w > .3)
    h = h + .045 * near(s - .055, .03)  # the rounded front edge
    edge = np.maximum(edge, G.x + .34)  # nothing in front of the shoulder
    return both(edge * .75, np.abs(M.y - y0) - .03 - h), t, w, u, h * near(edge, .03)


def great_head(G, M, at, s):
    """Head of a man-bull: a tall drum crown with horns, a bunch of curls behind each ear and a long square beard. at: centre of the skull."""
    P = [(d, (232, 206, 146) if c == WHITE else c, k) for d, c, k in man_head(G, M, at, s, 0)[:6]]  # face, brows, eyes, lips, ears; hair, beard and crown are larger here
    z0, x0 = at[2], at[0]
    a = np.arctan2(G.y, G.x - x0)
    # hair: waves drawn back from the brow, then a heavy bunch of curls on the shoulder
    wave = chain(M, [(x0 + .10, .40, z0 + .16, .10), (x0 - .10, .42, z0 + .02, .17), (x0 - .22, .43, z0 - .20, .22)], k=.08)
    wave = join(wave, egg(G, (x0 - .22, 0, z0 - .06), (.36, .46, .46)), .1) - .020 * ridges(G.z - .35 * (G.x - x0), .062, .8)
    bunch = join(egg(M, (x0 - .26, .44, z0 - .52), (.30, .24, .33)), egg(G, (x0 - .34, 0, z0 - .46), (.30, .50, .40)), .08)
    bunch = bunch - .050 * curls(np.arctan2(M.y - .1, G.x - x0 + .26) * .40, G.z, .105)
    # beard: a slab with a square end; bands of snail curls between bands of long wavy locks
    front = .035 * (1 - (G.y / .36) ** 2)
    slab = box(G, (x0 + .30, 0, z0 - 1.06), (.235, .345, .74), .07) - front
    slab = join(slab, egg(M, (x0 + .22, .25, z0 - .33), (.25, .16, .24)), .07)
    d = z0 - .28 - G.z  # down from the lip
    lock = np.zeros(np.shape(d), np.float32)
    for lo, hi in ((.0, .32), (.74, .96), (1.32, 1.60)):
        lock = np.maximum(lock, near(lo - d, .015) * near(d - hi, .015))
    round_ = np.where(np.abs(G.y) > .30, G.x * 1.0 + .3, G.y)
    slab = slab - .050 * lock * curls(round_, G.z, .098) - .022 * (1 - lock) * near(-d, .02) * ridges(round_ + .012 * np.sin(G.z * 42), .058, .7)
    lipbeard = chain(M, [(x0 + .315 * s, .02 * s, z0 - .125 * s, .032 * s), (x0 + .295 * s, .10 * s, z0 - .145 * s, .032 * s), (x0 + .24 * s, .175 * s, z0 - .22 * s, .034 * s)]) - .008 * ridges(M.y + G.z * .5, .035)
    # crown: a smooth drum that widens upward, a rolled band below, a row of rosettes and a fringe of feathers above
    b, H = z0 + .15 * s, .86
    k = (G.z - b) / H
    hat = turned(moved(G, (x0 - .02, 0, 0)), [(b, .475), (b + .05, .50), (b + .13, .50), (b + .15, .465), (b + .55, .475), (b + .60, .515), (b + H, .565)], sx=1.04, sy=.96)
    fan = near(.70 - k, .015)
    hat = hat - .022 * fan * ridges(a, 2 * np.pi / 40, .6) - .012 * near(np.abs(G.z - b - .09) - .04, .01) * (.5 + .5 * np.cos(a * 34))
    z1 = b + .47
    ros = np.hypot(np.mod(a, 2 * np.pi / 22) * .49 - .07, G.z - z1)
    hat = hat - .016 * near(ros - .055, .012) * (.65 + .35 * np.cos(8 * np.arctan2(G.z - z1, np.mod(a, 2 * np.pi / 22) * .49 - .07)))
    horn = None
    for i in range(3):  # three pairs, one over the other, their tips turned up at the middle of the brow
        q = b + .17 + i * .085
        c = [(x0 - .02 + 1.04 * .485 * np.cos(g), .96 * .485 * np.sin(g), q + l, r) for g, l, r in ((2.1, .02, .030), (1.7, 0, .044), (1.25, -.012, .046), (.85, -.008, .042), (.5, .010, .034), (.24, .045, .026), (.10, .095, .012))]
        e = chain(M, c, k=.012)
        horn = e if horn is None else np.minimum(horn, e)
    sash = over(hat, near(np.abs(G.z - b - .09) - .045, .005), RED)
    rosette = over(hat, near(ros - .055, .005), GOLD, .01)
    plume = [over(hat, fan * (np.mod(np.floor(np.mod(a, 2 * np.pi) / (2 * np.pi / 40)), 2) == i), c) for i, c in ((0, DEEP), (1, (170, 72, 52)))]
    return P + [(wave, NIGHT, .02), (bunch, NIGHT, .02), (slab, NIGHT, .03), (lipbeard, NIGHT, .012), (hat, AZURE, .01), (horn, GOLD, .008), sash, rosette] + plume


def guardian_man(G):
    """Proportions after Schmidt, Persepolis I, plates 9 and 11: back at 0.56 of the full height, end of the beard at 0.5, wing tip level with the crown."""
    K = .845
    g = squat(G, K)
    trunk, legs, tail = bull_body(g, mirror(g))
    M = mirror(G)
    trunk = trunk - .030 * near(np.abs(np.abs(G.z - 2.0) - .20) - .012, .02) * near(G.x + .2, .1)
    s, y = .118, np.abs(G.y)
    a = np.arctan2(y, g.z - 2.75)
    top = near(a - .60, .025) * near(np.abs(G.x + 2.25) - .95, .025)  # the cloth of curls on the back
    belly = near(2.35 - a, .025) * near(np.abs(G.x + 1.45) - .85, .025)
    haunch = near(np.abs(G.x + 3.36 - .16 * (g.z - 2.7) ** 2) - .17, .025) * near(np.abs(g.z - 2.5) - .62, .025)
    breast = bone(G, (-.20, 0, 2.70), (.22, 0, 3.75), .74, .44, .92)
    trunk = join(trunk, breast, .22)
    r = np.arctan2(G.y, G.x + .55)
    apron = near(np.abs(r) - .40, .02) * near(1.72 - G.z, .02) * near(G.z - 3.0, .05)
    G.locks = np.maximum(np.maximum(top, belly), np.maximum(haunch, apron))
    w, t, across, u, h = great_wing(G, M, .60)
    trunk = trunk - .020 * G.locks - .052 * np.clip(top * curls(G.x, a * .82, s) + belly * curls(G.x, a * .8, s) + haunch * curls(G.z, G.x, s) * (1 - top) + apron * curls(r * .98, G.z, s), 0, 1) - .55 * h * (y > .3)
    head = great_head(G, M, (.44, 0, 4.42), 1.5)
    n = np.floor(u) % 3
    on = (t > .006) * (across > 0) * (across < 1.02) * (np.abs(M.y) > .5)
    long, mid = on * (across > .60), on * (across > .30) * (across <= .60)
    skinned = np.minimum(w, trunk)  # the lower feathers lie over the shoulder and the ribs
    plumes = [over(skinned, long * (n == k), c, .005) for k, c in ((0, DEEP), (1, (158, 68, 50)), (2, (82, 118, 90)))] + [over(skinned, mid * (n == k), c, .005) for k, c in ((0, (190, 156, 92)), (1, DEEP), (2, (158, 68, 50)))] + [over(skinned, on * (across <= .30), (172, 138, 88), .004)]
    skin = (222, 206, 180)
    return [(trunk, skin, .1), (legs * K, skin, .1), (tail * K, NIGHT, .05), (w, (172, 138, 88), .03)] + head + [over(trunk, G.locks, NIGHT), over(legs * K, G.z < .26, GOLD)] + plumes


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
    ring = np.abs(np.hypot(G.x - .72, (G.z - 1.62) * 1.0) - .60)
    collar = (ring < .062) * (G.x > .60) * (G.z < 1.62)
    stud = np.hypot(ring, np.mod(np.arctan2(G.y, G.x - .62) * .42, .11) - .055) < .036
    pupil = egg(H, (.115, .212, .065), (.026, .022, .026))
    return [(trunk, AZURE, .06), (leg, AZURE, .06), (head, AZURE, .05), (ear, AZURE, .03), (horn, GOLD, .02), (eye, (222, 150, 60), .008), (pupil, BLACK, .004),
            over(trunk, near(1.74 - G.z, .02) * near(np.abs(G.y) - .13, .02) * near(1.12 - G.x, .05), DEEP), over(trunk, ruff * (np.abs(G.z - .98) < .3), DEEP), over(head, near(1.70 - G.z, .02) * near(np.abs(G.y) - .17, .02) * near(1.22 - G.x, .04), DEEP),
            over(trunk, collar, RED, .01), over(trunk, collar * stud, GOLD, .02), over(leg, (M.x < 1.17) * (G.z < .24), GOLD, .01), over(trunk, (band < .07) * (np.abs(G.y) > .3) * (G.z < .75), GOLD, .005), over(ear, G.x > 1.15, RED, .01), over(head, H.x > .47, (92, 84, 104), .0)]


@twin
def cap_man(G, M):
    trunk, leg = cap_body(G, M)
    trunk = join(trunk, bone(G, (.95, 0, .85), (1.05, 0, 1.35), .5, .3, .85), .1)
    trunk = trunk - .03 * near(np.abs(G.z - .85) - .4, .05) * near(1.2 - G.x, .06) * near(np.abs(G.y) - .32, .05) * curls(G.y, G.z, .095)
    chest = near(np.abs(G.z - .85) - .4, .05) * near(1.2 - G.x, .06) * near(np.abs(G.y) - .32, .05)
    return [(trunk, AZURE, .06), (leg, AZURE, .06)] + man_head(G, M, (1.24, 0, 1.5), .8, .5) + [over(trunk, chest, DEEP), over(leg, (M.x < 1.17) * (G.z < .24), GOLD, .01)]


@twin
def cap_lion(G, M):  # the horned lion of the east portico, seen from afar and while the fine one loads (tools/places/film/capitals.py, 3.56 m long, its back at 1.035 m)
    W, WM = moved(G), moved(M)
    G, M = moved(G), moved(M)
    G.x, M.x = G.x * 1.09, M.x * 1.09
    trunk = join(box(G, (0, 0, .5175), (1.14, .46, .5175), .2), egg(G, (1.05, 0, .66), (.44, .46, .60)), .08)
    leg = chain(WM, [(.40, .40, .238, .20), (.85, .42, .215, .165), (1.26, .45, .18, .14)], k=.05)
    leg = join(leg, egg(WM, (1.36, .43, .13), (.18, .24, .125)), .04) - .015 * near(1.38 - W.x, .04) * np.cos((WM.y - .40) * 44)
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
    return [(trunk, TAWNY, .06), (leg, TAWNY, .06), (head, TAWNY, .05), (ear, TAWNY, .02), (horn, GOLD, .015), (fang, WHITE, .006), (tongue, RED, .004), (eye, WHITE, .008), over(trunk, lock, DEEP), over(leg, (W.x > 1.47) * (G.z < .11), GOLD, .01)]


# ---------- after the fire: capitals broken at the saddle or the neck ----------
def broken(fn, at, cuts, **turn):
    """One forepart of a capital, broken off along rough planes. cuts: (nx, ny, nz, distance) in the capital's own frame; the part beyond is gone."""
    def parts(G):
        g = moved(G, at, **turn)
        rough = .05 * np.sin(g.y * 5 + g.z * 3.1 + 1.7 * np.sin(g.z * 4)) + .03 * np.abs(np.sin(g.z * 6.3 - g.y * 8.7 + 2 * np.sin(g.y * 5 + g.x))) + .006 * np.sin(g.y * 53 + g.x * 23) * np.sin(g.z * 47)
        gone = np.maximum.reduce([g.x * a + g.y * b + g.z * c - d for a, b, c, d in cuts]) + rough
        P = [(np.maximum(p[0], gone), *p[1:]) for p in fn(g)]
        return P + [(np.maximum(P[0][0], np.abs(gone) - .035), (222, 219, 210), 1e-4, -.09)]  # the fresh break shows bare stone
    return parts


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


# ---------- animals led and kept: horse, two-humped camel, humped bull, ram, duck, dove ----------
BAY, DUN, SAND, RUST, WOOL, FACE, GREY, SLATE, HOOF, LEATHER = (122, 74, 44), (166, 126, 84), (178, 138, 92), (138, 84, 52), (206, 190, 160), (92, 70, 54), (128, 122, 116), (92, 100, 116), (48, 42, 38), (112, 44, 36)


def four(M, fore, hind, y, r):
    """Fore and hind legs: x of shoulder and hip, height of the belly line, and thickness."""
    (xs, zs), (xh, zh) = fore, hind
    a = chain(M, [(xs, y, zs, r * 2.0), (xs + .02, y, zs * .56, r * 1.0), (xs + .02, y, zs * .50, r * 1.08), (xs, y, zs * .17, r * .62), (xs + .02, y, zs * .11, r * .8), (xs + .06, y, .05, r * .72)], k=.04)
    b = chain(M, [(xh, y, zh, r * 2.7), (xh + .08, y, zh * .68, r * 1.7), (xh - .13, y, zh * .47, r * .95), (xh - .10, y, zh * .17, r * .66), (xh - .06, y, zh * .11, r * .84), (xh - .02, y, .05, r * .74)], k=.05)
    hoof = np.minimum(turned(moved(M, (xs + .07, y, 0)), [(0, r * 1.25), (.09, r * .95)]), turned(moved(M, (xh - .01, y, 0)), [(0, r * 1.25), (.09, r * .95)]))
    return a, b, hoof


def shorter(G, k):  # the same animal, k times as long
    g = moved(G)
    g.x = g.x / k
    return g


def horse(G):
    G = shorter(G, .9)
    M = mirror(G)
    trunk = join(egg(G, (.38, 0, 1.12), (.42, .27, .36)), egg(G, (-.12, 0, 1.12), (.62, .29, .33)), .12)
    trunk = join(trunk, egg(G, (-.56, 0, 1.18), (.40, .29, .34)), .12)
    a, b, hoof = four(M, (.46, .98), (-.62, 1.05), .16, .062)
    neck = chain(G, [(.5, 0, 1.24, .25), (.78, 0, 1.56, .175), (.95, 0, 1.80, .125)], .62, k=.08)
    head = chain(G, [(.94, 0, 1.84, .135), (1.12, 0, 1.70, .118), (1.36, 0, 1.47, .072)], .74, k=.05)
    head = join(head, egg(G, (1.40, 0, 1.45), (.075, .062, .07)), .03)
    ear = egg(moved(M, (.93, .065, 2.0), pitch=20), (0, 0, 0), (.028, .022, .085))
    eye = egg(M, (1.09, .088, 1.79), (.026, .014, .02))
    mane = chain(G, [(.44, 0, 1.50, .05), (.66, 0, 1.74, .055), (.86, 0, 1.97, .05), (1.02, 0, 1.96, .035)], .5) - .012 * ridges(G.x + G.z, .05)
    tail = chain(G, [(-.92, 0, 1.36, .05), (-1.06, 0, 1.18, .07), (-1.10, 0, .85, .085), (-1.07, 0, .52, .04)]) - .008 * ridges(G.y + G.x * .3, .03)
    band = lambda d, c, n, w: np.maximum(np.abs(d) - .012, np.abs((G.x - c[0]) * n[0] + (G.z - c[1]) * n[1]) - w)
    strap = np.minimum(band(head, (1.26, 1.57), (.76, -.65), .014), band(head, (1.04, 1.77), (.76, -.65), .014))
    chest = band(join(trunk, neck, .1), (.62, 1.22), (.85, -.52), .03)
    cloth = np.maximum(np.maximum(np.abs(trunk) - .016, np.abs(G.x + .1) - .30), .98 - G.z)
    fringe = np.maximum(cloth, G.z - 1.03)
    return [(trunk, BAY, .06), (a, BAY, .07), (b, BAY, .09), (hoof, HOOF, .015), (neck, BAY, .12), (head, BAY, .05), (ear, BAY, .02), (eye, BLACK, .004), (mane, BLACK, .01), (tail, BLACK, .03), (strap, GOLD, .003), (chest, RED, .004), (cloth, RED, .004), (fringe, BLUE, .003, -.002)]


def camel(G):
    M = mirror(G)
    trunk = join(egg(G, (.35, 0, 1.42), (.55, .34, .42)), egg(G, (-.45, 0, 1.44), (.62, .34, .38)), .16)
    hump = join(egg(moved(G, (.30, 0, 1.92), pitch=-8), (0, 0, 0), (.24, .17, .33)), egg(moved(G, (-.48, 0, 1.92), pitch=8), (0, 0, 0), (.25, .17, .32)), .04) - .012 * ridges(G.x + G.y, .05)
    a, b, hoof = four(M, (.62, 1.28), (-.82, 1.32), .17, .072)
    neck = chain(G, [(.72, 0, 1.45, .24), (1.02, 0, 1.22, .17), (1.32, 0, 1.36, .13), (1.48, 0, 1.75, .115), (1.55, 0, 2.05, .10)], .8, k=.08)
    head = chain(G, [(1.52, 0, 2.13, .115), (1.70, 0, 2.13, .10), (1.92, 0, 2.03, .07)], .8, k=.05)
    ear = egg(M, (1.47, .09, 2.22), (.03, .022, .05))
    eye = egg(M, (1.68, .078, 2.17), (.024, .014, .018))
    wool = chain(G, [(.86, 0, 1.12, .11), (1.10, 0, 1.03, .10), (1.36, 0, 1.18, .08), (1.44, 0, 1.45, .06)], .7) - .016 * ridges(G.x * 1.3 + G.y, .05)
    tail = chain(G, [(-1.02, 0, 1.5, .045), (-1.12, 0, 1.2, .035), (-1.1, 0, .9, .05)])
    rope = np.maximum(np.abs(head) - .012, np.abs((G.x - 1.78) * .95 - (G.z - 2.1) * .3) - .014)
    cloth = np.maximum(np.maximum(np.abs(join(trunk, hump, .08)) - .02, np.abs(G.x + .09) - .17), 1.36 - G.z)
    return [(trunk, SAND, .06), (hump, RUST, .10), (a, SAND, .08), (b, SAND, .10), (hoof, HOOF, .02), (neck, SAND, .12), (head, SAND, .05), (ear, SAND, .02), (eye, BLACK, .004), (wool, RUST, .04), (tail, RUST, .03), (rope, RED, .003), (cloth, BLUE, .004)]


def humped_bull(G):
    G = shorter(G, .94)
    M = mirror(G)
    trunk = join(egg(G, (.34, 0, 1.0), (.48, .32, .40)), egg(G, (-.22, 0, 1.0), (.68, .32, .37)), .14)
    trunk = join(trunk, egg(G, (-.66, 0, 1.06), (.36, .29, .34)), .12)
    hump = egg(moved(G, (.36, 0, 1.46), pitch=-10), (0, 0, 0), (.21, .13, .20))
    a, b, hoof = four(M, (.46, .86), (-.70, .94), .17, .07)
    neck = chain(G, [(.56, 0, 1.16, .27), (.86, 0, 1.28, .19), (1.0, 0, 1.36, .16)], .7, k=.08)
    lap = chain(G, [(.62, 0, .78, .13), (.82, 0, .82, .11), (1.0, 0, 1.06, .07)], .32)
    head = chain(G, [(1.0, 0, 1.40, .15), (1.16, 0, 1.24, .125), (1.32, 0, 1.06, .085)], .8, k=.05)
    muzzle = egg(G, (1.35, 0, 1.04), (.075, .08, .065))
    horn = chain(M, [(1.0, .09, 1.52, .042), (1.0, .22, 1.60, .036), (1.05, .28, 1.74, .026), (1.09, .26, 1.86, .010)])
    ear = egg(moved(M, (.98, .20, 1.44), roll=-20), (0, 0, 0), (.04, .10, .035))
    eye = egg(M, (1.13, .108, 1.35), (.026, .014, .02))
    tail = chain(G, [(-1.0, 0, 1.26, .035), (-1.08, 0, .95, .026), (-1.06, 0, .55, .05), (-1.06, 0, .42, .02)])
    rope = np.maximum(np.abs(head) - .013, np.abs((G.x - 1.22) * .75 - (G.z - 1.18) * .66) - .013)
    return [(trunk, GREY, .06), (hump, GREY, .08), (a, GREY, .08), (b, GREY, .10), (hoof, HOOF, .02), (neck, GREY, .12), (lap, GREY, .08), (head, GREY, .06), (muzzle, HOOF, .02), (horn, HOOF, .012), (ear, GREY, .02), (eye, BLACK, .004), (tail, HOOF, .02), (rope, RED, .003)]


def ram(G):
    M = mirror(G)
    trunk = join(egg(G, (.18, 0, .60), (.32, .22, .25)), egg(G, (-.20, 0, .60), (.36, .23, .25)), .1)
    trunk = trunk - .016 * curls(G.x + G.y * .6, G.z + G.y * .3, .07)
    a, b, hoof = four(M, (.24, .46), (-.32, .50), .11, .034)
    neck = chain(G, [(.32, 0, .70, .16), (.46, 0, .86, .115)], .85) - .012 * curls(G.x, G.z, .06)
    head = chain(G, [(.48, 0, .93, .085), (.60, 0, .86, .07), (.69, 0, .78, .045)], .8, k=.03)
    t = np.linspace(0, 1, 11)
    horn = chain(M, [(.44 - .10 * np.sin(q * 5.0) - .02, .07 + .10 * q, .95 + .085 * np.cos(q * 5.0) - .045, .034 * (1 - .75 * q) + .004) for q in t])
    ear = egg(moved(M, (.45, .11, .88), roll=-30), (0, 0, 0), (.022, .05, .016))
    eye = egg(M, (.575, .058, .905), (.014, .008, .011))
    tail = chain(G, [(-.52, 0, .66, .06), (-.58, 0, .50, .07), (-.58, 0, .34, .04)]) - .008 * curls(G.y, G.z, .05)
    return [(trunk, WOOL, .03), (a, FACE, .04), (b, FACE, .04), (hoof, HOOF, .008), (neck, WOOL, .06), (head, FACE, .025), (horn, DUN, .006), (ear, FACE, .01), (eye, BLACK, .003), (tail, WOOL, .03)]


def duck(G):  # a mallard drake, afloat: its foot is the water line
    M = mirror(G)
    body = join(egg(G, (0, 0, .045), (.20, .095, .085)), egg(G, (.10, 0, .05), (.11, .085, .08)), .03)
    wing = egg(moved(M, (-.04, .062, .075), pitch=-6), (0, 0, 0), (.155, .04, .058)) - .002 * ridges(G.x + G.z, .022)
    tail = egg(moved(G, (-.21, 0, .085), pitch=-24), (0, 0, 0), (.07, .045, .014))
    neck = chain(G, [(.14, 0, .07, .04), (.165, 0, .15, .027), (.175, 0, .19, .03)])
    head = egg(G, (.19, 0, .205), (.046, .035, .036))
    bill = egg(G, (.25, 0, .195), (.034, .017, .009))
    ring = np.maximum(np.abs(neck) - .003, np.abs(G.z - .135) - .006)
    return [(body, GREY, .01), (wing, FACE, .008), (tail, BLACK, .01), (neck, (38, 74, 52), .02), (head, (38, 74, 52), .012), (bill, (196, 164, 52), .004), (ring, WHITE, .001), (egg(M, (.21, .031, .213), (.005, .004, .005)), BLACK, .001)]


def dove(G):  # rock dove, standing
    M = mirror(G)
    body = join(egg(moved(G, (0, 0, .105), pitch=18), (0, 0, 0), (.105, .052, .055)), egg(G, (.055, 0, .125), (.048, .046, .05)), .02)
    wing = egg(moved(M, (-.03, .04, .108), pitch=16), (0, 0, 0), (.10, .018, .036))
    tail = egg(moved(G, (-.13, 0, .065), pitch=18), (0, 0, 0), (.065, .026, .007))
    neck = chain(G, [(.07, 0, .14, .032), (.088, 0, .18, .022)])
    head = egg(G, (.096, 0, .197), (.025, .019, .020))
    bill = egg(G, (.125, 0, .192), (.013, .005, .005))
    leg = chain(M, [(.0, .02, .07, .007), (.005, .02, .006, .004), (.03, .02, .004, .003)])
    bar = np.maximum(np.abs(wing) - .001, np.abs(G.x + .075 + .3 * (G.z - .1)) - .006)
    return [(body, SLATE, .01), (wing, GREY, .006), (tail, SLATE, .01), (neck, (72, 112, 98), .012), (head, SLATE, .008), (bill, HOOF, .002), (leg, (178, 78, 70), .003), (bar, BLACK, .001)]


# name: parts, low corner, high corner, voxel, triangles (near, far)
SHAPES = {
    'guardian_bull': (guardian_bull, (-4.0, -1.15, -.05), (1.6, 1.15, 5.25), .0155, (92000, 6500)),
    'guardian_man': (guardian_man, (-4.0, -1.15, -.05), (1.35, 1.15, 5.65), .0135, (120000, 7500)),
    'cap_bull': (cap_bull, (-1.95, -.75, -.03), (1.95, .75, 2.12), .015, (15000, 1500)),
    'cap_man': (cap_man, (-1.95, -.75, -.03), (1.95, .75, 2.2), .015, (18000, 1700)),
    'cap_lion': (cap_lion, (-2.05, -.75, -.03), (2.05, .75, 2.12), .015, (15000, 1500)),
    'fallen_bull': (broken(cap_bull, (-.8, .9, .33), [(-1, 0, .25, -.12), (.55, 1, .8, 2.75)], roll=82, pitch=6), (-1.1, -1.75, -.03), (1.5, 1.3, 1.25), .015, (11000, 1100)),
    'fallen_lion': (broken(cap_lion, (-1.0, 1.35, .28), [(-.8, 0, -.6, -1.35), (0, 0, -1, -.82)], roll=84, pitch=4), (-.75, -1.0, -.03), (1.25, 1.1, 1.25), .012, (9000, 900)),
    'broken_bull': (broken(cap_bull, (0, 0, 0), [(-1, 0, .3, .35), (.2, .5, 1, 2.02)]), (-1.95, -.75, -.03), (1.95, .75, 2.12), .015, (12000, 1300)),
    'mastiff': (mastiff, (-.85, -.4, -.02), (.65, .4, 1.42), .01, (12000, 900)),
    'horse': (horse, (-1.25, -.4, -.01), (1.55, .4, 2.15), .009, (9000, 700)),
    'camel': (camel, (-1.3, -.45, -.01), (2.05, .45, 2.35), .010, (9000, 700)),
    'bull': (humped_bull, (-1.2, -.45, -.01), (1.5, .45, 1.95), .009, (9000, 700)),
    'ram': (ram, (-.7, -.33, -.01), (.8, .33, 1.15), .006, (7000, 450)),
    'duck': (duck, (-.3, -.14, -.05), (.31, .14, .27), .0028, (2200, 160)),
    'dove': (dove, (-.22, -.09, -.004), (.16, .09, .24), .0019, (1600, 120)),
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
