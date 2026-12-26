"""Shared by the statue scripts: meshes from arrays, smooth noise, and the wear of time on a carving."""
import bpy
import numpy as np

LAT = np.random.default_rng(7).random((64, 64, 64)).astype(np.float32)


def raw(name, v, f, mats, smooth=False):
    m = bpy.data.meshes.new(name)
    f = np.asarray(f, np.int32)
    m.vertices.add(len(v)); m.vertices.foreach_set('co', np.asarray(v, np.float32).ravel())
    m.loops.add(f.size); m.loops.foreach_set('vertex_index', f.ravel())
    m.polygons.add(len(f)); m.polygons.foreach_set('loop_start', np.arange(0, f.size, f.shape[1], dtype=np.int32))
    m.update(calc_edges=True)
    if smooth:
        m.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
    m.materials.append(mats)
    o = bpy.data.objects.new(name, m)
    bpy.context.collection.objects.link(o)
    return o


def vnoise(p, scale, octaves=4, rough=.5):
    """Smooth random field, 0..1, at points p."""
    out, amp, tot = np.zeros(len(p), np.float32), 1., 0.
    for o in range(octaves):
        q = p * scale * 2 ** o + 17.3 * o
        i = np.floor(q).astype(np.int64)
        u = (q - i).astype(np.float32); u = u * u * (3 - 2 * u)
        i &= 63
        j = (i + 1) & 63
        g = lambda a, b, c: LAT[(i, j)[a][:, 0], (i, j)[b][:, 1], (i, j)[c][:, 2]]
        x0 = [[g(0, b, c) * (1 - u[:, 0]) + g(1, b, c) * u[:, 0] for c in (0, 1)] for b in (0, 1)]
        y0 = [x0[0][c] * (1 - u[:, 1]) + x0[1][c] * u[:, 1] for c in (0, 1)]
        out += amp * (y0[0] * (1 - u[:, 2]) + y0[1] * u[:, 2])
        tot += amp; amp *= rough
    return out / tot


def weather(v, q, seed, times=5):
    """Time softens a carving unevenly: smooth it where the noise says so, and take small flakes off what sticks out."""
    v = v.astype(np.float32).copy()
    e = np.concatenate([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 3]], q[:, [3, 0]]])
    cnt = np.maximum(np.bincount(e[:, 0], minlength=len(v)), 1).astype(np.float32)
    p = v + seed
    soft = np.clip((vnoise(p, 2.2, 4) - .42) * 3.2, .05, 1)
    chip = np.clip((vnoise(p + 9, 6., 5, .6) - .615) * 9, 0, 1) * np.clip((vnoise(p, 1.1, 3) - .40) * 4, 0, 1)
    for k in range(times):
        m = np.stack([np.bincount(e[:, 0], v[e[:, 1], i], len(v)) for i in range(3)], 1).astype(np.float32) / cnt[:, None]
        v += (m - v) * np.minimum(.75 * soft + chip, .95)[:, None]
    for k in range(9):       # flakes: far more smoothing on the spot, so the relief there is gone
        m = np.stack([np.bincount(e[:, 0], v[e[:, 1], i], len(v)) for i in range(3)], 1).astype(np.float32) / cnt[:, None]
        v += (m - v) * (.95 * chip)[:, None]
    f = np.cross(v[q[:, 2]] - v[q[:, 0]], v[q[:, 3]] - v[q[:, 1]])
    n = np.stack([np.bincount(q.ravel(), np.repeat(f[:, i], 4), len(v)) for i in range(3)], 1)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    d = (vnoise(p, 2.6, 4) - .5) * .014 + (vnoise(p, 22., 3) - .5) * .0045 - .010 * chip * vnoise(p, 30., 3)
    return v + (n * d[:, None]).astype(np.float32)
