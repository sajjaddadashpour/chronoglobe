"""Small shapes for the walk of Ayutthaya: the great Buddha as it stands there until the finely worked piece has loaded, and the little Buddhas of the niches and the ordination hall.

    python3 tools/places/ayutthaya/sculptures.py <folder>     # the folder that buddha.py filled; writes public/places/ayutthaya/sculptures.glb
    python3 tools/places/ayutthaya/sculptures.py <folder> turn  # turns the fine figures to face the river, for pieces.py (writes <folder>/<state>-turned)

Both come from our own sculpture (buddha.py); no image of a real temple was copied.
"""
import json
import os
import struct
import subprocess
import sys

import numpy as np
from PIL import Image
import fast_simplification
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from sculpt import write  # noqa: E402

TURN = -np.pi / 2 + .09  # as in temple.mjs
OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'ayutthaya', 'sculptures.glb')


def both(folder, state):
    """The light mesh of the fine figure, and for each of its points the true direction of the fine surface, read from the stored picture of normals."""
    V, F, N, n = [], [], [], 0
    for p in ('head', 'body'):
        z = np.load(f'{folder}/{state}/buddha-{state}-{p}.npz')
        im = np.asarray(Image.open(f'{folder}/{state}/buddha-{state}-{p}-normal.png').convert('RGB'), np.float32) / 127.5 - 1
        h, w = im.shape[:2]
        x, y = np.clip((z['uv'] * (w, h)).astype(int), 2, w - 3).T
        m = sum(im[y + a, x + b] for a in range(-2, 3) for b in range(-2, 3))
        v, back = np.unique(np.round(z['p'], 4), axis=0, return_inverse=True)
        s = np.zeros_like(v)
        np.add.at(s, back.ravel(), m)
        V.append(v)
        N.append(s)
        F.append(back.ravel()[z['i']] + n)
        n += len(v)
    v, f, N = np.concatenate(V), np.concatenate(F), np.concatenate(N)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    up = lambda a: np.stack([a[:, 0], -a[:, 2], a[:, 1]], 1)  # plan axes: looks to -y
    return up(v), f, up(N)


def plain(v, f, n, count, size, rgb):
    w, g = fast_simplification.simplify(v.astype(np.float32), f.astype(np.uint32), target_count=count)
    N = n[cKDTree(v).query(w, k=3)[1]].mean(1)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    return {'v': w * size, 'n': N, 'f': g, 'rgb': np.tile(np.array(rgb, np.uint8), (len(w), 1)), 'ao': np.clip(.72 + .28 * N[:, 2], .35, 1)}


def sheet(nu, nv, at, rgb, shut=False):
    """A skin given by at(u, v) -> x, y, z (arrays), seen from both sides."""
    u, w = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing='ij')
    v = np.stack(np.broadcast_arrays(*at(u, w)), 2).reshape(-1, 3).astype(float)
    i = (np.arange(nu)[:, None] * (nv + 1) + np.arange(nv)).ravel()
    f = np.concatenate([np.stack([i, i + nv + 1, i + nv + 2], 1), np.stack([i, i + nv + 2, i + 1], 1)])
    n = np.zeros_like(v)
    c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    for k in range(3):
        np.add.at(n, f[:, k], c)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    col = np.array(rgb, float) * (.9 + .1 * np.sin(w.reshape(-1, 1) * 40) * np.cos(u.reshape(-1, 1) * 23))
    one = {'v': v, 'n': n, 'f': f, 'rgb': col}
    back = {'v': v - n * .012, 'n': -n, 'f': f[:, ::-1], 'rgb': col * .8}
    return [one, back]


def joined(parts):
    k, F = 0, []
    for q in parts:
        F.append(q['f'] + k)
        k += len(q['v'])
    v, n = np.concatenate([q['v'] for q in parts]), np.concatenate([q['n'] for q in parts])
    return {'v': v, 'n': n, 'f': np.concatenate(F), 'rgb': np.clip(np.concatenate([q['rgb'] for q in parts]), 0, 255).astype(np.uint8), 'ao': np.clip(.78 + .22 * n[:, 2], .4, 1)}


