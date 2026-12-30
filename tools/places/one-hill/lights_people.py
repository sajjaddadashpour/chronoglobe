"""People of December 164 BCE: a girl with a lamp, a tired fighter, an old priest, a woman at the gate, a soldier of the garrison, a man of the city who holds
with the king, two old men in a yard. Uses the processor only.

    python3.13 tools/places/one-hill/lights_people.py [name ... | pack]      # writes crew-lights.glb, -colour.webp, -form.webp

They are fetched only near their stops (`crews` in place.json).
What is known. Lamps of this time are small, of clay, with a long spout. Soldiers of the Greek kings wore a short belted tunic; their spears had iron points.
Priests wore plain linen and a wound cap (Exodus 28). What is ours. Every face, body, pose and colour. Nobody here is a portrait. Judas, called the Maccabee,
is not shown.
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
P0.STEM = 'crew-lights'
P0.WORK = A.WORK = os.environ.get('LIGHTS_WORK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-lights')
os.makedirs(P0.WORK, exist_ok=True)
face, WOMAN, MAN = B.face, B.WOMAN, B.MAN
MADDER, INDIGO, CREAM, UNDYED, BROWN, OCHRE, SMOKE, LINEN = B.MADDER, B.INDIGO, B.CREAM, B.UNDYED, B.BROWN, B.OCHRE, B.SMOKE, (238, 234, 222)
OLIVE, RUST = (106, 104, 70), (152, 92, 58)
base_build = C.A.build


def build(name, who):
    parts = base_build(name, who)
    hands = next(p for p in parts if p['name'] == 'hands')['v']
    left, right = hands[hands[:, 1] > 0].mean(0), hands[hands[:, 1] < 0].mean(0)
    if who.get('lamp'):  # a small lamp of clay with a long spout, on both hands, and its flame
        c, k = (left + right) / 2 + [.045, 0, .045], 16
        body = [[c[0], c[1], c[2] + z] for z in (-.020, -.016, 0, .012, .016, .0165)]
        parts.append(C.rod([np.array(p) + [1e-6 * i, 0, 0] for i, p in enumerate(body)], np.array([.022, .034, .042, .034, .016, .001]), (178, 104, 66), k))
        parts.append(C.rod([c + [.030, 0, .002], c + [.060, 0, .006], c + [.082, 0, .010]], np.array([.018, .013, .012]), (170, 98, 62), 10))
        parts.append(C.rod([c + [.076, 0, .012], c + [.077, 0, .024], c + [.077, 0, .040], c + [.078, 0, .058]], np.array([.004, .0085, .0060, .0005]), (255, 226, 150), 8))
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
    'lampgirl': dict(WOMAN, age=.03, build=(-.3, -.35), skin=N.young('female'), tall=1.34, long=.98, wide=.33, tunic=CREAM, tstripe=('town', MADDER, OCHRE), trim=MADDER, belt=(MADDER, CREAM), arms=A.HOLD, palm=A.CUP, grip={'L': .3, 'R': .3}, lamp=True, seed=301, nod=.10, band=MADDER, knot=.95, comb=dict(wave=.07),
        face=face(head__round=.4, eyes__scale_incr=.3)),
    'slinger': dict(MAN, bare=.62, age=.32, build=(.35, -.25), skin=N.middle('male'), tall=1.69, long=.86, tunic=(122, 100, 76), tstripe=BROWN, trim=BROWN, belt=(BROWN, UNDYED), seed=303, beard=.8, nod=.16, **GRIP, pole=(1.62, .0135, True),
        face=face(cheek__volume_decr=.7, cheek__bones_incr=.3, nose__hump_incr=.3)),
    'oldpriest': dict(MAN, age=.78, build=(-.15, .05), skin=N.old('male'), tall=1.63, long=1.22, wide=.41, tunic=LINEN, trim=LINEN, belt=(INDIGO, MADDER), arms=A.HOLD, palm=A.INWARD, grip={'L': .3, 'R': .3}, seed=305, beard=1.0, hair=(196, 192, 184), band=LINEN, nod=.20,
        face=face(nose__hump_incr=.35, head__oval=.4, head__age_incr=.5)),
    'gatewoman': dict(WOMAN, age=.44, build=(.0, .15), skin=N.middle('female'), tall=1.57, long=1.20, wide=.40, tunic=INDIGO, tstripe=('town', CREAM, MADDER), trim=CREAM, belt=(CREAM, INDIGO), arms=A.HOLD, palm=A.INWARD, grip={'L': .35, 'R': .35}, seed=307, band=CREAM, knot=.95, comb=dict(wave=.05), hair=(58, 46, 40), nod=.12,
        face=face(cheek__bones_incr=.3, head__oval=.3)),
    'soldier': dict(MAN, bare=.60, age=.22, build=(.45, -.2), skin=N.young('male'), tall=1.73, long=.88, tunic=(158, 70, 54), trim=CREAM, belt=(BROWN, OCHRE), seed=309, beard=.25, hair=(112, 82, 54), nod=.02, **GRIP, pole=(2.15, .0145, True),
        face=face(head__oval=.3, nose__hump_decr=.2)),
    'cityman': dict(MAN, age=.48, build=(.0, .35), skin=N.middle('male'), tall=1.66, long=1.16, wide=.40, tunic=CREAM, tstripe=('town', INDIGO, OCHRE), trim=INDIGO, belt=(INDIGO, OCHRE), arms=A.HOLD, palm=A.INWARD, grip={'L': .35, 'R': .35}, seed=311, beard=.45, hair=(74, 64, 58), nod=.14, turn=.08,
        face=face(cheek__volume_incr=.3, head__round=.3)),
    'ancient': dict(MAN, age=.88, build=(-.2, -.1), skin=N.old('male'), tall=1.60, long=1.14, wide=.40, tunic=UNDYED, tstripe=('town', BROWN, CREAM), trim=BROWN, belt=(BROWN, UNDYED), seed=313, beard=1.0, hair=(208, 204, 196), band=OCHRE, nod=.10, **GRIP, pole=(1.24, .0135, False),
        face=face(head__age_incr=.6, nose__hump_incr=.4, cheek__volume_decr=.4)),
    'ancient2': dict(MAN, age=.80, build=(-.1, .4), skin=N.old('male'), tall=1.62, long=1.14, wide=.41, tunic=OLIVE, tstripe=('town', CREAM, BROWN), trim=CREAM, belt=(CREAM, OLIVE), arms=A.TALK, palm={'L': (0, -1, 0), 'R': (.1, .3, 1)}, grip={'L': .35, 'R': .15}, seed=315, beard=.9, hair=(178, 172, 164), band=UNDYED, nod=.06,
        face=face(head__age_incr=.4, cheek__volume_incr=.4, head__round=.3)),
}
A.PEOPLE = P0.PEOPLE = N.PEOPLE = C.PEOPLE = B.PEOPLE = PEOPLE

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
