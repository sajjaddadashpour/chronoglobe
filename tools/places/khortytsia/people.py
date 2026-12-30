"""The people of the church on Khortytsia: bodies from MakeHuman (CC0), dress cut and draped in Blender. Uses the processor only.

    python3.13 -m pip install bpy numpy pillow scipy
    python3.13 tools/places/khortytsia/people.py [name ... | pack]      # writes people.glb, people-colour.webp, people-form.webp

Guests of a feast day in embroidered shirts, two Cossacks of the show in wide trousers and sheepskin hats, a priest in a black cassock with a
stole, a soldier, and a firefighter for the day of the fire. The cut is simplified. Every colour, face, build and pose is a guess, and
nobody's portrait. Shirts, skirts and beards are those of the model for L'Anse aux Meadows; what is Ukrainian about the dress is added here.
PEOPLE_WORK: folder for unfinished work. HUMAN_PACK: a copy of the body data, if it is already on this computer.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('PEOPLE_WORK', os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-khortytsia'))
import numpy as np  # noqa: E402

_s = importlib.util.spec_from_file_location('wool', os.path.join(HERE, '..', 'lanse-aux-meadows', 'people.py'))
L = importlib.util.module_from_spec(_s)
sys.modules['wool'] = L
_s.loader.exec_module(L)
A, P0 = L.A, L.P0
T = P0  # the name look.py asks for
P0.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'khortytsia')
P0.WORK = A.WORK = os.environ['PEOPLE_WORK']
plain_dress, plain_head, step = L.dressed, L.head, A.step
RED, BLACK, GOLD = np.array((166, 30, 28.)), np.array((30, 24, 24.)), np.array((206, 164, 74.))


def cross_stitch(u, v, size=.0135):
    """Red and black diamonds, as wide as they are high: 1 where a thread lies, and its colour."""
    a, b = np.abs(np.mod(u / size, 4) - 2), np.abs(np.mod(v / size, 4) - 2)
    d = a + b
    return ((np.abs(d - 2) < .42) | (d < .7)).astype(float), np.where((d < .7)[:, None], BLACK, RED)


def dressed(name, who, B, P, cloth, img, trim, K, zb):
    parts = plain_dress(name, who, B, P, cloth, img, trim, K, zb)
    by = {p['name']: p for p in parts if 'name' in p}
    coat = by['tunic']
    v = coat['v']
    front = v[:, 0] > np.median(v[:, 0])
    if who.get('stitch'):  # the embroidery of a shirt: down the breast, round the neck, over the sleeves
        edge, col = coat['over']
        breast = front * step(.052, .046, np.abs(v[:, 1])) * step(K * .74, K * .75, v[:, 2])
        arm = step(.20, .205, np.abs(v[:, 1])) * step(.262, .257, np.abs(v[:, 1]))
        on, thread = cross_stitch(v[:, 1] + 10, v[:, 2])
        on = np.maximum(on * np.maximum(breast, arm), edge * .85)
        coat['over'] = (on, thread)
    if who.get('stripes'):  # pale bands of a firefighter's coat
        edge, col = coat['over']
        band = np.maximum(step(.020, .016, np.abs(v[:, 2] - K * .80)), step(.014, .010, np.abs(v[:, 2] - K * .70)))
        edge = edge * 0.
        coat['over'] = (np.maximum(edge, band), np.where((band > .5)[:, None], np.array((222, 226, 120.)), col))
    if who.get('skirt'):  # the shirt falls over the waistband in a soft fold, so that no gap shows
        up_, c = v[:, 2] - zb, np.median(v[np.abs(v[:, 2] - zb) < .04][:, :2], 0)
        far = np.abs(v[:, 1] - c[1]) < .19
        r = (v[:, :2] - c) / (np.linalg.norm(v[:, :2] - c, axis=1, keepdims=True) + 1e-6)
        fold = np.clip(1 - np.abs(up_ - .018) / .075, 0, 1) ** .7 * far
        coat['v'] = v = v + np.c_[r * (fold * (.040 + .006 * np.sin(np.arctan2(r[:, 1], r[:, 0]) * 17)))[:, None], -.012 * fold]
    legs = by['legs']
    h = legs['v'][:, 2]
    n = P0.normals(legs['v'], legs['t'])
    if who.get('wide'):  # trousers cut from metres of cloth, tucked into the boots
        side, a = np.sign(legs['v'][:, 1]), np.arctan2(legs['v'][:, 1], legs['v'][:, 0])
        full = np.clip(np.sin(np.clip((h - .30) / (K * .50 - .30), 0, 1) ** .62 * np.pi), 0, 1)
        out = n * [1, 1, .1] * (full * who['wide'] * (1 + .16 * np.sin(a * 13 + side + h * 5)))[:, None]
        out[:, 1] = np.where(np.sign(out[:, 1]) != side, out[:, 1] * .25, out[:, 1])
        legs['v'] = legs['v'] + out - [0, 0, 1] * (full * .03)[:, None]
    if who.get('boots'):
        up = step(.335, .325, h)
        legs['v'] = legs['v'] + n * [1, 1, 0] * (.009 * up)[:, None]
        legs['rgb'] = np.where((up > .5)[:, None], np.array(who['shoe'], float) * (.92 + .08 * np.sin(h * 90))[:, None], legs['rgb'])
    if who.get('stole'):  # a long embroidered band round the neck, hanging down in front, and a cross on a chain
        near = np.concatenate([v, by['skirt']['sheet'][0], P])
        ys, zs = np.linspace(-.075, .075, 25), np.linspace(K * .955, K * .13, 150)
        X = np.empty((len(zs), len(ys)))
        for i, zz in enumerate(zs):
            w = near[np.abs(near[:, 2] - zz) < .022]
            w = w[(np.abs(w[:, 1]) < .13) & (w[:, 0] > w[:, 0].min() + .5 * np.ptp(w[:, 0]))]
            X[i] = np.max([np.where(np.abs(w[:, 1:2] - ys[None]) < .035, w[:, :1], -1).max(0)], axis=0)
        from scipy.ndimage import gaussian_filter
        X = gaussian_filter(np.maximum(X, X.max(1, keepdims=True) - .035), (4, 3)) + .010
        Y, Z = np.meshgrid(ys, zs)
        X = X - .02 * (Z > K * .90) * (Z - K * .90) / (K * .055)
        g = np.stack([X, Y, Z], -1).reshape(-1, 3)
        m = len(ys)
        q = np.array([(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(len(zs) - 1) for j in range(m - 1)])
        rgb = np.tile(np.array((150, 34, 40.)), (len(g), 1))
        y_, z_ = np.abs(g[:, 1]), g[:, 2]
        d = np.mod(z_, .20) - .10
        rgb[(y_ > .066) | (y_ < .004) | ((np.abs(y_ - .036) < .005) & (np.abs(d) < .034)) | ((np.abs(y_ - .036) < .020) & (np.abs(d - .010) < .005)) | (z_ < K * .13 + .02)] = GOLD
        t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
        parts.append(dict(v=np.concatenate([g, g - [.006, 0, 0]]), t=np.concatenate([t, t[:, ::-1] + len(g)]), rgb=np.concatenate([rgb, rgb * .6]), name='tool'))
        c = g[np.argmin(np.abs(g[:, 2] - K * .78) + np.abs(g[:, 1]))] + [.008, 0, 0]
        for a, b in (((0, 0, -.045), (0, 0, .045)), ((0, -.028, .012), (0, .028, .012)), ((0, -.016, -.020), (0, .016, -.026))):
            w, t2 = P0.rod(tuple(c + a), tuple(c + b), .0045, .0045)
            parts.append(dict(v=w, t=t2, rgb=np.full((len(w), 3), GOLD), name='tool'))
    return parts


HATS = {  # turned shapes, in metres from the eyes: radius and height
    'fur': ([(.092, .030), (.108, .034), (.114, .060), (.112, .100), (.104, .128), (.092, .134)], (52, 42, 36), .0055),
    'crown': ([(.094, .130), (.080, .146), (.045, .156), (.001, .158)], (150, 34, 36), .001),
    'skufia': ([(.090, .048), (.0935, .052), (.095, .085), (.080, .118), (.045, .140), (.001, .150)], (26, 25, 28), .0008),
    'cap': ([(.090, .036), (.0945, .040), (.096, .070), (.088, .100), (.055, .122), (.001, .128)], (92, 96, 68), .0012),
    'helmet': ([(.108, .016), (.124, .020), (.122, .034), (.112, .040), (.110, .080), (.092, .122), (.050, .146), (.001, .152)], (206, 184, 60), .0),
}


def head(b, B, P, who):
    parts, E, k = plain_head(b, B, P, who)
    f, fuv, keep = B.faces, B.fuv, A.head_skin(B, who)
    rest, t, _ = A.refine(B.v, f[keep], B.uv[fuv[keep]], 3)
    now = parts[0]['v']
    if len(now) != len(rest):
        raise ValueError('the skin of the head has other points than expected')
    a, c = rest.mean(0), now.mean(0)
    U, _, V = np.linalg.svd((rest - a).T @ (now - c))
    turn = (U @ V).T
    for hat in who.get('hats', ()):
        prof, col, rough = HATS[hat]
        v, q = P0.shell(prof, 72)
        rng = np.random.default_rng(who['seed'])
        v = v * [1.08, .93, 1.] + [-.082, 0, 0]
        d = v - [-.082, 0, .06]
        fuzz = rng.standard_normal(len(v))
        v = v + d / np.linalg.norm(d, axis=1, keepdims=True) * (rough * fuzz)[:, None]
        if hat in ('cap', 'helmet'):  # a peak over the eyes
            v[:, 0] += np.where(v[:, 2] < .042, np.maximum(0, v[:, 0] + .02) * (1.0 if hat == 'cap' else .35), 0)
        if hat == 'fur':
            v[:, 2] += .010 * np.sin(np.arctan2(v[:, 1], v[:, 0] + .08) + 1.) * (v[:, 2] > .1)
        w = (v * k + E - a) @ turn.T + c
        parts.append(dict(v=w, t=P0.tris(q), rgb=np.array(col, float) * (1 + .16 * (rough > .004) * fuzz)[:, None], name='tool'))
    return parts, E, k


L.dressed, A.head = dressed, head
BASE, WOMAN, LOCKS, SKIN, FIST, face, plain = L.BASE, L.WOMAN, L.LOCKS, L.SKIN, L.FIST, L.face, L.plain
MAN = dict(BASE, sex='male', wraps=False)
SHORT = dict(LOCKS, long=.022, curl=.1, nape=-.07)
SHIRT, BOOT = plain(226, 220, 206), (58, 34, 26)
COSSACK = dict(MAN, cloth=SHIRT, trim=(150, 30, 30), stitch=True, belt=(158, 36, 38), hem=.455, folds=11, wide=.075, boots=True, shoe=BOOT, strap=BOOT, hats=('fur', 'crown'), locks=SHORT)
PEOPLE = {
    'cossack': dict(COSSACK, age=.45, build=(.6, .15), skin=SKIN.format('middleage', 'male'), tall=1.79, legs=(44, 66, 122), arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, seed=21, hair=(70, 48, 32), beard=.55,
                    face=face(head__square=.4, nose__hump_incr=.4, cheek__bones_incr=.3)),
    'cossack2': dict(COSSACK, age=.25, build=(.45, -.1), skin=SKIN.format('young', 'male'), tall=1.83, legs=(140, 34, 38), belt=(48, 74, 126), arms=A.DOWN, palm={'L': (1, 0, .1), 'R': (1, 0, .1)}, grip={'L': .35, 'R': .35}, turn=.15, seed=22, hair=(52, 38, 28), beard=.25,
                     face=face(head__rectangular=.5, chin__prominent_incr=.3)),
    'priest': dict(MAN, age=.55, build=(.2, .3), skin=SKIN.format('middleage', 'male'), tall=1.77, cloth=plain(34, 33, 37), trim=(24, 23, 26), belt=(28, 27, 30), legs=(30, 29, 32), shoe=(26, 24, 24), strap=(26, 24, 24), hem=.05, foot=(.25, .27), folds=13, stole=True, hats=('skufia',), arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, nod=.08, seed=23, hair=(92, 78, 66), beard=1.5, locks=LOCKS,
                   face=face(head__oval=.4, cheek__volume_incr=.2)),
    'soldier': dict(MAN, age=.30, build=(.5, .0), skin=SKIN.format('young', 'male'), tall=1.80, cloth=((92, 98, 70), (74, 78, 54), (108, 108, 82)), trim=(84, 88, 62), belt=(62, 62, 44), legs=(88, 92, 66), hem=.455, folds=9, boots=True, wide=.034, shoe=(74, 62, 46), strap=(60, 50, 38), arms=A.DOWN, palm={'L': (1, 0, .1), 'R': (1, 0, .1)}, grip={'L': .3, 'R': .3}, nod=.24, seed=24, hair=(84, 64, 46), beard=.3, locks=dict(SHORT, long=.012),
                    face=face(head__rectangular=.4, nose__scale_vert_incr=.2)),
    'elder': dict(MAN, age=.90, build=(.0, .15), skin=SKIN.format('old', 'male'), tall=1.71, cloth=SHIRT, trim=(150, 30, 30), stitch=True, belt=(70, 56, 46), legs=(62, 60, 64), hem=.45, shoe=(48, 38, 32), strap=(40, 32, 28), arms=A.DOWN, palm={'L': (1, 0, .1), 'R': (1, 0, .1)}, grip={'L': .35, 'R': .35}, nod=.10, seed=25, hair=L.GREY, beard=.5, locks=dict(SHORT, recede=.016),
                  face=face(head__age_incr=.5, nose__hump_incr=.3)),
    'woman': dict(WOMAN, age=.40, build=(.0, .15), skin=SKIN.format('middleage', 'female'), tall=1.64, cloth=SHIRT, trim=(150, 30, 30), stitch=True, skirt=((118, 32, 40), (118, 32, 40), (92, 24, 34)), belt=(150, 40, 40), hem=.16, legs=(60, 48, 44), shoe=(96, 38, 32), strap=(80, 32, 28), arms=A.DOWN, palm={'L': (1, 0, .1), 'R': (1, 0, .1)}, grip={'L': .3, 'R': .3}, nod=.10, seed=26, hair=(104, 72, 46), knot=1.1,
                  face=face(head__oval=.4, eyes__scale_incr=.2)),
    'girl': dict(WOMAN, age=.05, build=(-.1, -.2), skin=SKIN.format('young', 'female'), tall=1.58, cloth=SHIRT, trim=(150, 30, 30), stitch=True, skirt=((40, 58, 96), (40, 58, 96), (150, 50, 46)), belt=(150, 40, 40), hem=.20, folds=11, legs=(196, 184, 170), shoe=(70, 44, 36), strap=(60, 38, 32), arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .15}, nod=.02, seed=27, hair=(150, 112, 70),
                 face=face(head__round=.3, eyes__scale_incr=.3)),
    'firefighter': dict(MAN, age=.40, build=(.6, .2), skin=SKIN.format('middleage', 'male'), tall=1.79, cloth=plain(44, 46, 58), trim=(222, 226, 120), stripes=True, wide=.034, belt=(36, 36, 40), legs=(42, 44, 56), hem=.44, boots=True, shoe=(30, 30, 32), strap=(30, 30, 32), hats=('helmet',), arms=A.DOWN, palm={'L': (1, 0, .1), 'R': (1, 0, .1)}, grip={'L': .5, 'R': .5}, nod=.16, seed=28, hair=(60, 48, 40), beard=.3, locks=dict(SHORT, long=.012),
                       face=face(head__square=.5, chin__width_incr=.3)),
}
A.PEOPLE = P0.PEOPLE = PEOPLE
plain_build = P0.build


def build(name, who):
    parts = plain_build(name, who)
    if who.get('skirt'):  # a skirt of another cloth than the shirt
        for p in parts:
            if p.get('name') == 'skirt':
                p['img'] = P0.pattern('plain', *who['skirt'])
                p['trim'] = np.array(who['skirt'][2], float)
    return parts


P0.build = build
if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
