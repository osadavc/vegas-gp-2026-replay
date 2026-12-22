# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pandas", "scipy"]
# ///
"""Rebuild public/data/race.json and public/data/telemetry.bin.   uv run data/scripts/race/build.py"""
import sys, time
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *
import motion, lateral, meta, incidents
from lateral import smooth

T00 = time.time(); say = lambda *a: print("%6.1fs" % (time.time() - T00), *a, flush=True)
road = Track(); tr = SmoothTrack(road); L = tr.L; draft = bool(tr.raw.get("draft")) or not tr.raw["pit"]["x"]
fwd, off, med = motion.feed_to_track(tr, {1: float(tr.of_road(road.raw["sectors"][0])), 2: float(tr.of_road(road.raw["sectors"][1])), 3: L} if not draft else {3: L})
say(f"track {road.L:.1f} m, calmer reference line {L:.1f} m, draft={draft}; timing line in track.json is {off:+.1f} m from the measured one; feed line median {med:.1f} m from the centreline")
D, eps = motion.raw_samples(); say("raw samples loaded, time stamps repaired")

# ---------- pit lane: path as d(s) for s in (entry - L .. exit) and one box per team ----------
def feed_pit():
    P = np.vstack([np.c_[c["X"], c["Z"]][(c["t"] >= a) & (c["t"] <= b)] for c in D.values() for a, b in motion.pit_windows(0, c) if b < 5300])
    s, d = tr.project(P[:, 0], P[:, 1]); s = np.where(s > L / 2, s - L, s); b = np.round(s / 4).astype(int); m = pd.Series(d).groupby(b).median(); m = m[pd.Series(d).groupby(b).count() >= 5]
    return m.index.to_numpy() * 4.0, pd.Series(m.to_numpy()).rolling(5, center=True, min_periods=1).mean().to_numpy()
fs, fd = feed_pit()
if draft: ps, pd_ = fs, fd
else:
    ps, pd_ = tr.project(np.array(tr.raw["pit"]["x"]), np.array(tr.raw["pit"]["z"])); ps = np.where(ps > L / 2, ps - L, ps); k = np.r_[True, np.diff(np.maximum.accumulate(ps)) > 0.2]; ps, pd_ = ps[k], pd_[k]
gs = np.arange(ps[0], ps[-1], 1.0); gd = pd.Series(np.interp(gs, ps, pd_)).rolling(9, center=True, min_periods=1).mean().to_numpy()
pit_d = lambda s: np.interp(s, gs, gd)
TEAM = {n: meta.DRIVERS[n]["team"] for n in NUMS}; boxes = {}
for b in tr.raw["pit"].get("boxes", []):
    s, d = tr.project(np.array([b["x"]]), np.array([b["z"]])); s = s[0] - L if s[0] > L / 2 else s[0]; boxes[b["team"]] = (float(s), float(d[0]))
feed_box = {}
for n, c in D.items():
    for a, b in motion.pit_windows(n, c):
        m = (c["t"] >= a) & (c["t"] <= b); v = np.interp(c["t"][m], c["bt"], c["bv"]); z = np.where(v < 0.3)[0]
        if len(z) > 4 and b < 5300:
            s, _ = tr.project(c["X"][m][z[-3:]], c["Z"][m][z[-3:]]); feed_box.setdefault(TEAM[n], []).append(float(np.median(np.where(s > L / 2, s - L, s))))
s, _ = tr.project(np.array([240.4]), np.array([4.0])); feed_box["williams"] = feed_box.get("williams", []) + [float(s[0])]
feed_box = {k: float(np.median(v)) for k, v in feed_box.items()}
for team, s in feed_box.items():
    if team not in boxes: boxes[team] = (s, float(pit_d(s) + 3.4 * np.sign(pit_d(s))))
# Every crew works in an area from 6 m behind to 6 m ahead of its box, 3.7 m to the right and 7 m to the left. Cars of other teams stay out of it: the lane line
# keeps clear, and the swing into and out of the own box starts and ends between the neighbours' areas.
KEEP = 3.7 + CAR_WIDTH / 2 + 0.07; _b = sorted(boxes.values()); _bs, _bd = np.array(_b).T; _w = smooth((gs - _bs[0] + 40) / 25) * smooth((_bs[-1] + 40 - gs) / 25)
gd = pd.Series(gd + _w * (np.minimum(gd, np.interp(gs, _bs, _bd) - KEEP) - gd)).rolling(5, center=True, min_periods=1).mean().to_numpy(); gd = np.where((gs > _bs[0] - 14) & (gs < _bs[-1] + 14), np.minimum(gd, np.interp(gs, _bs, _bd) - KEEP), gd)
LIMIT = {team: -max((q for q in _bs - s if q < -1), default=-99) - 4.5 for team, (s, _) in boxes.items()}  # how early the swing may start
ramp = lambda u: (lambda c: c**3 * (10 - 15 * c + 6 * c * c))(np.clip(u, 0, 1)); SWING = {}
for team, (s, _) in boxes.items():
    q = _bs - s; SWING[team] = (min(15.5, -max(q[q < -1], default=-99) - 4.5), min(15.5, min(q[q > 1], default=99) - 4.5))
say("boxes (track vs feed s):", {k: (round(v[0]), round(feed_box.get(k, np.nan))) for k, v in sorted(boxes.items(), key=lambda q: q[1][0])})

