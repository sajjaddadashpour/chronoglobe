#!/usr/bin/env python3
"""The people of the Ugarit model: bodies from MakeHuman, dress draped in Blender, with the tools made for Persepolis.

    python3.13 -m pip install bpy numpy pillow scipy
    python3.13 tools/places/ugarit/people.py [name ...]  # writes people.glb, people-colour.webp, people-form.webp

Egyptian tomb paintings of about 1400 BC show men of Syria in long white robes with coloured seams and bands wound
round the body, trimmed beards, and bobbed hair under a fillet. The robe and hair of `official` follow a description of
those paintings. All else here is an illustration: short tunics for work, long dresses and head cloths for women.
Faces are nobody's portrait.
"""
import importlib.util
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[0] = os.path.join(HERE, '..')
spec = importlib.util.spec_from_file_location('persian', os.path.join(HERE, '..', 'persepolis', 'people.py'))
T = importlib.util.module_from_spec(spec)  # the tools, not the people
spec.loader.exec_module(T)
import dress as D  # noqa: E402
import hair as H  # noqa: E402
from body import Body, face_image, frame  # noqa: E402

T.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'ugarit')
T.WORK = os.environ.get('PEOPLE_WORK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-ugarit')
T.LOW.update(legs=900, arms=1700, mantle=1700, jar=700, basket=700)
T.FINE.update(arms=1.2)
step = T.step


def make_body(who):
    if not who.get('woman'):
        return T.make_body(who)
    q = 'female-young-averagemuscle-averageweight'
    b = Body({'macrodetails/caucasian-female-young': 1 - who['age'], 'macrodetails/caucasian-female-old': who['age'], f'macrodetails/universal-{q}': 1, f'macrodetails/proportions/{q}-idealproportions': .5, **who.get('face', {})})
    if 'build' in who:
        b = Body({**frame('female', who['age'], who.get('kin'), *who['build'], proportions=.5), **who.get('face', {})})
    b.v *= who['tall'] / b.v[np.unique(b.faces), 2].max()
    b.head = np.array([b.v[b.meta['joints'][k['head']]].mean(0) for k in b.meta['bones']])
    return b


def weave(ground, a, b, kind):
    """A tile of 24 x 24 cm, woven plainly, with narrow stripes or a checked band."""
    im = np.asarray(T.pattern('plain', ground, a, b)).copy()
    n = len(im)
    y, x = np.mgrid[0:n, 0:n]
    if kind == 'stripe':
        for at, w, c in ((60, 9, a), (84, 4, b), (316, 9, a), (340, 4, b)):
            im[np.abs(x - at) < w] = im[np.abs(x - at) < w] * .15 + np.array(c) * .85
    if kind == 'dots':
        im[np.hypot((x % 128) - 64, (y % 128) - 64) < 11] = a
    return im


def shaven(b, P, who):
    """Head without a beard; hair combed back from a parting and mostly under a cloth."""
    f, fuv = b.faces, b.fuv
    v0, k = b.v, who['tall'] / 1.7356
    E = (b.head[b.names.index('eye.L')] + b.head[b.names.index('eye.R')]) / 2
    keep = (v0[f, 2].min(1) > E[2] - .26 * k) & (np.abs(v0[f, 1]).max(1) < .17) & (f < 13380).all(1)
    hv, ht, huv = T.refine(P, f[keep], b.uv[fuv[keep]], 3)
    rv, _, _ = T.refine(v0, f[keep], b.uv[fuv[keep]], 3)
    q = (rv - E) / k
    x, y, zz = q[:, 0], np.abs(q[:, 1]), q[:, 2]
    N = T.normals(hv, ht)
    line = .052 - .010 * np.cos(np.clip(y / .05, 0, 1) * np.pi / 2) ** 8 - np.maximum(0, .030 - x) * 1.7
    hair = step(-.003, .006, zz - np.where(x > -.045, line, -.09)) * step(-.13, -.11, zz)
    ear = np.exp(-(((x + .073) / .030) ** 2 + ((zz + .014) / .038) ** 2) ** 3) * step(.056, .064, y)
    hair *= 1 - ear
    ang = np.arctan2(q[:, 1], x + .065)
    fine = T.smooth_noise(q * [.4, 1, .4], 150, 5)
    s = .5 + .5 * np.sin(zz * 210 + 30 * y + 4 * T.smooth_noise(q, 9, 3))
    hv = hv + N * (hair * (.007 + .003 * s + .0006 * fine))[:, None]
    arch = .0185 + .0085 * np.sin(np.clip((y - .008) / .046, 0, 1) * np.pi) - .10 * np.maximum(0, y - .036)
    brow = np.exp(-((zz - arch) / .0032) ** 2) * step(.007, .013, y) * step(.054, .046, y) * step(-.02, .0, x)
    tuft = .5 + .5 * np.sin((y * .9 + zz * .6) * 1900 + 2 * fine)
    col = np.array(who['hair'], float) * (.6 + .8 * s + .1 * fine + 0 * ang)[:, None]
    return (hv, ht, huv, np.maximum(hair, brow * (.6 + .2 * tuft)), col), (E, k)


