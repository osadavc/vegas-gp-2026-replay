"""Geometry kit for the circuit: positions on the track frame (s along the lap, d to the left, h above the road), mesh buffers per part, material and 500 m sector, and a small GLB writer.
World = three.js: X, Y up, Z. All arrays come from data/geo/track_draft.json (published as public/data/track.json), so a change of widths only needs a re-run."""
import json, math, os, struct
from collections import defaultdict
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE+'/../../..'); T = json.load(open(ROOT+'/data/geo/track_draft.json'))
N, ST, L = T['count'], T['step'], T['length']; A = {k: np.array(T[k], float) for k in ('x', 'y', 'z', 'leftX', 'leftZ', 'widthLeft', 'widthRight', 'wallLeft', 'wallRight')}
def ip(k, s): j = (np.asarray(s, float) % L)/ST; i = np.floor(j).astype(int) % N; f = j-np.floor(j); a = A[k]; return a[i]*(1-f)+a[(i+1) % N]*f
def wl(s): return ip('wallLeft', s)
def wr(s): return ip('wallRight', s)
def P(s, d=0., h=0.):
    s, d, h = np.broadcast_arrays(np.asarray(s, float), np.asarray(d, float), np.asarray(h, float)); return np.stack([ip('x', s)+ip('leftX', s)*d, ip('y', s)+h, ip('z', s)+ip('leftZ', s)*d], -1)
def left(s): v = np.stack([ip('leftX', s), np.zeros_like(np.asarray(s, float)), ip('leftZ', s)], -1); return v/np.linalg.norm(v, axis=-1, keepdims=True)
def ahead(s): v = P(np.asarray(s, float)+.5)-P(np.asarray(s, float)-.5); return v/np.linalg.norm(v, axis=-1, keepdims=True)
SECT = 500.
BUF = defaultdict(lambda: dict(p=[], n=[], uv=[], c=[], i=[], k=0)); MATS = {}
def mat(name, **k): MATS[name] = k; return name
def add(part, m, p, tri, uv=None, col=None, nrm=None, sector=None, node=None):
    """Triangles are given counter-clockwise seen from outside. Without normals: flat, vertices split per face."""
    p = np.asarray(p, float).reshape(-1, 3); tri = np.asarray(tri, int).reshape(-1, 3); uv = np.zeros((len(p), 2)) if uv is None else np.asarray(uv, float).reshape(-1, 2); col = None if col is None else np.broadcast_to(np.asarray(col, float), (len(p), 3))
    if nrm is None:
        a, b, c = p[tri[:, 0]], p[tri[:, 1]], p[tri[:, 2]]; nn = np.cross(b-a, c-a); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-12); nrm = np.repeat(nn, 3, 0); p = p[tri].reshape(-1, 3); uv = uv[tri].reshape(-1, 2); col = None if col is None else col[tri].reshape(-1, 3); tri = np.arange(len(p)).reshape(-1, 3)
    else: nrm = np.broadcast_to(np.asarray(nrm, float).reshape(-1, 3), (len(p), 3))
    b = BUF[(part, node or m, m, sector if sector is not None else 0)]; b['p'].append(p); b['n'].append(nrm); b['uv'].append(uv); b['i'].append(tri+b['k']); b['k'] += len(p); b['c'].append(np.ones((len(p), 3)) if col is None else col)
