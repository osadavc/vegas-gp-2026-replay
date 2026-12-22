"""Parts of the MCL40 that the shared library cannot make from numbers. Design frame, mm. Used by build.py through kwargs(S)."""
import numpy as np
from f1base import bodywork as B, running as R, cockpit as C
from f1base.geom import *
import wheel_layout

# lean of the front endplate at its top edge, (x, dy), read from ad_top_81 (T1): inwards up to 90 mm, flicking outwards at the rear
LEAN = [[-1005, 0], [-970, -30], [-938, -56], [-875, -68], [-818, -80], [-763, -90], [-698, -83], [-637, -73], [-576, -40], [-520, -4], [-487, 12], [-420, 8], [-345, 0]]


def ss(x): x = np.clip(x, 0, 1); return x*x*(3-2*x)


def mouth(zt, zb, wt, wb, n=48):
    """Half outline of the intake, floor centre to crown: rounded top, slightly convex flanks, soft lower corners (lv_front34_81_race, F1)."""
    h = zt-zb; q = crom([(0, zb), (wb*.45, zb), (wb*.80, zb+h*.015), (wb*.97, zb+h*.10), (wb, zb+h*.24), (wb*.96+wt*.03, zb+h*.44), (wt*1.02, zb+h*.66), (wt*.80, zb+h*.86), (wt*.46, zb+h*.965), (wt*.18, zt-h*.004), (0, zt)], 90); q[0, 0] = q[-1, 0] = 0; return resample(q, n)


def airbox(spec):
    """Intake tube that turns into the engine cover: behind the roll hoop its upper half slides into the body surface, so there is no step."""
    a = spec['airbox']; S = A(a['stations']); x0, xa, xe = S[0, 0], 1930., 2230.; X = np.concatenate([np.linspace(x0, xa, 22), np.linspace(xa, xe, 26)[1:]]); q = pchip(S[:, 0], S[:, 1:], X)
    F = next(p for p in B.body(spec) if p.name == 'body').P; nv = F.shape[1]//2+1; H = F[:, :nv] if F[0, 1, 1]*1 >= 0 else F[:, nv-1:]; H = H if H[-1, 0, 2] < H[-1, -1, 2] else H[:, ::-1]; H = H*[1, np.sign(H[:, nv//2, 1].mean()), 1]
    rows = []
    for x, (zt, zb, wt, wb) in zip(X, q):
        h = zt - zb; half = mouth(zt, zb, wt, wb)
        sh = a['rake']*((half[:, 1]-zb)/h-.5)*2*np.clip(1-(x-X[0])/220, 0, 1); w = ss((x-xa)/(xe-xa))
        if w > 0:
            i = np.interp(x, H[:, 0, 0], np.arange(len(H))); k = min(int(i), len(H)-2); s = H[k]*(1-(i-k)) + H[k+1]*(i-k); m = 14                      # body section at x, from the airbox floor up to the spine
            up = s[s[:, 2] > zb-6*w][:, 1:]; up = up[np.argsort(-up[:, 0])] if len(up) > 3 else up; c = up.mean(0)*[0, 1]; up = c+(up-c)*(1-.012*w); t = resample(up, 48-m); low = np.column_stack([np.linspace(0, t[0, 0], m+1)[:-1], np.full(m, t[0, 1])]); half = half*(1-w)+np.vstack([low, t])*w
        rows.append(np.column_stack([x-sh, half]))
    G = full_section(np.stack(rows)); c = G[0].mean(0); N = grid_normals(G); sgn = 1 if ((G[:3]-c)*N[:3]).sum() > 0 else -1; out = [Patch('airbox', G, 'M_Livery', part='airbox', out=[X.mean(), 0, 930], tol=.6)]
    L = rolled_edge(G, 'u0', a['lip'], 0, n=6, inset=sgn); out.append(Patch('airbox_lip', L, 'M_Livery', part='airbox', out=[X[0]+60, 0, c[2]], tol=.7)); D = [L[-1]]
    for k in (.2, .6, 1.): D.append(L[-1]*[1, 0, 0] + A([a['depth']*k, 0, 0]) + (c + (L[-1]-c)*(1-.3*k))*[0, 1, 1])
    D.append(np.repeat(D[-1].mean(0)[None], len(D[-1]), 0)); out.append(Patch('airbox_duct', np.stack(D), 'M_Duct', out='in', tol=2, lod=1))
    zt, zb = q[0, 0]-10, q[0, 1]+10                                                                                                                      # three ribs that fan out from the crown of the intake
    for n, (y0, y1, zz) in enumerate(((0, 0, zb), (6, 92, zb+16), (-6, -92, zb+16))): out.append(Patch(f'airbox_rib{n}', plate(ruled(np.linspace([X[0]+26, y0, zt], [X[0]+40, y1, zz], 8), np.linspace([X[0]+190, y0, zt], [X[0]+190, y1*.8, zz], 8), 5), 6), 'M_CarbonMatte', chart=32., lod=1))
    for j, l in enumerate(a.get('legs', [])):
        w, t = a['leg_size']; p = Patch(f'hoop_leg{j}_L', sweep(resample(A(l), 8), superellipse(w/2, t/2, 2, 14), up=(0, 1, 0)), 'M_CarbonMatte', lod=1); out += [p, p.mirror()]
    t = np.linspace(0, 1, 14); y = 78+94*t; le = 1890+34*t**1.5+30*np.clip((t-.8)/.2, 0, 1)**2; te = 2045-22*t-26*np.clip((t-.8)/.2, 0, 1)**2; u = np.linspace(0, 1, 12)          # flat winglets on the shoulders of the airbox
    M = np.stack([np.column_stack([le+(te-le)*k, y, 996+6*t-3*k]) for k in u]); p = Patch('airbox_winglet_L', plate(M, 9), 'M_CarbonMatte', chart=32., lod=1); return out + [p, p.mirror()]


