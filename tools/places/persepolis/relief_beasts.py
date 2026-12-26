"""The great carved groups of the reliefs as solid shapes: the lion and the bull, the king on his throne, the horned lion
that the hero fights, and the sphinx. reliefs.py presses them flat. x runs along the wall, z up, the viewer stands at -y.
Drawn anew in the manner of the carvings; none is a copy of one."""
import numpy as np

from sculpt import box, chain, curls, cut, egg, join, moved, near, ridges
from sculptures import BLACK, BLUE, FACE, GOLD, GREEN, GREY, HOOF as HARD, RED, WHITE, four, man_head, mirror

TAWNY, MANE, DARK, SLATE, HOOF, SKIN, PURPLE = (206, 158, 88), (160, 104, 56), (118, 76, 44), (118, 132, 150), (66, 70, 80), (198, 142, 104), (116, 56, 92)


def bend(pts, n=5):
    """The same points with a smooth curve through them, for tails."""
    p = np.array(pts, float)
    e = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(len(p) - 1):
        for t in np.linspace(0, 1, n, endpoint=False):
            a, b, c, d = e[i:i + 4]
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [*map(tuple, out), tuple(p[-1])]


def foot(G, x, y, z, s=1.0):
    """A lion's paw with four toes and claws."""
    p = egg(G, (x, y, z), (.17 * s, .11 * s, .085 * s))
    toe = claw = None
    for i in range(4):
        q = (x + (.085 + .012 * i) * s, y - (.085 - .045 * i) * s, z - .012 * s)
        a, b = egg(G, (q[0] + .02 * i * s, q[1], q[2]), (.085 * s, .032 * s, .062 * s)), chain(G, [(q[0] + (.075 + .02 * i) * s, q[1], q[2] - .01 * s, .016 * s), (q[0] + (.12 + .02 * i) * s, q[1], q[2] - .05 * s, .004)])
        toe, claw = (a, b) if toe is None else (join(toe, a, .012), np.minimum(claw, b))
    return join(p, toe, .02), claw


def locks(G, at, rows, y=0.0, squash=1.0):
    """Rows of pointed locks round a face: how far they stand out, 0..1."""
    dx, dz = G.x - at[0], (G.z - at[1]) / squash
    r, a = np.hypot(dx, dz), np.arctan2(dz, dx)
    row = np.floor(r / rows)
    n = np.maximum(row * 7, 8)
    u = np.abs(((a / (2 * np.pi) * n + .5 * (row % 2)) % 1) - .5) * 2  # 0 in the middle of a lock
    t = r / rows - row
    return np.clip(1.25 - u * (.55 + 1.0 * t), 0, 1) * (1.1 - .6 * t) * (.8 + .2 * np.cos(u * 14))


