# per-frame vanishing point from the road's own parallel lines (sharpest rectified columns), then lane pitch in units of camera height
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d as gf, median_filter
F="/Users/osadavc/Documents/Projects/randoms/f1-explore/research/video/frames/circuit/a10/"; z=np.load("ant_st.npz"); f=540/np.tan(np.radians(49.5)/2)
Zs=np.geomspace(5.6,17,70); Xs=np.arange(-6.5,6.5,.03); ZZ,XX=np.meshgrid(Zs,Xs,indexing="ij")
def rect(g,y0,vx):
    p=np.arctan((540-y0)/f); cp,sp=np.cos(p),np.sin(p); z2=ZZ*cp+sp; px=960+f*(XX+ZZ*(vx-960)/f)/z2; py=540+f*(cp-ZZ*sp)/z2
    ok=(px>1)&(px<1918)&(py>1)&(py<468)&~((py>395)&(((px>430)&(px<700))|((px>1300)&(px<1600)))); x=np.clip(px,0,1918); y=np.clip(py,0,468); i=x.astype(int); j=y.astype(int); a=x-i; b=y-j
    q=(g[j,i]*(1-a)+g[j,i+1]*a)*(1-b)+(g[j+1,i]*(1-a)+g[j+1,i+1]*a)*b; return q,ok
def prof(g,y0,vx):
    q,ok=rect(g,y0,vx); n=ok.sum(0); c=(q*ok).sum(0)/np.maximum(n,1); return c,n
def load(k):
    im=np.asarray(Image.open(F+f"{k:04d}.jpg")).astype(float); s=im.max(2)-im.min(2); g=im.mean(2); bg=median_filter(g[::1],(1,61)); r=np.clip(g-bg,0,60); r[s>40]=0; r[:215]*=1; return r
def score(g,y0,vx):
    c,n=prof(g,y0,vx); m=n>25; return (np.diff(c)[m[1:]]**2).sum()/ .03
segs=[("Pit",70,175),("Koval",1150,1440),("Strip S",3560,3900),("Strip M",3960,4220),("Strip N",4260,4850),("Harmon",5420,5900)]
res={}
for nm,a,b in segs:
    ks=[k for k in range(1,955) if a<=np.interp(k*.1-2.1,z["t"],z["s"])<b][::2]; R=[]
    for k in ks:
        g=load(k); best=max(((score(g,y0,vx),y0,vx) for y0 in range(150,206,4) for vx in range(930,1001,6))); 
        _,y0,vx=best; best=max(((score(g,y,x),y,x) for y in np.arange(y0-3,y0+3.1,1) for x in np.arange(vx-5,vx+5.1,1))); c,n=prof(g,best[1],best[2]); R.append((k,best[1],best[2],best[0],c*(n>20)))
    res[nm]=R; y=np.array([r[1] for r in R]); x=np.array([r[2] for r in R]); w=np.array([r[3] for r in R]); g=w>np.median(w); print(nm,len(ks),"frames; horizon row %.1f (sd %.1f), column %.0f; best half: %.1f"%(np.median(y),y.std(),np.median(x),np.median(y[g])))
    # line pitch: gaps between ridge peaks of single frames
    G=[]
    for r in R:
        c=gf(r[4],2); pk=[i for i in range(6,len(c)-6) if c[i]==c[i-6:i+7].max() and c[i]>5]; G+=[abs(Xs[i]-Xs[j]) for i in pk for j in pk if j<i]
    G=np.array(G); G=G[(G>1.5)&(G<8)]
    if len(G)>8:
        ps=np.arange(2.7,3.8,.01); sc=[np.mean(np.cos(2*np.pi*G/p)) for p in ps]; p=ps[int(np.argmax(sc))]; print("    line pitch %.2f h (score %.2f, n %d) -> h = %.3f if lanes are 3.38 m, %.3f if 3.35 m"%(p,max(sc),len(G),3.38/p,3.353/p))
import pickle; pickle.dump({k:[r[:4] for r in v] for k,v in res.items()},open("vp2.pkl","wb"))
