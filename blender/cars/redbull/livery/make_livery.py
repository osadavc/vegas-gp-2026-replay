#!/usr/bin/env python3
"""Draws every livery file of the Red Bull RB22 (Las Vegas 2026) from measured positions.   uv run --with numpy --with shapely --with fonttools python make_livery.py
Positions are design-frame mm, measured on the solved photo cameras in research/cars/redbull/measure (see dossier.md). SVG conventions: blender/lib/README.md."""
import os, sys, json; HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0,HERE)
from artlib import *
BLUE,BLUE2,YEL,RED,TXR,WHT,CARB,BLK,SIL,NEON='#0e1862','#070b30','#ffb01c','#ee1c14','#e3202b','#f4f5f7','#15171b','#0c0d10','#aeb4bd','#d6f02a'
W=lambda g:Art().add(WHT,g)

# ---------------------------------------------------------------- marks
def bull_px(P): return [(1950+x/2,1040-y/2) for x,y in P]
def bull():
    """Charging bull of the engine cover, head to the left, traced from the rectified photos (measure/bull1.py, bull2.py). The hind legs below z 690 are hidden by the tyre: estimated."""
    white=smooth(bull_px([(345,32),(300,44),(255,62),(220,88),(190,122),(172,165),(158,220),(148,262),(134,318),(98,352),(76,392),(48,444),(70,480),(112,520),(134,550),(184,563),(236,545),(258,540),(300,561),(375,582),(432,604),(500,612),(560,618),(588,632),(618,664),(655,672),(712,698),(785,720),(838,720),(882,708),(916,690),(948,664),(998,656),(1016,638),(1040,592),(1042,562),(1026,538),(1000,524),(968,516),(1010,506),(1080,500),(1215,506),(1284,508),(1316,556),(1352,598),(1404,630),(1450,648),(1500,650),(1545,642),(1580,648),(1625,672),(1672,706),(1710,752),(1764,790),(1830,796),(1850,772),(1826,740),(1836,716),(1880,700),(1950,694),(2010,698),(2046,694),(2048,674),(2010,650),(1968,626),(1940,590),(1904,560),(1856,536),(1815,528),(1790,552),(1772,516),(1764,472),(1738,446),(1690,432),(1654,420),(1650,392),(1658,352),(1640,314),(1575,292),(1500,268),(1330,216),(1160,164),(990,112),(860,74),(740,46),(620,30),(480,24)]),5)
    red=smooth(bull_px([(470,36),(400,42),(330,58),(280,82),(240,108),(212,145),(198,200),(184,262),(160,345),(128,380),(104,436),(86,466),(104,478),(126,466),(148,430),(172,398),(200,388),(200,402),(180,440),(172,476),(160,500),(166,518),(142,524),(150,534),(182,528),(212,508),(238,496),(262,506),(300,532),(370,548),(420,570),(470,596),(516,604),(540,592),(548,562),(530,526),(550,512),(530,482),(506,454),(492,420),(478,394),(520,398),(570,410),(620,420),(628,408),(608,362),(598,322),(598,290),(610,282),(620,300),(636,352),(660,398),(690,414),(724,430),(720,456),(690,494),(664,534),(658,592),(640,588),(624,548),(646,500),(680,452),(668,438),(646,444),(620,484),(588,530),(590,556),(606,594),(622,630),(672,646),(730,674),(800,694),(846,692),(880,678),(928,632),(966,626),(996,570),(986,560),(920,552),(890,570),(860,618),(828,638),(780,634),(738,606),(734,578),(752,548),(800,514),(846,480),(862,444),(878,430),(888,440),(882,476),(910,484),(970,478),(1040,466),(1170,466),(1280,468),(1310,456),(1322,404),(1318,354),(1326,350),(1340,390),(1358,450),(1390,490),(1430,524),(1480,548),(1540,558),(1600,552),(1660,574),(1712,612),(1734,636),(1722,644),(1680,620),(1620,586),(1560,570),(1500,574),(1440,560),(1390,528),(1350,488),(1336,480),(1320,490),(1340,530),(1376,572),(1440,612),(1500,618),(1560,604),(1610,616),(1660,652),(1700,694),(1740,738),(1790,766),(1812,760),(1800,730),(1812,706),(1850,684),(1820,640),(1766,588),(1740,544),(1722,526),(1732,510),(1722,478),(1690,462),(1640,446),(1612,420),(1608,380),(1608,340),(1580,318),(1500,290),(1330,238),(1160,184),(990,130),(860,92),(740,64),(620,48),(540,40)]),4)
    red=red.difference(unary_union([smooth(bull_px(p),5) for p in ([(660,92),(628,98),(602,122),(598,160),(616,180),(632,148),(668,104)],[(262,206),(300,208),(366,212),(388,244),(404,270),(400,290),(380,280),(356,268),(330,286),(322,330),(304,338),(288,300),(300,262),(316,226),(300,216)])]))
    hoof=unary_union([smooth(bull_px(p),5) for p in ([(790,552),(850,552),(842,580),(826,612),(790,610),(776,590)],[(1840,572),(1866,584),(1888,604),(1886,622),(1916,626),(1914,642),(1896,650),(1866,636),(1830,592)],[(1950,662),(1974,684),(1940,686)])])
    return Art([(WHT,white,1.),(RED,unary_union([red.intersection(white),hoof]),1.)])
