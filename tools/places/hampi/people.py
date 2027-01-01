#!/usr/bin/env python3
"""The people of the lake works near Hospet, about 1520: bodies from MakeHuman (CC0), dress cut and draped in Blender. Uses the processor only.

    python3.13 -m pip install bpy numpy pillow scipy embreex
    python3.13 tools/places/hampi/people.py [name ... | pack]     # writes people.glb, people-colour.webp, people-form.webp
    python3.13 tools/places/look.py hampi out/ carrier            # a quick look

Duarte Barbosa, who knew the coast and wrote about 1518, describes the dress of the city: men with a cloth folded tight round the hips, a short white
shirt open in front, small turbans or tall caps; women in one white or bright cloth of about five yards, girt round them with the end thrown over one shoulder
and the other left bare, flowers in the knot of the hair. Who wore what at the dam is not written: we gave the labourers the hip cloth and a wound head cloth. Every
face, build, colour and pose is ours. They are nobody's portrait.
Bodies and linen are those of Amarna's household, the basket, hoe and turban those of its diggers; the wrapped cloth is made here.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'amarna'))
os.environ.setdefault('PEOPLE_WORK', os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-hampi'))
import diggers as G  # noqa: E402

sys.path.append(HERE)
import court_people as C  # noqa: E402

F, N, P0 = G.F, G.N, G.P0
T = P0  # the name look.py asks for
P0.STEM, P0.OUT = 'people', os.path.join(HERE, '..', '..', '..', 'public', 'places', 'hampi')
P0.WORK = os.environ['PEOPLE_WORK']
P0.LOW.update(wrap=1500, end=420, tuft=200, garland=500, cone=420, jar=500)
plain = G.build


def cut_by(v, t, d):
    """What is left of triangles on the side where d, given at their corners, is above nought."""
    v, d, out = [*v], [*d], []
    seen = {}

    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in seen:
            s = d[a] / (d[a] - d[b])
            seen[k] = len(v)
            v.append(v[a] + (v[b] - v[a]) * s)
            d.append(0.)
        return seen[k]
    for tri in t:
        on = [d[i] >= 0 for i in tri]
        if all(on):
            out.append(tuple(tri))
        elif any(on):
            k = on.index(True) if sum(on) == 1 else (on.index(False) + 1) % 3
            a, b, c = tri[k], tri[(k + 1) % 3], tri[(k + 2) % 3]
            if sum(on) == 1:
                out.append((a, mid(a, b), mid(a, c)))
            else:
                p, q = mid(b, c), mid(a, c)
                out += [(a, b, p), (a, p, q)]
    return np.array(v), np.array(out), np.array(d)


def wrapped(B, P, who, far, over=None):
    """A cloth that lies on the body: between two slanting lines from the right side up to the left shoulder. far: how far it stands off."""
    f = B.faces[(B.faces < N.INNER).all(1)]
    K = B.at('neck01')[2]
    near = np.abs(B.v[f, 1]).max(1) < .215 * K / 1.4
    f = f[near & (B.v[f, 2].min(1) > K * .60) & (B.v[f, 2].max(1) < K * 1.03)]
    uv = np.zeros((len(f), f.shape[1], 2))
    p, t, _ = N.refine(P, f, uv, 2)
    r, _, _ = N.refine(B.v, f, uv, 2)
    y, z = r[:, 1] / K, r[:, 2] / K
    top = .845 + .155 * np.clip((y + .10) / .17, 0, 1) ** 1.25 + .004 * np.sin(y * 90)  # bare on the right, over the shoulder on the left
    d = top - z
    d = np.minimum(d, (.132 - y) * 2)  # it ends at the left arm
    if over:  # a narrow cloth: cut off below as well
        d = np.minimum(d, z - (top - over - .05 * np.clip(.10 - y, 0, 1)))
    n = N.normals(p, t)
    run = (z - .9 * y) * 95 + 2.2 * N.smooth_noise(r, 7, who['seed'])
    fold = .6 * np.sin(run) + .4 * np.sin(run * 2.3 + 1)
    p = p + n * (far + .0034 * fold)[:, None]
    shade = np.array(who['cloth'], float) * (.90 + .10 * fold)[:, None]
    edge = np.clip(1 - d / .014, 0, 1)
    shade = np.where((edge > .05)[:, None], np.array(who['border'], float) * (.92 + .08 * fold)[:, None], shade)
    m = len(p)
    q, t, _ = cut_by(np.concatenate([p, shade], 1), t, d)
    p, shade = q[:, :3], q[:, 3:]
    back = p - 0
    used = np.unique(t)
    new = -np.ones(len(p), int)
    new[used] = np.arange(len(used))
    p, shade, t = p[used], shade[used], new[t]
    del back, m
    c = N.normals(p, t)
    return dict(v=np.concatenate([p, p - c * .0035]), t=np.concatenate([t, t[:, ::-1] + len(p)]), rgb=np.concatenate([shade, shade * .8]), name='wrap')


def hanging(B, P, who, long):
    """The end of the cloth, hanging down the back from the left shoulder."""
    K = B.at('neck01')[2]
    f = (B.faces < N.INNER).all(1)
    body = P[np.unique(B.faces[f])]
    u, h = np.meshgrid(np.linspace(-1, 1, 41), np.linspace(0, 1, 60))
    y = .070 + .012 * h + u * (.052 + .020 * h)
    z = K * (.985 - long * h)
    x = np.zeros_like(y)
    for i in range(len(h)):
        on = body[(np.abs(body[:, 2] - z[i, 0]) < .035) & (np.abs(body[:, 1] - y[i, 20]) < .07)]
        x[i] = on[:, 0].min() if len(on) else x[i - 1]
    lo = np.minimum.accumulate(x[:, 0])
    fold = .012 * np.sin(u * 9 + 1.2 * np.sin(h * 3)) * (.4 + .6 * h)
    v = np.stack([lo[:, None] - .013 + fold * .7, y, z], 2).reshape(-1, 3)
    i = (np.arange(40) + np.arange(59)[:, None] * 41).ravel()
    t = np.concatenate([np.stack([i, i + 1, i + 42], 1), np.stack([i, i + 42, i + 41], 1)])
    rgb = np.array(who['cloth'], float) * (.9 + .10 * np.sin(u * 9 + 1.2 * np.sin(h * 3)))[..., None]
    rgb = np.where(((h > .90) | (np.abs(u) > .90))[..., None], np.array(who['border'], float), rgb).reshape(-1, 3)
    return dict(v=np.concatenate([v, v + [.004, 0, 0]]), t=np.concatenate([t, t[:, ::-1] + len(v)]), rgb=np.concatenate([rgb, rgb * .85]), name='end')


def build(name, who):
    parts = plain(name, who)
    B = N.make_body(who)
    end = N.pose(B, who, 1.)
    P = end.posed()
    drop = np.array([0, 0, P[np.unique(B.faces[(B.faces < N.INNER).all(1)]), 2].min()])
    put, k = F.SEEN['put'], who['tall'] / 1.7356
    new = []
    if who.get('wrap'):
        new.append(wrapped(B, P, who, .012, who.get('narrow')))
        new.append(hanging(B, P, who, who.get('hang', .42)))
    if who.get('flowers'):  # jasmine round the knot at the back of the head
        u, h = np.meshgrid(np.linspace(0, 2 * np.pi, 73), np.linspace(0, np.pi, 37))
        o = np.array([-.180, 0, .004])  # the knot itself: strands wound round an axis that points back
        r = 1 + .035 * np.sin(u * 3 + h * 16)
        q = np.stack([o[0] - .040 * np.cos(h), o[1] + .050 * np.sin(h) * np.cos(u) * r, o[2] + .050 * np.sin(h) * np.sin(u) * r], 2).reshape(-1, 3)
        i = (np.arange(72) + np.arange(36)[:, None] * 73).ravel()
        t = np.concatenate([np.stack([i, i + 1, i + 74], 1), np.stack([i, i + 74, i + 73], 1)])
        v = put(q)
        if (N.normals(v, t) * (v - v.mean(0))).sum() < 0:
            t = t[:, ::-1]
        new.append(dict(v=v, t=t, rgb=(np.array(who['hair'], float) * (1 + .25 * np.sin(u * 3 + h * 16))[..., None]).reshape(-1, 3), name='tuft'))
        rng = np.random.default_rng(who['seed'])
        for q in np.linspace(0, 2 * np.pi, 46, endpoint=False):
            p = put([[o[0] + .010 + .005 * np.sin(q * 5), .054 * np.cos(q), o[2] + .054 * np.sin(q)]])[0]
            new.append(F.tube([p - [.007, 0, 0], p, p + [.007, 0, 0]], [.004, .0085, .003], (244, 240, 222) if rng.random() < .8 else (236, 168, 84), 'garland', 6))
    if who.get('cone'):  # the tall cap of the court, of stiff cloth
        u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 73), np.linspace(0, 1, 40))
        r = np.interp(v, [0, .1, .75, .93, 1], [1.02, 1.0, .74, .48, 0])
        base = .042 - .030 * np.clip(-np.cos(u), 0, 1) * (1 - v)
        p = np.stack([-.088 + r * np.cos(u) * .101 - .05 * v ** 2, r * np.sin(u) * .083, base + .205 * np.sin(np.minimum(v, 1) * np.pi / 2)], 2).reshape(-1, 3)
        i = (np.arange(72) + np.arange(39)[:, None] * 73).ravel()
        t = np.concatenate([np.stack([i, i + 1, i + 74], 1), np.stack([i, i + 74, i + 73], 1)])
        lace = (np.abs(np.sin(u * 8 + v * 9)) * np.abs(np.sin(u * 8 - v * 9)) > .86) | (v < .09)
        new.append(dict(v=put(p), t=t, rgb=np.where(lace[..., None], np.array((206, 162, 76.)), np.array((238, 230, 208.))).reshape(-1, 3), name='cone'))
    if who.get('tuft'):  # the head of a priest: shaved but for a lock tied at the back
        s = np.linspace(0, 1, 20)
        line = np.stack([-.158 - .032 * np.sin(s * np.pi) - .01 * s, .006 * np.sin(s * 6), .070 - .080 * s], 1)
        new.append(F.tube(put(line), .016 * np.sin(np.pi * np.clip(s * .9 + .08, 0, 1)) ** .7 * k, (34, 28, 26), 'tuft', 12))
    if who.get('pot'):  # a round pot of red clay on the head, with a ring of cloth under it
        at = G.TOPS['top'] if who.get('hat') else put([[-.088, 0, .118]])[0]
        prof = np.array([(.03, 0), (.10, .018), (.150, .075), (.158, .125), (.130, .180), (.072, .214), (.062, .232), (.088, .252), (.084, .258), (.055, .236), (.02, .225)])
        q = N.turned(prof, at + [0, 0, .012], (160, 82, 52)) if 'turned' in dir(N) else None
        q['name'] = 'jar'
        new.append(q)
        a = np.linspace(0, 2 * np.pi, 50)
        new.append(F.tube(np.stack([np.cos(a) * .058, np.sin(a) * .058, 0 * a + .012], 1) + at, .016, (206, 196, 170), 'garland', 10))
    for p in new:
        p['v'] = p['v'] - drop
    parts = parts + new + C.dress(parts, who, B, end, P, drop, put, k, F, N)
    return C.seated(parts, who, N.tris) if who.get('sit') else parts


kin, both, SKIN = N.kin, N.both, N.SKIN
RAISE = {'L': ((-.02, .10, -.28), (.05, .27, .86)), 'R': ((.02, -.19, .18), (.03, -.13, 2.02))}
TWO = {'L': ((.02, .20, .17), (.03, .17, 1.98)), 'R': ((.02, -.20, .17), (.03, -.17, 1.98))}
PRAY = {'L': ((.05, .10, -.25), (.235, .022, 1.17)), 'R': ((.05, -.10, -.25), (.235, -.022, 1.17))}
HIP = dict(N.BASE, sex='male', skin=SKIN.format('young', 'male'), dress='kilt', low=.40, folds=8, style='short', locks=dict(long=.020, wide=.0060, lift=.0030, body=.0034, trim=.050, nape=-.072, curl=.3), stubble=.14, hair=(30, 25, 23), kin=kin(.18), border=(150, 52, 40), cloth=(222, 212, 190))
SARI = dict(N.BASE, sex='female', skin=SKIN.format('young', 'female'), dress='kilt', low=.085, foot=(.190, .215), folds=15, style='short', locks=dict(long=.050, wide=.0070, lift=.0016, body=.0040, trim=.045, nape=-.060, curl=0), hair=(28, 23, 22), kin=kin(.15), wrap=True, flowers=True)
PEOPLE = {
    'carrier': dict(HIP, tall=1.62, age=.22, build=(.55, -.45), seed=41, linen=(206, 194, 166), tan=(0.58, 0.50, 0.42), hat='turban', hatcloth=(196, 186, 160), holds='basket', arms=TWO, palm={'L': (0, -1, .3), 'R': (0, 1, .3)}, grip={'L': .35, 'R': .35}, step=.09, face={'nose/nose-hump-incr': .3, 'head/head-oval': .4, **both('cheek/cheek-bones-incr', .3)}),
    'digger': dict(HIP, tall=1.60, age=.40, build=(.75, -.30), seed=42, linen=(168, 96, 64), tan=(0.54, 0.46, 0.39), hat='turban', hatcloth=(178, 74, 52), holds='hoe', bow=.42, nod=.20, step=.12, low=.44, arms=G.PEOPLE['digger']['arms'], palm=G.PEOPLE['digger']['palm'], grip={'L': .85, 'R': .85}, face={'nose/nose-width3-incr': .3, 'head/head-square': .3}),
    'bearer': dict(SARI, tall=1.52, age=.18, build=(.25, -.25), seed=43, linen=(166, 54, 44), cloth=(166, 54, 44), border=(212, 166, 76), belt=(166, 54, 44), tan=(0.63, 0.56, 0.49), hat=None, holds=None, pot=False, arms=RAISE, palm={'L': N.FLAT['L'], 'R': (0, 1, .3)}, grip={'L': .3, 'R': .35}, step=.05, face={'head/head-oval': .6, **both('eyes/eye-scale-incr', .3)}),
    'water': dict(SARI, tall=1.50, age=.48, build=(.05, .15), seed=44, linen=(204, 150, 62), cloth=(204, 150, 62), border=(122, 44, 52), belt=(204, 150, 62), tan=(0.65, 0.58, 0.51), pot=True, arms=RAISE, palm={'L': N.FLAT['L'], 'R': (0, 1, .3)}, grip={'L': .3, 'R': .35}, step=.04, face={'head/head-round': .4, **both('cheek/cheek-volume-incr', .3)}),
    'mason': dict(HIP, tall=1.63, age=.55, build=(.50, -.05), seed=45, skin=SKIN.format('middleage', 'male'), linen=(224, 214, 190), low=.36, tan=(0.60, 0.53, 0.46), hat='turban', hatcloth=(226, 218, 198), holds='chisel', arms=F.PEOPLE['carver']['arms'], palm=F.PEOPLE['carver']['palm'], grip={'L': .85, 'R': .85}, stubble=.35, face={'nose/nose-hump-incr': .5, 'chin/chin-width-incr': .3}),
    'captain': dict(HIP, tall=1.68, age=.55, build=(.15, .40), seed=46, skin=SKIN.format('middleage', 'male'), dress='robe', low=.20, cut=dict(half=.33, sleeve=.50, folds=19, blouse=.018), linen=(240, 234, 220), belt=(176, 58, 46), sash=.045, tan=(0.71, 0.66, 0.59), hat=None, cone=True, arms=N.TALK, palm=N.OPEN, grip={'L': .3, 'R': .14}, turn=.10, stubble=.30, wrap=False, face={'head/head-fat-incr': .3, 'nose/nose-hump-incr': .4, 'nose/nose-scale-vert-incr': .2}),
    'priest': dict(HIP, tall=1.60, age=.85, build=(-.25, .05), seed=47, skin=SKIN.format('old', 'male'), low=.10, folds=13, linen=(238, 232, 214), cloth=(238, 232, 214), border=(188, 110, 52), wrap=True, narrow=.13, tan=(0.69, 0.64, 0.57), style='shaved', tuft=True, stubble=.06, arms=PRAY, palm={'L': (0, -1, 0), 'R': (0, 1, 0)}, grip={'L': .02, 'R': .02}, nod=.12, face={'head/head-age-incr': .4, **both('cheek/cheek-volume-decr', .5)}),
    'driver': dict(HIP, tall=1.58, age=.05, build=(.20, -.45), seed=48, linen=(70, 92, 116), low=.38, tan=(0.56, 0.49, 0.42), hat='turban', hatcloth=(206, 198, 176), carry='staff', arms=N.LEAN, grip={'L': .3, 'R': .75}, step=.04, face={'head/head-oval': .5}),
}
PEOPLE.update(C.cast(N, F, HIP, SARI, both, SKIN))
P0.LOW.update(C.LOW)
for who in PEOPLE.values():
    who.setdefault('hat', None)
PEOPLE['bearer'].update(holds='basket', hat='ring', hatcloth=(214, 200, 168))
plain_wrapped = G.wrapped


def headwear(end, B, P, who):
    if who['hat'] != 'ring':
        t = np.linspace(0, 1, 90)  # the cloth also lies over the crown of the head, wound inwards
        r, a = .078 * (1 - t) + .004, t * 2 * np.pi * 3.2
        over = [] if who['hat'] != 'turban' else [F.tube(F.SEEN['put'](np.stack([-.080 + np.cos(a) * r, np.sin(a) * r, .122 + .014 * t], 1)), .017, who['hatcloth'], 'turban', 8)]
        return [*plain_wrapped(end, B, P, who), *over]
    a = np.linspace(0, 2 * np.pi, 50)  # a pad of cloth under the load
    return [F.tube(F.SEEN['put'](np.stack([-.088 + np.cos(a) * .058, np.sin(a) * .058, 0 * a + .128], 1)), .016, who['hatcloth'], 'turban', 10)]


G.wrapped = headwear
P0.PEOPLE, P0.build = PEOPLE, build

# The feast has companies of its own, each fetched apart (`crews` in place.json), or a visitor would wait too long for the first step.
COMPANIES = {'court': ('king', 'minister', 'noble', 'fanner', 'shieldman'), 'dance': ('dancer-a', 'dancer-b', 'dancer-c', 'drummer', 'hornblower'), 'lamps': ('lamp-a', 'lamp-b', 'lady', 'guest'), 'ring': ('wrestler-a', 'wrestler-b', 'mahout')}


def pack():
    apart = {n for c in COMPANIES.values() for n in c}
    for stem, names in [('people', [n for n in PEOPLE if n not in apart]), *((f'crew-{k}', v) for k, v in COMPANIES.items())]:
        P0.STEM, P0.PEOPLE = stem, {n: PEOPLE[n] for n in names}
        P0.main(['pack'])
        print(stem, *(os.path.getsize(os.path.join(P0.OUT, stem + e)) // 1000 for e in ('.glb', '-colour.webp', '-form.webp')), 'KB')


if __name__ == '__main__':
    P0.main([n for n in sys.argv[1:] if n != 'pack']) if sys.argv[1:] != ['pack'] else pack()
