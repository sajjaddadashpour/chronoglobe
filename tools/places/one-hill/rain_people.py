"""People of a morning in May 1865: a water carrier, a keeper of the sanctuary, a girl with hawthorn, two who pray at the wall, a cook, a child with a bowl, a doorkeeper, a boy with a book. Uses the processor only.

    python3.13 tools/places/one-hill/rain_west.py                          # first those in clothes with long sleeves, into the same work folder
    python3.13 tools/places/one-hill/rain_people.py [name ... | pack]      # writes crew-rain.* and crew-hearth.*

What is known. Mary Rogers tells of the girl with the white hawthorn. Red caps with a cloth wound round them, and white sheets over head and body are in many pictures of the city in these years.
What is ours. Every face, body, pose and colour. Nobody's portrait: the pasha, the rabbis and the consul of the story are spoken of and not shown, and no holy person is.
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location('ashes_people', os.path.join(HERE, 'ashes_people.py'))
S = importlib.util.module_from_spec(s)
sys.modules['ashes_people'] = S
s.loader.exec_module(S)
H, B, C, N, A, P0 = S.H, S.B, S.C, S.N, S.A, S.P0
P0.STEM, P0.SHARP = 'crew-rain', (82, 72)
P0.WORK = A.WORK = os.environ.get('RAIN_WORK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-rain')
os.makedirs(P0.WORK, exist_ok=True)
face, WOMAN, MAN = H.face, H.WOMAN, H.MAN
MADDER, INDIGO, CREAM, UNDYED, BROWN, OCHRE, SMOKE, LINEN = H.MADDER, H.INDIGO, H.CREAM, H.UNDYED, H.BROWN, H.OCHRE, H.SMOKE, H.LINEN
SHORT = dict(MAN, bare=.60, long=.88, trim=UNDYED, belt=(BROWN, BROWN))
LONG = dict(MAN, bare=.42, long=1.18)
WHITE, PURPLE = (232, 226, 210), (92, 44, 70)
CAMEL, BLACK = (156, 122, 84), (52, 44, 42)
ROSE, SAFFRON, SEA, OLIVE = (164, 84, 84), (206, 156, 62), (62, 108, 116), (112, 116, 76)


def turban(head, rgb, tall=1.0, seed=0, fez=None, turns=7):
    """A long strip of linen wound round a cap: seven turns that cross each other, each a soft roll."""
    top = head[:, 2].max()
    up = head[head[:, 2] > top - .13]
    c = np.array([(up[:, 0].max() + up[:, 0].min()) / 2, (up[:, 1].max() + up[:, 1].min()) / 2, top - .085])
    rx, ry = np.ptp(up[:, 0]) / 2, np.ptp(up[:, 1]) / 2
    q = np.random.default_rng(seed)
    a = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    parts = []
    rows = []  # the cap under it
    for b in np.linspace(.0, np.pi / 2 - .03, 9):
        rows.append(np.stack([c[0] + (rx + .012) * np.cos(b) ** .7 * np.cos(a), c[1] + (ry + .012) * np.cos(b) ** .7 * np.sin(a), np.full(72, c[2] + .05 + .085 * tall * np.sin(b))], 1))
    if fez:  # a stiff red cap with a flat top instead
        rows = [np.stack([c[0] + (rx + .010) * k * np.cos(a), c[1] + (ry + .010) * k * np.sin(a), np.full(72, c[2] + z)], 1) for k, z in ((1, .018), (1.0, .05), (.97, .085), (.92, .125), (.88, .152), (.80, .158), (.4, .160), (.08, .160), (.06, .168), (.01, .170))]
    parts.append(S.grid(np.stack(rows), np.array(fez) if fez else np.array(rgb) * .86, 'turban', True))
    if not rgb:
        return parts
    for k in range(turns):
        tilt, turn, r, lift = .30 * (-1) ** k * (1 - .06 * k), q.uniform(-.5, .5), .021 + .003 * q.uniform(-1, 1), .008 + .0125 * k * tall
        w = np.linspace(0, 2 * np.pi, 10, endpoint=False)
        shrink = .010 - .0045 * max(0, k - 3)
        mx, my = (rx + shrink) * np.cos(a), (ry + shrink) * np.sin(a)
        mz = lift + .055 * tilt * np.sin(a + turn) * 2 + .002 * np.sin(5 * a + k)
        ring = []
        for p in w:
            fold = r * (1 + .10 * np.sin(3 * p + k + a * 2))
            ring.append(np.stack([c[0] + mx + np.cos(a) * np.cos(p) * fold, c[1] + my + np.sin(a) * np.cos(p) * fold, c[2] + .012 + mz + np.sin(p) * fold * 1.15], 1))
        ring.append(ring[0])
        v = np.stack(ring)[::-1]
        parts.append(S.grid(v, np.array(rgb) * (1 - .03 * (k % 2)), 'turban', True))
    return parts


P0.LOW.update(turban=440)  # for each turn of the cloth
first = P0.build


def near_hands(parts):
    v = next(p for p in parts if p['name'] == 'hands')['v']
    return v[v[:, 1] > 0].mean(0), v[v[:, 1] < 0].mean(0)


def blossom(at, seed):
    """A branch of white hawthorn: a bent twig, small leaves, flowers in bunches."""
    q = np.random.default_rng(seed)
    parts, leaves, flowers = [], [], []
    for m, (dx, dy, h) in enumerate(((.10, .02, .40), (.16, .12, .27), (.14, -.12, .30))):
        s = np.linspace(0, 1, 9)
        low = np.array([0, 0, -.10 if not m else .06])
        p = at + low + np.stack([dx * s ** 1.4, dy * s, h * s], 1)
        parts.append(C.rod(p, .0055 - .003 * s, (92, 72, 56), 6))
        for k in range(15):
            b = p[2 + k % 7] + q.normal(0, .028, 3)
            for who, size, n in ((leaves, .021, 2), (flowers, .012, 4)):
                for _ in range(n):
                    d = q.normal(size=3)
                    d /= np.linalg.norm(d)
                    e = np.cross(d, q.normal(size=3))
                    e /= np.linalg.norm(e)
                    f = np.cross(d, e)
                    o = b + q.normal(0, .012, 3)
                    who.append(np.stack([o - e * size, o + f * size * .7, o + e * size, o - f * size * .7]))
    for quads, rgb in ((leaves, (84, 116, 58)), (flowers, (240, 236, 226))):
        v = np.concatenate(quads)
        i = np.arange(len(quads))[:, None] * 4
        t = np.concatenate([i + [0, 1, 2], i + [0, 2, 3], i + [0, 2, 1], i + [0, 3, 2]])
        w = np.concatenate([v, v + 1e-4])
        n = len(t) // 2
        t[n:] += len(v)
        parts.append(dict(v=w, t=t, rgb=np.full((len(w), 3), rgb, float), name='carried'))
    return parts


def extras(parts, who):
    """Head cloth and things in the hands. rain_west.py uses it too."""
    if who.get('turban') or who.get('fez'):
        parts += turban(next(p for p in parts if p['name'] == 'head')['v'], who.get('turban'), who.get('high', 1.), who['seed'], who.get('fez'), who.get('turns', 7))
    if who.get('branch'):
        parts += blossom(near_hands(parts)[1] + [.02, 0, .0], who['seed'])
    if who.get('bowl'):  # a bowl of soup held in both hands
        l, r = near_hands(parts)
        bowl = [(.001, 0), (.045, .002), (.05, .008), (.085, .040), (.100, .068), (.105, .070), (.100, .066), (.090, .052)]
        at = (l + r) / 2 + [.035, 0, .0]
        parts += [A.turned(bowl, at, (150, 92, 58)), A.turned([(.001, .054), (.05, .055), (.091, .053)], at, (206, 176, 122))]
    if who.get('jar'):  # a water jar held low in both hands
        l, r = near_hands(parts)
        pot = [(.001, 0), (.045, .003), (.085, .05), (.112, .12), (.108, .18), (.07, .235), (.044, .26), (.042, .285), (.058, .305), (.060, .31), (.050, .31), (.034, .285)]
        parts.append(A.turned(pot, (l + r) / 2 + [.075, 0, -.055], (172, 112, 76)))
    if who.get('book'):  # an open book on both hands
        l, r = near_hands(parts)
        at, u = (l + r) / 2 + [.03, 0, .035], np.linspace(-1, 1, 17)
        for k, rgb in ((0, (92, 52, 42)), (1, (232, 224, 204))):
            z = .012 * np.sin(np.abs(u) * np.pi) * k + .004 * k
            parts.append(S.grid(np.stack([at + np.stack([np.full(17, x) * (1 - .05 * k), u * .125 * (1 - .05 * k), z + x * .35], 1) for x in (-.085, 0, .085)]), rgb, 'carried', thick=.003))
    return parts


def build(name, who):
    return extras(first(name, who), who)


C.A.build = P0.build = S.build = build
FEZ, NAVY, EMERALD = (150, 40, 38), (48, 58, 92), (70, 104, 84)
TALK = dict(arms=A.TALK, palm={'L': (0, -1, 0), 'R': (.1, .6, .8)}, grip={'L': .4, 'R': .3})
PEOPLE = {
    'keeper': dict(LONG, age=.72, build=(.0, .2), skin=N.old('male'), tall=1.70, long=1.28, tunic=(214, 200, 164), tstripe=(132, 72, 60), trim=(132, 72, 60), belt=(EMERALD, CREAM), seed=923, beard=1.0, hair=(214, 210, 204), nod=.06, fez=FEZ, turban=WHITE, turns=6, high=1.0, **TALK, wrap=((66, 88, 78), .30, False), wtrim=(206, 176, 110), face=face(head__oval=.4)),
    'girl': dict(WOMAN, age=.10, build=(-.15, -.1), skin=N.young('female'), tall=1.46, long=1.12, wide=.34, tunic=NAVY, tstripe=(168, 50, 44), trim=(168, 50, 44), belt=(MADDER, OCHRE), seed=925, band=CREAM, comb=dict(wave=.07), hair=(44, 32, 26), nod=.02, arms={'L': A.DOWN['L'], 'R': ((.04, -.10, -.26), (.27, -.10, 1.02))}, palm={'L': (0, -1, 0), 'R': (.1, .9, .3)}, grip={'L': .4, 'R': .9}, branch=True, wrap=((232, 226, 210), .26, True), wtrim=(168, 50, 44), face=face(head__round=.4, eyes__scale_incr=.3)),
    'woman': dict(WOMAN, age=.52, build=(.0, .15), skin=N.middle('female'), tall=1.58, long=1.26, wide=.40, tunic=(122, 84, 96), tstripe=CREAM, trim=CREAM, belt=(UNDYED, BROWN), seed=927, band=CREAM, comb=dict(wave=.06), hair=(96, 82, 74), nod=.16, **S.CLASP, wrap=((236, 232, 222), .36, True), wtrim=(214, 206, 190), face=face(head__oval=.3)),
    'oldman': dict(LONG, age=.88, build=(-.25, -.1), skin=N.old('male'), tall=1.64, long=1.24, tunic=(58, 62, 78), trim=(84, 88, 104), belt=(SMOKE, BROWN), seed=929, beard=1.0, hair=(226, 222, 216), nod=.22, **S.CLASP, wrap=((230, 224, 208), .32, True), wtrim=(46, 52, 70), face=face(head__oval=.5)),
    'doorkeeper': dict(LONG, age=.60, build=(.1, .25), skin=N.middle('male'), tall=1.72, long=1.28, tunic=(84, 104, 126), tstripe=(214, 204, 180), trim=(214, 204, 180), belt=(MADDER, OCHRE), seed=941, beard=.85, hair=(138, 130, 122), nod=.04, fez=FEZ, turban=(238, 232, 216), turns=6, high=.9, arms=A.HOLD, palm=A.INWARD, grip={'L': .5, 'R': .5}, wrap=((112, 74, 54), .28, False), wtrim=(206, 176, 110), face=face(head__square=.2, nose__hump_incr=.15)),
    'carrier': {}, 'cook': {}, 'child': {}, 'reader': {}, 'sapper': {}, 'rodman': {}, 'photographer': {},  # made by rain_west.py
}
A.PEOPLE = P0.PEOPLE = N.PEOPLE = C.PEOPLE = B.PEOPLE = H.PEOPLE = S.PEOPLE = PEOPLE

if __name__ == '__main__':
    if 'pack' in sys.argv:  # two companies of six, so that a phone fetches less at once
        for stem, names in (('crew-rain', ('carrier', 'keeper', 'girl', 'sapper', 'rodman', 'photographer')), ('crew-hearth', ('woman', 'oldman', 'cook', 'child', 'doorkeeper', 'reader'))):
            P0.STEM, P0.PEOPLE = stem, {n: PEOPLE[n] for n in names}
            P0.main(['pack'])
    else:
        P0.main([a for a in sys.argv[1:] if a != '--'])
