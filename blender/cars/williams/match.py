"""Render the car through the solved cameras of reference photos, same crop, for overlays and side by side comparison.
tools/bl blender/cars/williams/match.py -- <out dir> <key>[@x0,y0,x1,y1] ... [--width 1500] [--driver 55] [--lod 0] [--open] [--mode night|studio|clay]
Cameras: research/cars/williams/measure/cameras.json (solved by measure/solve.py and measure/tcam.py from parts of known size)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
import bpy
from mathutils import Matrix, Vector
from f1base import render as R
a = sys.argv[sys.argv.index('--')+1:]; opt = lambda k, d=None: a[a.index('--'+k)+1] if '--'+k in a else d
C = json.load(open(os.path.join(HERE, '..', '..', '..', 'research', 'cars', 'williams', 'measure', 'cameras.json'))); O = os.path.join(HERE, 'out'); wb = 3400
keys = [v for i, v in enumerate(a[1:], 1) if not v.startswith('--') and (not a[i-1].startswith('--') or a[i-1] == '--open')]; n = opt('driver', '55'); mode = opt('mode', 'studio'); w = float(opt('width', 1500))
obs = R.load(os.path.join(O, f"williams_lod{opt('lod', '0')}.glb")); sc = bpy.context.scene; R.stage('studio' if mode == 'clay' else mode); R.swap_image('M_Livery', os.path.join(O, f'williams_{n}_livery.webp')); R.swap_image('M_Helmet', os.path.join(O, f'williams_{n}_helmet.webp'))
if mode == 'clay': R.clay()
if '--open' in a: R.open_flaps(obs)
s = sc.render; s.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 24; s.resolution_percentage = 100; s.use_border = s.use_crop_to_border = True
for q in ('use_raytracing', 'use_shadows'):
    if hasattr(sc.eevee, q): setattr(sc.eevee, q, True)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Base Contrast' if mode == 'night' else 'AgX - Medium High Contrast'; sc.view_settings.exposure = 1.6 if mode == 'night' else .1
s.image_settings.file_format = 'JPEG'; s.image_settings.quality = 92; os.makedirs(a[0], exist_ok=True); d = lambda v: Vector((v[1], v[0], v[2]))
for k in keys:
    k, _, crop = k.partition('@'); c = C[k]
    for o in obs.values(): o.hide_render = o.name.startswith('tcam_housing') and k.endswith('_tcam')
    W, H = c['wh']; r, dn, f = (d(v).normalized() for v in c['R']); cam = bpy.data.cameras.new(k); co = bpy.data.objects.new(k, cam); sc.collection.objects.link(co); sc.camera = co
    m = Matrix((r, -dn, -f)).transposed().to_4x4(); m.translation = Vector((c['pos'][1]/1000, (c['pos'][0]-wb/2)/1000, c['pos'][2]/1000)); co.matrix_world = m; dist = m.translation.length
    cam.sensor_fit = 'HORIZONTAL'; cam.sensor_width = 36; cam.lens = c['f']/W*36; cam.clip_start = max(.05, dist-12); cam.clip_end = dist+80
    x0, y0, x1, y1 = [float(v) for v in (crop or f'0,0,{W},{H}').split(',')]; z = min(w/(x1-x0), 4.)
    s.border_min_x, s.border_max_x, s.border_min_y, s.border_max_y = x0/W, x1/W, 1-y1/H, 1-y0/H; s.resolution_x, s.resolution_y = int(round(W*z)), int(round(H*z))
    s.filepath = os.path.abspath(os.path.join(a[0], f'{k}.jpg')); bpy.ops.render.render(write_still=True); print('[match]', s.filepath, flush=True)
