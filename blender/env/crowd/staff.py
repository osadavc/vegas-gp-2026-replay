"""Places of the people who work beside the track: public/models/env/crowd_staff.json. Run: python3 blender/env/crowd/staff.py (STAFF_TRACK / STAFF_OUT: another track file, another target)
Marshal groups and fence openings come from data/geo/trackside.json (circuit agent; read from the 2026 pole-lap onboard, s within about 4 m).
Everything else is estimated from 2026 race frames (tsn_extended 72, 372, 405, 430, 758): who stands at an opening, how far behind the wall, how many.
Same zone format as crowd_zones.json, plus role, pose, s, flags. World metres, Y up, yaw 0 = +Z.
"""
import json, math, os, sys, random
root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')); sys.path.insert(0, os.path.join(root, 'blender/env/paddock'))
T = json.load(open(os.environ.get('STAFF_TRACK') or f'{root}/public/data/track.json')); G = json.load(open(f'{root}/data/geo/trackside.json')); C = json.load(open(f'{root}/public/data/crowd_zones.json'))['zones']; N, L = T['count'], T['length']
rnd = random.Random(26)
# Lenses of the TV director (engine agent): nobody stands within 3 m of one or in a line of sight from it to the road (100 m either way).
DRAWN = json.load(open(f'{root}/data/geo/walls_drawn.json'))['points']   # the modelled wall stands further out here than the data says
def extra(s, side): return max([q['extra'] for q in DRAWN if q['side'] == side and abs((q['s'] - s + L / 2) % L - L / 2) < 4], default=0)
def at(s):
    f = (s % L) / L * N; i = int(f) % N; j = (i + 1) % N; u = f - int(f); return {k: T[k][i] + (T[k][j] - T[k][i]) * u for k in ('x', 'y', 'z', 'leftX', 'leftZ', 'wallLeft', 'wallRight')}
def place(s, side, behind, turn=0.0, out=False):
    """A spot `behind` metres past the wall on the driver's left (+1) or right (-1), looking at the track (or away from it)."""
    p = at(s); d = side * ((p['wallLeft'] if side > 0 else p['wallRight']) + extra(s, 'L' if side > 0 else 'R') + behind); yaw = math.atan2(-side * p['leftX'], -side * p['leftZ']) + (math.pi if out else 0) + turn
    return [round(p['x'] + p['leftX'] * d, 3), round(p['y'], 3), round(p['z'] + p['leftZ'] * d, 3), round(math.atan2(math.sin(yaw), math.cos(yaw)), 4)]
def lenses():
    """Reads the TV director's own list, so a camera that moves takes its free space with it."""
    import re; out = [(319.034, 15.475, -68.46)]
    for m in re.finditer(r"\{ name: '[^']*', s: ([\d.]+), (.*)\}", open(f'{root}/src/engine/camera/places.ts').read()):
        rest = m[2]; fixed = re.findall(r'(?:at|solved): \[([^\]]*)\]', rest)
        for f in fixed: out.append(tuple(float(v) for v in f.split(',')))
        side = re.search(r"side: '([LR])'", rest); h = re.search(r'\bh: ([\d.]+)', rest)
        if side and not fixed: q = at(float(m[1])); d = min(20, q['wallLeft'] - .3) if side[1] == 'L' else -min(20, q['wallRight'] - .3); out.append((round(q['x'] + q['leftX'] * d, 2), round(q['y'] + float(h[1]) if h else 1.7, 2), round(q['z'] + q['leftZ'] * d, 2)))
    assert len(out) > 20, 'the camera list has another format now'; return out
LENS = lenses()
def sights(lens):
    i = min(range(N), key=lambda i: (T['x'][i] - lens[0]) ** 2 + (T['z'][i] - lens[2]) ** 2); return lens, [(T['x'][j % N], T['y'][j % N] + .5, T['z'][j % N]) for j in range(i - 50, i + 51, 2)]
