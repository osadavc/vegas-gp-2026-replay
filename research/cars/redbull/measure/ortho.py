"""Rectify photos to orthographic side views (1 px = 2 mm) using a smooth y(x,z) depth model made of the triangulated points."""
from meas import *; from scipy.interpolate import RBFInterpolator; from scipy.ndimage import map_coordinates; from PIL import Image,ImageDraw
import os; OUT=os.environ.get('OUT','.')
m=M(); m.c['rear34L']=json.load(open(D+'/rear34L_camera.json')); m.c['baku']=json.load(open(D+'/baku_camera.json'))
L=json.load(open(D+'/left_points.json')); skip={'tail_end','panel_tip','panel_b'}
pts=[v[:3] for k,v in L.items() if k not in skip]
R=[(2114,687,268),(2088,689,272),(2151,674,407),(1958,709,310),(1900,716,473),(1774,718,360),(1665,721,536),(1654,719,540),(1609,721,406),(1478,716,447),(1361,660,598),(2354,634,278),(2415,625,145),(2231,639,141),(2168,647,166),(2002,658,166),(1742,367,711),(1736,394,660),(2203,413,547),(2207,437,372),(2526,365,532)]
sp=[(1760,20,1012),(2043,15,1020),(2249,12,1018),(2462,8,1000),(2639,5,950),(2877,5,860),(3034,5,790),(3205,5,700),(3330,10,600)]
ch=[(900,270,640),(900,290,560),(900,295,400),(600,250,650),(600,265,560),(600,270,400),(300,215,640),(300,235,560),(300,240,350),(0,170,600),(0,190,480),(0,195,330),(-300,130,530),(-300,140,400),(-600,120,450),(-600,125,330),(-900,115,330),(-900,115,230),(-1150,90,240),(1100,330,690),(1450,330,770),(1900,135,900),(2000,120,960),(1780,120,960),(2900,130,640),(3100,90,600),(3100,60,680),(2900,70,760),(2900,200,520),(2700,330,420),(2700,60,900)]
A=np.array(pts+R+sp+ch,float); W=np.ones(len(A))
rb=RBFInterpolator(A[:,[0,2]]/100,A[:,1],kernel='thin_plate_spline',smoothing=3)
def Y(x,z): return rb(np.stack([np.ravel(x),np.ravel(z)],1)/100).reshape(np.shape(x))
def ortho(photo,file,side,x0,x1,z0=60,z1=1130,s=2.0,flip=False,yo=None):
    im=np.asarray(Image.open(D+'/../photos/'+file).convert('RGB'),float)
    if photo=='baku': im=im[:683,:1024]
    xs=np.arange(x0,x1,s); zs=np.arange(z1,z0,-s); X,Z=np.meshgrid(xs,zs); y=Y(X,Z) if yo is None else np.full_like(X,yo); y=np.maximum(y,0)*side
    q=m.proj(photo,np.stack([X.ravel(),y.ravel(),Z.ravel()],1))
    o=np.stack([map_coordinates(im[:,:,c],[q[:,1],q[:,0]],order=1,cval=0).reshape(X.shape) for c in range(3)],-1)
    return o.clip(0,255).astype(np.uint8),(x0,z1,s)
def grid(o,meta,step=100,gamma=1.6):
    x0,z1,s=meta; a=Image.fromarray(((o/255.)**(1/gamma)*255).astype(np.uint8)); d=ImageDraw.Draw(a)
    for x in range(int(np.ceil(x0/step))*step,int(x0+a.width*s),step): d.line([((x-x0)/s,0),((x-x0)/s,a.height)],fill=(0,170,170),width=1); d.text(((x-x0)/s+2,1),str(x),fill=(255,255,0))
    for z in range(int(z1//step)*step,int(z1-a.height*s),-step): d.line([(0,(z1-z)/s),(a.width,(z1-z)/s)],fill=(0,170,170),width=1); d.text((1,(z1-z)/s+1),str(z),fill=(255,255,0))
    return a
if __name__=='__main__':
    for n,a in dict(L_side=('side','side_left_vegas_thu.webp',1,300,3500),L_rear=('rear34L','rear34_left_vegas_quali_hadjar.webp',1,900,3500),R_baku=('baku','sidepod_side_baku_vs_spain.jpg',-1,540,2620)).items():
        o,me=ortho(*a); Image.fromarray(o).save(f'{OUT}/ortho_{n}.png'); grid(o,me).save(f'{OUT}/ortho_{n}_grid.jpg',quality=92); print(n,o.shape)
