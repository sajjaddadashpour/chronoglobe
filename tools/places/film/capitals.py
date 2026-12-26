"""Three column capitals of Persepolis, each made of two foreparts back to back: bulls, man-headed bulls, and horned lions.

    blender -b --python capitals.py -- <bull|man|lion> <step> <out.npz>

Metres; the animals look along plus and minus x, z up from the underside, origin in its middle.
Sizes follow cap_bull, cap_man and cap_lion in persepolis/sculptures.py. Where curls, collar and feathers lie was read by eye from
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
    """After a nearly whole lion capital at Persepolis: smooth chest, a raised panel on the flank, forearms along the ground, a saw-toothed mane.
    The horns were separate pieces and are lost; ours follow the horned lion on the glazed bricks of Susa."""
    G = P(np.abs(B.x), B.y, B.z); M = mirror(G)
    trunk = box(G, (0, 0, .61), (.98, .44, .63), .26)
    trunk = join(trunk, egg(G, (1.00, 0, .70), (.50, .50, .67)), .16)
    side = near(.26 - M.y, .06)
    edge = .60 + .16 * np.clip((G.z - .55) / .75, -1, 1) ** 2      # the panel's front edge, bowed
    trunk = trunk - .030 * side * near(G.x - edge, .012) - .012 * side * near(np.abs(G.x - edge + .03) - .016, .014)
    neck = join(bone(G, (.93, 0, .82), (1.05, 0, 1.55), .50, .38, .88), chain(G, [(.70, 0, 1.18, .16), (.76, 0, 1.45, .17), (.90, 0, 1.70, .17), (1.08, 0, 1.82, .16)], k=.08), .10)
    d = join(trunk, neck, .12)
    # the forearm: elbow up at the back, a long muscle, the wrist, a broad paw with four toes
    arm = tube(M, [(.66, .44, .47, .115), (.80, .455, .41, .150), (1.02, .465, .31, .150), (1.26, .47, .215, .128), (1.48, .47, .175, .125), (1.62, .47, .165, .130)])
    arm = arm - .012 * near(np.abs((G.z - .41) + .42 * (G.x - .80) - .03) - .012, .025) * near(np.abs(G.x - 1.02) - .24, .08) * near(.50 - M.y, .04)
    paw = join(egg(M, (1.66, .47, .150), (.20, .185, .155)), box(M, (1.62, .47, .10), (.17, .16, .09), .07), .05)
    toes = None
    for y, x, r in ((.330, 1.80, .064), (.425, 1.84, .068), (.522, 1.83, .067), (.612, 1.76, .060)):
        q = chain(M, [(x - .16, .47 + (y - .47) * .8, .225, r * .80), (x - .02, y, .215, r), (x + .055, y, .150, r * 1.04), (x + .065, y, .085, r * .95)], k=.025)
        q = join(q, chain(M, [(x + .08, y, .088, .036), (x + .125, y, .055, .027), (x + .135, y, .022, .015)], k=.012), .006)
        toes = q if toes is None else np.minimum(toes, q)
    arm = join(join(arm, paw, .06), toes, .018)
    d = join(d, arm, .022)
    # head, looking level
    H = moved(M, (1.20, 0, 1.60), pitch=-5)
    head = join(egg(H, (0, 0, .02), (.35, .335, .34)), box(H, (.27, 0, .005), (.20, .205, .145), .10), .10)
    head = join(head, bone(H, (.06, 0, .20), (.40, 0, .125), .135, .105), .06)
    head = join(head, egg(H, (.16, .245, -.025), (.14, .115, .105)), .05)
    jaw = moved(H, (.12, 0, -.20), pitch=-14)
    low = join(box(jaw, (.16, 0, -.050), (.20, .165, .056), .05), egg(jaw, (.31, 0, -.060), (.095, .135, .070)), .03)
    head = join(head, low, .06)
    gape = np.maximum(egg(H, (.44, 0, -.185), (.33, .60, .076)), .15 - H.x)
    head = cut(head, gape, .018)
    lips = join(low, egg(H, (.13, .20, -.20), (.07, .06, .13)), .03)       # the corner of the mouth
    head = join(head, lips, .012)
    head = cut(head, box(H, (.33, 0, -.185), (.16, .125, .080), .03), .01)
    head = join(head, box(H, (.20, 0, -.19), (.16, .095, .12), .04), .02)       # the tongue's root fills the throat
    # whisker pads with five heavy folds that run back and down to the corner of the mouth
    pad = egg(moved(H, (.345, .118, -.045), yaw=16, pitch=8), (0, 0, 0), (.185, .118, .108))
    w = (H.z + .070) - .55 * np.clip(.50 - H.x, 0, .4) ** 1.35 * 1.4 + .10 * (M.y - .10)
    pad = pad - .017 * np.abs(np.cos(np.pi * w / .043)) ** .7 * near(H.z - .05, .03)
    head = join(head, pad, .012)
    # nose
    nose = join(box(H, (.470, 0, .080), (.062, .100, .052), .042), egg(H, (.465, .070, .066), (.060, .050, .046)), .02)
    nose = cut(nose, egg(moved(H, (.527, .060, .066), yaw=-25), (0, 0, 0), (.028, .024, .019)), .008)
    head = join(head, nose, .014)
    fold = H.x + 1.6 * np.clip(M.y, 0, .2) ** 1.4 + .35 * np.clip(.14 - H.z, 0, 1)        # wrinkles over the nose, falling to the pads
    head = head - .015 * np.abs(np.cos(np.pi * (fold - .245) / .060)) ** .8 * near(np.abs(fold - .335) - .080, .02) * near(.03 - H.z, .03) * near(M.y - .17, .04)
    # eyes: big, round, under heavy brows
    E = moved(H, (.262, .185, .115), yaw=30)
    head = cut(head, egg(E, (.03, 0, 0), (.055, .100, .072)), .02)
    head = join(head, egg(E, (-.005, 0, 0), (.060, .080, .060)), .003)
    ring = np.abs(np.hypot(E.y / 1.30, E.z) - .071) - .011
    head = join(head, np.maximum(ring, np.abs(E.x - .010) - .030), .012)
    head = join(head, chain(H, [(.315, .050, .195, .036), (.310, .10, .222, .042), (.285, .165, .232, .044), (.235, .235, .214, .040), (.17, .290, .170, .030), (.11, .320, .115, .018)], k=.05), .045)
    head = head - .008 * near(np.abs(np.hypot((H.x - .24) / 1.4, H.z - .115) - .125) - .008, .012) * near(H.z - .07, .02) * near(.15 - M.y, .03)       # a fold below the eye
    # teeth: a row above and one below, with four long ones
    a = np.where(M.y > H.x - .30, H.x, M.y)
    rim2 = np.abs(np.maximum(H.x - .435, M.y - .135)) - .017
    gum = .008 * np.abs(np.sin(np.pi * a / .034))
    top = np.maximum(np.maximum(rim2, np.abs(H.z + .118) - .030), .17 - H.x) + .012 - gum
    J = jaw; b = np.where(M.y > J.x - .20, J.x, M.y)
    bot = np.maximum(np.maximum(np.abs(np.maximum(J.x - .325, M.y - .125)) - .016, np.abs(J.z - .012) - .028), .05 - J.x) + .012 - .008 * np.abs(np.sin(np.pi * b / .034))
    fang = np.minimum(chain(H, [(.420, .122, -.115, .031), (.426, .124, -.160, .024), (.424, .122, -.200, .009)], k=.01), chain(J, [(.300, .108, .005, .027), (.306, .108, .045, .019), (.305, .107, .078, .008)], k=.01))
    tongue = egg(J, (.18, 0, .014), (.155, .085, .026))
    head = np.minimum(np.minimum(np.minimum(head, top), np.minimum(bot, fang)), tongue)
    # the mane's front edge: a long pointed flap round the cheek; the ear stands behind it
    flap = tube(M, [(1.21, .235, 1.93, .040), (1.20, .325, 1.83, .046), (1.185, .372, 1.66, .050), (1.19, .372, 1.48, .050), (1.215, .345, 1.32, .040), (1.255, .300, 1.21, .012)])
    flap = flap - .006 * near(np.abs(G.x - 1.23) - .006, .01)
    e = moved(M, (1.075, .365, 1.74), yaw=62)
    ear = cut(egg(e, (0, 0, 0), (.058, .088, .112)), egg(e, (.055, .005, -.005), (.045, .056, .076)), .012)
    d = join(join(d, head, .05), flap, .035)
    d = join(d, ear, .02)
    # the comb: upright locks from the brow down to the back
    pts = [(1.37, 1.905), (1.30, 1.965), (1.14, 2.02), (.96, 1.965), (.80, 1.82), (.67, 1.62), (.585, 1.42), (.56, 1.27)]
    t_, off = along(G.x, G.z, pts, n=60, soft=.03)
    tooth = np.abs(np.sin(np.pi * t_ * 26)) ** .7
    comb = np.maximum(np.maximum(np.abs(off) - .062, np.abs(G.y) - .052), np.abs(t_ - .5) - .492) - .014 * tooth + .008
    d = join(d, comb, .012)
    horn = tube(M, [(1.30, .150, 1.84, .082), (1.305, .165, 1.95, .078), (1.27, .185, 2.06, .072), (1.17, .205, 2.145, .064), (1.04, .22, 2.165, .055), (.92, .235, 2.115, .045), (.855, .245, 2.03, .034), (.875, .25, 1.955, .024), (.935, .25, 1.955, .014)], k=.012, n=34)
    s_ = np.arctan2(G.z - 1.96, G.x - 1.08)
    d = join(d, horn - .006 * np.abs(np.cos(s_ * 17)) * near(1.93 - G.z, .03), .02)
    return np.maximum(d, -G.z)


BOX = (-2.10, -.80, -.01), (2.10, .80, 2.30)

if __name__ == '__main__':
    which, step, out = sys.argv[sys.argv.index('--') + 1:][:3]
    v, q = fine.mesh({'bull': bull, 'man': man, 'lion': lion}[which], *BOX, float(step), reach=.05)
    print('from', v.min(0).round(3), 'to', v.max(0).round(3))
    np.savez(out, v=v, q=q)
