"""Triangulate left-side artwork seen in both side_left_vegas_thu and rear34_left_vegas_quali."""
from meas import *; m=M(); m.c['rear34L']=json.load(open(D+'/rear34L_camera.json')); np.set_printoptions(suppress=True,precision=0,linewidth=170)
P=dict(dash_b=((2640,1334),(1941,1104)),dash_t=((2651,1321),(1958,1083)),vert_t=((2633,1348),(1935,1126)),beard=((2642,1412),(1940,1222)),hoof=((2677,1386),(1982,1180)),belly=((2729,1357),(2049,1138)),belly_l=((2711,1376),(2022,1172)),
 tail_t=((2782,1358),(2121,1137)),panel_tip=((2832,1389),(2174,1177)),panel_b=((2880,1403),(2237,1196)),RB_tl=((2567,1451),(1827,1283)),RB_bl=((2560,1504),(1824,1359)),RB_d=((2657,1452),(1938,1284)),
 O_l=((2297,1450),(1499,1281)),R_bl=((2349,1484),(1549,1335)),A_ap=((2415,1462),(1620,1307)),A_br=((2429,1511),(1640,1377)),C_tr=((2479,1484),(1694,1338)),L_c=((2474,1525),(1688,1399)),L_r=((2513,1536),(1735,1416)),E_tr=((2570,1510),(1810,1381)),E_br=((2552,1551),(1788,1439)),
 ROKT_bl=((2411,1415),(1660,1224)),ROKT_tr=((2465,1399),(1725,1204)),duct_f=((2527,1378),(1822,1167)),duct_r=((2560,1380),(1858,1168)),CLEAR_l=((2478,1562),(1698,1446)),CLEAR_r=((2520,1572),(1745,1461)),tail_end=((2938,1430),(2305,1259)),nostril=((2586,1385),(1880,1177)))
out={}
for k,(a,b) in P.items():
    q,e=m.tri(dict(side=a,rear34L=b),g=(2000,400,500)); out[k]=[*q.round(1).tolist(),round(e,1)]; print(k.ljust(10),q,round(e,1))
json.dump(out,open(D+'/left_points.json','w'),indent=0)
