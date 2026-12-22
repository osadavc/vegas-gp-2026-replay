"""Render the model through the solved photo cameras: tools/bl blender/cars/alpine/shot.py -- <glb> <outdir> --cams a,b [--mode clay|studio|night] [--livery f] [--helmet f] [--open] [--width 1600]"""
import json, math, os, sys
import bpy
from mathutils import Matrix, Vector
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', '..', 'lib', 'f1base')); import render as R
a = sys.argv[sys.argv.index('--')+1:]; opt = lambda k, d=None: a[a.index('--'+k)+1] if '--'+k in a else d
C = json.load(open(os.path.join(H, '..', '..', '..', 'research', 'cars', 'alpine', 'measure', 'cams.json'))); mode = opt('mode', 'studio'); W = int(opt('width', 1600))
obs = R.load(a[0]); R.stage('studio' if mode == 'clay' else mode); R.swap_image('M_Livery', opt('livery')); R.swap_image('M_Helmet', opt('helmet'))
if mode == 'clay': R.clay()
if '--open' in a: R.open_flaps(obs)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 24; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .1 if mode != 'night' else .9
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92; os.makedirs(a[1], exist_ok=True)
for n in opt('cams').split(','):
    c = C[n]; b = c['blender']; d = bpy.data.cameras.new(n); o = bpy.data.objects.new(n, d); sc.collection.objects.link(o); sc.camera = o
    f, u = Vector(b['forward']).normalized(), Vector(b['up']).normalized(); x = f.cross(u); m = Matrix((x, u, -f)).transposed().to_4x4(); m.translation = Vector(b['location_m']); o.matrix_world = m
    d.sensor_fit = 'HORIZONTAL'; d.sensor_width = 36; d.lens = b['lens_mm_for_36mm_sensor']; d.clip_start = .1; d.clip_end = 1000
    sc.render.resolution_x = W; sc.render.resolution_y = round(W*c['size'][1]/c['size'][0]); sc.render.filepath = os.path.join(os.path.abspath(a[1]), f'{n}_{mode}.jpg'); bpy.ops.render.render(write_still=True); print('[shot]', sc.render.filepath, flush=True)