BULL=bull()
def bullicon(): return Art([(WHT,BULL[0][1].buffer(9),1.),(RED,BULL[1][1],1.)])
def rb_word(out=.085,fill=TXR,ol=WHT):
    t=text('Red Bull','futura',1,track=-.045,wide=.86); return Art([(ol,t.buffer(out,join_style=1),1.),(fill,t,1.)]) if out else Art([(fill,t,1.)])
def rb_logo():
    """two bulls and sun"""
    A=Art([('#ffc906',ellipse(0,0,.62,.62),1.)]); b=BULL.at(-.83,.02,w=1.72); A+=b; A+=b.map(lambda x,y:(-x,y)); return A
def mobil(one=True,o=True):
    a=text('M','avnh',1); x=a.bounds[2]+.05; oo=text('o','avnh',1); c=AF.translate(oo,x,0); x=c.bounds[2]+.06; r=AF.translate(text('bil','avnh',1),x,0); A=Art([(WHT,a,1.),(RED if o else WHT,c,1.),(WHT,r,1.)])
    if one: x=r.bounds[2]+.22; B=box(x,-.06,x+.66,1.06); A.add(WHT,B.difference(B.buffer(-.055,join_style=2))); A.add(WHT,AF.translate(text('1','avn',.78),x+.17,.11))
    return A
def gsym():
    """Gate symbol: broken ring with an inset square"""
    ring=Point(0,0).buffer(.5,quad_segs=24).difference(Point(0,0).buffer(.27,quad_segs=24)).difference(box(0,0,.6,.6)); return ring.union(box(0,0,.27,.27).difference(Point(0,0).buffer(.02)))
def gate(sym=True):
    t=text('Gate','round',1,track=-.02).buffer(.018); A=W(t)
    if sym: A=W(AF.translate(AF.scale(gsym(),1.12,1.12,origin=(0,0)),.55,.5)).off(0,0); A+=W(AF.translate(t,1.32,0))
    return A
visa=lambda:W(text('VISA','avnh',1,slant=14,wide=1.08,track=-.02))
def onepass(): d=Point(.62,.36).buffer(.72,quad_segs=24).difference(box(.52,-.02,.72,.74)); return W(d).__class__([(WHT,d,1.),(WHT,AF.translate(text('1Password','avn',1),1.62,0),1.)])
def indeed(): t=text('indeed','round',1).buffer(.02); a=LineString([(.02+.52*np.cos(t0)*1.05+.45,1.02+.5*np.sin(t0)) for t0 in np.linspace(np.pi*.98,np.pi*.32,14)]).buffer(.055); return W(t.union(a))
def att(): g=Point(.5,.5).buffer(.56,quad_segs=24); g=g.difference(unary_union([box(-.2,y,1.3,y+.07) for y in (.12,.32,.52,.72,.9)])); return Art([(WHT,g,1.),(WHT,AF.translate(text('AT&T','helv',1),1.32,0),1.)])
def tag():
    s=poly([(0,1),(0,.42),(.5,0),(1,.42),(1,1)]); i=poly([(.04,.96),(.04,.45),(.5,.055),(.96,.45),(.96,.96)]); g=i.intersection(box(0,.66,1,1)); r=i.intersection(box(0,0,1,.63))
    A=Art([(WHT,s,1.),('#0b6b4a',g,1.),('#c9152c',r,1.)]); A+=W(text('TAG','avc',1)).place(.24,.71,.76,.91); A+=W(text('HEUER','avc',1)).place(.12,.37,.88,.58); return A.map(lambda x,y:(x*1.32,y))
def ford(racing=True,ink=WHT):
    A=Art([(WHT,ellipse(0,0,1,.40),1.),('#123a9c',ellipse(0,0,.95,.355),1.)]); A+=W(text('Ford','brush',1)).at(0,.0,w=1.3); 
    if racing: A+=Art([(ink,text('RACING','avnh',1,track=.03),1.)]).at(0,-.66,w=1.75)
    return A
def rauch(): return Art([('#ffd400',Point(0,0).buffer(1,quad_segs=24),1.),('#d8121f',Point(-.1,-.12).buffer(.72,quad_segs=24),1.)])+W(text('Rauch','snell',1)).at(-.08,-.1,w=1.15)
def hardrock(): r=Point(0,0).buffer(1,quad_segs=24); return W(r.difference(r.buffer(-.09)).difference(box(-1.2,-.32,1.2,.34)))+W(text('Hard Rock','snell',1).buffer(.02)).at(0,.02,w=2.3)
def damac(): return W(text('DAMAC','avnh',1,slant=16,wide=1.35,track=.02))
def heineken(): c='#8f959c'; s=Polygon([((1 if i%2==0 else .42)*np.sin(i*np.pi/5),(1 if i%2==0 else .42)*np.cos(i*np.pi/5)) for i in range(10)]); return Art([(c,s,1.)]).at(1.7,2.25,h=1.5)+Art([(c,text('Heineken','rock',1,wide=.9),1.)]).at(1.7,.85,w=4.2)+Art([(c,text('0.0','avn',1),1.)]).at(1.7,-.45,h=.95)
def mcd(): return Art([('#ffc20e',LineString(crv([(-1,-1),(-.86,.1),(-.52,.95),(-.18,.1),(0,-.75),(.18,.1),(.52,.95),(.86,.1),(1,-1)],False)).buffer(.17,cap_style=2),1.)])
T=lambda s,f,**k:W(text(s,f,1,**k))
def digit(n):
    """pixel-style driver number, unit box, upright; the panel shears it"""
    B={'3':[(.10,.80,.90,1),(.66,.52,.90,.86),(.34,.42,.80,.60),(.70,.14,.94,.50),(.04,0,.80,.20),(.80,.72,1,.94)],'6':[(.12,.80,.92,1),(.06,.10,.30,.92),(.30,.44,.84,.62),(.70,.10,.94,.52),(.06,0,.84,.20)]}[n]; return unary_union([box(*b) for b in B])
