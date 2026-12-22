"""unroll.py out.jpg cam view parts x0,x1,y0,y1 px_per_mm [grid] [gamma] : photo projected on the built surface, seen in an SVG view (svg axes, mm).
view: side_L side_R top front rear ; parts: comma list of globs from out/atlas.npz ; the grid is labelled in svg units."""
import sys,os,json,fnmatch,numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import map_coordinates
from cam import get,H
V={'side_L':((0,1),(2,-1),(1,1)),'side_R':((0,-1),(2,-1),(1,-1)),'top':((0,1),(1,1),(2,1)),'front':((1,1),(2,-1),(0,-1)),'rear':((1,-1),(2,-1),(0,1))}
def depth(view,parts,box,k):
    z=np.load(os.path.join(H,'..','..','..','..','blender','cars','alpine','out','atlas.npz'),allow_pickle=True); meta=json.loads(str(z['meta'])); (a,sa),(b,sb),(c,sc)=V[view]; x0,x1,y0,y1=box; W,Hh=int((x1-x0)*k),int((y1-y0)*k); D=np.full((Hh,W),-1e9); F=np.zeros((Hh,W,3))
    for i,m in enumerate(meta):
        if not any(fnmatch.fnmatchcase(m['part'],g) or fnmatch.fnmatchcase(m['name'],g) for g in parts) or m['node']=='wheel': continue
        P=z[f'P{i}'].astype(float); n=[int(np.clip(np.percentile(np.linalg.norm(np.diff(P,axis=q),axis=-1),97)*k*1.5,1,24)) for q in (0,1)]
        g=np.meshgrid(np.linspace(0,P.shape[0]-1,(P.shape[0]-1)*n[0]+1),np.linspace(0,P.shape[1]-1,(P.shape[1]-1)*n[1]+1),indexing='ij'); Q=np.stack([map_coordinates(P[...,j],g,order=1) for j in range(3)],-1).reshape(-1,3)
        X=((Q[:,a]*sa-x0)*k).astype(int); Y=((Q[:,b]*sb-y0)*k).astype(int); d=Q[:,c]*sc; ok=(X>=0)&(Y>=0)&(X<W)&(Y<Hh); X,Y,d,Q=X[ok],Y[ok],d[ok],Q[ok]; o=np.argsort(d); X,Y,d,Q=X[o],Y[o],d[o],Q[o]; up=d>=D[Y,X]; D[Y[up],X[up]]=d[up]; F[Y[up],X[up]]=Q[up]
    return D,F
if __name__=='__main__':
    out,cn,view,parts=sys.argv[1:5]; box=[float(v) for v in sys.argv[5].split(',')]; k=float(sys.argv[6]); g=int(sys.argv[7]) if len(sys.argv)>7 else 100; gm=float(sys.argv[8]) if len(sys.argv)>8 else 1
    cam=get(cn); im=np.asarray(Image.open(os.path.join(H,'..','photos',json.load(open(os.path.join(H,'cams.json')))[cn]['file'])).convert('RGB'),float); D,F=depth(view,parts.split(','),box,k); ok=D>-1e8; q=cam.proj(F.reshape(-1,3)).reshape(F.shape[0],F.shape[1],2)
    I=np.stack([map_coordinates(im[...,j],[q[...,1],q[...,0]],order=1,mode='constant',cval=128) for j in range(3)],-1); I=np.where(ok[...,None],255*(np.clip(I,0,255)/255)**gm,235).astype('uint8'); I=Image.fromarray(I); T=ImageDraw.Draw(I)
    for u in range(int(np.ceil(box[0]/g))*g,int(box[1])+1,g): x=(u-box[0])*k; T.line([(x,0),(x,I.height)],fill=(255,255,255)); T.text((x+2,1),str(u),fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0))
    for u in range(int(np.ceil(box[2]/g))*g,int(box[3])+1,g): y=(u-box[2])*k; T.line([(0,y),(I.width,y)],fill=(255,255,255)); T.text((2,y+1),str(u),fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0))
    I.save(out,quality=90); print(out,I.size)
