"""The people of Nakht's house: bodies from MakeHuman (CC0), linen cut and draped in Blender. Uses the processor only.

    blender -b --factory-startup -t 6 --python people.py -- [name ... | pack]    # writes people.glb, people-colour.webp, people-form.webp

Cloth: plain linen, wrapped and layered, because Barry Kemp concludes from the thousands of textile pieces found at the
Workmen's Village that relying on paintings misleads, and that people probably looked more swathed in plain linen.
Hair: narrow three-strand braids and very curly to straight hair, as found in the South Tombs Cemetery (Jolanda Bos).
Guesses: the cut of each garment, heights, skin, men's cropped hair, and what they carry. Faces are nobody's portrait.
Posing, the sheet cut and the carried pots were first written for the Teotihuacan model.
PEOPLE_WORK: folder for unfinished work. HUMAN_PACK: a copy of the body data, if it is already on this computer.
"""
import os
import sys

import numpy as np
from scipy.interpolate import PchipInterpolator

HERE = os.path.dirname(os.path.abspath(__file__))
for p in ('..', os.path.join('..', 'persepolis')):
    sys.path.insert(0, os.path.join(HERE, p))
import body  # noqa: E402
if os.environ.get('HUMAN_PACK'):
    body.STORE = os.environ['HUMAN_PACK']
import people as P0  # noqa: E402  the shared cutting, draping and picture tools, written for Persepolis
from body import Body, face_image, turn  # noqa: E402
from drape import fall  # noqa: E402
from people import belt, curl, normals, poncho, refine, rod, shell, skirt, smooth_noise, step, thick, tris  # noqa: E402

P0.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'amarna')
WORK = P0.WORK
P0.LOW.update(body=3400, top=2000, shawl=1500, skirt=1700, head=2400, hands=1300, hair=1500)
P0.FINE.update(body=1.0, head=2.3, hair=1.7)
INNER = 13380  # points of the body itself; the rest are helpers


def make_body(who):
    sex, old, dark = who['sex'], who['age'], who['mix']
    avg = f'{sex}-young-averagemuscle-averageweight'
    s = {f'macrodetails/universal-{avg}': 1, f'macrodetails/proportions/{avg}-idealproportions': .3, **who.get('face', {})}
    for kin, k in (('african', dark), ('caucasian', 1 - dark)):
        s[f'macrodetails/{kin}-{sex}-young'], s[f'macrodetails/{kin}-{sex}-old'] = k * (1 - old), k * old
    b = Body(s)
    b.v *= who['tall'] / b.v[np.unique(b.faces), 2].max()
    b.head = np.array([b.v[b.meta['joints'][k['head']]].mean(0) for k in b.meta['bones']])
    return b


def pose(b0, who, t):
    b, k = P0.copy(b0), b0.at('neck01')[2] / 1.46
    for s, q in (('L', 1), ('R', -1)):
        a = b.at('foot.' + s)
        b.aim('upperleg01.' + s, 'foot.' + s, [a[0] * .5 + who.get('step', 0) * q, q * .085, a[2]])
        b.rotate('foot.' + s, turn([0, 0, 1], -.08 * q))
        up, hand = who['arms'][s]
        sh, k1 = b.at('upperarm01.' + s), min(1, t * 1.35)
        b.aim('upperarm01.' + s, 'lowerarm01.' + s, sh + np.array([.02, q * .30, 0]) * (1 - k1) + np.array(up, float) * k1 + np.array([0, q * .12 * np.sin(k1 * np.pi), 0]))
        el = b.at('lowerarm01.' + s)
        b.aim('lowerarm01.' + s, 'wrist.' + s, el + np.array([.02, q * .25, 0]) * (1 - t) + (np.array(hand, float) * [1, 1, k] - el) * t + np.array([.10, q * .05, 0]) * np.sin(t * np.pi))
        if t > 0:
            f = b.at('finger3-1.' + s) - b.at('wrist.' + s)
            f /= np.linalg.norm(f)
            w = b.at('finger2-1.' + s) - b.at('finger5-1.' + s)
            w -= f * (w @ f)
            g = np.array(who['palm'][s], float)
            g -= f * (g @ f)
            a = np.arctan2(np.cross(w, g) @ f, w @ g)
            b.rotate('lowerarm02.' + s, turn(f, a * .5 * t))
            b.rotate('wrist.' + s, turn(f, a * .5 * t))
            curl(b, s, who['grip'][s] * t, who['grip'][s])
    b.rotate('neck02', turn([0, 0, 1], who.get('turn', 0) * t))
    b.rotate('neck03', turn([0, 1, 0], who.get('nod', 0) * t))
    return b


