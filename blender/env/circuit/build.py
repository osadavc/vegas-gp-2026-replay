"""Builds the circuit from public/data/track.json: road, paint and kerbs (circuit_road), walls with sponsor boards and debris fence (circuit_walls), light trusses and gantries (circuit_rig).
Run: ./run.sh build.py [parts]  ->  build/circuit_<part>.glb ; then ./publish.sh"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/../../../data/scripts/geo')
from kit import *
import survey as V, lines as LN, boards as BD, fence as FN
from stripfix import fr as SF   # strip distance (as read on the pole lap) -> true distance
B = HERE+'/build/'; ART = json.load(open(B+'boards.json')); PAN = json.load(open(B+'art.json')); SGN = json.load(open(B+'art2.json')); TEX = {n: B+n+'.png' for n in ('boards', 'art', 'art2', 'concrete', 'fence', 'coil', 'kerb', 'kerbplain')}
mat('M_Asphalt', color=(.13, .127, .12), rough=.92); mat('M_AsphaltRunoff', color=(.10, .10, .10), rough=.95); mat('M_AsphaltPit', color=(.13, .13, .125), rough=.92)
mat('M_PaintWhite', color=(.72, .71, .68), rough=.6); mat('M_PaintStreet', color=(.42, .415, .40), rough=.75); mat('M_Cover', color=(.055, .055, .055), rough=.45, metal=.4); mat('M_CoverRing', color=(.075, .074, .072), rough=.75); mat('M_WhiteTube', color=(.78, .79, .78), rough=.45); mat('M_PaintYellow', color=(.68, .50, .045), rough=.7); mat('M_PaintGrid', color=(.78, .77, .74), rough=.6); mat('M_PaintBlue', color=(.18, .42, .72), rough=.6)
mat('M_PaintT1Ground', color=(.018, .021, .0205), rough=.95); mat('M_PaintT1Text', color=(.60, .95, 1.0), rough=.7, emit=.26, ecolor=(.55, .96, 1.1)); mat('M_PaintYel', color=(.86, .54, .08), rough=.7, emit=.22, ecolor=(.86, .54, .08)); mat('M_PaintRed', color=(.80, .10, .12), rough=.7, emit=.22, ecolor=(.80, .10, .12)); mat('M_PaintRedFlat', color=(.46, .075, .085), rough=.7); mat('M_PaintMagenta', color=(.62, .02, .22), rough=.6); mat('M_PaintOrange', color=(.80, .13, .03), rough=.65); mat('M_PaintT8Ground', color=(.034, .034, .036), rough=.95); mat('M_PaintBlueEntry', color=(.035, .12, .50), rough=.65); mat('M_PaintGreenEntry', color=(.09, .42, .03), rough=.65); mat('M_PaintRedDark', color=(.17, .045, .055), rough=.75); mat('M_PaintCyan', color=(.14, .66, .92), rough=.7, emit=.22, ecolor=(.14, .66, .92)); mat('M_PaintDieBlue', color=(.16, .30, .95), rough=.7, emit=.22, ecolor=(.16, .30, .95))
mat('M_FenceCloth', color=(.018, .019, .017), rough=.95, opacity=.86, alpha='BLEND', double=True); mat('M_KerbCards', map='kerb', rough=.6); mat('M_KerbPlain', map='kerbplain', rough=.6)
mat('M_Concrete', map='concrete', rough=.9); mat('M_BarrierBoard', map='boards', rough=.42); mat('M_Fence', map='fence', extras=dict(wires=14, lamp=1), color=(1., 1., 1.), rough=.6, metal=0., alpha='BLEND', double=True); mat('M_FenceCoil', map='coil', color=(1., 1., 1.), rough=.5, metal=0., alpha='BLEND', double=True); mat('M_FenceSteel', color=(.40, .405, .405), rough=.45, metal=.35)
mat('M_Truss', color=(.51, .51, .51), rough=.38, metal=.75); mat('M_LampBody', color=(.05, .05, .055), rough=.5); mat('M_LedBoard', map='boards', rough=.5, emit=2.1, color=(.02, .02, .02)); mat('M_LedBoardArt', map='art', rough=.5, emit=2.1, color=(.02, .02, .02)); mat('M_Sign', map='art', rough=.6); mat('M_SignLit', map='art', rough=.6, emit=.30); mat('M_RedPad', color=(.42, .05, .06), rough=.7, double=True); mat('M_Yellow', color=(.72, .42, .02), rough=.5); mat('M_Deck', color=(.20, .20, .205), rough=.8); mat('M_BlackBox', color=(.02, .02, .022), rough=.55); mat('M_Ballast', color=(.16, .16, .155), rough=.9)
mat('M_SignArt', map='art2', rough=.55, emit=.10); mat('M_LedArt2', map='art2', rough=.5, emit=1.9, color=(.02, .02, .02)); mat('M_PadBlue', color=(.045, .13, .42), rough=.6); mat('M_SignBack', color=(.27, .27, .265), rough=.7); mat('M_TecRed', color=(.50, .035, .04), rough=.55); mat('M_TecWhite', color=(.66, .66, .64), rough=.55); mat('M_PadOrange', color=(.80, .24, .03), rough=.6); mat('M_LedRed', color=(.05, .005, .005), rough=.5, emit=3.2, ecolor=(1., .05, .04))
for i in range(1, 6): mat(f'M_StartLight{i}', color=(.05, .005, .005), rough=.4, emit=.05, ecolor=(1, .05, .02))
parts = sys.argv[1:] or ['road', 'walls', 'rig']; SA = np.arange(N)*ST
def spans(a, b, step=None):
    """Track samples from a to b (b may pass the line), split at sector borders so that sectors share their edge."""
    st_ = step or ST; g = np.arange(math.ceil(a/st_+1e-6)*st_, b-1e-3, st_); s = np.unique(np.r_[a, g[(g-a > .2) & (b-g > .2)], b]); cuts = [a]+[c for c in np.arange(math.ceil(a/SECT)*SECT, b, SECT) if a+1 < c < b-1]+[b]
    for u, v in zip(cuts, cuts[1:]): q = np.unique(np.r_[u, s[(s > u+.2) & (s < v-.2)], v]); yield sec((u+v)/2), q
def surf(part, m, a, b, cols, h=0., uvs=True, step=None):
    """Road surface between s = a and b; cols: list of functions or numbers giving d, from left to right."""
    for sc, s in spans(a, b, step):
        D = np.stack([np.broadcast_to(np.asarray(c(s) if callable(c) else c, float), s.shape) for c in cols], 1); n, k = D.shape; p = P(s[:, None], D, h); uv = np.stack([D, np.broadcast_to(s[:, None], D.shape)], -1); i = np.arange(n-1)[:, None]*k+np.arange(k-1)[None]; i = i.ravel()
        up = np.array([0, 1., 0]); add(part, m, p, np.concatenate([np.stack([i, i+1, i+k+1], 1), np.stack([i, i+k+1, i+k], 1)]), uv if uvs else None, None, up, sc)

class Line3:
    """World polyline of a wall foot with outward normal; s = lap distance per vertex, a = own length."""
    def __init__(o, Q, s, out): o.Q = np.asarray(Q, float); o.s = np.asarray(s, float); o.a = np.r_[0, np.cumsum(np.hypot(*np.diff(o.Q[:, [0, 2]], axis=0).T))]; t = np.gradient(o.Q[:, [0, 2]], axis=0); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); n = np.stack([t[:, 1], np.zeros(len(t)), -t[:, 0]], 1); o.n = n*np.where((n*out).sum(1, keepdims=True) < 0, -1, 1)
    def at(o, a, off=0., h=0., by='a'): x = getattr(o, by); a = np.asarray(a, float); f = lambda A_: np.stack([np.interp(a, x, A_[:, k]) for k in range(3)], -1); n = f(o.n); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9); return f(o.Q)+n*np.asarray(off, float)[..., None]+np.stack([np.zeros_like(a), np.broadcast_to(np.asarray(h, float), a.shape), np.zeros_like(a)], -1)
def track_wall(sd, a, b): s = np.unique(np.r_[a, SA[(SA > a+.3) & (SA < b-.3)], b]); sg = 1 if sd == 'L' else -1; w = wl(s) if sd == 'L' else wr(s); return Line3(P(s, sg*w), s, left(s)*sg)
def path_wall(a, b, off): m = (PSU >= a) & (PSU <= b); p = PX_[m][::2]; t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); l = np.stack([t[:, 2], np.zeros(len(t)), -t[:, 0]], 1); return Line3(p+l*off, PSU[m][::2], l)
# Turn 5: Koval runs straight on as an escape road. Far wall = the Koval wall continued; the exit barrier is a separate curved wall (camera of tsn 756-758 s fitted, +-1.5 m)
def turn5():
    a, q = P(np.array([1440., 1536.]), wl(np.array([1440., 1536.]))); D = q-a; D[1] = 0; D /= np.linalg.norm(D); y_ = float(P(np.array([1580.]), 0.)[0][1]); q = q.copy()
    far = np.array([q+D*t for t in np.arange(0, 121, 3.)]); far[:, 1] = np.interp(np.arange(0, 121, 3.), [0, 30], [q[1], y_]); e = P(np.array([1622.]), wl(np.array([1622.])))[0]
    k = np.array([(35.2, -1137), (37.0, -1122), (39.0, -1110), (41.0, -1100), (42.9, -1094.6), (45.0, -1090.4), (48.6, -1085.5), (52.5, -1082.0), (57.0, -1079.3), (61.7, -1077.5), (66.5, -1076.6), (e[0], e[2])]); w = np.r_[0, np.cumsum(np.hypot(*np.diff(k, axis=0).T))]
    from scipy.interpolate import PchipInterpolator; g = np.r_[np.arange(0, w[-1]-1., 1.5), w[-1]]; b_ = np.stack([PchipInterpolator(w, k[:, 0])(g), np.interp(g, [0, w[-1]], [y_, e[1]]), PchipInterpolator(w, k[:, 1])(g)], 1)
    ln = lambda Q, s0, s1: (lambda t: Line3(Q, np.linspace(s0, s1, len(Q)), np.stack([t[:, 2], 0*t[:, 0], -t[:, 0]], 1)))(np.gradient(Q, axis=0)); return D, ln(far, 1536., 1570.), ln(b_, 1585., 1622.), ln(np.linspace(far[-1], b_[0], 8), 1571., 1584.)
# Turn 8: the right wall runs straight on after Turn 7 and the TAG Heuer wall closes the paved area inside the corner (nine onboard frames fitted together)
T8 = json.load(open(ROOT+'/data/geo/t8_infield.json'))
def turn8():
    s0, s1 = T8['s']; e0, e1 = P(np.array([s0, s1]), -wr(np.array([s0, s1]))); TR, TL = np.array(T8['TR']), np.array(T8['TL']); u = (TL-TR)/np.linalg.norm(TL-TR); a = e0[[0, 2]]; w = (TR-a)/np.linalg.norm(TR-a)
    k = [a, TR-w*2.0, TR-w*.6+u*.25, TR+u*1.6]; k += [TR+(TL-TR)*f_ for f_ in np.linspace(.12, 1, 10)]+[e1[[0, 2]]]; k = np.array(k); g = np.r_[0, np.cumsum(np.hypot(*np.diff(k, axis=0).T))]; q = np.unique(np.r_[g, np.arange(0, g[-1], 3.)]); y = np.interp(q, [0, g[-1]], [e0[1], e1[1]]); Q = np.stack([np.interp(q, g, k[:, 0]), y, np.interp(q, g, k[:, 1])], 1); t = np.gradient(Q, axis=0)
    return Line3(Q, np.interp(q, [0, g[-1]], [s0, s1]), np.stack([-t[:, 2], 0*t[:, 0], t[:, 0]], 1)), g[2], g[3+10]   # wall, own length at the corner and at the left end of the TAG wall
T3 = {k: np.array(v) for k, v in json.load(open(ROOT+'/data/geo/t3_runoff.json')).items()}
T3S = (520., 718.)   # where the outer wall leaves the road and where it comes back
def turn3():
    """Turn 3: the outer wall stands 20 to 35 m from the road (solved from 13 pole-lap frames). Four pieces on the driver's left: straight on, F1 and Marsh wall, back of the gate, far Marsh wall."""
    C3 = P(np.arange(T3S[0], T3S[1]+.1, .5)); tot = np.r_[0, np.cumsum([np.hypot(*np.diff(T3[k], axis=0).T).sum() for k in 'abcd'])]; out = []
    for j, k in enumerate('abcd'):
        q = T3[k]; g = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
        if k == 'b':   # soft bends instead of corners
            from scipy.interpolate import PchipInterpolator; e = np.unique(np.r_[np.arange(0, g[-1], 1.5), g[-1]]); x, z = PchipInterpolator(g, q[:, 0])(e), PchipInterpolator(g, q[:, 1])(e)
        else: e = np.unique(np.r_[g, np.arange(0, g[-1], 3.)]); e = e[np.r_[True, np.diff(e) > .25]]; e[-1] = g[-1]; x, z = np.interp(e, g, q[:, 0]), np.interp(e, g, q[:, 1])
        Q = np.stack([x, C3[np.hypot(x[:, None]-C3[None, :, 0], z[:, None]-C3[None, :, 2]).argmin(1), 1], z], 1); f = np.gradient(Q, axis=0); s_ = T3S[0]+(T3S[1]-T3S[0])*(tot[j]+e)/tot[-1]; out.append(Line3(Q, s_, np.stack([f[:, 2], 0*f[:, 0], -f[:, 0]], 1)))
    return out
