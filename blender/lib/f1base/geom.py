"""Geometry core (numpy only). Everything is in the DESIGN FRAME, millimetres:
x rearward from the front axle, y LEFT of the centreline, z up from the ground.

A car is a list of `Patch` objects: regular grids of points (nu, nv, 3). Grids give clean topology, seam-free UV charts,
smooth normals taken from the dense surface, and LODs by dropping rows/columns within a tolerance.
"""
import numpy as np

A = lambda p: np.asarray(p, float)


# ------------------------------------------------------------------ curves
def pchip(x, y, xi):
    """Monotone cubic interpolation (no overshoot). y may be (n,) or (n,k). Flat extrapolation."""
    x, y, xi = A(x), A(y), np.atleast_1d(A(xi))
    one = y.ndim == 1
    if one: y = y[:, None]
    if len(x) == 1: r = np.repeat(y, len(xi), 0); return r[:, 0] if one else r
    h = np.diff(x); d = np.diff(y, axis=0) / h[:, None]
    m = np.zeros_like(y)
    if len(x) > 2:
        w1 = (2 * h[1:] + h[:-1])[:, None]; w2 = (h[1:] + 2 * h[:-1])[:, None]
        with np.errstate(divide='ignore', invalid='ignore'):
            mm = (w1 + w2) / (w1 / d[:-1] + w2 / d[1:])
        m[1:-1] = np.where(d[:-1] * d[1:] > 0, mm, 0)
        def end(h0, h1, d0, d1):
            e = ((2 * h0 + h1) * d0 - h0 * d1) / (h0 + h1)
            e = np.where(np.sign(e) != np.sign(d0), 0, e)
            return np.where((np.sign(d0) != np.sign(d1)) & (abs(e) > 3 * abs(d0)), 3 * d0, e)
        m[0] = end(h[0], h[1], d[0], d[1]); m[-1] = end(h[-1], h[-2], d[-1], d[-2])
    else: m[:] = d[0]
    i = np.clip(np.searchsorted(x, xi, 'right') - 1, 0, len(x) - 2)
    t = np.clip((xi - x[i]) / h[i], 0, 1)[:, None]; hh = h[i][:, None]
    r = (2*t**3 - 3*t**2 + 1) * y[i] + (t**3 - 2*t**2 + t) * hh * m[i] + (-2*t**3 + 3*t**2) * y[i+1] + (t**3 - t**2) * hh * m[i+1]
    return r[:, 0] if one else r


def prof(pts, xi):
    """Evaluate a profile given as [(x, v...), ...] at xi."""
    p = A(pts); r = pchip(p[:, 0], p[:, 1:], xi)
    return r[:, 0] if p.shape[1] == 2 else r


def arclen(P):
    return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])


def crom(P, n=64, closed=False, alpha=.5, even=True, tension=1.0):
    """Centripetal Catmull-Rom through the points: passes through every point, never loops. Resampled evenly by length."""
    P = A(P)
    if closed: Q = np.vstack([P[-1:], P, P[:2]])
    else: Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]])
    k = max(8, int(np.ceil(4 * n / max(1, len(Q) - 3)))) if even else n
    out = []
    for i in range(len(Q) - 3):
        p0, p1, p2, p3 = Q[i:i+4]
        d = [max(np.linalg.norm(b - a), 1e-6) ** alpha for a, b in ((p0, p1), (p1, p2), (p2, p3))]
        m1 = tension * d[1] * ((p1-p0)/d[0] - (p2-p0)/(d[0]+d[1]) + (p2-p1)/d[1])
        m2 = tension * d[1] * ((p2-p1)/d[1] - (p3-p1)/(d[1]+d[2]) + (p3-p2)/d[2])
        t = np.linspace(0, 1, k, endpoint=False)[:, None]
        out.append((2*t**3-3*t**2+1)*p1 + (t**3-2*t**2+t)*m1 + (-2*t**3+3*t**2)*p2 + (t**3-t**2)*m2)
    C = np.vstack(out + [P[:1] if closed else P[-1:]])
    return resample(C, n + 1 if closed else n)[:n] if even else C