def cloth_sheet(inside, top, neck, sewn=None, d=.02, reach=1.3):
    """A cloth with a hole for the head, laid over the shoulders. inside(y, s): what is cloth; sewn(y, s): where front meets back."""
    n = int(round(reach / d))
    idx, v, flat = {}, [], []
    for j in range(-n, n + 1):
        for i in range(-n, n + 1):
            y, s = i * d, j * d
            if not inside(y, s) or (y / neck[0]) ** 2 + ((s - neck[2]) / neck[1]) ** 2 < 1:
                continue
            a, r = abs(s), .13
            m = min(a / r, 1) * np.pi / 2
            idx[i, j] = len(v)
            v.append((np.sign(s) * (r * np.sin(m) + .03 * (a > r)) * 1.25 + .012, y, top - (r - r * np.cos(m)) * .6 - max(0, a - r) - .09 * max(0, abs(y) - .12) / .6))
            flat.append((y, s))
    f = [(idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]) for i, j in idx if all(k in idx for k in ((i + 1, j), (i, j + 1), (i + 1, j + 1)))]
    sew = [(k, idx[i, -j]) for (i, j), k in idx.items() if j < 0 and (i, -j) in idx and sewn and sewn(abs(i * d), abs(j * d)) and ((i - 1, j) not in idx or (i + 1, j) not in idx)]
    return np.array(v), np.array(f), sew, np.array(flat)


def linen(ground, coarse=84):
    """Plain weave with thick and thin threads."""
    n = 512
    y, x = np.mgrid[0:n, 0:n]
    rng = np.random.default_rng(7)
    slub = np.repeat(rng.normal(0, 1, (n, 1)), n, 1) + np.repeat(rng.normal(0, 1, (1, n)), n, 0)
    return np.clip(np.tile(np.array(ground, float), (n, n, 1)) * (1 + .05 * np.sin(2 * np.pi * x * coarse / n) * np.sin(2 * np.pi * y * coarse / n) + .024 * slub)[..., None], 0, 255)


