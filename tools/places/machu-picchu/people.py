"""The people of Machu Picchu, about 1450: bodies from MakeHuman (CC0), dress cut and draped in Blender. Uses the processor only.

    python3.13 -m pip install bpy numpy pillow scipy
    python3.13 tools/places/machu-picchu/people.py [name ... | pack]      # writes people.glb, people-colour.webp, people-form.webp
    python3.13 tools/places/look.py machu-picchu out/ steward --head      # a quick look at one head

Inca men wore the uncu, a tunic to the knee without a seam at the waist, and a band round the head; women the anacu, a long wrapped dress held by a
wide belt. Squares like a chess board are known from surviving tunics (The Met, 2018.5). Large ear spools were for nobles. Graves here held people from many parts
of the empire, so stripes and colours differ. Which person wore what is a guess, and so are all faces, builds and poses: they are nobody's portrait.
The cutting, posing and draping are those of the Teotihuacan model; the belt is made here.
PEOPLE_WORK: folder for unfinished work. HUMAN_PACK: a copy of the body data, if it is already on this computer.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('PEOPLE_WORK', os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-machu-picchu'))
import numpy as np  # noqa: E402

_s = importlib.util.spec_from_file_location('draped', os.path.join(HERE, '..', 'teotihuacan', 'people.py'))
A = importlib.util.module_from_spec(_s)
sys.modules['draped'] = A
_s.loader.exec_module(A)
P0 = T = A.P0  # T: the name look.py asks for
P0.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'machu-picchu')
P0.WORK = A.WORK = os.environ['PEOPLE_WORK']

plain_woven, plain_build, plain_fall = A.woven, A.build, A.fall
WHO = {}


def woven(ground, stripe=None, coarse=70):
    """Plain weave; with stripe=('squares', a, b) a chess board, as on the tunics of the Inca's soldiers; with ('bands', a, b) rows of steps."""
    if not (stripe and isinstance(stripe[0], str)):
        return plain_woven(ground, stripe, coarse)
    kind, a, b = stripe
    c = plain_woven(ground, None, coarse)
    n = len(c)
    y, x = np.mgrid[0:n, 0:n]
    if kind == 'squares':
        dark = ((x // (n // 4) + y // (n // 4)) % 2) == 1
        c[dark] = c[dark] / np.array(ground, float) * np.array(a, float)
    else:
        q, r = x % (n // 2), y % 64
        for at, w, tone in ((0, 34, a), (40, 7, b), (54, 14, a)):
            m = (q >= at) & (q < at + w) & ((tone is not a) | ((r // 16 + q // 9) % 2 == 0) | (w < 20))
            c[m] = c[m] / np.array(ground, float) * np.array(tone, float)
    return np.clip(c, 0, 255)


def fall(hit, faces, v, f, *a, log='', **kw):
    out = plain_fall(hit, faces, v, f, *a, log=log, **kw)
    who = WHO.get(log.split()[0])
    if not (who and who.get('belt') and log.endswith('tunic')):
        return out
    P, z = hit[0], who['tall'] * .625  # the belt draws the cloth in
    ring = P[np.unique(np.asarray(faces))]
    ring = ring[(np.abs(ring[:, 2] - z) < .03) & (np.abs(ring[:, 1]) < .20)]
    mid = np.array([(ring[:, 0].max() + ring[:, 0].min()) / 2, 0])
    rx, ry = np.ptp(ring[:, 0]) / 2 + .020, ring[:, 1].max() + .020
    d = out[:, :2] - mid
    e = np.hypot(d[:, 0] / rx, d[:, 1] / ry)
    w = np.exp(-(np.clip(np.abs(out[:, 2] - z) - .035, 0, None) / .10) ** 2) * (np.abs(out[:, 1]) < .30)
    pull = 1 + (1 / np.maximum(e, 1) * (1 + .03 * np.sin(np.arctan2(d[:, 1], d[:, 0]) * 23)) - 1) * w
    out = out.copy()
    out[:, :2] = mid + d * pull[:, None]
    who['ring'] = (mid.tolist(), rx, ry, z)
    np.save(os.path.join(P0.WORK, f"belt-{log.split()[0]}.npy"), np.array([*mid, rx, ry, z]))
    return out


def build(name, who):
    WHO[name] = who
    parts = plain_build(name, who)
    path = os.path.join(P0.WORK, f'belt-{name}.npy')
    if who.get('belt') and os.path.exists(path):  # a woven belt, about as wide as a hand, wound twice
        x, y, rx, ry, z = np.load(path)
        body = next(p for p in parts if p['name'] == 'top')['surf'][0]
        feet = min(p['surf'][0][:, 2].min() if 'surf' in p else p['v'][:, 2].min() for p in parts)
        n, a = 160, np.linspace(-np.pi, np.pi, 160, endpoint=False)
        rows, tone = [], []
        for k, (h, o) in enumerate(((-.052, .006), (-.050, .013), (-.018, .016), (.018, .016), (.050, .013), (.052, .006))):
            near = 1 + .02 * np.sin(a * 2 + 1)
            rows.append(np.stack([x + np.cos(a) * (rx * near + o), np.sin(a) * (ry * near + o), np.full(n, z - feet * 0 + h + .006 * np.sin(a + 2))], 1))
            tone.append(np.where((((np.arange(n) // 5) + k) % 2 == 0)[:, None], who['belt'][0], who['belt'][1]))
        i = np.arange(n * 5)
        e = i // n * n + (i + 1) % n
        parts.append(dict(v=np.concatenate(rows), t=A.tris(np.stack([i, e, e + n, i + n], 1)), rgb=np.concatenate(tone).astype(float), name='belt'))
        del body
    return parts


A.woven, A.fall, A.build = woven, fall, build
face, MEN, WOMEN = A.face, A.MEN, A.WOMEN
RED, GOLD, CREAM, BLACK, BLUE, BROWN, WHITE, OLIVE = (150, 44, 36), (204, 158, 72), (222, 208, 176), (52, 44, 42), (58, 76, 104), (118, 82, 56), (232, 224, 204), (112, 112, 66)
MID, OLDF, OLD = 'skin_middleage_asian_male.jpg', 'skin_middleage_asian_female.jpg', 'skin_old_asian_male.jpg'
LOCKS = dict(long=.050, curl=.12, trim=.040, nape=-.082)
PULL = {'L': ((.10, .05, -.20), (.40, .10, 1.02)), 'R': ((.10, -.05, -.20), (.40, -.10, 1.00))}
BASE = dict(A.BASE, dress='tunic')
PEOPLE = {
    'farmer': dict(BASE, sex='male', age=.14, build=(.55, -.35), skin=MEN, tall=1.60, long=.86, tunic=BROWN, tstripe=CREAM, trim=RED, band=RED, arms=A.HOLD, palm=A.CUP, grip={'L': .35, 'R': .35}, carry='jar', step=.05, seed=2, locks=LOCKS,
        face=face(nose__hump_incr=.6, nose__scale_vert_incr=.3, head__rectangular=.4, cheek__bones_incr=.6)),
    'mason': dict(BASE, sex='male', age=.42, build=(.7, .0), skin=MID, tall=1.59, long=.80, tunic=CREAM, tstripe=BLUE, trim=BLUE, band=GOLD, arms=PULL, palm=A.CUP, grip={'L': .8, 'R': .8}, step=.06, seed=13, tan=(.60, .47, .38), locks=dict(LOCKS, long=.046),
        face=face(nose__width3_incr=.4, head__square=.5, chin__width_incr=.3, cheek__bones_incr=.4)),
    'steward': dict(BASE, sex='male', age=.5, build=(.05, .4), skin=MID, tall=1.61, long=.90, tunic=WHITE, tstripe=('squares', BLACK, RED), trim=RED, band=RED, spools=True, arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, seed=4, turn=.14, tan=(.72, .56, .45), locks=dict(LOCKS, long=.040),
        face=face(nose__hump_incr=.6, nose__volume_incr=.3, head__oval=.3, cheek__volume_incr=.3)),
    'elder': dict(BASE, sex='male', age=.95, build=(-.4, -.4), skin=OLD, tall=1.54, long=.96, tunic=OLIVE, tstripe=GOLD, trim=GOLD, band=CREAM, arms=A.DOWN, hair=(140, 134, 128), seed=5, tan=(.62, .55, .46), nod=.06, locks=dict(LOCKS, long=.040, recede=.012),
        face=face(head__age_incr=.7, nose__hump_incr=.9, cheek__volume_decr=.6, cheek__bones_incr=.6, ears__scale_incr=.4)),
    'weaver': dict(BASE, sex='female', age=.10, build=(-.15, -.2), skin=WOMEN, tall=1.50, long=1.17, wide=.38, tunic=RED, tstripe=('bands', GOLD, CREAM), trim=GOLD, belt=(GOLD, BLACK), arms=A.HOLD, palm=A.CUP, carry='bowl', seed=7, step=.02, tan=(.72, .57, .47), comb=dict(wave=.02),
        face=face(head__oval=.5, nose__curve_convex=.4, eyes__scale_incr=.2)),
    'mother': dict(BASE, sex='female', age=.55, build=(0, .4), skin=OLDF, tall=1.49, long=1.16, wide=.40, tunic=(96, 62, 54), tstripe=CREAM, trim=RED, belt=(RED, CREAM), arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, hair=(44, 38, 36), seed=9, turn=-.12, comb=dict(wave=.03), knot=1.05,
        face=face(head__round=.5, cheek__volume_incr=.4, nose__width3_incr=.4, cheek__bones_incr=.3)),
    'girl': dict(BASE, sex='female', age=.02, build=(-.25, -.3), skin=WOMEN, tall=1.42, long=1.10, wide=.37, tunic=GOLD, tstripe=('bands', RED, BLUE), trim=RED, belt=(BLUE, CREAM), arms=A.DOWN, seed=14, step=.03, tan=(.70, .55, .45), comb=dict(wave=.02),
        face=face(head__oval=.5, chin__width_decr=.3, eyes__scale_incr=.3)),
    'grinder': dict(BASE, sex='female', age=.28, build=(.4, .1), skin=WOMEN, tall=1.48, dress='skirt', kneel=True, cloth=(88, 60, 50), stripe=GOLD, trim=GOLD, under=True, long=.55, tunic=(170, 74, 52), tstripe=CREAM, arms=A.GRIND, palm=A.INWARD, grip={'L': .75, 'R': .75}, carry='mano', seed=12, nod=.06, tan=(.62, .48, .38), comb=dict(wave=.03), knot=.95,
        face=face(head__square=.3, cheek__bones_incr=.6, nose__hump_incr=.4)),
}
A.PEOPLE = P0.PEOPLE = PEOPLE
pose, head_of = A.pose, A.head_of
P0.build, P0.pose = build, pose

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
