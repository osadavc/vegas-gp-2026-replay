"""Beyond the modelled window: the skyline up and down the Strip, and the light carpet of the valley to the horizon.
Positions of the towers are measured (map coordinates), heights are the published ones, shapes are simplified. The road grid of the valley is the real one-mile grid; single lamps are placed by chance."""
from points import *
far_rng = np.random.default_rng(77)
def elev(x, y):
    """Height of the valley floor above the circuit's zero, rough: rising to the west and south, falling to the east (scaled from the topographic map)."""
    x, y = np.asarray(x, float), np.asarray(y, float); return 6 + np.where(x < -1500, (-1500 - x) * .019, 0) - np.clip(x - 1200, 0, 9000) * .008 + np.clip(-y - 1100, 0, None) * .010 + np.clip(y - 2600, 0, None) * .003
def box_tower(lat, lon, H, L, W, yaw, tile, glow=None, crown=None, sign=None, scol='white', slev=.36, size=8., facing_=None, trim=(.3, .3, .32), z=None, seed=0):
    x, y = [float(v) for v in world(lat, lon)]; z = float(elev(x, y)) if z is None else z; r = rect(x, y, L, W, yaw)
    with at(x, y, 'far'):
        tower(r, H, tile, 8., 6.6, glow, z0=z, seed=seed, trim=trim, sink=6., rows=5); crown and band(r, z + H + .6, 1.6, *crown, .6)
        if sign:
            for d in (facing_ if facing_ else [(0, 1), (0, -1)]): pl, l = onwall(r, d, z + H - size * 1.4, .5, .8); letters(pl, sign, 'futura', min(size, l * 1.1 / max(3, len(sign)) * 1.25), scol, slev, .0, .4)
    pts([(*q, z + H + 5) for q in r[::2]], (1., .02, .01), 14., .3, 1, phase=far_rng.random(), far=True); return x, y, z
