"""Cockpit: tub, headrest, belts, windscreen, driver, helmet and steering wheel. All functions: fn(spec) -> [Patch]."""
import numpy as np
from .geom import *
from .bodywork import both
from . import layout as LY


def _x(spec): return A([spec['xc'], 0, 0])


# ------------------------------------------------------------------ interior
def cockpit(spec):
    c, k = spec['chassis'], spec['cockpit']; o = _x(spec); out = []; nd = 'cockpit'
    S = A([(-1120, 120, 262, 540), (-900, 160, 236, 610), (-740, 186, 214, 640), (-420, 206, 196, 660), (-200, 208, 200, 690), (-70, 196, 230, 700)]); X = np.linspace(-1120, -70, 30); q = pchip(S[:, 0], S[:, 1:], X); rows = []
    for x, (hw, z0, z1) in zip(X, q):                                          # inner tub, open at the top
        r = rounded([(-hw, z1), (-hw*1.02, z0+60), (-hw*.62, z0), (hw*.62, z0), (hw*1.02, z0+60), (hw, z1)], [0, 90, 60, 60, 90, 0], 6); rows.append(np.column_stack([np.full(len(r), x), r]))
    T = np.stack(rows); out.append(Patch('tub', T + o, 'M_CarbonMatte', nd, 32., lod=0, out='in', tol=1.5, double=True))
    for i, x in ((0, 'front'), (-1, 'rear')): out.append(Patch('tub_'+x, ruled(T[i], T[i][::-1], 2) + o, 'M_CarbonMatte', nd, 32., lod=0, double=True, tol=2))
    # dash hood under the front rim, steering column, side boxes and wiring
    t = np.linspace(-1, 1, 21); hood = np.stack([np.column_stack([np.full(21, x), t*w, z - 34*t**4]) for x, w, z in ((-812, 120, 660), (-770, 150, 656), (-735, 158, 642), (-722, 160, 606), (-722, 160, 520))])
    out.append(Patch('dash', hood + o, 'M_CarbonMatte', nd, 32., lod=0, double=True, tol=.8)); w = A(k['wheel_dx']); t = np.radians(k['wheel_tilt']); n = A([np.cos(t), 0, np.sin(t)])
    out.append(Patch('column', tube([w - n*26, w - n*190], 23, 20) + o, 'M_Metal', nd, lod=0))
    for y, z, x, s in ((-178, 560, -520, (150, 26, 84)), (180, 540, -500, (120, 22, 70))): out.append(Patch(f'cockpit_box{y}', rbox(s, 6) + [x, y, z] + o, 'M_CarbonMatte', nd, 32., lod=0))
    for j in range(9): out.append(Patch(f'box_rib{j}', rbox((3, 5, 74), 1.2, 2) + [-575 + j*13.5, -163, 560] + o, 'M_Caliper', nd, lod=0))
    for j, (y, z) in enumerate(((-168, 486), (166, 470), (170, 452))):
        out.append(Patch(f'loom{j}', tube([(-740, y*.9, z+60), (-620, y, z+20), (-480, y, z), (-330, y*1.02, z+30)], 7 - j, 10) + o, 'M_Belt', nd, lod=0))
        out.append(Patch(f'loom_ring{j}', tube([(-566, y, z+9), (-546, y, z+6)], 9.5 - j, 12) + o, 'M_AccentRed', nd, lod=0))
    # small deflector on the front rim
    a = np.linspace(-1.05, 1.05, 25); x0 = c['opening']['x0']; h = k.get('windscreen', 26); ox = x0 + 150 - 150*np.cos(a) - 4; oy = np.sin(a)*172
    if h: out.append(Patch('windscreen', np.stack([np.column_stack([ox + 10*q, oy*(1-.02*q), prof(c['top'], ox) - 5 + (h+5)*q*np.cos(a*.9)**.6]) for q in np.linspace(0, 1, 5)]), 'M_Glass', nd, lod=0, double=True, tol=.5))
    s = A([(-60, 170, 668), (-95, 176, 560), (-170, 180, 420), (-300, 182, 290), (-460, 180, 236), (-600, 168, 262)]); t = np.linspace(-1, 1, 25)
    out.append(Patch('seat', np.stack([np.column_stack([np.full(25, x) - 70*abs(t)**4, t*hw, z + 80*abs(t)**4]) for x, hw, z in crom(s, 24)]) + o, 'M_CarbonMatte', nd, 32., lod=0, double=True, tol=1.2))
    return out + headrest(spec)


