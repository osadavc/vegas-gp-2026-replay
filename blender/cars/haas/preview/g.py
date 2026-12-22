"""g.py [car=51] names... : fast local textured preview of out/haas_lod0.glb (after dump.mjs) against photos -> t/G<name>.jpg"""
import sys,json,numpy as np; from numba import njit,prange; from PIL import Image
import rrd
O='/Users/osadavc/Documents/Projects/randoms/f1-explore/blender/cars/haas/out/'
def load():
    a=np.fromfile('g.bin','f4').reshape(-1,3,8).astype(float); j=json.load(open('g.json')); m=np.array(j['mats']).reshape(-1,2); return a,m[:,0],m[:,1],j
A,MT,ND,J=load(); CA=json.load(open('/Users/osadavc/Documents/Projects/randoms/f1-explore/blender/cars/haas/cameras.json')); NM=[m['name'] for m in J['materials']]
s2l=np.where(np.arange(256)/255<=.04045,np.arange(256)/255/12.92,((np.arange(256)/255+.055)/1.055)**2.4)
@njit(cache=True)
def rast(P,Z,W,H):
    zb=np.full((H,W),1e12); ib=np.full((H,W),-1); lb=np.zeros((H,W,2),np.float32)
    for t in range(len(P)):
        ax,ay,bx,by,cx,cy=P[t,0,0],P[t,0,1],P[t,1,0],P[t,1,1],P[t,2,0],P[t,2,1]
        x0=max(int(min(ax,bx,cx)),0); x1=min(int(max(ax,bx,cx))+1,W-1); y0=max(int(min(ay,by,cy)),0); y1=min(int(max(ay,by,cy))+1,H-1)
        if x0>x1 or y0>y1: continue
        d=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
        if abs(d)<1e-9: continue
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                l=((by-cy)*(x-cx)+(cx-bx)*(y-cy))/d; m=((cy-ay)*(x-cx)+(ax-cx)*(y-cy))/d; n=1-l-m
                if l<-1e-4 or m<-1e-4 or n<-1e-4: continue
                z=1/(l/Z[t,0]+m/Z[t,1]+n/Z[t,2])
                if z<zb[y,x]: zb[y,x]=z; ib[y,x]=t; lb[y,x,0]=l*z/Z[t,0]; lb[y,x,1]=m*z/Z[t,1]
    return zb,ib,lb
def tex(f):
    im=Image.open(f).convert('RGB'); return s2l[np.asarray(im)]
