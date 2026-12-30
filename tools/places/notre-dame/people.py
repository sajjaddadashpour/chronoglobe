"""The people of Notre-Dame, Paris, about 1258: bodies from MakeHuman (CC0), dress cut and draped in Blender. Uses the processor only.

    python3.13 -m pip install bpy numpy pillow scipy
    python3.13 tools/places/notre-dame/people.py [name ... | pack]      # writes people.glb, people-colour.webp, people-form.webp
    node tools/places/pack.mjs public/places/notre-dame/people.glb

What was worn: the cotte, a loose gown with narrow sleeves, to the calf for men at work and to the ground for women; hose and low shoes; the coif, a
white linen cap tied under the chin; veils and chin bands of linen for women; the white surplice and black cloak of a canon in choir, and the shaved
crown of clerks. So picture books and sculpture of the time show it; no figure here copies one. Colours, faces, builds and poses are guesses, and
nobody's portrait: the masters Jean de Chelles and Pierre de Montreuil are not shown.
PEOPLE_WORK: folder for unfinished work. HUMAN_PACK: a copy of the body data, if it is already on this computer.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('PEOPLE_WORK', os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-notre-dame'))
import numpy as np  # noqa: E402

_s = importlib.util.spec_from_file_location('north', os.path.join(HERE, '..', 'lanse-aux-meadows', 'people.py'))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
A = L.A
P0 = T = A.P0
P0.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'notre-dame')
P0.WORK = A.WORK = L.A.WORK = os.environ['PEOPLE_WORK']
step, noise, tris, rod = P0.step, P0.smooth_noise, P0.tris, P0.rod
LINEN, WOOD, IRON, STONE = (232, 226, 210), (146, 112, 74), (92, 92, 94), (222, 212, 188)
plain_locks, plain_head, plain_build, plain_tool = A.H.locks, A.head, L.build, L.tool


def locks(q, tonsure=False, **kw):
    """Hair in locks; with the crown shaved as clerks wore it."""
    up, hair, shade = plain_locks(q, **kw)
    if tonsure:
        bald = step(.066, .056, np.hypot(q[:, 0] + .088, q[:, 1])) * step(.03, .06, q[:, 2])
        up, hair = up * (1 - bald), hair * (1 - .93 * bald)
    return up, hair, shade


def cover(kind, col):
    """Linen on the head, in the head's own measures (eyes at 0, x forward). Returns points, triangles, colours."""
    out, col = [], np.array(col, float)

    def shell(low, top, rx, ry, turn, flare=0., fold=0., snug=0., n=200, m=70, thick=.0016):
        a, h = np.meshgrid(np.linspace(-np.pi, np.pi, n, endpoint=False), np.linspace(0, 1, m) ** .9)
        z = low(a) + (top - low(a)) * h
        up = np.clip((z - turn) / (top - turn), 0, 1)
        down = np.maximum(0, turn - .03 - z)
        r = np.sqrt(np.maximum(1 - up ** 2.3, 0)) * (1 + 0 * z)
        wave = np.sin(a * 13 + 1.7 * np.sin(a * 3) + 9 * z) * fold * step(.0, .16, down) + .0012 * np.sin(a * 7 + z * 60) * (r > .2)
        r = r * (1 - snug * step(.02, -.085, z))
        shells = []
        for off in (0., thick):
            q = r + (flare * down + wave) / .11
            shells.append(np.stack([-.070 + np.cos(a) * (rx + off) * q, np.sin(a) * (ry + off) * q * (1 + 1.1 * flare * down / .11 * .3), z + off * up], 2).reshape(-1, 3))
        i = np.arange(n * (m - 1))
        e = i // n * n + (i + 1) % n
        f = tris(np.stack([i, e, e + n, i + n], 1))
        g = f[:, ::-1]
        v = np.concatenate([shells[1], shells[0]])
        shade = .93 + .07 * np.sin(v[:, 2] * 700) * np.sin(np.arctan2(v[:, 1], v[:, 0] + .07) * 160)
        hem = np.tile((h < .03).ravel(), 2)
        out.append((v, np.concatenate([f, g + n * m]), col * (shade - .10 * hem)[:, None]))

    def strap(P, w, col=col):
        """A band of cloth along the points P, w wide."""
        P = np.array(P, float)
        s = np.linspace(0, len(P) - 1, 60)
        p = np.stack([np.interp(s, np.arange(len(P)), P[:, i]) for i in range(3)], 1)
        g = np.exp(-.5 * (np.arange(-4, 5) / 2.) ** 2)
        p = np.stack([np.convolve(np.pad(p[:, i], 4, 'edge'), g / g.sum(), 'valid') for i in range(3)], 1)
        t = np.gradient(p, axis=0)
        o = p - [-.060, 0, -.02]
        o -= t * ((o * t).sum(1) / (t * t).sum(1))[:, None]
        o /= np.linalg.norm(o, axis=1)[:, None]
        b = np.cross(t, o)
        b /= np.linalg.norm(b, axis=1)[:, None]
        rows = [p + b * w * u + o * d for u, d in ((-.5, 0), (-.45, .0022), (0, .003), (.45, .0022), (.5, 0), (.4, -.001), (-.4, -.001))]
        v, n, m = np.concatenate(rows), 60, 7
        i = (np.arange(59) + np.arange(m)[:, None] * n).ravel()
        f = tris(np.stack([i, i + 1, (i + 1 + n) % (n * m), (i + n) % (n * m)], 1))
        flip = np.einsum('ij,ij->', np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), np.tile(o, (m, 1))[f[:, 0]] * np.repeat([1, 1, 1, 1, 1, -1, -1], n)[f[:, 0]][:, None]) < 0
        out.append((v, f[:, ::-1] if flip else f, np.tile(col * .97, (len(v), 1))))
    if kind == 'coif':
        shell(lambda a: .052 - .030 * step(.45, 1.0, np.abs(a)) - .078 * step(1.0, 1.35, np.abs(a)) - .022 * step(2.2, 2.9, np.abs(a)), .128, .1165, .0950, .030, snug=.13)
        strap([(-.052, .092, -.040), (-.040, .080, -.080), (-.022, .046, -.122), (-.012, 0, -.137), (-.022, -.046, -.122), (-.040, -.080, -.080), (-.052, -.092, -.040)], .012)
        for s in (-1, 1):
            v, t = rod((-.008, s * .002, -.135), (.004, s * .022, -.158), .004, .003, 8)
            out.append((v, t, np.tile(col, (len(v), 1))))
    if kind in ('veil', 'hood'):
        shell(lambda a: .056 - .306 * step(.74, 1.04, np.abs(a)) + .085 * np.exp(-((np.abs(a) - 1.5) / .42) ** 2) - .02 * step(2.0, 3.1, np.abs(a)), .133, .1205, .0975, .030, .25, .007, 0., 260, 90)
        strap([(-.050, .094, .040), (-.030, .086, -.020), (-.022, .072, -.075), (-.012, .038, -.122), (-.006, 0, -.136), (-.012, -.038, -.122), (-.022, -.072, -.075), (-.030, -.086, -.020), (-.050, -.094, .040)], .036)
    if kind == 'hat':  # a straw hat of a worker in the sun, over the coif
        a, u = np.meshgrid(np.linspace(-np.pi, np.pi, 120, endpoint=False), np.linspace(0, 1, 40))
        for off, turn in ((.004, 1), (0, -1)):
            r = np.where(u < .5, .205 - .19 * u, .11 * np.sqrt(np.maximum(0, 1 - ((u - .5) * 2) ** 2.4)))
            z = np.where(u < .5, .062 + .030 * u, .078 + .078 * np.sin((u - .5) * np.pi)) + off
            v = np.stack([-.072 + np.cos(a) * r * 1.12, np.sin(a) * r, z + .010 * np.cos(a * 2) * (u < .5)], 2).reshape(-1, 3)
            i = np.arange(120 * 39)
            e = i // 120 * 120 + (i + 1) % 120
            f = tris(np.stack([i, e, e + 120, i + 120], 1))[:, ::turn]
            out.append((v, f, np.array((206, 176, 112), float) * (.86 + .14 * np.sin(u.ravel() * 150 + a.ravel() * 2))[:, None]))
    V, n = np.concatenate([o[0] for o in out]), np.cumsum([0] + [len(o[0]) for o in out])
    return V, np.concatenate([o[1] + j for o, j in zip(out, n)]), np.concatenate([o[2] for o in out])


