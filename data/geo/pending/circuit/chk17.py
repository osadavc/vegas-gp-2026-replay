import sys, json; sys.path.insert(0,"/Users/osadavc/Documents/Projects/randoms/f1-explore/blender/env/circuit"); from kit import *
R="/Users/osadavc/Documents/Projects/randoms/f1-explore/"; r=json.load(open(R+"public/data/race.json")); Ch={c['name']:c for c in r['channels']}; b=open(R+"public/data/telemetry.bin","rb").read()
T1=json.load(open('/private/tmp/claude-501/s/322996098258/scratchpad/circuit/track_t17.json')); sg=np.arange(T1['count'])*T1['step']; f=lambda k,s: np.interp(s%L,np.r_[sg,L],np.r_[T1[k],T1[k][0]])
g=r['tStart']+np.arange(Ch['x']['count'])/10; gs=np.arange(5990,L+30,.5); G=P(gs)[:,[0,2]]; N=left(gs)[:,[0,2]]; tot=0; bad=[]; pit=[]; off=[]
wv=np.stack([G[k]+N[k]*f('wallLeft',gs[k]) for k in range(len(gs))]); w_=(gs>=6119)&(gs<6178)
for i,d in enumerate(r['drivers']):
    ch=lambda n:(lambda c: np.frombuffer(b,{'f32':'<f4','i16':'<i2'}[c['type']],c['count'],c['offset']+c['stride']*i)*c['scale'])(Ch[n]); x,z=ch('x'),ch('z'); m=(x>40)&(x<260)&(z>-10)&(z<185); q=np.c_[x,z][m]; tt=g[m]
    for k0 in range(0,len(q),3000):
        p=q[k0:k0+3000]; D=((p[:,None]-G[None])**2).sum(-1); j=D.argmin(1); dd=((p-G[j])*N[j]).sum(1); s=gs[j]; ok=(np.abs(dd)<30)&(s>6016)&(s<6206); s,dd,t_=s[ok],dd[ok],tt[k0:k0+3000][ok]; L_,R_,EL,ER=f('wallLeft',s),f('wallRight',s),f('widthLeft',s),f('widthRight',s); tot+=len(s)
        tr=dd<(L_+1)*(s>6118)+99*(s<=6118); out=((dd>L_-1.05)&(s>6119)&(dd<L_+4))|(dd<-R_+1.05); bad+=[(d['code'] if 'code' in d else d['number'],round(float(a),1),round(float(b_),1),round(float(c),1)) for a,b_,c in zip(t_[out],s[out],dd[out])]
        e=(s>6066)&(dd<8)&((dd>EL+.4)|(dd<-ER-.4)); off+=list(np.c_[s[e],dd[e]]); l=(dd<EL+1)&(dd>-ER); pit+=list(np.c_[s[l],dd[l]-EL[l]])
print('samples',tot,'closer than 1.05 m to a wall or beyond',len(bad),bad[:12]); print('car centre beyond the white line',len(off)); pit=np.array(pit)
for a in range(6030,6200,15): v=pit[(pit[:,0]>a-7)&(pit[:,0]<a+7),1]; print(a,'distance to the left line 5/50/95 %%: %s'%(-np.percentile(v,[95,50,5])).round(1),end=' | ')
