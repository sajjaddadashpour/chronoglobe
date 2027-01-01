"""The people of the festival night, used by people.py: the king, his old minister, captains, dancers, the women with lamps, players, wrestlers, guards and guests.

What Paes saw, about 1520: the king "clothed in white cloths embroidered with many roses in gold", on his head a cap of brocade; women with tall caps and so much gold and so many pearls that
others had to hold up their arms, each with a vessel of gold and a lighted lamp in her hands; wrestlers; dancing-women with jewels; men with shields; Brahmans who fanned the king
with horses' tails. Faces, builds, colours, poses and every pattern are ours. The king is not a portrait: Paes calls him of middle height, more fat than thin, with the marks of smallpox.
"""
import numpy as np

GOLD, PEARL, RUBY = (226, 168, 66), (244, 236, 220), (168, 24, 40)
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))  # noqa: E731


def figured(img, rgb, size=.5, second=None):
    """Roses and small leaves woven into plain linen: the same picture, four flowers to a piece."""
    n = img.shape[0]
    y, x = np.mgrid[0:n, 0:n] / n
    out = img.copy()
    for cx, cy, s in ((.25, .25, 1.), (.75, .75, 1.), (.75, .25, .42), (.25, .75, .42)):
        u, v = (x - cx + .5) % 1 - .5, (y - cy + .5) % 1 - .5
        r, a = np.hypot(u, v) / (size * .36 * s), np.arctan2(v, u)
        out_ = step(.06, -.02, r - (.80 + .18 * np.abs(np.cos(a * 4))))
        line = step(.05, .02, np.abs(r - .52 - .10 * np.abs(np.cos(a * 4 + .8)))) + step(.16, .10, r)
        k = (out_ * (1 - .62 * np.clip(line, 0, 1)))[..., None]
        out = out * (1 - k) + np.array(rgb if s == 1 or second is None else second, float) * k
    return out


def around(B, P, height, off=.006, n=72, inner=.155):
    """A line that lies on the trunk: height(angle) in metres, angle nought in front."""
    core = np.unique(B.faces[(B.faces < B_INNER).all(1)])
    core = core[np.abs(B.v[core, 1]) < inner]
    q = P[core]
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    z = np.array([height(k) for k in a])
    mid = np.array([np.median(q[np.abs(q[:, 2] - z.mean()) < .05, 0]), 0.])
    way, rad = np.arctan2(q[:, 1], q[:, 0] - mid[0]), np.hypot(q[:, 0] - mid[0], q[:, 1])
    r = np.array([rad[(np.abs(q[:, 2] - h) < .018) & (np.abs(np.angle(np.exp(1j * (way - k)))) < .22)].max(initial=.0) for h, k in zip(z, a)])
    r[r == 0] = np.median(r)
    r = np.minimum(r, np.median(r) * 1.28)
    for _ in range(3):
        r = np.maximum(r, (np.roll(r, 1) + np.roll(r, -1)) / 2)
    L = np.stack([mid[0] + np.cos(a) * (r + off), np.sin(a) * (r + off), z], 1)
    return np.concatenate([L, L[:1]])


B_INNER = 1 << 30


