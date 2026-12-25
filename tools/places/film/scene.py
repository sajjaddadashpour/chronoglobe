"""The east door of the Gate of All Lands with its two man-headed bulls: stone, light and camera, for Blender's Cycles.

x east (out of the gate), y plan north, z up from the pavement; metres.
    blender -b --factory-startup --python scene.py -- --light sunset --cam photo --size 1080x1900 --samples 128 --out out/a.png
"""
import argparse
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from surfaces import ground, image, limestone, plaster  # noqa: E402

ROOT = os.path.abspath(os.environ.get('FILM_WORK', 'film-work'))   # downloads, results and pictures; not part of the repository
A = argparse.ArgumentParser()
A.add_argument('--light', default='sunset'); A.add_argument('--cam', default='photo'); A.add_argument('--size', default='720x1270')
A.add_argument('--samples', type=int, default=96); A.add_argument('--out', default='out/scene.png'); A.add_argument('--bull', default='out/bull.npz')
A.add_argument('--exposure', type=float, default=None); A.add_argument('--save', default=''); A.add_argument('--jobs', default=''); A.add_argument('--bake', default='')
O = A.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
PED = 1.20                      # pedestal height, estimated by eye from photographs; no published measurement found yet
DW, DH, JT, JD = 3.825, 11.77, 1.62, 7.6   # door width and height, jamb width and depth (Schmidt 1953, via our model)

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
link = bpy.context.collection.objects.link


def raw(name, v, f, mats, smooth=False):
    m = bpy.data.meshes.new(name)
    f = np.asarray(f, np.int32)
    m.vertices.add(len(v)); m.vertices.foreach_set('co', np.asarray(v, np.float32).ravel())
    m.loops.add(f.size); m.loops.foreach_set('vertex_index', f.ravel())
    m.polygons.add(len(f)); m.polygons.foreach_set('loop_start', np.arange(0, f.size, f.shape[1], dtype=np.int32))
    m.update(calc_edges=True)
    if smooth:
        m.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
    m.materials.append(mats)
    o = bpy.data.objects.new(name, m)
    link(o)
    return o


rng = np.random.default_rng(7)
LAT = rng.random((64, 64, 64)).astype(np.float32)


def vnoise(p, scale, octaves=4, rough=.5):
    """Smooth random field, 0..1, at points p."""
    out, amp, tot = np.zeros(len(p), np.float32), 1., 0.
    for o in range(octaves):
        q = p * scale * 2 ** o + 17.3 * o
        i = np.floor(q).astype(np.int64)
        u = (q - i).astype(np.float32); u = u * u * (3 - 2 * u)
        i &= 63
        j = (i + 1) & 63
        g = lambda a, b, c: LAT[(i, j)[a][:, 0], (i, j)[b][:, 1], (i, j)[c][:, 2]]
        x0 = [[g(0, b, c) * (1 - u[:, 0]) + g(1, b, c) * u[:, 0] for c in (0, 1)] for b in (0, 1)]
        y0 = [x0[0][c] * (1 - u[:, 1]) + x0[1][c] * u[:, 1] for c in (0, 1)]
        out += amp * (y0[0] * (1 - u[:, 2]) + y0[1] * u[:, 2])
        tot += amp; amp *= rough
    return out / tot


def stone(name, lo, hi, mat, step=.014, chips=1.0):
    """A dressed stone with real, broken edges: the rounding of each edge grows where a chip has gone."""
    lo, hi = np.array(lo, float), np.array(hi, float)
    vs, fs, base = [], [], 0
    for ax in range(3):
        a, b = [k for k in range(3) if k != ax]
        na, nb = [min(700, max(2, int(math.ceil((hi[k] - lo[k]) / step)))) for k in (a, b)]
        ga, gb = np.meshgrid(np.linspace(lo[a], hi[a], na + 1), np.linspace(lo[b], hi[b], nb + 1), indexing='ij')
        i = np.arange((na + 1) * (nb + 1)).reshape(na + 1, nb + 1)
        q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
        for side in (0, 1):
            p = np.empty((ga.size, 3)); p[:, ax] = (lo, hi)[side][ax]; p[:, a] = ga.ravel(); p[:, b] = gb.ravel()
            flip = (side == 0) ^ (ax == 1)
            vs.append(p); fs.append((q[:, ::-1] if flip else q) + base); base += len(p)
    p = np.concatenate(vs)
    n = vnoise(p, 1.9, 5, .55)
    r = .006 + .010 * vnoise(p, 7., 3) + chips * (.16 * np.clip(n - .60, 0, 1) + .55 * np.clip(n - .68, 0, 1))
    r = np.minimum(r, .45 * (hi - lo).min())[:, None]
    q = np.clip(p, lo + r, hi - r)
    e = p - q
    p = q + r * e / np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9)
    wave = (vnoise(p, 1.1, 3) - .5) * .010 + (vnoise(p, 9., 3) - .5) * .004 - .030 * chips * np.clip(vnoise(p + 40, 2.3, 5, .6) - .66, 0, 1)
    d = e / np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9)
    return raw(name, p + d * wave[:, None], np.concatenate(fs), mat, True)