def lion_face(G, x, y, z, s=1.0, roar=True):
    """A lion's head that looks out of the wall at the visitor."""
    g = moved(G, (x, y, z))
    g.x, g.y, g.z = g.x / s, g.y / s, g.z / s
    m = moved(g)
    m.x = np.abs(g.x)
    skull = join(egg(g, (0, 0, .03), (.215, .2, .20)), egg(g, (0, -.17, -.075), (.125, .13, .10)), .05)
    skull = join(skull, egg(m, (.085, -.12, .09), (.085, .08, .045)), .03)  # brows
    skull = join(skull, chain(g, [(0, -.17, .08, .040), (0, -.29, -.02, .045)]), .02)  # bridge of the nose
    skull = join(skull, egg(m, (.065, -.25, -.085), (.075, .07, .062)), .02)  # lips
    skull = join(skull, egg(m, (.15, -.09, -.03), (.08, .09, .09)), .03)
    for i in range(3):
        skull = skull - .012 * near(np.abs(np.hypot(m.x - .02, g.z + .10) - .10 - i * .026) - .003, .012) * near(np.abs(g.z + .02) - .06, .03) * near(.10 - m.x + .0 * g.z - .04, .03)
    jaw = egg(g, (0, -.15, -.21), (.095, .12, .05))
    mouth = egg(g, (0, -.24, -.155), (.095, .12, .042))
    skull = cut(join(skull, jaw, .03), mouth, .012) if roar else join(skull, jaw, .03)
    nose = egg(g, (0, -.315, -.035), (.045, .03, .028))
    eye, lid = egg(m, (.088, -.178, .045), (.038, .03, .022)), chain(m, [(.032, -.205, .040, .013), (.085, -.21, .078, .016), (.145, -.165, .082, .012)])
    pup = egg(m, (.086, -.205, .045), (.014, .008, .015))
    ear = cut(egg(m, (.175, -.03, .185), (.07, .05, .075)), egg(m, (.175, -.075, .185), (.042, .035, .048)), .012)
    fang = np.minimum(chain(m, [(.052, -.30, -.12, .014), (.05, -.30, -.175, .004)]), chain(m, [(.045, -.265, -.205, .013), (.043, -.28, -.155, .004)]))
    teeth = chain(m, [(.0, -.31, -.125, .010), (.035, -.31, -.125, .010)])
    return [(skull * s, TAWNY, .03), (mouth * s + .014 * s, (120, 40, 36), .001), (nose * s, DARK, .004), (lid * s, TAWNY, .004), (eye * s, WHITE, .003), (pup * s, BLACK, .001), (ear * s, TAWNY, .01), (np.minimum(fang, teeth) * s, WHITE, .002)]


def ribs(G, x0, x1, z0, z1, n, lean=.35):
    u = (G.x - x0 + lean * (G.z - z0)) / (x1 - x0)
    return near(np.abs(u - .5) - .42, .12) * near(np.abs((G.z - (z0 + z1) / 2) / (z1 - z0)) - .34, .2) * (.5 + .5 * np.cos(u * n * 2 * np.pi))


