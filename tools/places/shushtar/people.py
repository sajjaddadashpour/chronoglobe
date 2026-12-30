"""The people of Shushtar, about 270 and in 1882: bodies from MakeHuman (CC0), dress cut and draped in Blender. Uses the processor only.

    python3.13 -m pip install bpy numpy pillow scipy
    python3.13 tools/places/shushtar/people.py [name ... | pack]      # writes people.glb, people-colour.webp, people-form.webp

Men of the Sasanian kingdom wore a belted coat to the knee over wide trousers, as on the king's own rock carvings at Bishapur and Naqsh-e Rostam. Soldiers of
Rome wore a sleeved tunic to the knee; prisoners kept what they had. The millers' felt cap and belted coat follow travellers' pictures of the 1800s. Who wore
what here is a guess, and so are all faces, builds and poses: they are nobody's portrait.
The Persians use the figure maker of Persepolis as it is, the others that of Stonehenge (tunics, beards and bound legs).
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('PEOPLE_WORK', os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-shushtar'))


def load(name, place):
    s = importlib.util.spec_from_file_location(name, os.path.join(HERE, '..', place, 'people.py'))
    m = importlib.util.module_from_spec(s)
    sys.modules[name] = m
    s.loader.exec_module(m)
    return m


C = load('court', 'persepolis')  # its own copy, with its own way of building
S = load('bound', 'stonehenge')
A, P0 = S.A, S.P0
P0.OUT, P0.WORK = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'shushtar'), os.environ['PEOPLE_WORK']
C.WORK = A.WORK = P0.WORK
bound = P0.build
SKIN, face, FACE = S.SKIN, S.face, C.FACE
CREAM, RED, BLUE, OCHRE, BROWN, OLIVE, WHITE, GREY = (222, 208, 176), (142, 58, 44), (70, 90, 118), (190, 148, 84), (112, 82, 58), (112, 112, 74), (228, 220, 200), (134, 126, 112)
MAN = dict(C.BASE, dress='tunic', sword=False)
ROMAN = dict(S.BASE, sex='male', hide=(92, 70, 52), tan=(.80, .66, .56), locks=dict(long=.034, curl=.3, trim=.03, nape=-.07))
PEOPLE = {
    'engineer': dict(MAN, age=.60, build=(.0, .30), face=FACE(nose__nose_hump_incr=.6, head__head_rectangular=.5), cloth=(BLUE, OCHRE, CREAM), trim=OCHRE, legs=(176, 160, 128), hat='fillet', arms={'L': C.DOWN['L'], 'R': ((.03, -.13, -.24), (.31, -.15, 1.14))}, grip={'L': .3, 'R': .75}, carry='staff', groom=dict(tip=.040, wavy=True, size=.0070), grey=.25, tall=1.70, seed=5, step=.03, tan=(.80, .68, .58)),
    'overseer': dict(MAN, age=.30, build=(.35, .05), face=FACE(('cheek', 'cheek-bones-incr', .6), nose__nose_greek_incr=.4), cloth=(RED, CREAM, OCHRE), trim=OCHRE, legs=BLUE, hat='fillet', overcoat=((96, 60, 50), OCHRE, BROWN), front=True, arms=C.DOWN, grip={'L': .3, 'R': .3}, palm={'L': (1, 0, .1), 'R': (1, 0, .1)}, groom=dict(tip=.030, wavy=True, size=.0066), tall=1.73, seed=2, step=.05, tan=(.78, .66, .56)),
    'carrier': dict(MAN, age=.05, build=(.2, -.35), skin='skin_young_caucasian_male.jpg', face=FACE(nose__nose_curve_convex=.4, head__head_oval=.5), cloth=(OCHRE, BROWN, CREAM), trim=BROWN, legs=(168, 150, 118), hat='fillet', arms=C.HOLD, grip={'L': .35, 'R': .35}, palm=C.UPTURNED, carry='bowl', groom=dict(bare=True, size=.0064), tall=1.66, seed=9, step=.05, tan=(.70, .58, .49)),
    'miller': dict(MAN, age=.55, build=(.25, .35), face=FACE(('cheek', 'cheek-volume-incr', .4), nose__nose_volume_incr=.4), cloth=(CREAM, WHITE, GREY), trim=GREY, legs=(120, 116, 108), hat='round', arms=C.HOLD, grip={'L': .1, 'R': .1}, palm=C.UPTURNED, carry='cloth', groom=dict(tip=.022, wavy=True, size=.0070), grey=.30, tall=1.67, seed=6, step=.04, tan=(.76, .64, .55)),
    'legionary': dict(ROMAN, age=.22, build=(.55, -.35), skin=SKIN.format('young', 'male'), tall=1.70, long=.88, tunic=(186, 166, 134), tstripe=True, trim=RED, arms=S.PULL, palm=A.CUP, grip={'L': .8, 'R': .8}, step=.07, seed=3, beard=.4, face=face(nose__hump_incr=.4, head__rectangular=.4)),
    'mason': dict(ROMAN, age=.50, build=(.6, .05), skin=SKIN.format('middleage', 'male'), tall=1.67, long=.86, tunic=(150, 92, 70), tstripe=True, trim=CREAM, arms=A.HOLD, palm=A.CUP, grip={'L': .7, 'R': .7}, step=.05, seed=13, beard=.8, hair=(60, 46, 36), face=face(nose__width3_incr=.3, head__square=.5)),
    'veteran': dict(ROMAN, age=.80, build=(-.1, -.2), skin=SKIN.format('old', 'male'), tall=1.65, long=1.00, tunic=(128, 122, 108), tstripe=True, trim=BROWN, arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, seed=5, beard=1., hair=(140, 132, 122), nod=.04, face=face(nose__hump_incr=.7, cheek__volume_decr=.5)),
    'woman': dict(ROMAN, sex='female', age=.30, build=(-.05, .1), skin=SKIN.format('young', 'female'), tall=1.57, long=1.24, wide=.39, tunic=(152, 66, 58), tstripe=True, trim=OCHRE, arms=A.HOLD, palm=A.CUP, carry='jar', grip={'L': .3, 'R': .3}, seed=9, hair=(34, 27, 24), tan=(.80, .66, .56), comb=dict(wave=.06), face=face(head__oval=.4, eyes__scale_incr=.2)),
}
PEOPLE['woman'].pop('locks')
A.PEOPLE = P0.PEOPLE = PEOPLE
pose, head_of = A.pose, A.head_of


def build(name, who):
    return C.build(name, who) if 'groom' in who else bound(name, who)


P0.build = build

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
