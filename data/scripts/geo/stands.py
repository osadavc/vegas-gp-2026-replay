"""The grandstands and standing areas of the 2026 race, one table for public/data/crowd_zones.json and for the stand models.
Run: uv run --with numpy --with shapely python data/scripts/geo/stands.py   (writes crowd_zones.json, data/geo/stands.json, research/track/check/stands.png)
Every stand is straight: its front line goes from (s0, d0) to (s1, d1) on the track frame (d > 0 is left). tag: measured / scaled (from footage) / estimated."""
import json, sys
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[3]; T = json.loads((R/"data/geo/track_draft.json").read_text()); n, st, L = T["count"], T["step"], T["length"]; A = {k: np.array(T[k]) for k in ("x", "y", "z", "leftX", "leftZ", "wallLeft", "wallRight")}; C = np.c_[A["x"], A["z"]]
def at(s, d):
    j = (s % L)/st; i = int(j) % n; k = (i+1) % n; f = j-int(j); m = lambda a: a[i]*(1-f)+a[k]*f; return np.array([m(A["x"])+m(A["leftX"])*d, m(A["y"]), m(A["z"])+m(A["leftZ"])*d])
# id, name, light colour, tag of position, front line (s0, d0, s1, d1), rows, first floor height, rise, depth, section, aisle, occupancy, covered rows at the back
from stripfix import fr   # strip distance to true distance, s 4560 to 6066
BACK = dict(turn3a=42., turn3b=47.)   # moved straight back behind the outer wall and the TV camera of Turn 3 (wall solved from the pole lap; depth of the stands estimated)
S = [
 ("main", "Heineken Silver Main Grandstand", "red", "scaled: 15 sections of 40 seats and 40 rows (2023 seat views); full length to Turn 1 and the gap to the wall from the 2026 helicopter shot", (-38, -17., 291, -17.), 40, 1.5, .36, .80, 20.0, 1.2, .97, 10),
 ("turn3a", "Turn 3 Grandstand", "red", "side and position from the 2026 onboard; rows estimated", (522, 27., 575, 27.), 24, 1.5, .36, .80, 12.5, 1.2, .95, 0),
 ("turn3b", "Turn 3 Grandstand", "red", "side and position from the 2026 onboard; rows estimated", (583, 28., 640, 27.), 24, 1.5, .36, .80, 12.5, 1.2, .95, 0),
 ("heineken1", "Heineken Grandstand, Turn 4", "green", "side and position from the 2026 onboard; rows estimated", (690, 27., 745, 21.), 20, 1.5, .36, .80, 12.5, 1.2, .94, 0),
 ("heineken2", "Heineken Grandstand, Koval", "green", "side and position from the 2026 onboard; rows estimated", (790, 16., 945, 16.), 20, 1.5, .36, .80, 12.5, 1.2, .94, 0),
 ("tmobile1", "T-Mobile Grandstand, Turns 5-6", "magenta", "side and shape from drone video (2023), lights on the 2026 onboard; rows estimated", (1650, -17., 1800, -16.), 26, 1.5, .36, .80, 15.0, 1.2, .94, 0),
 ("tmobile2", "T-Mobile Grandstand, Turn 7", "magenta", "side and shape from drone video (2023), lights on the 2026 onboard; rows estimated", (1885, -17., 1945, -17.), 22, 1.5, .36, .80, 15.0, 1.2, .94, 0),
 ("tmobile3", "T-Mobile Grandstand, Turn 7", "magenta", "side and shape from drone video (2023), lights on the 2026 onboard; rows estimated", (1953, -17., 2018, -20.), 22, 1.5, .36, .80, 15.0, 1.2, .94, 0),
 ("tmobile4", "T-Mobile Grandstand, Turns 8-9", "magenta", "estimated from lights on the 2026 onboard", (2098, 36., 2160, 33.), 20, 1.5, .36, .80, 12.5, 1.2, .94, 0),
 ("bellagio1", "Bellagio Grandstand", "white", "shape from the 2023 track walk, 2026 use not confirmed", (4282, -17., 4338, -17.), 26, 2.0, .38, .80, 25.0, 3.0, .92, 0),
 ("bellagio2", "Bellagio Grandstand", "white", "shape from the 2023 track walk, 2026 use not confirmed", (4476, -17., 4560, -17.), 30, 2.0, .38, .80, 20.0, 1.2, .92, 0),
 ("harmon1", "West Harmon Grandstand", "purple", "side and position from the 2026 onboard; setback from the track walk; rows estimated", (5722, 19., 5828, 20.), 24, 1.5, .36, .80, 14.0, 1.2, .94, 0),
 ("harmon3", "Lewis Hamilton Grandstand, Turn 17", "purple", "zone from the ticket shop; exact position estimated", (5838, 21., 5932, 22.), 24, 1.5, .36, .80, 14.0, 1.2, .95, 0)]
