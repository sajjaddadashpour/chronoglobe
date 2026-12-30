"""The people of Suwon in the 1790s: bodies from MakeHuman (CC0), dress cut and draped in Blender. Uses the processor only.

    python3 -m pip install bpy numpy pillow scipy
    python3 tools/places/hwaseong/people.py [name ... | pack]      # writes people.glb, people-colour.webp, people-form.webp
    python3 tools/places/look.py hwaseong out/ official --head      # a quick look at one head

Late Joseon dress: wide white trousers tied at the ankle under a jacket or a long coat; married men with a topknot, a headband of horsehair and, when dressed,
a black hat with a broad brim; women in a full skirt and a short jacket; unmarried young people with one long plait. In 1788 the king had forbidden the great
false plaits, so the women here wear a small knot. The guards' felt hat with a red tuft follows paintings of the time. Who wore what is a guess, and so are all
faces, builds and poses: they are nobody's portrait. Cutting, posing and draping are those of the Teotihuacan and Machu Picchu models.
PEOPLE_WORK: folder for unfinished work. HUMAN_PACK: a copy of the body data, if it is already on this computer.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('PEOPLE_WORK', os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-hwaseong'))
import numpy as np  # noqa: E402

_s = importlib.util.spec_from_file_location('belted', os.path.join(HERE, '..', 'machu-picchu', 'people.py'))
M = importlib.util.module_from_spec(_s)
_s.loader.exec_module(M)
A = M.A
P0 = T = A.P0  # T: the name look.py asks for
P0.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'hwaseong')
P0.WORK = A.WORK = os.environ['PEOPLE_WORK']
plain_head, plain_build, plain_skirt, plain_locks = A.head, A.build, A.skirt, A.H.locks
INK, STRAW, WOOD, IRON, HORSE = (34, 30, 30), (186, 158, 106), (142, 104, 66), (82, 78, 76), (30, 27, 27)


def locks(q, up=False, seed=1, **kw):
    """up: long hair drawn up on all sides to the crown, where the topknot is tied."""
    return A.H.combed(q, knot=(-.062, 0, .17), wave=.02, roll=.004, seed=seed) if up else plain_locks(q, seed=seed, **kw)


def skirt(z1, z0, waist, foot, folds, deep, **kw):
    """The chima: a wide sheet gathered under the breast, falling to the shoes."""
    if z1 - z0 < .55:
        return plain_skirt(z1, z0, waist, foot, folds, deep, **kw)
    return plain_skirt(z1 + .13, .035, (waist[0] + .030, waist[1] + .022), (.300, .310), 17, .026, seed=kw.get('seed', 1))


A.H.locks, A.skirt = locks, skirt
NOW, plain_fall = {}, A.fall


def puffed(who, h, crease=0.):
    """How far the trousers stand off the leg at height h (a share of the height of the neck). Less under a long coat."""
    full = .015 if who.get('long', 0) > .85 else .034
    return .007 + full * A.step(.066, .150, h) * (1 - .45 * A.step(.33, .56, h)) + min(.006, full * .28) * crease * A.step(.066, .11, h)


def fall(hit, faces, v, f, *a, log='', **kw):
    """A coat falls over the trousers, not over bare legs."""
    who, B = NOW.get('who'), NOW.get('B')
    if who and who['sex'] == 'male' and not who.get('kneel') and log.endswith('tunic'):
        core = (B.faces < A.INNER).all(1) & (np.abs(B.v[B.faces, 1]).max(1) < .26)
        h = B.v[:, 2] / B.at('neck01')[2]
        on = np.zeros(len(B.v))
        legs = np.unique(B.faces[core])
        on[legs] = (puffed(who, h) * A.step(.62, .56, h) * A.step(.05, .07, h))[legs]
        hit = [np.concatenate([p[:len(on)] + A.normals(p[:len(on)], A.tris(B.faces[core])) * on[:, None], p[len(on):]]) for p in hit]
    return plain_fall(hit, faces, v, f, *a, log=log, **kw)


A.fall = fall


def turned(profile, tone, at=(0, 0, 0), n=72, shine=0.):
    v, f = A.shell(profile, n)
    a = np.arctan2(v[:, 1], v[:, 0])
    return dict(v=v + np.array(at, float), t=A.tris(f), rgb=np.array(tone, float) * (1 + .05 * np.sin(a * 36) + shine * np.cos(a * 2))[:, None], name='cap')


def head(b, B, P, who):
    parts, E, k = plain_head(b, B, P, who)

    def put(p):
        p['v'] = P0.follow_head(b, B, p['v'] * k + E)
        parts.append(p)

    def cord(pts, r, tone):
        for m, n in zip(pts, pts[1:]):
            v, t = P0.rod(tuple(m), tuple(n), r, r, 8)
            put(dict(v=v, t=t, rgb=np.full((len(v), 3), tone, float), name='cap'))
    hat = who.get('hat')
    if who.get('locks', {}).get('up') and hat not in ('gat', 'straw'):  # the topknot, bound with a string
        put(turned([(.0215, .098), (.0150, .118), (.0160, .124), (.0225, .136), (.0235, .152), (.0170, .166), (.0005, .171)], who['hair'], (-.066, 0, 0), 40))
    if hat == 'gat':  # horsehair and split bamboo, lacquered: high crown, wide brim, tied under the chin
        put(turned([(.074, .064), (.205, .050), (.208, .054), (.081, .070), (.079, .078), (.0705, .196), (.062, .204), (.0005, .206)], HORSE, (-.078, 0, 0), 96, .10))
        for s in (1, -1):
            cord([(-.060, s * .080, .066), (-.058, s * .079, .0), (-.050, s * .066, -.060), (-.020, s * .030, -.108), (-.006, 0, -.118)], .0016, HORSE)
        cord([(-.006, 0, -.118), (.004, .004, -.200)], .0016, HORSE)
    elif hat == 'felt':  # the soldier's hat of pressed felt with a red tuft
        put(turned([(.078, .052), (.168, .058), (.172, .064), (.084, .066), (.080, .110), (.066, .146), (.036, .164), (.0005, .168)], (44, 38, 40), (-.076, 0, 0), 96))
        put(turned([(.0005, .160), (.014, .172), (.030, .168), (.034, .182), (.020, .204), (.0005, .214)], (176, 40, 34), (-.076, 0, 0), 30))
        put(turned([(.0835, .066), (.0850, .078), (.0830, .084)], (170, 44, 36), (-.076, 0, 0), 90))
        for s in (1, -1):
            cord([(-.060, s * .080, .056), (-.056, s * .078, .0), (-.046, s * .062, -.064), (-.014, 0, -.116)], .0020, (150, 44, 36))
    elif hat == 'straw':  # a farmer's broad hat of plaited reed
        put(turned([(.070, .058), (.205, .006), (.208, .012), (.120, .070), (.060, .116), (.0005, .150)], (190, 164, 112), (-.074, 0, 0), 96))
    if who.get('beard'):  # thin and long, as in portraits of the time
        rng = np.random.default_rng(who['seed'])
        for _ in range(60):
            y, l = rng.normal(0, .014), who['beard'] * rng.uniform(.55, 1.)
            cord([(.012 - 6 * y * y, y, -.098), (.018, y * 1.05 + rng.normal(0, .003), -.098 - l * .5), (.012, y * .8 + rng.normal(0, .005), -.098 - l)], .0008, who['hair'])
        for s in (1, -1):
            for _ in range(16):
                y = rng.uniform(.004, .024)
                cord([(.030 - y * .45, s * y, -.0545), (.028 - y * .7, s * (y + .010), -.066), (.016 - y * .5, s * (y + .014), -.082 - rng.uniform(0, .012))], .0007, who['hair'])
    return parts, E, k


def dress_up(name, who, parts):
    """Trousers, socks, collar, ribbon, plait and whatever is carried."""
    B = A.make_body(who)
    end = A.pose(B, who, 1.)
    P, core, K = end.posed(), (B.faces < A.INNER).all(1), B.at('neck01')[2]
    lift = P[np.unique(B.faces[core]), 2].min()
    P = P - [0, 0, lift]
    z0, more = B.v[:, 2], []

    def add(v, t, tone, name='tool'):
        more.append(dict(v=np.asarray(v, float), t=t, rgb=np.broadcast_to(np.array(tone, float), (len(v), 3)).copy(), name=name))

    def rod(a, b, ra, rb=None, tone=WOOD, n=16, flat=None, name='tool'):
        v, t = P0.rod(tuple(a), tuple(b), ra, ra if rb is None else rb, n)
        if flat is not None:
            c, f = v.mean(0), np.array(flat[0], float) / np.linalg.norm(flat[0])
            v = v - ((v - c) @ f)[:, None] * f * flat[1]
        add(v, t, np.array(tone, float) * (.95 + .05 * np.sin(v[:, 2:3] * 260 + v[:, :1] * 90)), name)
    if who['sex'] == 'male' or who.get('kneel'):  # wide trousers, tied at the ankle over padded socks
        limb = core & (np.abs(B.v[B.faces, 1]).max(1) < .26)
        for lo, hi, foot in ((.062, .60, False), (-1, .080, True)):
            m = limb & (z0[B.faces].min(1) > K * lo - .001) & (z0[B.faces].max(1) < K * (hi + (.13 if who.get('kneel') and not foot else 0)))
            uv = B.uv[B.fuv[m]]
            v, t, _ = A.refine(P, B.faces[m], uv, 2 if foot else 3)
            r, _, _ = A.refine(B.v, B.faces[m], uv, 2 if foot else 3)
            h, N = r[:, 2] / K, A.normals(v, t)
            if foot:  # a padded sock and a shoe of plaited straw, each one round shape without toes
                for side in (1, -1):
                    own = v[r[:, 1] * side > 0]
                    for top_, off, tone in ((9, .004, (226, 220, 206)), (.036, .0085, STRAW)):
                        lo_ = own[:, 2].min()
                        cv, ct = P0.hull(own[own[:, 2] - lo_ < top_])
                        add(cv + A.normals(cv, ct) * off, ct, np.array(tone, float) * (.92 + .08 * np.sin(cv[:, :1] * 700 + cv[:, 1:2] * 300)) if tone is STRAW else tone, 'hip')
            else:
                leg = np.arctan2(r[:, 0], np.abs(r[:, 1]) - .085)
                crease = np.sin(leg * 7 + 9 * h + 1.7 * A.smooth_noise(r, 9, who['seed'])) * .6 + np.sin(h * 95 + 3 * np.sin(leg * 2) + 2 * A.smooth_noise(r, 14, 3)) * np.exp(-((h - .11) / .07) ** 2)
                puff = puffed(who, h, crease)
                add(v + N * puff[:, None], t, np.array(who.get('baji', (222, 214, 196)), float) * (.93 + .07 * crease)[:, None] * np.where(np.abs(h - .070) < .006, .72, 1)[:, None], 'hip')
    top = next((p for p in parts if p['name'] == 'top'), None)
    if top is not None:  # sleeves to the wrist; those of a long coat hang down in a wide bag
        wide = who.get('bag', .0)
        for side, s_ in ((1, 'L'), (-1, 'R')):
            sh, wr = B.at('upperarm01.' + s_), B.at('wrist.' + s_)
            d = (wr - sh) / np.linalg.norm(wr - sh)
            along = (B.v - sh) @ d / np.linalg.norm(wr - sh)
            away = np.linalg.norm(B.v - sh - ((B.v - sh) @ d)[:, None] * d, axis=1)
            m = core & (away[B.faces].max(1) < .150) & ((B.v[B.faces, 1] * side).min(1) > .10) & (along[B.faces].min(1) > .16) & (along[B.faces].max(1) < 1.10)
            uv = B.uv[B.fuv[m]]
            v, t, _ = A.refine(P, B.faces[m], uv, 2)
            r, _, _ = A.refine(B.v, B.faces[m], uv, 2)
            u, N = (r - sh) @ d / np.linalg.norm(wr - sh), A.normals(v, t)
            crease = np.sin(u * 46 + 3 * np.sin(np.arctan2(N[:, 2], N[:, 0])) + 2 * A.smooth_noise(r, 12, who['seed']))
            off = .013 + .012 * A.step(.2, .6, u) + .0032 * crease
            fore = end.at('wrist.' + s_) - end.at('lowerarm01.' + s_)
            fore = fore / np.linalg.norm(fore)
            down = np.array([-.30, 0, -1.])
            down = down - fore * (down @ fore)
            down /= np.linalg.norm(down)
            v = v + N * off[:, None] + down * (np.clip(N @ down + .1, 0, 1) ** .7 * A.step(.30, .85, u) * wide)[:, None]
            over = (v - end.at('wrist.' + s_) + [0, 0, lift]) @ fore + .012  # one clean edge at the cuff
            v = v - np.where(u > .6, np.clip(over, 0, None), 0)[:, None] * fore
            add(v, t, np.array(who['tunic'], float) * (.95 + .05 * crease)[:, None], 'sleeve')
    if top is not None and not who.get('kneel'):
        S = top['surf'][0]

        def front(y, z, r=.022):
            m = (np.abs(S[:, 1] - y) < r) & (np.abs(S[:, 2] - z) < r)
            return S[m, 0].max() if m.any() else None

        def strip(pts, wide, tone, off=.004):  # a flat band that lies on the cloth
            rows = []
            for i, (y, z) in enumerate(pts):
                x = front(y, z)
                if x is None:
                    continue
                a, b = np.array(pts[max(0, i - 1)]), np.array(pts[min(len(pts) - 1, i + 1)])
                d = (b - a) / (np.linalg.norm(b - a) + 1e-9)
                rows.append([(x + off + o, y - d[1] * u * wide / 2, z + d[0] * u * wide / 2) for u, o in ((-1, -.003), (-.8, .002), (.8, .002), (1, -.003))])
            if len(rows) < 2:
                return
            v = np.array(rows).reshape(-1, 3)
            i = np.arange(3) + np.arange(len(rows) - 1)[:, None] * 4
            t = A.tris(np.stack([i, i + 1, i + 5, i + 4], 2).reshape(-1, 4))
            up_ = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])[:, 0].sum() > 0
            add(v, t if up_ else t[:, ::-1], tone, 'belt')
        neck, knot = K + .005, (-.050, K - .185)
        line = lambda a, b, n=14: [(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u) for u in np.linspace(0, 1, n)]
        strip(line((.060, neck), knot), .034, who.get('collar', (238, 234, 224)), .0045)
        strip(line((-.060, neck), (.012, K - .120)), .034, who.get('collar', (238, 234, 224)))
        rib = who.get('ribbon', who.get('collar', (238, 234, 224)))
        for dy, l in ((-.012, .30), (.016, .24)) if who['sex'] == 'male' else ((-.012, .13), (.016, .10)):
            strip([(knot[0] + dy * (1 + u * 1.5) + .004 * np.sin(u * 7), knot[1] - u * l) for u in np.linspace(0, 1, 16)], .030, rib, .007)
        strip(line((knot[0] - .012, knot[1] + .010), (knot[0] + .050, knot[1] - .006), 6), .020, rib, .010)
    E = (end.at('eye.L') + end.at('eye.R')) / 2 - [0, 0, 0]
    base = end.posed()[np.unique(B.faces[core]), 2].min()
    E, k = E - [0, 0, base], who['tall'] / 1.7356
    if who.get('plait'):  # one long plait down the back with a ribbon
        S = top['surf'][0]
        p, last = [E + k * np.array([-.150, 0, -.045]), E + k * np.array([-.155, 0, -.10])], None
        for z in np.arange(p[-1][2] - .03, p[-1][2] - who['plait'], -.012):
            m = (np.abs(S[:, 1]) < .03) & (np.abs(S[:, 2] - z) < .02)
            x = S[m, 0].min() - .016 if m.any() else p[-1][0]
            p.append(np.array([min(x, p[-1][0] + .004), 0, z]))
        for i, (a, b) in enumerate(zip(p, p[1:])):
            r, tail = .0165 * (1 - .35 * i / len(p)), i > len(p) - 9
            q = .0045 * np.sin(i * 1.55) if i > 1 and not tail else 0
            rod(a + [0, q, 0], b + [0, -q, 0], r * (1.12 if i % 2 else .9), r * (.9 if i % 2 else 1.12), (178, 42, 44) if tail else who['hair'], 12, name='cap')

    def grip(s):
        return (end.at('finger3-2.' + s) + end.at('finger3-3.' + s) + end.at('wrist.' + s) * .6 + end.at('finger2-2.' + s) * .8 + end.at('finger1-3.' + s) * .6) / 4. - [0, 0, base]

    def shaft(s, back, ahead, r=.0135, up=.55, tone=WOOD):
        g, arm = grip(s), end.at('wrist.' + s) - end.at('lowerarm01.' + s)
        arm = arm / np.linalg.norm(arm)
        w = np.array([up, 0, 1.])
        w -= arm * (w @ arm)
        w /= np.linalg.norm(w)
        rod(g - w * back, g + w * ahead, r, r * .9, tone)
        return g + w * ahead, w, arm
    c = who.get('carry')
    if c == 'axe':
        p, w, arm = shaft('R', .12, .44)
        side = np.cross(w, arm)
        rod(p - w * .05 - arm * .03, p - w * .05 + arm * .045, .024, .026, IRON, flat=(side, .8))
        rod(p - w * .05 + arm * .04, p - w * .065 + arm * .130, .026, .056, IRON, flat=(side, .84))
    elif c == 'hammer':  # iron hammer and point of the stone cutter
        p, w, arm = shaft('R', .08, .19, .012)
        rod(p - arm * .055, p + arm * .055, .022, .024, IRON, 8)
        g = grip('L')
        rod(g + [-.02, 0, .10], g + [.05, 0, -.16], .0100, .0055, IRON, 8)
    elif c == 'spear':
        g = grip('R')
        rod((g[0], g[1], .02), (g[0], g[1], 2.18), .0145, .012, (120, 56, 40))
        rod((g[0], g[1], 2.18), (g[0], g[1], 2.40), .020, .002, (150, 150, 150), 12, flat=((1, 0, 0), .7))
        rod((g[0], g[1], 2.10), (g[0], g[1], 2.18), .030, .016, (176, 40, 34), 14)
    elif c == 'pipe':  # the long tobacco pipe
        g, mouth = grip('R'), E + k * np.array([.036, -.006, -.066])
        d = (g - mouth) / np.linalg.norm(g - mouth)
        rod(mouth, g + d * .28, .0045, .0050, (120, 84, 50), 10)
        rod(g + d * .27, g + d * .32, .0062, .0070, (178, 142, 78), 10)
        rod(g + d * .315 + [0, 0, -.004], g + d * .325 + [0, 0, .030], .009, .013, (178, 142, 78), 12)
    elif c == 'plan':  # a sheet from the drawing office
        a, b = grip('L'), grip('R')
        m, y = (a + b) / 2, (a - b) / np.linalg.norm(a - b)
        up_ = np.array([.55, 0, .84])
        u, h = np.meshgrid(np.linspace(-.17, .17, 17), np.linspace(-.04, .20, 9))
        v = m + u[..., None] * y + h[..., None] * up_ + (.010 * np.sin(u * 14) + .06 * (h - .05) ** 2)[..., None] * np.array([.84, 0, -.55]) + [.015, 0, .01]
        v, i = v.reshape(-1, 3), np.arange(16) + np.arange(8)[:, None] * 17
        t = A.tris(np.stack([i, i + 1, i + 18, i + 17], 2).reshape(-1, 4))
        add(np.concatenate([v, v + [.002, 0, -.001]]), np.concatenate([t, t[:, ::-1] + len(v)]), (232, 220, 188), 'carried')
    elif c in ('jige', 'bricks'):  # the A-shaped carrying frame, with firewood or bricks
        S = top['surf'][0]
        back = S[(np.abs(S[:, 1]) < .12) & (np.abs(S[:, 2] - K * .80) < .06), 0].min() - .030
        for s in (1, -1):
            rod((back - .02, s * .22, .30), (back + .0, s * .075, K + .20), .020, .015)
            rod((back - .02, s * .165, .66), (back - .36, s * .150, .84), .015, .010)
            g = np.array([[back, s * .10, K * .98], [back + .12, s * .13, K + .035], [max(back + .29, 0) + .03, s * .125, K * .93], grip('L' if s > 0 else 'R'), [back + .17, s * .235, K * .72], [back, s * .16, K * .56]])
            for m, n in zip(g, g[1:]):
                rod(m, n, .012, .012, STRAW, 10)
        for z, y in ((.55, .185), (.92, .140), (1.25, .100)):
            rod((back - .01, -y, z), (back - .01, y, z), .012)
        rng = np.random.default_rng(5)
        if c == 'bricks':
            for i in range(6):  # grey bricks, stacked on edge to edge
                for j in range(2):
                    for y in (-.135, .135):
                        x, z, tone = back - .085 - .15 * j + rng.normal(0, .004), .79 + .050 * j + .066 * i, np.array((132, 134, 132)) * rng.uniform(.82, 1.1)
                        o, t_ = np.array([x, y + rng.normal(0, .005), z + .033]), rng.normal(0, .03)
                        v = np.array([[p, q, w] for p in (-.072, .072) for q in (-.130, .130) for w in (-.0315, .0315)])
                        v = np.stack([v[:, 0] - v[:, 1] * t_, v[:, 1] + v[:, 0] * t_, v[:, 2]], 1) + o
                        f = np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
                        add(v[f].reshape(-1, 3), A.tris(np.arange(24).reshape(6, 4)), tone, 'carried')
        else:  # firewood
            for i in range(9):
                for j in range(7):
                    x, z, l = back - .045 - .047 * (j + .5 * (i % 2)) + rng.normal(0, .004), .76 + .020 * j + .042 * i + rng.normal(0, .004), rng.uniform(.28, .42)
                    q = rng.normal(0, .035)
                    rod((x, q - l, z + rng.normal(0, .012)), (x + rng.normal(0, .012), q + l, z + rng.normal(0, .012)), rng.uniform(.018, .026), None, np.array((128, 98, 70)) * rng.uniform(.7, 1.15), 7, name='carried')
    elif c == 'bundle':  # a cloth bundle on the head, steadied with one hand
        top_ = E + k * np.array([-.075, 0, .125])
        u = np.linspace(0, 1, 40)
        prof = [(np.interp(q, (0, .06, .22, .42, .62, .80, .90, 1), (.0005, .115, .185, .200, .165, .075, .040, .0005)), np.interp(q, (0, .06, .22, .42, .62, .80, .90, 1), (-.004, .0, .022, .070, .122, .156, .185, .178))) for q in u]
        v, f = A.shell(prof, 90, lambda a: .010 * np.sin(a * 4 + .4) + .004 * np.sin(a * 13) + .003 * np.sin(a * 23))
        add(v + top_, A.tris(f), np.array(who.get('bundle', (120, 78, 110)), float) * (.92 + .08 * np.sin(np.arctan2(v[:, 1], v[:, 0]) * 11))[:, None], 'carried')
    return more


def build(name, who):
    NOW.update(who=who, B=A.make_body(who))
    parts = plain_build(name, who)
    if who.get('belt'):  # a cord, tied in front, with its two ends hanging
        p = next(p for p in parts if p['name'] == 'belt')
        z = p['v'][:, 2].mean()
        p['v'] = np.concatenate([p['v'][:, :2], z + (p['v'][:, 2:] - z) * who.get('cord', .16)], 1)
        x = p['v'][:, 0].max()
        for y, l in ((.015, .40), (.035, .34)):
            pts = [np.array([x + .006 + .012 * np.sin(u * 2.4), y + .012 * u, z - l * u]) for u in np.linspace(0, 1, 9)]
            for a, b in zip(pts, pts[1:]):
                v, t = P0.rod(tuple(a), tuple(b), .0052, .0052 if b[2] > z - l * .9 else .0095, 9)
                parts.append(dict(v=v, t=t, rgb=np.full((len(v), 3), who['belt'][0], float), name='belt'))
    if who['sex'] == 'female':  # the short jacket ends inside the white band of the skirt
        top, skirt_ = (next(p for p in parts if p['name'] == n) for n in ('top', 'skirt'))
        z = skirt_['surf'][0][:, 2].max()
        for key in ('surf', 'sheet'):
            v, t, uv = top[key]
            keep = ~((v[t, 2].max(1) < z - .035) & (np.abs(v[t, 1]).max(1) < .20))
            top[key] = (v, t[keep], uv[keep])
        T = skirt_['surf'][2][..., 1].min()
        skirt_['trim'], skirt_['hem'] = np.array((226, 220, 206), float), lambda q: A.step(T + .062, T + .058, q[..., 1])
    return parts + dress_up(name, who, parts)


A.head, A.build = head, build
P0.LOW.update(sleeve=900, cap=1500, hip=1500, belt=500, skirt=3000, tool=700, carried=1700)
face, YM, YW = A.face, A.MEN, A.WOMEN
MM, MW, OM = 'skin_middleage_asian_male.jpg', 'skin_middleage_asian_female.jpg', 'skin_old_asian_male.jpg'
WHITE, CREAM, JADE, INDIGO, NAVY, RED, YELLOW, ROSE, GREY, HEMP = (232, 228, 216), (222, 212, 188), (176, 200, 194), (84, 106, 142), (50, 58, 84), (168, 52, 50), (212, 178, 88), (196, 122, 126), (156, 158, 160), (206, 188, 152)
UP, FIST = dict(up=True), {'L': (0, -1, 0), 'R': (0, 1, 0)}
PULL = {'L': ((.12, .05, -.20), (.42, .07, 1.06)), 'R': ((.10, -.05, -.22), (.30, -.09, .98))}
CHOP = {'L': ((.10, .07, -.25), (.33, .06, .98)), 'R': ((.02, -.10, -.27), (.30, -.17, 1.00))}
STRIKE = {'L': ((.17, .05, -.20), (.50, .06, .72)), 'R': ((.13, -.12, -.18), (.44, -.14, .92))}
STAFF = {'L': A.DOWN['L'], 'R': ((.03, -.13, -.25), (.24, -.22, 1.10))}
STRAP = {'L': ((-.02, .10, -.26), (.19, .13, 1.12)), 'R': ((-.02, -.10, -.26), (.19, -.13, 1.12))}
RAISE = {'L': ((-.02, .10, -.28), (.07, .285, .87)), 'R': ((.02, -.24, .05), (.02, -.16, 1.62))}
SMOKE = {'L': A.DOWN['L'], 'R': ((.04, -.11, -.25), (.30, -.10, 1.10))}
BASE = dict(A.BASE, dress='tunic', tan=(.84, .71, .61), locks=UP, hair=(28, 25, 25))
OUTDOOR = (.78, .65, .55)
PEOPLE = {
    'mason': dict(BASE, sex='male', age=.42, build=(.6, .0), skin=MM, tall=1.62, dress='skirt', kneel=True, under=True, cloth=HEMP, trim=HEMP, long=.50, tunic=CREAM, band=WHITE, arms=STRIKE, palm=FIST, grip={'L': .9, 'R': .92}, carry='hammer', nod=.18, seed=12, tan=OUTDOOR,
        face=face(nose__width3_incr=.4, head__square=.5, cheek__bones_incr=.4)),
    'carpenter': dict(BASE, sex='male', age=.30, build=(.5, -.2), skin=YM, tall=1.65, long=.66, wide=.38, tunic=HEMP, trim=HEMP, band=WHITE, arms=CHOP, palm=FIST, grip={'L': .3, 'R': .92}, carry='axe', nod=.12, step=.06, seed=3, tan=OUTDOOR,
        face=face(head__rectangular=.4, cheek__bones_incr=.5)),
    'porter': dict(BASE, sex='male', age=.16, build=(.6, -.35), skin=YM, tall=1.61, long=.62, wide=.37, tunic=CREAM, trim=CREAM, band=CREAM, arms=STRAP, palm=FIST, grip={'L': .9, 'R': .9}, carry='bricks', nod=.10, step=.07, seed=6, tan=OUTDOOR,
        face=face(nose__hump_incr=.3, head__oval=.3, cheek__bones_incr=.5)),
    'puller': dict(BASE, sex='male', age=.10, build=(.65, .1), skin=YM, tall=1.67, long=.60, wide=.37, tunic=WHITE, trim=WHITE, band=(150, 134, 108), arms=PULL, palm=FIST, grip={'L': .9, 'R': .9}, step=.09, seed=14, tan=OUTDOOR,
        face=face(head__square=.4, nose__width3_incr=.3, chin__prominent_incr=.3)),
    'official': dict(BASE, bag=0.17, sex='male', age=.52, build=(.0, .4), skin=MM, tall=1.66, long=1.10, wide=.44, tunic=JADE, trim=JADE, belt=((150, 48, 44), (138, 40, 38)), hat='gat', band=INK, arms=A.HOLD, palm=A.CUP, grip={'L': .6, 'R': .6}, carry='plan', beard=.085, seed=4, nod=.10,
        face=face(head__oval=.3, cheek__volume_incr=.3)),
    'scholar': dict(BASE, bag=0.2, sex='male', age=.30, build=(-.2, -.3), skin=YM, tall=1.70, long=1.14, wide=.45, tunic=WHITE, trim=WHITE, belt=((62, 78, 112), (54, 68, 100)), hat='gat', band=INK, arms=A.DOWN, beard=.045, seed=8, turn=.12,
        face=face(head__oval=.6, nose__scale_vert_incr=.3)),
    'guard': dict(BASE, sex='male', age=.22, build=(.4, -.1), skin=YM, tall=1.70, long=.98, wide=.38, tunic=NAVY, trim=(170, 48, 42), belt=(INK, INK), cord=.42, hat='felt', band=INK, collar=(214, 206, 186), arms=STAFF, palm={'L': (1, 0, .1), 'R': (0, 1, 0)}, grip={'L': .35, 'R': .92}, carry='spear', seed=21, tan=(.80, .67, .57),
        face=face(head__rectangular=.3, chin__width_incr=.2)),
    'elder': dict(BASE, bag=0.13, sex='male', age=.95, build=(-.4, -.4), skin=OM, tall=1.57, long=1.02, wide=.42, tunic=CREAM, trim=CREAM, belt=((206, 196, 172), (196, 186, 160)), hat='gat', band=INK, arms=SMOKE, palm={'L': (1, 0, .1), 'R': (.2, .3, 1)}, grip={'L': .3, 'R': .7}, carry='pipe', hair=(168, 164, 158), beard=.13, seed=5, nod=.05,
        face=face(head__age_incr=.6, cheek__volume_decr=.5, ears__scale_incr=.4)),
    'farmer': dict(BASE, sex='male', age=.60, build=(.3, -.2), skin=MM, tall=1.59, long=.62, wide=.38, tunic=HEMP, trim=HEMP, hat='straw', arms=STRAP, palm=FIST, grip={'L': .9, 'R': .9}, carry='jige', step=.06, nod=.10, beard=.03, seed=17, tan=(.72, .59, .49),
        face=face(head__age_incr=.3, cheek__bones_incr=.5)),
    'wife': dict(BASE, locks={}, sex='female', age=.35, build=(-.1, .1), skin=YW, tall=1.53, dress='skirt', under=True, cloth=INDIGO, trim=INDIGO, long=.40, wide=.36, tunic=WHITE, ribbon=(128, 52, 70), arms=A.HOLD, palm=A.CUP, grip={'L': .35, 'R': .35}, carry='jar', seed=9, tan=(.80, .66, .56), comb=dict(wave=.015), knot=.95,
        face=face(head__oval=.5, eyes__scale_incr=.2)),
    'seller': dict(BASE, locks={}, sex='female', age=.62, build=(.1, .45), skin=MW, tall=1.50, dress='skirt', under=True, cloth=GREY, trim=GREY, long=.42, wide=.37, tunic=CREAM, arms=RAISE, palm={'L': (1, 0, .1), 'R': (0, 1, .4)}, grip={'L': .35, 'R': .4}, carry='bundle', bundle=(126, 74, 92), seed=15, hair=(60, 54, 52), tan=(.80, .67, .57), comb=dict(wave=.02), knot=1.,
        face=face(head__round=.4, cheek__volume_incr=.4)),
    'girl': dict(BASE, locks={}, sex='female', age=.0, build=(-.2, -.3), skin=YW, tall=1.44, dress='skirt', under=True, cloth=RED, trim=RED, long=.36, wide=.34, tunic=YELLOW, ribbon=RED, arms=A.DOWN, plait=.62, seed=11, tan=(.82, .68, .58), comb=dict(wave=.01), knot=.05, turn=-.12,
        face=face(head__round=.4, eyes__scale_incr=.4, chin__width_decr=.3)),
}
A.PEOPLE = P0.PEOPLE = PEOPLE
P0.build, P0.pose = build, A.pose

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
