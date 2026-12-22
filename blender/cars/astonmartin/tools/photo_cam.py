"""Render the car through the solved camera of a real photo, so both can be laid over each other.
tools/bl blender/cars/astonmartin/tools/photo_cam.py -- <car.glb> <cams.json> <outdir> <keys S,U,..> [--livery x.webp] [--clay] [--size 1600]"""
import bpy, json, os, sys
import numpy as np
from mathutils import Matrix
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'lib', 'f1base')); import render as RR
a = sys.argv[sys.argv.index('--')+1:]; glb, cj, out, keys = a[:4]; opt = lambda n, d=None: a[a.index(n)+1] if n in a else d
C = json.load(open(cj)); os.makedirs(out, exist_ok=True); size = int(opt('--size', 1600))
for k in keys.split(','):
    c = C[k]; obs = RR.load(glb); sc = bpy.context.scene; RR.world('studio'); RR.light('key', (3.6, -3.5, 5.2), (0, 0, .3), (5, 2.2), 420); RR.light('strip', (-4.6, .5, 3.4), (0, 0, .5), (6.5, .9), 260); RR.light('fill', (5.5, 2.5, 1.6), (0, .3, .5), (5.5, 1.1), 160); RR.light('back', (0, 7, 3), (0, 0, .5), (4, 2), 260)
    if opt('--livery'): RR.swap_image('M_Livery', opt('--livery'))
    if '--clay' in a: RR.clay()
    h, p, r = [v/1000 for v in c['pose']]; Sh = Matrix(((1, 0, 0, 0), (0, 1, 0, 0), (r, p/3.4, 1, h + p/2), (0, 0, 0, 1)))   # body heave, pitch and roll of this photo
    W0 = {o: o.matrix_world.copy() for o in bpy.data.objects}
    for o in list(W0):
        if o.type == 'MESH': o.parent = None; o.matrix_world = W0[o] if o.name.startswith(('wheel', 'steer')) else Sh @ W0[o]
    f, rv, cc, cx, cy = c['cam'][0], c['cam'][1:4], c['cam'][4:7], c['cam'][7], c['cam'][8]; W, H = c['size']
    t = np.linalg.norm(rv); n = np.array(rv)/t; K = np.array([[0, -n[2], n[1]], [n[2], 0, -n[0]], [-n[1], n[0], 0]]); R = np.eye(3) + np.sin(t)*K + (1-np.cos(t))*K@K
    cam = bpy.data.cameras.new('p'); o = bpy.data.objects.new('p', cam); sc.collection.objects.link(o); sc.camera = o; M = np.eye(4); M[:3, :3] = R.T @ np.diag([1, -1, -1]); M[:3, 3] = [cc[1]/1000, (cc[0]-1700)/1000, cc[2]/1000]
    o.matrix_world = Matrix(M.tolist()); x0, y0, x1, y1 = c.get('crop') or (0, 0, W, H); w, hh = x1-x0, y1-y0
    cam.sensor_fit = 'HORIZONTAL'; cam.sensor_width = 36; cam.lens = f*36/w; cam.shift_x = (w/2-(cx-x0))/w; cam.shift_y = ((cy-y0)-hh/2)/w; cam.clip_start = .1; cam.clip_end = 5000
    s = size/max(w, hh); sc.render.resolution_x, sc.render.resolution_y = round(w*s), round(hh*s); sc.render.film_transparent = True; sc.render.engine = 'BLENDER_EEVEE'
    try: sc.eevee.taa_render_samples = 24
    except Exception: pass
    sc.view_settings.view_transform = 'AgX' if '--agx' in a else 'Standard'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = os.path.join(out, f'{k}.png'); bpy.ops.render.render(write_still=True)
