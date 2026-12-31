#!/usr/bin/env python3
"""The people who came first, about 50 BCE: a family that builds, sows and knaps, a dog and a turkey.

    python3.13 tools/places/teotihuacan/settlers.py [name ... | pack]   # writes crew-settlers.glb, -colour.webp, -form.webp; then node tools/places/pack.mjs on the .glb

What is known: villages of this time in the valley had huts of about 25 square metres, of poles and mud, round courtyards laid with pebbles
(Linda Manzanilla on Cuanalan, 2022); maize was the main food; obsidian was worked in small shops (George Cowgill, 2015). What is ours: every
face, the dress, the tools in their hands, the look of the dog and the turkey, and who stands where. They are nobody's portrait.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..')]
os.environ.setdefault('PEOPLE_WORK', os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-settlers'))
import importlib.util  # noqa: E402

_s = importlib.util.spec_from_file_location('teo_people', os.path.join(HERE, 'people.py'))
N = importlib.util.module_from_spec(_s)
_s.loader.exec_module(N)
P0 = T = N.P0  # T: the name look.py asks for
P0.STEM = 'crew-settlers'
make = N.build
BIRD, DOG = (54, 44, 40), (150, 108, 70)


def tube(line, r, rgb, name, n=12):
    """A rod or cord along a line of points."""
    p = np.array(line, float)
    r = np.broadcast_to(np.array(r, float), len(p))
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    up = np.array([0, 0, 1.]) if abs(d[:, 2]).mean() < .8 else np.array([1., 0, 0])
    a = np.cross(d, up)
    a /= np.linalg.norm(a, axis=1)[:, None]
    b = np.cross(d, a)
    w = np.linspace(0, 2 * np.pi, n, endpoint=False)
    v = (p[:, None] + r[:, None, None] * (np.cos(w)[None, :, None] * a[:, None] + np.sin(w)[None, :, None] * b[:, None])).reshape(-1, 3)
    i = np.arange(n * (len(p) - 1))
    e = i // n * n + (i + 1) % n
    t = np.concatenate([np.stack([i, i + n, e + n], 1), np.stack([i, e + n, e], 1)])
    v = np.concatenate([v, p[[0, -1]]])
    j, k, m = np.arange(n), (np.arange(n) + 1) % n, n * (len(p) - 1)
    t = np.concatenate([t, np.stack([j, k, np.full(n, len(v) - 2)], 1), np.stack([k + m, j + m, np.full(n, len(v) - 1)], 1)])
    A, B, C = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    if np.einsum('ij,ij->i', A - v.mean(0), np.cross(B - A, C - A)).sum() < 0:
        t = t[:, ::-1]
    return dict(v=v, t=t, rgb=np.tile(np.array(rgb, float), (len(v), 1)) * (.92 + .10 * np.sin(np.arange(len(v)) * 2.3))[:, None], name=name)


def rough(at, r, rgb, seed, name, flat=None):
    """A lump with broken faces: a core of obsidian, a hammer stone, a ball of mud."""
    u, w = np.meshgrid(np.linspace(0, 2 * np.pi, 41), np.linspace(-np.pi / 2, np.pi / 2, 25))
    d = np.stack([np.cos(u) * np.cos(w), np.sin(u) * np.cos(w), np.sin(w)], 2).reshape(-1, 3)
    q, far = np.random.default_rng(seed), np.ones(len(d))
    for _ in range(flat or 0):
        c = q.normal(size=3)
        c /= np.linalg.norm(c)
        dot = d @ c
        far = np.where(dot > .02, np.minimum(far, q.uniform(.62, .9) / np.maximum(dot, .02)), far)
    if not flat:
        far = 1 + .07 * np.sin(d @ q.normal(size=3) * 3 + 1) + .04 * np.sin(d @ q.normal(size=3) * 9)
    i = (np.arange(40) + np.arange(24)[:, None] * 41).ravel()
    t = np.concatenate([np.stack([i, i + 1, i + 42], 1), np.stack([i, i + 42, i + 41], 1)])
    return dict(v=d * far[:, None] * np.array(r) + at, t=t, rgb=np.tile(np.array(rgb, float), (len(d), 1)) * (.8 + .3 * far)[:, None], name=name)


def dog(G):
    from sculpt import chain, egg, join, mirror, moved
    M = mirror(G)
    trunk = join(egg(G, (.13, 0, .33), (.15, .088, .105)), egg(G, (-.12, 0, .345), (.17, .072, .080)), .06)
    fore = chain(M, [(.18, .052, .30, .044), (.175, .054, .17, .024), (.18, .054, .045, .018), (.205, .054, .016, .021)], k=.02)
    hind = chain(M, [(-.20, .050, .33, .058), (-.17, .056, .20, .034), (-.245, .056, .125, .018), (-.225, .056, .035, .016), (-.20, .056, .015, .021)], k=.02)
    neck = chain(G, [(.20, 0, .39, .066), (.28, 0, .475, .052)], k=.03)
    head = join(egg(G, (.315, 0, .510), (.062, .050, .050)), chain(G, [(.35, 0, .497, .034), (.425, 0, .478, .022)], .85, k=.02), .03)
    ear = egg(moved(M, (.285, .040, .568), roll=-16), (0, 0, 0), (.012, .021, .038))
    eye, nose = egg(M, (.352, .029, .522), (.008, .006, .007)), egg(G, (.446, 0, .484), (.010, .012, .009))
    tail = chain(G, [(-.27, 0, .385, .022), (-.35, 0, .47, .019), (-.355, 0, .56, .015), (-.29, 0, .595, .008)], k=.02)
    c = DOG
    return [(trunk, c, .05), (fore, c, .03), (hind, c, .03), (neck, c, .05), (head, c, .04), (ear, (110, 76, 50), .008), (eye, (20, 16, 14), .001), (nose, (26, 22, 20), .003), (tail, c, .015)]


def turkey(G):
    from sculpt import chain, egg, join, mirror, moved, ridges
    M = mirror(G)
    body = join(egg(moved(G, (0, 0, .44), pitch=14), (0, 0, 0), (.25, .155, .165)), egg(G, (.15, 0, .46), (.13, .125, .14)), .05) - .004 * ridges(G.x + G.z * .5, .045)
    wing = egg(moved(M, (-.05, .125, .455), pitch=8), (0, 0, 0), (.215, .036, .100)) - .0045 * ridges(G.x * .8 - G.z, .034)
    tail = egg(moved(G, (-.33, 0, .355), pitch=22), (0, 0, 0), (.165, .070, .022)) - .003 * ridges(G.y, .024)
    neck = chain(G, [(.21, 0, .55, .058), (.275, 0, .66, .032), (.275, 0, .76, .023)], k=.03)
    head = join(egg(G, (.295, 0, .795), (.034, .024, .026)), chain(G, [(.32, 0, .792, .012), (.355, 0, .780, .005)], .8), .01)
    wattle = chain(G, [(.318, 0, .776, .008), (.312, 0, .735, .011), (.300, 0, .70, .008)], .6)
    eye = egg(M, (.307, .021, .803), (.005, .004, .005))
    leg = chain(M, [(.02, .062, .34, .040), (.045, .062, .22, .018), (.025, .062, .03, .011)])
    foot = np.minimum(np.minimum(chain(M, [(.02, .062, .014, .010), (.105, .062, .010, .007)]), chain(M, [(.02, .062, .014, .010), (.085, .105, .010, .007)])), chain(M, [(.02, .062, .014, .010), (.085, .022, .010, .007)]))
    return [(body, BIRD, .02), (wing, (78, 62, 52), .012), (tail, (92, 72, 56), .012), (neck, (104, 116, 134), .03), (head, (126, 140, 160), .012), (wattle, (178, 62, 50), .003), (eye, (16, 14, 12), .001), (leg, (150, 104, 84), .012), (foot, (150, 104, 84), .008)]


BEASTS = {'dog': (dog, (-.42, -.14, -.004), (.50, .14, .66), .0052, 60000), 'turkey': (turkey, (-.54, -.21, -.004), (.42, .21, .86), .0058, 60000)}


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
    rgb = np.array([p[1] for p in P], float)[np.stack([np.broadcast_to(np.asarray(p[0]).reshape(-1), len(v)) for p in P]).argmin(0)]
    x, y, z = v.T
    if name == 'dog':  # a darker back, a pale belly and paws
        back = np.clip((z - .37) / .07, 0, 1)[:, None] * (x < .24)[:, None]
        pale = np.clip((.29 - z) / .05, 0, 1)[:, None]
        rgb = rgb * (1 - .34 * back) * (1 - pale * .5) + np.array((212, 186, 150.)) * pale * .5
        rgb *= 1 + .06 * np.sin(x * 60 + y * 90)[:, None]
    else:  # pale edges on the feathers, a green and bronze shine
        body = z > .30
        edge = np.sin((x * .8 - z) * 185 + np.sin(y * 60)) ** 8
        rgb[body] = (rgb + np.array((150, 128, 100.)) * edge[:, None] * .45 * (z < .62)[:, None] + np.array((6, 20, 16.)) * np.sin(x * 40 + z * 30)[:, None])[body]
    return [dict(v=v, t=f, rgb=np.clip(rgb, 0, 255), name=name)]


def build(name, who):
    if who.get('beast'):
        return sculpted(name)
    parts, B = make(name, who), N.make_body(who)
    end = N.pose(B, who, 1.)
    P, inner = end.posed(), (B.faces < N.INNER).all(1)
    drop = np.array([0, 0, P[np.unique(B.faces[inner]), 2].min()])
    fist = {s: (end.at('finger3-2.' + s) + end.at('finger3-3.' + s) + end.at('wrist.' + s) * .6 + end.at('finger2-2.' + s) * .8 + end.at('finger1-3.' + s) * .6) / 4 - drop for s in 'LR'}
    palm = {s: (end.at('finger3-1.' + s) + end.at('wrist.' + s)) / 2 - drop for s in 'LR'}
    print(name, 'fists', {s: q.round(2) for s, q in fist.items()}, flush=True)
    holds = who.get('holds')
    if holds == 'stick':  # a digging stick, its point hardened in the fire
        a, b = fist['L'], fist['R']
        d = (b - a) / np.linalg.norm(b - a)
        tip = b + d * (b[2] / max(-d[2], .3))
        line = [a - d * .36, a - d * .1, a, (a + b) / 2, b, b * .5 + tip * .5, tip - d * .12, tip]
        parts.append(tube(line, [.014, .016, .017, .017, .018, .019, .016, .004], (118, 84, 54), 'stick', 14))
    elif holds == 'mud':
        for s, k in (('L', 5), ('R', 6)):
            parts.append(rough(palm[s] + [.055, 0, .02], (.052, .062, .050), (112, 80, 54), k, 'mud'))
    elif holds == 'core':  # a core of obsidian in one hand, a hammer stone in the other
        parts += [rough(fist['L'] + [.01, -.012, .02], (.040, .038, .060), (26, 32, 28), 3, 'core', 26), rough(fist['R'] + [.0, .014, -.01], (.034, .032, .030), (132, 124, 114), 8, 'stone')]
    elif holds == 'straw':  # a sheaf of grass for the roof, across both arms
        q, mid = np.random.default_rng(4), (palm['L'] + palm['R']) / 2 + [.02, 0, .085]
        for _ in range(110):
            r, w = .085 * q.uniform() ** .5, q.uniform(0, 6.283)
            o, l, e = np.array([np.cos(w) * r, 0, np.sin(w) * r]), q.uniform(.44, .60), q.normal(size=(2, 3)) * [.028, .02, .028]
            y = np.linspace(-1, 1, 7)[:, None]
            line = mid + o * (.72 + .55 * y ** 2) + np.array([0, 1, 0]) * y * l + np.where(y > 0, e[0], e[1]) * y ** 2 - np.array([0, 0, .06]) * y ** 2
            parts.append(tube(line, .0045, np.array((196, 168, 104)) * q.uniform(.82, 1.1), 'straw', 4))
        w = np.linspace(0, 6.283, 40)
        for y in (-.16, .16):
            parts.append(tube(np.stack([mid[0] + np.cos(w) * .074, np.full(40, y), mid[2] + np.sin(w) * .074], 1), .006, (150, 118, 70), 'straw', 6))
    return parts


P0.LOW.update(stick=200, mud=260, core=420, stone=260, straw=2600, dog=3200, turkey=3200)
A = dict(N.BASE, spools=False)
MEN, WOMEN = N.MEN, N.WOMEN
CREAM, BROWN, RUST, GREEN = (214, 200, 168), (132, 100, 70), (146, 72, 50), (92, 104, 82)
PEOPLE = {
    'dauber': dict(A, sex='male', age=.22, build=(.55, -.3), skin=MEN, tall=1.62, dress='hips', cloth=CREAM, trim=BROWN, arms={'L': ((.17, .09, -.12), (.47, .15, 1.30)), 'R': ((.18, -.10, .02), (.46, -.13, 1.50))}, palm={'L': (1, 0, .2), 'R': (1, 0, .2)}, grip={'L': .12, 'R': .12}, holds='mud', step=.10, seed=21, nod=-.04,
                   locks=dict(long=.050, curl=.2, trim=.036, nape=-.078), face=N.face(head__square=.4, nose__hump_incr=.5, cheek__bones_incr=.6)),
    'sower': dict(A, sex='male', age=.5, build=(.35, -.35), skin='skin_middleage_asian_male.jpg', tall=1.58, dress='hips', cloth=(196, 180, 142), trim=RUST, band=RUST, arms={'L': ((.16, .04, -.22), (.33, .02, 1.17)), 'R': ((.12, -.09, -.25), (.40, -.02, .90))}, palm=N.INWARD, grip={'L': .8, 'R': .8}, holds='stick', step=.11, seed=22, nod=.18, tan=(.60, .46, .37),
                  locks=dict(long=.046, curl=.2, trim=.040, nape=-.074), face=N.face(nose__hump_incr=.7, head__rectangular=.5, cheek__volume_decr=.3)),
    'knapper': dict(A, sex='male', age=.72, build=(.05, -.2), skin='skin_old_asian_male.jpg', tall=1.58, dress='skirt', kneel=True, under=True, long=.55, cloth=(150, 128, 96), tunic=(196, 176, 136), tstripe=BROWN, trim=BROWN, arms={'L': ((.14, .06, -.24), (.50, .055, .99)), 'R': ((.16, -.10, -.22), (.47, -.065, 1.13))}, palm=N.INWARD, grip={'L': .55, 'R': .6}, holds='core', seed=23, nod=.20, hair=(74, 68, 64), tan=(.62, .52, .43),
                    locks=dict(long=.044, curl=.25, trim=.044, nape=-.074, recede=.008), face=N.face(head__oval=.4, nose__hump_incr=.6, cheek__bones_incr=.5, mouth__angles_up=.2)),
    'elder': dict(A, sex='female', age=.9, build=(-.2, .0), skin='skin_old_asian_female.jpg', tall=1.46, dress='tunic', long=1.00, wide=.38, tunic=(206, 188, 150), tstripe=GREEN, trim=GREEN, arms={'L': N.DOWN['L'], 'R': ((.24, -.10, -.03), (.66, -.17, 1.36))}, palm={'L': (1, 0, .1), 'R': (0, 1, -.3)}, grip={'L': .3, 'R': .14}, seed=24, hair=(150, 144, 138), comb=dict(wave=.05), knot=.92,
                  face=N.face(head__age_incr=.6, head__round=.3, nose__hump_incr=.6, cheek__volume_decr=.4, cheek__bones_incr=.5)),
    'water': dict(A, sex='female', age=.15, build=(-.05, -.1), skin=WOMEN, tall=1.50, dress='skirt', cloth=GREEN, stripe=(190, 172, 130), trim=(190, 172, 130), trim2=BROWN, shawl=(210, 194, 158), sstripe=RUST, arms=N.HOLD, palm=N.CUP, grip={'L': .3, 'R': .3}, carry='jar', seed=25, step=.05, comb=dict(wave=.03), face=N.face(head__round=.4, cheek__volume_incr=.3)),
    'grinder': dict(N.PEOPLE['grinder'], cloth=RUST, stripe=(206, 184, 140), trim=(206, 184, 140), tunic=(214, 202, 172), tstripe=RUST, seed=26, age=.35),
    'boy': dict(A, sex='male', age=-.7, build=(-.1, -.3), skin=MEN, tall=1.24, dress='hips', cloth=(206, 190, 152), trim=GREEN, arms={'L': ((.05, .10, -.24), (.29, .16, .98)), 'R': ((.05, -.10, -.24), (.29, -.16, .98))}, palm={'L': (0, .1, 1), 'R': (0, -.1, 1)}, grip={'L': .35, 'R': .35}, holds='straw', step=.07, seed=27, locks=dict(long=.050, curl=.2, trim=.034, nape=-.078), face=N.face(head__round=.5)),
    'girl': dict(A, sex='female', age=-.6, build=(-.15, -.2), skin=WOMEN, tall=1.30, dress='tunic', long=.90, wide=.33, tunic=(200, 176, 130), tstripe=RUST, trim=RUST, arms=N.HOLD, palm=N.CUP, grip={'L': .3, 'R': .3}, carry='bowl', seed=28, step=.03, comb=dict(wave=.04), knot=.85, face=N.face(head__oval=.5)),
    'dog': dict(beast=True), 'turkey': dict(beast=True),
}
P0.PEOPLE, P0.build = PEOPLE, build

if __name__ == '__main__':
    P0.main(sys.argv[1:])
