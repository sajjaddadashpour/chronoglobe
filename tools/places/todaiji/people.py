"""The people of Nara in 748 and 752: bodies from MakeHuman (CC0), dress cut and draped in Blender. Uses the processor only.

    python3.13 -m pip install bpy numpy pillow scipy
    python3.13 tools/places/todaiji/people.py [name ... | pack]      # writes people.glb, people-colour.webp, people-form.webp
    python3.13 tools/places/look.py todaiji out/ monk gigaku-red     # a quick look

The court of Nara dressed after the fashion of Tang China: men in a robe with a round collar and a black kerchief over the topknot, women in a skirt tied
high, a short jacket and a long shawl. So the cut comes from Chang'an's people.py. Since 719 robes in Japan had to close on the wearer's right, as here.
Monks wear a robe with a kesa over it, a mantle sewn from strips of cloth, that leaves the right shoulder free. The masks of the dancers are simple shapes
of ours, not copies of any mask. Every colour, face, build and pose is a guess, and nobody's portrait.
PEOPLE_WORK: folder for unfinished work. HUMAN_PACK: a copy of the body data, if it is already on this computer.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('PEOPLE_WORK', os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-todaiji'))
import numpy as np  # noqa: E402

_s = importlib.util.spec_from_file_location('changan_people', os.path.join(HERE, '..', 'changan', 'people.py'))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)
A = C.A
P0 = T = C.P0  # T: the name look.py asks for
P0.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'todaiji')
P0.WORK = A.WORK = os.environ['PEOPLE_WORK']
step, noise, tris, normals = P0.step, P0.smooth_noise, P0.tris, P0.normals
from skimage.measure import marching_cubes  # noqa: E402
from sculpt import Grid, chain, egg, join, mirror, moved  # noqa: E402
import fast_simplification  # noqa: E402
import scipy.ndimage as ndi  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402


def kesa(parts, who):
    """The mantle: one wide cloth sewn from strips, laid over the left shoulder. It bridges body and arm, falls straight from the forearm to the
    shin, and passes under the right armpit. Shaped as a solid of small cubes: what lies under the cloth is filled in, then its skin is the cloth."""
    step_ = .0085
    src = []
    for p in parts:
        if p.get('name') in ('skirt', 'sleeves'):
            v, t = (p['surf'][0], p['surf'][1]) if 'surf' in p else (p['v'], p['t'])
            v, t = np.asarray(v, float), np.asarray(t)
            t = tris(t) if t.shape[1] == 4 else t
            u = np.random.default_rng(3).random((2, len(t), 2))
            src += [v] + [v[t[:, 0]] + (v[t[:, 1]] - v[t[:, 0]]) * np.minimum(w, 1 - w).min(1)[:, None] + (v[t[:, 2]] - v[t[:, 0]]) * np.abs(w).min(1)[:, None] * .5 for w in u]
    src = np.concatenate(src)
    top = src[:, 2].max()
    low = who.get('low', .20) * top
    lo = np.array([src[:, 0].min() - .08, src[:, 1].min() - .08, low - .06])
    dim = np.ceil((np.array([src[:, 0].max() + .08, src[:, 1].max() + .08, top + .05]) - lo) / step_).astype(int)
    S = np.zeros(dim, bool)
    i = ((src - lo) / step_).astype(int)
    i = i[(i[:, 2] >= 0)]
    S[tuple(i.T)] = True
    S = ndi.binary_closing(S, iterations=2)
    X, Y, Z = (lo[k] + (np.arange(dim[k]) + .5) * step_ for k in range(3))
    S &= (Y > -.225)[None, :, None] | (Z < .60 * top)[None, None, :]  # the right arm stays free of it
    for k in range(dim[2]):  # filled, and in one piece with the arm: cloth is drawn tight round what it holds
        s = ndi.binary_fill_holes(S[:, :, k])
        S[:, :, k] = s
    wide = np.arange(-10, 11)
    disk = np.hypot(*np.meshgrid(wide, wide)) <= 10
    for k in range(dim[2]):
        if S[:, :, k].any():
            S[:, :, k] = ndi.binary_fill_holes(ndi.binary_closing(S[:, :, k], structure=disk))
    # the right arm comes out free, the body stays whole
    a_, b_, c_ = (END[-1].at(q) for q in ('upperarm01.R', 'lowerarm01.R', 'wrist.R'))
    x0 = a_[0]
    G = np.stack(np.meshgrid(X, Y, Z, indexing='ij'), -1).reshape(-1, 3).astype(np.float32)
    cut_ = np.zeros(len(G), bool)
    for m0, m1, r0, r1 in ((a_ * .55 + b_ * .45, b_, .085, .10), (b_, c_ + (c_ - b_) * .25, .10, .13)):
        u = np.clip(((G - m0) @ (m1 - m0)) / ((m1 - m0) ** 2).sum(), 0, 1)
        cut_ |= np.linalg.norm(G - m0 - u[:, None] * (m1 - m0), axis=1) < r0 + (r1 - r0) * u
    cut_ &= ((G[:, 0] - x0) / .165) ** 2 + (G[:, 1] / .185) ** 2 > 1
    S &= ~cut_.reshape(S.shape)
    del G
    # what hangs: every slice holds the one above it, a little drawn in
    y_ = np.broadcast_to(Y[None, :], S.shape[:2])
    left = y_ > -.02
    hang = np.zeros(S.shape[:2], bool)
    for k in range(dim[2] - 1, -1, -1):
        if Z[k] < .80 * top:
            if k % 7 == 0:
                hang = ndi.binary_erosion(hang, iterations=1)
            hang = hang | (S[:, :, k] & left)
            S[:, :, k] |= hang
            S[:, :, k] = ndi.binary_closing(S[:, :, k], structure=disk)
    d = ndi.gaussian_filter(np.where(S, 1., 0.), (3.0, 3.0, 4.2))
    v, f, _, _ = marching_cubes(d.astype(np.float32), .42, spacing=(step_,) * 3)
    v = v + lo + step_ / 2
    n = normals(v, f)
    if ((v - v.mean(0)) * n)[:, :2].sum() < 0:
        f, n = f[:, ::-1], -n
    line = top * .80 + (v[:, 1] + .165) * (.17 * top / .235)  # from the right armpit to the left side of the neck
    gap = line - v[:, 2]
    hem = v[:, 2] - low - .012 * np.sin(v[:, 1] * 9 + 1) - .02 * step(.0, .25, v[:, 1])
    right = v[:, 1] < -.205
    on = ((gap > 0) & (hem > 0) & ~(right & (v[:, 2] > .60 * top)) & (v[:, 2] < top - .012))[f].all(1)
    used, f = np.unique(f[on], return_inverse=True)
    f = f.reshape(-1, 3)
    v, n, gap, hem = v[used], n[used], gap[used], hem[used]
    # only the largest piece is the mantle
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]]])
    _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(v),) * 2), directed=False)
    keep = lab == np.bincount(lab).argmax()
    used, f = np.unique(f[keep[f[:, 0]]], return_inverse=True)
    f = f.reshape(-1, 3)
    v, n, gap, hem = v[used], n[used], gap[used], hem[used]
    k = len(v)
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    key = np.sort(e, 1)
    _, first, count = np.unique(key[:, 0].astype(np.int64) * k + key[:, 1], return_index=True, return_counts=True)
    b = e[first[count == 1]]
    out_ = np.unique(b)
    g0, h0 = gap[out_], hem[out_]
    v[out_[np.abs(g0) < .02], 2] += g0[np.abs(g0) < .02]  # a cut edge is a clean line
    v[out_[np.abs(h0) < .02], 2] -= h0[np.abs(h0) < .02]
    from scipy.sparse import diags
    W = coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(k, k)).tocsr()
    W = diags(1 / np.asarray(W.sum(1)).ravel()) @ W
    free = np.ones(k, bool)
    free[out_] = False
    for _ in range(10):
        v[free] += .6 * ((W @ v) - v)[free]
    # twice as fine, so that a seam is a line and not a row of teeth
    key = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1)
    pair, at_ = np.unique(key, axis=0, return_inverse=True)
    at_ = at_.reshape(3, -1) + k
    v, gap, hem = (np.concatenate([q, (q[pair[:, 0]] + q[pair[:, 1]]) / 2]) for q in (v, gap, hem))
    f = np.concatenate([np.stack(c, 1) for c in ((f[:, 0], at_[0], at_[2]), (at_[0], f[:, 1], at_[1]), (at_[2], at_[1], f[:, 2]), (at_[0], at_[1], at_[2]))])
    k = len(v)
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    key = np.sort(e, 1)
    _, first, count = np.unique(key[:, 0].astype(np.int64) * k + key[:, 1], return_index=True, return_counts=True)
    b = e[first[count == 1]]
    n = normals(v, f)
    # folds: straight ones that fall from the forearm, slanting ones across the chest towards the shoulder
    a = np.arctan2(v[:, 1], v[:, 0] - np.median(v[:, 0]))
    h = v[:, 2] / top
    fall_ = step(.72, .30, h)
    soft = noise(v, 4, who['seed'])
    down = np.sin(a * 11 + 1.6 * soft + 1.2 * np.sin(h * 5)) * (.35 + .65 * step(-.2, .5, v[:, 1] * 3)) + .45 * np.sin(a * 23 + 2 * soft)
    slant = np.sin((v[:, 2] - .62 * v[:, 1]) * 44 + 2.2 * soft) * step(.52, .66, h)
    edge = np.minimum(gap, hem)
    off = .021 * fall_ * down * step(0, .05, edge) + .0060 * slant * step(0, .05, edge) * step(.9, .3, np.abs(n[:, 2]))
    v = v + n * (off + .006)[:, None]
    n = normals(v, f)
    # the seams: strips of unequal cloths, sewn with a narrow band on every join and round the edge
    base, dark = np.array(who['kesa'], float), np.array(who.get('seam', np.array(who['kesa'], float) * .62), float)
    s = a * 12 / (2 * np.pi) + .5 + .02 * soft
    strip = np.floor(s)
    g = (h * 2.9 + (strip % 2) * .5)
    fs, fg = np.minimum(s % 1, 1 - s % 1), np.minimum(g % 1, 1 - g % 1)
    seam = np.maximum(np.maximum(step(.026, .018, fs) * .8, step(.016, .011, fg) * .8), step(.026, .022, edge))
    piece = np.sin(strip * 12.9 + np.floor(g) * 78.2) * 43758.5
    tone = 1 + .10 * ((piece % 1) - .5) + .05 * noise(v, 14, 6)
    grain = 1 + .035 * np.sin(v[:, 2] * 900) * np.sin(a * 420)
    rgb = base * (tone * grain * (1 + 5 * off * 1.))[:, None] * (1 - seam[:, None]) + dark * seam[:, None]
    g_ = v + n * (.0016 * seam)[:, None]
    rim = np.concatenate([np.stack([b[:, 0], b[:, 0] + k, b[:, 1] + k], 1), np.stack([b[:, 0], b[:, 1] + k, b[:, 1]], 1)])
    # what the cloth covers is taken away, so that nothing pokes through
    skin_ = cKDTree(g_)
    for p in parts:
        if p.get('name') in ('skirt', 'sleeves', 'girdle'):
            for key_ in ('surf', 'sheet') if 'surf' in p else ('v',):
                q, t = (p[key_][0], p[key_][1]) if key_ != 'v' else (p['v'], p['t'])
                dist, near = skin_.query(q, distance_upper_bound=.30)
                far = ~np.isfinite(dist)
                near = np.where(far, 0, near)
                under = ~far & (((q - g_[near]) * n[near]).sum(1) < .035) & ((edge[near] > .045) | ((edge[near] > .008) & (dist < .013)))
                on = ~under[np.asarray(t)].all(1)
                if key_ != 'v':
                    p[key_] = (q, t[on], np.asarray(p[key_][2])[on])
                else:
                    m = len(t)
                    for kk in [kk for kk in p if kk not in ('v', 't') and isinstance(p[kk], np.ndarray) and len(p[kk]) == m and m != len(q)]:
                        p[kk] = p[kk][on]
                    p['t'] = t[on]
    parts[:] = [p for p in parts if len(p['surf'][1] if 'surf' in p else p['t'])]
    return [dict(v=np.concatenate([g_, g_ - n * .006]), t=np.concatenate([f, f[:, ::-1] + k, rim]), rgb=np.clip(np.concatenate([rgb, rgb * .7]), 0, 255), name='girdle', cage=.034,
                 under=(g_, f, None))]  # the light shape is the outer face alone: all its triangles go into the folds


def mask(kind):
    """A mask that covers the whole head, worn in the masked play. Drawn for this walk: big plain features that read from far away."""
    G = Grid((-.20, -.17, -.22), (.30, .17, .24), .0042)
    M = mirror(G)
    head = egg(G, (-.01, 0, .02), (.135, .122, .178))
    jaw = egg(G, (.035, 0, -.085), (.088, .080, .082))
    d = join(head, jaw, .05)
    brow = chain(M, [(.112, .012, .066, .020), (.112, .052, .084, .021), (.070, .092, .062, .014)], k=.02)
    d = join(d, brow, .016)
    cheek = egg(M, (.092, .050, -.016), (.038, .034, .030))
    d = join(d, cheek, .02)
    nose = chain(G, [(.118, 0, .045, .016), (.150, 0, .010, .021), (.215, 0, -.010, .021), (.262, 0, .004, .015)], k=.02) if kind == 'red' else join(chain(G, [(.120, 0, .040, .016), (.152, 0, -.006, .026)], k=.02), egg(M, (.136, .024, -.012), (.022, .018, .015)), .012)
    d = join(d, nose, .012)
    d = np.maximum(d, -egg(M, (.128, .044, .038), (.030, .024, .0125)))  # the eyes are holes
    mouth = egg(G, (.122, 0, -.062), (.032, .042, .010 if kind == 'red' else .017))
    lips = np.abs(egg(G, (.118, 0, -.062), (.030, .050, .021 if kind == 'red' else .028))) - .006
    d = join(d, np.maximum(lips, .085 - G.x), .008)
    d = np.maximum(d, -mouth)
    ear = join(egg(M, (-.012, .120, .012), (.022, .012, .046)), egg(M, (-.006, .122, -.040), (.012, .009, .022)), .012)
    d = join(d, ear, .008)
    if kind == 'red':
        cap = np.maximum(np.abs(egg(G, (-.022, 0, .070), (.142, .129, .150))) - .006, .086 - G.z - .10 * G.x)
        crest = np.maximum(egg(G, (-.02, 0, .205), (.085, .012, .040)), -G.z)
        d = np.minimum(d, join(cap, crest, .01))
    else:
        knot = egg(G, (-.03, 0, .205), (.034, .034, .030))
        d = join(d, knot, .012)
    v, f, _, _ = marching_cubes(np.broadcast_to(d, G.shape).astype(np.float32), 0., spacing=(G.step,) * 3)
    v = v + np.array(G.lo)
    n = normals(v, f)
    if ((v - v.mean(0)) * n).sum() < 0:
        f = f[:, ::-1]
        n = -n
    v, f = fast_simplification.simplify(v.astype(np.float32), f.astype(np.int32), target_count=26000)
    x, y, z = v[:, 0], np.abs(v[:, 1]), v[:, 2]
    skin = np.array((176, 52, 34) if kind == 'red' else (206, 150, 104), float)
    rgb = np.tile(skin, (len(v), 1)) * (1 + .05 * noise(v, 40, 4) + .05 * noise(v, 9, 5))[:, None]

    def put(where, col):
        nonlocal rgb
        k = np.clip(where, 0, 1)[:, None]
        rgb = rgb * (1 - k) + np.array(col, float) * k
    front = step(.03, .06, x)
    put(step(.0145, .0105, np.abs(z - (.080 + .10 * (y - .03) * (y < .05) - .5 * np.maximum(0, y - .06)))) * step(.010, .016, y) * step(.105, .092, y) * front, (34, 28, 26))
    put(step(1.15, .95, np.hypot((y - .044) / .031, (z - .038) / .017)) * front, (240, 232, 214))
    put(step(.62, .45, np.hypot((y - .042) / .024, (z - .037) / .017)) * front, (30, 24, 22))
    put(step(1.05, .92, np.hypot(y / .052, (z + .062) / (.023 if kind == 'red' else .031))) * front, (196, 62, 48))
    put(step(.9, .75, np.hypot(y / .042, (z + .062) / (.012 if kind == 'red' else .018))) * front, (52, 24, 22))
    if kind == 'red':
        put(step(.082, .088, z + .10 * x), (52, 44, 70))
        put(step(.006, .003, np.abs(z + .10 * x - .094)), (214, 172, 82))
    else:
        line = .108 - .9 * np.maximum(0, .04 - x) * .6
        put(step(line, line + .008, z) * 1., (36, 30, 30))
        put(step(1.5, 1.1, np.hypot(y / .020, (z + .036) / .007)) * front * step(.004, .008, y), (40, 32, 30))
        streak = .5 + .5 * np.sin(v[:, 1] * 900 + 3 * noise(v, 50, 2))
        put(step(-.108, -.118, z) * step(.020, .05, x) * (.75 + .25 * streak), (44, 36, 34))
    return dict(v=v.astype(float), t=f, rgb=np.clip(rgb, 0, 255), name='cap')


def basket(at, heaped):
    """A round basket of split bamboo with earth in it, held before the chest."""
    a, h = np.meshgrid(np.linspace(-np.pi, np.pi, 72, endpoint=False), np.linspace(0, 1, 26))
    prof = np.interp(h, [0, .06, .55, .60, .66, .97, 1], [.02, .135, .185, .192, .178, .150, .02])
    z = np.interp(h, [0, .06, .55, .60, .66, .97, 1], [0, 0, .150, .156, .150, .125, .165 if heaped else .125])
    weave = .0022 * np.sin(a * 36) * np.where((h * 26).astype(int) % 2, 1, -1) * (h < .56)
    v = np.stack([np.cos(a) * (prof + weave), np.sin(a) * (prof + weave), z], 2).reshape(-1, 3)
    i = np.arange(72 * 25)
    e = i // 72 * 72 + (i + 1) % 72
    earth = (h > .62)[..., None]
    rgb = np.where(earth, np.array((134, 100, 70), float) * (1 + .12 * np.sin(a * 13 + h * 90))[..., None], np.array((186, 152, 96), float) * (1 + 110 * weave)[..., None]).reshape(-1, 3)
    return dict(v=v + at, t=tris(np.stack([i, e, e + 72, i + 72], 1)), rgb=rgb, name='carried')


def seated(parts, who):
    """Cut the figure at the hips, set it down, and lay the robe over crossed legs."""
    K = who['tall']
    cut, down, out = .47 * K, .47 * K - .13, []
    for p in parts:
        if p.get('name') == 'shoe':
            continue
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
    R = .27 + .13 * step(2.3, .9, np.abs(a)) + .15 * knee
    r = .10 + (R - .10) * t
    z = np.interp(t, [0, .30, .60, .88, .97, 1], [.36, .30, .205, .115, .045, .004]) * (1 - .12 * knee * (t > .5))
    q = np.stack([np.cos(a) * r - .015, np.sin(a) * r, z], 2).reshape(-1, 3)
    fold = np.sin(a * 13 + 2.5 * np.sin(a * 3) + t * 3) * step(.25, .8, t) + .6 * np.sin(a * 29 + t * 2) * step(.6, 1, t)
    q = q + np.stack([np.cos(a), np.sin(a), np.full_like(a, .6)], 2).reshape(-1, 3) * (.009 * fold).reshape(-1, 1)
    i = np.arange(180 * 59)
    e = i // 180 * 180 + (i + 1) % 180
    lap = who.get('kesa', who['cloth'])
    base, dark = np.array(lap, float), np.array(who.get('seam', np.array(lap, float) * .62), float)
    s, h = (a / .62) % 1, (t * 2.6 + np.floor(a / .62) * .37) % 1
    seam = np.maximum(np.maximum(step(.05, .03, np.minimum(s, 1 - s)), step(.04, .025, np.minimum(h, 1 - h))), step(.95, .97, t)).reshape(-1, 1) * (1 if who.get('kesa') else .10)
    out.append(dict(v=q, t=tris(np.stack([i, e, e + 180, i + 180], 1)), rgb=np.clip((base * (1 + .06 * noise(q, 12, 6))[:, None]) * (1 - seam) + dark * seam, 0, 255), name='girdle'))
    return out


def modern(parts, who):
    """A visitor of our time: a plain coat to the thigh without a belt, and straight trousers."""
    K, first, out = who['tall'], True, []
    for p in parts:
        if p.get('name') == 'girdle' and first:
            first = False
            continue
        p = dict(p)
        if p.get('name') == 'skirt':
            for key in ('surf', 'sheet'):
                v, t, uv = p[key]
                v = v.copy()
                c, r = np.array((.015, -.0)), np.hypot((v[:, 0] - .015) / (.150 * K / 1.72), v[:, 1] / (.192 * K / 1.72))
                k = np.minimum(1, (1 + .06 * np.tanh((r - 1) * 2)) / np.maximum(r, .01))
                v[:, :2] = c + (v[:, :2] - c) * k[:, None]
                p[key] = (v, t, uv)
        if p.get('name') == 'legs':
            v = p['v'] = p['v'].copy()
            for s in (-1, 1):
                on = v[:, 1] * s > 0
                z = np.linspace(0, .5 * K, 40)
                mid = np.array([v[on][np.abs(v[on][:, 2] - h) < .03][:, :2].mean(0) if (np.abs(v[on][:, 2] - h) < .03).any() else (np.nan, np.nan) for h in z])
                ok = ~np.isnan(mid[:, 0])
                c = np.stack([np.interp(v[on][:, 2], z[ok], mid[ok, k]) for k in (0, 1)], 1)
                d = v[on][:, :2] - c
                r = np.hypot(*d.T)
                lim = np.interp(v[on][:, 2], [.06, .30, .52, .69], [.066, .070, .082, .098])
                v[on, :2] = c + d * (np.minimum(r, lim + .12 * np.maximum(0, r - lim)) / np.maximum(r, 1e-4))[:, None]
        out.append(p)
    return out


def build(name, who):
    parts = C.build(name, who)
    if not who.get('boots', True):  # the trousers end at the mouth of the shoe
        for p in parts:
            if p.get('name') == 'legs':
                p['t'] = p['t'][(p['v'][p['t'], 2] > .092).any(1)]
    if who.get('modern'):
        parts = modern(parts, who)
    if who.get('kesa'):
        parts += kesa(parts, who)
    for p in parts:
        if who.get('short') and p.get('name') == 'tool':  # a walking stick, not a guard's staff
            p['v'][:, 2] = np.minimum(p['v'][:, 2], who['short'])
            p['rgb'] = p['rgb'] * 0 + (150, 122, 74)
    if who.get('sit'):
        parts = seated(parts, who)
    if who.get('mask'):
        heads = [p for p in parts if p.get('name') in ('hair', 'cap', 'head', 'eyes', 'brow') or (p.get('name') is None and 'v' in p and p['v'][:, 2].min() > who['tall'] * .84)]
        h = next(p for p in heads if p.get('name') == 'head')['v']
        c = np.array([h[h[:, 2] > h[:, 2].max() - .10][:, 0].mean(), 0, h[:, 2].max() - .135])
        m = mask(who['mask'])
        s = np.sin(who.get('nod', 0) * .5), np.cos(who.get('nod', 0) * .5)
        v = m['v'] * 1.06
        m['v'] = np.stack([v[:, 0] * s[1] + v[:, 2] * s[0], v[:, 1], v[:, 2] * s[1] - v[:, 0] * s[0]], 1) + c
        parts = [p for p in parts if not any(p is q for q in heads)] + [m]
    if who.get('basket'):
        hands = next(p for p in parts if p.get('name') == 'hands')['v']
        b, s = basket([0, 0, 0], True), who['basket']
        b['v'] = b['v'] * s + [hands[:, 0].max() - .055, 0, hands[:, 2].mean() - .055]
        parts.append(b)
    return parts


MAN, WOMAN, HOLDER, FOLDER, TALKER, CHOP, FIST, BEAT, STAFF, DANCE = C.MAN, C.WOMAN, C.HOLDER, C.FOLDER, C.TALKER, C.CHOP, C.FIST, C.BEAT, C.STAFF, C.DANCE
YM, MM, OM, YW, MW = C.YM, C.MM, C.OM, C.YW, C.MW
face, HEMP, CREAM = C.face, C.HEMP, C.CREAM
MONK = dict(MAN, crossed=1, slim=1, bald=1, hat=None, hair=(74, 66, 62), brow=(40, 34, 32), hem=.10, plates=False, boots=False, shoe=(96, 78, 58), locks=dict(long=.003, curl=0, trim=.045, nape=-.070), trim=(226, 216, 196))
WORK = dict(MAN, hat='jin', plates=False, boots=False, hem=.42, step=.05, shoe=(120, 98, 66), tan=(.70, .55, .44), belt=(150, 128, 92))
CORD = dict(arms={'L': ((.10, .12, -.22), (.35, .16, 1.04)), 'R': ((.10, -.12, -.22), (.33, -.12, 1.02))}, palm=A.CUP, grip={'L': .85, 'R': .85})
ROPE_ = dict(arms={'L': ((.16, .10, .06), (.30, .13, 1.62)), 'R': ((.16, -.10, .02), (.32, -.13, 1.50))}, palm=FIST, grip={'L': .92, 'R': .92})
DANCE2 = {'L': ((.10, .20, -.18), (.30, .34, 1.12)), 'R': ((.02, -.26, -.06), (.16, -.50, 1.50))}
STAFF_ = dict(carry='staff', arms=STAFF, palm={'L': (1, 0, .1), 'R': (0, 1, 0)}, grip={'L': .35, 'R': .92})
PEOPLE = {
    'monk': dict(MONK, **FOLDER, age=.55, build=(-.1, .2), skin=MM, tall=1.65, cloth=(206, 190, 158), kesa=(150, 92, 44), belt=(150, 92, 44), seed=31, face=face(head__round=.4)),
    'monk-young': dict(MONK, **CORD, age=.10, build=(-.2, -.2), skin=YM, tall=1.62, cloth=(212, 200, 172), kesa=(128, 96, 66), belt=(128, 96, 66), seed=32, nod=.10, turn=.10, face=face(head__oval=.4)),
    'monk-old': dict(MONK, **HOLDER, carry='scroll', age=.95, build=(-.3, -.2), skin=OM, tall=1.58, cloth=(196, 176, 150), kesa=(96, 52, 78), seam=(186, 152, 88), belt=(96, 52, 78), brow=(150, 146, 140), seed=36, nod=.16, face=face(cheek__volume_decr=.6, head__age_incr=.6)),
    'monk-cord': dict(MONK, **CORD, age=.42, build=(.1, .1), skin=MM, tall=1.68, cloth=(190, 176, 150), kesa=(172, 116, 52), belt=(172, 116, 52), seed=38, nod=.06, face=face(head__square=.3)),
    'monk-seat': dict(MONK, **FOLDER, sit=1, age=.38, build=(.0, .1), skin=MM, tall=1.66, cloth=(200, 186, 156), kesa=(142, 84, 40), seed=52, nod=.10, face=face(head__oval=.3)),
    'monk-seat-young': dict(MONK, **FOLDER, sit=1, age=.12, build=(-.2, -.1), skin=YM, tall=1.62, cloth=(212, 200, 172), kesa=(124, 94, 66), seed=53, nod=.04, face=face(head__round=.5)),
    'monk-seat-old': dict(MONK, **HOLDER, carry='scroll', sit=1, age=.90, build=(-.2, .1), skin=OM, tall=1.60, cloth=(196, 176, 150), kesa=(150, 48, 40), seam=(196, 160, 90), brow=(150, 146, 140), seed=54, nod=.18, face=face(head__age_incr=.6)),
    # the monk who paints the eyes, seen from behind only: right hand high with the brush, left hand on the platform's rail
    'monk-brush': dict(MONK, arms={'L': ((.12, .16, -.16), (.34, .20, 1.06)), 'R': ((.18, -.12, .02), (.44, -.10, 1.50))}, palm=FIST, grip={'L': .8, 'R': .92}, age=.62, build=(-.2, -.1), skin=OM, tall=1.66, cloth=(240, 232, 214), kesa=(226, 206, 160), seam=(150, 72, 44), belt=(226, 206, 160), seed=39, nod=-.10, face=face(head__oval=.4)),
    'official': dict(MAN, **FOLDER, age=.62, build=(.0, .45), skin=MM, tall=1.67, cloth=(74, 100, 74), seed=3, hem=.085, face=face(cheek__volume_incr=.4, head__square=.3)),
    'official-cord': dict(MAN, **CORD, age=.40, build=(-.1, .1), skin=MM, tall=1.68, cloth=(150, 48, 40), seed=4, hem=.085, beard=.7, nod=.08, face=face(head__oval=.4)),
    'lady': dict(WOMAN, high=1.35, **FOLDER, shawl=(226, 206, 160), age=.20, build=(-.1, .0), tall=1.56, cloth=(172, 72, 62), stripe=(232, 214, 176), blouse=(110, 140, 120), trim=(200, 160, 90), seed=15, bloom=((240, 232, 212), (170, 66, 54)), sprigs=((226, 226, 204), (196, 150, 80), .34), wears=(236, 190, 196), comb_=1, face=face(head__round=.4, cheek__volume_incr=.3)),
    'lady-cord': dict(WOMAN, high=1.30, **CORD, age=.45, build=(.0, .2), skin=MW, tall=1.55, cloth=(84, 104, 138), stripe=(206, 214, 214), blouse=(196, 120, 96), trim=(226, 206, 160), seed=16, sprigs=((236, 214, 160), (142, 70, 46), .36), wears=(222, 120, 132), nod=.06, face=face(head__oval=.3)),
    'guard': dict(MAN, carry='staff', arms=STAFF, palm={'L': (1, 0, .1), 'R': (0, 1, 0)}, grip={'L': .35, 'R': .92}, age=.35, build=(.5, .0), tall=1.72, cloth=(70, 84, 104), seed=11, hem=.32, face=face(head__rectangular=.5, chin__width_incr=.3)),
    'drummer': dict(MAN, carry='mallet', arms=BEAT, palm=FIST, grip={'L': .5, 'R': .92}, age=.20, build=(.65, -.2), tall=1.68, cloth=(152, 56, 44), seed=13, hem=.36, step=.08, tan=(.74, .59, .48), face=face(cheek__bones_incr=.4)),
    'piper': dict(MAN, carry='pipe', arms={'L': ((.10, .13, -.22), (.215, .035, 1.345)), 'R': ((.10, -.13, -.24), (.255, -.030, 1.265))}, palm={'L': (-1, 0, .3), 'R': (-1, 0, .3)}, grip={'L': .62, 'R': .62}, age=.30, build=(-.1, .15), tall=1.66, cloth=(184, 132, 62), weave='rosette', ca=(206, 160, 92), cb=(164, 110, 50), hem=.09, seed=39, nod=.06),
    'gigaku-red': dict(MAN, mask='red', arms=DANCE, palm={'L': (0, 0, -1), 'R': (0, 0, -1)}, grip={'L': .2, 'R': .2}, age=.3, build=(.3, .1), tall=1.70, cloth=(58, 106, 96), weave='rosette', ca=(214, 170, 84), cb=(46, 86, 80), hem=.20, step=.12, seed=41, turn=.2),
    'gigaku-beard': dict(MAN, mask='beard', arms=DANCE2, palm={'L': (0, 0, -1), 'R': (0, 0, -1)}, grip={'L': .2, 'R': .2}, age=.3, build=(.3, .3), tall=1.68, cloth=(178, 66, 40), weave='rosette', ca=(232, 190, 104), cb=(150, 48, 34), hem=.20, step=.10, seed=43, turn=-.15),
    'porter': dict(WORK, **HOLDER, basket=1, age=.12, build=(.6, -.35), tall=1.62, cloth=HEMP, seed=9, legs=(150, 134, 106), nod=.10, face=face(head__square=.4)),
    'porter-woman': dict(WOMAN, **HOLDER, basket=1, age=.40, build=(.3, .0), skin=MW, tall=1.52, cloth=(140, 122, 92), blouse=(190, 170, 134), trim=(110, 90, 66), seed=22, high=.90, tan=(.78, .62, .51), nod=.08),
    'treader': dict(WORK, **ROPE_, age=.25, build=(.6, -.45), tall=1.64, cloth=(166, 146, 112), seed=45, step=.10, legs=(120, 104, 80), tan=(.66, .51, .41), face=face(cheek__bones_incr=.4)),
    'carpenter': dict(WORK, carry='axe', arms=CHOP, palm=FIST, grip={'L': .3, 'R': .92}, nod=.18, age=.50, build=(.5, -.1), skin=MM, tall=1.63, cloth=(150, 140, 118), seed=33, hem=.44, step=.06, legs=(132, 118, 94), face=face(cheek__bones_incr=.4)),
    'founder': dict(WORK, **TALKER, age=.70, build=(.3, .1), skin=OM, tall=1.62, cloth=(120, 100, 78), seed=47, beard=.8, hair=(120, 114, 108), legs=(104, 92, 74), turn=.10, face=face(head__age_incr=.4)),
    'child': dict(WORK, **HOLDER, basket=.72, hat=None, age=-.75, build=(.0, .1), skin=YM, tall=1.24, cloth=(176, 150, 108), seed=61, legs=(150, 134, 106), nod=.10, locks=dict(long=.05, curl=.1), face=face(head__round=.6)),
    'girl': dict(WOMAN, **CORD, high=.62, age=-.60, build=(-.1, .1), tall=1.30, cloth=(178, 96, 72), blouse=(208, 188, 150), trim=(120, 84, 60), seed=62, tan=(.88, .73, .62), nod=.06, face=face(head__round=.5)),
    'eater': dict(WORK, **HOLDER, carry='bowl', sit=1, age=.30, build=(.4, -.1), tall=1.63, cloth=(158, 140, 108), hem=.30, seed=63, legs=(120, 104, 80), nod=.16, face=face(head__round=.4)),
    'eater-old': dict(WORK, **TALKER, sit=1, age=.80, build=(.2, .0), skin=OM, tall=1.58, cloth=(130, 122, 104), hem=.30, seed=64, beard=.6, hair=(150, 144, 138), legs=(120, 104, 80), turn=.16, face=face(head__age_incr=.4, head__oval=.3)),
    'empress': dict(WOMAN, high=1.45, **HOLDER, shawl=(236, 222, 186), age=.42, build=(-.1, .1), skin=MW, tall=1.58, cloth=(120, 60, 92), stripe=(214, 178, 110), blouse=(224, 200, 150), trim=(206, 170, 92), carry='scroll', seed=65, bloom=((246, 236, 214), (196, 90, 74)), nod=.10, face=face(head__oval=.5)),
    'poet': dict(MONK, **STAFF_, short=1.30, age=.62, build=(-.1, -.2), skin=MM, tall=1.60, cloth=(74, 70, 72), trim=(210, 204, 190), belt=(60, 56, 58), hem=.16, legs=(196, 188, 170), seed=66, shoe=(150, 126, 82), beard=.35, face=face(head__oval=.5, cheek__volume_decr=.3)),
    'beggar': dict(MONK, **HOLDER, carry='bowl', age=.50, build=(-.1, -.2), skin=MM, tall=1.64, cloth=(58, 54, 58), kesa=(116, 78, 44), seed=67, hem=.16, low=.26, shoe=(150, 126, 82), nod=.12, face=face(head__square=.3)),
    'visitor': dict(WORK, **FOLDER, modern=1, slim=1, hat=None, age=.30, build=(.0, .1), skin=MM, tall=1.71, cloth=(62, 82, 104), trim=(214, 212, 204), belt=(62, 82, 104), hem=.40, seed=71, legs=(66, 64, 66), shoe=(210, 208, 204), locks=dict(long=.05, curl=.06), nod=-.10, turn=.12, face=face(head__oval=.3)),
    'visitor-woman': dict(WORK, **FOLDER, modern=1, slim=1, hat=None, age=.35, build=(-.1, .1), skin=MW, tall=1.62, cloth=(176, 84, 70), trim=(236, 228, 212), belt=(176, 84, 70), hem=.34, seed=72, legs=(84, 92, 112), shoe=(120, 84, 62), locks=dict(long=.10, curl=.05), nod=-.08, face=face(head__round=.4)),
    'visitor-child': dict(WORK, **FOLDER, modern=1, slim=1, hat=None, age=-.80, build=(.0, .0), skin=YM, tall=1.22, cloth=(222, 180, 74), trim=(240, 236, 224), belt=(222, 180, 74), hem=.42, seed=73, legs=(74, 86, 112), shoe=(190, 60, 52), locks=dict(long=.05, curl=.08), nod=-.12, face=face(head__round=.6)),
    'monk-now': dict(MONK, **FOLDER, age=.48, build=(.0, .2), skin=MM, tall=1.72, cloth=(40, 38, 42), kesa=(164, 128, 66), belt=(164, 128, 66), trim=(236, 232, 222), seed=51, shoe=(232, 228, 218), face=face(head__oval=.3)),
}
C.PEOPLE = A.PEOPLE = P0.PEOPLE = PEOPLE
pose, plain_head = A.pose, A.head_of
END = []


def head_of(end, *a, **kw):
    END[:] = [end]
    H, who = A.H, a[2]
    keep = H.locks
    H.locks = (lambda q, seed=1, **k: shaved(q, seed)) if who.get('bald') else keep
    out = plain_head(end, *a, **kw)
    H.locks = keep
    return out


def shaved(q, seed=1, recede=0.):
    """A monk's head: shaved to the skin every few days, only a breath of shadow where the hair would be."""
    inside = sum(A.H.scalp(q, recede + e, up=e) for e in (-.010, -.004, .002, .008, .014, .020)) / 6
    return np.zeros(len(q)), .20 * inside, np.full(len(q), 1.)


A.head_of = head_of
P0.build, P0.pose = build, pose
P0.SHARP = (82, 66)  # 32 people: a little coarser, for the size

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
