import numpy as np
from scipy.ndimage import label,find_objects,gaussian_filter,median_filter,gaussian_filter1d as gf
src=open("ruler.py").read().split("def align")[0]; exec(src)
def cars(a,b):
    s=np.arange(a,b,.25); dd=np.arange(-12,14,.1); j=(s/st)%n; i=j.astype(int); f_=(j-i)[:,None]; P=X[i]*(1-f_)+X[(i+1)%n]*f_; Q=Nn[i]*(1-f_)+Nn[(i+1)%n]*f_
    p=(P[:,None]+Q[:,None]*dd[None,:,None]).reshape(-1,2); q=enu2px(inv(fr,np.c_[p[:,0],-p[:,1]])); g=map_coordinates(im,[q[:,1],q[:,0]],order=1).reshape(len(s),len(dd))
    m=g>np.median(g)+45; L,k=label(m); o=[]
    for r,sl in enumerate(find_objects(L),1):
        ls=(sl[0].stop-sl[0].start)*.25; w=(sl[1].stop-sl[1].start)*.1
        if 2.2<ls<7.5 and 1.2<w<3.2: y,x=np.where(L[sl]==r); o.append((s[sl[0]][y].mean(),dd[sl[1]][x].mean()))
    return np.array(o)
def pitch_pairs(c,win=60):   # lateral gaps between cars close to each other along the road
    g=[]
    for i in range(len(c)):
        for j in range(i): 
            if abs(c[i,0]-c[j,0])<win: g.append(abs(c[i,1]-c[j,1]))
    return np.array(g)
def comb(g):
    ps=np.arange(2.9,4.0,.01); sc=[np.mean(np.cos(2*np.pi*g[(g>1.5)&(g<11)]/p)) for p in ps]; return ps[int(np.argmax(sc))],max(sc)
def lines(a,b):   # painted lines in the strip, block by block; pairwise gaps
    g=[]
    for s0 in np.arange(a,b,8):
        R=MO[int((s0+150)/.25):int((s0+8+150)/.25)]; p=np.percentile(R,85,axis=0); p=p-median_filter(p,25); lat=np.arange(640)*.05-16; ok=abs(lat)<8; k=[i for i in range(3,637) if ok[i] and p[i]==p[i-6 if i>5 else 0:i+7].max() and p[i]>9]
        g+= [abs(lat[i]-lat[j]) for i in k for j in k if j<i]
    return np.array(g)
rng=np.random.default_rng(1)
G1=[];G2=[]
for nm,a,b in (("Koval",1130,1440),("Strip S",3560,3900),("Strip M",3960,4220),("Strip N",4260,4900),("Harmon",5420,5980)):
    c=cars(a,b); g=pitch_pairs(c); l=lines(a,b); G1.append(g); G2.append(l); print(nm,len(c),"cars; aerial pitch %.2f (score %.2f)"%comb(g) if len(g)>5 else "few cars"," strip pitch %.2f (score %.2f) n=%d"%(*comb(l),len(l)))
a=np.concatenate(G1); b=np.concatenate(G2); ba=[comb(rng.choice(a,len(a)))[0] for _ in range(200)]; bb=[comb(rng.choice(b,len(b)))[0] for _ in range(200)]
print("all: aerial %.3f +- %.3f, strip %.3f +- %.3f, ratio %.3f"%(comb(a)[0],np.std(ba),comb(b)[0],np.std(bb),comb(a)[0]/comb(b)[0]))
# ruler (a): pit straight; the white edge line R and the wall/line L in the strip, 60..190 m
MC=np.asarray(Image.open("road_mosaic2.png")).astype(float); lat=np.arange(640)*.05-16
for s0 in range(40,200,20):
    p=np.median(MC[int((s0+150)/.25):int((s0+170)/.25)],0); v=p.mean(1); q=v-median_filter(v,31); e=np.abs(np.gradient(gf(p,2,axis=0),axis=0)).sum(1); pk=[round(float(lat[i]),2) for i in range(8,632) if q[i]==q[i-8:i+9].max() and q[i]>7]; ek=[round(float(lat[i]),2) for i in range(10,630) if e[i]==e[i-10:i+11].max() and e[i]>2.2]
    print(s0,"lines",pk,"edges",ek)
