"""Spectator meshes. Bodies start from Blender Studio's CC0 'Human Base Meshes' bundle; clothing, hair, hats and props are built on top.

Every optional piece (hair, hats, phone...) lives in the same mesh with a part id, so one draw call can show many different people.
Blender frame: feet at z = 0, facing -Y, left = +X.
"""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils import noise

BONES = ['pelvis', 'spine', 'chest', 'neck', 'head', 'clavL', 'uarmL', 'farmL', 'handL', 'clavR', 'uarmR', 'farmR', 'handR',
         'thighL', 'shinL', 'footL', 'thighR', 'shinR', 'footR', 'prop']
PARTS = ['core', 'hairShort', 'hairLong', 'hairTail', 'hairCurly', 'cap', 'beanie', 'hood', 'phone', 'foam', 'camera', 'cup', 'backpack', 'helmet', 'headset', 'radio', 'helmetOpen']
REGIONS = ['skin', 'top', 'sleeve', 'forearm', 'trouser', 'shin', 'shoe', 'hair', 'hat', 'device', 'screen', 'foam', 'white', 'bag', 'face']
P = {n: i for i, n in enumerate(PARTS)}; R = {n: i for i, n in enumerate(REGIONS)}; B = {n: i for i, n in enumerate(BONES)}

RIG = {
    'male': dict(scale=1.05, neck=(0, .02, 1.405), head=(0, -.012, 1.48), top=1.684, pelvis=(0, .0, .93), spine=(0, .02, 1.0), chest=(0, .025, 1.17),
                 clav=(.03, .0, 1.37), shoulder=(.178, .010, 1.325), elbow=(.298, .010, 1.085), wrist=(.385, -.055, .865), finger=(.425, -.11, .74),
                 hip=(.088, .0, .875), knee=(.137, .022, .465), ankle=(.173, .055, .085), toe=(.195, -.10, .02)),
    'female': dict(scale=1.01, neck=(0, .015, 1.365), head=(0, -.018, 1.445), top=1.641, pelvis=(0, .0, .915), spine=(0, .015, .98), chest=(0, .02, 1.14),
                   clav=(.028, .0, 1.335), shoulder=(.158, .012, 1.30), elbow=(.238, .028, 1.07), wrist=(.345, -.035, .845), finger=(.40, -.085, .735),
                   hip=(.080, .0, .86), knee=(.107, .010, .455), ankle=(.125, .045, .08), toe=(.15, -.11, .02)),
}

def rig(sex):
    r = RIG[sex]; s = r['scale']
    return {k: (Vector(v) * s if isinstance(v, tuple) else (v * s if k == 'top' else v)) for k, v in r.items()}

# ---------------------------------------------------------------- mesh helpers
def link(me, name='o'):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def apply(o):
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    o.modifiers.clear(); o.data = me; return o

def mod(o, kind, **kw):
    m = o.modifiers.new('m', kind)
    for k, v in kw.items(): setattr(m, k, v)
    return apply(o)

def join(objs):
    bm = bmesh.new()
    for o in objs: bm.from_mesh(o.data); bpy.data.objects.remove(o)
    me = bpy.data.meshes.new('j'); bm.to_mesh(me); bm.free(); return link(me)

def remesh(o, size, smooth=6, factor=.5):
    mod(o, 'REMESH', mode='VOXEL', voxel_size=size)
    return mod(o, 'SMOOTH', factor=factor, iterations=smooth) if smooth else o

def edit(o, fn):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); fn(bm); bm.to_mesh(o.data); bm.free(); return o

def cut(o, co, no, where=lambda c: True):
    """Remove everything on the side `no` points to, among faces whose centre passes `where`, and close the opening."""
    def f(bm):
        fs = [f for f in bm.faces if where(f.calc_center_median())]
        geom = list({v for f in fs for v in f.verts} | {e for f in fs for e in f.edges}) + fs
        r = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no, clear_outer=True, dist=1e-5)
        edges = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge) and e.is_valid and e.is_boundary]
        if edges: bmesh.ops.holes_fill(bm, edges=edges, sides=0)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    return edit(o, f)

def tube(a, b, ra, rb, n=20, squash=(1, 1), rings=2):
    """Closed tapered tube from a to b; squash scales the two cross axes (x-ish, y-ish)."""
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); x = Vector((1, 0, 0)); x = (x - d * x.dot(d)).normalized(); y = d.cross(x)
    bm = bmesh.new(); rs = []
    for i in range(rings):
        t = i / (rings - 1); c = a.lerp(b, t); r = ra + (rb - ra) * t
        rs.append([bm.verts.new(c + x * math.cos(k / n * math.tau) * r * squash[0] + y * math.sin(k / n * math.tau) * r * squash[1]) for k in range(n)])
    for p, q in zip(rs, rs[1:]):
        for k in range(n): bm.faces.new((p[k], p[(k + 1) % n], q[(k + 1) % n], q[k]))
    bm.faces.new(rs[0][::-1]); bm.faces.new(rs[-1]); bm.normal_update()
    me = bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free(); return link(me)

def ball(c, r, seg=20):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1, matrix=Matrix.Translation(c) @ Matrix.Diagonal((*((r, r, r) if isinstance(r, (int, float)) else r), 1)))
    me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); return link(me)

