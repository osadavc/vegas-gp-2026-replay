"""Safety car (red Mercedes-AMG GT 63 PRO 4MATIC+ of the 2026 Las Vegas race). tools/bl sc_build.py -> build/safetycar.glb, safetycar.blend
Car frame: x left, y up, z forward, metres, origin on the ground at mid-wheelbase. Published: length 4.728, width 1.984, height 1.354, wheelbase 2.700, track 1.683 / 1.686,
tyres 295/30 R21 and 305/30 R21. Body lines are scaled from press photos and TV frames; parts are modelled as seen from outside, no interior."""
import bpy, bmesh, json, math, os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); B = f'{HERE}/build'; UVJ = json.load(open(f'{B}/sc_uv.json'))
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def B3(p): return (p[0], -p[2], p[1])                       # car frame -> Blender
MAT = {}
def mat(name, c=(0, 0, 0), rough=.4, metal=0., coat=0., emit=None, strength=0., img=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes['Principled BSDF']; n.inputs['Base Color'].default_value = (*c, 1); n.inputs['Roughness'].default_value = rough; n.inputs['Metallic'].default_value = metal
    n.inputs['Coat Weight'].default_value = coat; n.inputs['Coat Roughness'].default_value = .04
    if emit: n.inputs['Emission Color'].default_value = (*emit, 1); n.inputs['Emission Strength'].default_value = strength
    if img: t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img); m.node_tree.links.new(t.outputs['Color'], n.inputs['Base Color'])
    m.use_backface_culling = True; MAT[name] = m; return name
PAINT = mat('M_SC_Paint', rough=.34, metal=.0, coat=1., img=f'{B}/sc_paint.png'); BLK = mat('M_SC_Black', (.011, .011, .012), .38, 0, .6); TYRE = mat('M_SC_Tyre', (.018, .018, .019), .86); RIM = mat('M_SC_Rim', (.018, .018, .02), .34, .5)
CHR = mat('M_SC_Chrome', (.72, .73, .75), .16, 1.); DISC = mat('M_SC_Disc', (.30, .30, .31), .42, .8); LAMP = mat('M_SC_Lamp', (.022, .023, .027), .06, 0, 1.); TAILG = mat('M_SC_LampRed', (.10, .004, .008), .10, 0, 1.)
HEAD = mat('M_SC_Headlight', (.8, .8, .8), .2, 0, 0, (1., .97, .92), 16.); TAIL = mat('M_SC_Taillight', (.4, .01, .01), .3, 0, 0, (1., .015, .02), 2.6)
AMB = (1., .36, .02); AL = mat('M_SafetyLight_L', (.5, .2, .02), .3, 0, 0, AMB, 9.); AR = mat('M_SafetyLight_R', (.5, .2, .02), .3, 0, 0, AMB, 9.); GRN = mat('M_SafetyLight_Green', (.01, .08, .03), .3, 0, 0, (.03, 1., .30), .15)
WL = mat('M_SafetyLight_L_Wing', (.5, .2, .02), .3, 0, 0, AMB, 9.); WR = mat('M_SafetyLight_R_Wing', (.5, .2, .02), .3, 0, 0, AMB, 9.); WC = mat('M_SafetyLight_C_Wing', (.5, .2, .02), .3, 0, 0, AMB, 9.); PLATE = mat('M_SafetyLight_C_Plate', (.02, .012, .004), .3, 0, 0, AMB, 3.)   # rear: outer lamps steady, middle bar and plate blink (tsn 418.4 to 419.6)

# ---------------------------------------------------------------- smooth cages that pass through the given points
def cage(V, F, levels=2, crease=()):
    """Catmull-Clark surface through the cage points (the cage is adjusted until the limit points match)."""
    V = np.asarray(V, float); me = bpy.data.meshes.new('cage'); me.from_pydata([B3(p) for p in V], [], F); me.update(); o = bpy.data.objects.new('cage', me); bpy.context.collection.objects.link(o)
    if crease:
        at = me.attributes.new('crease_edge', 'FLOAT', 'EDGE'); key = {tuple(sorted(e.vertices)): e.index for e in me.edges}
        for a, b, c in crease: at.data[key[tuple(sorted((a, b)))]].value = c
    s = o.modifiers.new('s', 'SUBSURF'); s.levels = levels; T = np.array([B3(p) for p in V]); C = T.copy()
    for _ in range(14):
        me.vertices.foreach_set('co', C.ravel()); me.update(); dg = bpy.context.evaluated_depsgraph_get(); dg.update(); e = o.evaluated_get(dg).to_mesh(); L = np.array([e.vertices[i].co[:] for i in range(len(V))]); C += (T - L) * .8
    me.vertices.foreach_set('co', C.ravel()); me.update(); dg = bpy.context.evaluated_depsgraph_get(); dg.update(); out = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); return out
