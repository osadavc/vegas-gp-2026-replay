"""Wheels, tyres, brakes, suspension, wings, halo, mirrors and small parts. All functions: fn(spec) -> [Patch]."""
import numpy as np
from .geom import *
from .bodywork import both, ride


# ------------------------------------------------------------------ wheels (built as a LEFT wheel at the origin, axle = y, outboard = +y)
def tyre_profile(w):
    """[(axial, radius)] from the crown edge to the bead on one side."""
    R, t, s = w['r'], w['tread']/2, w['section']/2
    q = s-t; return A([(0, R), (t*.60, R-.8), (t*.88, R-3), (t*.985, R-8), (t+.22*q, R-17), (t+.55*q, R-33), (t+.86*q, R-58), (s, R-86), (s-1.5, R-102), (s-7, R-110), (s-15, R-114)])


def wheel(spec, axle='front', side='L'):
    """Rotating parts for one corner, as local patches for node wheel_XX."""
    W = spec['wheels']; w = W[axle]; nd = 'wheel'; out = []; R = w['r']; hw = w['rim_w']/2; pr = crom(tyre_profile(w), 60, tension=.9); ns = 97
    k = int(np.argmin(abs(pr[:, 0] - (w['tread']/2 + 1)) + (pr[:, 1] < w['r']-40)*999)); th = np.linspace(0, 1, ns); per = 2*np.pi*R
    tr = np.vstack([pr[:k+1][::-1]*[-1, 1], pr[1:k+1]]); P = revolve(tr, ns); s = arclen(tr)
    uv = np.stack(np.broadcast_arrays(th[:, None]*round(per/200), s[None]/200), -1); out.append(Patch('tread', P, 'M_TyreTread', nd, uv, tol=.55, cu=True))
    wl = pr[k:]; sv = 1 - arclen(wl)/arclen(wl)[-1]
    for sg, nm in ((1, 'out'), (-1, 'in')):
        uv = np.stack(np.broadcast_arrays(th[:, None] if sg > 0 else 1-th[:, None], sv[None]), -1); out.append(Patch('wall_'+nm, revolve(wl*[sg, 1], ns), 'M_TyreWall', nd, uv, tol=.55, cu=True, lod=2 if sg > 0 else 1))
    rim = lambda p, name, mat='M_Rim', **q: out.append(Patch(name, revolve(p, q.pop('n', 73)), mat, nd, q.pop('chart', 'unit'), cu=True, **q))
    lip = rounded([(hw-16, 232), (hw-9, 247), (hw, 247.5), (hw, 238), (hw-12, 229), (hw-34, 226)], [0, 5, 3, 3, 8, 0], 4); rim(lip, 'rim_lip', tol=.5)
    rim(rounded([(hw-34, 226), (hw-60, 220), (20, 214), (-hw+30, 214), (-hw+14, 226), (-hw+4, 246), (-hw, 247), (-hw, 238), (-hw+16, 208), (0, 206)], 6, 3), 'rim_barrel', lod=1, double=True, tol=1.)
    c = W['cover']; ri, ro, d = c['r_in'], c['r_out'], c['dish']; a0 = hw - 30
    pc = crom([(a0-2, ro), (a0+5, ro-9), (a0+d*.75, ro-24), (a0+d, (ri+ro)/2+6), (a0+d*.75, ri+16), (a0+d*.2, ri+4), (a0-6, ri), (a0-13, ri+4)], 26); rim(pc, 'cover', c.get('mat', 'M_Livery'), chart='livery', tol=.5)
    out[-1].part = 'cover'
    for j in range(6):                                                         # cover fasteners
        a = 2*np.pi*(j+.5)/6; r = ro - 15; out.append(Patch(f'cover_bolt{j}', revolve([(5, 0), (4.4, 3.5), (0, 5)], 9) + [np.sin(a)*r, a0+d*.5, np.cos(a)*r], 'M_Metal', nd, lod=0))
    rim(rounded([(hw-86, 214), (hw-92, 190), (hw-108, 120), (hw-104, 70), (hw-96, 52), (hw-92, 0)], [0, 14, 30, 14, 6, 0], 4), 'rim_disc', 'M_RimDark', tol=1.)
    n = W['spokes']; C = crom([(0, hw-90, 48), (0, hw-84, 95), (0, hw-74, 150), (0, hw-62, 208)], 9); sw = W['spoke_w']
    for j in range(n):
        S = sweep(C, superellipse(sw/2, 13, 3.2, 12), scale=np.column_stack([np.interp(np.linspace(0, 1, 9), [0, .5, 1], [1.5, .8, 1.5]), np.ones(9)]), up=(0, 1, 0)); out.append(Patch(f'spoke{j}', S.copy(), 'M_Rim', nd, lod=0, tol=1.2).xf(rot('y', 360*j/n)))
    rim(rounded([(hw-94, 64), (hw-70, 60), (hw-62, 50), (hw-62, 40)], [0, 6, 4, 0], 4), 'hub', 'M_Rim', lod=1, n=49)
    # wheel nut: toothed ring in the side's colour with a pointed axle end
    P = revolve(rounded([(hw-66, 47), (hw-34, 44), (hw-28, 38), (hw-28, 26), (hw-40, 22)], [0, 4, 3, 2, 0], 3), 73); r = 1 - .055*(np.arange(73) % 4 < 2)[:, None]; P[..., 0] *= r; P[..., 2] *= r
    out.append(Patch('nut', P, 'M_Nut_'+side, nd, cu=True, tol=.6, lod=1)); rim([(hw-44, 24), (hw-20, 21), (hw-6, 13), (hw+2, 5), (hw+4, 0)], 'axle_end', 'M_Metal', n=33, lod=1)
    D = w['disc']/2; rim(rounded([(12, 88), (12, D), (-20, D), (-20, 88)], [0, 1.5, 1.5, 0], 2), 'brake_disc', 'M_BrakeDisc', lod=1, tol=1.)
    return out