def skyline():
    P = PURPLE; g = lambda c, s, r=60: tint(c, s, r, .4, .45)
    # north
    with at(0, 0, 'far'):
        x, y = [float(v) for v in world(36.1474, -115.1566)]; z = float(elev(x, y))                                  # The Strat, 350 m
        lathe(TRIM, (x, y, z), [(20, 0), (13, 40), (9, 110), (7.5, 200), (8.5, 238), (13, 243), (24, 252), (26, 262), (26, 268), (21, 274), (18, 284), (9, 288), (7, 300), (1.6, 302), (1.2, 350)], 14, (.50, .50, .52), glow=lambda h, H: (np.array([.05, .05, .06]) + np.exp(-((h - 250) / 26) ** 2)[:, None] * np.array([.30, .26, .34]) + np.exp(-h / 60)[:, None] * np.array([.10, .10, .14])))
        for zz, c, l in ((254, 'white', .36), (269, 'magenta', .36), (275, 'white', .2)): lathe(NEON, (x, y, z + zz), [(26.4 if zz < 260 else 25.6 if zz < 270 else 21.4, 0), (26.4 if zz < 260 else 25.6 if zz < 270 else 21.4, 2.)], 14, uv=U(c, l))
        pt(x, y, z + 350, (1, .02, .01), 40, .4, 1, far=True); pt(x, y, z + 302, (1, .02, .01), 24, .4, 1, .5, far=True)
    box_tower(36.1376, -115.1603, 224, 130, 34, 1.45, 'aria', g((.55, .7, 1), .05), ('ice', .6), 'fontainebleau', 'white', .6, 9, [(1, 0), (-1, 0)])
    x, y, z = box_tower(36.1340, -115.1664, 206, 120, 40, 1.2, 'bronze', g((1, .06, .04), .10), ('red', .6), 'RESORTS WORLD', 'red', 1., 11, [(1, 0), (-1, 0)])
    with at(x, y, 'far'): r = rect(x, y, 120, 40, 1.2); pl, l = onwall(r, (1, -.2), z + 120, .5, 1.); flat(NEON, pl, shapely.box(-45, -45, 45, 45), 0, .3, U('rose', .11)); pl, l = onwall(r, (-1, .2), z + 120, .5, 1.); flat(NEON, pl, shapely.box(-45, -45, 45, 45), 0, .3, U('violet', .11))
    box_tower(36.1426, -115.1566, 100, 90, 24, .3, 'condo', g(WARMW, .05), ('gold', .6), 'SAHARA', 'gold', .6, 7); box_tower(36.1370, -115.1652, 90, 80, 24, 1.3, 'cream', g((1, .3, .5), .06), ('pink', .36), 'CIRCUS CIRCUS', 'pink', .6, 7, [(1, 0), (-1, 0)])
    for a, h in ((.2, 1), (2.3, 1), (4.4, 1)): la, lo = 36.1358 + .00030 * math.sin(a), -115.1515 + .00040 * math.cos(a); box_tower(la, lo, 114, 80, 22, a, 'condo', g(WARMW, .05), None, 'WESTGATE' if a < 1 else None, 'white', .6, 8)
    for i, (la, lo, h) in enumerate(((36.1402, -115.1530, 138), (36.1394, -115.1520, 138), (36.1408, -115.1517, 138), (36.1398, -115.1507, 138), (36.1445, -115.1545, 120))): box_tower(la, lo, h, 38, 30, .4 * i, 'condo', g(WARMW, .03), None, seed=i)
    for i, (la, lo, h, L, W, n, c) in enumerate(((36.1715, -115.1449, 140, 60, 26, 'CIRCA', 'red'), (36.1712, -115.1440, 74, 40, 20, 'GOLDEN NUGGET', 'gold'), (36.1722, -115.1462, 72, 60, 20, 'PLAZA', 'orange'), (36.1700, -115.1452, 80, 40, 24, None, 'white'), (36.1694, -115.1427, 62, 44, 20, 'FOUR QUEENS', 'pink'), (36.1729, -115.1436, 60, 50, 18, None, 'white'), (36.1688, -115.1410, 55, 40, 20, None, 'white'), (36.1675, -115.1480, 90, 34, 30, None, 'white'), (36.1665, -115.1490, 72, 30, 30, None, 'white'))): box_tower(la, lo, h, L, W, .5 + .1 * i, 'office' if n is None else 'condo', g(WARMW, .05), (c, .36), n, c, 1., 7, seed=i + 5)
    # west
    box_tower(36.1147, -115.1950, 128, 60, 24, .2, 'condo', g((.5, .2, 1), .09), ('violet', .6), 'PALMS', 'white', 1., 9, [(1, 0), (-1, 0)]); box_tower(36.1140, -115.1962, 142, 44, 24, .2, 'vdara', g((.5, .2, 1), .05), ('blue', .6)); box_tower(36.1166, -115.1877, 125, 90, 26, 1.0, 'aria', g((1, .1, .3), .09), ('magenta', .6), 'RIO', 'magenta', 1., 14, [(1, 0), (-1, 0)]); box_tower(36.1172, -115.1925, 40, 90, 24, 0, 'condo', g(GOLD, .06), ('gold', .36), 'GOLD COAST', 'gold', .6, 6); box_tower(36.1023, -115.2015, 88, 90, 22, .1, 'cream', g((.6, .2, 1), .07), ('violet', .6), 'ORLEANS', 'orange', .6, 8, [(1, 0)]); box_tower(36.1290, -115.1716, 195, 56, 30, 1.3, 'bronze', g(GOLD, .05), ('gold', .36), None)
    # south
    x, y = [float(v) for v in world(36.0988, -115.1754)]; z = float(elev(x, y))
    with at(x, y, 'far'):                                       # Excalibur: two towers with coloured cones
        for k, (dx, dy) in enumerate(((-55, 0), (55, 20))):
            r = rect(x + dx, y + dy, 84, 24, .3 + k * 1.2); tower(r, 74, 'cream', 8., 6.6, g(WARMW, .10), z0=z, trim=(.6, .55, .5), rows=5)
            for j, c in enumerate(r): lathe(TRIM, (*c, z), [(6, 0), (6, 84), (8, 85), (.3, 108)], 8, (.6, .55, .5), glow=lambda h, H, j=j: np.where((h > 84)[:, None], np.array([(.02, .06, .5), (.5, .02, .03)][j % 2]), np.array(WARMW) * .10))
    x, y = [float(v) for v in world(36.0955, -115.1761)]; z = float(elev(x, y)); e = 91.
    with at(x, y, 'far'):                                       # Luxor: dark pyramid, lines of light on the edges, the beam from its top
        r = rect(x, y, 2 * e, 2 * e, 0); top = np.array([x, y, z + 107.])
        for k in range(4): a, b = np.array([*r[k], z]), np.array([*r[(k + 1) % 4], z]); add(TRIM, [a, b, top], [[0, 1, 2]], None, None, (.05, .05, .055), np.array([[.05, .05, .06]] * 3)); P = line_pts(a, top, 5.); pts(P, (1., .95, .9), 12., .25, 0, far=True, phase=0.)
        pt(x, y, z + 109, (.85, .92, 1.), 4000, 1.2, 0, far=True)
    for k, (dx, dy) in enumerate(((0, 0), (95, 60))): box_tower(36.0968 + dy * 1e-5, -115.1757 + dx * 1e-5, 100, 60, 22, .8 + k, 'bronze', g((1, .8, .5), .04))
    for a in (.4, 2.5, 4.6): box_tower(36.0919 + .0005 * math.sin(a), -115.1750 + .0006 * math.cos(a), 146, 100, 26, a, 'bellagio', g(GOLD, .28, 90), ('gold', .36), 'MANDALAY BAY' if a > 2 else None, 'gold', .6, 9, [(0, 1), (1, 0)])
    box_tower(36.0904, -115.1766, 146, 60, 26, .5, 'vdara', g((.8, .85, 1), .05), ('ice', .36)); x, y = [float(v) for v in world(36.0909, -115.1833)]; z = float(elev(x, y))
    with at(x, y, 'far'):                                       # Allegiant Stadium: black oval with white light lines
        a = np.linspace(0, 2 * math.pi, 41)[:-1]; r = np.stack([x + 118 * np.cos(a), y + 150 * np.sin(a)], 1); loft(TRIM, r, [(0, z), (4, z + 18), (2, z + 48), (-10, z + 60), (-60, z + 68)], (.02, .02, .024), close_top=True); [band(r, z + h, .9, 'white', l, o) for h, l, o in ((20, .6, 5), (30, .36, 4.6), (40, .36, 4), (49, 1., 2.6))]
