"""People after the fire of 70 CE: three soldiers of the Tenth Legion, and five of the city who are left. Uses the processor only.

    python3.13 tools/places/one-hill/ashes_people.py [name ... | pack]      # writes crew-ashes.glb, -colour.webp, -form.webp

They are fetched only near their stops (`crews` in place.json), and some of them stand in more than one place.
What is known. The Tenth Legion stayed in the ruined city (Josephus, War 7.5). On gravestones of this century from the Rhine, soldiers are cut in a tunic hitched
up over a belt with metal plates, a sword at the right side and a dagger at the left, some under a heavy cloak closed all round; bronze and iron helmets with a
neck guard and cheek pieces are found in many places. Mantles lay over the tunics of Judea, and women drew them over the head. What is ours. Every face, body,
pose and colour, and that these five stand where they stand. Nobody here is a portrait. Yohanan ben Zakkai and Joshua are not shown.
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location('herod_people', os.path.join(HERE, 'herod_people.py'))
H = importlib.util.module_from_spec(s)
sys.modules['herod_people'] = H
s.loader.exec_module(H)
B, C, N, A, P0 = H.B, H.C, H.N, H.A, H.P0
P0.STEM = 'crew-ashes'
P0.WORK = A.WORK = os.environ.get('ASHES_WORK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-ashes')
P0.LOW.update(wrap=2600, helmet=900, gear=3000)
os.makedirs(P0.WORK, exist_ok=True)
face, WOMAN, MAN = H.face, H.WOMAN, H.MAN
MADDER, INDIGO, CREAM, UNDYED, BROWN, OCHRE, SMOKE, LINEN = H.MADDER, H.INDIGO, H.CREAM, H.UNDYED, H.BROWN, H.OCHRE, H.SMOKE, H.LINEN
IRON, BRASS, LEATHER = (134, 132, 130), (176, 138, 74), (84, 56, 38)
base_build = H.build


def grid(v, rgb, name='carried', closed=False, thick=0.):
    """A sheet given as rows of points, with a back when it has a thickness."""
    n, m = v.shape[:2]
    i = (np.arange(n - 1)[:, None] * m + np.arange(m if closed else m - 1)[None]).ravel()
    j = i // m * m + (i + 1) % m
    f = np.stack([i, j, j + m, i + m], 1)
    q = v.reshape(-1, 3)
    if thick:
        w = q - q.mean(0)
        k = len(q)
        back = q - w / np.linalg.norm(w, axis=1)[:, None] * thick
        rim = np.concatenate([np.arange(m - 1), (n - 1) * m + np.arange(m - 1)[::-1] + 1])
        nxt = np.concatenate([np.arange(m - 1) + 1, (n - 1) * m + np.arange(m - 1)[::-1]])
        f = np.concatenate([f, f[:, ::-1] + k, np.stack([nxt, rim, rim + k, nxt + k], 1)])
        q = np.concatenate([q, back])
    c = np.broadcast_to(np.asarray(rgb, float), (len(q), 3)).copy()
    return dict(v=q, t=A.tris(f), rgb=c, name=name)


def helmet(head, metal, crest):
    """An iron or bronze bowl with a brow band, a neck guard and cheek pieces, fitted round the head it stands on."""
    top = head[:, 2].max()
    up = head[head[:, 2] > top - .13]
    c = np.array([(up[:, 0].max() + up[:, 0].min()) / 2, (up[:, 1].max() + up[:, 1].min()) / 2, top - .115])
    rx, ry, rz = np.ptp(up[:, 0]) / 2 + .010, np.ptp(up[:, 1]) / 2 + .010, .135
    parts = []
    a = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    b = np.linspace(0, np.pi / 2 - .02, 20)
    skirt = np.array([[-.055, 1.02], [-.03, 1.012]])  # the back and the sides go lower than the brow
    rows = []
    for dz, k in skirt:
        low = np.where(np.cos(a) > .35, 0, 1) * dz
        rows.append(np.stack([c[0] + rx * k * np.cos(a), c[1] + ry * k * np.sin(a), c[2] + low], 1))
    for q in b:
        r = np.cos(q) ** .82
        ridge = .003 * (np.abs(q - .22) < .05)
        rows.append(np.stack([c[0] + (rx * r + ridge) * np.cos(a), c[1] + (ry * r + ridge) * np.sin(a), np.full(72, c[2] + rz * np.sin(q))], 1))
    v = np.stack(rows)
    parts.append(grid(v, metal, 'helmet', True))
    t = np.linspace(-1.05, 1.05, 32)  # brow band
    parts.append(C.rod(np.stack([c[0] + (rx + .006) * np.cos(t), c[1] + (ry + .006) * np.sin(t), c[2] + .016 + .004 * np.cos(t)], 1), .0075, BRASS, 8))
    t = np.linspace(np.pi - 1.25, np.pi + 1.25, 30)  # neck guard, a broad flange that slopes out and down
    w = np.linspace(0, 1, 6)[:, None]
    out = .062 * np.sin((t - t[0]) / (t[-1] - t[0]) * np.pi) ** .5
    parts.append(grid(np.stack([c[0] + (rx * 1.02 + out * w) * np.cos(t), c[1] + (ry * 1.02 + out * w) * np.sin(t), c[2] - .053 - .026 * w + 0 * t], 2), metal, 'helmet', thick=.003))
    for side in (-1, 1):  # cheek pieces, cut away at the eye and the mouth
        z = np.linspace(0, 1, 16)
        fore = .60 + .16 * np.sin(z * np.pi * 2 + .4) + .10 * z
        aft = 1.62 - .52 * z ** 2
        u = np.linspace(0, 1, 9)
        g = side * (fore[:, None] * (1 - u) + aft[:, None] * u)
        near = head[(head[:, 2] < c[2]) & (head[:, 2] > top - .24)]
        zz = c[2] - .004 - .118 * z
        r = np.empty_like(g)
        for i in range(16):
            row = near[np.abs(near[:, 2] - zz[i]) < .012]
            d = row[:, :2] - c[:2]
            an, ra = np.arctan2(d[:, 1], d[:, 0]), np.hypot(d[:, 0], d[:, 1])
            for j in range(9):
                m = np.abs(an - g[i, j]) < .12
                r[i, j] = (ra[m].max() if m.any() else .085) + .009
        for _ in range(3):
            r[1:-1] = (r[:-2] + 2 * r[1:-1] + r[2:]) / 4
            r[:, 1:-1] = (r[:, :-2] + 2 * r[:, 1:-1] + r[:, 2:]) / 4
        parts.append(grid(np.stack([c[0] + r * np.cos(g), c[1] + r * np.sin(g), np.repeat(zz[:, None], 9, 1)], 2), metal, 'helmet', thick=.003))
        e = np.concatenate([np.stack([c[0] + (r[:, 0] + .001) * np.cos(g[:, 0]), c[1] + (r[:, 0] + .001) * np.sin(g[:, 0]), zz], 1)])
        parts.append(C.rod(e, .0028, BRASS, 6))
    parts.append(C.rod([[c[0], c[1], c[2] + rz - .004], [c[0], c[1], c[2] + rz + .012], [c[0], c[1], c[2] + rz + .022], [c[0], c[1], c[2] + rz + .030]], np.array([.016, .010, .015, .003]), BRASS if not crest else metal, 14))
    return parts


def arms_of(cloth, tall):
    """The belt with its plates and hanging straps, the sword at the right and the dagger at the left."""
    parts = []
    z = tall * .625
    ring = cloth[(np.abs(cloth[:, 2] - z) < .03) & (np.abs(cloth[:, 1]) < .24)]
    mid, a = np.array([(ring[:, 0].max() + ring[:, 0].min()) / 2, 0]), np.linspace(0, 2 * np.pi, 90, endpoint=False)
    an, ra = np.arctan2(ring[:, 1] - mid[1], ring[:, 0] - mid[0]), np.hypot(ring[:, 0] - mid[0], ring[:, 1] - mid[1])
    r = np.array([ra[np.abs((an - q + np.pi) % (2 * np.pi) - np.pi) < .10].max(initial=.14) for q in a])
    for _ in range(6):
        r = np.maximum(r, (np.roll(r, 1) + r + np.roll(r, -1)) / 3)
    at = lambda q, dr, dz: np.array([mid[0] + (np.interp(q % (2 * np.pi), a, r) + dr) * np.cos(q), mid[1] + (np.interp(q % (2 * np.pi), a, r) + dr) * np.sin(q), z + dz])
    parts.append(grid(np.stack([np.stack([mid[0] + (r + .005 + d) * np.cos(a), mid[1] + (r + .005 + d) * np.sin(a), np.full(90, z + h)], 1) for h, d in ((-.022, 0), (-.018, .004), (.018, .004), (.022, 0))]), LEATHER, 'carried', True))
    for q in np.arange(-1.3, 1.31, .26):  # plates of tinned bronze
        parts.append(grid(np.stack([[at(q + e, .013, h) for e in np.linspace(-.10, .10, 5)] for h in (-.019, 0, .019)]), (198, 184, 150), 'carried', thick=.002))
    for j, q in enumerate(np.linspace(-.24, .24, 5)):  # straps with studs, hanging in front
        n = 9
        p = np.stack([at(q * (1 + .12 * h), .016 + .012 * h, -.02 - .20 * h) for h in np.linspace(0, 1, n)])
        parts.append(grid(np.stack([p + [0, .0085, 0], p + [.002, 0, 0], p - [0, .0085, 0]]), LEATHER, 'carried'))
        for h in range(1, n):
            parts.append(C.rod([p[h] + [.001, 0, 0], p[h] + [.006, 0, 0]], np.array([.0062, .003]), BRASS, 8))
    for side, long, wide in ((-1, .60, .034), (1, .33, .036)):
        q = side * 1.62
        top = at(q, .040, .03)
        z_ = np.linspace(0, 1, 14)
        half = wide * np.where(z_ < .80, 1, np.clip((1 - z_) / .20, .12, 1) ** .8) * (1 if side < 0 else .8 + .35 * np.sin(z_ * np.pi) ** 2)
        e = np.linspace(0, 2 * np.pi, 16, endpoint=False)
        lean = np.array([-.10 * side * -1, 0, -1.]) * long
        body = np.stack([top + lean * h + np.stack([half[i] * np.cos(e), .012 * np.sin(e), 0 * e], 1) for i, h in enumerate(z_)])
        parts.append(grid(body, (96, 58, 42), 'carried', True))
        for h in (.03, .30, .80):
            i = int(h * 13)
            parts.append(C.rod(np.concatenate([body[i], body[i][:1]]) + [0, .002 * side, 0], .0042, BRASS, 6))
        grip = np.array([.005, 0, 1.])
        parts.append(C.rod([top, top + grip * .016, top + grip * .030], np.array([.030, .034, .020]), (150, 116, 74), 12))
        parts.append(C.rod(np.stack([top + grip * h for h in np.linspace(.03, .112, 9)]), .0125 + .0022 * np.cos(np.arange(9) * 2.6), (214, 200, 170), 10))
        parts.append(C.rod([top + grip * h for h in (.110, .122, .142, .160, .168)], np.array([.012, .025, .030, .022, .003]), (150, 116, 74), 14))
    return parts


def shoes(body, tall, nails):
    """Soles and straps on both feet: a soldier's boot has many straps, a sandal two."""
    parts = []
    for side in (-1, 1):
        foot = body[(body[:, 1] * side > 0) & (body[:, 2] < .16)]
        low = foot[foot[:, 2] < .030]
        d = np.linalg.svd(low[:, :2] - low[:, :2].mean(0), full_matrices=False)[2][0]
        d = d * np.sign(d[0])
        e, m = np.array([-d[1], d[0]]), low[:, :2].mean(0)
        u, w = (low[:, :2] - m) @ d, (low[:, :2] - m) @ e
        us = np.linspace(u.min() - .002, u.max() + .004, 22)
        lo, hi = [], []
        for q in us:
            k = np.abs(u - q) < .010
            lo.append(w[k].min() if k.any() else 0), hi.append(w[k].max() if k.any() else 0)
        lo, hi = np.array(lo), np.array(hi)
        for _ in range(3):
            lo[1:-1], hi[1:-1] = (lo[:-2] + 2 * lo[1:-1] + lo[2:]) / 4, (hi[:-2] + 2 * hi[1:-1] + hi[2:]) / 4
        ring = np.concatenate([np.stack([us, lo - .005], 1), np.stack([us, hi + .005], 1)[::-1]])
        ring = m + ring[:, :1] * d + ring[:, 1:] * e
        c = ring.mean(0)
        parts.append(grid(np.stack([np.column_stack([c + (ring - c) * k, np.full(len(ring), z)]) for k, z in ((.02, .001), (1, .001), (1.012, .008), (1, .015), (.90, .016))]), LEATHER, 'carried', True))
        uu, ww = (foot[:, :2] - m) @ d, (foot[:, :2] - m) @ e
        at = np.linspace(.10, .74, 7) if nails else np.array([.24, .60])
        for h in at:  # over the foot
            q = us[-1] - h * np.ptp(us)
            k = np.abs(uu - q - (foot[:, 2] - .03) * .5) < .009
            if k.sum() < 8:
                continue
            a = np.linspace(-1.35, 1.35, 15)
            z0, w0, r = .012, (ww[k].max() + ww[k].min()) / 2, []
            an, ra = np.arctan2(ww[k] - w0, foot[k, 2] - z0), np.hypot(ww[k] - w0, foot[k, 2] - z0)
            r = np.array([ra[np.abs(an - x) < .22].max(initial=.02) for x in a])
            r[1:-1] = np.maximum(r[1:-1], (r[:-2] + r[2:]) / 2)
            wy, wz = w0 + (r + .003) * np.sin(a), z0 + (r + .003) * np.cos(a)
            x = q + (wz - .03) * .5
            parts.append(C.rod(np.column_stack([m + x[:, None] * d + wy[:, None] * e, wz]), .0036 if nails else .0042, LEATHER, 6))
        for z in ((.085, .105, .128) if nails else (.092,)):  # round the ankle
            near = body[(body[:, 1] * side > 0) & (np.abs(body[:, 2] - z) < .006)]
            if len(near) < 12:
                continue
            c, a = (near[:, :2].max(0) + near[:, :2].min(0)) / 2, np.linspace(0, 2 * np.pi, 33)
            an, ra = np.arctan2(near[:, 1] - c[1], near[:, 0] - c[0]), np.hypot(*(near[:, :2] - c).T)
            r = np.array([ra[np.abs((an - q + np.pi) % (2 * np.pi) - np.pi) < .28].max(initial=.03) for q in a]) + .003
            parts.append(C.rod(np.column_stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a), np.full(33, z)]), .0036, LEATHER, 6))
    return parts


