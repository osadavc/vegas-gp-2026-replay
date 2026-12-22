"""Nose + survival cell, sidepods + engine cover, airbox, fin, floor, boards, tail. All functions: fn(spec) -> [Patch]."""
import numpy as np
from .geom import *


# ------------------------------------------------------------------ nose + survival cell
def chassis_half(c, X, m=(5, 9, 9, 7), n=9):
    """Half sections of the survival cell/nose at stations X, from the keel centre up to the top centre. Returns (len(X), k, 3) and the
    column index where the flat top begins."""
    X = A(X); g = lambda k: prof(c[k], X)
    zt, zb, w, wt, wb, wa, rt, rw, rb, cr = [g(k) for k in ('top', 'bottom', 'half_width', 'top_width', 'bottom_width', 'waist', 'r_top', 'r_waist', 'r_bottom', 'crown')]
    tip, L, p = c['tip']['x'], c['tip']['round'], c['tip'].get('p', 2.3)
    q = np.clip((tip + L - X) / L, 0, 1); s = np.maximum(1 - q**p, 0) ** (1/p); s = np.maximum(s, 1e-3)
    zc = zb + (zt - zb) * .46; rows = []; h = n//2
    for i in range(len(X)):
        k = s[i]; zt_, zb_ = zc[i] + (zt[i]-zc[i])*k, zc[i] + (zb[i]-zc[i])*k; H = zt_ - zb_
        poly = [(0, zb_), (wb[i]*k, zb_ + .02*H), (w[i]*k, zb_ + wa[i]*H), (wt[i]*k, zt_ - cr[i]*k), (0, zt_)]
        poly += [(-y, z) for y, z in poly[3:0:-1]]; r = [2*wb[i], rb[i], rw[i], rt[i], 3*wt[i]]; r = A(r + r[3:0:-1])*max(k, .05)
        half = rounded(poly, r, n, closed=True)[h:4*n + h + 1]                  # keel centre .. top centre
        out = [half[:n-h]]; j = n - h
        for a in range(4):                                                     # fill the straight parts with a fixed number of samples
            t = np.linspace(0, 1, m[a] + 2)[1:-1, None]; out.append(half[j-1]*(1-t) + half[j]*t)
            e = j + (n if a < 3 else h + 1); out.append(half[j:e]); j = e
        rows.append(np.vstack(out))
    S = np.stack(rows); top = S.shape[1] - (h + 1) - m[3] - 1
    return np.concatenate([np.broadcast_to(X[:, None, None], S.shape[:2] + (1,)), S], -1), top


def opening_hw(o, X):
    X = A(X); hw = prof(o['half_width'], X); L = o['round']; p = o.get('p', 2.4)
    q = np.clip((o['x0'] + L - X) / L, 0, 1); return np.where(X <= o['x0'], 0, hw * np.maximum(1 - q**p, 0) ** (1/p))


def chassis_stations(c, step=22):
    tip, L, o = c['tip']['x'], c['tip']['round'], c['opening']; a = np.linspace(0, np.pi/2, 22)
    X = np.concatenate([tip + L*(1-np.cos(a)), np.arange(tip + L, c['x_end'], step), [c['x_end']], o['x0'] + o['round']*(1-np.cos(a))**1.35, [o['x1']]])
    X = np.unique(np.round(X, 2)); keep = [X[0]]
    for x in X[1:]:
        if x - keep[-1] > .4 or x in (o['x0'], o['x1']): keep.append(x)
    return A([x for x in keep if x >= c['x_end'] or c['x_end'] - x >= 8 or x in (o['x0'], o['x1'])])       # no sliver row at the rear end


