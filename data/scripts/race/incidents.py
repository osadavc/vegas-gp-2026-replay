"""Paths of the cars in the accidents. The timing data has no sideways position and no heading, and a spinning or locked wheel says nothing about
distance, so these few seconds are drawn by hand from the race footage (seconds of research/video/race2026_tsn_extended) and joined to the measured
motion before and after. Basis: scaled from video; where the video does not show it, estimated.

A phase is ("lane", t0, t1, [(t, d)]) = the measured distance with a drawn place across the road, or ("keys", [(t, place, heading)]) or ("drive", t0, t1, [places], "f" | "r"). A place is ("s", s, d) on the road or ("w", x, z) in the world,
heading is ("rel", degrees left of the road) or ("abs", degrees, 0 = +Z, 90 = +X) or None (the way the car moves).
"in" / "out" is the normal motion at that moment; ("in", d) starts at another place across the road; ("line", s) follows the normal line from s on.
On a drive the car follows a curve through the places; its speed is the measured wheel speed, stretched to the length of the curve."""
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.linalg import solveh_banded
from common import *
import json, meta
SEEN = json.loads((HERE / "seen.json").read_text()); CAR = {v["code"]: k for k, v in meta.DRIVERS.items()}

S, W, REL, ABS = (lambda s, d: ("s", s, d)), (lambda x, z: ("w", x, z)), (lambda a: ("rel", a)), (lambda a: ("abs", a))
# Small shifts along the lap where the video shows which car is ahead and the data (good to a few metres) does not: car, time, metres, seconds to each side
SHIFT = [(63, 4993.5, 1.9, 3.0), (12, 4995.2, -1.9, 2.5), (81, 4037.6, 6.5, 4.0), (44, 4036.5, -6.5, 4.0),
         (12, 3537.1, -0.6, 3.0)]  # 744-745: Russell a car length ahead of Antonelli; 701-710 and Leclerc's camera, 387-390 (width of his car in the picture): Piastri 9 to 13 m ahead of Leclerc, Hamilton 2 to 7 m ahead; the last one only keeps Antonelli's nose off Gasly's rear wheel (5 cm)

