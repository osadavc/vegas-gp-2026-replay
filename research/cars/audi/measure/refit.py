"""Re-solve the studio front and rear cameras with real tyre silhouettes (section 340/426 mm). 3D points come from the side, top and three-quarter views."""
import json, sys, numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rt
D='/private/tmp/claude-501/s/322996098258/scratchpad/audi/'; B=json.load(open(D+'ba.json')); P=B['P']; W,H=2200,1650
def tyre(R,t,s,x0):
    s/=2; t/=2; q=s-t; pr=[(0,R),(t*.6,R-.8),(t*.88,R-3),(t*.985,R-8),(t+.22*q,R-17),(t+.55*q,R-33),(t+.86*q,R-58),(s,R-86),(s-1.5,R-102)]
    a=np.linspace(0,2*np.pi,241); yc=(603+167) if x0==0 else (525+210); pr=pr+[(-u,r) for u,r in pr]
    return np.array([(sg*(yc+u),x0+r*np.sin(b),(352.5 if x0==0 else 355)+r*np.cos(b)) for u,r in pr for b in a for sg in (1,)])
F,Rr=tyre(352.5,280,340,0),tyre(355,375,426,3400)
def pr(c,X):
    q=(np.asarray(X,float)-np.array(c[3:6])*1000)@Rt.from_rotvec(c[:3]).as_matrix().T; return np.column_stack([W/2+c[6]*1000*q[:,0]/q[:,2],H/2+c[6]*1000*q[:,1]/q[:,2]])
sets={'RE':(Rr,dict(lo=274,hi=1929,top=658,bot=1250),{'E1_L':(556,394),'E1_R':(1635,394),'E3_L':(556,540),'E3_R':(1635,540)}),
      'FR':(F,dict(lo=279,hi=1925,top=602,bot=1194),{'TC_LF':(1190,369),'TC_RF':(1025.5,369),'rodTop':(1103.5,462),'rwL':(1421.8,511),'rwR':(800,511),'mL':(1590,602),'mR':(622.6,602)})}
P.update({'rwL':(576,3515,973),'rwR':(-576,3515,973),'mL':(692,1125,755),'mR':(-692,1125,755)})
out={}
for v,(T,o,pts) in sets.items():
    M=T*[-1,1,1]; X=[P[k] for k in pts]; U=np.array(list(pts.values())); s=1 if v=='RE' else 1
    def res(c,full=False):
        a,b=pr(c,T),pr(c,M); u=np.concatenate([a[:,0],b[:,0]]); r=[u.min()-o['lo'],u.max()-o['hi'],(min(a[:,1].min(),b[:,1].min())-o['top']),(max(a[:,1].max(),b[:,1].max())-o['bot'])*.6]
        e=(pr(c,X)-U); return (r,e) if full else np.concatenate([r,e.ravel()*.8,[c[3]*1000/60]])
    s=least_squares(res,B['cams'][v],x_scale='jac',max_nfev=4000,loss='soft_l1',f_scale=2); r,e=res(s.x,True); d0=B['cams'][v]
    print(v,'old C',np.round(np.array(d0[3:6])*1000),'f',round(d0[6]*1000),'-> new C',np.round(s.x[3:6]*1000),'f',round(s.x[6]*1000)); print('  tyre residual px',np.round(r,1)); print('  points',dict(zip(pts,np.round(e,1).tolist()))); out[v]=s.x.tolist()
json.dump(out,open(D+'refit.json','w'))
B['cams'].update(out); B['note']='FR and RE re-solved with tyre silhouettes on 22 Dec (measure/refit.py)'
json.dump(B,open(D+'ba2.json','w'))
