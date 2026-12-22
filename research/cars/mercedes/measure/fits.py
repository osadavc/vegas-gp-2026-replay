from cam import *
import json
cams={}
def go(name,size,cam,tgt,f,boxes,extra=(),**k):
    c=start(size,cam,tgt,f); print(name); fit_boxes(c,boxes,extra,**k); cams[name]=c; save(c,f'cam_{name}.json'); return c
from PIL import Image
S=lambda f:Image.open(f).size
go('ka10',S('launch/f1_KA10.webp'),(1670,8200,705),(1670,0,500),3861,dict(FL=dict(l=621,r=1004,t=892,b=1256),RL=dict(l=2387,r=2786,t=884,b=1248),FR=dict(t=893),RR=dict(t=892)))
go('suz',S('orig/32.jpg'),(1700,40000,7500),(1700,0,500),12800,dict(FL=dict(l=452.3,r=678.3,t=784.3,b=1010.7),RL=dict(l=1525.7,r=1754,t=790.7,b=1020),FR=dict(t=701.7),RR=dict(t=713.3)),pp_sigma=200)
go('zan',S('orig/08.jpg'),(1700,-40000,1500),(1700,0,500),10000,dict(RR=dict(l=419.2,r=610.3,t=633.3,b=815.8),FR=dict(l=1282.5,r=1462.5,t=630.6,b=811.7),FL=dict(t=618),RL=dict(t=624.4)),pp_sigma=200)
go('lvtop',S('f1/lvr_ant.webp'),(2000,-14000,30000),(1500,0,300),11000,dict(FR=dict(l=2168.7,r=2392.8,t=1265,b=1450.8),RR=dict(l=1095,r=1322.8,t=1261),FL=dict(l=2148.2,r=2368.7,t=844.6),RL=dict(l=1083.8,r=1308.5,t=852.3)),pp_sigma=200)
go('ka12',S('launch/f1_KA12.webp'),(1500,300,10000),(1700,0,300),5000,dict(FR=dict(l=629.1,r=994.9,t=412.6),FL=dict(l=611.4,r=981.7,b=1410.3),RR=dict(l=2384.3,r=2751,t=418.9),RL=dict(l=2385.4,r=2755.7,b=1425.7)),pp_sigma=80)
go('gr4',S('launch/f1_GR4.webp'),(-9000,0,1700),(1500,0,400),4500,dict(FR=dict(l=763.9,r=1116,t=690),FL=dict(l=2080,r=2432.5,t=690.6),RR=dict(l=1126.7,t=513),RL=dict(r=2072,t=513.7)),pp_sigma=80)
go('can',S('f1/canada_tech.webp'),(-30000,3500,3500),(1500,0,400),12000,dict(FR=dict(l=267.6,t=538,b=981.4),FL=dict(l=1233.7,r=1484,t=525.5,b=960),RL=dict(r=1635,t=455.4),RR=dict(l=511.6,t=467)),pp_sigma=80)
