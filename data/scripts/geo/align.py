"""Fit OSM lat/lon to the OpenF1 frame and write data/geo/frame.json. World: X=x/10, Z=-y/10 (metres)."""
import json, math, collections
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
R = Path(__file__).resolve().parents[2]
osm = json.loads((R/"geo/osm.json").read_text())["elements"]
c = collections.Counter(); circ = []
for e in osm:
    t = e.get("tags", {}); k = "building" if "building" in t else "part" if "building:part" in t else "hw:"+t["highway"] if "highway" in t else "other"
    c[k] += 1
    if t.get("highway") == "raceway" or t.get("type") == "circuit" or "Grand Prix" in str(t) or "raceway" in str(t): circ.append((e["type"], e["id"], {a: t[a] for a in list(t)[:8]}, len(e.get("geometry", []))))
print(len(osm), c.most_common(14)); [print(x) for x in circ[:25]]
lat0, lon0 = 36.1147, -115.1660
kx, ky = 111412.84*math.cos(math.radians(lat0)) - 93.5*math.cos(math.radians(3*lat0)), 111132.92 - 559.82*math.cos(math.radians(2*lat0)) + 1.175*math.cos(math.radians(4*lat0))
enu = lambda la, lo: ((lo-lon0)*kx, (la-lat0)*ky)
mv = json.loads((R/"geo/multiviewer.json").read_text()); line = np.array([mv["x"], mv["y"]], float).T/10
rel = next(e for e in osm if e["type"] == "relation" and e["id"] == 16696508)
pts = []
for m in rel["members"]:
    if m["type"] != "way" or not m.get("geometry") or "pit" in m.get("role", ""): continue
    q = np.array([enu(p["lat"], p["lon"]) for p in m["geometry"]])
    for a, b in zip(q[:-1], q[1:]):
        n = max(1, int(np.hypot(*(b-a))//2)); pts.append(a+(b-a)*np.linspace(0, 1, n, endpoint=False)[:, None])
pts = np.vstack(pts); print("circuit relation points", len(pts), "extent", np.ptp(pts, 0), "telemetry extent", np.ptp(line, 0))
def tf(p, q): s, a, tx, ty = p; ca, sa = math.cos(a), math.sin(a); return s*(q@np.array([[ca, sa], [-sa, ca]]))+[tx, ty]
def inv(p, w): s, a, tx, ty = p; ca, sa = math.cos(a), math.sin(a); return ((w-[tx, ty])/s)@np.array([[ca, -sa], [sa, ca]])
tree = cKDTree(pts); best = None
m = (line.max(0)+line.min(0))/2 - (pts.max(0)+pts.min(0))/2
for a0 in np.radians([-8, 0, 8]):
    def cost(p):  # both directions, so the line cannot collapse onto a few segments
        return np.r_[tree.query(inv(p, line))[0], cKDTree(line_dense).query(tf(p, pts[::4]))[0]]
    line_dense = np.vstack([u+(v-u)*np.linspace(0, 1, 6, endpoint=False)[:, None] for u, v in zip(line, np.roll(line, -1, 0))])
    r = least_squares(cost, [1, a0, *m], bounds=([.98, -.5, -3000, -3000], [1.02, .5, 3000, 3000]), x_scale=[.01, .01, 10, 10], loss="soft_l1", f_scale=4, max_nfev=60)
    print("start %.0f deg -> cost %.1f" % (math.degrees(a0), r.cost))
    if best is None or r.cost < best.cost: best = r
d = tree.query(inv(best.x, line))[0]
print("scale %.5f rot %.3f deg t (%.1f, %.1f)" % (best.x[0], math.degrees(best.x[1]), *best.x[2:]), "residual m: median %.1f p90 %.1f max %.1f" % (np.median(d), np.percentile(d, 90), d.max()))
json.dump({"lat0": lat0, "lon0": lon0, "mPerDegLon": kx, "mPerDegLat": ky, "scale": best.x[0], "rotationRad": best.x[1], "tx": best.x[2], "ty": best.x[3],
  "note": "e=(lon-lon0)*mPerDegLon; n=(lat-lat0)*mPerDegLat; x=scale*(e*cos-n*sin)+tx; y=scale*(e*sin+n*cos)+ty; world X=x, Z=-y; Blender (x,y)", "residual": {"median": float(np.median(d)), "p90": float(np.percentile(d, 90))}}, open(R/"geo/frame.json", "w"), indent=1)
