"""Cadillac MAC-26, Las Vegas 2026. tools/bl blender/cars/cadillac/build.py [-- lods]. Numbers: research/cars/cadillac/spec.json (dossier.md explains them).
Everything is written to out/; tools/publish_car.py cadillac puts it on the site."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from f1base import spec, build, bodywork as B, running as R
from f1base.geom import *

XC = 1770
dx = lambda pts: [[x-XC, y, z] for x, y, z in pts]
mir = lambda half: [[-r[0], *r[1:]] for r in half if r[0]] + half[::-1]      # wing stations from the left half: tip (largest y) first
SPEC = {
 'team': 'cadillac', 'name': 'Cadillac MAC-26', 'wheelbase': 3400, 'xc': XC,
 'chassis': {
  'tip': {'x': -1298, 'round': 66, 'p': 3.},
  'top': [[-1298, 252], [-1224, 275], [-1101, 321], [-962, 368], [-778, 413], [-655, 452], [-502, 491], [-425, 512], [-150, 565], [112, 603], [204, 623], [311, 632], [571, 640], [742, 650], [945, 648],
          [1060, 629], [1159, 620], [1369, 622], [1492, 652], [1560, 716], [1700, 738], [1860, 752]],
  'bottom': [[-1298, 168], [-1239, 167], [-1209, 174], [-1101, 205], [-993, 222], [-858, 261], [-649, 297], [-437, 313], [-293, 307], [-117, 280], [264, 285], [482, 298], [620, 285], [760, 232], [900, 190], [1200, 150], [1860, 120]],
  'half_width': [[-1298, 104], [-1235, 108], [-1100, 119], [-1000, 125], [-893, 130], [-800, 135], [-500, 137], [-300, 138], [-102, 141], [99, 156], [310, 176], [500, 196], [655, 216], [900, 242], [1050, 266], [1145, 290], [1300, 332], [1400, 344], [1560, 350], [1700, 352], [1860, 352]],
  'top_width': [[-1298, 76], [-1100, 92], [-800, 104], [-300, 108], [0, 118], [310, 142], [655, 178], [900, 206], [1145, 262], [1300, 300], [1500, 290], [1700, 262], [1860, 262]],
  'bottom_width': [[-1298, 62], [-1100, 72], [-650, 78], [-300, 78], [0, 80], [300, 92], [650, 112], [900, 150], [1200, 240], [1860, 300]],
  'waist': [[-1298, .52], [-650, .64], [0, .74], [650, .78], [1000, .8], [1500, .76], [1860, .74]],
  'r_top': [[-1298, 42], [-600, 40], [0, 40], [900, 44], [1300, 40], [1860, 60]],
  'x_end': 1860, 'opening': {'x0': 942, 'round': 185, 'half_width': [[942, 197], [1122, 202], [1175, 188], [1253, 171], [1336, 165], [1500, 158], [1560, 168], [1620, 190], [1700, 196], [1760, 196]], 'x1': 1748, 'p': 2.05, 'lip': 9, 'liner': 150}},
 'body': {
  'tracks': {
   'base':     [[1062, 288, 100], [1180, 318, 90], [1300, 362, 88], [1500, 424, 87], [1700, 458, 88], [2000, 472, 90], [2300, 456, 93], [2600, 420, 97], [2900, 360, 104], [3150, 284, 114], [3363, 166, 126]],
   'foot':     [[1072, 296, 210], [1190, 336, 168], [1300, 392, 148], [1500, 462, 138], [1700, 494, 134], [2000, 506, 134], [2300, 486, 135], [2600, 442, 140], [2900, 372, 150], [3150, 280, 162], [3363, 162, 178]],
   'under':    [[1085, 320, 418], [1205, 440, 452], [1326, 506, 372], [1424, 530, 316], [1534, 540, 262], [1737, 540, 204], [1950, 532, 174], [2157, 514, 162], [2360, 490, 160], [2580, 452, 162], [2717, 418, 178], [2892, 376, 214], [3150, 268, 230], [3363, 160, 250]],
   'pod_low':  [[1160, 560, 556], [1205, 606, 546], [1326, 640, 478], [1424, 654, 429], [1534, 656, 366], [1737, 636, 279], [1950, 602, 227], [2157, 566, 201], [2360, 528, 190], [2580, 482, 193], [2717, 452, 233], [2872, 428, 300], [2940, 348, 318], [3150, 256, 318], [3363, 170, 318]],
   'pod_side': [[1172, 604, 578], [1289, 658, 545], [1414, 682, 505], [1615, 688, 445], [1800, 670, 400], [2040, 640, 356], [2290, 600, 310], [2500, 560, 276], [2700, 500, 276], [2880, 434, 326], [2940, 340, 356], [3150, 252, 350], [3363, 184, 350]],
   'pod_edge': [[1120, 566, 592], [1206, 616, 590], [1400, 640, 598], [1514, 642, 597], [1733, 628, 565], [1946, 604, 512], [2154, 578, 459], [2356, 548, 399], [2577, 504, 350], [2776, 452, 320], [2884, 428, 346], [2940, 330, 384], [3150, 250, 388], [3363, 198, 382]],
   'pod_top':  [[1010, 420, 582], [1206, 520, 600], [1400, 556, 612], [1535, 560, 606], [1733, 540, 582], [1946, 516, 536], [2154, 494, 486], [2356, 472, 430], [2577, 444, 362], [2776, 400, 312], [2892, 352, 326], [3000, 300, 390], [3150, 250, 428], [3363, 210, 420]],
   'pod_in':   [[925, 256, 596], [1100, 330, 598], [1300, 352, 604], [1535, 356, 612], [1856, 398, 609], [2057, 412, 586], [2224, 413, 541], [2339, 404, 494], [2450, 385, 452], [2561, 354, 415], [2640, 330, 388], [2746, 300, 345], [2860, 272, 336], [3000, 262, 402], [3100, 252, 442], [3202, 240, 460], [3363, 217, 458]],
   # upper cover: front shell up to the cooling exit at x 2580 (rear shell in REAR below)
   'corner_low': [[1880, 392, 630], [2057, 398, 628], [2224, 398, 590], [2339, 390, 560], [2480, 374, 536], [2580, 362, 524]],
   'corner':     [[1880, 366, 676], [2057, 364, 668], [2224, 346, 668], [2339, 330, 664], [2480, 312, 659], [2580, 300, 656]],
   'shelf':      [[1880, 272, 718], [2057, 256, 696], [2224, 244, 689], [2339, 234, 684], [2480, 220, 679], [2580, 212, 676]],
   'crease':     [[1880, 176, 736], [1985, 164, 718], [2057, 160, 713], [2224, 156, 703], [2339, 154, 697], [2480, 151, 690], [2580, 150, 686]],
   'slot_top':   [[1880, 142, 740], [1985, 138, 723], [2020, 135, 736], [2057, 133, 737], [2224, 128, 732], [2339, 125, 728], [2480, 120, 720], [2580, 118, 716]],
   'flank':      [[1880, 126, 742], [1985, 126, 726], [2012, 130, 768], [2057, 130, 768], [2224, 122, 766], [2339, 112, 763], [2480, 108, 758], [2594, 106, 752]],
   'ridge_side': [[1880, 112, 743], [1985, 112, 728], [2012, 119, 876], [2057, 120, 896], [2249, 116, 896], [2328, 108, 890], [2470, 88, 862], [2627, 64, 824]],
   'ridge_top':  [[1880, 60, 744], [1985, 60, 730], [2012, 74, 946], [2057, 76, 962], [2249, 74, 962], [2328, 67, 954], [2470, 50, 919], [2627, 35, 864]],
   'ridge':      [[1880, 0, 745], [1985, 0, 731], [2012, 0, 964], [2057, 0, 982], [2249, 0, 982], [2328, 0, 974], [2470, 0, 940], [2627, 0, 883], [2785, 0, 812], [2943, 0, 747], [3100, 0, 675], [3202, 0, 638], [3363, 0, 594]]},
  'on_chassis': {'corner_low': .90, 'corner': .93, 'shelf': .955, 'crease': .98}, 'inlet': {'lip': 11, 'depth': 420, 'from': 'under', 'to': 'pod_in', 'mat': 'M_Livery'}, 'tail_lip': 6, 'smooth': 1.2},
 'airbox': {'stations': [[1808, 981, 826, 99, 56], [1860, 983, 826, 110, 66], [1960, 983, 834, 121, 78], [2010, 981, 836, 119, 78], [2060, 972, 852, 104, 64], [2100, 955, 872, 78, 42]], 'rake': -8, 'lip': 9, 'depth': 240, 'splitter': True,
            'legs': [[[1872, 66, 838], [1862, 150, 760]], [[1985, 72, 850], [1992, 150, 790]]], 'leg_size': [66, 24]},
 'floor': {'edge': [[1080, 300], [1110, 560], [1150, 690], [1220, 738], [1500, 750], [1800, 748], [2000, 742], [2500, 724], [3065, 704]], 'edge_z': [[1080, 74], [1400, 66], [2300, 66], [3065, 76]]},
 'boards': {'slats': [], 'plan': [[642, 868], [1339, 749]], 'posts': [700, 960, 1240], 'foot': {'x': [642, 1335], 'width': 66, 'z': 108}, 'brace': [[688, 222, 366], [684, 540, 438], [681, 861, 492]]},
 'front_wing': {
  'elements': [
   [[0, -1246, 106, 240, 2, .08, .05], [107, -1218, 104, 214, 3, .08, .05], [247, -1163, 100, 208, 5, .08, .06], [344, -1123, 98, 224, 6, .08, .07], [480, -1078, 106, 234, 6, .08, .07], [545, -1060, 132, 232, 3, .08, .06], [592, -1042, 165, 222, -2, .07, .05], [622, -1030, 185, 212, -5, .07, .04], [638, -1024, 190, 208, -6, .07, .04]],
   [[112, -982, 132, 142, 11, .08, .06], [213, -958, 146, 145, 12, .08, .07], [300, -928, 166, 156, 14, .075, .08], [374, -893, 178, 152, 16, .075, .08], [480, -836, 188, 148, 18, .075, .08], [560, -792, 192, 144, 19, .075, .08], [634, -756, 196, 140, 17, .075, .07]],
   [[122, -830, 172, 88, 15, .09, .06], [216, -804, 178, 100, 19, .08, .08], [300, -768, 184, 120, 24, .08, .09], [378, -724, 190, 132, 28, .07, .09], [470, -674, 196, 142, 31, .07, .09], [560, -636, 198, 148, 31, .07, .09], [620, -612, 196, 140, 30, .07, .08]]],
  'moving': [1, 2], 'hinge': [[112, -960, 140], [634, -780, 196]], 'open_deg': -20, 'hangers': [], 'pylon': {'y': 96, 'x': [-1195, -1062], 'thick': 24, 'top_y': 84},
  'endplate': {'side': [[-1034, 100, 168], [-1019, 90, 231], [-930, 88, 277], [-829, 90, 326], [-738, 92, 361], [-600, 94, 371], [-487, 98, 370], [-455, 102, 246], [-428, 106, 124]], 'y': [[-1038, 655], [-800, 660], [-600, 668], [-428, 676]], 'flare': 0, 'thick': 8},
  'footplate': {'plan': [[-997, 706], [-950, 860], [-860, 896], [-600, 898], [-440, 898], [-362, 886]], 'z': [[-997, 88], [-800, 80], [-600, 82], [-450, 96], [-362, 106]], 'arch': 24, 'lip': 22, 'thick': 9},
  'diveplane': None, 'strakes': [[505, -930, -520, 84]]},
 'rear_wing': {
  'elements': [mir([[568, 168, 838, 280, 2, .10, .06], [420, 168, 828, 281, 3, .10, .08], [200, 168, 812, 283, 4, .10, .10], [0, 168, 806, 283, 4, .10, .105]]),
               mir([[568, 452, 862, 118, 15, .09, .06], [420, 452, 850, 121, 18, .09, .08], [0, 452, 835, 125, 21, .09, .09]]),
               mir([[568, 558, 892.5, 62, 9, .08, .05], [420, 558, 888, 63, 14, .08, .06], [0, 558, 880.5, 66, 19, .08, .06]])],
  'flap_y': 530, 'hinge': [605, 900], 'open_deg': -24, 'gurney': 0,
  'endplate': {'rows': [[904, 565, 700, 759], [894, 565, 214, 759], [882, 565, 190, 759], [860, 565, 176, 759], [765, 565, 177, 758], [728, 562, 178, 745], [706, 553, 194, 726], [660, 512, 226, 706], [600, 459, 272, 688], [520, 396, 318, 668], [462, 363, 334, 660], [430, 358, 344, 655], [348, 357, 362, 645], [330, 357, 420, 640]], 'thick': 11, 'flare': 5},
  'pylons': {'y': 79, 'foot': [30, 220, 452], 'top': [176, 338, 800], 'thick': 17, 'lean': 21}, 'actuator': None, 'brace': None},
 'tail': {'exhaust': {'r': 57, 'z': 492, 'x0': -150, 'x1': 372}, 'crash_z': [221, 388], 'crash_w': 50, 'box': [[-260, 150, 105, 440], [-40, 132, 118, 425], [150, 104, 160, 410], [330, 76, 200, 398], [452, 62, 214, 392], [748, 50, 221, 388]]},
 'mirrors': {'x_dx': [1002-XC, 1072-XC], 'y': [475, 694], 'z': [682, 742], 'sweep': 100, 'stalk': [[1010-XC, 226, 632], [1040-XC, 350, 640], [1064-XC, 486, 690]], 'rear_stay': None},
 'suspension': {'front': {'type': 'pull', 'arms': {
     'upper': {'out': [-8, 588, 486], 'in': [[35, 158, 524], [588, 204, 432]], 'chord': 80, 'thick': 24}, 'rod': {'out': [6, 556, 474], 'in': [[62, 128, 306]], 'chord': 46, 'thick': 20},
     'track': {'out': [-104, 584, 476], 'in': [[-98, 142, 512]], 'chord': 54, 'thick': 18}}}},
 'wheels': {'cover': {'r_in': 156, 'r_out': 223, 'dish': 5, 'style': 'ring'}, 'spokes': 5, 'spoke_w': 34, 'nut_color': {'L': [.15, .008, .014], 'R': [.15, .008, .014]}},
 'cockpit': {'glove_label': 'PUMA', 'windscreen': 0, 'headrest': {'x_dx': [-345, -33], 'inner': 158, 'width': 52, 'rise': -24, 'rear_rise': 45}, 'eye_dx': [1474-XC, 0, 744], 'wheel_dx': [1225-XC, 0, 612], 'helmet_dx': [1567-XC, 0, 736]},
 'details': {'nose_cams': {'x': -238, 'y': 170, 'z': 408, 'size': [175, 66, 62]}, 'pitot': [], 'antennas': [[658, -134, 165], [655, 130, 34]]},
 'finish': {'M_Livery': 'gloss'}, 'colors': {'primary': '#eef0f5', 'secondary': '#15171a', 'accent': '#e0218a', 'halo': '#eef0f5'}}
# Ride height. The numbers above are as read from photos of the car squatting at speed. Eleven regulation heights (roll hoop, endplates, rear light, mirrors ...)
# fit with a lift of 23.4 mm + 2.0 mm per metre, 6 mm rms; the Las Vegas rear photo confirms it at the rear light. Wheels, floor and outer suspension points stay.
LIFT = lambda x: 23.4 + .002*x
def lifted(q):
    up = lambda T, *cols: [[v + LIFT(r[0]) if i in cols else v for i, v in enumerate(r)] for r in T]; upx = lambda T, x0, *cols: [[v + LIFT(r[0]+x0) if i in cols else v for i, v in enumerate(r)] for r in T]
    c = q['chassis']; c['top'], c['bottom'] = up(c['top'], 1), up(c['bottom'], 1); c['tip']['x'] = -1298
    b = q['body']['tracks']; q['body']['tracks'] = {k: T if k == 'base' else [[x, y, z + LIFT(x)*(.5 if k == 'foot' else 1)] for x, y, z in T] for k, T in b.items()}
    q['airbox']['stations'] = up(q['airbox']['stations'], 1, 2); q['airbox']['legs'] = [up(l, 2) for l in q['airbox']['legs']]
    f = q['front_wing']; f['elements'] = [[[y, x, z + 12, *r] for y, x, z, *r in e] for e in f['elements']]; f['hinge'] = [[y, x, z + 12] for y, x, z in f['hinge']]; f['endplate']['side'] = up(f['endplate']['side'], 1, 2); f['footplate']['z'] = up(f['footplate']['z'], 1)
    w = q['rear_wing']; r = LIFT(3900) - 3.; w['elements'] = [[[y, x, z + r, *t] for y, x, z, *t in e] for e in w['elements']]; w['hinge'][1] += r; w['endplate']['rows'] = [[z + r, *t] for z, *t in w['endplate']['rows']]; w['pylons']['top'][2] += r; w['pylons']['foot'][2] += r
    t = q['tail']; t['exhaust']['z'] += 30; t['crash_z'] = [v + 31.6 + 8 for v in t['crash_z']]; t['box'] = [[x, w_, a + 31, b_ + 31] for x, w_, a, b_ in t['box']]
    m = q['mirrors']; m['z'] = [716, 772]; m['stalk'] = upx(m['stalk'], XC, 2)
    a = q['suspension']['front']['arms']; [k.__setitem__('in', up(k['in'], 2)) for k in a.values()]
    k = q['cockpit']; [k[n].__setitem__(2, k[n][2] + 26) for n in ('eye_dx', 'wheel_dx', 'helmet_dx')]
    return q
SPEC = lifted(SPEC); S = spec.merge(spec.DEFAULT, SPEC)
S['body'].update(tracks=SPEC['body']['tracks'], on_chassis=SPEC['body']['on_chassis'])   # replace, not merge: a line the default lacks would land after the ridge and fold the skin

EXIT = 2580                                                                    # the engine cover is two shells; the gap between them is the cooling exit
REAR_ = {'corner_low': [[2580, 362, 524], [2785, 318, 440], [2943, 285, 440], [3100, 248, 474], [3202, 234, 488], [3363, 209, 488]],
        'corner':     [[2440, 330, 588], [2605, 314, 558], [2785, 285, 506], [2943, 250, 496], [3100, 222, 520], [3363, 187, 516]],
        'shelf':      [[2440, 232, 632], [2605, 224, 608], [2785, 212, 575], [2943, 200, 560], [3100, 185, 560], [3202, 166, 554], [3363, 142, 541]],
        'crease':     [[2440, 160, 664], [2605, 157, 655], [2785, 152, 640], [2943, 146, 622], [3100, 138, 600], [3202, 116, 588], [3363, 92, 564]],
        'slot_top':   [[2580, 118, 716], [2785, 112, 690], [2943, 108, 660], [3100, 102, 632], [3202, 92, 610], [3363, 74, 572]],
        'flank':      [[2594, 106, 752], [2680, 105, 745], [2868, 92, 711], [3055, 84, 668], [3202, 72, 624], [3363, 56, 578]],
        'ridge_side': [[2627, 64, 824], [2785, 58, 763], [2943, 51, 706], [3100, 46, 651], [3202, 42, 618], [3363, 36, 585]],
        'ridge_top':  [[2627, 34, 865], [2785, 28, 796], [2943, 24, 734], [3100, 22, 667], [3202, 20, 636], [3363, 18, 593]]}
REAR = {k: [[x, y, z + LIFT(x)] for x, y, z in T] for k, T in REAR_.items()}


def body(s):
    """Sidepods and engine cover: the library's character lines, plus the open cooling exit between the front and rear shell."""
    b = s['body']; F = B.body_tracks(s); names = list(F); K = 10; ends = lambda t: (np.vstack([t, [3363, *t[-1, 1:]]]) if t[-1, 0] < 3363 else t)
    rear = {k: A(REAR[k]) if k in REAR else F[k] for k in names}; front = {k: np.vstack([F[k], A(REAR[k])[A(REAR[k])[:, 0] > F[k][-1, 0] + 12]]) if k in ('corner_low', 'slot_top', 'flank', 'ridge_side', 'ridge_top') else ends(F[k]) for k in names}
    rear = {k: (np.vstack([front[k][front[k][:, 0] < t[0, 0] - 12], t]) if k in REAR else t) for k, t in rear.items()}
    x0 = min(t[0, 0] for t in F.values()); X = np.unique(np.round(np.concatenate([np.linspace(x0, x0+400, 40), np.linspace(x0+400, 1960, 34), np.linspace(1960, 2040, 14), np.linspace(2040, 2480, 26), np.linspace(2480, EXIT, 12), np.linspace(EXIT, 2700, 14), np.linspace(2700, 3363, 40)]), 1)); X = X[np.concatenate([[True], np.diff(X) > 1])]
    def grid(T):
        C = np.empty((len(X), len(names), 3))
        for j, k in enumerate(names):
            t = T[k]; a, f = t[0, 0], X < x0 + 450; x = X.copy(); x[f] = a + (X[f]-x0)*(x0+450-a)/450 if a > x0 else X[f]; C[:, j, 0] = x; C[:, j, 1:] = pchip(t[:, 0], t[:, 1:], x)
        C[..., 1:] = smooth1(C[..., 1:], b.get('smooth', 1.2)); return np.stack([crom(c, K, even=False) for c in C])
    HF, HR = grid(front), grid(rear); i0 = int(np.argmin(abs(X-EXIT))); at = lambda k: names.index(k)*K; lo, hi = at('corner_low'), at('slot_top'); nv = HF.shape[1]
    out_ = np.ones(nv, bool); out_[lo:hi+1] = False; w = np.clip(1-(X-EXIT)/90, 0, 1)[:, None, None]; HR[:, out_] = np.where(X[:, None, None] >= EXIT, HR + (HF[i0]-HR[i0])*w, HR)[:, out_]; HR[:, [lo, hi]] = np.where(X[:, None, None] >= EXIT, HR + (HF[i0]-HR[i0])*w, HR)[:, [lo, hi]]
    NF, NR = grid_normals(HF), grid_normals(HR); sg = np.sign((NF[..., 1]*HF[..., 1]).sum())
    k = np.clip(np.minimum(np.arange(nv)-lo, hi-np.arange(nv))/6., 0, 1); xf = lambda z: np.interp(z - LIFT(EXIT), [525, 600, 650, 720], [-11, -10, -7, 1])   # the exit is S-shaped from the side
    HF[..., 0] += np.exp(-((EXIT-X)/60)**2)[:, None]*xf(HF[i0, :, 2])[None]*k; HR[..., 0] += (np.clip(1-(X-EXIT)/60, 0, 1)[:, None]*18*k)
    H = np.concatenate([HF[:i0+1], HR[i0:]]); N = np.concatenate([NF[:i0+1], NR[i0:]])*sg; H[:, -1, 1] = 0; n = len(H)
    P = full_section(H); M = np.concatenate([N, N[:, -2::-1]*[1, -1, 1]], 1); m = P.shape[1]; M[:, nv-1, 1] = 0; M /= np.maximum(np.linalg.norm(M, axis=-1, keepdims=True), 1e-9); skip = np.zeros((n-1, m-1), bool)
    skip[i0, lo:hi] = True; skip[i0, m-1-hi:m-1-lo] = True; j = at('crease'); cut = int(np.searchsorted(X, s['chassis']['opening']['x1'] + 30)); skip[:cut, j:m-1-j] = True
    out = [Patch('body', P, 'M_Livery', part='body', out=[2300, 0, 300], tol=.8, skip=skip, keep_u=(cut, i0, i0+1), keep_v=(nv-1, j, m-1-j, lo, hi, m-1-lo, m-1-hi), N=M)]
    # exit: a thin rolled lip on the front shell, and a black duct from the lip forward and back to the rear shell
    e = HF[:i0+1, lo:hi+1]; L = rolled_edge(e, 'u1', 2.4, 0, n=6, inset=sg); out += (lambda q: [q, q.mirror()])(Patch('exit_lip_L', L, 'M_Carbon', chart=32., out=[EXIT-60, 250, 560], tol=.4, lod=1))
    a, r = L[-1], HR[i0, lo:hi+1]; na, nr = N[i0, lo:hi+1]*(k[lo:hi+1, None]*.9+.1), N[i0+1, lo:hi+1]; c = a*.5 + r*.5   # the duct dives under both skins at once
    D = [a, a - na*12 - [25, 0, 0], a - na*20 - [90, 0, 0], c - na*24 - [170, 0, 0], r - nr*10 - [90, 0, 0], r - nr*7 - [25, 0, 0], r - nr*.5]
    q = Patch('exit_duct_L', crom_rows(np.stack(D), 26), 'M_Duct', out='in', tol=1.2, double=True, lod=1); out += [q, q.mirror()]
    # sidepod inlet: as in the library
    i = b['inlet']; G_ = HF[:, at(i['from']):at(i['to'])+1]; L = rolled_edge(G_, 'u0', i['lip'], 0, n=7, inset=sg); c0 = L[-1].mean(0); D = [L[-1]]
    lip = Patch('inlet_lip_L', L, i['mat'], part='body', out=[x0+500, 330, 470], tol=.7)
    for f in (.15, .5, 1.): D.append(L[-1]*[1, 0, 0] + A([i['depth']*f, 0, 0]) + (c0 + (L[-1]-c0)*(1-.22*f))*[0, 1, 1] + A([0, 0, -10*f]))
    duct = Patch('inlet_duct_L', np.stack(D), 'M_Duct', out='in', tol=2., lod=1); core = Patch('inlet_core_L', ruled(D[-1], np.repeat(D[-1].mean(0)[None], len(D[-1]), 0), 3), 'M_Radiator', chart=40., out=[x0+9000, 330, 450], tol=3., lod=1)
    t = rolled_edge(HR, 'u1', b['tail_lip'], 160, n=4, inset=sg); tl = Patch('tail_lip_L', t, 'M_CarbonMatte', tol=1.5, double=True)
    for q in (lip, duct, core, tl): out += [q, q.mirror()]
    return out