def corner(spec, axle='front'):
    """Non-rotating parts inside the wheel (brake drum, scoop, deflectors, caliper), local frame of the left wheel."""
    w = spec['wheels'][axle]; hw = w['rim_w']/2; out = []; nd = 'steer'; a = -hw
    pr = crom([(a+60, 200), (a+18, 203), (a-4, 200), (a-16, 186), (a-24, 150), (a-30, 100), (a-34, 60), (a-34, 0)], 24)
    out.append(Patch('drum', revolve(pr, 61), 'M_Carbon', nd, 32., cu=True, tol=.8, out=(0, hw, 0)))
    C = crom([(-198, a-26, 40), (-150, a-30, 44), (-70, a-24, 48), (20, a-10, 50)], 14) if axle == 'front' else crom([(-206, a-22, 60), (-150, a-26, 64), (-60, a-16, 70)], 14)
    sc = sweep(C, superellipse(58 if axle == 'rear' else 40, 72, 3.2, 28), scale=np.column_stack([np.linspace(1, .5, 14), np.linspace(1, .8, 14)])); out.append(Patch('scoop', sc, 'M_Carbon', nd, 32., tol=.8, lod=1, double=True))
    N = grid_normals(sc); sg = 1 if ((sc[:2]-sc[0].mean(0))*N[:2]).sum() > 0 else -1; L = rolled_edge(sc, 'u0', 3, 60, n=4, inset=sg); out.append(Patch('scoop_lip', L, 'M_Duct', nd, tol=1.5, lod=0, double=True))
    if axle == 'front':                                                        # low turning vane behind the front wheel
        X = np.linspace(118, 330, 18); t = np.linspace(0, 1, 18); M = np.stack([np.column_stack([X, a - 34 + 30*t*t + 20*k*t, -316 + 150*k + 26*t*(1-k)]) for k in np.linspace(0, 1, 8)], 1)
        out.append(Patch('drum_vane', plate(M, 8), 'M_Carbon', nd, 32., tol=.8, lod=1))
    else:
        X = np.linspace(-120, 232, 22); t = np.linspace(0, 1, 22); M = np.stack([np.column_stack([X, a - 44 + 0*X - 10*np.sin(t*np.pi), -250 + 190*k - 20*np.sin(t*np.pi)*(1-k)]) for k in np.linspace(0, 1, 8)], 1)
        out.append(Patch('drum_vane', plate(M, 8), 'M_Carbon', nd, 32., tol=.8, lod=1))
        for z in (-190, -120, 40, 110, 170):
            x = np.linspace(40, 226, 12); M = np.stack([np.column_stack([x, np.full(12, a-30-60*k), z + 34*((x-40)/186)**2]) for k in (0, .5, 1)], 1); out.append(Patch(f'drum_winglet{z}', plate(M, 5), 'M_Carbon', nd, 32., tol=1, lod=0))
    cal = rbox((92, 78, 210), 16) + [118 if axle == 'front' else -100, -14, 8]; out.append(Patch('caliper', cal, 'M_Caliper', nd, lod=0))
    return out


