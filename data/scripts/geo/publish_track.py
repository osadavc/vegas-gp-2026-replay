"""Check data/geo/track_draft.json and, with --publish, copy it to public/data/track.json (whole file at once)."""
import json, os, sys
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[3]; D = json.loads((R/"data/geo/track_draft.json").read_text()); live = R/"public/data/track.json"; A = {k: np.array(D[k], float) for k in ("x", "z", "leftX", "leftZ", "wallLeft", "wallRight", "widthLeft", "widthRight")}
st, L = D["step"], D["length"]; S = np.arange(D["count"])*st; C = np.c_[A["x"], A["z"]]; N = np.c_[A["leftX"], A["leftZ"]]; ok = True
def test(name, good, note=""): global ok; ok &= bool(good); print("OK  " if good else "FAIL", name, note)
pit = (S <= 281) | (S >= L-16); test("walls outside the edges", (A["wallLeft"] > A["widthLeft"]).all() and (A["wallRight"] > A["widthRight"]).all()); test("pit wall at 7.55", np.allclose(A["wallLeft"][pit], 7.55))
for nm, d in (("left", A["wallLeft"]), ("right", -A["wallRight"])):
    P = C+N*d[:, None]; q = np.roll(P, -1, 0)-P; m = np.hypot(*q.T); a = np.arctan2(q[:, 1], q[:, 0]); t = np.degrees(np.abs((np.diff(np.r_[a, a[0]])+np.pi) % (2*np.pi)-np.pi)); k = np.where((t > 60) & (m > .3))[0]
    print("     wall", nm, "longest step %.1f m at s=%d;" % (m.max(), S[m.argmax()]), "turns over 60 deg at", [int(S[i]) for i in k][:12])
from shapely.geometry import LineString
test("wall lines do not cross the road", all(np.abs(d).min() > 3 for d in (A["wallLeft"], A["wallRight"])), "narrowest wall to wall %.1f m at s=%d" % ((A["wallLeft"]+A["wallRight"]).min(), S[(A["wallLeft"]+A["wallRight"]).argmin()]))
for a, b, n in ((0, 280, "pit straight"), (780, 1520, "Koval"), (1640, 1995, "T5-T7"), (2310, 3085, "Sands"), (3310, 5110, "Strip"), (5380, 5960, "Harmon")): m = (S >= a) & (S < b); w = (A["wallLeft"]+A["wallRight"])[m]; print("     %-13s wall to wall min/median/max %.1f %.1f %.1f" % (n, w.min(), np.median(w), w.max()))
if "--publish" in sys.argv:
    if not ok: sys.exit("not published")
    t = live.with_suffix(".tmp"); t.write_text(json.dumps(D)); os.replace(t, live); print("published")