def box(c, s, rot=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(c) @ (rot or Matrix()) @ Matrix.Diagonal((*s, 1)))
    me = bpy.data.meshes.new('x'); bm.to_mesh(me); bm.free(); return link(me)

def decimate(o, tris):
    edit(o, lambda bm: bmesh.ops.triangulate(bm, faces=bm.faces[:]))
    n = len(o.data.polygons)
    return mod(o, 'DECIMATE', decimate_type='COLLAPSE', ratio=min(1, tris / n)) if n > tris else o

def grow(o, fn, only=None):
    """Push vertices along their normals by fn(position)."""
    def f(bm):
        d = [(v, v.normal * fn(v.co)) for v in bm.verts if only is None or only(v.co)]
        for v, k in d: v.co += k
    return edit(o, f)

# ---------------------------------------------------------------- cloth folds
def crease(v):
    """Noise with sharp valleys, about -1..1: reads as folded cloth rather than lumps."""
    return max(-.45, 1 - 3.0 * abs(noise.noise(v)))
bell = lambda x, c, w: math.exp(-((x - c) / w) ** 2)
def sleeve_folds(r, k=1.0):
    ln = lambda a, b: (b - a).length
    def f(c):
        q = Vector((abs(c.x), c.y, c.z)); d0, t0 = seg_dist(q, r['shoulder'], r['elbow']); d1, t1 = seg_dist(q, r['elbow'], r['wrist']); t = t0 if d0 < d1 else 1 + t1
        amp = .0022 + .0062 * bell(t, 1.0, .22) + .0045 * bell(t, 1.86, .24) + .0032 * bell(t, .12, .25)
        return k * (amp * crease(Vector((c.x * 7 + 3, c.y * 9, t * 5.2 + c.y * 5))) + .0012 * noise.noise(c * 60))
    return f
def trouser_folds(r, k=1.0):
    kn, an, hp = r['knee'].z, r['ankle'].z, r['hip'].z
    def f(c):
        amp = .0024 + .0060 * bell(c.z, kn, .075) * (1.25 if c.y > .02 else .7) + .0062 * bell(c.z, an + .07, .075) + .0030 * bell(c.z, hp - .05, .06)
        amp *= max(0, min(1, (hp + .02 - c.z) / .08)); return k * (amp * crease(Vector((c.x * 6 + (5 if c.x > 0 else 0), c.y * 8, c.z * 17 + abs(c.x) * 9 + c.y * 5))) + .0012 * noise.noise(c * 55))
    return f
def jacket_folds(s, k=1.0):
    def f(c):
        amp = .0024 + .0062 * bell(c.z, .98 * s, .085) + .0050 * bell(c.z, 1.24 * s, .09) * min(1, abs(c.x) / .10)
        return k * (amp * crease(Vector((c.x * 6 + 1, c.y * 7, c.z * 13 + abs(c.x) * 12))) + .0014 * noise.noise(c * 48)) + .010 * max(0, min(1, (.93 * s - c.z) / .08))
    return f

# ---------------------------------------------------------------- body pieces (high resolution)
def base_body(sex, source):
    r = rig(sex); src = bpy.data.objects[f'GEO-body_{sex}_realistic']
    objs = []
    for n in (src.name, src.name + '.eye.L', src.name + '.eye.R'):
        s = bpy.data.objects[n]; me = s.data.copy(); me.transform(Matrix.Scale(r['scale'], 4) @ src.matrix_world.inverted() @ s.matrix_world)
        me.materials.clear(); objs.append(link(me))
    body = objs[0]; eyes = join(objs[1:])
    return body, eyes

def copy(o): return link(o.data.copy())

def relax_hand(h, w, ax, x, s):
    """The base model holds its fingers spread and straight; close them a little and let them curl like a hand at rest or in a glove."""
    pts = np.array([v.co for v in h.data.vertices]) - np.array(w); a = np.array(ax); q = pts - np.outer(pts @ a, a); far = q[(pts @ a) > .07 * s]; e = np.linalg.svd(far - far.mean(0), full_matrices=False)[2]
    side = e[0] - a * (e[0] @ a); side /= np.linalg.norm(side); pal = np.cross(a, side); pal = pal if pal[0] * x < 0 else -pal   # palm looks towards the thigh
    sm = lambda p, r, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - p) / (r - p), 0, 1)); d, u, n = pts @ a, pts @ side, pts @ pal; mid = np.median(u[d > .10 * s])
    u = mid + (u - mid) * (1 - .40 * sm(.055 * s, .155 * s, d)); thumb = sm(.045 * s, .075 * s, np.abs(u - mid)) * (1 - sm(.10 * s, .13 * s, d)); u = u - np.sign(u - mid) * thumb * .010
    for k0, ang in ((.092 * s, .42), (.132 * s, .50)):   # two finger joints
        b = ang * sm(k0 - .012, k0 + .012, d) * (1 - .5 * thumb); dd = d - k0; on = d > k0 - .012; nd = k0 + dd * np.cos(b) - n * np.sin(b) * 0 ; nn = n + dd * np.sin(b); d, n = np.where(on & (dd > 0), nd, d), np.where(on & (dd > 0), nn, n)
    out = np.outer(d, a) + np.outer(u, side) + np.outer(n, pal) + np.array(w); h.data.vertices.foreach_set('co', out.astype('f4').ravel()); h.data.update()

