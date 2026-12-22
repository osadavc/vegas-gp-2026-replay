"""Render the car through a camera fitted to a real photo, for overlays.
tools/bl blender/cars/mercedes/match.py -- <outdir> <cam names, comma separated> [--mode studio|clay|night] [--width 1600] [--livery 12] [--glb file]
Cameras: research/cars/mercedes/measure/cam_<name>.json (pinhole fits, see cam.py there). Output: <outdir>/m_<name>.png with a transparent background."""
import json, math, os, sys
import numpy as np, bpy
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..')); sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from f1base import render as RR
a = sys.argv[sys.argv.index('--')+1:]; opt = lambda k, d=None: a[a.index('--'+k)+1] if '--'+k in a else d
out, names, mode, W = a[0], a[1].split(','), opt('mode', 'studio'), int(opt('width', 1600)); drv = opt('livery', '12'); O = os.path.join(HERE, 'out'); liv = os.path.join(O, f'mercedes_{drv}_livery.webp'); hel = os.path.join(O, f'mercedes_{drv}_helmet.webp')
obs = RR.load(opt('glb', os.path.join(O, 'mercedes_lod0.glb'))); RR.stage('studio' if mode == 'clay' else mode)
if mode == 'clay': RR.clay()
else:
    if os.path.exists(liv): RR.swap_image('M_Livery', liv)
    if os.path.exists(hel): RR.swap_image('M_Helmet', hel)
    m = bpy.data.materials.get('M_TCam')
    if m and drv == '12': b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); [m.node_tree.links.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value = (.77, .87, .012, 1)
bpy.data.objects['ground'].is_shadow_catcher = True; sc = bpy.context.scene; sc.render.film_transparent = True; sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 24
bpy.data.objects['ground'].hide_render = '--ground' not in a
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .1 if mode != 'night' else 1.; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'


def rotvec(v):
    t = np.linalg.norm(v); k = v/max(t, 1e-12); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + np.sin(t)*K + (1-np.cos(t))*K@K


T = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1.]]); os.makedirs(out, exist_ok=True)
for n in names:
    d = json.load(open(os.path.join(ROOT, 'research', 'cars', 'mercedes', 'measure', f'cam_{n}.json'))); p = np.array(d['p']); w, h = d['size']; f = math.exp(p[6]); r = rotvec(p[3:6])
    ax = np.stack([T @ r[0], -(T @ r[1]), -(T @ r[2])], 1); loc = T @ p[:3] + [0, -1.7, 0]
    c = bpy.data.cameras.new(n); o = bpy.data.objects.new(n, c); sc.collection.objects.link(o); sc.camera = o; o.matrix_world = Matrix.LocRotScale(Vector(loc), Matrix(ax.tolist()).to_quaternion(), None)
    c.sensor_fit = 'HORIZONTAL'; c.sensor_width = 36; c.lens = f/w*36; c.shift_x = (w/2-p[7])/w; c.shift_y = (p[8]-h/2)/w; c.clip_end = 500; c.clip_start = .05
    sc.render.resolution_x = W; sc.render.resolution_y = round(W*h/w); sc.render.filepath = os.path.join(os.path.abspath(out), f'm_{n}.png'); bpy.ops.render.render(write_still=True); print('[match]', sc.render.filepath, flush=True)