def lion_and_bull(G):
    # the bull rears and turns its head back; drawn a little behind the lion
    B = chain(G, [(3.02, .10, .98, .27), (3.40, .10, 1.10, .24), (3.82, .08, 1.30, .31), (4.0, .06, 1.55, .27), (3.98, .03, 1.86, .20), (3.90, .0, 2.04, .15)], .8, k=.12)
    B = join(B, egg(G, (3.10, .02, .92), (.30, .24, .30)), .08)
    B = join(B, egg(G, (3.92, -.02, 1.32), (.24, .24, .30)), .08) - .016 * ribs(G, 3.30, 3.82, .98, 1.36, 6)
    B = B - .03 * near(np.abs(np.hypot((G.x - 3.12) / 1.0, (G.z - .95) / 1.05) - .315) - .008, .02) * near(3.05 - G.x, .1)
    chest = near(np.abs((G.x - 4.08) * .95 + (G.z - 1.55) * .3) - .14, .04) * near(np.abs(G.z - 1.5) - .52, .05)
    belly = near(np.abs(G.z - (.86 + .33 * (G.x - 3.1))) - .06, .02) * near(np.abs(G.x - 3.55) - .34, .04)
    back = near(np.abs(np.hypot(G.x - 3.62, G.z - 1.62) - .20) - .055, .02) * near(1.60 - G.z, .1)
    B = B - .035 * np.maximum(np.maximum(chest, belly), back * 0) * curls(G.x * .9 + G.z * .3, G.z, .082)
    legs = [chain(G, [(3.02, .16, .95, .23), (2.98, .16, .62, .125), (2.84, .16, .40, .072), (2.94, .16, .14, .062)], k=.04), chain(G, [(3.34, -.04, .98, .24), (3.54, -.06, .64, .13), (3.66, -.06, .42, .072), (3.72, -.06, .14, .062)], k=.04),
            chain(G, [(4.0, -.08, 1.28, .19), (4.30, -.12, 1.36, .105), (4.44, -.12, 1.06, .064), (4.33, -.12, .84, .055)], k=.04), chain(G, [(4.02, .14, 1.50, .18), (4.32, .14, 1.62, .10), (4.38, .14, 1.90, .062), (4.42, .14, 2.08, .055)], k=.04)]
    L = join(join(legs[0], legs[1], .01), join(legs[2], legs[3], .01), .01)
    hoof = np.minimum(np.minimum(box(G, (2.97, .16, .06), (.10, .08, .06), .02), box(G, (3.76, -.06, .06), (.10, .08, .06), .02)), np.minimum(box(moved(G, (4.29, -.12, .76), pitch=20), (0, 0, 0), (.07, .07, .085), .02), box(moved(G, (4.42, .14, 2.17), pitch=-6), (0, 0, 0), (.07, .07, .085), .02)))
    head = chain(G, [(3.86, -.05, 2.10, .165), (3.70, -.08, 1.94, .135), (3.62, -.08, 1.70, .098), (3.60, -.08, 1.63, .092)], .85, k=.05)
    head = join(head, egg(G, (3.80, -.17, 1.98), (.10, .05, .13)), .03)
    head = head - .008 * near(np.abs(np.mod((G.z - 1.66) * 16 - G.x * 5, 1) - .5) - .15, .1) * near(np.abs(G.z - 1.80) - .06, .02) * near(3.72 - G.x, .04)
    head = cut(cut(head, egg(G, (3.56, -.155, 1.645), (.028, .03, .02)), .006), chain(G, [(3.50, -.17, 1.585, .008), (3.67, -.17, 1.60, .008)]), .006)
    brow, eye, pup = chain(G, [(3.60, -.18, 2.0, .014), (3.67, -.205, 2.055, .018), (3.79, -.195, 2.05, .012)]), egg(G, (3.685, -.185, 2.005), (.052, .03, .028)), egg(G, (3.68, -.212, 2.005), (.017, .008, .02))
    mane = chain(G, [(3.98, -.02, 2.16, .12), (4.12, .0, 1.98, .12), (4.18, .02, 1.72, .11), (4.14, .02, 1.50, .08)], .8) - .03 * curls(G.x + G.z * .2, G.z, .075)
    ear, horn = egg(moved(G, (3.92, -.10, 2.24), pitch=72), (0, 0, 0), (.13, .04, .055)), chain(G, [(3.76, -.05, 2.23, .055), (3.56, -.06, 2.20, .05), (3.38, -.06, 2.22, .036), (3.28, -.06, 2.33, .012)])
    btail = chain(G, bend([(2.86, .22, .98, .035), (3.06, .24, .62, .03), (3.18, .24, .36, .05), (3.20, .24, .12, .045)])) - .008 * ridges(G.x + .3 * G.z, .022)
    out = [(B, SLATE, .05), (L, SLATE, .05), (hoof, HOOF, .01), (mane, BLUE, .02), (head, SLATE, .03), (ear, SLATE, .01), (horn, GOLD, .01), (brow, SLATE, .004), (eye, WHITE, .003), (pup, BLACK, .001), (btail, HOOF, .01)]
    # the lion strides up from the left and bites; its face looks out
    y = -.22
    T = chain(G, [(1.42, y, 1.02, .22), (1.75, y, 1.06, .20), (2.20, y, 1.12, .215), (2.62, y, 1.24, .28), (2.86, y, 1.32, .25)], .75, k=.14)
    T = join(T, egg(G, (1.50, y - .10, .96), (.29, .16, .31)), .05)
    T = join(T, egg(G, (2.64, y - .13, 1.18), (.23, .15, .30)), .05) - .016 * ribs(G, 1.86, 2.44, .95, 1.30, 6)
    T = T - .02 * near(np.abs(np.hypot(G.x - 1.42, G.z - .98) - .20) - .006, .014) * near(1.34 - G.x, .1) - .02 * near(np.abs(np.hypot(G.x - 2.60, G.z - 1.14) - .155) - .005, .012)
    P = [chain(G, [(1.72, .02, .94, .20), (1.90, .02, .62, .125), (1.76, .02, .38, .072), (1.86, .02, .13, .066)], k=.05), chain(G, [(1.44, y - .12, .92, .20), (1.32, y - .13, .62, .135), (1.10, y - .13, .40, .078), (1.14, y - .13, .13, .070)], k=.05),
         chain(G, [(2.66, y - .15, 1.08, .165), (2.72, y - .18, .96, .12), (2.98, y - .20, .90, .088), (3.22, y - .20, .95, .082)], k=.05)]
    shin = .010 * near(np.abs(np.sin((G.z * .8 + G.x * .5) * 24)) - .25, .2) * near(np.abs(G.z - .30) - .13, .05)
    leg = join(join(P[0], P[1], .01), P[2], .02) - shin
    feet = [foot(G, 2.0, .02, .085), foot(G, 1.28, y - .13, .085), foot(moved(G, (3.34, y - .20, .98), pitch=-14), 0, 0, 0)]
    pad, claw = join(join(feet[0][0], feet[1][0], .005), feet[2][0], .005), np.minimum(np.minimum(feet[0][1], feet[1][1]), feet[2][1])
    fringe = chain(G, [(1.92, y - .06, .90, .05), (2.30, y - .06, .88, .06), (2.62, y - .06, .92, .05)], .8) - .02 * ridges(G.x + .4 * G.z, .06, 1.2)
    tail = chain(G, bend([(1.26, y, 1.10, .055), (1.05, y, .98, .042), (.95, y, .62, .036), (.76, y, .30, .034), (.52, y, .22, .034), (.38, y, .36, .032)]))
    tuft = chain(G, [(.38, y, .40, .045), (.35, y, .52, .072), (.37, y, .68, .012)]) - .012 * ridges(G.x + .1 * G.z, .035)
    hx, hz = 3.10, 1.42
    M = egg(G, (2.90, y + .0, 1.46), (.50, .17, .46)) - .05 * locks(G, (hx, hz), .115)
    M2 = egg(G, (3.02, y - .07, 1.44), (.38, .15, .37)) - .04 * locks(G, (hx, hz), .115)
    return out + [(T, TAWNY, .03), (tail, TAWNY, .02), (tuft, DARK, .01), (fringe, MANE, .02), (M, MANE, .03), (M2, (186, 126, 66), .02), (leg, TAWNY, .05), (pad, TAWNY, .02), (claw, WHITE, .003)] + lion_face(G, hx, y - .27, hz, 1.30)


