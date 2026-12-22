from cam import *
from scipy.optimize import least_squares
pts=[((-2e6,87,1090),(647,126),(1,.5)),((15,0,650),(675,None),(1.5,0)),((1085,690,754),(115,425),(.25,.25)),((1000,470,754),(300,408),(.25,.25)),((1000,-470,754),(1135,410),(.25,.25))]
box={'FL':dict(l=268,t=272),'FR':dict(r=1073,t=274)}
def run(x0,z0,sx,k1on):
    c=start((1280,720),(x0,87,z0),(-1000,60,600),760.); p0=np.r_[c.p,0.]
    def prj(X,q):
        c.p=q[:9]; uv=c.proj(X); f=np.exp(q[6]); d=(uv-[640,360])/f; r2=(d**2).sum(1,keepdims=True); return (d*(1+q[9]*r2))*f+[640,360]
    az,el=np.meshgrid(np.linspace(0,2*np.pi,73),np.linspace(-.6,np.pi/2,30)); d=np.stack([-np.cos(az)*np.cos(el),np.sin(az)*np.cos(el),np.sin(el)],-1).reshape(-1,3); rr=(abs(d/[143,122,133])**2.22).sum(1)**(-1/2.22); H=d*rr[:,None]; th=np.radians(8); H=H@np.array([[np.cos(th),0,-np.sin(th)],[0,1,0],[np.sin(th),0,np.cos(th)]]).T+HC
    def res(q,full=False):
        o=[];nm=[]
        uv=prj(H,q); b=abs(uv[:,1]-690)<14; o+=[.6*(uv[:,1].min()-536),.4*(uv[b,0].min()-618),.4*(uv[b,0].max()-1076)] if b.sum()>2 else [300,300,300]; nm+=['helT','helL','helR']; ab=prj([(1812,50,1006),(1806,95,1002)],q); o+=[.5*min(0,ab[0,1]-735),.5*min(0,ab[1,1]-735)]; nm+=['airbox','airbox2']
        for k,b in box.items():
            uv=prj(TP[k],q); v=dict(l=uv[:,0].min(),r=uv[:,0].max(),t=uv[:,1].min())
            for s_,m in b.items(): o.append(v[s_]-m); nm.append(k+s_)
        for X,m,w in pts:
            uv=prj([X],q)[0]
            for i in(0,1):
                if m[i] is not None and w[i]: o.append(w[i]*(uv[i]-m[i])); nm.append(str(X[:1])+'uv'[i])
        n=len(o); o+=[(q[7]-640)/4,(q[8]-360)/4,(-q[0]*1000-x0)/sx,(q[2]*1000-z0)/sx,q[9]/(.1 if k1on else 1e-4)]
        return (np.array(o[:n]),nm) if full else np.array(o)
    o=least_squares(res,p0,x_scale=[1,1,1,.01,.01,.01,.1,50,50,.1],loss='soft_l1',f_scale=3,max_nfev=4000); q=o.x; e,nm=res(q,True)
    print(' '.join(f'{a}:{b:.1f}' for a,b in zip(nm,e))); r=R.from_rotvec(q[3:6]).as_matrix()
    print('  cam',np.round(q[:3]*1000*[-1,1,1]),'f %.0f k1 %.3f pp %.0f %.0f rms %.2f pitch %.1f yaw %.1f roll %.1f vfov %.1f'%(np.exp(q[6]),q[9],q[7],q[8],np.sqrt((e**2).mean()),np.degrees(np.arcsin(r[2][2])),np.degrees(np.arctan2(r[2][1],r[2][0])),np.degrees(np.arcsin(r[0][2])),np.degrees(2*np.arctan(360/np.exp(q[6])))))
    c.p=q[:9]; return c,q

for st in (1880,1850,1830):
    HC=np.array([1606,0,744.]); print('---',HC); c,q=run(st,1065,1000,True)
json.dump(dict(size=[1280,720],p=list(q[:9]),k1=q[9]),open('cam_tc12.json','w'))