def build_parts(sex):
    """Returns [(part, region function, bone or None, high-res object, near tris, mid tris)]."""
    r = rig(sex); s = r['scale']; male = sex == 'male'
    body, eyes = base_body(sex, None)
    side = lambda v, x: Vector((v.x * x, v.y, v.z))
    out = []
    neckz = r['neck'].z

    # Head and neck: close the eye sockets with the eyeballs, then remesh.
    head = join([copy(body), copy(eyes)])
    edit(head, lambda bm: bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < neckz - .10 * s or (v.co - r['neck']).to_2d().length > .125 * s and v.co.z < neckz + .04], context='VERTS'))
    cut(head, Vector((0, 0, neckz - .06 * s)), Vector((0, 0, -1)))
    edit(head, lambda bm: bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0))
    remesh(head, .0045, 3)
    out.append(('core', lambda c, n: 'face' if (n.y < .35 and c.z > r['head'].z - .03 * s and c.y < r['head'].y + .035) else 'skin', None, head, 300, 44))

    # Hands.
    for x in (1, -1):
        h = copy(body); w = side(r['wrist'], x); ax = (side(r['finger'], x) - side(r['elbow'], x)).normalized()
        edit(h, lambda bm: bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.co - w).length > .3 or v.co.x * x < .27 or (v.co - w).dot(ax) < -.05], context='VERTS')); cut(h, w - ax * .012, -ax); relax_hand(h, w, ax, x, s)
        out.append(('core', lambda c, n: 'skin', 'handL' if x > 0 else 'handR', h, 56, 8))

    # Jacket: torso and sleeves are separate overlapping pieces, so that raised arms do not drag the body cloth with them.
    hem = (.815 if male else .80) * s; rx, ry = (.172 * s, .127 * s) if male else (.162 * s, .117 * s)
    def is_arm(c):
        q = Vector((abs(c.x), c.y, c.z)); d = min(seg_dist(q, r['shoulder'], r['elbow'])[0], seg_dist(q, r['elbow'], r['wrist'])[0]) - .055 * s
        return q.x > r['shoulder'].x - .02 * s and d < (math.hypot(q.x / rx, (q.y - .01) / ry) - 1) * rx
    jk = copy(body); edit(jk, lambda bm: bmesh.ops.delete(bm, geom=[v for v in bm.verts if is_arm(v.co)], context='VERTS')); edit(jk, lambda bm: bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0))
    grow(jk, lambda c: (.020 + .012 * max(0, min(1, (1.25 * s - c.z) / .2))) * (1 if male else .85))
    torso = tube((0, .004, hem - .03), (0, .012, 1.22 * s), rx, .182 * s if male else .150 * s, 28, (1, .74 if male else .72), 4)
    collar = tube((0, .018 * s, neckz - .055 * s), (0, -.004 * s, neckz + .035 * s), .092 * s, .076 * s, 20, (1, 1.02), 3)
    yoke = [ball(side(r['shoulder'], x) + Vector((-.030 * x, .002, .006)), (.062 * s, .066 * s, .060 * s)) for x in (1, -1)]
    jk = join([jk, torso, collar, *yoke]); remesh(jk, .0085, 9); grow(jk, jacket_folds(s))
    cut(jk, Vector((0, 0, hem)), Vector((0, 0, -1)), lambda c: c.z < hem + .1)
    cut(jk, Vector((0, 0, neckz + .022 * s)), Vector((0, -.25, 1)).normalized(), lambda c: abs(c.x) < .16 * s and c.z > neckz - .03)
    out.append(('core', lambda c, n: 'top', 'TORSO', jk, 250, 74))
    for x in (1, -1):
        a, e, w = side(r['shoulder'], x), side(r['elbow'], x), side(r['wrist'], x); k = 1 if male else .85; ax = (w - e).normalized()
        sl = join([ball(a + Vector((-.012 * x, 0, .0)), .066 * s * k), tube(a, e, .064 * s * k, .054 * s * k, 16), ball(e, .054 * s * k), tube(e, w + ax * .03, .054 * s * k, .042 * s * k, 16)]); remesh(sl, .0075, 6); grow(sl, sleeve_folds(r)); cut(sl, w + ax * .004, ax, lambda c: c.x * x > .26 * s)
        out.append(('core', lambda c, n: 'forearm' if (seg_dist(Vector((abs(c.x), c.y, c.z)), r['elbow'], r['wrist'])[1] > .0 or seg_dist(Vector((abs(c.x), c.y, c.z)), r['shoulder'], r['elbow'])[1] > .86) else 'sleeve', 'ARM', sl, 96, 20))

    # Trousers.
    tr = copy(body); grow(tr, lambda c: .013)
    legs = []
    for x in (1, -1):
        hp, kn, an = side(r['hip'], x), side(r['knee'], x), side(r['ankle'], x)
        legs += [tube(hp + Vector((0, .004, .0)), kn, .094 * s if male else .092 * s, .071 * s if male else .063 * s, 16), tube(kn, an - Vector((0, 0, .02)), .071 * s if male else .063 * s, .063 * s if male else .053 * s, 16)]
    tr = join([tr, *legs]); remesh(tr, .009, 9); grow(tr, trouser_folds(r))
    cut(tr, Vector((0, 0, hem + .09)), Vector((0, 0, 1)))
    edit(tr, lambda bm: bmesh.ops.delete(bm, geom=[v for v in bm.verts if abs(v.co.x) > .27 * s], context='VERTS'))
    cut(tr, Vector((0, 0, r['ankle'].z - .02)), Vector((0, 0, -1)))
    out.append(('core', lambda c, n: 'shin' if c.z < r['knee'].z - .01 else 'trouser', None, tr, 230, 40))

    # Shoes: foot, thickened and flattened underneath.
    for x in (1, -1):
        a, t = side(r['ankle'], x), side(r['toe'], x)
        f = join([tube(a + Vector((0, .02, .05)), a + Vector((0, .01, -.045)), .034, .046, 14), ball(a + Vector((0, .0, -.05)), (.045, .062, .045)), ball(a.lerp(t, .62) + Vector((0, 0, -.004)), (.048, .085, .044)), ball(t + Vector((0, .012, .018)), (.046, .06, .034))])
        remesh(f, .009, 5)
        def flat(bm):
            for v in bm.verts: v.co.z = max(v.co.z, .0)
        edit(f, flat)
        out.append(('core', lambda c, n: 'shoe', 'footL' if x > 0 else 'footR', f, 44, 8))

    # ---- hair: grown from the scalp
    hc = Vector((0, -.045 * s if male else -.05 * s, 1.585 * s if male else 1.548 * s)); top = r['top']
    face_y = -.105 * s
    def scalp(off, front, low, extra=None):
        h = copy(head)
        line = lambda c: c.z > low(c)
        def f(bm):
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not line(v.co)], context='VERTS')
            bm.normal_update()
            for v in bm.verts: v.co += (v.co - hc).normalized() * (off(v.co) if callable(off) else off)
            bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
        edit(h, f)
        core = ball(hc + Vector((0, .008, .012)), (.066 * s, .084 * s, .08 * s))
        return join([h, core, *(extra or [])])
    ear = hc.z - .012
    # Hairline: high on the forehead, down in front of the ears, low on the neck.
    def hairline(drop_back, brow=.062):
        def low(c):
            y = (c.y - face_y) / (.19 * s)  # 0 at the forehead, 1 at the back of the head
            if y < .32: return hc.z + brow * s
            if y < .5: return hc.z + (brow - (y - .32) / .18 * (brow + .012)) * s
            return hc.z - (.012 + min(1, (y - .5) / .3) * drop_back) * s
        return low
    hs = scalp(lambda c: .012 + .012 * max(0, (c.z - hc.z) / .1) + .005 * noise.noise(c * 30), None, hairline(.075)); remesh(hs, .007, 3)
    out.append(('hairShort', lambda c, n: 'hair', 'head', hs, 100, 26))
    curtain = [ball(hc + Vector((.0, .062, -.10)), (.088, .040, .150)), ball(hc + Vector((.0, .058, -.20)), (.096, .034, .11)), ball(hc + Vector((.068, .022, -.075)), (.024, .046, .125)), ball(hc + Vector((-.068, .022, -.075)), (.024, .046, .125)),
               ball(hc + Vector((.076, -.006, -.16)), (.026, .034, .10)), ball(hc + Vector((-.076, -.006, -.16)), (.026, .034, .10))]
    hl = scalp(lambda c: .015 + .006 * noise.noise(c * 22), None, hairline(.09, .056), curtain); remesh(hl, .008, 4)
    grow(hl, lambda c: .006 * noise.noise(Vector((c.x * 60, c.y * 60, c.z * 6))))
    out.append(('hairLong', lambda c, n: 'hair', 'head', hl, 130, 34))
    tail = [ball(hc + Vector((0, .115, .045)), (.03, .034, .034)), ball(hc + Vector((0, .142, -.01)), (.028, .03, .065)), ball(hc + Vector((0, .14, -.09)), (.022, .024, .075))]
    ht = scalp(lambda c: .008 + .003 * noise.noise(c * 30), None, hairline(.07, .06), tail); remesh(ht, .007, 3)
    out.append(('hairTail', lambda c, n: 'hair', 'head', ht, 120, 32))
    hcu = scalp(lambda c: .040 + .012 * noise.noise(c * 26), None, hairline(.05, .055)); remesh(hcu, .009, 2)
    grow(hcu, lambda c: .010 * noise.noise(c * 60))
    out.append(('hairCurly', lambda c, n: 'hair', 'head', hcu, 110, 28))

    # ---- hats
    band = hc.z + (.048 if male else .046) * s
    crown = ball(hc + Vector((0, .006, .022)), (.090 * s, .112 * s, .101 * s), 28)
    cut(crown, Vector((0, 0, band - .004)), Vector((0, .16, -1)).normalized())
    def brim():
        bm = bmesh.new(); n = 12; rows = []
        for i in range(4):
            t = i / 3; row = []
            for k in range(n + 1):
                a = (k / n - .5) * 2.05; rx = .083 * s * (1 + .02 * t); y = -.092 * s * math.cos(a) - .078 * t * math.cos(a * .72) - .004
                row.append(bm.verts.new((math.sin(a) * rx * (1 + .06 * t), hc.y + .006 + y + .014, band + .008 - .010 * t - .020 * (math.sin(a) ** 2) * (.4 + t))))
            rows.append(row)
        for p, q in zip(rows, rows[1:]):
            for k in range(n): bm.faces.new((p[k], p[k + 1], q[k + 1], q[k]))
        me = bpy.data.meshes.new('brim'); bm.to_mesh(me); bm.free(); o = link(me)
        return mod(o, 'SOLIDIFY', thickness=.006, offset=0)
    cap = join([crown, brim()])
    out.append(('cap', lambda c, n: 'hat', 'head', cap, 120, 30))
    be = scalp(lambda c: .021 + .003 * math.sin(c.z * 420), None, lambda c: hc.z + (.036 - .055 * max(0, min(1, (c.y - face_y) / .19))) * s,
               [ball(hc + Vector((0, .02, .075)), (.074 * s, .086 * s, .06 * s))]); remesh(be, .007, 3)
    out.append(('beanie', lambda c, n: 'hat', 'head', be, 90, 24))
    # Pit crew helmet: a shell with a chin guard, a wide recessed visor and a small peak over it.
    he = join([ball(hc + Vector((0, .014, .014)), (.113 * s, .139 * s, .128 * s), 32), ball(hc + Vector((0, .004, -.045)), (.101 * s, .128 * s, .078 * s), 28)]); remesh(he, .0065, 6)
    cut(he, Vector((0, 0, hc.z - .098)), Vector((0, .22, -1)).normalized())
    grow(he, lambda c: .008 * bell(c.z - hc.z, .054, .008) * max(0, min(1, (-(c.y - hc.y) - .03) / .05)))
    out.append(('helmet', lambda c, n: 'hat', 'head', he, 170, 30))
    hull = BVHTree.FromPolygons([v.co for v in he.data.vertices], [tuple(p.vertices) for p in he.data.polygons])
    def visor(na, nz):
        bm = bmesh.new(); rows = []
        for j in range(nz + 3):
            row = []
            for i in range(na + 3):
                u = max(0, min(1, (i - 1) / na)); v = max(0, min(1, (j - 1) / nz)); edge = i in (0, na + 2) or j in (0, nz + 2); a = (u - .5) * 2.30
                hi, lo = .043 - .012 * abs(a) ** 2.2, -.062 + .020 * abs(a) ** 2; z = hc.z + lo + (hi - lo) * v; d = Vector((math.sin(a), -math.cos(a), 0)); o = Vector((0, hc.y + .012, z)); hit = hull.ray_cast(o + d * .4, -d, .5)[0]
                row.append(bm.verts.new((hit or o + d * .13) + d * (-.004 if edge else .0045 + .003 * math.sin(v * math.pi))))
            rows.append(row)
        for p, q in zip(rows, rows[1:]):
            for k in range(len(p) - 1): bm.faces.new((p[k], p[k + 1], q[k + 1], q[k]))
        me = bpy.data.meshes.new('visor'); bm.to_mesh(me); bm.free(); return link(me)
    out.append(('helmet', lambda c, n: 'device', 'head', visor(16, 6), 60, 14))
    # Marshals' helmet: open face, down over the ears.
    ho = join([ball(hc + Vector((0, .012, .014)), (.109 * s, .135 * s, .124 * s), 32), ball(hc + Vector((0, .030, -.035)), (.097 * s, .098 * s, .062 * s), 24)]); remesh(ho, .0065, 6)
    cut(ho, Vector((0, 0, hc.z - .075)), Vector((0, .15, -1)).normalized())
    cut(ho, Vector((0, hc.y - .034, hc.z + .040)), Vector((0, -1, -.30)).normalized(), lambda c: c.z < hc.z + .046)
    grow(ho, lambda c: .010 * bell(c.z - hc.z, .050, .007) * max(0, min(1, (-(c.y - hc.y) - .03) / .05)))
    # Reducing the open shell to a few triangles eats it up to the brow, so the distant version is laid from a coarse ball.
    lo = ball(hc + Vector((0, .013, .012)), (.114 * s, .139 * s, .127 * s), 10); cut(lo, Vector((0, 0, hc.z - .070)), Vector((0, .15, -1)).normalized())
    cut(lo, Vector((0, hc.y - .034, hc.z + .044)), Vector((0, -1, -.30)).normalized(), lambda c: c.z < hc.z + .050); edit(lo, lambda bm: bmesh.ops.triangulate(bm, faces=bm.faces[:]))
    out.append(('helmetOpen', lambda c, n: 'hat', 'head', ho, 130, lo))
    hset = join([ball(hc + Vector((x * .083 * s, .012, -.004)), (.024, .036, .044), 18) for x in (1, -1)] + [ball(hc + Vector((x * .101 * s, .012, -.004)), (.010, .022, .028), 14) for x in (1, -1)]
        + [tube(hc + Vector((math.sin(q0) * .094, .012, -.006 + math.cos(q0) * .122)), hc + Vector((math.sin(q1) * .094, .012, -.006 + math.cos(q1) * .122)), .0085, .0085, 8) for q0, q1 in ((k / 8 * 2.9 - 1.45, (k + 1) / 8 * 2.9 - 1.45) for k in range(8))]
        + [tube(hc + Vector((.092, -.010, -.020)), hc + Vector((.072, -.075, -.062)), .0035, .0035, 6), tube(hc + Vector((.072, -.075, -.062)), hc + Vector((.030, -.112, -.074)), .0035, .0035, 6), ball(hc + Vector((.024, -.114, -.075)), (.012, .008, .008), 10)])
    out.append(('headset', lambda c, n: 'device', 'head', hset, 90, 8))

    # ---- hood lying on the back, backpack
    nb = r['neck']
    hood = join([ball(nb + Vector((0, .070, -.012)), (.098, .052, .060)), ball(nb + Vector((0, .082, -.065)), (.070, .036, .060)), ball(nb + Vector((.066, .030, .006)), (.034, .050, .034)), ball(nb + Vector((-.066, .030, .006)), (.034, .050, .034))]); remesh(hood, .009, 4)
    out.append(('hood', lambda c, n: 'sleeve', 'chest', hood, 64, 10))
    bp = mod(box(Vector((0, .195 * s, 1.17 * s)), (.29, .15, .42)), 'BEVEL', width=.045, segments=2)
    straps = [tube((x * .105 * s, .085 * s, 1.385 * s), (x * .115 * s, -.105 * s, 1.33 * s), .020, .020, 6) for x in (1, -1)] + [tube((x * .115 * s, -.105 * s, 1.33 * s), (x * .150 * s, -.110 * s, 1.10 * s), .018, .016, 6) for x in (1, -1)]
    out.append(('backpack', lambda c, n: 'bag', 'chest', join([bp, *straps]), 110, 12))

    rx_, ry_ = -.095 * s, .135 * s
    rd = join([mod(box(Vector((rx_, ry_, 1.035 * s)), (.062, .034, .115)), 'BEVEL', width=.006, segments=1), tube((rx_ + .018, ry_, 1.09 * s), (rx_ + .018, ry_, 1.20 * s), .0055, .0035, 6), tube((rx_ - .016, ry_, 1.09 * s), (rx_ - .016, ry_, 1.105 * s), .008, .008, 6)])
    out.append(('radio', lambda c, n: 'device', 'spine', rd, 70, 12))

    # ---- props, modelled around the prop bone's origin: -Y points where the holder looks, +Z up
    ph = mod(box(Vector((0, 0, 0)), (.076, .009, .158)), 'BEVEL', width=.004, segments=1)
    scr = box(Vector((0, .0052, 0)), (.070, .0012, .150))
    out.append(('phone', lambda c, n: 'screen' if (c.y > .0046) else 'device', 'prop', join([ph, scr]), 60, 12))
    fm = join([box(Vector((0, 0, .02)), (.20, .055, .20)), box(Vector((.045, 0, .24)), (.062, .055, .30)), box(Vector((-.118, 0, .06)), (.055, .055, .13), Matrix.Rotation(-.5, 4, 'Y')), tube((0, 0, -.16), (0, 0, -.05), .062, .072, 12)]); remesh(fm, .010, 4)
    out.append(('foam', lambda c, n: 'foam', 'prop', fm, 110, 14))
    cm = join([box(Vector((0, 0, 0)), (.145, .075, .105)), box(Vector((0, .0, .065)), (.06, .06, .04)), tube((0, -.03, 0), (0, -.17, 0), .042, .046, 14), tube((0, -.17, 0), (0, -.34, 0), .046, .062, 14)])
    out.append(('camera', lambda c, n: 'white' if c.y < -.18 and c.y > -.325 else 'device', 'prop', cm, 130, 16))
    cp = tube((0, 0, -.06), (0, 0, .065), .032, .042, 12)
    out.append(('cup', lambda c, n: 'white', 'prop', cp, 44, 8))
    for o in (body, eyes): bpy.data.objects.remove(o)
    return r, out

