from meas import *; m=M(); np.set_printoptions(suppress=True,precision=0,linewidth=170)
s=lambda x,y:(690+x/8,810+y/8); o=lambda x,y:(2220+x/6,700+y/6); r=lambda x,y:(1350+x/7,2030+y/7)
b1=lambda x,y:(1740+x/2.5,340+y/2.5); b2=lambda x,y:(2450+x/2.5,340+y/2.5)
P=dict(R_bl=(s(497,1068),o(470,680),r(812,960)),R_br=(s(527,1060),o(505,680),r(858,948)),R_tl=(s(483,690),o(422,555),r(757,735)),A_bl=(s(628,965),o(718,685),r(998,870)),A_ap=(s(670,552),o(820,570),r(1068,570)),A_br=(s(810,858),o(1015,663),r(1198,755)),
 C_tr=(s(920,405),o(1205,535),r(1300,440)),L_tl=(s(930,395),o(1230,530),r(1298,430)),L_c=(s(985,755),o(1285,635),r(1350,655)),L_r=(s(1140,672),o(1498,597),r(1468,540)),E_tr=(s(1405,262),o(1700,405),r(1522,310)),O_l=(s(352,1030),o(85,590),r(500,930)))
for k,v in P.items():
    q,e=m.tri(dict(start=v[0],over=v[1],rear34=v[2]),g=(1900,-650,400)); print(k.ljust(6),q,round(e,1))
P2=dict(SIEM_l=(s(308,1360),r(420,1228)),SIEM_r=(s(480,1392),r(628,1205)),CLEAR_l=(s(530,1290),r(703,1185)),CLEAR_r=(s(690,1405),r(880,1098)),HEX_l=(s(110,1340),r(178,1255)))
for k,v in P2.items(): q,e=m.tri(dict(start=v[0],rear34=v[1]),g=(2300,-600,150)); print(k.ljust(8),q,round(e,1))
P3=dict(Bull_tr=(o(345,70),r(380,470)),Bull_br=(o(325,238),r(400,772)),Bull_tl=(b1(1128,902),r(10,535)),ROKT_l=(b1(1658,857),r(760,140)),ROKT_lb=(b1(1660,890),r(800,225)))
for k,v in P3.items(): q,e=m.tri(dict(over=v[0],rear34=v[1]),g=(2200,-300,500)); print(k.ljust(8),q,round(e,1))
