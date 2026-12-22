"""Writes research/cars/haas/spec.json: f1base keys. Tags follow point 10 of the car brief."""
import json, collections
def S(v,src,err,note=None): d=dict(value=v,tag='scaled',source=src,error_mm=err); d.update(note=note) if note else 0; return d
def E(v,note=None): d=dict(value=v,tag='estimated'); d.update(note=note) if note else 0; return d
def R(v,note): return dict(value=v,tag='measured',source='research/cars/regs/regs2026.md',note=note)
A1,Q,FR,VR,LS,LT,ZV='photo 01','photo 20','photo 04','photo 02','photo 30','photo 31','photo 18'
SP={
'_about':{'frame':'design frame, mm: x rearward from the front axle, y left, z up from the ground',
 'tags':'scaled = read from a calibrated photo in research/cars/haas/photos (source and error given). measured = regulation figure. estimated = everything else: judged by eye, or a table where only some points were read (the note says which)',
 'cameras':{'photo 01':'left, 33 deg above, residual 4-8 mm','photo 02':'video, right side, level, about 15 mm','photo 04':'front, 400 mm lens at 42 m, about 8 mm','photo 18':'right, 5 mm, pre-Monza body','photo 20':'right front, 35 deg above, 13 mm','photo 30':'launch render, right side, 4 mm','photo 31':'launch render, top, about 8 mm'}},
# points read directly, kept apart from the tables that also hold filled-in points
'measurements':{
 'top_line_x_z':S([[-1293,247],[-1252,264],[-1146,305],[-933,388],[-720,457],[-507,519],[-379,559],[197,650],[346,667],[559,681],[687,687]],'photos 01, 18, 30',15),
 'halo_top_x_z':S([[747,700],[773,741],[879,832],[986,890],[1067,900],[1200,885],[1285,868],[1413,838],[1627,803]],'photos 18, 30',15),
 'cover_top_x_z':S([[2195,1018],[2275,1020],[2356,1010],[2436,991],[2559,979],[2763,946],[3069,901],[3232,880]],'video side view',10),
 'sidepod_notch':S([2522,434,379],'photos 01 + 20',8),'sidepod_rear_tip':S([2746,360,339],'photos 01 + 20',8),
 'stripe_red_front':S([1798,363,621],'photos 01 + 20',10),'stripe_red_carbon_corner':S([2664,286,519],'photos 01 + 20',10),'stripe_black_carbon_corner':S([2722,239,611],'photos 01 + 20',25),
 'white_lower_edge':S([[1248,495,321],[1809,538,179],[2365,506,140],[2563,541,172]],'photos 01 + 02',20),
 'inlet_lower_lip':S([955,466,498],'photos 01 + 02',20),'side_logo_FIX':S([1176,606,561],'photos 01 + 02',15),
 'mgm_panel_x_y_z':S([[631,828,471],[729,816,470],[613,738,108]],'photos 01 + 02',20),'zoomex_x_y_z':S([[800,846,308],[1095,786,340]],'photos 01 + 02',20),
 'widest_sidepod_half_width':S(709,LT,10,'launch body; regulation limit is 715'),
 'nose_half_width':S([[-1240,101],[-1004,105],[-739,109],[-475,119],[-210,143],[55,168],[319,185],[518,198]],'photos 04, 31',10),
 'nose_tip_z':S({'red_edge':259,'underside':206},FR,10),
 'airbox_front_y_z':S([[0,1014],[50,1002],[88,970],[108,930],[112,900]],FR,8),
 'halo_outer_half_width':S(316,FR,10),'exhaust_centre_z_at_x3340':S(563,A1,12),
 'fw_mainplane_lead_edge_z':S({'centre':[98,148],'y509':[121,179],'y630':[138,179]},FR,10,'bottom and top of the visible edge'),
 'fw_footplate_y_z':S([[764,133],[813,169],[864,176],[885,116]],FR,12),
 'rw_chord_x':S({'lead_edge':3562,'slot_1':[3870,3900],'slot_2':3979,'trail_edge':4013},A1,12),
 'rw_pod_x_z':S([[3559,994],[3578,1021],[3772,1012],[3772,928],[3645,921],[3631,887],[3653,827],[3549,861]],A1,15),
 'rw_slot_y_z':S([[506,903],[320,886],[62,877],[0,876]],FR,12,'gap between mainplane and first flap'),
 'rw_lead_edge_z':S({'centre':828,'y530':[852,880]},FR,12)},
'team':'haas','name':'TGR Haas F1 Team VF-26',
'wheelbase':S(3400,'photos 01, 18, 30',15,'496 mm rims; the regulations allow no more than 3400'),'xc':E(1800,'from the halo foot and roll hoop, using the regulation offsets'),'ride':E([32,52],'library default'),
'overall':{'length':S(5440,'photos 01, 30',20),'nose_tip_x':S(-1293,'photos 01, 30',15),'tail_x':S(4147,A1,12)},
'chassis':{'x_end':1796,
 'tip':E({'x':-1293,'round':150,'p':2.0},'tip position was read, the rounding is by eye'),
 'top':E([[-1293,262],[-1252,274],[-1146,308],[-933,388],[-720,457],[-507,520],[-379,559],[-150,606],[0,630],[197,651],[346,667],[559,681],[687,687],[800,689],[900,687],[960,678],[1010,667],[1060,657],[1120,650],[1390,648],[1500,664],[1640,706],[1742,734],[1900,738]],'ahead of x 700 from measurements.top_line_x_z, behind it by eye'),
 'bottom':E([[-1293,212],[-1200,205],[-1100,208],[-900,232],[-600,280],[-300,318],[0,334],[300,322],[600,290],[880,240],[1200,150],[1900,120]],'only the tip was read'),
 'half_width':E([[-1293,98],[-1200,106],[-1000,110],[-739,113],[-475,122],[-210,146],[55,170],[319,190],[600,222],[830,250],[960,276],[1050,284],[1300,300],[1500,320],[1780,340],[1900,340]],'ahead of x 520 from measurements.nose_half_width, behind it by eye'),
 'top_width':E([[-1293,84],[-1100,92],[-900,96],[-600,103],[-300,118],[0,134],[300,154],[600,182],[830,212],[960,236],[1050,246],[1200,250],[1400,250],[1900,250]]),
 'bottom_width':E([[-1293,60],[-1000,66],[-600,70],[-300,72],[0,76],[300,86],[600,106],[880,140],[1200,240],[1900,300]]),
 'waist':E([[-1293,.62],[-900,.72],[-600,.76],[0,.82],[600,.82],[1000,.76],[1500,.7],[1900,.7]]),
 'r_top':E([[-1293,22],[-900,24],[-600,28],[0,36],[800,44],[960,30],[1050,18],[1390,16],[1500,30],[1900,40]]),
 'opening':E({'x0':912,'round':250,'half_width':[[912,196],[1165,196],[1300,192],[1500,182],[1780,170]],'x1':1742,'p':2.1,'lip':7,'liner':150},'front edge and width read in photo 01 (20 mm)')},
'body':{'tracks':{
 'base':E([[1000,262,112],[1200,330,96],[1400,430,92],[1600,500,92],[1800,525,92],[2000,522,94],[2200,512,96],[2400,496,98],[2560,474,102],[2650,446,106],[2716,400,108],[2759,350,112],[2860,292,118],[3000,240,128],[3200,210,144],[3341,195,156]]),
 'foot':E([[985,276,240],[1200,360,176],[1400,460,150],[1600,520,140],[1800,532,134],[2000,530,130],[2200,524,124],[2400,512,122],[2560,498,126],[2650,462,130],[2716,410,136],[2759,350,144],[2860,286,158],[3000,234,178],[3200,205,206],[3341,187,228]]),
 'under':E([[948,300,384],[1100,392,345],[1248,490,312],[1400,565,262],[1600,592,214],[1809,562,180],[2000,554,160],[2200,546,148],[2400,534,144],[2560,536,164],[2650,492,172],[2716,428,180],[2759,354,192],[2860,276,208],[3000,226,232],[3200,196,260],[3341,177,278]],'follows measurements.white_lower_edge from x 1248 to 2563'),
 'pod_low':E([[946,400,440],[1100,545,400],[1250,632,386],[1400,676,362],[1600,692,322],[1800,686,286],[2000,670,258],[2200,648,236],[2400,612,218],[2560,562,214],[2650,517,216],[2716,442,226],[2759,363,240],[2860,272,262],[3000,216,292],[3200,186,322],[3341,167,340]]),
 'pod_side':E([[953,466,490],[1080,630,500],[1250,690,486],[1400,706,462],[1600,709,424],[1800,706,390],[2000,696,358],[2200,674,330],[2400,638,312],[2560,588,304],[2650,541,304],[2716,455,308],[2759,367,314],[2860,264,332],[3000,206,352],[3200,172,380],[3341,157,394]],'half-widths from photo 31, the rest by eye'),
 'pod_edge':E([[1080,574,584],[1176,612,561],[1250,632,556],[1400,642,532],[1600,630,500],[1800,606,470],[2000,574,442],[2200,538,418],[2400,486,396],[2522,436,380],[2650,396,364],[2746,356,352],[2860,262,390],[3000,206,420],[3200,166,444],[3341,144,454]],'through measurements.sidepod_notch, sidepod_rear_tip and side_logo_FIX'),
 'pod_top':E([[1032,473,649],[1100,520,647],[1200,545,642],[1400,540,624],[1600,512,598],[1800,480,572],[2000,444,548],[2200,406,524],[2400,362,498],[2560,326,480],[2760,244,486],[3000,180,498],[3200,142,506],[3341,128,512]],'inlet lip read in photo 04'),
 'pod_in':E([[1006,272,648],[1100,312,651],[1200,372,654],[1400,404,654],[1600,388,642],[1798,363,621],[2000,356,612],[2196,344,596],[2388,322,571],[2532,306,548],[2664,286,522],[2800,238,536],[3000,168,550],[3200,126,552],[3341,112,554]],'red lower edge of the stripe, photos 01 + 20 from x 1798 to 2664'),
 'valley':E([[1960,328,668],[2051,318,668],[2226,290,662],[2388,258,652],[2574,212,636],[2706,188,632],[2835,152,625],[3010,112,610],[3183,74,596],[3341,72,592]],'white edge of the stripe, mean of two solutions that differ by up to 30 mm'),
 'haunch':E([[1960,280,712],[2050,256,714],[2226,212,710],[2400,172,696],[2600,136,680],[2835,96,660],[3009,72,644],[3183,54,628],[3341,56,622]]),
 'shoulder':E([[1960,212,744],[2050,170,768],[2226,140,778],[2400,106,756],[2600,78,728],[2835,52,696],[3009,40,676],[3183,32,656],[3341,36,646]]),
 'ridge_side':E([[1960,104,752],[2050,84,812],[2226,64,850],[2400,44,812],[2600,30,764],[2835,20,718],[3009,16,692],[3183,14,670],[3341,18,656]]),
 'ridge':E([[1960,0,756],[2050,0,820],[2226,0,872],[2400,0,826],[2600,0,774],[2835,0,724],[3009,0,697],[3183,0,675],[3341,0,659]])},
 'on_chassis':{'valley':E([[990,640],[1200,634],[1420,634],[1500,640],[1860,668]]),'haunch':E([[990,652],[1200,641],[1420,641],[1500,652],[1860,706]]),'shoulder':E([[990,664],[1200,646],[1420,646],[1500,660],[1860,731]])},'inlet':E({'lip':8,'mat':'M_CarbonMatte','depth':420,'from':'pod_low','to':'pod_in'}),'tail_lip':5},
'airbox':{'stations':E([[1776,1014,850,112,92],[1840,1018,850,120,96],[1960,1020,852,124,96],[2100,1019,868,108,84],[2250,1012,890,74,60],[2400,990,900,32,36]],'front station from measurements.airbox_front_y_z, the rest by eye'),
 'shell':E([[1776,908,114,106,94],[1840,912,121,106,92],[1960,914,126,106,86],[2080,916,116,104,72],[2200,922,88,94,60],[2330,934,46,76,50],[2450,942,19,48,46],[2570,936,8,30,40],[2660,922,3,14,30]],'x, centre height, half width, height above and below the centre; replaces stations'),
 'rake':E(-3,'front edge upright in the side view'),'lip':6,'depth':260,'splitter':False,'legs':[],'leg_size':[62,22]},
'fin':{'top':E([[2100,1020],[2178,1021],[2275,1020],[2356,1010],[2436,992],[2559,976],[2763,945],[2920,922],[3069,901],[3150,890],[3232,880],[3301,868]],'measurements.cover_top_x_z, ends by eye'),
 'half_width':E([[2000,128],[2100,108],[2200,90],[2330,54],[2450,30],[2570,18],[2700,12],[2900,8.5],[3301,6]],'by eye from photos 20 and 21'),'drop':E([[2000,112],[2100,108],[2200,92],[2330,62],[2450,38],[2570,24],[2700,18],[2900,13],[3301,10]]),
 'front':E({'top':2176,'foot':2012},'slash between red and white, photo 01'),'rear':E({'top':3233,'foot':3301},'photo 01')},
'floor':{'edge':E([[1000,280],[1060,540],[1120,690],[1200,742],[1500,736],[2300,716],[3040,694]]),'top':E([[1000,86],[1400,82],[2300,88],[2900,98],[3065,104],[3400,176],[3700,300]]),'edge_z':E([[1000,74],[1400,66],[2300,70],[3065,80]]),'edge_curl':16},
'boards':{'panel':S({'x':[625,742],'y':[830,816],'z':[106,472]},'photos 01 + 02',20),'plan':E([[742,850],[900,826],[1095,786],[1290,735]],'three points read, rear end by eye'),'slat_top':S([[728,424],[790,411],[960,376],[1141,338],[1290,296]],'video side view',12),'foot':E({'x':[640,1300],'z':90,'y_out':892})},
'front_wing':{
 'elements':E([
  [[0,-1192,123,232,1,.17,.04],[110,-1190,124,232,2,.17,.04],[300,-1146,138,236,5,.16,.06],[480,-1098,152,232,6,.155,.06],[662,-1052,160,216,4,.14,.05]],
  [[112,-985,148,128,10,.08,.06],[300,-930,166,166,15,.075,.08],[480,-880,178,176,15,.075,.08],[660,-830,180,168,12,.075,.07]],
  [[118,-872,182,98,20,.08,.06],[220,-826,202,130,22,.07,.08],[340,-778,210,158,19,.065,.09],[480,-725,216,176,17.5,.065,.09],[600,-690,218,172,16.5,.065,.09],[660,-672,214,166,15.5,.065,.08]]],'leading-edge heights follow measurements.fw_mainplane_lead_edge_z; sections were never measured'),
 'moving':[1,2],'hinge':E([[112,-972,152],[660,-816,184]]),'open_deg':E(-24,'never measured'),'hangers':[235,455],
 'pylon':S({'y':[136,130],'x':[[-1107,-985],[-1143,-1015]],'z':[146,306]},'photos 01, 04',15),
 'endplate':{'side':S([[-1055,146,314],[-1030,146,330],[-960,146,350],[-900,146,376],[-840,146,404],[-760,146,414],[-640,148,412],[-500,152,404],[-465,154,290],[-430,156,168]],A1,10),'y_lead':E([[146,667],[195,652],[250,642],[285,635],[320,630],[350,632],[375,640],[414,653]],'height, half width; mean of both sides in photo 04 (12 mm)'),'y_trail':E([[146,634],[195,625],[225,620],[277,620],[325,630],[378,651],[414,660]],'as y_lead'),'flare':0,'thick':9},
 'footplate':E({'x':[-1055,-408],'inner':668,'flat_y':776,'peak_y':832,'peak_z':176,'tip_y':890,'tip_z':114,'flat_z':134},'heights follow measurements.fw_footplate_y_z'),
 'diveplane':S({'root':[[-740,271],[-600,271]],'tip':[[-930,296],[-610,298]],'y1':898},'photos 04 and 20; photo 01 (wet practice) shows the plate higher and further forward',20)},
'rear_wing':{
 'elements':E([
  [[-556,160,868,312,2.8,.085,.05],[-420,161,856,312,3.3,.09,.06],[-200,162,838,313,4.6,.095,.075],[0,162,831,313,5,.095,.08],[200,162,838,313,4.6,.095,.075],[420,161,856,312,3.3,.09,.06],[556,160,868,312,2.8,.085,.05]],
  [[-556,484,895,98,16,.09,.06],[-320,483,881,103,21,.09,.065],[0,482,871,108,25,.09,.07],[320,483,881,103,21,.09,.065],[556,484,895,98,16,.09,.06]],
  [[-556,570,917,48,27,.10,.05],[0,569,913,50,29,.10,.05],[556,570,917,48,27,.10,.05]]],'chord positions from measurements.rw_chord_x, leading-edge heights from rw_lead_edge_z; sections were never measured'),
 'flap_y':530,'hinge':E([596,926],'rear flap opens leading edge up in the photos; the hinge line itself was not read'),'open_deg':E(-22,'never measured'),'gurney':E(9),
 'endplate':{'rows':E([[933, 563, 147, 746], [905, 563, 147, 746], [860, 563, 148, 746], [800, 561, 152, 746], [760, 553, 162, 746], [735, 545, 174, 737], [700, 512, 191, 716], [650, 471, 209, 689], [600, 423, 227, 674], [550, 376, 245, 665], [505, 333, 262, 656], [462, 301, 291, 647], [424, 283, 310, 635], [385, 265, 330, 623], [360, 256, 345, 616], [345, 252, 354, 609]],'outline along the rays of photo 01, half width from photo 04 above z 700 and by slope in photo 26 below'),'thick':11,'flare':3},
 'pylons':E({'y':52,'foot':[62,190,505],'top':[150,260,826],'thick':16,'lean':18},'front edge read in photo 01'),
 'pod':S({'x':[3559,3776],'z':[925,1008],'stalk_x':[3555,3636],'half_width':23},'photos 01, 02, 04',15,'the Qatar car in photo 20 has a longer pod; not used'),'actuator':None,'brace':E([400,486,100,16],'photo 20')},
'tail':{'exhaust':{'r':E(54),'z':S(563,A1,12,'at x 3340'),'x0':-150,'x1':R(395,'exit 390-400 behind the rear axle')},'crash_z':S([262,420],'video side view',15),'crash_w':E(58),'box':E([[-260,150,105,470],[-40,132,118,452],[150,104,170,436],[330,76,232,430],[452,64,258,424],[790,58,262,419]],'rear end from the video side view (20 mm)')},
'mirrors':{'x_dx':E([-856,-736]),'y':S([484,682],FR,10),'z':S([714,758],FR,10),'sweep':66,'stalk':E([[-812,205,676],[-806,340,700],[-796,500,718]]),'arm_chord':E([96,82],'photo 20'),'arm_thick':E(15),'rear_stay':E([[-720,560,714],[-700,562,640]])},
'suspension':{'front':{'type':E('push','seen in photos 03 and 08'),'arms':E({
  'upper':{'out':[-8,590,486],'in':[[-66,130,556],[336,164,388]],'chord':74,'thick':30},'lower':{'out':[4,600,250],'in':[[-40,92,296],[372,120,300]],'chord':80,'thick':28},
  'rod':{'out':[0,580,376],'in':[[10,128,536]],'chord':52,'thick':28},'track':{'out':[-70,592,314],'in':[[-74,98,322]],'chord':60,'thick':32}},'heights read in photo 04 (10 mm); positions along the car assumed')},'rear':{'type':E('push','seen in photo 26')}},
'materials':{'M_Nut_L':{'color':'#b2dc1e','metallic':0,'roughness':.42},'M_Nut_R':{'color':'#b2dc1e','metallic':0,'roughness':.42}},
'wheels':{'cover':E({'r_in':70,'r_out':226,'dish':26,'style':'ring'}),'spokes':E(8,'counted in photo 01'),'nut_color':E({'L':[.55,.75,.03],'R':[.55,.75,.03]},'green-yellow in photos 01, 02, 08')},
'details':{'tcam':S({'x_dx':112,'z':1110,'size':[165,258,44],'post':[1014,1092],'colour_half':80,'lens':[72,115,1075],'pitch':-16,'fov':48.6},'photo 04 (height, width), video side view (position along the car)',12),'nose_cams':None,'nose_pod':{'x':E(-330),'y':S([135,258],FR,12),'z':S([473,518],FR,10),'length':E(118)},'fia_light':False,'pitot':[],'antennas':[[640,0,170]],'cam360':[700,0]},
'halo':{'ring_x':S([[1088,0,886],[1089,40,885],[1093,80,882.5],[1104,120,879],[1128,160,875],[1164,199,868],[1208,235,859],[1258,262,849],[1330,283,834],[1420,292,820],[1500,293,811],[1580,292,802],[1660,288,789]],'photos 01, 04, 20 and video side view; fit residual 2-4 mm in the pictures',12),
 'ring':E([[0,52,35],[124,48,31],[200,42,28],[250,31,27],[285,22,30]],'y, half width, half height; from the same fit'),
 'pylon_lead':S([[700,682],[739,727],[779,769],[822,808],[869,846],[915,875],[960,898],[1010,914],[1052,919]],'photos 01, 20 and video side view',15),'pylon_trail':E([[880,682],[873,724],[878,762],[905,788],[944,810],[986,828],[1030,840],[1070,847],[1110,850]]),'pylon_half':E([16.5,14,10,14,22,32,42,48,46],'half width along the pylon, from photo 04'),'fillet':E(80,'radius of the blend between hoop and pylon, by eye from photos 01, 04, 18, 20')},
'cockpit':{'windscreen':0,'pad':E({'x':[1372,1766],'y_out':256,'z':[640,756,790],'back_half':112},'outline from photos 01, 18; height from photo 04'),'headrest':{'x_dx':[-430,-62],'inner':148,'width':58,'rise':3,'rear_rise':4}},
'colors':{'primary':'#f4f5f6','secondary':'#141416','accent':'#e01a22','halo':'#f4f5f6'}}
P='/Users/osadavc/Documents/Projects/randoms/f1-explore/research/cars/haas/spec.json'; json.dump(SP,open(P,'w'),indent=1)
c=collections.Counter(); ns=0
def walk(o):
    global ns
    if isinstance(o,dict):
        if 'tag' in o and 'value' in o: c[o['tag']]+=1; ns+='source' in o; return
        for v in o.values(): walk(v)
walk(SP); print(dict(c),'with source',ns)
