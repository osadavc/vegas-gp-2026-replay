"""Ground paint as flat polygons: shapes are cut into the triangles of the surface below them, so they follow it exactly."""
import math
import numpy as np, mapbox_earcut as ec
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import STRtree
from shapely.affinity import affine_transform
from fontTools.ttLib import TTFont, TTCollection
from fontTools.pens.recordingPen import DecomposingRecordingPen
from draw import FN
def polys(g): return [] if g.is_empty else [g] if g.geom_type == 'Polygon' else [q for p in getattr(g, 'geoms', []) for q in polys(p)]
def tri2(p):
    r = [np.asarray(p.exterior.coords)[:-1]]+[np.asarray(i.coords)[:-1] for i in p.interiors]; v = np.concatenate(r)[:, :2]; return v, ec.triangulate_float64(v, np.cumsum([len(q) for q in r]).astype(np.uint32)).reshape(-1, 3)
def glyphs(s, f):
    """Text as polygons: em units, baseline at y = 0, starting at x = 0."""
    path, i = FN[f]; t = TTCollection(path).fonts[i] if path.endswith('ttc') else TTFont(path); G, cm, u, x, out = t.getGlyphSet(), t.getBestCmap(), t['head'].unitsPerEm, 0, []
    for c in s:
        g = G[cm[ord(c)]]; pen = DecomposingRecordingPen(G); g.draw(pen); cs, cur = [], []
        for op, a in pen.value:
            if op == 'moveTo': cur = [a[0]]
            elif op == 'lineTo': cur.append(a[0])
            elif op == 'qCurveTo':
                q = list(a); p0 = cur[-1]
                for k in range(len(q)-1): e = q[k+1] if k == len(q)-2 else ((q[k][0]+q[k+1][0])/2, (q[k][1]+q[k+1][1])/2); cur += [tuple((1-w)**2*np.array(p0)+2*w*(1-w)*np.array(q[k])+w*w*np.array(e)) for w in (.25, .5, .75, 1)]; p0 = e
            elif op == 'curveTo': p0 = np.array(cur[-1]); b, c_, d = map(np.array, a); cur += [tuple((1-w)**3*p0+3*w*(1-w)**2*b+3*w*w*(1-w)*c_+w**3*d) for w in (.2, .4, .6, .8, 1)]
            elif op in ('closePath', 'endPath'): cs.append(cur)
        g_ = Polygon()
        for q in cs: g_ = g_.symmetric_difference(Polygon(q).buffer(0))
        out.append(affine_transform(g_, [1/u, 0, 0, 1/u, x/u, 0])); x += g.width
    return unary_union(out), x/u
def star(x, y, r, n=4, k=.26, rot=0., ring=0.):
    a = rot+np.arange(2*n)*math.pi/n; q = np.where(np.arange(2*n) % 2 == 0, r, r*k); p = Polygon(np.c_[x+q*np.cos(a), y+q*np.sin(a)]); return p.difference(p.buffer(-ring)) if ring else p
def strokes(lines, w): return unary_union([LineString(l).buffer(w/2, cap_style='round', join_style='round', quad_segs=2) for l in lines])
def cut(tris, layers, base=None):
    """tris (n, 3, 3) world triangles seen from above; layers [(material, geometry in x, z)], earlier ones win. Yields material, points, faces."""
    done = Polygon(); L = []
    for m, g in layers: g = g.buffer(0); L.append((m, g.difference(done))); done = done.union(g)
    T2 = [Polygon(t[:, [0, 2]]) for t in tris]; out = {}
    def put(m, g, t):
        n = np.cross(t[1]-t[0], t[2]-t[0])
        for p in polys(g):
            if p.area < 1e-5: continue
            v, f = tri2(p); y = t[0, 1]-(n[0]*(v[:, 0]-t[0, 0])+n[2]*(v[:, 1]-t[0, 2]))/n[1]; w = np.stack([v[:, 0], y, v[:, 1]], 1); a, b, c = (w[f[:, i]] for i in range(3)); up = np.cross(b-a, c-a)[:, 1] > 0; f = np.where(up[:, None], f, f[:, ::-1]); P_, F_ = out.setdefault(m, ([], [])); F_.append(f+sum(map(len, P_))); P_.append(w)
    parts = [(m, polys(g)) for m, g in L]
    for m, ps in parts:
        if not ps: continue
        tr = STRtree(T2)
        for p in ps:
            for i in tr.query(p, 'intersects'): put(m, p.intersection(T2[i]), tris[i])
    if base:
        tr = STRtree([p for _, ps in parts for p in ps]); al = [p for _, ps in parts for p in ps]
        for t, q in zip(tris, T2):
            h = tr.query(q, 'intersects') if al else []; put(base, q.difference(unary_union([al[i] for i in h])) if len(h) else q, t)
    return {m: (np.concatenate(a), np.concatenate(b)) for m, (a, b) in out.items()}
