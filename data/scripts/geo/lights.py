"""data/geo/floodlights_draft.json (published as public/data/floodlights.json by blender/env/circuit/publish.sh): every floodlight head, from the 2026 onboard lap and the FIA pit drawing. Run: uv run --with numpy python data/scripts/geo/lights.py"""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); import survey as V
R = Path(__file__).resolve().parents[3]; T = json.loads((R/"data/geo/track_draft.json").read_text()); n, st, L = T["count"], T["step"], T["length"]
A = {k: np.array(T[k]) for k in ("x", "y", "z", "leftX", "leftZ", "wallLeft", "wallRight")}
def at(s, d):
    j = (s % L)/st; i = int(j) % n; k = (i+1) % n; f = j-int(j); m = lambda a: A[a][i]*(1-f)+A[a][k]*f; return m("x")+m("leftX")*d, m("y"), m("z")+m("leftZ")*d
def wall(s, side):  # nearest wall within 6 m along the lap, so the string runs straight past openings
    j = int((s % L)/st); a = A["wallLeft" if side == "L" else "wallRight"]; return float(np.median(a[[(j+q) % n for q in range(-3, 4)]]))
TOW = []   # per string: heads and tower feet (world), for the models
def keep(heads, feet): TOW.append(dict(heads=[[h['x'], h['y'], h['z']] for h in heads], feet=[[round(float(v), 2) for v in f] for f in feet])); return heads
def line(a, b, side):
    """Head positions along one string: walks the wall line in the world, so spacing stays true on run-off curves."""
    ss = np.arange(a, b, .5); P = []
    for s in ss: d = wall(s, side)-1.0; P.append(at(s, d if side == "L" else -d))   # heads overhang the road, about 1 m inside the wall
    P = np.array(P); q = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, [0, 2]], axis=0).T))]; pitch = V.TOWER/V.HEADS; u = np.arange(pitch/2, q[-1], pitch)
    k = 9; Pm = P.copy()   # light smoothing: trusses run straight
    for c in range(3): Pm[:, c] = np.convolve(np.pad(P[:, c], k, mode="edge"), np.ones(2*k+1)/(2*k+1), "valid")
    tg = np.gradient(Pm[:, [0, 2]], axis=0); tg /= np.hypot(*tg.T)[:, None]; nn = np.stack([tg[:, 1], -tg[:, 0]], 1); mid = np.array([[at(v, 0)[0], at(v, 0)[2]] for v in ss])-Pm[:, [0, 2]]; nn *= -np.sign((nn*mid).sum(1))[:, None]; k_ = max(1, round(q[-1]/V.TOWER)); feet = [[np.interp(v, q, Pm[:, 0])+INSET*np.interp(v, q, nn[:, 0]), np.interp(v, q, P[:, 1]), np.interp(v, q, Pm[:, 2])+INSET*np.interp(v, q, nn[:, 1])] for v in np.linspace(0, q[-1], k_+1)]
    return keep([dict(x=round(float(np.interp(v, q, Pm[:, 0])), 2), y=round(float(np.interp(v, q, Pm[:, 1]))+V.LAMP_Y, 2), z=round(float(np.interp(v, q, Pm[:, 2])), 2), s=round(float(np.interp(v, q, ss)) % L, 1), side=side) for v in u], feet)
