"""Small objects and vehicles with baked shading. An Obj is modelled once in its own space (x right, y forward, z up, metres, z = 0 is the ground),
gets ambient occlusion by ray casting, and is then stamped into the scene as often as needed: colour = albedo * openness * light on that face."""
import math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import kit
from kit import rect, tess, grey

def _dirs(n):   # cosine-weighted hemisphere around +z
    k = np.arange(n) + .5; r = np.sqrt(k / n); a = k * math.pi * (3 - math.sqrt(5)); return np.stack([r * np.cos(a), r * np.sin(a), np.sqrt(1 - r * r)], 1)
RAYS = _dirs(20)

class Obj:
    def __init__(s, name, ao=1.6, floor=True): s.name, s.f, s.ao, s.floor, s.baked, s.foot, s.n = name, [], ao, floor, None, [], 0
    # ---- raw faces: polygon, colour, glow (unlit), picture name or None, picture corners
    def face(s, P, col, glow=False, art=None, uv=None, n=None):
        P = np.asarray(P, float)
        if n is not None and np.cross(P[1] - P[0], P[2] - P[1]) @ np.asarray(n, float) < 0: P = P[::-1]; uv = None if uv is None else np.asarray(uv)[::-1]
        s.f.append((P, np.broadcast_to(np.asarray(col, float), (3,)).copy(), glow, art, uv)); return s
    def pic(s, name, a, b, c, d, lum=1., glow=False, uv=None): return s.face([a, b, c, d], (lum,) * 3 if np.isscalar(lum) else lum, glow, name, rect(name) if uv is None else uv)
    def bx(s, lo, hi, col, c=0., glow=False, skip=''):
        """Box with chamfered edges."""
        lo, hi = np.minimum(lo, hi).astype(float), np.maximum(lo, hi).astype(float); c = min(c, .45 * float((hi - lo).min())); m, h = (lo + hi) / 2, (hi - lo) / 2; i = h - c
        for ax in range(3):
            a, b = [(1, 2), (2, 0), (0, 1)][ax]
            for sg in (-1, 1):
                if 'xyz'[ax] + '-+'[sg > 0] in skip: continue
                Q = np.zeros((4, 3)); Q[:, ax] = sg * h[ax]; Q[:, a] = np.array([-1, 1, 1, -1]) * i[a]; Q[:, b] = np.array([-1, -1, 1, 1]) * i[b]; s.face(m + (Q if sg > 0 else Q[::-1]), col, glow)
        if c > 0:
            for ax in range(3):
                a, b = [(1, 2), (2, 0), (0, 1)][ax]
                for p in (-1, 1):
                    for q in (-1, 1):
                        Q = np.zeros((4, 3)); Q[:, ax] = np.array([-1, 1, 1, -1]) * i[ax]; Q[:, a] = p * np.array([h[a], h[a], i[a], i[a]]); Q[:, b] = q * np.array([i[b], i[b], h[b], h[b]]); n = np.zeros(3); n[a], n[b] = p, q; s.face(m + Q, col, glow, n=n)
            for p in (-1, 1):
                for q in (-1, 1):
                    for r in (-1, 1): g = np.array([p, q, r], float); Q = np.array([[h[0], i[1], i[2]], [i[0], h[1], i[2]], [i[0], i[1], h[2]]]) * g; s.face(m + Q, col, glow, n=g)
        return s
    def ext(s, prof, hw, col, c=.03, side=None, glow=False, x0=0., caps=True):
        """Side view [(y, z)] extruded to both sides; hw = half width, a number or a function of (y, z) (tumblehome); c = chamfer."""
        P = np.asarray(prof, float); a = np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]); P = P if a > 0 else P[::-1]; n = len(P); H = hw if callable(hw) else (lambda y, z: hw)
        e = np.roll(P, -1, 0) - P; e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9); nr = np.stack([e[:, 1], -e[:, 0]], 1); m = nr + np.roll(nr, 1, 0); m /= np.maximum((m * nr).sum(1, keepdims=True), .35); I = P - m * c
        W = np.array([H(*p) for p in P]); V = np.array([H(*p) for p in I]) if callable(hw) else W; T = tess([I]) if caps else []
        for i in range(n):
            j = (i + 1) % n; q = lambda A, w, k, sg: (x0 + sg * w[k], A[k, 0], A[k, 1]); nn = (0, nr[i, 0], nr[i, 1])
            s.face([q(P, W - c, i, -1), q(P, W - c, j, -1), q(P, W - c, j, 1), q(P, W - c, i, 1)], col, glow, n=nn)
            if c > 0: [s.face([q(P, W - c, i, sg), q(P, W - c, j, sg), q(I, V, j, sg), q(I, V, i, sg)], col, glow, n=(sg, nn[1], nn[2])) for sg in (-1, 1)]
        for t in T:
            for sg in (-1, 1): s.face([(x0 + sg * V[k], I[k, 0], I[k, 1]) for k in t], col if side is None else side, glow, n=(sg, 0, 0))
        return s
    def cyl(s, a, b, r0, col, r1=None, seg=12, caps=True, glow=False):
        a, b = np.asarray(a, float), np.asarray(b, float); r1 = r0 if r1 is None else r1; t = b - a; t = t / np.linalg.norm(t); ref = np.array([0, 0, 1.]) if abs(t[2]) < .9 else np.array([1., 0, 0]); u = np.cross(ref, t); u /= np.linalg.norm(u); v = np.cross(t, u); g = np.arange(seg) * 2 * math.pi / seg; R = u * np.cos(g)[:, None] + v * np.sin(g)[:, None]
        for i in range(seg): j = (i + 1) % seg; s.face([a + R[i] * r0, a + R[j] * r0, b + R[j] * r1, b + R[i] * r1], col, glow, n=R[i] + R[j])
        if caps:
            for p, r, sg in ((a, r0, -1), (b, r1, 1)):
                if r > 1e-3: s.face(p + (R if sg > 0 else R[::-1]) * r, col, glow)
        return s
    def tub(s, pts, r, col, seg=6, glow=False):
        P = np.asarray(pts, float); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); u = np.cross([0, 0, 1.] if abs(T[0][2]) < .9 else [1., 0, 0], T[0]); u /= np.linalg.norm(u); R = []; g = np.arange(seg) * 2 * math.pi / seg
        for t in T: u = u - t * (u @ t); u /= np.linalg.norm(u); v = np.cross(t, u); R.append(u * np.cos(g)[:, None] + v * np.sin(g)[:, None])
        for k in range(len(P) - 1):
            for i in range(seg): j = (i + 1) % seg; s.face([P[k] + R[k][i] * r, P[k] + R[k][j] * r, P[k + 1] + R[k + 1][j] * r, P[k + 1] + R[k + 1][i] * r], col, glow, n=R[k][i] + R[k][j])
        return s
    def bar(s, a, b, w, col, h=None, glow=False):
        a, b = np.asarray(a, float), np.asarray(b, float); t = b - a; n = np.linalg.norm(t); t /= n; ref = np.array([0, 0, 1.]) if abs(t[2]) < .95 else np.array([1., 0, 0]); x = np.cross(t, ref); x /= np.linalg.norm(x); y = np.cross(x, t); X, Y = x * w / 2, y * (h or w) / 2
        for p, q, m in ((-X - Y, X - Y, -y), (X - Y, X + Y, x), (X + Y, -X + Y, y), (-X + Y, -X - Y, -x)): s.face([a + p, a + q, b + q, b + p], col, glow, n=m)
        for o, k in ((a, -1), (b, 1)): s.face([o - X - Y, o + X - Y, o + X + Y, o - X + Y], col, glow, n=t * k)
        return s
    def wheel(s, y, r, w, x, col=(.02, .02, .021), rim=(.32, .33, .35), seg=18, k=.62, both=True):
        """Road wheel pair: outer faces at |x|."""
        for sg in ((-1, 1) if both else (1,)):
            a, b = np.array([sg * (x - w), y, r]), np.array([sg * x, y, r]); g = np.arange(seg) * 2 * math.pi / seg; R = np.stack([0 * g, np.cos(g), np.sin(g)], 1); d = np.array([sg, 0, 0.])
            rings = [(a, r * .94), (a + d * w * .12, r), (b - d * w * .12, r), (b, r * .94), (b - d * .005, r * (k + .05)), (b - d * .02, r * k), (b - d * .06, r * k * .82), (b - d * .035, r * k * .28), (b - d * .03, .001)]; cs = [col, col, col, np.array(col) * 1.4, col, rim, np.array(rim) * .45, rim]
            for (p, q), (m, t), c in zip(rings, rings[1:], cs):
                for i in range(seg):
                    j = (i + 1) % seg; Q = [p + R[i] * q, p + R[j] * q, m + R[j] * t, m + R[i] * t]; nn = np.cross(Q[1] - Q[0], Q[2] - Q[1]) if t > .01 else d; want = (R[i] + R[j]) * (1 if c is col and abs(q - t) < r * .1 else .1) + d * (0 if q == t else 1 if (m - b) @ d > -w * .5 else -1); s.face(Q, c, n=want)
        return s
    def move(s, dx=0, dy=0, dz=0, yaw=0., k=1.):
        """A copy of the faces, turned about z and shifted; used to put objects together."""
        c, q = math.cos(yaw), math.sin(yaw); M = np.array([[c, q, 0], [-q, c, 0], [0, 0, 1]]) * k; o = Obj(s.name, s.ao, s.floor); o.f = [(P @ M.T + (dx, dy, dz), *r) for P, *r in s.f]; return o
    def join(s, o, *a, **k): s.f += (o.move(*a, **k) if a or k else o).f; return s
    def shadow(s, x0, x1, y0, y1, k=1.): s.foot.append((x0, x1, y0, y1, k)); return s

    def settle(s):
        """Faces of one object that share a plane would flicker: the smaller of two that overlap moves out by 5 mm."""
        D = []
        for P, *_ in s.f:
            n = sum(np.cross(P[k] - P[0], P[k + 1] - P[0]) for k in range(1, len(P) - 1)); l = np.linalg.norm(n); n = n / max(l, 1e-12); D.append([n, n @ P.mean(0), l / 2, P.min(0), P.max(0)])
        if not D: return
        N, O, A, L, H = (np.array([d[i] for d in D]) for i in range(5)); o = np.argsort(-A)
        for r, i in enumerate(o):
            if A[i] < 4e-4: break
            j = o[:r]; j = j[(N[j] @ N[i] > .9995) & (np.abs(O[j] - O[i]) < .0035)]
            if len(j):
                q = np.minimum(H[j], H[i]) - np.maximum(L[j], L[i]); ax = int(np.argmax(np.abs(N[i]))); q = np.delete(q, ax, 1)
                if ((q > .004).all(1) & (q.prod(1) > 2e-4)).any(): d = float((O[j] - O[i]).max()) + .005; P, *w = s.f[i]; s.f[i] = (P + N[i] * d, *w); O[i] += d; L[i] += N[i] * d; H[i] += N[i] * d

    def bake(s):
        """Openness per corner: share of the sky a corner sees; the ground gives back a third of it."""
        if s.baked is not None: return s.baked
        s.settle()
        V, F = [], []
        for P, col, glow, art, uv in s.f:
            if art is None or not glow: b = len(V); V += [Vector(p) for p in P]; F.append(tuple(range(b, b + len(P))))
        tree = BVHTree.FromPolygons(V, F); out = []; cache = {}
        for P, col, glow, art, uv in s.f:
            n = np.zeros(3)
            for k in range(1, len(P) - 1): n += np.cross(P[k] - P[0], P[k + 1] - P[0])
            n /= max(np.linalg.norm(n), 1e-12); ao = np.ones(len(P))
            if not glow:
                ref = np.array([0, 0, 1.]) if abs(n[2]) < .9 else np.array([1., 0, 0]); x = np.cross(ref, n); x /= max(np.linalg.norm(x), 1e-9); y = np.cross(n, x); D = RAYS @ np.stack([x, y, n]); ce = P.mean(0)
                for k, p in enumerate(P):
                    key = (tuple(np.round(p, 3)), tuple(np.round(n, 1)))
                    if key not in cache:
                        o = Vector(p + (ce - p) * .06 + n * .012); a = 0.
                        for d in D:
                            h = tree.ray_cast(o, Vector(d), s.ao)
                            if h[0] is not None: a += .30 * h[3] / s.ao
                            elif s.floor and d[2] < 0: a += .42 * min(1., .35 + (-o[2] / d[2]) / 2.)
                            else: a += 1.
                        cache[key] = a / len(D)
                    ao[k] = cache[key]
            out.append((P, n, col, glow, art, uv, ao))
        s.baked = out; return out
    def tris(s): return sum(len(P) - 2 for P, *_ in s.f)

