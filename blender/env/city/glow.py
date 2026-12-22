"""Race-week show lighting behind the fences: lamp rows and coloured cloth on the stands, big screens, light columns, the Turn 4 club, neon lines.
Places and colours read from Antonelli's pole lap (second -> s) and the TSN race cut; sizes scaled from cars and fences in the same pictures."""
from points import *
STEP = TR['step']
G, RD, MG, VI, CY, BL, WH, AM = (.004, 1., .05), (1., .004, .02), (1., .0, .70), (.32, .01, 1.), (.01, .80, 1.), (.02, .10, 1.), (1., .96, .92), (1., .50, .12)
NEONRGB = {'green': (.004, 1., .05), 'lime': (.2, 1., .02), 'violet': (.32, .01, 1.), 'blue': (.02, .10, 1.), 'orange': (1., .2, .02), 'warm': (1., .7, .4)}
NEONC = {G: 'green', RD: 'red', MG: 'magenta', VI: 'violet', CY: 'cyan', BL: 'blue', WH: 'white', AM: 'amber'}
def frame(s): i = int(round(s / STEP)) % len(TX); j = (i + 2) % len(TX); h = (i - 2) % len(TX); t = np.array([TX[j] - TX[h], TY[j] - TY[h]]); return i, t / np.hypot(*t)
def TS(s): return s + np.interp(s, [4560, 4848, 4940, 5190, 5236, 5484, 5702, 5717, 6025, 6066], [0, 13.5, 13.5, 14.5, 14, 10, 9, 10, 8, 0])     # places read from the pole lap sat too early here (circuit agent, +-3 m)
RS_ = np.array([(55, 350), (146, 385), (238, 426), (330, 476), (421, 529), (513, 588), (604, 651), (696, 718), (788, 790), (879, 868), (971, 951), (1064, 1039), (1162, 1131), (1261, 1230), (1428, 1420), (1559, 1542), (1679, 1611), (1787, 1698), (1885, 1819), (1971, 1952), (2047, 2044), (2112, 2113), (2194, 2179), (2288, 2248), (2393, 2309), (2506, 2413), (2624, 2552), (2745, 2708), (2868, 2867), (2992, 3021), (3122, 3164), (3257, 3242), (3398, 3316), (3543, 3435), (3692, 3590), (3846, 3768), (4005, 3956), (4167, 4148), (4335, 4339), (4560, 4560)], float)
def RS(s): return float(np.interp(s, RS_[:, 0], RS_[:, 1])) if 55 < s < 4560 else s     # first reading of the pole lap -> true lap distance, from the speed profile of the six fastest race laps (+-20 m)
def side(s, sd, off):
    """Point `off` metres behind the wall on side 'L' or 'R' at lap distance s; also the direction back to the track and the road height."""
    i, t = frame(TS(s)); k = 1 if sd == 'L' else -1; l = TL[i] * k; w = (WL if k > 0 else WR)[i]; p = np.array([TX[i], TY[i]]) + l * (w + off)
    if off > 0:                                                # beyond the open run-off of Turn 3 and the closed Boulevard, where these reach past the wall of track.json
        m = min(off, 5.); C = OPEN3B if TS(s) < 1000 else KEEPOUT if sd == 'R' and 2040 < s < 2260 else OPEN14B
        for _ in range(60):
            if not C.contains(Point(*p)) and Point(*p).distance(C) >= m - .5: break
            p = p + l
    return p, -l, float(TZ[i])
