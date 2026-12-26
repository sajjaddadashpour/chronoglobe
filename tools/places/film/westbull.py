"""The bull of the west door of the Gate of All Lands, sculpted for close-up pictures: no wings, no human head.

x forward (out of the gate), y left, z up from the top of the pedestal; metres. The jamb's outer face is at x = -.30 and its passage face at y = .50.
Pose and overall size follow guardian_bull in persepolis/sculptures.py (5.05 m high, Schmidt, Persepolis I, pp. 65-68, plates 9-11).
Where the curls lie was read by eye from open photographs, listed in docs/film-light.md; no photograph is copied into the shape.
The head is a reconstruction: on both originals the face, the horns and the ears are gone.
"""
import os
import sys

import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fine
from manbull import along, curve, snails
from sculpt import bone, box, chain, cut, egg, join, mirror, moved, near, ridges

F = np.float32
S = .112      # one curl


def strip(x, z, pts, rows, s=S, taper=None):
    """A band of curls along a curve in the side view. Returns relief and where it is. The curve is the band's upper edge."""
    p = np.array(pts, float)
    length = float(np.hypot(*np.diff(p, axis=0).T).sum())
    t, d = along(x, z, pts, n=70, soft=.06)
    n = max(1, round(length / s))
    wide = rows * s if taper is None else np.interp(t, np.linspace(0, 1, len(taper)), taper).astype(F) * s
    on = near(np.abs(d - wide / 2) - wide / 2, .014) * near(np.abs(t - .5) - .497, .006)
    return snails(t * n * s, d, s, .046), on, t, d, wide


def legs(G, M):
    def foot(x, y):
        """A cloven hoof, the pastern band above it and the two dew claws behind."""
        g = moved(M, (x, y, 0))
        h = box(moved(g, (.12, 0, .19), pitch=13), (0, 0, 0), (.31, .235, .235), .15)
        h = cut(h, box(g, (.42, 0, .18), (.27, .013, .4), .010), .04)
        h = np.maximum(h, -G.z)
        h = h - .008 * near(np.abs(g.z - .33) - .010, .014)
        h = join(h, egg(g, (.03, 0, .475), (.235, .225, .095)), .03)
        return join(h, join(egg(g, (-.19, .085, .50), (.085, .065, .085)), egg(g, (-.19, -.085, .50), (.085, .065, .085)), .01), .025)
    fore = chain(M, [(-.12, .42, 2.85, .56), (-.03, .43, 2.5, .49), (.03, .43, 2.15, .385), (.08, .43, 1.78, .275), (.11, .43, 1.45, .225), (.08, .43, 1.20, .185), (.05, .43, .92, .158), (.05, .43, .68, .165), (.08, .43, .50, .20)], k=.15)
    fore = join(fore, box(M, (.19, .43, 1.42), (.135, .155, .19), .10), .07)
    fore = join(fore, foot(.06, .43), .03)
    hind = chain(M, [(-2.72, .32, 2.85, .68), (-2.68, .38, 2.45, .60), (-2.72, .42, 2.08, .45), (-2.95, .44, 1.70, .30), (-3.18, .44, 1.36, .225), (-3.10, .44, 1.02, .175), (-3.03, .44, .70, .168), (-2.98, .44, .50, .20)], k=.18)
    hind = join(hind, chain(M, [(-3.14, .44, 1.90, .12), (-3.34, .44, 1.55, .10), (-3.41, .44, 1.36, .095)], k=.05), .06)
    hind = join(hind, foot(-3.0, .44), .03)
    d = join(fore, hind, .02)
    front = G.x > -1.5
    a = np.arctan2(M.y - .43, G.x - np.where(front, .12, -3.08))
    # tendons down the shin, folds that frame the knee, and long muscles that fan down from the elbow
    d = d - .030 * near(np.abs(G.z - .92) - .20, .16) * np.abs(np.cos(a * 2.5)) ** 3
    for z in (1.66, 1.18):
        d = d - .016 * near(np.abs(G.z - z + .10 * np.cos(a)) - .016, .05) * near(.2 - np.abs(np.sin(a)), .5)
    fan = np.arctan2(G.x + .10, G.z - 1.30)
    d = d - .034 * near(np.abs(G.z - 2.12) - .30, .25) * near(np.abs(fan) - .42, .15) * np.abs(np.cos(fan * 9.5)) ** 4 * front
    return d