# ------------------------------------------------------------------ suspension
def arm(a, b, chord, thick, root=1.25, tip=1.0, n=10, inc=-4):
    """Aero-faired suspension leg from outboard point a to inboard point b; chord lies along x."""
    C = resample(A([a, b]), n); f = airfoil(12, .28, 0., te=.02); f = f[:, ::-1]*[1, 1]; f = np.column_stack([f[:, 0], .5-f[:, 1]]); t = np.linspace(0, 1, n)
    return sweep(C, f*[thick/.28, chord]*1., scale=np.column_stack([np.interp(t, [0, .12, .88, 1], [tip, 1, 1, root])]*2), twist=np.radians(inc), up=(-1, 0, 0), closed=False)


def suspension(spec):
    out = []; wb = spec['wheelbase']
    for axle, x0, R in (('front', 0, spec['wheels']['front']['r']), ('rear', wb, spec['wheels']['rear']['r'])):
        for k, s in spec['suspension'][axle]['arms'].items():
            for j, q in enumerate(s['in']):
                P = arm(A(s['out']) + [x0 + (0 if len(s['in']) == 1 else (-12 if j == 0 else 14)), 0, 0], A(q) + [x0, 0, 0], s['chord'], s['thick'])
                both(out, Patch(f'susp_{axle}_{k}{j}_L', P, s.get('mat', 'M_Carbon'), chart=32., part='suspension', tol=.8, lod=2 if k in ('upper', 'lower') else 1))
    return out


# ------------------------------------------------------------------ wings
def end_caps(P, n, name, **k):
    """Flat ends for a wing made of airfoil loops (n = points per side)."""
    r = []
    for i, s in ((0, 'a'), (-1, 'b')):
        L = P[i]; q = np.stack([L[:n], L[n-1:2*n-1][::-1]]); o = P[i].mean(0) + (P[1 if i == 0 else -2].mean(0) - P[i].mean(0))*30
        r.append(Patch(f'{name}_cap{s}', q, k.get('mat', 'M_Carbon'), k.get('node', 'body'), 32., lod=1, out=o, tol=1.))
    return r


