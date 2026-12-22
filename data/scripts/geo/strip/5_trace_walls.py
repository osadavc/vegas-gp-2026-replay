import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import median_filter,gaussian_filter
A=np.asarray(Image.open("road_strip.png")).astype(float); S0,ds,l0,dl=-150,.25,-18,.05; W=A.shape[1]; c=W//2
n=len(A)//8; B=A[:n*8].reshape(n,8,W,3).mean(1); B=gaussian_filter(B,(.6,1.2,0)); sat=(B.max(2)-B.min(2))/(B.max(2)+8); out=np.full((n,2),np.nan)
for i in range(n):
    ref=np.median(B[i,c-26:c+26],0); L=ref.mean()
    if L<25: continue
    for side,sg in ((0,-1),(1,1)):
        run=0
        for k in range(16,c-2):
            p=B[i,c+sg*k]; v=p.mean(); bad=(v<.5*L and v>1) or (sat[i,c+sg*k]>.33 and abs(p-ref).max()>30)
            if v<1: run=0 if k<c-80 else run; continue
            run=run+1 if bad else 0
            if run>=12: out[i,side]=(k-11)*dl; break
s=S0+(np.arange(n)+.5)*2; np.save("edges3.npy",np.c_[s,out]); im=Image.open("road_strip.png"); d=ImageDraw.Draw(im)
f=out.copy()
for k in (0,1): m=~np.isnan(f[:,k]); f[:,k]=median_filter(np.interp(s,s[m],f[m,k]),9)
for k,sg in ((0,-1),(1,1)): d.line([(c+sg*f[i,k]/dl,(i+.5)*8) for i in range(n)],fill=(0,255,255),width=2)
im.save("road_strip_e.png"); np.save("edges3f.npy",np.c_[s,f])
for a in range(700,6200,100):
    m=(s>=a)&(s<a+100); print(a,"L %.2f R %.2f W %.2f sd %.2f"%(np.median(f[m,0]),np.median(f[m,1]),np.median(f[m].sum(1)),f[m].sum(1).std()),end=" | " if (a//100)%3 else "\n")
