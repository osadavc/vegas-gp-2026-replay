#!/usr/bin/env python3
"""Writes the Mercedes W17 (Las Vegas 2026) livery SVGs. Standard library only: python3 gen_livery.py
1 SVG unit = 1 mm of the design frame (x rearward from the front axle, y left, z up). Art positions were read from the
Las Vegas 2026 qualifying video (right side t=370.2 s, left side t=378.6 s), checked against long-lens race photos.
marks.json holds sponsor marks as outlines, height normalised to 100. Every element carries data-finish (see FINISH).
Projections: side_L x'=x, side_R x'=-x, top x'=x y'=y (seen from above, nose left, car's left side at the bottom),
front x'=y, rear x'=-y; in all upright views y'=-z. File names follow blender/lib/README.md. Files starting with _ are sources that are not baked:
_helmet_<n>.svg (wrap + crown panels) becomes helmet_<n>.png through helmets.py."""
import glob,json,math,os
D=os.path.dirname(os.path.abspath(__file__)); M=json.load(open(D+'/marks.json'))
C=dict(black='#08090B',carbon='#17181A',silver='#C4C6C8',teal='#00C29C',white='#F1F1EE',ink='#0B0B0D',red='#E4382B',yellow='#E4F01E',grey='#6E7073',
       ms_r='#F25022',ms_g='#7FBA00',ms_b='#00A4EF',ms_y='#FFB900')
FINISH=dict(black='gloss',carbon='satin-carbon',silver='metallic-satin',teal='gloss',white='decal-gloss',ink='decal-gloss',red='decal-gloss',yellow='fluorescent',grey='decal-gloss')
n=lambda v:('%.1f'%v).rstrip('0').rstrip('.')
class Sheet:
    def __init__(s,name,x0,y0,w,h,bg='black'):
        s.name,s.box,s.o=name,(x0,y0,w,h),[]
        if bg: s.o.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="{C.get(bg,bg)}" data-finish="{FINISH.get(bg,"decal-gloss")}"/>')
        s.T=lambda p:p
    def f(s,c): return f'fill="{C.get(c,c)}" data-finish="{FINISH.get(c,"decal-gloss")}"'
    def path(s,pts,c,close=True,smooth=False,key=0,id=None,op=None):
        P=[s.T(p) for p in pts]; N=len(P); q=lambda p:n(p[0])+' '+n(p[1])
        if smooth:   # points tagged with a third value are corners
            mid=lambda a,b:((a[0]+b[0])/2,(a[1]+b[1])/2); d='M'+q(mid(P[-1],P[0]))
            for i,p in enumerate(P):
                m=mid(p,P[(i+1)%N]); d+=('L'+q(p)+'L'+q(m)) if len(pts[i])>2 else ('Q'+q(p)+' '+q(m))
            d+='Z'
        else: d='M'+'L'.join(q(p) for p in P)+'Z'
        k=f' stroke="{C["ink"]}" stroke-width="{key*2}" stroke-linejoin="round" paint-order="stroke"' if key else ''
        s.o.append(f'<path{" id=%r"%id if id else ""} d="{d}" {s.f(c)}{k}{f" opacity=%r"%str(op) if op else ""}/>'.replace("'",'"'))
    def line(s,pts,c,w): 
        s.o.append(f'<path d="M{"L".join(n(a)+" "+n(b) for a,b in map(s.T,pts))}" fill="none" stroke="{C.get(c,c)}" stroke-width="{n(w)}" stroke-linecap="round" stroke-linejoin="round" data-finish="{FINISH.get(c,"decal-gloss")}"/>')
    def ring(s,x,y,r,w,c,fill='none'): X,Y=s.T((x,y)); s.o.append(f'<circle cx="{n(X)}" cy="{n(Y)}" r="{n(r)}" fill="{C.get(fill,fill)}" stroke="{C.get(c,c)}" stroke-width="{n(w)}" data-finish="{FINISH.get(c,"decal-gloss")}"/>')
    def dot(s,x,y,r,c): X,Y=s.T((x,y)); s.o.append(f'<circle cx="{n(X)}" cy="{n(Y)}" r="{n(r)}" {s.f(c)}/>')
    def mark(s,m,x,y,w=None,h=None,c='white',rot=0,skew=0,key=0,base='silver',id=None):
        """centre at (x,y) in design units; rot in screen degrees (clockwise positive)"""
        m0=m; m=M[m]; k=(w/m['w']) if w else h/100; ky=(h/100) if h else k; X,Y=s.T((x,y))
        t=f'translate({n(X)} {n(Y)})'+(f' rotate({n(rot)})' if rot else '')+(f' skewX({n(skew)})' if skew else '')+f' scale({k:.4f} {ky:.4f}) translate({n(-m["w"]/2)} -50)'
        r='' if m.get('rule') else ' fill-rule="evenodd"'
        s.o.append(f'<g id="{id or m0}" transform="{t}">')
        if 'layers' in m:
            for a,d in m['layers']: s.o.append(f'<path d="{d}" fill-rule="evenodd" {s.f(c if a=="ink" else base)}/>')
        else:
            kk=f' stroke="{C["ink"]}" stroke-width="{n(2*key/k)}" stroke-linejoin="round" paint-order="stroke"' if key else ''
            s.o.append(f'<path d="{m["d"]}"{r} {s.f(c)}{kk}/>')
        s.o.append('</g>')
    def star(s,x,y,r,c,ring=0,rot=0,inner=.155):
        X,Y=s.T((x,y)); p=[]
        for i in range(6):
            a=math.radians(rot-90+60*i); R=r if i%2==0 else r*inner; p.append((X+R*math.cos(a),Y+R*math.sin(a)))
        s.o.append(f'<path d="M{"L".join(n(a)+" "+n(b) for a,b in p)}Z" {s.f(c)}/>')
        if ring: s.o.append(f'<circle cx="{n(X)}" cy="{n(Y)}" r="{n(r*1.02)}" fill="none" stroke="{C[c]}" stroke-width="{n(ring)}" data-finish="{FINISH[c]}"/>')
    def ms(s,x,y,size,rot=0,mono=None):
        X,Y=s.T((x,y)); a=size*.47; g=size*.53
        s.o.append(f'<g id="microsoft_squares" transform="translate({n(X)} {n(Y)}) rotate({n(rot)}) translate({n(-size/2)} {n(-size/2)})">'+''.join(f'<rect x="{n(i*g)}" y="{n(j*g)}" width="{n(a)}" height="{n(a)}" fill="{C[k]}" data-finish="decal-gloss"/>' for i,j,k in((0,0,'ms_r'),(1,0,'ms_g'),(0,1,'ms_b'),(1,1,'ms_y')))+'</g>')
    def solera(s,x,y,w,c='white',rot=0):
        m=M['solera']; sub=[t+'Z' for t in m['d'].split('Z') if t]; fx=lambda t:float(t[1:].split()[0]); ic=''.join(t for t in sub if fx(t)<131); tx=''.join(t for t in sub if fx(t)>=131)
        tot=732.7+138; k=w/tot; X,Y=s.T((x,y))
        s.o.append(f'<g id="solera" transform="translate({n(X)} {n(Y)}) rotate({n(rot)}) scale({k:.4f}) translate({n(-tot/2)} -50)" {s.f(c)} fill-rule="evenodd"><path d="{ic}"/><path d="{tx}"/><path transform="translate({tot} 0) scale(-1 1)" d="{ic}"/></g>')
    def drop(s,x,y,h,rot=0,flip=False,edge='white'):
        """Petronas drop, tip up and to the right; h = height without the white edge"""
        X,Y=s.T((x,y)); k=h/100
        s.o.append(f'<g id="petronas_drop" transform="translate({n(X)} {n(Y)}) rotate({n(rot)}) scale({-k if flip else k:.4f} {k:.4f}) translate(-42 -50)">'
          f'<path d="M36 0H90L62 40A36 36 0 1 1 5 46Z" fill="{C[edge]}" stroke="{C[edge]}" stroke-width="7" stroke-linejoin="round"/>'
          f'<path d="M36 0H90L60 42A34 34 0 1 1 6 45Z" {s.f("teal")}/><path d="M42 9H75L57 34Z" {s.f(edge)}/><path d="M38 16L58 49A25 25 0 1 1 15 49Z" {s.f(edge)}/><circle cx="36.500" cy="66" r="18.500" {s.f("teal")}/></g>')
    def raw(s,t): s.o.append(t)
    def save(s,guides=''):
        x,y,w,h=s.box; open(f'{D}/{s.name}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}" width="{w}mm" height="{h}mm">\n'+'\n'.join(s.o)+(f'\n<g id="guides" display="none" fill="none" stroke="#f0f" stroke-width="3">{guides}</g>' if guides else '')+'\n</svg>\n')