def passing(L, B, D, draft, kind, fine=True):
    """A boat under way, for the line of walkers (S.troupes). It points along +x, water at z = 0. kind: what lies in it."""
    k = 1 if fine else .4
    half = lambda u: B / 2 * np.maximum(0, 1 - np.abs(u) ** 2.2) ** .72
    rail = lambda u: D - draft + .30 * np.abs(u) ** 3.2
    wood = (112, 88, 66) if kind != 'ferry' else (196, 60, 44)

    def hull(s):
        def at(u, w):
            U, a = (2 * u - 1) * s, w * np.pi / 2
            return U * L / 2, s * half(U) * np.sin(a) ** .6, -draft + .24 * np.abs(U) ** 4 + (rail(U) + draft - .24 * np.abs(U) ** 4) * (1 - np.cos(a)) ** .8
        return sheet(int(26 * k), int(7 * k) + 2, at, wood)
    parts = hull(1) + hull(-1)
    parts += sheet(int(20 * k), 1, lambda u, w: ((2 * u - 1) * L * .44, (2 * w - 1) * half((2 * u - 1) * .88) * .8, 0 * u - draft + .16 + .12 * np.abs(2 * u - 1) ** 4), (96, 76, 58))
    blob = lambda x, y, z, r, rgb, q=1.: sheet(max(5, int(14 * k)), max(4, int(8 * k)), lambda u, w: (x + r * np.cos(-u * 2 * np.pi) * np.sin(w * np.pi), y + r * np.sin(-u * 2 * np.pi) * np.sin(w * np.pi), z + r * q * np.cos(w * np.pi)), rgb)[:1]
    rng = np.random.default_rng(5)
    if kind == 'goods':
        for i in range(16):
            parts += blob(-.1 + .38 * (i % 6), (-1) ** i * .2, .02 + .2 * (i > 9), .17, [(112, 128, 58), (172, 92, 60), (196, 176, 130)][i % 3], .9)
    if kind == 'covered':
        parts += sheet(int(16 * k), int(12 * k), lambda u, w: (-.5 + 2.6 * u, -np.cos(w * np.pi) * B * .46, D - draft - .05 + np.sin(w * np.pi) * .95), (176, 146, 96))
    if kind == 'ferry':
        parts += sheet(8, 4, lambda u, w: (-L * .34 + L * .66 * u, (2 * w - 1) * B * .52, 2.05 - .18 * (2 * w - 1) ** 2), (70, 128, 176))
        for x in np.linspace(-.33, .31, 4):
            for y in (-1, 1):
                parts += sheet(1, 5, lambda u, w, x=x, y=y: (x * L + .03 * np.cos(w * 2 * np.pi), y * B * .46 + .03 * np.sin(w * 2 * np.pi), .2 + 1.75 * u), (226, 224, 216))[:1]
    return joined(parts)