def crom_rows(D, n):
    """Smooth a stack of rows along its first axis."""
    return np.stack([crom(D[:, j], n) for j in range(D.shape[1])], 1)



def fin(s):
    """Stepped shark fin: three steps at x 2473, 2671 and 2930."""
    top = [(2262, 975), (2265, 981), (2473, 967), (2475, 951), (2670, 934), (2672, 910), (2929, 893), (2931, 865), (3244, 828), (3268, 756), (3292, 674), (3352, 545)]; top = [(x, z + LIFT(x)) for x, z in top]
    r = A(s['body']['tracks']['ridge']); bot = lambda x: float(np.interp(x, r[:, 0], r[:, 2])) - np.interp(x, [3000, 3300], [30, 9])
    xs = np.unique(np.concatenate([[p[0] for p in top], np.linspace(2262, 3352, 60)])); zt = np.interp(xs, *A(top).T); zb = np.array([min(bot(x), z-4) for x, z in zip(xs, zt)])
    M = ruled(np.column_stack([xs, 0*xs, zb]), np.column_stack([xs, 0*xs, zt]), 10); th = np.interp(xs, [2262, 3150, 3352], [16, 15, 10])[:, None]*np.ones((1, 10)); return [Patch('fin', plate(M, th), 'M_Livery', part='fin', tol=.5, maxstep=60)]