K=1
for f in glob.glob(D+'/*.svg'): os.remove(f)
# ---------------------------------------------------------------- side views. (x,z); a third value marks a corner
TEAL_POD=[(1290,640,K),(1420,628),(1452,597),(1487,560),(1522,512),(1562,466),(1608,436),(1667,424),(1827,413),(1920,400),(2053,382),(2187,360),(2320,345),(2453,340),(2627,349),(2752,356,K),(2640,322),(2513,315),(2330,315),(2150,324),(1960,334),(1780,347),(1667,358),(1573,374),(1487,404),(1433,447),(1393,500),(1360,547),(1318,600)]
POD=dict(
 A=[(1440,618,K),(1500,612),(1590,590),(1690,543),(1765,498),(1808,455),(1832,424,K),(1800,416),(1720,424),(1640,434),(1600,446),(1560,480),(1520,528),(1478,582)],
 B=[(1560,627,K),(1680,630),(1790,618),(1838,575),(1862,535),(1925,482),(2000,430),(2052,390,K),(1960,399),(1868,411,K),(1838,455),(1790,508),(1715,556),(1630,597)],
 C=[(1862,612),(1895,612),(2000,612),(2050,595),(2085,560),(2150,485),(2222,392),(2255,350,K),(2180,362),(2098,382,K),(2055,420),(1985,480),(1915,555)],
 D=[(2135,592),(2160,592),(2240,588),(2285,560),(2350,475),(2420,382),(2443,352,K),(2400,352),(2345,357),(2300,395),(2220,500),(2150,575)],
 E=[(2365,573),(2385,573),(2440,570),(2472,548),(2530,475),(2600,390),(2612,366),(2590,361),(2538,360),(2500,390),(2440,475),(2375,555)])
