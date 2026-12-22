"""Mesh kit for the pit building. Runs inside Blender (tools/bl). Everything is built in the local frame of the pit straight:
u = metres along the lap from the timing line, v = metres left of the centreline, w = height above the pit lane.
Colours are light as the camera sees it (scene-linear, asphalt = 0.20), stored in COLOR_0 and multiplied by GAIN in the material."""
import json, math, os, struct, sys
from collections import defaultdict
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frame import *
HERE = os.path.dirname(os.path.abspath(__file__)); B = f'{HERE}/build'
ART = json.load(open(f'{B}/art.json')); GAIN = 10.; PIC = {}
for _f, _m in (('art', 'M_PadArt'), ('art2', 'M_PadArt2'), ('art3', 'M_TrackArt')):
    if os.path.exists(f'{B}/{_f}.json'): _j = json.load(open(f'{B}/{_f}.json')); PIC.update({n: (_m, r, _j['size']) for n, r in _j['r'].items()})
_u = (TX - O) @ D; _v = (TX - O) @ L; _m = np.hypot(_u - 140, _v) < 420; _m &= np.abs(_v) < 60; _o = np.argsort(_u[_m]); ZU, ZH = _u[_m][_o], TH[_m][_o]
_k = (ZU > -60) & (ZU < 300); ZU, ZH = ZU[_k], ZH[_k]; WALLV = _v[_m][_o][_k] + np.array(TR['wallLeft'])[_m][_o][_k]
def base(u): return np.interp(u, ZU, ZH)
def wallv(u): return np.interp(u, ZU, WALLV)
def world(p):
    p = np.asarray(p, float); q = xy(p[..., 0], p[..., 1]); return np.stack([q[..., 0], q[..., 1], base(p[..., 0]) + p[..., 2]], -1)
def yaw_world(du, dv):
    """Three.js yaw (0 = +Z, + towards +X) of a direction given in the local frame."""
    d = du * D + dv * L; return math.atan2(d[0], -d[1])

# scene-linear light <-> what the broadcast picture shows (docs/CONTRACTS.md), minus the TV colour balance
_S = np.array([0, 20, 28, 77, 125, 146, 197, 221, 230, 255.]); _L = np.log([.0015, .005, .01, .07, .2, .3, 1., 2., 3., 8.])
def shown(r, g=None, b=None):
    """Light for a pixel value measured in a TV frame."""
    c = np.array([r, r if g is None else g, r if b is None else b], float); return np.exp(np.interp(c, _S, _L)) * np.array([1 / 1.045, 1., 1 / .88])
def srgb(r, g, b): c = np.array([r, g, b]) / 255.; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def grey(x): return np.array([x, x, x], float)

MATS = {}
def material(name, **k): MATS[name] = dict(name=name, **k); return name
SCENE = defaultdict(lambda: dict(p=[], uv=[], uv1=[], c=[], i=[], n=0)); CTX = ['main']
class chunk:
    def __init__(s, n): s.n = n
    def __enter__(s): s.o = CTX[0]; CTX[0] = s.n
    def __exit__(s, *a): CTX[0] = s.o
def add(mat, p, tri, uv=None, col=(1, 1, 1), uv1=None):
    p = np.asarray(p, float).reshape(-1, 3); n = len(p); b = SCENE[(CTX[0], mat)]
    b['p'].append(p); b['uv'].append(np.zeros((n, 2)) if uv is None else np.asarray(uv, float).reshape(-1, 2)); b['uv1'].append(np.zeros((n, 2)) if uv1 is None else np.asarray(uv1, float).reshape(-1, 2))
    b['c'].append(np.broadcast_to(np.asarray(col, float), (n, 3)).copy()); b['i'].append(np.asarray(tri, int).reshape(-1, 3) + b['n']); b['n'] += n
def rect(name, flip=False):
    """Corner UVs (bottom-left, bottom-right, top-right, top-left) of an atlas picture; v up."""
    _, (x, y, w, h), (W, H) = PIC[name]; a, b, c, d = x / W, (x + w) / W, 1 - (y + h) / H, 1 - y / H
    if flip: a, b = b, a
    return np.array([[a, c], [b, c], [b, d], [a, d]])
