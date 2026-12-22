"""Williams FW48, Las Vegas 2026. tools/bl blender/cars/williams/build.py [-- lods]
Everything is written to blender/cars/williams/out/; tools/publish_car.py puts the finished set on the site."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', '..', 'lib'), HERE]
from f1base import spec, build, bodywork as B, running as R
from f1base.geom import *
import shape

S = spec.merge(spec.DEFAULT, shape.S)
_skin, _tracks, spec_merge = B.chassis_skin, B.body_tracks, spec.merge


def levelled(ps):
    """Shapes below that are drawn with studio heights, moved to the design frame like the tables in shape.py."""
    for p in ps: p.P[..., 2] -= shape.lev(p.P[..., 0])
    return ps


def chassis_skin(c, x, frac, inset=4.): return _skin(c, x, frac, 0.)


def body_tracks(spec):
    T = _tracks(spec); own = {k: A(v) for k, v in spec['body']['tracks'].items()}
    for k in ('ridge_side', 'ridge'):                                          # the top line lifts out of the cell just behind the opening
        q = T[k]; w = 0 if k == 'ridge' else 128; T[k] = np.vstack([q[q[:, 0] < 1735], [[x, w, z - shape.lev(x)] for x, z in ((1750, 779), (1800, 794), (1850, 800))], own[k]])
    return T


B.chassis_skin, B.body_tracks = chassis_skin, body_tracks
carbon = dict(mat='M_Carbon', chart=32.)


def boards(spec):
    """One tall board per side (ZOOX / KEEPER), its strip-like foot and the stay to the chassis; places from four Las Vegas photos."""
    out = []; b = shape.BOARD; X = np.unique(np.concatenate([np.linspace(655, 1353, 50), [894, 1165, 1190]])); y = prof(b['plan'], X); hi, bt = np.interp(X, *A(b['top']).T), prof(b['bottom'], X); t = np.linspace(0, 1, 14)
    M = np.stack([np.column_stack([X, y - 6*np.sin(k*np.pi), bt + (hi - bt)*k]) for k in t], 1); B.both(out, Patch('board1_L', plate(M, 9), 'M_Livery', part='board_L', tol=.8))
    for j, (dz, w) in enumerate(((-14, 40), (-42, 74))):                       # two thin strips under it
        x = np.linspace(646 - 6*j, 1350, 30); y = prof(b['plan'], x); z = prof(b['bottom'], x) + dz; k = np.linspace(0, 1, 5); q = np.sqrt(np.clip(np.minimum((x - x[0])/50, (x[-1] - x)/90), .04, 1))
        B.both(out, Patch(f'board_foot{j}_L', plate(np.stack([np.column_stack([x, y + 9 - w*q*c, z + 5*c]) for c in k], 1), 7), tol=.8, **carbon))
    B.both(out, Patch('board_brace_L', sweep(resample(A([[690, 890, 366], [690, 236, 350]]), 6), superellipse(7, 16, 2.2, 14), up=(1, 0, 0)), lod=1, **carbon))
    le = []
    for j in range(5):                                                         # floor leading edge devices under the sidepod front
        y0 = 330 + j*62; M = np.stack([crom([(1046 - j*4, y0 + 24, z), (1120, y0 + 5, z), (1218, y0 - 7, z)], 12) for z in np.linspace(76, 168 - j*8, 5)], 1); B.both(le, Patch(f'le_vane{j}_L', plate(M, 6), lod=0, **carbon))
    return out + levelled(le)


def halo(spec):
    """Library halo with the flat, slightly tilted front band of the Williams fairing (its lettering faces the T-camera), split along its top and bottom so that
    lettering for the outside does not land on the inside (split as in blender/cars/mercedes/build.py)."""
    out = []
    for p in R.halo(spec):
        if p.name == 'halo_strut':
            a = A(spec['halo']['arch']); c = crom(np.column_stack([a[:, 0], 0*a[:, 0], a[:, 1]]), 40); u = np.linspace(0, 1, len(c)); h, w, e = [prof(np.column_stack([np.linspace(0, 1, len(a)), a[:, k]]), u) for k in (2, 3, 4)]
            t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.column_stack([-t[:, 2], 0*u, t[:, 0]]); rows = []
            for k in range(len(c)): q = superellipse(1, 1, e[k], 32); rows.append(c[k] + q[:, :1]*h[k]*n[k] + q[:, 1:]*w[k]*A([0, 1, 0]))
            out.append(Patch('halo_strut', np.stack(rows), 'M_Livery', 'halo', part='halo', tol=.5)); continue
        if p.name != 'halo_ring': out.append(p); continue
        P = p.P[:, :-1]; n = P.shape[1]; c = P.mean(1); t = np.gradient(c, axis=0); h = np.column_stack([t[:, 1], -t[:, 0]]); h /= np.linalg.norm(h, axis=1)[:, None]; h *= np.sign(((c[:, :2] - c[len(c)//2, :2] - [260, 0])*h).sum(1))[:, None]
        d = P - c[:, None]; u = (d[..., :2]*h[:, None]).sum(-1); v = d[..., 2]; hw, hv = abs(u).max(1)[:, None], abs(v).max(1)[:, None]; f = np.clip((285 - abs(c[:, 1]))/120, 0, 1)[:, None]; f = f*f*(3 - 2*f)
        a, b = u/hw, v/hv; k = (abs(a)**2.6 + abs(b)**2.6)**(1/2.6)/np.maximum((abs(a)**(2.6 + 1.8*f) + abs(b)**(2.6 + 1.8*f))**(1/(2.6 + 1.8*f)), 1e-6); u, v = u*k, v*k; g = np.radians(11)*f
        q = u*np.cos(g) - v*np.sin(g); v = u*np.sin(g) + v*np.cos(g); P = c[:, None] + np.concatenate([q[..., None]*h[:, None], v[..., None]], -1)
        P = np.concatenate([P, P[:, :1]], 1); N = grid_normals(P); e = (N[:, 0] + N[:, -1]); N[:, 0] = N[:, -1] = e/np.linalg.norm(e, axis=1)[:, None]; N *= np.sign((N[:, :-1]*(P[:, :-1] - c[:, None])).sum())
        m = P.mean(0); top = int(P[len(P)//2, :n, 2].argmax()); bot = int(P[len(P)//2, :n, 2].argmin()); i, j = sorted((top, bot)); J1, J2 = np.arange(i, j+1), np.concatenate([np.arange(j, n), np.arange(0, i+1)])
        for J in (J1, J2): front = P[len(P)//2, J, 0].mean() < c[len(P)//2, 0]; out.append(Patch('halo_ring_' + ('out' if front else 'in'), P[:, J], 'M_Livery', 'halo', part='halo' if front else 'halo_in', N=N[:, J], out='keep', tol=.6))
    return out


def pod_louvres(spec):
    """Six cooling louvres cut into the black channel on top of each sidepod (seen from above in the race, car 55)."""
    out = []; T = B.body_tracks(spec)
    for j in range(6):
        x = 1540 + j*84; a, b = prof(T['pod_in'][:, [0, 1]], [x])[0] + 24, prof(T['pod_top'][:, [0, 1]], [x])[0] - 60; za, zb = prof(T['pod_in'][:, [0, 2]], [x])[0] + 3, prof(T['pod_top'][:, [0, 2]], [x])[0] - 9
        lead = np.linspace([x, a, za], [x + 14, b, zb], 10); M = np.stack([lead + A([s*46, 0, 7*np.sin(s*np.pi*.5) - 3]) for s in np.linspace(0, 1, 6)], 1); B.both(out, Patch(f'pod_louvre{j}_L', plate(M, 3), 'M_CarbonMatte', chart=32., lod=0, tol=.8))
    return out


def airbox_struts(spec):
    """The two struts in the inlet mouth that form a V (roll hoop)."""
    out = []; s = spec['airbox']['stations'][0]; x = s[0] + 34
    B.both(out, Patch('airbox_strut_L', sweep(resample(A([[x, 22, s[1] - 10], [x + 6, 62, s[2] + 10]]), 8), superellipse(6, 26, 2.2, 12), up=(1, 0, 0)), 'M_CarbonMatte', chart=32., lod=1))
    return out


def tcam_blade(spec):
    """Raked blade that carries the T-camera (replaces the library's slim post)."""
    a = np.linspace([1838, 0, 1030], [2010, 0, 1030], 22); b = np.linspace([1902, 0, 1112], [2004, 0, 1112], 22); th = 21*np.sqrt(np.clip(np.sin(np.linspace(.10, np.pi*.96, 22)), .05, 1))[:, None]*np.ones((1, 9))
    return levelled([Patch('tcam_blade', plate(ruled(a, b, 9), th), 'M_CarbonMatte', 'tcam_housing', chart=32.)])


def wheel(spec, axle='front', side='L'):
    """Race-weekend wheels, from the Las Vegas photos: a rounded ring, inside it a shallow closed dish at the front and a deep closed bowl with a few
    thin ribs at the rear (depths from the parallax in lv23_side_left.jpg: about 24 and 85 mm behind the ring). Closed, so nothing behind them is built."""
    a0 = spec['wheels'][axle]['rim_w']/2 - 30; front = axle == 'front'; ps = [p for p in R.wheel(spec, axle, side) if not p.name.startswith(('spoke', 'cover')) and p.name not in ('rim_disc', 'hub')]
    ring = [(a0-2, 237), (a0+3, 228), (a0-3, 218), (a0+1, 211), (a0+12, 204), (a0+16, 188), (a0+12, 172), (a0+1, 166)]
    dish = [(a0-14, 162), (a0-17, 150), (a0-19, 110), (a0-19, 84), (a0-13, 79), (a0-6, 72), (a0-8, 62), (a0-24, 54), (a0-30, 40)] if front else [(a0-20, 163), (a0-44, 156), (a0-61, 140), (a0-68, 112), (a0-70, 84), (a0-64, 79), (a0-58, 70), (a0-60, 61), (a0-72, 54), (a0-76, 40)]
    q = Patch('cover', revolve(crom(ring + dish, 60), 73), 'M_Livery', 'wheel', 'livery', cu=True, tol=.5); q.part = 'cover' if front else 'bowl'; ps.append(q)
    if not front:
        for p in ps:
            if p.name in ('nut', 'axle_end'): p.P[..., 1] -= 46*(1 if p.P[..., 1].mean() > 0 else -1)
        C = crom([(0, a0-66, 82), (0, a0-63, 116), (0, a0-54, 142), (0, a0-38, 156)], 9)
        for j, d in enumerate((35, 70, 215, 250)): ps.append(Patch(f'rib{j}', sweep(C, superellipse(2.6, 3.2, 2, 8), up=(0, 1, 0)), 'M_Metal', 'wheel', lod=0, tol=1.).xf(rot('y', d)))
    return ps


def lap(p, c, step=4., fade=190.):
    """The engine cover butts against the survival cell at x_end: its skin is first drawn onto the cell's section, then its front edge
    runs `step` mm under the cell, which leaves a fine panel gap. Ahead of that there is no second skin."""
    xe = c['x_end']; x = p.P[:, 0, 0]; new = np.unique(np.concatenate([x[abs(x - xe) > 7], [xe - 30, xe - 1, xe + 3]])); P = np.stack([np.stack([np.interp(new, x, p.P[:, j, k]) for k in range(3)], -1) for j in range(p.P.shape[1])], 1)
    H, _ = B.chassis_half(c, np.minimum(new, xe)); n = P.shape[1]; half = n//2 + 1; on = np.zeros((len(new), n))

    def near(q, h):                                                            # nearest points on the cell's half section
        a, d = h[:-1, 1:], np.diff(h[:, 1:], axis=0); t = np.clip(((q[:, None] - a)*d).sum(-1)/np.maximum((d*d).sum(-1), 1e-9), 0, 1); g = a + d*t[..., None]; e = np.hypot(*np.moveaxis(q[:, None] - g, -1, 0)); k = e.argmin(1); return g[np.arange(len(q)), k], e.min(1)
    ie = int(np.argmin(abs(new - xe - 3))); q = P[ie, :half, 1:]; g, e = near(q, H[ie]); up = int(np.where(e < 22)[0][0]); w = np.clip((np.arange(half) - up + 5)/5, 0, 1); w = w*w*(3 - 2*w); vec = (g - q)*w[:, None]
    for i, v in enumerate(new):
        q = P[i, :half, 1:]
        if v <= xe: g, _ = near(q, H[i]); D = (g - q)*(np.arange(half) >= up)[:, None]; k = w if v > xe - 60 else 1.*(w >= 1); D = (g - q)*k[:, None]; on[i, :half] = w
        else: f = np.clip((v - xe)/fade, 0, 1); D = vec*(1 - f*f*(3 - 2*f))
        P[i, :half, 1:] += D; m = np.arange(half - 1); P[i, n-1-m, 1:] = P[i, m, 1:]*[-1, 1]
    on[:, n - half + 1:] = on[:, :half-1][:, ::-1]; N = grid_normals(P); N *= np.sign((N[..., 1]*P[..., 1]).sum()); P -= N*(on*step)[..., None]*(new < xe)[:, None, None]
    m = (on >= .999) & (new < xe - 25)[:, None]; p.P, p._N = P, N; p.skip = m[:-1, :-1] & m[1:, :-1] & m[:-1, 1:] & m[1:, 1:]; p.keep_u = tuple(p.keep_u) + tuple(int(np.argmin(abs(new - v))) for v in (xe - 30, xe - 1, xe + 3)); p.keep_v = tuple(p.keep_v) + (up, n - 1 - up)


def front_wing(spec):
    """Library front wing with the raced car's ends: the endplate is S-curved (foot outboard, middle and top inboard), the wing elements follow it, the
    footplate is flat with a round hump near its outer edge, and the winglet is a narrow, nearly level blade."""
    ps = R.front_wing(spec); f = spec['front_wing']; ye = lambda x: prof(f['endplate']['y'], np.clip(x, *A(f['endplate']['y'])[[0, -1], 0])); smooth = lambda k: k*k*(3 - 2*k)
    at = lambda x, z: ye(x) + np.interp(z, *A(shape.EP_BEND).T)*np.interp(x, *A(shape.EP_FADE).T)
    for p in ps:
        s = np.sign(p.P[..., 1]); y = abs(p.P[..., 1]); x, z = p.P[..., 0], p.P[..., 2]
        if p.name.startswith('fw_endplate'): p.P[..., 1] = s*(y - ye(x) + at(x, z))
        elif p.name.startswith('fw_diveplane'): y1 = f['diveplane']['y1']; k = np.clip((y - ye(x))/(y1 - ye(x)), 0, 1); p.P[..., 1] = s*(at(x, z) - 4 + (y1 - at(x, z) + 4)*k)
        elif p.name.startswith('fw_footplate'):
            yo = prof(f['footplate']['plan'], x); on = smooth(np.clip((x + 960)/90, 0, 1)); h = 22*(1 - np.cos(2*np.pi*np.clip((y - 742)/186, 0, 1))); edge = np.clip(1 - (yo - y)/26, 0, 1)**2
            p.P[..., 2] += (h - 12*edge)*on; p.P[..., 1] = s*(y + 6*np.clip(1 - (y - ye(x))/90, 0, 1))
        elif p.name[:3] in ('fw0', 'fw1', 'fw2'): p.P[..., 1] = s*np.where(y > 430, 430 + (y - 430)*(at(x, z) - 3 - 430)/222, y)
        p._N = None
    out = []; B.both(out, Patch('fw_adjuster_L', plate(ruled([(-690, 452, 232), (-548, 446, 262)], [(-606, 447, 284), (-566, 445, 290)], 5), 9), 'M_Carbon', chart=32., tol=.8, lod=1),     # flap adjuster on each side, with its yellow tag (LV)
                          Patch('fw_adjuster_tag_L', rbox((22, 18, 32), 8) + [-579, 441, 302], 'M_Livery', part='fw_tag', lod=0))
    B.both(out, Patch('fw_rod_L', sweep(crom([(-781, 74, 92), (-782, 76, 132), (-784, 86, 152), (-790, 98, 146), (-794, 104, 126)], 14), superellipse(6, 6, 2, 10), up=(1, 0, 0)), 'M_Metal', lod=0))      # hooked rod of the flap mechanism beside the nose
    return ps + out


def tcam_eyes(p):
    """The camera housing as raced (LV): dark ends beside the coloured middle and three tapered stubs on top."""
    y = p.P[..., 1].mean(1); o = np.argsort(y); P = p.P[o]; y = y[o]; cut = np.array([-96, 96]); Y = np.unique(np.round(np.concatenate([y, cut]), 2)); Q = np.stack([np.stack([np.interp(Y, y, P[:, j, k]) for k in range(3)], -1) for j in range(P.shape[1])], 1)
    out = [Patch(f'tcam{i}', Q[m], c, 'tcam_housing', out=tuple(Q.reshape(-1, 3).mean(0)), tol=p.tol, **({'chart': 32.} if c == 'M_CarbonMatte' else {})) for i, (m, c) in enumerate(((Y <= -96, 'M_CarbonMatte'), ((Y >= -96) & (Y <= 96), 'M_TCam'), (Y >= 96, 'M_CarbonMatte')))]
    V = Q.reshape(-1, 3); x0 = V[:, 0].min()
    for j, (dx, yy) in enumerate(((42, -46), (44, 43), (128, 8))):
        d = np.hypot(V[:, 0] - x0 - dx, V[:, 1] - yy); z = V[d < 26, 2].max() if (d < 26).any() else V[np.argsort(d)[:12], 2].max(); k = np.linspace(-5, 35, 7); r = np.interp(k, [-5, 3, 35], [13, 11, 5]); n = superellipse(1, 1, 4, 17); out.append(Patch(f'tcam_eye{j}', np.stack([np.column_stack([x0 + dx + q*n[:, 0]*1.2 + .12*h, yy + q*n[:, 1], np.full(len(n), z + h)]) for q, h in list(zip(r, k)) + [(.01, 35)]]), 'M_CarbonMatte', 'tcam_housing', chart=32., lod=0))
    return out


def faces(p, xf, top):
    """A flat, upright face stands on each side of the headrest (LV): the long ramp of the cell's shoulders is pressed together at xf, with everything that is fixed to it."""
    old = [-9e3, 1380, 1400, 1422, 1576, 1598, 1660, 9e3]; new = [-9e3, 1380, xf - 24, xf - 10, xf + 12, xf + 26, 1660, 9e3]; P = p.P; x, y, z = P[..., 0], abs(P[..., 1]), P[..., 2]; smooth = lambda k: k*k*(3 - 2*k)
    if p.name == 'headrest': P[..., 2] += (prof(top, np.interp(x, new, old).ravel()) - prof(top, x.ravel())).reshape(x.shape); p._N = None; return
    P[..., 0] += (np.interp(x, old, new) - x)*smooth(np.clip((286 - y)/46, 0, 1))*smooth(np.clip((z - 560)/50, 0, 1)); p._N = None


def post(ps, spec):
    ps = [p for p in ps if p.name != 'tcam_post' and not p.name.startswith('tcam_fin')]; h = next(p for p in ps if p.name == 'tcam'); ps = [p for p in ps if p is not h] + tcam_eyes(h)
    q = spec['tail']['box'][-1]; dz = (q[2] + q[3])/2 - 356                     # the lamp sits in the middle of this car's higher crash structure
    x, y = spec['details']['pitot'][0]; z = spec['details']['pitot_top']; z0 = float(prof(spec['chassis']['top'], [x])[0]) - 4; ps = [p for p in ps if not p.name.startswith('pitot')]
    ps += [Patch('pitot_rod', sweep(crom([(x + 8, y, z0), (x + 6, y, z - 60), (x + 2, y, z - 12), (x - 10, y, z), (x - 48, y, z + 1)], 18), superellipse(3.2, 3.2, 2, 10), up=(0, 1, 0)), 'M_Metal', lod=0)]      # one bent rod, open end forward (LV)
    x, y, h = spec['details']['antennas'][0]; z = float(prof(spec['chassis']['top'], [x])[0]) + h; ps.append(Patch('aerial_tip', tube([(x + 6, y, z - 20), (x + 8, y, z)], 2.4, 8), 'M_CarbonMatte', chart=32., lod=0))
    for p in ps:
        if p.name == 'body': lap(p, spec['chassis'])
        if p.name in ('chassis', 'cockpit_lip', 'cockpit_liner', 'tub', 'headrest'): faces(p, spec['cockpit']['face_x'], spec['chassis']['top'])
        if p.name.startswith(('torso', 'belt', 'buckle', 'hans')): p.P[..., 0] -= 45      # the driver sits closer to the wheel than the library's
        if p.name.startswith('mirror_body'):                                   # outer end rounded in plan (LV)
            y0, y1 = spec['mirrors']['y']; k = np.clip((abs(p.P[..., 1]) - y1 + 62)/62, 0, 1); x0 = p.P[..., 0].min(1, keepdims=True); f = 1 - np.clip((p.P[..., 0] - x0)/80, 0, 1); p.P[..., 0] += 46*k**2.6*f; p._N = None
        if p.name.startswith('airbox') and p.node == 'body': p.node = 'tcam_housing'      # hidden only in the T-camera view: in the race footage the airbox is never in the picture
        if p.name in ('rain_light', 'rear_cam'): p.P[..., 2] += dz; p.out = (0, 0, 356 + dz)
        if p.name.startswith('susp_front_upper0'): p.mat, p.part, p.chart = 'M_Livery', 'wishbone', 'livery'
        if p.name.startswith('mirror_stalk'): p.mat, p.part, p.chart = 'M_Livery', 'stay_' + p.name[-1], 'livery'
        if p.name == 'inlet_lip_L' or p.name == 'inlet_lip_R': p.part = 'inlet_lip'
    return ps


class Car(build.Car):
    def meshes(s, *a, **k):
        objs = super().meshes(*a, **k); import bpy
        for o in bpy.data.objects:
            if o.name.startswith('cam_tcam'): o['yawDeg'] = S['details']['tcam']['yaw']      # the race camera looks slightly to the right; the library writes pitch and fov only
        return objs


def car(): return Car(S, override={'boards': boards, 'halo': halo, 'front_wing': front_wing}, extra=[pod_louvres, airbox_struts, tcam_blade], post=post, wheel=wheel)


if __name__ == '__main__':
    c = car(); OUT = A_ = build.OUT; c.save_atlas(os.path.join(OUT, 'atlas.npz'))
    maps = {'M_Livery': f'{A_}/williams_55_livery_1k.webp', 'M_Livery_orm': f'{OUT}/livery_orm.webp', 'M_Helmet': f'{A_}/williams_55_helmet.webp'}; maps = {k: v for k, v in maps.items() if os.path.exists(v)}
    for lod in map(int, (build.argv() or ['0,1,2'])[0].split(',')): c.export(lod, maps=maps)
    c.manifest({'23': {'tcam': 'black', 'helmet': 'williams_23_helmet.webp', 'numberColor': '#ffffff'}, '55': {'tcam': 'yellow', 'helmet': 'williams_55_helmet.webp', 'numberColor': '#ffffff'}},
               sources=['williamsf1.com Las Vegas 2026 photos and livery release', 'Official Las Vegas 2026 race and qualifying video', 'FIA 2026 car presentation submissions', 'research/cars/williams/dossier.md'],
               approximations=['Surfaces are measured from photographs, not CAD: outlines to about 10 to 30 mm', 'Cross-sections between the visible edges, wing sections and angles are estimated', 'Body heights are levelled from the studio car to the common ride height', 'Floor underside, diffuser and brake ducts are generic 2026 shapes', 'The opening angle of the rear flap is read from one photo, to about 10 degrees'])
    print(c.size(), 'tolerances', c._tol, 'atlas', round(c.atlas_mm), 'mm')
