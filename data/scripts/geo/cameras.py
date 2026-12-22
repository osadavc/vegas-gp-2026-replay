"""TV camera points (tv-cameras agent, world x y z) -> lap position in data/geo/trackside.json. Run: uv run --with numpy python data/scripts/geo/cameras.py"""
import json, numpy as np
from pathlib import Path
R = Path(__file__).resolve().parents[3]; T = json.loads((R/"data/geo/track_draft.json").read_text()); st = T["step"]; C = np.c_[T["x"], T["z"]]; N = np.c_[T["leftX"], T["leftZ"]]; Y = np.array(T["y"])
PROV = {"t14_high", "t14_low", "t15", "harmon", "t17"}   # solved against the old Turn 14 to 17 models: to be solved again
CAM = dict(start=(285.7, 8.0, -19.0), t1_low=(442.3, 9.7, -217.0), t1_high=(448.6, 36.6, -224.9), t2=(313.1, 8.1, -205.3), t3=(107.5, 8.1, -66.4), t4=(46.0, 5.5, -251.8), koval=(45.8, 5.9, -603.4), t5_high=(21.6, 10.6, -1074.6), t5_exit=(269.4, 2.5, -1073.9), t7=(391.7, 2.7, -1272.4), t9=(356.4, 1.4, -1433.2), sands=(-34.5, 5.3, -1433.1), t10=(-143.4, 6.7, -1488.2), t11=(-247.9, 7.1, -1708.3), t12_exit=(-468.2, 7.2, -1774.5), lenovo=(-656.3, 10.8, -1420.0), t13=(-706.2, 12.3, -1298.9), openai=(-774., 15.7, -712.), t14_high=(-773.0, 22.2, 254.2), t14_low=(-777.9, 18.1, 122.4), t15=(-715.9, 17.4, 136.8), harmon=(-381.8, 15.6, 162.2), t17=(123.8, 10.1, 139.0), pit_high=(319.0, 15.5, -68.5))
out = []
for k, (x, y, z) in CAM.items():
    r = np.array([x, z])-C; i = int((r**2).sum(1).argmin()); d = float(r[i]@N[i]); side = "L" if d > 0 else "R"; w = T["wallLeft" if d > 0 else "wallRight"][i]
    out.append(dict(id=k, s=round(i*st, 1), side=side, d=round(d, 2), h=round(y-float(Y[i]), 2), behind=round(abs(d)-w, 2), x=x, y=y, z=z, solved=k not in PROV)); print(out[-1])
p = R/"data/geo/trackside.json"; D = json.loads(p.read_text()); D["cameras"] = out; D["cameras_note"] = "TV camera places from the tv-cameras agent (corrected list, 2026-12-22); solved = false: Turn 14 to 17, to be solved again on the corrected walls, and T11 is being corrected. behind = metres behind the wall face, h = lens above the road."; p.write_text(json.dumps(D, indent=0))
