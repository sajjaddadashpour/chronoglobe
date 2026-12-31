#!/usr/bin/env python3
"""An Andean bear at its meal, sculpted from the bones up, with a coat of real strands, and the bromeliad it eats.

    python3.13 tools/places/machu-picchu/bear.py          # writes crew-bear.glb, -colour.webp, -form.webp; then node tools/places/pack.mjs on the .glb

What is known: the only bear of South America; 1.2 to 2 m long, 70 to 90 cm at the shoulder, forelegs longer than hind legs, a blackish coat, pale marks
round the eyes and on the throat that differ on every bear (Wikipedia, "Spectacled bear"). It digs up bromeliads and eats the soft tissue at the base of
the leaves (BBC Wildlife on the study in Peru, 2025). This bear, its marks and its pose are ours.

The hair: some 70,000 strands lie on the skin. Colour, direction and shade are taken from them onto the light shape, and short tufts stand out from that
shape, so that the outline is shaggy too. A tuft takes its colour and its light from the coat it grows from.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..')]
os.environ.setdefault('PEOPLE_WORK', os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-bear'))
import importlib.util  # noqa: E402

_s = importlib.util.spec_from_file_location('mp_people', os.path.join(HERE, 'people.py'))
N = importlib.util.module_from_spec(_s)
_s.loader.exec_module(N)
P0 = T = getattr(N, 'P0', N)
P0.STEM = 'crew-bear'
from sculpt import Grid, Points, chain, egg, fast_simplification, join, marching_cubes, mirror, moved  # noqa: E402

F = np.float32
BLACK, RUST, CREAM, TAN = (22, 19, 19), (46, 31, 24), (222, 198, 154), (168, 134, 98)
HEAD, NOD = (.170, 0, 1.075), -20.  # the middle of the skull, and how far it bends to the food


def headframe(G):
    return moved(G, HEAD, pitch=NOD)


def out_of(p):  # from the frame of the head to that of the bear
    c, s = np.cos(np.radians(NOD)), np.sin(np.radians(NOD))
    p = np.asarray(p, float)
    return np.stack([p[..., 0] * c - p[..., 2] * s, p[..., 1], p[..., 0] * s + p[..., 2] * c], -1) + HEAD


def hollow(d, e, k):
    return -join(-d, e, k)


def head(G):
    h = headframe(G)
    M = mirror(h)
    d = join(egg(h, (0, 0, .012), (.128, .116, .106)), egg(h, (.052, 0, .058), (.075, .072, .040)), .05)
    d = join(d, egg(M, (.012, .074, -.040), (.082, .050, .070)), .05)      # the heavy jaw muscle
    d = join(d, egg(M, (.066, .066, -.006), (.050, .030, .026)), .025)     # cheekbone
    d = join(d, egg(h, (.070, 0, -.062), (.095, .054, .034)), .035)
    snout = chain(h, [(.095, 0, -.008, .056), (.165, 0, -.022, .043), (.216, 0, -.028, .034)], .98, k=.03)
    snout = join(snout, egg(h, (.150, 0, .016), (.070, .026, .018)), .025)
    snout = join(snout, egg(M, (.196, .018, -.046), (.046, .021, .017)), .014)   # the loose upper lip
    d = join(d, snout, .030)
    d = join(d, egg(M, (.095, .040, .042), (.032, .024, .013)), .018)      # brow
    d = hollow(d, egg(M, (.118, .050, .019), (.020, .014, .013)), .010)    # socket
    jaw = join(egg(h, (.150, 0, -.090), (.066, .031, .015)), egg(h, (.198, 0, -.088), (.020, .021, .010)), .02)
    d = join(d, jaw, .012)
    mouth = np.maximum(np.abs(h.z + .068 + .10 * (h.x - .17)) - .0050, np.maximum(.110 - h.x, np.abs(h.y) - .040))
    d = hollow(d, mouth, .005)
    x, y, z = M.x + .012, M.y - .104, M.z - .092                           # round ears, set wide, open to the front
    x, y = x * .82 + y * .57, y * .82 - x * .57
    ear = egg(moved_to(x, y, z), (0, 0, 0), (.020, .043, .046))
    ear = np.maximum(ear, -egg(moved_to(x, y, z), (.021, 0, .004), (.021, .031, .033)))
    return join(d, ear, .016)


def moved_to(x, y, z):
    g = Points.__new__(Points)
    g.x, g.y, g.z = x, y, z
    return g


ARMS = {'L': [(-.01, .215, .83, .116), (.12, .268, .690, .090), (.205, .268, .590, .078), (.315, .185, .655, .062), (.405, .100, .735, .048)],
        'R': [(-.01, -.215, .84, .116), (.14, -.270, .730, .090), (.230, -.262, .640, .078), (.335, -.165, .745, .060), (.420, -.080, .835, .047)]}
LEG = [(-.08, .175, .20, .150), (.10, .255, .250, .142), (.27, .285, .215, .105), (.355, .275, .125, .075), (.405, .265, .070, .056)]


def trunk(G):
    M = mirror(G)
    d = join(egg(G, (-.105, 0, .235), (.245, .235, .235)), egg(G, (.015, 0, .415), (.235, .245, .270)), .14)
    d = join(d, egg(G, (-.030, 0, .700), (.200, .205, .225)), .12)
    d = join(d, egg(M, (-.020, .158, .840), (.120, .108, .120)), .09)
    d = join(d, chain(G, [(-.035, 0, .860, .165), (.045, 0, .975, .152), (.110, 0, 1.050, .122)], k=.06), .09)
    d = join(d, chain(M, [(.10, .050, .955, .055), (.075, .060, .800, .070)], k=.05), .06)  # the loose ruff of the throat
    return join(d, egg(G, (-.335, 0, .10), (.05, .040, .040)), .05)                      # the short tail


def paw(G, side):
    """A forepaw: the back of the hand, five fingers bent round the plant."""
    s = 1 if side == 'L' else -1
    c = np.array(ARMS[side][-1][:3])
    d = egg(G, c + (.028, -.010 * s, .006), (.050, .040, .048))
    for i in range(5):
        a = (i - 2) * .021
        k = c + PAWAX * a + np.array([.040, -.012 * s, .010])
        d = join(d, chain(G, [(*k, .0195), (*(k + [.034, -.024 * s, .012]), .0165)], k=.01), .010)
    return d


PLANT0, PLANTDIR = np.array([.352, 0., .938]), np.array([.62, 0., -.785])
PLANTDIR = PLANTDIR / np.linalg.norm(PLANTDIR)
PAWAX = -PLANTDIR


def claws(G):
    """Long pale-tipped claws on all feet."""
    out = None
    for side, s in (('L', 1), ('R', -1)):
        c = np.array(ARMS[side][-1][:3])
        for i in range(5):
            k = c + PAWAX * (i - 2) * .021 + np.array([.040, -.012 * s, .010]) + [.036, -.026 * s, .013]
            e = chain(G, [(*k, .0068), (*(k + [.022, -.012 * s, .004]), .0052), (*(k + [.032, -.026 * s, -.006]), .0018)], k=.003)
            out = e if out is None else np.minimum(out, e)
    M = mirror(G)
    for i in range(5):
        k = TOE(i) + [.012, 0, .020]
        out = np.minimum(out, chain(M, [(*k, .0066), (*(k + [.018, 0, .020]), .0050), (*(k + [.042, 0, .026]), .0016)], k=.003))
    return out


def TOE(i):
    return np.array([.452 + .008 * (2 - abs(i - 2)), .262 + (i - 2) * .027, .196 - .010 * abs(i - 1.6)])


def foot(M):
    d = join(egg(moved(M, (.425, .262, .075), pitch=8), (0, 0, 0), (.055, .055, .068)), egg(moved(M, (.436, .262, .150), pitch=12), (0, 0, 0), (.036, .066, .052)), .05)
    for i in range(5):
        d = join(d, egg(M, TOE(i), (.024, .0165, .024)), .008)
    return d


def pads(M):
    d = join(egg(M, (.462, .262, .060), (.026, .033, .042)), egg(M, (.468, .262, .138), (.016, .056, .024)), .03)
    for i in range(5):
        d = np.minimum(d, egg(M, TOE(i) + [.015, 0, -.003], (.013, .012, .015)))
    return d + .0006 * np.sin(M.y * 900) * np.sin(M.z * 900)


def limbs(G):
    M = mirror(G)
    leg = chain(M, LEG, .95, k=.06)
    return [join(chain(G, ARMS['L'], .95, k=.05), paw(G, 'L'), .03), join(chain(G, ARMS['R'], .95, k=.05), paw(G, 'R'), .03), join(leg, foot(M), .03)]


def skin(G):
    d = trunk(G)
    a, b, leg = limbs(G)
    d = join(join(join(d, leg, .05), a, .045), b, .045)
    return join(d, head(G), .055)


def shell(fn, lo, hi, step, off=0., keep=None):
    G = Grid(lo, hi, step)
    v, f, _, _ = marching_cubes(np.broadcast_to(fn(G), G.shape).astype(F), off, spacing=(step,) * 3)
    v, f = (v + G.lo).astype(F), f.astype(np.int32)
    if keep and len(f) > keep:
        v, f = fast_simplification.simplify(v, f, target_count=keep, agg=4)
    v, f = np.asarray(v, float), np.asarray(f, int)
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    if np.einsum('ij,ij->i', a, np.cross(b, c)).sum() < 0:
        f = f[:, ::-1]
    return v, f


def slope(fn, p, e=.004):
    g = np.stack([fn(Points((p + d).astype(F))) - fn(Points((p - d).astype(F))) for d in np.eye(3) * e], 1)
    return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)


def wave(p, f, seed, n=5):
    q, out = np.asarray(p, float) * f, 0
    for i in range(n):
        a = np.random.default_rng(seed * 10 + i).normal(size=3)
        out = out + np.sin(q @ (a / np.linalg.norm(a)) * (1 + .37 * i) + i * 1.7)
    return out / n


def near_parts(p):
    G = Points(p.astype(F))
    a, b, leg = limbs(G)
    return np.stack([trunk(G), a, b, leg, head(G)], 1)


def hair(p):
    """How the hair grows at each point: its direction, its length."""
    d = near_parts(p)
    w = np.exp(-np.clip(d - d.min(1, keepdims=True), 0, None) / .03)
    w /= w.sum(1, keepdims=True)
    s = np.sign(p[:, 1:2])
    t = np.zeros((len(p), 5, 3))
    t[:, 0] = np.concatenate([np.full((len(p), 1), -.10), .25 * s, np.full((len(p), 1), -1.)], 1)

    def along(line, y):
        q = np.array([l[:3] for l in line]) * [1, y, 1]
        n = np.linalg.norm(p[:, None] - (q[:-1] + q[1:])[None] / 2, axis=2)
        k = np.exp(-(n - n.min(1, keepdims=True)) / .05)
        u = np.diff(q, axis=0)
        return (k @ (u / np.linalg.norm(u, axis=1, keepdims=True))) + [0, 0, -.35]
    t[:, 1], t[:, 2] = along(ARMS['L'], 1), along(ARMS['R'], 1)
    t[:, 3] = np.where(p[:, 1:2] > 0, along(LEG, 1), along(LEG, -1))
    nose = out_of((.25, 0, -.01))
    r = p - nose
    back = out_of(np.array([(-1., 0, .06)])) - HEAD
    far = np.linalg.norm(r, axis=1, keepdims=True)
    t[:, 4] = r / far + back * 2.2 * np.exp(-far / .11) + [0, 0, -.25]
    t = t / np.maximum(np.linalg.norm(t, axis=2, keepdims=True), 1e-9)
    t = np.einsum('ij,ijk->ik', w, t)
    G = headframe(Points(p.astype(F)))
    reach = np.sqrt((G.x - .22) ** 2 + G.y ** 2 + (G.z + .03) ** 2)
    long = w @ np.array([.060, .046, .046, .052, .040])
    face = np.clip((reach - .055) / .20, 0, 1)
    long = np.where(w[:, 4] > .3, .006 + (long - .006) * face ** 1.3, long)
    ears = np.clip(1 - np.hypot(np.hypot(G.x + .012, np.abs(G.y) - .104), G.z - .10) / .06, 0, 1)
    long = long * (1 - .55 * ears)
    # hands and feet: short hair, none on the soles and the noses of the fingers
    M = mirror(Points(p.astype(F)))
    ends = np.minimum(egg(M, (.44, .262, .13), (.05, .08, .12)), np.minimum(*[np.linalg.norm(p - (np.array(ARMS[k][-1][:3]) + [.04, 0, 0]), axis=1) - .06 for k in 'LR']))
    long = np.minimum(long, .009 + np.clip(ends + .01, 0, .2) * .5)
    return t, long


def bare(p):
    """Where no hair grows: the nose, the lips, round the eyes, the soles."""
    G = headframe(Points(p.astype(F)))
    M = mirror(G)
    m = np.minimum(egg(M, (.236, 0, -.012), (.017, .025, .017)), egg(M, (.112, .049, .019), (.023, .018, .015)))
    m = np.minimum(m, np.maximum(np.abs(G.z + .069 + .10 * (G.x - .17)) - .009, np.maximum(.12 - G.x, np.abs(G.y) - .05)))
    return np.minimum(m, pads(mirror(Points(p.astype(F)))) - .002)


def paint(p):
    """The colour of the coat. No two bears have the same marks."""
    G = headframe(Points(p.astype(F)))
    y, ya = G.y, np.abs(G.y)
    jag = .010 * wave(p, 70, 3) + .006 * wave(p, 160, 4)
    rgb = np.tile(np.array(BLACK, float), (len(p), 1))
    mix = lambda a, c, w: a * (1 - w[:, None]) + np.array(c, float) * w[:, None]
    rgb = mix(rgb, RUST, np.clip(.30 + .55 * wave(p, 9, 8), 0, .75))
    on = np.clip((.15 - np.sqrt((G.x - .10) ** 2 + y ** 2 + G.z ** 2)) / .02 + 1, 0, 1)
    snout = np.clip((G.x - .118 + jag) / .022, 0, 1) * np.clip((G.z + .118) / .01, 0, 1) * np.clip((.29 - G.x) / .01, 0, 1) * np.clip((.058 - ya) / .012, 0, 1)
    ring = np.hypot((ya - .056 - .010 * (y > 0)) / 1.05, (G.z - .022) / 1.0)
    arc = np.clip(1.25 - np.abs(ring - .043 + jag * .7) / .0125, 0, 1) * (G.x > .02) * np.clip(1.15 - .9 * ((ya > .085) & (G.z < .03)), 0, 1)
    brow = np.clip(1.3 - np.abs(ya - .020 - .35 * (G.z - .05) + jag * .6) / .014, 0, 1) * np.clip((G.z - .035) / .012, 0, 1) * np.clip((.092 - G.z) / .015, 0, 1) * (G.x > .02)
    cheek = np.clip(1.3 - np.abs(ya - .070 + jag) / .020, 0, 1) * np.clip((.000 - G.z) / .02, 0, 1) * np.clip((G.z + .125) / .03, 0, 1) * (G.x > -.01)
    # the bib: two pale bands run down from the jaw and meet on the breast, with dark flecks
    front = np.clip((p[:, 0] - .10) / .03, 0, 1) * (p[:, 0] < .31) * (p[:, 2] < 1.06)
    band = np.abs(np.abs(p[:, 1] + .010) - .020 - .46 * np.clip(p[:, 2] - .800, 0, .3) + jag * 1.5)
    bib = np.clip(1.4 - band / .030, 0, 1) * np.clip((p[:, 2] - .765 + 2 * jag) / .03, 0, 1) * front
    bib *= 1 - .9 * np.clip((wave(p, 95, 12) - .28) / .06, 0, 1)
    marks = np.clip(np.maximum.reduce([arc * on, brow * on, cheek * on * .95, bib]), 0, 1)
    rgb = mix(rgb, CREAM, marks * .96)
    rgb = mix(rgb, TAN, snout * (1 - .4 * marks))
    return mix(rgb, (120, 92, 66), np.clip((G.x - .165) / .04, 0, 1) * np.clip((G.z + .010) / .02, 0, 1) * np.clip((.02 - ya) / .012, 0, 1) * .55)


def sown(v, f, n, seed):
    r = np.random.default_rng(seed)
    t = v[f]
    a = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)
    i = r.choice(len(f), n, p=a / a.sum())
    b = r.dirichlet((1, 1, 1), n)
    return np.einsum('ij,ijk->ik', b, t[i]), i, b


def strands(v, f, n, seed=1):
    """The coat: strands that lie along the body and gather into locks."""
    from scipy.spatial import cKDTree
    r = np.random.default_rng(seed)
    p, _, _ = sown(v, f, n * 4, seed)                    # short hair stands closer
    p = p[bare(p) > .002]
    p = p[r.random(len(p)) < .22 * np.clip(.045 / np.maximum(hair(p)[1], .008), 1, 4.5)]
    nrm = slope(skin, p)
    t, long = hair(p)
    t = t + .16 * np.stack([wave(p, 26, s) for s in (20, 21, 22)], 1) + .07 * r.normal(size=p.shape)
    t = t - nrm * np.einsum('ij,ij->i', t, nrm)[:, None]
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-6)
    long = long * r.uniform(.70, 1.15, len(p))
    g = r.permutation(len(p))[:len(p) // 26]             # locks
    k = g[cKDTree(p[g]).query(p + t * long[:, None] * .5)[1]]
    s = np.linspace(0, 1, 6)
    lift = np.minimum(.0012 + long * .19, .0105)
    path = p[:, None] + t[:, None] * (long[:, None] * s)[..., None] + nrm[:, None] * (lift[:, None] * np.sin(np.minimum(s * 1.9, 2.2) + .0) - .0008)[..., None]
    tip = p[k][:, None] + t[k][:, None] * (long[:, None] * s)[..., None] + nrm[k][:, None] * (lift[:, None] * 1.1)[..., None]
    path = path + (tip - path) * (.62 * s ** 1.4)[None, :, None] * np.clip(long / .035, .15, 1)[:, None, None]
    # keep to the body: a strand must not dive into the skin or stand off a bend
    q = path.reshape(-1, 3)
    d = skin(Points(q.astype(F)))
    want = np.repeat(lift[:, None] * np.sin(np.minimum(s * 1.9, 2.2)), 1, 1).ravel() * (.55 + .45 * np.repeat(r.random(len(p)), 6))
    q = q + slope(skin, q) * np.clip(want - d, -.05, .05)[:, None]
    path = q.reshape(path.shape)
    along = np.gradient(path, axis=1)
    along /= np.maximum(np.linalg.norm(along, axis=2, keepdims=True), 1e-9)
    side = np.cross(along, nrm[:, None])
    side /= np.maximum(np.linalg.norm(side, axis=2, keepdims=True), 1e-9)
    up = np.cross(side, along)
    thick = np.clip(long * .030, .00036, .0012)[:, None] * np.array([.8, 1., 1., .85, .55, .10])[None]
    ring = [path + (side * np.cos(a) + up * np.sin(a)) * thick[..., None] for a in (np.radians(-20), np.radians(90), np.radians(200))]
    V = np.stack(ring, 2)                               # strand, step, corner
    m = len(p)
    i, j, c = np.meshgrid(np.arange(m), np.arange(5), np.arange(3), indexing='ij')
    at = lambda j, c: (i * 18 + j * 3 + c % 3).ravel()
    a, b, e, h = at(j, c), at(j, c + 1), at(j + 1, c + 1), at(j + 1, c)
    W = V.reshape(-1, 3)
    fa = np.concatenate([np.stack([a, b, e], 1), np.stack([a, e, h], 1)])
    n0 = np.cross(W[fa[:, 1]] - W[fa[:, 0]], W[fa[:, 2]] - W[fa[:, 0]])
    if np.einsum('ij,ij->i', n0, W[fa[:, 0]] - np.repeat(path.reshape(-1, 3), 3, 0)[fa[:, 0]]).sum() < 0:
        fa = fa[:, ::-1]
    rgb = paint(p) * (r.uniform(.72, 1.30, m) * (1 + .22 * r.normal(size=len(g))[np.searchsorted(np.sort(g), k)]))[:, None]
    shine = np.array([.62, .85, 1.0, 1.08, 1.14, 1.2])
    return W, fa, np.clip((rgb[:, None, None] * shine[None, :, None, None]) + np.array((3, 2, 1)) * (s * 4)[None, :, None, None], 0, 255).repeat(3, 2).reshape(-1, 3)


# ---------- the plant ----------
LEAFG, BASE, FLESH, EDGE = np.array((104, 134, 58.)), np.array((226, 222, 176.)), np.array((240, 232, 198.)), np.array((150, 70, 52.))


def ribbon(line, wide, thick, trough, normal, nu=7):
    """A leaf: closed, with a hollow upper side, along a line."""
    n = len(line)
    t = np.gradient(line, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    side = np.cross(t, normal)
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    up = np.cross(side, t)
    u = np.linspace(-1, 1, nu)
    top = line[:, None] + side[:, None] * (u[None] * wide[:, None])[..., None] + up[:, None] * ((u ** 2)[None] * (wide * trough)[:, None])[..., None]
    low = top - up[:, None] * ((1.02 - np.abs(u) ** 3)[None] * thick[:, None])[..., None]
    v = np.concatenate([top, low[:, ::-1]], 1)
    m = 2 * nu
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m), indexing='ij')
    a, b, c, d = (i * m + j).ravel(), (i * m + (j + 1) % m).ravel(), ((i + 1) * m + (j + 1) % m).ravel(), ((i + 1) * m + j).ravel()
    f = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1), *[np.stack([np.full(m - 2, o * m), o * m + 1 + np.arange(m - 2), o * m + 2 + np.arange(m - 2)], 1)[:, ::(1 if o else -1)] for o in (0, n - 1)]])
    V = v.reshape(-1, 3)
    if np.einsum('ij,ij->i', np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]), V[f[:, 0]] - np.repeat(line, m, 0)[f[:, 0]]).sum() < 0:
        f = f[:, ::-1]
    return V, f, np.abs(np.concatenate([u, u[::-1]]))[None].repeat(n, 0).ravel(), np.linspace(0, 1, n)[:, None].repeat(m, 1).ravel(), np.repeat([1, 0], nu)[None].repeat(n, 0).ravel()


def leaf(at, out, axis, long, wide, bend, seed, base=.16, torn=0., sag=0.):
    r = np.random.default_rng(seed)
    s = np.linspace(0, 1, 26)
    a = np.clip((s * long - base) / max(long - base, .01), 0, 1)
    line = at + axis * (s * long * (1 - .42 * a * bend))[:, None] + out * (.0 + .62 * long * bend * a ** 1.6)[:, None] + np.array([0, 0, -1.]) * (sag * a ** 2.2)[:, None]
    line = line + np.cross(axis, out) * (.018 * np.sin(s * 4 + seed) * a)[:, None]
    w = wide * np.where(s * long < base, 1.55 - .55 * np.clip(s * long / base, 0, 1) ** .7, 1 - a ** 2.2 * .97)
    v, f, u, k, top = ribbon(line, np.maximum(w, .0012), .0042 * np.clip(1.25 - k_(s, long, base), .22, 1), .42 + .30 * (1 - a), out)
    d = k * long
    g = np.clip((d - base * .45) / (base * .75), 0, 1)[:, None]
    c = BASE * (1 - g) + LEAFG * g * (1 + .10 * r.normal())
    c = c * (1 + .10 * np.sin(u * 26 + seed))[:, None] * np.where(top > 0, 1., .90)[:, None]
    c = c + (EDGE - c) * (np.clip((u - .80) / .2, 0, 1) * np.clip(g[:, 0] * 1.2, .10, .8))[:, None]
    c = c + (np.array((156, 128, 62.)) - c) * (np.clip((k - .86) / .14, 0, 1) * .8)[:, None]
    return v, f, c


def k_(s, long, base):
    return np.clip((s * long - base * .5) / (long * .8), 0, 1)


def plant():
    """A rosette pulled from the ground, held with its white base to the mouth."""
    ax = PLANTDIR
    e1 = np.array([0., 1., 0.])
    e2 = np.cross(ax, e1)
    v, f, c, n = [], [], [], 0

    def add(q):
        nonlocal n
        v.append(q[0]), f.append(q[1] + n), c.append(q[2])
        n += len(q[0])
    r = np.random.default_rng(7)
    for i in range(30):  # inner leaves stand along the axis, outer ones bend out
        t = i / 29
        a = i * 2.39996
        out = e1 * np.cos(a) + e2 * np.sin(a)
        add(leaf(PLANT0 + ax * (.012 + .034 * t) + out * (.010 + .021 * t), out, ax, (.36 + .15 * r.random()) * (1 - .10 * t), .0135 + .0045 * t, .10 + .62 * t + .10 * r.random(), i, .125 + .03 * r.random(), sag=.03 + .16 * t))
    # the heart itself: soft, layered, and bitten
    G = Grid(PLANT0 - .075, PLANT0 + .115, .0022)

    def core(G):
        x, y, z = G.x - PLANT0[0], G.y - PLANT0[1], G.z - PLANT0[2]
        s = x * ax[0] + y * ax[1] + z * ax[2]
        p, q = x * e1[0] + y * e1[1] + z * e1[2], x * e2[0] + y * e2[1] + z * e2[2]
        R, A = np.hypot(p, q), np.arctan2(q, p)
        d = np.maximum(R - .030 - .0018 * np.sin(A * 5 + s * 150) - .0012 * np.sin(A * 13 - s * 60), np.maximum(-.004 - s, s - .10))
        d = -join(-d, np.sqrt((s + .012) ** 2 + (p - .006) ** 2 + (q + .012) ** 2) - .027, .004)     # a bite
        return -join(-d, np.sqrt((s + .006) ** 2 + (p + .022) ** 2 + (q - .010) ** 2) - .017, .003)  # and another
    a, g, _, _ = marching_cubes(np.broadcast_to(core(G), G.shape).astype(F), 0., spacing=(G.step,) * 3)
    a = a + G.lo
    if np.einsum('ij,ij->i', a[g[:, 0]] - PLANT0, np.cross(a[g[:, 1]] - PLANT0, a[g[:, 2]] - PLANT0)).sum() < 0:
        g = g[:, ::-1]
    s = (a - PLANT0) @ ax
    rgb = FLESH * (1 + .07 * np.sin(np.linalg.norm((a - PLANT0) - s[:, None] * ax, axis=1) * 2600))[:, None] * (1 + .05 * wave(a, 300, 5))[:, None]
    add((a, g, rgb))
    return np.concatenate(v), np.concatenate(f), np.clip(np.concatenate(c), 0, 255)


def scraps():
    """Leaves already stripped and dropped, white at the end where they were chewed."""
    r, v, f, c, n = np.random.default_rng(3), [], [], [], 0
    for i in range(11):
        a, x, y = r.uniform(0, 6.28), .60 + .20 * r.random(), r.uniform(-.34, .34)
        d, up = np.array([np.cos(a), np.sin(a), .02]), np.array([0, 0, 1.])
        q = leaf(np.array([x, y, .014 + .0035 * i]) - d * .10, up, d, .20 + .16 * r.random(), .014, .06, 40 + i, .11, sag=.012)
        v.append(q[0]), f.append(q[1] + n), c.append(q[2])
        n += len(q[0])
    return np.concatenate(v), np.concatenate(f), np.clip(np.concatenate(c), 0, 255)


LO, HI = (-.46, -.44, -.006), (.56, .44, 1.32)


def light_skin():
    """The light shape: the skin, moved out to the middle of the hair, but not where the eyes, the nose and the soles are bare."""
    v, f = shell(skin, LO, HI, .0062)
    long = hair(v)[1]
    return v + slope(skin, v) * (np.minimum(.0065, long * .22) * np.clip(bare(v) / .012, -.25, 1))[:, None], f, None


def bear(count=70000):
    v, f = shell(skin, LO, HI, .0052)
    r = paint(v) * .55
    naked = bare(v)
    r = np.where((naked < .002)[:, None], np.array((38, 30, 29.)) * (1 + .10 * wave(v, 420, 2))[:, None], r)
    G = headframe(Points(v.astype(F)))
    lips = (np.abs(G.y) < .05) & (G.x > .12) & (G.z < -.055)
    r = np.where((lips & (naked < .002))[:, None], np.array((58, 40, 38.)), r)
    a, b, c = strands(v, f, count)
    parts = [dict(v=np.concatenate([v, a]), t=np.concatenate([f, b + len(v)]), rgb=np.concatenate([r, c]), name='coat', under=light_skin())]
    M = lambda G: mirror(headframe(G))
    ev, ef = shell(lambda G: egg(M(G), (.1075, .0475, .019), (.0140, .0140, .0135)), (.20, -.08, 1.01), (.34, .08, 1.15), .0012)
    parts.append(dict(v=ev, t=ef, rgb=np.tile(np.array((34, 20, 13.)), (len(ev), 1)), name='bear-eye', kind=1.))
    nose = lambda G: (lambda h: (lambda m: hollow(egg(h, (.2395, 0, -.013), (.0165, .0245, .0175)), egg(m, (.2530, .0115, -.016), (.0120, .0062, .0060)), .003))(mirror(h)))(headframe(G))
    nv, nf = shell(nose, (.34, -.05, .94), (.45, .05, 1.06), .0012)
    parts.append(dict(v=nv, t=nf, rgb=np.array((26, 21, 22.)) * (1 + .20 * wave(nv, 900, 6))[:, None], name='nose'))
    cv, cf = shell(claws, LO, (.60, .44, 1.32), .0026)
    tip = np.clip(.5 + .5 * wave(cv, 120, 5), 0, 1)[:, None]
    parts.append(dict(v=cv, t=cf, rgb=np.array((88, 74, 60.)) * (1 - tip) + np.array((150, 134, 110.)) * tip, name='claws'))
    pv, pf = shell(lambda G: pads(mirror(G)), (.40, -.36, 0.), (.52, .36, .25), .0024)
    parts.append(dict(v=pv, t=pf, rgb=np.array((66, 54, 50.)) * (1 + .12 * wave(pv, 130, 5))[:, None], name='pads'))
    for made, n in ((plant(), 'plant'), (scraps(), 'scraps')):
        parts.append(dict(v=made[0], t=made[1], rgb=made[2], name=n))
    return parts


def tufts(low, n, wide=1., seed=5):
    """Short tufts that stand out from the light shape. Each takes its colour and its light from the coat where it grows."""
    r = np.random.default_rng(seed)
    v, f, uv, nn = low['v'], low['f'], low['uv'].astype(float), low['n']
    c = v[f].mean(1)
    own = np.linalg.norm(uv[f[:, 0]] - uv[f[:, 1]], axis=1) < 9000
    ok = (skin(Points(c.astype(F))) < .0085) & (skin(Points(c.astype(F))) > .001) & (bare(c) > .012) & own
    p, i, b = sown(v, f[ok], n, seed)
    k = f[ok][i]
    t, long = hair(p)
    keep = long > .016
    p, k, b, t, long = p[keep], k[keep], b[keep], t[keep], long[keep]
    nrm = slope(skin, p)
    t = t + .30 * r.normal(size=p.shape)
    t = t - nrm * np.einsum('ij,ij->i', t, nrm)[:, None]
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-6)
    side = np.cross(t, nrm)
    L = (long * r.uniform(.55, 1.0, len(p)))[:, None]
    w = L * .10 * wide
    q = np.stack([p - side * w - nrm * .002, p + side * w - nrm * .002, p + t * L * .55 + nrm * L * .16 + side * w * .5, p + t * L + nrm * L * r.uniform(.16, .34, (len(p), 1))], 1)
    U = np.einsum('ij,ijk->ik', b, uv[k])
    U = U[:, None] + (uv[k].mean(1) - U)[:, None] * np.array([.0, .1, .3, .5])[None, :, None]
    Nn = np.repeat(nrm[:, None], 4, 1)
    m = np.arange(len(p))[:, None] * 4 + len(v)
    one = np.concatenate([m + [0, 1, 2], m + [0, 2, 3]])
    return dict(v=np.concatenate([v, q.reshape(-1, 3)]), uv=np.concatenate([uv, U.reshape(-1, 2)]).round().astype(int), n=np.concatenate([nn, Nn.reshape(-1, 3)]), f=np.concatenate([f, one, one[:, ::-1]]))


P0.LOW.update({'coat': 15000, 'bear-eye': 160, 'nose': 420, 'claws': 1100, 'pads': 700, 'plant': 7000, 'scraps': 1400})
P0.FINE.update({'coat': 1.5, 'bear-eye': 2., 'nose': 2., 'claws': 1., 'pads': .9, 'plant': .80, 'scraps': .5})
PEOPLE = {'bear': dict(beast=True)}
P0.PEOPLE, P0.build = PEOPLE, lambda name, who: bear()
CELL = 1536


def pack():
    from PIL import Image
    from sculpt import write
    z = np.load(os.path.join(P0.WORK, 'bear.npz'))
    drawn, ao = z['NORMAL'].sum(2) > 0, np.clip(z['AO'][..., :1], 0, 1)
    small = lambda a: np.stack([np.asarray(Image.fromarray(a[..., i].astype(np.float32)).resize((CELL, CELL), Image.LANCZOS)) for i in range(a.shape[2])], 2)
    colour = np.clip(small(P0.fill(np.clip(z['DIFFUSE'], 0, 1) * (.35 + .65 * ao), drawn)), 0, 1) ** (1 / 2.2) * 255 + .5
    eye = small(P0.fill(z['EMIT'][..., :1], drawn))[..., 0]
    Image.fromarray(np.dstack([colour, np.clip(255 - 150 * eye + .5, 105, 255)]).astype(np.uint8)).save(os.path.join(P0.OUT, 'crew-bear-colour.webp'), quality=88, alpha_quality=60, exact=True, method=6)
    Image.fromarray(np.clip(small(P0.fill(z['NORMAL'], drawn)) * 255 + .5, 0, 255).astype(np.uint8)).save(os.path.join(P0.OUT, 'crew-bear-form.webp'), quality=80, method=6)
    shapes = {}
    for tag, n, wide in (('', 15000, 1.), ('_far', 900, 3.)):
        q = tufts({k: z[f'bear{tag}|{k}'] for k in ('v', 'uv', 'f', 'n')}, n, wide)
        u = np.clip(q['uv'] / 65535, 0, 1)
        q['uv'] = np.stack([u[:, 0], 1 - u[:, 1]], 1)
        shapes['bear' + tag] = q
        print(tag, len(q['f']))
    write(os.path.join(P0.OUT, 'crew-bear.glb'), shapes, 'Chronoglobe, CC BY-SA 4.0')


if __name__ == '__main__':
    P0.PX = 2048
    if sys.argv[1:] != ['pack']:
        P0.main(['bear'])
    pack()
