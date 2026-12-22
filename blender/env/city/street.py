"""Street level near the circuit: a full partition of the ground into roadway, pavement, parking lots and the rest,
kerbs, lane lines, crossings, parked vehicles, footbridges, monorail, traffic signals and street-name signs."""
from fabric import *
import fabric
from textures import noise, srgb
from shapely.prepared import prep
CELL = 22.
def tex_tiles():
    """Two small tiling surfaces: worn asphalt and jointed concrete paving."""
    g = np.random.default_rng(3); n = 512; k = noise(n, n, 6, g, 5); f = g.normal(size=(n, n)); a = .13 * (.78 + .45 * k) * (1 + .10 * f); cr = np.abs(noise(n, n, 5, g, 4) - .5); a *= np.where(cr < .006, .55, 1); Image.fromarray((srgb(a[..., None] * np.array([1.02, 1., .97])) * 255).clip(0, 255).astype(np.uint8)).save(T + 'asphalt.webp', quality=78)
    k = noise(n, n, 5, g, 5); a = .30 * (.78 + .42 * k) * (1 + .05 * g.normal(size=(n, n))); y, x = np.mgrid[0:n, 0:n]; j = ((x % 128) < 2) | ((y % 128) < 2); a *= np.where(j, .55, 1) * (.92 + .16 * g.random((4, 4)).repeat(128, 0).repeat(128, 1)); Image.fromarray((srgb(a[..., None] * np.array([1.05, 1., .92])) * 255).clip(0, 255).astype(np.uint8)).save(T + 'paving.webp', quality=78)
tex_tiles(); material('M_Street', unlit=True, map=T + 'asphalt.webp'); material('M_Paving', unlit=True, map=T + 'paving.webp')
# map colour already is the albedo; vertex colour = light
def lanes(t):
    try: return int(float(t.get('lanes', 0)))
    except ValueError: return 0
