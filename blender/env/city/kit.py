"""City building kit: world frame, terrain, mesh batches, text, night-light bake and GLB writer.
Build frame is x east, y north, z up (metres); glTF is written as (x, z, -y)."""
import json, math, os, struct
from collections import defaultdict
from functools import lru_cache
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, MultiPolygon, MultiPoint
from shapely.ops import unary_union
import mapbox_earcut as earcut

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../..'))
OUT = os.path.join(HERE, 'build'); os.makedirs(OUT, exist_ok=True)
F = json.load(open(f'{ROOT}/data/geo/frame.json')); TR = json.load(open(f'{ROOT}/public/data/track.json'))
_c, _s = math.cos(F['rotationRad']), math.sin(F['rotationRad'])

def world(lat, lon):
    e = (np.asarray(lon) - F['lon0']) * F['mPerDegLon']; n = (np.asarray(lat) - F['lat0']) * F['mPerDegLat']
    return F['scale'] * (e * _c - n * _s) + F['tx'], F['scale'] * (e * _s + n * _c) + F['ty']
def latlon(x, y):
    u = (np.asarray(x) - F['tx']) / F['scale']; v = (np.asarray(y) - F['ty']) / F['scale']
    return F['lat0'] + (-u * _s + v * _c) / F['mPerDegLat'], F['lon0'] + (u * _c + v * _s) / F['mPerDegLon']

# ---------------------------------------------------------------- terrain and track
META = json.load(open(f'{ROOT}/data/geo/imagery/meta.json')); DEM = np.load(f'{ROOT}/data/geo/imagery/dem.npy')
def _merc(x, y):
    la, lo = latlon(x, y); R = 6378137.0
    return R * np.radians(lo), R * np.log(np.tan(np.pi / 4 + np.radians(la) / 2))
def img_px(which, x, y):
    m = META[which]; X, Y = _merc(x, y)
    return (X - m['x0']) / m['res'] - .5, (m['y1'] - Y) / m['res'] - .5
def dem(x, y):
    c, r = img_px('dem', x, y); c = np.clip(c, 0, DEM.shape[1] - 1.001); r = np.clip(r, 0, DEM.shape[0] - 1.001)
    i, j = np.floor(r).astype(int), np.floor(c).astype(int); a, b = r - i, c - j
    return (DEM[i, j] * (1 - a) + DEM[i + 1, j] * a) * (1 - b) + (DEM[i, j + 1] * (1 - a) + DEM[i + 1, j + 1] * a) * b
TX, TY, TZ = np.array(TR['x']), -np.array(TR['z']), np.array(TR['y'])
TL = np.stack([TR['leftX'], -np.array(TR['leftZ'])], 1); WL, WR = np.array(TR['wallLeft']), np.array(TR['wallRight'])
from scipy.spatial import cKDTree
TREE = cKDTree(np.stack([TX, TY], 1))
OFFSET = float(np.median(dem(TX, TY) - TZ))
def track(x, y):
    """Distance to the centreline, side (+ left), wall distance on that side, and road height."""
    p = np.stack([np.ravel(x), np.ravel(y)], 1); d, i = TREE.query(p)
    side = np.sign(((p - np.stack([TX[i], TY[i]], 1)) * TL[i]).sum(1)); side[side == 0] = 1
    return d, side, np.where(side > 0, WL[i], WR[i]), TZ[i]
def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def ground(x, y):
    x = np.asarray(x, float); d, _, w, z = track(x, y); k = 1 - sstep(w + 3, w + 45, d)
    return (k * z + (1 - k) * (dem(np.ravel(x), np.ravel(y)) - OFFSET) - pit_dip(x, y)).reshape(np.shape(x))
def pit_dip(x, y):
    """The paddock builds its own floor left of the main straight (s -30 to 310, 7 to 60 m): the aerial ground stays 35 cm below it."""
    p = np.stack([np.ravel(x), np.ravel(y)], 1); d, i = TREE.query(p); L = TR['length']; s = (i * TR['step'] + 100) % L - 100
    left = ((p - np.stack([TX[i], TY[i]], 1)) * TL[i]).sum(1) > 0
    return .35 * left * sstep(6.5, 7.5, d) * (1 - sstep(60, 68, d)) * sstep(-36, -30, s) * (1 - sstep(310, 316, s))
def gz(x, y): return float(ground(np.array([x]), np.array([y]))[0])
def _corridor():
    """Everything between the circuit walls, joined from one piece per track sample, plus the paved areas track.json does not hold: Turn 5 escape road and Turn 8 infield."""
    c = np.stack([TX, TY], 1); l, r = c + TL * (WL + .3)[:, None], c - TL * (WR + .3)[:, None]; n = len(c)
    out = [Polygon([l[k], l[(k + 1) % n], r[(k + 1) % n], r[k]]).convex_hull for k in range(n)]
    try: W = {k: np.array(v) * [1, -1] for k, v in json.load(open(f'{ROOT}/blender/env/circuit/build/new_walls.json')).items()}
    except OSError: print('  no new_walls.json: Turn 5 and 8 extras skipped'); W = {}
    S = lambda s: c[np.round(np.array(s) / TR['step']).astype(int) % n]
    if W:
        out.append(Polygon(np.concatenate([W['koval'], W['end5'], W['barrier5'], S([1622., 1600., 1570., 1545., 1536.])])).buffer(0))
        w8 = W['infield8']; near = [int(TREE.query(w8[k])[1]) for k in (0, -1)]; mid = np.arange(near[1], near[0], -8) if near[1] > near[0] else np.arange(near[1], near[0], 8); out.append(Polygon(np.concatenate([w8, c[mid]])).buffer(0))
    return unary_union(out).buffer(.05).buffer(-.05)
