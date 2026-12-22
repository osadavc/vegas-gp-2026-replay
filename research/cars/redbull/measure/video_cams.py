"""Cameras of two straight-mode video frames (Las Vegas 2026 qualifying highlights, 140 s = #6, 340 s = #3): height of the open rear flap."""
from meas import *; np.set_printoptions(suppress=True,precision=0,linewidth=170); m=M(); L=lambda k:m.lm['landmarks'][k]['p']
F=np.array([1,-1,1])
def S(k,s): p=L(k); return (p[0],s*abs(p[1]),p[2])
A={'v340':([((1180,339),S('ab_top',0)),((919,439),S('mo_t',-1)),((982,438),S('mi_t',-1)),((921,460),S('mo_b',-1)),((1404,427),S('mo_t',1)),((1335,429),S('mi_t',1)),((1110,540),S('yb',0)),((1095,590),S('ford',0)),((1092,609),S('ford2',0)),((1094,622),S('nose_fb',0)),((1117,478),S('num_c',0)),((1554,385),(3552,565,846))]),
 'v140':([((1258,345),S('ab_top',0)),((991,448),S('mo_t',-1)),((1054,445),S('mi_t',-1)),((993,460),S('mo_b',-1)),((1490,437),S('mo_t',1)),((1426,437),S('mi_t',1)),((1222,545),S('yb',0)),((1215,596),S('ford',0)),((1212,615),S('ford2',0)),((1207,629),S('nose_fb',0)),((1237,484),S('num_c',0)),((1216,316),S('tc',-1)),((1296,312),S('tc',1)),((1492,401),(3552,565,846)),((1085,409),(3552,-565,846))])}
def cam(p):
    pos=p[:3]; d=p[3:6]-pos; d/=np.linalg.norm(d); r=np.cross(d,[0,0,1]); r/=np.linalg.norm(r); dn=np.cross(d,r); c,s=np.cos(p[7]),np.sin(p[7]); return pos,np.array([c*r+s*dn,-s*r+c*dn,d]),p[6]
def pj(p,Q): pos,R,f=cam(p); q=(Q*F-pos)@R.T; return q[:,:2]/q[:,2:]*f+np.array([960,540])
out={}
for n,P in A.items():
    px=np.array([a for a,b in P],float); W=np.array([b for a,b in P],float)
    res=lambda p:np.concatenate([(pj(p,W)-px).ravel(),[(p[3]-500)/300,(p[4])/600,(p[5]-600)/600]])
    best=min((least_squares(res,[-d*np.cos(a),d*np.sin(a),900,500,0,600,d*0.42,0],x_scale=[2000,2000,300,300,300,200,2000,.02],loss='soft_l1',max_nfev=600) for d in (15000,40000,80000) for a in (-.25,.05,.25)),key=lambda r:r.cost)
    p=best.x; e=pj(p,W)-px; print(n,'cost',round(best.cost,1),p.round(2)); print(e.round(1).tolist())
    pos,R,f=cam(p); m.c[n]=dict(pos=(pos*F).tolist(),R=(R*F).tolist(),f=f,wh=[1920,1080]); out[n]=m.c[n]
json.dump(out,open(D+'/video_cameras.json','w'))
for n,te,le in (('v340',[(1067,359),(1307,352),(1548,350)],[(1067,350),(1250,336),(1307,335),(1440,335),(1548,340)]),('v140',[(1094,370),(1300,362),(1478,360)],[(1094,363),(1300,345),(1400,344),(1478,349)])):
    print(n,'front lower edge at x=3916',m.plane(n,te,x=3916)[:,1:].round().tolist()); print(n,'rear upper edge at x=4096',m.plane(n,le,x=4096)[:,1:].round().tolist())