def head(b, B, P, who):
    """Skin of the head, with cropped hair raised out of the scalp or braids hung over it."""
    f, fuv, v0 = b.faces, b.fuv, B.v
    k = who['tall'] / 1.7356
    E = (B.head[B.names.index('eye.L')] + B.head[B.names.index('eye.R')]) / 2
    keep = (v0[f, 2].min(1) > E[2] - .26 * k) & (np.abs(v0[f, 1]).max(1) < .17) & (f < INNER).all(1)
    hv, ht, huv = refine(P, f[keep], b.uv[fuv[keep]], 3)
    rv, _, _ = refine(v0, f[keep], b.uv[fuv[keep]], 3)
    q = (rv - E) / k  # from between the eyes: x forward, z up
    x, y, z = q[:, 0], np.abs(q[:, 1]), q[:, 2]
    N = normals(hv, ht)
    line = .052 + .010 * np.cos(y * 40) - np.maximum(0, .035 - x) * 1.55
    back = step(-.045, -.062, x)
    hair = step(-.004, .006, z - np.where(x > -.045, np.maximum(line, -.005 + .02 * (x > -.03)), np.interp(x, [-.105, -.062], [-.066, .004]))) * (1 - (1 - step(.0, .01, z - line)) * (1 - back))
    hair *= 1 - np.exp(-(((x + .073) / .030) ** 2 + ((z + .014) / .038) ** 2) ** 3) * step(.056, .064, y)  # not on the ear
    tight = .5 + .5 * np.tanh(1.6 * smooth_noise(q, 130, 3))  # short, tightly curled
    fine = smooth_noise(q * [1, 1, .25], 170, 5)
    hv = hv + N * (hair * (.0025 + .0028 * tight))[:, None]
    arch = .0175 + .0065 * np.sin(np.clip((y - .008) / .046, 0, 1) * np.pi) - .10 * np.maximum(0, y - .036)
    brow = np.exp(-((z - arch) / .0036) ** 2) * step(.006, .012, y) * step(.056, .046, y) * step(-.02, .0, x)
    dark = np.array(who['hair'], float)
    parts = [dict(v=hv, t=ht, uv=huv, img=None, over=(np.maximum(hair * (.80 + .2 * tight), .75 * brow), dark * (.80 + .30 * tight + .06 * fine)[:, None]), name='head')]
    if who.get('braids'):
        n, m, long, count = 900, 230, who['braids'], 62
        A, H = np.meshgrid(np.linspace(-np.pi, np.pi, n, endpoint=False), np.linspace(0, 1, m), indexing='xy')
        aside = step(.80, 1.12, np.abs(A))  # open in front of the face, from temple to temple
        ends = .014 * np.sin(np.round((A + np.pi) * count / 2 / np.pi) * 12.9898)
        low = (.052 + .006 * np.cos(A * 3)) * (1 - aside) + (-long + ends) * aside
        zv = low + (.142 - low) * H
        dome = np.sqrt(np.clip(1 - (np.maximum(0, zv - .03) / .1125) ** 2.3, 0, 1))
        fall_ = np.maximum(0, .02 - zv)  # below the ears the braids hang a little outwards, over the shoulders
        rx, ry = .1190 * dome + .10 * fall_ * (np.cos(A) < 0), .0965 * dome + .006 * aside + .16 * fall_
        phase = (A * count / 2 / np.pi) % 1 - .5
        roundness = np.sqrt(np.clip(1 - (phase * 1.9) ** 2, 0, 1))
        plait = np.abs(np.sin(zv * 300 + np.sign(phase) * phase * 7))  # the crossing strands
        crown = step(.998, .90, H)
        part = np.exp(-(np.sin(A) * ry / .0045) ** 2) * (np.cos(A) > 0) * step(.055, .075, zv)  # a parting in the middle
        r = (.0052 * roundness + .0016 * plait * roundness) * crown - .004 * part
        v = np.stack([np.cos(A) * (rx + r) - .064 - .010 * aside, np.sin(A) * (ry + r), zv + r * .4 * (dome < .6)], 2).reshape(-1, 3)
        i = np.arange(n * (m - 1))
        e = i // n * n + (i + 1) % n
        rgb = dark * (.42 + .62 * roundness * (.6 + .4 * plait)).reshape(-1, 1)
        rgb = rgb * (1 + .12 * np.sin(np.round((A + np.pi) * count / 2 / np.pi) * 78.233)).reshape(-1, 1)
        parts.append(dict(v=P0.follow_head(b, B, v * k + E), t=tris(np.stack([i, e, e + n, i + n], 1)), rgb=rgb, name='hair'))
    return parts, E, k


def turned(profile, at, rgb):
    p = np.array(profile, float)
    s = np.arange(len(p))
    fine = np.linspace(0, len(p) - 1, len(p) * 5)
    v, f = shell(np.stack([np.maximum(PchipInterpolator(s, p[:, 0])(fine), .001), PchipInterpolator(s, p[:, 1])(fine)], 1), 72)
    return dict(v=v + at, t=tris(f), rgb=np.array(rgb, float) * (1 + .06 * np.sin(v[:, 2] * 210)[:, None] * [1, 1, 1]), name='carried')


JAR = [(.001, 0), (.045, .01), (.095, .07), (.112, .15), (.085, .24), (.050, .28), (.052, .33), (.066, .345), (.060, .348), (.040, .33), (.001, .29)][::-1]
TRAY = [(.001, .010), (.15, .014), (.185, .040), (.193, .038), (.160, .003), (.001, 0)]