def resample(P, n=None, at=None):
    """Resample a polyline evenly by length (n points) or at given fractions 0..1."""
    P = A(P); s = arclen(P); s = s / max(s[-1], 1e-9)
    t = np.linspace(0, 1, n) if at is None else A(at)
    return np.stack([np.interp(t, s, P[:, k]) for k in range(P.shape[1])], 1)


def rounded(P, r, n=6, closed=False):
    """Polyline with filleted corners. r: one radius or one per point (0 keeps it sharp)."""
    P = A(P); m = len(P); r = np.broadcast_to(A(r), (m,)); out = []
    for i in range(m):
        if not closed and i in (0, m - 1) or r[i] <= 0: out.append(P[i:i+1]); continue
        a, b, c = P[i-1], P[i], P[(i+1) % m]
        u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        if lu < 1e-6 or lv < 1e-6: out.append(P[i:i+1]); continue
        u, v = u/lu, v/lv; ang = np.arccos(np.clip(u @ v, -1, 1))
        if ang > np.pi - 1e-3: out.append(P[i:i+1]); continue
        t = min(r[i] / np.tan(ang/2), lu * .49, lv * .49)
        k = np.linspace(0, 1, n)[:, None]; p, q = b + u*t, b + v*t
        w = np.sin(ang/2)  # rational quadratic = true arc
        out.append(((1-k)**2*p + 2*w*k*(1-k)*b + k**2*q) / ((1-k)**2 + 2*w*k*(1-k) + k**2))
    return np.vstack(out)


def smooth1(P, sigma, axis=0, keep=True):
    """Gaussian smoothing along one grid axis, in samples; end rows stay put."""
    if sigma <= 0: return P
    r = int(np.ceil(3 * sigma)); k = np.exp(-.5 * (np.arange(-r, r+1) / sigma) ** 2); k /= k.sum()
    Q = np.moveaxis(P, axis, 0); n = len(Q)
    if n < 4: return P
    a = 2*Q[:1] - Q[1:min(r, n-1)+1][::-1]; b = 2*Q[-1:] - Q[max(0, n-1-r):-1][::-1]
    if len(a) < r: a = np.concatenate([np.repeat(a[:1], r-len(a), 0), a]); b = np.concatenate([b, np.repeat(b[-1:], r-len(b), 0)])
    E = np.concatenate([a, Q, b]); R = sum(w * E[i:i+n] for i, w in enumerate(k))
    if keep: R[0], R[-1] = Q[0], Q[-1]
    return np.moveaxis(R, 0, axis)


