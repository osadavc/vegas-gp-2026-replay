import sys; sys.argv=['x','0.5']
from ray import *
a=lambda X,Y:(290+X/4.130,330+Y/4.130); b=lambda X,Y:(1330+(X-960)/2.111,1720+Y/2.111)
p=dict(slot_top=(a(455,468),b(1355,383)),slot_rearlow=(a(455,535),b(1325,452)),tip=(a(875,665),b(1818,605)),bolt=(a(755,403),b(1793,395)),star_l=(a(557,215),b(1458,162)),star_r=(a(692,255),b(1587,152)),dell_l=(a(210,412),b(1240,308)),dell_r=(a(438,480),b(1437,290)),fin_top_f=(a(262,60),b(1217,37)),fin_kink=(a(415,170),b(1375,187)))
for k,(u,v) in p.items():
    X,e=tri([('T1',u),('S1',v)]); print(f'{k:14s} x{X[0]:7.0f} y{X[1]:7.0f} z{X[2]:7.0f}  miss {e[0]:.1f}')
for z in (420,480,540,600): print('tail corner low z',z,[round(float(v)) for v in hit('T1',a(40,508),'z',z)],' seam end',[round(float(v)) for v in hit('T1',a(40,285),'z',z)])