SIGHT = [sights(q) for q in LENS]
SEATS = [((r['a'][0] + (r['b'][0] - r['a'][0]) * k / 8), (r['a'][2] + (r['b'][2] - r['a'][2]) * k / 8)) for z in C for r in z.get('rows') or [] for k in range(9)]; GRID = {}
for x, z in SEATS: GRID.setdefault((int(x // 6), int(z // 6)), []).append((x, z))
used = []
def free(q, own=.55):
    x, y, z, _ = q; p = None
    for (lx, ly, lz), aims in SIGHT:
        d = math.hypot(x - lx, z - lz)
        if d < 3: return False
        if d > 60: continue
        for ax, ay, az in aims:
            n = math.hypot(ax - lx, az - lz); k = ((x - lx) * (ax - lx) + (z - lz) * (az - lz)) / (n * n)
            if 0 < k < 1 and abs((x - lx) * (az - lz) - (z - lz) * (ax - lx)) / n < 1.2 and ly + (ay - ly) * k < y + 2.3: return False
    if -778 < x < -745 and 85 < z < 265: return False   # open road at Turn 14
    if any((x - a) ** 2 + (z - b) ** 2 < own * own for a, b in used): return False
    i, j = int(x // 6), int(z // 6)
    return not any((x - a) ** 2 + (z - b) ** 2 < 4 for di in (-1, 0, 1) for dj in (-1, 0, 1) for a, b in GRID.get((i + di, j + dj), []))
# What the scenery has at these places, tested in the finished scene: [x, z, height of the ground, 1 = something stands here].
GROUND = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'staff_ground.json'))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'staff_ground.json')) else []
CELLS = {}
for g in GROUND: CELLS.setdefault((round(g[0]), round(g[1])), []).append(g)
def around(x, z, r): return [g for di in (-1, 0, 1) for dj in (-1, 0, 1) for g in CELLS.get((round(x) + di, round(z) + dj), []) if (g[0] - x) ** 2 + (g[1] - z) ** 2 < r * r]
def settle(q):
    """Steps sideways along the wall when something is in the way, and puts the feet on the ground."""
    for d in (0, .9, -.9, 1.7, -1.7, 2.6, -2.6):
        x, z = q[0] + math.cos(q[3]) * d, q[2] - math.sin(q[3]) * d
        if any(g[3] for g in around(x, z, .45)): continue
        near = sorted((g for g in around(x, z, .9) if g[2] is not None), key=lambda g: (g[0] - x) ** 2 + (g[1] - z) ** 2); return [round(x, 3), near[0][2] if near and abs(near[0][2] - q[1]) < .4 else q[1], round(z, 3), q[3]]
    return None
Z = []
def zone(id_, kind, role, s, side, pts, seen=False, **k):
    pts = [q for q in map(settle, pts) if q and (seen or free(q))]   # seen: a race frame shows people exactly here
    [used.append((q[0], q[2])) for q in pts]
    if pts: Z.append(dict(id=id_, kind=kind, role=role, s=round(s, 1), side='L' if side > 0 else 'R', points=pts, **k))
    return pts
S = lambda q: 1 if q['side'] == 'L' else -1
# The pit lane side of the main straight belongs to the paddock agent.
pit = lambda s, side: side > 0 and (s > L - 150 or s < 440)
groups = [(m['s'], S(m), m['n'], 'read') for m in G['marshals'] if not pit(m['s'], S(m))]
groups += [(5290, -1, 3, 'race frame 845'), (5640, 1, 3, 'race frame 648'), (6050, -1, 3, 'race frame 327'), (6150, -1, 2, 'race frame 479'), (1700, -1, 3, 'race frame 507'), (1850, -1, 2, 'race frame 507')]   # behind the wall gaps
for side in (1, -1):   # posts the onboard could not show: never more than 230 m without anybody (estimated)
    have = sorted(g[0] for g in groups if g[1] == side); have = have + [have[0] + L]
    for a, b in zip(have, have[1:]):
        n = int((b - a) / 230)
        for k in range(n): s = (a + (b - a) * (k + 1) / (n + 1)) % L; pit(s, side) or groups.append((s, side, 2, 'estimated'))
last = {1: -1e9, -1: -1e9}
for i, (s, side, n, how) in enumerate(sorted(groups)):
    n = max(2, n) + (rnd.random() < .35); flags = s - last[side] > 110
    if flags: last[side] = s
    pts = [place(s + (k - (n - 1) / 2) * rnd.uniform(.75, 1.15), side, rnd.uniform(.85, 1.25) + .55 * (k % 2), rnd.uniform(-.45, .45)) for k in range(n)]; zone(f'marshals-{i}', 'marshal', 'marshal', s, side, pts, flags=flags, source=how)
# Race frame 372: a dense row of people behind the wall in front of Perez's stopped car, Turn 15 end of the MSC wall. Wall line from the circuit agent, who scaled the board to 1.2 m.
CROWDED = [('marshal', .0, .8), ('photographer', .7, .75), ('marshal', 1.45, .8), ('marshal', 2.2, .95), ('camera', 3.3, 1.3), ('photographer', 4.6, .7), ('photographer', 5.35, .75), ('photographer', 6.1, .9), ('photographer', 6.75, .7), ('recovery', 7.5, .8), ('marshal', 8.2, .85), ('photographer', 1.1, 1.5), ('official', 2.6, 1.6), ('photographer', 5.8, 1.6), ('security', 7.1, 1.7)]
WALL, CAR = [(-740.4, 139.1), (-737.8, 135.0), (-735.1, 133.0), (-732.1, 132.4), (-727.6, 133.0), (-724.0, 134.7)], (-736.1, 130.5)   # his car: race-data agent, fitted to his own camera, +-2 m
def behind_wall(along, gap):
    """A spot `along` metres down the wall line and `gap` metres behind it, looking at the car."""
    for (ax, az), (bx, bz) in zip(WALL, WALL[1:]):
        n = math.hypot(bx - ax, bz - az)
        if along <= n:
            dx, dz = (bx - ax) / n, (bz - az) / n; x, z = ax + dx * along, az + dz * along; k = 1 if (-dz * (x - CAR[0]) + dx * (z - CAR[1])) > 0 else -1; x -= k * dz * gap; z += k * dx * gap; return [round(x, 3), 16.1, round(z, 3), round(math.atan2(CAR[0] - x, CAR[1] - z), 4)]
        along -= n
