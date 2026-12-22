"""Build public/data/track.json from the FIA 2026 circuit CAD, the FIA pit-straight CAD, OSM/aerial imagery and the OpenF1 feed.

Sources and tags (see research/track/track.md):
  measured   centreline, 15.0 m track width, pit straight walls, garages, grid boxes, official lines and zones (FIA CAD),
             pit box spacing (where cars stopped, OpenF1), elevation (OpenF1 z)
  scaled     kerb and wall gaps read from photos and the 2022 aerial
  estimated  wall distances away from the pit straight, kerb lengths
Run: uv run --with numpy --with pandas --with scipy --with shapely python data/scripts/geo/build_track.py
"""
import json, glob
from pathlib import Path
import numpy as np, pandas as pd
from scipy.ndimage import gaussian_filter1d as gf
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline
from shapely.geometry import LineString, Polygon, Point
R = Path(__file__).resolve().parents[3]; GEO = R/"data/geo"; RAW = R/"data/raw"
cad = json.loads((GEO/"fia/circuit_2026.json").read_text()); pit_cad = json.loads((GEO/"fia/pit_straight.json").read_text())["layers"]
OFFICIAL = 6201.0
# ---------- centreline: CAD outline mid-line, light smoothing in corners, stronger on straights ----------
C0 = np.array(cad["centreline"])
G2 = lambda A, k: np.c_[gf(A[:, 0], k, mode="wrap"), gf(A[:, 1], k, mode="wrap")]
def keep(A, k): a = G2(A, k); b = G2(a, k); c = G2(b, k); return 3*a-3*b+c   # low-pass that does not pull corners inwards
fine, coarse = keep(C0, 9), keep(C0, 60)
def geom(P, ds):
    a = np.roll(P, -1, 0)-np.roll(P, 1, 0); m = np.hypot(*a.T); t = a/m[:, None]
    th = np.unwrap(np.arctan2(t[:, 1], t[:, 0])); k = (np.roll(P, -1, 0)-2*P+np.roll(P, 1, 0))/ds**2
    return t, k[:, 0]*-t[:, 1]+k[:, 1]*t[:, 0]
_, k0 = geom(coarse, .5); w = np.clip((np.abs(gf(k0, 30, mode="wrap"))-.0015)/.004, 0, 1); w = gf(w, 25, mode="wrap")[:, None]
P = fine*w+coarse*(1-w)
def resample(P, n, closed=True):
    q = np.vstack([P, P[:1]]) if closed else P; s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; u = np.arange(n)*s[-1]/n if closed else np.linspace(0, s[-1], n)
    return np.c_[np.interp(u, s, q[:, 0]), np.interp(u, s, q[:, 1])], s[-1]
# s = 0 on the control (timing) line: 1.6 m before the feed's crossing point, from the start line drawn at 92 m (official offset)
SHIFT = -1.6
P, L = resample(P, 12402); P = np.roll(P, -int(round(SHIFT/(L/12402))), 0)
N = 3100
def fair(X, tube=.095, m=4, rho=1e-4, rounds=4000):
    """Smoothest closed curve (least change of curvature) that stays within `tube` metres of X: removes the CAD's curvature ripple. ADMM."""
    n = len(X); w = 2*np.sin(np.pi*np.fft.fftfreq(n)); g = rho/(rho+np.abs(w)**(2*m)); Z = X.copy(); U = np.zeros_like(X)
    for _ in range(rounds):
        Y = np.real(np.fft.ifft(np.fft.fft(Z-U, axis=0)*g[:, None], axis=0)); V = Y+U-X; r = np.hypot(*V.T); Z = X+V*np.minimum(1, tube/np.maximum(r, 1e-9))[:, None]; U += Y-Z
    return Y
