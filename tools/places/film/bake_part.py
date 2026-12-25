"""Phone version: light shapes that carry the film light in their pictures. Run by scene.py with --bake <folder>."""
import json
import math
import os

import bpy
import numpy as np


def rect_pack(rects, size, pad=6):
    """Shelf packing. rects: (width m, height m, weight). Returns texel scale and places (x, y, w, h, turned)."""
    def attempt(k):
        items = []
        for i, (w, h, g) in enumerate(rects):
            a, b = max(4, w * g * k), max(4, h * g * k)
            t = a < b
            items.append((i, max(a, b), min(a, b), t))
        items.sort(key=lambda q: -q[2])
        x = y = row = 0
        out = {}
        for i, w, h, t in items:
            if w + 2 * pad > size:
                return None
            if x + w + 2 * pad > size:
                x, y, row = 0, y + row, 0
            if y + h + 2 * pad > size:
                return None
            out[i] = (x + pad, y + pad, w, h, t)
            x += w + 2 * pad
            row = max(row, h + 2 * pad)
        return out
    lo, hi = 1., 5000.
    for _ in range(40):
        mid = (lo + hi) / 2
        if attempt(mid):
            lo = mid
        else:
            hi = mid
    return lo, attempt(lo)


def quads_object(name, quads, size, raw, mat):
    """quads: (4 corners counter-clockwise seen from outside, weight, cuts). One mesh with its own packed picture places."""
    R = [(np.linalg.norm(np.subtract(q[0][1], q[0][0])), np.linalg.norm(np.subtract(q[0][3], q[0][0])), q[1]) for q in quads]
    k, place = rect_pack(R, size)
    v, f, uv = [], [], []
    for i, (c, _, *_r) in enumerate(quads):
        c = np.array(c, float)
        x, y, w, h, t = place[i]
        base = len(v)
        v += list(c)
        f.append([base, base + 1, base + 2, base + 3])
        p = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
        if t:
            p = [(x + w, y), (x + w, y + h), (x, y + h), (x, y)]
        uv += [(a / size, b / size) for a, b in p]
    o = raw(name, np.array(v), np.array(f), mat)
    l = o.data.uv_layers.new(name='uv')
    l.data.foreach_set('uv', np.array(uv, np.float32).ravel())
    print(name, len(quads), 'faces,', round(1000 / k, 1), 'mm a texel at weight 1', flush=True)
    return o


def box_quads(lo, hi, weight, skip=''):
    x0, y0, z0 = lo; x1, y1, z1 = hi
    F = {'+x': [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], '-x': [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)],
         '+y': [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], '-y': [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
         '+z': [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], '-z': [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)]}
    return [(c, weight) for k, c in F.items() if k not in skip.split()]


