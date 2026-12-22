"""Tables and the story timeline for race.json."""
import json
import numpy as np, pandas as pd
from common import *
import meta

RC = load("race_control"); T0_RC = 226.3
rct = lambda r: float(secs([r["date"]], T0_RC)[0])
def safety_car_window():
    a = [rct(r) for r in RC if r["message"] == "SAFETY CAR DEPLOYED"][0]; b = [rct(r) for r in RC if r["message"] == "TRACK CLEAR"][0]; return a, b

def track_status():
    out = [(TSTART, "green")]; a, b = safety_car_window(); active = set()
    for r in RC:
        t = rct(r)
        if t < 0 or r["category"] != "Flag": continue
        if r["flag"] == "CHEQUERED": out.append((t, "chequered")); break
        if a <= t <= b or "SECTOR" not in r["message"]: continue
        sec = int(r["message"].split()[-1])
        (active.add if "YELLOW" in r["flag"] else active.discard)(sec); st = "yellow" if active else "green"
        if out[-1][1] != st: out.append((t, st))
    out += [(a, "safetyCar"), (b, "green")]; out.sort(); res = []
    for t, s in out:
        if not res or res[-1][1] != s: res.append((t, s))
    return [dict(t=t, status=s) for t, s in res]

def build(c):
    C, L, off = c["C"], c["L"], c["off"]; stints_raw = load("stints"); laps = {(r.driver_number, r.lap_number): r for r in LAPS.itertuples()}
    comp = {}; stints = []
    for s in sorted(stints_raw, key=lambda s: (s["driver_number"], s["stint_number"])):
        i = NUMS.index(s["driver_number"])
        for k in range(s["lap_start"], s["lap_end"] + 1): comp[s["driver_number"], k] = (s["compound"], s["tyre_age_at_start"] + k - s["lap_start"])
        a, b = C[i, s["lap_start"] - 1], C[i, s["lap_end"]]; stints.append(dict(driver=s["driver_number"], stint=s["stint_number"], compound=s["compound"], lapStart=s["lap_start"], lapEnd=s["lap_end"], ageAtStart=s["tyre_age_at_start"], tStart=a, tEnd=b if np.isfinite(b) else c["OUT_T"].get(s["driver_number"], a)))
    pits = []
    for p in load("pit"):
        n = p["driver_number"]; t = float(secs([p["date"]])[0]); k = p["lap_number"]; i = NUMS.index(n); same = [s for s in stints if s["driver"] == n]
        fr = [s for s in same if s["lapEnd"] <= k]; to = [s for s in same if s["lapStart"] > k]
        pits.append(dict(driver=n, lap=k, tIn=t - p["lane_duration"], tOut=t, laneSeconds=p["lane_duration"], stopSeconds=p["stop_duration"], **{"from": fr[-1]["compound"] if fr else None, "to": to[0]["compound"] if to else None}))
    rows = []; pitlap = {(p["driver"], p["lap"]) for p in pits}
    order = {k: {NUMS[i]: r + 1 for r, i in enumerate(sorted([i for i in range(len(NUMS)) if np.isfinite(C[i, k])], key=lambda i: C[i, k]))} for k in range(1, 51)}
    best = {}
    for (n, k), r in laps.items():
        i = NUMS.index(n); a = C[i, k - 1]; b = C[i, k]; f = lambda v: None if v != v else v
        if n == 23 or not np.isfinite(a): continue
        tm = b - a if np.isfinite(b) else None; s1 = off[n].get((k, 1)); s1 = f(r.duration_sector_1) if k > 1 else (s1 if s1 else None)
        tyre = comp.get((n, k), (None, None)); p = order[k].get(n) or int(c["pos"][i, min(np.searchsorted(c["t2"], c["OUT_T"].get(n, a)), len(c["t2"]) - 1)])
        rows.append(dict(driver=n, lap=k, tStart=a, tEnd=b, time=tm, s1=s1, s2=f(r.duration_sector_2), s3=f(r.duration_sector_3), speedTrap=f(r.st_speed), position=p, compound=tyre[0], tyreAge=tyre[1], pitIn=(n, k) in pitlap, pitOut=(n, k - 1) in pitlap))
        if tm and k > 1 and (n not in best or tm < best[n]["time"]): best[n] = dict(lap=k, time=round(tm, 3))
    rows.sort(key=lambda r: (r["driver"], r["lap"]))
    res = RESULT; drivers = []
    for n in NUMS:
        m = meta.DRIVERS[n]; r = res[n]; g = r["gap_to_leader"]; tname, col = meta.TEAMS[m["team"]]
        pen = [dict(t=rct(q), lap=q["lap_number"], text={44: "10 second penalty for leaving the track and gaining an advantage", 16: "10 second penalty for causing a collision with Hamilton"}[n], seconds=10) for q in RC if f"PENALTY FOR CAR {n} " in q["message"] and "SERVED" not in q["message"]]
        if n == 6: pen.append(dict(t=5331.0, lap=50, text="10 second penalty after the race for driving unnecessarily slowly behind the safety car", seconds=10))
        status = {23: "Did not start", 11: "Retired", 41: "Retired", 14: "Retired on lap 50"}.get(n, "Finished")
        drivers.append(dict(number=n, code=m["code"], firstName=m["first"], lastName=m["last"], country=m["country"], team=m["team"], teamName=tname, color=col, gridPosition=None if n in (30, 23) else GRID[n], finishPosition=r["position"], status=status, gapToWinner="1:27:39.624" if n == 3 else (f"+{g:.3f}" if g else ({14: "1 lap"}.get(n, "DNF" if n != 23 else "DNS"))), points=r["points"], penalties=pen, bestLap=best.get(n)))
    lead = [0.0] + [float(np.nanmin(C[:, k])) for k in range(1, 50)]
    w = load("weather"); wt = secs([r["date"] for r in w])
    ctx = dict(c, laps=laps, pits=pits, stints=stints, rows=rows, order=order, best=best, sc=safety_car_window())
    import story; ev = story.events(ctx)
    c["leads"] = ctx["leads"]
    import effects, broadcast; rc = [dict(t=rct(r), flag=r["flag"], message=r["message"]) for r in RC]; fx = c["fx"] = effects.build(c, safety_car_window()); tv = broadcast.build(c, rc, lead, pits, rows)
    c["say"](f"effects: {len(fx)}, {sum(q['basis'] == 'seen' for q in fx)} seen; broadcast items: {len(tv)}")
    return dict(sessionKey=11420, name="Las Vegas Grand Prix 2026", circuit="Las Vegas Strip Circuit", dateLocal="2026-11-21T20:00:00-08:00", t0Iso=(EPOCH + pd.Timedelta(seconds=T0_CAR)).isoformat(), tStart=TSTART, tEnd=TEND, laps=50, drivers=drivers, channels=[], lapRows=rows, stints=stints, pits=pits, events=ev,
        trackStatus=track_status(), leaderLapStart=lead, weather=[dict(t=float(t), air=r["air_temperature"], track=r["track_temperature"], humidity=r["humidity"], pressure=r["pressure"], wind=r["wind_speed"], windDir=r["wind_direction"], rain=bool(r["rainfall"])) for r, t in zip(w, wt) if -120 < t < TEND and r["track_temperature"]],
        raceControl=[dict(t=rct(r), lap=r["lap_number"], category=r["category"], flag=r["flag"], message=r["message"], driver=r["driver_number"]) for r in RC if -30 < rct(r) < TEND + 600],
        safetyCar=__import__("safety").pose(c), effects=fx, broadcast=tv, notes=meta_notes(c))

