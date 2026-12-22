"""Pose of the 2026 pole-lap onboard camera at a lap position, for same-angle comparisons: polecam.py s [s ...] -> 's x,y,z,yaw,pitch,roll,fov' per line.
Render at 1920 x 1080 and keep rows 363-833: that is the 1920 x 470 onboard picture (focal length 1171 px, horizon at row 177, camera 1.083 m above the road; path from survey.WALLS)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/../../../data/scripts/geo')
from kit import *
import survey as V
W_ = np.array(V.WALLS, float); gs = np.arange(0, L, 1.); gc = wl(gs)-np.interp(gs, W_[:, 0], W_[:, 1]); kr = np.exp(-.5*(np.arange(-45, 46)/15)**2); kr /= kr.sum(); gc = np.convolve(np.r_[gc[-45:], gc, gc[:45]], kr, 'valid')
for a in sys.argv[1:]:
    s = float(a); q = P(np.array([s, s+3., s-3.]), np.interp(np.array([s, s+3., s-3.]) % L, gs, gc), 1.083); d = q[1]-q[2]; print(a, '%.2f,%.2f,%.2f,%.3f,%.3f,0,49.5' % (*q[0], math.degrees(math.atan2(d[0], d[2])), math.degrees(math.atan2(d[1], math.hypot(d[0], d[2])))))