# ---------------------------------------------------------------- weights
def seg_dist(p, a, b):
    d = b - a; t = max(0, min(1, (p - a).dot(d) / d.length_squared)); return (p - (a + d * t)).length, t

def weights(p, r, fixed):
    """At most two bones for a point of the rest pose. Blends across each joint over a few centimetres."""
    if fixed and fixed not in ('ARM', 'TORSO'): return [(B[fixed], 1.0)]
    s = r['scale']; x = 1 if p.x >= 0 else -1; q = Vector((abs(p.x), p.y, p.z)); S = 'L' if x > 0 else 'R'
    sm = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, (v - a) / (b - a))))
    sh, el, wr = r['shoulder'], r['elbow'], r['wrist']
    # Arm coordinate: along shoulder to elbow, 0..1.
    ua = (el - sh); tu = (q - sh).dot(ua) / ua.length_squared
    arm = fixed == 'ARM'
    if arm:
        fa = (wr - el); tf = (q - el).dot((fa.normalized() + ua.normalized()).normalized())
        if tf > -.03: 
            w = sm(-.035, .035, tf); return [(B['farm' + S], w), (B['uarm' + S], 1 - w)]
        w = sm(-.05, .055, (q - sh).dot((ua.normalized() + Vector((1, 0, 0))).normalized()))
        return [(B['uarm' + S], w), (B['clav' + S], 1 - w)]
    if fixed != 'TORSO' and q.z < r['hip'].z + .045 * s:
        hp, kn, an = r['hip'], r['knee'], r['ankle']
        w = sm(-.06, .045, kn.z - q.z)
        if q.z < kn.z + .1: return [(B['shin' + S], w), (B['thigh' + S], 1 - w)]
        crotch = sm(0, .05, q.x)  # keep the middle seam with the pelvis
        w = sm(-.045, .07, hp.z - q.z) * (.5 + .5 * crotch); return [(B['thigh' + S], w), (B['pelvis'], 1 - w)]
    lv = [('pelvis', r['pelvis'].z), ('spine', r['spine'].z + .02), ('chest', r['chest'].z), ('neck', r['neck'].z + .012), ('head', r['head'].z)]
    if q.z > lv[2][1] + .1 and q.z < r['neck'].z + .02 and q.x > .035 * s:
        w = sm(.05 * s, .15 * s, q.x) * sm(lv[2][1] + .08, r['shoulder'].z - .02, q.z) * .85; return [(B['clav' + S], w), (B['chest'], 1 - w)]
    for (n0, _), (n1, z1), h in zip(lv, lv[1:], (.07, .08, .022, .03)):
        if q.z < z1 + h:
            w = sm(z1 - h, z1 + h, q.z); return [(B[n1], w), (B[n0], 1 - w)]
    return [(B['head'], 1.0)]

