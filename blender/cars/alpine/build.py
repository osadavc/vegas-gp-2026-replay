"""BWT Alpine A526, Las Vegas 2026. tools/bl blender/cars/alpine/build.py [-- lods]   Everything goes to out/; python3 tools/publish_car.py alpine copies a complete car to the site.
Numbers: research/cars/alpine/spec.json (design frame, mm: x rearward from the front axle, y left, z up)."""
import copy, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from f1base import spec, build, bodywork as B, running as R
from f1base.geom import *
CB = dict(mat='M_Carbon', chart=32.); XC = 1800; WB = 3400

S = spec.merge(spec.DEFAULT, {
 'team': 'alpine', 'name': 'Alpine A526', 'wheelbase': WB, 'xc': XC,
 'chassis': {
  'tip': {'x': -1270, 'round': 95, 'p': 2.9},
  'top': [[-1270, 262], [-1173, 290], [-1098, 326], [-961, 373], [-809, 420], [-657, 466], [-505, 513], [-353, 549], [-265, 564], [-185, 578], [0, 606], [150, 626], [243, 638], [348, 650], [501, 660], [745, 668],
          [920, 676], [1060, 678], [1180, 672], [1360, 665], [1430, 662], [1480, 676], [1540, 712], [1620, 735], [1700, 742], [1880, 745]],
  'bottom': [[-1270, 203], [-1112, 196], [-1000, 200], [-800, 215], [-600, 232], [-400, 240], [-200, 228], [0, 222], [300, 214], [600, 200], [880, 180], [1200, 150], [1880, 120]],
  'half_width': [[-1270, 116], [-1100, 118], [-920, 115], [-700, 117], [-500, 126], [-250, 147], [0, 176], [200, 191], [350, 207], [500, 231], [600, 243], [800, 262], [1000, 278], [1200, 299], [1500, 326], [1700, 333], [1880, 330]],
  'top_width': [[-1270, 88], [-900, 101], [-700, 105], [-400, 117], [0, 146], [350, 169], [600, 185], [750, 198], [900, 220], [1050, 240], [1300, 262], [1500, 281], [1700, 286], [1880, 282]],
  'bottom_width': [[-1270, 102], [-900, 95], [-600, 90], [0, 98], [300, 108], [600, 124], [880, 160], [1200, 240], [1880, 280]],
  'waist': [[-1270, .55], [-600, .66], [0, .72], [600, .74], [1000, .74], [1880, .7]],
  'r_top': [[-1270, 34], [-600, 26], [0, 24], [900, 30], [1300, 50], [1880, 60]], 'r_bottom': [[-1270, 22], [-600, 30], [0, 36], [900, 50], [1880, 60]],
  'crown': [[-1270, 8], [-600, 6], [0, 6], [600, 6], [900, 6], [1050, 12], [1420, 10], [1600, 4], [1880, 4]], 'x_end': 1880,
  'opening': {'x0': 944, 'round': 175, 'half_width': [[952, 180], [1023, 184], [1070, 172], [1120, 166], [1240, 161], [1430, 162], [1560, 166], [1720, 168]], 'x1': 1700, 'p': 1.9, 'lip': 7, 'liner': 150}},
 'body': {
  'tracks': {
   'base': [[1130, 286, 100], [1250, 360, 98], [1380, 436, 98], [1500, 484, 98], [1615, 518, 98], [1838, 542, 99], [2100, 546, 100], [2323, 522, 102], [2600, 448, 106], [2880, 366, 110], [3100, 298, 116], [3345, 238, 126]],
   'foot': [[1130, 282, 240], [1250, 370, 170], [1380, 446, 150], [1500, 494, 145], [1615, 526, 142], [1838, 549, 142], [2100, 553, 143], [2323, 530, 144], [2600, 454, 146], [2880, 372, 150], [3100, 302, 156], [3345, 238, 164]],
   'strip': [[1128, 268, 446], [1190, 400, 418], [1250, 432, 384], [1380, 470, 316], [1500, 508, 250], [1615, 540, 195], [1838, 562, 196], [2100, 568, 197], [2323, 544, 198], [2600, 466, 200], [2880, 381, 202], [3100, 308, 206], [3345, 236, 210]],
   'under': [[1129, 430, 474], [1190, 480, 436], [1250, 500, 400], [1380, 526, 336], [1500, 550, 285], [1615, 562, 242], [1838, 588, 216], [2100, 592, 211], [2323, 564, 211], [2600, 482, 210], [2880, 390, 209], [3100, 314, 211], [3345, 236, 214]],
   'pod_low': [[1134, 500, 486], [1165, 534, 456], [1255, 570, 410], [1380, 600, 360], [1500, 618, 322], [1615, 628, 302], [1730, 640, 298], [1838, 650, 274], [1925, 664, 258], [2000, 682, 250], [2100, 690, 242], [2221, 676, 238], [2323, 646, 231], [2500, 582, 222], [2700, 484, 216], [2880, 394, 214], [3100, 312, 215], [3345, 236, 217]],
   'pod_mid': [[1134, 532, 512], [1165, 564, 492], [1255, 604, 466], [1380, 642, 436], [1500, 668, 405], [1615, 684, 385], [1700, 702, 360], [1838, 716, 330], [1950, 712, 312], [2100, 706, 288], [2221, 690, 274], [2323, 664, 267], [2500, 590, 250], [2700, 491, 234], [2880, 396, 222], [3100, 311, 218.5], [3345, 235, 219]],
   'pod_side': [[1168, 578, 540], [1224, 602, 528], [1300, 642, 514], [1400, 684, 505], [1500, 711, 495], [1600, 725, 482], [1700, 735, 455], [1800, 739, 420], [1900, 736, 385], [2100, 712, 340], [2200, 702, 326], [2300, 682, 312], [2400, 646, 298], [2500, 600, 282], [2700, 498, 252], [2880, 398, 230], [3100, 310, 222], [3345, 234, 221]],
   'pod_edge': [[1138, 528, 612], [1204, 570, 625], [1284, 606, 631], [1375, 642, 627], [1500, 672, 606], [1672, 684, 566], [1908, 666, 504], [2100, 654, 458], [2243, 632, 430], [2400, 594, 384], [2505, 556, 353], [2700, 456, 301], [2867, 334, 256], [3100, 268, 240], [3345, 214, 228]],
   'pod_top': [[1074, 440, 622], [1160, 452, 638], [1260, 466, 643], [1400, 478, 641], [1500, 490, 631], [1672, 506, 600], [1908, 506, 535], [2100, 488, 480], [2300, 456, 428], [2505, 412, 376], [2700, 350, 326], [2867, 284, 290], [3100, 226, 264], [3345, 178, 250]],
   'pod_in': [[1004, 292, 628], [1080, 316, 645], [1200, 328, 649], [1300, 336, 648], [1400, 342, 645], [1500, 348, 640], [1672, 360, 626], [1908, 368, 576], [2100, 372, 529], [2350, 362, 480], [2505, 346, 436], [2700, 300, 388], [2867, 248, 352], [3100, 180, 321], [3345, 138, 302]],
   'valley': [[1880, 356, 634], [1986, 368, 615], [2100, 376, 600], [2300, 374, 566], [2489, 362, 535], [2700, 312, 501], [2900, 298, 480], [3000, 290, 468], [3120, 290, 455], [3250, 270, 440], [3345, 240, 428]],
   'haunch': [[1880, 342, 706], [2000, 358, 703], [2100, 360, 698], [2302, 336, 664], [2500, 308, 625], [2700, 292, 594], [2850, 314, 570], [2980, 322, 552], [3100, 319, 534], [3220, 301, 520], [3300, 279, 512], [3345, 263, 505]],
   'shoulder': [[1880, 294, 736], [2000, 226, 742], [2100, 214, 747], [2300, 202, 742], [2500, 182, 718], [2700, 172, 674], [2900, 178, 624], [3100, 172, 591], [3300, 150, 570], [3345, 143, 562]],
   'neck': [[1880, 170, 752], [1960, 136, 800], [2040, 132, 858], [2100, 132, 862], [2300, 132, 855], [2500, 130, 812], [2700, 118, 740], [2900, 88, 652], [3100, 70, 602], [3345, 54, 536]],
   'ridge_side': [[1880, 110, 758], [1960, 104, 805], [2020, 108, 835], [2056, 115, 929], [2100, 117, 930], [2300, 109, 924], [2500, 92, 881], [2700, 72, 801], [2900, 48, 700], [3100, 37, 612], [3345, 34, 535]],
   'crown': [[1880, 60, 762], [1960, 60, 820], [2020, 62, 852], [2056, 66, 987], [2100, 68, 990], [2300, 56, 984], [2500, 42, 931], [2700, 30, 850], [2900, 19, 745], [3100, 14, 645], [3345, 12, 555]],
   'ridge':     [[1880, 0, 764], [1960, 0, 823], [2020, 0, 856], [2056, 0, 999], [2100, 0, 1002], [2300, 0, 996], [2400, 0, 973], [2500, 0, 941], [2600, 0, 904], [2700, 0, 861], [2800, 0, 808], [2900, 0, 752], [3100, 0, 652], [3345, 0, 560]]},
  # heights, not shares: with the low cockpit rim a constant share would fold back over the inlet
  'on_chassis': {'valley': [[1000, 640], [1100, 648], [1300, 648], [1430, 642], [1700, 640], [1880, 636]], 'haunch': [[1000, 650], [1100, 654], [1300, 652], [1430, 647], [1540, 680], [1700, 704], [1880, 706]], 'shoulder': [[1000, 658], [1100, 661], [1300, 656], [1430, 652], [1540, 702], [1620, 726], [1700, 733], [1880, 736]]}, 'inlet': {'lip': 12, 'depth': 420, 'from': 'strip', 'to': 'pod_in'}},
 'airbox': {'stations': [[1782, 1000, 864, 125, 109], [1830, 1004, 858, 126, 111], [1940, 1005, 852, 118, 107], [2040, 1003, 852, 107, 105], [2085, 999, 856, 98, 100]],
            'rake': -5, 'lip': 9, 'depth': 240, 'splitter': False, 'legs': [[[1836, 52, 868], [1806, 112, 736]], [[1950, 70, 868], [1968, 140, 752]]], 'leg_size': [58, 22]},
 'floor': {'edge': [[1080, 300], [1110, 580], [1150, 715], [1220, 756], [1500, 754], [2300, 738], [3040, 700]], 'edge_z': [[1080, 84], [1400, 86], [2300, 92], [3065, 96]]},
 'boards': {'plan': [[636, 860], [860, 852], [1100, 824], [1330, 768]], 'slats': [],
            'thick': 9, 'lean': 8, 'foot': {'x': [640, 1340], 'width': 120, 'z': 92}, 'posts': [], 'brace': [[760, 846, 330], [900, 290, 430]], 'vanes': 5},
 'front_wing': {
  'elements': [
   [[0, -1274, 97, 166, 5, .11, .05], [100, -1260, 98.5, 166, 6.5, .11, .06], [200, -1226, 103.5, 170, 7.5, .11, .065], [290, -1183, 111, 168, 7.5, .11, .07], [400, -1128, 119, 158, 7.2, .11, .07], [530, -1067, 133, 148, 6, .115, .07], [655, -1017, 148, 146, 5, .115, .06]],
   [[5, -1108, 117.5, 231, .8, .055, .05], [125, -1096, 124, 220, .8, .055, .05], [300, -1032, 138, 217, .8, .055, .045], [480, -949, 148.5, 200, .8, .055, .045], [560, -920, 155.5, 214, 1, .06, .045], [645, -890, 164.5, 232, 1.2, .055, .045]],
   [[8, -928, 146, 52, 35, .12, .04], [62, -924, 147, 57, 34, .11, .04], [92, -909, 149, 86, 27, .09, .05], [126, -895, 151, 122, 23, .085, .06], [200, -872, 153.5, 156, 28, .08, .07], [276, -840, 163, 177, 26.7, .075, .08], [351, -810, 172, 188, 25.5, .07, .08], [427, -780, 179, 193, 24, .07, .08], [476, -759, 181.5, 180, 23, .07, .08], [522, -736, 183, 148, 17.5, .07, .06], [545, -722, 186, 128, 12.5, .07, .05], [572, -705, 188, 107, 5, .08, .04]]],
  'hinge': [[5, -1100, 120], [656, -872, 166]], 'open_deg': -19, 'hangers': [275, 588], 'pylon': {'y': 112, 'x': [-1180, -990], 'thick': 24, 'top_y': 92},
  'endplate': {'side': [[-1016, 98, 150], [-992, 92, 200], [-945, 90, 256], [-875, 90, 304], [-828, 90, 337], [-700, 92, 337], [-560, 94, 331], [-545, 95, 368], [-478, 98, 367], [-466, 100, 285], [-440, 106, 214], [-412, 114, 154]],
               'y': [[-1016, 664], [-800, 669], [-600, 677], [-412, 684]], 'flare': -12, 'thick': 11},
  'footplate': {'plan': [[-1052, 686], [-1030, 760], [-970, 846], [-870, 892], [-600, 895], [-398, 893]], 'z': [[-1052, 106], [-800, 100], [-600, 103], [-460, 114], [-398, 134]], 'arch': 44, 'lip': 34, 'thick': 9},
  'diveplane': None, 'strakes': []},
 'rear_wing': {
  'elements': [
   [[-577, 212, 854, 206, 3.5, .17, .07], [-450, 204, 845, 216, 3, .185, .085], [-300, 200, 834, 224, 3, .2, .105], [0, 198, 828, 232, 3, .21, .12], [300, 200, 834, 224, 3, .2, .105], [450, 204, 845, 216, 3, .185, .085], [577, 212, 854, 206, 3.5, .17, .07]],
   [[-577, 424, 857, 78, 14, .1, .05], [0, 424, 854, 80, 15, .1, .06], [577, 424, 857, 78, 14, .1, .05]],
   [[-577, 503, 873, 130, 27.5, .075, .06], [0, 503, 872, 131, 28, .075, .07], [577, 503, 873, 130, 27.5, .075, .06]]],
  'hinge': [505, 880], 'open_deg': -28, 'gurney': 5,
  'endplate': {'rows': [[935, 566, 240, 742], [926, 568, 222, 745], [900, 569, 200, 745], [860, 569, 192, 745], [820, 569, 190, 745], [770, 569, 210, 745], [735, 566, 238, 743], [690, 532, 272, 732], [643, 490, 304, 715], [600, 455, 325, 698], [540, 406, 345, 675], [480, 366, 372, 650], [430, 356, 402, 635], [392, 354, 470, 570]], 'thick': 13, 'flare': 0},
  'pylons': None, 'actuator': None, 'brace': None},
 'tail': {'exhaust': {'r': 55, 'z': 520, 'x0': -150, 'x1': 395}, 'crash_z': [258, 440], 'crash_w': 56, 'box': [[-260, 140, 105, 470], [-40, 124, 118, 456], [150, 98, 170, 440], [330, 70, 236, 432], [452, 60, 262, 436], [760, 56, 258, 440]]},
 'halo': {'path_dx': [[-1030, 0, 645], [-985, 0, 690], [-945, 0, 727], [-904, 0, 760], [-852, 0, 806], [-800, 0, 835], [-762, 0, 847], [-726, 0, 852]],
          'ring_dx': [[-742, 0, 852], [-725, 60, 854], [-684, 128, 855], [-626, 192, 851], [-552, 246, 842], [-468, 282, 825], [-395, 296, 810], [-335, 299, 800], [-280, 297, 795], [-200, 291, 786], [-100, 282, 762], [0, 276, 715], [90, 270, 660]],
          'strut': [[54, 14], [47, 13], [42, 13], [40, 13], [33, 14], [31, 16], [30, 27], [25, 52]], 'ring': [[0, 27, 36], [100, 27, 36], [190, 27, 33], [250, 26, 28], [300, 26, 27]], 'winglets': False},
 'mirrors': {'x_dx': [-815, -750], 'y': [488, 680], 'z': [668, 743], 'sweep': 0, 'stalk': [[-800, 188, 676], [-797, 330, 680], [-786, 455, 682], [-768, 524, 708]], 'rear_stay': [[-700, 510, 694], [-690, 507, 634]]},
 'suspension': {
  'front': {'type': 'pull', 'arms': {
    'upper': {'out': [0, 590, 520], 'in': [[-30, 156, 575]], 'chord': 84, 'thick': 26}, 'upper_rear': {'out': [30, 585, 480], 'in': [[330, 178, 372]], 'chord': 74, 'thick': 24},
    'lower': {'out': [4, 600, 306], 'in': [[-10, 96, 330], [340, 120, 262]], 'chord': 78, 'thick': 24}, 'rod': {'out': [6, 575, 512], 'in': [[120, 150, 350]], 'chord': 44, 'thick': 20},
    'track': {'out': [-62, 592, 280], 'in': [[-66, 92, 290]], 'chord': 50, 'thick': 18}}},
  'rear': {'type': 'push', 'arms': {
    'upper': {'out': [-10, 512, 516], 'in': [[-320, 108, 478], [130, 70, 448]], 'chord': 80, 'thick': 25}, 'lower': {'out': [0, 520, 238], 'in': [[-340, 190, 246], [110, 92, 222]], 'chord': 88, 'thick': 26},
    'rod': {'out': [-6, 500, 322], 'in': [[-130, 104, 452]], 'chord': 46, 'thick': 20}, 'track': {'out': [128, 510, 270], 'in': [[150, 90, 280]], 'chord': 50, 'thick': 18}, 'shaft': {'out': [0, 520, 355], 'in': [[-20, 92, 330]], 'chord': 62, 'thick': 38}}}},
 'wheels': {'nut_color': {'L': [.62, .68, .05], 'R': [.62, .68, .05]}, 'spokes': 7, 'spoke_w': 26},
 'cockpit': {'glove_label': None, 'windscreen': 0, 'headrest': {'x_dx': [-335, -62], 'inner': 163, 'width': 92, 'rise': 30, 'rear_rise': 40}},
 'details': {'tcam': {'x_dx': 140, 'z': 1088, 'size': [155, 254, 34], 'post': [1003, 1074], 'lens': [104, 105, 1098], 'pitch': -18.7, 'fov': 51.2}, 'pitot': [], 'antennas': [[674, 0, 256]], 'nose_cams': {'x': -305, 'y': 192, 'z': 470, 'size': [206, 124, 30]}, 'cam360': [425, 0]},
 'chart_scale': {'tail_label_L': 1.6, 'tail_label_R': 1.6, 'rw_corner_L': 1.3, 'rw_corner_R': 1.3, 'edge_label_L': 1.5, 'edge_label_R': 1.5, 'arm_label_L': 1.5, 'arm_label_R': 1.5, 'rw_endplate_L': 1.5, 'rw_endplate_R': 1.5, 'fw_endplate_L': 1.4, 'fw_endplate_R': 1.4, 'halo': 1.5, 'stalk_label_L': 1.8, 'stalk_label_R': 1.8, 'dash_hood': 1.5, 'fw1_L': 1.2, 'fw1_R': 1.2, 'fw2_L': 1.3, 'fw2_R': 1.3, 'cover': 1.6, 'cover_r': 1.4, 'fin': 1.3, 'mirror_L': .7, 'mirror_R': .7},
 'finish': {'M_Livery': 'gloss'}, 'materials': {'M_Glove': {'color': '#d987ae'}, 'M_Nut_L': {'color': '#858d18', 'metallic': .75}, 'M_Nut_R': {'color': '#858d18', 'metallic': .75}}, 'colors': {'primary': '#ee76bd', 'secondary': '#0562b4', 'accent': '#081c66', 'halo': '#ee76bd'}})

