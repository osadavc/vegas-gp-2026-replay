from hit import *; from scipy.optimize import least_squares
C0=np.array([2000,-520,480.]); half=420
def topx(k,L):
    q=P(k,C0); e=max(np.abs(P(k,C0+d*half)-q).max() for d in np.eye(3)); b=np.array([int(q[0]-e),int(q[1]-e)]); s=900/(int(q[0]+e)-b[0]); return np.array(L,float)/s+b
L=dict(cota=topx('cota',[(333,750),(385,655),(422,590),(455,540),(478,500),(510,440),(556,350),(600,292),(640,235),(676,180),(700,140)]),v312=topx('v312',[(0,513),(170,511),(340,508),(480,499),(570,491),(640,478),(740,468),(860,462)]))
def dist(k,X):
    p=P(k,X); Q=L[k]; best=1e9
    for a,b in zip(Q[:-1],Q[1:]):
        t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1); d=p-(a+t*(b-a)); n=np.array([-(b-a)[1],(b-a)[0]])/np.linalg.norm(b-a); v=np.linalg.norm(d)
        if v<abs(best): best=v*np.sign(d@n) if v>0 else 0
    return best
i=next(i for i,p in enumerate(m) if p['name']=='body'); G=z[f'P{i}']
for x in range(1500,2400,75):
    r=least_squares(lambda q:[dist('cota',np.array([x,q[0],q[1]])),dist('v312',np.array([x,q[0],q[1]]))],[-500,450],x_scale=20); s=G[np.argmin(abs(G[:,0,0]-x))]; s=s[(s[:,1]<-380)&(s[:,1]>-620)&(s[:,2]>300)]; j=s[s[:,2].argmin()]
    print(x,'crease',r.x.round(0),'res',np.round(r.fun,1),'ours: min',j[1:].round(0),'z at that y',np.interp(-r.x[0],-s[:,1][np.argsort(-s[:,1])],s[:,2][np.argsort(-s[:,1])]).round(0))