CORRIDOR = _corridor()
# Open road beyond the walls of track.json (circuit agent, east and north in metres): the closed Boulevard behind Turn 14 and the run-off of Turn 3. Nothing of the city stands here.
OPEN14 = Polygon([(-777, -77), (-773.6, -266.7), (-742, -266), (-746, -170), (-745.7, -152), (-740.4, -139), (-727.6, -133), (-724, -134.7), (-724, -120), (-740, -77)]).buffer(0)
_w3 = [(220, 124), (162, 79.6), (145, 80), (129, 90.6), (115, 99.8), (98, 110), (78, 128), (54, 130), (52, 182)]
OPEN3 = Polygon(_w3 + [(TX[k], TY[k]) for k in range(int(TREE.query([_w3[-1]])[1][0]), int(TREE.query([_w3[0]])[1][0]), -6)]).buffer(0)
def _asphalt():
    """Asphalt the circuit lays in the two open areas, read from its raw file, so the city's own ground ends exactly there."""
    import struct
    try: b = open(f'{ROOT}/blender/env/circuit/build/circuit_road.glb', 'rb').read()
    except OSError: print('  no circuit_road.glb: open areas keep the city ground'); return Polygon()
    n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; near = unary_union([OPEN14.buffer(1.5), OPEN3.buffer(1.5), CORRIDOR.buffer(3.)]).difference(CORRIDOR.buffer(-.6)); shapely.prepare(near); out = []
    def acc(i):
        a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; c = {'SCALAR': 1, 'VEC3': 3}[a['type']]; return np.frombuffer(B, {5126: np.float32, 5123: np.uint16, 5125: np.uint32}[a['componentType']], a['count'] * c, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, c)
    for q in J['nodes']:
        for pr in J['meshes'][q['mesh']]['primitives'] if 'mesh' in q else ():
            if not J['materials'][pr['material']]['name'].startswith('M_Asphalt'): continue
            P = acc(pr['attributes']['POSITION']) + np.array(q.get('translation', [0, 0, 0])); T = np.c_[P[:, 0], -P[:, 2]][acc(pr['indices']).reshape(-1, 3)]; m = T.mean(1); hit = shapely.contains_xy(near, m[:, 0], m[:, 1]); out += [g for g in shapely.polygons(T[hit]) if g.area > 1e-4]
    return unary_union(out).buffer(.05).buffer(-.05) if out else Polygon()
CORRIDOR = unary_union([CORRIDOR, _asphalt()])
def _seats():
    """Ground under the grandstands: no cars, trees or lamps there."""
    Z = json.load(open(f'{ROOT}/public/data/crowd_zones.json'))['zones']; return unary_union([MultiPoint([(r[k][0], -r[k][2]) for r in q['rows'] for k in 'ab']).convex_hull.buffer(3.) for q in Z if q.get('rows')])
def _pending():
    """Turn 17 exit: the right wall will move out by up to 8 m (circuit agent, data/geo/pending). Kept clear already, with 2.6 m for its fence and lamp masts."""
    try: t = json.load(open(f'{ROOT}/data/geo/pending/track_t17.json'))
    except OSError: return Polygon()
    w = np.array(t['wallRight']); k = np.flatnonzero(w - WR > .05); k = k[(k * TR['step'] > 5900)]
    if not len(k): return Polygon()
    k = np.arange(k[0], k[-1] + 1); c = np.stack([TX, TY], 1)[k]; return Polygon(np.concatenate([c, (c - TL[k] * (w[k] + 2.6)[:, None])[::-1]])).buffer(0)
KEEPOUT = unary_union([CORRIDOR, OPEN14, OPEN3, _pending()])                 # no standing object
VIEW3 = Polygon([(109, 92), (79, 200), (62, 222), (128, 222), (103, 200)])       # sight line from the Turn 3 camera to the big screen
NOPARK = unary_union([KEEPOUT, _seats(), VIEW3])                         # and nothing loose either

# ---------------------------------------------------------------- OSM
OSM = json.load(open(f'{ROOT}/data/geo/osm.json'))['elements']; WAY = {(e['type'][0], e['id']): e for e in OSM}
def osm_poly(key):
    e = WAY.get((key[0], int(key[1:])))
    if e is None: print('  no OSM object', key); return Polygon()
    if 'geometry' in e: g = [e['geometry']]
    else: g = [m['geometry'] for m in e['members'] if m['role'] in ('outer', 'outline') and m.get('geometry')]
    def ring(r): return [tuple(float(v) for v in world(p['lat'], p['lon'])) for p in r]
    ps = []; loose = []
    for r in g:
        r = ring(r)
        if len(r) > 3 and r[0] == r[-1]: ps.append(Polygon(r).buffer(0))
        else: loose.append(LineString(r))
    if loose: ps += list(shapely.ops.polygonize(loose))
    holes = [Polygon(ring(m['geometry'])).buffer(0) for m in e.get('members', []) if m['role'] == 'inner' and m.get('geometry') and len(m['geometry']) > 3]
    p = unary_union(ps)
    return p.difference(unary_union(holes)) if holes else p
def biggest(p): return max(p.geoms, key=lambda g: g.area) if hasattr(p, 'geoms') else p
def ccw(p, tol=0.0):
    """Outer ring of a polygon, counter-clockwise, without the repeated point."""
    p = biggest(p); p = p.simplify(tol) if tol else p; r = np.array(p.exterior.coords)[:-1]
    if Polygon(r).exterior.is_ccw is False: r = r[::-1]
    return r

# ---------------------------------------------------------------- mesh batches
class Batch:
    __slots__ = ('p', 'n', 'uv', 'c', 'e', 'i', 'k')
    def __init__(s): s.p, s.n, s.uv, s.c, s.e, s.i, s.k = [], [], [], [], [], [], 0
