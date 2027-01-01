#!/usr/bin/env python3
"""Animals of the cloud forest: cocks-of-the-rock and a trainbearer.

    python3.13 tools/places/machu-picchu/forest_beasts.py [name ... | pack]   # writes crew-forest.glb, -colour.webp, -form.webp; then node tools/places/pack.mjs on the .glb

What is known: Andean bears live all over the sanctuary today (WCS, 2017) and eat bromeliads, plants of the pineapple family (Mongabay, 2022); the
Andean cock-of-the-rock and the black-tailed trainbearer are recorded there. Sizes and colours follow the living animals. That they were here about
1400, and where each one is, is ours.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..')]
os.environ.setdefault('PEOPLE_WORK', os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-forest'))
import importlib.util  # noqa: E402

_s = importlib.util.spec_from_file_location('mp_people', os.path.join(HERE, 'people.py'))
N = importlib.util.module_from_spec(_s)
_s.loader.exec_module(N)
P0 = T = getattr(N, 'P0', N)  # T: the name look.py asks for
P0.STEM = 'crew-forest'
DARK = (12, 10, 10)
RED, CINNAMON = (208, 72, 28), (98, 64, 44)
BLACK, SILVER = (20, 19, 23), (172, 178, 186)


def plume(u, v, a, b, barbs=7):
    """Feathers in rows, each lying over the next, like tiles: u across, v towards the tail, a and b their width and length. Height 0..1, and the fine rays."""
    q = v / b
    r = np.floor(q)
    x = u / a + .5 * np.mod(r, 2)
    x = x - np.floor(x) - .5
    t = q - r
    edge = np.clip((t - (1 - 1.7 * x * x)) / .16, -1, 0)  # the round tip of the feather above
    lift = np.clip(t * .75 + .25, 0, 1) * (1 + np.minimum(edge + 1, 0)) - .45 * np.clip(edge + 1, 0, 1)
    return lift, np.abs(np.sin(np.pi * barbs * (np.abs(x) * 1.15 + t * .55)))


def blade(G, a, b, wide, thick, k=.35):
    """One long feather from a to b, flat in the plane that holds y."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    n = float(np.sqrt((d ** 2).sum()))
    d = d / n
    px, py, pz = G.x - a[0], G.y - a[1], G.z - a[2]
    h = np.clip((px * d[0] + py * d[1] + pz * d[2]) / n, 0, 1)
    qx, qy, qz = px - h * n * d[0], py - h * n * d[1], pz - h * n * d[2]
    up = np.array([-d[2], 0, d[0]])
    up = up / np.sqrt((up ** 2).sum())
    v = qx * up[0] + qz * up[2]
    u = np.sqrt(np.maximum(qx * qx + qy * qy + qz * qz - v * v, 0))
    w = wide * (k + (1 - k) * np.sin(np.pi * np.clip(h * .86 + .12, 0, 1)) ** .6)
    return (np.sqrt((u / w) ** 2 + (v / thick) ** 2) - 1) * thick * .8


