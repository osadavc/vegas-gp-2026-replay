"""Aston Martin AMR26 (B-spec as raced in Las Vegas, 19-21 Nov 2026) in the design frame, mm.
x rearward from the front axle, y left, z up from the ground. Single source of truth: build.py reads SPEC, and
`python3 spec_data.py` writes research/cars/astonmartin/spec.json with the tags.

Tags are earned (docs/CAR_TEAM_BRIEF.md, point 10). Anything without a tag is ESTIMATED.
  M(value, ref)              measured : a regulation number that fixes the part, with its reference
  S(value, photos, err)      scaled   : read in 3D from calibrated photos. photos = letters below, err = typical error in mm
  E(value, note)             estimated: judged by eye, hidden, or a stock library value
"""
import json, os

PHOTOS = {'S': 'lv_side_L_18.jpg', 'U': 'lv_pit_front34_L_18.jpg', 'V': 'lv_quali_rear34_L_18.jpg', 'G': 'lv_pit_flank_L_18.jpg',
          'A': 'ad_front_14.jpg', 'B': 'ad_rear.jpg', 'F': 'fp_overhead_34.jpg', 'T': 'median of 32 broadcast frames, race2026_radio_rewind 160 to 176 s (T-camera of car 18)'}


def M(v, ref): return {'value': v, 'tag': 'measured', 'ref': ref}
def S(v, photos, err, note=None): return {'value': v, 'tag': 'scaled', 'photos': [PHOTOS[p] for p in photos], 'error_mm': err, **({'note': note} if note else {})}
def E(v, note=None): return {'value': v, 'tag': 'estimated', **({'note': note} if note else {})}


XC = 1775
X = [1880, 1940, 1985, 2130, 2350, 2602, 2765, 3000, 3200, 3392]                  # section stations of the engine cover


def cover(*yz): return [[x, y, z] for x, (y, z) in zip(X, yz)]