MATS = {}
def material(name, **k): MATS[name] = dict(name=name, **k); return name
SCENE = defaultdict(Batch)          # (chunk, node, material) -> Batch
NODES = {}                          # node name -> {'t': xyz, 'extras': {}, 'chunk'}
LIGHTS = []                         # (x, y, z, r, g, b, size): radiant intensity, soft radius
CTX = dict(chunk='near', zone='misc')
class use:
    """with use(chunk, zone): everything built inside goes to that file and culling group."""
    def __init__(s, chunk=None, zone=None): s.n = {k: v for k, v in dict(chunk=chunk, zone=zone).items() if v}
    def __enter__(s): s.o = dict(CTX); CTX.update(s.n)
    def __exit__(s, *a): CTX.update(s.o)

def add(mat, p, tri, uv=None, n=None, col=(1, 1, 1), glow=None):
    """col = albedo tint (rgb or per vertex); glow = extra light on each vertex (irradiance-like, rgb)."""
    p = np.asarray(p, float); N = len(p)
    if N == 0 or len(tri) == 0: return
    b = SCENE[(CTX['chunk'], CTX['zone'], mat)]; tri = np.asarray(tri, int)
    if callable(glow): z = p[:, 2]; glow = glow(z - z.min(), max(z.max() - z.min(), 1e-6))
    if n is None:
        fn = np.cross(p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]]); n = np.zeros_like(p)
        for k in range(3): np.add.at(n, tri[:, k], fn)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    b.p.append(p); b.n.append(np.broadcast_to(n, (N, 3)).copy()); b.uv.append(np.zeros((N, 2)) if uv is None else np.asarray(uv, float))
    b.c.append(np.broadcast_to(np.asarray(col, float), (N, 3)).copy()); b.e.append(np.zeros((N, 3)) if glow is None else np.broadcast_to(np.asarray(glow, float), (N, 3)).copy())
    b.i.append(tri + b.k); b.k += N

def quads(rows, cols, wrap=False):
    """Triangles of a (rows x cols) vertex grid, facing out when columns run counter-clockwise and rows go up."""
    r = np.arange(rows - 1)[:, None]; c = np.arange(cols if wrap else cols - 1)[None]; c2 = (c + 1) % cols
    a, b, d, e = r * cols + c, r * cols + c2, (r + 1) * cols + c2, (r + 1) * cols + c
    a, b, d, e = [np.broadcast_to(v, (rows - 1, c.shape[1])).ravel() for v in (a, b, d, e)]
    return np.concatenate([np.stack([a, b, d], 1), np.stack([a, d, e], 1)])

def triangulate(poly):
    """Vertices (N,2) and triangles of a shapely polygon with holes, facing up."""
    V, T, k = [], [], 0
    for g in (poly.geoms if hasattr(poly, 'geoms') else [poly]):
        if g.is_empty or g.geom_type != 'Polygon' or g.area < 1e-5: continue
        g = shapely.geometry.polygon.orient(g); rs = [np.array(g.exterior.coords)[:-1, :2]] + [np.array(h.coords)[:-1, :2] for h in g.interiors]
        v = np.concatenate(rs); t = earcut.triangulate_float64(v, np.cumsum([len(r) for r in rs]).astype(np.uint32)).reshape(-1, 3).astype(int)
        a = v[t]; cr = (a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1]) * (a[:, 2, 0] - a[:, 0, 0]); t[cr < 0] = t[cr < 0][:, ::-1]
        V.append(v); T.append(t + k); k += len(v)
    return (np.concatenate(V), np.concatenate(T)) if V else (np.zeros((0, 2)), np.zeros((0, 3), int))

def offset(ring, d):
    """Mitred offset of a CCW ring (outwards for d > 0), keeping its vertex count."""
    ring = np.asarray(ring, float); a = np.roll(ring, 1, 0); b = np.roll(ring, -1, 0)
    e1 = ring - a; e2 = b - ring; e1 /= np.maximum(np.linalg.norm(e1, axis=1, keepdims=True), 1e-9); e2 /= np.maximum(np.linalg.norm(e2, axis=1, keepdims=True), 1e-9)
    n1 = np.stack([e1[:, 1], -e1[:, 0]], 1); n2 = np.stack([e2[:, 1], -e2[:, 0]], 1); m = n1 + n2
    return ring + m * (d / np.maximum((m * n1).sum(1), .35))[:, None]

def wash(color, strength, reach, base=None, top=None):
    """Uplight: returns glow(h, z) for height h above the wall foot. top = same from above (cornice light)."""
    c = np.array(color, float) * strength
    def f(h, H):
        g = np.exp(-np.maximum(h, 0) / reach)
        if top: g = g + top * np.exp(-np.maximum(H - h, 0) / (reach * .5))
        return g[:, None] * c
    return f

