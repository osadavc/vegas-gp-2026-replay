import numpy as np, json, cv2
from scipy.optimize import least_squares
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
WB=3250.
import sys
WBP=float(sys.argv[1]) if len(sys.argv)>1 else 200.
# globals: Yrf,Yrr (ring outer plane), Rf,Rr ring radius
G0=np.array([930.,938.,208.,204.,3250.])
photos={
'S1':dict(img='hi/d715f8e1.jpg',scale=.474,s=-1,ringF=(2788,2991,1936,2134),ringR=(1182,1378,1924,2112),tyX=(3062,1108.5),
   pts=dict(finT=(1395,1744),haloPin=(2563,1849))),
'S2':dict(img='hi/d8bd706c.jpg',scale=.318,s=-1,ringF=(1319.5,1458,723,855),ringR=(243,374,627,757),
   pts=dict(noseTip=(1822,886),finT=(389,544),haloPin=(1187,676),rwTR_R=(85,492),fwET_R=(1543,807),fwFR_R=(1503,892))),
'S3':dict(img='dl/lv_side.jpg',scale=.44,s=1,ringF=(2168,2350,2851,3065),ringR=(3625,3826,2843,3079),
   pts=dict(finT=(3921,2687),rwTR_L=(4210,2621),rwTR_R=(4529,2669),rl=(4340,2966),fbT_L=(2543,2890))),
'S4':dict(img='dl/qa_side.jpg',scale=.1825,s=-1,ringF=(1257.5,1338,907,985.5),ringR=(639,717,901,977.5),tyX=(1367.5,614),
   pts=dict(noseTip=(1540,976),fwET_R=(1387,947),finT=(721,840),haloPin=(1175,882))),
'T1':dict(img='dl/ad_top81b.jpg',scale=.25,s=-1,ringF=(1109.6,1218,624.3,681),ringR=(227.7,335.4,603.8,660.8),
   pts=dict(noseTip=(1476.5,468),finT=(329,345),rwTR_R=(74,463.5),rwTR_L=(92,204),haloPin=(984,389.6),fwET_R=(1285.7,598),fwFR_R=(1253,681),mirO_R=(888,542),mirO_L=(873.5,231),fbF_R=(980,668))),
'T2':dict(img='dl/lv_Race_Report_-_2.jpg',scale=.31,s=-1,ringF=(2414,2554,1191,1274),ringR=(1472,1607,1134,1213),
   pts=dict(noseTip=(3009,990),finT=(1605,798),rwTR_R=(1267.6,950),rwTR_L=(1420,603),haloPin=(2350,874),fwET_R=(2655,1163),fwFR_R=(2646,1278),mirO_R=(2141,1071),mirO_L=(2320,648),fbF_R=(2346,1259))),
'F1':dict(img='dl/lv_front81.jpg',scale=1.55,s=0,tyF=dict(R=(1205,2296),L=(1197,2303)),
   pts=dict(rwTR_R=(1237,738),rwTR_L=(2970,720),mirO_R=(1180,1150),mirO_L=(3289,1120),tc_R=(1998,532),tc_L=(2385,532),fwO_R=(903,2244),fwO_L=(3791,2162),fwET_R=(1229,1832),fwET_L=(3405,1809))),
'V7':dict(img='dl/lv_Race_Report_-_7.jpg',scale=3.05,s=0,tyF=dict(R=(2935,4933),L=(2940,4928)),
   pts=dict(fwO_R=(1290,4650),fwO_L=(6816,4650),tc_R=(3872,1935),tc_L=(4488,1935),mirO_R=(2402,2850),mirO_L=(5880,2850),fwET_R=(2082,3870),fwET_L=(6048,3870),haloPin=(4148,2952))),
}
P0=dict(noseTip=(-1200,0,200),finT=(3100,0,850),haloPin=(890,0,700),rwTR=(3250+700,574,930),fwET=(-480,620,370),fwFR=(-430,898,80),mirO=(1150,679,735),fbF=(660,850,130),fbT=(660,800,480),rl=(4000,0,355),tc=(1900,130,1060),fwO=(-900,898,90))
names=list(P0); mid={'noseTip','finT','haloPin','rl'}
for p in photos.values():
    p['size']=Image.open(p['img']).size
