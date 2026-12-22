import sys; A=sys.argv[1:]; sys.argv=['ba.py','0.5']
import numpy as np, cv2, ba
G,Pv,C=ba.unpack(np.load('/private/tmp/claude-501/s/322996098258/scratchpad/mcl/ba3250.npy'))
def ray(k,uv):
    c=C[ba.keys.index(k)]; f=np.exp(c[0]); R=cv2.Rodrigues(c[1:4])[0]; d=np.exp(c[6]); W,H=ba.photos[k]['size']
    o=R.T@(-np.array([c[4],c[5],d])); v=R.T@np.array([(uv[0]-W/2)/f,(uv[1]-H/2)/f,1.])
    return o[[1,0,2]]+np.array([1400,0,400]), v[[1,0,2]]
def hit(k,uv,plane,val):
    o,v=ray(k,uv); i='xyz'.index(plane); t=(val-o[i])/v[i]; return o+t*v
def tri(obs):
    A=np.zeros((3,3));b=np.zeros(3);L=[]
    for k,uv in obs:
        o,v=ray(k,uv); v=v/np.linalg.norm(v); M=np.eye(3)-np.outer(v,v); A+=M;b+=M@o; L.append((o,M))
    X=np.linalg.solve(A,b); return X,[np.linalg.norm(M@(X-o)) for o,M in L]
def P(k,X): return ba.proj(C[ba.keys.index(k)],np.atleast_2d(X),ba.photos[k]['size'])
