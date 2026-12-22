"""Renders the car through the cameras fitted to real photos, so render and photo can be laid on top of each other.
tools/bl blender/cars/ferrari/check/photocam.py -- <outdir> <cams, comma> [--mode clay|studio|night] [--driver 16] [--lod 0] [--w 1600] [--crop x0,y0,x1,y1 (0..1)]
cams.json: name -> photo size, position, right/down/forward axes (design frame), focal length in px, photo, wings open?"""
import json, math, os, sys
import bpy
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, '..', '..', '..', 'lib', 'f1base'); sys.path.insert(0, LIB)
import render as R
a = sys.argv[sys.argv.index('--')+1:]; opt = lambda k, d: a[a.index('--'+k)+1] if '--'+k in a else d
out, cams, mode, drv, lod, W0 = a[0], a[1].split(','), opt('mode', 'clay'), opt('driver', ''), opt('lod', '0'), int(opt('w', 1600)); C = json.load(open(os.path.join(HERE, 'cams.json'))); O = os.path.join(HERE, '..', 'out'); os.makedirs(out, exist_ok=True)
for name in cams:
    c = C[name]; d = drv or c.get('driver', '16'); obs = R.load(os.path.abspath(f'{O}/ferrari_lod{lod}.glb')); R.stage('studio' if mode == 'clay' else mode)
    f = f'{O}/ferrari_{d}_livery.webp'
    if os.path.exists(f): R.swap_image('M_Livery', f)
    f = f'{O}/ferrari_{d}_helmet.webp'
    if os.path.exists(f): R.swap_image('M_Helmet', f)
    if mode == 'clay': R.clay()
    if c.get('open'):
        for n in ('rw_flap', 'fw_flap_L', 'fw_flap_R'):
            o = obs[n]; q = o.get('openDeg', 0) - o.get('closedDeg', 0); o.matrix_world = o.matrix_world @ Matrix.Rotation(math.radians(q), 4, 'X')
    bl = lambda v: Vector((v[1], v[0], v[2])); sc = bpy.context.scene; k = bpy.data.cameras.new(name); o = bpy.data.objects.new(name, k); sc.collection.objects.link(o); sc.camera = o
    r, dn, fw = bl(c['right']), bl(c['down']), bl(c['forward']); M = Matrix((r, -dn, -fw)).transposed().to_4x4(); M.translation = Vector((c['pos'][1], c['pos'][0]-1700, c['pos'][2]))/1000; o.matrix_world = M
    W, H = c['size']; k.sensor_fit = 'HORIZONTAL'; k.sensor_width = 36; k.lens = c['f']/W*36; k.clip_start = .1; k.clip_end = 500
    x0, y0, x1, y1 = map(float, opt('crop', ','.join(map(str, c.get('crop', [0, 0, 1, 1])))).split(',')); rd = sc.render; s = W0/((x1-x0)*W); rd.resolution_x, rd.resolution_y = round(W*s), round(H*s); rd.resolution_percentage = 100
    rd.use_border = rd.use_crop_to_border = True; rd.border_min_x, rd.border_max_x, rd.border_min_y, rd.border_max_y = x0, x1, 1-y1, 1-y0
    sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in rd.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
    try: sc.eevee.taa_render_samples = 24
    except Exception: pass
    rd.image_settings.file_format = 'JPEG'; rd.image_settings.quality = 92; rd.filepath = os.path.abspath(f'{out}/{name}_{mode}.jpg'); bpy.ops.render.render(write_still=True); json.dump({'crop': [x0, y0, x1, y1], 'photo': c['photo']}, open(f'{out}/{name}_{mode}.json', 'w'))
