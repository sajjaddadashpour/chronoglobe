"""Clothes for the people of any place, cut in one piece as they were woven, and what holds them: tunic, girdle, sandals.

tunic() gives the flat cloth and its seams for the solver in drape.py. It is longer than the wearer and gathered by a cord at
the waist, so the cloth above hangs over the girdle and the folds below run on from those above, as in Roman paintings.
Metres; x forward, y left, z up.
"""
import numpy as np


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def tunic(top, zb, z0, waist, half=.34, sleeve=.44, deep=.21, blouse=.055, neck=(.080, .068, .014), d=.0145, hem=(.20, .22), folds=19, seed=1, mid=.008, full=1.):
    """top: height of the shoulder line, zb: of the girdle, z0: of the hem. half: half the width of the cloth, sleeve: half its
    width at the arms, deep: depth of the armholes, blouse: how much more cloth than body there is above the girdle.
    full: how deep the folds begin.
    Returns points, faces, seams, pinned points, flat places (across, along), number of cloth points."""
    LEN, belt = top - z0 + blouse, top - zb + blouse
    ys, ss = np.arange(-round(sleeve / d), round(sleeve / d) + 1) * d, np.arange(-round(LEN / d), round(LEN / d) + 1) * d
    hole = lambda y, s: np.hypot(y / neck[0], (s - neck[2]) / neck[1])
    rng = np.random.default_rng(seed)
    p1, p2 = rng.uniform(0, 6, 2)
    idx, v, flat = {}, [], []
    for j, s in enumerate(ss):
        for i, y in enumerate(ys):
            if (abs(y) > half + 1e-6 and abs(s) > deep) or hole(y, s) < 1:
                continue
            h = hole(y, s)
            if h < 2 and min(hole(y + p * d, s + q * d) for p in (-1, 0, 1) for q in (-1, 0, 1)) < 1:  # the edge of the neck, drawn round
                y, s1 = y / h, neck[2] + (s - neck[2]) / h
            else:
                s1 = s
            a, r = abs(s1), .13
            m = min(a / r, 1) * np.pi / 2
            idx[i, j] = len(v)
            p = np.array((np.sign(s1) * (r * np.sin(m) + .03 * (a > r)) * 1.25 + .012, y, top - (r - r * np.cos(m)) * .6 - max(0, a - r) - .15 * max(0, abs(y) - .12)))
            if a > deep:  # below the arms it begins as a tube, already laid in folds
                g = y / half * np.pi / 2
                g = g if s1 > 0 else np.pi - g
                w = np.sin(folds * g + .9 * np.sin(2 * g + p1) + .6 * np.sin(3 * g + p2)) + .25 * np.sin(2 * folds * g + p2)
                if a < belt:
                    t = (a - deep) / (belt - deep)
                    zt, bulge = top - .16 - (top - .16 - zb) * t, .035 * np.sin(np.pi * t) + .03 * (1 - t)
                    rx, ry, deepness = waist[0] + bulge, waist[1] + bulge + .03 * (1 - t), .011 * t
                else:
                    t = (a - belt) / (LEN - belt)
                    zt, rx, ry = zb - (a - belt), waist[0] + (hem[0] - waist[0]) * t ** .7, waist[1] + (hem[1] - waist[1]) * t ** .7
                    deepness = .011 + .009 * t
                deepness *= full
                q = np.array((np.cos(g) * (rx + deepness * w) + mid, np.sin(g) * (ry + deepness * w), zt))
                k = step(deep, deep + .10, a)
                p = p * (1 - k) + q * k
            v.append(tuple(p))
            flat.append((y, s1))
    f = [(idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]) for i, j in idx if all(k in idx for k in ((i + 1, j), (i, j + 1), (i + 1, j + 1)))]
    n, sew, ring = len(ss), [], []
    for (i, j), k in idx.items():
        m = (i, n - 1 - j)
        if j < n // 2 and m in idx and abs(ys[i]) > .2:
            side = (i - 1, j) not in idx or (i + 1, j) not in idx
            if (side and abs(ys[i]) < sleeve - 1e-6) or ((i, j - 1) not in idx and abs(ys[i]) > half - 1e-6):
                sew.append((k, idx[m]))
        row = abs(j - n // 2) - round(belt / d)
        if abs(row) <= 1 and abs(ys[i]) <= half + 1e-6:
            a = ys[i] / half * np.pi / 2
            ring.append((np.cos(a) * (waist[0] + .012 if j > n // 2 else -waist[0]) + mid, np.sin(a) * waist[1], zb - row * .008))
            sew.append((k, len(v) + len(ring) - 1))
    return np.array(v + ring), np.array(f), sew, np.arange(len(v), len(v) + len(ring)), np.array(flat), len(v)


def around(v, grid, free, inside, c, gap=.022):
    """Moves the points of an upper cloth (rows, columns) out from the axis through c until they clear what is worn below."""
    M, N = grid
    q = v.reshape(M, N, 3).copy()
    ang, r = np.arctan2(inside[:, 1] - c[1], inside[:, 0] - c[0]), np.hypot(inside[:, 0] - c[0], inside[:, 1] - c[1])
    dx, dy = q[..., 0] - c[0], q[..., 1] - c[1]
    a, r0 = np.arctan2(dy, dx), np.hypot(dx, dy)
    need = r0.copy()
    for j in range(free, M):
        z = np.abs(inside[:, 2] - q[j, 0, 2]) < .035
        for i in range(N):
            m = z & (np.abs(np.angle(np.exp(1j * (ang - a[j, i])))) < .14)
            if m.any():
                need[j, i] = max(need[j, i], r[m].max() + gap)
    for j in range(free + 1, M):  # it hangs: nothing below lies further in than what is above, or not much
        need[j] = np.maximum(need[j], need[j - 1] - .012)
    for _ in range(4):
        s = need.copy()
        s[free:, 1:-1] = (need[free:, :-2] + 2 * need[free:, 1:-1] + need[free:, 2:]) / 4
        need = np.maximum(need, s)
    k = need / np.maximum(r0, 1e-6)
    q[..., 0], q[..., 1] = c[0] + dx * k, c[1] + dy * k
    return q.reshape(-1, 3)


def girdle(cloth, z, high=.020, n=160, proud=0.):
    """A narrow band laid round the cloth as it hangs at height z, with a knot in front. `proud`: how far it stands off.
    Returns points, triangles, light and dark."""
    near = cloth[(np.abs(cloth[:, 2] - z) < .014) & (np.abs(cloth[:, 1]) < .24)]
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    pa, pr = np.arctan2(near[:, 1], near[:, 0] - .008), np.hypot(near[:, 0] - .008, near[:, 1])
    r = np.array([np.percentile(pr[np.abs(np.angle(np.exp(1j * (pa - q)))) < .16], 70) for q in a])
    k = np.exp(-.5 * (np.arange(-12, 13) / 5) ** 2)
    r = np.convolve(np.r_[r[-12:], r, r[:12]], k / k.sum(), 'valid') + proud
    pr = [(-.5, -.004), (-.42, .0025), (0, .0042), (.42, .0025), (.5, -.004)]
    v = [np.stack([np.cos(a) * (r + o) + .008, np.sin(a) * (r + o), z + h * high + .003 * np.sin(2 * a + 1)], 1) for h, o in pr]
    i = np.arange(n * (len(pr) - 1))
    e = i // n * n + (i + 1) % n
    t = np.concatenate([np.stack([i, e, e + n], 1), np.stack([i, e + n, i + n], 1)])
    V, S = np.concatenate(v), np.repeat([.6, .95, 1.05, .95, .6], n)
    x0 = r[0] + .012
    for y, w, long, lean in ((0, .013, 0, 0), (-.006, .006, .13, -.10), (.007, .006, .10, .14)):  # the knot and its two ends
        if long:
            h = np.linspace(0, 1, 9)
            c = np.stack([x0 + .004 + .006 * np.sin(h * 5 + y * 200), y + lean * h * long, z - h * long], 1)
            p = np.concatenate([c + [0, -w, 0], c + [.003, 0, 0], c + [0, w, 0], c + [-.003, 0, 0]])
            m = len(h)
            q = np.arange(m - 1)
            tt = np.concatenate([np.concatenate([np.stack([q + g * m, q + 1 + g * m, q + 1 + (g + 1) % 4 * m], 1), np.stack([q + g * m, q + 1 + (g + 1) % 4 * m, q + (g + 1) % 4 * m], 1)]) for g in range(4)])
        else:
            u, b = np.meshgrid(np.linspace(0, 2 * np.pi, 16, endpoint=False), np.linspace(0, np.pi, 9))
            p = np.stack([x0 + .009 * np.sin(b) * np.cos(u), y + w * np.sin(b) * np.sin(u), z + .011 * np.cos(b)], 2).reshape(-1, 3)
            q = np.arange(16 * 8)
            g = q // 16 * 16 + (q + 1) % 16
            tt = np.concatenate([np.stack([q, q + 16, g + 16], 1), np.stack([q, g + 16, g], 1)])
        t = np.concatenate([t, tt + len(V)])
        V, S = np.concatenate([V, p]), np.r_[S, np.full(len(p), .9)]
    return V, t, S


def sandals(v0):
    """Straps of an open sandal on a bare foot. v0: points of legs and feet in the first pose. Returns 0..1 for each point."""
    out = np.zeros(len(v0))
    for s in (1, -1):
        on = np.sign(v0[:, 1]) == s
        p = v0[on]
        low = p[p[:, 2] < .05]
        a, b = low[:, 0].min(), low[:, 0].max()
        mid = np.array([np.median(low[(low[:, 0] > a + (b - a) * q) & (low[:, 0] < a + (b - a) * (q + .15)), 1]) for q in (.05, .65)])
        u = (p[:, 0] - a) / (b - a)
        y = (p[:, 1] - (mid[0] + (mid[1] - mid[0]) * np.clip((u - .1) / .6, 0, 1.2))) * s  # outward from the middle of the foot
        z = p[:, 2]
        band = lambda q, w: step(w, w * .6, np.abs(q))
        top = step(.018, .026, z) * step(.13, .12, z)
        k = band(z - .098 - .10 * (u - .22), .0055)  # round the ankle
        k = np.maximum(k, band(u - .50 - .3 * y, .024) * step(.004, .010, z) * step(.14, .12, z))  # over the instep
        k = np.maximum(k, band(z - .050 - .08 * u, .0050) * step(.52, .48, u))  # round the heel
        for g in (1, -1):  # from between the toes to both sides
            k = np.maximum(k, band(y + .012 - g * (.80 - u) * .16, .0050) * top * step(.48, .52, u) * step(.82, .79, u))
        k = np.maximum(k, band(y + .012, .0045) * top * step(.76, .79, u) * step(.90, .86, u))
        k = np.maximum(k, band(y, .006) * top * step(.50, .47, u) * step(.24, .28, u) * step(.13, .11, z))  # up the front to the ankle
        out[on] = k
    return out


def cape(mid, z, long, wide=2.25, N=81, d=.0165):
    """An overcoat hung on the shoulders, open in front, as rows (from the neck down) and columns (round the back).
    mid: middle of the neck, z: height of the shoulders there. Returns points, faces, flat places, (rows, columns), number of pinned rows."""
    M = int(long / d)
    u, h = np.linspace(-1, 1, N), np.arange(M) * d
    U, H = np.meshgrid(u, h, indexing='xy')
    a = np.pi + U * wide  # 0 is forward
    out = np.interp(H, [0, .05, .16, .22, long], [.068, .108, .200, .232, .30])
    drop = np.interp(H, [0, .05, .16, .22, long], [-.004, .008, .040, .090, .090 + long - .22])
    deep = .012 * np.clip((H - .2) / .3, 0, 1)
    w = np.sin(U * 26 + 1.2 * np.sin(U * 5)) * deep
    flatter = np.interp(H, [0, .16, .4], [1, .62, .74])
    v = np.stack([mid[0] - .010 + np.cos(a) * (out + w) * flatter, mid[1] + np.sin(a) * (out + w), z - drop], 2).reshape(-1, 3)
    f = np.array([(j * N + i, j * N + i + 1, (j + 1) * N + i + 1, (j + 1) * N + i) for j in range(M - 1) for i in range(N - 1)])
    return v, f, np.stack([U * wide * .27, H], 2).reshape(-1, 2), (M, N), 10


def shoe(v, straps=3, leather=(150, 96, 52), strap=(96, 58, 34), side=1):
    """A low leather shoe from the dense, smooth shape of one foot: `straps` bands over the instep, each closed with a button on
    the outer side, as on the feet of the Persians; 0: a shoe laced round the ankle, as the Medes wear. Returns points, colours."""
    c = v.mean(0)
    a, b = v[:, 0].min(), v[:, 0].max()
    u, z = (v[:, 0] - a) / (b - a), v[:, 2]
    n = v - np.array([1, 1, .35]) * c
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    k, knob = np.zeros(len(v)), np.zeros(len(v))
    band = lambda q, w: step(w, w * .7, np.abs(q))
    if straps:
        for i in range(straps):
            at = .36 + .115 * i
            k = np.maximum(k, band(u - at - .12 * (z - .05), .030) * step(.016, .022, z))
            q = np.array([a + (b - a) * at, np.nan, .036 - .002 * i])
            knob = np.maximum(knob, np.clip(1 - (((v[:, 0] - q[0]) / .0062) ** 2 + ((z - q[2]) / .0062) ** 2), 0, 1) ** .5 * (np.sign(v[:, 1] - c[1]) == side))
    else:
        k = np.maximum(band(z - .082 - .05 * (u - .2), .0060), band(u - .46 + 1.6 * (z - .055), .034) * step(.030, .038, z))
        k = np.maximum(k, band(z - .066 - .05 * (u - .2), .0045))
    sole = step(.013, .009, z)
    out = v + n * (.0022 * k + .0045 * knob + .0020 * sole)[:, None]
    out[:, 2] = np.maximum(out[:, 2], .001)
    col = np.array(leather, float) * (1 - .03 * np.sin(v[:, 0] * 260 + 60 * v[:, 2])[:, None] * step(.45, .7, u)[:, None])
    for w, tone in ((k, strap), (knob, (206, 170, 96)), (sole, np.array(leather) * .45)):
        col = col * (1 - w[:, None]) + np.array(tone, float) * w[:, None]
    return out, col
