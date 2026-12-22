"""Mercedes W17, Las Vegas 2026.  tools/bl blender/cars/mercedes/build.py [-- lods]   e.g. -- 0 while iterating.
Numbers: car_spec.py. Parts below replace or add what the shared library does not have."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', '..', 'lib')]
from f1base import spec, build, bodywork as B, running as R
from f1base.geom import *
from f1base.cockpit import wheel_frame
import car_spec

S = spec.merge(spec.DEFAULT, car_spec.SPEC); S['body']['tracks'] = car_spec.plain(car_spec.SPEC['body']['tracks']); S['body']['on_chassis'] = car_spec.SPEC['body']['on_chassis']
DRIVERS = {'63': {'tcam': 'black', 'suit': '#00a19b', 'glove': '#e9eaea', 'helmet': 'mercedes_63_helmet.webp'}, '12': {'tcam': 'yellow', 'suit': '#dcdedd', 'glove': '#0f1013', 'helmet': 'mercedes_12_helmet.webp'}}


def both(*ps): return [q for p in ps for q in (p, p.mirror())]


def front_wing(sp):
    """Stock wing with leaning endplates, the S-shaped footplate and the small rear block."""
    ps = [p for p in R.front_wing(sp) if not p.name.startswith('fw_footplate')]
    for p in ps:
        if p.name.startswith(('fw_endplate', 'fw_diveplane')): sg = np.sign(p.P[..., 1].mean()); p.P[..., 1] -= sg*52*np.clip((p.P[..., 2]-95)/290, 0, 1)**1.2; p._N = None
    f = sp['front_wing']['footplate']; X = np.linspace(-1040, -386, 60); yo = prof(f['plan'], X); yi = prof(sp['front_wing']['endplate']['y'], np.clip(X, -1036, -402)) - 4; z = prof(f['z'], X); k = np.linspace(0, 1, 26); g = np.interp(X, [-1040, -760, -560, -440, -386], [.12, .16, .55, 1, 1])
    rise = pchip([0, .28, .55, .78, .92, 1], [0, 6, 44, 86, 74, 42], k)
    M = np.stack([np.column_stack([X, yi + (yo-yi)*a, z + r*g]) for a, r in zip(k, rise)], 1)
    blk = plate(ruled([(-530, 700, 130), (-425, 704, 130)], [(-530, 690, 192), (-425, 694, 190)], 5), 6)
    return ps + both(Patch('fw_footplate_L', plate(M, f['thick']), 'M_Livery', part='fw_footplate_L', tol=.6), Patch('fw_block_L', blk, 'M_Carbon', chart=32., lod=0))


def boards(sp):
    """Stock slats and foot, plus the tall front post with its window and the arm that runs back to the chassis."""
    out = [p for p in B.boards(sp)]; pl = sp['boards']['plan']; y = lambda x: prof(pl, [x])[0]
    post = lambda x0, x1, z0, z1: ruled([(x, y(x)-4, z0) for x in np.linspace(x0, x1, 6)], [(x, y(x)-16, z1) for x in np.linspace(x0, x1, 6)], 5)
    out += both(Patch('board_mast_L', plate(post(655, 684, 60, 472), 9), 'M_Livery', part='board_L', tol=.8, lod=1), Patch('board_mast_rear_L', plate(post(748, 772, 330, 450), 8), 'M_Livery', part='board_L', tol=.8, lod=0))
    C = crom([(655, y(655)-14, 466), (760, y(760)-20, 452), (900, 720, 446), (1010, 560, 452), (1090, 420, 470)], 24)
    out += both(Patch('board_arm_L', sweep(C, superellipse(7, 26, 2.2, 16), up=(0, 0, 1), scale=np.linspace(1, .8, 24)), 'M_Carbon', chart=32., tol=.8, lod=1))
    for x in (742, 905, 1068, 1230):                                            # brackets between the slats
        for z in (178, 115): out += both(Patch(f'board_clip{x}_{z}_L', rbox((22, 9, 26), 2) + [x, y(x)-8, z], 'M_CarbonMatte', chart=32., lod=0))
    return out


def gills(sp):
    """Ten louvres on each pod shoulder, x 1560-2030, |y| 400-560."""
    V = B.body(sp)[0].P.reshape(-1, 3); V = V[(V[:, 0] > 1480) & (V[:, 0] < 2120) & (V[:, 1] > 330) & (V[:, 1] < 640) & (V[:, 2] > 400)]; out = []
    top = lambda x, y: float(V[np.argmin((V[:, 0]-x)**2 + (V[:, 1]-y)**2), 2])
    for i in range(10):
        x = 1566 + i*48; y0, y1 = 418 + i*7, 474 + i*7; a = [(x + 6*t, y0 + (y1-y0)*t, top(x + 6*t, y0 + (y1-y0)*t) + 1.5) for t in np.linspace(0, 1, 5)]; b = A(a) + [21, 4, 1.5]
        out += both(Patch(f'gill{i}_L', plate(ruled(a, b, 4), 3), 'M_Carbon', chart=32., lod=0, tol=.8), Patch(f'gill_slot{i}_L', ruled(A(a) + [12, 2, -.4], A(a) + [30, 6, -2.4], 3), 'M_Duct', lod=0, out=(1800, 500, -4000)))
    return out


def rear_details(sp):
    """Swan neck from the pillars to the actuator pod, and its rod to the flap."""
    wb = sp['wheelbase']; a = sp['rear_wing']['actuator']; X = np.linspace(wb+196, wb+300, 10)
    neck = plate(np.stack([np.column_stack([X + 26*(1-k), 0*X, 832 + (a['z']-14-832)*k + 0*X]) for k in np.linspace(0, 1, 8)], 1), 15)
    rod = tube([(wb+415, 0, a['z']-6), (wb+500, 0, 952), (wb+560, 0, 900)], 8, 10); lug = plate(ruled([(wb+530, 0, 878), (wb+585, 0, 890)], [(wb+545, 0, 916), (wb+572, 0, 918)], 4), 12)
    return [Patch('rw_neck', neck, 'M_Carbon', chart=32., lod=1, tol=.8), Patch('rw_rod', rod, 'M_CarbonMatte', chart=32., lod=0), Patch('rw_lug', lug, 'M_CarbonMatte', 'rw_flap', chart=32., lod=0)]


def mirrors(sp):
    """Housing that grows taller and sweeps back towards its outer end, set-in glass, blade stay with the nu mark, rear stay."""
    m = sp['mirrors']; a, b = map(A, m['ends']); K = np.linspace(0, 1, 22); rows = []
    for k in K:
        y, xf, xr, z0, z1 = a + (b-a)*k; e = np.sqrt(np.clip(1-abs(2*k-1)**9, .03, 1)); zm = (z0+z1)/2; h = (z1-z0)/2*(.82+.18*e)
        q = rounded([(xf, zm-4), (xf+14, zm+h*.93), (xr-2, zm+h), (xr, zm-h), (xf+22, zm-h*.9)], [16, 18, 4, 4, 20], 7, closed=True); q = np.vstack([q, q[:1]]); rows.append(np.column_stack([q[:, 0], np.full(len(q), y), q[:, 1]]))
    P = np.stack(rows); c0, c1 = P[:1].mean(1, keepdims=True), P[-1:].mean(1, keepdims=True); P = np.concatenate([np.repeat(c0, P.shape[1], 1), P, np.repeat(c1, P.shape[1], 1)]); out = [Patch('mirror_body_L', P, 'M_Livery', part='mirror_L', tol=.5)]
    def rear(k, f): y, xf, xr, z0, z1 = a + (b-a)*k; return (xr + 1.4, y, z0 + (z1-z0)*f)
    # the glass shows grey track above and the teal of our own pod below: the lower half is painted, the upper half reflects
    U = np.linspace(.965, .035, 12); cut = lambda k: np.interp(k, [0, .74, 1], [.42, .52, .80]); g = lambda lo, hi: A([[rear(k, lo(k) + (hi(k)-lo(k))*v) for k in U] for v in (0, .5, 1)]); far = (400, 580, 700)
    up = g(cut, lambda k: .93); out += [Patch('mirror_glass_L', up, 'M_Mirror', 'mirror_L', R.uv_quad(up), lod=0, out=far, tol=.3), Patch('mirror_glass_low_L', g(lambda k: .07, cut), 'M_Livery', part='mirror_glass_L', lod=0, out=far, tol=.3)]
    s = m['stay']; (y0, y1), (x0, x1), zf, zr, zb, th = s['y'], s['x'], s['z_front'], s['z_rear'], s['z_foot'], s['thick']; C = rounded([(y0-6, 0), (y0, 1), (y1-60, 1), (y1, 1.35)], [0, 26, 60, 0], 7)
    X = np.linspace(x0, x1, 14); top = np.interp(X, [x0, x1], [zf, zr]); f = np.clip((C[:, 1]), 0, 1); G = np.stack([np.column_stack([np.full(len(C), x), C[:, 0], zb + (z-zb)*C[:, 1]]) for x, z in zip(X, top)]); T = th*np.sqrt(np.clip(1-(2*np.linspace(0, 1, 14)-1)**4, .05, 1))
    G = G.transpose(1, 0, 2); N = grid_normals(G); N *= np.sign(N[len(N)//2, 7, 2]); out.append(Patch('nu_stay_L', cap(np.concatenate([G, (G - N*T[None, :, None])[:, ::-1], G[:, :1]], 1)), 'M_Livery', part='nu_stay_L', tol=.6))
    out.append(Patch('mirror_stay_L', sweep(resample(A(m['rear_stay']) + [sp['xc'], 0, 0], 6), superellipse(4.5, 20, 2, 12), up=(1, 0, 0)), 'M_CarbonMatte', chart=32., lod=0))
    y, xf, xr, z0, z1 = b; q = np.stack([np.column_stack([np.linspace(xf+18, xr-10, 4), np.full(4, y+1.2), np.full(4, z)]) for z in ((z0+z1)/2-9, (z0+z1)/2+9)]); out.append(Patch('side_light_L', q, 'M_SideLight', chart='unit', lod=0, out=(xf+30, 0, 700)))
    return both(*out)


def halo(sp):
    """Library halo; the ring is split along its top and bottom so that lettering for the outside does not land on the inside."""
    out = []
    for p in R.halo(sp):
        if p.name != 'halo_ring': out.append(p); continue
        P = p.P; N = grid_normals(P, cv=True); N = N*np.sign((N*(P-P.mean(1, keepdims=True))).sum()); n = P.shape[1]-1; s = P[len(P)*4//5]; m = P[len(P)//2]; jt = int(np.argmax(s[:n, 2])); jb = int(np.argmin(s[:n, 2])); w = (jb-jt) % n; j0 = [(jt+i) % n for i in range(w+1)]; j1 = [(jb+i) % n for i in range(n-w+1)]
        for j in (j0, j1): outer = m[j, 0].mean() < m[:n, 0].mean(); out.append(Patch('halo_ring_'+('out' if outer else 'in'), P[:, j], 'M_Livery', 'halo', part='halo' if outer else 'halo_in', N=N[:, j], tol=.6))
    return out


def intake_struts(sp):
    """The two struts that form an A inside the airbox mouth."""
    out = []
    for q in (1, -1): out.append(Patch(f'airbox_strut{q}', plate(np.stack([np.column_stack([np.linspace(1832, 1900, 5), np.full(5, q*y), np.full(5, z)]) for y, z in ((16, 1014), (34, 935), (54, 850))]), 6), 'M_CarbonMatte', chart=32., lod=1))
    return out


def light_frame(sp):
    """Yellow-green frame round the rear light."""
    f = sp['tail']['light_frame']; b = sp['tail']['box'][-1]; x = sp['wheelbase'] + b[0]; (w, h), e, z = f['size'], f['border'], f['z']
    L = [np.column_stack([np.full(len(q), x+dx), q + [0, z]]) for q, dx in ((rbox2(w, h, 26, 6), -6), (rbox2(w, h, 26, 6), 5), (rbox2(w-4, h-4, 24, 6), 7), (rbox2(w-2*e, h-2*e, 14, 6), 7), (rbox2(w-2*e, h-2*e, 14, 6), 1), (rbox2(4, 4, 1, 6), 1))]
    L = [np.vstack([q, q[:1]]) for q in L]; return [Patch('rear_frame', np.stack(L), 'M_Livery', part='rear_frame', lod=1, tol=.5, out=(x-400, 0, z))]


def wheel_badge(sp):
    """Plate with the team partner's mark on the top edge of the steering wheel."""
    o, W = wheel_frame(sp); return [Patch('wheel_badge', (rbox((112, 17, 5), 2) + [2, 92, 9]) @ W.T + o, 'M_Livery', 'steering_wheel', part='wheel_badge', lod=0, tol=.5)]