SPEC = {
 'team': 'astonmartin', 'name': 'Aston Martin AMR26',
 'wheelbase': E(3400, 'regulation maximum (C3), taken as an input of the photo solve and not proven by it'),
 'xc': E(XC, 'cockpit rear: agrees with the T-camera, the side cameras and the halo front to about 20 mm'),
 'ride': E([30, 50]),
 'chassis': {
  'tip': {'x': S(-1250, 'USF', 10), 'round': E(135), 'p': E(2.5)},
  'top': S([[-1250, 226], [-1180, 272], [-1088, 316], [-950, 370], [-836, 414], [-736, 443], [-640, 469], [-558, 493], [-394, 538], [-212, 576], [-48, 601], [82, 619],
            [194, 630], [400, 638], [537, 640], [660, 639], [795, 636], [950, 634], [1100, 636], [1300, 640], [1395, 642], [1430, 660], [1456, 700], [1474, 728], [1500, 740], [1560, 744], [1690, 743], [1830, 728], [1900, 722]],
           'SUT', 12, 'centreline to the cockpit, then the cockpit rim: flat to x 1395, then a steep step up to the head padding, whose top edge is read in the front photo'),
  'bottom': E([[-1250, 194], [-1129, 188], [-1026, 194], [-916, 214], [-754, 262], [-655, 290], [-553, 312], [-400, 312], [-200, 288], [0, 268], [300, 262], [600, 246], [880, 225], [1200, 150], [1900, 120]],
              'nose underside read in one photo to x -550, hidden behind that'),
  'half_width': S([[-1250, 104], [-1150, 116], [-900, 121], [-600, 124], [-300, 132], [-50, 146], [200, 170], [434, 195], [640, 219], [850, 247], [1050, 288], [1300, 335], [1450, 364], [1600, 366], [1780, 356], [1900, 340]],
                  'SUVFA', 12, 'from the marks on the chassis side, x 430 to 1930, and the nose outline; interpolated between'),
  'top_width': S([[-1250, 58], [-900, 74], [-600, 84], [-300, 96], [0, 112], [300, 140], [434, 156], [640, 182], [850, 210], [966, 234], [1067, 256], [1131, 273], [1250, 307], [1345, 317], [1430, 318], [1480, 312], [1560, 306], [1700, 296], [1830, 282], [1900, 270]],
                 'T', 15, 'outer edge of the green cockpit sides, x 966 to 1350, from mirror pairs in the T-camera picture; estimated ahead of x 850; behind x 1450 the wall under the halo foot, front photo'),
  'bottom_width': E([[-1250, 52], [-900, 64], [-600, 72], [-300, 74], [0, 80], [300, 92], [600, 112], [880, 150], [1200, 240], [1900, 300]]),
  'waist': E([[-1250, .5], [-600, .56], [0, .66], [434, .7], [850, .72], [1050, .7], [1300, .66], [1470, .8], [1750, .8], [1900, .66]]),
  'r_top': E([[-1250, 60], [-900, 56], [-600, 52], [0, 50], [900, 36], [1050, 26], [1350, 22], [1500, 40], [1700, 50], [1900, 80]]),
  'crown': E([[-1250, 16], [-900, 16], [-600, 14], [0, 12], [600, 9], [1000, 5], [1900, 4]]),
  'x_end': E(1870),
  'opening': {'x0': S(925, 'T', 15), 'round': S(215, 'T', 20), 'half_width': S([[925, 188], [1140, 189], [1200, 174], [1245, 157], [1330, 149], [1770, 148]], 'T', 12, 'inner edge of the cockpit sides with the head padding in place'), 'x1': E(1700), 'p': E(2.1), 'lip': E(11), 'liner': E(150)},
 },
 'body': {
  # Floor up to the spine. The mouth is the row of front ends from lip_in to top_in: the lower lip reaches about 100 mm further forward than the upper lip, and both sweep back towards the outside.
  # base, foot and under start inside the survival cell skin, so the undercut flows out of the chassis side without an edge.
  'tracks': {
   'base':     E([[880, 120, 112], [1000, 170, 104], [1100, 246, 96], [1250, 330, 92], [1444, 394, 90], [1800, 418, 90], [2193, 418, 92], [2500, 392, 97], [2800, 345, 104], [3000, 300, 112], [3200, 262, 122], [3392, 236, 134]]),
   'foot':     E([[880, 130, 238], [1000, 176, 200], [1100, 252, 166], [1250, 322, 146], [1444, 384, 142], [1800, 404, 142], [2193, 407, 144], [2500, 378, 148], [2800, 322, 152], [3000, 268, 158], [3200, 224, 166], [3392, 200, 174]]),
   'under':    S([[880, 172, 330], [1000, 212, 322], [1100, 266, 292], [1250, 334, 242], [1444, 390, 206], [1800, 406, 204], [2193, 407, 204], [2500, 372, 203], [2800, 308, 204], [3000, 246, 206], [3200, 200, 212], [3392, 176, 220]], 'SUVG', 15, 'the KROWN to UKG row, x 1444 to 2193; estimated outside it'),
   'lip_in':   S([[1005, 282, 555], [1060, 296, 508], [1150, 346, 426], [1300, 440, 340], [1507, 520, 292], [1829, 520, 254], [2234, 455, 230], [2553, 390, 220], [2807, 316, 216], [3000, 246, 222], [3200, 194, 230], [3392, 168, 240]], 'STU', 20, 'front end; estimated behind it'),
   'lip_mid':  S([[1002, 385, 559], [1080, 480, 525], [1150, 562, 482], [1300, 636, 410], [1507, 660, 364], [1829, 622, 298], [2234, 520, 262], [2553, 434, 234], [2807, 340, 222], [3000, 250, 234], [3200, 190, 248], [3392, 160, 262]], 'STU', 20, 'front end, and the lower crease of the flank read in one photo'),
   'lip_out':  S([[1040, 485, 562], [1100, 574, 529], [1180, 640, 500], [1300, 686, 468], [1507, 710, 434], [1829, 690, 368], [2234, 590, 312], [2553, 494, 272], [2807, 374, 246], [3000, 262, 254], [3200, 188, 272], [3392, 154, 292]], 'STU', 20, 'front end; estimated behind it'),
   'flank':    S([[1112, 553, 575], [1160, 612, 556], [1264, 675, 539], [1330, 692, 527], [1507, 713, 500], [1829, 700, 440], [2137, 650, 390], [2382, 592, 364], [2553, 520, 332], [2781, 394, 278], [3000, 268, 280], [3200, 188, 302], [3392, 150, 328]], 'STUVFG', 15, 'the aramco and PROFORCE+ line, x 1550 to 2780; clipped to the regulation half width of 715'),
   'edge':     S([[1160, 588, 595], [1212, 630, 593], [1267, 663, 590], [1330, 678, 590], [1460, 700, 588], [1560, 704, 580], [1650, 700, 570], [1810, 682, 543], [2065, 628, 497], [2363, 540, 441], [2600, 456, 398], [2800, 376, 356], [3000, 270, 330], [3200, 188, 340], [3392, 148, 362]], 'STUVFG', 15, 'shoulder crease and BOSS mark'),
   'crest':    S([[1232, 588, 625], [1300, 606, 627], [1345, 608, 617], [1420, 612, 612], [1553, 600, 602], [1700, 580, 587], [1810, 560, 574], [2065, 508, 534], [2363, 438, 476], [2600, 376, 438], [2800, 318, 414], [3000, 252, 396], [3200, 186, 388], [3392, 148, 400]], 'STA', 20, 'outer corner of the shoulder; estimated behind x 1420'),
   'top':      S([[1205, 512, 633], [1255, 510, 637], [1305, 508, 624], [1345, 505, 615], [1420, 500, 614], [1542, 486, 611], [1700, 463, 595], [1861, 440, 570], [2091, 405, 530], [2284, 376, 493], [2508, 345, 455], [2732, 318, 441], [3000, 246, 436], [3200, 184, 430], [3392, 148, 436]], 'STUA', 12, 'swept front edge of the top, then the panel behind it: screws and outlined letters seen by two cameras each'),
   'top_in':   S([[1113, 345, 629], [1230, 382, 630], [1310, 390, 623], [1450, 392, 622], [1562, 386, 625], [1690, 385, 616], [1800, 374, 604], [2000, 356, 580], [2284, 340, 531], [2508, 320, 480], [2732, 298, 466], [3000, 236, 464], [3200, 184, 460], [3392, 150, 466]], 'STUA', 15, 'front end, then the corners of the green lattice, seen by two cameras each; estimated behind x 1850'),
   'swell':    S(cover((318, 642), (314, 630), (311, 618), (308, 568), (326, 512), (292, 487), (290, 512), (238, 498), (192, 492), (152, 496)), 'SUVG', 15, 'cohere, foot of the cooling slot, Valvoline'),
   'swell_top': S(cover((306, 672), (300, 666), (296, 662), (284, 634), (258, 612), (222, 592), (254, 568), (222, 552), (180, 546), (146, 540)), 'SUVG', 15, 'cohere, ACURA; estimated behind x 2800'),
   'haunch':   S(cover((262, 716), (228, 712), (206, 709), (176, 706), (152, 706), (142, 700), (196, 640), (164, 612), (136, 596), (112, 582)), 'SVG', 15, 'round E mark, MAADEN, head of the cooling slot'),
   'shoulder': S(cover((180, 734), (150, 734), (120, 768), (124, 742), (96, 744), (92, 736), (110, 694), (98, 658), (84, 632), (74, 608)), 'SVG', 15, 'puma, MAADEN; estimated behind x 2620'),
   'ridge_side': S(cover((90, 736), (96, 740), (106, 872), (78, 868), (50, 846), (38, 782), (36, 740), (34, 692), (32, 654), (34, 622)), 'SVG', 15, 'CoreWeave mark, x 1960 to 2280; estimated behind'),
   'spine':    E(cover((40, 738), (52, 744), (40, 976), (26, 976), (8, 960), (4, 850), (4, 780), (5, 706), (8, 664), (14, 628))),
   'ridge':    S(cover((0, 738), (0, 744), (0, 1000), (0, 999), (0, 990), (0, 860), (0, 786), (0, 710), (0, 666), (0, 630)), 'SUG', 12, 'top line; inside the fin behind x 2400'),
  },
  'on_chassis': {'swell': [[1230, 575], [1400, 606], [1470, 642], [1840, 655]], 'swell_top': [[1230, 598], [1400, 624], [1470, 668], [1840, 685]], 'haunch': [[1230, 618], [1400, 638], [1470, 712], [1840, 729]], 'shoulder': [[1230, 634], [1400, 648], [1470, 744], [1840, 746]]},
  'inlet': {'lip': E(12), 'depth': E(420), 'from': 'lip_in', 'to': 'top_in'}, 'tail_lip': E(5), 'smooth': 1.4,
 },
 'cooling_slot': {'x': S([2602, 2677], 'SUG', 12, 'Las Vegas cooling: one tall black exit slot each side, no louvres'), 'z': S([482, 712], 'SUG', 12), 'depth': E(34)},
 'airbox': {                                                                      # rounded triangle: x, top z, bottom z, half-width low, half-width high
  'stations': S([[1786, 1000, 850, 106, 34], [1850, 1002, 850, 110, 37], [1920, 1002, 848, 111, 40], [2000, 1001, 852, 108, 40]], 'SA', 15), 'rake': E(-20), 'lip': E(5), 'depth': E(200),
  'legs': E([[[1796, 74, 716], [1806, 92, 856]]]), 'leg_size': E([62, 24]), 'splitter': False},
 'ears': {'x': S([1812, 2072], 'SVG', 12, 'side camera fairings printed with the CW mark'), 'section': S([[92, 880], [132, 884], [154, 902], [160, 930], [159, 966], [156, 1004]], 'SVAB', 15), 'thick': E(9), 'corner': E(34)},
 'fin': {'top': S([[1990, 996], [2200, 996], [2385, 994], [2669, 934], [2833, 909], [2984, 889], [3252, 873]], 'SUG', 10, 'three heights were anchored to the regulation maximum'), 'bottom': E([[1990, 900], [2350, 860], [2602, 770], [2888, 680], [3113, 630], [3320, 610]]), 'thick': E(11)},
 'floor': {
  'edge': S([[1000, 270], [1040, 520], [1120, 690], [1300, 724], [1413, 735], [2263, 735], [2900, 716], [3055, 700]], 'SF', 20), 'top': E([[1000, 86], [1400, 82], [2300, 88], [2900, 98], [3055, 104], [3400, 176], [3700, 300]]),
  'edge_z': E([[1000, 76], [1413, 84], [2263, 92], [2768, 97], [3055, 118]], 'read in one photo'), 'edge_curl': E(22), 'rear_half_width': E(350), 'x_cut': E(3055), 'x_end': E(3700), 'exit_z': E(300), 'kick': E(2800), 'fences': E([150, 262]), 'corner_slots': E(5),
  'bib': E({'x0': 440, 'x1': 1250, 'half_width': [[440, 60], [520, 96], [1000, 250], [1250, 292]]}),
 },
 'boards': {
  'plan': S([[643, 880], [760, 878], [950, 856], [1110, 812], [1325, 740]], 'SVF', 15, 'front corner and the cognizant mark'),
  'slats': E([[[652, 172], [1325, 158], [1112, 340], [643, 342]], [[655, 124], [1330, 112], [1330, 146], [655, 160]], [[648, 82], [1330, 72], [1330, 100], [650, 112]]], 'outline of the top board read in one photo'),
  'thick': E(9), 'lean': E(6), 'foot': E({'x': [640, 1330], 'width': 120, 'z': 84}), 'posts': S([], 'S', 0, 'no posts in front of the cognizant mark'), 'brace': E([[742, 860, 334], [742, 232, 300]]), 'vanes': E(5)},
 'front_wing': {
  'elements': S([
   [[0, -1244, 104, 176, 0, .085, .05], [100, -1229, 116, 152, 2, .085, .05], [215, -1199, 146, 146, 5, .085, .06], [343, -1160, 169, 162, 6, .085, .07], [444, -1121, 190, 170, 6, .085, .07], [537, -1082, 207, 176, 4, .085, .06], [610, -1046, 212, 172, 1, .085, .05], [660, -1020, 206, 160, -3, .085, .05]],
   [[112, -1090, 126, 268, 8, .07, .06], [215, -1078, 152, 268, 13, .07, .07], [343, -1020, 178, 270, 14, .065, .08], [444, -974, 197, 268, 13, .065, .08], [537, -928, 212, 262, 10, .065, .08], [600, -900, 218, 254, 7, .065, .07], [640, -884, 216, 246, 4, .065, .07]],
   [[118, -836, 170, 152, 21, .08, .06], [215, -816, 200, 170, 24, .075, .08], [315, -770, 232, 172, 24, .07, .09], [434, -714, 252, 180, 21, .07, .09], [505, -686, 256, 184, 15, .07, .09], [560, -668, 252, 174, 7, .07, .08], [600, -656, 246, 158, 1, .07, .07]]],
   'AFU', 20, 'edges in plan and height; section thickness, camber and incidence are estimated'),
  'moving': E([1, 2], 'both rear elements'), 'hinge': E([[112, -1076, 128], [640, -870, 218]]), 'open_deg': E(-14, 'lays both elements flat: their closed incidence is about 14 degrees'), 'gurney': 0, 'hangers': S([292], 'UA', 15, 'one bracket each side, main plane to second element only'),
  'pylon': {'y': S(105, 'UA', 15), 'x': E([-1050, -926], 'read in one photo'), 'thick': E(22), 'top_y': E(98)},
  'endplate': {                                                                    # x, bottom z, top z, y at the bottom, y half way, y at the top (S-curve)
   'rows': S([[-1012, 118, 130, 664, 662, 660], [-998, 112, 200, 672, 656, 642], [-980, 108, 238, 676, 648, 628], [-949, 106, 281, 680, 638, 612], [-873, 102, 322, 684, 628, 594], [-800, 100, 342, 686, 624, 588], [-731, 100, 356, 688, 626, 590],
              [-603, 102, 368, 692, 640, 612], [-520, 106, 368, 696, 658, 648], [-477, 110, 364, 700, 676, 678], [-446, 116, 268, 704, 696, 694], [-418, 124, 166, 708, 708, 708]], 'SUAF', 15), 'thick': E(11)},
  'footplate': {'plan': S([[-1010, 678], [-985, 726], [-950, 806], [-927, 846], [-910, 886], [-700, 888], [-388, 888]], 'SUA', 15), 'front_z': S([[655, 126], [739, 134], [782, 168], [816, 182], [841, 170], [864, 142], [888, 118]], 'A', 15, 'wave of the front edge, height against y'),
                'rear_z': E([[655, 122], [740, 126], [790, 140], [830, 152], [864, 154], [888, 148]]), 'skirt': S([[-912, 118, 142], [-388, 90, 154]], 'SUF', 15, 'GLENFIDDICH strip'), 'thick': E(8)},
  'diveplane': {'corners': S([[-888, 612, 312], [-782, 878, 326], [-676, 880, 292], [-622, 664, 318]], 'SUA', 25), 'crown': E(18), 'lip': E(24), 'thick': E(7)},
  'strakes': E([[505, -930, -560, 100]], 'hidden'),
 },
 'rear_wing': {
  'elements': S([
   [[-577, 164, 870, 232, -4, .09, .04], [-515, 165, 858, 244, 0, .10, .06], [-430, 166, 840, 256, 3, .10, .07], [-240, 168, 822, 266, 6, .10, .085], [0, 168, 814, 270, 7, .10, .09], [240, 168, 822, 266, 6, .10, .085], [430, 166, 840, 256, 3, .10, .07], [515, 165, 858, 244, 0, .10, .06], [577, 164, 870, 232, -4, .09, .04]],
   [[-577, 404, 868, 122, 14, .09, .06], [-430, 412, 860, 126, 18, .09, .08], [0, 424, 850, 126, 21, .09, .09], [430, 412, 860, 126, 18, .09, .08], [577, 404, 868, 122, 14, .09, .06]],
   [[-577, 516, 904, 108, 21, .08, .05], [-430, 524, 903, 110, 24, .08, .06], [0, 530, 893, 110, 29, .08, .06], [430, 524, 903, 110, 24, .08, .06], [577, 516, 904, 108, 21, .08, .05]]], 'BUV', 15, 'lower edge of the main plane, flap edges; sections and incidence are estimated'),
  'flap_y': M(530, 'C3.11.6: the flap moves inboard of y 530'), 'hinge': E([600, 940], 'three pivots seen in line near the flap trailing edge: the flap front lifts'), 'open_deg': E(-30, 'no photo of the open flap'), 'gurney': E(4),
  'endplate': {'rows': S([[945, 570, 164, 744], [925, 570, 160, 746], [890, 570, 157, 748], [840, 569, 156, 750], [783, 566, 162, 750], [735, 546, 188, 737], [672, 508, 222, 718], [590, 452, 268, 690], [537, 414, 302, 678], [490, 386, 324, 668], [440, 372, 362, 660], [400, 369, 398, 656], [371, 368, 436, 655]],
                         'SVB', 12, 'outline; the top front corner and the rear light were anchored to the regulation box'), 'thick': E(11), 'flare': E(5)},
  'pylons': {'y': S(58, 'B', 8), 'foot': E([70, 250, 560]), 'top': E([225, 395, 818]), 'thick': S(24, 'B', 5), 'lean': 0}, 'actuator': S({'x': [190, 429], 'z': 957, 'r': [26, 31], 'strut': False}, 'S', 15, 'fairing over the actuator, with the arm mark; its underside is hidden'), 'brace': [E(500), S(379, 'B', 15), E(90), S(40, 'B', 10)],
  'loop': {'path': S([[172, 930], [199, 975], [250, 1015], [320, 1050], [390, 1060], [460, 1052], [520, 1026], [575, 988], [612, 958]], 'SV', 10, 'carbon arch on the centreline'), 'r': S([12, 18], 'S', 5), 'post': S([[372, 930], [392, 1052]], 'V', 12), 'pivot': S([628, 951], 'V', 12), 'posts': E([205, 262])},
  'tip_boxes': E({'x': [400, 548], 'y': [531, 575], 'z': [946, 962]}, 'small fixed winglets at the flap ends'),
 },
 'tail': {'exhaust': {'r': S(48, 'VB', 4), 'z': S(526, 'VB', 8), 'x0': E(-100), 'x1': S(397, 'VB', 12, 'anchored to the regulation exit position')}, 'crash_z': S([283, 433], 'B', 8), 'crash_w': S(56, 'B', 6),
          'box': E([[-260, 160, 105, 520], [-20, 140, 118, 500], [150, 112, 200, 462], [330, 82, 262, 440], [452, 66, 280, 434], [752, 56, 283, 433]], 'the rear face is scaled, the rest is hidden'),
          'stripe': {'y': S(42, 'VB', 8), 'z': S([308, 433], 'SVB', 8), 'w': E(14)}},
 'halo': {                                                                       # standard part: library shape (FIA drawing), checked against the side and front photo; the band is 15 mm lower than the library's behind the apex
  'path_dx': E([[-1000, 0, 668], [-940, 0, 718], [-868, 0, 776], [-800, 0, 820], [-742, 0, 848]], 'library shape (FIA drawing)'),
  'ring_dx': E([[-681, 0, 862], [-676, 62, 862], [-655, 124, 860], [-612, 184, 855], [-545, 238, 843], [-460, 274, 826], [-370, 288, 807], [-280, 290, 784], [-198, 290, 762], [-110, 290, 745], [-30, 289, 731], [40, 285, 713], [100, 275, 685]], 'library shape (FIA drawing); agrees with the side and front photo to about 10 mm once the body is levelled'),
  'strut': E([[44, 20], [46, 13], [46, 11], [46, 17], [40, 44]]), 'ring': S([[0, 68, 26], [124, 64, 26], [184, 55, 25], [238, 44, 25], [274, 37, 25], [291, 34, 27]], 'S', 5, 'half height of the arm from the side photo'), 'winglets': False},
 'mirrors': {'x_dx': S([-791, -708], 'TU', 15), 'y': S([462, 656], 'UAFT', 12), 'z': S([685, 749], 'TAS', 12, 'thickness 64 from the front photo'), 'sweep': S(131, 'T', 12), 'stalk': [[-752, 200, 634], [-752, 320, 690], [-748, 470, 690]],
             'stay': S([[1042, 199, 626, 70], [1040, 200, 662, 84], [1034, 208, 683, 100], [1026, 236, 691, 112], [1022, 320, 692, 112], [1028, 420, 692, 104], [1040, 490, 696, 84]], 'TA', 15, 'broad flat blade to the mirror, turned down onto the cockpit side at its inner end: x, y, z, chord; T-camera and cockpit photo'), 'rear_stay': [],
             'blade': S([[1070, 526, 646, 690], [1168, 526, 628, 684], [1233, 538, 622, 681], [1265, 548, 622, 679], [1300, 566, 624, 676], [1313, 575, 626, 675]], 'TAS', 12, 'thin upright plate from the mirror to the sidepod shoulder: x, y, lower and upper edge')},
 'cockpit': {'wheel_dx': S([-687, 0, 577], 'T', 12, 'six buttons in the broadcast picture'), 'wheel_tilt': E(6), 'eye_dx': E([-276, 0, 730]), 'helmet_dx': S([-200, 0, 706], 'TS', 15, 'outline of the crown in the T-camera picture, between the two drivers (Alonso sits about 15 mm lower than Stroll)'),
             'headrest': E({'x_dx': [-372, -62], 'inner': 144, 'width': 44, 'rise': 2, 'rear_rise': 8}, 'flush with the cockpit sides, as the T-camera shows; the part behind the helmet is hidden')},
 'suspension': {
  'front': {'type': 'push', 'arms': E({
     'upper': {'out': [-8, 590, 505], 'in': [[-90, 118, 548], [330, 172, 420]], 'chord': 74, 'thick': 24},
     'lower': {'out': [4, 600, 206], 'in': [[-60, 78, 300], [372, 118, 296]], 'chord': 82, 'thick': 25},
     'rod':   {'out': [20, 560, 236], 'in': [[90, 140, 566]], 'chord': 48, 'thick': 20},
     'track': {'out': [-92, 590, 300], 'in': [[-100, 84, 360]], 'chord': 50, 'thick': 18}}, 'pushrod and the steeply falling upper wishbone are seen in several photos; the pickup points are not measured')},
  'rear': {'type': 'push', 'arms': E({
     'upper': {'out': [10, 512, 500], 'in': [[-330, 150, 440], [140, 92, 560]], 'chord': 84, 'thick': 25},
     'lower': {'out': [0, 520, 216], 'in': [[-360, 210, 250], [110, 100, 250]], 'chord': 92, 'thick': 27},
     'rod':   {'out': [-6, 500, 250], 'in': [[-120, 130, 520]], 'chord': 48, 'thick': 20},
     'track': {'out': [128, 510, 262], 'in': [[150, 98, 288]], 'chord': 52, 'thick': 18}, 'shaft': {'out': [0, 520, 344], 'in': [[-20, 100, 320]], 'chord': 64, 'thick': 40}}, 'mostly hidden')}},
 'wheels': {
  'front': {'r': M(352.5, 'tyre 705 diameter'), 'tread': M(280, 'tyre 280 wide'), 'rim_w': M(334, 'C10 rim'), 'disc': E(335)}, 'rear': {'r': M(355, 'tyre 710 diameter'), 'tread': M(375, 'tyre 375 wide'), 'rim_w': M(420.3, 'C10 rim'), 'disc': E(275)},
  'camber': E([-2.6, -1.4]), 'cover': E({'r_in': 136, 'r_out': 226, 'dish': 16, 'style': 'ring'}), 'spokes': E(10), 'spoke_w': E(17), 'nut_color': E({'L': [.75, .03, .02], 'R': [.05, .5, .06]}, 'colours seen in photos')},
 'details': {'tcam': {'x_dx': S(100, 'SVAB', 15), 'z': S(1079, 'SVAB', 10), 'size': S([160, 240, 38], 'SAB', 12), 'post': E([1002, 1062]), 'lens': S([78, 87, 1078], 'T', 15, 'solved from the broadcast picture (tyres, mirror pairs, centreline marks), then fitted again without the 0.4 degree yaw, 1.3 degree roll and 4 percent barrel distortion that the app camera does not have'), 'pitch': S(-17.4, 'T', 1), 'fov': S(50.8, 'T', 1.5)}, 'pitot': [], 'antennas': S([[503, 0, 234]], 'UV', 10), 'nose_cams': E({'x': -262, 'y': 214, 'z': 470, 'size': [160, 58, 44]}), 'cam360': E([420, 0]), 'rear_antenna': False, 'fia_light': True},
 'pitot': {'base': S([149, 0, 625], 'SUV', 8), 'top': S([137, 0, 720], 'SUV', 8), 'tip': S([38, 0, 714], 'SUV', 8)},
}


