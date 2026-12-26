"""The people of the Angkor Wat model: bodies from MakeHuman (CC0), cloth cut and draped in Blender. Uses the processor only.

    blender -b --factory-startup -t 5 --python people.py -- [name ... | pack]      # writes people.glb, people-colour.webp, people-form.webp

Zhou Daguan (1296) says that men and women tied their hair in a knot, went barefoot and wore a cloth round the waist.
The short hip cloth with hanging ends is also what many of the carved men on the temple wall wear.
Our choice: the women wear a cloth round the chest and over one shoulder. Zhou does not describe it.
Guesses: body heights, skin, every colour and pattern, ear rings, and what they carry. Faces are nobody's portrait.
Posing and the hip cloth were first written for the Teotihuacan model.
PEOPLE_WORK: folder for unfinished work. HUMAN_PACK: a copy of the body data, if it is already on this computer.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for p in ('..', os.path.join('..', 'persepolis')):
    sys.path.insert(0, os.path.join(HERE, p))
import body  # noqa: E402
if os.environ.get('HUMAN_PACK'):
    body.STORE = os.environ['HUMAN_PACK']
import people as P0  # noqa: E402  the shared cutting, draping and picture tools, written for Persepolis
from body import Body, face_image, turn  # noqa: E402
from drape import fall  # noqa: E402
from people import belt, curl, normals, refine, rod, shell, skirt, smooth_noise, step, thick, tris  # noqa: E402

P0.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'angkor-wat')
WORK = P0.WORK
P0.LOW.update(body=3400, hip=800, wrap=1500, skirt=1900, head=2500, hands=1300, knot=420, end=160)
P0.FINE.update(body=1.0, head=2.3, knot=1.6)
INNER = 13380  # points of the body itself; the rest are helpers


def make_body(who):
    sex, old = who['sex'], who['age']
    avg = f'{sex}-young-averagemuscle-averageweight'
    s = {f'macrodetails/asian-{sex}-young': 1 - old, f'macrodetails/asian-{sex}-old': old, f'macrodetails/universal-{avg}': 1, f'macrodetails/proportions/{avg}-idealproportions': .3, **who.get('face', {})}
    b = Body(s)
    b.v *= who['tall'] / b.v[np.unique(b.faces), 2].max()
    b.head = np.array([b.v[b.meta['joints'][k['head']]].mean(0) for k in b.meta['bones']])
    return b


def pose(b0, who, t):
    b, k = P0.copy(b0), b0.at('neck01')[2] / 1.46
    if who.get('kneel'):  # sitting back on the heels
        for s, q in (('L', 1), ('R', -1)):
            h = b.at('upperleg01.' + s)
            b.aim('upperleg01.' + s, 'lowerleg01.' + s, h * (1 - t) + (h + np.array([.40, q * .05, -.17]) * t) + np.array([0, 0, -.4]) * (1 - t))
            n = b.at('lowerleg01.' + s)
            b.aim('lowerleg01.' + s, 'foot.' + s, n + np.array([-.42 * t, 0, -.42 * (1 - t) - .03 * t]))
            b.rotate('foot.' + s, turn([0, 1, 0], .75 * t))
        for j in ('spine05', 'spine03', 'spine01'):
            b.rotate(j, turn([0, 1, 0], who.get('lean', .10) * t))
    else:
        for s, q in (('L', 1), ('R', -1)):
            a = b.at('foot.' + s)
            b.aim('upperleg01.' + s, 'foot.' + s, [a[0] * .5 + who.get('step', 0) * q, q * .085, a[2]])
            b.rotate('foot.' + s, turn([0, 0, 1], -.08 * q))
    for s, q in (('L', 1), ('R', -1)):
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


def woven(ground, flower=None, band=None, coarse=76):
    """A tile of 24 x 24 cm: plain cotton, small four-petalled flowers as cut on the skirts of the carved women, or stripes."""
    n = 512
    y, x = np.mgrid[0:n, 0:n]
    c = np.tile(np.array(ground, float), (n, n, 1))
    if band:
        for at, w in ((0, 16), (26, 5)):
            c[(y % 256 >= at) & (y % 256 < at + w)] = band
    if flower:
        for cx, cy in ((0, 0), (64, 64)):
            u, v = (x + cx) % 128 - 64, (y + cy) % 128 - 64
            r, a = np.hypot(u, v), np.arctan2(v, u)
            c[(r < 7 + 17 * np.abs(np.cos(2 * a)) ** .7) & (r > 6)] = flower
    rng = np.random.default_rng(7)
    slub = np.repeat(rng.normal(0, 1, (n, 1)), n, 1) + np.repeat(rng.normal(0, 1, (1, n)), n, 0)
    return np.clip(c * (1 + .06 * np.sin(2 * np.pi * x * coarse / n) * np.sin(2 * np.pi * y * coarse / n) + .026 * slub)[..., None], 0, 255)


def soften(v, t, times):
    """Even out a surface, as cloth does where it spans a hollow."""
    e = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1), axis=0)
    n = np.bincount(e.ravel(), minlength=len(v))[:, None]
    for _ in range(times):
        s = np.stack([np.bincount(e[:, 0], v[e[:, 1], k], len(v)) + np.bincount(e[:, 1], v[e[:, 0], k], len(v)) for k in range(3)], 1)
        v = v * .4 + s / np.maximum(n, 1) * .6
    return v


def head(b, B, P, who):
    """Skin of the head, the hair combed up from the scalp, and the knot it is tied in."""
    f, fuv, v0 = b.faces, b.fuv, B.v
    k = who['tall'] / 1.7356
    E = (B.head[B.names.index('eye.L')] + B.head[B.names.index('eye.R')]) / 2
    keep = (v0[f, 2].min(1) > E[2] - .26 * k) & (np.abs(v0[f, 1]).max(1) < .17) & (f < INNER).all(1)
    hv, ht, huv = refine(P, f[keep], b.uv[fuv[keep]], 3)
    rv, _, _ = refine(v0, f[keep], b.uv[fuv[keep]], 3)
    q = (rv - E) / k  # from between the eyes: x forward, z up
    x, y, z = q[:, 0], np.abs(q[:, 1]), q[:, 2]
    N = normals(hv, ht)
    line = .054 + .008 * np.cos(y * 40) - np.maximum(0, .035 - x) * 1.55
    back = step(-.045, -.062, x)
    nape = np.interp(x, [-.13, -.062], [-.062, .004])  # combed up: the neck stays bare
    hair = step(-.004, .006, z - np.where(x > -.045, np.maximum(line, -.005 + .02 * (x > -.03)), nape)) * (1 - (1 - step(.0, .01, z - line)) * (1 - back))
    hair *= 1 - np.exp(-(((x + .073) / .030) ** 2 + ((z + .014) / .038) ** 2) ** 3) * step(.056, .064, y)  # not on the ear
    at = np.array([-.092, 0, .128])  # where the knot sits, high at the back
    d = q - at
    round_ = np.arctan2(d[:, 1], d[:, 0])  # strands run towards the knot
    strand = .5 + .5 * np.sin(round_ * 64 + 3 * smooth_noise(q, 7, 3))
    fine = smooth_noise(q * [1, 1, .4], 170, 5)
    hv = hv + N * (hair * (.0050 + .0022 * strand + .0005 * fine))[:, None]
    arch = .0175 + .0065 * np.sin(np.clip((y - .008) / .046, 0, 1) * np.pi) - .10 * np.maximum(0, y - .036)
    brow = np.exp(-((z - arch) / .0034) ** 2) * step(.006, .012, y) * step(.056, .046, y) * step(-.02, .0, x)
    tone = np.array(who['hair'], float)
    parts = [dict(v=hv, t=ht, uv=huv, img=None, over=(np.maximum(hair, .7 * brow), tone * (.66 + .62 * strand + .10 * fine)[:, None]), name='head')]
    # the knot: hair wound round itself, flattened a little, with a cord at its foot
    n, m = 150, 90
    A, H = np.meshgrid(np.linspace(0, 2 * np.pi, n, endpoint=False), np.linspace(-1.35, 1.5, m), indexing='xy')
    s = who.get('knot', 1.0)
    wound = .5 + .5 * np.sin(A * 3 + H * 9 + .5 * np.sin(A * 2))
    r = .040 * s * np.cos(np.clip(H, -1.5, 1.5)) ** .72 * (1 + .10 * wound) + .001
    v = np.stack([np.cos(A) * r * 1.06, np.sin(A) * r, np.sin(H) * .032 * s + .018 * s], 2).reshape(-1, 3)
    v = v @ turn([0, 1, 0], -.62).T + at
    i = np.arange(n * (m - 1))
    e = i // n * n + (i + 1) % n
    f2 = tris(np.stack([i, e, e + n, i + n], 1))
    lines = .5 + .5 * np.sin(A * 3 + H * 9 + 22 * np.sin(A * 1.5 + H * 4.5))
    parts.append(dict(v=P0.follow_head(b, B, v * k + E), t=f2, rgb=tone * (.55 + .45 * wound + .35 * lines).reshape(-1, 1), name='knot'))
    if who.get('pin'):  # a pin or a band of gold thread round the foot of the knot
        a = np.linspace(0, 2 * np.pi, 70, endpoint=False)
        ring = [np.stack([np.cos(a) * (.033 * s + o) * 1.06, np.sin(a) * (.033 * s + o), np.full(70, h)], 1) for h, o in ((-.008, .001), (-.007, .006), (.004, .006), (.005, .001))]
        v = np.concatenate(ring) @ turn([0, 1, 0], -.62).T + at
        i = np.arange(70 * 3)
        e = i // 70 * 70 + (i + 1) % 70
        parts.append(dict(v=P0.follow_head(b, B, v * k + E), t=tris(np.stack([i, e, e + 70, i + 70], 1)), rgb=np.tile(np.array(who['pin'], float), (280, 1)), name='pin'))
    if who.get('rings'):
        for q1 in (1, -1):
            a, g = np.meshgrid(np.linspace(0, 2 * np.pi, 30, endpoint=False), np.linspace(0, 2 * np.pi, 10, endpoint=False), indexing='ij')
            r = .0115 + .0032 * np.cos(g)
            v = np.stack([np.cos(a) * r, .0032 * np.sin(g), np.sin(a) * r], 2).reshape(-1, 3) + [-.066, q1 * .0755, -.052]
            i = np.arange(300)
            u = i // 10 * 10 + (i + 1) % 10
            t = np.stack([i, (i + 10) % 300, (u + 10) % 300, u], 1)
            parts.append(dict(v=P0.follow_head(b, B, v * k + E), t=tris(t), rgb=np.tile(np.array(who['rings'], float), (300, 1)), name='ring'))
    return parts, E, k


def turned(profile, at, rgb, ripple=.05):
    v, f = shell(profile, 60)
    return dict(v=v + at, t=tris(f), rgb=np.array(rgb, float) * (1 + ripple * np.sin(v[:, 2] * 260))[:, None] * [1, 1, 1], name='carried')


BASKET = [(.001, .004), (.11, .0), (.15, .06), (.168, .12), (.172, .16), (.180, .165), (.172, .172), (.158, .16), (.13, .10), (.001, .10)]


def build(name, who):
    B = make_body(who)
    K = B.at('neck01')[2]
    steps = [pose(B, who, i / 8) for i in range(9)]
    pts, faces = [s.posed() for s in steps], B.faces
    end, P = steps[-1], pts[-1]
    core = (faces < INNER).all(1)
    z0, parts, kneel = B.v[:, 2], [], who.get('kneel')
    woman = who['sex'] == 'female'

    def cloth(key, *a, **kw):
        path = os.path.join(WORK, f'{name}-{key}.npy')
        if os.path.exists(path) and not os.environ.get('PEOPLE_FRESH'):
            return np.load(path)
        os.makedirs(WORK, exist_ok=True)
        r = fall(*a, log=f'{name} {key}', **kw)
        np.save(path, r)
        return r

    # ---------- dress ----------
    zb, trim = K * .70, np.array(who['trim'], float)
    ring = B.v[np.unique(faces[core])]  # the waist as this body has it
    ring = ring[(np.abs(ring[:, 2] - zb) < .035) & (np.abs(ring[:, 1]) < .24)]
    w = (max(ring[:, 0].max() - .008, .008 - ring[:, 0].min()) + .004, ring[:, 1].max() + .004)
    ring = P[(np.abs(z0 - zb) < .020) & (np.abs(B.v[:, 1]) < .24) & (np.arange(len(z0)) < INNER)]  # the same, in the pose
    mid_ = np.array([(ring[:, 0].max() + ring[:, 0].min()) / 2, (ring[:, 1].max() + ring[:, 1].min()) / 2])
    ra, rr = np.arctan2(*(ring[:, :2] - mid_).T[::-1]), np.hypot(*(ring[:, :2] - mid_).T)
    aa = np.linspace(-np.pi, np.pi, 73)
    near = [np.sort(rr[np.abs((ra - a + np.pi) % (2 * np.pi) - np.pi) < .2])[-4:] for a in aa]
    prof = np.array([q.mean() if len(q) else np.nan for q in near])
    prof = np.interp(aa, aa[~np.isnan(prof)], prof[~np.isnan(prof)])

    def round_waist(p, off, depth=None):
        """Take points that stand round an oval waist to the real waist, `off` outside the skin."""
        d = p[:, :2] - [.008, 0]
        a = np.arctan2(d[:, 1], d[:, 0])
        k = 1 if depth is None else step(depth, 0, zb - p[:, 2])[:, None]
        q = mid_ + np.stack([np.cos(a), np.sin(a)], 1) * (np.interp(a, aa, prof) + off)[:, None]
        return np.concatenate([p[:, :2] * (1 - k) + q * k, p[:, 2:]], 1)
    up, side = z0[faces], np.abs(B.v[faces, 1])
    if who['dress'] == 'hips':  # a strip of cloth round the waist and between the legs
        img = np.array(who['cloth'], float)
        m = (up.max(1) < K * .705) & (up.min(1) > K * .485) & core & (side.max(1) < .26)
        hv, ht, _ = refine(P, faces[m], B.uv[B.fuv[m]], 2)
        low = refine(B.v, faces[m], B.uv[B.fuv[m]], 2)[0][:, 2]
        on = step(K * .522, K * .527, low)  # below its edge the cloth goes under the skin, which gives a clean line
        hv = hv + (soften(hv, ht, 14) - hv) * (.65 * step(K * .52, K * .55, low))[:, None]
        crease = np.sin(hv[:, 2] * 120 + 24 * np.abs(hv[:, 1]) + 2.5 * smooth_noise(hv, 6, 2))
        parts.append(dict(v=hv + normals(hv, ht) * ((.012 + .0024 * crease) * on - .010 * (1 - on))[:, None], t=ht, rgb=img * (.93 + .07 * crease)[:, None], name='hip'))
        for sd, long, wide in () if kneel else ((1, .36, .075), (-1, .25, .07)):  # its ends, hanging in front and behind
            u, h = np.meshgrid(np.linspace(-1, 1, 33), np.linspace(0, 1, 44))
            fold = .011 * np.sin(u * 8 + 1.1 * np.sin(h * 4)) * (.35 + h)
            reach = np.interp(0 if sd > 0 else np.pi, aa, prof) + .018 + (.016 if sd > 0 else .045) * np.sin(np.minimum(h * 3, 1) * np.pi / 2)
            flare = 1 + .55 * h ** 2  # wider and forked below, as carved on the wall
            v = np.stack([mid_[0] + sd * (reach + fold), u * wide * flare, zb - .012 - h * long - .035 * h ** 3 * np.abs(u)], 2).reshape(-1, 3)
            i = (np.arange(32) + np.arange(43)[:, None] * 33).ravel()
            f = np.stack([i, i + 1, i + 34, i + 33], 1)
            f = f[:, ::-1] if sd > 0 else f
            hh, uu = h.ravel(), u.ravel()
            rgb = np.where(((hh > .86) & (hh < .94))[:, None], trim, img) * (.95 + .05 * np.sin(uu * 8 + 1.1 * np.sin(hh * 4)))[:, None]
            parts.append(dict(v=np.concatenate([v, v - [sd * .004, 0, 0]]), t=np.concatenate([tris(f), tris(f[:, ::-1]) + len(v)]), rgb=np.concatenate([rgb, rgb]), name='end'))
        covered = np.zeros(len(faces), bool)
    else:  # a wide cloth wrapped round the hips, to the knee or the ankle
        hit, hf, low = [P, P], faces, who['low'] * K
        if kneel:  # a floor that rises to the folded legs, so that the cloth can spread on it
            g = np.linspace(-1.1, 1.1, 23)
            gx, gy = np.meshgrid(g, g)
            i = (np.arange(22) + np.arange(22)[:, None] * 23).ravel()
            used = np.unique(faces[core])
            hit = [np.concatenate([p, np.stack([gx.ravel(), gy.ravel(), np.full(gx.size, p[used, 2].min() - .004)], 1)]) for p in pts]
            hf = np.concatenate([faces[up.min(1) > K * .33], np.stack([i, i + 1, i + 24, i + 23], 1) + len(P)])
        v, f, pin, flat = skirt(zb + .015, low, (w[0] + .005, w[1] + .005), who.get('foot', (.165, .195)), who.get('folds', 5), .012, None if kneel else (.30, 30, .8), seed=who['seed'])
        v = round_waist(v, np.full(len(v), .007), .12)
        out = cloth('skirt', hit, hf, v, f, pins=pin, frames=150 if kneel else 80, move=90 if kneel else 2, bend=.18, mass=.5, stiff=12, friction=6)
        t = zb + .015 - low
        parts.append(dict(kind='cloth', surf=thick(out, f, flat), sheet=thick(out, f, flat, 0), img=woven(who['cloth'], who.get('flower'), who.get('band')), name='skirt', trim=trim, hem=lambda q, t=t: np.maximum(step(t - .075, t - .072, q[..., 1]) * step(t - .022, t - .025, q[..., 1]), step(t - .092, t - .090, q[..., 1]) * step(t - .083, t - .085, q[..., 1]))))
        covered = (up.max(1) < zb - .03) & (up.min(1) > (.16 if kneel else low + .06))
        if kneel:
            covered = (up.max(1) < zb - .03) & (up.min(1) > .14)
    v, t = belt(zb + .003, (.10, .10), .046)
    v = round_waist(v, (.011 if who['dress'] == 'wrap' else .016) + np.hypot(v[:, 0] - .008, v[:, 1]) - .10)
    parts.append(dict(v=v, t=t, rgb=trim * (.94 + .06 * np.sin(v[:, 2] * 500))[:, None], name='belt'))
    if woman or who.get('shoulder'):  # cloth wound over the chest, its end drawn over the left shoulder
        m = core & (up.min(1) > K * .66) & (up.max(1) < K * 1.03) & (side.max(1) < .215)
        wv, wt, _ = refine(P, faces[m], B.uv[B.fuv[m]], 2)
        rv, _, _ = refine(B.v, faces[m], B.uv[B.fuv[m]], 2)
        x, y, z = rv.T
        flat_ = soften(wv, wt, 60)
        chest = step(K * .690, K * .697, z) * step(K * .905, K * .898, z + .02 * np.abs(y)) * step(.166, .158, np.abs(y) + .25 * np.maximum(0, z - K * .84)) if woman else 0 * z
        a = np.arctan2(.33 * K / 1.46, .22)
        along = (z - K * .845) * np.cos(a) - (y - .015) * np.sin(a)  # from the right hip up to the left shoulder
        sash = step(.068, .063, np.abs(along)) * step(K * .690, K * .697, z)
        crease = np.where(sash > .5, np.sin(along * 330 + 1.5 * smooth_noise(rv, 5, 4)), np.sin(z * 170 + 14 * y + 2.2 * smooth_noise(rv, 5, 2)))
        on = np.maximum(chest, sash)
        mix = (.75 * on * step(.19, .15, np.abs(y)))[:, None]
        base = wv * (1 - mix) + np.maximum(flat_ - wv, -9) * mix + wv * mix
        N = normals(base, wt)
        lift = np.maximum(0, ((wv - base) * N).sum(1))  # never inside the body
        off = np.where(on > .02, lift + .009 * on + .006 * sash + .0017 * crease * on, 0) - .010 * (1 - on)
        c1, c2 = np.array(who.get('wrap', who['cloth']), float), np.array(who.get('sash', who['cloth']), float)
        edge = np.exp(-((np.abs(along) - .054) / .005) ** 2) * sash
        rgb = (c1 * (1 - sash[:, None]) + c2 * sash[:, None]) * (.93 + .07 * crease)[:, None]
        rgb = rgb * (1 - edge[:, None]) + trim * edge[:, None]
        wide = (np.abs(along) < .080) & (z > K * .68) | (woman & (z > K * .68) & (z < K * .925) & (np.abs(y) < .178))
        wt = wt[wide[wt].any(1)]
        used, wt = np.unique(wt, return_inverse=True)
        parts.append(dict(v=(base + N * off[:, None])[used], t=wt.reshape(-1, 3), rgb=rgb[used], name='wrap'))
        if woman:
            covered |= (up.min(1) > K * .715) & (up.max(1) < K * .865) & (side.max(1) < .150)

    # ---------- skin ----------
    skin = np.clip(np.asarray(face_image(who['skin']).convert('RGB')).astype(float) * np.array(who['tan']), 0, 255)
    wrist = np.minimum(*(np.linalg.norm(B.v - B.head[B.names.index('wrist.' + s)], axis=1) for s in 'LR'))
    ez = (B.head[B.names.index('eye.L')][2] + B.head[B.names.index('eye.R')][2]) / 2
    m = core & ~covered & ~((up.min(1) >= ez - .256 * who['tall'] / 1.7356) & (side.max(1) < .168))
    m &= ~((side.min(1) > .305) & (wrist[faces].max(1) < .264))
    bv, bt, buv = refine(P, faces[m], B.uv[B.fuv[m]], 2)
    parts.append(dict(v=bv, t=bt, uv=buv, img=skin, name='body'))
    m = (side.min(1) > .30) & (wrist[faces].max(1) < .27) & core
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
    grip = lambda s: (end.at('finger3-2.' + s) + end.at('finger3-3.' + s) + end.at('wrist.' + s) * .6 + end.at('finger2-2.' + s) * .8 + end.at('finger1-3.' + s) * .6) / 4.0
    mid = (end.at('finger3-2.L') + end.at('finger3-2.R')) / 2

    def stick(a, b, ra, rb, rgb):
        v, t = rod(a, b, ra, rb)
        parts.append(dict(v=v, t=t, rgb=np.tile(np.array(rgb, float), (len(v), 1)), name='carried'))

    if who.get('carry') == 'pestle':
        x, y = ((grip('L') + grip('R')) / 2)[:2]
        L = [(.42, .036), (.62, .045), (.90, .040), (1.0, .021), (1.32, .021), (1.42, .040), (1.76, .045), (1.80, .030)]
        for (a, ra), (b, rb) in zip(L, L[1:]):
            stick((x, y, a), (x, y, b), ra, rb, (134, 100, 70))
    elif who.get('carry') == 'basket':
        parts.append(turned(BASKET, mid + [.075, 0, -.055], (178, 146, 96), .10))
        rng = np.random.default_rng(3)
        for i in range(9):  # citrus from the garden
            a, r = rng.uniform(0, 6.3), .105 * np.sqrt(rng.uniform())
            v, f = shell([(.001, -.031), (.018, -.026), (.030, -.010), (.031, .006), (.021, .024), (.001, .030)], 24)
            parts.append(dict(v=v + mid + [.075 + np.cos(a) * r, np.sin(a) * r, .070 + .02 * (i % 3)], t=tris(f), rgb=np.tile(np.array((126 + 9 * i, 140, 52), float), (len(v), 1)), name='carried'))
    elif who.get('carry') == 'tools':  # an iron chisel and a wooden mallet
        a, b = grip('L'), grip('R')
        stick(a + [-.075, 0, .012], a + [.095, 0, -.004], .0085, .0085, (96, 92, 92))
        stick(a + [.095, 0, -.004], a + [.130, 0, -.007], .0085, .0050, (150, 148, 146))
        d = np.array([.25, .0, .97])
        stick(b - d * .07, b + d * .13, .012, .013, (140, 104, 70))
        stick(b + d * .13 - [.0, 0, 0], b + d * .255, .036, .040, (122, 86, 56))
    elif who.get('carry') == 'lotus':
        g = (grip('L') + grip('R')) / 2
        for y, lean, h in ((-.018, -.10, .30), (.0, .02, .36), (.018, .13, .28)):
            tip = g + [.06, y + lean, h]
            stick(g + [-.02, y, -.16], tip, .0040, .0034, (104, 122, 72))
            v, f = shell([(.001, -.004), (.014, .004), (.022, .022), (.020, .044), (.010, .064), (.001, .074)], 40, lambda a: .07 * np.abs(np.cos(a * 4)))
            tone = np.array((232, 190, 196), float) * (1 - .25 * step(.05, .0, v[:, 2]))[:, None] + np.array((-20, 20, -20)) * step(.02, .0, v[:, 2])[:, None]
            parts.append(dict(v=v + tip, t=tris(f), rgb=tone, name='carried'))
    elif who.get('carry') == 'ladle':  # half a coconut shell on a stick
        g = grip('R')
        d = np.array([.62, .05, -.78])
        stick(g - d * .10, g + d * .30, .0075, .0065, (150, 118, 80))
        v, f = shell([(.001, -.030), (.026, -.024), (.042, -.006), (.046, .012), (.043, .012), (.038, -.004), (.022, -.020), (.001, -.025)], 40)
        parts.append(dict(v=v + g + d * .315 + [.012, 0, .004], t=tris(f), rgb=np.tile(np.array((92, 66, 48), float), (len(v), 1)), name='carried'))
    for s in who.get('bracelets', ()):  # a plain ring at the wrist
        a, c = end.at('wrist.' + s), end.at('lowerarm02.' + s)
        d = (c - a) / np.linalg.norm(c - a)
        v, t = rod(a + d * .030, a + d * .044, .031, .032, 40)
        parts.append(dict(v=v, t=t, rgb=np.tile(np.array((206, 164, 84), float), (len(v), 1)), name='ring'))

    drop = P[np.unique(faces[core]), 2].min()
    for p in parts:  # stand on the ground
        for key in ('surf', 'sheet'):
            if key in p:
                p[key] = (p[key][0] - [0, 0, drop], *p[key][1:])
        if 'v' in p:
            p['v'] = p['v'] - [0, 0, drop]
    print(name, 'hands', (grip('L') - [0, 0, drop]).round(3), (grip('R') - [0, 0, drop]).round(3), flush=True)
    return parts


DOWN = {'L': ((-.02, .07, -.28), (.09, .225, .86)), 'R': ((-.02, -.07, -.28), (.09, -.225, .86))}
HOLD = {'L': ((.02, .085, -.27), (.255, .110, 1.08)), 'R': ((.02, -.085, -.27), (.255, -.110, 1.08))}
POUND = {'L': ((.13, .10, -.20), (.345, .055, 1.30)), 'R': ((.10, -.10, -.24), (.340, -.055, 1.09))}
CARVE = {'L': ((.16, .06, -.19), (.40, .05, 1.36)), 'R': ((.12, -.15, -.12), (.25, -.17, 1.44))}
CARVE2 = {'L': ((.16, .06, -.20), (.41, .04, 1.18)), 'R': ((.12, -.15, -.14), (.26, -.17, 1.27))}
WEAVE = {'L': ((.13, .10, -.24), (.40, .150, .93)), 'R': ((.13, -.10, -.24), (.40, -.150, .93))}
STIR = {'L': ((.05, .10, -.26), (.30, .100, .86)), 'R': ((.15, -.07, -.21), (.42, -.060, 1.04))}
OFFER = {'L': ((.05, .10, -.26), (.265, .030, 1.17)), 'R': ((.05, -.10, -.26), (.265, -.030, 1.12))}
TALK = {'L': DOWN['L'], 'R': ((.05, -.10, -.25), (.30, -.16, 1.16))}
CUP, FLAT, UPR = {'L': (0, 1, .5), 'R': (0, -1, .5)}, {'L': (1, 0, .1), 'R': (1, 0, .1)}, {'L': (0, 0, 1), 'R': (0, 0, 1)}
BASE = dict(hair=(33, 28, 27), grip={'L': .3, 'R': .3}, palm=FLAT, seed=1, tan=(.70, .55, .44), age=.3, trim=(150, 62, 44))
SKIN = 'skin_{}_asian_{}.jpg'
YM, MM, OM, YF, MF = SKIN.format('young', 'male'), SKIN.format('middleage', 'male'), SKIN.format('old', 'male'), SKIN.format('young', 'female'), SKIN.format('middleage', 'female')
PEOPLE = {
    'pounder': dict(BASE, sex='female', skin=YF, tall=1.52, dress='wrap', low=.10, cloth=(112, 58, 52), flower=(196, 158, 104), trim=(206, 176, 120), wrap=(196, 172, 128), sash=(196, 172, 128), arms=POUND, palm=UPR, grip={'L': .8, 'R': .8}, carry='pestle', nod=.18, step=.03, seed=7, tan=(.74, .58, .47), face={'head/head-round': .4}),
    'weaver': dict(BASE, sex='female', skin=MF, tall=1.50, age=.55, hair=(58, 52, 50), dress='wrap', kneel=True, lean=.10, low=.10, cloth=(62, 78, 92), band=(178, 158, 118), trim=(178, 158, 118), wrap=(222, 212, 188), sash=(150, 74, 56), arms=WEAVE, grip={'L': .35, 'R': .35}, nod=.22, seed=12, tan=(.72, .57, .47), face={'head/head-oval': .4}),
    'farmer': dict(BASE, sex='male', skin=YM, tall=1.62, dress='hips', cloth=(214, 200, 168), trim=(142, 58, 44), arms=HOLD, palm=CUP, grip={'L': .35, 'R': .35}, carry='basket', step=.05, tan=(.62, .47, .37), face={'nose/nose-scale-vert-incr': .3}),
    'cook': dict(BASE, sex='male', skin=OM, tall=1.58, age=.85, hair=(128, 122, 116), dress='hips', kneel=True, lean=.13, cloth=(150, 120, 88), trim=(112, 84, 62), arms=STIR, palm={'L': (1, 0, .1), 'R': (.3, .5, .8)}, grip={'L': .25, 'R': .8}, carry='ladle', nod=.22, seed=5, tan=(.62, .50, .41)),
    'carver': dict(BASE, sex='male', skin=MM, tall=1.61, age=.45, dress='hips', cloth=(176, 160, 132), trim=(96, 78, 66), arms=CARVE, palm=UPR, grip={'L': .85, 'R': .85}, carry='tools', nod=-.02, step=.06, seed=3, tan=(.60, .46, .36), face={'head/head-square': .3}),
    'carver2': dict(BASE, sex='male', skin=YM, tall=1.60, age=.1, dress='hips', kneel=True, lean=.03, cloth=(128, 66, 50), trim=(206, 178, 126), arms=CARVE2, palm=UPR, grip={'L': .85, 'R': .85}, carry='tools', nod=.03, seed=9, tan=(.64, .49, .39), face={'head/head-oval': .5}),
    'noble': dict(BASE, sex='male', skin=MM, tall=1.65, age=.4, dress='wrap', low=.24, folds=6, cloth=(134, 46, 44), flower=(214, 172, 94), trim=(212, 170, 92), shoulder=True, sash=(228, 216, 188), arms=TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, rings=(214, 172, 88), pin=(214, 172, 88), bracelets='LR', knot=1.12, turn=.15, seed=4, tan=(.76, .60, .49), face={'nose/nose-scale-vert-incr': .3, 'head/head-oval': .4}),
    'lady': dict(BASE, sex='female', skin=YF, tall=1.53, dress='wrap', low=.05, folds=6, cloth=(84, 96, 76), flower=(222, 198, 138), trim=(214, 176, 104), wrap=(232, 218, 190), sash=(172, 86, 70), arms=OFFER, palm=UPR, grip={'L': .75, 'R': .75}, carry='lotus', rings=(214, 172, 88), pin=(214, 172, 88), bracelets='LR', knot=1.15, nod=.06, seed=8, tan=(.80, .65, .54), face={'head/head-oval': .6}),
}
P0.PEOPLE, P0.build = PEOPLE, build

if __name__ == '__main__':
    P0.main(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
