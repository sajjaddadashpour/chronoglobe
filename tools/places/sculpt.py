"""Sculpting in code for 3D places: solid shapes from distance functions, turned into light meshes.

A shape is a function of a point grid G (G.x forward, G.y left, G.z up, metres) that returns the distance to
its surface. Shapes blend softly, take fine relief (curls, feathers, pleats) and carry painted colour.
Needs numpy, scikit-image, fast-simplification and embreex. See persepolis/sculptures.py.
"""
import json
import struct

import numpy as np

try:
    import fast_simplification
    from embreex import rtcore_scene as rtcs
    from embreex.mesh_construction import TriangleMesh
    from skimage.measure import marching_cubes
except ImportError:  # people.py runs in Blender's Python and only uses write()
    pass

F = np.float32


class Grid:
    def __init__(self, lo, hi, step):
        self.lo, self.step = np.array(lo, F), step
        ax = [np.arange(a, b + step, step, dtype=F) for a, b in zip(lo, hi)]
        self.shape = tuple(len(a) for a in ax)
        self.x, self.y, self.z = np.meshgrid(*ax, indexing='ij', sparse=True)


class Points:
    def __init__(self, p):
        self.x, self.y, self.z = p[:, 0].astype(F), p[:, 1].astype(F), p[:, 2].astype(F)


def moved(G, at=(0, 0, 0), yaw=0, pitch=0, roll=0):
    """The grid as seen by a shape that stands at `at` and is turned (degrees)."""
    g = Points.__new__(Points)
    x, y, z = G.x - at[0], G.y - at[1], G.z - at[2]
    for a, k in ((yaw, 'z'), (pitch, 'y'), (roll, 'x')):
        if a:
            c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
            if k == 'z':
                x, y = x * c + y * s, y * c - x * s
            elif k == 'y':  # nose up
                x, z = x * c + z * s, z * c - x * s
            else:
                y, z = y * c + z * s, z * c - y * s
    g.x, g.y, g.z = x, y, z
    return g


def mirror(G):
    g = Points.__new__(Points)
    g.x, g.y, g.z = G.x, np.abs(G.y), G.z
    return g


def egg(G, c, r):
    x, y, z = (G.x - c[0]) / r[0], (G.y - c[1]) / r[1], (G.z - c[2]) / r[2]
    k = np.sqrt(x * x + y * y + z * z)
    return (k - 1) * min(r) * .5 + (k - 1) * np.minimum(k, 1.5) * .5 * float(np.mean(r))


def bone(G, a, b, ra, rb, flat=1.0):
    """Tapering limb from a to b; flat < 1 thins it sideways (y)."""
    a, b = np.array(a, F), np.array(b, F)
    d = b - a
    px, py, pz = G.x - a[0], G.y - a[1], G.z - a[2]
    h = np.clip((px * d[0] + py * d[1] + pz * d[2]) / float(d @ d), 0, 1)
    return np.sqrt((px - h * d[0]) ** 2 + ((py - h * d[1]) / flat) ** 2 + (pz - h * d[2]) ** 2) - (ra + (rb - ra) * h)


def chain(G, pts, flat=1.0, k=.03):
    """Bones through points (x, y, z, r)."""
    d = None
    for p, q in zip(pts, pts[1:]):
        e = bone(G, p[:3], q[:3], p[3], q[3], flat)
        d = e if d is None else join(d, e, k)
    return d


