"""rect.py cam src plane(yval) x0 x1 z0 z1 px_per_mm out [gamma] [axis=1] : warp photo onto plane y=val (or z=val with axis 2; x,y grid) with mm grid"""
import sys
from cam import *
import cv2
def rect(camn,src,val,x0,x1,z0,z1,s,out,g=1.0,axis=1,grid=100,flip=False):
    c=load(f'cam_{camn}.json')
    im=cv2.imread(src) if not src.endswith('webp') else cv2.cvtColor(np.array(__import__('PIL.Image',fromlist=['x']).open(src).convert('RGB')),cv2.COLOR_RGB2BGR)
    W=int((x1-x0)*s);H=int((z1-z0)*s)
    xs=x0+(np.arange(W)+.5)/s; zs=z1-(np.arange(H)+.5)/s
    if flip: xs=xs[::-1]
    X,Z=np.meshgrid(xs,zs); 
    P=np.stack([X,np.full_like(X,val),Z],-1) if axis==1 else (np.stack([X,Z,np.full_like(X,val)],-1) if axis==2 else np.stack([np.full_like(X,val),X,Z],-1))
    uv=c.proj(P.reshape(-1,3)).reshape(H,W,2).astype(np.float32)
    o=cv2.remap(im,uv[...,0],uv[...,1],cv2.INTER_CUBIC)
    if g!=1: o=(255*(o/255.)**g).astype(np.uint8)
    if grid:
        ov=o.copy()
        for v in range(int(np.ceil(x0/grid))*grid,int(x1),grid):
            u=int((v-x0)*s) if not flip else int((x1-v)*s)
            cv2.line(ov,(u,0),(u,H),(255,0,255),1); cv2.putText(ov,str(v),(u+2,12),0,.42,(0,255,255),1)
        for v in range(int(np.ceil(z0/grid))*grid,int(z1),grid):
            u=int((z1-v)*s); cv2.line(ov,(0,u),(W,u),(255,0,255),1); cv2.putText(ov,str(v),(2,u+13),0,.42,(0,255,255),1)
        o=cv2.addWeighted(ov,.55,o,.45,0)
    cv2.imwrite(out,o,[cv2.IMWRITE_JPEG_QUALITY,90]); print(out,W,H)
if __name__=='__main__':
    a=sys.argv; rect(a[1],a[2],float(a[3]),*map(float,a[4:8]),float(a[8]),a[9],float(a[10]) if len(a)>10 else 1,int(a[11]) if len(a)>11 else 1)