def roads():
    big, small = [], []
    for k, e, q in WAYS('highway', ('primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'primary_link', 'secondary_link', 'tertiary_link', 'service', 'motorway_link')):
        t = e['tags']; c = t['highway']
        if t.get('tunnel') or t.get('covered') == 'yes' or t.get('indoor') or (t.get('layer', '0') not in ('0', '-0') and c == 'service'): continue
        n = lanes(t) or dict(primary=3, secondary=2, tertiary=2, service=1 if t.get('oneway') else 2).get(c, 1 if 'link' in c else 2); w = n * 3.45 + .9 if c != 'service' else (3.6 if n == 1 else 6.4) + (0 if t.get('service') else .6)
        (small if c == 'service' else big).append((k, t, q, n, w))
    return big, small
LAY = {}
def layout():
    """Polygons of each ground class within NEAR metres of the walls."""
    if LAY: return LAY
    c = np.stack([TX, TY], 1); zone = LineString(np.concatenate([c, c[:1]])[::6]).buffer(NEAR + 12).intersection(shapely.box(GX0 + 5, GY0 + 5, GX1 - 5, GY1 - 5)); zone = zone.difference(CORRIDOR.buffer(-.4)); B = unary_union([p.buffer(0) for p, t in buildings().values() if t.get('building') not in ('roof', 'carport')])
    big, small = roads(); near = prep(zone); f = lambda L: [r for r in L if near.intersects(LineString(r[2]))]; big, small = f(big), f(small)
    main = unary_union([LineString(q).buffer(w / 2, cap_style='flat', join_style='round') for k, t, q, n, w in big]).buffer(1.6).buffer(-1.6); serv = unary_union([LineString(q).buffer(w / 2, cap_style='square') for k, t, q, n, w in small])
    lots = unary_union([Polygon(q).buffer(0) for k, e, q in WAYS('amenity', ('parking',)) if len(q) > 3 and e['tags'].get('parking') not in ('underground', 'multi-storey', 'rooftop')])
    walk = unary_union([LineString(q).buffer(1.5) for k, e, q in WAYS('highway', ('footway', 'pedestrian', 'path')) if e['tags'].get('footway') != 'crossing' and not e['tags'].get('bridge') and e['tags'].get('layer', '0') == '0' and not e['tags'].get('indoor')] + [Polygon(q).buffer(0) for k, e, q in WAYS('highway', ('pedestrian', 'footway')) if e['tags'].get('area') == 'yes' and len(q) > 3])
    ring = main.buffer(2.6).difference(main); water = LAKE['poly'].buffer(.8) if LAKE else Polygon(); pool = unary_union([Polygon(q).buffer(0) for k, e, q in WAYS('leisure', ('swimming_pool',)) if len(q) > 3])
    free = zone.difference(water).difference(pool); road = main.intersection(free); road = unary_union([road, serv.intersection(free).difference(B), unary_union([OPEN14, OPEN3]).intersection(free)]); pave = unary_union([ring, walk]).buffer(.7).buffer(-.7).intersection(free).difference(road).difference(B); lot = lots.intersection(free).difference(road).difference(pave).difference(B); rest = free.difference(road).difference(pave).difference(lot).difference(B)
    LAY.update(zone=zone, road=road, pave=pave, lot=lot, rest=rest, big=big, small=small, B=B, main=main, pool=pool.intersection(zone)); print('  near zone', {k: round(v.area) for k, v in LAY.items() if hasattr(v, 'area')}, flush=True); return LAY
def carpet(mat, poly, dz, uv, col=(1, 1, 1), zone=None):
    """Drape a polygon over the terrain: cut on a grid so its heights follow the ground."""
    b = poly.bounds; P, T_, k = [], [], 0
    parts_ = [g for g in (poly.geoms if hasattr(poly, 'geoms') else [poly]) if g.geom_type == 'Polygon' and g.area > .4]; tr = shapely.STRtree(parts_)
    for x in np.arange(math.floor(b[0] / CELL) * CELL, b[2], CELL):
        for y in np.arange(math.floor(b[1] / CELL) * CELL, b[3], CELL):
            for j in tr.query(shapely.box(x, y, x + CELL, y + CELL)):
                try: g = shapely.clip_by_rect(parts_[j], x, y, x + CELL, y + CELL)
                except shapely.errors.GEOSException: g = parts_[j].intersection(shapely.box(x, y, x + CELL, y + CELL))
                if g.is_empty: continue
                if not g.is_valid: g = g.buffer(0)
                g = g.simplify(.08); v, t = triangulate(g)
                if len(v): P.append(v); T_.append(t + k); k += len(v)
    if not P: return
    v = np.concatenate(P); t = np.concatenate(T_); z = ground(v[:, 0], v[:, 1]) + dz; d, _, w, zt = track(v[:, 0], v[:, 1]); z = np.where(d < w + .2, np.minimum(z, zt + dz - .02), z); m = v[t].mean(1); zn = np.array([Zone(*q) for q in m])
    for q in np.unique(zn):
        u, inv = np.unique(t[zn == q], return_inverse=True)
        with use(zone=q): add(mat, np.concatenate([v[u], z[u][:, None]], 1), inv.reshape(-1, 3), uv(v[u]), (0, 0, 1), col)
def surfaces():
    L = layout()
    with use('ground'):
        carpet('M_Street', L['road'], 0., lambda v: v / 9.); carpet('M_Street', L['lot'], .02, lambda v: v / 9. + .37, (1.18, 1.16, 1.12)); carpet('M_Paving', L['pave'], .15, lambda v: v / 5.); carpet('M_Aerial', L['rest'], .10, aerial_uv)
        for g in (L['pave'].geoms if hasattr(L['pave'], 'geoms') else [L['pave']]):          # kerb faces
            if g.geom_type != 'Polygon' or g.area < 4: continue
            for r in [g.exterior, *g.interiors]:
                q = np.array(shapely.segmentize(r.simplify(.25), 12.).coords)[:, :2]; n = len(q)
                if n < 4: continue
                z = ground(q[:, 0], q[:, 1]); e = np.diff(q, axis=0); nr = np.stack([e[:, 1], -e[:, 0], 0 * e[:, 0]], 1); nr /= np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-6); a = np.c_[q, z - .05]; b = np.c_[q, z + .15]; p = np.stack([a[:-1], a[1:], b[1:], b[:-1]], 1).reshape(-1, 3); k = np.arange(n - 1) * 4; c = r.centroid
                with use(zone=Zone(c.x, c.y)): add(TRIM, p, np.concatenate([np.stack([k, k + 1, k + 2], 1), np.stack([k, k + 2, k + 3], 1)]), None, nr.repeat(4, 0), (.34, .33, .31))
        z = [(g, gz(g.centroid.x, g.centroid.y)) for g in (L['pool'].geoms if hasattr(L['pool'], 'geoms') else [L['pool']]) if g.geom_type == 'Polygon' and g.area > 8]
        for g, h in z:
            with use(zone=Zone(g.centroid.x, g.centroid.y)): cap(NEON, g.simplify(.4), h + .05, uv=U('cyan', .02))
def stripes(q, w, o, dash=None, z=.035, col=(.62, .62, .60)):
    """Painted line along q, offset o to the right; dash = (on, off)."""
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))]); L = s[-1]
    if L < 3: return None
    if dash: a = np.arange(1., L - dash[0], sum(dash)); b = a + dash[0]
    else: a = np.arange(0, L, 14.); b = np.minimum(a + 14., L)
    f = lambda t: np.stack([np.interp(t, s, q[:, k]) for k in (0, 1)], 1)
    if not len(a): return None
    A, B = f(a), f(b); d = B - A; l = np.hypot(*d.T); ok = l > .3; A, B, d = A[ok], B[ok], d[ok] / l[ok][:, None]; n = np.stack([d[:, 1], -d[:, 0]], 1); return np.stack([A + n * (o + w / 2), B + n * (o + w / 2), B + n * (o - w / 2), A + n * (o - w / 2)], 1), col, z