def boards(s):
    """One tall solid board per side with a stepped, cut-down rear (high race photo), on the library's foot and vanes."""
    up = [(642, 488), (872, 488), (900, 478), (955, 440), (1056, 426), (1287, 301), (1312, 222), (1339, 178)]; lw = [(642, 148), (905, 142), (1110, 172), (1339, 174)]; X = np.unique(np.concatenate([[p[0] for p in up], np.linspace(642, 1339, 46)])); hi = np.interp(X, *A(up).T); lo = np.interp(X, *A(lw).T); y = np.interp(X, [642, 1339], [868, 749])
    M = np.stack([np.column_stack([X, y - 10*np.sin(k*np.pi) - 8*k, lo + (hi-lo)*k]) for k in np.linspace(0, 1, 9)], 1); p = Patch('board0_L', plate(M, 9), 'M_Livery', part='board_L', tol=.6); return [p, p.mirror(), *B.boards(s)]


def parts(s):
    out = []; wb = s['wheelbase']; h = LIFT(3900) - 3.
    # shark-fin actuator pod on the mainplane, and the silver arm from its rear edge to the flap
    o = A([(3589, 874), (3633, 925), (3727, 965), (3841, 981)]) + [0, h]; X = np.linspace(3589, 3841, 30); hi = prof(o, X); lo = np.interp(X, [3589, 3821, 3841], [862, 866, 900]) + h; k = np.linspace(0, 1, 14); t = np.linspace(0, 1, 30)
    th = 58*np.sqrt(np.clip(np.sin(np.pi*(.08+.86*t)), .05, 1))[:, None]*np.interp(k, [0, .5, 1], [1, .85, .22])[None]
    out.append(Patch('rw_pod', plate(np.stack([np.column_stack([X, 0*X, lo+(hi-lo)*q]) for q in k], 1), th), 'M_CarbonMatte', chart=32., tol=.7, lod=1))
    arm = lambda n, P, a, b, node='body', lod=0: out.append(Patch(n, cap(sweep(crom(A(P), 18), superellipse(a, b, 3, 14), up=(0, 1, 0))), 'M_Metal', node, lod=lod))
    arm('rw_link', [(3822, 0, 925+h), (3862, 0, 941+h), (3905, 0, 937+h), (3962, 0, 922+h), (4004, 0, 905+h)], 9, 7, lod=1); arm('rw_link_rod', [(3874, 6, 934+h), (3900, 60, 912+h), (3927, 118, 890+h)], 4, 4)
    for n, y in enumerate((-305, 0, 305)):                                       # swan-neck hinges: mainplane to flap, and across the slot between the two flap elements
        arm(f'rw_hook{n}', [(3926, y, 878+h), (3938, y, 904+h), (3968, y, 917+h), (3996, y, 913+h), (4010, y, 900+h)], 7, 5, 'rw_flap'); arm(f'rw_bracket{n}', [(3824, y+14, 846+h), (3840, y+14, 866+h), (3862, y+14, 868+h), (3876, y+14, 858+h)], 7, 5)
    out.append(Patch('rw_plate', rbox((6, 154, 38), 2) + [4035, 0, 944], 'M_CarbonMatte', 'rw_flap', 32., lod=1))                       # upright black plate over the flap (three photos)
    for sd in (-1, 1): out.append(Patch(f'rw_box{sd}', rbox((44, 58, 20), 3) + [4006, sd*484, 942], 'M_Metal', 'rw_flap', lod=1))
    q = spec_rows(s); zz = np.linspace(778, 912, 15)                            # clear LEDs on the light strip of each endplate
    for n, z in enumerate(zz): x, y = wb + np.interp(z, q[::-1, 0], q[::-1, 3]) + 6.2, np.interp(z, q[::-1, 0], q[::-1, 1]) + 5; B.both(out, Patch(f'rw_led{n}_L', revolve([(1.4, 0), (0, 3.4)], 9, axis='x') + [x, y, z], 'M_Metal', lod=0, out=(x-50, y, z)))
    B.both(out, Patch('floor_stay_L', tube([(2842, 424, 388), (2790, 640, 92)], 4, 10), 'M_Metal', lod=1))
    out.append(Patch('hoop_core', rbox((150, 118, 104), 16) + [1922, 0, 815], 'M_CarbonMatte', chart=32., lod=1))   # dark structure behind the opening under the airbox
    z0 = float(np.interp(98, *A(s['chassis']['top']).T)); out.append(Patch('pitot_mast', tube([(98, 0, z0-6), (92, 0, z0+70), (84, 0, z0+134), (64, 0, z0+146), (12, 0, z0+148)], 4.2, 10), 'M_Metal', lod=1)); out.append(Patch('pitot_foot', rbox((46, 22, 8), 3) + [98, 0, z0+1], 'M_CarbonMatte', chart=32., lod=0))
    # front wing: dive plane that slopes down outwards, hinge hooks over the slots, silver adjuster beside the nose
    a, b, c, d = A((-813, 598, 351)), A((-740, 600, 349)), A((-811, 790, 298)), A((-677, 790, 302)); t = np.linspace(0, 1, 14)[:, None, None]; k = np.linspace(0, 1, 16)[None, :, None]
    M = (a*(1-k) + c*k)*(1-t) + (b*(1-k) + d*k)*t; M = M + A([0, 0, 1])*(10*np.sin(np.pi*t)*k - 16*np.clip((k-.88)/.12, 0, 1)**2); B.both(out, Patch('fw_diveplane_L', plate(M, 6), 'M_Livery', part='fw_diveplane_L', tol=.6, lod=1))
    for n, P in enumerate(([(-962, 312, 182), (-950, 314, 214), (-925, 315, 226), (-902, 315, 216), (-893, 315, 204)], [(-842, 142, 204), (-832, 142, 234), (-810, 142, 244), (-788, 142, 236), (-780, 142, 222)], [(-812, 598, 200), (-802, 598, 232), (-778, 598, 244), (-756, 598, 238), (-748, 598, 224)], [(-655, 580, 248), (-645, 580, 276), (-625, 580, 286), (-605, 580, 278), (-598, 580, 264)])):
        q_ = Patch(f'fw_hook{n}_L', cap(sweep(crom(A(P), 16), superellipse(6, 4.5, 2.4, 12), up=(0, 1, 0))), 'M_Metal', lod=0); out += [q_, q_.mirror()]
    B.both(out, Patch('fw_adjuster_L', rbox((124, 34, 30), 10, 4)@rot('y', -6) + [-905, 106, 192], 'M_Metal', lod=0))
    # mirrors: one broad carbon blade each; fence along the shoulder of the sidepod; black lip in front of it
    C = crom([(1031, 178, 690), (1030, 250, 698), (1024, 385, 715), (1030, 490, 734)], 20); B.both(out, Patch('mirror_blade_L', cap(sweep(C, superellipse(6, 42, 2.4, 20), up=(1, 0, 0), scale=np.column_stack([np.ones(20), np.interp(np.linspace(0, 1, 20), [0, .05, .22, 1], [.62, .84, 1.06, 1.02])]))), 'M_Carbon', chart=32., tol=.6, lod=1))
    B.both(out, Patch('mirror_foot_L', rbox((40, 13, 50), 5, 3) + [1028, 197, 662], 'M_Carbon', chart=32., lod=0))
    # mirror housing: D-shaped in plan with a deep rounded front, solved from the high photo and the T-camera
    yy = np.concatenate([[475, 477, 481], np.linspace(488, 676, 20), [684, 690, 693.5]]); rows = []
    for y in yy:
        xf, xr, k = mirror_front(y), mirror_rear(y), np.interp(y, [475, 481, 492, 672, 688, 693.5], [.62, .86, 1, 1, .86, .6]); d_ = min(26, (xr-xf)*.42)
        q = rounded([(xf, 734), (xf+d_*.75, 733+43*k), (xr-22*min(1, (xr-xf)/60), 733+42*k), (xr, 733+25*k), (xr, 731-29*k), (xf+d_, 731-27*k)], [14*k, 16*k, 14*k, 2, 2, 14*k], 7, closed=True); q = np.vstack([q, q[:1]]); rows.append(np.column_stack([q[:, 0], np.full(len(q), y), q[:, 1]]))
    M = np.stack(rows); a, b = M[:1].mean(1, keepdims=True), M[-1:].mean(1, keepdims=True); M = np.concatenate([np.repeat(a, M.shape[1], 1), M, np.repeat(b, M.shape[1], 1)]); B.both(out, Patch('mirror_shell_L', M, 'M_Livery', part='mirror_L', tol=.5))
    ring = lambda a, b, r, dx: np.stack([np.array([mirror_rear(y)+dx, y, z]) for y, z in rounded([(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])], r, 7, closed=True)]); r0, r1 = ring((479, 700), (690.5, 759), 13, .8), ring((484, 705), (686, 754), 10, 3.4); F_ = np.stack([r0, (r0+r1)/2 + [2.4, 0, 0], r1, r1 - [3.4, 0, 0]]); F_ = np.concatenate([F_, F_[:, :1]], 1)
    B.both(out, Patch('mirror_rim_L', F_, 'M_Lens', 'mirror_L', 'unit', lod=0, tol=.4, double=True))
    # winglet that floats over the shoulder of the sidepod behind the mirror: both edges from the same two cameras
    X = [1126, 1143, 1200, 1300, 1400, 1446]; I_, O_ = A([(x, y, z) for x, y, z in zip(X, (532, 526, 535, 575, 641, 687), (655, 660, 662, 667, 658, 649))]), A([(x, y, z) for x, y, z in zip(X, (600, 616, 624, 660, 692, 700), (660, 666, 667, 674, 660, 649))]); I_, O_ = crom(I_, 30), crom(O_, 30); k = np.linspace(0, 1, 9)[None, :, None]
    M = I_[:, None]*(1-k) + O_[:, None]*k + A([0, 0, 1])*5*np.sin(np.pi*k); B.both(out, Patch('pod_winglet_L', plate(M, 5), 'M_Carbon', chart=32., tol=.5, lod=1))
    for n, (p_, q_) in enumerate((((1250, 566, 662), (1250, 562, 622)),)): B.both(out, Patch(f'pod_winglet_post{n}_L', cap(sweep(np.linspace(p_, q_, 5), superellipse(4, 15, 2.2, 14), up=(1, 0, 0))), 'M_Carbon', chart=32., lod=0))
    # small dome on the nose, silver bracket at the top of the board strut
    a_ = np.linspace(0, np.pi/2, 7); out.append(Patch('nose_dome', np.stack([np.column_stack([20*np.cos(a_)*np.cos(t_), 20*np.cos(a_)*np.sin(t_), 14*np.sin(a_)]) for t_ in np.linspace(0, 2*np.pi, 25)]) + [475, -8, prof(s['chassis']['top'], [475])[0] - 2], 'M_Lens', 'body', 'unit', lod=0, cu=True, out=(475, -8, 0)))
    B.both(out, Patch('board_bracket_L', rbox((34, 26, 40), 5, 3) + [686, 226, 372], 'M_Metal', lod=0))
    # helmet: four clear winglets on the crown
    o_ = A(s['cockpit']['helmet_dx']) + [XC, 0, 0]
    for n, (x, y) in enumerate(((-74, 39), (-74, -39), (-55, 21), (-55, -21))):
        r = 131*np.sqrt(max(0, 1 - (x/143)**2 - (y/122)**2)); g = rbox((20, 13, 24), 4, 2); g[..., 1] *= np.interp(g[..., 2], [-12, 12], [1.2, .45]); g[..., 0] *= np.interp(g[..., 2], [-12, 12], [1.15, .5]); out.append(Patch(f'helmet_crystal{n}', g @ rot('y', 24) + o_ + [x, y, r+6], 'M_Glass', 'driver_helmet', lod=0))
    return out


