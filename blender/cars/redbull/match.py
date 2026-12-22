"""Render the car through the solved camera of a reference photo, same crop, for side by side comparison.
tools/bl blender/cars/redbull/match.py -- <photo key> <out.jpg> [--crop x0,y0,x1,y1 in photo pixels] [--width 1500] [--driver 3] [--lod 0] [--open] [--mode night|studio]
Cameras: research/cars/redbull/measure/cameras.json, rear34L_camera.json, baku_camera.json. Compose with compare.py."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
import bpy
from mathutils import Matrix, Vector
from f1base import render as R
a = sys.argv[sys.argv.index('--')+1:]; opt = lambda k, d=None: a[a.index('--'+k)+1] if '--'+k in a else d
M = os.path.join(HERE, '..', '..', '..', 'research', 'cars', 'redbull', 'measure'); C = json.load(open(os.path.join(M, 'cameras.json')))
for k, f in (('rear34L', 'rear34L_camera.json'), ('baku', 'baku_camera.json')): C[k] = json.load(open(os.path.join(M, f)))
c = C[a[0]]; O = os.path.join(HERE, 'out'); wb = json.load(open(os.path.join(O, 'redbull.json')))['wheelbase']*1000; W, H = c['wh']; n = opt('driver', '3'); mode = opt('mode', 'night')
obs = R.load(os.path.join(O, f"redbull_lod{opt('lod', '0')}.glb")); sc = bpy.context.scene; R.stage(mode); R.swap_image('M_Livery', os.path.join(O, f'redbull_{n}_livery.webp')); R.swap_image('M_Helmet', os.path.join(O, f'redbull_{n}_helmet.webp'))
if '--open' in a: R.open_flaps(obs)
st = c.get('steer_deg', 0)
for o in list(obs.values()):
    if o.name[:8] in ('wheel_FL', 'wheel_FR') or o.name[:9] in ('corner_FL', 'corner_FR') or o.name[:10] in ('upright_FL', 'upright_FR'):
        if o.parent and o.parent.name[:8] in ('wheel_FL', 'wheel_FR'): continue
        p = o.matrix_world.translation.copy(); o.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(math.radians(-st), 4, 'Z') @ Matrix.Translation(-p) @ o.matrix_world
d = lambda v: Vector((v[1], v[0], v[2])); r, dn, f = (d(v).normalized() for v in c['R']); cam = bpy.data.cameras.new('match'); co = bpy.data.objects.new('match', cam); sc.collection.objects.link(co); sc.camera = co
m = Matrix((r, -dn, -f)).transposed().to_4x4(); m.translation = Vector((c['pos'][1]/1000, (c['pos'][0]-wb/2)/1000, c['pos'][2]/1000)); co.matrix_world = m; dist = m.translation.length
cam.sensor_fit = 'HORIZONTAL'; cam.sensor_width = 36; cam.lens = c['f']/W*36; cam.clip_start = max(.05, dist-12); cam.clip_end = dist+80
x0, y0, x1, y1 = [float(v) for v in opt('crop', f'0,0,{W},{H}').split(',')]; k = float(opt('width', 1500))/(x1-x0); s = sc.render
s.resolution_x, s.resolution_y = W, H; s.resolution_percentage = 100; s.use_border = s.use_crop_to_border = True; s.border_min_x, s.border_max_x, s.border_min_y, s.border_max_y = x0/W, x1/W, 1-y1/H, 1-y0/H
z = min(k, 4.); s.resolution_x, s.resolution_y = int(round(W*z)), int(round(H*z)); s.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 32
for q in ('use_raytracing', 'use_shadows'):
    if hasattr(sc.eevee, q): setattr(sc.eevee, q, True)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Base Contrast' if mode == 'night' else 'AgX - Medium High Contrast'; sc.view_settings.exposure = float(opt('exposure', 1.6 if mode == 'night' else .1))
s.image_settings.file_format = 'JPEG'; s.image_settings.quality = 92; s.filepath = os.path.abspath(a[1]); bpy.ops.render.render(write_still=True); print('[match]', a[0], s.filepath, flush=True)
