import sys; sys.argv=['x','0.5']
from ray import *
import json
z=np.load('/Users/osadavc/Documents/Projects/randoms/f1-explore/blender/cars/mclaren/out/atlas.npz'); M=json.loads(str(z['meta'])); I=[i for i,m in enumerate(M) if m['part']=='halo']
Q=np.vstack([z[f'P{i}'].reshape(-1,3) for i in I]); N=np.vstack([z[f'N{i}'].reshape(-1,3) for i in I]).astype(float)
a=lambda X,Y:(560+X/4.75,220+Y/4.75)
def on(u):
    o,v=ray('T1',u); v=v/np.linalg.norm(v); d=Q-o; t=d@v; e=np.linalg.norm(d-t[:,None]*v,axis=1); ok=(e<e.min()+6)&((N@v)<0) if ((e<e.min()+6)&((N@v)<0)).any() else e<e.min()+2; i=np.where(ok)[0][t[ok].argmin()]; return Q[i],N[i],e[i]
for k,u,w in (('L airwallex',(1085,405),(1225,410)),('L deloitte',(1275,430),(1385,475)),('L dpw',(1395,440),(1500,560)),('L dpw patch end',(1385,425),(1555,600)),('R cisco',(1430,965),(1545,875)),('R gemini',(1445,860),(1498,772)),('R iron',(1105,1052),(1310,1028)),('R okta',(830,1072),(968,1060)),('mc',(1710,640),(1735,715))):
    p,n,e=on(a(*u)); q,m,f=on(a(*w)); print(k,p.round().astype(int),n.round(2),round(float(e),1),'|',q.round().astype(int),m.round(2),round(float(f),1))
print('ring rows at y~0:',[tuple(r.round().astype(int)) for r in Q[(abs(Q[:,1])<6)&(Q[:,0]>930)][::9]][:14])