def spec_rows(s): return A(s['rear_wing']['endplate']['rows'])


def tail(s):
    """Long crash box with an oval LED light in a recessed face, gearbox cover inside the tail opening, bent exhaust (rear photos, Las Vegas and Austria)."""
    out = []; wb = s['wheelbase']; X, W, Z0, Z1 = A([(3180, 126, 168, 440), (3400, 112, 182, 446), (3550, 90, 200, 444), (3730, 72, 224, 438), (3860, 62, 242, 434), (3960, 60, 247, 432), (4148, 60, 248, 432)]).T; x = np.linspace(3180, 4148, 44); q = pchip(X, np.column_stack([W, Z0, Z1]), x)
    G = np.stack([np.column_stack([np.full(49, u), resample(rbox2(2*w, b-a, min(34, w*.5)), 49) + [0, (a+b)/2]]) for u, (w, a, b) in zip(x, q)]); c = A([0, 0, 340])
    rim = lambda ins, u: np.column_stack([np.full(49, u), resample(rbox2(120-2*ins, 184-2*ins, 34-ins*.6), 49) + [0, 340]])
    out.append(Patch('crash_structure', np.concatenate([G, rim(3, 4150)[None], rim(9, 4149)[None], rim(11, 4138)[None]]), 'M_Carbon', chart=32., part='tail', tol=.7)); f = rim(11, 4138); out.append(Patch('crash_face', np.stack([f, np.repeat(A([[4137, 0, 340]]), 49, 0)]), 'M_Duct', out=(4000, 0, 340), tol=1., double=True, lod=1))
    Y = np.linspace(-88, 88, 21); out.append(Patch('crash_flange', plate(np.stack([np.column_stack([np.full(21, u), Y, 438 - 7*(abs(Y)/88)**4]) for u in np.linspace(4040, 4152, 6)]), 5), 'M_Carbon', chart=32., tol=.6, lod=1))
    a = np.linspace(0, 2*np.pi, 49); el = lambda ry, rz, u: np.column_stack([np.full(49, u), ry*np.sin(a), 355 + rz*np.cos(a)]); out.append(Patch('rain_light', np.stack([el(22, 35, 4139), el(23, 36, 4143), el(39, 52, 4143), el(40, 53, 4139)]), 'M_RainLight', out=(4000, 0, 355), cv=True, lod=2, tol=.5)); out.append(Patch('rear_cam', np.stack([el(22, 35, 4140), el(16, 27, 4140.4), el(8, 14, 4140.6), el(1, 1, 4140.7)]), 'M_CarbonMatte', chart=32., out=(4000, 0, 355), lod=1))
    for i in range(24): t = 2*np.pi*(i+.5)/24; out.append(Patch(f'rain_led{i}', revolve([(2.2, 0), (0, 4.3)], 9, axis='x') + [4143.6, 31*np.sin(t), 355 + 44*np.cos(t)], 'M_Metal', lod=0, out=(4100, 31*np.sin(t), 355 + 44*np.cos(t))))
    # exhaust: level tip, then up and forward under the cover
    C = crom([(3270, 0, 556), (3400, 0, 547), (3520, 0, 526), (3620, 0, 500), (3690, 0, 491), (3800, 0, 489)], 40); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); U = np.cross(T, [0, 1., 0]); e = np.linspace(0, 2*np.pi, 41); ring = lambda i, r: C[i] + r*(np.outer(np.cos(e), [0, 1., 0]) + np.outer(np.sin(e), U[i]))
    out.append(Patch('exhaust', np.stack([ring(i, 44) for i in range(40)] + [ring(39, 43) + [1.5, 0, 0], ring(39, 41.5) + [.5, 0, 0]] + [ring(i, 41.5) for i in range(38, 24, -1)]), 'M_Exhaust', chart='unit', cv=True, tol=.5, double=True)); i = 26; out.append(Patch('exhaust_dark', np.stack([ring(i, 41.4), np.repeat(C[i][None], 41, 0)]), 'M_Duct', out=tuple(C[i] - T[i]*200), lod=1))
    for sd in (-1, 1): out.append(Patch(f'pylon_foot{sd}', rbox((120, 70, 13), 5, 3) @ rot('x', -sd*52) + [3600, sd*76, 474], 'M_Metal', lod=1))
    # black gearbox cover that closes the tail opening from the inside
    P = np.stack([np.column_stack([np.full(33, u), w*np.cos(b), zc + hh*np.sin(b)]) for u, w, hh, zc in ((3080, 212, 170, 400), (3120, 206, 168, 400), (3180, 150, 140, 380), (3300, 120, 120, 350)) for b in [np.linspace(0, 2*np.pi, 33)]]); out.append(Patch('gearbox', np.concatenate([P, np.repeat(P[-1].mean(0)[None, None], 33, 1)]), 'M_Duct', cv=True, tol=2., double=True, lod=1))
    return out