def wrap(name, who, parts):
    """A heavy mantle: hung loose round the figure and over the head, then let fall on the shoulders and arms by the cloth simulation."""
    tone, low, hood = who['wrap']
    T = who['tall']
    top = next(p for p in parts if p['name'] == 'top')['surf'][0]
    pts = {p['name']: p['v'] for p in parts if p['name'] in ('body', 'hands', 'head')}
    head = pts['head']
    crown, wholes = head[:, 2].max(), np.concatenate([top[::3], pts['hands'][::2], head[::20], pts['body'][::4]])
    up = head[head[:, 2] > crown - .14]
    hc = np.array([(up[:, 0].max() + up[:, 0].min()) / 2, (up[:, 1].max() + up[:, 1].min()) / 2])
    neck = T * .835
    m, zs = 104, np.concatenate([np.linspace(crown + .016, neck, 20) if hood else np.linspace(neck + .040, neck + .012, 2), np.linspace(neck - .012, T * low, 56)])
    hem = T * low
    gap = np.where(zs > neck + .03, 1.12, np.interp(zs, [hem, T * .62, neck - .10, neck + .03], [.42, .10, .16, 1.0])) if hood else np.zeros(len(zs)) + .001
    rows, last = [], None
    for i, z in enumerate(zs):
        k = np.clip((z - neck) / .06, 0, 1)
        c = hc * k + np.array([.02, 0]) * (1 - k)
        if hood:
            c = c + [.055 * np.clip((z - crown + .07) / .08, 0, 1), 0]
        phi = np.linspace(gap[i], 2 * np.pi - gap[i], m)
        near = wholes[np.abs(wholes[:, 2] - z) < .014]
        d = near[:, :2] - c
        an, ra = np.arctan2(d[:, 1], d[:, 0]) % (2 * np.pi), np.hypot(d[:, 0], d[:, 1])
        r = np.array([ra[np.abs((an - q + np.pi) % (2 * np.pi) - np.pi) < .16].max(initial=.02) for q in phi]) + .022
        for _ in range(8):  # stretched over the hollows, as cloth is
            r = np.maximum(r, (np.concatenate([r[:1], r[:-1]]) + np.concatenate([r[1:], r[-1:]])) / 2)
        if hood and z > crown - .02:
            r = np.minimum(r, .10 * np.sqrt(np.clip((crown + .018 - z) / .036, .002, 1)) + .004)
        if not hood and i == 0:
            r = np.full(m, .094)
        if last is not None:
            r = np.maximum(r, last - (.0 if z < neck else .03))
        last = r
        deep = np.clip((neck - z) / (T * .5), 0, 1)
        fold = .020 * deep * (np.sin(phi * 13 + 1.3 * np.sin(phi * 3 + who['seed'])) + .5 * np.sin(phi * 23 + who['seed']))
        rows.append(np.stack([c[0] + (r + fold + .03 * deep) * np.cos(phi), c[1] + (r + fold + .03 * deep) * np.sin(phi), np.full(m, z)], 1))
    v = np.stack(rows)
    n = len(zs)
    q = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(v[:, m // 2], axis=0), axis=1))])
    flat = np.stack([np.repeat(np.linspace(-.9, .9, m)[None], n, 0), np.repeat(q[:, None], m, 1)], 2).reshape(-1, 2)
    i = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)[None]).ravel()
    f = np.stack([i, i + m, i + m + 1, i + 1], 1)
    v = v.reshape(-1, 3)
    path = os.path.join(P0.WORK, f'wrap-{name}.npy')
    if os.path.exists(path) and not os.environ.get('PEOPLE_FRESH'):
        v = np.load(path)
    else:
        hit, at = [], 0
        hv = []
        for p in parts:
            if p['name'] in ('top', 'hands', 'head', 'body'):
                a, t = (p['sheet'][0], p['sheet'][1]) if 'sheet' in p else (p['v'], p['t'])
                if 'sheet' in p:  # its face outward, or the mantle falls through it
                    d = a[t].mean(1) - a.mean(0)
                    if (np.cross(a[t[:, 1]] - a[t[:, 0]], a[t[:, 2]] - a[t[:, 0]])[:, :2] * d[:, :2]).sum() < 0:
                        t = t[:, ::-1]
                if len(t) > 6000:
                    a, t = thin(a, t, 6000)
                hv.append(a), hit.append(t + at)
                at += len(a)
        hv, hf = np.concatenate(hv), np.concatenate(hit)
        pins = np.arange(m * (16 if hood else 1))
        if hood:  # the edges are held together at the chest
            hold = int(np.argmin(np.abs(zs - T * .72)))
            pins = np.concatenate([pins[::3], hold * m + np.r_[0:4, m - 4:m]])
        v = A.fall([hv, hv], hf, v, f, pins=pins, frames=50, move=2, wait=2, bend=.05, mass=.7, stiff=14, friction=22, gap=.006, selfgap=0, log=f'{name} wrap')
        np.save(path, v)
    img = N.woven(tone, who.get('wstripe'))
    edge = q[-1]
    parts.append(dict(kind='cloth', surf=P0.thick(v, f, flat, .005), sheet=P0.thick(v, f, flat, 0), img=img, name='wrap', cut=None, hem=lambda u: A.step(edge - .045, edge - .038, u[..., 1]) * (1 - A.step(edge - .022, edge - .016, u[..., 1])), trim=np.array(who.get('wtrim', tone), float)))
    return parts


