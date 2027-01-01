"""Small shapes for the walk of Ayutthaya: the great Buddha as it stands there until the finely worked piece has loaded, and the little Buddhas of the niches and the ordination hall.

    python3 tools/places/ayutthaya/sculptures.py <folder>     # the folder that buddha.py filled; writes public/places/ayutthaya/sculptures.glb
    python3 tools/places/ayutthaya/sculptures.py <folder> turn  # turns the fine figures to face the river, for pieces.py (writes <folder>/<state>-turned)

Both come from our own sculpture (buddha.py); no image of a real temple was copied.
"""
import json
import os
import struct
import sys

import numpy as np
from PIL import Image
import fast_simplification

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from sculpt import write  # noqa: E402

TURN = -np.pi / 2 + .09  # as in temple.mjs
OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'ayutthaya', 'sculptures.glb')


def both(folder, state):
    V, F, n = [], [], 0
    for p in ('head', 'body'):
        z = np.load(f'{folder}/{state}/buddha-{state}-{p}.npz')
        v, back = np.unique(np.round(z['p'], 4), axis=0, return_inverse=True)
        V.append(v)
        F.append(back.ravel()[z['i']] + n)
        n += len(v)
    v, f = np.concatenate(V), np.concatenate(F)
    return np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1), f  # plan axes: looks to -y


def plain(v, f, count, size, rgb):
    v, f = fast_simplification.simplify(v.astype(np.float32), f.astype(np.uint32), target_count=count)
    N = np.zeros_like(v)
    c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    for k in range(3):
        np.add.at(N, f[:, k], c)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    return {'v': v * size, 'n': N, 'f': f, 'rgb': np.tile(np.array(rgb, np.uint8), (len(v), 1)), 'ao': np.clip(.72 + .28 * N[:, 2], .35, 1)}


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
        v, f = both(sys.argv[1], 'gilt')
        h = v[:, 2].max()
        shapes = {}
        for name, size, a, b, rgb in (('greatbuddha', 1, 12000, 3000, (255, 255, 255)), ('smallbuddha', 1 / h, 1500, 220, (255, 255, 255)), ('middlebuddha', 1 / h, 9000, 900, (255, 255, 255))):
            shapes[name], shapes[name + '_far'] = plain(v, f, a, size, rgb), plain(v, f, b, size, rgb)
            print(name, [len(shapes[name + t]['f']) for t in ('', '_far')])
        write(OUT, shapes, 'Chronoglobe, CC BY-SA 4.0')
        print(os.path.getsize(OUT) / 1e6, 'MB')
