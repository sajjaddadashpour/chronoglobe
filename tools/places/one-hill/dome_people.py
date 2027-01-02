"""People in 692 CE: a man with a censer, an accountant, a mosaic worker, a lamp maker, a weaver of mats, a doorkeeper, a woman on a visit, a boy. Uses the processor only.

    python3.13 tools/places/one-hill/dome_people.py [name ... | pack]      # writes crew-dome.glb, -colour.webp, -form.webp

They are fetched only near their stops (`crews` in place.json).
What is known. An old book lists who served here: Muslims, Jews and Christians. Long tunics, mantles and turbans or head cloths are known from writing and a few pictures of the next decades.
What is ours. Every face, body, pose and colour. Abd al-Malik, Raja and Yazid are spoken of by the guide and never shown.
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
P0.STEM = 'crew-dome'
P0.WORK = A.WORK = os.environ.get('DOME_WORK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-dome')
os.makedirs(P0.WORK, exist_ok=True)
face, WOMAN, MAN = H.face, H.WOMAN, H.MAN
MADDER, INDIGO, CREAM, UNDYED, BROWN, OCHRE, SMOKE, LINEN = H.MADDER, H.INDIGO, H.CREAM, H.UNDYED, H.BROWN, H.OCHRE, H.SMOKE, H.LINEN
SHORT = dict(MAN, bare=.60, long=.88, trim=UNDYED, belt=(BROWN, BROWN))
LONG = dict(MAN, bare=.42, long=1.18)
WHITE, PURPLE = (232, 226, 210), (92, 44, 70)
CAMEL, BLACK = (156, 122, 84), (52, 44, 42)
ROSE, SAFFRON, SEA, OLIVE = (164, 84, 84), (206, 156, 62), (62, 108, 116), (112, 116, 76)
PEOPLE = {
    'perfumer': dict(LONG, age=.38, build=(.1, -.2), skin=N.young('male'), tall=1.74, long=1.24, tunic=(232, 226, 210), tstripe=SAFFRON, trim=SAFFRON, belt=(MADDER, BROWN), seed=601, beard=.55, hair=(32, 26, 24), nod=.16, arms=A.HOLD, palm=A.INWARD, grip={'L': .5, 'R': .5}, wrap=(WHITE, .30, True), wtrim=SAFFRON, face=face(head__oval=.5)),
    'accountant': dict(LONG, age=.60, build=(-.05, .2), skin=N.middle('male'), tall=1.69, long=1.24, tunic=SEA, tstripe=(214, 196, 150), trim=(214, 196, 150), belt=(BROWN, BROWN), seed=603, beard=.8, hair=(120, 112, 104), nod=.14, arms=A.TALK, palm={'L': (0, -1, 0), 'R': (.1, .6, .8)}, grip={'L': .3, 'R': .15}, wrap=((216, 206, 184), .32, True), wtrim=(62, 108, 116), face=face(head__square=.3, nose__hump_incr=.2)),
    'mosaicist': dict(SHORT, age=.46, build=(.35, .05), skin=N.middle('male'), tall=1.70, tunic=(176, 160, 130), trim=(70, 96, 140), seed=605, beard=.45, hair=(58, 42, 34), nod=-.10, arms=A.TALK, palm={'L': (0, -1, 0), 'R': (.1, .6, .8)}, grip={'L': .4, 'R': .5}, face=face(head__oval=.3)),
    'lampmaker': dict(LONG, age=.66, build=(-.1, -.1), skin=N.middle('male'), tall=1.66, tunic=(150, 132, 108), tstripe=(70, 82, 116), trim=(70, 82, 116), belt=(UNDYED, BROWN), seed=607, beard=.95, hair=(168, 162, 154), nod=.20, arms=A.HOLD, palm=A.INWARD, grip={'L': .45, 'R': .45}, wrap=((206, 202, 190), .28, True), wtrim=(70, 82, 116), face=face(head__oval=.4, nose__hump_incr=.2)),
    'matweaver': dict(WOMAN, age=.42, build=(.1, .05), skin=N.middle('female'), tall=1.60, long=1.25, wide=.40, tunic=OLIVE, tstripe=(214, 190, 128), trim=(214, 190, 128), belt=(OCHRE, BROWN), seed=609, band=CREAM, comb=dict(wave=.07), hair=(54, 40, 32), nod=.18, arms=A.HOLD, palm=A.INWARD, grip={'L': .4, 'R': .4}, wrap=((206, 176, 140), .27, True), wtrim=(112, 116, 76), face=face(head__oval=.4)),
    'doorkeeper': dict(LONG, age=.48, build=(.5, .1), skin=N.old('male'), tall=1.80, tunic=(128, 52, 44), trim=(206, 168, 92), belt=(OCHRE, BROWN), seed=611, beard=.7, hair=(28, 24, 24), nod=.02, arms=A.DOWN, wrap=((226, 218, 200), .32, True), wtrim=(128, 52, 44), face=face(head__square=.35, nose__hump_incr=.15)),
    'visitor': dict(WOMAN, age=.30, build=(.0, -.05), skin=N.young('female'), tall=1.63, long=1.30, wide=.40, tunic=ROSE, tstripe=(232, 208, 160), trim=(232, 208, 160), belt=(OCHRE, BROWN), seed=613, band=WHITE, comb=dict(wave=.07), hair=(40, 30, 28), nod=-.16, arms=A.HOLD, palm=A.INWARD, grip={'L': .3, 'R': .3}, wrap=(INDIGO, .28, True), wtrim=(214, 190, 128), face=face(head__oval=.5)),
    'boy': dict(SHORT, age=.02, build=(-.2, -.1), skin=N.young('male'), tall=1.18, long=.66, bare=.42, tunic=(206, 184, 140), trim=(92, 116, 84), seed=615, hair=(44, 32, 28), nod=-.18, arms=A.DOWN, face=face(head__round=.5, eyes__scale_incr=.3)),
}
A.PEOPLE = P0.PEOPLE = N.PEOPLE = C.PEOPLE = B.PEOPLE = H.PEOPLE = S.PEOPLE = PEOPLE

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
