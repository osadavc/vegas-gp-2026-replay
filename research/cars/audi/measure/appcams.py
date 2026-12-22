"""Writes cameras.json for tools/appshot.mjs from the solved photo cameras, moved into the design frame (race ride height)."""
import json, os, numpy as np
from scipy.spatial.transform import Rotation as Rt
H=os.path.dirname(os.path.abspath(__file__)); out={}; ba=json.load(open(H+'/ba.json'))['cams']
def put(k,c,wh,a=12.7,b=39.0):
    t=np.arctan2(b-a,3400); T=np.array([[np.cos(t),0,-np.sin(t)],[0,1,0],[np.sin(t),0,np.cos(t)]]); y,x,z=np.array(c[3:6])*1000; R=Rt.from_rotvec(c[:3]).as_matrix()[:,[1,0,2]]
    out[k]={'wh':list(wh),'pos':(T.T@np.array([x,y,z-a])).round(1).tolist(),'R':(R@T).round(6).tolist(),'f':round(c[6]*1000,1)}
for k,c in ba.items(): put(k,c,(2200,1650))
for k in ('cota','mex','lvtop','lvside','str8'):
    j=json.load(open(f'{H}/cam_{k}.json')); q=j['cam'][7:9] or (0,0); put(k,j['cam'][:7],j['WH'],12.7+q[0]*100,39+q[1]*100)
json.dump(out,open(H+'/cameras.json','w'),indent=1); print(list(out))
