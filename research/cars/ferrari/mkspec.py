"""Writes spec.json (SF-26, Las Vegas 2026). Run: uv run --with numpy python mkspec.py
Tags: S = scaled, read from a photo with a fitted camera; needs a photo and an error in mm. M = measured, regulation or published. E = estimated, everything else."""
import json, re, sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
def _v(value,tag,note,unit,**k):
    d={'value':value,'unit':unit,'tag':tag,**k}
    if note: d['note']=note
    return d
def S(value,photos,err,note=None,unit='mm'):
    ph=[]
    for p in photos.split('+'):
        m=[f.name for f in (HERE/'photos').glob(p+'_*')]
        if len(m)!=1: sys.exit(f'photo {p}: {m}')
        ph+=m
    return _v(value,'scaled',note,unit,photo=ph,error=err)
def M(value,source,note=None,unit='mm'): return _v(value,'measured',note,unit,source=source)
def E(value,note=None,unit='mm'): return _v(value,'estimated',note,unit)
# ---- curves digitised from the side drawing (tr_25) and the top render (la_22), corrected for perspective
def tr(x,y): return 1588+(x-1588)*(1+.0374*(900-y)/900)
plan=np.array([[1040,440],[1060,460],[1100,540],[1150,620],[1200,650],[1300,685],[1400,697],[1500,703],[1600,707],[1700,710],[1800,709],[1900,705],[2000,698],[2100,682],[2200,665],[2300,642],[2400,615],[2500,583],[2600,545],[2700,505],[2750,470],[2800,390],[2830,310],[2860,300],[3365,298]],float)
red_low=[(1130,605),(1200,545),(1300,468),(1400,412),(1500,360),(1600,310),(1700,268),(1800,250),(1900,243),(2000,241),(2100,245),(2200,248),(2300,250),(2400,252),(2500,255),(2600,262),(2650,290),(2700,335),(2750,380),(2800,425),(2850,478),(2900,505),(3050,508)]
chdiv=[(300,512),(400,517),(600,519),(800,520),(980,520)]
# centreline top profile (true mm); zl = z after the perspective correction about z=1000 used for low parts
top_raw=[(-1205,250),(-1145,281),(-1077,311),(-1009,337),(-941,366),(-873,399),(-804,416),(-736,442),(-668,465),(-600,485),(-531,505),(-464,524),(-396,541),(-267,572),(-163,597),(-59,615),(44,630),(150,643),(219,649),(287,656),(355,662),(423,669),(560,682),(627,679),(696,682),(765,682)]
def low(z): return 1000+(z-1000)*1.0374
top=[(x,round(low(z))) for x,z in top_raw]
fin=[(1845,1012),(2196,1004),(2333,1001),(2469,998),(2493,995),(2493,978),(2589,978),(2589,963),(2682,963),(2682,945),(2776,945),(2776,930),(2866,932),(2866,912),(2947,902),(3014,896),(3083,889),(3151,882),(3219,876),(3250,870),(3310,660)]
hw=lambda x: float(np.interp(x,plan[:,0],plan[:,1]))
def sidept(pts,yf):
    o=[]
    for x,z in pts:
        y=yf(x) if callable(yf) else yf; f=1+.0374*(900-y)/900
        o.append([round(1588+(x-1588)*f),round(y),round(1000+(z-1000)*f)])
    return o