def with_head(body, G, M, horns=True):
    """Head, ears and horns, joined to a body. The capitals use it too, scaled down."""
    H = moved(M, (.50, 0, 4.50), pitch=-47)
    head = join(egg(H, (0, 0, .0), (.38, .345, .37)), box(H, (.06, 0, .19), (.36, .25, .13), .10), .1)
    head = join(head, bone(H, (-.02, 0, -.16), (.72, 0, -.10), .30, .17, .92), .1)
    head = join(head, box(moved(H, (.46, 0, .15), pitch=-5), (0, 0, 0), (.46, .145, .125), .08), .10)
    head = join(head, egg(H, (.06, .22, -.20), (.27, .13, .24)), .06)
    muzzle = join(box(H, (.90, 0, .02), (.17, .225, .185), .125), egg(H, (.84, 0, -.17), (.17, .15, .10)), .05)
    muzzle = join(muzzle, egg(H, (.98, .115, .09), (.10, .10, .085)), .04)
    head = join(head, muzzle, .07)
    head = join(head, chain(H, [(-.02, .27, .20, .06), (.16, .325, .245, .075), (.33, .26, .19, .05)], k=.05), .06)
    head = join(head, chain(H, [(.32, .26, .02, .035), (.52, .20, .05, .03), (.72, .17, .10, .02)], k=.02), .09)
    head = head - .011 * near(.16 - H.z, .06) * near(np.abs(H.x - .53) - .12, .05) * np.abs(np.cos(np.pi * (H.x + .9 * M.y ** 1.5 - .4) / .075)) ** 2      # folds across the nose
    head = cut(head, egg(moved(H, (1.055, .125, .075), yaw=-30, pitch=30), (0, 0, 0), (.075, .05, .036)), .015)
    head = cut(head, box(moved(H, (.98, 0, -.080), pitch=-4), (0, 0, 0), (.17, .5, .005), 0), .010)
    E = moved(H, (.20, 0, .10), pitch=24)       # a long almond eye with a raised rim
    head = cut(head, egg(E, (0, .355, 0), (.185, .080, .095)), .03)
    ball = egg(E, (0, .298, 0), (.150, .080, .080))
    rim = np.maximum(egg(E, (0, .310, 0), (.190, .084, .104)), -egg(E, (0, .37, 0), (.150, .11, .066)))
    head = join(np.minimum(head, ball), rim, .010)
    head = head + .007 * near(np.abs(np.hypot(E.x, E.z) - .044) - .004, .006) * near(.25 - M.y, .05)
    brow = near(np.abs(H.x + .06) - .27, .02) * near(np.abs(G.y) - .20, .02) * near(.1 - H.z, .03)
    head = head - brow * (.018 + snails(G.y, H.x, .098, .040))
    e = moved(M, (.36, .52, 4.52), yaw=74, pitch=-14)
    ear = join(cut(egg(e, (0, 0, 0), (.30, .085, .13)), egg(e, (.05, .055, 0), (.22, .05, .075)), .015), bone(M, (.34, .28, 4.56), (.36, .42, 4.54), .08, .07), .04)
    horn = chain(M, [(.28, .20, 4.80, .130), (.30, .36, 4.83, .125), (.37, .50, 4.86, .112), (.49, .59, 4.90, .095), (.63, .62, 4.95, .075), (.76, .60, 4.99, .054), (.87, .55, 5.02, .028)], k=.05)
    body = join(body, head, .05)
    cheek = np.hypot(H.x - .16, H.z + .02)
    arc = near(np.abs(cheek - .47) - .052, .012) * near(H.x - .38, .02) * near(H.z - .20, .03)
    body = body - near(.12 - M.y, .04) * arc * (.014 + snails(np.arctan2(H.z + .02, H.x - .16) * .47, cheek - .418, .104, .040))
    body = join(body, ear, .03)
    if horns:
        body = join(body, horn - .006 * ridges(G.x + M.y, .05), .03)
    return body


