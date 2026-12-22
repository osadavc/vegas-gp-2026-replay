"""Williams FW48 as raced in Las Vegas 2026, in the design frame (mm; x rearward from the front axle, y left, z up from the ground).
Single source of the numbers: build.py reads S, and `python3 blender/cars/williams/shape.py` writes research/cars/williams/spec.json with the tags."""

WB = 3400
XC = 1840
STUDIO, RIDE = (36, 88), (32, 52)      # reference plane above ground at the axles: the car standing in the studio, and the design frame


def lev(x):
    """How much higher the studio car's body stands at x than in the design frame. Heights below are as read in the studio; level() takes this off."""
    return STUDIO[0] - RIDE[0] + (STUDIO[1] - STUDIO[0] - RIDE[1] + RIDE[0])*x/WB


S = {
 'team': 'williams', 'name': 'Williams FW48', 'wheelbase': WB, 'xc': XC, 'ride': [*RIDE],
 'chassis': {
  'tip': {'x': -1250, 'round': 120, 'p': 2.6},
  'top': [[-1250, 262], [-1150, 290], [-1000, 336], [-750, 424], [-500, 502], [-310, 554], [0, 612], [160, 638], [350, 662], [500, 681], [770, 692], [1000, 690], [1200, 682], [1400, 684],
          [1470, 706], [1520, 742], [1575, 772], [1700, 782], [1920, 788]],
  'bottom': [[-1250, 196], [-1100, 188], [-900, 196], [-600, 222], [-300, 246], [0, 262], [300, 256], [600, 240], [880, 222], [1200, 160], [1920, 140]],
  'half_width': [[-1250, 84], [-1175, 94], [-1000, 104], [-700, 118], [-400, 135], [-100, 150], [0, 155], [200, 175], [400, 197], [600, 214], [750, 228], [900, 243], [1060, 262], [1200, 294], [1400, 332], [1550, 340], [1780, 336], [1920, 332]],
  'top_width': [[-1250, 66], [-1000, 90], [-700, 104], [-400, 120], [0, 138], [200, 156], [400, 176], [600, 192], [750, 204], [900, 214], [1060, 232], [1200, 258], [1400, 284], [1550, 288], [1920, 284]],
  'bottom_width': [[-1250, 52], [-900, 62], [-600, 68], [-300, 70], [0, 74], [300, 84], [600, 104], [880, 140], [1200, 240], [1920, 300]],
  'waist': [[-1250, .62], [-600, .74], [0, .82], [600, .82], [1000, .8], [1500, .74], [1920, .7]],
  'r_top': [[-1250, 26], [-600, 24], [0, 26], [900, 32], [1300, 46], [1920, 52]],
  'crown': [[-1250, 9], [-600, 9], [0, 9], [600, 8], [1000, 5], [1920, 4]],
  'x_end': 1774,
  'opening': {'x0': 1010, 'round': 300, 'half_width': [[1010, 178], [1300, 190], [1500, 184], [1740, 176]], 'x1': 1742, 'p': 2.4, 'lip': 11, 'liner': 150},
 },
 'body': {
  'tracks': {
   'base':      [[1040, 300, 128], [1180, 330, 112], [1300, 395, 106], [1500, 515, 108], [1700, 598, 112], [2000, 612, 118], [2300, 580, 124], [2600, 500, 132], [2900, 350, 142], [3150, 262, 152], [3345, 232, 162]],
   'foot':      [[1035, 300, 250], [1190, 340, 176], [1300, 392, 158], [1500, 500, 150], [1700, 588, 150], [2000, 606, 154], [2300, 566, 158], [2600, 478, 164], [2900, 322, 174], [3150, 236, 184], [3345, 205, 194]],
   'under':     [[960, 330, 385], [1100, 392, 346], [1300, 470, 300], [1500, 570, 262], [1700, 636, 224], [2000, 634, 204], [2300, 586, 204], [2600, 488, 210], [2900, 316, 222], [3150, 222, 236], [3345, 192, 248]],
   'pod_low':   [[985, 430, 432], [1100, 556, 438], [1250, 632, 432], [1400, 668, 418], [1550, 684, 390], [1700, 690, 340], [1850, 684, 292], [2000, 668, 262], [2300, 606, 254], [2600, 494, 260], [2850, 344, 282], [3150, 212, 306], [3345, 180, 318]],
   'pod_side':  [[1000, 480, 500], [1100, 594, 522], [1250, 668, 512], [1400, 699, 498], [1600, 709, 474], [1800, 706, 440], [2000, 691, 410], [2200, 656, 392], [2400, 596, 380], [2600, 500, 372], [2800, 372, 368], [3000, 266, 370], [3150, 212, 374], [3345, 176, 380]],
   'pod_edge':  [[965, 470, 600], [1100, 592, 616], [1250, 648, 617], [1400, 676, 613], [1600, 682, 604], [1800, 675, 586], [2000, 652, 564], [2200, 590, 538], [2400, 505, 510], [2600, 415, 484], [2800, 312, 462], [3000, 234, 446], [3150, 192, 438], [3345, 164, 434]],
   'pod_top':   [[905, 380, 632], [1080, 500, 648], [1250, 590, 640], [1400, 624, 630], [1600, 632, 618], [1800, 620, 598], [2000, 590, 574], [2200, 538, 546], [2400, 466, 518], [2600, 384, 494], [2800, 292, 474], [3000, 220, 460], [3150, 180, 452], [3345, 156, 448]],
   'pod_in':    [[885, 262, 645], [1050, 372, 655], [1250, 430, 648], [1450, 440, 620], [1700, 436, 580], [2000, 420, 536], [2300, 368, 498], [2600, 290, 478], [2800, 236, 470], [3000, 192, 468], [3150, 168, 468], [3345, 152, 470]],
   'valley':    [[1900, 336, 632], [2100, 330, 596], [2300, 306, 566], [2600, 244, 536], [2800, 204, 524], [3000, 176, 520], [3150, 160, 522], [3345, 148, 528]],
   'haunch':    [[1900, 334, 712], [2100, 328, 696], [2300, 306, 676], [2600, 246, 642], [2800, 206, 620], [3000, 178, 604], [3150, 163, 596], [3345, 152, 592]],
   'shoulder':  [[1900, 288, 786], [2100, 278, 780], [2300, 252, 764], [2600, 200, 734], [2800, 170, 712], [3000, 152, 692], [3150, 146, 680], [3345, 143, 668]],
   'ridge_side':[[1900, 128, 806], [2100, 104, 838], [2300, 78, 848], [2600, 48, 812], [2800, 38, 780], [3000, 34, 748], [3150, 34, 722], [3345, 40, 692]],
   'ridge':     [[1900, 0, 812], [2100, 0, 880], [2300, 0, 900], [2600, 0, 862], [2800, 0, 818], [3000, 0, 774], [3150, 0, 740], [3345, 0, 700]],
  },
  'on_chassis': {'valley': .58, 'haunch': .78, 'shoulder': .94},
  'inlet': {'lip': 13, 'depth': 420, 'from': 'under', 'to': 'pod_in'},
  'tail_lip': 5,
 },
 'airbox': {
  'stations': [[1812, 1036, 856, 118, 92], [1880, 1039, 856, 122, 96], [1985, 1040, 862, 121, 96], [2100, 1038, 872, 110, 92], [2250, 1026, 878, 78, 76], [2420, 1002, 866, 36, 50], [2620, 976, 822, 9, 20]],
  'rake': -8, 'lip': 11, 'depth': 260, 'splitter': False, 'legs': [[[1868, 70, 868], [1846, 124, 786]], [[1990, 72, 872], [2010, 136, 782]]], 'leg_size': [70, 24],
 },
 'fin': {'top': [[2100, 1034], [2300, 1021], [2450, 1000], [2700, 968], [2950, 946], [3262, 934]], 'bottom': [[2100, 900], [2300, 890], [2600, 820], [2900, 760], [3338, 660]], 'thick': 12},
 'floor': {
  'edge': [[1060, 300], [1100, 560], [1150, 706], [1220, 752], [1500, 740], [2300, 712], [3040, 692]],
  'top': [[1060, 100], [1400, 104], [2300, 118], [2900, 132], [3065, 140], [3400, 212], [3700, 330]], 'edge_z': [[1060, 88], [1400, 92], [2300, 106], [3065, 122]],
  'edge_curl': 26, 'rear_half_width': 352, 'x_cut': 3065, 'x_end': 3700, 'exit_z': 326, 'kick': 2800,
 },
 'front_wing': {
  'elements': [
   [[0, -1222, 108, 200, 0, .09, .05], [110, -1200, 110, 172, 0, .09, .05], [250, -1160, 132, 178, 3, .085, .06], [400, -1122, 152, 194, 5, .085, .06], [540, -1088, 158, 206, 5, .085, .06], [652, -1060, 156, 204, 3, .085, .05]],
   [[116, -1040, 122, 132, 11, .08, .06], [250, -996, 152, 146, 15, .075, .07], [400, -940, 178, 160, 18, .075, .08], [540, -892, 186, 182, 17, .075, .08], [652, -868, 178, 182, 13, .075, .07]],
   [[124, -922, 158, 118, 18, .07, .07], [250, -862, 200, 156, 24, .065, .08], [380, -800, 238, 182, 27, .065, .09], [500, -738, 252, 172, 26, .065, .09], [610, -706, 236, 152, 22, .065, .08], [652, -700, 224, 146, 19, .065, .08]]],
  'moving': [1, 2], 'hinge': [[116, -1030, 124], [652, -862, 180]], 'open_deg': -24,
  'gurney': 0, 'hangers': [225, 375, 530], 'pylon': {'y': 118, 'x': [-1178, -1062], 'thick': 22, 'top_y': 80},
  'endplate': {'side': [[-1082, 108, 206], [-1062, 98, 262], [-1010, 94, 297], [-949, 94, 318], [-850, 95, 356], [-752, 95, 396], [-640, 96, 400], [-517, 98, 401], [-500, 101, 330], [-470, 106, 209], [-436, 112, 132]],
               'y': [[-1082, 648], [-950, 628], [-800, 621], [-600, 632], [-436, 650]], 'flare': 6, 'thick': 10},
  'footplate': {'plan': [[-1062, 660], [-1030, 742], [-970, 852], [-930, 893], [-800, 897], [-600, 897], [-420, 894]], 'z': [[-1062, 104], [-800, 98], [-600, 98], [-460, 106], [-420, 120]], 'arch': 24, 'lip': 16, 'thick': 9},
  'diveplane': {'x': [-928, -790], 'z': [318, 342], 'y1': 820, 'twist': 8}, 'strakes': [[510, -930, -420, 84]],
 },
 'rear_wing': {
  'elements': [
   [[-552, 182, 876, 229, -3, 0.09, 0.05], [-420, 178, 864, 238, -3, 0.09, 0.06], [-160, 170, 838, 259, -3, 0.09, 0.07], [0, 170, 838, 259, -3, 0.09, 0.07], [160, 170, 838, 259, -3, 0.09, 0.07], [420, 178, 864, 238, -3, 0.09, 0.06], [552, 182, 876, 229, -3, 0.09, 0.05]],
   [[-552, 405, 872, 126, 13.8, 0.08, 0.06], [-420, 410, 858, 127, 17, 0.08, 0.07], [-160, 423, 832, 130, 21.7, 0.08, 0.08], [0, 423, 832, 130, 21.7, 0.08, 0.08], [160, 423, 832, 130, 21.7, 0.08, 0.08], [420, 410, 858, 127, 17, 0.08, 0.07], [552, 405, 872, 126, 13.8, 0.08, 0.06]],
   [[-552, 522, 912, 118, 31.7, 0.07, 0.06], [-420, 526, 905, 118, 35.8, 0.07, 0.07], [-160, 539, 890, 118, 45.4, 0.07, 0.07], [0, 539, 890, 118, 45.4, 0.07, 0.07], [160, 539, 890, 118, 45.4, 0.07, 0.07], [420, 526, 905, 118, 35.8, 0.07, 0.07], [552, 522, 912, 118, 31.7, 0.07, 0.06]]],
  'flap_y': 530, 'hinge': [617, 970], 'open_deg': -50, 'gurney': 5,
  'endplate': {'rows': [[976, 556, 262, 738], [969, 556, 205, 742], [945, 556, 172, 742], [900, 556, 161, 742], [845, 556, 161, 742], [785, 554, 170, 738], [735, 540, 205, 718], [655, 490, 262, 676], [540, 415, 330, 636], [470, 375, 362, 618], [412, 362, 385, 606]], 'thick': 11, 'flare': 10},
  'pylons': {'y': 62, 'foot': [90, 250, 520], 'top': [225, 385, 838], 'thick': 15, 'lean': 0}, 'actuator': {'x': [215, 420], 'z': 938, 'r': [24, 32], 'strut': True}, 'brace': [430, 415, 90, 22],
 },
 'tail': {'exhaust': {'r': 57, 'z': 560, 'x0': -150, 'x1': 395}, 'crash_z': [322, 476], 'crash_w': 58, 'box': [[-260, 150, 140, 500], [-40, 132, 154, 490], [150, 104, 206, 480], [330, 76, 276, 476], [452, 64, 310, 476], [712, 58, 322, 476]]},
 'mirrors': {'x_dx': [-806, -722], 'y': [492, 686], 'z': [708, 778], 'sweep': 62, 'stalk': [[-790, 214, 688], [-786, 360, 700], [-780, 510, 728]], 'rear_stay': [[-740, 560, 712], [-700, 590, 640]]},
 'suspension': {
  'front': {'type': 'pull', 'arms': {
     'upper': {'out': [20, 590, 506], 'in': [[16, 142, 580], [412, 192, 588]], 'chord': 92, 'thick': 27},
     'lower': {'out': [0, 600, 212], 'in': [[-128, 96, 286], [360, 118, 282]], 'chord': 92, 'thick': 26},
     'rod':   {'out': [36, 566, 484], 'in': [[214, 128, 306]], 'chord': 50, 'thick': 20},
     'track': {'out': [-104, 588, 262], 'in': [[-140, 92, 322]], 'chord': 70, 'thick': 20}}},
  'rear': {'type': 'push', 'arms': {
     'upper': {'out': [-24, 512, 506], 'in': [[-404, 178, 520], [40, 92, 500]], 'chord': 96, 'thick': 28},
     'lower': {'out': [0, 520, 216], 'in': [[-372, 205, 268], [112, 100, 280]], 'chord': 94, 'thick': 27},
     'rod':   {'out': [-6, 500, 250], 'in': [[-140, 120, 520]], 'chord': 50, 'thick': 20},
     'track': {'out': [128, 510, 270], 'in': [[150, 98, 310]], 'chord': 54, 'thick': 18}, 'shaft': {'out': [0, 520, 342], 'in': [[-20, 100, 330]], 'chord': 64, 'thick': 40}}},
 },
 'materials': {'M_Nut_L': {'color': '#7a1712'}, 'M_Nut_R': {'color': '#7a1712'}, 'M_Suit': {'color': '#0c0e16'}, 'M_Glove': {'color': '#0b0c10'}},
 'cockpit': {'headrest': {'x_dx': [-345, -90], 'inner': 158, 'rise': 16, 'rear_rise': 34}, 'glove_label': 'sparco'},
 'details': {'pitot': [[-186, 0]], 'antennas': [[150, 0, 160], [486, 0, 46]], 'cam360': [372, 0]},
 'colors': {'primary': '#0a1fa8', 'secondary': '#0b0c10', 'accent': '#46b4e6', 'halo': '#0b0c10'},
}


