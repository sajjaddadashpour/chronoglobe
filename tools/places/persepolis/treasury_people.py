#!/usr/bin/env python3
"""The company at work in the Treasury of Persepolis: two clerks, four women, a writing table and a stack of stores.

    python3.13 tools/places/persepolis/treasury_people.py [name ... | pack]   # writes crew-treasury.glb, -colour.webp, -form.webp
    python3.13 tools/places/look.py persepolis out/ chief --crew              # a quick look at one of them

They are fetched only when a visitor comes near the Treasury (`crews` in place.json), so nobody else waits for them.

What is known. Clerks wrote Elamite on clay with a stylus, and Aramaic in ink on leather (Hallock, OIP 92, pp. 4 and 14; "Babylonian
scribes (writing) on hides", PF 1810). Charred cloth and a few spindle whorls lay in rooms of the Treasury (Schmidt I, pp. 173, 175, 185, 192). Women in
Achaemenid art outside the palace walls wear a long dress with wide sleeves; their hair hangs in one long plait or lies under a
veil, and the face is always bare (Encyclopaedia Iranica, "Achaemenid visual representations of women" and "Clothing ii").
What is ours. No picture of a working woman at Persepolis is known. The work these women do here, the plain cut, the colours,
the headcloths, the table and every face are our illustration.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for p in ('..', '.'):
    sys.path.insert(0, os.path.join(HERE, p))
import dress as D  # noqa: E402
import hair as H  # noqa: E402
import people as P0  # noqa: E402  the cutting, draping and picture tools
from body import Body, frame  # noqa: E402
from drape import fall, thing, wipe  # noqa: E402
from people import grab, hull, normals, pattern, refine, rod, shell, smooth_noise, step, thick, tris  # noqa: E402

T = P0
P0.STEM = 'crew-treasury'
P0.WORK = os.environ.get('PEOPLE_WORK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-treasury')
P0.LOW.update(body=1200, veil=2200, plait=900, tunic=4400, head=2800, hands=1300, goods=6500)
P0.FINE.update(plait=1.3)
INNER = 13380  # points of the body itself; the rest are helpers


def make_body(who):
    b = Body({**frame(who['sex'], who['age'], who['kin'], *who['build'], proportions=.3), **who.get('face', {})})
    b.v *= who['tall'] / b.v[np.unique(b.faces), 2].max()
    b.head = np.array([b.v[b.meta['joints'][k['head']]].mean(0) for k in b.meta['bones']])
    return b


def plait(end, B, E, k, dark, long, seed):
    """One long three-strand plait from the nape down the back."""
    s = np.linspace(0, 1, 420)
    c = np.stack([-.118 - .030 * np.sin(np.minimum(s * 3, 1) * np.pi / 2) - .006 * s, .004 * np.sin(s * 7), -.050 - long * s], 1)
    t = np.gradient(c, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    x = np.tile([0., 1, 0], (len(c), 1))
    n = np.cross(x, t)
    thick_, ph = (.0155 - .0065 * s) * (.6 + .4 * step(1, .97, s)), s * long / .046 * 2 * np.pi
    V, F, C, m = [], [], [], 0
    for g in range(3):
        p = ph + 2 * np.pi * g / 3
        cc = c + x * (thick_ * .95 * np.sin(p))[:, None] + n * (thick_ * .42 * np.sin(2 * p))[:, None]
        v, f, face = H.tube(cc, n, x, thick_ * .72, thick_ * .80, 14)
        hairs = .5 + .5 * np.sin(np.tile(np.arange(14), len(s)) * 2.1 + np.repeat(s, 14) * long * 700 + g)
        V.append(v)
        F.append(f + m)
        C.append((.55 + .30 * np.clip(np.abs(face), 0, 1) + .14 * np.repeat(np.sin(2 * p), 14)) * (.82 + .32 * hairs))
        m += len(v)
    v = P0.follow_head(end, B, np.concatenate(V) * k + E)
    return dict(v=v, t=np.concatenate(F), rgb=np.array(dark, float) * 1.5 * np.concatenate(C)[:, None], name='plait')


def woman_head(end, B, P, who, skin):
    """Skin, hair combed back from a parting, brows and eyes."""
    f, fuv, v0, k = B.faces, B.fuv, B.v, who['tall'] / 1.7356
    E = (B.head[B.names.index('eye.L')] + B.head[B.names.index('eye.R')]) / 2
    keep = (v0[f, 2].min(1) > E[2] - .26 * k) & (np.abs(v0[f, 1]).max(1) < .17) & (f < INNER).all(1)
    hv, ht, huv = refine(P, f[keep], B.uv[fuv[keep]], 3)
    rv, _, _ = refine(v0, f[keep], B.uv[fuv[keep]], 3)
    q = (rv - E) / k  # from between the eyes: x forward, z up
    x, y, z = q[:, 0], np.abs(q[:, 1]), q[:, 2]
    N = normals(hv, ht)
    ear = np.exp(-(((x + .073) / .024) ** 2 + ((z + .016) / .032) ** 2) ** 3) * step(.060, .067, y)
    up, hair, shade = H.combed(q, knot=(-.150, 0, -.050), wave=.05, roll=.006 if who.get('veil') else .010, seed=who['seed'])
    hair = hair * (1 - ear)
    hv = hv + N * (up * (1 - ear) * k)[:, None]
    fine = smooth_noise(q * [.4, 1, .4], 150, 5)
    arch = .0155 + .0065 * np.sin(np.clip((y - .008) / .046, 0, 1) * np.pi) - .10 * np.maximum(0, y - .036)
    brow = np.exp(-((z - arch) / .0028) ** 2) * step(.007, .013, y) * step(.054, .046, y) * step(-.02, .0, x)
    tuft = .5 + .5 * np.sin((y * .9 + z * .6) * 1900 + 2 * fine)
    hv = hv + N * (brow * .0008 * tuft)[:, None]
    dark = np.array(who['hair'], float)
    col = np.where((brow > hair)[:, None], np.array(who.get('brow', who['hair']), float) * .8, dark * 1.35 * shade[:, None])
    parts = [dict(v=hv, t=ht, uv=huv, img=skin, over=(np.maximum(hair, brow * (.45 + .35 * tuft)), col), name='head', kind=.5)]
    ev, ef, efu, euv, ref, _ = B.worn('eyes_high-poly')
    ball = ~((euv[efu][..., 0].mean(1) > .86) & (euv[efu][..., 1].mean(1) < .14))
    ef, efu = ef[ball], efu[ball]
    ev = end.follow(ev * who['tall'] / (B.raw[np.unique(f), 1].max() - B.low) / .1, ref)
    parts.append(dict(v=ev, t=tris(ef), uv=np.concatenate([euv[efu][:, [0, 1, 2]], euv[efu][:, [0, 2, 3]]]), img=np.asarray(P0.face_image('eyes_darkbrown.png').convert('RGB')).astype(float), name='eyes', kind=1.))
    if who.get('plait'):
        parts.append(plait(end, B, E, k, dark, who['plait'], who['seed']))
    return (E, k), parts


def head_of(end, B, P, who, skin=None):
    skin = P0.skin_of(who) if skin is None else skin
    return woman_head(end, B, P, who, skin) if who['sex'] == 'female' else men_head(end, B, P, who, skin)


men_head = P0.head_of  # kept before look.py or build() put ours in its place


def veil_sheet(E, k, front, back, half, d=.0135):
    """A plain cloth laid over the head. Its front edge lies on the hairline, where it is pinned."""
    ys, xs = np.arange(-round(half / d), round(half / d) + 1) * d, np.arange(0, round((front + back) / d) + 1) * d
    v, flat = [], []
    for s in xs:  # from the brow over the crown to the back
        for y in ys:
            a = max(0, abs(y) - .075)
            x = (E[0] + .012 * k - s if s < .24 else E[0] + .012 * k - .24 - .25 * (s - .24)) - .42 * a * max(0, 1 - s / .20)  # beside the face it falls behind the cheek
            z = E[2] + (.075 + .085 * np.sin(np.clip(s / .20, 0, 1) * np.pi / 2)) * k - max(0, s - .24) * .97
            v.append((x, np.sign(y) * (min(abs(y), .075) + .55 * a), z + .03 - .80 * a))
            flat.append((y, s))
    n, m = len(ys), len(xs)
    i = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel()
    pins = [j for j in range(n) if abs(ys[j]) < .062]
    v = np.array(v)
    for j in pins:  # round the brow
        y = ys[j]
        v[j] = [E[0] + (.004 - 5.2 * y * y) * k, y, E[2] + (.066 - 2.6 * y * y) * k]
    return v, np.stack([i, i + n, i + n + 1, i + 1], 1), np.array(flat), pins


def build(name, who):
    if 'goods' in who:
        return GOODS[who['goods']]()
    B = make_body(who)
    K = B.at('neck01')[2]
    steps = [P0.pose(B, who, i / 8) for i in range(9)]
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

    # ---------- the long dress: one wide cloth, sewn at the sides and gathered by a sash ----------
    zb = K * .70
    near = B.v[np.unique(faces[core])]
    near = near[(np.abs(near[:, 2] - zb) < .02) & (np.abs(near[:, 1]) < .19)]
    mid, w = (near[:, 0].max() + near[:, 0].min()) / 2, (np.ptp(near[:, 0]) / 2 + .006, near[:, 1].max() + .006)
    v, f, sew, pin, flat, n = D.tunic(K + .055, zb, who['low'] * K, w, **{**dict(mid=mid, hem=who.get('foot', (.19, .22)), seed=who['seed']), **who.get('cut', {})})
    out = cloth('tunic', pts, faces, v, f, sew, pins=pin, frames=150, move=50, wait=30, pull=8, bend=.018, mass=.45, stiff=11, friction=8, selfgap=.003)[:n]
    rim, side, trim, band = np.abs(flat[:, 1]).max(), np.abs(flat[:, 0]).max(), np.array(who['trim'], float), who.get('band', .035)
    parts.append(dict(kind='cloth', surf=thick(out, f, flat), sheet=thick(out, f, flat, 0), img=pattern(who.get('weave', 'plain'), *who['cloth']), name='tunic', trim=trim,
                      hem=lambda q: np.maximum(step(rim - band - .004, rim - band, np.abs(q[..., 1])), step(side - .026, side - .022, np.abs(q[..., 0]))), cut=lambda q: 3. * (q[..., 1].mean(1) < 0)))
    v, t, s = D.girdle(out, zb, high=who.get('sash', .040))
    parts.append(dict(v=v, t=t, rgb=np.array(who['belt'], float) * (.96 * s)[:, None], name='girdle'))
    # ---------- skin, shoes ----------
    skin = P0.skin_of(who)
    far = np.abs(B.v[faces, 1]).min(1)
    wrist = np.minimum(*(np.linalg.norm(B.v - B.head[B.names.index('wrist.' + s)], axis=1) for s in 'LR'))
    m = core & (far > .18) & (z0[faces].min(1) > K * .6) & ~((far > .33) & (wrist[faces].max(1) < .22))
    bv, bt, buv = refine(P, faces[m], B.uv[B.fuv[m]], 2)
    parts.append(dict(v=bv, t=bt, uv=buv, img=skin, name='body', kind=.5))
    m = (far > .30) & (wrist[faces].max(1) < .27) & core
    hv, ht, huv = refine(P, faces[m], B.uv[B.fuv[m]], 1)
    parts.append(dict(v=hv, t=ht, uv=huv, img=skin, name='hands', kind=.5))
    m = (z0[faces].max(1) < .125) & core
    sv, _, _ = refine(P, faces[m], B.uv[B.fuv[m]], 1)
    for s in (1, -1):
        hv, hf = hull(sv[np.sign(sv[:, 1]) == s])
        wipe()
        o = thing('shoe', hv.mean(0) + (hv - hv.mean(0)) * [1.05, 1.10, 1.05], hf)
        g = o.modifiers.new('g', 'REMESH')
        g.mode, g.voxel_size = 'VOXEL', .0016
        y = o.modifiers.new('y', 'SMOOTH')
        y.factor, y.iterations = .5, 14
        dv, dt, _ = grab(o)
        dv, col = D.shoe(dv, 0, who.get('shoe', (140, 90, 52)), (96, 58, 34), s)
        parts.append(dict(v=dv, t=dt, rgb=col, name='shoe'))
    # ---------- head ----------
    (E, k), heads = head_of(end, B, P, who, skin)
    parts += heads
    for p in heads:
        if p['name'] == 'plait':  # it lies on the back of the dress, not in it
            on, z = np.concatenate([P[np.unique(faces[core])], out]), p['v'][:, 2]
            on = on[np.abs(on[:, 1]) < .022]
            hs = np.linspace(z.min(), z.max(), 40)
            rest = np.array([np.append(on[np.abs(on[:, 2] - h) < .02, 0], 9.).min() - .004 for h in hs])
            now = np.array([np.append(p['v'][np.abs(z - h) < .02, 0], -9.).max() for h in hs])
            go = np.minimum(0, rest + .010 - now)
            go = np.convolve(np.pad(go, 2, mode='edge'), np.ones(5) / 5, 'valid')
            p['v'] = p['v'] + np.interp(z, hs, go)[:, None] * [1, 0, 0]
    if who['sex'] == 'male':
        R, at = (q[B.names.index('head')] for q in end.world())
        cv, ct, cc = P0.headgear(who['hat'], E, k, (heads[0]['under'][0] - at) @ R)
        parts.append(dict(v=P0.follow_head(end, B, cv), t=ct, rgb=cc, name='cap'))
    if who.get('veil'):  # laid over head, hair and shoulders once the dress has settled
        front, back, half = who.get('veilcut', (.0, .74, .40))
        v, f2, flat2, pins = veil_sheet(E, k, front, back, half)
        v = P0.follow_head(end, B, v)
        c = out[f].mean(1) - out.mean(0)
        back_ = (np.cross(out[f[:, 1]] - out[f[:, 0]], out[f[:, 3]] - out[f[:, 0]])[:, :2] * c[:, :2]).sum() < 0
        hh = heads[0]
        solid, faces2, m = [P, out], [tris(faces), tris(f[:, ::-1] if back_ else f) + len(P)], len(P) + len(out)
        solid.append(hh['v'])
        faces2.append(hh['t'] + m)
        under = np.concatenate(solid)
        got = cloth('veil', [under, under], np.concatenate(faces2), v, f2, pins=pins, frames=150, move=2, bend=.0015, mass=.7, stiff=6, friction=10, gap=.004)
        a, b = np.abs(flat2[:, 0]).max(), flat2[:, 1].max()
        parts.append(dict(kind='cloth', surf=thick(got, f2, flat2, .003), sheet=thick(got, f2, flat2, 0), img=pattern('plain', *who['veil']), name='veil', trim=np.array(who['veil'][1], float),
                          hem=lambda q: np.maximum(step(a - .020, a - .016, np.abs(q[..., 0])), np.maximum(step(b - .024, b - .020, q[..., 1]), step(.012, .008, q[..., 1])))))
    # ---------- what is in the hands ----------
    grip = {s: (end.at('finger3-2.' + s) + end.at('finger3-3.' + s) + end.at('wrist.' + s) * .6 + end.at('finger2-2.' + s) * .8 + end.at('finger1-3.' + s) * .6) / 4 for s in 'LR'}
    palm = {s: (end.at('finger3-1.' + s) + end.at('finger3-2.' + s)) / 2 for s in 'LR'}
    tip = end.at('finger2-3.R') * .5 + end.at('finger1-3.R') * .5
    if who.get('carry') == 'tablet':  # a pay tablet is no bigger than the palm
        parts.append(tablet(palm['L'] + [.010, -.005, .040], .088, .066, .4, name='carried'))
        v, t = rod(tip + [.030, .030, -.050], tip + [-.045, -.045, .085], .0030, .0042)
        parts.append(dict(v=v, t=t, rgb=np.full((len(v), 3), (176, 138, 80), float)))
    elif who.get('carry') == 'leather':  # a piece of leather on a board, and a reed pen
        c = palm['L'] + [.035, -.045, .026]
        for size, up, rgb in (((.155, .215, .009), 0, (120, 80, 48)), ((.140, .185, .003), .007, (212, 186, 144))):
            parts.append(slab(c + [0, 0, up], size, rgb, tilt=.25, lines=up > 0))
        v, t = rod(tip + [.028, .022, -.050], tip + [-.050, -.040, .100], .0022, .0040)
        parts.append(dict(v=v, t=t, rgb=np.full((len(v), 3), (150, 112, 60), float)))
    elif who.get('carry') == 'spindle':
        g = tip + [.012, 0, -.012]
        low = .60
        for a, b, ra, rb, c in ((g, (g[0], g[1], low + .10), .0011, .0011, (226, 214, 188)), ((g[0], g[1], low + .13), (g[0], g[1], low - .14), .0032, .0042, (120, 82, 50))):
            v, t = rod(a, b, ra, rb, 10)
            parts.append(dict(v=v, t=t, rgb=np.full((len(v), 3), c, float)))
        v, f3 = shell([(.001, .064), (.010, .060), (.019, .030), (.021, .010), (.012, -.030), (.001, -.034)][::-1], 60, lambda a: .03 * np.cos(a * 11))
        parts.append(dict(v=v + [g[0], g[1], low], t=tris(f3), rgb=np.array((226, 212, 184), float) * (1 + .10 * np.sin(v[:, 2] * 900))[:, None]))
        v, f3 = shell([(.001, .008), (.017, .006), (.019, 0), (.017, -.006), (.001, -.008)][::-1], 40)
        parts.append(dict(v=v + [g[0], g[1], low - .048], t=tris(f3), rgb=np.full((len(v), 3), (120, 104, 90), float)))
        c = grip['L']
        v, t = rod(c + [0, 0, -.13], c + [.01, 0, .20], .0055, .0050)
        parts.append(dict(v=v, t=t, rgb=np.full((len(v), 3), (112, 76, 46), float)))
        v, f3 = shell([(.001, .13), (.018, .125), (.040, .085), (.050, .030), (.040, -.020), (.012, -.050), (.001, -.052)][::-1], 90)
        v = v * (1 + .11 * smooth_noise(v, 22, 3) + .05 * smooth_noise(v, 60, 5))[:, None]
        parts.append(dict(v=v + c + [.008, 0, .135], t=tris(f3), rgb=np.array((232, 222, 200), float) * (1 + .05 * smooth_noise(v, 60, 5))[:, None], name='wool'))
        P0.LOW['wool'] = 420
    elif who.get('carry') == 'folded':
        g = (palm['L'] + palm['R']) / 2
        for i, c in enumerate(((150, 72, 58), (206, 194, 166), (74, 88, 108))):
            parts.append(folded(g + [.005, .0, .018 + i * .052], (.125 - .006 * i, .200 - .012 * i, .050), c, i + who['seed'], sag=.040 - .008 * i))
    drop = P[np.unique(faces[core]), 2].min()
    for p in parts:  # stand on the ground
        for key in ('surf', 'sheet', 'under'):
            if key in p:
                p[key] = (p[key][0] - [0, 0, drop], *p[key][1:])
        if 'v' in p:
            p['v'] = p['v'] - [0, 0, drop]
    return parts


# ---------- things ----------
def cushion(size, n=72, m=40, square=.30):
    """A rounded block, as rows of points."""
    a, h = np.meshgrid(np.linspace(-np.pi, np.pi, n, endpoint=False), np.linspace(-np.pi / 2, np.pi / 2, m))
    sg = lambda q, e: np.sign(q) * np.abs(q) ** e
    v = np.stack([sg(np.cos(h), square) * sg(np.cos(a), square) * size[0], sg(np.cos(h), square) * sg(np.sin(a), square) * size[1], sg(np.sin(h), .55) * size[2] / 2], 2).reshape(-1, 3)
    i = np.arange(n * (m - 1))
    e = i // n * n + (i + 1) % n
    return v, tris(np.stack([i, e, e + n, i + n], 1))


def spun(v, a):
    c, s = np.cos(a), np.sin(a)
    return np.stack([v[:, 0] * c - v[:, 1] * s, v[:, 0] * s + v[:, 1] * c, v[:, 2]], 1)


def folded(at, size, rgb, seed=1, turn=0., sag=0.):
    """A cloth folded several times; size: half depth, half width, height."""
    v, t = cushion(size, 120, 70)
    lay = v[:, 2] / size[2] + .5
    v = v * (1 - .035 * np.abs(np.sin(lay * np.pi * 4)) ** .5)[:, None] ** [1, 1, 0]
    v[:, 2] += .004 * smooth_noise(v, 6, seed) * (lay > .5)
    c = np.array(rgb, float) * (.84 + .16 * np.abs(np.sin(lay * np.pi * 4)) ** .5 + .03 * smooth_noise(v, 70, seed))[:, None]
    line = np.abs(np.abs(v[:, 1]) - size[1] * .74) < .006
    c[line] = np.array(rgb, float) * .72 + 42
    v[:, 2] -= sag * (np.abs(v[:, 1]) / size[1]) ** 2.5 + .4 * sag * (np.abs(v[:, 0]) / size[0]) ** 3  # it hangs over the hands
    return dict(v=spun(v, turn) + at, t=t, rgb=c, name='folded')


def tablet(at, long, wide, turn, name='tablet'):
    v, t = cushion((long / 2, wide / 2, .018), 64, 34, .42)
    r = np.array((172, 152, 126), float) * (1 - .10 * (np.sin(v[:, 0] * 2 * np.pi / .0075) > .2) * (v[:, 2] > .003) * (np.abs(v[:, 1]) < wide * .42) * (np.sin(v[:, 1] * 1900 + 9 * np.sin(v[:, 0] * 800)) > -.3))[:, None]
    return dict(v=spun(v, turn) + at, t=t, rgb=r, name=name)


def slab(at, size, rgb, tilt=0., turn=0., lines=False):
    x, y, z = np.meshgrid(np.linspace(-.5, .5, 60), np.linspace(-.5, .5, 60), [0, 1], indexing='ij')
    top = np.arange(59 * 59)
    a = (np.arange(59)[:, None] * 60 + np.arange(59)).ravel()
    v = np.stack([x[..., 1].ravel() * size[0], y[..., 1].ravel() * size[1], np.full(3600, size[2])], 1)
    u = v * [1, 1, 0]
    f = np.concatenate([np.stack([a, a + 60, a + 61, a + 1], 1), np.stack([a, a + 1, a + 61, a + 60], 1) + 3600])
    e = np.concatenate([np.arange(60), np.arange(1, 60) * 60 + 59, 3540 + np.arange(58, -1, -1), np.arange(58, 0, -1) * 60])
    g = np.roll(e, -1)
    f = np.concatenate([f, np.stack([e, e + 3600, g + 3600, g], 1)])
    v = np.concatenate([v, u])
    c = np.tile(np.array(rgb, float), (7200, 1)) * (1 + .04 * smooth_noise(v, 18, 3))[:, None]
    if lines:  # rows of ink
        ink = (np.sin(v[:, 0] * 2 * np.pi / .016) > .55) & (np.abs(v[:, 1]) < size[1] * .40) & (np.sin(v[:, 1] * 1300 + 5 * np.sin(v[:, 0] * 400)) > -.35) & (v[:, 0] > -size[0] * .1)
        c[ink] = (70, 54, 44)
    v[:, 2] -= tilt * v[:, 0] * -1 * 0 + tilt * -v[:, 0]
    return dict(v=spun(v, turn) + at, t=tris(f), rgb=c)


def box(x0, x1, y0, y1, z0, z1, rgb, round_=.35):
    v, t = cushion(((x1 - x0) / 2, (y1 - y0) / 2, z1 - z0), 56, 26, .12)
    v[:, 2] = np.clip(v[:, 2] * 1.10, -(z1 - z0) / 2, (z1 - z0) / 2)
    grain = smooth_noise(v * ([1, .06, 1] if y1 - y0 > x1 - x0 else [.06, 1, 1]), 60, int(abs(x0 * 90 + y0 * 70)) % 50)
    return dict(v=v + [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], t=t, rgb=np.array(rgb, float) * (1 + .09 * grain)[:, None], name='wood')


def basket(at, r, h, seed, fill=None):
    """A coiled basket: rows of bound reed."""
    rows = int(h / .013)
    pr = []
    for i in range(rows * 8 + 1):
        z = i / 8 * .013
        pr.append((r * (.80 + .20 * np.sin(min(z / h, 1) * 2.0)) + .0042 * np.abs(np.sin(i / 8 * np.pi)), z))
    pr = [(.001, 0)] + pr + [(pr[-1][0] - .012, h - .004), (r * .80, .05), (.001, .05)]
    v, f = shell(pr, 200)
    a = np.arctan2(v[:, 1], v[:, 0])
    row = np.floor(v[:, 2] / .013)
    tone = .84 + .16 * np.sin(a * 70 + row * 1.9)
    c = np.array((186, 148, 92), float) * tone[:, None]
    dark = (np.mod(row, 7) == 4) & (np.sin(a * 12 + row) > 0)
    c[dark] *= .55
    out = [dict(v=v + at, t=tris(f), rgb=c, name='basket')]
    if fill:
        q, g = shell([(.001, .06), (r * .55, .045), (r * .90, 0), (.001, -.02)][::-1], 90)
        q = q * (1 + .10 * smooth_noise(q, 14, seed) + .06 * smooth_noise(q, 40, seed + 1))[:, None]
        out.append(dict(v=q + at + [0, 0, h - .02], t=tris(g), rgb=np.array(fill, float) * (1 + .07 * smooth_noise(q, 60, seed))[:, None], name='wool'))
    return out


def desk():
    """A table with the lists: rows of tablets to dry, lumps of clay under a wet cloth, a roll of leather, a balance for silver."""
    wood, h = (122, 80, 48), .74
    p = [box(-.36, .36, -.85, .85, h - .045, h, wood)]
    for x in (-.29, .29):
        for y in (-.76, .76):
            p.append(box(x - .035, x + .035, y - .035, y + .035, 0, h - .04, wood))
        p.append(box(x - .018, x + .018, -.76, .76, .14, .185, wood))
    p.append(box(-.30, .30, -.785, -.745, h - .13, h - .045, wood))
    p.append(box(-.30, .30, .745, .785, h - .13, h - .045, wood))
    rng = np.random.default_rng(5)
    p.append(box(-.02, .27, -.32, .22, h, h + .014, (150, 104, 62)))
    for i in range(4):
        for j in range(7):
            if rng.random() < .86:
                p.append(tablet(np.array([.028 + i * .070, -.27 + j * .073, h + .023]) + [*rng.uniform(-.004, .004, 2), 0], rng.uniform(.045, .058), rng.uniform(.046, .060), rng.normal(0, .10)))
    p.append(dict(folded(np.array([.10, -.56, h + .045]), (.12, .15, .09), (206, 196, 170), 4), name='folded'))
    for q in ((.02, .31, .10), (.05, .375, -.06)):
        v, t = rod((-.16, 0, 0), (.16, 0, 0), .022, .022, 40)
        p.append(dict(v=spun(v, q[2]) + [q[0], q[1], h + .022], t=t, rgb=np.full((len(v), 3), (206, 176, 130), float), name='roll'))
    x, y = .12, .64  # the balance: a stand, a beam, two pans and a few weights
    metal = (176, 128, 70)
    for a, b, r in (((x, y, h), (x, y, h + .30), .008), ((x, y - .15, h + .30), (x, y + .15, h + .30), .006)):
        v, t = rod(a, b, r, r)
        p.append(dict(v=v, t=t, rgb=np.full((len(v), 3), metal, float)))
    v, f = shell([(.001, .016), (.060, .012), (.065, .002), (.001, 0)][::-1], 48)
    p.append(dict(v=v + [x, y, h], t=tris(f), rgb=np.full((len(v), 3), metal, float)))
    for s, z in ((-1, .10), (1, .12)):
        for a in (0, 2.09, 4.19):
            v, t = rod((x, y + s * .145, h + .30), (x + .045 * np.cos(a), y + s * .145 + .045 * np.sin(a), h + z), .0011, .0011, 6)
            p.append(dict(v=v, t=t, rgb=np.full((len(v), 3), (90, 66, 44), float)))
        v, f = shell([(.001, -.010), (.030, -.006), (.050, .003), (.048, .005), (.028, -.003), (.001, -.007)], 40)
        p.append(dict(v=v + [x, y + s * .145, h + z], t=tris(f), rgb=np.full((len(v), 3), metal, float)))
    return p


def stores():
    """Folded cloth on a low bench, baskets of wool, a pile on a mat."""
    wood = (116, 78, 48)
    p = [box(-.26, .26, -.75, .75, .36, .40, wood)]
    for x in (-.20, .20):
        for y in (-.66, .66):
            p.append(box(x - .03, x + .03, y - .03, y + .03, 0, .37, wood))
    dyes = [(148, 72, 58), (206, 194, 166), (74, 88, 108), (178, 146, 92), (190, 178, 150), (112, 64, 66), (100, 108, 88)]
    k = 0
    for y, n in ((-.50, 5), (.0, 6), (.48, 4)):
        for i in range(n):
            p.append(folded(np.array([.01 * ((k * 7) % 3 - 1), y + .008 * ((k * 5) % 3 - 1), .425 + i * .054]), (.19 - .004 * i, .215 - .005 * i, .052), dyes[(k * 3 + i) % 7], k, .05 * ((k * 11) % 5 - 2)))
            k += 1
    p += basket(np.array([.58, .42, 0]), .21, .30, 2, (230, 220, 196))
    p += basket(np.array([.62, -.12, 0]), .18, .24, 5, (150, 80, 64))
    p += basket(np.array([.50, -.62, 0]), .20, .34, 8, (150, 122, 92))
    return p


GOODS = {'desk': desk, 'stores': stores}
P0.LOW.update(wood=300, basket=1100, folded=260, tablet=44, roll=120)

BLACK, GREY = (46, 34, 28), (142, 134, 126)
FEMALE = 'skin_{}_caucasian_female.jpg'
UP = {'L': (0, 1, .35), 'R': (0, -1, .35)}


def both(name, k):
    a, b = name.split('/')
    return {f'{a}/{s}-{b}': k for s in 'lr'}


W = dict(sex='female', hair=BLACK, kin={'caucasian': 1}, low=.055, foot=(.21, .23), grip={'L': .3, 'R': .3}, palm=UP, trim=(150, 60, 46), belt=(150, 60, 46), tan=(.84, .74, .65))
M = dict(sex='male', low=.10, foot=(.20, .22), kin={'caucasian': 1}, cut=dict(half=.37, sleeve=.50, folds=21, blouse=.035))
WRITE = {'L': ((.03, .09, -.26), (.235, .050, 1.13)), 'R': ((.03, -.13, -.24), (.265, -.035, 1.215))}
PEOPLE = {
    'chief': dict(W, skin=FEMALE.format('middleage'), tall=1.60, age=.55, build=(-.1, .35), cloth=((128, 44, 46), (206, 164, 84), (224, 206, 164)), trim=(206, 170, 96), belt=(206, 170, 96), band=.055, cut=dict(half=.36, sleeve=.56, deep=.24, folds=29, blouse=.022), veil=((226, 214, 186), (150, 60, 46), (190, 170, 130)), veilcut=(.0, .60, .36),
                  arms={'L': ((.03, .12, -.26), (.215, .040, 1.02)), 'R': ((.03, -.12, -.26), (.235, -.045, 1.06))}, palm={'L': (0, .3, 1), 'R': (0, -.3, 1)}, grip={'L': .30, 'R': .30}, seed=5,
                  face={'head/head-oval': .5, 'nose/nose-hump-incr': .4, 'chin/chin-prominent-incr': .2, **both('cheek/cheek-bones-incr', .4)}),
    'spinner': dict(W, skin=FEMALE.format('young'), tall=1.55, age=.15, build=(-.2, -.2), cloth=((176, 140, 84), (120, 70, 46), (226, 206, 158)), trim=(52, 76, 112), belt=(52, 76, 112), cut=dict(half=.33, sleeve=.50, folds=23, blouse=.022), plait=.46, tan=(.78, .67, .57), carry='spindle',
                    arms={'L': ((.02, .13, -.24), (.235, .165, 1.22)), 'R': ((.03, -.11, -.24), (.300, -.090, 1.17))}, palm={'L': (0, -.2, 1), 'R': (0, .4, 1)}, grip={'L': .75, 'R': .55}, nod=.14, turn=-.10, seed=8,
                    face={'head/head-oval': .7, 'nose/nose-curve-convex': .3, 'mouth/mouth-lowerlip-volume-incr': .3, **both('eyes/eye-scale-incr', .3)}),
    'folder': dict(W, skin=FEMALE.format('young'), tall=1.62, age=.35, build=(.15, .15), cloth=((74, 96, 122), (196, 166, 110), (60, 44, 60)), trim=(206, 180, 120), belt=(206, 180, 120), cut=dict(half=.34, sleeve=.52, folds=23, blouse=.022), plait=.40, tan=(.74, .62, .52), carry='folded',
                   arms={'L': ((.02, .085, -.27), (.262, .105, 1.045)), 'R': ((.02, -.085, -.27), (.262, -.105, 1.045))}, grip={'L': .12, 'R': .12}, step=.04, seed=9,
                   face={'head/head-round': .4, 'nose/nose-width3-incr': .3, 'mouth/mouth-scale-horiz-incr': .3, **both('cheek/cheek-bones-incr', .3)}),
    'elder': dict(W, skin=FEMALE.format('old'), tall=1.50, age=.90, build=(-.2, .1), hair=GREY, brow=(120, 112, 104), cloth=((190, 178, 148), (120, 70, 46), (226, 206, 158)), trim=(120, 82, 56), belt=(120, 82, 56), cut=dict(half=.33, sleeve=.50, folds=21, blouse=.026), veil=((136, 82, 62), (206, 180, 130), (110, 60, 46)), tan=(.80, .70, .61),
                  arms={'L': ((.03, .11, -.26), (.215, .035, 1.00)), 'R': ((.03, -.11, -.26), (.235, -.035, 1.04))}, palm={'L': (0, .3, 1), 'R': (0, -.3, 1)}, nod=.08, seed=12,
                  face={'head/head-age-incr': .5, 'nose/nose-hump-incr': .5, **both('cheek/cheek-volume-decr', .5), **both('eyes/eye-bag-incr', .4)}),
    # The two clerks. The one who writes on clay is dressed as a man of the court's offices might be, the one with ink as a Babylonian.
    'clerk': dict(P0.BASE, **{**M, 'age': .35, 'build': (-.2, .1)}, skin='skin_young_caucasian_male.jpg', tall=1.68, cloth=((206, 192, 158), (120, 70, 46), (226, 206, 158)), trim=(150, 58, 44), belt=(150, 58, 44), hat='fillet', groom=dict(tip=.020, size=.0066), carry='tablet', arms=WRITE, nod=.20, tan=(.80, .70, .61),
                  face=P0.FACE(('cheek', 'cheek-volume-decr', .3), nose__nose_hump_incr=.4, head__head_oval=.6)),
    'inkman': dict(P0.BASE, **{**M, 'age': .75, 'build': (-.1, .4)}, tall=1.65, cloth=((112, 74, 62), (206, 180, 130), (226, 206, 158)), trim=(206, 180, 130), belt=(206, 180, 130), hat='round', groom=dict(tip=.045, wavy=True, size=.0074), grey=.35, carry='leather', arms=WRITE, nod=.20, tan=(.72, .60, .50),
                   face=P0.FACE(('cheek', 'cheek-volume-incr', .4), nose__nose_volume_incr=.5, head__head_round=.4)),
    'desk': dict(goods='desk'),
    'stores': dict(goods='stores'),
}
for i, n in enumerate(('clerk', 'inkman')):
    PEOPLE[n].update(grip={'L': .22, 'R': .72}, palm={'L': (.6, 1, .3), 'R': (0, .4, 1)}, seed=21 + i)
P0.PEOPLE, P0.build = PEOPLE, build

if __name__ == '__main__':
    P0.main(sys.argv[1:])
