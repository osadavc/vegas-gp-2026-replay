"""Cameras of seven Las Vegas photos, solved together from parts of known size (wheel rings, rear wing, T-camera housing, halo) and free points shared by the photos.
uv run --with numpy --with scipy python research/cars/williams/measure/solve.py ; writes cameras.json and points.json. The race T-camera is solved after that by tcam.py."""
import json, numpy as np, sys
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
import os
RP=os.path.join(os.path.dirname(os.path.abspath(__file__)),'')
FL=np.array([1,-1,1.]); WH={'lv55_f34_left':(2400,872),'lv55_high_f34_left':(2400,1308),'lv23_side_left':(2400,703),'lv55_f34_right':(2400,1152),'lv23_front':(2400,1295),'lv55_rear_high':(2000,1500),'lv55_overhead_race':(1852,910)}
N=dict(zip('ABCDEFG',WH))
# prior: (x,y,z),(sx,sy,sz) mm ; None = free
F=None; big=400
PR={
'ringFL':((0,925,352),(4,5,4)),'ringRL':((3400,931,355),(6,5,4)),
'ringFR':((0,-925,352),(4,5,4)),'ringRR':((3400,-931,355),(6,5,4)),
'tcL':((1960,129,1094),(80,3,5)),'tcR':((1960,-129,1094),(80,3,5)),'tcC':((1960,0,1094),(80,3,8)),
'W':((-1190,0,265),(60,2,60)),'gulfN':((-430,0,510),(60,2,60)),'bny':((-72,0,585),(60,2,60)),'num':((98,0,620),(60,2,60)),'noseT':((-1240,0,240),(40,3,40)),
'rwLf':((3605,556,935),(40,8,6)),'rwLr':((4138,556,935),(40,8,6)),'rwRf':((3605,-556,935),(40,8,6)),'rwRr':((4138,-556,935),(40,8,6)),
'nose':((-1250,0,215),(30,3,25)),'ttFR':((0,-770,704),(3,100,3)),'ttFL':((0,770,704),(3,100,3)),'ttRR':((3400,-735,710),(3,100,3)),
'feL':((-1082,648,100),(60,40,20)),'feR':((-1082,-648,100),(60,40,20)),
}
PK={
'A':dict(ringFL=(1010.5,561),ringRL=(2191,466),rwLf=(2147,174),rwLr=(2307,171),rwRf=(1790,148),feL=(498,705),eagle=(1456,445),B_low=(1484,461),S_mid=(1640,437),div_low=(1553,517),K_low=(1677,517),K_top=(1690,474),U_top=(1857,463),U_low=(1866,498),star=(1428,338),n_low=(1660,336),icon=(1567,342),big_bl=(1800,293),big_br=(1836,291),sm_bl=(1733,296),sm_br=(1772,294),D_low=(1532,216),L_low=(1624,211),cop_r=(1519,232),cop_f=(1444,235),tip=(1876,508)),
'B':dict(ringFL=(692.9,931.4),ringRL=(2018.7,686),rwLf=(2050,406),rwLr=(2262,372),rwRf=(1920,166),rwRr=(2130,132),noseT=(133,868),W=(149.8,843.4),gulfN=(462.4,696.3),bny=(577,659),num=(638.4,632.6),eagle=(1198,735),B_low=(1226,747),S_mid=(1396,712),K_low=(1456,752),K_top=(1463,733),U_top=(1722,660),U_low=(1707,690),star=(1247,592),n_low=(1512,560),icon=(1402,577),big_bl=(1686,487),big_br=(1740,478),sm_bl=(1608,503),sm_br=(1658,495),D_low=(1415,434),L_low=(1524,417),cop_r=(1401,449),cop_f=(1320,457),div_top=(1483,662),tip=(1764,645),ptr=(1738,606),gulfS=(1757,563),tail=(1929,472)),
'C':dict(ringFL=(432.6,433),ringRL=(1656,462),rwLf=(1813,188),rwLr=(2038,190),rwRr=(2285,212),eagle=(960,378),B_low=(982,396),S_mid=(1135,378),div_low=(1073,458),K_low=(1194,464),K_top=(1190,425),U_top=(1499,449),U_low=(1487,480),star=(1117,303),n_low=(1359,318),icon=(1252,312),big_bl=(1549,294),big_br=(1604,296),sm_bl=(1463,293),sm_br=(1514,295),D_low=(1347,213),L_low=(1449,214),cop_r=(1332,228),cop_f=(1266,228),div_top=(1235,378)),
'D':dict(nose=(1372,908),rwRr=(437,148),rwRf=(470,152),feL=(1912,992),feR=(796,1024),tcR=(884,66),tcL=(1070,60),ttFR=(600,427),ttFL=(1810,394),ttRR=(384,326),W=(1373.7,867),gulfN=(1250.5,570.5),bny=(1221,526),num=(1192.6,476)),
'E':dict(nose=(860,1028),rwLf=(2027,290),rwLr=(2083,293),feR=(200,1110),feL=(1530,1145),tcR=(1223,113),tcL=(1472,130),ttFR=(297,477),ttFL=(1782,540),W=(841.6,977.8),gulfN=(987.6,674.7),bny=(1017,634),num=(1064,583)),
'F':dict(noseT=(205,212),rwLf=(1185,1117),rwLr=(1353,1295),rwRf=(1552,857),W=(227,193),gulfN=(393,271),bny=(458,311),num=(492,338),star=(738,695),sm_bl=(988,872),sm_br=(1035,900),big_bl=(1045,912),big_br=(1090,949),gulfS=(1120,1028),div_top=(803,916),U_low=(1005,1090),tip=(1087,1095),ptr=(1062,1040),tail=(1262,1065),tailM=(1393,958)),
'G':dict(noseT=(1683,440),W=(1663,434),gulfN=(1428,391),num=(1298,367),ringFR=(1312,645.5),ringRR=(326,616.5),rwRf=(284,446),rwRr=(114,438),rwLf=(300,158),rwLr=(131,149),div_topM=(706,526),ptrM=(505,480),tipM=(489,500),gulfSM=(484,446),tail=(351,285),tailM=(348,404)),
}
def look(c,f):
    c=np.array(c,float); t=np.array([1500,0,400.]); a,b=c*FL,t*FL; z=(b-a)/np.linalg.norm(b-a); up=np.array([0,0,1.]); x=np.cross(z,up); x/=np.linalg.norm(x); y=np.cross(z,x); return np.r_[c,Ro.from_matrix(np.stack([x,y,z])).as_rotvec(),np.log(f)]
