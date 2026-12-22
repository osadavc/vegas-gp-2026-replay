"""Distance along the lap for every car, on a 10 Hz grid.

What the feed holds (measured on this session):
 * every car's x,y is snapped to one reference line, so only the distance along it is information;
 * some samples carry a time stamp up to 0.14 s wrong, by the same amount for all cars -> solved per stamp;
 * between timing loops the position is integrated from wheel speed and drifts; at each of ~21 loops per lap it snaps back.
So: use increments between samples for the shape, the value just after each loop as an anchor, official sector/lap times as exact.
"""
import numpy as np, pandas as pd
from scipy import sparse
from scipy.linalg import solveh_banded
from common import *

FEED = json.loads((HERE / "feed_line.json").read_text())
MV = Line(np.array(FEED["x"]) / 10, -np.array(FEED["y"]) / 10, True)
# Position of each timing loop on the feed line, found as the places where the drift is reset (last of each cluster).
LOOPS = np.array([249, 385, 624, 1075, 1501, 1645, 1998, 2155, 2260, 2479, 2836, 3170, 3355, 3897, 4192, 4549, 4978, 5307, 5589, 5891, 6119.])
W_LINE = {1: 1652.2, 2: 3367.0, 3: MV.length - 36.9}
# Accidents: here the wheels lock, spin or turn backwards, so the wheel speed says nothing about progress along the lap. The position comes from the next timing loop.
SLIDES = {63: [(4995.8, 5006.0)], 44: [(4035.2, 4037.2), (4038.5, 4048.0)], 16: [(4035.2, 4037.4), (4038.5, 4044.6)], 51: [(1793.8, 1834.0)], 11: [(1793.8, 1798.0)], 41: [(2047.6, 2058.0)]}
SPEED_LAG = 0.05  # car_data stamps are this much later than location stamps (seconds)

def raw_samples():
    """Per car: location (t, w unwrapped, X, Z, on_line) with the shared time-stamp error removed, and speed (t, m/s)."""
    D = {}
    for n in STARTERS:
        a = pd.DataFrame(load(f"location_{n}")); a["t"] = secs(a.date, T0_CAR); a = a[(a.t > TSTART - 12) & (a.t < TEND + 40)]
        a = a[((a.x != 0) | (a.y != 0)) & (a.z > 5900)].drop_duplicates("t")
        b = pd.DataFrame(load(f"car_data_{n}")); b["t"] = secs(b.date, T0_CAR); b = b[(b.t > TSTART - 12) & (b.t < TEND + 40)].drop_duplicates("t")
        X, Z = a.x.to_numpy() / 10, -a.y.to_numpy() / 10; w, d = MV.project(X, Z)
        ok = b.speed < 400
        D[n] = dict(t=a.t.to_numpy(), X=X, Z=Z, w=w, on=d < 3, bt=b.t.to_numpy()[ok], bv=b.speed.to_numpy()[ok] / 3.6, car=b)
    stamps = np.unique(np.concatenate([D[n]["t"] for n in D])); eps = np.zeros(len(stamps))
    for _ in range(4):
        cols = []
        for n, c in D.items():
            on = c["on"]; idx = np.searchsorted(stamps, c["t"][on]); t = c["t"][on] + eps[idx]; w = np.unwrap(c["w"][on], period=MV.length)
            dist = np.r_[0, np.cumsum((c["bv"][1:] + c["bv"][:-1]) / 2 * np.diff(c["bt"]))]
            e = w - np.interp(t, c["bt"], dist); r = e - pd.Series(e).rolling(9, center=True, min_periods=3).median().to_numpy()
            v = np.interp(t, c["bt"], c["bv"]); col = np.full(len(stamps), np.nan); col[idx] = np.where(v > 12, r / np.maximum(v, 1), np.nan); cols.append(col)
        with np.errstate(all="ignore"):
            import warnings; warnings.simplefilter("ignore"); eps += np.nan_to_num(np.nanmedian(np.array(cols), axis=0))
    for c in D.values():
        c["t"] = c["t"] + eps[np.searchsorted(stamps, c["t"])]; k = np.argsort(c["t"], kind="stable")
        for q in ("t", "X", "Z", "w", "on"): c[q] = c[q][k]
        k = np.r_[True, np.diff(c["t"]) > 0.03]
        for q in ("t", "X", "Z", "w", "on"): c[q] = c[q][k]
    return D, np.c_[stamps, eps]