def front_wing(spec):
    f = spec['front_wing']; out = []; n = 26
    for j, e in enumerate(f['elements']):
        S = A(e); H = wing(S, n=n, ns=44); mv = j in f['moving']; part = f'fw{j}'
        if S[0, 0] == 0:                                                       # crosses the centreline: one patch for both sides
            F = np.concatenate([H[::-1]*[1, -1, 1], H[1:]]); out.append(Patch(f'fw{j}', F, 'M_Livery', 'body', part='fw0', tol=.7)); continue
        nd = 'fw_flap_L' if mv else 'body'; p = Patch(f'fw{j}_L', H, 'M_Livery', nd, part=part+'_L', tol=.7); both(out, p, *end_caps(H, n, f'fw{j}', node=nd)[:1])
        g = f.get('gurney', 0)
        if g and j == len(f['elements'])-1: both(out, Patch('fw_gurney_L', plate(ruled(H[:, 0], H[:, 0] + A([0, 0, g]), 2), 2), 'M_Carbon', nd, 32., lod=0))
    E = f['elements']
    for y in f.get('hangers', []):                                             # slot-gap brackets
        for j in range(len(E)-1):
            q = pchip(A(E[j+1])[:, 0], A(E[j+1])[:, 1:], [y])[0]; x, z = q[0]+14, q[1]
            both(out, Patch(f'fw_hanger{y}_{j}_L', plate(ruled([(x-46, y, z-26), (x+16, y, z-10)], [(x-34, y, z+18), (x+26, y, z+26)], 4), 4), 'M_Carbon', chart=32., lod=0))
    e = f['endplate']; S = A(e['side']); X = np.linspace(S[0, 0], S[-1, 0], 44); lo, hi = pchip(S[:, 0], S[:, 1:], X).T; y = prof(e['y'], X); t = np.linspace(0, 1, 16)
    M = np.stack([np.column_stack([X, y + e['flare']*(k**2) * np.linspace(0, 1, 44), lo + (hi-lo)*k]) for k in t], 1); both(out, Patch('fw_endplate_L', plate(M, e['thick']), 'M_Livery', part='fw_endplate_L', tol=.7))
    p = f['footplate']; X = np.linspace(p['plan'][0][0], p['plan'][-1][0], 44); yo = prof(p['plan'], X); yi = prof(e['y'], np.clip(X, *A(e['y'])[[0, -1], 0])) - 4; z = prof(p['z'], X); t = np.linspace(0, 1, 18)
    M = np.stack([np.column_stack([X, yi + (yo-yi)*k, z + p['arch']*np.sin(np.pi*min(k*1.08, 1))*np.clip((X+1012)/250, 0, 1) - p['lip']*np.clip((k-.86)/.14, 0, 1)**1.6*np.clip((X+1000)/200, 0, 1)]) for k in t], 1)
    both(out, Patch('fw_footplate_L', plate(M, p['thick']), 'M_Livery', part='fw_footplate_L', tol=.7))
    d = f.get('diveplane')
    if d:
        X = np.linspace(*d['x'], 22); t = np.linspace(0, 1, 22); y0 = prof(e['y'], X); y1 = y0 + (d['y1']-y0)*np.sqrt(np.clip(np.minimum(t*3.2, (1.04-t)*7), 0, 1)); z0, z1 = d['z']
        M = np.stack([np.column_stack([X, y0 + (y1-y0)*k, z0 + (z1-z0)*t**1.5 - 16*k*(1-t) + d['twist']*k]) for k in np.linspace(0, 1, 12)], 1); both(out, Patch('fw_diveplane_L', plate(M, 7), 'M_Livery', part='fw_diveplane_L', tol=.7, lod=1))
    y = f['pylon']; c = spec['chassis']; X = np.linspace(*y['x'], 16); zt = prof(c['bottom'], X) + 34; q = pchip(A(E[0])[:, 0], A(E[0])[:, 1:], [y['y']])[0]; zb = q[1] - 4 + 0*X
    M = np.stack([np.column_stack([X + 10*k, y['y'] + (y['top_y']-y['y'])*k + 0*X, zb + (zt-zb)*k]) for k in np.linspace(0, 1, 6)], 1); th = y['thick']*np.sqrt(np.clip(np.sin(np.linspace(.06, np.pi*.97, 16)), .05, 1))[:, None]*np.ones((1, 6))
    both(out, Patch('fw_pylon_L', plate(M, th), 'M_Carbon', chart=32., tol=.8, lod=1))
    for y, a, b, z in f.get('strakes', []):
        X = np.linspace(a, b, 14); M = ruled(np.column_stack([X, y + 14*np.linspace(0, 1, 14)**2, np.full(14, float(z))]), np.column_stack([X, np.full(14, float(y)), np.full(14, z+56.)]), 5); both(out, Patch(f'fw_strake{y}_L', plate(M, 5), 'M_Carbon', chart=32., lod=0))
    return out