def weather(v, q, seed, times=5):
    """Time softens a carving unevenly: smooth it where the noise says so, and take small flakes off what sticks out."""
    v = v.astype(np.float32).copy()
    e = np.concatenate([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 3]], q[:, [3, 0]]])
    cnt = np.maximum(np.bincount(e[:, 0], minlength=len(v)), 1).astype(np.float32)
    p = v + seed
    soft = np.clip((vnoise(p, 2.2, 4) - .42) * 3.2, .05, 1)
    chip = np.clip((vnoise(p + 9, 6., 5, .6) - .615) * 9, 0, 1) * np.clip((vnoise(p, 1.1, 3) - .40) * 4, 0, 1)
    for k in range(times):
        m = np.stack([np.bincount(e[:, 0], v[e[:, 1], i], len(v)) for i in range(3)], 1).astype(np.float32) / cnt[:, None]
        v += (m - v) * np.minimum(.75 * soft + chip, .95)[:, None]
    for k in range(9):       # flakes: far more smoothing on the spot, so the relief there is gone
        m = np.stack([np.bincount(e[:, 0], v[e[:, 1], i], len(v)) for i in range(3)], 1).astype(np.float32) / cnt[:, None]
        v += (m - v) * (.95 * chip)[:, None]
    f = np.cross(v[q[:, 2]] - v[q[:, 0]], v[q[:, 3]] - v[q[:, 1]])
    n = np.stack([np.bincount(q.ravel(), np.repeat(f[:, i], 4), len(v)) for i in range(3)], 1)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    d = (vnoise(p, 2.6, 4) - .5) * .014 + (vnoise(p, 22., 3) - .5) * .0045 - .010 * chip * vnoise(p, 30., 3)
    return v + (n * d[:, None]).astype(np.float32)


def block(name, lo, hi, mat, bevel=.012, chip=True):
    """One dressed stone: slightly uneven, with worn edges."""
    lo, hi = np.array(lo, float), np.array(hi, float)
    v = np.array([[x, y, z] for x in (0, 1) for y in (0, 1) for z in (0, 1)], float) * (hi - lo) + lo
    f = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]
    o = raw(name, v, f, mat)
    b = o.modifiers.new('b', 'BEVEL'); b.width = bevel * rng.uniform(.7, 1.6); b.segments = 3
    for p in o.data.polygons:
        p.use_smooth = True
    o.modifiers.new('n', 'WEIGHTED_NORMAL')
    return o


def courses(name, x0, x1, y0, y1, z0, z1, mat, faces='x', rows=None, gap=.004):
    """A jamb of big stones; Persepolis masons laid them without mortar, joints tight as a line."""
    z = z0
    rows = rows or [2.3, 1.7, 2.1, 1.5, 1.9, 1.6]
    i = 0
    while z < z1 - .01:
        h = min(rows[i % len(rows)], z1 - z)
        if z1 - z - h < .6:
            h = z1 - z
        cutx = x1 - (2.6 if i % 2 else 3.7) - rng.uniform(-.3, .3)
        for a, b in ((x0, cutx), (cutx, x1)):
            j = rng.uniform(-.003, .003, 2)
            stone(f'{name}{i}', (a + gap / 2, y0 + j[0], z), (b - gap / 2 + j[1] * (b == x1), y1, z + h - gap), mat, .016, .55)
        z += h
        i += 1


STONE, WALLS, EARTH = limestone(), plaster(), ground()

# ---------- the door ----------
yf = DW / 2
for s in (-1, 1):
    a, b = sorted((s * yf, s * (yf + JT)))
    courses(f'jamb{s}', -JD, 0, a, b, PED, DH + .5, STONE)
    y = s * (yf + .50)     # the figure's own middle line
    stone(f'pedestal{s}', (-JD, *([yf - .32] if s > 0 else [-yf - JT - .12]), 0), (1.42, (yf + JT + .12) if s > 0 else -yf + .32, PED), STONE, .012, 1.1)
H0 = DH + .5
for i, (a, b) in enumerate(((-JD, -3.9), (-3.896, 0))):
    stone(f'lintel{i}', (a, -yf - JT, H0), (b, yf + JT, H0 + 1.75), STONE, .02, .6)
