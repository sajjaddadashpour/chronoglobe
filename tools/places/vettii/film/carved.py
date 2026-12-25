"""Join bodies, cloth and locks of hair into one solid, as if cut from one block. Needs Blender as a Python module."""
import bpy
import numpy as np
from drape import points, thing, wipe


def tube(path, radius, n=10, flat=1.0, up=(0, 0, 1), close=False):
    """A tapering tube along points; radius per point. flat < 1 squeezes it along `up`."""
    p = np.asarray(path, float)
    r = np.broadcast_to(np.asarray(radius, float), len(p))
    t = np.roll(p, -1, 0) - np.roll(p, 1, 0) if close else np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None] + 1e-12
    w = np.asarray(up, float)
    w = np.broadcast_to(w, p.shape) if w.ndim == 1 else w
    side = np.cross(t, w)
    side /= np.linalg.norm(side, axis=1)[:, None] + 1e-9
    top = np.cross(side, t)
    a = np.arange(n) / n * 2 * np.pi
    v = (p[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * side[:, None] + flat * np.sin(a)[None, :, None] * top[:, None])).reshape(-1, 3)
    f = [(i * n + k, i * n + (k + 1) % n, ((i + 1) % len(p)) * n + (k + 1) % n, ((i + 1) % len(p)) * n + k) for i in range(len(p) if close else len(p) - 1) for k in range(n)]
    if not close:
        c = len(v)
        v = np.concatenate([v, p[[0, -1]]])
        f += [(c, (k + 1) % n, k, k) for k in range(n)]
        f += [(c + 1, c - n + k, c - n + (k + 1) % n, c - n + (k + 1) % n) for k in range(n)]
    return v, f


