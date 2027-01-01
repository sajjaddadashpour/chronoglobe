"""Two bronze emperors for the age of Aelia: one standing, one on horseback. Writes them into sculptures.glb beside the animals.

    python3 tools/places/one-hill/emperors.py

What is known. A traveller saw two statues of Hadrian on the hill in 333, Jerome knew a rider, and the base of a statue of Antoninus Pius is built into the
southern wall. Emperors of this century wear short curls and a beard, and a soldier's cloak over the tunic when they ride. What is ours: pose, dress, size.
"""
import json
import os
import struct
import subprocess
import sys
import tempfile

import numpy as np
import fast_simplification

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..')]
import ashes_people as Q  # noqa: E402
from body import onto  # noqa: E402
from sculpt import write  # noqa: E402

A, P0, H, N = Q.A, Q.P0, Q.H, Q.N
RAISED = {'L': ((.02, .12, -.25), (.14, .20, 1.02)), 'R': ((.10, -.20, -.10), (.34, -.30, 1.50))}
REINS = {'L': ((.02, .09, -.26), (.30, .07, 1.06)), 'R': ((.10, -.20, -.08), (.38, -.26, 1.46))}
BASE = dict(Q.SOLDIER, age=.45, build=(.45, .05), skin=N.middle('male'), tall=1.74, tunic=(150, 120, 80), beard=.9, hair=(90, 70, 50), nod=.02, palm={'L': (1, 0, .1), 'R': (.5, .1, -1)}, grip={'L': .6, 'R': .15},
            face=Q.face(head__oval=.4, nose__hump_decr=.2, cheek__bones_incr=.3))
WHO = {'emperor': dict(BASE, seed=441, arms=RAISED, armed=True, wrap=((120, 90, 60), .34, False)), 'rider': dict(BASE, seed=443, arms=REINS, wrap=((120, 90, 60), .47, False), long=.80)}


KEEP = dict(head=6500, body=1800, top=2400, wrap=3600, hands=1500, gear=1600, belt=400, eyes=200)  # everyone fetches these, also visitors of older ages
OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'one-hill', 'sculptures.glb')
PACK = os.path.join(HERE, '..', 'pack.mjs')
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def mesh(p):
    a, t = (p['surf'][0], p['surf'][1]) if 'surf' in p else (p['v'], p.get('t'))
    return np.asarray(a, float), np.asarray(t)


def normals(v, t):
    n = np.zeros_like(v)
    f = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    for k in range(3):
        np.add.at(n, t[:, k], f)
    return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]


def curls(v, n):
    """Short thick curls on the skull and along the jaw, as bronze casters modelled them: small domes in rows, with a hollow in each."""
    c, top = np.array([.02, 0]), v[:, 2].max()
    d, z = np.arctan2(v[:, 1], v[:, 0] - c[0]), top - v[:, 2]
    scalp = step(.075, .060, z + .060 * (np.cos(d) - .75) * (np.abs(d) < 1.2)) + (np.abs(d) > 1.15) * step(.155, .135, z) * step(1.15, 1.35, np.abs(d))
    beard = step(.158, .172, z + .050 * step(.45, 1.15, np.abs(d))) * (np.abs(d) < 1.55) * step(.255, .235, z)
    u, w = d * 13, z * 105 + 1.3 * np.sin(d * 3)
    u = u + .5 * np.mod(np.floor(w), 2)
    r = np.hypot(np.mod(u, 1) - .5, np.mod(w, 1) - .5)
    bump = .0065 * (1 - step(.10, .52, r)) - .0032 * step(.20, .05, r)
    return v + n * (np.clip(scalp + beard, 0, 1) * (.007 + bump))[:, None]


def turned(v, at, M, w):
    return v + w[:, None] * ((v - at) @ M.T + at - v)