# ---------- grid ----------
g_track = {g["position"]: g for g in tr.raw["grid"]}; POLE_S = 93.9
def grid_slot(n):
    p = GRID[n]; g = g_track.get(p)
    if not draft and g: s, d = tr.project(np.array([g["x"]]), np.array([g["z"]])); return float(s[0] - L if s[0] > L / 2 else s[0]), float(d[0])
    return POLE_S - 8.0 * (p - 1), (2.6 if p % 2 else -2.6)

# ---------- distance ----------
line, line_raw = lateral.racing_line(tr); _u = np.arange(0, L, 1.0); _f = lambda d, k: np.hypot(1 - k * d, np.gradient(d))
_pl = _f(line(_u), tr.kappa(_u)); _pp = _f(gd, tr.kappa(gs)); say(f"racing line {_pl.mean() * L:.0f} m long on a {L:.0f} m centreline")
# Added-up wheel speed falls behind on the way from the Strip to turn 16 (13 to 14 m at turns 14 and 15): stop lines and crosswalks in the aerial photo and the FIA drawing
# (research/track/track.md), the position feed of 19 cars, and the slowest point of the corner (9 m too early; 4 to 9 m after the tightest point elsewhere) all say so. Zero at the timing lines.
# The solver works with the wheel speed's own distance; ahead() gives the real place, for the length of the corners here and for the cars below.
from scipy.interpolate import PchipInterpolator
AHEAD = np.array([(0, 0), (3428, 0), (3750, 3.1), (4250, 6.4), (4600, 8.2), (4848, 10.6), (5000, 12.6), (5240, 13.5), (5350, 12.6), (6100, 1.3), (6194.7, 0)], float)
_as = np.arange(0, L, 2.0); _ax, _, _az = tr.world(_as, np.zeros(len(_as))); _ar = np.mod(tr.to_road(_as, _ax, _az)[0], road.L); _ar[0] = 0; _ah = PchipInterpolator(*AHEAD.T)(_ar)
def ahead(s): r = np.mod(s, L); return r + np.interp(r, np.r_[_as, L], np.r_[_ah, 0])
def path_factor(s, inpit):
    r = np.where(inpit, np.mod(s, L), ahead(s)); q = np.where(r > L / 2, r - L, r); return np.where(inpit, np.interp(q, gs, _pp), np.interp(r, _u, _pl, period=L))
K = int(round((TEND - TSTART) * HZ)) + 1; tg = TSTART + np.arange(K) / HZ; N = len(NUMS); M = {}
M = motion.solve_all(D, tr, fwd, lambda n: boxes[TEAM[n]][0], lambda n: None if n == 30 else grid_slot(n)[0], path_factor, say)
se = M.pop("stamp_error"); say("speed stamp error (s), percentiles 5/50/95/99:", np.round(np.percentile(se[se != 0], [5, 50, 95, 99]), 3), f"solved for {(se != 0).mean() * 100:.0f}% of stamps")
dist = np.full((N, K), -1e5)
for i, n in enumerate(NUMS):
    if n != 23: dist[i] = M[n]["dist"]
dist += np.where(dist > 0, ahead(dist) - np.mod(dist, L), 0)  # not on the grid
iA = NUMS.index(23); iL = NUMS.index(30); dist[iA] = boxes["williams"][0] - 5 * L
leave = D[30]["t"][0]; k = tg < leave; s0 = boxes["racingbulls"][0]; kk = np.argmax(tg >= leave + 1.0)
T_LEAVE = leave - 14.0  # Lawson: the feed starts when he is already near pit exit; drive him there from his box at pit-lane speed
u = np.clip((tg - T_LEAVE) / (tg[kk] - T_LEAVE), 0, 1); v1 = (dist[iL, kk + 5] - dist[iL, kk]) * HZ / 5; span = tg[kk] - T_LEAVE; D1 = dist[iL, kk] - s0
h01, h11 = u**2 * (3 - 2 * u), u**3 - u**2; dist[iL, :kk] = np.maximum.accumulate((s0 + D1 * h01 + v1 * span * h11)[:kk])
say("distance solved; car data repeated by radio gaps: " + ", ".join(f"{meta.DRIVERS[n]['code']} {100 * M[n]['stale']:.0f}%" for n in STARTERS)); say("tyre scale:", {n: round(M[n]["scale"], 4) for n in STARTERS}); say("loop anchors dropped:", {n: (M[n]["dropped"], M[n]["anchors"]) for n in STARTERS if M[n]["dropped"]})

