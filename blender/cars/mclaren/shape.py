"""McLaren MCL40, Las Vegas 2026. Design frame, mm: x rearward from the front axle, y left, z up.
Single source of the numbers: `python3 blender/cars/mclaren/shape.py` writes research/cars/mclaren/spec.json, build.py imports SPEC.
Tags are earned (docs/CAR_TEAM_BRIEF.md point 10): e = estimated is the default, shaped by eye against photos. s = scaled, read on a millimetre grid of a solved photo, and
must name the photo and the error in mm. m = measured, a regulation or a published figure, and must name it."""
import json, os

# solved cameras (research/cars/mclaren/tools/ba.py, 6.6 mm rms over 8 photos); names are files in research/cars/mclaren/photos/
S1, S2, S3, S4 = 'es_side_R_81.jpg', 'br_side_R_1_race.jpg', 'lv_side_L_81.jpg', 'qa_side_R_1.jpg'
T1, T2, F1, V7 = 'ad_top_81.jpg', 'lv_overhead_race_flaps_open.jpg', 'lv_front_81.jpg', 'lv_front_grid_1.jpg'
TC = 'race2026_top10_onboards 304.1 s'      # T-camera frame of car 81, solved (research/cars/mclaren/dossier.md)
REGS = 'research/cars/regs/regs2026.md'


def s(v, photos, err, note=None): return {'value': v, 'tag': 'scaled', 'photo': photos, 'error_mm': err, **({'note': note} if note else {})}
def m(v, source): return {'value': v, 'tag': 'measured', 'source': source}
def e(v, note=None): return {'value': v, 'tag': 'estimated', **({'note': note} if note else {})}
def plain(d): return {k: plain(v) for k, v in d.items()} if isinstance(d, dict) and not ('value' in d and 'tag' in d) else plain(d['value']) if isinstance(d, dict) else d