# Turn 1: the strings run through the towers of the FIA pit drawing (s, d of each tower foot), heads INSET m on the road side of them.
INSET = 2.45; T1R = [(208.6, -10.8), (237.6, -10.4), (265.9, -10.4), (293.1, -11.6), (310.9, -23.4), (319.3, -45.2)]; T1R2 = [(362.8, -28.6), (376.0, -14.5), (392.0, -11.0)]; T1L = [(310., 24.7), (337.9, 18.8), (376.3, 11.7), (394., 10.6)]; T1L_Y = 8.3   # pit-side truss: 8.3 m, scaled from the broadcast frame at tsn 660 s
def string(tw, side, y=V.LAMP_Y):
    """Heads along straight trusses between tower feet given in world coordinates; the first point only gives the direction."""
    P = np.array(tw); seg = np.diff(P[:, [0, 2]], axis=0); ln = np.hypot(*seg.T); u = seg/ln[:, None]; nrm = np.stack([u[:, 1], -u[:, 0]], 1)*(1 if side == "L" else -1); C = np.array([[at(s_, 0)[0], at(s_, 0)[2]] for s_ in np.arange(0, L, 4)]); ss = np.arange(0, L, 4); out = []
    for k in range(len(ln)):
        n_ = max(1, round(ln[k]/(V.TOWER/V.HEADS))); m = (P[k]+P[k+1])[[0, 2]]/2; q = C[np.argmin(((C-m)**2).sum(1))]-m; nk = nrm[k] if nrm[k]@q > 0 else -nrm[k]
        for f in (np.arange(n_)+.5)/n_: x = P[k]*(1-f)+P[k+1]*f; h = x[[0, 2]]+nk*INSET; out.append(dict(x=round(float(h[0]), 2), y=round(float(x[1])+y, 2), z=round(float(h[1]), 2), s=round(float(ss[np.argmin(((C-h)**2).sum(1))]), 1), side=side))
    return keep(out, P)
def turn1():
    # no towers in the drawing and no truss in the broadcast frame between the fourth and the fifth outer tower: the outside of the run-off is open
    f = lambda a: [np.array(at(*t)) for t in a]; return string(f(T1R)[1:], "R")+string(f(T1R2), "R"), string(f(T1L), "L", T1L_Y)
def turn5():
    """The left string keeps to the Koval wall past Turn 5 and ends in the escape road (broadcast at tsn 754-758 s)."""
    p, q = (np.array(at(s_, wall(s_, "L"))) for s_ in (1440., 1530.)); D = q-p; D[1] = 0; D /= np.linalg.norm(D); o = np.array([D[2], 0, -D[0]])*(INSET-1.0); return string([q+D*t+o for t in (0., 27., 54., 80.)], "L")
def turn3():
    """Turn 2 to Turn 3: right string along the wall up to s 535, then the string behind the outer wall of the run-off (pole lap at s 431 to 577). No tower where the television camera looks over the wall."""
    q = json.loads((R/"data/geo/t3_runoff.json").read_text()); w = np.concatenate([np.array(q[k]) for k in "abcd"]); w = w[np.r_[True, np.hypot(*np.diff(w, axis=0).T) > .05]]; g = np.r_[0, np.cumsum(np.hypot(*np.diff(w, axis=0).T))]
    t = np.arange(2., g[-1]-2, 28.6); x, z = np.interp(t, g, w[:, 0]), np.interp(t, g, w[:, 1]); f = np.stack([np.interp(t+1, g, w[:, 0])-np.interp(t-1, g, w[:, 0]), np.interp(t+1, g, w[:, 1])-np.interp(t-1, g, w[:, 1])], 1); f /= np.hypot(*f.T)[:, None]
    o = np.stack([-f[:, 1], f[:, 0]], 1); c = np.array([at(600., 0)[0], at(600., 0)[2]]); o *= np.where(((c-np.stack([x, z], 1))*o).sum(1) > 0, -1, 1)[:, None]; p = np.stack([x, z], 1)+o*1.6
    free = ~((p[:, 0] > 84) & (p[:, 0] < 152) & (p[:, 1] < -70)); y = at(600., 0)[1]; return line(396, 535, "R"), string([np.array([a, y, b]) for a, b in p[free]], "L")
if __name__ == "__main__":
    r1, l1 = turn1(); r3, l3 = turn3(); out = []
    for a, b, sd in V.LIGHTS:
        if a < 0 and sd == "R": out += line(a, 238, sd)+r1   # the straight up to the tower at 237.6, then Turn 1
        elif a == 392: out += l1+r3+l3+line(724, 1530, sd)+turn5()
        else: out += line(a, b, sd)
    (R/"data/geo/floodlights_draft.json").write_text(json.dumps({"lights": out}, separators=(",", ":")))
    (R/"data/geo/light_strings.json").write_text(json.dumps(TOW)); P = np.array([[h["x"], h["z"]] for h in out]); g = np.hypot(*np.diff(P, axis=0).T); print(len(out), "heads; spacing median %.2f" % np.median(g), "min %.2f" % g.min(), "bytes", (R/"data/geo/floodlights_draft.json").stat().st_size)
