import sys,json,numpy as np
from PIL import Image,ImageDraw
exec(open("geo.py").read())
T=json.load(open(G+"../../public/data/track.json")); X=np.c_[T["x"],T["z"]]; Nn=np.c_[T["leftX"],T["leftZ"]]; fr=(1,F["rotationRad"],F["tx"],F["ty"]); im=np.asarray(Image.open(G+"imagery/naip.jpg").convert("RGB"))
MO=Image.open("road_mosaic2.png"); out=sys.argv[1]; s0=int(sys.argv[2]); rows=int(sys.argv[3]); L=int(sys.argv[4]); W=1800; H=260
O=Image.new("RGB",(W,rows*(2*H+24))); d=ImageDraw.Draw(O); n=len(X); st=T["step"]
def aerial(a):
    s=a+np.arange(W)/W*L; dd=16-np.arange(H)/H*32; j=(s/st)%n; i=j.astype(int); f=(j-i)[:,None]; P=X[i]*(1-f)+X[(i+1)%n]*f; Q=Nn[i]*(1-f)+Nn[(i+1)%n]*f
    p=(P[None]+Q[None]*dd[:,None,None]).reshape(-1,2); e=inv(fr,np.c_[p[:,0],-p[:,1]]); q=enu2px(e); x=np.clip(q[:,0].round().astype(int),0,im.shape[1]-1); y=np.clip(q[:,1].round().astype(int),0,im.shape[0]-1); return Image.fromarray(im[y,x].reshape(H,W,3))
for r in range(rows):
    a=s0+r*L; i=int((a+150)/.25); q=MO.crop((0,i,640,i+int(L/.25))).transpose(Image.ROTATE_90).transpose(Image.FLIP_TOP_BOTTOM).resize((W,H),Image.LANCZOS); y=r*(2*H+24)+20; O.paste(q,(0,y)); O.paste(aerial(a),(0,y+H+2))
    for m in range(0,L+1,10): x=m/L*W; d.line((x,y-(5 if m%50 else 12),x,y),fill="yellow")
    for m in range(0,L+1,50): d.text((m/L*W+3,y-18),str(a+m),fill="yellow",font_size=14)
    for l in range(-15,16,5):
        for o in (0,H+2): yy=y+o+(l+16)/32*H; d.line((0,yy,8,yy),fill="cyan"); d.text((10,yy-7),str(-l),fill="cyan",font_size=11)
O.save(out)