STEPS = [(2422, 998, 990), (2494, 989, 978), (2577, 977, 963), (2678, 962, 945), (2798, 943, 922), (2943, 920, 898)]


def fin(sp):
    """Saw-tooth fin: almost level treads, vertical risers (six steps), raked rear edge."""
    top = [(2230, 996)]
    for x, a, b in STEPS: top += [(x-.6, a), (x+.6, b)]
    top += [(3225, 874)]; T = []
    for (x0, z0), (x1, z1) in zip(top, top[1:]):
        k = 1 if x1-x0 < 3 else 4; T += [(x0 + (x1-x0)*i/k, z0 + (z1-z0)*i/k) for i in range(k)]
    T = A(T + [top[-1]]); xb = np.interp(T[:, 0], [2230, 2422, 3225], [2230, 2430, 3318]); zb = prof([[2230, 960], [2400, 920], [2500, 885], [2600, 840], [2700, 790], [2800, 730], [2900, 680], [3050, 620], [3318, 560]], xb)
    M = ruled(np.column_stack([xb, 0*xb, zb]), np.column_stack([T[:, 0], 0*xb, T[:, 1]]), 14); zt = np.interp(xb, [2230, 2422, 2943, 3225, 3318], [996, 998, 920, 874, 850]); th = 12*(1.3 - .5*np.clip((M[..., 2]-zb[:, None])/np.maximum(zt-zb, 1)[:, None], 0, 1))      # thickness follows the height, not the grid row: no false shading below the steps
    th[-5:] *= np.linspace(1, .5, 5)[:, None]
    ku = [i for i in range(len(T)-1) if T[i+1, 0]-T[i, 0] < 3]; ku += [i+1 for i in ku]
    return [Patch('fin', plate(M, th), 'M_Livery', part='fin', tol=.7, keep_u=tuple(sorted(ku)))]


