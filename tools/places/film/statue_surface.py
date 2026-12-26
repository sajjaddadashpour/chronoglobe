"""Any sculpted statue as a light shape with two pictures: stone colour and carved detail, no light in them.

    blender -b --factory-startup --python statue_surface.py -- job.json [--layout]

The job: "fine" and "low" (.npz files from fine.mesh, for example 0.005 and 0.016 m), "out", "size", "triangles", "samples", "note", and "copies":
  name     group and material name
  at, turn where it stands (x east, y north, z up; metres) and how far it is turned (degrees)
  flip     true to mirror it left to right first
  seed     a number that places the wear, so that no two copies are alike
  hidden   boxes [low corner, high corner] in the statue's own axes, before turning; faces inside are left out because a wall covers them
  underside  true to keep the flat faces it stands on (left out otherwise); needed for anything seen from below, such as a capital
Writes model.glb, <name>-colour.webp, <name>-normal.png and note.json, as bake_part.store_surface describes.
"""
import json
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bake_part  # noqa: E402
from stonework import raw, weather  # noqa: E402

JOB = sys.argv[sys.argv.index('--') + 1]
J = json.load(open(JOB, encoding='utf-8'))
HERE = os.path.dirname(os.path.abspath(JOB))
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
from surfaces import limestone  # noqa: E402  (its material must be made after the scene is emptied)
STONE = limestone()
S.render.engine = 'CYCLES'
if J.get('device') == 'CPU':     # slower, but leaves the graphics card to others
    S.cycles.device = 'CPU'
else:
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = J.get('device', 'CUDA'); pr.get_devices()
    for dv in pr.devices:
        dv.use = dv.type == pr.compute_device_type
    S.cycles.device = 'GPU'
S.render.use_persistent_data = True
out = os.path.join(HERE, J['out'])
os.makedirs(out, exist_ok=True)
fine, low = (np.load(os.path.join(HERE, J[k])) for k in ('fine', 'low'))


def placed(v, q, c):
    v = v.copy()
    if c.get('flip'):
        v[:, 1] *= -1; q = q[:, ::-1]
    a = math.radians(c.get('turn', 0)); k, s = math.cos(a), math.sin(a)
    return np.stack([v[:, 0] * k - v[:, 1] * s, v[:, 0] * s + v[:, 1] * k, v[:, 2]], 1).astype(np.float32), q


targets = []
for c in J['copies']:
    v, q = placed(weather(fine['v'], fine['q'], c.get('seed', 5.)), fine['q'], c)
    big = raw(c['name'] + '_fine', v, q, STONE, True); big.location = c['at']
    v, q = low['v'], low['q']
    mid = v[q].mean(1)
    if c.get('flip'):
        mid = mid * (1, -1, 1)
    keep = (mid[:, 2] > .004) | bool(c.get('underside'))
    for lo, hi in c.get('hidden', []):
        keep &= ~((mid > lo) & (mid < hi)).all(1)
    q = q[keep]
    u, i = np.unique(q, return_inverse=True)
    v, q = placed(v[u], i.reshape(-1, 4), c)
    m = bpy.data.materials.new('bake_' + c['name'])
    n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.new(c['name'], J['size'], J['size'], float_buffer=True)
    m.node_tree.nodes.active = n
    o = raw(c['name'], v, q, m, True); o.location = c['at']
    for x in bpy.data.objects:
        x.select_set(x is o)
    bpy.context.view_layer.objects.active = o
    md = o.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, J['triangles'] / (2 * len(q)))
    bpy.ops.object.modifier_apply(modifier='d')
    bake_part.charts(o)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(margin=.0015, rotate=True, scale=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    o.hide_render = True
    targets.append((o, [big], .035, .07))
if '--layout' in sys.argv:      # only the shape and its layout, to check them before the long work
    bpy.ops.object.select_all(action='DESELECT')
    for o, *_ in targets:
        o.hide_render = False; o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'layout.glb'), use_selection=True, export_format='GLB')
    raise SystemExit(0)
b = S.render.bake
b.use_selected_to_active = True; b.margin = 8; b.margin_type = 'EXTEND'
bake_part.store_surface(S, targets, out, J.get('samples', 16))
p = os.path.join(out, 'note.json')
json.dump(dict(J.get('note', {}), groups=json.load(open(p))), open(p, 'w'), indent=1)
