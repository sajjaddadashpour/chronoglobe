"""People about 638 CE: a woman who keeps the lamps at the cave, a young carrier, a man of the desert, an old man, a mother and a girl from Tiberias, a clerk, a carpenter. Uses the processor only.

    python3.13 tools/places/one-hill/umar_people.py [name ... | pack]      # writes crew-umar.glb, -colour.webp, -form.webp

They are fetched only near their stops (`crews` in place.json).
What is known. Little: wool and linen tunics, mantles drawn over the head, sandals. Later books put worn camel hair on the caliph and his men; that is a story, and nobody here is he.
What is ours. Every face, body, pose and colour. Umar, Sophronius and Kaab are spoken of by the guide and never shown.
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
P0.STEM = 'crew-umar'
P0.WORK = A.WORK = os.environ.get('UMAR_WORK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-umar')
os.makedirs(P0.WORK, exist_ok=True)
face, WOMAN, MAN = H.face, H.WOMAN, H.MAN
MADDER, INDIGO, CREAM, UNDYED, BROWN, OCHRE, SMOKE, LINEN = H.MADDER, H.INDIGO, H.CREAM, H.UNDYED, H.BROWN, H.OCHRE, H.SMOKE, H.LINEN
SHORT = dict(MAN, bare=.60, long=.88, trim=UNDYED, belt=(BROWN, BROWN))
LONG = dict(MAN, bare=.42, long=1.18)
WHITE, PURPLE = (232, 226, 210), (92, 44, 70)
CAMEL, BLACK = (156, 122, 84), (52, 44, 42)
PEOPLE = {
    'keeper': dict(WOMAN, age=.58, build=(.05, .0), skin=N.middle('female'), tall=1.58, long=1.27, wide=.40, tunic=(112, 104, 96), trim=(86, 78, 72), belt=(BROWN, BROWN), seed=501, band=CREAM, comb=dict(wave=.06), hair=(90, 82, 78), nod=.24, arms=A.HOLD, palm=A.INWARD, grip={'L': .3, 'R': .35}, wrap=(BLACK, .28, True), wtrim=(74, 62, 58), face=face(head__oval=.4, head__age_incr=.3)),
    'carrier': dict(SHORT, age=.24, build=(.45, -.15), skin=N.middle('male'), tall=1.72, tunic=(168, 140, 100), trim=(140, 112, 78), seed=503, beard=.25, hair=(34, 27, 25), nod=.12, arms=A.HOLD, palm=A.INWARD, grip={'L': .55, 'R': .55}, face=face(head__oval=.4, nose__hump_incr=.15)),
    'tribesman': dict(LONG, age=.44, build=(.15, -.35), skin=N.old('male'), tall=1.76, tunic=(198, 180, 146), trim=(150, 124, 88), belt=(BROWN, BROWN), seed=505, beard=.65, hair=(30, 25, 24), nod=.04, arms=A.DOWN, wrap=(CAMEL, .34, True), wtrim=(112, 84, 56), face=face(head__oval=.6, nose__hump_incr=.3, cheek__volume_decr=.3)),
    'elder': dict(LONG, age=.86, build=(-.15, -.25), skin=N.middle('male'), tall=1.64, tunic=(206, 196, 172), tstripe=(70, 82, 116), trim=(70, 82, 116), belt=(UNDYED, BROWN), seed=507, beard=1.0, hair=(214, 210, 202), nod=.14, arms=A.TALK, palm={'L': (0, -1, 0), 'R': (.1, .6, .8)}, grip={'L': .3, 'R': .12}, wrap=((222, 214, 194), .30, True), wtrim=(70, 82, 116), face=face(head__age_incr=.7, nose__hump_incr=.3)),
    'mother': dict(WOMAN, age=.34, build=(.05, .0), skin=N.middle('female'), tall=1.60, long=1.24, wide=.40, tunic=(150, 68, 50), tstripe=(226, 196, 130), trim=(226, 196, 130), belt=(OCHRE, BROWN), seed=509, band=CREAM, comb=dict(wave=.08), hair=(50, 36, 30), nod=.10, arms=A.HOLD, palm=A.INWARD, grip={'L': .35, 'R': .35}, wrap=((214, 198, 160), .26, True), wtrim=(150, 68, 50), face=face(head__oval=.5)),
    'girl': dict(WOMAN, age=.02, build=(-.2, -.1), skin=N.middle('female'), tall=1.16, long=1.02, wide=.30, tunic=(88, 112, 120), trim=(206, 180, 120), belt=(OCHRE, BROWN), seed=511, comb=dict(wave=.09), hair=(58, 42, 34), nod=-.14, arms=A.DOWN, face=face(head__round=.5, eyes__scale_incr=.3)),
    'clerk': dict(LONG, age=.50, build=(.0, .25), skin=N.young('male'), tall=1.70, tunic=(120, 128, 104), tstripe=(58, 52, 60), trim=(58, 52, 60), belt=(BROWN, BROWN), seed=513, beard=.55, hair=(64, 50, 42), nod=.12, arms=A.TALK, palm={'L': (0, -1, 0), 'R': (.1, .6, .8)}, grip={'L': .3, 'R': .2}, face=face(head__square=.3)),
    'carpenter': dict(SHORT, age=.40, build=(.55, .1), skin=N.old('male'), tall=1.70, tunic=(132, 116, 92), trim=(104, 88, 66), seed=515, beard=.5, hair=(26, 22, 22), nod=.06, arms=A.DOWN, grip={'L': .4, 'R': .6}, face=face(head__square=.4, nose__hump_incr=.1)),
}
A.PEOPLE = P0.PEOPLE = N.PEOPLE = C.PEOPLE = B.PEOPLE = H.PEOPLE = S.PEOPLE = PEOPLE

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