def rear_wing(spec):
    f, wb = spec['rear_wing'], spec['wheelbase']; out = []; n = 28; yf = f['flap_y']
    for j, e in enumerate(f['elements']):
        H = wing(A(e) + A([0, wb] + [0]*(len(e[0])-2)), n=n, ns=61)
        if j == 0: out.append(Patch('rw0', H, 'M_Livery', part='rw0', tol=.7)); continue
        S = A(e); Y = np.linspace(-yf, yf, 53); Q = pchip(S[:, 0], S[:, 1:], Y); G = wing(np.column_stack([Y, Q[:, 0]+wb, Q[:, 1:]]), n=n, ns=53, smooth=0)
        out += [Patch(f'rw{j}', G, 'M_Livery', 'rw_flap', part=f'rw{j}', tol=.7), *end_caps(G, n, f'rw{j}', node='rw_flap')]
        Y = np.linspace(yf+4, 560, 6); Q = pchip(S[:, 0], S[:, 1:], Y); T = wing(np.column_stack([Y, Q[:, 0]+wb, Q[:, 1:]]), n=n, ns=6, smooth=0); both(out, Patch(f'rw{j}_tip_L', T, 'M_Livery', part='rw_tip_L', lod=1), end_caps(T, n, f'rw{j}_tip')[0])
        if j == len(f['elements'])-1 and f.get('gurney'):
            out.append(Patch('rw_gurney', plate(ruled(G[:, 0], G[:, 0] + A([1, 0, f['gurney']]), 2), 2), 'M_Carbon', 'rw_flap', 32., lod=0))
    p = f['endplate']; S = A(p['rows']); Z = np.concatenate([np.linspace(S[0, 0], S[2, 0], 8), np.linspace(S[2, 0], S[-1, 0], 34)[1:]]); q = pchip(S[::-1, 0], S[::-1, 1:], Z); t = np.linspace(0, 1, 30)
    M = np.stack([np.column_stack([wb + a + (b-a)*t, y + p['flare']*np.clip((t-.6)/.4, 0, 1)**2*np.clip((z-600)/200, 0, 1), np.full(30, z)]) for z, (y, a, b) in zip(Z, q)]); both(out, Patch('rw_endplate_L', plate(M, p['thick']), 'M_Livery', part='rw_endplate_L', tol=.7))
    z = np.linspace(772, 916, 8); qq = pchip(S[::-1, 0], S[::-1, 1:], z); L = np.stack([np.column_stack([wb + qq[:, 2] + 5.6, qq[:, 0] + p['flare'] + s, z]) for s in (-4, 4)], 1); both(out, Patch('endplate_light_L', L, 'M_RainLight', chart='unit', out=[0, 560, 840], lod=1))
    y = f['pylons']
    if y:
        a, b = A(y['foot']), A(y['top']); t = np.linspace(0, 1, 10); q = np.linspace(0, 1, 16)
        M = np.stack([np.column_stack([wb + (a[0]+(b[0]-a[0])*k**.8) + ((a[1]-a[0])*(1-k) + (b[1]-b[0])*k)*q, np.full(16, y['y'] + y['lean']*k), np.full(16, a[2] + (b[2]-a[2])*k)]) for k in t]); th = y['thick']*np.sqrt(np.clip(np.sin(np.linspace(.08, np.pi*.97, 16)), .05, 1))[None]*np.ones((10, 1))
        for s in ((1, -1) if y['y'] else (1,)): out.append(Patch('rw_pylon_'+('L' if s > 0 else 'R'), plate(M*[1, s, 1], th), 'M_Carbon', chart=32., tol=.8))
    a = f.get('actuator')
    if a:
        x0, x1 = wb+a['x'][0], wb+a['x'][1]; t = np.linspace(0, 1, 18); k = np.sqrt(np.clip(1-abs(2*t-.86)**2.4, 0.002, 1)); C = np.column_stack([x0+(x1-x0)*t, 0*t, np.full(18, float(a['z']))]); out.append(Patch('rw_actuator', sweep(C, superellipse(*a['r'], 2.4, 24), scale=k), 'M_CarbonMatte', chart=32., part='rw_actuator', lod=1))
        if a.get('strut'): out.append(Patch('rw_actuator_strut', sweep(A([(x0+70, 0, a['z']-84), (x0+64, 0, a['z']-10)]), superellipse(8, 26, 2, 14), up=(1, 0, 0)), 'M_CarbonMatte', chart=32., lod=1))
    if f.get('brace'):
        x, z, c, th = f['brace']; Y = np.linspace(-364, 364, 21); B = wing(np.column_stack([Y, 0*Y+wb+x, 0*Y+z, 0*Y+c, 0*Y+6]), n=12, ns=21, t=th/c, camber=.02, smooth=0); out.append(Patch('rw_brace', B, 'M_Carbon', chart=32., lod=1))
    return out