# ---------------------------------------------------------------- final vertex streams
def uv_of(region, c, n, r):
    """Detail atlas: torso front/back cells and the face, in cell coordinates 0..1. Others use (0, 0)."""
    s = r['scale']
    if region == 'top':
        u = c.x / (.44 * s) + .5; v = (c.z - .78 * s) / (.68 * s); front = n.y < 0
        return ((u if front else 1 - u) * .96 + .02, max(.01, min(.99, v)), 1 if front else 2)
    if region == 'face':
        return (max(.01, min(.99, c.x / (.17 * s) + .5)), max(.01, min(.99, (c.z - (r['head'].z - .045 * s)) / (.255 * s))), 3)
    return (0.0, 0.0, 0)

def heavy(c, r, region, wts):
    """Offset that turns the average build into a heavy one."""
    s = r['scale']; names = {BONES[b] for b, w in wts if w > .4}
    if region in ('hat', 'hair', 'device', 'screen', 'foam', 'white'): return Vector()
    if names & {'head', 'neck'}: return Vector((c.x * .07, 0, 0)) + (Vector((c.x, c.y, 0)) * .10 if c.z < r['head'].z + .02 else Vector())
    if names & {'pelvis', 'spine', 'chest', 'clavL', 'clavR', 'thighL', 'thighR'}:
        d = Vector((c.x, c.y - .01, 0)); d = d.normalized() if d.length > 1e-4 else d
        belly = math.exp(-((c.z - 1.04 * s) / (.17 * s)) ** 2); k = .050 * belly + .010; k *= 1 + .7 * max(0, -d.y) * belly
        if names & {'thighL', 'thighR'}: k *= .45
        if region == 'bag': return Vector((0, .02, 0))
        return d * k * s
    if names & {'uarmL', 'uarmR', 'farmL', 'farmR'}:
        x = 1 if c.x > 0 else -1; a, e, w = [Vector((v.x * x, v.y, v.z)) for v in (r['shoulder'], r['elbow'], r['wrist'])]
        a, b = (a, e) if (c - e).dot(e - a) < 0 else (e, w); _, t = seg_dist(c, a, b); d = c - a.lerp(b, t)
        return (d.normalized() if d.length > 1e-4 else d) * .012 + Vector((x * .010, 0, 0))
    return Vector()

