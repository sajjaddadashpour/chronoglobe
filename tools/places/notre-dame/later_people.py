#!/usr/bin/env python3
"""People of Notre-Dame in later times, each company in its own file, so that the file of 1258 stays small.

    python3.13 tools/places/notre-dame/later_people.py petition [name ... | pack]   # 7 November 1455: writes crew-petition.*
    python3.13 tools/places/notre-dame/later_people.py evening [name ... | pack]    # 15 April 2019 and today: writes crew-evening.*
    node tools/places/pack.mjs public/places/notre-dame/crew-petition.glb           # and crew-evening.glb

Known: that Isabelle Romee knelt before the commissioners with the pope's letter, and who they were; that people of every kind watched, prayed and sang
on 15 April 2019, and that firefighters went up into the north tower; that a carpenter of the new roof was married here in October 2025. Ours: every
face, the cut and colour of the clothes, who stands where. Nobody's portrait.
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('people_1258', os.path.join(HERE, 'people.py'))
M = importlib.util.module_from_spec(_s)
_s.loader.exec_module(M)
P0 = T = M.P0
A, L, step = M.A, M.L, M.step
BASE_WORK = P0.WORK
plain_pose, plain_cover, plain_tool, plain_dressed = M.pose, M.cover, M.L.tool, M.L.dressed


def pose(b, who, t, *more):
    """Kneeling upright: the shins lie back along the floor."""
    b = plain_pose(b, who, t, *more)
    if who.get('knees'):
        for s, q in (('L', 1), ('R', -1)):
            h = b.at('upperleg01.' + s)
            b.aim('upperleg01.' + s, 'lowerleg01.' + s, h + np.array([.05 * t, q * .02, -.40]))
            n = b.at('lowerleg01.' + s)
            b.aim('lowerleg01.' + s, 'foot.' + s, n + np.array([-.42 * t, 0, -.42 * (1 - t) - .02 * t]))
            b.rotate('foot.' + s, A.turn([0, 1, 0], 1.42 * t))
    return b


def sheet(rows, col, name='cap'):
    """Rows of points as cloth or metal seen from both sides."""
    m, n = rows.shape[:2]
    v = rows.reshape(-1, 3)
    i = (np.arange(n - 1) + np.arange(m - 1)[:, None] * n).ravel()
    f = np.concatenate([np.stack([i, i + 1, i + n + 1], 1), np.stack([i, i + n + 1, i + n], 1)])
    mid = v.mean(0)
    c = v[f].mean(1) - mid
    if (np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]) * c).sum() < 0:
        f = f[:, ::-1]
    inner = mid + (v - mid) * .985
    return np.concatenate([v, inner]), np.concatenate([f, f[:, ::-1] + len(v)]), np.tile(np.asarray(col, float), (2, 1)) if np.ndim(col) == 2 else np.tile(np.array(col, float), (2 * len(v), 1))


def cover(kind, col):
    a = np.linspace(-np.pi, np.pi, 121)
    if kind == 'mitre':  # two stiff points, before and behind, with a gold band
        rows, cols = [], []
        for t in np.linspace(0, 1, 40):
            peak = .10 + .17 * np.abs(np.cos(a)) ** 1.3
            z = .040 + peak * t
            r = 1 + .16 * np.sin(np.pi * min(1, t * 1.05) * .62) - .05 * t
            x = np.cos(a) * .118 * r
            x = x * (1 - .72 * np.clip((z - .15) / .16, 0, 1) ** 1.4)
            rows.append(np.stack([-.072 + x, np.sin(a) * .097 * r * (1 - .25 * np.clip((z - .15) / .16, 0, 1)), z], 1))
            band = (z < .072) | (np.abs(np.sin(a) * .1) < .012) & (z > .07)
            cols.append(np.where(band[:, None], (190, 148, 66), col))
        return sheet(np.stack(rows), np.concatenate(cols))
    if kind == 'bridal':  # a light veil from the crown of the head down the back, the hair free in front
        w = np.linspace(-1.32, 1.32, 81)
        rows, cols = [], []
        for t in np.linspace(0, 1, 60):
            q = min(1, t / .34) * 1.62 - .12
            fall = max(0, (t - .34) / .66)
            d = np.stack([-np.sin(q) * np.cos(w), np.sin(w), np.cos(q) * np.cos(w)], 1)
            fold = .012 * np.sin(w * 11) * (.25 + fall)
            p = np.array([-.078, 0, .004]) + d * np.array([.132, .108, .139])
            p[:, 0] += -.055 * np.sqrt(fall) - fold - .03 * fall
            p[:, 1] *= 1 + .95 * fall
            p[:, 2] -= .62 * fall
            rows.append(p)
            cols.append(np.full((len(w), 3), col, float))
        return sheet(np.stack(rows), np.concatenate(cols))
    if kind in ('scarf', 'collar'):  # a knitted scarf laid round the neck, or the collar of a shirt
        n, t = 160, np.linspace(0, 2 * np.pi, 37)
        big = kind == 'scarf'
        rows, cols = [], []
        for w in t:
            k = (.026 + .004 * np.sin(a * 0)) if big else .006
            rr = k * (1 + (.16 * np.sin(5 * w + np.linspace(0, 9, len(a))) if big else 0))
            up = np.sin(w) * (rr * 1.25 if big else .024)
            out_ = np.cos(w) * rr
            low = -.178 + (.030 if big else .026) * -np.cos(a) - (.0 if big else .004)
            rows.append(np.stack([-.082 + np.cos(a) * ((.082 if big else .074) + out_), np.sin(a) * ((.086 if big else .076) + out_), low + up], 1))
            cols.append(np.array(col, float) * (.88 + .12 * np.sin(a * 60 + w * 6))[:, None] if big else np.tile(np.array(col, float), (len(a), 1)))
        return sheet(np.stack(rows), np.concatenate(cols))
    if kind == 'helmet':  # the bright helmet of the Paris fire brigade, without its badge
        rows, cols = [], []
        for t in np.linspace(0, 1, 44):
            low = .030 - .105 * step(.7, 1.3, np.abs(a))
            z = low + (.165 - low) * np.sin(t * np.pi / 2)
            r = np.cos(np.clip(t - .02, 0, 1) * np.pi / 2) ** .62
            brim = .020 * np.exp(-(t / .06) ** 2)
            rows.append(np.stack([-.072 + np.cos(a) * (.138 * r + brim), np.sin(a) * (.116 * r + brim), z], 1))
            glass = (np.abs(a) < 1.0) & (t < .34) & (t > .05)
            cols.append(np.where(glass[:, None], (70, 74, 82), np.where((np.abs(np.sin(a) * r) < .07)[:, None], (228, 230, 234), col)) * (.92 + .08 * np.cos(a * 2))[:, None])
        return sheet(np.stack(rows), np.concatenate(cols))
    return plain_cover(kind, col)


def tool(kind, end, zb):
    def grip(s):
        return (end.at('finger3-2.' + s) + end.at('finger3-3.' + s) + end.at('wrist.' + s) * .6 + end.at('finger2-2.' + s) * .8 + end.at('finger1-3.' + s) * .6) / 4.
    if kind == 'letter':  # a sheet of parchment, still wanting to roll up, with a leaden seal on a cord
        c, out = (grip('L') + grip('R')) / 2 + [.02, 0, .03], []
        u, v = np.meshgrid(np.linspace(-1, 1, 41), np.linspace(-1, 1, 41))
        curl = .05 * np.abs(v) ** 3
        q = c + np.stack([.05 * v + curl, .155 * u, .125 * v - curl * .3], 2)
        ink = (np.abs(np.sin(v * 26)) > .72) & (np.abs(u) < .82) & (np.abs(v) < .72) & (np.sin(u * 90 + np.round(v * 8.3) * 5) > -.6)
        p, f, rgb = sheet(q, np.where(ink.reshape(-1, 1), (112, 92, 74), (226, 210, 172)))
        out.append(dict(v=p, t=f, rgb=rgb, name='carried'))
        s, f = P0.shell([(.001, -.006), (.021, -.005), (.021, .005), (.001, .006)], 24)
        out.append(dict(v=s[:, [2, 0, 1]] + c + [-.045, .02, -.20], t=M.tris(f), rgb=np.full((len(s), 3), (120, 122, 126), float), name='tool'))
        s, f = M.rod(tuple(c + [-.05, .02, -.12]), tuple(c + [-.045, .02, -.182]), .002, .002, 6)
        out.append(dict(v=s, t=f, rgb=np.full((len(s), 3), (150, 60, 46), float), name='tool'))
        return out
    if kind == 'candle':
        c = (grip('L') + grip('R')) / 2 + [.01, 0, 0]
        s, f = M.rod(tuple(c - [0, 0, .06]), tuple(c + [0, 0, .20]), .010, .009, 16)
        w, g = M.rod(tuple(c + [0, 0, .20]), tuple(c + [0, 0, .212]), .0015, .001, 6)
        return [dict(v=s, t=f, rgb=np.full((len(s), 3), (232, 214, 168), float), name='carried'), dict(v=w, t=g, rgb=np.full((len(w), 3), (40, 34, 30), float), name='tool')]
    if kind == 'axe':  # a broad carpenter's axe held up high
        c, up = grip('R'), np.array([.30, .16, .94])
        s, f = M.rod(tuple(c - up * .16), tuple(c + up * .50), .015, .014, 12)
        out = [dict(v=s, t=f, rgb=np.full((len(s), 3), (176, 138, 92), float), name='carried')]
        n = np.cross(up, [1., 0, 0]); n /= np.linalg.norm(n); w = np.cross(n, up)
        prof = [(-.03, .04), (.05, .035), (.12, .075), (.165, .13), (.175, .02), (.165, -.10), (.11, -.045), (.05, -.03), (-.03, -.035)]  # across, along the shaft
        o = c + up * .43
        th = [.016, .012, .006, .001, .001, .001, .006, .012, .016]
        a = np.array([o + w * x + up * y + n * t for (x, y), t in zip(prof, th)]); b = np.array([o + w * x + up * y - n * t for (x, y), t in zip(prof, th)])
        v = np.concatenate([a, b]); k = len(prof)
        t = [(0, i, i + 1) for i in range(1, k - 1)] + [(k, k + i + 1, k + i) for i in range(1, k - 1)] + [q for i in range(k) for q in ((i, k + i, (i + 1) % k), ((i + 1) % k, k + i, k + (i + 1) % k))]
        if np.dot(np.cross(v[1] - v[0], v[2] - v[0]), n) < 0:
            t = [(x, z, y) for x, y, z in t]
        out.append(dict(v=v, t=np.array(t), rgb=np.full((len(v), 3), (176, 180, 186), float), name='tool'))
        return out
    if kind == 'casket':  # something precious, wrapped in a cloth, carried in both arms
        c = (grip('L') + grip('R')) / 2 + [.05, 0, .06]
        u, v = np.meshgrid(np.linspace(-np.pi, np.pi, 49), np.linspace(-np.pi / 2, np.pi / 2, 25))
        sq = lambda a, p: np.sign(a) * np.abs(a) ** p
        q = np.stack([.15 * sq(np.cos(v), .35) * sq(np.cos(u), .35), .23 * sq(np.cos(v), .35) * sq(np.sin(u), .35), .13 * sq(np.sin(v), .4)], 2)
        q *= (1 + .035 * np.sin(u * 5 + v * 4) * np.cos(v * 3))[..., None]
        p, f, rgb = sheet(q + c, (186, 160, 120))
        return [dict(v=p, t=f, rgb=rgb, name='carried')]
    return plain_tool(kind, end, zb)


def dressed(name, who, B, P, *rest):
    parts = plain_dressed(name, who, B, P, *rest)
    for p in parts:
        if p.get('name') == 'legs' and who.get('trousers') and not who.get('knees'):  # straight legs of cloth from the hip to the shoe, with a few creases at knee and ankle
            v = p['v'].copy()
            z, side = v[:, 2], np.where(v[:, 1] > np.median(v[:, 1]), 1, -1)
            for q in (-1, 1):
                m = side == q
                at = np.arange(.06, .95, .04)
                mid = np.array([v[m & (np.abs(z - h) < .035)].mean(0)[:2] if (m & (np.abs(z - h) < .035)).sum() > 8 else (np.nan, np.nan) for h in at])
                ok = np.isfinite(mid[:, 0])
                c = np.stack([np.interp(z[m], at[ok], np.convolve(np.pad(mid[ok, k], 2, 'edge'), np.ones(5) / 5, 'valid')) for k in (0, 1)], 1)
                d = v[m, :2] - c
                R, a = np.linalg.norm(d, axis=1), np.arctan2(d[:, 1], d[:, 0])
                h = z[m]
                want = np.interp(h, [.0, .10, .45, .70, .95], [.080, .074, .072, .086, .096]) + .005 * np.sin(h * 46 + 2.2 * np.sin(a + q)) * (np.exp(-((h - .46) / .08) ** 2) + 1.3 * np.exp(-((h - .12) / .07) ** 2) + .2) + .004 * np.cos(2 * a)
                new = np.where(h < .72, np.maximum(R + .006, want), R + .006)
                v[m, :2] = c + d * (new / np.maximum(R, 1e-4))[:, None]
            foot = v[:, 2] < .11
            v[foot, 2] = .045 + (v[foot, 2] - .045) * .25  # an even hem
            p['v'] = v
        if p.get('name') == 'tunic' and who.get('bands'):
            hem, bands = p['hem'], who['bands']
            p['hem'] = lambda q, hem=hem, bands=bands: np.maximum(hem(q), sum(((q[..., 1] > lo) & (q[..., 1] < hi) & ((q[..., 0] > 2.5) == arm)).astype(float) for lo, hi, arm in bands))
    return parts


M.pose = A.pose = P0.pose = pose
M.cover, L.tool, L.dressed = cover, tool, dressed
P0.LOW.update(cap=900)
plain, face, MAN, LADY, FLAT = M.plain, M.face, M.MAN, M.LADY, A.FLAT
YM, MM, OM, YW, MW = M.YM, M.MM, M.OM, M.YW, M.MW
OW = M.SKIN.format('old', 'female')
SHOW = {'L': ((.14, .06, -.21), (.40, .08, 1.12)), 'R': ((.14, -.06, -.21), (.40, -.08, 1.12))}
PRAY = {'L': ((.10, .08, -.26), (.31, .025, 1.14)), 'R': ((.10, -.08, -.26), (.31, -.025, 1.14))}
FLATTER = {'L': (0, -1, .1), 'R': (0, 1, .1)}
HOSE = {'L': ((.12, .06, -.22), (.40, .04, 1.02)), 'R': ((.0, -.10, -.27), (.16, -.16, .96))}
COPE = dict(MAN, cloth=plain(*M.WHITE), trim=M.WHITE, belt=None, ease=.040, wide=.060, edge=0, hem=.05, foot=(.26, .28), folds=13, mantle=.12, collar=.088)
MODERN = dict(MAN, belt=None, trousers=True, hem=.48, foot=(.150, .190), folds=4, fold=.006, flare=.0, ease=.022, wide=.046, edge=.012, shoe=(38, 36, 38), legs=(52, 60, 78))
NIGHT, STRIPE = (38, 40, 50), (214, 212, 178)
CREWS = {
    'petition': {
        'isabelle': dict(LADY, age=.88, build=(-.1, .1), skin=OW, tall=1.56, cloth=plain(104, 78, 62), trim=(88, 64, 52), knees=True, hem=.355, foot=(.24, .27), arms=SHOW, palm=A.CUP, grip={'L': .5, 'R': .5}, carry='letter', nod=-.16, seed=41, cover=(('veil', (226, 218, 200)),), face=face(head__age_incr=.8, cheek__volume_decr=.4)),
        'widow': dict(LADY, age=.80, build=(-.2, .2), skin=OW, tall=1.53, cloth=plain(76, 78, 88), trim=(66, 66, 74), knees=True, hem=.355, foot=(.24, .27), arms=PRAY, palm=FLATTER, grip={'L': .55, 'R': .55}, carry='candle', nod=-.10, seed=43, cover=(('veil', (214, 206, 188)),), face=face(head__age_incr=.7, head__round=.4)),
        'bishop': dict(COPE, age=.72, build=(.0, .35), skin=MM, tall=1.72, cloak=((128, 38, 40), (190, 148, 66)), arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, nod=.14, seed=45, hair=L.GREY, locks=M.BALD, cover=(('mitre', (232, 226, 212)),), face=face(cheek__volume_incr=.4, nose__hump_incr=.4)),
        'bishop2': dict(COPE, age=.55, build=(.1, -.1), skin=MM, tall=1.76, cloak=((44, 74, 66), (190, 148, 66)), arms=PRAY, palm=FLATTER, grip={'L': .5, 'R': .5}, nod=.18, seed=47, hair=L.BROWN, locks=M.BALD, cover=(('mitre', (232, 226, 212)),), face=face(head__rectangular=.5, nose__scale_vert_incr=.4)),
        'bishop3': dict(COPE, age=.60, build=(-.1, .1), skin=MM, tall=1.69, cloak=((66, 54, 92), (190, 148, 66)), arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .3}, nod=.20, seed=49, hair=L.GREY, locks=M.BALD, cover=(('mitre', (232, 226, 212)),), face=face(head__round=.5, cheek__volume_incr=.3)),
    },
    'evening': {
        'firefighter': dict(MODERN, age=.22, build=(.5, .0), skin=YM, tall=1.80, cloth=plain(*NIGHT), trim=STRIPE, legs=NIGHT, ease=.038, wide=.058, hem=.48, edge=.030, bands=((.36, .40, False), (.44, .47, True)), arms=HOSE, palm=M.FIST, grip={'L': .8, 'R': .8}, step=.08, nod=-.12, seed=51, cover=(('helmet', (196, 200, 206)),), face=face(head__square=.4)),
        'firewoman': dict(MODERN, sex='female', age=.18, build=(.35, .0), skin=YW, tall=1.72, cloth=plain(*NIGHT), trim=STRIPE, legs=NIGHT, ease=.038, wide=.058, hem=.48, edge=.030, bands=((.36, .40, False), (.44, .47, True)), arms=dict(A.DOWN), palm=FLAT, grip={'L': .4, 'R': .4}, step=.03, nod=-.30, seed=53, cover=(('helmet', (196, 200, 206)),), face=face(head__oval=.4)),
        'girl': dict(MODERN, sex='female', age=.05, build=(-.1, -.1), skin=YW, tall=1.66, cloth=plain(168, 150, 116), trim=(150, 132, 100), hem=.48, arms=PRAY, palm=FLATTER, grip={'L': .55, 'R': .55}, nod=-.16, seed=55, hair=L.BROWN, comb=dict(wave=.02), knot=.25, cover=(('scarf', (150, 62, 52)),), face=face(head__oval=.5)),
        'manincoat': dict(MODERN, age=.62, build=(.0, .35), skin=MM, tall=1.77, cloth=plain(46, 50, 62), trim=(40, 44, 54), hem=.44, folds=5, fold=.010, foot=(.19, .22), arms=A.DOWN, nod=-.18, seed=57, hair=L.GREY, locks=dict(long=.03, curl=.1, trim=.03, nape=-.06), cover=(('scarf', (120, 118, 112)),), face=face(nose__hump_incr=.3)),
        'kneeler': dict(MODERN, age=.15, build=(.0, -.2), skin=YM, tall=1.75, cloth=plain(126, 62, 52), trim=(110, 52, 44), knees=True, hem=.48, arms=PRAY, palm=FLATTER, grip={'L': .55, 'R': .55}, nod=-.14, seed=59, hair=L.DARK, locks=dict(long=.03, curl=.2, trim=.03, nape=-.06), cover=(('scarf', (62, 74, 96)),), face=face(head__oval=.4)),
        'oldlady': dict(MODERN, sex='female', age=.85, build=(-.1, .4), skin=OW, tall=1.58, cloth=plain(96, 104, 120), trim=(84, 90, 104), hem=.42, folds=5, fold=.010, foot=(.20, .22), legs=(60, 56, 60), arms=A.HOLD, palm=A.CUP, grip={'L': .5, 'R': .5}, nod=-.12, seed=61, hair=L.GREY, comb=dict(wave=.03), knot=.2, cover=(('scarf', (178, 160, 128)),), face=face(head__age_incr=.5)),
        'bride': dict(LADY, age=.12, build=(-.1, -.1), skin=YW, tall=1.67, cloth=plain(238, 234, 226), trim=(238, 234, 226), hem=.03, foot=(.34, .36), folds=15, edge=0, belt=(226, 218, 204), arms=dict(L.A.HOLD), palm=A.CUP, grip={'L': .4, 'R': .4}, nod=.04, seed=63, hair=L.FAIR, comb=dict(wave=.02), cover=(('bridal', (244, 242, 238)),), face=face(head__oval=.5)),
        'carpenter': dict(MODERN, age=.18, build=(.4, -.1), skin=YM, tall=1.80, cloth=plain(44, 46, 54), trim=(44, 46, 54), hem=.48, legs=(44, 46, 54), arms=A.DOWN, nod=.04, seed=65, beard=.4, hair=L.BROWN, locks=dict(long=.03, curl=.2, trim=.03, nape=-.06), cover=(('collar', (236, 234, 228)),), face=face(head__square=.3)),
        'friend': dict(MODERN, age=.24, build=(.35, .0), skin=YM, tall=1.77, cloth=plain(92, 84, 72), trim=(80, 72, 62), hem=.48, legs=(58, 62, 76), arms={'L': A.DOWN['L'], 'R': ((.17, -.10, .13), (.27, -.12, 1.84))}, palm={'L': (0, -1, 0), 'R': (1, 0, .2)}, grip={'L': .3, 'R': .95}, carry='axe', nod=-.10, seed=67, hair=L.DARK, locks=dict(long=.03, curl=.15, trim=.03, nape=-.06), cover=(('collar', (196, 204, 212)),), face=face(head__rectangular=.4)),
        'passer': dict(MODERN, sex='female', age=.35, build=(.1, .1), skin=MW, tall=1.68, cloth=plain(62, 78, 92), trim=(54, 68, 80), hem=.48, arms=A.HOLD, palm=A.CUP, grip={'L': .4, 'R': .4}, carry='casket', nod=.05, seed=69, hair=L.DARK, comb=dict(wave=.02), knot=.25, cover=(('collar', (226, 224, 218)),), face=face(head__oval=.4)),
    },
}


def company(which):
    P0.STEM = 'crew-' + which
    P0.WORK = A.WORK = L.A.WORK = BASE_WORK + '-' + which
    P0.PEOPLE = A.PEOPLE = L.PEOPLE = M.PEOPLE = CREWS[which]


every = {**CREWS['petition'], **CREWS['evening']}
P0.PEOPLE = every  # what look.py --crew=later sees

if __name__ == '__main__':
    company(sys.argv[1])
    P0.main(sys.argv[2:])
