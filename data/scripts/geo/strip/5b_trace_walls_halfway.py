"""Wall foot on the overhead strip: 10 m blocks, median colour profile across the road, halfway point between the asphalt and the bottom strip of the wall. Starts from the threshold trace (edges3f.npy), which stops early where boards tint the road."""
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import median_filter,gaussian_filter1d as gf
Image.MAX_IMAGE_PIXELS=None
A=np.asarray(Image.open("road_strip.png")).astype(np.float32); W=A.shape[1]; c=W//2; dl=.05; g=np.load("edges3f.npy"); s=np.arange(700,6151,5.); out=np.full((len(s),2),np.nan)
def prof(a,b):
    P=A[int((a+150)*4):int((b+150)*4)]; m=P.sum(2)>6; q=np.where(m[...,None],P,np.nan)
    with np.errstate(all="ignore"): r=np.nanmedian(q,0)
    r[m.sum(0)<len(P)*.35]=np.nan; return r
import warnings; warnings.simplefilter("ignore")
for i,v in enumerate(s):
    r=prof(v-5,v+5)
    for side,sg in ((0,-1),(1,1)):
        e=float(np.interp(v,g[:,0],g[:,side+1])); x=np.arange(0,17.8,.05); q=r[np.clip((c+sg*np.round(x/dl)).astype(int),0,W-1)]; good=np.isfinite(q[:,0])
        if good.sum()<60: continue
        q=np.stack([np.interp(x,x[good],q[good,k]) for k in range(3)],1); q=gf(q,1.5,axis=0); q[x>x[good].max()]=np.nan
        road=np.nanmedian(q[(x>max(.3,e-3.2))&(x<max(1.,e-1.2))],0); bd=np.sqrt(np.nansum((q-road)**2,1)); win=(x>e-.6)&(x<e+2.4)&np.isfinite(q[:,0])
        if win.sum()<20: continue
        xi=x[win]; bi=bd[win]; top=np.maximum.accumulate(bi); 
        # bottom strip colour: first plateau after the steepest rise
        k=int(np.argmax(np.gradient(gf(bi,2)))); lvl=np.median(bi[k+4:k+12]) if k+6<len(bi) else bi[-1]; h=np.where(bi>.5*lvl)[0]; out[i,side]=xi[h[0]] if len(h) else e
f=np.zeros_like(out)
for k in (0,1): m=np.isfinite(out[:,k]); f[:,k]=gf(median_filter(np.interp(s,s[m],out[m,k]),7),1.2)
np.save("edges5.npy",np.c_[s,f]); im=Image.open("road_strip.png"); d=ImageDraw.Draw(im)
for k,sg in ((0,-1),(1,1)): d.line([(c+sg*f[i,k]/dl,(s[i]+150)*4) for i in range(len(s))],fill=(0,255,255),width=2)
im.save("road_strip_e.png")
for a in range(700,6100,100): m=(s>=a)&(s<a+100); print(a,"L %.1f R %.1f W %.1f"%(np.median(f[m,0]),np.median(f[m,1]),np.median(f[m].sum(1))),end=" | " if (a//100)%5!=1 else "\n")
