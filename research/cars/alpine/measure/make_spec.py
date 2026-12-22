"""Writes ../spec.json. M = measured (regulation or data), S = scaled from a solved photo, E = estimated."""
import json,os
H=os.path.dirname(os.path.abspath(__file__))
def t(tag,v,n=None,tol=None):
    d=dict(value=v,tag=tag)
    if tol is not None: d['tol_mm']=tol
    if n: d['note']=n
    return d
M=lambda *a,**k:t('measured',*a,**k); S=lambda *a,**k:t('scaled',*a,**k); E=lambda *a,**k:t('estimated',*a,**k)
A={}
A['meta']=dict(team='BWT Alpine Formula One Team',chassis='A526',power_unit='Mercedes',drivers={'10':'Pierre Gasly','43':'Franco Colapinto'},
 event='2026 Las Vegas Grand Prix, 19-21 Nov 2026 (race start 21 Nov local)',
 frame='mm; x rearward from the front axle, y car LEFT, z up from the ground. NOTE: this frame is LEFT-handed; Blender is X=y/1000, Y=(x-wheelbase/2)/1000, Z=z/1000',
 tags='measured = regulation or data; scaled = from a photo with a solved camera (measure/cams.json); estimated = judged',
 ride_height_note='heights are for the slow-moving car (right side photo, pit exit). At speed the rear sits about 25 mm lower (front and rear photos)',upgrades_at_event='none declared (FIA car presentation submission, Las Vegas: "No updates submitted for this event")',
 bodywork_spec='Zandvoort (Gasly) / Monza (Colapinto) package: slim sidepods with bare-carbon ramp, stepped engine-cover fin, new floor, diffuser, floor board and mirrors. Both cars identical in Las Vegas except number, helmet and T-camera',
 tcam={'10':'black','43':'fluorescent yellow'})
A['wheelbase']=S(3400,'3400 (the regulation maximum) was the starting assumption; it is only confirmed by the ratio to the tyre height, which fits to 2-6 mm in the side photos',tol=15)
A['overall_length']=S(5420,tol=30); A['front_overhang']=S(1270,tol=20); A['rear_overhang']=S(750,'rear endplate edge; regulation limit wheelbase+750',tol=20)
A['overall_width']=E(1896,'widest at the rear tyres (shared mounted-width correction); the regulation LIMIT is 1900'); A['overall_height']=S(1105,'top of the T-camera bar; its antennas reach 1140',tol=10)
A['xc_cockpit_rear_plane']=E(1800,'fitted from the halo foot, roll hoop and T-camera post; regulation default is 1860',tol=40)
A['tyres']=dict(front=M(dict(dia=705,width=280,centre_y=770)),rear=M(dict(dia=710,width=375,centre_y=735)))
A['top_profile']=S([[-1270,205],[-1256,235],[-1173,288],[-1098,326],[-961,373],[-809,420],[-657,466],[-505,513],[-353,548],[-216,566],[0,600],[150,614],[243,634],[348,650],[501,659],[745,668],[1000,674],
 [1782,989],[1812,1001],[1900,1004],[2003,1003],[2118,1000],[2300,1000],[2422,994],[2494,984],[2577,970],[2678,954],[2798,933],[2943,910],[3225,874],[3305,680]],
 'centreline; gap between x 1000 and 1782 is the cockpit opening; the fin edge from 2424 to 2940 is a staircase, see engine_cover.fin',tol=10)
A['top_profile_tail']=E([[3305,680],[3420,560],[3700,470],[3900,428],[4130,424]],'behind the fin: hidden by tyre and endplate')
A['nose_bottom_profile']=S([[-1270,205],[-1250,190],[-1112,176],[-1000,190]],'nose underside ahead of the front wheel')
A['bottom_profile']=E([[-1000,190],[-800,215],[-600,232],[-400,240],[-200,225],[0,200],[200,150],[350,60],[650,34],[1700,40],[3000,48],[3400,54],[3700,150],[3850,240],[4000,275],[4130,284]],
 'under the chassis and floor: from the regulation reference plane and by eye',tol=20)