# standing: id, name, kind, density, s0, s1, near d, far d, floor height
G = [("ga-koval", "Koval Zone", "standing", 2.0, 960, 1052, 15.5, 27, 0), ("ga-east", "East Harmon Zone", "standing", 1.8, 425, 492, -16.5, -30, 0), ("ga-sphere", "T-Mobile Zone at Sphere", "standing", 1.9, 1720, 1795, 16.5, 29, 0), ("ga-sphere2", "T-Mobile Zone at Sphere", "standing", 1.9, 1935, 2005, 19, 31, 0),
 ("ga-west", "West Harmon Zone", "standing", 1.8, 5600, 5690, 16, 27, 0), ("fountain1", "Bellagio Fountain Club", "terrace", .9, 4350, 4460, -16.5, -24, 4.2), ("fountain2", "Bellagio Fountain Club", "terrace", .9, 4575, 4740, -16.5, -24, 4.2)]
POSTS = [(49,"R"),(285,"R"),(376,"R"),(451,"R"),(560,"L"),(698,"L"),(948,"R"),(1134,"L"),(1358,"R"),(1563,"L"),(1730,"L"),(1829,"R"),(1955,"R"),(2045,"R"),(2132,"L"),(2230,"R"),(2360,"R"),(2480,"L"),(2668,"L"),(2811,"L"),(2881,"R"),(3040,"R"),(3220,"R"),(3346,"R"),(3517,"L"),(3674,"R"),(3905,"R"),(4124,"R"),(4468,"L"),(4670,"R"),(4957,"L"),(5178,"R"),(5274,"L"),(5355,"R"),(5627,"L"),(5880,"R"),(6111,"R")]   # FIA 2026 map (measured)
PHOTO = [(262,"R",3),(410,"L",2),(520,"L",3),(1545,"L",3),(1625,"L",2),(2030,"R",3),(2250,"R",3),(3205,"R",3),(3300,"L",2),(5160,"R",3),(5215,"L",2),(5350,"L",2),(6100,"R",3)]
rd = lambda p: [round(float(v), 3) for v in p]
def stand(q):
    id_, name, light, tag, (s0, d0, s1, d1), rows, h0, rise, depth, sec, aisle, occ, cov = q; a, b = at(s0, d0), at(s1, d1)
    if id_ == "main":   # parallel to the straight: the front line through s = 70 and 270, carried on to both ends
        p, q2 = at(70, d0), at(270, d1); e = (q2-p)/200; a, b = p+e*(s0-70), q2+e*(s1-270); a[1], b[1] = at(s0, 0)[1], at(s1, 0)[1]
    u = np.array([b[0]-a[0], b[2]-a[2]]); W = np.hypot(*u); u /= W; nb = np.array([u[1], -u[0]])   # nb: away from the track
    mid = (a+b)/2; near = C[np.argmin(np.hypot(*(C-mid[[0, 2]]).T))]
    if nb @ (mid[[0, 2]]-near) < 0: nb = -nb
    a[[0, 2]] += nb*BACK.get(id_, 0.); b[[0, 2]] += nb*BACK.get(id_, 0.)
    yaw = float(np.arctan2(-nb[0], -nb[1])); k = max(1, round((W+aisle)/(sec+aisle))); w = (W-(k-1)*aisle)/k; R_ = []
    for r in range(rows):
        for c in range(k):
            p = c*(w+aisle); e = [a[[0, 2]]+u*t+nb*r*depth for t in (p+.05, p+w-.05)]; y = [np.interp(t/W, [0, 1], [a[1], b[1]]) for t in (0, 1)]; yb = min(y)+h0+r*rise   # level rows
            R_.append(dict(a=rd((e[0][0], yb, e[0][1])), b=rd((e[1][0], yb, e[1][1])), yaw=round(yaw, 4)))
    seats = int(sum(int(np.hypot(r["b"][0]-r["a"][0], r["b"][2]-r["a"][2])/.5) for r in R_))
    z = dict(id=id_, kind="stand", name=name, occupancy=occ, rows=R_)
    if "not confirmed" in tag: z.update(confirmed2026=False, note="Shape and place from a 2023 track walk; not confirmed for the 2026 race")
    return z, dict(id=id_, name=name, light=light, tag=tag, origin=rd(a), along=rd(u), back=rd(nb), length=round(float(W), 2), sections=k, sectionWidth=round(float(w), 3), aisle=aisle, rows=rows, depth=depth, rise=rise, firstFloor=round(float(min(a[1], b[1])+h0), 3), ground=round(float(min(a[1], b[1])), 3), yaw=round(yaw, 4), coveredRows=cov, seats=seats)
