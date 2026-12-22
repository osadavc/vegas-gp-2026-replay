import json,numpy as np
from pick import pick
from r2 import on
G=[(915,379),(900,382),(885,384.5),(865,388),(850,391.5),(830,395),(810,399),(795,402.3),(783,406.5),(770,414),(763,422),(757,431),(750,441),(745,450),(740,460),(736,469.5),(753,468.5),(765,467),(780,464.5),(800,461.5),(820,457),(840,453),(850,450.5),(856,449),(861,444.5),(866,441),(870,436),(874,430),(878.5,420),(868,423.5),(858,426),(832,427.3),(824,438),(832,435.8),(852,434.5),(851,440),(848,445.5),(840,449.5),(820,453),(800,457),(780,459.5),(777.5,461),(776,452),(780,444),(789,428),(797,419),(805,412),(815,406),(830,402),(850,399),(865,397.3),(882,394.5),(905,390)]
Ro=[(885.5,375),(900,370),(920,367),(940,364.5),(960,362),(980,360),(1000,358),(1010,358),(1018,361),(1023,365),(1022,368.5),(1017,377),(1010,387),(1003,395),(995,400),(985,403),(976,405),(976.5,410),(988,420),(1000,432),(999,434),(958,434),(955,428),(946,418),(936,409),(929,404),(940,400),(960,397),(979,390),(986,383),(989,374),(987,372),(975,374.5),(960,377.5),(940,381),(919.5,385),(917,397),(912,408),(905,418),(900,428),(896,436),(894,438.5),(868,441),(874,430),(878.5,420),(880,405),(881.5,394),(885,384)]
CT=np.array([(2195,1018),(2275,1020),(2356,1010),(2436,991),(2559,979),(2763,946),(3069,901),(3232,880)],float)
def dens(P,n=6): return [tuple(np.array(a)+(np.array(b)-a)*i/n) for a,b in zip(P,P[1:]+P[:1]) for i in range(n)]
def proj(P,top):
    o=[];last=None
    for p in dens(P):
        a,n=pick('02',p,skip=('rw','endplate','ep_','wheel','rear'))
        ok=a is not None and str(n).startswith(('body','fin','airbox','cover')) and a[0]>2100
        if not ok:
            q=on('02',p,'y',-8.); a=np.array(q,float); 
            if top: a[2]+=6
        if top and a[2]>np.interp(a[0],CT[:,0],CT[:,1])-9: a[2]=np.interp(a[0],CT[:,0],CT[:,1])+12
        o.append((-a[0],-a[2]))
    return o
import sys
f='/Users/osadavc/Documents/Projects/randoms/f1-explore/blender/cars/haas/livery/_traced.json'; T=json.load(open(f))
from collections import Counter
print(Counter(str(pick('02',p)[1]) for p in dens(G,2)+dens(Ro,2)))
for k,P,t in (('grRk',G,0),('grRr',Ro,1)):
    q=np.array(proj(P,t)); print(k,q.min(0).round(),q.max(0).round()); T[k]='M'+' '.join(f'{x:.1f},{y:.1f}' for x,y in q)+'Z'
json.dump(T,open(f,'w'))
from PIL import Image,ImageDraw
im=Image.new('RGB',(1500,600),'white'); d=ImageDraw.Draw(im); fx=lambda P:[((x+3350)*1.2,(y+1050)*1.2) for x,y in P]
import re
for k,c in (('grRk','black'),('grRr','red')): d.polygon(fx(np.array([float(v) for v in re.findall(r'-?\d+\.?\d*',T[k])]).reshape(-1,2)),fill=c)
im2=Image.new('RGB',(1500,600),'white'); d=ImageDraw.Draw(im2); fx=lambda P:[((x-2050)*1.2,(y+1050)*1.2) for x,y in P]
for k,c in (('grLk','black'),('grLr','red')): 
    for seg in T[k].split('Z'):
        v=re.findall(r'-?\d+\.?\d*',seg)
        if len(v)>5: d.polygon(fx(np.array([float(a) for a in v]).reshape(-1,2)),fill=c)
S=Image.new('RGB',(1500,1210)); S.paste(im,(0,0)); S.paste(im2,(0,610)); S.save('t/gr.jpg')