def sub(name, x0, x1, y0=0., y1=1.):
    r = rect(name); lo, hi = r[0], r[2]; q = lambda x, y: lo + (hi - lo) * np.array([x, y]); return np.array([q(x0, y0), q(x1, y0), q(x1, y1), q(x0, y1)])
def quad(mat, a, b, c, d, col=(1, 1, 1), uv=None, uv1=None): add(mat, [a, b, c, d], [[0, 1, 2], [0, 2, 3]], uv, col, uv1)
def art(name, a, b, c, d, lum=1., uv=None): quad(PIC[name or 'white'][0], a, b, c, d, np.broadcast_to(np.asarray(lum, float), (3,)), rect(name) if uv is None else uv)
def grid(mat, o, x, y, nx, ny, col=(1, 1, 1), uv=None, uv1=None):
    """Subdivided parallelogram; col(s, t, P) and uv(s, t, P) may be functions."""
    s, t = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, ny + 1)); s, t = s.ravel(), t.ravel(); P = np.asarray(o, float) + s[:, None] * np.asarray(x, float) + t[:, None] * np.asarray(y, float)
    r = np.arange(ny)[:, None] * (nx + 1) + np.arange(nx)[None]; r = r.ravel(); T = np.concatenate([np.stack([r, r + 1, r + nx + 2], 1), np.stack([r, r + nx + 2, r + nx + 1], 1)])
    f = lambda g: g(s, t, P) if callable(g) else g
    add(mat, P, T, f(uv), f(col), f(uv1))