def ring_cage(half, front=None, rear=None, closed=True):
    """half[s][k] = points of the left half ring from the top centre to the bottom centre; mirrored. front/rear = inner cap points [row][col]."""
    V, F, ix = [], [], {}
    def v(p, tag):
        p = tuple(np.round(p, 6))
        if tag not in ix: ix[tag] = len(V); V.append(p)
        return ix[tag]
    n = len(half[0]); q = {}
    for s, r in enumerate(half):
        for k, p in enumerate(r):
            for sg in (1, -1):
                mid = abs(p[0]) < 1e-6; q[s, k, sg] = v((p[0] * sg, p[1], p[2]), (s, k, 0 if mid else sg))
    for s in range(len(half) - 1):
        for k in range(n - 1):
            for sg in (1, -1): f = [q[s, k, sg], q[s, k + 1, sg], q[s + 1, k + 1, sg], q[s + 1, k, sg]]; F.append(f if sg > 0 else f[::-1])
    for cap, s, o in ((front, 0, 1), (rear, len(half) - 1, -1)):
        if cap is None: continue
        nr, nc = len(cap), 4                                 # columns 0..3, rows: top, cap rows, bottom
        def g(r, c, sg):
            if r == 0: return q[s, c, sg]
            if r == nr + 1: return q[s, n - 1 - c, sg]
            if c == 3: return q[s, 3 + r, sg]
            p = cap[r - 1][c]; return v((p[0] * sg, p[1], p[2]), ('c', s, r, c, 0 if abs(p[0]) < 1e-6 else sg))
        for r in range(nr + 1):
            for c in range(3):
                for sg in (1, -1): f = [g(r, c, sg), g(r + 1, c, sg), g(r + 1, c + 1, sg), g(r, c + 1, sg)]; F.append(f if sg * o > 0 else f[::-1])
    return V, F, q
zc = [2.20, 2.08, 1.90, 1.66, 1.42, 1.15, .85, .45, .0, -.5, -.95, -1.35, -1.72, -2.06, -2.36]
zo = [1.86, 1.82, 1.72, 1.55, 1.36, 1.13, .85, .45, .0, -.5, -.95, -1.33, -1.64, -1.90, -2.08]
yt = [.640, .700, .765, .835, .890, .940, .985, .975, .94, .94, .94, .93, .93, .925, .925]   # front heights measured in cs_6 and cs_2 (press) and tsn 408.2: star .485, plate .31, grille top .625
yc = [.585, .620, .680, .775, .858, .908, .925, .930, .935, .950, .975, .985, .965, .925, .885]
ys = [.500, .535, .595, .690, .785, .812, .800, .800, .805, .825, .860, .885, .870, .835, .790]
y5 = [.40, .42, .46, .53, .575]; y6 = [.25, .26, .29, .32, .34]
hw = [.905, .945, .972, .988, .992, .978, .955, .940, .935, .940, .962, .990, .985, .962, .930]
half = []
for i in range(len(zc)):
    w = hw[i]; z = lambda x: zc[i] + (zo[i] - zc[i]) * min(1., abs(x) / w) ** 2.3
    P = [(0, yt[i]), (.36 * w, yt[i] * .55 + yc[i] * .45 + .012), (.76 * w, yc[i]), (.945 * w, ys[i]), (w, y5[i] if i < 5 else .58), (w - .018 - .02 * (abs(zc[i]) < 1.), y6[i] if i < 5 else .34), (w - .05, .15), (.70 * w, .13), (.36 * w, .13), (0, .13)]
    half.append([(x, y, z(x)) for x, y in P])
def capf(rows, s, k): return [[(x * hw[s], y, zz + (zo[s] - zc[s]) * abs(x) ** 2.3 * k) for x in (0, .36, .76)] for y, zz in rows]
V_, F_, q_ = ring_cage(half, capf([(.455, 2.262), (.27, 2.272)], 0, 1.), capf([(.58, -2.455), (.34, -2.415)], -1, 1.)); body = cage(V_, F_, 2)
gz = [.68, .37, .035, -.32, -.68, -1.04, -1.42, -1.80, -2.13, -2.36]; ge = [.26, .08, -.085, -.34, -.68, -1.04, -1.42, -1.80, -2.13, -2.34]
g0 = [1.000, 1.155, 1.300, 1.350, 1.338, 1.285, 1.195, 1.085, .985, .930]; g2 = [.960, 1.098, 1.262, 1.302, 1.278, 1.212, 1.118, 1.022, .955, .912]
gx = [.690, .635, .565, .555, .560, .570, .588, .605, .620, .625]; bx = [.80, .845, .868, .872, .870, .858, .825, .760, .700, .660]; by = [.90, .915, .925, .930, .945, .965, .965, .935, .89, .86]
gh = []
for i in range(len(gz)):
    dz = ge[i] - gz[i]; y1 = g0[i] * .72 + g2[i] * .28
    gh.append([(0, g0[i], gz[i]), (gx[i] * .52, y1 + .004, gz[i] + dz * .27), (gx[i], g2[i], ge[i]), (gx[i] * .42 + bx[i] * .58, g2[i] * .46 + by[i] * .54, ge[i] + .02), (bx[i], by[i], ge[i] + .02), (bx[i], .72, ge[i])])