SCRIPT = {
    # 740-758 and his own camera (top 10 onboards, 350-356: in the middle of the road when Hamilton passes on his left): Russell dives to the inside, goes straight on at turn 5, stops with the nose at the barrier, reverses and drives on
    (63, 4992.4, 5009.4): [
        ("drive", 4992.4, 4997.0, [("in", -3.6), W(33.9, -1010), W(34.1, -1030), W(35.4, -1045), W(39.4, -1059), W(45.8, -1070.8), W(50.8, -1078.2)], "f"),
        ("keys", [(4997.0, W(50.8, -1078.2), ABS(143)), (5000.7, W(50.8, -1078.2), ABS(143)), (5001.3, W(50.2, -1077.5), ABS(140)), (5001.9, W(49.1, -1076.5), ABS(131)), (5002.5, W(47.9, -1075.7), ABS(120)), (5003.0, W(47.4, -1075.4), ABS(115)), (5003.8, W(47.4, -1075.4), ABS(115))]),
        ("drive", 5003.8, 5009.4, [W(47.4, -1075.4), W(51.7, -1076.8), W(57, -1076.6), W(65, -1075.2), W(74, -1074.4), S(1648, 3.4), S(1668, 1.8), "out"], "f")],
    # 745-748: Antonelli lets Russell cross in front of him and takes the inside kerb (measured distance, estimated line)
    (12, 4993.4, 4998.8): [("lane", 4993.4, 4998.8, [(4993.4, 6.0), (4993.9, 6.3), (4994.3, 5.3), (4994.7, 3.0), (4995.1, -0.2), (4995.4, -2.7), (4995.7, -4.1), (4996.1, -5.0), (4996.7, -4.6), (4997.5, -2.6), (4998.2, -0.8), (4998.8, 0.0)])],
    # Leclerc dives to the inside of turn 7; his right front wheel touches Hamilton's left rear wheel, who turns round to the left, slides on with locked wheels and stops facing the wall. Read from Leclerc's own camera
    # (top 10 onboards 386-394.5; race second = video second + 3648.85, good to 0.1 s): Hamilton's wheels, helmet and roll hoop fitted with our own model of the car give his place next to Leclerc to about 0.3 m and 5 degrees,
    # the height of the walls and the end of the TAG Heuer boards give Leclerc's place on the road to about 2 m; TSN 711-714 shows the same touch from outside. Where Hamilton stops follows from sliding on at 1.1 g and
    # agrees with his telemetry (s 2110). How he turned round and drove away is not shown: estimated.
    (44, 4034.0, 4049.8): [
        ("keys", [(4034.0, "in", None), (4034.85, W(369.4, -1161.8), None), (4035.85, W(387.8, -1214.3), None), (4036.45, W(387.9, -1240.2), None), (4036.75, W(386.6, -1250.4), None), (4037.25, W(381.4, -1263.6), None), (4037.57, W(374.7, -1269.1), None), (4037.81, W(369.1, -1271.2), None), (4037.89, W(367.6, -1272.0), ABS(-108)), (4038.05, W(365.1, -1274.3), ABS(-102)), (4038.45, W(357.9, -1277.4), ABS(-69)), (4038.65, W(354.0, -1278.6), ABS(-52)), (4038.85, W(350.7, -1280.3), ABS(-42)), (4039.05, W(347.9, -1282.1), ABS(-41)), (4039.25, W(345.9, -1284.0), ABS(-39)),
                  (4039.55, W(343.3, -1286.3), ABS(-20)), (4039.85, W(341.4, -1288.0), ABS(-5)), (4040.15, W(340.3, -1289.0), ABS(4)), (4040.45, W(339.9, -1289.4), ABS(8)), (4041.4, W(339.9, -1289.4), ABS(10)), (4041.9, W(340.0, -1289.3), ABS(22)),
                  (4042.3, W(340.5, -1289.0), ABS(52)), (4042.8, W(341.9, -1288.9), ABS(85)), (4043.3, W(343.7, -1289.5), ABS(112))]),
        ("drive", 4043.3, 4049.8, [W(343.7, -1289.5), W(345.8, -1291.2), W(346.5, -1294.3), W(345.9, -1298), W(344.7, -1302), W(343.1, -1307.5), W(341.3, -1313), W(340.4, -1319), W(341.0, -1325.5), W(343.4, -1332), ("line", 2172), "out"], "f")],
    (16, 4033.4, 4046.0): [
        ("lane", 4033.4, 4046.0, [(4033.4, -0.6), (4034.85, 0.9), (4035.85, 1.3), (4036.45, 2.8), (4036.75, 3.7), (4037.25, 5.3), (4037.55, 6.1), (4037.85, 6.1), (4038.25, 4.6), (4038.55, 4.0), (4038.85, 4.2), (4039.35, 4.8), (4039.85, 4.7), (4040.45, 5.0),
                  (4041.25, 5.1), (4041.55, 4.8), (4042.15, 4.3), (4042.85, 4.0), (4043.35, 4.0), (4044.4, 3.0), (4046.0, 0.6)])],
    # 356-372: Perez on the inside of turn 14, Camara half a car ahead on the outside turns in, they touch (365.2) and Camara is turned round in front of him; both slide to the point of the MSC wall at turn 15.
    # Perez: his camera at 366.4, 367.3 and 369.0 fitted to the wall (wall height in the picture, known wall line; +-2 m, +-6 degrees); he stops with the nose at the wall, which the end of his telemetry
    # (-727.4, 127.3: 5.7 m clear of it) does not show. Camara: his wheels in the same pictures, so his place next to Perez is good to about half a metre. How he drove away again is not shown: estimated.
    (51, 1791.0, 1840.0): [
        ("keys", [(1791.0, ("in", -3.0), None), (1792.0, S(5139.5, -3.3), None), (1792.6, S(5161.8, -3.6), None), (1793.2, S(5181.8, -3.2), None), (1793.6, W(-769.3, 105.4), ABS(19)), (1793.9, W(-765.2, 113.1), ABS(41)), (1794.2, W(-760.3, 119.2), ABS(64)), (1794.5, W(-754.0, 122.4), ABS(94)), (1794.8, W(-748.9, 124.8), ABS(124)), (1795.1, W(-744.3, 126.1), ABS(147)), (1795.4, W(-740.8, 127.4), ABS(185)), (1795.7, W(-737.8, 128.8), ABS(207)), (1796.0, W(-735.6, 129.7), ABS(224)), (1796.4, W(-733.7, 130.1), ABS(230)), (1796.9, W(-732.3, 130.5), ABS(236)), (1797.2, W(-732.0, 130.6), ABS(237)), (1797.8, W(-732.0, 130.6), ABS(237)), (1821.6, W(-732.0, 130.6), ABS(237))]),
        ("drive", 1821.6, 1840.0, [W(-732.0, 130.6), W(-734.4, 128.2), W(-735.3, 124.8), W(-733.4, 121.8), W(-729.8, 120.7), W(-725.0, 121.6), W(-719.5, 124.0), ("line", 5268), "out"], "f")],
    (11, 1791.0, None): [
        ("keys", [(1791.0, ("in", 0.4), None), (1792.0, S(5138.2, 0.6), None), (1792.6, S(5159.8, 0.7), None), (1793.2, S(5179.3, 0.4), None), (1793.6, W(-767.6, 102.3), ABS(10)), (1793.9, W(-765.4, 109.0), ABS(23)), (1794.2, W(-761.8, 114.3), ABS(32)), (1794.5, W(-757.5, 118.0), ABS(39)), (1794.8, W(-753.7, 120.6), ABS(46)), (1795.1, W(-750.0, 122.8), ABS(52)), (1795.4, W(-746.3, 125.0), ABS(55)), (1795.7, W(-743.1, 126.9), ABS(57)), (1796.0, W(-740.7, 128.2), ABS(58)), (1796.4, W(-738.2, 129.4), ABS(56)), (1796.9, W(-736.4, 130.4), ABS(52)), (1797.2, W(-736.1, 130.5), ABS(50)), (1797.8, W(-736.1, 130.5), ABS(50))])],
    # Lindblad weaves, snaps round to the left and stops facing the wall on the left (TSN 436-442). His own camera (top 10 onboards, 60-74) then rolls towards the wall, from about 9 m to 4.5 m;
    # Antonelli's camera (90) passes on the right with Lindblad's tail 2.5 m and nose 7.7 m to the left of it.
    (41, 2046.4, None): [
        ("keys", [(2046.4, ("in", -1.9), None), (2047.0, S(5485.5, -1.8), None), (2047.6, S(5506, -2.4), REL(-3)), (2047.9, S(5516.5, -2.9), REL(-11)), (2048.2, S(5526.5, -3.0), REL(4)), (2048.5, S(5535.5, -2.9), REL(42)), (2048.8, S(5543, -2.6), REL(82)), (2049.2, S(5549.5, -2.1), REL(103)),
                  (2049.7, S(5553.5, -1.6), REL(108)), (2050.3, S(5555, -1.0), REL(108)), (2051.0, S(5555.4, -0.3), REL(108)), (2052.0, S(5555.3, 0.5), REL(108)), (2053.4, S(5555.1, 1.0), REL(110)), (2054.6, S(5554.9, 1.4), REL(112)), (2055.8, S(5554.8, 1.7), REL(113)), (2057.0, S(5554.8, 1.7), REL(113)), (2058.0, S(5554.8, 1.7), REL(113))])],
}
WINDOWS = [(n, a - 0.5, b + 0.5 if b else 1e9) for n, a, b in SCRIPT]
CONTACT = [(44, 16, 4037.6, 4038.2), (51, 11, 1793.6, 1e9)]  # the two real collisions: here the cars do touch

