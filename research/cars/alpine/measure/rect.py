"""rect.py out.jpg photo_dir cam axis val a0 a1 b0 b1 px_per_mm grid [gamma] [flip] : orthographic rectification of a photo onto a design plane.
axis y -> image (x right, z up); axis x -> image (y: car's left on image right, z up); axis z -> image (x right, y up)."""
import sys,os,json,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import map_coordinates
from cam import get,H
def rect(img,cam,axis,val,a0,a1,b0,b1,s):
    W,Hh=int((a1-a0)*s),int((b1-b0)*s); a,b=np.meshgrid(a0+(np.arange(W)+.5)/s,b1-(np.arange(Hh)+.5)/s); v=np.full(a.size,float(val))
    P={'y':(a.ravel(),v,b.ravel()),'x':(v,a.ravel(),b.ravel()),'z':(a.ravel(),b.ravel(),v)}[axis]
    q=cam.proj(np.stack(P,1)); im=np.asarray(img,float)
    return Image.fromarray(np.stack([map_coordinates(im[...,k],[q[:,1]-.5,q[:,0]-.5],order=1,mode='constant',cval=40).reshape(Hh,W) for k in range(3)],-1).clip(0,255).astype('uint8'))
if __name__=='__main__':
    out,d,c,ax=sys.argv[1:5]; val,a0,a1,b0,b1,s,g=map(float,sys.argv[5:12]); gm=float(sys.argv[12]) if len(sys.argv)>12 else 1
    f=json.load(open(os.path.join(H,'cams.json')))[c]['file']
    im=rect(Image.open(os.path.join(d,f)).convert('RGB'),get(c),ax,val,a0,a1,b0,b1,s)
    fl=len(sys.argv)>13
    if fl: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    if gm!=1: im=im.point([int(255*(i/255)**gm) for i in range(256)]*3)
    D=ImageDraw.Draw(im,'RGBA'); F=ImageFont.load_default(13)
    for t in np.arange(np.ceil(a0/g)*g,a1,g):
        x=((a1-t) if fl else (t-a0))*s; big=round(t/g)%5==0; D.line([(x,0),(x,im.height)],fill=(255,255,255,130 if big else 55))
        if s*g>=34 or big: D.text((x+2,1),'%d'%t,fill=(255,255,0),font=F,stroke_width=2,stroke_fill=(0,0,0))
    for t in np.arange(np.ceil(b0/g)*g,b1,g):
        y=(b1-t)*s; big=round(t/g)%5==0; D.line([(0,y),(im.width,y)],fill=(255,255,255,130 if big else 55)); D.text((2,y+1),'%d'%t,fill=(255,255,0),font=F,stroke_width=2,stroke_fill=(0,0,0))
    im.save(out,quality=92); print(out,im.size)
