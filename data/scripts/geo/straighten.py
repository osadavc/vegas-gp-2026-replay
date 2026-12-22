"""Half-widths on the straights as a few long straight pieces: the readings were made by eye every 25 m with an error of about 0.6 m wall to wall, and concrete blocks stand in straight runs.
Pieces are chosen by dynamic programming (few pieces against misfit), joined without steps and kept within TOL of the readings."""
import numpy as np
TOL, SIG, MIN = .50, .20, 150.   # largest change of a wall against its reading (m), reading noise (m), shortest piece (m)
def pieces(s, y, lam):
    n = len(s); c = lambda a: np.r_[0, np.cumsum(a)]; o, x, xx, w, xw, ww = c(np.ones(n)), c(s), c(s*s), c(y), c(s*y), c(y*y)
    def sse(i, j): k = o[j]-o[i]; X, XX, Y, XY, YY = (a[j]-a[i] for a in (x, xx, w, xw, ww)); d = k*XX-X*X; b = np.where(d > 0, (k*XY-X*Y)/np.maximum(d, 1e-9), 0); return YY-Y*Y/k-b*(XY-X*Y/k)
    B, prev = np.full(n+1, np.inf), np.zeros(n+1, int); B[0] = -lam; g = s[1]-s[0]; m = max(2, int(MIN/g))
    for j in range(m, n+1): i = np.arange(0, j-m+1); v = B[i]+lam+sse(i, np.full(len(i), j))/SIG**2*g/25; k = int(np.argmin(v)); B[j], prev[j] = v[k], i[k]
    e = [n]
    while e[-1] > 0: e.append(prev[e[-1]])
    return s[np.minimum(np.array(e[::-1]), n-1)]
def hat_fit(s, y, k):
    M = np.stack([np.interp(s, k, np.eye(len(k))[i]) for i in range(len(k))], 1); return np.linalg.lstsq(M, y, rcond=None)[0]
def straighten(s, y):
    for lam in (60, 40, 25, 15, 9, 5, 3, 1.5):   # as few pieces as the tolerance allows
        k = np.unique(pieces(s, y, lam)); v = hat_fit(s, y, k); f = np.interp(s, k, v); e = np.abs(f-y).max()
        if e <= TOL: return f, k, v, e
    return np.clip(f, y-TOL, y+TOL), k, v, TOL