# ------------------------------------------------------------------ halo
def halo(spec):
    h, xc = spec['halo'], spec['xc']; out = []; o = A([xc, 0, 0]); k = np.linspace(0, 1, 30)
    C = crom(A(h['path_dx']) + o, 30); s = A(h['strut']); t = np.linspace(0, 1, len(s)); w = np.column_stack([prof(np.column_stack([t, s[:, 1]]), k), prof(np.column_stack([t, s[:, 0]]), k)])
    out.append(Patch('halo_strut', sweep(C, superellipse(1, 1, 2.2, 28), scale=w), 'M_Livery', 'halo', part='halo', tol=.6))
    R = A(h['ring_dx']); full = np.vstack([R[::-1]*[1, -1, 1], R[1:]]) + o; C = crom(full, 121); q = h['ring']; w = np.column_stack([prof([[a, b] for a, b, _ in q], abs(C[:, 1])), prof([[a, c] for a, _, c in q], abs(C[:, 1]))]) if np.ndim(q) == 2 else np.tile(q, (121, 1))
    out.append(Patch('halo_ring', sweep(C, superellipse(1, 1, 2.6, 28), scale=w), 'M_Livery', 'halo', part='halo', tol=.6))
    F = full[-1]; both(out, Patch('halo_foot_L', sweep(A([F + [-22, 0, 6], F - [22, 0, 34]]), superellipse(27, 40, 2.4, 20), up=(1, 0, 0)), 'M_CarbonMatte', 'halo', chart=32., lod=1))
    if h.get('winglets'):
        q = R[-3] + o; X = np.linspace(-46, 74, 14); t = np.linspace(0, 1, 14); M = np.stack([np.column_stack([q[0]+X, q[1] + 24 + 34*kk*np.sin(np.pi*np.clip(t*.8+.2, 0, 1)), q[2] + 2 + 26*t**2 + 6*kk]) for kk in np.linspace(0, 1, 6)], 1); both(out, Patch('halo_winglet_L', plate(M, 4), 'M_CarbonMatte', 'halo', chart=32., lod=0))
    return out