A['nose']=dict(tip_x=S(-1270,tol=10),tip_top_z=S(235),underside_z=S(176,'at x -1112, the lowest point of the tip box; 190 between the pylons',tol=8),
 shape='broad, blunt, almost rectangular tip with rounded corners; flat top, slab sides; it stays about 215 mm wide for the first 350 mm',
 half_width=S([[-1270,90],[-1240,106],[-1100,109],[-920,108],[-700,112],[-500,120],[-250,135],[0,155]],tol=8),
 pylons=S(dict(y=[95,135],z=[110,190],note='two short pylons, leaning out slightly at the foot; x is by eye, about -1180 to -990'),tol=10),
 camera_pods=S(dict(x=[-150,60],y=[130,245],z=[452,485],note='black horizontal pods, both sides, behind the front suspension upper arm'),tol=30),
 pitot_mast=S(dict(x=-100,z_base=590,z_top=825,note='single mast, L-shaped head pointing forward, slightly raked back'),tol=15),
 aerial=S(dict(x=690,z_base=666,z_top=908,note='thin whip on the centreline'),tol=20))
A['plan_half_width']=E([[-1270,90],[-1240,106],[-1100,109],[-920,108],[-700,112],[-500,120],[-250,135],[0,155],[200,175],[350,195],[500,225],[600,250],[800,285],[1000,300],[1200,305],[1400,310],[1600,310],[1782,300],[2000,290],[2200,280],[2400,265],[2600,240],[2800,200],[3000,150],[3200,105],[3400,85],[4000,75],[4130,72]],
 'nose, chassis, cockpit surround and engine cover, without sidepods. Ahead of x 0 use nose.half_width (scaled); the rest is interpolated by eye between a few points of the overhead photo, whose camera is only good to 25 mm',tol=20)
A['pink_top_half_width']=S([[-955,0],[-945,50],[-912,84],[-860,97],[-700,105],[-400,117],[0,135],[350,163],[600,197],[900,226],[960,170]],'edge of the pink tongue on the nose and chassis top; ends behind in two chamfered corners at the cockpit rim',tol=10)
A['airbox']=dict(opening=S(dict(x_lip=1782,z_top=1000,z_bottom=865,half_width=106,inner_half_width=98,shape='wide rounded rectangle, flatter on top, corners radius about 60; black carbon lip 8-10 mm'),tol=8),
 vanes=S(dict(count=2,y_top=[-38,32],y_bottom=[-58,48],note='two vertical vanes, splayed outward toward the bottom'),tol=8),
 underneath=S(dict(x=[1800,1870],z=[775,850],note='open window through the roll hoop leg below the airbox, both sides'),tol=20),
 horns=E(dict(x=[1830,2120],y=[80,160],z=[996,1004],note='small thin winglet each side of the airbox top, black'),tol=20),
 side_scoop=S(dict(x=[2010,2170],z=[895,950],note='black almond-shaped cooling exit high on each side of the cover, left photo; not visible on the right in Las Vegas, treat as left side only'),tol=20),
 tcam=S(dict(x=[1865,2020],half_span=126,z=[1070,1107],post_x=[1880,1985],post_half_width=20,antennas_y=[-47,0,40],antenna_top_z=1140),tol=10))
A['engine_cover']=dict(cover_edge=S([[1812,1001],[2300,995],[2400,975],[2500,945],[2600,908],[2700,865],[2800,812],[2900,755],[2960,715],[3100,655],[3200,620]],'upper edge of the painted cover where the black fin starts, side view',tol=15),
 fin=dict(half_thickness=E(12,'regulation maximum 25 each side'),
  steps=S([dict(x=2422,z_before=998,z_after=990),dict(x=2494,z_before=989,z_after=978),dict(x=2577,z_before=977,z_after=963),dict(x=2678,z_before=962,z_after=945),dict(x=2798,z_before=943,z_after=922),dict(x=2943,z_before=920,z_after=898)],'six saw-tooth steps down toward the rear; treads almost level, risers vertical, longer toward the rear',tol=10),
  tail=S([[2943,898],[3225,874],[3305,680]],'last straight edge, then the raked rear edge',tol=12)),
 downwash_ramp=S('a bare black carbon channel runs between the pink sidepod and the blue cover, from x 1450 at z 640 down to x 2900 at z 260; a louvre panel edge crosses it at x 2330-2500',tol=25),
 tail_exit=E(dict(x=[2950,3150],y=[60,300],z=[470,600],note='two rounded bare-carbon outlets each side of the centreline below the pink band, seen from behind'),tol=30))