def level(S):
    """Body heights from the studio car's plane to the design frame. Wheels and outer suspension points stay: they stand on the ground."""
    def col(rows, xi, zs, x0=0):
        for q in rows:
            d = lev(x0 + q[xi])
            for z in zs: q[z] = round(q[z] - d, 1)
    def one(d, k, x): d[k] = [round(v - lev(x), 1) for v in d[k]] if isinstance(d[k], list) else round(d[k] - lev(x), 1)
    c, f, w, r, t, m = (S[k] for k in ('chassis', 'floor', 'front_wing', 'rear_wing', 'tail', 'mirrors'))
    col(c['top'], 0, [1]); col(c['bottom'], 0, [1])
    for T in S['body']['tracks'].values(): col(T, 0, [2])
    col(S['airbox']['stations'], 0, [1, 2]); col(S['fin']['top'], 0, [1]); col(S['fin']['bottom'], 0, [1])
    for q in S['airbox']['legs']: col(q, 0, [2])
    col(f['top'], 0, [1]); col(f['edge_z'], 0, [1]); one(f, 'exit_z', f['x_end'])
    for q in w['elements']: col(q, 1, [2])
    col(w['hinge'], 1, [2]); col(w['endplate']['side'], 0, [1, 2]); col(w['footplate']['z'], 0, [1]); one(w['diveplane'], 'z', sum(w['diveplane']['x'])/2)
    for q in r['elements']: col(q, 1, [2], WB)
    col([r['hinge'], r['brace']], 0, [1], WB); col([r['pylons']['foot'], r['pylons']['top']], 0, [2], WB); one(r['actuator'], 'z', WB + 318)
    for q in r['endplate']['rows']: q[0] = round(q[0] - lev(WB + 480), 1)
    one(t['exhaust'], 'z', WB + 100); one(t, 'crash_z', WB + 712); col(t['box'], 0, [2, 3], WB)
    one(m, 'z', XC + sum(m['x_dx'])/2); col(m['stalk'], 0, [2], XC); col(m['rear_stay'], 0, [2], XC)
    for a, x0 in (('front', 0), ('rear', WB)):
        for q in S['suspension'][a]['arms'].values(): col(q['in'], 0, [2], x0)