FOLDS = [([[3648, 934], [3584, 843], [3499, 767]], 17), ([[3777, 912], [3689, 786], [3583, 669]], 18), ([[3836, 736], [3800, 681], [3755, 618]], 13)]   # crest lines (x, z) read from es_side_R_81 on the plane y 574; heights by eye


def folds_y(x, z):
    """Outward bulge of the rear endplate: three lobes that grow downwards and forwards and end in a round tip."""
    o = np.zeros(np.shape(x))
    for c, a in FOLDS:
        c = crom(A(c), 24); s = arclen(c); L = s[-1]; T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; q = np.stack([x, z], -1); d = q[..., None, :]-c; i = (d**2).sum(-1).argmin(-1); v = np.take_along_axis(d, i[..., None, None], -2)[..., 0, :]
        across = v[..., 0]*T[i][..., 1] - v[..., 1]*T[i][..., 0]; along = s[i] + (v*T[i]).sum(-1); w = np.where(across > 0, 15., 40.)                  # steep towards the front, soft towards the rear
        o = np.maximum(o, a*ss(along/(.8*L)+.15)*(1-ss((along-L)/26))*np.exp(-.5*(across/w)**2))
    return o


def rear_wing(spec):
    f, wb = spec['rear_wing'], spec['wheelbase']; out = [p for p in R.rear_wing(spec) if not p.name.startswith(('rw_pylon', 'rw_actuator'))]
    for p in out:
        if p.name.startswith('rw_endplate'): P = p.P.copy(); P[..., 1] += np.sign(P[..., 1])*folds_y(P[..., 0], P[..., 2]); p.P = P
    # two swan necks from the gearbox to the underside of the mainplane (br_rear34, ad_front34_high_87)
    C = crom([(wb+40, 66, 470), (wb+70, 68, 560), (wb+128, 76, 680), (wb+215, 88, 768), (wb+292, 94, 822)], 20); k = np.linspace(0, 1, 20)
    p = Patch('rw_pylon_L', sweep(C, superellipse(1, 1, 2.2, 20), scale=np.column_stack([7+0*k, 34+22*k**2]), up=(0, 1, 0)), 'M_Carbon', chart=32., tol=.7); out += [p, p.mirror()]
    # flap actuator: a solid lacquered pod standing on the mainplane, round nose forward, with a bell crank and a rod to the flap (br_side_R_1_race, qa_side_R_1, br_side_L_81, br_rear34, lv_overhead)
    st = A(f['actuator']['rows']); zb = 846.; x = np.unique(np.concatenate([st[:5, 0], np.linspace(st[4, 0], st[-3, 0], 18), st[-3:, 0]])); F = [pchip(st[:, 0], st[:, c], x) for c in (1, 2, 3)]; a = np.linspace(0, np.pi, 25); k = np.linspace(0, 1, 5)[:-1]; rows = []
    for X, T, w, b in zip(x, *F):
        r = min((T-zb)*.5, w*1.5); zs = T-r; y = b+(w-b)*k**.8; z = zb+(zs-zb)*k; rows.append(np.column_stack([np.full(33, wb+X), np.concatenate([y, w*np.cos(a), -y[::-1]]), np.concatenate([z, zs+r*np.sin(a)**.9, z[::-1]])]))
    out.append(Patch('rw_actuator', np.stack(rows), 'M_Livery', part='rw_actuator', tol=.6, lod=1, out=(wb+270, 0, 930)))
    out += [Patch(f'rw_actuator_{n}', tube(A(q)+[wb, -8, 0], r, 10), 'M_Metal', lod=0) for n, q, r in (('crank_a', [(366, 0, 976), (378, 0, 996), (391, 0, 1015)], [5, 6, 3]), ('crank_b', [(391, 0, 1015), (397, 0, 998), (402, 0, 978)], [3, 6, 5]), ('link', [(396, 0, 984), (430, 0, 981), (500, 0, 962), (572, 0, 938)], [6, 5, 4, 4]))]
    for s in (1, -1): b = rbox((44, 62, 24), 4, 3); out.append(Patch('rw_flap_block_'+('L' if s > 0 else 'R'), b+[wb+596, s*44, 932], 'M_CarbonMatte', 'rw_flap', chart=32., lod=1))
    return out