def wheel(s, axle='front', side='L'):
    """Library wheel with the Las Vegas details: closed brushed dish with a yellow-green ring in front, open spokes behind, yellow nut."""
    ps = R.wheel(s, axle, side); w = s['wheels'][axle]; hw = w['rim_w']/2; r = lambda pr, name, mat, part=None, n=65, **k: Patch(name, revolve(pr, n), mat, 'wheel', 'livery' if part else k.pop('chart', 'unit'), cu=True, part=part, **k)
    for i, p in enumerate(ps):
        if p.name == 'axle_end': ps[i] = Patch('axle_end', p.P, 'M_Livery', 'wheel', 'livery', cu=True, part='nut_cap', lod=1, tol=.5)   # yellow nut inside the red ring
    if axle == 'front':
        ps = [p for p in ps if not p.name.startswith('spoke')]; ps.append(r(crom([(hw-41, 158.5), (hw-46, 150), (hw-52, 120), (hw-55, 80), (hw-56, 40)], 20), 'dish', 'M_CarbonMatte', chart=32., tol=.7))
        ps.append(r([(hw-53.4, 57), (hw-52.6, 58), (hw-51.6, 68), (hw-52.6, 69)], 'jack_ring', 'M_Livery', 'jack_ring', 65, tol=.5, lod=1))
        for i in range(5):
            a = 2*np.pi*(i+.25)/5; q = revolve([(0, 7.5), (5, 7), (6, 4), (6, 0)], 13) + [95*np.sin(a), hw-55, 95*np.cos(a)]; ps.append(Patch(f'bolt{i}', q, 'M_Metal', 'wheel', 'unit', cu=True, lod=0, out=[95*np.sin(a), hw-90, 95*np.cos(a)]))
    return ps