def wheel(sp, axle='front', side='L'):
    """Fronts: closed dark disc with two printed rings. Rears: open wheel, one printed ring."""
    q = copy.deepcopy(sp); q['wheels']['cover'] = {'r_in': 100, 'r_out': 226, 'dish': 14, 'style': 'ring'} if axle == 'front' else {'r_in': 152, 'r_out': 226, 'dish': 12, 'style': 'ring'}
    out = R.wheel(q, axle, side)
    for p in out:
        if p.part == 'cover': p.out = (0, -2000, 0)                              # faces outwards also when the ring is narrow
        if p.part == 'cover' and axle == 'rear': p.part = 'cover_r'
    return out


def vanes(sp):
    """Two splayed vanes in the airbox mouth, seen in the front photo."""
    out = []
    for i, (yt, yb) in enumerate(((-38, -58), (32, 48))):
        M = ruled([(1796, yb + (yt-yb)*k, 868 + 126*k) for k in np.linspace(0, 1, 6)], [(1980, yb + (yt-yb)*k, 868 + 126*k) for k in np.linspace(0, 1, 6)], 4); out.append(Patch(f'airbox_vane{i}', plate(M, 8), 'M_CarbonMatte', lod=1))
    return out


def hood(sp):
    """Black hood under the front of the opening; the T-cam shows its top with the sponsor line."""
    o = sp['chassis']['opening']; X = np.concatenate([o['x0'] + 2 + 60*np.linspace(0, 1, 16)**1.6, np.linspace(o['x0']+66, 1080, 8)]); hw = B.opening_hw(o, X) - 3; t = np.linspace(-1, 1, 41); z = np.interp(X, [944, 972, 1005, 1080], [674, 673, 662, 636])
    P = np.stack([np.column_stack([np.full(41, x), t*w, h - 30*abs(t)**6 - 0*t]) for x, w, h in zip(X, hw, z)]); return [Patch('dash_hood', P, 'M_Livery', part='dash_hood', lod=1, out=(1000, 0, 300), tol=.8)]


