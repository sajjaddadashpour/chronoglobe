"""People of the summer of 1483: a water carrier, a mason, a cloth merchant, a doorkeeper of the church, a pilgrim, a widow, a girl, a reader, an old guide. Uses the processor only.

    python3.13 tools/places/one-hill/mamluk_people.py [name ... | pack]      # writes crew-mamluk.glb, -colour.webp, -form.webp

They are fetched only near their stops (`crews` in place.json).
What is known. Felix Fabri saw people with pails and pitchers at the water, masons at their marble, old doorkeepers with long beards and fine linen turbans. He names his old guide Elphahallo and praises him.
Obadiah writes of many widows, and of prayers before sunrise. Wound turbans of white linen are in many pictures of these years.
What is ours. Every face, body, pose and colour. The sultan, Felix Fabri and Obadiah are not shown, and no holy person is.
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
P0.STEM, P0.SHARP = 'crew-mamluk', (82, 72)
P0.WORK = A.WORK = os.environ.get('MAMLUK_WORK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-mamluk')
os.makedirs(P0.WORK, exist_ok=True)
face, WOMAN, MAN = H.face, H.WOMAN, H.MAN
MADDER, INDIGO, CREAM, UNDYED, BROWN, OCHRE, SMOKE, LINEN = H.MADDER, H.INDIGO, H.CREAM, H.UNDYED, H.BROWN, H.OCHRE, H.SMOKE, H.LINEN
SHORT = dict(MAN, bare=.60, long=.88, trim=UNDYED, belt=(BROWN, BROWN))
LONG = dict(MAN, bare=.42, long=1.18)
WHITE, PURPLE = (232, 226, 210), (92, 44, 70)
CAMEL, BLACK = (156, 122, 84), (52, 44, 42)
ROSE, SAFFRON, SEA, OLIVE = (164, 84, 84), (206, 156, 62), (62, 108, 116), (112, 116, 76)


def turban(head, rgb, tall=1.0, seed=0):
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
    parts.append(S.grid(np.stack(rows), np.array(rgb) * .86, 'turban', True))
    for k in range(7):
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


def build(name, who):
    parts = first(name, who)
    if who.get('turban'):
        parts += turban(next(p for p in parts if p['name'] == 'head')['v'], who['turban'], who.get('high', 1.), who['seed'])
    return parts


C.A.build = P0.build = S.build = build
PEOPLE = {
    'carrier': dict(SHORT, age=.24, build=(.25, -.1), skin=N.middle('male'), tall=1.72, long=.98, tunic=(104, 126, 138), tstripe=CREAM, trim=CREAM, belt=(MADDER, BROWN), seed=901, beard=.35, hair=(30, 26, 24), nod=.12, turban=(222, 212, 190), high=.85, arms=A.HOLD, palm=A.INWARD, grip={'L': .6, 'R': .6}, face=face(head__oval=.4)),
    'mason': dict(SHORT, age=.42, build=(.4, .1), skin=N.middle('male'), tall=1.70, long=.94, tunic=(188, 168, 132), tstripe=(132, 66, 52), trim=(132, 66, 52), seed=903, beard=.6, hair=(52, 42, 36), nod=.14, turban=(176, 92, 62), high=.8, arms=A.TALK, palm={'L': (0, -1, 0), 'R': (.1, .6, .8)}, grip={'L': .4, 'R': .6}, face=face(head__square=.3)),
    'merchant': dict(LONG, age=.54, build=(.15, .35), skin=N.middle('male'), tall=1.69, long=1.26, wide=.43, tunic=(74, 104, 88), tstripe=SAFFRON, trim=SAFFRON, belt=(CREAM, MADDER), seed=905, beard=.85, hair=(104, 96, 88), nod=.06, turban=WHITE, high=1.1, arms=A.TALK, palm={'L': (0, -1, 0), 'R': (.1, .6, .8)}, grip={'L': .3, 'R': .3}, wrap=((150, 72, 60), .30, False), wtrim=SAFFRON, face=face(head__round=.3)),
    'doorkeeper': dict(LONG, age=.78, build=(-.05, .15), skin=N.old('male'), tall=1.68, long=1.28, tunic=(206, 196, 172), trim=(70, 96, 120), belt=(INDIGO, BROWN), seed=907, beard=1.0, hair=(220, 216, 210), nod=.08, turban=(240, 236, 226), high=1.25, arms=A.HOLD, palm=A.INWARD, grip={'L': .5, 'R': .5}, wrap=((70, 88, 112), .28, False), wtrim=(206, 196, 172), face=face(head__oval=.4, nose__hump_incr=.15)),
    'pilgrim': dict(LONG, age=.40, build=(.0, .0), skin=N.middle('male'), tall=1.75, long=1.20, tunic=(214, 206, 188), trim=(180, 168, 146), belt=(BROWN, BROWN), seed=909, beard=.7, hair=(126, 92, 60), nod=.10, arms=A.HOLD, palm=A.INWARD, grip={'L': .4, 'R': .4}, wrap=((92, 82, 74), .30, True), wtrim=(120, 104, 90), face=face(head__oval=.5)),
    'widow': dict(WOMAN, age=.66, build=(-.1, .05), skin=N.old('female'), tall=1.57, long=1.24, wide=.40, tunic=(108, 84, 104), tstripe=CREAM, trim=CREAM, belt=(UNDYED, BROWN), seed=911, band=CREAM, comb=dict(wave=.06), hair=(168, 160, 152), nod=.10, arms=A.TALK, palm={'L': (0, -1, 0), 'R': (.1, .6, .8)}, grip={'L': .4, 'R': .3}, wrap=((226, 218, 200), .28, True), wtrim=(108, 84, 104), face=face(head__oval=.3)),
    'girl': dict(WOMAN, age=.04, build=(-.2, -.1), skin=N.young('female'), tall=1.16, long=.94, wide=.30, tunic=(188, 98, 70), tstripe=CREAM, trim=(70, 96, 120), belt=(INDIGO, BROWN), seed=913, band=CREAM, comb=dict(wave=.07), hair=(44, 32, 26), nod=-.12, arms=A.HOLD, palm=A.INWARD, grip={'L': .5, 'R': .5}, face=face(head__round=.5, eyes__scale_incr=.3)),
    'reader': dict(LONG, age=.60, build=(-.15, -.05), skin=N.old('male'), tall=1.67, long=1.24, tunic=(92, 84, 76), tstripe=(200, 184, 150), trim=(200, 184, 150), belt=(BROWN, BROWN), seed=915, beard=.95, hair=(146, 138, 130), nod=.20, arms=A.HOLD, palm=A.INWARD, grip={'L': .4, 'R': .4}, wrap=((232, 226, 210), .30, True), wtrim=(58, 76, 104), face=face(head__oval=.5)),
    'guide': dict(LONG, age=.92, build=(-.3, -.15), skin=N.old('male'), tall=1.62, long=1.14, tunic=(172, 148, 108), trim=(110, 84, 62), belt=(MADDER, BROWN), seed=917, beard=1.0, hair=(232, 228, 222), nod=.04, turban=(228, 216, 190), high=.95, arms=A.TALK, palm={'L': (0, -1, 0), 'R': (.1, .6, .8)}, grip={'L': .5, 'R': .3}, wrap=((120, 96, 74), .32, False), wtrim=(206, 156, 62), face=face(head__oval=.4, nose__hump_incr=.25)),
}
A.PEOPLE = P0.PEOPLE = N.PEOPLE = C.PEOPLE = B.PEOPLE = H.PEOPLE = S.PEOPLE = PEOPLE

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