# cavetto cornice with rows of leaves over the lintel
t = np.linspace(0, 1, 26)
prof = [(.0, 1.75), (.07, 1.78), (.10, 1.84), (.07, 1.90), (.0, 1.93)] + [(.02 + .62 * (1 - math.cos(q * math.pi / 2)), 1.93 + 1.25 * math.sin(q * math.pi / 2)) for q in t] + [(.66, 3.20), (.66, 3.52), (0, 3.52)]
ys = np.linspace(-yf - JT - .3, yf + JT + .3, 900)
P = np.array(prof)
lob = .035 * np.abs(np.sin(np.pi * ys / .30)) ** .5
v = np.array([[p[0] + (lob[k] - .035 if 5 <= i < 31 else 0), y, H0 + p[1]] for k, y in enumerate(ys) for i, p in enumerate(P)])
n = len(P)
raw('cornice', v, [[k * n + i, (k + 1) * n + i, (k + 1) * n + i + 1, k * n + i + 1] for k in range(len(ys) - 1) for i in range(n - 1)], STONE, True)
block('cornice_top', (-1.2, -yf - JT - .3, H0 + 1.75), (0.001, yf + JT + .3, H0 + 3.52), STONE)

# ---------- walls, hall and floor ----------
o_ = 24.75 / 2 + 5.4
top = 18.7
for s in (-1, 1):
    a = yf + JT
    y = a
    k = 0
    while y < o_:          # stepped niches in the brick wall
        w = 1.35 if k % 2 == 0 else .75
        back = 0 if k % 2 == 0 else .55
        lo, hi = sorted((s * y, s * min(y + w, o_)))
        block(f'wall{s}{k}', (-JD + .8, lo, 0), (-1.1 - back, hi, top), WALLS, .03)
        y += w
        k += 1
    lo, hi = sorted((s * a, s * o_))
    block(f'wallback{s}', (-JD + .8, lo, 0), (-1.75, hi, top), WALLS, .03)
    lo, hi = sorted((s * 12.375, s * o_))
    block(f'side{s}', (-JD - 29, lo, 0), (-JD + 1, hi, top), WALLS, .03)
    lo, hi = sorted((s * yf, s * o_))
    block(f'west{s}', (-JD - 24.75 - 5.4, lo, 0), (-JD - 24.75, hi, top), WALLS, .03)
block('overdoor', (-JD + .8, -yf - JT, H0 + 1.75), (-1.2, yf + JT, top), WALLS, .03)
block('westover', (-JD - 24.75 - 5.4, -yf, DH), (-JD - 24.75, yf, top), WALLS, .03)
block('roof', (-JD - 29, -o_, 16.3), (-JD + .5, o_, 17.2), WALLS, .03)
# pavement of big slabs in front and through the gate, earth beyond
x = -JD - 30
row = 0
while x < 9.0:
    w = rng.uniform(1.1, 1.7)
    y = -7 - rng.uniform(0, 1.4)
    lim = 7
    if x < 1.5:
        y, lim = -yf + .3 - 0, yf - .3
        if x < -JD:
            y, lim = -6, 6
    while y < lim:
        q = rng.uniform(1.1, 2.3)
        e = min(y + q, lim) if x < 1.5 else y + q
        dz = rng.uniform(-.008, .004)
        (stone('slab', (x, y, -.25), (x + w - .008, e - .008, dz), STONE, .02, .9) if x > -9 else block('slab', (x, y, -.25), (x + w - .008, e - .008, dz), STONE, .012))
        y = e
        if e >= lim:
            break
    x += w
    row += 1
N_ = 260
gx, gy = np.meshgrid(np.linspace(-60, 90, N_), np.linspace(-75, 75, N_), indexing='ij')
gz = -.10 + .05 * np.sin(gx * .7) * np.cos(gy * .53) + .04 * np.sin(gx * 1.9 + gy * 1.3)
gz = np.where((gx < 10) & (gx > -45) & (np.abs(gy) < 19), np.minimum(gz, -.06), gz)
i = np.arange(N_ * N_).reshape(N_, N_)
raw('earth', np.stack([gx, gy, gz], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), EARTH, True)

# ---------- the bulls ----------
d = np.load(os.path.join(ROOT, O.bull))
v, q = d['v'], d['q']
for s in (-1, 1):
    w = weather(v, q, 3.7 * s + 5)
    if s < 0:
        w[:, 1] *= -1
    ob = raw(f'bull{s}', w, q[:, ::-1] if s < 0 else q, STONE, True)
    ob.location = (0, s * (yf + .50), PED)

# ---------- light, camera, pictures ----------
LIGHTS = {  # plan azimuth and height of the sun, within what this latitude and the turn of the terrace allow; lamp; sky; exposure; white balance
    'sunset': (170, 8.0, 5.0, (1, .60, .30), 1.0, 1.65, 9600),
    'sunrise': (-13, 13.0, 7.5, (1, .63, .34), .42, -.25, 5600),
    'photo': (-20, 38.0, 7.0, (1, .90, .78), .7, -.5, 6000)}
