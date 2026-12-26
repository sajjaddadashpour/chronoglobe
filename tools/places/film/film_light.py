"""Give any glTF model film light: Cycles works out the light, and pictures on the model store it.

A group stores "film" (finished colour, for things seen close: 3 to 8 mm a pixel, drawn unlit) or
"light" (only the light, for big walls and floors: 30 to 100 mm a pixel is enough, under a sharp repeating surface).

    blender -b --factory-startup --python film_light.py -- job.json [--only sunset-walls,...] [--layout] [--samples 8]

The job file is described in docs/film-light.md. Results go to the job's "out" folder:
model.glb (only the lit groups, one mesh each), full/ and phone/ <light>-<group>.webp, <light>-sky.webp and film.json (what the viewer needs).
Plan axes as Blender imports glTF: x east, y north, z up. A piece that is already there is kept, so a stopped run carries on; --only does one again.
"""
import argparse
import fnmatch
import json
import math
import os
import random
import sys
import time

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import surfaces  # noqa: E402
from bake_part import charts  # noqa: E402
from denoise import denoise  # noqa: E402
from images import fit, reached, read, save, spread, write  # noqa: E402

A = argparse.ArgumentParser()
A.add_argument('job'); A.add_argument('--only', default=''); A.add_argument('--samples', type=int, default=0); A.add_argument('--layout', action='store_true')
O = A.parse_args(sys.argv[sys.argv.index('--') + 1:])
J = json.load(open(O.job, encoding='utf-8'))
HERE = os.path.dirname(os.path.abspath(O.job))
OUT = os.path.join(HERE, J['out'])
os.makedirs(os.path.join(OUT, 'raw'), exist_ok=True)
START = time.time()


def fits(name, patterns):
    return any(fnmatch.fnmatchcase(name, p) for p in patterns)


def say(*a):
    print('FILM', *a, flush=True)


bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
for m in [J['model']] if isinstance(J['model'], str) else J['model']:
    bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, m))

# every object gets its own mesh in place, so that groups can be joined
bpy.context.view_layer.update()
bpy.data.batch_remove([o for o in bpy.data.objects if o.type == 'MESH' and fits(o.name, J.get('without', []))])
say('loaded', round(time.time() - START), 's')
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
place = {o: o.matrix_world.copy() for o in meshes}
for o, w in place.items():
    o.data = o.data.copy()
    o.data.transform(w)
    if w.determinant() < 0:
        o.data.flip_normals()
    o.parent = None
    o.matrix_world.identity()
bpy.data.batch_remove([o for o in bpy.data.objects if o.type == 'EMPTY'])
say(len(meshes), 'objects give light and shade,', sum(len(o.data.polygons) for o in meshes), 'faces')

# surfaces: named in the job, or the model's own colour; a material with a picture stays as it is
made = {}


def surface(m):
    if m is None:
        return surfaces.plain('none', (.5, .47, .42))
    want = next((v for k, v in J.get('surfaces', {}).items() if fnmatch.fnmatchcase(m.name, k)), None)
    if want:
        if want not in made:
            made[want] = getattr(surfaces, want)()
        return made[want]
    if any(n.type == 'TEX_IMAGE' for n in m.node_tree.nodes):
        return m
    b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    return surfaces.plain(m.name, tuple(b.inputs['Base Color'].default_value) if b else (.5, .47, .42))