def horned_lion(G):
    """The rearing beast that the royal hero stabs, facing left; it stands about 2 m high."""
    T = chain(G, [(1.80, 0, .84, .24), (1.74, 0, 1.12, .19), (1.62, 0, 1.38, .24), (1.56, 0, 1.62, .20)], .8, k=.12) - .012 * ribs(moved(G, (0, 0, 0)), 1.5, 1.95, .95, 1.35, 5, 0)
    T = join(T, egg(G, (1.84, -.10, .84), (.22, .16, .26)), .04)
    L = [chain(G, [(1.86, .10, .82, .19), (2.04, .10, .60, .11), (1.90, .10, .36, .066), (2.0, .10, .12, .06)], k=.04), chain(G, [(1.72, -.12, .78, .19), (1.66, -.14, .54, .115), (1.50, -.14, .34, .066), (1.55, -.14, .12, .06)], k=.04),
         chain(G, [(1.56, .08, 1.42, .14), (1.30, .08, 1.42, .08), (1.06, .08, 1.28, .056)], k=.04), chain(G, [(1.58, -.12, 1.28, .15), (1.32, -.16, 1.06, .085), (1.06, -.16, .92, .056)], k=.04)]
    legs = join(join(L[0], L[1], .01), join(L[2], L[3], .01), .01)
    m = moved(G)
    m.x = -G.x
    F = [foot(m, -1.88, .10, .085, .85), foot(m, -1.43, -.14, .085, .85), foot(m, -.96, .08, 1.26, .75), foot(m, -.96, -.16, .90, .75)]
    pad, claw = np.minimum(np.minimum(F[0][0], F[1][0]), np.minimum(F[2][0], F[3][0])), np.minimum(np.minimum(F[0][1], F[1][1]), np.minimum(F[2][1], F[3][1]))
    neck = chain(G, [(1.60, 0, 1.56, .22), (1.52, 0, 1.82, .18)], .85) - .035 * locks(G, (1.36, 1.86), .09)
    head = join(egg(G, (1.44, 0, 1.90), (.17, .14, .14)), box(G, (1.26, 0, 1.90), (.10, .09, .055), .04), .05)
    head = join(head, chain(G, [(1.38, -.02, 1.80, .06), (1.24, -.02, 1.70, .045)]), .04)
    head = head - .008 * ridges(G.x * .6 + G.z, .03) * near(np.abs(G.x - 1.27) - .06, .02)
    eye, pup, brow = egg(G, (1.36, -.125, 1.945), (.035, .025, .02)), egg(G, (1.355, -.145, 1.945), (.012, .008, .014)), chain(G, [(1.30, -.12, 1.965, .010), (1.37, -.14, 1.985, .013), (1.42, -.13, 1.955, .010)])
    fang = np.minimum(chain(G, [(1.22, -.08, 1.86, .013), (1.22, -.09, 1.79, .004)]), chain(G, [(1.24, -.05, 1.73, .012), (1.23, -.06, 1.79, .004)]))
    ear, horn = egg(moved(G, (1.54, -.10, 2.05), pitch=70), (0, 0, 0), (.10, .03, .045)), chain(G, [(1.44, -.05, 2.03, .036), (1.52, -.05, 2.15, .036), (1.66, -.05, 2.18, .032), (1.76, -.05, 2.09, .024), (1.73, -.05, 2.01, .010)]) - .005 * np.cos((G.x - G.z) * 150)
    tail = chain(G, bend([(2.02, .06, .80, .04), (2.18, .06, .68, .032), (2.22, .06, .36, .045), (2.14, .06, .18, .05), (2.05, .06, .20, .02)])) - .006 * ridges(G.z, .05)
    a = np.arctan2(G.z - 1.32, G.x - 1.60)
    r = np.hypot(G.x - 1.60, G.z - 1.32)
    fan = np.maximum(np.maximum(np.abs(a - .62) - .42 - .0 * r, r - .74 - .05 * np.cos((a - .2) * 62)), .08 - r) * .5
    wing = np.maximum(fan, np.abs(G.y + .13) - .045 - .022 * ridges(a, .1) - .02 * near(.36 - r, .02) * -1)
    return [(T, TAWNY, .04), (legs, TAWNY, .04), (pad, TAWNY, .02), (claw, WHITE, .003), (tail, TAWNY, .02), (wing, (96, 140, 150), .01), (neck, MANE, .03), (head, TAWNY, .03), (brow, TAWNY, .004), (eye, WHITE, .003), (pup, BLACK, .001), (fang, WHITE, .002), (ear, TAWNY, .01), (horn, GOLD, .006)]


