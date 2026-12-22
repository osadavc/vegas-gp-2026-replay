"""Points seen in several solved views -> design position (mm). Studio and race photos carry the ride-height offset, the T-cam does not need it."""
import json, os, numpy as np; from scipy.optimize import least_squares; from scipy.spatial.transform import Rotation as Ro
M = os.path.dirname(os.path.abspath(__file__)); BA = json.load(open(M+'/ba.json'))['cams']; import sys; sys.path.insert(0, M)
import tcam; TC = json.load(open(M+'/cam_tcam.json'))
def cam(v):
    if v in BA: return BA[v], (2200, 1650), (0, 0)
    j = json.load(open(f'{M}/cam_{v}.json')); return j['cam'][:7], j['WH'], [k*100 for k in j['cam'][7:9]] or (0, 0)
def pj(v, P):
    if v == 'tcam': return tcam.proj(TC, P)[0]
    c, WH, q = cam(v); z = P[2] + 12.7 + q[0] + (26.3+q[1]-q[0])*P[0]/3400; X = Ro.from_rotvec(c[:3]).as_matrix()@(np.array([P[1], P[0], z])-np.array(c[3:6])*1000); f = c[6]*1000; return np.array([WH[0]/2+f*X[0]/X[2], WH[1]/2+f*X[1]/X[2]])
def mmpx(v, P): return max(np.abs(pj(v, np.array(P)+[0, 10, 0])-pj(v, P)).max(), np.abs(pj(v, np.array(P)+[0, 0, 10])-pj(v, P)).max())/10
def tri(ob, g):
    s = {v: mmpx(v, g) for v in ob}; f = lambda p: np.concatenate([(pj(v, p)-np.array(o))/s[v] for v, o in ob.items()]); r = least_squares(f, g, x_scale=50, loss='soft_l1', f_scale=10); return r.x.round().tolist(), {v: ((pj(v, r.x)-np.array(o))/s[v]).round().astype(int).tolist() for v, o in ob.items()}
if __name__ == '__main__':
    for n, ob, g in [('blade tip L', dict(TOP=(922, 766.5), mex=(2083, 1099), lvtop=(3675, 821), tcam=(857, 690)), [1018, 190, 710]),
     ('blade tip L, race only', dict(mex=(2083, 1099), lvtop=(3675, 821), tcam=(857, 690)), [1018, 190, 710]), ('blade tip R', dict(TOP=(924, 891), lvtop=(3516, 803), tcam=(1290, 690)), [1018, -190, 710])]: print(n, *tri(ob, g))
