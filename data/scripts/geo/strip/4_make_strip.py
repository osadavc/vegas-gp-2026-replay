"""Overhead strip of the lap from the 2026 pole-lap onboard, corrected camera. Needs vp2.pkl (fitted horizons) and track.json. Output: road_strip.png, 0.25 m per row from s=-150, 0.05 m per column from -18 to 18, + = right of the car's path."""
import numpy as np, json, pickle, sys
from PIL import Image
from scipy.ndimage import gaussian_filter1d as gf, median_filter
P="/Users/osadavc/Documents/Projects/randoms/f1-explore/"; F=P+"research/video/frames/circuit/"; z=np.load("ant_st.npz"); T=json.load(open(P+"public/data/track.json"))
f=540/np.tan(np.radians(49.5)/2); H=1.083; VX=958.; o=-2.1; n=T["count"]; st=T["step"]
X=np.c_[T["x"],-np.array(T["z"])]; t=np.roll(X,-1,0)-np.roll(X,1,0); a=np.unwrap(np.arctan2(t[:,1],t[:,0])); K=gf(np.gradient(a)/st,4,mode="nearest")   # left positive
K[:3]=K[3]; K[-3:]=K[-4]
R=sorted((r[0],r[1]) for v in pickle.load(open("vp2.pkl","rb")).values() for r in v); rk=np.array([r[0] for r in R]); ry=median_filter(np.array([r[1] for r in R],float),9)
def y0(k): j=np.abs(rk-k).min(); v=np.interp(k,rk,ry); w=np.clip(1-j/12,0,1); return np.clip(v*w+177*(1-w),168,184)
ds=.25; S=np.arange(-150,6250,ds); lat=np.arange(-18,18,.05); acc=np.zeros((len(S),len(lat),3),np.float32); wt=np.zeros((len(S),len(lat),1),np.float32)
for k in range(1,960):
    tt=k*.1+o; s0=float(np.interp(tt,z["t"],z["s"]))
    try: im=np.asarray(Image.open(f"{F}a10/{k:04d}.jpg"))
    except FileNotFoundError: break
    i=np.arange(int(np.ceil((s0+6.5-S[0])/ds)),int((s0+30-S[0])/ds)); i=i[(i>=0)&(i<len(S))]
    if len(i)==0: continue
    zs=S[i]-s0; Z,L=np.meshgrid(zs,lat,indexing="ij"); kk=np.interp((s0+zs/2)%T["length"],np.arange(n)*st,K)[:,None]; Xg=L-kk*Z*Z/2
    p=np.arctan((540-y0(k))/f); cp,sp=np.cos(p),np.sin(p); Xc=Xg+Z*(VX-960)/f; z2=Z*cp+H*sp; px=960+f*Xc/z2; py=540+f*(H*cp-Z*sp)/z2
    ok=(px>=0)&(px<1919)&(py>=0)&(py<469)&~((py>395)&(((px>425)&(px<705))|((px>1300)&(px<1605))))&~((py>440)&(px>880)&(px<1340)); q=im[np.clip(py.round().astype(int),0,469),np.clip(px.round().astype(int),0,1919)].astype(np.float32); w=(np.exp(-(Z-6.5)/1.6)*ok)[:,:,None].astype(np.float32); acc[i]+=q*w; wt[i]+=w
M=np.where(wt>1e-9,acc/np.maximum(wt,1e-9),0).astype(np.uint8); Image.fromarray(M).save("road_strip.png"); print(M.shape)