A['cockpit']=dict(opening=E(dict(x_front=1010,x_rear=1700,half_width_max=255,z_edge=[672,690],z_headrest=735),'from the regulation template, the T-camera video and the front photo'),
 dash='black carbon rim with white <etoro>; wheel: black rectangular carbon wheel, central screen, green rev lights along its top left, coloured rotaries at the bottom, pink BWT strip on top')
A['halo']=dict(top_edge=S([[731,677],[788,749],[880,821],[973,877],[1076,892],[1177,882],[1287,865],[1427,840],[1508,818]],tol=12),
 bottom_edge=S([[815,690],[880,745],[956,775],[1050,812],[1165,825],[1300,806],[1437,778],[1490,745]],tol=15),
 pillar_half_width=S(12,'front view; 25 mm wide, widening to 60 at the foot'),max_half_width=S(323,'at z 800',tol=8),rear_foot=S(dict(x=1490,y=300,z=745),tol=20),
 fairing='pink painted front/outer face; bare carbon rear/inner face; thin black winglet strip along the top from y -280 to 280, z 885-893')
A['mirrors']=dict(body=S(dict(x=[986,1115],y=[482,682],z=[688,745]),'rounded box, tapering slightly outboard; bare carbon',tol=12),
 inboard_stay=S(dict(y=[180,490],z=[672,690],note='long flat horizontal carbon stay from the cockpit side, white RS TURBO 3E lettering on its front edge'),tol=10),
 outboard_support=S(dict(y=[507,512],z=[632,690],note='one thin vertical rod down to the sidepod shoulder'),tol=10),leg=E(dict(top=[1010,470,690],bottom=[1120,455,630],note='flat blade behind the stay, down to the sidepod front'),tol=25))
A['sidepod']=dict(start_x=S(1122,'triangulated from the left and right photos, y 545',tol=15),
 side_upper=S([[1122,628],[1180,644],[1300,650],[1408,640],[1500,618],[1672,574],[1908,510],[2100,458],[2228,426],[2505,357],[2700,303],[2867,256]],'pink edge against the ramp',tol=12),
 side_lower=S([[1135,478],[1165,438],[1255,378],[1350,322],[1450,262],[1533,214],[1575,200],[1700,197],[2300,198],[2880,200]],tol=12),
 front_edge=S([[1122,628],[1150,590],[1152,540],[1142,503],[1135,478]],'inlet edge: slightly concave, black carbon lip',tol=12),
 plan_outer=E([[1122,545],[1200,600],[1300,640],[1500,685],[1700,705],[1900,705],[2100,690],[2300,650],[2500,590],[2700,510],[2880,430]],tol=25),
 inlet_lower_lip=E(dict(z_outer=500,z_inner=445),'mostly hidden behind the suspension',tol=30),inlet=S(dict(shape='wide shallow letterbox, rounded outer corners (radius about 50)',y=[245,560],z_top=610,lip_z=[605,632],note='the top lip overhangs forward'),tol=20),
 undercut=E(dict(depth=200,at_x=[1150,1900],note='deep black undercut; the lower pink edge climbs forward from z 200 at x 1550 to z 478 at x 1135'),tol=50),
 belt_line=E('a soft crease runs through the pink from (1200,430) to (1900,265) and fades at x 2300',tol=20),
 max_top_z=S(650),end_x=S(2885,tol=15))
A['floor']=dict(edge_max_y=E(756,'hidden behind the board and the pod; the regulation LIMIT is 770'),edge_z=S([100,165],'lip above the floor edge, silver hinge fittings at x 2290 and 2780',tol=15),black_strip=S([[1560,197],[2880,200],[2880,150],[1560,150]],'carries Delphi, MISSION, TRAK RACER, JAAQ',tol=10),
 floor_board_y=E([790,860],'side photos do not show y'),floor_board=S(dict(x=[640,1330],z=[95,490],note='upright board ahead of the sidepod: a tall mast at the front (x 640-750, top z 490), a big panel with MAVIS.COM (z 290-385), then three horizontal slats stepping back and down (tops z 285, 240, 190); a metal stay joins it to the chassis at (900,300,430)'),tol=25),
 rear='curled "dog-ear" flap ahead of the rear tyre with L-shaped profiles; pink inner faces at (3300,±520,140-270) seen from behind',
 diffuser=E(dict(half_width=350,exit_z=270,note='upper edge arched; vertical fences and stacked small slats outboard at y 360-470'),tol=30))
