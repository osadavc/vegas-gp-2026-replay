"""The story of the race for newcomers. Every time comes from the data; every claim that the data cannot show has a source in the comment.
Sources: F1 = formula1.com race report, PF1 = planetf1.com race report, CC = coffeecornermotorsport.com race report, WP = Wikipedia article (all read 22 Dec 2026),
RC = race control messages in data/raw/race_control.json, AS = autosport.com report of the stewards' decisions, RN = racingnews365.com, WR = Williams race report, williamsf1.com/articles/f2271f9d-3d1f-4665-9119-07454914b5c6"""
import numpy as np
from common import *
import meta

ORD = {1: "the lead", 2: "second", 3: "third", 4: "fourth", 5: "fifth", 6: "sixth", 7: "seventh", 8: "eighth", 9: "ninth", 10: "tenth"}

def events(c):
    X, tg, L = c["dist"], c["tg"], c["L"]; IX = {meta.DRIVERS[n]["code"]: i for i, n in enumerate(NUMS)}; num = {k: NUMS[i] for k, i in IX.items()}; last = {n: meta.DRIVERS[n]["last"] for n in NUMS}
    rc = load("race_control"); pits = c["pits"]; out = []; used = []
    def rct(part, n=0): return [float(secs([r["date"]], 226.3)[0]) for r in rc if part in r["message"]][n]
    def at(i, t): return float(np.interp(t, tg, X[i]))
    def passed(a, b, near, tol=25.0):
        """Time at which a gets ahead of b, nearest to the expected time. Fails loudly if the data has no such pass."""
        g = X[IX[a]] - X[IX[b]]; q = np.where((g[1:] > 0) & (g[:-1] <= 0))[0] + 1; q = q[np.abs(tg[q] - near) < tol]
        if not len(q): raise SystemExit(f"story: no pass {a} on {b} near t={near}")
        k = q[np.argmin(np.abs(tg[q] - near))]; used.append((num[a], num[b], tg[k])); return float(tg[k])
    def add(id_, t, kind, title, detail=None, who=(), imp=2, tEnd=None, lead=None):
        n = [num[w] if isinstance(w, str) else w for w in who]; i = NUMS.index(n[0]) if n else int(np.argmax(np.interp(t, tg, X[0]) * 0 + X[:, int(np.clip((t - TSTART) * HZ, 0, len(tg) - 1))])); s = at(i, t)
        lap = int(np.clip(s // L + 1, 1, 50)); e = dict(id=id_, t=round(float(t), 2), lap=lap, kind=kind, title=title, drivers=n, importance=imp)
        if tEnd is not None: e["tEnd"] = round(float(tEnd), 2)
        if detail: e["detail"] = detail
        if t >= 0 or n: e["s"] = round(s % L, 1)
        out.append(e)
    grid_cars = len(STARTERS) - 1
    add("albon", -14, "incident", "Albon cannot start", "His brakes overheated on the way to the grid. Williams said the heat damage could not be repaired.", ["ALB"])  # WR, RN, F1
    add("start", 0, "start", "Lights out in Las Vegas", f"{grid_cars} cars leave the grid with Max Verstappen in first place. The race is 50 laps.", ["VER"], 1)
    t = passed("HAD", "NOR", 84); add("had-nor", t, "overtake", "Hadjar passes Norris for third", "He uses the tow, the pocket of calmer air behind the car ahead, on the long straight of the Strip.", ["HAD", "NOR"])  # CC, F1
    add("lawson", c["T_LEAVE"], "incident", "Lawson joins from the pit lane", "His team had to repair a fuel leak before the start, so he begins about a lap behind.", ["LAW"])  # PF1, WP
    # lead changes on the road, found in the data (at least 3.5 m ahead: two builds of the same moment differ by up to 2 m; every one that the official feed also has reaches 12 m); the ones that matter have their own words
    WORDS = {("RUS", 180): (2, "Russell takes the lead", "He passes Verstappen on the Strip, the longest straight of the lap."),  # CC
        ("VER", 200): (2, "Verstappen takes it straight back", "He goes around the outside into the last corner."),  # F1
        ("HAD", 775): (3, "Hadjar leads for a moment", "The Red Bull teammates swap places twice within ten seconds."),
        ("RUS", 972): (2, "Russell leads again", "The first ten cars are only a few seconds apart."),  # WP: within four seconds
        ("VER", 991): (2, "Verstappen hits back", "He is in front again before the lap is over."),
        ("RUS", 1368): (2, "Russell passes Verstappen for the lead", "Again it happens on the Strip, before the braking zone of turn 14."),
        ("RUS", 1760): (2, "Russell leads once more", "Verstappen wins the place back at the line, by 0.007 seconds."),
        ("HAM", 1905): (3, "Hamilton leads while the others stop", None),
        ("RUS", 3100): (2, "Russell takes the lead", "This time he stays in front across the line and into the next lap."), ("RUS", 3394): (2, "Russell leads the race again", "He is still in front at the end of lap 31."),
        ("NOR", 3686): (2, "Norris takes the lead", "He started third, fell to eleventh and is now in front. Verstappen retakes the lead on the same lap."),
        ("RUS", 3980): (2, "Russell leads for the last time", "Verstappen is back in front at the start of the next lap."),
        ("ANT", 4172): (2, "Antonelli takes the lead", "The Mercedes driver started sixth. Verstappen is back in front before the end of the lap."),
        ("ANT", 4559): (2, "Antonelli takes the lead again", "He is ahead by 0.001 seconds at the end of lap 43. At this speed that is about eight centimetres."),
        ("VER", 4966): (2, "Verstappen takes the lead for good", "Nobody passes him again before the finish.")}
    Y = np.where(c["visible"], X, -1e9); led = [IX["VER"]]; todo = dict(WORDS)
    for k in np.where((tg > 20) & (tg < 5259))[0]:
        i = int(np.argmax(Y[:, k])); j = led[-1]
        if i == j or Y[i, k] - Y[j, k] < 3.5: continue
        g = X[i] - X[j]; q = k
        while q > 0 and g[q - 1] > 0: q -= 1
        who = (meta.DRIVERS[NUMS[i]]["code"], meta.DRIVERS[NUMS[j]]["code"]); led.append(i); hit = [w for w in todo if w[0] == who[0] and abs(w[1] - tg[k]) < 12]
        imp, title, detail = todo.pop(hit[0]) if hit else (3, last[NUMS[i]] + (" takes the lead" if i not in led[:-1] else " retakes the lead" if NUMS[i] == 3 else " leads again"), None)
        used.append((NUMS[i], NUMS[j], tg[q])); lid = f"lead-l{int(X[i, q] // L) + 1}-{who[0].lower()}"; lid += "" if all(e["id"] != lid for e in out) else "-2"; add(lid, tg[q], "lead", title, detail, who, imp)
    if todo: raise SystemExit(f"story: lead changes not in the data: {list(todo)}")
    at_line = [min((c["off"][n][k, 3], n) for n in STARTERS if (k, 3) in c["off"][n])[1] for k in range(1, 51)]; c["leads"] = (sum(a != b for a, b in zip(at_line, at_line[1:])), len(led) - 1)
    c["say"](f"story: {c['leads'][0]} lead changes at the line, {c['leads'][1]} counted everywhere on the lap")
    t = passed("HAD", "RUS", 299); add("had-rus", t, "overtake", "Hadjar passes Russell for second", "Red Bull now hold the first two places.", ["HAD", "RUS"], 3)
    t = passed("LIN", "RUS", 406); add("lin-rus", t, "overtake", "Lindblad passes Russell for third", "Russell takes the place back within the same lap.", ["LIN", "RUS"], 3)
    iH = IX["HAM"]; k = np.where((tg > 1120) & (np.mod(X[iH], L) > 2100))[0][0]; add("ham-off", tg[k], "incident", "Hamilton leaves the track to pass Norris", "It happens at turn 8. Drivers may not gain a place by going off the road.", ["HAM", "NOR"])  # RC 20:22:42, CC
    add("ham-pen", rct("10 SECOND TIME PENALTY FOR CAR 44"), "penalty", "Hamilton gets a 10 second penalty", "It is for passing Norris off the track. He must stand still for 10 seconds at his next tyre stop, before the team may touch the car.", ["HAM"])  # RC
    add("retire-11", 1794.2, "retirement", "Pérez crashes out at turn 14", "He tries to pass Câmara on the inside and they touch. The stewards put the blame on Pérez, who loses five grid places at the next race.", ["PER", "CAM"], 1)  # RC 20:33:38, AS
    sc0, sc1 = c["sc"]; add("sc", sc0, "safetyCar", "The safety car comes out", "Everyone must slow down and line up behind it while marshals clear the crashed car. Passing is not allowed.", [], 1, tEnd=sc1)
    n19 = len({p["driver"] for p in pits if p["lap"] == 19 and 1880 < p["tIn"] < 1970}); p3 = next(p for p in pits if p["driver"] == 3)
    add("pit-rush", p3["tIn"], "pit", f"{n19} cars stop for new tyres", "A stop costs less time while the others drive slowly. Verstappen's teammate Hadjar slows the cars behind him so that Red Bull can serve both cars without a delay.", [3, 6], tEnd=1956.6)  # AS
    p44 = next(p for p in pits if p["driver"] == 44); add("ham-stop", p44["tIn"], "pit", "Hamilton serves his penalty", f"His stop takes {p44['stopSeconds']:.1f} seconds, and he drops from first to fourteenth. He had stayed out while the others changed tyres.", ["HAM"])
    add("retire-41", c["OUT_T"][41] - 6, "retirement", "Lindblad spins behind the safety car", "He loses control on fresh, cold tyres and cannot continue.", ["LIN"])  # WP, planetf1.com "strange spin"
    add("unlap", rct("LAPPED CARS MAY NOW"), "safetyCar", "Lawson may catch up a lap", "He is allowed to pass the safety car and rejoin the back of the queue.", ["LAW"], 3)  # RC
    add("restart", sc1, "safetyCar", "Racing again", "Verstappen leads Russell, with 25 laps to go.", ["VER", "RUS"], 1)
    p6 = [p for p in pits if p["driver"] == 6][-1]; add("had-wing", p6["tIn"], "pit", "Hadjar stops with a broken front wing", f"He was third. Changing the nose takes {p6['stopSeconds']:.0f} seconds and he rejoins near the back.", ["HAD"])  # PF1, WP
    t = passed("NOR", "GAS", 3353); add("nor-gas", t, "overtake", "Norris passes Gasly for third", None, ["NOR", "GAS"])
    t = passed("ANT", "NOR", 3884); add("ant-nor", t, "overtake", "Antonelli passes Norris for third", None, ["ANT", "NOR"], 3)
    add("lec-ham", 4037.8, "incident", "The two Ferraris collide", "Leclerc tries the inside of turn 7 and hits his teammate Hamilton, who spins and falls from sixth to tenth.", ["LEC", "HAM"], 1)  # RC 21:11:03, WP
    t = passed("ANT", "RUS", 4077); add("ant-rus", t, "overtake", "Antonelli passes Russell for second", "The two Mercedes drivers are teammates.", ["ANT", "RUS"])
    add("lec-pen", rct("10 SECOND TIME PENALTY FOR CAR 16"), "penalty", "Leclerc gets a 10 second penalty", "The stewards blame him for the collision. The time is added after the finish.", ["LEC"])  # RC
    t = passed("PIA", "NOR", 4894); add("pia-nor", t, "overtake", "Piastri passes Norris for fourth", "He started seventeenth because of a grid penalty.", ["PIA", "NOR"])
    add("rus-wall", 4997.5, "incident", "Russell hits the barrier", "He brakes too late at turn 5 while attacking Antonelli for second, and drops to ninth.", ["RUS", "ANT"], 1)  # RC yellow 05:27:04, F1, WP
    t = passed("NOR", "ANT", 5160); add("last-lap", t, "overtake", "Norris and Piastri pass Antonelli", "Antonelli's car loses power just before the last lap, and he falls from second to fourth.", ["NOR", "PIA", "ANT"], 1); passed("PIA", "ANT", 5163)  # F1
    t = passed("GAS", "ANT", 5221); add("gas-ant", t, "overtake", "Gasly passes Antonelli for fourth", None, ["GAS", "ANT"], 3); t = passed("ANT", "GAS", 5243); add("ant-gas", t, "overtake", "Antonelli wins fourth place back", "Even with less power he passes Gasly before turn 14.", ["ANT", "GAS"])  # WP
    add("retire-14", c["OUT_T"][14], "retirement", "Alonso stops on the last lap", "Engine trouble ends his race in the pit lane. He still counts as nineteenth, because he drove more than 90% of the distance.", ["ALO"])  # WP, RN
    k30 = c["off"][30][50, 3]; add("fastest", k30, "fastestLap", "Lawson sets the fastest lap", "1:35.591, on the last lap.", ["LAW"])
    add("finish", 5259.624, "finish", "Verstappen wins in Las Vegas", f"Norris is 0.639 seconds behind and Piastri third. The lead changed {c['leads'][0]} times at the finish line, and {c['leads'][1]} times counted all around the lap.", ["VER", "NOR", "PIA"], 1)
    t = passed("SAI", "RUS", 5270); add("sai-rus", t, "overtake", "Sainz passes Russell for eighth", "It is decided at the last corner of the last lap. Sainz started twentieth.", ["SAI", "RUS"])  # Williams race report
    add("penalties", 5290.0, "penalty", "Penalties change the order", "Leclerc drops from sixth to tenth, because his 10 seconds are added now. Hadjar gets 10 seconds after the race for slowing too much behind the safety car, and drops from fourteenth to fifteenth.", ["LEC", "HAD"])  # RC, AS
    # every other pass on the road that lasted at least a minute, as minor events
    race = ~c["pit"] & c["visible"]; slow = c["vel"] < 14; slow[NUMS.index(11), tg > 1791] = True; slow[NUMS.index(41), tg > c["OUT_T"][41] - 8] = True  # nobody 'passes' a car that has stopped or crashed
    order = np.argsort(np.argsort(-X, axis=0, kind="stable"), axis=0)
    for i in range(len(NUMS)):
        for j in range(len(NUMS)):
            if i == j or 23 in (NUMS[i], NUMS[j]): continue
            g = X[i] - X[j]; q = np.where((g[1:] > 0) & (g[:-1] <= 0))[0] + 1
            for k in q:
                if not (20 < tg[k] < 5255) or slow[j, k] or not race[i, max(k - 50, 0):k + 50].all() or not race[j, max(k - 50, 0):k + 50].all() or sc0 < tg[k] < sc1: continue
                w = slice(k, min(k + 600, len(tg)))
                if (g[w] <= -1.0).any() or (g[max(k - 300, 0):k] > 1.5).any() or any(a == NUMS[i] and b == NUMS[j] and abs(t - tg[k]) < 1 for a, b, t in used) or any(abs(e["t"] - tg[k]) < 3 and {NUMS[i], NUMS[j]} <= set(e["drivers"]) for e in out): continue
                p = int(order[i, min(k + 3, len(tg) - 1)]) + 1
                if p == 1: continue
                pid = f"pass-{NUMS[i]}-{NUMS[j]}-l{int(X[i, k] // L) + 1}"; pid += "" if all(e["id"] != pid for e in out) else "-2"; add(pid, tg[k], "overtake", f"{last[NUMS[i]]} passes {last[NUMS[j]]}" + (f" for {ORD[p]}" if p in ORD else ""), None, [NUMS[i], NUMS[j]], 3)
    for r in load("team_radio"):
        t = float(secs([r["date"]], 226.3)[0])
        if 0 < t < TEND: add(f"radio-{r['driver_number']}-{int(t)}", t, "radio", f"Radio message from {last[r['driver_number']]}", None, [r["driver_number"]], 3)
    out.sort(key=lambda e: e["t"]); return out