# ------------------------------------------------------------------ mirrors
def mirrors(spec):
    m, xc = spec['mirrors'], spec['xc']; out = []; y0, y1 = m['y']; z0, z1 = m['z']; x0, x1 = xc+m['x_dx'][0], xc+m['x_dx'][1]; Y = np.linspace(y0, y1, 22); t = np.linspace(0, 1, 22); h = z1-z0; rows = []
    for y, k in zip(Y, t):                                                     # closed sections along y: rounded nose, flat glass face
        xs = x0 + m['sweep']*k; e = np.sqrt(np.clip(1-abs(2*k-1)**7, .02, 1)); H = h/2*(.8+.2*e)
        s = rounded([(xs, 0), (xs+18, H), (x1+m['sweep']*k*.7, H*.98), (x1+m['sweep']*k*.7, -H*.98), (xs+18, -H)], [16, 22, 3, 3, 22], 7, closed=True); s = np.vstack([s, s[:1]]); rows.append(np.column_stack([s[:, 0], np.full(len(s), y), (z0+z1)/2 + s[:, 1]]))
    B = np.stack(rows); a, b = B[:1].mean(1, keepdims=True), B[-1:].mean(1, keepdims=True); B = np.concatenate([np.repeat(a, B.shape[1], 1), B, np.repeat(b, B.shape[1], 1)]); both(out, Patch('mirror_body_L', B, 'M_Livery', part='mirror_L', tol=.6))
    yy = np.linspace((y0+y1)/2+94, (y0+y1)/2-94, 9); xg = x1 + m['sweep']*.7*(yy-y0)/(y1-y0) + 1.5; q = np.stack([np.column_stack([xg, yy, np.full(9, z)]) for z in ((z0+z1)/2-24, (z0+z1)/2+24)])
    both(out, Patch('mirror_glass_L', q, 'M_Mirror', 'mirror_L', uv_quad(q, flip=False), lod=0, out=(x0-400, (y0+y1)/2, 700), tol=.3))
    C = crom(A(m['stalk']) + [xc, 0, 0], 16); both(out, Patch('mirror_stalk_L', sweep(C, superellipse(7, 32, 2, 16), up=(1, 0, 0), scale=np.column_stack([np.linspace(1.3, 1, 16), np.linspace(1.25, .8, 16)])), 'M_CarbonMatte', chart=32., tol=.8, lod=1))
    if m.get('rear_stay'): both(out, Patch('mirror_stay_L', sweep(resample(A(m['rear_stay']) + [xc, 0, 0], 6), superellipse(4.5, 20, 2, 12), up=(1, 0, 0)), 'M_CarbonMatte', chart=32., lod=0))
    both(out, Patch('side_light_L', np.stack([np.column_stack([np.linspace(x0+m['sweep']+22, x1+m['sweep']*.7-10, 4), np.full(4, y1+1.2), np.full(4, z)]) for z in ((z0+z1)/2-9, (z0+z1)/2+9)]), 'M_SideLight', chart='unit', lod=0, out=(x0+30, 0, 700)))
    return out


def uv_quad(q, flip=False):
    a, b = np.linspace(0, 1, q.shape[0]), np.linspace(1 if flip else 0, 0 if flip else 1, q.shape[1]); return np.stack(np.meshgrid(b, a), -1)