def sphinx(G):
    """Seated, facing right, one paw raised, with a king's crowned head."""
    T = chain(G, [(-.26, 0, .20, .16), (-.10, 0, .36, .15), (.08, 0, .54, .13)], .8, k=.08)
    T = join(T, egg(G, (-.26, -.07, .19), (.18, .11, .17)), .03) - .01 * ribs(G, -.2, .12, .25, .5, 4)
    legs = join(join(chain(G, [(-.24, -.10, .10, .07), (.02, -.10, .045, .045), (.12, -.10, .04, .045)]), chain(G, [(.10, .06, .46, .08), (.15, .06, .24, .048), (.16, .06, .05, .04), (.26, .06, .035, .038)]), .01), chain(G, [(.12, -.08, .48, .08), (.28, -.10, .40, .046), (.40, -.10, .54, .036), (.44, -.10, .60, .04)]), .01)
    tail = chain(G, bend([(-.40, .03, .14, .03), (-.56, .03, .20, .024), (-.58, .03, .46, .022), (-.66, .03, .58, .036)]))
    a, r = np.arctan2(G.z - .46, .06 - G.x), np.hypot(G.x - .06, G.z - .46)
    fan = np.maximum(np.maximum(np.abs(a - .85) - .5, r - .58 - .04 * np.cos(a * 50)), .04 - r) * .5
    wing = np.maximum(fan, np.abs(G.y + .10) - .03 - .02 * ridges(a, .125))
    return [(T, TAWNY, .03), (legs, TAWNY, .03), (tail, TAWNY, .01), (wing, (96, 140, 150), .01)] + man_head(G, mirror(G), (.13, 0, .80), .44, .42)


