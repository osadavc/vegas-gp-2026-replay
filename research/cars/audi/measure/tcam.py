"""Solves Bortoleto's T-cam (radio rewind 604.4 s, 1920x1080) on points of known size: front tyres, aerial, pitot, mirrors, vanishing point.
Design frame mm: x rearward from the front axle, y left, z up. Prints the pose, the lens and the error of every point."""
import numpy as np, json, os, sys
from scipy.optimize import least_squares
W, H = 1920, 1080
def proj(c, P):                                                                # c: x, y, z, yaw (+ left), pitch, roll, fov (vertical, deg), k1
    x, y, z, yw, pt, rl, fov, k = c; P = np.atleast_2d(P).astype(float); d = P - [x, y, z]
    f = np.array([-np.cos(yw)*np.cos(pt), np.sin(yw)*np.cos(pt), np.sin(pt)]); r = np.array([np.sin(yw), np.cos(yw), 0])*-1; u = np.cross(f, r)*-1; u = u*np.sign(u[2]); r, u = r*np.cos(rl)+u*np.sin(rl), u*np.cos(rl)-r*np.sin(rl)
    X, Y, Z = d@r, d@u, d@f; X, Y = X/Z, Y/Z; q = 1 + k*(X*X+Y*Y); g = H/2/np.tan(np.radians(fov)/2); return np.column_stack([W/2+g*X*q, H/2-g*Y*q])
def tyre(side, yc=770):                                                        # library tyre: tread 280, section 340 at mid sidewall
    a = np.linspace(0, 2*np.pi, 181); L = []
    for dy, rr in ((-170, 288), (-166, 315), (-156, 336), (-140, 349), (-60, 352.5), (60, 352.5), (140, 349), (156, 336), (166, 315), (170, 288)): L.append(np.column_stack([np.cos(a)*rr, np.full(181, side*(yc+dy)), np.sin(a)*rr+352.5]))
    return np.concatenate(L)
TL, TR = tyre(1), tyre(-1)
FAR = [-1e7, 0, 1075]
z_ = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../blender/cars/audi/out/atlas.npz'), allow_pickle=False); m_ = json.loads(str(z_['meta']))
def dense(P):                                                                  # the grid of a patch, four times finer
    u, v = np.linspace(0, P.shape[0]-1, P.shape[0]*3), np.linspace(0, P.shape[1]-1, P.shape[1]*2); i, j = np.clip(u.astype(int), 0, P.shape[0]-2), np.clip(v.astype(int), 0, P.shape[1]-2); a, b = (u-i)[:, None, None], (v-j)[None, :, None]
    return (P[i][:, j]*(1-a)*(1-b) + P[i+1][:, j]*a*(1-b) + P[i][:, j+1]*(1-a)*b + P[i+1][:, j+1]*a*b).reshape(-1, 3)
HALO = np.concatenate([dense(z_[f'P{i}']) for i, q in enumerate(m_) if q['part'] in ('halo', 'halo_in') and z_[f'P{i}'][..., 0].max() > 1500])      # outline from the studio top and side views
def edge(c, row, side):                                                        # outer edge of the halo at an image row
    X = proj(c, HALO[HALO[:, 0] < c[0]-150]); X = X[abs(X[:, 1]-row) < 5]; return (X[:, 0].min() if side < 0 else X[:, 0].max()) if len(X) else (0 if side < 0 else 2400)
RING = HALO[(HALO[:, 0] > 1090) & (HALO[:, 0] < 1200) & (abs(HALO[:, 1]) < 40)]; LEGR = HALO[(HALO[:, 1] < -120) & (HALO[:, 0] > 1190)]
def inner(c, row): X = proj(c, LEGR[LEGR[:, 0] < c[0]-120]); X = X[abs(X[:, 1]-row) < 5]; return X[:, 0].min() if len(X) else 2400
obs = [('vp x', lambda c: proj(c, [FAR[0], c[1], c[2]])[0, 0], 905, 1), ('vp y', lambda c: proj(c, [FAR[0], c[1], c[2]])[0, 1], 195, 1),
 ('FL left', lambda c: proj(c, TL)[:, 0].min(), 408, 1), ('FL top', lambda c: proj(c, TL)[:, 1].min(), 424, 1), ('FL right', lambda c: proj(c, TL)[:, 0].max(), 692, .5),
 ('FR top', lambda c: proj(c, TR)[:, 1].min(), 424, 1), ('FR right', lambda c: proj(c, TR)[:, 0].max(), 1612, 1),
 ('aerial top x', lambda c: proj(c, [309, 0, 894])[0, 0], 1005, 1), ('aerial top y', lambda c: proj(c, [309, 0, 894])[0, 1], 350, 1),
 ('halo top', lambda c: proj(c, HALO[HALO[:, 0] < c[0]-150])[:, 1].min(), 458, 1), *[(f'halo L {v}', lambda c, v=v: edge(c, v, -1), u, .5) for u, v in ((506, 720), (487, 760), (440, 840), (400, 920), (356, 1000))], *[(f'halo R {v}', lambda c, v=v: edge(c, v, 1), u, .5) for u, v in ((1816, 733), (1840, 758), (1880, 792), (1920, 829))],
 *[(f'halo R in {v}', lambda c, v=v: inner(c, v), u, .5) for u, v in ((1608, 751), (1639, 785), (1712, 848), (1760, 893), (1799, 945), (1840, 1000), (1892, 1076))], ('ring low edge', lambda c: proj(c, RING[RING[:, 1] > -30])[:, 1].max(), 581, .5),
 ('mirror L out x', lambda c: proj(c, [1134, 690, 712])[0, 0], 163, .4), ('mirror L out y', lambda c: proj(c, [1134, 690, 712])[0, 1], 740, .4),
 ('mirror L in x', lambda c: proj(c, [1110, 482, 758])[0, 0], 490, .4), ('mirror L in y', lambda c: proj(c, [1110, 482, 758])[0, 1], 618, .4),
 ('mirror R in x', lambda c: proj(c, [1110, -482, 758])[0, 0], 1640, .4), ('mirror R in y', lambda c: proj(c, [1110, -482, 758])[0, 1], 624, .4)]
PRIOR = [(0, 1885, 25), (1, 115, 20), (2, 1085, 20), (5, 0, .02), (7, 0, .12)]    # the lens sits in the front of the T-cam's left arm (housing measured in photos)
def run():
    f = lambda p: [w*(g(list(p))-t) for _, g, t, w in obs] + [3*(p[i]-v)/sd for i, v, sd in PRIOR]
    return list(least_squares(f, [1870, 112, 1075, 0, np.radians(-18), 0, 52, 0], x_scale=[50, 50, 50, .05, .05, .02, 3, .05], loss='soft_l1', f_scale=8).x)
if __name__ == '__main__':
    c = run(); print('pose', np.round(c[:3], 1), 'yaw', round(np.degrees(c[3]), 2), 'pitch', round(np.degrees(c[4]), 2), 'roll', round(np.degrees(c[5]), 2), 'fov', round(c[6], 2), 'k', round(c[7], 4)); print('  '+', '.join(f'{n} {g(c)-t:+.0f}' for n, g, t, _ in obs))
    json.dump(c, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cam_tcam.json'), 'w'))