def endplate_y(f, X, Z):
    """Middle surface of the leaning front endplate."""
    e = f['endplate']; S = A(e['side']); lo, hi = pchip(S[:, 0], S[:, 1:], X).T; k = np.clip((Z-np.maximum(lo, 150))/np.maximum(hi-150, 40), 0, 1); return prof(e['y'], X) + prof(LEAN, X)*k**1.15


def front_wing(spec):
    f = spec['front_wing']; out = []
    for p in R.front_wing(spec):
        n = p.name
        if n.startswith('fw_endplate'): s = 1 if n.endswith('_L') else -1; P = p.P.copy(); e = prof(f['endplate']['y'], np.clip(P[..., 0].ravel(), -1005, -345)).reshape(P.shape[:2]); P[..., 1] += s*(endplate_y(f, np.clip(P[..., 0].ravel(), -1005, -345), P[..., 2].ravel()).reshape(P.shape[:2])-e); p.P = P
        if n.startswith(('fw_diveplane', 'fw_pylon')): continue
        out.append(p)
    k = np.linspace(0, 1, 18); C = crom([(-1052, 66, 232), (-1046, 84, 205), (-1050, 110, 172), (-1062, 134, 138), (-1070, 146, 108)], 18); p = Patch('fw_pylon_L', sweep(C, superellipse(1, 1, 2.1, 18), scale=np.column_stack([8.5+4*k**4, 50-14*np.sin(np.pi*k)]), up=(1, 0, 0)), 'M_CarbonMatte', chart=32., tol=.6, lod=1); out += [p, p.mirror()]
    d = f['diveplane']; X = np.linspace(*d['x'], 24); t = np.linspace(0, 1, 24); z0, z1 = d['z']; z = z0+(z1-z0)*t**1.5; yi = endplate_y(f, X, z)-46*np.sqrt(np.clip(np.minimum(t*4, (1-t)*4), 0, 1)); yo = yi+(d['y1']-yi)*np.sqrt(np.clip(np.minimum(t*3.2, (1.04-t)*7), 0, 1))
    M = np.stack([np.column_stack([X, yi+(yo-yi)*k, z-14*k*(1-t)+d['twist']*k]) for k in np.linspace(0, 1, 16)], 1); p = Patch('fw_diveplane_L', plate(M, 7), 'M_Livery', part='fw_diveplane_L', tol=.7, lod=1); return out + [p, p.mirror()]


def halo(spec):
    """Library tube plus the thin fairing plate that floats over its front half (edges read from es_side_R_81 and the T-camera frame at 304.1 s; its cut-off ends from lv_front34_81_race)."""
    out = R.halo(spec); h, xc = spec['halo'], spec['xc']; K = A(h['ring_dx']); Q = crom(np.vstack([K[::-1]*[1, -1, 1], K[1:]]) + A([xc, 0, 0]), 241); Q = Q[Q[:, 0] < 1232]; s = arclen(Q); s = s/s[-1]*2-1; t = np.linspace(-1, 1, 90); T = np.gradient(Q, axis=0); O = np.column_stack([-T[:, 1], T[:, 0], 0*T[:, 0]]); O /= np.linalg.norm(O, axis=1)[:, None]; O *= np.sign((O*(Q-[1500, 0, 0])).sum(1))[:, None]    # O: outwards in plan
    rows = []; e = 1-abs(t); at = lambda V, u: np.stack([np.interp(u, s, V[:, j]) for j in range(3)], 1)
    for k in np.linspace(0, 1, 9):                                              # from the inner to the outer edge; the inner edge is shorter, so the ends are cut at an angle
        u = t*(1-.14*(1-k)); C, D = at(Q, u), at(O, u); w = np.interp(abs(C[:, 1]), [0, 124, 184, 238, 274, 291], [69, 65, 56, 45, 37, 34]); lo = np.where(e < .32, np.interp(e, [0, .07, .32], [-15, -28, -46]), -.90*w); hi = np.interp(e, [0, .10, .24, .36, 1], [-1, 2, 9, 23, 31])
        z = [np.interp(e, *q) for q in (([0, .3, 1], [34, 24, 21]), ([0, .3, 1], [37, 42, 46]), ([0, .3, 1], [35, 36, 41]))]; up = z[0]*(1-k/.6)+z[1]*k/.6 if k <= .6 else z[1]*(1-(k-.6)/.4)+z[2]*(k-.6)/.4; b = np.interp(abs(C[:, 1]), [85, 140, 232, 272], [0, 1, 1, 0])*np.clip(1-k*6, 0, 1); rows.append(C + D*(lo+(hi-lo)*k - (.10*w+3)*b)[:, None] + np.outer(up - 12*b, [0, 0, 1]))
    G = np.stack(rows, 1); G = np.stack([resample(crom(g, 40), 13) for g in G])                                        # arched across: highest a little behind the front edge
    return out + [Patch('halo_plate', plate(G, 4.5, 3), 'M_Livery', 'halo', part='halo_plate', tol=.6, lod=1)]