_t={}
def view(pos,R,f,wh,box,w,car='51',off=(0,0),ss=2,k1=0,hide=(),bg=(.06,.06,.065),day=1.):
    if car not in _t: _t[car]=(tex(O+f'haas_{car}_livery.webp'),tex(O+f'haas_{car}_helmet.webp'))
    pos=np.array(pos,float); R=np.array(R,float); q=(A[:,:,:3].reshape(-1,3)-pos)@R.T; w2=w*ss; s=w2/(box[2]-box[0]); H=int((box[3]-box[1])*s); z=np.where(q[:,2]>5,q[:,2],np.nan); u,v=q[:,0]/z,q[:,1]/z
    if k1: r=1+k1*(u*u+v*v); u,v=u*r,v*r
    P=np.column_stack([wh[0]/2+f*u+off[0]-box[0],wh[1]/2+f*v+off[1]-box[1]])*s; P=P.reshape(-1,3,2); Z=q[:,2].reshape(-1,3); ok=np.isfinite(P).all((1,2))&(Z>5).all(1)
    for h in hide: ok&=ND!=J['names'].index(h)
    idx=np.where(ok)[0]; zb,ib,lb=rast(P[idx],Z[idx],w2,H); m=ib>=0; t=idx[ib[m]]; l=lb[m]; B=np.column_stack([l,1-l.sum(1)]); a=(A[t]*B[:,:,None]).sum(1); n=a[:,3:6]; n/=np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None]; V=pos-a[:,:3]; V/=np.linalg.norm(V,axis=1)[:,None]
    n=np.where((n*V).sum(1)[:,None]<0,-n,n); mt=MT[t]; base=np.array([x['c'][:3] for x in J['materials']]); base=np.where(base>=.7,.03,base); base[NM.index('M_Mirror')]=.7; c=base[mt]
    for nm,T in (('M_Livery',_t[car][0]),('M_Helmet',_t[car][1])):
        k=mt==NM.index(nm); h,wd=T.shape[:2]; c[k]=T[np.clip((a[k,7]%1*h).astype(int),0,h-1),np.clip((a[k,6]%1*wd).astype(int),0,wd-1)]
    if 'M_TCam' in NM: c[mt==NM.index('M_TCam')]=(.75,.7,.03) if car=='87' else (.012,.012,.013)
    L1=np.array([.2,.45,.87]); L1/=np.linalg.norm(L1); L2=np.array([-.6,-.5,.6]); L2/=np.linalg.norm(L2); r=2*(n*V).sum(1)[:,None]*n-V; F=.04+.96*(1-np.clip((n*V).sum(1),0,1))**5
    sky=lambda d: .25+.5*np.clip(d[:,2],0,1); E=.35+.35*(n[:,2]*.5+.5)+.55*np.clip(n@L1,0,1)+.3*np.clip(n@L2,0,1); sp=sky(r)*F+.5*np.clip(r@L1,0,1)**60+.4*np.clip(r@L2,0,1)**60
    o=np.zeros((H,w2,3)); o[:]=np.array(bg)**2.2; o[m]=(c*E[:,None]+sp[:,None]*.8)*day; o=o[:H//ss*ss].reshape(H//ss,ss,w,ss,3).mean((1,3)); o=np.where(o<=.0031308,o*12.92,1.055*np.clip(o,1e-9,None)**(1/2.4)-.055); return Image.fromarray((np.clip(o,0,1)*255).astype('u1'))
def fwd(yaw,pitch):
    y,p=np.radians(yaw),np.radians(pitch); f=np.array([-np.cos(p)*np.cos(y),-np.cos(p)*np.sin(y),np.sin(p)]); r=-np.cross(f,[0,0,1.]); r/=np.linalg.norm(r); return np.stack([r,-np.cross(f,r),f])
def tcam(w=1600,car='51',box=None,**k):
    c=[c for c in J['cams'] if c[0]=='cam_tcam'][0]; e=c[1]; p=k.pop('pos',(1700-e[14]*1000,e[12]*1000,e[13]*1000)); pi=k.pop('pitch',c[2]['pitchDeg']); fo=k.pop('fov',c[2]['fovDeg']); y=k.pop('yaw',0); W,H=1920,1080
    return view(p,fwd(y,pi),H/2/np.tan(np.radians(fo)/2),(W,H),box or (0,0,W,H),w,car,hide=('tcam_housing',),**k)
def free(eye,at,fov,w=1500,h=900,car='51',**k):
    e=np.array(eye,float); f=np.array(at,float)-e; f/=np.linalg.norm(f); r=-np.cross(f,[0,0,1.]); r/=np.linalg.norm(r); return view(e,np.stack([r,-np.cross(f,r),f]),h/2/np.tan(np.radians(fov)/2),(w,h),(0,0,w,h),w,car,**k)
if __name__=='__main__':
    for n in sys.argv[1:]:
        if n in rrd.D:
            k,car,ph,c,o,w=rrd.D[n]; q=CA[k]; b=view(q['pos'],q['R'],q['f'],q['wh'],c,w,str(car),o); p=Image.open(ph).convert('RGB').crop(c).resize(b.size,Image.LANCZOS)
        elif n=='tc': b=tcam(1500); p=Image.open(rrd.T['tc'][2]).convert('RGB').resize(b.size,Image.LANCZOS)
        W=Image.new('RGB',(b.width,2*b.height+6),'yellow'); W.paste(p,(0,0)); W.paste(b,(0,b.height+6)); W.save(f't/G{n}.jpg',quality=91)
