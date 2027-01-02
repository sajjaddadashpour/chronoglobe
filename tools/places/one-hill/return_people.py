"""People of the small town of 407 BCE: a man with a letter from Egypt, a priest, a woman and a child at the gate, a woman of the ruins, a father, his daughter,
a lender. Uses the processor only.

    python3.13 tools/places/one-hill/return_people.py [name ... | pack]      # writes crew-return.glb, -colour.webp, -form.webp

They are fetched only near their stops (`crews` in place.json).
What is known. Persian officers and their men wear long sleeves and trousers on the reliefs of Persepolis; how the people of Judah dressed in these years no
picture shows, so they keep the long tunic and the shawl of the age before. Priests wore plain linen and a wound cap (Exodus 28). What is ours. Every face, body,
pose and colour. Nobody here is a portrait. The high priest is not shown.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location('babylon_people', os.path.join(HERE, 'babylon_people.py'))
B = importlib.util.module_from_spec(s)
sys.modules['babylon_people'] = B
s.loader.exec_module(B)
C, N, A, P0 = B.C, B.N, B.A, B.P0
P0.STEM = 'crew-return'
P0.WORK = A.WORK = os.environ.get('RETURN_WORK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-return')
os.makedirs(P0.WORK, exist_ok=True)
face, WOMAN, MAN = B.face, B.WOMAN, B.MAN
MADDER, INDIGO, CREAM, UNDYED, BROWN, OCHRE, SMOKE, LINEN = B.MADDER, B.INDIGO, B.CREAM, B.UNDYED, B.BROWN, B.OCHRE, B.SMOKE, (238, 234, 222)
OLIVE, RUST = (106, 104, 70), (152, 92, 58)
PEOPLE = {
    'envoy': dict(MAN, age=.46, build=(.1, -.05), skin=N.middle('male'), tall=1.68, long=1.14, wide=.39, tunic=SMOKE, tstripe=('town', BROWN, UNDYED), trim=BROWN, belt=(BROWN, UNDYED), sheet=True, seed=201, beard=.85, band=UNDYED, nod=.24, **B.READ,
        face=face(nose__hump_incr=.45, cheek__volume_decr=.5, head__oval=.4)),
    'priest': dict(MAN, age=.62, build=(-.05, .25), skin=N.old('male'), tall=1.66, long=1.24, wide=.41, tunic=LINEN, trim=LINEN, belt=(MADDER, INDIGO), arms=A.HOLD, palm=A.INWARD, grip={'L': .3, 'R': .3}, seed=203, beard=.95, hair=(168, 162, 154), band=LINEN, nod=.16, turn=.05,
        face=face(nose__hump_incr=.3, head__oval=.3, head__age_incr=.3)),
    'stranger': dict(WOMAN, age=.30, build=(.0, -.05), skin=N.middle('female'), tall=1.57, long=1.20, wide=.39, tunic=RUST, tstripe=('town', INDIGO, CREAM), trim=INDIGO, belt=(INDIGO, CREAM), arms=A.HOLD, palm=A.INWARD, grip={'L': .3, 'R': .3}, seed=205, turn=-.05, nod=.05, band=INDIGO, comb=dict(wave=.06), knot=.95,
        face=face(cheek__bones_incr=.4, head__oval=.3)),
    'child': dict(MAN, bare=.48, age=.0, build=(-.35, -.45), skin=N.young('male'), tall=1.18, long=.62, wide=.30, tunic=UNDYED, tstripe=INDIGO, trim=INDIGO, belt=(INDIGO, UNDYED), arms=A.HOLD, palm=A.CUP, grip={'L': .3, 'R': .3}, seed=207, nod=.08, turn=-.10,
        face=face(head__round=.5, eyes__scale_incr=.4)),
    'fishwife': dict(WOMAN, age=.50, build=(.1, .35), skin=N.middle('female'), tall=1.56, long=1.18, wide=.40, tunic=OLIVE, tstripe=('town', CREAM, BROWN), trim=CREAM, belt=(BROWN, CREAM), arms=A.HOLD, palm=A.CUP, carry='jar', seed=209, band=OCHRE, knot=.95, comb=dict(wave=.05), hair=(66, 54, 46),
        face=face(cheek__volume_incr=.4, nose__hump_incr=.25)),
    'debtor': dict(MAN, bare=.72, age=.40, build=(.2, -.4), skin=N.middle('male'), tall=1.67, long=.84, tunic=UNDYED, tstripe=BROWN, trim=BROWN, belt=(BROWN, UNDYED), arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.1, .3, 1)}, grip={'L': .35, 'R': .15}, step=.08, seed=211, beard=.6, nod=.10,
        face=face(cheek__volume_decr=.7, cheek__bones_incr=.3)),
    'daughter': dict(WOMAN, age=.08, build=(-.3, -.4), skin=N.young('female'), tall=1.38, long=1.02, wide=.33, tunic=(142, 124, 100), tstripe=BROWN, trim=MADDER, belt=(MADDER, UNDYED), arms=A.HOLD, palm=A.INWARD, grip={'L': .35, 'R': .35}, seed=213, nod=.14, band=MADDER, knot=.95,
        face=face(head__round=.3, eyes__scale_incr=.3)),
    'lender': dict(MAN, age=.54, build=(.0, .55), skin=N.middle('male'), tall=1.68, long=1.18, wide=.41, tunic=INDIGO, tstripe=('town', OCHRE, CREAM), trim=OCHRE, belt=(OCHRE, CREAM), sheet=True, seed=215, beard=.85, hair=(84, 76, 70), band=CREAM, nod=.12, **B.READ,
        face=face(cheek__volume_incr=.5, head__round=.3, nose__hump_incr=.3)),
}
A.PEOPLE = P0.PEOPLE = N.PEOPLE = C.PEOPLE = B.PEOPLE = PEOPLE

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
