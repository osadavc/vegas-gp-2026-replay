"""Front wing leading edge, footplate roll and nose tip, traced in front34_right_vegas_race and front_vegas_race. Each pixel ray meets the known plan line x(|y|) of the overhead photo."""
import json, os, numpy as np
H=os.path.dirname(os.path.abspath(__file__)); C=json.load(open(os.path.join(H,'cameras.json')))
LX=[(0,-1233),(141,-1227),(275,-1194),(413,-1142),(510,-1092),(600,-1052),(740,-1010),(880,-941),(905,-860),(960,-800)]
def hit(k,u,v,plan):
    c=C[k]; R=np.array(c['R']); p=np.array(c['pos']); W,Hh=c['wh']; d=R.T@np.array([(u-W/2)/c['f'],(v-Hh/2)/c['f'],1.]); x=-1100.
    for _ in range(60):
        q=p+d*(x-p[0])/d[0]; x=.5*x+.5*(plan(abs(q[1])) if callable(plan) else plan)
    return p+d*(x-p[0])/d[0]
X=lambda y: np.interp(y,*zip(*LX))
A=lambda px,py:(2100+px/2.1,1560+py/2.1); B=lambda px,py:(2640+px/2.1,1560+(py-636)/2.1); F=lambda px,py:(380+px/1.2,1270+(py-1272)/1.2)
le={'front34 right side':('front34',A,[(1450,512),(1300,512),(1230,510),(1130,490),(1060,480),(940,485),(820,475),(700,465),(620,480),(560,510),(480,540),(400,545),(370,540)]),
 'front34 left side':('front34',B,[(240,1155),(400,1140),(500,1118),(600,1118),(700,1125),(800,1112),(880,1108),(950,1120),(1010,1150),(1070,1180),(1130,1182),(1165,1165)]),
 'front':('front',F,[(220,1482),(300,1470),(350,1440),(420,1430),(500,1428),(600,1440),(700,1450),(800,1455),(900,1455),(980,1443),(1060,1432),(1200,1432),(1280,1430),(1330,1445),(1390,1470),(1440,1475)]),
 'roll right (front34)':('front34',A,[(380,500),(330,450),(290,437),(240,460),(210,520),(205,550)]),'roll left (front34)':('front34',B,[(1180,1125),(1210,1095),(1250,1090),(1290,1120),(1312,1165),(1310,1195)]),
 'roll left (front)':('front',F,[(1455,1450),(1480,1430),(1510,1425),(1540,1450),(1550,1480)]),
 'endplate front edge right':('front34',A,[(540,165),(590,270),(610,360),(600,430),(560,480),(500,520)])}
if __name__=='__main__':
    for n,(k,f,P) in le.items(): print(n.ljust(26),[(round(q[1]),round(q[2])) for q in (hit(k,*f(*p),X) for p in P)])
    for x in (-1187,-1165,-1140): print('nose, yellow lower corners and middle, x',x,[(round(q[1]),round(q[2])) for q in (hit('front34',*A(*p),x) for p in ((1195,348),(1522,345),(1370,362)))],'front',[(round(q[1]),round(q[2])) for q in (hit('front',*F(*p),x) for p in ((738,1350),(938,1350),(840,1360)))])
    for x in (-1000,-900,-700): print('nose yellow edges higher up, x',x,[(round(q[1]),round(q[2])) for q in (hit('front34',*A(*p),x) for p in ((1145,235),(1470,235),(1150,130),(1430,130)))])
