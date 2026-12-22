"""Vehicles and machines behind the track walls. tools/bl trackside.py -> build/trackside_main.glb, build/track_staff.json, build/trackside_places.json
Places: 'scaled' = read from the 2026 pole-lap onboard (data/geo/trackside.json, +-4 m), 'measured' = from the race film with +-5 m, 'estimated' = put where an opening or service road makes sense.
Every object is tested against the published circuit and city geometry, the track, the pit lane, the TV camera lenses and the objects already placed."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vehicles import *
from kit import *
material('M_PadFlat'); material('M_TrackArt', map=f'{B}/art3.png'); material('M_PadShadow', map=f'{B}/shadow.png', alpha='BLEND', shadow=True)
X, Y, Z = (np.array(TR[k]) for k in 'xyz'); LX, LZ = np.array(TR['leftX']), np.array(TR['leftZ']); WL, WR = np.array(TR['wallLeft']), np.array(TR['wallRight']); LEN, ST, N = TR['length'], TR['step'], TR['count']
_n = f'{ROOT}/data/geo/pending/track_t17.json'   # walls that will change soon: stand behind whichever is further out, so that one file fits before and after
if os.path.exists(_n): _n = json.load(open(_n)); WL, WR = np.maximum(WL, _n['wallLeft']), np.maximum(WR, _n['wallRight'])
PX, PZ = np.array(TR['pit']['x']), np.array(TR['pit']['z']); GEO = json.load(open(f'{ROOT}/data/geo/trackside.json')); CAMS = json.load(open(f'{HERE}/cameras_keep_clear.json'))
R_ = np.fromfile(f'{B}/around.bin', np.float32).reshape(-1, 3); BL = np.stack([R_[:, 0], -R_[:, 2], R_[:, 1]], 1); TREE = BVHTree.FromPolygons([Vector(p) for p in BL.astype(float)], [(i, i + 1, i + 2) for i in range(0, len(BL), 3)])
def at(s, side, off):
    """World point, height of the road, unit vectors along the lap and towards the track; off = metres behind the wall face."""
    f = (s % LEN) / ST; i = int(f) % N; j = (i + 1) % N; t = f - int(f); m = lambda a: a[i] * (1 - t) + a[j] * t; k = 1 if side == 'L' else -1; n = np.array([m(LX), m(LZ)]); n /= np.hypot(*n); w = m(WL if side == 'L' else WR)
    return np.array([m(X), m(Z)]) + n * k * (w + off), m(Y), np.array([X[j] - X[i], Z[j] - Z[i]]) / np.hypot(X[j] - X[i], Z[j] - Z[i]), -n * k
def ground(x, z, y):
    h = TREE.ray_cast(Vector((x, -z, y + 2.4)), Vector((0, 0, -1)), 9.); return None if h[0] is None or h[1][2] < .5 and h[1][2] > -.5 else h[0][2]
def beyond(x, z):
    """Metres behind the nearest track wall (negative = on the track side) and the distance to the pit lane."""
    d2 = (X - x) ** 2 + (Z - z) ** 2; b = 99.
    for i in np.argsort(d2)[:6]: d = (x - X[i]) * LX[i] + (z - Z[i]) * LZ[i]; b = min(b, d - WL[i] if d > 0 else -d - WR[i])
    return b, math.sqrt(((PX - x) ** 2 + (PZ - z) ** 2).min())
PLACED, LOG, STAFFZ = [], [], []; ZN = []
for f_ in ('data/crowd_zones',):   # places where the crowd module puts spectators
    p_ = f'{ROOT}/public/{f_}.json'
    if os.path.exists(p_): ZN += [np.array(q['polygon'])[:, [0, 2]] for q in json.load(open(p_))['zones'] if q.get('polygon')]
_z = json.load(open(f'{ROOT}/public/data/crowd_zones.json'))['zones']; ROWS = np.array([[r['a'][0], r['a'][2], r['b'][0], r['b'][2]] for q in _z for r in q.get('rows', ())]); PTS = np.array([[p[0], p[2]] for q in _z for p in q.get('points', ())])
ZB = [(q.min(0) - .8, q.max(0) + .8) for q in ZN]
def crowded(x, z, pts=True, room=1.0):
    if pts and len(PTS) and np.hypot(PTS[:, 0] - x, PTS[:, 1] - z).min() < .7: return True
    if len(ROWS):
        a, e = ROWS[:, :2], ROWS[:, 2:] - ROWS[:, :2]; t_ = np.clip(((x - a[:, 0]) * e[:, 0] + (z - a[:, 1]) * e[:, 1]) / np.maximum((e ** 2).sum(1), 1e-9), 0, 1)
        if np.hypot(a[:, 0] + e[:, 0] * t_ - x, a[:, 1] + e[:, 1] * t_ - z).min() < room: return True
    for q, (lo, hi) in zip(ZN, ZB):
        if lo[0] < x < hi[0] and lo[1] < z < hi[1]:
            r = np.roll(q, -1, 0); c_ = ((q[:, 1] > z) != (r[:, 1] > z)); ins = np.count_nonzero(c_ & (x < (r[:, 0] - q[:, 0]) * (z - q[:, 1]) / np.where(r[:, 1] == q[:, 1], 1e-9, r[:, 1] - q[:, 1]) + q[:, 0])) % 2
            e = r - q; t_ = np.clip(((x - q[:, 0]) * e[:, 0] + (z - q[:, 1]) * e[:, 1]) / np.maximum((e ** 2).sum(1), 1e-9), 0, 1)
            if ins or np.hypot(q[:, 0] + e[:, 0] * t_ - x, q[:, 1] + e[:, 1] * t_ - z).min() < .6: return True
    return False
def free(c, f, o, y, h=2.4, m=.12, lens=True, room=1.0):
    x0, x1, y0, y1 = min(q[0] for q in o.foot), max(q[1] for q in o.foot), min(q[2] for q in o.foot), max(q[3] for q in o.foot); r = np.array([-f[1], f[0]]); P = lambda a, b: c + r * a + f * b   # world (x, z): right of the forward axis
    for a in (x0, 0, x1):
        for b in (y0, 0, y1):
            q = P(a, b); w, p = beyond(*q)
            if w < .35 or p < 5.2: return 'track'
            if crowded(*q, True, room): return 'crowd'
    rad = math.hypot(x1 - x0, y1 - y0) / 2
    if -791 < c[0] < -744 and 76 < c[1] < 267: return 'lens'                      # the closed Strip that the Turn 14 camera looks along
    if lens and any(math.hypot(c[0] - q[1], c[1] - q[2]) < 3.2 + rad * .8 for q in CAMS): return 'lens'
    if any(math.hypot(*(c - q)) < rad + rr for q, rr in PLACED if math.hypot(*(c - q)) < rad + rr and (rad + rr) - math.hypot(*(c - q)) > .35 * min(rad, rr)): return 'other'
    hs = [ground(*P(a, b), y) for a in (x0, x1) for b in (y0, 0, y1)]
    if any(v is None for v in hs) or max(hs) - min(hs) > .45: return 'ground'
    g = float(np.mean(hs))
    for z in (.55, 1.1, 1.7, h):
        for a in np.linspace(x0 - m, x1 + m, 4):
            p, q = P(a, y0 - m), P(a, y1 + m); v = Vector((q[0] - p[0], -(q[1] - p[1]), 0))
            if TREE.ray_cast(Vector((p[0], -p[1], g + z)), v.normalized(), v.length)[0] is not None: return 'solid'
        for b in np.linspace(y0 - m, y1 + m, 6):
            p, q = P(x0 - m, b), P(x1 + m, b); v = Vector((q[0] - p[0], -(q[1] - p[1]), 0))
            if TREE.ray_cast(Vector((p[0], -p[1], g + z)), v.normalized(), v.length)[0] is not None: return 'solid'
    return g
def lightat(d, tr):
    """Light behind the wall: falls with the distance from the lamps, comes from the track side and from above."""
    e = 1.45 / (1 + (max(d, 0) / 7.5) ** 2) + .085; t = np.array([tr[0], -tr[1]])
    def f(n): k = float(n[0] * t[0] + n[1] * t[1]); up = n[2]; return e * ((max(up, 0) ** 2) * 1.0 + (max(-up, 0) ** 2) * .12 + (1 - up * up) * (.47 + .34 * k)) * np.array([.98, 1., 1.02])
    return f
def place(o, s, side, off, head='along', how='estimated', turn=0., slide=(0, 2, -2, 4, -4, 7, -7, 11, -11), more=(0, .8, 1.8, 3.2, 5.), h=2.4, name=None, crew=None, tint=None):
    """off = clear distance between wall face and object."""
    y0, y1, xw = min(q[2] for q in o.foot), max(q[3] for q in o.foot), max(q[1] for q in o.foot); why = {}; tall = max(float(P[:, 2].max()) for P, *_ in o.f)
    if how == 'estimated' and tall > 1.5 and len(slide) > 5: slide = (*slide, 16, -16, 22, -22, 29, -29)
    for ds in slide:
        for dg in more:
            c0, y, al, tr = at(s + ds, side, 0); f = dict(along=al, rev=-al, to=tr, away=-tr)[head]; a = turn; f = np.array([f[0] * math.cos(a) - f[1] * math.sin(a), f[0] * math.sin(a) + f[1] * math.cos(a)]); half = abs(f @ tr) * (y1 if f @ tr > 0 else -y0) + abs(f @ al) * xw; c = c0 - tr * (off + dg + half); g = free(c, f, o, y, h, room=6.5 if how == 'estimated' and tall > 1.5 else 1.0)
            if isinstance(g, str): why[g] = why.get(g, 0) + 1; continue
            d = beyond(*c)[0]; PLACED.append((c, math.hypot(y1 - y0, 2 * xw) / 2))
            with chunk(f'main/r{int((s % LEN) // 620)}'): stamp(o, (c[0], -c[1], g + .02), math.atan2(f[0], -f[1]), lightat(d, tr), tint, shadow=.72, base=.03)
            LOG.append(dict(what=name or o.name, s=round(float(s + ds), 1), side=side, behind=round(float(d), 1), x=round(float(c[0]), 1), y=round(float(g), 2), z=round(float(c[1]), 1), how=how))
            r = np.array([-f[1], f[0]]); [person(c + r * a + f * b, y, tr if look is None else r * look[0] + f * look[1], role, pose, d) for a, b, role, pose, look in crew or ()]; return c, f, r, g, tr, al
    print('no room', name or o.name, s, side, why); return None
def person(p, y, look, role, pose, d):
    w, q = beyond(*p); g = ground(p[0], p[1], y)
    if g is None or w < .7 or q < 4 or any(math.hypot(p[0] - k[1], p[1] - k[2]) < 2.2 for k in CAMS): return
    if TREE.ray_cast(Vector((p[0] - .35, -p[1], g + 1.)), Vector((1, 0, 0)), .7)[0] is not None or TREE.ray_cast(Vector((p[0], -p[1] - .35, g + 1.)), Vector((0, 1, 0)), .7)[0] is not None: return
    STAFFZ.append((role, pose, round(.9 / (1 + (max(w, 0) / 7.5) ** 2), 2), [round(float(p[0]), 2), round(float(g), 2), round(float(p[1]), 2), round(math.atan2(look[0], look[1]), 3)]))
M2 = ((1.75, 1.2, 'marshal', 'stand', None), (2.3, -.3, 'marshal', 'stand', None)); M1 = ((1.6, .5, 'marshal', 'stand', None),)

# ---- telehandlers with a raised boom: seen on the pole lap, in the race and in qualifying
CR = [(c['s'], c['side'], 'scaled') for c in GEO['cranes']] + [(5250, 'L', 'measured'), (5243, 'R', 'measured'), (2242, 'R', 'measured')]
for i, (s, sd, how) in enumerate(CR): place(telehandler((.62, .72, .52)[i % 3], (1.6, 1.1, 2.0)[i % 3]), s, sd, 1.9, 'to', how, (.35, -.3, .15)[i % 3], crew=M2, name='telehandler', more=(0, .8, 2., 4., 7., 10.))
# ---- seen vehicles
place(boxtruck(9.0), 416, 'R', 2.6, 'along', 'scaled', name='white truck'); place(boxtruck(7.6, hood=False), 676, 'R', 2.4, 'along', 'scaled', name='white truck'); place(pickup('safety'), 6104, 'R', 2.4, 'along', 'scaled', name='pick-up', crew=M1); place(van(), 5476, 'L', 2.2, 'along', 'scaled', name='van')
place(pickup('safety'), 2244, 'R', 10., 'rev', 'measured', .3, name='pick-up'); place(boxtruck(8.4), 2249, 'R', 8.9, 'to', 'measured', .5, name='white truck'); place(boxtruck(9.0, 'black', False), 2240, 'R', 17., 'along', 'measured', .1, name='black truck'); place(pickup('safety'), 3218, 'R', 3., 'along', 'measured', name='pick-up'); place(van(), 3262, 'L', 4., 'along', 'measured', name='van')
# ---- emergency cover: ambulance, fire engine, medical car, recovery trucks (estimated, at openings)
for s, sd in ((948, 'R'), (1955, 'R'), (2982, 'L'), (4098, 'R'), (5014, 'R'), (5803, 'R')): place(ambulance(), s, sd, 2.2, 'along', crew=((1.7, 1.6, 'official', 'stand', None), (1.8, .5, 'official', 'stand', None)), name='ambulance')
for s, sd in ((1381, 'R'), (3064, 'R'), (4675, 'R'), (5862, 'R')): place(fireengine(), s, sd, 2.4, 'along', crew=((1.8, 3.2, 'marshal', 'stand', None), (1.9, 2.2, 'marshal', 'lean', None)), name='fire engine')
for s, sd in ((855, 'R'), (2008, 'L'), (2906, 'R'), (3943, 'R'), (4961, 'L'), (5624, 'L')): place(rollback(), s, sd, 2.2, 'along', crew=M1, name='recovery truck')
# ---- service vehicles at the other openings
K = [lambda: (pickup('marshal'), 'pick-up'), lambda: (cart('utility'), 'utility cart'), lambda: (suv('black'), 'suv'), lambda: (cart('golf'), 'golf cart'), lambda: (pickup('safety'), 'pick-up'), lambda: (cart('utility'), 'utility cart'), lambda: (van('black'), 'van'), lambda: (suv('white', True), 'police car')]
for i, q in enumerate(GEO['openings']):
    o, n = K[i % len(K)](); place(o, q['s'] + 5, q['side'], 2.0, 'along' if i % 3 else 'rev', name=n, crew=M1 if i % 2 else None); c = at(q['s'], q['side'], 1.0)
    place(bigextinguisher(), q['s'] - 3.0, q['side'], .7, 'to', name='extinguisher', slide=(0, 1, -1, 2)); i % 2 or place(cone(), q['s'] - 4.2, q['side'], 1.4, name='cone', slide=(0, 1)); i % 3 == 0 and [place(waterbarrier(k % 2), q['s'] - 7 - 2.05 * k, q['side'], 1.9, 'to', name='water barrier', slide=(0,)) for k in range(3)]
# ---- power and light in the dark stretches behind the walls, with crates, cable drums and tents
for i, (s, sd) in enumerate(((620, 'R'), (1080, 'R'), (1480, 'L'), (1690, 'R'), (2110, 'L'), (2560, 'L'), (2850, 'R'), (3330, 'L'), (3560, 'R'), (3840, 'L'), (4200, 'R'), (4560, 'L'), (4800, 'R'), (5120, 'L'), (5400, 'R'), (5700, 'R'), (5980, 'R'))):
    place(generator(i % 3 == 0), s, sd, 3.2, 'along', name='generator'); i % 2 or place(lighttower(), s + 7, sd, 4.0, 'away', name='light tower', h=2.2); place(drum(.55 if i % 2 else .42), s - 4, sd, 2.6, 'along', name='cable drum', turn=.4); place(drum(.42, .5, (30, 34, 40)), s - 5.4, sd, 2.4, 'to', name='cable drum'); place(pallet(i), s - 7, sd, 2.4, 'along', name='pallet', turn=.2); i % 3 == 1 and place(tent(((18, 19, 21), (20, 60, 140), (230, 230, 228))[i % 3]), s + 13, sd, 3.0, 'to', name='tent', crew=((0, .4, 'marshal', 'stand', None), (.8, -.2, 'official', 'stand', None)))
    i % 4 == 2 and place(toilet(), s + 10, sd, 4.0, 'to', name='toilet'); i % 5 == 3 and [place(block(), s + 18 + 3.1 * k, sd, 2.2, 'to', name='concrete block', slide=(0,)) for k in range(3)]
# ---- TV compounds: cases and drums behind the known camera places, a jib at three corners
for i, c in enumerate(GEO['cameras']):
    if c['side'] and c.get('behind', 0) < 30: b = max(c['behind'], 0) + 4.2; place(flightcase(), c['s'] + 3.2, c['side'], b, 'to', name='camera case', slide=(0, 2, -7), turn=.3); place(flightcase(.8, .6, .9), c['s'] + 4.6, c['side'], b + .3, 'to', name='camera case', slide=(0, 2, -7)); place(drum(.36, .4, (24, 26, 30)), c['s'] + 1.4, c['side'], b, name='cable drum', slide=(0, 3, -6), turn=.7); i % 3 == 0 and place(tent((20, 21, 24), walls=2), c['s'] - 7, c['side'], b + .5, 'to', name='tent')
for s, sd in ((1720, 'L'), (3367, 'L'), (4422, 'L')): place(jib(), s, sd, 3.6, 'to', name='TV crane', turn=.6, crew=((0, -2.3, 'camera', 'operate', None),))
# ---- medical car near the pit exit, scooters of marshals and team people at the openings (estimated)
place(medical(), 322, 'L', 1.6, 'along', name='medical car', crew=((1.6, .6, 'driver', 'stand', None), (1.7, -.6, 'official', 'stand', None)))
for i, (s, sd) in enumerate(((330, 'L'), (333, 'L'), (640, 'R'), (1385, 'R'), (1730, 'L'), (2070, 'L'), (2915, 'R'), (3372, 'L'), (4430, 'L'), (5130, 'R'), (5305, 'R'), (5868, 'R'))): place(scooter() if i % 3 else scooter((150, 20, 28)), s, sd, 1.4, 'to', name='scooter', turn=.35)
print(len(LOG), 'objects', {k: sum(q['what'] == k for q in LOG) for k in sorted({q['what'] for q in LOG})}); by = {}
for r, p, l, q in STAFFZ: by.setdefault((r, p, l), []).append(q)
json.dump([dict(id=f'track-{r}-{i}', kind='photographer' if r == 'camera' else 'marshal', role=r, pose=p, light=l, points=q, **(dict(gear='none') if r == 'camera' else {})) for i, ((r, p, l), q) in enumerate(by.items())], open(f'{B}/track_staff.json', 'w')); json.dump(LOG, open(f'{B}/trackside_places.json', 'w'), indent=0)
print(len(STAFFZ), 'people'); write_glb(f'{B}/trackside_main.glb', 'main', flat=True)