def side_note(c):
    n = sum(e["how"] == "sourced" for e in c["eps5"])  # how often the guess is right (37 or 38 of 67) is printed by evidence.py
    return f"For {n} of {len(c['eps5'])} such moments the side comes from the race footage or race reports. For the rest we guess that the attacking car takes the inside of the next corner. Where the footage let us check that guess, it was right only a little more than half the time."

def meta_notes(c):
    st = [c["M"][n]["stale"] for n in STARTERS]
    return ["The race data comes from OpenF1, which records the official Formula 1 live timing. Lap times, sector times, gaps, tyres and pit stops are official.",
            "Where each car is along the lap is measured. It matches the official times exactly at three points on every lap, and is accurate to a few metres in between.",
            f"Where each car is across the road is estimated. The timing data puts every car on the same line. We draw a normal racing line, which follows the pole lap's onboard video, and when two cars are level we put them side by side. {side_note(c)}",
            f"The radio link from the cars drops out now and then, mostly at turns 7 and 12. For about {100 * float(np.mean(st)):.0f}% of the time we fill in speed, gear and pedals from the same driver's usual lap.",
            "A few seconds are drawn from the race footage, because the timing data cannot show a spin or a slide: the crashes of Pérez and Câmara, Lindblad, Hamilton and Leclerc, and Russell. The paths there are close, not exact.",
            "The pit lane is one car wide beside the crews. Where the data puts two cars level there, we let one go first, which moves a car by up to 12 metres (about half a second) for a moment. Times in and out of the pit lane are official.",
            "Straight mode, when the wings open on the straights, is not in the timing data. We estimate it from the official zones, the speed and the throttle.",
            "The safety car is not in the timing data. We estimate its position from the cars that follow it. The cars behind it swing from side to side to warm their tyres; when and how far is estimated.",
            f"Sparks, smoke and dust: {sum(q['basis'] == 'seen' for q in c['fx'])} moments were seen in the race footage. All other sparks and dust are estimated from speed and place.",
            # "35": https://www.formula1.com/en/latest/article/las-vegas-lowdown-all-the-key-moments-as-verstappen-wins-remarkable-race-and-ferraris-drivers-collide-again.62D9SeuQXSboAspMm7N0pN
            # and malaymail.com 2026/11/22 "after record 35 lead changes"; racer.com says 30. How Formula 1 counts is not published.
            f"The lead changed {c['leads'][0]} times at the finish line. Counted all around the lap, our data shows {c['leads'][1]} changes, including the pit stops. Formula 1 counted 35.",
            "Alexander Albon did not start and is not shown. Williams said that heat damage from the drive to the grid could not be repaired. His place on the grid, and Liam Lawson's, stayed empty.",
            # the next two come from the engine; times checked by the lead
            "The racing helmet emoji on the Sphere (about 0:42:45 after the start) and the wasps (about 0:47:33) were seen in the race broadcast, give or take 10 seconds. When each picture starts and ends, and everything the Sphere shows at other times, is our choice.",
            "The look of the road follows the race footage, but we chose where individual patches, cracks and skid marks lie.",
            "All eleven cars are modelled on the real 2026 cars from photos and video. Teams do not publish their measurements, so most sizes are read from pictures, and the undersides are estimated.",
            "Sponsor boards follow the 2026 race footage, drawn by us. Where the lettering could not be read, on part of the Strip, before the pit entry and inside turn 8, the boards are plain or blank."]
