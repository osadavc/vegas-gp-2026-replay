"""Audi R26, Las Vegas 2026 (#5 Bortoleto, #27 Hulkenberg). tools/bl blender/cars/audi/build.py [-- lods]
Numbers come from research/cars/audi/spec.json (calibrated photos). Design frame, mm: x rearward from the front axle, y left, z up."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
import numpy as np
from f1base import spec, build, bodywork as B, running as R, cockpit as C, layout as LY
from f1base.geom import *
OUT = os.path.join(HERE, 'out'); build.OUT = OUT; ax = 3400.; r_ = lambda x: 32 + 20*A(x)/ax

# Heights below were read from calibrated photos whose body sits higher than at race ride height: 45/91 mm at the axles in the studio, 32/52 in the
# design frame (research/cars/audi/measure/ride.py). low() and race() take that off; wheels and outer suspension points are measured from the ground.
lift = lambda x: 12.7 + 26.3*A(x)/ax
sym = lambda rows: [[-r[0], *r[1:]] for r in rows[:0:-1]] + rows


def low(patches):
    for p in patches: P = np.array(p.P, float); P[..., 2] -= lift(P[..., 0]); p.P = P
    return patches


def el(rows):
    """Wing rows from both edges in race heights -> library rows (y, x, z, chord, angle, thickness, camber); the height is moved to the studio frame, race() moves it back."""
    return [[y, a, round(float(b + lift(a)), 1), round(float(np.hypot(c-a, d-b)), 1), round(float(np.degrees(np.arctan2(d-b, c-a))), 2), t, k] for y, a, b, c, d, t, k in rows]


def race(s):
    d = lambda rows, kx, kz, x0=0: [[round(float(v - lift(r[kx]+x0)), 1) if i in kz else v for i, v in enumerate(r)] for r in rows]; xc = s['xc']; c, f, w, r, t, m, q = [s[k] for k in ('chassis', 'floor', 'front_wing', 'rear_wing', 'tail', 'mirrors', 'suspension')]
    for k in ('top', 'bottom'): c[k] = d(c[k], 0, (1,))
    for k in ('top', 'edge_z'): f[k] = d(f[k], 0, (1,))
    f['exit_z'] -= float(lift(f['x_end'])); w['elements'] = [d(e, 1, (2,)) for e in w['elements']]; w['hinge'] = d(w['hinge'], 1, (2,)); w['endplate']['side'] = d(w['endplate']['side'], 0, (1, 2)); w['diveplane']['z'] = [float(z-lift(x)) for x, z in zip(w['diveplane']['x'], w['diveplane']['z'])]
    r['elements'] = [d(e, 1, (2,), ax) for e in r['elements']]; r['hinge'] = d([r['hinge']], 0, (1,), ax)[0]; r['brace'] = d([r['brace']], 0, (1,), ax)[0]; r['actuator']['z'] -= float(lift(ax+286))
    for k in ('foot', 'top'): r['pylons'][k] = d([r['pylons'][k]], 0, (2,), ax)[0]
    t['box'] = d(t['box'], 0, (2, 3), ax); m['z'] = [float(z-lift(1060)) for z in m['z']]; m['stalk'] = d(m['stalk'], 0, (2,), xc); s['details']['nose_cams']['z'] -= float(lift(-234))
    for a, x0 in (('front', 0), ('rear', ax)):
        for v in q[a]['arms'].values(): v['in'] = d(v['in'], 0, (2,), x0)
    return s


S = spec.merge(spec.DEFAULT, race({
 'team': 'audi', 'name': 'Audi R26', 'wheelbase': 3400, 'xc': 1780, 'ride': [32, 52],
 'chassis': {
  'tip': {'x': -1228, 'round': 36, 'p': 2.7},
  'top': [[-1228, 283], [-1200, 296], [-1150, 310], [-1128, 316], [-1050, 338], [-1010, 353], [-892, 398], [-774, 431], [-657, 470], [-539, 503], [-366, 566], [-216, 602], [-21, 635], [93, 658], [257, 673], [401, 677], [518, 688], [727, 694], [965, 692], [1180, 700], [1360, 706], [1500, 713], [1700, 724], [1800, 732], [1900, 734]],
  'bottom': [[-1228, 240], [-1204, 224], [-1175, 217], [-1116, 206], [-1034, 225], [-862, 261], [-700, 293], [-300, 296], [0, 286], [410, 273], [600, 290], [900, 280], [1100, 200], [1900, 130]],
  'half_width': [[-1228, 101], [-1100, 108], [-962, 120], [-633, 126], [-310, 132], [-117, 154], [73, 172], [324, 187], [511, 203], [635, 218], [791, 237], [946, 261], [1042, 273], [1200, 288], [1400, 303], [1800, 316], [1900, 316]],
  'top_width': [[-1240, 74], [-962, 92], [-633, 98], [-310, 104], [0, 130], [324, 150], [635, 182], [946, 216], [1042, 240], [1200, 262], [1400, 286], [1800, 292], [1900, 292]],
  'bottom_width': [[-1240, 80], [-962, 90], [-600, 82], [0, 82], [410, 110], [900, 180], [1200, 240], [1900, 280]],
  'waist': [[-1240, .5], [-600, .6], [0, .72], [600, .78], [1000, .8], [1900, .8]],
  'r_top': [[-1240, 46], [-600, 42], [0, 44], [900, 42], [1300, 40], [1900, 40]], 'crown': [[-1240, 10], [-600, 9], [0, 10], [600, 9], [1000, 5], [1900, 3]], 'x_end': 1880,
  'opening': {'x0': 942, 'round': 72, 'p': 2.1, 'half_width': [[942, 172], [1014, 173], [1050, 188], [1085, 200], [1142, 215], [1205, 233], [1262, 247], [1330, 263], [1391, 273], [1460, 277], [1550, 277], [1665, 275], [1736, 259], [1779, 215], [1790, 196]], 'x1': 1790, 'lip': 4, 'liner': 150}},
 'floor': {'edge': [[1080, 300], [1120, 560], [1170, 700], [1240, 748], [1320, 761], [1560, 751], [1880, 735], [2199, 725], [2519, 715], [2726, 705], [3060, 698]], 'top': [[1080, 96], [1400, 116], [2300, 122], [2900, 130], [3065, 134], [3400, 200], [3700, 340]],
           'edge_z': [[1080, 84], [1400, 104], [2300, 112], [3065, 122]], 'edge_curl': 20, 'rear_half_width': 370, 'exit_z': 350, 'x_end': 3760, 'x_cut': 3062},
 # front wing as raced in Las Vegas and Mexico (edges triangulated in two race photos, plan from the studio top view). Rows: y, x and z of the
 # leading edge, x and z of the trailing edge, thickness, camber. Heights are race heights; the studio car had shallower flaps in low-drag mode
 'front_wing': {'elements': [
   el([(0, -1240, 146, -958, 153, .1, .05), (131, -1206, 146, -943, 156, .1, .05), (200, -1186, 152, -918, 156, .105, .055), (260, -1167, 158, -893, 157, .11, .06), (320, -1147, 167, -864, 159, .115, .07), (400, -1120, 184, -826, 162, .115, .075), (480, -1094, 199, -780, 168, .11, .075), (560, -1062, 193, -726, 171, .105, .07), (620, -1036, 173, -684, 165, .1, .06), (655, -1019, 157, -658, 156, .09, .05)]),
   el([(131, -955, 178, -828, 203, .085, .05), (200, -930, 182, -798, 208, .085, .055), (260, -905, 186, -773, 211, .085, .06), (320, -876, 191, -747, 213, .085, .06), (400, -838, 198, -702, 211, .085, .06), (480, -792, 207, -652, 204, .085, .06), (560, -738, 208, -600, 193, .085, .05), (620, -696, 194, -565, 182, .085, .05), (655, -668, 184, -546, 176, .085, .05)]),
   el([(131, -838, 217, -735, 258, .08, .06), (200, -808, 222, -690, 264, .075, .07), (260, -783, 225, -645, 271, .07, .08), (320, -757, 227, -605, 275, .07, .085), (400, -712, 225, -560, 271, .07, .085), (480, -662, 218, -520, 261, .07, .08), (560, -610, 207, -480, 239, .07, .07), (620, -575, 196, -462, 214, .075, .06), (655, -556, 190, -452, 202, .08, .05)])],
  'hinge': [[131, -945, 186], [655, -662, 194]], 'open_deg': -20, 'hangers': [], 'pylon': {'y': 136, 'x': [-1182, -950], 'thick': 20, 'top_y': 112},
  'endplate': {'side': [[-1012, 128, 142], [-983, 122, 166], [-897, 116, 200], [-819, 114, 249], [-754, 114, 301], [-699, 114, 340], [-646, 114, 360], [-535, 118, 373], [-470, 126, 388], [-448, 134, 352], [-417, 146, 166]], 'y': [[-1012, 655], [-800, 657], [-600, 660], [-417, 665]], 'flare': 6, 'thick': 10},
  'diveplane': {'x': [-752, -598], 'z': [340, 362], 'y1': 903, 'twist': 8}, 'strakes': []},
 'rear_wing': {'elements': [
   sym([[0, 170, 877, 270, -4, .09, .085], [200, 170, 881, 266, -3.2, .09, .085], [400, 171, 901, 253, -1.8, .09, .075], [516, 171, 918, 241, -.5, .09, .06], [577, 171, 920, 237, 0, .09, .05]]),
   sym([[0, 446, 872, 139, 20, .085, .07], [200, 443, 879, 139, 19, .085, .07], [400, 428, 905, 142, 13, .085, .06], [512, 418, 930, 141, 6, .085, .05], [577, 416, 934, 140, 5, .085, .05]]),
   sym([[0, 574, 933, 67, 44, .1, .05], [200, 572, 937, 67, 38, .1, .05], [400, 564, 949, 69, 26, .1, .05], [512, 556, 956, 77, 17, .1, .05], [577, 554, 958, 78, 15, .1, .05]])],
  'flap_y': 520, 'hinge': [530, 915], 'open_deg': -28, 'gurney': 0,
  'endplate': {'rows': [[931, 562, 185, 712], [928, 563, 160, 720], [916, 566, 145, 723], [889, 569, 128, 723], [820, 571, 122, 723], [765, 570, 118, 722], [740, 561, 119, 716], [700, 543, 126, 703], [625, 504, 146, 681], [560, 460, 166, 662], [481, 398, 184, 640], [445, 376, 192, 630], [420, 367, 197, 624], [364, 366, 206, 624]], 'thick': 11, 'flare': 0},
  'pylons': {'y': 69, 'foot': [100, 214, 560], 'top': [232, 348, 866], 'thick': 17, 'lean': 32}, 'actuator': {'x': [153, 420], 'z': 1025, 'r': [27, 31], 'strut': False}, 'brace': [590, 433, 90, 20]},
 'tail': {'exhaust': {'r': 47, 'z': 482, 'x0': -60, 'x1': 415}, 'box': [[-260, 150, 130, 470], [-40, 132, 150, 452], [150, 100, 200, 440], [330, 72, 262, 462], [452, 60, 296, 472], [678, 52, 297, 473]]},
 'mirrors': {'x_dx': [-805, -722], 'y': [480, 690], 'z': [713, 768], 'sweep': 88, 'stalk': [[-680, 497, 600], [-684, 512, 670], [-708, 548, 734]], 'rear_stay': None},
 'suspension': {'front': {'type': 'push', 'arms': {
     'upper': {'out': [0, 586, 550], 'in': [[-42, 150, 578], [383, 194, 566]], 'chord': 62, 'thick': 20, 'lead': 96}, 'lower': {'out': [4, 605, 318], 'in': [[-52, 140, 356], [360, 168, 366]], 'chord': 78, 'thick': 24},
     'rod': {'out': [50, 598, 344], 'in': [[250, 200, 574]], 'chord': 46, 'thick': 20}, 'track': {'out': [-92, 595, 267], 'in': [[-60, 128, 333]], 'chord': 50, 'thick': 18}}},
   'rear': {'type': 'push', 'arms': {'upper': {'out': [20, 512, 498], 'in': [[-306, 200, 520], [130, 96, 480]], 'chord': 78, 'thick': 24}, 'lower': {'out': [0, 520, 216], 'in': [[-463, 250, 262], [90, 100, 262]], 'chord': 88, 'thick': 26},
     'rod': {'out': [-60, 484, 262], 'in': [[-200, 170, 560]], 'chord': 46, 'thick': 20}, 'track': {'out': [128, 510, 262], 'in': [[150, 98, 300]], 'chord': 52, 'thick': 18}, 'shaft': {'out': [0, 520, 340], 'in': [[-20, 100, 312]], 'chord': 60, 'thick': 40}}}},
 'wheels': {'cover': {'r_in': 153, 'r_out': 232, 'dish': 12, 'style': 'ring'}, 'spokes': 10},
 'details': {'pitot': [], 'antennas': [[307, 0, 228], [657, 0, 150]], 'nose_cams': {'x': -234, 'y': 236, 'z': 447, 'size': [164, 74, 38]}, 'cam360': [475, 0], 'fia_light': False, 'tcam': {'lens': [104, 109, 1082], 'pitch': -17.2, 'fov': 52.4}},
 'materials': {'M_Nut_L': {'color': '#cf2720'}, 'M_Nut_R': {'color': '#93b414'}, 'M_AccentRed': {'color': '#d8f000', 'metallic': 0, 'roughness': .4}},
 'halo': {'ring': [[0, 69, 34], [124, 65, 33], [184, 56, 31], [238, 45, 30], [274, 37, 30], [291, 34, 30]]},
 'cockpit': {'windscreen': 0, 'helmet_dx': [-210, 8, 748], 'head_pitch': 6, 'eye_dx': [-300, 0, 752], 'wheel_dx': [-652, 0, 606], 'wheel_tilt': 13},
 'finish': {'M_Livery': 'satin'}, 'colors': {'primary': '#b2b3b0', 'secondary': '#0f0f0f', 'accent': '#e80e08', 'halo': '#b2b3b0'},
 'chart_scale': {'chassis': 1.15, 'rw_endplate_L': 1.2, 'rw_endplate_R': 1.2, 'halo': 1.8, 'halo_in': 1.8, 'headrest': 1.7, 'mirror_L': 1.5, 'mirror_R': 1.5, 'mirror_blade_L': 1.7, 'mirror_blade_R': 1.7, 'arm_name_L': 1.6, 'arm_name_R': 1.6, 'fw_endplate_L': 1.2, 'fw_endplate_R': 1.2, 'board_L': 1.1, 'board_R': 1.1},
}))

# ================================================================ sidepod and engine cover
XE, XT, XM = 2813., 3345., 1836.                                               # cut edge of the red pod, end of the cover, airbox mouth
D_ = lambda rows: [(x, y, round(float(z + lift(x)), 1)) for x, y, z in rows]     # rows whose height is already the race height
POD = {  # floor up to the black shoulder, x to 2813. The front has two bodies: a narrow upper deck that overhangs, and a lower one that bulges out ahead of it
 'base':  [(1000, 262, 105), (1101, 400, 106), (1176, 510, 110), (1260, 545, 114), (1342, 556, 118), (1405, 600, 122), (1500, 690, 126), (1734, 728, 126), (2100, 712, 128), (2400, 668, 132), (2600, 612, 136), (2700, 570, 138), (XE, 486, 142)],
 'foot':  [(985, 262, 240), (1043, 350, 215), (1101, 455, 190), (1176, 545, 168), (1260, 556, 155), (1342, 556, 148), (1405, 604, 146), (1500, 684, 150), (1734, 702, 150), (2100, 690, 152), (2400, 646, 156), (2600, 588, 160), (2700, 546, 162), (XE, 456, 166)],
 'edge':  [(968, 285, 371), (1011, 392, 362), (1043, 452, 350), (1101, 534, 322), (1139, 568, 303), (1176, 582, 285), (1213, 584, 270), (1260, 575, 245), (1342, 566, 218), (1405, 606, 206), (1500, 682, 203), (1734, 692, 203), (2100, 680, 204), (2348, 640, 210), (2506, 608, 214), (2633, 573, 218), (2728, 526, 221), (XE, 440, 225)],
 'hip':   [(985, 324, 398), (1011, 382, 410), (1043, 428, 412), (1101, 492, 405), (1139, 526, 398), (1176, 545, 388), (1213, 552, 378), (1260, 552, 360), (1342, 560, 335), (1405, 606, 322), (1457, 652, 314), (1500, 685, 310), (1734, 719, 310), (2100, 685, 296), (2348, 644, 290), (2506, 612, 283), (2633, 577, 277), (2728, 530, 272), (XE, 438, 268)],
 'mid':   [(1000, 346, 521), (1032, 386, 522), (1089, 420, 522), (1141, 448, 521), (1193, 476, 520), (1245, 498, 516), (1296, 512, 510), (1342, 542, 500), (1374, 586, 492), (1405, 620, 484), (1457, 664, 470), (1556, 704, 456), (1734, 718, 440), (1900, 710, 418), (2100, 683, 392), (2348, 632, 352), (2506, 594, 330), (2633, 556, 312), (2728, 508, 304), (XE, 426, 312)],
 'lipo':  D_([(1001, 376, 566), (1032, 388, 566), (1089, 402, 566), (1141, 423, 566), (1193, 446, 566), (1245, 470, 564), (1296, 485, 562), (1326, 503, 561), (1348, 534, 561), (1374, 578, 562), (1405, 606, 566), (1457, 640, 572), (1556, 672, 580), (1650, 688, 574), (1734, 692, 562), (1800, 693, 547), (1900, 692, 518), (2000, 684, 478), (2100, 664, 428), (2300, 622, 360), (2506, 562, 322), (2633, 518, 304), (2728, 474, 303), (XE, 404, 350)]),
 'crest': D_([(1003, 350, 588), (1032, 362, 592), (1089, 380, 596), (1141, 398, 599), (1193, 420, 601), (1245, 443, 603), (1296, 458, 604), (1326, 473, 604), (1348, 498, 604), (1374, 536, 605), (1405, 566, 609), (1457, 590, 615), (1556, 606, 614), (1650, 606, 605), (1734, 603, 592), (1800, 601, 580), (1900, 606, 550), (2000, 606, 509), (2100, 594, 463), (2300, 574, 376), (2506, 512, 330), (2633, 468, 326), (2728, 430, 356), (XE, 380, 414)]),
 # joint between the cover and the outer panel, a sharp V from x 1800 back; read from the Las Vegas and Austin photos together
 'joint': D_([(995, 328, 602), (1122, 372, 604), (1210, 398, 606), (1300, 432, 610), (1400, 501, 615), (1500, 527, 611), (1604, 534, 594), (1700, 544, 574), (1800, 557, 545), (1875, 555, 506), (1950, 550, 463), (2025, 541, 420), (2100, 524, 374), (2175, 522, 340), (2250, 524, 326), (2350, 520, 322), (2506, 482, 325), (2633, 440, 335), (2728, 412, 370), (XE, 372, 427)]),
 'valley':D_([(985, 300, 606), (1122, 345, 606), (1210, 372, 608), (1300, 402, 612), (1400, 440, 616), (1500, 456, 606), (1604, 466, 577), (1700, 470, 546), (1800, 476, 516), (1900, 481, 483), (2000, 480, 440), (2100, 475, 393), (2300, 468, 346), (2506, 440, 334), (2633, 418, 350), (2728, 396, 386), (XE, 364, 440)]),
 'wall_l':D_([(960, 268, 604), (1122, 314, 612), (1210, 332, 616), (1300, 358, 622), (1400, 390, 631), (1500, 410, 628), (1604, 415, 604), (1700, 417, 575), (1800, 418, 545), (1900, 416, 517), (2000, 422, 486), (2100, 429, 454), (2300, 416, 418), (2506, 398, 436), (2633, 380, 443), (2728, 366, 456), (XE, 350, 466)]),
 'wall_u':D_([(955, 250, 606), (1122, 290, 616), (1210, 303, 624), (1300, 320, 635), (1400, 346, 650), (1506, 372, 656), (1604, 381, 642), (1700, 386, 617), (1800, 390, 590), (1900, 391, 566), (2000, 397, 550), (2100, 401, 540), (2300, 379, 538), (2506, 352, 539), (2633, 340, 523), (2728, 331, 506), (XE, 322, 488)]),
 'brow':  D_([(950, 236, 604), (1122, 268, 610), (1300, 294, 642), (1400, 312, 664), (1506, 328, 680), (1604, 338, 682), (1738, 348, 676), (1900, 351, 672), (2100, 354, 680), (2300, 354, 660), (2506, 342, 623), (2633, 332, 595), (2728, 324, 571), (XE, 317, 551)]),
}
stu = lambda rows: [(x, y, z + float(lift(x))) for x, y, z in rows]                       # race heights -> the studio heights that low() takes off again
# Shared by the pod and the tail: black shoulder up to the spine. The race car carries a wider, flat-topped airbox and cover than the studio car: rows from the
# mouth back were fitted to the outlines in the Las Vegas (2), Mexico and Austin photos (research/cars/audi/measure/cover.py; outlines agree within about 15 mm).
TOP = {
 'sho':   [(950, 222, 618), (1122, 250, 628), (1300, 276, 660), (1506, 292, 694), (1700, 304, 713), (1800, 312, 728), (1900, 320, 732), (2100, 330, 735), (2300, 334, 742), (2450, 328, 742), (2600, 314, 734), (2700, 304, 725), (XE, 294, 712), (2951, 280, 694), (3237, 226, 658), (XT, 178, 621)],
 'shelf': [(950, 190, 606), (1300, 236, 650), (1700, 256, 698), (XM, 250, 742), (1900, 246, 742), (2100, 244, 750), (2350, 226, 757), (2550, 208, 754), (XE, 182, 742), (3000, 160, 716), (3200, 140, 684), (XT, 132, 629)],
 'fillet':[(950, 150, 620), (1700, 180, 690)] + stu([(XM, 108, 768), (1950, 144, 772), (2100, 142, 774), (2350, 148, 746), (2550, 140, 735), (2700, 125, 728), (2900, 95, 703), (3100, 74, 670), (XT, 62, 592.4)]),
 'neck':  [(950, 120, 610), (1700, 130, 680)] + stu([(XM, 106, 862), (1950, 119, 838), (2100, 126, 822), (2250, 122, 808), (2400, 114, 796), (2550, 104, 778), (2700, 90, 753), (2860, 70, 723), (3050, 46, 684), (XT, 30, 593.4)]),
 'lobe':  [(950, 90, 600), (1700, 100, 680)] + stu([(XM, 165, 943), (1950, 170, 946), (2100, 169, 930), (2250, 172, 912), (2400, 166, 878), (2550, 156, 842), (2700, 130, 806), (2860, 90, 757), (3050, 50, 706), (XT, 12, 594.4)]),
 'crown': [(950, 40, 590), (1700, 50, 680)] + stu([(XM, 122, 1001), (1950, 134, 994), (2100, 134, 981), (2250, 137, 966), (2400, 132, 942), (2550, 98, 897), (2700, 62, 844), (2860, 34, 793), (3050, 20, 740), (XT, 5, 595.4)]),
 'ridge': [(950, 0, 590), (1700, 0, 680)] + stu([(XM, 0, 1013), (2201, 0, 1013), (2300, 0, 1009), (2394, 0, 997), (2600, 0, 905), (2848, 0, 799), (3050, 0, 716), (3203, 0, 652), (XT, 0, 595.4)]),
}
TAIL = {  # black inner cover behind the cut edge; its end is a flat, wide exit (rear view)
 'base':  [(XE, 380, 142), (2950, 330, 146), (3100, 285, 178), (3230, 214, 300), (XT, 122, 428)], 'foot':  [(XE, 348, 210), (2950, 300, 212), (3100, 264, 236), (3230, 224, 340), (XT, 164, 442)],
 'low':   [(XE, 306, 330), (2950, 262, 330), (3100, 240, 346), (3230, 232, 410), (XT, 202, 480)], 'mid':   [(XE, 300, 450), (2950, 264, 454), (3100, 248, 468), (3230, 246, 496), (XT, 225, 526)],
 'high':  [(XE, 306, 560), (2951, 284, 566), (3100, 266, 572), (3230, 253, 574), (XT, 225, 566)], 'brow':  [(XE, 308, 650), (2951, 292, 646), (3237, 249, 626), (XT, 203, 605)],
}


def skin(T, X, per=12, L0=150., smooth=2.2):
    """Surface through character lines with a fixed number of columns between two lines. The front rows follow each line's own start."""
    T = {k: A(v) for k, v in T.items()}; x0 = X[0]; C = np.empty((len(X), len(T), 3))
    for j, t in enumerate(T.values()):
        a = t[0, 0]; x = X.copy(); f = X < x0 + L0
        if a > x0: x[f] = a + (X[f]-x0)*(x0+L0-a)/L0
        C[:, j, 0] = x; C[:, j, 1:] = pchip(t[:, 0], t[:, 1:], x)
    C[..., 1:] = smooth1(C[..., 1:], smooth); G = np.stack([crom(c, per, even=False) for c in C]); return smooth1(G, 1.1, axis=1)


