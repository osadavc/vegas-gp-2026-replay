"""Point lights for the engine (engine/showlights.ts): pt() collects them, export() writes public/models/env/city_lights.bin."""
from fabric import *
PTS = []
def yaw_of(d): return math.atan2(d[0], -d[1])                 # world yaw: 0 = +Z (south), towards +X
def pt(x, y, z, color, flux, r=.10, mode=0, phase=None, yaw=0., run=0., far=False):
    """color: rgb with maximum 1; flux: brightness times area (m2), 1 = a road lamp seen from the side; r: lamp radius in metres."""
    PTS.append((x, z, -y, *color, flux, r, mode + (128 if far else 0), rng.random() if phase is None else phase % 1., yaw, run))
def pts(P, color, flux, r=.10, mode=0, yaw=0., run=0., far=False, phase=None):
    P = np.asarray(P, float); n = len(P)
    if not n: return
    b = lambda v, w=None: np.broadcast_to(np.asarray(v, float), (n,) if w is None else (n, w))
    PTS.extend(np.concatenate([P[:, :1], P[:, 2:3], -P[:, 1:2], b(color, 3), *[b(v)[:, None] for v in (flux, r, mode + (128 if far else 0), rng.random(n) if phase is None else phase, yaw, run)]], 1).tolist())
def export(path):
    A = np.array(PTS, float); out = (A[:, 8] < 128) & (np.abs((A[:, :3] - (-150, 0, -750)) / .05) >= 32700).any(1); A[out, 8] += 128; far = A[:, 8:9] >= 128; q = np.where(far, A[:, :3] / .6, (A[:, :3] - (-150, 0, -750)) / .05).round(); ok = (np.abs(q) < 32700).all(1); A, q = A[ok], q[ok]; n = len(A)
    # nearest things last does not matter (additive); sort by place so the file compresses
    o = np.lexsort((q[:, 0], q[:, 2] // 512, A[:, 8])); A, q = A[o], q[o]
    d = np.zeros(n, dtype=[('p', '<i2', 3), ('f', '<u2'), ('c', 'u1', 4), ('e', 'u1', 4)]); d['p'] = q; d['f'] = np.clip((np.log2(np.maximum(A[:, 6], 1e-9)) + 12) / 24, 0, 1) * 65535
    d['c'][:, :3] = np.clip(A[:, 3:6], 0, 1) * 255; d['c'][:, 3] = A[:, 8]; d['e'][:, 0] = np.clip(A[:, 7] * 50, 1, 255); d['e'][:, 1] = A[:, 9] * 255; d['e'][:, 2] = np.round((A[:, 10] % (2 * math.pi)) / .0246399) % 255; d['e'][:, 3] = np.clip(A[:, 11] / 20, 1, 255)
    d.tofile(path); print(f'  {n} light points, {n * 16 / 1e6:.2f} MB; modes', dict(zip(*[v.tolist() for v in np.unique(A[:, 8], return_counts=True)])), '; dropped', int((~ok).sum()))