# ------------------------------------------------------------------ patches
class Patch:
    """One grid surface.
    P (nu,nv,3) mm. mat: material name. node: glTF node it belongs to. chart: 'livery' = gets a chart in the car's atlas,
    a number = tiling texture with that many mm per repeat, 'unit' = 0..1 over the patch, or an explicit (nu,nv,2) array.
    lod: highest LOD index that still contains the patch. tol: detail multiplier (smaller keeps more). part: livery part tag.
    out: 'auto' (away from its own centre), 'in' (towards it: ducts), a point to face away from, or 'keep'. skip: (nu-1,nv-1) mask of faces to leave out."""
    def __init__(s, name, P, mat='M_Carbon', node='body', chart=None, lod=2, tol=1., part=None, out='auto', cu=False, cv=False,
                 skip=None, maxstep=140., keep_u=(), keep_v=(), flat=False, N=None, double=False, tint=None):
        s.name, s.P, s.mat, s.node, s.lod, s.tol, s.out = name, A(P), mat, node, lod, tol, out
        s.chart = chart if chart is not None else ('livery' if mat == 'M_Livery' else 32. if mat.startswith('M_Carbon') else 'unit')
        s.part = part or name; s.cu, s.cv, s.skip, s.maxstep, s.keep_u, s.keep_v, s.flat = cu, cv, skip, maxstep, tuple(keep_u), tuple(keep_v), flat
        s._N, s.double, s.tint, s.rect = N, double, tint, None

    def copy(s, **k):
        q = Patch.__new__(Patch); q.__dict__.update(s.__dict__); q.P = s.P.copy(); q._N = None if s._N is None else s._N.copy()
        for a, v in k.items(): setattr(q, a, v)
        return q

    def mirror(s, name=None):
        """The other side of the car (y -> -y). The column order is kept, so the chart is not flipped twice."""
        q = s.copy(name=name or swap_side(s.name), part=swap_side(s.part), node=swap_side(s.node)); q.P[..., 1] *= -1
        if q._N is not None: q._N[..., 1] *= -1
        if not isinstance(s.out, str): q.out = A(s.out) * [1, -1, 1]
        q.flip = not getattr(s, 'flip', False); return q

    def xf(s, M=None, t=(0, 0, 0)):
        """Rotate by a 3x3 matrix, then translate (mm)."""
        if M is not None: s.P = s.P @ A(M).T; s._N = None if s._N is None else s._N @ A(M).T
        s.P = s.P + A(t)
        if not isinstance(s.out, str): s.out = (A(s.out) @ A(M).T if M is not None else A(s.out)) + A(t)
        return s

    def normals(s):
        if s._N is not None: return s._N
        s._N = grid_normals(s.P, s.cu, s.cv); s._N = s._N * s.orient(s._N); return s._N

    def orient(s, N):
        """+1/-1 so that normals point outwards."""
        if s.out is None or isinstance(s.out, str) and s.out == 'keep': return -1. if getattr(s, 'flip', False) else 1.
        if isinstance(s.out, str) and s.out == 'in': return -1. if ((s.P - s.P.reshape(-1, 3).mean(0)) * N).sum() >= 0 else 1.
        if isinstance(s.out, str): c = s.P.reshape(-1, 3).mean(0)
        else: c = A(s.out)
        return 1. if ((s.P - c) * N).sum() >= 0 else -1.


def swap_side(n):
    if not isinstance(n, str): return n
    for a, b in (('_L', '_R'), ('_FL', '_FR'), ('_RL', '_RR'), ('_l', '_r')):
        if n.endswith(a): return n[:-len(a)] + b
        if n.endswith(b): return n[:-len(b)] + a
    return n + '_R' if not n.startswith(('body', 'halo', 'cockpit', 'driver', 'steering', 'fw_', 'rw_')) else n


def end_diff(a, b, c):
    """Direction of the surface at end row a, with b and c the next two rows. Rows may be unevenly spaced: the plain three-point formula
    points BACKWARDS when a-b is much shorter than b-c, so very uneven ends use a simple difference instead."""
    h = np.linalg.norm(b-a, axis=-1).mean(); k = np.linalg.norm(c-b, axis=-1).mean()
    if h < .5*k: return c - a
    if h > 2*k: return b - a
    return ((h+k)**2*(b-a) - h*h*(c-a)) / (k*(h+k))


def grid_normals(P, cu=False, cv=False):
    def diff(P, ax, closed):
        Q = np.moveaxis(P, ax, 0); D = np.empty_like(Q)
        if closed and len(Q) > 3:                          # first and last rows are the same points
            D[1:-1] = Q[2:] - Q[:-2]; D[0] = D[-1] = Q[1] - Q[-2]
        else:
            D[1:-1] = Q[2:] - Q[:-2]
            if len(Q) > 2: D[0] = end_diff(Q[0], Q[1], Q[2]); D[-1] = -end_diff(Q[-1], Q[-2], Q[-3])
            else: D[0] = D[-1] = Q[1] - Q[0]
        return np.moveaxis(D, 0, ax)
    N = np.cross(diff(P, 0, cu), diff(P, 1, cv)); L = np.linalg.norm(N, axis=-1, keepdims=True)
    bad = L[..., 0] < 1e-6 * max(L.max(), 1e-12); N = N / np.maximum(L, 1e-12)
    for _ in range(12):                                    # poles and collapsed edges borrow a neighbour's normal
        if not bad.any(): break
        S = np.zeros_like(N); W = np.zeros(bad.shape)
        for ax in (0, 1):
            for d in (1, -1):
                g = np.roll(~bad, d, ax); m = np.roll(N, d, ax)
                e = np.zeros(bad.shape, bool); idx = [slice(None)]*2; idx[ax] = 0 if d == 1 else -1; e[tuple(idx)] = True
                g = g & ~e; S += m * g[..., None]; W += g
        f = bad & (W > 0); N[f] = S[f] / np.maximum(np.linalg.norm(S[f], axis=-1, keepdims=True), 1e-9); bad = bad & ~f
    return N