def feed_to_track(track, pins):
    """Smooth monotone map from feed-line distance w to track distance s. The feed line and the true road do not match exactly, so the map is
    pinned at the timing line and both sector lines, whose official times are known."""
    from scipy.interpolate import PchipInterpolator
    F = MV.length; w = np.arange(0, F, 1.0); x, z = MV.at(w); s, d = track.project(x, z); s = np.unwrap(s, period=track.L); s -= np.round((s[0] - w[0]) / track.L) * track.L
    res = s - w * track.L / F; k = np.fft.fftfreq(len(w), 1.0); res = np.real(np.fft.ifft(np.fft.fft(res) * np.exp(-0.5 * (2 * np.pi * k * 25.0) ** 2)))
    W = np.array([W_LINE[q] for q in sorted(pins)]); e = np.interp(W, w, res) + W * track.L / F - np.array([pins[q] for q in sorted(pins)]); e -= np.round(e / track.L) * track.L
    res = res - PchipInterpolator(np.r_[W - F, W, W + F], np.r_[e, e, e])(w); Q, R = np.r_[w, F], np.r_[res, res[:1]]
    return (lambda q: q * track.L / F + np.interp(np.mod(q, F), Q, R)), float(e[-1]), float(np.median(np.abs(d)))

def cr_weights(t):
    """Catmull-Rom interpolation on the output grid: first index and 4 weights (same formula as src/data/telemetry.ts)."""
    f = (np.asarray(t, float) - TSTART) * HZ; i = np.floor(f).astype(int); u = f - i
    return i - 1, np.stack([-0.5 * u**3 + u**2 - 0.5 * u, 1.5 * u**3 - 2.5 * u**2 + 1, -1.5 * u**3 + 2 * u**2 + 0.5 * u, 0.5 * u**3 - 0.5 * u**2], -1)

class Banded:
    """Accumulates least-squares rows with a short span and solves the normal equations."""
    def __init__(self, n, bw): self.n, self.bw = n, bw; self.ab = np.zeros((bw + 1, n)); self.b = np.zeros(n)
    def add(self, first, coef, rhs, w):
        """first: (m,) start column, coef: (m,q), rhs (m,), w (m,) = 1/sigma."""
        c = coef * w[:, None]; r = rhs * w; q = coef.shape[1]
        good = (first >= 0) & (first + q <= self.n); first, c, r = first[good], c[good], r[good]
        for i in range(q):
            np.add.at(self.b, first + i, c[:, i] * r)
            for j in range(i, q): np.add.at(self.ab[self.bw - (j - i)], first + j, c[:, i] * c[:, j])
    def solve(self): return solveh_banded(self.ab, self.b)

def pit_windows(n, c):
    """Intervals where the car is on the pit-lane branch of the feed line: (t_enter, t_exit)."""
    off = (~c["on"]) & (c["t"] > 5); idx = np.where(off)[0]; out = []
    if len(idx):
        for g in np.split(idx, np.where(np.diff(idx) > 6)[0] + 1):
            if len(g) >= 15: out.append((c["t"][g[0]], c["t"][g[-1]]))
    return out