def audi_body(spec):
    X = np.unique(np.concatenate([950 + 150*np.linspace(0, 1, 26)**1.4, np.linspace(1100, XM, 54), np.linspace(XM, 1870, 8), np.linspace(1870, XE, 78)])); per = 12
    H = skin({**POD, **TOP}, X, per); X2 = np.linspace(XE, XT, 42); K = skin({**TAIL, **TOP}, X2, per, smooth=0); np_, nt = len(POD), len(TAIL); js, ks = np_*per, nt*per
    n = min(H.shape[1]-js, K.shape[1]-ks); K[0, ks:] = H[-1, js:]; H[:, -1, 1] = 0; K[:, -1, 1] = 0
    def full(G): return full_section(G)
    F, Q = full(H), full(K); N, M = grid_normals(F), grid_normals(Q); w = F.shape[1]; w2 = Q.shape[1]
    N *= -1 if (N[:, js+2, 2]).sum() < 0 else 1; M *= -1 if (M[:, ks+2, 2]).sum() < 0 else 1
    a, b = N[-1, js:w-js], M[0, ks:w2-ks]; m = a + b; m /= np.linalg.norm(m, axis=1, keepdims=True); N[-1, js:w-js] = m; M[0, ks:w2-ks] = m
    cut = int(np.searchsorted(X, XM-.01)); skip = np.zeros((len(X)-1, w-1), bool); skip[:cut, js:w-1-js] = True; nv = H.shape[1]
    out = [Patch('body', F, 'M_Livery', part='body', N=N, skip=skip, keep_u=(cut,), keep_v=(js, nv-1, w-1-js), tol=.7), Patch('body_tail', Q, 'M_Livery', part='body', N=M, keep_v=(ks, w2//2, w2-1-ks), tol=.8)]
    e = lambda name: list(POD).index(name)*per; g = -1 if B._inward(H) else 1
    # inlet: red rolled lip from the lower inner corner over the outer edge to the top inner corner, then a dark duct
    G = H[:, e('edge'):e('wall_l')+1]; L = rolled_edge(G, 'u0', 8, 0, n=8, inset=g); c0 = A([0, 318, 512]); D = [L[-1]]
    for k in (.1, .5, 1.): D.append(L[-1]*[1, 0, 0] + A([380*k, 0, 0]) + (c0 + (L[-1]-c0)*(1-.2*k))*[0, 1, 1])
    B.both(out, Patch('inlet_lip_L', L, 'M_Livery', part='inlet_lip', out=[1500, 318, 512], tol=.6), Patch('inlet_duct_L', np.stack(D), 'M_Duct', out='in', tol=2, lod=1, double=True), Patch('inlet_core_L', ruled(D[-1], np.repeat(D[-1].mean(0)[None], len(D[-1]), 0), 3), 'M_Radiator', chart=40., out=[9000, 318, 500], lod=1, tol=3))
    X_ = rbox((80, 80, 36), 11, 4); X_[..., 1] = X_[..., 1] + 644; X_[..., 0] += 1404; X_[..., 2] += 554 + lift(1404) - (X_[..., 1]-644)*.12; B.both(out, Patch('pod_box_L', X_, 'M_Livery', part='body', lod=1, tol=.6))
    # cut edge of the pod and the dark gap behind it
    t = rolled_edge(H[:, e('foot'):js+1], 'u1', 3, 90, n=4, inset=g); B.both(out, Patch('pod_edge_L', t, 'M_CarbonMatte', tol=1.4, double=True))
    p, q = resample(H[-1, e('foot'):js+1], 40), resample(K[0, per:ks+1], 40); B.both(out, Patch('pod_gap_L', ruled(p - [70, 0, 0], q + [30, 0, 0], 4), 'M_Duct', out=[-3000, 300, 400], tol=2, double=True))
    # tail end: rolled lip, black inside
    t = rolled_edge(K[:, per:], 'u1', 4, 260, n=4, inset=-1 if B._inward(K) else 1); B.both(out, Patch('tail_lip_L', t, 'M_CarbonMatte', tol=1.5, double=True))
    # black bulkhead across the whole cover, so that nobody looks into the empty shell through the rear opening
    ex = Q[-26, per:w2-per]; ex = np.vstack([ex, ex[:1]]); out.append(Patch('tail_dark', ruled(ex, np.repeat(ex.mean(0)[None], len(ex), 0), 3), 'M_Duct', out=[9000, 0, 500], tol=3, double=True))
    # airbox mouth of the race car: a wide opening, widest in its upper third, inside a thick rounded lip that thins out to 12 mm at the bottom.
    # The inner outline was read from three race photos (v309, mex, lvtop), which agree within 8 mm
    j = js + list(TOP).index('neck')*per; E = F[cut, j:w-j]; c = A([XM, 0, 925 + lift(XM)]); hz = float(lift(XM)); th = np.linspace(-np.pi/2, 1.5*np.pi, 161)
    INN = A([(0, 834), (22, 838), (45, 848), (65, 860), (80, 870), (95, 881), (108, 893), (120, 908), (127, 925), (128, 940), (122, 953), (110, 965), (90, 975), (60, 983), (30, 987), (0, 988)]); LOW = A([(0, 821), (22, 825), (45, 835), (66, 847), (90, 856)])
    def polar(P): a = np.unwrap(np.arctan2(P[:, 1]-c[2], P[:, 0])); a += -np.pi/2 - a[0] if abs(a[0] + np.pi/2) < .6 else 0; return np.interp(th, a, np.hypot(P[:, 0], P[:, 1]-c[2]))
    up = E[::-1] if E[0, 1] < 0 else E; up = up[up[:, 1] >= -1e-6]; up = up[np.argsort(-up[:, 2])][::-1][:, 1:]; half_o = np.vstack([LOW + [0, hz], up]); half_o[-1, 0] = 0; half_i = INN + [0, hz]
    both_ = lambda h: np.vstack([h, (h[:-1]*[-1, 1])[::-1]]); ro, ri_ = polar(both_(half_o)), polar(both_(smooth1(crom(half_i, 60), 1.5))); ro, ri_ = [(v + v[::-1])/2 for v in (ro, ri_)]; dirs = np.column_stack([0*th, np.cos(th), np.sin(th)])
    rows = [c + dirs*(ro + (ri_-ro)*(1-np.cos(u))/2)[:, None] - A([1, 0, 0])*19*np.sin(u)**.9 for u in np.linspace(0, np.pi, 16)]
    out.append(Patch('airbox_lip', np.stack(rows[:12]), 'M_Livery', part='airbox_lip', cv=True, out=[1900, 0, 965], tol=.5)); z = rows[-1]; D = rows[11:]
    for x, k in ((14, .985), (46, .96)): D.append(c + (z-c)*[0, k, k] + [x, 0, 0])
    out.append(Patch('airbox_red', np.stack(D), 'M_Livery', part='airbox_red', cv=True, out='in', tol=.6)); D2 = [D[-1]]
    for x, k in ((100, .88), (230, .7)): D2.append(c + (z-c)*[0, k, k] + [x, 0, 0])
    D2.append(np.repeat(D2[-1].mean(0)[None], len(z), 0)); out.append(Patch('airbox_duct', np.stack(D2), 'M_Duct', out='in', tol=2, lod=1, cv=True, double=True))
    # under the lower lip the space between the struts is open and black; below it the silver deck runs down to the shelf behind the headrest
    jf = js + list(TOP).index('fillet')*per; a_ = np.linspace(0, np.pi, 26); ly = np.vstack([LOW + [0, hz], [[abs(F[cut, j, 1]), F[cut, j, 2]]]]); e_ = resample(F[cut, jf:j+1][::-1], 10); rows = []
    for p, k in zip(e_, np.linspace(0, 1, 10)): y = -np.cos(a_)*(abs(p[1])-1); d_ = np.interp(abs(y), ly[:, 0], ly[:, 1]) - ly[-1, 1]; rows.append(np.column_stack([XM + 3 + 60*np.sin(a_)**.7*min(1, .25 + 3*k)*(k < .99), y, p[2] + d_*(1-k)**2]))
    out.append(Patch('airbox_gap', np.stack(rows), 'M_Duct', out=[-3000, 0, 800], tol=.5, lod=1, double=True)); e_ = resample(F[cut, js:jf+1][::-1], 8)
    out.append(Patch('airbox_chin', np.stack([np.column_stack([XM - 6*np.sin(a_), -np.cos(a_)*abs(p[1]), np.full(26, p[2])]) for p in e_]), 'M_Livery', part='airbox', out=[2400, 0, 800], tol=.8))
    # roll hoop: two slim silver struts from one point under the camera mast, in front of the mouth, down to the deck beside the headrest
    C = crom(stu([(1826, 9, 1001), (1821, 25, 966), (1816, 43, 922), (1810, 64, 872), (1803, 87, 815), (1799, 102, 772), (1798, 113, 736)]), 20); B.both(out, Patch('airbox_strut_L', cap(sweep(C, superellipse(6.6, 14, 2.3, 18), up=(1, 0, 0), scale=np.column_stack([np.interp(np.linspace(0, 1, 20), [0, .12, .3, 1], [1.7, 1.15, 1, 1.15])]*2))), 'M_Livery', part='airbox', tol=.5))
    out.append(Patch('airbox_apex', rbox((30, 38, 24), 11, 5) + [1829, 0, 1000 + lift(1829)], 'M_Livery', part='airbox', lod=1, tol=.5))
    for y in (-15, 0, 15): out.append(Patch(f'ers_light{y}', rbox((5, 8, 8), 2) + [1863.5, y, 1018 + lift(1863)], 'M_ErsLight', lod=0))
    return low(out)


def audi_fin(spec):
    t = A([(2182, 1041), (2300, 1043), (2362, 1040), (2497, 1016), (2612, 997), (2728, 975), (2844, 952), (2959, 936), (3074, 926), (3226, 910)]); b = A([(2194, 1036), (2394, 1010), (2600, 915), (2848, 812), (3050, 735), (3203, 690), (3292, 688)]); n = 60
    k = np.linspace(0, 1, n); xt, xb = t[0, 0] + (t[-1, 0]-t[0, 0])*k, b[0, 0] + (b[-1, 0]-b[0, 0])*k; M = ruled(np.column_stack([xb, 0*xb, prof(b, xb)]), np.column_stack([xt, 0*xt, prof(t, xt)]), 14)
    th = np.full(M.shape[:2], 10.); th *= np.linspace(1.3, .7, 14)[None]; th[-8:] *= np.linspace(1, .5, 8)[:, None]; th[:6] *= np.linspace(.3, 1, 6)[:, None]; return low([Patch('fin', plate(M, th), 'M_Livery', part='fin', tol=.6)])


# ================================================================ floor: the library floor with a thin raised edge
def audi_floor(spec):
    out = B.floor(spec); f = spec['floor']; e = A(f['edge'])
    for p in out:
        if p.name not in ('floor_L', 'floor_R'): continue
        P = p.P; n = 26; s = 1 if p.name == 'floor_L' else -1; t = np.linspace(0, 1, n); top = P[:, :n, 2]; q = np.clip((t-.80)/.12, 0, 1); q = q*q*(3-2*q); u = P[:, n+5:, 2][:, ::-1]
        nu = u*(1-q) + (top-9)*q; P[:, n+5:, 2] = nu[:, ::-1]; a = np.linspace(np.pi/2, -np.pi/2, 7)[1:-1]; m = (top[:, -1:] + nu[:, -1:])/2; h = (top[:, -1:] - nu[:, -1:])/2; P[:, n:n+5, 2] = m + np.sin(a)*h; P[:, n:n+5, 1] = P[:, n-1:n, 1] + s*np.cos(a)*h; p._N = None
    k = np.linspace(0, 1, 12); M = np.stack([np.column_stack([3800 + 214*k, 486 - 100*k**1.4, 262 + (338-262)*q + 0*k]) for q in np.linspace(0, 1, 6)], 1); B.both(out, Patch('floor_flag_L', plate(M, 7), 'M_Carbon', chart=32., lod=1, tol=.8))
    return out


# ================================================================ boards (Las Vegas: one tall black panel) and its stay
def audi_boards(spec):
    out = []; pl = [[640, 886], [860, 874], [1000, 846], [1127, 806], [1250, 756]]; X = np.linspace(646, 1236, 40); y = prof(pl, X); hi = prof([[646, 372], [700, 378], [900, 374], [985, 364], [1080, 300], [1160, 232], [1236, 168]], X); lo = np.full(40, 100.)
    M = np.stack([np.column_stack([X + 0*X, y - 24*(1-k) - 14*np.sin(k*np.pi), lo + (hi-lo)*k]) for k in np.linspace(0, 1, 14)], 1); B.both(out, Patch('board0_L', plate(M, 9), 'M_Livery', part='board_L', tol=.7))
    X = np.linspace(560, 1330, 40); y = prof([[560, 850], *pl[1:], [1330, 752]], X); t = np.linspace(0, 1, 40); wd = 150*np.sin(np.pi*np.clip(t*1.05+.05, 0, 1))**.45
    M = np.stack([np.column_stack([X, y + 18 - wd*k, 92 + 26*(2*k-.9)**2 + 20*np.clip(1-t*6, 0, 1)**2]) for k in np.linspace(0, 1, 10)], 1); B.both(out, Patch('board_foot_L', plate(M, 9), 'M_Carbon', tol=.8))
    M = ruled([(604, 866, 100), (662, 868, 100)], [(640, 878, 365), (684, 880, 365)], 8); B.both(out, Patch('board_fin_L', plate(M.transpose(1, 0, 2), 7), 'M_Carbon', lod=1))
    B.both(out, Patch('board_brace_L', sweep(resample(A([(747, 850, 330), (747, 803, 322), (809, 236, 330)]), 12), superellipse(8, 26, 2.2, 14), up=(1, 0, 0)), 'M_Carbon', lod=1), Patch('board_brace_low_L', sweep(resample(A([(980, 836, 150), (1100, 320, 130)]), 8), superellipse(7, 30, 2.2, 14), up=(1, 0, 0)), 'M_Carbon', lod=1))
    for j in range(5):
        yy = 330 + j*62; M = np.stack([crom([(1062 - j*4, yy+22, z), (1130, yy+4, z), (1225, yy-6, z)], 12) for z in np.linspace(70, 190-j*10, 5)], 1); B.both(out, Patch(f'le_vane{j}_L', plate(M, 6), 'M_Carbon', lod=0))
    return low(out)


# ================================================================ front wing: own footplate, mechanism pods, second small dive plane
EP_EDGE = [(-988, 650, 158), (-984, 645, 198), (-980, 632, 220), (-973, 620, 249), (-962, 611, 274), (-950, 606, 293), (-935, 602, 312), (-917, 600, 328), (-901, 600, 341), (-843, 603, 367), (-810, 606, 376), (-765, 611, 382), (-708, 618, 384), (-651, 626, 385), (-593, 635, 385), (-534, 646, 384), (-491, 656, 382)]     # front and top edge, Las Vegas side photo with Las Vegas and Mexico front photos


def foot_grid():
    """Footplate mid surface, race heights: gutter beside the plate, tunnel, lip outside."""
    le = [[640, -1040], [656, -1032], [775, -993], [867, -961], [901, -905]]; te = [[640, -418], [760, -398], [860, -392], [901, -408]]; Y = np.concatenate([np.linspace(648, 850, 16), np.linspace(860, 901, 8)]); t = np.linspace(0, 1, 34); rows = []
    zf = prof([[640, 156], [656, 150], [690, 141], [732, 136], [777, 161], [808, 187], [842, 199], [870, 187], [889, 160], [901, 121]], Y); zr = prof([[640, 119], [733, 111], [800, 136], [845, 156], [880, 143], [901, 108]], Y)
    for y, a, b in zip(Y, zf, zr): x0, x1 = prof(le, [y])[0], prof(te, [y])[0]; q = t*t*(3-2*t); rows.append(np.column_stack([x0 + (x1-x0)*t, np.full(34, y), a + (b-a)*q**.8 - 6*np.sin(np.pi*t)]))
    return np.stack(rows, 1)


def foot_z(M, x, y):
    i = int(np.argmin(np.abs(M[0, :, 1] - y))); return np.interp(x, M[:, i, 0], M[:, i, 2])


def audi_front_wing(spec):
    """Library elements plus our own endplate, footplate, dive blade, slot brackets, adjusters and swan-neck pylons. New parts are in race heights."""
    drop = ('fw_footplate', 'fw_endplate', 'fw_diveplane', 'fw_pylon'); lib = [p for p in R.front_wing(spec) if not p.name.startswith(drop)]; out = []; F = foot_grid(); L_ = 'livery'
    # endplate: near-vertical curved front edge, middle leaning inboard, straight foot (side, three-quarter, top and Las Vegas photos)
    E = crom(EP_EDGE, 60); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]); s = d/d[-1]; bx = -996 + 577*s
    B0 = np.column_stack([bx, np.interp(bx, [-996, -600, -419], [660, 656, 652]), foot_z(F, bx, 656) - 3]); t = np.linspace(0, 1, 18)
    M = np.stack([B0 + (E-B0)*k + np.outer(16*np.sin(np.pi*k)*k*s**8, [1, 0, 0]) + np.outer(np.sin(np.pi*k)*np.interp(bx, [-996, -830, -600, -419], [12, 14, -18, -22]), [0, 1, 0]) for k in t], 1); G = M
    B.both(out, Patch('fw_endplate_L', plate(M, 9*np.clip(np.sqrt(np.clip(s*30, .2, 1)), 0, 1)[:, None]*np.ones((1, 18))), 'M_Livery', part='fw_endplate_L', tol=.45))
    f = G.reshape(-1, 3)
    def yp(x, z): return np.array([f[int(np.argmin((f[:, 0]-a)**2 + (f[:, 2]-b)**2)), 1] for a, b in zip(np.ravel(x), np.ravel(z))]).reshape(np.shape(x))
    for p in lib:                                                              # main plane: blunt nose, 26 mm high, its front face black (four race photos)
        if p.name == 'fw0' and np.shape(p.P)[1] == 52:
            P = np.array(p.P, float); LE = P[:, 25].copy()
            for i in range(1, 14):
                a, b = P[:, 25-i].copy(), P[:, 25+i].copy(); c, h = (a+b)/2, (b-a)/2; q = np.linalg.norm(c - LE, axis=1); r = np.linalg.norm(h, axis=1); w = 13*np.sqrt(1 - (1 - np.minimum(q, 15)/15)**2); k = np.maximum(1, w/np.maximum(r, 1e-6))[:, None]; P[:, 25-i], P[:, 25+i] = c - h*k, c + h*k
            p.P = P
    for p in lib:                                                              # the elements end on the leaning plate, not at one y
        if p.name[:3] in ('fw0', 'fw1', 'fw2'):
            P = np.array(p.P, float); y = np.abs(P[..., 1]); w = np.clip((y-560)/95, 0, 1); w = w*w*(3-2*w); m = w > 0
            if m.any(): Yt = y[m]*0 + 655; q = yp(P[..., 0][m], P[..., 2][m]); Yt = np.where((p.name[:3] == 'fw0') & (P[..., 0][m] < -990), 655, q - 1); y[m] += (Yt - 655)*w[m]; P[..., 1] = np.sign(P[..., 1])*y; p.P = P
    # footplate: bare woven carbon with fore-and-aft slats
    th = 13*np.clip(np.sqrt(np.clip(np.linspace(0, 1, 34)*16, .3, 1)), 0, 1)[:, None]*np.ones((1, F.shape[1])); B.both(out, Patch('fw_footplate_L', plate(F, th), 'M_Carbon', chart=32., part='fw_footplate_L', tol=.6))
    for j, y in enumerate(np.arange(694, 893, 18.)):
        a, b = float(np.interp(y, [690, 780, 867, 895], [-1006, -978, -946, -905])), -590 + 24*np.sin(j*2.1); X = np.linspace(a, b, 20); yy = y + 20*np.linspace(0, 1, 20)*(y < 850); C = np.column_stack([X, yy, [foot_z(F, x, v) + 5.6 for x, v in zip(X, yy)]]); h = .8 + 8.2*np.sqrt(np.clip(np.sin(np.linspace(0, np.pi, 20)), 0, 1))
        B.both(out, Patch(f'fw_slat{j}_L', sweep(C, [(-1.6, 0), (-1.2, 1), (1.2, 1), (1.6, 0)], up=(0, 0, 1), scale=np.column_stack([np.ones(20), h])), 'M_Caliper', lod=0, tol=.35))
    X = np.linspace(-742, -400, 18); q = np.linspace(0, 1, 18); zt = np.interp(X, [-742, -715, -625, -430, -400], [188, 204, 208, 212, 200]); M = np.stack([np.column_stack([X, 852 - 10*q, (1-k)*(foot_z(F, X, 850)-3) + k*zt]) for k in np.linspace(0, 1, 6)], 1); B.both(out, Patch('fw_foot_fin_L', plate(M, 5), 'M_Carbon', chart=32., lod=1))
    # dive blade as raced in Las Vegas: 166 mm wide at the root and 100 mm at the tip (overhead photo), small tab near the end
    a = crom([(-841, 602, 347), (-824, 700, 354), (-801, 800, 362), (-786, 868, 369), (-776, 894, 373)], 20); b = crom([(-672, 622, 371), (-672, 700, 374), (-675, 800, 379), (-680, 868, 384), (-684, 894, 386)], 20)
    M = ruled(a, b, 12).transpose(1, 0, 2); k = np.linspace(0, 1, 12)[:, None]; M[..., 2] -= 7*np.sin(np.pi*k); B.both(out, Patch('fw_diveplane_L', plate(M, 7*np.clip(np.sqrt(np.clip(np.minimum(k*8, (1.05-k)*5), .1, 1)), 0, 1)*np.ones((1, 20))), 'M_Carbon', chart=32., part='fw_diveplane_L', tol=.5, lod=1))
    B.both(out, Patch('fw_dive_tab_L', plate(ruled([(-752, 862, 374), (-690, 862, 383)], [(-746, 862, 386), (-690, 862, 396)], 3), 3), 'M_CarbonMatte', lod=0))
    M = ruled([(-548, 655, 316), (-484, 660, 316)], [(-540, 700, 318), (-492, 700, 318)], 4); B.both(out, Patch('fw_plate_fin_L', plate(M, 5), 'M_CarbonMatte', lod=0))
    # slot brackets: bent metal rods from flap 1 over the slot onto flap 2; tab under flap 1; chordwise fence near the end of flap 2
    E1, E2 = A(spec['front_wing']['elements'][1]), A(spec['front_wing']['elements'][2])
    def top(E, y, k):                                                          # point on the upper surface of a flap at share k of the chord
        q = pchip(E[:, 0], E[:, 1:], [y])[0]; c = q[2]; an = np.radians(q[3]); u = k*c; v = (-4*q[5]*k*(1-k) + q[4]*.5*np.sqrt(max(np.sin(np.pi*k**.6), 0)))*c; return np.array([q[0] + u*np.cos(an) - v*np.sin(an), y, q[1] + u*np.sin(an) + v*np.cos(an)])
    for y in (233, 403, 560):
        p0, p1 = top(E1, y, .72), top(E2, y, .17); z = max(p0[2], p1[2]); C = crom([p0 - [0, 0, 3], p0 + [-3, 0, 14], p0*[.7, 1, .0] + p1*[.3, 0, 0] + [0, 0, z + 5], p1*[.75, 1, 0] + p0*[.25, 0, 0] + [0, 0, z + 9], p1 + [6, 0, 7], p1 + [20, 0, 2]], 16)
        B.both(out, Patch(f'fw_hook{y}_L', tube(C, 3.4, 10), 'M_Metal', 'fw_flap_L', lod=0))
    K = np.linspace(.05, .97, 12); M = np.stack([np.array([top(E2, 592 - 10*k, k) + [0, 0, h] for k in K]) for h in (-3, 5, 13)], 1); M[..., 1] = np.minimum(M[..., 1], yp(M[..., 0], M[..., 2]) - 12); B.both(out, Patch('fw_fence_L', plate(M, 3.4), 'M_Metal', 'fw_flap_L', lod=1))
    q = top(E1, 575, .06); B.both(out, Patch('fw_slot_tab_L', plate(ruled([q + [-26, 0, -30], q + [14, 0, -26]], [q + [-16, 0, 4], q + [10, 0, 6]], 4), 3.4), 'M_Metal', lod=0))
    X = np.linspace(-950, -734, 14); zl = np.interp(X, [-950, -838, -734], [174, 207, 247]); zu = np.interp(X, [-950, -930, -838, -734], [184, 200, 236, 268]); B.both(out, Patch('fw_flap_cap_L', plate(np.stack([np.column_stack([X, np.full(14, 129.), zl + (zu-zl)*k]) for k in (0, .5, 1)], 1), 3), 'M_Carbon', 'fw_flap_L', lod=1))
    B.both(out, Patch('fw_cap_bolt_L', plate(np.stack([np.column_stack([np.linspace(-956, -930, 4), np.full(4, 134.), np.full(4, h)]) for h in (172., 180., 188.)], 1), 12), 'M_Metal', 'fw_flap_L', lod=0))
    B.both(out, Patch('fw_link_L', tube([(-912, 358, 268), (-880, 360, 262), (-846, 364, 246), (-826, 366, 226)], 6.5, 10), 'M_Exhaust', lod=0), Patch('fw_link_arm_L', tube([(-852, 340, 248), (-850, 364, 250), (-852, 392, 246)], 5, 8), 'M_Exhaust', lod=0))
    # flap adjusters: slim upright carbon fins on the main plane, taller than on the studio car, yellow-green ring at the top
    M = ruled(crom([(-1098, 357, 168), (-1080, 357, 206), (-1026, 357, 256), (-972, 357, 290), (-934, 358, 296)], 14), crom([(-862, 358, 156), (-852, 358, 206), (-862, 358, 250), (-884, 358, 280), (-906, 358, 291)], 14), 16).transpose(1, 0, 2); t = np.linspace(0, 1, 16)[:, None]
    B.both(out, Patch('fw_pod_L', plate(M, 38*np.clip(np.sqrt(np.clip(t*3, .05, 1)), 0, 1)*np.clip((1.06-t)*2.4, .2, 1)*np.ones((1, 14))), 'M_CarbonMatte', lod=1, tol=.6), Patch('fw_pod_ring_L', revolve([(-3, 7), (-3, 13), (3, 13), (3, 7), (-3, 7)], 21, axis='x') + [-972, 357, 284], 'M_AccentRed', lod=0, cu=True))
    # swan-neck pylons: out of the nose side, over and down to the main plane; silver in the races
    k = np.linspace(0, 1, 12); xf = np.interp(k, [0, .25, .55, .8, 1], [-1160, -1163, -1170, -1186, -1200]); xr = np.interp(k, [0, .5, 1], [-985, -972, -950]); y = np.interp(k, [0, .3, .6, .82, 1], [128, 128, 125, 114, 96]); zb, zt = 158, 246; X = np.linspace(0, 1, 18)
    M = np.stack([np.column_stack([xf[i] + (xr[i]-xf[i])*X, np.full(18, y[i]), np.full(18, zb + (zt-zb)*k[i]) + 26*X*k[i]]) for i in range(12)], 1); th = 19*np.sqrt(np.clip(np.sin(np.linspace(.08, np.pi*.97, 18)), .05, 1))[:, None]*np.interp(k, [0, .15, .7, 1], [1.5, 1, 1, 1.5])[None]
    B.both(out, Patch('fw_pylon_L', plate(M, th), 'M_Livery', part='fw_pylon_L', tol=.5, lod=1))
    return lib + out


def audi_rear_wing(spec):
    lib = R.rear_wing(spec); out = []; z = lambda q: A(q) + [ax, 0, 0]
    out.append(Patch('rw_act_strut', sweep(crom([z((262, 0, 880)), z((268, 0, 950)), z((282, 0, 1012))], 10), superellipse(9, 34, 2.1, 16), up=(1, 0, 0)), 'M_CarbonMatte', lod=1)); out.append(Patch('rw_act_link', sweep(crom([z((400, 0, 1018)), z((478, 0, 994)), z((520, 0, 932))], 10), superellipse(7, 17, 2.1, 14), up=(1, 0, 0)), 'M_CarbonMatte', lod=1))
    out.append(Patch('rw_tab', plate(ruled([z((620, y, 974)) for y in np.linspace(-88, 88, 9)], [z((626, y, 988)) for y in np.linspace(-88, 88, 9)], 3), 4), 'M_Carbon', 'rw_flap', lod=1))
    for y in (-270, 270): out.append(Patch(f'rw_hinge{y}', plate(ruled([z((392, y, 866)), z((392, y, 912))], [z((500, y, 880)), z((500, y, 926))], 4), 8), 'M_Carbon', lod=0))
    return lib + low(out)


# ================================================================ halo fairing, mirrors with painted stays, name plates on the front arms, pitot mast
def audi_mirrors(spec):
    """Mirrors as raced, in race heights. Plan outline, heights, stay and foot come from four race photos solved together (Las Vegas x2, Mexico, Austin; 3 mm rms)."""
    lib = [p for p in R.mirrors(spec) if not p.name.startswith(('mirror_stalk', 'mirror_body', 'mirror_glass', 'side_light'))]; out = []; ZB, ZT = 704., 753.
    # housing: deep at the inner end, front face swept back to a thin outer end
    YF = [481, 484, 490, 503, 528, 553, 578, 603, 628, 650, 668, 675, 677.5]; XF = [1004, 992, 984, 977, 987, 1004, 1030, 1060, 1083, 1100, 1113, 1120, 1128]; Y = np.concatenate([[481, 482, 484, 487, 491, 496], np.linspace(503, 655, 20), [663, 669, 673, 676, 677.5]]); rows = []
    for y in Y:
        xf = float(pchip(np.array(YF, float), np.array(XF, float)[:, None], [y])[0, 0]); xr = 1061 + (y-481)*.408; e = min(1, .72 + .28*np.sqrt(np.clip((y-481)/12, 0, 1)), .72 + .28*np.sqrt(np.clip((677.5-y)/9, 0, 1))); h = (ZT-ZB)/2*e; c = (ZT+ZB)/2; xf = min(xf, xr-12); r = min(13, (xr-xf)*.45)
        q = rounded([(xr, h), (xf + 5, h), (xf, 0), (xf + 4, -h), (xr, -h)], [2.5, r, 60, r*.7, 2.5], 7, closed=True); q = np.vstack([q, q[:1]]); q = resample(q, 49); rows.append(np.column_stack([q[:, 0], np.full(49, y), c + q[:, 1]]))
    G = np.stack(rows); a, b = G[:1].mean(1, keepdims=True), G[-1:].mean(1, keepdims=True); B.both(out, Patch('mirror_body_L', np.concatenate([np.repeat(a, 49, 1), G, np.repeat(b, 49, 1)]), 'M_Livery', part='mirror_L', tol=.45))
    yy = np.linspace(664, 487, 9); q = np.stack([np.column_stack([1061 + (yy-481)*.408 + 1.4, yy, np.full(9, z)]) for z in (ZB+4.5, ZT-4.5)]); B.both(out, Patch('mirror_glass_L', q, 'M_Mirror', 'mirror_L', R.uv_quad(q, flip=False), lod=0, out=(600, 575, 728), tol=.3))
    B.both(out, Patch('side_light_L', rbox((8, 3, 17), 1) + [1134, 678, 728.5], 'M_SideLight', lod=0))
    # painted blade from the cockpit side to the inner end of the housing, and the thin lip that carries on under its outer half
    C_ = crom([(1016, 191, 699), (1010, 231, 699), (1000, 291, 699), (988, 350, 699), (986, 391, 700), (990, 431, 700.5), (1006, 470, 701), (1034, 512, 701), (1050, 540, 701)], 40); k = np.linspace(0, 1, 40)
    B.both(out, Patch('mirror_blade_L', cap(sweep(C_, superellipse(1, 1, 2, 22), up=(0, 0, 1), scale=np.column_stack([np.interp(k, [0, .025, .075, .19, .42, .56, .7, .85, 1], [3, 17, 27, 36, 41, 40, 38, 34, 20]), np.interp(k, [0, .05, .5, 1], [1.6, 4.2, 4.6, 3])]))), 'M_Livery', part='mirror_blade_L', tol=.45, lod=1))
    y = np.linspace(520, 684, 34); pc = lambda a, b: pchip(np.array(a, float), np.array(b, float)[:, None], y)[:, 0]; xa = pc([520, 540, 560, 589, 631, 662, 677, 684], [1094, 1060, 1034, 1014, 1007, 1018, 1037, 1064]); xb = pc([520, 600, 662, 677, 684], [1106, 1114, 1116, 1098, 1070]); B.both(out, Patch('mirror_lip_L', plate(np.stack([np.column_stack([xa + (xb-xa)*t, y, np.full(34, 699.5 + 1.5*np.sin(np.pi*t))]) for t in np.linspace(0, 1, 6)]), 3.4), 'M_Livery', part='mirror_blade_L', lod=1, tol=.2))
    C_ = crom([(1033, 226, 618), (1033, 226, 660), (1030, 227, 697)], 8); B.both(out, Patch('mirror_post_L', sweep(C_, superellipse(17, 9, 4, 20), up=(0, 1, 0), scale=np.linspace(1.12, .9, 8)), 'M_Livery', part='mirror_post_L', tol=.6, lod=1))
    # stay: straight down from the inner third of the housing, a tight bend, then a flat swept foot on the shoulder of the pod
    C_ = crom([(1086, 533, 708), (1100, 532, 676), (1119, 531, 645), (1140, 531, 612), (1154, 529, 594), (1170, 520, 586), (1190, 508, 585)], 26); B.both(out, Patch('mirror_stay_L', sweep(C_, superellipse(8, 4.2, 2.3, 18), up=(1, 0, 0), scale=np.column_stack([np.interp(np.linspace(0, 1, 26), [0, .5, .75, 1], [1, 1.05, 1.5, 2]), np.interp(np.linspace(0, 1, 26), [0, .6, 1], [1, 1.05, 1.1])])), 'M_Livery', part='mirror_stay_L', tol=.4, lod=1))
    ro = crom([(1192, 440, 566), (1240, 455, 570), (1285, 470, 578), (1330, 512, 582), (1345, 530, 583)], 16); ou = crom([(1163, 527, 586), (1200, 536, 586), (1250, 539, 588), (1300, 539, 590), (1346, 531, 584)], 16); t = np.linspace(0, 1, 9)[None, :, None]; M = ro[:, None]*(1-t) + ou[:, None]*t; M[..., 0] += 20*np.sin(np.pi*t[..., 0])*(1-np.linspace(0, 1, 16)[:, None])**2; M[..., 2] += 3*np.sin(np.pi*t[..., 0])
    B.both(out, Patch('mirror_foot_L', plate(M, 7), 'M_Livery', part='mirror_stay_L', tol=.4, lod=1)); return lib + out


def audi_details(spec):
    lib = R.details(spec); out = []; C = crom([(-6, 0, 622), (-60, 0, 700), (-120, 0, 794), (-164, 0, 860)], 16); out.append(Patch('pitot_mast', sweep(C, superellipse(3.4, 26, 2, 16), up=(1, 0, 0), scale=np.column_stack([np.linspace(1.3, .8, 16), np.linspace(1.6, .7, 16)])), 'M_Livery', part='pitot', lod=1, tol=.7))
    out.append(Patch('pitot_tube', tube([(-262, 0, 850), (-200, 0, 858), (-150, 0, 862)], 3.6, 10), 'M_Metal', lod=0)); out.append(Patch('nose_slot', plate(np.stack([np.column_stack([np.full(12, -1229.5 + 1.6*j), np.linspace(-22, 22, 12), np.full(12, 269.7 + 7*j)]) for j in range(3)]), 4), 'M_Duct', lod=0))
    lib = [p for p in lib if not p.name.startswith(('tcam', 'nose_cam', 'cam360'))]; T = lambda *a, **k: lib.append(Patch(*a, node='tcam_housing', **k))
    # camera bar (race photos from four sides): 266 x 104 x 35 mm, tail in the middle, coloured wrap 164 mm wide, coloured labels on black ends
    def sec(y): k = np.clip((78-abs(y))/45, 0, 1); q = resample(rounded([(1884, 1077), (1976, 1077), (1988+50*k, 1080+21*k), (1988+50*k, 1112), (1884, 1112)], [12, 8, 5, 5, 12], 5, closed=True), 53); q[-1] = q[0]; return np.column_stack([q[:, 0], np.full(53, y), q[:, 1]])
    for n, a, b, m in (('tcam', -82, 82, 'M_TCam'), ('tcam_end_L', 82, 133, 'M_Rim'), ('tcam_end_R', -133, -82, 'M_Rim')): T(n, np.stack([sec(y) for y in np.linspace(a, b, 15 if a == -82 else 4)]), m, out=[1930, (a+b)/2, 1094], tol=.25)
    for g in (1, -1): q = sec(133*g); m = q.mean(0); T(f'tcam_face{g}', np.stack([q, np.repeat(m[None], 53, 0)]), 'M_Rim', out=[1930, 0, 1094], tol=.5); q = m + (q-m)*.86 + [0, 1.4*g, 0]; T(f'tcam_label{g}', np.stack([q, np.repeat(m[None] + [0, 1.4*g, 0], 53, 0)]), 'M_TCam', out=[1930, 0, 1094], tol=.5, lod=1)
    T('tcam_window', rbox((3, 23, 13), 1.4) + [1883.8, 109, 1083], 'M_Lens', lod=0)
    for j, (x, y, h) in enumerate(((1912, 42, 37), (1912, -42, 37), (1996, 0, 27))):
        T(f'tcam_fin{j}', cap(np.stack([np.column_stack([(Q := rbox2(a, b, r, 4)) + [x + dx, y], np.full(len(Q), 1111. + z)]) for a, b, r, dx, z in ((29, 18, 6, 0, 0), (24, 15, 6, 0, h*.35), (19, 12, 5, 1, h*.8), (15, 10, 4.5, 1, h*.95), (9, 6, 3, 1, h))])), 'M_Rim', lod=1, tol=.4); T(f'tcam_pad{j}', rbox((48, 32, 4), 1.2) + [x, y, 1113], 'M_Rim', lod=0)
    G = []
    for z, x0, x1 in ((1016, 1880, 2024), (1034, 1883, 2026), (1055, 1887, 2029), (1079, 1892, 2034)): h = crom([(x0, 0), (x0+3, 9), (x0+14, 16.5), (x0+34, 18.5), (x0+80, 12.5), (x1-3, 2.2), (x1, 0)], 24); h = np.vstack([h, (h[:-1]*[1, -1])[::-1]]); G.append(np.column_stack([h, np.full(len(h), z)]))
    T('tcam_post', np.stack(G), 'M_Rim', out=[1940, 0, 1050], tol=.5); T('tcam_flange', rbox((122, 78, 16), 7, 4) + [1927, 0, 1017.5], 'M_Rim', tol=.5, lod=1)
    for x, y in ((1874, 26), (1874, -26), (1900, 33), (1900, -33), (1950, 33), (1950, -33)): T(f'tcam_bolt{x}{y}', revolve([(0, 4), (2.2, 4), (3, 2.6), (3, 0)], 11)[..., [1, 2, 0]] + [x, y, 1025], 'M_Metal', lod=0)
    # nose pods: plain carbon profiles, 148 mm chord, front edge 20 mm lower, on a narrower neck (Las Vegas and Mexico photos)
    cs, sn = np.cos(np.radians(7.8)), np.sin(np.radians(7.8)); q = superellipse(74, 15.5, 2.2, 44); G = [np.column_stack([-258 + k*(q[:, 0]*cs - q[:, 1]*sn), np.full(45, y), 480 + k*(q[:, 0]*sn + q[:, 1]*cs)]) for y, k in ((140, .68), (166, .68), (166.5, .93), (169, 1), (260, 1), (262.4, .985), (263, .95))]
    B.both(lib, Patch('nose_pod_L', np.concatenate([np.stack(G), np.repeat(G[-1].mean(0)[None, None], 45, 1)]), 'M_CarbonMatte', chart=32., tol=.5, lod=1))
    # hatch on the nose: silver plate with one small lens
    ct = float(prof(spec['chassis']['top'], [470])[0]); lib.append(Patch('cam360', revolve([(-4, 15), (2, 15), (5, 12), (9, 7), (10, 0)], 21)[..., [1, 2, 0]] + [470, 0, ct], 'M_Lens', lod=0))
    for p in lib:
        if p.name == 'rain_light': p.P = p.P*[1, 1, 1.2] + [7, 0, -356*.2]
        if p.name == 'rear_cam': p.P = p.P + [7, 0, 0]
    return lib + low(out)


def audi_suspension(spec):
    """The leading leg of the upper front arm carries the white 'Extreme networks' lettering, so it belongs to the livery."""
    out = R.suspension(spec)
    for p in out:
        if p.name.startswith('susp_front_upper0_'):
            a = spec['suspension']['front']['arms']['upper']; Q = np.array(p.P, float); m = Q.mean(1, keepdims=True)[..., 0]; Q[..., 0] = m + (Q[..., 0]-m)*a['lead']/a['chord']; p.P = Q; p._N = None
        if p.name.startswith('susp_front_upper0_'): p.mat, p.chart, p.part = 'M_Livery', 'livery', 'arm_name_' + p.name[-1]
    return out


def audi_wheel(spec, axle='front', side='L'):
    """Audi rims: ten flared spokes in front, eight slim twin-rail spokes at the rear, a deep annular carbon cover, nut teeth red on the left and yellow-green on the right (Las Vegas photos)."""
    w = spec['wheels'][axle]; hw = w['rim_w']/2; nd = 'wheel'; a0 = hw-30; front = axle == 'front'; ri = 153 if front else 164
    out = [p for p in R.wheel(spec, axle, side) if not (p.name.startswith(('spoke', 'cover', 'axle_end', 'nut')))]; rim = lambda p, name, mat, **q: out.append(Patch(name, revolve(p, q.pop('n', 73)), mat, nd, q.pop('chart', 'unit'), cu=True, **q))
    rim(crom([(a0+4, 233), (a0-4, 226), (a0-13, 212), (a0-15, 198), (a0-8, 186), (a0+2, ri+24), (a0+7, ri+15), (a0+4, ri+6), (a0-6, ri), (a0-20, ri+1)], 30), 'cover', 'M_Livery', chart='livery', part='cover', tol=.5)
    if front:
        for j in range(10):                                                    # pairs lean towards each other at the rim
            b = 360*j/10 + (4 if j % 2 else -4); C = crom([(0, hw-88, 50), (0, hw-80, 96), (0, hw-68, 140), (0, hw-56, 206)], 10); W = np.interp(np.linspace(0, 1, 10), [0, .3, .6, 1], [15, 7.5, 7.5, 15])
            out.append(Patch(f'spoke{j}', sweep(C, superellipse(1, 11, 3, 14), scale=np.column_stack([W, np.ones(10)]), up=(0, 1, 0)), 'M_Rim', nd, lod=0, tol=.9).xf(rot('y', b)))
    else:
        for j in range(8):
            C = crom([(0, hw-92, 48), (0, hw-84, 100), (0, hw-74, 150), (0, hw-62, 206)], 8)
            for s in (-1, 1): out.append(Patch(f'spoke{j}{s}', sweep(C + [s*9.5, 0, 0], superellipse(3, 12, 3, 10), scale=np.column_stack([np.interp(np.linspace(0, 1, 8), [0, .2, 1], [2, 1, 1.2]), np.ones(8)]), up=(0, 1, 0)), 'M_Rim', nd, lod=0, tol=.9).xf(rot('y', 45*j)))
            out.append(Patch(f'spoke_web{j}', sweep(C - [0, 7, 0], superellipse(9, 6, 3, 10), up=(0, 1, 0)), 'M_RimDark', nd, lod=0, tol=1.).xf(rot('y', 45*j)))
    if not front: rim(crom([(hw-103, 40), (hw-101, 70), (hw-95, 110), (hw-86, 150), (hw-74, 195), (hw-70, 215)], 12), 'dish', 'M_RimDark', tol=.6, lod=1)   # plain dark dish behind the spokes, as in the photos
    P = revolve(rounded([(hw-70, 49), (hw-40, 47), (hw-33, 42), (hw-31, 30), (hw-36, 24)], [0, 3, 4, 2, 0], 3), 73); r = 1 - .05*(np.arange(73) % 6 < 3)[:, None]; P[..., 0] *= r; P[..., 2] *= r; out.append(Patch('nut', P, 'M_Nut_'+side, nd, cu=True, tol=.6, lod=1))
    rim(crom([(hw-42, 27), (hw-30, 25), (hw-18, 17), (hw-10, 8), (hw-8, 0)], 12), 'axle_end', 'M_Rim', n=33, lod=1)
    return out


# halo strut in the side plane, read from the studio side view: pairs of points on the front and on the rear edge, half width (studio top view, T-cam)
STRUT = A([(730, 682, 936, 672, 40), (737, 689, 927, 690, 35), (750, 699, 920, 703, 28), (767, 712, 912, 719, 22), (787, 727, 906, 737, 19), (815, 750, 905, 755, 16.5), (843, 773, 920, 772, 14), (873, 797, 947, 788, 12.5), (903, 821, 977, 802, 15.5), (929, 840, 998, 815, 22),
     (955, 855, 1022, 824, 34), (983, 871, 1048, 832, 58), (1015, 887, 1074, 837, 86), (1050, 896, 1104, 841, 128), (1074, 898, 1132, 845, 186)])
# rear legs: top and lower edge in the side view (the fairing starts with a small step at x 1360)
LEG_T = [(1180, 876), (1229, 866), (1286, 854), (1344, 843), (1360, 839), (1382, 843), (1401, 841), (1430, 835), (1487, 823), (1545, 812), (1602, 801), (1652, 789), (1700, 770), (1740, 748), (1775, 725), (1800, 707), (1830, 688), (1900, 650)]
LEG_B = [(1180, 824), (1216, 820), (1252, 814), (1287, 807), (1323, 800), (1359, 792), (1395, 784), (1431, 776), (1467, 768), (1510, 756), (1600, 734), (1700, 706), (1800, 660), (1900, 610)]


def audi_halo(spec):
    """Shared ring with the Audi fairing: black rear and lower inner face, a strut that stands on a long flared base and opens into the Y-shaped web with
    the R, and rear legs whose outer upper edge turns sharp behind x 1360 and which run down into a flared foot."""
    out = []; h = spec['halo']; o = A([spec['xc'], 0, 0])
    for p in R.halo(spec):
        if p.name == 'halo_strut':
            t = np.linspace(0, len(STRUT)-1, 60); K = np.column_stack([pchip(np.arange(len(STRUT)), STRUT[:, i], t) for i in range(5)]); q = superellipse(1, 1, 2.2, 56); F, B_ = K[:, [0, 1]], K[:, [2, 3]]
            c = (F+B_)/2; d = (F-B_)/2; G = np.stack([np.column_stack([ci[0]+di[0]*q[:, 1], w*q[:, 0], ci[1]+di[1]*q[:, 1]]) for ci, di, w in zip(c, d, K[:, 4])])
            out.append(Patch('halo_strut', G, 'M_Livery', 'halo', part='halo', tol=.45))
            # the fairing is open at the back: the black structure shows as a narrow spine; a small black sensor hangs under the ring (onboard footage)
            i = np.arange(6, 47); th = np.linspace(-1, 1, 9); hw_ = np.minimum(6.5, .55*K[i, 4]); e_ = np.stack([np.column_stack([B_[j, 0] + 1.6 - 3.2*th**2 + (F[j, 0]-B_[j, 0])*.5*(1-(1-np.clip(np.abs(th)*h_/K[j, 4], 0, 1)**2.2)**(1/2.2)), h_*th, np.full(9, B_[j, 1]) + (F[j, 1]-B_[j, 1])*.5*(1-(1-np.clip(np.abs(th)*h_/K[j, 4], 0, 1)**2.2)**(1/2.2))]) for j, h_ in zip(i, hw_)])
            out.append(Patch('halo_spine', plate(e_, 3), 'M_CarbonMatte', 'halo', lod=0)); out.append(Patch('halo_sensor', rbox((24, 18, 16), 3, 3) + A([1172, 7, 829]), 'M_CarbonMatte', 'halo', lod=0)); continue
        if p.name.startswith('halo_foot'): continue
        if p.name != 'halo_ring': out.append(p); continue
        P_ = A(p.P); c = P_[:, :-1].mean(1, keepdims=True); q = (P_[..., 0]-c[..., 0])/70; low_ = np.clip((c[..., 2]-P_[..., 2])/22, 0, 1); P_[..., 2] -= 17*ss(q*1.25)*ss(low_)*np.exp(-(P_[..., 1]/175)**4)
        # legs: heights from the side view, then the squarer section
        xm = c[:, 0, 0]; k = ss((xm-1175)/75)[:, None]; lo, hi = P_[..., 2].min(1, keepdims=True), P_[..., 2].max(1, keepdims=True); f = (P_[..., 2]-lo)/(hi-lo); xc_ = np.clip(xm, 1180, 1900); zt, zb = prof(LEG_T, xc_)[:, None], prof(LEG_B, xc_)[:, None]; P_[..., 2] += k*(zb + f*(zt-zb) - P_[..., 2])
        sg = np.sign(c[..., 1]); yc = (P_[..., 1].min(1, keepdims=True)+P_[..., 1].max(1, keepdims=True))/2; hw = (P_[..., 1].max(1, keepdims=True)-P_[..., 1].min(1, keepdims=True))/2 + 1e-6; hh = (P_[..., 2].max(1, keepdims=True)-P_[..., 2].min(1, keepdims=True))/2; zc = P_[..., 2].min(1, keepdims=True)+hh
        a_, b_ = (P_[..., 1]-yc)/hw*np.where(sg == 0, 1, sg), (P_[..., 2]-zc)/hh; r = np.hypot(a_, b_)+1e-9; th = np.arctan2(b_, a_); n_ = 2 + 3.6*np.clip(np.cos(th-np.pi/4), 0, 1)**3; rn = (np.abs(np.cos(th))**n_ + np.abs(np.sin(th))**n_)**(-1/n_); kk = ss((xm-1352)/34)[:, None]
        g_ = 1 + kk*(np.maximum(rn/r, 1) - 1); P_[..., 1] = yc + (P_[..., 1]-yc)*g_; P_[..., 2] = zc + (P_[..., 2]-zc)*g_; p.P = P_; p._N = None
        N = grid_normals(p.P, cv=True); N *= np.sign((N*(p.P - p.P[:, :-1].mean(1, keepdims=True))).sum()) 
        # the black starts lower at the front of the ring than on the legs (column of the section, read along the edge in the T-camera picture)
        e = np.interp(xm, [1099, 1168, 1205, 1235, 1260, 1300, 1330, 1375, 1430, 1470, 1526, 1560, 1640, 1690, 1745, 1900], [2.6, 2.6, 2.25, 1.9, 1.4, .8, 0, -.8, -.9, -2.2, -2.4, -1.4, 0, 1.5, 9.6, 9.6]); W2 = lambda G: np.concatenate([G[:, :-1], G], 1)
        def cut(G, a, b, n): G = W2(G); u = a + (b-a)*np.linspace(0, 1, n)[None]; i = np.clip(np.floor(u).astype(int), 0, G.shape[1]-2); f_ = (u-i)[..., None]; r_ = np.arange(len(G))[:, None]; return G[r_, i]*(1-f_) + G[r_, i+1]*f_
        lo_, hi_ = np.full((len(xm), 1), 21.), 11 + e[:, None]
        out += [Patch('halo_ring', cut(p.P, lo_, hi_+28, 21), 'M_Livery', 'halo', part='halo', tol=.6, N=cut(N, lo_, hi_+28, 21)), Patch('halo_ring_in', cut(p.P, hi_, lo_, 12), 'M_Livery', 'halo', part='halo_in', tol=.6, N=cut(N, hi_, lo_, 12))]
        L = p.P[(xm > 1300) & (c[:, 0, 1] > 0)]; L = L[np.argsort(L[..., 0].mean(1))]; lx = L[..., 0].mean(1); arm = lambda x, g: np.interp(x, lx, g)
    # flared foot: closed sections across the car. The skin leaves the leg at its widest line and runs down to the seam; its front edge is a hollow curve
    n = 16; t = np.linspace(0, 1, n); u = np.linspace(0, 1, 40)**1.2; zs = prof([[1476, 668], [1547, 671], [1647, 674], [1754, 678], [1800, 682]], 1484 + 316*u); rows = []
    fx = lambda z: np.interp(z, [673, 693, 700, 718, 735, 748, 756, 790], [1470, 1485, 1493, 1507, 1515, 1513, 1511, 1511])
    for ui, zb in zip(u, zs):
        x0 = 1511 + (1800-1511)*ui; zh = arm(x0, (L[..., 2].max(1)+L[..., 2].min(1))/2) + 5; z = zh + (zb-zh)*t; x = fx(z)*(1-ui) + 1800*ui; yo, yi = arm(x, L[..., 1].max(1)) - .6, arm(x, L[..., 1].min(1)) + .6; f = np.sqrt(np.clip(1-(1-np.clip(ui/.13, 0, 1))**2, 0, 1)); ym = (yo+yi)/2 + 4
        fl = (1-np.sqrt(np.clip(1-t**2.2, 0, 1)))*np.clip((1800-x)/70, 0, 1)**.6; oy = yo + (323-yo)*fl; iy = yi - 6*t; rows.append(np.vstack([np.column_stack([x, ym+(oy-ym)*f, z]), np.column_stack([x, ym+(iy-ym)*f, z])[::-1]]))
    G = np.stack(rows); B.both(out, Patch('halo_foot_L', G, 'M_Livery', 'halo', part='halo_foot_L', tol=.5, lod=1, out=[1680, 300, 720]))
    return out


# ================================================================ cockpit: the rim dips beside the driver and the pads lie almost flush with it
RIM = [(937, 668), (958, 665), (986, 658), (1014, 651), (1050, 645), (1085, 640), (1121, 637), (1147, 637), (1208, 643), (1273, 652), (1329, 661), (1384, 668), (1449, 674), (1520, 680), (1600, 686), (1700, 692), (1800, 705)]
ss = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1))


