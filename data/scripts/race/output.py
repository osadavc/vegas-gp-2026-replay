"""Packs channels into telemetry.bin and writes race.json."""
import json
import numpy as np, pandas as pd
from common import *
import meta, events, motion

def clean(col, bad, t, tq, how="linear"):
    ok = ~bad; t, v = t[ok], col[ok].astype(float)
    if how == "nearest": i = np.clip(np.searchsorted(t, tq), 1, len(t) - 1); return np.where(tq - t[i - 1] < t[i] - tq, v[i - 1], v[i])
    return np.interp(tq, t, v)

def write(c):
    tr, L, N, K, tg, dist, lat, pose, vel = (c[k] for k in ("tr", "L", "N", "K", "tg", "dist", "lat", "pose", "vel")); M, D = c["M"], c["D"]
    t5 = tg[::2]; K5 = len(t5); K2 = K // 5 + 1; t2 = TSTART + np.arange(K2) / 2; iA = NUMS.index(23)
    off = {n: (official(n) if n != 23 else {}) for n in NUMS}
    C = np.full((N, 51), np.nan)  # end of lap k; C[:,0] = 0
    for i, n in enumerate(NUMS):
        C[i, 0] = 0
        for k in range(1, 51): C[i, k] = off[n].get((k, 3), np.nan)
    fin = C[:, 50] + np.array([POST_PENALTY.get(n, 0) for n in NUMS])
    # ---- car data ----
    ch = {k: np.zeros((N, K5)) for k in ("speed", "rpm", "gear", "throttle", "brake", "flags")}
    zones = tr.raw["straightModeZones"]; sc = events.safety_car_window()
    s5 = np.mod(dist[:, ::2], L)
    if zones: inzone = np.any([(s5 >= z["from"]) & (s5 <= z["to"]) if z["from"] < z["to"] else (s5 >= z["from"]) | (s5 <= z["to"]) for z in zones], axis=0)
    else: inzone = np.abs(tr.kappa(s5)) < 1 / 700
    for i, n in enumerate(NUMS):
        if n == 23: ch["flags"][i] = 1 | 2; continue
        m = M[n]; b = D[n]["car"]; ok = (b.speed < 400).to_numpy(); b = b[ok]; t = m["p"]["bt"]; stale = m["p"]["stale"]; mv = vel[i] * 3.6
        # leftover clock offset of this car's speed against its own movement
        shifts = np.arange(-0.3, 0.301, 0.02); w = (tg > 20) & (tg < 5250) & (mv > 60) & (np.interp(tg, t, stale) < 0.01)
        cost = [np.mean(np.abs(np.interp(tg[w] + q, m["ft"], m["fv"]) * 3.6 - mv[w])) for q in shifts]; lag = shifts[int(np.argmin(cost))]; c.setdefault("lag", {})[n] = lag
        v = pd.Series(np.interp(tg + lag, m["ft"], m["fv"]) * 3.6).rolling(3, center=True, min_periods=1).mean().to_numpy()[::2]
        still_ = c["stopped"][i, ::2]; lost = np.clip(np.interp(t5 + lag, t, pd.Series(stale.astype(float)).rolling(3, center=True, min_periods=1).max().to_numpy()), 0, 1); v = v * (1 - lost) + mv[::2] * lost  # in a radio gap the best speed we have is the movement itself
        ch["speed"][i] = np.where(still_, 0, v); tq = t5 + lag; s_at = np.interp(tq, tg, dist[i]); sb = np.interp(t, tg, dist[i])
        fill = (np.interp(tq, t, stale) > 0.01) & (t5 > 20) & ~((t5 > sc[0]) & (t5 < sc[1])) & (v > 40); race_ = ~stale & (t > 20) & ((t < sc[0]) | (t > sc[1])) & (t < 5250)
        def car(k, bad, how="linear"):
            """Clean channel; radio gaps are filled with this car's typical value at that place on the lap."""
            y = b[k].to_numpy().astype(float); g = ~bad & ~stale; out = clean(y, ~g, t, tq, how); use = race_ & g
            if use.sum() > 500: r = motion.profile(sb[use], y[use], L)(s_at); out = np.where(fill, np.round(r) if how == "nearest" else r, out)
            return out
        ch["rpm"][i] = car("rpm", b.rpm.to_numpy() > 16000); ch["gear"][i] = car("n_gear", b.n_gear.to_numpy() > 8, "nearest")
        ch["throttle"][i] = np.clip(car("throttle", b.throttle.to_numpy() > 100), 0, 100); ch["brake"][i] = np.clip(car("brake", b.brake.to_numpy() > 100), 0, 100)
        sm = inzone[i] & (ch["throttle"][i] > 90) & (ch["brake"][i] < 5) & (v > 190) & ~c["pit"][i, ::2] & (t5 > 6) & ~((t5 > sc[0]) & (t5 < sc[1]))
        sm = pd.Series(sm).rolling(3, center=True, min_periods=1).median().to_numpy() > 0.5
        edge = np.where((lat[i, ::2] > tr.wl(s5[i]) + 0.6) | (lat[i, ::2] < -tr.wr(s5[i]) - 0.6), 1, 0) * ~c["pit"][i, ::2]
        ch["flags"][i] = c["pit"][i, ::2] * 1 + c["stopped"][i, ::2] * 2 + c["visible"][i, ::2] * 4 + sm * 8 + edge * 16
    # ---- order, gaps ----
    rank = dist.copy(); iL = NUMS.index(30); rank[iL, tg < c["T_LEAVE"] + 8] = -900
    rank[iA] = -1e6; R2 = np.array([np.interp(t2, tg, rank[i]) for i in range(N)]); pos = np.zeros((N, K2)); gap = np.full((N, K2), np.nan); itv = np.full((N, K2), np.nan)
    mono = [np.maximum.accumulate(rank[i]) + np.arange(K) * 1e-7 for i in range(N)]
    for k, t in enumerate(t2):
        done = np.array([np.isfinite(C[i, 50]) and t >= C[i, 50] for i in range(N)])
        if t >= np.nanmax(C[:, 50]) - 1e-6: order = np.arange(N)
        else: order = np.array(sorted(range(N), key=lambda i: (0, fin[i]) if done[i] else (1, -R2[i, k])))
        pos[order, k] = np.arange(1, N + 1)
        if t < 1.0: continue
        a = order[0]; tl = None
        for r, i in enumerate(order):
            if i == iA or (i in (iL,) and t < c["T_LEAVE"] + 8): continue
            n = NUMS[i]
            if n in c["OUT_T"] and t > c["OUT_T"][n] + 3 and not done[i]: continue
            if r == 0: gap[i, k] = 0; itv[i, k] = 0; continue
            p = order[r - 1]
            if done[i] and done[a]: gap[i, k] = fin[i] - fin[a]
            else: gap[i, k] = max(0, t - np.interp(R2[i, k], mono[a], tg)) if not done[a] or R2[i, k] < 50 * L else np.nan
            if done[i] and done[p]: itv[i, k] = fin[i] - fin[p]
            else: itv[i, k] = max(0, t - np.interp(R2[i, k], mono[p], tg))
    c.update(C=C, fin=fin, pos=pos, t2=t2, off=off, itv=itv)
    # ---- pack ----
    q = lambda a, st: np.round(a / st) * st
    spec = [("x", "f32", 10, 1, q(pose[0], 1 / 512)), ("z", "f32", 10, 1, q(pose[2], 1 / 512)), ("dist", "f32", 10, 1, q(np.where(dist < -1000, 0, dist), 1 / 64)),
            ("y", "i16", 10, 0.002, pose[1]), ("yaw", "i16", 10, np.pi / 32768, (pose[3] + np.pi) % (2 * np.pi) - np.pi), ("d", "i16", 10, 0.002, lat),
            ("speed", "u16", 5, 0.01, ch["speed"]), ("rpm", "u16", 5, 1, ch["rpm"]), ("gear", "u8", 5, 1, ch["gear"]), ("throttle", "u8", 5, 1, ch["throttle"]), ("brake", "u8", 5, 1, ch["brake"]), ("flags", "u8", 5, 1, ch["flags"]),
            ("position", "u8", 2, 1, pos), ("gap", "f32", 2, 1, gap), ("interval", "f32", 2, 1, itv)]
    # `dist` needs centimetres at 310 km: f32 resolves 0.03 m there, enough for display; crossing times are checked on it
    np_t = {"f32": np.float32, "i16": np.int16, "u16": np.uint16, "u8": np.uint8}; blob, chans = bytearray(), []
    for name, ty, hz, scale, a in spec:
        a = np.asarray(a); v = a / scale
        if ty != "f32": lim = np.iinfo(np_t[ty]); assert v.max() <= lim.max + 1 and v.min() >= lim.min - 0.5, (name, v.min(), v.max()); v = np.clip(np.round(v), lim.min, lim.max)
        while len(blob) % 4: blob.append(0)
        data = v.astype(np_t[ty]); pad = (-data.shape[1] * data.itemsize) % 4; stride = data.shape[1] * data.itemsize + pad
        chans.append(dict(name=name, type=ty, hz=hz, scale=scale, offset=len(blob), stride=stride, count=int(data.shape[1])))
        for r in data: blob += r.tobytes() + b"\0" * pad
    (OUT / "telemetry.bin").write_bytes(bytes(blob)); c["say"](f"telemetry.bin {len(blob) / 1e6:.1f} MB")
    race = events.build(c); race["channels"] = chans
    def fix(o):
        if isinstance(o, dict): return {k: fix(v) for k, v in o.items()}
        if isinstance(o, (list, tuple, np.ndarray)): return [fix(v) for v in o]
        if isinstance(o, (np.integer,)): return int(o)
        if isinstance(o, (float, np.floating)): return None if not np.isfinite(o) else round(float(o), 4)
        if isinstance(o, np.bool_): return bool(o)
        return o
    keep = race["channels"]; race = fix(race); race["channels"] = keep
    (OUT / "race.json").write_text(json.dumps(race, ensure_ascii=False, separators=(",", ":")))
    c["say"](f"race.json {(OUT / 'race.json').stat().st_size / 1e3:.0f} kB, {len(race['events'])} events")