def prepare(n, c, track, fwd):
    """Per-car constants: samples in track distance, official crossings, and which speed samples are stale.
    Where the radio link drops, the feed repeats the last car data (same speed, rpm and throttle) and integrates the position from it."""
    L = track.L; off = official(n); pits = pit_windows(n, c); t = c["t"]; inpit = np.zeros(len(t), bool)
    for a, b in pits: inpit |= (t >= a - 0.01) & (t <= b + 0.01)
    good = c["on"] | inpit; p = dict(n=n, off=off, pits=pits, t=t[good], inpit=inpit[good])
    s = np.mod(fwd(c["w"][good]), L); X, Z = c["X"][good], c["Z"][good]
    if p["inpit"].any(): s[p["inpit"]] = track.project(X[p["inpit"]], Z[p["inpit"]])[0]
    s = np.unwrap(s, period=L); p["line"] = {ln: (L if ln == 3 else fwd(W_LINE[ln]) % L) for ln in (1, 2, 3)}
    p["ot"] = np.array(list(off.values())); p["od"] = np.array([(k - 1) * L + p["line"][ln] for k, ln in off])
    s += np.round(np.median((p["od"] - np.interp(p["ot"], p["t"], s)) / L)) * L
    p["bias"] = float(np.median(np.interp(p["ot"], p["t"], s) - p["od"])); p["s"] = s - np.where(p["inpit"], 0, p["bias"])
    b = c["car"]; ok = (b.speed < 400).to_numpy(); q = b[ok][["speed", "rpm", "throttle"]].to_numpy(); v = c["bv"]
    same = np.r_[False, (np.diff(q, axis=0) == 0).all(axis=1)] & (v > 3.0)
    # a repeated speed that is impossible in that gear (Camara, turn 12, lap 28: 164 km/h in second) is wrong by itself; the samples around it are fine
    fast = v * 3.6 / np.maximum(q[:, 1], 1000) * 1000 > np.array([99, 12.1, 13.9, 17.5, 22.6, 23.0, 25.8, 28.9, 30.3])[np.clip(b[ok]["n_gear"].to_numpy(), 0, 8)] * 1.1
    wrong = fast & (np.r_[False, np.diff(v) == 0] | np.r_[np.diff(v) == 0, False]); v = v.copy(); v[wrong] = np.interp(c["bt"][wrong], c["bt"][~wrong], v[~wrong]); same |= wrong
    run = np.cumsum(np.r_[True, np.diff(v) != 0]); first = np.r_[0, np.where(np.diff(run))[0] + 1][run - 1]; last = np.r_[np.where(np.diff(run))[0], len(v) - 1][run - 1]
    after = np.abs(v[np.minimum(last + 1, len(v) - 1)] - v); held = same & (c["bt"][last] - c["bt"][first] > 0.7) & (after > 3)
    long = (c["bt"][last] - c["bt"][first] > 0.7) & (np.arange(len(v)) > first) & (v > 3.0) & (after > 12); same |= long
    pit_b = np.zeros(len(v), bool)
    for a, w in pits: pit_b |= (c["bt"] >= a - 1) & (c["bt"] <= w + 1)
    frozen = (c["bt"][last] - c["bt"][first] > 3) & (np.arange(len(v)) > first) & (v > 3.0) & (v < 78) & ~pit_b; invalid = (b[ok][["throttle", "brake"]].to_numpy() > 100).any(axis=1) & (np.arange(len(v)) > first) & (v > 3.0) & ~pit_b; frozen |= invalid  # used only where the speed over the ground is matched to the channel (build.py), not in the solver: exactly the same speed for 3 s outside the pit lane, or repeated while throttle or brake read 104 (the feed's mark for no data)  # the speed alone can also stick, seen by the jump at the end
    late = np.r_[False, np.diff(c["bt"]) > 0.7] & (v > 3)  # nothing at all arrived for a while
    step = np.r_[0, np.diff(v)] / np.r_[1, np.maximum(np.diff(c["bt"]), 0.1)]; jump = ((step < -56) | (step > 30)) & (v > 3)
    for i in np.where(jump)[0]:  # impossible change: the samples before it were already old, back to where the change becomes possible (5 g braking, 2.2 g pulling)
        q = i - 1
        while q > 0 and c["bt"][i] - c["bt"][q] < 4 and (v[q] - v[i] > 2 + 48 * (c["bt"][i] - c["bt"][q]) or v[i] - v[q] > 2 + 22 * (c["bt"][i] - c["bt"][q])): same[q] = True; q -= 1
    # racing pace, sector by sector: on a slow lap (safety car, spin, damage) a gap must not be filled with the typical racing speed
    key = sorted(p["ot"]); ln = {float(o): k for k, o in off.items()}; seg = [(a, b, ln[b][1], b - a) for a, b in zip(key[:-1], key[1:])]; med = {q: np.median([w for *_, r, w in seg if r == q]) for q in (1, 2, 3)}
    p["slow"] = [(a, b) for a, b, q, w in seg if w > 1.12 * med[q]] + [(-99.0, min(key))]
    p.update(bt=c["bt"] - SPEED_LAG, bv=v, stale=same, held=held | long, late=late, frozen=frozen); return p

