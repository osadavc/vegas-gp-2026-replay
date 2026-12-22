"""Render the exported car from the solved photo cameras in research/cars/audi/measure/.
tools/bl blender/cars/audi/match.py -- <glb> <outdir> --views SL,TOP,cota [--mode studio|night|clay] [--width 1600] [--livery x.webp] [--helmet x.webp] [--crop view:x0,y0,x1,y1]"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib', 'f1base'))
import bpy, render as RR
from mathutils import Matrix, Vector
M = os.path.join(HERE, '..', '..', '..', 'research', 'cars', 'audi', 'measure')
a = sys.argv[sys.argv.index('--')+1:]; opt = lambda k, d=None: a[a.index('--'+k)+1] if '--'+k in a else d; W = int(opt('width', 1600)); mode = opt('mode', 'clay'); WB = 3.4


def cam(v):
    ba = json.load(open(os.path.join(M, 'ba.json')))['cams']
    up = (.0127, .0390)                                                        # the solved photos have the body this much above race ride height (measure/ride.py)
    if v in ba: return ba[v], (2200, 1650), up
    j = json.load(open(os.path.join(M, f'cam_{v}.json'))); q = [k*.1 for k in j['cam'][7:9]] or (0, 0); return j['cam'][:7], j['WH'], (up[0]+q[0], up[1]+q[1])


obs = RR.load(a[0]); sc = bpy.context.scene; RR.stage('studio' if mode == 'clay' else mode); RR.swap_image('M_Livery', opt('livery')); RR.swap_image('M_Helmet', opt('helmet'))
if mode == 'clay': RR.clay()
sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 24
for k in ('use_raytracing', 'use_shadows'):
    if hasattr(sc.eevee, k): setattr(sc.eevee, k, True)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast' if mode != 'night' else 'AgX - Base Contrast'; sc.view_settings.exposure = .1 if mode != 'night' else 1.6
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93; os.makedirs(a[1], exist_ok=True); roots = [o for o in obs.values() if o.type != 'CAMERA' and (o.parent is None or o.parent.name not in obs) and not o.name.startswith('hub')]; base = {o.name: o.matrix_world.copy() for o in roots}
for v in opt('views', 'SL').split(','):
    c, (w, h), dz = cam(v); rv = Vector(c[:3]); R = Matrix.Rotation(rv.length, 3, rv.normalized()); P = R.transposed(); m = Matrix(((P[0][0], -P[0][1], -P[0][2]), (P[1][0], -P[1][1], -P[1][2]), (P[2][0], -P[2][1], -P[2][2]))).to_4x4(); m.translation = Vector((c[3], c[4]-WB/2, c[5]))
    d = bpy.data.cameras.new(v); o = bpy.data.objects.new(v, d); sc.collection.objects.link(o); o.matrix_world = m; sc.camera = o; d.sensor_fit = 'HORIZONTAL'; d.sensor_width = 36; d.lens = c[6]*1000*36/w; d.clip_end = 500; d.clip_start = .05
    t = Matrix.Translation((0, 0, (dz[0]+dz[1])/2)) @ Matrix.Rotation(math.atan2(dz[1]-dz[0], WB), 4, 'X')
    for r in roots: r.matrix_world = t @ base[r.name]
    sc.render.resolution_x = W; sc.render.resolution_y = round(W*h/w); sc.render.use_border = False; sc.render.filepath = os.path.join(os.path.abspath(a[1]), f'{v}_{mode}.jpg'); bpy.ops.render.render(write_still=True); print('[match]', sc.render.filepath, flush=True)