def headrest(spec):
    """Painted U-shaped collar around the helmet; sits on the cockpit rim. It is part of the livery (part 'headrest')."""
    c, k, xc = spec['chassis'], spec['cockpit'], spec['xc']; h = k['headrest']; i = h['inner']; a, b = h['x_dx']
    p = A([(a, i+14), (a+45, i+6), (a+130, i), (b-62, i), (b-24, i-22), (b-6, i*.42), (b, 0)]); half = crom(np.column_stack([p, 0*p[:, 0]]), 46)[:, :2]; F = np.vstack([half, half[:-1][::-1]*[1, -1]]); n = len(F)
    T = np.gradient(F, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); O = np.column_stack([-T[:, 1], T[:, 0]]); O *= np.sign((O*(F - [a+200, 0])).sum(1, keepdims=True)); s = arclen(F); s = np.minimum(s, s[-1]-s)
    back = np.clip((F[:, 0]-(b-110))/110, 0, 1)*np.clip(1-abs(F[:, 1])/i, 0, 1)**.4; ramp = np.sqrt(np.clip(s/70, 0, 1)); w = h.get('width', 58) + 26*back; hh = 3 + h.get('rise', 15)*ramp + h.get('rear_rise', 34)*back; rows = []
    for j in range(n):
        zt = prof(c['top'], [xc + F[j, 0] + O[j, 0]*w[j]*.5])[0] + hh[j]; q = resample(rounded([(6, -118), (0, -30), (4, 0), (w[j], -5), (w[j]+9, -30 - hh[j])], [0, 40, 15, 20, 0], 7), 44)
        rows.append(np.column_stack([F[j, 0] + O[j, 0]*q[:, 0], F[j, 1] + O[j, 1]*q[:, 0], zt + q[:, 1]]))
    P = np.stack(rows) + _x(spec); e0, e1 = P[:1].mean(1, keepdims=True), P[-1:].mean(1, keepdims=True); P = np.concatenate([np.repeat(e0, P.shape[1], 1), P, np.repeat(e1, P.shape[1], 1)])
    N = grid_normals(P); return [Patch('headrest', P, h.get('mat', 'M_Livery'), part='headrest', lod=1, tol=.8, N=N*(np.sign(N[n//2+1, 24, 2]) or 1))]


# ------------------------------------------------------------------ driver
def torso_loft():
    # spine point (x, z), half width, half depth; from the neck down
    S = A([(-168, 690, 62, 58), (-178, 655, 84, 62), (-196, 618, 168, 76), (-226, 566, 196, 100), (-290, 480, 184, 116), (-380, 400, 166, 112), (-500, 335, 172, 104)]); return pchip(np.arange(7), S, np.linspace(0, 6, 34))


def bones(spec):
    """Shoulder, elbow and wrist of the left arm (design frame) with the wheel straight."""
    k = spec['cockpit']; o, W = wheel_frame(spec); return A(k.get('shoulder_dx', [-214, 176, 612])) + _x(spec), A(k.get('elbow_dx', [-397, 188, 376])) + _x(spec), o + W @ A(WRIST)


def driver(spec):
    k = spec['cockpit']; o = _x(spec); nd = 'driver'; out = []; q = torso_loft(); C = np.column_stack([q[:, 0], 0*q[:, 0], q[:, 1]]); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); F = np.cross([0, 1, 0], T); F *= np.sign(F[:, 2:3]); a = np.linspace(0, 2*np.pi, 41)
    e = lambda v, p: np.sign(v)*abs(v)**(2/p); G = np.stack([c + np.outer(e(np.cos(a), 2.5)*w, [0, 1, 0]) + np.outer(e(np.sin(a), 2.5)*d, f) for c, f, (_, _, w, d) in zip(C, F, q)]); out.append(Patch('torso', G + o, 'M_Suit', nd, 60., lod=0, tol=1.2))
    surf = lambda j, y: C[j] + A([0, y, 0]) + F[j]*q[j, 3]*max(0, 1-min(1, abs(y)/q[j, 2])**2.5)**.4
    def strap(y, lo, hi, w, name, lift=5, mat='M_Belt', th=2.4):                # webbing that lies on the chest
        L = [[surf(j, y(j) + s*w/2) + F[j]*lift for s in (-1, -.5, 0, .5, 1)] for j in range(lo, hi)]; both(out, Patch(name, plate(crom_rows(A(L)), th, 2) + o, mat, nd, lod=0, tol=.8))
    y1 = lambda u: np.interp(u, [3, 10, 24], [66, 74, 22]); strap(y1, 2, 25, 46, 'belt_shoulder_L'); strap(lambda u: np.interp(u, [24, 32], [26, 128]), 24, 33, 44, 'belt_lap_L', 7); strap(y1, 5, 14, 58, 'belt_pad_L', 11, 'M_Headrest', 8)
    i = 24; b = surf(i, 0) + F[i]*10; Bm = np.column_stack([F[i], [0, 1, 0], np.cross(F[i], [0, 1, 0])]); out.append(Patch('buckle', revolve(rounded([(-8, 34), (6, 33), (10, 24), (10, 0)], [0, 5, 4, 0], 3), 33, axis='x') @ Bm.T + b + o, 'M_Metal', nd, lod=0, out=tuple(b - F[i]*60 + o)))
    # arms: two bones per side, own nodes so the engine can keep the hands on the rim (see README, "Arms")
    sh, el, wr = bones(spec); t = np.linspace(0, 1, 16); L = np.stack([sh + (el-sh)*s for s in np.linspace(-.10, 1.06, 16)]); both(out, Patch('upperarm_L', cap(sweep(L, superellipse(1, 1, 2.1, 24), scale=np.interp(t, [0, .1, .35, .8, 1], [38, 58, 58, 50, 34]))), 'M_Suit', 'upperarm_L', 60., lod=0, tol=1.2))
    t = np.linspace(0, 1, 22); L = np.stack([el + (wr-el)*s for s in np.linspace(-.12, 1.03, 22)]); rr = np.interp(t, [0, .08, .3, .8, 1], [30, 46, 47, 36, 29]) * (1 + .016*np.sin(np.arange(22)*2.2)); both(out, Patch('forearm_L', cap(sweep(L, superellipse(1.04, .94, 2.1, 26), scale=rr)), 'M_Suit', 'forearm_L', 60., lod=0, tol=1.))
    both(out, Patch('thigh_L', sweep(crom([(-470, 78, 330), (-640, 96, 380), (-850, 92, 430), (-1010, 80, 370)], 16) + o, superellipse(1, 1, 2.1, 22), scale=np.linspace(84, 54, 16)), 'M_Suit', nd, 60., lod=0, tol=1.5))
    hz = crom([(-306, 84, 634), (-240, 92, 668), (-180, 90, 690), (-128, 60, 704), (-108, 0, 710)], 22); hz = np.vstack([hz, hz[:-1][::-1]*[1, -1, 1]]); out.append(Patch('hans', sweep(hz + o, superellipse(9, 26, 3, 16), up=(0, .3, 1)), 'M_CarbonMatte', nd, 32., lod=0, tol=1.))
    return out + helmet(spec)


def crom_rows(L): return np.stack([crom(L[:, j], 26) for j in range(L.shape[1])], 1)


def helmet_radius(az, el, a, b, c, n=2.22):
    d = np.stack([-np.cos(az)*np.cos(el), np.sin(az)*np.cos(el), np.sin(el)], -1); r = (abs(d[..., 0]/a)**n + abs(d[..., 1]/b)**n + abs(d[..., 2]/c)**n)**(-1/n); g = lambda v, s: np.exp(-(v/s)**2); az = (az+np.pi) % (2*np.pi) - np.pi
    r = r * (1 + .10*g(az, .75)*g(el+.62, .34) - .035*g(az, 1.2)*g(el+.08, .22) + .035*g(abs(az)-np.pi, .7)*g(el-.25, .35) + .02*g(az, .5)*g(el-.75, .25)); return d, r


def helmet(spec):
    """Shell UV: u = 0.5 + azimuth/360 (0.5 = front centre, towards the driver's left = larger u), v = (elevation + 60)/150."""
    k = spec['cockpit']; s = k.get('helmet_scale', 1.)*A([143, 122, 133]); nd = 'driver_helmet'; o = A(k['helmet_dx']) + _x(spec); th = np.radians(k.get('head_pitch', 0)); Rm = A([[np.cos(th), 0, -np.sin(th)], [0, 1, 0], [np.sin(th), 0, np.cos(th)]]); cf = dict(mat='M_CarbonMatte', node=nd, chart=32., lod=0)
    def shell(az, el, lift=0): d, r = helmet_radius(az, el, *s); return d*(r + lift)[..., None]
    az = np.linspace(-np.pi, np.pi, 73); el = np.radians(np.linspace(-60, 90, 44)); E, Z = np.meshgrid(el, az); P = shell(Z, E); P[..., 2] = np.maximum(P[..., 2], -112 - 6*np.cos(Z)); out = [Patch('helmet', P @ Rm.T + o, 'M_Helmet', nd, np.stack([.5 + Z/(2*np.pi), (np.degrees(E)+60)/150], -1), lod=0, cu=True, tol=.4)]
    az = np.radians(np.linspace(-104, 104, 45)); e = np.linspace(0, 1, 14); A2, E2 = np.meshgrid(az, e, indexing='ij'); f = np.cos(np.clip(abs(A2)-1., 0, None)*1.15); E3 = np.radians(-4 + (E2-.5)*36*f - 3*np.cos(A2)*(1-E2)); edge = np.minimum(np.minimum(E2, 1-E2)*12, np.minimum(np.linspace(0, 1, 45), np.linspace(1, 0, 45))[:, None]*30)
    out.append(Patch('visor', shell(A2, E3, 3.2*np.clip(edge, 0, 1)**.5 - .4) @ Rm.T + o, 'M_Visor', nd, lod=0, out=tuple(o), tol=.4))
    for y in (-1, 1): out.append(Patch(f'visor_pivot{y}', (revolve([(0, 15), (4, 14), (6, 10), (6, 0)], 21)*[1, y, 1] + [-26, y*s[1]*.985, -2]) @ Rm.T + o, out=tuple(o), **cf))
    t = np.linspace(-.5, .5, 9)
    for j, (a, e, l) in enumerate(((.32, .92, 44), (-.32, .92, 44), (2.75, .55, 54), (-2.75, .55, 54))): out.append(Patch(f'helmet_fin{j}', plate(ruled(shell(a+0*t, e+t*l/130, 1), shell(a+0*t, e+t*l/130, 1 + 8*np.cos(t*np.pi)), 4), 5) @ Rm.T + o, **cf))
    t = np.linspace(-.42, .42, 15); out.append(Patch('chin_vent', np.stack([shell(t, -.80+0*t, 1.2), shell(t, -.68+0*t, 1.2)]) @ Rm.T + o, 'M_Duct', nd, lod=0, out=tuple(o))); return out


# ------------------------------------------------------------------ steering wheel
WRIST = (142, -92, 40)                                                          # left wrist in the wheel frame (left, up, towards the driver)


def wheel_frame(spec):
    """Origin and 3x3 matrix (columns: car left, up along the face, towards the driver) of the steering wheel."""
    k = spec['cockpit']; t = np.radians(k['wheel_tilt']); return A(k['wheel_dx']) + _x(spec), np.column_stack([[0, 1, 0], [-np.sin(t), 0, np.cos(t)], [np.cos(t), 0, np.sin(t)]])


def steering_wheel(spec):
    """Rim, buttons, rotaries, paddles, display and gloves. Everything here turns with the wheel."""
    o, W = wheel_frame(spec); L = spec['cockpit'].get('layout') or LY; g = lambda n: L.get(n, getattr(LY, n)) if isinstance(L, dict) else getattr(L, n); nd = 'steering_wheel'; out = []; sc = spec['cockpit'].get('wheel_width', 284)/284
    def add(name, P, mat, chart=None, **q):
        p = Patch(name, A(P)*sc @ W.T + o, mat, q.pop('node', nd), chart, lod=0, **q); p.out = p.out if isinstance(p.out, str) else tuple(A(p.out)*sc @ W.T + o); out.append(p); return p
    r = lambda P: A(P)*[-1, 1, 1]                                              # layout: driver's right is +p; the wheel frame: car left is +x
    xy = lambda P, x, y: A(P)[..., [0, 2, 1]] + [x, y, 0]                       # revolve (axis y) -> axis towards the driver
    ol = g('OUTLINE'); full = [*ol, *[(-x, y) for x, y in ol[-2:0:-1]]]; rr = [30, 22, 26, 14, 14, 26, 18, 26, 24, 30, 24, 26, 18, 26, 14, 14, 26, 22]; Bo = rounded(full, rr if len(full) == len(rr) else 18, 6, closed=True); Bo = np.vstack([Bo, Bo[:1]])
    c = A([0, 4]); f = A(g('FACE')); u = (Bo-c)/np.linalg.norm(Bo-c, axis=1, keepdims=True); ring = lambda k, z, ins=0: np.column_stack([c + (Bo-c)*k - u*ins, np.full(len(Bo), float(z))])
    M = np.stack([ring(0, 9), ring(.4, 9), ring(.8, 9), ring(1, 9, 3), ring(1, 8.2, 1), ring(1, 6), ring(1, -8), ring(1, -12, 3), ring(.7, -14), ring(0, -14)]); add('wheel_body', r(M), 'M_WheelFace', M[..., :2]/f + .5, tol=.4)
    x, y, w, h = g('DISPLAY'); fr = [(rbox2(w+2*e, h+2*e, 4+e, 4) + [x, y], z) for e, z in ((7, 9), (6, 13), (2, 13.5), (0, 11))]; add('display_frame', r(np.stack([np.column_stack([q, np.full(len(q), z)]) for q, z in fr])), 'M_CarbonMatte', 32., tol=.4, out=(-x, y, -400)); U = np.stack(np.meshgrid(np.linspace(0, 1, 5), [0, 1]), -1).astype(float)
    quad = lambda x, y, w, h, z: r(np.stack([np.column_stack([np.linspace(x-w/2, x+w/2, 5), np.full(5, yy), np.full(5, z)]) for yy in (y-h/2, y+h/2)])); add('wheel_display', quad(x, y, w, h, 11.6), 'M_Display', U, node='wheel_display', out=(0, 0, -400))
    x, y, w, h = g('SHIFT'); add('shift_lights', quad(x, y, w, h, 10.4), 'M_ShiftLight', U, node='shift_lights', out=(0, 0, -400))
    cell = lambda i, P, R0, ctr: np.stack([(i % 8 + .5 + (P[..., 0]-ctr[0])/R0*.46)/8, 1 - (i//8 + .5 - (P[..., 1]-ctr[1])/R0*.46)/4], -1)
    for i, (x, y, R0, _, _) in enumerate(g('BUTTONS')):
        P = xy(revolve(rounded([(9, R0), (14.5, R0*.97), (15.6, R0*.6), (15.8, 0)], [0, 1.6, 2, 0], 3), 25), x, y); add(f'button{i}', r(P), 'M_Button', cell(i, P, R0, (x, y)), tol=.4, out=(-x, y, -60))
        add(f'button_ring{i}', r(xy(revolve([(8.5, R0+2.6), (11.6, R0+2.2), (11.6, R0+.7), (9, R0+.5)], 25), x, y)), 'M_Metal' if i % 3 == 0 else 'M_CarbonMatte', 32., out=(-x, y, -60))
    for j, (x, y, R1, R0, _) in enumerate(g('ROTARIES')):
        P = xy(revolve(rounded([(9, R0+1.4), (20, R0+.4), (22, R0-1), (22, 0)], [0, 2, 1, 0], 3), 41), 0, 0); k = 1 + .05*np.cos(np.arange(41)*np.pi)[:, None]*(P[..., 2] < 20.5); P[..., 0] *= k; P[..., 1] *= k; P = P + [x, y, 0]; add(f'rotary{j}', r(P), 'M_Button', cell(24+j, P, R0+1.4, (x, y)), tol=.4, out=(-x, y, -60))
    for s, n in ((1, 'R'), (-1, 'L')):                                         # grips, thumbwheels, spokes, paddles; s = +1 is the driver's right
        m = lambda P, s=s: r(A(P)*[s, 1, 1]); t = np.linspace(0, 1, 34)
        add('grip_'+n, m(cap(sweep(crom([(108, 50, 1), (124, 38, 2), (132, 12, 3), (132, -20, 4), (124, -50, 6), (104, -78, 9)], 34), superellipse(1, 1.18, 2.4, 26), scale=np.interp(t, [0, .12, .3, .5, .75, .95, 1], [11, 14, 14.5, 13, 14.5, 12.5, 8]), up=(0, 0, 1)))), 'M_Grip', 40., tol=.5)
        add('spoke_low_'+n, m(sweep(crom([(78, -2, 0), (100, -1, 1), (128, -4, 2)], 8), superellipse(10, 11, 3, 18), up=(0, 0, 1))), 'M_Grip', 40., tol=.6)
        for y in (33, -18): P = revolve([(-7, 0), (-7, 11), (-5, 12.5), (5, 12.5), (7, 11), (7, 0)], 33); kk = 1 + .035*np.cos(np.arange(33)*np.pi)[:, None]; P[..., 0] *= kk; P[..., 2] *= kk; add(f'thumbwheel{y}_{n}', m(P[..., [1, 0, 2]] + [92 if y < 0 else 104, y, 2]), 'M_Caliper', tol=.6)
        X = np.linspace(48, 122, 14); add('paddle_'+n, m(plate(np.stack([np.column_stack([X, 10 + yy*(34 + 10*np.sin((X-48)/74*2.4)), -34 - 6*np.cos((X-48)/74*1.5)]) for yy in np.linspace(-1, 1, 7)]), 4)), 'M_Carbon', 32., tol=.6)
        X = np.linspace(40, 104, 10); add('clutch_'+n, m(plate(np.stack([np.column_stack([X, -40 - (X-40)*.32 + yy*11, -40 + 0*X]) for yy in (-1, 0, 1)]), 4)), 'M_CarbonMatte', 32., tol=.8)
        if spec['cockpit'].get('hands', True): _glove(add, m, n, spec['cockpit'].get('glove_label'))
    out.append(Patch('quick_release', xy(revolve(rounded([(-14, 40), (-30, 36), (-34, 27), (-60, 26)], [0, 3, 3, 0], 3), 33), 0, 0) @ W.T + o, 'M_Metal', nd, lod=0)); return out


def _glove(add, m, n, label=None):
    """Right-hand glove around the grip in (p, q, r); m mirrors it for the left. label: a name from layout.GLOVE_LABELS (white lettering facing the driver)."""
    sec = superellipse(1, 1, 2.2, 18); f = lambda C, r: cap(sweep(crom(C, 16), sec, scale=np.interp(np.linspace(0, 1, 16), np.linspace(0, 1, len(r)), r))); mat = 'M_Glove'; t = np.linspace(0, 1, 20); up = (-.35, .1, 1)
    # back of the hand: from the wrist up and over the outside of the grip
    H = crom([(143, -96, 42), (143, -70, 36), (144, -42, 27), (146, -14, 17), (146, 8, 11)], 20); hs = np.column_stack([np.interp(t, [0, .3, .7, 1], [22, 21, 19, 12]), np.interp(t, [0, .3, .65, .9, 1], [29, 33, 36, 32, 20])])
    add('hand_'+n, m(cap(sweep(H, superellipse(1, 1, 2.6, 26), scale=hs, up=up))), mat, 50., tol=.6)
    # ball of the thumb: fills the space between hand and thumb, the part the driver sees most
    W = crom([(141, -92, 42), (138, -66, 39), (134, -40, 34), (131, -14, 26), (131, 8, 17)], 22); w = np.interp(np.linspace(0, 1, 22), [0, .25, .55, .8, 1], [23, 24, 20, 15, 8]); add('thenar_'+n, m(cap(sweep(W, superellipse(1, 1, 2.15, 26), scale=np.column_stack([w, w*.92]), up=(0, 0, 1)))), mat, 50., tol=.5)
    for j in range(4):                                                          # fingers curl round the outside and behind
        y = 20 - j*19.5; b = 1 - .05*abs(j-1); x = 132 - .0022*(y+4)**2 + (4 if j == 3 else 0); add(f'finger{j}_{n}', m(f([(x+13, y-6, 20), (x+21, y-1, 8), (x+19, y+1, -9), (x+4, y+1, -19), (x-13, y, -17), (x-19, y-1, -11)], [10.5*b, 11.5*b, 10.8*b, 10.4*b, 9.6*b, 7.4*b])), mat, 50., tol=.6)
        add(f'knuckle{j}_{n}', m(rbox((13, 13, 8), 4) + [x+23, y-2, 9]), 'M_Headrest', 60., tol=.8)
    add('thumb_'+n, m(f([(134, -44, 38), (130, -24, 36), (124, -4, 29), (118, 14, 22), (113, 27, 18)], [16, 15.5, 13, 11.4, 8.5])), mat, 50., tol=.5)
    add('cuff_'+n, m(sweep(crom([(143, -84, 41), (142, -108, 46), (140, -134, 53), (138, -152, 58)], 12), superellipse(1, 1, 2.4, 26), scale=np.column_stack([np.interp(np.linspace(0, 1, 12), [0, .2, 1], [25, 30, 36]), np.interp(np.linspace(0, 1, 12), [0, .2, 1], [33, 37, 41])]), up=up)), mat, 50., tol=.6, double=True)
    add('cuff_band_'+n, m(sweep(crom([(142.5, -96, 43.4), (142, -108, 46)], 4), superellipse(1, 1, 2.4, 26), scale=np.column_stack([np.linspace(30, 32, 4), np.linspace(37.6, 39, 4)]), up=up)), 'M_Belt', tol=.6, double=True)
    names = list(LY.GLOVE_LABELS)
    if label in names:                                                          # curved strip on the side of the hand that faces the driver; the left hand reads upwards, the right hand downwards
        i, k = names.index(label), len(names); q = np.linspace(.08, .74, 14); g = lambda C: np.stack([np.interp(q, t, C[:, j]) for j in range(C.shape[1])], 1); a = np.radians(np.linspace(52, 128, 9)); e = lambda v: np.sign(v)*abs(v)**(2/2.6)
        P = sweep(g(H), np.column_stack([e(np.cos(a)), e(np.sin(a))]), scale=g(hs)+.9, up=up, closed=False).transpose(1, 0, 2); P = P if P[-1, :, 0].mean() > P[0, :, 0].mean() else P[::-1]
        u = np.linspace(1, 0, 14) if n == 'R' else np.linspace(0, 1, 14); v = np.linspace((k-1-i)/k, (k-i)/k, 9); add('glove_label_'+n, m(P), 'M_GloveLabel', np.stack(np.meshgrid(u, v), -1), tol=.3, out=(0, 0, -400))