MIX = np.random.default_rng(77)
def wall(mat, ring, z0, z1, bay=4., floor=3.2, tile=(16, 16), closed=True, rows=None, col=(1, 1, 1), glow=None, seed=0, fit=True, vfit=True, v0=0., zfoot=None, mix=True):
    """Vertical facade along a CCW ring. Texture repeats every tile bays x tile floors; bays and floors are fitted to whole numbers."""
    ring = np.asarray(ring, float); n = len(ring); H = z1 - z0; nf = max(1, round(H / floor)) if vfit else H / floor
    rows = rows or max(2, min(9, int(H / 14) + 2)); hs = np.linspace(0, 1, rows) ** 1.35 if glow else np.linspace(0, 1, rows if rows else 2); u0 = (seed * 0.61803) % 1 * tile[0] // 1
    vv0 = ((seed * 0.41421) % 1 * tile[1]) // 1 + v0
    for k in range(n if closed else n - 1):
        a, b = ring[k], ring[(k + 1) % n]; L = float(np.hypot(*(b - a)))
        if L < .05: continue
        nb = max(1, round(L / bay)) if fit else L / bay; nx = max(2, int(L / 45) + 2)
        if mix and fit and vfit and tile == (16, 16) and nb * nf > 40:      # shuffle blocks of rooms so that the lit windows never repeat
            d = (b - a) / L; nr = np.array([d[1], -d[0], 0]); cu = np.unique(np.linspace(0, nb, max(1, round(nb / 5)) + 1).round().astype(int)); ru = np.unique(np.linspace(0, nf, max(2, round(nf / 5)) + 1).round().astype(int)); mc, mr = len(cu) - 1, len(ru) - 1
            c0, r0 = np.meshgrid(cu[:-1], ru[:-1]); c1, r1 = np.meshgrid(cu[1:], ru[1:]); c0, c1, r0, r1 = [v.ravel() for v in (c0, c1, r0, r1)]; ou, ov = MIX.integers(0, 16, (2, len(c0))); C = np.stack([c0, c1, c1, c0], 1).ravel(); Rr = np.stack([r0, r0, r1, r1], 1).ravel()
            xy = a + (b - a) * (C / nb)[:, None]; p = np.concatenate([xy, (z0 + Rr / nf * H)[:, None]], 1); uv = np.stack([(C + np.repeat(ou, 4)) / 16, (Rr + np.repeat(ov, 4)) / 16], 1); uv -= np.floor(uv.reshape(-1, 4, 2).min(1)).repeat(4, 0); q = np.arange(len(c0)) * 4; g = None
            if glow is not None: zf = z0 if zfoot is None else zfoot; g = glow(p[:, 2] - zf, z1 - zf)
            add(mat, p, np.concatenate([np.stack([q, q + 1, q + 2], 1), np.stack([q, q + 2, q + 3], 1)]), uv, nr, col, g); continue
        s = np.linspace(0, 1, nx); P = a + (b - a) * s[:, None]; d = (b - a) / L; nr = np.array([d[1], -d[0], 0])
        p = np.concatenate([np.concatenate([P, np.full((nx, 1), z0 + h * H)], 1) for h in hs])
        uv = np.concatenate([np.stack([(u0 + s * nb) / tile[0], np.full(nx, (vv0 + h * nf) / tile[1])], 1) for h in hs])
        g = None
        if glow is not None: zf = z0 if zfoot is None else zfoot; g = glow(p[:, 2] - zf, z1 - zf)
        add(mat, p, quads(rows, nx), uv, nr, col, g); u0 += nb
    return ring

def cap(mat, poly, z, col=(1, 1, 1), uv=None, down=False, glow=None):
    v, t = triangulate(poly if hasattr(poly, 'geom_type') else Polygon(poly)); 
    if not len(v): return
    if down: t = t[:, ::-1]
    add(mat, np.concatenate([v, np.full((len(v), 1), z)], 1), t, uv(v) if callable(uv) else (v / 16. if uv is None else np.broadcast_to(uv, (len(v), 2))), (0, 0, -1 if down else 1), col, glow)

def loft(mat, ring, prof, col=(1, 1, 1), closed=True, uv=None, glow=None, close_top=None):
    """Sweep a profile [(outward offset, z), ...] around a CCW ring; every facet gets its own flat normal (cornices, plinths, roofs)."""
    ring = np.asarray(ring, float); n = len(ring)
    R = [np.concatenate([offset(ring, d) if closed else offset_open(ring, d), np.full((n, 1), z)], 1) for d, z in prof]
    for j in range(len(prof) - 1):
        a, b = R[j], R[j + 1]; idx = np.arange(n if closed else n - 1); nx = (idx + 1) % n
        p = np.stack([a[idx], a[nx], b[nx], b[idx]], 1).reshape(-1, 3); k = np.arange(len(idx)) * 4
        t = np.concatenate([np.stack([k, k + 1, k + 2], 1), np.stack([k, k + 2, k + 3], 1)])
        good = np.linalg.norm(np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]), axis=1) > 1e-6
        c = col[j] if isinstance(col, list) else col; g = None
        if glow is not None: g = glow(p[:, 2] - prof[0][1], prof[-1][1] - prof[0][1])
        add(mat, p, t[good], np.zeros((len(p), 2)) if uv is None else np.broadcast_to(uv, (len(p), 2)), None, c, g)
    if close_top: cap(mat, Polygon(R[-1][:, :2]), prof[-1][1], close_top if close_top is not True else (col[-1] if isinstance(col, list) else col), uv)
def offset_open(ring, d):
    ring = np.asarray(ring, float); e = np.diff(ring, axis=0); e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9); n = np.stack([e[:, 1], -e[:, 0]], 1)
    m = np.concatenate([n[:1], (n[:-1] + n[1:]), n[-1:]]); ref = np.concatenate([n[:1], n[:-1], n[-1:]])
    return ring + m * (d / np.maximum((m * ref).sum(1), .35))[:, None]

def box(mat, c, size, yaw=0., col=(1, 1, 1), uv=(0, 0), glow=None, bottom=False):
    """Box with its base centre at c, size (length along yaw, depth, height)."""
    l, w, h = size; ca, sa = math.cos(yaw), math.sin(yaw)
    q = np.array([[-l / 2, -w / 2], [l / 2, -w / 2], [l / 2, w / 2], [-l / 2, w / 2]]) @ np.array([[ca, sa], [-sa, ca]]) + np.array(c[:2])
    loft(mat, q, [(0, c[2]), (0, c[2] + h)], col, uv=uv, glow=(lambda hh, H: np.broadcast_to(np.asarray(glow, float), (len(hh), 3))) if glow is not None and not callable(glow) else glow)
    cap(mat, Polygon(q), c[2] + h, col, uv, glow=glow if glow is not None and not callable(glow) else None)
    if bottom: cap(mat, Polygon(q), c[2], col, uv, down=True)

