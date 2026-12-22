"""The ordinary city: ground, streets and lamps, every other OSM building, trees read from the aerial photo."""
from parts import *
from PIL import Image
from scipy.ndimage import gaussian_filter, maximum_filter
from scipy.spatial import Delaunay
NEAR = 150.; rng = np.random.default_rng(2026); INST = []                              # instanced models: (chunk, name, source, transforms, colours)
def inwin(x, y, m=0): return (x > GX0 + m) & (x < GX1 - m) & (y > GY0 + m) & (y < GY1 - m)
def line(e): return np.array([[float(v) for v in world(p['lat'], p['lon'])] for p in e['geometry']])
WAYS = lambda q, vals=None: [(k, e, line(e)) for k, e in WAY.items() if k[0] == 'w' and e.get('geometry') and q in e.get('tags', {}) and (vals is None or e['tags'][q] in vals)]
def along(q, step, o=0.):
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))]); t = np.arange(step * .5, s[-1], step) if s[-1] > step * .5 else np.array([])
    if not len(t): return np.zeros((0, 3))
    p = np.stack([np.interp(t, s, q[:, k]) for k in (0, 1)], 1); d = np.stack([np.interp(t + .5, s, q[:, k]) - np.interp(t - .5, s, q[:, k]) for k in (0, 1)], 1); d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]
    return np.concatenate([p + np.stack([d[:, 1], -d[:, 0]], 1) * o, np.arctan2(d[:, 1], d[:, 0])[:, None]], 1)
_B = {}
def buildings():
    if not _B:
        for k, e in WAY.items():
            t = e.get('tags', {})
            if 'building' in t or 'building:part' in t:
                p = osm_poly(f'{k[0]}{k[1]}')
                if not p.is_empty and p.is_valid: _B[f'{k[0]}{k[1]}'] = (p, t)
    return _B
def btree(): b = [p for p, _ in buildings().values()]; return shapely.STRtree(b), b

# ---------------------------------------------------------------- ground
def terrain():
    x, y = np.meshgrid(np.linspace(GX0, GX1, 112), np.linspace(GY0, GY1, 150)); g = np.stack([x.ravel(), y.ravel()], 1); d, _, w, _ = track(g[:, 0], g[:, 1]); g = g[d > w + 9]
    s = np.arange(0, len(TX), 4); c = np.stack([TX, TY], 1); ed = np.concatenate([c[s] + sg * TL[s] * (W_[s] + o)[:, None] for sg, W_ in ((1, WL), (-1, WR)) for o in (-.9, .15, 6.)] + [c[s]]); d, _, w, _ = track(ed[:, 0], ed[:, 1]); ed = ed[(d < w + 7)]
    P = np.concatenate([g, ed]); P = P[np.unique(np.round(P / 1.2).astype(int), axis=0, return_index=True)[1]]; lk = np.array(LAKE['poly'].exterior.segmentize(12.).coords)[:-1] if LAKE else np.zeros((0, 2)); lk2 = np.array(LAKE['poly'].buffer(1.).exterior.segmentize(12.).coords)[:-1] if LAKE else lk
    if LAKE: P = P[~shapely.contains_xy(LAKE['poly'].buffer(3), P[:, 0], P[:, 1])]
    P = np.concatenate([P, lk, lk2]); t = Delaunay(P).simplices; a = P[t]; cr = (a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1]) * (a[:, 2, 0] - a[:, 0, 0]); t[cr < 0] = t[cr < 0][:, ::-1]
    z = ground(P[:, 0], P[:, 1]); d, _, w, zt = track(P[:, 0], P[:, 1]); z = np.where(d < w - .3, zt - .45, z - .02); 
    if LAKE: z[len(P) - len(lk) - len(lk2):len(P) - len(lk2)] = LAKE['z'] - .8
    m = P[t].mean(1); dm, _, wm, _ = track(m[:, 0], m[:, 1]); t = t[(dm < wm + .1) | (dm > NEAR + 3)]; z = np.where((d > w + .2) & (d < NEAR + 14), z - .3, z)
    P3 = np.concatenate([P, z[:, None]], 1); uv = aerial_uv(P); m = P[t].mean(1); cx, cy = (m[:, 0] - GX0) // 1395, (m[:, 1] - GY0) // 1250
    with use('ground'):
        for i in range(2):
            for j in range(3):
                q = t[(np.clip(cx, 0, 1) == i) & (np.clip(cy, 0, 2) == j)]
                if len(q): u, inv = np.unique(q, return_inverse=True); 
                if len(q):
                    with use(zone=f'ground_{i}{j}'): add('M_Aerial', P3[u], inv.reshape(-1, 3), uv[u], (0, 0, 1))