new = {}
for o in meshes:
    if not o.material_slots:
        o.data.materials.append(None)
    for s in o.material_slots:
        k = s.material.name if s.material else ''
        if k not in new:
            b = next((n for n in s.material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if s.material else None
            colour = list(b.inputs['Base Color'].default_value) if b else [.5, .47, .42, 1]
            new[k] = surface(s.material).copy()
            new[k]['was'], new[k]['colour'] = k or 'none', colour
        s.material = new[k]

# small flames: each becomes a lamp and its own shape goes, so that it does not shade itself (from the Amarna work)
if J.get('lamps'):
    q = J['lamps']
    flames = [o for o in meshes if fits(o.name, q['objects'])]
    for i, o in enumerate(flames):
        v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v)
        lamp = bpy.data.objects.new(f'lamp{i}', bpy.data.lights.new(f'lamp{i}', 'POINT')); S.collection.objects.link(lamp)
        lamp.location = v.reshape(-1, 3).mean(0).tolist()
        lamp.data.energy, lamp.data.color, lamp.data.shadow_soft_size = q['power'], q['colour'], q.get('radius', .03)
    meshes = [o for o in meshes if o not in flames]
    bpy.data.batch_remove(flames)
    say(len(flames), 'lamps')


WAYS = [Vector((math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z)) for z, a in ((.95, 0), (.6, .4), (.6, 2.5), (.6, 4.6), (.25, 1.4), (.25, 3.5), (.25, 5.6))]


def shut_in(tree, p, turn):
    """From this spot, does all but one way out meet the back of a face first?"""
    free = 0
    for w in WAYS:
        way = turn @ w
        _, m, _, _ = tree.ray_cast(p, way)
        if m is None or way.dot(m) <= 0:
            free += 1
            if free > 1:
                return False
    return True


def buried(o, tree):
    """Faces inside other solid parts, which nobody can see. One spot that looks out is enough to keep a face."""
    me, gone = o.data, []
    for f in me.polygons:
        n, c = f.normal, f.center
        turn = n.to_track_quat('Z', 'Y')
        if not shut_in(tree, c + n * .004, turn):
            continue
        vs = [me.vertices[i].co for i in f.vertices]
        n_ = min(24, max(3, math.ceil(max((p - q).length for p in vs for q in vs) / .15)))       # a spot at least every 15 cm, close to the edges too: a strip can show between hidden corners
        spots = ((c.lerp(vs[0].lerp(vs[i], u).lerp(vs[0].lerp(vs[i + 1], u), w), .985)) for i in range(1, len(vs) - 1) for u in (k / n_ for k in range(n_ + 1)) for w in (k / n_ for k in range(n_ + 1)))
        if all(shut_in(tree, p + n * .004, turn) for p in spots):
            gone.append(f.index)
    return gone


def solid(near):
    """All shapes near the lit ones as one body for rays."""
    v, f, base = [], [], 0
    for o in near:
        n = len(o.data.vertices)
        co = np.empty(n * 3, np.float32); o.data.vertices.foreach_get('co', co)
        v += co.reshape(-1, 3).tolist()
        f += [[i + base for i in p.vertices] for p in o.data.polygons]
        base += n
    return BVHTree.FromPolygons(v, f)


def unroll(o, name):
    """A picture place for an upright round shaft: one sheet, in metres."""
    me = o.data
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    mid = (co.min(0) + co.max(0)) / 2
    ang, r = np.arctan2(co[:, 1] - mid[1], co[:, 0] - mid[0]), float(np.hypot(co[:, 0] - mid[0], co[:, 1] - mid[1]).max())
    if not me.uv_layers:       # the model's own places come first, the light's second
        me.uv_layers.new(name='UVMap')
    layer = me.uv_layers.new(name=name)
    for f in me.polygons:
        a0 = ang[f.vertices[0]]
        for l, v in zip(f.loop_indices, f.vertices):
            layer.data[l].uv = (r * (a0 + (ang[v] - a0 + math.pi) % (2 * math.pi) - math.pi), co[v, 2])


# groups: one mesh and one picture each
bpy.context.view_layer.update()
lit_ones = [o for o in meshes if any(fits(o.name, g['objects']) and g.get('store') == 'light' for g in J['groups'])]
if lit_ones and not J.get('keep_buried'):
    lo, hi = (np.array([[f(c[i] for c in o.bound_box) for i in range(3)] for o in lit_ones]) for f in (min, max))
    lo, hi = lo.min(0) - 1, hi.max(0) + 1
    tree = solid([o for o in meshes if all(min(c[i] for c in o.bound_box) < hi[i] and max(c[i] for c in o.bound_box) > lo[i] for i in range(3))])
    lost = {o: buried(o, tree) for o in lit_ones}
    for o, gone in lost.items():
        if gone:
            b = bmesh.new(); b.from_mesh(o.data); b.faces.ensure_lookup_table()
            bmesh.ops.delete(b, geom=[b.faces[i] for i in gone], context='FACES'); b.to_mesh(o.data); b.free()
    say('removed', sum(map(len, lost.values())), 'buried faces', round(time.time() - START), 's')
    meshes = [o for o in meshes if len(o.data.polygons)]
# flat neighbours become one face, so that the light runs on across a wall without a seam (from the Amarna work)
if J.get('join') or J.get('trim'):      # "trim" is the older word for it; hidden faces are removed further down in any case
    joined = 0
    for o in meshes:
        if len(o.data.polygons) < 3000 and any(fits(o.name, g['objects']) for g in J['groups']):
            b = bmesh.new(); b.from_mesh(o.data); before = len(b.faces)
            bmesh.ops.remove_doubles(b, verts=b.verts[:], dist=.0005)
            bmesh.ops.dissolve_limit(b, angle_limit=math.radians(.5), verts=b.verts[:], edges=b.edges[:], delimit={'MATERIAL', 'UV', 'NORMAL'})
            joined += before - len(b.faces); b.to_mesh(o.data); b.free()
    say('joined', joined, 'flat neighbours')
targets = []
for g in J['groups']:
    mine = [o for o in meshes if fits(o.name, g['objects'])]
    if not mine:
        raise SystemExit('no object fits group ' + g['name'])
    meshes = [o for o in meshes if o not in mine]
    foot = min(min(c[2] for c in o.bound_box) for o in mine)
    for o in mine:
        for name, value in (('stone_seed', random.Random(o.name).random()), ('stone_base', foot)):
            o.data.attributes.new(name, 'FLOAT', 'POINT').data.foreach_set('value', np.full(len(o.data.vertices), value, np.float32))
    for o in bpy.data.objects:
        o.select_set(o in mine)
    if g.get('unwrap') == 'round':
        for o in mine:
            unroll(o, 'film')
    count, o = len(mine), mine[0]
    bpy.context.view_layer.objects.active = o
    if count > 1:
        bpy.ops.object.join()
    o.name = g['name']
    faces = len(o.data.polygons)
    how = g.get('unwrap') or ('chunks' if faces > 20000 and g.get('store', 'film') == 'film' else 'flat')
    old = next((u.name for u in o.data.uv_layers if u.active_render and u.name != 'film'), None)
    if how == 'chunks':       # carved shapes: weld the split corners, then cut into a few large pieces
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.mesh.remove_doubles(threshold=.0004); bpy.ops.object.mode_set(mode='OBJECT')
    if how == 'own' and not old:
        raise SystemExit(f"group {g['name']} has no picture places of its own; choose another unwrap")
    if g.get('store') == 'light' and not old:       # the light always sits in the second set of picture places
        old = o.data.uv_layers.new(name='UVMap').name
    if how != 'round':
        o.data.uv_layers.new(name='film')
    o.data.uv_layers.active = o.data.uv_layers['film']
    if how == 'own':       # people and carvings that bring places of their own, without overlaps: the light uses the same (from the Teotihuacan work)
        spots = np.empty(len(o.data.loops) * 2, np.float32); o.data.uv_layers[old].data.foreach_get('uv', spots); o.data.uv_layers['film'].data.foreach_set('uv', spots)
    if how == 'chunks':
        if charts(o, 'film') > 600:       # many small separate parts, such as carved leaves: large pieces do not exist
            how = 'flat'
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    if how == 'flat':
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.0008, area_weight=0)
    elif how != 'own':
        bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale()
        bpy.ops.uv.pack_islands(margin=.0012, rotate=True, scale=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    if old:
        o.data.uv_layers[old].active_render = True
    o.data.calc_loop_triangles()
    uv = np.empty(len(o.data.loops) * 2, np.float32); o.data.uv_layers['film'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
    tri = np.empty(len(o.data.loop_triangles) * 3, np.int32); o.data.loop_triangles.foreach_get('loops', tri); tri = tri.reshape(-1, 3)
    a, b, c = (uv[tri[:, i]] for i in range(3))
    used = float(np.abs((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])).sum() / 2)
    area = sum(p.area for p in o.data.polygons)
    size = g.get('size', 2048)
    mm = 1000 * math.sqrt(area / max(used, 1e-6)) / size
    say(g['name'], count, 'objects,', faces, 'faces,', how + ',', f'{area:.0f} m2, {used:.0%} of the picture used, {mm:.1f} mm a pixel at {size}')
    targets.append((g, o, dict(faces=faces, area=round(area, 1), used=round(used, 3), mm=round(mm, 1))))

# the per-stone number replaces the per-object one, because each group is now one object
for m in set(new.values()):
    for nd in [q for q in m.node_tree.nodes if q.type == 'OBJECT_INFO']:
        an = m.node_tree.nodes.new('ShaderNodeAttribute'); an.attribute_name = 'stone_seed'
        for l in list(nd.outputs['Random'].links):
            m.node_tree.links.new(an.outputs['Fac'], l.to_socket)
say('layout done', round(time.time() - START), 's')
if O.layout:       # layout.glb shows what is left after the hidden faces went, to look for holes
    for o in bpy.data.objects:
        o.select_set(o in [q[1] for q in targets])
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'layout.glb'), use_selection=True, export_format='GLB', export_yup=True)
    sys.exit()