def charts(o, layer=None):
    """Cut the shape into a few large pieces by the way its smoothed surface faces, so the picture is not wasted on crumbs."""
    m = o.data
    m.calc_loop_triangles()
    n, k = len(m.vertices), len(m.polygons)
    v = np.empty(n * 3, np.float32); m.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
    tot = np.empty(k, np.int32); m.polygons.foreach_get('loop_total', tot)
    if tot.max() > 3:
        import bmesh
        b = bmesh.new(); b.from_mesh(m); bmesh.ops.triangulate(b, faces=b.faces); b.to_mesh(m); b.free()
        k = len(m.polygons)
    f = np.empty(len(m.loops), np.int32); m.loops.foreach_get('vertex_index', f); f = f.reshape(-1, 3)
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    a, b = np.concatenate([e[:, 0], e[:, 1]]), np.concatenate([e[:, 1], e[:, 0]])
    cnt = np.maximum(np.bincount(a, minlength=n), 1)[:, None]
    s = v.astype(np.float64)
    for _ in range(30):
        s = .3 * s + .7 * np.stack([np.bincount(a, s[b, i], n) for i in range(3)], 1) / cnt
    N = np.cross(s[f[:, 1]] - s[f[:, 0]], s[f[:, 2]] - s[f[:, 0]])
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    D = np.array([[math.cos(q), math.sin(q), 0] for q in np.arange(8) * math.pi / 4] + [[0, 0, 1], [0, 0, -1]])
    # faces that share an edge
    key = np.sort(e, 1); key = key[:, 0].astype(np.int64) * n + key[:, 1]
    fid = np.tile(np.arange(k), 3)
    order = np.argsort(key, kind='stable'); key, fid = key[order], fid[order]
    same = np.nonzero(key[1:] == key[:-1])[0]
    p, q = np.concatenate([fid[same], fid[same + 1]]), np.concatenate([fid[same + 1], fid[same]])
    base = N @ D.T
    lab = base.argmax(1)

    def votes():
        return np.bincount(p * len(D) + lab[q], minlength=k * len(D)).reshape(k, len(D))

    def parts():
        c = np.arange(k)
        same_ = lab[p] == lab[q]
        P, Q = p[same_], q[same_]
        while True:
            c2 = c.copy(); np.minimum.at(c2, P, c[Q]); c2 = c2[c2]
            if (c2 == c).all():
                return c
            c = c2
    for _ in range(25):
        lab = (base + .55 * votes()).argmax(1)
    for _ in range(40):          # small pieces join a neighbour
        c = parts()
        size = np.bincount(c, minlength=k)[c]
        small = size < 220
        if not small.any():
            break
        w = np.zeros((k, len(D))); np.add.at(w, (c[p], lab[q]), (c[p] != c[q]) * 1.)
        w = w[c]; new = w.argmax(1)
        lab = np.where(small & (w.max(1) > 0), new, lab)
        if _ > 30:
            break
    c = parts()
    ids, c = np.unique(c, return_inverse=True)
    d = D[lab]
    up = np.where(np.abs(d[:, 2:3]) > .9, [[1., 0, 0]], [[0, 0, 1.]])
    U = np.cross(up, d); W = np.cross(d, U)
    pt = v[f]
    uv = np.stack([np.einsum('ijk,ik->ij', pt, U), np.einsum('ijk,ik->ij', pt, W)], -1)
    uv[..., 0] += (c * 12.)[:, None]
    l = m.uv_layers[layer] if layer else m.uv_layers.new(name='uv') if not m.uv_layers else m.uv_layers[0]
    l.data.foreach_set('uv', uv.astype(np.float32).ravel())
    print('pieces', len(ids), flush=True)
    return len(ids)