def panel(n,m=.10):
    A=Art([(WHT,poly([(-m,-m),(1+m*.4,-m),(1+m*.4,.62),(1+m*1.6,.62),(1+m*1.6,1+m),(.02,1+m),(.02,.86),(-m,.86)]),1.),(TXR,digit(n),1.)]); return A
def onpanel(A,q):
    """map unit art to a quad: bottom-left, bottom-right, top-right, top-left"""
    q=np.array(q,float); return A.map(lambda x,y:tuple(((1-x)*(1-y)*q[0][i]+x*(1-y)*q[1][i]+x*y*q[2][i]+(1-x)*y*q[3][i]) for i in (0,1)))

# ---------------------------------------------------------------- side views. zones are drawn in x (rearward) and mirrored for the right side
rng=np.random.default_rng(22)
def jacquard(line,wid,n,lo=9,hi=26):
    """darker diamonds woven into the blue: position along a line, spread across it"""
    P=crv(line,False,20); out=[]
    for _ in range(n):
        i=rng.integers(0,len(P)); s=rng.uniform(lo,hi)*rng.uniform(.6,1); c=P[i]+rng.normal(0,wid,2)*[.4,1]; g=box(-s/2,-s/2,s/2,s/2); out.append(AF.translate(AF.rotate(g,rng.choice([20,24,28]),origin=(0,0)),*c))
    return unary_union(out)
SPLIT=[(-1300,262),(-900,262),(-700,300),(-520,372),(-300,418),(-100,446),(300,468),(900,479),(1235,484),(1310,512),(1481,438),(1616,401),(1770,354),(1961,293),(2212,236),(2435,177),(2495,208),(2470,240),(2440,318),(2600,330),(2900,345),(3100,395),(3230,470),(3360,560)]
blue=poly([*SPLIT,(3500,620),(3500,1250),(-1300,1250)])
yellow_air=poly([(1690,1250),(2330,1250),(2330,800),(2300,664),(2196,674),(2060,692),(1878,708),(1732,716),(1690,724)])
fringe=poly([(2010,700),(2060,692),(2196,674),(2210,662),(2120,650),(2030,672)])   # faint purple patch behind the yellow (rear34_left_vegas_quali_hadjar)
fin_blk=poly([(2322,1030),(2560,959),(2765,894),(2990,806),(3060,772),(3290,640),(3460,560),(3460,1250),(2322,1250)])
pin=LineString([(2322,1030),(2560,959),(2765,894),(2985,800)]).buffer(4.5)
yel_nose=poly([(-1320,263),(-1320,520),(-640,520),(-752,470),(-770,400),(-752,300),(-800,263),(-1320,263)])
duct=smooth([(1806,787),(1850,797),(1886,797),(1926,788),(1930,764),(1905,744),(1850,738),(1812,752)])
dia=jacquard([(1480,640),(1750,640),(2000,590),(2300,560),(2650,560)],34,150).union(jacquard([(2480,760),(2640,742)],22,26)).union(jacquard([(2860,720),(3050,680),(3250,610)],40,60)).union(jacquard([(250,640),(700,664)],10,24,6,14))
paint=Art([(CARB,box(-1300,0,4400,1250),1.),(BLUE,blue,1.),(BLUE2,dia.intersection(blue),.75),('#6a1650',fringe,.55),(YEL,yellow_air,1.),(CARB,fin_blk,1.),(WHT,pin,1.),(YEL,yel_nose,1.),(BLK,duct,1.)])
nosebull=Art([(WHT,BULL[0][1].buffer(7),1.),(RED,BULL[1][1],1.)]).at(-575,398,w=445,h=226,rot=17)
FINQ=[(3006,744),(3136,718),(3204,868),(3112,886)]
def side(L,which='all'):
    """which: all (nose, chassis, airbox, fin), out (outside of the sidepod, below its crest), in (engine cover and the wall behind the crest)"""
    s=1 if L else -1; m=lambda A:A if L else A.map(lambda x,y:(-x,y)); P=lambda A,x,z,**k:A.at(s*x,z,**k)
    lay=[('paint',m(paint),None)]
    if which=='in': lay.append(('carbon',m(Art([(CARB,poly([(2000,-50),(2000,300),(2150,338),(2300,346),(2600,342),(2900,352),(3100,398),(3230,470),(3360,560),(3500,560),(3500,-50)]),1.)])),None))
    if which=='out': lay.append(('carbon',m(Art([(CARB,poly([(2440,-50),(2440,176),(2470,240),(2520,320),(3500,700),(3500,-50)]),1.)])),None))
    if which!='out': lay+=[('bull',m(BULL),None),('nose_bull',m(nosebull),None)]
    q=FINQ if L else [(-FINQ[1][0],FINQ[1][1]),(-FINQ[0][0],FINQ[0][1]),(-FINQ[3][0],FINQ[3][1]),(-FINQ[2][0],FINQ[2][1])]
    if which!='out':
        for n in '36': lay.append((f'fin_number_{n}',onpanel(panel(n),q),n))
    t=Art()
    o=W(oracle(.175)); base=[(1318,474),(1574,415),(1869,322),(2053,272),(2189,237),(2330,180)] if L else [(-2345,212),(-2114,266),(-1958,308),(-1774,358),(-1609,404),(-1478,446),(-1322,500)]
    if which!='in': t+=o.along(base,146 if L else 143)
    if which!='out': t+=rb_word(.095).at(s*2522,456,w=678,h=172)
    t+=P(W(text('ROKT','arialblk',1,slant=12,wide=.92)),1652,690,w=170,h=48,rot=3*s)
    t+=P(T('CLEAR','opt',track=.06),2105,166,w=160,h=38); t+=P(T('SIEMENS','helv',track=.03),2330,158,w=176,h=28); t+=P(T('HEXAGON','avn'),2508,158,w=112,h=21)
    t+=P(T('CARLYLE','bask',track=.16),752,531,w=345,h=44); t+=P(onepass(),772,404,w=372,h=62)
    t+=P(T('FIA','avnh',slant=8),-250,352,h=44)
    if which!='out':
        c=Point(s*2045,722).buffer(48,quad_segs=24); t.add('#d07a10',c.difference(c.buffer(-2.6)),.6); t+=Art([('#d07a10',text('E','avn',1),.6)]).at(s*2045,722,h=52)
    if which=='in': t+=ford().at(s*3041,478,w=225)
    lay.append(('marks',t,None)); return lay
