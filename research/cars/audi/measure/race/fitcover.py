import sys; sys.path.insert(0,'/Users/osadavc/Documents/Projects/randoms/f1-explore/blender/lib/f1base'); sys.path.insert(0,'/private/tmp/claude-501/s/322996098258/scratchpad/audi/tools')
from sil import *; from geom import crom, pchip, smooth1
for n,o in {'fin tip':dict(cota=(2034,682),v312=(3209.6,1561)),'ring top front cota':dict(cota=(2186,846),mex=(1405,598))}.items(): print(n,tri(o,(2200,0,1000)))
lift=lambda x:12.7+26.3*np.asarray(x,float)/3400
SX=[1840.,1950,2095,2250,2400,2550,2700,2860,3050]; X=np.arange(1840,3051,18.)
# start values, race heights: neck, lobe, crown (y, z)
P0=np.array([[106,862,165,942,122,1000],[118,840,163,925,120,1000],[126,824,160,900,105,985],[122,812,152,885,100,972],[112,798,140,865,92,945],[100,780,124,835,80,905],[86,755,105,800,64,860],[70,725,80,755,45,800],[52,690,56,705,28,740]],float)
ridge=np.array([[1840,1012],[2095,1012],[2250,1012],[2400,1001],[2550,930],[2700,862],[2860,800],[3050,716]],float)
fil=np.array([[1840,108,770],[1950,145,772],[2095,140,775],[2350,150,748],[2550,140,737],[2700,125,728],[2900,95,705],[3050,78,680]],float); she=np.array([[1840,248,714],[2100,244,722],[2350,226,727],[2550,208,718],[2813,182,707],[3050,155,672]],float)
def G_(p):
    p=p.reshape(len(SX),6); q=pchip(np.array(SX),p,X); r=pchip(ridge[:,0],ridge[:,1],X); f=pchip(fil[:,0],fil[:,1:],X); s=pchip(she[:,0],she[:,1:],X); out=[]
    for i,x in enumerate(X): c=crom(np.array([[s[i,0]+40,s[i,1]-10],[s[i,0],s[i,1]],f[i],q[i,:2],q[i,2:4],q[i,4:],[0,r[i]],[-q[i,4],q[i,5]]]),8,even=False)[8:-8]; out.append(np.column_stack([np.full(len(c),x),c]))
    H=np.stack(out); return np.concatenate([H.reshape(-1,3),(H*[1,-1,1]).reshape(-1,3)])
OUT_=dict(cota=(-1,-1),mex=(-1,-1),v312=(0,-1),lvtop=(-1,-.3)); T=[]
SIL['mex']=(SIL['mex'][0][1:-1],-1); SIL['v312']=(SIL['v312'][0][:3],1); SIL['lvtop']=(SIL['lvtop'][0][1:],-1)
for k,(L,sg) in SIL.items():
    L=np.array(L,float); t=np.gradient(L,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True)
    for u,a in zip(L,t):
        b=np.array([a[1],-a[0]]); b=b if b@np.array(OUT_[k])>0 else -b; T.append((k,u,a,b))
sec=np.array([[29,1010],[62,1003],[98,988],[128,969],[146,948],[159,918],[162,900],[157,872],[146,850],[134,832],[124,812]],float)
def res(p,full=False):
    G=G_(p); e=[]; info=[]; Q={k:P(k,G) for k in SIL}
    for k,u,a,b in T:
        d=Q[k]-u; w=np.abs(d@a); s=d@b-np.maximum(w-4,0)*3; j=s.argmax(); sc=float(mm(k,G[j])); m=s>s[j]-1.5; v=np.log(np.exp((s[m]-s[j])*3).sum()/m.sum())/3+s[j]; e.append(np.clip(v*sc,-80,80)); info.append((k,u.tolist(),round(v*sc,1),G[j].round(0).tolist()))
    if full: return info
    i=int(np.argmin(abs(X-2095))); n=len(X); H=G[:len(G)//2].reshape(n,-1,3)[i][:,1:]; c=crom(H,200); e+=[np.sqrt(((c-q)**2).sum(1).min())*.7 for q in sec]
    q=p.reshape(len(SX),6); d2=np.diff(q,2,axis=0); e+=list((d2*.10).ravel()); e+=list(((p-P0.ravel())*.12)); e+=list(((q[0]-P0[0])*1.)); return np.array(e)
r=least_squares(res,P0.ravel(),diff_step=2e-3,max_nfev=25); q=r.x.reshape(-1,6)
for x,v in zip(SX,q): print(x,v.round(0).tolist())
for i in res(r.x,True): print(*i)
np.save('/private/tmp/claude-501/s/322996098258/scratchpad/audi/cover.npy',q)