def crop(b, P, who):
    """Head without a beard, with hair from hair.py: locks for men, combed back to a knot for women."""
    f, fuv, v0, k = b.faces, b.fuv, b.v, who['tall'] / 1.7356
    E = (b.head[b.names.index('eye.L')] + b.head[b.names.index('eye.R')]) / 2
    keep = (v0[f, 2].min(1) > E[2] - .30 * k) & (np.abs(v0[f, 1]).max(1) < .17) & (f < 13380).all(1)
    hv, ht, huv = T.refine(P, f[keep], b.uv[fuv[keep]], 3)
    rv, _, _ = T.refine(v0, f[keep], b.uv[fuv[keep]], 3)
    q = (rv - E) / k
    x, y, zz = q[:, 0], np.abs(q[:, 1]), q[:, 2]
    N = T.normals(hv, ht)
    ear = np.exp(-(((x + .073) / .024) ** 2 + ((zz + .016) / .032) ** 2) ** 3) * step(.060, .067, y)
    if who.get('woman'):
        up, hair, shade = H.combed(q, seed=who['seed'])
        if who.get('curls'):
            u2, z2, s2 = H.curls(q, seed=who['seed'])
            up, hair, shade = np.maximum(up, u2), np.maximum(hair, z2), np.where(z2 > .5, s2, shade)
    else:
        up, hair, shade = H.locks(q, seed=who['seed'], **who.get('locks', {}))
    hair = hair * (1 - ear)
    hv = hv + N * (up * (1 - ear) * k)[:, None]
    fine = T.smooth_noise(q * [.4, 1, .4], 150, 5)
    arch = .0155 + .0065 * np.sin(np.clip((y - .008) / .046, 0, 1) * np.pi) - .10 * np.maximum(0, y - .036)
    thin = .0026 if who.get('woman') else .0036
    brow = np.exp(-((zz - arch) / thin) ** 2) * step(.007, .013, y) * step(.054, .046, y) * step(-.02, .0, x)
    tuft = .5 + .5 * np.sin((y * .9 + zz * .6) * 1900 + 2 * fine)
    hv = hv + N * (brow * .0008 * tuft)[:, None]
    col = np.array(who['hair'], float) * shade[:, None]
    if not who.get('woman'):  # shaven, but a beard still shows as a shadow
        cheek = -.030 - .034 * step(-.055, .012, x)
        lips = np.exp(-((zz + .0645) / .0100) ** 4 - (y / .0265) ** 4) * step(-.005, .005, x)
        beard = np.maximum(step(.010, -.012, zz - cheek) * step(-.150, -.115, zz) * step(-.080, -.060, x), step(-.040, -.046, zz) * step(.034, .026, y) * step(-.01, .01, x)) * (1 - lips) * (1 - ear)
        beard = beard * who.get('stubble', .13) * (.75 + .25 * np.clip(fine, -1, 1))
        col = np.where((beard > hair)[:, None], np.array(who['hair'], float) * 1.25, col)
        hair = np.maximum(hair, beard)
    col = np.where((brow > hair)[:, None], np.array(who['hair'], float) * .8, col)
    return (hv, ht, huv, np.maximum(hair, brow * (.45 + .35 * tuft)), col), (E, k)


