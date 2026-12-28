"""Quick grey render of one or more meshes, to judge the sculpting."""
import sys

import bpy
import numpy as np
from mathutils import Vector

src, out, cam, look, lens, w, h = sys.argv[sys.argv.index('--') + 1:][:7]
bpy.ops.wm.read_factory_settings(use_empty=True)
d = np.load(src)
v, q = d['v'], d['q']
m = bpy.data.meshes.new('m')
m.vertices.add(len(v)); m.vertices.foreach_set('co', v.ravel())
m.loops.add(q.size); m.loops.foreach_set('vertex_index', q.ravel())
m.polygons.add(len(q)); m.polygons.foreach_set('loop_start', np.arange(0, q.size, q.shape[1], dtype=np.int32))
m.update(calc_edges=True)
m.polygons.foreach_set('use_smooth', np.ones(len(q), bool))
if m.validate():
    print('mesh was repaired')
o = bpy.data.objects.new('m', m); bpy.context.collection.objects.link(o)
mat = bpy.data.materials.new('c')
p = mat.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (.46, .43, .39, 1); p.inputs['Roughness'].default_value = .8
m.materials.append(mat)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0)); bpy.context.object.data.materials.append(mat)
vec = lambda s: Vector([float(x) for x in s.split(',')])
c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.collection.objects.link(c)
c.location = vec(cam); c.rotation_euler = (vec(look) - c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = float(lens)
s = bpy.context.scene; s.camera = c
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); bpy.context.collection.objects.link(sun)
sun.data.energy = 4; sun.data.angle = .02; sun.rotation_euler = Vector((-.6, float(look.split(',')[0]) * 0 - .62, -.5)).to_track_quat('-Z', 'Y').to_euler()
wd = bpy.data.worlds.new('w'); s.world = wd; wd.node_tree.nodes['Background'].inputs[0].default_value = (.5, .6, .75, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = .6
s.render.engine = 'CYCLES'
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'CUDA'; pr.get_devices()
for dv in pr.devices:
    dv.use = dv.type == 'CUDA'
s.cycles.device = 'CPU' if sys.argv[-1] == 'CPU' else 'GPU'; s.cycles.samples = 48; s.cycles.use_denoising = True
s.render.resolution_x, s.render.resolution_y = int(w), int(h)
s.view_settings.view_transform = 'AgX'
s.render.filepath = out
bpy.ops.render.render(write_still=True)


