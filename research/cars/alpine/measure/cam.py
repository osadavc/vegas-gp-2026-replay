"""Photo camera solver for the A526.
Points are given in the design frame (mm: x rearward from the front axle, y LEFT, z up from the ground). That frame is
left-handed, so everything is solved in right-handed Blender axes (X=y, Y=x, Z=z) and converted at the edges.
picks.json: per photo, 2D picks of known 3D points (wheels, regulation points). solve() fits a pinhole camera;
Cam.proj() design -> pixel; Cam.bp(q, axis, val) sends pixels onto the plane axis=val and returns design-frame points."""
import json,sys,os
import numpy as np
from scipy.optimize import least_squares
H=os.path.dirname(os.path.abspath(__file__))
S=lambda P: np.atleast_2d(np.asarray(P,float))[:,[1,0,2]]
def rot(az,el,roll):
    """az: direction the camera sits at, seen from the car, degrees from the nose (0 = ahead of the car, 90 = car's left)."""
    a,e=np.radians(az),np.radians(el)
    out=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)])  # car -> camera, Blender axes
    d=-out; r=np.cross(d,[0,0,1.0]); r/=np.linalg.norm(r); u=np.cross(r,d); t=np.radians(roll); c,s=np.cos(t),np.sin(t)
    return c*r+s*u,-s*r+c*u,d
T0=np.array([0.,1700.,350.])
class Cam:
    """p = az, el, roll (deg), tx, ty (px, image position of the car's middle), log D (mm), log scale (px/mm at the car's middle)"""
    def __init__(s,p,w,h):
        s.p=np.array(p,float); s.w,s.h=w,h; s.r,s.u,s.d=rot(*s.p[:3]); s.D=np.exp(s.p[5]); s.f=np.exp(s.p[6])*s.D; s.pos=T0-s.d*s.D
        # principal point is the image centre: turn the camera so the car's middle lands at (tx,ty)
        dx,dy=(s.p[3]-w/2)/s.f,(s.p[4]-h/2)/s.f
        z=s.d-0*s.r; fw=z-dx*s.r+dy*s.u; fw/=np.linalg.norm(fw); r=s.r-fw*(s.r@fw); r/=np.linalg.norm(r); s.fw,s.rr=fw,r; s.uu=np.cross(r,fw)
    def proj(s,P):
        V=S(P)-s.pos; z=V@s.fw; return np.stack([s.w/2+s.f*(V@s.rr)/z,s.h/2-s.f*(V@s.uu)/z],1)
    def bp(s,q,axis,val):
        q=np.atleast_2d(np.asarray(q,float)); v=s.fw+((q[:,0]-s.w/2)/s.f)[:,None]*s.rr-((q[:,1]-s.h/2)/s.f)[:,None]*s.uu
        i={'x':1,'y':0,'z':2}[axis]; t=(val-s.pos[i])/v[:,i]; return (s.pos+t[:,None]*v)[:,[1,0,2]]
def solve(rec):
    P=np.array([a[0] for a in rec['picks']],float); Q=np.array([[np.nan if v is None else v for v in a[1]] for a in rec['picks']],float)
    W=np.array([(a[2] if len(a)>2 else 1) for a in rec['picks']],float); M=~np.isnan(Q); w,h=rec['size']; Q0=np.nan_to_num(Q)
    az,el=rec['az'],rec.get('el',2); D0=np.log(rec['D']); r,u,d=rot(az,el,0); X=(S(P)-T0)
    ex=np.ptp(X@r)+np.ptp(X@u); eq=np.nanmax(Q[:,0])-np.nanmin(Q[:,0])+np.nanmax(Q[:,1])-np.nanmin(Q[:,1]); sc=np.log(eq/ex); k=np.exp(sc)
    p0=[az,el,0,np.nanmean(Q[:,0]-k*(X@r)),np.nanmean(Q[:,1]+k*(X@u)),D0,sc]; b=rec.get('b',25)
    rl=rec.get('roll',12); lo=[az-b,el-25,-rl,p0[3]-600,p0[4]-600,D0-2,sc-1.2]; hi=[az+b,min(el+35,88),rl,p0[3]+600,p0[4]+600,D0+2,sc+1.2]
    def res(p):
        c=Cam(p,w,h); return np.concatenate([((c.proj(P)-Q0)*M*W[:,None]).ravel(),[(p[5]-D0)*rec.get('Dw',.5)]])
    o=least_squares(res,p0,bounds=(lo,hi),x_scale=[2,2,1,50,50,.3,.1],max_nfev=5000); c=Cam(o.x,w,h); return c,c.proj(P)-Q
def get(name):
    c=json.load(open(os.path.join(H,'cams.json')))[name]; return Cam(c['p'],*c['size'])
if __name__=='__main__':
    A=json.load(open(os.path.join(H,'picks.json'))); out={}
    for n,r in A.items():
        if n.startswith('_'): continue
        c,e=solve(r); m=float(np.sqrt(np.nanmean(e**2)))
        out[n]=dict(file=r['file'],size=r['size'],p=[round(float(v),6) for v in c.p],rms_px=round(m,2),
          px_per_mm=round(float(np.exp(c.p[6])),5),blender=dict(location_m=[round(float(v)/1000,4) for v in c.pos-np.array([0,1700,0])],
          forward=[round(float(v),6) for v in c.fw],up=[round(float(v),6) for v in c.uu],lens_mm_for_36mm_sensor=round(float(c.f/r['size'][0]*36),2)))
        print('%-16s az %6.2f el %5.2f roll %5.2f D %5.1fm  %.3f mm/px  rms %.2fpx = %.0fmm'%(n,*c.p[:3],c.D/1000,1/np.exp(c.p[6]),m,m/np.exp(c.p[6])))
        if '-v' in sys.argv:
            for a,b in zip(r['picks'],e): print('   ',a[0],a[1],np.round(b,1))
    json.dump(out,open(os.path.join(H,'cams.json'),'w'),indent=1)