def twisted(path, r, turns, strands=5, n=9, seed=1):
    """A closed roll of cloth, twisted from several strands."""
    p = np.asarray(path, float)
    rng = np.random.default_rng(seed)
    t = np.roll(p, -1, 0) - np.roll(p, 1, 0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    side = np.cross(t, [0, 0, 1.]); side /= np.linalg.norm(side, axis=1)[:, None]
    top = np.cross(side, t)
    u = np.arange(len(p)) / len(p) * 2 * np.pi
    out = []
    for k in range(strands):
        a = turns * u + k / strands * 2 * np.pi + .35 * np.sin(3 * u + rng.uniform(0, 6))
        s = r * (.62 + .20 * np.sin(2 * u + rng.uniform(0, 6)) + .13 * np.sin(5 * u + rng.uniform(0, 6)) + .07 * np.sin(13 * u + rng.uniform(0, 6)))
        out.append(tube(p + r * .50 * (np.cos(a)[:, None] * side + np.sin(a)[:, None] * top), s, n, close=True))
    return out


def locks(on, normal, crown, brow, size, seed=2, count=420):
    """Comma locks as on Roman heads of children: from the crown outward, bending at the tips. on: points of the scalp."""
    rng = np.random.default_rng(seed)
    from scipy.spatial import cKDTree
    tree = cKDTree(on)
    # an even scatter over the scalp
    pick, left = [], rng.permutation(len(on))
    gap = size * .34
    taken = []
    for i in left:
        if not taken or np.min(np.linalg.norm(on[taken] - on[i], axis=1)) > gap:
            taken.append(i); pick.append(i)
        if len(pick) >= count:
            break
    out = []
    for i in sorted(pick, key=lambda i: -np.linalg.norm(on[i] - crown)):       # the upper ones lie over the lower
        p, n = on[i], normal[i]
        way = p - crown
        way -= n * (way @ n)
        if np.linalg.norm(way) < 1e-4:
            continue
        way /= np.linalg.norm(way)
        side = np.cross(n, way) * (1 if np.sin(7 * p[1] / size + 3 * p[2] / size) > 0 else -1)
        L, bend = size * rng.uniform(.9, 1.35), rng.uniform(.5, 1.15)
        path, q, m = [], p.copy(), n
        for k in range(9):
            s = k / 8
            j = tree.query(q)[1]
            m = normal[j]
            lift = size * (.05 + .13 * np.sin(np.pi * min(1, s * 1.1)) + .03 * rng.random())
            path.append(on[j] + (q - on[j]) - m * ((q - on[j]) @ m) + m * lift)
            d = way * np.cos(bend * s * 1.7) + side * np.sin(bend * s * 1.7)
            d -= m * (d @ m)
            q = q + d / np.linalg.norm(d) * L / 8
        r = size * .235 * np.array([.55, .85, 1, 1.02, .98, .86, .68, .45, .16]) * rng.uniform(.85, 1.15)
        up = np.repeat(m[None], 9, 0)
        out.append(tube(path, r, 8, .72, up))
        # a chisel groove shows as two strands: a second, thinner lock beside the first
        out.append(tube(np.array(path) + side * size * .13 + m * size * .02, r * .62, 7, .8, up))
    return out


def merge(parts, voxel, soften=2, keep=None):
    """parts: (v, f, thick). Cloth gets a thickness; all becomes one skin of even squares."""
    wipe()
    sc = bpy.context.scene
    made = []
    for i, (v, f, thick) in enumerate(parts):
        f = [tuple(dict.fromkeys(int(k) for k in q)) for q in f]
        o = thing(f'p{i}', v, f)
        if thick:
            m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness, m.offset = thick, 0
            m.use_even_offset = False
            s = o.modifiers.new('s', 'SUBSURF'); s.levels = 1
            o.modifiers.move(1, 0)
        r = o.modifiers.new('r', 'REMESH'); r.mode, r.voxel_size = 'VOXEL', voxel
        made.append((points(o), faces(o)))
    wipe()
    v, f, n = [], [], 0
    for a, b in made:
        if len(b):
            v.append(a); f.append(b + n); n += len(a)
    o = thing('all', np.concatenate(v), np.concatenate(f))
    r = o.modifiers.new('r', 'REMESH'); r.mode, r.voxel_size = 'VOXEL', voxel
    if soften:
        c = o.modifiers.new('c', 'SMOOTH'); c.factor, c.iterations = .5, soften
    return points(o), faces(o)


def faces(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m = e.to_mesh()
    m.calc_loop_triangles()
    n = len(m.polygons)
    q = np.empty(n, np.int32); m.polygons.foreach_get('loop_total', q)
    if n and (q == 4).all():
        f = np.empty(n * 4, np.int32); m.polygons.foreach_get('vertices', f); f = f.reshape(-1, 4)
    else:
        f = np.empty(len(m.loop_triangles) * 3, np.int32); m.loop_triangles.foreach_get('vertices', f); f = f.reshape(-1, 3)
        f = np.c_[f, f[:, 2]]
    e.to_mesh_clear()
    return f


def wrap(points, centre, z, n=360, soft=(1.5, 7), hang=0., least=0.):
    """How far out a cloth lies round a body: rows z from the top down, n steps round. hang: how freely it falls below its widest part (1 = straight down)."""
    from scipy import ndimage
    a = np.arctan2(points[:, 1] - centre[1], points[:, 0] - centre[0])
    r = np.hypot(points[:, 0] - centre[0], points[:, 1] - centre[1])
    k = np.round(a / (2 * np.pi) * n).astype(int) % n
    R = np.zeros((len(z), n))
    gap = abs(z[1] - z[0]) * 1.2 + .004
    for i, h in enumerate(z):
        m = abs(points[:, 2] - h) < gap
        np.maximum.at(R[i], k[m], r[m])
    R = ndimage.maximum_filter1d(R, 9, axis=1, mode='wrap')
    # a cloth spans hollows: take the outer hull of every row
    ang = np.arange(n) / n * 2 * np.pi
    for i in range(len(z)):
        s = np.stack([np.cos(ang), np.sin(ang)], 1)
        sup = (s @ (s * R[i][:, None]).T).max(1)                                   # support function
        R[i] = (sup[None] / np.maximum(.2, np.cos(ang[:, None] - ang[None]))).min(1)
    for i in range(1, len(z)):
        R[i] = np.maximum(R[i], R[i - 1] * hang)
    R = np.maximum(R, least)
    return ndimage.gaussian_filter(R, soft, mode=('nearest', 'wrap'))


def fold(u, sharp=1.6):
    """A carved fold: a rounded ridge and a narrower, deeper valley. u in turns; the answer runs from 0 to 1."""
    return 1 - np.abs(np.sin(np.pi * u)) ** sharp


def sheet(R, z, centre, thick):
    """A closed shell between R and R - thick. z may differ along the row."""
    n = R.shape[1]
    a = np.arange(n) / n * 2 * np.pi
    Z = np.broadcast_to(z if z.ndim == 2 else z[:, None], R.shape)
    out = np.stack([centre[0] + np.cos(a) * R, centre[1] + np.sin(a) * R, Z], -1)
    inn = np.stack([centre[0] + np.cos(a) * (R - thick), centre[1] + np.sin(a) * (R - thick), Z], -1)[::-1]
    p = np.concatenate([out, inn])
    m = len(p)
    i = np.arange(m * n).reshape(m, n)
    j, k = np.roll(i, -1, 1), np.roll(i, -1, 0)
    f = np.stack([i, k, np.roll(k, -1, 1), j], -1).reshape(-1, 4)
    return p.reshape(-1, 3), f