def chassis(spec):
    c = spec['chassis']; o = c['opening']; X = chassis_stations(c); H, top = chassis_half(c, X)
    hw = opening_hw(o, X); hw[X > o['x1']] = 0; open_ = (X >= o['x0']) & (X <= o['x1']); D = H.copy()
    for i in np.where(open_)[0]:                                               # squeeze the flat top so that it ends on the opening edge
        y = H[i, top:, 1]; ya = y[0]; yn = hw[i] + y * (ya - hw[i]) / ya; k = np.argsort(y)
        D[i, top:, 2] = np.interp(yn, y[k], H[i, top:, 2][k]); D[i, top:, 1] = yn
    N = grid_normals(D); N *= np.sign((D[..., 1] * N[..., 1]).sum())
    N[~open_, -1, 1] = 0; N[:, 0, 1] = 0; N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
    P = np.concatenate([D, D[:, ::-1]*[1, -1, 1]], 1); NN = np.concatenate([N, N[:, ::-1]*[1, -1, 1]], 1)
    nv = D.shape[1]; skip = np.zeros((len(X)-1, 2*nv-1), bool); skip[:, nv-1] = True
    r0, r1 = np.where(open_)[0][[0, -1]]
    hull = Patch('chassis', P, 'M_Livery', N=NN, skip=skip, keep_u=(r0, r1), keep_v=(top, nv-1, nv, 2*nv-1-top), part='chassis', tol=.8)
    # rolled lip and liner of the cockpit opening: one strip from the rear left corner around the front to the rear right corner
    E = np.vstack([D[r0:r1+1, -1][::-1], (D[r0:r1+1, -1]*[1, -1, 1])[1:]]); T = np.gradient(E, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    T = smooth1(T, 1.5); ins = np.cross(T, [0, 0, 1.]); ins /= np.linalg.norm(ins, axis=1, keepdims=True); mid = A([(o['x0']+o['x1'])/2 + 100, 0, 0])
    ins *= np.sign(((mid - E)*ins)[:, :2].sum(1, keepdims=True)); r = o['lip']; up = A([0, 0, 1])
    L = np.stack([E + ins*np.sin(a)*r - up*(1-np.cos(a))*r for a in np.linspace(0, np.pi/2, 5)])
    lin = [L[-1]] + [L[-1] - up*o['liner']*k - ins*k*14*(k > .3) for k in (.08, .4, 1)]
    return [hull, Patch('cockpit_lip', L, 'M_Livery', part='chassis', out=[mid[0], 0, 400], tol=.8),
            Patch('cockpit_liner', np.stack(lin), 'M_CarbonMatte', out='in', tol=1.5)]


def chassis_skin(c, x, frac, inset=4.):
    """Point on the survival cell side at a height share (0 bottom .. 1 top, one value or one per x), pulled `inset` mm under the skin.
    A share above the rim gives the point at the rim."""
    H, top = chassis_half(c, np.atleast_1d(x)); out = []
    for h, f in zip(H, np.broadcast_to(A(frac), (len(H),))):
        z = np.clip(h[0, 2] + f*(h[-1, 2]-h[0, 2]), h[0, 2], h[top, 2]); k = max(1, int(np.argmax(h[:, 2] >= z - 1e-6))); t = np.clip((z - h[k-1, 2]) / max(h[k, 2]-h[k-1, 2], 1e-6), 0, 1)
        q = h[k-1] + t*(h[k]-h[k-1]); d = h[min(k+1, len(h)-1)] - h[max(k-2, 0)]; n = A([0, d[2], -d[1]]); n /= max(np.linalg.norm(n), 1e-9)
        out.append(q - n*(np.sign(n[1]) or 1)*inset)
    return A(out)


# ------------------------------------------------------------------ sidepods + engine cover
def body_tracks(spec):
    """Character lines from floor to spine, with the upper ones laid on the survival cell skin ahead of the cockpit's rear.
    on_chassis gives each of these a height share of the chassis side, or a table of heights [[x, z], ...]. A line set to None is dropped."""
    b, c, xc = spec['body'], spec['chassis'], spec['xc']; T = {k: A(v) for k, v in b['tracks'].items() if v is not None}; names = list(T)
    if b.get('on_chassis'):
        on = {k: v for k, v in b['on_chassis'].items() if v is not None and k in T}; first = names.index(next(iter(on))); xs = np.linspace(T[names[first-1]][0, 0], xc + 60, 12); last = list(on)[-1]; H, _ = chassis_half(c, xs); z0, z1 = H[:, 0, 2], H[:, -1, 2]
        i = b['inlet']; lo, hi = prof(T[i['from']][:, [0, 2]], xs), prof(T[i['to']][:, [0, 2]], xs); floor = lo + .25*(hi-lo); hidden = 0   # a line that sinks to the lower lip would close the inlet mouth
        for k in names[first:]:
            f = on.get(k, on[last]); z = np.maximum(prof(f, xs) if np.ndim(f) == 2 else z0 + f*(z1-z0), floor); q = chassis_skin(c, xs, (z-z0)/(z1-z0))
            if k not in on: n = max(0, hidden-1); q[:, 1] -= 26 + 12*n; q[:, 2] -= 14 + 6*n; hidden += 1      # lines above the shoulder hide between skin and opening; extra ones kept apart
            T[k] = np.vstack([q, T[k][T[k][:, 0] > xs[-1] + 5]])
    return T


def body(spec):
    b = spec['body']; T = body_tracks(spec); names = list(T); x0 = min(t[0, 0] for t in T.values()); x1 = max(t[-1, 0] for t in T.values())
    X = np.concatenate([np.linspace(x0, x0+400, 40), np.linspace(x0+400, x1, 130)[1:]])
    H = loft([T[k] for k in names], nv=132, stations=X, smooth=b.get('smooth', 2.5)); H = smooth1(H, 1.0, axis=1)
    H[:, -1, 1] = 0; F = full_section(H); nv = H.shape[1]; skip = np.zeros((len(X)-1, F.shape[1]-1), bool); cut = 0
    if b.get('on_chassis'):                                                    # the lines above the shoulder would cross the cockpit opening: leave them out ahead of its rear edge
        k = [q for q, v in b['on_chassis'].items() if v is not None and q in T][-1]; j = int(np.argmin(np.linalg.norm(H[0] - T[k][0], axis=1))); cut = int(np.searchsorted(X, spec['chassis']['opening']['x1'] + 30)); skip[:cut, j:F.shape[1]-1-j] = True
    out = [Patch('body', F, 'M_Livery', part='body', out=[2300, 0, 300], tol=.8, skip=skip if cut else None, keep_u=(cut,) if cut else (), keep_v=(nv-1, j, F.shape[1]-1-j) if cut else (nv-1,))]
    # inlet lips: part of the front border between two tracks, rolled inwards into a dark duct
    i = b['inlet']; at = lambda n: int(np.argmin(np.linalg.norm(H[0] - T[n][0], axis=1))); a, e = at(i['from']), at(i['to']); G = H[:, a:e+1]
    sgn = -1 if _inward(H) else 1; L = rolled_edge(G, 'u0', i['lip'], 0, n=7, inset=sgn); c0 = L[-1].mean(0); D = [L[-1]]
    lip = Patch('inlet_lip_L', L, i.get('mat', 'M_Livery'), part='body', out=[x0 + 500, 330, 470], tol=.7)
    for k in (.15, .5, 1.): D.append(L[-1]*[1, 0, 0] + A([i['depth']*k, 0, 0]) + (c0 + (L[-1]-c0)*(1-.22*k))*[0, 1, 1] + A([0, 0, -10*k]))
    duct = Patch('inlet_duct_L', np.stack(D), 'M_Duct', out='in', tol=2., lod=1)
    rad = Patch('inlet_core_L', ruled(D[-1], np.repeat(D[-1].mean(0)[None], len(D[-1]), 0), 3), 'M_Radiator', chart=40., out=[4000, 330, 450], tol=3., lod=1); rad.out = [x0 + 9000, 330, 450]
    for p in (lip, duct, rad): out += [p, p.mirror()]
    t = rolled_edge(H, 'u1', b.get('tail_lip', 5), 160, n=4, inset=sgn); tl = Patch('tail_lip_L', t, 'M_CarbonMatte', tol=1.5, double=True)
    return out + [tl, tl.mirror()]


def _inward(H):
    """True when grid_normals of H points into the car."""
    N = grid_normals(H); return (N[..., 1]*H[..., 1]).sum() < 0


def airbox(spec):
    a = spec['airbox']; S = A(a['stations']); X = np.linspace(S[0, 0], S[-1, 0], 40); q = pchip(S[:, 0], S[:, 1:], X); rows = []
    for x, (zt, zb, wt, wb) in zip(X, q):
        h = zt - zb; p = rounded([(0, zb), (wb, zb+2), (wt, zb+h*.62), (wt*.74, zt-3), (0, zt)], [0, min(40, h*.3), h*.42, h*.34, 0], 9)
        half = resample(p, 40); sh = a['rake'] * ((half[:, 1]-zb)/h - .5) * 2 * np.clip(1-(x-X[0])/220, 0, 1)
        rows.append(np.column_stack([x - sh, half]))
    F = full_section(np.stack(rows)); c = F[0].mean(0); N = grid_normals(F); sgn = 1 if ((F[:3]-c)*N[:3]).sum() > 0 else -1
    out = [Patch('airbox', F, 'M_Livery', part='airbox', out=[X.mean(), 0, S[:, 1:3].mean()], tol=.7)]
    L = rolled_edge(F, 'u0', a['lip'], 0, n=6, inset=sgn); out.append(Patch('airbox_lip', L, 'M_Livery', part='airbox', out=[X[0]+60, 0, c[2]], tol=.7)); D = [L[-1]]
    for k in (.2, .6, 1.): D.append(L[-1]*[1, 0, 0] + A([a['depth']*k, 0, 0]) + (c + (L[-1]-c)*(1-.3*k))*[0, 1, 1])
    D.append(np.repeat(D[-1].mean(0)[None], len(D[-1]), 0)); out.append(Patch('airbox_duct', np.stack(D), 'M_Duct', out='in', tol=2, lod=1))
    if a.get('splitter'):
        z0, z1 = q[0, 1]+4, q[0, 0]-4; M = ruled([(X[0]+14, 0, z) for z in np.linspace(z0, z1, 6)], [(X[0]+200, 0, z) for z in np.linspace(z0, z1, 6)], 4)
        out.append(Patch('airbox_splitter', plate(M, 7), 'M_CarbonMatte', lod=1))
    for j, l in enumerate(a.get('legs', [])):                                   # roll hoop legs
        w, t = a['leg_size']; p = Patch(f'hoop_leg{j}_L', sweep(resample(A(l), 8), superellipse(w/2, t/2, 2, 14), up=(0, 1, 0)), 'M_CarbonMatte', lod=1); out += [p, p.mirror()]
    return out


def fin(spec):
    f = spec['fin']
    if not f: return []
    n = 48; t, b = A(f['top']), A(f['bottom']); xt = np.linspace(t[0, 0], t[-1, 0], n); xb = np.linspace(b[0, 0], b[-1, 0], n)
    M = ruled(np.column_stack([xb, 0*xb, prof(b, xb)]), np.column_stack([xt, 0*xt, prof(t, xt)]), 14)
    th = np.full(M.shape[:2], float(f['thick'])); th *= np.linspace(1.25, .8, 14)[None]; th[-10:] *= np.linspace(1, .45, 10)[:, None]
    return [Patch('fin', plate(M, th), 'M_Livery', part='fin', tol=.7)]


# ------------------------------------------------------------------ floor
def ride(spec, x):
    a, b = spec['ride']; return a + (b-a)*A(x)/spec['wheelbase']


def both(out, *ps):
    for p in ps: out += [p, p.mirror()]
    return out


def floor(spec):
    f = spec['floor']; out = []; e = A(f['edge']); xcut = f['x_cut']; wb = spec['wheelbase']; carbon = dict(mat='M_Carbon', chart=32.)
    X = np.unique(np.concatenate([e[0, 0] + 160*(1-np.cos(np.linspace(0, np.pi/2, 12))), np.linspace(e[0, 0], xcut, 70)]))
    Y = prof(e, X); zt = prof(f['top'], X); ze = prof(f['edge_z'], X); rh = ride(spec, X); t = np.linspace(0, 1, 26); rows = []
    for x, y, a, z1, r in zip(X, Y, zt, ze, rh):                                # top from the centre out, curled edge, underside back
        q = np.clip((t-.55)/.45, 0, 1); top = a + (z1-a)*(3*q*q-2*q**3) + f['edge_curl']*np.clip((t-.93)/.07, 0, 1)**2*np.clip((x-1300)/300, 0, 1)
        yy = t*y; zb = np.minimum(r + np.clip((yy-250)/125, 0, 1)*8 + 6*np.clip((t-.9)/.1, 0, 1)**2, top-7)
        ee = np.linspace(np.pi/2, -np.pi/2, 7)[1:-1]; h = (top[-1]-zb[-1])/2; mid = (top[-1]+zb[-1])/2
        rows.append(np.column_stack([np.full(len(t)*2+5, x), np.concatenate([yy, y + np.cos(ee)*h, yy[::-1]]), np.concatenate([top, mid + np.sin(ee)*h, zb[::-1]])]))
    G = np.stack(rows); both(out, Patch('floor_L', G, tol=.8, out=[2000, 350, 70], **carbon), Patch('floor_front_L', ruled(G[0], np.repeat(G[0].mean(0)[None], G.shape[1], 0), 2), 'M_CarbonMatte', tol=2, lod=1, double=True))
    # rear part, over the diffuser and between the wheels
    X = np.linspace(xcut-4, f['x_end'], 46); w0 = prof(e, [xcut])[0]; wr0 = f['rear_half_width']; W = wr0 + (w0-wr0)*np.exp(-np.clip(X-xcut, 0, None)/34.); zt = prof(f['top'], X)
    M = np.stack([np.column_stack([np.full(24, x), np.linspace(0, w, 24), np.full(24, z)]) for x, w, z in zip(X, W, zt)]); both(out, Patch('floor_rear_L', plate(M, 9), tol=.8, **carbon))
    # diffuser: roof, side walls and fences
    X = np.linspace(f['kick'], f['x_end'], 40); zk = ride(spec, f['kick']); zr = zk + (f['exit_z']-zk)*np.linspace(0, 1, 40)**1.35; wr = np.interp(X, [f['kick'], xcut, f['x_end']], [300, 338, wr0-8]); rh = ride(spec, X)
    roof = np.stack([np.column_stack([np.full(18, x), np.linspace(0, w, 18), z - 14*np.linspace(0, 1, 18)**6]) for x, w, z in zip(X, wr, zr)])
    both(out, Patch('diffuser_roof_L', roof, 'M_CarbonMatte', out=[3300, 0, 9000], tol=1.2, double=True))
    for j, y in enumerate([*f['fences'], None]):
        yy = wr if y is None else np.minimum(y * np.interp(X, [f['kick'], f['x_end']], [.8, 1.08]), wr-20)
        lo = rh + 6 + np.linspace(0, 1, 40)**2*(70 if y is None else 42); hi = np.maximum(zr-6, lo+1)
        both(out, Patch(f'diffuser_fence{j}_L', plate(ruled(np.column_stack([X, yy, lo]), np.column_stack([X, yy, hi]), 6), 6), tol=1.2, lod=1 if y else 2, **carbon))
    for j in range(f['corner_slots']):                                          # small vanes on the floor edge ahead of the rear tyre
        x0 = xcut - 300 + j*66; y = prof(e, [x0+40])[0]; z = prof(f['edge_z'], [x0])[0]
        a = crom([(x0, y-150, z+2), (x0+60, y-96, z+30), (x0+92, y-14, z+38)], 12); both(out, Patch(f'floor_vane{j}_L', plate(ruled(a + [26, 0, -34], a, 5), 4), lod=0, tol=.8, **carbon))
    # bib (T-tray) and plank
    b = f['bib']; X = np.linspace(b['x0'], b['x1'], 40); w = prof(b['half_width'], X) * np.minimum(1, np.sqrt(np.clip((X-b['x0']+2)/40, 0, 1))); r = ride(spec, X); zt = r + np.interp(X, [b['x0'], b['x0']+120, b['x1']], [12, 26, 52])
    S = np.stack([np.column_stack([np.full(16, x), np.r_[np.linspace(0, ww, 8), np.linspace(ww, 0, 8)], np.r_[np.full(8, z), np.full(8, rr)]]) for x, ww, z, rr in zip(X, w, zt, r)])
    both(out, Patch('bib_L', S, tol=1., out=[900, 60, 60], **carbon))
    X = np.linspace(430, wb-350, 60); w = np.interp(X, [430, 690, wb-1300, wb-350], [75, 125, 125, 50]); r = ride(spec, X)
    S = np.stack([np.column_stack([np.full(6, x), [-ww, -ww+6, 0, 0, ww-6, ww], [rr, rr-10, rr-10, rr-10, rr-10, rr]]) for x, ww, rr in zip(X, w, r)])
    out.append(Patch('plank', S, 'M_Plank', out=[1800, 0, 900], tol=1.5, lod=1)); return out


def boards(spec):
    b = spec['boards']; out = []
    if not b: return out
    pl = A(b['plan']); carbon = dict(mat='M_Carbon', chart=32.)
    for j, s in enumerate(b['slats']):                                          # slat outline: front low, rear low, rear high, front high
        s = A(s); X = np.linspace(s[0, 0], s[1, 0], 26); lo = np.interp(X, s[:2, 0], s[:2, 1]); hi = np.interp(X, s[[3, 2], 0], s[[3, 2], 1]); y = prof(pl, X)
        M = np.stack([np.column_stack([X, y - b['lean']*(1-k)*3 - 16*np.sin(k*np.pi), lo + (hi-lo)*k]) for k in np.linspace(0, 1, 9)], 1)
        both(out, Patch(f'board{j}_L', plate(M, b['thick']), 'M_Livery', part='board_L', tol=.8, lod=2 if j < 2 else 1))
    f = b['foot']; X = np.linspace(*f['x'], 30); y = prof(pl, np.clip(X, pl[0, 0], pl[-1, 0])); t = np.linspace(0, 1, 30); wd = f['width']*np.sin(np.pi*np.clip(t*1.1+.05, 0, 1))**.4
    M = np.stack([np.column_stack([X, y + 26*(1-t) - wd*k, f['z'] + 26*(2*k-.9)**2 + 22*np.clip(1-t*7, 0, 1)**2]) for k in np.linspace(0, 1, 10)], 1)
    both(out, Patch('board_foot_L', plate(M, 9), tol=.8, **carbon))
    for x in b['posts']: both(out, Patch(f'board_post{x}_L', rbox((44, 7, 250), 3) + [x, prof(pl, [x])[0]-9, 218], lod=0, **carbon))
    if b.get('brace'): both(out, Patch('board_brace_L', sweep(resample(A(b['brace']), 6), superellipse(9, 20, 2.2, 14), up=(1, 0, 0)), lod=1, **carbon))
    for j in range(b.get('vanes', 0)):                                          # leading-edge vanes under the sidepod front
        y = 330 + j*62; M = np.stack([crom([(1050 - j*4, y+22, z), (1120, y+4, z), (1215, y-6, z)], 12) for z in np.linspace(60, 150-j*8, 5)], 1); both(out, Patch(f'le_vane{j}_L', plate(M, 6), lod=0, **carbon))
    return out


# ------------------------------------------------------------------ tail: crash structure and exhaust
def tail(spec):
    t, wb = spec['tail'], spec['wheelbase']; S = A(t['box']); X = np.linspace(S[0, 0], S[-1, 0], 40); q = pchip(S[:, 0], S[:, 1:], X)
    G = np.stack([np.column_stack([np.full(41, wb + x), resample(rbox2(2*w, b-a, 22), 41) + [0, (a+b)/2]]) for x, (w, a, b) in zip(X, q)])
    G = np.concatenate([G, np.repeat(G[-1].mean(0)[None, None], G.shape[1], 1)]); out = [Patch('crash_structure', G, 'M_Carbon', chart=32., part='tail', tol=1.)]
    e = t['exhaust']; x0, x1, r, z = wb+e['x0'], wb+e['x1'], e['r'], e['z']; k = np.linspace(0, 1, 14)
    pr = np.vstack([np.column_stack([x0 + (x1-x0)*k, np.full(14, r+2.5)]), [[x1+1, r+1.2]], np.column_stack([x1 - (x1-x0)*k, np.full(14, r)]), [[x0, 0]]])
    out.append(Patch('exhaust', revolve(pr, 41, axis='x') + [0, 0, z], 'M_Exhaust', chart='unit', cu=True, tol=.8, double=True)); return out