V_, F_, q_ = ring_cage(gh); cr = [(q_[s, 2, g], q_[s + 1, 2, g], .45) for s in range(len(gh) - 1) for g in (1, -1)]; cab = cage(V_, F_, 2, cr)

# ---------------------------------------------------------------- wheel arches cut out of the body
def obj(name, me, parent=None):
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.parent = parent; return o
bo = obj('body_shell', body); [body.materials.append(MAT[m]) for m in (PAINT, BLK)]
AX = {'F': (1.35, .355, .8415), 'R': (-1.35, .358, .843)}
for k, (z, y, tr) in AX.items():
    for sg in (1, -1):
        bpy.ops.mesh.primitive_cylinder_add(vertices=56, radius=.392 if k == 'F' else .398, depth=.62, location=B3((sg * (.60 + .31), y + .008, z)), rotation=(0, math.pi / 2, 0)); c = bpy.context.object
        c.data.materials.append(MAT[PAINT]); c.data.materials.append(MAT[BLK]); [setattr(p, 'material_index', 1) for p in c.data.polygons]
        m = bo.modifiers.new('b', 'BOOLEAN'); m.object = c; m.solver = 'EXACT'; m.operation = 'DIFFERENCE'; bpy.context.view_layer.objects.active = bo; bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(c)
cab.materials.append(MAT[PAINT]); co = obj('cab', cab)

# ---------------------------------------------------------------- collected parts: name -> material -> triangles
PARTS = {}
def add(part, m, P, F, smooth=False, uv=None): PARTS.setdefault((part, m, smooth == 2), []).append((np.asarray(P, float), F, uv, bool(smooth)))
def take(o, part):
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); K, V, (W, H) = UVJ['k'], UVJ['v'], UVJ['size']
    for idx, slot in enumerate(me.materials):
        P, F, UVS = [], [], []; cut = {}
        for f in bm.faces:
            if f.material_index != idx: continue
            p = [np.array((v.co.x, v.co.z, -v.co.y)) for v in f.verts]; n = np.array((f.normal.x, f.normal.z, -f.normal.y)); c = sum(p) / 3; a = np.abs(n)
            if c[1] < .135 and n[1] < -.6: continue               # the flat floor is never seen
            view = 'front' if n[2] > .60 and c[2] > 1.6 else 'rear' if n[2] < -.55 and c[2] < -1.8 else 'top' if a[1] * (.8 if c[1] > .95 else 1.0) > a[0] else 'left' if n[0] > 0 else 'right'
            for v, q in zip(f.verts, p):
                key = (v.index, view)
                if key not in cut:
                    r = V[view]; s, t = {'front': (q[0], q[1]), 'rear': (-q[0], q[1]), 'top': (q[2], q[0] * UVJ['topx'] - .6977 + 1.3953), 'left': (q[2], q[1]), 'right': (q[2], q[1])}[view]
                    px = r['x'] + np.clip((s - r['a0']) * K, 1, r['w'] - 1); py = r['y'] + np.clip((1.395 - t) * K, 1, r['h'] - 1); cut[key] = len(P); P.append(q); UVS.append((px / W, 1 - py / H, *np.array((v.normal.x, v.normal.z, -v.normal.y))))
            F.append([cut[(v.index, view)] for v in f.verts])
        if F: add(part, slot.name, P, F, 2, UVS)
    bm.free()
bm = bmesh.new(); bm.from_mesh(bo.data); T1 = BVHTree.FromBMesh(bm); bm2 = bmesh.new(); bm2.from_mesh(co.data); T2 = BVHTree.FromBMesh(bm2)
def hit(p, d, only=None):
    best = None
    for t in ((T1, T2) if only is None else (only,)):
        h = t.ray_cast(Vector(B3(p)), Vector(B3(d)))
        if h[0] is not None and (best is None or h[3] < best[3]): best = h
    if best is None: return None
    return np.array((best[0].x, best[0].z, -best[0].y)), np.array((best[1].x, best[1].z, -best[1].y))
