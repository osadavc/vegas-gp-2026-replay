"""The T-camera of car 55 in the race (radio video, 10:20), solved from points that solve.py's photos place on the car.
uv run --with numpy --with scipy python research/cars/williams/measure/tcam.py ; adds rr620_tcam to cameras.json (frame scaled to 1600 x 900)."""
import json, os
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
FL=np.array([1,-1,1.])
P=[('sLfo',(653,607),(1069,265,653),1),('sLfi',(700,605),(1069,200,661),1),('sLri',(549,866),(1410,271,662),1),('sLro',(437,872),(1410,334,647),1),('sRfi',(1087,605),(1069,-200,661),1),('sRfo',(1140,608),(1069,-265,653),1),('sRri',(1350,858),(1410,-271,662),1),('sRro',(1455,866),(1410,-334,647),1),
('orLf',(485,582),(1378,287,833),1),('orRf',(1420,580),(1378,-287,833),1),('orLr',(462,628),(1418,300,832),1),('orRr',(1470,625),(1418,-300,832),1),('durLn',(440,658),(1439,294,831),1),('durLf',(318,872),(1572,306,808),1),('durRn',(1502,655),(1439,-294,831),1),
('nuveen',(880,556),(988,0,683),1),('mL_o',(140,590),(1115,689,747),.5),('mL_t',(200,522),(1102,664,760),.0),('wilH',(913,403),(1140,0,889),1)]
n=[p[0] for p in P]; uv=np.array([p[1] for p in P],float); X=np.array([p[2] for p in P],float); w=np.array([p[3] for p in P],float)
def proj(p,X): R=Ro.from_rotvec(p[3:6]).as_matrix(); C=(X*FL-p[:3]*FL)@R.T; f=np.exp(p[6]); return np.column_stack([800+f*C[:,0]/C[:,2],450+f*C[:,1]/C[:,2]])
c=np.array([1862,103,1096.]); pt=np.radians(-18); z=np.array([-np.cos(pt),0,np.sin(pt)]); x=np.cross(z,[0,0,1.]); x/=np.linalg.norm(x); y=np.cross(z,x)
p0=np.r_[c,Ro.from_matrix(np.stack([x,y,z])).as_rotvec(),np.log(871)]
s=least_squares(lambda p:np.r_[((proj(p,X)-uv)/6*w[:,None]).ravel(),(p[:3]-c)/400],p0,loss='soft_l1',x_scale=[50,50,50,.05,.05,.05,.05],max_nfev=600); p=s.x; r=proj(p,X)-uv
R=Ro.from_rotvec(p[3:6]).as_matrix(); fw=R[2]; f=np.exp(p[6])
print('pos',np.round(p[:3]),'pitch',round(np.degrees(np.arcsin(fw[2])),1),'yaw',round(np.degrees(np.arctan2(-fw[1],-fw[0])),1),'roll',round(np.degrees(np.arctan2(R[0][2],-R[1][2])),1),'vfov',round(2*np.degrees(np.arctan(450/f)),1))
print({a:tuple(int(v) for v in np.round(q)) for a,q in zip(n,r)})
C=dict(wh=[1600,900],pos=p[:3].tolist(),R=(R*FL).tolist(),f=float(f)); J=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cameras.json'))); J['rr620_tcam']=C; json.dump(J,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cameras.json'),'w'),indent=1)
