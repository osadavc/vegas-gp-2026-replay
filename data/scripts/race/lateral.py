"""Position across the road. NOT in the feed: this is a model.
Base = minimum-curvature racing line inside the real track edges + small smooth per-driver variation.
Where cars are alongside (known from the measured distances) a joint least-squares problem moves them apart, side by side,
with the side taken from moments.json when a published report says so, otherwise from the direction of the next corner."""
import numpy as np
from scipy import sparse
from scipy.linalg import solveh_banded
from scipy.sparse.linalg import splu
from common import *

EDGE, CORNER = 0.6, 100.0  # m: a wheel 0.35 m over the white line, on the kerb; weight of the readings in the corners against those on the straights
CLEAR_LONG, CLEAR_LAT = CAR_LENGTH + 0.5, CAR_WIDTH + 0.40

def readings():
    """Distances to the white lines and kerbs read in the corners; a corner on hold is not used."""
    return [dict(c, points=[[float(true_s(a)), side, v] for a, side, v in c["points"]]) for c in json.loads((HERE / "corner_line.json").read_text())["corners"] if not c.get("hold")]

def onboard(tr, s):
    """(d, weight) of the pole-lap car at s: weight 0..1 on the straights, from the walls it saw; CORNER in the corners, from the white lines and kerbs it saw; 0 where nothing was measured."""
    f = json.loads((HERE / "onboard_line.json").read_text()); P = np.array(f["points"], float); P[:, 0] = true_s(P[:, 0]); d, w = np.zeros(len(s)), np.zeros(len(s))
    for a, b in f["stretches"]:
        a, b = true_s([a, b])
        q = P[(P[:, 0] >= a) & (P[:, 0] <= b)]; k = tr.of_road(q[:, 0]); y = (tr.wallL(k) - tr.wallR(k)) / 2 + (q[:, 2] - q[:, 1]) / 2; m = (s >= k[0]) & (s <= k[-1]); g = np.arange(k[0], k[-1], 1.0)
        y = np.interp(g, k, y); r = np.exp(-0.5 * (np.arange(-45, 46) / 15) ** 2); y = np.convolve(np.pad(y, 45, mode="edge"), r / r.sum(), "valid"); d[m] = np.interp(s[m], g, y); w[m] = np.clip(np.minimum(s[m] - k[0], k[-1] - s[m]) / 60, 0, 1)
    D, W = np.zeros(len(s)), np.zeros(len(s)); h = s[1] - s[0]
    for c in readings():
        for a, side, q in c["points"]:
            k = float(tr.of_road(np.array([a]))[0]); y = tr.wl(np.array([k]))[0] - max(q, EDGE) if side == "L" else max(q, EDGE) - tr.wr(np.array([k]))[0]; g = np.exp(-0.5 * ((s - k) / 3.0) ** 2) * (np.abs(s - k) < 9) * c.get("weight", 1.0); D += g * y; W += g
    m = W > 0.02; d = np.where(m, (d * w + CORNER * D) / np.maximum(w + CORNER * W, 1e-9), d); return d, np.where(m, w + CORNER * np.minimum(W, 1), w)

def margin(tr, s):
    """How close (m) the middle of a car may come to the white line: 1.2 m, and EDGE along the kerbs that the pole-lap car used."""
    out = np.full(np.shape(s), 1.2)
    for c in readings():
        q = [a for a, _, v in c["points"] if v < 1.2]
        if q: k = tr.of_road(np.array([min(q), max(q)])); out = np.minimum(out, 1.2 - (1.2 - EDGE) * smooth(1 - np.maximum(np.maximum(k[0] - s, s - k[1]), 0) / 15))
    return out