NOSE_TEAL=[(-1022,331,K),(-907,364),(-733,414),(-467,503),(-300,543),(-120,578),(0,602),(173,634),(350,655),(533,667),(733,671),(787,661),(829,628,K),(700,625),(533,618),(350,611),(213,600),(0,565),(-120,543),(-313,502),(-467,466),(-733,387),(-907,336)]
CHASSIS_SILVER=[(-847,356,K),(-733,380),(-467,459),(-313,495),(-120,536),(0,558),(213,592),(350,604),(533,610),(700,615),(813,614),(862,598),(945,512,K),(507,506),(333,506),(120,490),(-60,480),(-373,436),(-600,393)]
NOSE_TOP=[(-1205,262),(-1190,274),(-1155,293),(-1099,324),(-1042,350),(-985,378),(-872,426),(-758,458),(-644,488),(-530,515),(-415,543),(-300,567),(-200,589),(-90,612),(18,631),(157,645),(388,660),(620,680),(760,690),(960,690),(1080,668),(1290,650)]
STARS=[(2531,884,22),(2614,884,13),(2707,846,21),(2629,834,31),(2814,790,31),(2724,768,33),(2624,752,33),(2907,736,26),(2821,712,34),(2729,692,29),(2624,670,24),(2543,649,17),(3003,680,29),(2925,662,30),(2829,655,31),(2757,619,21),(3029,623,31),(2900,602,18),(3103,640,21),(3193,633,13),(2620,612,20),(2700,590,20),(2545,600,16)]
def side(S):
    L=S=='L'; s=Sheet('side_'+S,-1300 if L else -4400,-1200,5700,1200); g=1 if L else -1; s.T=lambda p:(g*p[0],-p[1])
    P=lambda *a,**k:s.path(*a,**k)
    # bare carbon: lower chassis, undercut, floor, boards
    P([(-1240,228),(-1180,205),(-850,250),(-385,300),(300,262),(1250,300),(1250,520),(945,508),(507,502),(333,502),(-60,470),(-373,430),(-847,350),(-1100,300)],'carbon',id='chassis_carbon')
    P([(620,60),(3400,60),(3400,150),(2690,165),(1720,152),(1370,207),(1250,250),(640,250)],'carbon',id='floor_carbon')
    P([(655,60),(674,470),(760,470),(1050,372),(1250,262),(1330,150),(1330,60)],'carbon',id='floor_board')
    # silver nose and chassis top as seen from the side, then the teal line and the lower silver panel
    P(NOSE_TOP+[(1290,630),(1000,632),(840,650),(820,690),(700,680),(533,674),(350,662),(173,641),(0,609),(-120,585),(-300,550),(-467,510),(-733,421),(-1022,337),(-1150,275)],'silver',id='nose_top_silver')
    P(NOSE_TEAL,'teal',smooth=True,key=4,id='nose_teal'); P(CHASSIS_SILVER,'silver',id='chassis_silver')
    for k,v in POD.items(): P(v,'silver',smooth=True,id='pod_silver_'+k)
    P(TEAL_POD,'teal',smooth=True,key=4,id='pod_teal')
    # marks, mirrored in place, always reading left to right
    r=lambda a:g*a
    s.mark('petronas',2135,293,w=735,key=4,rot=r(.6)); s.mark('teamviewer',1917,682,w=500,rot=r(1))
    ic,wd=(1905,2125) if L else (2302,2063)
    if L: s.ms(1910,932,86); s.mark('microsoft_word',2145,934,w=332)
    else: s.ms(2304,935,86); s.mark('microsoft_word',2065,934,w=332)
    s.solera(2366,785,376); s.mark('amg',664,556,w=338,c='ink',rot=r(1))
    sx=lambda a,b,w0,w1:(a,b)
    if L: s.mark('snapdragon_icon',610,455,h=62); s.mark('snapdragon_word',780,455,w=262)
    else: s.mark('snapdragon_icon',878,455,h=62); s.mark('snapdragon_word',702,455,w=262)
    s.mark('einhell_word',-662,392,w=268,rot=r(-12)); s.mark('fia',-395,335,w=84); s.ring(-395,335,56,4,'white')
    s.mark('mercedes_benz',3105,560,w=230,rot=r(4),c='grey')
    for x,z,q in STARS: s.star(x,z,q*1.65,'white')
    s.path([(1788,1000),(1806,1012),(1822,1006),(1840,880),(1850,850),(1838,850),(1822,880)],'teal',id='airbox_lip')
    gd=''.join(f'<circle cx="{n(g*x)}" cy="{-R}" r="{R}"/>' for x,R in((0,352.5),(3400,355)))
    top=[(-1244,235)]+NOSE_TOP[:19]+[(1100,905),(1500,860),(1790,860),(1806,1010),(1860,1020),(2240,1020),(2391,1010),(2508,992),(2624,970),(2858,930),(3091,900),(3262,876),(3301,709)]
    gd+=f'<path d="M{"L".join(n(g*a)+" "+n(-b) for a,b in top)}"/>'; s.save(gd)
