"""Local frame of the pit straight: u = metres along the lap, v = metres left of the centreline, w = height above the pit lane.
u runs parallel to the FIA CAD's pit walls and garage front (0.15 degrees off the smoothed centreline); u = 0 is the timing line, v = 0 the centreline at u = 140. Blender (x, y) = world (X, -Z)."""
import json, math, os
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..'))
TR = json.load(open(f'{ROOT}/public/data/track.json')); F = json.load(open(f'{ROOT}/data/geo/frame.json'))
TX = np.stack([np.array(TR['x']), -np.array(TR['z'])], 1); TS = np.arange(TR['count']) * TR['step']; TH = np.array(TR['y'])
_m = (TS > 60) & (TS < 280); _p = TX[_m]; _c = _p.mean(0); _d = np.linalg.svd(_p - _c)[2][0]; _d = _d if _d @ (_p[-1] - _p[0]) > 0 else -_d
D = _d; _a = 0.00268; D = np.array([D[0] * math.cos(_a) - D[1] * math.sin(_a), D[0] * math.sin(_a) + D[1] * math.cos(_a)]); L = np.array([-D[1], D[0]]); O = _c + _d * (140. - float(np.mean(TS[_m]))) - D * 140.
YAW = math.atan2(D[1], D[0])
Z0 = float(np.mean(TH[(TS > 20) & (TS < 280)]))
def uv(p): p = np.asarray(p, float); return np.stack([(p - O) @ D, (p - O) @ L], -1)
def xy(u, v): u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); return O + u[..., None] * D + v[..., None] * L
def latlon(la, lo):
    e = (np.asarray(lo) - F['lon0']) * F['mPerDegLon']; n = (np.asarray(la) - F['lat0']) * F['mPerDegLat']; c, s = math.cos(F['rotationRad']), math.sin(F['rotationRad'])
    return np.stack([e * c - n * s + F['tx'], e * s + n * c + F['ty']], -1)