# light: a sky picture turned so that its own sun stands where the lamp stands, and the lamp
im = surfaces.image(J.get('sky', 'downloads/sky/aarfontein_pan_8k.exr'), False)
im.colorspace_settings.name = 'Linear Rec.709'
W, H = im.size
px = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(px)
sky_az = 180 - 360 * (np.unravel_index(px.reshape(H, W, 4)[:, :, :3].sum(-1).argmax(), (H, W))[1] + .5) / W
del px
wd = bpy.data.worlds.new('w'); S.world = wd
T = wd.node_tree; T.nodes.clear()
tc, mp, en, bg, wo = (T.nodes.new('ShaderNode' + k) for k in ('TexCoord', 'Mapping', 'TexEnvironment', 'Background', 'OutputWorld'))
en.image = im
for p, q in ((tc, mp), (mp, en), (en, bg), (bg, wo)):
    T.links.new(p.outputs[0], q.inputs[0])
L = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); S.collection.objects.link(L); L.data.angle = math.radians(.55)
C = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(C); S.camera = C
S.render.engine = 'CYCLES'
if J.get('device') != 'CPU':
    pr = bpy.context.preferences.addons['cycles'].preferences
    pr.compute_device_type = J.get('device', 'CUDA'); pr.get_devices()
    for dv in pr.devices:
        dv.use = dv.type == pr.compute_device_type
