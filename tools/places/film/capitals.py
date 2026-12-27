"""Three column capitals of Persepolis, each made of two foreparts back to back: bulls, man-headed bulls, and horned lions.

    blender -b --python capitals.py -- <bull|man|lion> <step> <out.npz>

Metres; the animals look along plus and minus x, z up from the underside, origin in its middle.
Sizes follow cap_bull and cap_man in persepolis/sculptures.py; the lion has the same height, with its proportions measured from a picture. Where curls, collar and feathers lie was read by eye from
open photographs of the capitals in Tehran, Kansas City and Paris (listed in the note of the finished model); no photograph is copied into the shape.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fine
from manbull import _hermite, along, beard, crown, face, hair, snails, tiled, SF, X0, Z0
from sculpt import bone, box, chain, cut, egg, join, mirror, moved, near
from westbull import with_head

F = np.float32
S = .062      # one curl


class P:
    def __init__(self, x, y, z):
        self.x, self.y, self.z = x, y, z


def strip(x, z, pts, rows, s=S, h=.026):
    p = np.array(pts, float); E = .12      # the curve runs on a little at both ends, where `along` is not even
    g = np.diff(p, axis=0); g /= np.hypot(*g.T)[:, None]
    p = np.vstack([p[0] - g[0] * E, p, p[-1] + g[-1] * E]); L = float(np.hypot(*np.diff(p, axis=0).T).sum())
    t, d = along(x, z, p, n=60, soft=.035); w = rows * s
    n = max(1, round((L - 2 * E) / s)); u = (t * L - E) / (L - 2 * E) * n
    return (near(np.abs(d - w / 2) - w / 2, .008) * near(np.abs(u - n / 2) - n / 2, .10)) * (.010 + snails(u * s, d, s, h))


def tube(M, pts, k=.02, n=22):
    """A smooth limb through (x, y, z, radius)."""
    p = np.array(pts, float); t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p[:, :3], axis=0), axis=1))]); q = np.linspace(0, t[-1], n)
    c = np.stack([_hermite(q, np.stack([t, p[:, i]], 1)) for i in range(4)], 1)
    return chain(M, [tuple(float(v) for v in r) for r in c], k=k)


def body(G, M, folds=1.):
    trunk = box(G, (0, 0, .605), (1.02, .45, .64), .22)
    trunk = join(trunk, egg(G, (.98, 0, .72), (.46, .47, .68)), .14)
    trunk = join(trunk, egg(M, (.90, .33, .78), (.33, .20, .40)), .10)        # shoulder
    side = near(.30 - M.y, .05)
    # folds: arches over the shoulder
    arch = np.hypot((G.x - .95) / .80, G.z - .62)
    trunk = trunk - folds * side * near(.60 - G.z, .10) * (.016 * near(np.abs(arch - .44) - .010, .022) + .011 * near(np.abs(arch - .355) - .008, .02))
    # folded foreleg: thigh forward, knee out, shin and hoof tucked back underneath
    leg = chain(M, [(.92, .36, .70, .25), (1.20, .38, .57, .215), (1.48, .385, .42, .170), (1.66, .385, .325, .150)], k=.06)
    leg = join(leg, box(M, (1.70, .385, .30), (.125, .128, .135), .085), .06)
    shin = tube(M, [(1.70, .385, .235, .118), (1.45, .39, .150, .090), (1.18, .395, .132, .082), (.98, .395, .138, .098)])
    leg = join(leg, shin, .018)
    g = moved(M, (.83, .395, .135))
    hoof = box(moved(g, (-.04, 0, -.01), pitch=4), (0, 0, 0), (.150, .112, .098), .055)
    hoof = cut(hoof, box(g, (-.14, 0, 0), (.13, .007, .2), .005), .015)
    leg = join(leg, join(hoof, egg(g, (.135, 0, 0), (.045, .112, .108)), .012), .012)
    leg = leg - .010 * near(np.abs(M.y - .385) * -1 + .055, .03) * near(np.abs(np.abs((G.z - .30) - .56 * (1.55 - G.x)) - .055) - .010, .022) * near(np.abs(G.x - 1.36) - .20, .08)     # long muscles
    leg = leg - .007 * near(np.abs(np.hypot(G.x - 1.70, G.z - .30) - .155) - .006, .014) * near(1.60 - G.x, .05) * 1
    return trunk, leg


def dressed(trunk, G, M):
    """Curls on the flank, along the saddle and behind the shoulder."""
    side = near(.30 - M.y, .04)
    patch = near(G.x - 3 * S, .008) * near(.10 - G.z, .008) * near(G.z - .10 - 9 * S, .008)
    c = patch * (.010 + snails(G.x, G.z - .10, S, .026))
    c = np.maximum(c, strip(G.x, G.z, [(.0, 1.02), (.28, 1.02), (.52, 1.03)], 2))
    c = np.maximum(c, strip(G.x, G.z, [(.56, .60), (.55, .80), (.60, 1.00), (.70, 1.16)][::-1], 2))
    return trunk - side * c


def rosettes(e, z, step):
    """A row of daisies: e along the band, z across it."""
    q = np.mod(e, step) - step / 2; r = np.hypot(q, z); R = step * .40
    return near(r - R, .004) * (.45 + .55 * np.abs(np.cos(4 * np.arctan2(z, q)))) * near(R * .26 - r, .003) + near(r - R * .20, .003)


def bull(B):
    G = P(np.abs(B.x), B.y, B.z); M = mirror(G)
    trunk, leg = body(G, M)
    neck = join(bone(G, (.90, 0, .90), (1.10, 0, 1.58), .44, .26, .80), egg(G, (1.17, 0, 1.0), (.30, .30, .46)), .12)
    neck = join(neck, chain(G, [(.70, 0, 1.18, .15), (.80, 0, 1.46, .15), (.96, 0, 1.70, .135), (1.12, 0, 1.80, .11)], k=.06), .10)
    d = join(trunk, neck, .10)
    d = dressed(d, G, M)
    # breast between the legs
    r = np.arctan2(G.y, G.x - .72); u = r * .70
    apron = near(np.abs(u) - 3.5 * S, .008) * near(.06 - G.z, .008) * near(G.z - .06 - 16 * S, .01) * near(1.0 - G.x, .05)
    d = d - apron * (.010 + snails(u + S / 2, G.z - .06, S, .026))
    # collar with daisies
    ax = np.array([.40, .917]); h = (G.x - 1.02) * ax[0] + (G.z - 1.30) * ax[1]
    a = np.arctan2(G.y, (G.x - 1.02) * ax[1] - (G.z - 1.30) * ax[0])
    on = near(np.abs(h) - .062, .006) * near(.45 - G.x, .05)
    d = d - on * (.012 + .008 * near(.047 - np.abs(h), .004) + .011 * rosettes(a * .34, h, .094))
    # mane: two rows of curls down the crest
    c = strip(G.x, G.z, [(.565, 1.26), (.625, 1.46), (.76, 1.70), (.94, 1.86), (1.08, 1.91)], 2)
    c2 = near(M.y - .115, .012) * near(G.x - 1.02, .03) * near(1.24 - G.z, .02) * near(G.z - 1.95, .03) * near(-.04 - ((G.x - 1.02) * ax[0] + (G.z - 1.30) * ax[1]) + .11, .01)
    run = np.arctan2(G.z - 1.30, 1.35 - G.x) * .72
    d = d - c2 * (.010 + snails(run, G.y + 2 * S, S, .024))
    d = join(d, leg, .025)
    s, at = .56, (1.25, 1.71)
    W = P((G.x - at[0]) / s + .50, G.y / s, (G.z - at[1]) / s + 4.50)
    d = with_head(d / s, W, mirror(W), False) * s
    horn = tube(M, [(1.14, .10, 1.90, .074), (1.16, .235, 1.935, .070), (1.215, .355, 1.955, .062), (1.32, .435, 1.975, .050), (1.44, .450, 2.02, .036), (1.53, .425, 2.08, .021), (1.57, .40, 2.115, .008)], k=.015)
    ring = near(np.abs(M.y - .185) - .012, .010)
    d = join(d, horn - .006 * ring, .02)
    return np.maximum(d, -G.z)


def man(B):
    G = P(np.abs(B.x), B.y, B.z); M = mirror(G)
    trunk, leg = body(G, M, 0.)
    neck = join(bone(G, (.90, 0, .90), (1.14, 0, 1.40), .46, .30, .82), egg(G, (1.10, 0, .92), (.31, .33, .50)), .12)
    d = dressed(join(trunk, neck, .10), G, M)
    r = np.arctan2(G.y, G.x - .72); u = r * .70
    front = near(1.0 - G.x, .05)
    apron = near(np.abs(u) - 4 * S, .008) * near(.06 - G.z, .008) * near(G.z - .06 - 9 * S, .01) * front
    # coat of feathers, hanging from the shoulder to the elbow
    v = np.abs(u); h, on = tiled(1.30 - G.z + .10 * np.clip(v - .3, 0, 1), v - 4 * S, .078, np.arange(1, 11) * .092)
    coat = near(4 * S + .014 - v, .008) * near(.74 - G.x, .03) * near(.46 + .34 * np.clip((1.18 - G.x) / .16, 0, 1) - G.z, .01) * near(G.z - 1.28, .03) * on
    d = d - apron * (.010 + snails(u, G.z - .06, S, .026)) - coat * (.006 + .014 * np.minimum(h, 1.3))
    d = join(d, leg, .025)
    s, at = .66, (1.255, 1.43)
    W = P((G.x - at[0]) / s + X0, G.y / s, (G.z - at[1]) / s + Z0); N = mirror(W)
    d = d / s
    d = join(d, face(W, N, (X0, 0, Z0), SF), .02)
    d = join(d, hair(W, N, X0, Z0), .012)
    d = join(d, beard(W, N, X0, Z0), .008)
    d = join(d, crown(W, N, X0, Z0), .006)
    # the ear stands clear of the hair and carries a long earring
    x = X0 + .03
    ear = cut(egg(moved(N, (x, .475, Z0 - .02), yaw=-18), (0, 0, 0), (.085, .055, .135)), egg(N, (x + .015, .535, Z0 + .005), (.048, .035, .085)), .015)
    drop = join(chain(N, [(x, .50, Z0 - .15, .024), (x, .51, Z0 - .20, .018)], k=.01), chain(N, [(x, .515, Z0 - .235, .026), (x, .52, Z0 - .32, .042), (x, .52, Z0 - .42, .016)], k=.02), .008)
    d = join(join(d, ear, .02), drop, .012) * s
    return np.maximum(d, -G.z)


def lion(B):
    """Proportions and features read by eye and by measuring from a scan picture of a nearly whole lion capital at Persepolis (looked at only).
    The height is 2.05 m to the top of the mane. The horns were separate pieces and are lost; ours follow the horned lion on the glazed bricks of Susa."""
    G = P(np.abs(B.x), B.y, B.z); M = mirror(G)
    # the block: a flat slab with a bowed front end, and the round chest that comes out of it
    def slab(half, edge, r=.50):
        qx, qz = np.abs(G.x) - (edge - r), np.abs(G.z - .500) - (.535 - r)
        e = (np.maximum(qx, 0) ** 2.6 + np.maximum(qz, 0) ** 2.6 + 1e-9) ** (1 / 2.6) + np.minimum(np.maximum(qx, qz), 0) - r
        return -join(-e, half - M.y, .018)
    trunk = np.minimum(slab(.462, 1.050), slab(.447, 1.074))
    chest = egg(G, (.95, 0, .665), (.465, .452, .525))
    q = np.arctan2(M.y, G.x - .80)        # three soft folds down the chest
    chest = chest + .0045 * near(np.abs(G.z - .62) - .24, .16) * sum(np.exp(-((q - w) / .050) ** 2) for w in (.13, .50, .80))
    neck = join(bone(G, (.93, 0, .92), (.965, 0, 1.49), .45, .375, .93), egg(G, (.97, 0, 1.50), (.385, .365, .385)), .06)
    d = join(trunk, join(chest, neck, .12), .020)
    # forearm: elbow near the middle of the block, two long hollows, a broad paw
    arm = chain(M, [(.375, .41, .238, .205), (.60, .412, .238, .198), (.85, .420, .215, .168), (1.08, .435, .190, .146), (1.26, .450, .180, .138)], .66, k=.05)
    arm = join(arm, tube(M, [(.215, .450, .10, .062), (.200, .450, .22, .070), (.265, .450, .350, .070), (.42, .445, .385, .055)]), .07)       # the rim of the elbow
    for x0, z0, x1, z1 in ((.44, .275, 1.12, .195), (.52, .160, 1.16, .120)):
        s = np.clip((G.x - x0) / (x1 - x0), 0, 1); w = G.z - (z0 + (z1 - z0) * s)
        arm = arm + .024 * np.exp(-(w / .026) ** 2) * near(np.abs(G.x - (x0 + x1) / 2) - (x1 - x0) / 2, .12) * near(.46 - M.y, .04)
    paw = join(egg(M, (1.27, .430, .160), (.215, .205, .150)), egg(M, (1.13, .530, .050), (.080, .045, .048)), .03)
    toes = None
    for y, x, r in ((.205, 1.330, .064), (.335, 1.440, .073), (.482, 1.465, .076), (.615, 1.365, .067)):
        ym = .430 + (y - .430) * .70
        q = chain(M, [(x - .22, ym, .205, r * .95), (x - .10, y, .236, r * 1.05), (x - .030, y, .190, r * 1.08), (x + .000, y, .118, r * 1.03), (x - .012, y, .060, r * .84)], k=.035)
        line = (G.z - .118) + .22 * (G.x - x - .06) + 2.2 * (M.y - y) ** 2       # where the claw comes out of the toe
        front = near(x - .005 - G.x, .05)
        q = q + front * (.0020 * near(line, .006) - .0045 * near(np.abs(line - .004) - .003, .006))
        q = q - .008 * front * near(line + .015, .02) * np.exp(-((M.y - y) / .011) ** 2)       # the claw's keel
        toes = q if toes is None else join(toes, q, .006)
    toes = join(toes, chain(M, [(1.10, .235, .19, .045), (1.17, .175, .185, .044), (1.195, .160, .115, .040), (1.195, .160, .070, .026)], k=.02), .006)       # the small inner toe
    arm = join(join(arm, paw, .08), toes, .016)
    d = join(d, arm, .012)
    # ---- the head
    head = egg(G, (1.275, 0, 1.52), (.315, .305, .372))
    head = join(head, egg(M, (1.23, .20, 1.30), (.185, .170, .285)), .08)                      # cheek and jaw muscle
    head = join(head, box(G, (1.585, 0, 1.285), (.150, .150, .112), .085), .09)                 # muzzle
    head = join(head, bone(G, (1.42, 0, 1.60), (1.69, 0, 1.345), .165, .080, .74), .035)       # bridge of the nose
    low = join(box(G, (1.300, 0, 1.000), (.170, .165, .070), .065), egg(G, (1.420, 0, .985), (.118, .155, .098)), .04)
    low = join(low, egg(M, (1.23, .185, 1.05), (.11, .085, .12)), .06)
    head = join(head, low, .05)
    head = join(head, egg(M, (1.47, .165, 1.225), (.10, .062, .050)), .03)
    # the open mouth: high and round at its corner
    def slot(x0, z, h, r):
        qx, qz = x0 + r - G.x, np.abs(G.z - z) - (h - r)
        return np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) + np.minimum(np.maximum(qx, qz), 0) - r
    mz = 1.122 + .10 * np.clip(1.46 - G.x, 0, .2) - .02 * np.clip(G.x - 1.50, 0, .3)
    gape = slot(1.282, mz, .068, .064)
    c = np.where(M.y > G.x - 1.44, G.x, M.y); gum = np.abs(np.sin(np.pi * c / .0235)) ** .8
    teeth = np.where(G.z > mz, .016, .010 * near(M.y - .185, .01)) * gum * near(1.315 - G.x, .02)       # small even teeth along both rims; the long ones are broken off on the scan and not guessed
    side = near(.13 - M.y, .04) * near(G.x - 1.50, .08)
    head = head - side * (.017 * near(np.abs(gape - .017) - .011, .012) + .010 * near(np.abs(gape - .054) - .010, .016))       # a double lip
    head = -join(-head, gape + teeth, .006)
    head = cut(head, box(G, (1.52, 0, 1.115), (.155, .125, .078), .04), .012)
    head = join(head, join(egg(G, (1.35, 0, 1.048), (.130, .105, .058)), egg(G, (1.33, 0, 1.12), (.070, .16, .11)), .04), .02)       # tongue and throat
    # heavy whisker folds, fanning back from beside the nose
    pad = egg(M, (1.605, .085, 1.245), (.115, .080, .075))
    folds = None
    for s, m, e in (((1.705, .105, 1.243, .026), (1.635, .160, 1.302, .036), (1.560, .178, 1.332, .036)),
                    ((1.690, .118, 1.215, .024), (1.600, .180, 1.262, .035), (1.512, .196, 1.290, .037)),
                    ((1.668, .122, 1.192, .022), (1.575, .185, 1.222, .033), (1.480, .206, 1.243, .037)),
                    ((1.640, .120, 1.176, .018), (1.550, .180, 1.186, .027), (1.468, .204, 1.197, .032))):
        q = tube(M, [s, m, e], k=.01, n=9); folds = q if folds is None else join(folds, q, .003)
    head = join(head, join(pad, folds, .006), .008)
    head = join(head, tube(M, [(1.728, .0, 1.205, .026), (1.715, .055, 1.200, .028), (1.690, .10, 1.198, .024)], n=8), .010)       # the lip under the nose
    # nose: a broad leather with a sharp upper edge and a slit nostril
    nose = join(box(G, (1.700, 0, 1.312), (.078, .128, .064), .058), egg(M, (1.690, .088, 1.300), (.074, .056, .056)), .02)
    nose = nose - .010 * near(np.abs(G.z - 1.364 + .20 * M.y) - .007, .008)
    nose = cut(nose, tube(M, [(1.768, .084, 1.281, .010), (1.750, .110, 1.281, .0145), (1.716, .137, 1.293, .006)], n=8), .006)
    head = join(head, nose, .012)
    for pts in ([(1.742, .0, 1.398, .014), (1.708, .064, 1.394, .018), (1.644, .111, 1.395, .020), (1.584, .140, 1.408, .020), (1.550, .156, 1.450, .015)],
                [(1.696, .0, 1.457, .013), (1.672, .052, 1.453, .018), (1.624, .096, 1.445, .020), (1.572, .120, 1.458, .012)]):
        head = join(head, tube(M, pts, n=14), .010)       # wrinkles
    head = join(head, egg(M, (1.562, .092, 1.602), (.044, .040, .068)), .030)                  # the knot of the brow
    # eye: an almond, its inner corner drawn down, the upper lid running on behind
    E = moved(M, (1.470, .222, 1.476), yaw=48)
    head = join(head, egg(E, (-.050, .01, 0), (.075, .135, .090)), .03)
    head = cut(head, egg(E, (.050, .004, -.004), (.066, .092, .062)), .006)
    head = join(head, egg(E, (-.008, -.004, -.004), (.050, .075, .056)), .003)
    head = join(head, tube(E, [(.014, -.088, -.062, .008), (.030, -.078, .004, .009), (.040, -.030, .054, .011), (.034, .030, .050, .012), (.014, .085, .036, .011), (-.018, .140, .034, .007)], n=24), .004)
    head = join(head, tube(E, [(.014, -.088, -.062, .008), (.022, -.045, -.070, .008), (.024, .012, -.064, .009), (.012, .068, -.030, .009), (-.014, .122, .012, .007)], n=20), .004)
    head = join(head, tube(M, [(1.555, .120, 1.565, .022), (1.500, .185, 1.585, .030), (1.420, .240, 1.580, .030), (1.335, .272, 1.560, .020)], n=14), .055)       # soft brow
    head = join(head, egg(moved(M, (1.385, .240, 1.392), yaw=-28), (0, 0, 0), (.118, .068, .056)), .010)       # two swellings below the eye
    head = join(head, egg(moved(M, (1.390, .222, 1.300), yaw=-28), (0, 0, 0), (.125, .068, .044)), .010)
    d = join(d, head, .035)
    # the ruff: a sickle from below the horn, behind the cheek, round to the throat
    ruff = tube(M, [(1.285, .290, 1.735, .018), (1.215, .338, 1.620, .036), (1.160, .362, 1.450, .046), (1.130, .356, 1.270, .056), (1.145, .318, 1.110, .062), (1.215, .235, 1.000, .058), (1.330, .100, .948, .036)], k=.03, n=30)
    d = join(d, ruff, .010)
    e = moved(M, (1.110, .400, 1.605), yaw=142, pitch=8)
    ear = cut(egg(e, (0, 0, 0), (.098, .088, .108)), egg(e, (.078, 0, .004), (.078, .066, .086)), .008)
    d = join(d, ear, .012)
    d = join(d, chain(G, [(1.44, 0, 1.74, .115), (1.22, 0, 1.795, .125), (.98, 0, 1.78, .115)], k=.03), .04)      # the head closes up under the comb
    # the comb: tall locks side by side, standing out from the brow over the head and down the nape
    pts = [(1.572, 1.752), (1.505, 1.850), (1.405, 1.930), (1.25, 1.972), (1.08, 1.972), (.93, 1.932), (.80, 1.852), (.69, 1.735), (.612, 1.58), (.565, 1.42), (.525, 1.25), (.495, 1.06), (.480, .94)]
    t_, off = along(G.x, G.z, pts, n=70, soft=.02)
    lock = (np.sin(np.pi * t_ * 26) ** 2 + .004) ** .3
    comb = -join(-(np.abs(off) - (.056 + .024 * lock)), -(np.abs(G.y) - (.029 + .021 * lock)), .022)
    d = join(d, np.maximum(comb, np.abs(t_ - .5) - .499), .008)
    # horn: the seat is there on the stone, the horn itself is ours
    d = join(d, tube(M, [(1.375, .185, 1.70, .100), (1.392, .210, 1.79, .094), (1.400, .222, 1.845, .112)], n=8), .03)
    horn = tube(M, [(1.400, .222, 1.84, .089), (1.405, .235, 1.96, .086), (1.355, .250, 2.085, .079), (1.245, .265, 2.170, .070), (1.11, .280, 2.180, .060), (.995, .290, 2.115, .048), (.940, .297, 2.02, .036), (.960, .300, 1.945, .025), (1.015, .300, 1.935, .014)], k=.012, n=34)
    s_ = np.arctan2(G.z - 1.98, G.x - 1.18)
    d = join(d, horn - .006 * np.abs(np.cos(s_ * 17)) * near(1.90 - G.z, .03), .010)
    return np.maximum(d, -G.z)


BOX = (-2.10, -.80, -.01), (2.10, .80, 2.30)

if __name__ == '__main__':
    which, step, out = sys.argv[sys.argv.index('--') + 1:][:3]
    v, q = fine.mesh({'bull': bull, 'man': man, 'lion': lion}[which], *BOX, float(step), reach=.05)
    print('from', v.min(0).round(3), 'to', v.max(0).round(3))
    np.savez(out, v=v, q=q)
