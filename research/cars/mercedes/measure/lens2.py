"""Compare two T-camera poses on the onboard stills. Features were read at 60 s; other frames are checked for movement of the car in the picture."""
exec(open('fitt4.py').read().split("\nfor st in")[0]); import cv2
HC=np.array([1606,0,744.]); S='/Users/osadavc/Documents/Projects/randoms/f1-explore/research/video/stills/q2026_antonelli_onboard/'
g=lambda n:cv2.cvtColor(cv2.imread(S+n+'.jpg'),cv2.COLOR_BGR2GRAY)
a=g('0060')
for n in('0019','0040','0100'):
    b=g(n); o=[]
    for (x0,y0,x1,y1) in((640,290,860,390),(330,440,440,540),(780,530,900,620)):
        t=a[y0:y1,x0:x1]; r=cv2.matchTemplate(b[y0-15:y1+15,x0-15:x1+15],t,cv2.TM_CCOEFF_NORMED); _,m,_,p=cv2.minMaxLoc(r); o.append((p[0]-15,p[1]-15,round(m,2)))
    print('frame',n,'shift px (dx,dy,score): halo, left tube, helmet',o)
def score(lbl,x,y,z,pitch,yaw,fov):
    f=360/np.tan(np.radians(fov/2)); c=start((1280,720),(x,y,z),(x-1000,y-1000*np.tan(np.radians(yaw)),z+1000*np.tan(np.radians(pitch))),f)
    e=[]
    for k,b in box.items():
        uv=c.proj(TP[k]); v=dict(l=uv[:,0].min(),r=uv[:,0].max(),t=uv[:,1].min()); e+=[v[s]-m for s,m in b.items()]
    for X,m,w in pts:
        uv=c.proj([X])[0]; e+=[uv[i]-m[i] for i in(0,1) if m[i] is not None and w[i]]
    print(lbl,'rms %.1f px'%np.sqrt(np.mean(np.square(e))),np.round(e))
score('mine    ',1866,93,1061,-17.4,0,50.1); score('mine+yaw',1866,93,1061,-17.4,1.5,50.1); score('mine-yaw',1866,93,1061,-17.4,-1.5,50.1); score('library ',1882,115,1075,-18,0,52)
