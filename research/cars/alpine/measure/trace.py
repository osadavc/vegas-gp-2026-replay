"""trace.py photo_dir preview.jpg : vector outlines of sponsor marks traced from photos -> glyphs.json (unit box: x 0..1 right, y 0..1 down, evenodd) + aspect.
Each source is sheared so that baseline and stems are square (affine), upsampled, thresholded and contoured."""
import sys,os,json,numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter,label,maximum_filter,binary_closing,binary_opening
from skimage.measure import find_contours,approximate_polygon
H=os.path.dirname(os.path.abspath(__file__)); D=sys.argv[1]
# name: file, origin px (top-left), u axis (dx,dy per px right), v axis (per px down), width px, height px, threshold, sx, sy (true size per px), min area
SRC={
 'eni_dog':('dl/msw2.jpg',(594,640),(1,-.233),(.245,1),200,118,.33,2.24,1.6,14),
 'msc':('dl/gp1.jpg',(1618,756),(1,.365),(-.48,1),160,72,-.70,1.32,1.32,40),
 'adobe':('dl/gp1.jpg',(724,622),(1,.279),(-.25,1),196,92,.26,1.0,1.0,14),
}
out={}; sheets=[]
for n,(f,o,u,v,w,h,th,sx,sy,amin) in SRC.items():
    im=np.asarray(Image.open(os.path.join(D,f)).convert('RGB'),float)/255; K=8
    gx,gy=np.meshgrid(np.arange(w*K)/K,np.arange(h*K)/K); X=o[0]+gx*u[0]+gy*v[0]; Y=o[1]+gx*u[1]+gy*v[1]
    a=np.stack([map_coordinates(im[...,k],[Y,X],order=3,mode='nearest') for k in range(3)],-1).clip(0,1); L=gaussian_filter(a@np.array([.35,.45,.2]),2.0)
    if th<0:                                              # threshold relative to the local background
        s=L[::4,::4]; bg=gaussian_filter(maximum_filter(s,61),20); bg=np.kron(bg,np.ones((4,4)))[:L.shape[0],:L.shape[1]]; m=L<-th*bg
    else: m=L<th
    if n=='msc': m=binary_opening(m,np.ones((13,13)))
    if n=='eni_dog':                                      # a light reflection crosses the mark: bridge it vertically, only along that line
        yy,xx=np.mgrid[0:h*K,0:w*K]/K; band=abs(yy-(77-.125*(xx-25)))<5; c=binary_closing(m,np.ones((27,1))); m=np.where(band&(xx>46),c,m); e=lambda rx,ry:abs((xx-25.8)/rx)**2.35+abs((yy-57.2)/ry)**2.35<1; m=np.where((xx<46)&(yy>66),e(19.8,24.2)&~e(11.2,17.7)&~((xx>34)&(yy<70+(xx-34)*-.2)),m)
    lab,k=label(m); sz=np.bincount(lab.ravel())
    for i in range(1,k+1):
        ys,xs=np.where(lab==i)
        if sz[i]<amin*K*K/4 or xs.min()==0 or ys.min()==0 or xs.max()==w*K-1 or ys.max()==h*K-1: m[lab==i]=False
    lab,k=label(~m); sz=np.bincount(lab.ravel())
    for i in range(1,k+1):
        if sz[i]<amin*K*K/10: m[lab==i]=True
    sheets.append((a,m))
    if not m.any(): print(n,'EMPTY'); continue
    P=[approximate_polygon(c[:,::-1]/K,.10) for c in find_contours(np.pad(gaussian_filter(m.astype(float),2.2),1),.5)]
    P=[p for p in P if len(p)>4]; q=np.concatenate(P); lo,hi=q.min(0),q.max(0)
    out[n]=dict(aspect=round(float((hi[0]-lo[0])*sx/((hi[1]-lo[1])*sy)),3),source=f,paths=[np.round((p-lo)/(hi-lo),4).tolist() for p in P])
    print(n,'aspect',out[n]['aspect'],'paths',len(P),'points',sum(len(p) for p in P),'box px',lo.round(1),hi.round(1))
json.dump(out,open(os.path.join(H,'glyphs.json'),'w'))
W=1500; ims=[]
for a,m in sheets:
    r=np.concatenate([a,np.repeat(1-m[...,None].astype(float),3,-1)],1); i=Image.fromarray((r*255).astype('uint8')); ims.append(i.resize((W,int(i.height*W/i.width))))
S=Image.new('RGB',(W,sum(i.height for i in ims))); y=0
for i in ims: S.paste(i,(0,y)); y+=i.height
S.save(sys.argv[2],quality=88)