def tail(L):
    """crash structure: silver ORBR MP beside the rear light"""
    s=1 if L else -1; q=Art([(CARB,box(-4400,0,4400,700),1.)]); q+=Art([('#c4c9cf',text('ORBR','avn',1),1.)]).at(s*4030,372,w=104,h=34); q+=Art([('#c4c9cf',text('MP','avn',1),1.)]).at(s*4016,333,w=76,h=32); return [('tail',q,None)]
for n,L in (('L',True),('R',False)): svg(f'side_{n}.orbr_{n}.svg',tail(L),(3300,200,4400,700) if L else (-4400,200,-3300,700),'Crash structure')
svg('side_L.svg',side(True),(-1300,0,4400,1200),'RB22 left side, x to the right = rearward')
for n,L in (('L',True),('R',False)):
    for w in ('out','in'): svg(f'side_{n}.body_out.svg' if w=='out' else f'side_{n}.body_in_{n}.svg',side(L,w),(-1300,0,4400,1200) if L else (-4400,0,1300,1200),'Sidepod outside' if w=='out' else 'Engine cover and the wall behind the sidepod crest')
svg('side_R.svg',side(False),(-4400,0,1300,1200),'RB22 right side, nose to the right')

# ---------------------------------------------------------------- top (u = x, v = -y; nose to the left)
_side=side
def side(L,which='all'):
    # same pitch correction as make_spec.lev, so the marks stay on the panels they were read on
    lev=lambda x,y:(x,y+np.interp(x if L else -x,[1000,3245],[0,17])*np.clip((-y-150)/250,0,1))
    return [(n,Art(a).map(lev) if len(a) else a,d) for n,a,d in _side(L,which)]