def build(name, who):
    B = make_body(who)
    K = B.at('neck01')[2]
    steps = [pose(B, who, i / 8) for i in range(9)]
    pts, faces = [s.posed() for s in steps], B.faces
    end, P = steps[-1], pts[-1]
    core = (faces < INNER).all(1)
    z0, parts = B.v[:, 2], []

    def cloth(key, *a, **kw):
        path = os.path.join(WORK, f'{name}-{key}.npy')
        if os.path.exists(path) and not os.environ.get('PEOPLE_FRESH'):
            return np.load(path)
        os.makedirs(WORK, exist_ok=True)
        r = fall(*a, log=f'{name} {key}', **kw)
        np.save(path, r)
        return r

    def garment(key, out, f, flat, colour, hem):
        shade = np.array(colour, float) * .90  # a fringed or doubled edge, of the same linen
        parts.append(dict(kind='cloth', surf=thick(out, f, flat), sheet=thick(out, f, flat, 0), img=linen(colour), name=key, hem=hem, trim=shade))

    # ---------- dress ----------
    zb, white = K * .70, who['linen']
    ring = B.v[np.unique(faces[core])]  # the waist as this body has it
    ring = ring[(np.abs(ring[:, 2] - zb) < .035) & (np.abs(ring[:, 1]) < .24)]
    w = (max(ring[:, 0].max() - .008, .008 - ring[:, 0].min()) + .006, ring[:, 1].max() + .006)
    if who['dress'] == 'sheet':  # two widths sewn at the sides, to the ankles
        long, wide = who['long'], .35
        v, f, sew, flat = cloth_sheet(lambda y, s: abs(y) <= wide and abs(s) <= long, K + .062, (.080, .088, .020), lambda y, s: y > wide - .03 and s > .25)
        garment('top', cloth('sheet', pts, faces, v, f, sew, frames=150, move=60, pull=7, bend=.08, mass=.5, stiff=10, friction=8), f, flat, white, lambda q: step(long - .030, long - .026, np.abs(q[..., 1])))
        if who.get('shawl'):
            v, f, sew, flat = cloth_sheet(lambda y, s: abs(y) <= .50 and -.40 <= s <= .46, K + .080, (.084, .094, .024))
            garment('shawl', cloth('shawl', pts, faces, v, f, frames=190, move=60, bend=.03, mass=.6, stiff=11, friction=5, gap=.017), f, flat, who['shawl'], lambda q: step(.475, .479, np.abs(q[..., 0])))
    else:
        if who['dress'] == 'tunic':  # a bag tunic, gathered under the sash
            v, f, sew, pin, flat, n = poncho(K + .06, who.get('wide', .52), .25, .32, .66, .555, zb + .005, w, neck=(.074, .082, .018))
            garment('top', cloth('top', pts, faces, v, f, sew, pins=pin, frames=130, move=60, pull=8, bend=.06, mass=.5, stiff=10, friction=8)[:n], f, flat, white, lambda q: step(who.get('wide', .52) - .03, who.get('wide', .52) - .025, np.abs(q[..., 0])))
        low = who['low'] * K
        v, f, pin, flat = skirt(zb + .015, low, (w[0], w[1] - .002), who.get('foot', (.185, .210)), who.get('folds', 9), .017, seed=who['seed'])
        t = zb + .015 - low
        garment('skirt', cloth('skirt', [P, P], faces[np.abs(B.v[faces, 1]).max(1) < .24], v, f, pins=pin, frames=70, move=2, bend=.10, mass=.5, stiff=12, friction=4), f, flat, who.get('kilt', white), lambda q, t=t: step(t - .028, t - .024, q[..., 1]))
        v, t2 = belt(zb + .004, (w[0] + .007, w[1] + .005), .062)
        parts.append(dict(v=v, t=t2, rgb=np.array(white, float) * (.93 + .05 * np.sin(v[:, 2] * 420))[:, None], name='belt'))
        for off, long in ((.035, .34), (.075, .29)):  # the two ends of the sash, hanging in front
            u, h = np.meshgrid(np.linspace(-1, 1, 13), np.linspace(0, 1, 40))
            wide = .022 + .016 * h
            y = off + u * wide
            front = w[0] + .020 + .012 * h + .030 * np.sin(np.minimum(h * 1.4, 1) * np.pi / 2) + .004 * np.sin(u * 6 + h * 4)
            v = np.stack([front - 1.1 * y ** 2 + .008, y, zb - h * long], 2).reshape(-1, 3)
            i = (np.arange(12) + np.arange(39)[:, None] * 13).ravel()
            f = np.stack([i, i + 13, i + 14, i + 1], 1)
            rgb = np.array(white, float) * (.95 + .05 * np.sin(u.ravel() * 9))[:, None]
            parts.append(dict(v=np.concatenate([v, v - [.003, 0, 0]]), t=np.concatenate([tris(f), tris(f[:, ::-1]) + len(v)]), rgb=np.concatenate([rgb, rgb]), name='end'))
    up = z0[faces]
    far = np.abs(B.v[faces, 1]).min(1)
    if who['dress'] == 'kilt':
        bare = (up.min(1) > zb - .05) | (up.max(1) < K * .62)
    else:
        bare = (far > .17) & (up.min(1) > K * .75) | (up.max(1) < .55) | (up.min(1) > K * .84)

    # ---------- skin ----------
    skin = np.clip(np.asarray(face_image(who['skin']).convert('RGB')).astype(float) * np.array(who['tan']), 0, 255)
    wrist = np.minimum(*(np.linalg.norm(B.v - B.head[B.names.index('wrist.' + s)], axis=1) for s in 'LR'))
    ez = (B.head[B.names.index('eye.L')][2] + B.head[B.names.index('eye.R')][2]) / 2
    m = core & bare & ~((up.min(1) >= ez - .215 * who['tall'] / 1.7356) & (np.abs(B.v[faces, 1]).max(1) < .15))
    m &= ~((far > .33) & (wrist[faces].max(1) < .22))
    bv, bt, buv = refine(P, faces[m], B.uv[B.fuv[m]], 2)
    parts.append(dict(v=bv, t=bt, uv=buv, img=skin, name='body'))
    m = (far > .30) & (wrist[faces].max(1) < .27) & core
    hv, ht, huv = refine(P, faces[m], B.uv[B.fuv[m]], 1)
    parts.append(dict(v=hv, t=ht, uv=huv, img=skin, name='hands'))
    top, E, k = head(end, B, P, who)
    top[0]['img'] = skin
    parts += top
    ev, ef, efu, euv, ref, _ = B.worn('eyes_high-poly')
    ball = ~((euv[efu][..., 0].mean(1) > .86) & (euv[efu][..., 1].mean(1) < .14))
    ef, efu = ef[ball], efu[ball]
    ev = end.follow(ev * who['tall'] / (B.raw[np.unique(faces), 1].max() - B.low) / .1, ref)
    parts.append(dict(v=ev, t=tris(ef), uv=np.concatenate([euv[efu][:, [0, 1, 2]], euv[efu][:, [0, 2, 3]]]), img=np.asarray(face_image('eyes_darkbrown.png').convert('RGB')).astype(float), name='eyes'))

    # ---------- what is carried ----------
    mid = (end.at('finger3-2.L') + end.at('finger3-2.R')) / 2
    if who.get('carry') == 'jar':
        parts.append(turned(JAR, mid + [.045, 0, -.13], (172, 112, 74)))
    elif who.get('carry') == 'bread':
        at = mid + [.05, 0, .004]
        parts.append(turned(TRAY, at, (176, 138, 82)))
        for i, (x, y, a) in enumerate(((-.07, -.07, .3), (.07, -.06, 1.4), (-.01, .08, 2.2), (.085, .06, .9), (-.09, .04, 1.9))):
            v, f = shell([(.001, .036), (.030, .032), (.050, .018), (.046, .004), (.001, 0)], 40, lambda q: .03 * np.sin(q * 3 + i))
            v = v * [1.25, .95, 1]
            v = np.stack([v[:, 0] * np.cos(a) - v[:, 1] * np.sin(a), v[:, 0] * np.sin(a) + v[:, 1] * np.cos(a), v[:, 2]], 1) + at + [x, y, .015]
            parts.append(dict(v=v, t=tris(f), rgb=np.array((184, 132, 74), float) * (1 + .10 * smooth_noise(v, 30, i))[:, None], name='carried'))
    elif who.get('carry') == 'staff':
        s = 'R'
        g = (end.at('finger3-2.' + s) + end.at('finger3-3.' + s) + end.at('wrist.' + s) * .6 + end.at('finger2-2.' + s) * .8 + end.at('finger1-3.' + s) * .6) / 4
        v, t = rod((g[0], g[1], .004), (g[0], g[1], 1.42), .013, .011)
        parts.append(dict(v=v, t=t, rgb=np.full((len(v), 3), (112, 78, 48), float), name='carried'))
    drop = P[np.unique(faces[core]), 2].min()
    for p in parts:  # stand on the ground
        for key in ('surf', 'sheet'):
            if key in p:
                p[key] = (p[key][0] - [0, 0, drop], *p[key][1:])
        if 'v' in p:
            p['v'] = p['v'] - [0, 0, drop]
    return parts


