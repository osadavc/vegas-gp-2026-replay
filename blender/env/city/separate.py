"""Walls, windows, trims and roofs are built on the same outlines, so many lie in exactly the same plane and flicker (z-fighting).
separate() finds every pair that overlaps in one plane and moves the upper one out: detail over base, GAP metres per layer.
A wall that is completely covered is removed. Signs up to REACH in front of a moved wall move with it, so nothing gets swallowed.
The gap has to be larger than the 16 bit position grid of the compressed files (up to 4 cm)."""
import numpy as np, shapely
from shapely import STRtree
from kit import SCENE, MATS
GAP, NEAR, REACH, SKIP = .07, .05, .9, ('ground', 'treesrc', 'carsrc', 'lampsrc')
def level(m): return 5 if 'Neon' in m or 'Led' in m or 'Sign' in m else 3 if 'Fac' in m else 2 if 'Trim' in m else 1

def facets():
    """Flat pieces: (batch, patch, vertices, triangles, normal, distance, area)."""
    out = []
    for key, b in SCENE.items():
        if key[0] in SKIP: continue
        k0 = 0
        for j, p in enumerate(b.p):
            t = b.i[j] - k0; k0 += len(p)
            e = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); a = np.linalg.norm(e, axis=1); ok = a > 1e-4
            if not ok.any() or a.sum() / 2 < .03: continue
            t, a, e = t[ok], a[ok] / 2, e[ok] / a[ok][:, None]; d = (e * p[t[:, 0]]).sum(1)
            if (e @ e[0] > .99995).all() and np.ptp(p[t.ravel()] @ e[0]) < .01: groups = [np.arange(len(t))]
            else:                                                      # pieces that share corners belong together
                r = np.arange(len(p))
                for _ in range(40):
                    m = r[t].min(1); n = r.copy(); np.minimum.at(n, t.ravel(), np.repeat(m, 3)); n = n[n]
                    if (n == r).all(): break
                    r = n
                l = r[t[:, 0]]; o = np.argsort(l, kind='stable'); groups = np.split(o, np.flatnonzero(np.diff(l[o])) + 1)
            for g in groups:
                s = a[g].sum(); n = e[g[0]]
                if s < .03 or (e[g] @ n < .9999).any(): continue        # rounded shapes stay as they are
                v = np.unique(t[g]); out.append((key, j, v, t[g], n, float(p[v].mean(0) @ n), float(s)))
    return out

def separate():
    F = facets(); n = len(F); N = np.array([f[4] for f in F]); D = np.array([f[5] for f in F]); A = np.array([f[6] for f in F]); V = np.array([level(f[0][2]) for f in F])
    lo = np.array([SCENE[f[0]].p[f[1]][f[2]].min(0) for f in F]); hi = np.array([SCENE[f[0]].p[f[1]][f[2]].max(0) for f in F])
    B = shapely.box(lo[:, 0] - .05, lo[:, 1] - .05, hi[:, 0] + .05, hi[:, 1] + .05); i, j = STRtree(B).query(B); w = i < j; i, j = i[w], j[w]
    C = np.array([SCENE[f[0]].p[f[1]][f[2]].mean(0) for f in F]); k = ((N[i] * N[j]).sum(1) > .9998) & (lo[i, 2] < hi[j, 2] + .02) & (lo[j, 2] < hi[i, 2] + .02); i, j = i[k], j[k]
    h = ((C[j] - C[i]) * N[i]).sum(1); k = np.abs(h) < REACH; i, j, h = i[k], j[k], h[k]; shape = {}
    def flat(q, nn):
        """The piece as a drawing on its plane; both pieces of a pair use the same axes."""
        f = F[q]; ax = int(np.argmax(np.abs(nn))); c = [x for x in range(3) if x != ax]; key = (q, ax)
        if key not in shape: p = SCENE[f[0]].p[f[1]]; shape[key] = shapely.union_all(shapely.make_valid(shapely.polygons(p[f[3]][:, :, c])), grid_size=.001)
        return shape[key], abs(nn[ax])
    up = []; area = 0.; close = 0; hidden = {}
    for a, b, d in zip(i, j, h):
        (x, c), (y, _) = flat(a, N[a]), flat(b, N[a]); s = shapely.area(shapely.intersection(x, y, grid_size=.001)) / c
        if s < min(.08, .3 * min(A[a], A[b])): continue
        if abs(d) < NEAR: area += s; close += 1
        first = d > 0 if abs(d) > .006 else (V[b] > V[a] if max(A[a], A[b]) < 1.15 * min(A[a], A[b]) and V[a] != V[b] else A[b] <= A[a])
        lo_, hi_, g = (a, b, d) if first else (b, a, -d); up.append((lo_, hi_, g))
        if abs(d) < .006 and s > .985 * A[lo_] and not MATS[F[hi_][0][2]].get('alpha'): hidden.setdefault(lo_, []).append(hi_)
    gone = set()
    for q in sorted(hidden, key=lambda q: A[q]):
        if any(c not in gone for c in hidden[q]): gone.add(q)
    up = [u for u in up if u[0] not in gone and u[1] not in gone]
    move = np.zeros(n)
    for _ in range(12):                                                # each layer above everything it covers
        worst = 0.
        for a, b, d in up:
            need = move[a] + GAP - d
            if move[b] < need - 1e-6 and need < 12 * GAP: worst = max(worst, need - move[b]); move[b] = need
        if worst < 1e-6: break
    for q in np.flatnonzero(move): f = F[q]; SCENE[f[0]].p[f[1]][f[2]] += f[4] * move[q]
    cut = {}
    for q in gone: cut.setdefault((F[q][0], F[q][1]), []).append(F[q][3])
    for (key, j), ts in cut.items():
        b = SCENE[key]; k0 = sum(len(p) for p in b.p[:j]); bad = {tuple(t) for t in np.concatenate(ts) + k0}; b.i[j] = np.array([t for t in b.i[j] if tuple(t) not in bad], int).reshape(-1, 3)
    print(f'separate: {n} flat pieces, {close} overlapping pairs, {area:.0f} m2; {len(gone)} hidden pieces removed; moved {(move > 0).sum()}, furthest {move.max():.2f} m', flush=True)