def seated(parts, who, tris):
    """Cut the figure at the hips, set it down, and lay the cloth over crossed legs (after todaiji/people.py)."""
    K = who['tall']
    cut, down, out = .52 * K, .52 * K - .15, []
    for p in parts:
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
    R = .25 + .10 * step(2.3, .9, np.abs(a)) + .27 * knee
    r = .10 + (R - .10) * t
    z = np.interp(t, [0, .30, .60, .88, .97, 1], [.235, .225, .185, .115, .045, .004]) * (1 - .12 * knee * (t > .5))
    q = np.stack([np.cos(a) * r - .015, np.sin(a) * r, z], 2).reshape(-1, 3)
    fold = np.sin(a * 13 + 2.5 * np.sin(a * 3) + t * 3) * step(.25, .8, t) + .6 * np.sin(a * 29 + t * 2) * step(.6, 1, t)
    q = q + np.stack([np.cos(a), np.sin(a), np.full_like(a, .6)], 2).reshape(-1, 3) * (.009 * fold).reshape(-1, 1)
    i = np.arange(180 * 59)
    e = i // 180 * 180 + (i + 1) % 180
    rgb = np.tile(np.array(who['linen'], float), (len(q), 1)) * (1 + .05 * fold).reshape(-1, 1)
    if who.get('figure'):
        s, h = (a / .30 + np.floor(t * 4.5) * .5) % 1 - .5, (t * 4.5) % 1 - .5
        d = np.hypot(s * .9, h)
        m = (step(.34, .28, d - .05 * np.cos(np.arctan2(h, s) * 5)) * (1 - .6 * step(.05, .02, np.abs(d - .19)))).reshape(-1, 1)
        rgb = rgb * (1 - m) + np.array(who['figure'], float) * m
    b = step(.94, .955, t).reshape(-1, 1)
    rgb = rgb * (1 - b) + np.array(who.get('border', GOLD), float) * b
    out.append(dict(v=q, t=tris(np.stack([i, e, e + 180, i + 180], 1)), rgb=np.clip(rgb, 0, 255), name='lapcloth'))
    return out


