"""People of the days before Passover, about 30 CE: a widow, a teacher, pilgrims from the east, from Egypt and from Galilee, a boy, a man who changes money,
a priest, a soldier of Rome. Uses the processor only.

    python3.13 tools/places/one-hill/herod_people.py [name ... | pack]      # writes crew-herod.glb, -colour.webp, -form.webp

They are fetched only near their stops (`crews` in place.json), and some of them stand in more than one place.
What is known. Tunics of this time were sewn from two pieces with a stripe over each shoulder, and mantles were worn over them. Priests wore linen, a sash and a
wound cap. Soldiers stood in the halls at the feasts (Josephus). What is ours. Every face, body, pose and colour. Nobody here is a portrait. Jesus, Pilate and
Hillel are not shown.
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location('babylon_people', os.path.join(HERE, 'babylon_people.py'))
B = importlib.util.module_from_spec(s)
sys.modules['babylon_people'] = B
s.loader.exec_module(B)
C, N, A, P0 = B.C, B.N, B.A, B.P0
P0.STEM = 'crew-herod'
P0.WORK = A.WORK = os.environ.get('HEROD_WORK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-herod')
os.makedirs(P0.WORK, exist_ok=True)
face, WOMAN, MAN = B.face, B.WOMAN, B.MAN
MADDER, INDIGO, CREAM, UNDYED, BROWN, OCHRE, SMOKE, LINEN = B.MADDER, B.INDIGO, B.CREAM, B.UNDYED, B.BROWN, B.OCHRE, B.SMOKE, (238, 234, 222)
OLIVE, RUST = (106, 104, 70), (152, 92, 58)
base_build = C.A.build


def build(name, who):
    parts = base_build(name, who)
    hands = next(p for p in parts if p['name'] == 'hands')['v']
    right = hands[hands[:, 1] < 0].mean(0)
    if who.get('pole'):  # a stick or a spear, upright in the right hand
        top, r, point = who['pole']
        x, y, _ = right
        z = np.linspace(.005, top, 9)
        wob = .006 * np.sin(z * 4.1) * (0 if point else 1)
        parts.append(C.rod(np.stack([x + wob, np.full(9, y - .004), z], 1), r, (126, 92, 60), 10))
        if point:
            parts.append(C.rod([[x, y - .004, top - .05], [x, y - .004, top + .04], [x, y - .004, top + .10], [x, y - .004, top + .24]], np.array([.014, .011, .021, .001]), (120, 116, 112), 8))
    return parts


C.A.build = P0.build = build
GRIP = dict(arms={'L': A.DOWN['L'], 'R': ((.05, -.10, -.25), (.24, -.24, 1.10))}, palm={'L': (0, -1, 0), 'R': (0, 1, .1)}, grip={'L': .3, 'R': .95})
PEOPLE = {
    'widow': dict(WOMAN, age=.80, build=(-.3, -.25), skin=N.old('female'), tall=1.50, long=1.16, wide=.41, tunic=(92, 84, 76), trim=(92, 84, 76), belt=(BROWN, SMOKE), arms=A.HOLD, palm=A.CUP, grip={'L': .5, 'R': .5}, seed=401, band=SMOKE, knot=.95, hair=(176, 170, 162), nod=.26,
        face=face(head__age_incr=.6, cheek__volume_decr=.5)),
    'teacher': dict(MAN, age=.70, build=(-.1, .1), skin=N.old('male'), tall=1.66, long=1.22, wide=.42, tunic=CREAM, tstripe=('town', INDIGO, INDIGO), trim=CREAM, belt=(CREAM, INDIGO), arms=A.TALK, palm={'L': (0, -1, 0), 'R': (.1, .3, 1)}, grip={'L': .35, 'R': .15}, seed=403, beard=1.0, hair=(184, 180, 172), band=UNDYED, nod=.08,
        face=face(head__oval=.4, nose__hump_incr=.3, head__age_incr=.4)),
    'easterner': dict(MAN, age=.40, build=(.15, .1), skin=N.middle('male'), tall=1.74, long=1.02, wide=.40, tunic=MADDER, tstripe=('town', OCHRE, INDIGO), trim=OCHRE, belt=(OCHRE, INDIGO), seed=405, beard=.9, hair=(46, 38, 34), band=OCHRE, nod=-.12, **GRIP, pole=(1.52, .0135, False),
        face=face(nose__hump_incr=.4, cheek__bones_incr=.3)),
    'egyptian': dict(WOMAN, age=.26, build=(.0, .05), skin=N.young('female'), tall=1.60, long=1.24, wide=.40, tunic=LINEN, tstripe=('town', MADDER, INDIGO), trim=INDIGO, belt=(INDIGO, OCHRE), arms=A.HOLD, palm=A.INWARD, grip={'L': .35, 'R': .35}, seed=407, band=INDIGO, knot=.95, comb=dict(wave=.09), hair=(34, 28, 26), nod=-.10,
        face=face(cheek__bones_incr=.3, head__oval=.3)),
    'galilean': dict(MAN, bare=.80, age=.30, build=(.45, -.1), skin=N.young('male'), tall=1.70, long=.98, wide=.40, tunic=(124, 104, 82), tstripe=('town', CREAM, BROWN), trim=BROWN, belt=(BROWN, UNDYED), arms=A.HOLD, palm=A.INWARD, grip={'L': .35, 'R': .35}, seed=409, beard=.7, hair=(66, 48, 38), nod=-.04,
        face=face(head__oval=.3)),
    'boy': dict(MAN, bare=.48, age=.0, build=(-.35, -.35), skin=N.young('male'), tall=1.36, long=.86, wide=.34, tunic=INDIGO, tstripe=('town', CREAM, OCHRE), trim=CREAM, belt=(CREAM, INDIGO), arms=A.HOLD, palm=A.INWARD, grip={'L': .35, 'R': .35}, seed=411, hair=(58, 42, 34), nod=-.16,
        face=face(head__round=.4, eyes__scale_incr=.3)),
    'changer': dict(MAN, age=.54, build=(.0, .55), skin=N.middle('male'), tall=1.67, long=1.18, wide=.42, tunic=OLIVE, tstripe=('town', CREAM, BROWN), trim=CREAM, belt=(CREAM, OLIVE), arms=A.HOLD, palm=A.CUP, grip={'L': .4, 'R': .4}, seed=413, beard=.75, hair=(92, 82, 74), band=UNDYED, nod=.24,
        face=face(cheek__volume_incr=.4, head__round=.3)),
    'priest': dict(MAN, age=.46, build=(.0, .1), skin=N.middle('male'), tall=1.69, long=1.26, wide=.42, tunic=LINEN, trim=LINEN, belt=(INDIGO, MADDER), arms=A.HOLD, palm=A.INWARD, grip={'L': .3, 'R': .3}, seed=415, beard=.9, hair=(60, 50, 44), band=LINEN, nod=.10,
        face=face(nose__hump_incr=.3, head__oval=.3)),
    'soldier': dict(MAN, bare=.62, age=.24, build=(.55, -.1), skin=N.young('male'), tall=1.71, long=.88, tunic=(150, 62, 48), trim=(150, 62, 48), belt=(BROWN, OCHRE), seed=417, beard=.05, hair=(88, 66, 48), nod=.0, **GRIP, pole=(2.10, .0145, True),
        face=face(head__oval=.3, nose__hump_decr=.2)),
}
A.PEOPLE = P0.PEOPLE = N.PEOPLE = C.PEOPLE = B.PEOPLE = PEOPLE

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
