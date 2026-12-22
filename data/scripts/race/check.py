# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pandas", "scipy"]
# ///
"""Tests the published files (not the pipeline's internals) and prints a table.   uv run data/scripts/race/check.py [-v]"""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *
from incidents import CONTACT, WINDOWS

V = "-v" in sys.argv
race = json.loads((OUT / "race.json").read_text()); blob = (OUT / "telemetry.bin").read_bytes(); tr = Track(); L = tr.L
nums = [d["number"] for d in race["drivers"]]; N = len(nums); code = {d["number"]: d["code"] for d in race["drivers"]}; ch, hz = {}, {}
for c in race["channels"]:
    ty = {"f32": "<f4", "i16": "<i2", "u16": "<u2", "u8": "u1"}[c["type"]]; hz[c["name"]] = c["hz"]
    ch[c["name"]] = np.array([np.frombuffer(blob, ty, c["count"], c["offset"] + i * c["stride"]) for i in range(N)]).astype(float) * c["scale"]
t0, H = race["tStart"], hz["x"]; K = ch["x"].shape[1]; tg = t0 + np.arange(K) / H
flags = np.repeat(ch["flags"], H // hz["flags"], axis=1)[:, :K].astype(int); pit, still, vis = (flags & 1) > 0, (flags & 2) > 0, (flags & 4) > 0
x, z, yaw, d, dist = ch["x"], ch["z"], np.unwrap(ch["yaw"], axis=1), ch["d"], ch["dist"]
rows, bad = [], 0
def row(name, value, limit, ok, note=""):
    global bad
    bad += not ok; rows.append((name, value, limit, "ok" if ok else "FAIL", note))
def cr(a, t):
    """The cubic interpolation the site uses."""
    f = (np.asarray(t) - t0) * H; i = np.clip(np.floor(f).astype(int), 1, K - 3); u = f - i; p0, p1, p2, p3 = a[i - 1], a[i], a[i + 1], a[i + 2]
    return p1 + 0.5 * u * (p2 - p0 + u * (2 * p0 - 5 * p1 + 4 * p2 - p3 + u * (3 * (p1 - p2) + p3 - p0)))
def crossing(i, target, guess):
    lo, hi = guess - 3.0, guess + 3.0
    for _ in range(45):
        m = (lo + hi) / 2
        if cr(dist[i], m) < target: lo = m
        else: hi = m
    return (lo + hi) / 2
S = lambda a, w: np.array([np.convolve(q, np.ones(w) / w, "same") for q in a])
where = lambda i, k: f"{code[nums[i]]} t={tg[k]:.1f}"
peak = lambda a: np.unravel_index(np.argmax(a), a.shape)

# ---------- official times ----------
err, C = [], {}
for i, n in enumerate(nums):
    if n == 23: continue
    for (k, ln), tt in official(n).items():
        if ln == 3: C[n, k] = crossing(i, k * L, tt); err.append(abs(C[n, k] - tt))
lt = []
for (n, k), r in LAPS.set_index(["driver_number", "lap_number"]).iterrows():
    if (n, k) in C and (n, k - 1) in C and r.lap_duration == r.lap_duration: lt.append(abs(C[n, k] - C[n, k - 1] - r.lap_duration))
row("Lap time vs official, max", f"{max(lt) * 1e3:.1f} ms", "10 ms", max(lt) < 0.010, f"{len(lt)} laps")
row("Finish-line crossing vs official, max", f"{max(err) * 1e3:.1f} ms", "10 ms", max(err) < 0.010, f"{len(err)} crossings")
wrong = 0
for k in range(1, 51):
    a = [n for n in nums if (n, k) in C]; wrong += sorted(a, key=lambda n: C[n, k]) != sorted(a, key=lambda n: official(n)[k, 3])
row("Laps with a wrong order at the line", str(wrong), "0", wrong == 0, "50 laps")
fin = [n for n in nums if (n, 50) in C]; w = max(abs(C[n, 50] - C[3, 50] - RESULT[n]["gap_to_leader"] + POST_PENALTY.get(n, 0)) for n in fin)
row("Winner's time", f"{C[3, 50]:.3f} s", "5259.624", abs(C[3, 50] - 5259.624) < 0.005)
row("Final gaps, max error", f"{w * 1e3:.1f} ms", "10 ms", w < 0.010, f"{len(fin)} finishers")
end = [nums[i] for i in np.argsort(ch["position"][:, -1])]; row("Final classification", "matches" if end == NUMS else "differs", "official", end == NUMS)
P = sorted((float(secs([r["date"]])[0]), r["driver_number"], r["position"]) for r in load("position")); cur, ip, agree, tot = {}, 0, 0, 0
for t in np.arange(20, 5250, 5.0):
    while ip < len(P) and P[ip][0] <= t: cur[P[ip][1]] = P[ip][2]; ip += 1
    q = ch["position"][:, int((t - t0) * hz["position"])]
    for i, n in enumerate(nums):
        if n not in (23, 11, 41): agree += abs(q[i] - cur.get(n, 0)) < 0.5; tot += 1
row("Live order equal to the F1 position feed", f"{100 * agree / tot:.1f} %", "> 85 %", agree / tot > 0.85, "the feed lags a few seconds")

# ---------- motion ----------
vx, vz = np.gradient(x, axis=1) * H, np.gradient(z, axis=1) * H; v = np.hypot(vx, vz)
sp = np.array([np.interp(tg, t0 + np.arange(ch["speed"].shape[1]) / hz["speed"], q) for q in ch["speed"]])
acc = np.zeros((N, K), bool)  # seconds drawn from the race footage (accidents): wheel speed and distance along the lap do not describe the movement there
for n, a, b in WINDOWS: acc[nums.index(n)] |= (tg >= a) & (tg <= b)
run = vis & (tg > 0) & (tg < tg[-1] - 1) & ~acc; dv = np.where(run, np.abs(v * 3.6 - sp), 0); p99 = np.percentile(dv[run], 99); i, k = peak(dv)
row("Movement speed vs speed channel, p99", f"{p99:.1f} km/h", "8", p99 < 8, f"median {np.median(dv[run]):.1f} km/h"); row("Movement speed vs speed channel, max", f"{dv.max():.0f} km/h", "30", dv.max() < 30, where(i, k))
lag = []
for i, n in enumerate(nums):
    m = run[i] & (tg > 30) & (sp[i] > 60)
    if m.sum() < 1000: continue
    e = [np.mean((np.interp(tg[m] + s, tg, sp[i]) - v[i, m] * 3.6) ** 2) for s in np.arange(-0.4, 0.41, 0.02)]; lag.append((abs(np.arange(-0.4, 0.41, 0.02)[np.argmin(e)]), code[n]))
row("Time offset speed channel vs movement, max car", f"{max(lag)[0]:.2f} s", "0.04 s", max(lag)[0] <= 0.041, max(lag)[1])
i, k = peak(np.where(run, v, 0)); row("Highest movement speed", f"{v[i, k] * 3.6:.0f} km/h", "365", v[i, k] * 3.6 < 365, f"{where(i, k)}; feed max {sp.max():.0f}")
a = np.gradient(S(v, 3), axis=1) * H; aa = np.where(run, a, 0)
i, k = peak(-aa); row("Hardest braking", f"{-aa.min() / 9.81:.1f} g", "6 g", aa.min() > -6 * 9.81, where(i, k)); i, k = peak(aa); row("Hardest acceleration", f"{aa.max() / 9.81:.1f} g", "2.5 g", aa.max() < 2.5 * 9.81, where(i, k))
j = np.abs(np.gradient(a, axis=1)[run]) * H; row("Forward jerk, p99.9", f"{np.percentile(j, 99.9):.0f} m/s3", "250", np.percentile(j, 99.9) < 250)
yr = np.gradient(yaw, axis=1) * H; la = yr * v; fast = run & ~pit & (v > 15); q = np.percentile(np.abs(la[fast]), 99.9) / 9.81; row("Cornering, p99.9", f"{q:.1f} g", "6 g", q < 6)
q = np.percentile(np.abs((np.gradient(S(la, 3), axis=1) * H)[fast]), 99.9); row("Sideways jerk, p99.9", f"{q:.0f} m/s3", "250", q < 250)
slip = np.abs((np.arctan2(vx, vz) - yaw + np.pi) % (2 * np.pi) - np.pi)[run & (v > 5)]; q = np.degrees(np.percentile(slip, 99.9)); row("Heading vs path, p99.9", f"{q:.2f} deg", "1", q < 1)
q = np.degrees(np.percentile(np.abs(yr - S(yr, 11))[fast], 99)); row("Heading wobble faster than 1 Hz, p99", f"{q:.1f} deg/s", "8", q < 8)

# ---------- overlaps: rotated boxes, separating axes ----------
hits, crash = [], []; fx, fz = np.sin(yaw), np.cos(yaw); hl, hw = CAR_LENGTH / 2, CAR_WIDTH / 2
for i in range(N):
    for q in range(i + 1, N):
        dx, dz = x[q] - x[i], z[q] - z[i]; m = np.where(vis[i] & vis[q] & (dx * dx + dz * dz < 36))[0]
        if len(m) == 0: continue
        pen = np.full(len(m), 9.0)
        for u in (i, q):
            for ax, az in ((fx[u, m], fz[u, m]), (fz[u, m], -fx[u, m])):
                r = sum(hl * np.abs(fx[w, m] * ax + fz[w, m] * az) + hw * np.abs(fz[w, m] * ax - fx[w, m] * az) for w in (i, q)); pen = np.minimum(pen, r - np.abs(dx[m] * ax + dz[m] * az))
        b = m[pen > 0.05]
        for e in np.split(b, np.where(np.diff(b) > 5)[0] + 1) if len(b) else []:
            if any({nums[i], nums[q]} == {a_, b_} and tg[e[0]] >= t_ - 0.5 and tg[e[-1]] <= u_ for a_, b_, t_, u_ in CONTACT): crash.append((pen[np.isin(m, e)].max(), f"{code[nums[i]]}-{code[nums[q]]} t={tg[e[0]]:.1f}")); continue
            hits.append((pen[np.isin(m, e)].max(), len(e) / H, code[nums[i]], code[nums[q]], tg[e[0]], bool(pit[i, e[0]] or pit[q, e[0]])))
hits.sort(reverse=True)
for name, hh in (("Cars touching on track (> 5 cm)", [h for h in hits if not h[5]]), ("Cars touching in the pit lane", [h for h in hits if h[5]])):
    row(name, f"{len(hh)} cases, {sum(h[1] for h in hh):.1f} s", "0", not hh, f"deepest {hh[0][0]:.2f} m {hh[0][2]}-{hh[0][3]} t={hh[0][4]:.1f}" if hh else "")

row("Depth of the two real collisions", f"{max(crash)[0]:.2f} m" if crash else "none", "0.35 m", not crash or max(crash)[0] < 0.35, max(crash)[1] if crash else "")

# ---------- road edges, pits, files ----------
s = np.mod(dist, L); m = vis & ~pit & (tg > 0)
_, _, _, lx, lz = tr.frame(s); al, ac = -lz * fx + lx * fz, lx * fx + lz * fz; kap = tr.kappa(s); gapw = np.full((N, K), 9.0)  # al, ac: heading along and across the road
for u, w in ((hl, hw), (hl, -hw), (-hl, hw), (-hl, -hw)):  # the four corners of the body, against the wall where that corner is
    fa, fc = u * al - w * ac, u * ac + w * al; sc_ = s + fa / np.clip(1 - kap * d, 0.4, 2); dc = d + fc - kap * fa**2 / 2; gapw = np.minimum(gapw, np.minimum(tr.wallL(sc_) - dc, tr.wallR(sc_) + dc))
q = np.where(m & ~acc, gapw, 9); i, k = peak(-q); row("Smallest gap from the body to a wall", f"{q.min():.2f} m", "> 0.1 m", q.min() > 0.1, where(i, k)); row("Samples with a body through a wall", f"{int((q < 0).sum())} of {int((m & ~acc).sum())}", "0", not (q < 0).any())
q = np.where(m & acc, gapw, 9); i, k = peak(-q); row("The same in the real accidents", f"{q.min():.2f} m", "> -0.3 m", q.min() > -0.3, where(i, k))
m &= ~acc
out_ = -(np.minimum(tr.wl(s) - d, tr.wr(s) + d) - hw); kerb = np.zeros(s.shape, bool)  # the pole car runs over the kerbs and lines there too (corner_line.json: its middle was less than 1.2 m from the line)
for q in json.loads((HERE / "corner_line.json").read_text())["corners"]:
    e = [float(true_s(a)) for a, _, v in q["points"] if v < 1.2]
    if e: kerb |= (s > min(e) - 25) & (s < max(e) + 25)
over, on = np.mean((out_ > 0.1)[m & ~kerb]), np.mean((out_ > 0.1)[m]); row("Wheel over the white line, away from the kerbs", f"{100 * over:.2f} %", "< 1 %", over < 0.01, f"{100 * on:.2f} % with the kerbs that the pole car used")
OFF = {(44, 12), (27, 8), (6, 31), (27, 34), (18, 39), (63, 46), (55, 46), (51, 50)}  # laps deleted by race control for track limits, apart from the accidents
got = {(NUMS[i], int(dist[i, k] // L) + 1) for i, k in zip(*np.where(m & (out_ > CAR_WIDTH)))}; extra = got - OFF
row("Whole car off the road, against race control", f"{len(got & OFF)} seen, {len(extra)} not recorded", "0", not extra, " ".join(f"{a}/lap {b}" for a, b in sorted(extra)) or f"furthest {np.where(m, out_, 0).max() - CAR_WIDTH:.2f} m clear of the line")
px, _, pz = tr.world(dist, d); e = np.hypot(px - x, pz - z); q = e[vis & ~acc].max(); row("x,z agree with dist,d on this track", f"{q:.2f} m", "0.1 m", q < 0.1, f"in the accidents {e[vis & acc].max():.1f} m: dist never goes back")
q = np.where(vis & acc & (tg < tg[-1] - 1), np.hypot(np.gradient(vx, axis=1), np.gradient(vz, axis=1)) * H / 9.81, 0); i, k = peak(q); row("Hardest movement in the drawn accidents", f"{q.max():.1f} g", "12 g", q.max() < 12, where(i, k))
boxes = {b["team"]: b for b in tr.raw["pit"]["boxes"]}; team = {q["number"]: q["team"] for q in race["drivers"]}
if boxes:
    be = []
    for p in race["pits"]:
        i = nums.index(p["driver"]); k = np.where((tg > p["tIn"]) & (tg < p["tOut"]) & still[i])[0]
        if len(k): b = boxes[team[p["driver"]]]; be.append((np.hypot(x[i, k[-2]] - b["x"], z[i, k[-2]] - b["z"]), code[p["driver"]], p["lap"]))
    row("Pit stops at the team's own box, max error", f"{max(be)[0]:.2f} m", "0.6 m", max(be)[0] < 0.6 and len(be) == len(race["pits"]), f"{len(be)} of {len(race['pits'])} stops")
area = []  # bodies of other teams inside a crew's area: 6 m back to 6 m ahead of the box, 3.7 m right to 7 m left
for b in boxes.values():
    bf = (np.sin(b["yaw"]), np.cos(b["yaw"])); bl = (bf[1], -bf[0]); cx, cz = b["x"] + 1.65 * bl[0], b["z"] + 1.65 * bl[1]
    for i, n in enumerate(nums):
        if team[n] == b["team"]: continue
        k = np.where(vis[i] & (tg > 0) & (np.hypot(x[i] - cx, z[i] - cz) < 14))[0]; pen = np.full(len(k), 9.0); F = (fx[i, k], fz[i, k]); G = (F[1], -F[0])
        if len(k) == 0: continue
        for ax, az in (bf, bl, F, G): pen = np.minimum(pen, 6 * np.abs(bf[0] * ax + bf[1] * az) + 5.35 * np.abs(bl[0] * ax + bl[1] * az) + hl * np.abs(F[0] * ax + F[1] * az) + hw * np.abs(G[0] * ax + G[1] * az) - np.abs((x[i, k] - cx) * ax + (z[i, k] - cz) * az))
        if pen.max() > 0.05: area.append((pen.max(), f"{code[n]} at {b['team']} t={tg[k[pen.argmax()]]:.1f}"))
row("Cars inside another team's crew area", f"{len(area)} cases", "0", not area, f"deepest {max(area)[0]:.2f} m {max(area)[1]}" if area else "")
nan = sum(int(np.isnan(ch[c]).sum()) for c in ("x", "y", "z", "yaw", "dist", "d", "speed")); row("Missing numbers in the motion channels", str(nan), "0", nan == 0)
back = np.diff(dist, axis=1).min(); row("Cars never move backwards", f"{back:.3f} m", ">= -0.04", back >= -0.04)
ev = race["events"]; big = sum(e["importance"] <= 2 for e in ev); row("Events (importance 1-2)", f"{len(ev)} ({big})", "<= 40 shown", big <= 40)

table = [("Check", "Value", "Limit", "Result", "Note")] + rows; W = [max(len(r[c]) for r in table) for c in range(5)]
print("track:", "draft" if tr.raw.get("draft") else "real", f"{L:.1f} m")
for r in table: print("  ".join(c.ljust(w) for c, w in zip(r, W)).rstrip())
print(f"{len(rows) - bad} of {len(rows)} pass")
if V:
    print("\nper car: p99 and max speed difference, best offset"); lg = {c: q for q, c in lag}
    for i, n in enumerate(nums):
        if run[i].any(): print(f"  {code[n]} {np.percentile(dv[i][run[i]], 99):5.1f} {dv[i].max():5.0f}  {lg.get(code[n], 0):.2f}")
    print("largest differences:")
    out = []
    for i, n in enumerate(nums):
        b = np.where(dv[i] > 30)[0]
        for e in np.split(b, np.where(np.diff(b) > 20)[0] + 1) if len(b) else []: k = e[np.argmax(dv[i, e])]; out.append((dv[i, k], f"  {where(i, k)} lap {int(dist[i, k] // L) + 1} s={s[i, k]:.0f} movement {v[i, k] * 3.6:.0f} channel {sp[i, k]:.0f} pit={bool(pit[i, k])}"))
    out.sort(reverse=True); print(f"  {len(out)} places above 30 km/h"); [print(q[1]) for q in out[:40]]
    print("overlaps:"); [print("  %.2f m for %.1f s %s-%s t=%.1f%s" % (*h[:5], " pit" if h[5] else "")) for h in hits[:25]]
sys.exit(bad > 0)
