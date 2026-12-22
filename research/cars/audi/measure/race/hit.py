from abview import *
z=np.load('/Users/osadavc/Documents/Projects/randoms/f1-explore/blender/cars/audi/out/atlas.npz',allow_pickle=False); m=json.loads(str(z['meta'])); DEN={}
def den(P,a=6,b=6):
    u,v=np.linspace(0,P.shape[0]-1,(P.shape[0]-1)*a+1),np.linspace(0,P.shape[1]-1,(P.shape[1]-1)*b+1); i,j=np.clip(u.astype(int),0,P.shape[0]-2),np.clip(v.astype(int),0,P.shape[1]-2); s,t=(u-i)[:,None,None],(v-j)[None,:,None]
    return P[i][:,j]*(1-s)*(1-t)+P[i+1][:,j]*s*(1-t)+P[i][:,j+1]*(1-s)*t+P[i+1][:,j+1]*s*t
def hit(k,uv,*names):
    cam=np.array(C[k]['pos']); best=None
    for i,p in enumerate(m):
        if not any(fn.fnmatchcase(p['name'],n) for n in names): continue
        if i not in DEN: DEN[i]=(den(z[f'P{i}']),den(z[f'N{i}']))
        G,N=DEN[i]; vis=((cam-G)*N).sum(-1)>0; d=np.where(vis,np.linalg.norm(P(k,G)-uv,axis=-1),1e9); dist=np.linalg.norm(cam-G,axis=-1); c=d<4
        if not c.any(): continue
        q=np.where(c,dist+d*3,1e12); a=np.unravel_index(q.argmin(),q.shape)
        if best is None or dist[a]<best[0]-5: best=(dist[a],p['name'],G[a].round(0).tolist())
    return best and best[1:]
import fnmatch as fn
if __name__=='__main__':
    T={'ring rear centre':dict(cota=(2100,929),v312=(3091,1640),mex=(1352,592)),'ring front centre':dict(cota=(2168,862),v312=(3182,1654),mex=(1400,622)),'ring rear top':dict(cota=(2095,880)),'ring rear bot':dict(cota=(2103,978)),
     'visit centre':dict(v312=(3318,1642),mex=(1532,602),cota=(2283,690)),'QATAR centre':dict(mex=(1515,644),cota=(2268,765)),'QATAR R end':dict(mex=(1535,655)),'QATAR Q':dict(mex=(1485,632)),
     'E centre':dict(v312=(3279,1673),mex=(1516,785),cota=(2215,935)),'bp flower':dict(v312=(3000,1600)),'seam low':dict(mex=(1473,730),v312=(3236,1690)),'seam top':dict(cota=(2020,656),v312=(3245,1555))}
    for n,o in T.items():
        for k,uv in o.items(): print(n.ljust(18),k,hit(k,uv,'body','fin'))