def racing_line(tr, steer=20.0, follow=1e-6):
    """d(s) of the path with the least curvature inside the white lines, drawn towards the pole-lap onboard (`follow`); `steer` (m) limits how suddenly the curvature may change.
    The true curvature of the path is linearised around the last solution; each step is a box-constrained quadratic problem (interior point)."""
    n = int(tr.L // 2); h = tr.L / n; s = np.arange(n) * h; X, _, Z, nx, nz = tr.frame(s)
    g0 = margin(tr, s); lo, hi = -(tr.wr(s) - g0), tr.wl(s) - g0; mid = (lo + hi) / 2; lo, hi = np.minimum(lo, mid - 0.05), np.maximum(hi, mid + 0.05)
    I = sparse.identity(n, format="csc"); R = sparse.csc_matrix((np.ones(n), (np.arange(n), (np.arange(n) + 1) % n)), (n, n)); D2 = ((R - 2 * I + R.T) / h**2).tocsc(); D1 = ((R - R.T) / (2 * h)).tocsc(); F = (R - I) / h
    d = mid.copy(); dg = sparse.diags; seen, trust = onboard(tr, s); seen = np.clip(seen, lo + 0.05, hi - 0.05); pull = follow * trust * 1e4
    for outer in range(8):
        x, z = X + nx * d, Z + nz * d; tx, tz = D1 @ x, D1 @ z; v = np.hypot(tx, tz); px, pz = tz / v, -tx / v  # left normal of the path
        A = (dg(px / v**2) @ D2 @ dg(nx) + dg(pz / v**2) @ D2 @ dg(nz)).tocsc(); b = (px * (D2 @ X) + pz * (D2 @ Z)) / v**2
        G = sparse.vstack([A, steer * F @ A]).tocsc(); g = np.r_[b, steer * (F @ b)]; H = (G.T @ G + 1e-9 * F.T @ F + 1e-11 * I).tocsc() * 1e4 + dg(pull); q = G.T @ g * 1e4 - pull * seen
        y = np.clip(d, lo + 0.02 * (hi - lo), hi - 0.02 * (hi - lo)); zl, zh = np.full(n, 1e-2), np.full(n, 1e-2)
        for it in range(40):
            sl, sh = y - lo, hi - y; mu = 0.15 * (sl @ zl + sh @ zh) / (2 * n); K = (H + dg(zl / sl + zh / sh)).tocsc()
            dy = splu(K).solve(-(H @ y + q) + mu / sl - mu / sh); dl = mu / sl - zl - zl / sl * dy; dh = mu / sh - zh + zh / sh * dy
            st = lambda val, dv: min(1.0, 0.95 * np.min(np.where(dv < 0, -val / np.minimum(dv, -1e-300), np.inf))); a = min(st(sl, dy), st(sh, -dy)); az = min(st(zl, dl), st(zh, dh)); y = y + a * dy; zl, zh = zl + az * dl, zh + az * dh
            if mu < 1e-9 and np.abs(a * dy).max() < 1e-3: break
        step = np.abs(y - d).max(); d = y
        if step < 0.02: break
    S = np.r_[s, tr.L]; f = CubicSpline(S, np.r_[d, d[:1]], bc_type="periodic"); return lambda q: f(np.mod(q, tr.L)), (s, d)

def variation(n, dist, L):
    """Smooth deterministic wander, about 0.2 m rms, so cars do not run on identical rails."""
    rng = np.random.default_rng(1000 + n); out = np.zeros_like(dist)
    for wl in (430.0, 690.0, 1130.0, 2100.0): out += 0.13 * np.sin(2 * np.pi * dist / (wl * rng.uniform(0.85, 1.15)) + rng.uniform(0, 6.283))
    return out

def reach(g):
    """How far apart (m, along the lap) two cars count as alongside: a car length, plus half of what they move past each other between two samples (a parked car!)."""
    return CLEAR_LONG + 0.5 * np.minimum(np.abs(np.gradient(g)), 12.0) if len(g) > 1 else CLEAR_LONG

smooth = lambda x: (lambda c: c * c * (3 - 2 * c))(np.clip(x, 0, 1))

def find_episodes(dist, free, L, hz, group=None):
    """Pairs of cars that are alongside. dist (cars, K); free = visible; group: only cars in the same group (road or pit lane) meet."""
    out = []; N, K = dist.shape; group = np.zeros((N, K), bool) if group is None else group
    for i in range(N):
        for j in range(i + 1, N):
            g = dist[i] - dist[j]; g = g - L * np.round(g / L); m = (np.abs(g) < reach(np.unwrap(g, period=L))) & free[i] & free[j] & (group[i] == group[j]); idx = np.where(m)[0]
            if len(idx) == 0: continue
            for q in np.split(idx, np.where(np.diff(idx) > int(2.5 * hz))[0] + 1):
                a, b = q[0], q[-1]; gg = g[max(0, a - 1):b + 2]; out.append(dict(i=i, j=j, a=a, b=b, before=g[max(0, a - 2)], after=g[min(K - 1, b + 2)], gmin=np.abs(g[a:b + 1]).min(), swap=bool((gg > 0).any() and (gg < 0).any()), extra=np.zeros(b - a + 1), pit=bool(group[i, a])))
    return out

def overlap(x, z, yaw, i, j, k):
    """Depth (m) to which the boxes of cars i and j overlap at samples k; negative = clear."""
    dx, dz = x[j, k] - x[i, k], z[j, k] - z[i, k]; pen = np.full(len(k), 99.0); f = [(np.sin(yaw[c, k]), np.cos(yaw[c, k])) for c in (i, j)]
    for fx, fz in f:
        for ax, az in ((fx, fz), (fz, -fx)): pen = np.minimum(pen, sum(CAR_LENGTH / 2 * np.abs(gx * ax + gz * az) + CAR_WIDTH / 2 * np.abs(gz * ax - gx * az) for gx, gz in f) - np.abs(dx * ax + dz * az))
    return pen

def solve(dist, free, target, stiff, lo, hi, eps, sides, L, hz, tau=1.0, iters=14, fixed=None, sep=None, walls=None):
    """Joint penalised least squares for the deviation e = d - target of all cars. Unknowns ordered (time, car) -> banded."""
    N, K = dist.shape; bw = 2 * N; dt = 1 / hz; lam = tau**4 / dt**4; rho, rb, rw = 400.0, 200.0, 4000.0  # lo, hi: the white lines, which a car may cross a little; walls: (lo, hi), never
    base = np.zeros((bw + 1, N * K)); diag = base[bw]
    for i in range(N):
        k = np.arange(K); diag[k * N + i] += stiff[i]
        k = np.arange(K - 2)
        for p, cp in ((0, 1.0), (1, -2.0), (2, 1.0)):
            for r, cr in ((0, 1.0), (1, -2.0), (2, 1.0)):
                if r >= p: np.add.at(base[bw - (r - p) * N], (k + r) * N + i, lam * cp * cr)
    rhs0 = np.zeros(N * K)
    if fixed is not None:
        m = np.isfinite(fixed); ii, kk = np.where(m); diag[kk * N + ii] += 1e5; rhs0[kk * N + ii] += 1e5 * (fixed[m] - target[m])
    ti, tj, tk, ts, tq = [], [], [], [], []
    for e, sd in zip(eps, sides):
        g = dist[e["i"], e["a"]:e["b"] + 1] - dist[e["j"], e["a"]:e["b"] + 1]; g -= L * np.round(g / L); near = np.abs(g) < (CLEAR_LONG if sep is not None else reach(g)) if "need" not in e else e["need"] > 0; k = np.arange(e["a"], e["b"] + 1)[near]
        ti += [np.full(len(k), e["i"])]; tj += [np.full(len(k), e["j"])]; tk += [k]; ts += [np.full(len(k), sd)]
        tq += [CLEAR_LAT + e["extra"][k - e["a"]] if sep is None else np.maximum((e["need"][near] if "need" in e else sep) - sd * g[near], 0)]
    ti, tj, tk, ts, tq = (np.concatenate(v) if v else np.zeros(0, int) for v in (ti, tj, tk, ts, tq))
    d = target.copy(); act = act_lo = act_hi = act_wl = act_wh = None; w_lo, w_hi = walls if walls is not None else (np.full_like(d, -99.0), np.full_like(d, 99.0))
    for it in range(iters):
        gap = ts * (d[ti, tk] - d[tj, tk]); a2 = gap < tq + (0.02 if it else 1.5); l2, h2, l3, h3 = (d < lo), (d > hi), (d < w_lo + 0.02), (d > w_hi - 0.02)
        if act is not None and np.array_equal(a2, act) and np.array_equal(l2, act_lo) and np.array_equal(h2, act_hi) and np.array_equal(l3, act_wl) and np.array_equal(h3, act_wh): break
        act, act_lo, act_hi, act_wl, act_wh = a2, l2, h2, l3, h3; ab = base.copy(); b = rhs0.copy()
        I, J, T, S = ti[a2], tj[a2], tk[a2], ts[a2]; pi, pj = T * N + I, T * N + J
        np.add.at(ab[bw], pi, rho); np.add.at(ab[bw], pj, rho); np.add.at(ab, (bw - np.abs(pj - pi), np.maximum(pi, pj)), -rho)
        w = S * tq[a2] - (target[I, T] - target[J, T]); np.add.at(b, pi, rho * w); np.add.at(b, pj, -rho * w)
        for m, lim, w in ((l2, lo, rb), (h2, hi, rb), (l3, w_lo, rw), (h3, w_hi, rw)):
            ii, kk = np.where(m); ab[bw][kk * N + ii] += w; b[kk * N + ii] += w * (lim[m] - target[m])
        d = target + solveh_banded(ab, b, overwrite_ab=True, overwrite_b=True, check_finite=False).reshape(K, N).T
    return d, it

def violations(d, dist, eps, sides, L):
    out = []
    for e, sd in zip(eps, sides):
        k = np.arange(e["a"], e["b"] + 1); g = dist[e["i"], k] - dist[e["j"], k]; g -= L * np.round(g / L); m = np.abs(g) < CAR_LENGTH
        out.append(float(np.max((CAR_WIDTH + e["extra"] - sd * (d[e["i"], k] - d[e["j"], k]))[m], initial=-9)))
    return np.array(out)

def repair(d, vio, dist, free, target, lo, hi, eps, sides, fix, L, hz, seed=0, tries=160, walls=None):
    """Where cars still touch, try other side choices for the whole knot of cars in a short window and keep the best one."""
    rng = np.random.default_rng(seed); sides = list(sides); changed = 0; done = np.zeros(len(eps), bool); K = dist.shape[1]
    for q in np.argsort(-vio):
        if vio[q] <= 0.05 or done[q]: continue
        cars, a, b = {eps[q]["i"], eps[q]["j"]}, eps[q]["a"], eps[q]["b"]; knot = [q]
        for _ in range(3):
            for r, e in enumerate(eps):
                if r not in knot and e["a"] <= b + hz and e["b"] >= a - hz and (e["i"] in cars or e["j"] in cars) and len(cars | {e["i"], e["j"]}) <= 9: knot.append(r); cars |= {e["i"], e["j"]}
        a = min(eps[r]["a"] for r in knot if eps[r]["b"] - eps[r]["a"] < 40 * hz or r == q); b = max(eps[r]["b"] for r in knot if eps[r]["b"] - eps[r]["a"] < 40 * hz or r == q)
        w0, w1 = max(0, a - 4 * hz), min(K, b + 4 * hz); w1 = min(w1, w0 + 90 * hz); cl = sorted(cars); ix = {c: k for k, c in enumerate(cl)}; W = slice(w0, w1)
        inside = [r for r, e in enumerate(eps) if e["i"] in cars and e["j"] in cars and e["b"] >= w0 and e["a"] < w1]
        le = [dict(eps[r], i=ix[eps[r]["i"]], j=ix[eps[r]["j"]], a=max(eps[r]["a"] - w0, 0), b=min(eps[r]["b"], w1 - 1) - w0, extra=eps[r]["extra"][max(w0 - eps[r]["a"], 0):min(eps[r]["b"], w1 - 1) - eps[r]["a"] + 1]) for r in inside]; f = fix[cl][:, W].copy()
        if w0 > 0: f[:, :2] = d[cl][:, W][:, :2]
        if w1 < K: f[:, -2:] = d[cl][:, W][:, -2:]
        A = (dist[cl][:, W], free[cl][:, W], target[cl][:, W], np.ones(len(cl)), lo[cl][:, W], hi[cl][:, W], le)
        def score(sd):
            x, _ = solve(*A, sd, L, hz, fixed=f, walls=None if walls is None else [w[cl][:, W] for w in walls]); v = np.maximum(violations(x, A[0], le, sd, L), 0); return float((v**1.5).sum() + 1e-3 * np.abs(x - A[2]).mean()), v
        cur = [sides[r] for r in inside]; best, v = score(cur); start = best; free_ix = [k for k, r in enumerate(inside) if not eps[r].get("locked")]
        if not free_ix: continue
        for trial in range(tries):
            if v.max(initial=0) <= 0.05: break
            hot = [k for k in free_ix if v[k] > 0.05] or free_ix; near = [k for k in free_ix if any({le[k]["i"], le[k]["j"]} & {le[h]["i"], le[h]["j"]} for h in hot)] or free_ix
            sd = list(cur); m = 1 if trial < len(near) else rng.integers(1, min(5, len(near)) + 1); pick = [near[trial]] if trial < len(near) else rng.choice(near, m, replace=False)
            for k in pick: sd[k] = -sd[k]
            sc, vv = score(sd)
            if sc < best - 1e-6: best, v, cur = sc, vv, sd
        if best < start - 1e-6:
            changed += 1
            for k, r in enumerate(inside): sides[r] = cur[k]
        for r in inside: done[r] = True
    return sides, changed