def pick_rows(P, tol, keep=(), maxstep=140.):
    """Greedy choice of rows so that straight segments between them stay within tol (mm) of the dense surface."""
    n = len(P); keep = sorted({0, n-1, *[k % n for k in keep]}); out = [0]; a = 0
    seg = np.linalg.norm(np.diff(P, axis=0), axis=-1).max(axis=1); s = np.concatenate([[0], np.cumsum(seg)])
    while a < n - 1:
        lim = next(k for k in keep if k > a); b = a + 1
        while b < lim and s[b+1] - s[a] <= maxstep:
            A0, B0 = P[a], P[b+1]; d = B0 - A0; L2 = (d*d).sum(-1)
            M = P[a+1:b+1] - A0; t = np.clip((M * d).sum(-1) / np.maximum(L2, 1e-9), 0, 1)
            if np.linalg.norm(M - t[..., None]*d, axis=-1).max() > tol: break
            b += 1
        out.append(b); a = b
    return np.array(out)


# ------------------------------------------------------------------ surface builders
def loft(tracks, nu=120, nv=64, start=None, blend=(450., 250.), stations=None, smooth=3., closed=False, tension=1.):
    """Surface through longitudinal CHARACTER LINES. tracks: ordered list of [(x, y, z), ...], each with increasing x; they may start and
    end at different x (a swept sidepod lip, a raked tail). Rows skew from each track's own start to common x over `blend[0]` mm.
    Across, a centripetal Catmull-Rom passes through every track, so measured points are hit exactly (before `smooth`)."""
    T = [A(t) for t in tracks]; x0 = min(t[0, 0] for t in T); x1 = max(t[-1, 0] for t in T)
    X = np.linspace(x0, x1, nu) if stations is None else A(stations); nu = len(X); L0, L1 = blend
    ctl = np.empty((nu, len(T), 3))
    for j, t in enumerate(T):
        a, b = t[0, 0], t[-1, 0]; x = X.copy()
        f = X < x0 + L0; g = X > x1 - L1
        if a > x0: x[f] = a + (X[f] - x0) * (x0 + L0 - a) / L0
        if b < x1: x[g] = b - (x1 - X[g]) * (b - (x1 - L1)) / L1
        ctl[:, j, 0] = x; ctl[:, j, 1:] = pchip(t[:, 0], t[:, 1:], x)
    if smooth: ctl[..., 1:] = smooth1(ctl[..., 1:], smooth)
    return np.stack([crom(c, nv, closed=closed, tension=tension) for c in ctl])


def full_section(P):
    """Mirror a half surface whose LAST column lies on the centreline; returns the whole width without a seam."""
    Q = P[:, ::-1].copy(); Q[..., 1] *= -1; return np.concatenate([P, Q[:, 1:]], 1)


def revolve(profile, n=64, axis='y', arc=(0, 2*np.pi)):
    """profile: [(axial, radius), ...] about the y axis (wheels) or x axis. Rows go around, columns follow the profile."""
    p = A(profile); th = np.linspace(*arc, n)[:, None]; a, r = p[:, 0][None], p[:, 1][None]
    c, s = np.cos(th) * r, np.sin(th) * r; a = np.broadcast_to(a, c.shape)
    return np.stack([s, a, c], -1) if axis == 'y' else np.stack([a, s, c], -1)


