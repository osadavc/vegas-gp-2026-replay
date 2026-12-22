import numpy as np, json
from scipy.spatial.transform import Rotation as R
B=json.load(open('/private/tmp/claude-501/s/322996098258/scratchpad/audi/ba.json')); W,H=2200,1650
def ray(v,u,w,cams=None,WH=(W,H)):
    c=(cams or B['cams'])[v]; C=np.array(c[3:6])*1000; f=c[6]*1000
    d=R.from_rotvec(c[:3]).as_matrix().T@np.array([(u-WH[0]/2)/f,(w-WH[1]/2)/f,1]); return C,d
def at(v,u,w,axis,val,**k): # axis: 'y' lateral,'x' rearward,'z' up  -> returns (x,y,z) design
    C,d=ray(v,u,w,**k); i={'y':0,'x':1,'z':2}[axis]; t=(val-C[i])/d[i]; p=C+t*d; return round(p[1]),round(p[0]),round(p[2])
def proj(v,x,y,z,cams=None,WH=(W,H)):
    c=(cams or B['cams'])[v]; q=R.from_rotvec(c[:3]).as_matrix()@(np.array([y,x,z])-np.array(c[3:6])*1000); f=c[6]*1000
    return WH[0]/2+f*q[0]/q[2],WH[1]/2+f*q[1]/q[2]
