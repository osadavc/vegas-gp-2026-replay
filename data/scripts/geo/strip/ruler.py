import json,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d as gf
exec(open("geo.py").read())
T=json.load(open(G+"../../public/data/track.json")); X=np.c_[T["x"],T["z"]]; Nn=np.c_[T["leftX"],T["leftZ"]]; fr=(1,F["rotationRad"],F["tx"],F["ty"]); im=np.asarray(Image.open(G+"imagery/naip.jpg").convert("L")).astype(float); n=len(X); st=T["step"]
MO=np.asarray(Image.open("road_mosaic2.png").convert("L")).astype(float)
from scipy.ndimage import map_coordinates
def aer(a,b):
    s=np.arange(a,b,.5); dd=np.arange(-20,20,.1); j=(s/st)%n; i=j.astype(int); f=(j-i)[:,None]; P=X[i]*(1-f)+X[(i+1)%n]*f; Q=Nn[i]*(1-f)+Nn[(i+1)%n]*f
    p=(P[:,None]+Q[:,None]*dd[None,:,None]).reshape(-1,2); q=enu2px(inv(fr,np.c_[p[:,0],-p[:,1]])); return dd,map_coordinates(im,[q[:,1],q[:,0]],order=1).reshape(len(s),len(dd))
def align(R,win,maxs):   # straighten drift: shift each block to the running mean profile
    n=len(R)//win; B=np.array([np.median(R[k*win:(k+1)*win],0) for k in range(n)]); B=B-gf(B,12,axis=1); ref=B.mean(0)
    for _ in range(6):
        out=[]
        for b in B: sh=max(range(-maxs,maxs+1),key=lambda q:(np.roll(b,q)*ref).sum()); out.append(np.roll(b,sh))
        ref=np.mean(out,0)
    return ref
def peaks(x,p,k=8):
    q=[i for i in range(3,len(p)-3) if p[i]==p[i-3:i+4].max() and p[i]>.18*p.max()]; return [(round(float(x[i]),2),round(float(p[i]),1)) for i in q]
for nm,a,b in (("Koval",1160,1400),("Strip A",3640,3930),("Strip B",3960,4190),("Strip C",4640,4840),("Harmon",5560,5690),("Harmon2",5740,5920),("Sands",2320,2500)):
    d,A=aer(a,b); pa=align(A,20,8); i0=int((a+150)/.25); SM=MO[i0:int((b+150)/.25)]; lat=-(np.arange(640)*.05-16); pm=align(SM,40,20)
    print(nm,"aerial lines (left +):",peaks(d,pa)); print("      strip lines:",sorted(peaks(lat,pm)))