CAMS = {  # place, target, lens on a 36 mm side, whether that side is the height
    'photo': ((13.6, -14.6, 1.75), (-.55, .55, 4.35), 74, True),
    'hero': ((15.5, -13.0, 1.65), (-.6, .3, 5.0), 40, False),
    'front': ((23, .3, 1.7), (0, 0, 6.6), 36, False),
    'face': ((8.6, -4.6, 1.75), (.35, 2.3, 4.85), 90, True),
    'wing': ((3.6, -4.4, 1.75), (-.7, 2.0, 3.7), 40, True)}
im = image('downloads/sky/aarfontein_pan_8k.exr', False)
im.colorspace_settings.name = 'Linear Rec.709'
W_, H_ = im.size
px = np.empty(W_ * H_ * 4, np.float32); im.pixels.foreach_get(px)
lum = px.reshape(H_, W_, 4)[:, :, :3].sum(-1)
_, c = np.unravel_index(lum.argmax(), lum.shape)
sky_az = 180 - 360 * (c + .5) / W_
del px, lum
wd = bpy.data.worlds.new('w'); S.world = wd
T = wd.node_tree; T.nodes.clear()
tc = T.nodes.new('ShaderNodeTexCoord'); mp = T.nodes.new('ShaderNodeMapping'); en = T.nodes.new('ShaderNodeTexEnvironment'); bg = T.nodes.new('ShaderNodeBackground'); wo = T.nodes.new('ShaderNodeOutputWorld')
en.image = im
T.links.new(tc.outputs[0], mp.inputs[0]); T.links.new(mp.outputs[0], en.inputs[0]); T.links.new(en.outputs[0], bg.inputs[0]); T.links.new(bg.outputs[0], wo.inputs[0])
L = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); link(L); L.data.angle = math.radians(.55)
C = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); link(C); S.camera = C

S.render.engine = 'CYCLES'
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'CUDA'; pr.get_devices()
for dv in pr.devices:
    dv.use = dv.type == 'CUDA'
y = S.cycles
y.device = 'GPU'; y.adaptive_threshold = .012; y.use_denoising = True; y.max_bounces = 6; y.diffuse_bounces = 4; y.glossy_bounces = 2
y.sample_clamp_indirect = 8
S.render.use_persistent_data = True
V = S.view_settings
V.view_transform = 'AgX'; V.look = 'AgX - Medium High Contrast'; V.use_white_balance = True


def set_light(light):
    az, alt, power, colour, sky, ev, kelvin = LIGHTS[light]
    a, e = math.radians(az), math.radians(alt)
    sun = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
    mp.inputs['Rotation'].default_value[2] = math.radians(sky_az - az)
    bg.inputs[1].default_value = sky
    V.white_balance_tint = 22 if light == 'sunset' else 10
    L.rotation_euler = (-sun).to_track_quat('-Z', 'Y').to_euler(); L.data.energy = power; L.data.color = colour
    V.exposure = ev if O.exposure is None else O.exposure
    V.white_balance_temperature = kelvin


def panorama(out):
    'The sky alone, as a full round picture.'
    hide = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render]
    for o in hide:
        o.hide_render = True
    C.data.type = 'PANO'; C.data.panorama_type = 'EQUIRECTANGULAR'; C.data.dof.use_dof = False
    C.location = (0, 0, 1.7); C.rotation_euler = (math.pi / 2, 0, -math.pi / 2)   # middle of the picture: +x
    S.render.resolution_x, S.render.resolution_y = 3072, 1536
    n, y.samples = y.samples, 8
    S.render.filepath = out
    bpy.ops.render.render(write_still=True)
    y.samples = n; C.data.type = 'PERSP'
    for o in hide:
        o.hide_render = False


def shoot(light, cam, size, samples, out):
    set_light(light)
    at, to, mm, tall = CAMS[cam]
    C.location = at; C.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()
    C.data.lens = mm; C.data.sensor_fit = 'VERTICAL' if tall else 'HORIZONTAL'; C.data.sensor_height = C.data.sensor_width = 36
    C.data.dof.use_dof = True; C.data.dof.aperture_fstop = 8; C.data.dof.focus_distance = (Vector((.9, 2.4, 4)) - Vector(at)).length
    S.render.resolution_x, S.render.resolution_y = map(int, size.split('x'))
    y.samples = samples
    S.render.filepath = os.path.join(ROOT, out)
    bpy.ops.render.render(write_still=True)
    print('DONE', out, flush=True)


if O.save:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, O.save), compress=True)
if O.bake:
    import bake_part
    bake_part.run(globals(), os.path.join(ROOT, O.bake), ['sunrise', 'sunset'], O.samples)
    sys.exit()
for job in (O.jobs.split(',') if O.jobs else [':'.join((O.light, O.cam, O.size, str(O.samples), O.out))]):
    l, k, z, n, out = job.split(':')
    shoot(l, k, z, int(n), out)