# ------------------------------------------------------------------ levelling (docs/CAR_TEAM_BRIEF.md, point 11)
# The photo solve leaves a common tilt between body and wheels open. These corrections (mm) set the body into the boxes of the 2026 rules:
# mirror body inside Z 640-720, airbox skin over the roll hoop at Z 968, spine between Z 955 and 959 at XR -1000, fin 815-825 at XR -150,
# front endplate up to Z 350, rear wing and endplate top at Z 880 and endplate foot at Z 310. The largest shift is 15 mm.
LEVEL = [(-1250, 6), (-550, 12), (1000, 13), (1840, 13), (2400, 8), (3250, 0)]


def lift(x, z):
    a = LEVEL[0][1] if x <= LEVEL[0][0] else LEVEL[-1][1]
    for (p, u), (q, v) in zip(LEVEL, LEVEL[1:]):
        if p <= x <= q: a = u + (v-u)*(x-p)/(q-p)
    return a*min(1, max(0, (z-150)/250))                                          # nothing moves at floor height


def wing_drop(z): return -7 - 8*min(1, max(0, (z-371)/579))


def level(s):
    up = lambda t, ix, iz, dx=0: [[round(v + lift(r[ix]+dx, v), 1) if i == iz else v for i, v in enumerate(r)] for r in t]; c, xc, wb = s['chassis'], s['xc'], s['wheelbase']
    for k in ('top', 'bottom'): c[k] = up(c[k], 0, 1)
    b = s['body']['tracks']
    for k in b: b[k] = up(b[k], 0, 2)
    q = s['cooling_slot']; q['z'] = [round(z + lift(2640, z)) for z in q['z']]
    a = s['airbox']; a['stations'] = [[x, zt+13, zb+13, *r] for x, zt, zb, *r in a['stations']]; a['legs'] = [up(l, 0, 2) for l in a['legs']]; s['ears']['section'] = [[y, z+13] for y, z in s['ears']['section']]
    for k in ('top', 'bottom'): s['fin'][k] = up(s['fin'][k], 0, 1)
    m = s['mirrors']; m['z'] = [z+13 for z in m['z']]; m['stalk'] = up(m['stalk'], 0, 2, xc); m['stay'] = up(m['stay'], 0, 2); m['blade'] = [[x, y, *(round(z + lift(x, z), 1) for z in q)] for x, y, *q in m['blade']]
    for k in ('eye_dx', 'helmet_dx'): s['cockpit'][k][2] += 13
    e = s['front_wing']['endplate']; e['rows'] = [[x, zb, round(zt + lift(x, zt)), *r] for x, zb, zt, *r in e['rows']]
    d = s['details']; d['tcam']['z'] += 13; d['tcam']['lens'][2] += 13; d['tcam']['post'] = [z+13 for z in d['tcam']['post']]; d['nose_cams']['z'] += 8
    for k in ('base', 'top', 'tip'): s['pitot'][k] = up([s['pitot'][k]], 0, 2)[0]
    w = s['rear_wing']; dz = lambda z: round(z + wing_drop(z), 1); w['elements'] = [[[y, x, dz(z), *r] for y, x, z, *r in el] for el in w['elements']]; w['hinge'][1] = dz(w['hinge'][1])
    w['endplate']['rows'] = [[dz(z), *r] for z, *r in w['endplate']['rows']]; w['pylons']['top'][2] = dz(w['pylons']['top'][2]); w['actuator']['z'] = dz(w['actuator']['z'])
    l = w['loop']; l['path'] = [[x, dz(z)] for x, z in l['path']]; l['post'] = [[x, dz(z)] for x, z in l['post']]; l['pivot'][1] = dz(l['pivot'][1]); w['tip_boxes']['z'] = [dz(z) for z in w['tip_boxes']['z']]
    return s