def line_pts(a, b, step): a, b = np.asarray(a, float), np.asarray(b, float); n = max(2, int(np.linalg.norm(b - a) / step)); return a + (b - a) * np.linspace(0, 1, n)[:, None]
# ---------------------------------------------------------------- the valley
EW = [36.2385, 36.2180, 36.1959, 36.1810, 36.1665, 36.1590, 36.1440, 36.1299, 36.1258, 36.1150, 36.1002, 36.0930, 36.0857, 36.0715, 36.0567, 36.0410, 36.0270, 36.0117]
NS = [-115.0640, -115.0820, -115.1010, -115.1190, -115.1367, -115.1455, -115.1545, -115.1900, -115.2075, -115.2250, -115.2430, -115.2610, -115.2785, -115.2975, -115.3150, -115.3330]
I15 = [(36.000, -115.184), (36.030, -115.182), (36.055, -115.1805), (36.080, -115.1822), (36.100, -115.1828), (36.115, -115.1822), (36.130, -115.1800), (36.144, -115.1725), (36.159, -115.1585), (36.172, -115.1495), (36.190, -115.132), (36.215, -115.108), (36.250, -115.080)]
US95 = [(36.172, -115.1495), (36.173, -115.170), (36.172, -115.200), (36.180, -115.224), (36.215, -115.244), (36.260, -115.262)]
LED_, HPS, WARMR = np.array([1., .90, .74]), np.array([1., .50, .14]), np.array([1., .70, .40])
def outside_win(P, m=20): return ~((P[:, 0] > GX0 + m) & (P[:, 0] < GX1 - m) & (P[:, 1] > GY0 + m) & (P[:, 1] < GY1 - m))
def dark(la, lo): return ((la > 36.066) & (la < 36.0985) & (lo > -115.168) & (lo < -115.128)) | (lo > -115.02)          # airport
def road_lights(q, step, flux, traffic=0, mix=.35):
    q = np.array([[float(v) for v in world(*p)] for p in q]); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))]); d = np.hypot(q[0][0], q[0][1]); t = np.arange(0, s[-1], step) + far_rng.uniform(-6, 6, len(np.arange(0, s[-1], step))); P = np.stack([np.interp(t, s, q[:, k]) for k in (0, 1)], 1); D = np.stack([np.interp(t + 5, s, q[:, k]) - np.interp(t - 5, s, q[:, k]) for k in (0, 1)], 1); D /= np.maximum(np.hypot(*D.T), 1e-6)[:, None]; n = np.stack([D[:, 1], -D[:, 0]], 1)
    P = P + n * (far_rng.choice([-1, 1], len(P)) * 15)[:, None]; la, lo = latlon(P[:, 0], P[:, 1]); far_ = np.hypot(P[:, 0] + 200, P[:, 1] - 700); k = outside_win(P) & ~dark(la, lo) & (far_ < 13500) & (far_rng.random(len(P)) < np.clip(5200 / np.maximum(far_, 1), .16, 1)); hps = far_rng.random() < mix
    c = np.where((far_rng.random(len(P)) < (.9 if hps else .12))[:, None], HPS, LED_); w = np.clip(far_ / 5200, 1, 5); pts(np.c_[P, elev(*P.T) + 9][k], c[k], (flux * w * far_rng.lognormal(-.1, .6, len(P)))[k], .22, 0, far=True)
    if traffic:
        m = int(s[-1] / traffic); t = far_rng.uniform(0, s[-1], m); P = np.stack([np.interp(t, s, q[:, k]) for k in (0, 1)], 1); D = np.stack([np.interp(t + 40, s, q[:, k]) - np.interp(t - 40, s, q[:, k]) for k in (0, 1)], 1); D /= np.maximum(np.hypot(*D.T), 1e-6)[:, None]; n = np.stack([D[:, 1], -D[:, 0]], 1); sg = far_rng.choice([-1, 1], m); P = P + n * (sg * far_rng.uniform(3, 14, m))[:, None]; D = D * sg[:, None]; la, lo = latlon(P[:, 0], P[:, 1]); k = ~dark(la, lo) & (np.hypot(*P.T) < 9000) & outside_win(P, -400)
        for p, d, w in zip(P[k], D[k], far_rng.random(int(k.sum()))): pt(*p, float(elev(*p)) + 1, (1., .95, .85) if w < .5 else (1., .03, .01), 14. if w < .5 else 7., .15, 2, None, yaw_of(d), 600., far=True)
