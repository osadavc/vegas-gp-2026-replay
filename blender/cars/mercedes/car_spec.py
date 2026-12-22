"""Mercedes W17 as raced at Las Vegas 2026: every number of the car, with where it comes from.
Frame: x rearward from the front axle, y left, z up, mm. Key names follow blender/lib/f1base/spec.py.

Tags: measured = official or regulation value; scaled = read from photographs or video through fitted cameras (wheelbase 3400 assumed);
estimated = judged from pictures without a fit. Sources (files in research/cars/mercedes/photos): vr/vl = lv_01/lv_02, zan = zan_01, front views = zan_02,
suz = suz_01, ka10/ka12/gr4 = launch_01/02/03, mel = mel_01, lvtop = lv_20, tcam = lv_05/lv_06, rw = rw_open_closed, regs = research/cars/regs."""


def m(v, src='regs'): return {'value': v, 'tag': 'measured', 'source': src}
def s(v, src='vr, vl, zan'): return {'value': v, 'tag': 'scaled', 'source': src}
def e(v, src='pictures'): return {'value': v, 'tag': 'estimated', 'source': src}


SPEC = {
 'team': 'mercedes', 'name': 'Mercedes-AMG F1 W17 E Performance',
 'wheelbase': m(3400, 'regulation maximum, checked with tyre sizes in five photographs (measure/wbt.py): 3250 fits about 3 to 4 times worse'), 'xc': s(1810, 'roll hoop, mirrors, halo foot; +-30 mm'),

 'chassis': {
  'tip': s({'x': -1244, 'round': 62, 'p': 2.0}),
  'top': s([[-1244, 252], [-1212, 262], [-1155, 293], [-1099, 326], [-1042, 352], [-985, 382], [-872, 431], [-758, 460], [-644, 490], [-530, 518], [-415, 546], [-300, 570],
            [-200, 592], [-90, 615], [18, 634], [157, 647], [273, 655], [388, 662], [504, 676], [620, 684], [760, 691], [880, 688], [960, 676], [1050, 660], [1150, 651], [1290, 648],
            [1400, 652], [1460, 676], [1520, 722], [1590, 758], [1680, 768], [1800, 764], [1900, 756]], 'vr, zan, suz averaged; cockpit rim from ka10'),
  'bottom': s([[-1244, 206], [-1186, 201], [-1085, 222], [-1051, 233], [-800, 260], [-385, 298], [-150, 304], [0, 300], [275, 282], [460, 256], [700, 236], [900, 214], [1200, 140], [1900, 112]], 'vr, zan'),
  'half_width': s([[-1244, 62], [-1175, 82], [-1132, 95], [-1026, 99], [-900, 102], [-791, 113], [-563, 126], [-318, 138], [-50, 147], [97, 163], [214, 173], [430, 191], [690, 217], [790, 231],
                   [930, 250], [1050, 274], [1200, 292], [1320, 306], [1420, 326], [1540, 346], [1700, 362], [1900, 368]], 'ka12, lvtop'),
  'top_width': e([[-1244, 40], [-1132, 66], [-900, 74], [-563, 92], [-50, 108], [214, 128], [430, 146], [690, 174], [930, 206], [1050, 224], [1300, 246], [1500, 284], [1700, 312], [1900, 318]]),
  'bottom_width': e([[-1244, 36], [-1026, 60], [-600, 70], [-300, 72], [0, 78], [300, 92], [600, 112], [880, 146], [1200, 236], [1900, 290]]),
  'waist': e([[-1244, .5], [-1026, .58], [-733, .70], [-467, .78], [0, .84], [350, .86], [700, .87], [900, .84], [1100, .82], [1500, .78], [1900, .74]], 'height of the teal line in side view'),
  'r_top': e([[-1244, 40], [-900, 60], [-300, 66], [0, 64], [700, 54], [1000, 44], [1300, 40], [1500, 62], [1900, 66]]),
  'r_waist': e([[-1244, 40], [-600, 60], [0, 60], [900, 70], [1300, 90], [1900, 140]]),
  'r_bottom': e([[-1244, 40], [-600, 36], [0, 36], [900, 48], [1900, 60]]),
  'crown': e([[-1244, 12], [-900, 22], [-467, 24], [0, 24], [400, 18], [800, 14], [1000, 6], [1900, 4]], 'side view: teal edge against centreline'),
  'x_end': 1890,
  'opening': s({'x0': 968, 'round': 300, 'half_width': [[968, 176], [1200, 188], [1400, 178], [1560, 166], [1800, 160]], 'x1': 1740, 'p': 2.4, 'lip': 12, 'liner': 150}, 'ka12, lv_14, tcam'),
 },

 # sidepods and engine cover: front lip swept forward at the top, steep ramp down to the teal edge, broad shoulder beside the driver, narrow spine, wide flat tail
 'body': {
  'tracks': {
   'base':       e([[1180, 292, 112], [1300, 366, 100], [1420, 470, 97], [1600, 566, 95], [1800, 594, 93], [2100, 580, 92], [2400, 520, 94], [2650, 440, 100], [2850, 330, 108], [3050, 240, 120], [3372, 185, 138]], 'zan, ka10, front views'),
   'foot':       e([[1185, 300, 212], [1300, 382, 186], [1400, 486, 174], [1550, 572, 162], [1800, 606, 150], [2100, 592, 148], [2400, 535, 150], [2650, 452, 158], [2850, 330, 176], [3050, 205, 192], [3372, 150, 205]], 'zan, ka10'),
   'under':      e([[935, 246, 458], [1050, 326, 398], [1200, 428, 344], [1300, 518, 310], [1400, 596, 290], [1550, 656, 276], [1800, 682, 266], [2100, 670, 260], [2400, 598, 260], [2620, 510, 266], [2760, 410, 280], [2880, 270, 300], [3050, 172, 316], [3372, 128, 330]], 'ka10, front views'),
   'lip_low':    e([[985, 366, 498], [1100, 452, 470], [1250, 564, 420], [1400, 662, 388], [1550, 704, 362], [1800, 712, 344], [2100, 699, 324], [2400, 622, 312], [2620, 524, 312], [2760, 420, 322], [2880, 282, 372], [3050, 186, 430], [3372, 138, 470]], 'ka10, front views, ka12 plan'),
   'lip_out':    e([[1070, 516, 548], [1180, 612, 530], [1300, 682, 500], [1420, 707, 462], [1550, 712, 424], [1700, 712, 392], [1850, 709, 382], [2100, 684, 356], [2400, 582, 332], [2620, 487, 330], [2760, 414, 346], [2880, 330, 452], [3000, 292, 530], [3150, 256, 574], [3372, 224, 590]], 'ka10, front views'),
   'edge':       s([[1130, 578, 588], [1200, 642, 584], [1290, 690, 568], [1400, 708, 532], [1480, 711, 490], [1580, 711, 442], [1700, 708, 418], [1850, 700, 406], [2000, 673, 390], [2150, 632, 368], [2300, 583, 350], [2450, 532, 344], [2600, 468, 346], [2750, 402, 366], [2880, 336, 468], [3000, 298, 546], [3150, 260, 586], [3372, 226, 600]], 'teal line: vr, vl (height), ka12, lvtop (plan)'),
   'ramp':       s([[1062, 440, 622], [1200, 480, 634], [1350, 520, 622], [1500, 545, 560], [1600, 548, 520], [1700, 546, 502], [1862, 546, 488], [2000, 533, 476], [2135, 510, 462], [2250, 484, 452], [2365, 455, 446], [2500, 415, 442], [2650, 368, 446], [2750, 338, 460], [2900, 286, 530], [3000, 262, 574], [3150, 226, 604], [3372, 198, 618]], 'silver slashes matched between side and top views'),
   'crest':      s([[932, 248, 612], [1000, 274, 634], [1100, 296, 646], [1290, 336, 648], [1430, 360, 642], [1560, 372, 629], [1700, 379, 623], [1862, 392, 612], [2000, 392, 602], [2135, 385, 590], [2250, 370, 580], [2365, 348, 572], [2500, 314, 562], [2650, 268, 556], [2750, 242, 556], [2900, 206, 580], [3000, 188, 602], [3150, 166, 618], [3372, 164, 630]], 'upper ends of the silver slashes'),
   'panel':      e([[1880, 366, 676], [2000, 362, 668], [2150, 350, 654], [2300, 320, 634], [2500, 262, 612], [2700, 210, 600], [2900, 172, 604], [3050, 152, 614], [3372, 148, 634]], 'TeamViewer panel'),
   'shoulder':   e([[1880, 324, 742], [2000, 318, 733], [2100, 310, 722], [2200, 294, 706], [2350, 258, 680], [2500, 218, 660], [2700, 172, 636], [2900, 142, 624], [3050, 132, 626], [3372, 132, 637]], 'ka10, ka12'),
   'deck':       e([[1880, 240, 764], [2000, 236, 760], [2100, 226, 756], [2200, 212, 748], [2350, 186, 728], [2500, 160, 706], [2700, 132, 672], [2900, 112, 646], [3050, 108, 636], [3372, 112, 640]], 'ka12: flat shoulder with the E stickers'),
   'ridge_low':  e([[1880, 160, 768], [2000, 164, 772], [2100, 156, 782], [2200, 146, 790], [2350, 134, 784], [2500, 118, 762], [2700, 96, 716], [2900, 82, 672], [3050, 78, 648], [3372, 86, 641]], 'SOLERA line: ka10, ka12'),
   'ridge_mid':  e([[1880, 84, 770], [2000, 110, 800], [2080, 124, 858], [2160, 112, 906], [2300, 94, 908], [2450, 76, 872], [2600, 60, 818], [2800, 46, 738], [3000, 40, 672], [3200, 44, 645], [3372, 56, 641]], 'Microsoft panel: ka10, ka12'),
   'ridge_top':  e([[1880, 40, 772], [2000, 58, 812], [2080, 74, 910], [2160, 70, 982], [2300, 52, 988], [2450, 38, 950], [2600, 28, 884], [2800, 22, 790], [3000, 20, 700], [3200, 22, 648], [3372, 28, 641]], 'ka10, zan'),
   'ridge':      s([[1880, 0, 772], [2000, 0, 816], [2080, 0, 928], [2160, 0, 1006], [2240, 0, 1020], [2330, 0, 1012], [2447, 0, 982], [2556, 0, 934], [2650, 0, 890], [2770, 0, 830], [2870, 0, 780], [2980, 0, 725], [3095, 0, 680], [3210, 0, 652], [3330, 0, 642], [3372, 0, 641]], 'vr, zan'),
  },
  'on_chassis': {'panel': [[930, 622], [1000, 641], [1070, 646], [1150, 643], [1290, 641], [1400, 644], [1460, 648], [1600, 662], [1880, 676]], 'shoulder': [[930, 640], [1000, 654], [1070, 652], [1150, 648], [1290, 646], [1400, 650], [1460, 668], [1520, 700], [1600, 726], [1880, 742]]}, 'inlet': {'lip': 9, 'depth': 280, 'from': 'under', 'to': 'crest'}, 'tail_lip': 5, 'smooth': 1.6,
 },
 'airbox': {
  'stations': e([[1796, 1008, 842, 114, 80], [1850, 1018, 832, 125, 90], [1950, 1021, 818, 128, 98], [2060, 1021, 812, 122, 104], [2160, 1018, 834, 104, 96], [2260, 1006, 868, 72, 66], [2400, 968, 884, 26, 34]], 'top and bottom line from vr; widths judged from front views'),
  'rake': -15, 'lip': 9, 'depth': 260, 'splitter': False, 'legs': e([[[1846, 62, 846], [1838, 104, 776]], [[1990, 60, 850], [2010, 110, 790]]]), 'leg_size': [56, 22],
 },
 'fin': {'top': s([[2300, 1008], [2391, 1012], [2508, 1000], [2624, 976], [2741, 959], [2858, 940], [2974, 925], [3091, 910], [3208, 893], [3264, 882]]), 'bottom': s([[2300, 960], [2447, 940], [2650, 850], [2870, 740], [3095, 650], [3306, 636]]), 'thick': e(11)},

 'floor': {
  'edge': s([[1080, 300], [1110, 560], [1150, 700], [1220, 760], [1500, 762], [2000, 745], [2300, 720], [2600, 700], [3052, 690]], 'ka12, mel; regulation limit 770'),
  'top': s([[1080, 88], [1400, 86], [2300, 92], [2690, 100], [2900, 110], [3052, 112], [3400, 180], [3700, 300]], 'vr, zan'), 'edge_z': s([[1080, 86], [1200, 78], [1400, 70], [2300, 74], [3052, 84]], 'vr, zan'),
  'edge_curl': 18, 'rear_half_width': 352, 'x_cut': 3052, 'x_end': 3700, 'exit_z': 292, 'kick': 2800, 'corner_slots': 4,
 },
 # floor board in the Las Vegas specification: tall front post and window above the Signify panel, two lower slats
 'boards': {
  'plan': e([[655, 846], [860, 840], [1100, 818], [1330, 770]], 'ka12: 831; rear end from mel'),
  'slats': s([[[655, 184], [1112, 180], [1112, 345], [655, 345]], [[1112, 180], [1318, 178], [1262, 246], [1112, 345]], [[655, 122], [1330, 118], [1326, 168], [655, 172]], [[660, 62], [1325, 60], [1325, 106], [660, 110]]], 'vr, vl'),
  'thick': 9, 'lean': 6, 'foot': {'x': [555, 1330], 'width': 130, 'z': 66}, 'posts': [], 'brace': e([[742, 832, 330], [742, 210, 318]]), 'vanes': 5,
 },

 'front_wing': {
  'elements': e([
   [[0, -1240, 110, 206, 1.5, .085, .05], [100, -1230, 110, 212, 2.5, .085, .05], [260, -1176, 123, 196, 6, .085, .07], [400, -1125, 141, 190, 8, .085, .07], [510, -1079, 150, 178, 8, .085, .07], [606, -1025, 154, 157, 7, .085, .06], [668, -986, 150, 138, 4, .085, .05]],
   [[104, -1012, 132, 124, 8, .08, .06], [230, -980, 146, 134, 11, .08, .07], [320, -952, 166, 144, 12, .075, .08], [450, -912, 178, 152, 12, .075, .08], [558, -874, 182, 152, 11, .075, .08], [668, -842, 176, 150, 9, .075, .07]],
   [[108, -884, 160, 62, 36, .08, .06], [200, -856, 180, 78, 30, .075, .07], [310, -806, 204, 80, 24, .07, .08], [450, -750, 214, 120, 18, .065, .09], [575, -706, 220, 128, 18, .065, .09], [668, -682, 214, 122, 13, .065, .08]]], 'leading edges, gaps and trailing edges in plan from ka12 and lvtop (fits 1.4 and 2.8 px); heights, angles, thickness and camber judged from front views'),
  'moving': [2], 'hinge': s([[108, -878, 166], [668, -676, 220]]), 'open_deg': e(-19, 'video: only the last flap moves'), 'gurney': 0, 'hangers': [235, 455],
  'pylon': e({'y': 74, 'x': [-1160, -1000], 'thick': 22, 'top_y': 62}, 'gr4'),
  'endplate': {'side': s([[-1036, 188, 247], [-1012, 115, 285], [-985, 98, 306], [-960, 96, 322], [-860, 96, 375], [-600, 95, 383], [-476, 95, 385], [-446, 95, 240], [-430, 95, 185], [-402, 95, 112]], 'vr, zan'), 'y': e([[-1036, 668], [-800, 672], [-600, 676], [-402, 682]], 'front views'), 'flare': 0, 'thick': 11},
  'footplate': {'plan': s([[-1040, 694], [-985, 766], [-937, 860], [-900, 889], [-700, 893], [-386, 890]], 'ka12, lv_07'), 'z': s([[-1040, 104], [-800, 97], [-600, 97], [-386, 100]], 'zan'), 'arch': 0, 'lip': 0, 'thick': 9},
  'diveplane': e({'x': [-870, -680], 'z': [374, 382], 'y1': 912, 'twist': 0}, 'front views'), 'strakes': [],
 },

 'rear_wing': {
  'elements': e([
   [[-572, 172, 852, 366, -1, .085, .05], [-430, 172, 834, 360, 1.5, .09, .07], [-312, 172, 822, 354, 4, .09, .08], [-120, 172, 808, 344, 6.5, .09, .09], [0, 172, 804, 342, 7, .09, .09], [120, 172, 808, 344, 6.5, .09, .09], [312, 172, 822, 354, 4, .09, .08], [430, 172, 834, 360, 1.5, .09, .07], [572, 172, 852, 366, -1, .085, .05]],
   [[-572, 546, 866, 74, 11, .09, .06], [-420, 534, 864, 84, 15, .09, .07], [0, 512, 858, 96, 19, .09, .08], [420, 534, 864, 84, 15, .09, .07], [572, 546, 866, 74, 11, .09, .06]],
   [[-572, 612, 886, 62, 24, .08, .05], [-420, 608, 890, 68, 27, .08, .06], [0, 596, 890, 82, 28, .08, .06], [420, 608, 890, 68, 27, .08, .06], [572, 612, 886, 62, 24, .08, .05]]], 'leading edge, slot gap and trailing edge read in vr and zan; twist, thickness and camber judged'),
  'flap_y': 534, 'hinge': e([640, 912], 'behaves like the old DRS: the front edge of the flap lifts, hinge near its trailing edge'), 'open_deg': e(-32), 'gurney': 6,
  'endplate': {'rows': e([[940, 558, 162, 757], [935, 558, 160, 757], [905, 558, 160, 755], [860, 558, 160, 753], [765, 557, 160, 750], [735, 553, 176, 735], [680, 528, 240, 712], [610, 462, 292, 688], [500, 380, 382, 645], [450, 362, 400, 626], [410, 354, 409, 610], [325, 352, 430, 605]], 'outline x, z read in vr and zan; y from the regulation volumes'), 'thick': 11, 'flare': 10},
  'pylons': e({'y': 52, 'foot': [48, 128, 540], 'top': [186, 300, 812], 'thick': 14, 'lean': 0}, 'zan, mel'), 'actuator': s({'x': [177, 431], 'z': 984, 'r': [27, 25], 'strut': False}, 'vr'), 'brace': None,
 },
 'tail': {'light_frame': e({'z': 367, 'size': [98, 150], 'border': 14}, 'lv_09'), 'exhaust': e({'r': 57, 'z': 520, 'x0': -150, 'x1': 395})},

 # inner end, outer end: y, front x, rear x, bottom z, top z of the housing; stay: blade under the nu mark, its inner end bends down to the cockpit side
 'mirrors': {'x_dx': s([-810, -738], 'launch_02, 15 mm'), 'y': s([474, 676], 'launch_02 and onboard still 60 s, 15 mm'), 'z': s([686, 754], 'zan_01, launch_01, 5 mm'), 'sweep': 72,
  'ends': e([[474, 1000, 1070, 694, 754], [676, 1066, 1118, 670, 740]], 'onboard still 60 s, about 10 mm'), 'stay': e({'y': [206, 484], 'x': [992, 1076], 'z_front': 694, 'z_rear': 675, 'z_foot': 636, 'thick': 13}, 'onboard still 60 s, about 10 mm'),
  'rear_stay': e([[-778, 612, 682], [-762, 604, 560]], 'onboard still, zan_01')},

 'suspension': {
  'front': {'type': m('push', 'team press kit'), 'arms': {
     'upper': e({'out': [60, 572, 528], 'in': [[-29, 146, 600], [430, 186, 588]], 'chord': 76, 'thick': 24}, 'front views, plan ka12'),
     'lower': e({'out': [-30, 588, 318], 'in': [[-125, 122, 366], [300, 140, 352]], 'chord': 78, 'thick': 24}, 'front views, plan ka12'),
     'rod':   e({'out': [6, 556, 400], 'in': [[30, 150, 612]], 'chord': 46, 'thick': 20}, 'front views'),
     'track': e({'out': [-128, 584, 356], 'in': [[-126, 136, 424]], 'chord': 50, 'thick': 18}, 'front views')}},
  'rear': {'type': m('push', 'team press kit'), 'arms': {
     'upper': e({'out': [6, 512, 506], 'in': [[-250, 190, 556], [40, 120, 566]], 'chord': 92, 'thick': 25}, 'ka12, mel'),
     'lower': e({'out': [-10, 520, 218], 'in': [[-233, 236, 250], [110, 100, 250]], 'chord': 92, 'thick': 27}, 'ka12'),
     'rod':   e({'out': [-20, 500, 262], 'in': [[-130, 120, 500]], 'chord': 48, 'thick': 20}, 'ka12'),
     'track': e({'out': [128, 510, 264], 'in': [[150, 98, 290]], 'chord': 52, 'thick': 18}), 'shaft': e({'out': [12, 520, 340], 'in': [[12, 100, 304]], 'chord': 60, 'thick': 38}, 'ka12')}},
 },
 'wheels': {
  'front': {'r': m(352.5), 'tread': m(280)}, 'rear': {'r': m(355), 'tread': m(375)}, 'camber': e([-2.6, -1.4]),
  'cover': e({'r_in': 140, 'r_out': 224, 'dish': 12, 'style': 'ring'}, 'zan'), 'spokes': s(7, 'zan, lv_07'), 'spoke_w': 24, 'nut_color': {'L': [.62, .66, .05], 'R': [.62, .66, .05]},
 },
 'cockpit': {'eye_dx': e([-296, 0, 752]), 'wheel_dx': e([-652, 0, 592], 'tcam'), 'helmet_dx': e([-204, 0, 744]), 'windscreen': 22, 'glove_label': 'adidas', 'headrest': e({'width': 40, 'mat': 'M_Duct'})},
 'details': {'tcam': s({'x_dx': 130, 'z': 1086, 'size': [168, 244, 34], 'post': [1012, 1072], 'lens': [68, 95, 1069], 'pitch': -17.0, 'fov': 50.2}, 'vr, ka12'), 'pitot': s([[15, 0]], 'vr, zan'), 'antennas': s([[270, 0, 118]], 'vr, ka12'),
             'nose_cams': e({'x': -245, 'y': 196, 'z': 470, 'size': [168, 100, 28]}, 'ka12, gr4'), 'cam360': s([530, 0], 'ka12'), 'rear_antenna': False, 'fia_light': True},
 'finish': {'M_Livery': 'gloss'},
 'materials': {'M_Suit': {'color': '#dcdedd'}, 'M_Glove': {'color': '#0f1013'}, 'M_Nut_L': {'color': '#aab31a', 'metallic': .7}, 'M_Nut_R': {'color': '#aab31a', 'metallic': .7}, 'M_Rim': {'color': '#0b0b0c', 'metallic': .4, 'roughness': .42}},
 'colors': {'primary': '#08090b', 'secondary': '#c4c6c8', 'accent': '#00c29c', 'halo': '#08090b'},
}

