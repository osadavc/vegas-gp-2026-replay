"""Side view of both walls along the lap, unrolled from the pole-lap onboard with the wall positions of survey.WALLS. Working reference for board order and lengths, not an asset.
Output: walls_L.png, walls_R.png: 0.05 m per column from s=0, 0.02 m per row, 2.2 m high."""
import numpy as np, json, pickle, sys
from PIL import Image
from scipy.ndimage import gaussian_filter1d as gf, median_filter
P="/Users/osadavc/Documents/Projects/randoms/f1-explore/"; F=P+"research/video/frames/circuit/"; sys.path.insert(0,P+"data/scripts/geo"); import survey as V
z=np.load("ant_st.npz"); T=json.load(open(P+"public/data/track.json")); f=540/np.tan(np.radians(49.5)/2); H=1.083; VX=958.; o=-2.1; n=T["count"]; st=T["step"]
X=np.c_[T["x"],-np.array(T["z"])]; t=np.roll(X,-1,0)-np.roll(X,1,0); a=np.unwrap(np.arctan2(t[:,1],t[:,0])); K=gf(np.gradient(a)/st,4,mode="nearest"); K[:3]=K[3]; K[-3:]=K[-4]
R=sorted((r[0],r[1]) for v in pickle.load(open("vp2.pkl","rb")).values() for r in v); rk=np.array([r[0] for r in R]); ry=median_filter(np.array([r[1] for r in R],float),9)
def y0(k): j=np.abs(rk-k).min(); v=np.interp(k,rk,ry); w=np.clip(1-j/12,0,1); return np.clip(v*w+177*(1-w),168,184)
W=np.array(V.WALLS+[(6125,4.5,14),(6150,5.2,14),(6175,6.2,12)],float); ds=.05; S=np.arange(0,6190,ds); hh=np.arange(2.2,0,-.02)
for side,sg in (("L",-1),("R",1)):
    acc=np.zeros((len(hh),len(S),3),np.float32); wt=np.zeros((len(hh),len(S),1),np.float32)
    for k in range(1,960):
        s0=float(np.interp(k*.1+o,z["t"],z["s"]))
        try: im=np.asarray(Image.open(f"{F}a10/{k:04d}.jpg"))
        except FileNotFoundError: break
        d=np.interp(s0+12,W[:,0],W[:,1 if sg<0 else 2]); z0=max(7.,1171*d/925); i=np.arange(max(0,int((s0+z0)/ds)),min(len(S),int((s0+z0+16)/ds)))
        if len(i)==0 or s0<700: continue
        zs=S[i]-s0; lat=sg*np.interp(S[i],W[:,0],W[:,1 if sg<0 else 2]); kk=np.interp((s0+zs/2)%T["length"],np.arange(n)*st,K); Z,Hh=np.meshgrid(zs,hh); Xg=(lat-kk*zs*zs/2)[None]; hc=H-Hh
        p=np.arctan((540-y0(k))/f); cp,sp=np.cos(p),np.sin(p); Xc=Xg+Z*(VX-960)/f; z2=Z*cp+hc*sp; px=960+f*Xc/z2; py=540+f*(hc*cp-Z*sp)/z2
        ok=(px>=0)&(px<1919)&(py>=0)&(py<469)&~((py>395)&(((px>425)&(px<705))|((px>1300)&(px<1605)))); q=im[np.clip(py.round().astype(int),0,469),np.clip(px.round().astype(int),0,1919)].astype(np.float32); w=(np.exp(-(Z-z0)/2)*ok)[:,:,None].astype(np.float32); acc[:,i]+=q*w; wt[:,i]+=w
    Image.fromarray(np.where(wt>1e-9,acc/np.maximum(wt,1e-9),0).astype(np.uint8)).save(f"walls_{side}.png")