def sec(s): return int((s % L)//SECT)
def quads(part, m, a, b, c, d, uv=None, col=None, nrm=None, sector=None, node=None):
    """Many quads at once: a, b, c, d are (n, 3) corner arrays, counter-clockwise; uv (n, 4, 2); nrm (n, 3)."""
    q = np.stack([a, b, c, d], 1); n = len(q); t = np.arange(n)[:, None]*4; tri = np.concatenate([t+[0, 1, 2], t+[0, 2, 3]], 1).reshape(-1, 3)
    if nrm is None: nrm = np.cross(q[:, 1]-q[:, 0], q[:, 3]-q[:, 0]); nrm = nrm/np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
    col = None if col is None else np.repeat(np.broadcast_to(np.asarray(col, float), (n, 3)), 4, 0); add(part, m, q.reshape(-1, 3), tri, None if uv is None else np.asarray(uv).reshape(-1, 2), col, np.repeat(nrm, 4, 0), sector, node)
def strip(part, m, S, prof, uvw=None, col=None, sector=None, flip=False):
    """Sweep a profile along S. prof: list of (d array or number, h array or number); faces between neighbours, flat across, smooth along."""
    S = np.asarray(S, float); R = [P(S, d, h) for d, h in prof]
    for k in range(len(R)-1):
        a, b = R[k], R[k+1]; t = np.gradient(a, axis=0); nn = np.cross(b-a, t) if not flip else np.cross(t, b-a); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-12); n = len(S); p = np.concatenate([a, b]); i = np.arange(n-1); q = np.stack([i, i+1, i+n+1, i+n], 1)
        tri = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]) if flip else np.concatenate([q[:, [0, 2, 1]], q[:, [0, 3, 2]]]); uv = None if uvw is None else np.concatenate([np.c_[S*uvw[0], np.full(n, uvw[1][k])], np.c_[S*uvw[0], np.full(n, uvw[1][k+1])]]); add(part, m, p, tri, uv, None if col is None else col[k] if isinstance(col, list) else col, np.concatenate([nn, nn]), sector)
def beams(part, m, a, b, w, sector=None, col=None, sides=4, ref=(0, 1, 0), node=None):
    """Straight bars from a[i] to b[i], square (4 sides) or three-sided, no end caps."""
    a, b = np.atleast_2d(np.asarray(a, float)), np.atleast_2d(np.asarray(b, float)); t = b-a; t = t/np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); r = np.broadcast_to(np.asarray(ref, float), t.shape).copy(); r[np.abs((t*r).sum(1)) > .95] = (1, 0, 0) if abs(ref[1]) > .5 else (0, 1, 0)
    x = np.cross(t, r); x /= np.linalg.norm(x, axis=1, keepdims=True); y = np.cross(x, t); an = (np.arange(sides)+.5)*2*np.pi/sides; R = w/2/np.cos(np.pi/sides); w_ = np.broadcast_to(np.asarray(R, float), (len(a),))[:, None]; C = [x*np.cos(q)*w_+y*np.sin(q)*w_ for q in an]
    for k in range(sides): p, q = C[k], C[(k+1) % sides]; quads(part, m, a+p, a+q, b+q, b+p, col=col, sector=sector, node=node)
def boxes(part, m, o, x, y, z, sector=None, col=None, faces='xXyYzZ', uvs=None, node=None):
    """Boxes from corner o with edge vectors x, y, z (right-handed)."""
    o, x, y, z = (np.atleast_2d(np.asarray(v, float)) for v in (o, x, y, z)); o, x, y, z = np.broadcast_arrays(o, x, y, z); lh = (np.cross(x, y)*z).sum(1, keepdims=True) < 0; o, x = np.where(lh, o+x, o), np.where(lh, -x, x); F = dict(x=(o, z, y), X=(o+x, y, z), y=(o, x, z), Y=(o+y, z, x), z=(o, y, x), Z=(o+z, x, y))
    for f in faces: p, u, v = F[f]; quads(part, m, p, p+u, p+u+v, p+v, col=col, sector=sector, uv=None if uvs is None or f not in uvs else np.broadcast_to(np.asarray(uvs[f], float), (len(o), 4, 2)), node=node)