def lathe(mat, c, prof, seg=16, col=(1, 1, 1), uv=(0, 0), glow=None, smooth=True, a0=0., a1=2 * math.pi):
    """Surface of revolution, profile [(radius, z)] from the bottom up."""
    full = abs(a1 - a0 - 2 * math.pi) < 1e-6; a = np.linspace(a0, a1, seg + 1); r = np.array([q[0] for q in prof]); z = np.array([q[1] for q in prof])
    P = np.stack([c[0] + r[:, None] * np.cos(a), c[1] + r[:, None] * np.sin(a), np.broadcast_to((c[2] + z)[:, None], (len(r), seg + 1))], 2)
    dr, dz = np.gradient(r), np.gradient(z); L = np.maximum(np.hypot(dr, dz), 1e-9)
    N = np.stack([(dz / L)[:, None] * np.cos(a), (dz / L)[:, None] * np.sin(a), np.broadcast_to((-dr / L)[:, None], (len(r), seg + 1))], 2)
    p = P.reshape(-1, 3); t = quads(len(r), seg + 1); g = None
    if glow is not None: g = glow(p[:, 2] - c[2], z.max()) if callable(glow) else glow
    add(mat, p, t, np.broadcast_to(uv, (len(p), 2)) if not callable(uv) else uv(np.tile(a, len(r)), p), N.reshape(-1, 3), col, g)

def tube(mat, pts, r, seg=6, col=(1, 1, 1), uv=(0, 0), glow=None, closed=False):
    """Round bar along a polyline (parallel-transport frame)."""
    P = np.asarray(pts, float); n = len(P)
    T = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    ref = np.array([0, 0, 1.]) if abs(T[0][2]) < .9 else np.array([1., 0, 0]); U = np.zeros_like(P); u = np.cross(ref, T[0]); u /= np.linalg.norm(u)
    for k in range(n): u = u - T[k] * (u @ T[k]); u /= max(np.linalg.norm(u), 1e-9); U[k] = u
    V = np.cross(T, U); a = np.arange(seg) * 2 * math.pi / seg; rr = np.broadcast_to(np.asarray(r, float), (n,))
    N = U[:, None] * np.cos(a)[None, :, None] + V[:, None] * np.sin(a)[None, :, None]; p = (P[:, None] + N * rr[:, None, None]).reshape(-1, 3)
    t = quads(n, seg, wrap=True)
    if closed: k = (n - 1) * seg; j = np.arange(seg); j2 = (j + 1) % seg; t = np.concatenate([t, np.stack([k + j, k + j2, j2], 1), np.stack([k + j, j2, j], 1)])
    add(mat, p, t, np.broadcast_to(uv, (len(p), 2)), N.reshape(-1, 3), col, glow)

def beam(mat, a, b, w, h=None, col=(1, 1, 1), uv=(0, 0), glow=None):
    """Square bar between two points (4 sides, no ends)."""
    a, b = np.asarray(a, float), np.asarray(b, float); t = b - a; L = np.linalg.norm(t)
    if L < 1e-6: return
    t /= L; ref = np.array([0, 0, 1.]) if abs(t[2]) < .95 else np.array([1., 0, 0]); u = np.cross(t, ref); u /= np.linalg.norm(u); v = np.cross(u, t); h = h or w; P, N, I = [], [], []
    for k, (d, e, sd, se) in enumerate([(u, v, w, h), (v, -u, h, w), (-u, -v, w, h), (-v, u, h, w)]):
        o = d * sd / 2; s = e * se / 2; P += [a + o - s, b + o - s, b + o + s, a + o + s]; N += [d] * 4; I += [[k * 4, k * 4 + 1, k * 4 + 2], [k * 4, k * 4 + 2, k * 4 + 3]]
    P = np.array(P); I = np.array(I); fn = np.cross(P[I[0][1]] - P[I[0][0]], P[I[0][2]] - P[I[0][0]])
    if fn @ N[0] < 0: I = I[:, ::-1]
    add(mat, P, I, np.broadcast_to(uv, (16, 2)), np.array(N), col, glow)

# ---------------------------------------------------------------- flat art: polygons on a plane in space
class Plane:
    """A drawing plane: origin, right (unit) and up (unit); out = right x up."""
    def __init__(s, o, right, up=(0, 0, 1)):
        s.o = np.asarray(o, float); s.r = np.asarray(right, float) / np.linalg.norm(right); s.u = np.asarray(up, float) / np.linalg.norm(up); s.n = np.cross(s.r, s.u)
    def at(s, x, y, d=0.): return s.o + np.multiply.outer(np.asarray(x, float), s.r) + np.multiply.outer(np.asarray(y, float), s.u) + np.multiply.outer(np.asarray(d, float), s.n)
def facing(cx, cy, z, yaw):
    """Plane centred on a point whose outward normal points along yaw (radians, 0 = +x east)."""
    return Plane((cx, cy, z), (-math.sin(yaw), math.cos(yaw), 0))
