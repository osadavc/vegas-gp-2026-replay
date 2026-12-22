"""Everything that stands, hangs or lies in the pit lane: booms, tyres, tools, marks on the floor, team stands, railing, pit entry, podium.
Pit frame (u along the lap, v left, w up). Clear for the crowd module: u box -6..+6 with v 12..20, and v 23.7..26.5 between the pillars.
STAFF collects the places of people for paddock_zones.json."""
import json, os
from props import *
import kit
from kit import *
from dims import *
from atlas_names import TEAMOF
rng = np.random.default_rng(21); F0 = .014; STAFF = []; FL = 'M_PadFlat'; SOFT = 'M_PadShadow'
BOOMC = dict(redbull=(C(18, 24, 66), C(255, 196, 0), C(20, 20, 24)), ferrari=(C(16, 16, 18), C(16, 16, 18), C(20, 20, 20)), williams=(C(12, 26, 84), C(250, 110, 20), C(235, 60, 24)), mclaren=(C(255, 128, 0), C(30, 28, 28), C(22, 22, 22)), mercedes=(C(14, 15, 17), C(14, 15, 17), C(20, 20, 20)), alpine=(C(236, 238, 242), C(236, 238, 242), C(240, 120, 190)), cadillac=(C(214, 240, 20), C(214, 240, 20), C(214, 240, 20)), astonmartin=(C(2, 70, 58), C(190, 220, 40), C(20, 20, 20)), haas=(C(232, 233, 236), C(220, 26, 36), C(22, 22, 22)), audi=(C(36, 37, 40), C(235, 50, 24), C(22, 22, 22)), racingbulls=(C(20, 20, 23), C(20, 20, 23), C(20, 20, 22)))
TINTS = dict(redbull=C(16, 26, 74), ferrari=C(196, 14, 28), williams=C(12, 44, 150), mclaren=C(250, 118, 4), mercedes=C(22, 24, 27), alpine=C(18, 36, 96), cadillac=C(28, 28, 31), astonmartin=C(2, 82, 68), haas=C(228, 229, 232), audi=C(46, 47, 50), racingbulls=C(232, 234, 240))

def cube(up, trk, gar, side, down=.2):
    def f(n): q = n * n; return (q[0] * side + q[1] * (trk if n[1] < 0 else gar) + q[2] * (up if n[2] > 0 else down * up)) * np.array([1.0, 1.0, .97])
    return f
def light(u, v):
    """Light on a white surface in the pit lane: floor values measured in three frames, side values set by eye against the crews."""
    if v > 24.2: return cube(.75, .62, .30, .45)
    if v < 10.6: return cube(1.05, .75, .62, .62)
    e = float(floor_light(u, v)) / .34; return cube(e, .40 * e + .22, .26 * e + .12, .32 * e + .18)
def put(o, u, v, yaw=0., w=F0, tint=None, k=1., shadow=1., L_=None):
    """yaw: 0 = the model's forward axis points to the garages, pi = to the track, +pi/2 = along the lap."""
    stamp(o, (u, v, w), yaw, L_ or light(u, v), tint, k, shadow if w < .3 else 0, base=.013)
def staff(kind, role, pose, pts, **k): STAFF.append(dict(kind=kind, role=role, pose=pose, pts=pts, **k))   # pts: (u, v, w, du, dv) = place and direction the person looks
def strip(pts, w, a, z=.0205):
    """Soft dark band on the floor along a path of (u, v): rubber, dirt, joints."""
    z = .028; P = np.asarray(pts, float); q = [P[:1]]; k_ = np.arange(len(P), dtype=float); e = [0.]   # one height, 9 mm above the paint; short pieces, so that they follow the ground
    for i in range(len(P) - 1): m = max(1, math.ceil(np.hypot(*(P[i + 1] - P[i])) / 1.5)); f = np.arange(1, m + 1) / m; q.append(P[i] + (P[i + 1] - P[i]) * f[:, None]); e += list(i + f)
    a = np.interp(e, k_, np.broadcast_to(np.asarray(a, float), (len(P),))); P = np.concatenate(q); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); N = np.stack([-T[:, 1], T[:, 0]], 1); n = len(P); aa = np.broadcast_to(np.asarray(a, float), (n,)); V = np.concatenate([np.c_[P - N * w / 2, np.full(n, z)], np.c_[P + N * w / 2, np.full(n, z)]]); U = np.concatenate([np.c_[np.full(n, .5), np.zeros(n)], np.c_[np.full(n, .5), np.ones(n)]]); k = np.arange(n - 1)[:, None]
    T_ = np.concatenate([k + [0, 1, n + 1], k + [0, n + 1, n]]); e = V[T_]; cr = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0])[:, 2]; T_[cr < 0] = T_[cr < 0][:, ::-1]; add(SOFT, V, T_, U, np.repeat(np.concatenate([aa, aa])[:, None], 3, 1))
