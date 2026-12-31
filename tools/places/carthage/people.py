"""The people of Carthage, about 150 BCE: bodies from MakeHuman (CC0), dress cut and draped in Blender. Uses the processor only.

    python3.13 -m pip install bpy numpy pillow scipy
    python3.13 tools/places/carthage/people.py [name ... | pack]      # writes people.glb, people-colour.webp, people-form.webp
    python3.13 tools/places/look.py carthage out/ merchant --head     # a quick look at one head

Plautus, a Roman comic poet, brought a merchant of Carthage on to the stage about 190 BCE: a long loose tunic with wide sleeves and no belt.
We follow him for the men of the town; men at work wear a hip cloth. Appian (Punic Wars 93) says that the women cut off their hair for the
ropes of catapults: so one of them has cropped hair and carries hers. Ancient DNA (Ringbauer and others, Nature 2025) shows that people here
descended from Sicily, the Aegean and North Africa more than from the Levant: faces and skin differ for that reason.
Every colour, face, build and pose is a guess, and nobody's portrait. The cutting and draping are those of the Teotihuacan model.
PEOPLE_WORK: folder for unfinished work. HUMAN_PACK: a copy of the body data, if it is already on this computer.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('PEOPLE_WORK', os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-carthage'))
import numpy as np  # noqa: E402

_s = importlib.util.spec_from_file_location('draped', os.path.join(HERE, '..', 'teotihuacan', 'people.py'))
A = importlib.util.module_from_spec(_s)
sys.modules['draped'] = A
_s.loader.exec_module(A)
P0 = T = A.P0  # T: the name look.py asks for
P0.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'carthage')
P0.WORK = A.WORK = os.environ['PEOPLE_WORK']
plain_head, plain_build = A.head, A.build
WOOD, IRON, BRONZE, HAIR = (134, 98, 62), (74, 70, 68), (176, 128, 62), (40, 28, 22)


KIN = {'caucasian': .82, 'african': .14, 'asian': .04}


def make_body(who):
    b = A.Body({**A.frame(who['sex'], who['age'], who.get('kin', KIN), *who.get('build', (0, 0)), proportions=.35), **who.get('face', {})})
    b.v *= who['tall'] / b.v[np.unique(b.faces), 2].max()
    b.head = np.array([b.v[b.meta['joints'][k['head']]].mean(0) for k in b.meta['bones']])
    return b


def head(b, B, P, who):
    """The head of the other model, with a short full beard grown out of the skin."""
    parts, E, k = plain_head(b, B, P, who)
    if not who.get('beard'):
        return parts, E, k
    f, fuv, keep = B.faces, B.fuv, A.head_skin(B, who)
    rest, t, _ = A.refine(B.v, f[keep], B.uv[fuv[keep]], 3)
    q = (rest - E) / k
    x, y, z = q[:, 0], np.abs(q[:, 1]), q[:, 2]
    step, fine, soft = A.step, A.smooth_noise(q * [1, 1, .35], 190, 5), A.smooth_noise(q, 28, who['seed'])
    ear = np.exp(-(((x + .073) / .026) ** 2 + ((z + .016) / .035) ** 2) ** 3) * step(.058, .066, y)
    cheek = -.036 - .030 * step(-.058, .010, x) + .0016 * soft
    lips = np.exp(-(((z + .0635) / .0100) ** 4 + (y / .0250) ** 4)) * step(-.005, .005, x)
    grown = step(.006, -.008, z - cheek) * step(-.150, -.122, z + .10 * np.maximum(0, -x)) * step(-.084, -.066, x) * (1 - lips) * (1 - ear)
    if who.get('goatee'):  # only on the chin and the lip, the cheeks bare
        grown = grown * step(.032, .020, y) * step(-.030, -.005, x)
    N = A.normals(rest, t)
    lip = np.exp(-(((z + .0515 + .12 * np.maximum(0, y - .012)) / .0050) ** 4 + (np.maximum(0, y - .020) / .010) ** 4)) * step(.004, .014, x) * (1 - .8 * lips) * step(-.80, -.50, N[:, 2])
    low = grown * step(-.074, -.112, z) * step(-.050, .004, x)
    p, L = parts[0], who['beard']
    n = A.normals(p['v'], p['t'])
    tuft = .5 + .5 * np.sin((y * 1.3 + x * .5) * 900 + 3 * fine)
    p['v'] = p['v'] + n * ((grown * (.0035 + .006 * L) + lip * .0038) * k * (.80 + .30 * tuft))[:, None] + (low * L * .022 * k)[:, None] * np.array([.25, 0, -1.])
    have, col = p['over']
    mine = np.clip(np.maximum(grown, lip * .9) * (.86 + .14 * np.clip(fine, -1, 1)), 0, 1)
    shade = np.array(who['hair'], float) * (.44 + .55 * tuft)[:, None]
    p['over'] = (np.maximum(have, mine), np.where((mine > have)[:, None], shade, col))
    return parts, E, k


def tool(kind, end, zb):
    """What a hand holds: rods and blocks round the middle of the fist. Returns parts."""
    def grip(s):
        return (end.at('finger3-2.' + s) + end.at('finger3-3.' + s) + end.at('wrist.' + s) * .6 + end.at('finger2-2.' + s) * .8 + end.at('finger1-3.' + s) * .6) / 4.
    out = []

    def rod(a, b, ra, rb, col, flat=None):
        v, t = P0.rod(tuple(a), tuple(b), ra, rb)
        if flat is not None:  # pressed thin along one direction, for blades
            c, f = v.mean(0), np.array(flat, float) / np.linalg.norm(flat)
            v = v - ((v - c) @ f)[:, None] * f * .82
        out.append(dict(v=v, t=t, rgb=np.full((len(v), 3), col, float) * (.94 + .06 * np.sin(v[:, 2:3] * 260)), name='tool'))

    def shaft(s, back, ahead, r=.0135, up=.55):
        g, arm = grip(s), end.at('wrist.' + s) - end.at('lowerarm01.' + s)
        arm /= np.linalg.norm(arm)
        w = np.array([up, 0, 1.])
        w -= arm * (w @ arm)
        w /= np.linalg.norm(w)
        rod(g - w * back, g + w * ahead, r, r * .9, WOOD)
        return g + w * ahead, w, arm
    if kind in ('axe', 'mallet'):
        p, w, arm = shaft('R', .10, dict(axe=.42, mallet=.20)[kind])
        side = np.cross(w, arm)
        if kind == 'axe':
            rod(p - w * .05 - arm * .03, p - w * .05 + arm * .045, .024, .026, IRON, side)
            rod(p - w * .05 + arm * .04, p - w * .065 + arm * .135, .026, .062, IRON, side)
        else:
            r, l, col = .040, .085, WOOD
            rod(p - arm * l, p + arm * l, r, r, col)
    elif kind == 'trumpet':  # a straight trumpet of bronze, carried upright
        g = grip('R')
        w = np.array([.22, 0, 1.]) / np.hypot(.22, 1)
        rod(g - w * .30, g + w * .62, .0075, .012, BRONZE)
        rod(g + w * .62, g + w * .74, .012, .026, BRONZE)
        rod(g + w * .74, g + w * .80, .026, .056, BRONZE)
        rod(g - w * .325, g - w * .30, .014, .009, BRONZE)
    elif kind == 'spindle':
        g, h = grip('L'), grip('R')
        rod(g - [0, 0, .22], g + [.05, 0, .30], .009, .008, WOOD)
        v, t = P0.shell([(.001, -.09), (.030, -.05), (.042, .0), (.034, .07), (.012, .11), (.001, .115)], 40, lambda a: .004 * np.sin(a * 5))
        out.append(dict(v=v + g + [.045, 0, .24], t=P0.tris(t), rgb=np.full((len(v), 3), (208, 198, 176), float), name='tool'))
        low = h + [.03, .02, -.42]
        rod(g + [.045, 0, .18], h, .0016, .0016, (208, 198, 176))
        rod(h, low, .0016, .0016, (208, 198, 176))
        rod(low, low - [0, 0, .20], .005, .003, WOOD)
        rod(low - [0, 0, .15], low - [0, 0, .163], .019, .021, (150, 92, 62))  # a whorl of clay
    elif kind == 'tress':  # hair, cut off and twisted, on its way to the rope makers
        g, h = grip('L'), grip('R')
        for q, tone in ((-.010, HAIR), (.010, HAIR), (0, (62, 44, 32))):
            pts = [h + (g - h) * u + np.array([.012 + q, 0, -.17 * 4 * u * (1 - u) + q * .6 + .006 * np.sin(u * 40 + q * 300)]) for u in np.linspace(-.10, 1.10, 26)]
            for m, n in zip(pts, pts[1:]):
                rod(m, n, .011, .011, tone)
    return out


def build(name, who):
    parts = plain_build(name, who)
    if who.get('carry') in ('axe', 'mallet', 'trumpet', 'spindle', 'tress'):
        B = make_body(who)
        end = A.pose(B, who, 1.)
        P, core = end.posed(), (B.faces < A.INNER).all(1)
        drop = P[np.unique(B.faces[core]), 2].min()
        more = tool(who['carry'], end, 0)
        for p in more:
            p['v'] = p['v'] - [0, 0, drop]
        parts += more
    return parts


A.make_body, A.head = make_body, head
SKIN = 'skin_{}_{}_{}.jpg'
YM, MM, OM, YW = SKIN.format('young', 'caucasian', 'male'), SKIN.format('middleage', 'caucasian', 'male'), SKIN.format('old', 'caucasian', 'male'), SKIN.format('young', 'caucasian', 'female')
ROPE = {'L': ((.02, .10, -.27), (.20, .20, 1.02)), 'R': ((.03, -.10, -.26), (.28, -.16, 1.08))}
CHOP = {'L': ((.10, .07, -.25), (.33, .06, .98)), 'R': ((.02, -.10, -.27), (.30, -.17, 1.00))}
SPIN = {'L': ((.05, .16, -.23), (.22, .33, 1.20)), 'R': ((.05, -.09, -.26), (.30, -.05, 1.12))}
HORN = {'L': A.DOWN['L'], 'R': ((.04, -.12, -.26), (.27, -.22, 1.12))}
FIST = {'L': (0, -1, 0), 'R': (0, 1, 0)}
BASE = dict(hair=(34, 26, 22), grip={'L': .3, 'R': .3}, palm=A.FLAT, seed=1, tan=(.80, .64, .52), age=.3)
LOCKS = dict(long=.044, curl=.55, trim=.040, nape=-.080)
CREAM, WHITE, MADDER, INDIGO, OCHRE, BROWN, PURPLE, ROSE = (222, 206, 172), (236, 230, 214), (150, 58, 44), (62, 78, 112), (190, 146, 80), (112, 82, 60), (98, 40, 68), (190, 122, 104)
SOUTH = {'caucasian': .30, 'african': .68, 'asian': .02}
face = A.face
PEOPLE = {
    'merchant': dict(BASE, sex='male', age=.50, build=(.0, .5), skin=MM, tall=1.67, dress='tunic', long=1.26, wide=.41, tunic=PURPLE, tstripe=OCHRE, trim=OCHRE, arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, seed=4, turn=.12, beard=1.4, locks=dict(LOCKS, long=.040, recede=.006),
        face=face(nose__hump_incr=.4, nose__volume_incr=.4, head__square=.3, cheek__volume_incr=.4)),
    'porter': dict(BASE, sex='male', age=.10, build=(.7, -.45), skin=YM, tall=1.65, dress='kilt', cloth=OCHRE, trim=MADDER, arms=A.HOLD, palm=A.CUP, grip={'L': .35, 'R': .35}, carry='jar', step=.05, seed=6, tan=(.62, .47, .37), locks=LOCKS,
        face=face(nose__scale_vert_incr=.3, chin__prominent_incr=.4, head__oval=.4)),
    'shipwright': dict(BASE, sex='male', age=.42, build=(.65, .0), skin=MM, tall=1.66, dress='kilt', cloth=(196, 176, 142), trim=BROWN, carry='axe', arms=CHOP, palm=FIST, grip={'L': .3, 'R': .92}, nod=.20, step=.06, seed=13, beard=.7, tan=(.66, .50, .40), locks=LOCKS,
        face=face(nose__width3_incr=.3, head__square=.5, chin__width_incr=.3)),
    'sailor': dict(BASE, sex='male', age=.20, kin=SOUTH, build=(.55, -.4), skin=SKIN.format('young', 'african', 'male'), tall=1.71, dress='tunic', long=.70, tunic=CREAM, tstripe=INDIGO, trim=INDIGO, arms=ROPE, palm=FIST, grip={'L': .85, 'R': .85}, step=.05, seed=2, tan=(.92, .86, .80), locks=dict(long=.018, curl=.95, trim=.012, nape=-.075),
        face=face(head__oval=.3, cheek__bones_incr=.3)),
    'herald': dict(BASE, sex='male', age=.28, build=(.35, -.25), skin=YM, tall=1.70, dress='tunic', long=.98, tunic=WHITE, tstripe=MADDER, trim=MADDER, band=MADDER, carry='trumpet', arms=HORN, palm={'L': (1, 0, .1), 'R': (0, 1, 0)}, grip={'L': .35, 'R': .92}, seed=21, beard=.4, tan=(.72, .56, .45), locks=LOCKS,
        face=face(nose__hump_incr=.3, head__rectangular=.3)),
    'admiral': dict(BASE, sex='male', age=.86, build=(-.1, .1), skin=OM, tall=1.68, dress='tunic', long=1.26, wide=.41, tunic=WHITE, tstripe=PURPLE, trim=PURPLE, arms=A.DOWN, hair=(150, 144, 136), seed=5, beard=1.8, tan=(.76, .62, .52), locks=dict(LOCKS, long=.038, recede=.012),
        face=face(head__age_incr=.5, nose__hump_incr=.7, cheek__volume_decr=.4, ears__scale_incr=.3)),
    'wife': dict(BASE, sex='female', age=.35, build=(-.1, .2), skin=YW, tall=1.57, dress='tunic', long=1.18, wide=.40, tunic=MADDER, tstripe=OCHRE, trim=OCHRE, arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, seed=9, turn=-.12, tan=(.84, .69, .58), comb=dict(wave=.06), knot=1.05,
        face=face(head__oval=.4, nose__hump_incr=.3, eyes__scale_incr=.2)),
    'girl': dict(BASE, sex='female', age=.05, build=(-.2, -.3), skin=YW, tall=1.54, dress='tunic', long=1.12, tunic=INDIGO, tstripe=CREAM, trim=CREAM, arms=A.HOLD, palm=A.CUP, grip={'L': .3, 'R': .3}, carry='jar', step=.03, seed=11, tan=(.76, .60, .49), comb=dict(wave=.04),
        face=face(head__oval=.6, chin__width_decr=.3)),
    'shorn': dict(BASE, sex='female', age=.22, build=(-.05, -.1), skin=YW, tall=1.60, dress='tunic', long=1.16, wide=.39, tunic=ROSE, tstripe=WHITE, trim=WHITE, carry='tress', arms=A.HOLD, palm=A.CUP, grip={'L': .6, 'R': .6}, nod=.10, seed=17, tan=(.82, .66, .55), hair=(40, 28, 22), locks=dict(long=.016, curl=.3, trim=.014, nape=-.070),
        face=face(head__oval=.5, nose__hump_incr=.4, eyes__scale_incr=.2)),
    'spinner': dict(BASE, sex='female', age=.62, kin={'caucasian': .62, 'african': .34, 'asian': .04}, build=(.1, .4), skin=SKIN.format('middleage', 'caucasian', 'female'), tall=1.55, dress='tunic', long=1.16, wide=.39, tunic=OCHRE, tstripe=BROWN, trim=BROWN, carry='spindle', arms=SPIN, palm={'L': (0, -1, 0), 'R': (0, 1, -.3)}, grip={'L': .9, 'R': .7}, nod=.08, seed=15, hair=(96, 84, 74), tan=(.66, .50, .40), comb=dict(wave=.05), knot=1.1,
        face=face(head__oval=.2, cheek__volume_incr=.3)),
    'priest': dict(BASE, sex='male', age=.46, build=(.0, -.1), skin=MM, tall=1.70, dress='tunic', long=1.27, wide=.40, tunic=WHITE, trim=WHITE, arms=A.HOLD, palm=A.CUP, grip={'L': .3, 'R': .3}, carry='bowl', seed=8, band=WHITE, locks=dict(long=.010, curl=.2, trim=.010, nape=-.070),
        face=face(head__oval=.5, nose__hump_incr=.5, eyes__scale_incr=.2)),
    'youth': dict(BASE, sex='male', age=.0, kin={'caucasian': .60, 'african': .36, 'asian': .04}, build=(-.1, -.45), skin=YM, tall=1.60, dress='tunic', long=.74, tunic=(188, 156, 108), trim=BROWN, carry='mallet', arms={'L': A.DOWN['L'], 'R': ((-.02, -.10, -.27), (.16, -.24, .92))}, palm={'L': (1, 0, .1), 'R': (0, 1, 0)}, grip={'L': .35, 'R': .92}, step=.04, seed=23, tan=(.60, .45, .35), locks=dict(long=.030, curl=.8, trim=.026, nape=-.078),
        face=face(head__oval=.4)),
}
A.PEOPLE = P0.PEOPLE = PEOPLE
pose, head_of = A.pose, A.head_of
P0.build, P0.pose = build, pose

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
