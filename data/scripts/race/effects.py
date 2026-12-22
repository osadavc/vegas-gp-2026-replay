"""Sparks, tyre smoke, lock-ups and dust for the engine (RaceMeta.effects). Seen: read from the footage, effects_seen.json. Estimated: only sparks (where the footage shows the
floors touching, at top speed) and dust (fast and far off the usual line). Lock-ups and spins are never estimated: that would invent an event."""
import json, zlib
import numpy as np
from common import *
import meta
SEEN = json.loads((HERE / "effects_seen.json").read_text())["seen"]; CAR = {v["code"]: k for k, v in meta.DRIVERS.items()}
SPOTS = [(1250, 1500, 0.30), (2370, 2490, 0.15), (4950, 5110, 0.30), (5880, 6060, 0.35), (60, 210, 0.25)]  # m on the lap where sparks were seen, and how often a fast car makes them there (estimated)
# race seconds that the highlights show live: there only the sparks that can be seen are used
SHOWN = [(0, 30), (72, 95), (175, 210), (292, 314), (764, 811), (1090, 1137), (1500, 1524), (1644, 1684), (1788, 1814), (1892, 1910), (1958, 1981), (2041, 2066), (2371, 2377), (2517, 2528), (2816, 2873), (3086, 3136), (3603, 3625),
         (3708, 3732), (3882, 3926), (4013, 4048), (4970, 4999), (5142, 5199), (5215, 5285)]
rnd = lambda *a: zlib.crc32(repr(a).encode()) / 2**32

def build(c, sc):
    t, L, N = c["tg"], c["L"], c["N"]; out = [dict(t=q[2], tEnd=q[3], driver=CAR[q[0]], kind=q[1], strength=q[4], **({"wheels": q[6]} if len(q) > 6 else {}), basis="seen", source=q[5]) for q in SEEN]
    busy = lambda n, a, b: any(e["driver"] == n and e["t"] < b + 2 and e["tEnd"] > a - 2 for e in out if e["basis"] == "seen")
    race = (t > 5) & ~((t > sc[0] - 5) & (t < sc[1] + 3)); far = np.abs(c["lat"] - c["line"](c["S"]["tr"].of_road(np.mod(c["dist"], L))))
    for i, n in enumerate(NUMS):
        if n == 23: continue
        s = np.mod(c["dist"][i], L); v = c["vel"][i] * 3.6; lap = (c["dist"][i] // L).astype(int) + 1; ok = race & c["visible"][i] & ~c["pit"][i] & ~c["scr"][i] & (lap >= 1) & (lap <= 50)
        for q, (a, b, p) in enumerate(SPOTS):
            m = ok & (s > a) & (s < b) & (v > 285)
            for k in np.unique(lap[m]):
                r = rnd("sparks", n, int(k), q); fuel = 1 - k / 100.0  # heavier early in the race, so lower
                if r > p * fuel: continue
                w = np.where(m & (lap == k))[0]; h = w[int(rnd("at", n, int(k), q) * len(w))]; d = 0.4 + 0.9 * rnd("len", n, int(k), q); x = (float(t[h]), float(t[h]) + d)
                if not busy(n, *x) and not any(u <= x[0] <= w_ for u, w_ in SHOWN): out.append(dict(t=round(x[0], 1), tEnd=round(x[1], 1), driver=n, kind="sparks", strength=round(0.15 + 0.3 * rnd("how", n, int(k), q) * fuel, 2), basis="estimated"))
        m = ok & (far[i] > 3.2) & (v > 200); e = np.flatnonzero(np.diff(np.r_[0, m.astype(int), 0])).reshape(-1, 2)
        for a, b in e:
            if b - a < 6 or busy(n, t[a], t[b - 1]): continue
            out.append(dict(t=round(float(t[a]), 1), tEnd=round(float(t[b - 1]), 1), driver=n, kind="dust", strength=round(float(np.clip(0.1 + (far[i, a:b].max() - 3.2) * 0.1, 0.1, 0.4)), 2), basis="estimated"))
    out.sort(key=lambda e: e["t"]); return out