def proj(p,X,s): R=Ro.from_rotvec(p[3:6]).as_matrix(); C=(X*FL-p[:3]*FL)@R.T; f=np.exp(p[6]); return np.column_stack([s[0]/2+f*C[:,0]/C[:,2],s[1]/2+f*C[:,1]/C[:,2]])
if __name__=='__main__':
    C0=json.load(open(RP+'cameras.json')); names=sorted({k.rstrip('M') for v in PK.values() for k in v}); MI=np.array([1,-1,1.]); ix={n:i for i,n in enumerate(names)}
    def p0(c): R=np.array(c['R'])*FL; return np.r_[c['pos'],Ro.from_matrix(R).as_rotvec(),np.log(c['f'])]
    cam0=np.stack([p0(C0[N[k]]) if N[k] in C0 else look((900,-7000,14000),5200) for k in PK]); X0=np.array([PR[n][0] if n in PR else {'e':(1400,690,500),'B':(1440,690,470),'S':(1880,690,490),'d':(1720,670,330),'K':(2030,680,350),'U':(2720,480,320),'t':(2850,300,320),'p':(2800,300,440),'g':(2880,250,500)}.get(n[0],(2200,250,700)) for n in names],float)
    X0[ix['star']]=(1590,340,690); X0[ix['sm_bl']]=(2520,260,720); X0[ix['sm_br']]=(2600,250,720); X0[ix['gulfS']]=(2880,250,500); X0[ix['tail']]=(3345,220,600); X0[ix['tip']]=(2870,350,330)
    S=np.r_[1000,1000,1000,.1,.1,.1,.05]; SC=np.r_[np.tile(S,7),np.full(X0.size,100.)]; ctl=[n for n in names if n in PR]
    dz=set(sys.argv[1].split(',')) if len(sys.argv)>1 else set()
    def res(v,full=False):
        cam=v[:49].reshape(7,7); X=v[49:].reshape(-1,3); r=[]; out={}
        for i,(k,q) in enumerate(PK.items()):
            n=[a for a in q if k+':'+a not in dz]; U=np.array([q[a] for a in n],float); e=(proj(cam[i],np.array([X[ix[a.rstrip('M')]]*(MI if a.endswith('M') else 1) for a in n]),WH[N[k]])-U); w=2.5*(np.exp(cam[i][6])/np.linalg.norm(cam[i][:3]-[1700,0,500])); w=max(1.5,min(4,w*2)); r.append((e/w).ravel()); out[k]=dict(zip(n,e))
        r.append((cam[:,6]-np.log(14000))/.6); r.append(np.concatenate([(X[ix[n]]-PR[n][0])/PR[n][1] for n in ctl])); 
        return out if full else np.concatenate(r)
    s=least_squares(res,np.r_[cam0.ravel(),X0.ravel()],x_scale=SC,loss='soft_l1',f_scale=1.5,max_nfev=400); v=s.x; print('cost',round(s.cost,1),s.nfev)
    O=res(v,True); X=v[49:].reshape(-1,3); cam=v[:49].reshape(7,7)
    for k,q in O.items(): print(k,np.round(cam['ABCDEFG'.index(k)][:3]).astype(int),round(np.exp(cam['ABCDEFG'.index(k)][6])),{a:tuple(int(round(z)) for z in e) for a,e in q.items() if np.hypot(*e)>4})
    print({n:tuple(int(round(z)) for z in X[ix[n]]) for n in names})
    json.dump({**json.load(open(RP+'cameras.json')),**{N[k]:{'wh':list(WH[N[k]]),'pos':[round(float(z),2) for z in cam[i][:3]],'R':(Ro.from_rotvec(cam[i][3:6]).as_matrix()*FL).tolist(),'f':float(np.exp(cam[i][6]))} for i,k in enumerate(PK)}},open(RP+'cameras.json','w'),indent=1); json.dump({n:[round(float(z),1) for z in X[ix[n]]] for n in names},open(RP+'points.json','w'),indent=1)
