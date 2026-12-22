"""Best plain camera for the app: position, pitch and field only (no yaw, roll, distortion or picture offset)."""
exec(open('lens2.py').read().split("\nscore('mine")[0].split("a=g('0060')")[0])
HC=np.array([1606,0,744.]); az,el=np.meshgrid(np.linspace(0,2*np.pi,73),np.linspace(-.6,np.pi/2,30)); d=np.stack([-np.cos(az)*np.cos(el),np.sin(az)*np.cos(el),np.sin(el)],-1).reshape(-1,3); rr=(abs(d/[143,122,133])**2.22).sum(1)**(-1/2.22); H=d*rr[:,None]; th=np.radians(8); H=H@np.array([[np.cos(th),0,-np.sin(th)],[0,1,0],[np.sin(th),0,np.cos(th)]]).T+HC
FEAT=[((1175,87,888),(810/1.25,400/1.25)),((1194,2,874),(925/1.25,426/1.25)),((1278,253,639),(580/1.25,770/1.25)),((1285,-259,640),(1285/1.25,770/1.25)),((961,11,676),(880/1.25,550/1.25))]
def mk(q):
    x,y,z,p,fov=q; f=360/np.tan(np.radians(fov/2)); return start((1280,720),(x,y,z),(x-1000,y,z+1000*np.tan(np.radians(p))),f)
def res(q,full=False):
    c=mk(q); e=[]
    for k,b in box.items():
        uv=c.proj(TP[k]); v=dict(l=uv[:,0].min(),r=uv[:,0].max(),t=uv[:,1].min()); e+=[v[s]-m for s,m in b.items()]
    for X,m,w in pts:
        if X[0]<-1e5: continue
        uv=c.proj([X])[0]; e+=[uv[i]-m[i] for i in(0,1) if m[i] is not None and w[i]]
    uv=c.proj(H); b=abs(uv[:,1]-690)<14; e+=[uv[:,1].min()-536,uv[b,0].min()-618,uv[b,0].max()-1076] if b.sum()>2 else [200]*3
    n=len(e); 
    if not full: e+=[min(0,c.proj([P])[0][1]-735) for P in((1812,50,1006),(1806,95,1002))]
    return np.array(e)
for lbl,q in (('mine',[1866,93,1061,-17.4,50.1]),('library',[1882,115,1075,-18,52])): print(lbl,'%.1f px'%np.sqrt((res(q,True)**2).mean()))
o=least_squares(res,[1866,93,1061,-17.4,50.1],x_scale=[20,20,20,1,1]); print('best plain',np.round(o.x,1),'%.1f px'%np.sqrt((res(o.x,True)**2).mean()),np.round(res(o.x,True)))
