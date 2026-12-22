"""pick.py KEY dx,dy  name x,y name x,y ... : photo pixel -> point of the current soup (design mm) and its part"""
import sys,json,numpy as np
from ras import C
d=np.load('/private/tmp/claude-501/s/322996098258/scratchpad/haas/soup.npz'); V=d['V'].astype(float); N=d['N']
A=V[:,0]; E1=V[:,1]-A; E2=V[:,2]-A
def pick(k,p,off=(0,0),skip=()):
    c=C[k]; R=np.array(c['R']); w,h=c['wh']; o=np.array(c['pos'],float); q=np.array([(p[0]-off[0]-w/2)/c['f'],(p[1]-off[1]-h/2)/c['f'],1.])@R; q/=np.linalg.norm(q)
    P=np.cross(q,E2); D=(E1*P).sum(1); D=np.where(abs(D)<1e-9,1e-9,D); T=o-A; u=(T*P).sum(1)/D; Q=np.cross(T,E1); v=(Q@q)/D; t=(Q*E2).sum(1)/D
    ok=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)&(t>10)
    for s in skip: ok&=~np.char.startswith(N,s)
    if not ok.any(): return None,None
    i=np.where(ok)[0]; i=i[t[i].argmin()]; return o+q*t[i],N[i]
if __name__=='__main__':
    k=sys.argv[1]; off=tuple(map(float,sys.argv[2].split(',')))
    for i in range(3,len(sys.argv)-1,2):
        a=pick(k,tuple(map(float,sys.argv[i+1].split(','))),off); print(f'{sys.argv[i]:22s}',None if a[0] is None else (a[0].round().astype(int),a[1]))