y = S.cycles
y.device = 'CPU' if J.get('device') == 'CPU' else 'GPU'; y.adaptive_threshold = .012; y.use_denoising = True; y.max_bounces = 6; y.diffuse_bounces = 4; y.glossy_bounces = 2; y.sample_clamp_indirect = 8
S.render.use_persistent_data = True
V = S.view_settings
V.view_transform = 'AgX'; V.look = 'AgX - Medium High Contrast'; V.use_white_balance = True
S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGB'
B = S.render.bake
B.margin = 8; B.margin_type = 'EXTEND'; B.use_selected_to_active = False
B.use_pass_direct = B.use_pass_indirect = B.use_pass_diffuse = B.use_pass_emit = True
B.use_pass_glossy = B.use_pass_transmission = False


def sun_way(q):
    a, e = math.radians(q['azimuth']), math.radians(q['altitude'])
    return Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))


def set_light(q):
    mp.inputs['Rotation'].default_value[2] = math.radians(sky_az - q['azimuth'])
    bg.inputs[1].default_value = q.get('sky', 1.)
    L.rotation_euler = (-sun_way(q)).to_track_quat('-Z', 'Y').to_euler(); L.data.energy = q['sun']; L.data.color = q['colour']
    V.exposure = q['exposure']; V.white_balance_temperature = q.get('white', 6500); V.white_balance_tint = q.get('tint', 10)