def rower():
    """Our own oarsman (people.glb), thinned to a hundred faces for boats seen from afar: where, faces, colours, and which faces are gold. Once as he is, his paddle to the left, and once mirrored."""
    b = open(os.path.join(os.path.dirname(OUT), 'people.glb'), 'rb').read()
    size = struct.unpack('<I', b[12:16])[0]
    j, at = json.loads(b[20:20 + size]), 28 + size
    N = next(q for q in j['nodes'] if q['name'] == 'oarsman_far')
    p = j['meshes'][N['mesh']]['primitives'][0]
    a, i = j['accessors'][p['attributes']['POSITION']], j['accessors'][p['indices']]
    w, x = j['bufferViews'][a['bufferView']], j['bufferViews'][i['bufferView']]
    raw = np.frombuffer(b[at + w['byteOffset']:at + w['byteOffset'] + w['byteStride'] * a['count']], np.int16).reshape(a['count'], -1)[:, :3]
    f = np.frombuffer(b[at + x['byteOffset']:at + x['byteOffset'] + i['count'] * 2], np.uint16).reshape(-1, 3)
    u, m = np.unique(raw, axis=0, return_inverse=True)
    f = m.ravel()[f]
    q = u / 32767 * np.array(N['scale']) + N['translation']
    q = np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1)
    e = np.concatenate([f[:, :2], f[:, 1:]])
    k, c = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(u),) * 2), directed=False)
    V, F, C, G, n = [], [], [], [], 0
    for one in range(k):
        g = f[c[f[:, 0]] == one]
        if len(g) < 16:
            continue
        used, g = np.unique(g, return_inverse=True)
        v, g = q[used], g.reshape(-1, 3)
        hi, lo = v.max(0), v.min(0)
        blade, pole = lo[2] < -.2, lo[2] < .02 and hi[2] > .6
        v, g = fast_simplification.simplify(v.astype(np.float32), g.astype(np.uint32), target_count=12 if blade else 8 if pole else max(10, len(g) // 12))
        colour = np.tile((255, 255, 255) if blade else (196, 150, 66) if pole else (190, 48, 42), (len(v), 1))
        if lo[2] > .65:  # the head, and the cap of gold plates that Tachard saw
            colour[:] = (150, 104, 78)
            colour[v[:, 2] > .99] = (226, 176, 74)
        V.append(v), F.append(g + n), C.append(colour), G.append(np.full(len(g), blade))
        n += len(v)
    v, f, c, g = np.concatenate(V).astype(float), np.concatenate(F), np.concatenate(C), np.concatenate(G)
    return [(v * (1, s, 1), f if s > 0 else f[:, ::-1], c, g) for s in (1, -1)]


def procession():
    """The King's boats, built by barges.mjs from the same hull as the barge at rest. What moves with the stroke has ao 1, all else less."""
    made = json.loads(subprocess.run(['node', os.path.join(HERE, 'barges.mjs')], capture_output=True, check=True).stdout)
    men, out = rower(), {}

    def lit(v, f):
        k, x = np.zeros_like(v), np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
        for i in range(3):
            np.add.at(k, f[:, i], x)
        return k / (np.linalg.norm(k, axis=1, keepdims=True) + 1e-9)
    for name, m in made.items():
        v, f, c = np.array(m['p'], float).reshape(-1, 3)[:, [0, 2, 1]] * (1, -1, 1), np.array(m['i']).reshape(-1, 3), np.array(m['c']).reshape(-1, 3)
        n = lit(v, f)
        V, N, F, C, A, k = [v], [n], [f], [c], [np.clip(.76 + .20 * n[:, 2], .4, .96)], len(v)
        for x, y, z in m['seats']:
            a, g, rgb, gold = men[0 if y > 0 else 1]
            used, g = np.unique(g[gold == ('-gold' in name)], return_inverse=True)
            g = g.reshape(-1, 3)
            V.append(a[used] + (x, y, z)), N.append(lit(a[used], g)), F.append(g + k), C.append(rgb[used]), A.append(np.ones(len(used)))
            k += len(used)
        f = np.concatenate(F)
        out[name] = {'v': np.concatenate(V), 'n': np.concatenate(N), 'f': f, 'rgb': np.concatenate(C).astype(np.uint8), 'ao': np.concatenate(A)}
        print(name, len(f))
    return out


def turn(folder, state):
    to = f'{folder}/{state}-turned'
    os.makedirs(to, exist_ok=True)
    c, s = np.cos(TURN), np.sin(TURN)
    M = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])  # glTF axes: y is up, z is -y of the plan
    b = bytearray(open(f'{folder}/{state}/model.glb', 'rb').read())
    size = struct.unpack('<I', b[12:16])[0]
    j = json.loads(b[20:20 + size])
    at = 20 + size + 8
    for m in j['meshes']:
        for p in m['primitives']:
            for k in ('POSITION', 'NORMAL'):
                a = j['accessors'][p['attributes'][k]]
                w = j['bufferViews'][a['bufferView']]
                assert a['componentType'] == 5126 and w.get('byteStride', 12) == 12
                o = at + w.get('byteOffset', 0) + a.get('byteOffset', 0)
                v = np.frombuffer(bytes(b[o:o + a['count'] * 12]), '<f4').reshape(-1, 3) @ M.T
                b[o:o + a['count'] * 12] = v.astype('<f4').tobytes()
                if k == 'POSITION':
                    a['min'], a['max'] = [round(float(x), 4) - .001 for x in v.min(0)], [round(float(x), 4) + .001 for x in v.max(0)]
    J = json.dumps(j).encode()
    J += b' ' * (-len(J) % 4)
    rest = bytes(b[20 + size:])
    open(f'{to}/model.glb', 'wb').write(struct.pack('<4sIIII', b'glTF', 2, 20 + len(J) + len(rest), len(J), 0x4E4F534A) + J + rest)
    for p in ('head', 'body'):
        n = np.asarray(Image.open(f'{folder}/{state}/buddha-{state}-{p}-normal.png').convert('RGB'), np.float32) / 127.5 - 1
        Image.fromarray(np.clip(np.round((n @ M.T.astype(np.float32) + 1) * 127.5), 0, 255).astype(np.uint8)).save(f'{to}/buddha-{state}-{p}-normal.png')
        Image.open(f'{folder}/{state}/buddha-{state}-{p}-colour.webp').save(f'{to}/buddha-{state}-{p}-colour.webp', lossless=True, method=0)


if __name__ == '__main__':
    if sys.argv[2:] == ['turn']:
        for s_ in ('gilt', 'first', 'scarred'):
            turn(sys.argv[1], s_)
    else:
        v, f, n = both(sys.argv[1], 'gilt')
        h = v[:, 2].max()
        shapes = {}
        for name, size, a, b, rgb in (('greatbuddha', 1, 12000, 3000, (255, 255, 255)), ('smallbuddha', 1 / h, 1500, 220, (255, 255, 255)), ('middlebuddha', 1 / h, 12000, 900, (255, 255, 255))):
            shapes[name], shapes[name + '_far'] = plain(v, f, n, a, size, rgb), plain(v, f, n, b, size, rgb)
            print(name, [len(shapes[name + t]['f']) for t in ('', '_far')])
        for name, a in (('run-goods', (6.2, 1.15, .46, .16, 'goods')), ('run-covered', (8.4, 1.7, .62, .2, 'covered')), ('run-ferry', (8.8, 1.9, .72, .22, 'ferry')), ('run-empty', (5.4, 1.05, .44, .14, ''))):
            shapes[name], shapes[name + '_far'] = passing(*a), passing(*a, fine=False)
        write(OUT.replace('sculptures.glb', 'fleet-complete.glb'), procession(), 'Chronoglobe, CC BY-SA 4.0')  # the King's boats pass in 1685 only
        write(OUT, shapes, 'Chronoglobe, CC BY-SA 4.0')
        print(os.path.getsize(OUT) / 1e6, 'MB')
