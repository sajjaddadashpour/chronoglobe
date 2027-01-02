"""People of the Christian city, about 384 CE: Egeria the traveller, a deacon, two singing boys, an interpreter, a monk from Egypt, a mother in need, a pilgrim. Uses the processor only.

    python3.13 tools/places/one-hill/feast_people.py [name ... | pack]      # writes crew-feast.glb, -colour.webp, -form.webp

They are fetched only near their stops (`crews` in place.json).
What is known. Egeria travelled here from the far west between 381 and 384; no one has described her face. Tunics of these years often had long sleeves (ours are shorter) and, on the better ones,
two dark bands from the shoulders; women covered the hair with a mantle. Deacons wore a white tunic in church. Monks went in undyed or dark wool.
What is ours. Every face, body, pose and colour. Nobody here is a portrait, Egeria neither.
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
P0.STEM = 'crew-feast'
P0.WORK = A.WORK = os.environ.get('FEAST_WORK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-feast')
os.makedirs(P0.WORK, exist_ok=True)
face, WOMAN, MAN = H.face, H.WOMAN, H.MAN
MADDER, INDIGO, CREAM, UNDYED, BROWN, OCHRE, SMOKE, LINEN = H.MADDER, H.INDIGO, H.CREAM, H.UNDYED, H.BROWN, H.OCHRE, H.SMOKE, H.LINEN
SHORT = dict(MAN, bare=.60, long=.88, trim=UNDYED, belt=(BROWN, BROWN))
LONG = dict(MAN, bare=.42, long=1.18)
WHITE, PURPLE = (232, 226, 210), (92, 44, 70)
PEOPLE = {
    'egeria': dict(WOMAN, age=.42, build=(.0, -.05), skin=N.middle('female'), tall=1.61, long=1.27, wide=.40, tunic=(226, 216, 194), tstripe=(66, 78, 112), trim=(66, 78, 112), belt=(BROWN, BROWN), seed=471, band=CREAM, comb=dict(wave=.07), hair=(96, 66, 44), nod=.14, arms=A.HOLD, palm=A.INWARD, grip={'L': .3, 'R': .45},
        wrap=((72, 92, 124), .26, True), wtrim=(206, 192, 158), face=face(head__oval=.5, nose__hump_incr=.1)),
    'deacon': dict(LONG, age=.34, build=(.15, -.1), skin=N.middle('male'), tall=1.75, tunic=WHITE, tstripe=PURPLE, trim=PURPLE, belt=(WHITE, WHITE), seed=473, beard=.35, hair=(44, 34, 30), nod=.12, **S.CLASP, face=face(head__oval=.4, nose__hump_incr=.2)),
    'singer': dict(LONG, age=.02, build=(-.25, -.3), skin=N.young('male'), tall=1.27, long=1.16, wide=.30, tunic=WHITE, trim=(150, 130, 92), belt=(WHITE, WHITE), seed=475, beard=.0, hair=(58, 42, 32), nod=-.10, **S.CLASP, face=face(head__round=.5, eyes__scale_incr=.3)),
    'singer2': dict(LONG, age=.06, build=(-.2, -.25), skin=N.middle('male'), tall=1.38, long=1.16, wide=.30, tunic=(224, 216, 196), trim=(120, 92, 70), belt=(WHITE, WHITE), seed=477, beard=.0, hair=(34, 27, 25), nod=-.06, arms=A.DOWN, face=face(head__oval=.4)),
    'interpreter': dict(LONG, age=.48, build=(.1, .1), skin=N.middle('male'), tall=1.70, tunic=(180, 168, 140), tstripe=(70, 58, 52), trim=(70, 58, 52), belt=(BROWN, BROWN), seed=479, beard=.75, hair=(38, 31, 29), nod=.06, arms=A.TALK, palm={'L': (0, -1, 0), 'R': (.1, .6, .8)}, grip={'L': .3, 'R': .12}, wrap=((106, 50, 44), .34, False), wtrim=(78, 38, 34),
        face=face(head__square=.3, nose__hump_incr=.35)),
    'monk': dict(LONG, age=.66, build=(-.1, -.35), skin=N.old('male'), tall=1.68, tunic=(92, 76, 60), trim=(78, 64, 52), belt=(UNDYED, BROWN), seed=481, beard=1.0, hair=(150, 144, 136), nod=.16, **S.CLASP, wrap=((66, 56, 48), .30, True), wtrim=(56, 48, 42), face=face(head__age_incr=.5, cheek__volume_decr=.4)),
    'needy': dict(WOMAN, age=.30, build=(-.15, -.35), skin=N.young('female'), tall=1.55, long=1.18, wide=.38, tunic=(150, 132, 104), trim=(132, 114, 90), belt=(UNDYED, BROWN), seed=483, band=UNDYED, comb=dict(wave=.08), hair=(40, 30, 26), nod=.20, arms=A.HOLD, palm=A.INWARD, grip={'L': .2, 'R': .2}, wrap=((118, 96, 76), .30, True), wtrim=(104, 84, 66), face=face(head__oval=.4, cheek__volume_decr=.3)),
    'pilgrim': dict(LONG, age=.40, build=(.35, .15), skin=N.middle('male'), tall=1.73, tunic=(136, 74, 56), trim=(214, 176, 96), belt=(OCHRE, BROWN), seed=485, beard=.6, hair=(50, 38, 32), nod=-.05, arms=A.DOWN, wrap=((62, 84, 92), .36, False), wtrim=(210, 174, 100), face=face(head__square=.3)),
}
A.PEOPLE = P0.PEOPLE = N.PEOPLE = C.PEOPLE = B.PEOPLE = H.PEOPLE = S.PEOPLE = PEOPLE

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
