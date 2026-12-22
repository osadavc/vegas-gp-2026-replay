"""ras.py key photo x0,y0,x1,y1 outw out [mode]: shaded render of soup.npz through a solved camera, stacked: photo / model / blend"""
import sys,json,numpy as np,colorsys; from numba import njit; from PIL import Image
C=json.load(open('/Users/osadavc/Documents/Projects/randoms/f1-explore/blender/cars/haas/cameras.json'))
@njit(cache=True)
def rast(P,Z,I,W,H):
    zb=np.full((H,W),1e12); ib=np.full((H,W),-1)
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
                if z<zb[y,x]: zb[y,x]=z; ib[y,x]=I[t]
    return zb,ib
def col(n):
    if n.startswith(('halo_fair',)): return (1,.93,.8)
    if n=='halo_in': return (.2,.2,.22)
    if n.startswith(('halo','body','chassis','fin','board_panel','rw_tip')): return (.95,.95,.97)
    if n.startswith(('headrest','pedestal','cockpit','tub','mirror')): return (.35,.36,.42)
    if n.startswith('airbox'): return (.9,.2,.2)
    if n.startswith('tcam'): return (.8,.8,.2)
    if n.startswith('helmet') or 'helmet' in n: return (.6,.8,.95)
    return (.45,.5,.5)
def render(k,box,w,V,N,off=(0,0)):
    c=C[k]; R=np.array(c['R']); wd,ht=c['wh']; q=(V.reshape(-1,3)-np.array(c['pos']))@R.T; s=w/(box[2]-box[0]); H=int((box[3]-box[1])*s); u=np.column_stack([wd/2+c['f']*q[:,0]/q[:,2]+off[0]-box[0],ht/2+c['f']*q[:,1]/q[:,2]+off[1]-box[1]])*s; P=u.reshape(-1,3,2); Z=q[:,2].reshape(-1,3)
    ok=(Z>10).all(1); g=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]); g/=np.maximum(np.linalg.norm(g,axis=1),1e-9)[:,None]; view=(V.mean(1)-np.array(c['pos'])); view/=np.linalg.norm(view,axis=1)[:,None]; sg=-np.sign((g*view).sum(1)); g*=sg[:,None]
    un={n:col(n) for n in set(N)}; CL=np.array([un[n] for n in N]); L=np.array([.25,.35,.9]); L/=np.linalg.norm(L); sh=.35+.65*np.clip(g@L,0,1); sh=sh*.75+.25*np.clip(-(g*view).sum(1),0,1); CC=np.clip(CL*sh[:,None]*255,0,255)
    idx=np.where(ok)[0]; zb,ib=rast(P[idx],Z[idx],idx.astype(np.int64),w,H); im=np.full((H,w,3),40,np.uint8); m=ib>=0; im[m]=CC[ib[m]]; return Image.fromarray(im)
if __name__=='__main__':
    k,ph,b,w,o=sys.argv[1:6]; b=[float(v) for v in b.split(',')]; w=int(w); d=np.load('soup.npz'); off=tuple(float(v) for v in sys.argv[6].split(',')) if len(sys.argv)>6 else (0,0)
    M=render(k,b,w,d['V'],d['N'],off); A=Image.open(ph).convert('RGB').crop(tuple(map(round,b))).resize(M.size,Image.LANCZOS)
    mode=sys.argv[7] if len(sys.argv)>7 else 'v'
    if mode=='h': S=Image.new('RGB',(2*w+6,M.height)); S.paste(A,(0,0)); S.paste(M,(w+6,0))
    else: S=Image.new('RGB',(w,3*M.height+12)); S.paste(A,(0,0)); S.paste(M,(0,M.height+6)); S.paste(Image.blend(A,M,.5),(0,2*M.height+12))
    S.save(o,quality=90)
