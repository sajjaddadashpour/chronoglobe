"""Fewer triangles for the near figures of a place, without touching their pictures:  python3 tools/places/lighter.py <slug> 8200

Reads public/places/<slug>/people.glb, thins every shape that has more triangles than that (thin.mjs: at most 4 mm off) and writes the file again.
The far twins (<name>_far) stay as they are. Run it once after people.py; a second run with the same number changes nothing."""
import json
import os
import struct
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TYPES = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def main(slug, most):
    path = os.path.join(HERE, '..', '..', 'public', 'places', slug, 'people.glb')
    with open(path, 'rb') as fh:
        b = fh.read()
    size = struct.unpack('<I', b[12:16])[0]
    j, raw = json.loads(b[20:20 + size]), b[28 + size:]
    out, views = bytearray(), []

    def rows(a):
        v, t = j['bufferViews'][a['bufferView']], np.dtype(TYPES[a['componentType']])
        step, n = v.get('byteStride') or t.itemsize * WIDE[a['type']], a['count']
        at = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        return np.frombuffer(raw[at:at + step * n].ljust(step * n, b'\0'), np.uint8).reshape(n, step), t, WIDE[a['type']]

    def keep(data, old):
        out.extend(b'\0' * (-len(out) % 4))
        views.append({**{k: v for k, v in old.items() if k not in ('byteOffset', 'byteLength')}, 'byteOffset': len(out), 'byteLength': len(data)})
        out.extend(data)
        return len(views) - 1
    before = after = 0
    for m in j['meshes']:
        for p in m['primitives']:
            ia = j['accessors'][p['indices']]
            r, t, _ = rows(ia)
            tri = r[:, :t.itemsize].copy().view(t).ravel().astype(np.uint32)
            before += len(tri) // 3
            named = m.get('name') or next(n['name'] for n in j['nodes'] if n.get('mesh') is not None and j['meshes'][n['mesh']] is m)
            r, t, w = rows(j['accessors'][p['attributes']['POSITION']])
            if len(tri) // 3 > most and not named.endswith('_far'):
                pos = r[:, :t.itemsize * w].copy().view(t).astype(np.float32)
                node = next(n for n in j['nodes'] if n.get('mesh') is not None and j['meshes'][n['mesh']] is m)
                pos = pos / (np.iinfo(t).max if j['accessors'][p['attributes']['POSITION']].get('normalized') else 1) * np.array(node.get('scale', [1, 1, 1]), np.float32)
                with tempfile.TemporaryDirectory() as d:
                    pos.astype(np.float32).tofile(f'{d}/p')
                    tri.tofile(f'{d}/t')
                    subprocess.run(['node', os.path.join(HERE, 'thin.mjs'), f'{d}/p', f'{d}/t', str(most), f'{d}/o', '.004'], check=True, stdout=subprocess.DEVNULL)
                    tri = np.fromfile(f'{d}/o', np.uint32)
            after += len(tri) // 3
            used, tri = np.unique(tri, return_inverse=True)
            for a in p['attributes'].values():
                a = j['accessors'][a]
                data = rows(a)[0][used]
                a['bufferView'], a['count'] = keep(data.tobytes(), j['bufferViews'][a['bufferView']]), len(used)
                a.pop('byteOffset', None)
            t = np.uint16 if len(used) < 65536 else np.uint32
            ia.update(bufferView=keep(tri.ravel().astype(t).tobytes(), j['bufferViews'][ia['bufferView']]), count=int(tri.size), componentType=5123 if t is np.uint16 else 5125)
            ia.pop('byteOffset', None)
    out.extend(b'\0' * (-len(out) % 4))
    j['bufferViews'], j['buffers'] = views, [{'byteLength': len(out)}]
    head = json.dumps(j, separators=(',', ':')).encode()
    head += b' ' * (-len(head) % 4)
    with open(path, 'wb') as fh:
        fh.write(struct.pack('<4sIIII', b'glTF', 2, 28 + len(head) + len(out), len(head), 0x4E4F534A) + head + struct.pack('<II', len(out), 0x004E4942) + out)
    print(f'{before} triangles -> {after}, {len(b) / 1e6:.2f} -> {(28 + len(head) + len(out)) / 1e6:.2f} MB')


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]))
