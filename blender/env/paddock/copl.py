"""Finds faces of the raw build that lie on each other (same facing, gap under 6 mm, overlap over 20 cm2): uv run --with numpy copl.py build/paddock_main.glb ..."""
import sys, json, struct, collections, numpy as np
CT = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}
def load(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); k = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)[a['type']]; return np.frombuffer(B, CT[a['componentType']], a['count'] * k, o).reshape(-1, k)
    for nd in J['nodes']:
        if 'mesh' in nd:
            for p in J['meshes'][nd['mesh']]['primitives']: yield nd.get('name', '?'), J['materials'][p['material']]['name'], acc(p['attributes']['POSITION']).astype(float), acc(p['indices']).reshape(-1, 3).astype(int)
def clip(P, Q):
    for i in range(3):
        a, b = Q[i], Q[(i + 1) % 3]; o = []; s = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        for j in range(len(P)):
            p, q = P[j], P[(j + 1) % len(P)]; sp, sq = s(p), s(q)
            if sp >= 0: o.append(p)
            if (sp > 0) != (sq > 0) and sp != sq: t = sp / (sp - sq); o.append(p + t * (q - p))
        P = o
        if len(P) < 3: return 0.
    P = np.array(P); return .5 * abs(np.dot(P[:, 0], np.roll(P[:, 1], -1)) - np.dot(P[:, 1], np.roll(P[:, 0], -1)))
T, M = [], []
for f in [a for a in sys.argv[1:] if a[0] != '-']:
    for nd, m, p, i in load(f): T.append(p[i]); M += [(nd, m)] * len(i)
T = np.concatenate(T); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(N, axis=1); ok = A > 8e-3; idx = np.where(ok)[0]; N = N / np.maximum(A, 1e-12)[:, None]; SOLID = '--solid' in sys.argv
print('faces', len(T), 'large', len(idx))
C = T.mean(1); D = (N * C).sum(1); H = collections.defaultdict(list); out = collections.Counter(); ex = {}; seen = set()
for i in idx:
    n = tuple(np.round(N[i] * 25).astype(int)); ax = int(np.argmax(abs(N[i]))); uv = [k for k in range(3) if k != ax]; lo, hi = T[i][:, uv].min(0), T[i][:, uv].max(0)
    if (hi - lo).max() > 60: continue
    for x in range(int(lo[0] // 2), int(hi[0] // 2) + 1):
        for y in range(int(lo[1] // 2), int(hi[1] // 2) + 1): H[(n, x, y, int(round(D[i] / .05)))].append(i)
for (n, x, y, d), L in list(H.items()):
    L2 = L + H.get((n, x, y, d + 1), [])
    for a in L:
        for b in L2:
            if a >= b or (a, b) in seen: continue
            seen.add((a, b)); g = abs(N[a] @ (C[b] - C[a]))
            if g > .006 or N[a] @ N[b] < .9999: continue
            ax = int(np.argmax(abs(N[a]))); uv = [k for k in range(3) if k != ax]; P, Q = T[a][:, uv], T[b][:, uv]
            sg = lambda t: (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[1, 1] - t[0, 1]) * (t[2, 0] - t[0, 0])
            if sg(P) < 0: P = P[::-1]
            if sg(Q) < 0: Q = Q[::-1]
            if (np.minimum(P.max(0), Q.max(0)) <= np.maximum(P.min(0), Q.min(0))).any(): continue
            s = clip(list(P), Q)
            if s > 2e-3: k = tuple(sorted((M[a], M[b]))) + (round(g * 1000),); out[k] += s; ex.setdefault(k, []).append((round(s, 3), C[a].round(2).tolist(), 'up' if N[a][1] > .9 else 'side'))
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import frame
def place(c): q = frame.uv([[c[0], -c[2]]])[0]; return f'u {q[0]:.1f} v {q[1]:.2f} w {c[1] - frame.Z0:.2f}'
for k, s in out.most_common(60):
    if SOLID and ('M_PadShadow' in str(k) or k[2] > 3): continue
    e = sorted(ex[k], reverse=True); g = collections.Counter(); w = {}
    for a, c, t in e: q = place(c).split(); b = (round(float(q[1])), round(float(q[3])), t); g[b] += a; w.setdefault(b, place(c))
    print(f'{s:8.2f} m2 gap {k[2]} mm  {k[0][0]} {k[0][1]} x {k[1][1]} |', '; '.join(f'{w[b]} {b[2]} {a:.2f}' for b, a in g.most_common(7)))
