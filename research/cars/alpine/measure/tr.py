"""tr.py cam plane val  px,py px,py ...   (prints design x y z) ; with --crop x0,y0,s the inputs are crop pixels"""
import sys,numpy as np
from cam import get
a=sys.argv[1:]; crop=None
if a[0]=='--crop': crop=list(map(float,a[1].split(','))); a=a[2:]
c=get(a[0]); q=np.array([list(map(float,v.split(','))) for v in a[3:]])
if crop: q=q/crop[2]+np.array(crop[:2])
for p,r in zip(q,c.bp(q,a[1],float(a[2]))): print('(%7.1f,%7.1f) -> x %6.0f  y %6.0f  z %6.0f'%(*p,*r))