def mid_core(sex, r, parts):
    """Hand-laid rings for the middle distance: every ring point is cast onto the detailed surface, so silhouettes match."""
    s = r['scale']; core = [p for p in parts if p[0] == 'core']; head, hl, hr, jk, aL, aR, tr, sl, sr = core
    tree = lambda o: BVHTree.FromPolygons([v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
    T = {k: tree(o[3]) for k, o in dict(head=head, jk=jk, aL=aL, aR=aR, tr=tr).items()}
    side = lambda v, x: Vector((v.x * x, v.y, v.z))
    out = []
    def loft(rings, n, t, caps=(True, True), phase=0.0, inside=True):
        """rings: (centre, axis, max radius)"""
        bm = bmesh.new(); rows = []
        for c, ax, rmax in rings:
            c = Vector(c); ax = Vector(ax).normalized(); u = Vector((1, 0, 0)); u = (u - ax * u.dot(ax)).normalized(); w = ax.cross(u); row = []
            for k in range(n):
                a = (k + phase) / n * math.tau; d = u * math.cos(a) + w * math.sin(a)
                hit = T[t].ray_cast(c, d, rmax) if inside else T[t].ray_cast(c + d * rmax, -d, rmax)
                row.append(bm.verts.new(hit[0] if hit[0] else c + d * rmax))
            rows.append(row)
        for a, b in zip(rows, rows[1:]):
            for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
        if caps[0]: bm.faces.new(rows[0][::-1])
        if caps[1]: bm.faces.new(rows[-1])
        bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        me = bpy.data.meshes.new('mid'); bm.to_mesh(me); bm.free(); return link(me)
    z = Vector((0, 0, 1)); hc = r['head']; hem = min(v.co.z for v in jk[3].data.vertices)
    o = loft([((0, .012, r['neck'].z - .04), z, .10), ((0, .0, hc.z - .008), z, .09), ((0, -.03 * s, hc.z + .055 * s), z, .13), ((0, -.04 * s, hc.z + .135 * s), z, .13), ((0, -.04 * s, r['top'] - .018), z, .13)], 7, 'head', (False, True), .75)
    out.append((head, o))
    ay = .012 * s
    out.append((jk, loft([((0, ay, hem + .004), z, .24), ((0, ay, 1.0 * s), z, .24), ((0, ay, 1.19 * s), z, .185 * s), ((0, ay, 1.30 * s), z, .180 * s), ((0, .014, r['neck'].z + .012), z, .10)], 8, 'jk', (True, True), .5)))
    for x in (1, -1):
        a, e, w = side(r['shoulder'], x), side(r['elbow'], x), side(r['wrist'], x); d0, d1 = (e - a).normalized(), (w - e).normalized()
        m = aL if x > 0 else aR; out.append((m, loft([(a - d0 * .012, (Vector((x, 0, 0)) + d0).normalized(), .085 * s), (e, d0 + d1, .075), (w, d1, .06)], 5, 'aL' if x > 0 else 'aR', (True, True), .3)))
        h, k, n = side(r['hip'], x), side(r['knee'], x), side(r['ankle'], x)
        out.append((tr, loft([(Vector((h.x * .92, h.y, hem + .035)), z, .115 * s), (k + Vector((0, 0, .01)), (h - n).normalized(), .10), (n - Vector((0, 0, .015)), z, .085)], 5, 'tr', (False, False), .3)))
    for q in (hl, hr, sl, sr): out.append((q, decimate(copy(q[3]), 10)))
    return out

CLOSE = {('core', None): 1500, ('core', 'handL'): 420, ('core', 'handR'): 420, ('core', 'TORSO'): 1100, ('core', 'ARM'): 460, ('core', 'footL'): 200, ('core', 'footR'): 200,
         'hairShort': 420, 'hairLong': 460, 'hairTail': 460, 'hairCurly': 480, 'cap': 380, 'beanie': 300, 'hood': 240, 'helmet': 900, 'helmetOpen': 560, 'headset': 420, 'radio': 110, 'phone': 60, 'camera': 200, 'cup': 60, 'foam': 260, 'backpack': 260}
def stream(sex, lod):
    r, parts = build_parts(sex)
    bv = []
    for part, *_x, o, _n, _m in parts:
        if part in ('core',): bv.append(o)
    # Occlusion between the always-visible parts, in the rest pose.
    bmj = bmesh.new()
    for o in bv: bmj.from_mesh(o.data)
    occ = BVHTree.FromBMesh(bmj); bmj.free()
    rng = np.random.default_rng(4); dirs = rng.normal(size=(48, 3)); dirs /= np.linalg.norm(dirs, axis=1)[:, None]; dirs = [Vector(d) for d in dirs]
    res = []
    for L in lod:
        V, key, F = [], {}, []
        jobs = [(p, None) for p in parts] if L != 'mid' else [*mid_core(sex, r, parts), *((p, None) for p in parts if p[0] != 'core')]
        for pi, ((part, reg, bone, o, near, mid), made) in enumerate(jobs):
            hi = BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons]); hn = [p.normal.copy() for p in o.data.polygons]
            hv = [v.normal.copy() for v in o.data.vertices]; hf = [tuple(p.vertices) for p in o.data.polygons]; hp = [v.co.copy() for v in o.data.vertices]
            d = made or (copy(mid) if L == 'mid' and not isinstance(mid, int) else None) or decimate(copy(o), near if L == 'near' else mid if L == 'mid' else min(near * 5, CLOSE.get((part, bone), CLOSE.get(part, near * 3)))); me = d.data
            if L == 'mid' and part.startswith('hair'): grow(d, lambda c: .010); me = d.data
            hard = part in ('phone', 'camera', 'backpack', 'cup', 'radio')
            def smooth_n(c, fallback):
                loc, nn, i, _ = hi.find_nearest(c)
                if i is None: return fallback
                q = hf[i]; ws = [1 / ((hp[k] - loc).length + 1e-4) for k in q]; m = Vector()
                for k, w in zip(q, ws): m += hv[k] * w
                return m.normalized() if m.length > 1e-6 else fallback
            for f in me.polygons:
                region = reg(f.center, f.normal); tri = []
                for vi in f.vertices:
                    c = me.vertices[vi].co.copy(); n = f.normal.copy() if hard else smooth_n(c, f.normal)
                    if L == 'mid' and not hard: n = (n + f.normal * .25).normalized()
                    u, v, cell = uv_of(region, c, f.normal, r)
                    k = (pi, region, vi, cell, tuple(round(q, 2) for q in n) if hard else 0)
                    if k not in key:
                        w = weights(c, r, bone); w = sorted(w, key=lambda a: -a[1])[:2]; t = sum(a[1] for a in w); w = [(b, a / t) for b, a in w] + [(0, 0.0)] * (2 - len(w))
                        ao = 1.0
                        if part not in ('phone', 'foam', 'camera', 'cup', 'radio', 'helmet', 'helmetOpen'):
                            hit = sum(1 for q in dirs if q.dot(n) > .05 and occ.ray_cast(c + n * .012, q, .5)[0] is not None); tot = sum(1 for q in dirs if q.dot(n) > .05); ao = 1 - hit / max(1, tot)
                        key[k] = len(V); V.append((c, heavy(c, r, region, w), n, (u, v), cell, w, R[region], P[part], ao))
                    tri.append(key[k])
                F.append(tri)
            bpy.data.objects.remove(d)
        res.append((V, F)); print('LOD', sex, L, 'verts', len(V), 'tris', len(F))
    for *_a, o, _n, m in parts:
        bpy.data.objects.remove(o)
        if not isinstance(m, int): bpy.data.objects.remove(m)
    return r, res