level(S)

# ------------------------------------------------------------------ the car as raced in Las Vegas
# Heights from here on are in the design frame. The late-season cover and front wing differ from the launch car, so these replace the studio values. They are
# triangulated from seven Las Vegas photos whose cameras were solved together (research/cars/williams/measure), good to about 10 to 30 mm.
for _k, _t in {'pod_top': {1080: 640, 1250: 632, 1400: 620}, 'pod_in': {1050: 650, 1250: 644}}.items():
    for q in S['body']['tracks'][_k]: q[2] = _t.get(q[0], q[2])      # pod top as triangulated from the edge of its black area in two race photos
RACE = {
 'under':     (1950, [[2000, 613, 206], [2200, 612, 206], [2400, 606, 206], [2600, 583, 212], [2720, 552, 222], [2877, 404, 236], [3000, 318, 244], [3150, 262, 246], [3345, 224, 250]]),
 'pod_low':   (1650, [[1700, 684, 332], [1850, 680, 298], [2008, 672, 282], [2300, 654, 262], [2600, 594, 262], [2740, 540, 268], [2877, 408, 264], [3000, 324, 272], [3150, 270, 288], [3345, 226, 300]]),
 'pod_side':  (0, [[1000, 480, 495], [1100, 586, 516], [1250, 652, 506], [1400, 689, 480], [1600, 704, 462], [1856, 708, 440], [2016, 706, 388], [2200, 684, 356], [2400, 642, 336], [2600, 580, 322], [2740, 524, 312], [2877, 409, 306], [3000, 326, 318], [3150, 273, 334], [3345, 228, 350]]),
 'pod_edge':  (1050, [[1100, 578, 596], [1200, 616, 603], [1300, 643, 607], [1400, 667, 608], [1500, 681, 605], [1600, 687, 598], [1800, 676, 572], [2000, 632, 526], [2200, 572, 478], [2400, 512, 440], [2600, 453, 412], [2812, 402, 398], [2900, 372, 396], [3000, 318, 398], [3150, 272, 402], [3345, 228, 406]]),
 'pod_top':   (1500, [[1600, 636, 608], [1800, 618, 584], [2000, 578, 544], [2200, 524, 502], [2400, 466, 470], [2600, 408, 448], [2812, 356, 434], [2900, 332, 432], [3000, 296, 432], [3150, 262, 434], [3345, 227, 438]]),
 'pod_in':    (1300, [[1450, 456, 618], [1600, 464, 600], [1800, 466, 576], [2000, 450, 552], [2200, 420, 520], [2400, 380, 494], [2600, 350, 478], [2800, 314, 470], [2900, 298, 468], [3000, 280, 468], [3150, 255, 470], [3345, 226, 474]]),
 'valley':    (0, [[1900, 392, 604], [2100, 386, 598], [2300, 362, 584], [2500, 336, 574], [2700, 316, 570], [2900, 294, 566], [3150, 256, 552], [3345, 229, 542]]),
 'haunch':    (0, [[1900, 372, 672], [2100, 367, 668], [2300, 350, 668], [2505, 322, 690], [2716, 304, 690], [2859, 290, 680], [3000, 272, 662], [3150, 252, 640], [3345, 227, 612]]),
 'shoulder':  (0, [[1900, 302, 768], [2100, 304, 768], [2300, 296, 768], [2505, 282, 764], [2700, 262, 748], [2859, 240, 730], [3000, 218, 710], [3150, 194, 684], [3345, 170, 650]]),
 'ridge_side':(0, [[1900, 168, 786], [2100, 172, 792], [2300, 166, 796], [2500, 146, 792], [2700, 112, 780], [2859, 84, 764], [3000, 66, 742], [3150, 56, 712], [3345, 50, 672]]),
 'ridge':     (0, [[1900, 0, 800], [2100, 0, 856], [2300, 0, 874], [2600, 0, 856], [2800, 0, 806], [3000, 0, 758], [3150, 0, 720], [3345, 0, 676]]),
 'foot':      (1950, [[2000, 596, 150], [2300, 584, 150], [2600, 562, 154], [2720, 534, 160], [2877, 398, 168], [3000, 312, 170], [3150, 256, 170], [3345, 218, 172]]),
 'base':      (1950, [[2000, 584, 114], [2300, 572, 114], [2600, 552, 116], [2720, 526, 118], [2877, 392, 124], [3000, 306, 128], [3150, 250, 132], [3345, 212, 138]]),
}
for k, (x0, rows) in RACE.items(): S['body']['tracks'][k] = [q for q in S['body']['tracks'][k] if q[0] < x0] + rows
S['body']['on_chassis'].update({'valley': [[885, 540], [1100, 585], [1300, 598], [1650, 600], [1900, 602]], 'haunch': [[885, 590], [1100, 622], [1450, 638], [1650, 648], [1900, 666]]})      # the channel floor runs level into the cover
_c = S['chassis']
_c['half_width'] = [q for q in _c['half_width'] if q[0] < 950] + [[1000, 268], [1069, 281], [1200, 309], [1410, 349], [1550, 366], [1780, 380], [1920, 384]]
_c['top_width'] = [q for q in _c['top_width'] if q[0] < 950] + [[1000, 250], [1069, 266], [1200, 294], [1410, 335], [1550, 330], [1780, 316], [1920, 312]]      # flat shoulder that carries the light blue strip
_c['r_top'] = [q for q in _c['r_top'] if q[0] < 850] + [[950, 20], [1069, 12], [1410, 14], [1550, 40], [1920, 52]]; _c['crown'] = [q for q in _c['crown'] if q[0] < 950] + [[1000, 12], [1069, 15], [1410, 21], [1550, 10], [1920, 4]]
_c['bottom'] = [[-1250, 218], [-1100, 202], [-900, 186], [-736, 191], [-640, 212], [-560, 226]] + [q for q in _c['bottom'] if q[0] > -400]
_c['waist'] = [[-1250, .62], [-600, .74], [0, .76], [450, .66], [1000, .66], [1500, .80], [1920, .78]]
S['airbox']['stations'] = [[1812, 1015, 835, 120, 112], [1880, 1017, 834, 126, 126], [1985, 1017, 839, 128, 140], [2100, 1014, 846, 126, 150], [2250, 1000, 848, 116, 158], [2420, 976, 838, 96, 152], [2620, 948, 808, 60, 124], [2800, 916, 776, 22, 74], [2920, 896, 756, 7, 30]]
S['body']['inlet']['depth'] = 235
S['front_wing'].update({
 'elements': [
  [[0, -1222, 116, 206, -4, .14, .045], [116, -1199, 122, 240, -4, .13, .045], [250, -1160, 147, 272, -3.5, .12, .045], [340, -1138, 161, 288, -3, .116, .045], [490, -1101, 177, 318, -3, .106, .045], [652, -1060, 170, 322, -3, .102, .04]],
  [[118, -962, 114, 148, 17, .08, .06], [250, -902, 146, 186, 21, .072, .08], [340, -872, 160, 182, 24, .072, .09], [490, -808, 172, 166, 25, .075, .09], [652, -762, 166, 152, 19, .075, .07]],
  [[124, -832, 160, 104, 16, .07, .06], [250, -742, 214, 140, 9.5, .062, .06], [340, -716, 236, 166, 10.5, .06, .06], [410, -694, 244, 180, 11, .06, .06], [490, -672, 246, 190, 7.5, .06, .06], [610, -638, 226, 172, 9, .06, .06], [652, -632, 220, 166, 10, .06, .06]]],
 'hinge': [[116, -950, 116], [652, -748, 170]], 'hangers': [],
 'diveplane': {'x': [-698, -558], 'z': [277, 266], 'y1': 888, 'twist': 0},
})
S['front_wing']['endplate'].update({'side': [[-1082, 104, 178], [-1062, 96, 212], [-1010, 92, 254], [-949, 92, 286], [-850, 93, 326], [-756, 93, 361], [-640, 94, 363], [-482, 96, 363], [-466, 99, 318], [-436, 104, 212], [-400, 110, 126]],
 'y': [[-1082, 644], [-950, 632], [-800, 628], [-600, 638], [-400, 658]], 'flare': 0, 'thick': 9})
