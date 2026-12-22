# rect.py photo plane value a0 a1 b0 b1 mm_per_px out [gamma] [grid]
import sys; A=sys.argv[1:]; sys.argv=['ba.py','0.5']
import numpy as np, cv2
import ba
from PIL import Image,ImageDraw
G,Pv,C=ba.unpack(np.load('ba3250.npy'))
def cam(k): return C[ba.keys.index(k)]
def P(k,X): return ba.proj(cam(k),X,ba.photos[k]['size'])
def campos(k):
    c=cam(k); R=cv2.Rodrigues(c[1:4])[0]; d=np.exp(c[6]); w=R.T@(-np.array([c[4],c[5],d])); return w[[1,0,2]]+np.array([1400,0,400])
def rect(k,plane,val,a0,a1,b0,b1,mm,gam=1.0,grid=100,img=None,flip=False):
    # side: plane 'y' -> a=x,b=z ; top: plane 'z' -> a=x,b=y ; front: plane 'x' -> a=y,b=z
    W=int(abs(a1-a0)/mm);H=int(abs(b1-b0)/mm)
    a=np.linspace(a0,a1,W);b=np.linspace(b0,b1,H); AA,BB=np.meshgrid(a,b)
    V=np.full(AA.shape,float(val))
    X={'y':np.stack([AA,V,BB],-1),'z':np.stack([AA,BB,V],-1),'x':np.stack([V,AA,BB],-1)}[plane]
    uv=P(k,X.reshape(-1,3)).reshape(H,W,2).astype('float32')
    im=cv2.imread(img or ba.photos[k]['img']); out=cv2.remap(im,uv[...,0],uv[...,1],cv2.INTER_AREA if 0 else cv2.INTER_LINEAR)
    out=((out/255.)**(1/gam)*255).astype('uint8')
    I=Image.fromarray(out[...,::-1]); D=ImageDraw.Draw(I)
    def ticks(lo,hi):
        l,h=min(lo,hi),max(lo,hi); return range(int(-(-l//grid)*grid),int(h)+1,grid)
    for t in ticks(a0,a1):
        px=(t-a0)/(a1-a0)*W; D.line([(px,0),(px,H)],fill=(0,255,255) if t%500 else (255,0,255),width=1); D.text((px+2,1),str(t),fill='yellow')
    for t in ticks(b0,b1):
        py=(t-b0)/(b1-b0)*H; D.line([(0,py),(W,py)],fill=(0,255,255) if t%500 else (255,0,255),width=1); D.text((2,py+1),str(t),fill='yellow')
    return I
if __name__=='__main__':
    k,pl,v,a0,a1,b0,b1,mm,out=A[:9]; g=float(A[9]) if len(A)>9 else 1; gr=int(A[10]) if len(A)>10 else 100
    print(k,'cam',campos(k).round(0)); I=rect(k,pl,float(v),*map(float,(a0,a1,b0,b1,mm)),g,gr); I.save(out,quality=88); print(I.size)