# ---------- pit and visibility masks ----------
pit = np.zeros((N, K), bool); visible = np.ones((N, K), bool); visible[iA] = False; stopped = np.zeros((N, K), bool); pitk = np.zeros((N, K))
trips = {n: [] for n in NUMS}
for i, n in enumerate(NUMS):
    if n == 23: continue
    for a, b in ([(-1e9, leave + 9)] if n == 30 else []) + M[n]["pits"]:
        m = (tg >= a) & (tg <= b)
        if m.sum() < 5: continue
        lapn = np.round(dist[i][m][len(dist[i][m]) // 2] / L); rel = dist[i] - lapn * L
        near = (np.abs(tg - np.clip(tg, a, b)) < 12); inside = near & (rel >= gs[0]) & (rel <= gs[-1]); pit[i] |= inside
        blend = near * smooth((rel - gs[0] + 45) / 45) * smooth((gs[-1] + 45 - rel) / 45); pitk[i] = np.maximum(pitk[i], blend); trips[n].append((lapn, inside))
    v = np.gradient(dist[i]) * HZ; stopped[i] = v < 0.25
OUT_T = {}
for n, clear in ((11, "2026-11-22T04:46:54Z"), (41, "2026-11-22T04:46:22Z")):  # recovered during the safety car: hidden once the marshals clear the sector
    i = NUMS.index(n); q = np.where(np.gradient(dist[i]) * HZ > 0.5)[0][-1]; OUT_T[n] = tg[q]; visible[i] = tg < secs([clear])[0]
OUT_T[14] = float(M[14]["stops"][-1][0])  # Alonso: stops in the pit lane at the end of lap 50, before the timing line
inpit = pitk > 0.5
# gaps between cars are measured along the driven line, not along the centreline: on the inside of a hairpin the same angle is a shorter way
_a = np.r_[0, np.cumsum(_pl)] * 1.0; _s = np.r_[_u, L]; _a = _a[:len(_s)]; LA = float(_a[-1]) if len(_a) == len(_s) else 0.0
to_arc = lambda q: np.floor(q / L) * LA + np.interp(np.mod(q, L), _s, _a); from_arc = lambda q: np.floor(q / LA) * L + np.interp(np.mod(q, LA), _a, _s)
arc = lambda q: np.where(inpit if q.shape[1] == K else inpit[:, ::2], np.floor(q / L) * LA + np.mod(q, L), to_arc(q))

# ---------- accidents: hand-drawn paths from the race footage, see incidents.py ----------
_near = np.exp(-0.5 * (np.arange(-240, 241) / 75) ** 2); _open = np.convolve(np.pad((np.abs(tr.kappa(_u)) < 1 / 400).astype(float), 240, mode="wrap"), _near / _near.sum(), "valid"); _open = smooth((_open - 0.55) / 0.45)
def weave(n, s, t):
    """Behind the safety car the drivers swing from side to side on the straights to keep their tyres warm. Estimated: up to 1.8 m each way every 5 to 6 s, with pauses."""
    r = np.random.default_rng(7000 + n); T, P, a, b = r.uniform(5.0, 6.4), r.uniform(38, 60), *r.uniform(0, 6.283, 2)
    return 1.8 * np.interp(s, _u, _open, period=L) * smooth((t - 1965) / 8) * smooth((2798 - t) / 8) * smooth((np.sin(2 * np.pi * t / P + a) + 0.5) / 0.6) * np.sin(2 * np.pi * t / T + b)
def lateral_target(i, n, q, t, pk):
    """Where the car would be with nobody around: racing line with a little wander, or the pit lane with its box."""
    s = np.mod(q, L); room = smooth((tr.wl(s) + tr.wr(s) - 6) / 6); g0 = lateral.margin(tr, s) - 0.05; a, b = -(tr.wr(s) - g0), tr.wl(s) - g0; base = np.clip(line(s) + lateral.variation(n, q, L) * room + weave(n, s, t), np.minimum(a, (a + b) / 2), np.maximum(b, (a + b) / 2))
    rel = np.where(s > L / 2, s - L, s); pp = pit_d(rel); bs, bd = boxes[TEAM[n]]
    for a_, b_, service in (M[n]["stops"] if n != 23 else []) + ([(-1e9, T_LEAVE, True)] if n == 30 else []):
        if not service: continue
        near = (t > a_ - 25) & (t < b_ + 25); f0, f1 = SWING[TEAM[n]]; e0 = QUEUE.get((n, a_), 0.0); s0 = max(e0 - 15, -LIMIT[TEAM[n]]) if e0 else -f0
        pp = pp + (bd - pp) * near * ramp((rel - bs - s0) / (e0 - s0)) * ramp((bs + f1 - rel) / f1)
    return base * (1 - pk) + pp * pk
QUEUE = {}  # a car that creeps up behind its team-mate waits on the box side, out of the lane: (car, start of its own stop) -> metres from the box where it has left the lane
for n in STARTERS:
    i = NUMS.index(n); mate = [m for m in STARTERS if m != n and TEAM[m] == TEAM[n]]; v_ = np.gradient(dist[i]) * HZ
    for a_, b_, service in M[n]["stops"]:
        k = np.where((tg > a_ - 12) & (tg < a_) & (v_ < 8))[0]
        if not service or not len(k) or not mate or not any(a2 < tg[k[0]] + 1.5 < b2 + 1 for a2, b2, w2 in M[mate[0]]["stops"] if w2): continue
        q = dist[i, k[0]]; q = q - np.round(q / L) * L - boxes[TEAM[n]][0]
        if q < -4.5: QUEUE[n, a_] = max(q, 14.0 - LIMIT[TEAM[n]]); say(f"  {meta.DRIVERS[n]['code']} waits behind {meta.DRIVERS[mate[0]]['code']}: slow from {tg[k[0]]:.1f} s, {q:.1f} m before the box, out of the lane at {QUEUE[n, a_]:.1f} m")
incidents.shift(dist, tg); wheel = {n: np.interp(tg, M[n]["ft"], M[n]["fv"]) for n, *_ in incidents.SCRIPT}; scr = np.zeros((N, K), bool); sx, sz, syaw, sd_ = (np.full((N, K), np.nan) for _ in range(4))
for n, (k0, k1, X, Z, Y, stays) in incidents.build(tr, dist, lambda i, n, k: lateral_target(i, n, dist[i, k], tg[k], pitk[i, k]), wheel, tg, say).items():
    i = NUMS.index(n); q = dist[i, k0]; sm, dm = np.zeros(k1 - k0), np.zeros(k1 - k0)
    for j in range(k1 - k0): a, b = tr.refine(X[j:j + 1], Z[j:j + 1], [q]); sm[j], dm[j] = a[0], b[0]; q = a[0]
    w = slice(k0, K) if stays else slice(k0, k1); hold = lambda a: np.r_[a, np.full((K if stays else k1) - k1, a[-1])]
    say(f"  {n}: accident {tg[k0]:.1f}-{tg[k1 - 1]:.1f}, distance changed by up to {np.abs(sm - dist[i, k0:k1]).max():.1f} m, joins at the end within {abs(sm[-1] - dist[i, k1 - 1]):.2f} m" + (" (stays there)" if stays else ""))
    sx[i, w], sz[i, w], syaw[i, w], sd_[i, w], scr[i, w] = hold(X), hold(Z), hold(Y), hold(dm), True; dist[i, w] = hold(np.maximum.accumulate(sm)); dist[i] = np.maximum.accumulate(dist[i])
    stopped[i, w] = np.hypot(np.gradient(sx[i, w]), np.gradient(sz[i, w])) * HZ < 0.25
for n in (11, 41): i = NUMS.index(n); OUT_T[n] = float(tg[np.where(~stopped[i])[0][-1]])

# ---------- pit lane: one car wide beside the crews (10.0-12.9 m from the centreline), so cars that are level there go one behind the other, in the order in which they come out ----------
PW = slice(int((1840 - TSTART) * HZ), int((2150 - TSTART) * HZ)); base = dist[:, PW].copy(); off = np.zeros_like(base); tw = tg[PW]; Kw = len(tw); need = {}; order = {}; ip = inpit[:, PW] & visible[:, PW]
rest = np.full_like(base, np.nan); rest[stopped[:, PW] | scr[:, PW] | ~ip] = 0
for i, n in enumerate(NUMS):  # the official line crossings stay where they are, also in the pit lane
    for tt in M[n]["off"].values() if n != 23 else []:
        q = int(round((tt - tw[0]) * HZ))
        if 1 <= q < Kw - 3: rest[i, q - 1:q + 3] = 0
for rnd in range(12):
    q = np.maximum.accumulate(base + off, axis=1); X, Z, Y = (np.zeros_like(base) for _ in range(3)); bad = 0
    for i, n in enumerate(NUMS):
        if not ip[i].any(): continue
        X[i], _, Z[i] = tr.world(q[i], lateral_target(i, n, q[i], tw, pitk[i, PW])); vx, vz = np.gradient(X[i]) * HZ, np.gradient(Z[i]) * HZ; ok = np.hypot(vx, vz) > 0.8; Y[i] = np.interp(np.arange(Kw), np.where(ok)[0], np.unwrap(np.arctan2(vx, vz)[ok]))
    for i in range(N):
        for j in range(i + 1, N):
            g = q[i] - q[j]; k = np.where(ip[i] & ip[j] & (np.abs(g) < 9))[0]
            if not len(k): continue
            pen = lateral.overlap(X, Z, Y, i, j, k) + 0.12; hot = k[pen > 0]
            for r in np.split(hot, np.where(np.diff(hot) > 2 * HZ)[0] + 1) if len(hot) else []:
                bad += 1; m = need.setdefault((i, j), np.zeros(Kw)); key = next((o for o in order if o[:2] == (i, j) and o[2] - 2 * HZ <= r[0] and o[3] + 2 * HZ >= r[-1]), None)
                if key is None:  # a car that leaves its box waits for the one in the lane; a car that turns into its box goes first
                    g0 = base[i] - base[j]; out = {c: any(tw[r[0]] > b_ - 0.5 and tw[r[0]] < b_ + 5 for a_, b_, sv in M[NUMS[c]]["stops"] if sv) for c in (i, j)}
                    order[i, j, r[0], r[-1]] = float(np.sign(g0[min(r[-1] + HZ, Kw - 1)] if any(out.values()) else g0[max(r[0] - HZ, 0)])); m[r] = np.maximum(m[r], CAR_LENGTH + 0.15)
                else: m[r] = np.where(m[r] > 0, m[r] + 0.25, CAR_LENGTH + 0.15)
    if not bad: break
    E, sg = [], []
    for (i, j), m in need.items():
        for (a_, b_, r0, r1), sd in order.items():
            if (a_, b_) != (i, j): continue
            a, b = max(r0 - 3 * HZ, 0), min(r1 + 3 * HZ, Kw - 1); E.append(dict(i=i, j=j, a=a, b=b, need=m[a:b + 1])); sg.append(sd)
    off, _ = lateral.solve(base, ip, np.zeros_like(base), np.ones(N) * 0.02, np.full_like(base, -99.0), np.full_like(base, 99.0), E, sg, L, HZ, tau=0.8, fixed=rest, sep=1)
dist[:, PW] = np.where(ip | (np.abs(off) > 1e-3), np.maximum.accumulate(base + off, axis=1), dist[:, PW])
say(f"pit lane, one behind the other: {len(order)} meetings, {bad} left; moves (m):", {meta.DRIVERS[n]["code"]: round(float(off[i][np.abs(off[i]).argmax()]), 1) for i, n in enumerate(NUMS) if np.abs(off[i]).max() > 0.05})
say("  order:", [(meta.DRIVERS[NUMS[i]]["code"], "ahead of" if sd > 0 else "behind", meta.DRIVERS[NUMS[j]]["code"], round(float(tw[a]), 1), round(float(tw[b]), 1)) for (i, j, a, b), sd in order.items()])

# ---------- keep nose-to-tail cars a car length apart (the along-track error is 1-2 m, so touching cars are pushed apart, never re-ordered) ----------
da = to_arc(dist); eps_ = lateral.find_episodes(da, visible, LA, HZ, inpit); eps_ = [e for e in eps_ if not e["swap"] and e["gmin"] > 3.4 and e["i"] != iA and e["j"] != iA]
sg = [float(np.sign(e["before"])) for e in eps_]; fixed = np.full((N, K), np.nan)
for i, n in enumerate(NUMS):
    if n == 23: fixed[i] = 0; continue
    for tt in list(M[n]["off"].values()): q = int(round((tt - TSTART) * HZ)); fixed[i, max(0, q - 1):q + 3] = 0
    fixed[i, tg < 0.3] = 0; fixed[i, stopped[i] | scr[i]] = 0
push, it = lateral.solve(da, visible, np.zeros((N, K)), np.ones(N) * 0.05, np.full((N, K), -9.0), np.full((N, K), 9.0), eps_, sg, LA, HZ, tau=0.8, fixed=fixed, sep=lateral.CLEAR_LONG + 0.2)
dist = np.where(np.arange(N)[:, None] == iA, dist, np.maximum.accumulate(from_arc(da + push), axis=1)); say(f"nose-to-tail push: {len(eps_)} cases, largest move {np.abs(push).max():.2f} m")

# ---------- sideways ----------
def seen_offset(i, n, q, t, pk):
    """Offset from the normal line that brings the car to the places read in the footage (seen.json), faded in and out over 2.5 s; and where it applies."""
    from scipy.interpolate import PchipInterpolator
    out, on, cut = np.zeros(len(t)), np.zeros(len(t), bool), np.zeros(len(t), bool); base = lambda x: np.interp(x, t, lateral_target(i, n, q, t, pk))
    wide = []
    for g in incidents.SEEN["wide"]:  # laps that race control deleted: the whole car is beyond the white line there
        if incidents.CAR[g["car"]] != n: continue
        q0 = (g["lap"] - 1) * L + float(tr.of_road(g["s"])); x = float(np.interp(q0, q, t)); at = np.array([np.mod(q0, L)]); right = g["side"] == "right"; line_, wall_ = (tr.wr(at)[0], tr.wallR(at)[0]) if right else (tr.wl(at)[0], tr.wallL(at)[0])
        place = min(line_ + CAR_WIDTH / 2 + 0.45, wall_ - 1.45); wide.append(dict(car=g["car"], keys=[[x, -place if right else place]]))
        if t is t5: say(f"  {g['car']} lap {g['lap']} {g['corner']}: off the road at {x:.1f} s, {place:.1f} m to the {g['side']}, white line {line_:.1f}, wall {wall_:.1f}" + ("" if place > line_ + CAR_WIDTH / 2 else " (no room for the whole car)"))
    for g in incidents.SEEN["across"] + wide:
        if incidents.CAR[g["car"]] != n: continue
        a = np.array(g["keys"]); x, y = a[:, 0], a[:, 1] - base(a[:, 0]); first = (0.0, grid_slot(n)[1] - float(base(0.0))) if x[0] < 6 else (x[0] - 2.5, 0.0)
        m = (t >= first[0]) & (t <= x[-1] + 2.5); out[t < first[0]] += first[1]; out[m] += PchipInterpolator(np.r_[first[0], x, x[-1] + 2.5], np.r_[first[1], y, 0.0])(t[m]); on |= (t >= x[0] - 0.5) & (t <= x[-1] + 0.5)
        for x_ in x[np.abs(a[:, 1]) > 7]: cut |= np.abs(t - x_) < 0.8  # here the car really cuts or runs wide
    return out, on, cut
S5 = slice(0, K, 2); H5 = HZ // 2; d5 = dist[:, S5]; t5 = tg[S5]; K5 = len(t5)
target = np.zeros((N, K5)); seen_ = np.zeros((N, K5)); near = np.zeros((N, K5), bool); lo = np.zeros((N, K5)); hi = np.zeros((N, K5)); fix = np.full((N, K5), np.nan)
for i, n in enumerate(NUMS):
    s = np.mod(d5[i], L); pk = pitk[i, S5]; target[i] = lateral_target(i, n, d5[i], t5, pk); g0 = lateral.margin(tr, s) - 0.05; seen, on, cut = seen_offset(i, n, d5[i], t5, pk); norm = target[i].copy(); target[i] += seen; w = on & ~cut & (t5 > 1); target[i, w] = np.clip(target[i, w], -(tr.wr(s) - g0)[w], (tr.wl(s) - g0)[w]); seen_[i], near[i] = target[i] - norm, on; on = cut
    lo[i], hi[i] = np.where(pk > 0, -60, np.where(on, np.minimum(-(tr.wr(s) - g0), target[i]), -(tr.wr(s) - g0))), np.where(pk > 0, 60, np.where(on, np.maximum(tr.wl(s) - g0, target[i]), tr.wl(s) - g0)); fix[i] = np.where(pk > 0.02, target[i], np.nan)
    if n not in (30, 23): fix[i, t5 <= 0.1] = grid_slot(n)[1]; lo[i, t5 < 1] = -9; hi[i, t5 < 1] = 9
    m = scr[i, S5]; lo[i], hi[i], fix[i] = np.where(m, -60, lo[i]), np.where(m, 60, hi[i]), np.where(m, sd_[i, S5], fix[i])
target[iA] = boxes["williams"][1]; fix[iA] = target[iA]
ws = np.mod(d5, L); free_ = (pitk[:, S5] > 0) | scr[:, S5] | (np.array(NUMS) == 23)[:, None] | (t5 < 1)[None]; walls = (np.where(free_, -99.0, -(tr.wallR(ws) - 1.30)), np.where(free_, 99.0, tr.wallL(ws) - 1.30))
a5 = arc(d5); eps5 = lateral.find_episodes(a5, visible[:, S5], LA, H5, inpit[:, S5]); eps5 = [e for e in eps5 if iA not in (e["i"], e["j"])]
def crossings(eps):
    """Where the footage shows two cars changing sides during one long meeting: split it where they are furthest apart, one behind the other."""
    out = []
    for e in eps:
        k = np.arange(e["a"], e["b"] + 1); g = target[e["i"], k] - target[e["j"], k]; gap = np.abs(a5[e["i"], k] - a5[e["j"], k]); q = np.where(near[e["i"], k] & near[e["j"], k] & (np.abs(g) > 1.2))[0]; cut = []
        for u, v in zip(q, q[1:]):
            if g[u] * g[v] < 0:
                m = np.arange(max(u - 5, 1), min(v + 6, len(k) - 1)); c = int(m[np.argmax(gap[m])])
                if gap[c] > lateral.CLEAR_LONG and (not cut or c - cut[-1] > 3): cut.append(c)
        ends = [0] + [c for c in cut] + [len(k)]
        for u, v in zip(ends, ends[1:]):
            if v > u: out.append(dict(e, a=int(k[u]), b=int(k[v - 1]), extra=np.zeros(v - u)))
        if cut: say(f"  {meta.DRIVERS[NUMS[e['i']]]['code']} and {meta.DRIVERS[NUMS[e['j']]]['code']} change sides at", [round(float(t5[k[c]]), 1) for c in cut])
    return out
eps5 = crossings(eps5); sides = meta.choose_sides(eps5, d5, t5, tr, NUMS, L)
for q, e in enumerate(eps5):  # both cars placed by the footage: the sides follow from the places
    k = np.arange(e["a"], e["b"] + 1); k = k[near[e["i"], k] & near[e["j"], k] & (np.abs(a5[e["i"], k] - a5[e["j"], k]) < 6)]
    if not len(k): continue
    g = target[e["i"], k] - target[e["j"], k]; w = (6.2 - np.abs(a5[e["i"], k] - a5[e["j"], k])) ** 2 * (np.abs(g) > 1.2); diff = float((g * w).sum() / max(w.sum(), 1e-9)); sd = 1 if diff > 0 else -1
    if abs(diff) < 0.4: continue
    if e.get("how") == "sourced" and sides[q] != sd: say(f"  footage readings and the note on the pass disagree: {NUMS[e['i']]} {NUMS[e['j']]} at {t5[e['a']]:.1f}, readings used")
    sides[q] = sd; e["how"] = "sourced"; e["locked"] = True
for q, e in enumerate(eps5):  # beside a car in an accident: on the side where that car is not, unless the footage says otherwise
    k = np.arange(e["a"], e["b"] + 1); si, sj = scr[e["i"], S5][k], scr[e["j"], S5][k]; e["both"] = bool((si & sj).any())
    if e.get("how") != "sourced" and (si ^ sj).any(): g = si ^ sj; diff = np.where(si, sd_[e["i"], S5][k], target[e["i"], k]) - np.where(sj, sd_[e["j"], S5][k], target[e["j"], k]); sides[q] = 1 if diff[g].mean() > 0 else -1
solve_ = lambda: lateral.solve(a5, visible[:, S5], target, np.ones(N), lo, hi, eps5, sides, fixed=fix, L=LA, hz=H5, tau=1.0, walls=walls)[0]
for rnd in range(12):
    d = solve_(); vio = lateral.violations(d, a5, eps5, sides, LA); real = np.zeros(len(eps5))
    x5, _, z5 = tr.world(d5, d); vx, vz = np.gradient(x5, axis=1), np.gradient(z5, axis=1); yw = np.arctan2(vx, vz)
    for i in range(N):
        ok = np.hypot(vx[i], vz[i]) > 0.3
        if ok.any(): yw[i] = np.interp(np.arange(K5), np.where(ok)[0], np.unwrap(yw[i][ok]))
    m5 = scr[:, S5]; x5, z5, yw = np.where(m5, sx[:, S5], x5), np.where(m5, sz[:, S5], z5), np.where(m5, syaw[:, S5], yw)
    for q, e in enumerate(eps5):  # the boxes in the world, with their true headings, decide how much room is needed
        k = np.arange(e["a"], e["b"] + 1); pen = lateral.overlap(x5, z5, yw, e["i"], e["j"], k)
        for f in (0.25, 0.5, 0.75):  # also between the samples
            h = np.arange(max(e["a"] - 1, 0), min(e["b"] + 1, K5 - 1)); mid = lateral.overlap(*(np.array([(1 - f) * w[c][h] + f * w[c][h + 1] for c in (e["i"], e["j"])]) for w in (x5, z5, yw)), 0, 1, np.arange(len(h)))
            for g_ in (h, h + 1): ok = (g_ >= e["a"]) & (g_ <= e["b"]); np.maximum.at(pen, g_[ok] - e["a"], mid[ok])
        pen = pen + 0.08; pen = np.where(m5[e["i"], k] & m5[e["j"], k], -1, pen); real[q] = pen.max()
        if real[q] > 0.03: grow = pd.Series(np.where(pen > 0.0, pen + 0.12, 0)).rolling(5, center=True, min_periods=1).max().to_numpy(); e["extra"] = np.minimum(e["extra"] + grow, 2.6)
    say(f"side by side, pass {rnd}: {len(eps5)} pairs alongside, {(real > 0.05).sum()} touching, deepest {real.max():.2f} m")
    if not (real > 0.05).any(): break
    if rnd in (1, 4, 7, 9) and (vio > 0.05).any(): sides, changed = lateral.repair(d, vio, a5, visible[:, S5], target, lo, hi, eps5, sides, fix, LA, H5, seed=rnd, walls=walls); say(f"  other sides tried in {changed} knots")
vio = real
from scipy.interpolate import CubicSpline
dev = d - target + seen_; lat = np.zeros((N, K))  # the solved deviation is smooth in time; the line itself is evaluated at full rate
for i, n in enumerate(NUMS): lat[i] = CubicSpline(t5, dev[i])(tg) + lateral_target(i, n, dist[i], tg, pitk[i])

# ---------- the speed over the ground against the measured speed ----------
# in the hairpins a car that is off the usual line drives a longer or shorter way than the distance curve assumes; it may move along the lap by a metre or two so that both speeds agree. A car beside
# another one may do so as well, but not where the move would make the two touch: those seconds are held and the rest is solved again
from scipy.linalg import solveh_banded
ar = to_arc(dist); shut = np.zeros((N, K), bool); moved = np.zeros((N, K)); base0 = dist.copy(); near11 = []
for i in range(N):
    for j in range(N):
        if j != i: g = np.abs((ar[i] - ar[j] + LA / 2) % LA - LA / 2); w = (g < 11) & visible[j] & visible[i]; shut[i] |= w
        if j > i and w.any() and iA not in (i, j): near11.append((i, j, np.where(w)[0]))
side_of = lambda i, q: CubicSpline(t5, dev[i])(tg) + lateral_target(i, NUMS[i], q, tg, pitk[i])
def placed(i, q):
    x, _, z = tr.world(q, side_of(i, q)); vx, vz = np.gradient(x) * HZ, np.gradient(z) * HZ; ok = np.hypot(vx, vz) > 0.8; y = np.interp(np.arange(K), np.where(ok)[0], np.unwrap(np.arctan2(vx, vz)[ok])) if ok.any() else np.zeros(K)
    m = scr[i]; return np.where(m, sx[i], x), np.where(m, sz[i], z), np.where(m, syaw[i], y)
def settle(i, hold):
    n = NUMS[i]; pin = hold | scr[i] | (pitk[i] > 0) | stopped[i] | ~visible[i] | (tg < 8); old = np.interp(tg, M[n]["ft"], np.asarray(M[n]["p"]["stale"] | M[n]["p"]["frozen"], float)[np.clip(np.searchsorted(M[n]["p"]["bt"], M[n]["ft"]), 0, len(M[n]["p"]["bt"]) - 1)]) > 0.01
    for tt in M[n]["off"].values(): q = int(round((tt - TSTART) * HZ)); pin[max(0, q - 2):q + 3] = True
    vm = np.interp(tg, M[n]["ft"], M[n]["fv"]); w = np.where(old, 1e-3, 1.0); mv = np.zeros(K)
    for rnd in range(3):
        q = base0[i] + mv; x, _, z = tr.world(q, side_of(i, q)); vw = np.hypot(np.gradient(x), np.gradient(z)) * HZ; e = np.clip(vm - vw, -8, 8); e = 0.5 * (e[1:] + e[:-1]); ww = np.minimum(w[1:], w[:-1])
        # least squares: change of the shift = speed error, shift itself small (forgotten over about 4 s), smooth, zero where pinned
        A = np.zeros((3, K)); A[2] = 0.12 + np.where(pin, 1e6, 0); A[2, 1:] += ww * HZ**2 / 100; A[2, :-1] += ww * HZ**2 / 100; A[1, 1:] -= ww * HZ**2 / 100; c4 = 4.0; A[2, 1:-1] += 4 * c4; A[2, :-2] += c4; A[2, 2:] += c4; A[1, 1:-1] -= 2 * c4; A[1, 2:] -= 2 * c4; A[0, 2:] += c4
        r = np.zeros(K); r[1:] += ww * e * HZ / 100; r[:-1] -= ww * e * HZ / 100; mv = np.where(pin, 0, mv + 0.7 * solveh_banded(A, r))
    return mv
WP = [placed(i, dist[i]) for i in range(N)]; PX, PZ, PY = (np.array([w[c] for w in WP]) for c in range(3)); first = {(i, j): lateral.overlap(PX, PZ, PY, i, j, k) for i, j, k in near11}
hold = np.zeros((N, K), bool); todo = [i for i, n in enumerate(NUMS) if n not in (23, 30)]
for rnd in range(8):
    for i in todo: moved[i] = settle(i, hold[i]); PX[i], PZ[i], PY[i] = placed(i, np.maximum.accumulate(base0[i] + moved[i]))
    again, bad = set(), 0
    for i, j, k in near11:
        pen = lateral.overlap(PX, PZ, PY, i, j, k); hot = k[(pen > -0.02) & (pen > first[i, j] + 0.01)]
        for r in np.split(hot, np.where(np.diff(hot) > HZ)[0] + 1) if len(hot) else []:
            bad += 1; w = int((1.0 + 1.5 * rnd) * HZ)
            for c in (i, j): hold[c, max(0, r[0] - w):r[-1] + w] = True; again.add(c)
    say(f"speed over the ground, round {rnd}: {bad} places where the move would make two cars touch"); todo = [i for i in again if NUMS[i] not in (23, 30)]
    if not bad: break
for i, n in enumerate(NUMS):
    if n not in (23, 30): dist[i] = np.maximum.accumulate(base0[i] + moved[i]); lat[i] = side_of(i, dist[i])
say(f"speed over the ground: cars moved along by up to {np.abs(moved).max():.1f} m, p99 {np.percentile(np.abs(moved[moved != 0]), 99):.2f} m; held beside another car for {hold.sum() / HZ:.0f} s of {shut.sum() / HZ:.0f} s")

# ---------- world pose ----------
pose = np.zeros((4, N, K)); vel = np.zeros((N, K)); rd, rl = np.zeros((N, K)), np.zeros((N, K)); lines = {1: road.raw["sectors"][0], 2: road.raw["sectors"][1], 3: road.L}
from scipy.interpolate import PchipInterpolator
for i, n in enumerate(NUMS):
    for turn in range(4):  # the official lines are drawn across the published centreline: nudge the car until it crosses them at the official time
        x, y, z = tr.world(dist[i], lat[i]); rd[i], rl[i] = tr.to_road(dist[i], x, z)
        if n == 23: break
        ot = np.array(list(M[n]["off"].values())); od = np.array([(k - 1) * road.L + lines[q] for k, q in M[n]["off"]]); k = np.argsort(ot); ot, od = ot[k], od[k]; i0, a0 = motion.cr_weights(ot); e = od - sum(rd[i, i0 + j] * a0[:, j] for j in range(4))
        if np.abs(e).max() < 2e-4: break
        dist[i] = np.maximum.accumulate(dist[i] + PchipInterpolator(np.r_[-20, 0, ot, ot[-1] + 20, TEND + 50], np.r_[0, 0, e, 0, 0])(tg))
    vx, vz = np.gradient(x) * HZ, np.gradient(z) * HZ; v = np.hypot(vx, vz); yaw = np.arctan2(vx, vz); ok = v > 0.8
    if not ok.any():
        _, _, _, lx, lz = tr.frame(dist[i]); yaw = np.arctan2(-lz, lx)
    else:
        yaw = np.unwrap(yaw[ok]); yaw = np.interp(np.arange(K), np.where(ok)[0], yaw); g_ = np.exp(-0.5 * (np.arange(-10, 11) / (0.07 * HZ)) ** 2); yaw = np.convolve(np.pad(yaw, 10, mode="edge"), g_ / g_.sum(), "valid")  # the body of a car turns a little later and softer than its path (0.07 s, estimated)
    if scr[i].any():  # accident: the drawn path and heading, joined to the normal motion at both ends
        k = np.where(scr[i])[0]; a, b = k[0], k[-1]; r0, r1 = smooth(1 - np.arange(len(k)) / 12), smooth(1 - np.arange(len(k))[::-1] / 12); ends = lambda n_, s_: (n_[a] - s_[a]) * r0 + ((n_[b] - s_[b]) * r1 if b < K - 1 else 0)
        say(f"  {n}: accident path meets the normal motion within {np.hypot(x[a] - sx[i, a], z[a] - sz[i, a]):.2f} m at the start" + (f", {np.hypot(x[b] - sx[i, b], z[b] - sz[i, b]):.2f} m at the end" if b < K - 1 else ""))
        X, Z = x.copy(), z.copy(); X[k], Z[k] = sx[i, k] + ends(x, sx[i]), sz[i, k] + ends(z, sz[i]); x, z = X, Z; rd[i, k], rl[i, k] = tr.to_road(dist[i, k], x[k], z[k]); rd[i] = np.maximum.accumulate(rd[i])
        Y = syaw[i, k] + 2 * np.pi * np.round((yaw[a] - syaw[i, a]) / (2 * np.pi)); w = smooth(np.minimum(np.arange(len(k)), len(k) if b == K - 1 else np.arange(len(k))[::-1]) / 5); after = 2 * np.pi * np.round((Y[-1] - yaw[b]) / (2 * np.pi)) if b < K - 1 else 0; yaw[b + 1:] += after
        near = yaw[k] + np.where(np.arange(len(k)) > len(k) // 2, after, 0); yaw[k] = Y * w + near * (1 - w); v = np.hypot(np.gradient(x), np.gradient(z)) * HZ
    pose[:, i] = x, y, z, yaw; vel[i] = v
for i, n in enumerate(NUMS):  # exact heading on the grid
    if n in (30, 23): continue
    y0 = g_track[GRID[n]]["yaw"]; y0 += 2 * np.pi * np.round((pose[3, i, 0] - y0) / (2 * np.pi)); w = smooth((tg - 0.0) / 1.6); pose[3, i] = y0 * (1 - w) + pose[3, i] * w
smooth_ = dict(tr=tr, L=L, dist=dist); dist, lat, L = np.maximum.accumulate(rd, axis=1), rl, road.L; say("poses done, back on the published centreline")
ctx = dict(tr=road, S=smooth_, L=L, K=K, N=N, tg=tg, dist=dist, lat=lat, pose=pose, vel=vel, pit=pit, visible=visible, stopped=stopped, M=M, D=D, line=line, boxes=boxes, trips=trips, eps5=eps5, sides=sides, t5=t5, OUT_T=OUT_T, T_LEAVE=T_LEAVE, draft=draft, say=say, pit_d=pit_d, gs=gs, med=med, vio=vio, scr=scr)
import output; output.write(ctx); say("written")