def mirrors(spec):
    """Rounded housing with a smaller glass, on a wide flat blade that is domed over the chassis shoulder and folded down behind (T-camera frame at 304.1 s, ad_top_81, cockpit_top)."""
    m, xc = spec['mirrors'], spec['xc']; out = []; both = lambda p: out.extend([p, p.mirror()]); y0, y1 = m['y']; z0, z1 = m['z']; h = z1-z0; a = np.linspace(0, np.pi, 30); t = (1-np.cos(a))/2; t = .55*t+.45*np.linspace(0, 1, 30); Y = y0+(y1-y0)*t; rows = []
    xf = lambda y: xc+m['x_dx'][0] + m['sweep']*np.clip((y-y0)/(y1-y0), 0, 1)**1.25; xr = lambda y: xc+m['x_dx'][1] + m['sweep']*.82*np.clip((y-y0)/(y1-y0), 0, 1)
    for y in Y:
        d = min(y-y0, y1-y); q = np.sqrt(np.clip(1-(1-np.clip(d/(20 if y-y0 < y1-y else 26), 0, 1))**2, .0, 1)); H = h/2*(.72+.28*q); cx = 14*(1-q); x0, x1 = xf(y)+cx*1.6, xr(y)-cx*.5
        s = rounded([(x0, -2), (x0+16, H), (x1, H*.98), (x1, -H*.98), (x0+16, -H)], [14, 24, 7, 7, 24], 7, closed=True); s = np.vstack([s, s[:1]]); rows.append(np.column_stack([s[:, 0], np.full(len(s), y), (z0+z1)/2 + s[:, 1]]))
    B0 = np.stack(rows); e0, e1 = B0[:1].mean(1, keepdims=True), B0[-1:].mean(1, keepdims=True); B0 = np.concatenate([np.repeat(e0, B0.shape[1], 1), B0, np.repeat(e1, B0.shape[1], 1)]); both(Patch('mirror_body_L', B0, 'M_Livery', part='mirror_L', tol=.5))
    ga, gb = m['glass_y']; H = 24.; r = 11.; V = np.linspace(-H, H, 11); rows = []                                                                       # glass with rounded corners; u runs from the outer end inwards, v upwards
    for v in V:
        c = r-np.sqrt(max(r*r-max(abs(v)-(H-r), 0)**2, 0)); yy = np.linspace(gb-c, ga+c, 13); rows.append(np.column_stack([xr(yy)+.9, yy, np.full(13, (z0+z1)/2+v)]))
    q = np.stack(rows); both(Patch('mirror_glass_L', q, 'M_Mirror', 'mirror_L', np.stack([(gb-q[..., 1])/(gb-ga), (q[..., 2]-(z0+z1)/2+H)/(2*H)], -1), lod=0, out=(xc-1200, (y0+y1)/2, 700), tol=.3))
    for j, (dy, zz) in enumerate(((.30, .72), (.62, .30))): y = y0+(ga-y0)*dy+2; both(Patch(f'mirror_screw{j}_L', revolve([(-1, 4.2), (1.2, 4), (1.6, 0)], 13, axis='x')+[xr(y)-3+.6, y, z0+h*zz], 'M_Metal', lod=0, out=(xc-1200, y, 700)))
    # blade: front edge, fold line and rear edge over y; the part behind the fold hangs down
    Yb = np.concatenate([[189, 192, 197, 203, 211], np.linspace(221, 505, 22)]); F = pchip([189, 192, 197, 204, 215, 233, 300, 505], [978, 948, 922, 904, 892, 884, 881, 885], Yb); K = np.interp(Yb, [189, 230, 505], [989, 997, 997]); E = pchip([189, 240, 330, 430, 505], [999, 1013, 1025, 1023, 1005], Yb)
    Z = pchip([189, 196, 212, 244, 340, 430, 505], [651, 659, 669, 677, 684, 691, 700], Yb); D = np.interp(Yb, [189, 210, 250, 430, 505], [6, 16, 27, 27, 14]); M = []
    for x0, xk, x1, y, z, d in zip(F, K, E, Yb, Z, D): c = rounded([(x0, z-5), ((x0+xk)/2, z+3), (xk, z), (x1, z-d)], [0, 60, 9, 0], 6); c = resample(c, 20); M.append(np.column_stack([c[:, 0], np.full(20, y), c[:, 1]]))
    th = 11*np.sqrt(np.clip(np.sin(np.linspace(.10, np.pi*.97, 20)), .05, 1))[None]*np.ones((len(Yb), 1)); both(Patch('mirror_stalk_L', plate(np.stack(M), th), 'M_Livery', part='mirror_blade_L', tol=.6, lod=1))
    a, b = A(m['rear_stay']) + [xc, 0, 0]; both(Patch('mirror_stay_L', plate(ruled(np.linspace(a-[17, 0, 0], b-[21, 0, 0], 8), np.linspace(a+[17, 0, 0], b+[21, 0, 0], 8), 5), 6), 'M_CarbonMatte', chart=32., lod=1))
    ym = y1+.8; both(Patch('side_light_L', np.stack([np.column_stack([np.linspace(xf(y1)+34, xr(y1)-16, 4), np.full(4, ym), np.full(4, z)]) for z in ((z0+z1)/2-6, (z0+z1)/2+6)]), 'M_SideLight', chart='unit', lod=0, out=(xc-900, 0, 700)))
    return out


