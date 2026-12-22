"""wire.py "[x,y,z]" half gamma out.jpg parts x0 x1 view... : cross sections of our parts over race photos, crop as in abview"""
import fnmatch; from abview import *
C.update({})
F.update(cota='big/134058.jpg')
c0=np.array(eval(sys.argv[1]),float); half=float(sys.argv[2]); g=float(sys.argv[3]); parts=sys.argv[5].split(','); xa,xb=float(sys.argv[6]),float(sys.argv[7]); out=[]
z=np.load('/Users/osadavc/Documents/Projects/randoms/f1-explore/blender/cars/audi/out/atlas.npz',allow_pickle=False); m=json.loads(str(z['meta'])); col=['#00ffff','#ff00ff','#ffff00','#ff8800','#40ff40','#ff5050']
for k in sys.argv[8:]:
    q=P(k,c0); e=max(np.abs(P(k,c0+d*half)-q).max() for d in np.eye(3)); im=Image.open(A+F[k]).convert('RGB'); b=[int(q[0]-e),int(q[1]-e),int(q[0]+e),int(q[1]+e)]; im=im.crop(b); s=900/im.width; im=im.resize((900,900),3).point(lambda v:int(255*(v/255)**g)); d=ImageDraw.Draw(im); cam=np.array(C[k]['pos'])
    for i,p in enumerate(m):
        n=next((n for n,h in enumerate(parts) if fnmatch.fnmatchcase(p['part'],h) or fnmatch.fnmatchcase(p['name'],h)),None)
        if n is None: continue
        G,N=z[f'P{i}'],z[f'N{i}']; vis=((cam-G)*N).sum(-1)>0; X=(P(k,G)-b[:2])*s; h,w=G.shape[:2]
        for ax in (0,1):
            for a in range(0,h if ax==0 else w,max(1,(h if ax==0 else w)//40)):
                L,K,Q=(X[a],vis[a],G[a]) if ax==0 else (X[:,a],vis[:,a],G[:,a])
                for j in range(len(L)-1):
                    if K[j] and K[j+1] and xa<=Q[j,0]<=xb and xa<=Q[j+1,0]<=xb: d.line([tuple(L[j]),tuple(L[j+1])],fill=col[n%6])
    d.text((400,880),k,fill=(255,0,0)); out.append(im)
W=min(2,len(out)); o=Image.new('RGB',(900*W,900*((len(out)+W-1)//W)))
for i,im in enumerate(out): o.paste(im,(900*(i%W),900*(i//W)))
o.save(sys.argv[4],quality=90)
