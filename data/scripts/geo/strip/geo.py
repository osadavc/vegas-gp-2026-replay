import json,math,numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
G="/Users/osadavc/Documents/Projects/randoms/f1-explore/data/geo/"
F=json.load(open(G+"frame.json")); M=json.load(open(G+"imagery/meta.json"))
R=6378137.0
def enu2merc(E):
    lon=E[:,0]/F["mPerDegLon"]+F["lon0"]; lat=E[:,1]/F["mPerDegLat"]+F["lat0"]
    return np.c_[np.radians(lon)*R, np.log(np.tan(np.pi/4+np.radians(lat)/2))*R]
def enu2px(E,k="naip"):
    m=M[k]; q=enu2merc(E); return np.c_[(q[:,0]-m["x0"])/m["res"]-.5,(m["y1"]-q[:,1])/m["res"]-.5]
def tf(p,q): s,a,tx,ty=p; ca,sa=np.cos(a),np.sin(a); return s*np.c_[q[:,0]*ca-q[:,1]*sa,q[:,0]*sa+q[:,1]*ca]+[tx,ty]
def inv(p,w): s,a,tx,ty=p; ca,sa=np.cos(a),np.sin(a); v=(w-[tx,ty])/s; return np.c_[v[:,0]*ca+v[:,1]*sa,-v[:,0]*sa+v[:,1]*ca]
