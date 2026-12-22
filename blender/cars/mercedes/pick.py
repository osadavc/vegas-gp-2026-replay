"""Pixels in a fitted photo -> points on the model.  tools/bl blender/cars/mercedes/pick.py -- <cam> name:u,v name:u,v ...   (u, v in the photo's own size; writes design-frame mm)"""
import json, math, os, sys
import numpy as np, bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..')); a = sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, 'out', 'mercedes_lod0.glb'))
d = json.load(open(os.path.join(ROOT, 'research', 'cars', 'mercedes', 'measure', f'cam_{a[0]}.json'))); p = np.array(d['p']); v = p[3:6]; t = np.linalg.norm(v); k = v/t; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); r = np.eye(3) + np.sin(t)*K + (1-np.cos(t))*K@K
T = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1.]]); f = math.exp(p[6]); o = T @ p[:3] + [0, -1.7, 0]; sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()


def paint(ob, fi, loc, mw):
    """Material under the hit point, and its colour when it is painted."""
    from mathutils.interpolate import poly_3d_calc
    me = ob.data; f = me.polygons[fi]; m = me.materials[f.material_index].name
    if not m.startswith('M_Livery'): return m
    w = poly_3d_calc([me.vertices[i].co for i in f.vertices], mw.inverted() @ loc); uv = me.uv_layers[0].data; u, v = (sum(k*uv[l].uv[j] for k, l in zip(w, f.loop_indices)) for j in (0, 1)); return m + ' rgb ' + str([int(c*255) for c in PX[int(v % 1*H), int(u % 1*W)][:3]])


im = bpy.data.images.load(os.path.join(HERE, 'out', 'mercedes_12_livery.webp')); W, H = im.size; PX = np.array(im.pixels[:], 'f4').reshape(H, W, 4)
for q in [q for q in a[1:] if ':' in q]:
    n, uv = q.split(':'); u, w = map(float, uv.split(',')); u, w = (u*d['size'][0]/1600, w*d['size'][0]/1600) if '--w1600' in a else (u, w); ray = T @ (r.T @ np.array([(u-p[7])/f, (w-p[8])/f, 1.])); ok, loc, nor, fi, ob, mw = sc.ray_cast(dg, Vector(o), Vector(ray).normalized())
    if ok: L = np.array(loc) - [0, -1.7, 0]; x, y, z = L[1]*1000, L[0]*1000, L[2]*1000; print(f'[pick] {n:14s} x {x:6.0f} y {y:6.0f} z {z:6.0f}  n {nor[1]:.2f} {nor[0]:.2f} {nor[2]:.2f}  {ob.name} {paint(ob, fi, loc, mw)}')
    else: print('[pick]', n, 'no hit')
