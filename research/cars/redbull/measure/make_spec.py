#!/usr/bin/env python3
"""Writes ../spec.json. Design frame mm: x rearward from the front axle, y left, z up from the ground.
Tags are earned: M = regulation or published figure (needs its source); S = EVERY number in the value was read from a solved photo (needs photo and error, enforced);
E = everything else, including tables where only some points were read. `read` then says which part came from which photo. audit.py checks the built surfaces against the readings."""
import json, os, numpy as np
def M(v, src): return dict(value=v, tag='measured', src=src)
HAVE={os.path.splitext(f)[0] for f in os.listdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','photos'))}
def S(v, photos, err, note=''): assert photos and err and all(isinstance(q,str) and (q in HAVE or q.startswith('video still')) for q in photos), photos; return dict(value=v, tag='scaled', photos=photos, err_mm=err, **({'note': note} if note else {}))
def E(v, read='', note=''): return dict(value=v, tag='estimated', **({'read': read} if read else {}), **({'note': note} if note else {}))
SIDE,OVER,START,F34,F34L,R34,FRONT,PIT,R34L,BAKU=('side_left_vegas_thu','overhead_vegas_race','front34_right_vegas_start','front34_right_vegas_race','front34_left_vegas_race','rear34_right_vegas_quali','front_vegas_race','frontwing_vegas_pitstop','rear34_left_vegas_quali_hadjar','sidepod_side_baku_vs_spain')
V140='video still quali2026_highlights 140 s'; ALL8=[SIDE,OVER,START,F34,F34L,R34,FRONT,PIT]
WB=3395
# ---- sidepod and engine cover, written as cross sections (floor -> spine), then turned into tracks
N=['base','foot','under','pod_low','pod_side','pod_edge','pod_top','pod_in','valley','haunch','shoulder','ridge_side','ridge']
SEC={
 1300:[(372,90),(378,130),(470,270),(640,330),(722,440),(690,560),(560,610),(410,655)],
 1500:[(440,90),(430,128),(520,250),(660,335),(720,446),(704,568),(552,598),(396,654)],
 1700:[(520,92),(505,125),(560,215),(670,300),(720,420),(700,560),(552,588),(388,664)],
 1900:[(612,94),(606,120),(628,190),(690,268),(716,390),(692,528),(540,548),(404,606),(352,664),(314,738),(246,792),(124,786),(0,776)],
 1985:[(638,96),(640,120),(654,183),(686,255),(706,362),(681,502),(526,482),(418,571),(342,642),(290,723),(208,822),(108,816),(0,810)],
 2050:[(650,96),(652,120),(662,180),(684,250),(700,350),(674,490),(520,452),(424,556),(338,632),(278,716),(190,846),(118,982),(0,1026)],   # full height right behind the intake: the bull lies on one surface
 2200:[(648,98),(646,122),(646,170),(652,240),(664,320),(650,418),(448,312),(426,528),(318,598),(214,704),(142,896),(94,978),(0,1023)],
 2350:[(636,100),(636,118),(636,160),(634,215),(628,270),(616,322),(440,232),(402,520),(296,574),(176,700),(118,905),(64,990),(0,1019)],
 2500:[(628,102),(628,112),(627,130),(624,155),(614,185),(598,216),(404,168),(371,526),(272,556),(166,745),(112,880),(48,962),(0,976)],
 2620:[(590,104),(575,108),(555,112),(530,116),(500,120),(460,126),(388,172),(338,484),(246,545),(156,735),(100,850),(38,926),(0,938)],
 2760:[(450,106),(430,112),(410,118),(385,126),(360,142),(338,180),(316,262),(288,452),(204,526),(122,662),(64,790),(26,868),(0,893)],
 2900:[(380,108),(350,118),(325,130),(305,150),(288,190),(275,260),(260,342),(230,432),(170,508),(102,612),(54,728),(24,808),(0,835)],
 3100:[(340,114),(305,126),(270,145),(245,180),(230,240),(218,310),(200,375),(168,440),(124,488),(84,558),(52,646),(28,712),(0,736)],
 3282:[(306,124),(262,150),(224,190),(204,240),(190,300),(176,350),(152,395),(128,432),(112,470),(92,510),(70,546),(40,568),(0,577)]}
NOSE_END={'base':[(1075,288,100),(1180,318,92)],'foot':[(1085,296,210),(1190,330,145)],'under':[(1110,318,332),(1200,392,296)],'pod_low':[(1172,520,372),(1235,600,350)],'pod_side':[(1232,672,452)],
 'pod_edge':[(1168,590,575),(1240,650,572)],'pod_top':[(1040,470,612),(1160,530,614)],'pod_in':[(957,330,630),(1100,372,648)]}
tracks={n:[list(p) for p in NOSE_END.get(n,[])]+[[x,*s[i]] for x,s in SEC.items() if i<len(s)] for i,n in enumerate(N)}

LIFT={1500:30,1700:36,1900:34,2050:30,2200:16,2350:18,2500:18}                 # lofting rounds the crest off: raised until audit.py agrees
# x 2050-2600: the shoulder is a sharp crest with a gully inside it; the wall carrying "Red Bull" stands in the gully (both rear three-quarter photos and the side photo)
tracks['pod_edge']=[[x,y,z+LIFT.get(x,0)] for x,y,z in tracks['pod_edge']]
side_read=f'x 1300-2450 fitted to 28 points triangulated in {SIDE}+{R34L} (left) and {START}+{OVER}+{R34} (right); ahead and behind by eye'
READ={'pod_low':side_read,'pod_side':side_read,'pod_edge':side_read+f'; height x 1500-2614 from {BAKU} with the depth assumed','pod_in':f'flank x 2170-2530 from {SIDE}+{R34L}','valley':'one point near x 1740','haunch':f'x 2240-2600 fitted to {SIDE}+{R34L}','shoulder':f'x 2240-2780 fitted to {SIDE}+{R34L}','ridge_side':f'one point x 2300 from {SIDE}+{R34L}','ridge':f'x 2330-3060 and the tail end from {SIDE}, centreline; under the airbox hidden','pod_top':f'gully depth x 2176 from {SIDE}+{R34L} (wall seen down to z 354); front outline x 957-1810 from {OVER}, height assumed'}
# Pitch: with the heights as read, the engine cover and fin run parallel to the rule's top line (RV-EC) but 9-18 mm above it, more towards the rear. So the side photo's car
# stood slightly nose down against the solved frame. Body heights are turned back by 0 at x 1000 to 17 mm at x 3245 (nothing below z 150), and the top line is held to the rule.
RIDE=(34,58)
def rule_top(x): return float(np.interp(x,[2010,2190,WB-900,WB-150,WB-50],[970,970,950,825,500]))+RIDE[0]+(RIDE[1]-RIDE[0])*x/WB
def lev(x,z,top=False):
    z=z-float(np.interp(x,[1000,3245],[0,17]))*min(1.,max(0.,(z-150)/250)); return round(min(z,rule_top(max(x,2010))-2) if top else z,1)
tracks={n:[[x,y,lev(x,z)] for x,y,z in t] for n,t in tracks.items()}
PITCH='heights turned back 0-17 mm for the pitch of the side photo, checked against the rule top line'
spec={
 'team':'redbull','name':'Red Bull Racing RB22 (Las Vegas 2026)',
 'wheelbase':S(WB,ALL8,15,'solved 3395.6, but the solve started from an assumed 3390 +-15, so it is not independent'),
 'xc':S(1690,[OVER],20,'the halo hoop, the same FIA part on every car, fits at 1680-1690; allowed 1680..2030'),
 'ride':E(list(RIDE)),
 'chassis':{'tip':{'x':S(-1187,[OVER],21),'round':E(58),'p':E(3.)},
  'top':E([[-1187,268],[-1143,295],[-1019,341],[-830,410],[-638,476],[-493,518],[-330,563],[-146,602],[100,640],[300,665],[560,672],[691,672],[850,664],[1019,656],[1200,662],[1320,680],[1400,738],[1483,768],[1590,774],[1700,768],[1790,770]],f'x -1143..691 triangulated in {OVER}+{START}+{F34}, +-10; cockpit sides x 1019-1600 from {BAKU} with the depth assumed, smoothed by eye'),
  'waist':E([[-1187,.3],[-900,.32],[-600,.5],[-300,.62],[0,.74],[600,.78],[1000,.75],[1500,.7],[1900,.7]]),'bottom_width':E([[-1187,104],[-1060,112],[-900,104],[-640,92],[-300,78],[0,74],[300,84],[600,104],[880,140],[1200,240],[1900,300]]),'r_bottom':E([[-1187,8],[-900,12],[-640,20],[-300,34],[0,40],[900,50],[1900,60]]),'r_top':E([[-1187,22],[-900,24],[-640,30],[-300,42],[0,48],[900,48],[1300,62],[1900,62]]),
  'bottom':E([[-1187,247],[-1100,250],[-1000,252],[-900,251],[-640,255],[-300,268],[0,286],[300,290],[600,268],[880,238],[1200,150],[1790,120]],f'tip: black lip under the yellow in {F34} and {FRONT}, z 250-262; behind x -1000 by eye'),
  'half_width':E([[-1187,124],[-1121,127],[-1028,126],[-873,128],[-749,133],[-625,140],[-409,150],[-104,158],[48,168],[261,184],[501,212],[757,232],[923,254],[1100,300],[1300,330],[1500,350],[1690,370],[1790,370]],f'upper edge x -1121..923 from {OVER}; the widest line is drawn 2-28 wider by eye'),
  'top_width':E([[-1187,104],[-1028,106],[-749,108],[-456,110],[-104,118],[48,132],[261,146],[501,174],[757,190],[923,208],[1100,246],[1300,272],[1500,282],[1790,280]]),
  'opening':E({'x0':862,'round':320,'half_width':[[862,176],[1210,188],[1410,178],[1690,168]],'x1':1634,'p':2.4,'lip':11,'liner':150}),'x_end':E(1790)},
 'body':{'tracks':{k:E(v,READ.get(k,'')) for k,v in tracks.items()},'inlet':E({'lip':11,'depth':420,'from':'under','to':'pod_in'},f'front edge height from {BAKU}, depth assumed')},
 'airbox':{'stations':E([[x,lev(x,t,True),lev(x,b),*w] for x,t,b,*w in [[1806,1014,800,114,92],[1860,1022,800,126,104],[1960,1026,806,126,108],[2040,1022,816,118,106],[2120,1000,836,98,96],[2200,960,850,76,78]]],PITCH+f'. Opening width and height from {FRONT} (x assumed 1790-1800); lip top x 1768 z 1015 +-24/6 triangulated in 5 photos; top line from {SIDE}; the rest by eye'),
  'rake':S(-36,[BAKU],20,'x 1768 at mid height to 1844 at the top; depth y 60-140 assumed'),'lip':E(9),'depth':E(165),'legs':E([],'','ribs inside the mouth are visible in the head-on photo but not modelled')},
 'fin':{'top':S([[x,lev(x,z,True)] for x,z in [[2200,1021],[2348,1019],[2462,1011],[2639,992],[2877,953],[3034,929],[3205,904],[3240,895]]]+[[3320,636],[3336,585]],[SIDE],10,'centreline; '+PITCH+'. Trailing edge x 3240-3336 from the rule outline (minimum and maximum are 10 mm apart there)'),'bottom':E([[x,lev(x,z)] for x,z in [[2200,980],[2330,998],[2560,938],[2765,872],[2985,776],[3060,748],[3258,585]]]+[[3336,560]],f'set 20-26 under the visible joint line x 2330-3060 of {SIDE}'),'thick':E(11)},
 'floor':{'edge':E([[1080,300],[1110,560],[1160,700],[1230,745],[1500,742],[2300,716],[3027,690]],'','never read: kept inside the rule limit, y 770 at x 1100 narrowing to 700 at x 3060'),'edge_z':E([[1080,92],[1400,95],[2300,98],[3060,104]],f'x 1441-3027 from {SIDE} and {BAKU}, taken at an assumed y 745'),'top':E([[1080,96],[1400,96],[2300,100],[2900,106],[3060,112],[3395,180],[3695,300]]),'edge_curl':E(30),'x_cut':E(3060),'x_end':M(WB+300,'regs2026.json floor/end_XR: diffuser trailing edge 300 behind the rear axle')},
 'boards':{'plan':E([[647,860],[860,848],[1100,806],[1395,745]],f'ends x 647 and 1395 from {BAKU} at an assumed y 800'),'slats':E([[[647,122],[1395,110],[1395,176],[647,234]],[[672,254],[1330,196],[1280,268],[672,336]],[[700,352],[1180,292],[1120,346],[712,384]]],f'outline z 92-385 from {BAKU}; slat division by eye'),'foot':E({'x':[640,1395],'width':120,'z':88})},
 'front_wing':{'elements':E([
   [[0,-1233,134,215,-4,.1,.05],[141,-1227,144,218,-4,.1,.05],[275,-1194,159,225,-3,.1,.06],[413,-1142,162,228,-2,.1,.06],[510,-1092,165,225,-2,.1,.06],[600,-1048,148,215,0,.1,.06]],
   [[100,-1022,142,130,10,.08,.06],[275,-978,166,150,15,.075,.08],[413,-925,180,160,16,.075,.08],[510,-878,178,165,15,.075,.08],[600,-838,172,165,12,.075,.07]],
   [[100,-905,185,150,20,.08,.06],[200,-868,198,182,19,.07,.08],[275,-846,207,250,16,.065,.08],[343,-822,216,318,12,.06,.08],[470,-775,222,300,12,.06,.08],[600,-725,217,275,12,.06,.07]]],f'mainplane leading edge: x from {OVER} (z assumed 125), z traced in {F34} and {FRONT} on both sides, +-8 (measure/m9.py); flap trailing edge from {OVER} at three points. Element 2, chords, angles, thickness and camber by eye'),
  'moving':E([2],'','seen in video, not measured: the VISA element drops in straight mode'),'hinge':E([[100,-893,190],[600,-714,222]]),'open_deg':E(-25,f'trailing edge falls from z 255-280 to 200-212 in {V140}; +-8 degrees'),'hangers':E([235,455]),'pylon':E({'y':130,'x':[-1125,-990],'thick':20,'top_y':98},f'feet and tops read in {F34} at an assumed x -1080'),
  'edge_trace':S([[602,152],[620,143],[633,131],[655,124],[690,112],[735,107],[762,115],[776,140],[803,175],[838,184],[872,163],[890,117],[899,93]],[F34,FRONT],8,'front edge of the footplate, y and z: down from the wing, up into a rolled tunnel, down at the outer edge. x from the plan line'),
  'endplate':E({'side':[[-1063,140,186],[-1013,126,252],[-913,120,304],[-787,118,362],[-699,118,390],[-560,120,396],[-445,128,397],[-428,170,372]],'y':[[-1063,592],[-800,600],[-428,605]],'flare':2,'thick':11},f'top corners triangulated in 5 photos (x +-16 and +-48, y +-9 and +-19, z +-9); upper outline from {SIDE} and {START}; lower edge by eye'),
  'footplate':E({'plan':[[-1063,625],[-1010,740],[-941,880],[-860,905],[-700,911],[-520,911],[-428,905]],'z':[[-1063,104],[-800,100],[-600,104],[-428,122]],'arch':20,'lip':26,'thick':9},f'one outer point (-941, 897, 124); its y started from the rule limit. Curl height from {V140}'),
  'diveplane':E({'x':[-890,-745],'z':[256,246],'y1':893,'twist':0},'tip (-780, 893, 246) in 5 photos, x +-27; its y started from the rule limit','lowered and shortened for Las Vegas: FIA car presentation document'),'strakes':E([],'none seen under the wing in the front photos')},
 'rear_wing':{'elements':E([
   [[-568,156,836,342,1,.10,.05],[-420,157,812,342,4,.10,.07],[-200,158,787,342,6.5,.10,.085],[0,158,780,342,7,.10,.09],[200,158,787,342,6.5,.10,.085],[420,157,812,342,4,.10,.07],[568,156,836,342,1,.10,.05]],
   [[-568,496,831,75,33,.10,.06],[-300,492,810,85,37,.10,.08],[0,490,802,88,38,.10,.08],[300,492,810,85,37,.10,.08],[568,496,831,75,33,.10,.06]],
   [[-568,549,876,86,31,.09,.05],[-300,551,866,96,41,.09,.06],[0,551,862,98,43,.09,.06],[300,551,866,96,41,.09,.06],[568,549,876,86,31,.09,.05]]],f'10 mm lower than read, so that the lip stays under the rule height of 935 (the reading error is 15). Mainplane leading edge x from {OVER}, z from {R34} (x assumed); flap gap and trailing edge heights from {R34} and {R34L}. Mainplane chord, section shapes and angles by eye'),
  'flap_y':E(530),'hinge':S([569,927],[OVER,R34L,V140],15,'10 mm lower than read, with the flap: rule height. The one axis that turns the closed flap into the open one'),'open_deg':S(150,[OVER,V140],'10 degrees','press reports 110 to 160. Positive: the flap rolls over its trailing edge'),'gurney':E(6),
  'endplate':E({'rows':[[930,572,215,735],[923,572,180,743],[900,572,158,744],[860,572,153,745],[758,570,160,739],[690,526,196,722],[610,466,236,700],[530,420,275,674],[450,385,312,648],[371,365,336,628],[312,365,352,615]],'thick':11,'flare':0},'six corners solved in 8 photos (x +-16..23, z +-6..10); their y started from the rule limits. Edges between corners straight, rounded front corner by eye'),
  'pylons':{'y':S(55,[R34],10,'x assumed 3650'),'foot':E([90,260,470]),'top':E([190,340,786]),'thick':E(15),'lean':E(0)},'actuator':E({'x':[250,590],'z':946,'r':[26,34],'strut':True},f'height and width from {R34} at an assumed x 3700')},
 'tail':{'box':E([[-260,150,105,470],[-40,132,118,452],[150,104,170,436],[330,76,236,430],[452,64,268,428],[752,58,278,426]],'only the rear end, x 4147 z 360 +-17/8, from 3 photos')},
 'mirrors':{'x_dx':E([-712,-606],f'front edge from {START}, {F34}, {F34L}, {FRONT}, +-31; depth by eye'),'y':S([500,678],[START,F34,F34L,FRONT],8),'z':S([700,760],[START,F34,F34L,FRONT],7),'sweep':E(26),'stalk':E([[-690,232,688],[-688,370,712],[-676,505,730]]),'rear_stay':E([[-650,520,704],[-636,520,606]])},
 'suspension':{'front':{'type':E('push','','seen in the head-on photo and a Dutch GP photo'),'arms':{
   'upper':E({'out':[4,592,588],'in':[[-60,152,606],[330,176,612]],'chord':78,'thick':24},f'y and z of the front leg from {V140}, x assumed'),'lower':E({'out':[4,585,298],'in':[[-60,150,330],[372,196,338]],'chord':82,'thick':25},f'y and z of the front leg from {V140}, x assumed'),
   'rod':E({'out':[0,540,402],'in':[[20,166,574]],'chord':46,'thick':20},f'y and z from {V140} and {FRONT}, x assumed'),'track':E({'out':[-96,588,330],'in':[[-100,148,372]],'chord':52,'thick':18})}},
  'rear':{'type':E('push','','press only; hidden in every photo found')}},
 'wheels':{'cover':{'r_in':S(181,[SIDE,OVER,START,F34,F34L,R34],5,'solved together for all wheels; no separate error computed, 5 is a judgement'),'r_out':S(219,[SIDE,OVER,START,F34,F34L,R34],5,'as r_in'),'dish':E(14),'style':E('ring')},'nut_color':E({'L':[.62,.92,.06],'R':[.62,.92,.06]},'','sampled from photos by eye')},
 'cockpit':{'helmet_dx':E([-194,0,732],f'x from {OVER}, height assumed'),'eye_dx':E([-272,0,740])},
 'details':{'tcam':{'x_dx':E(195,f'housing spans about x 1820-1960 in {OVER} at z 1094'),'z':S(1094,[START,F34,F34L,FRONT],7),'size':E([140,262,30],'width 262 +-9 from 4 photos; chord and thickness by eye'),'post':E([1018,1080])},'pitot':E([[330,0]],f'near x 356 in {OVER}'),'antennas':E([[270,14,70],[575,0,60]]),'nose_cams':E({'x':-300,'y':232,'z':468,'size':[150,62,40]},f'x and y by eye from {OVER}')},
 'colors':{'primary':'#16278f','secondary':'#15171b','accent':'#ffb60a','halo':'#0c0d10'},
 # ---- research extras, not read by the library
 'overall':{'length':E(5380,'crash structure end 4147 +-17 to the front wing leading edge -1233 (z assumed); the nose tip is 46 behind it'),'rear_overhang':S(752,[SIDE,OVER,R34],17)},
 'sidepod_shoulder_side':S([[1512,608],[1671,615],[1757,600],[1900,563],[2052,519],[2187,433],[2317,342],[2465,238],[2614,118]],[BAKU],25,'x,z with the depth assumed between y 420 and 670'),
 'never_measured':['Underfloor, keel, plank, diffuser and fences: hidden in every photo found','Rear suspension and its push-rod: hidden, press reports only','Floor plan width: set inside the rule limit, not read','Undercut depth below the sidepod, and the bodywork behind x 2620 (gearbox cover, exhaust exit)','Wing chords, angles, thickness and camber, and the second front wing element','Suspension arm x positions, chords and thickness (only heights and widths of the front arms were read)','Radiator ducts, cockpit interior, seat and driver position','Ride height','Wheel dish: number of blades and their depths, drawn by eye from photos','Front footplate behind its front edge, and the underside of the nose','Clear plastic deflectors on both helmets: seen in photos, not built'],
 'recognise':['yellow nose tip','red bull charging over a blue and yellow engine cover, yellow airbox','ORACLE sweeping down the sidepod','large red "Red Bull" with a white outline behind it','outer shoulder that slides down to the floor over a deep undercut','flip-over rear flap, Gate on top and ORACLE below','Mobil 1 on blue upper rear endplates','neon yellow rear light frame','black wheels, white and blue Gate rings, neon hubs','wavy front wing with rolled outer footplates'],
}
def walk(o,p=()):
    if isinstance(o,dict):
        if 'tag' in o and 'value' in o: yield '.'.join(p),o
        else:
            for k,v in o.items(): yield from walk(v,p+(k,))
T=dict(walk(spec)); assert not any(ch in json.dumps([v.get('read',''),v.get('photos','')]) for v in T.values() for ch in '{}'), 'a table leaked into a citation'
n={t:sum(v['tag']==t for v in T.values()) for t in ('measured','scaled','estimated')}; part=sum(v['tag']=='estimated' and 'read' in v for v in T.values())
spec['tag_count']={**n,'estimated_with_some_points_read':part}
json.dump(spec,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','spec.json'),'w'),indent=1); print('spec.json',spec['tag_count'],'| scaled:',[k for k,v in T.items() if v['tag']=='scaled'])