def respline(P, n):
    q = np.vstack([P, P[:1]]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    for _ in range(3):   # spline arc length, so the steps come out equal
        f = CubicSpline(s, q, bc_type="periodic"); u = np.linspace(0, s[-1], 16*len(P)+1); a = np.r_[0, np.cumsum(np.hypot(*np.diff(f(u), axis=0).T))]; s = np.interp(s, u, a)
    f = CubicSpline(s, q, bc_type="periodic"); return f(np.arange(n)*s[-1]/n), s[-1]
X, L = respline(P[::4], N); X1 = fair(X); print("smoothing moved the centreline by at most %.3f m" % np.hypot(*(X1-X).T).max())
X, L = respline(X1, N); st = L/N; t, kap = geom(X, st); left = np.c_[-t[:, 1], t[:, 0]]; S = np.arange(N)*st
tree = cKDTree(X)
def sd(p):
    p = np.atleast_2d(np.asarray(p, float)); _, i = tree.query(p); v = p-X[i]; ds = (v*t[i]).sum(1); return np.c_[(S[i]+ds) % L, (v*left[i]).sum(1)]
def at(s, d=0.0):
    s = np.asarray(s, float) % L; j = s/st; i = np.floor(j).astype(int) % N; f = (j-np.floor(j))[..., None]; k = (i+1) % N
    p = X[i]*(1-f)+X[k]*f; l = left[i]*(1-f)+left[k]*f; l = l/np.linalg.norm(l, axis=-1, keepdims=True); return p+l*np.asarray(d, float)[..., None]
# ---------- elevation: the feed's z (0.1 m), median per sample, smoothed ----------
Z = []
for f in sorted(glob.glob(str(RAW/"location_*.json"))):
    a = pd.DataFrame(json.loads(Path(f).read_text()))[["x", "y", "z"]].to_numpy(float); a = a[(a[:, 2] > 5900) & ((a[:, 0] != 0) | (a[:, 1] != 0))]; Z.append(a/10)
Z = np.vstack(Z); q = sd(Z[:, :2]); m = np.abs(q[:, 1]) < 9; h = pd.Series(Z[m, 2]).groupby((q[m, 0]/st).astype(int) % N).median().reindex(range(N))
h = pd.concat([h, h, h], ignore_index=True).interpolate(limit_direction="both").to_numpy()[N:2*N]-600; H = gf(h, 9, mode="wrap")
hat = lambda s: np.interp(np.asarray(s) % L, np.r_[S, L], np.r_[H, H[0]])
# ---------- edges and walls ----------
HW = 7.5; WL, WR = np.full(N, HW), np.full(N, HW)
def knots(pts): a = np.array(pts, float); return np.interp(S, a[:, 0], a[:, 1])
# wall foot = painted edge + gap read on the overhead strip of the pole lap (survey.py)
import sys; sys.path.insert(0, str(Path(__file__).parent)); import survey as V
GR = HW+knots(V.GAP_R); GL = HW+np.where(S < 281, .05, knots(V.GAP_L)); pe = knots([(5960, 0), (6000, 1.0), (6040, 3.5), (6080, 7.0), (6112, 10.), (6114, 0)]); GL += pe   # pit entry opens on the left up to the wedge at s = 6113
def ray(side, line, lo, hi, cap):
    """Distance from the centreline along the normal to a wall polyline, where it lies further out than the default wall."""
    ls = LineString(line)
    for i in range(N):
        if not (lo <= S[i] <= hi): continue
        n = left[i]*side; g = LineString([X[i], X[i]+n*cap]).intersection(ls); arr = GL if side > 0 else GR
        if g.is_empty: continue
        else: arr[i] = max(arr[i], Point(X[i]).distance(g))
# Turn 1 run-off: the far edge of the run-off area in the FIA pit drawing
big = max((np.array(q) for q in pit_cad["runoff"]), key=lambda q: Polygon(q).buffer(0).area); T1R = Polygon(big).buffer(0); T1R = max(T1R.geoms, key=lambda g: g.area) if hasattr(T1R, "geoms") else T1R; print("T1 run-off area %.0f m2" % T1R.area)
for i in np.where((S > 285) & (S < 400))[0]:
    g = LineString([X[i]-left[i]*4, X[i]-left[i]*140]).intersection(T1R.exterior)
    if not g.is_empty: GR[i] = max(GR[i], max(np.hypot(*(np.array(q.coords)-X[i]).T).max() for q in (g.geoms if hasattr(g, "geoms") else [g])))
# escape roads: Turn 5 (Koval goes straight on), Turn 12 (Strip north), Turn 14 (Strip south); run-off inside Turn 8 (painted)
def bump(arr, a, b, add): m = (S >= a) & (S <= b); x = (S[m]-a)/(b-a); arr[m] += add*np.sin(np.pi*x)**1.2
bump(GL, 1535, 1612, 13); bump(GR, 3205, 3290, 11)
sm = lambda a: np.maximum(gf(a, 1.5, mode="wrap"), HW+.05); pitm = (S <= 281) | (S >= L-16)   # paddock's pit wall stands at 7.55 m from s = -16 to 281 (docs/CONTRACTS.md)
GR, GL = sm(GR), np.where(pitm, HW+.05, sm(GL))
# straights: wall to wall from the overhead strip of the 2026 pole lap (survey.py, strip/). The FIA centreline is taken as the midpoint; 50 m blends to the FIA band
vid = json.loads((GEO/"walls_from_video.json").read_text()); half = np.interp(S, vid["s"], np.array(vid["left"])+np.array(vid["right"]))/2; raw_half = half.copy(); mix = np.zeros(N)
from straighten import straighten
for a_, b_, ca, cb in V.RUNS:   # few long straight pieces instead of every reading; ca/cb: this end meets a corner whose readings stay, so blend over 40 m
    q_ = (S >= a_) & (S <= b_); f_, k_, v_, e_ = straighten(S[q_], half[q_]); f_ = gf(f_, 3, mode="nearest"); u_ = np.clip(np.minimum((S[q_]-a_)/40 if ca else 1., (b_-S[q_])/40 if cb else 1.), 0, 1); u_ = u_*u_*(3-2*u_); half[q_] = half[q_]*(1-u_)+f_*u_; print("straightened", a_, b_, len(k_)-1, "pieces, largest change %.2f m;" % np.abs(half-raw_half)[q_].max(), " ".join("%d:%.2f" % z_ for z_ in zip(k_, v_)))
for a_, b_, _ in V.STRAIGHTS: u_ = np.clip(np.minimum((S-a_)/50, (b_-S)/50), 0, 1); mix = np.maximum(mix, u_*u_*(3-2*u_))
GL, GR = GL*(1-mix)+half*mix, GR*(1-mix)+half*mix
# Turn 14: the closed Strip goes straight on. Outline solved from the pole lap (frames 812 to 830), u along the Strip from the right wall at s = 5130, v to the right; wallRight is the distance to it, at most 22 m. The right wall bends 1.2 degrees outwards (TV stills 467 and 640: foot at x -776.9 at z 52, -777.5 at z 142)
UV14 = dict(far=[(34, 0), (120, 1.8), (224, 4.1)], end=[(224, 4.1), (224, -31.5)], msc=[(224, -31.5), (128, -29.5), (110, -30), (103.5, -31.2), (97, -35.6), (93, -38.3), (91., -41.), (90.5, -44), (91.2, -48.5)])
foot = lambda s_: (lambda i: X[i]-left[i]*(HW+.5))(int(round(s_/st))); d_ = foot(5172)-foot(5084); d_ /= np.hypot(*d_); o_ = foot(5084)+d_*((foot(5130)-foot(5084))@d_); r_ = -left[int(round(5130/st))]   # direction of the Strip: the wall line over 90 m, because the FIA centreline swings by 2 degrees here
r_ = r_-d_*(r_@d_); r_ /= np.hypot(*r_); W14 = {k: np.array([o_+d_*u+r_*v for u, v in q]) for k, q in UV14.items()}
i1 = int(round(5250/st)); W14["msc"] = np.r_[W14["msc"], [X[i1]-left[i1]*GR[i1]]]; rng14 = LineString(np.r_[W14["far"], W14["end"][1:], W14["msc"][1:]])
for i in range(int(5168/st), i1+1):
    g = LineString([X[i]-left[i]*3, X[i]-left[i]*22]).intersection(rng14); GR[i] = 22. if g.is_empty else min(Point(X[i]).distance(q) for q in getattr(g, "geoms", [g]))
j_ = np.arange(int(5160/st), i1+4); GR[j_] = np.maximum(gf(GR, 1.)[j_], HW+.4)
(GEO/"t14_escape.json").write_text(json.dumps({k: [[round(float(p[0]), 2), round(float(-p[1]), 2)] for p in q] for k, q in W14.items()})); print("Turn 14 outer wall: s, wallRight", [(round(i*st), round(float(GR[i]), 1)) for i in range(int(5160/st), i1+4, 3)])
# Strip before Turn 14: the FIA centreline weaves by +-0.4 m here, the real walls and lines run straight (TV stills 467 and 640 of the race); lines fitted to our own wall feet, so no wall moves more than about 0.5 m
def straight_feet(arr, side, a, b, blend):
    i = np.where((S >= a) & (S <= b))[0]; Q = X[i]+left[i]*(side*arr[i])[:, None]; c = Q.mean(0); u = np.linalg.svd(Q-c)[2][0]; m = np.array([-u[1], u[0]]); d = ((c-X[i])@m)/(left[i]*side@m)
    w = np.clip(np.minimum((S[i]-a)/blend[0], (b-S[i])/blend[1]), 0, 1); w = w*w*(3-2*w); print("straight", "L" if side > 0 else "R", a, b, "largest change %.2f m" % np.abs((d-arr[i])*w).max()); arr[i] = arr[i]*(1-w)+d*w
straight_feet(GR, -1, 4900, 5171, (50, 4)); straight_feet(GL, 1, 4900, 5150, (50, 40))
# Turn 3: open on the left. Outer wall solved from 13 pole-lap frames (112 to 147): 23 panel joints, F1 board pitch 9.4 m against 9.0 m known, +-2 m (first part to the corner +-6 m). wallLeft is the distance to it, at most 22 m
i0, i1 = int(round(520/st)), int(round(718/st)); W3 = dict(a=[X[i0]+left[i0]*GL[i0], (162., 79.6)], b=[(162., 79.6), (153.5, 77.6), (145., 80.0), (137., 84.8), (129., 90.6), (121.7, 96.3), (115., 99.8), (108.3, 102.8), (102.6, 106.6), (98.1, 110.3), (93.8, 114.2), (89.4, 118.1), (85., 121.9), (80.6, 125.8), (78., 128.1)],
          c=[(78., 128.1), (75.9, 125.3), (54.4, 129.6)], d=[(54.4, 129.6), (54.0, 135.4), (53.4, 147.2), (52.8, 158.8), (52.3, 170.2), (52.0, 181.7), X[i1]+left[i1]*GL[i1]])   # x and -z, as X
rng3 = LineString(np.vstack([np.array(W3[k], float) for k in "abcd"]))
for i in range(i0+1, i1):
    g = LineString([X[i]+left[i]*3, X[i]+left[i]*22]).intersection(rng3); GL[i] = 22. if g.is_empty else min(Point(X[i]).distance(q) for q in getattr(g, "geoms", [g]))
j_ = np.arange(i0-3, i1+4); GL[j_] = np.maximum(gf(GL, 1.)[j_], HW+.05)
(GEO/"t3_runoff.json").write_text(json.dumps({k: [[round(float(q[0]), 2), round(float(-q[1]), 2)] for q in v_] for k, v_ in W3.items()})); print("Turn 3 outer wall: s, wallLeft", [(round(i*st), round(float(GL[i]), 1)) for i in range(i0-3, i1+4, 6)])
edge = np.minimum(HW, half-.5); WL = WL*(1-mix)+edge*mix; WR = WR*(1-mix)+edge*mix
WL, WR = np.minimum(WL, GL-.05), np.minimum(WR, GR-.05); assert np.allclose(GL[pitm], 7.55) and (GL > WL).all() and (GR > WR).all()
# ---------- pit lane: FIA CAD fast-lane polygon on the straight, map edge at the entry ----------
ring = Polygon(pit_cad["pitlane"][0]); Rg = np.array([ring.exterior.interpolate(v).coords[0] for v in np.arange(0, ring.exterior.length, .5)])
qd = sd(Rg); ss = np.where(qd[:, 0] > L/2, qd[:, 0]-L, qd[:, 0])
def lane(s0):
    pr = np.array([at(s0, 0.), at(s0, 34.)]); g = LineString(pr).intersection(ring)
    if g.is_empty: return None
    g = max(g.geoms, key=lambda q: q.length) if hasattr(g, "geoms") else g; b = np.array(g.coords); dd = np.hypot(*(b-pr[0]).T); return dd.min(), dd.max()
ctrl = []
inf = np.array(cad["pitInnerEdge_sd"]); inf[:, 0] -= SHIFT
for s0 in np.arange(-346, -62, 6.): ctrl.append((s0, np.interp(s0, inf[:, 0], inf[:, 1])+np.interp(s0, [-346, -290, -200, -80], [-2.2, .2, 1.6, 2.1])))
for s0 in np.arange(-58, 366, 2.):
    r = lane(s0)
    if r and r[1]-r[0] > 2.6: ctrl.append((s0, (r[0]+r[1])/2 if r[1]-r[0] < 7.5 else r[0]+2))
ctrl = [(-420, 3.2), (-344.7, 4.8), (-294.7, 5.5), (-244.7, 6.1), (-194.7, 6.9), (-169.7, 9.2), (-144.7, 12.4), (-128.7, 14.5)]+sorted(c for c in ctrl if c[0] > -122)+[(372, 5.6), (385, 5.0), (400, 4.7), (418, 4.4), (450, 3.6), (490, 2.6)]
ctrl = np.array(ctrl); Q = at(ctrl[:, 0], ctrl[:, 1]); Q, PL = resample(Q, 1600, closed=False)
f = 1600/PL; pad = np.r_[np.repeat(Q[:1], 60, 0), Q, np.repeat(Q[-1:], 60, 0)]; Qs = np.c_[gf(pad[:, 0], 3*f), gf(pad[:, 1], 3*f)][60:-60]; Qs[0], Qs[-1] = Q[0], Q[-1]
n = int(PL/1.0); PT, PL = resample(Qs, n, closed=False); ps = np.r_[0, np.cumsum(np.hypot(*np.diff(PT, axis=0).T))]; pt = np.gradient(PT, axis=0); pt /= np.linalg.norm(pt, axis=1)[:, None]
psd = sd(PT); py = gf(hat(psd[:, 0]), 6)
path_at = lambda p: ps[np.argmin(np.hypot(*(PT-p).T))]
for q_ in psd:   # where the pit lane and the track share one road, the left wall is the pit lane's outer wall
    if 5950 < q_[0] < 6112 or 318 < q_[0] < 400: i = int(round(q_[0]/st)) % N; m = np.abs(np.arange(N)-i) <= 1; GL[m] = np.maximum(GL[m], q_[1]+2.3)
m = ((S > 5940) & (S < 6110)) | ((S > 320) & (S < 420)); GL = np.where(m, gf(GL, 2), GL)
# Turn 17 exit, s 6016 to 6205. The overview map (our centreline) runs up to 8 m left of the road here; the detailed FIA pit drawing (s 6145 on), OSM, the race feed and the stills agree on the line below.
# Left edge s 6036 to 6145: painted line of 15 pole-lap frames solved together with the camera places (both ends fit within 0.25 m). Pit wall: pole lap up to 6142, then the drawing; from 6178.7 the straight line of the paddock's wall.
import os
if os.environ.get("T17", "0") == "1":   # off until the race data moves with it: run with T17=1 for data/geo/pending/track_t17.json
    from scipy.interpolate import PchipInterpolator
    k17 = np.array([(6010, 7.5), (6036, 7.42), (6044, 7.24), (6052, 7.0), (6060, 6.57), (6068, 5.89), (6076, 5.03), (6084, 4.08), (6092, 3.08), (6100, 2.11), (6108, 1.26), (6116, .52), (6124, -.1), (6132, -.53), (6140, -.67), (6148, -.4), (6154, .2), (6160, 1.23), (6166, 2.5), (6172, 3.9), (6178, 5.25), (6184, 6.2), (6190, 6.9), (6197, 7.3), (6206, 7.5)])
    w17 = np.array([(6118.5, 4.75), (6124, 4.25), (6129, 3.75), (6135, 3.05), (6142, 2.4), (6150, 2.15), (6158, 2.65), (6166, 3.6), (6170, 4.2), (6174, 4.85), (6178.7, 5.76), (6185, 6.68), (6190, 7.16), (6194.7, 7.45), (6198, 7.55)])
    u17 = np.where(S < 100, S+L, S); m17 = (u17 >= 6010) & (u17 <= 6206); WR0 = WR.copy(); WL[m17] = gf(PchipInterpolator(*k17.T)(np.arange(6000, 6216, st/2).clip(6010, 6206)), 3)[np.clip(((u17[m17]-6000)/(st/2)).round().astype(int), 0, None)]
    gap17 = np.maximum(GR-WR0, .8); band = np.interp(u17, [6010, 6060, 6140, 6172, 6200], [15.0, 15.0, 15.3, 15.3, 15.0]); WR[m17] = (band-WL)[m17]; GR[m17] = (WR+gap17)[m17]; n17 = (u17 >= 6118.5) & (u17 <= 6198); GL[n17] = PchipInterpolator(*w17.T)(u17[n17])
    assert (GL > WL+.04).all() and (GR > WR).all(); print("Turn 17: left edge %.2f to %.2f, right wall at most %.1f" % (WL[m17].min(), WL[m17].max(), GR[m17].max()))
yaw = lambda d: float(np.arctan2(d[0], -d[1]))   # world X = x, Z = -y; forward = (sin yaw, 0, cos yaw)
# boxes: where each team's cars actually stopped in the race; the feed runs 9.5 m long on this straight (pole box vs start line)
stops = dict(mclaren=62.0, mercedes=88.7, redbull=108.1, ferrari=129.4, williams=148.9, racingbulls=169.2, astonmartin=188.2, haas=209.0, audi=228.9, alpine=248.9, cadillac=269.8)
BOX_D = 16.6; boxes = []
for team, s0 in stops.items():
    s1 = s0-9.5-SHIFT; p = at(s1, BOX_D); d = at(s1+1, BOX_D)-at(s1-1, BOX_D); d /= np.hypot(*d); boxes.append(dict(team=team, x=p[0], y=float(hat(s1)), z=-p[1], yaw=yaw(d), pathS=float(path_at(at(s1, 12.)))))
# ---------- grid: FIA CAD boxes. Start line at 92.0 m (official offset 0.092 km); box front 2.2 m behind it; 8 m between slots ----------
START = 92.0; FRONT = 2.2; NOSE = .3; OVERHANG = 2.75; grid = []
for k in range(22):
    s1 = START-FRONT-NOSE-OVERHANG-8.0*k; d = -3.85 if k % 2 == 0 else 3.45; p = at(s1, d); u = at(s1+1.5, d)-at(s1-1.5, d); u /= np.hypot(*u)
    grid.append(dict(position=k+1, x=p[0], y=float(hat(s1)), z=-p[1], yaw=yaw(u), s=s1 % L, d=d))
if os.environ.get("T17", "0") == "1":   # slots 11 to 22 move sideways with the corrected road (list by race-data); boxes 14, 18 and 22 are visible in pole-lap frames 949, 953 and 956 and fit within about 0.3 m
    grid = json.loads((GEO/"pending/race/grid_t17.json").read_text())["grid"]
# ---------- corners, zones ----------
names = {1: (296, "L"), 2: (356, "L"), 3: (555, "R"), 4: (676, "R"), 5: (1572, "R"), 6: (1868, "L"), 7: (2057, "L"), 8: (2110, "R"), 9: (2239, "L"), 10: (2745, "R"), 11: (3040, "L"), 12: (3252, "L"), 13: (3950, "L"), 14: (5206, "L"), 15: (5252, "R"), 16: (5328, "L"), 17: (6095, "L")}
ks = gf(kap, 3, mode="wrap"); corners = []
PIN = {1: 299.8, 2: 349.7, 3: 545.6, 4: 695.4, 5: 1578.7, 6: 1888.5, 7: 2060.3, 8: 2104.3, 9: 2234.2, 10: 2723.8, 11: 3037.5, 12: 3249.4, 13: 3948.8, 14: 5207.8, 15: 5255.7, 16: 5327.7, 17: 6051.1}   # published marker positions: long corners have a flat curvature peak, so the marker must not slide
for num, (s0, dr) in names.items():
    half = {1: 4, 2: 6, 3: 60, 4: 60, 6: 90, 10: 90, 11: 90, 13: 0, 17: 70}.get(num, 26); i0 = int(s0/st); idx = np.arange(i0-int(half/st), i0+int(half/st)+1) % N
    sg = 1 if dr == "L" else -1; i = int(round(PIN[num]/st)) % N; corners.append(dict(number=num, s=float(S[i]), x=float(X[i, 0]), z=float(-X[i, 1]), direction=dr)); names[num] = (S[i], dr, 1/max(1e-6, abs(ks[i])))
# map positions were read with 0 at the feed's crossing point; move them by SHIFT like everything else
z = lambda v: float((v-SHIFT) % L)
zones = [dict(**{"from": z(774), "to": z(1540)}), dict(**{"from": z(3397), "to": z(5106)}), dict(**{"from": z(5395), "to": z(5917)})]
kerbs = [{"from": float(a_), "to": float(b_), "side": c_, "width": w_, "kind": "flat"} for a_, b_, c_, w_ in V.KERBS]   # seen on the 2026 pole lap
r = lambda a, k=3: [round(float(v), k) for v in a]
lim = [path_at(at(-47., 21.)), path_at(at(291., 12.5))]
T = dict(name="Las Vegas Strip Circuit", length=round(float(L), 3), step=float(st), count=N, x=r(X[:, 0], 6), y=r(H, 5), z=r(-X[:, 1], 6), leftX=r(left[:, 0], 7), leftZ=r(-left[:, 1], 7), widthLeft=r(WL), widthRight=r(WR), wallLeft=r(GL), wallRight=r(GR),
  sectors=[1693.0, 3428.0], corners=corners, straightModeZones=zones, overtakeMode=[dict(detection=z(5349), activation=z(5389))], grid=grid,
  pit=dict(entryS=float((-350) % L), exitS=float(419-SHIFT), speedLimitKph=80, x=r(PT[:, 0]), y=r(py), z=r(-PT[:, 1]), limitStart=float(lim[0]), limitEnd=float(lim[1]), boxes=boxes), kerbs=kerbs,
  lines=dict(timing=0.0, start=START, sc1=z(5979), sc2=z(419), speedTrap=z(5050), straightModeLowGrip=[z(824), z(3436), z(5447)]), source="Centreline, pit straight and Turn 1: FIA 2026 map and pit drawing (measured). Walls on the straights: 2026 pole-lap onboard, scaled by lane spacing (about 4%). Walls at corners: FIA 15 m band plus gaps read on the same footage (about 0.5 m; run-offs outside Turns 3, 4, 5, 12 and 14 estimated). Method and error per section: research/track/widths.md")
DRAFT = GEO/"track_draft.json"; DRAFT.write_text(json.dumps(T))   # publish_track.py checks the draft and copies it to public/data/track.json
# ---------- checks ----------
seg = np.hypot(*(np.roll(X, -1, 0)-X).T); turn = np.degrees(np.abs(np.diff(np.unwrap(np.arctan2(t[:, 1], t[:, 0])))))
print(f"length {L:.1f} (official 6201)  step {st:.4f}  gap min/max {seg.min():.3f}/{seg.max():.3f}  max turn per sample {turn.max():.2f} deg  min radius {1/np.abs(ks).max():.1f} m")
print("sum of turning (deg)", round(float(np.degrees((ks*st).sum())), 1), " elevation", H.min().round(2), H.max().round(2), " max grade %", round(float(np.abs(np.gradient(H, st)).max()*100), 2))
print("corners", [(c["number"], round(c["s"]), c["direction"], round(names[c["number"]][2], 1)) for c in corners])
print("walls R", GR.min().round(2), GR.max().round(2), "L", GL.min().round(2), GL.max().round(2)); ed = LineString(np.vstack([X+left*HW, (X+left*HW)[:1]])); print("left edge simple", ed.is_simple, " right edge simple", LineString(np.vstack([X-left*HW, (X-left*HW)[:1]])).is_simple)
print("pit path", round(float(PL), 1), "m, limit", [round(float(v), 1) for v in lim], "limited", round(float(lim[1]-lim[0]), 1), " max turn/m", round(float(np.degrees(np.abs(np.diff(np.unwrap(np.arctan2(pt[:, 1], pt[:, 0]))))).max()), 2))
for a_, b_, e_ in V.STRAIGHTS: q_ = (S > a_+50) & (S < b_-50); w_ = (GL+GR)[q_]; print("straight", a_, b_, "wall to wall min/median/max %.1f %.1f %.1f" % (w_.min(), np.median(w_), w_.max()))
print("grid", [(g["position"], round(g["s"], 1), g["d"]) for g in grid][::7]); print("boxes", [(b["team"], round(b["pathS"], 1)) for b in boxes]); print("zones", zones)
np.savez(GEO/"track_frame.npz", X=X, left=left, H=H, S=S, L=L, GL=GL, GR=GR, PT=PT, py=py)
