"""Aston Martin AMR26, Las Vegas 2026. tools/bl blender/cars/astonmartin/build.py [-- lods]   Numbers live in spec_data.py."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', '..', 'lib'), HERE]
import numpy as np
from f1base import spec, build, bodywork as B, running as R, cockpit as C_
from f1base.geom import *
import spec_data

build.OUT = os.path.join(HERE, 'out')                                            # never the live folder: publish with tools/publish_car.py astonmartin
MY = spec_data.numbers(); S = spec.merge(spec.DEFAULT, MY)
for k in ('tracks', 'on_chassis'): S['body'][k] = MY['body'][k]                   # my own character lines, not merged with the stock ones
S.update(colors={'primary': '#2b7b64', 'secondary': '#e8ebec', 'accent': '#c9dc28', 'halo': '#2b7b64'}, finish={'M_Livery': 'satin'})
CARBON = dict(mat='M_Carbon', chart=32.)


def lr(out, *ps):
    for p in ps: out += [p, p.mirror()]
    return out


# ------------------------------------------------------------------ engine cover: one tall cooling exit slot each side
def body(s):
    ps = B.body(s); c = s['cooling_slot']; (x0, x1), (z0, z1) = c['x'], c['z']; e = 7.
    for p in ps:
        if p.name != 'body': continue
        X, Y, Z = np.moveaxis(p.P, -1, 0); st = lambda v: np.clip(v, 0, 1)**2*(3-2*np.clip(v, 0, 1))
        k = st((X-x0)/e) * st((x1-X)/26) * st((Z-z0)/16) * st((z1-Z)/16) * (abs(Y) > 60)
        N = grid_normals(p.P); N *= np.sign((N[..., 1]*Y).sum()); p.P = p.P - N*(k*c['depth'])[..., None]
    return ps


# ------------------------------------------------------------------ airbox: rounded triangle on open legs, with a plate each side
def airbox(s):
    a = s['airbox']; T = A(a['stations']); X = np.linspace(T[0, 0], T[-1, 0], 44); q = pchip(T[:, 0], T[:, 1:], X); rows = []
    for x, (zt, zb, wl, wh) in zip(X, q):
        h = zt - zb; p = rounded([(0, zb), (wl*.9, zb), (wl, zb + h*.17), (wh + (wl-wh)*.46, zb + h*.72), (wh*.8, zt - 2), (0, zt)], [0, h*.1, h*.2, h*.6, wh*.7, 0], 9)
        half = resample(p, 46); sh = a['rake']*((half[:, 1]-zb)/h - .5)*2*np.clip(1-(x-X[0])/140, 0, 1); rows.append(np.column_stack([x - sh, half]))
    F = full_section(np.stack(rows)); c = F[0].mean(0); N = grid_normals(F); sg = 1 if ((F[:3]-c)*N[:3]).sum() > 0 else -1
    out = [Patch('airbox', F, 'M_Livery', part='airbox', out=[X.mean(), 0, 925], tol=.7)]
    L = rolled_edge(F, 'u0', a['lip'], 0, n=6, inset=sg); out.append(Patch('airbox_lip', L, 'M_Livery', part='airbox', out=[X[0]+60, 0, c[2]], tol=.7)); D = [L[-1]]
    for k in (.2, .6, 1.): D.append(L[-1]*[1, 0, 0] + A([a['depth']*k, 0, 0]) + (c + (L[-1]-c)*(1-.3*k))*[0, 1, 1])
    D.append(np.repeat(D[-1].mean(0)[None], len(D[-1]), 0)); out.append(Patch('airbox_duct', np.stack(D), 'M_Duct', out='in', tol=2, lod=1))
    for j, l in enumerate(a['legs']):
        w, t = a['leg_size']; lr(out, Patch(f'hoop_leg{j}_L', sweep(resample(A(l), 8), superellipse(w/2, t/2, 2.4, 16), up=(0, 1, 0)), 'M_CarbonMatte', lod=1))
    e = s['ears']; C = crom([(0, y, z) for y, z in e['section']], 26); (xa, xb), r = e['x'], e['corner']; t = np.linspace(0, 1, 30); M = []
    for i, p in enumerate(C):                                                   # rounded outline: the ends pull in near the top and the bottom edge
        d = min(arclen(C)[i] - 20, arclen(C)[-1] - arclen(C)[i]); k = max(0., r-max(d, 0)); in_ = r - np.sqrt(max(r*r - k*k, 0)); foot = 60*np.clip(1 - arclen(C)[i]/60, 0, 1)
        M.append(np.column_stack([xa + in_ + foot*.4 + (xb-xa-2*in_-foot*1.6)*t, np.full(30, p[1]), np.full(30, p[2])]))
    return lr(out, Patch('ear_L', plate(np.stack(M), e['thick']), 'M_Livery', part='ear_L', tol=.6, lod=1))


# ------------------------------------------------------------------ front wing: S-curved endplate, waved footplate, outboard diveplane
def front_wing(s):
    f = s['front_wing']; d = spec.DEFAULT['front_wing']; stock = {**s, 'front_wing': {**f, 'endplate': d['endplate'], 'footplate': d['footplate'], 'diveplane': None}}
    out = [p for p in R.front_wing(stock) if not p.name.startswith(('fw_endplate', 'fw_footplate')) and '_1_' not in p.name.replace('fw_hanger', '')]
    e = f['endplate']; Q = A(e['rows']); X = np.linspace(Q[0, 0], Q[-1, 0], 64); q = pchip(Q[:, 0], Q[:, 1:], X); k = np.linspace(0, 1, 26); M = []
    for x, (z0, z1, ya, yb, yc) in zip(X, q): M.append(np.column_stack([np.full(26, x), ya*(1-k)*(1-2*k) + 4*yb*k*(1-k) + yc*k*(2*k-1), z0 + (z1-z0)*k]))
    M = np.stack(M); lr(out, Patch('fw_endplate_L', plate(M, e['thick']), 'M_Livery', part='fw_endplate_L', tol=.6))
    p = f['footplate']; P = A(p['plan']); X = np.linspace(P[0, 0], P[-1, 0], 70); yo = prof(P, X); yi = np.interp(X, X[[0, -1]], [654, 704]); t = np.linspace(0, 1, 40); g = []
    for x, a, b in zip(X, yi, yo): y = a + (b-a)*t; w = np.clip((x-X[0])/(X[-1]-X[0]), 0, 1)**.8; g.append(np.column_stack([np.full(40, x), y, prof(p['front_z'], y)*(1-w) + prof(p['rear_z'], y)*w]))
    lr(out, Patch('fw_footplate_L', plate(np.stack(g), p['thick']), 'M_Livery', part='fw_footplate_L', tol=.6))
    K = A(p['skirt']); X = np.linspace(K[0, 0], K[1, 0], 34); lo, hi = np.interp(X, K[:, 0], K[:, 1]), np.interp(X, K[:, 0], K[:, 2]); r = np.clip((X-X[0])/60, 0, 1)
    G = np.stack([np.column_stack([X, np.full(34, 886 + 5*np.sin(np.pi*k)), lo + (hi-lo)*k*(.85+.15*r)]) for k in np.linspace(0, 1, 8)], 1); lr(out, Patch('fw_skirt_L', plate(G, 7), 'M_Livery', part='fw_footplate_L', tol=.6))
    v = f['diveplane']; a, b, c, e_ = A(v['corners']); t = np.linspace(0, 1, 26); le, te = a + (b-a)*t[:, None], e_ + (c-e_)*t[:, None]; le[:, 0] -= 10*np.sin(np.pi*t)
    for q_ in (le, te): q_[:, 2] += v['crown']*np.sin(np.pi*np.clip(t*1.1, 0, 1)) - v['lip']*np.clip((t-.82)/.18, 0, 1)**2*.6
    M = ruled(le, te, 22); w = np.linspace(0, 1, 22); M[..., 2] += 10*np.sin(np.pi*w)[None]; th = v['thick']*(1 + 1.4*np.clip(1-w*6, 0, 1))[None]*np.ones((26, 1))
    return lr(out, Patch('fw_diveplane_L', plate(M, th), 'M_Livery', part='fw_diveplane_L', tol=.6, lod=1))


# ------------------------------------------------------------------ rear wing: carbon arch to the flap pivot, posts, fixed tip boxes
def rear_wing(s):
    f, wb = s['rear_wing'], s['wheelbase']; out = R.rear_wing(s); l = f['loop']; C = crom([(wb+x, 0, z) for x, z in l['path']], 40); r0, r1 = l['r']
    out.append(Patch('rw_loop', sweep(C, superellipse(r0, r1, 2.4, 20), up=(0, 1, 0), scale=np.interp(np.linspace(0, 1, 40), [0, .2, .8, 1], [1.5, 1.15, .9, .8])), part='rw_loop', tol=.6, lod=1, **CARBON))
    (xa, za), (xb, zb) = l['post']; out.append(Patch('rw_loop_post', sweep(resample(A([(wb+xa, 0, za), (wb+xb, 0, zb)]), 6), superellipse(7, 17, 2.2, 16), up=(1, 0, 0)), tol=.6, lod=1, **CARBON))
    for x in l['posts']: out.append(Patch(f'rw_post{x}', sweep(A([(wb+x, 0, 836), (wb+x-4, 0, 922)]), superellipse(6, 15, 2, 14), up=(1, 0, 0)), 'M_Metal', lod=1))
    x, z = l['pivot']; out.append(Patch('rw_pivot', rbox((52, 40, 44), 6) + [wb+x-20, 0, z+4], lod=1, node='rw_flap', **CARBON)); t = f['tip_boxes']; (x0, x1), (y0, y1), (z0, z1) = t['x'], t['y'], t['z']
    return lr(out, Patch('rw_tipbox_L', rbox((x1-x0, y1-y0, z1-z0), 3) + [wb+(x0+x1)/2, (y0+y1)/2, (z0+z1)/2], lod=0, **CARBON))


def extras(s):
    out = []; p = s['pitot']; b, t, q = (A(p[k]) for k in ('base', 'top', 'tip'))
    out += [Patch('pitot_stem', plate(ruled([b + [-13, 0, -6], b + [13, 0, -6]], [t + [-6, 0, 0], t + [8, 0, 0]], 6), 5), 'M_Metal', lod=0), Patch('pitot_tube', tube([q, t + [10, 0, 0]], 3.6, 9), 'M_Metal', lod=0)]
    k = s['tail']['stripe']; x = s['wheelbase'] + 752; z0, z1 = k['z']; Z = np.linspace(z0+6, z1-6, 14); bow = 8*np.sin(np.linspace(0, np.pi, 14))
    out.append(Patch('tail_stripe', np.stack([np.column_stack([np.full(14, x + 2.5), k['y'] + s_*k['w']/2 + bow, Z]) for s_ in (-1, 1)]), 'M_Livery', part='tail_stripe', out=(x-400, 0, 370), lod=1))
    T_ = s['tail']['box']; (xa, wa, *_), (xb, wb_, *_) = T_[-2], T_[-1]; Xs = np.linspace(x-30, x-3, 4); ys = np.interp(Xs - s['wheelbase'], [xa, xb], [wa, wb_]) + 1.6     # the strip goes on round the corner on the left side
    out.append(Patch('tail_stripe_side', np.stack([np.column_stack([np.full(14, a), np.full(14, b), np.linspace(z0+8, z1-10, 14)]) for a, b in zip(Xs, ys)]), 'M_Livery', part='tail_stripe', out=(x-20, 0, 370), lod=1)); return out


def mirror_blade(s):
    """Thin upright plate that ties the mirror to the outer corner of the sidepod."""
    q = A(s['mirrors']['blade']); C = pchip(q[:, 0], q[:, 1:], np.linspace(q[0, 0], q[-1, 0], 26)); X = np.linspace(q[0, 0], q[-1, 0], 26); k = np.linspace(0, 1, 6)
    M = np.stack([np.column_stack([np.full(6, x), np.full(6, y), z0 + (z1-z0)*k]) for x, (y, z0, z1) in zip(X, C)]); return lr([], Patch('mirror_blade_L', plate(M, 5), tol=.6, lod=1, mat='M_CarbonMatte', chart=32.))


def mirrors(s):
    """Housing with round ends, its glass, and the broad flat blade that carries it (turned down onto the cockpit side at its inner end)."""
    m, xc = s['mirrors'], s['xc']; (y0, y1), (z0, z1), (a, b), sw = m['y'], m['z'], m['x_dx'], m['sweep']; x0, x1, zm, h = xc+a, xc+b, (z0+z1)/2, (z1-z0)/2; ri, ro = 26., 15.; q = np.linspace(0, np.pi/2, 9)
    Y = np.concatenate([y0 + ri*(1-np.cos(q)), np.linspace(y0+ri, y1-ro, 16)[1:-1], y1 - ro*(1-np.cos(q[::-1]))]); rows = []
    for y in Y:
        k = (y-y0)/(y1-y0); d = min((y-y0)/ri, (y1-y)/ro, 1); e = np.sqrt(max(1-(1-d)**2, .0)); H = h*max(e, .06); g = (1-e)*16; xs, xr = x0 + sw*k*.7 + g, x1 + sw*k*.7 - g*.3
        r = rounded([(xs, -4), (xs+16, H), (xr, H*.98), (xr, -H*.98), (xs+16, -H)], [16*max(e, .1), 22*max(e, .1), 4*max(e, .1), 4*max(e, .1), 22*max(e, .1)], 7, closed=True); r = np.vstack([r, r[:1]]); rows.append(np.column_stack([r[:, 0], np.full(len(r), y), zm + r[:, 1]]))
    B_ = np.stack(rows); B_ = np.concatenate([np.repeat(B_[:1].mean(1, keepdims=True), B_.shape[1], 1), B_, np.repeat(B_[-1:].mean(1, keepdims=True), B_.shape[1], 1)]); out = lr([], Patch('mirror_body_L', B_, 'M_Livery', part='mirror_L', tol=.5))
    yy = np.linspace(y1-ro, y0+ri, 9); xg = x1 + sw*.7*(yy-y0)/(y1-y0) + 4; g = np.stack([np.column_stack([xg, yy, np.full(9, z)]) for z in (zm-h+7, zm+h-7)]); lr(out, Patch('mirror_glass_L', g, 'M_Mirror', 'mirror_L', R.uv_quad(g), lod=0, out=(x0-400, (y0+y1)/2, 700), tol=.3))
    e = np.concatenate([g[0], g[1][::-1], g[0][:1]]); lr(out, Patch('mirror_edge_L', np.stack([e, e - [6, 0, 0]]), 'M_CarbonMatte', chart=32., lod=0, tol=.3, double=True))      # the glass stands 4 mm clear of the housing on a black edge: closer surfaces flicker
    lr(out, Patch('side_light_L', np.stack([np.column_stack([np.linspace(x0+sw*.7+30, x1+sw*.7-16, 4), np.full(4, y1+.8), np.full(4, z)]) for z in (zm-8, zm+8)]), 'M_SideLight', chart='unit', lod=0, out=(x0+30, 0, 700)))
    T_ = A(m['stay']); C = crom(T_[:, :3], 40); w = np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, len(T_)), T_[:, 3]); return lr(out, Patch('mirror_stalk_L', sweep(C, superellipse(1, 1, 2.2, 22), up=(1, 0, 0), scale=np.column_stack([np.full(40, 6.5), w/2])), 'M_CarbonMatte', chart=32., tol=.6, lod=1))


def wheel_badge(s):
    """Top edge of the steering wheel with the engine maker's name; turns with the wheel."""
    o, W = C_.wheel_frame(s); p = np.linspace(-92, 92, 25); r = np.linspace(0, 1, 6); P = np.stack([np.column_stack([p, 84.5 + 5*k - 7*(p/92)**4*(1-.3*k), 8 - 36*k + 0*p]) for k in r])
    return [Patch('wheel_badge', P*[-1, 1, 1] @ W.T + o, 'M_Livery', 'steering_wheel', part='wheel_badge', lod=0, tol=.5, out=tuple(o - W[:, 1]*60), double=True)]


