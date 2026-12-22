"""Solves the studio close-ups (DH = halo from the front, DC = cockpit from above) on points already solved in ba.json / joint_pts.json, saves cam_DH.json and cam_DC.json."""
import json, os, numpy as np; from scipy.optimize import least_squares; from scipy.spatial.transform import Rotation as Ro
M = os.path.dirname(os.path.abspath(__file__)); W = (2200, 1650)
def pr(c, P): P = np.atleast_2d(P).astype(float)[:, [1, 0, 2]]; X = (P-np.array(c[3:6])*1000)@Ro.from_rotvec(c[:3]).as_matrix().T; f = c[6]*1000; return np.column_stack([W[0]/2+f*X[:, 0]/X[:, 2], W[1]/2+f*X[:, 1]/X[:, 2]])
def look(C, T, f): z = np.array(T)-C; z = z/np.linalg.norm(z); up = np.array([0, 0, 1.]) if abs(z[2]) < .95 else np.array([0, 0, 1.]); return z
# x, y, z (studio) : u, v, weight
DH = [((658, 0, 703), 1106, 1155, 1), ((309, 0, 682), 1105, 1325, 1), ((475, 0, 708), 1106, 1213, .6), ((906, -102, 690), 970, 1060, 1), ((906, 102, 690), 1235, 1059, 1), ((839, -98.5, 690), 968, 1083, .8), ((839, 98.5, 690), 1238, 1083, .8),
      ((1858, -125, 1126), 956, 217, .7), ((1858, 126, 1126), 1272, 217, .7), ((3400, 735, 710), None, 289, .4), ((1125, 692, 755), None, None, 0)]
DC = [((1858, -125, 1127), 1201, 748, 1), ((1858, 126, 1126), 1201, 937, 1), ((2028, 125, 1119), 1324, 937, 1), ((906, -102, 690), 524, 765, 1), ((906, 102, 690), 524, 908, 1), ((2120, 339, 717), 1390, 1090, .0), ((1183, 356, 635), 735, 1080, .0), ((2121, 0, 1046), 1390, 843, .8)]
def solve(ob, g):
    def f(c):
        r = []
        for P, u, v, w in ob:
            q = pr(c, P)[0]; r += [w*(q[0]-u)] if u is not None else []; r += [w*(q[1]-v)] if v is not None else []
        return r
    return least_squares(f, g, x_scale=[.1, .1, .1, 1, 1, 1, 1], loss='soft_l1', f_scale=3)
def start(C, T, up):                                                           # rotation world(y,x,z) -> camera (right, down, forward)
    C, T = np.array(C, float), np.array(T, float); z = T-C; z /= np.linalg.norm(z); x = np.cross(z, up); x /= np.linalg.norm(x); y = np.cross(z, x); return np.stack([x, y, z])
if __name__ == '__main__':
    ba = json.load(open(M+'/ba.json'))['cams']
    for n, ob, gs in (('DC', DC, [[*ba['TOP'][:3], 0, x, h, f] for x in (1.4, 1.6) for h, f in ((17, 9.5), (10, 5.5))]), ('DH', DH, None)):
        if gs is None:
            gs = []
            for d, h, f in ((6, 4, 5), (9, 5, 8), (12, 7, 11), (5, 2.5, 4)):
                R = start((0, 1.0-d, h), (0, 1.0, .7), (0, 0, 1)); s = [R, R*np.array([[-1], [-1], [1]]), R*np.array([[-1], [1], [1]]), R*np.array([[1], [-1], [1]])]
                gs += [[*Ro.from_matrix(q).as_rotvec(), 0, 1.0-d, h, f] for q in s if np.linalg.det(q) > 0]
        best = min((solve(ob, g) for g in gs), key=lambda r: r.cost); c = best.x.tolist(); print(n, 'cost', round(best.cost, 2), 'camera y,x,z', np.round(c[3:6], 2), 'f', round(c[6], 2))
        print('  ', [(P, (np.round(pr(c, P)[0]-[u or 0, v or 0])*[u is not None, v is not None]).astype(int).tolist()) for P, u, v, w in ob if w])
        json.dump({'cam': c+[0, 0], 'WH': list(W)}, open(f'{M}/cam_{n}.json', 'w'))
