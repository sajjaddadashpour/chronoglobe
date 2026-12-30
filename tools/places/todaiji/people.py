"""The people of Nara in 748 and 752: bodies from MakeHuman (CC0), dress cut and draped in Blender. Uses the processor only.

    python3.13 -m pip install bpy numpy pillow scipy
    python3.13 tools/places/todaiji/people.py [name ... | pack]      # writes people.glb, people-colour.webp, people-form.webp
    python3.13 tools/places/look.py todaiji out/ monk gigaku-red     # a quick look

The court of Nara dressed after the fashion of Tang China: men in a robe with a round collar and a black kerchief over the topknot, women in a skirt tied
high, a short jacket and a long shawl. So the cut comes from Chang'an's people.py. Since 719 robes in Japan had to close on the wearer's right, as here.
Monks wear a robe with a kesa over it, a mantle sewn from strips of cloth, that leaves the right shoulder free. The masks of the dancers are simple shapes
of ours, not copies of any mask. Every colour, face, build and pose is a guess, and nobody's portrait.
PEOPLE_WORK: folder for unfinished work. HUMAN_PACK: a copy of the body data, if it is already on this computer.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('PEOPLE_WORK', os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-todaiji'))
import numpy as np  # noqa: E402

_s = importlib.util.spec_from_file_location('changan_people', os.path.join(HERE, '..', 'changan', 'people.py'))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)
A = C.A
P0 = T = C.P0  # T: the name look.py asks for
P0.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'todaiji')
P0.WORK = A.WORK = os.environ['PEOPLE_WORK']
step, noise, tris, normals = P0.step, P0.smooth_noise, P0.tris, P0.normals
from skimage.measure import marching_cubes  # noqa: E402
from sculpt import Grid, chain, egg, join, mirror, moved  # noqa: E402
import fast_simplification  # noqa: E402


def kesa(parts, who):
    """The mantle: cloth in strips with raised seams, over the left shoulder and arm and under the right armpit."""
    out = []
    top = max(p['v'][:, 2].max() for p in parts if p.get('name') == 'sleeves')
    base, dark = np.array(who['kesa'], float), np.array(who.get('seam', np.array(who['kesa'], float) * .62), float)
    for p in list(parts):
        if p.get('name') not in ('skirt', 'sleeves'):
            continue
        v, t = (p['surf'][0], p['surf'][1]) if 'surf' in p else (p['v'], p['t'])
        v, t = np.asarray(v, float), np.asarray(t)
        if t.shape[1] == 4:
            t = tris(t)
        n = normals(v, t)
        line = top * .80 + (v[:, 1] + .165) * (.17 * top / .235)  # from the right armpit to the left side of the neck
        gap = line - v[:, 2]
        hem = v[:, 2] - who.get('low', .20) * top
        right = v[:, 1] < -.205  # the right arm stays free
        inside = (gap > 0) & (hem > 0) & ~right
        on = inside[t].all(1)
        if p.get('name') == 'skirt':  # only the outer side of the cloth
            c = v[t].mean(1)
            mid = np.array([np.median(v[:, 0]), 0])
            on &= ((n[t].mean(1)[:, :2] * (c[:, :2] - mid)).sum(1) > 0)
        used, f = np.unique(t[on], return_inverse=True)
        f = f.reshape(-1, 3)
        q, m = v[used], n[used]
        edge = np.minimum(gap[used], hem[used])
        fold = .004 * np.sin(q[:, 1] * 34 + q[:, 2] * 17 + 2 * noise(q, 5, 3))
        lift = .011 + fold * step(0, .06, edge) + .004 * step(.030, .018, edge)
        th = np.arctan2(q[:, 1], q[:, 0] - np.median(v[:, 0]))
        s, h = (th / .62 + .31 * (q[:, 1] > .24)) % 1, q[:, 2] / .27 + np.floor(th / .62) * .37
        seam = np.maximum(np.maximum(step(.036, .022, np.minimum(s, 1 - s)), step(.026, .016, np.minimum(h % 1, 1 - h % 1))), step(.036, .030, edge))
        lift = lift + .0015 * seam
        g = q + m * lift[:, None]
        rgb = base * (1 + .07 * noise(q, 12, 6))[:, None] * (1 - seam[:, None]) + dark * seam[:, None]
        k = len(g)
        e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
        key = np.sort(e, 1)
        u, first, count = np.unique(key[:, 0].astype(np.int64) * k + key[:, 1], return_index=True, return_counts=True)
        b = e[first[count == 1]]
        rim = np.concatenate([np.stack([b[:, 0], b[:, 0] + k, b[:, 1] + k], 1), np.stack([b[:, 0], b[:, 1] + k, b[:, 1]], 1)])
        out.append(dict(v=np.concatenate([g, q - m * .001]), t=np.concatenate([f, rim]), rgb=np.clip(np.concatenate([rgb, rgb * .8]), 0, 255), name='girdle'))
    return out


def mask(kind):
    """A mask that covers the whole head, worn in the masked play. Drawn for this walk: big plain features that read from far away."""
    G = Grid((-.20, -.17, -.22), (.30, .17, .24), .0042)
    M = mirror(G)
    head = egg(G, (-.01, 0, .02), (.135, .122, .178))
    jaw = egg(G, (.035, 0, -.085), (.088, .080, .082))
    d = join(head, jaw, .05)
    brow = chain(M, [(.112, .012, .066, .020), (.112, .052, .084, .021), (.070, .092, .062, .014)], k=.02)
    d = join(d, brow, .016)
    cheek = egg(M, (.092, .050, -.016), (.038, .034, .030))
    d = join(d, cheek, .02)
    nose = chain(G, [(.118, 0, .045, .016), (.150, 0, .010, .021), (.215, 0, -.010, .021), (.262, 0, .004, .015)], k=.02) if kind == 'red' else join(chain(G, [(.120, 0, .040, .016), (.152, 0, -.006, .026)], k=.02), egg(M, (.136, .024, -.012), (.022, .018, .015)), .012)
    d = join(d, nose, .012)
    d = np.maximum(d, -egg(M, (.128, .044, .038), (.030, .024, .0125)))  # the eyes are holes
    mouth = egg(G, (.122, 0, -.062), (.032, .042, .010 if kind == 'red' else .017))
    lips = np.abs(egg(G, (.118, 0, -.062), (.030, .050, .021 if kind == 'red' else .028))) - .006
    d = join(d, np.maximum(lips, .085 - G.x), .008)
    d = np.maximum(d, -mouth)
    ear = join(egg(M, (-.012, .120, .012), (.022, .012, .046)), egg(M, (-.006, .122, -.040), (.012, .009, .022)), .012)
    d = join(d, ear, .008)
    if kind == 'red':
        cap = np.maximum(np.abs(egg(G, (-.022, 0, .070), (.142, .129, .150))) - .006, .086 - G.z - .10 * G.x)
        crest = np.maximum(egg(G, (-.02, 0, .205), (.085, .012, .040)), -G.z)
        d = np.minimum(d, join(cap, crest, .01))
    else:
        knot = egg(G, (-.03, 0, .205), (.034, .034, .030))
        d = join(d, knot, .012)
    v, f, _, _ = marching_cubes(np.broadcast_to(d, G.shape).astype(np.float32), 0., spacing=(G.step,) * 3)
    v = v + np.array(G.lo)
    n = normals(v, f)
    if ((v - v.mean(0)) * n).sum() < 0:
        f = f[:, ::-1]
        n = -n
    v, f = fast_simplification.simplify(v.astype(np.float32), f.astype(np.int32), target_count=26000)
    x, y, z = v[:, 0], np.abs(v[:, 1]), v[:, 2]
    skin = np.array((176, 52, 34) if kind == 'red' else (206, 150, 104), float)
    rgb = np.tile(skin, (len(v), 1)) * (1 + .05 * noise(v, 40, 4) + .05 * noise(v, 9, 5))[:, None]

    def put(where, col):
        nonlocal rgb
        k = np.clip(where, 0, 1)[:, None]
        rgb = rgb * (1 - k) + np.array(col, float) * k
    front = step(.03, .06, x)
    put(step(.0145, .0105, np.abs(z - (.080 + .10 * (y - .03) * (y < .05) - .5 * np.maximum(0, y - .06)))) * step(.010, .016, y) * step(.105, .092, y) * front, (34, 28, 26))
    put(step(1.15, .95, np.hypot((y - .044) / .031, (z - .038) / .017)) * front, (240, 232, 214))
    put(step(.62, .45, np.hypot((y - .042) / .024, (z - .037) / .017)) * front, (30, 24, 22))
    put(step(1.05, .92, np.hypot(y / .052, (z + .062) / (.023 if kind == 'red' else .031))) * front, (196, 62, 48))
    put(step(.9, .75, np.hypot(y / .042, (z + .062) / (.012 if kind == 'red' else .018))) * front, (52, 24, 22))
    if kind == 'red':
        put(step(.082, .088, z + .10 * x), (52, 44, 70))
        put(step(.006, .003, np.abs(z + .10 * x - .094)), (214, 172, 82))
    else:
        line = .108 - .9 * np.maximum(0, .04 - x) * .6
        put(step(line, line + .008, z) * 1., (36, 30, 30))
        put(step(1.5, 1.1, np.hypot(y / .020, (z + .036) / .007)) * front * step(.004, .008, y), (40, 32, 30))
        streak = .5 + .5 * np.sin(v[:, 1] * 900 + 3 * noise(v, 50, 2))
        put(step(-.108, -.118, z) * step(.020, .05, x) * (.75 + .25 * streak), (44, 36, 34))
    return dict(v=v.astype(float), t=f, rgb=np.clip(rgb, 0, 255), name='cap')


def basket(at, heaped):
    """A round basket of split bamboo with earth in it, held before the chest."""
    a, h = np.meshgrid(np.linspace(-np.pi, np.pi, 72, endpoint=False), np.linspace(0, 1, 26))
    prof = np.interp(h, [0, .06, .55, .60, .66, .97, 1], [.02, .135, .185, .192, .178, .150, .02])
    z = np.interp(h, [0, .06, .55, .60, .66, .97, 1], [0, 0, .150, .156, .150, .125, .165 if heaped else .125])
    weave = .0022 * np.sin(a * 36) * np.where((h * 26).astype(int) % 2, 1, -1) * (h < .56)
    v = np.stack([np.cos(a) * (prof + weave), np.sin(a) * (prof + weave), z], 2).reshape(-1, 3)
    i = np.arange(72 * 25)
    e = i // 72 * 72 + (i + 1) % 72
    earth = (h > .62)[..., None]
    rgb = np.where(earth, np.array((134, 100, 70), float) * (1 + .12 * np.sin(a * 13 + h * 90))[..., None], np.array((186, 152, 96), float) * (1 + 110 * weave)[..., None]).reshape(-1, 3)
    return dict(v=v + at, t=tris(np.stack([i, e, e + 72, i + 72], 1)), rgb=rgb, name='carried')


def seated(parts, who):
    """Cut the figure at the hips, set it down, and lay the robe over crossed legs."""
    K = who['tall']
    cut, down, out = .47 * K, .47 * K - .13, []
    for p in parts:
        if p.get('name') == 'shoe':
            continue
        p, k = dict(p), 'surf' if 'surf' in p else 'v'
        if k == 'surf':
            for key in ('surf', 'sheet'):
                v, t, uv = p[key]
                on = v[t][..., 2].min(1) > cut
                p[key] = (v - [0, 0, down], t[on], np.asarray(uv)[on])
            if not len(p['surf'][1]):
                continue
        else:
            on = p['v'][p['t']][..., 2].min(1) > cut
            if not on.any():
                continue
            if not on.all():
                n = len(p['t'])
                for key in [key for key in p if key not in ('v', 't') and isinstance(p[key], np.ndarray) and len(p[key]) == n and n != len(p['v'])]:
                    p[key] = p[key][on]
                p['t'] = p['t'][on]
            p['v'] = p['v'] - [0, 0, down]
        out.append(p)
    a, t = np.meshgrid(np.linspace(-np.pi, np.pi, 180, endpoint=False), np.linspace(0, 1, 60))
    knee = np.exp(-((np.abs(a) - .95) / .42) ** 2)
    R = .27 + .13 * step(2.3, .9, np.abs(a)) + .15 * knee
    r = .10 + (R - .10) * t
    z = np.interp(t, [0, .30, .60, .88, .97, 1], [.36, .30, .205, .115, .045, .004]) * (1 - .12 * knee * (t > .5))
    q = np.stack([np.cos(a) * r - .015, np.sin(a) * r, z], 2).reshape(-1, 3)
    fold = np.sin(a * 13 + 2.5 * np.sin(a * 3) + t * 3) * step(.25, .8, t) + .6 * np.sin(a * 29 + t * 2) * step(.6, 1, t)
    q = q + np.stack([np.cos(a), np.sin(a), np.full_like(a, .6)], 2).reshape(-1, 3) * (.009 * fold).reshape(-1, 1)
    i = np.arange(180 * 59)
    e = i // 180 * 180 + (i + 1) % 180
    base, dark = np.array(who['kesa'], float), np.array(who.get('seam', np.array(who['kesa'], float) * .62), float)
    s, h = (a / .62) % 1, (t * 2.6 + np.floor(a / .62) * .37) % 1
    seam = np.maximum(np.maximum(step(.05, .03, np.minimum(s, 1 - s)), step(.04, .025, np.minimum(h, 1 - h))), step(.95, .97, t)).reshape(-1, 1)
    out.append(dict(v=q, t=tris(np.stack([i, e, e + 180, i + 180], 1)), rgb=np.clip((base * (1 + .06 * noise(q, 12, 6))[:, None]) * (1 - seam) + dark * seam, 0, 255), name='girdle'))
    return out


def build(name, who):
    parts = C.build(name, who)
    if who.get('kesa'):
        for b in [b for b in parts if b.get('name') == 'girdle']:  # the tie lies over the mantle
            c = b['v'].mean(0) * [1, 1, 0]
            b['v'] = (b['v'] - c) * [1.085, 1.085, 1] + c
        parts += kesa(parts, who)
    if who.get('sit'):
        parts = seated(parts, who)
    if who.get('mask'):
        heads = [p for p in parts if p.get('name') in ('hair', 'cap', 'head', 'eyes', 'brow') or (p.get('name') is None and 'v' in p and p['v'][:, 2].min() > who['tall'] * .84)]
        h = next(p for p in heads if p.get('name') == 'head')['v']
        c = np.array([h[h[:, 2] > h[:, 2].max() - .10][:, 0].mean(), 0, h[:, 2].max() - .135])
        m = mask(who['mask'])
        s = np.sin(who.get('nod', 0) * .5), np.cos(who.get('nod', 0) * .5)
        v = m['v'] * 1.06
        m['v'] = np.stack([v[:, 0] * s[1] + v[:, 2] * s[0], v[:, 1], v[:, 2] * s[1] - v[:, 0] * s[0]], 1) + c
        parts = [p for p in parts if not any(p is q for q in heads)] + [m]
    if who.get('basket'):
        hands = next(p for p in parts if p.get('name') == 'hands')['v']
        parts.append(basket([hands[:, 0].max() - .055, 0, hands[:, 2].mean() - .055], True))
    return parts


MAN, WOMAN, HOLDER, FOLDER, TALKER, CHOP, FIST, BEAT, STAFF, DANCE = C.MAN, C.WOMAN, C.HOLDER, C.FOLDER, C.TALKER, C.CHOP, C.FIST, C.BEAT, C.STAFF, C.DANCE
YM, MM, OM, YW, MW = C.YM, C.MM, C.OM, C.YW, C.MW
face, HEMP, CREAM = C.face, C.HEMP, C.CREAM
MONK = dict(MAN, crossed=1, hat=None, hair=(196, 158, 134), brow=(40, 34, 32), hem=.10, plates=False, boots=False, shoe=(96, 78, 58), locks=dict(long=.003, curl=0, trim=.045, nape=-.070), trim=(226, 216, 196))
WORK = dict(MAN, hat='jin', plates=False, boots=False, hem=.42, step=.05, shoe=(120, 98, 66), tan=(.70, .55, .44), belt=(150, 128, 92))
CORD = dict(arms={'L': ((.10, .12, -.22), (.35, .16, 1.04)), 'R': ((.10, -.12, -.22), (.33, -.12, 1.02))}, palm=A.CUP, grip={'L': .85, 'R': .85})
ROPE_ = dict(arms={'L': ((.16, .10, .06), (.30, .13, 1.62)), 'R': ((.16, -.10, .02), (.32, -.13, 1.50))}, palm=FIST, grip={'L': .92, 'R': .92})
DANCE2 = {'L': ((.10, .20, -.18), (.30, .34, 1.12)), 'R': ((.02, -.26, -.06), (.16, -.50, 1.50))}
PEOPLE = {
    'monk': dict(MONK, **FOLDER, age=.55, build=(-.1, .2), skin=MM, tall=1.65, cloth=(206, 190, 158), kesa=(150, 92, 44), belt=(150, 92, 44), seed=31, face=face(head__round=.4)),
    'monk-young': dict(MONK, **CORD, age=.10, build=(-.2, -.2), skin=YM, tall=1.62, cloth=(212, 200, 172), kesa=(128, 96, 66), belt=(128, 96, 66), seed=32, nod=.10, turn=.10, face=face(head__oval=.4)),
    'monk-old': dict(MONK, **HOLDER, carry='scroll', age=.95, build=(-.3, -.2), skin=OM, tall=1.58, cloth=(196, 176, 150), kesa=(96, 52, 78), seam=(186, 152, 88), belt=(96, 52, 78), brow=(150, 146, 140), seed=36, nod=.16, face=face(cheek__volume_decr=.6, head__age_incr=.6)),
    'monk-cord': dict(MONK, **CORD, age=.42, build=(.1, .1), skin=MM, tall=1.68, cloth=(190, 176, 150), kesa=(172, 116, 52), belt=(172, 116, 52), seed=38, nod=.06, face=face(head__square=.3)),
    'monk-seat': dict(MONK, **FOLDER, sit=1, age=.38, build=(.0, .1), skin=MM, tall=1.66, cloth=(200, 186, 156), kesa=(142, 84, 40), seed=52, nod=.10, face=face(head__oval=.3)),
    'monk-seat-young': dict(MONK, **FOLDER, sit=1, age=.12, build=(-.2, -.1), skin=YM, tall=1.62, cloth=(212, 200, 172), kesa=(124, 94, 66), seed=53, nod=.04, face=face(head__round=.5)),
    'monk-seat-old': dict(MONK, **HOLDER, carry='scroll', sit=1, age=.90, build=(-.2, .1), skin=OM, tall=1.60, cloth=(196, 176, 150), kesa=(150, 48, 40), seam=(196, 160, 90), brow=(150, 146, 140), seed=54, nod=.18, face=face(head__age_incr=.6)),
    'official': dict(MAN, **FOLDER, age=.62, build=(.0, .45), skin=MM, tall=1.67, cloth=(74, 100, 74), seed=3, hem=.085, face=face(cheek__volume_incr=.4, head__square=.3)),
    'official-cord': dict(MAN, **CORD, age=.40, build=(-.1, .1), skin=MM, tall=1.68, cloth=(150, 48, 40), seed=4, hem=.085, beard=.7, nod=.08, face=face(head__oval=.4)),
    'lady': dict(WOMAN, high=1.35, **FOLDER, shawl=(226, 206, 160), age=.20, build=(-.1, .0), tall=1.56, cloth=(172, 72, 62), stripe=(232, 214, 176), blouse=(110, 140, 120), trim=(200, 160, 90), seed=15, bloom=((240, 232, 212), (170, 66, 54)), sprigs=((226, 226, 204), (196, 150, 80), .34), wears=(236, 190, 196), comb_=1, face=face(head__round=.4, cheek__volume_incr=.3)),
    'lady-cord': dict(WOMAN, high=1.30, **CORD, age=.45, build=(.0, .2), skin=MW, tall=1.55, cloth=(84, 104, 138), stripe=(206, 214, 214), blouse=(196, 120, 96), trim=(226, 206, 160), seed=16, sprigs=((236, 214, 160), (142, 70, 46), .36), wears=(222, 120, 132), nod=.06, face=face(head__oval=.3)),
    'guard': dict(MAN, carry='staff', arms=STAFF, palm={'L': (1, 0, .1), 'R': (0, 1, 0)}, grip={'L': .35, 'R': .92}, age=.35, build=(.5, .0), tall=1.72, cloth=(70, 84, 104), seed=11, hem=.32, face=face(head__rectangular=.5, chin__width_incr=.3)),
    'drummer': dict(MAN, carry='mallet', arms=BEAT, palm=FIST, grip={'L': .5, 'R': .92}, age=.20, build=(.65, -.2), tall=1.68, cloth=(152, 56, 44), seed=13, hem=.36, step=.08, tan=(.74, .59, .48), face=face(cheek__bones_incr=.4)),
    'piper': dict(MAN, carry='pipe', arms={'L': ((.10, .13, -.22), (.215, .035, 1.345)), 'R': ((.10, -.13, -.24), (.255, -.030, 1.265))}, palm={'L': (-1, 0, .3), 'R': (-1, 0, .3)}, grip={'L': .62, 'R': .62}, age=.30, build=(-.1, .15), tall=1.66, cloth=(184, 132, 62), weave='rosette', ca=(206, 160, 92), cb=(164, 110, 50), hem=.09, seed=39, nod=.06),
    'gigaku-red': dict(MAN, mask='red', arms=DANCE, palm={'L': (0, 0, -1), 'R': (0, 0, -1)}, grip={'L': .2, 'R': .2}, age=.3, build=(.3, .1), tall=1.70, cloth=(58, 106, 96), weave='rosette', ca=(214, 170, 84), cb=(46, 86, 80), hem=.20, step=.12, seed=41, turn=.2),
    'gigaku-beard': dict(MAN, mask='beard', arms=DANCE2, palm={'L': (0, 0, -1), 'R': (0, 0, -1)}, grip={'L': .2, 'R': .2}, age=.3, build=(.3, .3), tall=1.68, cloth=(178, 66, 40), weave='rosette', ca=(232, 190, 104), cb=(150, 48, 34), hem=.20, step=.10, seed=43, turn=-.15),
    'porter': dict(WORK, **HOLDER, basket=1, age=.12, build=(.6, -.35), tall=1.62, cloth=HEMP, seed=9, legs=(150, 134, 106), nod=.10, face=face(head__square=.4)),
    'porter-woman': dict(WOMAN, **HOLDER, basket=1, age=.40, build=(.3, .0), skin=MW, tall=1.52, cloth=(140, 122, 92), blouse=(190, 170, 134), trim=(110, 90, 66), seed=22, high=.90, tan=(.78, .62, .51), nod=.08),
    'treader': dict(WORK, **ROPE_, age=.25, build=(.6, -.45), tall=1.64, cloth=(166, 146, 112), seed=45, step=.10, legs=(120, 104, 80), tan=(.66, .51, .41), face=face(cheek__bones_incr=.4)),
    'carpenter': dict(WORK, carry='axe', arms=CHOP, palm=FIST, grip={'L': .3, 'R': .92}, nod=.18, age=.50, build=(.5, -.1), skin=MM, tall=1.63, cloth=(150, 140, 118), seed=33, hem=.44, step=.06, legs=(132, 118, 94), face=face(cheek__bones_incr=.4)),
    'founder': dict(WORK, **TALKER, age=.70, build=(.3, .1), skin=OM, tall=1.62, cloth=(120, 100, 78), seed=47, beard=.8, hair=(120, 114, 108), legs=(104, 92, 74), turn=.10, face=face(head__age_incr=.4)),
    'monk-now': dict(MONK, **FOLDER, age=.48, build=(.0, .2), skin=MM, tall=1.72, cloth=(40, 38, 42), kesa=(164, 128, 66), belt=(164, 128, 66), trim=(236, 232, 222), seed=51, shoe=(232, 228, 218), face=face(head__oval=.3)),
}
C.PEOPLE = A.PEOPLE = P0.PEOPLE = PEOPLE
pose, head_of = A.pose, A.head_of
P0.build, P0.pose = build, pose

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