def tcam_pedestal(sp):
    """Wide tapering foot of the T-camera."""
    x = sp['xc'] + sp['details']['tcam']['x_dx']; C = A([(x+10, 0, 1000), (x-4, 0, 1040), (x-6, 0, 1078)]); w = superellipse(1, 1, 2.3, 26)
    return [Patch('tcam_foot', sweep(crom(C, 9), w, up=(1, 0, 0), scale=np.column_stack([np.interp(np.linspace(0, 1, 9), [0, .3, 1], [32, 20, 17]), np.linspace(74, 58, 9)])), 'M_Livery', part='tcam_foot', tol=.7, lod=1)]


def post(ps, sp):
    for p in ps:
        if p.name == 'cockpit_lip': p.part = 'cockpit_lip'                          # plain black, no side artwork on the rim
    return [p for p in ps if p.name != 'tcam_post']


car = build.Car(S, override={'front_wing': front_wing, 'boards': boards, 'mirrors': mirrors, 'halo': halo}, extra=[gills, rear_details, tcam_pedestal, wheel_badge, intake_struts, light_frame], post=post)
OUT = build.OUT; car.save_atlas(os.path.join(OUT, 'atlas.npz')); f = lambda n: os.path.join(OUT, n)
maps = {'M_Livery': f('mercedes_63_livery_1k.webp'), 'M_Livery_orm': f('livery_orm.webp'), 'M_Helmet': f('mercedes_63_helmet.webp')}; maps = {k: v for k, v in maps.items() if os.path.exists(v)}
for lod in map(int, (build.argv() or ['0,1,2'])[0].split(',')): car.export(lod, maps=maps)
car.manifest(DRIVERS, sources=['research/cars/mercedes/spec.json', 'research/cars/mercedes/dossier.md', 'research/cars/mercedes/photos/photos.csv', 'research/cars/regs/regs2026.md'],
 approximations=['Lengths and side outlines were read from photographs and video with fitted cameras, assuming a 3400 mm wheelbase: about 8 mm along the car, 5 mm in height, 15 mm in plan',
  'Not measured: underfloor, diffuser, hidden suspension points, wing section thickness and camber, inside of the sidepod inlets, brake ducts',
  'Rear flap hinge line and both flap angles are estimated from pictures', 'Paint colours are matched by eye to night video and photographs', 'Backs of both helmets and small print are approximate'])
print(car.size(), 'tolerances mm', car._tol, 'atlas', round(car.atlas_mm), 'mm')
