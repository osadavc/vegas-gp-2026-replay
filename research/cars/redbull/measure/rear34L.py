"""Camera of photos/rear34_left_vegas_quali_hadjar.webp from shared landmarks, then flap lines (closed)."""
from meas import *; m=M(); np.set_printoptions(suppress=True,precision=0,linewidth=170)
print(json.dumps(m.lm)[:300])
F=np.array([1,-1,1])
P=[((2454.5,1077),(4138,572,927)),((2455,1166),(4140,572,758)),((2803,1083),(4138,-572,927)),((2803,1160),(4140,-572,758)),((2651,1373),(4147,0,360)),((1572,1213),(689,0,670)),((1812,1043),(1852,131,1099)),((1905,1040),(1852,-131,1099)),((2037,1292.5),(3396,935,355+218)),((2040,1510),(3396,935,355-218)),((1842,1081),(1768,0,1015)),((2218,1115),(3573,575,890))]
W=np.array([p[1] for p in P],float); px=np.array([p[0] for p in P],float)
def cam(p):
    pos=p[:3]; d=p[3:6]-pos; d/=np.linalg.norm(d); r=np.cross(d,[0,0,1]); r/=np.linalg.norm(r); dn=np.cross(d,r); c,s=np.cos(p[7]),np.sin(p[7]); return pos,np.array([c*r+s*dn,-s*r+c*dn,d]),p[6]
def pj(p,Q): pos,R,f=cam(p); q=(Q*F-pos)@R.T; return q[:,:2]/q[:,2:]*f+np.array([1696,1130.5])
def res(p): return np.concatenate([(pj(p,W)-px).ravel()/2,[(p[4])/3000]])
best=None
for d in (15000,30000,60000):
  for a in (30,45,60):
    t=np.radians(a); x0=[2000+d*np.cos(t),-d*np.sin(t),1200,1800,0,500,2500*d/8000,0]
    r=least_squares(res,x0,x_scale=[2000,2000,300,300,300,200,2000,.02],loss='soft_l1',max_nfev=400)
    if best is None or r.cost<best.cost: best=r
p=best.x; print('cost',best.cost,p.round(1)); 
for q,e in zip(P,pj(p,W)-px): print(q[1],e.round(1))
pos,R,f=cam(p); m.c['rear34L']=dict(pos=(pos*F).tolist(),R=(R*F).tolist(),f=f,wh=[3392,2261]); json.dump(m.c['rear34L'],open(D+'/rear34L_camera.json','w'))
# at the inner face of the far endplate (y=-560) and near centre, flap edges for assumed x
for t,pt,y in [('flap TE far',(2755,1078),-540),('flap TE centre',(2590,1078),0),('gap far',(2725,1102),-440),('gap centre',(2570,1115),0),('low edge centre',(2560,1152),0),('low edge far',(2725,1122),-440),('main low?',(2540,1153),0),('pod top',(2452,1059),0),('eng tail',(2305,1259),0),('fin rear top',(2165,1090),0)]:
    print(t,m.plane('rear34L',[pt],y=y)[0])
print('--- flap hypothesis check')
Pv=np.array([4015,940.]); LEc=np.array([3975,814.]); TEc=np.array([4120,939.])
def rot(q,a): t=np.radians(a); d=q-Pv; return Pv+np.array([d[0]*np.cos(t)-d[1]*np.sin(t),d[0]*np.sin(t)+d[1]*np.cos(t)])
for a in (0,120,150,160,170):
    L,T=rot(LEc,a),rot(TEc,a); print(a,'LE',L,'TE',T,'overhead px LE/TE',m.proj('over',[[L[0],0,L[1]],[T[0],0,T[1]]]).round(1).tolist())
print('closed in rear34L: TE',m.proj('rear34L',[[4120,0,939],[4120,-545,930]]).round(0).tolist(),'LE',m.proj('rear34L',[[3975,0,814]]).round(0).tolist(),'mainLE',m.proj('rear34L',[[3551,0,792],[3600,0,780]]).round(0).tolist())