def head_of(end, B, P, who, skin=None):
    """Skin, hair and eyes of the head. Returns where the eyes are and the parts."""
    body = B.faces
    if skin is None:
        skin = np.clip(np.asarray(face_image(who['skin']).convert('RGB')).astype(float) * np.array(who.get('tan', (.86, .78, .70))), 0, 255)
    make = crop if who.get('crop') else shaven if who.get('woman') or who.get('shaven') else T.head_parts
    (hv, ht, huv, hairy, col), (E, k) = make(end, P, dict(who, hat='fillet'))
    parts = [dict(v=hv, t=ht, uv=huv, img=skin, over=(hairy, col), name='head', kind=.5)]
    ev, ef, efu, euv, ref, _ = B.worn('eyes_high-poly')
    ball = ~((euv[efu][..., 0].mean(1) > .86) & (euv[efu][..., 1].mean(1) < .14))
    ef, efu = ef[ball], efu[ball]
    s = who['tall'] / (B.raw[np.unique(body), 1].max() - B.low) / .1
    ev = end.follow(ev * s, ref)
    parts.append(dict(v=ev, t=T.tris(ef), uv=np.concatenate([euv[efu][:, [0, 1, 2]], euv[efu][:, [0, 2, 3]]]), img=np.asarray(face_image('eyes_darkbrown.png').convert('RGB')).astype(float), name='eyes', kind=1.))
    return (E, k), parts


def shape(profile, n, tilt=0, at=(0, 0, 0), col=(176, 118, 78), wave=None, band=None):
    """A pot or basket: turned, tilted forward and put in place."""
    v, f = T.shell(profile, n, wave)
    rgb = np.full((len(v), 3), col, float) * (1 + .06 * T.smooth_noise(v, 6, 4) + .03 * T.smooth_noise(v, 40, 7))[:, None]
    if band:
        for a, b, c in band:
            m = (v[:, 2] > a) & (v[:, 2] < b)
            rgb[m] = c
    c, s = np.cos(tilt), np.sin(tilt)
    v = np.stack([v[:, 0] * c + v[:, 2] * s, v[:, 1], v[:, 2] * c - v[:, 0] * s], 1)
    return dict(v=v + np.array(at), t=T.tris(f), rgb=rgb)


JAR = [(.012, 0), (.045, .03), (.10, .14), (.155, .30), (.165, .38), (.12, .44), (.058, .465), (.046, .49), (.045, .53), (.058, .545), (.052, .55), (.038, .54), (.036, .47)]  # the pointed jar of the coast, a small one
JUG = [(.001, 0), (.045, .004), (.075, .05), (.085, .10), (.065, .15), (.030, .18), (.026, .22), (.038, .235), (.032, .236), (.020, .22), (.02, .16)]


