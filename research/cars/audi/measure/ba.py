import numpy as np, json, sys
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R
W,H=2200,1650
# world: X=left(y), Y=rearward(x), Z=up, mm
obs={ # name: {view:(px,py)}  nan allowed
 'nutF_L':{'SL':(576.5,884),'AL':(1147,973)},
 'nutR_L':{'SL':(1696,886),'AL':(1866.7,718)},
 'noseTip':{'SL':(243,918.5),'TOP':(219,827)},
 'rodTop':{'SL':(716.5,716),'FR':(1103.5,462),'AL':(891,660)},
 'rodBase':{'SL':(717,787),'TOP':(691,827),'AL':(893,757)},
 'rod2Base':{'SL':(824,780),'TOP':(805,827),'AL':(985.5,724)},
 'dome':{'TOP':(745,827),'AL':(938,735),'SL':(767,778)},
 'TC_LF':{'SL':(1191,647),'TOP':(1196,870),'FR':(1190,369)},
 'TC_RF':{'TOP':(1196,785),'FR':(1025.5,369),'AL':(1232,480)},
 'TC_LB':{'SL':(1246,651),'TOP':(1252,870),'AL':(1350.5,480)},
 'E1_L':{'SL':(1927,688),'TOP':(1939,1018),'RE':(556,394),'AL':(1888,455)},
 'E1_R':{'TOP':(1939,637),'RE':(1635,394)},
 'E3_L':{'SL':(1927,738),'RE':(556,540),'AL':(1886.7,507.6)},
 'E3_R':{'RE':(1635,540)},
 'finT':{'SL':(1620,716),'AL':(1552,505)},
 'finB':{'SL':(1639,778),'AL':(1570,585)},
 'redFT':{'SL':(1272,772),'TOP':(1282,938),'AL':(1442,638.6)},
 'redFB':{'SL':(1276,933),'AL':(1551,846.7)},
 'plateF':{'SL':(798,881),'AL':(1303.8,907.6)},
 'EPt_L':{'SL':(440,872),'AL':(909.5,984),'FR':(1683.6,882),'TOP':(455,1039)},
 'EPt_R':{'TOP':(455,617),'FR':(524,882)},
 # tyres: crown at top / bottom, near mid width
 'tfT_L':{'SL':(577,768)}, 'tfB_L':{'SL':(577,999)},
 'trT_L':{'SL':(1697,768)}, 'trB_L':{'SL':(1697,1001)},
 'ffB_L':{'FR':(np.nan,1198)}, 'ffB_R':{'FR':(np.nan,1198)},
 'rrB_L':{'RE':(np.nan,1257)}, 'rrB_R':{'RE':(np.nan,1257)},
 'tcL':{'TOP':(606.5,np.nan)}, 'tcR':{'TOP':(1684.5,np.nan)},
}
P0={ # X=y, Y=x, Z ; initial
 'nutF_L':(880,0,352.5),'nutR_L':(880,3400,355),'noseTip':(0,-1100,230),'rodTop':(0,430,860),'rodBase':(0,430,650),'rod2Base':(0,760,670),'dome':(0,590,670),
 'TC_LF':(130,1880,1060),'TC_RF':(-130,1880,1060),'TC_LB':(130,2050,1060),'E1_L':(575,4100,930),'E1_R':(-575,4100,930),'E3_L':(575,4100,770),'E3_R':(-575,4100,770),
 'finT':(0,3150,870),'finB':(0,3210,670),'redFT':(300,2130,690),'redFB':(700,2130,200),'plateF':(850,680,370),'EPt_L':(620,-420,390),'EPt_R':(-620,-420,390)}
fixed={'nutF_L':(None,0,352.5),'nutR_L':(None,3400,355),'rodTop':(0,None,None),'rodBase':(0,None,None),'rod2Base':(0,None,None),'dome':(0,None,None),'noseTip':(0,None,None),'finT':(0,None,None),'finB':(0,None,None),
 }
