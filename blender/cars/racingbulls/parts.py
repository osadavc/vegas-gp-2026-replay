"""Parts of the VCARB 03 that the shared library does not have, or that differ on this car."""
import numpy as np
from f1base import bodywork as B, running as R
from f1base.geom import *

carbon = dict(mat='M_Carbon', chart=32.); matte = dict(mat='M_CarbonMatte', chart=32.)


def both(out, *ps):
    for p in ps: out += [p, p.mirror()]


def wheel(spec, axle='front', side='L'):
    """Closed white wheel cover: white rim ring, deep dark band, plain shallow disc, conical gold nut."""
    drop = ('cover', 'rim_disc', 'spoke', 'hub', 'nut', 'axle_end', 'rim_lip'); out = [p for p in R.wheel(spec, axle, side) if not p.name.startswith(drop)]; hw = spec['wheels'][axle]['rim_w']/2
    ring = rounded([(hw-18, 236), (hw-9, 247), (hw, 247.5), (hw, 238), (hw-10, 228), (hw-46, 221), (hw-52, 190), (hw-48, 163), (hw-30, 158), (hw-25, 150), (hw-28, 100), (hw-34, 40), (hw-34, 0)], [0, 5, 3, 3, 6, 10, 10, 8, 5, 5, 60, 6, 0], 5)
    c = Patch('cover', revolve(ring, 97), 'M_Livery', 'wheel', 'livery', cu=True, tol=.5); c.part = 'cover'
    nut = revolve(rounded([(hw-36, 36), (hw-20, 34), (hw-14, 27), (hw+4, 20), (hw+14, 9), (hw+15, 0)], [0, 4, 4, 5, 4, 0], 4), 49); return out + [c, Patch('nut', nut, 'M_Exhaust', 'wheel', cu=True, tol=.6, lod=1)]


def rear_pod(spec):
    """Capsule-shaped actuator pod on the centreline, on the mainplane, ahead of the flip-over flap."""
    t = np.linspace(0, 1, 34); X = np.interp(t, [0, 1], [3572, 3962]); hw = pchip(A([0, .05, .2, .5, .8, .95, 1]), A([14, 34, 46, 54, 54, 44, 30]), t); zt = pchip(A([0, .06, .2, .45, .75, 1]), A([942, 974, 990, 987, 970, 952]), t); zb = pchip(A([0, .1, .4, .75, 1]), A([926, 902, 886, 886, 906]), t)
    P = sweep(np.column_stack([X, 0*X, (zt+zb)/2]), superellipse(1, 1, 2.3, 32), scale=np.column_stack([hw, (zt-zb)/2])); P = np.concatenate([np.repeat(P[:1].mean(1, keepdims=True), P.shape[1], 1), P, np.repeat(P[-1:].mean(1, keepdims=True), P.shape[1], 1)])
    st = np.stack([np.column_stack([np.linspace(3690-20*k, 3830+14*k, 12), 0*np.arange(12), np.full(12, 812 + (920-812)*k)]) for k in np.linspace(0, 1, 6)], 1)
    return [Patch('rw_actuator', P, part='rw_actuator', lod=2, **matte), Patch('rw_actuator_strut', plate(st, 16), lod=1, **matte)]


def airbox(spec):
    """Boxy intake with a thin yellow lip (nearly full width in the photos) that turns into the rounder library section behind the roll hoop."""
    a = spec['airbox']; S = A(a['stations']); X = np.linspace(S[0, 0], S[-1, 0], 46); q = pchip(S[:, 0], S[:, 1:], X); rows = []
    for x, (zt, zb, wt, wb) in zip(X, q):
        h = zt - zb; k = np.clip((x-X[0]-30)/200, 0, 1); k = k*k*(3-2*k)
        lib = resample(rounded([(0, zb), (wb, zb+2), (wt, zb+h*.62), (wt*.74, zt-3), (0, zt)], [0, min(40, h*.3), h*.42, h*.34, 0], 9), 44); box = resample(rounded([(0, zb), (wb, zb+2), (wt, zt-5), (0, zt)], [0, 34, 36, 0], 9), 44); half = box + (lib-box)*k
        sh = a['rake'] * ((half[:, 1]-zb)/h - .5) * 2 * np.clip(1-(x-X[0])/220, 0, 1); rows.append(np.column_stack([x - sh, half]))
    F = full_section(np.stack(rows)); c = F[0].mean(0); N = grid_normals(F); sgn = 1 if ((F[:3]-c)*N[:3]).sum() > 0 else -1; out = [Patch('airbox', F, 'M_Livery', part='airbox', out=[X.mean(), 0, S[:, 1:3].mean()], tol=.7)]
    L = rolled_edge(F, 'u0', a['lip'], 0, n=6, inset=sgn); out.append(Patch('airbox_lip', L, 'M_Livery', part='airbox', out=[X[0]+60, 0, c[2]], tol=.7)); D = [L[-1]] + [L[-1]*[1, 0, 0] + A([a['depth']*k, 0, 0]) + (c + (L[-1]-c)*(1-.3*k))*[0, 1, 1] for k in (.2, .6, 1.)]
    D.append(np.repeat(D[-1].mean(0)[None], len(D[-1]), 0)); out.append(Patch('airbox_duct', np.stack(D), 'M_Duct', out='in', tol=2, lod=1))
    for s in (-1, 1): out.append(Patch(f'airbox_strut{s}', plate(ruled([(1800, s*50, 996), (1890, s*50, 996)], [(1822, s*36, 856), (1900, s*36, 856)], 5), 8), lod=1, **matte))   # two struts split the intake
    return out