def dress(parts, who, B, end, P, drop, put, k, F, N):
    """Everything that is worn or held on this night."""
    global B_INNER
    B_INNER = N.INNER
    new, K = [], B.at('neck01')[2]
    tube = F.tube
    if who.get('figure'):
        for p in parts:
            if p.get('img') is not None and p.get('name') in ('skirt', 'tunic'):
                p['img'] = figured(p['img'], who['figure'])
                p['trim'] = np.array(who.get('border', GOLD), float)
    n = who.get('gold', 0)
    if n:
        lines = [around(B, P, lambda a, s=s, h=h: K * h - s * (.5 + .5 * np.cos(a)) ** 1.4 * K, .007 + .002 * i) for i, (h, s) in enumerate(((1.005, .030), (1.000, .075), (.992, .135), (.985, .21))[:min(n, 4)])]
        for i, L in enumerate(lines):
            new.append(tube(L, .0042 + .0012 * (i == 0), GOLD if i != 2 else PEARL, 'chain', 7))
            for j in range(0, len(L) - 1, 2 if i else 1):
                if np.cos(j / (len(L) - 1) * 2 * np.pi) > -.3:
                    p, d = L[j], L[(j + 1) % (len(L) - 1)] - L[j]
                    d = d / (np.linalg.norm(d) + 1e-9)
                    new.append(tube([p - d * .007 - [0, 0, .005], p - [0, 0, .006], p + d * .007 - [0, 0, .005]], [.002, .0075, .002], (PEARL, GOLD, GOLD, PEARL)[i] if j % 4 else RUBY, 'bead', 5))
        hip = around(B, P, lambda a: K * .690 - .012 * np.cos(a) * K, .024)
        new.append(tube(hip, .0085, GOLD, 'chain', 8))
        for s in 'LR':
            w, e, u = end.at('wrist.' + s), end.at('lowerarm01.' + s), end.at('upperarm01.' + s)
            for a, b, ts, r in ((e, w, (.80, .86, .92)[:n], .034), (u, e, (.55, .62)[:max(1, n - 1)], .049)):
                d = (b - a) / np.linalg.norm(b - a)
                x = np.cross(d, [0, 0, 1.])
                x = x / (np.linalg.norm(x) + 1e-9)
                y = np.cross(d, x)
                c = np.linspace(0, 2 * np.pi, 31)
                for t in ts:
                    new.append(tube(a + (b - a) * t + (np.cos(c)[:, None] * x + np.sin(c)[:, None] * y) * r * k * (1.06 if r < .04 else 1.0), .0058, GOLD, 'chain', 7))
        for s in (1, -1):  # ear rings
            c = np.linspace(0, 2 * np.pi, 20)
            new.append(tube(put(np.stack([-.088 + .017 * np.cos(c), 0 * c + s * .084, -.058 + .022 * np.sin(c)], 1)), .0046, GOLD, 'chain', 6))
        if who['sex'] == 'female' and not who.get('cone'):  # a chain on the parting
            s = np.linspace(0, 1, 16)
            new.append(tube(put(np.stack([.012 - .15 * s, 0 * s, .062 + .085 * np.sin(s * 2.2)], 1)), .0042, GOLD, 'chain', 6))
    at = lambda *n_: np.mean([end.at(x) for x in n_], 0)  # noqa: E731
    fist = {s: (end.at('finger3-2.' + s) + end.at('finger3-3.' + s) + end.at('wrist.' + s) * .6 + end.at('finger2-2.' + s) * .8 + end.at('finger1-3.' + s) * .6) / 4 for s in 'LR'}
    what, a, b = who.get('carries'), fist['L'], fist['R']
    if what == 'lampbowl':  # a vessel of gold with a lighted lamp
        c = (a + b) / 2 + [.015, 0, -.005]
        prof = [(.001, 0), (.045, .004), (.050, .015), (.022, .030), (.030, .045), (.085, .075), (.108, .115), (.100, .150), (.070, .168), (.078, .182), (.086, .184), (.060, .176), (.001, .170)]
        q = N.turned(prof, c, GOLD)
        q['name'] = 'vessel'
        new.append(q)
        s = np.linspace(0, 1, 12)
        new.append(tube(c + np.stack([0 * s + .004 * np.sin(s * 5), 0 * s, .172 + .105 * s], 1), .021 * np.sin(np.pi * np.clip(s * .86 + .10, 0, 1)) ** 1.2 + .0006, (255, 236, 168), 'light', 10))
    if what == 'whisk':  # the tail of a white horse or yak on a golden handle
        d = np.array([.35, .0, .94])
        new.append(tube([b - d * .09, b, b + d * .14, b + d * .17], [.010, .012, .012, .018], GOLD, 'handle', 10))
        s = np.linspace(0, 1, 22)
        for i in range(7):
            t = i * 2.4
            new.append(tube(b + d * .16 + np.stack([.25 * s + .020 * np.cos(t) * s, .05 * np.sin(t) * s, .20 * s - .42 * s ** 2.2], 1), .024 * np.sin(np.pi * np.clip(s * .8 + .14, 0, 1)) + .002, (240, 234, 218), 'tail', 9))
    if what == 'horn':  # a long curved horn of brass
        m = put([[.045, 0, -.062]])[0]
        s = np.linspace(0, 1, 46)
        way = m + np.stack([.10 * s + .62 * np.sin(s * 1.9), 0 * s - .03 * s, .02 - .10 * np.sin(s * 3.1) + 1.02 * s ** 2.2], 1)
        new.append(tube(way, np.interp(s, [0, .03, .6, .93, 1], [.016, .009, .022, .050, .088]), (204, 150, 62), 'horn', 18))
        for t in (10, 20, 30, 40):
            new.append(tube(way[t:t + 2], np.interp(s[t], [0, .03, .6, .93, 1], [.016, .009, .022, .050, .088]) + .008, GOLD, 'chain', 14))
    if what == 'drum':  # a barrel drum across the body, beaten at both ends
        c = np.array([(a[0] + b[0]) / 2 - .01, 0, (a[2] + b[2]) / 2 - .01])
        s = np.linspace(-1, 1, 30)
        half = max(.24, (a[1] - b[1]) / 2 - .030)
        r = np.interp(np.abs(s), [0, .5, .96, 1], [.145, .135, .098, .03])
        new.append(tube(c + np.stack([0 * s, s * half, 0 * s], 1), r, (142, 62, 40), 'drum', 40))
        for q in (-.93, .93):
            w = np.linspace(0, 2 * np.pi, 40)
            new.append(tube(c + np.stack([np.cos(w) * .104, 0 * w + q * half, np.sin(w) * .104], 1), .010, (226, 206, 168), 'strap', 7))
        w = np.linspace(0, 1, 97)
        new.append(tube(c + np.stack([np.cos(w * 50) * (.108 + .042 * np.sin(np.pi * ((w * 8 * 2) % 1))), (np.abs(((w * 8) % 1) * 2 - 1) * 2 - 1) * half * .90, np.sin(w * 50) * (.108 + .042 * np.sin(np.pi * ((w * 8 * 2) % 1)))], 1), .0040, (226, 206, 168), 'strap', 5) if False else
                   tube(c + np.stack([np.cos(w[:40] * 15.2) * .152, 0 * w[:40], np.sin(w[:40] * 15.2) * .152], 1), .008, GOLD, 'strap', 7))
        sh = around(B, P, lambda a_: K * .99 - .40 * K * (.5 + .5 * np.cos(a_)) ** .8, .012)
        new.append(tube(sh, .012, (206, 60, 44), 'strap', 7))
    if what == 'shield':  # a round shield on the left arm and a spear in the right hand
        u, h = np.meshgrid(np.linspace(0, 2 * np.pi, 61), np.linspace(0, 1, 22))
        c = (end.at('lowerarm01.L') + end.at('wrist.L')) / 2 + [.075, .03, 0]
        R = .27
        q = np.stack([.085 * (1 - h ** 2), R * h * np.cos(u), R * h * np.sin(u)], 2)
        t = np.deg2rad(18)
        q = np.stack([q[..., 0] * np.cos(t) - q[..., 1] * np.sin(t), q[..., 0] * np.sin(t) + q[..., 1] * np.cos(t), q[..., 2]], 2).reshape(-1, 3) + c
        i = (np.arange(60) + np.arange(21)[:, None] * 61).ravel()
        f = np.concatenate([np.stack([i, i + 61, i + 62], 1), np.stack([i, i + 62, i + 1], 1)])
        f = f if (N.normals(q, f)[:, 0]).sum() > 0 else f[:, ::-1]
        ring = np.maximum(step(.05, .02, np.abs(h - .93)), np.maximum(step(.05, .02, np.abs(h - .30)), step(.10, .05, np.hypot(h * np.cos(u * 1) - .62 * np.cos(np.round(u / (np.pi / 3)) * np.pi / 3), h * np.sin(u) - .62 * np.sin(np.round(u / (np.pi / 3)) * np.pi / 3))))).reshape(-1, 1)
        rgb = np.array((126, 30, 34), float) * (1 - ring) + np.array(GOLD, float) * ring
        new.append(dict(v=np.concatenate([q, q - [.008, 0, 0]]), t=np.concatenate([f, f[:, ::-1] + len(q)]), rgb=np.concatenate([rgb, rgb * .6]), name='shield'))
        new.append(tube([[b[0], b[1], P[:, 2].min() + .01], b, [b[0], b[1], K + .62], [b[0], b[1], K + .64]], [.013, .014, .012, .016], (124, 78, 48), 'spear', 9))
        new.append(tube([[b[0], b[1], K + .62], [b[0], b[1], K + .70], [b[0], b[1], K + .90]], [.010, .034, .002], (200, 198, 192), 'spear', 8))
    if who.get('blooms'):  # a long garland of flowers
        L = around(B, P, lambda q_: K * .995 - .36 * K * (.5 + .5 * np.cos(q_)) ** 1.1, .020, 90)
        for j in range(90):
            p = L[j]
            new.append(tube([p - [0, 0, .010], p, p + [0, 0, .010]], [.006, .017, .006], ((236, 150, 46), (244, 238, 220), (236, 150, 46), (206, 70, 60))[j % 4], 'garland', 6))
    if who.get('cap'):  # the king's cap of brocade, with a band of jewels
        u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 73), np.linspace(0, 1, 40))
        r = np.interp(v, [0, .1, .45, .75, .92, 1], [1.05, 1.05, .90, .62, .34, 0])
        base = .040 - .030 * np.clip(-np.cos(u), 0, 1) * (1 - v)
        q = np.stack([-.088 + r * np.cos(u) * .101 - .03 * v ** 2, r * np.sin(u) * .083, base + .235 * v ** .92], 2).reshape(-1, 3)
        i = (np.arange(72) + np.arange(39)[:, None] * 73).ravel()
        f = np.concatenate([np.stack([i, i + 1, i + 74], 1), np.stack([i, i + 74, i + 73], 1)])
        m = ((np.abs(np.sin(u * 7 + v * 7)) * np.abs(np.sin(u * 7 - v * 7)) > .62) | (v < .14))[..., None]
        new.append(dict(v=put(q), t=f, rgb=np.where(m, np.array(GOLD, float), np.array((164, 34, 40.))).reshape(-1, 3), name='cone'))
        for j in range(14):
            w = j / 14 * 2 * np.pi
            c = put([[-.088 + np.cos(w) * .107, np.sin(w) * .089, .050 - .030 * max(0, -np.cos(w))]])[0]
            new.append(tube([c - [0, 0, .009], c, c + [0, 0, .009]], [.003, .010, .003], PEARL if j % 2 else RUBY, 'bead', 7))
    for p in new:
        p['v'] = p['v'] - drop
    return new