def sat(v, cloth=False):
    """From standing to sitting astride: thighs out and forward, the lower legs hanging."""
    out = v.copy()
    for s in (-1, 1):
        m = v[:, 1] * s > 0
        hip, knee = np.array([.02, s * .095, .92]), np.array([.02, s * .10, .49])
        thigh = np.array([.60, s * .47, -.66])
        T = onto(np.array([0, s * .01, -1.]), thigh)
        S = onto(np.array([0, 0, -1.]), np.array([-.10, s * .10, -1.]))
        p = v[m]
        wt = step(1.00, .80, p[:, 2]) * (step(.0, .11, np.abs(p[:, 1])) if cloth else 1)
        k2 = (knee - hip) @ T.T + hip
        up = turned(p, hip, T, wt)
        low = (p - knee) @ S.T + k2
        wl = step(.55, .43, p[:, 2])[:, None]
        out[m] = up * (1 - wl) + low * wl
    return out


def figure(name, sit):
    V, T, n = [], [], 0
    for p in Q.build(name, WHO[name]):
        v, t = mesh(p)
        k = p['name']
        if k == 'head':
            v = curls(v, normals(v, t))
        if len(t) > KEEP.get(k, 2000):
            a, f = fast_simplification.simplify(v.astype(np.float32), t.astype(np.int32), 1 - KEEP.get(k, 2000) / len(t))
            v, t = a.astype(float), f
        if sit and k in ('body', 'gear', 'top'):
            v = sat(v, k == 'top')
        V.append(v), T.append(t + n)
        n += len(v)
    return np.concatenate(V), np.concatenate(T)


def opened(path):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['node', PACK, '--open', path, d + '/m.glb'], check=True)
        b = open(d + '/m.glb', 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    return json.loads(b[20:20 + n]), b[28 + n:]


def read(j, data, name):
    """One shape out of an opened file: points in metres and triangles."""
    node = next(n for n in j['nodes'] if j['meshes'][n['mesh']]['name'] == name)
    q = j['meshes'][node['mesh']]['primitives'][0]
    def acc(i, kinds={5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}):
        a = j['accessors'][i]
        w = j['bufferViews'][a['bufferView']]
        k, c = kinds[a['componentType']], {'SCALAR': 1, 'VEC3': 3}[a['type']]
        o, s = w.get('byteOffset', 0) + a.get('byteOffset', 0), w.get('byteStride') or k().itemsize * c
        x = np.lib.stride_tricks.as_strided(np.frombuffer(data, k, offset=o, count=(s * (a['count'] - 1)) // k().itemsize + c), (a['count'], c), (s, k().itemsize)).astype(float)
        return np.maximum(x / {5122: 32767}.get(a['componentType'], 1), -1) if a.get('normalized') else x
    p = acc(q['attributes']['POSITION']) * np.array(node.get('scale', [1, 1, 1])) + np.array(node.get('translation', [0, 0, 0]))
    return np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1), acc(q['indices']).astype(int).reshape(-1, 3)


def bronze(v, t):
    """Green where rain stays, dark where it runs off."""
    n = normals(v, t)
    k = np.sin(v[:, 0] * 31 + 2 * np.sin(v[:, 1] * 17)) * np.sin(v[:, 2] * 9 + 3 * np.sin(v[:, 0] * 13 + v[:, 1] * 21))
    g = np.clip(.30 + .30 * k + .35 * np.clip(-n[:, 2], 0, 1) - .25 * np.abs(n[:, 0]), 0, .75)[:, None]
    rgb = np.array([255, 250, 240.]) * (1 - g) + np.array([120, 205, 180.]) * g
    return dict(v=v, n=n, f=t, rgb=rgb.astype(np.uint8), ao=np.clip(.80 + .2 * n[:, 2], .55, 1))


def less(v, t, k):
    a, f = fast_simplification.simplify(v.astype(np.float32), t.astype(np.int32), 1 - min(1, k / len(t)))
    return a.astype(float), f


def join(path, new):
    """Puts the shapes of the file `new` beside those already in `path`."""
    (j, data), (k, more) = opened(path), (lambda b: (lambda n: (json.loads(b[20:20 + n]), b[28 + n:]))(struct.unpack('<I', b[12:16])[0]))(open(new, 'rb').read())
    names = {m['name'] for m in k['meshes']}
    out, blob = {a: b for a, b in j.items() if a not in ('meshes', 'accessors', 'bufferViews', 'buffers', 'nodes', 'scenes', 'scene')}, bytearray()
    out.update(meshes=[], accessors=[], bufferViews=[], nodes=[], scenes=[{'nodes': []}], scene=0)
    for js, d in ((j, data), (k, more)):
        done = {}
        def view(i):
            if i not in done:
                w = dict(js['bufferViews'][i])
                o = w.get('byteOffset', 0)
                while len(blob) % 4:
                    blob.append(0)
                w['byteOffset'] = len(blob)
                blob.extend(d[o:o + w['byteLength']])
                out['bufferViews'].append(w)
                done[i] = len(out['bufferViews']) - 1
            return done[i]
        def accessor(i):
            out['accessors'].append(dict(js['accessors'][i], bufferView=view(js['accessors'][i]['bufferView'])))
            return len(out['accessors']) - 1
        for node in js['nodes']:
            m = js['meshes'][node['mesh']]
            if js is j and m['name'] in names:
                continue
            out['meshes'].append(dict(m, primitives=[dict(q, attributes={a: accessor(i) for a, i in q['attributes'].items()}, indices=accessor(q['indices'])) for q in m['primitives']]))
            out['nodes'].append(dict(node, mesh=len(out['meshes']) - 1))
            out['scenes'][0]['nodes'].append(len(out['nodes']) - 1)
    while len(blob) % 4:
        blob.append(0)
    out['buffers'] = [{'byteLength': len(blob)}]
    t = json.dumps(out, separators=(',', ':')).encode()
    t += b' ' * (-len(t) % 4)
    open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(blob)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(blob), b'BIN\0') + bytes(blob))
    subprocess.run(['node', PACK, path], check=True)