def build(name, who):
    """All parts of one person in full detail, as people.py of Persepolis gives them."""
    B = make_body(who)
    K = B.at('neck01')[2]
    steps = [T.pose(B, who, i / 8) for i in range(9)]
    pts = [s.posed() for s in steps]
    end, P, body = steps[-1], pts[-1], B.faces
    zb, w, parts = K * .69, who['waist'], []
    img, trim = weave(*who['cloth'], who.get('weave', 'plain')), np.array(who['trim'], float)

    def cloth(key, *a, **kw):
        f = os.path.join(T.WORK, f'{name}-{key}.npy')
        if os.path.exists(f) and not os.environ.get('PEOPLE_FRESH'):
            return np.load(f)
        r = T.fall(*a, log=f'{name} {key}', **kw)
        np.save(f, r)
        return r
    long = who['dress'] == 'long'
    wide = .60 if long else .46
    if 'tunic' in who:  # one cloth from the shoulder to the hem
        near = P[np.unique(body)]
        near = near[(np.abs(near[:, 2] - zb) < .02) & (np.abs(near[:, 1]) < who.get('girth', .19))]  # the body's own waist, whatever its build
        mid_, w = (near[:, 0].max() + near[:, 0].min()) / 2, (np.ptp(near[:, 0]) / 2 + .006, near[:, 1].max() + .006)
        z0 = .085 if long else K * who.get('length', .36)
        v, f, sew, pin, flat, n = D.tunic(K + .055, zb, z0, w, **dict(dict(mid=mid_, hem=who['foot'] if long else (.185, .215), seed=who['seed']), **who['tunic']))
        out = cloth('tunic', pts, body, v, f, sew, pins=pin, frames=120, move=50, pull=8, bend=.03, mass=.45, stiff=11, friction=8, selfgap=.003)[:n]
        c = out[f].mean(1) - out.mean(0)
        turned = (np.cross(out[f[:, 1]] - out[f[:, 0]], out[f[:, 3]] - out[f[:, 0]])[:, :2] * c[:, :2]).sum() < 0
        f0 = f[:, ::-1] if turned else f  # its outer side outward: a cloak only slides off that side
        end_, bar = np.abs(flat[:, 1]).max(), who.get('stripes', 0)  # the two narrow stripes from the shoulders down
        hem = lambda q: np.maximum(step(end_ - who.get('band', .012), end_ - who.get('band', .012) + .004, np.abs(q[..., 1])), step(bar / 2, bar / 2 - .003, np.abs(np.abs(q[..., 0]) - .098)) if bar else 0)
        parts.append(dict(kind='cloth', surf=T.thick(out, f, flat, .0025), sheet=T.thick(out, f, flat, 0), img=img, name='tunic', hem=hem, trim=trim, cut=lambda q: 3. * (q[..., 1].mean(1) < 0)))
        bv, bt, bs = D.girdle(out, zb)
        parts.append(dict(v=bv, t=bt, rgb=np.array(who.get('belt', trim), float) * bs[:, None], name='girdle'))
    else:
        v, f, sew, pin, flat, n = T.poncho(K + .06, wide, .20 if long else .165, .31, .60, .57, zb + .005, w, neck=(.074, .082, .018))
        out = cloth('top', pts, body, v, f, sew, pins=pin, frames=130, move=60, pull=8, bend=.05, mass=.5, stiff=10, friction=8)[:n]
        seam = who.get('seam', 0)  # coloured seams wound across a robe
        wound = (lambda q, up: np.exp(-(((q[..., 1] + .55 * q[..., 0] + up) % .17 - .085) / .008) ** 4)) if seam else (lambda q, up: 0 * q[..., 0])
        parts.append(dict(kind='cloth', surf=T.thick(out, f, flat), sheet=T.thick(out, f, flat, 0), img=img, name='top', hem=lambda q: np.maximum(step(wide - .035, wide - .03, np.abs(q[..., 0])), wound(q, 0)), trim=trim))
        z0 = .075 if long else K * who.get('length', .36)
        v, f, pin, flat = T.skirt(zb + .015, z0, (w[0] + .004, w[1] + .004), who['foot'] if long else (.185, .215), 11 if long else 9, .024, None, seed=who['seed'])
        out = cloth('skirt', [P, P], body, v, f, pins=pin, frames=60, move=2, bend=.06, mass=.5, stiff=12, friction=4)
        top = zb + .015 - z0
        parts.append(dict(kind='cloth', surf=T.thick(out, f, flat), sheet=T.thick(out, f, flat, 0), img=img, name='skirt', hem=lambda q: np.maximum(step(top - .045, top - .04, q[..., 1]), wound(q, .05)), trim=trim))
        bv, bt = T.belt(zb + .002, (w[0] + (.028 if long else .020), w[1] + (.028 if long else .020)), .062)
        parts.append(dict(v=bv, t=bt, rgb=np.full((len(bv), 3), who.get('belt', trim), float)))
    skin = np.clip(np.asarray(face_image(who['skin']).convert('RGB')).astype(float) * np.array(who.get('tan', (.86, .78, .70))), 0, 255)
    # legs and feet, bare, on leather soles
    z = B.v[:, 2]
    m = (z[body].max(1) < (.30 if long else K * .44)) & (body < 13380).all(1)
    fine = 3 if 'tunic' in who else 1
    lv, lt, luv = T.refine(P, body[m], B.uv[B.fuv[m]], fine)
    strap = D.sandals(T.refine(B.v, body[m], B.uv[B.fuv[m]], fine)[0]) if 'tunic' in who else np.zeros(len(lv))
    leather = np.array(who.get('shoe', (120, 78, 46)), float)
    parts.append(dict(v=lv + [0, 0, .008] + T.normals(lv, lt) * (.0030 * strap)[:, None], t=lt, uv=luv, img=skin, over=(strap, np.tile(leather, (len(lv), 1))), name='legs', kind=.5))
    for s in (1, -1):
        h = lv[(np.sign(lv[:, 1]) == s) & (lv[:, 2] < .05)]
        q = np.concatenate([np.c_[h[:, :2], np.full(len(h), a)] for a in (0, .011)])
        c = q.mean(0) * [1, 1, 0]
        hv, hf = T.hull(c + (q - c) * [1.03, 1.06, 1])
        parts.append(dict(v=hv, t=hf, rgb=np.full((len(hv), 3), (120, 78, 46), float)))
    m = (np.abs(B.v[body, 1]).min(1) > who.get('bare', .27)) & (body < 13380).all(1)
    hv, ht, huv = T.refine(P, body[m], B.uv[B.fuv[m]], 1)
    parts.append(dict(v=hv, t=ht, uv=huv, img=skin, name='arms', kind=.5))
    (E, k), heads = head_of(end, B, P, who, skin)
    parts += heads
    if who.get('mantle'):  # a cloth laid over the head, held at the brow, falling on the shoulders
        mid = T.follow_head(end, B, np.array([[E[0] - .078 * k, 0, E[2] + .018 * k]]))[0]
        who = dict({'mantle_long': 0}, **who)
        tall = who['mantle_long'] or .43
        N, M = 57, int(tall * 93)
        u, h = np.linspace(-1, 1, N), np.linspace(0, tall, M)  # round the head from the back, and from the crown down
        U, H = np.meshgrid(u, h, indexing='xy')
        el = np.clip(H / .17, .02, 1.) * np.pi / 2  # over the crown, then straight down
        fall = np.maximum(0, H - .17)
        go = np.interp(H, [0, .07, .17, .30, .62], [np.pi, np.pi * .97, np.pi * .64, np.pi * .60, np.pi * .62]) * U  # open in front, below the brow
        flare = 1 + np.interp(fall, [0, .06, .16, .45], [0, .15, 1.1, 1.5] if 'tunic' in who else [0, .02, .9, 1.35])  # out over the shoulders
        v = np.stack([mid[0] - np.cos(go) * np.sin(el) * .116 * (1 + (flare - 1) * .55), np.sin(go) * np.sin(el) * .098 * flare, mid[2] + .004 + np.cos(el) * .142 - fall * .92], 2).reshape(-1, 3)
        if who['mantle_long']:  # a Roman palla: it sits on the crown, leaves the hair over the brow free, and hangs down the back to the hips
            turn = np.radians(np.interp(H, [0, .17, .34], [30, 24, 0]))
            q = v.reshape(M, N, 3) - mid
            v = np.stack([q[..., 0] * np.cos(turn) - q[..., 2] * np.sin(turn) - .012, q[..., 1], q[..., 0] * np.sin(turn) + q[..., 2] * np.cos(turn)], 2).reshape(-1, 3) + mid
        f = np.array([(j * N + i, j * N + i + 1, (j + 1) * N + i + 1, (j + 1) * N + i) for j in range(M - 1) for i in range(N - 1)])
        flat = np.stack([U * .45, H], 2).reshape(-1, 2)
        pin = [j * N + i for j in range(0, 15 if who['mantle_long'] else 18) for i in range(N)]
        under = np.concatenate([P, out + [0, 0, 0]])
        worn = np.concatenate([body, f0 + len(P)]) if 'tunic' in who else body
        v = D.around(v, (M, N), 15, np.concatenate([P[np.unique(body)], out]), mid) if 'tunic' in who else v
        out2 = cloth('mantle', [under, under], worn, v, f, pins=pin, frames=60 if 'tunic' in who else 45, move=2, bend=.05, mass=.35, stiff=10, friction=8)
        parts.append(dict(kind='cloth', surf=T.thick(out2, f, flat), sheet=T.thick(out2, f, flat, 0), img=weave(who['mantle'], who['trim'], who['trim'], 'plain'), name='mantle', hem=lambda q: np.maximum(step(.425, .43, np.abs(q[..., 0])), step(tall - .025, tall - .02, q[..., 1])), trim=np.array(who.get('edge', trim), float)))
    elif not who.get('crop') or 'fillet' in who:
        cv, ct, _ = T.cap('fillet', E, k)
        parts.append(dict(v=T.follow_head(end, B, cv), t=ct, rgb=np.full((len(cv), 3), who.get('fillet', (226, 214, 188)), float), name='cap'))
    if who.get('bun'):  # the hair wound into a knot at the back of the head
        a, z = np.meshgrid(np.linspace(0, 2 * np.pi, 61)[:-1], np.linspace(-1, 1, 25))
        wind = .0022 * np.sin(a * 2 + z * 26) + .0009 * np.sin(a * 5 + z * 90)
        rr = np.sqrt(np.maximum(1 - z ** 2, .0004)) * (.034 + wind)
        kv = np.stack([-z * .024 - .002, np.cos(a) * rr * 1.05, np.sin(a) * rr], 2).reshape(-1, 3)
        kt = np.array([q for r in range(24) for i in range(60) for q in ((r * 60 + i, (r + 1) * 60 + i, r * 60 + (i + 1) % 60), (r * 60 + (i + 1) % 60, (r + 1) * 60 + i, (r + 1) * 60 + (i + 1) % 60))])
        kv = T.follow_head(end, B, kv @ np.array([[.94, 0, -.34], [0, 1, 0], [.34, 0, .94]]) + [E[0] - .176 * k, 0, E[2] + .012 * k])
        parts.append(dict(v=kv, t=kt, rgb=np.array(who['hair'], float) * (.75 + 190 * (wind + .0015).reshape(-1, 1)), name='cap'))
    mid = lambda j: (end.at(j + '.L') + end.at(j + '.R')) / 2
    c = who.get('carry')
    if c == 'jar':  # on the right shoulder, the right hand on its neck
        s = end.at('upperarm01.R')
        parts.append(dict(shape(JAR, 90, .9, (s[0] - .17, s[1] - .075, s[2] + .12)), name='jar'))
    elif c == 'jug':
        g = mid('finger3-2')
        parts.append(dict(shape(JUG, 80, 0, g + [.01, 0, -.06], (196, 142, 100), band=((.07, .078, (120, 52, 40)), (.10, .106, (120, 52, 40)))), name='jar'))
    elif c == 'bowl':
        v, t = T.bowl(mid('finger3-2') + [.015, 0, .012])
        parts.append(dict(v=v, t=t, rgb=np.full((len(v), 3), (196, 142, 82), float)))
    elif c == 'basket':  # grapes: this is the season of the new wine
        g = mid('finger3-2') + [.03, 0, -.045]
        parts.append(dict(shape([(.001, 0), (.11, .003), (.145, .06), (.165, .13), (.172, .135), (.158, .135), (.14, .07)], 160, 0, g, (188, 150, 92), lambda a: .012 * np.sin(a * 40)), name='basket'))
        rng = np.random.default_rng(5)
        q, qt = [], []
        for i in range(90):
            r, a = np.sqrt(rng.random()) * .125, rng.random() * 6.28
            sv, sf = T.shell([(.0005, -.014), (.010, -.010), (.014, 0), (.010, .010), (.0005, .014)], 7)
            qt.append(T.tris(sf) + sum(len(x) for x in q))
            q.append(sv + g + [r * np.cos(a), r * np.sin(a), .118 + .035 * (1 - (r / .13) ** 2) + .008 * rng.random()])
        q = np.concatenate(q)
        parts.append(dict(v=q, t=np.concatenate(qt), rgb=np.tile((74, 36, 66), (len(q), 1)).astype(float) * (1 + .35 * T.smooth_noise(q, 30, 2))[:, None], name='jar'))
    elif c == 'tablet':
        g = end.at('finger3-2.L') * .6 + end.at('finger2-2.L') * .4 + [.0, -.01, .035]
        h, t = T.hull(np.array([[x * a, y * b, z * .011] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1) for a, b in ((.050, .030), (.044, .036))]))
        parts.append(dict(v=h + g, t=t, rgb=np.full((len(h), 3), (176, 132, 96), float)))
        g = (end.at('finger2-3.R') + end.at('finger1-3.R')) / 2
        v, t = T.rod(g + [-.05, -.02, .07], g + [.05, .02, -.05], .0035, .003)
        parts.append(dict(v=v, t=t, rgb=np.full((len(v), 3), (206, 180, 128), float)))
    elif c == 'staff':
        g = (end.at('finger3-2.R') + end.at('finger3-3.R') + end.at('wrist.R') * .6 + end.at('finger2-2.R') * .8 + end.at('finger1-3.R') * .6) / 4
        v, t = T.rod((g[0], g[1], .01), (g[0], g[1], 1.42), .012, .014)
        parts.append(dict(v=v, t=t, rgb=np.full((len(v), 3), (120, 80, 48), float)))
    return parts