def halo_side(S):
    g=1 if S=='L' else -1; s=Sheet('side_%s.halo'%S,650 if S=='L' else -1700,-1000,1050,400); s.T=lambda p:(g*p[0],-p[1]); r=lambda a:g*a
    s.mark('nu',884,738,w=98); s.mark('amd',1532,800,w=160,rot=r(9)); s.mark('crowdstrike',1330,858,w=230,rot=r(6)); s.save()
def mirror_side(S):   # inner and outer ends: black with the Petronas drop towards the driver
    for part,view in (('mirror_L','side_R'),('mirror_R','side_L')):
        g=1 if view=='side_L' else -1; s=Sheet(f'{view}.{part}',950 if g>0 else -1250,-800,300,150); s.T=lambda p:(g*p[0],-p[1]); s.drop(1060,722,44); s.save()
def board(S):
    g=1 if S=='L' else -1; s=Sheet(f'side_{S}.board_{S}',600 if g>0 else -1400,-520,800,500,'carbon'); s.T=lambda p:(g*p[0],-p[1]); s.mark('signify',898,276,w=290); s.save()
board('L'); board('R')
side('L'); side('R'); halo_side('L'); halo_side('R'); mirror_side('L')
# ---------------------------------------------------------------- top (x,|y|)
def sym(s,pts,c,**k):
    i=k.pop('id',None)
    for q in(1,-1): s.path([(p[0],q*p[1])+tuple(p[2:]) for p in pts],c,id=(i+('_L' if q>0 else '_R')) if i else None,**k)
HW=[(-1232,0),(-1222,38),(-1190,62),(-1150,77),(-1026,99),(-791,114),(-563,126),(-318,138),(-50,146),(97,162),(214,173),(430,190),(690,217),(790,231),(930,250)]
s=Sheet('top',-1300,-1000,5700,2000); s.T=lambda p:p
inn=[(x,max(0,y-9)) for x,y in HW]; s.path([(x+10,y) for x,y in inn]+[(985,262),(988,206),(1088,206),(1088,300),(1088,-300),(1088,-206),(988,-206),(985,-262)]+[(x+10,-y) for x,y in inn[::-1]],'silver',id='nose_silver')
sym(s,[(-1022,96),(-563,122),(-50,142),(214,169),(690,213),(829,228),(829,234),(690,222),(214,177),(-50,150),(-563,130),(-1022,100)],'teal',id='nose_teal_line')
sym(s,[(1062,410,K),(1180,412),(1262,438),(1350,530),(1470,650),(1580,712,K),(1430,712),(1330,695),(1250,625),(1180,540),(1120,470)],'teal',smooth=True,key=4,id='pod_teal')
sym(s,[(1088,186),(1180,196),(1262,204),(1300,212),(1340,266),(1380,314),(1420,340),(1500,392),(1600,520),(1720,630),(1822,706,K),(1600,712),(1480,648),(1360,520),(1268,428),(1180,402),(1088,400,K)],'silver',id='pod_silver_A')
sym(s,[(1525,372,K),(1610,378),(1720,418),(1860,476),(1960,560),(2070,690,K),(1880,712,K),(1720,590),(1600,470)],'silver',smooth=True,id='pod_silver_B')
sym(s,[(1862,405),(1985,410),(2080,448),(2170,530),(2262,604,K),(2130,628,K),(2020,540),(1930,470)],'silver',smooth=True,id='pod_silver_C')
sym(s,[(2135,396),(2250,398),(2310,430),(2442,538),(2420,556),(2330,566),(2280,535),(2180,445)],'silver',smooth=True,id='pod_silver_D')
sym(s,[(2360,376),(2460,376),(2505,405),(2608,490),(2580,506),(2515,508),(2430,435)],'silver',smooth=True,id='pod_silver_E')
sym(s,[(1880,716,K),(2070,697),(2262,612),(2440,560),(2600,503),(2745,432,K),(2600,540),(2400,625),(2180,690)],'teal',id='pod_teal_tail')
s.path([(842,-13),(842,13),(966,24),(966,-24)],'black',id='strut_foot'); s.path([(962,0),(970,-70),(992,-110),(1030,-156),(1090,-181),(1180,-194),(1262,-202),(1300,-212),(1340,-266),(1380,-314),(1430,-345),(1500,-388),(1780,-330),(1780,330),(1500,388),(1430,345),(1380,314),(1340,266),(1300,212),(1262,202),(1180,194),(1090,181),(1030,156),(992,110),(970,70)],'black',smooth=True,id='cockpit_surround')
UP=90   # marks on the nose read from the front: top of the letters towards the rear
s.star(-1142,0,46,'ink',ring=5,rot=90); s.mark('sap',-1015,0,w=100,c='ink',rot=UP); s.dot(-985,0,8,'yellow'); s.mark('akkodis',-928,0,w=128,c='ink',rot=UP)
s.mark('pirelli',-856,0,w=112,c='ink',rot=UP); s.mark('ineos',-775,0,w=126,c='ink',rot=UP); s.mark('crowdstrike_plain',-690,0,w=128,c='ink',rot=UP); s.mark('falcon',-625,0,w=95,c='ink',rot=UP)
s.drop(-178,0,185,rot=UP); s.raw('<g id="number_slot" data-note="number63 for Russell, number12 for Antonelli: show one">')
s.raw('<g data-driver="63">'); s.mark('num63',120,0,w=236,h=169,c='ink',rot=UP,id='number63'); s.raw('</g><g data-driver="12">'); s.mark('num12',120,0,w=206,h=169,c='ink',rot=UP,id='number12'); s.raw('</g></g>')
s.mark('syntium',322,0,w=228,c='ink',rot=UP); s.mark('petronas',398,0,w=224,c='ink',rot=UP); s.path([(470,-58),(610,-58),(622,-44),(622,44),(610,58),(470,58),(458,44),(458,-44)],'silver',id='camera_hatch'); s.dot(530,0,13,'black')
s.raw('<g id="round_sticker" data-finish="decal-gloss"><circle cx="664" cy="-92" r="27" fill="#F6C62B"/><path d="M664 -119A27 27 0 0 1 664 -65Z" fill="#E4382B"/><circle cx="664" cy="-92" r="9" fill="#fff"/></g>')
for q in(1,-1):
    s.mark('teamviewer',1200,q*240,w=168,c='ink',rot=188 if q>0 else -8); s.mark('signify',1358,q*232,w=112,rot=(238 if q>0 else -58))
    s.ring(2010,q*158,54,6,'red'); s.mark('ebiz',2010,q*158,h=58,c='red',rot=0 if q>0 else 180); s.path([(1770,q*150),(1800,q*146),(1786,q*160)],'red')