def nose_cams(spec):
    """Camera pods: short cylinders that stick out sideways from the chassis, ahead of the front axle (ad_front34_high_87)."""
    x, z = -318, 452; hw = prof(spec['chassis']['half_width'], [x])[0]; r = [(hw-14, 24), (hw+6, 27), (hw+20, 30), (286, 30), (292, 27), (294, 0)]; p = Patch('nose_cam_L', revolve(r, 28, axis='y')+[x, 0, z], 'M_CarbonMatte', chart=32., lod=1); l = Patch('nose_cam_lens_L', revolve([(-2, 0), (-1, 8), (2, 10)], 17, axis='x')+[x-30, 262, z], 'M_Lens', lod=0, out=(x-400, 262, z)); return [p, p.mirror(), l, l.mirror()]


def wheel(spec, axle):
    """Stock wheel plus the fluorescent yellow ring around the nut; the front has a flat black disc behind it (es_side_R_81, lv_side_L_81)."""
    out = R.wheel(spec, axle); hw = spec['wheels'][axle]['rim_w']/2; f = axle == 'front'; ro, ri, a = (80, 60, hw-46) if f else (74, 59, hw-52)
    p = Patch('hub_ring', revolve(crom([(a-10, ro+1), (a, ro), (a+5, ro-4), (a+6, (ro+ri)/2), (a+4, ri+3), (a-8, ri)], 16), 73), 'M_Livery', 'wheel', 'livery', cu=True, tol=.6, lod=1, part='hub_ring'); out.append(p)
    if f: out.append(Patch('hub_disc', revolve(crom([(a-6, 84), (a-9, 100), (a-12, 130), (a-14, 150), (a-22, 162)], 14), 73), 'M_RimDark', 'wheel', 'unit', cu=True, tol=.8, lod=1))
    return out


# Upper panel of the floor board, top edge (x, z). Norris raced the newer board, one piece (br_side_R_1_race, qa_side_R_1); Piastri kept the older one with a separate front strip (lv_side_L_81, es_side_R_81)
TOP = {'1': [[664, 455], [668, 466], [690, 472], [900, 473], [950, 457], [1000, 418], [1049, 370], [1091, 335], [1123, 316], [1214, 272], [1331, 238]],
       '81': [[784, 480], [890, 480], [958, 458], [1016, 417], [1055, 376], [1094, 344], [1148, 311], [1237, 280], [1318, 256]]}
STRIP = [[650, 462], [656, 474], [690, 479], [776, 480]]
LOUVRES = {'1': [[[652, 172], [1326, 160], [1326, 190], [652, 204]], [[652, 132], [1330, 124], [1330, 152], [652, 164]], [[652, 96], [1330, 96], [1330, 118], [652, 126]]],
           '81': [[[818, 184], [1318, 188], [1318, 214], [820, 213]], [[815, 142], [1376, 148], [1376, 180], [816, 178]], [[669, 88], [1396, 98], [1396, 131], [853, 132]]]}