def top():
    b=poly([(-1300,-1000),(1735,-1000),(1735,1000),(-1300,1000)]).union(box(1735,150,3400,1000)).union(box(1735,-1000,3400,-150)); A=Art([(BLUE,b,1.)])
    A.add(BLUE2,unary_union([jacquard([(1150,s*560),(1700,s*560),(2200,s*430),(2700,s*300)],50,110) for s in (1,-1)]+[jacquard([(250,s*110),(800,s*170)],16,26,6,14) for s in (1,-1)]),.75)
    yn=poly([(-1320,-200),(-1320,200),(-760,200),(-748,122),(-700,72),(-640,34),(-640,-34),(-700,-72),(-748,-122),(-760,-200)]); A.add(YEL,yn)
    for s in (1,-1):
        r=smooth([(-650,s*34),(-705,s*72),(-752,s*118),(-762,s*170),(-640,s*175),(-470,s*170),(-392,s*150),(-388,s*104),(-420,s*92),(-452,s*110),(-500,s*112),(-560,s*92),(-600,s*66)],5); A.add(WHT,r.buffer(7)); A.add(RED,r)
    up=lambda G,x,w=None,h=None:G.at(x,0,w=w,h=h,rot=-90)        # read from the front of the car
    A+=up(T('VISA','avnh',slant=10),-154,112,36); A+=up(T('INFINITE','avnm',track=.12),-181,82,9); A+=up(gate(False),-222,128,36); A+=up(att(),-259,136,30); A+=up(T('AVA','avn'),-300,60,17); A+=up(T('TRADE','avnh'),-324,150,22)
    A+=up(T('Maui Jim','brush'),-392,132,46); A+=up(T('CARLYLE','bask',track=.12),-451,140,16); A+=up(T('neat.','round'),-494,116,30); A+=up(T('PIRELLI','avnh'),-536,134,28); A+=up(mobil(),-588,132,32)
    A.add(YEL,poly([(1700,-300),(1748,-250),(1828,-262),(2020,-276),(2132,-262),(2235,-190),(2235,190),(2132,262),(2020,276),(1828,262),(1748,250),(1700,300)]).intersection(box(1735,-400,2240,400)))
    for s in (1,-1): A.add(BLK,poly([(1947,s*88),(1833,s*100),(1884,s*142)])); A+=visa().at(1592,-s*196,w=166,h=52,rot=0 if s>0 else 180); A+=T('INFINITE','avnm',track=.12).at(1575,-s*232,w=104,h=12,rot=0 if s>0 else 180)
    e=ellipse(98,0,141,146); A.add(WHT,e.difference(e.buffer(-7)))
    for x,n,w in ((-1019,1,92),): A+=ford(False).at(x,0,w=w,rot=-90)
    A.add('#b81a1a',ellipse(-1151,0,13,31)); A.add('#3c0a0a',ellipse(-1151,0,8.5,26));                 # small red ring near the tip (front34_right_vegas_race)
    A.add('#2a2320',Point(-1062,14).buffer(5)); A+=Art([('#c23a10',text('RACING','avnh',1),1.)]).at(-1046,0,w=88,h=9,rot=-90)
    A+=W(oracle()).at(640,0,w=280,h=33,rot=-90); A+=rauch().at(570,-96,w=82,rot=-90); A+=tag().at(444,0,w=208,h=150,rot=-90)
    A+=rb_logo().at(766,0,w=262,h=76,rot=90); A+=rb_word(.09).at(846,0,w=298,h=64,rot=90)
    for s,rot in ((1,0),(-1,180)):                                                                       # s=1: car's left (v < 0)
        A+=mobil().at(1110,-s*250,w=147,h=34,rot=rot); A+=damac().at(1276,-s*425,w=253,h=48,rot=rot)
        A+=gate().along([(1009,-322),(1076,-418),(1143,-510)] if s>0 else [(1143,510),(1076,418),(1009,322)],44)
    lay=[('paint',A,None)]
    for n,nm,fl in (('3','M. VERSTAPPEN',('#ae1c28','#ffffff','#21468b')),('6','I. HADJAR',('#0055a4','#ffffff','#ef4135'))):
        B=onpanel(panel(n,.09),[(6,72),(4,-80),(178,-96),(180,66)]) ; N=Art()
        w=118 if n=='3' else 84
        for s,rot in ((1,0),(-1,180)):
            N+=T(nm,'avnd').at(1138,-s*336,w=w,h=13,rot=rot)
            for i,c in enumerate(fl): N.add(c,AF.translate(box(0,0,22,5) if n=='3' else box(0,0,7.4,15),1138-s*(w/2+30)-(11),-s*336+(5-i*5-2.5 if n=='3' else -7.5)) if n=='3' else AF.translate(box(0,0,7.4,15),1138-s*(w/2+30)-11+i*7.4,-s*336-7.5))
        lay+=[(f'number_{n}',B,n),(f'name_{n}',N,n)]
    return lay
svg('top.svg',top(),(-1300,-1000,4400,1000),'RB22 from above, nose to the left, car left at the bottom')

# ---------------------------------------------------------------- front and rear
F=Art([(YEL,box(-170,222,170,520),1.),(BLK,box(-200,100,200,262),1.)]); F.add(YEL,box(-220,800,220,1120)); F+=ford(False).at(0,341,w=92); F+=Art([('#c23a10',text('RACING','avnh',1),1.)]).at(0,318,w=88,h=9); F.add('#b81a1a',ellipse(0,289,31,7.5)); F.add('#3c0a0a',ellipse(0,289,26,4.8))
svg('front.svg',[('nose',F,None)],(-1000,0,1000,1200),'RB22 from the front')
svg('rear.svg',[('rear',Art([(CARB,box(-1000,0,1000,1200),1.)]),None)],(-1000,0,1000,1200),'RB22 from behind: bare carbon')

# ---------------------------------------------------------------- wings
fw=Art([(CARB,box(-1300,-1000,-300,1000),1.)]); base=[(-1018,600),(-1040,500),(-1080,350),(-1128,200),(-1165,90),(-1175,0),(-1165,-90),(-1128,-200),(-1080,-350),(-1040,-500),(-1018,-600)]
fw+=rb_word(.075).along(base,236)
fw+=visa().along([(-655,440),(-712,312),(-765,190)],104); fw+=visa().along([(-765,-190),(-712,-312),(-655,-440)],104)
for s in (1,-1): fw+=bullicon().at(-700,s*790,w=150,rot=-90)
svg('wing_front.svg',[('fw',fw,None)],(-1300,-1000,-300,1000),'Front wing from above; words read from the front of the car')
rw=Art([(CARB,box(-700,600,700,1100),1.)]); rw+=W(oracle(.175)).along([(-486,842),(-240,822),(0,814),(240,822),(486,842)],108)
svg('wing_rear.svg',[('rw',Art(rw).map(lambda x,y:(x,y+10)),None)],(-700,600,700,1100),'Rear wing from behind (flap underside)')
rt=Art([(CARB,box(3400,-700,4300,700),1.)]); rt+=gate().at(3917,0,w=960,h=190,rot=-90)
svg('wing_rear_top.svg',[('rw',rt,None)],(3400,-700,4300,700),'Rear wing from above; "Gate" reads from the front of the car')
def can():
    A=Art([('#1f45a8',box(0,0,1,2.6),1.),('#bcc2d6',poly([(.42,2.6),(1,2.6),(1,1.5),(.1,1.5)]),1.),('#bcc2d6',poly([(0,1.5),(.18,1.5),(.62,0),(0,0)]),1.),('#d5d9e4',box(.02,2.6,.98,2.67),1.),('#a9adb8',box(.24,2.67,.5,2.96),1.),(CARB,box(.32,2.76,.42,2.88),1.)])
    A+=rb_logo().at(.46,1.44,w=.62); A+=Art([(TXR,text('Red Bull','futura',1,wide=.86),1.)]).at(.52,1.76,w=.86); return A