for i, (role, along, gap) in enumerate(CROWDED): zone(f'perez-{i}', 'photographer' if role in ('photographer', 'camera') else 'marshal', role, 5247, -1, [behind_wall(5.4 + along, gap)], **(dict(gear='tripod') if role == 'camera' else {}), source='race frame 372', seen=True)
corners = [c['s'] for c in T['corners']]
near = lambda s: min(min(abs(s - c), L - abs(s - c)) for c in corners)
for i, o in enumerate(sorted(G['openings'], key=lambda o: o['s'])):
    s, side = o['s'], S(o)
    if pit(s, side): continue
    n = rnd.choice((2, 3, 4) if near(s) < 130 else (0, 1, 1, 2)); zone(f'photo-{i}', 'photographer', 'photographer', s, side, [place(s + (k - (n - 1) / 2) * rnd.uniform(.62, .85), side, .62 + .5 * (k % 3 == 2), rnd.uniform(-.25, .25)) for k in range(n)])
    if near(s) < 160 and i % 2 == 0: zone(f'tv-{i}', 'photographer', 'camera', s, side, [place(s + 2.6, side, 1.35)], gear='tripod')
    if i % 4 == 1: zone(f'med-{i}', 'marshal', 'medical', s, side, [place(s - 3.2 - k * .8, side, 1.9 + .3 * k, rnd.uniform(-.5, .5)) for k in range(2)])
for i, c in enumerate(G['cranes']): zone(f'crane-{i}', 'marshal', 'recovery', c['s'], S(c), [place(c['s'] + d, S(c), 2.0 + k * .4, t) for k, (d, t) in enumerate(((-3.4, .3), (-4.2, -.7), (3.8, .1)))])
for i, s in enumerate(range(430, int(L) - 160, 190)):
    side = 1 if i % 2 else -1; zone(f'security-{i}', 'marshal', 'security', s, side, [place(s + rnd.uniform(-30, 30), side, rnd.uniform(1.6, 2.4), rnd.uniform(-.5, .5), out=rnd.random() < .5)])
for i in range(46):   # guests watching through the fence, in small groups (estimated)
    s = 460 + (L - 640) * (i + rnd.uniform(.1, .9)) / 46; side = rnd.choice((1, -1)); n = rnd.choice((3, 4, 5, 6, 8)); zone(f'guests-{i}', 'standing', 'guest', s, side, [place(s + (k - n / 2) * .58 + rnd.uniform(-.12, .12), side, rnd.uniform(1.2, 1.5) + .62 * (k % 2), rnd.uniform(-.3, .3)) for k in range(n)], light=.45)
# Starter's stand on the pit wall (built by the paddock agent): an official and the person with the chequered flag.
import numpy as np, frame as F
def world(u, v, w): q = F.xy(u, v); return float(q[0]), float(F.Z0 + w), float(-q[1])
d = world(98, 0, 0); e = world(98, 9, 0); face = math.atan2(d[0] - e[0], d[2] - e[2])
stand = [q['points'][0] for q in json.load(open(f'{root}/public/models/env/paddock_zones.json'))['zones'] if q.get('role') == 'official' and q.get('pose') == 'stand' and q['points'][0][1] > F.Z0 + 2]
x, y, z = stand[0][:3] if stand else world(99.9, 9.0, 2.62)   # the person who stands there waves the flag at the end; the one at the parapet is the paddock agent's
Z.append(dict(id='start-starter', kind='marshal', role='starter', s=99, side='L', flags=True, points=[[round(x, 3), round(y, 3), round(z, 3), round(face, 4)]]))
json.dump(dict(version=1, lenses=LENS, note='marshal groups: scaled from the onboard; all others estimated from race frames', zones=Z), open(os.environ.get('STAFF_OUT') or f'{root}/public/models/env/crowd_staff.json', 'w'), separators=(',', ':'))
from collections import Counter
c = Counter(); [c.update({z['role']: len(z['points'])}) for z in Z]; print(len(Z), 'zones', dict(c), 'posts with flags', sum(1 for z in Z if z.get('flags')))
