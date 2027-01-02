"""People of the hill as the book of Kings tells it, about 950 BCE: men of the levy and a stonecutter, a family at the feast, a worker in brass, a priest,
a stranger from a far country. Uses the processor only.

    python3.13 tools/places/one-hill/temple_people.py [name ... | pack]      # writes crew-temple.glb, -colour.webp, -form.webp

They are fetched only near the building yard, the gate and the house (`crews` in place.json).
What is known. Striped and tasselled wool, red and blue, from the copper mines at Timna (about 1000 BCE); men of Israel and Phoenicia in long fringed coats on
Assyrian stones of the ninth century BCE. The book gives the priests white linen (Exodus 28). What is ours. Every face, body, pose and colour. Nobody here is a
portrait. King Solomon is not shown, here or anywhere in this place.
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
P0.STEM = 'crew-temple'
P0.WORK = A.WORK = os.environ.get('TEMPLE_WORK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-temple')
P0.LOW.update(top=4400, hair=2900)  # eight figures must stay under 1.8 MB on phones
os.makedirs(P0.WORK, exist_ok=True)
court_build = C.build
TIMBER, IRON, LINEN = (124, 90, 58), (96, 92, 88), (236, 232, 220)


def build(name, who):
    parts = court_build(name, who)
    hands = next(p for p in parts if p['name'] == 'hands')['v']
    left, right = hands[hands[:, 1] > 0].mean(0), hands[hands[:, 1] < 0].mean(0)
    if who.get('hew'):  # a wooden mallet in the right hand, a bronze chisel in the left
        parts.append(rod([right + [-.10, 0, -.02], right, right + [.15, .02, .04]], .013, TIMBER))
        parts.append(rod([right + [.15, .02, -.05], right + [.15, .02, .13]], .042, TIMBER, 12))
        parts.append(rod([left + [-.02, 0, .10], left, left + [.05, -.02, -.13]], [.011, .010, .005], (150, 104, 56), 8))
    if who.get('rag'):  # a cloth for polishing
        parts.append(A.turned([(.055, -.02), (.070, .0), (.050, .025), (.001, .030)], right + [.03, 0, 0], (190, 176, 150)))
    return parts


C.A.build = build
face, WOMAN, MAN = N.face, N.WOMAN, N.MAN
MADDER, INDIGO, CREAM, UNDYED, BROWN, OCHRE = (150, 56, 44), (58, 76, 112), (222, 210, 182), (178, 158, 126), (104, 78, 58), (188, 138, 68)
STAFF = dict(arms={'L': A.DOWN['L'], 'R': ((.04, -.12, -.26), (.26, -.20, 1.04))}, palm={'L': (1, 0, .1), 'R': (0, 1, 0)}, grip={'L': .35, 'R': .92})
PEOPLE = {
    'hewer': dict(MAN, bare=.74, age=.42, build=(.55, -.2), skin=N.middle('male'), tall=1.64, long=.80, tunic=UNDYED, trim=BROWN, belt=(BROWN, UNDYED), arms={'L': ((.05, .06, -.25), (.38, .10, 1.10)), 'R': ((.03, -.10, -.22), (.30, -.14, 1.26))}, palm={'L': (0, -1, 0), 'R': (0, 1, 0)}, grip={'L': .9, 'R': .92}, hew=True, step=.12, nod=.30, seed=61, beard=.6, band=MADDER,
        face=face(nose__hump_incr=.6, head__rectangular=.4)),
    'labourer': dict(MAN, bare=.74, age=.52, build=(-.25, -.35), skin=N.middle('male'), tall=1.63, long=.76, tunic=UNDYED, trim=UNDYED, belt=(BROWN, BROWN), arms=A.HOLD, palm=A.CUP, grip={'L': .30, 'R': .30}, nod=.24, seed=63, beard=.8, hair=(92, 82, 74),
        face=face(cheek__volume_decr=.8, nose__hump_incr=.4, head__age_incr=.4)),
    'foreman': dict(MAN, age=.48, build=(.25, .3), skin=N.middle('male'), tall=1.69, long=1.10, wide=.40, tunic=INDIGO, tstripe=('town', CREAM, MADDER), trim=CREAM, belt=(CREAM, MADDER), staff=1.70, seed=65, beard=.9, band=CREAM, turn=-.08, **STAFF,
        face=face(nose__hump_incr=.7, head__square=.4, cheek__bones_incr=.3)),
    'mother': dict(WOMAN, age=.28, build=(.1, .1), skin=N.young('female'), tall=1.55, dress='skirt', kneel=True, cloth=INDIGO, stripe=CREAM, trim=CREAM, under=True, long=.55, tunic=CREAM, tstripe=('town', MADDER, INDIGO), arms=A.HOLD, palm=A.INWARD, grip={'L': .30, 'R': .30}, seed=67, nod=.16, comb=dict(wave=.05), knot=.95,
        face=face(cheek__bones_incr=.3, nose__hump_incr=.3)),
    'child': dict(WOMAN, age=.0, build=(-.3, -.3), skin=N.young('female'), tall=1.16, dress='skirt', kneel=True, cloth=OCHRE, stripe=CREAM, trim=CREAM, under=True, long=.50, tunic=CREAM, tstripe=MADDER, arms=A.HOLD, palm=A.INWARD, grip={'L': .30, 'R': .30}, seed=69, nod=.10, turn=.10, comb=dict(wave=.05),
        face=face(head__round=.5, eyes__scale_incr=.4)),
    'smith': dict(MAN, bare=.66, age=.36, build=(.5, .0), skin=N.middle('male'), tall=1.68, long=.92, tunic=MADDER, tstripe=BROWN, trim=BROWN, belt=(BROWN, OCHRE), arms={'L': A.DOWN['L'], 'R': ((.03, -.10, -.18), (.40, -.10, 1.32))}, palm={'L': (1, 0, .1), 'R': (1, 0, 0)}, grip={'L': .35, 'R': .35}, rag=True, step=.08, seed=71, beard=.7, band=OCHRE,
        face=face(nose__hump_incr=.5, head__oval=.3)),
    'priest': dict(MAN, age=.62, build=(-.1, .1), skin=N.middle('male'), tall=1.66, long=1.28, wide=.40, tunic=LINEN, trim=LINEN, belt=(INDIGO, MADDER), arms=A.HOLD, palm=A.INWARD, grip={'L': .30, 'R': .30}, hair=(126, 118, 110), seed=73, beard=1.0, band=LINEN, nod=.12,
        face=face(nose__hump_incr=.5, head__oval=.4, cheek__volume_decr=.3)),
    'stranger': dict(MAN, age=.34, build=(.1, -.2), skin=N.young('male'), tall=1.74, long=1.16, wide=.39, tunic=OCHRE, tstripe=('town', INDIGO, CREAM), trim=INDIGO, belt=(INDIGO, CREAM), staff=1.75, seed=75, beard=.45, band=INDIGO, turn=.10, **STAFF,
        face=face(head__oval=.5, cheek__bones_incr=.5)),
}
A.PEOPLE = P0.PEOPLE = N.PEOPLE = C.PEOPLE = PEOPLE
pose, head_of = A.pose, A.head_of
P0.build, P0.pose = build, pose

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