XC = 1700
SPEC = {
 'team': 'mclaren', 'name': 'McLaren MCL40',
 'wheelbase': s(3250, 'all 8 solved photos', 15, 'a free fit gives 3265; reported as about 3250 by Autosport and RacingNews365'),
 'xc': e(XC), 'ride': e([32, 50]),

 'chassis': {
  'tip': {'x': s(-1291, [S1, S2], 10), 'round': e(120), 'p': e(2.9)},
  'top': s([[-1291, 246], [-1250, 280], [-1200, 312], [-1100, 350], [-1000, 382], [-900, 418], [-800, 452], [-700, 486], [-600, 513], [-500, 536], [-400, 558], [-300, 580], [-200, 601],
            [-100, 621], [0, 639], [120, 655], [250, 666], [400, 675], [600, 680], [800, 681], [900, 672], [1000, 658], [1150, 652], [1300, 664], [1400, 700], [1480, 728], [1700, 742], [1820, 744]], [S1, S2], 10, 'interpolated for x -250..250, behind the front tyre'),
  'bottom': e([[-1291, 192], [-1230, 194], [-1100, 226], [-1000, 250], [-800, 276], [-600, 292], [-300, 300], [0, 300], [300, 290], [600, 262], [880, 232], [1150, 150], [1820, 118]]),
  'half_width': s([[-1291, 84], [-1180, 100], [-950, 107], [-700, 118], [-400, 133], [-100, 150], [100, 163], [300, 184], [500, 206], [700, 233], [850, 257], [1000, 282], [1110, 300], [1200, 362], [1300, 392], [1400, 416], [1500, 430], [1700, 430], [1760, 395], [1820, 330]], [T1, S1], 12, 'x below 1000 from T1; 1200 to 1700 so that the skin passes the CISCO, okta and teal points triangulated from T1 and S1 (z 640: y 361 at x 1217, 386 at 1491, 389 at 1674; z 692: y 354 to 359)'),
  'top_width': e([[-1291, 56], [-950, 84], [-600, 100], [-300, 112], [0, 122], [300, 140], [600, 172], [850, 200], [1000, 226], [1110, 244], [1200, 318], [1300, 328], [1400, 333], [1700, 333], [1760, 300], [1820, 235]]),
  'bottom_width': e([[-1291, 48], [-950, 70], [-600, 78], [-300, 76], [0, 76], [300, 86], [600, 106], [880, 140], [1150, 240], [1820, 300]]),
  'waist': e([[-1291, .5], [-950, .55], [-600, .62], [0, .74], [600, .8], [1000, .76], [1400, .7], [1820, .7]]),
  'r_top': e([[-1291, 60], [-950, 40], [-600, 40], [0, 42], [600, 52], [900, 60], [1110, 60], [1250, 34], [1700, 30], [1820, 50]]),
  'crown': e([[-1291, 16], [-900, 10], [0, 8], [600, 8], [1000, 5], [1820, 4]]),
  'x_end': 1805,
  'opening': e({'x0': 800, 'round': 250, 'half_width': [[800, 168], [950, 182], [1200, 190], [1420, 182], [1700, 170]], 'x1': 1620, 'p': 2.6, 'lip': 11, 'liner': 150}),
 },

 'body': {
  'tracks': {
   'base':       e([[1160, 300, 100], [1250, 340, 90], [1400, 440, 88], [1600, 560, 88], [1800, 610, 88], [2000, 610, 90], [2200, 585, 92], [2400, 535, 95], [2600, 460, 98], [2800, 380, 102], [3000, 320, 108], [3195, 290, 118]]),
   'foot':       e([[1160, 306, 200], [1250, 345, 150], [1400, 440, 140], [1600, 555, 140], [1800, 605, 140], [2000, 606, 140], [2200, 580, 140], [2400, 528, 142], [2600, 450, 145], [2800, 365, 150], [3000, 300, 160], [3195, 262, 172]]),
   'under':      e([[1150, 330, 355], [1250, 430, 300], [1400, 540, 260], [1600, 615, 235], [1800, 632, 225], [2000, 618, 215], [2200, 588, 210], [2400, 530, 208], [2600, 450, 208], [2800, 350, 212], [3000, 275, 220], [3195, 232, 232]]),
   'pod_low':    e([[1148, 490, 420], [1250, 610, 390], [1400, 675, 360], [1600, 695, 335], [1800, 680, 315], [2000, 650, 295], [2200, 606, 280], [2400, 540, 268], [2600, 455, 262], [2750, 370, 262], [3000, 262, 270], [3195, 216, 280]]),
   'pod_side':   s([[1142, 598, 520], [1200, 650, 516], [1300, 690, 505], [1480, 712, 480], [1600, 708, 455], [1800, 684, 420], [2000, 650, 392], [2200, 606, 365], [2400, 540, 340], [2600, 450, 322], [2750, 355, 312], [3000, 250, 316], [3195, 205, 322]], [T1], 12, 'plan outline (y) only; the height of the widest line is estimated'),
   'pod_edge':   e([[1140, 588, 612], [1200, 630, 614], [1400, 678, 605], [1500, 680, 590], [1600, 674, 567], [1800, 655, 522], [2000, 624, 487], [2200, 587, 460], [2400, 536, 430], [2550, 467, 400], [2750, 336, 350], [3000, 235, 362], [3195, 190, 372]]),
   'pod_top':    e([[1085, 470, 636], [1140, 482, 636], [1200, 500, 636], [1400, 530, 622], [1600, 520, 588], [1800, 500, 550], [2000, 470, 516], [2200, 430, 490], [2400, 372, 468], [2600, 306, 445], [2800, 250, 432], [3000, 238, 430], [3195, 236, 440]]),
   'pod_in':     e([[1010, 312, 643], [1110, 336, 641], [1200, 360, 640], [1400, 400, 625], [1600, 430, 590], [1700, 436, 572], [1800, 420, 558], [2000, 380, 535], [2200, 335, 520], [2400, 292, 512], [2600, 256, 506], [2835, 245, 499], [3000, 246, 497], [3195, 246, 498]], 'x 2835 is the suspension slot, triangulated from T1 and S1'),
   'valley':     e([[1805, 330, 640], [1875, 300, 636], [2000, 298, 612], [2200, 266, 590], [2400, 245, 584], [2600, 226, 582], [2829, 215, 565], [3000, 222, 558], [3195, 222, 552]], 'x 2829 triangulated from T1 and S1'),
   'haunch':     e([[1805, 285, 705], [1875, 262, 690], [2000, 255, 690], [2200, 238, 674], [2400, 224, 664], [2600, 206, 660], [2800, 168, 652], [3000, 168, 602], [3195, 160, 580]]),
   'shoulder':   e([[1805, 235, 745], [2000, 220, 750], [2200, 204, 752], [2400, 192, 746], [2600, 162, 742], [2800, 116, 705], [3000, 112, 618], [3195, 98, 556]], 'x 2180 to 2740 follows the Gemini word and star, triangulated from T1 and S1'),
   'ridge_side': e([[1805, 150, 800], [1880, 146, 812], [1940, 140, 868], [2000, 130, 925], [2150, 118, 935], [2300, 104, 905], [2400, 96, 872], [2500, 90, 842], [2600, 84, 812], [2740, 74, 776], [2850, 62, 722], [3000, 58, 646], [3195, 58, 572]]),
   'ridge':      s([[1805, 0, 804], [1880, 0, 818], [1940, 0, 905], [2000, 0, 996], [2070, 0, 1010], [2150, 0, 1008], [2230, 0, 1000], [2300, 0, 985], [2400, 0, 942], [2500, 0, 892], [2600, 0, 842], [2700, 0, 802], [2800, 0, 768], [2849, 0, 749], [3000, 0, 668], [3195, 0, 588]], [S2, S4, T1, S1], 15, 'edge between cover and fin for x 2180..2849; the rest is by eye'),
  },
  'on_chassis': {'valley': [[1100, 632], [1217, 641], [1400, 640], [1550, 636], [1760, 640]], 'haunch': [[1100, 640], [1217, 646], [1400, 676], [1550, 692], [1760, 700]], 'shoulder': [[1100, 650], [1217, 650], [1400, 698], [1550, 726], [1760, 740]]},
  'inlet': e({'lip': 13, 'depth': 420, 'from': 'under', 'to': 'pod_in'}), 'tail_lip': 12,
 },
 'airbox': {
  'stations': e([[1712, 1008, 858, 100, 142], [1760, 1012, 856, 108, 146], [1860, 1015, 858, 110, 140], [2000, 1017, 872, 106, 124], [2150, 1013, 900, 90, 96], [2300, 988, 905, 58, 60], [2400, 945, 880, 30, 40]], 'intake lip x and the top line follow S2 and S4; widths and the lower line are by eye'),
  'rake': e(-6), 'lip': 9, 'depth': 260, 'splitter': False,
  'legs': e([[[1748, 74, 868], [1738, 112, 778]], [[1890, 90, 866], [1900, 130, 770]]]), 'leg_size': e([66, 24]),
 },
 'fin': {'top': s([[2180, 1012], [2300, 992], [2400, 970], [2500, 950], [2600, 933], [2700, 917], [2800, 904], [2900, 896], [2985, 892], [3102, 878]], [S2, S4], 10), 'bottom': e([[2180, 930], [2400, 900], [2600, 800], [2800, 705], [3000, 620], [3185, 560]]), 'thick': e(11)},

 'floor': {
  'edge': s([[1080, 300], [1110, 560], [1160, 700], [1300, 735], [1790, 735], [1800, 706], [2400, 706], [2700, 700], [2890, 690]], [T1, T2], 15, 'read for x 1300..2600'),
  'top': e([[1080, 84], [1400, 82], [2200, 88], [2750, 98], [2915, 104], [3250, 176], [3550, 300]]), 'edge_z': e([[1080, 74], [1400, 66], [2200, 70], [2915, 80]]),
  'edge_curl': e(18), 'rear_half_width': e(352), 'x_cut': e(2915), 'x_end': e(3550, 'set to the legal limit, wheelbase + 300'), 'exit_z': e(280), 'kick': e(2650),
  'bib': e({'x0': 430, 'x1': 1250, 'half_width': [[430, 60], [510, 96], [1075, 270], [1250, 292]]}),
  'fences': [150, 262], 'strake_h': 1.25, 'corner_slots': 6,
 },
 'boards': {
  'plan': s([[616, 868], [850, 862], [1100, 812], [1330, 742]], [T2], 15),
  'slats': e([[[660, 224], [1290, 214], [1283, 273], [672, 469]], [[640, 180], [1290, 158], [1290, 178], [640, 204]], [[640, 146], [1290, 130], [1290, 150], [640, 170]], [[640, 112], [1290, 104], [1290, 122], [640, 136]]], 'library slats, not used: the panels of both drivers are in parts.TOP and parts.LOUVRES'),
  'thick': 9, 'lean': e(10), 'foot': e({'x': [625, 1340], 'width': 95, 'z': 60}), 'posts': [], 'brace': e([[742, 846, 400], [742, 232, 300]]), 'vanes': 5,
 },

 'front_wing': {
  'elements': e([
   [[0, -1255, 95, 150, 2, .1, .05], [110, -1243, 97, 150, 3, .1, .05], [300, -1168, 112, 150, 6, .1, .07], [480, -1087, 130, 150, 7, .1, .07], [600, -1038, 143, 150, 5, .1, .06], [677, -1008, 126, 160, 3, .1, .05]],
   [[112, -1108, 112, 235, 12, .07, .06], [250, -1060, 119, 262, 14, .065, .08], [400, -1000, 133, 262, 13, .065, .08], [540, -945, 143, 250, 7, .065, .07], [677, -880, 134, 225, 5, .065, .06]],
   [[116, -876, 166, 188, 20, .07, .06], [250, -818, 184, 232, 25, .06, .09], [350, -785, 191, 240, 25, .06, .1], [450, -755, 189, 228, 20, .06, .09], [560, -725, 174, 205, 10, .06, .08], [677, -700, 160, 180, 5, .06, .06]]], 'leading-edge sweep and height follow T2 and V7; chords, angles and sections are by eye'),
  'moving': m([2], 'autosport.com 10872158 and the-race.com: only the top flap moves on the Brazil front wing'), 'hinge': e([[116, -862, 172], [677, -690, 164]]), 'open_deg': e(-22), 'gurney': 0, 'hangers': s([146, 250], [V7], 10),
  'pylon': e({'y': 150, 'x': [-1085, -955], 'thick': 20, 'top_y': 92}),
  'endplate': {'side': s([[-1005, 100, 150], [-971, 95, 190], [-926, 95, 236], [-876, 95, 292], [-826, 95, 333], [-776, 95, 358], [-726, 95, 372], [-676, 95, 382], [-626, 95, 387], [-576, 96, 377], [-526, 98, 366], [-482, 100, 350], [-440, 104, 288], [-395, 108, 200], [-345, 112, 134]], [S1, S2], 12, 'top line; the lower line is by eye'),
               'y': e([[-1005, 690], [-800, 684], [-600, 682], [-345, 692]]), 'flare': 0, 'thick': 11},
  'footplate': {'plan': s([[-1005, 700], [-960, 800], [-920, 880], [-880, 903], [-600, 903], [-385, 900]], [T2], 15), 'z': e([[-1005, 118], [-900, 114], [-700, 100], [-500, 92], [-385, 90]]), 'arch': s(74, [V7], 10), 'lip': e(30), 'thick': e(9)},
  'diveplane': {'x': s([-770, -545], [S1, S2], 12), 'z': s([312, 334], [S1, S2], 12), 'y1': s(884, [V7], 10), 'twist': e(4)}, 'strakes': e([[505, -930, -620, 70]]),
 },

 'rear_wing': {
  'elements': e([
   [[-577, 179, 860, 326, 2, .1, .05], [-420, 176, 846, 330, 4, .1, .07], [-200, 174, 832, 334, 6, .1, .085], [0, 174, 827, 334, 7, .1, .09], [200, 174, 832, 334, 6, .1, .085], [420, 176, 846, 330, 4, .1, .07], [577, 179, 860, 326, 2, .1, .05]],
   [[-577, 516, 868, 80, 26, .09, .06], [-300, 516, 864, 82, 28, .09, .08], [0, 516, 861, 82, 29, .09, .08], [300, 516, 864, 82, 28, .09, .08], [577, 516, 868, 80, 26, .09, .06]],
   [[-577, 582, 902, 46, 38, .08, .05], [-300, 583, 900, 48, 39, .08, .05], [0, 583, 899, 48, 40, .08, .05], [300, 583, 900, 48, 39, .08, .05], [577, 582, 902, 46, 38, .08, .05]]], 'leading and trailing edges at the endplate follow S1, S2 and T1; sections are by eye'),
  'flap_y': m(530, REGS), 'hinge': s([589, 888], [T1, T2, S2], 12, 'axis that carries the flap from its closed to its open position'),
  'open_deg': s(139, [T1, T2, S2], '5 deg', 'flips through the stall direction: trailing edge goes up, over and forward; ends flat with the suction side (ETIHAD) up, x wb+550..675 at z about 885'), 'gurney': 5,
  'endplate': {'rows': s([[936, 570, 165, 748], [930, 571, 161, 748], [905, 572, 160, 749], [860, 573, 160, 749], [800, 573, 160, 750], [755, 570, 170, 750], [740, 562, 180, 748], [690, 530, 230, 736], [650, 500, 256, 714], [600, 462, 288, 692], [560, 430, 310, 676], [500, 390, 344, 652], [460, 366, 360, 638], [420, 357, 367, 636], [330, 355, 370, 636], [290, 355, 376, 610], [272, 355, 385, 588]], [S1, S2], 10, 'side outline (z, x); y below 700 is estimated'), 'thick': 11, 'flare': 4},
  'pylons': e({'y': 60, 'foot': [70, 230, 470], 'top': [205, 380, 838], 'thick': 14, 'lean': 0}), 'actuator': {'x': s([176, 379], [S2, S4], 8), 'z': s(1033, [S2, S4], 6, 'both photos give 1029 to 1036 for the top'), 'r': e([48, 46]), 'strut': False,
   'rows': s([[176, 880, .5, .5], [179, 960, 8, 15], [184, 1003, 11, 21], [198, 1020, 14, 27], [218, 1029, 16, 31], [242, 1033, 16, 33], [280, 1026, 15, 32], [310, 1014, 13, 28], [342, 997, 10, 20], [364, 984, 7, 12], [377, 966, 4, 6], [379, 940, .5, .5]], [S2, S4, T2], 8, 'x from the rear axle, top, half width at the shoulder and at the foot; outline from S2 and S4, widths from T2')}, 'brace': e([430, 366, 95, 20]),
 },
 'tail': e({'exhaust': {'r': 52, 'z': 540, 'x0': -120, 'x1': 395}, 'crash_z': [278, 426], 'crash_w': 58, 'box': [[-260, 150, 105, 470], [-40, 132, 118, 452], [150, 104, 170, 436], [330, 76, 236, 430], [452, 64, 268, 428], [752, 58, 278, 426]]}),

 'mirrors': {'x_dx': s([-800, -700], [T2, TC], 15), 'y': s([480, 696], [F1, V7, TC], 10, 'T-camera frame gives 480 to 693, the front views 494 to 688 at the flat part'), 'z': s([690, 750], [F1, V7], 8), 'sweep': s(74, [T2, TC], 15), 'glass_y': s([512, 680], [TC], 10),
             'rear_stay': s([[-689, 548, 686], [-680, 626, 560]], [TC], 20)},   # the blade under the housing is in parts.mirrors

 'suspension': {
  'front': {'type': m('push', 'mclaren.com, technical specification of the MCL40: push-rod front and rear'), 'arms': {
     'upper': e({'out': [10, 590, 535], 'in': [[-50, 140, 605], [90, 160, 604]], 'chord': 84, 'thick': 25}),
     'lower': e({'out': [6, 600, 312], 'in': [[-20, 118, 385], [340, 150, 322]], 'chord': 84, 'thick': 25}),
     'rod':   e({'out': [18, 578, 338], 'in': [[44, 148, 578]], 'chord': 50, 'thick': 22}),
     'track': e({'out': [-84, 590, 300], 'in': [[-60, 114, 372]], 'chord': 54, 'thick': 18})}},
  'rear': {'type': m('push', 'mclaren.com, technical specification of the MCL40: push-rod front and rear'), 'arms': {
     'upper': e({'out': [10, 512, 500], 'in': [[-330, 130, 480], [140, 92, 470]], 'chord': 92, 'thick': 26}),
     'lower': e({'out': [0, 520, 216], 'in': [[-360, 210, 250], [110, 100, 250]], 'chord': 92, 'thick': 27}),
     'rod':   e({'out': [-6, 500, 250], 'in': [[-120, 118, 500]], 'chord': 50, 'thick': 20}),
     'track': e({'out': [128, 510, 262], 'in': [[150, 98, 288]], 'chord': 52, 'thick': 18}), 'shaft': e({'out': [0, 520, 340], 'in': [[-20, 100, 300]], 'chord': 64, 'thick': 40})}},
 },
 'wheels': {
  'cover': {'r_in': s(158, [S1, S2], 5), 'r_out': s(202, [S1, S2], 4, 'front ring 407 across, rear ring 395'), 'dish': e(16), 'style': 'ring'}, 'spokes': 10, 'spoke_w': 17,
 },
 'cockpit': {
  'wheel_dx': s([-664, 0, 578], [TC], 15, 'height from the two edges of the flat top of the wheel'), 'helmet_dx': e([-222, 10, 717], 'the helmets sit up to 19 mm left of centre in the T-camera frames; half of it is taken as the resting place; height from the top edge of both helmets there'), 'glove_label': 'alpinestars',
 },
 'details': {'tcam': {'x_dx': s(87, [S2, S4], 10), 'z': s(1097, [S2, S4], 10), 'lens': s([60, 104, 1089], [TC, S1], 25, 'solved from the tyres, the mirrors, the nose, the vanishing point and both edges of the halo tube, 11 px mean at 1920 wide; the frame alone leaves x open from 40 to 130, the front of the housing in S1 and the intake lip, which the frame does not show, settle it'), 'pitch': e(-18.16), 'yaw': e(.07), 'fov': e(51.1)}, 'pitot': e([[-120, 0]]), 'antennas': e([[60, 0, 200], [380, 0, 14]]),
             'nose_cams': None, 'cam360': e([380, 0]), 'rear_antenna': False, 'fia_light': True},
 'finish': {'M_Livery': 'gloss'}, 'materials': {'M_Nut_R': {'color': '#b8744a'}, 'M_Nut_L': {'color': '#a8402c'}, 'M_Exhaust': {'color': '#5d5563'}},
 'halo': {'path_dx': s([[-983, 0, 648], [-930, 0, 706], [-866, 0, 773], [-800, 0, 820], [-742, 0, 848], [-712, 0, 859]], [S1, TC], 15, 'the foot reaches back to the cockpit hood; the last point lies inside the ring'), 'strut': s([[70.0, 20.0], [66.8, 17.6], [63.6, 15.2], [59.6, 13.4], [54.8, 12.2], [50.0, 11.0], [48.4, 13.4], [46.8, 15.8], [44.6, 22.1], [41.8, 32.1], [38.8, 42.1], [19.0, 50.0]], [S1, TC], 12, 'chord only; the thickness is estimated')},
 'colors': {'primary': '#ff7a0a', 'secondary': '#15171c', 'accent': '#00758f', 'halo': '#15171c'},
}

if __name__ == '__main__':
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'); p = os.path.join(root, 'research', 'cars', 'mclaren', 'spec.json')
    facts = json.load(open(os.path.join(root, 'research', 'cars', 'mclaren', 'facts.json'))) if os.path.exists(os.path.join(root, 'research', 'cars', 'mclaren', 'facts.json')) else {}
    full = {**facts, **SPEC}; json.dump(full, open(p, 'w'), indent=1); n = {}
    def count(d, path=''):
        if isinstance(d, dict):
            if 'tag' in d:
                n[d['tag']] = n.get(d['tag'], 0)+1
                if d['tag'] != 'estimated' and not ((d.get('photo') and d.get('error_mm')) or d.get('source')): print('  no evidence:', path)
            else: [count(v, path+'/'+k) for k, v in d.items()]
    count(full); print('wrote', os.path.normpath(p), n)
