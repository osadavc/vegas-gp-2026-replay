src=open('/private/tmp/claude-501/s/322996098258/scratchpad/circuit/ba17.py').read(); i=src.index("r=least_squares(res"); exec(src[:i])
import math; from PIL import ImageDraw
q=np.load(OUT+'ba17.npz'); x=q['x']; cx=x[n:n+nf]; cs_=x[n+nf:n+2*nf]; h=x[n+2*nf:n+3*nf]; dv=np.radians(x[-1]); c=CamP(cs_,cx)
px=14; sg=np.arange(6104,6196,1/px); dg=np.arange(4,-17,-1/px); SS_,DD=np.meshgrid(sg,dg); B=P(sg,0.)[:,[0,2]]; Nn=left(sg)[:,[0,2]]; W=B[None]+Nn[None]*dg[:,None,None]
M=np.zeros(SS_.shape+(3,)); wt=np.full(SS_.shape,1e9)
for i,k in enumerate(K):
    im=np.asarray(Image.open(R+f'research/video/frames/circuit/a10/{k:04d}.jpg').convert('RGB')).astype(float); f=np.array([np.sin(h[i]),np.cos(h[i])]); rt=np.array([-np.cos(h[i]),np.sin(h[i])]); v=W-c[i]; z=v@f; X=v@rt-z*np.tan(dv); zz_=np.where(z>3,z,99.)
    u=VX+F*X/zz_; r=Y0+F*HC/zz_; ok=(z>4.4)&(z<24)&(u>4)&(u<1915)&(r<466)&~((abs(X)<1.6)&(z<5.2)); g=np.abs(z-7.5)+.4*np.abs(X); b=ok&(g<wt); M[b]=im[np.clip(r[b].round().astype(int),0,469),np.clip(u[b].round().astype(int),0,1919)]; wt[b]=g[b]
M=255*np.clip(M/255*1.35,0,1)**.7; I=Image.fromarray(M.astype(np.uint8)); I.save(OUT+'mos17_plain.png'); d=ImageDraw.Draw(I)
PG=json.load(open(R+'data/geo/pending/race/grid_t17.json'))['grid']
def T(p): j=((B-p)**2).sum(1).argmin(); return ((sg[j]-6104)*px,(4-float((p-B[j])@Nn[j]))*px)
for g in PG[13:]:
    f=np.array([math.sin(g['yaw']),math.cos(g['yaw'])]); l=np.array([f[1],-f[0]]); o=np.array([g['x'],g['z']]); fr=o+f*3.05; d.line([T(o+f*3.05+l*1.2),T(o+f*3.05-l*1.2)],fill=(255,0,255),width=2); d.text(T(o),str(g['position']),fill=(255,255,0))
for s in range(6110,6196,10): d.line([(s-6104)*px,0,(s-6104)*px,8],fill=(0,255,255)); d.text(((s-6104)*px+2,0),str(s),fill=(0,255,255))
A=json.load(open(R+'data/geo/pending/track_t17.json')); g0=np.arange(A['count'])*A['step']
for key,sg_ in (('widthLeft',1),('widthRight',-1)): d.line([((s-6104)*px,(4-sg_*float(np.interp(s,g0,A[key])))*px) for s in range(6104,6194)],fill=(0,255,0),width=1)
I.save(OUT+'mos17.png'); print(I.size)