DOWN = {'L': ((-.02, .07, -.28), (.09, .225, .86)), 'R': ((-.02, -.07, -.28), (.09, -.225, .86))}
HOLD = {'L': ((.02, .085, -.27), (.255, .110, 1.08)), 'R': ((.02, -.085, -.27), (.255, -.110, 1.08))}
WIDE = {'L': ((.02, .10, -.27), (.270, .165, 1.06)), 'R': ((.02, -.10, -.27), (.270, -.165, 1.06))}
TALK = {'L': DOWN['L'], 'R': ((.05, -.10, -.25), (.30, -.16, 1.16))}
LEAN = {'L': DOWN['L'], 'R': ((.03, -.13, -.24), (.31, -.17, 1.12))}
CUP, FLAT, OPEN = {'L': (0, 1, .5), 'R': (0, -1, .5)}, {'L': (1, 0, .1), 'R': (1, 0, .1)}, {'L': (1, 0, .1), 'R': (.3, .4, 1)}
BASE = dict(hair=(34, 27, 24), grip={'L': .3, 'R': .3}, palm=FLAT, seed=1, age=.3, mix=.45, tan=(.80, .66, .55), linen=(232, 224, 204))
SKIN = 'skin_{}_caucasian_{}.jpg'
PEOPLE = {
    'master': dict(BASE, sex='male', skin=SKIN.format('middleage', 'male'), tall=1.66, age=.5, dress='tunic', low=.16, foot=(.20, .22), folds=13, linen=(240, 234, 218), braids=.105, arms=TALK, palm=OPEN, grip={'L': .3, 'R': .12}, turn=.12, seed=3, face={'nose/nose-hump-incr': .3, 'head/head-oval': .5}),
    'lady': dict(BASE, sex='female', skin=SKIN.format('middleage', 'female'), tall=1.55, age=.35, dress='sheet', long=1.24, shawl=(238, 230, 210), linen=(242, 236, 222), braids=.165, arms=TALK, palm=OPEN, grip={'L': .3, 'R': .12}, turn=-.15, tan=(.84, .70, .58), face={'head/head-oval': .6}),
    'steward': dict(BASE, sex='male', skin=SKIN.format('young', 'male'), tall=1.64, dress='tunic', wide=.44, low=.29, arms=DOWN, seed=6, mix=.6, tan=(.70, .56, .46), face={'head/head-rectangular': .3}),
    'gardener': dict(BASE, sex='male', skin=SKIN.format('young', 'male'), tall=1.62, dress='kilt', low=.42, folds=7, linen=(216, 203, 174), arms=HOLD, palm=CUP, grip={'L': .35, 'R': .35}, carry='jar', step=.05, seed=9, mix=.55, tan=(.62, .48, .38)),
    'baker': dict(BASE, sex='female', skin=SKIN.format('young', 'female'), tall=1.53, dress='sheet', long=1.12, linen=(222, 211, 184), braids=.125, arms=WIDE, palm=CUP, grip={'L': .2, 'R': .2}, carry='bread', nod=.10, mix=.6, tan=(.72, .57, .46), face={'head/head-round': .4}),
    'doorman': dict(BASE, sex='male', skin=SKIN.format('old', 'male'), tall=1.61, age=.8, hair=(120, 114, 108), dress='kilt', low=.26, folds=10, linen=(226, 216, 192), arms=LEAN, grip={'L': .3, 'R': .75}, palm=FLAT, carry='staff', seed=12, tan=(.68, .54, .44)),
}
P0.PEOPLE, P0.build = PEOPLE, build

if __name__ == '__main__':
    P0.main(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