def patch(m, poly, d, off=.004, cuts=3, part='body', frame=None, smooth=True):
    """Flat outline thrown onto the car along d ('front' = seen from ahead, 'rear' = from behind, 'top') and lifted off by off."""
    b = bmesh.new(); f = b.faces.new([b.verts.new((x, y, 0)) for x, y in poly]); bmesh.ops.triangulate(b, faces=[f]); bmesh.ops.subdivide_edges(b, edges=b.edges[:], cuts=cuts, use_grid_fill=True); bmesh.ops.triangulate(b, faces=b.faces[:]); b.verts.index_update(); P = []; ok = {}
    for v in b.verts:
        x, y = v.co.x, v.co.y; o, dr = {'front': ((x, y, 5.), (0, 0, -1)), 'rear': ((x, y, -5.), (0, 0, 1)), 'top': ((y, 5., x), (0, -1, 0))}[d]; h = hit(o, dr)
        if h: ok[v.index] = len(P); P.append(h[0] + (h[1] if np.dot(h[1], dr) < 0 else -h[1]) * off)
    out = np.array({'front': (0, 0, 1), 'rear': (0, 0, -1), 'top': (0, 1, 0)}[d], float); F = []
    for f in b.faces:
        i = [v.index for v in f.verts]
        if all(k in ok for k in i): i = [ok[k] for k in i]; n = np.cross(P[i[1]] - P[i[0]], P[i[2]] - P[i[0]]); F.append(i if np.dot(n, out) > 0 else i[::-1])
    b.free(); F and add(part, m, P, F, smooth)
def mirror(fn): [fn(s) for s in (1, -1)]
def boxp(m, c, ax, part='body'):
    """Box from centre c and three half-axes."""
    c = np.asarray(c, float); a, b, d = [np.asarray(v, float) for v in ax]
    if np.dot(np.cross(a, b), d) < 0: a = -a
    P = [c + i * a + j * b + k * d for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]; Q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    for q in Q: add(part, m, [P[i] for i in q], [[0, 1, 2], [0, 2, 3]])
def bar(m, a, b, w, h, up=(0, 1, 0), part='body'):
    a, b = np.asarray(a, float), np.asarray(b, float); d = (b - a) / 2; s = np.cross(d, up); s /= np.linalg.norm(s); u = np.cross(s, d); u /= np.linalg.norm(u); boxp(m, (a + b) / 2, (d, s * w / 2, u * h / 2), part)
def lathe(m, prof, c, ax, n=40, part='body', smooth=True, ref=(0, 1, 0)):
    """prof = [(radius, offset along ax)]; outside to the left of the walking direction."""
    ax = np.asarray(ax, float); e = np.cross(ax, ref); e /= np.linalg.norm(e); g = np.cross(ax, e); P, F = [], []; k = len(prof)
    for i in range(n): t = 2 * math.pi * i / n; r_ = e * math.cos(t) + g * math.sin(t); P += [np.asarray(c) + r_ * r + ax * o for r, o in prof]
    for i in range(n):
        for j in range(k - 1): a, b = i * k + j, ((i + 1) % n) * k + j; F += [[a, a + 1, b + 1], [a, b + 1, b]]
    add(part, m, P, F, smooth)
def loft(m, secs, part='body', cap=True, smooth=True):
    n = len(secs[0]); P = [p for s in secs for p in s]; F = []
    for s in range(len(secs) - 1):
        for i in range(n): a, b = s * n + i, s * n + (i + 1) % n; F += [[a, b, b + n], [a, b + n, a + n]]
    if cap: F += [[0, i + 1, i] for i in range(1, n - 1)] + [[(len(secs) - 1) * n + j for j in (0, i, i + 1)] for i in range(1, n - 1)]
    Q = np.asarray(P, float); vol = sum(np.dot(Q[a], np.cross(Q[b], Q[c])) for a, b, c in F)
    if vol < 0: F = [f[::-1] for f in F]
    add(part, m, P, F, smooth)

import sys
if 'maps' in sys.argv:
    v = UVJ['v']['left']; zz = v['a0'] + (np.arange(512) * 4 + 2) / UVJ['k']; yy = 1.395 - (np.arange(150) * 4 + 2) / UVJ['k']; xx = (1.395 / 2 - (np.arange(150) * 4 + 2) / UVJ['k']) / UVJ['topx']; mx = np.full((150, 512), np.nan); my = mx.copy()
    for j, z in enumerate(zz):
        for i in range(150):
            h = hit((5., yy[i], z), (-1, 0, 0)); h and mx.__setitem__((i, j), h[0][0]); h = hit((xx[i], 5., z), (0, -1, 0)); h and my.__setitem__((i, j), h[0][1])
    np.savez(f'{B}/sc_map.npz', x=mx, y=my); print('maps'); sys.stdout.flush(); os._exit(0)