def mirror_front(y): return float(np.interp(y, [472, 478, 486, 500, 516, 550, 605, 652, 684, 694], [1050, 1030, 1014, 1005, 1002, 1009, 1031, 1064, 1104, 1138]))
def mirror_rear(y): return 1072 + (y - 482)*.369
def lean(z): return np.interp(z, [150, 220, 300, 390], [0, -20, -46, -86])          # the front endplates lean inwards by 86 mm (both sides in the high race photo)


def post(ps, s):
    top = A(s['chassis']['top']); mine = {'rain_light', 'rear_cam'}; ps = [p for p in ps if not p.name.startswith(('mirror_stalk', 'mirror_body'))]; seen = set(); keep = []
    for p in ps:                                                                # the light on the crash box: the library's round one is dropped
        if p.name in mine and p.P.shape[1] != 49: continue
        keep.append(p)
    ps = keep
    for p in ps:
        if p.name == 'tub': p.P[..., 2] = np.minimum(p.P[..., 2], np.interp(p.P[..., 0], *top.T) - 12)   # the shared tub is taller than this low cockpit side
        if p.name.startswith('board_post'): p.P[..., 1] -= 18*np.sign(p.P[..., 1].mean())   # brackets sit behind the board, not through it
        if p.name.startswith('susp_') or p.name.startswith('floor') and p.mat == 'M_Carbon': p.mat = 'M_CarbonMatte'
        if p.name.startswith('fw_endplate'): p.P[..., 1] += np.sign(p.P[..., 1].mean())*lean(p.P[..., 2])
        if p.name.startswith('mirror_glass'):                                     # the shared flat glass, moved into this housing
            y = p.P[..., 1]; a = abs(y); a = 482 + (a - a.min())/np.ptp(a)*206; p.P[..., 0] = mirror_rear(a) + 1.6; p.P[..., 1] = a*np.sign(y); z = p.P[..., 2]; p.P[..., 2] = np.where(z > z.mean(), 756, 703)
        if p.name.startswith('side_light'):                                       # slim lamp on the outer front of the housing
            y = p.P[..., 1]; z = p.P[..., 2]; k = np.linspace(0, 1, p.P.shape[1])[None]; a = 646 + 27*k; p.P[..., 0] = np.vectorize(mirror_front)(a) - 1.4; p.P[..., 1] = (a + .9)*np.sign(y); p.P[..., 2] = np.where(z > z.mean(), 742, 729)
        if p.name.startswith(('mirror_shell', 'mirror_rim', 'mirror_glass', 'side_light')): p.P[..., 1] -= 10*np.sign(p.P[..., 1].mean())
        if p.name.startswith('helmet_fin'): p.mat, p.chart = 'M_Glass', None
    return ps