FLATM, SHM = 'M_PadFlat', 'M_PadShadow'
def stamp(o, pos, yaw, light, tint=None, k=1., shadow=1., base=None):
    """Put an Obj into the scene. pos in scene axes (pit frame u, v, w, or Blender world); yaw turns its forward axis from +y towards +x; light(n) -> rgb per unit albedo for scene normals."""
    c, q = math.cos(yaw), math.sin(yaw); M = np.array([[c, q, 0], [-q, c, 0], [0, 0, 1.]]); pos = np.asarray(pos, float); flat, sheets = [[], [], [], 0], {}
    for P, n, col, glow, a, uv, ao in o.bake():
        C = np.repeat(col[None], len(P), 0) if glow else col * ao[:, None] * light(M @ n)
        if tint is not None and not glow and a is None and tuple(col) == TINT: C = C / np.array(TINT) * np.asarray(tint, float)
        b = flat if a is None else sheets.setdefault(kit.PIC[a][0], [[], [], [], [], 0]); Q = (P * k) @ M.T + pos; T = [[0, i, i + 1] for i in range(1, len(P) - 1)]; b[0].append(Q); b[1].append(np.array(T) + b[-1]); b[2].append(C); b[-1] += len(P)
        if a is not None: b[3].append(uv)
    if flat[0]: kit.add(FLATM, np.concatenate(flat[0]), np.concatenate(flat[1]), None, np.concatenate(flat[2]))
    for ARTM, art in sheets.items(): kit.add(ARTM, np.concatenate(art[0]), np.concatenate(art[1]), np.concatenate(art[3]), np.concatenate(art[2]))
    if shadow:
        for x0, x1, y0, y1, a in o.foot:
            m = .30; x0, x1, y0, y1 = x0 - m, x1 + m, y0 - m, y1 + m; w = np.array([[x0, y0, 0], [x1, y0, 0], [x1, y1, 0], [x0, y1, 0]]) * k; ix = min(.5, m / (x1 - x0) * 1.9); iy = min(.5, m / (y1 - y0) * 1.9)
            xs, ys, gu = [x0, x0 + ix * (x1 - x0), x1 - ix * (x1 - x0), x1], [y0, y0 + iy * (y1 - y0), y1 - iy * (y1 - y0), y1], [0, .48, .52, 1]   # nine patches: soft rim of fixed width
            V = np.array([[x, y, 0] for y in ys for x in xs]) * k; U = np.array([[a_, b_] for b_ in gu for a_ in gu]); T = [t for j in range(3) for i in range(3) for t in ([j * 4 + i, j * 4 + i + 1, j * 4 + i + 5], [j * 4 + i, j * 4 + i + 5, j * 4 + i + 4])]
            kit.add(SHM, V @ M.T + pos + (0, 0, .012 if base is None else base), T, U, np.full((16, 3), a * shadow))
TINT = (.111, .222, .333)   # albedo that stands for 'the colour given when stamping'