def paint():
    L = layout(); C = CORRIDOR.buffer(.5); ok = prep(L['road']); Q, K_, Z_ = [], [], []
    def put(r):
        if r is None: return
        q, c, z = r; m = q.mean(1); keep = shapely.contains_xy(L['road'], m[:, 0], m[:, 1]) & ~shapely.intersects(C, shapely.polygons(q)); q = q[keep]; Q.append(q); K_.append(np.broadcast_to(c, (len(q), 3))); Z_.append(np.full(len(q), z))
    yl = (.55, .36, .05)
    for k, t, q, n, w in L['big']:
        one = t.get('oneway') == 'yes' or 'link' in t['highway']; h = n * 3.45 / 2
        for i in range(1, n):
            o = -h + i * 3.45
            if not one and abs(o) < .5: put(stripes(q, .11, o - .13, None, col=yl)); put(stripes(q, .11, o + .13, None, col=yl))
            else: put(stripes(q, .13, o, (3., 7.5)))
        if one and n > 1: put(stripes(q, .13, -h + .1, None, col=yl)); put(stripes(q, .13, h - .1, None))
    for k, e, q in WAYS('highway', ('footway',)):
        if e['tags'].get('footway') == 'crossing': s = LineString(q); put(stripes(q, 2.6, 0, (.55, .65))) if s.length < 60 and ok.intersects(s) else None
    q = np.concatenate(Q); c = np.concatenate(K_); z = np.concatenate(Z_); p = q.reshape(-1, 2); h = ground(p[:, 0], p[:, 1]) + np.repeat(z, 4); m = q.mean(1); zn = np.array([Zone(*v) for v in m]); print('  painted marks', len(q))
    for v in np.unique(zn):
        i = np.where(zn == v)[0]; j = (i[:, None] * 4 + np.arange(4)).ravel(); k = np.arange(len(i)) * 4
        with use('ground', v): add(TRIM, np.c_[p[j], h[j]], np.concatenate([np.stack([k, k + 1, k + 2], 1), np.stack([k, k + 2, k + 3], 1)]), None, (0, 0, 1), c[i].repeat(4, 0))
