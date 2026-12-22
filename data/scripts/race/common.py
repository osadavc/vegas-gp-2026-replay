"""Shared loading and geometry for the race-data pipeline. World frame: X = x/10, Z = -y/10, Y = z/10 - 600 (metres)."""
import json, os
from pathlib import Path
import numpy as np, pandas as pd
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[3]
RAW, HERE = ROOT / "data/raw", Path(__file__).resolve().parent
OUT = Path(os.environ.get("RACE_OUT", ROOT / "public/data"))  # where race.json and telemetry.bin go
TRACK = Path(os.environ.get("RACE_TRACK", ROOT / "public/data/track.json"))
EPOCH = pd.Timestamp("2026-11-22T04:00:00Z")
# Lights out on the two clocks. Lap/race-control messages arrive about 0.4 s after the event; car position and speed do not
# (measured: position at the official crossing times is independent of speed when T0_CAR = 226.19).
T0_CAR, T0_MSG = 226.19, 226.59
HZ, TSTART, TEND = 10, -15.0, 5400.0
CAR_LENGTH, CAR_WIDTH = 5.4, 1.9
# Penalties added to the finishing time after the flag (seconds): Hadjar and Leclerc.
POST_PENALTY = {6: 10.0, 16: 10.0}

load = lambda n: json.loads((RAW / f"{n}.json").read_text())
def secs(dates, t0=T0_MSG):
    """OpenF1 date strings -> seconds since lights out."""
    return ((pd.to_datetime(pd.Series(dates), format="ISO8601", utc=True) - EPOCH).dt.total_seconds() - t0).to_numpy()

LAPS = pd.DataFrame(load("laps")).sort_values(["driver_number", "lap_number"]).reset_index(drop=True)
RESULT = {r["driver_number"]: r for r in load("session_result")}
NUMS = list(RESULT)  # classification order
STARTERS = [n for n in NUMS if n != 23]
GRID = {3: 1, 63: 2, 1: 3, 6: 4, 41: 5, 12: 6, 30: 7, 10: 8, 43: 9, 16: 10, 44: 11, 27: 12, 5: 13, 23: 14, 51: 15, 11: 16, 81: 17, 14: 18, 77: 19, 55: 20, 18: 21, 87: 22}

def official(n):
    """Official line-crossing times for car n: {(lap, line): t}, line 1/2 = sector lines, 3 = finish. Built backwards from the
    official total time, so every lap adds up to the published result to the millisecond."""
    g = LAPS[LAPS.driver_number == n].set_index("lap_number"); dur = g.lap_duration; out, end = {}, {}
    total = RESULT[n]["duration"]
    if total:
        t = total - POST_PENALTY.get(n, 0)
        for k in range(50, 0, -1):
            end[k] = t; t -= dur[k] if dur[k] == dur[k] else 0
    elif n != 23:
        t = 0.0
        for k in g.index:
            t += dur[k] - (0.42 if k == 1 else 0)  # the feed's lap 1 starts 0.42 s before lights out (median of 18 finishers)
            if t == t: end[k] = t
            else: break
    for k in g.index:
        r = g.loc[k]
        if k in end:
            out[k, 3] = end[k]
            if r.duration_sector_3 == r.duration_sector_3:
                out[k, 2] = end[k] - r.duration_sector_3
                if r.duration_sector_2 == r.duration_sector_2: out[k, 1] = out[k, 2] - r.duration_sector_2
        elif k - 1 in end and r.duration_sector_1 == r.duration_sector_1:
            out[k, 1] = end[k - 1] + r.duration_sector_1
            if r.duration_sector_2 == r.duration_sector_2: out[k, 2] = out[k, 1] + r.duration_sector_2
    return out

class Line:
    """A polyline in world X,Z with arc-length parameter; closed or open."""
    def __init__(self, x, z, closed):
        p = np.c_[x, z].astype(float); keep = np.r_[True, np.hypot(*np.diff(p, axis=0).T) > 0.3]; p = p[keep]
        if closed: p = np.vstack([p, p[:1]])
        self.s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; self.p = p; self.length = self.s[-1]; self.closed = closed
        self.fine = np.arange(0, self.length, 0.25); self.fp = np.c_[np.interp(self.fine, self.s, p[:, 0]), np.interp(self.fine, self.s, p[:, 1])]
        self.tree = cKDTree(self.fp)
    def at(self, s):
        if self.closed: s = np.mod(s, self.length)
        return np.interp(s, self.s, self.p[:, 0]), np.interp(s, self.s, self.p[:, 1])
    def project(self, x, z):
        d, i = self.tree.query(np.c_[x, z]); return self.fine[i], d

