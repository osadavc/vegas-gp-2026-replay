"""Ferrari SF-26, Las Vegas 2026. tools/bl blender/cars/ferrari/build.py [-- 0,1,2]
All numbers are design-frame mm (x rearward from the front axle, y left, z up), sources and errors in research/cars/ferrari/spec.json and dossier.md."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from f1base import spec, build, bodywork as B, running as R, cockpit as C
from f1base.geom import *
from f1base import materials

materials.T['M_Nut_L'], materials.T['M_Nut_R'] = ((.13, .016, .014), .9, .3, .4, .1, {}), ((.014, .085, .03), .9, .3, .4, .1, {})   # dark steel with a red or green coat
materials.T['M_Exhaust'] = ((.15, .14, .135), 1, .33, 0, 0, {})                     # dark steel in the Las Vegas photos, the shared one is bronze

WB, XC = 3400, 1790
CHASSIS = {
 'tip': {'x': -1207, 'round': 40, 'p': 3.3}, 'x_end': 1851,
 'top': [[-1207, 250], [-1145, 264], [-1077, 288], [-1009, 315], [-941, 343], [-873, 371], [-804, 396], [-736, 421], [-668, 445], [-600, 466], [-531, 486], [-464, 506], [-396, 524], [-267, 556], [-163, 582], [-59, 601],
         [44, 616], [150, 630], [287, 644], [423, 657], [560, 667], [765, 671], [930, 666], [1000, 660], [1080, 648], [1200, 645], [1334, 646], [1396, 651], [1440, 686], [1469, 730], [1498, 748], [1560, 751], [1700, 750], [1851, 747]],
 'bottom': [[-1207, 200], [-1100, 206], [-960, 250], [-800, 300], [-600, 335], [-400, 345], [0, 335], [300, 322], [500, 318], [640, 296], [880, 240], [1200, 150], [1900, 120]],
 'half_width': [[-1207, 74], [-1100, 90], [-1000, 105], [-900, 112], [-800, 117], [-600, 125], [-400, 131], [-200, 142], [-100, 152], [0, 160], [100, 171], [200, 183], [300, 194], [400, 203], [500, 212], [600, 218], [700, 225], [800, 232], [900, 244],
                [1050, 280], [1200, 312], [1300, 342], [1400, 372], [1470, 396], [1560, 408], [1851, 414]],
 'top_width': [[-1207, 52], [-1100, 68], [-900, 86], [-600, 98], [-200, 114], [0, 128], [300, 158], [600, 184], [830, 202], [950, 220], [1050, 246], [1200, 286], [1300, 312], [1400, 336], [1470, 352], [1560, 358], [1851, 362]],
 'bottom_width': [[-1207, 48], [-900, 72], [-600, 78], [-300, 78], [0, 80], [300, 90], [600, 110], [880, 140], [1200, 240], [1900, 300]],
 'waist': [[-1207, .55], [-900, .66], [-600, .72], [0, .78], [600, .8], [1000, .78], [1500, .72], [1900, .72]],
 'r_top': [[-1207, 16], [-900, 18], [-600, 22], [0, 30], [900, 34], [1300, 26], [1900, 24]],
 'crown': [[-1207, 10], [-600, 9], [0, 8], [600, 7], [1000, 5], [1900, 4]],
 'opening': {'x0': 927, 'round': 118, 'half_width': [[927, 180], [1040, 180], [1110, 172], [1215, 160], [1400, 156], [1712, 160]], 'x1': 1712, 'p': 2.4, 'lip': 11, 'liner': 150},
}
# character lines of the sidepods and engine cover, floor to spine. LIP is the sharp lower edge of the red paint
LIP = [[1138, 596, 590], [1196, 642, 540], [1297, 677, 463], [1398, 689, 407], [1499, 695, 355], [1600, 699, 304], [1701, 702, 262], [1802, 701, 244], [1903, 697, 237], [2004, 690, 234], [2105, 674, 238], [2206, 657, 240], [2308, 634, 242], [2410, 607, 243], [2512, 575, 245],
       [2590, 547, 249], [2630, 531, 262], [2667, 517, 279], [2719, 494, 324], [2771, 455, 369], [2826, 378, 418], [2882, 298, 468], [2933, 292, 492], [3087, 291, 496], [3365, 288, 502]]
LOWER = {
 'base': [[1030, 292, 440], [1100, 298, 345], [1200, 312, 225], [1300, 352, 130], [1400, 412, 96], [1500, 482, 88], [1700, 574, 88], [2000, 598, 90], [2300, 552, 93], [2600, 466, 97], [2900, 330, 104], [3150, 285, 114], [3365, 262, 126]],
 'foot': [[1082, 430, 492], [1200, 428, 330], [1300, 446, 226], [1400, 476, 162], [1500, 516, 130], [1700, 594, 114], [2000, 612, 111], [2300, 566, 113], [2600, 480, 119], [2900, 318, 134], [3150, 266, 150], [3365, 246, 166]],
 'under': [[1124, 548, 550], [1200, 536, 448], [1300, 526, 344], [1400, 530, 276], [1500, 554, 226], [1600, 590, 190], [1700, 618, 168], [1800, 632, 158], [2000, 632, 153], [2300, 586, 153], [2500, 530, 154], [2650, 462, 168], [2800, 346, 210], [2900, 268, 268], [3100, 238, 300], [3365, 224, 330]],
 'tuck': [[1132, 578, 578], [1196, 606, 520], [1297, 634, 440], [1398, 645, 382], [1499, 655, 330], [1600, 664, 284], [1701, 670, 246], [1802, 671, 230], [1903, 667, 224], [2105, 645, 225], [2308, 606, 229], [2512, 547, 232], [2630, 500, 250], [2719, 462, 312], [2771, 422, 356], [2826, 346, 404], [2882, 272, 452], [2933, 266, 476], [3087, 265, 480], [3365, 262, 486]],
}
UPPER = {
 'side_lo': [[1144, 610, 604], [1196, 648, 576], [1297, 683, 526], [1398, 695, 478], [1500, 700, 430], [1600, 705, 384], [1700, 708, 344], [1800, 707, 320], [2000, 697, 302], [2300, 641, 300], [2500, 582, 302], [2615, 541, 312], [2700, 505, 350], [2771, 463, 398], [2826, 384, 440], [2882, 301, 482], [2950, 296, 504], [3365, 294, 511]],
 'pod_side': [[1148, 616, 620], [1200, 652, 608], [1300, 685, 582], [1400, 697, 545], [1500, 703, 502], [1600, 707, 460], [1700, 710, 425], [1800, 709, 400], [1900, 705, 386], [2000, 698, 378], [2100, 682, 372], [2300, 642, 367], [2500, 583, 368], [2600, 545, 376], [2700, 500, 402], [2750, 464, 424], [2800, 396, 454], [2840, 322, 484], [2880, 300, 504], [2960, 298, 516], [3365, 298, 520]],
 'pod_edge': [[1128, 592, 648], [1200, 630, 662], [1300, 652, 654], [1400, 668, 641], [1457, 670, 628], [1500, 671, 618], [1600, 671, 594], [1700, 667, 570], [1800, 658, 545], [1900, 646, 522], [2000, 629, 502], [2100, 606, 487], [2300, 556, 464], [2500, 496, 452], [2600, 456, 455], [2700, 408, 468], [2800, 342, 494], [2860, 306, 510], [3000, 302, 511], [3365, 290, 506]],
 'pod_top': [[1062, 500, 662], [1200, 555, 680], [1300, 566, 680], [1400, 576, 668], [1500, 582, 652], [1600, 583, 632], [1700, 578, 611], [1800, 568, 592], [1900, 554, 576], [2000, 535, 564], [2100, 510, 555], [2300, 444, 541], [2500, 384, 527], [2600, 346, 520], [2700, 318, 519], [2800, 310, 520], [2900, 305, 521], [3100, 300, 520], [3365, 289, 513]],
 'pod_in': [[905, 262, 642], [1000, 330, 656], [1100, 385, 662], [1200, 424, 666], [1300, 460, 664], [1400, 484, 656], [1500, 498, 642], [1700, 496, 614], [1900, 472, 596], [2100, 430, 584], [2300, 382, 574], [2400, 357, 562], [2500, 338, 548], [2600, 322, 538], [2700, 310, 532], [2800, 307, 530], [2900, 304, 531], [3100, 299, 530], [3365, 287, 519]],
 'split': [[930, 236, 652], [1050, 272, 646], [1200, 330, 642], [1400, 384, 638], [1570, 408, 634], [1700, 412, 630], [1851, 410, 624], [1950, 392, 617], [2040, 368, 612], [2100, 352, 609], [2200, 334, 608], [2300, 318, 600], [2400, 310, 588], [2500, 308, 574], [2600, 304, 560], [2700, 302, 550], [2800, 302, 546], [2900, 300, 546], [3100, 295, 543], [3365, 284, 527]],
}
# upper lines: x, y, z from the roll hoop rearwards. Ahead of it they lie on the survival cell skin (at the given height below its top)
COVER = {
 'valley':     (0, [[1792, 380, 650], [1851, 378, 648], [1950, 356, 654], [2040, 322, 642], [2100, 312, 637], [2240, 303, 631], [2360, 301, 626], [2480, 299, 618], [2600, 296, 603], [2700, 294, 590], [2800, 295, 580], [2900, 296, 573], [3085, 290, 562], [3352, 279, 536]]),
 'haunch':     (0, [[1792, 332, 741], [1851, 330, 740], [1950, 306, 731], [2040, 285, 722], [2100, 276, 715], [2240, 268, 702], [2360, 266, 691], [2480, 263, 681], [2600, 257, 658], [2700, 253, 640], [2800, 249, 625], [2900, 245, 611], [3085, 238, 592], [3352, 232, 560]]),        # outer edge of the deck
 'deck':       (0, [[1792, 220, 752], [1851, 218, 751], [1950, 206, 744], [2040, 194, 735], [2100, 188, 728], [2240, 178, 715], [2360, 170, 704], [2480, 163, 694], [2600, 154, 676], [2700, 148, 657], [2800, 142, 641], [2900, 136, 627], [3085, 126, 604], [3352, 114, 566]]),
 'flank':      (0, [[1791, 134, 770], [1950, 134, 779], [2017, 131, 778], [2100, 126, 770], [2240, 114, 757], [2360, 100, 747], [2480, 86, 738], [2600, 72, 722], [2700, 64, 706], [2800, 60, 690], [2900, 58, 675], [3085, 60, 648], [3330, 70, 603]]),
 'fillet':     (0, [[1791, 97, 806], [1950, 101, 814], [2040, 101, 812], [2100, 98, 808], [2240, 87, 800], [2360, 72, 799], [2480, 53, 799], [2600, 33, 790], [2700, 26, 772], [2800, 22, 754], [2900, 21, 736], [3085, 20, 704], [3312, 24, 650]]),
 'cover_hi':   (0, [[1790, 90, 856], [1950, 92, 857], [2100, 90, 860], [2240, 82, 866], [2345, 71, 876], [2450, 51, 882], [2520, 37, 884], [2600, 22, 882], [2700, 14, 876], [2800, 11, 866], [3000, 10, 840], [3280, 10, 772]]),
 'spine_side': (0, [[1790, 62, 944], [1950, 63, 946], [2100, 60, 946], [2240, 50, 944], [2360, 38, 940], [2450, 28, 936], [2520, 21, 930], [2600, 14, 920], [2700, 11, 908], [2800, 10, 896], [3000, 9, 872], [3264, 9, 832]]),
 'spine_edge': (0, [[1789, 40, 994], [1950, 41, 996], [2100, 38, 994], [2240, 32, 990], [2360, 24, 984], [2450, 18, 976], [2520, 14, 964], [2600, 11, 950], [2700, 9.5, 932], [2800, 9, 916], [2900, 9, 902], [3083, 9, 884], [3256, 9, 862]]),
 'spine':      (0, [[1789, 0, 1004], [1950, 0, 1007], [2100, 0, 1003], [2240, 0, 999], [2360, 0, 993], [2450, 0, 984], [2520, 0, 971], [2600, 0, 956], [2700, 0, 938], [2800, 0, 922], [2880, 0, 910], [2947, 0, 903], [3083, 0, 890], [3252, 0, 870]]),
}
FW = {
 'elements': [
  [[0, -1245, 97, 365, 1.5, .085, .05], [115, -1231, 102, 371, 2, .085, .06], [200, -1208, 112, 361, 2.5, .085, .07], [300, -1171, 137, 336, 2.5, .085, .07], [400, -1129, 148, 312, 3, .085, .07], [500, -1089, 163, 290, 2.5, .085, .06], [600, -1045, 176, 265, 1, .085, .06], [646, -1022, 180, 248, .5, .085, .05]],
  [[112, -922, 126, 107, 6, .09, .05], [170, -905, 131, 113, 7.5, .09, .055], [232, -883, 140, 121, 10, .085, .06], [300, -866, 151, 139, 12.5, .08, .07], [430, -837, 172, 171, 10.5, .075, .07], [560, -799, 181, 187, 6, .07, .06], [618, -784, 183, 193, 5, .07, .06]],
  [[118, -826, 158, 106, 13, .08, .06], [180, -799, 175, 121, 15, .078, .065], [250, -765, 190, 141, 16, .075, .07], [330, -724, 204, 154, 17, .07, .08], [420, -683, 212, 152, 17, .07, .08], [500, -645, 215, 138, 15.5, .07, .07], [592, -610, 214, 113, 11, .07, .06]]],
 'moving': [1, 2], 'hinge': [[112, -862, 136], [618, -778, 184]], 'open_deg': -17, 'hangers': [], 'pylon': {'y': 118, 'x': [-1196, -962], 'thick': 28, 'top_y': 92},
 'endplate': {'side': [[-1046, 98, 172], [-1036, 97, 220], [-1000, 96, 280], [-900, 95, 335], [-770, 95, 388], [-650, 95, 372], [-600, 95, 352], [-505, 98, 350], [-486, 102, 284], [-458, 108, 188], [-436, 114, 140]], 'y': [[-1046, 652], [-900, 648], [-750, 645], [-600, 650], [-436, 660]], 'flare': 0, 'thick': 10},
 'footplate': {'plan': [[-1012, 690], [-960, 800], [-880, 890], [-700, 898], [-520, 898], [-380, 896]], 'z': [[-1012, 100], [-800, 95], [-600, 95], [-460, 100], [-380, 112]], 'arch': 20, 'lip': 26, 'thick': 9},
 'diveplane': None, 'strakes': [],
}
RW = {                                                                          # x from the rear axle
 'elements': [
  [[-573, 169, 868, 290, 1, .09, .05], [-440, 169, 847, 304, 4, .10, .065], [-300, 169, 833, 292, 5, .10, .08], [-150, 169, 813, 262, 4, .10, .08], [0, 169, 809, 254, 4, .10, .08], [150, 169, 813, 262, 4, .10, .08], [300, 169, 833, 292, 5, .10, .08], [440, 169, 847, 304, 4, .10, .065], [573, 169, 868, 290, 1, .09, .05]],
  [[-573, 494, 852, 108, 26, .08, .05], [-440, 489, 842, 116, 27, .08, .06], [-200, 470, 806, 142, 29, .08, .08], [0, 462, 796, 150, 29.5, .08, .08], [200, 470, 806, 142, 29, .08, .08], [440, 489, 842, 116, 27, .08, .06], [573, 494, 852, 108, 26, .08, .05]],
  [[-573, 584, 898, 65, 36, .08, .03], [-440, 584, 892, 68, 39, .08, .04], [0, 586, 865, 86, 53, .07, .04], [440, 584, 892, 68, 39, .08, .04], [573, 584, 898, 65, 36, .08, .03]]],
 'flap_y': 530, 'hinge': [575, 911], 'open_deg': -200, 'gurney': 0,
 'endplate': {'rows': [[935, 573, 184, 744], [928, 573, 171, 746], [900, 573, 169, 746], [860, 573, 170, 746], [760, 573, 175, 746], [720, 568, 190, 730], [690, 553, 204, 712], [624, 493, 219, 688], [562, 432, 239, 665], [509, 382, 291, 647], [467, 362, 327, 636], [415, 354, 374, 619], [396, 352, 392, 612]], 'thick': 11, 'flare': 0},
 'pylons': {'y': 91, 'foot': [215, 330, 500], 'top': [200, 360, 800], 'thick': 13, 'lean': 0}, 'actuator': None, 'brace': [430, 380, 92, 22],
}
S = spec.merge(spec.DEFAULT, {
 'team': 'ferrari', 'name': 'Ferrari SF-26', 'wheelbase': WB, 'xc': XC, 'chassis': CHASSIS, 'front_wing': FW, 'rear_wing': RW,
 'airbox': {'stations': [[1793, 1007, 850, 61, 90], [1840, 1012, 850, 65, 94], [1950, 1011, 851, 66, 94], [2060, 1008, 853, 64, 92], [2160, 996, 860, 52, 84], [2230, 978, 868, 38, 70]], 'rake': -6, 'lip': 7, 'depth': 240, 'splitter': False, 'legs': []},
 'floor': {'edge': [[1080, 300], [1110, 560], [1150, 700], [1230, 745], [1500, 742], [2000, 734], [2300, 726], [3040, 713]], 'edge_curl': 18, 'corner_slots': 5, 'fences': [175, 344], 'exit_z': 294},
 'boards': {'plan': [[655, 872], [830, 886], [1100, 822], [1355, 735]], 'slats': [[[655, 100], [812, 100], [812, 490], [655, 476]], [[818, 150], [1352, 136], [1352, 200], [818, 218]], [[818, 236], [1262, 222], [1222, 284], [818, 300]], [[818, 312], [1160, 300], [1110, 350], [818, 372]]],
            'thick': 9, 'lean': 6, 'foot': {'x': [650, 1355], 'width': 130, 'z': 88}, 'posts': [1190], 'brace': [[690, 866, 396], [690, 214, 352]], 'vanes': 4},
 'tail': {'exhaust': {'r': 46, 'z': 496, 'x0': -150, 'x1': 395}, 'box': [[-260, 150, 105, 470], [-40, 132, 118, 452], [150, 96, 180, 440], [330, 72, 246, 436], [452, 58, 268, 420], [752, 51, 273, 415]]},
 'mirrors': {'x_dx': [-820, -748], 'y': [482, 680], 'z': [707, 771], 'sweep': 58, 'stalk': [[-812, 268, 640], [-800, 380, 668], [-782, 500, 700]], 'rear_stay': [[-738, 536, 706], [-726, 540, 664]]},
 'suspension': {
  'front': {'type': 'push', 'arms': {
   'upper': {'out': [42, 586, 545], 'in': [[-88, 150, 588], [95, 172, 592]], 'chord': 92, 'thick': 27}, 'lower': {'out': [30, 590, 315], 'in': [[-60, 86, 352], [230, 96, 332]], 'chord': 80, 'thick': 25},
   'rod': {'out': [14, 570, 420], 'in': [[60, 156, 562]], 'chord': 48, 'thick': 21}, 'track': {'out': [-60, 584, 365], 'in': [[-96, 100, 385]], 'chord': 54, 'thick': 20}}},
  'rear': {'type': 'push', 'arms': {
   'upper': {'out': [-10, 512, 530], 'in': [[-250, 262, 492], [140, 48, 498]], 'chord': 92, 'thick': 28}, 'lower': {'out': [0, 520, 226], 'in': [[-250, 135, 250], [110, 60, 256]], 'chord': 92, 'thick': 27},
   'rod': {'out': [-6, 500, 260], 'in': [[-120, 108, 452]], 'chord': 48, 'thick': 20}, 'track': {'out': [128, 510, 290], 'in': [[150, 60, 300]], 'chord': 52, 'thick': 18}, 'shaft': {'out': [0, 520, 355], 'in': [[-20, 60, 345]], 'chord': 64, 'thick': 40}}}},
 'cockpit': {'helmet_dx': [-246, 0, 737], 'helmet_scale': 1.08, 'eye_dx': [-326, 0, 742]},
 'details': {'tcam': {'x_dx': 115, 'z': 1094, 'size': [155, 258, 34], 'post': [1008, 1080], 'lens': [72, 115, 1075], 'pitch': -18, 'fov': 52}, 'pitot': [], 'antennas': [[387, 0, 226], [650, 0, 92]], 'nose_cams': None, 'cam360': [524, 0]},
 'colors': {'primary': '#C8130E', 'secondary': '#F2F2EF', 'accent': '#FFD90F', 'halo': '#141416'},
 'chart_scale': {'rw_endplate_L': 1.35, 'rw_endplate_R': 1.35, 'halo': 1.3, 'board_L': .6, 'board_R': .6, 'fw_footplate_L': .5, 'fw_footplate_R': .5, 'headrest': .6},
})


# ------------------------------------------------------------------ sidepods and engine cover
def skin_y(c, x, dz, inset=5.):
    """Half width of the survival cell at `dz` mm below its top edge, pulled a little under the skin."""
    H, _ = B.chassis_half(c, [x]); h = H[0]; z = h[-1, 2] - dz; i = int(np.argmax(h[:, 1])); k = np.arange(i, len(h)); return float(np.interp(z, h[k, 2], h[k, 1])) - inset, z


def lines():
    """All character lines as arrays; the cover lines get points on the survival cell ahead of the roll hoop."""
    c = S['chassis']; T = {**{k: A(v) for k, v in LOWER.items()}, 'lip': A(LIP), **{k: A(v) for k, v in UPPER.items()}}; drops = ('lip', 'tuck', 'under', 'side_lo', 'pod_side')
    drop17 = lambda k, a: np.column_stack([a[:, :2], a[:, 2] - (17*np.clip((a[:, 0]-2850)/500, 0, 1) if k in drops else 0)])       # launch car stood 36 mm too high at the rear axle
    xs = [930, 1000, 1100, 1200, 1300, 1400, 1460, 1500, 1560, 1650, 1720, 1764, 1777]; drop = {'valley': None, 'haunch': 38, 'deck': 16, 'flank': 14}
    for k, (_, pts) in COVER.items():
        q = []
        for x in xs:
            zs = prof(UPPER['split'], [x])[0, 1]; top = prof(c['top'], [x])[0]
            fr = {'valley': .965, 'haunch': .9, 'deck': .6, 'flank': .42, 'fillet': .32, 'cover_hi': .25, 'spine_side': .17, 'spine_edge': .09, 'spine': 0}[k]; dz = max(top - zs - 8, 6) if k == 'valley' else min(drop[k], max((top-zs)*(.6 if k == 'haunch' else .25), 3)) if k in drop else 16
            y, z = skin_y(c, x, dz, 0); y *= fr; z = min(z, zs + 8) if k == 'valley' else z - 4
            q.append((x, y, z))
        T[k] = np.vstack([q, pts])
    return {k: drop17(k, A(v)) for k, v in T.items()}


def body(sp):
    T = lines(); names = list(T); x0 = min(t[0, 0] for t in T.values()); x1 = max(t[-1, 0] for t in T.values()); X = np.unique(np.concatenate([np.linspace(x0, 1300, 44), np.linspace(1300, 1759, 25), np.linspace(1763, 1809, 20), np.linspace(1815, 1960, 14), np.linspace(1960, x1, 96)])); L0, L1 = 420., 150.
    C = np.empty((len(X), len(names), 3))
    for j, k in enumerate(names):                                              # rows skew from each line's own start and end
        t = T[k]; a, b = t[0, 0], t[-1, 0]; x = X.copy(); f = X < x0 + L0; g = X > x1 - L1
        if a > x0: x[f] = a + (X[f]-x0)*(x0+L0-a)/L0
        if b < x1: x[g] = b - (x1-X[g])*(b-(x1-L1))/L1
        C[:, j, 0] = x; C[:, j, 1:] = pchip(t[:, 0], t[:, 1:], x)
    C[..., 1:] = smooth1(C[..., 1:], 1.2); i = names.index('lip'); lo = np.stack([crom(c, 34) for c in C[:, :i+1]]); up = np.stack([crom(c, 10, even=False) for c in C[:, i:]]); up = smooth1(up, .8, axis=1); up[:, -1, 1] = 0
    F = full_section(up); nv = up.shape[1]; skip = np.zeros((len(X)-1, F.shape[1]-1), bool); fr = up[:-1, -1, 0] < 1763; j = 10*(names.index('haunch') - i) + 4; skip[fr, j:2*(nv-1)-j] = True           # the survival cell is the skin ahead of the roll hoop
    j = 10*(names.index('flank') - i) + 2; wall = np.where((up[:-1, -1, 0] > 1769) & (up[:-1, -1, 0] < 1795))[0]; skip[wall[0]:wall[-1]+1, j:2*(nv-1)-j] = True      # the roll hoop stays open
    m = (F[:-1, :-1] + F[1:, 1:])/2; ab = A(S['airbox']['stations']); skip |= (m[..., 0] > 1790) & (m[..., 0] < 2110) & (m[..., 2] > 858) & (abs(m[..., 1]) < .9*np.interp(m[..., 0], ab[:, 0], ab[:, 3]) - .32*(m[..., 2]-850).clip(0)*.6)       # hidden inside the air inlet
    out = [Patch('body', F, 'M_Livery', part='body', out=[2300, 0, 300], tol=.75, keep_v=(nv-1,), skip=skip)]; both = B.both; both(out, Patch('undercut_L', lo, 'M_Carbon', chart=32., tol=.9, out=[2000, 0, 330]))
    sg = -1 if B._inward(up) else 1; k = int(np.argmin(np.linalg.norm(up[0] - T['pod_in'][0], axis=1))); a = rolled_edge(up[:, :k+1], 'u0', 10, 0, n=7, inset=sg); b = rolled_edge(lo, 'u0', 10, 0, n=7, inset=sg)
    both(out, Patch('inlet_lip_L', a, 'M_Livery', part='body', out=[1500, 330, 520], tol=.7), Patch('inlet_lip_low_L', b, 'M_Carbon', chart=32., out=[1500, 330, 520], tol=.8, lod=1))
    E = np.vstack([b[-1], a[-1][1:]]); c0 = E.mean(0); D = [E]
    for q in (.12, .4, .8): D.append(E + (c0 - E)*[0, .10*q, .16*q] + A([340*q + 60*(q > .1), 0, 0]))
    m = D[-1].copy(); m[:, 0] = m[:, 0].mean()*.5 + m[:, 0]*.5; D[-1] = m
    core = Patch('inlet_core_L', ruled(m, np.repeat(m.mean(0)[None], len(m), 0), 3), 'M_Radiator', chart=40., out=[9000, 330, 450], tol=3., lod=1)
    both(out, Patch('inlet_duct_L', np.stack(D), 'M_Duct', out='in', tol=2., lod=1), core)
    H = np.concatenate([lo, up[:, 1:]], 1); both(out, Patch('tail_lip_L', rolled_edge(H, 'u1', 4, 55, n=4, inset=sg), 'M_CarbonMatte', tol=1.5, double=True)); return out


def fin(sp):
    """The five small steps on top of the engine cover."""
    x, z = [2290, 2420], [992., 994.5]
    for a, z0, z1 in ((2493, 995, 978), (2589, 978, 963), (2682, 963, 945), (2776, 945, 931), (2866, 931, 913)): x += [a, a+1.5]; z += [z0, z1]
    x += [2905]; z += [906.]; X = np.unique(np.concatenate([x, np.linspace(2290, 2905, 25)])); Z = np.interp(X, x, z); lo = prof(COVER['spine'][1], X)[:, 1] - 26
    th = np.interp(X, [2290, 2440, 2540, 2700, 2905], [30, 32, 24, 18, 15])[:, None]*np.ones((1, 8)); return [Patch('fin', plate(np.stack([np.column_stack([X, 0*X, lo + (Z-lo)*k]) for k in np.linspace(0, 1, 8)], 1), th), 'M_Livery', part='fin', tol=.5)]


# ------------------------------------------------------------------ wings
def front_wing(sp):
    out = [p for p in R.front_wing(sp) if not p.name.startswith(('fw_endplate', 'fw_footplate', 'fw_pylon'))]; both = B.both
    # endplate: outline (x, z) of the front and top edge and of the rear edge; it leans inwards with height and its front and top edge roll outwards
    O = A([(-1045, 112), (-1044, 150), (-1043.5, 195), (-1032, 226), (-1005, 262), (-950, 294), (-900, 315), (-850, 335), (-808, 351), (-775, 362), (-745, 370), (-715, 377), (-690, 380), (-668, 379), (-650, 372), (-636, 363), (-625, 358), (-484, 356), (-479, 300), (-470, 242), (-450, 191), (-430, 141), (-424, 108)])          # both endplates triangulated in one photo
    X = np.unique(np.concatenate([-1045 + 42*np.linspace(0, 1, 12)**1.5, np.linspace(-1003, -740, 19), np.linspace(-728, -618, 12), np.linspace(-592, -486, 5), [-484, -483, -481, -479, -475, -470, -460, -450, -440, -430, -424]])); hi = np.interp(X, O[:, 0], O[:, 1]); hi[11:-11] = smooth1(np.interp(X, O[:, 0], O[:, 1])[:, None], 1.)[11:-11, 0]
    yt = prof([(-1045, 657), (-1005, 640), (-936, 612), (-870, 598), (-808, 594), (-760, 600), (-714, 614), (-660, 631), (-627, 637), (-478, 635), (-424, 652)], X); lo = np.full(len(X), 98.); w = 30.; q = np.concatenate([w*np.linspace(0, 1, 9)**1.25, np.linspace(w, 1000, 14)[1:]])
    rows = []
    for k, sk in enumerate(q):
        z = np.where(sk <= w, hi - sk*np.minimum(1, (hi-lo)/2/w), 0); u = (sk-w)/(1000-w); m = hi - w*np.minimum(1, (hi-lo)/2/w); z = np.where(sk <= w, z, m + (lo-m)*u)
        y = 656 + (yt-656)*np.clip((z-lo)/np.maximum(hi-lo, 1), 0, 1)**1.25; F_ = O[:16]; a_, b_ = F_[:-1], F_[1:]; P2 = np.column_stack([X, z])[:, None]; t = np.clip(((P2-a_)*(b_-a_)).sum(-1)/((b_-a_)**2).sum(-1), 0, 1); dist = np.linalg.norm(P2 - a_ - t[..., None]*(b_-a_), axis=-1).min(1)
        rows.append(np.column_stack([X, y + 23*(1 - np.sqrt(1 - np.clip(1-dist/w, 0, 1)**2))*np.clip((-630-X)/40, 0, 1), z]))
    both(out, Patch('fw_endplate_L', plate(np.stack(rows[::-1], 1), 8), 'M_Livery', part='fw_endplate_L', tol=.5))
    # footplate: flat next to the endplate, then an arch whose outer side drops below the flat; the front edge runs obliquely backwards
    Y = np.array([656, 672, 690, 720, 750, 765, 778, 790, 802, 814, 826, 836, 846, 856, 866, 875, 883, 890, 896, 900.]); xf = np.interp(Y, [656, 700, 842, 880, 890, 896, 900], [-1031, -1022, -981, -970, -964, -955, -940]); T = np.linspace(0, 1, 30)
    zf = prof([(656, 110), (690, 111), (760, 113), (785, 117), (815, 130), (843, 139), (860, 136), (878, 122), (892, 102), (900, 86)], Y); zr = prof([(656, 108), (770, 111), (810, 119), (840, 130), (868, 137), (884, 130), (895, 112), (900, 97)], Y); g = np.clip((T-.55)/.45, 0, 1)
    P = np.stack([np.column_stack([xf + (-386-xf)*t, Y, zf + (zr-zf)*(3*h*h-2*h**3) + (6*t if t < .5 else 3)*0]) for t, h in zip(T, g)]); both(out, Patch('fw_footplate_L', plate(P, 7), 'M_Livery', part='fw_footplate_L', tol=.5))
    # curved nose pylons: from the nose sides outwards and down to the main plane
    c = sp['chassis']; U = np.linspace(-1196, -950, 18); hw = prof(c['half_width'], U); zt = prof(c['bottom'], U) + .45*(prof(c['top'], U) - prof(c['bottom'], U)); m = A(sp['front_wing']['elements'][0]); zb = pchip(m[:, 0], m[:, 1:], [128])[0][1] + 10 + 0*U
    N = np.stack([crom([(x, h - 5, a), (x + 6, h + 10, a - (a-b)*.33), (x + 12, 126, a - (a-b)*.72), (x + 16, 134, b)], 14) for x, h, a, b in zip(U, hw, zt, zb)]); th = 15*np.sqrt(np.clip(np.sin(np.linspace(.08, np.pi*.95, 18)), .06, 1))[:, None]*np.ones((1, N.shape[1]))
    B.both(out, Patch('fw_pylon_L', plate(N, th), 'M_Carbon', chart=32., tol=.7, lod=1))
    # thin vane that stands out from the outer face of the endplate, almost as wide as the footplate; corners rounded, tip curled down
    K = np.linspace(0, 1, 22); fr = np.interp(K, [0, 1], [-884, -872]) + 34*(1 - np.sqrt(1 - np.clip((K-.84)/.16, 0, 1)**2)); re = np.interp(K, [0, .5, 1], [-742, -704, -672]) - 46*(1 - np.sqrt(1 - np.clip((K-.78)/.22, 0, 1)**2)); T = np.linspace(0, 1, 18)
    rows = np.stack([np.column_stack([a + (b-a)*T, np.full(18, 0.) + 636 + 218*k, 268 - 4*k - 12*np.clip((k-.8)/.2, 0, 1)**2 - 24*T**1.4]) for a, b, k in zip(fr, re, K)], 1); rows[:, 0, 1] = prof([(-900, 618), (-742, 622), (-600, 630)], rows[:, 0, 0])
    both(out, Patch('fw_diveplane_L', plate(rows, 5), 'M_Livery', part='fw_diveplane_L', tol=.6, lod=1))
    # upright fin and tyre camera on the footplate, adjuster rod of the flaps
    a, b = np.linspace(0, 1, 14), np.linspace(0, 1, 6); F_ = np.stack([np.column_stack([-881 + 190*a + 5*k, 747 + 54*a**1.2, 111 + 6*a + (50 + 14*a)*k]) for k in b], 1)
    both(out, Patch('fw_foot_fin_L', plate(F_, 4), 'M_CarbonMatte', chart=32., lod=1, tol=.8), Patch('fw_tyre_cam_L', revolve([(-15, 0), (-15, 9), (-11, 13), (9, 13), (14, 9), (14, 0)], 17, axis='x') + [-664, 726, 128], 'M_CarbonMatte', chart=32., lod=0))
    both(out, Patch('fw_adjuster_L', sweep(A([(-560, 474, 262), (-600, 474, 240), (-690, 474, 196)]), superellipse(5, 5, 2, 10), up=(0, 1, 0)), 'M_CarbonMatte', 'fw_flap_L', chart=32., lod=0), Patch('fw_adjuster_foot_L', rbox((36, 26, 14), 3) + [-690, 474, 190], 'M_CarbonMatte', 'fw_flap_L', chart=32., lod=0), Patch('fw_adjuster_head_L', rbox((26, 20, 18), 5) + [-566, 474, 256], 'M_CarbonMatte', 'fw_flap_L', chart=32., lod=0)); return out


def wheel(sp, axle='front', side='L'):
    """Front: black disc with a flat outer band and a recessed, slightly dished middle. Rear: black outer ring, eight thin spokes behind it. Both: yellow ring around the hub, nut deep in its well."""
    W = sp['wheels']; f = axle == 'front'; q = {**sp, 'wheels': {**W, 'spokes': 10 if f else 8, 'spoke_w': 17 if f else 13, 'cover': {'r_in': 76 if f else 168, 'r_out': 226, 'dish': 10, 'style': 'disc' if f else 'ring'}}}; out = R.wheel(q, axle, side); hw = W[axle]['rim_w']/2; a = hw - 44 if f else hw - 58
    for p in out:
        if p.name == 'cover' and f: g = hw - 30; p.P = revolve(rounded([(g-3, 226), (g+4, 222), (g+9, 214), (g+9, 184), (g-9, 177), (g-15, 120), (g-14, 76), (g-24, 74)], [0, 4, 6, 5, 9, 60, 3, 0], 6), 73)
        if p.name == 'nut': p.P = p.P*[.84, 1, .84] - [0, 13, 0]
        if p.name == 'axle_end': p.P = p.P - [0, 9, 0]
    pr = rounded([(a-8, 55), (a+1, 56), (a+1, 65), (a-8, 66)], [0, 1.6, 1.6, 0], 4); out.append(Patch('hub_ring', revolve(pr, 73), 'M_Livery', 'wheel', 'livery', part='hub_ring', cu=True, tol=.6, lod=1)); return out


# ------------------------------------------------------------------ halo, mirrors and boards from calibrated Las Vegas photos
def halo(sp):
    """Tube with its fairing: the ring carries a web towards the front that runs in a V into a wide pillar blade; the legs end in a flat tongue on the deck."""
    I = A([(1134, 0), (1136, 40), (1145, 88), (1172, 135), (1202, 174), (1243, 212), (1297, 244), (1352, 261), (1420, 269), (1489, 272), (1600, 273), (1700, 274), (1779, 276)])          # inner edge in plan view, left half
    s = arclen(I); q = np.unique(np.concatenate([np.linspace(0, s[-1]-60, 62), s[-1] - 60*np.cos(np.linspace(0, np.pi/2, 14))])); C = smooth1(pchip(s, I, q), 1.1); C[0, 1] = 0; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.column_stack([-T[:, 1], T[:, 0]]); N[0] = (-1, 0)
    x, y = C.T; W = prof([(0, 112), (45, 109), (90, 98), (135, 87), (172, 74), (212, 65), (244, 63), (262, 58), (269, 55), (276, 55)], np.maximum.accumulate(y)); e = np.clip((x-1700)/79, 0, 1); end = np.sqrt(np.clip(1-e**2.4, 0, 1))
    zc = prof([(1134, 861), (1172, 859), (1243, 849), (1330, 827), (1420, 806), (1510, 784), (1600, 770), (1655, 763), (1720, 756), (1779, 751)], x); hh = prof([(1134, 29), (1300, 30), (1500, 32), (1600, 31), (1680, 25), (1779, 16)], x); ez = prof([(0, 24), (45, 18), (90, 0), (150, -8), (212, -3), (262, 0), (276, 0)], y); rows = []
    for i in range(len(C)):                                                    # section in (outwards, up): round inner side, small step where the web starts, thin outer edge
        w, h = W[i], hh[i]; f = np.clip((w-64)/26, 0, 1); k = 1-f; b = min(58, w*.7)
        ch = np.interp(y[i], [0, 200, 250, 276], [1, 1, .55, .3]); p = [(0, -h), (0, h - 33*ch), (4 + 36*ch, h), (b*f + w*.62*k, h + .3), (b*f + 3 + w*.62*k, h - 3*f - .1), (w, h*k + ez[i]*f + 5*f), (w, -h*k + (ez[i]-9)*f), (w*.5, -h - 4*f - .2)]; v = rounded(p, [22, 14, 16, 2, 2, 7*f + 20*k, 7*f + 20*k, 30], 6, closed=True); v = np.vstack([v, v[:1]]); m = w/2; v = np.column_stack([m + (v[:, 0]-m)*max(end[i], .02), v[:, 1]*max(end[i], .05)**.6])
        rows.append(np.column_stack([C[i, 0] + N[i, 0]*v[:, 0], C[i, 1] + N[i, 1]*v[:, 0], zc[i] + v[:, 1]]))
    L = np.stack(rows); P = np.concatenate([L[1:][::-1]*[1, -1, 1], L]); ref = Patch('t', P, 'M_Livery', out=[1450, 0, 700]); nn = grid_normals(P); mid = P.mean(1, keepdims=True); nn = nn*(np.sign(((P-mid)*nn).sum()) or 1)
    n = P.shape[1]; c = P[len(P)//2]; g = np.r_[2:8]; o = np.r_[7:n, 1:3]
    out = [Patch('halo_ring_in', P[:, g], 'M_Livery', 'halo', N=nn[:, g], part='halo_in', tol=.45), Patch('halo_ring_out', P[:, o], 'M_Livery', 'halo', N=nn[:, o], part='halo', tol=.45)]
    X = np.concatenate([704 + 40*np.linspace(0, 1, 12)**1.6, np.linspace(752, 872, 12), np.linspace(876, 1088, 32)])
    zt = prof([(704, 666), (712, 673), (772, 731), (833, 788), (884, 834), (915, 860), (945, 878), (985, 887), (1021, 888.5), (1088, 888.5)], X); zb = prof([(704, 645), (872, 645), (880, 672), (899, 718), (925, 750), (965, 780), (1010, 806), (1052, 818), (1088, 826)], X); w = prof([(704, 2), (708, 8), (716, 13), (740, 15), (873, 17), (914, 21), (955, 36), (990, 56), (1010, 74), (1044, 112), (1070, 142), (1088, 160)], X)
    a = np.linspace(0, 2*np.pi, 45) - np.pi/2; S = []
    for x_, t_, b_, w_ in zip(X, zt, zb, w):
        g_ = np.clip((x_-930)/90, 0, 1); ex = 2/(2.1 + .5*g_); u = np.sign(np.cos(a))*abs(np.cos(a))**ex*w_; z = (t_+b_)/2 + np.sign(np.sin(a))*abs(np.sin(a))**ex*(t_-b_)/2; r_ = np.clip(abs(u)/max(w_, 1), 0, 1); ze = 857 + float(np.interp(w_, [0, 45, 90, 150], [24, 18, 0, -8])); s_ = np.sin(a); hi = t_ + (ze+4-t_)*r_**2.4; lo_ = b_ + (ze-6-b_)*r_**1.7; z2 = np.where(s_ >= 0, hi, lo_); S.append(np.column_stack([0*u + x_, u, z*(1-g_) + z2*g_]))
    out.append(Patch('halo_strut', np.stack(S), 'M_Livery', 'halo', part='halo', tol=.5)); return out


def mirrors(sp):
    """Housing with a slanted front that tapers to the outer end, and the red wing shaped arm that carries it."""
    out = []; both = B.both; Y = np.concatenate([[476, 478, 482], np.linspace(490, 660, 18), 696 - 30*np.cos(np.linspace(0, np.pi/2, 9))]); xf = prof([(476, 945), (515, 953), (560, 967), (615, 993), (650, 1019), (675, 1048), (696, 1076)], Y); xr = prof([(476, 1024), (506, 1032), (600, 1059), (670, 1079), (696, 1086)], Y)
    e = np.minimum(np.sqrt(np.clip(1-((Y-666)/30.5).clip(0, 1)**2.6, .02, 1)), np.sqrt(np.clip(1-((484-Y)/8.2).clip(0, 1)**2, .05, 1))); rows = []
    for y, a, b, k in zip(Y, xf, xr, e):
        H = 32*k; v = rounded([(a, -4*k), (a + 24*k, H), (b, H*.97), (b, -H*.97), (a + 20*k, -H)], [12*k, 16*k, 3*k, 3*k, 16*k], 7, closed=True); v = np.vstack([v, v[:1]]); rows.append(np.column_stack([v[:, 0], 0*v[:, 0] + y, 738 + v[:, 1]]))
    P = np.stack(rows); P = np.concatenate([np.repeat(P[:1].mean(1, keepdims=True), P.shape[1], 1), P, np.repeat(P[-1:].mean(1, keepdims=True), P.shape[1], 1)]); both(out, Patch('mirror_body_L', P, 'M_Livery', part='mirror_L', tol=.5))
    yy = np.linspace(676, 490, 11); xg = np.interp(yy, Y, xr) + 1.4; q = np.stack([np.column_stack([xg, yy, 738 + z*np.interp(abs(yy-583), [80, 93], [1, .86])]) for z in (-26, 26)]); both(out, Patch('mirror_glass_L', q, 'M_Mirror', 'mirror_L', R.uv_quad(q, flip=False), lod=0, out=(600, 583, 738), tol=.3))
    Y = np.linspace(203, 505, 28); W = wing(np.column_stack([Y, prof([(203, 937), (400, 943), (505, 952)], Y), prof([(203, 652), (222, 668), (250, 684), (300, 695), (400, 706), (505, 713)], Y), prof([(203, 72), (285, 88), (400, 92), (505, 86)], Y), 0*Y + 1]), n=16, ns=28, t=.15, camber=.01, smooth=0)
    both(out, Patch('mirror_arm_L', W, 'M_Livery', part='mirror_arm_L', tol=.6)); out += [c for c0 in R.end_caps(W, 16, 'mirror_arm') for c in (c0, c0.mirror())]
    C = crom(A([(1046, 548, 716), (1072, 556, 694), (1112, 568, 676), (1158, 579, 664), (1206, 586, 650)]), 20); both(out, Patch('mirror_foot_L', sweep(C, superellipse(1, 1, 2.2, 14), up=(0, 1, 0), scale=np.column_stack([np.interp(np.linspace(0, 1, 20), [0, .3, 1], [17, 12, 13]), np.full(20, 3.2)])), 'M_Livery', part='mirror_foot_L', lod=1, tol=.5)); return out


def boards(sp):
    """Two upright turning vanes, the post behind them, three horizontal slats that shorten upwards, the foot, and the flat strut up to the chassis."""
    out = []; both = B.both; c = dict(mat='M_Carbon', chart=32.); T = np.linspace(0, 1, 18)
    def upright(name, x0, x1, y0, y1, z0, z1, th, bow=10, r=26, **k):          # rounded top corners, outwashing
        Z = np.concatenate([np.linspace(z0, z1-r, 8), z1 - r + r*np.sin(np.linspace(0, np.pi/2, 9))[1:]]); cut = np.where(Z > z1-r, r*(1-np.sqrt(np.clip(1-((Z-z1+r)/r)**2, 0, 1))), 0)
        M = np.stack([np.column_stack([x0 + q + (x1-x0-2*q)*T, y0 + (y1-y0)*T + bow*np.sin(np.pi*T), 0*T + z]) for z, q in zip(Z, cut)], 1); both(out, Patch(name, plate(M, th), tol=.6, **{**c, **k}))
    upright('board_vane0_L', 652, 712, 806, 880, 96, 430, 15, 12, lod=2); upright('board_vane1_L', 672, 738, 778, 838, 96, 456, 12, 10, lod=1); upright('board_post_L', 728, 786, 836, 846, 92, 440, 9, 4, 30, lod=1)
    yb = lambda x: np.interp(x, [780, 801, 1059, 1340], [842, 838, 773, 706])
    for j, (x0, x1, z0, z1, cut, tw) in enumerate(((776, 1336, 95, 174, 46, 10), (776, 1312, 180, 246, 78, 8), (776, 1254, 246, 316, 130, 6))):       # rear ends cut obliquely at the top
        K = np.linspace(0, 1, 10); M = np.stack([np.column_stack([x0 + (x1 - cut*k**2.2 - x0)*T, yb(x0 + (x1 - cut*k**2.2 - x0)*T) - 16*k + 7*np.sin(np.pi*k), z0 + (z1-z0)*k*(1 - .18*np.clip((T-.7)/.3, 0, 1)**2)]) for k in K], 1); both(out, Patch(f'board{j}_L', plate(M, 8), 'M_Livery', part='board_L', tol=.6, lod=2 if j < 2 else 1))
    X = np.linspace(650, 1360, 36); wd = np.interp(X, [650, 700, 800, 1200, 1360], [86, 122, 132, 120, 60]); y = np.interp(X, [650, 700, 790, 1060, 1360], [884, 892, 872, 800, 722]); M = np.stack([np.column_stack([X, y - wd*k, 84 + 12*(2*k-.9)**2 + 16*np.clip(1-(X-650)/70, 0, 1)**2]) for k in np.linspace(0, 1, 10)], 1); both(out, Patch('board_foot_L', plate(M, 8), tol=.7, **c))
    A0, A1 = A([(712, 846, 404), (736, 843, 394)]), A([(668, 214, 330), (692, 214, 323)]); M = np.stack([A0[None] + (A1-A0)[None]*t for t in np.linspace(0, 1, 10)[:, None, None]])[:, 0]; M = np.stack([M[:, 0]*(1-k) + M[:, 1]*k for k in np.linspace(0, 1, 4)], 1); both(out, Patch('board_brace_L', plate(M, 11), 'M_CarbonMatte', chart=32., lod=1), Patch('board_brace_foot_L', rbox((58, 14, 26), 4) + [680, 222, 325], 'M_Metal', lod=0), Patch('board_clip_L', rbox((66, 5, 6), 2, 2) + [752, 848, 316], 'M_Metal', lod=0))
    for j in range(4): y0 = 330 + j*62; M = np.stack([crom([(1050 - j*4, y0+22, z), (1120, y0+4, z), (1215, y0-6, z)], 12) for z in np.linspace(60, 150-j*8, 5)], 1); both(out, Patch(f'le_vane{j}_L', plate(M, 6), lod=0, **c))
    return out


def tub_low(ps):
    """The library's tub is higher than this car's low front deck: keep it 16 mm under the skin."""
    for p in ps:
        if p.name.startswith(('tub', 'dash')): p.P[..., 2] = np.minimum(p.P[..., 2], prof(S['chassis']['top'], p.P[..., 0].ravel()).reshape(p.P.shape[:2]) - 16)
    return ps


# ------------------------------------------------------------------ small parts that make it an SF-26
def extras(sp):
    out = []; both = B.both; c = S['chassis']; o = c['opening']
    # thin clear screen on the front rim; white block between helmet and roll hoop, hollowed around the helmet
    Y = 176*np.sin(np.linspace(-np.pi/2, np.pi/2, 41)); X = np.interp(abs(Y), *(lambda x: (B.opening_hw(o, x), x))(np.linspace(o['x0'], 1040, 120))); z = prof(c['top'], X); out.append(Patch('screen', np.stack([np.column_stack([X + 6 + 9*q, Y*.985, z - 6 + 24*q*np.clip(1.35 - abs(Y)/150, 0, 1)**.5]) for q in np.linspace(0, 1, 4)]), 'M_Glass', 'cockpit', lod=0, double=True, tol=.5))
    Y = np.linspace(-176, 176, 45); g = np.clip((176-abs(Y))/70, 0, 1); g = g*g*(3-2*g); f = 1716 - 44*(abs(Y)/176)**2.2; rows = []
    for y, h, a in zip(Y, g, f): zt = 744 + 72*h; q = rounded([(a+16, 640), (a+4, 716), (a, zt-2), (a+40, zt+4*h), (1770, zt+14*h)], [0, 30, 10 + 8*h, 60, 0], 7); rows.append(np.column_stack([q[:, 0], 0*q[:, 0] + y, q[:, 1]]))
    out.append(Patch('headrest', np.stack(rows), 'M_Livery', part='headrest', lod=1, tol=.6, out=(1900, 0, 300)))
    # cameras in wide pods on the nose sides, speed sensor mast with two prongs
    c = S['chassis']; Y = np.concatenate([[118, 140, 165, 195, 225, 248], 268 - 14*np.cos(np.linspace(0, np.pi/2, 7))]); K = np.sqrt(np.clip(1-((Y-254)/14.2).clip(0, 1)**2.6, .03, 1)); f = np.linspace(0, 1, 23); f = .5 - .5*np.cos(np.pi*f); rows = []
    for y, k in zip(Y, K):
        x = -338 + 168*(.5 + (f-.5)*(.8 + .2*k)); up = 527 - .14*(y-147) - (1-k)*22 - 9*(2*f-1)**2; d = (64*np.sqrt(np.clip(np.sin(np.pi*f**.85), 0, 1)))*k + 2; up = up - 24*np.exp(-f*16); v = np.vstack([np.column_stack([x, up]), np.column_stack([x, up-d])[::-1][1:]]); rows.append(np.column_stack([v[:, 0], 0*v[:, 0] + y, v[:, 1]]))
    P = np.stack(rows); P = np.concatenate([P, np.repeat(P[-1:].mean(1, keepdims=True), P.shape[1], 1)]); both(out, Patch('nose_pod_L', P, 'M_Livery', part='nose_pod_L', tol=.6, lod=1), Patch('nose_pod_lens_L', revolve([(-2, 0), (-2, 9), (1, 12), (6, 13)], 17, axis='x') + [-335, 215, 492], 'M_Lens', lod=0, double=True))
    out += [Patch('pitot_mast', sweep(A([(-145, 0, 570), (-142.5, 0, 676), (-142, 0, 706), (-142, 0, 824)]), superellipse(1, 1, 2.2, 14), up=(1, 0, 0), scale=A([(4, 8.5), (4, 7.5), (3.2, 5.5), (2.8, 5)])), 'M_Metal', lod=1), Patch('pitot_prong0', tube([(-248, 0, 812), (-150, 0, 823), (-140, 0, 823)], 2.8, 8), 'M_Metal', lod=1), Patch('pitot_prong1', tube([(-245, 0, 754), (-142, 0, 767)], 2.8, 8), 'M_Metal', lod=1), Patch('pitot_foot', revolve([(-6, 15), (2, 15), (9, 9), (12, 0)], 17)[..., [1, 2, 0]]*[1.6, .8, 1] + [-145, 0, prof(c['top'], [-145])[0]], 'M_Metal', lod=0)]
    # T-camera housing: coloured slab with black bands, coloured end caps, three antenna fins on pads, black pylon
    t = sp['details']['tcam']; q = dict(node='tcam_housing'); xt = XC + t['x_dx']; zt = t['z'] - 4; f = np.linspace(0, 1, 25); f = .5 - .5*np.cos(np.pi*f); prf = lambda k: np.vstack([np.column_stack([-78 + 156*f, k*(19*np.sin(np.pi*np.clip(f, 0, 1)**.62)**.75 + 2)]), np.column_stack([-78 + 156*f, -k*(24*np.sin(np.pi*np.clip(f, 0, 1)**.7)**.7 + 2)])[::-1][1:]])
    slab = lambda ys, ks: np.stack([np.column_stack([xt + v[:, 0], 0*v[:, 0] + y, zt + v[:, 1]]) for y, v in zip(ys, map(prf, ks))])
    out.append(Patch('hcam', slab(np.linspace(-101, 101, 5), [1]*5), 'M_TCam', chart='unit', tol=.6, **q))
    both(out, Patch('hcam_band_L', slab([101, 101.2, 118, 128, 129.5], [1, 1.012, 1.012, .98, .9]), 'M_CarbonMatte', chart=32., tol=.6, **q)); E = slab([129.5, 129.5], [.9, .72]); g = E[1][None]*[1, 1, 1]; g[..., 0] = xt + (g[..., 0]-xt)*.86; both(out, Patch('hcam_rim_L', np.concatenate([E[:1], g]), 'M_CarbonMatte', chart=32., lod=1, out=(xt, -900, zt), tol=.6, **q)); g = g + [0, 1.5, 0]; h = g.shape[1]//2; both(out, Patch('hcam_cap_L', ruled(g[0, :h+1], g[0, h:][::-1], 5), 'M_TCam', chart='unit', lod=1, out=(xt, -900, zt), **q))
    for j, (dx, y) in enumerate(((48, 0), (-34, 46), (-34, -46))):
        zp = zt + float(np.interp((dx+78)/156, f, prf(1)[:25, 1])); out += [Patch(f'hcam_pad{j}', rbox((36, 34, 5), 1.5, 2) + [xt+dx, y, zp], 'M_CarbonMatte', chart=32., lod=0, **q)]; u = np.linspace(0, 1, 9)
        F = np.stack([np.column_stack([xt + dx - 13 + 16*u**1.6 + (26 - 17*u)*w_, 0*u + y, zp + 2 + 27*u]) for w_ in np.linspace(0, 1, 6)], 1); out.append(Patch(f'hcam_fin{j}', plate(F, 9*np.sqrt(np.clip(1.02-u, .1, 1))[:, None]*np.ones((1, 6))), 'M_CarbonMatte', chart=32., lod=0, tol=.6, **q))
    C = A([(xt-22, 0, t['post'][0]-26), (xt-10, 0, t['post'][0]+22), (xt, 0, zt-2)]); out.append(Patch('hcam_post', sweep(C, superellipse(1, 1, 2.8, 24), up=(1, 0, 0), scale=A([(33, 88), (30, 76), (44, 66)])), 'M_CarbonMatte', chart=32., **q)); out.append(Patch('hcam_lens', revolve([(-2, 0), (-2, 9), (1, 12)], 17, axis='x') + [xt-75, 0, zt-3], 'M_Lens', lod=0, double=True, **q))
    # black camera arms on the roll hoop
    P = rbox((128, 58, 62), 8, 4) + [2038, 160, 965]; both(out, Patch('hoop_cam_L', P, 'M_CarbonMatte', chart=32., lod=1), Patch('hoop_cam_arm_L', sweep(A([(2020, 58, 948), (2024, 150, 944)]), superellipse(9, 46, 2.4, 16), up=(1, 0, 0)), 'M_CarbonMatte', chart=32., lod=1))
    return out


def post(ps, sp):
    e = sp['tail']['exhaust']; xe = sp['wheelbase'] + e['x1']
    out = [Patch('exhaust_dark', revolve([(xe-70, e['r']-1), (xe-70, 0)], 41, axis='x') + [0, 0, e['z']], 'M_Duct', chart='unit', lod=1, out=(xe+900, 0, e['z']))]
    Zw = np.linspace(600, 849, 18); out.append(Patch('hoop_wall', np.stack([np.column_stack([np.full(18, 1823.), k*np.interp(Zw, [600, 650, 738, 750, 771, 807, 849], [340, 350, 330, 219, 133, 96, 89]), Zw]) for k in np.linspace(1, -1, 7)]), 'M_CarbonMatte', chart=32., lod=1, out=(2300, 0, 700)))       # closes the engine cover behind the headrest
    for p in ps:
        if p.name.startswith('tcam'): continue                                 # own T-camera in extras
        if p.name in ('rain_light', 'rear_cam'): p.P = (p.P - [0, 0, 356])*([1, .92, 1.25] if p.name == 'rain_light' else [1, 1, 1]) + [0, 0, 344]; p.out = (0, 0, 344)
        if p.name.startswith('susp_front_upper0'): p.mat, p.chart, p.part = 'M_Livery', 'livery', 'arm_'+p.name[-1]
        if p.name.startswith(('airbox_lip',)): p.mat, p.chart = 'M_Carbon', 32.
        if p.name == 'rw0':                                                    # square covers on the upper side of the main plane
            half = p.P.shape[1]//2 + 1; skin = lambda x, y: max(float(np.interp(x, q[o, 0], q[o, 2])) for r in [p.P[int(np.argmin(abs(p.P[:, :, 1].mean(1) - y)))]] for q in (r[:half], r[half-1:]) for o in [np.argsort(q[:, 0])])
            for sg in (1, -1): out.append(Patch('rw_pad_' + 'LR'[sg < 0], plate(np.array([[(x, y, skin(x, y) + 1.5) for y in sg*np.linspace(198, 342, 8)] for x in np.linspace(3650, 3737, 8)]), 5), 'M_CarbonMatte', chart=20., lod=0, tol=.5))
        out.append(p)
    return out


if __name__ == '__main__':
    car = build.Car(S, override={'body': body, 'fin': fin, 'cockpit': lambda sp: tub_low([p for p in C.cockpit(sp) if p.name not in ('headrest', 'windscreen')]), 'front_wing': front_wing, 'halo': halo, 'mirrors': mirrors, 'boards': boards}, extra=[extras], post=post, wheel=wheel)
    O = OUT = os.path.join(HERE, 'out'); build.OUT = O; os.makedirs(O, exist_ok=True); car.save_atlas(f'{O}/atlas.npz')               # never into public: tools/publish_car.py does that
    maps = {'M_Livery': f'{O}/ferrari_16_livery_1k.webp', 'M_Livery_orm': f'{OUT}/livery_orm.webp', 'M_Helmet': f'{O}/ferrari_16_helmet.webp'}; maps = {k: v for k, v in maps.items() if os.path.exists(v)}
    for lod in map(int, (build.argv() or ['0,1,2'])[0].split(',')): car.export(lod, maps=maps)
    car.manifest({'16': {'tcam': 'black', 'suit': '#C21A12', 'glove': '#121214', 'helmet': 'ferrari_16_helmet.webp', 'numberColor': '#FFFFFF'}, '44': {'tcam': 'yellow', 'suit': '#C21A12', 'glove': '#121214', 'helmet': 'ferrari_44_helmet.webp', 'numberColor': '#FFFFFF'}},
                 sources=['research/cars/ferrari/dossier.md', '2026 Las Vegas photos from formula1.com and motorsport.com (research/cars/ferrari/photos/photos.csv)', 'Las Vegas 2026 qualifying and race video stills (docs/VIDEO.md)', 'FIA car presentation submissions, Las Vegas 2026'],
                 approximations=[
                     'Scaled numbers come from photos and launch images with fitted cameras, error 10 to 25 mm; only the regulation sizes (width, tyres, front wing span) are published figures',
                     'Never measured: floor underside and diffuser channels, wing section shapes, inner suspension points, depth of the undercut and of the sidepod inlet',
                     'Read from a side drawing only: cockpit rim height, antennas, front end of the floor',
                     'Read from one Las Vegas photo each: roll hoop side window, deck behind the cockpit, front upper arms (x within about 30 mm)',
                     'Judged by eye: fin and pylon thickness, nose tip rounding, front dive vane, hub ring and wheel cover diameters, all colours (no colour reference in any photo)',
                     'Front flap open angle (-17 deg, flaps level) is an estimate; the photos do not show it clearly',
                     'Rear flap leading edge in the closed position is hidden; its place follows from the measured open position and may be off by about 35 mm',
                     'Small sponsor lettering uses the closest font; cockpit inside, driver body, helmet shape and steering wheel come from the shared library',
                     'T-camera thickness and fin height, nose camera pod depth, depth of the upright vanes beside the cockpit, wheel nut and exhaust colour are estimates',
                     'Panel joints and fasteners were read on the left side only and mirrored to the right'])
    print(car.size(), 'tolerance', car._tol, 'atlas', round(car.atlas_mm), 'mm')