if __name__ == '__main__':
    car = build.Car(S, override={'body': body, 'fin': fin, 'boards': boards, 'tail': tail}, extra=[parts], post=post, wheel=wheel); O = os.path.join(HERE, 'out'); car.save_atlas(os.path.join(O, 'atlas.npz'))
    maps = {'M_Livery': f'{O}/cadillac_11_livery_1k.webp', 'M_Livery_orm': f'{O}/livery_orm.webp', 'M_Helmet': f'{O}/cadillac_11_helmet.webp'}; maps = {k: v for k, v in maps.items() if os.path.exists(v)}
    for lod in map(int, (build.argv() or ['0,1,2'])[0].split(',')): car.export(lod, f'{O}/cadillac_lod{lod}.glb', maps=maps)
    car.manifest({n: {'tcam': t, 'helmet': f'cadillac_{n}_helmet.webp', 'suit': '#e8e3d6', 'glove': '#131315'} for n, t in (('11', 'black'), ('77', 'yellow'))},
        sources=['Las Vegas 2026 broadcast and photos (research/cars/cadillac/photos/photos.csv)', 'Team 1:1 CAD floor mat photo, March 2026', 'research/cars/regs/regs2026.json', 'FIA car presentation submissions, Las Vegas 2026: no updates'],
        approximations=['Body heights read from a side photo at speed and corrected for ride height against eleven regulation heights, 6 mm rms', 'Never measured: floor underside, floor edge detail, diffuser and brake ducts', 'Never measured: inboard suspension points; the rear is modelled as pushrod, sources disagree',
            'Never measured: wing section thickness and camber, most front wing element heights, open angles of the front and rear flaps (front -20 degrees is an estimate that flattens the elements)', 'Never measured: sidepod plan width, inlet depth and undercut depth on the race car (taken from the reveal model and shading)',
            'Never measured: body cross-section shapes between the side outline and the plan outline; halo widths; the posts under the winglet behind the mirrors are assumed', 'Floor edge and floor-board plan come from the launch car, before the season updates; the front wing plan is read from one Las Vegas photo, about 20 mm', 'Tyres, cockpit interior, steering wheel and driver are shared by all cars',
            'Colours picked by eye from photos', 'Circuit-board graphic follows the real layout and colours, not every trace', 'Some sponsor marks use the closest font; travel stickers on the Bottas helmet are simplified'], path=f'{O}/cadillac.json')
    print(car.size(), 'tolerances mm', getattr(car, '_tol', None), 'atlas', round(car.atlas_mm), 'mm')