def head(b, B, P, who):
    parts, E, k = plain_head(b, B, P, who)
    for kind, col in who.get('cover', ()):
        v, t, rgb = cover(kind, col)
        parts.append(dict(v=P0.follow_head(b, B, v * k + E), t=t, rgb=rgb, name='cap'))
    return parts, E, k


def tool(kind, end, zb):
    """What a hand holds, besides what the model from L'Anse aux Meadows has."""
    def grip(s):
        return (end.at('finger3-2.' + s) + end.at('finger3-3.' + s) + end.at('wrist.' + s) * .6 + end.at('finger2-2.' + s) * .8 + end.at('finger1-3.' + s) * .6) / 4.
    out = []

    def stick(a, b, ra, rb, col):
        v, t = rod(tuple(a), tuple(b), ra, rb)
        out.append(dict(v=v, t=t, rgb=np.full((len(v), 3), col, float) * (.94 + .06 * np.sin(v[:, 2:3] * 260)), name='tool'))

    def block(c, ex, ey, ez, col, name='tool'):
        q = np.array([[a, b, c_] for a in (-1, 1) for b in (-1, 1) for c_ in (-1, 1)], float)
        v = c + q[:, :1] * ex + q[:, 1:2] * ey + q[:, 2:] * ez
        f = np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
        v, f = np.concatenate([v[i] for i in f]), np.arange(24).reshape(-1, 4)
        out.append(dict(v=v, t=tris(f), rgb=np.tile(np.array(col, float), (24, 1)), name=name))
    if kind == 'chisel':  # a mallet in the right hand, an iron chisel in the left
        out += plain_tool('mallet', end, zb)
        g = grip('L')
        stick(g + [-.03, 0, .10], g + [.05, -.02, -.12], .009, .008, IRON)
    elif kind in ('basket', 'loaves'):
        c = (end.at('finger3-2.L') + end.at('finger3-2.R')) / 2 + [.02, 0, .0]
        v, t = P0.shell([(.001, -.10), (.150, -.10), (.185, .0), (.200, .085), (.192, .09), (.176, .0), (.145, -.085), (.001, -.085)], 72, lambda a: .003 * np.sin(a * 36))
        weave = .80 + .20 * np.sign(np.sin(np.arctan2(v[:, 1], v[:, 0]) * 18) * np.sin(v[:, 2] * 300))
        out.append(dict(v=v * [.86, 1.1, 1] + c, t=tris(t), rgb=np.array((172, 132, 82), float) * weave[:, None], name='carried'))
        r = np.random.default_rng(5)
        for i in range(11 if kind == 'loaves' else 22):
            a, q = i * 2.4, .036 * np.sqrt(i) * (1 if kind == 'loaves' else .8)
            s = .062 if kind == 'loaves' else .045
            v, t = P0.shell([(.001, -.6), (.8, -.45), (1., 0), (.75, .45), (.001, .62)], 14)
            v = v * s * (.85 + .3 * r.random()) * [1.15, .95, .8] + c + [np.cos(a) * q * .8, np.sin(a) * q, .055 + .02 * r.random()]
            out.append(dict(v=v, t=tris(t), rgb=np.tile(np.array((186, 132, 74) if kind == 'loaves' else STONE, float) * (.85 + .2 * r.random()), (len(v), 1)), name='carried'))
    elif kind == 'book':
        c = (end.at('finger3-2.L') + end.at('finger3-2.R')) / 2 + [.01, 0, .045]
        for s in (-1, 1):
            up, out_ = np.array([.62, 0, .78]), np.array([-.10, s * 1., .08])
            ey, ez = out_ / np.linalg.norm(out_), up
            ex = np.cross(ey, ez) * s
            block(c + ey * .075 + ex * .0, ex * .004, ey * .078, ez * .112, (112, 58, 40))
            block(c + ey * .073 - ex * -.012, ex * .009, ey * .071, ez * .104, (236, 226, 200))
            for j in range(9):
                block(c + ey * .073 + ex * .0215 + ez * (.082 - j * .020), ex * .0004, ey * .052, ez * .0032, (150, 60, 46) if j % 3 == 0 else (88, 74, 64))
    elif kind == 'staff':
        g = grip('R')
        stick((g[0], g[1], .02), (g[0], g[1], 1.36), .013, .014, WOOD)
        for i in range(12):
            stick((g[0], g[1], .16 + i * .10), (g[0], g[1], .164 + i * .10), .0150, .0150, (60, 46, 36))
    elif kind == 'rope':
        a, b = grip('L'), grip('R')
        d = (a - b) / np.linalg.norm(a - b)
        stick(b - d * .35, a + d * .55, .012, .012, (186, 158, 108))
    else:
        return plain_tool(kind, end, zb)
    return out