s.save()
# parts of their own: halo, mirrors and the mirror fairings, read from the T-camera (letters point forward) unless noted
DN=-90; WB_Z=677   # height of the badge on the wheel's top edge
# the front band is 138 mm deep: star and teal on top, CROWDSTRIKE on the rear shoulder, Snapdragon on the rear face (z 830-892)
s=Sheet('top.halo*',650,-450,1250,900); s.T=lambda p:p
s.path([(1118,0),(1124,60),(1140,112),(1164,150),(1180,134),(1172,88),(1158,0),(1172,-88),(1180,-134),(1164,-150),(1140,-112),(1124,-60)],'teal',smooth=True,id='halo_teal')
s.star(1080,0,19,'white',ring=2.5,rot=90)
for q in(1,-1): s.mark('ineos',1414,q*274,w=72,rot=189 if q>0 else -9)
s.mark('marriott',1530,286,w=94,rot=183); s.save()
s=Sheet('side_L.halo_in',1300,-950,400,250); s.T=lambda p:(p[0],-p[1]); s.mark('vercel',1484,802,w=75,c='grey',rot=13); s.path([(1420,812),(1430,828),(1438,808)],'grey'); s.save()
s=Sheet('decal_crowdstrike_halo',-97,-19,194,38,None); s.mark('crowdstrike',0,0,w=188); s.save()
s=Sheet('rear.halo*',-450,-950,900,300); s.T=lambda p:(-p[0],-p[1])
s.mark('crowdstrike',0,879.5,w=146,h=11.5); s.mark('snapdragon',8,852,w=130,h=22); s.save()
s=Sheet('top.mirror_[LR]',950,-750,300,1500,'teal'); s.T=lambda p:p
for q in(1,-1): s.path([(980,q*468),(1090,q*468),(1090,q*481),(980,q*481)],'black'); s.path([(1000,q*686),(1160,q*686),(1160,q*700),(1000,q*700)],'black')
s.save()
s=Sheet('top.nu_stay_*',900,-560,260,1120,'carbon'); s.T=lambda p:p
for q in(1,-1): s.mark('nu',1032,q*262,w=78,rot=DN)
s.save()
s=Sheet('rear.mirror_[LR]',-750,-800,1500,160,'teal'); s.T=lambda p:(-p[0],-p[1])
for q in(1,-1): s.path([(q*468,800),(q*482,800),(q*482,640),(q*468,640)],'black'); s.path([(q*684,800),(q*700,800),(q*700,640),(q*684,640)],'black'); s.path([(q*468,698),(q*700,665),(q*700,640),(q*468,640)],'black')
s.save()
# lower half of the mirror glass: reflection of our own teal pod with its dark edge
s=Sheet('rear.mirror_glass_*',-750,-800,1500,160,'#12b79f'); s.T=lambda p:(-p[0],-p[1])
for q in(1,-1): s.path([(q*640,725),(q*628,725),(q*606,655),(q*622,655)],'#0b2b29')
s.save()
s=Sheet('front.mirror_*',-750,-800,1500,160,'black'); s.T=lambda p:(p[0],-p[1])
for q in(1,-1): s.path([(q*470,746),(q*700,732),(q*700,760),(q*470,770)],'teal'); s.mark('petronas',q*582,716,w=132,rot=q*3)
s.save()
s=Sheet('rear.wheel_badge',-80,-760,160,140,'#101113'); s.T=lambda p:(-p[0],-p[1]);
s.raw(''.join(f'<rect x="{-44+dx}" y="{-WB_Z-6+dy}" width="5.4" height="5.4" fill="{c}"/>' for dx,dy,c in((0,0,'#F25022'),(6,0,'#7FBA00'),(0,6,'#00A4EF'),(6,6,'#FFB900')))); s.mark('microsoft_word',-8,WB_Z,w=66); s.save()
# ---------------------------------------------------------------- front (y,z)
s=Sheet('front',-1000,-1200,2000,1200); s.T=lambda p:(p[0],-p[1])
def f3(tab,x):
    for (a,b),(c,d) in zip(tab,tab[1:]):
        if a<=x<=c: return b+(d-b)*(x-a)/(c-a)
    return tab[-1][1] if x>tab[-1][0] else tab[0][1]
