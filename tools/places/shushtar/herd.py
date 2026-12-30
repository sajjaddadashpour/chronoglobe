"""Animals sculpted for Persepolis and Stonehenge, copied for Shushtar:  python3 tools/places/shushtar/herd.py   # writes public/places/shushtar/sculptures.glb"""
import json
import os
import struct
import subprocess
import tempfile

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'places')
TAKE = {'persepolis': ['horse', 'ram', 'duck', 'dove'], 'stonehenge': ['ox', 'dog']}


PACK = os.path.join(BASE, '..', '..', 'tools', 'places', 'pack.mjs')


def read(path):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['node', PACK, '--open', path, d + '/m.glb'], check=True)
        b = open(d + '/m.glb', 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    return json.loads(b[20:20 + n]), b[28 + n:]


def main():
    out, blob = None, bytearray()
    for place, names in TAKE.items():
        j, data = read(os.path.join(BASE, place, 'sculptures.glb'))
        if out is None:
            out = {k: v for k, v in j.items() if k not in ('meshes', 'accessors', 'bufferViews', 'buffers', 'nodes', 'scenes', 'scene')}
            out.update(meshes=[], accessors=[], bufferViews=[], nodes=[], scenes=[{'nodes': []}], scene=0)
        def view(i):
            v = dict(j['bufferViews'][i]); o = v.get('byteOffset', 0)
            while len(blob) % 4: blob.append(0)
            v['byteOffset'] = len(blob); blob.extend(data[o:o + v['byteLength']]); out['bufferViews'].append(v)
            return len(out['bufferViews']) - 1
        done = {}
        def accessor(i):
            a = dict(j['accessors'][i])
            if a['bufferView'] not in done: done[a['bufferView']] = view(a['bufferView'])
            a['bufferView'] = done[a['bufferView']]; out['accessors'].append(a)
            return len(out['accessors']) - 1
        for k, m in enumerate(j['meshes']):
            if m['name'].replace('_far', '') not in names: continue
            p = [dict(q, attributes={n: accessor(i) for n, i in q['attributes'].items()}, indices=accessor(q['indices'])) for q in m['primitives']]
            out['meshes'].append(dict(m, primitives=p))
            node = next((dict(n) for n in j.get('nodes', []) if n.get('mesh') == k), {'name': m['name']}); node['mesh'] = len(out['meshes']) - 1
            out['scenes'][0]['nodes'].append(len(out['nodes'])); out['nodes'].append(node)
    while len(blob) % 4: blob.append(0)
    out['buffers'] = [{'byteLength': len(blob)}]
    t = json.dumps(out, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
    b = struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(blob)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(blob), b'BIN\0') + bytes(blob)
    path = os.path.join(BASE, 'shushtar', 'sculptures.glb')
    open(path, 'wb').write(b)
    subprocess.run(['node', PACK, path], check=True)
    print([m['name'] for m in out['meshes']], os.path.getsize(path))


main()