# ---------------------------------------------------------------- vehicles
def car_model(node, L, W, H, hood, kind):
    """Low-poly parked car; body colour comes from the instance, glass and tyres stay dark."""
    with use('carsrc', node):
        b = .28; hw = W / 2; body = [(-L / 2, b), (-L / 2, .62 * H if kind == 'suv' else .55 * H), (-L / 2 + hood * (.35 if kind == 'suv' else .7), .60 * H), (L / 2 - hood, .58 * H), (L / 2 - .1, .48 * H), (L / 2, b)]
        cab = [(-L / 2 + hood * (.15 if kind == 'suv' else .75), .59 * H), (-L / 2 + hood * (.35 if kind == 'suv' else 1.25), H), (L / 2 - hood * 1.55, H), (L / 2 - hood * .85, .58 * H)]
        def prism(prof, hw0, hw1, top, c, glassy=False):
            n = len(prof); z0, z1 = prof[0][1], max(p[1] for p in prof); wd = lambda z: hw0 + (hw1 - hw0) * (z - z0) / max(z1 - z0, 1e-6); P = np.array([(x, s * wd(z), z) for s in (-1, 1) for x, z in prof]); 
            for s in (0, 1): t = [[s * n, s * n + i, s * n + i + 1] if s else [s * n, s * n + i + 1, s * n + i] for i in range(1, n - 1)]; add(TRIM, P, t if s == 0 else t, None, (0, -1 if s == 0 else 1, 0), c)
            for i in range(n - 1):
                q = P[[i, i + 1, n + i + 1, n + i]]; m = (i == 1 and glassy); add(TRIM, q, [[0, 1, 2], [0, 2, 3]], None, None, top if m else c)
        prism(body, hw, hw * .94, None, (.55, .55, .55)); prism(cab, hw * .92, hw * .74, (.62, .62, .62), (.02, .022, .028), True)
        for x in (-L * .31, L * .31):
            for s in (-1, 1): a = np.linspace(0, 2 * math.pi, 9)[:-1]; P = np.array([(x, s * (hw + .01), .32)] + [(x + .33 * math.cos(t), s * (hw + .01), .32 + .33 * math.sin(t)) for t in a]); add(TRIM, P, [[0, 1 + i, 1 + (i + 1) % 8] if s < 0 else [0, 1 + (i + 1) % 8, 1 + i] for i in range(8)], None, (0, s, 0), (.018, .018, .018))
        for s in (-1, 1): add(NEON, [(-L / 2 - .01, s * hw * .55, .55 * H), (-L / 2 - .01, s * hw * .85, .55 * H), (-L / 2 - .01, s * hw * .85, .47 * H), (-L / 2 - .01, s * hw * .55, .47 * H)], [[0, 1, 2], [0, 2, 3], [0, 2, 1], [0, 3, 2]], np.broadcast_to(U('red', .006), (4, 2)), (-1, 0, 0))
def truck_model(node):
    with use('carsrc', node):
        box(TRIM, (-.9, 0, .95), (6.2, 2.4, 2.5), 0, (.34, .34, .35)); box(TRIM, (3.2, 0, .5), (1.9, 2.2, 1.9), 0, (.30, .30, .32)); box(TRIM, (3.75, 0, 1.35), (.9, 2.05, .8), 0, (.02, .022, .028)); box(TRIM, (-.2, 0, .45), (7.4, 1.6, .5), 0, (.03, .03, .03))
        for x in (-2.8, 3.1):
            for s in (-1, 1): box(TRIM, (x, s * 1.02, 0), (.9, .3, .9), 0, (.018, .018, .018))
