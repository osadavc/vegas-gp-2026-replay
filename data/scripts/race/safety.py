"""Estimated safety car: not in any feed. It runs a short, steady distance ahead of the first car in the queue."""
import numpy as np, pandas as pd
from common import *
import events

def pose(c):
    tr, L, tg, dist = c["S"]["tr"], c["S"]["L"], c["tg"], c["S"]["dist"]; a, b = events.safety_car_window(); C = c["C"]
    lights_off = [events.rct(r) for r in events.RC if r["message"] == "SAFETY CAR LIGHTS OFF"][0]
    run = [i for i, n in enumerate(NUMS) if n not in (23, 30)]
    lead = np.max(dist[run], axis=0); onroad = np.where(c["pit"][run], -1e9, dist[run]).max(axis=0)
    gs0, gs1 = c["gs"][0], c["gs"][-1]
    # it waits at pit exit and joins in front of the leader (Hamilton, who had not stopped) at the start of lap 20
    lap20 = 19 * L; k0 = np.argmax(onroad > lap20 + gs1 - 260); kEnd = np.argmax(tg >= np.nanmin(C[:, 25]) - 0.0)
    k = np.arange(k0, np.argmax(tg >= b + 25)); g = np.full(len(k), 0.0); s = np.empty(len(k)); ahead = 27.4  # middle to middle; scaled from Hamilton's camera on lap 20 (race 413-415: its rear 25 m ahead of the lens, +-10 %), used for the whole period
    want = onroad[k] + ahead
    s = np.maximum.accumulate(pd.Series(want).rolling(41, center=True, min_periods=1).mean().to_numpy())
    # after the lights go out it accelerates away and enters the pits at the end of lap 25
    t = tg[k]; j = np.argmax(t >= lights_off); s = s.copy(); v0 = (s[j] - s[j - 10]) * 1.0; end = 25 * L + c["boxes"]["ferrari"][0] * 0 + gs0 + 170
    v = v0
    for q in range(j, len(s)):
        remain = end - s[q - 1]; v = min(v + 0.9, 62.0, np.sqrt(max(0, 2 * 7 * remain)) if remain > 0 else 0, 22.0 if s[q - 1] > 25 * L + gs0 + 40 else 99); s[q] = max(s[q - 1] + max(v, 0) / HZ, s[q - 1])
    s = pd.Series(s).rolling(15, center=True, min_periods=1).mean().to_numpy()
    rel = s - np.round(s / L) * L; blend = np.clip((rel - gs0 + 45) / 45, 0, 1) * np.clip((gs1 + 45 - rel) / 45, 0, 1); lapn = np.round(s / L)
    blend = np.where((lapn == 19) | (lapn == 25), blend, 0); d = c["line"](s) * (1 - blend) + c["pit_d"](rel) * blend
    x, y, z = tr.world(s, d); yaw = np.unwrap(np.arctan2(np.gradient(x), np.gradient(z))); st = np.hypot(np.gradient(x), np.gradient(z)) < 0.05
    if (~st).any(): yaw = np.interp(np.arange(len(s)), np.where(~st)[0], yaw[~st])
    c["sc_s"] = (k, s); r = lambda a, p=3: np.round(a[::1], p)
    return [dict(hz=HZ, tStart=float(tg[k0]), x=r(x), y=r(y), z=r(z), yaw=r(yaw, 4))]