def stalk(sp):
    """Skin over the mirror stalk that carries the hotel's name (top) and the RSTURBO line (front edge)."""
    m = sp['mirrors']; C = crom(A(m['stalk']) + [XC, 0, 0], 33)[:28]; k = np.linspace(0, 1, 33)[:28]; f = np.radians(np.linspace(-62, 172, 21)); a, b = 7*(1.3-.3*k)+.9, 32*(1.25-.45*k)+.9
    p = Patch('stalk_label_L', np.stack([np.column_stack([c[0] - bb*np.cos(f), np.full(21, c[1]), c[2] + aa*np.sin(f)]) for c, aa, bb in zip(C, a, b)]), 'M_Livery', part='stalk_label_L', lod=1, tol=.4, out='auto'); return [p, p.mirror()]


def base(sp):
    """Foot of the halo pillar (side photos), its dark rear panel and the small camera under the hoop."""
    top = lambda x: prof(sp['chassis']['top'], [x])[0]; rows = []
    for k, x0, x1, w in ((0, 728, 950, 42), (.12, 736, 948, 33), (.3, 752, 946, 25), (.55, 770, 944, 19), (.8, 788, 943, 18), (1, 800, 940, 15)):
        q = superellipse((x1-x0)/2, w, 2.6, 40); z = top((x0+x1)/2) - 3 + 36*k; rows.append(np.column_stack([(x0+x1)/2 + q[:, 0], q[:, 1], z + (q[:, 0]*.012)*(1-k)]))
    P = np.stack(rows + [rows[-1]*[0, 0, 1] + [869, 0, 0]]); out = [Patch('halo_shoe', P, 'M_Livery', 'halo', part='halo_shoe', lod=1, tol=.8, out='auto', cv=True)]
    q = np.linspace(-1, 1, 25); x = 500 + 420*abs(q)**1.6; y = 185*np.sign(q)*abs(q)**.8; out.append(Patch('keel', np.stack([np.column_stack([x + 26*k, y*(1+.12*k), np.full(25, 58 + 165*k)]) for k in (0, .5, 1)]), 'M_CarbonMatte', chart=32., lod=1, out=(-4000, 0, 100)))      # closes the view under the tub
    out.append(Patch('halo_slot', rbox((8, 25, 44), 3) + [946, 0, 704], 'M_CarbonMatte', 'halo', chart=32., lod=0)); out.append(Patch('halo_cam', rbox((44, 25, 24), 5) + [1072, 0, 809], 'M_CarbonMatte', 'halo', chart=32., lod=0)); return out


def blade(ring):
    """Raised strip on top of the halo hoop (three-quarter, cockpit and top photos): pink upper side that carries the sponsors, black front lip. Lowers the hoop in front of it. Heights from the front telephoto."""
    P = ring.P; Q = P[:, :-1] if np.allclose(P[:, 0], P[:, -1], atol=.01) else P; mid = Q.mean(1); d = np.gradient(mid[:, :2], axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.column_stack([-d[:, 1], d[:, 0]]); n *= np.sign((([1500, 0]-mid[:, :2])*n).sum(1))[:, None]
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(mid[:, :2], axis=0), axis=1))]); al = arc - arc[np.argmin(mid[:, 0])]; sx = lambda x, c: float(np.interp(x, mid[al*c >= 0, 0][::c], al[al*c >= 0][::c]))
    off = ((Q[..., :2]-mid[:, None, :2])*n[:, None]).sum(-1); lipz = [[0, 895], [97, 893.5], [137, 892.5], [195, 887.5], [245, 879], [279, 864], [288, 858]]; low = [[0, 884], [97, 880], [195, 867], [245, 858], [279, 850], [290, 846]]; edge = [[0, 861], [60, 866], [120, 871], [165, 871], [215, 884-12], [250, 858], [279, 848], [288, 842]]
    M, V = 72, 7; v = np.linspace(0, 1, V); f0, f1, b0, b1 = sx(1318, -1), sx(1318, 1), sx(1362, -1), sx(1362, 1); G = np.zeros((M, V, 3))
    for i, q in enumerate(np.linspace(0, 1, M)):
        for j, w in enumerate(v):
            s = (f0+(f1-f0)*q)*(1-w) + (b0+(b1-b0)*q)*w; c = A([np.interp(s, al, mid[:, a]) for a in range(3)]); nn = A([np.interp(s, al, n[:, a]) for a in (0, 1)]); k = np.interp(s, al, np.arange(len(al))); k0 = int(min(k, len(al)-2)); u = k-k0
            O = off[k0]*(1-u)+off[k0+1]*u; Zr = Q[k0, :, 2]*(1-u)+Q[k0+1, :, 2]*u; e = np.linspace(-1, 1, 41); up = Zr > np.median(Zr); o = np.argsort(O[up]); top = lambda x: np.interp(x, O[up][o], Zr[up][o]); omax = O.max(); ze = prof(edge, [abs(c[1])])[0]
            x = np.linspace(0, omax, 60); xe = x[np.argmax(top(x) < ze)] if (top(x) < ze).any() else omax*.97; x_ = -5 + (xe+5)*w; z = top(max(x_, 0)) + .8; zf = prof(lipz, [abs(c[1])])[0]; z = max(z, 0) + (zf - top(0) - .8)*(1-w)**1.3
            G[i, j] = [c[0]+nn[0]*x_, c[1]+nn[1]*x_, z]
    a = abs(al)[:, None] < abs(f0) + 14; fade = np.clip((abs(f0)+40-abs(al))/40, 0, 1)[:, None]; T_ = Q[..., 2].max(1)[:, None]; m = mid[:, 2:3]; g = np.clip((T_-m), 1, None); F = np.clip((prof(low, abs(mid[:, 1]))[:, None]-m)/g, .2, 1); W = np.clip((6-off)/9, 0, 1)*fade
    zz = Q[..., 2]; hi = zz > m; zz = np.where(hi, m + (zz-m)*(1 + (F-1)*W), zz); zz = np.where(hi & (off >= -3) & (abs(al)[:, None] < abs(b0)), np.minimum(zz, Q[..., 2]-3.2), zz); Q = np.dstack([Q[..., :2], zz]); ring.P = np.concatenate([Q, Q[:, :1]], 1) if Q.shape[1] != P.shape[1] else Q; ring._N = None
    rim = np.vstack([G[0, ::-1], G[1:-1, 0], G[-1]]); dn = np.concatenate([np.linspace(0, 1, V)**.5*15, np.full(M-2, 15), np.linspace(1, 0, V)**.5*15]); cen = A([1500, 0]); iw = cen - rim[:, :2]; iw /= np.linalg.norm(iw, axis=1)[:, None]; lip = np.stack([rim + np.column_stack([iw*a_, -dn*b_]) for a_, b_ in ((0, 0), (-1.2, .1), (-.8, .22), (4, 1))], 1)
    return [Patch('halo_blade', G, 'M_Livery', 'halo', part='halo', lod=1, tol=.5, out=(0, 0, 1000)), Patch('halo_lip', lip, 'M_CarbonMatte', 'halo', chart=32., lod=1, out='auto')]


