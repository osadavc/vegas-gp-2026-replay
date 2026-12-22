#!/usr/bin/env python3
"""When is a car at a place? tools/when.py --car 3 --s 1530 [--lap 10]  -> race time t for the URL (?t=...)."""
import argparse, array, json
from pathlib import Path
a = argparse.ArgumentParser(); a.add_argument("--car", type=int, default=3); a.add_argument("--s", type=float, required=True); a.add_argument("--lap", type=int, default=10); a = a.parse_args()
P = Path(__file__).resolve().parents[1]/"public/data"; r = json.loads((P/"race.json").read_text()); L = json.loads((P/"track.json").read_text())["length"]
c = next(c for c in r["channels"] if c["name"] == "dist"); i = [d["number"] for d in r["drivers"]].index(a.car)
with open(P/"telemetry.bin", "rb") as f: f.seek(c["offset"]+i*c["stride"]); d = array.array("f"); d.frombytes(f.read(c["count"]*4))
want = (a.lap-1)*L+a.s; k = next((k for k in range(1, len(d)) if d[k] >= want), None)
if k is None: raise SystemExit("never reached")
print(round(r["tStart"]+(k-1+(want-d[k-1])/max(1e-6, d[k]-d[k-1]))/c["hz"], 2))