only = [q for q in O.only.split(',') if q]
log = os.path.join(OUT, 'raw', 'times.json')
times = json.load(open(log)) if os.path.exists(log) else {}
top_log = os.path.join(OUT, 'raw', 'tops.json')
tops = json.load(open(top_log)) if os.path.exists(top_log) else {}
for light, q in J['lights'].items():
    set_light(q)
    for g, o, _ in targets:
        key, size = f"{light}-{g['name']}", g.get('size', 2048)
        path = os.path.join(OUT, 'raw', key + '.png')
        if (only and key not in only) or (not only and os.path.exists(path)):
            continue
        t0 = time.time()
        img = bpy.data.images.new(key, size, size, float_buffer=True)
        mats = {s.material for s in o.material_slots}
        for m in mats:
            n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.name = 'film_target'; n.image = img
            m.node_tree.nodes.active = n
        for x in bpy.data.objects:
            x.select_set(x is o)
        bpy.context.view_layer.objects.active = o
        store = g.get('store', 'film')
        y.samples = O.samples or g.get('samples') or J.get('samples', 64) * (8 if store == 'light' else 1)
        fine = g.get('noise', J.get('noise', .003 if store == 'light' else .012))
        y.adaptive_threshold, y.adaptive_min_samples = fine, 128 if fine < .01 else 0       # dim walls stopped too early and came out spotted (from the Teotihuacan work)
        if store == 'light':
            bumps = [(n.inputs['Strength'], n.inputs['Strength'].default_value) for m in mats for n in m.node_tree.nodes if n.type == 'BUMP']
            for s, _ in bumps:
                s.default_value = 0
            bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, use_clear=True)
            for s, v in bumps:
                s.default_value = v
        else:
            bpy.ops.object.bake(type='COMBINED', use_clear=True)
        px = np.empty(size * size * 4, np.float32); img.pixels.foreach_get(px)
        if (px.reshape(-1, 4)[:, :3].sum(1) > 0).mean() < .05:      # seen once on the gate: a bake that ends in seconds, nearly empty
            raise SystemExit(f'EMPTY {key}: run it again with --only {key}')
        if store == 'light':
            px = px.reshape(size, size, 4)
            good = reached(px[:, :, :3], px[:, :, 3] > 0)
            say(key, f'{(px[:, :, 3] > 0).mean():.0%} covered, {good.mean():.0%} reached by light')
            if g.get('unlit'):      # spots inside another part get no light; their black must not leak out along the join (from the Teotihuacan work). Bright places only: in a dark hall it paints patches and bright lines
                v = px[:, :, :3].max(2)
                shut = v < g['unlit'] * np.percentile(v[good], 99.5)
                for _ in range(2):
                    shut = np.logical_or.reduce([np.roll(shut, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1)])
                say(key, f'{(good & shut).mean():.1%} lies inside other parts')
                good &= ~shut
            px[:, :, :3] = spread(px[:, :, :3], good); px[:, :, 3] = 1       # no black between the pieces, or the denoiser smears it inwards
            px = denoise(px, size, os.path.join(OUT, 'raw')).ravel()
            # light over its brightest useful value, in sRGB steps; the viewer multiplies it back
            q3 = np.clip(px.reshape(size, size, 4)[::-1, :, :3], 0, None)
            top = float(np.percentile(q3.max(2)[q3.max(2) > 0], 99.5))
            q3 = np.sqrt(np.clip(q3 / top, 0, 1))      # the root keeps many steps for dark rooms; the viewer squares it
            q3 = np.where(q3 <= .0031308, q3 * 12.92, 1.055 * q3 ** (1 / 2.4) - .055).astype(np.float32)
            write(q3, path)
            tops[key] = round(top, 4)
            json.dump(tops, open(top_log, 'w'))
        else:
            img.save_render(path, scene=S)
        for m in mats:
            m.node_tree.nodes.remove(m.node_tree.nodes['film_target'])
        bpy.data.images.remove(img)
        times[key] = round(time.time() - t0)
        say('BAKED', key, size, times[key], 's')
        json.dump(times, open(log, 'w'))
    path = os.path.join(OUT, 'raw', light + '-sky.png')
    if not os.path.exists(path) or light + '-sky' in only:
        hidden = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render]
        for o in hidden:
            o.hide_render = True
        C.data.type = 'PANO'; C.data.panorama_type = 'EQUIRECTANGULAR'; C.location = (0, 0, 1.7); C.rotation_euler = (math.pi / 2, 0, -math.pi / 2)
        S.render.resolution_x, S.render.resolution_y = 3072, 1536
        y.samples = 8; V.exposure = q['exposure'] + q.get('sky_exposure', 0.)
        S.render.filepath = path
        bpy.ops.render.render(write_still=True)
        V.exposure = q['exposure']
        for o in hidden:
            o.hide_render = False

