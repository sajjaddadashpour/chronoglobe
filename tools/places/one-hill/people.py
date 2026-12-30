"""The people of the first town, about 1780 BCE: bodies from MakeHuman (CC0), dress cut and draped in Blender. Uses the processor only.

    python3.13 -m pip install bpy numpy pillow scipy
    python3.13 tools/places/one-hill/people.py [name ... | pack]      # writes people.glb, people-colour.webp, people-form.webp

No cloth and no picture of a person has been found in this town. The nearest picture of people from this part of the world is the painting in the
tomb of Khnumhotep at Beni Hasan in Egypt, about 1890 BCE: men with short beards, men and women in woven wool with bands and small figures in red,
blue and white, women with a white band round the hair. In the painting some clothes leave one shoulder bare; ours cover both, because our tools cut
them so. Every colour, face, build and pose is a guess, and nobody's portrait. The hair is that of the Teotihuacan model, the beards those of
L'Anse aux Meadows, cut shorter.
PEOPLE_WORK: folder for unfinished work. HUMAN_PACK: a copy of the body data, if it is already on this computer.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('PEOPLE_WORK', os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-one-hill'))
import numpy as np  # noqa: E402


def load(place, name):
    s = importlib.util.spec_from_file_location(name, os.path.join(HERE, '..', place, 'people.py'))
    m = importlib.util.module_from_spec(s)
    sys.modules[name] = m
    s.loader.exec_module(m)
    return m


L = load('lanse-aux-meadows', 'lanse_people')  # beards and bodies
M = load('machu-picchu', 'belted_people')  # the belt that draws a tunic in
A = M.A
P0 = T = A.P0  # T: the name look.py asks for
P0.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'one-hill')
P0.WORK = A.WORK = os.environ['PEOPLE_WORK']
P0.LOW.update(L.P0.LOW)
A.make_body, A.head = L.make_body, L.head
belted = A.woven


def woven(ground, stripe=None, coarse=70):
    """('town', a, b): bands of zigzag, bars and dots between plain stripes, after the painted clothes at Beni Hasan."""
    if not (stripe and stripe[0] == 'town'):
        return belted(ground, stripe, coarse)
    _, a, b = stripe
    c = belted(ground, None, coarse)
    n = len(c)
    y, x = np.mgrid[0:n, 0:n]
    q, r = x % (n // 2), y % 48
    zig = np.abs(r - 24)
    for m, tone in ((q < 10, a), ((q >= 22) & (np.abs(q - 34 - zig * .8) < 4), b), ((q >= 66) & (q < 76), a), ((q >= 92) & (q < 116) & (r < 22), b), ((q >= 132) & (q < 138), a), ((q >= 160) & (np.abs(q - 172) + zig < 9), a)):
        c[m] = c[m] / np.array(ground, float) * np.array(tone, float)
    return np.clip(c, 0, 255)


def build(name, who):
    parts = M.build(name, who)
    if who.get('staff'):  # a shepherd's stick or the shaft of a spear in the right hand
        hands = next(p for p in parts if p['name'] == 'hands')['v']
        right = hands[hands[:, 1] < 0]
        x, y = right[:, 0].mean() + .012, right[:, 1].mean()
        top, n = who['staff'], 9
        z = np.linspace(0, top, 24)
        a = np.linspace(0, 2 * np.pi, n, endpoint=False)
        v = np.stack([x + .012 * np.sin(z * 2.1)[:, None] + .0135 * np.cos(a), y + .008 * np.sin(z * 3.3)[:, None] + .0135 * np.sin(a), np.repeat(z[:, None], n, 1)], 2).reshape(-1, 3)
        i = np.arange(n * 23)
        e = i // n * n + (i + 1) % n
        parts.append(dict(v=v, t=A.tris(np.stack([i, e, e + n, i + n], 1)), rgb=np.full((len(v), 3), (112, 82, 54), float), name='carried'))
    if who.get('head_jar'):  # the water jar on a ring of cloth
        head = next(p for p in parts if p['name'] == 'head' or 'over' in p)['v']
        at = head[head[:, 2] > head[:, 2].max() - .05].mean(0)
        up = head[:, 2].max()
        ring = [(.001, .0), (.075, .0), (.09, .018), (.075, .036), (.03, .038)]
        jar = [(.001, 0), (.05, .004), (.115, .06), (.15, .15), (.148, .23), (.11, .31), (.066, .35), (.058, .385), (.082, .415), (.088, .42), (.075, .425), (.045, .385), (.001, .34)]
        parts.append(A.turned(ring, np.array([at[0], at[1], up - .022]), (206, 190, 156)))
        parts.append(A.turned(jar, np.array([at[0], at[1], up + .004]), (176, 112, 74)))
    return parts


A.woven, A.build = woven, build
face = A.face
RED, BLUE, WHITE, CREAM, OCHRE, BROWN, DARK, GREEN = (146, 50, 38), (52, 74, 112), (230, 222, 202), (214, 198, 164), (190, 142, 72), (112, 80, 56), (54, 46, 46), (92, 104, 70)
SKIN = 'skin_{}_{}_{}.jpg'
TAN = (.86, .72, .60)
LOCKS = dict(long=.040, curl=.30, trim=.040, nape=-.080)
HAIR = (38, 30, 26)
BASE = dict(A.BASE, dress='tunic', tan=TAN, hair=HAIR)
MAN = dict(BASE, sex='male', locks=LOCKS)
WOMAN = dict(BASE, sex='female', comb=dict(wave=.04))
young, middle, old = (lambda s: SKIN.format('young', 'caucasian', s)), (lambda s: SKIN.format('middleage', 'caucasian', s)), (lambda s: SKIN.format('old', 'caucasian', s))
UP = {'L': A.DOWN['L'], 'R': ((.02, -.17, -.10), (.02, -.17, 1.62))}
PEOPLE = {
    'watergirl': dict(WOMAN, age=.05, build=(-.2, -.25), skin=young('female'), tall=1.53, long=1.10, wide=.37, tunic=WHITE, tstripe=('town', RED, BLUE), trim=RED, band=WHITE, belt=(RED, WHITE), arms=A.DOWN, head_jar=True, step=.05, seed=3,
        face=face(head__oval=.5, nose__hump_incr=.3, eyes__scale_incr=.3)),
    'drawer': dict(WOMAN, age=.45, build=(.15, .2), skin=middle('female'), tall=1.55, long=1.10, wide=.38, tunic=(150, 62, 46), tstripe=('town', WHITE, BLUE), trim=OCHRE, band=WHITE, belt=(BLUE, WHITE), arms=A.HOLD, palm=A.CUP, carry='jar', seed=6, nod=.10,
        face=face(nose__hump_incr=.5, cheek__bones_incr=.4)),
    'grinder': dict(WOMAN, age=.30, build=(.3, .1), skin=young('female'), tall=1.52, dress='skirt', kneel=True, cloth=(70, 82, 108), stripe=CREAM, trim=RED, under=True, long=.55, tunic=CREAM, tstripe=('town', RED, BLUE), arms=A.GRIND, palm=A.INWARD, grip={'L': .75, 'R': .75}, carry='mano', seed=12, nod=.06, comb=dict(wave=.05), knot=.95,
        face=face(nose__hump_incr=.4, cheek__bones_incr=.3)),
    'grandmother': dict(WOMAN, age=.95, build=(-.2, .3), skin=old('female'), tall=1.47, long=1.06, wide=.39, tunic=(96, 70, 62), tstripe=OCHRE, trim=CREAM, band=CREAM, belt=(CREAM, BROWN), arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, hair=(150, 144, 138), seed=9, turn=-.12, knot=1.0,
        face=face(head__age_incr=.7, nose__hump_incr=.6, cheek__volume_decr=.5)),
    'reaper': dict(MAN, bare=.70, age=.25, build=(.55, -.2), skin=young('male'), tall=1.66, long=.80, tunic=CREAM, tstripe=BROWN, trim=BROWN, belt=(BROWN, OCHRE), arms=A.HOLD, palm=A.CUP, grip={'L': .8, 'R': .8}, step=.06, seed=2, beard=.35, band=CREAM,
        face=face(nose__hump_incr=.7, head__rectangular=.3)),
    'guard': dict(MAN, bare=.70, age=.40, build=(.65, .0), skin=middle('male'), tall=1.70, long=.84, tunic=(142, 48, 38), tstripe=('town', WHITE, BLUE), trim=WHITE, belt=(WHITE, BLUE), arms={'L': A.DOWN['L'], 'R': ((.04, -.12, -.26), (.27, -.22, 1.10))}, palm={'L': (1, 0, .1), 'R': (0, 1, 0)}, grip={'L': .35, 'R': .92}, staff=1.95, seed=13, beard=.55, turn=-.1,
        face=face(nose__hump_incr=.6, head__square=.4, cheek__bones_incr=.4)),
    'elder': dict(MAN, age=.93, build=(-.25, -.1), skin=old('male'), tall=1.61, long=1.04, tunic=(60, 78, 112), tstripe=('town', WHITE, RED), trim=RED, belt=(RED, WHITE), arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, hair=(168, 162, 154), seed=5, beard=.9, turn=.14, locks=dict(LOCKS, recede=.014),
        face=face(head__age_incr=.6, nose__hump_incr=.9, cheek__volume_decr=.4)),
    'shepherd': dict(MAN, bare=.62, age=.0, build=(-.15, -.4), skin=young('male'), tall=1.52, long=.76, tunic=(166, 136, 96), tstripe=BROWN, trim=RED, belt=(RED, BROWN), arms={'L': A.DOWN['L'], 'R': ((.04, -.12, -.26), (.24, -.20, 1.02))}, palm={'L': (1, 0, .1), 'R': (0, 1, 0)}, grip={'L': .35, 'R': .92}, staff=1.45, seed=11, step=.05, locks=dict(LOCKS, long=.05),
        face=face(nose__hump_incr=.3, head__oval=.3)),
}
A.PEOPLE = P0.PEOPLE = PEOPLE
pose, head_of = A.pose, A.head_of
P0.build, P0.pose = build, pose

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
