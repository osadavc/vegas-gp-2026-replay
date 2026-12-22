"""Mini photogrammetry for the RB22: one pinhole camera per photo + shared 3D landmarks (design frame, mm).
Frame: x rearward from the front axle, y LEFT, z up from the ground. Pixels: full-size source photos.
Usage: uv run --with numpy --with scipy python ba.py  -> cameras.json, landmarks.json, prints residuals"""
import json, numpy as np
from scipy.optimize import least_squares
from obs import PHOTOS, LM, RING  # annotations and priors
names=list(LM); idx={n:i for i,n in enumerate(names)}
prior=np.array([[LM[n][k][0] for k in range(3)] for n in names],float); sig=np.array([[LM[n][k][1] for k in range(3)] for n in names],float)
ph=list(PHOTOS)
def rot(v):
    t=np.linalg.norm(v)
    if t<1e-12: return np.eye(3)
    k=v/t; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def lookat(C,T,up=(0,0,1)):
    f=(T-C)/np.linalg.norm(T-C); r=np.cross(f,up); r/=np.linalg.norm(r); d=np.cross(f,r); return np.stack([r,d,f])  # rows: right, down, forward
# NOTE: the design frame (x rear, y left, z up) is LEFT-handed, so camera maths runs with y flipped
FLIP=np.array([1.,-1.,1.])
def project(P,cam,R0,wh):
    R=rot(cam[3:6])@R0; q=(P*FLIP-cam[:3])@R.T; f=np.exp(cam[6]); return np.stack([q[...,0]/q[...,2]*f+wh[0]/2,q[...,1]/q[...,2]*f+wh[1]/2],-1)
# globals: wb, rout, rin, yF, yR
G0=np.array([3390.,219,180,925,935]); GS=np.array([15.,3,3,12,12])
th=np.linspace(0,2*np.pi,73)[:-1]
def ring_pts(G,which,r,steer):
    front=which[0]=='F'; s=1 if which[1]=='L' else -1
    y=G[3] if front else G[4]; zc=352.5 if front else 355.; x0=0 if front else G[0]
    P=np.stack([r*np.cos(th),np.zeros_like(th),r*np.sin(th)],-1)
    if front:
        a=steer; c,sn=np.cos(a),np.sin(a); kp=770.; R=np.array([[c,-sn,0],[sn,c,0],[0,0,1]]); P=(P+np.array([0,s*(y-kp),0]))@R.T+np.array([0,s*kp,0])
    else: P=P+np.array([0,s*y,0])
    return P+np.array([x0,0,zc])
def unpack(v):
    G=v[:5]; L=v[5:5+3*len(names)].reshape(-1,3); C=v[5+3*len(names):].reshape(len(ph),8); return G,L,C
R0s={}; c0=[]
for p in ph:
    d=PHOTOS[p]; C=np.array(d['C'],float)*FLIP; T=np.array(d['T'],float)*FLIP; R0s[p]=lookat(C,T,d.get('up',(0,0,1))); c0.append(list(C)+[0,0,0,np.log(d['f'])]+[0])
def lm(L,n):
    if n[-1] in 'LR' and n[:-1] in idx:
        q=L[idx[n[:-1]]].copy(); 
        if n[-1]=='R': q[1]=-q[1]
        return q
    return L[idx[n]]
def res(v,detail=False):
    G,L,C=unpack(v); out=[(G-G0)/GS, ((L-prior-np.outer(np.array([LM[n][3] if len(LM[n])>3 else 0 for n in names]),[1,0,0])*(G[0]-3400))/sig).ravel()]; D=[]
    for i,p in enumerate(ph):
        d=PHOTOS[p]; cam=C[i]; wh=d['wh']; s=d.get('px',3.0)
        for n,o in d['pts'].items():
            q=project(lm(L,n),cam,R0s[p],wh); w=o[2] if len(o)>2 else 1
            e=[(q[k]-o[k])/(s*w) if o[k] is not None else 0. for k in (0,1)]; out.append(np.array(e)); D.append((p,n,q[0]-(o[0] if o[0] is not None else q[0]),q[1]-(o[1] if o[1] is not None else q[1])))
        for (w,which),b in d.get('rings',{}).items():
            q=project(ring_pts(G,w,G[1] if which=='o' else G[2],cam[7]),cam,R0s[p],wh); e=np.array([q[:,0].min()-b[0],q[:,0].max()-b[1],q[:,1].min()-b[2],q[:,1].max()-b[3]]); out.append(e/s); D.append((p,'ring '+w+which,*e))
        out.append(np.array([cam[7]/np.radians(12)]))
    r=np.concatenate(out); return (r,D) if detail else r
def solve():
    v=np.concatenate([G0,prior.ravel(),np.array(c0).ravel()])
    # stage 1: cameras only
    n0=5+3*len(names)
    f=lambda c:res(np.concatenate([v[:n0],c])); s=least_squares(f,v[n0:],loss='soft_l1',x_scale=np.tile([500,500,500,.05,.05,.05,.1,.05],len(ph)),max_nfev=300)
    v=np.concatenate([v[:n0],s.x])
    xs=np.concatenate([GS,sig.ravel(),np.tile([500,500,500,.05,.05,.05,.1,.05],len(ph))])
    s=least_squares(res,v,loss='soft_l1',x_scale=xs,max_nfev=400); return s
if __name__=='__main__':
    s=solve(); G,L,C=unpack(s.x); r,D=res(s.x,True)
    print('cost',s.cost,'wb,rout,rin,yF,yR',G.round(1))
    for d in D: print(d[0],d[1].ljust(12),*[f'{x:7.1f}' for x in d[2:]])
    J=s.jac; 
    try: cov=np.linalg.inv(J.T@J); sd=np.sqrt(np.diag(cov))[5:5+3*len(names)].reshape(-1,3)
    except Exception: sd=np.full_like(L,np.nan)
    for i,n in enumerate(names): print(n.ljust(10),L[i].round(0),'+-',sd[i].round(0))
    cams={}
    for i,p in enumerate(ph):
        R=rot(C[i][3:6])@R0s[p]; cams[p]=dict(file=PHOTOS[p]['file'],wh=PHOTOS[p]['wh'],pos=(C[i][:3]*FLIP).round(2).tolist(),R=(R*FLIP).round(7).tolist(),f=float(np.exp(C[i][6])),steer_deg=float(np.degrees(C[i][7])),note='pixel = f*(R@(P-pos))[:2]/z + wh/2; R rows right,down,forward; design frame mm')
        print(p,'pos',(C[i][:3]*FLIP).round(0),'f',round(np.exp(C[i][6])),'steer',round(np.degrees(C[i][7]),1))
    json.dump(cams,open('cameras.json','w'),indent=1); json.dump({'globals':dict(zip(['wheelbase','ring_out_r','ring_in_r','cover_y_front','cover_y_rear'],G.round(1).tolist())),'landmarks':{n:{'p':L[i].round(1).tolist(),'sd':sd[i].round(1).tolist()} for i,n in enumerate(names)}},open('landmarks.json','w'),indent=1)