def box(G, c, h, r=0.0):
    q = [np.abs(G.x - c[0]) - h[0] + r, np.abs(G.y - c[1]) - h[1] + r, np.abs(G.z - c[2]) - h[2] + r]
    return np.sqrt(sum(np.maximum(v, 0) ** 2 for v in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r


def tube(G, c, r, h):  # upright cylinder
    a, b = np.hypot(G.x - c[0], G.y - c[1]) - r, np.abs(G.z - c[2]) - h
    return np.minimum(np.maximum(a, b), 0) + np.hypot(np.maximum(a, 0), np.maximum(b, 0))


def turned(G, prof, c=(0, 0), sx=1.0, sy=1.0):
    """Body of revolution: prof lists (z, radius). sx, sy squash it into an ellipse."""
    z, r = np.array(prof, F).T
    q = np.hypot((G.x - c[0]) / sx, (G.y - c[1]) / sy)
    R = np.interp(np.broadcast_to(G.z, np.broadcast_shapes(G.x.shape, G.y.shape, G.z.shape)), z, r).astype(F)
    return np.maximum((q - R) * min(sx, sy) * .85, np.maximum(z[0] - G.z, G.z - z[-1]))


def join(a, b, k=.05):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def cut(a, b, k=.02):
    return -join(-a, b, k)


def both(a, b):
    return np.maximum(a, b)


def near(d, w):  # 1 inside the region d < 0, fading over w
    return np.clip(.5 - d / w, 0, 1)


def curls(u, v, s):
    """Rows of tight snail curls, as on every beard, mane and flank at Persepolis. Height 0..1."""
    q = v / s
    r = np.floor(q)
    p = u / s + .5 * np.mod(r, 2)
    x, y = p - np.floor(p) - .5, q - r - .5
    d = np.hypot(x, y)
    a = np.arctan2(y, x)
    return np.clip(1 - (d / .52) ** 4, 0, 1) * (.72 + .28 * np.cos(d * 19 - a))


def ridges(u, s, sharp=.6):
    return np.abs(np.sin(np.pi * u / s)) ** sharp


def ico(n):
    i = np.arange(n) + .5
    ph, th = np.arccos(1 - 2 * i / n), np.pi * (1 + 5 ** .5) * i
    return np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1).astype(F)


def occlusion(v, f, pts, nrm, far, n=96, floor=True):
    """How much open sky each point sees over its own half sphere, 0..1."""
    scene = rtcs.EmbreeScene()
    TriangleMesh(scene, v[f].astype(F))
    if floor:
        a, b = v.min(0) - 5, v.max(0) + 5
        z = v[:, 2].min() - .002
        q = np.array([[a[0], a[1], z], [b[0], a[1], z], [b[0], b[1], z], [a[0], b[1], z]], F)
        TriangleMesh(scene, q[np.array([[0, 1, 2], [0, 2, 3]])])
    out = np.zeros(len(pts), F)
    tot = np.zeros(len(pts), F)
    o = (pts + nrm * far * .004).astype(F)
    for d in ico(n * 2):
        c = nrm @ d
        m = c > .02
        if not m.any():
            continue
        dd = np.repeat(d[None], int(m.sum()), 0)
        hit = scene.run(o[m], dd, dists=np.full(int(m.sum()), far, F), query='OCCLUDED')
        out[m] += np.where(hit >= 0, 0, 1) * c[m]
        tot[m] += c[m]
    return out / np.maximum(tot, 1e-6)


def carve(G, dist, paint=None, tris=(12000,), far=.8, floor=True, keep=None):
    """Meshes at each triangle count: dicts with v, n, f, ao, rgb."""
    d = np.broadcast_to(dist(G), G.shape).astype(F)
    v, f, _, _ = marching_cubes(d, 0.0, spacing=(G.step,) * 3)
    v = (v + G.lo).astype(F)
    f = f[:, ::-1].astype(np.int32) if _outward(v, f) < 0 else f.astype(np.int32)
    if keep is not None:  # faces nobody can see (set into a wall)
        c = v[f].mean(1)
        f = f[keep(c[:, 0], c[:, 1], c[:, 2])]
        v, f = compact(v, f)
    out = []
    for t in tris:
        q, g = (v, f) if len(f) <= t else fast_simplification.simplify(v, f, target_count=t, agg=4 if t > 5000 else 7)
        q, g = compact(np.asarray(q, F), np.asarray(g, np.int32))
        e = G.step * .8
        P = lambda a: np.asarray(dist(Points(q + np.array(a, F)))).reshape(-1)
        n = np.stack([P((e, 0, 0)) - P((-e, 0, 0)), P((0, e, 0)) - P((0, -e, 0)), P((0, 0, e)) - P((0, 0, -e))], 1)
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        ao = occlusion(v, f, q, n, far, floor=floor)
        rgb = np.full((len(q), 3), 255, np.uint8) if paint is None else np.clip(paint(Points(q), n), 0, 255).astype(np.uint8)
        out.append({'v': q, 'n': n, 'f': g, 'ao': ao, 'rgb': rgb})
    return out


def _outward(v, f):
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    return float(np.einsum('ij,ij->i', a - v.mean(0), np.cross(b - a, c - a)).sum())


def compact(v, f):
    u, i = np.unique(f, return_inverse=True)
    return v[u], i.reshape(-1, 3).astype(np.int32)


def write(path, shapes, note):
    """All shapes in one glTF binary: 16-bit positions, 8-bit normals, and either colour with the occlusion in alpha (rgb, ao) or places in a picture (uv)."""
    js = {'asset': {'version': '2.0', 'generator': 'Chronoglobe tools/places/sculpt.py', 'copyright': note}, 'extensionsUsed': ['KHR_mesh_quantization'],
          'extensionsRequired': ['KHR_mesh_quantization'], 'scene': 0, 'scenes': [{'nodes': []}], 'nodes': [], 'meshes': [], 'accessors': [], 'bufferViews': [], 'buffers': []}
    blob = bytearray()

    def view(a, target, stride=None):
        while len(blob) % 4:
            blob.append(0)
        js['bufferViews'].append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': a.nbytes, 'target': target, **({'byteStride': stride} if stride else {})})
        blob.extend(a.tobytes())
        return len(js['bufferViews']) - 1

    def acc(**k):
        js['accessors'].append(k)
        return len(js['accessors']) - 1
    for name, m in shapes.items():
        v, n = m['v'], len(m['v'])
        mid, half = (v.max(0) + v.min(0)) / 2, float((v.max(0) - v.min(0)).max() / 2)
        gl = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1)
        q = np.round(gl((v - mid) / half) * 32767).astype(np.int16)
        P = np.zeros((n, 4), np.int16)
        P[:, :3] = q
        N = np.zeros((n, 4), np.int8)
        N[:, :3] = np.round(gl(m['n']) * 127)
        if 'uv' in m:
            extra = {'TEXCOORD_0': acc(bufferView=view(np.round(m['uv'] * 65535).astype(np.uint16), 34962, 4), componentType=5123, normalized=True, count=n, type='VEC2')}
        else:
            C = np.concatenate([m['rgb'], np.round(m['ao'][:, None] * 255).astype(np.uint8)], 1)
            extra = {'COLOR_0': acc(bufferView=view(C, 34962, 4), componentType=5121, normalized=True, count=n, type='VEC4')}
        idx = m['f'].astype(np.uint16 if n < 65536 else np.uint32)
        a = {'POSITION': acc(bufferView=view(P, 34962, 8), componentType=5122, normalized=True, count=n, type='VEC3', min=q.min(0).tolist(), max=q.max(0).tolist()),
             'NORMAL': acc(bufferView=view(N, 34962, 4), componentType=5120, normalized=True, count=n, type='VEC3'), **extra}
        i = acc(bufferView=view(idx, 34963), componentType=5123 if n < 65536 else 5125, count=int(idx.size), type='SCALAR')
        js['meshes'].append({'name': name, 'primitives': [{'attributes': a, 'indices': i}]})
        js['nodes'].append({'name': name, 'mesh': len(js['meshes']) - 1, 'translation': [round(float(t), 5) for t in (mid[0], mid[2], -mid[1])], 'scale': [round(half, 6)] * 3})
        js['scenes'][0]['nodes'].append(len(js['nodes']) - 1)
    while len(blob) % 4:
        blob.append(0)
    js['buffers'] = [{'byteLength': len(blob)}]
    j = json.dumps(js, separators=(',', ':')).encode()
    j += b' ' * (-len(j) % 4)
    with open(path, 'wb') as fh:
        fh.write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(blob)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(blob), b'BIN\0') + blob)