def run(env, out, lights, samples, big=4096, mid=2048):
    G = env
    S, raw, STONE = G['S'], G['raw'], G['STONE']
    yf, JT, JD, PED, DH, H0, o_, top = (G[k] for k in ('yf', 'JT', 'JD', 'PED', 'DH', 'H0', 'o_', 'top'))
    os.makedirs(out, exist_ok=True)
    high = [o for o in bpy.data.objects if o.type == 'MESH']
    bulls = {s: bpy.data.objects[f'bull{s}'] for s in (-1, 1)}
    rest = [o for o in high if o not in bulls.values()]
    # Blender bakes once for every source object, so the stones become one; each keeps the random number that places its veins
    dg = bpy.context.evaluated_depsgraph_get()
    seed = {i.object.original.name: (i.random_id & 0xFFFFFFFF) / 0xFFFFFFFF for i in dg.object_instances if not i.is_instance}
    for x in bpy.data.objects:
        x.select_set(x in rest)
    bpy.context.view_layer.objects.active = rest[0]
    bpy.ops.object.convert(target='MESH')
    for x in high:
        at = x.data.attributes.new('stone_seed', 'FLOAT', 'POINT')
        at.data.foreach_set('value', np.full(len(x.data.vertices), seed[x.name], np.float32))
    bpy.ops.object.join()
    rest = [bpy.context.view_layer.objects.active]
    nt = STONE.node_tree
    for nd in [q for q in nt.nodes if q.type == 'OBJECT_INFO']:
        an = nt.nodes.new('ShaderNodeAttribute'); an.attribute_name = 'stone_seed'
        for l in list(nd.outputs['Random'].links):
            nt.links.new(an.outputs['Fac'], l.to_socket)
    print('JOINED', len(seed), 'objects,', len(rest[0].data.vertices), 'points', flush=True)
    mats = {}

    def baker(name, size):
        m = bpy.data.materials.new('bake_' + name)
        n = m.node_tree.nodes.new('ShaderNodeTexImage')
        n.image = bpy.data.images.new(name, size, size, float_buffer=True)
        m.node_tree.nodes.active = n
        mats[name] = n.image
        return m
    targets = []
    # the bulls: a coarse mesh of the same shape, thinned, without what the wall hides
    d = np.load(os.path.join(G['ROOT'], 'out', 'low.npz'))
    for s in (-1, 1):
        v, q = d['v'].copy(), d['q']
        c = v[q].mean(1)
        keep = ~((c[:, 0] < -.03) & (c[:, 1] * (1 if s > 0 else 1) > -.48)) if s > 0 else ~((c[:, 0] < -.03) & (c[:, 1] > -.48))
        keep &= c[:, 2] > .004
        q = q[keep]
        u, i = np.unique(q, return_inverse=True)
        v, q = v[u], i.reshape(-1, 4)
        if s < 0:
            v[:, 1] *= -1
            q = q[:, ::-1]
        o = raw(f'low{s}', v, q, baker(f'bull{"L" if s < 0 else "R"}', big), True)
        o.location = bulls[s].location
        bpy.context.view_layer.objects.active = o
        for x in bpy.data.objects:
            x.select_set(x is o)
        md = o.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, 46000 / (2 * len(q)))
        bpy.ops.object.modifier_apply(modifier='d')
        charts(o)
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.select_all(action='SELECT')
        bpy.ops.uv.pack_islands(margin=.0015, rotate=True, scale=True)
        bpy.ops.object.mode_set(mode='OBJECT')
        print('bull', s, len(o.data.polygons), 'faces', flush=True)
        targets.append((o, [bulls[s]], .035, .07))
    # the doorway
    near_, far_ = [], []
    for s in (-1, 1):
        a, b = sorted((s * yf, s * (yf + JT)))
        near_ += box_quads((-JD, a, PED), (0, b, H0), 1, '-z +z -x ' + ('+y' if s > 0 else '-y'))
        a, b = ((yf - .32), (yf + JT + .12)) if s > 0 else ((-yf - JT - .12), (-yf + .32))
        near_ += box_quads((-JD, a, 0), (1.42, b, PED), 1.35, '-z -x')
    near_ += box_quads((-JD, -yf - JT, H0), (0, yf + JT, H0 + 1.75), .55, '+z -x -y +y')
    for s in (-1, 1):        # the outer sides, seen where the brick wall steps back
        away = '+x -x +z -z ' + ('-y' if s > 0 else '+y')
        lo_, hi_ = sorted((s * yf, s * (yf + JT)))
        near_ += box_quads((-1.9, lo_, 0), (0, hi_, H0), .8, away) + box_quads((-1.9, lo_, H0), (0, hi_, H0 + 1.75), .5, away)
        lo_, hi_ = sorted((s * yf, s * (yf + JT + .3)))
        near_ += box_quads((-1.2, lo_, H0 + 1.75), (0, hi_, H0 + 3.52), .4, away)
    near_ += [([(1.5, -7, 0), (9.6, -7, 0), (9.6, 7, 0), (1.5, 7, 0)], .8), ([(-JD, -yf + .3, 0), (1.5, -yf + .3, 0), (1.5, yf - .3, 0), (-JD, yf - .3, 0)], .8)]
    prof = [p for i, p in enumerate(G['prof']) if i < 5 or i % 5 == 0 or i > 30]
    yc = yf + JT + .3
    for p, q in zip(prof, prof[1:]):
        near_.append(([(p[0], -yc, H0 + p[1]), (p[0], yc, H0 + p[1]), (q[0], yc, H0 + q[1]), (q[0], -yc, H0 + q[1])], .45))
    for s in (-1, 1):
        y, k = yf + JT, 0
        while y < o_:
            w = 1.35 if k % 2 == 0 else .75
            y1 = min(y + w, o_)
            f = -1.1 - (0 if k % 2 == 0 else .55)
            a, b = sorted((s * y, s * y1))
            far_.append(([(f, a, 0), (f, b, 0), (f, b, top), (f, a, top)], 1.))
            if k % 2 == 0:
                for e in (a, b):
                    if abs(e) > yf + JT + .01:
                        n = [(-1.65, e, 0), (-1.1, e, 0), (-1.1, e, top), (-1.65, e, top)]
                        far_.append((n if e == a else [n[1], n[0], n[3], n[2]], 1.))
            y += w; k += 1
    far_.append(([(-1.2, -yf - JT, H0 + 1.75), (-1.2, yf + JT, H0 + 1.75), (-1.2, yf + JT, top), (-1.2, -yf - JT, top)], .6))
    far_ += [([(-26, -22, -.07), (44, -22, -.07), (44, 22, -.07), (-26, 22, -.07)], .75)]
    hx = -JD - 24.75
    far_ += [([(hx, -12.4, 0), (-JD, -12.4, 0), (-JD, 12.4, 0), (hx, 12.4, 0)], .3), ([(hx, -12.4, 0), (hx, -yf, 0), (hx, -yf, 16.3), (hx, -12.4, 16.3)][::1], .25), ([(hx, yf, 0), (hx, 12.4, 0), (hx, 12.4, 16.3), (hx, yf, 16.3)], .25),
             ([(hx, -yf, DH), (hx, yf, DH), (hx, yf, 16.3), (hx, -yf, 16.3)], .25)]
    targets.append((quads_object('door', near_, big, raw, baker('door', big)), rest, .12, .30))
    targets.append((quads_object('walls', far_, mid, raw, baker('walls', mid)), rest, .25, .60))
    low = [t[0] for t in targets]
    for o in low:
        o.hide_render = True
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_camera = False
    S.cycles.samples = samples
    b = S.render.bake
    b.use_selected_to_active = True; b.margin = 8; b.margin_type = 'EXTEND'
    b.use_pass_direct = b.use_pass_indirect = b.use_pass_diffuse = b.use_pass_emit = True
    b.use_pass_glossy = b.use_pass_transmission = False
    S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGB'
    layer = lambda o: o.data.uv_layers.active
    bpy.ops.object.select_all(action='DESELECT')
    if os.environ.get('LAYOUT'):
        for t in targets[:2]:
            q = np.empty(len(t[0].data.loops) * 2, np.float32); layer(t[0]).data.foreach_get('uv', q); q = q.reshape(-1, 3, 2)
            A = np.abs(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])).sum() / 2 if q.shape[-1] == 3 else np.abs((q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0])).sum() / 2
            print('LAYOUT', t[0].name, 'used', round(float(A), 3), 'range', q.min(), q.max(), flush=True)
        return
    # each run does the pieces named in ONLY, so a stopped run loses little; the places in the pictures must be the same every time
    import hashlib, time
    for t in targets:
        q = np.empty(len(t[0].data.loops) * 2, np.float32); layer(t[0]).data.foreach_get('uv', q)
        c = np.empty(len(t[0].data.vertices) * 3, np.float32); t[0].data.vertices.foreach_get('co', c)
        print('PLACES', t[0].name, hashlib.md5(q.round(5).tobytes() + c.round(4).tobytes()).hexdigest()[:10], flush=True)
    only = os.environ.get('ONLY', '').split()
    for light in lights:
        G['set_light'](light)
        for o, src, ext, dist in targets:
            name_ = o.data.materials[0].node_tree.nodes.active.image.name
            if only and f'{light}-{name_}' not in only:
                continue
            t0 = time.time()
            for x in bpy.data.objects:
                x.select_set(False)
            for x in src:
                x.select_set(True)
            o.hide_render = False
            o.select_set(True); bpy.context.view_layer.objects.active = o
            b.cage_extrusion = ext; b.max_ray_distance = dist + ext
            bpy.ops.object.bake(type='COMBINED', use_clear=True)
            o.hide_render = True
            img = o.data.materials[0].node_tree.nodes.active.image
            px = np.empty(img.size[0] * img.size[1] * 4, np.float32); img.pixels.foreach_get(px)
            if (px.reshape(-1, 4)[:, :3].sum(1) > 0).mean() < .1:      # seen once: a bake that ends in seconds and is almost empty
                raise SystemExit(f'EMPTY {light}-{img.name}: bake this piece again on its own')
            img.save_render(os.path.join(out, f'{light}-{img.name}.png'), scene=S)
            print('BAKED', light, img.name, round(time.time() - t0), 's', flush=True)
        # the sky, through the same film
        if not only or f'{light}-sky' in only:
            if light == 'sunset':      # a camera set for the shade would burn the sky white; hold it back as a graded photo does
                S.view_settings.exposure -= 1.5
            G['panorama'](os.path.join(out, f'{light}-sky.png'))
    if only and 'glb' not in only:
        return
    for o in bpy.data.objects:
        o.select_set(o in low)
    for o in low:
        o.hide_render = False
        m = bpy.data.materials.new(o.data.materials[0].name[5:])
        o.data.materials[0] = m
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'gate.glb'), use_selection=True, export_format='GLB', export_materials='EXPORT', export_normals=True, export_yup=True, export_animations=False)
    print('DONE bake', flush=True)