A.H.locks, A.head, L.tool = locks, head, tool
SKIN = L.SKIN
YM, MM, OM = (SKIN.format(a, 'male') for a in ('young', 'middleage', 'old'))
YW, MW = (SKIN.format(a, 'female') for a in ('young', 'middleage'))
plain, face, BASE, FIST, WOMAN = L.plain, L.face, L.BASE, L.FIST, L.WOMAN
BLACK, RUSSET, BLUE, GREEN, MADDER, GREYW, OCHRE, UNDYED, WHITE = (46, 42, 46), (132, 78, 54), (62, 84, 128), (88, 108, 72), (156, 54, 44), (128, 124, 118), (184, 146, 84), (178, 162, 132), (232, 226, 212)
MAN = dict(BASE, sex='male', wraps=False, hem=.36, foot=(.215, .245), legs=(92, 84, 74), shoe=(70, 50, 38))
LADY = dict(WOMAN, knot=.25, comb=dict(wave=.02))
VEIL, COIF = (('veil', LINEN),), (('coif', LINEN),)
CHIP = {'L': ((.10, .07, -.25), (.33, .05, .96)), 'R': ((.04, -.12, -.24), (.27, -.13, 1.10))}
BOOK = {'L': ((.06, .10, -.26), (.30, .06, 1.12)), 'R': ((.06, -.10, -.26), (.30, -.06, 1.12))}
PULL = {'L': ((.12, .06, -.22), (.42, .02, 1.10)), 'R': ((.02, -.10, -.27), (.20, -.10, 1.02))}
BALD = dict(long=.022, curl=.3, trim=.03, nape=-.060, tonsure=True)
PEOPLE = {
    'mason': dict(MAN, age=.42, build=(.6, .05), skin=MM, tall=1.71, cloth=plain(*UNDYED), trim=(120, 100, 78), carry='chisel', arms=CHIP, palm=FIST, grip={'L': .9, 'R': .92}, nod=.26, step=.05, seed=2, beard=.35, cover=COIF, hem=.42, face=face(nose__hump_incr=.4, head__square=.4)),
    'apprentice': dict(MAN, age=.02, build=(.1, -.45), skin=YM, tall=1.63, cloth=plain(*GREEN), trim=(150, 130, 90), carry='mallet', arms={'L': A.DOWN['L'], 'R': ((-.02, -.10, -.27), (.20, -.24, .92))}, palm={'L': (1, 0, .1), 'R': (0, 1, .2)}, grip={'L': .3, 'R': .92}, seed=11, hair=L.RED, hem=.42, locks=dict(L.LOCKS, long=.05), face=face(head__oval=.5)),
    'carrier': dict(MAN, age=.30, build=(.75, -.2), skin=YM, tall=1.69, cloth=plain(*RUSSET), trim=(96, 58, 42), carry='basket', arms=A.HOLD, palm=A.CUP, grip={'L': .4, 'R': .4}, step=.07, seed=6, beard=.3, cover=COIF, hem=.44, tan=(.93, .80, .72), face=face(nose__scale_vert_incr=.3, chin__prominent_incr=.3)),
    'mortarman': dict(MAN, age=.60, build=(.4, -.1), skin=MM, tall=1.67, cloth=plain(*GREYW), trim=(100, 96, 90), carry='pail', arms={'L': A.DOWN['L'], 'R': ((-.02, -.09, -.28), (.06, -.27, .87))}, palm={'L': (1, 0, .1), 'R': (0, 1, 0)}, grip={'L': .3, 'R': .92}, step=.05, seed=13, cover=(('coif', LINEN), ('hat', LINEN)), hem=.42, face=face(nose__volume_incr=.4)),
    'warden': dict(MAN, age=.62, build=(.1, .2), skin=MM, tall=1.75, cloth=plain(*BLUE), trim=(196, 170, 116), hem=.16, foot=(.25, .28), folds=12, carry='staff', arms={'L': A.TALK['L'], 'R': ((.04, -.12, -.26), (.27, -.22, 1.10))}, palm={'L': (1, 0, .1), 'R': (0, 1, 0)}, grip={'L': .3, 'R': .92}, seed=9, beard=.9, hair=L.GREY, cover=COIF, face=face(head__rectangular=.4)),
    'puller': dict(MAN, age=.35, build=(.65, .0), skin=MM, tall=1.72, cloth=plain(108, 92, 74), trim=(78, 64, 52), carry='rope', arms=PULL, palm=FIST, grip={'L': .9, 'R': .9}, step=.09, seed=17, beard=.6, hem=.44, tan=(.92, .78, .70), locks=L.LOCKS, face=face(head__square=.5, nose__width3_incr=.3)),
    'canon': dict(MAN, age=.66, build=(.0, .45), skin=MM, tall=1.70, cloth=plain(*WHITE), trim=WHITE, belt=WHITE, hem=.07, foot=(.27, .29), folds=14, arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, seed=4, hair=L.GREY, locks=BALD, cloak=(BLACK, BLACK), face=face(cheek__volume_incr=.5, head__round=.4)),
    'singer': dict(MAN, age=.28, build=(-.1, -.2), skin=YM, tall=1.73, cloth=plain(*WHITE), trim=WHITE, belt=WHITE, hem=.07, foot=(.27, .29), folds=14, carry='book', arms=BOOK, palm=A.CUP, grip={'L': .4, 'R': .4}, seed=8, hair=L.BROWN, locks=BALD, nod=.08, face=face(head__oval=.5, nose__hump_incr=.4)),
    'choirboy': dict(MAN, age=.0, build=(-.3, -.5), skin=YM, tall=1.42, cloth=plain(*WHITE), trim=MADDER, belt=WHITE, hem=.08, foot=(.24, .26), folds=12, arms=A.HOLD, palm=A.CUP, grip={'L': .3, 'R': .3}, carry='bowl', seed=14, hair=L.FAIR, locks=dict(BALD, tonsure=False), face=face(head__round=.5, nose__scale_vert_decr=.3)),
    'student': dict(MAN, age=.12, build=(-.1, -.3), skin=YM, tall=1.70, cloth=plain(72, 62, 60), trim=(60, 52, 50), hem=.12, foot=(.25, .27), folds=11, carry='book', arms=BOOK, palm=A.CUP, grip={'L': .4, 'R': .4}, nod=.18, seed=21, hair=L.DARK, locks=BALD, face=face(head__oval=.4, nose__scale_vert_incr=.3)),
    'bookseller': dict(MAN, age=.58, build=(-.1, .4), skin=MM, tall=1.66, cloth=plain(*MADDER), trim=(92, 40, 36), hem=.14, foot=(.25, .28), folds=12, arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, turn=.12, seed=23, beard=.8, cover=COIF, face=face(nose__hump_incr=.6)),
    'baker': dict(LADY, age=.40, build=(.2, .35), skin=MW, tall=1.59, cloth=plain(*OCHRE), trim=(140, 100, 60), carry='loaves', arms=A.HOLD, palm=A.CUP, grip={'L': .4, 'R': .4}, seed=7, cover=VEIL, step=.04, face=face(head__round=.4, cheek__volume_incr=.4)),
    'eggwife': dict(LADY, age=.68, build=(.0, .5), skin=MW, tall=1.55, cloth=plain(*GREEN), trim=(70, 82, 58), arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, turn=-.12, seed=27, cover=VEIL, face=face(head__age_incr=.4, nose__volume_incr=.3)),
    'townswoman': dict(LADY, age=.25, build=(-.1, -.05), skin=YW, tall=1.63, cloth=plain(*BLUE), trim=(200, 164, 96), arms=A.DOWN, seed=29, cover=VEIL, cloak=(MADDER, (206, 176, 120)), step=.05, face=face(head__oval=.5, eyes__scale_incr=.2)),
    'sister': dict(LADY, age=.50, build=(.0, .1), skin=MW, tall=1.60, cloth=plain(*BLACK), trim=BLACK, carry='bowl', arms=A.HOLD, palm=A.CUP, seed=31, cover=(('veil', WHITE),), face=face(head__oval=.2)),
    'oldman': dict(MAN, age=.95, build=(-.2, -.35), skin=OM, tall=1.64, cloth=plain(118, 104, 88), trim=(96, 84, 72), hem=.18, foot=(.24, .26), carry='staff', arms={'L': A.DOWN['L'], 'R': ((.04, -.12, -.26), (.27, -.22, 1.06))}, palm={'L': (1, 0, .1), 'R': (0, 1, 0)}, grip={'L': .3, 'R': .92}, nod=.12, seed=33, hair=L.GREY, beard=1.6, locks=L.LOCKS, face=face(head__age_incr=.6, cheek__volume_decr=.5)),
}
A.PEOPLE = P0.PEOPLE = L.PEOPLE = PEOPLE
pose, head_of, make_body = A.pose, A.head_of, A.make_body
P0.build, P0.pose = L.build, pose