def write(path, part, tex):
    """tex: name -> image file. One node per buffer, moved to its own centre so 16-bit positions stay fine."""
    js = dict(asset=dict(version='2.0', generator='circuit kit'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497), dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)], accessors=[], bufferViews=[], buffers=[{}], extensionsUsed=['KHR_materials_emissive_strength']); blob = bytearray(); mi, ti = {}, {}
    def view(b, target=None): v = dict(buffer=0, byteOffset=len(blob), byteLength=len(b)); (v.update(target=target) if target else None); blob.extend(b); blob.extend(b'\0'*(-len(blob) % 4)); js['bufferViews'].append(v); return len(js['bufferViews'])-1
    def acc(a, ty, ct, target, mm=False): d = dict(bufferView=view(a.tobytes(), target), componentType=ct, count=len(a), type=ty); (d.update(min=a.min(0).tolist(), max=a.max(0).tolist()) if mm else None); js['accessors'].append(d); return len(js['accessors'])-1
    def texture(n):
        if n not in ti: f = tex[n]; js['images'].append(dict(name=n, mimeType='image/png', bufferView=view(open(f, 'rb').read()))); js['textures'].append(dict(source=len(js['images'])-1, sampler=1 if n in ('boards', 'art') else 0)); ti[n] = len(js['textures'])-1
        return dict(index=ti[n])
    def material(n):
        if n not in mi:
            k = MATS[n]; pb = dict(baseColorFactor=[*k.get('color', (1, 1, 1)), k.get('opacity', 1)], roughnessFactor=k.get('rough', .8), metallicFactor=k.get('metal', 0)); d = dict(name=n, pbrMetallicRoughness=pb)
            if 'map' in k: pb['baseColorTexture'] = texture(k['map'])
            if 'normal' in k: d['normalTexture'] = dict(**texture(k['normal']), scale=k.get('nscale', 1))
            if 'emit' in k: d['emissiveFactor'] = list(k.get('ecolor', (1, 1, 1))); d['extensions'] = dict(KHR_materials_emissive_strength=dict(emissiveStrength=k['emit'])); (d.update(emissiveTexture=texture(k['map'])) if 'map' in k else None)
            if k.get('alpha'): d['alphaMode'] = k['alpha']; (d.update(alphaCutoff=k.get('cut', .5)) if k['alpha'] == 'MASK' else None)
            if k.get('double'): d['doubleSided'] = True
            if 'extras' in k: d['extras'] = k['extras']
            js['materials'].append(d); mi[n] = len(js['materials'])-1
        return mi[n]
    tot = 0
    for (pt, node, m, sc), b in sorted(BUF.items(), key=lambda q: (q[0][1], q[0][3])):
        if pt != part: continue
        p, n, uv, c, i = (np.concatenate(b[k]) for k in ('p', 'n', 'uv', 'c', 'i')); o = np.round((p.min(0)+p.max(0))/2, 2) if not node.startswith('startlight') else np.round(p.mean(0), 3); at = dict(POSITION=acc((p-o).astype('<f4'), 'VEC3', 5126, 34962, True), NORMAL=acc(n.astype('<f4'), 'VEC3', 5126, 34962))
        if np.any(uv): at['TEXCOORD_0'] = acc(uv.astype('<f4'), 'VEC2', 5126, 34962)
        if not np.all(c == 1): at['COLOR_0'] = acc(c.astype('<f4'), 'VEC3', 5126, 34962)
        js['meshes'].append(dict(name=node, primitives=[dict(attributes=at, indices=acc(i.astype('<u4').ravel(), 'SCALAR', 5125, 34963), material=material(m))])); js['nodes'].append(dict(name=node if node.startswith('startlight') else f'{node}_{sc:02d}', mesh=len(js['meshes'])-1, translation=o.tolist())); js['scenes'][0]['nodes'].append(len(js['nodes'])-1); tot += len(i)
    js['buffers'][0]['byteLength'] = len(blob); [js.pop(k) for k in ('textures', 'images') if not js[k]]; q = json.dumps(js, separators=(',', ':')).encode(); q += b' '*(-len(q) % 4); blob += b'\0'*(-len(blob) % 4)
    open(path, 'wb').write(struct.pack('<III', 0x46546c67, 2, 28+len(q)+len(blob))+struct.pack('<II', len(q), 0x4e4f534a)+q+struct.pack('<II', len(blob), 0x4e4942)+bytes(blob)); print(os.path.basename(path), len(js['meshes']), 'meshes', tot, 'tris', round(len(blob)/1e6, 1), 'MB raw')
