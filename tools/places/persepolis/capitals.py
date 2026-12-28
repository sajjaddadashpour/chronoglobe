"""Paint for the finely sculpted column capitals (tools/places/pieces.py asks for it).

Colour on these capitals is our guess: the visitor can switch it off and see the bare stone. The colours are those of our own
earlier capitals (sculptures.py). Places are measured on the sculpted models, in metres: a along the animal from the middle, y up, w to the side.
"""
import numpy as np

AZURE, DEEP, NIGHT, BLUE, GOLD, RED, SKIN, WHITE, BLACK, AMBER, MUZZLE, TAWNY = (104, 142, 178), (46, 72, 122), (36, 45, 64), (62, 100, 156), (214, 160, 62), (176, 58, 42), (222, 178, 142), (255, 255, 255), (46, 42, 44), (222, 150, 60), (92, 84, 104), (214, 158, 88)


def line(a, y, pts):
    """Distance in the side view to a line through pts, and how far along it."""
    best, far, run = np.full(a.shape, 9.), np.zeros(a.shape), 0.
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        l = np.hypot(x1 - x0, y1 - y0)
        t = np.clip(((a - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / l ** 2, 0, 1)
        d = np.hypot(a - x0 - t * (x1 - x0), y - y0 - t * (y1 - y0))
        far = np.where(d < best, run + t * l, far)
        best = np.minimum(best, d)
        run += l
    return best, far


def body(a, y, w, C):
    """What both share: the hide, its rows of locks, and the hooves."""
    C[:] = AZURE
    C[(a < .19) & (y > .09) & (y < .665) & (w > .3)] = DEEP
    C[(a < .52) & (y > 1.015) & (y < 1.155) & (w > .2)] = DEEP
    d, _ = line(a, y, [(.745, 1.125), (.665, 1.0), (.62, .85), (.612, .612)])
    C[(d < .068) & (w > .3) & (y > .60)] = DEEP
    C[(a > .62) & (a < .952) & (y < .245) & (w > .2)] = GOLD


def breast(a, y, w, C, top):
    C[(a > 1.) & (w < np.interp(y, [.05, .15, .25, .35, .5], [.13, .15, .19, .205, .222])) & (y > .06) & (y < top)] = DEEP


def bull(P, relief):
    a, y, w = np.abs(P[..., 0]), P[..., 1], np.abs(P[..., 2])
    C = np.empty(P.shape, np.float32)
    body(a, y, w, C)
    breast(a, y, w, C, 1.2)
    middle = 1.475 - .425 * (a - .618)  # the collar slopes down towards the breast
    d = (y - middle) * .92
    mane = (d > .07) & (y < 1.95)
    C[mane & (w < .125) & (y > 1.745) & (a > 1.2)] = DEEP  # curls on the brow
    C[mane & (a < 1.12) & (w < np.interp(y, [1.4, 1.6, 1.8], [.13, .12, .1]))] = DEEP  # and down the neck
    q, _ = line(a, y, [(1.035, 1.75), (1.03, 1.6), (1.075, 1.46), (1.2, 1.375)])
    C[mane & (q < .034) & (w > .1)] = DEEP  # and behind the cheek
    C[(a * .8 - y * .6 > .43) & (y > 1.2)] = MUZZLE
    e = np.hypot((a - 1.362 + (y - 1.665) * .3) / .078, (y - 1.665 + (a - 1.362) * .25) / .048)
    C[(e < 1) & (w > .1)] = AMBER
    C[(np.hypot(a - 1.366, y - 1.665) < .031) & (w > .1)] = BLACK
    band = np.abs(d) < .088
    C[band] = RED
    C[band & (np.abs(d) > .056)] = GOLD
    C[(np.abs(d) < .05) & (relief > .10)] = GOLD  # the flowers on it
    C[(w > .13) & (y > np.interp(a, [1.0, 1.2, 1.32, 1.6], [1.85, 1.83, 1.93, 2.0])) & (a > 1.0)] = GOLD  # horns
    C[(w > .22) & (y > 1.825) & (a > 1.0)] = GOLD
    ear = (w > .225) & (y > 1.61) & (y < 1.81)
    C[ear] = AZURE
    C[ear & (e > 1) & (relief < .5) & (np.hypot((w - .33) / .085, (y - 1.715) / .042) < 1) & (a > 1.12)] = RED
    return C


def man(P, relief):
    a, y, w = np.abs(P[..., 0]), P[..., 1], np.abs(P[..., 2])
    C = np.empty(P.shape, np.float32)
    body(a, y, w, C)
    breast(a, y, w, C, .5)
    C[(a > np.interp(y, [.8, 1.0, 1.125, 1.28], [.70, .72, .77, .87])) & (y > .80 + .1 * np.clip(1.2 - a, 0, 1)) & (y < 1.28) & (w > .2)] = BLUE  # feathers
    hair = (y > 1.0) & (y < 1.60) & (a > .885) & (a < 1.32)
    C[hair & (y > np.interp(a, [.885, 1.0, 1.1, 1.2, 1.32], [1.28, 1.13, 1.03, 1.01, 1.03])) & (w > .12)] = NIGHT
    C[(a > 1.30) & (y < 1.59) & (y > .465) & (w < .262)] = NIGHT  # beard
    face = (a > 1.33) & (y < 1.60) & (w < np.interp(y, [1.24, 1.27, 1.33, 1.40, 1.48], [.0, .10, .145, .165, .178]))
    C[face] = SKIN
    C[(np.hypot((a - 1.268) / .058, (y - 1.40) / .115) < 1) & (w > .255)] = SKIN  # ear
    C[face & (np.abs(y - np.interp(w, [0, .04, .1, .17], [1.488, 1.505, 1.527, 1.495])) < .012)] = BLACK  # brows
    C[face & (np.hypot((w - .090) / .046, (y - 1.463) / .021) < 1)] = WHITE
    C[face & (np.hypot(w - .090, y - 1.463) < .019)] = BLACK
    C[face & (np.hypot(w / .052, (y - 1.325) / .024) < 1)] = (170, 84, 70)
    hat = y > 1.585
    C[hat] = WHITE  # the stone itself, as white felt or cloth
    C[hat & (y < 1.612)] = GOLD
    C[hat & (a > 1.0) & (a < 1.36) & (w > .1) & (y > 1.64) & (y < np.interp(a, [1.0, 1.28, 1.36], [1.855, 1.845, 1.87]))] = GOLD  # the horns, laid round the sides
    C[hat & (a >= 1.36) & (w > .025) & (y > np.interp(w, [.03, .18], [1.965, 1.645])) & (y < np.interp(w, [.045, .285], [1.985, 1.80]))] = GOLD  # and up to the front
    C[hat & (y > 1.965)] = RED
    C[hat & (y > 1.965) & (y < 2.035) & (relief > .10)] = GOLD
    C[hat & (y > 2.04)] = DEEP
    return C


def tube(P, pts):
    """Distance in space to a line through pts (a, w, y), as tools/places/film/capitals.py lists them."""
    q, best = np.stack([np.abs(P[..., 0]), np.abs(P[..., 2]), P[..., 1]], -1), np.full(P.shape[:-1], 9.)
    for p0, p1 in zip(np.array(pts, float), np.array(pts[1:], float)):
        t = np.clip(((q - p0) * (p1 - p0)).sum(-1) / ((p1 - p0) ** 2).sum(), 0, 1)
        best = np.minimum(best, np.linalg.norm(q - p0 - t[..., None] * (p1 - p0), axis=-1))
    return best


def lion(P, relief):
    """Red is the one colour with evidence: Schmidt found a piece of a tongue, and one with nostrils, still painted red (Persepolis I, p. 81)."""
    a, y, w = np.abs(P[..., 0]), P[..., 1], np.abs(P[..., 2])
    C = np.empty(P.shape, np.float32)
    C[:] = TAWNY
    qa, qy = np.maximum(a - .572, 0), np.maximum(np.abs(y - .5) - .035, 0)
    rim = (qa ** 2.6 + qy ** 2.6) ** (1 / 2.6) - .5
    C[(np.abs(rim + .012) < .022) & (a > .60) & (y > .30) & (w > .2) & (w < .50)] = GOLD  # the front edge of the block
    d, _ = line(a, y, [(1.572, 1.752), (1.505, 1.850), (1.405, 1.930), (1.25, 1.972), (1.08, 1.972), (.93, 1.932), (.80, 1.852), (.69, 1.735), (.612, 1.58), (.565, 1.42), (.525, 1.25), (.495, 1.06)])
    C[(d < .10) & (w < .056)] = DEEP  # comb of the mane
    C[tube(P, [(1.285, .290, 1.735), (1.215, .338, 1.620), (1.160, .362, 1.450), (1.130, .356, 1.270), (1.145, .318, 1.110), (1.215, .235, 1.000), (1.330, .100, .948)]) < np.interp(y, [.95, 1.1, 1.45, 1.62, 1.75], [.075, .092, .085, .062, .036])] = DEEP  # and the band behind the cheek
    C[(np.hypot((a - 1.115) / .058, (y - 1.607) / .078) < 1) & (w > .40)] = RED  # ear
    C[tube(P, [(1.385, .200, 1.745), (1.396, .216, 1.80), (1.400, .222, 1.845), (1.405, .235, 1.96), (1.355, .250, 2.085), (1.245, .265, 2.170), (1.11, .280, 2.180), (.995, .290, 2.115), (.940, .297, 2.02), (.960, .300, 1.945), (1.015, .300, 1.935)]) < np.interp(y, [1.72, 1.85, 2.0, 2.2], [.10, .125, .10, .095])] = GOLD  # horns
    t, near = (w - .222) * .669 - (a - 1.470) * .743, np.hypot(a - 1.470, w - .222) < .12
    C[near & (np.hypot(t / .076, (y - 1.474 + .25 * t) / .046) < 1)] = WHITE
    C[near & (np.hypot(t, y - 1.476) < .034)] = AMBER
    C[near & (np.hypot(t, y - 1.476) < .018)] = BLACK
    middle = 1.122 + .10 * np.clip(1.46 - a, 0, .2) - .02 * np.clip(a - 1.50, 0, .3)
    qa, qy = np.maximum(1.346 - a, 0), np.maximum(np.abs(y - middle) - .004, 0)
    gape = np.hypot(qa, qy) - .064  # below nought: inside the mouth
    C[(gape < .003) & (a > 1.2) & (a < 1.72)] = WHITE  # the small teeth along its rims
    C[((gape < -.018) | ((gape < -.002) & (w < .105))) & (a > 1.2) & (a < 1.72)] = RED  # tongue and mouth
    C[tube(P, [(1.768, .084, 1.281), (1.750, .110, 1.281), (1.716, .137, 1.293)]) < .021] = RED  # nostrils
    toe = np.array([(.205, 1.330), (.335, 1.440), (.482, 1.465), (.615, 1.365)])
    k = np.abs(w[..., None] - toe[:, 0]).argmin(-1)
    C[(y + .22 * (a - toe[k, 1] - .06) + 2.2 * (w - toe[k, 0]) ** 2 < .114) & (a > toe[k, 1] + .02)] = GOLD  # claws
    return C


PAINT = {'capital-bull': bull, 'capital-man': man, 'capital-lion': lion}
