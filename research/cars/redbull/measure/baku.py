"""Solve the camera of photos/sidepod_side_baku_vs_spain.jpg (upper half, car facing right) from mirrored/triangulated points on the RIGHT side."""
from meas import *; m=M()
z=1.85
P=dict(R_bl=(478,912),R_br=(507,907),R_tl=(445,778),A_bl=(645,872),A_ap=(708,712),A_br=(838,820),C_tr=(948,648),L_tl=(968,636),L_c=(1005,765),L_r=(1140,710),E_tr=(1262,556),O_l=(240,885),
 SIEM_l=(168,1003),SIEM_r=(345,1003),CLEAR_l=(422,1000),CLEAR_r=(574,1000),ROKT_l=(840,385),ROKT_lb=(838,428),Bull_tr=(402,570),Bull_br=(402,735))
X=dict(R_bl=(2114,-687,268),R_br=(2088,-689,272),R_tl=(2151,-674,407),A_bl=(1958,-709,310),A_ap=(1900,-716,473),A_br=(1774,-718,360),C_tr=(1665,-721,536),L_tl=(1654,-719,540),L_c=(1609,-721,406),L_r=(1478,-716,447),E_tr=(1361,-660,598),O_l=(2354,-634,278),
 SIEM_l=(2415,-625,145),SIEM_r=(2231,-639,141),CLEAR_l=(2168,-647,166),CLEAR_r=(2002,-658,166),ROKT_l=(1742,-367,711),ROKT_lb=(1736,-394,660),Bull_tr=(2203,-413,547),Bull_br=(2207,-437,372))
K=list(P); px=np.array([P[k] for k in K])/z; W=np.array([X[k] for k in K],float)
F=np.array([1,-1,1])   # left-handed design frame -> right-handed
def cam(p):
    pos=p[:3]; T=p[3:6]; f=p[6]; roll=p[7]
    d=T-pos; d=d/np.linalg.norm(d); r=np.cross(d,[0,0,1]); r/=np.linalg.norm(r); dn=np.cross(d,r)
    c,s=np.cos(roll),np.sin(roll); return pos,np.array([c*r+s*dn,-s*r+c*dn,d]),f
def pj(p,Q): pos,R,f=cam(p); q=(Q*F-pos)@R.T; return q[:,:2]/q[:,2:]*f+np.array([512,341.5])
def res(p): return np.concatenate([(pj(p,W)-px).ravel(),[(p[3]-1700)/500,(p[5]-400)/300]])
r=min((least_squares(res,[1700+dx,d,900,1700,500,400,d*0.33,0],x_scale=[1000,1000,500,200,200,200,1000,.02],loss='soft_l1',f_scale=3) for d in (4000,8000) for dx in (-1000,1000)),key=lambda r:r.cost)
p=r.x; print('cost',r.cost,np.round(p,2)); e=pj(p,W)-px
for k,v in zip(K,e): print(k,np.round(v,1))
pos,R,f=cam(p); json.dump(dict(pos=(pos*F).tolist(),R=(R*F).tolist(),f=f,wh=[1024,683]),open(D+'/baku_camera.json','w'))
