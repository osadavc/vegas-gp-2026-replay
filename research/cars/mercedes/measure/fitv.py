from cam import *
c=start((1920,1080),(-6000,-60000,2500),(700,0,400),14500)
fit_boxes(c,dict(RR=dict(l=382.9,r=569.2,t=576.7,b=755.4),FR=dict(l=1239.6,r=1423,t=574,b=748.5),FL=dict(l=1176,t=567,b=740.7),RL=dict(b=747.5)),pp_sigma=60,fprior=(15000,.8)); save(c,'cam_vr.json')
g=lambda u,v:(u/2.7+960,v/2.7+440); h=lambda u,v:(u/2.4+240,v/2.4+440)
for n,p,y in [('nose tip',g(1733,668),0),('fin rear top',h(603,225),0),('fin foot',h(575,320),0),('airbox lip',h(1470,140),0),('halo foot',g(405,368),0),('RW EP top front',h(450,195),-555),('EP rear low',h(95,585),-400),('wing pod',h(385,140),0),('tcam',h(1400,75),0)]: print(n,c.on(p,1,y)[0].round())
c=start((1920,1080),(1000,60000,2500),(1500,0,400),11000)
fit_boxes(c,dict(FL=dict(l=682,r=813.5,t=658,b=789.5),RL=dict(l=1326.5,r=1465,t=652,b=788)),[((-1244,0,225),(532,747),1),((3617,0,1009),(1477,593.5),.5)],pp_sigma=60,fprior=(11000,.8)); save(c,'cam_vl.json')
