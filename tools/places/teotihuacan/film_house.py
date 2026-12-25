"""Makes the house ready for film light: splits the built model into pieces that each get one light picture, and puts the wall pictures in.

    blender -b --factory-startup --python film_house.py -- WORK        writes WORK/house.glb, WORK/light.json and WORK/murals.json

light.json and murals.json are jobs for tools/places/film/film_light.py. Plan axes: x east, y north, z up, in metres.
"""
import json
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
PLACE = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'teotihuacan')
WORK = os.path.abspath(sys.argv[sys.argv.index('--') + 1])
os.makedirs(WORK, exist_ok=True)
F = .45  # the rooms' floor, as H.rooms in model.mjs


def sun(latitude, declination, hour, east):
    """Degrees from plan east towards plan north, and height, for a sun time; east is the true bearing of plan east."""
    la, de, h = math.radians(latitude), math.radians(declination), math.radians(15 * (hour - 12))
    up = math.asin(math.sin(la) * math.sin(de) + math.cos(la) * math.cos(de) * math.cos(h))
    bearing = math.degrees(math.atan2(-math.cos(de) * math.sin(h), math.sin(de) * math.cos(la) - math.cos(de) * math.sin(la) * math.cos(h)))
    return round((east - bearing) % 360, 1), round(math.degrees(up), 1)


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(PLACE, 'model-complete.glb'))
bpy.context.view_layer.update()
sheet = bpy.data.images.load(os.path.join(PLACE, 'relief-colour.webp'))
with open(os.path.join(PLACE, 'place.json'), encoding='utf-8') as fh:
    place = json.load(fh)

pieces = {}  # (group, material name) -> bmesh


def region(el, mat, c, n):
    """Which light picture a face belongs to, from the middle of the face and the way it looks; None leaves it out."""
    x, y, z = c
    if el == 'mural-portico2-3':
        return 'mountain'
    if el in ('ground', 'sun-pyramid'):
        return None
    if el == 'house-walls' and mat == 'ground' or mat == 'timber' and n[2] > .9 and (el == 'roofs' or z > 4.4):
        return None  # hidden slab and beam tops
    if el == 'neighbours':
        return 'unlit-near' if math.hypot(x - 5, y) < 110 else None
    if el == 'daily-life':
        return None if mat in ('maizeleaf', 'agaveleaf', 'nopalpad') else f'flame{round(x)}' if mat == 'flame' else 'things'
    if z < -.05 and n[2] < .5 or n[2] < -.9 and z < F + .01:
        return None  # under the floors
    if el == 'roofs' and (z > 3.7 or n[2] > .9):
        return 'tops'
    if el in ('temple', 'platform'):
        return 'tops' if z > 4.7 else 'temple'
    if x > 9.3 and y > 6.7:
        return 'murals'
    if x > 6.4 and y < -5.5:
        return 'patio9'
    return 'court'


for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    el, mat = o.name.split('|')[:2]
    w = o.matrix_world
    if el in ('neighbours', 'ground', 'sun-pyramid') and (el != 'neighbours' or math.hypot(w.translation.x - 5, w.translation.y) > 110):
        continue
    if mat in ('maizeleaf', 'agaveleaf', 'nopalpad'):
        continue
    src = bmesh.new()
    src.from_mesh(o.data)
    src.transform(w)
    uv = src.loops.layers.uv.active
    for f in src.faces:
        g = region(el, mat, f.calc_center_median(), f.normal)
        if not g:
            continue
        dst = pieces.setdefault((g, mat), bmesh.new())
        layer = dst.loops.layers.uv.active or dst.loops.layers.uv.new('UVMap')
        try:
            new = dst.faces.new([dst.verts.new(v.co) for v in f.verts])
        except ValueError:
            continue
        new.smooth = f.smooth
        if uv:
            for a, b in zip(new.loops, f.loops):
                a[layer].uv = b[uv].uv
    src.free()

bpy.data.batch_remove(list(bpy.data.objects))
# behind the water mountain only the strip beside the doorway, above its border, is ever seen
for v in pieces[('mountain', 'plainred')].verts:
    if abs(v.co.x - (15.8 - .014)) < .002 and v.co.z < F + .5:
        v.co.z = F + 1.6
    if abs(v.co.x - (15.8 - .014)) < .002 and v.co.y < 8:
        v.co.y = 10.8

near = bmesh.new()  # the ground round the house, for the light that bounces up from it
near.loops.layers.uv.new('UVMap')
for x0, x1, y0, y1 in ((-32, 43, -39, -20.7), (-32, 43, 21.6, 40), (-32, -13.9, -20.7, 21.6), (24.7, 43, -20.7, 21.6)):  # a ring: nothing under the house
    near.faces.new([near.verts.new(p) for p in ((x0, y0, -.31), (x1, y0, -.31), (x1, y1, -.31), (x0, y1, -.31))])
pieces[('ground', 'ground')] = near

