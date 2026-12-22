"""Writes the evidence tables of research/race/sides_and_accidents.md from moments.json, seen.json, effects_seen.json and the built race data (RACE_OUT)."""
import json, sys
import numpy as np
from common import *
import meta
race = json.loads((OUT / "race.json").read_text()); raw = (OUT / "telemetry.bin").read_bytes(); ch = {c["name"]: c for c in race["channels"]}; num = [d["number"] for d in race["drivers"]]; tr = Track()
get = lambda name: {n: np.frombuffer(raw, dict(f32="<f4", i16="<i2")[ch[name]["type"]], ch[name]["count"], ch[name]["offset"] + k * ch[name]["stride"]) * ch[name]["scale"] for k, n in enumerate(num)}
S, D = get("dist"), get("d"); code = {n: d["code"] for n, d in meta.DRIVERS.items()}; ROUGH = {(16, 12, 3110), (27, 5, 1788)}
def place(s):
    s = s % tr.L; c = tr.raw["corners"]; k = min(c, key=lambda c: abs((s - c["s"] + tr.L / 2) % tr.L - tr.L / 2)); g = (s - k["s"] + tr.L / 2) % tr.L - tr.L / 2
    return f"turn {k['number']}" if abs(g) < 40 else f"{abs(g):.0f} m {'after' if g > 0 else 'before'} turn {k['number']}"
rows = ["| Lap | t (s) | Pass | Place | Attacker is | Apart in the replay | How sure | Source |", "|---|---|---|---|---|---|---|---|"]
for m in meta.moments():
    a, b = m["attacker"], m["defender"]; k0 = int((m["t"] - TSTART) * HZ); w = np.arange(max(k0 - 40, 0), min(k0 + 40, len(S[a]))); g = S[a][w].astype(float) - S[b][w]; k = w[np.argmin(np.abs(g))]; level = np.abs(g).min() < 6
    video = "research/video" in m["source"] or "video" in m["source"].lower(); src = m["source"].replace("research/video/", "").replace("TSN race highlights (race2026_tsn_extended)", "TSN").replace("Formula 1 top 10 onboards (race2026_top10_onboards)", "Onboards").replace("Formula 1 radio rewind (race2026_radio_rewind)", "Radio rewind")
    rows.append(f"| {m['lap']} | {m['t']:.1f} | {code[a]} on {code[b]} | {place(float(S[a][k]))} | {m['side']} | " + (f"{abs(D[a][k] - D[b][k]):.1f} m" if level else "not level in the data") + f" | {'fairly' if (a, b, round(m['t'])) in ROUGH else 'sure' if video else 'as reported'} | {src} |")
seen = json.loads((HERE / "seen.json").read_text()); r2 = ["| Car | Lap, first t (s) | Metres left (+) or right (-) of the middle, at t | Video second |", "|---|---|---|---|"]
car = {v["code"]: k for k, v in meta.DRIVERS.items()}
for g in seen["across"]: n = car[g["car"]]; t0 = g["keys"][0][0]; r2.append(f"| {g['car']} | {int(S[n][int((t0 - TSTART) * HZ)] // tr.L) + 1}, {t0:.1f} | " + ", ".join(f"{d:+.1f} at {t:.1f}" for t, d in g["keys"]) + f" | {g['source']} |")
r3 = ["| Car | What | t (s) | Source |", "|---|---|---|---|"] + [f"| {q[0]} | {q[1]} | {q[2]:.1f} to {q[3]:.1f} | {q[5]} |" for q in json.loads((HERE / "effects_seen.json").read_text())["seen"]]
r4 = ["| Lap | Car | Corner | Drawn off the road to the |", "|---|---|---|---|", "| 12 | HAM | turn 8 | right (seen, TSN 261-263) |"] + [f"| {g['lap']} | {g['car']} | {g['corner']} | {g['side']} (estimated) |" for g in seen["wide"]]
f = ROOT / "research/race/sides_and_accidents.md"; text = f.read_text(); mark = "\n## Evidence tables\n"; head = text.split(mark)[0].rstrip("\n")
f.write_text(head + "\n" + mark + "Written by `data/scripts/race/evidence.py`; edit the JSON files, not this part. Video seconds: TSN or t = race2026_tsn_extended, Onboards or o = race2026_top10_onboards, r = race2026_radio_rewind.\n\n### Passes\n" + "\n".join(rows) + "\n\n### Places across the road, read by eye (about 1 m)\n" + "\n".join(r2) + "\n\n### Off the road: laps deleted by race control\n" + "\n".join(r4) + "\n\n### Sparks, smoke, lock-ups and dust seen\n" + "\n".join(r3) + "\n")
hit = []
for m in meta.moments():
    if m["side"] not in ("left", "right"): continue
    a, b = m["attacker"], m["defender"]; k0 = int((m["t"] - TSTART) * HZ); w = np.arange(max(k0 - 40, 0), min(k0 + 40, len(S[a]))); g = np.abs(S[a][w].astype(float) - S[b][w]); k = w[np.argmin(g)]
    if g.min() < 6: hit.append((1 if m["side"] == "left" else -1) == (meta.corner_ahead(tr, float(S[a][k]) % tr.L) or 1))
print(f"the rule for unseen passes (attacker on the inside of the next corner) is right in {sum(hit)} of {len(hit)} passes that can be checked")
print(len(rows) - 2, "passes,", len(r2) - 2, "series of places,", len(r3) - 2, "effects")
