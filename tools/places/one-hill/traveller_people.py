"""People in 1047 CE: a man who measures, a doctor, a visitor to the sick, a mason, a woman who cleans glass, a student, a girl, an old pilgrim. Uses the processor only.

    python3.13 tools/places/one-hill/traveller_people.py [name ... | pack]      # writes crew-traveller.glb, -colour.webp, -form.webp

They are fetched only near their stops (`crews` in place.json).
What is known. Nasir Khusraw writes of doctors with fixed wages, of people from many cities who stayed in the mosque, and of someone who wipes the glass of the pictures every day. Wide robes and turbans are known from pictures of these years.
What is ours. Every face, body, pose and colour. None of them is Nasir himself, and no holy person is shown.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location('ashes_people', os.path.join(HERE, 'ashes_people.py'))
S = importlib.util.module_from_spec(s)
sys.modules['ashes_people'] = S
s.loader.exec_module(S)
H, B, C, N, A, P0 = S.H, S.B, S.C, S.N, S.A, S.P0
P0.STEM, P0.SHARP = 'crew-traveller', (82, 72)
P0.WORK = A.WORK = os.environ.get('TRAVELLER_WORK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-traveller')
os.makedirs(P0.WORK, exist_ok=True)
face, WOMAN, MAN = H.face, H.WOMAN, H.MAN
MADDER, INDIGO, CREAM, UNDYED, BROWN, OCHRE, SMOKE, LINEN = H.MADDER, H.INDIGO, H.CREAM, H.UNDYED, H.BROWN, H.OCHRE, H.SMOKE, H.LINEN
SHORT = dict(MAN, bare=.60, long=.88, trim=UNDYED, belt=(BROWN, BROWN))
LONG = dict(MAN, bare=.42, long=1.18)
WHITE, PURPLE = (232, 226, 210), (92, 44, 70)
CAMEL, BLACK = (156, 122, 84), (52, 44, 42)
ROSE, SAFFRON, SEA, OLIVE = (164, 84, 84), (206, 156, 62), (62, 108, 116), (112, 116, 76)
PEOPLE = {
    'measurer': dict(LONG, age=.44, build=(-.05, -.1), skin=N.middle('male'), tall=1.72, long=1.20, tunic=(168, 146, 110), tstripe=(70, 96, 120), trim=(70, 96, 120), belt=(UNDYED, BROWN), seed=701, beard=.7, hair=(38, 30, 26), nod=.16, arms=A.HOLD, palm=A.INWARD, grip={'L': .6, 'R': .6}, wrap=((212, 204, 186), .28, True), wtrim=(70, 96, 120), face=face(head__oval=.5, nose__hump_incr=.15)),
    'doctor': dict(LONG, age=.58, build=(.1, .1), skin=N.middle('male'), tall=1.71, long=1.26, tunic=(74, 98, 92), tstripe=(214, 190, 128), trim=(214, 190, 128), belt=(CREAM, BROWN), seed=703, beard=.85, hair=(132, 124, 116), nod=.14, arms=A.TALK, palm={'L': (0, -1, 0), 'R': (.1, .6, .8)}, grip={'L': .3, 'R': .3}, wrap=(WHITE, .32, True), wtrim=(74, 98, 92), face=face(head__oval=.4)),
    'sister': dict(WOMAN, age=.34, build=(.0, .0), skin=N.young('female'), tall=1.61, long=1.28, wide=.40, tunic=(150, 92, 74), tstripe=(226, 206, 168), trim=(226, 206, 168), belt=(OCHRE, BROWN), seed=705, band=CREAM, comb=dict(wave=.07), hair=(44, 32, 28), nod=.20, arms=A.HOLD, palm=A.INWARD, grip={'L': .4, 'R': .4}, wrap=((96, 112, 132), .28, True), wtrim=(214, 190, 128), face=face(head__oval=.5)),
    'mason': dict(SHORT, age=.40, build=(.5, .15), skin=N.middle('male'), tall=1.75, tunic=(186, 170, 142), trim=(132, 66, 52), seed=707, beard=.5, hair=(50, 38, 32), nod=.08, arms=A.TALK, palm={'L': (0, -1, 0), 'R': (.1, .6, .8)}, grip={'L': .4, 'R': .6}, face=face(head__square=.4)),
    'glasscleaner': dict(WOMAN, age=.52, build=(.1, .1), skin=N.middle('female'), tall=1.58, long=1.24, wide=.40, tunic=(88, 84, 110), tstripe=(214, 206, 190), trim=(214, 206, 190), belt=(UNDYED, BROWN), seed=709, band=WHITE, comb=dict(wave=.07), hair=(96, 84, 76), nod=-.06, arms=A.TALK, palm={'L': (0, -1, 0), 'R': (.1, .6, .8)}, grip={'L': .3, 'R': .3}, wrap=((226, 220, 206), .28, True), wtrim=(88, 84, 110), face=face(head__round=.3)),
    'student': dict(LONG, age=.20, build=(-.15, -.15), skin=N.young('male'), tall=1.73, long=1.18, tunic=(204, 190, 160), tstripe=(120, 58, 52), trim=(120, 58, 52), belt=(MADDER, BROWN), seed=711, beard=.3, hair=(28, 24, 22), nod=.18, arms=A.HOLD, palm=A.INWARD, grip={'L': .3, 'R': .3}, wrap=((118, 134, 120), .28, True), wtrim=(206, 156, 62), face=face(head__oval=.5)),
    'girl': dict(WOMAN, age=.02, build=(-.2, -.1), skin=N.young('female'), tall=1.14, long=.92, wide=.30, tunic=(196, 128, 66), tstripe=(236, 220, 184), trim=(92, 60, 84), belt=(MADDER, BROWN), seed=713, band=CREAM, comb=dict(wave=.06), hair=(46, 32, 26), nod=-.14, arms=A.DOWN, face=face(head__round=.5, eyes__scale_incr=.3)),
    'pilgrim': dict(LONG, age=.80, build=(-.2, -.1), skin=N.old('male'), tall=1.64, tunic=(122, 104, 86), trim=(200, 184, 150), belt=(UNDYED, BROWN), seed=715, beard=1.0, hair=(206, 202, 196), nod=.10, arms=A.HOLD, palm=A.INWARD, grip={'L': .4, 'R': .5}, wrap=((196, 182, 156), .32, True), wtrim=(92, 76, 64), face=face(head__oval=.4, nose__hump_incr=.25)),
}
A.PEOPLE = P0.PEOPLE = N.PEOPLE = C.PEOPLE = B.PEOPLE = H.PEOPLE = S.PEOPLE = PEOPLE

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
