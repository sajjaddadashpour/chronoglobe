"""The people of the camp at L'Anse aux Meadows, 1021: bodies from MakeHuman (CC0), dress cut and draped in Blender. Uses the processor only.

    python3.13 -m pip install bpy numpy pillow scipy
    python3.13 tools/places/lanse-aux-meadows/people.py [name ... | pack]      # writes people.glb, people-colour.webp, people-form.webp

No grave and no clothes were found in the camp. The dress follows what is known of the time from Greenland, Iceland and Norway: wool, a belted
shirt with long sleeves over trousers for men, a long gown for women, low leather shoes, a cloak pinned at the shoulder (Hayeur Smith 2014 on
the cloth; a ringed pin for a cloak was found in hall A). Every colour, face, build and pose is a guess, and nobody's portrait.
The hair is that of the Teotihuacan model, the beards Petra's.
PEOPLE_WORK: folder for unfinished work. HUMAN_PACK: a copy of the body data, if it is already on this computer.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('PEOPLE_WORK', os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-lanse'))
import numpy as np  # noqa: E402

_s = importlib.util.spec_from_file_location('draped', os.path.join(HERE, '..', 'teotihuacan', 'people.py'))
A = importlib.util.module_from_spec(_s)
sys.modules['draped'] = A
_s.loader.exec_module(A)
P0 = T = A.P0  # T: the name look.py asks for
P0.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'lanse-aux-meadows')
P0.WORK = A.WORK = os.environ['PEOPLE_WORK']
P0.LOW.update(tool=260)
plain_head = A.head


def make_body(who):
    b = A.Body({**A.frame(who['sex'], who['age'], {'caucasian': 1.}, *who.get('build', (0, 0)), proportions=.35), **who.get('face', {})})
    b.v *= who['tall'] / b.v[np.unique(b.faces), 2].max()
    b.head = np.array([b.v[b.meta['joints'][k['head']]].mean(0) for k in b.meta['bones']])
    return b


def head(b, B, P, who):
    """The head of the other model, with a short full beard grown out of the skin."""
    parts, E, k = plain_head(b, B, P, who)
    if not who.get('beard'):
        return parts, E, k
    f, fuv, keep = B.faces, B.fuv, A.head_skin(B, who)
    rest, t, _ = A.refine(B.v, f[keep], B.uv[fuv[keep]], 3)
    q = (rest - E) / k
    x, y, z = q[:, 0], np.abs(q[:, 1]), q[:, 2]
    step, fine, soft = A.step, A.smooth_noise(q * [1, 1, .35], 190, 5), A.smooth_noise(q, 28, who['seed'])
    ear = np.exp(-(((x + .073) / .026) ** 2 + ((z + .016) / .035) ** 2) ** 3) * step(.058, .066, y)
    cheek = -.036 - .030 * step(-.058, .010, x) + .0016 * soft
    lips = np.exp(-(((z + .0635) / .0100) ** 4 + (y / .0250) ** 4)) * step(-.005, .005, x)
    grown = step(.006, -.008, z - cheek) * step(-.150, -.122, z + .10 * np.maximum(0, -x)) * step(-.084, -.066, x) * (1 - lips) * (1 - ear)
    N = A.normals(rest, t)
    lip = np.exp(-(((z + .0515 + .12 * np.maximum(0, y - .012)) / .0050) ** 4 + (np.maximum(0, y - .020) / .010) ** 4)) * step(.004, .014, x) * (1 - .8 * lips) * step(-.80, -.50, N[:, 2])
    low = grown * step(-.074, -.112, z) * step(-.050, .004, x)
    p, L = parts[0], who['beard']
    n = A.normals(p['v'], p['t'])
    tuft = .5 + .5 * np.sin((y * 1.3 + x * .5) * 900 + 3 * fine)
    p['v'] = p['v'] + n * ((grown * (.0035 + .006 * L) + lip * .0038) * k * (.80 + .30 * tuft))[:, None] + (low * L * .022 * k)[:, None] * np.array([.25, 0, -1.])
    have, col = p['over']
    mine = np.clip(np.maximum(grown, lip * .9) * (.86 + .14 * np.clip(fine, -1, 1)), 0, 1)
    shade = np.array(who['hair'], float) * (.44 + .55 * tuft)[:, None]
    p['over'] = (np.maximum(have, mine), np.where((mine > have)[:, None], shade, col))
    return parts, E, k


A.make_body, A.head = make_body, head
WOOD, IRON, BONE = (146, 108, 70), (84, 84, 86), (206, 194, 166)


def tool(kind, end, zb):
    """What a hand holds: rods and blocks round the middle of the fist. Returns parts."""
    def grip(s):
        return (end.at('finger3-2.' + s) + end.at('finger3-3.' + s) + end.at('wrist.' + s) * .6 + end.at('finger2-2.' + s) * .8 + end.at('finger1-3.' + s) * .6) / 4.
    out = []

    def rod(a, b, ra, rb, col, flat=None):
        v, t = P0.rod(tuple(a), tuple(b), ra, rb)
        if flat is not None:  # pressed thin along one direction, for blades
            c, f = v.mean(0), np.array(flat, float) / np.linalg.norm(flat)
            v = v - ((v - c) @ f)[:, None] * f * .82
        out.append(dict(v=v, t=t, rgb=np.full((len(v), 3), col, float) * (.94 + .06 * np.sin(v[:, 2:3] * 260)), name='tool'))

    def shaft(s, back, ahead, r=.0135, up=.55):
        g, arm = grip(s), end.at('wrist.' + s) - end.at('lowerarm01.' + s)
        arm /= np.linalg.norm(arm)
        w = np.array([up, 0, 1.])
        w -= arm * (w @ arm)
        w /= np.linalg.norm(w)
        rod(g - w * back, g + w * ahead, r, r * .9, WOOD)
        return g + w * ahead, w, arm
    if kind in ('axe', 'mallet', 'hammer'):
        p, w, arm = shaft('R', .10, dict(axe=.42, mallet=.20, hammer=.24)[kind])
        side = np.cross(w, arm)
        if kind == 'axe':
            rod(p - w * .05 - arm * .03, p - w * .05 + arm * .045, .024, .026, IRON, side)
            rod(p - w * .05 + arm * .04, p - w * .065 + arm * .135, .026, .062, IRON, side)
        else:
            r, l, col = (.022, .055, IRON) if kind == 'hammer' else (.040, .085, WOOD)
            rod(p - arm * l, p + arm * l, r, r, col)
    elif kind == 'spear':
        g = grip('R')
        x, y = g[0], g[1]
        rod((x, y, .02), (x, y, 1.92), .0145, .0125, WOOD)
        rod((x, y, 1.90), (x, y, 2.0), .017, .012, IRON)
        rod((x, y, 2.0), (x, y, 2.07), .012, .027, IRON, (1, 0, 0))
        rod((x, y, 2.07), (x, y, 2.27), .027, .001, IRON, (1, 0, 0))
    elif kind == 'spindle':
        g, h = grip('L'), grip('R')
        rod(g - [0, 0, .22], g + [.05, 0, .30], .009, .008, WOOD)
        v, t = P0.shell([(.001, -.09), (.030, -.05), (.042, .0), (.034, .07), (.012, .11), (.001, .115)], 40, lambda a: .004 * np.sin(a * 5))
        out.append(dict(v=v + g + [.045, 0, .24], t=P0.tris(t), rgb=np.full((len(v), 3), (208, 198, 176), float), name='tool'))
        low = h + [.03, .02, -.42]
        rod(g + [.045, 0, .18], h, .0016, .0016, (208, 198, 176))
        rod(h, low, .0016, .0016, (208, 198, 176))
        rod(low, low - [0, 0, .20], .005, .003, WOOD)
        rod(low - [0, 0, .15], low - [0, 0, .163], .019, .021, (128, 130, 124))  # a whorl of soapstone
    elif kind == 'pail':
        g = grip('R')
        v, t = P0.shell([(.001, -.40), (.105, -.40), (.125, -.17), (.117, -.17), (.100, -.385), (.001, -.385)], 44)
        rgb = np.array(WOOD, float) * (.90 + .10 * np.sign(np.sin(np.arctan2(v[:, 1], v[:, 0]) * 11)))[:, None]
        rgb[(np.abs(v[:, 2] + .22) < .012) | (np.abs(v[:, 2] + .36) < .012)] = (112, 84, 52)
        out.append(dict(v=v + g, t=P0.tris(t), rgb=rgb, name='carried'))
        a = np.linspace(0, np.pi, 9)
        q = np.stack([np.zeros(9), np.cos(a) * .118, np.sin(a) * .175 - .175], 1) + g
        for m, n in zip(q, q[1:]):
            rod(m, n, .005, .005, (120, 98, 66))
    elif kind == 'bowl':
        out.append(A.turned(A.BOWL, (end.at('finger3-2.L') + end.at('finger3-2.R')) / 2 + [.012, 0, .004], (128, 88, 54)))
    if kind == 'hammer':  # and tongs with a piece of hot iron in the other hand
        g = grip('L')
        for s in (-1, 1):
            rod(g + [-.14, s * .016, -.01], g + [.20, -s * .005, -.03], .006, .006, IRON)
            rod(g + [.20, -s * .005, -.03], g + [.31, s * .010, -.035], .007, .005, IRON)
        rod(g + [.29, 0, -.035], g + [.40, 0, -.04], .014, .012, (226, 110, 52))
    return out


def smoothed(v, t, times, weight):
    """Points drawn towards the middle of their neighbours: cloth spans the hollows that a body has."""
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    e = np.concatenate([e, e[:, ::-1]])
    n = np.maximum(np.bincount(e[:, 0], minlength=len(v)), 1)[:, None]
    for _ in range(times):
        m = np.stack([np.bincount(e[:, 0], v[e[:, 1], i], len(v)) for i in range(3)], 1) / n
        v = v + (m - v) * weight[:, None] * .7
    return v


def dressed(name, who, B, P, cloth, img, trim, K, zb):
    """A wool shirt of the time: body and long sleeves lie loosely on the body itself, spanning its hollows; below the belt the skirt of the
    shirt, or of the gown, falls as cloth. Under it trousers, and shoes laced round the ankle."""
    step, noise = A.step, A.smooth_noise
    body, v0, parts = B.faces, B.v, []
    core, z, y = (body < A.INNER).all(1), v0[:, 2], np.abs(v0[:, 1])
    wrist = np.abs(B.head[B.names.index('wrist.L'), 1])
    m = core & (z[body].min(1) > zb - .06) & (y[body].max(1) < wrist + .035) & (z[body].max(1) < K * 1.045)
    av, at, auv = P0.refine(P, body[m], B.uv[B.fuv[m]], 2)
    a0, _, _ = P0.refine(v0, body[m], B.uv[B.fuv[m]], 2)
    l, h = np.abs(a0[:, 1]), a0[:, 2]
    neck = np.hypot((a0[:, 0] + .015) / .088, a0[:, 1] / .084) + 9 * np.where(a0[:, 0] > 0, step(K * .90, K * .86, h), step(K * .965, K * .935, h))  # the opening for the head
    neck = np.where((h > K * .985) & (l < .080), 0, neck)  # and nothing under the chin
    trunk = step(.235, .13, l) * step(K * 1.01, K * .93, h)
    sv = smoothed(av, at, 160, .10 + .90 * trunk)
    N = P0.normals(sv, at)
    soft, fine = noise(a0, 7, who['seed']), noise(a0, 16, who['seed'] + 3)
    u, elbow = (l - .150) / (wrist - .150), np.abs(B.head[B.names.index('lowerarm01.L'), 1])
    low = np.exp(-((h - zb - .055) / .045) ** 2) * step(.24, .17, l)  # more cloth than body lies on the belt
    a = np.arctan2(a0[:, 1], a0[:, 0])
    up = np.sin(a * 15 + 2.6 * soft) * step(zb + .30, zb + .03, h) * step(.24, .17, l)
    across = np.sin(h * 46 + 2.8 * soft + 4 * np.abs(a0[:, 1])) * trunk
    fold = np.sin(l * 120 + 2.4 * soft + 26 * h) * (.30 + np.exp(-((l - elbow) / .05) ** 2) + .9 * step(.78, .95, u)) * step(.17, .24, l)
    sv = sv + N * (.0085 + .010 * trunk + .0065 * step(-.05, .10, u) * step(1., .72, u) + .021 * low + .0042 * up + .0022 * across + .0030 * fold + .0030 * soft + .0012 * fine)[:, None]
    on = (l[at].max(1) < wrist - .004) & (neck[at].min(1) > 1) & (h[at].min(1) > zb - .012)
    edge = np.maximum(step(.915, .925, u), step(1.30, 1.24, neck))
    sv = sv + N * (.0012 * edge)[:, None]
    parts.append(dict(v=sv, t=at[on], uv=auv[on] * 6, img=img, over=(edge, np.tile(trim, (len(sv), 1))), laid=auv[on], name='tunic'))
    used = sv[np.unique(at[on])]
    ring = used[(np.abs(used[:, 2] - zb) < .02) & (np.abs(used[:, 1]) < .24)]
    mid = (ring[:, 0].max() + ring[:, 0].min()) / 2
    w = (np.ptp(ring[:, 0]) / 2 - .004, ring[:, 1].max() - .004)
    long_ = zb + .012 - K * who['hem']
    v, f, pin, flat = P0.skirt(zb + .012, K * who['hem'], w, who['foot'], who['folds'], .018, seed=who['seed'])
    v[:, 0] += mid
    out = cloth('skirt', [P, P], body, v, f, pins=pin, frames=70, move=2, bend=.10, mass=.5, stiff=12, friction=5)
    parts.append(dict(kind='cloth', surf=P0.thick(out, f, flat), sheet=P0.thick(out, f, flat, 0), img=img, name='skirt', hem=lambda q: step(long_ - .030, long_ - .026, q[..., 1]), trim=trim))
    bv, bt, bs = A.D.girdle(np.concatenate([used, out]), zb, .030, proud=.006)
    parts.append(dict(v=bv, t=bt, rgb=np.array(who['belt'], float) * np.array(bs)[:, None], name='girdle'))
    m = (z[body].max(1) < K * .50) & (z[body].min(1) > .050) & core
    lv, lt, luv = P0.refine(P, body[m], B.uv[B.fuv[m]], 3)
    N, h = P0.normals(lv, lt), lv[:, 2]
    side = np.sign(lv[:, 1])
    turn_ = np.arctan2(lv[:, 1] - side * .095, lv[:, 0])
    soft = noise(lv, 6, 2)
    if who.get('wraps', True):  # bands of cloth wound round the leg from ankle to knee
        s = (h + .012 * np.sin(turn_ + side) + .004 * soft) / .052
        lap = np.modf(s + 40)[0]
        wound = step(.46, .44, h)
        lv = lv + N * (wound * (.0065 + .0042 * lap) + (1 - wound) * .010 * step(K * who['hem'] + .06, K * who['hem'], h))[:, None]
        q = np.array(who['legs'], float) * (1 - .30 * wound * (lap < .10) + .04 * noise(lv, 22, 3) - .06 * wound)[:, None]
    else:
        lv = lv + N * (.004 + .002 * soft)[:, None]
        q = np.array(who['legs'], float) * (1 + .03 * noise(lv, 22, 3))[:, None]
    parts.append(dict(v=lv, t=lt, rgb=q, laid=luv, name='legs'))
    m = (z[body].max(1) < .125) & core
    feet, _, _ = P0.refine(P, body[m], B.uv[B.fuv[m]], 1)
    for s in (1, -1):
        hv, hf = P0.hull(feet[np.sign(feet[:, 1]) == s])
        P0.wipe()
        o = P0.thing('shoe', hv.mean(0) + (hv - hv.mean(0)) * [1.05, 1.10, 1.05], hf)
        g = o.modifiers.new('g', 'REMESH')
        g.mode, g.voxel_size = 'VOXEL', .0016
        g = o.modifiers.new('y', 'SMOOTH')
        g.factor, g.iterations = .5, 14
        dv, dt, _ = P0.grab(o)
        dv, col = A.D.shoe(dv, 0, who['shoe'], who['strap'], s)
        parts.append(dict(v=dv, t=dt, rgb=col, name='shoe'))
    if who.get('cloak'):  # a half circle of thick wool laid over both shoulders and pinned on the right
        worn = np.concatenate([P[np.unique(body[core])], used])
        c = np.array([mid - .012, 0.])
        v, f2, flat2, grid, free = A.D.cape(c, K + .062, 1.10 * K / 1.46)
        for i in range(free * grid[1]):
            near = worn[np.hypot(worn[:, 0] - v[i, 0], worn[:, 1] - v[i, 1]) < .022]
            if len(near):
                v[i, 2] = min(v[i, 2] + .03, near[:, 2].max() + .012)
        v = A.D.around(v, grid, 14, worn, c, .012)
        hit = np.concatenate([P, sv])
        out2 = cloth('cloak', [hit] * 2, np.concatenate([P0.tris(body), at + len(P)]), v, f2, pins=np.arange(free * grid[1]), frames=60, move=2, bend=.09, mass=.45, stiff=11, friction=9)
        far, wide = flat2[:, 1].max(), np.abs(flat2[:, 0]).max()
        c1, c2 = who['cloak']
        parts.append(dict(kind='cloth', surf=P0.thick(out2, f2, flat2, .005), sheet=P0.thick(out2, f2, flat2, 0), img=P0.pattern('plain', c1, c1, c1), name='overcoat', hem=lambda q: np.maximum(step(far - .032, far - .028, q[..., 1]), step(wide - .032, wide - .028, np.abs(q[..., 0]))), trim=np.array(c2, float)))
    return parts


def build(name, who):
    """All parts of a person in full detail, as people.py of Persepolis gives them."""
    B = make_body(who)
    K = B.at('neck01')[2]
    end, body, zb = A.pose(B, who, 1.), B.faces, K * .69
    P = end.posed()

    def cloth(key, *a, **kw):
        path = os.path.join(A.WORK, f'{name}-{key}.npy')
        if os.path.exists(path) and not os.environ.get('PEOPLE_FRESH'):
            return np.load(path)
        os.makedirs(A.WORK, exist_ok=True)
        r = A.fall(*a, log=f'{name} {key}', **kw)
        np.save(path, r)
        return r

    parts = dressed(name, who, B, P, cloth, P0.pattern(who.get('weave', 'plain'), *who['cloth']), np.array(who['trim'], float), K, zb)
    core, z = (body < A.INNER).all(1), B.v[:, 2]
    wrist = np.minimum(*(np.linalg.norm(B.v - B.head[B.names.index('wrist.' + s)], axis=1) for s in 'LR'))
    palm = (np.abs(B.v[body, 1]).min(1) > .30) & (wrist[body].max(1) < .27) & core
    skin = A.skin_of(who)
    hv, ht, huv = P0.refine(P, body[palm], B.uv[B.fuv[palm]], 1)
    parts.append(dict(v=hv, t=ht, uv=huv, img=skin, name='hands', kind=.5))
    chest = core & (z[body].min(1) > K * .86) & (np.abs(B.v[body, 1]).max(1) < .13) & (z[body].max(1) < K * 1.06)  # skin at the neck of the shirt
    cv, ct, cuv = P0.refine(P, body[chest], B.uv[B.fuv[chest]], 1)
    parts.append(dict(v=cv - P0.normals(cv, ct) * .003, t=ct, uv=cuv, img=skin, name='body', kind=.5))
    _, top = A.head_of(end, B, P, who)
    parts += top
    if who.get('pins'):  # two oval brooches with beads between them
        coat = next(p for p in parts if p.get('name') == 'tunic')['v']
        spot = []
        for s in (1, -1):
            near = coat[(np.abs(coat[:, 1] - s * .082) < .018) & (np.abs(coat[:, 2] - K * .885) < .018)]
            c = near[np.argmax(near[:, 0])]
            v, t = P0.shell([(.001, .016), (.016, .014), (.026, .006), (.028, -.004), (.001, -.004)], 40)
            v = np.stack([v[:, 2], v[:, 0] * .78, v[:, 1] * 1.25], 1) + c
            parts.append(dict(v=v, t=P0.tris(t), rgb=np.full((len(v), 3), (178, 134, 66), float) * (.8 + .2 * np.sin(v[:, 1:2] * 900) * np.sin(v[:, 2:3] * 900)), name='tool'))
            spot.append(c)
        for i in range(1, 12):
            u = i / 12
            p = spot[0] * (1 - u) + spot[1] * u + [.006 + .010 * np.sin(u * np.pi), 0, -.030 * np.sin(u * np.pi)]
            v, t = P0.shell([(.001, -.006), (.006, -.003), (.006, .003), (.001, .006)], 12)
            parts.append(dict(v=v + p, t=P0.tris(t), rgb=np.full((len(v), 3), [(62, 92, 140), (196, 150, 60), (150, 48, 40)][i % 3], float), name='tool'))
    if who.get('carry'):
        parts += tool(who['carry'], end, zb)
    low = min((p['surf'][0] if 'surf' in p else p['v'])[:, 2].min() for p in parts if p.get('name') == 'shoe')
    for p in parts:  # stand on the ground
        for key in ('surf', 'sheet', 'under'):
            if key in p:
                p[key] = (p[key][0] - [0, 0, low], *p[key][1:])
        if 'v' in p:
            p['v'] = p['v'] - [0, 0, low]
    return parts


SKIN = 'skin_{}_caucasian_{}.jpg'
FAIR, RED, BROWN, DARK, GREY = (168, 128, 78), (138, 70, 36), (84, 58, 40), (36, 28, 24), (158, 152, 144)
FIST = {'L': (0, -1, .2), 'R': (0, 1, .2)}
BASE = dict(hair=BROWN, grip={'L': .3, 'R': .3}, palm=A.FLAT, seed=1, tan=(.97, .86, .80), age=.3, hem=.33, foot=(.205, .235), folds=9, shoe=(104, 72, 46), strap=(70, 46, 30), belt=(92, 62, 40), legs=(112, 100, 84))
WOMAN = dict(BASE, sex='female', hem=.045, foot=(.27, .29), folds=13, wraps=False, tan=(.99, .89, .84), comb=dict(wave=.05))
LOCKS = dict(long=.046, curl=.25, trim=.060, nape=-.105)
face = A.face
plain = lambda *c: (c, c, c)  # noqa: E731
PEOPLE = {
    # the man at the beam, with an axe
    'carpenter': dict(BASE, sex='male', age=.32, build=(.55, -.1), skin=SKIN.format('young', 'male'), tall=1.74, cloth=plain(128, 116, 96), trim=(98, 60, 44), carry='axe', arms={'L': ((.10, .07, -.25), (.33, .06, .98)), 'R': ((.02, -.10, -.27), (.30, -.17, 1.00))}, palm=FIST, grip={'L': .3, 'R': .92}, nod=.22, step=.06, seed=2, hair=FAIR, beard=.9, locks=LOCKS,
        face=face(nose__scale_vert_incr=.2, head__rectangular=.5, cheek__bones_incr=.4)),
    # the smith, hammer up, tongs in the left hand
    'smith': dict(BASE, sex='male', age=.55, build=(.8, .25), skin=SKIN.format('middleage', 'male'), tall=1.72, cloth=plain(92, 78, 66), trim=(70, 56, 46), belt=(60, 42, 30), carry='hammer', arms={'L': ((.05, .10, -.26), (.36, .08, .98)), 'R': ((.10, -.14, -.22), (.33, -.16, 1.24))}, palm=FIST, grip={'L': .9, 'R': .95}, nod=.25, step=.05, seed=4, hair=DARK, beard=.7, tan=(.86, .72, .64), locks=dict(LOCKS, long=.036, recede=.01),
        face=face(head__square=.6, nose__volume_incr=.4, chin__width_incr=.4)),
    # a woman spinning as she stands
    'spinner': dict(WOMAN, age=.30, build=(-.1, -.05), skin=SKIN.format('young', 'female'), tall=1.61, cloth=plain(76, 92, 112), trim=(176, 140, 84), pins=True, carry='spindle', arms={'L': ((.05, .16, -.23), (.22, .33, 1.20)), 'R': ((.05, -.09, -.26), (.30, -.05, 1.12))}, palm={'L': (0, -1, 0), 'R': (0, 1, -.3)}, grip={'L': .9, 'R': .45}, nod=.12, seed=5, hair=RED,
        face=face(head__oval=.4, nose__hump_incr=.1, eyes__scale_incr=.2)),
    # an older woman with a bowl
    'cook': dict(WOMAN, age=.70, build=(.1, .45), skin=SKIN.format('middleage', 'female'), tall=1.57, cloth=plain(138, 82, 58), trim=(198, 170, 112), carry='bowl', arms=A.HOLD, palm=A.CUP, seed=7, hair=(126, 108, 90), knot=1.1,
        face=face(head__round=.4, cheek__volume_incr=.3)),
    # an old hand at boats, with a mallet
    'mender': dict(BASE, sex='male', age=.93, build=(-.1, -.3), skin=SKIN.format('old', 'male'), tall=1.68, cloth=plain(150, 138, 112), trim=(86, 98, 84), carry='mallet', arms={'L': ((.09, .08, -.25), (.32, .12, 1.02)), 'R': ((-.02, -.10, -.27), (.22, -.24, .94))}, palm=FIST, grip={'L': .3, 'R': .92}, nod=.15, seed=8, hair=GREY, beard=1.4, locks=dict(LOCKS, long=.034, recede=.016),
        face=face(head__age_incr=.6, nose__hump_incr=.5, cheek__volume_decr=.5, ears__scale_incr=.3)),
    # one who leads: finer cloth, and a cloak
    'leader': dict(BASE, sex='male', age=.50, build=(.3, .15), skin=SKIN.format('middleage', 'male'), tall=1.78, cloth=plain(146, 48, 42), trim=(212, 176, 98), legs=(66, 66, 78), hem=.29, arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, turn=.12, seed=9, hair=BROWN, beard=1.1, locks=LOCKS, cloak=((74, 84, 78), (168, 140, 88)),
        face=face(head__rectangular=.4, nose__hump_incr=.4, cheek__bones_incr=.3)),
    # a boy fetching water
    'youth': dict(BASE, sex='male', age=.0, build=(-.1, -.45), skin=SKIN.format('young', 'male'), tall=1.66, cloth=plain(110, 124, 92), trim=(150, 134, 100), carry='pail', arms={'L': A.DOWN['L'], 'R': ((-.02, -.09, -.28), (.06, -.27, .87))}, palm={'L': (1, 0, .1), 'R': (0, 1, 0)}, grip={'L': .3, 'R': .92}, step=.05, seed=11, hair=(190, 152, 96), locks=dict(LOCKS, long=.052),
        face=face(head__oval=.5, nose__scale_vert_decr=.2)),
    # a hunter with a spear
    'hunter': dict(BASE, sex='male', age=.45, build=(.65, .1), skin=SKIN.format('middleage', 'male'), tall=1.80, cloth=plain(84, 86, 88), trim=(120, 104, 78), carry='spear', arms={'L': A.DOWN['L'], 'R': ((.04, -.12, -.26), (.27, -.22, 1.18))}, palm={'L': (1, 0, .1), 'R': (0, 1, 0)}, grip={'L': .35, 'R': .92}, turn=-.1, seed=13, hair=DARK, beard=1.3, tan=(.90, .76, .68), locks=dict(LOCKS, long=.056),
        face=face(head__square=.4, nose__hump_incr=.6, chin__prominent_incr=.4)),
}
A.PEOPLE = P0.PEOPLE = PEOPLE
pose, head_of = A.pose, A.head_of
P0.build, P0.pose = build, pose

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