def bake_like(p, d): return [(*q[:2], z) for q, z in zip(p, d)]
STEEL = (.16, .165, .17); OPEN3B, OPEN14B = OPEN3.buffer(.01), OPEN14.buffer(.01)
def truss(a, b, w=.45, bay=1.8, col=STEEL, glow=None, tri=False):
    """Lattice girder between two points."""
    a, b = np.asarray(a, float), np.asarray(b, float); t = b - a; L = np.linalg.norm(t)
    if L < .5: return
    t /= L; ref = np.array([0, 0, 1.]) if abs(t[2]) < .9 else np.array([1., 0, 0]); u = np.cross(t, ref); u /= np.linalg.norm(u); v = np.cross(u, t); c = [(u * x + v * y) * w / 2 for x, y in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
    for q in c: beam(TRIM, a + q, b + q, .07, col=col, glow=glow)
    n = max(1, round(L / bay))
    for i in range(n):
        for j in range(4):
            if j % 2 and tri: continue
            p, q = c[j], c[(j + 1) % 4]; p, q = (p, q) if i % 2 else (q, p); beam(TRIM, a + t * L * i / n + p, a + t * L * (i + 1) / n + q, .045, col=col, glow=glow)
def quad(mat, a, b, z0, z1, col=(1, 1, 1), glow=None, uv=None, both=False):
    p = np.array([[*a, z0], [*b, z0], [*b, z1], [*a, z1]]); add(mat, p, [[0, 1, 2], [0, 2, 3]], uv, None, col, None if glow is None else np.asarray(glow, float))
    if both: add(mat, p, [[0, 2, 1], [0, 3, 2]], uv, None, col, None if glow is None else np.asarray(glow, float))
LIVE = 'M_LedLive'; material(LIVE, emap=T + 'live.webp', strength=8., base=(0, 0, 0), rough=1., bake=False, vcol=False)     # picture 0..1 over each screen: the engine may put a live camera here
def show(pl, w, h, name, frame=.35, depth=.5, back=True, glow=1., x=0., y=0.):
    u0, v0, u1, v1, a = ART[name]; r = w / h
    if r > a: m = (v1 - v0) * (1 - a / r) / 2; v0, v1 = v0 + m, v1 - m
    else: m = (u1 - u0) * (1 - r / a) / 2; u0, u1 = u0 + m, u1 - m
    if name == 'tv_a':                                         # running order at the left, the race picture beside it
        a_, b_ = x - w / 2, x + w / 2; m_ = a_ + w * .22; u0, v0, u1, v1, _ = ART['rows']
        for mat, p0, p1, uv in ((SHOW, a_, m_, [[u0, v0], [u1, v0], [u1, v1], [u0, v1]]), (LIVE, m_, b_, [[0, 0], [1, 0], [1, 1], [0, 1]])): add(mat, pl.at(np.array([p0, p1, p1, p0]), np.array([-1, -1, 1, 1]) * h / 2 + y, np.full(4, depth + .08)), [[0, 1, 2], [0, 2, 3]], uv, pl.n)
        u0, v0, u1, v1, _ = ART[name]
    q = np.array([[x - w / 2, y - h / 2], [x + w / 2, y - h / 2], [x + w / 2, y + h / 2], [x - w / 2, y + h / 2]]); name == 'tv_a' or add(SHOW, pl.at(q[:, 0], q[:, 1], np.full(4, depth + .08)), [[0, 1, 2], [0, 2, 3]], [[u0, v0], [u1, v0], [u1, v1], [u0, v1]], pl.n)
    if back: flat(TRIM, pl, shapely.box(x - w / 2 - frame, y - h / 2 - frame, x + w / 2 + frame, y + h / 2 + frame), depth, 0, col=(.02, .02, .022), side=(TRIM, (0, 0), (.03, .03, .032))); flat(TRIM, Plane(pl.at(0, 0, 0), -pl.r, pl.u), shapely.box(-x - w / 2 - frame, y - h / 2 - frame, -x + w / 2 + frame, y + h / 2 + frame), 0, .02, col=(.03, .03, .032))
    if glow: im = SHOWIMG; H, W = im.shape[:2]; c = im[int((1 - v1) * H):max(int((1 - v0) * H), int((1 - v1) * H) + 1), int(u0 * W):int(u1 * W)].reshape(-1, 3).mean(0); lamp(*pl.at(x, y, depth + 3), c, glow * .8 * w * h, max(w, h) * .45)
SHOWIMG = (np.asarray(Image.open(T + 'show.png').convert('RGB')).astype(float)[::4, ::4] / 255) ** 2.2
def plane_at(p, n, z): n = np.asarray(n, float) / np.hypot(*n); return Plane((*p, z), (-n[1], n[0], 0))
def line_of(a, b, step): L = np.hypot(*(np.subtract(b, a)[:2])); n = max(2, int(round(L / step)) + 1); return np.linspace(a, b, n)
def lamps_on(a, b, color, step=2.2, flux=5., r=.11, dirn=None, wave=False, hang=.0):
    """Row of lamps between two points (x, y, z) that look along dirn."""
    P = line_of(np.asarray(a, float), np.asarray(b, float), step); P = P - (0, 0, hang); yaw = 0. if dirn is None else yaw_of(dirn); pts(P, color, flux, r, 0 if dirn is None else (5 if wave else 4), yaw, phase=np.linspace(0, 1, len(P)) if wave else None)
def bigscreen(s, sd, w, h, art, off=4., z=4.8, turn=0., legs=True):
    p, n, zr = side(s, sd, off); a = math.atan2(n[1], n[0]) + math.radians(turn); n = np.array([math.cos(a), math.sin(a)])
    with at(*p, 'show'):
        pl = plane_at(p, n, zr + z + h / 2); show(pl, w, h, art); g = gz(*p)
        for x in (-w * .36, w * .36): q = pl.at(x, 0, -.35); legs and truss((q[0], q[1], g), (q[0], q[1], zr + z + h + .5), .45, 1.8, STEEL, tri=True)
        c = pl.at(-w / 2, h / 2 + .7, .1), pl.at(w / 2, h / 2 + .7, .1); truss(*c, .35, 1.6, STEEL, tri=True); lamps_on(pl.at(-w / 2, h / 2 + .5, .5), pl.at(w / 2, h / 2 + .5, .5), WH, 2.4, 1.4, .08, n)
def column(s, sd, h, w=1.0, art='col_lilac', off=3., z=.4):
    p, n, zr = side(s, sd, off); g = gz(*p)
    with at(*p, 'show'):
        for k in range(4): a = math.atan2(n[1], n[0]) + k * math.pi / 2; q = p + np.array([math.cos(a), math.sin(a)]) * w * .5; show(plane_at(q, (math.cos(a), math.sin(a)), g + z + h / 2), w * .94, h, art, back=False, depth=.03, glow=0)
        cap(TRIM, Polygon(rect(*p, w, w, math.atan2(n[1], n[0]))), g + z + h, (.03, .03, .03)); lamp(p[0] + n[0] * 3, p[1] + n[1] * 3, g + h * .5, ART and (.75, .5, 1.) if art == 'col_lilac' else (1., .1, .6) if art == 'col_magenta' else (.9, .95, 1.), 26 * h / 8, 3)
def mast(s, sd, h, color, off=6., n=4, flux=9., wave=True):
    """Truss tower with a cross bar and moving heads."""
    p, d, zr = side(s, sd, off)
    if NOPARK.buffer(1.).contains(Point(*p)): return
    g = gz(*p); t = np.array([-d[1], d[0]]); gl = np.array(color) * (.07 if color is WH else .22)
    with at(*p, 'show'):
        truss((*p, g), (*p, zr + h), .5, 1.6, STEEL, gl); a, b = (*(p - t * 2.6), zr + h), (*(p + t * 2.6), zr + h); truss(a, b, .4, 1.3, STEEL, gl, tri=True); lamps_on(np.array(a) - (0, 0, .5), np.array(b) - (0, 0, .5), color, 5.2 / max(1, n - 1), flux, .13, d, wave); lamp(p[0] + d[0] * 2, p[1] + d[1] * 2, zr + h - 2, color, 45, 3)
# ---------------------------------------------------------------- stands
Z = json.load(open(f'{ROOT}/public/data/crowd_zones.json'))['zones']
STANDS = dict(main=(RD, G, G), turn3a=(RD, VI), turn3b=(RD, G), heineken1=(G, G), heineken2=(G, G), tmobile1=(MG, MG), tmobile2=(MG, VI), tmobile3=(MG, MG), tmobile4=(MG, MG), bellagio1=(AM, WH), bellagio2=(AM, RD), harmon1=(VI, CY), harmon3=(VI, VI))
def stands():
    n = 0
    for q in Z:
        if 'rows' not in q or q['id'] not in STANDS: continue
        c1, c2 = STANDS[q['id']][:2]; c3 = STANDS[q['id']][-1] if len(STANDS[q['id']]) > 2 else c1; top = max(r['a'][1] for r in q['rows']); low = min(r['a'][1] for r in q['rows'])
        for r in q['rows']:
            if r['a'][1] < top - .1: continue
            f = np.array([math.sin(r['yaw']), -math.cos(r['yaw'])]); a, b = [np.array([r[k][0], -r[k][2]]) - f * 1.9 for k in 'ab']; a, b = (a, b) if np.cross([*(b - a), 0], [*f, 0])[2] > 0 else (b, a); L = np.hypot(*(b - a)); t = (b - a) / L; a, b = a - t * .75, b + t * .75; m = (a + b) / 2; ga, gb = gz(*a), gz(*b); H = top + 4.4; n += 1
            with at(*m, 'show'):
                g1, g2 = np.array(c1), np.array(c2); lo, hi = top - .4, top + 2.5
                g3 = np.array(c3); gl = np.array([g3 * .16, g3 * .16, g3 * .035, g3 * .035]); quad(TRIM, b, a, lo, hi, (.55, .55, .57), gl)                               # cloth behind the last row, lit from its foot: towards the track
                k = 3; zs = np.linspace(min(ga, gb), lo, k + 1)
                for i in range(k): e0, e1 = [np.exp(-(z - zs[0]) / 4.) * .16 + .008 for z in (zs[i], zs[i + 1])]; quad(TRIM, a, b, zs[i], zs[i + 1], (.40, .40, .42), np.array([g2 * e0, g2 * e0, g2 * e1, g2 * e1]))   # back of the stand
                quad(TRIM, a, b, lo, hi, (.25, .25, .27), np.array([g2 * .03] * 4))
                truss((*a, H), (*b, H), .5, 1.9, STEEL, g1 * .30); x = a + t * .3; truss((*x, gz(*x)), (*x, H + .2), .45, 2.2, STEEL, g1 * .20, tri=True)
                lamps_on((*(a + f * .3), H - .5), (*(b + f * .3), H - .5), c1, 2.1, 5.5, .12, f, wave=q['id'].startswith('tmobile'))
                add(NEON, [[*(b + f * .08), hi], [*(a + f * .08), hi], [*(a + f * .08), hi + .10], [*(b + f * .08), hi + .10]], [[0, 1, 2], [0, 2, 3]], np.broadcast_to(U(NEONC[c3], .11), (4, 2)), (0, 0, 1)); lamp(*(m + f * 7), top + 1, c3, 30, 5); lamp(*(m - f * 3), min(ga, gb) + 3, c2, 9, 3)
    print('  stand bays with lamps', n)
def screens():
    for a in [(960, 'R', 12.5, 7., 'tv_a', 5., 5.), (1728, 'L', 12.5, 7., 'tv_a', 5., 5.), (1914, 'L', 11, 6.2, 'tv_b', 5., 5.), (1987, 'L', 11, 6.2, 'tv_a', 5., 5.), (2214, 'R', 11, 6.2, 'tv_a', 8., 5.4), (4312, 'L', 11, 6.2, 'tv_a', 5., 5.4), (4520, 'L', 12.5, 7., 'tv_b', 5., 5.4), (5632, 'R', 9, 5.1, 'tv_a', 4., 5.), (5774, 'R', 12.5, 7., 'tv_a', 4., 5.), (5886, 'R', 11, 6.2, 'tv_b', 4., 5.)]: bigscreen(RS(a[0]), *a[1:5], off=a[5], z=a[6])
    for a in [(5388, 'L', 8, 10, 'drive', 11., 4.6), (5362, 'L', 7, 9, 'luxe', 12., 5.), (5470, 'L', 9, 5, 'drive', 9., 4.8), (5604, 'R', 3.2, 7.5, 'luxe', 3.5, 4.4), (5296, 'L', 9, 5.4, 'concert', 7., 5.2), (3452, 'L', 9, 6, 'luxe', 13., 7.), (3820, 'L', 11, 7, 'winner', 11., 6.5), (4705, 'L', 9, 6, 'concert', 14., 6.), (4935, 'L', 10, 6.5, 'fire', 14., 6.)]: bigscreen(RS(a[0]), *a[1:5], off=a[5], z=a[6], turn=0)
    for q in (984, 1000): bigscreen(q, 'R', 14.5, 3.0, 'lines', off=2.2, z=4.6)
    bigscreen(5408, 'R', 8.5, 11, 'violet', off=5., z=3.4, turn=28); p, n, z = side(5400, 'R', 1.5); lamp(p[0], p[1], z + 9, VI, 900, 5); lamp(p[0] + 4, p[1], z + 8, MG, 420, 5)
    for a in [(1602, 'R', 8, 'col_lilac', 4.), (1640, 'R', 8, 'col_lilac', 3.5), (1700, 'L', 7, 'col_lilac', 4.), (1790, 'L', 7, 'col_magenta', 4.), (1862, 'L', 7, 'col_lilac', 4.), (1945, 'L', 8, 'col_lilac', 3.5), (2030, 'L', 7, 'col_magenta', 4.), (2075, 'L', 8, 'col_lilac', 4.), (2205, 'L', 7, 'col_magenta', 5.), (938, 'R', 8, 'col_lilac', 9.), (946, 'R', 6, 'col_magenta', 10.), (5300, 'R', 7, 'col_ice', 5.), (5510, 'L', 6, 'col_ice', 6.), (5700, 'L', 7, 'col_lilac', 5.)]: column(RS(a[0]), a[1], a[2], 1.1, a[3], a[4])
def masts():
    for s in np.arange(1585, 2345, 58):
        for sd in 'LR':
            if (sd == 'R' and (1650 < s < 1800 or 1880 < s < 2020)) or (sd == 'L' and 2095 < s < 2165): continue          # a stand is there already
            mast(s + (11 if sd == 'R' else 0), sd, 11.5 + 1.5 * ((s // 58) % 2), MG if (s // 58) % 4 else VI, 7.5, 4, 10.)
    for s, sd, c in ((436, 'R', VI), (462, 'R', WH), (490, 'R', RD), (430, 'L', WH), (470, 'L', WH), (505, 'L', VI), (380, 'L', WH), (330, 'R', WH), (365, 'R', WH), (395, 'R', WH), (960, 'L', RD), (1000, 'L', G), (1030, 'L', RD), (2420, 'L', MG), (2470, 'L', MG), (2522, 'L', MG), (2600, 'L', MG), (3215, 'R', RD), (5250, 'L', CY), (5330, 'R', VI), (5430, 'R', MG), (5600, 'L', CY), (5640, 'L', RD), (5668, 'L', CY), (5850, 'R', RD), (5950, 'L', VI), (5985, 'L', RD), (6020, 'L', VI), (6050, 'L', G)): mast(RS(s), sd, 11.5, c, 7., 4, 8.)
    # Dotted red row over the roofs left of Koval (pole lap 20 s, race cut 674 s)
    for s0, s1, sd, off, h, c, st in ((1290, 1372, 'L', 9., 12.5, RD, 3.2), (5548, 5672, 'L', 9.5, 11.5, CY, 2.6), (5552, 5668, 'L', 11., 13.2, RD, 5.), (1040, 1100, 'L', 9., 11., G, 3.)):
        S = np.linspace(RS(s0), RS(s1), 6); P = [side(s, sd, off) for s in S]
        for (p, n, z), (q, m, y) in zip(P, P[1:]):
            with at(*p, 'show'): truss((*p, z + h), (*q, y + h), .42, 2., STEEL, np.array(c) * .2, tri=True); truss((*p, gz(*p)), (*p, z + h), .4, 2.2, STEEL, np.array(c) * .1, tri=True); lamps_on((*p, z + h - .4), (*q, y + h - .4), c, st, 5., .11, n)
def tube_line(P, color, level=.6, r=.07):
    P = np.asarray(P, float); tube(NEON, P, r, 5, uv=U(color, level))
CAM3 = (109.78, 85.39, 9.53)
def ray3(fx, fy, D):
    """World point seen at picture place fx, fy in race still 580, D metres from the Turn 3 camera (yaw 191.9, pitch -2.2, 11 degrees high)."""
    a, e = math.radians(191.9 - (fx - .5) * 19.5), math.radians(-2.2 + (.5 - fy) * 11); return np.array([CAM3[0] + D * math.sin(a), CAM3[1] - D * math.cos(a), CAM3[2] + D * math.tan(e)])
def turn3():
    """What stands behind the outer fence of Turn 3 in race stills 580 and 618: the big screen, its neighbours and the light strips."""
    m, lo = ray3(.594, .20, 111.), ray3(.594, .37, 111.)[2]; w, h = 14.4, 7.4; n = np.array(CAM3[:2]) - m[:2]; n /= np.hypot(*n); g = gz(*m[:2])
    with at(*m[:2], 'show'):
        pl = plane_at(m[:2], n, lo + h / 2); show(pl, w, h, 'tv_a', glow=2.4)
        for x in (-w * .4, 0, w * .4): q = pl.at(x, 0, -.4); truss((q[0], q[1], g), (q[0], q[1], lo + h + .9), .5, 1.8, STEEL, (.05, .05, .055), tri=True)
        a, b = pl.at(-w / 2 - 1.2, h / 2 + 1., .2), pl.at(w / 2 + 1.2, h / 2 + 1., .2); truss(a, b, .6, 1.5, STEEL, (.12, .12, .12), tri=True); lamps_on(a - (0, 0, .4), b - (0, 0, .4), WH, 1.5, 7., .13, n)
    def strip3(x0, x1, y, c, lv, D, r=.10):
        a, b = ray3(x0, y, D), ray3(x1, y, D)
        with at(*a[:2], 'show'): tube_line([a, b], c, lv, r); lamp(*((a + b) / 2 - (0, 0, 1.)), NEONRGB.get(c, WH), 16, 2.5)
        for q in (a, b): q[2] - gz(*q[:2]) > .3 and not KEEPOUT.buffer(.5).contains(Point(*q[:2])) and tube(TRIM, [(q[0], q[1], gz(*q[:2])), q], .06, 4, STEEL)
    for q in ((-.10, .042, .318, 'lime', 1., 188.), (-.12, .02, .343, 'green', 1., 184.), (.215, .275, .322, 'warm', .6, 119.), (.392, .419, .318, 'white', .6, 119.), (.768, .84, .318, 'blue', 1., 119.), (.77, .80, .300, 'violet', 1., 121.), (.89, .93, .317, 'white', .6, 119.), (.935, 1.12, .302, 'violet', 1., 121.), (.90, .94, .148, 'orange', .36, 128.)): strip3(*q)
    def panel(x0, x1, y0, y1, D, mat, col, glow=None, uv=None):
        a, b, t = ray3(x0, y1, D), ray3(x1, y1, D), ray3(x0, y0, D)[2]
        with at(*a[:2], 'show'): quad(mat, a[:2], b[:2], a[2], t, col, glow, None if uv is None else np.broadcast_to(uv, (4, 2)), both=True)
        return a, b, t
    for x0, x1, y0, D, c in ((.17, .295, .03, 131., (.05, .028, .014)), (.955, 1.13, .0, 131., (.05, .045, .06))):     # the brown tower and the building with the magenta front
        a, b, t = panel(x0, x1, y0, .42, D, TRIM, c, np.array(c) * .5); e = (b - a)[:2] / np.hypot(*(b - a)[:2]); k = np.array([-e[1], e[0]]); k = k if (np.array(CAM3[:2]) - a[:2]) @ k < 0 else -k
        with at(*a[:2], 'show'):
            r = ccw(Polygon([a[:2], b[:2], b[:2] + k * 4, a[:2] + k * 4]), 0.); cap(TRIM, Polygon(r), t, (.03, .03, .03))
            for u, v in ((a[:2], a[:2] + k * 4), (b[:2], b[:2] + k * 4)): quad(TRIM, u, v, gz(*a[:2]), t, c, None, both=True)
    for q in ((.255, .29, .075, .125, 129.5, NEON, (1, 1, 1), None, U('amber', .06)), (.18, .232, .20, .228, 129.5, NEON, (1, 1, 1), None, U('red', .36)), (.178, .242, .25, .286, 129.5, NEON, (1, 1, 1), None, U('white', .36)), (.962, 1.12, .06, .285, 129.5, NEON, (1, 1, 1), None, U('magenta', .11))): panel(*q)
    p = ray3(1.0, .2, 126.); lamp(*p, MG, 160, 6); p = ray3(.2, .22, 126.); lamp(*p, RD, 14, 4)
def start17():
    """Behind the pit entry in the start picture (race still 47, camera 293.39, 8.13, -27.92, yaw -48.61, pitch 1.156, 9.05 degrees high): white lattice truss, Las Vegas sign, red star, tall screen."""
    def ray(px, py, D): a, e = math.radians(-48.61 - (px - 960) * .00838), math.radians(1.156 + (540 - py) * .00838); return np.array([293.39 + D * math.sin(a), 27.92 - D * math.cos(a), 8.13 + D * math.tan(e)])
    def post(q, z, w=.45):
        ok = not KEEPOUT.buffer(.6).contains(Point(*q[:2])); ok and truss((*q[:2], gz(*q[:2])), (*q[:2], z), w, 1.6, STEEL, (.10, .10, .10), tri=True); return ok
    a, b = ray(700, 432, 236.), ray(1190, 432, 236.); n = np.array([293.39, 27.92]) - (a + b)[:2] / 2; n /= np.hypot(*n)
    with at(*a[:2], 'show'):
        truss(a, b, 1.15, 1.5, (.55, .55, .54), (.42, .42, .40)); print('  start truss posts', post(a, a[2] + .5), post(b, b[2] + .5)); [pts(np.array([ray(x, 409, 235.5)]), WH, 5., .14, 4, yaw_of(n)) for x in (785, 1030, 1160)]
    p = ray(1060, 486, 240.); pl = plane_at(p[:2], n, p[2]); w, h = 2.55, 1.05
    out = [(-w, 0), (-w * .55, h * .62), (-w * .2, h * .95), (0, h * 1.05), (w * .2, h * .95), (w * .55, h * .62), (w, 0), (w * .55, -h * .62), (0, -h * .8), (-w * .55, -h * .62)]
    with at(*p[:2], 'show'):
        flat(TRIM, pl, Polygon(out), .3, 0, col=(.42, .24, .13), side=(TRIM, (0, 0), (.2, .12, .07)), glow=(.55, .34, .20)); letters(pl, 'LAS VEGAS', 'futurab', .52, 'black', .06, .05, .32, y=-.26)
        r = np.array(out + out[:1]) * 1.05; cable([pl.at(x, y, .4) for x, y in r], (1., .74, .42), 1.1, .42, .06, 4); post(pl.at(0, 0, -.6), p[2] - .8, .4)
    p = ray(900, 487, 239.); pl = plane_at(p[:2], n, p[2]); t = np.arange(16) * math.pi / 8 + math.pi / 16
    with at(*p[:2], 'show'): R_ = np.where(np.arange(16) % 2, .72, .26); flat(NEON, pl, Polygon(np.c_[np.sin(t - math.pi / 16) * R_, np.cos(t - math.pi / 16) * R_]), .1, .1, U('red', 1.), side=(TRIM, (0, 0), (.2, .02, .01))); post(pl.at(0, 0, -.4), p[2] - .7, .3); lamp(*pl.at(0, 0, 2), RD, 12, 2)
    m, lo, hi = ray(605, 510, 283.), ray(605, 565, 283.)[2], ray(605, 455, 283.)[2]; pl = plane_at(m[:2], n, (lo + hi) / 2)
    with at(*m[:2], 'show'): show(pl, 2.75, hi - lo, 'drive', .15, .4, glow=1.); print('  start screen post', post(pl.at(0, 0, -.6), lo))
def turn4():
    """The Turn 4 club: red-lit deck, two leaning red signs, neon portals, screens (pole lap 14 to 16 s, race cut 500 s)."""
    A = [side(s, 'R', 6.) for s in np.linspace(840, 922, 9)]; B = [side(s, 'R', 15.) for s in np.linspace(840, 922, 9)]; red = np.array(RD)
    for i in range(8):
        (a, n, z), (b, m, y) = A[i], A[i + 1]; (c, _, _), (d, _, _) = B[i], B[i + 1]; g = min(gz(*a), gz(*d))
        with at(*a, 'show'):
            for h, t_ in ((3.4, .35), (7., .35)): f = Polygon([a, b, d, c]); cap(TRIM, f, z + h, (.10, .10, .10), glow=red * .05); cap(TRIM, f, z + h - t_, (.20, .18, .18), down=True, glow=red * (.20 if h < 5 else .12)); quad(TRIM, b, a, z + h - t_, z + h, (.2, .18, .18), red * .2); add(NEON, [[*(b + n * .12), z + h - .22], [*(a + n * .12), z + h - .22], [*(a + n * .12), z + h - .10], [*(b + n * .12), z + h - .10]], [[0, 1, 2], [0, 2, 3]], np.broadcast_to(U('red', .24), (4, 2)), (0, 0, 1))
            quad(TRIM, d, c, g, z + 10.4, (.055, .042, .036), np.array([red * .06, red * .06, red * .01, red * .01])); quad(TRIM, c, d, g, z + 10.4, (.06, .05, .045), red * .01)
            for p in (a, c): beam(TRIM, (*p, g), (*p, z + 10.4), .16, col=STEEL, glow=red * .25)
            truss((*a, z + 10.4), (*b, z + 10.4), .4, 1.6, STEEL, red * .5, tri=True); lamps_on((*a, z + 10.), (*b, z + 10.), RD if i % 3 else WH, 2.6, 1.8, .1, n); lamps_on((*(c + n * .5), z + 6.3), (*(d + n * .5), z + 6.3), WH, 3.9, .22, .05, n); lamp(*((a + d) / 2), z + 5.6, RD, 8, 3); lamp(*((a + b) / 2 + n * 1.5), z + 9, RD, 10, 3)
    # Ellis Island's roadside sign: a red neon panel over a white globe between red bars, on a V-shaped pylon (race still 669)
    p = np.array([77.5, 302.]); q = np.array([46., 251.8]) - p; pl = plane_at(p, q, gz(*p)); zr = 4.4 - gz(*p); r_ = np.array([0, 0])
    with at(*p, 'show'):
        flat(TRIM, pl, Polygon([(-.7, 0), (.7, 0), (2.4, zr + 6.4), (2.4, zr + 11.2), (-2.4, zr + 11.2), (-2.4, zr + 6.4)]), 1., -.5, col=(.07, .08, .04), side=(TRIM, (0, 0), (.05, .06, .03)))
        flat(TRIM, pl, shapely.box(-2.1, zr + 7.2, 2.1, zr + 11.), .05, .5, col=(.12, .01, .012), side=(TRIM, (0, 0), (.1, .01, .01)), glow=red * .35)
        letters(pl, 'Ellis', 'didotb', 1.25, 'red', 1., .12, .6, y=zr + 9.6); letters(pl, 'Island', 'didotb', 1.15, 'red', 1., .12, .6, y=zr + 8.35)
        for k in range(4): flat(NEON, pl, shapely.box(-2., zr + 7.32 + k * .2, 2., zr + 7.40 + k * .2), 0, .62, U('red', .6))
        for k in range(3): [flat(NEON, pl, shapely.box(*((1.05, zr + 5.55 + k * .5, 2.9, zr + 5.78 + k * .5) if e > 0 else (-2.9, zr + 5.55 + k * .5, -1.05, zr + 5.78 + k * .5))), .06, .56, U('red', 1.), side=(TRIM, (0, 0), (.1, .01, .01))) for e in (1, -1)]
        c = pl.at(0, zr + 5.9, .5); a_ = np.linspace(-math.pi / 2, math.pi / 2, 9); lathe('M_Trim', (*c[:2], c[2]), [(max(.02, .82 * math.cos(t_)), .82 * math.sin(t_)) for t_ in a_], 14, (.75, .74, .85), glow=(.34, .32, .42)); lamp(*pl.at(0, zr + 8, 3), RD, 26, 3)
    for s, w, art, z, off in ((856, 9.6, 'turn4', 11.6, 5.2), (880, 9.6, 'turn4', 11.6, 5.2), (906, 7., 'turn4_b', 12.4, 5.4)):
        p, n, zr = side(s, 'R', off); a = math.atan2(n[1], n[0]) + (math.radians(52) if art == 'turn4' else math.radians(35)); q = np.array([math.cos(a), math.sin(a)])
        with at(*p, 'show'): show(Plane((*p, zr + z), (-q[1], q[0], .10 if art == 'turn4' else 0.)), w, 3.0 if art == 'turn4' else 5., art, depth=.35)
    for s in (834, 868, 892, 925, 931):                          # tall frames of orange neon
        p, n, zr = side(s, 'R', 4.6); t = np.array([-n[1], n[0]]); g = gz(*p)
        with at(*p, 'show'): tube_line([(*(p - t * .9), g + .6), (*(p - t * .9), zr + 9.6), (*(p + t * .9), zr + 9.6), (*(p + t * .9), g + .6)], 'orange', 1., .09); tube(TRIM, [(*(p - t * 1.05), g), (*(p - t * 1.05), zr + 9.9)], .06, 4, STEEL); tube(TRIM, [(*(p + t * 1.05), g), (*(p + t * 1.05), zr + 9.9)], .06, 4, STEEL)
def hearts():
    """Neon hearts over the wall before Turn 5 (pole lap 22 to 25 s)."""
    a = np.linspace(0, 2 * math.pi, 30); hx, hy = .062 * 16 * np.sin(a) ** 3, .062 * (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)); g = np.random.default_rng(12)
    for k, s in enumerate(np.linspace(RS(1512), RS(1562), 9)):
        p, n, z = side(s, 'R', g.uniform(6, 13)); pl = plane_at(p, -frame(s)[1] + n * .5, z + g.uniform(10.5, 15.5)); c = ('magenta', 'pink', 'violet', 'magenta', 'pink')[k % 5]; S = g.uniform(.8, 1.35)
        with at(*p, 'show'):
            for q in (1., .72): tube_line(pl.at(hx * S * q, hy * S * q + (1 - q) * -.05), c, 1. if q == 1 else .36, .055)
            b = pl.at(0, -1.0 * S, 0); tube(TRIM, [(b[0], b[1], gz(b[0], b[1])), b], .05, 4, STEEL); lamp(*pl.at(0, 0, 1.5), MG, 12, 2)
def sphere_plaza():
    """Magenta wall right of Turn 9 (pole lap 37 and 38 s), stage and lamps round the Sphere's foot."""
    for s, w in ((2176, 24), (2206, 20)):
        p, n, z = side(s, 'R', 5.); a = plane_at(p, n, z + 6.4)
        with at(*p, 'show'): show(a, w, 7.8 if w > 20 else 6.5, 'mobile', depth=.3, glow=.5); [truss((*q[:2], gz(*q[:2])), (*q[:2], z + 10.6), .45, 1.9, STEEL, np.array(MG) * .3, tri=True) for q in (a.at(-w * .4, 0, -.6), a.at(w * .4, 0, -.6))]; lamps_on(a.at(-w / 2, 4.4, .4), a.at(w / 2, 4.4, .4), MG, 2., 6., .12, n, True)
    p = osm_poly('w976405284'); cx, cy = p.centroid.x, p.centroid.y; zz = gz(cx + 60, cy)
    for i, a in enumerate(np.linspace(0, 2 * math.pi, 73)[:-1]): d = np.array([math.cos(a), math.sin(a)]); pt(cx + 91 * d[0], cy + 91 * d[1], zz + 7.9, MG if i % 3 else VI, 5., .12, 4, None, yaw_of(d))
    for a in np.linspace(.3, 6.0, 9):                          # light towers on the forecourt
        d = np.array([math.cos(a), math.sin(a)]); q = np.array([cx, cy]) + d * 112
        if CORRIDOR.buffer(3.).contains(Point(*q)): continue
        g = gz(*q)
        with at(*q, 'show'): truss((*q, g), (*q, g + 12), .55, 1.6, STEEL, np.array(MG) * .3); lamps_on((*(q - d[::-1] * (1, -1) * 2), g + 12), (*(q + d[::-1] * (1, -1) * 2), g + 12), MG, 1.3, 7., .12, d, True); lamp(*q, g + 10, MG, 60, 3)
def harmon_lines():
    """Thin purple, blue and cyan strips behind the left wall of Harmon Avenue (race cut 435 s, pole lap 85 to 89 s)."""
    for s0, s1, off, h, c, l in ((5418, 5452, 8., 8.4, 'violet', .6), (5446, 5474, 9., 6.2, 'blue', .6), (5480, 5502, 8., 7.6, 'cyan', .6), (5506, 5540, 9.5, 9.2, 'magenta', .36), (5676, 5716, 8., 8.8, 'violet', 1.), (5720, 5786, 21., 13.4, 'violet', .6), (5556, 5660, 8.6, 6.8, 'cyan', .36), (3225, 3262, 'R', 8., 'red', .36)):
        sd = 'L'; off, sd = (22., 'R') if off == 'R' else (off, sd); P = []
        for s in np.linspace(RS(s0), RS(s1), 5): p, n, z = side(s, sd, off); P.append((*p, z + h))
        with at(*P[0][:2], 'show'): tube_line(P, c, l, .10); [tube(TRIM, [(q[0], q[1], gz(*q[:2])), q], .07, 4, STEEL) for q in P[::2]]
    for s, n_ in ((5494, 6),):                                    # cyan screen at the end of the lines
        p, n, z = side(s, 'L', 10.)
        with at(*p, 'show'): flat(NEON, plane_at(p, n, z + 5.), shapely.box(-3, 0, 3, 3.2), 0, .1, U('cyan', .36)); lamp(*(p + n * 3), z + 6, CY, 60, 3)
def cable(P, color, flux, step=.9, r=.05, mode=0): P = np.asarray(P, float); [pts(line_of(a, b, step), color, flux, r, mode) for a, b in zip(P, P[1:])]
def strip():
    """The Boulevard: lights wound into the trees, neon outlines, the light bars of the Cosmopolitan, what stands straight ahead at Turn 14."""
    g = np.random.default_rng(31); tr, bs = btree(); WARM_ = (1., .60, .24)
    # OMNIA: cyan ring with a pink bar (pole lap 67 s)
    p, d, z = side(4092, 'R', 17.); a = np.linspace(0, 2 * math.pi, 41)[:-1]
    with at(*p, 'show'):
        pl = plane_at(p, d - frame(4092)[1] * 1.6, z + 6.6)
        for r_, c, l in ((2.6, 'cyan', 1.), (2.2, 'cyan', .36)): tube(NEON, pl.at(r_ * np.cos(a), r_ * np.sin(a), np.zeros(40)), .13, 5, uv=U(c, l), closed=True)
        tube_line([pl.at(-1.6, .1, 0), pl.at(1.6, .1, 0)], 'pink', 1., .16); q = pl.at(0, -2.6, 0); tube(TRIM, [(q[0], q[1], gz(q[0], q[1])), q], .16, 5, STEEL); lamp(*pl.at(0, 0, 4), CY, 90, 4)
    # tree of violet lines beside the Caesars Palace fountains (pole lap 69 s)
    p, d, z = side(4296, 'R', 17.)
    with at(*p, 'show'):
        pl = plane_at(p, d - frame(4296)[1] * 1.6, z + 4.4)
        for k in range(9): w_ = 2.3 * (1 - k / 9) + .12; tube_line([pl.at(-w_, k * .66, 0), pl.at(w_, k * .66 + .18, 0)], 'violet' if k % 3 else 'white', 1., .07)
        q = pl.at(0, 5.9, -.2); tube(TRIM, [(q[0], q[1], gz(q[0], q[1])), q], .09, 5, STEEL); lamp(*pl.at(0, 2.6, 2), VI, 40, 3)
    # Cosmopolitan: tall blue, violet and white bars in front of the podium (pole lap 76 and 77 s)
    for k, y in enumerate(np.arange(98, -30, -1.55)):
        zz = gz(-792, y); b = zz + g.uniform(8.5, 15); t = min(zz + 25.6, b + g.uniform(4, 15)); c = ('blue', 'violet', 'ice', 'blue', 'violet', 'magenta')[int(g.integers(6))]; q = (-793.2 + g.uniform(-.5, .5), y)
        with at(*q, 'show'): tube(NEON, [(*q, b), (*q, t)], .09, 4, uv=U(c, 1. if c in ('blue', 'violet') else .36)); k % 9 == 4 and lamp(q[0] + 4, y, (b + t) / 2, VI, 60, 4)
    # straight ahead at Turn 14: red bars, pink totem, gold hotel sign, signals
    s0 = 5095; i, t = frame(TS(5060)); c0 = np.array([TX[i], TY[i]]); l = np.array([-t[1], t[0]]); z = float(TZ[i])
    def ahead(d, o): return c0 + t * d + l * o
    for d, o, w, h, art, zb in ((296, 34, 10.5, 22, 'col_magenta', 7.), (346, 46, 12, 17, 'fire', 9.), (352, -30, 11, 18, 'luxe', 9.)):
        p = ahead(d, o)
        if len(tr.query(Point(*p).buffer(4), 'intersects')): print('   moved off a building', art); p = ahead(d, o * .78)
        with at(*p, 'show'): pl = plane_at(p, -t, gz(*p) + zb + h / 2); show(pl, w, h, art); beam(TRIM, (*p, gz(*p)), (*p, gz(*p) + zb), 1.4, col=STEEL)
    p = ahead(385, 25); pl = plane_at(p, -t, gz(*p) + 25)
    with at(*p, 'show'): letters(pl, 'MGM', 'futurab', 5.8, 'gold', 1., .5); letters(pl, 'GRAND', 'futurab', 2.9, 'gold', .6, .5, y=-5.8); beam(TRIM, (*p, gz(*p)), (*p, gz(*p) + 21), 1., col=STEEL)
    p = ahead(384, 23.5); pl = plane_at(p, -t, gz(*p) + 11.5)
    with at(*p, 'show'): show(pl, 6., 9., 'violet', glow=.6)
    # beside the totem, as in race still 364: blue bar, stacked white signs, a curved red and orange sign, white bars over the shop fronts
    p = ahead(295, 27.6)
    with at(*p, 'show'): tube_line([(*p, gz(*p) + 2.), (*p, gz(*p) + 33.)], 'blue', 1., .5); beam(TRIM, (*(p + t * .5), gz(*p)), (*(p + t * .5), gz(*p) + 33.4), .7, col=STEEL)
    p = ahead(294, 43.5); pl = plane_at(p, -t, gz(*p) + 11)
    with at(*p, 'show'):
        for k, (w_, h_, lv) in enumerate(((5.4, 1.5, .6), (4.4, 1.5, .36), (5.4, 1.6, .6), (4.8, 1.4, .36), (6., 3.2, .6))): flat(NEON, pl, shapely.box(-w_ / 2, 9.2 - k * 2.7 - h_, w_ / 2, 9.2 - k * 2.7), .4, .3, U('ice' if k % 2 else 'white', lv), side=(TRIM, (0, 0), (.03, .03, .03)))
        beam(TRIM, (*p, gz(*p)), (*p, gz(*p) + 20), .8, col=STEEL); lamp(*pl.at(0, 0, 4), WH, 120, 5)
    a = np.linspace(-.9, 1., 15); p = ahead(290, 53); pl = plane_at(p, -t, gz(*p) + 18.5)
    with at(*p, 'show'):
        for k, c in enumerate(('red', 'orange', 'red')): tube_line(pl.at(a * 5.4, 2.2 - 2.4 * (a + .2) ** 2 - k * .55, 0 * a), c, 1., .16)
        [beam(TRIM, (*pl.at(x, 0, -.5)[:2], gz(*p)), (*pl.at(x, 0, -.5)[:2], gz(*p) + 18.5), .3, col=STEEL) for x in (-3, 3)]; lamp(*pl.at(0, 0, 3), RD, 80, 4)
    for k, o in enumerate(np.arange(37.5, 60, 1.7)):
        p = ahead(288, o); zz = gz(*p)
        with at(*p, 'show'): tube(NEON, [(*p, zz + 1.2), (*p, zz + g.uniform(6.5, 9.5))], .17, 5, uv=U(('white', 'pink', 'white', 'violet', 'warm')[int(g.integers(5))], .6)); k % 4 == 1 and lamp(*(p - t * 3), zz + 5, (1., .8, .95), 90, 4)
    p = ahead(292, -33); pl = plane_at(p, -t, gz(*p) + 16)
    if not len(tr.query(Point(*p).buffer(3), 'intersects')):
        with at(*p, 'show'): show(pl, 7., 6., 'violet', glow=.8); beam(TRIM, (*p, gz(*p)), (*p, gz(*p) + 13), .8, col=STEEL)
    for o in np.linspace(-13, 6, 7): p = ahead(300, o); pt(*p, gz(*p) + 6.4, (1., .02, .01), .55, .13, 6, None, yaw_of(-t))
    for d in (300, 360, 430, 560):
        for o in np.linspace(-14, 14, 8): p = ahead(d + g.uniform(-6, 6), o); pt(*p, gz(*p) + .8, (1., .01, .01), .10, .06, 6, None, yaw_of(-t))
    p = ahead(290, -27)
    with at(*p, 'show'):
        for k in range(5): q = p + l * (k - 2) * 1.5; tube_line([(*q, gz(*p) + 4.6), (*q, gz(*p) + 19)], 'red', 1., .12)
    # neon outlines over the shop fronts on both sides (race cut 85 s and 230 s, pole lap 66 to 72 s)
    for s0, s1, sd, h, c, lv in ((3905, 3950, 'L', 11., 'violet', .6), (3965, 4010, 'L', 12., 'green', .6), (4030, 4068, 'L', 10.5, 'ice', .36), (4180, 4226, 'L', 12., 'red', 1.), (4236, 4282, 'L', 10.6, 'orange', .6), (4300, 4350, 'L', 12.5, 'magenta', .6), (4368, 4410, 'L', 10.5, 'red', .6), (4660, 4700, 'L', 11., 'pink', .6), (4770, 4822, 'L', 12., 'red', .6), (4840, 4880, 'L', 10.5, 'violet', .6)):
        s0, s1 = RS(s0), RS(s1)
        P = []; F = unary_union([bs[k] for k in tr.query(LineString([side(s, sd, 0)[0] for s in (s0, (s0 + s1) / 2, s1)]).buffer(60), 'intersects')]).difference(CORRIDOR.buffer(1.))
        for s in np.linspace(s0, s1, 9):
            p, d, z = side(s, sd, .5); e = LineString([p, p - d * 55]).intersection(F.boundary)
            if e.is_empty: continue
            v = [np.array(x) for h_ in (e.geoms if hasattr(e, 'geoms') else [e]) for x in h_.coords]; q = min(v, key=lambda x: np.hypot(*(x - p))); P.append((*(q + d * 1.1), z + h))
        P = [a for a, b in zip(P, P[1:] + P[-1:]) if a is b or np.hypot(a[0] - b[0], a[1] - b[1]) < 14]
        if len(P) > 2:
            with at(*P[0][:2], 'show'): tube_line(P, c, lv, .09); tube_line([(x, y, z_ + .8) for x, y, z_ in P], c, .36, .05)
            cable([(x, y, z_ + 1.6) for x, y, z_ in P], WH if c in ('red', 'magenta') else WARM_, .35, 1.1, .05, 5)
def tree_lights():
    """Small lights wound round trunks and crowns of the trees that stand beside the Boulevard; runs after fabric.plant()."""
    g = np.random.default_rng(31); W = (1., .60, .24); R_ = ((2700, 3060, W, .6), (3280, 3800, W, .85), (3860, 4090, (1., .25, .75), .5), (4280, 4730, (1., .86, .62), .7), (4740, 4920, W, .5), (5000, 5110, (1., .3, .8), .6)); m = 0
    for _, name, _, T_, _ in INST:
        if not (name.startswith('trees_') and name.endswith('_near')): continue
        top = dict(date=9.6, fan=16.2, leafy=4.2)[name.split('_')[1]]; d, _, w, _ = track(T_[:, 0], T_[:, 1]); s = TREE.query(T_[:, :2])[1] * STEP
        for k in np.flatnonzero(d - w < 48):
            r = next((q for q in R_ if q[0] < s[k] < q[1]), None)
            if r is None or g.random() > r[3]: continue
            x, y, z, _, sc = T_[k]; H = top * sc; n = 9; h = np.linspace(.8, H * .92, n); a = np.arange(n) * 2.4; pts(np.c_[x + .32 * np.cos(a), y + .32 * np.sin(a), z + h], r[2], .035, .02, 0); n = 13; v = g.normal(size=(n, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; pts(np.array([x, y, z + H]) + v * (2.1, 2.1, .9), r[2], .035, .02, 3, phase=g.random(n)); m += 1
    print('  trees with small lights', m)
ALL = [stands, screens, masts, turn3, start17, turn4, hearts, sphere_plaza, harmon_lines, strip]