def snug(name):
    """A coif sits close to the skull: draws the cap of a finished figure in by about a centimetre. Runs once for each figure, before `pack`."""
    file, mark = (os.path.join(P0.WORK, name + e) for e in ('.npz', '.snug'))
    if os.path.exists(mark) or not any(c[0] == 'coif' for c in PEOPLE[name].get('cover', ())):
        return
    d = {k: v for k, v in np.load(file).items()}
    v = d[name + '|v']
    top = v[v[:, 2] > v[:, 2].max() - .004].mean(0)  # the crown of the cap; its middle lies 128 mm lower
    mid, size = top - [0, 0, .126], np.array([.1165, .095, .128])
    for tag in ('', '_far'):
        v = d[name + tag + '|v']
        o = v - mid
        r = np.linalg.norm(o / size, axis=1)
        k = step(-.075, -.02, o[:, 2]) * (r < 1.35)
        new = np.where(r > .82, .82 + (r - .82) * .50, r)
        d[name + tag + '|v'] = mid + o * (1 + k * (new / np.maximum(r, 1e-6) - 1))[:, None]
    np.savez(file, **d)
    open(mark, 'w').close()


if __name__ == '__main__':
    if 'pack' in sys.argv:
        for who in PEOPLE:
            snug(who)
    P0.main([a for a in sys.argv[1:] if a != '--'])