FACTS = {
 'camera_fits_px_rms': {'lv_01 (vr)': .98, 'lv_02 (vl)': 4.02, 'zan_01': .59, 'suz_01': 1.55, 'launch_01 (ka10)': 2.68, 'launch_02 (ka12)': 1.43, 'lv_20 (lvtop)': 2.75, 'launch_03 (gr4)': 9.6},
 'scale_error_mm': 'about 8 along the car and 5 in height for lv_01 and zan_01, 15 for plan widths, 25 for anything read from launch_03',
 'overall': {'length': s(5410, 'nose tip -1244 to endplate 4157; team sheet: under 5505'), 'width': m(1900, 'regs, team sheet'), 'height': m(970, 'team sheet'), 'front_overhang': s(1244), 'rear_overhang': s(757)},
 'rear_flap': {'hinge_line': e('across the car near the trailing edge of the two-part flap, x wb+640, z 912'), 'open_angle_deg': e(-32), 'direction': s('leading edge lifts, flap flattens, like the 2011-2025 DRS', 'rw'), 'actuator': s('pod on the centreline above the main plane, x wb+177..431, top z 1009', 'vr')},
 'front_flap': {'moving': s('only the third (rearmost) element moves on each side', 'qualifying and race video'), 'open_angle_deg': e(-19)},
 'livery_colours': {'black': e('#08090B gloss'), 'silver': e('#C4C6C8 metallic satin'), 'teal': e('#00C29C gloss, set against the onboard video in the app; photographs look bluer'), 'carbon': e('#17181A satin'), 'white': e('#F1F1EE'), 'tcam_12': e('#E4F01E'), 'tcam_63': e('#08090B')},
 'recognisability': ['silver nose top bounded by a thin teal line', 'teal band sweeping down over the sidepod, white PETRONAS under it', 'five leaning silver slashes on a black pod shoulder', 'field of white three-pointed stars on the black engine cover',
                     'long plain black fin without number', 'teal lip on the airbox', 'outlined black race number on the silver nose', 'teal mirrors', 'CROWDSTRIKE rear wing with a pod above the main plane and twin pillars', 'black T-camera for 63, yellow for 12'],
}


def plain(d):
    if isinstance(d, dict): return plain(d['value']) if 'value' in d and 'tag' in d else {k: plain(v) for k, v in d.items()}
    return d


if __name__ == '__main__':
    import json, os
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'research', 'cars', 'mercedes', 'spec.json')
    json.dump({**SPEC, 'facts': FACTS, 'units': 'mm, degrees', 'frame': 'x rearward from the front axle, y left, z up; rear wing x from the rear axle; *_dx from xc'}, open(out, 'w'), indent=1); print(os.path.abspath(out))