def bump(u): u = np.clip(np.abs(u), 0, 1); return (1 - u * u) ** 3

def shift(dist, tg):
    for n, t, m, w in SHIFT + [(CAR[q["car"]], q["t"], q["m"], q["w"]) for q in SEEN["along"]]: i = NUMS.index(n); dist[i] = np.maximum.accumulate(dist[i] + m * bump((tg - t) / w))

def calm(k, p, wt, ends, jerk):
    """Least-jerk curve near the points p (weights wt); fixed at `ends` samples on each side."""
    n = len(p); ab = np.zeros((4, n)); c = np.array([-1.0, 3, -3, 1]) * HZ**3 / jerk; j = np.arange(n - 3)
    for a in range(4):
        for b in range(a, 4): np.add.at(ab[3 - (b - a)], j + b, c[a] * c[b])
    w = wt.copy(); w[:ends[0]] = 1e4; w[n - ends[1]:] = 1e4; ab[3] += w**2; return solveh_banded(ab, w**2 * p)

def build(tr, dist, target, vobs, tg, say):
    """{car: (k0, k1, x, z, yaw)} on the 10 Hz grid. target(i, n, k) -> d of the normal line at samples k; vobs[n] = measured speed (m/s)."""
    out = {}
    for (n, t0, t1), phases in SCRIPT.items():
        i = NUMS.index(n); k0 = int(round((t0 - TSTART) * HZ)); last = phases[-1][1][-1][0] if phases[-1][0] == "keys" else phases[-1][2]; k1 = int(round((last - TSTART) * HZ)); pad = 5
        kk = np.arange(k0 - pad, k1 + 1 + (pad if t1 else 0)); first = phases[0][1][0][1] if phases[0][0] == "keys" else ("in", phases[0][3][0][1]) if phases[0][0] == "lane" else phases[0][3][0]
        def normal(k, d=None):
            q = dist[i, k]; dd = target(i, n, k) if d is None else np.broadcast_to(d, len(k)); x, _, z = tr.world(q, dd); return x, z
        nx, nz = normal(kk)
        if isinstance(first, tuple) and first[0] == "in": m = kk < k0; nx[m], nz[m] = normal(kk[m], first[1])
        X, Z = np.full(len(kk), np.nan), np.full(len(kk), np.nan); yk, moving = [], []
        def place(p, t):
            if p in ("in", "out"): a, b = normal(np.array([int(round((t - TSTART) * HZ))])); return float(a[0]), float(b[0])
            if p[0] == "in": a, b = normal(np.array([int(round((t - TSTART) * HZ))]), p[1]); return float(a[0]), float(b[0])
            if p[0] == "s": a, _, b = tr.world(np.array([float(tr.of_road(p[1]))]), np.array([p[2]])); return float(a[0]), float(b[0])
            return p[1], p[2]
        def heading(h, p):
            if h[0] == "abs": return h[1]
            s = float(tr.of_road(p[1])); _, _, _, lx, lz = tr.frame(np.array([s])); return float(np.degrees(np.arctan2(-lz[0], lx[0]))) + h[1]
        for ph in phases:
            if ph[0] == "lane":
                m = (tg[kk] >= ph[1] - 1e-6) & (tg[kk] <= ph[2] + 1e-6); X[m], Z[m] = normal(kk[m], PchipInterpolator(*np.array(ph[3]).T)(tg[kk][m])); moving.append((ph[1], ph[2]))
            elif ph[0] == "keys":
                T = np.array([q[0] for q in ph[1]]); P = np.array([place(q[1], q[0]) for q in ph[1]]); m = (tg[kk] >= T[0] - 1e-6) & (tg[kk] <= T[-1] + 1e-6)
                still = np.r_[np.hypot(*np.diff(P, axis=0).T) < 1e-6, False]; X[m], Z[m] = PchipInterpolator(T, P[:, 0])(tg[kk][m]), PchipInterpolator(T, P[:, 1])(tg[kk][m])
                for t, p, h in ph[1]:
                    if h is not None: yk.append((t, heading(h, p)))
                free = [q[0] for q in ph[1] if q[2] is None]
                if free: moving.append((free[0], free[-1]))
            else:
                _, a, b, pts, way = ph; ka, kb = (int(round((q - TSTART) * HZ)) for q in (a, b)); Q = []
                for p in pts:
                    if p[0] == "line": q = np.arange(ka, kb); sm = np.mod(dist[i, q], tr.L); q = q[sm > float(tr.of_road(p[1]))][::3]; xx, zz = normal(q); Q += list(zip(xx, zz))
                    else: Q.append(place(p, b if p == "out" else a))
                Q = np.array(Q); Q = Q[np.r_[True, np.hypot(*np.diff(Q, axis=0).T) > 0.8]]; u = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; c = CubicSpline(u, Q); f = np.linspace(0, u[-1], 2000); g = c(f); arc = np.r_[0, np.cumsum(np.hypot(*np.diff(g, axis=0).T))]
                k = np.arange(ka, kb + 1); v = np.maximum(vobs[n][k], 0.05); run = np.r_[0, np.cumsum((v[1:] + v[:-1]) / 2 / HZ)]; w = v.copy(); tt = tg[k]
                if isinstance(pts[0], tuple) and pts[0][0] == "in": w *= np.clip((tt - a) / 1.5, 0, 1)
                if pts[-1] == "out": w *= np.clip((b - tt) / 1.5, 0, 1)
                cw = np.r_[0, np.cumsum((w[1:] + w[:-1]) / 2)]; run = run + (arc[-1] - run[-1]) * cw / cw[-1]; run = np.clip(np.maximum.accumulate(run), 0, arc[-1]); p = c(np.interp(run, arc, f)); m = (kk >= ka) & (kk <= kb); X[m], Z[m] = p.T
                say(f"  {n}: drive {a:.1f}-{b:.1f}, curve {arc[-1]:.0f} m, measured wheel distance {np.sum(v) / HZ:.0f} m"); moving.append((a + 0.3, b)) if way == "f" else None
        m = np.isnan(X); X[m], Z[m] = nx[m], nz[m]; ends = (pad, pad if t1 else 3); jerk = np.full(len(kk), 1 / 0.12); X, Z = (calm(kk, p, jerk, ends, 60.0) for p in (X, Z))
        vx, vz = np.gradient(X) * HZ, np.gradient(Z) * HZ; v = np.hypot(vx, vz); way = np.degrees(np.unwrap(np.arctan2(vx, vz))); t = tg[kk]; use = np.zeros(len(kk), bool)
        for a, b in moving + [(t[0] - 1, t0)] + ([(t1, 1e9)] if t1 else []): use |= (t >= a - 1e-6) & (t <= b + 1e-6) & (v > 1.2)
        T = np.r_[t[use], [q[0] for q in yk]]; Y = np.r_[way[use], [q[1] for q in yk]]; o = np.argsort(T, kind="stable"); T, Y = T[o], Y[o]; keep = np.r_[True, np.diff(T) > 0.02]; T, Y = T[keep], Y[keep]
        Y = np.degrees(np.unwrap(np.radians(Y))); yaw = PchipInterpolator(T, Y, extrapolate=False)(np.clip(t, T[0], T[-1])); yaw = calm(kk, yaw, np.full(len(kk), 1 / 1.0), (3, 3), 700.0)
        out[n] = (kk[0], kk[-1] + 1, X, Z, np.radians(yaw), t1 is None)
    return out