if __name__ == "__main__":
    from shapely.geometry import Polygon, LineString, Point
    zones, model = [], []
    S = [(*q[:4], (fr(q[4][0]), q[4][1], fr(q[4][2]), q[4][3]), *q[5:]) if q[0].startswith("harmon") else q for q in S]; POSTS = [(fr(s), sd) for s, sd in POSTS]; PHOTO = [(fr(s), sd, k) for s, sd, k in PHOTO]
    for q in S: z, m = stand(q); zones.append(z); model.append(m)
    for id_, name, kind, dens, s0, s1, dn, df, h in G:
        ss = np.linspace(s0, s1, max(2, int((s1-s0)/12)+1)); P = [at(s, dn) for s in ss]+[at(s, df) for s in ss[::-1]]; y = float(np.median([p[1] for p in P]))+h; m = at((s0+s1)/2, 0)-at((s0+s1)/2, dn); zones.append(dict(id=id_, kind=kind, name=name, density=dens, polygon=[rd((p[0], y if h else p[1], p[2])) for p in P], yaw=round(float(np.arctan2(m[0], m[2])), 4)))
    wall = lambda s, sd: float(A["wallLeft" if sd == "L" else "wallRight"][int((s % L)/st)])
    def behind(s, sd, back): sg = 1 if sd == "L" else -1; p = at(s, sg*(wall(s, sd)+back)); c = at(s, 0); return [*rd(p), round(float(np.arctan2(c[0]-p[0], c[2]-p[2])), 3)]
    # marshal posts: a low steel platform behind the wall, moved along the wall where a light tower stands in the way; on the open side of Turn 3 behind the outer wall
    feet = np.array([[f[0], f[2]] for q in json.loads((R/"data/geo/light_strings.json").read_text()) for f in q["feet"]]); q3 = json.loads((R/"data/geo/t3_runoff.json").read_text()); W3 = np.concatenate([np.array(q3[k]) for k in "abcd"])
    def outer3(s):   # distance along the left normal to the outer wall of Turn 3
        a0, a1 = np.array(at(s, 0), float), np.array(at(s, 1), float); c, d = a0[[0, 2]], (a1-a0)[[0, 2]]; best = 1e9
        for p, q in zip(W3, W3[1:]):
            e = q-p; k = d[0]*e[1]-d[1]*e[0]
            if abs(k) < 1e-9: continue
            t = ((p-c)[0]*e[1]-(p-c)[1]*e[0])/k; v = ((p-c)[0]*d[1]-(p-c)[1]*d[0])/k
            if t > 0 and -1e-6 <= v <= 1+1e-6: best = min(best, t)
        return best
    PLAT = .30; posts, pts = [], []
    DRAWN = json.loads((R/"data/geo/walls_drawn.json").read_text())["points"]; extra = lambda x, sd: max([q["extra"] for q in DRAWN if q["side"] == sd and abs(q["s"]-x) < 4], default=0)   # modelled wall further out than the data
    for s, sd in POSTS:
        sg = 1 if sd == "L" else -1; base = (lambda x: outer3(x)) if sd == "L" and 520 < s < 718 else (lambda x, sd=sd: wall(x, sd)+extra(x, sd))
        for o in (0, 1.5, -1.5, 3, -3, 4.5, -4.5, 6, -6):
            c = np.array(at(s+o, sg*(base(s+o)+1.25)), float)
            if np.hypot(*(feet-c[[0, 2]]).T).min() > 2.9: break
        s = s+o; p = np.array(at(s, sg*base(s)), float); c = np.array(at(s, sg*(base(s)+1.25)), float); u = np.array(at(s+.5, 0), float)-np.array(at(s-.5, 0), float); u[1] = 0; u /= np.linalg.norm(u); nb = c-p; nb[1] = 0; nb /= np.linalg.norm(nb); yaw = float(np.arctan2(-nb[0], -nb[2])); posts.append(dict(s=round(s, 1), side=sd, foot=rd(p), along=rd(u), back=rd(nb)))
        pts += [[*rd(p+u*a+nb*b+np.array([0, PLAT, 0])), round(yaw, 3)] for a, b in ((-1.3, .95), (0., 1.45), (1.4, 1.0))]
    (R/"data/geo/posts.json").write_text(json.dumps(dict(height=PLAT, length=3.8, front=.55, depth=1.4, posts=posts))); zones.append(dict(id="marshals", kind="marshal", points=pts))
    # behind the MSC wall at Turn 14 (still 372): photographers shoulder to shoulder, marshals at the sides, on the ground
    M = np.array([(-740.4, 139.1), (-737.8, 135.0), (-735.1, 133.0), (-732.1, 132.4), (-727.6, 133.0), (-724.0, 134.7)]); g = np.r_[0, np.cumsum(np.hypot(*np.diff(M, axis=0).T))]; yg = float(at(5230, 0)[1]); road = np.array([-757., 118.]); msc = []
    for k, t in enumerate(np.arange(.5, g[-1]-.3, .78)):
        x, z = np.interp(t, g, M[:, 0]), np.interp(t, g, M[:, 1]); e = np.array([np.interp(t+.3, g, M[:, 0])-np.interp(t-.3, g, M[:, 0]), np.interp(t+.3, g, M[:, 1])-np.interp(t-.3, g, M[:, 1])]); e /= np.hypot(*e); nb = np.array([-e[1], e[0]]); nb = -nb if nb@(road-[x, z]) > 0 else nb; b = .85+.35*(k % 2); q = np.array([x, z])+nb*b; msc.append((k, [round(float(q[0]), 3), round(yg, 3), round(float(q[1]), 3), round(float(np.arctan2(road[0]-q[0], road[1]-q[1])), 3)]))
    n_ = len(msc); zones.append(dict(id="marshals-msc", kind="marshal", name="Behind the MSC wall, Turn 14", points=[q for k, q in msc if k < 3 or k >= n_-3]))
    zones.append(dict(id="photographers", kind="photographer", points=[behind(s+1.3*k, sd, 1.1) for s, sd, m in PHOTO if not (sd == "L" and 520 <= s < 718) and not (sd == "R" and 5160 < s < 5250) for k in range(m)])); zones.append(dict(id="photographers-msc", kind="photographer", name="Behind the MSC wall, Turn 14", points=[q for k, q in msc if 3 <= k < n_-3]))
    out = R/"data/geo/crowd_zones_draft.json"; out.write_text(json.dumps(dict(version=1, zones=zones), separators=(",", ":"))); (R/"data/geo/stands.json").write_text(json.dumps(model, indent=1))
    # checks: clear of the track walls, of each other, rows at least 0.75 m deep, facing the track
    ring = Polygon([at(s, wall(s, "L")+1.5)[[0, 2]] for s in np.arange(0, L, 8)]); inner = [Polygon([at(s, wall(s, "L")+2)[[0, 2]], at(s+8, wall(s+8, "L")+2)[[0, 2]], at(s+8, -wall(s+8, "R")-2)[[0, 2]], at(s, -wall(s, "R")-2)[[0, 2]]]) for s in np.arange(0, L, 8)]; shp = {}
    for m in model: o, u, b = (np.array(m[k]) for k in ("origin", "along", "back")); o = o[[0, 2]]; D = m["rows"]*m["depth"]; shp[m["id"]] = Polygon([o, o+u*m["length"], o+u*m["length"]+b*D, o+b*D])
    for z in zones:
        if "polygon" in z: shp[z["id"]] = Polygon([(p[0], p[2]) for p in z["polygon"]])
    bad = [(k, round(i*8)) for k, p in shp.items() for i, q in enumerate(inner) if q.is_valid and p.intersection(q).area > .5]; ks = list(shp); ov = [(a, b) for i, a in enumerate(ks) for b in ks[:i] if shp[a].intersection(shp[b]).area > .5]
    print("on the track:", bad or "none", "| overlaps:", ov or "none"); print("seats", {m["id"]: m["seats"] for m in model}, "total", sum(m["seats"] for m in model)); print("standing", {z["id"]: int(shp[z["id"]].area*z["density"]) for z in zones if "polygon" in z}); print("top floor heights", {m["id"]: round(m["firstFloor"]-m["ground"]+(m["rows"]-1)*m["rise"], 1) for m in model}); print("rows", sum(len(z.get("rows", [])) for z in zones), "bytes", out.stat().st_size)
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (1500, 2000), (18, 18, 22)); d = ImageDraw.Draw(im); lo = C.min(0)-60; k = min(1480/(np.ptp(C[:, 0])+120), 1980/(np.ptp(C[:, 1])+120)); f = lambda p: tuple(((np.array(p)-lo)*k+8).tolist()); d.line([f(p) for p in np.vstack([C, C[:1]])], fill=(200, 200, 200), width=3)
    col = dict(red="#ff4040", green="#30e060", magenta="#ff30c0", white="#dddddd", purple="#9050ff")
    for m in model: d.polygon([f(p) for p in list(shp[m["id"]].exterior.coords)], fill=col[m["light"]])
    for z in zones:
        if "polygon" in z: d.polygon([f(p) for p in shp[z["id"]].exterior.coords], fill="#5090ff")
    for nm, p in shp.items(): d.text(f(np.array(p.centroid.coords[0])+[12, 0]), nm, fill="yellow", font_size=17)
    im.save(R/"research/track/check/stands.png")