def boards(spec):
    """Both drivers' floor boards. They share one model, so every piece that differs is painted with M_LiveryCut and the other driver's livery is transparent there (see livery/_post.py)."""
    b = spec['boards']; out = [q for q in B.boards(spec) if not q.name.startswith('board') or q.name.startswith(('board_foot', 'board_brace'))]; pl = A(b['plan']); both = lambda p: out.extend([p, p.mirror()])
    def panel(name, d, X, lo, hi, lean, bow, lod, n=11, th=None):
        y = prof(pl, X); M = np.stack([np.column_stack([X, y - lean*(1-k) - bow*np.sin(k*np.pi), lo + (hi-lo)*k]) for k in np.linspace(0, 1, n)], 1); both(Patch(f'{name}_L', plate(M, th or b['thick']), 'M_LiveryCut', part=f'board{d}_L', chart='livery', tol=.8, lod=lod))
    for d, top in TOP.items():
        t = A(top); X = np.linspace(t[0, 0], t[-1, 0], 44); hi = pchip(t[:, 0], t[:, 1], X); lo = np.interp(X, [650, 1331], [211, 196] if d == '1' else [216, 222]); panel(f'board{d}_top', d, X, lo, hi, b['lean'], 10, 2 if d == '1' else 1)
        for j, s in enumerate(LOUVRES[d]):
            s = A(s); X = np.linspace(min(s[0, 0], s[3, 0]), s[1, 0], 30); lo = np.interp(X, s[:2, 0], s[:2, 1]); hi = pchip([s[0, 0], (s[0, 0]*2+s[3, 0])/3, s[3, 0], s[2, 0]], [s[0, 1]+6, s[0, 1]+(s[3, 1]-s[0, 1])*.55, s[3, 1], s[2, 1]], X) if s[3, 0]-s[0, 0] > 50 else np.interp(X, s[[3, 2], 0], s[[3, 2], 1])
            panel(f'board{d}_slat{j}', d, X, lo, hi, b['lean']*2.2, 15, 1, 8)
    t = A(STRIP); X = np.linspace(650, 776, 14); panel('board81_strip', '81', X, np.interp(X, [650, 776], [214, 216]), pchip(t[:, 0], t[:, 1], X), b['lean'], 10, 1, 10)
    for j, (x0, z0, x1, z1) in enumerate(((728, 226, 770, 205), (734, 150, 842, 72))):                                                                 # red links behind the front strip of the older board
        y = prof(pl, [x0])[0]-26; both(Patch(f'board81_red{j}_L', plate(np.stack([[[x0, y, z0], [x0+44, y, z0]], [[(x0+x1)/2, y, (z0+z1)/2], [(x0+x1)/2+44, y, (z0+z1)/2]], [[x1, y, z1], [x1+34, y, z1]]]).astype(float), 5, 2), 'M_LiveryCut', part='board81_red_L', chart='livery', lod=0))
    y = prof(pl, [1096])[0]-8; both(Patch('board81_stay_L', tube([(1094, y, 40), (1096, y-3, 100)], 3.4, 8), 'M_Metal', lod=0)); return out


def floor_marks(spec):
    """KAUST, Greene Tweed and the orange tick lie on the floor edge (lv_side_L_1_race): thin strips that follow the floor's own surface."""
    F = np.vstack([p.P.reshape(-1, 3) for p in B.floor(spec) if p.name == 'floor_L']); F = F[(F[:, 0] > 1600) & (F[:, 0] < 2660) & (F[:, 1] > 540) & (F[:, 1] < 760)]
    if len(F) < 50: raise SystemExit('floor_marks: no floor surface found under the marks')
    X, Y = np.meshgrid(np.linspace(1660, 2590, 60), np.linspace(612, 676, 8), indexing='ij'); Z = np.array([[F[np.argsort(np.hypot(F[:, 0]-x, 1.5*(F[:, 1]-y)))[:5], 2].max() for x, y in zip(*r)] for r in zip(X, Y)])
    p = Patch('floor_mark_L', np.stack([X, Y, smooth1(Z, 2.)+1.6], -1), 'M_Livery', part='floor_mark_L', out=(2100, 640, -900), lod=1); return [p, p.mirror()]


def details(spec):
    """Library details with McLaren's rear light: an orange plate the size of the crash structure's end, an oval lamp ring and a dark centre (br_rear34, lv_side_L_81)."""
    out = [p for p in R.details(spec) if p.name not in ('rain_light', 'rear_cam', 'antenna0', 'antenna_base0')] + nose_mast(spec) + camera_skin(spec); q = spec['tail']; x = spec['wheelbase'] + q['box'][-1][0]; z = sum(q['crash_z'])/2; a = np.linspace(0, 2*np.pi, 49)
    def oval(ry, rz, xx): return np.column_stack([np.full(49, xx), ry*np.sin(a), z + rz*np.cos(a)])
    def rr(w, h, xx): s = rbox2(w, h, 14); s = resample(np.vstack([s, s[:1]]) if np.linalg.norm(s[0]-s[-1]) > 1e-6 else s, 49); k = np.argsort(np.arctan2(s[:-1, 0], s[:-1, 1]) % (2*np.pi)); s = s[:-1][k]; s = np.vstack([s, s[:1]]); return np.column_stack([np.full(49, xx), s[:, 0], z + s[:, 1]])
    away = (0, 0, z); w, h = 2*q['crash_w']-6, q['crash_z'][1]-q['crash_z'][0]-4
    out += [Patch('light_plate', np.stack([rr(w, h, x-2), rr(w-1, h-1, x+7), rr(w-7, h-7, x+10), oval(43, 56, x+10), oval(42, 55, x+6)]), 'M_Livery', part='light_plate', out=away, tol=.6, lod=1),
            Patch('rain_light', np.stack([oval(42, 55, x+6), oval(40, 53, x+9), oval(24, 37, x+9), oval(22, 35, x+6)]), 'M_RainLight', out=away, cu=True, lod=2),
            Patch('rear_cam', np.stack([oval(23, 36, x+6), oval(.5, .5, x+7)]), 'M_CarbonMatte', chart=32., out=away, lod=1)]
    return out