LOW = dict(chain=70, bead=14, vessel=420, light=40, lapcloth=1100, handle=40, tail=60, horn=260, drum=500, strap=120, shield=320, spear=40)


def cast(N, F, HIP, SARI, both, SKIN):
    """Who they are. HIP and SARI are the dress of the lake works."""
    young, grown, old = SKIN.format('young', 'male'), SKIN.format('middleage', 'male'), SKIN.format('old', 'male')
    palms = {'L': (0, -1, 0), 'R': (0, 1, 0)}
    fore = {'L': ((.08, .11, -.23), (.33, .075, 1.20)), 'R': ((.08, -.11, -.23), (.33, -.075, 1.20))}
    up = {'L': ((-.02, .22, .10), (.06, .24, 1.86)), 'R': ((.05, -.16, -.20), (.30, -.26, 1.30))}
    wide = {'L': ((.00, .24, -.02), (.12, .55, 1.52)), 'R': ((.04, -.14, -.22), (.26, -.06, 1.34))}
    high = {'L': ((-.02, .18, .16), (.02, .10, 2.00)), 'R': ((-.02, -.18, .16), (.02, -.10, 2.00))}
    grip = {'L': ((.14, .14, -.12), (.46, .16, 1.34)), 'R': ((.14, -.14, -.14), (.44, -.12, 1.18))}
    grip2 = {'L': ((.12, .16, -.16), (.42, .20, 1.10)), 'R': ((.14, -.12, -.12), (.46, -.10, 1.36))}
    beat = {'L': ((-.02, .15, -.24), (.20, .30, 1.06)), 'R': ((-.02, -.15, -.24), (.20, -.30, 1.06))}
    blow = {'L': ((.06, .13, -.22), (.30, .05, 1.40)), 'R': ((.06, -.13, -.20), (.27, -.03, 1.47))}
    arm = {'L': ((.06, .15, -.22), (.30, .16, 1.18)), 'R': ((.02, -.15, -.22), (.22, -.27, 1.16))}
    lap = {'L': ((.02, .16, -.24), (.28, .20, .92)), 'R': ((.03, -.15, -.23), (.33, -.14, 1.16))}
    DANCE = dict(SARI, low=.16, foot=(.300, .320), folds=22, gold=3, step=.10)
    return {
        'king': dict(HIP, tall=1.66, age=.45, build=(.10, .45), seed=61, skin=grown, sit=True, low=.10, linen=(244, 238, 224), cloth=(244, 238, 224), border=GOLD, figure=GOLD, wrap=True, hang=.01, cap=True, gold=3, arms=lap, palm={'L': (0, 0, -1), 'R': (.3, .4, 1)}, grip={'L': .2, 'R': .2}, tan=(.72, .67, .60), stubble=.30, face={'head/head-round': .5, 'nose/nose-hump-incr': .3, **both('cheek/cheek-volume-incr', .3)}),
        'minister': dict(HIP, tall=1.64, age=.92, build=(-.25, .10), seed=62, skin=old, dress='robe', low=.10, cut=dict(half=.33, sleeve=.50, folds=17, blouse=.014), linen=(240, 234, 220), belt=(196, 150, 70), sash=.040, cone=True, gold=2, arms=N.TALK, palm=N.OPEN, grip={'L': .3, 'R': .14}, turn=-.08, stubble=.5, hair=(206, 202, 196), tan=(.70, .65, .58), face={'head/head-age-incr': .4, 'nose/nose-hump-incr': .5}),
        'noble': dict(HIP, tall=1.69, age=.35, build=(.25, .15), seed=63, dress='robe', low=.18, cut=dict(half=.33, sleeve=.50, folds=19, blouse=.018), linen=(190, 60, 50), figure=(232, 184, 84), belt=(44, 104, 78), sash=.045, cone=True, gold=2, arms={'L': ((.10, .11, -.22), (.27, -.06, 1.22)), 'R': ((.10, -.11, -.22), (.25, .05, 1.17))}, palm={'L': (-1, 0, 0), 'R': (-1, 0, 0)}, grip={'L': .2, 'R': .2}, stubble=.34, tan=(.66, .60, .53), face={'head/head-square': .4}),
        'fanner': dict(HIP, tall=1.62, age=.30, build=(-.05, -.05), seed=64, low=.10, folds=13, linen=(240, 232, 212), cloth=(240, 232, 212), border=(196, 120, 52), wrap=True, narrow=.13, style='shaved', tuft=True, stubble=.05, carries='whisk', arms=blow, palm=palms, grip={'L': .2, 'R': .8}, tan=(.67, .61, .54), face={'head/head-oval': .5}),
        'dancer-a': dict(DANCE, tall=1.55, age=.10, build=(.15, -.30), seed=65, linen=(196, 40, 52), cloth=(196, 40, 52), figure=(236, 186, 80), border=GOLD, belt=(196, 40, 52), arms=up, palm={'L': (0, 0, 1), 'R': (1, 0, .2)}, grip={'L': .1, 'R': .15}, turn=.16, tan=(.64, .57, .50), face={'head/head-oval': .6, **both('eyes/eye-scale-incr', .4)}),
        'dancer-b': dict(DANCE, tall=1.53, age=.14, build=(.10, -.20), seed=66, linen=(30, 116, 88), cloth=(30, 116, 88), figure=(240, 200, 96), border=(206, 54, 60), belt=(206, 54, 60), arms=wide, palm={'L': (0, 0, 1), 'R': (1, 0, .3)}, grip={'L': .1, 'R': .15}, turn=-.14, tan=(.60, .53, .46), face={'head/head-heart': .4, **both('eyes/eye-scale-incr', .4)}),
        'dancer-c': dict(DANCE, tall=1.54, age=.06, build=(.05, -.25), seed=67, linen=(226, 142, 44), cloth=(226, 142, 44), figure=(178, 36, 60), border=(150, 30, 70), belt=(150, 30, 70), arms=high, palm=palms, grip={'L': .05, 'R': .05}, turn=.06, tan=(.67, .60, .53), face={'head/head-round': .4, **both('eyes/eye-scale-incr', .4)}),
        'lamp-a': dict(SARI, tall=1.54, age=.16, build=(.0, -.10), seed=68, linen=(150, 30, 72), cloth=(150, 30, 72), figure=(238, 196, 96), border=GOLD, belt=(150, 30, 72), low=.06, flowers=False, cone=True, gold=4, carries='lampbowl', arms=fore, palm=palms, grip={'L': .35, 'R': .35}, step=.05, tan=(.68, .61, .54), face={'head/head-oval': .5, **both('eyes/eye-scale-incr', .3)}),
        'lamp-b': dict(SARI, tall=1.51, age=.20, build=(.05, .05), seed=69, linen=(36, 84, 120), cloth=(36, 84, 120), figure=(240, 206, 110), border=(206, 60, 60), belt=(36, 84, 120), low=.06, flowers=False, cone=True, gold=4, carries='lampbowl', arms=fore, palm=palms, grip={'L': .35, 'R': .35}, step=.06, tan=(.62, .55, .48), face={'head/head-round': .5, **both('eyes/eye-scale-incr', .3)}),
        'drummer': dict(HIP, tall=1.63, age=.28, build=(.35, -.25), seed=70, linen=(232, 220, 190), figure=(200, 60, 48), low=.24, folds=12, hat='turban', hatcloth=(198, 52, 44), gold=1, carries='drum', arms=beat, palm={'L': (0, -1, 0), 'R': (0, 1, 0)}, grip={'L': .1, 'R': .1}, step=.06, tan=(.58, .51, .44), face={'head/head-oval': .3}),
        'hornblower': dict(HIP, tall=1.64, age=.40, build=(.30, -.10), seed=71, linen=(206, 150, 60), low=.28, folds=11, hat='turban', hatcloth=(232, 224, 200), gold=1, carries='horn', arms=blow, palm=palms, grip={'L': .75, 'R': .75}, nod=-.12, tan=(.56, .49, .42), face={**both('cheek/cheek-volume-incr', .5)}),
        'wrestler-a': dict(HIP, tall=1.72, age=.25, build=(1.0, .05), seed=72, linen=(176, 46, 40), low=.46, folds=6, foot=(.165, .185), arms=grip, palm={'L': (.2, -1, 0), 'R': (.2, 1, 0)}, grip={'L': .45, 'R': .45}, bow=.46, nod=-.25, step=.24, tan=(.55, .48, .41), face={'head/head-square': .5, 'nose/nose-width3-incr': .4}),
        'wrestler-b': dict(HIP, tall=1.69, age=.32, build=(1.0, .25), seed=73, linen=(44, 84, 110), low=.46, folds=6, foot=(.165, .185), arms=grip2, palm={'L': (.2, -1, 0), 'R': (.2, 1, 0)}, grip={'L': .45, 'R': .45}, bow=.50, nod=-.28, step=.26, style='shaved', tan=(.61, .54, .47), stubble=.3, face={'head/head-round': .5}),
        'shieldman': dict(HIP, tall=1.70, age=.30, build=(.65, -.15), seed=74, dress='robe', low=.36, cut=dict(half=.33, sleeve=.40, folds=13, blouse=.014), linen=(220, 196, 150), figure=(168, 48, 42), belt=(150, 36, 40), sash=.050, hat='turban', hatcloth=(168, 36, 40), carries='shield', arms=arm, palm={'L': (0, -1, 0), 'R': (0, 1, 0)}, grip={'L': .8, 'R': .8}, stubble=.4, tan=(.60, .53, .46), face={'head/head-square': .4, 'nose/nose-hump-incr': .3}),
        'lady': dict(SARI, tall=1.53, age=.30, build=(-.05, .20), seed=75, linen=(232, 196, 84), cloth=(232, 196, 84), border=(160, 34, 56), belt=(160, 34, 56), gold=2, arms=N.TALK, palm=N.OPEN, grip={'L': .3, 'R': .15}, tan=(.66, .59, .52), face={'head/head-oval': .4}),
        'guest': dict(HIP, tall=1.64, age=.42, build=(.10, .20), seed=76, skin=grown, low=.10, folds=13, linen=(236, 226, 204), cloth=(206, 92, 52), border=GOLD, wrap=True, hat='turban', hatcloth=(214, 166, 74), arms=PRAYING, palm={'L': (0, -1, 0), 'R': (0, 1, 0)}, grip={'L': .02, 'R': .02}, stubble=.3, tan=(.62, .55, .48), face={'head/head-round': .3}),
        'mahout': dict(HIP, tall=1.60, age=.30, build=(.25, -.35), seed=77, sit=True, low=.38, linen=(206, 60, 46), hat='turban', hatcloth=(236, 228, 206), arms=lap, palm={'L': (0, 0, -1), 'R': (0, 1, 0)}, grip={'L': .3, 'R': .7}, tan=(.54, .47, .40), face={'head/head-oval': .4}),
    }


PRAYING = {'L': ((.05, .10, -.25), (.235, .022, 1.17)), 'R': ((.05, -.10, -.25), (.235, -.022, 1.17))}
