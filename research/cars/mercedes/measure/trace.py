"""Trace marks to vector paths. Output marks.json: name -> {w,h,d} ; d in units with height normalised to 100, origin top-left. evenodd."""
import cv2,json,numpy as np
from PIL import Image
OUT={}
def smooth_d(cnts,s):
    """closed contours -> path with quadratic midpoints, keeping corners"""
    d=[]
    for c in cnts:
        p=c.reshape(-1,2).astype(float); n=len(p)
        if n<3: continue
        v0=p-np.roll(p,1,0); v1=np.roll(p,-1,0)-p
        a=np.abs(np.degrees(np.arctan2(v0[:,0]*v1[:,1]-v0[:,1]*v1[:,0],(v0*v1).sum(1))))
        L0=np.hypot(*v0.T);L1=np.hypot(*v1.T)
        corner=(a>50)|((L0>s[1])|(L1>s[1]))
        q=lambda t:'%.2f %.2f'%(t[0]*s[0],t[1]*s[0])
        mid=(p+np.roll(p,-1,0))/2
        d.append('M'+q(mid[-1]))
        for i in range(n):
            if corner[i]: d.append('L'+q(p[i])+'L'+q(mid[i]))
            else: d.append('Q'+q(p[i])+' '+q(mid[i]))
        d.append('Z')
    return ''.join(d)
def trace(name,mask,up=8,eps=.45,minarea=.6,thr=.5):
    """mask float 0..1"""
    m=np.pad(mask.astype(np.float32),2)
    M=cv2.resize(m,None,fx=up,fy=up,interpolation=cv2.INTER_CUBIC); M=cv2.GaussianBlur(M,(0,0),up*.28)
    b=(M>thr).astype(np.uint8); c,h=cv2.findContours(b,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    c=[x for x in c if cv2.contourArea(x)>minarea*up*up]
    c=[cv2.approxPolyDP(x,eps*up*.5,True) for x in c]
    a=np.concatenate([x.reshape(-1,2) for x in c]); mn=a.min(0); mx=a.max(0); H=mx[1]-mn[1]; s=100/H
    c=[x.reshape(-1,2)-mn for x in c]
    OUT[name]=dict(w=round(float((mx[0]-mn[0])*s),2),h=100,d=smooth_d(c,(s,up*6))); print(name,OUT[name]['w'],len(OUT[name]['d']))
def al(f,box=None,target=700):
    im=Image.open('logos/'+f+'.png').convert('RGBA'); a=np.array(im)[...,3]/255.
    if box: a=a[int(box[1]*a.shape[0]):int(box[3]*a.shape[0]),int(box[0]*a.shape[1]):int(box[2]*a.shape[1])]
    return a
def go(n,a):
    up=max(2,int(round(1600/max(a.shape)))); up=min(up,10); trace(n,a,up)
for n in ['adidas','akkodis','amd','crowdstrike','einhell','g42','ineos','nu','pirelli','sap','signify','snapdragon','solera','teamviewer']: go(n,al(n))
a=al('iwc'); ys=np.where(a.max(1)>.3)[0]; g=[i for i in range(len(ys)-1) if ys[i+1]-ys[i]>3]; go('iwc',a[:ys[g[0]]+2])
a=al('microsoft'); xs=np.where(a.max(0)>.3)[0]; g=[xs[i] for i in range(len(xs)-1) if xs[i+1]-xs[i]>8]; print('ms',g); go('microsoft_word',a[:,g[0]+4:])
go('marriott',al('marriott',(0,0,.955,1)))
a=al('einhell'); xs=np.where(a.max(0)>.3)[0]; g=[xs[i] for i in range(len(xs)-1) if xs[i+1]-xs[i]>8]; go('einhell_word',a[:,g[0]+3:])
a=al('snapdragon'); xs=np.where(a.max(0)>.3)[0]; g=[xs[i] for i in range(len(xs)-1) if xs[i+1]-xs[i]>12]; go('snapdragon_icon',a[:,:g[0]+3]); go('snapdragon_word',a[:,g[0]+4:])
a=al('solera'); print(a.shape)
# from launch art
def lum(f,box): return np.array(Image.open(f).convert('L').crop(box)).astype(float)/255
g=lum('launch/f1_GR2.webp',(1500,730,1720,1120)); 
cr=lambda x0,y0,x1,y1:g[int(y0*1.1223/4):int(y1*1.1223/4),int(x0*1.1223/4):int(x1*1.1223/4)]
dark=lambda a,lo,hi:np.clip((hi-a)/(hi-lo),0,1)
s=cr(120,168,632,272); trace('syntium',dark(cv2.resize(s,None,fx=1,fy=1.25,interpolation=cv2.INTER_CUBIC),.15,.72),8)
s=cr(135,116,632,166); trace('petronas_top',dark(cv2.resize(s,None,fx=1,fy=1.25,interpolation=cv2.INTER_CUBIC),.15,.72),8)
g2=lum('launch/f1_GR2.webp',(1500,1240,1720,1680)); c2=lambda x0,y0,x1,y1:g2[int(y0*1.1223/4):int(y1*1.1223/4),int((x0-793)*1.1223/4):int((x1-793)*1.1223/4)]
trace('falcon',dark(c2(1020,55,1285,226),.15,.72),8,minarea=1.2)
trace('crowdstrike_plain',dark(c2(995,232,1350,278),.15,.72),8)
k=lum('launch/f1_KA10.webp',(1590,990,2160,1110)); w=np.clip((k-.45)/.4,0,1)
np.save('ks.npy',w)
json.dump(OUT,open('marks.json','w'))
im=Image.open('launch/f1_KA10.webp').convert('RGB')
a=np.array(im.crop((1600,1005,2015,1080))).astype(float)/255; w=np.clip((a.min(2)-.42)/.35,0,1); trace('petronas',w,8,minarea=6)
a=np.array(im.crop((1115,945,1300,990)).convert('L')).astype(float)/255; Image.open('launch/f1_KA10.webp').convert('RGB').crop((1100,930,1310,1000)).resize((1050,350),3).save('v/amg.png')
yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]]; A=dark(a,.15,.7); A[(yy<13)|(yy>31)|(xx<8)|(xx>166)]=0; trace('amg',A,8,minarea=1.5)
for k in('petronas_top','crowdstrike_plain'): OUT.pop(k)
json.dump(OUT,open('marks.json','w'))
o=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2100 1560" width="2100" height="1560"><rect width="2100" height="1560" fill="#777"/>']
x=20;y=20
for n,m in OUT.items():
    s=min(.9,480/m['w']); 
    if x+m['w']*s>2080: x=20;y+=130
    o.append(f'<path transform="translate({x} {y}) scale({s})" d="{m["d"]}" fill-rule="evenodd" fill="#fff"/>'); x+=m['w']*s+40
open('v/marks.svg','w').write(''.join(o)+'</svg>')