A['crash_structure']=S(dict(rear_x=4135,z=[262,428],half_width=50,note='tall box; SEALSQ in white on each side'),tol=20)
A['rear_light']=S(dict(shape='upright oval LED ring, white in the pits, red when lit',z=[303,410],y=[-45,45],ring_width=18),tol=8)
A['exhaust']=E(dict(x=3795,z=520,dia=110,note='single pipe above the crash structure, between the rear wing pylons'),tol=30)
A['front_wing']=dict(elements=S(3),span=S(dict(profiles_to_y=668,footplates_to_y=893),'regulation LIMITS are 675 and 900'),chord=E(dict(centre=[-1255,-760],tip=[-1010,-420],note='swept back about 20 degrees'),tol=25),
 mainplane_leading_edge_z=S([[0,96],[100,97],[275,108],[400,123],[530,143],[650,156]],'gull shape: low in the middle, rising to the endplate',tol=5),
 mainplane_underside_z=S([[0,80],[275,90],[650,140]],tol=8),slot_z=S([[125,170],[300,176],[480,195]],tol=8),
 top_flap_trailing_edge_z=S([[125,200],[200,228],[300,250],[400,262],[450,263],[500,246],[545,212]],'arched: highest at y 425, falling to the endplate and to the nose',tol=6),
 flap_plan='first flap y 0-600, runs under the nose; second flap from the nose side to y 555; two slot brackets per side at y 275 and 590',
 endplate=S(dict(plane_y=[640,680],outline_xz=[[-412,152],[-470,285],[-477,367],[-540,369],[-552,327],[-820,336],[-875,302],[-950,260],[-995,220],[-1010,172],[-920,156]],top_fence='carbon S-curved leading edge, peak z 392 at x -630, y 600',note='pink panel outline; it leans outward at the bottom'),tol=12),
 diveplane=S(dict(x=[-872,-545],y=[600,893],z=[333,350],note='one straight thin carbon blade, almost level, right out to y 893'),tol=10),
 footplate=S(dict(x=[-1050,-400],y=[660,893],z_flat=103,tunnel=dict(y=[755,893],z_top=157,note='outer end curls up into a half-pipe'),note='front end is a rounded nose at x -1050, z 102-170'),tol=10),
 straight_mode=E(dict(angle_deg=-28,note='both flaps lie almost flat (overhead race photo); angle from the shared regulation default')))
A['rear_wing']=dict(elements=S(3,'mainplane plus a two-part flap (launch photo from above, race photos)'),half_span=S(575,'equals the regulation limit'),top_z=S(937,tol=8),
 mainplane_x=E([3600,3820],'hidden behind the endplates'),mainplane=S(dict(leading_edge_z=[[0,790],[300,808],[575,850]],trailing_edge_z=862,note='smile shape: 60 mm lower in the middle'),tol=20),
 flap_1=E(dict(x=[3825,3912],z=[862,896])),flap_2=E(dict(x=[3915,4030],z=[888,937]),'black rear face with ALPINE'),
 moving_half_span=E(530,'regulation LIMIT; the joint is not visible in any photo'),
 mechanism=dict(type='Alpine style: opens the other way to a DRS flap. In straight mode the flap TRAILING edge drops and the flap lies almost flat behind the mainplane',direction='trailing edge DOWN',
  hinge=E(dict(x=3905,z=888),'axis across the car, between the two flap parts',tol=25),open_angle_deg=E(-32,'negative = trailing edge down; the angle that makes the closed chord line level',tol=8),
  seen=S('car 43, race: flap flat in the right side photo (sat5) and in the overhead photo (rf_col1)')),
 actuator_pod=S(dict(x=[3700,3990],y=[-45,45],z=[955,1015],note='smooth black teardrop pod on a short curved leg on the mainplane, blunt rear face, thin external push rod at the rear (3990, z 940-1010); no winglet on the pod in Las Vegas (the Qatar pod has one)'),tol=20),
 pylons_side=E(dict(top=[3650,790],bottom=[3480,560],chord=95),'hidden behind the endplates in side photos'),pylons=S(dict(count=2,y=[55,75],note='swan-neck blades, meet the mainplane from below in front'),tol=25),
 endplate=S(dict(plane_y_top=575,lower_y=360,kink_z=[480,740],outline_xz=[[3590,820],[3600,900],[3632,940],[4145,940],[4145,745],[4035,430],[3900,390],[3800,430],[3740,600],[3705,643],[3610,770]],pink_panel_xz=[[4128,933],[3628,930],[3603,900],[3592,830],[3612,770],[3705,645],[3800,652],[3950,678],[4135,718]],light_strip='red LED strip in the trailing edge, z 755-925'),tol=15))