def king(G):
    """The king on his high throne, feet on a stool, staff and lotus in his hands. About 1.5 m high as drawn, seated."""
    M = mirror(G)
    seat = [(box(G, (-.14, 0, .60), (.24, .24, .03), .01), RED, .004), (box(moved(G, (-.38, 0, .86), pitch=-4), (0, 0, 0), (.025, .24, .32), .015), RED, .004)]
    for x in (-.34, .06):
        leg = chain(M, [(x, .20, .58, .030), (x, .20, .14, .026)])
        for z in (.18, .23, .28, .44, .49):
            leg = join(leg, egg(M, (x, .20, z), (.045, .045, .02)), .006)
        seat.append((leg, GOLD, .006))
        seat.append((join(egg(M, (x + .02, .20, .035), (.06, .045, .035)), chain(M, [(x, .20, .12, .03), (x, .20, .04, .035)]), .02), GOLD, .01))
    seat.append((box(G, (.32, 0, .06), (.15, .16, .055), .015) - .006 * ridges(G.x, .06), GOLD, .004))
    thigh = chain(M, [(-.16, .09, .72, .13), (.14, .09, .70, .105), (.22, .08, .62, .095)], k=.05)
    shin = chain(G, [(.20, 0, .62, .13), (.27, 0, .36, .12), (.30, 0, .19, .135)], 1.0, k=.05)
    robe = join(thigh, shin, .06) - .011 * near(G.x + .02, .1) ** 0 * ridges((G.x - .26) * 1.0 + .28 * (G.z - .4) * -np.sign(.3), .036, 1.0) * near(G.z - .62, .1) - .008 * np.abs(np.sin((G.z * .8 + G.x * .55) * 44)) * near(.60 - G.z, .06)
    trunk = join(chain(G, [(-.18, 0, .74, .17), (-.16, 0, .96, .155), (-.12, 0, 1.12, .13)], 1.15, k=.08), egg(M, (-.12, .15, 1.12), (.11, .10, .10)), .06)
    a = np.arctan2(G.z - 1.14, G.x + .10)
    trunk = trunk - .008 * np.abs(np.sin(a * 13)) * near(1.08 - G.z, .06) * -1
    near_arm = chain(G, [(-.12, -.21, 1.10, .085), (-.04, -.25, .90, .095), (.12, -.23, .88, .105)], k=.05)
    drop = chain(G, [(-.02, -.23, .86, .10), (.06, -.22, .72, .075), (.07, -.21, .62, .035)], .55, k=.05)
    sleeve = join(near_arm, drop, .06) - .010 * np.abs(np.sin((np.hypot(G.x + .22, G.z - 1.16)) * 62))
    far_arm = chain(G, [(-.08, .16, 1.10, .08), (.06, .16, .98, .08), (.16, .14, 1.0, .085)], k=.05)
    hand = join(join(chain(G, [(.12, -.23, .88, .038), (.25, -.23, .92, .032)]), egg(G, (.29, -.23, .93), (.045, .035, .035)), .02), join(chain(G, [(.16, .14, 1.0, .036), (.30, .12, 1.10, .03)]), egg(G, (.335, .11, 1.12), (.04, .035, .04)), .02), .001) - .004 * ridges(G.z, .018)
    staff = chain(G, [(.36, .10, .12, .014), (.345, .10, 1.42, .014)])
    knob = egg(G, (.345, .10, 1.44), (.028, .028, .028))
    stem = chain(G, [(.27, -.25, .80, .006), (.31, -.25, 1.06, .006)])
    bud = np.minimum(egg(G, (.315, -.25, 1.11), (.022, .022, .05)), np.minimum(chain(G, [(.31, -.25, 1.06, .012), (.275, -.25, 1.13, .005)]), chain(G, [(.31, -.25, 1.06, .012), (.355, -.25, 1.13, .005)])))
    shoe = join(chain(M, [(.28, .07, .15, .045), (.42, .07, .135, .036)]), chain(M, [(.28, .07, .19, .04), (.28, .07, .15, .045)]), .01)
    return seat + [(far_arm, PURPLE, .03), (robe, PURPLE, .04), (trunk, PURPLE, .05), (sleeve, PURPLE, .02), (hand, SKIN, .004), (staff, GOLD, .001), (knob, GOLD, .002), (stem, GREEN, .001), (bud, (150, 190, 200), .001), (shoe, GOLD, .006)] + man_head(G, M, (-.05, 0, 1.40), .52, .62)


