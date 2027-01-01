"""People of Aelia Capitolina, about 150 CE: a freedwoman, two soldiers of the Tenth, a baker, a mother with her boy, a mason, an old veteran. Uses the processor only.

    python3.13 tools/places/one-hill/aelia_people.py [name ... | pack]      # writes crew-aelia.glb, -colour.webp, -form.webp

They are fetched only near their stops (`crews` in place.json).
What is known. Claudia Ionice was the freedwoman and the heir of the centurion Tiberius Claudius Fatalis, and set his stone in this city: her name is on it, her
face is not. Men wore a tunic to the knee, women one to the feet with a mantle that could be drawn over the head; both are found as cloth in the desert caves of
Judea and on painted portraits from Egypt of these years, with two dark bands running down from the shoulders. Soldiers wore a belt with plates and, off duty, a cloak
pinned or laid over the shoulders. Beards came into fashion with Hadrian. What is ours. Every face, body, pose and colour. Nobody here is a portrait, Ionice neither.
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
P0.STEM = 'crew-aelia'
P0.WORK = A.WORK = os.environ.get('AELIA_WORK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-aelia')
os.makedirs(P0.WORK, exist_ok=True)
face, WOMAN, MAN = H.face, H.WOMAN, H.MAN
MADDER, INDIGO, CREAM, UNDYED, BROWN, OCHRE, SMOKE, LINEN = H.MADDER, H.INDIGO, H.CREAM, H.UNDYED, H.BROWN, H.OCHRE, H.SMOKE, H.LINEN
SHORT = dict(MAN, bare=.60, long=.88, trim=UNDYED, belt=(BROWN, BROWN))
PEOPLE = {
    'ionice': dict(WOMAN, age=.44, build=(.05, -.05), skin=N.middle('female'), tall=1.59, long=1.26, wide=.40, tunic=(112, 58, 62), trim=(112, 58, 62), belt=(OCHRE, BROWN), seed=451, band=CREAM, comb=dict(wave=.06), hair=(44, 32, 28), nod=.20, **S.CLASP,
        wrap=((196, 158, 92), .24, True), wtrim=(112, 58, 62), face=face(head__oval=.5, nose__hump_incr=.15)),
    'player': dict(SHORT, age=.26, build=(.5, -.1), skin=N.young('male'), tall=1.71, tunic=(150, 64, 50), trim=(116, 46, 38), seed=453, beard=.18, hair=(70, 50, 38), nod=.24, armed=True, arms=A.TALK, palm={'L': (0, -1, 0), 'R': (.1, .6, .8)}, grip={'L': .35, 'R': .5},
        face=face(head__square=.3, cheek__bones_incr=.3)),
    'watcher': dict(SHORT, age=.40, build=(.45, .1), skin=N.middle('male'), tall=1.74, tunic=(206, 194, 166), seed=455, beard=.55, hair=(54, 42, 36), nod=.20, arms=A.DOWN, wrap=((126, 92, 60), .42, False), wtrim=(92, 62, 42),
        face=face(head__square=.35, nose__hump_incr=.3)),
    'baker': dict(SHORT, age=.46, build=(.2, .45), skin=N.middle('male'), tall=1.66, tunic=(214, 204, 180), seed=457, beard=.5, hair=(40, 32, 30), nod=.08, arms=A.HOLD, palm=A.INWARD, grip={'L': .3, 'R': .3},
        face=face(head__round=.6, cheek__volume_incr=.4)),
    'mother': dict(WOMAN, age=.28, build=(-.05, -.1), skin=N.young('female'), tall=1.58, long=1.24, wide=.40, tunic=(88, 108, 110), trim=(60, 76, 82), belt=(CREAM, BROWN), seed=459, band=MADDER, comb=dict(wave=.08), hair=(52, 36, 28), nod=.10, **S.CLASP,
        wrap=((206, 190, 158), .30, False), wtrim=MADDER, face=face(head__oval=.4)),
    'boy': dict(MAN, age=.0, build=(-.25, -.3), skin=N.young('male'), tall=1.16, long=.70, wide=.30, bare=.40, tunic=(200, 178, 130), tstripe=MADDER, trim=MADDER, belt=(BROWN, BROWN), seed=461, beard=.0, hair=(62, 44, 34), nod=-.06, arms=A.DOWN,
        face=face(head__round=.6, eyes__scale_incr=.4)),
    'mason': dict(SHORT, age=.36, build=(.55, .0), skin=N.middle('male'), tall=1.69, tunic=(168, 146, 112), trim=BROWN, seed=463, beard=.45, hair=(48, 38, 32), nod=.18, arms=A.TALK, palm={'L': (0, -1, 0), 'R': (.1, .6, .8)}, grip={'L': .35, 'R': .2},
        face=face(head__oval=.3, chin__prominent_incr=.3)),
    'veteran': dict(MAN, age=.84, build=(.1, .05), skin=N.old('male'), tall=1.68, long=1.02, wide=.42, tunic=(220, 212, 192), tstripe=(104, 48, 60), trim=UNDYED, belt=(UNDYED, BROWN), seed=465, beard=.7, hair=(176, 172, 164), nod=.10, **S.CLASP,
        wrap=((224, 216, 198), .26, False), wtrim=(120, 100, 76), face=face(head__age_incr=.6, nose__hump_incr=.4)),
}
A.PEOPLE = P0.PEOPLE = N.PEOPLE = C.PEOPLE = B.PEOPLE = H.PEOPLE = S.PEOPLE = PEOPLE

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