def nose_mast(spec):
    """Thick black mast with a thin whip on top, in front of the halo (lv_front_81, T-camera frames)."""
    x, y, _ = spec['details']['antennas'][0]; z = prof(spec['chassis']['top'], [x])[0]; return [Patch('mast', tube([(x, y, z-4), (x+3, y, z+60), (x+6, y, z+118)], [5.6, 4.9, 3.6], 14), 'M_CarbonMatte', chart=32., lod=1), Patch('mast_whip', tube([(x+6, y, z+112), (x+12, y, z+232)], [1.7, .9], 8), 'M_Headrest', chart=60., lod=0),
        Patch('mast_base', revolve([(-6, 17), (1.5, 16), (4, 12), (7, 6.5), (7, 0)], 21)[..., [1, 2, 0]] + [x, y, z], 'M_CarbonMatte', chart=32., lod=0)]


def camera_skin(spec):
    """Black ends with a coloured window, black pads under the fins and the foot with its four lamps (cockpit_top)."""
    d = spec['details']; t = {'size': [165, 258, 34], 'post': [1008, 1080], **d['tcam']}; x0 = spec['xc']+t['x_dx']; lx, ly, lz = t['size']; z = t['z']; out = []; nd = 'tcam_housing'
    for s in (1, -1):
        n = 'L' if s > 0 else 'R'; y = s*(ly/2-3); box = rbox((lx*.80, 11, lz*.98), 5, 4); out.append(Patch(f'tcam_end_{n}', box+[x0+2, y, z+2], 'M_CarbonMatte', nd, chart=32., lod=1))
        a = np.linspace(0, 2*np.pi, 29); e = lambda v: np.sign(v)*abs(v)**.55; ring = lambda k, o: np.column_stack([x0-14+44*k*e(np.cos(a)), np.full(29, y+s*(5.4+o)), z+1+9.5*k*e(np.sin(a))]); out.append(Patch(f'tcam_window_{n}', np.stack([ring(1, 0), ring(.97, .9), ring(.01, 1.)]), 'M_TCam', nd, chart='unit', lod=0, out=(x0, 0, z)))
    for y in (-52, 0, 52): out.append(Patch(f'tcam_pad{y}', rbox((62, 30, 5), 2, 2)+[x0+12, y, z+lz*.5-1.2], 'M_CarbonMatte', nd, chart=32., lod=0))
    zb = t['post'][0]; out.append(Patch('tcam_foot', np.stack([np.column_stack([x0-14+(58*k)*np.sign(np.cos(q))*abs(np.cos(q))**.8, 30*k*np.sin(q), 0*q+zb+hh]) for q in (np.linspace(0, 2*np.pi, 33),) for k, hh in ((1.06, -8), (1, 3), (.90, 9), (.55, 14), (.40, 34))]), 'M_CarbonMatte', nd, chart=32., lod=1))
    for j, (dx, y) in enumerate(((-66, -11), (-66, 11), (-52, -25), (-52, 25))): out.append(Patch(f'tcam_lamp{j}', revolve([(-1.5, 0), (-1, 2.6), (2, 3.2)], 11, axis='x')+[x0-14+dx+10, y, zb+2], 'M_Led', nd, lod=0, out=(x0+200, y, zb)))
    return out


def top_line(P, x, Y):
    """Highest point of a grid surface over the points (x, Y) on the left side; -1e9 where there is none."""
    e = np.full(len(Y), -1e9); X = P[..., 0]; pts = []
    for j in range(P.shape[1]):
        k = np.where((X[:-1, j]-x)*(X[1:, j]-x) <= 0)[0]
        for i in k[:1]: d = X[i+1, j]-X[i, j]; t = (x-X[i, j])/d if d else 0; pts.append((j, *(P[i, j]*(1-t)+P[i+1, j]*t)[1:]))
    for (a, y0, z0), (b, y1, z1) in zip(pts, pts[1:]):
        if b-a > 1 or abs(y1-y0) < 1e-6 or min(z0, z1) < 540: continue
        g = (Y >= min(y0, y1)) & (Y <= max(y0, y1)); e[g] = np.maximum(e[g], z0+(z1-z0)*(Y[g]-y0)/(y1-y0))
    return e