# ---------------------------------------------------------------- lamps
WHITE_L, SODIUM = np.array([1., .84, .62]), np.array([1., .52, .18])
def street_lamps():
    tr, bs = btree(); out = [(*[float(v) for v in world(e['lat'], e['lon'])], rng.uniform(0, 6.28), 1) for k, e in WAY.items() if e.get('tags', {}).get('highway') == 'street_lamp']
    width = dict(primary=8.5, secondary=8, tertiary=6.5, unclassified=5.5, residential=5, motorway=9, motorway_link=5, primary_link=5, secondary_link=5, service=4); cand = []
    for cl, st in (('primary', 46), ('secondary', 46), ('tertiary', 46), ('motorway', 60), ('unclassified', 46), ('residential', 44), ('motorway_link', 60), ('primary_link', 55), ('secondary_link', 55), ('service', 58)):
        for k, e, q in WAYS('highway', (cl,)):
            if e['tags'].get('tunnel') or e['tags'].get('covered') or e['tags'].get('service') in ('drive-through', 'parking_aisle') or e['tags'].get('indoor'): continue
            ln = e['tags'].get('lanes', ''); off = max(width[cl], int(ln) * 3.45 / 2 + 1.6) if ln.isdigit() and cl != 'service' else width[cl]
            for x, y, a in along(q, st, off): cand.append((x, y, a + math.pi / 2, 0 if cl in ('primary', 'secondary', 'motorway') else 1))
    for k, e, q in WAYS('amenity', ('parking',)):
        if len(q) < 4 or e['tags'].get('parking') in ('underground', 'multi-storey'): continue
        p = Polygon(q).buffer(-4); b = p.bounds
        if p.is_empty: continue
        for x in np.arange(b[0] + 8, b[2], 34):
            for y in np.arange(b[1] + 8, b[3], 34):
                if p.contains(Point(x, y)): cand.append((x, y, 0., 1))
    cell = {}; 
    def free(x, y, r=24.):
        i, j = int(x // r), int(y // r); return all((x - u) ** 2 + (y - v) ** 2 > r * r for a in (-1, 0, 1) for b in (-1, 0, 1) for u, v in cell.get((i + a, j + b), ()))
    keep = []; C = NOPARK.buffer(1.8)
    for o in out + cand:
        x, y = o[:2]
        if not inwin(x, y, 20) or not free(x, y) or C.contains(Point(x, y)) or len(tr.query(Point(x, y), 'intersects')): continue
        cell.setdefault((int(x // 24.), int(y // 24.)), []).append((x, y)); keep.append(o)
    K_ = np.array(keep); z = ground(K_[:, 0], K_[:, 1]); d, _, w, _ = track(K_[:, 0], K_[:, 1]); print('  street lamps', len(K_))
    for (x, y, a, kind), zz, dd in zip(K_, z, d - w): lamp(x + 1.6 * math.cos(a), y + 1.6 * math.sin(a), zz + 8.2, SODIUM if rng.random() < .30 else WHITE_L, 11 if dd > 14 else 5, 3)
    with use('lampsrc', 'm'):
        tube(TRIM, [(0, 0, 0), (0, 0, 8.4), (.5, 0, 8.9), (1.8, 0, 9.)], .085, 4, (.02, .02, .021)); box(TRIM, (1.9, 0, 8.94), (.8, .34, .1), 0, (.03, .03, .03)); box(NEON, (1.95, 0, 8.86), (.62, .28, .07), 0, uv=U('warm', .5), bottom=True)
    INST.append(('street', 'street_lamps', ('lampsrc', 'm'), np.stack([K_[:, 0], K_[:, 1], z, K_[:, 2], np.ones(len(K_))], 1), None))
# ---------------------------------------------------------------- buildings from OSM
SIGNS = {'w543422869': 'CVS pharmacy', 'w442766028': 'ELLIS ISLAND', 'w100519310': 'ELLIS ISLAND CASINO & BREWERY', 'w1001560971': 'CAESARS ENTERTAINMENT STUDIOS', 'w762169780': 'CAESARS FORUM', 'w135298867': '', 'w238675785': '', 'w472669747': '', 'w1424222077': 'ALEXXA\u2019S', 'w1424222078': 'HEXX', 'w1424222079': 'BEER PARK', 'w364846540': '', 'w543638212': 'STARBUCKS', 'w180771079': 'SIRENS\u2019 COVE', 'w95223229': 'THE CARRIAGE HOUSE'}
def name_sign(p, nm, H, i):
    r = ccw(p, 1.); c = p.centroid; j = TREE.query([[c.x, c.y]])[1][0]; d = (TX[j] - c.x, TY[j] - c.y); pl, L = onwall(r, d, float(np.max(ground(r[:, 0], r[:, 1]))) + max(H - 2.6, 3.2), .5, .7); s = min(1.15, L * .8 / max(1, len(nm)) * 1.1)
    if s > .35: letters(pl, nm, ['futura', 'helv', 'copperb', 'gillb'][i % 4], s, ['white', 'warm', 'red', 'gold'][i % 4], .20, .2)
DIM = {'w238675785': .16}                                       # Ellis Island hotel behind Turns 3 and 4: only its neon shows in the race pictures
def generic():
    tr, bs = btree(); B = buildings(); n = 0; done = unary_union([B[k][0] for k in DONE if k in B]); parts_ = {k: p for k, (p, t) in B.items() if 'building:part' in t}; pt = shapely.STRtree(list(parts_.values())); pl_ = list(parts_.values()); C = CORRIDOR.buffer(.9)
    skip = unary_union([osm_poly('w1198427833').buffer(6), *[p for k, (p, t) in B.items() if re.match('r193763|w14163957|w14163990|w146050490', k)]])   # pit building, stands and race-week structures belong to other models
    for i, (k, (p, t)) in enumerate(B.items()):
        c = p.centroid
        if k in DONE or p.area < 18 or p.intersection(skip).area > .3 * p.area or done.intersection(p).area > .55 * p.area: continue
        kind = t.get('building', t.get('building:part', 'yes')); num = lambda q: float(re.sub('[^0-9.].*', '', q) or 0) if q else 0
        H = num(t.get('height')) or num(t.get('building:levels')) * 3.3 + (1.2 if t.get('building:levels') else 0); a = p.area; lv = H / 3.3; mh = num(t.get('min_height'))
        if 'building:part' not in t:                            # an outline with modelled parts only gets a low base
            q = [pl_[j] for j in pt.query(p, 'intersects')]; cov = sum(p.intersection(s).area for s in q) / a
            if cov > .7: continue
            if cov > .1: H = min(H or 9, 12)
        d, _, w, _ = track(c.x, c.y); near = float(np.min(track(*np.array(p.exterior.coords if hasattr(p, 'exterior') else biggest(p).exterior.coords)[:, :2].T)[0])) - w[0]
        if not H: H = {'apartments': 8.6, 'residential': 7.5, 'house': 5, 'hotel': 13, 'carport': 3.2, 'roof': 5, 'parking': 13, 'industrial': 8, 'garage': 3.2}.get(kind, 11 if a > 5000 else 7 if a > 900 else 4.6)
        p = p.difference(C)
        if p.is_empty: continue
        with at(c.x, c.y, 'fabric'):
            n += 1
            if kind in ('roof', 'carport') or mh > 2.5:            # canopies: a slab on posts
                for g in (p.geoms if hasattr(p, 'geoms') else [p]):
                    if g.area < 15: continue
                    r = ccw(g, .6); z = float(np.max(ground(r[:, 0], r[:, 1]))) + max(H, mh); cap(TRIM, Polygon(r), z, (.34, .33, .32)); cap(TRIM, Polygon(r), z - .5, (.5, .48, .45), down=True); loft(TRIM, r, [(0, z - .5), (0, z)], (.4, .4, .4))
                    if near < 160: [beam(TRIM, (*q, gz(*q)), (*q, z - .4), .3, col=(.2, .2, .2)) for q in offset(r, -.8)[::max(1, len(r) // 6)]]
                continue
            if H >= 19 and a > 160:
                tile = 'garage' if kind == 'parking' else 'office' if kind in ('office', 'commercial') else ['condo', 'office', 'condo', 'cream', 'vdara'][i % 5]
                for g in (p.geoms if hasattr(p, 'geoms') else [p]):
                    if g.area > 60: tower(ccw(g, .8), H, tile, 4.2, 3.25, tint(WARMW, .03, 30), seed=i, trim=(.4, .38, .35), top=(5, 3, (.3, .3, .3)))
            elif kind in ('apartments', 'residential', 'house', 'hotel') or (kind == 'yes' and 5 < H < 14 and 150 < a < 1600 and c.x > 120 and c.y > -900):
                for g in (p.geoms if hasattr(p, 'geoms') else [p]):
                    if g.area < 25: continue
                    r = ccw(g, .8); zb = float(np.min(ground(r[:, 0], r[:, 1]))); z1 = zb + H; wall('M_Fac_apartments', r, zb - 1, z1, 4.2, 2.9, (16, 4), rows=2, seed=i, zfoot=zb, col=(DIM.get(k, 1.),) * 3); loft(TRIM, r, [(0, z1), (.5, z1), (.5, z1 + .5), (0, z1 + .5)], tuple(np.array((.35, .3, .26)) * DIM.get(k, 1.)))
                    with use('ground'): cap('M_Aerial', g.simplify(.8), z1 + .45, (1, 1, 1), uv=aerial_uv)
            else: podium(p, H, shop=near < 60, far='M_Fac_garage' if kind == 'parking' or 'arking' in t.get('name', '') else 'M_Blank', col=tuple(np.array([(.50, .44, .38), (.42, .40, .38), (.55, .50, .44), (.36, .30, .27)][i % 4])), seed=i, crown=((0, 0), (.35, 0), (.35, .9), (0, .9)), name=k)
            nm = SIGNS[k] if k in SIGNS else t.get('name', '')
            if nm and near < 70 and kind not in ('roof', 'carport'): name_sign(p, nm, H, i)
    print('  generic buildings', n)
# ---------------------------------------------------------------- trees found in the aerial photo
def trees():
    im = np.asarray(Image.open(f'{ROOT}/data/geo/imagery/naip.jpg').convert('RGB')).astype(np.float32); R_, G_, B_ = im[..., 0], im[..., 1], im[..., 2]; s = R_ + G_ + B_ + 1; v = gaussian_filter((2 * G_ - R_ - B_) / s, 2.2) - .35 * np.clip(gaussian_filter(s, 2.2) / 765 - .42, 0, 1); pk = (v == maximum_filter(v, 13)) & (v > .035); r, c = np.where(pk); m = META['naip']; X = m['x0'] + (c + .5) * m['res']; Y = m['y1'] - (r + .5) * m['res']; R0 = 6378137.
    lo = np.degrees(X / R0); la = np.degrees(2 * np.arctan(np.exp(Y / R0)) - np.pi / 2); x, y = world(la, lo); P = np.stack([x, y], 1); score = v[r, c]; ok = inwin(x, y, 15); P, score = P[ok], score[ok]; tr, _ = btree(); hit = np.zeros(len(P), bool); hit[tr.query(shapely.points(P), 'intersects')[0]] = True; P, score = P[~hit], score[~hit]
    golf = osm_named_poly('leisure', 'golf_course'); g = shapely.contains_xy(golf, P[:, 0], P[:, 1]) if golf is not None else np.zeros(len(P), bool); C = NOPARK.buffer(1.6); inside = shapely.contains_xy(C, P[:, 0], P[:, 1]); wet = shapely.contains_xy(LAKE['poly'].buffer(2), P[:, 0], P[:, 1]) if LAKE else False
    d, _, w, _ = track(P[:, 0], P[:, 1]); keep = ~inside & ~wet & (rng.random(len(P)) < np.where(d - w < 90, 1, np.where(g, .30, np.where(d - w < 350, .55, .28)))); P, d = P[keep], (d - w)[keep]; g = g[keep]
    own = np.array([[float(q) for q in world(e['lat'], e['lon'])] for k, e in WAY.items() if e.get('tags', {}).get('natural') == 'tree']); do, _, wo, _ = track(own[:, 0], own[:, 1]); own = own[(do > wo + 1.6)]; row = [along(q, 8.)[:, :2] for k, e, q in WAYS('natural', ('tree_row',))]; row = np.concatenate(row); do, _, wo, _ = track(row[:, 0], row[:, 1]); own = np.concatenate([own, row[do > wo + 1.6]]); own = own[~shapely.contains_xy(C, own[:, 0], own[:, 1])]
    T = cKDTree(own); far = T.query(P)[0] > 5; P = np.concatenate([own, P[far]]); print('  trees', len(P), 'near', int((d < 60).sum())); return P
def osm_named_poly(q, val):
    p = [osm_poly(f'{k[0]}{k[1]}') for k, e in WAY.items() if e.get('tags', {}).get(q) == val]; return unary_union(p) if p else None
import re
material('M_Palm', unlit=True, map=T + 'palm.png', alpha='MASK', cutoff=.42, double=True, bake=False, vcol=True)
def palm_model(node, H, r, n, droop, trunk, lean=.3, rings=3, far=False):
    """Palm at the origin: tapered trunk and arched fronds; vertex colour is a shade factor (light comes per instance)."""
    with use('treesrc', node):
        if far: tube(TRIM, [(0, 0, 0), (lean, 0, H)], trunk, 3, (.11, .09, .07))
        z = np.linspace(0, H, 5); a = np.arange(6) * 2 * math.pi / 5; rad = np.interp(z, [0, H * .06, H * .5, H], [trunk * 1.5, trunk, trunk * .82, trunk * .9]); P = np.stack([np.outer(rad, np.cos(a)) + (lean * (z / H) ** 2)[:, None], np.outer(rad, np.sin(a)), np.repeat(z[:, None], 6, 1)], 2).reshape(-1, 3)
        uv = np.stack([np.tile(.875 + .11 * np.arange(6) / 5, 5), np.repeat(z / 4., 6)], 1); far or add('M_Palm', P, quads(5, 6), uv, None, np.repeat(np.linspace(1.25, .8, 5), 6)[:, None] * np.array([1.5, 1.4, 1.3]))
        g = np.random.default_rng(int(H * 10)); c = np.array([lean, 0, H])
        for k in range(n):
            ring = k % rings; az = k * 2.39996 + g.uniform(-.15, .15); up = [1.05, .55, .05][ring] + g.uniform(-.1, .1); L = r * g.uniform(.85, 1.1) * [.8, 1., .95][ring]; s = np.linspace(0, 1, 4); el = up - droop * s; hx = np.concatenate([[0], np.cumsum(np.cos((el[1:] + el[:-1]) / 2) * L / 3)]); hz = np.concatenate([[0], np.cumsum(np.sin((el[1:] + el[:-1]) / 2) * L / 3)])
            d, e = np.array([math.cos(az), math.sin(az)]), np.array([-math.sin(az), math.cos(az)]); w = L * (.42 if far else .27); roll = g.uniform(-.5, .5)
            P = np.concatenate([c + np.stack([d[0] * hx + sg * e[0] * w * math.cos(roll), d[1] * hx + sg * e[1] * w * math.cos(roll), hz + sg * w * math.sin(roll)], 1) for sg in (-1, 1)]); sh = [1.35, 1.05, .62][ring]
            add('M_Palm', P, quads(2, 4), np.concatenate([np.stack([.01 + s * .84, np.full(4, v)], 1) for v in (.02, .98)]), (0, 0, 1), np.tile(np.linspace(.65, 1.1, 4), 2)[:, None] * sh)
def leafy_model(node, far=False):
    with use('treesrc', node):
        g = np.random.default_rng(9); tube(TRIM, [(0, 0, 0), (.1, 0, 2.2)], .16, 4, (.10, .08, .06))
        for x, y, z, r in (((0, 0, 3.9, 2.8),) if far else ((0, 0, 4.1, 2.3), (1.3, .7, 3.4, 1.6), (-1.2, .9, 3.5, 1.7), (.1, -1.4, 3.6, 1.6))):
            th = np.linspace(-math.pi / 2, math.pi / 2, 5); a = np.arange(7) * 2 * math.pi / 6; q = g.uniform(.8, 1.18, (5, 7)); q[:, 6] = q[:, 0]; P = np.stack([x + r * q * np.outer(np.cos(th), np.cos(a)), y + r * q * np.outer(np.cos(th), np.sin(a)), z + .85 * r * q * np.outer(np.sin(th), np.ones(7))], 2).reshape(-1, 3); add(TRIM, P, quads(5, 7), None, (0, 0, 1), (.42 + .55 * np.repeat(np.linspace(0, 1, 5), 7) + g.uniform(-.1, .1, 35))[:, None] * np.array([.075, .10, .045]))
def tree_light(P, h):
    q = np.concatenate([P[:, :2], (P[:, 2] + h)[:, None]], 1); return sum(irradiance(q, np.broadcast_to(np.array(n, float), (len(q), 3))) for n in ((0, 0, 1), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))) / 5
def plant(P):
    palm_model('date', 10.5, 4.3, 24, 1.25, .30); palm_model('fan', 17.5, 2.4, 20, 1.5, .19, .5); leafy_model('leafy'); palm_model('date_far', 10.5, 4.5, 9, 1.1, .30, far=True); palm_model('fan_far', 17.5, 2.7, 8, 1.3, .22, .5, far=True); leafy_model('leafy_far', True)
    z = ground(P[:, 0], P[:, 1]); d, _, w, _ = track(P[:, 0], P[:, 1]); u = rng.random(len(P)); strip = (P[:, 0] < -420) & (d < 260); kind = np.where(strip | (d - w < 60), np.where(u < .62, 0, np.where(u < .92, 1, 2)), np.where(u < .30, 0, np.where(u < .45, 1, 2)))
    for k, (n, h) in enumerate((('date', 9.), ('fan', 15.), ('leafy', 3.5))):
        q = P[kind == k]; zz = z[kind == k]; T_ = np.stack([q[:, 0], q[:, 1], zz - .1, rng.uniform(0, 6.28, len(q)), rng.uniform(.78, 1.16, len(q))], 1); L = tree_light(T_[:, :3], h) * (1. if k < 2 else 1.); dd = (d - w)[kind == k]
        for tag, m in (('near', dd < 130), ('far', dd >= 130)):
            if m.any(): INST.append(('street' if tag == 'near' else 'fabric', f'trees_{n}_{tag}', ('treesrc', n if tag == 'near' else n + '_far'), T_[m], np.clip(L[m] * 1.0, 0, 1)))
