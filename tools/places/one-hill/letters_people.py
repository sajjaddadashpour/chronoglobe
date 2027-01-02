"""The ruler's court of Jerusalem about 1350 BCE: the ruler, his scribe, two soldiers of the garrison and four young women who are sent away. Uses the processor only.

    python3.13 tools/places/one-hill/letters_people.py [name ... | pack]      # writes crew-letters.glb, -colour.webp, -form.webp

They are fetched only near the ruler's house and the gate (`crews` in place.json).
What is known. The ruler writes of soldiers from Kash, the land south of Egypt; of a garrison of fifty men; of twenty-one maidservants given as a
present for the king (EA 287, 288, 289). Tombs at Thebes of these years show soldiers from the south in short kilts, with bows and staves.
What is ours. Every face, body, pose and colour. No picture of a person of this town is known, and nobody here is a portrait.
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location('town_people', os.path.join(HERE, 'people.py'))
N = importlib.util.module_from_spec(s)
sys.modules['town_people'] = N
s.loader.exec_module(N)
A, P0 = N.A, N.P0
T = P0
P0.STEM = 'crew-letters'
P0.WORK = A.WORK = os.environ.get('LETTERS_WORK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-letters')
P0.LOW.update(hair=3300, body=2500, head=2500, hands=1150)  # eight figures in one fetch: a little plainer than the townspeople
os.makedirs(P0.WORK, exist_ok=True)
own_body, town_build = A.make_body, A.build


def make_body(who):  # people from the south of Egypt have their own build and face
    if not who.get('kin'):
        return own_body(who)
    b = A.Body({**A.frame(who['sex'], who['age'], who['kin'], *who.get('build', (0, 0)), proportions=.35), **who.get('face', {})})
    b.v *= who['tall'] / b.v[np.unique(b.faces), 2].max()
    b.head = np.array([b.v[b.meta['joints'][k['head']]].mean(0) for k in b.meta['bones']])
    return b


def rod(path, r, rgb, n=8):
    p = np.array(path, float)
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    x = np.cross(t, [0, 1, 0])
    x /= np.linalg.norm(x, axis=1, keepdims=True) + 1e-9
    y = np.cross(t, x)
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    r = np.broadcast_to(r, len(p))[:, None, None]
    v = (p[:, None] + r * (np.cos(a)[None, :, None] * x[:, None] + np.sin(a)[None, :, None] * y[:, None])).reshape(-1, 3)
    i = np.arange(n * (len(p) - 1))
    e = i // n * n + (i + 1) % n
    return dict(v=v, t=A.tris(np.stack([i, e, e + n, i + n], 1)), rgb=np.full((len(v), 3), rgb, float), name='carried')


def build(name, who):
    parts = town_build(name, who)
    hands = next(p for p in parts if p['name'] == 'hands')['v']
    left, right = hands[hands[:, 1] > 0].mean(0), hands[hands[:, 1] < 0].mean(0)
    if who.get('bow'):  # a plain bow as tall as his chest, held by the middle
        u = np.linspace(-1, 1, 30)
        g = right + [.012, 0, 0]
        parts.append(rod(np.stack([g[0] + .16 * (1 - u ** 2) - .16 + .035 * np.exp(-((np.abs(u) - 1) / .12) ** 2), np.full(30, g[1]), g[2] + .66 * u], 1), .013 * (1 - .45 * np.abs(u)), (122, 76, 44)))
        parts.append(rod([[g[0] - .13, g[1], g[2] - .655], [g[0] - .13, g[1], g[2]], [g[0] - .13, g[1], g[2] + .655]], .0022, (206, 190, 150), 4))
    if who.get('tablet'):  # wet clay in the left hand, a cut reed in the right. The letter EA 288 measures 16.2 by 10.5 cm
        n, c = 14, left + np.array([.045, -.035, .035])
        a, b = np.meshgrid(np.linspace(0, 2 * np.pi, 28, endpoint=False), np.linspace(-np.pi / 2, np.pi / 2, n))
        pw = lambda x, p: np.sign(x) * np.abs(x) ** p  # noqa: E731
        q = np.stack([.081 * pw(np.cos(a), .35) * np.cos(b) ** .3, .0525 * pw(np.sin(a), .35) * np.cos(b) ** .3, .013 * np.sin(b)], 2).reshape(-1, 3)
        k = .35
        q = np.stack([q[:, 0] * np.cos(k) - q[:, 2] * np.sin(k), q[:, 1], q[:, 0] * np.sin(k) + q[:, 2] * np.cos(k)], 1)
        i = np.arange(28 * (n - 1))
        e = i // 28 * 28 + (i + 1) % 28
        parts.append(dict(v=q + c, t=A.tris(np.stack([i, e, e + 28, i + 28], 1)), rgb=np.full((len(q), 3), (150, 116, 88), float), name='carried'))
        tip = c + [.02, -.02, .022]
        parts.append(rod([tip, (tip + right) / 2, right + [.0, -.01, .03]], .0036, (196, 168, 104), 6))
    if who.get('bundle'):  # all that she takes with her, tied in a cloth
        m = (left + right) / 2 + [.05, 0, .01]
        a, b = np.meshgrid(np.linspace(0, 2 * np.pi, 30, endpoint=False), np.linspace(-np.pi / 2, np.pi / 2, 16))
        r = 1 + .055 * np.sin(2 * a + 1.3 * np.sin(3 * b)) + .045 * np.sin(7 * a + 5 * b) * np.clip(b, 0, 1) + .03 * np.sin(4 * a - 3 * b) + .42 * np.exp(-((b - 1.38) / .16) ** 2) * (1 + .5 * np.cos(2 * a))  # slack cloth, drawn together in a knot
        q = np.stack([.090 * np.cos(a) * np.cos(b) * r, .125 * np.sin(a) * np.cos(b) * r, .085 * np.sin(b) * r], 2).reshape(-1, 3)
        i = np.arange(30 * 15)
        e = i // 30 * 30 + (i + 1) % 30
        parts.append(dict(v=q + m, t=A.tris(np.stack([i, e, e + 30, i + 30], 1)), rgb=np.array(who['bundle'], float) * (.90 + .10 * np.sin(7 * a + 5 * b)).reshape(-1, 1), name='carried'))
    return parts


A.make_body, A.build = make_body, build
face, WOMAN, MAN = N.face, N.WOMAN, N.MAN
SOUTH = {'african': .92, 'caucasian': .08}
DEEP = (.92, .84, .78)
CROP = dict(long=.012, curl=1.0, trim=.008, nape=-.072)
LINEN = (232, 226, 208)
GRIPS = {'L': .35, 'R': .92}
SOLDIER = dict(MAN, kin=SOUTH, skin='skin_young_african_male.jpg', tan=DEEP, hair=(24, 20, 19), locks=CROP, tunic=LINEN, trim=(150, 54, 40), belt=((150, 54, 40), (206, 160, 84)))
PEOPLE = {
    'archer': dict(SOLDIER, age=.18, build=(.65, -.2), tall=1.76, dress='kilt', cloth=LINEN, belt=None, arms={'L': A.DOWN['L'], 'R': ((.02, -.11, -.27), (.20, -.27, .98))}, palm={'L': (1, 0, .1), 'R': (0, 1, 0)}, grip=GRIPS, bow=True, step=.03, seed=21, turn=.18,
        face=face(head__oval=.4, cheek__bones_incr=.4)),
    'comrade': dict(SOLDIER, age=.42, build=(.5, .1), tall=1.71, dress='kilt', cloth=(164, 104, 62), belt=None, arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, step=.02, seed=24, turn=-.16,
        face=face(head__rectangular=.4, cheek__volume_incr=.3)),
    'ruler': dict(MAN, age=.50, build=(.2, .2), skin=N.middle('male'), tall=1.68, long=1.14, wide=.40, tunic=(138, 44, 40), tstripe=('town', (226, 196, 130), (44, 62, 104)), trim=(222, 190, 120), belt=((222, 190, 120), (44, 62, 104)), arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .2}, seed=26, beard=.8, band=(222, 200, 150), nod=.05,
        face=face(nose__hump_incr=.7, head__rectangular=.4, cheek__volume_decr=.3)),
    'scribe': dict(MAN, age=.36, build=(-.25, -.1), skin=N.middle('male'), tall=1.65, long=1.02, tunic=LINEN, tstripe=(52, 74, 112), trim=(52, 74, 112), belt=((52, 74, 112), (230, 222, 202)), arms={'L': ((.03, .06, -.27), (.27, .07, 1.14)), 'R': ((.03, -.06, -.27), (.29, -.05, 1.20))}, palm={'L': (0, .2, 1), 'R': (0, 1, .4)}, grip={'L': .25, 'R': .75}, tablet=True, seed=28, beard=.25, nod=.30,
        face=face(nose__hump_incr=.3, head__oval=.5, cheek__volume_decr=.4)),
    'maid': dict(WOMAN, age=.10, build=(-.1, -.1), skin=N.young('female'), tall=1.54, long=1.12, wide=.37, tunic=(64, 88, 118), tstripe=('town', (230, 222, 202), (146, 50, 38)), trim=(230, 222, 202), band=(230, 222, 202), belt=((230, 222, 202), (146, 50, 38)), arms=A.HOLD, palm=A.INWARD, grip={'L': .45, 'R': .45}, bundle=(196, 168, 120), step=.06, seed=31, nod=.12,
        face=face(head__oval=.5, nose__hump_incr=.2)),
    'sister': dict(WOMAN, age=.14, build=(.1, .1), skin=N.young('female'), tall=1.58, long=1.12, wide=.38, tunic=(196, 150, 84), tstripe=('town', (120, 48, 40), (230, 222, 202)), trim=(120, 48, 40), belt=((120, 48, 40), (230, 222, 202)), arms=A.DOWN, step=.06, seed=33, turn=.45, comb=dict(wave=.06),
        face=face(cheek__bones_incr=.3, nose__hump_incr=.4)),
    'cousin': dict(WOMAN, age=.02, build=(-.3, -.3), skin=N.young('female'), tall=1.49, long=1.08, wide=.36, tunic=(226, 216, 190), tstripe=('town', (150, 62, 46), (60, 78, 112)), trim=(150, 62, 46), band=(150, 62, 46), belt=((150, 62, 46), (226, 216, 190)), arms=A.DOWN, step=.05, seed=35, turn=-.25, nod=.10,
        face=face(head__oval=.7, eyes__scale_incr=.3)),
    'friend': dict(WOMAN, age=.18, build=(.2, .2), skin=N.young('female'), tall=1.56, long=1.10, wide=.38, tunic=(132, 60, 62), tstripe=(214, 198, 164), trim=(214, 198, 164), belt=((214, 198, 164), (70, 60, 56)), arms=A.HOLD, palm=A.INWARD, grip={'L': .45, 'R': .45}, bundle=(120, 74, 62), step=.05, seed=37, turn=.12, comb=dict(wave=.03),
        face=face(head__round=.4, cheek__volume_incr=.3)),
}
A.PEOPLE = P0.PEOPLE = N.PEOPLE = PEOPLE
pose, head_of = A.pose, A.head_of
P0.build, P0.pose = build, pose

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