def donkey(G):
    """The strong ass that the Indians bring: big head, long ears, short stiff mane, a tuft on the tail."""
    M = mirror(G)
    trunk = join(join(egg(G, (.34, 0, .92), (.36, .24, .31)), egg(G, (-.10, 0, .92), (.52, .26, .30)), .12), egg(G, (-.48, 0, .96), (.33, .25, .29)), .12)
    a, b, hoof = four(M, (.40, .80), (-.52, .85), .14, .055)
    neck = chain(G, [(.44, 0, 1.00, .22), (.66, 0, 1.24, .155), (.80, 0, 1.42, .125)], .62, k=.08)
    head = join(chain(G, [(.80, 0, 1.47, .14), (.98, 0, 1.33, .122), (1.18, 0, 1.12, .085)], .74, k=.05), egg(G, (1.21, 0, 1.10), (.08, .065, .075)), .03)
    ear = egg(moved(M, (.74, .07, 1.70), pitch=-14), (0, 0, 0), (.042, .03, .175))
    eye = egg(M, (.96, .09, 1.42), (.026, .014, .02))
    mane = chain(G, [(.36, 0, 1.22, .032), (.56, 0, 1.42, .04), (.74, 0, 1.59, .036)], .5) - .008 * ridges(G.x + G.z, .04)
    tail = chain(G, [(-.78, 0, 1.08, .035), (-.86, 0, .86, .028), (-.86, 0, .62, .03), (-.85, 0, .46, .055), (-.85, 0, .36, .02)])
    strap = np.maximum(np.abs(head) - .012, np.abs((G.x - 1.08) * .72 - (G.z - 1.22) * .69) - .014)
    return [(trunk, GREY, .06), (a, GREY, .07), (b, GREY, .09), (hoof, HARD, .015), (neck, GREY, .12), (head, FACE, .05), (ear, GREY, .02), (eye, BLACK, .004), (mane, DARK, .01), (tail, DARK, .03), (strap, GOLD, .003)]


GROUPS = {'donkey': (donkey, (-1.0, -.4, -.01), (1.4, .4, 1.95), .008), 'lionbull': (lion_and_bull, (.25, -.98, -.02), (4.62, .30, 2.46), .0105), 'griffin': (horned_lion, (.72, -.36, -.02), (2.34, .30, 2.26), .008),
          'sphinx': (sphinx, (-.74, -.24, -.01), (.52, .24, 1.16), .0045), 'king': (king, (-.46, -.36, -.01), (.52, .32, 2.0), .0055)}