def rockbird(G, male, lean=0, turn=0, open_=0.):
    """An Andean cock-of-the-rock, 32 cm from bill to tail. The male's crest is a disc that hides the bill; silver feathers lie over its black wings.
    lean: how far it bows; turn: where it looks; open_: how far it lifts its wings."""
    from sculpt import chain, egg, join, mirror, moved, ridges
    b = RED if male else CINNAMON
    T = moved(G, (.004, 0, .062), pitch=-lean)  # all above the legs leans together
    T = moved(T, (-.004, 0, -.090))  # it sits low on its legs
    B = moved(T, (-.006, 0, .138), pitch=44)
    S = mirror(B)
    ang = np.arctan2(B.y, B.z)
    wob = .0008 * np.sin(B.x * 210 + 3 * np.sin(ang * 5)) + .0006 * np.sin(ang * 13 + B.x * 90)
    lift, ray = plume(ang * .052 + wob, -B.x + 1.6 * wob, .0088, .0100, 5)
    soft = np.clip((B.x + .10) / .05, 0, 1)
    body = join(egg(B, (.000, 0, -.002), (.092, .056, .058)), egg(B, (.050, 0, -.004), (.056, .053, .055)), .03)
    body = join(body, egg(B, (-.078, 0, .004), (.046, .034, .031)), .03) - (.0008 * lift + .0004 * ray + .8 * wob) * soft
    body = join(body, egg(S, (-.022, .024, -.050), (.040, .026, .026)), .02)  # loose feathers over the thighs
    N = moved(moved(T, (.066, 0, .222), yaw=turn), (-.066, 0, -.222))
    HA = np.arctan2(N.y, N.z - .23)
    hl, hr = plume(HA * .036, -(N.x - N.z * .6), .0075, .0075, 5)
    head = join(egg(N, (.078, 0, .236), (.040, .0335, .0355)), egg(N, (.052, 0, .206), (.044, .044, .046)), .035) - .0004 * hl - .0003 * hr
    X, Z = N.x - .101, N.z - .2585
    if male:  # hair-fine feathers that stand in a round fan from the tip of the bill to the nape, and all but hide the bill
        R, A = np.sqrt((X / 1.16) ** 2 + (Z / .98) ** 2), np.arctan2(Z, X)
        rim = .0475 + .0007 * np.sin(A * 37) + .0005 * np.sin(A * 83 + 1)
        hair = np.sin(A * 95 + 3 * np.sin(R * 90)) * np.clip(R / .02, 0, 1)
        fan = np.sqrt((np.maximum(R - rim + .010, 0)) ** 2 + np.maximum(np.abs(N.y) - (.0115 - .0085 * np.clip(R / .047, 0, 1) ** 1.6), 0) ** 2)
        crest = np.maximum(np.maximum(R - rim, np.abs(N.y) - (.0185 - .0155 * np.clip(R / .048, 0, 1) ** .8)) * .8, 0 * fan - .02) - .0004 * hair
        crest = np.maximum(crest, -(N.z - .214 - .25 * np.maximum(N.x - .10, 0)))
        head = join(head, crest, .012)
    else:
        crest = egg(moved(N, (.106, 0, .264), pitch=24), (0, 0, 0), (.027, .0085, .017)) - .0010 * ridges(N.y + N.z * .1, .004)
    bill = chain(N, [(.108, 0, .230, .0115), (.128, 0, .2275, .0080), (.147, 0, .2185, .0030)], k=.004)
    eye, ring, pupil = ((N.x - .0990, np.abs(N.y) - .0275, N.z - .2425)), .0068, .0046
    ball = lambda r, out=0.: np.sqrt(eye[0] ** 2 + ((eye[1] + .0028 - out) * 1.0) ** 2 + eye[2] ** 2) - r
    # the wing: rows of short feathers over long ones
    W = moved(S, (-.010, .050 + .010 * open_, .004), yaw=5 + 26 * open_, roll=-8 - 26 * open_)
    wl, wr = plume(W.z + .3 * W.x, -W.x, .0145, .0155)
    wing = egg(W, (-.004, 0, .000), (.068, .0125, .036)) - .0013 * wl - .0004 * wr
    long_ = None
    for i in range(7):
        f = blade(W, (-.018, .004 - .0010 * i, .024 - .0082 * i), (-.118 + .0055 * i, -.004 - .0012 * i, .010 - .0062 * i), .0092, .0016)
        long_ = f if long_ is None else np.minimum(long_, f)
    long_ = long_ - .0003 * np.abs(np.sin(np.pi * (W.z * 1.2 - W.x * .8) / .0028))
    back = None
    for i, (z0, y0) in enumerate(((.052, .016), (.048, .030), (.038, .043))):
        f = blade(S, (.018, y0, z0 + .008), (-.096 + .010 * i, y0 + .003, z0 - .022), .0165, .0040, .8)
        back = f if back is None else np.minimum(back, f)
    back = back - .0004 * np.abs(np.sin(np.pi * (S.y - S.x * .55) / .0030))
    tail = None
    Q = moved(T, (-.074, 0, .076), pitch=47)
    for i, y in enumerate((-.021, -.0125, -.004, .004, .0125, .021)):
        f = blade(Q, (.02, y * .45, .001 * (3 - abs(i - 2.5))), (-.112, y * 1.35, -.001 * abs(i - 2.5)), .0098, .0017, .7)
        tail = f if tail is None else np.minimum(tail, f)
    tail = tail - .0003 * np.abs(np.sin(np.pi * (np.abs(Q.y) - Q.x * .5) / .0030))
    M = mirror(G)
    leg = chain(M, [(.010, .021, .080, .0135), (.022, .023, .036, .0062), (.016, .024, .008, .0056)], k=.006) - .0006 * ridges(M.z, .0060)
    toe = np.minimum.reduce([chain(M, [(.014, .024, .0065, .0050), (.014 + .022 * np.cos(a), .024 + .016 * np.sin(a), .0085, .0044), (.014 + .036 * np.cos(a), .024 + .022 * np.sin(a), -.003, .0022)], k=.003) for a in (-.55, 0, .55, 3.14)])
    dark = BLACK if male else (84, 44, 27)
    return [(body, b, .02, lift), (head, b, .02, hl), (crest, (226, 82, 24) if male else (92, 58, 40), .006), (wing, dark, .003, wl), (tail, dark, .003), (long_, dark, .002),
            (back, SILVER if male else (96, 62, 42), .002), (bill, (236, 150, 40) if male else (58, 44, 36), .002), (leg, (232, 142, 38) if male else (176, 120, 56), .002), (toe, (222, 134, 36) if male else (166, 112, 52), .001),
            (ball(ring), (244, 198, 90) if male else (206, 206, 196), .001), (ball(pupil, .0040), DARK, .0003)]


