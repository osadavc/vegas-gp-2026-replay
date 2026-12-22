"""Signed distance (mm, + = photo wider than ours) between photo silhouettes of the engine cover and our surface, with the place of contact"""
from t3 import *
SIL={'cota':([(1978.6,599),(1953,635),(1923,669),(1893,699),(1863,733),(1829,772),(1799.5,806),(1772,840),(1748,878),(1727,912.5),(1705.6,951),(1688.5,993.6)],1),
 'mex':([(1242,713),(1276,680),(1300,646),(1319,613),(1338,584),(1362,560),(1381.6,543),(1410,526),(1449,514),(1506,512)],-1),
 'v312':([(3278,1503),(3209.6,1501),(3164,1507.8),(3095,1519)],1),
 'lvtop':([(3577.6,569.6),(3580,540.8),(3586,524.8),(3592.8,512),(3600.8,504)],-1)}
def surf():
    z=np.load('/Users/osadavc/Documents/Projects/randoms/f1-explore/blender/cars/audi/out/atlas.npz',allow_pickle=False); m=json.loads(str(z['meta'])); L=[]
    for i,p in enumerate(m):
        if p['name'] in('body','body_tail','airbox_lip'):
            G=z[f'P{i}']; r=[]
            for k in range(4): r.append(G[:-1]*(1-k/4)+G[1:]*k/4)
            G=np.concatenate(r).reshape(-1,3); L.append(G)
    G=np.concatenate(L); r=prof_y(G); return G
prof_y=lambda G:None
if __name__=='__main__':
    G=surf(); G=G[(G[:,2]>690)&(G[:,0]>1800)&(abs(G[:,1])<230)]
    for k,(L,sg) in SIL.items():
        L=np.array(L,float); t=np.gradient(L,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); n=np.column_stack([t[:,1],-t[:,0]])*sg; q=P(k,G)
        for u,a,b in zip(L,t,n):
            if b@np.array({'cota':(-1,-1),'mex':(-1,-1),'v312':(0,-1),'lvtop':(-1,-.3)}[k])<0: b=-b
            d=q-u; s=np.where(abs(d@a)<3/ (1 if k!='lvtop' else 2),d@b,-1e9); j=s.argmax(); print(k,u.tolist(),'photo wider by',round(-s[j]*float(mm(k,G[j]))),'at',G[j].round(0).tolist())
