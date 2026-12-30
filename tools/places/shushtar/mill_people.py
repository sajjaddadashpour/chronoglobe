#!/usr/bin/env python3
"""Four people of Shushtar in January 1882, as a visitor of that month described the town: a well-off man in a turban of blue gauze laced with gold, a man
of the Prophet's descent in a dark turban, a woman out in the blue-and-white checked cotton that was woven here, and a porter with a sack of flour.

    python3.13 tools/places/shushtar/mill_people.py [name ... | pack]   # writes crew-mills.glb, -colour.webp, -form.webp

Source: Jane Dieulafoy, La Perse, la Chaldee et la Susiane (1887), Shushtar, 19 and 20 January 1882. The passage names the turbans and the checked
cotton; the cut of the long coats, the porter's dress, and every face, build and pose are ours. They are nobody's portrait.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for p in ('..', '../persepolis'):
    sys.path.insert(0, os.path.join(HERE, p))
import people as P  # noqa: E402  the figure maker of Persepolis
plain, headgear, pattern = P.build, P.headgear, P.pattern
import treasury_people as L  # noqa: E402  long dress and veil
T = U = P  # for look.py

P.STEM = 'crew-mills'
P.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'shushtar')
P.WORK = os.environ.get('PEOPLE_WORK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-mills')
long_dress = L.build
WIND = {'turban-blue': ((62, 92, 138), (206, 166, 82), (150, 52, 44)), 'turban-dark': ((44, 42, 46), (58, 56, 62), (92, 74, 58)), 'turban-plain': ((206, 196, 172), (184, 170, 140), (120, 88, 60))}


def turban(kind, E, k, hair):
    """A long cloth wound seven times round a felt cap. Each turn leans the other way, so the turns cross over the brow."""
    if kind not in WIND:
        return headgear(kind, E, k, hair)
    ground, line, felt = (np.array(c, float) for c in WIND[kind])
    c, V, F, C, m = np.array([E[0] - .070 * k, 0, E[2]]), [], [], [], 0
    v, f = P.shell([(.001, .150), (.030, .148), (.062, .138), (.084, .118), (.094, .085), (.094, .05)][::-1], 90)
    V.append(v * [1.10, .95, 1])
    F.append(P.tris(f))
    C.append(np.tile(felt, (len(v), 1)) * (1 + .05 * P.smooth_noise(v, 60, 2))[:, None])
    m += len(v)
    for i in range(7):
        a, g = np.linspace(0, 2 * np.pi, 180, endpoint=False), np.linspace(0, 2 * np.pi, 20, endpoint=False)
        A, G = np.meshgrid(a, g, indexing='ij')
        lean, out = (.016 if i % 2 else -.013) * (1 - .06 * i), .006 * np.sin(i * 2.4)
        z = .056 + .0118 * i + lean * np.cos(A - .5 * np.sin(i * 1.9)) + .004 * np.sin(2 * A + i)
        r0 = .101 + .012 * np.sin((i + .6) / 7 * np.pi) + out * .5 + .003 * np.sin(3 * A + i * 1.7)
        fold = 1 + .10 * np.sin(5 * G + 6 * A + i) + .05 * np.sin(9 * G - 11 * A)
        x, y = r0 + .0125 * np.cos(G) * fold, .0175 * np.sin(G) * fold
        v = np.stack([np.cos(A) * x * 1.13, np.sin(A) * x * .97, z + y], 2).reshape(-1, 3)
        n, s = 20, np.arange(180 * 20)
        up = s // n * n + (s + 1) % n
        F.append(P.tris(np.stack([s, (s + n) % (180 * n), (up + n) % (180 * n), up], 1)) + m)
        gold = ((np.abs(np.sin(2.5 * G + .3 * i)) > .955) | (np.abs(np.sin(A * 26 + 3 * G)) > .985)).reshape(-1, 1)
        C.append(np.where(gold, line, ground * (.86 + .16 * np.cos(G) + .05 * np.sin(5 * G + 6 * A + i)).reshape(-1, 1)))
        V.append(v)
        m += len(v)
    return np.concatenate(V) * k + c, np.concatenate(F), np.concatenate(C)


def weave(kind, ground, a, b):
    if kind != 'check':
        return pattern(kind, ground, a, b)
    im, n = pattern('plain', ground, a, b), 512
    y, x = np.mgrid[0:n, 0:n] // 32 % 2
    k = (x + y) / 2.  # white, half and full where the threads cross
    return im * (1 - k[..., None]) + im / np.array(ground, float) * np.array(a, float) * k[..., None]


P.headgear, P.pattern, L.pattern = turban, weave, weave
CHECK = ((226, 224, 214), (50, 76, 138), (120, 134, 164))


def chador(parts, k, seed=4):
    """The great cloth that a woman throws over head and body and holds closed in front from within. It is laid over the convex outline of what is under it:
    taut from the head to the shoulders, and from there it hangs. An oval is left open for the face."""
    pts = np.concatenate([p['surf'][0].reshape(-1, 3) if 'surf' in p else p['v'].reshape(-1, 3) for p in parts])
    pts = pts[np.abs(pts[:, 1]) < .222 * k]  # the elbows are drawn in under the cloth
    eye = next(p['v'] for p in parts if p.get('name') == 'eyes').mean(0)
    x0, top, m, n = eye[0] - .062 * k, pts[:, 2].max() + .010, 170, 200
    z = top - (top - .115) * np.linspace(0, 1, m) ** 1.35
    dirs, turn = np.linspace(-np.pi, np.pi, 96, endpoint=False), np.linspace(0, 1, n)
    front = np.clip((z - (eye[2] - .034 * k)) / (.100 * k), -1, 1)
    gap = .98 * np.sqrt(1 - front ** 2)  # half the open angle at the face
    lap = .42 * P.step(eye[2] - .13 * k, eye[2] - .30 * k, z)  # further down one side lies over the other
    R, A = np.zeros((m, n)), np.zeros((m, n))
    fine = np.linspace(-np.pi, 1.2 * np.pi, 260)
    hold = np.zeros((m, 260))
    for i in range(m):
        w = .010 + .012 * (z[i] < eye[2] - .15)
        q = pts[np.abs(pts[:, 2] - z[i]) < w][:, :2] - [x0, 0]
        if len(q) < 3:
            q = np.array([[.004, 0], [-.004, .004], [-.004, -.004]])
        h = (q @ np.stack([np.cos(dirs), np.sin(dirs)])).max(0) + .012
        c = np.cos(dirs[None] - fine[:, None])
        hold[i] = np.where(c > .08, h[None] / np.maximum(c, .08), 9).min(1)
    neck = (z < eye[2]) & (z > eye[2] - .36 * k)  # no cloth follows the hollow of the neck
    i0, i1 = np.flatnonzero(neck)[[0, -1]]
    for j in range(260):
        r = hold[:, j]
        line = np.interp(z, [z[i1], z[i0]], [r[i1], r[i0]])
        r[i0:i1] = np.maximum(r[i0:i1], (line + .012 * np.sin(np.pi * (z - z[i1]) / (z[i0] - z[i1])))[i0:i1])
        r[i1:] = np.maximum.accumulate(r[i1:] - .010 * (z[i1] - z[i1:])) + .035 * (z[i1] - z[i1:])
    from scipy.ndimage import gaussian_filter
    hold = np.concatenate([hold[:12], gaussian_filter(hold, (3, 4), mode=('nearest', 'nearest'))[12:]])
    hold[0] = .002
    for i in range(m):
        a = gap[i] + turn * (2 * np.pi - 2 * gap[i] + lap[i])
        A[i] = a
        w = (a + np.pi) % (2 * np.pi) - np.pi
        R[i] = np.interp(w, fine, hold[i]) + .010 * P.step(2 * np.pi - .5, 2 * np.pi - .1, a) * (lap[i] > .02)
    low = np.clip((eye[2] - .20 * k - z) / 1.15, 0, 1)[:, None]
    f1 = np.sin(A * 11 + .9 * np.sin(z * 2.1 + seed)[:, None] + 1.5 * np.sin(A * 2 + seed) + .7 * np.sin(A * 5))
    f1 = np.where(f1 > 0, f1 ** .8, -np.abs(f1) ** 1.6 * .8)  # round outside, narrow between
    f2 = np.sin(A * 23 + 2.2 * np.sin(z * 2.3)[:, None] + 2 * np.sin(A * 3) + seed)
    drawn = np.exp(-((A - .25) / .8) ** 2) + np.exp(-((A - 2 * np.pi) / .8) ** 2)  # folds that run to the hand
    f3 = np.sin((z[:, None] - (eye[2] - .33 * k) - .30 * np.minimum(np.abs(A - .05), np.abs(A - 2 * np.pi - .05))) * 62) * drawn * np.exp(-((z[:, None] - (eye[2] - .42 * k)) / .16) ** 2)
    R += ((.034 + .016 * np.sin(A * 2.5 + 1)) * f1 + .009 * f2) * low ** .5 * (.55 + .6 * low) + .0075 * f3 + .0025 * np.sin(z * 40 + 0)[:, None] * np.sin(A * 3) * (z < eye[2])[:, None]
    v = np.stack([x0 + np.cos(A) * R, np.sin(A) * R, np.repeat(z[:, None], n, 1) - .012 * f1 * low ** 6], 2)
    seam = (gap < .03) & (lap < .001)
    v[seam, -1] = v[seam, 0]
    down = np.r_[0, np.cumsum(np.linalg.norm(np.diff(v[:, n // 2], axis=0), axis=1))]
    across = (np.cumsum(np.linalg.norm(np.diff(v, axis=1, prepend=v[:, :1]), axis=2), 1))
    across -= across[:, n // 2:n // 2 + 1]
    i = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel()
    return v.reshape(-1, 3), np.stack([i, i + n, i + n + 1, i + 1], 1), np.stack([across.ravel(), np.repeat(down, n)], 1)


def build(name, who):
    if 'groom' not in who:
        parts = long_dress(name, who)
        v, f, flat = chador(parts, who['tall'] / 1.7356)
        far = flat[:, 1].max()
        parts = [p for p in parts if p.get('name') not in ('body', 'hands', 'girdle', 'tunic')]  # all of that is under the cloth
        return parts + [dict(kind='cloth', surf=P.thick(v, f, flat, .003), sheet=P.thick(v, f, flat, 0), img=weave('check', *CHECK), name='veil', trim=np.array(CHECK[1], float), hem=lambda q: P.step(far - .030, far - .026, q[..., 1]))]
    parts = plain(name, who)
    if who.get('settle'):  # the hands took the skirt along when they came forward: let it hang again
        for p in parts:
            if p.get('name') == 'tunic':
                zb = who['tall'] * .585
                for key in ('surf', 'sheet'):
                    v = p[key][0].copy()
                    d = np.maximum(0, zb - v[:, 2])
                    out = np.maximum(0, v[:, 0] - (.125 + .10 * d))
                    v[:, 0] -= .86 * out
                    v[:, 2] -= .62 * out * np.minimum(1, d / .3)
                    p[key] = (v, *p[key][1:])
    colour, high = who['sashed']  # a long cloth wound round the waist, in place of the narrow belt
    for p in parts:
        if p.get('name') == 'girdle':
            v = p['v']
            mid = (v[:, 2].max() + v[:, 2].min()) / 2
            t = np.clip((v[:, 2] - mid) / max(1e-6, np.percentile(np.abs(v[:, 2] - mid), 60)), -1, 1)
            c = v[:, :2].mean(0)
            v[:, :2] = c + (v[:, :2] - c) * (1.035 + .012 * np.sin(t * 9 + 3 * np.arctan2(v[:, 1] - c[1], v[:, 0] - c[0])))[:, None]
            v[:, 2] = mid + np.where(np.abs(v[:, 2] - mid) < .06, t * high / 2, v[:, 2] - mid)
            p['rgb'] = np.array(colour, float) * (.90 + .10 * np.sin(t * 9 + 3 * np.arctan2(v[:, 1] - c[1], v[:, 0] - c[0])))[:, None]
    if who.get('load'):  # a sack of flour across both arms
        v, t = L.cushion((.150, .300, .27), 120, 70, .50)
        y = np.abs(v[:, 1]) / .30
        v[:, 2] *= 1 - .22 * y ** 3
        v[:, 2] -= .055 * y ** 2.2  # it hangs over at the ends
        v = v * (1 + .012 * P.smooth_noise(v, 9, 5) + .005 * P.smooth_noise(v * [1, 2.4, 1], 26, 6) * (.5 + y))[:, None]
        rgb = np.array((206, 192, 160), float) * (1 + .04 * P.smooth_noise(v, 90, 7) + .07 * P.smooth_noise(v, 6, 8))[:, None]
        rgb[np.abs(np.abs(v[:, 1]) - .262) < .004] *= .72  # sewn shut
        hand = next(p['v'] for p in parts if p.get('name') == 'hands')
        parts.append(dict(v=v + [hand[:, 0].mean() - .015, hand[:, 1].mean(), np.percentile(hand[:, 2], 60) + .150], t=t, rgb=rgb, name='sack'))
    return parts


P.LOW.update(sack=420, veil=2800, cap=900)
# The long buttoned coat (qaba), with narrow sleeves, a broad sash, and for the well-off a cloak (aba) hung on the shoulders.
QABA = dict(P.BASE, dress='tunic', sword=False, kin={'caucasian': 1}, front=True, legs=(208, 200, 180), cut=dict(half=.265, folds=15, hem=(.185, .215), neck=(.074, .064, .014), blouse=.022), shoe=(92, 56, 38), strap=(70, 42, 30))
SHORT = dict(tip=.022, wavy=True, size=.0050, bunch=.12, top=.004)  # hair cut close, as under a turban
PEOPLE = {
    'merchant': dict(QABA, settle=True, age=.50, build=(.0, .45), length=.10, tall=1.71, weave='stripe', cloth=((196, 172, 122), (126, 62, 50), (232, 218, 180)), trim=(126, 62, 50), sashed=((228, 220, 200), .085), overcoat=((104, 76, 54), (176, 136, 70), (84, 60, 44)), hat='turban-blue', groom=SHORT, arms={'L': ((.03, .10, -.26), (.225, .045, 1.04)), 'R': ((.03, -.12, -.26), (.245, -.055, 1.08))}, palm={'L': (0, .3, 1), 'R': (0, -.3, 1)}, grip={'L': .3, 'R': .3}, seed=31, tan=(.80, .68, .58),
                     face=P.FACE(('cheek', 'cheek-volume-incr', .3), nose__nose_hump_incr=.5, head__head_oval=.4)),
    'sayyid': dict(QABA, age=.92, build=(-.3, -.1), length=.09, skin='skin_old_caucasian_male.jpg', tall=1.67, cloth=((104, 112, 98), (70, 76, 66), (150, 150, 130)), trim=(72, 78, 68), sashed=((206, 196, 170), .07), overcoat=((54, 48, 46), (74, 66, 60), (44, 40, 40)), hat='turban-dark', groom=dict(SHORT, tip=.046, size=.0056), grey=.75, arms={'L': P.DOWN['L'], 'R': ((.03, -.13, -.24), (.31, -.15, 1.14))}, palm={'L': (1, 0, .1), 'R': (0, 0, 1)}, grip={'L': .3, 'R': .75}, carry='staff', nod=.05, seed=33, tan=(.78, .66, .56),
                   face=P.FACE(('cheek', 'cheek-volume-decr', .5), nose__nose_hump_incr=.6, head__head_rectangular=.4)),
    'weaver': dict(L.W, skin=L.FEMALE.format('young'), tall=1.58, age=.30, build=(-.1, .1), cloth=((112, 44, 50), (70, 32, 40), (190, 150, 110)), trim=(196, 160, 96), belt=(70, 32, 40), cut=dict(half=.33, sleeve=.50, folds=25, blouse=.022), arms={'L': ((.03, .12, -.26), (.215, .040, 1.04)), 'R': ((.03, -.12, -.26), (.235, -.045, 1.08))}, palm={'L': (0, .3, 1), 'R': (0, -.3, 1)}, grip={'L': .5, 'R': .5}, nod=.05, seed=35, tan=(.80, .68, .58),
                   face={'head/head-oval': .6, 'nose/nose-curve-convex': .3, **L.both('eyes/eye-scale-incr', .3)}),
    'porter': dict(QABA, age=.25, build=(.45, -.3), length=.40, cut={}, skin='skin_young_caucasian_male.jpg', tall=1.69, cloth=((70, 88, 118), (52, 66, 94), (160, 150, 130)), trim=(52, 66, 94), sashed=((186, 170, 136), .06), legs=(188, 176, 148), hat='turban-plain', arms=P.HOLD, grip={'L': .35, 'R': .35}, palm=P.UPTURNED, groom=dict(SHORT, tip=.012), load=True, step=.05, seed=37, tan=(.70, .57, .48),
                   face=P.FACE(('cheek', 'cheek-bones-incr', .4), nose__nose_greek_incr=.3, head__head_square=.3)),
}
P.PEOPLE, P.build = PEOPLE, build

if __name__ == '__main__':
    P.main(sys.argv[1:])