def dip(spec, P):
    """How far the skin around the cockpit lies below the library's flat top (mm): full at the rim, fading outboard over the pod and down the side."""
    x, y, z = P[..., 0], abs(P[..., 1]), P[..., 2]; top = prof(spec['chassis']['top'], np.linspace(900, 1850, 96)); xs = np.linspace(900, 1850, 96); d = prof(RIM, xs) - top; d[(xs < 937) | (xs > 1800)] = 0; d = smooth1(np.minimum(d, 0), 1.5)
    return np.interp(x, xs, d, left=0, right=0)*(1 - ss((y-300)/220))*ss((z - np.interp(x, xs, top) + 230)/180)


def audi_post(patches, spec):
    patches = [p for p in patches if p.name not in ('helmet_fin2', 'helmet_fin3')]
    for p in patches:
        if p.name in ('helmet_fin0', 'helmet_fin1'): p.mat, p.chart = 'M_Glass', 'unit'
        if not p.name.startswith(('chassis', 'cockpit_lip', 'cockpit_liner')): continue
        P = A(p.P); d = dip(spec, P); e = 2.
        if p._N is not None:                                                   # move the normals with the skin (inverse transpose of the shift)
            g = np.stack([(dip(spec, P + e*v) - dip(spec, P - e*v))/(2*e) for v in np.eye(3)], -1); N = p._N - g*(p._N[..., 2]/(1+g[..., 2]))[..., None]; p._N = N/np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
        P[..., 2] += d; p.P = P
    return patches