def numbers(): return level(plain(SPEC))


def plain(o):
    if isinstance(o, dict): return plain(o['value']) if 'value' in o and 'tag' in o else {k: plain(v) for k, v in o.items()}
    return [plain(v) for v in o] if isinstance(o, list) else o


def tagged(o, n):
    """Copy with every bare number or table tagged `estimated`, counting the tags."""
    if isinstance(o, dict) and 'tag' in o and 'value' in o: n[o['tag']] = n.get(o['tag'], 0) + 1; return o
    if isinstance(o, dict): return {k: tagged(v, n) for k, v in o.items()}
    if isinstance(o, list) and any(isinstance(v, dict) for v in o): return [tagged(v, n) for v in o]
    if isinstance(o, (str, bool)) or o == []: return o
    n['estimated'] = n.get('estimated', 0) + 1; return {'value': o, 'tag': 'estimated'}


if __name__ == '__main__':
    P = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'research', 'cars', 'astonmartin', 'spec.json')); n = {}; T = tagged(SPEC, n); T['levelling_mm'] = {'body': LEVEL, 'rear_wing': [-7, -15], 'note': 'added to the heights read in the photos before the car is built; values above are the readings'}
    json.dump({'frame': 'mm; x rearward from the front axle, y left, z up from the ground', 'tag_count': n, **T}, open(P, 'w'), indent=1); print('wrote', P, n)