def trainbearer(G):
    """A black-tailed trainbearer in the air: a green hummingbird with a throat that flashes, and a forked tail longer than itself."""
    from sculpt import chain, egg, join, mirror, moved
    M, g = mirror(G), (48, 112, 52)
    B = moved(G, (0, 0, 0), pitch=52)
    lift, ray = plume(np.arctan2(B.y, B.z) * .013, -B.x, .0042, .0042, 4)
    body = join(egg(B, (0, 0, 0), (.031, .0125, .0140)), egg(B, (-.024, 0, .001), (.017, .0075, .0075)), .010) - .0006 * lift
    head = join(egg(G, (.0225, 0, .0375), (.0128, .0112, .0112)), egg(G, (.014, 0, .026), (.012, .0105, .012)), .010) - .0003 * lift
    bill = chain(G, [(.032, 0, .038, .0025), (.043, 0, .0392, .0016), (.054, 0, .0398, .0009)], k=.002)
    tail = None
    for i, (n, w) in enumerate(((.150, .0062), (.112, .0056), (.080, .0052), (.056, .0050))):
        a = blade(M, (-.018, .0035, -.026), (-.018 - .30 * n, .0035 + (.17 - .02 * i) * n, -.026 - .93 * n), w, .0013, .6)
        tail = a if tail is None else np.minimum(tail, a)
    W = moved(M, (.004, .009, .0265), yaw=6, roll=4)
    t = np.clip((W.y + .002) / .060, 0, 1)  # one swept sickle of stiff feathers, held together
    lead = .0075 - .003 * np.cos(t * 6) - .021 * t ** 2.2
    chord = .0215 * (1 - t ** 2.4) ** .7 * (.72 + .5 * np.exp(-((t - .30) / .28) ** 2)) + .0016
    nick = .0011 * np.abs(np.sin(t * 28))
    wing = np.maximum.reduce([(W.x - lead) * .85, (lead - chord + nick - W.x) * .75, W.y - .0585, -W.y - .003, np.abs(W.z + .0025 * t ** 2 - .10 * np.maximum(lead - W.x, 0) ** 1.0 * .5) - (.0010 + .0012 * np.exp(-np.maximum(lead - W.x, 0) / .003) * (1 - t))]) - .0002 * np.abs(np.sin(t * 28))
    ex, ey, ez = G.x - .0275, np.abs(G.y) - .0098, G.z - .0402
    gorget = egg(G, (.0275, 0, .0325), (.0082, .0088, .0068))
    belly = egg(B, (.004, 0, -.0045), (.024, .0105, .0115))
    return [(body, g, .006, lift), (head, g, .006, lift), (gorget, (70, 186, 120), .003, lift), (belly, (96, 122, 84), .004, lift), (tail, (30, 34, 44), .003), (wing, (66, 60, 70), .002), (bill, (18, 16, 16), .001), (np.sqrt(ex * ex + ey * ey + ez * ez) - .0025, DARK, .0004)]