def audi_cockpit(spec):
    out = []; o = A([spec['xc'], 0, 0]); rim = lambda x: prof(RIM, np.clip(x, 937, 1800))
    for p in C.cockpit(spec):
        if p.name in ('headrest', 'windscreen'): continue
        if p.name.startswith(('tub', 'dash', 'cockpit_box', 'box_rib')): p.P = A(p.P); p.P[..., 2] = np.minimum(p.P[..., 2], rim(p.P[..., 0]) - 16); p._N = None
        out.append(p)
    # pads: a flat lower deck level with the rim, a steep step behind the driver's shoulders, a higher rear deck closed behind the helmet
    T = A([  # inner x, y; outer x, y; deck height at the inner edge, at the outer edge
     (985, 128, 988, 144, 654, 658), (1010, 148, 1013, 170, 648, 652), (1050, 166, 1052, 187, 642, 645), (1100, 175, 1102, 206, 637, 640), (1160, 178, 1161, 221, 635, 638), (1220, 178, 1222, 239, 640, 645), (1300, 178, 1302, 258, 649, 657), (1380, 178, 1382, 273, 656, 668),
     (1440, 178, 1441, 277, 662, 674), (1462, 178, 1463, 277, 672, 680), (1480, 178, 1481, 277, 702, 702), (1500, 178, 1501, 277, 722, 718), (1530, 178, 1531, 277, 729, 723), (1620, 174, 1640, 275, 732, 724), (1676, 152, 1712, 265, 739, 728), (1706, 98, 1768, 229, 751, 740), (1717, 46, 1799, 146, 764, 756), (1719, 0, 1812, 0, 768, 762)])
    u = np.arange(len(T)); half = pchip(u, T, np.concatenate([np.linspace(0, 8, 34), np.linspace(8, 13, 40)[1:], np.linspace(13, 17, 26)[1:]])); F = np.vstack([half, half[:-1][::-1]*[1, -1, 1, -1, 1, 1]]); rows = []
    for a, b, c, d, z0, z1 in F:
        w = np.hypot(c-a, d-b); O = A([c-a, d-b])/w; q = resample(rounded([(3, -128), (0, -26), (1.5, 0), (w, z1-z0), (w+1, z1-z0-46)], [0, 40, 13, 9, 0], 7), 46); rows.append(np.column_stack([a + O[0]*q[:, 0], b + O[1]*q[:, 0], z0 + q[:, 1]]))
    P = np.stack(rows); N = grid_normals(P); out.append(Patch('headrest', P, 'M_Livery', part='headrest', lod=1, tol=.5, N=N*(np.sign(N[60, 24, 2]) or 1)))
    # carbon cap on the wheel's upper edge with the four rings, tipped 16 degrees towards the driver (T-camera and studio front view agree)
    M_ = rot('y', 16); at_ = A([1127, 0, 684]); sd = M_ @ A([0, 0, 1]); cap_ = rbox((34, 196, 15), 6, 4); cap_[..., 2] -= 7.6; sg = 1 if (rot('y', 16) @ A([0, 0, 1]))[0] > 0 else -1; M_ = rot('y', 16*sg)
    out.append(Patch('wheel_cap', cap_ @ M_.T + at_, 'M_CarbonMatte', 'steering_wheel', 32., lod=0, tol=.5)); q = np.stack([np.column_stack([np.full(9, x_), np.linspace(44, -44, 9), np.full(9, .5)]) for x_ in (-14, 14)])
    out.append(Patch('wheel_rings', q @ M_.T + at_, 'M_Livery', 'steering_wheel', part='wheel_rings', lod=0, tol=.3, out=(1127, 0, 400)))
    return out


