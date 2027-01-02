"""People of October 1187: a man who washes the floors, a woodcarver, a cook, a brother of the hospital, a mother, a child, an old man, a neighbour who looks after the church. Uses the processor only.

    python3.13 tools/places/one-hill/ransom_people.py [name ... | pack]      # writes crew-ransom.glb, -colour.webp, -form.webp

They are fetched only near their stops (`crews` in place.json).
What is known. The writers of 1187 name washers with rose water, carvers of a great pulpit, families who paid and families who could not, old people who were let go, and local Christians who stayed.
What is ours. Every face, body, pose and colour. Saladin, Balian and the patriarch are not shown, and no holy person is.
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
P0.STEM, P0.SHARP = 'crew-ransom', (82, 72)
P0.WORK = A.WORK = os.environ.get('RANSOM_WORK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-ransom')
os.makedirs(P0.WORK, exist_ok=True)
face, WOMAN, MAN = H.face, H.WOMAN, H.MAN
MADDER, INDIGO, CREAM, UNDYED, BROWN, OCHRE, SMOKE, LINEN = H.MADDER, H.INDIGO, H.CREAM, H.UNDYED, H.BROWN, H.OCHRE, H.SMOKE, H.LINEN
SHORT = dict(MAN, bare=.60, long=.88, trim=UNDYED, belt=(BROWN, BROWN))
LONG = dict(MAN, bare=.42, long=1.18)
WHITE, PURPLE = (232, 226, 210), (92, 44, 70)
CAMEL, BLACK = (156, 122, 84), (52, 44, 42)
ROSE, SAFFRON, SEA, OLIVE = (164, 84, 84), (206, 156, 62), (62, 108, 116), (112, 116, 76)
PEOPLE = {
    'washer': dict(SHORT, age=.30, build=(.2, -.05), skin=N.middle('male'), tall=1.73, long=.96, tunic=(196, 186, 160), tstripe=(70, 96, 120), trim=(70, 96, 120), seed=801, beard=.6, hair=(34, 28, 24), nod=.18, arms=A.HOLD, palm=A.INWARD, grip={'L': .6, 'R': .6}, face=face(head__oval=.4, nose__hump_incr=.1)),
    'carver': dict(LONG, age=.62, build=(-.05, .0), skin=N.old('male'), tall=1.68, long=1.10, tunic=(128, 92, 62), tstripe=(214, 190, 128), trim=(214, 190, 128), belt=(CREAM, BROWN), seed=803, beard=.8, hair=(150, 142, 132), nod=.14, arms=A.TALK, palm={'L': (0, -1, 0), 'R': (.1, .6, .8)}, grip={'L': .4, 'R': .5}, wrap=((206, 198, 176), .26, True), wtrim=(132, 66, 52), face=face(head__oval=.4)),
    'cook': dict(WOMAN, age=.44, build=(.3, .25), skin=N.middle('female'), tall=1.60, long=1.22, wide=.42, tunic=(168, 88, 62), tstripe=(236, 220, 184), trim=(236, 220, 184), belt=(UNDYED, BROWN), seed=805, band=WHITE, comb=dict(wave=.06), hair=(70, 48, 36), nod=.06, arms=A.TALK, palm={'L': (0, -1, 0), 'R': (.1, .6, .8)}, grip={'L': .5, 'R': .3}, wrap=((224, 216, 196), .26, True), wtrim=(168, 88, 62), face=face(head__round=.5)),
    'brother': dict(LONG, age=.50, build=(.0, .05), skin=N.middle('male'), tall=1.76, long=1.28, tunic=(50, 46, 46), trim=(62, 58, 56), belt=(BROWN, BROWN), seed=807, beard=.7, hair=(122, 92, 64), nod=.16, arms=A.HOLD, palm=A.INWARD, grip={'L': .4, 'R': .4}, wrap=((44, 42, 44), .30, True), wtrim=(70, 66, 64), face=face(head__oval=.5)),
    'mother': dict(WOMAN, age=.30, build=(-.05, .0), skin=N.young('female'), tall=1.62, long=1.28, wide=.40, tunic=(84, 104, 128), tstripe=(206, 190, 156), trim=(206, 190, 156), belt=(OCHRE, BROWN), seed=809, band=CREAM, comb=dict(wave=.07), hair=(104, 74, 48), nod=.16, arms=A.HOLD, palm=A.INWARD, grip={'L': .5, 'R': .5}, wrap=((140, 112, 92), .30, True), wtrim=(206, 190, 156), face=face(head__oval=.5)),
    'child': dict(WOMAN, age=.03, build=(-.2, -.1), skin=N.young('female'), tall=1.10, long=.90, wide=.30, tunic=(172, 148, 96), tstripe=(112, 58, 52), trim=(112, 58, 52), belt=(MADDER, BROWN), seed=811, band=CREAM, comb=dict(wave=.06), hair=(128, 96, 62), nod=-.14, arms=A.DOWN, face=face(head__round=.5, eyes__scale_incr=.3)),
    'oldman': dict(LONG, age=.84, build=(-.25, -.1), skin=N.old('male'), tall=1.63, tunic=(136, 124, 104), trim=(110, 84, 62), belt=(UNDYED, BROWN), seed=813, beard=1.0, hair=(214, 210, 204), nod=.16, arms=A.HOLD, palm=A.INWARD, grip={'L': .5, 'R': .5}, wrap=((118, 98, 78), .32, True), wtrim=(200, 184, 150), face=face(head__oval=.4, nose__hump_incr=.2)),
    'keeper': dict(LONG, age=.56, build=(.15, .15), skin=N.middle('male'), tall=1.70, long=1.24, tunic=(86, 92, 74), tstripe=(206, 156, 62), trim=(206, 156, 62), belt=(MADDER, BROWN), seed=815, beard=.9, hair=(92, 82, 74), nod=.06, arms=A.HOLD, palm=A.INWARD, grip={'L': .5, 'R': .5}, wrap=((188, 172, 142), .30, True), wtrim=(86, 92, 74), face=face(head__square=.3)),
}
A.PEOPLE = P0.PEOPLE = N.PEOPLE = C.PEOPLE = B.PEOPLE = H.PEOPLE = S.PEOPLE = PEOPLE

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