# pictures, the model, and the note for the viewer
for light in J['lights']:
    for g, *_ in targets:
        src = os.path.join(OUT, 'raw', f"{light}-{g['name']}.png")
        if os.path.exists(src):
            b, size = read(src), g.get('size', 2048)
            save(b, os.path.join(OUT, 'full', f"{light}-{g['name']}.webp"), 92)
            save(fit(b, g.get('phone', size // 2)), os.path.join(OUT, 'phone', f"{light}-{g['name']}.webp"), 90)
    save(read(os.path.join(OUT, 'raw', light + '-sky.png')), os.path.join(OUT, light + '-sky.webp'), 86)
for o in bpy.data.objects:
    o.select_set(False)
for g, o, _ in targets:
    o.select_set(True)
    lit = g.get('store') == 'light'
    keep = {'film'} | ({next(u.name for u in o.data.uv_layers if u.active_render)} if lit else set())
    for name in [u.name for u in o.data.uv_layers if u.name not in keep]:
        o.data.uv_layers.remove(o.data.uv_layers[name])
    for name in ('stone_seed', 'stone_base'):
        o.data.attributes.remove(o.data.attributes[name])
    if lit:        # keep the model's own surfaces by name, so that the viewer can lay its repeating pictures on them
        for s in o.material_slots:
            was, colour = s.material['was'], list(s.material['colour'])
            m = bpy.data.materials.get('~' + was) or bpy.data.materials.new('~' + was)
            b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
            b.inputs['Base Color'].default_value = colour; b.inputs['Roughness'].default_value = .9
            s.material = m
    else:
        o.data.materials.clear(); o.data.materials.append(bpy.data.materials.new(g['name']))
        o.data.polygons.foreach_set('material_index', np.zeros(len(o.data.polygons), np.int32))
glb = os.path.join(OUT, 'model.glb')
bpy.ops.export_scene.gltf(filepath=glb, use_selection=True, export_format='GLB', export_yup=True, export_animations=False)


def mb(*p):
    p = os.path.join(OUT, *p)
    return round(os.path.getsize(p) / 1e6, 2) if os.path.exists(p) else None


def to_three(v):
    return [round(v.x, 4), round(v.z, 4), round(-v.y, 4)]


groups = {}
for g, _, i in targets:
    n, size = g['name'], g.get('size', 2048)
    groups[n] = dict(i, store=g.get('store', 'film'), top={l: tops.get(f'{l}-{n}') for l in J['lights']}, size=size, phone=g.get('phone', size // 2), mb={k: {l: mb(k, f'{l}-{n}.webp') for l in J['lights']} for k in ('full', 'phone')},
                     seconds={l: times.get(f'{l}-{n}') for l in J['lights']})
note = {'groups': groups, 'model_mb': mb('model.glb'), 'sources': J.get('sources', []),
        'lights': {k: dict(q, toSun=to_three(sun_way(q)), sky_mb=mb(k + '-sky.webp')) for k, q in J['lights'].items()}}
json.dump(note, open(os.path.join(OUT, 'film.json'), 'w'), indent=1)
say('DONE', round(time.time() - START), 's in all; model', note['model_mb'], 'MB')