def flare(p, ring):
    """The pillar spreads into the hoop with a wide fillet (front telephoto, three-quarter photo)."""
    P = p.P; c = P[:, :-1].mean(1); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); d = s[-1] - s; new = np.concatenate([np.linspace(0, s[-1]-95, 14)[:-1], s[-1] - np.linspace(95, 0, 17)]); Q = np.stack([[np.interp(new, s, P[:, j, a]) for a in range(3)] for j in range(P.shape[1])]).transpose(2, 0, 1); d = s[-1] - new
    w = abs(P[..., 1]).max(1); w0 = np.interp(new, s, w); w1 = np.where(d < 95, prof([[0, 128], [14, 116], [24, 98], [34, 77], [46, 56], [60, 38], [76, 26], [95, np.interp(s[-1]-95, s, w)]], d), w0); Q[..., 1] *= (w1/np.maximum(w0, 1))[:, None]
    m = ring.P[:, :-1].mean(1); f = m[:, 0] < 1250; bx = np.interp(Q[..., 1], m[f, 1], m[f, 0]) - np.interp(0, m[f, 1], m[f, 0]); Q[..., 0] += bx*np.clip((60-d)/45, 0, 1)[:, None]; p.P = Q; p._N = None


def curl(x, z):
    """How far the rear endplate's front edge leans inwards."""
    x0 = 3400 + prof([[392, 470], [430, 402], [480, 372], [540, 345], [600, 325], [643, 304], [690, 272], [735, 238], [770, 210], [820, 190], [860, 192], [900, 200], [935, 240]], z)
    return prof([[600, 0], [641, 4], [690, 12], [721, 17], [736, 17], [756, 11], [776, 10], [804, 12], [828, 19], [851, 22], [872, 19], [896, 14], [914, 2], [935, 0]], z)*np.clip(1 - (x-x0)/190, 0, 1)**1.3


def shape(ps, sp):
    """Last edits on library parts: own footplate and antennas instead of the stock ones, S-lean on the front endplates, thick T-camera post."""
    out = []
    for p in ps:
        n = p.name
        if n.startswith(('tcam_fin', 'fw_footplate_', 'fw_endplate_', 'fw_pylon_', 'nose_cam_lens_')): continue
        if p.mat == 'M_TCam' and n != 'tcam_bar': continue                                          # own camera bar with blunt ends in small()
        if n == 'tcam_lens': p.P = p.P + [0, 104, 0]; p._N = None               # the camera sits behind a window at the left end of the bar
        if n == 'tcam_post': k = (p.P[..., 2]-1003)/71; c = p.P[..., 0].mean(); p.P[..., 0] = c + (p.P[..., 0]-c)*1.95 - 9 + 36*k; p.P[..., 1] *= 1.55; p._N = None
        if n.startswith('tub'): p.P[..., 1] *= .8; p.P[..., 2] = np.minimum(p.P[..., 2], prof(sp['chassis']['top'], p.P[..., 0]) - 14); p._N = None      # stays inside the narrower opening
        if n.startswith('airbox'): p.P[..., 0] += 45*np.clip(abs(p.P[..., 1])/106, 0, 1)**2*np.clip((1980-p.P[..., 0])/150, 0, 1) + (30*np.clip((p.P[..., 2]-958)/42, 0, 1)**2 + 34*np.clip((892-p.P[..., 2])/34, 0, 1)**2)*np.clip((1980-p.P[..., 0])/150, 0, 1); p._N = None   # mouth swept back at the sides (three photos)
        if n.startswith(('mirror_body', 'mirror_glass', 'side_light')): p.P[..., 0] += 100*np.clip((abs(p.P[..., 1])-488)/192, -.1, 1.1); p._N = None      # housing swept back outwards (T-cam, side and front photos)
        if n.startswith('side_light'):                                          # lamp window in the front of the housing (close three-quarter photo)
            B = next(q for q in ps if q.name == 'mirror_body_'+n[-1]).P[1:-1]; s = np.sign(p.P[..., 1].mean()); ys = abs(B[:, 0, 1]); y, z = np.meshgrid(np.linspace(632, 668, p.P.shape[1]), np.linspace(694, 719, p.P.shape[0])); o = np.argsort(ys)
            def front(v, w): r_ = B[np.argmin(abs(ys-v))]; r_ = r_[r_[:, 0] < r_[:, 0].mean()+8]; k = np.argsort(r_[:, 2]); return np.interp(w, r_[k, 2], r_[k, 0]) + (v - ys[np.argmin(abs(ys-v))])*.52
            x = np.array([[front(v, w) for v, w in zip(a, b)] for a, b in zip(y, z)]); p.P = np.stack([x - 1.6, s*y, z], -1); p.out = (0, s*650, 706); p._N = None
        if n.startswith('rw_endplate_'): p.P[..., 1] -= np.sign(p.P[..., 1])*curl(p.P[..., 0], p.P[..., 2]); p._N = None      # S-shaped front edge (front telephoto)
        if n == 'rain_light': x = p.P[..., 0].max(); p.P = np.stack([0*p.P[..., 0] + x + 1.4, p.P[..., 1]*42/40, 357 + (p.P[..., 2]-356)*55/40], -1); p.out = (0, 0, 357); p._N = None      # upright oval ring, 84 x 110 mm (side and rear photos)
        if n == 'rw0': m = 564 - curl(p.P[..., 0], p.P[..., 2]); p.P[..., 1] = np.clip(p.P[..., 1], -m, m); p._N = None
        if p.node == 'driver_helmet':                                           # the T-cam and front photo show a wider helmet with a fuller forehead than the stock one
            c = A(sp['cockpit']['helmet_dx']) + [XC, 0, 0]; d = p.P - c; r_ = np.linalg.norm(d, axis=-1) + 1e-9; az = np.arctan2(d[..., 1], -d[..., 0]); el = np.arcsin(np.clip(d[..., 2]/r_, -1, 1)); g = np.exp(-(az/.8)**2 - ((el-.75)/.36)**2)
            p.P = c + d*[1.02, 1.055, 1.02]*(1 + 14*g/r_)[..., None]; p._N = None
        if n == 'halo_strut': flare(p, next(q for q in ps if q.name == 'halo_ring'))
        if n == 'halo_ring': out += blade(p)
        out.append(p)
    B = next(q for q in out if q.name == 'susp_front_upper0_L').P; G = []         # lettering on the upper front wishbones: a strip half a millimetre above the arm
    for y in np.linspace(548, 250, 9):
        i = np.interp(-y, -B[:, :, 1].mean(1), np.arange(len(B))); a, w = int(min(i, len(B)-2)), i - int(min(i, len(B)-2)); r = B[a]*(1-w) + B[a+1]*w; r = r[np.argsort(r[:, 0])]; c = r[:, 0].mean()
        G.append([[c+d, y, max(r[(abs(r[:, 0]-c-d) < 9), 2].max(), 0) + .8] for d in (-14, 0, 14)])
    G = Patch('arm_label_L', A(G), 'M_Livery', part='arm_label_L', lod=1, out=(0, 400, 0)); out += [G, G.mirror()]
    a, b = (next(q for q in out if q.name == k) for k in ('halo_strut', 'halo_ring')); N = a.normals().copy(); R, M = b.P.reshape(-1, 3), b.normals().reshape(-1, 3)      # shade the fillet into the hoop without a crease
    for i in range(len(a.P)-17, len(a.P)):
        for j in range(a.P.shape[1]): d = np.linalg.norm(R - a.P[i, j], axis=1); k = np.exp(-(d/14)**2) + 1e-12; m = (M*k[:, None]).sum(0); w = np.clip(1.25 - d.min()/20, 0, 1); v = N[i, j]*(1-w) + m/np.linalg.norm(m)*w; N[i, j] = v/np.linalg.norm(v)
    a._N = N; return out