BEASTS = {'cock': (lambda G: rockbird(G, True, lean=20, turn=14, open_=.30), (-.21, -.12, -.008), (.21, .12, .34), .00205, 160000), 'cock2': (lambda G: rockbird(G, True, lean=-4, turn=-32), (-.20, -.11, -.008), (.20, .11, .34), .00205, 160000),
          'hen': (lambda G: rockbird(G, False, lean=2, turn=24), (-.20, -.11, -.008), (.20, .11, .34), .00205, 140000), 'trainbearer': (trainbearer, (-.10, -.085, -.18), (.062, .085, .062), .00105, 120000)}


def sculpted(name):
    from sculpt import Grid, Points, fast_simplification, join, marching_cubes
    fn, lo, hi, step, keep = BEASTS[name]
    G, D = Grid(lo, hi, step), None
    for p in fn(G):
        D = p[0] if D is None else join(D, p[0], p[2])
    v, f, _, _ = marching_cubes(np.broadcast_to(D, G.shape).astype(np.float32), 0., spacing=(step,) * 3)
    v, f = (v + G.lo).astype(np.float32), f.astype(np.int32)
    if len(f) > keep:
        v, f = fast_simplification.simplify(v, f, target_count=keep, agg=4)
    v, f = np.asarray(v, float), np.asarray(f, int)
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    if np.einsum('ij,ij->i', a - v.mean(0), np.cross(b - a, c - a)).sum() < 0:
        f = f[:, ::-1]
    P = fn(Points(v.astype(np.float32)))
    far = np.stack([np.broadcast_to(np.asarray(p[0]).reshape(-1), len(v)) for p in P])
    paints, own = np.array([p[1] for p in P], float), far.argmin(0)
    soft = np.array([paints[i].max() > 40 and i < 2 for i in range(len(P))])  # coats run into each other; eyes, feet and long feathers do not
    w = np.exp(-np.clip(far - far.min(0), 0, None) / .004) * soft[:, None]
    rgb = np.where(soft[own][:, None], (w.T @ paints) / np.maximum(w.sum(0), 1e-9)[:, None], paints[own])
    tile = np.zeros(len(v))
    for i, p in enumerate(P):  # each feather is a little darker where it comes out from under the next
        if len(p) > 3:
            tile = np.where(own == i, np.broadcast_to(p[3], len(v)), tile)
    rgb = rgb * (.80 + .27 * np.clip(tile, 0, 1) + .14 * (tile == 0))[:, None]
    x, y, z = v.T
    if name == 'trainbearer':
        throat = (own < 2) & (x > .012) & (z < .036) & (z > .012) & (x + (z - .024) > .014)
        rgb = np.where(throat[:, None], np.array((58, 214, 120.)) * (.6 + .5 * np.clip(tile, 0, 1))[:, None], rgb)
        rgb = np.where(((own < 2) & (x < 0) & (z < -.004) & ~throat)[:, None], rgb * (.9, .92, .8) + (14, 10, 6), rgb)
    else:
        rgb = np.where((own < 2)[:, None], rgb * (1 + .10 * np.clip((z - .12) / .1, -1, 1) + .10 * np.sin(x * 900 + 5 * np.sin(y * 300 + z * 240)))[:, None], rgb)
    return [dict(v=v, t=f, rgb=np.clip(rgb, 0, 255), name=name)]


def build(name, who):
    return sculpted(name)


P0.LOW.update(cock=5200, cock2=5200, hen=4600, trainbearer=3000)
PEOPLE = {n: dict(beast=True) for n in BEASTS}
P0.PEOPLE, P0.build = PEOPLE, build

if __name__ == '__main__':
    P0.main(sys.argv[1:])
