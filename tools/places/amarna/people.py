"""The people of Nakht's house: bodies from MakeHuman (CC0), linen cut and draped in Blender, hair of hair.py.

    python3.13 -m pip install bpy numpy pillow scipy
    python3.13 tools/places/amarna/people.py [name ... | pack]    # writes people.glb, people-colour.webp, people-form.webp
    python3.13 tools/places/look.py amarna out/ master --head     # a quick look at one head

Cloth: plain linen, wrapped and layered, because Barry Kemp concludes from the thousands of textile pieces found at the
Workmen's Village that relying on paintings misleads, and that people probably looked more swathed in plain linen.
Hair: the finds of the South Tombs Cemetery are short hair, three-strand braids about 1 cm wide and mostly no longer than
20 cm, and rings of hair round the ears; the longest hair there was about 30 cm (Jolanda Bos, as told by Owen Jarus, 2014).
Heights lie round the means of the North Tombs Cemetery: 160.8 cm for men, 153.3 cm for women (Gretchen Dabbs, 2019).
Guesses: who wears which hair, the shaved head, whether the master's braids are his own or a wig, the cut of each garment,
builds, skin, and what they carry. Faces are nobody's portrait.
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
import dress as D  # noqa: E402
import hair as H  # noqa: E402
import people as P0  # noqa: E402  the shared cutting, draping and picture tools, written for Persepolis
from body import Body, face_image, frame, turn  # noqa: E402
from drape import fall  # noqa: E402
from people import belt, curl, normals, refine, rod, shell, skirt, smooth_noise, step, thick, tris  # noqa: E402

T = P0
P0.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'amarna')
P0.WORK = os.environ.get('PEOPLE_WORK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-amarna')
P0.LOW.update(body=3000, top=2600, shawl=1900, skirt=1900, head=2800, hands=1300, hair=4600)
P0.FINE.update(head=2.3, hair=1.5)
INNER = 13380  # points of the body itself; the rest are helpers


def make_body(who):
    b = Body({**frame(who['sex'], who['age'], who['kin'], *who['build'], proportions=.3), **who.get('face', {})})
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


def cloth_sheet(inside, top, neck, d=.0145, reach=.5):
    """A cloth with a hole for the head, laid over the shoulders. inside(y, s): what is cloth."""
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
            v.append((np.sign(s) * (r * np.sin(m) + .03 * (a > r)) * 1.25 + .012, y, top - (r - r * np.cos(m)) * .6 - max(0, a - r) - .25 * max(0, abs(y) - .12)))
            flat.append((y, s))
    f = [(idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]) for i, j in idx if all(k in idx for k in ((i + 1, j), (i, j + 1), (i + 1, j + 1)))]
    return np.array(v), np.array(f), np.array(flat)

def linen(ground, coarse=84):
    """Plain weave with thick and thin threads."""
    n = 512
    y, x = np.mgrid[0:n, 0:n]
    rng = np.random.default_rng(7)
    slub = np.repeat(rng.normal(0, 1, (n, 1)), n, 1) + np.repeat(rng.normal(0, 1, (1, n)), n, 0)
    return np.clip(np.tile(np.array(ground, float), (n, n, 1)) * (1 + .05 * np.sin(2 * np.pi * x * coarse / n) * np.sin(2 * np.pi * y * coarse / n) + .012 * slub)[..., None], 0, 255)


def skin_of(who):
    return np.clip(np.asarray(face_image(who['skin']).convert('RGB')).astype(float) * np.array(who['tan']), 0, 255)


def head_of(end, B, P, who, skin=None):
    """Skin, hair and eyes of the head. Returns where the eyes are and the parts."""
    skin = skin_of(who) if skin is None else skin
    f, fuv, v0, k = B.faces, B.fuv, B.v, who['tall'] / 1.7356
    E = (B.head[B.names.index('eye.L')] + B.head[B.names.index('eye.R')]) / 2
    keep = (v0[f, 2].min(1) > E[2] - .26 * k) & (np.abs(v0[f, 1]).max(1) < .17) & (f < INNER).all(1)
    hv, ht, huv = refine(P, f[keep], B.uv[fuv[keep]], 3)
    rv, _, _ = refine(v0, f[keep], B.uv[fuv[keep]], 3)
    q = (rv - E) / k  # from between the eyes: x forward, z up
    x, y, z = q[:, 0], np.abs(q[:, 1]), q[:, 2]
    N, parts = normals(hv, ht), []
    ear = np.exp(-(((x + .073) / .024) ** 2 + ((z + .016) / .032) ** 2) ** 3) * step(.060, .067, y)
    style, dark, woman = who['style'], np.array(who['hair'], float), who['sex'] == 'female'
    if style == 'shaved':
        up, hair, shade = H.shaved(q, who['seed'])
    elif style == 'braids':  # the scalp under the braids is dark with roots
        up, hair, shade = 0 * x, H.scalp(q) * step(.052, .066, z + .10 * step(-.045, -.060, x)), .42 + 0 * x
    else:
        up, hair, shade = H.locks(q, seed=who['seed'], **who.get('locks', {}))
    hair = hair * (1 - ear)
    hv = hv + N * (up * (1 - ear) * k)[:, None]
    fine = smooth_noise(q * [.4, 1, .4], 150, 5)
    arch = .0155 + .0065 * np.sin(np.clip((y - .008) / .046, 0, 1) * np.pi) - .10 * np.maximum(0, y - .036)
    brow = np.exp(-((z - arch) / (.0026 if woman else .0036)) ** 2) * step(.007, .013, y) * step(.054, .046, y) * step(-.02, .0, x)
    tuft = .5 + .5 * np.sin((y * .9 + z * .6) * 1900 + 2 * fine)
    hv = hv + N * (brow * .0008 * tuft)[:, None]
    col = dark * shade[:, None]
    if not woman:  # shaven, but a beard still shows as a shadow
        cheek = -.030 - .034 * step(-.055, .012, x)
        lips = np.exp(-((z + .0645) / .0100) ** 4 - (y / .0265) ** 4) * step(-.005, .005, x)
        beard = np.maximum(step(.010, -.012, z - cheek) * step(-.150, -.115, z) * step(-.080, -.060, x), step(-.040, -.046, z) * step(.034, .026, y) * step(-.01, .01, x)) * (1 - lips) * (1 - ear)
        beard = beard * who.get('stubble', .13) * (.88 + .12 * np.clip(fine, -1, 1))
        col = np.where((beard > hair)[:, None], dark * 1.25, col)
        hair = np.maximum(hair, beard)
    col = np.where((brow > hair)[:, None], np.array(who.get('brow', who['hair']), float) * .8, col)
    parts.append(dict(v=hv, t=ht, uv=huv, img=skin, over=(np.maximum(hair, brow * (.45 + .35 * tuft)), col), name='head', kind=.5))

    def put(v):
        return P0.follow_head(end, B, v * k + E)
    for lay in who.get('braids', []):
        v, t, s, (lv, lt, luv) = H.braided(q, seed=who['seed'], **lay)
        parts.append(dict(v=put(v), t=t, rgb=dark * s[:, None], sheet=(put(lv), lt, luv), name='hair'))
    ev, ef, efu, euv, ref, _ = B.worn('eyes_high-poly')
    ball = ~((euv[efu][..., 0].mean(1) > .86) & (euv[efu][..., 1].mean(1) < .14))
    ef, efu = ef[ball], efu[ball]
    ev = end.follow(ev * who['tall'] / (B.raw[np.unique(f), 1].max() - B.low) / .1, ref)
    parts.append(dict(v=ev, t=tris(ef), uv=np.concatenate([euv[efu][:, [0, 1, 2]], euv[efu][:, [0, 2, 3]]]), img=np.asarray(face_image('eyes_darkbrown.png').convert('RGB')).astype(float), name='eyes', kind=1.))
    return (E, k), parts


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
        path = os.path.join(P0.WORK, f'{name}-{key}.npy')
        if os.path.exists(path) and not os.environ.get('PEOPLE_FRESH'):
            return np.load(path)
        os.makedirs(P0.WORK, exist_ok=True)
        r = fall(*a, log=f'{name} {key}', **kw)
        np.save(path, r)
        return r

    def garment(key, out, f, flat, colour, hem):
        shade = np.array(colour, float) * .90  # a fringed or doubled edge, of the same linen
        parts.append(dict(kind='cloth', surf=thick(out, f, flat), sheet=thick(out, f, flat, 0), img=linen(colour), name=key, hem=hem, trim=shade))

    # ---------- dress ----------
    zb, white, robe = K * .70, who['linen'], who['dress'] == 'robe'
    near = B.v[np.unique(faces[core])]  # the waist as this body has it
    near = near[(np.abs(near[:, 2] - zb) < .02) & (np.abs(near[:, 1]) < .19)]
    mid_, w = (near[:, 0].max() + near[:, 0].min()) / 2, (np.ptp(near[:, 0]) / 2 + .006, near[:, 1].max() + .006)
    if robe:  # one wide cloth, sewn at the sides and gathered by a sash
        v, f, sew, pin, flat, n = D.tunic(K + .055, zb, who['low'] * K, w, **{**dict(mid=mid_, hem=who.get('foot', (.19, .22)), seed=who['seed']), **who.get('cut', {})})
        out = cloth('tunic', pts, faces, v, f, sew, pins=pin, frames=150, move=50, wait=30, pull=8, bend=.018, mass=.45, stiff=11, friction=8, selfgap=.003)[:n]
        rim = np.abs(flat[:, 1]).max()
        garment('tunic', out, f, flat, white, lambda q: step(rim - .022, rim - .018, np.abs(q[..., 1])))
        parts[-1]['cut'] = lambda q: 3. * (q[..., 1].mean(1) < 0)
        v, t, s = D.girdle(out, zb, high=who.get('sash', .040))
        parts.append(dict(v=v, t=t, rgb=np.array(who.get('belt', white), float) * (.96 * s)[:, None], name='girdle'))
        if who.get('shawl'):  # a second cloth with a hole for the head, laid over the first when she already stands
            c = out[f].mean(1) - out.mean(0)
            back = (np.cross(out[f[:, 1]] - out[f[:, 0]], out[f[:, 3]] - out[f[:, 0]])[:, :2] * c[:, :2]).sum() < 0
            under, worn = np.concatenate([P, out]), np.concatenate([faces, (f[:, ::-1] if back else f) + len(P)])
            v, f, flat = cloth_sheet(lambda y, s: abs(y) <= .32 and -.36 <= s <= .27, K + .098, (.070, .080, .016))
            garment('shawl', cloth('shawl', [under, under], worn, v, f, frames=140, move=2, bend=.004, mass=.6, stiff=6, friction=14, gap=.005), f, flat, who['shawl'],
                    lambda q: np.maximum(step(.295, .299, np.abs(q[..., 0])), np.maximum(step(.245, .249, q[..., 1]), step(.335, .339, -q[..., 1]))))
    else:  # a wrapped kilt under a sash
        to, w = np.array([mid_ - .008, 0, 0]), (w[0] - .003, w[1] - .002)  # skirt() and belt() are cut round x = .008
        low = who['low'] * K
        torso = P[np.unique(faces[core])]
        torso = torso[np.abs(B.v[np.unique(faces[core]), 1]) < .19]
        heart, turn = np.array([mid_, 0]), np.linspace(-np.pi, np.pi, 49)

        def girth(h):  # how far the skin is from the middle, all round, at one height
            q = torso[np.abs(torso[:, 2] - h) < .014, :2] - heart
            way = np.arctan2(q[:, 1], q[:, 0])
            r = [np.linalg.norm(q[np.abs(np.angle(np.exp(1j * (way - k)))) < .16], axis=1).max(initial=0) for k in turn]
            return np.where(np.array(r) > 0, r, np.max(r))

        hs = np.linspace(-.02, .05, 8)
        rings = np.array([girth(zb + h) for h in hs])

        def snug(v, off):  # above the hips the linen follows the skin, so that no gap shows from above
            v, h = v.copy(), v[:, 2] - zb
            q = v[:, :2] - heart
            r, way = np.linalg.norm(q, axis=1), np.arctan2(q[:, 1], q[:, 0])
            all_ = np.array([np.interp(way, turn, k) for k in rings])
            k = np.clip((h - hs[0]) / (hs[1] - hs[0]), 0, len(hs) - 1.001)
            n, i = k.astype(int), np.arange(len(v))
            skin_r = all_[n, i] * (1 - k + n) + all_[n + 1, i] * (k - n)
            on = step(-.022, .012, h)
            v[:, :2] = heart + q * (1 + on * ((skin_r + off) / r - 1))[:, None]
            return v
        v, f, pin, flat = skirt(zb + .015, low, (w[0], w[1] - .002), who.get('foot', (.185, .210)), who.get('folds', 9), .017, seed=who['seed'])
        t = zb + .015 - low
        garment('skirt', snug(cloth('skirt', [P - to, P - to], faces[np.abs(B.v[faces, 1]).max(1) < .24], v, f, pins=pin, frames=70, move=2, bend=.05, mass=.5, stiff=12, friction=4) + to, .003), f, flat, white, lambda q, t=t: step(t - .028, t - .024, q[..., 1]))
        v, t2 = belt(zb + .004, (w[0] + .007, w[1] + .005), .062)
        parts.append(dict(v=snug(v + to, .009), t=t2, rgb=np.array(white, float) * (.93 + .05 * np.sin(v[:, 2] * 420))[:, None], name='belt'))
        for off, long in ((.035, .34), (.075, .29)):  # the two ends of the sash, hanging in front
            u, h = np.meshgrid(np.linspace(-1, 1, 13), np.linspace(0, 1, 40))
            wide = .022 + .016 * h
            y = off + u * wide
            front = w[0] + .020 + .012 * h + .030 * np.sin(np.minimum(h * 1.4, 1) * np.pi / 2) + .004 * np.sin(u * 6 + h * 4)
            v = np.stack([front - 1.1 * y ** 2 + .008, y, zb - h * long], 2).reshape(-1, 3) + to
            i = (np.arange(12) + np.arange(39)[:, None] * 13).ravel()
            f = np.stack([i, i + 13, i + 14, i + 1], 1)
            rgb = np.array(white, float) * (.95 + .05 * np.sin(u.ravel() * 9))[:, None]
            parts.append(dict(v=np.concatenate([v, v - [.003, 0, 0]]), t=np.concatenate([tris(f), tris(f[:, ::-1]) + len(v)]), rgb=np.concatenate([rgb, rgb]), name='end'))
    up = z0[faces]
    far = np.abs(B.v[faces, 1]).min(1)
    if who['dress'] == 'kilt':
        bare = (up.min(1) > zb - .05) | (up.max(1) < K * .62)
    else:
        bare = (far > .18) & (up.min(1) > K * .6) | (up.max(1) < max(.30, who['low'] * K + .12))

    # ---------- skin ----------
    skin = skin_of(who)
    wrist = np.minimum(*(np.linalg.norm(B.v - B.head[B.names.index('wrist.' + s)], axis=1) for s in 'LR'))
    ez = (B.head[B.names.index('eye.L')][2] + B.head[B.names.index('eye.R')][2]) / 2
    m = core & bare & ~((up.min(1) >= ez - .215 * who['tall'] / 1.7356) & (np.abs(B.v[faces, 1]).max(1) < .15))
    m &= ~((far > .33) & (wrist[faces].max(1) < .22))
    bv, bt, buv = refine(P, faces[m], B.uv[B.fuv[m]], 2)
    parts.append(dict(v=bv, t=bt, uv=buv, img=skin, name='body', kind=.5))
    m = (far > .30) & (wrist[faces].max(1) < .27) & core
    hv, ht, huv = refine(P, faces[m], B.uv[B.fuv[m]], 1)
    parts.append(dict(v=hv, t=ht, uv=huv, img=skin, name='hands', kind=.5))
    parts += head_of(end, B, P, who, skin)[1]

    # ---------- what is carried ----------
    mid = (end.at('finger3-2.L') + end.at('finger3-2.R')) / 2
    if who.get('carry') == 'jar':
        parts.append(turned(JAR, mid + [.045, 0, -.13], (172, 112, 74)))
    elif who.get('carry') == 'bread':
        at = mid + [.05, 0, .046]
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


DOWN = {'L': ((-.02, .10, -.28), (.06, .30, .90)), 'R': ((-.02, -.10, -.28), (.06, -.30, .90))}  # clear of the skirt
HOLD = {'L': ((.02, .085, -.27), (.255, .110, 1.08)), 'R': ((.02, -.085, -.27), (.255, -.110, 1.08))}
WIDE = {'L': ((.02, .10, -.27), (.270, .165, 1.06)), 'R': ((.02, -.10, -.27), (.270, -.165, 1.06))}
TALK = {'L': DOWN['L'], 'R': ((.05, -.10, -.25), (.30, -.16, 1.16))}
LEAN = {'L': DOWN['L'], 'R': ((.03, -.13, -.24), (.31, -.17, 1.12))}
CUP, FLAT, OPEN = {'L': (0, 1, .5), 'R': (0, -1, .5)}, {'L': (1, 0, .1), 'R': (1, 0, .1)}, {'L': (1, 0, .1), 'R': (.3, .4, 1)}
BLACK, GREY = (36, 28, 24), (150, 144, 136)
BASE = dict(hair=BLACK, grip={'L': .3, 'R': .3}, palm=FLAT, seed=1, linen=(232, 224, 204))
SKIN = 'skin_{}_caucasian_{}.jpg'


def kin(dark):
    return {'caucasian': 1 - dark, 'african': dark}


def both(name, k):
    a, b = name.split('/')
    return {f'{a}/{s}-{b}': k for s in 'lr'}


PEOPLE = {
    'master': dict(BASE, sex='male', skin=SKIN.format('middleage', 'male'), tall=1.66, age=.5, build=(-.1, .5), kin=kin(.40), tan=(.83, .73, .64), dress='robe', low=.075, foot=(.21, .23), cut=dict(half=.37, sleeve=.43, folds=25, blouse=.035), linen=(240, 234, 218), style='braids',
        braids=[dict(low=-.055, fringe=.046, first=.06, front=72, count=36, width=.0098, uneven=.003), dict(low=-.092, count=24, begin=.45, inset=.004, uneven=.004)],
        arms=TALK, palm=OPEN, grip={'L': .3, 'R': .12}, turn=.12, seed=3,
        face={'nose/nose-hump-incr': .4, 'head/head-oval': .5, 'head/head-fat-incr': .4, 'neck/neck-double-incr': .4, 'mouth/mouth-scale-horiz-incr': .3}),
    'lady': dict(BASE, sex='female', skin=SKIN.format('middleage', 'female'), tall=1.56, age=.3, build=(-.3, .1), kin=kin(.40), tan=(.87, .77, .68), dress='robe', low=.070, foot=(.20, .22), cut=dict(half=.35, sleeve=.44, folds=27, blouse=.030), sash=.030, shawl=(238, 230, 210), linen=(242, 236, 222), style='braids',
        braids=[dict(low=-.125, count=31, front=15), dict(low=-.150, count=22, begin=.5, inset=.005)], arms=TALK, palm=OPEN, grip={'L': .3, 'R': .12}, turn=-.15, seed=5,
        face={'head/head-oval': .7, 'chin/chin-width-decr': .4, 'nose/nose-scale-horiz-decr': .3, **both('eyes/eye-scale-incr', .3), **both('cheek/cheek-bones-incr', .4)}),
    'steward': dict(BASE, sex='male', skin=SKIN.format('young', 'male'), tall=1.63, age=.25, build=(.1, -.4), kin=kin(.55), tan=(.75, .65, .56), dress='robe', low=.33, cut=dict(half=.33, sleeve=.38, folds=17, blouse=.035), linen=(234, 227, 209), style='shaved', stubble=.08, arms=DOWN, seed=6,
        face={'head/head-rectangular': .5, 'nose/nose-scale-vert-incr': .4, 'chin/chin-prominent-incr': .3, **both('cheek/cheek-volume-decr', .5), **both('ears/ear-scale-incr', .3)}),
    'gardener': dict(BASE, sex='male', skin=SKIN.format('young', 'male'), tall=1.60, age=.05, build=(.7, -.3), kin=kin(.65), tan=(.68, .57, .48), dress='kilt', low=.42, folds=7, linen=(216, 203, 174), style='short', locks=dict(long=.013, wide=.0062, lift=.0030, body=.0034, trim=.050, nape=-.060, curl=1.5), stubble=.10, arms=HOLD, palm=CUP, grip={'L': .35, 'R': .35}, carry='jar', step=.05, seed=9,
        face={'head/head-round': .3, 'nose/nose-width3-incr': .3, 'chin/chin-width-incr': .3, 'mouth/mouth-scale-vert-incr': .3}),
    'baker': dict(BASE, sex='female', skin=SKIN.format('young', 'female'), tall=1.52, age=.3, build=(.3, .4), kin=kin(.55), tan=(.77, .66, .57), hair=(58, 38, 26), dress='robe', low=.115, foot=(.20, .22), cut=dict(half=.33, sleeve=.35, folds=19, blouse=.030), linen=(222, 211, 184), style='braids', braids=[dict(low=-.072, first=1.22, front=15, count=25, width=.0122)], arms=WIDE, palm=CUP, grip={'L': .2, 'R': .2}, carry='bread', nod=.10, seed=8,
        face={'head/head-round': .3, 'nose/nose-width3-incr': .3, 'mouth/mouth-scale-horiz-incr': .3, **both('cheek/cheek-bones-incr', .3)}),
    'doorman': dict(BASE, sex='male', skin=SKIN.format('old', 'male'), tall=1.58, age=.9, build=(.1, -.6), kin=kin(.50), tan=(.73, .62, .53), hair=GREY, brow=(110, 104, 98), dress='kilt', low=.26, folds=10, linen=(226, 216, 192), style='short', locks=dict(long=.016, wide=.0075, lift=.0030, body=.0030, trim=.062, recede=.026, curl=1.2), stubble=.16, arms=LEAN, grip={'L': .3, 'R': .75}, palm=FLAT, carry='staff', seed=12,
        face={'head/head-age-incr': .6, 'nose/nose-hump-incr': .7, 'nose/nose-point-down': .4, **both('cheek/cheek-volume-decr', .8), **both('cheek/cheek-bones-incr', .5), **both('eyes/eye-bag-incr', .5), **both('ears/ear-scale-incr', .5)}),
}
P0.PEOPLE, P0.build = PEOPLE, build

if __name__ == '__main__':
    P0.main(sys.argv[1:])