def endplate(sp):
    """S-shaped front endplate. The front edge was measured in space from two Las Vegas photos (front telephoto for y and z, side view for x and z); it rolls inwards into a dark lip and curls over the footplate."""
    E = crom([(-1030, 678, 101), (-1028, 667, 112), (-1024, 663, 141), (-1019, 660, 169), (-1015, 651, 189), (-1009, 641, 207), (-996, 621, 235), (-967, 608, 259), (-931, 599, 286), (-882, 595, 314), (-833, 592, 341), (-757, 592, 373), (-640, 606, 394), (-578, 630, 378), (-546, 648, 362)], 57)
    zr = np.interp(np.linspace(0, 1, 57), [0, .1, .3, .6, .74, .86, 1], [101, 124, 200, 296, 334, 350, 361]); xr = prof([[100, -404], [154, -412], [214, -437], [285, -458], [345, -467], [367, -468]], zr); yr = prof([[100, 680], [112, 666], [150, 652], [194, 647], [237, 657], [272, 666], [315, 671], [345, 670], [367, 664]], zr)
    R_ = np.column_stack([xr, yr, zr]); w = np.interp(np.arange(57), [0, 6, 14, 30, 42, 50, 56], [9, 11, 14, 21, 19, 7, 2]); tt = np.concatenate([[0, .012, .03], np.linspace(.06, 1, 20)]); M = []
    for e, r1, wi in zip(E, R_, w):
        body = e + np.outer(tt, r1-e); a = np.radians([80, 55, 25]); rr = min(7., wi*.6); d = (r1-e)/np.linalg.norm(r1-e)
        lip = [e + d*(rr*.9) + [0, -wi, 0], e + d*(rr*.35) + [0, -wi*.72, 0], e + d*.6 + [0, -wi*.4, 0]]; M.append(np.vstack([lip, e + d*1.5 + [0, -1.5, 0], body[1:]]))
    p = Patch('fw_ep_L', plate(np.stack(M), 8), 'M_Livery', part='fw_endplate_L', tol=.5, lod=2)
    q = np.linspace(0, 1, 12); lead = prof([[0, -818], [.9, -757], [1, -742]], q); rear = prof([[0, -588], [.9, -562], [1, -572]], q); y = 628 + 261*q; g = np.linspace(0, 1, 14)      # winglet on the outside of the endplate
    M = np.stack([np.column_stack([lead + (rear-lead)*k, y, 342 - 9*q - 9*k + 5*np.clip(1-k*4, 0, 1)**2]) for k in g], 1); wing = Patch('fw_dive_L', plate(M, 12, taper=np.outer(np.ones(12), np.interp(g, [0, .1, .4, 1], [.55, 1, 1, .4]))), 'M_CarbonMatte', chart=32., lod=1)
    tab = Patch('fw_foot_tab_L', plate(np.stack([np.column_stack([[x-10, x, x+10], [842, 856, 870], np.full(3, z)]) for x, z in ((-412, 128), (-411, 148), (-410, 165))]), 4), 'M_CarbonMatte', chart=32., lod=0); return [p, p.mirror(), wing, wing.mirror(), tab, tab.mirror()]


def pylons(sp):
    """Two thin J-shaped hangers from the lower corners of the nose to the main plane (front photos)."""
    C = crom([(92, 214), (101, 196), (116, 180), (125, 160), (126, 132), (124, 100)], 18); X = np.concatenate([[0, .015, .05, .12], np.linspace(.25, 1, 7)]); M = np.stack([np.column_stack([-1172 + 172*k + 26*np.linspace(0, 1, 18), C[:, 0], C[:, 1]]) for k in X], 1)
    p = Patch('fw_hang_L', plate(M, 13, taper=np.outer(np.ones(18), np.interp(X, [0, .05, .3, .7, 1], [.55, .9, 1, .8, .25]))), 'M_CarbonMatte', chart=32., lod=1); return [p, p.mirror()]


def shingles(sp):
    """In-washing boards. Heights and plan from the side photos; the close front three-quarter photo shows that every blade stands upright at the top and curls inboard at its foot, most of all at the front edge."""
    out = []
    for j, (x1, pl, top, low, d) in enumerate((
            (1090, [[636, 877], [700, 898], [760, 906], [850, 892], [1018, 862], [1090, 842]], [[636, 484], [650, 490], [738, 490], [752, 470], [775, 430], [810, 402], [870, 388], [1070, 372], [1090, 352]], [[636, 238], [690, 251], [735, 268], [900, 272], [1090, 284]], 52),
            (1132, [[636, 897], [760, 912], [900, 880], [1132, 815]], [[636, 246], [750, 256], [900, 270], [1040, 294], [1132, 318]], [[636, 161], [760, 176], [900, 190], [1132, 202]], 58),
            (1232, [[636, 902], [760, 910], [900, 876], [1232, 786]], [[636, 190], [900, 206], [1130, 222], [1232, 236]], [[636, 116], [760, 130], [900, 140], [1232, 150]], 54),
            (1332, [[636, 900], [760, 904], [900, 870], [1332, 762]], [[636, 140], [900, 146], [1230, 162], [1332, 176]], [[636, 92], [900, 94], [1332, 100]], 40))):
        X = np.concatenate([np.linspace(636, 830, 34), np.linspace(830, x1, 22)[1:]]); T, Lo, y = prof(top, X), prof(low, X), prof(pl, X); M = []; c = d*np.interp(X, [636, 700, 800, x1], [1, .8, .45, .3])
        for k in np.linspace(0, 1, 13): z = T + (Lo-T)*k; M.append(np.column_stack([X, y - c*np.clip((Lo+112-z)/112, 0, 1)**1.9, z]))      # k 0 at the top
        P = np.stack(M, 1); P[:3, :, 1] -= np.array([5, 2, .6])[:, None]; tp = np.interp(X, [636, 660, x1-30, x1], [.45, 1, 1, .5])[:, None]*np.ones((1, 13)); out.append(Patch(f'board{j}_L', plate(P, 7, taper=tp), 'M_Livery', part='board_L', tol=.7, lod=2 if j < 2 else 1))
    for x, z, y in ((1062, 262, 846), (1080, 180, 836)): out.append(Patch(f'board_clip{x}_L', rbox((7, 7, 11), 2) + [x, y, z], 'M_Metal', lod=0))
    C = A([(790, 640, 262), (800, 760, 268), (812, 868, 276)]); out.append(Patch('board_stay_L', sweep(C, superellipse(6, 15, 2, 14), up=(1, 0, 0), caps=True), 'M_CarbonMatte', chart=32., lod=0))      # thin stay to the floor
    return out + [p.mirror() for p in out]