S['front_wing']['footplate'].update({'plan': [[-1062, 662], [-1030, 704], [-970, 776], [-900, 850], [-850, 888], [-780, 902], [-600, 905], [-395, 903]], 'z': [[-1062, 96], [-800, 90], [-600, 90], [-460, 94], [-395, 100]], 'arch': 0, 'lip': 0})
BOARD = {'plan': [[655, 905], [790, 905], [957, 847], [1111, 822], [1165, 806], [1353, 750]], 'top': [[655, 474], [894, 467], [1165, 357], [1190, 300], [1232, 252], [1353, 188]], 'bottom': [[655, 186], [940, 174], [1353, 168]]}
EP_BEND = [[90, 6], [140, 2], [190, -22], [240, -50], [300, -54], [365, -46]]           # front endplate: how far it stands outboard of its plan line, by height ...
EP_FADE = [[-1040, 1], [-980, .62], [-750, .45], [-430, .4]]                        # ... and how much of that is left further back
S['front_wing']['pylon'].update({'x': [-1152, -1046]})
S['mirrors'].update({'x_dx': [-850, -772], 'y': [496, 686], 'sweep': 86, 'z': [S['mirrors']['z'][0] + 7, S['mirrors']['z'][1] - 1]})
S['details']['tcam'] = {'x_dx': 100, 'lens': [25, 115, 1089], 'yaw': -1.5, 'pitch': -18.3, 'fov': 54.5}      # lens solved from the race radio frame at 10:20 with 19 marks
S['halo'] = {'ring_dx': [[-714, 0, 869], [-708, 56, 869], [-688, 108, 867], [-650, 160, 862], [-604, 208, 854], [-538, 253, 841], [-464, 281, 825], [-370, 297, 806], [-280, 298, 783], [-198, 297, 761], [-110, 296, 744], [-30, 294, 730], [40, 289, 712], [100, 278, 684]],
             # centre line of the strut (x, z), half chord, half width, squareness: it bows forward and widens into a web that carries the front edge of the ring; sides from two
             # side photos, plan from the overhead race photo
             'arch': [[834, 660, 66, 15, 2.3], [858, 727, 46, 14, 2.3], [897, 769, 37, 15, 2.3], [938, 806, 30, 17, 2.3], [978, 837, 30, 24, 2.4], [1020, 858, 29, 46, 2.8], [1062, 869, 25, 77, 3.3], [1106, 871, 18, 112, 4]],
             'ring': [[0, 51, 20], [56, 49, 20], [108, 42, 20.5], [160, 35, 21.5], [208, 33, 23], [253, 33, 24], [282, 27, 25], [298, 26, 25]]}      # tube with its fairing: slimmer than the library, from the T-camera and two high photos
