import sys; sys.argv=['x','0.5']
from ray import *
a=lambda X,Y:(280+X/2.969,360+Y/2.969); b=lambda X,Y:(1300+(X-960)/1.3571,1640+Y/1.3571); c=lambda X,Y:(760+X/3.958,540+(Y-607)/3.958); d=lambda X,Y:(2180+(X-960)/2.262,1920+(Y-607)/2.262)
p=dict(star=(a(478,80),b(1362,213)),gem_G=(a(553,120),b(1420,210)),gem_i=(a(885,150),b(1685,218)),mc_left=(a(677,277),b(1645,370)),mc_right=(a(896,290),b(1821,370)),mc_mid=(a(787,285),b(1732,370)),dell_L=(a(182,205),b(1178,303)),dell_R=(a(352,240),b(1307,298)),
 or_low=(a(657,388),b(1552,497)),bolt1=(a(572,203),b(1535,235)),
 board_l_top=(c(700,1003),d(1620,872)),board_l_bot=(c(690,1058),d(1612,972)),board_i_top=(c(490,953),d(1396,868)),board_i_bot=(c(480,1001),d(1392,966)),board_front_top=(c(828,935),d(1810,722)),board_front_low=(c(865,1078),d(1800,1020)),crest=(c(715,922),d(1650,714)))
for k,(u,v) in p.items():
    X,e=tri([('T1',u),('S1',v)]); print(f'{k:14s} x{X[0]:7.0f} y{X[1]:7.0f} z{X[2]:7.0f}  miss {e[0]:.1f}')
# T2 with the Las Vegas board (Norris): height of the text band there, assuming the same z as S1
g=lambda X,Y:(2120+X/2.923,1020+Y/2.923)
for k,u in dict(l_top=(425,560),l_bot=(490,617),i_bot=(262,535),front_low=(662,705),front_top=(735,430),crest=(455,500)).items():
    for z in (200,300,400): o=hit('T2',g(*u),'z',z); print('T2',k,z,[round(float(q)) for q in o],end=' ')
    print()