A['suspension']=dict(front_x=E('all x values of the front arms are by eye: only the front view shows them clearly'),front=S(dict(type='pull rod',upper_arm=dict(inner=[-20,140,575],outer=[0,560,525]),pull_rod=dict(inner=[120,190,365],outer=[0,555,500]),upper_rear_arm=dict(inner=[330,260,355],outer=[40,560,470]),lower_arm=dict(inner=[0,140,330],outer=[0,560,310]),track_rod=dict(inner=[-60,170,290],outer=[-50,560,280]),note='upper arm drops 7 degrees toward the wheel; white ALPINE on its upper face'),tol=20),
 rear=E(dict(type='push rod',upper_arm=dict(inner=[3150,90,500],outer=[3380,520,540]),lower_arm=dict(inner=[3200,90,215],outer=[3400,540,240]),driveshaft_z=355),'type from published technical data; arms from the rear photo'))
A['wheels']=dict(front=S('dark carbon disc; TWO printed rings: outer ring diameter 390, 32 wide, inner ring diameter 262, 25 wide',tol=10),rear=S('open wheel with about 7 split spokes; ONE printed ring, diameter 392, 32 wide',tol=10),
 ring_art='see livery/wheel_ring.svg: ten words MODO alternating hot pink and cyan blue between star pairs, thin blue edge lines on black; at speed it blurs to violet-blue',hub='yellow-green wheel nut end on track',note='Qatar uses plain pink rings: do not copy')
A['colours']=dict(note='sRGB base colours for artwork; samples from Las Vegas photos in brackets (median, bright quartile)',
 pink=dict(hex='#EE8FBC',finish='gloss',samples=['#D688B1','#E89BC7'],broadcast='#CF66A8'),blue=dict(hex='#0A62B0',finish='gloss metallic, flips to #19A5E6 in highlights and to #0A2C66 in shade',samples=['#075AA4','#087DC3']),
 nose_blue=dict(hex='#0B47A1',finish='gloss metallic'),bwt_navy=dict(hex='#0B2478',finish='gloss',samples=['#041D62','#0A2C86']),white=dict(hex='#F1F4F5',finish='gloss'),black=dict(hex='#0D0D10',finish='gloss'),
 carbon=dict(hex='#1B1B1F',finish='bare 2x2 twill, satin on the fin, floor and ramp; gloss on the nose tip'),mavis_yellow=dict(hex='#F3E51B'),ring_yellow=dict(hex='#D9E021'),rings_pink=dict(hex='#F0218F'),rings_blue=dict(hex='#1F9BEA'),turquoise=dict(hex='#19BFD0'))
