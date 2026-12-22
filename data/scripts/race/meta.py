"""Drivers, teams and the choice of passing side."""
import json
import numpy as np
from common import HERE, LAPS
DRIVERS = {
    3: dict(code="VER", first="Max", last="Verstappen", country="NED", team="redbull"), 1: dict(code="NOR", first="Lando", last="Norris", country="GBR", team="mclaren"),
    81: dict(code="PIA", first="Oscar", last="Piastri", country="AUS", team="mclaren"), 12: dict(code="ANT", first="Kimi", last="Antonelli", country="ITA", team="mercedes"),
    10: dict(code="GAS", first="Pierre", last="Gasly", country="FRA", team="alpine"), 43: dict(code="COL", first="Franco", last="Colapinto", country="ARG", team="alpine"),
    44: dict(code="HAM", first="Lewis", last="Hamilton", country="GBR", team="ferrari"), 55: dict(code="SAI", first="Carlos", last="Sainz", country="ESP", team="williams"),
    63: dict(code="RUS", first="George", last="Russell", country="GBR", team="mercedes"), 16: dict(code="LEC", first="Charles", last="Leclerc", country="MON", team="ferrari"),
    27: dict(code="HUL", first="Nico", last="Hülkenberg", country="GER", team="audi"), 5: dict(code="BOR", first="Gabriel", last="Bortoleto", country="BRA", team="audi"),
    87: dict(code="BEA", first="Oliver", last="Bearman", country="GBR", team="haas"), 30: dict(code="LAW", first="Liam", last="Lawson", country="NZL", team="racingbulls"),
    6: dict(code="HAD", first="Isack", last="Hadjar", country="FRA", team="redbull"), 51: dict(code="CAM", first="Rafael", last="Câmara", country="BRA", team="haas"),
    18: dict(code="STR", first="Lance", last="Stroll", country="CAN", team="astonmartin"), 77: dict(code="BOT", first="Valtteri", last="Bottas", country="FIN", team="cadillac"),
    14: dict(code="ALO", first="Fernando", last="Alonso", country="ESP", team="astonmartin"), 41: dict(code="LIN", first="Arvid", last="Lindblad", country="GBR", team="racingbulls"),
    11: dict(code="PER", first="Sergio", last="Pérez", country="MEX", team="cadillac"), 23: dict(code="ALB", first="Alexander", last="Albon", country="THA", team="williams"),
}
TEAMS = {  # name, colour readable on light and dark
    "mclaren": ("McLaren", "#FF8000"), "redbull": ("Red Bull Racing", "#5C86C9"), "mercedes": ("Mercedes", "#00B8A5"), "ferrari": ("Ferrari", "#E8002D"),
    "astonmartin": ("Aston Martin", "#229971"), "williams": ("Williams", "#2F6BFF"), "alpine": ("Alpine", "#19B5F5"), "racingbulls": ("Racing Bulls", "#A9BEFF"),
    "audi": ("Audi", "#F0503C"), "haas": ("Haas", "#8E9499"), "cadillac": ("Cadillac", "#B59A57"),
}
def moments():
    f = HERE / "moments.json"; return json.loads(f.read_text())["passes"] if f.exists() else []

def corner_ahead(tr, s, reach=750.0):
    """Direction (+1 left, -1 right) of the next real corner from s, 0 if none within reach."""
    q = s + np.arange(-10, reach, 4.0); k = tr.kappa(q); i = np.where(np.abs(k) > 1 / 110)[0]
    return int(np.sign(k[i[0]:i[0] + 6].mean())) if len(i) else 0

def choose_sides(eps, dist, t, tr, nums, L):
    """+1: car i is on the left of car j while they are alongside."""
    ms = moments(); out = []; last = {}
    for e in eps:
        i, j = nums[e["i"]], nums[e["j"]]; mid = (e["a"] + e["b"]) // 2; lap = int(dist[e["i"], mid] // L) + 1
        attacker = e["i"] if e["before"] < 0 else e["j"]
        c = corner_ahead(tr, dist[attacker, e["a"]] % L) or 1  # the attacker takes the inside of the next corner
        side = c if attacker == e["i"] else -c; e["how"] = "estimated"
        prev = last.get((e["i"], e["j"]))
        if prev and t[e["a"]] - prev[0] < 3.0: side = prev[1]
        near = sorted(((max(t[e["a"]] - m["t"], m["t"] - t[e["b"]], 0.0), q) for q, m in enumerate(ms) if {m["attacker"], m["defender"]} == {i, j}))[:1]
        for gap, q in near:
            m = ms[q]
            if gap < 4.0:
                if m.get("side") in ("left", "right"): sd = 1 if m["side"] == "left" else -1
                elif m.get("side") in ("inside", "outside"): sd = c if m["side"] == "inside" else -c
                else: continue
                side = sd if m["attacker"] == i else -sd; e["how"] = m["basis"]; e["locked"] = True; e["moment"] = m
        last[e["i"], e["j"]] = (t[e["b"]], side); e["attacker"] = nums[attacker]; e["lap"] = lap; out.append(side)
    return out