def ep(L,inner=False):
    s=1 if L!=inner else -1; A=Art([(CARB,box(-9000,0,9000,1200),1.)])                                  # s=+1: rearward is to the right on the drawing
    if inner:
        A+=att().at(s*-570,306,w=286,h=78); A+=can().at(s*4024,538,w=102,h=366,rot=-s*9); return A
    A.add(BLUE,poly([(s*x,z) for x,z in ((3560,757),(4112,757),(4112,940),(3560,940))])); A+=mobil().at(s*3856,860,w=474,h=108)
    A+=heineken().at(s*3905,556,w=240,h=236); A.add(BLUE,poly([(s*x,z) for x,z in ((-1100,150),(-380,150),(-380,420),(-1100,420))])); A+=mobil(False).at(s*-615,326,w=288,h=73); b=bullicon().at(-565,246,w=138); A+=b if L else b.map(lambda x,y:(-x,y))
    return A
for n,L in (('L',True),('R',False)): svg(f'endplates_{n}.svg',[('ep',ep(L),None)],(-1300,0,4400,1200) if L else (-4400,0,1300,1200),'Outer faces of the front and rear wing endplates')
svg('side_R.*endplate_L.svg',[('ep',ep(True,True),None)],(-4400,0,1300,1200),'Inner faces, left endplates, seen from the right'); svg('side_L.*endplate_R.svg',[('ep',ep(False,True),None)],(-1300,0,4400,1200),'Inner faces, right endplates, seen from the left')

# ---------------------------------------------------------------- halo, mirrors, boards, wheel covers
hr=Art([('#0b0e1f',box(1100,-400,1900,400),1.),(YEL,box(1560,-122,1900,122),1.)])
for s in (1,-1): hr+=visa().at(1592,-s*196,w=166,h=52,rot=0 if s>0 else 180); hr+=T('INFINITE','avnm',track=.12).at(1575,-s*232,w=104,h=12,rot=0 if s>0 else 180)
svg('top.headrest.svg',[('headrest',hr,None)],(1100,-400,1900,400),'Headrest from above')
hf=Art([('#0b0e1f',box(-400,600,400,900),1.)])
for s in (1,-1): hf+=W(gsym()).at(s*182,768,h=30); hf+=gate(False).at(s*182,738,w=46,h=15)
svg('front.headrest.svg',[('headrest',hf,None)],(-400,600,400,900),'Headrest front corners: Gate')
h=Art([(BLK,box(500,-500,1700,500),1.)]); h+=W(oracle()).along([(1112,-206),(1062,-146),(1024,-66)],31); h+=att().along([(1024,66),(1062,146),(1112,206)],29); h+=tag().at(1016,0,w=92,h=80,rot=90)
h+=hardrock().at(1160,-252,w=88,rot=66); h+=ford().at(1168,252,w=88,rot=-62); h+=T('AVATRADE','avnh',slant=8).along([(1450,-290),(1350,-289),(1255,-281)],25); h+=T('AVATRADE','avnh',slant=8).along([(1255,281),(1350,289),(1450,290)],25)
svg('top.halo*.svg',[('halo',h,None)],(500,-500,1700,500),'Halo from above; marks read from the cockpit')
hf=Art([(BLK,box(-500,600,500,1000),1.)]); hf+=mcd().at(0,866,w=44,h=36)
for s in (1,-1): hf+=damac().at(s*150,857,w=92,h=17,rot=-s*4)
svg('front.halo*.svg',[('halo',hf,None)],(-500,600,500,1000),'Halo from the front')
for L in (1,-1):
    n='L' if L>0 else 'R'; a=Art([(BLK,box(-1700,600,1700,1000),1.)]); a+=visa().at(L*1165,842,w=92,h=30,rot=-L*14); svg(f'side_{n}.halo_out.svg',[('halo',a,None)],(-1700,600,1700,1000),'Halo outside: VISA')
    a=Art([(BLK,box(-1700,600,1700,1000),1.),('#13269a',poly([(-L*1040,1000),(-L*1040,600),(-L*1300,600),(-L*1250,1000)]),1.)]); svg(f'side_{n}.halo_in.svg',[('halo',a,None)],(-1700,600,1700,1000),'Halo inside: blue shoulders')
a=Art([(BLK,box(-500,600,500,1000),1.)]); a+=onepass().at(0,867,w=98)
for q in (1,-1): a.add('#13269a',box(min(q*92,q*500),600,max(q*92,q*500),1000)); a+=indeed().at(q*160,863,w=52)
svg('rear.halo_in.svg',[('halo',a,None)],(-500,600,500,1000),'Halo inside, seen by the driver camera: 1Password and Indeed')
st=Art([(BLK,box(850,-600,1200,600),1.)])
for q in (1,-1): st+=T('ARMORALL','avnh',slant=6).at(1030,q*334,w=138,h=26,rot=90)
svg('top.mirror_stay_*.svg',[('stay',st,None)],(850,-600,1200,600),'Mirror stay: Armor All, read from the cockpit')
mt=Art([(BLK,box(850,-800,1200,800),1.)]); 
for s in (1,-1): mt+=visa().at(1030,s*612,w=116,h=46,rot=90); mt+=damac().at(1062,s*522,w=48,h=9,rot=90)
svg('top.mirror_[LR].svg',[('mirror',mt,None)],(850,-800,1200,800),'Mirror tops: VISA, read from the cockpit')
for L in (1,-1):
    a=Art([(CARB,box(-1700,60,1700,520),1.)]); a+=indeed().at(L*998,204,w=348,h=112); svg(f"side_{'L' if L>0 else 'R'}.board*.svg",[('boards',a,None)],(-1700,60,1700,520),'Floor boards: indeed')
