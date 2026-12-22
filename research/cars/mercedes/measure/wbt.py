import cam; from cam import *
from PIL import Image
def run(name,size,camp,tgt,f,boxes,sig,fp):
    out=[]
    for wb in (3200,3250,3300,3350,3400,3450):
        cam.WB=wb
        for k,(x0,y0,W,Rr) in list(TY.items()): TY[k]=((wb if k[0]=='R' else 0),y0,W,Rr)
        for k in TY: TP[k]=tyre_pts(k)
        c=start(size,camp,tgt,f); fit_boxes(c,boxes,(),pp_sigma=sig,fprior=fp,verbose=False)
        e=[]
        for k,b in boxes.items():
            uv=c.proj(TP[k]); v=dict(l=uv[:,0].min(),r=uv[:,0].max(),t=uv[:,1].min(),b=uv[:,1].max()); e+=[v[s]-m for s,m in b.items()]
        # simple check: wheel spacing against tyre size, straight from the picture
        out.append((wb,round(float(np.sqrt(np.mean(np.square(e)))),2),int(np.exp(c.p[6])),[int(v) for v in c.p[:3]*1000*[-1,1,1]]))
    print(name); [print('  ',o) for o in out]
    for a,b in (('RR','FR'),('RL','FL')):
        if a in boxes and b in boxes and all(s in boxes[a] and s in boxes[b] for s in 'lr'):
            cx=lambda k:(boxes[k]['l']+boxes[k]['r'])/2; w=lambda k:boxes[k]['r']-boxes[k]['l']; mm=(710/w(a)+705/w(b))/2; print('   direct',a,b,'spacing px %.1f  tyre widths %.1f %.1f -> wheelbase %.0f (length), '%(abs(cx(a)-cx(b)),w(a),w(b),abs(cx(a)-cx(b))*mm), 'by height %.0f'%(abs(cx(a)-cx(b))*(710/(boxes[a]['b']-boxes[a]['t'])+705/(boxes[b]['b']-boxes[b]['t']))/2) if 'b' in boxes[a] and 'b' in boxes[b] and 't' in boxes[a] else '')
S=lambda f:Image.open(f).size
run('zan',S('orig/08.jpg'),(1700,-40000,1500),(1700,0,500),10000,dict(RR=dict(l=419.2,r=610.3,t=633.3,b=815.8),FR=dict(l=1282.5,r=1462.5,t=630.6,b=811.7),FL=dict(t=618),RL=dict(t=624.4)),200,None)
run('vr',(1920,1080),(-6000,-60000,2500),(700,0,400),14500,dict(RR=dict(l=382.9,r=569.2,t=576.7,b=755.4),FR=dict(l=1239.6,r=1423,t=574,b=748.5),FL=dict(l=1176,t=567,b=740.7),RL=dict(b=747.5)),60,(15000,.8))
run('vl',(1920,1080),(1000,60000,2500),(1500,0,400),11000,dict(FL=dict(l=682,r=813.5,t=658,b=789.5),RL=dict(l=1326.5,r=1465,t=652,b=788)),60,(11000,.8))
run('suz',S('orig/32.jpg'),(1700,40000,7500),(1700,0,500),12800,dict(FL=dict(l=452.3,r=678.3,t=784.3,b=1010.7),RL=dict(l=1525.7,r=1754,t=790.7,b=1020),FR=dict(t=701.7),RR=dict(t=713.3)),200,None)
run('ka10',S('launch/f1_KA10.webp'),(1670,8200,705),(1670,0,500),3861,dict(FL=dict(l=621,r=1004,t=892,b=1256),RL=dict(l=2387,r=2786,t=884,b=1248),FR=dict(t=893),RR=dict(t=892)),60,None)
