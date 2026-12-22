"""Measure on the solved photos. m=M(); m.plane('side',[(px,py),...],y=0) ; m.tri({'over':(px,py),'start':(..)},y0=True) ; m.proj('side',[[x,y,z],..])"""
import json,os,numpy as np
from scipy.optimize import least_squares
D=os.path.dirname(os.path.abspath(__file__))
class M:
    def __init__(s): s.c=json.load(open(D+'/cameras.json')); s.lm=json.load(open(D+'/landmarks.json'))
    def cam(s,p): c=s.c[p]; return np.array(c['pos']),np.array(c['R']),c['f'],np.array(c['wh'])/2
    def proj(s,p,P): C,R,f,o=s.cam(p); q=(np.atleast_2d(np.array(P,float))-C)@R.T; return q[:,:2]/q[:,2:]*f+o
    def ray(s,p,px): C,R,f,o=s.cam(p); d=np.append((np.array(px,float)-o)/f,1)@np.linalg.inv(R).T; return C,d/np.linalg.norm(d)
    def plane(s,p,pts,x=None,y=None,z=None):
        out=[]
        for q in pts:
            C,d=s.ray(p,q); k,v=(0,x) if x is not None else (1,y) if y is not None else (2,z); out.append(C+d*(v-C[k])/d[k])
        return np.array(out)
    def tri(s,obs,y0=False,g=(1000,0,500)):
        f=lambda P:np.concatenate([(s.proj(p,[P[0],0 if y0 else P[1],P[2]])[0]-np.array(o[:2]))/(o[2] if len(o)>2 else 1) for p,o in obs.items()]+[[0.]])
        r=least_squares(f,np.array(g,float),loss='soft_l1',x_scale=[100,100,100]); P=r.x.copy(); 
        if y0: P[1]=0
        return P,float(np.abs(f(r.x)).max())