def pitot(spec):
    """Tall pitot mast in front of the number: white foot, thin stem, tube to the front."""
    X = np.linspace(-154, -100, 10); foot = np.stack([np.column_stack([X - 6*k, 0*X, 594 + 84*k*np.clip(np.sin(np.linspace(.5, 2.6, 10)), 0, 1)**.4]) for k in np.linspace(0, 1, 5)], 1)
    return [Patch('pitot_foot', plate(foot, 12), 'M_Livery', part='pitot_foot', lod=1), Patch('pitot_stem', tube([(-130, 0, 670), (-142, 0, 770), (-150, 0, 828)], 5, 8), 'M_Metal', lod=0), Patch('pitot_tube', tube([(-150, 0, 826), (-172, 0, 834), (-262, 0, 832)], 4, 8), 'M_Metal', lod=0)]


def nose_legs(spec):
    """The black nose tip stands on the mainplane on two broad legs with an opening between them."""
    out = []; sec = superellipse(1, 1, 3.2, 30); C = crom([(-1132, 84, 214), (-1150, 92, 172), (-1160, 104, 128), (-1160, 108, 118)], 14); t = np.linspace(0, 1, 14)
    both(out, Patch('nose_leg_L', sweep(C, sec, scale=np.column_stack([np.interp(t, [0, 1], [27, 36]), np.interp(t, [0, 1], [92, 112])]), up=(1, 0, 0)), 'M_Carbon', chart=32., tol=.8, lod=1)); return out


def fw_side(spec):
    """Rear fence on the footplate and the two slot-gap fairings with a yellow ring."""
    out = []; X = np.linspace(-625, -440, 20); t = np.linspace(0, 1, 20); M = np.stack([np.column_stack([X, 756 + 26*t + 8*k, 104 + 76*k*np.clip(np.minimum(t*9, 1), 0, 1)**.4]) for k in np.linspace(0, 1, 6)], 1); both(out, Patch('fw_fence_L', plate(M, 6), lod=1, **carbon))
    X = np.linspace(-1030, -770, 26); t = np.linspace(0, 1, 26); lo = np.interp(X, [-1030, -960, -770], [176, 190, 214]); hi = lo + 74*np.clip(np.sin(np.pi*np.clip(t*.92+.05, 0, 1)), .02, 1)**.55; yy = np.interp(X, [-1030, -770], [366, 392])
    M = np.stack([np.column_stack([X, yy, lo + (hi-lo)*k]) for k in np.linspace(0, 1, 8)], 1); both(out, Patch('fw_bracket_L', plate(M, 15), lod=1, **matte))
    ring = superellipse(9, 15, 3, 25); a, b = (np.column_stack([np.full(len(ring), 0.), ring[:, 0]*k, ring[:, 1]*k]) for k in (1., .62)); both(out, Patch('fw_ring_L', np.stack([a, b]) + [-1016, 367, 218], 'M_Livery', part='rear_frame', lod=0, out=(9000, 367, 218), double=True)); return out


