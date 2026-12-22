"""Pinhole camera fit in the design frame (mm; x rearward, y left, z up). Left-handed frame, so x is flipped inside."""
import numpy as np, json
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R
WB=3400.
def look(p,size):
    # p: cam pos (3, metres), rotvec(3), log f, cx,cy
    return p
class Cam:
    def __init__(s,size,p): s.size=size; s.p=np.array(p,float)
    def proj(s,X,p=None):
        p=s.p if p is None else p
        X=np.atleast_2d(np.asarray(X,float))*[-1,1,1]; C=p[:3]*1000; r=R.from_rotvec(p[3:6]).as_matrix(); f=np.exp(p[6])
        c=(X-C)@r.T   # camera coords: x right, y down, z forward
        return np.c_[p[7]+f*c[:,0]/c[:,2], p[8]+f*c[:,1]/c[:,2]]
    def ray(s,uv):
        p=s.p; uv=np.atleast_2d(np.asarray(uv,float)); r=R.from_rotvec(p[3:6]).as_matrix(); f=np.exp(p[6])
        d=np.c_[(uv[:,0]-p[7])/f,(uv[:,1]-p[8])/f,np.ones(len(uv))]@r
        return p[:3]*1000*[-1,1,1],d*[-1,1,1]
    def on(s,uv,axis,val):
        C,d=s.ray(uv); k=(val-C[axis])/d[:,axis]; return C+d*k[:,None]
    def fit(s,X,uv,w=None,fix_pp=True,pp_sigma=60,fprior=None,free=None):
        X=np.asarray(X,float); uv=np.asarray(uv,float); w=np.ones(len(X)) if w is None else np.asarray(w,float)
        c0=np.array([s.size[0]/2,s.size[1]/2]); p0=s.p.copy()
        def res(q):
            e=(s.proj(X,q)-uv)*w[:,None]; r=[e.ravel(),(q[7:9]-c0)/(0.5 if fix_pp else pp_sigma)]
            if fprior: r.append([(q[6]-np.log(fprior[0]))/fprior[1]])
            return np.concatenate(r)
        o=least_squares(res,p0,x_scale=[1,1,1,.01,.01,.01,.1,50,50],loss='soft_l1',f_scale=4,max_nfev=4000)
        s.p=o.x; e=s.proj(X)-uv; s.err=e; return s
def start(size,cam,target,f):
    """initial guess: camera position and target in mm"""
    cam=np.array(cam,float)*[-1,1,1]; t=np.array(target,float)*[-1,1,1]; z=t-cam; z/=np.linalg.norm(z); x=np.cross(z,[0,0,1.]); x/=np.linalg.norm(x); y=np.cross(z,x)
    return Cam(size,np.r_[cam/1000,R.from_matrix(np.array([x,y,z])).as_rotvec(),np.log(f),size[0]/2,size[1]/2])
def report(c,names):
    for n,e in zip(names,c.err): print(f'  {n:28s} {e[0]:7.1f} {e[1]:7.1f}')
    print('  rms %.2f px  f=%.0f  cam=%s  pp=%s'%(np.sqrt((c.err**2).mean()),np.exp(c.p[6]),np.round(c.p[:3]*1000*[-1,1,1]),np.round(c.p[7:9])))
def save(c,path): json.dump(dict(size=c.size,p=list(c.p)),open(path,'w'))
def load(path): d=json.load(open(path)); return Cam(d['size'],d['p'])
TY={'FL':(0,770,280,352.5),'FR':(0,-770,280,352.5),'RL':(WB,735,375,355),'RR':(WB,-735,375,355)}
_a=np.linspace(0,2*np.pi,121)
def tyre_pts(k):
    x0,y0,W,Rr=TY[k]; P=[]
    for t,dr in [(0,0),(.3,1),(.41,5),(.46,14),(.49,30),(.5,48)]:
        for s in(-1,1):
            r=Rr-dr; P.append(np.c_[x0+r*np.cos(_a),np.full(len(_a),y0+s*t*W),Rr+r*np.sin(_a)])
    return np.concatenate(P)
TP={k:tyre_pts(k) for k in TY}
def fit_boxes(c,boxes,extra=(),pp_sigma=60,fprior=None,verbose=True):
    """boxes: {'FL':dict(l=,r=,t=,b=)}; extra: [((x,y,z),(u,v),weight)]"""
    c0=np.array([c.size[0]/2,c.size[1]/2]); names=[]; p0=c.p.copy()
    def res(q,full=False):
        out=[]; nm=[]
        for k,b in boxes.items():
            uv=c.proj(TP[k],q); v=dict(l=uv[:,0].min(),r=uv[:,0].max(),t=uv[:,1].min(),b=uv[:,1].max())
            for s,m in b.items(): out.append(v[s]-m); nm.append(k+s)
        for X,m,w in extra:
            uv=c.proj([X],q)[0]
            for i in(0,1):
                if m[i] is not None: out.append(w*(uv[i]-m[i])); nm.append(str(X)+'uv'[i])
        n=len(out); out+=list((q[7:9]-c0)/pp_sigma)
        if fprior: out.append((q[6]-np.log(fprior[0]))/fprior[1])
        return (np.array(out[:n]),nm) if full else np.array(out)
    o=least_squares(res,p0,x_scale=[1,1,1,.01,.01,.01,.1,50,50],loss='soft_l1',f_scale=3,max_nfev=3000)
    c.p=o.x; e,nm=res(c.p,True)
    if verbose:
        print(' '.join(f'{n}:{v:.1f}' for n,v in zip(nm,e)))
        a=c.p[:3]*1000*[-1,1,1]; print('  rms %.2f f=%.0f cam=%s pp=%s'%(np.sqrt((e**2).mean()),np.exp(c.p[6]),np.round(a),np.round(c.p[7:9])))
    return c
