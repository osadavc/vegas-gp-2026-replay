"""Render the car through the cameras fitted to real photos: tools/bl blender/cars/racingbulls/shot.py -- <glb> <outdir> --cams qa,t4 [--crop x0,y0,x1,y1] [--width 1500] [--mode clay|studio|night] [--livery f] [--open]"""
import json, math, os, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', '..', 'lib', 'f1base')); import render as R
a = sys.argv[sys.argv.index('--')+1:]; opt = lambda k, d=None: a[a.index('--'+k)+1] if '--'+k in a else d
C = json.load(open(os.path.join(H, '..', '..', '..', 'research', 'cars', 'racingbulls', 'cams.json'))); mode = opt('mode', 'studio'); W = int(opt('width', 1500)); crop = [float(v) for v in opt('crop', '').split(',') if v]
obs = R.load(a[0]); R.stage('studio' if mode == 'clay' else mode); R.swap_image('M_Livery', opt('livery')); R.swap_image('M_Helmet', opt('helmet'))
if mode == 'clay': R.clay()
if '--open' in a: R.open_flaps(obs)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 24; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = float(opt('exposure', .1 if mode != 'night' else 1.2))
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93; os.makedirs(a[1], exist_ok=True)
for n in opt('cams').split(','):
    p, (w, h) = np.array(C[n]['p'], float), C[n]['wh']; az, el, D, tx, tz, roll, lf, ty = p[:8]; cx = w/2 + (p[8]*1000 if len(p) > 8 else 0); cy = h/2 + (p[9]*1000 if len(p) > 9 else 0); f = math.exp(lf)
    tgt = np.array([tx, ty, tz])*1000; pos = tgt + math.exp(D)*1000*np.array([math.cos(el)*math.cos(az), math.cos(el)*math.sin(az), math.sin(el)]); F = (tgt-pos)/np.linalg.norm(tgt-pos); r = np.cross(F, [0, 0, 1.]); r /= np.linalg.norm(r); d = np.cross(F, r); c, s = math.cos(roll), math.sin(roll); r, d = c*r + s*d, -s*r + c*d
    B = lambda v: Vector((-v[1], v[0], v[2])); X, U, Z = B(r), -B(d), -B(F); m = Matrix((X, U, Z)).transposed().to_4x4(); m.translation = B(pos - np.array([1700, 0, 0]))/1000
    x0, y0, x1, y1 = crop or (0, 0, w, h); cw, ch = x1-x0, y1-y0; cam = bpy.data.cameras.new(n); o = bpy.data.objects.new(n, cam); sc.collection.objects.link(o); sc.camera = o; o.matrix_world = m
    cam.sensor_fit = 'HORIZONTAL'; cam.sensor_width = 36; cam.lens = f/cw*36; cam.shift_x = (cw/2 - (cx-x0))/cw; cam.shift_y = ((cy-y0) - ch/2)/cw; cam.clip_start = .1; cam.clip_end = 1000
    sc.render.resolution_x = W; sc.render.resolution_y = round(W*ch/cw); sc.render.filepath = os.path.join(os.path.abspath(a[1]), f'{n}{opt("tag", "")}_{mode}.jpg'); bpy.ops.render.render(write_still=True); print('[shot]', sc.render.filepath, flush=True)