take(bo, 'body'); take(co, 'body')
fz = lambda x, y: hit((x, y, 5.), (0, 0, -1))[0][2]; rz = lambda x, y: hit((x, y, -5.), (0, 0, 1))[0][2]
# grille: upright slats, star; plate
for i in range(-6, 7):
    x = i * .0885
    if abs(x) < .10: continue
    y1 = .612 - .75 * max(0, abs(x) - .24) ** 1.7; y0 = .385 + .10 * max(0, abs(x) - .38) / .2; bar(BLK, (x, y0, fz(x, y0) + .012), (x, y1, fz(x, y1) + .010), .017, .03, (0, 0, 1))
for i in range(-6, 7): bar(CHR, (i * .0885 + .0, .575, fz(i * .0885, .60) + .03), (i * .0885, .60, fz(i * .0885, .62) + .03), .006, .006, (0, 0, 1)) if False else None
sy = .485; szz = fz(0, sy) + .045
lathe(CHR, [(.092, .0), (.102, .012), (.108, 0), (.102, -.008), (.092, 0)], (0, sy, szz), (0, 0, 1), 36)
for k in range(3):
    t = math.pi / 2 + k * 2 * math.pi / 3; d = np.array([math.cos(t), math.sin(t), 0]); s = np.array([-d[1], d[0], 0]); c = np.array([0, sy, szz])
    for sg in (1, -1): F = [[0, 1, 2]] if sg > 0 else [[0, 2, 1]]; add('body', CHR, [c + s * .017 * sg, c + [0, 0, .016], c + d * .096], [[0, 1, 2]] if sg > 0 else [[0, 2, 1]])
lathe(BLK, [(.0, -.006), (.10, -.006)], (0, sy, szz), (0, 0, 1), 24)
# lamps
LMP = [(1.985, .570), (1.90, .600), (1.74, .690), (1.57, .780), (1.42, .850), (1.45, .895), (1.60, .930), (1.76, .900), (1.88, .820), (1.96, .700)]   # outlines from above: (z, x)
DRL = [(1.955, .590), (1.88, .625), (1.72, .712), (1.56, .800), (1.45, .855), (1.465, .868), (1.575, .818), (1.735, .735), (1.89, .650), (1.945, .612)]
def lamps(s):
    q = lambda P: [(x * s, y) for x, y in (P if s > 0 else P[::-1])]; qt = lambda P: [(z, x * s) for z, x in (P if s > 0 else P[::-1])]
    patch(LAMP, qt(LMP), 'top', .005, 4); patch(HEAD, qt(DRL), 'top', .010, 2); patch(HEAD, qt([(1.90, .665), (1.81, .715), (1.76, .765), (1.775, .825), (1.85, .795), (1.91, .735)]), 'top', .010, 2); patch(HEAD, qt([(1.71, .785), (1.62, .825), (1.60, .885), (1.71, .862)]), 'top', .010, 2)
    TL = [(.36, .80), (.62, .842), (.84, .842), (.905, .80), (.84, .748), (.60, .738), (.42, .768)]; patch(LAMP, q(TL), 'rear', .004, 4)
    for x0, x1 in ((.46, .575), (.60, .72), (.745, .865)): e = .012 * (x0 > .5); patch(TAILG, q([(x0, .762 + e), (x0 + .02, .752 + e), (x1 - .02, .752 + e), (x1, .764 + e), (x1, .804 + e), (x1 - .02, .814 + e), (x0 + .02, .812 + e), (x0, .800 + e)]), 'rear', .008, 1); patch(TAIL, q([(x0 + .012, .776 + e), (x1 - .012, .778 + e), (x1 - .012, .790 + e), (x0 + .012, .788 + e)]), 'rear', .012, 1)
mirror(lamps)
# front corners: blades in the intakes, canards, splitter
def corner(s):
    for x, y0, y1 in ((.615, .275, .395), (.72, .245, .405)): bar(BLK, (s * x, y0, fz(s * x, y0) + .02), (s * (x + .05), y1, fz(s * (x + .05), y1) + .014), .035, .05, (0, 0, 1))
    boxp(BLK, (s * .955, .30, 1.80), ((s * .045, 0, -.03), (0, .010, .0), (-.02 * s, .012, -.11))); boxp(BLK, (s * .972, .46, 1.74), ((s * .022, .006, 0), (0, .006, 0), (0, .02, -.07)))