def finish(patches, s):
    own = {id(p) for n in ('mirror_body', 'mirror_glass', 'mirror_stalk', 'side_light') for q in ('_L', '_R') for p in [q_ for q_ in patches if q_.name == n + q][:1]}; patches = [p for p in patches if id(p) not in own]      # the library's mirror gives way to the one above
    for p in patches:
        if p.name.startswith('loom'): p.P = p.P*[1, .68, 1] - [0, 0, 110]          # the stock cables would stand through this car's narrower cockpit edge
        if p.name.startswith('tub'): p.P = p.P*[1, .965, 1] - np.stack([0*p.P[..., 2], 0*p.P[..., 2], 26*np.clip((p.P[..., 2]-560)/60, 0, 1)], -1)       # and so would the upper edge of the stock tub
        if p.name.startswith('mirror_blade'): p.mat, p.chart, p.part = 'M_Livery', 'livery', 'blade_L' if p.name.endswith('_L') else 'blade_R'
        if p.name.startswith('fw_pylon'): p.mat, p.chart, p.part = 'M_Livery', 'livery', 'fw_pylon_L' if p.name.endswith('_L') else 'fw_pylon_R'          # carries the EIGHT SLEEP lettering
        if p.name.startswith('halo_foot'): p.mat, p.chart, p.part = 'M_Livery', 'livery', 'halo_foot_L' if p.name.endswith('_L') else 'halo_foot_R'   # the hoop's rear legs are green, like the cockpit sides
        if p.name == 'rw_actuator': p.mat, p.chart, p.part = 'M_Livery', 'livery', 'rw_pod'
        if p.name.startswith('mirror_stalk'): p.mat, p.chart, p.part = 'M_Livery', 'livery', 'stay_L' if p.name.endswith('_L') else 'stay_R'                    # carries BK8 News (left) and cohere (right)
    return patches


