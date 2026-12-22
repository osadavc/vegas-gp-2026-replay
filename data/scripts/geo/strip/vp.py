import numpy as np
from PIL import Image
F="/Users/osadavc/Documents/Projects/randoms/f1-explore/research/video/frames/circuit/a10/"; z=np.load("ant_st.npz"); f=540/np.tan(np.radians(49.5)/2)
def ransac(P,it=400,tol=1.5,ax=0):   # line x=a+b*y (ax=0) or y=a+b*x (ax=1)
    rng=np.random.default_rng(0); u,v=(P[:,1],P[:,0]) if ax==0 else (P[:,0],P[:,1]); best=None
    if len(P)<12: return None
    for _ in range(it):
        i,j=rng.choice(len(P),2,replace=False)
        if abs(u[i]-u[j])<20: continue
        b=(v[i]-v[j])/(u[i]-u[j]); a=v[i]-b*u[i]; m=abs(v-a-b*u)<tol
        if best is None or m.sum()>best.sum(): best=m
    if best is None: return None
    b,a=np.polyfit(u[best],v[best],1); r=(v-a-b*u)[best]; return a,b,int(best.sum()),float(r.std())
def white(im):   # right white line: narrow bright ridge, rows 215..400
    g=im.mean(2); P=[]
    for y in range(215,400,2):
        r=g[y]; k=int(3+(y-190)*.05); c=np.convolve(r,np.ones(k)/k,"same"); bg=(np.roll(c,3*k)+np.roll(c,-3*k))/2; q=c-bg; x0=980; x=x0+int(np.argmax(q[x0:1500])); 
        if q[x]>18: P.append((x,y))
    return np.array(P,float)
def leftfoot(im):   # colour-to-asphalt edge of the left wall, columns 20..760
    s=im.max(2)-im.min(2); P=[]
    for x in range(20,760,6):
        c=s[:,max(0,x-3):x+4].mean(1); ys=[y for y in range(175,300) if c[y-5:y].mean()>45 and c[y+4:y+12].max()<26]
        if ys: P.append((x,ys[-1]))
    return np.array(P,float)
def ground(px,py,y0,vx,h=1.):
    p=np.arctan((540-y0)/f); cp,sp=np.cos(p),np.sin(p); v=(py-540)/f; Z=h*(cp-v*sp)/(sp+v*cp); z2=Z*cp+h*sp; return (px-960)/f*z2-Z*(vx-960)/f/np.hypot(1,0), Z
out=[]
for k in range(29,56):
    im=np.asarray(Image.open(F+f"{k:04d}.jpg")).astype(float); a=ransac(white(im)); b=ransac(leftfoot(im),ax=1)
    if not a or not b: continue
    # x=a0+a1*y ; y=b0+b1*x
    y=(b[0]+b[1]*a[0])/(1-b[1]*a[1]); x=a[0]+a[1]*y; XR=ground(a[0]+a[1]*330,330,y,x)[0]; XL=ground(100,b[0]+b[1]*100,y,x)[0]; s=np.interp(k*.1-2.1,z["t"],z["s"]); v=np.interp(k*.1-2.1,z["t"],z["v"])
    out.append((s,x,y,XL,XR,XR-XL)); print("k%d s%.0f v%.0f VP (%.0f, %.1f)  L %.2fh R %.2fh  sum %.2fh -> h=%.3f  fit n %d/%d sd %.1f/%.1f"%(k,s,v,x,y,XL,XR,XR-XL,15.05/(XR-XL),a[2],b[2],a[3],b[3]))
o=np.array(out); print("median VP y %.1f x %.1f, h %.3f +- %.3f"%(np.median(o[:,2]),np.median(o[:,1]),np.median(15.05/o[:,5]),np.std(15.05/o[:,5])/np.sqrt(len(o))))
