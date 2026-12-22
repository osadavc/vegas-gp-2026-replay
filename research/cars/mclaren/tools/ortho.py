# ortho.py view photo out [gamma mm x0,y0,x1,y1 parts] : unroll a solved photo onto the model's ortho livery view (as SEEN), grid labelled in svg units
from ray import *
import json, fnmatch
from PIL import Image, ImageDraw
ATLAS='/Users/osadavc/Documents/Projects/randoms/f1-explore/blender/cars/mclaren/out/atlas.npz'
def charts(): z=np.load(ATLAS); return [(m,z[f'P{i}'].astype('f4'),z[f'N{i}'].astype('f4')) for i,m in enumerate(json.loads(str(z['meta'])))]
def dens(P,n0,n1):
    a=np.linspace(0,P.shape[0]-1,n0);b=np.linspace(0,P.shape[1]-1,n1);i=np.minimum(a.astype(int),P.shape[0]-2);j=np.minimum(b.astype(int),P.shape[1]-2);f=(a-i)[:,None,None].astype('f4');g=(b-j)[None,:,None].astype('f4')
    return (P[np.ix_(i,j)]*(1-g)+P[np.ix_(i,j+1)]*g)*(1-f)+(P[np.ix_(i+1,j)]*(1-g)+P[np.ix_(i+1,j+1)]*g)*f
VIEW={'side_L':(-1300,-1200,5700,1200,(0,1),(2,-1),(1,1)),'side_R':(-4400,-1200,5700,1200,(0,-1),(2,-1),(1,-1)),'top':(-1300,-1000,5700,2000,(0,1),(1,1),(2,1)),'front':(-1000,-1200,2000,1200,(1,1),(2,-1),(0,-1)),'rear':(-1000,-1200,2000,1200,(1,-1),(2,-1),(0,1))}
def unroll(view,k,MM=2.,gam=1.5,parts='*',skip='cover'):
    x0,y0,W,H,U,Vv,Dd=VIEW[view]; w,h=int(W/MM),int(H/MM); Z=np.full(w*h,-1e9,'f4'); X=np.zeros((w*h,3),'f4')
    for m,Pg,Ng in charts():
        if not any(fnmatch.fnmatchcase(m['part'],q) for q in parts.split('+')) or m['part']==skip: continue
        su=np.linalg.norm(np.diff(Pg,axis=0),axis=-1).max(1).sum(); sv=np.linalg.norm(np.diff(Pg,axis=1),axis=-1).max(0).sum()
        q=dens(Pg,int(su/MM*1.6)+2,int(sv/MM*1.6)+2); nn=dens(Ng,q.shape[0],q.shape[1]).reshape(-1,3); q=q.reshape(-1,3)
        face=nn[:,Dd[0]]*Dd[1]>.05; q=q[face]
        i=((q[:,U[0]]*U[1]-x0)/MM).astype(int); j=((q[:,Vv[0]]*Vv[1]-y0)/MM).astype(int); ok=(i>=0)&(i<w)&(j>=0)&(j<h); i,j,q=i[ok],j[ok],q[ok]; d=q[:,Dd[0]]*Dd[1]; o=np.argsort(d,kind='stable'); f=(j*w+i)[o]
        t=np.full(w*h,-1); t[f]=o; s=t>=0; s[s]=d[t[s]]>Z[s]; Z[s]=d[t[s]]; X[s]=q[t[s]]
    m=Z>-1e8; uv=P(k,X[m]).astype('f4'); im=cv2.imread(ba.photos[k]['img']); out=np.zeros((w*h,3),'uint8'); g=np.vstack([cv2.remap(im,c[:,0][None],c[:,1][None],cv2.INTER_LINEAR)[0] for c in np.array_split(uv,max(1,len(uv)//30000))]); out[m]=((g/255.)**(1/gam)*255).astype('uint8')
    I=Image.fromarray(out.reshape(h,w,3)[...,::-1].copy()); D=ImageDraw.Draw(I)
    for t in range(int(np.ceil(x0/100)*100),x0+W,100): D.line([((t-x0)/MM,0),((t-x0)/MM,h)],fill=(0,150,150) if t%500 else (230,0,230)); D.text(((t-x0)/MM+2,1),str(t),fill='yellow')
    for t in range(int(np.ceil(y0/100)*100),y0+H,100): D.line([(0,(t-y0)/MM),(w,(t-y0)/MM)],fill=(0,150,150) if t%500 else (230,0,230))
    return I
def crop(I,view,mm,c):
    x0,y0=VIEW[view][:2]; J=I.crop([int((c[0]-x0)/mm),int((c[1]-y0)/mm),int((c[2]-x0)/mm),int((c[3]-y0)/mm)]); D=ImageDraw.Draw(J)
    for t in range(int(np.ceil(c[1]/100)*100),int(c[3]),100): D.text((2,(t-c[1])/mm+1),str(t),fill='yellow')
    for t in range(int(np.ceil(c[0]/100)*100),int(c[2]),100): D.text(((t-c[0])/mm+2,1),str(t),fill='yellow')
    return J
if __name__=='__main__':
    v,k,out=A[:3]; g=float(A[3]) if len(A)>3 else 1.5; mm=float(A[4]) if len(A)>4 else 2.; I=unroll(v,k,mm,g,A[6] if len(A)>6 else '*')
    if len(A)>5: I=crop(I,v,mm,[float(t) for t in A[5].split(',')])
    I.save(out,quality=90); print(v,k,I.size)