def dist(G):
    M = mirror(G)
    trunk = join(egg(G, (-.22, 0, 2.78), (.92, .80, 1.10)), egg(G, (-1.6, 0, 2.74), (1.9, .73, .84)), .28)
    trunk = join(trunk, egg(G, (-2.72, 0, 2.90), (.90, .77, .92)), .28)
    trunk = join(trunk, bone(G, (-2.95, 0, 3.52), (-.35, 0, 3.58), .24, .32, 1.1), .3)
    neck = join(bone(G, (-.42, 0, 3.22), (.20, 0, 4.36), .80, .47, .80), egg(G, (.30, 0, 2.95), (.44, .52, .86)), .2)
    neck = join(neck, chain(G, [(-.98, 0, 3.72, .28), (-.66, 0, 4.22, .27), (-.22, 0, 4.66, .24), (.16, 0, 4.80, .20)], k=.1), .22)      # the arched crest
    trunk = join(trunk, neck, .2)
    side = near(.22 - M.y, .06)
    # ribs behind the shoulder and the folds of the flank
    rib = np.mod(G.x + .44 * (G.z - 2.7) ** 2, .27) - .135
    trunk = trunk - .024 * near(np.abs(rib) - .035, .06) * near(np.abs(G.x + 1.22) - .42, .16) * near(np.abs(G.z - 2.92) - .26, .18)
    ring = lambda x, z, r, w: near(np.abs(np.hypot(G.x - x, (G.z - z) * .8) - r) - w, .045)
    trunk = trunk - side * near(G.x + .15, .2) * (.038 * ring(-.05, 2.62, .74, .03) + .028 * ring(-.05, 2.62, .60, .018))
    # belly: four rows from the elbow, sweeping up in front of the thigh, with pointed locks along the lower edge
    belly = [(-.62, 2.42), (-1.10, 2.38), (-1.60, 2.46), (-1.98, 2.72), (-2.16, 3.10)]
    x, z = -G.x, G.z
    flip = lambda pts: [(-p, q) for p, q in pts]
    h, on, t, d_, w_ = strip(x, z, flip(belly)[::-1], 4)
    hung = near(np.abs(d_ - w_ - .045) - .045, .010) * near(np.abs(t - .5) - .49, .01)
    tooth = np.clip(1 - np.abs(np.mod(t * 26, 1) - .5) * 2 - np.clip((d_ - w_) / .10, 0, 1), 0, 1)
    trunk = trunk - side * (on * (.018 + h) + hung * .040 * np.minimum(tooth * 3, 1))
    # the back of the thigh
    h, on, *_ = strip(x, z, [(3.02, 3.30), (3.14, 2.90), (3.12, 2.45), (2.92, 2.05)], 3)
    legs_ = legs(G, M)
    body = join(trunk, legs_, .1) - side * on * (.018 + h)
    # one row along the spine
    h, on, *_ = strip(x, z, [(.98, 3.86), (1.7, 3.80), (2.4, 3.79), (3.10, 3.66)], 1)
    body = body - near(.38 - M.y, .04) * on * (.014 + h)
    # breast: curls from between the legs up to the throat
    r = np.arctan2(G.y, G.x + .55)
    chest = near(np.abs(r) - (.60 - .10 * np.clip(G.z - 2.9, 0, 1)), .02) * near(1.90 - G.z, .02) * near(G.z - 3.86, .03) * near(-.1 - G.x, .1)
    body = body - chest * (.018 + snails(r * .98 + S / 2, G.z - 1.90, S, .046))
    # mane: a border along the crest and four rows low on the neck
    h, on, *_ = strip(G.x, z, [(-1.02, 3.86), (-.78, 4.30), (-.36, 4.74), (.10, 4.94)][::-1], 1, taper=[1, 1, 1.2, 1.2])
    m1 = on * (.014 + h)
    h, on, *_ = strip(G.x, z, [(-.92, 3.66), (-.66, 4.06), (-.34, 4.38)][::-1], 4, taper=[1, 3, 4, 4])
    body = body - near(.05 - M.y, .04) * np.maximum(m1, on * (.016 + h))
    body = with_head(body, G, M)
    # tail, lying on the jamb behind the leg
    tail = chain(M, [(-3.42, .50, 3.35, .15), (-3.70, .56, 2.8, .115), (-3.76, .57, 1.9, .105), (-3.74, .57, 1.35, .14), (-3.70, .57, .85, .19), (-3.68, .57, .42, .10)], k=.05)
    tail = tail - near(np.abs(G.z - .92) - .50, .02) * (.010 + snails(np.arctan2(M.y - .57, G.x + 3.72) * .19, G.z, .10, .036))
    return join(body, tail, .02)


BOX = (-4.0, -1.10, -.01), (1.40, 1.10, 5.20)

if __name__ == '__main__':
    step, out = sys.argv[sys.argv.index('--') + 1:][:2]
    v, q = fine.mesh(dist, *BOX, float(step), reach=.05)
    np.savez(out, v=v, q=q)