def ringtext(A,r,h,a0,deg):
    """set art clockwise around the hub, tops outwards, centred on angle a0 (degrees clockwise from 12 o'clock)"""
    a,b,c,d=A.bounds(); return A.map(lambda x,y:tuple((lambda R,t:(R*np.sin(t),R*np.cos(t)))(r+(y-b)/(d-b)*h,np.radians(a0+((x-a)/(c-a)-.5)*deg))))
def arc(r0,r1,a0,a1): t=np.radians(np.linspace(a0,a1,40)); return Polygon([(r1*np.sin(q),r1*np.cos(q)) for q in t]+[(r0*np.sin(q),r0*np.cos(q)) for q in t[::-1]])
cv=Art([(BLK,Point(0,0).buffer(260,quad_segs=48),1.)])
for a in (0,180):
    # read on side_left_vegas_thu and rear34_left_vegas_quali_hadjar: two wordmarks, tops outwards; between them a broken inner line, a blue band and a shorter outer line
    cv+=ringtext(gate(),184.5,31.5,a+91,69); cv.add(WHT,arc(208.5,215.5,a-12,a+53)); cv.add('#4a80cc',arc(194.5,204.5,a-51,a+52)); cv.add(WHT,arc(184.5,190.5,a-44,a+40))
    for q in (-50.5,-47,42.5,46,49.5): cv.add(WHT,arc(184.5,190.5,a+q,a+q+2.3))
for n in 'LR': svg(f'side_{n}.cover.svg',[('cover',cv,None)],(-260,-260,260,260),'Wheel cover, origin at the hub')

# ---------------------------------------------------------------- helmets: u = azimuth (+ = driver's left), v = elevation
def pole(A,rmax=90):
    """planar art on the crown (x = driver's left, y = forward, in degrees from the crown) -> azimuth / elevation"""
    out=Art()
    for c,g,o in A:
        for sgn in (1,-1):
            q=g.intersection(box(0.001,-200,200,200) if sgn>0 else box(-200,-200,-0.001,200))
            if q.is_empty: continue
            q=transform(lambda x,y,z=None:(np.degrees(np.arctan2(np.asarray(x),np.asarray(y))),90-np.hypot(x,y)),q.segmentize(1.2)).buffer(0); out.add(c,q,o)
    return out
def cap(r): return Point(0,0).buffer(r,quad_segs=40)
glit=lambda n,cols,lo,hi,seed:[(c,unary_union([box(x,y,x+s,y+s) for x,y,s in zip(r.uniform(-180,180,n),r.uniform(lo,hi,n),r.uniform(.25,.7,n))]),.55) for c,r in [(c,np.random.default_rng(seed+i)) for i,c in enumerate(cols)]]
def lion():
    S='#d5dae2'; A=Art([('#1a469f',cap(42),1.),(S,cap(42).difference(cap(40.4)),1.),(S,cap(46).difference(cap(45)),1.)])
    A.add(S,poly([(0,14),(17,-6),(8,-6),(0,3),(-8,-6),(-17,-6)])); A.add(S,poly([(0,0),(5,-14),(12,-26),(3,-23),(0,-31),(-3,-23),(-12,-26),(-5,-14)]))
    for s in (1,-1):
        for P in ([(9,16),(20,12),(25,2),(22,-8)],[(14,24),(27,17),(33,3),(29,-13)],[(6,27),(12,31),(20,29)],[(19,-12),(25,-20),(20,-29)],[(4,17),(8,21),(13,20)]): A.add(S,LineString(crv([(s*x,y) for x,y in P],False)).buffer(1.15))
    return A
ob=lambda el0,el1,c:(c,box(-62,el0,62,el1),1.)
def h3():
    A=Art([('#0d1d58',box(-180,-60,180,90),1.)]); A+=Art(glit(900,['#2f78c8','#7fc4e8','#6b5bd0'],-55,60,3)); A+=pole(lion())
    for e in (41,37.5,20,17): 
        for s in (1,-1): A.add('#cfd5de',box(min(s*26,s*104),e,max(s*26,s*104),e+.9))
    A.add('#16257f',box(-25,24,25,54)); A+=rb_logo().at(0,45,w=33,h=10); A+=rb_word(.09).at(0,33,w=38,h=10)
    A.add('#0c1330',box(-74,12,74,23)); A+=W(oracle()).at(0,17.4,w=70,h=7.6)
    for s in (1,-1): A.add(WHT,box(min(s*39,s*62),12.4,max(s*39,s*62),22.6)); A+=Art([('#1c2a80' if c==WHT else c,g,o) for c,g,o in mobil(True,True)]).at(s*50.5,17.5,w=19.5,h=5)
    for s in (1,-1):
        A.add('#f0a818',smooth([(s*94,40),(s*128,44),(s*142,20),(s*134,-8),(s*108,-4),(s*96,14)])); b=BULL.at(0,0,w=52,h=26); A+=(b if s>0 else b.map(lambda x,y:(-x,y))).map(lambda x,y,s=s:(x+s*118,y+22)); A+=rb_word(.09).at(s*118,-8,w=70,h=17)
        A+=T('Heineken','rock',wide=.9).at(s*66,31,w=34,h=6); A+=ford().at(s*84,19,w=13,h=9); A+=T('TAG Heuer','avn').at(s*46,-19,w=22,h=3); A+=damac().at(s*70,-20,w=20,h=4); A+=T('viaplay','avnm').at(s*88,-25,w=18,h=4); A+=indeed().at(s*54,-32,w=18,h=5.5); A+=visa().at(s*72,16,w=12,h=4)
        A+=T('3','avnh',slant=10).at(s*160,-6,h=18)
    A+=gate(False).at(0,-46,w=22,h=7); A+=W(gsym()).at(0,-33,h=9); A+=T('VERSTAPPEN.COM','avnd').at(0,-18.5,w=26,h=2.2); return A
