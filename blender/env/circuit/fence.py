"""Debris fence as built in Las Vegas: one galvanised H-post per 4 m concrete block, diamond mesh (83 x 143 mm) on the track side of the posts, thick cables every half metre,
a top that leans over the track, windows with yellow pads for marshals. Sizes scaled from tsn 230, 372, 435, 850 s (car wheelbase 3.4 m, wall 1.0 m) and the daylight walks:
posts 3.8-4.0 m apart, cables 0.5 m apart, bend 2.0 m above the wall, overhang 0.55 m. How far each mesh cell bellies out is random."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
HW, BEND, TOP = 1.0, 3.02, 3.40; POST, SHEET, CABLE, LEAN = .27, .165, .145, -.20   # heights; distances behind the wall face (LEAN: end of the overhang, over the track)
ROWS = np.array([1.06, 1.53, 2.02, 2.52, BEND]); SPAN = 4.0
PLACED = []   # every fence built, for the small parts in near.py
def grid_add(part, m, G, N, UV, col, sector, own=None):
    """Many small grids at once: G, N (n, i, j, 3), UV (n, i, j, 2), col (n, i, j)."""
    n, a, b = G.shape[:3]; k = np.arange(a-1)[:, None]*b+np.arange(b-1)[None]; k = k.ravel(); t = np.concatenate([np.stack([k, k+1, k+b+1], 1), np.stack([k, k+b+1, k+b], 1)]); p = G.reshape(n, -1, 3); q = N.reshape(n, -1, 3)
    f = np.cross(p[:, t[0, 1]]-p[:, t[0, 0]], p[:, t[0, 2]]-p[:, t[0, 0]]); bad = (f*q[:, t[0, 0]]).sum(1) < 0; T_ = np.where(bad[:, None, None], t[None, :, ::-1], t[None])+np.arange(n)[:, None, None]*a*b
    add(part, m, p.reshape(-1, 3), T_.reshape(-1, 3), UV.reshape(-1, 2), np.repeat(col.reshape(-1)[:, None], 3, 1) if own is None else np.stack([col.reshape(-1), own.reshape(-1), own.reshape(-1)], 1), q.reshape(-1, 3), sector)   # mesh: red = lamp light on this side, green = own shade
def tubes(part, m, Q, r, col, sector, sides=3, node=None):
    """Smooth round bars along paths Q (n, k, 3)."""
    n, k = Q.shape[:2]; t = np.gradient(Q, axis=1); t /= np.maximum(np.linalg.norm(t, axis=-1, keepdims=True), 1e-9); ref = np.where(np.abs(t[..., 1:2]) > .9, np.array([1., 0, 0]), np.array([0, 1., 0])); x = np.cross(t, ref); x /= np.linalg.norm(x, axis=-1, keepdims=True); y = np.cross(x, t); an = np.arange(sides)*2*np.pi/sides+np.pi/2
    N_ = np.stack([x*math.cos(q)+y*math.sin(q) for q in an], 2); V = Q[:, :, None]+N_*r; i = np.arange(k-1)[:, None]*sides+np.arange(sides)[None]; j = np.arange(k-1)[:, None]*sides+(np.arange(sides)[None]+1) % sides; i, j = i.ravel(), j.ravel(); tr = np.concatenate([np.stack([i, j, j+sides], 1), np.stack([i, j+sides, i+sides], 1)])
    v0 = V[0].reshape(-1, 3); nn = np.cross(v0[tr[0, 1]]-v0[tr[0, 0]], v0[tr[0, 2]]-v0[tr[0, 0]]); tr = tr if nn@N_[0].reshape(-1, 3)[tr[0, 0]] > 0 else tr[:, ::-1]
    T_ = tr[None]+np.arange(n)[:, None, None]*k*sides; c = np.broadcast_to(np.asarray(col, float).reshape(n, -1)[:, :1], (n, k*sides)).reshape(-1); add(part, m, V.reshape(-1, 3), T_.reshape(-1, 3), None, np.repeat(c[:, None], 3, 1), N_.reshape(-1, 3), sector, node)
def layout(ln, holes):
    """Bays along a wall: (start, end, lowest and highest point of the opening, pads). Whole blocks of about 4 m; a bay with an opening is split in three. holes: (a, half width, low, high, pads)."""
    a1 = ln.a[-1]; n = max(1, round((a1-.2)/SPAN)); e = np.linspace(.1, a1-.1, n+1); out = []
    for p, q in zip(e, e[1:]):
        w = [x for x in holes if p <= x[0] < q]
        if not w or q-p < 2.2: out.append((p, q, 0, 0, 0)); continue
        a, h, lo, hi, pad = w[0]; c = min(max(a, p+h+.15), q-h-.15); out += [(p, c-h, 0, 0, 0), (c-h, c+h, lo, hi, pad), (c+h, q, 0, 0, 0)]
    return np.array(out), e
def build(ln, sd, tint, seed, holes=(), part='walls'):
    """Whole fence on one wall line. tint(s, side) = how much lamp light the wall gets."""
    rng = np.random.default_rng(seed); B, posts = layout(ln, holes); up = np.array([0, 1., 0]); sat = lambda a: np.interp(a, ln.a, ln.s); mid = sat((B[:, 0]+B[:, 1])/2); age = rng.uniform(.86, 1., len(B)); cT = tint(mid, sd)*age; S_ = ((mid % L)//SECT).astype(int); nb = len(B)
    U = np.array([0, .5, 1.]); A_ = B[:, :1]+(B[:, 1]-B[:, 0])[:, None]*U[None]; wid = np.clip((B[:, 1]-B[:, 0])/SPAN, 0, 1); bow = 4*U*(1-U)
    sag = rng.uniform(.010, .045, (nb, len(ROWS)))*wid[:, None]; sag[:, -1] *= .5; push = rng.uniform(-.01, .045, (nb, len(ROWS)))*wid[:, None]; push[:, -1] *= .4
    hc = ROWS[None, :, None]-sag[:, :, None]*bow; oc = CABLE-push[:, :, None]*bow   # cable paths (bay, row, u)
    n_ = ln.at(A_, 1., 0)-ln.at(A_, 0., 0); al = np.stack([-n_[..., 2], 0*n_[..., 0], n_[..., 0]], -1)
    along = ln.at(A_[:, 2], 0., 0)-ln.at(A_[:, 0], 0., 0); al = al*np.where((along*al[:, 1]).sum(-1) < 0, -1., 1.)[:, None, None]
    for r in range(len(ROWS)-1):   # mesh cells
        ok = ~((B[:, 3] > ROWS[r]+.02) & (B[:, 2] < ROWS[r+1]-.02)); w = np.flatnonzero(ok); V_ = np.array([0, .5, 1.]); amp = np.where(rng.random(nb) < .75, 1, -.7)*(.004+.030*rng.random(nb)**2.2)*np.clip(.35+wid, 0, 1); shade = rng.uniform(.84, 1.06, nb); bu, bv = np.sin(np.pi*U), np.sin(np.pi*V_); du, dv = np.pi*np.cos(np.pi*U), np.pi*np.cos(np.pi*V_)
        H = hc[:, r, None]*(1-V_[None, :, None])+hc[:, r+1, None]*V_[None, :, None]; O = (oc[:, r, None]*(1-V_[None, :, None])+oc[:, r+1, None]*V_[None, :, None])+.02-amp[:, None, None]*bu[None, None]*bv[None, :, None]; A3 = np.broadcast_to(A_[:, None], H.shape); G = ln.at(A3, O, H); hh = ROWS[r+1]-ROWS[r]; lw = (B[:, 1]-B[:, 0])[:, None, None]
        ou = -amp[:, None, None]*du[None, None]*bv[None, :, None]/lw; ov = -amp[:, None, None]*bu[None, None]*dv[None, :, None]/hh   # slope of the sheet along the wall and upwards
        Nn = -n_[:, None]+al[:, None]*ou[..., None]+up*ov[..., None]; Nn /= np.linalg.norm(Nn, axis=-1, keepdims=True); UV = np.stack([A3, H], -1); C_ = np.broadcast_to((cT/age)[:, None, None], H.shape); W_ = np.broadcast_to((age*shade)[:, None, None], H.shape)
        for c in np.unique(S_[w]): i = w[S_[w] == c]; grid_add(part, 'M_Fence', G[i], Nn[i], UV[i], C_[i], int(c), W_[i])
    # overhang
    V_ = np.array([0, 1.]); amp = rng.uniform(.003, .02, nb)*wid; O = (oc[:, -1, None]+.02)*(1-V_[None, :, None])+LEAN*V_[None, :, None]; H = hc[:, -1, None]*(1-V_[None, :, None])+(TOP-sag[:, -1][:, None, None]*bow[None, None])*V_[None, :, None]; O = np.broadcast_to(O, H.shape); A3 = np.broadcast_to(A_[:, None], H.shape); G = ln.at(A3, O, H); t_ = np.array([LEAN-CABLE, TOP-BEND]); t_ = t_/np.hypot(*t_)
    Nn = -n_[:, None]*t_[1]+up*t_[0]+al[:, None]*(amp[:, None, None]*np.pi*np.cos(np.pi*U)[None, None])[..., None]; Nn = np.broadcast_to(Nn, G.shape).copy(); Nn /= np.linalg.norm(Nn, axis=-1, keepdims=True); UV = np.stack([A3, BEND+np.broadcast_to(V_[None, :, None]*.55, H.shape)], -1); C_ = np.broadcast_to((cT/age)[:, None, None], H.shape); W_ = np.broadcast_to(age[:, None, None], H.shape)
    for c in np.unique(S_): i = S_ == c; grid_add(part, 'M_Fence', G[i], Nn[i], UV[i], C_[i], int(c), W_[i])
    # cables: rope at the foot and at the bend are thicker; window bays have none in the opening
    for r, rad in enumerate((.022, .013, .013, .016, .022)):
        ok = ~((B[:, 3] > ROWS[r]) & (B[:, 2] < ROWS[r]) & (B[:, 3] > 0)); Q = ln.at(A_, oc[:, r], hc[:, r])
        for c in np.unique(S_[ok]): i = ok & (S_ == c); tubes(part, 'M_FenceSteel', Q[i], rad, cT[i]/age[i], int(c))
    Q = ln.at(A_, np.full(A_.shape, LEAN), TOP-sag[:, -1, None]*bow[None])
    for c in np.unique(S_): i = S_ == c; tubes(part, 'M_FenceSteel', Q[i], .018, cT[i]/age[i], int(c))
    # posts: front flange, web, back flange, then the same leaning over the track
    ps = sat(posts); pc = tint(ps, sd); pS = ((ps % L)//SECT).astype(int); nrm = ln.at(posts, 1., 0)-ln.at(posts, 0., 0); alo = np.stack([-nrm[:, 2], 0*nrm[:, 0], nrm[:, 0]], 1); f0, f1 = POST-.055, POST+.055
    lo = lambda o, h: ln.at(posts, o, h); kink = (LEAN+.03-CABLE)
    for o, w2, dp in ((f0, .10, .012), (f1, .10, .012)):
        a_, b_ = lo(o, HW), lo(o, BEND+.03); e_ = lo(o+kink, TOP+.02)
        for c in np.unique(pS):
            i = pS == c; k = np.repeat(pc[i][:, None], 3, 1)
            for x, y in ((a_, b_), (b_, e_)): boxes(part, 'M_FenceSteel', x[i]-alo[i]*w2/2-nrm[i]*dp/2, alo[i]*w2, (y-x)[i], nrm[i]*dp, int(c), col=k, faces='xXzZ')
    a_, b_ = lo(f0, HW), lo(f0, BEND+.03); e_ = lo(f0+kink, TOP+.02)
    for c in np.unique(pS):
        i = pS == c; k = np.repeat(pc[i][:, None]*.8, 3, 1)
        for x, y in ((a_, b_), (b_, e_)): boxes(part, 'M_FenceSteel', x[i]-alo[i]*.004, alo[i]*.008, (y-x)[i], nrm[i]*(f1-f0), int(c), col=k, faces='xX')
    # coil that laces the mesh to the foot cable and to the cable at the bend, and up the joints between two sheets
    for r in (0, 4):
        ok = ~((B[:, 3] > ROWS[r]) & (B[:, 2] < ROWS[r]) & (B[:, 3] > 0)); q = oc[:, r]-.03; G = np.stack([ln.at(A_, q, hc[:, r]-.045), ln.at(A_, q, hc[:, r]+.045)], 1); UV = np.stack([np.stack([A_*12, A_*0+v_], -1) for v_ in (0., 1.)], 1); Nn = np.broadcast_to(-n_[:, None], G.shape)
        for c in np.unique(S_[ok]): i = ok & (S_ == c); grid_add(part, 'M_FenceCoil', G[i], Nn[i], UV[i], np.broadcast_to(cT[i][:, None, None], G[i].shape[:3]), int(c))
    J_ = posts[1:-1:2]; aj = np.stack([J_-.045, J_+.045], 1)
    if len(J_):
        G = np.stack([ln.at(aj, SHEET-.035, np.full(aj.shape, h)) for h in (1.06, BEND)], 1); UV = np.stack([np.stack([np.full(aj.shape, h*12), np.array([0., 1.])[None].repeat(len(J_), 0)], -1) for h in (1.06, BEND)], 1); n2 = ln.at(aj, 1., 0)-ln.at(aj, 0., 0); sj = ((sat(J_) % L)//SECT).astype(int); cj = tint(sat(J_), sd)
        for c in np.unique(sj): i = sj == c; grid_add(part, 'M_FenceCoil', G[i], np.broadcast_to(-n2[:, None], G.shape)[i], UV[i], np.broadcast_to(cj[i][:, None, None], G[i].shape[:3]), int(c))
    # openings: yellow pads left, right and on top for marshals; a plain dark frame for camera lenses
    for p, q, lo_, hi_, pad in B[B[:, 3] > 0]:
        c = sec(float(sat((p+q)/2))); m_ = np.array([(p+q)/2]); n0 = (ln.at(m_, 1., 0)-ln.at(m_, 0., 0))[0]; o0, o1 = ln.at(np.array([p, q]), .06, HW); t0 = (o1-o0)/np.linalg.norm(o1-o0)
        if pad:
            for x in (o0-t0*.02, o1-t0*.12): boxes(part, 'M_Yellow', x, t0*.14, up*1.12, n0*.17, c, faces='xXYzZ')
            boxes(part, 'M_Yellow', o0+up*1.0-t0*.02, t0*(q-p+.04), up*.12, n0*.17, c)
        else:
            k_ = ROWS[ROWS <= lo_+.02]; lo_ = k_[-1] if len(k_) else 1.06; hi_ = ROWS[ROWS >= hi_-.02][0] if (ROWS >= hi_-.02).any() else BEND; a0, a1 = o0+n0*.09, o1+n0*.09; y0, y1 = up*(lo_-HW), up*(hi_-HW); beams(part, 'M_FenceSteel', [a0+y0, a1+y0, a0+y0, a0+y1], [a0+y1, a1+y1, a1+y0, a1+y1], .035, c)
        beams(part, 'M_FenceSteel', [o0+n0*.16+up*1.1, o1+n0*.16+up*1.1], [o0+n0*.16+up*(BEND-HW), o1+n0*.16+up*(BEND-HW)], .05, c)
    PLACED.append(dict(ln=ln, posts=posts, s=ps, sd=sd, tint=pc))
    return B, posts