def circ(x,y,z,r,n=72):
    a=np.linspace(0,2*np.pi,n,endpoint=False); return np.c_[x+r*np.cos(a),np.full(n,y),z+r*np.sin(a)]
def proj(c,X,size):
    # c: logf, rvec(3), dir offsets tx,ty (px at center), log dist
    f=np.exp(c[0]); R=cv2.Rodrigues(c[1:4])[0]; Xc=((np.asarray(X,float)-np.array([1400.,0,400]))[:,[1,0,2]])@R.T
    d=np.exp(c[6]); Z=Xc[:,2]+d
    return np.c_[size[0]/2+f*(Xc[:,0]+c[4])/Z, size[1]/2+f*(Xc[:,1]+c[5])/Z]
def pt3(name,Pv):
    base=name.split('_')[0]; v=Pv[names.index(base)].copy()
    if base in mid: v[1]=0
    if name.endswith('_R'): v[1]*=-1
    return v
def ext(q): return np.array([q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max()])
keys=list(photos)
def unpack(v):
    G=v[:5]; Pv=v[5:5+3*len(names)].reshape(-1,3); C=v[5+3*len(names):].reshape(-1,7); return G,Pv,C
def resid(v,full=False):
    G,Pv,C=unpack(v); r=[];rep={}
    for k,c in zip(keys,C):
        p=photos[k]; sc=p['scale']; s=p['s']
        if s:
            a=(ext(proj(c,circ(0,s*G[0],352,G[2]),p['size']))-np.array(p['ringF']))/sc*(np.array([.15,.15,1,1]) if k=='S3' else 1)
            b=(ext(proj(c,circ(G[4],s*G[1],354.5,G[3]),p['size']))-np.array(p['ringR']))/sc
            r+=list(a)+list(b); rep[k]={'ringF':a.round(1).tolist(),'ringR':b.round(1).tolist()}
        else:
            rep[k]={}
            sc=sc*1.0
            for w,(t,bo) in p['tyF'].items():
                e=ext(proj(c,circ(0,(1 if w=='L' else -1)*770,352,352.5),p['size'])); a=(e[2:]-np.array([t,bo]))/sc; r+=list(a); rep[k]['ty'+w]=a.round(1).tolist()
        if 'tyX' in p:
            e=np.r_[ext(proj(c,circ(0,s*900,350,350.5),p['size']))[1],ext(proj(c,circ(G[4],s*905,352,353),p['size']))[0]]
            a=(e-np.array(p['tyX']))/sc; r+=list(a); rep[k]['tyX']=a.round(1).tolist()
        for n,uv in p['pts'].items():
            q=(proj(c,[pt3(n,Pv)],p['size'])[0]-np.array(uv))/sc; r+=list(q); rep[k][n]=q.round(1).tolist()
        r.append((c[0]-np.log(p['size'][0]*8))*1)
    r+=list((G-G0)/np.array([2.5,2.5,8,8,WBP]))
    sig=np.full(Pv.shape,200.)
    for n in ('rwTR','fwFR','mirO','fwO'): sig[names.index(n),1]=2.
    r+=list(((Pv-np.array([P0[n] for n in names]))/sig).ravel())
    return (np.array(r),rep) if full else np.array(r)
def R_from(fwd,up):  # camera looks along fwd (world), image down = -up
    z=np.array(fwd,float); z/=np.linalg.norm(z); u=np.array(up,float); x=np.cross(z,u); x/=np.linalg.norm(x); y=np.cross(z,x); return np.stack([x,y,z])