def bez(a, b, c, d, n=14): t = np.linspace(0, 1, n)[:, None]; a, b, c, d = map(np.asarray, (a, b, c, d)); return (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d

def floor(BOX):
    """Joints of the slabs, rubber into and out of the boxes, box marks (yellow bars with an arrow seen at Ferrari, white and red elsewhere)."""
    for v in (17.35, 20.55): [strip([(a, v), (a + 14.5, v)], .045, .50) for a in np.arange(-9, 281, 14.6)]
    for u in np.arange(-6, 288, 5.85): strip([(u, 15.05), (u, 23.3)], .045, .46)
    for t, u, v in BOX:
        for k in range(5):
            o = rng.normal(0, .22); q = rng.uniform(.10, .24)
            for s in (-.80, .80): strip(bez((u - 19 - 2 * k, 12.2 + s * .9 + o), (u - 11, 12.4 + s + o), (u - 7, v + s * .95), (u - 1.6, v + s)), .33, np.linspace(.02, q, 14)); strip(bez((u + 1.6, v + s), (u + 6, v + s), (u + 9, 12.8 + s + o), (u + 18 + 2 * k, 12.2 + s + o)), .33, np.linspace(q * 1.35, .02, 14))
        for s in (-.80, .80):
            for x in (-1.75, 1.75): strip([(u + x - .5, v + s), (u + x + .5, v + s)], .42, .42)
        for _ in range(7): x, y, r = u + rng.uniform(-9, 9), v + rng.uniform(-1.5, 5), rng.uniform(.25, .8); strip([(x - r, y), (x + r, y + rng.uniform(-.2, .2))], r * 1.2, rng.uniform(.05, .13), .0195)
    G = .019
    def pq(a, b, c, d, col): quad(FL, (*a, G), (*b, G), (*c, G), (*d, G), col)
    for t, u, v in BOX:
        y = t in ('ferrari', 'mclaren', 'redbull', 'cadillac', 'racingbulls'); c = np.array([.66, .40, .02]) if y else grey(.62) if t != 'williams' else np.array([.62, .05, .03])
        for s in (-1, 1): pq((u - 1.2, v + s * .98 - .09), (u + 1.5, v + s * .98 - .09), (u + 1.5, v + s * .98 + .09), (u - 1.2, v + s * .98 + .09), c)
        pq((u + 2.62, v - 1.25), (u + 2.76, v - 1.25), (u + 2.76, v + 1.25), (u + 2.62, v + 1.25), c)
        pq((u - .2, v - .05), (u + .55, v - .05), (u + .55, v + .05), (u - .2, v + .05), c); add(FL, [(u + .55, v - .2, G), (u + .95, v, G), (u + .55, v + .2, G)], [[0, 1, 2]], None, c)
        for x in (-2.55, -1.0, 3.4): pq((u + x, v - 1.7), (u + x + .07, v - 1.7), (u + x + .07, v - 1.25), (u + x, v - 1.25), grey(.03) if y else c)
        c2 = np.array([.55, .05, .03]) if t in ('mercedes', 'astonmartin', 'alpine') else grey(.60)
        for x in (-6.4, 6.4):
            pq((u + x, 15.4), (u + x + .10, 15.4), (u + x + .10, 17.2), (u + x, 17.2), c2); s = -np.sign(x); lo, hi = sorted((u + x + (.1 if s > 0 else 0), u + x + s * .7)); pq((lo, 15.4), (hi, 15.4), (hi, 15.5), (lo, 15.5), c2)

def boom(team, x, end, W0=3.10):
    """One overhead arm from the garage to the working side of the car, with sign, light strip, stays and the hoses of the wheel guns."""
    body, tip, hose = BOOMC[team]; h, d = .25, .085
    for lo, hi, c in (((x - d, end + .42, W0), (x + d, VD, W0 + h), body), ((x - d, end, W0), (x + d, end + .42, W0 + h), tip)): box(FL, lo, hi, c, 'fblrtd', dict(f=.55, b=.25, l=.42, r=.42, t=.9, d=.24))
    quad(FL, (x - .03, VD - .8, W0 - .003), (x + .03, VD - .8, W0 - .003), (x + .03, end + .5, W0 - .003), (x - .03, end + .5, W0 - .003), grey(3.2))
    ln = h * 1200 / 76.; y = x + d + .004; art(f'boomL_{team}', (y, end, W0 + .004), (y, end + ln, W0 + .004), (y, end + ln, W0 + h - .004), (y, end, W0 + h - .004), .46); y = x - d - .004; art(f'boomR_{team}', (y, end + ln, W0 + .004), (y, end, W0 + .004), (y, end, W0 + h - .004), (y, end + ln, W0 + h - .004), .46)
    if team in ('redbull', 'mercedes', 'mclaren', 'astonmartin', 'audi'):   # lattice above the arm
        zt = W0 + h + .30; beam(FL, (x, end + 2.2, zt), (x, VD, zt), .035, .035, grey(.10)); n = 9; ys = np.linspace(end + 2.2, VD - .2, n); [beam(FL, (x, ys[i], W0 + h if i % 2 else zt), (x, ys[i + 1], zt if i % 2 else W0 + h), .022, .022, grey(.08)) for i in range(n - 1)]
    for q in (1.4, 4.2): tube(FL, [(x, end + q, W0 + h), (x, VD, A2 - .06)], .012, grey(.05), 4)
    c = hose * .55
    def drop(du, dv, z1, r=.017, col=c): tube(FL, np.array([(x + du * t, end + dv + .10 * math.sin(3 * t), W0 + (z1 - W0) * t) for t in np.linspace(0, 1, 7)]), r, col, 5)
    drop(.02, .10, .95); drop(-.10, .22, 1.35, .014, hose * .40); drop(.14, .16, 1.15, .013, np.array([.35, .30, .02]) if team == 'ferrari' else c * .8)
    a = np.linspace(-1.2, 4.6, 16); tube(FL, np.stack([x + .06 + .17 * np.cos(a), np.full(16, end + .14), 1.02 + .26 * np.sin(a)], 1), .016, c, 5); a = np.linspace(0, 5.6, 14); tube(FL, np.stack([x - .10 + .12 * np.cos(a), np.full(14, end + .24), 1.42 + .2 * np.sin(a)], 1), .014, hose * .4, 5)
    k = np.linspace(0, 1, 9); tube(FL, np.stack([np.full(9, x + .12), end + .5 + 3.4 * k, W0 - .05 - .42 * np.sin(math.pi * k)], 1), .014, c, 4); box(FL, (x - .05, end + .06, .93), (x + .15, end + .2, 1.12), grey(.05), 'fblrt')

def teambox(team, u, v, a, b, PILL):
    T = TINTS[team]
    boom(team, u + 3.75, v - 2.1); boom(team, u - 2.3, v - 1.5)
    beam(FL, (u - 2.3, v + 2.9, 3.22), (u + 3.75, v + 2.9, 3.22), .10, .16, BOOMC[team][0] * .5); beam(FL, (u + 3.75, v + 1.05, 2.98), (u + 3.75, v + 1.05, 3.12), .03, .03, grey(.03))   # the second one holds the release light of the crowd module
    for p in PILL:
        if a + .4 < p < b - .4: put(pillar(team), p, 23.0, math.pi, tint=T)
    for s, x0 in ((-1, a), (1, b)):   # strip between two teams, 3 to 4 m wide; kept close to the doors as in the race frames
        c = x0 - s * 1.25; near = x0 - s * 3.2
        put(stack(5, True, 0), c + s * .3, 22.2, rng.uniform(0, 6)); put(extinguisher(), c + s * .95, 21.5, rng.uniform(0, 6))
        if s > 0: put(stack(3, False, 1), c - .62, 22.3, 1.); put(rack(False, 1), c - 1.9, 22.75, math.pi / 2); put(bigextinguisher(), c + .75, 22.6, 2.4); put(jack(), near - .1, 21.7, .3); put(dolly(), c - .5, 21.2)
        else: put(wing(True), near + .2, 22.3, math.pi - .2, tint=T); put(handtruck(), c + .75, 21.6, -1.2); put(fan(), near + 1.7, 21.9, 2.7)
    put(cabinet(1.2, .95, False), u + 5.1, 22.85, math.pi, tint=T); put(gun(), u + 6.5, 21.4, 1.9); put(gun(), u - 6.6, 21.2, 1.2); put(bottles(), u - 3.9, 23.0, 0)
    if team == 'redbull': put(shield(), u + 7.0, 21.2, math.pi - .3); put(wedge(team), u + 7.7, 20.9, math.pi - .5); [put(stanchion(), u + 8.5 + .02 * k, 20.7 + .34 * k) for k in range(7)]
    elif team in ('mercedes', 'ferrari', 'williams'): [put(stanchion(k < 3), u - 7.6 - .02 * k, 20.9 + .34 * k) for k in range(6)]
    if team in ('ferrari', 'mercedes', 'redbull'):
        x, y = u - 2.3, v + 1.9; box(FL, (x - .16, y - .02, 2.62), (x + .16, y + .02, 2.94), grey(.02), 'fb'); beam(FL, (x, y, 2.94), (x, y, 3.1), .02, .02, grey(.05))
        for s_ in (1, -1): art('arrow', (x - s_ * .15, y - s_ * .024, 2.63), (x + s_ * .15, y - s_ * .024, 2.63), (x + s_ * .15, y - s_ * .024, 2.93), (x - s_ * .15, y - s_ * .024, 2.93), .8)
    # loose things in the garage behind the waiting crew
    put(cabinet(1.2, 1.0), u - 1.4, 27.4, 0, tint=T); put(cabinet(1.2, 1.0), u + 1.4, 27.4, 0, tint=T); put(wing(True), a + 1.6, 27.6, math.pi, tint=T); put(rack(True, 0), b - 1.2, 27.3, math.pi / 2); put(flightcase(), a + 3.4, 27.7); put(bottles(), b - 3., 28.0); put(stack(4, True), a + .9, 26.9)
    staff('crew', 'engineer', 'stand', [(u - 7.9, 22.9, 0, .4, -1), (u + 8.3, 22.7, 0, -.5, -1)], team=team)

def bands(ZONE):
    """Name bands over the doors (seen at Red Bull and Ferrari in qualifying)."""
    for t, (a, b) in ZONE.items():
        w = b - a; x = a; y = VD - .035
        for nm, k in ((f'name_{TEAMOF[t][0]}', .39), (f'band_{t}', .22), (f'name_{TEAMOF[t][1]}', .39)): art(nm, (x, y, 3.06), (x + k * w, y, 3.06), (x + k * w, y, 3.86), (x, y, 3.86), .13); x += k * w
def shutter(a, b, z0=2.62, z1=3.0):
    n = 6; [quad(FL, (a, VD + .04, z0 + (z1 - z0) * k / n), (b, VD + .04, z0 + (z1 - z0) * k / n), (b, VD + .01, z0 + (z1 - z0) * (k + 1) / n), (a, VD + .01, z0 + (z1 - z0) * (k + 1) / n), grey(.15 if k else .07)) for k in range(n)]; quad(FL, (b, VD + .04, z0), (a, VD + .04, z0), (a, VD + .10, z0), (b, VD + .10, z0), grey(.04))

SPOT = dict(mclaren=(62.4, 3.4), mercedes=(81.3, 2.3), redbull=(106.6, 3.4), ferrari=(122.9, 4.3), williams=(140.1, 2.9), racingbulls=(166.6, 5.4), astonmartin=(183.6, 2.6))   # centre and half length, measured: tsn 383.5, 393, radio 520.5
def litback(a, b, n):
    """White panels lit from inside that close a stand towards the track."""
    w = (b - a) / n
    for i in range(n): x = a + i * w; quad(FL, (x + .05, 8.19, .50), (x + w - .05, 8.19, .50), (x + w - .05, 8.19, 2.42), (x + .05, 8.19, 2.42), np.array([.62, .66, .68]) * (1 + .12 * (i % 2))); beam(FL, (x, 8.17, .4), (x, 8.17, 2.5), .05, .04, grey(.03))
def spots(box): return [(t, *SPOT.get(t, (u + 3.5, 2.9))) for t, u in box.items()]                    # the other four are estimated from the box
def stand(team, u, half=2.9):
    """Team stand on the pit wall. Shapes seen: Ferrari red curved roof, Alpine hexagonal shell with coloured edges, Cadillac wing roof, others slim flat roof with an upturned rim."""
    T = np.minimum(TINTS[team], .6); a, b = u - half, u + half; z0 = .15; back = 8.22
    def shell(prof, th, col, rim, x0=a, x1=b, inner=grey(.05)):
        """Roof and back drawn in side view: prof = (v, w) from the wall foot over the top to the lane side."""
        P = np.asarray(prof, float); D_ = np.gradient(P, axis=0); D_ /= np.linalg.norm(D_, axis=1)[:, None]; N = np.stack([-D_[:, 1], D_[:, 0]], 1); I = P - N * th
        def face(q, want, col): q = np.asarray(q, float); quad(FL, *(q if np.cross(q[1] - q[0], q[2] - q[1]) @ np.asarray(want, float) > 0 else q[::-1]), col)
        for i in range(len(P) - 1):
            n = N[i] + N[i + 1]; n /= np.linalg.norm(n); lum = n[1] ** 2 * (1.05 if n[1] > 0 else .2) + n[0] ** 2 * (.62 if n[0] > 0 else .75); face([(x0, *P[i]), (x1, *P[i]), (x1, *P[i + 1]), (x0, *P[i + 1])], (0, *n), col * lum * .55); face([(x0, *I[i]), (x1, *I[i]), (x1, *I[i + 1]), (x0, *I[i + 1])], (0, *-n), inner)
            for x, s in ((x0, -1), (x1, 1)): face([(x, *P[i]), (x, *P[i + 1]), (x, *I[i + 1]), (x, *I[i])], (s, 0, 0), rim)
        for k, s in ((0, -1), (-1, 1)): face([(x0, *P[k]), (x1, *P[k]), (x1, *I[k]), (x0, *I[k])], (0, *(D_[k] * s)), rim)
    if team == 'alpine': shell([(8.02, .2), (7.82, 1.5), (8.25, 2.85), (9.35, 3.05), (10.05, 2.35)], .10, grey(.62), np.array([1.3, .30, .85]))
    elif team == 'ferrari': shell([(8.42, .2), (8.38, 2.2), (8.55, 2.60)], .06, T * .9, T * .6); shell([(8.50, 2.58), (9.0, 2.74), (9.75, 2.70)], .06, grey(.05), T * .5); shell([(9.75, 2.70), (10.12, 2.50), (10.22, 2.05), (10.08, 1.55)], .06, T * 1.5, T * 1.2); art('roof_ferrari', (u - 1.4, 8.98, 2.762), (u + 1.4, 8.98, 2.762), (u + 1.4, 9.62, 2.742), (u - 1.4, 9.62, 2.742), .5)
    elif team == 'williams':   # two modules: pale roof in black frames, blue ends, white lit panels towards the track (tsn 393)
        shell([(8.42, .2), (8.42, 2.55), (10.05, 2.62)], .08, grey(.40), C(10, 70, 190))
        for m0, m1 in ((a, u), (u, b)):
            for q0, q1, y0, y1 in ((m0, m1, 8.42, 8.50), (m0, m1, 9.97, 10.05), (m0, m0 + .08, 8.42, 10.05), (m1 - .08, m1, 8.42, 10.05)): quad(FL, (q0, y0, 2.655 + (y0 - 9.2) * .04), (q1, y0, 2.655 + (y0 - 9.2) * .04), (q1, y1, 2.655 + (y1 - 9.2) * .04), (q0, y1, 2.655 + (y1 - 9.2) * .04), grey(.02))
            art('roof_williams', (m0 + .3, 8.85, 2.665), (m1 - .3, 8.85, 2.665), (m1 - .3, 9.50, 2.692), (m0 + .3, 9.50, 2.692), .46)
        litback(a + .12, b - 1.35, 3); quad(FL, (a, 10.06, 2.30), (b, 10.06, 2.30), (b, 10.06, 2.64), (a, 10.06, 2.64), C(10, 70, 190)); quad(FL, (b - 1.3, 8.19, .3), (b, 8.19, .3), (b, 8.19, 2.45), (b - 1.3, 8.19, 2.45), C(10, 70, 190))
    elif team == 'racingbulls': shell([(8.42, .2), (8.42, 2.52), (9.05, 2.58)], .07, grey(.045), grey(.03)); litback(163.8, 170.1, 4); shell([(8.30, 2.55), (9.02, 2.62)], .06, grey(.05), grey(.03), 148.6, a - .1)   # and a long flat dark canopy before it
    elif team == 'astonmartin': pass                                                             # an open desk behind the railing, no roof (radio 520.5)
    elif team == 'mercedes':   # closed grey cabin with a window in each end (tsn 383.5)
        shell([(8.15, .2), (8.12, 2.62), (9.40, 2.62)], .06, grey(.13), grey(.16)); gb = np.array([.105, .118, .118])
        for x, o in ((a, -1), (b, 1)): [quad(FL, *[(x + o * d, y, z) for y, z in ((y0, z0_), (y1, z0_), (y1, z1), (y0, z1))][::o], c) for y0, y1, z0_, z1, c, d in ((8.15, 9.44, .2, 2.62, gb, .004), (8.62, 9.30, 1.45, 2.42, grey(.012), .010))]
        quad(FL, (a, 8.13, .3), (b, 8.13, .3), (b, 8.13, 2.6), (a, 8.13, 2.6), gb * .7)
    elif team == 'mclaren': shell([(8.15, .2), (8.10, 2.45), (8.3, 2.62)], .07, T * 1.0, T * 1.2); shell([(8.3, 2.62), (9.35, 2.66)], .07, grey(.05), T * 1.6); [quad(FL, *[(x + o * .004, y, z) for y, z in ((8.15, .2), (8.95, .2), (9.3, 2.6), (8.15, 2.6))][::o], T * 1.3) for x, o in ((a, -1), (b, 1))]
    elif team == 'cadillac': shell([(8.05, .2), (8.05, 2.3), (8.9, 2.75), (10.1, 3.45)], .08, grey(.05), grey(.10)); shell([(8.2, 2.62), (9.1, 3.12), (9.9, 3.82)], .05, grey(.45), grey(.5), a + .4, b - .4)
    elif team == 'redbull': shell([(8.05, .2), (8.03, 2.45), (8.5, 2.72), (9.8, 2.62), (10.05, 2.78)], .09, T * .8, T * 1.1)
    else: shell([(8.05, .2), (8.05, 2.6), (9.9, 2.5)], .08, T * .8, T)
    if team in ('redbull', 'haas', 'audi'): beam(FL, (a, 9.98, 2.45), (b, 9.98, 2.45), .06, .22, T * .5); [art(f'boomR_{team}', (x + 2.75, 10.014, 2.36), (x, 10.014, 2.36), (x, 10.014, 2.54), (x + 2.75, 10.014, 2.54), .5) for x in (a + .1, u + .05)]
    for x in (a, b) if team not in ('astonmartin', 'mercedes', 'mclaren') else ():
        q = [(x, 8.1, z0), (x, 8.7, z0), (x, 8.95, 2.3), (x, 8.1, 2.3)]; o = 1 if x > u else -1; quad(FL, *q[::o], T * .22 + .01); quad(FL, *q[::-o], T * .12 + .01); beam(FL, (x, 9.85, z0), (x, 9.85, 2.4), .05, .05, grey(.2))
    box(FL, (a, back, z0), (b, back + .12, 1.02), grey(.045), 'bt'); box(FL, (a + .05, 8.34, 1.0), (b - .05, 8.90, 1.05), grey(.05), 'fbtd'); quad(FL, (b - .2, 8.905, 1.0), (a + .2, 8.905, 1.0), (a + .2, 8.905, 1.05), (b - .2, 8.905, 1.05), grey(1.6))
    k = max(3, round((b - a) / .83)); w_ = (b - a - .5) / k
    for r in range(2):
        for i in range(k):
            x = a + .25 + i * w_; z = 1.16 + r * .46; y = 8.40 - .05 * r; box(FL, (x + .01, y - .05, z), (x + w_ - .01, y, z + .43), grey(.012), 'bflrt'); nm = ('scr_timing', 'scr_tv', 'scr_data')[(i * 5 + r * 2 + len(team)) % 3]
            if nm == 'scr_timing': [art(nm, (x + w_ * (.98 - .48 * j), y + .004, z + .015), (x + w_ * (.51 - .48 * j), y + .004, z + .015), (x + w_ * (.51 - .48 * j), y + .004, z + .415), (x + w_ * (.98 - .48 * j), y + .004, z + .415), 1.1) for j in (0, 1)]
            else: art(nm, (x + w_ - .02, y + .004, z + .015), (x + .02, y + .004, z + .015), (x + .02, y + .004, z + .415), (x + w_ - .02, y + .004, z + .415), 1.1)
    n_ = min(6, int((b - a - .9) / .94) + 1)
    for i in range(n_):
        x = u - (n_ - 1) * .47 + i * .94; put(stool(), x, 9.28, 0, w=z0)
        if i != len(team) % 6: staff('crew', 'engineer', 'sit', [(x, 9.24, z0, 0, -1)], team=team, seat=.88)
    staff('crew', 'engineer', 'stand', [(b + .7, 9.3, z0, -.4, -1)], team=team)
    tube(FL, [(a + .4, 8.15, 1.2), (a + .4, 8.15, 4.9)], .018, grey(.05), 4); tube(FL, [(b - .5, 8.15, 1.2), (b - .5, 8.15, 4.2)], .014, grey(.05), 4); team == 'astonmartin' or quad(FL, (a + .3, 8.55, 2.42), (b - .3, 8.55, 2.42), (b - .3, 8.47, 2.42), (a + .3, 8.47, 2.42), grey(3.))

def wallside(STANDS, S0, S1):
    """Lane side of the pit wall: concrete ledge with drain grates, galvanised railing, boards, marshals (all seen in tsn 402-404 and radio 513-516)."""
    st = lambda x, m=0: any(abs(x - u) < h + .35 + m for _, u, h in STANDS); A = grey(.34)
    for a in np.arange(205., S1 - 2, 3.1): quad(FL, (a, 10.23, .019), (a + 1.55, 10.23, .019), (a + 1.55, 10.44, .019), (a, 10.44, .019), grey(.045)); [quad(FL, (a + .06 + .19 * i, 10.25, .0225), (a + .15 + .19 * i, 10.25, .0225), (a + .15 + .19 * i, 10.42, .0225), (a + .06 + .19 * i, 10.42, .0225), grey(.17)) for i in range(8)]
    x = S0 + 2
    while x < S1 - 2:
        b = x + 2.4
        if not st((x + b) / 2, .9): z = .14; tube(FL, [(x, 9.90, z), (x, 9.90, z + 1.10), (b, 9.90, z + 1.10), (b, 9.90, z)], .026, A, 5); beam(FL, (x, 9.90, z + .13), (b, 9.90, z + .13), .035, .035, A); [beam(FL, (q, 9.90, z + .13), (q, 9.90, z + 1.09), .024, .024, A * (.9 if i % 2 else 1.05)) for i, q in enumerate(np.linspace(x + .16, b - .16, 15))]; beam(FL, (x + .02, 9.5, z + .02), (x + .02, 9.9, z + .02), .04, .03, A * .8)
        x = b + .06
    def board(nm, x, wd, h=.92, lum=.52): art(nm, (x + wd, 9.958, .20), (x, 9.958, .20), (x, 9.958, .20 + h), (x + wd, 9.958, .20 + h), lum); quad(FL, (x, 9.94, .20), (x + wd, 9.94, .20), (x + wd, 9.94, .20 + h), (x, 9.94, .20 + h), grey(.06))
    for x, n in ((-9, 4), (44, 2), (91.0, 2), (109., 2), (150., 1)): [st(x + 2.35 * k + 1.15, .4) or board('fia2', x + 2.35 * k, 2.34) for k in range(n)]
    for x, n in ((3, 5), (64, 3), (73, 1), (130.5, 1), (190., 2), (211., 1), (232, 1)): [st(x + 2.95 * k + 1.4, .4) or board('f1lv', x + 2.95 * k, 2.94) for k in range(n)]
    for x in (18.5, 47.3, 70.1, 90, 113.2, 134.8, 152.7, 172.6, 193.1, 213.2, 233.4, 254.0): put(extinguisher(), x, 9.55, 0, w=.14); put(extinguisher(), x + .3, 9.52, 1, w=.14)
    for x in (33.5, 70.8, 134., 212.6, 253.4): box(FL, (x, 9.965, .55), (x + .42, 9.99, .95), C(250, 226, 0) * .7, 'bflrt'); art('pboard', (x + .42, 9.994, .56), (x, 9.994, .56), (x, 9.994, .94), (x + .42, 9.994, .94), .7)
    m = [x for x in (6, 8.2, 14, 21, 24, 31, 34.2, 39, 42, 47.8, 50, 66.5, 69, 71.6, 89, 91.5, 109.6, 112, 115, 131.6, 134.4, 136, 150.8, 153.4, 156, 171, 173.6, 175.9, 190.6, 193.6, 196, 211.8, 214, 216.5, 232.6, 234.2, 236.5, 251.6, 254.8, 256.2, 270.5, 272.4, 274.8) if not st(x, .8)]
    staff('marshal', 'marshal', 'lean', [(x, 9.42, .14, .15 * (-1) ** i, 1) for i, x in enumerate(m) if i % 2 == 0]); staff('marshal', 'marshal', 'stand', [(x, 9.0, .14, (-1) ** i * .5, 1 if i % 3 else -1) for i, x in enumerate(m) if i % 2])
    for x in (270.6, 274.3): box(FL, (x, 9.93, .12), (x + 3.6, 10.0, 1.30), grey(.03), 'fblrt'); art('tag2', (x + 3.6, 10.004, .14), (x, 10.004, .14), (x, 10.004, 1.28), (x + 3.6, 10.004, 1.28), .55)   # grey TAG Heuer panels at the pit exit

def entry():
    """Forecourt before the first box. Places measured from the solved camera of tsn 383.5, looks from tsn 380.6 and 381.5: folded screen wall in a frame of white light, oval mat,
    blue FIA wall, counters with guests in the openings, neon box at the scales, black scale plates with blue cones, PARC FERME boards, photographers behind a barrier."""
    pts = [(-8.6, 21.6), (-5.4, 23.0), (3.2, 23.0), (6.4, 21.5)]; n0 = [0, .21, .77, 1.]
    def part(nm, a, b, k0, k1, z0, z1, lum): r = rect(nm); lo, hi = r[0], r[2]; q = lambda x, y: lo + (hi - lo) * np.array([x, y]); art(nm, (*a, z0), (*b, z0), (*b, z1), (*a, z1), lum, np.array([q(k0, 0), q(k1, 0), q(k1, 1), q(k0, 1)]))
    for i in range(3):
        a, b = pts[i], pts[i + 1]; part('lvwall', a, b, n0[i], n0[i + 1], .22, 2.75, .50); part('partnerrow', a, b, n0[i], n0[i + 1], 2.75, 3.10, .50); d = np.array(b) - a; d /= np.hypot(*d); nn = np.array([d[1], -d[0]]) * .05
        for z in (.13, 3.17): beam(FL, (*(np.array(a) + nn), z), (*(np.array(b) + nn), z), .06, .09, grey(2.6)); beam(FL, (*(np.array(a) + nn * 1.02), z + (.09 if z > 1 else -.07)), (*(np.array(b) + nn * 1.02), z + (.09 if z > 1 else -.07)), .05, .05, grey(1.1))
        quad(FL, (*b, 0), (*a, 0), (*a, 3.2), (*b, 3.2), grey(.02)); quad(FL, (*a, 0), (*b, 0), (*b, .22), (*a, .22), grey(.02))
    for p in (pts[0], pts[-1]): beam(FL, (p[0], p[1] - .06, .1), (p[0], p[1] - .06, 3.2), .09, .06, grey(2.6)); box(FL, (p[0] - .02, p[1], 0), (p[0] + .12, p[1] + 1.1, 3.2), grey(.025), 'lrbt')
    a = np.linspace(0, 2 * math.pi, 65)[:-1]; cx, cy, rx, ry = 1.3, 18.35, 4.6, 3.1; r = rect('oval'); lo, hi = r[0], r[2]; P = np.stack([cx + rx * np.cos(a), cy + ry * np.sin(a), np.full(64, .020)], 1); UV = np.stack([lo[0] + (hi[0] - lo[0]) * (.5 + .493 * np.cos(a)), lo[1] + (hi[1] - lo[1]) * (.5 + .483 * np.sin(a))], 1); add('M_PadArt2', P, [[0, i, i + 1] for i in range(1, 63)], UV, grey(.72))
    art('fia_door', (6.5, VD - .06, 0), (10.0, VD - .06, 0), (10.0, VD - .06, 2.95), (6.5, VD - .06, 2.95), .30)
    for x0, x1 in ((11.9, 16.95), (18.8, 26.3), (28.1, 35.6), (37.5, 42.5)):   # counters in the openings, guests behind them
        n = max(1, round((x1 - x0) / 2.6)); w = (x1 - x0) / n
        for k in range(n):
            x = x0 + k * w; box(FL, (x + .04, 23.55, .05), (x + w - .04, 24.05, 1.06), grey(.05), 'blrt', dict(b=.5, l=.6, r=.6, t=1.4)); art('lvboard', (x + .06, 23.54, .08), (x + w - .06, 23.54, .08), (x + w - .06, 23.54, 1.03), (x + .06, 23.54, 1.03), .40)
    put(barrier(), 10.9, 22.3, .25); put(barrier(), 13.2, 22.75, 0)
    x, y = 28.0, 22.2; box(FL, (x - .75, y - .55, .05), (x + .75, y + .55, 2.62), grey(.03), 'flrt', dict(f=1., l=1.4, r=1.)); B_ = np.array([1.1, 1.9, 4.6]); nv = C(16, 60, 160) * .6   # neon box beside the scales
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)): beam(FL, (x + sx * .78, y + sy * .58, .06), (x + sx * .78, y + sy * .58, 2.66), .07, .07, B_)
    for z in (.08, 2.66):
        for sy in (-1, 1): beam(FL, (x - .78, y + sy * .58, z), (x + .78, y + sy * .58, z), .07, .07, B_)
        for sx in (-1, 1): beam(FL, (x + sx * .78, y - .58, z), (x + sx * .78, y + .58, z), .07, .07, B_)
    beam(FL, (x + 1.1, y - .4, 0), (x + 1.1, y - .4, 2.2), .07, .07, nv); [box(FL, (x + .92, y - .66, z), (x + 1.7, y - .60, z + .62), grey(.42), 'fblrt') for z in (.5, 1.35)]; art('fia2', (x + .95, y - .665, 1.42), (x + 1.67, y - .665, 1.42), (x + 1.67, y - .665, 1.7), (x + .95, y - .665, 1.7), .5)
    box(FL, (25.6, 18.7, .015), (29.4, 20.5, .055), grey(.018), 'fblrt'); [box(FL, (25.75, y0, .05), (29.25, y0 + .42, .062), grey(.035), 'fblrt') for y0 in (18.85, 19.93)]; [put(bluecone(), *q) for q in ((25.0, 18.4), (27.3, 18.1), (29.9, 18.4), (25.1, 20.9), (29.8, 21.0), (26.9, 21.1), (30.6, 19.7), (24.6, 19.6))]
    box(FL, (18.5, 21.1, 0), (19.1, 21.7, .95), C(10, 30, 84) * .5, 'fblrt'); art('fia2', (18.52, 21.095, .5), (19.08, 21.095, .5), (19.08, 21.095, .75), (18.52, 21.095, .75), .5)
    for x in (35.0, 40.2):   # double sided boards across the pavement
        box(FL, (x - .05, 21.5, .04), (x + .05, 23.9, 1.04), C(10, 30, 84) * .3, 'fbt'); art('ferme', (x - .054, 23.88, .06), (x - .054, 21.52, .06), (x - .054, 21.52, 1.02), (x - .054, 23.88, 1.02), .42); art('ferme', (x + .054, 21.52, .06), (x + .054, 23.88, .06), (x + .054, 23.88, 1.02), (x + .054, 21.52, 1.02), .42)
    for y in (15.6, 19.2): [beam(FL, (-14.6 + q, y, 0), (-14.6 + q, y, 3.5), .05, .05, grey(.42)) for q in (0, .35)]   # truss portal behind the photographers
    [beam(FL, (-14.6 + q, 15.6, 3.5), (-14.6 + q, 19.2, 3.5), .05, .05, grey(.42)) for q in (0, .35)]; [beam(FL, (-14.6, y, .1 + z), (-14.25, y, .6 + z), .025, .025, grey(.32)) for y in (15.6, 19.2) for z in np.arange(0, 2.9, .5)]
    [put(barrier(), -10.6, 16.4 + 2.45 * k, math.pi / 2) for k in range(3)]; put(flightcase(), -13.2, 21.8); put(flightcase(.8, .6, .9), -11.8, 22.3); put(tvcam(), 41.6, 20.6, 2.4)
    rs = np.random.default_rng(5); staff('photographer', 'photographer', 'stand', [(-11.4 - .75 * (k % 3) + rs.uniform(-.15, .15), 16.2 + .62 * (k // 3) * 1.5 + rs.uniform(-.2, .2), 0, 1, rs.uniform(-.5, .1)) for k in range(15)])
    staff('marshal', 'marshal', 'stand', [(6.9, 21.0, 0, -.4, -1), (10.6, 21.9, 0, .1, -1), (24.2, 21.2, 0, .8, -1), (30.9, 21.4, 0, -.2, -1), (33.6, 21.0, 0, .5, -1)]); staff('marshal', 'official', 'stand', [(27.2, 21.0, 0, 0, -1), (31.6, 20.2, 0, -.8, -1), (38.6, 21.7, 0, .3, -1), (39.2, 22.3, 0, -.4, -1)]); staff('photographer', 'camera', 'operate', [(41.2, 21.3, 0, .7, -1)], gear='none')

def forecourt():
    """Wear and working gear on the pavement before the first box and behind the last one: rubber of the cars that go to the scales, scuffs, cable ramps, cases, barriers. Kinds seen in tsn 380.6 to 383.5; most places are estimated."""
    for k in range(6):
        o = rng.normal(0, .35); q = rng.uniform(.10, .20)
        for s in (-.8, .8): strip(bez((8 + 2 * k, 13.0 + s * .6 + o), (18, 13.6 + s + o), (20, 19.6 + s), (26.5, 19.6 + s)), .32, np.linspace(.02, q, 14)); strip(bez((29.0, 19.6 + s), (36, 19.6 + s), (37, 14.4 + s + o), (50 + 2 * k, 13.0 + s * .6 + o)), .32, np.linspace(q, .02, 14))
    for _ in range(70):   # smears and dirt, denser along the walls
        x, y, r, t = rng.uniform(-14, 46), 22.6 - abs(rng.normal(0, 3.4)), rng.uniform(.2, 1.3), rng.uniform(-.5, .5)
        if 15.3 < y: strip([(x - r, y - r * t), (x, y + rng.uniform(-.1, .1)), (x + r, y + r * t)], rng.uniform(.10, .9), rng.uniform(.08, .24), .0200)
    for y in (16.4, 19.0, 21.7): strip([(-14, y + rng.uniform(-.2, .2)), (10, y), (46, y + rng.uniform(-.2, .2))], 1.7, .10, .0195)   # paths that people walk
    def ramp(a, b):   # cable ramp: black rubber with a yellow lid, in pieces of 0.9 m
        a, b = np.asarray(a, float), np.asarray(b, float); n = max(1, round(np.hypot(*(b - a)) / .9)); d = (b - a) / n; e = np.array([-d[1], d[0]]) / np.hypot(*d)
        for i in range(n):
            p, q = a + d * (i + .02), a + d * (i + .98); f = lambda c, s, z: (*(c + e * s), z)
            for s0, s1, z0, z1, c in ((-.24, -.10, .015, .055, grey(.02)), (-.10, .10, .055, .055, np.array([.42, .27, .01])), (.10, .24, .055, .015, grey(.03))): quad(FL, f(p, s0, z0), f(q, s0, z0), f(q, s1, z1), f(p, s1, z1), c)
    for p, q in (((-9.4, 16.0, 0), (-9.4, 16.0, 3.7)), ((-9.4, 18.5, 0), (-9.4, 18.5, 3.7)), ((-9.4, 16.0, 3.7), (-9.4, 18.5, 3.7)), ((-10.6, 16.0, 0), (-10.6, 16.0, 3.7)), ((-10.6, 18.5, 0), (-10.6, 18.5, 3.7)), ((-10.6, 16.0, 3.7), (-10.6, 18.5, 3.7)), ((-10.6, 16.0, 3.7), (-9.4, 16.0, 3.7)), ((-10.6, 18.5, 3.7), (-9.4, 18.5, 3.7))): beam(FL, p, q, .07, .07, grey(.55))   # open white frame, measured in tsn 383.5
    ramp((11.0, 22.9), (27.2, 22.75)); ramp((29.0, 22.7), (34.6, 22.7)); ramp((40.6, 22.6), (46.2, 22.9)); ramp((-10.6, 19.2), (-10.6, 23.0))
    for pts in ([(-9.4, 21.4), (-10.4, 20.6), (-10.9, 19.4)], [(6.6, 21.8), (8.2, 22.7), (11, 22.95)], [(26.2, 20.7), (27.0, 21.8), (27.6, 22.6)], [(29.5, 20.6), (31.4, 21.6), (33.0, 22.7)]): tube(FL, [(x, y, .03) for x, y in pts], .014, grey(.012), 4)
    for x, y, a, w, d, h in ((7.4, 22.55, .1, 1.1, .6, .75), (7.5, 22.5, -.1, .8, .5, 1.25), (-9.9, 22.5, .5, 1.2, .6, .9), (-10.9, 23.0, 1.4, .8, .6, .7), (-12.6, 23.2, .1, 1.1, .6, .75), (36.6, 22.9, 0, 1.2, .6, .9), (38.0, 22.95, .1, .8, .6, .7), (44.2, 22.6, -.1, 1.1, .6, 1.1), (31.2, 21.4, 1.5, .8, .5, .6), (285.4, 20.5, .3, 1.1, .6, .75), (284.1, 21.2, 1.3, .8, .6, .9)): put(flightcase(w, d, h), x, y, a, w=F0 + (.77 if h == 1.25 else 0))
    for x, y, a in ((-12.2, 18.6, 1.45), (-12.4, 20.8, 1.65), (15.2, 22.2, .05), (17.4, 22.15, -.05), (43.0, 21.9, .1), (45.2, 21.85, 0), (283.2, 18.6, 1.5), (283.3, 20.8, 1.6)): put(barrier(), x, y, a)
    put(tvcam(), 9.3, 20.9, -2.2); put(tvcam(), 33.4, 20.6, 2.4); put(rack(True, 0), 32.4, 22.6, 0); put(cabinet(1.2, 1.0), 23.6, 22.7, 0); put(drum(.42), -11.5, 21.9, .4) if 'drum' in globals() else None
    for x in (22.0, 34.0): put(extinguisher(), x, 22.9, 0)
    staff('photographer', 'camera', 'operate', [(9.45, 21.35, 0, -.5, -1), (33.1, 21.0, 0, .5, -1)], gear='none'); staff('marshal', 'official', 'stand', [(24.2, 21.6, 0, .6, -1), (31.4, 19.0, 0, -1, .1), (22.9, 19.6, 0, 1, 0)])

def podium():
    """The ceremony terrace: row of partner names and blue neon in the lounge behind it are visible in the race frames (radio 520.5) and in the ceremony (tsn 929-932).
    During the race it is an ordinary terrace full of guests; steps and floor screens are put up after the finish, so they are not modelled."""
    for u, w0, h in ((144.4, 7.1, 1.3), (148.9, 6.9, 1.4), (151.3, 6.8, 1.5), (156.6, 7.3, .6), (161.4, 6.7, 1.5), (162.5, 6.8, .9)): box(FL, (u - .07, VG - .16, w0), (u + .07, VG - .10, w0 + h), np.array([.05, .12, 5.2]), 'flr')
    for u, w, d in ((149.8, 7.5, .5), (156.7, 7.4, .5)): quad(FL, (u - d, VG - .1, w - .35), (u + d, VG - .1, w - .35), (u + d, VG - .1, w + .35), (u - d, VG - .1, w + .35), np.array([.03, .06, 2.2]))
    for u, w in ((145.3, 7.3), (148.0, 7.3), (150.9, 7.4), (150.6, 6.9), (136.4, 7.5)): box(FL, (u - .10, VG - .5, w - .05), (u + .10, VG - .42, w + .05), np.array([2.2, 2.6, .1]), 'fblrtd')
