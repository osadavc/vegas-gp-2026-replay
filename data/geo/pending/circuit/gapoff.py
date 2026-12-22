"""gapoff.py track.json: every car, 10 Hz, on track: distance of the car's side (half width .95 m) to the walls of the given track file; new_walls.json lines too."""
import sys, json, numpy as np; from scipy.spatial import cKDTree
R="/Users/osadavc/Documents/Projects/randoms/f1-explore/"; T=json.load(open(sys.argv[1])); r=json.load(open(R+"public/data/race.json")); Ch={c['name']:c for c in r['channels']}; b=open(R+"public/data/telemetry.bin","rb").read()
C=np.c_[T['x'],T['z']]; NL=np.c_[T['leftX'],T['leftZ']]; tree=cKDTree(C); st,n=T['step'],T['count']; wl,wr=np.array(T['wallLeft']),np.array(T['wallRight']); W=json.load(open(R+'blender/env/circuit/build/new_walls.json')); tot=bad=0; res=[]; near={k:9. for k in W}
wp={k:cKDTree(np.concatenate([np.linspace(p,q,max(2,int(np.hypot(*(np.array(q)-p))/.1))) for p,q in zip(v[:-1],v[1:])])) for k,v in ((k,np.array(v)) for k,v in W.items())}
PT=cKDTree(np.c_[T['pit']['x'],T['pit']['z']])
for i,d in enumerate(r['drivers']):
    ch=lambda nm:(lambda c: np.frombuffer(b,{'f32':'<f4','i16':'<i2','u8':'u1','i8':'i1','u16':'<u2'}[c['type']],c['count'],c['offset']+c['stride']*i)*c['scale'])(Ch[nm]); x,z=ch('x'),ch('z'); t=r['tStart']+np.arange(len(x))/10; ok=np.isfinite(x)&(np.hypot(np.gradient(x),np.gradient(z))>.15)&(t<5000); p=np.c_[x,z][ok]; tt=t[ok]
    dd,j=tree.query(p); lat=((p-C[j])*NL[j]).sum(1); pit=(PT.query(p)[0]<3.5)&(lat>4); m=(np.abs(lat)<14)&~pit; g=np.where(lat>0,wl[j]-lat,wr[j]+lat)-.95; g=np.where(m,g,9); tot+=m.sum(); q=g<0; bad+=q.sum(); k=int(g.argmin()); res.append((round(float(g[k]),2),d['code'],round(float(j[k]*st),1),round(float(tt[k]),1)))
    for k_,v in wp.items(): e=v.query(p)[0].min()-.95; near[k_]=min(near[k_],round(float(e),2))
print('samples',tot,'inside a wall',bad); print('smallest',sorted(res)[:6]); print('other walls',near)