top=NOSE_TEAL[:13]; up=[(f3(HW,x),z) for x,z,*_ in top]; lo=[(f3(HW,x),z) for x,z,*_ in NOSE_TEAL[:12:-1]]
s.path([(-52,262),(-70,290)]+[(-a,b) for a,b in up]+[(-222,690),(222,690)]+up[::-1]+[(70,290),(52,262)],'silver',id='nose_silver')
sym2=lambda pts,c,**k:[s.path([(q*p[0],p[1])+tuple(p[2:]) for p in pts],c,**k) for q in(1,-1)]
sym2(up+lo[::-1],'teal',id='nose_teal',key=3)
sym2([(238,640),(540,640),(640,632),(700,602),(712,560),(705,520),(690,560),(660,598),(560,614),(430,618),(300,616)],'teal',id='pod_lip'); sym2([(245,600),(490,612),(565,612),(580,592),(568,566),(505,546),(412,518),(333,476),(289,446),(245,470)],'#030304',id='inlet')
s.path([(-112,868),(-122,905),(-112,950),(-75,985),(0,996),(75,985),(112,950),(122,905),(112,868)],'teal',smooth=True,id='airbox_ring'); s.path([(-104,872),(-113,905),(-103,945),(-70,976),(0,986),(70,976),(103,945),(113,905),(104,872)],'#030304',smooth=True,id='airbox_hole')
s.save()
s=Sheet('decal_g42',-42,-25,84,50,None); s.mark('g42',0,0,w=80); s.save()
# ---------------------------------------------------------------- rear (-y,z)
s=Sheet('rear',-1000,-1200,2000,1200); s.T=lambda p:(-p[0],-p[1])
s.path([(75,425),(-75,425),(-75,285),(75,285)],'carbon',id='crash_structure'); s.path([(52,410),(-52,410),(-52,300),(52,300)],'yellow',id='rear_light_frame'); s.path([(32,394),(-32,394),(-32,316),(32,316)],'#2A0506',id='rear_light')
s.path([(-770,60),(-770,110),(-560,230),(560,230),(770,110),(770,60)],'carbon',id='diffuser')
for q in(1,-1): s.path([(q*575,930),(q*567,930),(q*567,755),(q*575,755)],'#2A0506',id='ep_light')
s.save()
s=Sheet('rear.rear_frame',-60,-450,120,190,None); s.T=lambda p:(-p[0],-p[1]); s.path([(-36,418),(36,418),(36,294),(-36,294)],'#8b8f93'); s.save()
# ---------------------------------------------------------------- wings
P={}
s=Sheet('wing_front',-1300,-950,1000,1900,None); s.T=lambda p:p   # plan seen from above: (x,y)
LE=[(0,-1240),(100,-1230),(260,-1176),(400,-1125),(510,-1079),(606,-1025),(670,-985)]; G1=[(0,-1035),(117,-1019),(320,-962),(558,-884),(670,-850)]; G2=[(0,-920),(122,-888),(257,-837),(483,-745),(562,-721),(670,-690)]; TE=[(0,-860),(125,-823),(271,-755),(419,-651),(520,-594),(604,-572),(670,-560)]
def band(a,b,c,i): s.path([(x,y) for y,x in a]+[(x,y) for y,x in b[::-1]]+[(x,-y) for y,x in b]+[(x,-y) for y,x in a[::-1]],c,id=i)
band(LE,G1,'black','mainplane'); band([(y,x+10) for y,x in G1],G2,'black','flap_2'); band([(y,x+10) for y,x in G2],TE,'carbon','flap_3')
for q in(1,-1):
    s.path([(-985,q*672),(-1040,q*690),(-980,q*760),(-937,q*860),(-900,q*890),(-386,q*890),(-376,q*672)],'carbon',id='footplate_'+('L' if q>0 else 'R'))
    s.path([(-830,q*612),(-700,q*600),(-566,q*604),(-566,q*648),(-700,q*642),(-790,q*640)],'teal',id='flap_teal')
    s.mark('teamviewer',-1062,q*318,w=430,rot=90+q*-21); s.mark('syntium',-846,q*425,w=200,rot=90+q*-21); s.mark('petronas',-752,q*402,w=225,rot=90+q*-22)