def h6():
    N,G='#d9f21c','#4fe03a'; A=Art([('#17152b',box(-180,-60,180,90),1.)]); A+=Art(glit(800,['#8c7be0','#e06bb0','#6bb8e0'],-55,70,9))
    c=Art([(G,cap(66).difference(cap(56)),1.),(N,cap(66).difference(cap(59)),1.),('#8fe620',cap(41),1.),('#c2f01e',cap(37),1.),('#b9bcd6',cap(44.2).difference(cap(43.2)),1.),('#5b4a86',cap(54).difference(cap(50)),1.)]); A+=pole(c)
    six=Art([('#10142c',text('6','avnh',1),1.)]).at(0,-2,h=32,rot=-6).map(lambda x,y:(-x,y));                 # +x is the driver's left, so lettering read from behind is flipped
    A+=pole(Art([('#6a7a1a',LineString([(23*np.cos(t)*np.cos(.5)-9*np.sin(t)*np.sin(.5),-6+23*np.cos(t)*np.sin(.5)+9*np.sin(t)*np.cos(.5)) for t in np.linspace(0,2*np.pi,60)]).buffer(.35),1.)])); A+=pole(six); r6=np.random.default_rng(6); A+=pole(Art([(c,unary_union([box(x,y,x+.55,y+.55) for x,y in zip(r6.uniform(-14,14,65),r6.uniform(-20,16,65))]).intersection(six[0][1]),1.) for c in ('#5b7cff','#ff6fb0','#e8f0ff')]))
    A.add('#120f22',box(-76,22,76,34)); A+=W(oracle()).at(0,28,w=76,h=9); A.add('#141b52',box(-40,10,40,22)); A+=rb_word(.0,TXR).at(0,16,w=44,h=9)
    A.add(G,poly([(-44,-16),(44,-16),(34,-46),(-34,-46)])); A.add(N,poly([(-40,-30),(40,-30),(34,-46),(-34,-46)]))
    for s in (1,-1):
        b=BULL.at(0,0,w=50,h=26); A+=(b if s>0 else b.map(lambda x,y:(-x,y))).map(lambda x,y,s=s:(x+s*108,y+14)); A.add('#f0a818',smooth([(s*78,20),(s*90,26),(s*92,8),(s*82,4)])); A+=rb_word(.09).at(s*104,-12,w=66,h=16); A+=damac().at(s*58,-20,w=20,h=4); A+=indeed().at(s*54,-32,w=16,h=5)
        A.add(N,poly([(s*70,-38),(s*140,-30),(s*180,-34),(s*180,-46),(s*130,-46),(s*72,-50)])); A.add(G,poly([(s*70,-46),(s*180,-42),(s*180,-50),(s*72,-54)])); A+=W(text('E=mc²  F=ma  v=s/t','avnm',1)).at(s*154,6,w=44,h=4)
    A+=gate(False).at(0,-52,w=18,h=5); return A
svg('helmet_3.svg',[('h',h3(),None)],(-180,-60,180,90),'Verstappen, Las Vegas 2026',dp=2,tol=.03); svg('helmet_6.svg',[('h',h6(),None)],(-180,-60,180,90),'Hadjar, Las Vegas 2026',dp=2,tol=.03)

json.dump({'base':BLUE,'drivers':{'3':{'code':'VER'},'6':{'code':'HAD'}},
 'parts':{'body_out':{'general':True},'body_in_L':{'general':True,'views':['side_L','top','front','rear']},'body_in_R':{'general':True,'views':['side_R','top','front','rear']},'orbr_*':{'base':CARB},'light_frame':{'base':NEON,'views':[]},'halo':{'base':BLK},'halo_in':{'base':BLK},'halo_out':{'base':BLK},'mirror_stay_*':{'base':BLK},'halo_winglet*':{'base':BLK,'views':[]},'headrest':{'base':'#0b0e1f'},'mirror_*':{'base':BLK},'board*':{'base':CARB},'fw_footplate_*':{'base':CARB,'views':[]},'fw*':{'base':CARB},'rw*':{'base':CARB},'inlet_lip_*':{'base':CARB,'views':[]},'cover':{'base':BLK},'tail':{'base':CARB},'suspension':{'base':CARB,'views':[]},'fin':{'base':CARB}},
 'bias':{k:{'side_L':2.4,'side_R':2.4,'front':.8,'rear':.7} for k in ('body_out','body_in_*')},
 'finish':{BLUE:[.30,.85],BLUE2:[.36,.80],YEL:[.3,0.],RED:[.3,0.],TXR:[.3,0.],WHT:[.35,0.],CARB:[.5,.0],BLK:[.55,0.]},'decals':[]},open('livery.json','w'),indent=1)
print('written',len([f for f in os.listdir('.') if f.endswith('.svg')]),'svg')