def boards(spec):
    """Las Vegas floor board: rounded plate with the yugo disc, a narrow plate behind it, three slats, a foot and the stay to the chassis."""
    out = []; DX, DZ = -46, 22; pl = A([[686, 874], [820, 866], [884, 852], [1100, 806], [1300, 754], [1405, 728]]); live = dict(mat='M_Livery', part='board_L', tol=.8)
    def slab(name, x0, x1, lo, hi, dy=0, lean=10, r=0, th=6, n=30, **k):
        X = np.linspace(x0, x1, n); l, h = prof(lo, X) if np.ndim(lo) else np.full(n, float(lo)), prof(hi, X) if np.ndim(hi) else np.full(n, float(hi))
        if r: q = np.clip(1 - np.minimum(X-x0, x1-X)/r, 0, 1); c = r*(1-np.sqrt(1-q*q)); l, h = l+c, h-c
        M = np.stack([np.column_stack([X + DX, prof(pl, X) + dy - lean*(1-u) - 6*np.sin(np.pi*u), l + (h-l)*u + DZ]) for u in np.linspace(0, 1, 9)], 1); both(out, Patch(name, plate(M, th), **{**live, **k}))
    slab('board_plate_L', 686, 817, 127, 388, 6, r=26, th=9); slab('board_post_L', 822, 880, 125, 400, -8, r=10, th=7)
    slab('board_top_L', 884, 1390, [[884, 262], [1290, 270], [1390, 284]], [[884, 384], [1005, 381], [1040, 373], [1085, 349], [1125, 340], [1190, 338], [1225, 322], [1250, 314], [1290, 307], [1390, 289]], n=44)
    slab('board_mid_L', 884, 1400, [[884, 182], [1400, 202]], [[884, 254], [1400, 276]]); slab('board_low_L', 884, 1405, [[884, 140], [1405, 154]], [[884, 176], [1405, 194]], lod=1)
    X = np.linspace(676, 1440, 34); t = np.linspace(0, 1, 34); y = prof(pl, np.clip(X, 686, 1405)); wd = 124*np.sin(np.pi*np.clip(t*1.1+.06, 0, 1))**.4
    M = np.stack([np.column_stack([X + DX, y + 26*(1-t) - wd*k, 84 + 26*(2*k-.9)**2 + 22*np.clip(1-t*7, 0, 1)**2]) for k in np.linspace(0, 1, 10)], 1); both(out, Patch('board_foot_L', plate(M, 9), tol=.8, **carbon))
    both(out, Patch('board_brace_L', sweep(resample(A([(752+DX, 868, 446), (752+DX, 246, 332)]), 6), superellipse(8, 21, 2.2, 14), up=(1, 0, 0)), lod=1, **carbon))
    for j in range(5): y = 330 + j*62; M = np.stack([crom([(1050 - j*4, y+22, zz), (1120, y+4, zz), (1215, y-6, zz)], 12) for zz in np.linspace(60, 150-j*8, 5)], 1); both(out, Patch(f'le_vane{j}_L', plate(M, 6), lod=0, **carbon))
    return out


def fairing(spec):
    """Black and navy fairing that carries the halo foot into the engine cover."""
    C = crom([(1540, 296, 730), (1680, 300, 734), (1790, 300, 734), (1860, 294, 730), (1896, 288, 727)], 24); t = np.linspace(0, 1, 24); s = np.column_stack([np.interp(t, [0, .15, .6, .9, 1], [14, 32, 34, 14, 2]), np.interp(t, [0, .15, .6, .9, 1], [14, 26, 26, 12, 2])])
    out = []; both(out, Patch('fairing_L', cap(sweep(C, superellipse(1, 1, 2.4, 26), scale=s)), 'M_Livery', part='fairing_L', tol=.7)); return out


def tail_end(spec):
    """Dark cooling exit on both sides of the exhaust and the neon frame around the rear light."""
    e = superellipse(1, 1, 3, 41); D = np.stack([np.column_stack([np.full(len(e), 3112.), e[:, 0]*218*k, 470 + e[:, 1]*92*k]) for k in (1, .8, .4, 0.)]); D[..., 0] = np.linspace(3114, 3060, 4)[:, None]
    q = spec['tail']['box'][-1]; x = spec['wheelbase'] + q[0]; r = lambda w, h, c: np.vstack([rbox2(w, h, c)]*1)
    F = np.stack([np.column_stack([np.full(len(o), x+d), o[:, 0], o[:, 1] + (q[2]+q[3])/2]) for o, d in ((r(118, 150, 24), -1), (r(118, 150, 24), 5), (r(100, 132, 18), 5), (r(100, 132, 18), -4))])
    return [Patch('exit_core', D, 'M_Duct', out=(9000, 0, 470), tol=1.5, lod=1, double=True), Patch('rear_frame', F, 'M_Livery', part='rear_frame', out=(x-60, 0, (q[2]+q[3])/2), tol=.7, lod=1, double=True)]


def neck(spec):
    """Yellow base that carries the airbox down to the headrest and the cockpit sides."""
    X = np.linspace(1700, 1930, 40); zt = prof([[1700, 790], [1738, 812], [1766, 846], [1800, 850], [1870, 854], [1930, 848]], X); w = prof([[1700, 144], [1768, 150], [1850, 180], [1930, 206]], X); zb = prof([[1700, 752], [1930, 764]], X); a = np.linspace(0, np.pi, 41)
    P = np.stack([np.column_stack([np.full(41, x), ww*np.sign(np.cos(a))*abs(np.cos(a))**.45, b + (z-b)*np.sin(a)**.45]) for x, z, b, ww in zip(X, zt, zb, w)]); P = np.concatenate([np.repeat(A([[[1694, 0, 750]]]), 41, 1), P]); return [Patch('airbox_neck', P, 'M_Livery', part='airbox', out=(1840, 0, 700), tol=.8)]


