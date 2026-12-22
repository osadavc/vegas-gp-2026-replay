src=open('/private/tmp/claude-501/s/322996098258/scratchpad/circuit/ba17.py').read(); i=src.index("r=least_squares(res"); exec(src[:i])
q=np.load(OUT+'ba17.npz'); x=q['x']; cx=x[n:n+nf]; cs_=x[n+nf:n+2*nf]; h=x[n+2*nf:n+3*nf]; dv=np.radians(x[-1]); c=CamP(cs_,cx)
def ray(k,u,v): i=K.index(k); t=(u-VX)/F; f=np.array([np.sin(h[i]),np.cos(h[i])]); rt=np.array([-np.cos(h[i]),np.sin(h[i])]); d=f+rt*(t+np.tan(dv)); return c[i],d
def tri(ob):
    A=np.zeros((2,2)); b=np.zeros(2)
    for k,u,_ in ob: o,d=ray(k,u,0); d=d/np.hypot(*d); M=np.eye(2)-np.outer(d,d); A+=M; b+=M@o
    p=np.linalg.solve(A,b); e=[]; H=[]
    for k,u,v in ob: o,d=ray(k,u,0); z=(p-o)@d/(d@d); j=K.index(k); fz=np.array([np.sin(h[j]),np.cos(h[j])])@(p-o); g=(p-o)-d*z; e.append(round(float(np.hypot(*g)*F/fz),1)); H.append(round(HC-(v-Y0)*fz/F,2))
    j=((CC-p)**2).sum(1).argmin(); return p.round(1),'s,d',round(float(SS[j]),1),round(float((p-CC[j])@left(np.array([SS[j]]))[0][[0,2]]),1),'px err',e,'height',H
print('K',K); OB=json.load(open(OUT+'tri17.json')) if __import__('os').path.exists(OUT+'tri17.json') else {}
for nm,o in OB.items(): print(nm,tri(o))