A['recognise']=['Bright pink sidepods with a huge navy BWT outlined in white','Pink halo and a pink tongue down the nose, with a blue nose cap and white Alpine arrow, black carbon tip','Metallic blue engine cover with a pink diagonal band behind it and white eni with the six-legged dog','Black stepped (saw-tooth) fin with a white 10 or 43','Black carbon ramp between the pink sidepod and the blue cover','Pink front wing flaps with BWT and pink Adobe endplates','Rear wing: black with a wide white ALPINE from behind, pink BWT from the front, pink eni endplates, dark pod on top','Violet-blue printed wheel rings, two on each front wheel','Yellow MAVIS.COM on the black floor board','Turquoise helmet (Gasly, black T-camera) or white and yellow helmet (Colapinto, yellow T-camera)']
# --- every scaled value must name its calibrated photo and its error, or the script stops
Q,V,F,R,T,ST,Q43='qatar_fri_gasly_side_left','vegas_thu_gasly_side_right','vegas_fri_gasly_front_tele','vegas_fri_gasly_rear','vegas_sat_colapinto_top','studio_vegas_side_left','qatar_fri_colapinto_rear34_left'
PHOTO={'wheelbase':([Q,V,Q43],25),'overall_length':([Q,V],30),'front_overhang':([Q],20),'rear_overhang':([Q,V],20),'overall_height':([F,Q],10),'top_profile':([Q,V],15),'nose_bottom_profile':([Q],12),
'nose.tip_x':([Q],10),'nose.tip_top_z':([Q],10),'nose.underside_z':([Q],8),'nose.half_width':([F],8),'nose.pylons':([F],10),'nose.camera_pods':([F,V],30),'nose.pitot_mast':([Q,V,Q43],45),'nose.aerial':([Q,V,Q43],35),
'pink_top_half_width':([F],10),'airbox.opening':([F,Q],8),'airbox.vanes':([F],8),'airbox.underneath':([V],20),'airbox.side_scoop':([Q43,Q],20),'airbox.tcam':([F,Q],10),'engine_cover.cover_edge':([Q,V],15),'engine_cover.fin.steps':([Q,V],15),'engine_cover.fin.tail':([Q,V],15),'engine_cover.downwash_ramp':([Q,V],25),
'halo.top_edge':([Q],12),'halo.bottom_edge':([Q],15),'halo.pillar_half_width':([F],3),'halo.max_half_width':([F],8),'halo.rear_foot':([Q,F],20),'mirrors.body':([F,Q],15),'mirrors.inboard_stay':([F],10),'mirrors.outboard_support':([F],10),
'sidepod.start_x':([Q,V,Q43],15),'sidepod.side_upper':([Q,V],12),'sidepod.side_lower':([Q,V],12),'sidepod.front_edge':([Q,V],12),'sidepod.inlet':([F],20),'sidepod.max_top_z':([Q],12),'sidepod.end_x':([V],15),'floor.edge_z':([V],15),'floor.black_strip':([V,Q],10),'floor.floor_board':([V],25),
'crash_structure':([V],20),'rear_light':([V,R],15),'front_wing.elements':([F],0),'front_wing.span':([F],10),'front_wing.mainplane_leading_edge_z':([F],6),'front_wing.mainplane_underside_z':([F],8),'front_wing.slot_z':([F],8),'front_wing.top_flap_trailing_edge_z':([F],8),'front_wing.endplate':([V,F],15),'front_wing.diveplane':([V,F],12),'front_wing.footplate':([V,F],12),
'rear_wing.elements':([R],0),'rear_wing.half_span':([R,F],10),'rear_wing.top_z':([V],10),'rear_wing.mainplane':([V,R],20),'rear_wing.mechanism.seen':([T],0),'rear_wing.actuator_pod':([V],20),'rear_wing.pylons':([R],15),'rear_wing.endplate':([V,R],20),'suspension.front':([F],20),'wheels.front':([V],10),'wheels.rear':([V],10)}
used=set(); count={}
def walk(o,p=''):
    for k,x in o.items():
        q=p+'.'+k if p else k
        if not isinstance(x,dict): continue
        if 'tag' in x and 'value' in x:
            if x['tag']=='scaled':
                if q not in PHOTO: raise SystemExit('scaled without a photo: '+q)
                x['photos'],x['tol_mm']=PHOTO[q]; used.add(q)
            count[x['tag']]=count.get(x['tag'],0)+1
        else: walk(x,q)
walk(A)
if set(PHOTO)-used: raise SystemExit('photo named for a value that is not scaled: '+str(set(PHOTO)-used))
print(count)
json.dump(A,open(os.path.join(H,'..','spec.json'),'w'),indent=1,ensure_ascii=False); print(len(A),'sections')