def fairings(sp):
    """Outer panels that carry the halo's rear feet: they rise from the cockpit rim, swallow the hoop and run down to the engine cover (side and front photos)."""
    out = []; X = np.concatenate([np.linspace(1428, 1600, 30), np.linspace(1600, 1880, 22)[1:]]); T = prof([[1428, 652], [1475, 700], [1514, 764], [1552, 803], [1590, 818], [1640, 810], [1700, 793], [1790, 765], [1850, 744], [1880, 732]], X)
    line = A([[630, 332], [690, 342], [730, 326], [765, 320], [800, 327], [830, 324]]); yo = lambda z, x: np.interp(z, line[:, 0], line[:, 1]) - 17*np.interp(x, [1428, 1530, 1770, 1880], [1, 0, 0, 1]); q = np.linspace(0, 1, 16); a = np.linspace(0, np.pi/2, 7); O, I = [], []
    for x, t in zip(X, T):
        r_ = min(16., (t-640)/2); th = 30 + 46*np.interp(x, [1428, 1540, 1700, 1880], [0, 1, 1, .2]); zs = 630 + (t-r_-630)*q; o = np.column_stack([np.full(16, x), yo(zs, x), zs]); y1 = yo(t, x)
        cap = np.column_stack([np.full(7, x), y1 - r_ + r_*np.cos(a), t - r_ + r_*np.sin(a)]); O.append(np.vstack([o, cap + [0, yo(t-r_, x) - y1, 0]*(1-np.sin(a))[:, None]]))
        ci = np.column_stack([np.full(7, x), y1 - th + r_ - r_*np.sin(a), t - r_ + r_*np.cos(a)]); I.append(np.vstack([[[x, y1 - r_, t]], ci, [[x, y1 - th - 2, 630 + (t-r_-630)*.5], [x, y1 - th - 4, 630]]]))
    for n, G in (('fairing_L', O), ('fairing_in_L', I)): p = Patch(n, np.stack(G), 'M_Livery', part=n, tol=.7, lod=2, out=(1650, 290, 700)); out += [p, p.mirror()]
    return out


def footplate(sp):
    """Flat strip next to the endplate, then a half-pipe with an open, swept front that runs back along the outer edge (front telephoto and side view)."""
    C = crom([(681, 104), (712, 104), (742, 105), (757, 111), (770, 126), (787, 144), (808, 153), (833, 153), (854, 145), (870, 126), (879, 104), (882, 90)], 34); xf = prof([[681, -1032], [745, -1003], [787, -985], [833, -962], [854, -951], [870, -932], [880, -912], [882, -905]], C[:, 0])
    u = np.linspace(0, 1, 22); M = np.stack([np.column_stack([xf + (-398-xf)*k, C[:, 0] + 4*k, C[:, 1] + 4*k*(C[:, 1] < 120)]) for k in u]); p = Patch('fw_foot_L', plate(M, 7), 'M_Livery', part='fw_footplate_L', tol=.6, lod=2); return [p, p.mirror()]


def patch_extras(path, node, **kv):
    """Adds values to a node's extras in a finished GLB (the library writes pitch and lens only)."""
    b = open(path, 'rb').read(); n = int.from_bytes(b[12:16], 'little'); j = json.loads(b[20:20+n]); hit = [q for q in j['nodes'] if q.get('name') == node]
    for q in hit: q.setdefault('extras', {}).update(kv)
    s = json.dumps(j, separators=(',', ':')).encode(); s += b' '*(-len(s) % 4); rest = b[20+n:]; open(path, 'wb').write(b[:8] + (20+len(s)+len(rest)).to_bytes(4, 'little') + len(s).to_bytes(4, 'little') + b'JSON' + s + rest); return len(hit)