def thin(v, t, n):
    import bpy
    P0.wipe()
    o = P0.thing('d', v, t)
    d = o.modifiers.new('d', 'DECIMATE')
    d.ratio = n / len(t)
    a, b, _ = P0.grab(o)
    return a, b


def build(name, who):
    parts = base_build(name, who)
    parts += shoes(next(p for p in parts if p['name'] == 'body')['v'], who['tall'], bool(who.get('bare')))
    if who.get('armed'):
        parts = [p for p in parts if p['name'] != 'belt']  # the soldier's own belt lies in its place
        parts += arms_of(next(p for p in parts if p['name'] == 'top')['surf'][0], who['tall'])
    if who.get('helmet'):
        parts += helmet(next(p for p in parts if p['name'] == 'head')['v'], who['helmet'], False)
    if who.get('wrap'):
        parts = wrap(name, who, parts)
    small = [p for p in parts if p['name'] == 'carried']  # one piece bakes many times faster than sixty
    if len(small) > 8:
        at = np.cumsum([0] + [len(p['v']) for p in small])
        parts = [p for p in parts if p['name'] != 'carried'] + [dict(v=np.concatenate([p['v'] for p in small]), t=np.concatenate([p['t'] + k for p, k in zip(small, at)]), rgb=np.concatenate([p['rgb'] for p in small]), name='gear')]
    return parts