s.save()
s=Sheet('top.rw0',3500,-620,560,1240); s.T=lambda p:p
for q in(1,-1): s.path([(3640,q*478),(3700,q*508),(3960,q*508),(3960,q*476),(3700,q*476)],'teal',id='teal')
s.save()
s=Sheet('front.rw[12]',-620,-1000,1240,220); s.T=lambda p:(p[0],-p[1]); s.mark('petronas',0,904,w=800,h=45)
for q in(1,-1): s.path([(q*476,1000),(q*508,1000),(q*508,790),(q*476,790)],'teal',id='teal')
s.save()
s=Sheet('wing_rear',-620,-1000,1240,280); s.T=lambda p:(-p[0],-p[1]); s.mark('crowdstrike',0,884,w=860,h=195); s.save()
# ---------------------------------------------------------------- endplates: 8 panels
def endplates(name,view,outer):
    g=1 if view=='side_L' else -1; s=Sheet(name,-1100 if g>0 else -4200,-1000,5300,1000); s.T=lambda p:(g*p[0],-p[1])
    if outer:
        s.mark('iwc',-594,322,w=222); s.mark('crowdstrike',3862,857,w=470); s.solera(3868,751,440); s.mark('petronas',3903,452,w=178,h=24); s.mark('primax',3903,424,w=178,h=27)
        if g<0: s.ms(-719,169,68); s.mark('microsoft_word',-886,172,w=236)
        else: s.ms(-969,169,68); s.mark('microsoft_word',-802,172,w=236)
    else: s.mark('ineos',-690,290,w=250); s.drop(3945,610,170,rot=-12)
    s.save()
endplates('endplates_L','side_L',True); endplates('endplates_R','side_R',True); endplates('side_R.*endplate_L','side_R',False); endplates('side_L.*endplate_R','side_L',False)
# ---------------------------------------------------------------- helmets: wrap (azimuth, elevation) + crown (seen from above, visor at the bottom)
KD=880/360   # mm per degree on a 140 mm radius
def helmet(num,base,dark,draw):
    s=Sheet('_helmet_%d'%num,0,0,1240,440,None); s.T=lambda p:((p[0]+180)*KD,(90-p[1])*KD); s.raw(f'<rect width="880" height="440" fill="{base}" data-finish="{draw.finish}"/>')
    draw(s,False); s.T=lambda p:(1060+(90-p[1])*KD*math.sin(math.radians(p[0])),220+(90-p[1])*KD*math.cos(math.radians(p[0]))); s.raw(f'<circle cx="1060" cy="220" r="171" fill="{base}" data-finish="{draw.finish}"/>'); draw(s,True); s.save()
def arcband(s,e0,e1,c,a0=-180,a1=180): 
    N=max(2,int((a1-a0)/6)); A=[a0+(a1-a0)*i/N for i in range(N+1)]; s.path([(a,e1) for a in A]+[(a,e0) for a in A[::-1]],c)
def onring(s,mk,az,el,w,c,crown,solera=False):
    X,Y=s.T((az,el)); r=(-az if crown else 0); T=s.T; s.T=lambda p:p; (s.solera(X,Y,w,c,rot=r) if solera else s.mark(mk,X,Y,w=w,c=c,rot=r)); s.T=T
def muse(s,x,y,k,c,txt):
    T=s.T; s.T=lambda p:p; s.raw(f'<path id="muse_mark" transform="translate({x} {y}) rotate(180) scale({k})" d="M-46 14C-34 -26 -26 -30 -22 -14L-14 12L0 -24Q6 -34 10 -20L16 8L30 -24Q38 -34 42 -14L46 10" fill="none" stroke="{c}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/>'); s.mark('muse',x,y-42*k,w=62*k,c=txt,rot=180); s.T=T
def visor(s,strip,ink):
    s.path([(-72,16),(-60,18),(60,18),(72,16),(74,-4),(62,-20),(-62,-20),(-74,-4)],'#0B0D12',id='visor'); s.path([(-74,27),(74,27),(72,14),(-72,14)],strip,id='visor_strip'); s.mark('petronas',0,20.5,w=118,c=ink)
    for q in(1,-1): s.mark('adidas',q*37,20.5,h=20,c=ink); s.mark('g42',q*60,20,w=30,c=ink)
def rus(s,crown):
    if not crown:
        arcband(s,20,31,'white',34,158); arcband(s,20,31,'white',-158,-34)
        for q in(1,-1):
            s.mark('crowdstrike',q*62,26,w=118,c='ink'); s.mark('crowdstrike',q*118,26,w=118,c='ink'); s.mark('num63solid' if 'num63solid' in M else 'num63',q*96,1,w=106,h=76,c='#0A3F66',base='white')
            s.path([(q*62,-49),(q*72,-41),(q*112,-41),(q*122,-16),(q*140,-8),(q*140,-15),(q*130,-22),(q*118,-52)],'white',id='flash'); s.path([(q*28,-29),(q*58,-29),(q*58,-39),(q*28,-39)],'white'); s.mark('signify',q*43,-34,w=62,c='ink'); s.path([(q*32,-41),(q*60,-41),(q*60,-49),(q*32,-49)],'white'); s.mark('akkodis',q*46,-45,w=60,c='ink')
        s.star(0,38,24,'white',ring=3); visor(s,'white','ink'); s.mark('russell',180,6,w=120); s.mark('russell',-180,6,w=120); s.mark('whatsapp',0,-34,w=52)
    else:
        arcband(s,31,33,'#0B5FA8'); arcband(s,33,52,'white',22,338); arcband(s,20,31,'white',34,158); arcband(s,20,31,'white',202,326); s.path([(a,61) for a in range(0,360,6)],'white',id='crown_disc')
        for q in(1,-1): onring(s,None,q*78,42,150,'ink',True,True)
        for q in(1,-1): onring(s,'crowdstrike',q*62,26,104,'ink',True); onring(s,'crowdstrike',q*118,26,104,'ink',True)
        muse(s,1060,236,.95,'#1C4FD6','ink'); T=s.T; s.T=lambda p:p; s.raw(f'<rect x="1038" y="101" width="44" height="28" rx="3" fill="#0E6FA8"/>'); s.mark('num63',1060,115,w=34,h=22,c='white',base='#0E6FA8',rot=180); s.T=T