def on_edge(a, b, z, t=.5, out=.0):
    """Plane on the wall from a to b (CCW ring edge) at fraction t; returns the plane and the edge length."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.hypot(*d); d /= L; o = a + d * L * t + np.array([d[1], -d[0]]) * out
    return Plane((o[0], o[1], z), (d[0], d[1], 0)), L

def flat(mat, pl, poly, depth=0., d0=0., uv=(0, 0), col=(1, 1, 1), side=None, uvmap=None, glow=None):
    """Polygon on a plane at distance d0, optionally extruded by depth (side = (material, uv, col) of the edges)."""
    v, t = triangulate(poly)
    if not len(v): return
    if callable(glow): glow = glow(v[:, 1], max(v[:, 1].max(), 1e-6))
    add(mat, pl.at(v[:, 0], v[:, 1], np.full(len(v), d0 + depth)), t, uvmap(v) if uvmap else np.broadcast_to(uv, (len(v), 2)), pl.n, col, glow)
    if depth and side:
        for g in (poly.geoms if hasattr(poly, 'geoms') else [poly]):
            if g.geom_type != 'Polygon': continue
            g = shapely.geometry.polygon.orient(g)
            for r in [g.exterior, *g.interiors]:
                q = np.array(r.coords)[:, :2]; n = len(q); a = pl.at(q[:, 0], q[:, 1], np.full(n, d0)); b = pl.at(q[:, 0], q[:, 1], np.full(n, d0 + depth))
                p = np.stack([a[:-1], a[1:], b[1:], b[:-1]], 1).reshape(-1, 3); k = np.arange(n - 1) * 4
                add(side[0], p, np.concatenate([np.stack([k, k + 1, k + 2], 1), np.stack([k, k + 2, k + 3], 1)]), np.broadcast_to(side[1], (len(p), 2)), None, side[2])

FONTS = {k: ('/System/Library/Fonts/' + v[0], v[1]) for k, v in dict(
    helv=('Helvetica.ttc', 1), hneue=('HelveticaNeue.ttc', 1), futura=('Supplemental/Futura.ttc', 0), futurab=('Supplemental/Futura.ttc', 2), futurac=('Supplemental/Futura.ttc', 4), didot=('Supplemental/Didot.ttc', 0), didotb=('Supplemental/Didot.ttc', 2),
    bodoni=('Supplemental/Bodoni 72.ttc', 2), copper=('Supplemental/Copperplate.ttc', 2), copperb=('Supplemental/Copperplate.ttc', 0), times=('Supplemental/Times New Roman Bold.ttf', 0), timesr=('Supplemental/Times New Roman.ttf', 0), baskerville=('Supplemental/Baskerville.ttc', 0),
    snell=('Supplemental/SnellRoundhand.ttc', 1), snellb=('Supplemental/SnellRoundhand.ttc', 2), zapfino=('Supplemental/Zapfino.ttf', 0), brush=('Supplemental/Brush Script.ttf', 0), savoye=('Supplemental/Savoye LET.ttc', 0), impact=('Supplemental/Impact.ttf', 0),
    avenir=('Avenir Next.ttc', 0), avenirh=('Avenir Next.ttc', 8), avenirc=('Avenir Next Condensed.ttc', 0), gill=('Supplemental/GillSans.ttc', 0), gillb=('Supplemental/GillSans.ttc', 1), rockwell=('Supplemental/Rockwell.ttc', 2), optima=('Optima.ttc', 1), herc=('Supplemental/Herculanum.ttf', 0),
    trajan=('Supplemental/Baskerville.ttc', 3), rounded=('Supplemental/Arial Rounded Bold.ttf', 0), arialb=('Supplemental/Arial Bold.ttf', 0), din=('Supplemental/DIN Condensed Bold.ttf', 0), script=('Supplemental/Apple Chancery.ttf', 0), signp=('Supplemental/SignPainter.ttc', 0), papyrus=('Supplemental/Papyrus.ttc', 0), palat=('Palatino.ttc', 2)).items()}
@lru_cache(None)
def _font(name):
    from fontTools.ttLib import TTFont
    p, i = FONTS[name]; return TTFont(p, fontNumber=i, lazy=True)
@lru_cache(None)
def glyph(font, ch, steps=5):
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    f = _font(font); gs = f.getGlyphSet(); g = f.getBestCmap().get(ord(ch), '.notdef'); pen = DecomposingRecordingPen(gs); gs[g].draw(pen); em = f['head'].unitsPerEm
    cs, cur = [], []
    def bez(p):
        p = np.array(p, float); n = len(p) - 1
        for t in np.linspace(0, 1, steps + 1)[1:]: cur.append(tuple(sum(math.comb(n, i) * (1 - t) ** (n - i) * t ** i * p[i] for i in range(n + 1))))
    for op, a in pen.value:
        if op == 'moveTo': cur = [a[0]]
        elif op == 'lineTo': cur.append(a[0])
        elif op == 'curveTo':
            if len(a) == 3: bez([cur[-1], *a])
        elif op == 'qCurveTo':
            a = list(a)
            if a[-1] is None: a = [*a[:-1], ((a[0][0] + a[-2][0]) / 2, (a[0][1] + a[-2][1]) / 2)]; cur = [a[-1]] if not cur else cur
            for k in range(len(a) - 1): q = a[k + 1] if k == len(a) - 2 else ((a[k][0] + a[k + 1][0]) / 2, (a[k][1] + a[k + 1][1]) / 2); bez([cur[-1], a[k], q])
        elif op in ('closePath', 'endPath'):
            if len(cur) > 2: cs.append(cur)
            cur = []
    ps = [Polygon(c).buffer(0) for c in cs]; out = Polygon()
    for p in sorted(ps, key=lambda q: -q.area): out = out.symmetric_difference(p) if out.contains(p.representative_point()) else out.union(p)
    return shapely.affinity.scale(out, 1 / em, 1 / em, origin=(0, 0)), gs[g].width / em
def text(s, font, size, track=0., align='c', cap_height=True, stroke=0., simplify=.004):
    """Text outline polygon. size = cap height (or em with cap_height=False); origin at the baseline."""
    if cap_height: b = glyph(font, 'H')[0].bounds; size = size / (b[3] - b[1])
    ps, x = [], 0.
    for ch in s:
        if ch == ' ': x += (glyph(font, 'n')[1] * .55 + track); continue
        g, w = glyph(font, ch); ps.append(shapely.affinity.translate(g, x)); x += w + track
    x -= track; p = unary_union(ps); dx = {'c': -x / 2, 'l': 0, 'r': -x}[align]
    p = shapely.affinity.scale(shapely.affinity.translate(p, dx), size, size, origin=(0, 0)).simplify(size * simplify)
    if stroke: p = p.buffer(stroke) if stroke > 0 else p.boundary.buffer(-stroke)
    return p
def tstack(p, ang): return shapely.affinity.rotate(p, ang, origin=(0, 0))

# ---------------------------------------------------------------- night light
def lamp(x, y, z, color, power, size=2.): LIGHTS.append((x, y, z, *(np.array(color, float) * power), size))
SKY, BOUNCE = np.array([.0062, .0068, .0125]), np.array([.0120, .0085, .0076])
def irradiance(P, N):
    """Baked night light: blue sky, warm street bounce, floodlit track edges, plus every registered lamp and sign (no shadows)."""
    out = np.zeros((len(P), 3))
    for s in range(0, len(P), 60000):
        p, n = P[s:s + 60000], N[s:s + 60000]; h = np.maximum(p[:, 2] - ground(p[:, 0], p[:, 1]), 0); d, _, w, _ = track(p[:, 0], p[:, 1])
        L = SKY * (.55 + .45 * n[:, 2:3]) + BOUNCE * (np.exp(-h / 38) * (.75 - .25 * n[:, 2]) * (.35 + .65 * np.exp(-np.maximum(d - 20, 0) / 160)))[:, None]
        fl = np.exp(-np.maximum(d - w, 0) / 8) * np.exp(-np.maximum(h - 5, 0) / 4.5); L += np.array([.62, .64, .68]) * (fl * np.where(n[:, 2] > .5, .48, .11))[:, None]
        L += np.array([.066, .064, .053]) * (np.exp(-np.maximum(d - w, 0) / 75) * np.exp(-np.maximum(h - 8, 0) / 14) * np.where(n[:, 2] > .5, 1., .30))[:, None]     # stray light of the floodlights: olive grey ground beside the track in the helicopter shots (752 s: 44 of 255)
        out[s:s + 60000] = L
    if LIGHTS:
        A = np.array(LIGHTS); I = A[:, 3:6].max(1); reach = np.sqrt(I / .0022); T = cKDTree(P)
        for k in range(len(A)):
            idx = np.array(T.query_ball_point(A[k, :3], min(reach[k], 170)), int)
            if not len(idx): continue
            v = A[k, :3] - P[idx]; r2 = (v * v).sum(1); r = np.sqrt(r2) + 1e-6; f = np.clip((v * N[idx]).sum(1) / r * .85 + .15, 0, 1) / (r2 + A[k, 6] ** 2); f *= sstep(1, .6, r / min(reach[k], 170))
            out[idx] += f[:, None] * A[k, 3:6]
    return out

# ---------------------------------------------------------------- output
def finish(chunk):
    """Bake light for one chunk. Returns node -> material -> arrays."""
    keys = [k for k in SCENE if k[0] == chunk]; G = defaultdict(dict); arr = {}
    for k in keys: b = SCENE[k]; arr[k] = [np.concatenate(v) for v in (b.p, b.n, b.uv, b.c, b.e, b.i)]
    by = defaultdict(list)
    for k in keys:
        if k[1] not in NODES and not k[1].startswith('ground_') and len(arr[k][5]) < 700: by[k[2]].append(k)
    for m, ks in by.items():
        if len(ks) < 2: continue
        new = (chunk, 'misc', m); a = [arr.pop(k) for k in ks]; o = np.cumsum([0] + [len(x[0]) for x in a]); arr[new] = [np.concatenate([x[j] for x in a]) for j in range(5)] + [np.concatenate([x[5] + o[i] for i, x in enumerate(a)])]; keys = [k for k in keys if k not in ks] + [new]
    lit = [k for k in keys if MATS[k[2]].get('bake', True)]
    if lit:
        P = np.concatenate([arr[k][0] for k in lit]); N = np.concatenate([arr[k][1] for k in lit]); L = irradiance(P, N); s = 0
        for k in lit: m = len(arr[k][0]); arr[k][3] = arr[k][3] * (L[s:s + m] + arr[k][4]); s += m
    for k in keys: G[k[1]][k[2]] = arr[k]
    return G

def write_glb(path, chunk, instances=()):
    """Plain GLB; optimise.mjs quantises and compresses it."""
    G = finish(chunk); blob = bytearray(); J = dict(asset=dict(version='2.0', generator='vegas city kit'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497), dict(magFilter=9728, minFilter=9728, wrapS=33071, wrapT=33071)], extensionsUsed=[])
    ext = set(); mid, tid = {}, {}; stats = dict(tris=0, draws=0)
    def view(b, target=None):
        while len(blob) % 4: blob.append(0)
        v = dict(buffer=0, byteOffset=len(blob), byteLength=len(b)); blob.extend(b)
        if target: v['target'] = target
        J['bufferViews'].append(v); return len(J['bufferViews']) - 1
    def acc(a, typ, ct, target=None, norm=False):
        d = dict(bufferView=view(a.tobytes(), target), componentType=ct, count=len(a), type=typ)
        if norm: d['normalized'] = True
        if typ == 'VEC3' and ct == 5126: d['min'], d['max'] = a.min(0).tolist(), a.max(0).tolist()
        J['accessors'].append(d); return len(J['accessors']) - 1
    def tex(f, near=False):
        if f in tid: return tid[f]
        J['images'].append(dict(bufferView=view(open(f, 'rb').read()), mimeType='image/png' if f.endswith('png') else 'image/webp', name=os.path.basename(f).split('.')[0]))
        t = dict(sampler=1 if near else 0)
        if f.endswith('webp'): t['extensions'] = dict(EXT_texture_webp=dict(source=len(J['images']) - 1)); ext.add('EXT_texture_webp')
        else: t['source'] = len(J['images']) - 1
        J['textures'].append(t); tid[f] = len(J['textures']) - 1; return tid[f]
    def mat(name):
        if name in mid: return mid[name]
        m = MATS[name]; d = dict(name=name, pbrMetallicRoughness=dict(metallicFactor=m.get('metal', 0.), roughnessFactor=m.get('rough', .8), baseColorFactor=[*m.get('base', (1, 1, 1)), m.get('opacity', 1.)]))
        if m.get('map'): d['pbrMetallicRoughness']['baseColorTexture'] = dict(index=tex(m['map'], m.get('nearest', False)))
        if m.get('unlit'): d.setdefault('extensions', {})['KHR_materials_unlit'] = {}; ext.add('KHR_materials_unlit')
        if m.get('emap'): d['emissiveTexture'] = dict(index=tex(m['emap'], m.get('nearest', False))); d['emissiveFactor'] = [1, 1, 1]
        if m.get('emissive'): d['emissiveFactor'] = list(m['emissive'])
        if m.get('strength'): d.setdefault('extensions', {})['KHR_materials_emissive_strength'] = dict(emissiveStrength=m['strength']); ext.add('KHR_materials_emissive_strength')
        if m.get('alpha'): d['alphaMode'] = m['alpha']; d.update(dict(alphaCutoff=m.get('cutoff', .5)) if m['alpha'] == 'MASK' else {})
        if m.get('double'): d['doubleSided'] = True
        J['materials'].append(d); mid[name] = len(J['materials']) - 1; return mid[name]
    def Y(a): return np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1).astype(np.float32)
    def mesh(parts, origin=(0, 0, 0)):
        prims = []
        for name, (p, n, uv, c, e, i) in parts.items():
            m = MATS[name]; o = np.asarray(origin, float); a = dict(POSITION=acc(Y(p - o), 'VEC3', 5126, 34962))
            if not m.get('unlit'): a['NORMAL'] = acc(Y(n), 'VEC3', 5126, 34962)
            if m.get('map') or m.get('emap') or name == 'M_SphereScreen': a['TEXCOORD_0'] = acc(np.stack([uv[:, 0], 1 - uv[:, 1]], 1).astype(np.float32), 'VEC2', 5126, 34962)
            if m.get('vcol', m.get('bake', True)): a['COLOR_0'] = acc(np.concatenate([(np.clip(c, 0, 1) * 65535 + .5).astype(np.uint16), np.full((len(c), 1), 65535, np.uint16)], 1), 'VEC4', 5123, 34962, True)
            prims.append(dict(attributes=a, indices=acc(i.astype(np.uint32).ravel(), 'SCALAR', 5125, 34963), material=mat(name))); stats['tris'] += len(i); stats['draws'] += 1
        J['meshes'].append(dict(primitives=prims)); return len(J['meshes']) - 1
    for name in sorted(G):
        nd = NODES.get(name, {}); o = nd.get('t', (0, 0, 0)); d = dict(name=name, mesh=mesh(G[name], o))
        if nd.get('t'): d['translation'] = [float(o[0]), float(o[2]), -float(o[1])]
        if nd.get('extras'): d['extras'] = nd['extras']
        J['nodes'].append(d); J['scenes'][0]['nodes'].append(len(J['nodes']) - 1)
    for name, nd in NODES.items():
        if nd.get('chunk') == chunk and name not in G: J['nodes'].append(dict(name=name, translation=[nd['t'][0], nd['t'][2], -nd['t'][1]], extras=nd.get('extras', {}))); J['scenes'][0]['nodes'].append(len(J['nodes']) - 1)
    for name, src, T, C in instances:
        """T: (n, 5) x y z yaw scale; C: (n, 3) colour or None. src = (chunk, node) of a model built at the origin."""
        b = {k[2]: [np.concatenate(v) for v in (SCENE[k].p, SCENE[k].n, SCENE[k].uv, SCENE[k].c, SCENE[k].e, SCENE[k].i)] for k in SCENE if (k[0], k[1]) == src}
        for k in b: b[k][3] = b[k][3] if MATS[k].get('rawcol', True) else b[k][3]
        T = np.asarray(T, float); before = stats['tris']; me = mesh(b); stats['tris'] = before + (stats['tris'] - before) * len(T)
        at = dict(TRANSLATION=acc(Y(T[:, :3]), 'VEC3', 5126), ROTATION=acc(np.stack([0 * T[:, 3], np.sin(T[:, 3] / 2), 0 * T[:, 3], np.cos(T[:, 3] / 2)], 1).astype(np.float32), 'VEC4', 5126), SCALE=acc(np.repeat(T[:, 4:5], 3, 1).astype(np.float32), 'VEC3', 5126))
        if C is not None: at['_COLOR_0'] = acc(np.asarray(C, np.float32), 'VEC3', 5126)
        J['nodes'].append(dict(name=name, mesh=me, extensions=dict(EXT_mesh_gpu_instancing=dict(attributes=at)))); J['scenes'][0]['nodes'].append(len(J['nodes']) - 1); ext.add('EXT_mesh_gpu_instancing')
    J['extensionsUsed'] = sorted(ext)
    if 'EXT_mesh_gpu_instancing' in ext: J['extensionsRequired'] = ['EXT_mesh_gpu_instancing']
    while len(blob) % 4: blob.append(0)
    J['buffers'] = [dict(byteLength=len(blob))]; J = {k: v for k, v in J.items() if v != []}; js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
    with open(path, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + bytes(blob))
    print(f'{os.path.basename(path)}: {stats["tris"]:,} tris, {stats["draws"]} draws, {(28 + len(js) + len(blob)) / 1e6:.1f} MB raw'); return stats