C.A.build = P0.build = build
RED, SOLDIER = (142, 58, 46), dict(MAN, bare=.60, long=.86, trim=(116, 46, 38), belt=(BROWN, BROWN))
CLASP = dict(arms={'L': ((.02, .085, -.27), (.20, .045, 1.17)), 'R': ((.02, -.085, -.27), (.20, -.045, 1.17))}, palm={'L': (-1, -.3, 0), 'R': (-1, .3, 0)}, grip={'L': .6, 'R': .6})
PEOPLE = {
    'spearman': dict(SOLDIER, age=.24, build=(.55, -.1), skin=N.young('male'), tall=1.72, tunic=RED, seed=421, beard=.05, hair=(88, 66, 48), nod=.02, armed=True, helmet=IRON, **H.GRIP, pole=(2.00, .0145, True),
        face=face(head__square=.3, nose__hump_decr=.2)),
    'cloaked': dict(SOLDIER, age=.42, build=(.4, .15), skin=N.middle('male'), tall=1.70, tunic=UNDYED, seed=423, beard=.22, hair=(60, 48, 40), nod=.05, helmet=BRASS, arms=A.DOWN, wrap=((112, 74, 52), .40, False), wtrim=(84, 54, 40),
        face=face(head__square=.4, cheek__bones_incr=.4)),
    'digger': dict(SOLDIER, age=.30, build=(.5, .1), skin=N.young('male'), tall=1.74, tunic=(204, 192, 164), seed=425, beard=.12, hair=(120, 88, 58), nod=.10, armed=True, arms=A.TALK, palm={'L': (0, -1, 0), 'R': (.1, .6, .8)}, grip={'L': .35, 'R': .2},
        face=face(head__oval=.3, chin__prominent_incr=.3)),
    'elder': dict(MAN, age=.86, build=(-.3, -.2), skin=N.old('male'), tall=1.63, long=1.22, wide=.42, tunic=(196, 182, 152), tstripe=INDIGO, trim=UNDYED, belt=(UNDYED, BROWN), seed=427, beard=1.0, hair=(158, 152, 144), nod=.22, **CLASP, wrap=((146, 132, 108), .16, True), wtrim=INDIGO,
        face=face(head__age_incr=.6, nose__hump_incr=.4, cheek__volume_decr=.6)),
    'younger': dict(MAN, age=.24, build=(.15, -.35), skin=N.young('male'), tall=1.70, long=1.08, wide=.40, tunic=(140, 122, 100), tstripe=BROWN, trim=SMOKE, belt=(BROWN, SMOKE), seed=429, beard=.65, hair=(40, 32, 28), nod=.20, arms=A.HOLD, palm=A.INWARD, grip={'L': .4, 'R': .4},
        face=face(head__oval=.4, cheek__volume_decr=.6)),
    'mother': dict(WOMAN, age=.34, build=(-.15, -.05), skin=N.middle('female'), tall=1.58, long=1.24, wide=.40, tunic=(118, 92, 80), trim=(118, 92, 80), belt=(BROWN, SMOKE), seed=431, band=SMOKE, comb=dict(wave=.06), hair=(40, 32, 30), nod=.16, **CLASP, wrap=((72, 84, 104), .20, True), wtrim=CREAM,
        face=face(head__oval=.4, cheek__volume_decr=.5)),
    'girl': dict(WOMAN, age=.0, build=(-.35, -.4), skin=N.young('female'), tall=1.18, long=.90, wide=.32, tunic=(122, 104, 80), tstripe=BROWN, trim=BROWN, belt=(MADDER, BROWN), seed=433, comb=dict(wave=.08), hair=(48, 36, 30), nod=.06, arms=A.HOLD, palm=A.INWARD, grip={'L': .4, 'R': .4},
        face=face(head__round=.5, eyes__scale_incr=.4)),
    'grandmother': dict(WOMAN, age=.90, build=(-.35, -.2), skin=N.old('female'), tall=1.49, long=1.14, wide=.40, tunic=(96, 88, 80), trim=(96, 88, 80), belt=(BROWN, SMOKE), seed=435, band=SMOKE, hair=(150, 144, 138), nod=.28, **CLASP, wrap=((104, 88, 74), .20, True), wtrim=SMOKE,
        face=face(head__age_incr=.7, cheek__volume_decr=.6, nose__hump_incr=.3)),
}
A.PEOPLE = P0.PEOPLE = N.PEOPLE = C.PEOPLE = B.PEOPLE = H.PEOPLE = PEOPLE

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
