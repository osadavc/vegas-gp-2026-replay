"""triangle soup of the current model in design mm, with side raycasts"""
import sys,os; sys.path[:0]=['/Users/osadavc/Documents/Projects/randoms/f1-explore/blender/cars/haas']
import numpy as np, haas_parts as H
S=H.load('/Users/osadavc/Documents/Projects/randoms/f1-explore/research/cars/haas/spec.json')
def soup(skip=('wheels',)):
    V=[];N=[]
    for p in H.all_patches(S,skip):
        P=np.asarray(p.P,float); 
        if P.ndim!=3: continue
        a,b,c,d=P[:-1,:-1],P[1:,:-1],P[1:,1:],P[:-1,1:]; T=np.concatenate([np.stack([a,b,c],2).reshape(-1,3,3),np.stack([a,c,d],2).reshape(-1,3,3)]); V.append(T); N+= [str(p.name)]*len(T)
    return np.concatenate(V),np.array(N)
if __name__=='__main__':
    V,N=soup(); np.savez('soup.npz',V=V,N=N); print(len(V),sorted(set(N))[:400])
_c={}
def tri():
    if not _c: d=np.load('soup.npz'); _c['V']=d['V']; _c['N']=d['N']
    return _c['V'],_c['N']
def cast(axis,u,v,sgn,names=None):
    """axis 1: point (x=u,z=v), outermost with sign sgn; axis 2: (x=u,y=v) highest; axis 0: (y=u,z=v) foremost(sgn -1)"""
    V,N=tri(); k=[i for i in range(3) if i!=axis]; A=V[:,:,k]; m=np.ones(len(V),bool)
    if names: m=np.array([any(n.startswith(q) for q in names) for n in N])
    A=A[m]; W=V[m][:,:,axis]; NN=N[m]; p=np.array([u,v]); a,b,c=A[:,0],A[:,1],A[:,2]
    d=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1]); d=np.where(abs(d)<1e-9,1e-9,d)
    l=((b[:,1]-c[:,1])*(p[0]-c[:,0])+(c[:,0]-b[:,0])*(p[1]-c[:,1]))/d; q=((c[:,1]-a[:,1])*(p[0]-c[:,0])+(a[:,0]-c[:,0])*(p[1]-c[:,1]))/d; r=1-l-q
    ok=(l>=-1e-6)&(q>=-1e-6)&(r>=-1e-6); w=l*W[:,0]+q*W[:,1]+r*W[:,2]; w=np.where(ok,w,np.nan); w=np.where(sgn*w>0,w,np.nan) if axis==1 else w
    if not np.isfinite(w).any(): return None
    i=np.nanargmax(w*sgn); P=np.zeros(3); P[k]=p; P[axis]=w[i]; return P,NN[i]