# The photographs were taken in a dim room. As a paint colour they are too dark, so the paint is made lighter by one amount for every wall.
PAINT = 1.7
px = np.empty(len(sheet.pixels), np.float32)
sheet.pixels.foreach_get(px)
px = px.reshape(-1, 4)
lin = np.clip(np.where(px[:, :3] <= .04045, px[:, :3] / 12.92, ((px[:, :3] + .055) / 1.055) ** 2.4) * PAINT, 0, 1)
px[:, :3] = np.where(lin <= .0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - .055)
sheet.pixels.foreach_set(px.ravel())
sheet.update()
sheet.pack()
for m in bpy.data.materials:
    if m.name == 'plainred':
        s = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color']
        s.default_value = [min(1, c * PAINT) for c in s.default_value[:3]] + [1]

# the people: the light shapes made by people.py, each one standing where people.json puts it
skin = os.path.join(PLACE, 'people-colour.webp')
if os.path.exists(skin):
    with open(os.path.join(HERE, 'people.json'), encoding='utf-8') as fh:
        where = json.load(fh)['at']
    bpy.ops.import_scene.gltf(filepath=os.path.join(PLACE, 'people.glb'))
    bpy.context.view_layer.update()
    person = bpy.data.materials.new('person')
    person.use_nodes = True
    t = person.node_tree.nodes.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(skin)
    person.node_tree.links.new(t.outputs['Color'], next(n for n in person.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'])
    for o in [o for o in bpy.data.objects if o.type == 'MESH']:
        if o.name in where:
            x, y, z, turn = where[o.name]
            me = o.data.copy()
            me.transform(Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ o.matrix_world)
            me.materials.clear()
            me.materials.append(person)
            bpy.context.scene.collection.objects.link(bpy.data.objects.new(f'people-{o.name}|person', me))
        bpy.data.objects.remove(o)

for (g, mat), bm in pieces.items():
    me = bpy.data.meshes.new(f'{g}|{mat}')
    round_ = g == 'things' or mat == 'timber'  # turned and round shapes: weld the corners again, so that they are lit as smooth
    if round_:
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.0002)
    bm.normal_update()
    bm.to_mesh(me)
    if round_:
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(38))
    m = next(m for m in bpy.data.materials if m.name == mat)
    if mat == 'painted' and not any(n.type == 'TEX_IMAGE' for n in m.node_tree.nodes):
        t = m.node_tree.nodes.new('ShaderNodeTexImage')
        t.image = sheet
        b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        m.node_tree.links.new(t.outputs['Color'], b.inputs['Base Color'])
    me.materials.append(m)
    o = bpy.data.objects.new(me.name, me)
    bpy.context.scene.collection.objects.link(o)
bpy.ops.export_scene.gltf(filepath=os.path.join(WORK, 'house.glb'), export_format='GLB', export_yup=True, export_image_format='JPEG', export_jpeg_quality=92)

# Late June, half past three by the sun: it stands in the west-northwest and shines on the temple's front. An unverified choice, not evidence.
az, up = sun(place['frame']['origin']['lat'], 23.6, 15.5, 90 - place['frame']['plan_north_west_of_true_north_deg'])
light = {'azimuth': az, 'altitude': up, 'sun': 4.6, 'colour': [1, .87, .70], 'sky': .9, 'exposure': -.55, 'white': 6500, 'tint': 10}
plain = {'surfaces': {'ground': 'ground'}, 'samples': 64, 'trim': True, 'lamps': {'objects': ['flame*'], 'power': 22, 'colour': [1, .60, .28], 'radius': .05}, 'sources': ['Ground and sky: Poly Haven, CC0', 'Wall paintings: see photos/CREDITS.md', 'Shape: our own model']}
groups = [(n, s, p) for n, s, p in (('murals', 4096, 2048), ('court', 4096, 2048), ('temple', 2048, 1024), ('patio9', 2048, 1024), ('tops', 2048, 1024), ('things', 1024, 512), ('ground', 1024, 512))]
if os.path.exists(skin):
    groups.append(('people', 2048, 1024))
jobs = {
    'light': {'model': 'house.glb', 'out': 'light', **plain, 'groups': [{'name': n, 'objects': [n + '|*', n + '-*'], 'store': 'light', 'size': s, 'phone': p, **({'unwrap': 'own', 'unlit': 2e-4} if n == 'people' else {})} for n, s, p in groups], 'lights': {'afternoon': light}},
    'murals': {'model': 'house.glb', 'out': 'mountain', **plain, 'groups': [{'name': 'mountain', 'objects': ['mountain|*'], 'store': 'film', 'size': 2048, 'phone': 1536}], 'lights': {'afternoon': {**light, 'exposure': 3.5}}}}
for n, j in jobs.items():
    with open(os.path.join(WORK, n + '.json'), 'w', encoding='utf-8') as fh:
        json.dump(j, fh, indent=1)
print('SUN', az, up, 'PIECES', {f'{g}|{m}': len(b.faces) for (g, m), b in pieces.items()})