# ------------------------------------------------------------------ cameras, antennas, lights
def details(spec):
    d, xc, c = spec['details'], spec['xc'], spec['chassis']; out = []; top = lambda x: prof(c['top'], [x])[0]
    t = d.get('tcam')
    if t:
        lx, ly, lz = t['size']; x0 = xc + t['x_dx']; Y = np.linspace(-ly/2, ly/2, 25); k = np.sqrt(np.clip(1-(2*abs(Y)/ly)**8, .03, 1))
        B = wing(np.column_stack([Y, x0 - lx*.5 + (1-k)*22, 0*Y+t['z'], lx*(.8+.2*k), 0*Y+2]), n=16, ns=25, t=lz/lx, camber=0, smooth=0); out.append(Patch('tcam', B, 'M_TCam', 'tcam_housing', chart='unit', tol=.7)); out += end_caps(B, 16, 'tcam', mat='M_TCam', node='tcam_housing')
        C = A([(x0+4, 0, t['post'][0]-14), (x0-6, 0, t['post'][1]+6)]); out.append(Patch('tcam_post', sweep(C, superellipse(13, 40, 2, 18), up=(1, 0, 0), scale=[1.15, .85]), 'M_CarbonMatte', 'tcam_housing', chart=32.))
        for y in (-52, 0, 52): out.append(Patch(f'tcam_fin{y}', plate(ruled([(x0-6, y, t['z']+lz*.35), (x0+26, y, t['z']+lz*.35)], [(x0+2, y, t['z']+lz*.5+20), (x0+16, y, t['z']+lz*.5+22)], 3), 6), 'M_CarbonMatte', 'tcam_housing', chart=32., lod=0))
        out.append(Patch('tcam_lens', revolve([(-2, 0), (-2, 8), (1, 10)], 17, axis='x') + [x0-lx*.5+1, 0, t['z']], 'M_Lens', 'tcam_housing', lod=0, double=True))
    for x, y in d.get('pitot', []):
        z = top(x); out += [Patch('pitot_stem', plate(ruled([(x-14, y, z-4), (x+22, y, z-4)], [(x+4, y, z+88), (x+14, y, z+88)], 5), 6), 'M_Metal', lod=0), Patch('pitot_tube', tube([(x-58, y, z+88), (x+16, y, z+88)], 3.4, 8), 'M_Metal', lod=0)]
    for j, (x, y, hh) in enumerate(d.get('antennas', [])): out += [Patch(f'antenna{j}', tube([(x, y, top(x)-3), (x+8, y, top(x)+hh)], [1.6, .9], 6), 'M_Metal', lod=0), Patch(f'antenna_base{j}', revolve([(-6, 8), (2, 8), (9, 4), (12, 0)], 13)[..., [1, 2, 0]] + [x, y, top(x)], 'M_CarbonMatte', chart=32., lod=0)]
    n = d.get('nose_cams')
    if n:
        lx, ly, lz = n['size']; hw = prof(c['half_width'], [n['x']])[0]; p = rbox((lx, ly, lz), 10, 4); p[..., 2] *= np.interp(p[..., 0], [-lx/2, lx/2], [1, .5]); both(out, Patch('nose_cam_L', p + [n['x'], n['y'], n['z']], 'M_CarbonMatte', chart=32., lod=1))
        both(out, Patch('nose_cam_arm_L', sweep(A([(n['x']+6, hw-24, n['z']-2), (n['x']+6, n['y']-ly/2+8, n['z']-2)]), superellipse(8, 34, 2, 14), up=(1, 0, 0)), 'M_CarbonMatte', chart=32., lod=1), Patch('nose_cam_lens_L', revolve([(-2, 0), (-2, 9), (1, 11)], 17, axis='x') + [n['x']-lx/2, n['y'], n['z']], 'M_Lens', lod=0, double=True))
    if d.get('cam360'):
        x, y = d['cam360']; z = top(x); out.append(Patch('cam360', revolve([(-4, 24), (3, 23), (8, 16), (9, 14), (15, 11), (19, 5), (20, 0)], 25)[..., [1, 2, 0]] + [x, y, z], 'M_Lens', lod=0))
    wb = spec['wheelbase']; z = 356; q = spec['tail']['box'][-1]; x = wb + q[0] + 1.5
    ring = revolve([(0, 21), (0, 40)], 33, axis='x') + [x, 0, z]; out += [Patch('rain_light', ring, 'M_RainLight', out=(0, 0, z), cu=True, lod=2), Patch('rear_cam', revolve([(0, 0), (0, 14)], 17, axis='x') + [x, 0, z], 'M_Lens', out=(0, 0, z), lod=0)]
    if d.get('fia_light') and t: out.append(Patch('ers_light', rbox((8, 34, 13), 3.5) + [xc + t['x_dx'] - 42, 0, t['z'] - t['size'][2]/2 - 9], 'M_ErsLight', 'tcam_housing', lod=0))      # status light on the front of the T-cam post
    return out