S['details'].update({'pitot': [[-160, 0]], 'pitot_top': 735, 'antennas': [[200, 0, 246], [486, 0, 46]]})      # hooked pitot rod and thin aerial, triangulated from four photos and the T-camera
S['cockpit']['face_x'] = 1488      # flat upright faces beside the helmet, where the cover starts: top edge from above, corners from two front photos
S['cockpit'].update({'helmet_dx': [-287, 0, 736], 'eye_dx': [-346, 0, 744], 'wheel_dx': [-684, 0, 626], 'shoulder_dx': [-259, 176, 612], 'elbow_dx': [-438, 194, 380]})      # KOMATSU on the helmet triangulated from four views



# ------------------------------------------------------------------ research record
RACED = 'triangulated from Las Vegas photos and the race T-camera whose cameras were solved together (measure/solve.py, measure/tcam.py), about 10 to 30 mm'
SIDE = 'read from the side studio photo (studio_side_left.jpg), scaled by the wheelbase and corrected for perspective'
TOP = 'read from the plan studio photo (studio_top.jpg), scaled by the wheelbase and corrected for perspective'
LATE = 'side studio photo, changed to the late-season shape seen in qatar55_side_left.jpg and the Las Vegas photos'
TAGS = {
 'wheelbase': ('estimated', '3400 mm is the 2026 maximum. The wheel rims in the side photo give 3418 mm when scaled by the 18-inch rim instead, so it is at or near the limit; the team has not published it'),
 'xc': ('scaled', SIDE), 'ride': ('estimated', 'the common design plane. The studio car stood at 36 / 88 mm (fitted on the rear wing top, roll hoop and halo, whose heights the rules or the FIA halo fix); all body heights are corrected by 4 mm at the front axle and 36 mm at the rear, about 0.5 degrees'),
 'chassis.tip': ('scaled', SIDE), 'chassis.top': ('scaled', SIDE), 'chassis.bottom': ('scaled', SIDE + ' as far as the front wheel and boards allow'), 'chassis.half_width': ('scaled', TOP + '; behind x 950 ' + RACED), 'chassis.top_width': ('scaled', TOP + '; behind x 950 ' + RACED),
 'chassis.bottom_width': ('estimated', 'hidden in the photos'), 'chassis.waist': ('estimated', 'judged from front 3/4 photos'), 'chassis.r_top': ('estimated', 'judged from highlights in the photos'), 'chassis.crown': ('estimated', 'judged from highlights in the photos'),
 'chassis.x_end': ('estimated', 'model joint, not a real panel edge'), 'chassis.opening': ('scaled', TOP),
 'body.tracks': ('scaled', RACED + '; ahead of x 1500 also studio_top.jpg and studio_side_left.jpg; the inner shape between the visible edges is estimated'), 'body.on_chassis': ('estimated', 'model joint'), 'body.inlet': ('scaled', SIDE), 'body.tail_lip': ('estimated', ''),
 'airbox.stations': ('scaled', LATE + '; ' + RACED), 'fin': ('scaled', LATE),
 'floor.edge': ('scaled', TOP), 'floor.top': ('scaled', SIDE), 'floor.x_end': ('estimated', '2026 rules limit'), 'floor.exit_z': ('estimated', '2026 rules limit'), 'floor.x_cut': ('scaled', TOP),
 'front_wing.elements': ('scaled', RACED + '; angles and camber are estimated'), 'front_wing.open_deg': ('estimated', 'no photo of the open wing was measured'), 'front_wing.hinge': ('estimated', 'placed at the front of the second element'),
 'front_wing.endplate': ('scaled', RACED), 'front_wing.footplate': ('scaled', RACED), 'front_wing.diveplane': ('scaled', RACED),
 'rear_wing.elements': ('scaled', 'visible height of both flaps in studio_rear.jpg (about 5 mm), depth from studio_side_left.jpg and the 2026 rule box; camber and mainplane angle are estimated'), 'rear_wing.open_deg': ('scaled', 'qatar55_side_left.jpg shows the open flap: leading edge up, about 60 mm above the endplates; good to about 10 degrees'), 'rear_wing.hinge': ('scaled', 'at the trailing edge, from the open flap in qatar55_side_left.jpg'),
 'rear_wing.endplate': ('scaled', SIDE + '; moved 50 mm rearward to meet the 2026 rule box'), 'rear_wing.pylons': ('scaled', 'studio_rear.jpg'), 'rear_wing.actuator': ('scaled', 'studio_rear.jpg'),
 'tail': ('scaled', SIDE), 'mirrors': ('scaled', RACED), 'halo': ('scaled', 'plan outline of ring and web from the overhead race photo, strut edges from two side photos, tube thickness from the T-camera; ' + RACED),
 'suspension.front': ('scaled', 'layout (pull-rod) from photos; pick-up points estimated to about 20 mm'), 'suspension.rear': ('scaled', 'layout (push-rod) from photos; inner points are hidden and estimated'),
 'materials': ('estimated', 'dark red nuts, black suit and gloves, by eye from Las Vegas photos'), 'cockpit': ('scaled', TOP + '; helmet, steering wheel and the flat faces beside the headrest ' + RACED), 'details': ('scaled', SIDE + '; T-camera lens solved from the race; pitot rod and thin aerial triangulated from four photos and the T-camera, about 25 mm'), 'colors': ('scaled', 'sampled from Las Vegas photos; chrome changes with the light'),
}