class Track:
    def __init__(self, path=TRACK):
        t = self.raw = json.loads(Path(path).read_text()); self.L, self.n = t["length"], t["count"]; self.step = self.L / self.n
        s = np.arange(self.n + 1) * self.step; wrap = lambda a: np.r_[a, a[:1]].astype(float)
        per = lambda a: CubicSpline(s, wrap(a), bc_type="periodic")
        self.fx, self.fy, self.fz = per(t["x"]), per(t["y"]), per(t["z"])
        self.line = Line(t["x"], t["z"], True)
        lin = lambda a: (lambda q: np.interp(np.mod(q, self.L), s, wrap(a)))
        self.wl, self.wr = lin(t["widthLeft"]), lin(t["widthRight"]); self.wallL, self.wallR = lin(t["wallLeft"]), lin(t["wallRight"])
        u = np.arange(0, self.L, 1.0); dx, dz = self.fx(u, 1), self.fz(u, 1)
        k = (dz * self.fx(u, 2) - dx * self.fz(u, 2)) / np.maximum(np.hypot(dx, dz), 1e-6) ** 3  # + = left turn
        self.kappa = lambda q: np.interp(np.mod(q, self.L), np.r_[u, self.L], np.r_[k, k[:1]])
    def frame(self, s):
        s = np.mod(s, self.L); dx, dz = self.fx(s, 1), self.fz(s, 1); m = np.hypot(dx, dz)
        return self.fx(s), self.fy(s), self.fz(s), dz / m, -dx / m  # x, y, z, leftX, leftZ
    def world(self, s, d):
        x, y, z, lx, lz = self.frame(s); return x + lx * d, y, z + lz * d
    def project(self, x, z):
        """World -> (s, d)."""
        s, _ = self.line.project(x, z)
        for _ in range(3):
            px, _, pz, lx, lz = self.frame(s); ex, ez = x - px, z - pz; s = s + np.clip(-ex * lz + ez * lx, -3, 3)
        px, _, pz, lx, lz = self.frame(s); return np.mod(s, self.L), (x - px) * lx + (z - pz) * lz
    def refine(self, x, z, s):
        """World -> (s, d) from a good first guess; keeps the lap count of the guess."""
        s = np.array(s, float)
        for _ in range(12):
            px, _, pz, lx, lz = self.frame(s); d = (x - px) * lx + (z - pz) * lz; s = s + np.clip((-(x - px) * lz + (z - pz) * lx) / np.clip(1 - self.kappa(s) * d, 0.4, 2.0), -3, 3)
        px, _, pz, lx, lz = self.frame(s); return s, (x - px) * lx + (z - pz) * lz

class SmoothTrack(Track):
    """The same road described from a calmer reference line. The published centreline has a ripple of a few centimetres every 20-30 m, which would make cars
    twitch. All motion is computed here and converted to the published centreline at the end. `road` is the published track."""
    def __init__(self, road, sigma=9.0):
        self.road, self.raw = road, road.raw; n = int(road.L); u = np.arange(n) * road.L / n; f = np.exp(-0.5 * (2 * np.pi * np.fft.fftfreq(n, road.L / n) * sigma) ** 2)
        P = [np.real(np.fft.ifft(np.fft.fft(q(u)) * f)) for q in (road.fx, road.fz)]; seg = np.hypot(*[np.diff(np.r_[p, p[:1]]) for p in P]); a = np.r_[0, np.cumsum(seg)]
        self.L = float(a[-1]); self.n = int(self.L // 2); self.step = self.L / self.n; k = np.arange(self.n + 1) * self.step
        x, z = (CubicSpline(a, np.r_[p, p[:1]], bc_type="periodic")(k) for p in P); per = lambda v: CubicSpline(k, np.r_[v[:-1], v[:1]], bc_type="periodic"); self.fx, self.fz = per(x), per(z)
        rs, rd = road.refine(x, z, np.interp(k, a, np.r_[u, road.L]))
        self._k, self._rs = k, rs; self.fy = per(road.fy(rs)); self.line = Line(x[:-1], z[:-1], True); lin = lambda v: (lambda q: np.interp(np.mod(q, self.L), k, np.r_[v[:-1], v[:1]]))
        self.wl, self.wr, self.wallL, self.wallR = lin(road.wl(rs) - rd), lin(road.wr(rs) + rd), lin(road.wallL(rs) - rd), lin(road.wallR(rs) + rd)
        w = np.arange(0, self.L, 1.0); dx, dz = self.fx(w, 1), self.fz(w, 1); c = (dz * self.fx(w, 2) - dx * self.fz(w, 2)) / np.maximum(np.hypot(dx, dz), 1e-6) ** 3; self.kappa = lambda q: np.interp(np.mod(q, self.L), np.r_[w, self.L], np.r_[c, c[:1]])
    def of_road(self, s):
        """Published distance -> distance on this line."""
        return np.floor(s / self.road.L) * self.L + np.interp(np.mod(s, self.road.L), self._rs, self._k)
    def to_road(self, s, x, z):
        """Distance on this line and world position -> (distance, d) on the published centreline, with the same lap count."""
        return self.road.refine(x, z, np.floor(s / self.L) * self.road.L + np.interp(np.mod(s, self.L), self._k, self._rs))

def true_s(s):
    """Strip distance of the pole-lap onboard -> distance on the FIA drawing; the table belongs to the circuit agent (data/scripts/geo/stripfix.py)."""
    import importlib.util
    f = importlib.util.spec_from_file_location("stripfix", ROOT / "data/scripts/geo/stripfix.py"); g = importlib.util.module_from_spec(f); f.loader.exec_module(g); return np.asarray(g.fx(np.asarray(s, float)), float)