W=lambda v:[v[1],v[0],v[2]]
inits={'S1':([0,1,-.05],[0,0,1]),'S2':([.0,1,-.1],[0.05,0,1]),'S4':([0,1,-.05],[0,0,1]),'S3':([-.4,-1,-.1],[0,0,1]),'T1':([0,.55,-.85],[0,1,.5]),'T2':([-.05,.55,-.85],[-.2,1,.5]),'F1':([1,0,-.1],[0,0,1]),'V7':([1,0,-.05],[0,0,1])}
inits={k:(W(a),W(b)) for k,(a,b) in inits.items()}
C0=[]
for k in keys:
    p=photos[k]; R=R_from(*inits[k]); f=p['size'][0]*9.; d=f/p['scale']
    # centre from features
    if p['s']: a=np.array(p['ringF']);b=np.array(p['ringR']); cen=np.array([(a[:2].mean()*2000+b[:2].mean()*1400)/3400,(a[2:].mean()*2000+b[2:].mean()*1400)/3400])
    else: cen=np.array([2300,1500]) if k=='F1' else np.array([4100,3700])
    t=(cen-np.array(p['size'])/2)/p['scale']
    C0.append(np.r_[np.log(f),cv2.Rodrigues(R)[0].ravel(),t,np.log(d)])
v0=np.r_[G0,np.array([P0[n] for n in names],float).ravel(),np.array(C0).ravel()]

def one(k,G,Pv,c0):
    i=keys.index(k); p=photos[k]
    def f(c):
        s=p['s'];sc=p['scale'];r=[]
        if s:
            r+=list((ext(proj(c,circ(0,s*G[0],352,G[2]),p['size']))-np.array(p['ringF']))/sc)
            r+=list((ext(proj(c,circ(G[4],s*G[1],354.5,G[3]),p['size']))-np.array(p['ringR']))/sc)
        else:
            for w,(t,bo) in p['tyF'].items():
                e=ext(proj(c,circ(0,(1 if w=='L' else -1)*770,352,352.5),p['size'])); r+=list((e[2:]-np.array([t,bo]))/sc)
        for n,uv in p['pts'].items(): r+=list((proj(c,[pt3(n,Pv)],p['size'])[0]-np.array(uv))/sc*.3)
        r.append((c[0]-np.log(p['size'][0]*6))*8)
        return np.array(r)
    lo=c0-np.array([1.2,1.2,1.2,1.2,3000,3000,2.0]); hi=c0+np.array([1.6,1.2,1.2,1.2,3000,3000,2.2])
    b=least_squares(f,c0,loss='soft_l1',f_scale=15,x_scale='jac',max_nfev=300,bounds=(lo,hi))
    return b.x,b.cost,f(b.x)
if __name__=='__main__':
    Pv=np.array([P0[n] for n in names],float); C=[]
    for k,c0 in zip(keys,C0):
        c,cost,r=one(k,G0,Pv,c0); C.append(c); print(k,round(cost,1),'f35',round(np.exp(c[0])/photos[k]['size'][0]*36),'dist',round(np.exp(c[6])/1000,1),r[:8].round(0))
    v1=np.r_[G0,Pv.ravel(),np.array(C).ravel()]
    best=least_squares(resid,v1,loss='soft_l1',f_scale=8,x_scale='jac',max_nfev=300)
    r,rep=resid(best.x,True); G,Pv,C=unpack(best.x)
    print('cost',best.cost,'G',G.round(1),'rmsmm',np.sqrt(np.mean(r[:-60]**2)).round(1))
    for n,p in zip(names,Pv): print(n,p.round(0))
    for k in rep: print(k,'f35=',round(np.exp(C[keys.index(k)][0])/photos[k]['size'][0]*36),'dist m',round(np.exp(C[keys.index(k)][6])/1000,1),rep[k])
    np.save('ba.npy',best.x)