def side_pads(spec):
    """White faces of the cockpit side padding with the Mobil mark, one each side of the helmet."""
    out = []; y = np.linspace(150, 252, 12); t = np.linspace(0, 1, 8); z0 = prof(spec['chassis']['top'], [1360.])[0] - 14
    both(out, Patch('side_pad_L', np.stack([np.column_stack([1356 + 94*t + 26*max(0, (v-215)/37)**2, np.full(8, v), z0 + (752 - 14*max(0, (v-215)/37)**2 - z0)*np.sin(t*np.pi/2)**1.05]) for v in y], 1), 'M_Livery', part='side_pad_L', out=(9000, 200, 730), tol=.5, lod=1, double=True)); return out


def mirrors(spec):
    """Library mirrors on this car's broad, wing-like arms (chord about 100 mm where they meet the chassis)."""
    ps = [p for p in R.mirrors(spec) if not p.name.startswith('mirror_stalk')]; C = crom(A(spec['mirrors']['stalk']) + [spec['xc'], 0, 0], 16)
    both(ps, Patch('mirror_stalk_L', sweep(C, superellipse(1, 1, 2, 18), up=(1, 0, 0), scale=np.column_stack([np.linspace(8, 7, 16), np.linspace(50, 38, 16)])), 'M_Livery', part='mirror_L', tol=.6, lod=1)); return ps


def tcam_base(spec):
    """Broad black blade under the T-camera, with the tall antennas behind it."""
    C = A([(1880, 0, 1006), (1884, 0, 1040), (1888, 0, 1078)]); out = [Patch('tcam_blade', sweep(C, superellipse(1, 1, 2.2, 26), up=(0, 1, 0), scale=np.column_stack([[88, 84, 80], [20, 18, 20]])), 'M_CarbonMatte', 'tcam_housing', chart=32., lod=1)]
    for y in (-92, 92): out.append(Patch(f'tcam_mast{y}', plate(ruled([(1900, y*.25, 1040), (1950, y*.25, 1040)], [(1926, y*.25, 1140), (1956, y*.25, 1142)], 4), 6), 'M_CarbonMatte', 'tcam_housing', chart=32., lod=0))
    return out


def front_wing(spec):
    """Stock wing with this car's footplate: a rolled arch at the front outer corner that flattens towards the rear (Austin version onwards), bare carbon."""
    ps = [p for p in R.front_wing(spec) if not p.name.startswith('fw_footplate')]; f = spec['front_wing']; pl = f['footplate']['plan']; X = np.linspace(-1056, -372, 40); yo = prof(pl, X); yi = prof(f['endplate']['y'], np.clip(X, -1100, -450)) - 4; z = prof([[-1056, 122], [-950, 114], [-800, 98], [-600, 90], [-460, 96], [-372, 116]], X)
    M = np.stack([np.column_stack([X, y, z + 58*np.interp(X, [-1056, -1000, -860, -680, -520, -372], [.75, 1, .92, .4, .12, .05])*np.clip(1-((y-812)/76)**2, 0, 1)**.62 - 10*np.clip((y-860)/30, 0, 1)]) for y in (yi + (yo-yi)*k for k in np.linspace(0, 1, 30))], 1)
    Y = np.linspace(-955, -800, 12); V = np.stack([np.column_stack([Y, np.linspace(772, 822, 12) + 4*k, np.interp(Y, [-1000, -800], [122, 104]) + (216 - np.interp(Y, [-1000, -800], [122, 104]))*k]) for k in np.linspace(0, 1, 5)], 1); both(ps, Patch('fw_dive_post_L', plate(V, 7), lod=1, **carbon))
    both(ps, Patch('fw_footplate_L', plate(M, 8), 'M_Carbon', chart=32., tol=.7)); return ps


def post(patches, spec):
    """The inlet duct dives below the falling deck instead of running straight back through it."""
    for p in patches:
        if p.name.startswith('inlet_duct'): p.P[..., 2] -= .45*(p.P[..., 0] - p.P[:1, :, 0])
        if p.name.startswith('inlet_core'): p.P[..., 2] -= .45*spec['body']['inlet']['depth']
    return patches


OVERRIDE = {'airbox': airbox, 'boards': boards, 'front_wing': front_wing, 'mirrors': mirrors}
EXTRA = [rear_pod, pitot, fw_side, nose_legs, fairing, tail_end, neck, tcam_base, side_pads]
