import sys,json; sys.path.insert(0,'/private/tmp/claude-501/s/322996098258/scratchpad/audi/tools')
import numpy as np
from scipy.spatial.transform import Rotation as R
D='/private/tmp/claude-501/s/322996098258/scratchpad/audi/'
class Cam:
    def __init__(s,f): j=json.load(open(D+f)); s.c=j['cam']; s.WH=j['WH']; s.dz=[v*100 for v in s.c[7:9]] if len(s.c)>7 else [0,0]
    def at(s,u,w,ax,val):
        c=s.c; C=np.array(c[3:6])*1000; f=c[6]*1000
        d=R.from_rotvec(c[:3]).as_matrix().T@np.array([(u-s.WH[0]/2)/f,(w-s.WH[1]/2)/f,1]); i={'y':0,'x':1,'z':2}[ax]; p=C+(val-C[i])/d[i]*d
        return round(p[1]),round(p[0]),round(p[2])
    def proj(s,x,y,z):
        c=s.c; q=R.from_rotvec(c[:3]).as_matrix()@(np.array([y,x,z])-np.array(c[3:6])*1000); f=c[6]*1000
        return s.WH[0]/2+f*q[0]/q[2],s.WH[1]/2+f*q[1]/q[2]

    def curve(s,u,w,fx,side=1,dz=0):
        """point on ray where x = fx(|y|); returns design x,y,z (ride-height corrected to the nominal frame)"""
        c=s.c; C=np.array(c[3:6])*1000; f=c[6]*1000
        d=R.from_rotvec(c[:3]).as_matrix().T@np.array([(u-s.WH[0]/2)/f,(w-s.WH[1]/2)/f,1])
        ts=np.linspace(0,1,400001)*0; best=None
        # param by y in [-950,950]
        ys=np.linspace(-1000,1000,8001); t=(ys-C[0])/d[0]; X=C[1]+t*d[1]; Z=C[2]+t*d[2]
        e=np.abs(X-fx(np.abs(ys))); m=(ys*side>0); i=np.where(m)[0][np.argmin(e[m])]
        zz=Z[i]-(s.dz[0]+(s.dz[1]-s.dz[0])*X[i]/3400)
        return round(X[i]),round(ys[i]),round(zz)
    def nom(s,u,w,ax,val):
        """like at(), but z converted to the nominal frame (val for z also nominal)"""
        for k in range(3):
            v=val if ax!='z' else val+dzv if k else val
            p=s.at(u,w,ax,v); dzv=s.dz[0]+(s.dz[1]-s.dz[0])*p[0]/3400
        return p[0],p[1],round(p[2]-dzv)
