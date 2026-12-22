"""Render the car through the solved camera of a real photo.  tools/bl research/cars/mclaren/tools/cam_render.py -- <glb> <outdir> S3,V7 [--number 1] [--mode studio] [--width 1500] [--open]"""
import json, math, os, sys
import bpy
from mathutils import Matrix, Vector
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '..', '..', '..', '..')); sys.path.insert(0, os.path.join(ROOT, 'blender', 'lib'))
from f1base import render as R
a = sys.argv[sys.argv.index('--')+1:]; opt = lambda k, d=None: a[a.index('--'+k)+1] if '--'+k in a else d
glb, out, keys = a[0], a[1], a[2].split(','); n = opt('number', '1'); mode = opt('mode', 'studio'); W = int(opt('width', 1500)); d = os.path.join(ROOT, 'blender/cars/mclaren/out'); C = json.load(open(os.path.join(H, 'cams.json')))
obs = R.load(glb); sc = bpy.context.scene; R.stage('studio' if mode == 'clay' else mode); R.swap_image('M_Livery', f'{d}/mclaren_{n}_livery.webp'); h = f'{d}/mclaren_{n}_helmet.webp'; R.swap_image('M_Helmet', h if os.path.exists(h) else None)
if mode == 'clay': R.clay()
if '--open' in a: R.open_flaps(obs)
if '--ground' not in a: bpy.data.objects['ground'].hide_render = True
c = opt('compound')
if c: R.swap_image('M_TyreWall', os.path.join(ROOT, 'public', 'textures', 'tyres', c+'.webp'))
if n == '1' and 'M_TCam' in bpy.data.materials: bpy.data.materials['M_TCam'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.68, .95, .02, 1)
sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 24; sc.render.film_transparent = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .1 if mode != 'night' else 1.6; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; os.makedirs(out, exist_ok=True)
for k in keys:
    q = C[k]; x0, y0, x1, y1 = q['box']; px, py = (x1-x0)*.03, (y1-y0)*.05; x0, x1, y0, y1 = x0-px, x1+px, y0-py, y1+py; w, h = x1-x0, y1-y0; cam = bpy.data.cameras.new(k); o = bpy.data.objects.new(k, cam); sc.collection.objects.link(o); sc.camera = o
    r, u, f = Vector(q['right']), -Vector(q['down']), Vector(q['fwd']); o.matrix_world = Matrix.Translation(Vector(q['pos'])) @ Matrix((r, u, -f)).transposed().to_4x4()
    cam.sensor_fit = 'HORIZONTAL'; cam.sensor_width = 36; cam.lens = q['f']/w*36; cam.shift_x = ((x0+x1)/2-q['size'][0]/2)/w; cam.shift_y = -((y0+y1)/2-q['size'][1]/2)/w; cam.clip_start = .1; cam.clip_end = 1000
    sc.render.resolution_x = W; sc.render.resolution_y = round(W*h/w); sc.render.filepath = os.path.abspath(f'{out}/{k}_{mode}.png'); bpy.ops.render.render(write_still=True); json.dump([x0, y0, x1, y1], open(f'{out}/{k}_box.json', 'w')); print('[cam]', k, W, round(W*h/w), flush=True)