def audi_tail(spec):
    out = B.tail(spec)
    for p in out:
        if p.name == 'exhaust': p.P = p.P + np.stack([0*p.P[..., 0], 0*p.P[..., 0], (3815-p.P[..., 0])*.13], -1); p._N = None
    return out


class Audi(build.Car):
    def meshes(s, lod, ao=True):
        r = super().meshes(lod, ao); r['cam_tcam']['yawDeg'] = -1.5; return r          # the lens looks 1.5 degrees to the right of straight ahead (Las Vegas footage)


car = Audi(S, wheel=audi_wheel, override={'body': audi_body, 'tail': audi_tail, 'halo': audi_halo, 'suspension': audi_suspension, 'airbox': None, 'fin': audi_fin, 'floor': audi_floor, 'boards': audi_boards, 'front_wing': audi_front_wing, 'rear_wing': audi_rear_wing, 'mirrors': audi_mirrors, 'details': audi_details, 'cockpit': audi_cockpit}, post=audi_post)
os.makedirs(OUT, exist_ok=True); car.save_atlas(os.path.join(OUT, 'atlas.npz'))
maps = {'M_Livery': f'{OUT}/audi_5_livery_1k.webp', 'M_Livery_orm': f'{OUT}/livery_orm.webp', 'M_Helmet': f'{OUT}/audi_5_helmet.webp'}; maps = {k: v for k, v in maps.items() if os.path.exists(v)}
for lod in map(int, (build.argv() or ['0,1,2'])[0].split(',')): car.export(lod, maps=maps)
car.manifest({'5': {'tcam': 'yellow', 'helmet': 'audi_5_helmet.webp', 'suit': '#0b0b0c', 'glove': '#0b0b0c'}, '27': {'tcam': 'black', 'helmet': 'audi_27_helmet.webp', 'suit': '#0b0b0c', 'glove': '#c4140e'}},
 sources=['research/cars/audi/dossier.md', 'research/cars/audi/spec.json', 'research/cars/audi/photos/photos.csv'],
 approximations=['Flap opening angles are estimated: rear -28 deg, front -20 deg (no photo shows a flap at its end stop)', 'Never measured, so estimated: rear suspension arm heights, underfloor, inner diffuser, floor board thickness and vanes, flap section thickness and camber, most radii',
  'Engine cover, intake, mirrors and halo mounts follow race photos (Las Vegas, Austin, Mexico), good to about 10 to 20 mm; the lower body follows the launch car', 'Body heights read from photos were lowered by 13 mm (front axle) to 39 mm (rear axle) to reach race ride height; the fit leaves about +/-10 mm',
  'Outer front wing heights are good to about 25 mm; overall length from photos is 5369 mm, published 5440 mm', 'The driver sits still: the real head leans and moves in the onboard pictures', 'The seal around the halo mounts and the rear light LEDs are simplified', 'Driver names and a few small words use the closest available font; small helmet marks are simplified'])
print(car.size(), 'tolerances mm', car._tol, 'atlas', round(car.atlas_mm), 'mm')