def small(sp):
    out = []; top = lambda x: prof(sp['chassis']['top'], [x])[0]
    # pitot mast: raked stem with a forward pointing tube on top
    out += [Patch('pitot_stem', sweep(A([(-88, 0, top(-88)-6), (-96, 0, 700), (-100, 0, 822)]), superellipse(2.7, 12, 2, 12), up=(1, 0, 0), scale=[1.6, 1, .8]), 'M_CarbonMatte', chart=32., lod=1), Patch('pitot_tube', tube([(-176, 0, 828), (-92, 0, 826)], 4.2, 8), 'M_Metal', lod=0)]
    # camera bar with blunt ends and three tapered masts (close front three-quarter and rear photos)
    Y = A([-127, -125, -119, 0, 119, 125, 127]); out.append(Patch('tcam_bar', sweep(np.column_stack([0*Y + 1940, Y, 0*Y + 1092]), superellipse(77, 18.5, 2.35, 40), scale=[.93, .98, 1, 1, 1, .98, .93], caps=True), 'M_TCam', 'tcam_housing', chart='unit', tol=.5))
    for y, x in ((-47, 1905), (-23, 1952), (42, 1912)): out.append(Patch(f'tcam_mast{y}', sweep(A([(x-2, y, 1104), (x+2, y, 1122), (x+9, y, 1146)]), superellipse(7, 18, 2.6, 14), up=(1, 0, 0), scale=[1.15, .85, .48], caps=True), 'M_CarbonMatte', 'tcam_housing', chart=32., lod=1))
    # small brackets in the slot between the second element and the outer flap (front telephoto)
    for y, x, z0, z1 in ((327, -806, 142, 170), (369, -789, 144, 174), (418, -771, 146, 179), (463, -752, 148, 182), (509, -728, 151, 184)): out += [q for q in [Patch(f'fw_pin{y}_L', rbox((16, 5, z1-z0), 1.5) + [x, y, (z0+z1)/2], 'M_Metal', lod=0)] for q in (q, q.mirror())]
    # small yellow loop on the edge of the chassis above the front wishbone (front and three-quarter photos)
    a = np.linspace(0, 2*np.pi, 17); L = A([-178, 134, 571]) + np.outer(np.cos(a)*10, [.9, .1, -.42]) + np.outer(np.sin(a)*7, [.1, -.7, .7]); p = Patch('tie_loop_L', tube(L, 1.7, 6), 'M_Livery', part='tie_loop_L', lod=0); out += [p, p.mirror()]
    # horn winglets beside the airbox
    t = np.linspace(0, 1, 14); X = 1845 + 265*t; M = np.stack([np.column_stack([X + 26*k, 72 + (88*np.sin(np.pi*np.clip(t*.75+.25, 0, 1))**.6)*k, 1000 - 4*k + 7*t]) for k in np.linspace(0, 1, 6)], 1)
    p = Patch('horn_L', plate(M, 4), 'M_CarbonMatte', chart=32., lod=0); out += [p, p.mirror()]
    # label panel on the crash structure, 1 mm proud of it
    G = np.stack([np.column_stack([np.full(3, x), np.full(3, y), [414, 362, 310]]) for x, y in ((3975, 59.4), (4052, 58.4), (4130, 57.4))]); p = Patch('tail_label_L', G, 'M_Livery', part='tail_label_L', lod=1, out=(4052, 0, 360)); out += [p, p.mirror()]
    G = np.stack([np.column_stack([np.full(3, x), [y-1.5, y+.8, y-1.5], [95, 85, 75]]) for x, y in ((2292, 763), (2403, 759.5), (2518, 754.5))]); p = Patch('edge_label_L', G, 'M_Livery', part='edge_label_L', lod=1, out=(2400, 0, 85)); out += [p, p.mirror()]
    # plate behind the rear light, 108 x 150 mm (side photo for the height, rear three-quarter photo for the width)
    s = rbox2(108, 150, 22, 8); q = np.array([0, .5, 1]); P = np.stack([np.column_stack([np.full(len(s), 4160.9), s[:, 0]*k, 360 + s[:, 1]*k]) for k in q], 1); out.append(Patch('light_plate', P, 'M_Livery', part='light_plate', lod=1, out=(0, 0, 360)))
    # dark brackets in the upper corners of the rear wing, seen from the front
    G = np.stack([np.column_stack([np.full(6, 3786 + 22*k), np.linspace(562, w, 6), np.full(6, z)]) for k, z, w in ((0, 927, 531), (.2, 908, 529), (.5, 893, 520), (.8, 880, 503), (1, 866, 478))]); p = Patch('rw_corner_L', plate(G, 6), 'M_Livery', part='rw_corner_L', lod=1, out='auto'); out += [p, p.mirror()]
    # rear wing pylons: broad, thin blades that converge towards the exhaust (triangulated in the close front three-quarter photo, half spacing checked in the rear photo)
    z = np.linspace(808, 524, 24); f, r, y = (prof(L, z) for L in ([[524, 3571], [545, 3576], [600, 3600], [640, 3612], [680, 3623], [720, 3628], [760, 3634], [808, 3618]], [[524, 3738], [560, 3747], [600, 3758], [640, 3774], [680, 3796], [720, 3818], [745, 3838], [770, 3856], [808, 3858]], [[524, 70], [560, 78], [600, 84], [640, 93], [680, 100], [720, 103], [760, 105], [808, 110]]))
    q = np.concatenate([[0, .02, .06, .14], np.linspace(.26, 1, 8)]); M = np.stack([np.column_stack([f + (r-f)*k, y, z]) for k in q], 1); p = Patch('rw_pylon_L', plate(M, 15, taper=np.ones((24, 1))*np.interp(q, [0, .03, .1, .4, .8, 1], [.3, .7, .95, 1, .6, .2])), 'M_Carbon', chart=32., tol=.8); out += [p, p.mirror()]
    # rear wing actuator: a deep, narrow pod with a round nose, on a short broad leg, with the thin line behind it
    R = [(3586, 958, 954, 6), (3589, 972, 943, 13), (3600, 984, 931, 18), (3622, 990, 922, 21), (3660, 993, 911, 22), (3700, 994, 899, 22), (3740, 993, 887, 22), (3790, 993, 877, 22), (3860, 991, 869, 21), (3924, 989, 863, 20), (3931, 986, 866, 17)]
    P = np.stack([np.column_stack([np.full(len(s), x), s[:, 0], (a+b)/2 + s[:, 1]]) for x, a, b, w in R for s in [rbox2(2*w, a-b, min(w*.72, (a-b)*.48), 5)]]); P = np.concatenate([np.repeat(P[:1].mean(1, keepdims=True), P.shape[1], 1), P, np.repeat(P[-1:].mean(1, keepdims=True), P.shape[1], 1)]); out.append(Patch('rw_actuator', P, 'M_CarbonMatte', chart=32., part='rw_actuator', lod=1))
    out.append(Patch('rw_actuator_leg', sweep(A([(3752, 0, 818), (3752, 0, 852), (3752, 0, 902)]), superellipse(10, 42, 2.4, 18), up=(1, 0, 0), scale=[1.2, 1, 1.1]), 'M_CarbonMatte', chart=32., lod=1))
    out.append(Patch('rw_actuator_rod', tube([(3930, 8, 980), (3948, 10, 930), (3935, 14, 872)], 2.6, 8), 'M_CarbonMatte', chart=32., lod=0))
    for s in (-1, 1): out.append(Patch(f'rw_pivot{s}', plate(np.stack([np.column_stack([np.linspace(3806 + 6*k, 3866 - 12*k, 5), np.full(5, s*158.), np.full(5, 836 + 30*k)]) for k in (0, .5, 1)], 1), 9), 'M_CarbonMatte', chart=32., lod=0))      # flap brackets on the main plane
    # upright vane flap ahead of the rear tyre
    X = np.linspace(2890, 3035, 12); M = np.stack([np.column_stack([X, 640 + 34*k + 26*np.linspace(0, 1, 12)**2, 110 + 120*k*np.linspace(.35, 1, 12)]) for k in np.linspace(0, 1, 6)], 1); p = Patch('dog_ear_L', plate(M, 5), 'M_Carbon', chart=32., lod=1); out += [p, p.mirror()]
    return out


EXTRA = [vanes, hood, stalk, base, endplate, footplate, pylons, shingles, fairings, small]

if __name__ == '__main__':
    car = build.Car(S, override={'fin': fin}, extra=EXTRA, post=shape, wheel=wheel)
    OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True); car.save_atlas(os.path.join(OUT, 'atlas.npz')); O = OUT
    maps = {'M_Livery': f'{O}/alpine_10_livery_1k.webp', 'M_Livery_orm': f'{OUT}/livery_orm.webp', 'M_Helmet': f'{O}/alpine_10_helmet.webp'}; maps = {k: v for k, v in maps.items() if os.path.exists(v)}
    for lod in map(int, (build.argv() or ['0,1,2'])[0].split(',')): car.export(lod, path=f'{OUT}/alpine_lod{lod}.glb', maps=maps); patch_extras(f'{OUT}/alpine_lod{lod}.glb', 'cam_tcam', yawDeg=-.9)
    car.manifest({'10': {'tcam': 'black', 'helmet': 'alpine_10_helmet.webp'}, '43': {'tcam': 'yellow', 'helmet': 'alpine_43_helmet.webp'}},
                 sources=['research/cars/alpine/dossier.md', 'Las Vegas 2026 photos and broadcast stills listed in research/cars/alpine/photos/photos.csv', 'research/cars/regs/regs2026.json'],
                 approximations=['Dimensions scaled from photos with solved cameras, about 10 to 25 mm', 'Underfloor, inner ducts and rear suspension pick-up points estimated', 'Flap angles in straight mode estimated from one photo', 'Front wing heights from one front photo, positions along the car from one overhead photo, about 25 mm', 'Plan width of the cockpit surround and of the side boards estimated', 'The wide wordmark behind the halo foot and the plate on the halo centre are drawn from unclear photos', 'Sides of the helmets that no photo shows are mirrored', 'Both drivers wear pink gloves; only Colapinto\'s are clear in a picture'], path=f'{OUT}/alpine.json')
    print(car.size(), 'atlas', round(car.atlas_mm), 'mm')