mirror(corner)
xs = np.linspace(-.985, .985, 25); edge = [2.285 - .50 * abs(x / .985) ** 2.6 for x in xs]
for y0, y1 in ((.122, .145),):
    P = [(x, y, z) for y in (y0, y1) for x, z in zip(xs, edge)] + [(x, y, 1.70) for y in (y0, y1) for x in xs]; n = len(xs); F = []
    for i in range(n - 1): F += [[i, i + 1, n + i + 1], [i, n + i + 1, n + i], [n + i, n + i + 1, 3 * n + i + 1], [n + i, 3 * n + i + 1, 3 * n + i]]
    add('body', BLK, P, F)
for x in (-.30, .30): bar(CHR, (x, .143, 2.262), (x, .32, 2.282), .008, .008, (0, 0, 1))
# sills, rear diffuser with fins, exhausts
def lower(s):
    boxp(BLK, (s * .945, .135, 0), ((s * .055, 0, 0), (0, .014, 0), (0, 0, .93))); boxp(BLK, (s * .915, .19, -.02), ((s * .03, 0, 0), (0, .05, 0), (0, 0, .92)))
    for x in (.52, .655): lathe(BLK, [(.0, -.09), (.040, -.09), (.046, 0), (.052, 0), (.046, -.10)], (s * x, .262, rz(s * x, .262) - .016), (0, 0, -1), 20); lathe(CHR, [(.0465, .002), (.0525, .002), (.0525, -.004)], (s * x, .262, rz(s * x, .262) - .016), (0, 0, -1), 20)
    for x in (.12, .34): boxp(BLK, (s * x, .20, -2.33), ((.006, 0, 0), (0, .075, 0), (0, 0, .10)))
mirror(lower); boxp(BLK, (0, .135, -2.22), ((.62, 0, 0), (0, .01, .01), (0, .02, .16)))
# mirrors
def mir(s):
    c = np.array([s * .965, 1.035, .27]); S = []
    for t, r in ((-1, .25), (-.7, .72), (0, 1), (.7, .85), (1, .35)): S.append([c + [s * .095 * t, .062 * r * math.sin(a) + .012 * t, .085 * r * math.cos(a) * (1 if math.cos(a) > 0 else .55)] for a in np.linspace(0, 2 * math.pi, 15)[:-1][::1 if s > 0 else -1]])
    loft(BLK, S[::-1] if False else S); bar(BLK, (s * .84, .955, .30), (s * .90, 1.0, .28), .05, .022)
mirror(mir)
# rear wing: main plane, flap, end plates, swan necks, amber lights towards the rear
def foil(x, y, z, ch, th, inc):
    P = []
    for u, t in ((0, 0), (.08, .5), (.3, .62), (.65, .42), (1, .05), (1, -.05), (.6, -.38), (.25, -.42), (.06, -.3)): P.append((x, y + t * th * 1.6 + (u - .5) * ch * math.sin(inc), z - u * ch * math.cos(inc)))
    return P
X9 = np.linspace(-.885, .885, 9); loft(BLK, [foil(x, 1.225 - .012 * (abs(x) < .46), -1.93, .27, .028, .10) for x in X9]); XC = np.linspace(-.46, .46, 5); loft(BLK, [foil(x, 1.262, -2.13, .10, .016, .42) for x in XC])
def wing(s):
    E = [(-1.90, 1.13), (-1.885, 1.20), (-1.93, 1.265), (-2.21, 1.305), (-2.245, 1.27), (-2.20, 1.12), (-2.14, 1.095)]; x = s * .895
    for d, o in ((.007 * s, 1), (-.007 * s, -1)): P = [(x + d, y, z) for z, y in E]; F = [[0, i, i + 1] for i in range(1, 6)]; n = np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0]))[0]; add('body', BLK, P, F if n * d > 0 else [f[::-1] for f in F])
    P = [(x + d, y, z) for z, y in E for d in (.007, -.007)]; F = []
    for i in range(7): a, b, c, e = 2 * i, 2 * i + 1, (2 * i + 3) % 14, (2 * i + 2) % 14; F += [[a, b, c], [a, c, e], [a, c, b], [a, e, c]]
    add('body', BLK, P, F)
    N = [(-2.17, .925), (-2.13, 1.00), (-1.99, 1.09), (-1.86, 1.19), (-1.88, 1.27), (-1.98, 1.275), (-1.99, 1.24), (-1.955, 1.22), (-2.04, 1.13), (-2.20, 1.03), (-2.29, .925)]; b = bmesh.new(); f = b.faces.new([b.verts.new((z, y, 0)) for z, y in N]); bmesh.ops.triangulate(b, faces=[f]); b.verts.index_update(); T = [[v.index for v in f.verts] for f in b.faces]; b.free()
    for d in (.011, -.011): P = [(s * .44 + d, y, z) for z, y in N]; F = []; [F.append(t if np.cross(np.subtract(P[t[1]], P[t[0]]), np.subtract(P[t[2]], P[t[0]]))[0] * d > 0 else t[::-1]) for t in T]; add('body', BLK, P, F)
    m = len(N); P = [(s * .44 + d, y, z) for z, y in N for d in (.011, -.011)]; F = []
    for i in range(m): a, b_, c, e = 2 * i, 2 * i + 1, (2 * i + 3) % (2 * m), (2 * i + 2) % (2 * m); F += [[a, b_, c], [a, c, e], [a, c, b_], [a, e, c]]
    add('body', BLK, P, F); M = WL if s > 0 else WR
    boxp(BLK, (s * .20, 1.268, -2.236), ((.25, 0, 0), (0, .028, .004), (0, 0, .006)))
    for x0, x1 in ((.004, .135), (.140, .275), (.280, .415)): boxp(WC, (s * (x0 + x1) / 2, 1.268, -2.243), (((x1 - x0) / 2, 0, 0), (0, .019, .003), (0, 0, .004)))
    boxp(BLK, (s * .695, 1.262, -2.196), ((.186, 0, 0), (0, .029, .004), (0, 0, .008))); [boxp(M, (s * x, 1.262, -2.206), ((.086, 0, 0), (0, .021, .003), (0, 0, .004))) for x in (.605, .785)]