T14 = {k: np.array(v) for k, v in json.load(open(ROOT+'/data/geo/t14_escape.json')).items()}
def turn14():
    """Turn 14: the closed Strip goes straight on. Right wall, end barrier and MSC wall (solved from the pole lap, frames 812 to 830), each with the wall on the driver's right."""
    y0, y1, ye = (float(P(np.array([s_]))[0][1]) for s_ in (5166., 5250., 5196.))
    def ln(q, s0, s1, ya, yb):
        g = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; e = np.unique(np.r_[g, np.arange(0, g[-1], 3.)]); e = e[np.r_[True, np.diff(e) > .25]]; e[-1] = g[-1]; x, z = np.interp(e, g, q[:, 0]), np.interp(e, g, q[:, 1]); y = np.interp(e, [0, 25, g[-1]-25, g[-1]], [ya, ye, ye, yb]) if g[-1] > 50 else np.full(len(e), ye); Q = np.stack([x, y, z], 1); t = np.gradient(Q, axis=0); return Line3(Q, np.linspace(s0, s1, len(e)), np.stack([-t[:, 2], 0*t[:, 0], t[:, 0]], 1))
    a = P(np.array([5166.]), -wr(np.array([5166.])))[0][[0, 2]]; return ln(np.r_[[a], T14['far'][1:]], 5166., 5190., y0, ye), ln(T14['end'], 5191., 5209., ye, ye), ln(T14['msc'], 5210., 5250., ye, y1)
def fill_tris(poly, ref, lift, step=4.):
    """Triangles over a paved area beside the track: heights from the nearest reference points, raised by lift away from them."""
    from scipy.spatial import Delaunay; import paint as G
    c = np.array(poly.exterior.segmentize(step).coords)[:-1]; x0, z0, x1, z1 = poly.bounds; g = np.stack(np.meshgrid(np.arange(x0, x1, step), np.arange(z0, z1, step)), -1).reshape(-1, 2); inn = poly.buffer(-step*.4); g = np.array([q for q in g if inn.contains(G.Point(q))]).reshape(-1, 2); V = np.r_[c, g]; t = Delaunay(V).simplices; keep = np.array([poly.buffer(.02).contains(G.Point(V[q].mean(0))) for q in t]); t = t[keep]
    d = np.hypot(V[:, None, 0]-ref[None, :, 0], V[:, None, 1]-ref[None, :, 2]); k = d.argmin(1); y = ref[k, 1]+np.clip(d.min(1)/5., 0, 1)*lift; W = np.stack([V[:, 0], y, V[:, 1]], 1); n = np.cross(W[t[:, 1]]-W[t[:, 0]], W[t[:, 2]]-W[t[:, 0]])[:, 1]; t = np.where(n[:, None] < 0, t[:, ::-1], t); return W[t]
# ---------------------------------------------------------------- road, paint, kerbs
def grid_tris(a, b, cols):
    s = np.unique(np.r_[a, SA[(SA > a+.2) & (SA < b-.2)], b]); D = np.stack([np.broadcast_to(np.asarray(c(s) if callable(c) else c, float), s.shape) for c in cols], 1); n, k = D.shape; p = P(s[:, None], D, 0).reshape(-1, 3); i = (np.arange(n-1)[:, None]*k+np.arange(k-1)[None]).ravel(); return p[np.concatenate([np.stack([i, i+1, i+k+1], 1), np.stack([i, i+k+1, i+k], 1)])]
def lay(tris, layers, base, s0, h=0.):
    import paint as G
    for m, (p, f) in G.cut(tris, layers, base).items(): add('road', m, p+np.array([0, h, 0]), f, None, None, (0, 1, 0), sec(s0))
def t1_paint(a, b, cols):
    """Turn 1 run-off: dark ground, 'VEGAS, BABY!', dice and stars. Positions traced from the race broadcast (data/geo/t1_paint.json, camera fitted to 1-5 px); the stars past the end of the text are placed by eye."""
    import paint as G; from shapely.affinity import affine_transform
    q = json.load(open(ROOT+'/data/geo/t1_paint.json')); o, e = map(np.array, q['text']); u = (e-o)/np.hypot(*(e-o)); v = np.array([-(-u[1]), -u[0]]); v = np.array([u[1], -u[0]]); kx, ky, sh = 5.15, 7.9/.716, .35; put = lambda t, x: affine_transform(G.glyphs(t, 'black')[0], [u[0]*kx, v[0]*ky+u[0]*sh, u[1]*kx, v[1]*ky+u[1]*sh, *(o+u*x)]); txt = G.unary_union([put('VEGAS,', -1.2), put('BABY!', 23.2)]); at = lambda x, y: tuple(o+u*x+v*y); r0 = math.atan2(u[1], u[0]); U = G.unary_union
    yel = U([G.star(*p, .52, rot=r0, k=.34) for p in q['yellow']+[at(33, 10.6), at(38.5, -3), at(44, 3)]]); red = U([G.star(*p, .48, rot=r0, k=.34) for p in q['red']+[at(36, 11.6), at(41, 9), at(30.5, -4)]]+[G.star(*p, 1.15, 8, .42, r0, .18) for p in q['burst']]); cy = U([G.star(*p, 1.25, 4, .26, r0, .17) for p in q['cyan']]+[G.star(*p, .62, rot=r0) for p in q['cyansmall']+[at(42, -2)]])
    die = lambda n: U([G.strokes(q['die'+n], .24)]+[G.Point(*p).buffer(.26).difference(G.Point(*p).buffer(.13)) for p in q['dots'+n]])
    lay(grid_tris(a, b, cols), [('M_PaintT1Text', txt), ('M_PaintYel', yel), ('M_PaintRed', U([red, die('1')])), ('M_PaintCyan', cy), ('M_PaintDieBlue', die('2'))], 'M_PaintT1Ground', 340.)
PIT = {k: np.array(T['pit'][k], float) for k in 'xyz'}; PX_ = np.stack([PIT['x'], PIT['y'], PIT['z']], 1)
def to_sd(p):
    c = np.stack([A['x'], A['z']], 1); q = np.asarray(p)[:, [0, 2]]; i = np.array([np.argmin(((c-v)**2).sum(1)) for v in q]); lx = np.stack([A['leftX'][i], A['leftZ'][i]], 1); v = q-c[i]; tx = np.stack([lx[:, 1], -lx[:, 0]], 1); return SA[i]+(v*tx).sum(1), (v*lx).sum(1)