const={'tfT_L':(770,0,705),'tfB_L':(770,0,0),'trT_L':(735,3400,710),'trB_L':(735,3400,0),'ffB_L':(770,0,0),'ffB_R':(-770,0,0),'rrB_L':(735,3400,0),'rrB_R':(-735,3400,0),'tcL':(770,0,352),'tcR':(735,3400,355)}
sym=[('TC_LF','TC_RF'),('E1_L','E1_R'),('E3_L','E3_R'),('EPt_L','EPt_R')]
views=['SL','TOP','FR','RE','AL']
def look(C,T,up=(0,0,1)):
    C=np.array(C,float);T=np.array(T,float);f=T-C;f/=np.linalg.norm(f);r=np.cross(f,up);r/=np.linalg.norm(r);d=np.cross(f,r);return R.from_matrix(np.stack([r,d,f])).as_rotvec()
cam0={'SL':((9000,1600,500),(0,1600,350),6000),'TOP':((0,1600,9000),(0,1600.,0),5500),'FR':((0,-7000,700),(0,0,400),6000),'RE':((0,11000,700),(0,3400,400),6000),'AL':((5000,-5000,2200),(0,1300,300),4500)}
def cams0():
    v=[]
    for k in views:
        C,T,f=cam0[k]
        rv=look(C,T,(1e-3,0,1) if k!='TOP' else (-1,0,0))
        v+=list(rv)+[c/1000 for c in C]+[f/1000]
    return v
# TOP: image x right = rearward(Y+), image down = left(X+)
names=list(P0)
free=[];x0=[]
for n in names:
    fx=fixed.get(n,(None,)*3)
    for a in range(3):
        if fx[a] is None: free.append((n,a)); x0.append(P0[n][a]/1000)
def unpack(p):
    P={n:list(P0[n]) for n in names}
    for n in names:
        fx=fixed.get(n,(None,)*3)
        for a in range(3):
            if fx[a] is not None: P[n][a]=fx[a]
    for (n,a),v in zip(free,p[7*len(views):]): P[n][a]=v*1000
    P.update({k:list(v) for k,v in const.items()}); return P
def proj(cam,X):
    rv,C,f=cam[:3],np.array(cam[3:6])*1000,cam[6]*1000
    q=R.from_rotvec(rv).as_matrix()@(np.asarray(X)-C); return np.array([W/2+f*q[0]/q[2],H/2+f*q[1]/q[2]])
def res(p,full=False):
    P=unpack(p); r=[]; info=[]
    for n,o in obs.items():
        for v,uv in o.items():
            i=views.index(v); e=proj(p[7*i:7*i+7],P[n])-np.array(uv,float)
            e=np.where(np.isnan(e),0,e); r+=list(e); info.append((n,v,e))
    for a,b in sym:
        r+=[(P[a][0]+P[b][0])/3,(P[a][1]-P[b][1])/3,(P[a][2]-P[b][2])/3]
    for i,k in enumerate(views):  # weak centring for symmetric views
        if k in('FR','RE'): r.append(p[7*i+3]*1000/200)
    return (r,info,P) if full else np.array(r)
if __name__=='__main__':
    p=np.array(cams0()+x0)
    s=least_squares(res,p,loss='soft_l1',f_scale=2,max_nfev=4000,x_scale='jac')
    s=least_squares(res,s.x,loss='soft_l1',f_scale=1.5,max_nfev=4000)
    r,info,P=res(s.x,True)
    for i,k in enumerate(views): c=s.x[7*i:7*i+7]; print(k,'C(y,x,z)',np.round(c[3:6]*1000).tolist(),'f',round(c[6]*1000))
    for n in names: print(f"{n:9s} x={P[n][1]:7.0f} y={P[n][0]:7.0f} z={P[n][2]:6.0f}   ",' '.join(f'{v}:({e[0]:.1f},{e[1]:.1f})' for m,v,e in info if m==n))
    for n in const: print(n,' '.join(f'{v}:({e[0]:.1f},{e[1]:.1f})' for m,v,e in info if m==n))
    json.dump({'views':views,'cams':{k:s.x[7*i:7*i+7].tolist() for i,k in enumerate(views)},'P':P},open('ba.json','w'))
