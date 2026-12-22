"""Front view of the base heads as pictures for the face atlas: tools/bl blender/env/crowd/face_bake.py -> face_bake.npz (light from above, cavities, eyes, depth)."""
import bpy, sys, os, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import people_mesh as pm
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(os.path.join(here, 'base_bodies.blend')) as (f, t): t.objects = f.objects
for o in t.objects: bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
W, H = 192, 288; out = {}
for sex in ('male', 'female'):
    r = pm.rig(sex); s = r['scale']; body, eyes = pm.base_body(sex, None); z0 = r['head'].z - .045 * s
    tree = lambda o: BVHTree.FromPolygons([v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]); B, E = tree(body), tree(eyes)
    bn = [v.normal.copy() for v in body.data.vertices]; bf = [tuple(p.vertices) for p in body.data.polygons]; bp = [v.co.copy() for v in body.data.vertices]
    rng = np.random.default_rng(1); D = rng.normal(size=(40, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; D = [Vector(d) for d in D]
    N = np.zeros((H, W, 3), 'f4'); A = np.zeros((H, W), 'f4'); EY = np.zeros((H, W), 'f4'); Y = np.full((H, W), 1., 'f4')
    for j in range(H):
        for i in range(W):
            o = Vector((((i + .5) / W - .5) * .17 * s, -1, z0 + (1 - (j + .5) / H) * .255 * s)); hb, he = B.ray_cast(o, Vector((0, 1, 0)), 1.2), E.ray_cast(o, Vector((0, 1, 0)), 1.2)
            eye = he[0] is not None and (hb[0] is None or he[0].y < hb[0].y); h = he if eye else hb
            if h[0] is None: continue
            p = h[0]
            if eye: n = h[1]
            else:
                q = bf[h[2]]; n = Vector()
                for k in q: n += bn[k] / ((bp[k] - p).length + 1e-4)
                n.normalize()
            EY[j, i] = eye; N[j, i] = n; Y[j, i] = p.y; o2 = p + n * .0012; tot = hit = 0
            for d in D:
                c = d.dot(n)
                if c < .05: continue
                tot += c; hit += c * (B.ray_cast(o2, d, .045)[0] is not None)
            A[j, i] = 1 - hit / tot
    c = [np.mean([v.co for v in e.data.vertices], 0) for e in (eyes,)]; out[sex + '_n'], out[sex + '_ao'], out[sex + '_eye'], out[sex + '_y'] = N, A, EY, Y
    ys, xs = np.nonzero(EY); print(sex, 'eye px', len(xs), 'left eye x', xs[xs > W / 2].mean() / W if len(xs) else None, 'y', ys.mean() / H if len(ys) else None)
np.savez_compressed(os.path.join(here, 'face_bake.npz'), **out)