def record():
    """Every number in S with its tag and method. A key without an entry of its own is reported as estimated."""
    out = {'team': S['team'], 'name': S['name'], 'frame': 'mm; x rearward from the front axle, y to the car\'s left, z up from the ground', 'tags': 'measured = printed or official; scaled = read from a photo; estimated = judged by eye or taken from the rules'}
    for k, v in S.items():
        if k in ('team', 'name'): continue
        if k in TAGS or not isinstance(v, dict): t = TAGS.get(k, ('estimated', '')); out[k] = {'value': v, 'tag': t[0], 'how': t[1]}
        else: out[k] = {q: dict(zip(('value', 'tag', 'how'), (w, *TAGS.get(f'{k}.{q}', ('estimated', ''))))) for q, w in v.items()}
    a = lambda v, tag, how: {'value': v, 'tag': tag, 'how': how}; c = S['chassis']; b = S['body']['tracks']; L = lambda x, z: [x, round(z - lev(x))]
    fin, box = S['fin']['top'], S['airbox']['stations']; tail = S['tail']['box'][-1]
    out['overall'] = {
     'length': a(1250 + WB + tail[0], 'scaled', 'nose tip to the end of the crash structure; the rear wing endplates end 38 mm further back (5398 mm in the model)'), 'front_overhang': a(1250, 'scaled', SIDE), 'rear_overhang': a(748, 'scaled', SIDE),
     'top_profile': a([q for q in c['top'] if q[0] <= 770] + [[box[0][0], box[0][1]], [box[1][0], box[1][1]]] + [q for q in fin if q[0] > 1950] + [L(3345, 700)], 'scaled', LATE + '; without the halo (standard part)'),
     'bottom_profile': a([q for q in c['bottom'] if q[0] <= 600] + S['floor']['top'], 'scaled', SIDE + '; behind x 3065 estimated'),
     'nose_underside': a([q for q in c['bottom'] if q[0] <= 0], 'scaled', SIDE),
     'plan_half_width': a([q for q in c['half_width'] if q[0] <= 900] + [q[:2] for q in b['pod_side']], 'scaled', TOP)}
    out['sidepod'] = {
     'inlet': a({'top_lip': L(885, 645), 'outer_edge': L(1000, 500), 'bottom': L(960, 385), 'shape': 'wide letterbox, top lip about 100 mm ahead of the lower edge'}, 'scaled', SIDE),
     'undercut': a({'x': 1400, 'top_half_width': 699, 'foot_half_width': 450, 'note': 'deep, from the inlet back to about x 2000'}, 'scaled', TOP + '; depth judged from front 3/4 photos'),
     'top_line': a([[q[0], q[2]] for q in b['pod_top']], 'scaled', SIDE + '; behind x 2300 hidden by the wheel and estimated'), 'channel': a('concave black channel along the top, six louvres on race day', 'scaled', 'lv55_overhead_race.jpg'), 'ends_at_x': a(2840, 'scaled', TOP)}
    out['wings'] = {'front_span': a(1788, 'scaled', TOP + '; rule limit 1800'), 'front_elements': a(3, 'measured', 'counted in studio_front_wing.jpg'), 'rear_span': a(1112, 'scaled', 'studio_rear.jpg'), 'rear_elements': a(3, 'measured', 'counted in studio_rear.jpg'),
     'rear_pillars': a('two pylons, upright', 'measured', 'seen in studio_rear.jpg')}
    out['suspension_type'] = {'front': a('pull-rod', 'measured', 'reported at launch and visible in photos'), 'rear': a('push-rod', 'measured', 'reported at launch')}
    out['wheel_cover'] = a({'ring_radius': [166, 209], 'dish_behind_ring': {'front': 24, 'rear': 85}, 'orange_ring_radius': [54, 78], 'look': 'rounded white ring with purple roulette fields and JACKPOT CITY; closed black dish inside, shallow at the front with a yellow tag, deep at the rear with thin ribs; orange ring around the nut'}, 'scaled', 'lv23_side_left.jpg and lv55_high_f34_left.jpg against the tyre height; depths from parallax, about 10 mm. The number of ribs is estimated')
    out['recognisable'] = RECOGNISABLE
    return out


RECOGNISABLE = ['Chrome dark-blue engine cover and nose over a black body, unlike any other car in the field', 'White KOMATSU and light-blue BARCLAYS panels on the sidepod, split by a curved black line', 'Copper ribbed battery band on the airbox with a black DURACELL panel behind it',
 'Big silver Atlassian A on the engine cover', 'White front wing mainplane with purple kraken', 'White-lilac roulette ring on the wheels', 'Black nose tip with a white keyline and a column of small sponsor marks', 'Rear endplates: blue-violet top with KOMATSU, white below with a black oval',
 'Tall engine cover fin that reaches the rear wing']


if __name__ == '__main__':
    import json, os
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'research', 'cars', 'williams', 'spec.json'); r = record(); json.dump(r, open(p, 'w'), indent=1)
    from collections import Counter
    n = Counter(q['tag'] for v in r.values() if isinstance(v, dict) for q in ([v] if 'tag' in v else v.values())); print(os.path.abspath(p), dict(n))
