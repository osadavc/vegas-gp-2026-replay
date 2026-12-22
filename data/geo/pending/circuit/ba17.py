exec(open('/private/tmp/claude-501/s/322996098258/scratchpad/circuit/pj2.py').read())
from scipy.optimize import least_squares; from scipy.interpolate import CubicSpline; from PIL import Image
OUT='/private/tmp/claude-501/s/322996098258/scratchpad/circuit/'; zz=np.load(OUT+'ant_st.npz')
G={940:[181,183,187,189,186,181],941:[195,197,199,201,199,196],942:[217,219,217,214,211,208],944:[235,239,239,236,232,229],945:[237,243,246,246,243,239],946:[241,248,254,255,253,251],947:[241,250,257,260,261,257],948:[228,238,246,254,260,262],949:[223,233,240,248,256,261],951:[195,206,216,226,236,245],952:[176,189,201,213,225,235],953:[149,165,180,195,210,222],954:[120,137,154,171,188,203],955:[95,115,135,153,170,186],956:[70,88,107,124,140,157]}
Zg=np.array([30,25,20,15,10,6.]); F,VX,HC,Y0=1171.,958.,1.083,187.; OBS={}
for k,g in G.items():   # refine: brightest narrow ridge near the guess
    im=np.asarray(Image.open(R+f'research/video/frames/circuit/a10/{k:04d}.jpg').convert('L')).astype(float); f=CubicSpline(Zg[::-1],(np.array(g)*.0523-13)[::-1]); o=[]
    for z in np.arange(6,27,1.5):
        x0=float(f(z)); xs=np.arange(-.45,.451,.03)+x0; v=Y0+F*HC/z; rows=np.arange(int(round(v-1)),int(round(v+2))); u=VX+F*xs/z
        if v>466: continue
        pr=np.mean([np.interp(u,np.arange(1920),im[np.clip(r,0,469)]) for r in rows],0); w=max(1,int(.09/.03)); b=np.convolve(np.pad(pr,w,mode='edge'),np.ones(2*w+1)/(2*w+1),'valid'); s=b-(np.interp(xs-.35,xs,b)+np.interp(xs+.35,xs,b))/2; j=int(s.argmax()); o.append((float(xs[j]) if s[j]>2.5 else x0,z,.12 if s[j]>2.5 else .35))
    OBS[k]=np.array(o)
K=sorted(OBS); sk=np.array([np.interp(k*.1-2.1,zz['t'],zz['s']) for k in K])
# ends: our own line on Harmon, left track edge of the detailed drawing
wht=lambda s: np.interp(s,[6000,6014,6036],[5.3,6.4,7.42]); ha=np.arange(6028.,6050.,2.); HA=P(ha,wht(np.minimum(ha,6036)))[:,[0,2]]
pc=json.load(open(R+'data/geo/fia/pit_straight.json'))['layers']; from shapely.geometry import LineString
tr=LineString([(x,-y) for x,y in np.array(pc['track'][0],float).reshape(-1,2)])
def edge(s,lo=-9.,hi=12.): a,b=P(np.array([s]),lo)[0][[0,2]],P(np.array([s]),hi)[0][[0,2]]; g=LineString([a,b]).intersection(tr); return np.array(getattr(g,'geoms',[g])[-1].coords[0] if hasattr(g,'geoms') else g.coords[0])
cs=np.arange(6148.,6186.,3.); CA=np.array([edge(s) for s in cs])
ns=np.arange(6015.,6201.,9.); d0=np.interp(ns,[6015,6040,6100,6145,6165,6185,6200],[6.6,7.4,5.,-.9,2.35,6.4,7.4]); n=len(ns); nf=len(K)
B0=P(ns,0.)[:,[0,2]]; Bl=left(ns)[:,[0,2]]
def curve(d): return CubicSpline(ns,B0+Bl*d[:,None])
fs=np.arange(6015.,6200.,1.)
def res(p,parts=False):
    d=p[:n]; cx=p[n:n+nf]; cs_=p[n+nf:n+2*nf]; h=p[n+2*nf:n+3*nf]; dv=p[-1]; E=curve(d)(fs); T=np.gradient(E,axis=0); T/=np.hypot(*T.T)[:,None]; N=np.c_[T[:,1],-T[:,0]]
    c=CamP(cs_,cx); r=[]; f=np.c_[np.sin(h),np.cos(h)]; rt=np.c_[-np.cos(h),np.sin(h)]   # picture right for heading (sin, cos) with +x east, +z south
    ob=[]
    for i,k in enumerate(K):
        o=OBS[k]; yaw=dv*np.pi/180; X=o[:,0]+o[:,1]*np.tan(yaw); W=c[i]+f[i]*o[:,1:2]+rt[i]*X[:,None]; j=((W[:,None]-E[None])**2).sum(-1).argmin(1); ob.append(((W-E[j])*N[j]).sum(1)/(o[:,2]+.006*o[:,1]))
    ob=np.concatenate(ob); mv=np.diff(c,axis=0); ds=np.diff(sk); r_len=(np.hypot(*mv.T)-ds)/.35; hm=np.arctan2(mv[:,0],mv[:,1]); r_h=((hm-(h[1:]+h[:-1])/2+np.pi)%(2*np.pi)-np.pi)/np.radians(.5)
    e=curve(d); a1=(e(np.interp(ha,[6015,6200],[6015,6200]))-HA); j=((HA[:,None]-E[None])**2).sum(-1).argmin(1); a1=((HA-E[j])*N[j]).sum(1)/.3; j=((CA[:,None]-E[None])**2).sum(-1).argmin(1); a2=((CA-E[j])*N[j]).sum(1)/.2
    th=np.unwrap(np.arctan2(T[:,0],T[:,1])); sm=np.diff(th[::9],2)*60; hh=np.diff(h,2)*25
    out=dict(ob=ob,len=r_len,head=r_h,ha=a1,ca=a2,sm=sm,hh=hh,s=(cs_-sk)/4.,dv=np.array([dv/1.])); return out if parts else np.concatenate(list(out.values()))
def CamP(s,d): return P(s,0.)[:,[0,2]]+left(s)[:,[0,2]]*d[:,None]
a=P(sk+1,0.)[:,[0,2]]-P(sk-1,0.)[:,[0,2]]; h0=np.unwrap(np.arctan2(a[:,0],a[:,1])); q0=np.interp(sk,ns,d0)+np.array([OBS[k][0,0] for k in K])
r=least_squares(res,np.r_[d0,q0,sk,h0,0.],loss='soft_l1',max_nfev=300); o=res(r.x,True); print('cost',round(r.cost,1),{k:round(float(np.sqrt((v**2).mean())),2) for k,v in o.items()},'yaw',round(r.x[-1],2),'shift s',np.round(r.x[n+nf:n+2*nf]-sk,1).tolist())
E=curve(r.x[:n])(fs); S=np.arange(6016.,6200.,4.); D=[]
for s in S:
    a,b=P(np.array([s]),-14.)[0][[0,2]],P(np.array([s]),14.)[0][[0,2]]; g=LineString([a,b]).intersection(LineString(E)); D.append(np.nan if g.is_empty else round(float((np.array(getattr(g,'geoms',[g])[0].coords[0])-P(np.array([s]),0.)[0][[0,2]])@left(np.array([s]))[0][[0,2]]),2))
print('left edge d',dict(zip(S.astype(int).tolist(),D))); print('car s,d',[(int(a),round(b,1)) for a,b in zip(r.x[n+nf:n+2*nf],r.x[n:n+nf])]); np.savez(OUT+'ba17.npz',s=S,d=np.array(D),x=r.x)
