"""Everything: python build.py [quick]. Writes build/city_*.glb; publish.sh compresses them and writes city.json."""
import sys, time, traceback; t0 = time.time()
from parts import *; import heroes_n, heroes_c, heroes_s, fabric, street, infra, aerial, glow, far
def step(f, *a):
    t = time.time()
    try: r = f(*a)
    except Exception: traceback.print_exc(limit=-3); r = None; print('FAILED', f.__name__, flush=True)
    print(f'{f.__name__} {time.time() - t:.1f}s', flush=True); return r
for f in HERO: step(f)
step(fabric.terrain); step(fabric.street_lamps); step(fabric.generic); P = step(fabric.trees)
for f in [street.surfaces, street.paint, street.roof_units, *infra.EXTRA]: step(f)
for f in glow.ALL: step(f)
fabric.plant(P); step(glow.tree_lights); step(street.vehicles); print('lamps', len(LIGHTS), flush=True)
step(aerial.bake, aerial.footprints(), [osm_poly('w33957359').intersection(shapely.box(-960, 1150, -640, 1450)), osm_poly('w976405284').buffer(14).difference(CORRIDOR)])
def clearance():
    """Nothing of the city may stand between the walls below 4.9 m (the lowest real things over the road are the signal heads and the Flamingo sign, 5.0 m) above the road."""
    n = 0
    for (c, z, m), b in SCENE.items():
        if c in ('ground', 'treesrc', 'carsrc', 'lampsrc') or not b.p: continue
        P = np.concatenate(b.p); d, _, w, zt = track(P[:, 0], P[:, 1]); h = P[:, 2] - zt; bad = (d < w - .2) & (h > .05) & (h < 4.9)
        if bad.any(): n += int(bad.sum()); q = P[bad]; print('  inside walls', c, z, m, int(bad.sum()), np.round(q.mean(0), 1), 'height', np.round([h[bad].min(), h[bad].max()], 1))
    for _, name, _, T_, _ in fabric.INST: d, _, w, _ = track(T_[:, 0], T_[:, 1]); k = int((d < w + .8).sum()); k and print('  inside walls', name, k); n += k
    for (c, z, m), b in SCENE.items():                       # the open areas behind Turn 14 and beside Turn 3
        if c in ('ground', 'treesrc', 'carsrc', 'lampsrc') or not b.p: continue
        P = np.concatenate(b.p); q = shapely.contains_xy(KEEPOUT.buffer(-.3), P[:, 0], P[:, 1]); q[q] = (P[q, 2] - ground(P[q, 0], P[q, 1]) > .3) & (P[q, 2] - ground(P[q, 0], P[q, 1]) < 4.9); q.any() and print('  in open area', c, z, m, int(q.sum()), np.round(P[q].mean(0), 1)); n += int(q.sum())
    for _, name, _, T_, _ in fabric.INST: k = int(shapely.contains_xy(NOPARK, T_[:, 0], T_[:, 1]).sum()); k and print('  in open area or under a stand', name, k); n += k
    print('clearance problems:', n)
from separate import separate; step(separate); step(separate)     # the second run shows what is left
step(clearance)
S = {}
for f in far.ALL: step(f)
step(separate); far.export(f'{OUT}/city_lights.bin')
for c in ('ground', 'sphere', 'hero', 'fabric', 'street', 'show', 'far'):
    I = [(n, s, T_, C) for ch, n, s, T_, C in fabric.INST if ch == c]
    if any(k[0] == c for k in SCENE) or I: S[c] = write_glb(f'{OUT}/city_{c}.glb', c, I)
print('total', sum(s['tris'] for s in S.values()), 'tris', sum(s['draws'] for s in S.values()), 'draws', f'{time.time() - t0:.0f}s')