def wheel(s, axle='front', side='L'):
    """Library wheel plus the painted marks seen on this car: six short dashes round the front hub, a segmented ring round the rear hub."""
    out = R.wheel(s, axle, side); hw = s['wheels'][axle]['rim_w']/2; n, r0, r1, half = (6, 74, 104, 3.) if axle == 'front' else (8, 63, 74, 20.)
    for j in range(n):
        a = np.radians(360*(j+.5)/n + np.linspace(-half, half, 3 if axle == 'front' else 9)); y = hw - 60 if axle == 'front' else hw - 52
        if axle == 'front': c = np.radians(360*(j+.5)/n); d, q = A([np.sin(c), 0, np.cos(c)]), A([np.cos(c), 0, -np.sin(c)]); F = np.stack([[d*r + q*w + [0, y, 0] for w in (-4.5, 4.5)] for r in (r0, r1)])
        else: F = np.stack([np.column_stack([np.sin(a)*r, np.full(len(a), y), np.cos(a)*r]) for r in (r0, r1)])
        out.append(Patch(f'wheel_mark{j}', plate(F, 3), 'M_Livery', 'wheel', part='wheel_mark_' + axle, tol=.5, lod=1))
    return out


car = build.Car(S, post=finish, wheel=wheel, override={'body': body, 'airbox': airbox, 'front_wing': front_wing, 'rear_wing': rear_wing}, extra=[extras, mirrors, mirror_blade, wheel_badge])
if __name__ == '__main__':
    OUT = a = build.OUT; t = 'astonmartin'; os.makedirs(OUT, exist_ok=True); car.save_atlas(os.path.join(OUT, 'atlas.npz'))
    maps = {'M_Livery': f'{a}/{t}_14_livery_1k.webp', 'M_Livery_orm': f'{OUT}/livery_orm.webp', 'M_Helmet': f'{a}/{t}_14_helmet.webp'}; maps = {k: v for k, v in maps.items() if os.path.exists(v)}
    for lod in map(int, (build.argv() or ['0,1,2'])[0].split(',')): car.export(lod, maps=maps)
    car.manifest({'14': {'tcam': 'yellow', 'helmet': f'{t}_14_helmet.webp'}, '18': {'tcam': 'black', 'helmet': f'{t}_18_helmet.webp'}},
                 sources=['research/cars/astonmartin/dossier.md', 'research/cars/astonmartin/spec.json', 'research/cars/regs/regs2026.json'],
                 approximations=['Underfloor, diffuser tunnels, floor underside and gearbox area are estimated: no usable photo', 'Hidden suspension points (inner pickups, push and pull rod ends) are estimated', 'Wing sections (camber and thickness) are library sections fitted to the visible edges', 'Open flap angles are estimated (front 14, rear 30 degrees): no photo of the open wing was found', 'Wheelbase 3400 mm is the rule maximum; a photo solve prefers it within about 10 mm but does not prove it', 'Body heights carry a correction of 0 to 13 mm and the rear wing one of 7 to 15 mm, set by the rule heights', 'Sponsor marks are traced from photos or set in the closest font; the back of both helmets below the crown was not seen', 'One helmet position for both drivers (Alonso sits about 15 mm lower in the video); marks on gloves and sleeves are left out'])
    print(car.size(), 'tolerances mm', car._tol, 'atlas', round(car.atlas_mm), 'mm')