MAN = dict(T.BASE, foot=(.19, .21))
WOMAN = dict(T.BASE, woman=True, skin='skin_young_caucasian_female.jpg', waist=(.112, .142), foot=(.20, .22), tall=1.58)
STAFF = {'L': T.DOWN['L'], 'R': ((.03, -.13, -.24), (.31, -.15, 1.14))}
T.PEOPLE = PEOPLE = {
    'priest': dict(MAN, age=.55, dress='long', cloth=((236, 230, 214), (236, 230, 214), (236, 230, 214)), trim=(150, 48, 44), belt=(150, 48, 44), arms=T.HOLD, grip={'L': .35, 'R': .35}, palm=T.UPTURNED, carry='bowl', curls=False, beard=.055, tall=1.69, seed=4, fillet=(150, 48, 44), face={'nose/nose-hump-incr': .4, 'head/head-oval': .4}),
    'official': dict(MAN, age=.35, dress='long', seam=1, cloth=((232, 224, 204), (160, 52, 44), (52, 74, 118)), trim=(166, 50, 42), belt=(48, 70, 112), arms=T.FOLDED, grip={'L': .25, 'R': .45}, palm={'L': (0, .3, 1), 'R': (0, -.3, 1)}, curls=False, beard=.06, tall=1.71, seed=5, face={'nose/nose-hump-incr': .5, 'head/head-rectangular': .3}),
    'scribe': dict(MAN, age=.1, dress='long', weave='stripe', cloth=((214, 200, 168), (70, 88, 122), (150, 60, 46)), trim=(70, 88, 122), arms={'L': ((.03, .11, -.26), (.30, .055, 1.10)), 'R': ((.03, -.12, -.25), (.27, -.075, 1.16))}, grip={'L': .35, 'R': .6}, palm={'L': (0, 1, .35), 'R': (.2, 0, 1)}, carry='tablet', curls=False, beard=.02, nod=.22, tall=1.68, seed=7, face={'head/head-oval': .6}),
    'townsman': dict(MAN, age=.4, dress='short', length=.33, weave='stripe', cloth=((150, 72, 54), (222, 196, 140), (60, 72, 92)), trim=(222, 196, 140), belt=(92, 60, 40), arms=T.DOWN, grip={'L': .3, 'R': .3}, palm={'L': (1, 0, .1), 'R': (1, 0, .1)}, step=.05, curls=False, beard=.045, tall=1.69, seed=2, face={'nose/nose-scale-vert-incr': .3, 'head/head-square': .3}),
    'porter': dict(MAN, age=.2, dress='short', length=.38, cloth=((188, 166, 126), (120, 80, 50), (120, 80, 50)), trim=(136, 100, 66), belt=(110, 74, 46), arms={'L': T.DOWN['L'], 'R': ((.08, -.25, -.06), (.17, -.25, 1.52))}, grip={'L': .35, 'R': .35}, palm={'L': (1, 0, .1), 'R': (0, -1, .35)}, carry='jar', step=.07, curls=False, beard=.03, tall=1.67, seed=6, tan=(.76, .65, .56), face={'head/head-round': .4}),
    'drover': dict(MAN, age=.7, dress='short', length=.31, cloth=((112, 92, 70), (170, 140, 96), (170, 140, 96)), trim=(170, 140, 96), belt=(80, 54, 36), arms=STAFF, grip={'L': .3, 'R': .75}, carry='staff', palm={'L': (1, 0, .1), 'R': (0, 0, 1)}, step=.04, curls=False, beard=.07, hair=(84, 74, 66), skin='skin_old_caucasian_male.jpg', tall=1.65, seed=9, tan=(.76, .65, .56)),
    'woman': dict(WOMAN, age=.15, dress='long', cloth=((78, 96, 122), (222, 206, 170), (150, 58, 48)), trim=(214, 186, 128), belt=(150, 58, 48), mantle=(224, 212, 186), edge=(150, 58, 48), arms=T.HOLD, grip={'L': .3, 'R': .3}, palm=T.UPTURNED, carry='basket', seed=12),
    'woman2': dict(WOMAN, age=.35, dress='long', weave='dots', cloth=((160, 66, 52), (228, 206, 150), (228, 206, 150)), trim=(228, 206, 150), belt=(60, 76, 104), mantle=(196, 158, 104), edge=(96, 52, 60), arms=T.HOLD, grip={'L': .5, 'R': .5}, palm={'L': (0, 0, 1), 'R': (0, 0, 1)}, carry='jug', tall=1.60, seed=14, skin='skin_young_caucasian_female2.jpg'),
}
T.build = build

if __name__ == '__main__':
    os.makedirs(T.WORK, exist_ok=True)
    T.main(sys.argv[1:])
