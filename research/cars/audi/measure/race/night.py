"""Cameras of the two Las Vegas night photos, solved straight in the design frame -> cams_night.json for appshot."""
import sys, json, numpy as np; from scipy.optimize import least_squares; from scipy.spatial.transform import Rotation as Ro
A='/private/tmp/claude-501/s/322996098258/scratchpad/audi/'; z=np.load('/Users/osadavc/Documents/Projects/randoms/f1-explore/blender/cars/audi/out/atlas.npz'); m=json.loads(str(z['meta']))
ch=np.concatenate([z[f'P{i}'].reshape(-1,3) for i,p in enumerate(m) if p['part']=='chassis']); c0=ch[np.abs(ch[:,1])<14]
def top(x): d=c0[np.abs(c0[:,0]-x)<26]; return float(d[:,2].max())
def look(C,T):
    f=np.array(T,float)-C; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1.]); r/=np.linalg.norm(r); d=np.cross(f,r); return np.stack([r,d,f])
def pr(p,X,WH):
    X=(np.asarray(X,float)-p[3:6]*1000)@Ro.from_rotvec(p[:3]).as_matrix().T; f=p[6]*1000; return np.array([WH[0]/2+f*X[...,0]/X[...,2],WH[1]/2+f*X[...,1]/X[...,2]]).T
def solve(k,obs,WH,C0,T0,f0,lock=None):
    best=None; sw=lambda v:[v[1],v[0],v[2]]; obs={n:(sw(o[0]),)+tuple(o[1:]) for n,o in obs.items()}; C0,T0=sw(C0),sw(T0)
    for s in (.5,1,2):
        C=np.array(T0)+(np.array(C0,float)-np.array(T0))*s; R=look(C,T0); q=np.concatenate([Ro.from_matrix(R).as_rotvec(),C/1000,[f0*s/1000]])
        g=lambda p: np.concatenate([(pr(p,o[0],WH)-np.array(o[1]))*(o[2] if len(o)>2 else 1) for o in obs.values()]+([[(p[6]*1000/lock-1)*300]] if lock else []))
        r=least_squares(g,q,loss='soft_l1',f_scale=4,x_scale='jac',max_nfev=6000)
        if best is None or r.cost<best.cost: best=r
    p=best.x; print(k,'cost',round(best.cost,1),'pos',(p[3:6]*1000).round().tolist(),'f',round(p[6]*1000)); print('  ',{n:(pr(p,o[0],WH)-np.array(o[1])).round().astype(int).tolist() for n,o in obs.items()})
    return dict(wh=list(WH),pos=sw((p[3:6]*1000).round(1).tolist()),R=Ro.from_rotvec(p[:3]).as_matrix()[:,[1,0,2]].round(6).tolist(),f=round(p[6]*1000,1))
if __name__=='__main__':
    out={}
    # Bortoleto, front (134309)
    O={'slot':((-1227,0,264),(3136,2132)),'rings':((-1135,0,top(-1135)),(3122,2065)),'R':((-983,0,top(-983)),(3095,1993)),'num':((-34,0,top(-34)),(2875,1655)),'pit':((-262,0,811),(2894,1418)),
     'podR':((-946,-358,286),(2637,2104)),'podL':((-946,358,286),(3510,2085)),'diveR':((-780,-894,371),(1945,2012)),'diveL':((-780,894,371),(4080,1975)),'TR':((1865,-128,1106),(2318,1083)),'TL':((1865,128,1106),(2632,1083)),
     'rwR':((4112,-562,886),(1437,1284)),'rwL':((3585,562,891),(2795,1241)),'mirR':((1146,-692,757),(1851,1503)),'mirL':((1146,692,757),(3426,1476))}
    for k in ('num','R'): O[k]=O[k]+(.4,)
    O['pit']=O['pit']+(.3,)
    out['v309']=solve('v309',O,(4961,3308),(-26000,-9000,2500),(800,0,500),14000,90000.)
    c=out['v309']; R_=np.array(c['R']); 
    def P(X): X=R_@(np.array(X,float)-np.array(c['pos'])); return np.array([4961/2+c['f']*X[0]/X[2],3308/2+c['f']*X[1]/X[2]])
    for n,uv in dict(slot=(3136,2132),rings=(3122,2065),R=(3095,1993),LBX=(3040,1937),visit=(2985,1790),pirelli=(2945,1745),perk=(2905,1706),num=(2875,1655),adidas=(2830,1617)).items():
        x=min(np.arange(-1220,500,4.),key=lambda x:np.hypot(*(P((x,0,top(x)))-uv))); q=P((x,0,top(x))); print('   mark',n,x,'z',round(top(x)),'left over',(q-uv).round().tolist())
    # Hulkenberg from above (134312)
    O={'podL':((-968,358,284),(4605,1750)),'podR':((-968,-358,284),(4550,2027)),'rings':((-1135,0,top(-1135)),(4663,1893)),'hubF':((0,-938,360),(4097,2167),.5),'hubR':((3400,-938,360),(2638,1977),.5),'tcam':((1865,0,1106),(3350,1560)),
     'diveL':((-780,894,371),(4563,1517)),'diveR':((-780,-894,371),(4425,2203)),'rwR':((4112,-562,886),(2332,1692)),'rwL':((4112,562,886),(2428,1262)),'slab':((-1228,0,262),(4697,1903),.5)}
    out['v312']=c=solve('v312',O,(4961,3306),(500,-9000,20000),(1200,0,300),20000)
    R_=np.array(c['R'])
    def P2(X): X=R_@(np.array(X,float)-np.array(c['pos'])); return np.array([4961/2+c['f']*X[0]/X[2],3306/2+c['f']*X[1]/X[2]])
    for n,uv in dict(rings=(4663,1893),R=(4603,1873),LBX=(4547,1859),visit=(4382,1812),pirelli=(4322,1801),perk=(4267,1792),num=(4167,1762),adidas=(4067,1746),pitotbase=(4170,1770),oval=(3957,1723),dot=(3877,1712)).items():
        r=least_squares(lambda q:P2((q[0],q[1],top(q[0])))-uv,[-500,0],diff_step=.02); print('   mark',n,r.x.round().tolist(),'z',round(top(r.x[0])))
    for n,uv,zz in (('L tip front',(4563,1517),371),('L tip rear',(4520,1517),385),('L root front',(4570,1622),350),('L root rear',(4500,1605),372),('R root front',(4475,2112),350),('R root rear',(4400,2105),372),('R tip rear',(4380,2200),385),('R tip front',(4425,2203),371),('pod front L',(4677,1778),170),('pod front R',(4624,2052),170),('copper L',(4558,1757),250),('copper R',(4510,2045),250),('oval plate',(3957,1723),660)):
        r=least_squares(lambda q:P2((q[0],q[1],zz))-uv,[-700,0],x_scale=50); print('   pt',n,r.x.round().tolist(),zz)
    json.dump(out,open(A+'cams_night.json','w'),indent=1)