def deck(spec):
    """One smooth skin from the cockpit side to the sidepod top, where the teal band lies (T-camera frames at 304.1 and 319.1 s show no groove there)."""
    c, b = [next(p for p in f(spec) if p.name == n).P for f, n in ((B.chassis, 'chassis'), (B.body, 'body'))]; X = np.concatenate([[1019, 1022], np.arange(1034, 1405, 13.)]); rows = []
    for x in X:
        yi = np.interp(x, [1019, 1100, 1140, 1180, 1220, 1260, 1300, 1400], [190, 200, 224, 262, 286, 296, 304, 310]); yo = np.interp(x, [1019, 1060, 1100, 1180, 1220, 1400], [322, 380, 400, 440, 450, 440]); Y = np.linspace(yi, yo, 40); m = np.maximum(top_line(c, max(x, 1022), Y), top_line(b, max(x, 1022), Y)); g = m > 0; m = np.interp(Y, Y[g], m[g]); h = []
        for p in zip(Y, m):                                                     # upper hull: the taut line over the groove
            while len(h) > 1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0]) >= 0: h.pop()
            h.append(p)
        H = np.interp(Y, *zip(*h)); f = 1-ss((x-1225)/170); rows.append(np.column_stack([np.full(40, x), Y, m+(H-m)*f+1.0 - (9 if x < 1021 else 0)]))
    P = np.stack(rows); Z = P[..., 2].copy(); Z[2:-1] = np.maximum((P[1:-2, :, 2]+2*P[2:-1, :, 2]+P[3:, :, 2])/4, Z[2:-1]); P[..., 2] = Z; p = Patch('deck_L', P, 'M_Livery', part='deck_L', tol=.5, lod=1, out=(1200, 300, 0)); return [p, p.mirror()]


def dash_hood(spec):
    """Black hood over the front of the cockpit opening; carries the two Dropbox marks seen by the T-camera (video_tcam_81, ad_top_81)."""
    y = np.linspace(-156, 156, 45); q = abs(y); f = pchip([0, 28, 64, 101, 136, 150, 158], [797, 799, 807, 834, 874, 900, 922], q); r = pchip([0, 60, 118, 138, 158], [848, 860, 895, 930, 944], q); rows = []    # front and rear edge, rays through the T-camera frame at 304.1 s
    for k in np.linspace(0, 1, 9): x = f+(r-f)*k; rows.append(np.column_stack([x, y, prof(spec['chassis']['top'], x) - 2.5 + 7*np.sin(k*np.pi*.6) - 9*k**3 - 17*np.clip((q-118)/38, 0, 1)**1.6]))
    return [Patch('dash_hood', plate(np.stack(rows), 5), 'M_Livery', part='dash_hood', tol=.8, lod=1)]


def wheel_top(spec):
    """Flat top of the steering wheel with the Mastercard marks (T-camera frame at 304.1 s, cockpit_top); turns with the wheel."""
    t = wheel_layout.TOP; o, W = C.wheel_frame(spec); L, (qa, qb), (za, zb), (va, vb) = t['p'], t['q'], t['z'], t['v']; U = np.concatenate([[-L, -L+2, -L+7, -L+16], np.linspace(-L+30, L-30, 9), [L-16, L-7, L-2, L]]); rows = []; uv = []           # the face of it lies level in the car, so it looks up at the T-camera
    for p in U:
        e = 1-min(1, (L-abs(p))/18); d = 14*(1-np.sqrt(max(0, 1-e*e))); s = rounded([(za, qa-13-d*.5), (za, qa-d), (zb, qb-d), (zb, qb-34)], [0, 4, 6, 0], 5); s = np.vstack([s, s[:1]]); rows.append(np.column_stack([np.full(len(s), -p), s[:, 1], s[:, 0]])); f = np.clip((za-s[:, 0])/(za-zb), 0, 1); uv.append(np.column_stack([np.full(len(s), p/300+.5), va+(vb-va)*f]))
    P = np.stack(rows); return [Patch('wheel_top', P @ W.T + o, 'M_WheelFace', 'steering_wheel', np.stack(uv), lod=0, tol=.5)]


def tail_duct(spec):
    """Dark inside of the open engine cover, so that nothing shows through the two outlets beside the exhaust."""
    F = next(p for p in B.body(spec) if p.name == 'body').P[-1]; c = np.array([0, 0, 470.]); D = [F*[0, .985, 1] + [F[0, 0]-dx, 0, 0] for dx in (3,)]
    D += [(F-[F[0, 0], 0, 0]-c)*[1, k, k] + c + [F[0, 0]-dx, 0, 0] for dx, k in ((60, .93), (240, .84), (420, .72))]; D.append(np.repeat(D[-1].mean(0)[None], len(F), 0))
    return [Patch('tail_duct', np.stack(D), 'M_Duct', out='in', tol=2., lod=1, double=True)]


def post(patches, spec):
    for p in patches:
        if p.name.startswith('cockpit_lip'): p.part = 'cockpit_lip'
        if p.part in ('halo', 'halo_plate', 'dash_hood') or p.part.startswith('mirror_blade'): p.mat = 'M_LiverySatin'                       # broad soft highlights in the T-camera frames, not the mirror gloss of the paint
        if p.name in ('dash', 'tub', 'tub_front', 'tub_rear'): p.mat = 'M_CockpitDark'                                       # nearly black in every T-camera frame
    return patches


def kwargs(S): return dict(override={'airbox': airbox, 'boards': boards, 'halo': halo, 'rear_wing': rear_wing, 'front_wing': front_wing, 'mirrors': mirrors, 'details': details}, extra=[nose_cams, floor_marks, tail_duct, deck, dash_hood, wheel_top], wheel=wheel, post=post)