def valley():
    lon0, lon1, lat0, lat1 = -115.345, -115.045, 35.995, 36.262
    for la in EW: a, b = (-115.30 if la > 36.2 else lon0), lon1; road_lights([(la, x) for x in np.linspace(a, b, 40)], 48, 10., 0 if la in (36.1258, 36.0930, 36.0270) else 190)
    for lo in NS: road_lights([(y, lo) for y in np.linspace(lat0 + .01, lat1 - .015, 40)], 48, 10., 210)
    for q in (I15, US95): road_lights(q, 44, 22., 26, 0.)
    road_lights([(36.17, -115.140), (36.13, -115.085), (36.09, -115.045)], 48, 12., 120); road_lights([(36.0, -115.172), (36.05, -115.1722), (36.085, -115.1725), (36.0985, -115.1728)], 34, 14., 90); road_lights([(36.131, -115.1645), (36.144, -115.1565), (36.158, -115.1500), (36.170, -115.1435)], 34, 14., 90)
    # houses and shops between the big roads
    n = 100000; la, lo = far_rng.uniform(lat0, lat1, n), far_rng.uniform(lon0, lon1, n); x, y = world(la, lo); P = np.stack([x, y], 1); r = np.hypot(x + 200, y - 700); nb = np.sin(la * 1900 + 1.3) * np.sin(lo * 1500) + .6 * np.sin(la * 4100) * np.sin(lo * 3700 + 2); k = outside_win(P) & ~dark(la, lo) & (r < 13000) & (far_rng.random(n) < np.clip(.55 + .45 * nb, .05, 1) * np.clip(4800 / np.maximum(r, 1), .25, 1)); P, r = P[k], r[k]; w = far_rng.random(len(P)); c = np.select([w[:, None] < .46, w[:, None] < .80, w[:, None] < .90, w[:, None] < .94, w[:, None] < .97], [LED_, HPS, WARMR, np.array([.55, .75, 1.]), np.array([1., .06, .04])], np.array([.1, 1., .35])); pts(np.c_[P, elev(*P.T) + far_rng.uniform(3, 7, len(P))], c, 3.6 * np.clip(r / 4200, 1, 5) * far_rng.lognormal(-.25, 1.05, len(P)), .15, 0, far=True); print('  valley houses', len(P))
    # bright corners where two big roads meet: petrol stations, malls, signs
    for a in EW:
        for b in NS:
            if far_rng.random() < .25: continue
            m = far_rng.integers(8, 26); P = np.array(world(a + far_rng.normal(0, .0011, m), b + far_rng.normal(0, .0014, m))).T; r = np.hypot(P[:, 0] + 200, P[:, 1] - 700); q, p2 = latlon(P[:, 0], P[:, 1]); k = outside_win(P) & (r < 13000) & ~dark(q, p2); w = far_rng.random(m)[:, None]; c = np.select([w < .62, w < .78, w < .88, w < .94], [np.array([1., .97, .92]), HPS, np.array([1., .05, .03]), np.array([.1, .35, 1.])], np.array([.05, 1., .4])); pts(np.c_[P, elev(*P.T) + 7][k], c[k], (16. * np.clip(r / 4200, 1, 5) * far_rng.uniform(.5, 2., m))[k], .3, 0, far=True)
    # airport: runway edges, taxiways, terminal roofs
    for (a, b), c, st in (((( 36.0800, -115.1640), (36.0763, -115.1330)), (1., .95, .85), 60), (((36.0772, -115.1640), (36.0738, -115.1345)), (1., .95, .85), 60), (((36.0850, -115.1700), (36.0660, -115.1520)), (1., .95, .85), 60), (((36.0815, -115.1600), (36.0790, -115.1380)), (.05, .15, 1.), 40), (((36.0835, -115.1550), (36.0835, -115.1430)), (1., .9, .7), 26), (((36.0862, -115.1530), (36.0862, -115.1420)), (1., .9, .7), 26)):
        P = line_pts(np.array([*[float(v) for v in world(*a)], 0]), np.array([*[float(v) for v in world(*b)], 0]), st); P[:, 2] = elev(P[:, 0], P[:, 1]) + 2; pts(P, c, 9. if c[2] < .9 else 6., .2, 0, far=True)