rus.finish='metal-flake'
helmet(63,'#0E86B4','#0A5F8C',rus)
def ant(s,crown):
    red,green,blue='#EE4A22','#2FB24A','#17368F'
    if not crown:
        arcband(s,20,38,'white'); s.path([(-26,58),(26,58),(24,27),(-24,27)],blue,id='front_blue'); s.star(0,42,24,'white',ring=3)
        for q in(1,-1):
            s.path([(q*30,20),(q*150,20),(q*156,-10),(q*120,-28),(q*78,-16),(q*66,8)],red,id='side_red'); s.path([(q*78,14),(q*98,14),(q*112,-20),(q*94,-24)],green); s.path([(q*104,14),(q*112,14),(q*126,-18),(q*118,-22)],green)
            s.path([(q*60,-14),(q*84,-16),(q*122,-30),(q*150,-30),(q*150,-46),(q*20,-46),(q*20,-30),(q*46,-26)],blue); s.path([(q*18,-22),(q*62,-24),(q*62,-38),(q*18,-38)],green); s.mark('signify',q*40,-31,w=74); s.mark('akkodis',q*88,-37,w=62,c='#F2C230')
            s.mark('crowdstrike',q*62,29,w=112,c='ink'); s.mark('crowdstrike',q*118,29,w=112,c='ink'); s.path([(q*150,20),(q*180,24),(q*180,-14),(q*158,-10)],blue)
        visor(s,'white','ink'); s.path([(-40,13),(-20,13),(-20,8),(-40,8)],green); s.path([(-20,13),(40,13),(40,8),(-20,8)],red); s.path([(-16,-24),(16,-24),(16,-40),(-16,-40)],'white'); s.mark('whatsapp',0,-34,w=52,c='ink')
    else:
        arcband(s,20,66,'white'); s.path([(-40,66),(40,66),(32,50),(26,20),(-26,20),(-32,50)],blue); s.line([(a,58) for a in range(36,325,4)],red,3); s.line([(a,38) for a in range(36,325,4)],red,3); s.line([(36,58),(36,38)],red,3); s.line([(324,58),(324,38)],red,3)
        s.path([(a,65.4) for a in range(0,360,6)],'black',id='crown_disc')
        for q in(1,-1): onring(s,None,q*84,48,142,'ink',True,True); onring(s,'crowdstrike',q*70,29,104,'ink',True); onring(s,'crowdstrike',q*122,29,104,'ink',True)
        muse(s,1060,233,.8,'#2E6BFF','white'); T=s.T; s.T=lambda p:p; s.raw('<defs><linearGradient id="tri"><stop offset=".33" stop-color="#2FB24A"/><stop offset=".34" stop-color="#F1F1EE"/><stop offset=".66" stop-color="#F1F1EE"/><stop offset=".67" stop-color="#EE4A22"/></linearGradient></defs>'); s.mark('num12',1060,104,w=36,h=25,c='#17368F',base='url(#tri)',rot=180); s.T=T
ant.finish='gloss'
helmet(12,'#F1F1EE','#17368F',ant)
JS=dict(bias={'halo*':dict(top=1.1,rear=3.,front=.9,side_L=1.,side_R=1.)},base=C['black'],default_finish=[.3,0],drivers={'63':dict(code='RUS'),'12':dict(code='ANT')},
 parts={'board_*':dict(base=C['carbon']),'cover':dict(base='#0d0d0f',views=[]),'fw_footplate_*':dict(base=C['carbon']),'fw_diveplane_*':dict(base=C['carbon'],views=[]),'rw0':dict(finish=[.42,.05]),'rear_frame':dict(base='#d9e81c',views=['rear']),'cockpit_lip':dict(base='#0b0b0d',views=[]),'headrest':dict(base=C['black'],views=['front']),'tcam_foot':dict(base=C['black'],views=[]),'mirror_*':dict(base=C['black']),'mirror_glass_*':dict(base='#12b79f'),'nu_stay_*':dict(base=C['carbon']),'fin':dict(base=C['black'],views=[]),'rw_tip_*':dict(base=C['black'],views=[])},
 finish={C['silver']:[.36,.45],C['carbon']:[.4,.05],C['black']:[.35,1.],C['teal']:[.27,.05]})
JS['decals']=[dict(file='decal_g42.svg',at=[1482,q*237,689],dir=[-.92,q*.12,.36],size=[76,45],depth=110,parts=['chassis']) for q in (1,-1)]+[dict(file='decal_crowdstrike_halo.svg',at=[1180,q*228,846],dir=[-.72,q*.69,0],size=[194,38],rot=-8*q,depth=90,parts=['halo','halo_in']) for q in (1,-1)]
json.dump(JS,open(D+'/livery.json','w'),indent=1); json.dump(dict(colours=C,finishes=FINISH),open(D+'/panels.json','w'),indent=1)