PAINT = np.array([(.75, .75, .74), (.75, .75, .74), (.62, .63, .65), (.30, .31, .33), (.05, .05, .055), (.03, .03, .035), (.12, .13, .15), (.32, .03, .03), (.05, .09, .24), (.36, .30, .22)]) / .55
def vehicles():
    L = layout(); car_model('sedan', 4.75, 1.84, 1.45, 1.15, 'sedan'); car_model('suv', 4.85, 1.95, 1.76, 1.05, 'suv'); truck_model('truck'); out = {'sedan': [], 'suv': [], 'truck': []}; near = prep(L['zone']); lot = prep(L['lot'].buffer(.6)); bad = unary_union([L['B'], NOPARK.buffer(2.2), L['pave'].buffer(-.4)]); badp = prep(bad); cell = {}
    def free(x, y, r):
        i, j = int(x // 5), int(y // 5)
        if any((x - u) ** 2 + (y - v) ** 2 < r * r for a in (-1, 0, 1) for b in (-1, 0, 1) for u, v in cell.get((i + a, j + b), ())): return False
        cell.setdefault((i, j), []).append((x, y)); return True
    for k, e, q in WAYS('highway', ('service',)):            # lots: cars at right angles to the aisle
        if e['tags'].get('service') != 'parking_aisle' or not near.intersects(LineString(q)): continue
        for s in (-1, 1):
            for x, y, a in along(q, 2.75, s * 5.9):
                if rng.random() < .52 and lot.contains(Point(x, y)) and not badp.intersects(Point(x, y).buffer(1.9)) and free(x, y, 2.3): out['suv' if rng.random() < .5 else 'sedan'].append((x + rng.normal() * .1, y + rng.normal() * .15, a + math.pi / 2 * (1 if rng.random() < .5 else -1)))
    for k, t, q, n, w in L['big']:                             # closed street lanes beside the walls: queued cars, vans and trucks
        if t['highway'] not in ('primary', 'secondary', 'tertiary'): continue
        for i in (0, n - 1):
            o = -n * 3.45 / 2 + (i + .5) * 3.45
            for x, y, a in along(q, 8.6, o):
                d, _, wd, _ = track(x, y); g = d[0] - wd[0]
                if -792 < x < -738 and -268 < y < -77: continue     # empty asphalt south of Turn 14: the television camera there looks across it
                if 3.4 < g < 34 and rng.random() < .42 and not badp.intersects(Point(x, y).buffer(1.6)) and free(x, y, 6.): out['truck' if rng.random() < .16 and g > 6 else 'suv' if rng.random() < .6 else 'sedan'].append((x, y, a))
    for k, v in out.items():
        if not v: continue
        v = np.array(v); z = ground(v[:, 0], v[:, 1]) + .03; T_ = np.c_[v[:, 0], v[:, 1], z, v[:, 2], np.ones(len(v))]; Li = tree_light(T_[:, :3], 1.2); INST.append(('street', f'cars_{k}', ('carsrc', k), T_, np.clip(Li * (PAINT[rng.integers(0, len(PAINT), len(v))] if k != 'truck' else 1.2), 0, 1)))
    print('  vehicles', {k: len(v) for k, v in out.items()})
def roof_units():
    """Air handlers, ducts and hatches on the flat roofs near the circuit."""
    L = layout(); near = prep(L['zone']); n = 0
    for k, (p, t) in buildings().items():
        if p.area < 260 or not near.intersects(p) or t.get('building') in ('roof', 'carport', 'house') or k in NOROOF: continue
        h = ROOFS.get(k)
        if h is None: continue
        r = p.minimum_rotated_rectangle.exterior.coords; e = np.array(r[1]) - np.array(r[0]); yaw = math.atan2(e[1], e[0]); q = p.buffer(-3.5)
        if q.is_empty: continue
        b = q.bounds; m = int(min(46, p.area / 170)); pts = rng.uniform(b[:2], b[2:], (m * 2, 2)); pts = pts[shapely.contains_xy(q, pts[:, 0], pts[:, 1])][:m]
        with at(*p.centroid.coords[0], 'fabric'):
            for x, y in pts:
                s = rng.choice([1.6, 2.4, 3.6, 6.], p=[.4, .3, .2, .1]); g = rng.uniform(.16, .30); box(TRIM, (x, y, h), (s, min(s, 2.2) * rng.uniform(.6, 1.), rng.uniform(.8, 2.1)), yaw, (g, g, g * .97)); n += 1
    print('  roof units', n)
NOROOF = set()