def street_points():
    """A steady point on every street lamp of the modelled city, small path lights in the hotel gardens, warning lights on the towers, cars on the open roads."""
    K_ = next(q for q in INST if q[1] == 'street_lamps')[3]; d, _, w, _ = track(K_[:, 0], K_[:, 1]); warm = far_rng.random(len(K_)) < .30; c = np.where(warm[:, None], HPS, LED_); pts(np.c_[K_[:, 0] + 1.95 * np.cos(K_[:, 3]), K_[:, 1] + 1.95 * np.sin(K_[:, 3]), K_[:, 2] + 8.8], c, np.where(d - w < 14, .25, np.where(d - w < 45, .7, 2.2)) * far_rng.lognormal(0, .5, len(K_)), .10, 6)
    tr, bs = btree(); n = 9000; x, y = far_rng.uniform(GX0 + 30, GX1 - 30, n), far_rng.uniform(GY0 + 30, GY1 - 30, n); d, _, w, _ = track(x, y); g = np.sin(x * .021 + 1) * np.sin(y * .017) + .7 * np.sin(x * .05) * np.sin(y * .043 + 2); k = (d > w + 26) & (g > .10); hit = np.zeros(n, bool); hit[tr.query(shapely.points(np.c_[x, y]), 'intersects')[0]] = True; k &= ~hit
    if LAKE: k &= ~shapely.contains_xy(LAKE['poly'].buffer(3), x, y)
    off = (d - w)[k]; x, y = x[k], y[k]; w = far_rng.random(len(x))[:, None]; c = np.select([w < .60, w < .84, w < .92, w < .95], [np.array([1., .52, .16]), np.array([1., .82, .55]), np.array([1., .97, .92]), np.array([.1, .5, 1.])], np.array([1., .1, .08])); pts(np.c_[x, y, ground(x, y) + far_rng.uniform(.6, 3.2, len(x))], c, .22 * far_rng.lognormal(0, .9, len(x)) * np.clip(off / 90, .25, 1), .05, 0); print('  garden and yard lights', len(x))
    top = {}
    for k, z in ROOFS.items(): top[k] = z
    B = buildings()
    for k, (p, t) in B.items():
        h = float(re.sub('[^0-9.].*', '', t.get('height', '') or '0') or 0)
        if h < 85 or p.area < 300: continue
        r = ccw(p, 3.); z = float(np.max(ground(r[:, 0], r[:, 1]))) + h + 6; f = far_rng.random(); e = r[[int(np.argmin(r @ v)) for v in ((1, 0), (-1, 0), (0, 1))]]; pts(np.c_[np.unique(e, axis=0), np.full(len(np.unique(e, axis=0)), z)], (1., .02, .01), 6., .18, 1, phase=f)
    C = CORRIDOR.buffer(100); m = 0
    for k, e, q in WAYS('highway', ('primary', 'secondary', 'motorway', 'tertiary', 'motorway_link', 'trunk')):
        big = e['tags']['highway'] == 'motorway'; seg = np.hypot(*np.diff(q, axis=0).T)
        for a, b, L in zip(q[:-1], q[1:], seg):
            if L < 90 or C.intersects(LineString([a, b])): continue
            d = (b - a) / L; nr = np.array([d[1], -d[0]]); lanes = 3 if big else 2; one = e['tags'].get('oneway') == 'yes'
            for _ in range(int(far_rng.poisson(L / (24 if big else 55)))):
                sg = 1 if one else far_rng.choice([-1, 1]); o = far_rng.uniform(1.5, 3.4 * lanes) * (1 if not one else far_rng.choice([-1, 1])); c = (a + b) / 2 + nr * o * sg; z = gz(*c) + .8 if inwin(*c, 5) else float(elev(*c)) + .8; f = far_rng.random()
                run = min(L * .96, 5000); 
                for s_, col, fl in ((1, (1., .95, .84), 2.4), (-1, (1., .01, .005), 1.0)): p = c + d * sg * s_ * 2.; pt(*p, z, col, fl, .10, 4 if False else 2, f, yaw_of(d * sg), run)
                m += 1
    print('  moving cars', m)
ALL = [skyline, valley, street_points]