if __name__ == '__main__':
    Q.PEOPLE.update(WHO)
    done = {}
    v, t = figure('emperor', False)
    done['emperor'], done['emperor_far'] = bronze(v, t), bronze(*less(v, t, 1800))
    v, t = figure('rider', True)
    v = v + np.array([-.10, 0, .50])
    h, f = read(*opened(os.path.join(HERE, '..', '..', '..', 'public', 'places', 'persepolis', 'sculptures.glb')), 'horse')  # the horse sculpted in code for Persepolis
    left = v[(v[:, 1] > .0) & (v[:, 0] > .05) & (v[:, 2] > 1.45) & (v[:, 2] < 1.75)]
    hand = left[left[:, 0].argmax()]
    head = h[h[:, 0] > h[:, 0].max() - .10]
    mouth = head.mean(0)
    V, T, n = [h, v], [f, t + len(h)], len(h) + len(v)
    for s in (-1, 1):
        a = mouth + [-.02, s * .045, 0]
        P = np.stack([a + (hand - a) * q + np.array([0, s * .10 * np.sin(q * np.pi), -.10 * np.sin(q * np.pi)]) for q in np.linspace(0, 1, 14)])
        r = Q.C.rod(P, .008, (255, 255, 255), 6)
        V.append(r['v']), T.append(r['t'] + n)
        n += len(r['v'])
    v, t = np.concatenate(V), np.concatenate(T)
    print('horse', h.min(0), h.max(0), 'hand', hand, 'mouth', mouth, len(t))
    done['rider'], done['rider_far'] = bronze(v, t), bronze(*less(v, t, 2600))
    with tempfile.TemporaryDirectory() as d:
        write(d + '/new.glb', done, 'Chronoglobe, CC BY-SA 4.0')
        join(OUT, d + '/new.glb')
    print(os.path.getsize(OUT) / 1e6, 'MB')
