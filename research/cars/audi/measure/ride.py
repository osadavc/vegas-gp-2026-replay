import sys; sys.path.insert(0,'/private/tmp/claude-501/s/322996098258/scratchpad/audi/tools')
import numpy as np
from ray import at,proj
from m import Cam
# 1. wheels against the ground in the studio cameras (fixed sizes 705/710, axles 352.5/355)
print('studio wheel check, measured px vs predicted: front top/bottom, rear top/bottom')
for n,x,y,z,obs in [('F top',0,905,705,768),('F bottom',0,905,0,999),('R top',3400,900,710,768),('R bottom',3400,900,0,1001)]:
    u,w=proj('SL',x,y,z); print(n,round(w,1),obs,'-> z error mm',round((w-obs)/ (4203/(13.551-y/1000)/1000*1.0),1))
# 2. reference plane height in the studio, from items with a height fixed by the rules: (x, z_FIA, measured studio z)
an=[('floor underside 554',554,0,55),('floor underside 1592',1592,0,64),('floor underside 2200',2200,0,72),('floor underside 2807',2807,0,82),
    ('rear wing top limit',4022,883,978),('light strip top',4113,873,971),('light strip bottom',4120,703,813),('roll hoop + 6 mm skin',1835,975,1046)]
X=np.array([a[1] for a in an]); R=np.array([a[3]-a[2] for a in an]); M=np.column_stack([np.ones(len(X)),X/3400]); c,_,_,_=np.linalg.lstsq(M,R,rcond=None)
print('studio ride at front/rear axle',np.round([c[0],c.sum()],1),'design ride 32/52')
for a,r,e in zip(an,R,R-M@c): print('  %-24s ride %5.1f residual %5.1f'%(a[0],r,e))
# leave-one-group-out
for n,m in (('floor only',X<3000),('rule heights only',np.array([not a[0].startswith('floor') for a in an]))): k,_,_,_=np.linalg.lstsq(M[m],R[m],rcond=None); print(n,np.round([k[0],k.sum()],1))
hr=c[0]+c[1]*1090/3400; print('halo top studio 923-928 -> design', [round(z-hr+32+20*1090/3400) for z in (923,928)])
# 3. race photos: where the wheel nuts sit in the body frame (352.5 / 355 would mean the same ride as the studio)
mx=Cam('cam_mex.json'); co=Cam('cam_cota.json')
print('mexico front right nut (x,y,z)',mx.at(900+253/.79,900+520/.79,'y',-931)); print('cota rear right nut',co.at(315.3+1526/.7196,281.5+1178/.7196,'y',-880))
print('lvside fitted body offset front/rear mm',Cam('cam_lvside.json').dz)