L=lambda P:[[round(float(a)) for a in p] for p in P]
spec={
'_about':{'car':'Ferrari SF-26 (project 678)','event':'2026 Las Vegas Grand Prix, 19-21 Nov 2026, qualifying and race trim','frame':'design frame, mm: x rearward from the front axle, y left, z up from the ground (car at static ride height)',
 'tags':'measured = regulation or published figure (source named). scaled = read from a photo or official launch image with a fitted camera (photo and error named). estimated = everything else, including shapes read only from the side drawing tr_25 and what was only seen, not measured',
 'cameras':'fitted to the known tyre, wheelbase and wing-box sizes, rms error in mm at the car: lv_01 about 15, lv_03 about 10, br_12 about 12, la_20 about 15, la_21 about 15, tr_26 about 12. la_22 is a top view scaled on wheelbase and track, about 12. Launch images (la_) show the launch car: used only where late-season photos show the same shape.',
 'audit':'tags checked one by one on 22 Dec 2026; heights read on a flat plane were moved to the true depth of the part, which lowered the front flap by 20-45 mm'},
'drivers':{'16':{'name':'Charles Leclerc','code':'LEC','tcam':'black','halo_name':'C.LECLERC with Monaco flag','helmet':'Las Vegas special: black, neon lines, card suits'},'44':{'name':'Lewis Hamilton','code':'HAM','tcam':'fluorescent yellow with black','halo_name':'L.HAMILTON with UK flag','helmet':'Las Vegas special: silver glitter, iridescent'}},
'overall':{
 'wheelbase':S(3400,'la_22',18,'reads 3400-3418; the regulation maximum is 3400'),
 'overall_length':S(5391,'la_22+lv_03',25,'front overhang + wheelbase + rear overhang'),
 'front_overhang':S(1245,'la_22',15,'front wing leading edge at the centreline'),
 'rear_overhang':S(746,'lv_03+la_21',16,'rear wing endplate trailing edge'),
 'nose_tip_x':S(-1207,'la_22',15),
 'overall_width':M(1900,'2026 technical regulations'),
 'overall_height':S(1012,'la_20',15,'top of the roll hoop'),
 'tyres':M({'front':{'diameter':705,'width':280},'rear':{'diameter':710,'width':375}},'research/cars/regs/regs2026.json')},
'top_profile':S(L(top)+L(fin),'br_12+lv_01',15,'(x,z) on the centreline, digitised from tr_25 and checked by overlay on both photos. x 780-1800 is the cockpit opening. The fin has 5 small vertical drops from x 2493 to 2866'),
'rear_deck':E([[1470,650],[1515,740],[1700,752],[1800,760]],'(x,z) cockpit rear and headrest, before the roll hoop; side drawing only'),
'bottom_profile':E([[-1207,212],[-1100,205],[-960,250],[-800,300],[-600,335],[-400,345],[0,335],[300,322],[500,322],[600,300],[650,180],[700,65],[1000,68],[2000,75],[2800,88],[3100,95],[3300,170],[3700,326]],'(x,z) lowest body point near the centreline: nose and chassis belly to x 600, then the floor and diffuser; only the last point is read (la_21)'),
'nose':{'tip':S({'x':-1207,'z_top':250,'z_bottom':198,'half_width':68},'la_20+la_22',15,'the lower 50 mm is a bare carbon cap'),
 'section':E('rounded trapezium: flat top, about 40 mm edge radius, sides lean in towards the bottom','seen in lv_07 and la_20','text'),
 'camera_pods':S({'x':[-345,-180],'y':[147,264],'z':[502,543]},'la_20+la_22',15,'black carbon, both sides, each with small yellow target dots'),
 'pitot':E({'x':[-230,-110],'z':[600,820],'type':'twin prong on the centreline'},'place seen in la_22, height from the side drawing'),
 'antennas':E([{'x':387,'z_top':880},{'x':650,'z_top':760}],'side drawing only')},
'plan_half_width':S([[-1207,60],[-1100,85],[-1000,105],[-900,112],[-800,117],[-600,125],[-400,131],[-200,142],[-100,155],[0,160],[100,170],[200,183],[300,194],[400,203],[500,212],[600,218],[700,225],[800,230],[900,245]]+L(plan),'la_22+lv_03',12,'(x,y): nose and monocoque to x 900, then the outermost red bodywork (sidepod, coke line, tail). Constant 298 to x 3300, then a notch to 260; the body ends at x 3365'),
'monocoque':{
 'red_to_carbon_line':S([[280,500],[600,507],[980,507]],'br_12+lv_01',15,'(x,z) lower edge of the red paint on the chassis side'),
 'red_to_carbon_line_nose':E([[-1180,235],[-950,283],[-700,345],[-500,385],[-330,425],[-150,468],[0,488]],'(x,z) lower edge of the red on the nose; the depth of the nose side was not allowed for'),
 'red_rear_diagonal':E([[905,612],[985,507]],'(x,z) rear end of the red panel'),
 'cockpit_opening':S({'x':[930,1710],'half_width':160,'front_half_width':180,'front_edge':'rounded'},'la_22',15),
 'cockpit_rim_z':E({'front':650,'rear':755},'side drawing only'),
 'headrest_wings':E('white raised shoulders on both sides of the helmet; their front faces carry Ray-Ban in black','seen in the qualifying driver camera','text')},
'halo':{
 'plan':S({'front_foot':[715,0],'pillar_half_width':18,'apex':[1015,0],'outer_edge':[[1150,195],[1250,290],[1320,315],[1790,325]],'inner_edge':[[1160,120],[1220,200],[1320,265],[1500,275],[1790,280]],'rear_mount':[1800,303]},'la_22',15,'(x,y); black satin carbon fairing over the FIA tube'),
 'height':E({'front_foot':665,'apex':888,'ring_xz':[[980,868],[1080,885],[1200,868],[1350,842],[1500,812],[1650,783],[1790,757]],'tube_diameter':85},'(x,z) side drawing only'),
 'top_winglet':E({'x':[1100,1290],'z':[895,865]},'small serrated lip on top of the ring, both sides; side drawing and la_20'),
 'marks_from_the_tcam':E(['Bitdefender','Shell pecten','PENNZOIL oval','HP disc on a white patch (centre)','IBM','RICHARD MILLE','Bitdefender'],'left to right, read in the race video; front face HP disc; sides DXC, then flag and driver name at the rear end','list')},
'mirrors':{
 'housing':S({'x':[970,1095],'y':[482,680],'z':[707,771]},'la_20+la_22',15,'red, wide and shallow, outer end swept back, glossy'),
 'stay':S({'x':[950,1045],'y':[205,490],'z':700},'la_20+la_22',15,'red horizontal aerofoil from the cockpit side; carries BingX'),
 'support':E({'y':[520,550],'to':'sidepod top'},'seen in la_20 and la_22'),
 'pod_fin':S({'x':[1060,1285],'y':[530,575]},'la_22',15,'low red fin on the sidepod top; about 30 high (height estimated)'),
 'side_light':E({'size':[45,18],'color':'amber'},'outer face of the housing; flashes when the car is nearly stopped (race video, 716 s)')},
'airbox':{
 'opening':S({'x_face':1830,'top_z':1000,'half_width_at_z':[[990,35],[950,50],[888,60]],'bottom_z':888,'lower_slot_z':[855,885],'fairing_half_width_at_z':[[1010,45],[930,75],[855,92]]},'la_20',12,'rounded triangle, one central opening, black inside'),
 'side_window':E({'x':[1825,1965],'z':[735,865]},'open window in the roll hoop side; behind it black carbon with a red-ringed E sticker; side drawing and photos')},
'engine_cover':{
 'fin_steps_x':S([2493,2589,2682,2776,2866],'br_12+lv_01',15,'low fin joined to the cover; the top edge drops in 5 small steps, then a straight red section'),
 'trailing_edge':S([[3250,870],[3310,660]],'br_12+lv_01',15,'(x,z)'),
 'cover_half_width_at_z640':S(88,'la_21',15),
 'fin_thickness':E(18)},
'tcam':S({'x':[1850,2020],'z':[1085,1120],'half_width':122,'stalk_half_width':18},'la_20+la_22',12,'black on 16, fluorescent yellow with black ends on 44'),
'camera_pods_roll_hoop':S({'x':[1995,2105],'y':[70,190]},'la_22',12,'black L-shaped arms, both sides'),
'camera_pods_roll_hoop_z':E([925,1005],'side drawing only'),
'sidepod':{
 'plan_outline':S(L(plan),'la_22+lv_03',12,'(x,y) outer edge'),
 'inlet':S({'type':'wide, shallow mouth under an overhanging top lip','mouth_y':[255,610],'mouth_z':[490,635]},'la_20',20,'the Austin package reshaped the inside of the inlet; the outline looks the same in late photos'),
 'inlet_lips':E({'top_lip':[[895,270,610],[1140,610,605]],'corner_radius':60,'lower_lip':[[1030,300,440],[1140,560,555]],'depth_visible':350},'(x,y,z)'),
 'shoulder':E({'z':680,'y':565,'x':1300,'max_half_width_at_inlet':665,'max_z_range':[560,600]}),
 'undercut_line':S(sidept(red_low,lambda x:hw(x)-8),'br_12+lv_01',15,'(x,y,z) lower edge of the red bodywork: the most recognisable line of the car in side view'),
 'undercut_depth':E({'at_x_1150':100,'at_x_1400':170,'at_x_1700':90},'horizontal depth from the widest point to the carbon wall behind it: in shadow in every photo'),
 'waterslide':E('the top surface falls from the shoulder (z 680 at x 1300) to z 480 at x 2700 with a shallow outer channel; it meets the engine cover in one concave sweep and ends in the coke bottle at x 2830','judged from the highlights in lv_01, lv_03 and ad_16','text'),
 'ends_at':S({'x':2830,'y':310,'z':485},'la_22+br_12',15),
 'cooling':E('no louvres open in Las Vegas (cold race)','seen in the race video','text')},
'tail':{
 'exits':S({'x_end':3365,'half_width':298,'arch_top_z':640,'arch_half_width':88,'side_exits':{'y':[100,285],'z':[420,578]}},'la_21+la_22',15),
 'exhaust':S({'centre_z':521,'outer_diameter':88},'la_21',10,'two planes agree within 2 mm; heat-blued metal'),
 'exhaust_exit_x':E(3795)},
'front_wing':{
 'span':M(1800,'2026 technical regulations','profiles to y 675, footplates to y 900'),
 'elements':E(3,'mainplane + 2 flaps, counted in lv_07 and la_22','count'),
 'leading_edge':S([[-1245,0],[-1195,200],[-1155,300],[-1115,400],[-1078,500],[-1040,600]],'la_22',15,'(x,y); sweep 20 deg, visible point at the centre'),
 'flap1_leading_edge':S([[-870,100],[-845,300],[-820,430],[-795,560]],'la_22',15,'(x,y); it sits just above the mainplane trailing edge and hides it from above'),
 'flap2_leading_edge':S([[-780,100],[-730,300],[-640,510]],'la_22',15,'(x,y); hides the trailing edge of flap 1'),
 'flap2_trailing_edge':S([[-680,130],[-600,330],[-520,470],[-500,560]],'la_22',15,'(x,y)'),
 'main_le_z':S([[0,97],[200,112],[300,138],[400,153],[620,180]],'la_20',20,'(y,z)'),
 'flap1_le_z':S([[118,143],[300,166],[430,184],[560,190]],'la_20',20,'(y,z)'),'flap2_le_z':S([[118,163],[317,211],[420,220],[560,220]],'la_20',20,'(y,z)'),
 'flap2_te_z':S([[130,185],[250,229],[420,262],[560,237]],'la_20',20,'(y,z); arches up to y 420'),
 'nose_attachment':S({'type':'two pylons','y':[115,150],'x':[-1200,-960]},'la_20+la_22',15,'curved, from the mainplane up into the nose sides at z 290'),
 'pylon_thickness':E(30),
 'endplate_plan_xy':S([[-1040,650],[-900,610],[-750,580],[-600,605],[-460,640]],'la_22',15,'top edge; the plate leans inwards'),
 'endplate_side_outline_xz':S([[-1050,110],[-1040,215],[-1000,280],[-900,335],[-770,388],[-650,372],[-600,350],[-490,350],[-485,280],[-440,140],[-380,120],[-380,90],[-1010,95]],'lv_01+la_20',20),
 'dive_plane':E('external curved vane on the outer face, x -900 to -720, z 100 to 285, about 110 out from the plate, with a bracket at x -700','added during the season, not on the launch car; seen in lv_02 and lv_07','text'),
 'footplate_plan':S({'x':[-1000,-380],'y':[640,900]},'la_22',15),
 'footplate_section':E({'flat_z':110,'tunnel':{'y':[790,900],'z_front':140,'z_rear':190}}),
 'section_shapes':E('camber and thickness of every wing element are library aerofoils','never visible in a photo','text'),
 'active':E({'node':'fw_flap','closedDeg':0,'openDeg':-17,'moving':'flap 1 and flap 2 together','hinge_xz':[-840,165]},'open flaps are flatter in lv_03; the exact angle cannot be read, so this is the turn that brings the measured closed flaps level','deg')},
'rear_wing':{
 'span':S(1146,'lv_03+la_21',12,'half span 573'),
 'elements':E(3,'mainplane + 2-part flap, counted in la_21 and tr_26','count'),
 'mainplane':S({'le_x':3569,'te_x':3885,'te_top_yz':[[0,830],[150,830],[300,861],[440,871]],'lower_edge_yz':[[0,782],[90,783],[215,790],[365,813],[506,833],[560,860]]},'lv_03+tr_26',15,'spoon shape: deepest at the centre'),
 'flap_closed':S({'split_xz_centre':[3993,870],'split_xz_end':[3990,900],'te_xz':[4037,935],'half_span_moving':530},'tr_26+la_21',15),
 'flap_closed_leading_edge':E({'le_xz_centre':[3862,795],'le_xz_end':[3893,850]},'hidden under the mainplane: turned back from the open position. It would sit about 35 below the mainplane trailing edge, which leaves no slot, so one of the two is off by that much'),
 'active':S({'node':'rw_flap','closedDeg':0,'openDeg':-200,'angle_uncertainty_deg':6,'hinge_xz':[3975,911],'direction':'leading edge goes up, over and rearward (negative rotation about +X in the car glTF frame)','open_te_xz':[3908,909],'open_split_xz_centre':[3988,963],'open_le_xz_centre':[4122,978],'open_le_xz_end':[4068,945],'result':'the flap lies upside down, rear edge about 18 deg higher than the front edge at the centre; the blue IBM underside faces the sky and arches about 43 above the endplate top'},'lv_03+tr_26',12,'the 225 deg quoted in the press does not fit','deg'),
 'endplate_side_outline_xz':S([[3569,935],[4146,935],[4146,755],[4110,690],[4015,400],[3790,398],[3640,560],[3575,755]],'lv_01+lv_03',20),
 'endplate_section_yz':S([[573,935],[573,760],[560,720],[355,520],[340,420]],'la_21',15,'vertical above z 760, then slants inboard to the foot; light strip z 783-928'),
 'pillars_y':S(85,'la_21',10,'thin twin pylons under the mainplane'),
 'pillars_xz':E({'x':[3600,3760],'z':[500,795]}),
 'cross_brace_z':S([396,428],'la_21',15,'between the endplate feet'),
 'beam_wing':M(False,'2026 technical regulations','not allowed','bool')},
'rear_view':{
 'rain_light':S({'x':4150,'z':380,'housing':[102,135],'shape':'oval ring of red LEDs'},'la_21',12),
 'diffuser':S({'te_roof_z':326,'te_roof_half_width':305,'fence_y':[325,352],'fence_z':[147,292]},'la_21',15,'two planes agree within 2 mm on the roof height'),
 'brake_duct_winglets':E({'y':[370,470],'count':4},'stacked, serrated edges; counted in la_21 and pf_18')},
'floor':{
 'edge_y':S([713,745],'la_22',12),
 'x':E([455,3700],'side drawing only'),
 'underside_z':E([[700,65],[2000,75],[3100,95]],'never visible'),
 'edge':E('shallow raised lip, several small fences ahead of the rear tyre (x 2700-3050)','seen in la_22 and lv_01','text'),
 'boards_plan':S({'x':[665,1360],'outer_y':[[830,888],[1355,735]]},'la_22',15),
 'boards_side':S({'front_plate':{'x':[655,815],'z':[100,490],'count':1},'slats_z':[[310,370],[240,300],[160,220]]},'lv_01',25,'read on the plane y 900; the lowest slat carries ambipar'),
 'boards_stay':S({'x':[665,705],'y':[230,870]},'la_22',15,'thin horizontal rod from the chassis to the board'),
 'boards_las_vegas':M('single vertical element at the front of the floor board, circuit specific','FIA car presentation submissions, 2026 Las Vegas Grand Prix','in practice car 16 still had two plates with a slot (x 640-740 and 755-800), like Mexico and Sao Paulo','text')},
'suspension':{
 'front_outer':S({'type':'push-rod','upper_front_arm':[[-130,150,594],[20,576,530]],'push_rod':[[60,253,541],[20,546,419]],'lower_front_arm':[[-90,180,384],[10,566,350]]},'la_20',20,'(x,y,z), visible ends; x from la_22'),
 'front_lower_rear_arm':E([[230,185,283],[40,567,295]],'(x,y,z); partly hidden'),
 'front_steering':E('track rod in line with the lower front arm',None,'text'),
 'rear_upper_arm_fairing_z':S([512,539],'la_21',12,'arms carry wide aero fairings; push-rod'),
 'rear_arms':E({'upper_leg':[[3150,270,490],[3390,480,525]],'driveshaft_z':355},'(x,y,z); inner points hidden by the bodywork')},
'wheels':E({'front':'gloss black, nearly closed annular disc, yellow ring around the hub, small valve dots','rear':'black outer ring with a 10-spoke dark wheel visible inside, yellow ring around the hub','hub_ring_outer_diameter':135,'rim_disc_diameter_front':440},'look confirmed in the race video, same on both cars; the two diameters are judged'),
'steering_wheel':E('black carbon, small rectangular screen, UniCredit on the top bar; the back plate (seen by the driver camera) carries the white number, the Ferrari shield, a white slash, the HP disc and the driver name','la_23 and the race video','text'),
'colours':E({'red':{'hex':'#C8130E','finish':'gloss','areas':'nose, sidepods, tail, mirrors'},'white':{'hex':'#F2F2EF','finish':'gloss','areas':'cockpit surround, roll hoop, front of the engine cover'},'carbon':{'hex':'#141416','finish':'satin clear coat, weave visible','areas':'wings, halo, floor, lower chassis, suspension, wheel discs'},'hp_blue':{'hex':'#1F4FCB','finish':'gloss sticker'},'flap_blue':{'hex':'#2B6BE4','finish':'gloss','areas':'underside of the rear flap, |y| < 385'},'shell_yellow':{'hex':'#FFD21F'},'shell_red':{'hex':'#DA1A17'},'unicredit_red':{'hex':'#E2231A'},'pennzoil_yellow':{'hex':'#FFE100'},'tricolore':{'green':'#1E9E4A','white':'#F4F4F4','red':'#E3261D'},'tcam_yellow':{'hex':'#D8F000'},'hub_yellow':{'hex':'#E8D21D'}},'medians from daylight and floodlit photos, brought to neutral by eye',unit='sRGB'),
'white_red_split':{
 'side':E([[1650,622],[1950,613],[2240,614],[2360,622],[2450,640],[2528,662],[2580,670],[2635,688],[2697,730],[2756,800],[2822,912]],'(x,z) edge of the white field; then a red pinstripe (about 18 wide) and a white pinstripe (about 23 wide), then red. Read on one plane, so the part ahead of x 2500 is not exact'),
 'plan':S([[630,0],[640,150],[950,240],[1050,270],[1200,330],[1400,380],[1570,405],[1860,400],[1870,380],[2300,320],[2400,305],[2500,250],[2600,120],[2700,30],[2750,0]],'la_22+lv_03',12,'(x,|y|)')},
'las_vegas_specific':E(['no one-off car livery: the white is the normal 2026 cockpit surround (photos, qualifying and race video agree)','PENNZOIL oval replaces Shell V-Power on the rear wing endplates; PENNZOIL oval also on the halo','floor board with a single vertical element, the only change Ferrari declared to the FIA','no cooling louvres','suits black with yellow-green detail'],'seen in photos and video','list'),
'recognisability':['red nose and sidepods with a large white cockpit and engine cover area, edged by a double pinstripe','big blue HP disc on the white engine cover','stepped (serrated) top edge of the engine cover fin','rear flap that flips upside down and shows a bright blue IBM underside','large Shell pecten on an overhanging, deeply undercut sidepod with a wide, shallow inlet','all-black wings, halo and wheels with yellow hub rings','red, swept mirrors on wide red stays','black slanted rear endplates with a tricolour strip and a yellow PENNZOIL oval','T-camera: black on 16, yellow on 44','upright black floor boards ahead of the sidepods']}
json.dump(spec,open(HERE/'spec.json','w'),indent=1)
n={}
def count(o):
    if isinstance(o,dict):
        if 'tag' in o: n[o['tag']]=n.get(o['tag'],0)+1
        else: [count(v) for v in o.values()]
count(spec); print('spec.json written',n)