def profile(x, y, L, base=None, bin_=6.0):
    """Typical value of y along the lap. With `base` (the whole field's profile) only the smooth difference from it is this car's own,
    so places where this car nearly always loses the radio link still get a real braking shape."""
    if base is not None: y = y - base(x)
    k = (np.mod(x, L) // bin_).astype(int); n = int(L // bin_) + 1; g = pd.Series(y).groupby(k); m = g.median().reindex(range(n)); m[g.count().reindex(range(n), fill_value=0) < 5] = np.nan
    if base is not None: m = pd.concat([m, m, m]).rolling(15, center=True, min_periods=3).median().iloc[n:2 * n]; own = profile_curve(m, n, L, bin_); return lambda q: base(q) + own(q)
    return profile_curve(m, n, L, bin_)

def profile_curve(m, n, L, bin_):
    m = pd.concat([m, m, m]).interpolate(limit_direction="both").to_numpy()[n:2 * n]
    return lambda q: np.interp(np.mod(q, L) / bin_ - 0.5, np.arange(-1, n + 1), np.r_[m[-1], m, m[0]])

def fill_speed(p, dist, tg, L, ref):
    """Speed with the stale stretches rebuilt from the same car's typical speed at that place on the lap (at racing pace), or a straight line between good values."""
    t, v, good = p["bt"], p["bv"], ~p["stale"]; tg_, vg = t[good], v[good]
    if dist is None or ref is None: return tg_, vg
    extra = [np.arange(tg_[i] + 0.1, tg_[i + 1] - 0.05, 0.1) for i in np.where(np.diff(tg_) > 0.5)[0]]
    if not extra: return tg_, vg
    x = np.concatenate(extra); rx = ref(np.interp(x, tg, dist)); rg = ref(np.interp(tg_, tg, dist)); lin = np.interp(x, tg_, vg)
    i = np.searchsorted(tg_, x) - 1; a, b = tg_[i], tg_[np.minimum(i + 1, len(tg_) - 1)]; e = vg - rg  # the difference at the two ends fades out within about a second
    fade = e[i] * np.exp(-((x - a) / 0.8) ** 2) + e[np.minimum(i + 1, len(tg_) - 1)] * np.exp(-((b - x) / 0.8) ** 2); short = np.interp(x, tg_, e); y = np.maximum(rx + np.where(b - a < 1.5, short, fade), 0)
    slow = np.zeros(len(x), bool)
    for q, w in p["slow"]: slow |= (x >= q) & (x <= w)
    y = np.where(slow, lin, y); T = np.r_[tg_, x]; Y = np.r_[vg, y]; k = np.argsort(T); return T[k], Y[k]

def solve_car(p, track, fwd, box_s, grid_s, pf, dist=None, ref=None, loops=True):
    """Distance from the timing line (lap k ends at k*L) at 10 Hz."""
    L, K = track.L, int(round((TEND - TSTART) * HZ)) + 1; tg = TSTART + np.arange(K) / HZ; t, s, inpit = p["t"], p["s"], p["inpit"]
    ft, fv = fill_speed(p, dist, tg, L, ref); cum = np.r_[0, np.cumsum((fv[1:] + fv[:-1]) / 2 * np.diff(ft))]
    # metres along the driven line instead of the centreline: in a tight corner the inside line is a third shorter, and the feed often sends nothing for a second right there
    u_ = np.arange(0, L + 0.25, 0.5); u_[-1] = L; pu = pf(np.minimum(u_, L - 1e-6), np.zeros(len(u_), bool)); Pu = np.r_[0, np.cumsum((pu[1:] + pu[:-1]) / 2 * np.diff(u_))]; Lp = Pu[-1]
    conv = lambda q, a, b, xa, xb: np.round((q - np.mod(q, a)) / a) * b + np.interp(np.mod(q, a), xa, xb); to_path = lambda q: conv(np.asarray(q, float), L, Lp, u_, Pu); from_path = lambda q: conv(np.asarray(q, float), Lp, L, Pu, u_)
    v = np.interp(t, ft, fv); vo = np.interp(tg, ft, fv); hold = np.interp(t, p["bt"], p["stale"].astype(float)) > 0.01
    ds, dt = np.diff(s), np.diff(t); pred = np.diff(np.interp(t, ft, cum)); bad = hold[1:] | hold[:-1]
    # wheel speed is along the driven path; pf = metres of path per metre of centreline for the racing line or the pit lane
    tf = np.arange(t[0], t[-1] + 0.05, 0.05); pit_f = np.interp(tf, t, inpit.astype(float)) > 0.5; sf = np.interp(tf, t, s) if dist is None else np.interp(tf, tg, dist); per = 1 / pf(sf, pit_f)  # read every 0.05 s, not only where the feed has a sample
    w_ = np.interp(tf, ft, fv) * per; pred = np.diff(np.interp(t, tf, np.r_[0, np.cumsum((w_[1:] + w_[:-1]) / 2) * 0.05]))
    x = np.r_[0, np.cumsum(pred)]; o = np.sort(p["ot"]); gap = np.diff(o); g = (gap < 60) & (np.interp((o[1:] + o[:-1]) / 2, t, inpit.astype(float)) < 0.01)
    od = np.sort(p["od"]); k = scale = float(np.median((np.diff(od) / np.diff(np.interp(o, t, x)))[g & (o[1:] > 110)])); pred = pred * k  # tyre size: one number per car
    dev = ds - pred; C = x * k
    acc = np.minimum(np.abs(np.gradient(v, t)), 50); q = (0.12 + 0.12 * np.maximum(acc[1:], acc[:-1]) + 1.5 * bad) * dt * (v[1:] > 0.3) + 1e-7
    q += (0.004 * np.maximum(v[1:], v[:-1])) ** 2 * 10 * dt  # tyre size changes with load and wear: 0.4 % over about 10 s
    # inside a gap the speed is a guess, wrong in the same direction for the whole gap: about 3 m/s from the usual lap, 10 m/s at an unusual pace
    odd = np.zeros(len(t), bool)
    for a, b in p["slow"]: odd |= (t >= a) & (t <= b)
    odd = odd[1:] | (dist is None or ref is None)
    lost = np.interp(t, p["bt"], p["held"].astype(float)) > 0.01; lost = lost[1:] | lost[:-1]; edge = np.flatnonzero(np.diff(np.r_[0, lost.astype(int), 0])); hole = np.zeros(len(bad))
    for a, b in zip(edge[::2], edge[1::2]): w = dt[a:b].sum(); hole[a:b] = np.where(odd[a:b], min(10.0, 3.0 * w), min(3.0, 1.0 * w)) ** 2 * w
    q = q + hole * dt * (v[1:] > 0.3)
    slide = lambda x: np.any([(x > a) & (x < b) for a, b in SLIDES.get(p["n"], [])] + [np.zeros(len(x), bool)], axis=0); q = q + 60.0 * dt * slide(t[1:])
    # exact points: official times, grid, pit box
    at, ae, asg, stops = list(p["ot"]), list(p["od"] - np.interp(p["ot"], t, C)), [0.01] * len(p["ot"]), []
    if grid_s is not None: at.append(0.0); ae.append(grid_s - np.interp(0.0, t, C)); asg.append(0.02)
    hard = []
    for a, b in p["pits"]:
        m = (tg >= a) & (tg <= b); z = np.where(vo[m] < 0.3)[0]
        if len(z) < 8: continue
        runs = [g for g in np.split(z, np.where(np.diff(z) > 3)[0] + 1) if len(g) >= 8]; tt = tg[m]
        for g in runs:  # the service happens in the last stop of the visit; an earlier one is queueing behind the team-mate
            mid = tt[(g[0] + g[-1]) // 2]; service = g is runs[-1] and mid < 5300; stops.append((tt[g[0]], tt[g[-1]], service))
            if service: hard.append((tt[g[1]], tt[g[-2]], round((np.interp(mid, t, s) - box_s) / L) * L + box_s))
            if service: x = np.interp(mid, t, s); k = round((x - box_s) / L); at.append(mid); ae.append(k * L + box_s - np.interp(mid, t, C)); asg.append(0.05)
    def walk(at, ae, sg):
        k = np.argsort(at); at, ae, sg = np.array(at)[k], np.array(ae)[k], np.array(sg)[k]; B = Banded(len(t), 1); m = len(t) - 1
        B.add(np.arange(m), np.tile([-1.0, 1.0], (m, 1)), np.zeros(m), 1 / np.sqrt(q)); i = np.clip(np.searchsorted(t, at) - 1, 0, m - 1); u = np.clip((at - t[i]) / dt[i], 0, 1)
        B.add(i, np.c_[1 - u, u], ae, 1 / sg); return B.solve()
    E = walk(at, ae, asg)
    # loop anchors: first sample after each position reset, dropped when it disagrees with the official-times solution
    lt, le, ls, lw = [], [], [], []; e = s - C; laps = range(int(s.min() // L), int(s.max() // L) + 1)
    for lap in laps:
        for W in LOOPS:
            i = np.searchsorted(s, lap * L + fwd(W - 12.0) - p["bias"]); j = np.searchsorted(s, lap * L + fwd(W + 45.0) - p["bias"])
            if i < 3 or j > len(s) - 3 or j - i < 2 or inpit[i:j].any(): continue
            r = np.where(np.abs(dev[i - 1:j - 1]) > 0.35)[0]; k = i + r[-1] if len(r) else (i + j) // 2
            if hold[k] and not len(r): continue
            m = slice(k, min(k + 4, j + 1)) if not hold[k] else slice(k, k + 1); lt.append(t[k]); le.append(np.median(e[m])); ls.append(2.0 if not hold[k] else 3.0); lw.append((W, s[k], k, bool(hold[k])))
    for i in np.where(inpit)[0][::4]: lt.append(t[i]); le.append(e[i]); ls.append(3.0)
    lt, le, ls = np.array(lt), np.array(le), np.array(ls); w0 = ls.copy()
    for _ in range(4):
        r = np.abs(np.interp(lt, t, E) - le); ls = w0 * np.maximum(1, r / 4.0) ** 1.5; keep = r < 25; E = walk(at + list(lt[keep]), ae + list(le[keep]), asg + list(ls[keep]))
    if not loops: E = walk(at, ae, asg)
    corr = C + E
    # final smooth curve on the output grid
    B = Banded(K, 14); m = (dt < 1.0) & (t[:-1] > TSTART + 0.2) & (t[1:] < TEND - 0.2); i0, a0 = cr_weights(t[:-1][m]); i1, a1 = cr_weights(t[1:][m]); span = 14
    co = np.zeros((m.sum(), span)); r = np.arange(m.sum()); sh = np.minimum(i1 - i0, span - 4)
    for j in range(4): co[r, j] -= a0[:, j]; np.add.at(co, (r, sh + j), a1[:, j])
    B.add(i0, co, np.diff(to_path(corr))[m], np.where(slide(t[1:][m]), 1 / 4.0, np.where(bad[m], 1 / 0.6, 1 / 0.15)))
    j = (t > TSTART + 0.2) & (t < TEND - 0.2); i0, a0 = cr_weights(t[j]); B.add(i0, a0, to_path(corr)[j], np.full(j.sum(), 1 / 1.2))
    B.add(np.arange(K - 3), np.tile(np.array([-1, 3, -3, 1.0]) * HZ**3, (K - 3, 1)), np.zeros(K - 3), np.full(K - 3, 1 / 45.0))
    rk = np.interp(tg, tf, per * pf(sf, np.zeros(len(sf), bool))) * scale; k = np.arange(1, K - 1); B.add(k - 1, np.tile(np.array([-0.5, 0, 0.5]) * HZ, (K - 2, 1)), (vo * rk)[k], 1 / np.where(slide(tg), 25.0, np.where(np.interp(tg, p["bt"], p["stale"].astype(float)) > 0.01, 4.0, 1.5))[k])
    i0, a0 = cr_weights(p["ot"]); B.add(i0, a0, to_path(p["od"]), np.full(len(p["ot"]), 1 / 0.003))
    still = vo < 0.3; still = still & np.roll(still, 1) & np.roll(still, -1); still[0], still[-1] = still[1], still[-2]
    k = np.where(still[:-1])[0]; B.add(k, np.tile([-1.0, 1.0], (len(k), 1)), np.zeros(len(k)), np.full(len(k), 1 / 0.002))
    k = np.arange(0, K, 5); B.add(k, np.ones((len(k), 1)), to_path(np.interp(tg[k], t, corr)), np.full(len(k), 1 / 30.0))
    for a, b, q in hard: k = np.where((tg >= a) & (tg <= b))[0]; B.add(k, np.ones((len(k), 1)), np.full(len(k), to_path(q)), np.full(len(k), 1 / 0.02))
    if grid_s is not None: k = np.where(tg <= 0.05)[0]; B.add(k, np.ones((len(k), 1)), np.full(len(k), to_path(grid_s)), np.full(len(k), 1 / 0.002))
    x = B.solve()
    for _ in range(8):  # keep acceleration physical (about 4.6 g braking, 1.8 g traction)
        a = np.diff(x, 2) * HZ**2; k = np.where(a < -46)[0]; g = np.where(a > 18)[0]
        if len(k) + len(g) == 0: break
        lim = np.r_[np.full(len(k), -44.0), np.full(len(g), 17.0)]; k = np.r_[k, g]
        B.add(k, np.tile(np.array([1, -2, 1.0]) * HZ**2, (len(k), 1)), lim, np.full(len(k), 1 / 2.0)); x = B.solve()
    return dict(dist=np.maximum.accumulate(from_path(x)), pits=p["pits"], stops=stops, bias=p["bias"], off=p["off"], vobs=vo, stale=float(np.mean(p["stale"])), dropped=int((~keep).sum()), anchors=len(lt), ft=ft, fv=fv, scale=scale, lt=lt, lw=lw)

def speed_stamp_error(P, M, tg):
    """Car-data stamps are off by up to ~0.15 s, by the same amount for every car. Solve it from how early or late the speed changes
    are compared with each car's movement, using all cars that are braking or accelerating at that moment."""
    stamps = np.unique(np.concatenate([p["bt0"] for p in P.values()])); num, cnt = np.full((len(P), len(stamps)), np.nan), 0; wt = np.zeros((len(P), len(stamps)))
    for k, (n, p) in enumerate(P.items()):
        v = np.gradient(M[n]["dist"]) * HZ; a = np.convolve(np.gradient(v) * HZ, np.ones(3) / 3, "same"); t = p["bt0"] - SPEED_LAG; vm, am = np.interp(t, tg, v), np.interp(t, tg, a)
        scale = pd.Series(p["bv"] / np.maximum(vm, 1)).rolling(61, center=True, min_periods=5).median().to_numpy(); ok = (np.abs(am) > 6) & ~p["stale"] & ~np.r_[p["stale"][1:], False] & (vm > 15)
        i = np.searchsorted(stamps, p["bt0"]); num[k, i[ok]] = ((p["bv"] / scale - vm) / am)[ok]; wt[k, i[ok]] = np.abs(am[ok])
    import warnings
    with warnings.catch_warnings(): warnings.simplefilter("ignore"); e = np.nanmedian(num, axis=0); spread = 1.48 * np.nanmedian(np.abs(num - e), axis=0)
    cnt = np.isfinite(num).sum(axis=0); e = np.where((cnt >= 3) & (spread < 0.12), np.clip(e, -0.3, 0.3), 0.0); return stamps, np.nan_to_num(e)

def loop_positions(P, M, tg, L):
    """Where the timing loops really are on this track: compare the feed's value just after each reset with the distance driven
    (wheel speed between official lines). Median over all cars and laps; gives a correction to the feed map at each loop."""
    acc = {}
    for n, m in M.items():
        t = m["lt"][: len(m["lw"])]; x = np.interp(t, tg, m["dist"])
        o = np.sort(P[n]["ot"]); lost = np.histogram(P[n]["bt"][P[n]["held"]], o)[0]; clean = np.r_[False, lost < 2, False][np.searchsorted(o, t)]  # only sectors without radio gaps
        for (W, s, _, held), a, tt, fine in zip(m["lw"], x, t, clean):
            if fine and not held and 110 < tt < 5250 and not 1830 < tt < 2850: acc.setdefault(W, []).append(a - s)
    return {W: (float(np.median(v)), 1.48 * float(np.median(np.abs(v - np.median(v)))), len(v)) for W, v in sorted(acc.items())}

def solve_all(D, track, fwd, box_of, grid_of, pf, say=print):
    """Repeated passes: the loop positions, the speed profile that fills radio gaps and the stamp errors come from the previous pass."""
    tg = TSTART + np.arange(int(round((TEND - TSTART) * HZ)) + 1) / HZ; P = {n: prepare(n, c, track, fwd) for n, c in D.items()}; M = {n: dict(dist=None) for n in P}; ref = dict.fromkeys(P)
    for p in P.values(): p["bt0"] = p["bt"] + SPEED_LAG
    fw, raw, passes = fwd, fwd, 6
    for it in range(passes):
        X, Y = {}, {}
        for n, p in P.items():
            M[n] = solve_car(p, track, fw, box_of(n), grid_of(n), pf, M[n]["dist"], ref[n], loops=it > 1); t = p["bt"]; x = np.interp(t, tg, M[n]["dist"])
            ok = ~p["stale"] & ~np.r_[p["stale"][1:], False] & (t > 20) & ((t < 1830) | (t > 2840)) & (t < 5250) & (np.interp(t, tg, np.gradient(M[n]["dist"]) * HZ) > 12); X[n], Y[n] = x[ok], p["bv"][ok]
        if it == passes - 1: break
        if it == 1:
            pos = loop_positions(P, M, tg, track.L); say("loop position correction (m, spread):", {int(W): (round(v[0], 1), round(v[1], 1)) for W, v in pos.items()})
            w = np.array(sorted(pos)); c = np.array([pos[k][0] for k in w]); keep = np.array([min(abs(k - q) for q in (W_LINE[1], W_LINE[2], W_LINE[3])) > 40 for k in w]); w, c = np.r_[w[keep], [W_LINE[k] for k in (1, 2, 3)]], np.r_[c[keep], 0, 0, 0]; k = np.argsort(w); w, c = w[k], c[k]
            w3, c3 = np.r_[w - MV.length, w, w + MV.length], np.r_[c, c, c]; from scipy.interpolate import PchipInterpolator; q = PchipInterpolator(w3, c3); fw = lambda x: raw(x) + q(np.mod(x, MV.length))
            for n, p in P.items():
                w_ = D[n]["w"][D[n]["on"] | np.isin(D[n]["t"], p["t"][p["inpit"]])]; p["s"] = p["s"] + np.where(p["inpit"], 0, q(np.mod(w_, MV.length)))
        stamps, e = speed_stamp_error(P, M, tg)
        for p in P.values():
            t = p["bt0"] - SPEED_LAG + e[np.searchsorted(stamps, p["bt0"])]; p["bt"] = np.maximum.accumulate(t + np.arange(len(t)) * 1e-6)
        field = profile(np.concatenate(list(X.values())), np.concatenate(list(Y.values())), track.L); ref = {n: profile(X[n], Y[n], track.L, field) for n in P}
    for n in P: M[n]["p"] = P[n]
    M["stamp_error"] = e
    return M
