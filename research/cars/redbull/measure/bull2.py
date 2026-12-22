"""Trace the engine-cover bull from the rectified photos (1 px = 1 mm, origin x=1950 z=1040) into vector paths. Writes bull_paths.json (design mm)."""
import numpy as np,json,sys,os; from PIL import Image,ImageDraw; from scipy import ndimage as N; from skimage import measure
D=os.path.dirname(os.path.abspath(__file__)); S=sys.argv[1]
a=np.asarray(Image.open(S+'/bull_a.png').convert('RGB'),float); b=np.asarray(Image.open(S+'/bull_b.png').convert('RGB'),float)
def cls(o):
    r,g,bl=o[...,0],o[...,1],o[...,2]
    return (r>110)&(g<0.52*r)&(bl<0.5*r), (np.minimum(np.minimum(r,g),bl)>105)&(bl>0.62*r)
ra,wa=cls(a); rb,wb=cls(b)
sx,sz=20,18   # photo b sits 20 mm rearward and 18 mm lower than photo a
def move(q): o=np.zeros_like(q); o[:-sz,:-sx]=q[sz:,sx:]; return o   # b(x+20,z-18) -> a(x,z)
rb,wb=move(rb),move(wb)
X,Z=np.meshgrid(np.arange(a.shape[1])+1950,1040-np.arange(a.shape[0]))
seam=X<2740; red=np.where(seam,ra,rb); wh=np.where(seam,wa,wb)
def poly(L):
    im=Image.new('L',(a.shape[1],a.shape[0])); ImageDraw.Draw(im).polygon([(x-1950,1040-z) for x,z in L],fill=1); return np.asarray(im)>0
keep=poly([(1975,1024),(2330,1024),(2560,957),(2765,892),(2775,870),(2790,850),(2835,835),(2850,800),(2905,792),(2985,715),(2975,690),(2780,700),(2700,700),(2600,740),(2480,770),(2470,700),(2360,672),(2240,690),(2235,730),(2100,745),(1990,770),(1965,810)])
red=red&keep; wh=wh&keep
fx=np.zeros_like(red)
for x0,z1,x1,z0 in [(2045,960,2160,938),(2195,912,2238,893),(2262,925,2340,880),(2050,842,2085,820),(2085,835,2165,775),(2660,820,2760,765),(2040,1005,2060,985)]: fx|=(X>=x0)&(X<=x1)&(Z<=z1)&(Z>=z0)
fx&=wh; wh=wh&~fx; red=red|fx       # reflections, not artwork
bull=N.binary_fill_holes(N.binary_opening(N.binary_closing(red|wh,iterations=3),iterations=2)); l,n=N.label(bull); bull=l==(1+np.argmax(N.sum(bull,l,range(1,n+1))))
red=N.binary_opening(N.binary_closing(red,iterations=1)&bull,iterations=1)
def paths(q,mn,sig=1.6,tol=0.7):
    f=N.gaussian_filter(np.pad(q,4).astype(float),sig); out=[]
    for c in measure.find_contours(f,0.5):
        c=c-4; A=0.5*abs(np.dot(c[:,0],np.roll(c[:,1],1))-np.dot(c[:,1],np.roll(c[:,0],1)))
        if A>=mn: c=measure.approximate_polygon(c,tol); out.append([[round(float(p[1])+1950,1),round(1040-float(p[0]),1)] for p in c])
    return out
o=dict(white=paths(bull,400),red=paths(red,120)); json.dump(o,open(D+'/bull_paths.json','w')); print(len(o['white']),[len(p) for p in o['red']])
Q=lambda L:[((x-1950)*2,(1040-z)*2) for x,z in L]
v=Image.new('RGB',(a.shape[1]*2,a.shape[0]*2),(20,30,110)); d=ImageDraw.Draw(v)
for p in o['white']: d.polygon(Q(p),fill=(245,245,245))
rm=np.zeros((v.height,v.width),bool)
for p in o['red']: t=Image.new('L',v.size); ImageDraw.Draw(t).polygon(Q(p),fill=1); rm^=np.asarray(t)>0
v=np.asarray(v).copy(); v[rm]=(225,30,45); Image.fromarray(v).crop((0,0,2200,800)).save(S+'/bull_trace.png')
