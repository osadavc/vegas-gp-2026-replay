"""What the television graphics announce (RaceMeta.broadcast). official: the words and times of race control and the timing. computed: from the running order in our data."""
import re
import numpy as np
from common import *
import meta
NAME = lambda n: meta.DRIVERS[n]["last"]; NTH = lambda k: f"{k}{'th' if 10 < k < 14 else {1: 'st', 2: 'nd', 3: 'rd'}.get(k % 10, 'th')}"
clock = lambda x: f"{int(x // 60)}:{x % 60:06.3f}"

def control(rc):
    out = []; yellow = -99
    for r in rc:
        t, m = r["t"], r["message"]; cars = [int(x) for x in re.findall(r"(\d+) \([A-Z]{3}\)", m)]; cars = [x for x in cars if x in meta.DRIVERS]
        def add(kind, title, detail=None, show=8.0, drivers=()): out.append(dict(t=t, tEnd=t + show, kind=kind, title=title, detail=detail, drivers=list(drivers), basis="official"))
        why = m.split(" - ", 1)[1] if " - " in m else ""; why = re.sub(r"\s*\(\d\d:\d\d:\d\d\).*", "", why).replace("COLLISON", "COLLISION").capitalize(); who = " and ".join(NAME(x) for x in cars)
        if t < 0 or t > TEND: continue
        if m == "SAFETY CAR DEPLOYED": add("flag", "Safety car", "Drivers must slow down and hold their places", 12)
        elif m == "SAFETY CAR IN THIS LAP": add("flag", "Safety car in this lap", "Racing starts again at the end of the lap", 10)
        elif m == "TRACK CLEAR": add("flag", "Green flag", "Racing again", 6)
        elif r["flag"] == "CHEQUERED": add("flag", "Chequered flag", None, 10)
        elif r["flag"] in ("YELLOW", "DOUBLE YELLOW"):
            if t - yellow > 60: add("flag", "Yellow flag", "Danger on the track", 8)
            yellow = t
        elif m in ("OVERTAKE ENABLED", "OVERTAKE DISABLED"): add("raceControl", m.capitalize(), None, 7)
        elif "LAPPED CARS MAY" in m: add("raceControl", "Lapped cars may pass the safety car", None, 7)
        elif "PENALTY SERVED" in m: add("penalty", "Penalty served", f"{who}: 10 seconds", 7, cars)
        elif re.search(r"10 SECOND TIME PENALTY FOR CAR", m): add("penalty", "10 second time penalty", f"{who}: {why[:1].lower() + why[1:]}", 9, cars)
        elif "INCIDENT" in m:
            place = re.search(r"TURN \d+", m); where = place.group(0).capitalize() + " incident" if place else "Pit lane incident" if "PIT LANE" in m else "Incident"
            state = "under investigation" if "UNDER INVESTIGATION" in m else "will be investigated after the race" if "AFTER THE RACE" in m else "no further action" if "NO FURTHER" in m else None if m.startswith("UPDATE") else "noted"
            if state: add("raceControl", f"{where} {state}", f"{who}" + (f": {why[:1].lower() + why[1:]}" if why and "REVIEWED" not in m else ""), 8, cars)
    return out

def build(c, rc, lead, pits, rows):
    out = control(rc); t2, pos, itv, C = c["t2"], c["pos"], c["itv"], c["C"]; say = lambda **k: out.append(k)
    first = pos.argmin(0); k = 0  # the leader, when he stays in front for at least 4 s
    now = first[np.searchsorted(t2, 2.0)]
    while k < len(t2):
        if t2[k] > 2 and first[k] != now and (first[k:k + 8] == first[k]).all() and t2[k] < C[first[k], 50]: now = first[k]; n = NUMS[now]; say(t=float(t2[k]), tEnd=float(t2[k]) + 6, kind="newLeader", title="New race leader", detail=NAME(n), drivers=[n], basis="computed")
        k += 1
    best = 1e9
    for r in sorted((r for r in rows if r["time"] and r["lap"] > 1), key=lambda r: r["tEnd"]):
        if r["time"] < best - 5e-4:
            best = r["time"]
            if r["lap"] > 4: say(t=r["tEnd"], tEnd=r["tEnd"] + 7, kind="fastestLap", title="Fastest lap", detail=f"{NAME(r['driver'])} {clock(r['time'])}", drivers=[r["driver"]], basis="official")
    for p in pits:
        n = p["driver"]; s = [q for q in c["M"][n]["stops"] if q[2] and p["tIn"] - 3 < q[0] < p["tOut"] + 3]
        if p["stopSeconds"] and s: say(t=float(s[0][1]), tEnd=float(s[0][1]) + 7, kind="pitStop", title=f"{NAME(n)} {p['stopSeconds']:.1f} s", detail=f"{p['laneSeconds']:.1f} s in the pit lane", drivers=[n], basis="official")
    for left in (10, 5, 3): say(t=float(lead[50 - left]), tEnd=float(lead[50 - left]) + 7, kind="lapsToGo", title=f"{left} laps to go", drivers=[], basis="official")
    say(t=float(lead[49]), tEnd=float(lead[49]) + 8, kind="finalLap", title="Final lap", drivers=[], basis="official")
    sc = [(q["t"], q["tEnd"]) for q in out if q["title"] == "Safety car"]; a0 = sc[0][0] if sc else 1e9; b0 = next((q["t"] for q in out if q["title"] == "Green flag"), 0); used = np.zeros(len(t2), bool); used[(t2 < 60) | ((t2 > a0 - 45) & (t2 < b0 + 40)) | (t2 > np.nanmin(C[:, 50]))] = True
    for place in range(1, 9):  # a battle: under 0.9 s for at least 20 s, one at a time, the place nearest the front first
        r = np.array([itv[int(np.argmax(pos[:, q] == place + 1)), q] for q in range(len(t2))]); m = (r < 0.9) & ~used; e = np.flatnonzero(np.diff(np.r_[0, m.astype(int), 0])).reshape(-1, 2)
        for a, b in e:
            a += 10
            while b - a >= 40:
                z = min(a + 80, b); cars = [NUMS[int(np.argmax(pos[:, a] == place))]]
                for q in range(place + 1, place + 4):
                    i = int(np.argmax(pos[:, a] == q))
                    if not itv[i, a] < 0.9: break
                    cars.append(NUMS[i])
                if len(cars) > 1: say(t=float(t2[a]), tEnd=float(t2[z - 1]), kind="battle", title=f"Battle for {NTH(place)}", drivers=cars, place=place, basis="computed"); used[max(a - 60, 0):z + 60] = True
                a = z + 120
    out.sort(key=lambda q: q["t"]); return [dict(id=f"b{i + 1}", **{k: v for k, v in q.items() if v is not None}) for i, q in enumerate(out)]