def frames(C, up=(0, 0, 1)):
    """Tangent, side and up vectors along a curve, kept as upright as possible."""
    C = A(C); T = np.gradient(C, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    U = np.empty_like(T); u = A(up); last = None
    for i, t in enumerate(T):
        v = u - (u @ t) * t
        if np.linalg.norm(v) < .15: v = last if last is not None else np.cross(t, [1, 0, 0]) if abs(t[0]) < .9 else np.cross(t, [0, 1, 0]); v = v - (v @ t) * t
        v = v / np.linalg.norm(v)
        U[i] = v; last = v
    return T, np.cross(U, T), U


def sweep(C, section, scale=None, twist=None, up=(0, 0, 1), closed=True, caps=False):
    """Sweep a 2D section [(side, up), ...] along curve C (n,3). scale: per point (n,) or (n,2). Returns (n, m, 3)."""
    C = A(C); S = A(section); T, R, U = frames(C, up); n = len(C)
    k = np.ones((n, 2)) if scale is None else np.broadcast_to(A(scale).reshape(n, -1), (n, 2))
    a = np.zeros(n) if twist is None else np.broadcast_to(A(twist), (n,))
    ca, sa = np.cos(a)[:, None], np.sin(a)[:, None]; X = S[None, :, 0] * k[:, :1]; Y = S[None, :, 1] * k[:, 1:]
    x, y = X*ca - Y*sa, X*sa + Y*ca
    P = C[:, None] + x[..., None]*R[:, None] + y[..., None]*U[:, None]
    if closed and np.linalg.norm(S[0]-S[-1]) > 1e-6: P = np.concatenate([P, P[:, :1]], 1)
    if caps: P = cap(P)
    return P


def cap(P, bulge=0.):
    """Close both ends of a swept tube with collapsed rows (flat caps, normals kept hard by a repeated ring)."""
    a, b = P[0].mean(0), P[-1].mean(0)
    return np.concatenate([np.repeat(a[None, None], P.shape[1], 1), P, np.repeat(b[None, None], P.shape[1], 1)])


def circle(r, n=16, rz=None):
    t = np.linspace(0, 2*np.pi, n + 1); return np.stack([np.cos(t)*r, np.sin(t)*(rz or r)], 1)


def tube(pts, r, n=12, res=None, smooth_path=True, caps=True):
    """Round tube through points."""
    C = crom(pts, res or max(8, 6*len(pts))) if smooth_path and len(pts) > 2 else resample(A(pts), res or 2)
    return sweep(C, circle(1, n), scale=np.full(len(C), r) if np.isscalar(r) else np.interp(np.linspace(0, 1, len(C)), np.linspace(0, 1, len(r)), r), caps=caps)


def rbox2(w, h, r, n=4):
    """Rounded rectangle outline (closed), centred."""
    r = min(r, w/2*.999, h/2*.999)
    P = rounded([(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)], r, n, closed=True)
    return np.vstack([P, P[:1]])


def rbox(size, r=3., n=3, edge=None):
    """Rounded box centred at the origin, as one grid (rows along x). size = (lx, ly, lz)."""
    lx, ly, lz = size; e = min(edge if edge is not None else r, lx/2*.98, ly/2*.98, lz/2*.98); rows = []
    t = np.linspace(0, np.pi/2, n + 1)
    for a in t: rows.append((-lx/2 + e*(1-np.sin(a)), e*(1-np.cos(a))))
    for a in t[::-1]: rows.append((lx/2 - e*(1-np.sin(a)), e*(1-np.cos(a))))
    out = []; m = None
    for x, ins in rows:
        s = rbox2(ly - 2*ins, lz - 2*ins, max(r - ins, .2), n); out.append(np.column_stack([np.full(len(s), x), s]))
    P = np.stack(out); a = P[:1].mean(1, keepdims=True); b = P[-1:].mean(1, keepdims=True)
    return np.concatenate([np.repeat(a, P.shape[1], 1), P, np.repeat(b, P.shape[1], 1)])


def ruled(a, b, n=2):
    """Straight strips between two curves with the same number of points."""
    t = np.linspace(0, 1, n)[None, :, None]; return A(a)[:, None]*(1-t) + A(b)[:, None]*t


def plate(M, thick, n_edge=4, taper=None):
    """Thick panel from a mid-surface grid M: rounded edge all round, returned as one wrapped grid (front, edge, back).
    thick: mm, scalar or (nu,nv)."""
    M = A(M); N = grid_normals(M); th = np.broadcast_to(A(thick), M.shape[:2])[..., None] / 2
    if taper is not None: th = th * taper[..., None]
    F, B = M + N*th, M - N*th; du = np.gradient(M, axis=1); du /= np.maximum(np.linalg.norm(du, axis=-1, keepdims=True), 1e-9)
    a = np.linspace(np.pi/2, -np.pi/2, n_edge + 2)[1:-1]
    e1 = [M[:, -1] + (np.sin(t)*N[:, -1] + np.cos(t)*du[:, -1]) * th[:, -1] for t in a]
    e0 = [M[:, 0] + (-np.sin(t)*N[:, 0] - np.cos(t)*du[:, 0]) * th[:, 0] for t in a]
    G = np.concatenate([F, np.stack(e1, 1), B[:, ::-1], np.stack(e0, 1), F[:, :1]], 1)
    mid = np.concatenate([M, np.repeat(M[:, -1:], n_edge, 1), M[:, ::-1], np.repeat(M[:, :1], n_edge, 1), M[:, :1]], 1)
    dv = np.gradient(M, axis=0)[[0, -1]]; dv = dv / np.maximum(np.linalg.norm(dv, axis=-1, keepdims=True), 1e-9)
    dv = np.concatenate([dv, np.repeat(dv[:, -1:], n_edge, 1), dv[:, ::-1], np.repeat(dv[:, :1], n_edge, 1), dv[:, :1]], 1)
    T = np.concatenate([th, np.repeat(th[:, -1:], n_edge, 1), th[:, ::-1], np.repeat(th[:, :1], n_edge, 1), th[:, :1]], 1)
    b = np.linspace(0, np.pi/2, 4)[1:]
    top = [mid[0] + (G[0]-mid[0])*np.cos(t) - dv[0]*np.sin(t)*T[0] for t in b][::-1]
    bot = [mid[-1] + (G[-1]-mid[-1])*np.cos(t) + dv[1]*np.sin(t)*T[-1] for t in b]
    return np.concatenate([np.stack(top), G, np.stack(bot)])


def airfoil(n=28, t=.10, camber=.06, xc=.42, te=.004, le=1.0):
    """Closed aerofoil, chord 0..1 (x), wrapping trailing edge -> suction (lower) side -> leading edge -> top -> trailing edge.
    Positive camber bows downwards (a race-car wing makes downforce)."""
    b = np.linspace(0, np.pi, n); x = (1 - np.cos(b)) / 2
    yt = 5*t*(.2969*np.sqrt(x)*le - .1260*x - .3516*x**2 + .2843*x**3 - .1015*x**4) + te/2*x
    yc = np.where(x < xc, camber/xc**2*(2*xc*x - x*x), camber/(1-xc)**2*((1-2*xc) + 2*xc*x - x*x))
    lo = np.stack([x, -yc - yt], 1)[::-1]; hi = np.stack([x, -yc + yt], 1)
    return np.vstack([lo, hi[1:], lo[:1]])


def wing(stations, n=28, ns=48, t=.10, camber=.06, xc=.42, te=.004, smooth=2.):
    """Wing element. stations: [(y, x_le, z_le, chord, angle_deg[, t, camber]), ...] from one tip to the other or centre to tip.
    angle > 0 raises the trailing edge. Rows run along the span; interpolated smoothly between stations."""
    S = A(stations); y = resample(np.column_stack([S[:, 0], S[:, 2]*0]), ns)[:, 0]
    y = np.sort(np.unique(np.concatenate([y])))
    Q = pchip(S[:, 0], S[:, 1:], y)
    if smooth: Q = smooth1(Q, smooth)
    out = []
    for yi, q in zip(y, Q):
        f = airfoil(n, q[4] if len(q) > 4 else t, q[5] if len(q) > 5 else camber, xc, te); a = np.radians(q[3]); c, s = np.cos(a), np.sin(a)
        X, Z = f[:, 0]*q[2], f[:, 1]*q[2]
        out.append(np.stack([q[0] + X*c - Z*s, np.full(len(f), yi), q[1] + X*s + Z*c], 1))
    return np.stack(out)


def rolled_edge(P, side, r, depth=0., n=6, inset=0., back=None):
    """Rounded lip along one border of grid P, turning inwards. side: 'u0','u1','v0','v1'. inset: 1 when the normals of P point out of the body, -1 when they point into it. Returns a grid whose first row is the border.
    After the half-turn it continues `depth` mm back under the skin (or along the vector `back`)."""
    Q = {'u0': P, 'u1': P[::-1], 'v0': np.swapaxes(P, 0, 1), 'v1': np.swapaxes(P, 0, 1)[::-1]}[side]
    N = grid_normals(Q)[0]; T = Q[0] - Q[1]; T /= np.maximum(np.linalg.norm(T, axis=-1, keepdims=True), 1e-9)
    N = N - (N*T).sum(-1, keepdims=True)*T; N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
    N = N * (1. if inset >= 0 else -1.) * (1. if side in ('u0', 'v1') else -1.); rows = []      # u1 and v0 turn the grid over: keep `inset` relative to P's own normals
    for a in np.linspace(0, np.pi, n + 1): rows.append(Q[0] + T*np.sin(a)*r - N*(1-np.cos(a))*r)
    if depth:
        d = -T if back is None else np.broadcast_to(A(back)/np.linalg.norm(back), T.shape)
        for k in (.25, .6, 1.): rows.append(rows[n] + d*depth*k)
    return np.stack(rows)


def folds(P, skip=None, every=6, size=12., dx=25.):
    """Points (x, y, z) where a row crosses itself, seen from the front, with a loop larger than `size` mm: the surface folds over itself.
    Rows need not be flat (a swept lip): two parts more than `dx` mm apart in x pass each other and do not count."""
    out = []
    for i in range(0, len(P), every):
        q = P[i]; ok = np.ones(len(q)-1, bool) if skip is None else ~skip[min(i, len(skip)-1)]; q = q[q[:, 1] > -1] if (q[:, 1] < -1).any() else q
        if len(q) != len(P[i]): ok = ok[-(len(q)-1):] if P[i][-1, 1] > 1 else ok[:len(q)-1]
        a, d = q[:-1, 1:], np.diff(q[:, 1:], axis=0); n = len(a); j, k = np.triu_indices(n, 3); m = ok[j] & ok[k]; j, k = j[m], k[m]
        den = d[j, 0]*d[k, 1] - d[j, 1]*d[k, 0]; r = a[k]-a[j]; den = np.where(abs(den) < 1e-9, np.inf, den); t = (r[:, 0]*d[k, 1] - r[:, 1]*d[k, 0])/den; u = (r[:, 0]*d[j, 1] - r[:, 1]*d[j, 0])/den
        for g in np.where((t > 0) & (t < 1) & (u > 0) & (u < 1))[0]:
            loop = q[j[g]+1:k[g]+1, 1:]
            x0, x1 = q[j[g], 0] + t[g]*(q[j[g]+1, 0]-q[j[g], 0]), q[k[g], 0] + u[g]*(q[k[g]+1, 0]-q[k[g], 0])
            if np.ptp(loop, axis=0).min() > size and abs(x0-x1) < dx: out.append([float(x0), *map(float, a[j[g]] + t[g]*d[j[g]])]); break
    return out


# ------------------------------------------------------------------ transforms
def rot(axis, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a)
    return A({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis])


def superellipse(a, b, p=2.5, n=48, closed=True):
    t = np.linspace(0, 2*np.pi, n + 1 if closed else n); c, s = np.cos(t), np.sin(t)
    return np.stack([a*np.sign(c)*abs(c)**(2/p), b*np.sign(s)*abs(s)**(2/p)], 1)