PS, PD = to_sd(PX_); PSU = np.where(PS > L/2, PS-L, PS); _k = np.concatenate([[True], np.diff(np.maximum.accumulate(PSU)) > 1e-3]); PSU_, PD_ = np.maximum.accumulate(PSU)[_k], PD[_k]
T17N = float(wl(6140.)) < 5   # corrected Turn 17 exit in the track file (build_track.py)
if T17N: V.KERBS = [(6067, 6125, *q[2:]) if q[0] == 6066 else q for q in V.KERBS]
def pitd(s): s = np.asarray(s, float); return np.interp(np.where(s > L/2, s-L, s), PSU_, PD_)
if 'road' in parts:
    el, er = lambda s: ip('widthLeft', s), lambda s: -ip('widthRight', s)
    # asphalt: one sheet inside the painted edges, the gaps up to the walls beside it (run-off where the gap is wide)
    surf('road', 'M_Asphalt', 0, L, [el, lambda s: el(s)*.66, lambda s: el(s)*.33, 0, lambda s: er(s)*.33, lambda s: er(s)*.66, er])
    gapL, gapR = A['wallLeft']-A['widthLeft'], A['wallRight']-A['widthRight']
    def runs(mask):
        e = np.flatnonzero(np.diff(np.r_[False, mask, False].astype(int))); return [(SA[a], min(L, SA[min(b, N-1)] if b < N else L)) for a, b in zip(e[::2], e[1::2])]
    for g, sg, w, ln in ((gapL, 1, wl, el), (gapR, -1, wr, er)):
        wide = g > 2.6
        for mask, m in ((wide, 'M_AsphaltRunoff'), (~wide, 'M_Asphalt')):
            for a, b in runs(mask):
                if sg < 0 and m == 'M_AsphaltRunoff' and a < 340 < b: T1 = (a, b); t1_paint(a, b, [(lambda s, t=t: ln(s)+(sg*(w(s)+.02)-ln(s))*t) for t in np.linspace(0, 1, 6)]); continue
                n = 5 if m == 'M_AsphaltRunoff' else 1; f = [(lambda s, t=t: ln(s)+(sg*(w(s)+.02)-ln(s))*t) for t in np.linspace(0, 1, n+1)]; surf('road', m, a, b, f if sg < 0 else f[::-1])
    # pit lane: entry road, straight (up to the paddock's slab at 14.95 m) and exit road
    pl = lambda o: (lambda s: pitd(s)+o)
    surf('road', 'M_AsphaltPit', 6114, L-16, [pl(2.7), pl(.9), pl(-.9), lambda s: np.minimum(pitd(s)-.95, wl(s)+.4)]); surf('road', 'M_AsphaltPit', L-16, L, [15.0, 11.0, 7.9]); surf('road', 'M_AsphaltPit', 0, 281, [15.0, 11.0, 7.9]); surf('road', 'M_AsphaltPit', 281, 317, [pl(2.4), pl(0), lambda s: wl(s)+.38])
    # white edge lines where the circuit is marked, 15 cm
    line = lambda m, a, b, f, w=.15, h=.004: surf('road', m, a, b, [lambda s: f(s)+w/2, lambda s: f(s)-w/2], h, False)
    for a, b in ((0, 764), (1552, 2300), (3190, 3300), (SF(5160), SF(5368)), (6004, L)): line('M_PaintWhite', a, b, lambda s: er(s)+.08)
    for a, b in ((281, 300), (300, 764), (1552, 2300), (3190, 3300), (SF(5160), SF(5368)), (6036, L-16)): line('M_PaintWhite', a, b, lambda s: el(s)-.08)
    for a, b in ((0, 281), (L-16, L)): line('M_PaintGrid', a, b, lambda s: np.full(len(np.atleast_1d(s)), 7.285), .17)
    line('M_PaintBlue', 336, 424, lambda s: np.interp(s, [336, 350, 370, 390, 424], [7.3, 6.2, 4.4, 3.4, 2.7]))
    # red area with a dark zigzag between Turn 1 and the pit exit; white line on its far side
    import paint as G
    rs = np.arange(319., 351., 1.); inn = ip('widthLeft', rs)+.05; out = np.interp(rs, [319, 324, 330, 338, 346, 351], [8.2, 11.9, 11.2, 9.8, 8.5, 7.6]); area = G.Polygon(np.concatenate([P(rs, inn), P(rs[::-1], out[::-1])])[:, [0, 2]]).buffer(0)
    zz = [P(np.arange(316, 354, .55), 7.6+k*.62+np.where(np.arange(len(np.arange(316, 354, .55))) % 2 == 0, 0, .45), 0)[:, [0, 2]] for k in range(8)]; lay(grid_tris(318., 352., [lambda s: ip('widthLeft', s)+5.5, lambda s: ip('widthLeft', s)-.1]), [('M_PaintRedDark', G.strokes(zz, .24).intersection(area)), ('M_PaintRedFlat', area)], None, 330., .012)
    line('M_PaintWhite', 324, 351, lambda s: np.interp(s, [324, 330, 338, 346, 351], [12.0, 11.3, 9.9, 8.6, 7.7]), .14, .013)
    # Turn 5, outside of the exit: magenta field with the white T mark (from tsn 756-758 s, +-2 m). Turn 8, inside: dark ground with the F1 mark (from the onboard at s 2064, +-3 m)
    from shapely.affinity import affine_transform
    D5, far5, bar5, end5 = turn5(); ring = G.Polygon(np.concatenate([far5.Q, end5.Q, bar5.Q, P(np.array([1622., 1600., 1570., 1545., 1536.]), 0.)])[:, [0, 2]]).buffer(0)
    def far_d(s):   # distance from the centreline to the walls of the escape road
        out = []
        for s_ in np.atleast_1d(s):
            o_, q_ = P(np.array([s_, s_]), np.array([el(s_)+.5, 160.]))[:, [0, 2]]; h_ = G.LineString([o_, q_]).intersection(ring.exterior); w_ = [np.hypot(*(np.array(g_.coords[0])-o_)) for g_ in getattr(h_, 'geoms', [h_]) if len(getattr(g_, 'coords', []))]; out.append(max(min(w_ or [0])+float(el(s_))+.7, float(wl(s_))))
        return np.array(out)
    s5 = np.unique(np.r_[1537., SA[(SA > 1537) & (SA < 1618)], 1618.]); d5 = far_d(s5); fd = lambda s: np.interp(s, s5, d5); n5 = len(s5); wa = wl(s5); D_ = np.stack([d5, wa+np.minimum(6., (d5-wa)*.5), wa-.02], 1); H_ = np.array([.13, .13, .002]); p_ = np.stack([P(s5, D_[:, k_], H_[k_]) for k_ in range(3)], 1).reshape(-1, 3); i_ = (np.arange(n5-1)[:, None]*3+np.arange(2)[None]).ravel()
    add('road', 'M_AsphaltRunoff', p_, np.concatenate([np.stack([i_, i_+1, i_+4], 1), np.stack([i_, i_+4, i_+3], 1)]), np.stack([D_, np.broadcast_to(s5[:, None], D_.shape)], -1).reshape(-1, 2), None, np.array([0, 1., 0]), 3)
    up5 = D5[[0, 2]]; rt5 = np.array([-up5[1], up5[0]]); q5 = 8.1; put5 = lambda poly_: affine_transform(poly_, [rt5[0]*q5, up5[0]*q5, rt5[1]*q5, up5[1]*q5, 46.3, -1082.4]); R4 = lambda x0, y0, x1, y1: G.box(x0, y0, x1, y1)
    tm = G.unary_union([R4(-.34, .22, .34, .32), R4(-.34, .10, -.28, .32), R4(.28, .10, .34, .32), R4(-.06, -.32, .06, .32), R4(-.17, -.33, .17, -.27), R4(-.27, -.06, -.13, .06), R4(.13, -.06, .27, .06)]); m5 = G.Polygon([(40, -1073.4), (38.8, -1088), (47.8, -1088), (52.2, -1081.5), (52, -1078.2), (49.5, -1077.2)]).intersection(ring)
    lay(grid_tris(1580., 1612., [lambda s: np.minimum(fd(s), 60.), lambda s: (np.minimum(fd(s), 60.)+el(s))/2, lambda s: el(s)+.2]), [('M_PaintMagenta', put5(tm).intersection(m5)), ('M_PaintWhite', put5(R4(-.5, -.5, .5, .5)).intersection(m5)), ('M_PaintMagenta', m5)], None, 1581., .145)
    [surf('road', 'M_PaintWhite', s_, s_+.12, [lambda s, k=k: k, lambda s: el(s)+.25], .006, False) for s_, k in ((1603.5, 11.4), (1606., 10.0), (1608.5, 9.0), (1611., 8.7))]
    # Turn 3 run-off: grey strip beside the edge line, red field, white field with two red bands and a red wedge in front of the F1 wall (top view from 13 pole-lap frames, TV stills 63, 580 and 618; +-2 m, the bands +-4 m)
    s3 = np.arange(T3S[0], T3S[1]+.1, 1.); in3 = P(s3, wl(s3)*0+el(s3)-.02); w3_ = np.concatenate([q_.Q for q_ in turn3()]); f3 = G.Polygon(np.concatenate([in3, w3_[::-1]])[:, [0, 2]]).buffer(0); f3 = max(getattr(f3, 'geoms', [f3]), key=lambda g: g.area); t3 = fill_tris(f3, in3, .13, 3.)
    off3 = lambda pts: G.LineString(pts); sm3 = lambda k: (lambda k: (lambda u: np.c_[PCH(k[:, 0]*0+np.arange(len(k)), k[:, 0])(u), PCH(np.arange(len(k)), k[:, 1])(u)])(np.linspace(0, len(k)-1, 60)))(np.array(k, float))
    from scipy.interpolate import PchipInterpolator as PCH
    edge3 = lambda s, d: P(np.atleast_1d(np.asarray(s, float)), el(np.atleast_1d(np.asarray(s, float)))+d)[:, [0, 2]]
    red3 = G.Polygon(np.r_[edge3(np.arange(532, 642, 2.), 1.6), sm3([(93.5, -121.), (99, -112.8), (104.5, -107), (111, -102.), (118, -98.), (130, -89.), (145, -79.), (162, -78.5), (186, -99.)])]).buffer(0).intersection(f3)
    A3 = sm3([(172.5, -91.5), (163, -97.), (152, -100.6), (140, -102.8), (128, -105.2), (116, -108.8)]); B3 = sm3([(116, -108.8), (113.5, -104.5), (122, -97.2), (131, -90.4), (141, -83.8), (152, -79.6), (161, -81.5), (170, -88.), (172.5, -91.5)]); wh3 = G.Polygon(np.r_[A3, B3]).buffer(0)
    b3a = G.LineString(sm3([(169, -88.5), (158, -92.2), (146, -95.4), (133, -98.8), (121, -103.8)])); b3b = G.LineString(sm3([(163, -84.5), (152, -87.), (140, -91.), (129, -96.6)])); wd3 = G.Polygon([(166, -93.8), (154, -97.2), (134, -101.6), (153, -95.0)])
    bands3 = G.unary_union([b3a.buffer(.35, cap_style=2), b3b.buffer(.30, cap_style=2), wd3])
    st3 = G.unary_union([G.Polygon(np.r_[edge3(np.arange(a_, b_, 1.), 2.2), edge3(np.arange(b_+4, a_+4, -1.), w_)]) for a_, b_, w_ in ((613, 627, 6.0), (633, 641, 8.6), (647, 655, 7.0), (661, 675, 3.4))]).buffer(0).intersection(f3)
    lay(t3, [('M_PaintRedFlat', bands3.intersection(wh3)), ('M_PaintWhite', wh3.union(st3).difference(G.LineString([(0, 0), (.1, 0)]))), ('M_PaintRedFlat', red3)], None, 600., .004); p3_ = t3.reshape(-1, 3); c3_ = G.unary_union([red3, wh3, st3])
    add('road', 'M_AsphaltRunoff', p3_-np.array([0, .004, 0]), np.arange(len(p3_)).reshape(-1, 3), p3_[:, [0, 2]], None, np.array([0, 1., 0]), int(600//SECT))
    # Turn 14 escape road, laid like the one at Turn 5
    ring14 = G.Polygon(np.concatenate([*[q_.Q for q_ in turn14()], P(np.array([5250., 5235., 5220., 5205., 5190., 5166.]), 0.)])[:, [0, 2]]).buffer(0); s14 = np.unique(np.r_[np.arange(5167., 5236., .5), 5236.]); w14 = wr(s14); y14 = float(P(np.array([5196.]))[0][1])
    def far_r(s_):
        o_, q_ = P(np.array([s_, s_]), np.array([-7., -190.]))[:, [0, 2]]; h_ = G.LineString([o_, q_]).intersection(ring14.exterior); return max(min([np.hypot(*(np.array(g_.coords[0])-o_)) for g_ in getattr(h_, 'geoms', [h_]) if len(getattr(g_, 'coords', []))] or [0])+7.2, float(wr(s_)))
    d14 = np.array([far_r(v_) for v_ in s14]); n14 = len(s14); D_ = np.stack([w14-.02, w14+np.minimum(6., (d14-w14)*.5), w14+np.minimum(28., (d14-w14)*.8), d14], 1); X_ = P(s14[:, None], -D_, 0.); k_ = np.clip((D_-w14[:, None])/28., 0, 1); X_[..., 1] = X_[..., 1]*(1-k_)+y14*k_+np.clip((d14-w14)/6., 0, 1)[:, None]*np.array([0, .13, .13, .13])+.002; i_ = (np.arange(n14-1)[:, None]*4+np.arange(3)[None]).ravel()
    add('road', 'M_AsphaltRunoff', X_.reshape(-1, 3), np.concatenate([np.stack([i_, i_+1, i_+5], 1), np.stack([i_, i_+5, i_+4], 1)]), np.stack([-D_, np.broadcast_to(s14[:, None], D_.shape)], -1).reshape(-1, 2), None, np.array([0, 1., 0]), 10)
    # old street paint through the Turn 14 crossing: the white line the cars run over, the line that turns yellow, and the worn yellow box (stills 360, 361, 640, 842 and the pole lap from above; +-1.5 m)
    ln14 = lambda pts, w_: G.LineString(pts).buffer(w_/2, cap_style=2); bx14 = G.unary_union([ln14([(-763.1, 132.), (-763.0, 170.)], .16), ln14([(-762.8, 132.), (-756.6, 132.8)], .16), ln14([(-754.8, 133.6), (-758.4, 157.), (-759.4, 163.)], .14)]+[ln14(q_, .16) for q_ in ([(-763., 140.9), (-755.4, 135.6)], [(-763., 149.4), (-757., 144.2)], [(-763., 157.2), (-758.3, 153.6)], [(-763., 165.2), (-759.5, 162.7)])])
    yl14 = ln14([(-766.2, 38.), (-766.2, 172.)], .17); wh14 = G.unary_union([ln14([(-772.6, 4.), (-772.3, 30.), (-772.4, 142.)], .15), ln14([(-765.9, -72.), (-765.7, -20.), (-766.0, 10.), (-766.2, 38.)], .15)]+[ln14([(-768.8, z_), (-768.8, z_+1.6)], .13) for z_ in np.arange(30., 104., 6.1)])
    x14 = X_.reshape(-1, 3)[np.concatenate([np.stack([i_, i_+1, i_+5], 1), np.stack([i_, i_+5, i_+4], 1)])]; lay(x14, [('M_PaintYellow', yl14.union(bx14)), ('M_PaintStreet', wh14)], None, 5200., .006)
    lay(grid_tris(5012., 5232., [lambda s: el(s)-.2, 3.5, 0., -3.5, lambda s: -wr(s)+.02]), [('M_PaintYellow', yl14.union(bx14)), ('M_PaintStreet', wh14)], None, 5150., .004)
    w8, _, _ = turn8(); r8 = np.arange(T8['s'][0], T8['s'][1]+.1, 1.); in8 = P(r8, np.where((r8 > 2085) & (r8 < 2121), er(r8)-.82, er(r8)-.02)); f8 = G.Polygon(np.concatenate([in8, w8.Q[::-1]])[:, [0, 2]]).buffer(0); t8 = fill_tris(f8, in8, .16)
    A_, B_, E_ = (np.array(T8[k_]) for k_ in 'ABE'); ex, ey = E_-B_, B_-A_; m8 = lambda x0, y0, x1, y1, sk=0.: G.Polygon([A_+ex*x+ey*y for x, y in ((x0, y0), (x1, y0), (x1+sk, y1), (x0+sk, y1))])   # panel in its own unit frame: x along the front, y to the back
    org = G.unary_union([m8(.045+k_*.158, .09, .045+k_*.158+w_, .56, .02) for k_, w_ in enumerate((.085, .125, .10, .125, .105, .115))]); grn = G.unary_union([m8(.05, .66, .55, .90), m8(.60, .66, .95, .90)])
    lay(t8, [('M_PaintOrange', org), ('M_PaintGreenEntry', grn), ('M_PaintWhite', m8(0, 0, 1, 1)), ('M_PaintT8Ground', f8)], None, 2100., .012)
    # pit entry: green wedge and blue field in front of the nose of the pit wall (outline mapped from four pole-lap frames, +-2 m)
    ln_ = PX_[(PSU > 6070-L) & (PSU < 6125-L)][::2][:, [0, 2]]; lane = G.LineString(ln_).buffer(2.45, cap_style=2)
    if T17N: sdp = lambda q: P(np.array([v[0] for v in q], float), np.array([v[1] for v in q], float))[:, [0, 2]]; gr_ = [(6087, 12.0), (6092, 9.2), (6098, float(el(6098.))+.85)]
    pe_ = G.Polygon([(84.5, 135.6), (95, 132.6), (104.6, 131.9), (108.7, 130.5), (119.5, 126), (118, 121), (109.5, 117), (103, 121), (99, 125.5)]).buffer(0).difference(lane); pe_ = max(getattr(pe_, 'geoms', [pe_]), key=lambda g: g.area); blue_ = pe_.intersection(G.Polygon([(105.2, 140), (105.2, 110), (130, 110), (130, 140)]))
    st_ = G.Polygon([(106.6+1.5*(1 if k % 2 == 0 else .42)*math.cos(k*math.pi/5+.3), 124.6+1.5*(1 if k % 2 == 0 else .42)*math.sin(k*math.pi/5+.3)) for k in range(10)]); bar_ = G.LineString([(110.2, 122.6), (112.6, 126.2)]).buffer(.32, cap_style=2)
    if T17N:   # the same marking seen from above in seven solved pole-lap frames: green from the pointed end to s 6103, blue up to the nose of the wall, star and lettering on the blue (+-1 m)
        kb_ = [(s_, float(el(s_))+.85) for s_ in np.arange(6100., 6118., 2.)]; pe_ = G.Polygon(sdp(gr_+kb_+[(6118.2, 1.4), (6118.2, 5.2), (6108.3, 9.4), (6104, 11.6), (6096, 12.2)])).buffer(0); blue_ = pe_.intersection(G.Polygon(sdp([(6102.6, -2), (6105.4, 14), (6125, 14), (6125, -2)])).buffer(0))
        c_ = sdp([(6106.8, 9.0)])[0]; st_ = G.Polygon([(c_[0]+1.35*(1 if k % 2 == 0 else .42)*math.cos(k*math.pi/5+.3), c_[1]+1.35*(1 if k % 2 == 0 else .42)*math.sin(k*math.pi/5+.3)) for k in range(10)]); bar_ = G.LineString(sdp([(6110.6, 4.6), (6110.9, 6.4)])).buffer(.32, cap_style=2)
        line('M_PaintWhite', 6016, 6096, lambda s: np.interp(s, [6016, 6033, 6042, 6049, 6060, 6071, 6080, 6096], [10.1, 10.7, 11.4, 11.6, 11.95, 12.1, 12.4, 12.45]), .15)   # right edge of the entry lane
    lay(grid_tris(6074., 6118.4, [lambda s: 13.4+0*s, lambda s: el(s)+6, lambda s: el(s)+3, lambda s: el(s)-.1]) if T17N else grid_tris(6082., 6119., [lambda s: np.minimum(wl(s), 19.), lambda s: el(s)+6, lambda s: el(s)+3, lambda s: el(s)-.1]), [('M_PaintOrange', st_.intersection(blue_)), ('M_PaintWhite', st_.buffer(.18).union(bar_).intersection(blue_)), ('M_PaintBlueEntry', blue_), ('M_PaintGreenEntry', pe_)], None, 6100., .012)
    # street markings
    import straighten as SM
    W_ = np.array(V.WALLS, float); lp = lambda s: np.interp(s, W_[:, 0], W_[:, 1]); gs = np.arange(0, L, 1.); rp = lambda s: np.interp(s, W_[:, 0], np.abs(W_[:, 2])); kw = (np.maximum(lp(gs), .5)/np.maximum(rp(gs), .5))**4; g0, g1 = wl(gs)-lp(gs), -wr(gs)+rp(gs); gc = np.where(np.abs(g0-g1) < .6, g0, (g0+kw*g1)/(1+kw)); kr = np.exp(-.5*(np.arange(-45, 46)/15)**2); kr /= kr.sum(); gc = np.convolve(np.r_[gc[-45:], gc, gc[:45]], kr, 'valid'); xd = lambda s, x: np.interp(s, gs, gc)-x   # camera path of the pole lap, d in metres
    def tidy(q):   # one marking: positions every 2 m, replaced by long straight pieces like the walls
        s = np.linspace(q[0, 0], q[-1, 0], max(12, int((q[-1, 0]-q[0, 0])/2))); y = xd(s, np.interp(s, q[:, 0], q[:, 1]))
        if q[-1, 0]-q[0, 0] < 90: return s, np.polyval(np.polyfit(s-s[0], y, 2 if len(q) > 2 else 1), s-s[0])
        SM.TOL, SM.SIG, SM.MIN = .45, .18, 60.; f = SM.straighten(s, y)[0]; k = np.exp(-.5*(np.arange(-8, 9)/3)**2); return s, np.convolve(np.pad(f, 8, mode='edge'), k/k.sum(), 'valid')
    # pit entry: the end of the double yellow line, the white line that leaves it, red and white bars (race still 479 and the pole lap from above, +-1 m)
    yel = lambda s: np.interp(s, [5930, 5960, 5986, 6007, 6024, 6034], [1.2, .9, .9, 2.3, 3.6, 4.2]); wht = lambda s: np.interp(s, [5859, 5877, 5900, 5930, 5961, 5986, 6000, 6014, 6036], [2.0, 4.6, 6.0, 5.8, 5.0, 4.6, 5.3, 6.4, 7.42])
    [line('M_PaintYellow', 5930, 6034, lambda s, o=o: yel(s)+o, .14) for o in (-.22, .22)]; line('M_PaintWhite', 5859, 6036, wht, .18)
    bar = lambda s: np.minimum(wl(s)-1.0, wht(s)+4.6)
    for k_, s_ in enumerate(np.arange(5936., 5991., 3.0)): surf('road', 'M_PaintRedFlat' if k_ % 2 else 'M_PaintWhite', s_, s_+(3.0 if k_ % 2 else 3.0), [bar, lambda s: wht(s)+.25], .0035, False)
    for kind, pts in LN.LINES:
        if kind == 'w' and 5095 < pts[0][0] < 5104 and pts[-1][0] > 5170: continue   # drawn above as a straight line through the crossing
        if pts[-1][0] > 5990 and pts[0][0] > 5700:   # the last lines of Harmon end where the pit entry marking above takes over
            if pts[0][0] > 5850: continue
            if kind == 'y': pts = [p for p in pts if p[0] <= 5935]
        q = np.array(pts, float); ts, td = tidy(q); f = lambda s: np.clip(np.interp(s, ts, td), -wr(s)+.12, wl(s)-.12); a, b = q[0, 0], q[-1, 0]
        if kind in 'wy': line('M_PaintStreet' if kind == 'w' else 'M_PaintYellow', a, b, f, .12)
        else:
            on, pitch = (3.05, 12.19) if kind == 'd' else (.6, 1.8)
            for s0 in np.arange(a, b-on, pitch): line('M_PaintStreet', s0, s0+on, f, .12)
    for kind, s0, x0, x1 in LN.CROSS:
        if kind == 'stop': surf('road', 'M_PaintStreet', s0-.25, s0+.25, [lambda s: xd(s, x0), lambda s: xd(s, x1)], .004, False)
        else: [surf('road', 'M_PaintStreet', s0-1.5, s0+1.5, [lambda s, x=x: xd(s, x), lambda s, x=x: xd(s, x+.6)], .004, False) for x in np.arange(x0, x1, 1.3)]
    for s0, x in LN.ARROWS:   # left-turn arrow: shaft along the road, hook to the left
        f = lambda u, v: P(s0+u, xd(s0, x)-v, .004); pts = np.array([f(*q) for q in [(-1.3, .10), (-1.3, .24), (.75, .24), (.75, .10), (.75, .24), (.75, -.35), (.55, -.35), (.55, .10), (.1, -.35), (1.2, -.35), (.65, -.95)]]); add('road', 'M_PaintStreet', pts, [[0, 1, 2], [0, 2, 3], [4, 5, 6], [4, 6, 7], [8, 10, 9]], None, None, (0, 1, 0), sec(s0))
    # covers and gratings welded shut in the public streets: round 0.66 m lids in the lanes, slots at the foot of the wall (number and places estimated, about one every 28 m as on the walk of the track)
    UP = np.array([0., 1., 0.]); rg = np.random.default_rng(26); an = np.arange(17)*2*np.pi/16
    for s0 in np.arange(770., 6040., 28.):
        s_ = float(s0+rg.uniform(-10, 10)); d_ = float(rg.uniform(-4.5, 4.5)); o_ = P(np.array([s_]), d_, .004)[0]; l_, f_, c_ = left(np.array([s_]))[0], ahead(np.array([s_]))[0], sec(s_)
        if rg.random() < .72:
            for m_, r0, r1, h_ in (('M_CoverRing', .33, .39, 0.), ('M_Cover', 0., .33, .001)):
                R0, R1 = (o_+UP*h_+(l_*np.cos(an)[:, None]+f_*np.sin(an)[:, None])*r for r in (r0, r1)); add('road', m_, np.r_[R0, R1], [t for k in range(16) for t in ([k, k+18, k+1], [k, k+17, k+18])], None, None, (0, 1, 0), c_)
        else: [add('road', 'M_Cover', np.array([o_+l_*x0+f_*y0, o_+l_*(x0+.09)+f_*y0, o_+l_*(x0+.09)+f_*(y0+.9), o_+l_*x0+f_*(y0+.9)]), [[0, 2, 1], [0, 3, 2]], None, None, (0, 1, 0), c_) for x0 in np.arange(-.36, .37, .18) for y0 in (0.,)]
    # timing line, start line, grid boxes
    surf('road', 'M_PaintGrid', L-.2, L, [7.4, -7.4], .004, False); surf('road', 'M_PaintGrid', 0, .2, [7.4, -7.4], .004, False); surf('road', 'M_PaintGrid', 91.85, 92.15, [7.4, -7.4], .004, False)
    for g in T['grid']:
        s0 = g['s']+2.75+.3; d = g['d']; q = lambda a, b, x, y: add('road', 'M_PaintGrid', P(np.array([a, a, b, b]), np.array([x, y, y, x]), .005), [[0, 2, 1], [0, 3, 2]], None, None, (0, 1, 0), sec(s0)); q(s0, s0+.12, d-1.25, d+1.25); q(s0-1.0, s0, d-1.25, d-1.13); q(s0-1.0, s0, d+1.13, d+1.25)
    # kerbs: flat, 0.8 m wide, 25 mm high at the back, 2.1 m blocks; card symbols where the footage shows them
    PLAIN = {520, 1766, 6066, 6067}
    for a, b, sd, w in V.KERBS:
        sg = 1 if sd == 'L' else -1; e = lambda s: ip('widthLeft' if sd == 'L' else 'widthRight', s); m = 'M_KerbPlain' if a in PLAIN else 'M_KerbCards'; k = max(1, round((b-a)/2.1)); q = (b-a)/k
        for sc, s in spans(a, b, 1.05):
            u = (s-a)/q/8; ww = np.clip(np.minimum(s-a, b-s)/2., .02, 1)*w; r = [P(s, sg*(e(s)+.01), .006), P(s, sg*(e(s)+ww*.25), .022), P(s, sg*(e(s)+ww), .028), P(s, sg*(e(s)+ww+.03), 0)]; vv = [1, .75, 0, 0]
            for j in range(3):
                n = len(s); i = np.arange(n-1); t = np.concatenate([np.stack([i, i+1, i+n+1], 1), np.stack([i, i+n+1, i+n], 1)]); add('road', m, np.concatenate([r[j], r[j+1]]), t if sg > 0 else t[:, ::-1], np.concatenate([np.c_[u, np.full(n, vv[j])], np.c_[u, np.full(n, vv[j+1])]]), None, (0, 1, 0), sc)
    # last corner: blue band between the kerb and the white line (pole lap)
    e_ = lambda s: ip('widthLeft', s); surf('road', 'M_PaintBlueEntry', 6067, 6125 if T17N else 6111, [lambda s: e_(s)+.34, lambda s: e_(s)+.0], .030, False)
    write(B+'circuit_road.glb', 'road', TEX)

# ---------------------------------------------------------------- walls, boards, fence
HWALL, THICK = 1.0, .40; TS = json.load(open(ROOT+'/data/geo/trackside.json'))
# the lamps hang about 1 m in front of one wall and shine at the road: that wall and its fence stay dark, the opposite side is bright (seen all round the pole lap). Baked as a vertex tint.
def tint_table():
    g = np.arange(0, L, 5.); near = {}
    F_ = json.load(open(ROOT+'/data/geo/floodlights_draft.json'))['lights']
    for sd in 'LR': q = np.sort([l['s'] for l in F_ if l['side'] == sd]); q = np.r_[q-L, q, q+L]; i = np.searchsorted(q, g); near[sd] = np.minimum(np.abs(g-q[np.clip(i-1, 0, len(q)-1)]), np.abs(q[np.clip(i, 0, len(q)-1)]-g)) < 9
    out = {}
    for sd, ot in ('LR', 'RL'):
        v = np.where(near[sd] & ~near[ot], .17, np.where(near[sd] & near[ot], .75, 1.)); v = np.where((sd == 'L') & (g > 2060) & (g < 2165), 1., v)   # Turn 8 boards are bright on the pole lap
        k = np.ones(5)/5; out[sd] = np.convolve(np.r_[v[-2:], v, v[:2]], k, 'valid')
    return g, out
TG, TT = tint_table()
def tint(s, sd): return np.interp(np.asarray(s, float) % L, TG, TT[sd], period=L)
def brect(n): a = SGN if n in SGN['r'] else PAN if n in PAN['r'] else ART; x, y, w, h = a['r'][n]; S, Sh = a['size']; return x/S, (x+w)/S, y/Sh, (y+h)/Sh
if 'allwyn' in ART['r']:   # one sign repeats every 7.87 m before Turn 3 (letter ends in ten pole-lap frames); parts of the same artwork for the corner and for the plain ends of the big panels
    x_, y_, w_, h_ = ART['r']['allwyn']
    for n_, f0, f1, len_ in (('allwyns', 0, 1, 7.87), ('allwyns1', 0, .4955, 4.), ('allwyns2', .4955, 1, 3.97), ('allwynb', .80, .97, 3.), ('allwyn82', 0, .82, 19.6), ('allwyn87', 0, .875, 20.9)): ART['r'][n_] = (x_+w_*f0, y_, w_*(f1-f0), h_); ART['len'][n_] = len_
def board_quads(ln, sd, a, b, tile, by, h0, h1, off, part='walls', m='M_BarrierBoard', node=None):
    """Repeats of one tile from a to b along a wall; read from left to right by somebody on the track."""
    n = max(1, round((b-a)/ART['len'][tile]*(1 if h1-h0 <= 1.2 or by != 's' else 1/(h1-h0)))); e = np.linspace(a, b, n+1); x = getattr(ln, by); g = np.unique(np.r_[e, x[(x > a) & (x < b)]]); keep_ = np.r_[True, np.diff(g) > .08]; g = g[keep_]; u = np.clip((g[:-1]+g[1:])/2, a, b-1e-6); k = np.floor((u-a)/(b-a)*n); lo = a+k*(b-a)/n; w = (b-a)/n; t0, t1 = np.clip((g[:-1]-lo)/w, 0, 1), np.clip((g[1:]-lo)/w, 0, 1)
    u0, u1, v0, v1 = brect(tile); U0, U1 = u0+(u1-u0)*t0, u0+(u1-u0)*t1
    if sd == 'R': U0, U1 = u1-(u1-u0)*t0, u1-(u1-u0)*t1
    A0, A1 = ln.at(g[:-1], off, h0, by), ln.at(g[1:], off, h0, by); C0, C1 = ln.at(g[:-1], off, h1, by), ln.at(g[1:], off, h1, by); S_ = np.interp((g[:-1]+g[1:])/2, x, ln.s); z = np.stack
    q = (A0, A1, C1, C0) if sd == 'R' else (A1, A0, C0, C1); uv = z([z([U0, 0*U0+v1], 1), z([U1, 0*U0+v1], 1), z([U1, 0*U0+v0], 1), z([U0, 0*U0+v0], 1)], 1) if sd == 'R' else z([z([U1, 0*U0+v1], 1), z([U0, 0*U0+v1], 1), z([U0, 0*U0+v0], 1), z([U1, 0*U0+v0], 1)], 1)
    nn = np.cross(q[1]-q[0], q[3]-q[0]); face = -(ln.at((g[:-1]+g[1:])/2, 1., 0, by)-ln.at((g[:-1]+g[1:])/2, 0., 0, by)); bad = (nn*face).sum(1) < 0
    if bad.mean() > .5: q = q[::-1]; uv = uv[:, ::-1]
    for sc in np.unique((S_ % L)//SECT): w_ = (S_ % L)//SECT == sc; quads(part, m, *(c[w_] for c in q), uv=uv[w_], sector=int(sc), col=np.repeat(tint(S_[w_], sd)[:, None], 3, 1), node=node)
def wall(ln, sd, boards=True, fence=True, runs_=None, gaps=()):
    n = len(ln.a); sc = (ln.s % L)//SECT; f = lambda off, h: ln.at(ln.a, off, h); sg = 1 if sd == 'L' else -1
    F0, F1, T1, B0 = f(0, 0), f(0, HWALL), f(THICK, HWALL), f(THICK, 0)
    for c in np.unique(sc):
        i = np.flatnonzero((sc[:-1] == c)); j = i+1; uv = lambda v0, v1: np.stack([np.c_[ln.a[i]/2, 0*ln.a[i]+v0], np.c_[ln.a[j]/2, 0*ln.a[i]+v0], np.c_[ln.a[j]/2, 0*ln.a[i]+v1], np.c_[ln.a[i]/2, 0*ln.a[i]+v1]], 1)
        def face(a, b, v0, v1, want, m='M_Concrete', uvm=1.):
            q = [a[i], a[j], b[j], b[i]]; nn = np.cross(q[1]-q[0], q[3]-q[0]); u_ = uv(v0, v1)*uvm
            if (nn*want[i]).sum(1).mean() < 0: q = q[::-1]; u_ = u_[:, ::-1]
            quads('walls', m, *q, uv=u_, sector=int(c), col=np.repeat(tint((ln.s[i]+ln.s[j])/2, sd)[:, None], 3, 1))
        up = np.tile([0, 1., 0], (n, 1)); face(F0, F1, 0, .5, -ln.n); face(F1, T1, 0, .2, up); face(T1, B0, .5, 0, ln.n)
    if fence:
        in_ = lambda s_: ln.s[0]+2 < s_ < ln.s[-1]-2
        q_ = [(w['s'], .475, 1.0, 2.02, 1) for w in TS['openings'] if w['side'] == sd and in_(w['s'])]+[(w['s'], .55, max(1.0, w['h']-.4), w['h']+.5, 0) for w in TS['cameras'] if w['side'] == sd and in_(w['s']) and -.5 < w['behind'] < 1.2 and w['h'] < 3.] if boards else []
        FN.build(ln, sd, tint, int(abs(ln.Q[0, 0])*7+abs(ln.Q[0, 2])) % 9973+(sd == 'R'), [(float(np.interp(h_[0], ln.s, ln.a)), *h_[1:]) for h_ in q_])
    if boards:
        for side, a, b, tile in BD.BOARDS if runs_ is None else runs_:
            if side != sd: continue
            a, b = max(a, ln.s[0]), min(b, ln.s[-1])
            if b-a > .5: board_quads(ln, sd, a, b, tile, 's', .045, HWALL-.015, -.012)
        for side, a, b, tile, h0, h1 in BD.TOP:
            if side == sd and a >= ln.s[0] and b <= ln.s[-1]: board_quads(ln, sd, a, b, tile, 's', h0+.03, h1, -.015); board_quads(ln, sd, a, b, 'concrete' if 'concrete' in ART['r'] else 'white', 's', h0+.03, h1, .16) if False else None
OPEN9 = (2238., 2250.5); TEC14 = (5176., 5214.)   # opening in the right wall at Turn 9 (stills 405 to 408); inner corner of Turn 14 (still 362)
if 'walls' in parts:
    wall(track_wall('R', 0, T8['s'][0]), 'R'); wall(track_wall('R', T8['s'][1], OPEN9[0]), 'R'); wall(track_wall('R', OPEN9[1], 5166), 'R'); wall(track_wall('R', 5250, L), 'R'); w8, c8, e8 = turn8(); wall(w8, 'R', False); n8 = max(1, round((c8-1.2)/6.6)); m8_ = max(1, round((e8-c8-1.4)/6.6))
    for k_ in range(n8): board_quads(w8, 'R', (c8-1.2)*k_/n8, (c8-1.2)*(k_+1)/n8, 'tag', 'a', .045, HWALL-.015, -.012)
    board_quads(w8, 'R', c8-1.2, c8+1.4, 'orange', 'a', .045, HWALL-.015, -.012)
    for k_ in range(m8_): h_ = (e8-c8-1.4)/m8_; board_quads(w8, 'R', c8+1.4+h_*k_, c8+1.4+h_*(k_+1), 'tag', 'a', .045, HWALL-.015, -.012)
    board_quads(w8, 'R', e8, w8.a[-1], 'f1red', 'a', .045, HWALL-.015, -.012)
    wall(track_wall('L', 318, T3S[0]), 'L'); wall(track_wall('L', T3S[1], 1536), 'L')
    # Turn 3: allwyn, bare wall, one orange panel, F1 wall, then dark and light Marsh panels in turn (joints counted in the pole-lap frames)
    a3, b3, c3, d3 = turn3(); [wall(q, 'L', False) for q in (a3, d3)]; [wall(q, 'L', False, fence=False) for q in (b3, c3)]   # no mesh on the curve: the television camera looks over it (stills 63, 164, 580, 618)
    e3 = b3.a[-1]; m3 = e3-8*5.8+2.4; BL = lambda ln, a, b, t, n=1, h0=.045, h1=HWALL-.015, off=-.012: [board_quads(ln, 'L', a+(b-a)*k_/n, a+(b-a)*(k_+1)/n, t, 'a', h0, h1, off) for k_ in range(n)]
    BL(a3, 0, 3.97, 'allwyns2'); BL(a3, 3.97, 35.45, 'allwyns', 4); BL(a3, 35.45, 36, 'allwynb'); BL(a3, 36, a3.a[-1], 'concrete' if 'concrete' in ART['r'] else 'bare', 9); BL(b3, 0, 2, 'orange'); BL(b3, 2, m3, 'f1red', max(1, round((m3-2)/9))); BL(b3, m3, m3+5.8, 'dark'); BL(b3, m3+5.8, m3+5.8*7, 'marsh', 3)
    BL(d3, d3.a[-1]-2-5.8*10, d3.a[-1]-2, 'marsh', 5); BL(d3, d3.a[-1]-2, d3.a[-1], 'f1red'); BL(d3, d3.a[-1]-2-5.8*9, d3.a[-1]-2-5.8, 'marsh', 4, 1.03, 2.1, -.015)
    wall(track_wall('L', 1622, TEC14[0]), 'L'); wall(track_wall('L', *TEC14), 'L', fence=False); wall(track_wall('L', TEC14[1], 6112), 'L'); q14 = track_wall('L', *TEC14); FN.build(Line3(q14.at(q14.a, 2.7), q14.s, q14.n), 'L', tint, 414)
    # inserts that only the television pictures show (the pole lap has none of them): the engine leaves meshes named tv_ out of the cars' own cameras
    for sd_, a_, b_, t_, h_ in (('L', 497.4, 500.4, 'allwynb', 2.92), ('L', 500.4, 520., 'allwyn82', 2.92), ('R', 395., 411., 'allwyn', 2.85), ('R', 666., 677., 'marshl', 2.85)): board_quads(track_wall(sd_, a_-2, min(b_+2, 520.) if sd_ == 'L' else b_+2), sd_, a_, b_, t_, 's', 1.02, h_, -.055, node='tv_boards')
    for a_, b_, t_ in ((.02, 4.3, 'allwynb'), (4.3, 25.2, 'allwyn87')): board_quads(a3, 'L', a_, b_, t_, 'a', 1.02, 2.92, -.055, node='tv_boards')
    D5, far5, bar5, end5 = turn5(); [wall(q, 'L', False) for q in (far5, bar5, end5)]
    for a, b, t in [(0, 5, 'pirelli'), (5, 14, 'f1red')]+[(14+k_*7.35, 21.35+k_*7.35, 'tmb') for k_ in range(8)]+[(72.8, 86, 'f1orange'), (86, 120, 'mgmw')]: board_quads(far5, 'L', a, b, t, 'a', .045, HWALL-.015, -.012)
    board_quads(bar5, 'L', 2, bar5.a[-1], 'tmobile', 'a', .045, HWALL-.015, -.012); board_quads(far5, 'L', 50.8, 65.4, 'tmb', 'a', 1.03, 2.5, -.03)
    a_ = bar5.a[bar5.a > 25]; r0, r1 = bar5.at(a_, .42, .9), bar5.at(a_, 1.35, .9); r2 = bar5.at(a_, 1.35, 0.); quads('walls', 'M_RedPad', r0[1:], r0[:-1], r1[:-1], r1[1:], sector=3); quads('walls', 'M_RedPad', r1[1:], r1[:-1], r2[:-1], r2[1:], sector=3)
    nose = track_wall('L', 6118.5 if T17N else 6116.9, L-16); nose = Line3(P(nose.s, np.minimum(wl(nose.s), 15.9)), nose.s, left(nose.s)); wall(nose, 'L'); pr = path_wall(6126.-L if T17N else 6118-L, -20, -2.6); wall(Line3(pr.Q, pr.s, -pr.n), 'R', False)
    if T17N:   # blunt nose of the pit wall: slanted face towards the arriving cars, back face along the entry lane
        a_, c_ = nose.Q[0], P(np.array([6108.5]), 9.6)[0]; e_ = pr.Q[0]
        for p_, q_ in ((a_, c_), (c_, e_)):
            k_ = np.linspace(0, 1, 9)[:, None]; t_ = (q_-p_)/np.linalg.norm(q_-p_); nr = np.array([t_[2], 0, -t_[0]]); ce = (a_+c_+e_)/3; nr = nr if nr@(ce-(p_+q_)/2) > 0 else -nr; ln = Line3(p_+(q_-p_)*k_, np.linspace(6108.5, 6118.5, 9), np.tile(nr, (9, 1))); sd_ = 'L' if np.cross(t_, nr)[1] > 0 else 'R'; wall(ln, sd_, False); board_quads(ln, sd_, 0, ln.a[-1], 'heineken', 'a', .045, HWALL-.015, -.012)
    wall(track_wall('L', 281, 316), 'L', fence=False)
    for a, b, off in ((6112-L, -14, 2.75), (284, 322, 2.35)): ln = path_wall(a, b, off); wall(ln, 'L', False); board_quads(ln, 'L', 0, ln.a[-1], 'heineken', 'a', .045, HWALL-.015, -.012)
    # Turn 14 escape road: bare concrete on the right, red barrier at the end, MSC wall back to Turn 15 with four tall panels
    far14, end14, msc14 = turn14(); wall(far14, 'R', False); wall(end14, 'R', False, fence=False); wall(msc14, 'R', False); a1 = msc14.a[-1]
    BD14 = lambda ln, a, b, t, n=1: [board_quads(ln, 'R', a+(b-a)*k_/n, a+(b-a)*(k_+1)/n, t, 'a', .045, HWALL-.015, -.012) for k_ in range(n)]; e1 = end14.a[-1]
    BD14(far14, 0, 7, 'baregrey', 2); BD14(far14, 7, 16, 'f1red'); BD14(far14, 16, far14.a[-1], 'white', round((far14.a[-1]-16)/3.)); BD14(end14, 0, e1*.55, 'f1red'); BD14(end14, e1*.55, e1*.55+1.8, 'orange'); BD14(end14, e1*.55+1.8, e1, 'f1red'); m0 = max(14., a1-75.); BD14(msc14, m0, a1-4.2, 'msc', max(1, round((a1-4.2-m0)/3.6))); BD14(msc14, a1-4.2, a1, 'f1red')
    for k_ in range(4): board_quads(msc14, 'R', a1-14.6-5.6*(k_+1), a1-14.6-5.6*k_, 'msc', 'a', 1.03, 2.45, -.015)
    # padded barrier in front of the wall, under one printed cover 1.2 m high (stills 366 to 372; height scaled from the driver and the tyres)
    a_ = np.linspace(a1-14.4, a1-4.2, 12); dp = .5*np.clip(np.minimum(a_-a_[0], a_[-1]-a_)/.9, 0, 1)+.02; f0, f1_, f2 = msc14.at(a_, -dp, 0.), msc14.at(a_, -dp, 1.2), msc14.at(a_, .02, 1.2); quads('walls', 'M_FenceCloth', f1_[1:], f1_[:-1], f2[:-1], f2[1:], sector=int(5240//SECT))
    r_ = Line3(f0, np.interp(a_, msc14.a, msc14.s), msc14.at(a_, 1., 0.)-msc14.at(a_, 0., 0.)); [board_quads(r_, 'R', r_.a[-1]*k_/3, r_.a[-1]*(k_+1)/3, 'msc', 'a', .01, 1.2, 0.) for k_ in range(3)]
    # dark cloth on the grandstand side of the main straight, behind the wire
    ln = track_wall('R', 0, 292); ln2 = track_wall('R', L-45, L)
    for q in (ln, ln2): k = np.arange(len(q.a)-1); x0, x1 = q.at(q.a, .30, HWALL), q.at(q.a, .30, 3.2); quads('walls', 'M_FenceCloth', x0[k], x0[k+1], x1[k+1], x1[k], sector=sec(q.s[len(q.s)//2]))
    write(B+'circuit_walls.glb', 'walls', TEX)

# ---------------------------------------------------------------- light trusses, gantries
UP = np.array([0, 1., 0])
def lattice(part, m, a, b, w, side, bay=.6, chord=.06, web=.032, sector=0):
    """Square lattice girder from a to b; side = horizontal unit vector across it."""
    a, b = np.asarray(a, float), np.asarray(b, float); n = max(2, int(round(np.linalg.norm(b-a)/bay))); t = (b-a)/np.linalg.norm(b-a); x = np.asarray(side, float); x = x-t*(x@t); x /= np.linalg.norm(x); y = np.cross(t, x); c = [x*w/2*i+y*w/2*j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; g = a+(b-a)*np.linspace(0, 1, n+1)[:, None]
    beams(part, m, [a+q for q in c], [b+q for q in c], chord, sector); lo, hi = [], []
    for k in range(4): p, q = c[k], c[(k+1) % 4]; e = np.arange(n) % 2 == 0; lo.append(np.where(e[:, None], g[:-1]+p, g[:-1]+q)); hi.append(np.where(e[:, None], g[1:]+q, g[1:]+p))
    beams(part, m, np.concatenate(lo), np.concatenate(hi), web, sector, sides=3)
def tile_plate(part, m, o, x, y, tile, sector, t0=0., t1=1., both=False, node=None):
    """Flat picture: o = bottom-left corner as seen by the reader, x along the text, y up."""
    u0, u1, v0, v1 = brect(tile); a, b = u0+(u1-u0)*t0, u0+(u1-u0)*t1; o, x, y = (np.asarray(v, float)[None] for v in (o, x, y)); quads(part, m, o, o+x, o+x+y, o+y, uv=[[[a, v1], [b, v1], [b, v0], [a, v0]]], sector=sector, node=node)
LED = lambda t: 'M_LedBoardArt' if t in PAN['r'] else 'M_LedBoard'
def ledbeam(s0, dl, dr, h, hh, tile, sides='fb', thick=.5):
    """LED beam across the road: text side(s) f = facing the oncoming cars, b = the other way."""
    c = sec(s0); l = left(np.array([s0]))[0]; f = ahead(np.array([s0]))[0]; o = P(np.array([s0]), dl, h)[0]; w = dl-dr   # drivers read from left to right
    if 'f' in sides: tile_plate('rig', LED(tile), o-f*thick/2, -l*w, UP*hh, tile, c)
    if 'b' in sides: tile_plate('rig', LED(tile), o-l*w+f*thick/2, l*w, UP*hh, tile, c)
    boxes('rig', 'M_BlackBox', o-f*(thick/2-.01)-UP*.05-l*(w+.05), l*(w+.1), UP*(hh+.1), f*(thick-.02), c)
def tower(s0, d, h, w=.6, ballast=True, y0=0.):
    c = sec(s0); l = left(np.array([s0]))[0]; o = P(np.array([s0]), d, y0)[0]; lattice('rig', 'M_Truss', o, o+UP*h, w, l, .75, .06, .034, c)
    if ballast: f = ahead(np.array([s0]))[0]; boxes('rig', 'M_Ballast', o-f*.9-l*.75, f*1.8, UP*.55, l*1.5, c, faces='xXYzZ')
if 'rig' in parts:
    CXZ = P(SA)[:, [0, 2]]
    for q in json.load(open(ROOT+'/data/geo/light_strings.json')):   # one string: tower feet and lamp heads in world coordinates
        H, Ft = np.array(q['heads']), np.array(q['feet']); near = lambda p: int(np.argmin(((CXZ-p[[0, 2]])**2).sum(1))); top = float(np.median(H[:, 1]-np.interp(np.arange(len(H)), [0, len(H)-1], [Ft[0, 1], Ft[-1, 1]])))+.45; C = Ft+UP*top
        for a, b in zip(C, C[1:]):
            t = (b-a)/np.linalg.norm(b-a); lattice('rig', 'M_Truss', a, b, .62, np.cross(UP, t), .75, .06, .034, sec(SA[near((a+b)/2)]))
        for k, (f0, c0) in enumerate(zip(Ft, C)):
            t = C[min(k+1, len(C)-1)]-C[max(k-1, 0)]; t = t*[1, 0, 1]; t /= np.linalg.norm(t); n_ = np.cross(UP, t); c = sec(SA[near(f0)]); lattice('rig', 'M_Truss', f0, f0+UP*(top-.3), .6, n_, .75, .06, .034, c); boxes('rig', 'M_Ballast', f0-t*.9-n_*.75, t*1.8, UP*.55, n_*1.5, c, faces='xXYzZ')
        A0, B0 = C[:-1], C[1:]; D0 = B0-A0; dd = (D0**2).sum(1)
        for h in H:   # arm to the nearest point of the girder, lamp body; the engine draws the lit face just below
            w = np.clip(((h-A0)*D0).sum(1)/dd, 0, 1); q_ = A0+D0*w[:, None]; k = int(np.argmin(((q_-h)[:, [0, 2]]**2).sum(1))); root = q_[k]; t = D0[k]*[1, 0, 1]; t /= np.linalg.norm(t); o_ = (root-h)*[1, 0, 1]; o_ = o_/max(np.linalg.norm(o_), 1e-6); c = sec(SA[near(h)]); beams('rig', 'M_Truss', [root-UP*.3+t*.12, root+UP*.3], [h+UP*.16+t*.12, h+UP*.16], .045, c, sides=3)
            tilt = .35; e = o_*math.cos(tilt)+UP*math.sin(tilt); up2 = UP*math.cos(tilt)-o_*math.sin(tilt); boxes('rig', 'M_LampBody', h-t*.23-e*.29+up2*.015, t*.46, up2*.13, e*.58, c)   # panel tips towards the road
    # gantries. s from the onboard frames (size against distance), offsets and heights from the camera fitted to race2026_radio_rewind 520 s; +-1 m along, +-0.3 m across
    one = lambda s0: (left(np.array([s0]))[0], ahead(np.array([s0]))[0], sec(s0)); at = lambda s0, d, h: P(np.array([float(s0)]), d, h)[0]
    def pipe(m, a, b, w, c, n=12):   # round tube with smooth shading, closed at b
        a, b = np.asarray(a, float), np.asarray(b, float); t = (b-a)/np.linalg.norm(b-a); x = np.cross(t, UP); x /= np.linalg.norm(x); y = np.cross(x, t); an = np.arange(n+1)*2*np.pi/n; r = x*np.cos(an)[:, None]+y*np.sin(an)[:, None]; T_ = [[i, i+1, i+n+2] for i in range(n)]+[[i, i+n+2, i+n+1] for i in range(n)]; V_ = np.r_[a+r*w/2, b+r*w/2]
        k = np.cross(V_[T_[0][1]]-V_[T_[0][0]], V_[T_[0][2]]-V_[T_[0][0]])@r[0]; add('rig', m, V_, T_ if k > 0 else [q[::-1] for q in T_], None, None, np.r_[r, r], c); e = [[0, i+1, i+2] for i in range(n)]; k = np.cross(r[0], r[1])@t; add('rig', m, np.r_[[b], b+r*w/2], e if k > 0 else [q[::-1] for q in e], None, None, np.tile(t, (n+2, 1)), c)
    G = [(118, 7.4, -11.0, 6.4, 2.0, 'hled', 'fb'), (253, 7.4, -10.6, 6.4, 2.0, 'hled', 'fb')]
    for s0, dl, dr, h, hh, tile, sides in G:
        l, f, c = one(s0); ledbeam(s0, dl, dr, h, hh, tile, sides); a, b = at(s0, dl+.5, h+hh+.35), at(s0, dr-.9, h+hh+.35); lattice('rig', 'M_Truss', a, b, .55, f, .7, .06, .034, c); tower(s0, dr-1.1, h+hh+.65, .55); q = at(s0, dl+.55, 0); boxes('rig', 'M_BlackBox', q-f*.2-l*.2, f*.4, UP*(h+hh+.65), l*.4, c)
    # truss under the first beam: Louis Vuitton and FIA boards towards Turn 1, start lights towards the grid
    s0 = 118.6; l, f, c = one(s0); lattice('rig', 'M_Truss', at(s0, 7.6, 6.12), at(s0, -10.9, 6.12), .30, f, .5, .045, .024, c); fr = lambda d, h: at(s0, d, h)
    # seen from Turn 1 the reader's right is +d
    tile_plate('rig', 'M_LedBoardArt', fr(-1.95, 5.72)+f*.30, l*2.80, UP*.48, 'lvs', c); boxes('rig', 'M_BlackBox', fr(-1.97, 5.70)-f*.28, f*.57, UP*.52, l*2.84, c)
    tile_plate('rig', 'M_LedBoardArt', fr(2.45, 5.22)+f*.27, l*1.30, UP*.92, 'fia', c); boxes('rig', 'M_BlackBox', fr(2.43, 5.20)-f*.10, f*.36, UP*.96, l*1.34, c)
    tile_plate('rig', 'M_LedBoardArt', fr(.85, 5.72)-f*.29, -l*2.80, UP*.48, 'lvs', c)
    for i in range(5):   # five columns of four lamps, hoods to the back; the lower two of each column are the red ones
        x = fr(.33-.53*i, 5.02); boxes('rig', 'M_BlackBox', x-l*.18-f*.24, f*.42, UP*.72, l*.36, c)
        for j in range(4):
            cc = x+UP*(.12+.165*j)-f*.245; an = np.arange(14)*2*np.pi/14; ring = cc-l*np.cos(an)[:, None]*.072+UP*np.sin(an)[:, None]*.072; red = j < 2; add('rig', f'M_StartLight{i+1}' if red else 'M_LampBody', np.r_[[cc], ring], [[0, 1+k, 1+(k+1) % 14] for k in range(14)], None, None, -f, c, node=f'startlight_{i+1}' if red else None); add('rig', f'M_StartLight{i+1}' if red else 'M_LampBody', np.r_[[cc], ring]+f*.43, [[0, 1+(k+1) % 14, 1+k] for k in range(14)], None, None, f, c, node=f'startlight_{i+1}' if red else None)
    # small Heineken screen on a bracket from the light tower at s 122
    l, f, c = one(122.); s0 = 122.; pipe('M_WhiteTube', at(s0, -11.0, 4.44), at(s0, -5.0, 4.44), .27, c); pipe('M_WhiteTube', at(s0, -11., 5.35), at(s0, -6.9, 4.58), .10, c, 8); [boxes('rig', 'M_WhiteTube', at(s0, d_-.12, 3.98)-f*.17, l*.24, UP*.66, f*.34, c) for d_ in (-7.15, -5.75)]
    for k_ in range(5):   # backs of the lamps above and below the board (still 47)
        for h_ in (4.12, 3.12): an_ = np.arange(10)*2*np.pi/10; cc = at(s0, -7.75+.66*k_+(.33 if h_ > 4 else 0), h_)+f*.10; r_ = cc+l*np.cos(an_)[:, None]*.17+UP*np.sin(an_)[:, None]*.17; add('rig', 'M_BlackBox', np.r_[[cc+f*.05], r_], [[0, 1+k, 1+(k+1) % 10] for k in range(10)], None, None, np.r_[[f], (r_-cc)/.17*.85+f*.5], c); add('rig', 'M_BlackBox', np.r_[[cc-f*.30], r_-f*.24], [[0, 1+(k+1) % 10, 1+k] for k in range(10)], None, None, np.r_[[-f], (r_-cc)/.17*.85-f*.5], c)
    tile_plate('rig', 'M_LedBoardArt', at(s0, -8.05, 3.27)+f*.13, l*3.25, UP*.74, 'hled', c); tile_plate('rig', 'M_LedBoardArt', at(s0, -4.8, 3.27)-f*.13, -l*3.25, UP*.74, 'hled', c); boxes('rig', 'M_BlackBox', at(s0, -8.08, 3.24)-f*.12, f*.24, UP*.80, l*3.31, c)
    # LED beams round the lap, wall to wall: s from the onboard (+-5 m), lower edge and height scaled (+-0.4 m)
    def gantry(s0, tile, h, hh, dl=None, dr=None):
        l, f, c = one(s0); dl = float(wl(s0))+.6 if dl is None else dl; dr = -float(wr(s0))-.6 if dr is None else dr; ledbeam(s0, dl, dr, h, hh, tile, 'f'); lattice('rig', 'M_Truss', at(s0, dl+.5, h+hh+.35), at(s0, dr-.5, h+hh+.35), .55, f, .7, .06, .034, c); [tower(s0, d_, h+hh+.65, .55) for d_ in (dl+.8, dr-.8)]
    for g_ in ((722, 'marshb', 4.8, 2.2), (1478, 'mgmb', 5.8, 1.6), (1649, 'tmobb', 5.3, 2.4), (1873, 'santab', 5.1, 2.2), (2163, 'pwcb', 5.0, 1.7), (2935, 'slackb', 5.0, 2.1), (SF(5449), 'qatarb', 5.5, 2.2)): gantry(*g_)
    # wrapped footbridges on Harmon: unlit prints, about 6 m high
    def wrapped(s0, tile, h, hh, deep=3.0):
        l, f, c = one(s0); a_, b_ = float(wl(s0))+3.2, -float(wr(s0))-3.2; w_ = a_-b_
        tile_plate('rig', 'M_SignLit', at(s0, a_, h)-f*.02, -l*w_, UP*hh, tile, c); tile_plate('rig', 'M_SignLit', at(s0, b_, h)+f*(deep+.02), l*w_, UP*hh, tile, c); boxes('rig', 'M_Deck', at(s0, b_, h), l*w_, UP*hh, f*deep, c, faces='xXyY')
        for d_ in (a_-.6, b_+.6):
            for k_ in (.35, deep-.35): o_ = at(s0, d_, 0)+f*k_; lattice('rig', 'M_Truss', o_, o_+UP*h, .5, l, .75, .06, .034, c)
    wrapped(5731.2, 'qatarw', 4.6, 6.2); wrapped(SF(5886), 'lvw', 4.5, 6.0)
    # temporary road bridge over the track at Flamingo Road, red fascia with Rocket Mortgage
    s0 = 1075.; l, f, c = one(s0); a_, b_ = float(wl(s0))+7.4, -float(wr(s0))-7.4; w_ = a_-b_; deep = 11.
    tile_plate('rig', 'M_SignLit', at(s0, a_, 4.9)-f*.03, -l*w_, UP*4.6, 'rocketb', c); tile_plate('rig', 'M_SignLit', at(s0, b_, 4.9)+f*(deep+.03), l*w_, UP*4.6, 'rocketb', c); boxes('rig', 'M_Deck', at(s0, b_, 5.0), l*w_, UP*1.0, f*deep, c); boxes('rig', 'M_Deck', at(s0, b_, 4.9), l*w_, UP*4.6, f*.12, c); boxes('rig', 'M_Deck', at(s0, b_, 4.9)+f*(deep-.12), l*w_, UP*4.6, f*.12, c)
    for d_ in (float(wl(s0))+1.4, -float(wr(s0))-1.4): [boxes('rig', 'M_Deck', at(s0, d_, 0)+f*k_-l*.35, l*.7, UP*5.0, f*.7, c) for k_ in (.6, 5.1, 9.6)]
    for sg_, e_ in ((1, a_), (-1, b_)):   # ramps down to the street, 8 percent
        p0, p1 = at(s0, e_, 0), at(s0, e_+sg_*62., 0); p1[1] = p0[1]; q_ = f*deep; A_ = [p0, p1, p0+UP*6]; V_ = np.array([*A_, *[v+q_ for v in A_]]); T_ = [[0, 1, 2], [3, 5, 4], [2, 1, 4], [2, 4, 5]]; ctr = V_.mean(0); T_ = [t if np.cross(V_[t[1]]-V_[t[0]], V_[t[2]]-V_[t[0]])@(V_[t].mean(0)-ctr) > 0 else t[::-1] for t in T_]; add('rig', 'M_Deck', V_, T_, sector=c)
    # Koval: vertical banners on the right fence, P ZERO box on a bracket on the left (tsn 240 and 741 s, +-10 m)
    for s_, t_ in ((1240, 'vpir'), (1300, 'vpz'), (1345, 'vpir'), (1395, 'vpir'), (1440, 'vpz'), (1492, 'vpir'), (1512, 'vpz')):
        l, f, c = one(s_); d_ = -float(wr(s_)); [tile_plate('rig', 'M_Sign', at(s_, d_+x0, 1.6)+f*o_, x_, UP*1.85, t_, c) for x0, o_, x_ in ((.62, -.01, -l*.62), (0., .01, l*.62))]
    l, f, c = one(1506.); d_ = float(wl(1506.)); boxes('rig', 'M_BlackBox', at(1506., d_-1.9, 3.1), l*2.2, UP*1.4, f*.4, c); tile_plate('rig', 'M_Sign', at(1506., d_-1.85, 3.15)+f*.42, l*2.1, UP*1.3, 'pzbox', c); tile_plate('rig', 'M_Sign', at(1506., d_+.25, 3.15)-f*.02, -l*2.1, UP*1.3, 'pzbox', c); beams('rig', 'M_Truss', at(1506., d_+.3, 4.6)+f*.2, at(1506., d_-1.9, 4.6)+f*.2, .10, c)
    # beam over the pit entry lane (position from three frames, +-3 m)
    l, f, c = one(6157.); e0, e1 = (np.array([145.2, 0, 111.3]), np.array([128.4, 0, 94.4])) if T17N else (np.array([146.2, 0, 100.1]), np.array([135.6, 0, 76.3])); y0 = float(P(np.array([6157.]), 12.)[0][1]); v_ = e1-e0; fv = np.array([v_[2], 0, -v_[0]])/np.hypot(v_[0], v_[2]); fv = fv if fv@f > 0 else -fv; e0, e1 = e0+UP*(y0+5.3), e1+UP*(y0+5.3)
    boxes('rig', 'M_BlackBox', e0, v_, UP*2.05, fv*.45, c); tile_plate('rig', 'M_LedBoardArt', e1-fv*.02, -v_, UP*2.05, 'lvb', c); [boxes('rig', 'M_Truss', e_-UP*5.3-fv*.05+v_*k_, v_/np.hypot(v_[0], v_[2])*.3, UP*7.6, fv*.3, c) for e_, k_ in ((e0, 0.), (e0, .985))]
    # yellow padded gates in the fence, vertical crypto.com banner
    for s_, sd_ in ((1623, 'L'), (3262, 'R'), (SF(5630), 'R'), (6124, 'R')):
        l, f, c = one(s_); d_ = (float(wl(s_)) if sd_ == 'L' else -float(wr(s_))); [boxes('rig', 'M_Yellow', at(s_, d_-.12, 1.02)+f*k_, l*.16, UP*1.9, f*.16, c) for k_ in (0., 1.4)]
    D5, far5, _, _ = turn5(); [boxes('rig', 'M_Yellow', far5.at(np.array([a_]), 0., 1.02)[0], D5*.16, UP*1.9, np.array([D5[2], 0, -D5[0]])*.16, 3) for a_ in (45., 50.)]
    l, f, c = one(2320.); tile_plate('rig', 'M_Sign', at(2320., -float(wr(2320.))+.9, 2.7)-f*.06, -l*.95, UP*2.8, 'vcr', c); beams('rig', 'M_Truss', at(2320., -float(wr(2320.))+.05, 1.), at(2320., -float(wr(2320.))+.05, 5.6), .09, c)
    # tall Heineken poster on the end of the pit building (tsn 660 s); hangs on the paddock's dark block
    n_ = np.array([.65, 0, -.76]); r_ = np.array([-.76, 0, -.65]); o_ = np.array([343.0, 11.3, -162.4]); tile_plate('rig', 'M_SignLit', o_, r_*9.4, UP*12.3, 'poster', 0); boxes('rig', 'M_BlackBox', o_-n_*.25, r_*9.4, UP*12.3, n_*.22, 0)
    # box in front of the end of the pit wall, printed on all sides
    s0 = 285.; l, f, c = one(s0); a_, b_ = at(s0, 8.4, .02), at(s0, 6.9, .02); [tile_plate('rig', 'M_Sign', o_, x_, UP*1.3, 'qbox', c) for o_, x_ in ((a_, -l*1.5), (b_, f*.8), (b_+f*.8, l*1.5), (a_+f*.8, -f*.8))]; boxes('rig', 'M_BlackBox', b_+f*.01+l*.01, l*1.48, UP*1.295, f*.78, c, faces='Y')
    write(B+'circuit_rig.glb', 'rig', TEX)

# ---------------------------------------------------------------- signs on the fence, marshal posts, light panels, blocks at the openings
if 'fix' in parts:
    one = lambda s0: (left(np.array([s0]))[0], ahead(np.array([s0]))[0], sec(s0)); at = lambda s0, d, h=0.: P(np.array([float(s0)]), d, h)[0]; flat_ = lambda v: (lambda q: q/np.linalg.norm(q))(np.asarray(v)*[1, 0, 1]); face = lambda s0, sd: float(wl(s0)) if sd == 'L' else -float(wr(s0))
    def flag(s0, sd, tile, h0, h1, w, over=.30, back='same'):
        """Sign square to the wall, from over metres above the track to behind the mesh; printed towards the cars and, unless back is given, on the other side too."""
        l, f, c = one(s0); d = face(s0, sd); lo = d-over if sd == 'L' else d+over-w; hi = lo+w; y = UP*(h1-h0); boxes('fix', 'M_SignBack', at(s0, lo, h0)-f*.012, l*w, y, f*.024, c)
        tile_plate('fix', 'M_SignArt', at(s0, hi, h0)-f*.016, -l*w, y, tile, c); tile_plate('fix', 'M_SignArt', at(s0, lo, h0)+f*.016, l*w, y, tile if back == 'same' else back, c) if back != 'plain' else None
        o = d+(.27 if sd == 'L' else -.27); [beams('fix', 'M_FenceSteel', at(s0, lo if sd == 'L' else hi, h_), at(s0, o, h_), .03, c, sides=3) for h_ in (h0-.02, h1+.02)]
    NEW = lambda s_, sd_: not (sd_ == 'L' and 520 < s_ < 718) and not (sd_ == 'R' and (T8['s'][0] < s_ < T8['s'][1] or OPEN9[0]-1 < s_ < OPEN9[1]+1 or 5160 < s_ < 5250)) and not (sd_ == 'L' and (1536 < s_ < 1622 or TEC14[0]-2 < s_ < TEC14[1]+2))   # places where the wall does not follow the road
    for q in TS['exit_signs']: flag(q['s'], q['side'], 'exit', 1.72, 3.10, .45) if NEW(q['s'], q['side']) else None
    for q in TS['fire_signs']: flag(q['s'], q['side'], 'fire', 1.72, 2.76, .47) if NEW(q['s'], q['side']) else None
    DT = {('100', 'blue'): 'd100b', ('150', 'white'): 'd150', ('50', 'white'): 'd50', ('200', 'white'): 'd200', ('250', 'white'): 'd250', ('150', 'red'): 'r150', ('100', 'red'): 'r100', ('50', 'red'): 'r50', ('PIT', 'orange'): 'pit', ('SM', 'white'): 'sm'}
    for q in TS['distance']: t_ = DT[(q['text'], q['style'])]; st_ = q['s'] < 281; s_ = 5912. if t_ == 'pit' and q['side'] == 'R' else q['s']; flag(s_, q['side'], t_, 1.64 if st_ else 1.55, 3.16 if st_ else 2.60 if t_ == 'sm' else 3.0, .50, over=.47 if st_ else .30, back='hexit' if st_ else 'plain') if NEW(s_, q['side']) else None
    for q in TS['banners']: t_ = dict(tmobile='vtmob', crypto='vcrypto')[q['text']]; flag(q['s'], q['side'], t_, 1.45, 3.15 if t_ == 'vcrypto' else 3.2, .75 if t_ == 'vcrypto' else .62)
    # race stills 90, 467, 640, 769 (south Strip), 405 to 408 (Turn 9), pole lap (Harmon)
    for s_, sd_, t_, h0_, h1_, w_ in ((4802, 'R', 'vopenai', 1.5, 3.25, .64), (4900, 'R', 'vopenai', 1.5, 3.25, .64), (5085, 'R', 'vopenai', .75, 2.75, .74), (4706, 'R', 'exit', 1.75, 3.1, .45), (4931, 'L', 'vf1', 1.75, 3.35, .52), (5030, 'L', 'vf1', 1.75, 3.35, .52), (2270, 'R', 'vcrypto', 1.5, 3.2, .75), (2262, 'L', 'vcrypto', 1.5, 3.2, .75), (5870, 'R', 'vlv', 1.5, 3.25, .64), (5833, 'R', 'vlv', 1.5, 3.25, .64), (5806, 'R', 'vlv', 1.5, 3.25, .64), (5749, 'R', 'vlv', 1.5, 3.25, .64)): flag(s_, sd_, t_, h0_, h1_, w_)
    flag(4610, 'R', 'hopenai', 3.0, 3.64, 2.64, over=1.35); flag(5003, 'R', 'sopenai', 1.75, 2.9, 1.5, over=.75)
    l, f, c = one(5128.); boxes('fix', 'M_PadBlue', at(5128., face(5128., 'R')-.10, .02), l*.42, UP*1.0, f*.30, c, faces='xXYzZ')
    # Turn 9: crypto.com block on the far side of the opening, black and orange blocks and a mesh frame on the near side
    s1 = OPEN9[1]; l, f, c = one(s1); d1 = face(s1, 'R'); o_ = at(s1, d1-2.65, 0); boxes('fix', 'M_PadBlue', o_, l*2.6, UP*1.22, f*.62, c, faces='xXYzZ'); tile_plate('fix', 'M_SignArt', at(s1, d1-2.65, .0)+f*.625, l*2.6, UP*1.22, 'cryptob', c, 0., .315); tile_plate('fix', 'M_SignArt', at(s1, d1-.05, .0)-f*.005, -l*2.6, UP*1.22, 'cryptob', c, 0., .315)
    s0 = OPEN9[0]; l, f, c = one(s0); d0 = face(s0, 'R'); [boxes('fix', 'M_BlackBox', at(s0, d0-x_-1.05, 0)-f*(.1+.25*k_), l*1.0, UP*1.2, f*.6, c, faces='xXYzZ') for k_, x_ in enumerate((.0, 1.15))]; boxes('fix', 'M_PadOrange', at(s0, d0-5.1, 0)+f*.35, l*2.5, UP*1.2, f*.6, c, faces='xXYzZ')
    fr_ = [at(s0, d0-x_, 0)+f*.2 for x_ in (2.3, 4.4, 6.6)]; [beams('fix', 'M_Truss', q_, q_+UP*3.5, .07, c) for q_ in fr_]; [beams('fix', 'M_Truss', fr_[0]+UP*h_, fr_[2]+UP*h_, .06, c) for h_ in (.15, 1.8, 3.48)]
    quads('fix', 'M_Fence', fr_[2][None]+UP*.15, fr_[0][None]+UP*.15, fr_[0][None]+UP*3.48, fr_[2][None]+UP*3.48, uv=[[[0, .15], [4.3, .15], [4.3, 3.48], [0, 3.48]]], col=np.array([[1., .95, .95]]), sector=c)
    # Turn 14, inner corner: three rows of foam blocks behind the printed wall, red and white (still 362)
    s_ = np.arange(TEC14[0], TEC14[1]+.1, .5); nb_ = left(s_)
    for k_, (off, ht) in enumerate(((.46, 1.02), (1.10, 1.02), (1.74, 1.10))):
        ln_ = Line3(P(s_, wl(s_)+off), s_, nb_); m_ = int(ln_.a[-1]//1.22); e_ = np.arange(m_+1)*1.22; p_ = ln_.at(e_, 0., 0.); q_ = ln_.at(e_, .60, 0.)
        for i in range(m_): m__ = 'M_TecRed' if (i//2+k_) % 2 else 'M_TecWhite'; x_ = (p_[i+1]-p_[i])*.985; z_ = flat_((q_[i]+q_[i+1]-p_[i]-p_[i+1]))*.60; boxes('fix', m__, p_[i], x_, UP*ht, z_, sec(5190.), faces='xXYzZ')
    # end of the closed Strip: red light along the top of the barrier (still 364)
    far_, end_, msc_ = turn14(); a_ = np.linspace(.4, end_.a[-1]-.4, 12); q0, q1 = end_.at(a_, -.02, 1.02), end_.at(a_, -.02, 1.12); q2 = end_.at(a_, .12, 1.12); up_ = np.cross(q0[1:]-q0[:-1], q1[:-1]-q0[:-1]); flip = (up_*(end_.at(a_[:-1], -1., 0)-end_.at(a_[:-1], 0., 0))).sum(1).mean() < 0
    for A0, A1 in ((q0, q1), (q1, q2)): quads('fix', 'M_LedRed', *((A0[1:], A0[:-1], A1[:-1], A1[1:]) if flip else (A0[:-1], A0[1:], A1[1:], A1[:-1])), sector=sec(5200.))
    # marshal posts: steel platform with a rail at the back and at both ends
    PO = json.load(open(ROOT+'/data/geo/posts.json')); hp, lp, fp, dp = PO['height'], PO['length'], PO['front'], PO['depth']
    for q in PO['posts']:
        o, u, b = (np.array(q[k]) for k in ('foot', 'along', 'back')); c = sec(q['s']); A0 = o+b*fp-u*lp/2; boxes('fix', 'M_Deck', A0+UP*(hp-.05), u*lp, UP*.05, b*dp, c); boxes('fix', 'M_FenceSteel', A0+b*.02+UP*(hp-.14), u*lp, UP*.09, b*.05, c, faces='zZ')
        c4 = [A0+u*.03+b*(dp-.03), A0+u*(lp-.03)+b*(dp-.03), A0+u*lp/2+b*(dp-.03), A0+u*.03+b*.06, A0+u*(lp-.03)+b*.06]; beams('fix', 'M_FenceSteel', c4, [p_+UP*(hp+1.1) for p_ in c4], .045, c, sides=3); hs = (hp+1.08, hp+.58)
        beams('fix', 'M_FenceSteel', [c4[0]+UP*h_ for h_ in hs]+[c4[k_]+UP*h_ for k_ in (0, 1) for h_ in hs], [c4[1]+UP*h_ for h_ in hs]+[c4[k_+3]+UP*h_ for k_ in (0, 1) for h_ in hs], .04, c, sides=3)
    # marshal light panels: housing on a post behind the fence; the lit window belongs to the engine (circuit_lightpanels.json)
    LP = [(1, 42), (2, 262), (3, 504), (4, 792), (5, 1176), (6, 1418), (7, 1766), (8, 1910), (9, 2014), (10, 2194), (11, 2518), (12, 2720), (13, 2932), (14, 3168), (15, 3538), (16, 3928), (17, 4411), (18, 5088), (19, 5382), (20, 5680), (21, 5970)]; out = []
    for i, s_ in LP:
        near_ = [m for m in PO['posts'] if NEW(m['s'], m['side'])]; sd_ = min(near_, key=lambda m: abs((m['s']-s_+L/2) % L-L/2))['side']; l, f, c = one(float(s_)); d = face(s_, sd_)+(.42 if sd_ == 'L' else -.42); W_, H_ = 1.0, .78; o = at(s_, d+W_/2, 3.56); f_ = flat_(f); l_ = flat_(l)
        boxes('fix', 'M_BlackBox', o-l_*W_+f_*.01, l_*W_, UP*H_, f_*.13, c); tile_plate('fix', 'M_SignArt', o, -l_*W_, UP*H_, 'panel', c); beams('fix', 'M_FenceSteel', at(s_, d, 0)+f_*.10, at(s_, d, 3.6)+f_*.10, .08, c)
        w_ = o-l_*W_/2+UP*H_*(1-.705); out.append(dict(id=i, s=float(s_), side=sd_, x=round(float(w_[0]-f_[0]*.004), 3), y=round(float(w_[1]), 3), z=round(float(w_[2]-f_[2]*.004), 3), yaw=round(math.degrees(math.atan2(-f_[0], -f_[2])), 2), w=.50, h=.205))
    json.dump(dict(version=1, panels=out), open(B+'circuit_lightpanels.json', 'w'), indent=1)
    # beams across the road, side towards the television cameras (frames 405, 409, 505, 850)
    def rear(s0, tile, h, hh, box=False):
        l, f, c = one(s0); a_, b_ = float(wl(s0))+.6, face(s0, 'R')-.6; x_ = .256
        if box: boxes('fix', 'M_BlackBox', at(s0, b_-.05, h-.05)+f*.26, l*(a_-b_+.1), UP*(hh+.1), f*.12, c); x_ = .385
        tile_plate('fix', 'M_LedArt2', at(s0, b_, h)+f*x_, l*(a_-b_), UP*hh, tile, c)
    rear(722, 'globb', 4.8, 2.2); rear(1478, 'hitech', 5.3, 2.7, True); rear(1649, 'tmobb', 5.3, 2.4)
    l, f, c = one(2258.); a_, b_ = float(wl(2258.))+.6, face(2258., 'R')-.6; boxes('fix', 'M_BlackBox', at(2258., b_-.05, 5.35)-f*.24, l*(a_-b_+.1), UP*2.1, f*.48, c); tile_plate('fix', 'M_LedArt2', at(2258., b_, 5.4)+f*.246, l*(a_-b_), UP*2.0, 'cryptob', c); tile_plate('fix', 'M_LedArt2', at(2258., a_, 5.4)-f*.246, -l*(a_-b_), UP*2.0, 'cryptob', c)
    lattice('fix', 'M_Truss', at(2258., a_+.5, 7.75), at(2258., b_-.5, 7.75), .55, f, .7, .06, .034, c); [lattice('fix', 'M_Truss', at(2258., d_, 0), at(2258., d_, 8.05), .55, l, .75, .06, .034, c) for d_ in (a_+.8, b_-.8)]
    write(B+'circuit_fix.glb', 'fix', TEX)
