"""People of the last city before Babylon, about 600 BCE, and of the autumn after the fire, 586 BCE: a scribe, a woman with a silver amulet, a steward, a
watchman; a man from Kush with a rope, a vinedresser, a child, a woman among stones. Uses the processor only.

    python3.13 tools/places/one-hill/babylon_people.py [name ... | pack]      # writes crew-babylon.glb, -colour.webp, -form.webp

They are fetched only near their stops (`crews` in place.json).
What is known. On the reliefs of Lachish (about 700 BCE, Nineveh) the women of Judah wear long plain dresses and a long shawl over head and back, the men short
beards, a wound cloth on the head and a fringed belt. The silver rolls of Ketef Hinnom, 3.9 and 9.7 cm long, were pierced for a cord. What is ours. Every face,
body, pose and colour; that the women here show their hair under the shawl's edge. Nobody here is a portrait. The prophet Jeremiah is not shown.
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name, *path):
    s = importlib.util.spec_from_file_location(name, os.path.join(HERE, *path))
    m = importlib.util.module_from_spec(s)
    sys.modules[name] = m
    s.loader.exec_module(m)
    return m


C = load('letters_people', 'letters_people.py')
N, A, P0, rod = C.N, C.A, C.P0, C.rod
P0.STEM = 'crew-babylon'
P0.WORK = A.WORK = os.environ.get('BABYLON_WORK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-babylon')
P0.LOW.update(top=4400, hair=2900)  # eight figures must stay under 1.8 MB on phones
os.makedirs(P0.WORK, exist_ok=True)
court_build = C.build
TIMBER, IRON, LINEN = (124, 90, 58), (96, 92, 88), (236, 232, 220)


def build(name, who):
    parts = court_build(name, who)
    hands = next(p for p in parts if p['name'] == 'hands')['v']
    left, right = hands[hands[:, 1] > 0].mean(0), hands[hands[:, 1] < 0].mean(0)
    if who.get('sheet'):  # a strip of papyrus over the left hand, a reed in the right
        n, m, c = 14, 5, left + np.array([.05, -.03, .035])
        u, w = np.meshgrid(np.linspace(-.5, .5, n), np.linspace(-.5, .5, m))
        q = np.stack([.17 * w, .26 * u, .012 * np.cos(u * 3) + .035 * w - .10 * np.clip(np.abs(u) - .36, 0, 1)], 2).reshape(-1, 3) + c
        i = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)[None]).ravel()
        f = np.stack([i, i + 1, i + n + 1, i + n], 1)
        k = len(q)
        parts.append(dict(v=np.concatenate([q, q - [0, 0, .0015]]), t=A.tris(np.concatenate([f, f[:, ::-1] + k])), rgb=np.full((2 * k, 3), (222, 202, 152), float), name='carried'))
        tip = c + [.02, -.05, .012]
        parts.append(rod([tip, (tip + right) / 2, right + [.0, -.01, .03]], .0036, (150, 112, 66), 6))
    if who.get('amulet'):  # a small roll of silver on a cord
        z = who['tall'] * .775
        a = np.linspace(-1, 1, 25)
        front = next(p for p in parts if p['name'] == 'top')['surf']
        front = np.asarray(front[0] if isinstance(front, tuple) else front)[..., :3].reshape(-1, 3)
        chest = front[(np.abs(front[:, 1]) < .03) & (np.abs(front[:, 2] - z) < .03)][:, 0].max() + .034
        parts.append(rod(np.stack([chest - .085 * np.abs(a) ** 1.6, .070 * a, z + .115 * np.abs(a) ** 1.3], 1), 0.0032, (92, 62, 42), 5))
        parts.append(rod([[chest + .004, -.026, z - .004], [chest + .004, 0, z - .004], [chest + .004, .026, z - .004]], .0105, (206, 206, 204), 10))
    if who.get('coil'):  # a rope in loops over the right hand, and rags in the left
        for j in range(6):
            t = np.linspace(0, 2 * np.pi, 26)
            r = .15 + .012 * np.sin(j * 2.1)
            parts.append(rod(np.stack([right[0] + .012 * (j - 2.5) + .01 * np.sin(t * 2 + j), right[1] + .075 * np.sin(t) * (1 + .1 * np.sin(j)), right[2] - r + .015 + r * np.cos(t)], 1), .0085, (168, 140, 96), 6))
        for j in range(3):
            t = np.linspace(0, 1, 9)
            parts.append(rod(np.stack([left[0] + .02 * np.sin(t * 3 + j), left[1] + .025 * (j - 1) * (1 + t), left[2] + .02 - (.22 + .05 * j) * t], 1), .017 * (1 - .4 * t), [(150, 120, 98), (120, 92, 84), (164, 146, 118)][j], 8))
    if who.get('hook'):  # the short curved knife of a vinedresser
        t = np.linspace(0, 1, 12)
        parts.append(rod([right + [-.05, 0, .0], right + [.05, 0, .01]], .013, TIMBER))
        parts.append(rod(np.stack([right[0] + .05 + .12 * np.sin(t * 2.2), np.full(12, right[1]), right[2] + .01 + .07 * (1 - np.cos(t * 2.2)) ], 1), .009 * (1 - .75 * t), IRON, 6))
    return parts


C.A.build = build
face, WOMAN, MAN = N.face, N.WOMAN, N.MAN
MADDER, INDIGO, CREAM, UNDYED, BROWN, OCHRE, SMOKE = (150, 56, 44), (58, 76, 112), (222, 210, 182), (178, 158, 126), (104, 78, 58), (188, 138, 68), (112, 104, 98)
READ = dict(arms={'L': ((.03, .06, -.27), (.27, .07, 1.14)), 'R': ((.03, -.06, -.27), (.29, -.05, 1.20))}, palm={'L': (0, .2, 1), 'R': (0, 1, .4)}, grip={'L': .25, 'R': .75})
KUSH = {'caucasian': .24, 'african': .74, 'asian': .02}
PEOPLE = {
    'writer': dict(MAN, age=.44, build=(-.2, .1), skin=N.middle('male'), tall=1.66, long=1.12, wide=.39, tunic=CREAM, tstripe=('town', INDIGO, MADDER), trim=INDIGO, belt=(INDIGO, CREAM), sheet=True, seed=81, beard=.65, band=CREAM, nod=.30, **READ,
        face=face(nose__hump_incr=.4, head__oval=.5, cheek__volume_decr=.3)),
    'lady': dict(WOMAN, age=.32, build=(.0, .1), skin=N.middle('female'), tall=1.58, long=1.22, wide=.39, tunic=(126, 48, 50), tstripe=('town', CREAM, INDIGO), trim=CREAM, belt=(CREAM, INDIGO), arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.1, .8, .6)}, grip={'L': .3, 'R': .2}, amulet=True, seed=83, turn=.05, band=CREAM, comb=dict(wave=.05), knot=.95,
        face=face(cheek__bones_incr=.3, nose__hump_incr=.3, head__oval=.4)),
    'steward': dict(MAN, age=.58, build=(.05, .5), skin=N.middle('male'), tall=1.65, long=1.16, wide=.40, tunic=INDIGO, tstripe=('town', CREAM, OCHRE), trim=CREAM, belt=(OCHRE, CREAM), arms=A.HOLD, palm=A.CUP, carry='jar', seed=85, beard=.8, hair=(96, 88, 80), band=CREAM, nod=.08,
        face=face(nose__hump_incr=.6, cheek__volume_incr=.4, head__round=.3)),
    'watchman': dict(MAN, bare=.70, age=.16, build=(.4, -.3), skin=N.young('male'), tall=1.72, long=.86, tunic=UNDYED, tstripe=BROWN, trim=MADDER, belt=(BROWN, MADDER), arms={'L': A.DOWN['L'], 'R': ((.02, -.13, -.05), (.17, -.085, 1.60))}, palm={'L': (1, 0, .1), 'R': (0, .3, -1)}, grip={'L': .35, 'R': .05}, step=.10, seed=87, beard=.35, band=MADDER,
        face=face(head__oval=.4, cheek__bones_incr=.4)),
    'kushite': dict(MAN, age=.40, build=(.3, .0), kin=KUSH, skin=A.SKIN.format('young', 'african', 'male') if hasattr(A, 'SKIN') else N.SKIN.format('young', 'african', 'male'), tall=1.77, long=1.18, wide=.40, tunic=(228, 220, 200), tstripe=('town', MADDER, OCHRE), trim=MADDER, belt=(MADDER, OCHRE), arms=A.HOLD, palm=A.INWARD, grip={'L': .85, 'R': .9}, coil=True, seed=89, beard=.15, locks=dict(long=.014, curl=.9, trim=.014, nape=-.05), hair=(26, 21, 19), turn=.06, nod=.06,
        face=face(head__oval=.4, cheek__bones_incr=.3)),
    'vinedresser': dict(MAN, bare=.74, age=.66, build=(.1, -.35), skin=N.middle('male'), tall=1.62, long=.80, tunic=SMOKE, trim=BROWN, belt=(BROWN, UNDYED), arms={'L': A.DOWN['L'], 'R': ((.03, -.10, -.25), (.30, -.13, 1.02))}, palm={'L': (1, 0, .1), 'R': (0, 1, 0)}, grip={'L': .35, 'R': .92}, hook=True, nod=.20, seed=91, beard=.9, hair=(120, 112, 104), step=.06,
        face=face(cheek__volume_decr=.7, nose__hump_incr=.5, head__age_incr=.4)),
    'boy': dict(MAN, bare=.48, age=.0, build=(-.35, -.45), skin=N.young('male'), tall=1.22, long=.62, wide=.31, tunic=UNDYED, tstripe=BROWN, trim=BROWN, belt=(BROWN, UNDYED), arms=A.HOLD, palm=A.CUP, grip={'L': .3, 'R': .3}, seed=93, nod=.08, turn=-.10,
        face=face(head__round=.5, eyes__scale_incr=.4)),
    'widow': dict(WOMAN, age=.72, build=(-.2, -.1), skin=N.old('female'), tall=1.52, dress='skirt', kneel=True, cloth=(74, 66, 66), stripe=SMOKE, trim=SMOKE, under=True, long=.55, tunic=SMOKE, tstripe=BROWN, arms=A.HOLD, palm=A.INWARD, grip={'L': .30, 'R': .30}, hair=(134, 128, 122), band=(92, 84, 82), seed=95, nod=.26, knot=.95,
        face=face(cheek__volume_decr=.6, nose__hump_incr=.3)),
}
A.PEOPLE = P0.PEOPLE = N.PEOPLE = C.PEOPLE = PEOPLE
pose, head_of = A.pose, A.head_of
P0.build, P0.pose = build, pose

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