mirror(wing)
# amber and green lights behind the top of the windscreen; roof aerial
def lights(s):
    M = AL if s > 0 else AR; z = lambda x, y0: .0
    for M_, za, zb, x0, x1 in ((M, .138, .186, .125, .555), (GRN, .108, .122, .33, .49)):
        for k in range(4 if M_ == M else 3): n = 4 if M_ == M else 3; a = x0 + (x1 - x0) * k / n + .004; b = x0 + (x1 - x0) * (k + 1) / n - .004; bow = lambda x: -.10 * (x / .56) ** 2; Q = [(za + bow(a), s * a), (za + bow(b), s * b), (zb + bow(b), s * b), (zb + bow(a), s * a)]; patch(M_, Q if s > 0 else Q[::-1], 'top', .010, 1)
mirror(lights)
[patch(PLATE, q, 'rear', .006, 1) for q in ([(-.218, .468), (.218, .468), (.218, .474), (-.218, .474)], [(-.218, .566), (.218, .566), (.218, .572), (-.218, .572)])]
for t_, x0 in ((T_, .19 - i * .0412) for i, T_ in enumerate('SAFETY CAR')):                      # the letters of the plate as light dots, 5 x 7
    G = dict(S='01111100001000001110000010000111110', A='01110100011000111111100011000110001', F='11111100001000011110100001000010000', E='11111100001000011110100001000011111', T='11111001000010000100001000010000100', Y='10001100010101000100001000010000100', C='01110100011000010000100001000101110', R='11110100011000111110101001001010001').get(t_, '')
    for k, b_ in enumerate(G): u, w = x0 - (k % 5) * .0066, .5515 - (k // 5) * .0094; b_ == '1' and patch(PLATE, [(u, w), (u - .0056, w), (u - .0056, w - .0082), (u, w - .0082)], 'rear', .006, 0)
lathe(BLK, [(.05, 0), (.045, .035), (.018, .05), (.016, .115), (0, .115)][::-1], (0, 1.338, -.55), (0, 1, 0), 14, ref=(0, 0, 1)); boxp(BLK, (0, 1.462, -.55), ((.115, 0, 0), (0, .010, 0), (0, 0, .032))); boxp(BLK, (.0, 1.345, -.30), ((.05, 0, 0), (0, .016, 0), (0, 0, .03))); bar(BLK, (0, 1.33, -.70), (0, 1.80, -.80), .006, .006, (1, 0, 0))

# ---------------------------------------------------------------- wheels
def wheel(k, s):
    z, y, tr = AX[k]; w = .295 if k == 'F' else .305; R = y; part = f'wheel_{k}{"L" if s > 0 else "R"}'; h = w / 2; ax = (s, 0, 0); O = (0, 0, 0)
    lathe(TYRE, [(.268, h - .012), (.285, h + .000), (.318, h + .002), (R - .014, h - .012), (R, h - .032), (R, 0), (R, -h + .032), (R - .014, -h + .012), (.318, -h), (.268, -h + .01)], O, ax, 48, part)
    lathe(CHR, [(.2675, h - .006), (.2745, h + .003), (.2785, h - .002)], O, ax, 48, part)                       # thin bright line on the rim edge
    lathe(RIM, [(.270, h - .004), (.258, h - .012), (.250, h - .05), (.246, -h + .02)], O, ax, 40, part) if False else lathe(RIM, [(.246, -h + .02), (.250, h - .05), (.258, h - .012), (.270, h - .004)], O, ax, 40, part)
    f = h - .030
    for i in range(10):                                                                                             # crossed double spokes
        t = i * 2 * math.pi / 10; a = np.array([0, math.sin(t), math.cos(t)])
        for d in (-1, 1): u = t + d * .235; b = np.array([0, math.sin(u), math.cos(u)]); bar(RIM, a * .050 + [s * (f - .030), 0, 0], b * .160 + [s * (f - .012), 0, 0], .020, .024, (s, 0, 0), part) if i % 2 == 0 else None; bar(RIM, (a * .150 if i % 2 else np.array([0, math.sin(t + d * .235), math.cos(t + d * .235)]) * .158) + [s * (f - .012), 0, 0], np.array([0, math.sin(t + d * (.125 if i % 2 else .235)), math.cos(t + d * (.125 if i % 2 else .235))]) * .262 + [s * f, 0, 0], .015, .024, (s, 0, 0), part)
    lathe(RIM, [(.072, f - .060), (.070, f - .022), (.036, f - .010), (0, f - .010)][::1 if False else -1], O, ax, 24, part); lathe(CHR, [(.030, f - .008), (.026, f - .004), (.022, f - .008)][::-1], O, ax, 20, part)
    lathe(DISC, [(.198, f - .115), (.198, f - .085), (.085, f - .085)][::-1], O, ax, 36, part); lathe(BLK, [(.0, -h + .025), (.262, -h + .025)], O, ax, 24, part); lathe(BLK, [(.262, -h + .024), (.0, -h + .024)], O, ax, 24, part)
for k in 'FR': [wheel(k, s) for s in (1, -1)]
def caliper(s):
    for k, a in (('F', math.pi), ('R', math.pi)):
        z, y, tr = AX[k]; w = .295 if k == 'F' else .305; c = np.array([s * (tr + w / 2 - .125), y, z]); q = []
        for t in np.linspace(a - .45, a + .45, 6): q.append(c + [0, .165 * math.sin(t), .165 * math.cos(t)])
        for p0, p1 in zip(q, q[1:]): bar(BLK, p0, p1, .075, .055, (0, (p0 + p1 - 2 * c)[1], (p0 + p1 - 2 * c)[2]))
mirror(caliper)

# ---------------------------------------------------------------- objects, export
root = {}
for (part, m, shell), items in PARTS.items():
    P = np.concatenate([i[0] for i in items]); F = []; n = 0; U = []; SM = []
    for p, f, uv, sm in items: SM += [sm] * len(f); F += [[a + n for a in t] for t in f]; n += len(p); U += uv if uv is not None else [None] * len(p)
    me = bpy.data.meshes.new(f'{part}_{m}{"_shell" if shell else ""}'); me.from_pydata([B3(p) for p in P], [], F); me.materials.append(MAT[m]); me.update()
    if U and U[0] is not None:
        l = me.uv_layers.new(name='UVMap'); [setattr(l.data[lp.index], 'uv', U[lp.vertex_index][:2]) for lp in me.loops]; me.normals_split_custom_set_from_vertices([Vector(B3(u[2:])).normalized() for u in U])
    me.polygons.foreach_set('use_smooth', SM)
    if part not in root:
        e = bpy.data.objects.new(part, None); bpy.context.collection.objects.link(e); root[part] = e
        if part != 'body': z, y, tr = AX[part[6]]; e.location = B3((tr * (1 if part[7] == 'L' else -1), y, z))
    obj(me.name, me, root[part])
bpy.data.objects.remove(bo); bpy.data.objects.remove(co); bpy.context.view_layer.update()
a = [np.array(o.matrix_world @ v.co) for o in bpy.data.objects if o.type == 'MESH' for v in o.data.vertices]; a = np.array(a); print('size x', np.ptp(a[:, 0]).round(3), 'z', (-a[:, 1]).min().round(3), (-a[:, 1]).max().round(3), 'top', a[:, 2].max().round(3)); print('tris', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'))
bpy.ops.wm.save_as_mainfile(filepath=f'{HERE}/safetycar.blend')
bpy.ops.export_scene.gltf(filepath=f'{B}/safetycar.glb', export_format='GLB', export_yup=True, export_apply=False, export_tangents=False, export_cameras=False, export_lights=False)