FACES = dict(f=((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), b=((1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)), l=((0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)), r=((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)), t=((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)), d=((0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0)))
def shade(c, k):
    """Light per face for an object standing under the pit lights: k scales front, back, sides, top, bottom."""
    return c
def box(mat, lo, hi, col=(1, 1, 1), faces='fblrtd', k=None, tile=None, dark=0.):
    """Axis-aligned box in (u, v, w). f = towards the track. k = light per face, dark = share lost at the foot, tile = metres per texture repeat."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); K = dict(f=1., b=.55, l=.78, r=.78, t=1.15, d=.45); K.update(k or {})
    for f in faces:
        q = np.array(FACES[f], float); P = lo + q * (hi - lo); c = np.broadcast_to(np.asarray(col, float) * K[f], (4, 3)).copy(); uv = None
        if dark and f in 'fblr': c[q[:, 2] == 0] *= 1 - dark
        if tile: ax = dict(f=(0, 2), b=(0, 2), l=(1, 2), r=(1, 2), t=(0, 1), d=(0, 1))[f]; uv = P[:, ax] / tile
        add(mat, P, [[0, 1, 2], [0, 2, 3]], uv, c)
def beam(mat, a, b, w, h=None, col=(1, 1, 1), ends=False):
    a, b = np.asarray(a, float), np.asarray(b, float); t = b - a; n = np.linalg.norm(t)
    if n < 1e-5: return
    t /= n; ref = np.array([0, 0, 1.]) if abs(t[2]) < .95 else np.array([1., 0, 0]); x = np.cross(t, ref); x /= np.linalg.norm(x); y = np.cross(x, t); h = h or w; X, Y = x * w / 2, y * h / 2; c = np.asarray(col, float)
    for p, q, m in ((-X - Y, X - Y, -y), (X - Y, X + Y, x), (X + Y, -X + Y, y), (-X + Y, -X - Y, -x)):
        k = .72 + .33 * m[2] + .12 * -m[1]; P = [a + p, a + q, b + q, b + p]; N = np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0]))
        if N @ m < 0: P = P[::-1]
        quad(mat, *P, col=c * k)
    if ends:
        for o, s in ((a, -1), (b, 1)):
            P = [o - X - Y, o + X - Y, o + X + Y, o - X + Y]; N = np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0])); quad(mat, *(P if N @ t * s > 0 else P[::-1]), col=c * .8)
def tube(mat, pts, r, col=(1, 1, 1), seg=6, cap=False):
    P = np.asarray(pts, float); n = len(P); T = np.gradient(P, axis=0) if n > 2 else np.repeat((P[1] - P[0])[None], 2, 0); T = T / np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    ref = np.array([0, 0, 1.]) if abs(T[0][2]) < .9 else np.array([1., 0, 0]); u = np.cross(ref, T[0]); u /= np.linalg.norm(u); U = []
    for k in range(n): u = u - T[k] * (u @ T[k]); u /= np.linalg.norm(u); U.append(u)
    U = np.array(U); V = np.cross(T, U); a = np.arange(seg) * 2 * math.pi / seg; r = np.broadcast_to(np.asarray(r, float), (n,)); N = U[:, None] * np.cos(a)[None, :, None] + V[:, None] * np.sin(a)[None, :, None]
    p = (P[:, None] + N * r[:, None, None]).reshape(-1, 3); c = np.asarray(col, float) * (.75 + .3 * N[..., 2] - .1 * N[..., 1]).reshape(-1, 1); t = []
    for k in range(n - 1):
        for j in range(seg): j2 = (j + 1) % seg; x, y, z, q = k * seg + j, k * seg + j2, (k + 1) * seg + j2, (k + 1) * seg + j; t += [[x, y, z], [x, z, q]]
    if cap: t += [[0, j + 1, j] for j in range(1, seg - 1)] + [[(n - 1) * seg, (n - 1) * seg + j, (n - 1) * seg + j + 1] for j in range(1, seg - 1)]
    add(mat, p, t, None, c)
def disc(mat, c, ax, r, col, seg=20, uv=None, r0=0.):
    """Flat disc (or ring) facing ax."""
    ax = np.asarray(ax, float) / np.linalg.norm(ax); ref = np.array([0, 0, 1.]) if abs(ax[2]) < .9 else np.array([1., 0, 0]); x = np.cross(ref, ax); x /= np.linalg.norm(x); y = np.cross(ax, x); a = np.arange(seg) * 2 * math.pi / seg; e = x * np.cos(a)[:, None] + y * np.sin(a)[:, None]; c = np.asarray(c, float)
    if r0: add(mat, np.concatenate([c + e * r0, c + e * r]), [t for j in range(seg) for t in ([j, seg + j, seg + (j + 1) % seg], [j, seg + (j + 1) % seg, (j + 1) % seg])], uv, col)
    else: add(mat, c + e * r, [[0, j, j + 1] for j in range(1, seg - 1)], uv, col)
def tess(rings):
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    return np.array(tessellate_polygon([[Vector((*q, 0.)) for q in r] for r in rings]), int)
def plate(mat, ring, w0, w1, col, side=None, uvs=None, bottom=None, holes=()):
    """Horizontal slab with a polygon outline in (u, v), from w0 to w1."""
    ring = [np.asarray(r, float) for r in (ring, *holes)]
    for i, r in enumerate(ring):
        a = np.sum(r[:, 0] * np.roll(r[:, 1], -1) - np.roll(r[:, 0], -1) * r[:, 1])
        if (a < 0) == (i == 0): ring[i] = r[::-1]
    V = np.concatenate(ring); T = tess(ring); e = V[T]; cr = (e[:, 1, 0] - e[:, 0, 0]) * (e[:, 2, 1] - e[:, 0, 1]) - (e[:, 1, 1] - e[:, 0, 1]) * (e[:, 2, 0] - e[:, 0, 0]); T[cr < 0] = T[cr < 0][:, ::-1]
    P = np.c_[V, np.full(len(V), w1)]; add(mat, P, T, uvs(P) if uvs else None, col(P) if callable(col) else col)
    if bottom is not None: P2 = np.c_[V, np.full(len(V), w0)]; add(mat, P2, T[:, ::-1], uvs(P2) if uvs else None, bottom)
    if side is not None:
        for r in ring:
            for a, b in zip(r, np.roll(r, -1, 0)): d = b - a; n = np.array([d[1], -d[0]]) / max(np.hypot(*d), 1e-9); quad(side[0], (*a, w0), (*b, w0), (*b, w1), (*a, w1), np.asarray(side[1], float) * (.75 - .3 * n[1]), np.array([[0, w0], [np.hypot(*d), w0], [np.hypot(*d), w1], [0, w1]]) / 5.)

def write_glb(path, name, flat=False):
    """One node per part of the chunk ('name' or 'name/part'), so that the engine can skip parts outside the picture. flat: points are Blender world metres already."""
    blob = bytearray(); J = dict(asset=dict(version='2.0', generator='vegas paddock kit (Blender)'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)]); ext = set(); tid = {}; tris = 0
    def view(b, target=None):
        while len(blob) % 4: blob.append(0)
        v = dict(buffer=0, byteOffset=len(blob), byteLength=len(b)); blob.extend(b)
        if target: v['target'] = target
        J['bufferViews'].append(v); return len(J['bufferViews']) - 1
    def acc(a, typ, ct, target, norm=False):
        d = dict(bufferView=view(a.tobytes(), target), componentType=ct, count=len(a), type=typ)
        if norm: d['normalized'] = True
        if typ == 'VEC3' and ct == 5126: d['min'], d['max'] = a.min(0).tolist(), a.max(0).tolist()
        J['accessors'].append(d); return len(J['accessors']) - 1
    def tex(f):
        if f not in tid:
            J['images'].append(dict(bufferView=view(open(f, 'rb').read()), mimeType='image/png' if f.endswith('png') else 'image/webp', name=os.path.basename(f).split('.')[0])); i = len(J['images']) - 1
            if f.endswith('webp'): J['textures'].append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=i)))); ext.add('EXT_texture_webp')
            else: J['textures'].append(dict(sampler=0, source=i))
            tid[f] = len(J['textures']) - 1
        return tid[f]
    parts = defaultdict(list); stats = defaultdict(int); mid = {}
    for (ch, mn), b in SCENE.items():
        if ch.split('/')[0] != name or not b['p']: continue
        m = MATS[mn]; p = np.concatenate(b['p']); p = p if flat else world(p); i = np.concatenate(b['i']); c = np.concatenate(b['c']); uv = np.concatenate(b['uv']); uv1 = np.concatenate(b['uv1'])
        at = dict(POSITION=acc(np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1).astype(np.float32), 'VEC3', 5126, 34962)); unlit = m.get('unlit', True)
        if not unlit:
            n = np.zeros_like(p); fn = np.cross(p[i[:, 1]] - p[i[:, 0]], p[i[:, 2]] - p[i[:, 0]]); [np.add.at(n, i[:, k], fn) for k in range(3)]; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); at['NORMAL'] = acc(np.stack([n[:, 0], n[:, 2], -n[:, 1]], 1).astype(np.float32), 'VEC3', 5126, 34962)
        if m.get('map') or m.get('emap'): at['TEXCOORD_0'] = acc(np.stack([uv[:, 0], 1 - uv[:, 1]], 1).astype(np.float32), 'VEC2', 5126, 34962)
        if m.get('emap'): at['TEXCOORD_1'] = acc(np.stack([uv1[:, 0], 1 - uv1[:, 1]], 1).astype(np.float32), 'VEC2', 5126, 34962)
        if unlit or m.get('vcol'): at['COLOR_0'] = acc(np.concatenate([(np.clip(c / (GAIN if unlit else 1.), 0, 1) * 65535 + .5).astype(np.uint16), np.full((len(c), 1), 65535, np.uint16)], 1) if not m.get('shadow') else np.c_[np.zeros((len(c), 3)), np.clip(c[:, 0], 0, 1) * 65535].astype(np.uint16), 'VEC4', 5123, 34962, True)
        if mn in mid: parts[ch].append(dict(attributes=at, indices=acc(i.astype(np.uint32).ravel(), 'SCALAR', 5125, 34963), material=mid[mn])); tris += len(i); stats[mn] += len(i); continue
        d = dict(name=mn, pbrMetallicRoughness=dict(metallicFactor=m.get('metal', 0.), roughnessFactor=m.get('rough', .9), baseColorFactor=[*(m.get('base', (1, 1, 1)) if not unlit else (GAIN,) * 3), m.get('opacity', 1.)]))
        if m.get('map'): d['pbrMetallicRoughness']['baseColorTexture'] = dict(index=tex(m['map']))
        if m.get('emap'): d['emissiveTexture'] = dict(index=tex(m['emap']), texCoord=1); d['emissiveFactor'] = [1, 1, 1]
        if m.get('emissive'): d['emissiveFactor'] = list(m['emissive'])
        if m.get('strength'): d.setdefault('extensions', {})['KHR_materials_emissive_strength'] = dict(emissiveStrength=m['strength']); ext.add('KHR_materials_emissive_strength')
        if unlit: d.setdefault('extensions', {})['KHR_materials_unlit'] = {}; ext.add('KHR_materials_unlit')
        if m.get('alpha'): d['alphaMode'] = m['alpha']; d.update(dict(alphaCutoff=m.get('cutoff', .5)) if m['alpha'] == 'MASK' else {})
        if m.get('double'): d['doubleSided'] = True
        J['materials'].append(d); mid[mn] = len(J['materials']) - 1; parts[ch].append(dict(attributes=at, indices=acc(i.astype(np.uint32).ravel(), 'SCALAR', 5125, 34963), material=len(J['materials']) - 1)); tris += len(i); stats[mn] += len(i)
    for n_, pr in parts.items(): J['meshes'].append(dict(name='paddock_' + n_.replace('/', '_'), primitives=pr)); J['nodes'].append(dict(name='paddock_' + n_.replace('/', '_'), mesh=len(J['meshes']) - 1)); J['scenes'][0]['nodes'].append(len(J['nodes']) - 1)
    while len(blob) % 4: blob.append(0)
    J['extensionsUsed'] = sorted(ext); J['buffers'] = [dict(byteLength=len(blob))]; J = {k: v for k, v in J.items() if v != []}; js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
    with open(path, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + bytes(blob))
    print(f'{os.path.basename(path)}: {tris:,} tris, {sum(map(len, parts.values()))} draws', dict(stats)); return tris
def to_blender():
    """The same meshes as Blender objects, so that paddock.blend can be opened and inspected."""
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for (ch, mn), b in SCENE.items():
        if not b['p']: continue
        col = bpy.data.collections.get(ch) or bpy.data.collections.new(ch)
        if ch not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(col)
        p = world(np.concatenate(b['p'])); i = np.concatenate(b['i']); c = np.concatenate(b['c']); uv = np.concatenate(b['uv']); me = bpy.data.meshes.new(f'{ch}_{mn}'); me.vertices.add(len(p)); me.vertices.foreach_set('co', p.astype(np.float32).ravel())
        me.loops.add(i.size); me.loops.foreach_set('vertex_index', i.ravel().astype(np.int32)); me.polygons.add(len(i)); me.polygons.foreach_set('loop_start', np.arange(0, i.size, 3, dtype=np.int32)); me.update(calc_edges=True)
        me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv[i.ravel()].astype(np.float32).ravel()); a = me.color_attributes.new('light', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[c, np.ones(len(c))].astype(np.float32).ravel())
        m = bpy.data.materials.get(mn)
        if not m:
            m = bpy.data.materials.new(mn); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); e = t.nodes.new('ShaderNodeEmission'); k = t.nodes.new('ShaderNodeVertexColor'); k.layer_name = 'light'; t.links.new(e.outputs[0], o.inputs[0]); s = MATS[mn]
            if s.get('map'): g = t.nodes.new('ShaderNodeTexImage'); g.image = bpy.data.images.load(s['map'], check_existing=True); x = t.nodes.new('ShaderNodeVectorMath'); x.operation = 'MULTIPLY'; t.links.new(g.outputs[0], x.inputs[0]); t.links.new(k.outputs[0], x.inputs[1]); t.links.new(x.outputs[0], e.inputs[0])
            else: t.links.new(k.outputs[0], e.inputs[0])
        me.materials.append(m); col.objects.link(bpy.data.objects.new(me.name, me))
    bpy.ops.wm.save_as_mainfile(filepath=f'{HERE}/paddock.blend', compress=True)
